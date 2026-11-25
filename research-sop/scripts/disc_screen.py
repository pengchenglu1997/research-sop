#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Discussion screen: design-status terms, negation and limit markers, calibrated verbs.

Counts, per part (Discussion, Limitations, Conclusion by default), the three lexicons of
the Discussion screen in discussion-screen.md (is-academic-writer): status terms as a raw count, the other two
per 100 words. It locates where to read; it never decides what stays.

Usage:
  python disc_screen.py <file> [<file> ...] [--parts discussion,limitations,conclusion]
                        [--markers markers.json] [--profile auto]
                        [--neg LIST] [--status LIST] [--hedge LIST]
                        [--budget budget.json] [--strip-macros todo,hl] [--json out.json]

Parts come from the section headings (textsplit.py roles; a Limitations or Conclusion
subsection of the Discussion is its own part) unless --markers gives them. A file with
no entry in the markers file falls back to the headings, with a warning, and the JSON
records the source of each file's parts.
A markers JSON, labelled manual, cuts parts by line substrings, for papers whose
Limitations or Conclusion are run-in paragraphs inside the Discussion:
  {"source": "manual",
   "documents": {"<file stem>": {
      "discussion":  {"start": "7 Discussion", "end": "8 Limitations"},
      "limitations": {"start": "8 Limitations", "end": "9 Conclusion",
                      "drop": ["line substring to leave out"],
                      "skip": [["first line of a table", "its last line"]]}}}}
A part runs from the first line containing "start" to the first later line containing
"end" (to the end of the text when "end" is null). Parts given at the top level, without
"documents", apply to every file.

Lexicons are comma-separated words or phrases; a trailing * matches any word ending.
Defaults are the lexicons discussion-screen.md prints:
  --status  design-status terms
  --neg     negation and limit markers
  --hedge   calibrated verbs
With --budget, a "discussion_screen" object {"status_max": 0, "neg_per100_max": ..,
"hedge_per100_min": ..} (copied from the venue profile) marks a part SCREEN when it has
more status terms than status_max, or more negation markers than neg_per100_max together
with fewer calibrated verbs than hedge_per100_min per 100 words. Without it, or when
discussion_screen is the profile's prose rather than an object: descriptive only.

Sentences come from textsplit.split_sentences on textsplit.prose(), with the same
STAT_MIN_WORDS minimum sentence_metrics.py uses, so the word and sentence counts here
match that script's for the same part. What prose() dropped (table rows, captions, label
blocks) is printed on stderr and filed per part in the JSON under "dropped".

"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import textsplit  # noqa: E402

# The one canonical negation lexicon: the discussion-screen.md list, which is the dm2.py variant.
NEG_DEFAULT = "not,no,cannot,only,although,though,rather than,without,neither,nor"
STATUS_DEFAULT = ("registered,preregistered,pre-registered,confirmatory,exploratory,post hoc,frozen,"
                  "SESOI,threshold,estimated,pre-specified,follow-up run,follow-up runs")
HEDGE_DEFAULT = ("may,might,could,likely,possibly,perhaps,suggest,suggests,suggested,suggesting,"
                 "appear,appears,seem,seems,arguably,potentially,tend to,tends to")
DEFAULT_PARTS = "discussion,limitations,conclusion"


def lexicon(spec: str) -> re.Pattern:
    alts = []
    for term in [t.strip() for t in spec.split(",") if t.strip()]:
        wild = term.endswith("*")
        term = term.rstrip("*")
        pat = r"\s+".join(re.escape(w) for w in term.split())
        alts.append(pat + (r"\w*" if wild else ""))
    alts.sort(key=len, reverse=True)
    return re.compile(r"\b(?:" + "|".join(alts) + r")\b", re.I) if alts else re.compile(r"(?!x)x")


def between(lines, start, end, drop=(), skip=()):
    s = next((i for i, ln in enumerate(lines) if start in ln), None)
    if s is None:
        return None
    e = len(lines)
    if end:
        e = next((i for i in range(s + 1, len(lines)) if end in lines[i]), len(lines))
    out, skipping = [], None
    for ln in lines[s:e]:
        if skipping is None:
            hit = next((pair for pair in skip if pair[0] in ln), None)
            if hit:
                skipping = hit
                if hit[1] in ln:
                    skipping = None
                continue
        else:
            if skipping[1] in ln:
                skipping = None
            continue
        if any(d in ln for d in drop):
            continue
        if re.match(r"^\s*=+\s*PAGE", ln) or re.match(r"^\s*\d{2,4}\s*$", ln):
            continue
        out.append(ln)
    return "\n".join(out)


def stats(text: str, neg: re.Pattern, status: re.Pattern, hedge: re.Pattern) -> dict | None:
    """Counts for one part, or None when it has no sentence of STAT_MIN_WORDS words; the
    prose() drop record is returned under "dropped"."""
    dropped = textsplit.new_dropped()
    ss = textsplit.split_sentences(textsplit.prose(text, dropped), min_words=textsplit.STAT_MIN_WORDS)
    w = [textsplit.count_words(s) for s in ss]
    words = sum(w)
    if not words:
        return None
    joined = " ".join(ss)
    n_status = len(status.findall(joined))
    return dict(
        words=words, sentences=len(ss), mean_words=round(words / len(ss), 1),
        share_over40=round(sum(x > 40 for x in w) / len(ss), 3),
        status_terms=n_status, status_per100=round(100 * n_status / words, 2),
        neg_per100=round(100 * len(neg.findall(joined)) / words, 2),
        hedge_per100=round(100 * len(hedge.findall(joined)) / words, 2),
        share_with_digit=round(sum(bool(re.search(r"\d", s)) for s in ss) / len(ss), 3),
        dropped=dropped,
    )


