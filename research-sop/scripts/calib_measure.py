#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Measure a venue's calibration papers, and any own draft, the same way.

Step 1 of the calibration study (calibration-study.md, "Measure first") and the
re-measure of a draft against its venue profile. One run gives, per document:
  - abstract: words, sentences, mean words per sentence, sentences over 40 words, share
    of sentences carrying a digit, the word at which the first number appears;
  - body (every role outside front matter, abstract, references, appendix and checklist):
    words, sentences, mean words per sentence, and the shares of sentences over 40 and
    over 60, in words;
  - per-section shares: each role's words as a share of the body, with its sentence stats,
    and the pooled Introduction + Results + Discussion ("ird", as the venue profile's
    ird_* ceilings use);
  - Results number density: numbers per sentence, shares with five and eight or more;
  - captions: words per figure and table caption in the main text;
  - exhibits: figures and tables in the main text and in all;
  - where the references end: the page, column and bottom (as a share of the page height)
    of the last text line after the References heading and before the first
    post-reference heading (a checklist, appendix, ethics or supplementary heading, or a
    bold "A Title" line), page numbers and running heads excluded; the page of the
    heading is reported too, but it is not where the references end;
  - coverage: the share of lines under a recognised heading, and which boundaries were
    found. A missing abstract, body or (for a PDF) References heading is printed as a
    WARNING and makes the exit code 1; the JSON is still written, with nulls. Missing
    Introduction, Results or Discussion roles, low coverage, an abstract over 400 words
    and a text with almost no blank lines (tables then run into the prose) are WARNINGs.

Sentences and sections come from textsplit.py and sentence statistics from
sentence_metrics.py (both in <plugin>/scripts/), so a draft
measured here and there gives the same numbers. The JSON records this script's version
and the splitter's; numbers from other versions are not compared.

Usage:
  python calib_measure.py [--manifest set.json] [--pdf KEY=PATH ...] [--own KEY=PATH ...]
                          [--template auto|aaai|acm|springer|generic] [--pool intro,results,discussion]
                          [--results-ranges ranges.json] [--marks marks.json] [--mask REGEX]
                          [--budget budget.json] [--dump-text DIR] [--out metrics.json]

