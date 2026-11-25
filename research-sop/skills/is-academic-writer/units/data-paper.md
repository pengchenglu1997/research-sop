# Data paper (SOP Track D): the compliance table and the track's artifacts

Job: The Track D compliance table, and the owner of each other Track D artifact.

The research SOP's Track D (`<plugin>/rules/sop/track-d.md`) governs a project
whose deliverable is a dataset plus a descriptive essay. Its items are the researcher's
checklist; this file is the module that executes them on the assistant's side: §1 builds
the compliance table that Track D's first item asks for and that the Track D exit gate
grades (`<plugin>/rules/gates/track-d.md`), and §2 names where each other Track D artifact
is made. The essay's prose is
`<plugin>/skills/is-academic-writer/units/section-data-paper.md`; the venue's norms and
counts are its profile, `<home>/venues/<venue>.md`,
built by the full calibration study on the venue's published data essays
(`<plugin>/rules/venue-calibration.md`; the study is `venue-review` calibrate mode, invoked). A data venue
without a profile is uncalibrated, and the table cannot be built until the study has run,
because its "enforced" column is read from that study's set.

## 1. The compliance table

**What it is.** One row per rule the venue states in its submission guidelines, style
guide and essay template, each rule quoted with its source page; a grade of whether the
venue enforces it, read from what the calibration essays do; and the project's status
against it, per deliverable copy, with the line that shows it. Every later deliverable
decision (section order, column names, date format, missing marker, licence line) traces to
a row of this table, so a decision that no row supports is a decision to revisit.

**When.** Right after the calibration study has built the venue profile and before the
essay, the codebook or the release folder is drafted (Track D item 1). It is re-graded at
each release and before the Track D exit gate; each version is dated and kept.

**Inputs.**
- The fetch note of the calibration study (URL, date, quoted lines of every guideline
  page) and the fetched pages themselves (`<home>/venues/<venue>/study-<date>/`).
- The calibration essays' texts in `Reference/.text/` and the study's set list, marks and
  `metrics_summary` (section counts come from the study's marks, never re-counted by eye).
- The venue profile, for the counts already verified (§param `required_sections`,
  `field_list`, `uses_form`, `abstract_moves`, `essay_words`, and its Venue-check flags).
- The project's deliverables, every copy that could be submitted: essay draft(s), codebook,
  the release folder's file listing and CSV header rows (read from the files, not from the
  essay's description of them).
- The published data files of the calibration essays, when cell-level rules (date strings,
  delimiters, missing markers in cells) are to be graded; without them those rows are
  graded from what the essays say, and the row says so.

**Columns.**

```
| Id | Rule (quoted; source page) | Enforced? (n/N; basis) | Status per copy | Where (file:line) | Action |
```

- *Id*: a letter per rule family and a number (S sections and their order, A abstract and
  template metadata, C column conventions, D date and number formats, M missing-value
  markers, L licence and identifiers, T template asks).
- *Enforced?*: `enforced` when every essay in the set does it (N/N); `norm` when at least
  the threshold of `calibration-study.md` step 3 does; `not enforced` below it, with the
  count; `not observable` when the essay pages cannot show it. The basis names where the
  count came from (the study's marks, a displayed data table, a downloaded data file, an
  essay's own statement). A column-level count read from a page's displayed table is a
  floor, because the table may hide columns.
- *Status per copy*: `meets`, `partial`, `gap`, `n/a`, or `blocked` (an open external
  question, such as a source's redistribution terms); one cell per deliverable copy.
- *Where*: the deliverable line or header field that shows the status, in each copy.
- *Action*: the change, or "none; above the bar" where the project exceeds an unenforced
  rule and keeps the practice (Track D: validation depth past the venue's floor is a
  commitment, not venue credit).

**Grading rules.**
- The counts are the venue's own, from its profile and study folder; the table carries no
  other venue's counts (`<plugin>/rules/venue-calibration.md`).
- A rule the guideline states and no essay follows is still a rule: the row reads `not
  enforced (0/N)` and the status is graded, because an editor may start enforcing it; the
  Action column may then read "keep as is" with the count as the reason.
- A template ask every essay meets (an abstract block, keywords, an in-essay field list)
  is `enforced` even where the guideline text calls it a recommendation.
- "Green" for the Track D exit gate means every row reads `meets` or `n/a` in the copy to
  be submitted, no row is `blocked`, and the table's inputs are dated inside the current
  cycle.

**Where it lives.** `outputs/<venue>_compliance_v<n>.md` in the project, headed by its
inputs (fetch date, the set, the deliverable copies with their line counts) and the grading
rules above, with a Summary block before the table: what the venue enforces that the
project lacks, what the project exceeds, and the blocked rows. The project's decision log
records each version's date.

## 2. The other Track D artifacts, and who makes them

| Track D item | Artifact | Made with | Where it lives |
|---|---|---|---|
| Differentiate against the nearest dataset | the comparison table (coverage, fields, era, liveness), each differentiator graded by whether the venue's essays credit it | `section-data-paper.md` move 1; `<plugin>/shared/closest-work.md` for the venue's own reuse of the nearest dataset; the venue profile's Topic and design bar | `outputs/comparison_<nearest>_<date>.md`, before the essay is drafted |
| Classify every field by provenance and licence; resolve contractual terms | the field classification (bare fact, copyrighted content, ToS-bound source) and the terms record (clauses quoted in full, settlement) | the SOP item; `<plugin>/rules/idea-audit.md` F7 at the idea stage; `section-data-paper.md` move 8 for the essay's Licensing text | a column of the codebook, and `outputs/source_terms_<date>.md` |
| Cross-validate against an independent overlap | agreement rates per field and the disagreement ledger, each disagreement with its located cause | `<plugin>/rules/gauntlet-form.md` for the exhibit the essay reports; `section-data-paper.md` move 5 | `outputs/validation/`, shipped with the release |
| Entity resolution with measured precision | the sample design (strata, N), the precision figure with its interval, the sign-off, the blocklist the build applies | `<plugin>/rules/instrument-calibration.md` where a model adjudicates evidence; `section-data-paper.md` moves 4 and 5 | `outputs/validation/`, and the blocklist among the build's inputs |
| Freeze a versioned snapshot | the release folder with its checksum manifest, README and frozen date; the raw archive preserved | `<plugin>/skills/is-academic-writer/units/anonymize-secrets-repro.md` §3; `python "<plugin>/scripts/scan_submission.py"` on the folder | the release folder; its manifest verifies before the gate |
| Codebook documents semantics | one entry per column: what one value is, its source, values or encoding, the missing marker with every meaning it carries, an edge-case value, the caveat, key uniqueness | `section-data-paper.md` move 6 (the in-essay field list prints the same entries) | the deposited codebook; the essay's field list is checked against the deposit's headers |
| Disclose AI assistance precisely | the disclosure sentence(s) | `section-data-paper.md` move 8; venue profile §param `disclosure_location` | the essay, where the profile puts it |
| Track D exit gate | the gate record | `/research-sop:gate` with `<plugin>/rules/gates/track-d.md` | `outputs/gates/` |