def screen(st: dict, th: dict) -> str:
    if not th or st is None:
        return ""
    status_max = th.get("status_max")
    if status_max is not None and st["status_terms"] > status_max:
        return "SCREEN (status terms)"
    nmax, hmin = th.get("neg_per100_max"), th.get("hedge_per100_min")
    if nmax is not None and hmin is not None and st["neg_per100"] > nmax and st["hedge_per100"] < hmin:
        return "SCREEN (negation without calibrated verbs)"
    return "below screen"


def parts_for(path: Path, text: str, parts: list[str], markers: dict | None, profile: str) -> tuple[dict, str]:
    """({part: text or None}, source), source being "markers (manual)" or "headings"."""
    lines = text.split("\n")
    if markers is not None:
        docs = markers.get("documents")
        spec = (docs.get(path.stem) or docs.get(path.name)) if docs else {
            k: v for k, v in markers.items() if isinstance(v, dict)}
        if spec:
            src = getattr(text, "source", None)   # each part keeps the document's source for prose()
            parts_text = {}
            for name, m in spec.items():
                got = between(lines, m["start"], m.get("end"), m.get("drop", ()), m.get("skip", ()))
                parts_text[name] = textsplit.tagged(got, src) if got is not None else None
            return parts_text, "markers (manual)"
        print("WARNING: %s has no entry in the markers file; its parts come from the headings." % path.name)
    by_role = textsplit.sections_by_role(text, textsplit.find_sections(text, profile))
    return {p: by_role.get(p) for p in parts}, "headings"


def thresholds(path: str) -> dict:
    """The budget's discussion_screen object, or {} (descriptive only) with a message when
    it is missing or is the venue profile's prose rather than an object."""
    th = json.loads(Path(path).read_text(encoding="utf-8")).get("discussion_screen")
    if th is None:
        return {}
    if not isinstance(th, dict):
        print("WARNING: discussion_screen in %s is text, not an object; write it as {\"status_max\": 0, "
              "\"neg_per100_max\": .., \"hedge_per100_min\": ..} to screen. Reported descriptively." % path)
        return {}
    return th


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Discussion screen counts.")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--parts", default=DEFAULT_PARTS)
    ap.add_argument("--markers", help="markers JSON (labelled manual)")
    ap.add_argument("--profile", default="auto", choices=textsplit.PROFILES)
    ap.add_argument("--neg", default=NEG_DEFAULT)
    ap.add_argument("--status", default=STATUS_DEFAULT)
    ap.add_argument("--hedge", default=HEDGE_DEFAULT)
    ap.add_argument("--budget", help="budget JSON whose \"discussion_screen\" object holds the venue's "
                                     "{\"status_max\": n, \"neg_per100_max\": n, \"hedge_per100_min\": n} "
                                     "(venue profile §param discussion_screen); "
                                     "missing, or written as the profile's prose: descriptive only")
    ap.add_argument("--strip-macros", default="", help="LaTeX macros to drop with their arguments (comma-separated)")
    ap.add_argument("--json", help="write the result as JSON here")
    a = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    neg, status, hedge = lexicon(a.neg), lexicon(a.status), lexicon(a.hedge)
    markers = json.loads(Path(a.markers).read_text(encoding="utf-8")) if a.markers else None
    th = thresholds(a.budget) if a.budget else {}
    strip = [m.strip().lstrip("\\") for m in a.strip_macros.split(",") if m.strip()]
    parts = [p.strip() for p in a.parts.split(",") if p.strip()]
    result, sources = {}, {}
    print("splitter: %s; parts from %s" % (textsplit.SPLITTER_VERSION,
                                          "markers (manual) where the file has an entry, else headings"
                                          if markers else "headings"))
    print("%-24s %-12s %6s %5s %7s %7s %7s  %s" % ("file", "part", "words", "stat", "neg/100", "hdg/100", "stat/100", ""))
    for f in a.files:
        p = Path(f)
        text = textsplit.read_any(p, strip_macros=strip)
        for w in textsplit.input_warnings(text):
            print("WARNING: %s: %s" % (p.name, w))
        got, sources[p.name] = parts_for(p, text, parts, markers, a.profile)
        result[p.name] = {}
        for name, body in got.items():
            st = stats(body, neg, status, hedge) if body else None
            flag = screen(st, th)
            result[p.name][name] = dict(st or {}, screen=flag) if st else None
            if st is None:
                print("%-24s %-12s %6s  (%s)" % (p.stem[:24], name[:12], "-", "no such part" if body is None
                                                  else "no sentences"))
                continue
            print("%-24s %-12s %6d %5d %7.2f %7.2f %7.2f  %s" % (
                p.stem[:24], name[:12], st["words"], st["status_terms"], st["neg_per100"],
                st["hedge_per100"], st["status_per100"], flag))
            dl = textsplit.dropped_line(st.get("dropped"), "%s %s" % (p.name, name))
            if dl:
                print("NOTE: %s" % dl, file=sys.stderr)
    if not th:
        print("\nNo screen thresholds (budget discussion_screen): descriptive only.")
    if a.json:
        out = dict(splitter=SPLITTER, lexicons=dict(neg=a.neg, status=a.status, hedge=a.hedge),
                   parts_source=sources, thresholds=th or None, results=result)
        Path(a.json).parent.mkdir(parents=True, exist_ok=True)
        Path(a.json).write_text(json.dumps(out, indent=1), encoding="utf-8")
        print("-> %s" % a.json)
    return 0


SPLITTER = textsplit.SPLITTER_VERSION

if __name__ == "__main__":
    sys.exit(main())
