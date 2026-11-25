#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""The kit's one sentence splitter and section detector.

Every script that reports sentence statistics or per-section figures (sentence_metrics,
section_lengths, disc_screen, readability_scan, and venue-review's
calibration measure) splits text here, so a draft and the calibration papers of a venue
are split the same way. Numbers from another splitter are not comparable; cite
SPLITTER_VERSION with every figure.

API
  read_any(path, strip_macros=()) -> SourceText (a str)
      .txt/.md as is; .tex flattened (\\input, \\include, \\subfile, \\import) and cleaned
      by texclean.py, with sections as Markdown headings; .pdf through pymupdf, one text
      block per paragraph, blocks separated by a blank line; .docx through zipfile, with
      Title and Heading 1-3 paragraphs written as Markdown headings. The result carries
      `source` ("pdf", "tex", "docx", "md" or "text"), which find_sections reads, and
      `missing`, the LaTeX inputs that were not found; each of those is also printed to
      stderr as "WARNING: input not found: <name>". input_warnings(text) words them for a
      caller's own output.
  split_sentences(text, min_words=1) -> list[str]
      Paragraph-aware (blank lines end a sentence), joins hard-wrapped lines, rejoins words
      hyphenated at a line end, and does not split after abbreviations (e.g., i.e., et al.,
      Fig., Sec., Eq., vs., cf., No., ...), dotted acronyms and initials (U.S., Ph.D., J.R.)
      or inside decimals. A lone capital ("on X. We") ends a sentence. A sentence ends at
      . ! ? followed by space and an upper-case letter, an opening quote or bracket, or
      (since 1.2) a digit that is not part of an abbreviation ("masked). 44 sets of").
  prose(text, dropped=None, source=None) -> str
      Running prose only (see the function): boilerplate, table rows, captions and label
      blocks are removed, with a count of what was dropped written into `dropped` when a
      dict is passed (units and words, by rule; dropped_line(d) words it). Every measuring
      script prints that line and files it in its JSON, so the exclusion is never silent.
      `source` (else the text's own, from read_any, sections_by_role or tagged) decides
      the line rule: in a .tex/.md/.docx draft only pipe-table lines and runs of three
      bare numbers are table lines, so hard-wrapped number-dense prose is whole at every
      wrap width; in plain text a number-heavy line is dropped unless it continues a
      sentence. Heading lines are neither prose nor counted.
  find_sections(text, profile="auto", source=None) -> list[dict]
      One dict per heading, in order: {name, start, end, level, role, number, kind,
      body_end, inline, profile}. Lines are 0-based; `start` is the heading line; `end`
      (exclusive) is the next heading of the same or a higher level, so a section contains
      its subsections; `body_end` is the next heading of any level, so lines
      start+1..body_end are the section's own text. `inline` holds text that follows a
      run-in heading on the same line ("Abstract This paper ..."). `role` is a canonical
      role (abstract, intro, related, data_method, results, discussion, limitations,
      conclusion, references, appendix, ethics, acknowledgments, checklist, front,
      structure, use_cases) or None. A subsection takes its parent's role when the parent
      has one, except that a Limitations, Conclusion or Ethics subsection keeps its own
      (kept_role), so a Discussion does not contain its Limitations. In plain text, an
      Abstract that runs past 400 words ends after its first paragraph, and an implicit
      "Introduction (unlabelled)" section (kind "implicit") starts there.
      Profiles for plain text (PDF text layers): "aaai" (numbered or unnumbered headings in
      title case), "acm" (numbered upper-case section headings, "2.1 Title Case"
      subsections), "springer" (numbered headings, run-in "Abstract", Keywords and JEL
      lines), "generic" (all of these, "1." and Elsevier's "1 . Introduction" numbering,
      roman numerals, and upper-case lines with two or more words of four letters or more).
      Elsevier's spaced-capital labels (A B S T R A C T, H I G H L I G H T S,
      A R T I C L E  I N F O) are read as the words they spell; Highlights and Article info
      are front matter. In every plain profile a numbered line that reads as a sentence (a
      list item or footnote), an upper-case acronym or statistic line (AIC, ANOVA, "USA,
      UK"), a line printed three or more times (a running header), and a lone number before
      the first Abstract or known heading (a page number above the title) are not headings;
      an upper-case heading wrapped over two lines, or broken inside a word, is joined.
      "auto" picks a profile with detect_profile(); when
      that finds no template signal (generic), it also parses as aaai and acm and keeps
      one of those only when it finds at least two more distinct body roles.
      Markdown "#" headings and LaTeX \\section commands are recognised when the text is
      markup (detect_profile): never for PDF text, and for plain text of unknown origin
      only when the first of them comes before the first numbered or named body heading.
      `source` defaults to the text's own (read_any sets it).
  structure_warnings(text, sections) -> list[str]
      Why the per-section figures may be wrong: coverage below COVERAGE_WARN, sections
      without a role holding more than ROLELESS_WARN of the body words, no section with
      the intro, results or discussion role, or no Abstract heading (the abstract then
      comes from the paragraphs before the first Keywords line, and a Highlights block
      may be taken for it). Every measuring script prints them.
  abstract(text, profile="auto", source=None) -> str | None
      The abstract, from an "Abstract" heading (own line, run-in or spaced capitals), a
      LaTeX abstract environment or \\abstract{..}, or, with no label, the paragraphs just
      before the first Keywords / CCS Concepts line (bullet lists are never taken). It ends
      at Keywords, CCS Concepts, JEL, Index Terms, ACM Reference Format or the
      Introduction. Template boilerplate is removed. With hand marks, use
      marked_abstract(text, sections) instead.
  coverage(sections, n_lines) -> float
      Share of lines that fall under a recognised heading. Below about 0.85 the per-section
      figures are not trustworthy; supply hand marks instead.
  load_marks(path, key=None, n_lines=None) -> list[dict]
      Section marks entered by hand, as the same dicts with kind "manual". Format:
        {"source": "manual", "note": "who marked it, when",
         "marks": [[5, "abstract"], [32, "intro", "1 Introduction"], [913, "discussion"],
                   [1121, "END"]]}
      Line numbers are 1-based heading lines as an editor shows them; "END" closes the last
      section. A file holding several documents nests them: {"documents": {"<key>": {...}}}.
  Helpers: detect_profile, paragraphs, prose, new_dropped, merge_dropped, dropped_line,
  section_text, sections_by_role (its values carry the text's source), tagged (a str
  with a source, for a caller that cuts a document into parts), role_for, kept_role,
  marked_abstract, input_warnings, count_words, docx_paragraphs, pdf_text; constants
  SPLITTER_VERSION, STAT_MIN_WORDS (sentences shorter than this are labels or run-in
  heads and are left out of statistics; sentence_metrics, disc_screen and
  readability_scan all use this one constant), MARKUP_SOURCES, COVERAGE_WARN,
  ROLELESS_WARN.

Versions. 1.0: first release. 1.1: section detection only. 1.2 (2026-09-29): prose()
keeps number-dense paragraphs that end a sentence and hard-wrapped numeric lines inside a
sentence (in a .tex/.md/.docx draft every such line, at every wrap width; in plain text
by the signs _in_sentence lists), drops table rows (pipe lines, runs of bare numbers,
number-only rows with thousands separators) and counts what it drops, headings excluded;
a digit may open a sentence; soft hyphens in PDF text are removed; Elsevier layouts
(spaced-capital labels, "1 ." numbering, back-matter statements) are parsed; a lone
number before the title is not a heading. Numbers from 1.1 and earlier are not
comparable with 1.2 (sentence and number counts moved); a budget's ceilings block
records the splitter its ceilings were measured with, and the measuring scripts refuse
to grade against another.

CLI
  python textsplit.py <file> [--profile auto] [--marks marks.json [--key K]]
                      [--strip-macros todo,hl] [--sentences] [--json out.json]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from collections import Counter
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

SPLITTER_VERSION = "textsplit 1.2 (2026-09-29)"
STAT_MIN_WORDS = 4      # the one minimum for every sentence statistic (see the docstring)
PROFILES = ("auto", "aaai", "acm", "springer", "generic")
COVERAGE_WARN = 0.85
ROLELESS_WARN = 0.10     # share of body words under sections without a role
CORE_ROLES = ("intro", "results", "discussion")
KEEP_OWN_ROLES = {"limitations", "conclusion", "ethics"}   # a subsection keeps these roles
SCORED_ROLES = {"intro", "related", "data_method", "results", "discussion", "limitations", "conclusion"}

# ------------------------------------------------------------------ sentences
ABBREVIATIONS = {
    "e.g", "i.e", "cf", "vs", "al", "fig", "figs", "sec", "secs", "eq", "eqs", "tab", "no",
    "nos", "app", "ref", "refs", "ch", "vol", "pp", "p", "approx", "resp", "viz", "ca", "dr",
    "mr", "mrs", "ms", "prof", "st", "jr", "sr", "inc", "ltd", "co", "corp", "n.b", "var", "avg", "std",
}
_BOUNDARY = re.compile(r"([.!?]+)([\"'\u201d\u2019)\]]*)(\s+)")
_OPENERS = "\"'\u201c\u2018(["
_TERMINAL = re.compile(r"[.!?][\"'\u201d\u2019)\]]*\s*$")
MD_HEAD = re.compile(r"^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$")


def count_words(s: str) -> int:
    """Whitespace tokens that carry a letter or digit."""
    return sum(1 for t in s.split() if re.search(r"[A-Za-z0-9\u00C0-\u024F]", t))


def _no_split_before(chunk: str) -> bool:
    """True when the period that ends `chunk` belongs to an abbreviation or an initial."""
    tok = chunk.split()[-1] if chunk.split() else ""
    tok = tok.lstrip("([\"'\u201c\u2018").rstrip(".")
    low = tok.lower()
    if low in ABBREVIATIONS:
        return True
    # a lone capital is not treated as an initial: "on X. We" ends a sentence far more
    # often in papers than "J. Smith" continues one
    if re.fullmatch(r"(?:[A-Z]\.){1,3}[A-Z]", tok):      # J.R. Smith, U.S.A.
        return True
    if re.fullmatch(r"(?:[A-Za-z]{1,2}\.)+[A-Za-z]{1,2}", tok):  # U.S, Ph.D, e.g
        return True
    return False


def _split_paragraph(p: str) -> list[str]:
    out, start = [], 0
    for m in _BOUNDARY.finditer(p):
        nxt = p[m.end():m.end() + 2]
        if not nxt:
            continue
        c = nxt[0]
        # a digit may open the next sentence ("masked). 44 sets of items followed."); the
        # abbreviation test below keeps "Fig. 3", "et al. 2020", "No. 5" and "p. 12" whole
        if not (c.isupper() or c.isdigit()
                or (c in _OPENERS and (len(nxt) < 2 or nxt[1].isupper() or nxt[1].isdigit()))):
            continue
        if m.group(1) == "." and _no_split_before(p[start:m.start()]):
            continue
        out.append(p[start:m.end(2)].strip())
        start = m.end()
    tail = p[start:].strip()
    if tail:
        out.append(tail)
    return [s for s in out if s]


def _join_lines(lines: list[str]) -> str:
    s = ""
    for ln in lines:
        ln = ln.strip()
        if not ln:
            continue
        if s.endswith("-") and len(s) > 1 and s[-2].isalpha() and ln[:1].islower():
            s = s[:-1] + ln
        else:
            s = (s + " " + ln) if s else ln
    return re.sub(r"\s+", " ", s).strip()


def _heading_title(ln: str) -> str | None:
    """The title of a Markdown '#' or LaTeX \\section line, else None."""
    m = MD_HEAD.match(ln)
    if m:
        return m.group(2).strip()
    t = TEX_HEAD.match(ln)
    if t:
        return re.sub(r"\\[a-zA-Z]+\*?|[{}]", "", t.group(2)).strip()
    return None


def _raw_blocks(text: str) -> list[tuple[list[str], bool]]:
    """Runs of non-blank lines in order, each flagged True when it is a Markdown or LaTeX
    heading line, which stands alone (as its title) and never joins a paragraph."""
    blocks: list[tuple[list[str], bool]] = []
    cur: list[str] = []
    for ln in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if not ln.strip():
            if cur:
                blocks.append((cur, False))
                cur = []
            continue
        title = _heading_title(ln)
        if title is not None:
            if cur:
                blocks.append((cur, False))
                cur = []
            blocks.append(([title], True))
            continue
        cur.append(ln)
    if cur:
        blocks.append((cur, False))
    return blocks


def _merge_blocks(blocks: list[tuple[str, bool, bool]]) -> list[tuple[str, bool, bool]]:
    """(text, is_heading, flag) blocks with a column or page break rejoined: a block that
    stops without end punctuation followed by one starting in lower case is joined to it
    (the flag of the join is either flag). Empty blocks are dropped."""
    out: list[tuple[str, bool, bool]] = []
    for p, is_head, flag in blocks:
        if not p:
            continue
        if out and not is_head and not out[-1][1] and not _TERMINAL.search(out[-1][0]) and p[:1].islower():
            prev = out[-1][0]
            joined = prev[:-1] + p if (prev.endswith("-") and prev[-2:-1].isalpha()) else prev + " " + p
            out[-1] = (joined, False, out[-1][2] or flag)
        else:
            out.append((p, is_head, flag))
    return out


def paragraphs(text: str) -> list[str]:
    """Blank-line-separated paragraphs with hard wraps joined. A paragraph that stops
    without end punctuation and is followed by one starting in lower case is rejoined
    (a column or page break in PDF text). Markdown '#' and LaTeX \\section heading lines
    stand alone, as their titles."""
    return [p for p, _, _ in _merge_blocks([(_join_lines(ls), h, False) for ls, h in _raw_blocks(text)])]


def split_sentences(text: str, min_words: int = 1) -> list[str]:
    """Sentences of `text`, in order; see the module docstring for the rules."""
    out = []
    for p in paragraphs(text):
        for s in _split_paragraph(p):
            if count_words(s) >= min_words:
                out.append(s)
    return out


# ------------------------------------------------------------------ boilerplate and prose
JUNK = re.compile("|".join([
    r"Copyright\s*(?:\u00a9|\(c\))", r"Association for the Advancement of Artificial Intelligence",
    r"www\.aaai\.org", r"All rights reserved", r"^\s*Proceedings of the\b",
    r"Permission to make digital or hard copies", r"ACM ISBN", r"doi\.org/10\.1145",
    r"Publication rights licensed to", r"\u00a9\s*\d{4}\s+(?:Copyright held by|Association for Computing Machinery)",
    r"^\s*=+\s*PAGE", r"^\s*\d{1,4}\s*$", r"^\s*[A-Z][A-Za-z]{1,10}\s?['\u2019]\d{2},\s+[A-Z][a-z]+\s+\d{1,2}",
    r"^\s*Vol\.:\(0123456789\)", r"^\s*https?://\S+\s*$",
]), re.I)
CAPTION = re.compile(r"^\s*(?:Figure|Fig\.|Table|Tab\.)\s*\d+[a-z]?\s*[:.|]")


def _alpha_ratio(s: str) -> float:
    chars = [c for c in s if not c.isspace()]
    return sum(c.isalpha() for c in chars) / len(chars) if chars else 0.0


# prose() thresholds (textsplit 1.2). A line is a table row or an axis when its alphabetic
# share is under LINE_ALPHA_SHORT with six words or fewer, or under LINE_ALPHA_LONG with
# more, unless it continues a sentence. A joined paragraph under PARA_ALPHA is dropped only
# when it does not end a sentence or has fewer than PARA_KEEP_WORDS words, so a
# statistics-dense Results paragraph that ends a sentence is kept and counted.
LINE_ALPHA_SHORT = 0.4
LINE_ALPHA_LONG = 0.5
LINE_SHORT_WORDS = 6
PARA_ALPHA = 0.55
PARA_KEEP_WORDS = 20
PARA_LABEL_WORDS = 12    # a block without end punctuation and fewer words is a label
FUNC_WORDS = {"a", "an", "and", "are", "as", "at", "be", "but", "by", "for", "from", "in", "is", "its",
              "no", "not", "of", "on", "or", "per", "than", "that", "the", "their", "to", "was", "were",
              "which", "with", "we", "vs", "versus", "over", "under", "between", "among"}
# words a hard-wrapped line can stop on only in the middle of a sentence (prose(), plain text)
MID_WORDS = FUNC_WORDS | {"then", "while", "where", "when", "because", "although", "though", "if", "so",
                          "yet", "nor", "into", "onto", "about", "after", "before", "against", "across",
                          "through", "within", "without", "whose", "each", "every", "all", "both", "either",
                          "neither", "only", "also", "has", "have", "had", "been", "being", "will", "would",
                          "could", "should", "may", "might", "can", "cannot", "does", "did", "do", "rose",
                          "fell", "reached", "scored", "averaged", "n", "p", "r", "ci", "sd", "se", "df",
                          "odds", "ratio", "mean", "median", "range", "total", "versus"}
MARKUP_SOURCES = ("tex", "md", "docx")   # hard-wrapped drafts whose tables are never inline
_CLAUSE_END = re.compile(r"[,;:]\s*$")
_OPERATOR_END = re.compile(r"[=<>+±×]\s*$")          # "n =", "p <", "0.42 +" at a wrap
_PROSE_COMMA = re.compile(r"(?<!\d),|,(?!\d{3}(?!\d))")          # a comma that is not a thousands separator
_PROSE_LIST = re.compile(r",\s+[A-Za-z(“\"]")               # ", Model B", ", (SD": a list in prose
_SENTENCE_CLOSE = re.compile(r"[.!?][\"'”’]*$")          # "(SD 6.0)." closes a sentence, "0.02 (n.s.)" does not
_LOWER_WORD = re.compile(r"(?<![A-Za-z])[a-z]+(?![A-Za-z])")
_INNER_BOUNDARY = re.compile(r"(?<=[a-z0-9)%])[.!?][\"')\]]*\s+(?=[A-Z][a-z])")
# three or more bare numbers in a row ("0.42 0.38 0.46", "4.959*** 5.030*** 5.172***", "(0.088) (0.087) (0.084)"):
# prose separates its numbers with commas, "and" or "to"
_NUMERIC_RUN = re.compile(r"(?:(?<!\S)[(\[]?[-−+]?\d[\d.]*%?\**[)\]]?(?!\S)\s+){2}(?<!\S)[(\[]?[-−+]?\d[\d.]*%?\**[)\]]?(?!\S)")
CAPTION_MAX_WORDS = 120   # a longer block that opens with "Table 1:" is a caption glued to the prose after it
DROP_RULES = ("junk", "table_line", "caption", "short", "alpha", "label")


def new_dropped() -> dict:
    """An empty prose() drop record: units and words dropped, by rule."""
    return dict(lines=0, paragraphs=0, words=0, rules={r: 0 for r in DROP_RULES})


def merge_dropped(total: dict, part: dict) -> dict:
    """Add `part` (a prose() drop record) into `total`, returned."""
    for k in ("lines", "paragraphs", "words"):
        total[k] = total.get(k, 0) + part.get(k, 0)
    rules = total.setdefault("rules", {r: 0 for r in DROP_RULES})
    for r, n in part.get("rules", {}).items():
        rules[r] = rules.get(r, 0) + n
    return total


def dropped_line(d: dict | None, label: str = "") -> str:
    """One line saying what prose() left out ('' when nothing was)."""
    if not d or not (d.get("lines") or d.get("paragraphs")):
        return ""
    rules = ", ".join("%s %d" % (r, n) for r, n in d.get("rules", {}).items() if n)
    return "%sprose filter dropped %d line(s) and %d paragraph(s), %d words (%s)" % (
        (label + ": ") if label else "", d["lines"], d["paragraphs"], d["words"], rules)


def _mid_sentence(prev: str | None) -> bool:
    """True when `prev`, the kept line before a number-heavy line in the same block of
    plain text, stops in the middle of a sentence: it ends on clause punctuation, an
    operator, an open bracket, a word broken at a hyphen, an abbreviation ("et al.") or a
    word that cannot end a sentence (MID_WORDS: "and", "of", "across", "n", "CI"). A line
    that ends on a bracketed statistic ("(0.27-0.35)") or a bare word gives no sign, since
    in a PDF text layer a table can follow a prose line with no blank line between."""
    if not prev:
        return False
    if _TERMINAL.search(prev) and not (prev.endswith(".") and _no_split_before(prev)):
        return False
    if _CLAUSE_END.search(prev) or _OPERATOR_END.search(prev) or re.search(r"[(\[]\s*$", prev):
        return True
    if prev.count("(") > prev.count(")") or prev.count("[") > prev.count("]"):
        return True
    last = prev.split()[-1]
    if last.endswith("-") and last[-2:-1].isalpha():
        return True
    if last.endswith(".") and _no_split_before(prev):
        return True
    return last.lower().strip("\"'“‘([") in MID_WORDS


def _in_sentence(s: str, nxt: str | None, prev: str | None = None) -> bool:
    """True when a number-heavy line of plain text is part of running prose rather than a
    table row: it opens in lower case; it ends on clause punctuation or an operator
    ("..., Model B 0.31 (0.27-0.35)," / "n ="); it closes, at the end of its block, the
    sentence the line before it left open ("... and 49.8%" / "(SD 6.0).", "... 220 and" /
    "190."); the next line carries on in lower case, or opens with a bracket or a digit
    and reads as a clause ("(0.24-0.33) and Model D", "0.10 and 0.15, with SEs of"); it
    lists items and stops on a word ("..., Model B 0.31 (0.27-0.35), Model" / "C 0.28");
    it opens or closes a bracket that a neighbouring line completes ("(95% CI" / "0.46),
    n = 1,204;"); it holds a sentence boundary inside it ("p < .001. Across all"); it is a
    whole sentence of PARA_KEEP_WORDS words; it reads as a clause (a function word when
    it opens with a number or a bracket, two when it opens with a word); or the kept line
    before it stopped mid-sentence (_mid_sentence). A line of numbers alone ("(0.102)
    (0.100) (0.097)", "13.98 % 7,645 92.35 %") is inside a sentence only when the
    sentence's own punctuation shows: a comma that is not a thousands separator or an
    open bracket. A line carrying three bare numbers in a row ("GPT-4 0.42 0.38 0.46",
    "(0.088) (0.087) (0.084)") is a table row whatever its neighbours, unless its own text
    shows one of the first signs."""
    c = s[:1]
    if c.islower():
        return True
    if _CLAUSE_END.search(s) or _OPERATOR_END.search(s):
        return True
    run = _NUMERIC_RUN.search(s) is not None
    if not run and not nxt and _SENTENCE_CLOSE.search(s) and prev is not None and not _TERMINAL.search(prev):
        return True   # the end of the sentence the line before it left open ("... and 49.8%" / "(SD 6.0).")
    if not re.search(r"[A-Za-z]", s):
        return _PROSE_COMMA.search(s) is not None or s.count("(") != s.count(")")
    if nxt and (nxt[:1].islower() or (nxt[:1] in "([" and _clause_shaped(nxt))
               or (not run and nxt[:1].isdigit() and _clause_shaped(nxt))):
        return True   # the next line carries the sentence on ("(0.24-0.33) and Model D ...")
    if nxt and not run and _PROSE_LIST.search(s) and re.search(r"[A-Za-z]{2,}$", s):
        return True   # a list wrapped inside an item ("..., Model B 0.31 (0.27-0.35), Model" / "C 0.28")
    if s.count("(") != s.count(")") or s.count("[") != s.count("]"):
        return True
    m = _INNER_BOUNDARY.search(s)
    if m and not (s[m.start()] == "." and _no_split_before(s[:m.start()])):
        return True
    n = len(s.split())
    if _TERMINAL.search(s) and n >= PARA_KEEP_WORDS:
        return True
    nfunc = sum(w in FUNC_WORDS for w in _LOWER_WORD.findall(s))
    if re.match(r"[(\[\"'“‘]|[-−+.]?\d", s):
        if nfunc >= 1:
            return True
    elif nfunc >= 2:
        return True
    return not run and _mid_sentence(prev)


def _clause_shaped(s: str) -> bool:
    """A line that ends on clause punctuation, carries a function word, or lists items
    with a comma before a word or a bracket ("(0.27-0.35), Model C 0.28")."""
    return _CLAUSE_END.search(s) is not None or _PROSE_LIST.search(s) is not None or \
        any(w in FUNC_WORDS for w in _LOWER_WORD.findall(s))


def _table_line(s: str, nxt: str | None, prev: str | None = None, markup: bool = False) -> bool:
    """A table row, an axis or a cell: a Markdown pipe-table line, a number-heavy line
    (alphabetic share under LINE_ALPHA_SHORT with LINE_SHORT_WORDS words or fewer, under
    LINE_ALPHA_LONG with more) or a line carrying three bare numbers in a row, that is not
    part of a sentence (_in_sentence; `prev` is the kept line before it in the same block).
    In a markup draft (`markup`: .tex, .md or .docx, whose tables are tabular environments,
    pipe tables or table cells and never lines inside a paragraph) only a pipe line or a
    run of three bare numbers is a table line: a number-heavy line in a paragraph there is
    hard-wrapped prose, whatever its shape."""
    if s.startswith("|") and s.count("|") >= 2:
        return True
    n = len(s.split())
    a = _alpha_ratio(s)
    heavy = (n <= LINE_SHORT_WORDS and a < LINE_ALPHA_SHORT) or (n > LINE_SHORT_WORDS and a < LINE_ALPHA_LONG)
    run = _NUMERIC_RUN.search(s) is not None
    if not heavy and not run:
        return False
    if markup and not run:
        return False
    return not _in_sentence(s, nxt, prev)


def prose(text: str, dropped: dict | None = None, source: str | None = None) -> str:
    """Running prose only. Line by line inside each block (before hard wraps are joined):
    template boilerplate (JUNK) and table lines are dropped (_table_line). In a .tex, .md
    or .docx draft (`source` in MARKUP_SOURCES, read from the text's own `source` when
    read_any or sections_by_role produced it) a table line is a pipe-table line or a run
    of three bare numbers, nothing else: a draft's tables are never lines inside a
    paragraph, so a number-heavy hard-wrapped line there is prose at every wrap width. In
    plain text (a PDF text layer, `source` "pdf", "text" or none) a number-heavy line is
    dropped unless it continues a sentence (_in_sentence: it opens in lower case, with a
    bracket or with a number that reads as a clause, ends mid-clause, closes the sentence
    the line before it left open, lists items, the next line carries on, or the kept line
    before it stopped on a clause mark, an operator, an open bracket or a word that
    cannot end a sentence). Paragraph by paragraph: captions, blocks under STAT_MIN_WORDS
    words, short label blocks without end punctuation, and number-heavy blocks
    (alphabetic share under PARA_ALPHA) that do not end a sentence or run under
    PARA_KEEP_WORDS words. A number-dense paragraph that ends a sentence with
    PARA_KEEP_WORDS words or more is kept, so it reaches the number-density figures, and
    so is what remains of one after the line rule took a line from it (the loss is counted,
    the paragraph is never lost whole). Heading lines are neither prose nor counted as
    dropped. Paragraphs come back joined, separated by blank lines. Pass `dropped`
    (new_dropped()) to get the count of what was left out."""
    d = dropped if dropped is not None else new_dropped()
    source = source if source is not None else getattr(text, "source", None)
    markup = source in MARKUP_SOURCES
    blocks: list[tuple[str, bool, bool]] = []
    for lines, is_head in _raw_blocks(text):
        if is_head:
            blocks.append((lines[0], True, False))
            continue
        kept: list[str] = []
        prev: str | None = None
        lost = 0
        for i, ln in enumerate(lines):
            s = ln.strip()
            nxt = lines[i + 1].strip() if i + 1 < len(lines) else None
            rule = None
            if JUNK.search(ln):
                rule = "junk"
            elif _table_line(s, nxt, prev, markup):
                rule = "table_line"
            if rule:
                d["lines"] += 1
                d["words"] += count_words(s)
                d["rules"][rule] = d["rules"].get(rule, 0) + 1
                lost += rule == "table_line"
                continue
            kept.append(ln)
            prev = s
        orig = _join_lines(lines)
        protected = bool(lost) and _TERMINAL.search(orig) is not None and count_words(orig) >= PARA_KEEP_WORDS
        blocks.append((_join_lines(kept), False, protected))
    out = []
    for p, is_head, protected in _merge_blocks(blocks):
        if is_head:
            continue
        n = count_words(p)
        rule = None
        if CAPTION.match(p) and n > CAPTION_MAX_WORDS:
            # text without blank lines: the caption's sentence is glued to the prose after it
            sents = _split_paragraph(p)
            if len(sents) > 1:
                d["paragraphs"] += 1
                d["words"] += count_words(sents[0])
                d["rules"]["caption"] = d["rules"].get("caption", 0) + 1
                p = " ".join(sents[1:])
                n = count_words(p)
        if CAPTION.match(p):
            rule = "caption"
        elif n < STAT_MIN_WORDS:
            rule = "short"
        elif not protected and _alpha_ratio(p) < PARA_ALPHA and (not _TERMINAL.search(p) or n < PARA_KEEP_WORDS):
            rule = "alpha"
        elif not _TERMINAL.search(p) and n < PARA_LABEL_WORDS:
            rule = "label"
        if rule:
            d["paragraphs"] += 1
            d["words"] += n
            d["rules"][rule] = d["rules"].get(rule, 0) + 1
            continue
        out.append(p)
    return "\n\n".join(out)


# ------------------------------------------------------------------ roles
ROLE_KEYS = {  # first match wins, in this order; keys match at a word start
    "abstract": ["abstract"],
    "checklist": ["checklist"],
    "references": ["reference", "bibliograph", "works cited"],
    "appendix": ["appendix", "appendices", "supplementa"],
    "front": ["keyword", "key words", "ccs concepts", "index terms", "jel", "acm reference format",
              "subject classification", "highlights", "article info"],
    # journal back matter: statements the data_method and results keys would otherwise claim
    "acknowledgments": ["acknowledg", "funding", "declaration", "data availability", "code availability",
                        "credit authorship", "author contribution", "competing interest", "conflict of interest",
                        "statement of using ai", "ai tool"],
    "ethics": ["ethic", "broader impact"],
    "intro": ["introduction"],
    "related": ["related", "background", "theory", "theoretical", "literature", "prior"],
    "data_method": ["data", "method", "material", "design", "measure", "collection", "approach", "model",
                    "experimental setup"],
    "results": ["result", "finding", "evaluation", "validation", "analysis", "rq"],
    "discussion": ["discussion", "implication"],
    "limitations": ["limitation", "threat"],
    "conclusion": ["conclusion", "concluding"],
    "structure": ["structure", "codebook", "dataset description"],
    "use_cases": ["use case", "reuse", "applications"],
}
BODY_EXCLUDED = {"front", "abstract", "references", "appendix", "checklist"}


def role_for(name: str, explicit: dict | None = None) -> str | None:
    """Canonical role of a heading; `explicit` maps heading substrings to roles first."""
    h = (name or "").lower()
    for k, v in (explicit or {}).items():
        if k.lower() in h:
            return v
    for role, keys in ROLE_KEYS.items():
        if any(re.search(r"(?<![a-z])" + re.escape(k), h) for k in keys):
            return role
    return None


def kept_role(name: str) -> str | None:
    """The role a subsection keeps instead of its parent's (KEEP_OWN_ROLES), or None:
    its own role when that is limitations, conclusion or ethics, and also a heading that
    names one of them after a broader key matched first ("Model Limitations" is not
    data_method here). A heading that names the discussion ("Discussion and Limitations")
    keeps nothing and follows its parent."""
    own = role_for(name)
    if own in KEEP_OWN_ROLES:
        return own
    if own not in (None, "data_method"):
        return None
    h = (name or "").lower()
    for role in ("limitations", "conclusion", "ethics"):
        if any(re.search(r"(?<![a-z])" + re.escape(k), h) for k in ROLE_KEYS[role]):
            return role
    return None


# ------------------------------------------------------------------ headings
TEX_HEAD = re.compile(r"^\s*\\(section|subsection|subsubsection)\*?\s*(?:\[[^\]]*\])?\s*\{(.*)\}\s*(?:\\label\{[^}]*\}\s*)?$")
# "2 Title", "2. Title", "2.1 Title" and Elsevier's "2 . Title" (a space before the period)
NUMBERED = re.compile(r"^\s*(\d{1,2}(?:\.\d{1,2}){0,3})\s*(\.?)\s+(\S.*?)\s*$")
MARKUP_NUMBER = re.compile(r"^(\d{1,2}(?:\.\d{1,2}){0,3})\s*\.?\s+(\S.*)$")
ROMAN = re.compile(r"^\s*([IVX]{1,5})\.\s+(\S.*?)\s*$")
# Elsevier prints its front-matter labels as spaced capitals: "A B S T R A C T",
# "A R T I C L E  I N F O" (two spaces between words)
SPACED_CAPS = re.compile(r"^\s*(?:[A-Z](?: {1,2}|$)){3,}\s*$")
FRONT_KNOWN = ("abstract", "front", "highlights", "article info")   # the front zone's known kinds
LONE_NUMBER = re.compile(r"^\s*(\d{1,2}(?:\.\d{1,2}){0,3})\.?\s*$")
ABSTRACT_LINE = re.compile(r"^\s*(abstract)\b\s*[.:\u2014\u2013-]?\s*(.*)$", re.I)
FRONT_MARK = re.compile(
    r"^\s*(CCS\s+Concepts|Keywords|Key\s*words|Additional\s+Key\s+Words(?:\s+and\s+Phrases)?|Index\s+Terms|"
    r"JEL(?:\s+(?:Classification|codes?))?|ACM\s+Reference\s+Format|Mathematics\s+Subject\s+Classification)"
    r"\b\s*[:.\u2014\u2013-]?\s*(.*)$", re.I)
KNOWN = [
    "abstract", "introduction", "background", "related work", "related works", "related literature",
    "prior work", "literature review", "theory", "theoretical framework", "theoretical background",
    "conceptual framework", "hypotheses", "research questions", "data", "dataset", "datasets",
    "data collection", "materials", "method", "methods", "methodology", "research design",
    "study design", "experimental setup", "experimental design", "experiments", "measures",
    "measurement", "approach", "analysis", "analyses", "results", "findings", "evaluation",
    "case study", "discussion", "discussions", "general discussion", "implications", "limitation",
    "limitations", "future work",
    "conclusion", "conclusions", "concluding remarks", "summary", "ethics statement",
    "ethical considerations", "ethics", "broader impact", "broader impacts", "acknowledgments",
    "acknowledgements", "acknowledgment", "acknowledgement", "funding", "declarations",
    "data availability", "code availability", "references", "bibliography", "works cited",
    "appendix", "appendices", "supplementary material", "supplementary materials",
    "paper checklist", "ethics checklist", "reproducibility checklist", "overview",
    "preliminaries", "problem statement", "problem formulation",
    "highlights", "article info", "credit authorship contribution statement",
    "declaration of competing interest", "declaration of interests", "statement of using ai tools",
    "author contributions",
]
UNNUMBERED_IN_NUMBERED = {"abstract", "acknowledgments", "acknowledgements", "acknowledgment",
                          "acknowledgement", "references", "bibliography", "works cited", "appendix",
                          "appendices", "ethics statement", "ethical considerations", "broader impact",
                          "broader impacts", "funding", "declarations", "data availability",
                          "code availability", "supplementary material", "supplementary materials",
                          "paper checklist", "ethics checklist", "reproducibility checklist",
                          "limitation", "limitations",  # ACL venues print an unnumbered Limitations
                          "highlights", "article info", "credit authorship contribution statement",
                          "declaration of competing interest", "declaration of interests",
                          "statement of using ai tools", "author contributions"}
_KNOWN_RE = re.compile(
    r"^\s*(" + "|".join(re.escape(k) for k in sorted(KNOWN, key=len, reverse=True)) + r")"
    r"(\s*(?:and|&|,)\s+[A-Za-z][A-Za-z \-]{1,40}|\s*:\s*[A-Za-z][^.]{0,60})?\s*:?\s*$", re.I)


def _plain_profile(text: str) -> str:
    """aaai, acm, springer or generic, from template signals in a PDF text layer."""
    head = "\n".join(text.split("\n")[:400])  # template signals sit on the first pages
    if re.search(r"ACM Reference Format|CCS Concepts|Additional Key Words and Phrases", head, re.I) or \
            len(re.findall(r"^\s*\d{1,2}\s+[A-Z][A-Z ,:&\-]{3,}$", text, re.M)) >= 2:
        return "acm"
    if re.search(r"Association for the Advancement of Artificial Intelligence|www\.aaai\.org|\bAAAI\b", head):
        return "aaai"
    if re.search(r"^\s*JEL\b|Springer Nature|^\s*Keywords\s+\S.*\u00b7", head, re.M):
        return "springer"
    return "generic"


def _md_title_ok(title: str) -> bool:
    """False for '#' lines that are table cells or prompt text ("# of users", "# train"):
    their first word is all lower case. "# iOS apps" passes."""
    words = title.split()
    return bool(words) and not re.fullmatch(r"[a-z][a-z'\-]*", words[0])


def _markup_heads(lines: list[str]) -> tuple[list[dict], int]:
    """Markdown '#' and LaTeX \\section headings, and the number of '#'/\\section lines seen."""
    heads, raw = [], 0
    for i, ln in enumerate(lines):
        m = MD_HEAD.match(ln)
        if m:
            raw += 1
            level, title = len(m.group(1)), m.group(2).strip()
            if not _md_title_ok(title):
                continue
        else:
            t = TEX_HEAD.match(ln)
            if not t:
                continue
            raw += 1
            level = {"section": 1, "subsection": 2, "subsubsection": 3}[t.group(1)]
            title = re.sub(r"\\[a-zA-Z]+\*?|[{}]", "", t.group(2)).strip()
        num = None
        mm = MARKUP_NUMBER.match(title)
        if mm:
            num, title = mm.group(1), mm.group(2)
        heads.append(dict(name=title, start=i, level=level, number=num, kind="heading", inline=""))
    return heads, raw


def detect_profile(text: str, source: str | None = None) -> str:
    """'markup' when the text's structure is Markdown or LaTeX headings, else aaai, acm,
    springer or generic from template signals in the text layer.

    `source` is the reader's format ("pdf", "tex", "docx", "md", "text"); read_any sets it
    on the text it returns and find_sections reads it from there. PDF text is never markup:
    a '#' line in a PDF is a table cell or a prompt. For other text, two or more headings
    (at least half of all '#' lines) are needed, and for plain text of unknown origin the
    first of them must come before the first numbered or named body heading, so a prompt
    or table in an appendix cannot turn a paper into markup."""
    source = source if source is not None else getattr(text, "source", None)
    plain = _plain_profile(text)
    if source == "pdf":
        return plain
    lines = text.split("\n")
    heads, raw = _markup_heads(lines)
    if len(heads) < 2 or len(heads) < raw / 2:
        return plain
    if source in ("tex", "docx", "md"):
        return "markup"
    first_body = next((h["start"] for h in _parse_plain(lines, plain)
                       if h.get("number") or (h.get("known") and h["known"] not in FRONT_KNOWN)),
                      len(lines))
    return "markup" if heads[0]["start"] < first_body else plain


def _valid_title(title: str, profile: str, level: int) -> bool:
    t = title.strip()
    words = t.split()
    if not (1 <= len(words) <= 12) or len(t) > 100:
        return False
    if not t[0].isupper():
        return False
    if re.search(r"[.,;]$", t) or re.search(r"[.!?]\s+\S", t):
        return False
    if _alpha_ratio(t) < 0.6 or re.match(r"(?:Figure|Fig\.|Table|Tab\.)\b", t):
        return False
    if re.search(r"[=%<>]", t) or re.search(r"\d\.\d", t) or len(re.findall(r"\d+", t)) > 1:
        return False
    if profile == "acm" and level == 1 and t.upper() != t:
        return False
    return True


# a numbered line that reads as a sentence is a list item or a footnote, not a heading
FUNC_START = {"while", "this", "these", "those", "we", "it", "its", "our", "although", "though",
              "when", "whereas", "because", "since", "there", "they", "however", "thus", "hence",
              "here", "unlike", "instead", "if"}
FUNC_END = {"in", "of", "the", "a", "an", "to", "with", "and", "or", "that", "for", "by", "on", "as",
            "is", "are", "from", "at", "be", "was", "were"}


def _sentence_like(title: str, nxt: str) -> bool:
    """A long numbered line in sentence case that opens like a clause, or stops on a
    function word while the next line carries on in lower case. Title Case lines ("When
    Rankings Diverge From the List") are headings."""
    w = title.split()
    long_words = [x for x in w if re.match(r"[A-Za-z][A-Za-z'\-]{3,}", x)]
    if long_words and sum(x[0].isupper() for x in long_words) / len(long_words) >= 0.6:
        return False
    if len(w) >= 7 and w[0].lower().strip(",") in FUNC_START:
        return True
    # a footnote wrapped after five words ("4 This evaluation was subjective and mainly" /
    # "assessed the following questions:") opens like a clause and runs on in lower case
    if len(w) >= 5 and w[0].lower().strip(",") in FUNC_START and nxt[:1].islower():
        return True
    return len(w) >= 7 and w[-1].lower() in FUNC_END and nxt[:1].islower()


def _caps_line(s: str) -> bool:
    """An upper-case line that can be a heading: heading characters only, no word glued to
    digits, and at least two words of four or more letters (so AIC, ANOVA or 'USA, UK' are
    not headings)."""
    if not s.isupper() or not (1 <= len(s.split()) <= 8) or re.search(r"[.,;]$", s):
        return False
    if re.search(r"[^A-Z\u00C0-\u00DE0-9 ,:&'\-\u2013\u2014?()]", s):
        return False
    toks = [t.strip(",:()?") for t in s.split()]
    if any(re.search(r"[A-Z]", t) and re.search(r"\d", t) for t in toks):
        return False
    return sum(1 for t in toks if re.fullmatch(r"[A-Z\u00C0-\u00DE][A-Z\u00C0-\u00DE'\-]{3,}", t)) >= 2


def _known(line: str) -> str | None:
    m = _KNOWN_RE.match(line)
    if not m or len(line.split()) > 10:
        return None
    return m.group(1).lower()


def _next_line(lines: list[str], i: int) -> str:
    """The line right after i when it is not blank (a continuation), else ''."""
    return lines[i + 1].strip() if i + 1 < len(lines) and lines[i + 1].strip() else ""


def _unspace_caps(line: str) -> str:
    """'A B S T R A C T' -> 'ABSTRACT', 'A R T I C L E  I N F O' -> 'ARTICLE INFO' (Elsevier
    text layers); any other line unchanged."""
    if not SPACED_CAPS.match(line):
        return line
    words = re.split(r" {2,}", line.strip())
    return " ".join(w.replace(" ", "") for w in words)


def _parse_plain(lines: list[str], use: str) -> list[dict]:
    """Heading candidates of plain text (a PDF text layer) under one profile."""
    lines = [_unspace_caps(ln) for ln in lines]   # same line count: indices stay valid
    n = len(lines)
    cands = []
    top = 0
    numbered_seen = 0
    skip: set[int] = set()
    last_child: dict[str, int] = {}
    after_refs = False
    intro_unnumbered = False  # an unnumbered paper: later numbered lines are list items
    level1_caps: list[bool] = []  # case of the level-1 numbered headings accepted so far
    level1_dots: list[bool] = []  # whether they carried a period ("1 . Introduction", Elsevier)
    # a line printed three or more times is a running header or footer, not a heading
    repeats = Counter(ln.strip() for ln in lines if ln.strip())

    def join_caps(c: dict, at: int) -> None:
        # "RELATED WORK ON EYETRACKING" / "IN INFORMATION SEARCH": one heading on two lines
        nxt = _next_line(lines, at)
        if c["name"].isupper() and nxt and nxt.isupper() and len(nxt.split()) <= 6 and \
                not NUMBERED.match(nxt) and not LONE_NUMBER.match(nxt) and not _known(nxt) and \
                not FRONT_MARK.match(nxt) and not re.search(r"[^A-Z\u00C0-\u00DE0-9 ,:&'\-?()]", nxt):
            c["name"] = c["name"] + " " + nxt
            skip.add(at + 1)

    for i, ln in enumerate(lines):
        s = ln.strip()
        if not s or i in skip:
            continue
        m = NUMBERED.match(s)
        title = None
        num = None
        at = i
        if m and not (m.group(2) and use != "generic"):
            # "2. Text" is a list item in these templates; their headings print "2 Title"
            num, title = m.group(1), m.group(3)
        elif LONE_NUMBER.match(s):
            # "3" on one line and "Results" on the next, as some PDF text layers give it;
            # before the first Abstract or known heading a lone number is a page number
            # above the title, unless the next line is itself a known heading
            j = i + 1
            while j < n and not lines[j].strip():
                j += 1
            if j < n:
                nw = len(lines[j].split())
                early = not any(c.get("known") for c in cands) and not _known(lines[j].strip())
                if not early and (nw <= 7 or (nw <= 12 and lines[j].strip().endswith("?"))):
                    num, title, at = LONE_NUMBER.match(s).group(1), lines[j].strip(), j
        if title is not None and not after_refs and not intro_unnumbered:
            nxt = _next_line(lines, at)
            if title.endswith("-") and title[-2:-1].isalpha() and nxt[:1].islower():
                # a heading broken inside a word ("Choosing a link func-" / "tion"); a longer
                # continuation is a sentence, not a heading
                if len(nxt.split()) <= 3 and not re.search(r"[.!?;:]", nxt):
                    title = title[:-1] + nxt
                    skip.add(at + 1)
                    nxt = _next_line(lines, at + 1)
                else:
                    title = None
        if title is not None and not after_refs and not intro_unnumbered:
            parts = num.split(".")
            level = len(parts)
            t0 = int(parts[0])
            parent = ".".join(parts[:-1])
            # numbers must run in sequence: the next section, or a nearby subsection of
            # the current one (tables, maths and checklist items break this)
            ok_seq = (level == 1 and t0 == top + 1) or \
                     (level > 1 and t0 == top and top > 0 and int(parts[-1]) <= last_child.get(parent, 0) + 2)
            # once two level-1 headings are upper case, a mixed-case "4 Finance ..." is a table row
            ok_case = level > 1 or len(level1_caps) < 2 or not all(level1_caps) or title.isupper()
            # once two level-1 headings print "N . Title", a bare "4 This evaluation ..." is a footnote
            dot = bool(m.group(2)) if (m and at == i) else None
            ok_dot = level > 1 or dot is None or len(level1_dots) < 2 or not all(level1_dots) or dot
            if ok_seq and ok_case and ok_dot and _valid_title(title, use, level) and not _sentence_like(title, nxt):
                if level == 1:
                    top = t0
                    level1_caps.append(title.isupper())
                    if dot is not None:
                        level1_dots.append(dot)
                last_child[parent] = int(parts[-1])
                numbered_seen += 1
                skip.add(at)
                cands.append(dict(name=title, start=at, level=level, number=num, kind="heading", inline=""))
                join_caps(cands[-1], at)
                continue
        if use == "generic":
            r = ROMAN.match(s)
            if r and _valid_title(r.group(2), use, 1):
                cands.append(dict(name=r.group(2), start=i, level=1, number=r.group(1), kind="heading", inline=""))
                join_caps(cands[-1], i)
                continue
        k = _known(s)
        if k and (s[0].isupper() or use == "generic"):
            if k == "introduction":
                intro_unnumbered = True
            if k in ("references", "bibliography", "works cited"):
                after_refs = True  # numbered lines after the references are checklist or appendix items
            cands.append(dict(name=s.rstrip(":").strip(), start=i, level=1, number=None, kind="heading",
                              inline="", known=k))
            continue
        am = ABSTRACT_LINE.match(s)
        if am and (not am.group(2) or count_words(am.group(2)) >= 5):
            cands.append(dict(name="Abstract", start=i, level=1, number=None, kind="heading",
                              inline=am.group(2).strip(), known="abstract", runin=True))
            continue
        fm = FRONT_MARK.match(s)
        if fm:
            cands.append(dict(name=fm.group(1), start=i, level=1, number=None, kind="front",
                              inline=fm.group(2).strip(), known="front"))
            continue
        if use == "generic" and _caps_line(s) and repeats[s] < 3:
            cands.append(dict(name=s, start=i, level=1, number=None, kind="heading", inline=""))
            join_caps(cands[-1], i)
    numbered_mode = numbered_seen >= 2
    kept = []
    for c in cands:
        k = c.get("known")
        # in a numbered paper, an unnumbered line is a heading only for the unnumbered
        # kinds (Abstract, References, Acknowledgments, Appendix, statements, checklists);
        # an unnumbered upper-case line there is a table cell or a statistic, not a heading
        if numbered_mode and not c.get("number") and (not k or (k not in UNNUMBERED_IN_NUMBERED
                                                               and k not in FRONT_KNOWN)):
            continue
        if use != "generic" and not c.get("number") and not k:
            continue
        kept.append(c)
    # the front zone (Abstract, Keywords, CCS Concepts, JEL, Highlights) ends at the first body heading
    first_body = next((c["start"] for c in kept if c.get("number") or
                       (c.get("known") and c["known"] not in FRONT_KNOWN)), n)
    heads = [c for c in kept if not (c.get("known") in FRONT_KNOWN and c["start"] >= first_body)]
    heads.sort(key=lambda c: c["start"])
    # an Abstract that runs on past 400 words has swallowed an unheaded Introduction:
    # end it after its first paragraph and open an implicit Introduction there
    for idx, h in enumerate(heads):
        if h.get("known") != "abstract":
            continue
        stop = heads[idx + 1]["start"] if idx + 1 < len(heads) else n
        if count_words("\n".join(lines[h["start"] + 1:stop])) <= 400:
            break
        seen_words, j = 0, h["start"] + 1
        while j < stop:
            if not lines[j].strip() and seen_words >= 40:
                break
            seen_words += count_words(lines[j])
            j += 1
        if j < stop:
            heads.insert(idx + 1, dict(name="Introduction (unlabelled)", start=j, level=1, number=None,
                                       kind="implicit", inline="", known="introduction"))
        break
    return heads


def _finish(heads: list[dict], n: int, use: str) -> list[dict]:
    """Ends, body ends and roles. A subsection takes its parent's role, except that a
    Limitations, Conclusion or Ethics subsection keeps its own."""
    heads = [dict(h) for h in heads]
    for idx, h in enumerate(heads):
        h["end"] = next((x["start"] for x in heads[idx + 1:] if x["level"] <= h["level"]), n)
        h["body_end"] = heads[idx + 1]["start"] if idx + 1 < len(heads) else n
    stack: list[dict] = []
    for h in heads:
        while stack and stack[-1]["level"] >= h["level"]:
            stack.pop()
        own = "front" if h["kind"] == "front" else role_for(h["name"])
        parent = stack[-1]["role"] if stack else None
        if h["level"] > 1 and parent:
            h["role"] = kept_role(h["name"]) or parent
        else:
            h["role"] = own
        stack.append(h)
    keys = ("name", "start", "end", "level", "role", "number", "kind", "body_end", "inline")
    out = [{k: h.get(k) for k in keys} for h in heads]
    for h in out:
        h["profile"] = use
    return out


def _score(sections: list[dict], lines: list[str]) -> tuple[int, int]:
    """(distinct body roles found, words under a body role): how much of the paper a parse explains."""
    roles, words = set(), 0
    for s in sections:
        if s.get("role") in SCORED_ROLES:
            roles.add(s["role"])
            words += count_words(section_text(lines, s))
    return len(roles), words


def find_sections(text: str, profile: str = "auto", source: str | None = None) -> list[dict]:
    """Headings of `text` as section dicts; see the module docstring."""
    if profile not in PROFILES and profile != "markup":
        raise ValueError("profile must be one of %s" % ", ".join(PROFILES))
    source = source if source is not None else getattr(text, "source", None)
    lines = text.replace("\r\n", "\n").split("\n")
    n = len(lines)
    detected = detect_profile(text, source)
    if detected == "markup" or profile == "markup":
        return _finish(_markup_heads(lines)[0], n, "markup")
    if profile != "auto":
        return _finish(_parse_plain(lines, profile), n, profile)
    if detected != "generic":
        return _finish(_parse_plain(lines, detected), n, detected)
    # no template signal: also parse as aaai and acm, and keep one of those only when it
    # finds at least two more distinct body roles than generic (then the one with more
    # words under a role). Numbered footnotes, affiliations or table rows can capture the
    # generic parse; a single extra role is not enough to leave it, and more words alone is
    # no reason, since a parse that misses headings merges text into the ones it found.
    generic = _finish(_parse_plain(lines, "generic"), n, "generic")
    g_roles = _score(generic, lines)[0]
    best = None
    for cand in ("aaai", "acm"):
        secs = _finish(_parse_plain(lines, cand), n, cand)
        score = _score(secs, lines)
        if score[0] >= g_roles + 2 and (best is None or score > best[0]):
            best = (score, secs)
    return best[1] if best else generic


def structure_warnings(text: str, sections: list[dict]) -> list[str]:
    """Reasons the per-section figures of a parse may be wrong: coverage below
    COVERAGE_WARN, sections without a role holding more than ROLELESS_WARN of the body
    words, or no section taking the intro, results or discussion role. Empty when none."""
    lines = text.split("\n")
    out = []
    cov = coverage(sections, len(lines))
    if cov < COVERAGE_WARN:
        out.append("coverage %.2f is below %.2f: much of the text is under no heading" % (cov, COVERAGE_WARN))
    by_role = sections_by_role(text, sections)
    body = count_words(by_role.get("body", ""))
    other = count_words(by_role.get("other", ""))
    if body and other / body > ROLELESS_WARN:
        names = [s["name"] for s in sections if not s.get("role")]
        out.append("sections without a role hold %.0f%% of the body words (%s%s); their text is in no "
                   "per-role figure" % (100 * other / body, "; ".join(n[:40] for n in names[:5]),
                                        "; ..." if len(names) > 5 else ""))
    missing = [r for r in CORE_ROLES if not any(s.get("role") == r for s in sections)]
    if missing:
        out.append("no section took the role %s; the figures for %s are empty" % (
            ", ".join(missing), "it" if len(missing) == 1 else "them"))
    if sections and not any(s.get("role") == "abstract" for s in sections) \
            and not any(s.get("kind") == "manual" for s in sections) \
            and not re.search(r"\\begin\{abstract\}|\\abstract(?![A-Za-z])\s*\{", text):
        names = {(s.get("name") or "").lower() for s in sections}
        if "highlights" in names:
            out.append("no Abstract heading; a Highlights block is present, so the abstract fallback (the "
                       "paragraphs before the first Keywords line) may have taken the highlights: check it")
        elif any(s.get("kind") == "front" for s in sections):
            out.append("no Abstract heading: the abstract was taken from the paragraphs before the first "
                       "Keywords line; check it")
    return out


def coverage(sections: list[dict], n_lines: int) -> float:
    """Share of the text's lines that fall under a recognised heading."""
    if not n_lines:
        return 0.0
    covered = [False] * n_lines
    for s in sections:
        end = s.get("end")
        end = n_lines if end is None else min(end, n_lines)
        for i in range(max(0, s["start"]), end):
            covered[i] = True
    return sum(covered) / n_lines


def section_text(text_or_lines, section: dict, exclusive: bool = True) -> str:
    """Text of one section without its heading line: its own text (exclusive=True) or the
    text of the section and its subsections."""
    lines = text_or_lines.split("\n") if isinstance(text_or_lines, str) else list(text_or_lines)
    end = section.get("body_end") if exclusive else section.get("end")
    end = len(lines) if end is None else end
    body = "\n".join(lines[section["start"] + 1:end])
    inline = section.get("inline") or ""
    return (inline + "\n" + body) if inline else body


def sections_by_role(text: str, sections: list[dict] | None = None, profile: str = "auto",
                     source: str | None = None) -> dict:
    """{role: text} with each role's own text concatenated in document order (sections
    without a role under "other"); "body" is every role outside BODY_EXCLUDED. Each value
    carries the text's `source` (a SourceText), so prose() knows a hard-wrapped draft."""
    secs = sections if sections is not None else find_sections(text, profile, source)
    src = source if source is not None else getattr(text, "source", None)
    lines = text.split("\n")
    out: dict[str, list[str]] = {}
    for s in secs:
        out.setdefault(s.get("role") or "other", []).append(section_text(lines, s))
    res = {r: _tagged("\n\n".join(v), src) for r, v in out.items()}
    res["body"] = _tagged("\n\n".join(section_text(lines, s) for s in secs
                                      if (s.get("role") or "other") not in BODY_EXCLUDED), src)
    return res


# ------------------------------------------------------------------ abstract
def _flat(text: str) -> str:
    return re.sub(r"\s+", " ", " ".join(paragraphs(prose(text)))).strip()


def abstract(text: str, profile: str = "auto", source: str | None = None) -> str | None:
    """The abstract, or None when none can be found (see the module docstring)."""
    m = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", text, re.S)
    mm = re.search(r"\\abstract(?![A-Za-z])\s*(?=\{)", text)
    if m or mm:
        import texclean
        if m:
            body = m.group(1)
        else:
            args, _ = texclean._macro_args(text, mm.end())
            body = args[0] if args else ""
        return _flat(texclean.clean(body, _fragment=True)) or None
    lines = text.split("\n")
    secs = find_sections(text, profile, source)
    for s in secs:
        if s.get("role") == "abstract":
            got = _flat(section_text(lines, s))
            if got:
                return got
    front = next((s for s in secs if s.get("kind") == "front"), None)
    if front is None:
        return None
    before = paragraphs("\n".join(lines[:front["start"]]))
    picked = []
    for p in reversed(before):
        # a bullet list (an Elsevier Highlights block) is never the abstract
        if count_words(p) < 25 or JUNK.search(p) or re.match(r"^\s*[•●▪\-–*]\s", p):
            if picked:
                break
            continue
        picked.insert(0, p)
    return _flat("\n\n".join(picked)) or None


# ------------------------------------------------------------------ hand marks
def load_marks(path, key: str | None = None, n_lines: int | None = None) -> list[dict]:
    """Section dicts from a hand-marks JSON (kind "manual"); see the module docstring."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if "documents" in data:
        docs = data["documents"]
        if key is None:
            if len(docs) != 1:
                raise ValueError("marks file holds several documents; pass key= one of %s" % ", ".join(docs))
            key = next(iter(docs))
        data = docs[key]
    raw = data.get("marks") or []
    marks = []
    for m in raw:
        if isinstance(m, dict):
            marks.append((int(m["line"]), str(m["role"]), m.get("name")))
        else:
            marks.append((int(m[0]), str(m[1]), m[2] if len(m) > 2 else None))
    marks.sort(key=lambda t: t[0])
    out = []
    for i, (line, role, name) in enumerate(marks):
        if role.upper() == "END":
            continue
        nxt = marks[i + 1][0] - 1 if i + 1 < len(marks) else n_lines
        out.append(dict(name=name or role, start=line - 1, end=nxt, level=1,
                        role=None if role.lower() in ("other", "none") else role,
                        number=None, kind="manual", body_end=nxt, inline="", profile="manual",
                        source="manual"))
    return out


# ------------------------------------------------------------------ readers
W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def docx_paragraphs(path) -> list[tuple[int, str]]:
    """(heading level, text) for every paragraph of a .docx; level 0 is body text.
    Title and Heading 1 are level 1, Heading 2 and 3 levels 2 and 3 (by style id, style
    name or outline level)."""
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
        names: dict[str, str] = {}
        if "word/styles.xml" in z.namelist():
            for st in ET.fromstring(z.read("word/styles.xml")).iter(W_NS + "style"):
                sid = st.get(W_NS + "styleId")
                nm = st.find(W_NS + "name")
                if sid and nm is not None:
                    names[sid] = nm.get(W_NS + "val") or ""
    out = []
    body = root.find(W_NS + "body")
    for p in (body.iter(W_NS + "p") if body is not None else []):
        parts = []
        for el in p.iter():
            if el.tag == W_NS + "t" and el.text:
                parts.append(el.text)
            elif el.tag in (W_NS + "tab", W_NS + "br", W_NS + "cr"):
                parts.append(" ")
        txt = re.sub(r"\s+", " ", "".join(parts)).strip()
        level = 0
        ppr = p.find(W_NS + "pPr")
        if ppr is not None:
            ps = ppr.find(W_NS + "pStyle")
            sid = ps.get(W_NS + "val") if ps is not None else ""
            sname = names.get(sid, sid or "")
            mm = re.match(r"(?i)^heading\s*([1-9])$", sname) or re.match(r"(?i)^heading([1-9])$", sid or "")
            if mm:
                level = int(mm.group(1))
            elif (sname or "").lower() == "title" or sid == "Title":
                level = 1
            else:
                ol = ppr.find(W_NS + "outlineLvl")
                if ol is not None and (ol.get(W_NS + "val") or "").isdigit():
                    level = int(ol.get(W_NS + "val")) + 1
            if level > 3:
                level = 0
        out.append((level, txt))
    return out


def docx_text(path) -> str:
    rows = []
    for level, txt in docx_paragraphs(path):
        if not txt:
            continue
        rows.append(("#" * level + " " + txt) if level else txt)
    return "\n\n".join(rows) + "\n"


_SOFT_HYPHEN = re.compile("­\\s*")


def soft_hyphens(text: str) -> str:
    """Remove soft hyphens (U+00AD) with the whitespace after them: ACM text layers write
    a word hyphenated at a line end as "sys\\xad tems", which would count as two words and
    never match a quote."""
    return _SOFT_HYPHEN.sub("", text)


def pdf_text(path) -> str:
    """Text layer of a PDF, one pymupdf block per paragraph, in content-stream order;
    soft hyphens removed (soft_hyphens)."""
    try:
        import pymupdf
    except ImportError:  # older releases install the module as fitz
        try:
            import fitz as pymupdf  # type: ignore
        except ImportError:
            raise SystemExit("pymupdf is required for PDF input: pip install pymupdf")
    out = []
    with pymupdf.open(str(path)) as doc:
        for page in doc:
            for b in page.get_text("blocks"):
                if len(b) > 6 and b[6] != 0:
                    continue
                t = soft_hyphens(b[4]).rstrip()
                if t.strip():
                    out.append(t)
    return "\n\n".join(out) + "\n"


class SourceText(str):
    """The text read_any returns: a str that also carries `source` (the reader's format:
    "pdf", "tex", "docx", "md" or "text") and `missing` (LaTeX inputs not found).
    find_sections and detect_profile read `source` from it."""
    source: str | None = None
    missing: tuple = ()


def tagged(text: str, source: str | None, missing=()) -> SourceText:
    """`text` as a SourceText carrying `source` ("pdf", "tex", "docx", "md", "text" or
    None), so prose() knows whether a part of a document is a hard-wrapped draft. A
    caller that cuts a document into parts tags each part with the document's source."""
    t = SourceText(text)
    t.source, t.missing = source, tuple(missing)
    return t


_tagged = tagged


def marked_abstract(text: str, sections: list[dict]) -> str | None:
    """The abstract from hand marks: the text of the sections marked "abstract"."""
    lines = text.split("\n")
    got = "\n\n".join(section_text(lines, s) for s in sections if s.get("role") == "abstract")
    return re.sub(r"\s+", " ", got).strip() or None


def read_any(path, strip_macros=()) -> SourceText:
    """Plain text of a manuscript or paper; see the module docstring. A LaTeX input that
    cannot be found is printed to stderr as "WARNING: input not found: <name>" and listed
    in the result's `missing`."""
    p = Path(path)
    ext = p.suffix.lower()
    if ext == ".tex":
        import texclean
        missing: list = []
        flat = texclean.flatten(p, missing)
        for name in missing:
            print("WARNING: input not found: %s (its text is not counted)" % name, file=sys.stderr)
        return _tagged(texclean.clean(flat, strip_macros=strip_macros), "tex", missing)
    if ext == ".pdf":
        return _tagged(pdf_text(p), "pdf")
    if ext == ".docx":
        return _tagged(docx_text(p), "docx")
    return _tagged(p.read_text(encoding="utf-8", errors="replace"),
                   "md" if ext in (".md", ".markdown", ".rmd", ".qmd") else "text")


def input_warnings(text) -> list[str]:
    """One line for the LaTeX inputs read_any could not find, or [] (for any caller's stdout)."""
    missing = getattr(text, "missing", ())
    if not missing:
        return []
    return ["%d LaTeX input(s) not found (%s); their text is missing from every figure"
            % (len(missing), ", ".join(missing))]


# ------------------------------------------------------------------ CLI
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Sections, abstract and coverage of a manuscript or paper.")
    ap.add_argument("file")
    ap.add_argument("--profile", default="auto", choices=PROFILES)
    ap.add_argument("--marks", help="hand-marks JSON (labelled manual) instead of heading detection")
    ap.add_argument("--key", help="document key inside a multi-document marks file")
    ap.add_argument("--sentences", action="store_true", help="also print every sentence")
    ap.add_argument("--strip-macros", default="", help="LaTeX macros to drop with their arguments (comma-separated)")
    ap.add_argument("--json", help="write the result as JSON here")
    a = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    text = read_any(a.file, strip_macros=[m.strip().lstrip("\\") for m in a.strip_macros.split(",") if m.strip()])
    lines = text.split("\n")
    secs = load_marks(a.marks, a.key, len(lines)) if a.marks else find_sections(text, a.profile)
    prof = "manual marks" if a.marks else (secs[0]["profile"] if secs else detect_profile(text))
    cov = coverage(secs, len(lines))
    ab = marked_abstract(text, secs) if a.marks else abstract(text, a.profile)
    warns = input_warnings(text) + structure_warnings(text, secs)
    print("file: %s" % a.file)
    print("splitter: %s; profile: %s" % (SPLITTER_VERSION, prof))
    print("%6s %5s %-14s %7s  %s" % ("line", "level", "role", "words", "section"))
    for s in secs:
        w = count_words(section_text(lines, s))
        print("%6d %5d %-14s %7d  %s%s" % (s["start"] + 1, s["level"], s.get("role") or "-", w,
                                            "  " * (s["level"] - 1), ((s.get("number") or "") + " " + s["name"]).strip()))
    print("abstract: %s" % ("%d words" % count_words(ab) if ab else "not found"))
    print("coverage: %.2f of %d lines under a recognised heading" % (cov, len(lines)))
    for w in warns:
        print("WARNING: %s" % w)
    if warns:
        print("Per-section figures are not trustworthy until this is resolved: "
              + ("check the marks." if a.marks else "try another --profile or supply --marks."))
    dropped = new_dropped()
    prose(text, dropped)
    dl = dropped_line(dropped)
    if dl:
        print(dl)
    if a.sentences:
        for i, s in enumerate(split_sentences(text), 1):
            print("[%d] %s" % (i, s))
    if a.json:
        res = dict(file=str(a.file), splitter=SPLITTER_VERSION, profile=prof, n_lines=len(lines),
                   coverage=round(cov, 4), warnings=warns, sections=secs, abstract=ab,
                   abstract_words=count_words(ab) if ab else None, dropped=dropped)
        Path(a.json).parent.mkdir(parents=True, exist_ok=True)
        Path(a.json).write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
        print("-> %s" % a.json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
