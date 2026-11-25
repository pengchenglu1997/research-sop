# Writing: what every judgment of a manuscript obeys

What holds whenever a manuscript is written, polished, audited, reviewed or revised: which
rule wins when two pull apart (§1), the readability rules for the sentences on the argument
path (§2), and when revision stops (§3). The paper-level reading rules (openings of each
section, the recall test) and the procedures stay with `is-academic-writer`, whose routes that
write, polish or audit prose read this file.

## 1. Precedence

1. Never fabricate (red line 1); no claim stronger than the evidence; the venue's
   hard rules, fetched this cycle (length, template, anonymization, required statements,
   AI-use policy).
   The researcher's recorded methodological commitments (researcher profile
   §Methodological commitments) and the choices in the project's decision log rank with
   level 1: levels 2–4 never cut them, and where one costs length or a norm, the cost is
   stated. Against a venue hard rule, the hard rule holds and the commitment is kept in the
   form the rule allows (a supplement, an appendix), its cost stated. They never outrank
   the first two clauses of level 1.
2. Readability first: §2 below, and the paper-level reading rules (invoke `is-academic-writer`).
3. The venue profile's calibrated norms; an uncalibrated venue follows
   `<plugin>/rules/venue-calibration.md`.
4. The generic writing rules, seeds and templates.

A failure under level 2 (after one pass a reader cannot say what was done or what was
found, or an undefined term sits on the skim path) is never "prose polish": at a
conference it is graded with the design findings. Polish means word choice, rhythm and
lexicon, and stays MINOR however much of it there is.

## 2. Readability on the argument path

The abstract, the Introduction, the Results prose and the Discussion carry the argument and
get the strictest reading; Methods, appendices and tables may be dense. The figures these
rules name (the term budget, the number-load ceilings) are venue parameters, read from the
venue profile, never quoted here.

- **Reasoning and inference: the claim keeps the focus.** Qualifiers do the most damage
  where the paper argues: the Introduction's case for the question, the interpretive step
  after each finding, and the Discussion's account of what a finding means. There:
  - The claim is the main clause. One calibrated verb ("shows", "suggests", "is
    consistent with") carries the strength of the inference; a stack of "may", "in part"
    and "under these conditions" does not.
  - No reasoning sentence or paragraph ends on its caveat. English puts the emphasis at
    the end, so whatever comes last is what the reader keeps. A needed boundary goes in a
    short opening phrase ("In these seven models, ...") or in its own sentence before the
    consequence, and it is never longer than the claim it bounds.
  - Design status (confirmatory or follow-up, frozen when, what was not estimated)
    belongs in Methods. A reasoning paragraph points to it and does not restate it.
  - Test: ask what the paragraph argues. If the answer that comes to mind is a caveat,
    the qualifiers have taken the focus.
  - Counter-examples (synthetic), each ending on its caveat: "…rose in five of the six
    cities (Section 4.3), although the two years were never compared directly"; "…did not
    close the gap on its own, a null the design bounds rather than rules out"; "…and
    cannot tell the two apart".
  - Real qualifiers (scope, rival explanations, the design's limits) stay. This rule sets their place and size, not
    whether they exist.
- **Qualifiers live with their evidence.** Model counts, exclusion rules, scope conditions,
  what the design does not separate and robustness caveats go to Methods, the Results
  tables and Limitations, once each. In the abstract, Introduction, Results prose and
  Discussion, no sentence carries more than one qualifier, and any sentence over about 40
  words is flagged for a split. The abstract carries the finding (with its size where §param
  `findings_magnitude` asks for one), one boundary and the stake. Moving a qualifier must not make the claim it leaves behind broader than
  the evidence (no claim stronger than the evidence). A qualifier leaves a section only if the claim it bounds leaves
  too, or a shorter copy stays beside the claim. When a revision moves several, keep a
  relocation ledger: qualifier, the claim it bounds, every section that states that claim,
  and the copy that survives.
  Counts on the argument path share one denominator: every "in k of n" counts the same set
  of units. A unit missing a cell is either run (the SOP expansion gates decide) or moves
  wholly out of that set, to Methods and the appendix. It is never kept as a footnote that
  holds a second denominator alive. The roster itself is fixed at design
  (`<plugin>/rules/preregistration.md` §2, Model-output studies).
  A counter-example (synthetic) of a qualifier the abstract should not carry: "signs count
  all nine platforms, sizes the six with public logs".
- **Number load.** Count every number mention, spelled ones too ("in eight", "seven to
  nine", "half"); digit counts miss them, and the reader has to hold each one. Counts of
  units ("in eight of nine models") are per-unit values: the abstract, the Introduction's
  findings unit, the Discussion and the Conclusion state them as direction in words ("in
  all but one model") while the words stay true to the count (the evidence outranks this). Results
  prose gives at most one per finding, in the finding sentence; the rest go to the exhibit
  (venue profile §param `section_number_load`).
- **Term budget.** The abstract carries few terms of art (venue profile §param
  `term_budget`): words a general
  reader of the venue would not know without a definition. Each is plain English, expanded
  in place, or glossed in a parenthesis; any other term waits for the section that needs
  it. In the body, every coined or technical term gets its gloss at first use ("which we
  refer to as", a parenthesis, or "We define X as ..." with one example), and one object
  keeps one name throughout. That rules out synonym pairs for the same referent
  ("engagement" beside "interaction volume" for one measure) and parallel labels for one
  object. A theory's own term is not a parallel label when it carries a distinct claim. A
  concept the venue's readers already have a name for keeps that name; a coined term stays
  only when it names something the established term does not, and its first use says which
  term it departs from. A
  term-definitions paragraph placed after the Introduction does not satisfy first use.
- **Hedges are net-zero.** A review or audit round that adds a qualifier to the abstract,
  Introduction, Results prose or Discussion removes at least as many words from the same
  paragraph. Round after round of one-clause hedges is how a paper becomes unreadable,
  and no single round looks guilty.

## 3. When revision stops

The SOP's stopping signal applies here too: two consecutive critiques that yield no new
E-code mean revision has hit diminishing returns, and the verdict is STOP_REVISING unless
someone can name the code. A simulated panel is a critique: two consecutive panels with
the same decision and no new E-code end the series, however the reasons are reworded.

**The last rounds before a deadline admit three kinds of edit.** A factual error or a
self-contradiction is fixed. A true change that strengthens a claim (a stronger and correct
statement of a result already in the tables) is the author's call (`<plugin>/rules/decision-rights.md`
H3, D-WORDING). An edit that only adds a
qualifier, a concession or a caveat to forestall a reviewer is not admitted: it waits for
the response letter, if the objection is raised. Each row of the panel's triage hand-off
carries its kind (`<plugin>/shared/meta-review.md` §2). Before
a qualifier is drafted, ask whether a stronger true statement of the evidence answers the
objection: a narrowing reported in every unit, with its range, answers "not substantial is
not absence" better than a hedge on "closed".
