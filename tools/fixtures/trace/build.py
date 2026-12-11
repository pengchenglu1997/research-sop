#!/usr/bin/env python3
"""Fixture projects for check_trace.py: one clean project and one copy per planted break.

The clean project follows rules/project-layout.md and the cell forms of rules/gauntlet-form.md
section 2 and 2b (traceability plan, step A2). Every planted break changes one thing and is
listed in PLANTED with the line check_trace.py must print for it. Nothing here imports
check_trace.py, so the fixtures stay valid whatever the script's internals become.

Usage:
  python build.py <empty folder>                      the clean project
  python build.py <empty folder> --plant <name>       the clean project, then one break
  python build.py --list                              the planted breaks and their expected lines

Tests import build_clean() and plant(). Needs git; the projects are built in folders the caller
gives, never inside the kit.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
SCRIPTS = Path(__file__).resolve().parents[3] / "research-sop" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import check_project  # noqa: E402
import init_project  # noqa: E402

# The expected line per break: (check, level, subject). check is the plan's id (T1 script,
# T2 artifact, T3 data, L log fields, T5 preregistration, T6 brief); level is FAIL or NOTE;
# subject is the finding id, plan item, or file the line names. phase says which release builds
# the check (B: 0.22.0, D: 0.23.0). "silent" breaks must produce no line at all.
PLANTED: dict[str, dict] = {
    # T1: index row -> script
    "script_absent":          {"check": "T1", "level": "FAIL", "subject": "F1", "phase": "B",
                               "what": "the Script cell names a path that is not in git"},
    "version_not_commit":     {"check": "T1", "level": "FAIL", "subject": "F1", "phase": "B",
                               "what": "the version after @ resolves to no commit"},
    "script_not_at_version":  {"check": "T1", "level": "FAIL", "subject": "F2", "phase": "B",
                               "what": "the script exists, but not at the commit the row names"},
    "script_changed_since":   {"check": "T1", "level": "NOTE", "subject": "F1", "phase": "B",
                               "what": "the script differs between the named commit and HEAD"},
    # T2: index row -> artifact
    "artifact_absent":        {"check": "T2", "level": "FAIL", "subject": "F1", "phase": "B",
                               "what": "the artifact file is gone"},
    "artifact_changed":       {"check": "T2", "level": "FAIL", "subject": "F1", "phase": "B",
                               "what": "the artifact differs from its ledger checksum, with no new row"},
    "artifact_unrecorded":    {"check": "T2", "level": "NOTE", "subject": "F2", "phase": "B",
                               "what": "the artifact has no ledger entry (suggest --record)"},
    # T3: index row -> data
    "data_not_in_manifest":   {"check": "T3", "level": "FAIL", "subject": "F1", "phase": "B",
                               "what": "a data/raw path the manifest does not list"},
    "raw_data_changed":       {"check": "T3", "level": "FAIL", "subject": "F1", "phase": "B",
                               "what": "the raw file differs from its manifest checksum"},
    "derived_data_changed":   {"check": "T3", "level": "FAIL", "subject": "F2", "phase": "B",
                               "what": "a derived file differs from the @sha8 its cell names"},
    "data_free_text":         {"check": "T3", "level": "NOTE", "subject": "F2", "phase": "B",
                               "what": "the Data version cell names no file: not checked"},
    # L: results-log fields (A2: Origin, Run by)
    "log_run_by_empty":       {"check": "L", "level": "NOTE", "subject": "outputs/results_log.md", "phase": "B",
                               "what": "a log row with an empty Run by cell"},
    "log_decision_unlogged":  {"check": "L", "level": "FAIL", "subject": "outputs/results_log.md", "phase": "B",
                               "what": "Origin names a decision date with no decision-log line"},
    "log_plan_id_unknown":    {"check": "L", "level": "FAIL", "subject": "outputs/results_log.md", "phase": "B",
                               "what": "Origin names a plan item the preregistration does not have"},
    # Negative control: a superseded row is not checked
    "superseded_row_broken":  {"check": "-", "level": "silent", "subject": "F0", "phase": "B",
                               "what": "a superseded row whose script is gone: no line"},
    # T5: preregistration -> results (0.23.0)
    "prereg_item_unreported": {"check": "T5", "level": "FAIL", "subject": "R2", "phase": "D",
                               "what": "a robustness check with no log row and no amendment"},
    # T6: brief -> records (0.23.0)
    "brief_unpointed":        {"check": "T6", "level": "FAIL", "subject": "outputs/brief_2026-12-10.md", "phase": "D",
                               "what": "a brief statement with no pointer and no [VERIFY]"},
}

RAW = "id,group,score\n1,a,3\n2,a,4\n3,b,5\n4,b,2\n"
CLEAN_DATA = "id,group,score\n1,a,3\n2,a,4\n3,b,5\n"
ANALYSIS = "# main analysis (A1)\nimport csv\nprint('table1')\n"
ROBUST = "# robustness check (R1)\nimport csv\nprint('table2')\n"
TABLE1 = "group,mean\na,3.5\nb,3.5\n"
TABLE2 = "group,mean\na,3.5\nb,5.0\n"

STATUS = """# RESEARCH_STATUS: fixture study

