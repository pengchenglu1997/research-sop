#!/usr/bin/env python3
"""Compare every copy of a paper's status with its one home (rules/paper-state.md).

The home is the paper's RESEARCH_STATUS.md, named in project profile §papers:
  - <key> — <working title> — <venue> — <word> <YYYY-MM-DD> — home <path>
Its first lines carry
  Status: <word> <YYYY-MM-DD>; venue <venue>; next <event> <date | none>

Every copy is read strictly: it must OPEN with a status word (synonyms allowed, below),
optionally followed by a date. Nothing later in the text is read, so negations, history in
the same cell and prose never decide. A copy that does not open that way is a note
(`unparsed`), never a guessed drift.

Rules, per paper:
  no_papers   the project profile has no §papers entries in the contract form (nothing else runs)
  bad_entry   a §papers line that is not in the contract form (for example, no home)
  no_home     the home file does not exist
  untracked   the home is not in its repository's HEAD commit (a worktree cleanup loses it)
  no_status   the home has no Status: line with a vocabulary word and a date
  profile     project profile §papers: another word, date or venue than the home
  researcher  researcher profile §Own papers (the row whose Key is the key): another word or
              date in the Status cell, or another venue in the Venue cell
  memory      the paper's pointer line in the given memory index (a line whose link text names
              the key) opens, after its dash, with another word or date
  history     the home holds a decision (accepted, rejected, desk-rejected, revise) but no row
              of the venue profile's History table names the key with that word
  no_route    (note) the home's word is rejected, desk-rejected or withdrawn and project profile
              §venue_chain is missing or does not name the key, so a route has no candidates
  missing_record (note) a decision or gate record that the home or the researcher row cites as
              a backticked path under outputs/reviews/ or outputs/gates/ exists under neither
              the home's folders nor the project root
Notes (exit 0 on their own): unparsed, no_venue_profile, no_researcher_row, no_file, no_route,
missing_record.

Status words: idea, drafting, submitted, under-review, revise, accepted, rejected,
desk-rejected, withdrawn, shelved, published. Read as synonyms at the opening: "under
review", "in review", "resubmitted" (= under-review; submitted and under-review are one
state), "in prep", "draft" (= drafting), "R&R", "major/minor revision(s)", "revise and
resubmit" (= revise), "idea stage" (= idea), "parked" (= shelved), "desk reject(ed)".
Venues compare on their first name token (an "ACM", "IEEE" or "the" prefix skipped) and,
when both give one, the year.

Reads only the files named: the project file, each home, the researcher profile, the one
memory index passed with --memory, and the venue profiles. It never lists a directory
around them (behaviour-rules rule 8).

Usage: python check_status.py --project <project root>
           [--researcher <researcher.md>] [--memory <MEMORY.md>] [--venues <venues dir>] [--json]
Exit 0 when no drift (notes allowed), 1 on any drift, 2 when the project file cannot be read.

Open questions (rules/report.md, "Open questions"): with --questions it reads instead the
table under `## Open questions` of <project>/RESEARCH_STATUS.md and the table under `## Open`
of <home>/open-questions.md (--home-questions overrides the path), and prints every open row
with its scope, open-since date, needed-by date and default. A row is `due` when its needed-by
date is a date no more than 7 days after today (--today overrides the date), `no date` when
the cell is `none` or empty, `bad date` when it is something else. Due rows come first, then
a count. Exit 0 (it reports; it decides nothing), 2 when neither file can be read.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

WORDS = ("idea", "drafting", "submitted", "under-review", "revise", "accepted", "rejected",
         "desk-rejected", "withdrawn", "shelved", "published")
# (pattern at the opening of a copy, canonical word); longest forms first
OPENERS = [
    (r"desk[- ]?reject(?:ed|ion)?", "desk-rejected"),
    (r"revise and resubmit|r&r|(?:major|minor) revisions?|revisions? requested|revise", "revise"),
    (r"under[- ]review|in review|re-?submitted|submitted", "under-review"),
    (r"reject(?:ed|ion)", "rejected"),
    (r"accepted", "accepted"),
    (r"withdrawn", "withdrawn"),
    (r"published", "published"),
    (r"shelved|parked", "shelved"),
    (r"in prep(?:aration)?|drafting|draft", "drafting"),
    (r"idea(?: stage)?", "idea"),
]
OPEN_RE = re.compile(r"^[\s*_`\"'(\[]*(" + "|".join(p for p, _ in OPENERS) + r")(?![\w-])", re.I)
DATE = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")
DECISIONS = {"accepted", "rejected", "desk-rejected", "revise"}
STATUS_LINE = re.compile(r"^Status:\s*([a-z-]+)\s+(\d{4}-\d{2}-\d{2})\s*;\s*venue\s+([^;]*)", re.M)
SEP = re.compile(r"\s+(?:—|–|--)\s+")
KEY_LINE = re.compile(r"^[A-Za-z0-9_]+:(?:\s|$)")
VENUE_SKIP = {"acm", "ieee", "the", "aaai"}
NO_ROUTE_WORDS = {"rejected", "desk-rejected", "withdrawn"}
RECORD_PATH = re.compile(r"`((?:[\w.-]+/)*outputs/(?:reviews|gates)/[^`\s]+)`")


def canon(word: str | None) -> str | None:
    return "under-review" if word == "submitted" else word


def opening(text: str) -> tuple[str | None, str | None]:
    """(status word, date) a copy opens with; (None, None) when it does not open with one.
    The date is the first ISO date in the opening clause: within 40 characters after the
    word and before any ';'."""
    m = OPEN_RE.match(text or "")
    if not m:
        return None, None
    tok = m.group(1).lower()
    word = next(w for p, w in OPENERS if re.fullmatch(p, tok, re.I))
    d = DATE.search(re.split(r"[;|]", text[m.end():m.end() + 40])[0])  # the date belongs to the opening clause
    return canon(word), (d.group(1) if d else None)


def venue_key(v: str | None) -> tuple[str | None, str | None]:
    toks = re.findall(r"[A-Za-z][A-Za-z0-9&]*|\d{4}", v or "")
    name = next((t.lower() for t in toks if not t.isdigit() and t.lower() not in VENUE_SKIP), None)
    year = next((t for t in toks if t.isdigit()), None)
    return name, year


def venue_differs(a: str | None, b: str | None) -> bool:
    (na, ya), (nb, yb) = venue_key(a), venue_key(b)
    if not na or not nb:
        return False
    return na != nb or (ya is not None and yb is not None and ya != yb)


def project_entries(text: str) -> tuple[list[dict], list[str]]:
    """Entries of project profile §papers, parsed from the right:
    key — title (may contain dashes) — venue — status — home <path>. Returns (entries, bad lines)."""
    m = re.search(r"^## Project profile\b.*?(?=^## |\Z)", text, re.S | re.M)
    if not m:
        return [], []
    lines = m.group(0).splitlines()
    start = next((i for i, ln in enumerate(lines) if re.match(r"^papers:", ln)), None)
    if start is None:
        return [], []
    entries, bad = [], []
    for ln in lines[start + 1:]:
        if KEY_LINE.match(ln):
            break
        e = re.match(r"^\s*-\s+(.+?)\s*$", ln)
        if not e:
            continue
        parts = SEP.split(e.group(1))
        if len(parts) < 4 or not re.match(r"home:?\s", parts[-1], re.I):
            bad.append(ln.strip())
            continue
        home = re.sub(r"^home:?\s+", "", parts[-1], flags=re.I).strip().strip("`")
        word, date = opening(parts[-2])
        entries.append({"key": parts[0].strip("`*#"), "venue": parts[-3], "status": word, "date": date,
                        "status_text": parts[-2], "home": home})
    return entries, bad


def tracked(path: Path) -> bool | None:
    """True if the file is in HEAD of its repository, False if not, None outside a repository
    or without git. Decided on return codes, so git's message language does not matter."""
    try:
        inside = subprocess.run(["git", "rev-parse", "--is-inside-work-tree"], cwd=path.parent,
                                capture_output=True, text=True)
        if inside.returncode != 0:
            return None
        p = subprocess.run(["git", "cat-file", "-e", f"HEAD:./{path.name}"], cwd=path.parent,
                           capture_output=True, text=True)
    except OSError:
        return None
    return p.returncode == 0


