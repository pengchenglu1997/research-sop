#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Readability scan for the 'Readability first' rule (is-academic-writer).

Heuristic only: flags candidates for a human judgment pass. Per section it reports
sentence length, qualifier-marker density, sentences ending on a caveat, and, per
paragraph, whether the first sentence carries a number and whether the paragraph ends
on a caveat. Writes a clean-text copy of each input for reading.

Usage:
  python readability_scan.py --in <file> [<file> ...] [--out outputs/reviews/readability]
                             [--status-words "registered,exploratory,post hoc"]
                             [--strip-macros todo,hl] [--profile auto]

Input: .tex (a main file is flattened), .md, .txt, .docx or .pdf, read by textsplit.py.
Sections are the first-level headings the splitter finds; a file without headings is one
section. Each section's text goes through textsplit.prose() (table rows, captions and
label blocks out) and its sentences are split with the same splitter and the same
STAT_MIN_WORDS minimum sentence_metrics.py uses, words counted by textsplit.count_words,
so the ">40 words" list here and the share in a ceiling check agree on one draft; what
prose() dropped is written under each section. Output in --out: scan_report.md and
<stem>.clean.txt per input.
--status-words adds a project's own design-status vocabulary to the qualifier markers
and to the caveat endings ("as an exploratory ..."); by default none is counted.

"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import textsplit  # noqa: E402

QUAL = [
    r'\balthough\b', r'\bthough\b', r'\bwhile\b', r'\bbut\b', r'\bexcept\b', r'\bunless\b',
    r'\brather than\b', r'\bonly\b', r'\bnot\b', r'\bno\b', r'\bnever\b', r'\bnor\b',
    r'\bmay\b', r'\bmight\b', r'\bcould\b', r'\bpossibly\b', r'\bin part\b', r'\bpartly\b',
    r'\bat most\b', r'\bat least\b', r'\bbeyond\b', r'\bbelow\b', r'\bwithin\b', r'\bunder\b',
    r'\bwithout\b', r'\bwhether\b', r'\bbound', r'\bconsistent with\b', r'\bsuggest',
    r'\binterpretable\b', r'\bdoes not\b', r'\bdid not\b', r'\bcannot\b', r'\bneither\b',
]
# markers that, opening the last clause, make a sentence end on its caveat
TAIL_BASE = (
    r'although|though|but|except|unless|rather than|not\b|no\b|only\b|nor\b|without|'
    r'which (does|did|is|was) not|on a null|beyond|below|at most|so long as|provided|if\b|'
    r'until|and not|and do(es)? not|and did not|while|whereas|in (one|two|three|four|five|six|seven) of|'
    r'under the|within|as (a|an) bound|with no\b|none\b|neither')


def build_patterns(status_words: list[str]):
    qual = QUAL + [r'\b' + r'\s+'.join(map(re.escape, w.split())) + r'\b' for w in status_words]
    tail = TAIL_BASE
    if status_words:
        tail += r'|as (a|an) (' + '|'.join(r'\s+'.join(map(re.escape, w.split())) for w in status_words) + r')'
    return re.compile('|'.join(qual), re.I), re.compile(r'^\s*(' + tail + r')', re.I)


def tail_clause(s):
    body = s.rstrip('.?!')
    body = re.sub(r'\([^()]*\)\s*$', '', body).rstrip(' ,')
    cut = max(body.rfind(','), body.rfind(';'), body.rfind(':'))
    return body[cut + 1:] if cut >= 0 else body


def units(text: str, profile: str) -> list[tuple[str, str]]:
    secs = [s for s in textsplit.find_sections(text, profile) if s["level"] == 1]
    if not secs:
        return [("", text)]
    lines = text.split("\n")
    src = getattr(text, "source", None)   # each unit keeps the document's source for prose()
    return [(((s.get("number") or "") + " " + s["name"]).strip(),
             textsplit.tagged(textsplit.section_text(lines, s, exclusive=False), src))
            for s in secs]