Status: drafting 2026-12-10; venue none; next none

## Decision log

| Date | Decision | Why | Agreed by |
|------|----------|-----|-----------|
| 2026-11-03 | score winsorised at the 99th percentile | two entry errors above the scale maximum | researcher |
"""

PREREG = """# Pre-registration v1 - fixture study   Frozen: 2026-10-01   Gate record: outputs/gates/phase-2.md

## Main analysis
A1: difference in mean score between groups | OLS | none | robust SE | SESOI 0.5

## Robustness family (run regardless of outcome, report all)
R1: drop the last unit of group b
"""


def git(project: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(project), "-c", "user.name=fixture",
                        "-c", "user.email=fixture@example.invalid", *args],
                       capture_output=True, text=True, check=True)
    return r.stdout.strip()


def write(project: Path, rel: str, text: str) -> None:
    p = project / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")


def index_text(c1: str, clean_sha8: str, rows_extra: str = "") -> str:
    head = ("| Finding id | One-line claim | Exhibit | Script (path@version) | Artifact (path) | Data version "
            "| Date | Gauntlet record | Status | Label | Narrative weight | Where cited in draft |\n"
            "|---|---|---|---|---|---|---|---|---|---|---|---|\n")
    rows = (f"| F0 | group means differ (first cut) | Table 1 | code/old.py@{c1} | outputs/table0.csv | data/raw/survey.csv | 2026-10-20 | none | superseded by F1 | | none | |\n"
            f"| F1 | group means do not differ | Table 1 | code/analysis.py@{c1} | outputs/table1.csv | data/raw/survey.csv | 2026-11-01 | outputs/gates/exhibit-F1.md | FINDING | | headline | Results |\n"
            f"| F2 | without the last unit, b is higher | Table 2 | code/robust.py@{c1} | outputs/table2.csv | data/derived/clean.csv@{clean_sha8} | 2026-11-04 | outputs/gates/exhibit-F2.md | FINDING | | sensitivity only | Results |\n")
    return "# Results index\n\n" + head + rows + rows_extra


def log_text(c1: str, clean_sha8: str) -> str:
    return ("# Results log\n\n"
            "| Date | Script (path@version) | Data version | Specification (one line) | Origin | Run by | Key numbers | Status | Index row | Interpretation |\n"
            "|---|---|---|---|---|---|---|---|---|---|\n"
            f"| 2026-11-01 | code/analysis.py@{c1} | data/raw/survey.csv | OLS, robust SE | A1 | researcher | 0.0 | kept | F1 | no difference |\n"
            f"| 2026-11-04 | code/robust.py@{c1} | data/derived/clean.csv@{clean_sha8} | OLS, last unit dropped | R1; decision 2026-11-03 | assistant 2026-11-04 claude-opus-5-5 | 1.5 | kept | F2 | sensitive to one unit |\n")


BRIEF = """# Brief 2026-12-10