def researcher_rows(text: str) -> tuple[dict[str, dict], list[str]]:
    """Key -> {status, venue} from researcher profile §Own papers; plus keys of rows whose
    cell count does not match the header (a pipe inside a cell)."""
    m = re.search(r"^## Own papers\b.*?(?=^## |\Z)", text, re.S | re.M)
    if not m:
        return {}, []
    rows, bad, header = {}, [], None
    for ln in m.group(0).splitlines():
        if not ln.lstrip().startswith("|"):
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if header is None:
            header = [c.lower() for c in cells]
            continue
        if set("".join(cells)) <= set("-: "):
            continue
        if "key" not in header or "status" not in header:
            break
        key = cells[0].strip("`*#") if cells else ""
        if len(cells) != len(header):
            bad.append(key)
            continue
        rows[cells[header.index("key")].strip("`*#")] = {
            "status": cells[header.index("status")],
            "venue": cells[header.index("venue")] if "venue" in header else None,
            "raw": ln}
    return rows, bad


def venue_chain(text: str) -> str | None:
    """The text of project profile §venue_chain (its line and the lines under it), or None."""
    m = re.search(r"^## Project profile\b.*?(?=^## |\Z)", text, re.S | re.M)
    if not m:
        return None
    lines = m.group(0).splitlines()
    start = next((i for i, ln in enumerate(lines) if re.match(r"^venue_chain:", ln)), None)
    if start is None:
        return None
    block = [lines[start]]
    for ln in lines[start + 1:]:
        if KEY_LINE.match(ln):
            break
        block.append(ln)
    return "\n".join(block)


