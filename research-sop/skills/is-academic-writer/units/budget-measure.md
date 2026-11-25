# Section budget: inputs and measurement

Job: Where a venue's section budget comes from, and how calibration papers are measured for word shares and sentence ceilings.

Venues differ not only in total length but in how that length is distributed: a JASIST
article spends a third of its words on theory and related work; a conference paper spends it
on data, method, and results; a Post45 data essay has no results section at all; a JOHD
data paper prescribes its sections and their lengths outright. A draft sized for the
wrong venue reads as misjudged before a reviewer reaches the argument. The budget is
built before any prose (into the claim placement map), re-derived whenever the venue changes,
and checked at the venue check and in every audit.

## 1. Inputs, in order of authority

1. **Explicit section guidance from the venue or its author kit** (fetched, URL + date):
   prescribed section names, word ranges, or "abstract ≤ 250 words" style rules. When
   the venue prescribes sections, they replace the default skeleton entirely.
2. **Total budget from the author kit**: page limit and what counts toward it
   (references, appendices, figures), or word limit and what it includes. Convert pages
   to words only from measured calibration papers (§2); the seeds in `budget-allocate-and-check.md` §2 are fallbacks.
3. **Empirical proportions from the calibration set**: the 3–6 recent papers at the
   venue that resemble this one (the same set the panel and audit modes use,
   `<plugin>/shared/calibration-set.md`). Measure each paper's
   words per section and take the median
   proportion per section. This is the venue's revealed norm: it outranks the generic seeds, not
   `readability.md` (`<plugin>/rules/writing.md` §1).
4. **Paper type adjustment**: data paper, empirical, method, theory shift weight
   between sections (`budget-allocate-and-check.md` §2).
5. **The paper's own needs**: an RQ-heavy Results section may exceed the median; say so
   on the map, and take the words from the section that can spare them.
6. **Venue mode**: at a conference, the introduction and the discussion do more work than
   their share of the page count suggests, because a share of reviewers score from those
   two sections alone (`<plugin>/shared/two-section-read.md`). When the calibration set is thin or
   the budget is being set from the seed table, give those two the upper end of their range
   and take it from Related Work, not from Results. At a journal, weight Related Work and
   theory instead.

## 2. Measuring calibration papers

For each calibration paper with full text in `Reference/`:

```
python "<plugin>/scripts/section_lengths.py" <file> [--budget budget.json]
```

In PowerShell, write `<plugin>` as the absolute plugin root given in the skill's Paths
line, quoted, and keep the command on one line; use the project's pinned interpreter where it has one.

The script counts words under each heading for `.md`, `.tex`, `.docx`, and text
extracted from PDFs (`.txt`); it prints a table of section | words | share, and, with
`--budget`, the ratio against a budget. For PDFs, extract text first: the reference
library keeps `Reference/.text/<stem>.txt` (`<plugin>/rules/reference-library.md`); without that
layout, extract with PyMuPDF or the pdf skill into any folder and pass the `.txt`. Map
the paper's headings to the canonical roles (abstract, intro, related work / background /
theory, data, method, results, discussion, limitations, conclusion) by hand when names
differ; record the mapping in the budget file so the measurement is reproducible.

Take the median share per role across the set, and the median total. Note the spread:
a role whose share varies threefold across papers is a free variable at this venue; a
role with a tight spread is a norm.

**Measure sentence length as well as words.** A paper can sit inside every word-share range
and still fail the venue's readability norm.

- For each calibration paper, record the mean words per sentence and the share of sentences
  over 40 words and over 60, in each argument section: abstract, Introduction, Results,
  Discussion.
- Use one splitter on the same kind of text for the calibration set and the draft, and
  state whether run-in heads count as sentences. The splitter is
  `<plugin>/scripts/textsplit.py`; measure the calibration set
  with `python "<plugin>/scripts/calib_measure.py"` and the draft with
  `python "<plugin>/scripts/sentence_metrics.py"`, which both use
  it (each lists its arguments under `--help`). **Measure the built PDF** when the
  profile's ceilings were measured on PDF text (the budget's `ceilings.from` and the
  profile's Sentence ceilings section say what they were measured on): the calibration
  papers are PDFs, so the draft is measured on its built PDF, or on its clean text with
  `--marks`, not on the LaTeX source. The prose filter of `textsplit.prose()` drops table
  rows, captions and label blocks before counting and prints what it dropped, per section,
  so the exclusion is never silent.
- The ceilings are the venue profile's parameters, **from the column measured with the
  running splitter** (the profile's parameter table heads each measured column with its
  `textsplit.SPLITTER_VERSION`). Copy them into the project's budget file beside the word
  budgets (the `ceilings` block, `<plugin>/shared/budget-file.md`), the number alone: the abstract count, the pooled
  argument-section shares, the whole-body share, the Results five-number share and the
  numbers per Results sentence (the profile's Sentence ceilings section says whether the
  last one grades or is descriptive at that venue); and copy the
  column's splitter string into `ceilings.splitter`. Both scripts compare a draft with the ceilings only
  when that field equals the splitter they run with; otherwise every check reads "not
  comparable" and the figures are descriptive, never MAJOR. A profile whose only column
  comes from another splitter version (the study's own scripts, "splitter v0", before
  its re-measure) therefore yields descriptive figures until the set is re-measured
  whole with the shipped tools. Per-section maxima are recorded as descriptive ranges
  unless the venue profile makes one a ceiling. With no venue profile, `ceilings` is
  `null` and the shares are reported on their own; no other venue's values stand in
  (`<plugin>/rules/venue-calibration.md`).
- The measures and the keys they are read from. The values are read from the target
  venue's profile (its parameter table, the column for the running splitter, and its
  Sentence ceilings section, which also holds the number-density rules and any
  per-section maxima, descriptive unless the profile makes one a ceiling); this unit
  carries none:

  | Measure | Venue profile key |
  |---|---|
  | Abstract length | §param `abstract_words` |
  | Abstract sentences over 40 words | §param `abstract_over40_max` |
  | Body, share over 40 words | §param `body_over40_max` |
  | Introduction, Results and Discussion pooled, share over 40 | §param `ird_over40_max` |
  | The same, share over 60 | §param `ird_over60_max` |
  | Results sentences with five or more numbers | §param `five_number_share_max` |
  | Numbers per Results sentence | §param `number_density_max` |