- Status: Phase 4, the main analysis shows no difference between groups (F1).
- The robustness check depends on one unit (F2; outputs/gates/exhibit-F2.md).
- Decision needed: whether to report F2 as a limitation. [VERIFY] the advisor's view from the last meeting.
"""


def build_clean(project: Path) -> dict[str, str]:
    """Build the clean fixture in `project` (must not exist or be empty). Returns its commits."""
    project = project.resolve()
    with contextlib.redirect_stdout(io.StringIO()):
        if init_project.main(["--project", str(project)]) != 0:
            raise SystemExit("init_project failed")
    git(project, "config", "user.name", "fixture")
    git(project, "config", "user.email", "fixture@example.invalid")
    write(project, "data/raw/survey.csv", RAW)
    write(project, "code/analysis.py", ANALYSIS)
    write(project, "code/robust.py", ROBUST)
    git(project, "add", "-A")
    git(project, "commit", "-q", "-m", "analysis scripts")
    c1 = git(project, "rev-parse", "--short", "HEAD")
    check_project.check(project, record=True)          # the manifest of data/raw
    write(project, "data/derived/clean.csv", CLEAN_DATA)
    write(project, "outputs/table1.csv", TABLE1)
    write(project, "outputs/table2.csv", TABLE2)
    clean_sha8 = check_project.sha256(project / "data/derived/clean.csv")[:8]
    write(project, "RESEARCH_STATUS.md", STATUS)
    write(project, "outputs/preregistration_v1.md", PREREG)   # the name rules/preregistration.md gives
    write(project, "outputs/results_index.md", index_text(c1, clean_sha8))
    write(project, "outputs/results_log.md", log_text(c1, clean_sha8))
    write(project, "outputs/brief_2026-12-10.md", BRIEF)
    ledger = "path\tbytes\tsha256\trecorded\tfinding id\n"
    for rel, fid in (("outputs/table1.csv", "F1"), ("outputs/table2.csv", "F2")):
        p = project / rel
        ledger += f"{rel}\t{p.stat().st_size}\t{check_project.sha256(p)}\t2026-11-04\t{fid}\n"
    write(project, "outputs/ARTIFACTS.tsv", ledger)
    git(project, "add", "-A")
    git(project, "commit", "-q", "-m", "results and records")
    return {"c1": c1, "clean_sha8": clean_sha8}


def _replace(project: Path, rel: str, old: str, new: str) -> None:
    p = project / rel
    text = p.read_text(encoding="utf-8")
    if text.count(old) != 1:
        raise SystemExit(f"fixture: {old!r} found {text.count(old)} times in {rel}")
    write(project, rel, text.replace(old, new))


def plant(project: Path, name: str, commits: dict[str, str]) -> None:
    """Plant one break in a clean fixture built by build_clean()."""
    project = project.resolve()
    c1 = commits["c1"]
    idx, log = "outputs/results_index.md", "outputs/results_log.md"
    if name == "script_absent":
        _replace(project, idx, f"code/analysis.py@{c1}", f"code/missing.py@{c1}")
    elif name == "version_not_commit":
        _replace(project, idx, f"code/analysis.py@{c1}", "code/analysis.py@deadbee")
    elif name == "script_not_at_version":
        write(project, "code/robust2.py", ROBUST)
        git(project, "add", "code/robust2.py")
        git(project, "commit", "-q", "-m", "a script added after c1")
        _replace(project, idx, f"code/robust.py@{c1}", f"code/robust2.py@{c1}")
    elif name == "script_changed_since":
        write(project, "code/analysis.py", ANALYSIS + "print('changed')\n")
        git(project, "commit", "-q", "-am", "analysis changed after the row")
    elif name == "artifact_absent":
        (project / "outputs/table1.csv").unlink()
    elif name == "artifact_changed":
        write(project, "outputs/table1.csv", TABLE1.replace("3.5", "3.6", 1))
    elif name == "artifact_unrecorded":
        p = project / "outputs/ARTIFACTS.tsv"
        write(project, "outputs/ARTIFACTS.tsv",
              "".join(l for l in p.read_text(encoding="utf-8").splitlines(keepends=True) if "table2.csv" not in l))
    elif name == "data_not_in_manifest":
        _replace(project, idx, "| outputs/table1.csv | data/raw/survey.csv |", "| outputs/table1.csv | data/raw/other.csv |")
    elif name == "raw_data_changed":
        write(project, "data/raw/survey.csv", RAW + "5,b,9\n")
    elif name == "derived_data_changed":
        write(project, "data/derived/clean.csv", CLEAN_DATA + "4,b,2\n")
    elif name == "data_free_text":
        _replace(project, idx, f"| data/derived/clean.csv@{commits['clean_sha8']} | 2026-11-04 |", "| v2 (November) | 2026-11-04 |")
    elif name == "log_run_by_empty":
        _replace(project, log, "| A1 | researcher |", "| A1 |  |")
    elif name == "log_decision_unlogged":
        _replace(project, log, "R1; decision 2026-11-03", "R1; decision 2026-11-09")
    elif name == "log_plan_id_unknown":
        _replace(project, log, "| A1 | researcher |", "| A9 | researcher |")
    elif name == "superseded_row_broken":
        pass  # F0's script code/old.py never existed: the clean fixture already holds this case
    elif name == "prereg_item_unreported":
        _replace(project, "outputs/preregistration_v1.md", "R1: drop the last unit of group b\n",
                 "R1: drop the last unit of group b\nR2: a placebo outcome (the id column)\n")
    elif name == "brief_unpointed":
        _replace(project, "outputs/brief_2026-12-10.md", "- Decision needed:",
                 "- The effect is robust across specifications.\n- Decision needed:")
    else:
        raise SystemExit(f"unknown break: {name}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("folder", nargs="?")
    ap.add_argument("--plant", choices=sorted(PLANTED))
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args(argv)
    if a.list:
        for n, k in PLANTED.items():
            print(f"{n:24} {k['phase']} {k['check']:3} {k['level']:6} {k['subject']:30} {k['what']}")
        return 0
    if not a.folder:
        ap.error("a folder is needed")
    target = Path(a.folder)
    if target.exists() and any(target.iterdir()):
        ap.error(f"{target} is not empty")
    commits = build_clean(target)
    if a.plant:
        plant(target, a.plant, commits)
    print(f"built {target}" + (f" with {a.plant}" if a.plant else " (clean)"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
