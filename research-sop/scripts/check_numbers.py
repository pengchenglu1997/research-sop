#!/usr/bin/env python3
"""Every number in a draft, looked up in the project's results index.

The draft-freeze gate row (research-sop phase-gates, Phase 5) says every number in the
draft appears in outputs/results_index.md at the same value with an accepted status. This
script lists each number with its file and line and says where the index has it. It
changes nothing: a mismatch is the researcher's question (which value is right), and a
number changes only through a new index row (gauntlet-form.md section 2).

Categories, per number:
  matched          the value is in a row whose status is accepted (--ok-status)
  matched-rounded  the draft value is an accepted row's value rounded to the draft's decimals
  isolated         matched, but in a row that no other matched number on the line comes
                   from: a changed number that happens to equal another row's value looks
                   like this. Listed for a hand check; it does not fail the run
  status           the value is only in rows whose status is not accepted (named)
  superseded       the value is only in rows marked superseded
  missing          the value is in no row (a changed value shows here: the script cannot know
                   which row a number was meant to be)
  ignored          not checked: a year, a cross-reference (Table 2, Section 4, Appendix B),
                   a citation, a LaTeX argument, a token that contains letters (v61, Qwen3),
                   or a number on a line marked `numbers: ignore`

A proportion and its percentage count as the same value (.98 and 98 percent).

Index format: the first Markdown table with a Status column. The values are read from the
columns whose header names a claim, a quantity, a value or what is printed (--value-columns
overrides); a row is superseded when any cell says "superseded". Words that are numbers
("three in four", "a fifth") are not read; say so in the audit.

Limit: a changed number that equals another value in the same row, or another row's value
with nothing else on its line, is not caught. The script narrows the hand check; it does
not replace it.

Usage:
  python check_numbers.py <draft file or folder> [...] --index outputs/results_index.md
         [--ok-status FINDING[,DESCRIPTIVE,...]] [--value-columns "quantity,claim"]
         [--keep-years] [--json report.json] [--quiet]
  python check_numbers.py draft.md --results results.json data/     (no results index: every
         number in the JSON and CSV files counts as accepted; a derived figure, such as a share
         computed from two counts, shows as missing and is checked by hand)
Exit 0 when every checked number is matched, 1 when any is missing, status or superseded,
2 on bad input.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

DRAFT_EXTS = {".tex", ".md", ".txt"}
VALUE_HEADER = re.compile(r"claim|quantit|value|printed|number", re.I)
REF_WORDS = {
    "figure", "figures", "fig", "figs", "table", "tables", "tab", "section", "sections", "sec",
    "secs", "§", "§§", "appendix", "appendices", "app", "eq", "eqs", "equation", "equations",
    "chapter", "chapters", "footnote", "footnotes", "page", "pages", "p", "pp", "item", "items",
    "step", "steps", "phase", "phases", "rq", "rqs", "h", "hypothesis", "hypotheses", "study",
    "studies", "round", "rounds", "version", "line", "lines", "row", "rows", "column", "columns",
    "panel", "panels", "model", "algorithm", "listing", "exhibit", "r", "reviewer",
}
# commands whose braced arguments are names, keys or sizes, not prose
DROP_ARG_COMMANDS = (
    "cite", "citep", "citet", "citealp", "citeauthor", "citeyear", "nocite", "ref", "eqref",
    "cref", "Cref", "autoref", "pageref", "label", "input", "include", "includegraphics", "url",
    "bibliography", "bibliographystyle", "usepackage", "documentclass", "begin", "end",
    "setlength", "addtolength", "setcounter", "addtocounter", "vspace", "hspace", "fontsize",
    "linespread", "renewcommand", "newcommand", "def", "multicolumn", "multirow", "cline",
    "cmidrule", "resizebox", "scalebox", "rule", "raisebox", "hyperref", "href", "color",
    "textcolor", "definecolor", "captionsetup", "setstretch",
)
TOKEN = re.compile(r"[\w.,%\-−–—§]+", re.U)
IGNORE_MARK = "numbers: ignore"


def norm_text(s: str) -> str:
    return s.replace("\\%", "%").replace("−", "-").replace("\u2009", " ").replace("~", " ")


def strip_latex(line: str) -> str:
    """A LaTeX line with comments, reference-like command arguments and command names removed;
    the braces of text commands (\\emph{12.3}) keep their content."""
    line = re.sub(r"(?<!\\)%.*$", "", line)
    names = "|".join(DROP_ARG_COMMANDS)
    for _ in range(3):  # nested or repeated arguments
        line = re.sub(r"\\(?:" + names + r")\*?(?:\[[^\]]*\])*(?:\{[^{}]*\})+", " ", line)
    line = re.sub(r"\\[A-Za-z@]+\*?(?:\[[^\]]*\])?", " ", line)
    line = re.sub(r"\\\\(?:\[[^\]]*\])?", " ", line)
    return line.replace("{", " ").replace("}", " ").replace("&", " ")


def strip_markdown(line: str) -> str:
    line = re.sub(r"\[[^\]]*\]\([^)]*\)", lambda m: m.group(0).split("](")[0][1:], line)  # link text only
    line = re.sub(r"`[^`]*`", " ", line)
    line = re.sub(r"\[@[^\]]*\]|@[\w:-]+", " ", line)  # pandoc citations
    return line


class Num:
    __slots__ = ("text", "value", "decimals", "pct")

    def __init__(self, text: str, value: Decimal, decimals: int, pct: bool):
        self.text, self.value, self.decimals, self.pct = text, value, decimals, pct


def parse_number(part: str) -> Num | None:
    raw = part.rstrip(".,;:").lstrip(",;:")  # a leading dot is a decimal point (.685)
    if raw.startswith(".") and not re.match(r"\.\d", raw):
        raw = raw.lstrip(".")
    pct = raw.endswith("%")
    core = raw.rstrip("%")
    sign = ""
    if core.startswith("-"):
        sign, core = "-", core[1:]
    if not core:
        return None
    if "," in core and not re.fullmatch(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?", core):
        return None
    digits = core.replace(",", "")
    if not re.fullmatch(r"\d+(?:\.\d+)?|\.\d+", digits):
        return None
    try:
        value = Decimal(sign + digits)
    except InvalidOperation:
        return None
    decimals = len(digits.split(".")[1]) if "." in digits else 0
    return Num(raw, value, decimals, pct)


def numbers_in(text: str) -> list[tuple[Num, str]]:
    """(number, the word before it) for every number in a line of plain text."""
    out = []
    prev = ""
    for m in TOKEN.finditer(norm_text(text)):
        tok = m.group(0)
        word = tok.strip(".,;:()").lower()
        if re.search(r"[A-Za-z]", tok.replace("%", "")):
            prev = word
            continue
        if tok.startswith("§"):
            prev = "§"
            tok = tok.lstrip("§")
        for i, part in enumerate(p for p in re.split(r"[–—]|(?<=\d)-(?=\d|\.\d)", tok) if p):
            n = parse_number(part)
            if n:
                out.append((n, prev if i == 0 else "range"))
        prev = word
    return out


def is_year(n: Num) -> bool:
    return n.decimals == 0 and not n.pct and 1900 <= n.value <= 2099 and "," not in n.text


def read_index(path: Path, value_cols: list[str] | None):
    """Rows of the first Markdown table with a Status column: (row id, status, superseded,
    the numbers in its value columns)."""
    lines = path.read_text(encoding="utf-8").splitlines()
    for i in range(len(lines) - 1):
        head, sep = lines[i].strip(), lines[i + 1].strip()
        if not (head.startswith("|") and re.fullmatch(r"\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?", sep)):
            continue
        cols = [c.strip() for c in head.strip("|").split("|")]
        st = next((j for j, c in enumerate(cols) if "status" in c.lower()), None)
        if st is None:
            continue
        if value_cols:
            vals = [j for j, c in enumerate(cols) if any(v.lower() in c.lower() for v in value_cols)]
        else:
            vals = [j for j, c in enumerate(cols) if VALUE_HEADER.search(c)]
        if not vals:
            raise SystemExit(f"{path}: no value column among {cols}; name one with --value-columns")
        rows = []
        for ln in lines[i + 2:]:
            if not ln.strip().startswith("|"):
                break
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if len(cells) < len(cols):
                cells += [""] * (len(cols) - len(cells))
            superseded = any("supersed" in c.lower() for c in cells)
            nums = [n for j in vals for n, _ in numbers_in(cells[j])]
            rows.append((cells[0], cells[st], superseded, nums))
        return rows
    raise SystemExit(f"{path}: no Markdown table with a Status column")


def read_results(paths: list[Path]):
    """Rows from plain results files, for a folder with no results index: in a JSON file one row
    per top-level key (all the numbers under it), in a CSV file one row per data line. They all
    count as accepted (status FINDING): such files carry no status, so the check is only whether
    each number in the draft appears in them. A line whose numbers come from different rows is
    listed as isolated, as with an index."""
    rows = []
    for p in paths:
        if p.is_dir():
            files = sorted(q for q in p.rglob("*") if q.suffix.lower() in (".json", ".csv"))
        else:
            files = [p]
        for f in files:
            if f.suffix.lower() == ".json":
                try:
                    data = json.loads(f.read_text(encoding="utf-8"))
                except ValueError as e:
                    raise SystemExit(f"{f}: not JSON ({e})")
                tops = data.items() if isinstance(data, dict) else enumerate(data if isinstance(data, list) else [data])
                for top, sub in tops:
                    nums, stack = [], [sub]
                    while stack:
                        v = stack.pop()
                        if isinstance(v, dict):
                            stack += list(v.values())
                        elif isinstance(v, list):
                            stack += v
                        elif isinstance(v, (int, float)) and not isinstance(v, bool):
                            nums += [n for n, _ in numbers_in(repr(v))]
                        elif isinstance(v, str):
                            nums += [n for n, _ in numbers_in(v)]
                    if nums:
                        rows.append((f"{f.name}.{top}", "FINDING", False, nums))
            elif f.suffix.lower() == ".csv":
                for i, line in enumerate(f.read_text(encoding="utf-8").splitlines()[1:], 2):
                    nums = [n for cell in line.split(",") for n, _ in numbers_in(cell)]
                    if nums:
                        rows.append((f"{f.name}:{i}", "FINDING", False, nums))
            else:
                raise SystemExit(f"{f}: --results takes JSON or CSV files, or a folder of them")
    if not rows:
        raise SystemExit("--results: no numbers found")
    return rows


def classify(n: Num, rows, ok: set[str]):
    exact, rounded = [], []
    for rid, status, sup, nums in rows:
        for v in nums:
            # a proportion and its percentage are the same value (.98 and 98 percent)
            scaled = [(v.value, v.decimals)]
            if v.value <= 1 and v.decimals >= 2:
                scaled.append((v.value * 100, max(v.decimals - 2, 0)))
            if n.value <= 1 and n.decimals >= 2:
                scaled.append((v.value / 100, v.decimals + 2))
            if any(val == n.value for val, _ in scaled):
                exact.append((rid, status, sup))
                break
            if any(dec > n.decimals and val.quantize(Decimal(1).scaleb(-n.decimals)) == n.value for val, dec in scaled):
                rounded.append((rid, status, sup))
                break

    def accepted(hits):
        return [h for h in hits if not h[2] and any(h[1].upper().startswith(s) for s in ok)]

    for hits, label in ((exact, "matched"), (rounded, "matched-rounded")):
        if accepted(hits):
            return label, [h[0] for h in accepted(hits)]
    live = [h for h in exact + rounded if not h[2]]
    if live:
        return "status", [f"{h[0]} ({h[1] or 'no status'})" for h in live]
    if exact or rounded:
        return "superseded", [h[0] for h in exact + rounded]
    return "missing", []


def draft_files(paths: list[str]) -> list[Path]:
    out = []
    for p in map(Path, paths):
        if p.is_dir():
            out += sorted(f for f in p.rglob("*") if f.suffix.lower() in DRAFT_EXTS and f.is_file())
        elif p.is_file():
            out.append(p)
        else:
            raise SystemExit(f"{p}: no such file or folder")
    return out


def check(files: list[Path], rows, ok: set[str], keep_years: bool) -> list[dict]:
    found = []
    for f in files:
        try:
            text = f.read_text(encoding="utf-8")
        except UnicodeDecodeError as e:
            raise SystemExit(f"{f}: not UTF-8 ({e.reason} at byte {e.start})")
        tex = f.suffix.lower() == ".tex"
        for ln_no, line in enumerate(text.splitlines(), 1):
            if IGNORE_MARK in line:
                continue
            if f.suffix.lower() == ".md" and line.strip().startswith(("<!--", "|---")):
                continue
            plain = strip_latex(line) if tex else strip_markdown(line)
            here = []
            for n, prev in numbers_in(plain):
                if (not keep_years and is_year(n)) or prev.rstrip(".") in REF_WORDS:
                    cat, where = "ignored", []
                else:
                    cat, where = classify(n, rows, ok)
                here.append({"file": f.as_posix(), "line": ln_no, "number": n.text, "category": cat, "rows": where})
            isolate(here)
            found += here
    return found


def isolate(here: list[dict]) -> None:
    """A matched number on a line with other matched numbers, none of which shares a row with
    it, is reported as isolated: the value exists in the index, but in a row that nothing else
    on the line comes from, which is how a changed number that happens to equal another row's
    value looks."""
    m = [x for x in here if x["category"] in ("matched", "matched-rounded")]
    if len(m) < 2:
        return
    for x in m:
        others = set().union(*(set(y["rows"]) for y in m if y is not x))
        if not set(x["rows"]) & others:
            x["category"] = "isolated"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("drafts", nargs="+")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--index", type=Path)
    src.add_argument("--results", nargs="+", type=Path,
                     help="plain results files (JSON, CSV, or a folder of them) when there is no results index")
    ap.add_argument("--ok-status", default="FINDING", help="comma-separated statuses that count as accepted (prefix match)")
    ap.add_argument("--value-columns", help="comma-separated header words naming the value columns")
    ap.add_argument("--keep-years", action="store_true", help="check four-digit years too")
    ap.add_argument("--json", type=Path)
    ap.add_argument("--quiet", action="store_true", help="print only the numbers that need attention")
    a = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    if a.index is not None and not a.index.is_file():
        print(f"check_numbers: no index at {a.index}", file=sys.stderr)
        return 2
    if a.results and not all(p.exists() for p in a.results):
        print(f"check_numbers: no such results file among {[str(p) for p in a.results]}", file=sys.stderr)
        return 2
    try:
        if a.results:
            rows = read_results(a.results)
        else:
            rows = read_index(a.index, [c.strip() for c in a.value_columns.split(",")] if a.value_columns else None)
        found = check(draft_files(a.drafts), rows, {s.strip().upper() for s in a.ok_status.split(",") if s.strip()}, a.keep_years)
    except SystemExit as e:
        print(f"check_numbers: {e}", file=sys.stderr)
        return 2
    bad = [x for x in found if x["category"] in ("missing", "status", "superseded")]
    for x in found:
        if a.quiet and x not in bad and x["category"] != "isolated":
            continue
        rows_s = f"  [{', '.join(x['rows'])}]" if x["rows"] else ""
        print(f"{x['file']}:{x['line']}: {x['number']}  {x['category']}{rows_s}")
    counts = {c: sum(1 for x in found if x["category"] == c)
              for c in ("matched", "matched-rounded", "isolated", "status", "superseded", "missing", "ignored")}
    print("check_numbers: " + ", ".join(f"{v} {k}" for k, v in counts.items()) + f"; {len(rows)} index rows")
    if a.json:
        a.json.write_text(json.dumps({"counts": counts, "numbers": found}, ensure_ascii=False, indent=2), encoding="utf-8")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
