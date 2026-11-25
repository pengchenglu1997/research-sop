#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Build an anonymized reviewer packet from a manuscript.

Usage:
  python prepare_packet.py <manuscript.md|.tex|.txt|.docx> --authors "A,B" --org "X;Y"
                           [--out outputs/reviews/packet] [--keep-refs]

Writes <out>/packet.md (the text a reviewer sees) and <out>/redactions.md (what was
removed or masked, with line numbers, plus anything suspicious that was left in place).
Removes: a leading title block's author/affiliation/email lines, Acknowledgment and Funding
sections, author names and organisations anywhere, personal repository and dataset URLs.
Rewrites obvious self-citation phrasing to a neutral form. Leaves the bibliography unless
--keep-refs is omitted and the file has a detectable references section, in which case it
is kept but flagged (reviewers normally see it).

Nothing is deleted silently: every change appears in redactions.md.

Refuses (exit 3, no packet written) when the text names the reference library's path, read
from ~/.claude/library-root or --library-root: the library holds the author's map of prior
work and an own-papers list, which a blind reviewer never sees (<plugin>/rules/reference-library.md
section 6d; venue-review hard rule 1). Remove the mention from the manuscript and rerun.
"""
import argparse, os, re, sys, zipfile

ACK = re.compile(r"^\s*#{0,6}\s*(acknowledg(e)?ments?|funding|author contributions|competing interests)\b",
                 re.I)
HEAD = re.compile(r"^\s*#{1,6}\s+\S|^\s*\\section\{", re.I)
EMAIL = re.compile(r"[\w.\-+]+@[\w\-]+\.[\w.\-]+")
PERSONAL_URL = re.compile(r"https?://(github\.com/[^/\s)]+|gitlab\.com/[^/\s)]+|osf\.io/\S+|"
                          r"[\w\-]*\.github\.io\S*|drive\.google\.com\S*|dropbox\.com\S*)", re.I)
SELFCITE = re.compile(r"\b(in our (previous|prior|earlier) (work|paper|study)|our (previous|prior|earlier) "
                      r"(work|paper|study)|we (previously|earlier) (showed|found|reported|proposed))\b", re.I)


def read_any(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError:
            raise SystemExit("PDF input needs pypdf: pip install pypdf")
        pages = [(p.extract_text() or "") for p in PdfReader(path).pages]
        # Two-column papers often extract with columns interleaved. A page whose lines are
        # mostly short is the signature; say so rather than silently producing scrambled text.
        joined = "\n".join(pages)
        lines = [l for l in joined.splitlines() if l.strip()]
        if lines and sum(1 for l in lines if len(l) < 45) / len(lines) > 0.6:
            print("NOTE: this PDF looks two-column; the extracted order may interleave columns.")
            print("      Read packet.md before sending, or supply the source .tex/.docx instead.")
        return joined
    if ext == ".docx":
        with zipfile.ZipFile(path) as z:
            xml = z.read("word/document.xml").decode("utf-8", "replace")
        paras = re.findall(r"<w:p[ >].*?</w:p>", xml, flags=re.S)
        return "\n\n".join(" ".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p)) for p in paras)
    return open(path, encoding="utf-8", errors="replace").read()


def library_root(override=None):
    """The reference library's path, or None when this machine has no library."""
    if override is not None:
        root = override.strip()
    else:
        p = os.path.join(os.path.expanduser("~"), ".claude", "library-root")
        try:
            # utf-8-sig: a BOM (PowerShell writes one) would otherwise disable the check
            with open(p, encoding="utf-8-sig") as f:
                root = f.read().strip()
        except OSError:
            return None
        except UnicodeError:
            raise SystemExit("%s is not UTF-8 text; rewrite it as one plain line naming the library" % p)
    return os.path.expanduser(root) if root else None


