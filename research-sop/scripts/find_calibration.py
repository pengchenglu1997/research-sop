#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Find same-venue recent papers in the project's Reference/ folder to use as a
calibration set for venue-review.

Usage:
  python find_calibration.py --venue ICWSM --since 2024 --query "moderation delay event study"
                             [--ref-dir Reference] [--text-dir .text] [--top 10]

Reads the reference-library naming convention <FirstAuthor><Year>_<slug>_<venue>.pdf in the
folder and in its sub-libraries (Reference/_<name>/, <plugin>/rules/reference-library.md section 1) and,
when present, the README.md lines of each folder (which carry DOI, read status, source).
Filters by venue tag and year, ranks by keyword overlap between --query and the filename
slug plus any README line and the first 2000 characters of the paper's extracted text.

The extracted text is looked for, in order, in <folder>/<text-dir>/<stem>.txt (default
.text, the intake convention), <folder>/_txt/<stem>.txt (the sub-library convention, also
used by folders that keep their text beside the PDFs) and, for a paper in a sub-library,
the same two folders under the root. The folders searched are printed, so a "NO" in the
text column says where to put the file.

Prints a ranked table: rank | stem | year | venue | text? | read status | score | matched terms;
a paper in a sub-library is listed as _<name>/<stem>.
Exit 0 always; a count of qualifying papers is printed at the end so the caller knows
whether retrieval must fill the gap (fewer than 3).
"""
import argparse, os, re, sys

STOP = set("the a an of and or for on in to with without by from as at is are be this that "
           "we our using use study paper analysis data new approach toward towards".split())
SUBLIB_TXT = "_txt"


def tokens(s):
    return {t for t in re.findall(r"[a-z0-9]+", s.lower()) if len(t) > 2 and t not in STOP}


def parse_stem(stem):
    """<FirstAuthor><Year>_<slug>_<venue>  ->  (year, venue, slug)"""
    m = re.match(r"^([A-Za-z\-']+?)(\d{4})_(.+?)(?:_([A-Za-z0-9\-]+))?$", stem)
    if not m:
        y = re.search(r"(19|20)\d{2}", stem)
        return (int(y.group(0)) if y else None), "", stem
    return int(m.group(2)), (m.group(4) or ""), m.group(3).replace("-", " ")


def library_folders(ref_dir, text_dir):
    """The root and its sub-libraries (Reference/_<name>/), text folders excluded."""
    subs = sorted(n for n in os.listdir(ref_dir)
                  if n.startswith("_") and n not in (SUBLIB_TXT, text_dir) and os.path.isdir(os.path.join(ref_dir, n)))
    return [ref_dir] + [os.path.join(ref_dir, n) for n in subs]


def text_folders(folder, ref_dir, text_dir):
    """Where a paper's extracted text may sit: its own folder's text-dir and _txt, then the root's."""
    dirs = [os.path.join(folder, text_dir), os.path.join(folder, SUBLIB_TXT)]
    if os.path.normcase(os.path.abspath(folder)) != os.path.normcase(os.path.abspath(ref_dir)):
        dirs += [os.path.join(ref_dir, text_dir), os.path.join(ref_dir, SUBLIB_TXT)]
    return dirs


def find_text(stem, dirs):
    for d in dirs:
        p = os.path.join(d, stem + ".txt")
        if os.path.exists(p):
            return p
    return None


def read_logs(folder):
    """Any .md log in the folder: README.md per the reference-library convention, or a
    manifest under another name, which real folders often use."""
    readme = {}
    for md in sorted(f for f in os.listdir(folder) if f.lower().endswith(".md")):
        for line in open(os.path.join(folder, md), encoding="utf-8", errors="replace"):
            for m in re.finditer(r"([A-Za-z][\w\-']*(?:_[\w\-']+)*_?\d{4}[\w\-_.]*)", line):
                readme[m.group(1).replace(".pdf", "")] = line.strip()
    return readme


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--venue", required=True)
    ap.add_argument("--query", default="")
    ap.add_argument("--since", type=int, default=0)
    ap.add_argument("--ref-dir", default="Reference")
    ap.add_argument("--text-dir", default=".text",
                    help="folder of extracted text beside the PDFs (default .text); _txt/ is probed as well")
    ap.add_argument("--top", type=int, default=10)
    a = ap.parse_args()

    if not os.path.isdir(a.ref_dir):
        print("no %s directory here; nothing local to calibrate with" % a.ref_dir)
        print("qualifying: 0")
        return 0

    vq = a.venue.lower().replace(" ", "")
    qt = tokens(a.query)
    rows = []
    searched = []
    for folder in library_folders(a.ref_dir, a.text_dir):
        readme = read_logs(folder)
        dirs = text_folders(folder, a.ref_dir, a.text_dir)
        searched += [d for d in dirs if d not in searched]
        for f in sorted(os.listdir(folder)):
            if not f.lower().endswith(".pdf"):
                continue
            stem = os.path.splitext(f)[0]
            year, venue, slug = parse_stem(stem)
            line = readme.get(stem, "")
            hay = (stem + " " + line).lower().replace(" ", "")
            if vq not in hay:
                continue
            if a.since and (year or 0) < a.since:
                continue
            tpath = find_text(stem, dirs)
            body = ""
            if tpath:
                try:
                    body = open(tpath, encoding="utf-8", errors="replace").read(2000)
                except Exception:
                    body = ""
            cand = tokens(slug + " " + line + " " + body)
            hit = qt & cand
            score = len(hit) / (len(qt) or 1)
            status = "full" if "full" in line else ("methods" if "methods" in line else
                     ("abstract" if "abstract" in line else ("unread" if "unread" in line else "?")))
            shown = os.path.relpath(os.path.join(folder, stem), a.ref_dir).replace(os.sep, "/")
            rows.append((score, shown, year, venue or a.venue, tpath is not None, status, sorted(hit)[:6]))

    rows.sort(reverse=True)
    if not rows:
        print("no %s papers in %s matching venue=%s since=%s" % ("local", a.ref_dir, a.venue, a.since or "-"))
    else:
        print("%-4s %-44s %5s %-10s %-6s %-8s %5s  %s" %
              ("#", "stem", "year", "venue", "text?", "read", "score", "matched"))
        for i, (score, stem, year, venue, has_text, status, hit) in enumerate(rows[:a.top], 1):
            print("%-4d %-44s %5s %-10s %-6s %-8s %5.2f  %s" %
                  (i, stem[:44], year or "?", venue[:10], "yes" if has_text else "NO",
                   status, score, ",".join(hit)))
        if any(not r[4] for r in rows):
            print("\nNo extracted text (text?=NO): extract to <folder>/%s/<stem>.txt (or %s/) beside the PDF "
                  "before use; abstract-level evidence only until then." % (a.text_dir, SUBLIB_TXT))
    print("text folders searched: %s" % ", ".join(d.replace(os.sep, "/") for d in searched))
    n = len(rows)
    print("qualifying: %d%s" % (n, "  -> fetch to fill (need 3+)" if n < 3 else ""))
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # a legacy console code page must not crash a print
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
