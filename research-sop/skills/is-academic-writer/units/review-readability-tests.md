# Readability tests of a review

Job: Dimension 0, second part: the flow read, the one-pass recall test, sentence ceilings and number density, and the standalone-argument test.

*Flow read (the readability check).* Before the ledgers, read the manuscript three
times in reduced form: (a) only the first sentence of every paragraph, section by
section: does the sequence state the argument with no gap and no repeat, and where does
it stall or double back; (b) only the first and last sentences of each section: does
each section hand off to the next; (c) the abstract, the contributions list, and the
conclusion side by side: are they the same claims in the same order and the same
strength. Every stall, gap, double-back, or mismatch is a finding with both locations
quoted. If the author kept a claim placement map (`placement-map.md`), check the
manuscript against it; if not, reconstruct it from the argument map and hand it back
with the review.

*One-pass recall test (`readability.md`).* The flow read and the
standalone-argument test check that each link can be **found**; this one checks that
the finding can be **recalled**. It covers the abstract, the Introduction, the Results
prose and the Discussion. List every sentence in them that carries more than one
qualifier, runs over about 40 words, or needs a second read to parse, quoting each, and
count them per section. Then check the section tests in `readability.md`:
the abstract's opening and the Introduction's first paragraph stating the background and
why it matters in plain words; no reasoning sentence or paragraph ending on its caveat
(quote each one that does); coined terms in the Introduction defined at first use; every Results paragraph opening on
its finding with its number (for a qualitative strand, its theme with the prevalence or
scope the design reports); the Discussion's first paragraph restating the finding
before interpreting it. State the headline you would say back after one read of the
abstract and the Introduction. When no human cold read is on file, `<plugin>/rules/decision-rights.md` D-COLDREAD
applies: say plainly that a model cannot un-read text, so this is a proxy, graded on the
model proxy and labelled "proxy", and list the human version (a cold read by someone outside the
project) under the report's "Needs you". At a conference a failed recall test is a failed first-pass read and is graded
with the design findings (`<plugin>/shared/review-severity-and-paradigm.md` §1, venue mode), even when every link is present.
The fix moves qualifiers to Methods, tables or Limitations; it never adds words to these
four parts.

*Sentence ceilings and number density (measured, run with the recall test).* Measure both
with `python "<plugin>/scripts/sentence_metrics.py" <manuscript>`,
which uses the kit's one splitter (`textsplit.py`), so the draft is split the way the
venue's calibration papers were; give it the budget file when one exists, and measure
the built PDF (or the clean text with `--marks`) when the profile's ceilings were measured
on PDF text, which the budget's `ceilings.from` says (`budget-measure.md` §2). The
script prints what its prose filter dropped per section (table rows, captions, labels)
and files it in its JSON; a large drop in a Results section is read before the figures
are. Grade by the rule in `review-dimensions.md`, "Venue calibration", **only when the budget's
`ceilings.splitter` equals the splitter the script ran with** (it prints both; the
profile's parameter table heads each measured column with its `textsplit.SPLITTER_VERSION`):
a ceiling the venue profile sets, when breached, is MAJOR; an item the profile marks
"descriptive only" or "check" is MINOR. When the script reports "not comparable" (the
budget names another splitter version, or none), every figure is descriptive and never
MAJOR: the profile column was measured with the study's own scripts or an earlier
splitter, and the set has to be re-measured whole before it grades. Every ceiling here
is read from the target venue's profile and grades drafts for that venue only
(`<plugin>/rules/venue-calibration.md`); a profile column from
an earlier splitter (such as a study's "splitter v0") grades only an R&R round of a paper
first graded against it.

- **Long-sentence share.** Report, per section, the share of sentences over 40 words and
  over 60 words, and check it against each long-sentence key of the venue profile
  (`abstract_over40_max`, `ird_over40_max`, `ird_over60_max`, `body_over40_max`, defined in
  `<plugin>/shared/venue-profile-template.md`), as copied into `outputs/section_budget_<venue>.json`
  (`budget-measure.md` §2).

  The Introduction, Results and Discussion have no ceiling of their own unless the profile
  makes one (its per-section maxima are descriptive, in the profile's Sentence ceilings
  section); report their shares, and quote the long sentences behind any breached ceiling.
- **Number density.** A Results-prose sentence that carries five or more numbers is
  flagged, to be split or moved to a table. Across the Results prose, the share of
  sentences that carry that many stays within the venue's ceiling (venue profile §param
  five_number_share_max, the calibration maximum). Section references and table
  pointers do not count; intervals do; model names that carry digits are removed with
  `--mask` before counting, as the calibration was.
- **Number load and the swap test.** Report each section's `number_mentions`,
  `mentions_per100w` and `unit_counts_per100s` against venue profile §param
  section_number_load (`<plugin>/rules/writing.md` §2, "Number load"), graded as the profile grades
  them; "not measured" is reported, not graded. Run the abstract's swap test
  (`section-title-abstract.md`, **Findings serve one claim**); a failure is graded with
  the one-pass recall test.
- **Abstract digits and Results headings.** Compare the abstract's digit-numbers divided
  by its sentences (metrics `abstract.numbers_per_sentence`; compared by hand, because
  `--budget` does not read this key) with venue profile §param
  abstract_numbers_per_sentence_max (`section-title-abstract.md`, **Numbers**), and
  read the Results headings against §param results_heading_form (`section-results.md`,
  item 6). Each is graded as the profile grades it; otherwise a missed norm is
  MAJOR and a "check" or "descriptive only" item MINOR (`review-dimensions.md`, Venue calibration), and "not
  measured" is reported, not graded.
- **Calibration.** The mean numbers per Results sentence and the share of Results
  sentences carrying five or more are read from venue profile §param number_density_max
  and five_number_share_max, each with its range across the calibration papers; the
  profile's Sentence ceilings section says whether the mean grades at that venue. Where
  it does, a Results mean above every accepted paper's is a readability gap even when no
  sentence carries five numbers, and the fix is the same.
- **The fix.** Put the pooled figure or range first, and move per-unit strings to the
  exhibit (`section-results.md`). Never compress every sentence.

*Standalone-argument test (every submission).* Extract the abstract, the introduction and
the discussion into one file and read them as a stranger, against the chain of links in
`closure-and-stake.md` §1. **A link you cannot find in those three sections is a MAJOR
finding**, and name where it is actually hiding (the corners listed there).

Two failures that recur: contributions that promise a finding without saying what was
found, and pointer-only restatement ("as Section 5 showed"; `coherence-and-economy.md`).

At a **conference** the test is blocking rather than advisory (`<plugin>/shared/two-section-read.md`). At a
**journal** the reviewer reads the whole paper, so a missing link is recoverable, but the
editor and the first-pass reader still meet the three sections first; findings stay MAJOR,
and the fix is the same sentence in the same place.