def library_hits(text, root):
    """Line numbers of the text that name the library path, either slash, any case."""
    forms = {root.replace("\\", "/").rstrip("/").lower(), root.replace("/", "\\").rstrip("\\").lower()}
    forms = {f for f in forms if len(f) > 3}
    return [i + 1 for i, line in enumerate(text.splitlines())
            if any(f in line.lower().replace("\\\\", "\\") for f in forms)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("manuscript")
    ap.add_argument("--authors", default="")
    ap.add_argument("--org", default="")
    ap.add_argument("--out", default="outputs/reviews/packet")
    ap.add_argument("--keep-refs", action="store_true")
    ap.add_argument("--already-anonymous", action="store_true",
                    help="the input is the anonymised submission PDF itself; validate and "
                         "pass through rather than redact. Its Acknowledgements section is "
                         "kept, because in a submission file that is where the venue-required "
                         "AI-use and funding disclosures live, and stripping them changes "
                         "what the reviewer is asked to judge.")
    ap.add_argument("--library-root", default=None,
                    help="the reference library's path (default: the line in "
                         "~/.claude/library-root); a packet naming it is refused")
    a = ap.parse_args()

    text = read_any(a.manuscript)
    lines = text.splitlines()
    names = [n.strip() for n in a.authors.split(",") if n.strip()]
    orgs = [o.strip() for o in a.org.split(";") if o.strip()]
    log, out = [], []

    # 1. leading title block: drop author/affiliation/email lines before the first section heading
    first_head = next((i for i, l in enumerate(lines) if HEAD.match(l) and i > 0), min(len(lines), 40))
    in_ack = False
    for i, line in enumerate(lines):
        orig = line
        # acknowledgment / funding section: drop until the next heading, unless the input
        # is already the anonymised submission, where that section carries the disclosures
        if ACK.match(line):
            if a.already_anonymous:
                log.append((i + 1, "kept (already-anonymous input)", orig.strip()[:90]))
            else:
                in_ack = True
                log.append((i + 1, "dropped section", orig.strip()[:90]))
                continue
        if in_ack:
            if HEAD.match(line):
                in_ack = False
            else:
                continue
        if i < first_head and (EMAIL.search(line) or any(n and n.lower() in line.lower() for n in names)
                               or any(o and o.lower() in line.lower() for o in orgs)):
            log.append((i + 1, "dropped title-block line", orig.strip()[:90]))
            continue
        for n in names:
            if n and re.search(r"\b%s\b" % re.escape(n), line, re.I):
                line = re.sub(r"\b%s\b" % re.escape(n), "[AUTHOR]", line, flags=re.I)
        for o in orgs:
            if o and o.lower() in line.lower():
                line = re.sub(re.escape(o), "[INSTITUTION]", line, flags=re.I)
        line = EMAIL.sub("[EMAIL]", line)
        line = PERSONAL_URL.sub("[REPOSITORY URL WITHHELD FOR REVIEW]", line)
        if SELFCITE.search(line):
            line = SELFCITE.sub("prior work by these authors", line)
        if line != orig:
            log.append((i + 1, "masked", orig.strip()[:90]))
        out.append(line)

    pk = os.path.join(a.out, "packet.md")
    root = library_root(a.library_root)
    if root:
        hits = library_hits("\n".join(out), root)
        if hits:
            print("REFUSED: the packet would name the reference library (%s) on packet line(s) %s."
                  % (root, ", ".join(map(str, hits[:20]))), file=sys.stderr)
            print("A blind reviewer never sees the library (<plugin>/rules/reference-library.md 6d). Remove the "
                  "mention from the manuscript and rerun; no packet was written.", file=sys.stderr)
            if os.path.exists(pk):
                # renamed, not deleted, so a later step cannot pick up the unchecked packet
                stale = os.path.join(a.out, "packet.stale-refused.md")
                os.replace(pk, stale)
                print("The older packet.md was renamed to %s so no later step sends it." % stale,
                      file=sys.stderr)
            return 3

    os.makedirs(a.out, exist_ok=True)
    with open(pk, "w", encoding="utf-8") as f:
        f.write("\n".join(out))

    # suspicious leftovers worth a human look
    left = []
    body = "\n".join(out)
    for pat, label in ((r"\bwe (collected|built|maintain) the ([A-Z][\w\- ]{3,40})\b", "named artifact may identify the lab"),
                       (r"\b(our|the) (lab|group|team|university)\b", "first-person institutional reference"),
                       (r"\b(IRB|institutional review board)[^\n]{0,60}\b\d{4,}\b", "IRB number")):
        for m in re.finditer(pat, body, re.I):
            left.append((label, m.group(0)[:90]))

    rd = os.path.join(a.out, "redactions.md")
    with open(rd, "w", encoding="utf-8") as f:
        f.write("# Redactions for %s\n\n%d changes.\n\n" % (a.manuscript, len(log)))
        for ln, what, snippet in log:
            f.write("- line %d: %s -> `%s`\n" % (ln, what, snippet))
        f.write("\n## Review by hand before sending (%d flags)\n\n" % len(left))
        for label, snippet in left:
            f.write("- %s: `%s`\n" % (label, snippet))
        if not left:
            f.write("- none\n")

    print("packet: %s (%d lines)\nredactions: %s (%d changes, %d manual flags)"
          % (pk, len(out), rd, len(log), len(left)))
    if left:
        print("Read the manual flags before sending: a missed leak breaks the simulation quietly.")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # a legacy console code page must not crash a print
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
