#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Number a manuscript's sentences deterministically, so that readers can refer to the same ids.

Two readers of one manuscript get the same sentence ids, so their findings can be joined by id
instead of by each model's own count.
It writes nothing but the numbered list and makes no judgment.

Reading, sections and sentences all come from textsplit.py (the kit's one reader, section
detector and sentence splitter): read_any() reads the file (.tex flattened and cleaned,
.md/.txt as is, .docx and .pdf through their readers), find_sections() finds the headings,
each section's own text (section_text, without its subsections) goes through prose()
(boilerplate, table rows and captions removed; the count of what was dropped is printed as
a comment line) and split_sentences() cuts it.

Output, one line per sentence, tab-separated:
  S<section-index>.<n> <TAB> <section title> <TAB> <sentence>
<section-index> is the section's position among all detected sections in document order,
from 1; S0 is the text before the first heading (or the whole text when no heading is
found). <n> counts the section's sentences from 1. Whitespace inside a sentence (line
breaks, tabs) is written as one space. Ids depend only on the file's text and the splitter
version, so a rerun on the same file gives the same ids, and --section does not renumber.
Lines starting with "#" are comments: the first names the file, textsplit.SPLITTER_VERSION
and the sha256 of the file's bytes (for .tex, the main file only; \\input files are read
but not hashed); warnings follow (LaTeX inputs not found, no heading detected, no section
matched); the last line is the count:
  # sentences: <N> in <K> sections
The references section (role "references") is left out unless --section names it.

Usage:
  python number_sentences.py MANUSCRIPT [--out FILE] [--section NAME ...]
      --section NAME   keep only sections whose title contains NAME (case-insensitive) or
                       whose textsplit role is NAME (intro, results, discussion, ...);
                       repeatable, and one flag may take several names
      --out FILE       write the list here (UTF-8) instead of stdout
Exit codes: 0 written; 2 bad arguments or an unreadable manuscript.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import textsplit  # noqa: E402  (the kit's one splitter and reader)

SKIP_ROLES = {"references"}
_WS = re.compile(r"\s+")


def title_of(section: dict) -> str:
    return _WS.sub(" ", ((section.get("number") or "") + " " + (section.get("name") or "")).strip())


def numbered(text: str, wanted: list[str] | None = None) -> tuple[list[tuple[str, str, str]], dict, list[dict]]:
    """([(id, section title, sentence)], prose() drop record, sections) for a read_any text."""
    src = getattr(text, "source", None)
    lines = text.split("\n")
    secs = textsplit.find_sections(text)
    parts: list[tuple[int, str, dict | None, str]] = []
    first = secs[0]["start"] if secs else len(lines)
    if first > 0:
        parts.append((0, "(before the first heading)" if secs else "(no heading)", None,
                      "\n".join(lines[:first])))
    for i, s in enumerate(secs, 1):
        parts.append((i, title_of(s), s, textsplit.section_text(lines, s)))
    keys = [w.lower() for w in wanted or [] if w.strip()]
    dropped = textsplit.new_dropped()
    rows: list[tuple[str, str, str]] = []
    for idx, title, sec, body in parts:
        role = (sec or {}).get("role")
        if keys:
            if not any(k in title.lower() or k == (role or "") for k in keys):
                continue
        elif role in SKIP_ROLES:
            continue
        d = textsplit.new_dropped()
        clean = textsplit.prose(textsplit.tagged(body, src), d)
        textsplit.merge_dropped(dropped, d)
        n = 0
        for sent in textsplit.split_sentences(clean):
            sent = _WS.sub(" ", sent).strip()
            if not sent:
                continue
            n += 1
            rows.append((f"S{idx}.{n}", title, sent))
    return rows, dropped, secs


def render(path: Path, rows: list[tuple[str, str, str]], dropped: dict, warnings: list[str]) -> str:
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    out = [f"# number_sentences: {path.name}\tsplitter: {textsplit.SPLITTER_VERSION}\tsha256: {digest}"]
    out += [f"# WARNING: {w}" for w in warnings]
    dl = textsplit.dropped_line(dropped)
    if dl:
        out.append(f"# {dl}")
    out += ["\t".join(r) for r in rows]
    n_secs = len({r[0].split(".")[0] for r in rows})
    out.append(f"# sentences: {len(rows)} in {n_secs} sections")
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("manuscript", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--section", action="extend", nargs="+", default=[], metavar="NAME")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    if not a.manuscript.is_file():
        print(f"number_sentences: not a file: {a.manuscript}", file=sys.stderr)
        return 2
    try:
        text = textsplit.read_any(a.manuscript)
    except Exception as e:  # a reader's own failure (a broken .docx, no pymupdf for .pdf)
        print(f"number_sentences: cannot read {a.manuscript}: {e}", file=sys.stderr)
        return 2
    rows, dropped, secs = numbered(text, a.section)
    warnings = list(textsplit.input_warnings(text))
    if not secs:
        warnings.append("no heading detected; every sentence is under S0")
    if a.section and not rows:
        warnings.append("no section matched --section " + ", ".join(a.section))
    result = render(a.manuscript, rows, dropped, warnings)
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(result, encoding="utf-8")
        print(f"{len(rows)} sentences -> {a.out}")
    else:
        sys.stdout.write(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