def scan(name, text, out, qual_re, tail_re):
    dropped = textsplit.new_dropped()
    paras = [p for p in textsplit.paragraphs(textsplit.prose(text, dropped)) if textsplit.count_words(p) >= 8]
    all_s, long_s, qual_s, tail_s, para_rows, words = 0, [], [], [], [], 0
    for pi, p in enumerate(paras, 1):
        ss = textsplit.split_sentences(p, min_words=textsplit.STAT_MIN_WORDS)
        for si, s in enumerate(ss, 1):
            n = textsplit.count_words(s)
            words += n
            all_s += 1
            q = len(qual_re.findall(s))
            tid = f'P{pi}.S{si}'
            if n > 40:
                long_s.append((tid, n, q, s))
            if q >= 3:
                qual_s.append((tid, n, q, s))
            if tail_re.match(tail_clause(s)):
                tail_s.append((tid, n, q, s))
        first_num = bool(re.search(r'\d', ss[0])) if ss else False
        last_tail = bool(ss) and bool(tail_re.match(tail_clause(ss[-1])))
        para_rows.append((pi, len(ss), first_num, last_tail, ss[0][:110] if ss else ''))
    out.write(f'## {name}: {len(paras)} paragraphs, {all_s} sentences, {words} words, '
              f'mean {words / max(all_s, 1):.1f} w/sentence\n')
    out.write(f'- sentences > 40 words: {len(long_s)}; with >= 3 qualifier markers: {len(qual_s)}; '
              f'ending on a caveat (candidate): {len(tail_s)}\n')
    out.write(f'- paragraphs ending on a caveat (candidate): {sum(r[3] for r in para_rows)}/{len(para_rows)}; '
              f'paragraphs whose first sentence has a number: {sum(r[2] for r in para_rows)}/{len(para_rows)}\n')
    dl = textsplit.dropped_line(dropped)
    out.write(f'- {dl}\n\n' if dl else '- prose filter dropped nothing\n\n')
    out.write('### Paragraph openings\n')
    for pi, n, fnum, lt, head in para_rows:
        out.write(f'- P{pi} ({n} s){" [num]" if fnum else ""}{" [ends-caveat]" if lt else ""}: {head}\n')
    for title, rows in [('Long (>40 w)', long_s), ('Qualifier-dense (>=3 markers)', qual_s),
                        ('Ends on caveat (candidate)', tail_s)]:
        out.write(f'\n### {title}\n')
        for tid, n, q, s in rows:
            out.write(f'- {tid} [{n}w, q{q}] {s}\n')
    out.write('\n\n')
    return paras


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Readability candidates per section.")
    ap.add_argument("--in", dest="inputs", nargs="+", required=True)
    ap.add_argument("--out", default="outputs/reviews/readability")
    ap.add_argument("--status-words", default="", help="comma-separated design-status words to count as qualifiers")
    ap.add_argument("--strip-macros", default="", help="comma-separated LaTeX macros to drop with their arguments")
    ap.add_argument("--profile", default="auto", choices=textsplit.PROFILES)
    a = ap.parse_args(argv)
    status_words = [w.strip() for w in a.status_words.split(",") if w.strip()]
    strip = [m.strip().lstrip("\\") for m in a.strip_macros.split(",") if m.strip()]
    qual_re, tail_re = build_patterns(status_words)
    out_dir = Path(a.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    report = out_dir / "scan_report.md"
    with report.open("w", encoding="utf-8") as out:
        out.write("# Readability scan\n\nsplitter: %s; status words: %s\n\n" % (
            textsplit.SPLITTER_VERSION, ", ".join(status_words) or "none"))
        for f in a.inputs:
            p = Path(f)
            text = textsplit.read_any(p, strip_macros=strip)
            for w in textsplit.input_warnings(text):
                out.write("WARNING (%s): %s.\n\n" % (p.name, w))
                print("WARNING (%s): %s." % (p.name, w))
            clean_paras = []
            for sec, body in units(text, a.profile):
                clean_paras += scan(p.name + (" | " + sec if sec else ""), body, out, qual_re, tail_re)
            with (out_dir / (p.stem + ".clean.txt")).open("w", encoding="utf-8") as w:
                for i, para in enumerate(clean_paras, 1):
                    w.write(f'[P{i}] {para}\n\n')
    print("report -> %s" % report)
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # a legacy console code page must not crash a print
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
