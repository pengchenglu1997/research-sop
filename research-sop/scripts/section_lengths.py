#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Words per section of a manuscript, optionally compared with a budget.

Usage:
  python section_lengths.py <file> [--budget budget.json] [--map "Heading=role;Heading2=role"]
                            [--profile auto] [--strip-macros todo,hl]

Supports .md (# headings), .tex (the main file: \\input, \\include, \\subfile and \\import
are followed, % comments dropped, \\section{..} and \\subsection{..} are headings and the
abstract environment is its own section), .docx (Title and Heading 1-3 styles), .pdf, and
.txt (numbered or known headings, as textsplit.py detects them in PDF text).
Prints: section | words | share; with --budget, adds budget | ratio | flag (±25% -> MAJOR).
Roles in the budget JSON are matched by the --map argument or by heading keywords. A
subsection counts toward its parent's role (a mapped parent passes its mapped role on),
except that a Limitations, Conclusion or Ethics subsection keeps its own.
Warnings: a LaTeX input that cannot be found (the total is then marked UNDERCOUNT, never
ok), low coverage, and the textsplit.structure_warnings of the parse.
"""
import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import textsplit  # noqa: E402  (one reader and heading detector for every format)

WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’\-]*")


def words(text):
    return len(WORD.findall(text))


def mapped_roles(secs, explicit):
    """Role per section: an explicit --map match first; else the parent's mapped role for
    a subsection (unless its own role is one textsplit keeps); else textsplit's role."""
    out, stack = [], []  # stack of (level, mapped role or None)
    for s in secs:
        while stack and stack[-1][0] >= s["level"]:
            stack.pop()
        name = s["name"].lower()
        hit = next((v for k, v in explicit.items() if k.strip() and k.strip().lower() in name), None)
        parent = next((r for _, r in reversed(stack) if r), None)
        if hit:
            role = hit
        elif parent and not textsplit.kept_role(s["name"]):
            role = parent
        else:
            role = s.get("role")
        out.append(role)
        stack.append((s["level"], hit or (parent if role == parent else None)))
    return out


def sections_of(path, profile, explicit, strip=()):
    """[(heading, role or None, words)], FRONT first, the document's word count and its text."""
    text = textsplit.read_any(path, strip_macros=strip)
    lines = text.split("\n")
    secs = textsplit.find_sections(text, profile)
    first = secs[0]["start"] if secs else len(lines)
    rows = [("FRONT", None, words("\n".join(lines[:first])))]
    roles = mapped_roles(secs, explicit) if explicit else [s.get("role") for s in secs]
    for s, role in zip(secs, roles):
        name = ((s.get("number") or "") + " " + s["name"]).strip()
        rows.append((name, role, words(textsplit.section_text(lines, s))))
    return rows, words(text), text, secs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--budget")
    ap.add_argument("--map", default="")
    ap.add_argument("--profile", default="auto", choices=textsplit.PROFILES)
    ap.add_argument("--strip-macros", default="", help="LaTeX macros to drop with their arguments (comma-separated)")
    a = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    explicit = dict(kv.split("=", 1) for kv in a.map.split(";") if "=" in kv)
    strip = [m.strip().lstrip("\\") for m in a.strip_macros.split(",") if m.strip()]
    rows, doc_words, text, secs = sections_of(Path(a.file), a.profile, explicit, strip)
    total = sum(c for _, _, c in rows) or 1
    headed = sum(c for h, _, c in rows if h != "FRONT")
    missing_inputs = list(getattr(text, "missing", ()))

    for w in textsplit.input_warnings(text):
        print("WARNING: %s." % w)
    # Coverage check. Heading detection can fail silently: a PDF text layer with no
    # recognisable headings, or a two-column extraction that interleaves columns, leaves
    # most of the document unaccounted while the per-section table still looks plausible.
    coverage = headed / doc_words if doc_words else 1.0
    if coverage < 0.85:
        print("WARNING: only %d of %d words (%.0f%%) fell under a recognised heading."
              % (headed, doc_words, 100 * coverage))
        print("         Section numbers below are NOT trustworthy. Likely causes: a PDF text")
        print("         layer with no heading structure, a two-column extraction, or heading")
        print("         styles this parser does not match. Supply --map or --profile, convert to")
        print("         Markdown, or measure page positions instead; do not report these figures.\n")
    for w in textsplit.structure_warnings(text, secs):
        if not w.startswith("coverage"):
            print("WARNING: %s." % w)
    budget = json.loads(Path(a.budget).read_text(encoding="utf-8")) if a.budget else None
    roles = {}
    print("%-45s %7s %6s" % ("section", "words", "share"))
    for h, r, c in rows:
        if c == 0:
            continue
        if r:
            roles[r] = roles.get(r, 0) + c
        print("%-45s %7d %5.1f%%" % (h[:45], c, 100.0 * c / total))
    print("%-45s %7d" % ("TOTAL", total))
    if budget:
        print("\nBy role vs budget:")
        for r, spec in budget.get("sections", {}).items():
            b = spec.get("budget", 0)
            actual = roles.get(r, 0)
            ratio = actual / b if b else 0
            flag = "" if 0.75 <= ratio <= 1.25 else ("MAJOR over" if ratio > 1.25 else "MAJOR under")
            if actual == 0 and b:
                flag = "MISSING"
            print("  %-14s budget %6d  actual %6d  ratio %4.2f  %s" % (r, b, actual, ratio, flag))
        lim = budget.get("total_words")
        if lim:
            if total > lim:
                verdict = "CRITICAL over"
            elif missing_inputs:
                verdict = "UNDERCOUNT: %d input(s) not found, so the total is not checked" % len(missing_inputs)
            else:
                verdict = "ok"
            print("  total %d vs limit %d -> %s" % (total, lim, verdict))
    return 0


if __name__ == "__main__":
    sys.exit(main())