def missing_records(text: str, home: Path, project: Path) -> list[str]:
    """Cited decision or gate records found under neither the home's folders nor the project root."""
    root = project.resolve()
    roots = [root] + [p for p in home.parents if p == root or root in p.parents]
    return [rel for rel in dict.fromkeys(RECORD_PATH.findall(text))
            if not any((r / rel).is_file() for r in roots)]


def key_in(text: str, key: str) -> bool:
    return re.search(r"(?<![\w-])#?" + re.escape(key) + r"(?![\w-])", text, re.I) is not None


def memory_pointer_lines(lines: list[str], key: str) -> list[tuple[int, str]]:
    """The paper's pointer lines: index entries whose link text names the key."""
    out = []
    for n, ln in enumerate(lines, 1):
        m = re.match(r"^\s*[-*]\s+\[([^\]]+)\]\([^)]*\)\s*(?:—|–|--|-)\s*(.*)$", ln)
        if m and key_in(m.group(1), key):
            out.append((n, m.group(2)))
    return out


def venue_file(venues: Path, venue: str) -> Path | None:
    name, _ = venue_key(venue)
    if not name:
        return None
    f = venues / f"{name}.md"
    return f if f.is_file() else None


def history_has(profile: Path, key: str, word: str) -> bool:
    text = profile.read_text(encoding="utf-8")
    m = re.search(r"^## History\b.*?(?=^## |\Z)", text, re.S | re.M)
    if not m:
        return False
    for ln in m.group(0).splitlines():
        if not (ln.lstrip().startswith("|") and key_in(ln, key)):
            continue
        for cell in [c.strip() for c in ln.strip().strip("|").split("|")]:
            if opening(cell)[0] == word:
                return True
    return False


