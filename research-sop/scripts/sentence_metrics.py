#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Sentence length and number density per section, optionally against venue ceilings.

Usage:
  python sentence_metrics.py [--in] <manuscript or paper> [--budget budget.json]
                             [--sections intro,results,discussion] [--profile auto]
                             [--marks marks.json [--key K]] [--mask REGEX]
                             [--strip-macros todo,hl] [--json out.json]

Input: .pdf, .tex (main file; \\input, \\include, \\subfile and \\import are followed, and an
input that cannot be found is reported), .docx, .md or .txt, read and split by
textsplit.py, the splitter the venue calibration study uses. The output warns when the
coverage is low, when sections without a role hold much of the body, or when no section
took the intro, results or discussion role (textsplit.structure_warnings). With --marks,
the abstract is the section marked "abstract".

Per section (abstract, each body role found, the pooled --sections, the whole body):
  sentences; mean words per sentence; share over 40 and share over 60, in words;
  numbers per sentence; share of sentences carrying five or more numbers; number load:
  number mentions in all, per 100 words, and counts of units ("in 8 of 9 models", "all
  nine") per 100 sentences.
Number load counts spelled numbers too, as a reader has to hold them, and leaves out
citation brackets, years and the pronoun "one"; the digit measures above do not change.
Sentences under textsplit.STAT_MIN_WORDS words (labels, run-in heads) are not counted.
Section and table pointers ("Section 3", "Table 2", "Fig. 4") are not numbers; intervals
and percentages are. --mask removes further strings before counting (for example model
names that contain digits). Text goes through textsplit.prose() first (table rows,
captions, boilerplate and label blocks out; number-dense prose that ends a sentence
stays); what it dropped is printed per section on stderr and filed in the JSON under
"dropped", so the exclusion is never silent.

With --budget, the values are compared with these keys, read from the top level of the
budget file or from its "ceilings" object (copy them from the venue profile's parameters):
  abstract_over40_max    most abstract sentences over 40 words (a count)
  body_over40_max        highest body share over 40 words
  ird_over40_max         highest pooled share over 40 words (--sections pool)
  ird_over60_max         the same pool, share over 60, in words
  number_density_max     numbers per Results sentence
  five_number_share_max  share of Results sentences with five or more numbers
How a value is read (parse_ceiling, shared with calib_measure.py): a number as it is; a
list [lo, hi] as hi; a text by the ONE number it opens with ("2.3 numbers per Results
sentence (range 0.9-2.3)" is 2.3: a parenthetical is prose and ignored), "20%" as .20, and
a bare range "lo-hi" as its upper end. A text carrying "descriptive", "check", "not
measured" or "free variable" is reported, not compared. Anything else is INVALID and the
exit code is 2: a text with no number ("at most one"), a text that does not open with its
number ("at most .18 over 40"), two or more numbers outside parentheses, a "<param>"
placeholder left from the template, a share key above 1 (write .16, not 16), a count key
(abstract_over40_max) above 10, a true/false. Write the number alone.
The "ceilings" object also carries "splitter": the textsplit.SPLITTER_VERSION its values
were measured with. When it is missing or differs from this run's splitter, every check
reads "not comparable (ceiling splitter X, measured with Y)" instead of ok or OVER, with a
warning and exit 0: numbers from different splitters are never graded against each other.
Without --budget, with "ceilings": null, or with no ceiling key in the file, the output
says "descriptive only". The script flags; the skill grades.
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import textsplit  # noqa: E402

NUM = re.compile(r"(?<![A-Za-z])[-−+]?\d[\d,]*(?:\.\d+)?%?|(?<![A-Za-z\d])\.\d+")
POINTER = re.compile(
    r"\b(?:Sections?|Sec\.|Secs\.|§+|Tables?|Tab\.|Figures?|Figs?\.|Appendix|App\.|Equations?|Eqs?\.|"
    r"Chapters?|Footnotes?)\s*\(?\d+(?:\.\d+)*[a-z]?\)?(?:\s*(?:and|,|–|-)\s*\d+(?:\.\d+)*[a-z]?)*",
    re.I)
BUDGET_KEYS = ("abstract_over40_max", "body_over40_max", "ird_over40_max", "ird_over60_max",
               "number_density_max", "five_number_share_max")


_NW = r"(?:two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)"
_NN = r"(?:\d+|%s)" % _NW
_CITE = re.compile(r"\[[\d,\s\u2013-]+\]|\b(?:19|20)\d\d[a-z]?\b")
_DIGIT = re.compile(r"(?<![A-Za-z\d.\-\u2013])\d[\d,]*(?:\.\d+)?%?")
_SPELLED = re.compile(r"\b(?:%s|half|twice|dozen)\b|\bone(?= (?:in|of|out)\b)|(?<=\bin )one\b|(?<=\bonly )one\b"
                      r"|(?<=\bbut )one\b" % _NW, re.I)
_UNIT = re.compile(r"\b%s\s+(?:of|out of)\s+(?:the\s+|our\s+|these\s+|all\s+)?%s\b"
                   r"|\b(?:all|every|each)\s+(?:of\s+the\s+)?%s\b"
                   r"|\bin\s+(?:only\s+)?%s\s+(?:models?|cases?|genres?)\b" % (_NN, _NN, _NN, _NN), re.I)


def number_load(sentence: str, mask: re.Pattern | None = None) -> tuple[int, int]:
    """(number mentions, unit counts) in a sentence; see the module help, Number load."""
    s = POINTER.sub(" ", _CITE.sub(" ", sentence))
    if mask is not None:
        s = mask.sub(" ", s)
    return len(_DIGIT.findall(s)) + len(_SPELLED.findall(s)), len(_UNIT.findall(s))


def count_numbers(sentence: str, mask: re.Pattern | None = None) -> int:
    s = POINTER.sub(" ", sentence)
    if mask is not None:
        s = mask.sub(" ", s)
    return len(NUM.findall(s))


def stats(sentences: list[str], mask: re.Pattern | None = None) -> dict | None:
    if not sentences:
        return None
    w = [textsplit.count_words(s) for s in sentences]
    nums = [count_numbers(s, mask) for s in sentences]
    load = [number_load(s, mask) for s in sentences]
    n = len(sentences)
    return dict(
        sentences=n, words=sum(w), mean_words=round(statistics.mean(w), 1),
        over40=sum(x > 40 for x in w), over60=sum(x > 60 for x in w),
        share_over40=round(sum(x > 40 for x in w) / n, 3), share_over60=round(sum(x > 60 for x in w) / n, 3),
        numbers_per_sentence=round(sum(nums) / n, 2),
        share_5plus_numbers=round(sum(x >= 5 for x in nums) / n, 3),
        number_mentions=sum(x[0] for x in load),
        mentions_per100w=round(100 * sum(x[0] for x in load) / max(sum(w), 1), 1),
        unit_counts_per100s=round(100 * sum(x[1] for x in load) / n, 1),
    )


def sentences_of(text: str, dropped: dict | None = None) -> list[str]:
    """Sentences of `text` after textsplit.prose(); `dropped` (textsplit.new_dropped())
    collects what the prose filter left out."""
    return textsplit.split_sentences(textsplit.prose(text, dropped), min_words=textsplit.STAT_MIN_WORDS)


# ------------------------------------------------------------------ ceilings (shared with calib_measure)
SHARE_KEYS = {"body_over40_max", "ird_over40_max", "ird_over60_max", "five_number_share_max"}
COUNT_KEYS = {"abstract_over40_max"}
COUNT_MAX = 10
DESCRIPTIVE = re.compile(r"descriptive|check|not (?:yet )?measured|free variable|never a finding|not graded", re.I)
_NUMBER = r"(\d{1,3}(?:,\d{3})+|\d*\.?\d+)\s*(%?)"
_RANGE = re.compile(r"^\s*" + _NUMBER + r"\s*(?:-|–|—|to\b)\s*" + _NUMBER + r"\s*$", re.I)
_LEAD = re.compile(r"^\s*" + _NUMBER)
_ANY_NUMBER = re.compile(r"\d{1,3}(?:,\d{3})+|\d*\.?\d+")
_PAREN = re.compile(r"\([^()]*\)")
_PLACEHOLDER = re.compile(r"<[^<>]*>")


def _as_number(num: str, pct: str) -> float:
    return float(num.replace(",", "")) / (100.0 if pct else 1.0)


def parse_ceiling(value, key: str | None = None) -> tuple[float | None, bool]:
    """(ceiling or None, descriptive flag) from a budget value; ValueError when the value
    is INVALID (the message says what to write instead). See the module docstring."""
    k = key or "ceiling"
    if value is None:
        return None, True
    if isinstance(value, bool):
        raise ValueError("%s: %r is a true/false value, not a ceiling; write the number alone" % (k, value))
    if isinstance(value, (int, float)):
        ceil = float(value)
    elif isinstance(value, (list, tuple)):
        if value and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in value):
            ceil = float(value[-1])
        else:
            raise ValueError("%s: a list must be [lo, hi] numbers, got %r" % (k, value))
    elif isinstance(value, dict):
        if "max" in value or "value" in value:
            return parse_ceiling(value.get("max", value.get("value")), key)
        raise ValueError("%s: an object needs a \"max\" number, got %r" % (k, value))
    else:
        s = str(value).strip()
        if _PLACEHOLDER.search(s):
            raise ValueError("%s: %r is a template placeholder; write the number alone" % (k, value))
        if DESCRIPTIVE.search(s):
            return None, True
        core = _PAREN.sub(" ", s).strip()   # "(range 0.9-2.3)", "(same pool)" are prose
        rng = _RANGE.match(core)
        if rng:
            ceil = _as_number(rng.group(3), rng.group(4) or rng.group(2))
        else:
            nums = _ANY_NUMBER.findall(core)
            if not nums:
                raise ValueError("%s: %r carries no number and no descriptive keyword; write the number alone, "
                                 "or 'descriptive' to report without comparing" % (k, value))
            if len(nums) > 1:
                raise ValueError("%s: %r carries %d numbers; write the ceiling alone (a leading number, then at "
                                 "most a parenthetical) or a bare range lo-hi" % (k, value, len(nums)))
            lead = _LEAD.match(core)
            if not lead:
                raise ValueError("%s: %r does not open with its number; write the number first (\".18 (pooled)\", "
                                 "not \"at most .18\")" % (k, value))
            ceil = _as_number(lead.group(1), lead.group(2))
    if key in SHARE_KEYS and ceil > 1:
        raise ValueError("%s is a share between 0 and 1; %r reads as %g (write .16, not 16)" % (key, value, ceil))
    if key in COUNT_KEYS and ceil > COUNT_MAX:
        raise ValueError("%s is a count of sentences; %r reads as %g, above %d (a word count was written where "
                         "the count belongs: write the count alone)" % (key, value, ceil, COUNT_MAX))
    return ceil, False


_ceiling = parse_ceiling   # the name earlier versions used


def read_budget(path, keys=BUDGET_KEYS) -> tuple[dict | None, str | None]:
    """({key: value} for the `keys` found at the top level of a budget file or in its
    "ceilings" object, or None when there are none; the ceilings' "splitter" field or
    None). "ceilings": null, a missing "ceilings" key with no key at the top level, and an
    empty object all give None: the no-profile, descriptive-only state. A "ceilings" that
    is neither an object nor null raises ValueError."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("budget file %s: expected a JSON object" % path)
    ceil = data.get("ceilings")
    if ceil is not None and not isinstance(ceil, dict):
        raise ValueError("budget file %s: \"ceilings\" must be an object or null" % path)
    out: dict = {}
    for src in (data, ceil or {}):
        for k in keys:
            if k in src:
                out[k] = src[k]
    splitter = (ceil or {}).get("splitter") or data.get("splitter")
    return (out or None), (str(splitter) if splitter else None)


def load_budget(path: str) -> dict:
    """The BUDGET_KEYS of a budget file ({} when it has none); see read_budget."""
    return read_budget(path)[0] or {}


def not_comparable(ceiling_splitter: str | None) -> str | None:
    """The status text for a ceilings block measured with another splitter, or None when
    the block names this run's splitter."""
    if ceiling_splitter == textsplit.SPLITTER_VERSION:
        return None
    return "not comparable (ceiling splitter %s, measured with %s)" % (ceiling_splitter or "missing",
                                                                        textsplit.SPLITTER_VERSION)


def measure(text: str, sections: list[dict], pool: list[str], mask=None, profile: str = "auto",
            dropped: dict | None = None) -> dict:
    """{section: stats} for the abstract, each body role, the pool and the body. When
    `dropped` is a dict it gets {section: prose() drop record} for the roles and body."""
    by_role = textsplit.sections_by_role(text, sections)
    if any(s.get("kind") == "manual" for s in sections):
        ab = textsplit.marked_abstract(text, sections)  # hand marks decide the abstract too
    else:
        ab = textsplit.abstract(text, profile)
    res = {"abstract": stats(textsplit.split_sentences(ab, min_words=textsplit.STAT_MIN_WORDS), mask) if ab else None}
    roles = [r for r in dict.fromkeys((s.get("role") or "other") for s in sections)
             if r not in textsplit.BODY_EXCLUDED]
    dd = dropped if dropped is not None else {}
    for r in roles:
        d = textsplit.new_dropped()
        res[r] = stats(sentences_of(by_role.get(r, ""), d), mask)
        dd[r] = d
    pooled = []
    for r in pool:
        pooled += sentences_of(by_role.get(r, ""))
    res["pooled"] = stats(pooled, mask)
    d = textsplit.new_dropped()
    res["body"] = stats(sentences_of(by_role.get("body", ""), d), mask)
    dd["body"] = d
    return res


def checks(res: dict, budget: dict, ceiling_splitter: str | None = None, versioned: bool = True) -> list[dict]:
    """One row per budget key: {key, value, ceiling, actual, status}. Status is ok, OVER,
    descriptive, not found, INVALID: <why>, or (with `versioned`) not comparable (...)
    when the ceilings block was measured with another splitter."""
    def get(sec, key):
        return (res.get(sec) or {}).get(key)
    actual = {
        "abstract_over40_max": get("abstract", "over40"),
        "body_over40_max": get("body", "share_over40"),
        "ird_over40_max": get("pooled", "share_over40"),
        "ird_over60_max": get("pooled", "share_over60"),
        "number_density_max": get("results", "numbers_per_sentence"),
        "five_number_share_max": get("results", "share_5plus_numbers"),
    }
    nc = not_comparable(ceiling_splitter) if versioned else None
    out = []
    for k in BUDGET_KEYS:
        if k not in budget:
            continue
        try:
            ceil, descriptive = parse_ceiling(budget[k], k)
        except ValueError as e:
            out.append(dict(key=k, value=budget[k], ceiling=None, actual=actual[k], status="INVALID: %s" % e))
            continue
        a = actual[k]
        if a is None:
            status = "not found"
        elif descriptive:
            status = "descriptive"
        elif nc:
            status = nc
        else:
            status = "OVER" if a > ceil + 1e-9 else "ok"
        out.append(dict(key=k, value=budget[k], ceiling=ceil, actual=a, status=status))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Sentence length and number density per section.")
    ap.add_argument("manuscript", nargs="?", help="the file (or use --in)")
    ap.add_argument("--in", dest="infile")
    ap.add_argument("--budget", help="budget JSON: the venue ceilings under \"ceilings\" with their \"splitter\" "
                                     "(see the module help); \"ceilings\": null means descriptive only")
    ap.add_argument("--sections", default="intro,results,discussion",
                    help="roles pooled for the ird_* ceilings (default intro,results,discussion)")
    ap.add_argument("--profile", default="auto", choices=textsplit.PROFILES)
    ap.add_argument("--marks", help="hand-marks JSON (labelled manual) instead of heading detection")
    ap.add_argument("--key", help="document key in a multi-document marks file")
    ap.add_argument("--mask", help="regex removed before counting numbers")
    ap.add_argument("--strip-macros", default="", help="LaTeX macros to drop with their arguments (comma-separated)")
    ap.add_argument("--json", help="write the result as JSON here")
    a = ap.parse_args(argv)
    a.infile = a.infile or a.manuscript
    if not a.infile:
        ap.error("give the file as --in <file> or as the first argument")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    strip = [m.strip().lstrip("\\") for m in a.strip_macros.split(",") if m.strip()]
    text = textsplit.read_any(a.infile, strip_macros=strip)
    lines = text.split("\n")
    secs = textsplit.load_marks(a.marks, a.key, len(lines)) if a.marks else textsplit.find_sections(text, a.profile)
    profile = "manual marks" if a.marks else (secs[0]["profile"] if secs else textsplit.detect_profile(text))
    cov = textsplit.coverage(secs, len(lines))
    pool = [p.strip() for p in a.sections.split(",") if p.strip()]
    mask = re.compile(a.mask) if a.mask else None
    dropped: dict = {}
    res = measure(text, secs, pool, mask, a.profile, dropped)
    budget, ceiling_splitter = (None, None)
    if a.budget:
        try:
            budget, ceiling_splitter = read_budget(a.budget)
        except (OSError, ValueError) as exc:
            print("ERROR: --budget %s: %s" % (a.budget, exc), file=sys.stderr)
            return 2
    chk = checks(res, budget, ceiling_splitter) if budget else []
    warns = textsplit.input_warnings(text) + textsplit.structure_warnings(text, secs)
    nc = not_comparable(ceiling_splitter) if budget else None

    print("file: %s" % a.infile)
    print("splitter: %s; profile: %s; coverage %.2f" % (textsplit.SPLITTER_VERSION, profile, cov))
    for w in warns:
        print("WARNING: %s" % w)
    if warns:
        print("Section figures are not trustworthy until this is resolved (%s)."
              % ("check the hand marks" if a.marks else "supply --marks or another --profile"))
    print("%-16s %6s %6s %6s %6s %8s %8s" % ("section", "sents", "mean", "gt40", "gt60", "nums/s", "5+nums"))
    for name, st in res.items():
        label = "pooled(" + "+".join(pool) + ")" if name == "pooled" else name
        if not st:
            print("%-16s %6s" % (label[:16], "-"))
            continue
        print("%-16s %6d %6.1f %6.3f %6.3f %8.2f %8.3f" % (
            label[:16], st["sentences"], st["mean_words"], st["share_over40"], st["share_over60"],
            st["numbers_per_sentence"], st["share_5plus_numbers"]))
    print("\nnumber load: mentions, mentions per 100 words, unit counts per 100 sentences")
    for name, st in res.items():
        if st:
            print("%-16s %6d %6.1f %6.1f" % (name[:16], st["number_mentions"], st["mentions_per100w"], st["unit_counts_per100s"]))
    if res.get("abstract"):
        print("abstract: %d sentence(s) over 40 words" % res["abstract"]["over40"])
    for name, d in dropped.items():
        dl = textsplit.dropped_line(d, name)
        if dl:
            print("NOTE: %s" % dl, file=sys.stderr)
    if budget is None:
        print("\nNo ceilings (no budget file, or its ceilings are null): descriptive only.")
    else:
        print("\nAgainst %s:" % a.budget)
        if nc:
            print("WARNING: the budget's ceilings were measured with %s and this run with %s; nothing is graded "
                  "(re-measure the venue profile with this splitter, or measure the draft with that one)"
                  % (ceiling_splitter or "an unrecorded splitter (no \"splitter\" field)", textsplit.SPLITTER_VERSION))
        for c in chk:
            print("  %-22s ceiling %-8s actual %-8s %s" % (c["key"], c["ceiling"], c["actual"], c["status"]))
        missing = [k for k in BUDGET_KEYS if k not in budget]
        if missing:
            print("  not in the budget file: %s" % ", ".join(missing))
    if a.json:
        out = dict(file=str(a.infile), splitter=textsplit.SPLITTER_VERSION, profile=profile,
                   coverage=round(cov, 4), warnings=warns, pool=pool, sections=res, dropped=dropped,
                   mode="budget" if budget is not None else "descriptive only",
                   ceiling_splitter=ceiling_splitter if budget else None,
                   comparable=(nc is None) if budget else None, checks=chk)
        Path(a.json).parent.mkdir(parents=True, exist_ok=True)
        Path(a.json).write_text(json.dumps(out, indent=1), encoding="utf-8")
        print("-> %s" % a.json)
    return 2 if any(c["status"].startswith("INVALID") for c in chk) else 0


if __name__ == "__main__":
    sys.exit(main())
