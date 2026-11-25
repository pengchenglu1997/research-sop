#!/usr/bin/env python3
"""One home per rule: fail when a registered rule's home text is restated in another file.

Reads the registry table in CONTRACT.md "## 5. Rules and their homes" (rows "| R-..."): id |
home | home anchor. The home is a kit-relative path in backticks (a note may follow it); the
home anchor is a regex that must match a paragraph of the home, which is where the rule is
stated. The check is derived from that text, not written by hand: the rule's home passage is
the paragraph the anchor matches (a heading's whole section when the anchor is a heading), and
any paragraph of another scanned file that shares a run of RUN consecutive words with it is a
restatement. Code spans (paths, file names) and item ids are dropped before comparing, so a
citation does not count. RUN = 10 was chosen against the tree of 2026-11-23 with --calibrate:
every shared run of 10 or more words was read, and each was a restatement, which was removed
at its source (a red line repeated in behaviour-rules, an insight-card rule repeated in SOP
Phase 5, a spine field repeated in two gate rows, among others); the longest shared run left
is 9 words, a citation that quotes a section title ("the kit is not installed"). The shortest
home passage is 37 words, so every registered rule pasted into another file is caught
(tools/tests/test_check_rules.py runs both bounds). A restatement in fewer than RUN identical
words, or in other words, passes: the check catches copies, not paraphrases.

Matching runs per paragraph, on lower-cased words with punctuation and markup dropped, so a
rule wrapped across lines or re-punctuated is still caught; a hit reports the paragraph's first
line. Not scanned: third-party modules, backups, the provenance record, the registry section
itself, and generated copies (a router's report block, which is a copy of rules/report.md).

Scanned: the plugin (rules/, shared/, skills/, its README and catalogue), the kit's README and
CONTRACT.md, tools/user-claude-md.md (the block every research session loads), and the data
roots' files that could restate a rule: the research-home's preferences.md and README.md and
the library's _system/CONTRACT.md, found through ~/.claude/research-home and
~/.claude/library-root, or --home and --library.

Usage: python tools/check_rules.py [--kit DIR] [--registry FILE] [--home DIR] [--library DIR]
                                   [--no-data-roots] [--calibrate]
--calibrate prints, per rule, the longest word run its home passage shares with any other
paragraph, and the shortest home passage: the two bounds RUN has to sit between.
Exit 0 when clean, 1 on any violation or a malformed registry row.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

SCAN = ["research-sop/rules", "research-sop/shared", "research-sop/skills",
        "research-sop/README.md", "CONTRACT.md", "README.md", "tools/user-claude-md.md"]
DATA_ROOT_FILES = {"home": ["preferences.md", "README.md"], "library": ["_system/CONTRACT.md"]}
SKIP_PARTS = {"__pycache__"}
SKIP_NAMES = {"PROVENANCE.md"}
REG_HEAD = r"^## 5\. Rules and their homes\s*$"
RUN = 10  # words; see the docstring and test_check_rules.py
WORD = re.compile(r"[a-z0-9]+(?:['’][a-z]+)?")
# a citation is not a restatement: code spans (paths, file names, commands) and item ids are dropped
# before the words are compared
CODE_SPAN = re.compile(r"`[^`]*`")
ITEM_ID = re.compile(r"(?<![\w-])(?:[HAS][1-9]|D-[A-Z]+|R-[A-Z-]+|X-[A-Z]+|§\s*\w+)(?![\w-])|Example \([^)]*\):?")
GENERATED = (("<!-- report:begin -->", "<!-- report:end -->"), ("<!-- units:begin -->", "<!-- units:end -->"),
             ("<!-- release:begin -->", "<!-- release:end -->"))
NEW_ITEM = re.compile(r"^\s*(?:[-*+]|\d+\.)\s|^\|")


def cell_regex(cell: str, rid: str, what: str) -> re.Pattern:
    m = re.fullmatch(r"`(.+)`", cell)
    if not m:
        sys.exit(f"registry: {rid}: the {what} must be one regex in backticks")
    return re.compile(m.group(1).replace("\\|", "|"), re.I)


def registry_rows(text: str):
    sec = re.split(REG_HEAD, text, maxsplit=1, flags=re.M)
    if len(sec) < 2:
        sys.exit("registry: no '## 5. Rules and their homes' section")
    body = re.split(r"^## ", sec[1], maxsplit=1, flags=re.M)[0]
    rows = []
    for ln in body.splitlines():
        if not ln.startswith("| R-"):
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", ln.strip().strip("|"))]
        if len(cells) != 3:
            sys.exit(f"registry: malformed row ({len(cells)} cells, want id | home | anchor): {ln[:80]}")
        rid, home, anchor = cells
        hm = re.match(r"`([^`]+)`", home)
        if not hm:
            sys.exit(f"registry: {rid}: the home must start with a path in backticks")
        rows.append((rid, hm.group(1), cell_regex(anchor, rid, "home anchor")))
    return rows


def words(text: str) -> list[str]:
    text = ITEM_ID.sub(" ", CODE_SPAN.sub(" ", text))
    return WORD.findall(text.lower().replace("’", "'"))


def scanned_files(kit: Path, roots: dict[str, Path]):
    for entry in SCAN:
        p = kit / entry
        if not p.exists():
            continue
        for f in ([p] if p.is_file() else sorted(p.rglob("*.md"))):
            if SKIP_PARTS & set(f.parts) or f.name in SKIP_NAMES or ".bak" in f.name:
                continue
            # a template is a form whose fields mirror the schema it instantiates; it states no rule
            if "templates" in f.parts or f.name.endswith("-template.md"):
                continue
            yield f.relative_to(kit).as_posix(), f
    for tag, root in roots.items():
        for name in DATA_ROOT_FILES[tag]:
            f = root / name
            if f.is_file():
                yield f"<{tag}>/{name}", f


def paragraphs(rel: str, f: Path):
    """[(first line, text, kind)] per paragraph, list item or table row (kind: para, item, row or
    heading); a heading line is a
    paragraph of its own."""
    lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
    skip = in_copy = False
    out, buf = [], []

    def flush():
        if buf:
            first = buf[0][1]
            kind = "row" if first.startswith("|") else "item" if NEW_ITEM.match(first) else "para"
            out.append((buf[0][0], " ".join(s for _, s in buf), kind))
            buf.clear()

    for i, ln in enumerate(lines + [""], 1):
        if rel == "CONTRACT.md" and ln.startswith("## "):
            skip = bool(re.match(REG_HEAD, ln))
        if any(b in ln for b, _ in GENERATED):
            in_copy = True
        if any(e in ln for _, e in GENERATED):
            in_copy = False
            continue
        if skip or in_copy:
            continue
        if ln.startswith("#"):
            flush()
            out.append((i, ln.strip(), "heading"))
        elif ln.strip():
            if NEW_ITEM.match(ln):
                flush()
            buf.append((i, ln))
        else:
            flush()
    flush()
    return out


def home_passage(paras, anchor: re.Pattern) -> str | None:
    """Where the anchor states the rule: for a heading, its section up to the next heading of the
    same or a higher level; for a list item, the item, or the whole list when the item is shorter
    than two runs (one line of a list the rule states whole, like the red lines); for a
    paragraph, the paragraph and the list that directly follows it; for a table row, the row."""
    for k, (_, text, kind) in enumerate(paras):
        if not anchor.search(" ".join(text.split())):
            continue
        if kind == "row" or (kind == "item" and len(words(text)) >= 2 * RUN):
            return text
        if kind == "heading":
            level = len(text) - len(text.lstrip("#"))
            body = []
            for _, t2, k2 in paras[k + 1:]:
                if k2 == "heading" and len(t2) - len(t2.lstrip("#")) <= level:
                    break
                body.append(t2)
            return " ".join(body)
        start = k
        if kind == "item":
            while start > 0 and paras[start - 1][2] == "item":
                start -= 1
        end = k + 1
        while end < len(paras) and paras[end][2] == "item":
            end += 1
        return " ".join(t for _, t, _ in paras[start:end])
    return None


def ngrams(ws: list[str], n: int) -> set[tuple[str, ...]]:
    return {tuple(ws[i:i + n]) for i in range(len(ws) - n + 1)}


def longest_shared_run(a: list[str], b: list[str]) -> int:
    """Length of the longest run of consecutive words the two lists share."""
    best, prev = 0, [0] * (len(b) + 1)
    for x in a:
        cur = [0] * (len(b) + 1)
        for j, y in enumerate(b, 1):
            if x == y:
                cur[j] = prev[j - 1] + 1
                if cur[j] > best:
                    best = cur[j]
        prev = cur
    return best


def data_roots(a) -> dict[str, Path]:
    if a.no_data_roots:
        return {}
    import kitlib
    out = {}
    try:
        home = a.home or kitlib.research_home()
    except SystemExit:
        home = None
    if home and Path(home).is_dir():
        out["home"] = Path(home)
    lib = a.library
    if lib is None:
        f = kitlib.claude_dir() / "library-root"
        lib = Path(f.read_text(encoding="utf-8-sig").strip()) if f.is_file() else None
    if lib and Path(lib).is_dir():
        out["library"] = Path(lib)
    return out


def problems(kit: Path, rows, files) -> list[str]:
    """Every problem of the registry `rows` over the scanned `files` [(rel, paragraphs)]."""
    by_rel = dict(files)
    out = []
    for rid, home, anchor in rows:
        if not (kit / home).exists():
            out.append(f"{rid}: home {home} does not exist")
            continue
        passage = home_passage(by_rel.get(home) or paragraphs(home, kit / home), anchor)
        if passage is None:
            out.append(f"{rid}: home anchor not found in {home} (the rule is not stated in its home)")
            continue
        grams = ngrams(words(passage), RUN)
        if not grams:
            out.append(f"{rid}: the home passage in {home} has fewer than {RUN} words; give the anchor a longer paragraph")
            continue
        for rel, paras in files:
            if rel == home:
                continue
            for line, text, _ in paras:
                hit = next((g for g in ngrams(words(text), RUN) if g in grams), None)
                if hit:
                    out.append(f"{rid}: restated outside {home}: {rel}:{line}: \"...{' '.join(hit)}...\"")
    return out


def calibrate(kit: Path, rows, files) -> None:
    by_rel = dict(files)
    shortest = None
    for rid, home, anchor in rows:
        passage = home_passage(by_rel.get(home) or paragraphs(home, kit / home), anchor) or ""
        hw = words(passage)
        shortest = len(hw) if shortest is None else min(shortest, len(hw))
        best, where = 0, ""
        for rel, paras in files:
            if rel == home:
                continue
            for line, text, _ in paras:
                n = longest_shared_run(hw, words(text))
                if n > best:
                    best, where = n, f"{rel}:{line}"
        print(f"{rid}: home passage {len(hw)} words; longest run shared elsewhere {best} ({where})")
    print(f"shortest home passage: {shortest} words; RUN = {RUN}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--kit", default=str(HERE.parent))
    ap.add_argument("--registry", help="file holding the registry section (default: <kit>/CONTRACT.md)")
    ap.add_argument("--home", type=Path, help="the research-home (default: the one ~/.claude/research-home names)")
    ap.add_argument("--library", type=Path, help="the literature library (default: the one ~/.claude/library-root names)")
    ap.add_argument("--no-data-roots", action="store_true", help="scan the kit only")
    ap.add_argument("--calibrate", action="store_true", help="print the bounds for RUN and exit")
    a = ap.parse_args()
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    kit = Path(a.kit).resolve()
    reg = Path(a.registry) if a.registry else kit / "CONTRACT.md"
    rows = registry_rows(reg.read_text(encoding="utf-8"))
    roots = data_roots(a)
    files = [(rel, paragraphs(rel, f)) for rel, f in scanned_files(kit, roots)]
    if a.calibrate:
        calibrate(kit, rows, files)
        return 0
    found = problems(kit, rows, files)
    for p in found:
        print(p)
    print(f"{len(rows)} rules, {len(files)} files scanned"
          f"{' (with ' + ', '.join(sorted(roots)) + ')' if roots else ''}, {len(found)} problem(s)")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
