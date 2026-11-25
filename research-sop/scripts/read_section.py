#!/usr/bin/env python3
"""Print one section of a Markdown file: the locator a route names (a file plus a heading).

A route that needs one section of a home file (researcher profile §Portfolio, one entry of the
idea log) reads that section alone instead of the whole file (<plugin>/rules/data-homes.md,
"Reading one section"). The section is the heading whose text starts with HEADING (case and
surrounding spaces ignored, any level), up to the next heading of the same or a higher level.
Every matching section is printed, in file order, so a date prefix prints each entry of that
date.

Usage:
  python read_section.py FILE HEADING
  python read_section.py FILE --list        # the headings, with their levels and line numbers
Exit 0 when a section was printed (or --list ran), 1 when no heading matches (the headings
are listed on stderr), 2 when the file cannot be read.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")


def headings(lines: list[str]) -> list[tuple[int, int, str]]:
    """(line index, level, text) of every heading outside a fenced block."""
    out, fence = [], False
    for i, ln in enumerate(lines):
        if ln.lstrip().startswith("```"):
            fence = not fence
            continue
        m = None if fence else HEADING.match(ln)
        if m:
            out.append((i, len(m.group(1)), m.group(2)))
    return out


def sections(text: str, wanted: str) -> list[str]:
    lines = text.replace("\r\n", "\n").split("\n")
    hs = headings(lines)
    key = " ".join(wanted.split()).lower().lstrip("§")
    out = []
    for n, (i, level, name) in enumerate(hs):
        if not " ".join(name.split()).lower().startswith(key):
            continue
        end = next((j for j, lv, _ in hs[n + 1:] if lv <= level), len(lines))
        out.append("\n".join(lines[i:end]).rstrip())
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("file", type=Path)
    ap.add_argument("heading", nargs="?")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    try:
        text = a.file.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as e:
        print(f"read_section: cannot read {a.file}: {e}", file=sys.stderr)
        return 2
    lines = text.replace("\r\n", "\n").split("\n")
    if a.list or not a.heading:
        for i, level, name in headings(lines):
            print(f"{i + 1}: {'#' * level} {name}")
        return 0
    found = sections(text, a.heading)
    if not found:
        print(f"read_section: no heading of {a.file} starts with {a.heading!r}; its headings:", file=sys.stderr)
        for i, level, name in headings(lines):
            print(f"  {'#' * level} {name}", file=sys.stderr)
        return 1
    print("\n\n".join(found))
    return 0


if __name__ == "__main__":
    sys.exit(main())
