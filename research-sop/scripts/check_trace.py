#!/usr/bin/env python3
"""Each row of a project's results index, followed to what it names.

The results index (rules/gauntlet-form.md section 2) says, for every finding, which script at
which version made it, which artifact holds it and which data it read. This script follows each
row that is not superseded and says where a link is broken. It reports and changes nothing; with
--record alone it adds ledger entries (outputs/ARTIFACTS.tsv) for artifacts that have none, and
it never overwrites one.

Checks, per row:
  T1  script     the path is in git at the commit the cell names; NOTE when it changed since
  T2  artifact   the file exists and matches its ledger entry; NOTE when it has none
  T3  data       a data/raw path matches data/MANIFEST.tsv; a path with @<sha8> matches it;
                 a cell that names no file is a NOTE
  L   log        each results-log row says who ran it, and its Origin names plan items the
                 preregistration has and decision dates the decision log has

Output: one line per FAIL ("FAIL  <check>  <subject>  <message>"); NOTEs are counted in one line
unless --notes lists them; the last line is the summary. --json OUT writes every finding.

Usage:
  python check_trace.py [--project DIR] [--index PATH] [--notes] [--record] [--json OUT]
Exit 0 with no FAIL, 1 with one or more, 2 when the folder is not a project (no MATERIALS.md).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_project  # noqa: E402  the one reader of the manifest, and its checksum

INDEX = "outputs/results_index.md"
LOG = "outputs/results_log.md"
LEDGER = "outputs/ARTIFACTS.tsv"
LEDGER_HEADER = "path\tbytes\tsha256\trecorded\tfinding id\n"
STATUS = "RESEARCH_STATUS.md"
PROJECT_MARK = "MATERIALS.md"

# index columns: the start of their header (case ignored), their name in messages, the check
# that needs them (None: the row reader itself)
INDEX_COLUMNS = {
    "id": ("finding id", "Finding id", None),
    "script": ("script", "Script", "T1"),
    "artifact": ("artifact", "Artifact", "T2"),
    "data": ("data version", "Data version", "T3"),
    "status": ("status", "Status", None),
}


@dataclass
class Finding:
    level: str      # FAIL or NOTE
    check: str      # T1, T2, T3, L, or index
    subject: str    # a finding id, a plan item or a file
    message: str


# ---- reading tables -----------------------------------------------------------------------

def is_separator(line: str) -> bool:
    body = line.strip().strip("|").replace("|", "").strip()
    return bool(body) and set(body) <= set("-: ")


def read_table(path: Path, after: str = "") -> tuple[list[str], list[list[str]]] | None:
    """The header and rows of the first Markdown table in a file, after a heading if given.
    None when the file holds no table there."""
    text = path.read_text(encoding="utf-8", errors="replace")
    if after:
        if after not in text:
            return None
        text = text.split(after, 1)[1]
    lines = text.splitlines()
    for i in range(len(lines) - 1):
        if lines[i].strip().startswith("|") and is_separator(lines[i + 1]):
            header = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            rows = []
            for ln in lines[i + 2:]:
                if not ln.strip().startswith("|"):
                    break
                cells = [c.strip() for c in ln.strip().strip("|").split("|")]
                rows.append(cells + [""] * (len(header) - len(cells)))
            return header, rows
    return None


def column(header: list[str], start: str) -> int | None:
    return next((j for j, h in enumerate(header) if h.lower().startswith(start)), None)


@dataclass
class Row:
    fid: str
    cells: dict[str, str]   # key of INDEX_COLUMNS -> cell; a missing column is absent


def read_index(path: Path, findings: list[Finding]) -> list[Row] | None:
    """The rows to check (superseded ones left out). A missing column is one NOTE."""
    table = read_table(path)
    if table is None:
        findings.append(Finding("NOTE", "index", str(path.name), "no Markdown table in the results index"))
        return None
    header, rows = table
    where: dict[str, int] = {}
    for key, (start, name, check) in INDEX_COLUMNS.items():
        j = column(header, start)
        if j is None and key == "id":
            j = 0                               # the first column names the row
        elif j is None:
            effect = f"the {check} check does not run" if check else "no row is taken as superseded"
            findings.append(Finding("NOTE", check or "index", INDEX, f"the index has no '{name}' column; {effect}"))
            continue
        where[key] = j
    out = []
    for cells in rows:
        if any("supersed" in c.lower() for c in cells):
            continue
        out.append(Row(cells[where["id"]], {k: cells[j] for k, j in where.items()}))
    return out


# ---- T1: index row -> script -------------------------------------------------------------

def split_at(cell: str) -> tuple[str, str]:
    """'path@version' -> (path, version); a cell without '@' gives an empty version."""
    path, at, version = cell.strip().strip("`").rpartition("@")
    if not at:
        return cell.strip().strip("`").replace("\\", "/"), ""
    return path.strip().replace("\\", "/"), version.strip()


def check_scripts(project: Path, rows: list[Row], findings: list[Finding]) -> None:
    if not any("script" in r.cells for r in rows):
        return
    code, _ = check_project.git(project, "rev-parse", "--is-inside-work-tree")
    if code != 0:
        findings.append(Finding("NOTE", "T1", INDEX, "the project is not a git repository; no script version can be followed"))
        return
    for r in rows:
        cell = r.cells.get("script", "")
        path, version = split_at(cell)
        if not path or not version:
            findings.append(Finding("NOTE", "T1", r.fid, f"the Script cell '{cell}' is not path@commit; not checked"))
            continue
        if check_project.git(project, "rev-parse", "--verify", "--quiet", f"{version}^{{commit}}")[0] != 0:
            findings.append(Finding("FAIL", "T1", r.fid, f"{version} (Script cell) is not a commit of this repository"))
            continue
        if check_project.git(project, "cat-file", "-e", f"{version}:{path}")[0] != 0:
            tracked = check_project.git(project, "ls-files", "--error-unmatch", "--", path)[0] == 0
            where = "is in git, but not at commit" if tracked else "is not in git, at commit"
            findings.append(Finding("FAIL", "T1", r.fid, f"{path} {where} {version}"))
            continue
        # against the working tree, so an uncommitted edit counts as a change too
        if check_project.git(project, "diff", "--quiet", version, "--", path)[0] != 0:
            findings.append(Finding("NOTE", "T1", r.fid,
                                    f"{path} has changed since {version}; the row may not be reproducible from the current script"))


# ---- T2: index row -> artifact -----------------------------------------------------------

def read_ledger(project: Path) -> dict[str, list[str]]:
    """outputs/ARTIFACTS.tsv: path -> [path, bytes, sha256, recorded, finding id]."""
    f = project / LEDGER
    if not f.is_file():
        return {}
    entries = {}
    for line in f.read_text(encoding="utf-8").splitlines()[1:]:
        parts = line.split("\t")
        if len(parts) >= 3 and parts[0]:
            entries[parts[0]] = parts
    return entries


def rel_path(cell: str) -> str:
    return cell.strip().strip("`").replace("\\", "/")


def check_artifacts(project: Path, rows: list[Row], findings: list[Finding]) -> None:
    if not any("artifact" in r.cells for r in rows):
        return
    ledger = read_ledger(project)
    for r in rows:
        rel = rel_path(r.cells.get("artifact", ""))
        if not rel:
            findings.append(Finding("NOTE", "T2", r.fid, "the Artifact cell names no file; not checked"))
            continue
        f = project / rel
        if not f.is_file():
            findings.append(Finding("FAIL", "T2", r.fid, f"{rel} does not exist"))
            continue
        entry = ledger.get(rel)
        if entry is None:
            findings.append(Finding("NOTE", "T2", r.fid,
                                    f"{rel} has no entry in {LEDGER}; --record adds one, so a later change shows"))
            continue
        if check_project.sha256(f) != entry[2]:
            findings.append(Finding("FAIL", "T2", r.fid,
                                    f"{rel} differs from its {LEDGER} entry of {entry[3] if len(entry) > 3 else 'an earlier date'}; "
                                    "a changed artifact needs a new index row"))


def record_artifacts(project: Path, rows: list[Row]) -> list[str]:
    """--record: a ledger entry for each row whose artifact exists and has none. An existing
    entry is never touched, so a changed artifact still fails afterwards. Returns the lines added."""
    ledger = read_ledger(project)
    added, seen = [], set(ledger)
    today = date.today().isoformat()
    for r in rows:
        rel = rel_path(r.cells.get("artifact", ""))
        f = project / rel
        if not rel or rel in seen or not f.is_file():
            continue
        seen.add(rel)
        added.append(f"{rel}\t{f.stat().st_size}\t{check_project.sha256(f)}\t{today}\t{r.fid}\n")
    if added:
        path = project / LEDGER
        old = path.read_text(encoding="utf-8") if path.is_file() else LEDGER_HEADER
        if old and not old.endswith("\n"):
            old += "\n"
        path.write_text(old + "".join(added), encoding="utf-8", newline="\n")
    return added


# ---- T3: index row -> data ---------------------------------------------------------------

RAW_FOLDERS = tuple(f"{d}/" for d in check_project.MANIFESTED)   # the folders the manifest lists


def check_data(project: Path, rows: list[Row], findings: list[Finding]) -> None:
    if not any("data" in r.cells for r in rows):
        return
    manifest = check_project.read_manifest(project)
    for r in rows:
        cell = r.cells.get("data", "")
        rel, sha8 = split_at(cell)
        if not rel.startswith("data/"):
            findings.append(Finding("NOTE", "T3", r.fid, f"the Data version cell '{cell}' names no file under data/; not checked"))
            continue
        f = project / rel
        if rel.startswith(RAW_FOLDERS):
            entry = manifest.get(rel)
            if entry is None:
                findings.append(Finding("FAIL", "T3", r.fid, f"{rel} is not listed in {check_project.MANIFEST}"))
                continue
            if not f.is_file():
                findings.append(Finding("FAIL", "T3", r.fid, f"{rel} is listed in {check_project.MANIFEST} but gone"))
                continue
            if check_project.sha256(f) != entry[1]:
                findings.append(Finding("FAIL", "T3", r.fid,
                                        f"{rel} differs from its {check_project.MANIFEST} entry; data as collected is never edited"))
                continue
        elif not f.is_file():
            findings.append(Finding("FAIL", "T3", r.fid, f"{rel} does not exist"))
            continue
        if sha8 and not check_project.sha256(f).startswith(sha8.lower()):
            findings.append(Finding("FAIL", "T3", r.fid, f"{rel} no longer has the checksum @{sha8} the row names"))


# ---- L: results-log fields (Origin, Run by) ----------------------------------------------

PLAN_ITEM = re.compile(r"^[AR]\d+$")
PLAN_LINE = re.compile(r"(?m)^\s*(?:[-*]\s*)?\**([AR]\d+)\**\s*[:.)]")
DECISION = re.compile(r"^decision\s+(\d{4}-\d{2}-\d{2})$", re.I)


def plan_items(project: Path) -> set[str] | None:
    """Ids of the preregistered analyses (A1..., R1...) in every outputs/preregistration_v*.md,
    amendments included. None when there is no preregistration."""
    files = sorted((project / "outputs").glob("preregistration_v*.md"))
    if not files:
        return None
    return {m.group(1) for f in files for m in PLAN_LINE.finditer(f.read_text(encoding="utf-8", errors="replace"))}


def decision_dates(project: Path) -> set[str] | None:
    f = project / STATUS
    if not f.is_file():
        return None
    table = read_table(f, after="## Decision log")
    if table is None:
        return set()
    header, rows = table
    j = column(header, "date")
    return {r[j] for r in rows} if j is not None else set()


def check_log(project: Path, findings: list[Finding]) -> None:
    f = project / LOG
    if not f.is_file():
        findings.append(Finding("NOTE", "L", LOG, "no results log; the runs behind the index cannot be followed"))
        return
    table = read_table(f)
    if table is None:
        findings.append(Finding("NOTE", "L", LOG, "no Markdown table in the results log"))
        return
    header, rows = table
    j_origin, j_run_by, j_date = column(header, "origin"), column(header, "run by"), column(header, "date")
    for name, j in (("Origin", j_origin), ("Run by", j_run_by)):
        if j is None:
            findings.append(Finding("NOTE", "L", LOG, f"the results log has no '{name}' column (gauntlet-form section 2b)"))
    items, dates = plan_items(project), decision_dates(project)
    for cells in rows:
        where = f"the row of {cells[j_date] if j_date is not None else '?'}"
        if j_run_by is not None and not cells[j_run_by]:
            findings.append(Finding("NOTE", "L", LOG, f"{where}: Run by is empty"))
        if j_origin is None:
            continue
        origin = cells[j_origin]
        if not origin:
            findings.append(Finding("NOTE", "L", LOG, f"{where}: Origin is empty"))
            continue
        for part in (p.strip() for p in origin.split(";") if p.strip()):
            m = DECISION.match(part)
            if part.lower() == "surfaced":
                continue
            if m:
                if dates is None:
                    findings.append(Finding("NOTE", "L", LOG, f"{where}: Origin names decision {m.group(1)}, but there is no {STATUS}"))
                elif m.group(1) not in dates:
                    findings.append(Finding("FAIL", "L", LOG, f"{where}: Origin names decision {m.group(1)}; the decision log has no line of that date"))
            elif PLAN_ITEM.match(part):
                if items is None:
                    findings.append(Finding("NOTE", "L", LOG, f"{where}: Origin names {part}, but there is no outputs/preregistration_v*.md"))
                elif part not in items:
                    findings.append(Finding("FAIL", "L", LOG, f"{where}: Origin names {part}; the preregistration has no such item"))
            else:
                findings.append(Finding("NOTE", "L", LOG,
                                        f"{where}: Origin part '{part}' is not a plan item, 'decision <date>' or 'surfaced'"))


# ---- output ------------------------------------------------------------------------------

def render(findings: list[Finding], rows: int, list_notes: bool) -> str:
    lines = []
    for f in findings:
        if f.level == "FAIL" or (f.level == "NOTE" and list_notes):
            lines.append(f"{f.level}  {f.check}  {f.subject}  {f.message}")
    fails = sum(f.level == "FAIL" for f in findings)
    notes = sum(f.level == "NOTE" for f in findings)
    summary = f"check_trace: {fails} FAIL, {notes} NOTE, {rows} row(s) checked"
    if notes and not list_notes:
        summary += " (--notes lists the notes)"
    lines.append(summary)
    return "\n".join(lines)


# ---- main --------------------------------------------------------------------------------

def check(project: Path, index: Path, record: bool = False) -> tuple[list[Finding], int]:
    findings: list[Finding] = []
    if not index.is_file():
        findings.append(Finding("NOTE", "index", INDEX, "no results index yet; nothing to follow"))
        return findings, 0
    rows = read_index(index, findings)
    if rows is None:
        return findings, 0
    if record:
        for line in record_artifacts(project, rows):
            rel, *_, fid = line.rstrip("\n").split("\t")
            print(f"RECORD  T2  {fid}  {rel} added to {LEDGER}")
    check_scripts(project, rows, findings)
    check_artifacts(project, rows, findings)
    check_data(project, rows, findings)
    if rows:
        check_log(project, findings)
    return findings, len(rows)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Follow each results-index row to its script, artifact and data.")
    ap.add_argument("--project", default=".", help="the project folder (default: the current folder)")
    ap.add_argument("--index", help=f"the results index (default: <project>/{INDEX})")
    ap.add_argument("--notes", action="store_true", help="list every NOTE, not only their count")
    ap.add_argument("--record", action="store_true",
                    help=f"add {LEDGER} entries for artifacts that have none (never overwrites one)")
    ap.add_argument("--json", help="write every finding to this file")
    a = ap.parse_args(argv)
    project = Path(a.project).resolve()
    if not (project / PROJECT_MARK).is_file():
        print(f"check_trace: {project} is not a project (no {PROJECT_MARK})")
        return 2
    index = Path(a.index).resolve() if a.index else project / INDEX
    findings, rows = check(project, index, record=a.record)
    print(render(findings, rows, a.notes))
    if a.json:
        Path(a.json).write_text(json.dumps({"findings": [asdict(f) for f in findings], "rows": rows},
                                           ensure_ascii=False, indent=1), encoding="utf-8")
    return 1 if any(f.level == "FAIL" for f in findings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