Inputs:
  --manifest   calibration papers, as {"<key>": {"pdf": .., "text": .., "note": ..,
               "excluded_axes": [..], "template": ..}} (keys starting with "_" are
               comments), as a list of such objects with a "key", or as workflow args
               with a "papers" list ("txt" is read as "text"). See set.example.json.
               Relative paths resolve against the current directory, then against the
               manifest's folder.
  --pdf        a calibration paper by path (repeatable).
  --own        an own draft (repeatable, 0..n): .pdf, .tex (main file; \\input followed),
               .txt/.md (e.g. from own_text.py) or .docx. Give the same key twice to pair
               a PDF (layout measures) with a clean text (text measures).
  A document with a "text" uses it for the text measures and its PDF for page, caption
  and exhibit measures; with a PDF alone, its text layer is used.
  --template   heading profile for textsplit (default auto: detected per document).
  --results-ranges  JSON {"<key>": [[first, last], ...]}: 1-based, inclusive line ranges
               of the measured text (write it with --dump-text) that hold the Results.
               They replace the detected Results role for number density; labelled manual.
  --marks      textsplit hand-marks JSON, one entry per key under "documents"; replaces
               heading detection for those keys; labelled manual.
  --mask       regex removed before counting numbers (e.g. model names with digits).
               Default: none.
  --budget     ceilings for the own drafts, copied from the venue profile's parameters:
               the sentence_metrics.py keys (abstract_over40_max, body_over40_max,
               ird_over40_max, ird_over60_max, number_density_max, five_number_share_max),
               plus abstract_words and caption_words_max (one value, {"figure": n,
               "table": n}, or the profile's "figure 60; table 70" form). Every value is
               read by sentence_metrics.parse_ceiling, the one reader both scripts use: a
               number; a list [lo, hi] (hi); a text by the one number it opens with, a
               parenthetical ignored (".25 (range 3-25%)" is 0.25; "25%" is 0.25); a bare
               range lo-hi by its upper end. A text carrying "descriptive", "check", "not
               measured" or "free variable" is reported, not compared. Anything else is
               INVALID and the exit code is 2 (no number, a number that does not open the
               text, two or more numbers outside parentheses, a "<param>" placeholder, a
               share above 1, a sentence count above 10): write the number alone. The
               "ceilings" object also names the "splitter" its values were measured with;
               when it is missing or differs from this run's textsplit.SPLITTER_VERSION,
               every check reads "not comparable (...)" instead of ok or OVER, with a
               warning and exit 0. "ceilings": null, or no ceiling key at all, is the
               no-profile state: the figures are reported, descriptive only, exit 0.
  --dump-text  write each measured text to DIR/<key>.txt (for line ranges, marks and
               verify_quotes.py). Own texts never go into a venue study folder.
  --out        write the JSON here. It carries numbers, keys, paths and file hashes, no
               text. Own entries carry own measurements: the copy filed beside a venue
               profile comes from a run without --own.

Every text measure runs on textsplit.prose() output (table rows, captions, boilerplate
and label blocks out; number-dense prose that ends a sentence stays). What the filter
dropped is printed per document and role on stderr and filed in the JSON under
"dropped", beside textsplit.structure_warnings (coverage, roleless sections, missing
roles, an abstract taken by fallback), so no exclusion is silent.

Exit codes: 0 all boundaries found; 1 a document lacks its abstract, body or (PDF)
References heading; 2 bad arguments, an unreadable file, a manifest, ranges, marks or
budget file that is missing or not valid JSON, an invalid --mask, or an INVALID budget
value. Needs pymupdf for PDF input.

"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import re
import statistics
import sys
from pathlib import Path

WRITER_SCRIPTS = Path(__file__).resolve().parent   # every kit script sits in this one folder
HERE = Path(__file__).resolve().parent
for _p in (WRITER_SCRIPTS, HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
try:
    import textsplit  # noqa: E402
    import sentence_metrics  # noqa: E402
except ImportError as _e:  # pragma: no cover - installation problem
    raise SystemExit("calib_measure.py needs textsplit.py and sentence_metrics.py beside it, at %s (%s)" % (WRITER_SCRIPTS, _e))

VERSION = "calib_measure 1.3 (2026-11-06)"   # 1.3: number load per section; 1.2: drop counts, structure warnings, shared ceiling reader
FOOTER_BAND = 0.91   # a short line starting below this share of the page height is a footer
HEADER_BAND = 0.06   # a short line ending above it is a running head
DEFAULT_POOL = "intro,results,discussion"
CAPTIONS_HEADING = re.compile(r"^#\s+Appendix: figure and table captions\s*$", re.I)
CAPTION_LINE = re.compile(r"^(Figure|Table)\s+(\d+)(\s+\(appendix\))?:\s*(.*)$")
CAPTION_START = re.compile(r"^\s*(Figure|FIGURE|Fig\.|Table|TABLE|Tab\.)\s*([A-Z]?\d{1,3}[a-z]?)\s*[:.|]")
REF_HEAD = re.compile(r"^\s*(?:\d{1,2}\.?\s+)?(?:References|REFERENCES|Bibliography|BIBLIOGRAPHY|"
                      r"Works Cited|WORKS CITED|Literature Cited)\s*$")
NUM_PREFIX = r"^(?:\d{1,2}\.?\s+)?"
POST_REF = [  # headings that end the reference list; a leading section number is allowed
    re.compile(NUM_PREFIX + r"(?:[A-Za-z]+\s+){0,2}Checklist\b", re.I),
    re.compile(NUM_PREFIX + r"Appendi(?:x|ces)\b", re.I),
    re.compile(NUM_PREFIX + r"Supplementa(?:l|ry)\b", re.I),
    re.compile(NUM_PREFIX + r"(?:Ethics|Ethical)\s+(?:Statement|Considerations|Impact)\b", re.I),
    re.compile(NUM_PREFIX + r"Broader\s+Impacts?\b", re.I),
    re.compile(NUM_PREFIX + r"Acknowledge?ments?\b", re.I),
]
APPENDIX_LETTER = re.compile(r"^[A-H](?:\.\d{1,2})?\s+[A-Z][A-Za-z-]+(?:\s+\S+){0,8}$")  # "A Prompts" (bold only)
BOLD_FONT = re.compile(r"Bold|Medi|Semi|Black|Heavy|-B$|CMBX|\.B$", re.I)
YEAR = re.compile(r"\b(?:19|20)\d\d[a-z]?\b")


# ------------------------------------------------------------------ inputs
def _resolve(p: str, base: Path | None) -> Path:
    path = Path(p).expanduser()
    if path.is_absolute() or path.exists() or base is None:
        return path
    alt = base / path
    return alt if alt.exists() else path


def read_json(path, what: str):
    """A JSON file's content; a missing file or invalid JSON ends the run with exit 2."""
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise SystemExit("%s %s: %s" % (what, path, exc))


def load_manifest(path) -> list[dict]:
    """Calibration entries [{key, pdf, text, note, excluded_axes, template}] from a manifest."""
    mpath = Path(path)
    data = read_json(mpath, "--manifest")
    base = mpath.resolve().parent
    if isinstance(data, dict) and isinstance(data.get("papers"), list):
        rows = data["papers"]
    elif isinstance(data, list):
        rows = data
    elif isinstance(data, dict):
        rows = [dict(v, key=k) for k, v in data.items() if not k.startswith("_") and isinstance(v, dict)]
    else:
        raise SystemExit("manifest %s: expected an object or a list" % path)
    out = []
    for r in rows:
        if not isinstance(r, dict) or not r.get("key"):
            raise SystemExit("manifest %s: every entry needs a key" % path)
        text = r.get("text") or r.get("txt")
        e = dict(key=str(r["key"]), pdf=r.get("pdf") or None, text=text or None, note=r.get("note") or "",
                 excluded_axes=list(r.get("excluded_axes") or []), template=r.get("template") or None,
                 own=False)
        e["pdf_path"] = _resolve(e["pdf"], base) if e["pdf"] else None
        e["text_path"] = _resolve(e["text"], base) if e["text"] else None
        if not e["pdf_path"] and not e["text_path"]:
            raise SystemExit("manifest %s: %s has neither pdf nor text" % (path, e["key"]))
        out.append(e)
    return out


def _pair(spec: str) -> tuple[str, str]:
    if "=" in spec and not re.match(r"^[A-Za-z]:[\\/]", spec):
        k, v = spec.split("=", 1)
        if k.strip() and v.strip():
            return k.strip(), v.strip()
    return Path(spec).stem, spec


def entries_from_args(a) -> list[dict]:
    rows: list[dict] = []
    if a.manifest:
        rows += load_manifest(a.manifest)
    for spec in a.pdf or []:
        k, v = _pair(spec)
        rows.append(dict(key=k, pdf=v, text=None, note="", excluded_axes=[], template=None, own=False,
                         pdf_path=Path(v).expanduser(), text_path=None))
    own: dict[str, dict] = {}
    for spec in a.own or []:
        k, v = _pair(spec)
        e = own.setdefault(k, dict(key=k, pdf=None, text=None, note="", excluded_axes=[], template=None,
                                   own=True, pdf_path=None, text_path=None))
        slot = "pdf" if v.lower().endswith(".pdf") else "text"
        if e[slot]:
            raise SystemExit("--own %s: two %s files given" % (k, slot))
        e[slot], e[slot + "_path"] = v, Path(v).expanduser()
    rows += list(own.values())
    seen = set()
    for r in rows:
        if r["key"] in seen:
            raise SystemExit("duplicate document key: %s" % r["key"])
        seen.add(r["key"])
        for slot in ("pdf_path", "text_path"):
            if r[slot] is not None and not Path(r[slot]).is_file():
                raise SystemExit("%s: file not found: %s" % (r["key"], r[slot]))
    return rows


def _sha(path) -> str | None:
    if not path:
        return None
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]


# ------------------------------------------------------------------ PDF layout
def _open_pdf(path):
    try:
        import pymupdf
    except ImportError:
        try:
            import fitz as pymupdf  # type: ignore
        except ImportError:
            raise SystemExit("pymupdf is required for PDF input: pip install pymupdf")
    return pymupdf.open(str(path))


def _bold(span: dict) -> bool:
    return bool(span.get("flags", 0) & 16) or bool(BOLD_FONT.search(span.get("font", "")))


def pdf_lines(path) -> tuple[list[dict], int, bool, float]:
    """Visual text lines in reading order (page, column, top): pieces that pymupdf returns
    on one baseline within one column are joined ("8" + "Ethics Checklist"). Returns the
    lines, the page count, whether the layout has two columns, and the body font size."""
    doc = _open_pdf(path)
    pieces = []
    sizes: dict[float, int] = {}
    try:
        n_pages = doc.page_count
        for pno, page in enumerate(doc):
            W, H = page.rect.width, page.rect.height
            for bi, b in enumerate(page.get_text("dict")["blocks"]):
                if b.get("type", 0) != 0:
                    continue
                for ln in b.get("lines", []):
                    spans = ln.get("spans", [])  # whitespace-only spans carry the word spaces
                    if not any(s.get("text", "").strip() for s in spans):
                        continue
                    x0, y0, x1, y1 = ln["bbox"]
                    side = "L" if x1 <= W / 2 + 6 else ("R" if x0 >= W / 2 - 6 else "full")
                    pieces.append(dict(page=pno + 1, block=bi, x0=x0, y0=y0, x1=x1, y1=y1, W=W, H=H,
                                       side=side, spans=spans))
                    for s in spans:
                        k = round(s.get("size", 0.0), 1)
                        sizes[k] = sizes.get(k, 0) + len(s["text"])
    finally:
        doc.close()
    body_size = max(sizes, key=sizes.get) if sizes else 10.0
    pieces.sort(key=lambda p: (p["page"], p["side"], (p["y0"] + p["y1"]) / 2, p["x0"]))
    lines: list[dict] = []
    for p in pieces:
        last = lines[-1] if lines else None
        if (last and last["page"] == p["page"] and last["side"] == p["side"]
                and abs((last["y0"] + last["y1"]) / 2 - (p["y0"] + p["y1"]) / 2) <= 2.0):
            last["parts"].append(p)
            last["x0"], last["x1"] = min(last["x0"], p["x0"]), max(last["x1"], p["x1"])
            last["y0"], last["y1"] = min(last["y0"], p["y0"]), max(last["y1"], p["y1"])
            continue
        lines.append(dict(page=p["page"], side=p["side"], block=p["block"], x0=p["x0"], y0=p["y0"],
                          x1=p["x1"], y1=p["y1"], W=p["W"], H=p["H"], parts=[p]))
    for ln in lines:
        parts = sorted(ln.pop("parts"), key=lambda q: q["x0"])
        spans = [s for q in parts for s in q["spans"] if re.search(r"\w", s.get("text", ""))]
        ln["text"] = re.sub(r"\s+", " ", " ".join("".join(s["text"] for s in q["spans"]) for q in parts)).strip()
        ln["size"] = round(max(s.get("size", 0.0) for s in spans), 1) if spans else body_size
        ln["bold"] = bool(spans) and all(_bold(s) for s in spans)
        ln["col"] = "L" if ln["x1"] <= ln["W"] / 2 + 6 else ("R" if ln["x0"] >= ln["W"] / 2 - 6 else "full")
        # page furniture: a short line in the header or footer band (page number, running head)
        ln["band"] = (ln["y0"] >= FOOTER_BAND * ln["H"] or ln["y1"] <= HEADER_BAND * ln["H"]) \
            and len(ln["text"].split()) <= 15
    body = [ln for ln in lines if not ln["band"]]
    split = sum(1 for ln in body if ln["col"] in ("L", "R"))
    two_col = bool(body) and split / len(body) >= 0.6 and any(ln["col"] == "R" for ln in body)
    if not two_col:
        for ln in lines:
            ln["col"] = "full"
    lines.sort(key=_key)
    return lines, n_pages, two_col, body_size


def _key(ln: dict) -> tuple:
    return (ln["page"], 1 if ln["col"] == "R" else 0, ln["y0"], ln["x0"])


def _heading_style(ln: dict, body_size: float) -> bool:
    t = ln["text"]
    return ln["bold"] or ln["size"] >= body_size + 0.5 or (t.isupper() and len(t) > 3)


def _post_ref_heading(ln: dict, body_size: float) -> bool:
    t = ln["text"]
    if not t or len(t.split()) > 10 or YEAR.search(t) or re.search(r"[.,;]$", t):
        return False
    if not _heading_style(ln, body_size):
        return False
    return any(p.match(t) for p in POST_REF) or bool(APPENDIX_LETTER.match(t))


def ref_heading(lines: list[dict]) -> dict | None:
    return next((ln for ln in lines if not ln["band"] and REF_HEAD.match(ln["text"])), None)


def references_end(lines: list[dict], body_size: float) -> dict:
    """Where the reference list ends, by line position: the last line after the References
    heading and before the first post-reference heading (footer band excluded)."""
    head = ref_heading(lines)
    if head is None:
        return dict(found=False, heading_page=None, end_page=None, column=None, bottom=None,
                    column_bottoms=None, post_reference_heading=None)
    after = [ln for ln in lines if _key(ln) > _key(head) and not ln["band"]]
    post = next((ln for ln in after if _post_ref_heading(ln, body_size)), None)
    refs = [ln for ln in after if post is None or _key(ln) < _key(post)] or [head]
    last = refs[-1]
    bottoms: dict[str, float] = {}
    for ln in refs:
        if ln["page"] == last["page"]:
            bottoms[ln["col"]] = round(max(bottoms.get(ln["col"], 0.0), ln["y1"] / ln["H"]), 3)
    return dict(found=True, heading_page=head["page"], end_page=last["page"], column=last["col"],
                bottom=round(last["y1"] / last["H"], 3), column_bottoms=bottoms,
                post_reference_heading=dict(text=post["text"][:60], page=post["page"]) if post else None)


def pdf_captions(lines: list[dict], head: dict | None) -> list[dict]:
    """One caption per (kind, number): a line that opens with "Figure 3:" (or "Table",
    "Fig.") at the start of a text block or after a line ending a sentence, run on while
    the following lines keep its block, font size and line spacing. Main text = before the
    References heading. A label with a colon wins over one without."""
    seen: dict[tuple, dict] = {}
    for i, ln in enumerate(lines):
        if ln["band"]:
            continue
        m = CAPTION_START.match(ln["text"])
        if not m:
            continue
        prev = lines[i - 1] if i else None
        if prev and prev["block"] == ln["block"] and prev["page"] == ln["page"] and prev["col"] == ln["col"] \
                and not re.search(r"[.!?:]\W*$", prev["text"]):
            continue  # "... shown in" / "Table 2. We ..." is a wrapped sentence, not a caption
        text, j = ln["text"], i + 1
        size = ln["size"]
        while j < len(lines):
            nx, pv = lines[j], lines[j - 1]
            if nx["band"] or nx["page"] != ln["page"] or nx["col"] != ln["col"] or nx["block"] != ln["block"] \
                    or abs(nx["size"] - size) > 0.6 or nx["y0"] - pv["y1"] > 0.8 * size:
                break
            if text.endswith("-") and text[-2:-1].isalpha() and nx["text"][:1].islower():
                text = text[:-1] + nx["text"]  # a word hyphenated at the line end
            else:
                text += " " + nx["text"]
            j += 1
        kind = "figure" if m.group(1).lower().startswith("fig") else "table"
        k = (kind, m.group(2))
        colon = ":" in m.group(0)
        if k in seen and (seen[k]["_colon"] or not colon):
            continue
        seen[k] = dict(kind=kind, number=m.group(2), page=ln["page"], words=textsplit.count_words(text),
                       sentences=len(re.findall(r"[.!?](?:\s|$)", text)),
                       main_text=head is None or _key(ln) < _key(head), _colon=colon)
    out = []
    for c in seen.values():
        c.pop("_colon")
        out.append(c)
    return out


def text_captions(text: str) -> tuple[str, list[dict]]:
    """Captions from the section own_text.py appends; returns the text without it."""
    lines = text.split("\n")
    at = next((i for i, ln in enumerate(lines) if CAPTIONS_HEADING.match(ln)), None)
    if at is None:
        return text, []
    end = next((j for j in range(at + 1, len(lines)) if lines[j].startswith("# ")), len(lines))
    caps = []
    for ln in lines[at + 1:end]:
        m = CAPTION_LINE.match(ln.strip())
        if m:
            caps.append(dict(kind=m.group(1).lower(), number=m.group(2), page=None,
                             words=textsplit.count_words(m.group(4)),
                             sentences=len(re.findall(r"[.!?](?:\s|$)", m.group(4))),
                             main_text=not m.group(3)))
    return "\n".join(lines[:at] + lines[end:]), caps


def tex_captions(path) -> list[dict]:
    import texclean
    import own_text
    out = []
    for c in own_text.float_captions(texclean.flatten(path)):
        out.append(dict(kind=c["kind"].lower(), number=str(c["number"]), page=None,
                        words=textsplit.count_words(c["text"]),
                        sentences=len(re.findall(r"[.!?](?:\s|$)", c["text"])), main_text=not c["appendix"]))
    return out


def caption_summary(caps: list[dict]) -> tuple[dict, dict]:
    def agg(kind):
        w = [c["words"] for c in caps if c["kind"] == kind and c["main_text"]]
        return dict(n=len(w), median=statistics.median(w) if w else None, max=max(w) if w else None,
                    words=w)
    exhibits = dict(main_figures=sum(1 for c in caps if c["kind"] == "figure" and c["main_text"]),
                    main_tables=sum(1 for c in caps if c["kind"] == "table" and c["main_text"]),
                    all_figures=sum(1 for c in caps if c["kind"] == "figure"),
                    all_tables=sum(1 for c in caps if c["kind"] == "table"))
    return dict(figure=agg("figure"), table=agg("table")), exhibits


# ------------------------------------------------------------------ text measures
def _extras(sentences: list[str], mask) -> dict:
    if not sentences:
        return {}
    nums = [sentence_metrics.count_numbers(s, mask) for s in sentences]
    return dict(share_with_digit=round(sum(bool(re.search(r"\d", s)) for s in sentences) / len(sentences), 3),
                share_8plus_numbers=round(sum(x >= 8 for x in nums) / len(nums), 3))


def _load_ranges(path) -> dict:
    data = read_json(path, "--results-ranges")
    if not isinstance(data, dict):
        raise SystemExit("--results-ranges %s: expected an object {key: [[first, last], ...]}" % path)
    out = {}
    for k, v in data.items():
        if k.startswith("_"):
            continue
        if not (isinstance(v, list) and all(isinstance(x, list) and len(x) == 2 and
                                            all(isinstance(n, int) and not isinstance(n, bool) for n in x)
                                            for x in v)):
            raise SystemExit("--results-ranges %s: %s must be a list of [first, last] line numbers" % (path, k))
        out[k] = [(a, b) for a, b in v]
    return out


def _marks_for(path, key: str, n_lines: int, n_docs: int):
    data = read_json(path, "--marks")
    if not isinstance(data, dict):
        raise SystemExit("--marks %s: expected a JSON object" % path)
    if "documents" in data:
        if key not in data["documents"]:
            return None
        return textsplit.load_marks(path, key, n_lines)
    if n_docs != 1:
        raise SystemExit("--marks without \"documents\" applies to a single document; key it by document")
    return textsplit.load_marks(path, None, n_lines)


def measure(e: dict, a, n_docs: int, ranges: dict, mask) -> dict:
    key = e["key"]
    profile = e.get("template") or a.template
    src = e["text_path"] or e["pdf_path"]
    try:
        text = textsplit.read_any(src)
    except SystemExit:
        raise
    except Exception as exc:
        raise SystemExit("%s: cannot read %s (%s)" % (key, src, exc))
    text, caps = text_captions(text)
    lines = text.split("\n")
    marks = _marks_for(a.marks, key, len(lines), n_docs) if a.marks else None
    secs = marks if marks is not None else textsplit.find_sections(text, profile)
    used = "manual marks" if marks is not None else (secs[0]["profile"] if secs else textsplit.detect_profile(text))
    cov = textsplit.coverage(secs, len(lines))
    pool = [p.strip() for p in a.pool.split(",") if p.strip()]
    dropped: dict = {}
    res = sentence_metrics.measure(text, secs, pool, mask, dropped=dropped)
    by_role = textsplit.sections_by_role(text, secs)

    # abstract, with the profile (or the hand-marked abstract section)
    if marks is not None:
        ab = "\n\n".join(textsplit.section_text(lines, s) for s in secs if s.get("role") == "abstract") or None
        ab = re.sub(r"\s+", " ", ab).strip() if ab else None
    else:
        ab = textsplit.abstract(text, profile)
    abstract = None
    if ab:
        ss = textsplit.split_sentences(ab, min_words=textsplit.STAT_MIN_WORDS)
        st = dict(sentence_metrics.stats(ss, mask) or {})
        if "words" in st:
            st["sentence_words"] = st.pop("words")
        words = ab.split()
        abstract = dict(words=textsplit.count_words(ab), **st, **_extras(ss, mask),
                        first_number_at_word=next((i for i, w in enumerate(words) if re.search(r"\d", w)), None))

    body_sents = sentence_metrics.sentences_of(by_role.get("body", ""))
    body = dict(words_raw=textsplit.count_words(by_role.get("body", "")), **(res.get("body") or {}),
                **_extras(body_sents, mask)) if res.get("body") else None

    sections = {}
    bw = (res.get("body") or {}).get("words") or 0
    for role, st in res.items():
        if role in ("abstract", "pooled", "body") or not st:
            continue
        sections[role] = dict(share_of_body=round(st["words"] / bw, 3) if bw else None, **st)

    results_src = "detected"
    if key in ranges:
        chunk = []
        for lo, hi in ranges[key]:
            if not (1 <= lo <= hi <= len(lines)):
                raise SystemExit("%s: results range %d-%d outside 1-%d" % (key, lo, hi, len(lines)))
            chunk.append("\n".join(lines[lo - 1:hi]))
        dropped["results_ranges"] = textsplit.new_dropped()
        res_sents = sentence_metrics.sentences_of("\n\n".join(chunk), dropped["results_ranges"])
        results_src = "manual ranges"
    else:
        res_sents = sentence_metrics.sentences_of(by_role.get("results", ""))
    rst = sentence_metrics.stats(res_sents, mask)
    results = dict(source=results_src, **rst, **_extras(res_sents, mask)) if rst else None

    # layout: pages, references, captions, exhibits
    refs, n_pages, two_col = None, None, None
    if e["pdf_path"]:
        try:
            plines, n_pages, two_col, body_size = pdf_lines(e["pdf_path"])
        except SystemExit:
            raise
        except Exception as exc:
            raise SystemExit("%s: cannot read the page layout of %s (%s)" % (key, e["pdf_path"], exc))
        refs = references_end(plines, body_size)
        caps = pdf_captions(plines, ref_heading(plines))
    elif e["text_path"] and Path(e["text_path"]).suffix.lower() == ".tex":
        caps = tex_captions(e["text_path"])
    captions, exhibits = caption_summary(caps)

    roles = {s.get("role") for s in secs}
    found = dict(abstract=abstract is not None,
                 body=bool(res.get("body")),
                 intro="intro" in roles,
                 results=results is not None,
                 discussion="discussion" in roles,
                 references=(refs["found"] if refs else "references" in roles))
    warnings = []
    if not found["abstract"]:
        warnings.append("abstract not found: abstract figures are null")
    if not found["body"]:
        warnings.append("no body section found: body, section and ird figures are null")
    if e["pdf_path"] and not found["references"]:
        warnings.append("References heading not found: body/appendix split of exhibits and refs_end are unknown")
    essential = bool(warnings)
    if not found["intro"]:
        warnings.append("no Introduction heading")
    if not found["results"]:
        warnings.append("no Results role found (number density is null; give --results-ranges or --marks)")
    if not found["discussion"]:
        warnings.append("no Discussion role found")
    if marks is None and cov < textsplit.COVERAGE_WARN:
        warnings.append("coverage %.2f below %.2f: per-section figures are not trustworthy (try --template or --marks)"
                        % (cov, textsplit.COVERAGE_WARN))
    if abstract and abstract["words"] > 400:
        warnings.append("abstract of %d words: its end was probably not found (check --template, or give --marks)"
                        % abstract["words"])
    nonblank = sum(1 for ln in lines if ln.strip())
    runs = sum(1 for i, ln in enumerate(lines) if ln.strip() and (i == 0 or not lines[i - 1].strip()))
    if nonblank > 200 and nonblank / max(runs, 1) > 40:
        warnings.append("the text has almost no blank lines, so paragraphs, headings and table rows run together "
                        "and prose filtering cannot drop tables: measure the PDF or a clean text instead")
    if marks is None:
        # textsplit's own structure warnings; the coverage and missing-role lines are already above
        for w in textsplit.structure_warnings(text, secs):
            if not (w.startswith("coverage") or w.startswith("no section took the role")):
                warnings.append(w)
    for role, d in dropped.items():
        dl = textsplit.dropped_line(d, role)
        if dl:
            print("NOTE %s: %s" % (key, dl), file=sys.stderr)

    rec = dict(key=key, own=e["own"], pdf=e["pdf"], text=e["text"], pdf_sha256=_sha(e["pdf_path"]),
               text_sha256=_sha(e["text_path"]), note=e["note"], excluded_axes=e["excluded_axes"],
               text_source="text" if e["text_path"] else "pdf text layer", template=profile, profile_used=used,
               pages_total=n_pages, two_column=two_col, coverage=round(cov, 3), found=found,
               essential_missing=essential, warnings=warnings,
               parts=dict(appendix="appendix" in roles, checklist="checklist" in roles, ethics="ethics" in roles),
               abstract=abstract, body=body, sections=sections, ird=res.get("pooled"), pool=pool,
               results=results, captions=captions, exhibits=exhibits, refs=refs, dropped=dropped)
    rec["metrics_line"] = metrics_line(rec)
    if a.dump_text:
        d = Path(a.dump_text)
        d.mkdir(parents=True, exist_ok=True)
        (d / ("%s.txt" % re.sub(r"[^A-Za-z0-9_.-]", "_", key))).write_text(text, encoding="utf-8", newline="\n")
    return rec


def metrics_line(r: dict) -> str:
    """One line for a calibration workflow's papers[].metrics field."""
    parts = []
    ab = r.get("abstract")
    if ab:
        parts.append("abstract %d words, %d sentences (%d over 40 words)" % (ab["words"], ab.get("sentences", 0),
                                                                            ab.get("over40", 0)))
    b = r.get("body")
    if b:
        parts.append("body mean %.1f words per sentence, %.3f over 40, %.3f over 60" % (
            b["mean_words"], b["share_over40"], b["share_over60"]))
    rs = r.get("results")
    if rs:
        parts.append("Results %.2f numbers per sentence, %.3f with five or more" % (
            rs["numbers_per_sentence"], rs["share_5plus_numbers"]))
    fc = (r.get("captions") or {}).get("figure") or {}
    if fc.get("n"):
        parts.append("figure captions median %s words (max %s)" % (fc["median"], fc["max"]))
    ref = r.get("refs") or {}
    if ref.get("end_page"):
        parts.append("references end p%d %s %.2f" % (ref["end_page"], ref["column"], ref["bottom"]))
    return "; ".join(parts) + " (%s; %s)" % (VERSION, textsplit.SPLITTER_VERSION)


# ------------------------------------------------------------------ summary and budget
SUMMARY_FIELDS = [
    "abstract.words", "abstract.sentences", "abstract.mean_words", "abstract.over40",
    "abstract.first_number_at_word", "body.mean_words", "body.share_over40", "body.share_over60",
    "body.share_with_digit", "ird.share_over40", "ird.share_over60",
    "sections.intro.share_of_body", "sections.related.share_of_body", "sections.data_method.share_of_body",
    "sections.results.share_of_body", "sections.discussion.share_of_body",
    "sections.intro.share_over40", "sections.results.share_over40", "sections.discussion.share_over40",
    "results.numbers_per_sentence", "results.share_5plus_numbers", "results.share_8plus_numbers",
    "captions.figure.median", "captions.figure.max", "captions.table.median", "captions.table.max",
    "exhibits.main_figures", "exhibits.main_tables", "refs.end_page", "pages_total",
]


def _get(d, dotted: str):
    for part in dotted.split("."):
        if not isinstance(d, dict):
            return None
        d = d.get(part)
    return d


def summary(records: list[dict]) -> dict:
    out = {}
    cal = [r for r in records if not r["own"]]
    for f in SUMMARY_FIELDS:
        vals = [(r["key"], _get(r, f)) for r in cal]
        vals = [(k, v) for k, v in vals if isinstance(v, (int, float)) and not isinstance(v, bool)]
        if not vals:
            continue
        nums = [v for _, v in vals]
        out[f] = dict(n=len(nums), min=min(nums), median=round(statistics.median(nums), 3), max=max(nums),
                      missing=[r["key"] for r in cal if r["key"] not in dict(vals)])
    return out


parse_ceiling = sentence_metrics.parse_ceiling   # the one ceiling reader (INVALID raises ValueError)
SHARE_KEYS = sentence_metrics.SHARE_KEYS
BUDGET_EXTRA = ("abstract_words", "caption_words_max")


def load_budget(path) -> tuple[dict | None, str | None]:
    """(values, splitter) from a budget file: the sentence_metrics keys plus abstract_words
    and caption_words_max, from the top level or the "ceilings" object, and the ceilings'
    "splitter" field. Values are None when there are none ("ceilings": null, the no-profile
    state: descriptive only). A missing file, invalid JSON or a "ceilings" that is neither
    an object nor null ends the run with exit 2."""
    try:
        return sentence_metrics.read_budget(path, sentence_metrics.BUDGET_KEYS + BUDGET_EXTRA)
    except (OSError, ValueError) as exc:
        raise SystemExit("--budget %s: %s" % (path, exc))


def _caption_value(v, kind: str):
    """A caption ceiling per kind: {"figure": n, "table": n}, one value for both, or the
    profile's text form "figure 60 (target); table about 70"."""
    if isinstance(v, dict) and "max" not in v and "value" not in v:
        return v.get(kind)
    if isinstance(v, str) and re.match(r"\s*(?:figures?|tables?)\b", v, re.I):
        for seg in v.split(";"):
            m = re.match(r"\s*%ss?\b[\s:=]*(.*)$" % kind, seg, re.I | re.S)
            if m:
                return m.group(1)
        return None
    return v


def _status(actual, ceil, desc, nc=None) -> str:
    if actual is None:
        return "not found"
    if desc:
        return "descriptive"
    if nc:
        return nc
    return "OVER" if actual > ceil + 1e-9 else "ok"


def budget_checks(r: dict, src: dict, ceiling_splitter: str | None = None) -> list[dict]:
    """Each budget key against the draft, through sentence_metrics.parse_ceiling: an
    unreadable value is INVALID (the run exits 2), and a ceilings block measured with
    another splitter makes every comparison "not comparable" instead of ok or OVER."""
    res = {"abstract": r.get("abstract"), "body": r.get("body"), "pooled": r.get("ird"), "results": r.get("results")}
    budget = {k: src[k] for k in sentence_metrics.BUDGET_KEYS if k in src}
    nc = sentence_metrics.not_comparable(ceiling_splitter)
    out = [dict(c, note=None) for c in sentence_metrics.checks(res, budget, ceiling_splitter)]

    def row(key, value, act):
        try:
            ceil, desc = parse_ceiling(value, key)
        except ValueError as exc:
            return dict(key=key, value=value, ceiling=None, actual=act, status="INVALID: %s" % exc, note=None)
        return dict(key=key, value=value, ceiling=ceil, actual=act, status=_status(act, ceil, desc, nc), note=None)

    if "abstract_words" in src:
        out.append(row("abstract_words", src["abstract_words"], (r.get("abstract") or {}).get("words")))
    if "caption_words_max" in src:
        v = src["caption_words_max"]
        for kind in ("figure", "table"):
            act = ((r.get("captions") or {}).get(kind) or {}).get("max")
            out.append(dict(row("caption_words_max.%s" % kind, _caption_value(v, kind), act), value=v))
    return out


# ------------------------------------------------------------------ CLI
def _fmt(v, spec="%.3f"):
    if v is None:
        return "-"
    return spec % v if isinstance(v, float) else str(v)


def print_table(records: list[dict]) -> None:
    head = ("%-16s %-8s %5s | %4s %3s %3s | %5s %5s %5s | %5s %5s | %5s %5s | %4s %4s | %3s %3s | %s" % (
        "document", "profile", "cov", "absW", "abS", ">40", "bMean", "b>40", "b>60", "i>40", "i>60",
        "num/s", "5+", "figM", "figX", "fig", "tab", "refs end"))
    print(head)
    print("-" * len(head))
    for r in records:
        ab, b, i, rs = r.get("abstract") or {}, r.get("body") or {}, r.get("ird") or {}, r.get("results") or {}
        fc = (r.get("captions") or {}).get("figure") or {}
        ex = r.get("exhibits") or {}
        ref = r.get("refs") or {}
        end = ("p%d %s %.2f" % (ref["end_page"], ref["column"], ref["bottom"])) if ref.get("end_page") else "-"
        print("%-16s %-8s %5.2f | %4s %3s %3s | %5s %5s %5s | %5s %5s | %5s %5s | %4s %4s | %3s %3s | %s" % (
            (("*" if r["own"] else "") + r["key"])[:16], str(r["profile_used"])[:8], r["coverage"],
            _fmt(ab.get("words")), _fmt(ab.get("sentences")), _fmt(ab.get("over40")),
            _fmt(b.get("mean_words"), "%.1f"), _fmt(b.get("share_over40")), _fmt(b.get("share_over60")),
            _fmt(i.get("share_over40")), _fmt(i.get("share_over60")),
            _fmt(rs.get("numbers_per_sentence"), "%.2f"), _fmt(rs.get("share_5plus_numbers")),
            _fmt(fc.get("median"), "%.0f"), _fmt(fc.get("max")), _fmt(ex.get("main_figures")),
            _fmt(ex.get("main_tables")), end))
    if any(r["own"] for r in records):
        print("(* own draft; not in the calibration summary)")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Measure calibration papers and own drafts the same way.",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("--manifest", help="calibration papers (see set.example.json)")
    ap.add_argument("--pdf", action="append", metavar="KEY=PATH", help="a calibration paper (repeatable)")
    ap.add_argument("--own", action="append", metavar="KEY=PATH", help="an own draft (repeatable)")
    ap.add_argument("--template", default="auto", choices=textsplit.PROFILES)
    ap.add_argument("--pool", default=DEFAULT_POOL, help="roles pooled for ird (default %s)" % DEFAULT_POOL)
    ap.add_argument("--results-ranges", help="JSON {key: [[first, last], ...]} of Results lines (manual)")
    ap.add_argument("--marks", help="textsplit hand-marks JSON with one entry per key under documents")
    ap.add_argument("--mask", help="regex removed before counting numbers (default: none)")
    ap.add_argument("--budget", help="venue ceilings to compare the own drafts with")
    ap.add_argument("--dump-text", help="write each measured text to this folder")
    ap.add_argument("--out", help="write the JSON here")
    a = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    if not (a.manifest or a.pdf or a.own):
        ap.print_usage(sys.stderr)
        print("give calibration papers (--manifest, --pdf) and/or own drafts (--own)", file=sys.stderr)
        return 2
    try:
        try:
            mask = re.compile(a.mask) if a.mask else None
        except re.error as exc:
            raise SystemExit("--mask %r is not a valid regular expression (%s)" % (a.mask, exc))
        budget, ceiling_splitter = load_budget(a.budget) if a.budget else (None, None)
        rows = entries_from_args(a)
        ranges = _load_ranges(a.results_ranges) if a.results_ranges else {}
        records = [measure(e, a, len(rows), ranges, mask) for e in rows]
    except SystemExit as exc:
        if isinstance(exc.code, str):
            print("ERROR: %s" % exc.code, file=sys.stderr)
            return 2
        raise
    except (OSError, ValueError) as exc:
        print("ERROR: %s" % exc, file=sys.stderr)
        return 2
    unknown = sorted(set(ranges) - {r["key"] for r in records})
    print("%s; splitter %s" % (VERSION, textsplit.SPLITTER_VERSION))
    print_table(records)
    summ = summary(records)
    checks = {}
    nc = None
    if a.budget and budget is None:
        print("\nNo ceilings in %s (\"ceilings\": null, or no ceiling key): descriptive only." % a.budget)
    elif budget is not None:
        own = [r for r in records if r["own"]]
        if not own:
            print("\n--budget applies to own drafts only; none was given.")
        nc = sentence_metrics.not_comparable(ceiling_splitter)
        if nc and own:
            print("\nWARNING: the budget's ceilings were measured with %s and this run with %s; nothing is graded "
                  "(re-measure the venue profile with this splitter, or measure the draft with that one)"
                  % (ceiling_splitter or "an unrecorded splitter (no \"splitter\" field)", textsplit.SPLITTER_VERSION))
        for r in own:
            checks[r["key"]] = budget_checks(r, budget, ceiling_splitter)
            print("\nAgainst %s, %s:" % (a.budget, r["key"]))
            for c in checks[r["key"]]:
                print("  %-26s actual %-8s ceiling %-8s %s%s" % (c["key"], _fmt(c["actual"]), _fmt(c["ceiling"]),
                                                                 c["status"], " (%s)" % c["note"] if c["note"] else ""))
    invalid = any(c["status"].startswith("INVALID") for rows_ in checks.values() for c in rows_)
    loud = [r for r in records if r["warnings"]]
    for r in loud:
        for w in r["warnings"]:
            print("WARNING %s: %s" % (r["key"], w))
    if unknown:
        print("WARNING: --results-ranges names keys not measured: %s" % ", ".join(unknown))
    bad = [r["key"] for r in records if r["essential_missing"]]
    if bad:
        msg = ("!!! %d document(s) lack an essential boundary (%s). Their figures are partial: check "
               "the warnings above and supply --template, --marks or --results-ranges before using them."
               % (len(bad), ", ".join(bad)))
        print(msg)
        print(msg, file=sys.stderr)
    if a.out:
        out = dict(tool=VERSION, splitter=textsplit.SPLITTER_VERSION,
                   measured=datetime.date.today().isoformat(),
                   args=dict(template=a.template, pool=a.pool, mask=a.mask, results_ranges=a.results_ranges,
                             marks=a.marks, manifest=a.manifest, budget=a.budget),
                   documents=records, summary=summ, checks=checks,
                   ceiling_splitter=ceiling_splitter if budget is not None else None,
                   comparable=(nc is None) if budget is not None else None)
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
        print("-> %s" % a.out)
    if invalid:
        print("INVALID budget value(s): see the rows above; write the number alone.", file=sys.stderr)
        return 2
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
