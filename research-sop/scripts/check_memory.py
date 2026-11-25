#!/usr/bin/env python3
"""Check an auto-memory index against the write-path rule (behaviour-rules.md rule 9, in the plugin's rules/ folder).

Auto-memory keeps only the current focus and where to look. A fact with another home (a
rule, a preference that holds in every project, a paper's state) is written there and the
index keeps at most a pointer. This script reads the one index file it is given; it never
lists or opens the directory around it (behaviour-rules.md rule 8).

Fails on:
  long_line   an entry longer than --max-chars (default 200)
  hash        a hex string of 7 or more characters with a letter and a digit (a commit or
              file hash, git's short form included: paper state)
  too_many    more than --max-entries entries (default 30)
  unlinked    an entry with no link and no "POINTER" marker
Usage: python "<plugin>/scripts/check_memory.py" <path of MEMORY.md> [--max-chars N] [--max-entries N]
Exit 0 when clean, 1 on any violation, 2 when the file cannot be read.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ENTRY = re.compile(r"^\s*[-*]\s+")
HEX = re.compile(r"(?<![0-9A-Za-z])(?=[0-9a-f]*[a-f])(?=[0-9a-f]*\d)[0-9a-f]{7,}(?![0-9A-Za-z])")
LINK = re.compile(r"\]\([^)]+\)")


def check(text: str, max_chars: int, max_entries: int) -> list[tuple[int, str, str]]:
    out = []
    entries = 0
    for i, ln in enumerate(text.splitlines(), 1):
        if not ENTRY.match(ln):
            continue
        entries += 1
        if len(ln) > max_chars:
            out.append((i, "long_line", f"{len(ln)} characters"))
        if HEX.search(ln):
            out.append((i, "hash", HEX.search(ln).group(0)))
        if not LINK.search(ln) and "POINTER" not in ln:
            out.append((i, "unlinked", ln.strip()[:80]))
    if entries > max_entries:
        out.append((0, "too_many", f"{entries} entries (max {max_entries})"))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("index", help="the MEMORY.md file to check")
    ap.add_argument("--max-chars", type=int, default=200)
    ap.add_argument("--max-entries", type=int, default=30)
    a = ap.parse_args()
    try:
        text = Path(a.index).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        print(f"cannot read {a.index}: {e}")
        return 2
    problems = check(text, a.max_chars, a.max_entries)
    for line, kind, detail in problems:
        print(f"{a.index}:{line}: {kind}: {detail}")
    print(f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # a legacy console code page must not crash a print
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