def check(project: Path, researcher: Path | None, memory: Path | None, venues: Path | None) -> list[dict]:
    text = (project / "RESEARCH_STATUS.md").read_text(encoding="utf-8")
    entries, bad = project_entries(text)
    chain = venue_chain(text)
    out: list[dict] = [{"key": "-", "rule": "bad_entry",
                        "detail": f"project profile §papers line not in the contract form: {b[:80]}"} for b in bad]
    if not entries:
        return out + [{"key": "-", "rule": "no_papers",
                       "detail": "project profile §papers has no '- key — title — venue — status — home <path>' entries"}]
    rrows, rbad = ({}, [])
    if researcher and researcher.is_file():
        rrows, rbad = researcher_rows(researcher.read_text(encoding="utf-8"))
    elif researcher:
        out.append({"key": "-", "rule": "no_file", "detail": f"researcher profile {researcher} not found"})
    mem: list[str] = []
    if memory and memory.is_file():
        mem = memory.read_text(encoding="utf-8").splitlines()
    elif memory:
        out.append({"key": "-", "rule": "no_file", "detail": f"memory index {memory} not found"})
    if venues and not venues.is_dir():
        out.append({"key": "-", "rule": "no_file", "detail": f"venues folder {venues} not found"})
        venues = None
    for e in entries:
        key = e["key"]

        def add(rule, detail):
            out.append({"key": key, "rule": rule, "detail": detail})

        home = (project / e["home"]).resolve()
        if not home.is_file():
            add("no_home", f"{e['home']} does not exist")
            continue
        if tracked(home) is False:
            add("untracked", f"{e['home']} is not in its repository's HEAD commit")
        m = STATUS_LINE.search("\n".join(home.read_text(encoding="utf-8").splitlines()[:12]))
        if not m or m.group(1) not in WORDS:
            add("no_status", f"{e['home']} has no 'Status: <word> <YYYY-MM-DD>; venue <venue>; next ...' line")
            continue
        word, date, venue = canon(m.group(1)), m.group(2), m.group(3).strip()
        if word in NO_ROUTE_WORDS and (chain is None or not key_in(chain, key)):
            add("no_route", "project profile §venue_chain "
                + ("is missing" if chain is None else "does not name this paper")
                + f"; a {word} paper's route has no candidates")
        cited = home.read_text(encoding="utf-8") + "\n" + (rrows.get(key, {}).get("raw") or "")
        for rel in missing_records(cited, home, project):
            add("missing_record", f"cited record {rel} is under neither the home's folders nor the project root")

        def compare(rule, where, w, d, v=None):
            if w is None:
                add("unparsed", f"{where} does not open with a status word")
                return
            diffs = []
            if w != word:
                diffs.append(f"word {w} (home {word})")
            if d and d != date:
                diffs.append(f"date {d} (home {date})")
            if v is not None and venue_differs(v, venue):
                diffs.append(f"venue '{v[:40]}' (home '{venue}')")
            if diffs:
                add(rule, f"{where}: " + "; ".join(diffs))

        compare("profile", "project profile §papers", e["status"], e["date"], e["venue"])
        if key in rrows:
            w, d = opening(rrows[key]["status"])
            compare("researcher", "researcher profile §Own papers", w, d, rrows[key]["venue"])
        elif key in rbad:
            add("unparsed", "researcher profile row has a pipe inside a cell")
        elif researcher and researcher.is_file():
            add("no_researcher_row", "no researcher profile §Own papers row with this key")
        for n, rest in memory_pointer_lines(mem, key):
            w, d = opening(rest)
            if w is not None:
                compare("memory", f"memory index line {n}", w, d)
        if word in DECISIONS and venues:
            vf = venue_file(venues, venue)
            if not vf:
                add("no_venue_profile", f"no venue profile for '{venue}'; History not checked")
            elif not history_has(vf, key, word):
                add("history", f"{vf.name} History has no row naming {key} as {word}")
    return out


NOTES = {"unparsed", "no_venue_profile", "no_researcher_row", "no_file", "no_route", "missing_record"}


def research_home() -> Path | None:
    """The researcher's data folder: the one line of ~/.claude/research-home, or None."""
    f = Path.home() / ".claude" / "research-home"
    try:
        text = f.read_text(encoding="utf-8-sig").strip()
    except OSError:
        return None
    return Path(text) if text else None


DUE_WITHIN_DAYS = 7


