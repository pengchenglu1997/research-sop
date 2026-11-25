#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Flatten a LaTeX manuscript and turn it into plain prose for measurement.

API (import it next to textsplit.py):
  flatten(main_tex, missing=None) -> str
      The main file with every \\input{..}, \\include{..} and \\subfile{..} inlined,
      recursively, and \\import{dir}{file} and \\subimport{dir}{file} likewise. Paths
      resolve against the main file's folder and the including file's folder, as LaTeX
      does; ".tex" is added when missing and quoted names ("sec parts/intro") are read
      without their quotes. A subfile's own preamble is dropped. Commented-out inputs are
      ignored. A file that cannot be found (including a name built from a macro, such as
      \\input{\\secdir/intro}) is left as a "% [texclean: missing input <name>]" line and,
      when a list is passed as `missing`, appended to it. textsplit.read_any passes the list
      and prints "WARNING: input not found: <name>" for each, so every measuring script
      shows it.
  clean(tex, strip_macros=()) -> str
      Comments, \\iffalse ... \\fi blocks, the preamble, floats and maths displays, the
      bibliography, footnotes, to-do notes (\\todo, \\missingfigure) and front-matter
      macros are removed; citations become "[cite]" and cross-references "N".
      Section commands become Markdown headings ("# ", "## ", "### "), so textsplit.py
      finds them; the abstract (environment or \\abstract{..} macro) becomes a "# Abstract"
      section, and everything after \\appendix sits under "# Appendix". A line that starts
      with an escaped \\# is joined to the line before it, so it cannot read as a heading,
      and escaped dollars are kept out of the inline-maths pass.
      `strip_macros` names further macros to drop together with their arguments (for
      example a highlighting or comment macro of the manuscript's own).
  captions(tex) -> list[str]
      The cleaned text of every \\caption{..}, in order.

CLI:
  python texclean.py <main.tex> [--out clean.txt] [--strip-macros todo,hl] [--captions]
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

# Environments whose content is not running prose.
DROP_ENVS = (
    "figure", "figure*", "table", "table*", "tabular", "tabular*", "tabularx", "longtable",
    "center", "equation", "equation*", "align", "align*", "gather", "gather*", "multline",
    "multline*", "eqnarray", "eqnarray*", "displaymath", "algorithm", "algorithmic",
    "lstlisting", "verbatim", "minted", "tikzpicture", "thebibliography", "comment",
    "teaserfigure", "CCSXML", "wrapfigure", "sidewaystable", "sidewaysfigure",
)
# Macros removed together with their [optional] and {mandatory} arguments.
DROP_WITH_ARGS = (
    "footnote", "footnotetext", "label", "includegraphics", "bibliography",
    "bibliographystyle", "usepackage", "documentclass", "thanks", "title", "author",
    "affiliation", "institution", "email", "orcid", "address", "city", "country",
    "ccsdesc", "keywords", "setcopyright", "copyrightyear", "acmYear", "acmDOI",
    "acmISBN", "acmConference", "acmBooktitle", "acmPrice", "acmSubmissionID",
    "received", "date", "vspace", "hspace", "newcommand", "renewcommand",
    "providecommand", "def", "setlength", "setcounter", "addtolength", "pdfinfo",
    "hypersetup", "caption", "subcaption", "shorttitle", "shortauthors", "todo", "missingfigure",
)
CITE = re.compile(r"\\(?:cite|citet|citep|citealp|citealt|citeauthor|citeyear|parencite|textcite|autocite|nocite)(?![A-Za-z])\*?")
REF = re.compile(r"\\(?:ref|autoref|cref|Cref|eqref|pageref|nameref|vref)(?![A-Za-z])\*?")
HEAD_LEVEL = {"section": "#", "subsection": "##", "subsubsection": "###"}


def _strip_comments(tex: str) -> str:
    return re.sub(r"(?<!\\)%.*", "", tex)


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


INPUT = re.compile(
    r"\\(input|include|subfile)\s*(?:\{([^}]+)\}|\s+([^\s{}\\]+))"
    r"|\\(import|subimport|inputfrom|subinputfrom|includefrom|subincludefrom)\*?\s*\{([^}]*)\}\s*\{([^}]+)\}")
BEGIN_DOC, END_DOC = "\\begin{document}", "\\end{document}"


def _body_of_subfile(text: str) -> str:
    """The document body of a file that has its own preamble (a \\subfile)."""
    b = text.find(BEGIN_DOC)
    if b < 0:
        return text
    e = text.find(END_DOC, b)
    return text[b + len(BEGIN_DOC):e if e >= 0 else len(text)]


def flatten(main_tex, missing: list | None = None, _root: Path | None = None,
            _seen: set | None = None, _depth: int = 0) -> str:
    """Inline \\input, \\include, \\subfile, \\import and \\subimport files."""
    main = Path(main_tex)
    root = _root or main.resolve().parent
    seen = set(_seen or ()) | {main.resolve()}  # the chain of including files, to stop cycles
    text = _strip_comments(_read(main))
    if _depth:
        text = _body_of_subfile(text)

    def resolve(name: str, bases) -> Path | None:
        name = name.strip().strip('"').strip()
        for base in bases:
            for cand in (base / name, base / (name + ".tex")):
                if cand.is_file():
                    return cand
        return None

    def repl(m: re.Match) -> str:
        if m.group(1):
            name = (m.group(2) or m.group(3)).strip()
            path = resolve(name, (root, main.parent))
        else:
            folder, name = m.group(5).strip().strip('"'), m.group(6).strip()
            sub = m.group(4).startswith("sub")
            bases = (main.parent / folder, root / folder) if sub else (root / folder, main.parent / folder)
            path = resolve(name, bases)
            name = (folder.rstrip("/") + "/" + name.strip('"')) if folder else name
        if path is None or _depth > 20 or path.resolve() in seen:
            if missing is not None and path is None:
                missing.append(name)
            return "\n%% [texclean: missing input %s]\n" % name if path is None else ""
        return "\n" + flatten(path, missing, root, seen, _depth + 1) + "\n"

    return INPUT.sub(repl, text)


def _group_end(s: str, i: int, open_ch: str = "{", close_ch: str = "}") -> int:
    """Index just past the group that opens at s[i] (s[i] == open_ch); -1 if unbalanced."""
    depth = 0
    j = i
    while j < len(s):
        c = s[j]
        if c == "\\":
            j += 2
            continue
        if c == open_ch:
            depth += 1
        elif c == close_ch:
            depth -= 1
            if depth == 0:
                return j + 1
        j += 1
    return -1


def _macro_args(s: str, i: int) -> tuple[list[str], int]:
    """Parse [opt] and {arg} groups starting at s[i]; return (mandatory args, end index)."""
    args = []
    j = i
    while j < len(s):
        k = j
        while k < len(s) and s[k] in " \t":
            k += 1
        if k < len(s) and s[k] == "[" and not args:
            e = _group_end(s, k, "[", "]")
            if e < 0:
                break
            j = e
            continue
        if k < len(s) and s[k] == "{":
            e = _group_end(s, k)
            if e < 0:
                break
            args.append(s[k + 1:e - 1])
            j = e
            continue
        break
    return args, j


def _replace_macro(s: str, names, fn) -> str:
    """Replace \\name[..]{..}.. with fn(name, args) for each listed macro name."""
    if not names:
        return s
    pat = re.compile(r"\\(" + "|".join(re.escape(n) for n in sorted(set(names), key=len, reverse=True)) + r")(?![A-Za-z])\*?")
    out, pos = [], 0
    for m in pat.finditer(s):
        if m.start() < pos:
            continue
        args, end = _macro_args(s, m.end())
        out.append(s[pos:m.start()])
        out.append(fn(m.group(1), args))
        pos = end
    out.append(s[pos:])
    return "".join(out)


def _drop_envs(s: str, envs) -> str:
    for env in envs:
        e = re.escape(env)
        s = re.sub(r"\\begin\{" + e + r"\}.*?\\end\{" + e + r"\}", " ", s, flags=re.S)
    return s


def captions(tex: str) -> list[str]:
    """Cleaned text of every \\caption{..} in the source, in order."""
    tex = _strip_comments(tex)
    out = []
    for m in re.finditer(r"\\caption\*?(?:\[[^\]]*\])?\s*\{", tex):
        start = m.end() - 1
        end = _group_end(tex, start)
        if end < 0:
            continue
        body = clean(tex[start + 1:end - 1], _fragment=True)
        out.append(re.sub(r"\s+", " ", body).strip())
    return out


def clean(tex: str, strip_macros=(), _fragment: bool = False) -> str:
    """Plain prose from LaTeX source, with Markdown headings for sections."""
    tex = _strip_comments(tex)
    tex = re.sub(r"\\iffalse(?![A-Za-z]).*?\\fi(?![A-Za-z])", " ", tex, flags=re.S)
    if not _fragment:
        b = tex.find(BEGIN_DOC)
        if b >= 0:
            tex = tex[b + len(BEGIN_DOC):]
        e = tex.find(END_DOC)
        if e >= 0:
            tex = tex[:e]
    tex = _drop_envs(tex, DROP_ENVS)
    # abstract: environment or macro -> its own section
    tex = re.sub(r"\\begin\{abstract\}", "\n\n# Abstract\n\n", tex)
    tex = re.sub(r"\\end\{abstract\}", "\n\n", tex)
    tex = _replace_macro(tex, ["abstract"], lambda n, a: "\n\n# Abstract\n\n" + (a[0] if a else "") + "\n\n")
    # everything after \appendix nests one level down, under "# Appendix"
    parts = re.split(r"\\appendix\b", tex, maxsplit=1)

    def heads(s: str, shift: int) -> str:
        def fn(name, args):
            title = re.sub(r"\s+", " ", args[-1] if args else "").strip()
            marks = HEAD_LEVEL[name] + "#" * shift
            return "\n\n%s %s\n\n" % (marks, title)
        s = _replace_macro(s, list(HEAD_LEVEL), fn)
        s = _replace_macro(s, ["paragraph", "subparagraph"],
                           lambda n, a: "\n\n" + (a[-1].strip() if a else "") +
                           ("" if (a and re.search(r"[.!?:]\s*$", a[-1])) else ".") + " ")
        return s

    tex = heads(parts[0], 0) + ("\n\n# Appendix\n\n" + heads(parts[1], 1) if len(parts) > 1 else "")
    tex = _replace_macro(tex, list(DROP_WITH_ARGS) + list(strip_macros), lambda n, a: " ")
    tex = CITE.sub("\\\\citeplaceholder", tex)
    tex = _replace_macro(tex, ["citeplaceholder"], lambda n, a: "[cite]")
    tex = REF.sub("\\\\refplaceholder", tex)
    tex = _replace_macro(tex, ["refplaceholder"], lambda n, a: "N")
    tex = _replace_macro(tex, ["href"], lambda n, a: a[-1] if a else "")
    tex = _replace_macro(tex, ["url"], lambda n, a: "[url]")
    tex = re.sub(r"\\item\b(\[[^\]]*\])?", "\n\n", tex)
    tex = re.sub(r"\\(?:maketitle|noindent|par|smallskip|medskip|bigskip|newpage|clearpage|centering|fi|else)\b", " ", tex)
    tex = tex.replace("{,}", ",")
    tex = re.sub(r"\\\\(\[[^\]]*\])?", " ", tex)
    # a wrapped line that starts with \# ("\# of posts") belongs to the line before it
    tex = re.sub(r"([^\n])[ \t]*\n[ \t]*(?=\\#)", r"\1 ", tex)
    tex = tex.replace("~", " ").replace("\\%", "%").replace("\\&", "&").replace("\\_", "_")
    # escaped dollars wait in a placeholder until the inline-maths pass is done
    tex = tex.replace("\\$", "\x00").replace("\\#", "#").replace("---", "\u2014").replace("--", "\u2013")
    tex = tex.replace("``", '"').replace("''", '"')

    def math(m: re.Match) -> str:
        body = m.group(1) or m.group(2) or ""
        body = body.replace("\\times", "\u00d7").replace("\\pm", "\u00b1").replace("\\leq", "\u2264")
        body = body.replace("\\geq", "\u2265").replace("\\approx", "\u2248").replace("\\%", "%")
        return re.sub(r"\\[a-zA-Z]+", "", body)

    tex = re.sub(r"\$([^$]*)\$|\\\((.*?)\\\)", math, tex, flags=re.S)
    tex = tex.replace("\x00", "$")
    tex = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?", "", tex)
    tex = tex.replace("{", "").replace("}", "")
    # keep Markdown heading lines on their own lines; tidy whitespace
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in tex.split("\n")]
    out = "\n".join(lines)
    out = re.sub(r"\n{3,}", "\n\n", out)
    return out.strip() + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Flatten and clean a LaTeX manuscript.")
    ap.add_argument("main_tex")
    ap.add_argument("--out", help="write the clean text here (default: print)")
    ap.add_argument("--strip-macros", default="", help="comma-separated macros to drop with their arguments")
    ap.add_argument("--captions", action="store_true", help="append the figure and table captions")
    a = ap.parse_args(argv)
    missing: list = []
    flat = flatten(a.main_tex, missing)
    extra = [m.strip().lstrip("\\") for m in a.strip_macros.split(",") if m.strip()]
    text = clean(flat, strip_macros=extra)
    if a.captions:
        caps = captions(flat)
        text += "\n# Captions\n\n" + "\n\n".join(caps) + "\n"
    for m in missing:
        print("WARNING: input not found: %s" % m, file=sys.stderr)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text, encoding="utf-8")
        print("%d words -> %s" % (len(text.split()), a.out))
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
