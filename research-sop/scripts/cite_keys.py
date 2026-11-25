#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""List the citation keys a manuscript cites that its citation verification record lacks.

The rule it serves (SOP Phase 6; citation-verification.md §2b): the citation pass covers
every key the manuscript currently cites. This script subtracts the verification record's
keys from the manuscript's cited set and lists the remainder. It reports and changes nothing.

Cited keys, by the manuscript file's extension:
  .aux             \\citation{a,b} lines (BibTeX), and biblatex's \\abx@aux@cite{..}{key}
  .tex             \\cite-family commands: \\cite, \\citep, \\citet, \\citealp, \\citealt,
                   \\citeauthor, \\citeyear, \\parencite, \\textcite, \\autocite, \\footcite,
                   \\smartcite, \\supercite and their capitalised forms, starred or with one or
                   two [optional] arguments, comma-separated keys; % comments are ignored and
                   \\nocite is not a citation. \\input files are not followed: pass each file,
                   or the .aux
  .md .markdown .rmd .qmd
                   pandoc citations inside brackets: [@key], [see @a, p. 3; -@b]
Record keys: the verification record is a Markdown file or a TSV/CSV file with one row per
verified entry. In Markdown, every pipe-table row gives its key from the column headed key,
citekey, bibkey, citation key or ID (case-insensitive; the verifier's template in
citation-verification.md §6 returns "ID | status | evidence | proposed fix"), or from the
first cell when no column has such a name; backticks around a key are dropped, and a cell
may hold several keys separated by commas or semicolons. A list item that opens with a key
in backticks ("- `smith2020` VERIFIED") gives that key too. A TSV/CSV record has a header
row; the key column is chosen the same way.
--bib FILE (repeatable): also list cited keys that no @entry of the .bib defines.
Keys are compared exactly (BibTeX keys are case-sensitive in LaTeX); a key that differs from
a record key only in case is listed with a note.

Usage:
  python cite_keys.py --manuscript FILE [FILE ...] --record FILE [--bib FILE ...]
Output (UTF-8, stdout): the counts, then cited keys missing from the record, record keys no
longer cited, and with --bib the cited keys absent from the .bib.
Exit codes: 0 every cited key is in the record; 1 some cited key is missing from it;
2 bad arguments (a missing or unreadable file, an unsupported extension, no key column).
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sys
from pathlib import Path

MD_EXT = {".md", ".markdown", ".rmd", ".qmd"}
KEY_COLUMNS = ("key", "citekey", "cite key", "bibkey", "bib key", "citation key", "citationkey", "id")

AUX_CITATION = re.compile(r"\\citation\{([^}]*)\}")
AUX_BIBLATEX = re.compile(r"\\abx@aux@cite\{[^}]*\}\{([^}]*)\}")
TEX_CITE = re.compile(
    r"\\(?:[Cc]ite(?:p|t|alp|alt|author|year|yearpar|num)?|[Pp]arencite|[Tt]extcite|[Aa]utocite|"
    r"[Ff]ootcite|[Ss]martcite|[Ss]upercite)\*?"
    r"(?:\s*\[[^\]]*\]){0,2}\s*\{([^}]*)\}")
TEX_COMMENT = re.compile(r"(?<!\\)%.*")
MD_BRACKET = re.compile(r"\[([^\[\]]*@[^\[\]]*)\]")
MD_KEY = re.compile(r"(?<![\w@])-?@(?:\{([^}]+)\}|([A-Za-z0-9_][\w:.#$%&+?<>~/-]*[A-Za-z0-9_]|[A-Za-z0-9_]))")
BIB_ENTRY = re.compile(r"@\s*(\w+)\s*[{(]\s*([^,\s{}()]+)\s*,")
LIST_KEY = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+`([^`\s]+)`")
SEPARATOR = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")


class InputError(Exception):
    pass


def _split_keys(s: str) -> list[str]:
    return [k.strip().strip("`").strip() for k in re.split(r"[,;]", s) if k.strip().strip("`").strip()]


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError as e:
        raise InputError(f"cannot read {path}: {e}") from e


def cited_keys(path: Path) -> list[str]:
    """Keys cited by one manuscript file, in order of first appearance."""
    ext = path.suffix.lower()
    text = read(path)
    keys: list[str] = []
    if ext == ".aux":
        for m in AUX_CITATION.finditer(text):
            keys += _split_keys(m.group(1))
        for m in AUX_BIBLATEX.finditer(text):
            keys += _split_keys(m.group(1))
    elif ext == ".tex":
        body = "\n".join(TEX_COMMENT.sub("", ln) for ln in text.split("\n"))
        for m in TEX_CITE.finditer(body):
            keys += _split_keys(m.group(1))
    elif ext in MD_EXT:
        for b in MD_BRACKET.finditer(text):
            for m in MD_KEY.finditer(b.group(1)):
                keys.append((m.group(1) or m.group(2)).strip())
    else:
        raise InputError(f"{path}: unsupported manuscript type {ext or '(none)'}; use .aux, .tex or .md")
    return [k for k in dict.fromkeys(keys) if k != "*"]


def _key_column(header: list[str]) -> int:
    names = [h.strip().strip("`*_ ").lower() for h in header]
    for want in KEY_COLUMNS:
        if want in names:
            return names.index(want)
    return 0


