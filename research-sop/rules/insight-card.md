# The insight card, and findings it did not foresee

Registry R-INSIGHT. Red line 10 is this rule's one-sentence form (`<plugin>/rules/red-lines.md`).

The hypothesis comes first. The card is written before the outcome data are opened and
goes into the brief's `insight` field, dated, so that the paper is driven by an idea and
not by the largest number in the results:

- **Claim**: the headline the study would carry if it works, in one sentence.
- **Why it matters, and to whom**: the first row of the contribution ledger, and the belief
  it would correct, with its holder.
- **Refuted by**: the observation that would refute the claim, which the design can produce.
- **Strongest other explanation**: the boring account the design must rule out.
- **Seen data**: none, or what outcome data were opened, when, and what they showed.

Rules:

1. **The evidence decides a claim, not when it was found.** A finding the card did not
   foresee stands as a claim, and may head the paper, when the study's design supports
   it: the comparison the design built isolates it, the measures were validated for what
   it asserts, the sample reaches it, and it survives the same robustness checks and the
   same boring-explanation test (SOP Phase 4, artifact gauntlet) as a planned result. It
   is then written like any other finding: no "exploratory" or "post hoc" label in the
   abstract, the introduction, the opening sentence of a results paragraph, the
   discussion or the conclusion, and no hedge for having been found after the data were
   seen.
2. **A finding the design cannot carry is a question for the next study.** When the
   support is missing (a contrast the design did not build, a measure not validated for
   it, one pattern picked from many slices searched, too few units), it is reported as a
   question for the next study or left out, and it does not head the paper. The reason
   given is the missing support, not the timing.
3. **Facts stay honest.** An unplanned analysis is never called planned; which analyses
   were planned is read from the frozen plan and code (`<plugin>/rules/preregistration.md` §5). A
   change record, where one is kept (a registry may require it), is a plain list in an
   appendix or the supplement, never a qualifier on claims. Writing a specification
   before running an analysis on data already in hand is good practice, not a gate.
   **Planned status is not support either.** On the argument path (abstract,
   introduction, results prose, discussion, conclusion, captions), no sentence asks the
   reader to believe a result because it was "predicted", "planned" or "fixed before the
   run"; Methods records once what was fixed when. Timing is argued in neither direction
   there: a reviewer who calls a result post hoc is answered with the evidence (the
   replication's data and result stated plainly, or the comparison the design built), never
   by conceding "we computed this after reading the results" and never by "a test fixed in
   advance confirms it". A replication is reported by its data and its result, not by when
   its plan was written ("whose queries were fixed before any data were drawn" is the
   timing argument again); the timing record goes to Methods and the response letter.
   Removing such a phrase is an edit to
   the claim: re-read the sentence without it. A phrase that named a decision rule ("By
   the rule fixed before the run, the result was neither…") may be what made the sentence
   true, and the sentence then reports the counts the rule read.
4. In Discover the data may be described (what they hold, coverage, missingness); outcome
   variables are not opened.
5. **A headline that changes after the data were seen** gets a new card and a dated
   decision-log line; rule 1 decides whether it stands. The old card's "refuted by" line
   is read first: a card the data refuted is reported as refuted (red line 6), and the
   new headline says so rather than replacing it silently.
6. Asked to find the story in results already in hand, think the insight through first
   (write the card from the question the study asked, marked DRAFT for the researcher:
   `<plugin>/rules/decision-rights.md` H1, D-BRIEF), then choose among the
   findings by rules 1 and 2. Never tell the user that a finding is weaker for having
   been found in the data.
7. A data paper's claim is what the dataset makes possible, and its card is written before
   the validation results are read.

