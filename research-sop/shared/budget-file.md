# The section budget file

Job: The project's section budget file: its form, what each field holds, and the checks the scripts apply to it.

Write `outputs/section_budget_<venue>.json`. The budget belongs to the project; the
venue profile holds only the parameters it is built from.

```json
{
  "venue": "…", "source_kit": "<URL, date>", "total_words": 7000, "counts_references": false,
  "calibration": ["<stem1>", "<stem2>", "…"],
  "ceilings": {"from": "venues/<venue>.md, YYYY-MM-DD", "splitter": "<textsplit.SPLITTER_VERSION>",
               "abstract_over40_max": <n>, "body_over40_max": <share>,
               "ird_over40_max": <share>, "ird_over60_max": <share>,
               "number_density_max": <n>, "five_number_share_max": <share>},
  "discussion_screen": {"status_max": <n>, "neg_per100_max": <n>, "hedge_per100_min": <n>},
  "sections": {
    "abstract":     {"budget": 220,  "share": 0.03, "spread": "tight",  "note": "kit: ≤250"},
    "intro":        {"budget": 800,  "share": 0.11, "spread": "tight"},
    "related":      {"budget": 700,  "share": 0.10, "spread": "free"},
    "data_method":  {"budget": 1800, "share": 0.26, "spread": "tight"},
    "results":      {"budget": 1900, "share": 0.27, "spread": "free",   "note": "RQ-heavy; +300 taken from related"},
    "discussion":   {"budget": 1000, "share": 0.14, "spread": "tight"},
    "limitations":  {"budget": 300,  "share": 0.04},
    "conclusion":   {"budget": 200,  "share": 0.03}
  },
  "exhibits": {"figures": 4, "tables": 3, "page_equivalent_words": 1200}
}
```

Rules: `ceilings` copies the venue profile's parameters of the same names from the column
measured with the running splitter (each calibrated profile's Sentence ceilings section
prints a filled block to copy; the placeholders above are never left in a budget file),
and is `null` when there is no profile.
`splitter` is that column's `textsplit.SPLITTER_VERSION` string, copied exactly: without
it, or with another version's string, `sentence_metrics.py` and `calib_measure.py` report
every check as "not comparable" and grade nothing. Every ceiling is written as the number
alone, or a bare range `lo-hi` (read by its upper end), or the number followed by one
parenthetical; a value that is reported but never graded carries the word "descriptive".
A `<param>` placeholder left from the template, prose such as "at most one" or "about
70", two numbers outside parentheses, a share above 1 or a sentence count above 10 is
INVALID: both scripts print INVALID for the key and exit 2, never a silent downgrade.
`"ceilings": null`, or no ceiling key at all, runs descriptively in both (exit 0).
`discussion_screen` sits at the top level of the budget file, a sibling of `ceilings` and
never inside it: `disc_screen.py --budget` reads the top-level key and nothing else
(the Discussion screen of a draft audit), so an object nested under `ceilings` is not
read, the run prints "No screen thresholds (budget discussion_screen): descriptive only"
and the screen never fires (`sentence_metrics.py` and `calib_measure.py` ignore the key
wherever it sits). It is built from the profile's §param `discussion_screen` sentence: the
most status terms allowed, and the negation-marker rate above which, together with a
calibrated-verb rate below `hedge_per100_min`, a part is sent to the sentence pass.
Shares sum to 1 over the body; `exhibits` holds the page-equivalent words of the figures
and tables, which are subtracted from the total before prose is allocated. How the shares
and the exhibit words are chosen is the allocation step of a section budget (invoke
`is-academic-writer`, its Section budget row).