def table_rows(text: str, heading: str) -> list[dict[str, str]]:
    """The rows of the first Markdown table under the `## <heading>` line (heading matched at
    its start), keyed by the header cells in lower case; [] without the heading or a table."""
    lines = text.replace("\r\n", "\n").split("\n")
    start = next((i for i, ln in enumerate(lines)
                  if re.match(r"^##\s+" + re.escape(heading) + r"\b", ln, re.I)), None)
    if start is None:
        return []
    header, rows = None, []
    for ln in lines[start + 1:]:
        if ln.startswith("## "):
            break
        if not ln.lstrip().startswith("|"):
            if header is not None and rows:
                break
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if header is None:
            header = [c.lower() for c in cells]
        elif not re.match(r"^[\s:|-]+$", ln.strip()):
            if any(c and not c.startswith("{{") for c in cells):
                rows.append(dict(zip(header, cells)))
    return rows


def open_questions(project: Path, home_file: Path | None, today) -> tuple[list[dict], list[str]]:
    """Every open question row of the two homes with its state; the files that could not be read."""
    import datetime as dt
    out, unread = [], []
    sources = [("project", project / "RESEARCH_STATUS.md", "Open questions")]
    if home_file is not None:
        sources.append(("researcher", home_file, "Open"))
    for scope, path, heading in sources:
        try:
            text = path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError):
            unread.append(str(path))
            continue
        for row in table_rows(text, heading):
            q = row.get("question", "")
            if not q:
                continue
            need = row.get("needed by", "").strip()
            m = DATE.search(need)
            if not need or need.lower() in ("none", "—", "-"):
                state = "no date"
            elif m:
                d = dt.date.fromisoformat(m.group(1))
                state = "due" if (d - today).days <= DUE_WITHIN_DAYS else "open"
            else:
                state = "bad date"
            out.append({"scope": scope, "question": q, "default": row.get("default", ""),
                        "open_since": row.get("open since", ""), "needed_by": need or "none",
                        "state": state, "file": str(path)})
    order = {"due": 0, "bad date": 1, "open": 2, "no date": 3}
    out.sort(key=lambda r: order[r["state"]])
    return out, unread


def questions_main(a) -> int:
    import datetime as dt
    today = dt.date.fromisoformat(a.today) if a.today else dt.date.today()
    rows, unread = open_questions(a.project, a.home_questions, today)
    if len(unread) == (2 if a.home_questions is not None else 1):
        print(f"check_status: cannot read {', '.join(unread)}", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps({"rows": rows, "unread": unread}, ensure_ascii=False, indent=2))
        return 0
    for r in rows:
        print(f"[{r['state']}] ({r['scope']}) {r['question']}: open since {r['open_since'] or '?'}; "
              f"needed by {r['needed_by']}; default: {r['default']}")
    for u in unread:
        print(f"(not read: {u})")
    due = sum(r["state"] == "due" for r in rows)
    print(f"check_status: {len(rows)} open question(s), {due} due")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--project", type=Path, required=True)
    rh = research_home()
    ap.add_argument("--researcher", type=Path, default=rh / "researcher.md" if rh else None)
    ap.add_argument("--memory", type=Path)
    ap.add_argument("--venues", type=Path, default=rh / "venues" if rh else None)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--questions", action="store_true", help="list the open questions instead (rules/report.md)")
    ap.add_argument("--home-questions", type=Path, default=rh / "open-questions.md" if rh else None)
    ap.add_argument("--today", help="YYYY-MM-DD, for --questions (default: today)")
    a = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    if a.questions:
        return questions_main(a)
    try:
        found = check(a.project, a.researcher, a.memory, a.venues)
    except (OSError, UnicodeDecodeError) as e:
        print(f"check_status: cannot read a project file (it must exist and be UTF-8): {e}", file=sys.stderr)
        return 2
    drift = [f for f in found if f["rule"] not in NOTES]
    if a.json:
        print(json.dumps(found, ensure_ascii=False, indent=2))
    else:
        for f in found:
            print(f"{f['key']}: [{f['rule']}] {f['detail']}")
        print(f"check_status: {len(drift)} drift(s), {len(found) - len(drift)} note(s)")
    return 1 if drift else 0


if __name__ == "__main__":
    sys.exit(main())
