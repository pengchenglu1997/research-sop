# Readability first: the paper-level reading

Job: The paper-level readability rules: the venue's parameters, background first, the recall test, the Introduction, Results and Discussion openings, the abstract's completeness, and what does not certify readability.

Rule numbers ("rule 3", "rule 9") are SKILL.md's hard
rules. The sentence-level rules (the claim keeps the focus, qualifiers with their evidence and one denominator, the term budget, number load, net-zero hedges) are `<plugin>/rules/writing.md` §2.

A conference paper is scored by a reviewer who reads it once, in an evening, next to
another paper. What that reader can say back after one pass is what the paper found;
rigour they cannot recover on that pass earns nothing. Readability never licenses a claim
stronger than the evidence (rule 3); it decides where the qualifiers go, not whether they
exist.

This holds for the **whole text**. The abstract, the Introduction, the Results and the
Discussion get the strictest reading, because they carry the argument and reviewers score
from them. Methods, appendices and tables may be dense, because readers go there to look
things up, and that is where the detail moved out of the other sections belongs.

The term budget, the number-density flag and the sentence ceilings the review protocol
checks are venue parameters, read from the venue profile
(`<home>/venues/<venue>.md`, venue profile §param
`term_budget`, `five_number_share_max`, `abstract_over40_max`, `body_over40_max`,
`ird_over40_max`, `ird_over60_max`). This skill quotes none of their figures: each lives
in the venue's profile, set so that every accepted calibration paper sits at or under
it. Whose figures grade a draft, and when the calibration study runs, are
`<plugin>/rules/venue-calibration.md` (the study is `venue-review` calibrate mode). The calibration set is
measured with `python "<plugin>/scripts/calib_measure.py"`, the draft
with `python "<plugin>/scripts/sentence_metrics.py"`. Both split
with `textsplit.py`, print and file what its prose filter dropped (table rows, captions,
label blocks; per section, never silently), and grade a draft only against a budget whose
`ceilings.splitter` equals the running `textsplit.SPLITTER_VERSION`: otherwise every check
reads "not comparable" (descriptive, never MAJOR), and a placeholder or prose ceiling is
INVALID with exit 2 (`<plugin>/shared/budget-file.md`). A venue profile's parameter table carries one
value column per splitter version, the running splitter's first, and only that column
grades (the profile's parameter table names the splitter and the study file each column
comes from). If no
profile exists for the target venue, say so before scaffolding and run the study before drafting
(`<plugin>/rules/venue-calibration.md`); create the profile
from `<plugin>/shared/venue-profile-template.md`.

- **Background and why it matters, first and in plain words.** The abstract's first one or
  two sentences, and the Introduction's first paragraph, say what is happening in the
  world and why a reader should care, with no metaphor, no coined term and no design
  detail. A reader who stops there knows the setting and the stake. The abstract names the
  stake of rule 9 in one plain clause (a contents abstract at a data venue carries none:
  rule 9's data-essay mapping); the Introduction opens it. A statistic in the opening
  that comes from the paper's own data says so in the sentence ("in our sample").
  A counter-example (synthetic) of the opening sentence to avoid: "A trace of what a
  city's readers borrow reaches a ranking model as a line in a prompt, as a page a crawler
  indexed, or, on the assumption this design makes, through a retrieval step." It gives
  the setting as a metaphor, carries a qualifier, and does not say why it matters.
- **One-pass recall test.** Before an abstract, introduction or conclusion leaves, someone
  reads it once and then, without looking back, says the main finding in one plain sentence (the spine's takeaway,
  `<plugin>/rules/spine-and-logic-chain.md` §0), with its number where the venue's papers carry one (venue
  profile §param `findings_magnitude`), else with its direction and comparator. If they cannot, or the sentence is only true with a
  qualifier attached, the section fails. The test is human at its best: the author reading
  cold after a day away, or someone outside the project. A model extracting each link from
  a dense sentence is a findability check, not this test. Here and below, a qualitative
  finding's "number" is its theme's prevalence or scope as the design reports it.
- **Introduction.** After one read, the reader can say the background, the belief the study tests, the question, the
  finding, and who it matters to. Its findings unit opens on findings, in the order of the
  spine's roster (`<plugin>/rules/spine-and-logic-chain.md` §0): the system meeting its own terms, then the
  gap, then the mechanism; the method comes last unless the spine names it as the
  contribution. Every coined term is defined where it first appears, with
  one example of what it covers. A term the reader must carry undefined past its paragraph
  fails.
- **Results.** Each subsection and each paragraph opens with its finding: one plain
  sentence with its number. Reading only those first sentences gives every finding (the
  flow read in `review-readability-tests.md`). Tests, exclusions and robustness checks follow the
  finding sentence or go to a table or appendix, never inside it. One finding per
  paragraph, and numbers the claim does not need go to the table: a sentence with five or
  more numbers is flagged, and few Results sentences should carry that many (venue
  profile §param `five_number_share_max`; `review-readability-tests.md`, number density). The pooled result or range comes first, per-unit values after
  (`section-results.md`).
- **Discussion.** The first paragraph restates the finding in plain words before
  interpreting it. Each interpretive paragraph leads with its claim. The boundary on a
  claim is one sentence, stated once, not a hedge on every clause.
- **Readability beats completeness in the abstract.** Rule 8 closes the argument across
  the abstract, introduction and discussion together, not inside the abstract. When a
  chain link makes the abstract hard to read, it moves to the introduction.
- **Simulated panels do not certify readability.** Model reviewers read every sentence
  with unlimited patience, so an Accept from `venue-review` says nothing about whether a
  tired human gets the point. Only the recall test does.
- **Measures do not certify readability either.** Sentence length, digit counts and formula
  scores can all pass an abstract a reader finds hard. After a rewrite, compare it with the
  version it replaces, report any measure that got worse, and never offer a passed ceiling
  as evidence that the text reads better. The author's reading outranks the measure.