def _cells(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return [c.strip() for c in re.split(r"(?<!\\)\|", s)]


def record_keys(path: Path) -> list[str]:
    """Keys the verification record covers, in order of first appearance."""
    ext = path.suffix.lower()
    text = read(path)
    keys: list[str] = []
    if ext in (".tsv", ".csv"):
        rows = [r for r in csv.reader(io.StringIO(text), delimiter="\t" if ext == ".tsv" else ",") if any(c.strip() for c in r)]
        if not rows:
            return []
        col = _key_column(rows[0])
        for r in rows[1:]:
            if col < len(r):
                keys += _split_keys(r[col])
        return list(dict.fromkeys(keys))
    if ext not in MD_EXT | {".txt"}:
        raise InputError(f"{path}: unsupported record type {ext or '(none)'}; use .md, .tsv or .csv")
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        ln = lines[i]
        if "|" in ln and i + 1 < len(lines) and SEPARATOR.match(lines[i + 1]) and "-" in lines[i + 1]:
            col = _key_column(_cells(ln))
            i += 2
            while i < len(lines) and "|" in lines[i] and lines[i].strip():
                cells = _cells(lines[i])
                if col < len(cells):
                    keys += _split_keys(cells[col])
                i += 1
            continue
        m = LIST_KEY.match(ln)
        if m:
            keys.append(m.group(1))
        i += 1
    return list(dict.fromkeys(keys))


def bib_keys(path: Path) -> set[str]:
    return {m.group(2) for m in BIB_ENTRY.finditer(read(path))
            if m.group(1).lower() not in ("comment", "string", "preamble")}


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--manuscript", nargs="+", type=Path, required=True, metavar="FILE")
    ap.add_argument("--record", type=Path, required=True, metavar="FILE")
    ap.add_argument("--bib", action="append", type=Path, default=[], metavar="FILE")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    try:
        for p in [*a.manuscript, a.record, *a.bib]:
            if not p.is_file():
                raise InputError(f"not a file: {p}")
        cited: list[str] = []
        for p in a.manuscript:
            cited += cited_keys(p)
        cited = list(dict.fromkeys(cited))
        rec = record_keys(a.record)
        bib = set().union(*(bib_keys(p) for p in a.bib)) if a.bib else None
    except InputError as e:
        print(f"cite_keys: {e}", file=sys.stderr)
        return 2
    if not rec:
        print(f"cite_keys: no keys found in the record {a.record}; every cited key counts as missing",
              file=sys.stderr)
    rec_set, cited_set = set(rec), set(cited)
    rec_lower = {k.lower(): k for k in rec}
    missing = [k for k in cited if k not in rec_set]
    stale = [k for k in rec if k not in cited_set]
    out = [f"cited: {len(cited)} keys in {len(a.manuscript)} manuscript file(s)",
           f"record: {len(rec)} keys ({a.record.name})",
           f"missing from the record: {len(missing)}"]
    for k in missing:
        near = rec_lower.get(k.lower())
        out.append(f"  {k}" + (f"  (the record has {near!r}: case differs)" if near else ""))
    out.append(f"in the record, no longer cited: {len(stale)}")
    out += [f"  {k}" for k in stale]
    if bib is not None:
        absent = [k for k in cited if k not in bib]
        out.append(f"cited, absent from the .bib: {len(absent)}")
        out += [f"  {k}" for k in absent]
    print("\n".join(out))
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
