# Method sections

Job: The Method moves of a computational, experimental, qualitative or design paper.

## Data & Method (computational / audit / quasi-experimental / experimental ML-NLP)

Moves:

1. **Design first, with its justification**: what design, and why it answers the RQ ("We
   audit N models with prompt set P because the estimand is the models' revealed ranking,
   not user exposure").
2. **Data**: provenance, window, N; exclusions each with a reason; final analytic N. One
   sentence on ethics/ToS/IRB status where relevant; with human participants, the
   protections `venue-statements.md` §1 lists. **Output validity and attrition belong
   here too**, stated once next to the rule that produced them: what was attempted, what
   failed which rule, and what the analysis keeps. This covers inputs dropped, model or
   system outputs that failed a validity rule, and participants excluded. Name the
   resulting estimand ("conditional on a valid output"). Results never open with an
   attrition or output-validity accounting subsection; validation that is itself the
   contribution is exempt (venue profile §param validity_subsection_position). Where the
   accounting qualifies a specific result (conditioning that narrows a breadth figure, an
   exclusion that applies to one analysis), put a short clause or sentence immediately
   after that result's finding sentence, and move it there if it currently lives only in
   the accounting. The same key says where the venue's papers keep attrition counts and
   how an exclusion shown in Results is written.
3. **Operationalization per construct**: construct → instrument → validity evidence. Where a
   per-construct validity table exists (SOP P3 exit criterion), cite its numbers (precision/
   recall/agreement) in the text.
4. **LLM-as-instrument specifics** (when applicable): model versions pinned, temperature,
   decoding params, prompt release, calibration against gold with the numbers, handling of
   "unsure" outputs, consistency rules. Reviewers now expect all of this.
   "Prompt release" means the complete templates printed verbatim in the paper's own
   appendix wherever the venue allows one: the system prompt, the scaffolds, every
   manipulated string, and at least one complete assembled prompt per condition with its
   placeholders named. A supplement adds to this and does not replace it. Text that cannot
   be redistributed is masked and marked as masked, never silently left out. The release is
   also stated once in the Methods body. (Where the venue profile's Transparency norms
   record complete prompts in the paper, this is the venue's norm; elsewhere follow the
   venue's papers and its appendix rules.)
5. **Experimental setup** (when the paper trains, fine-tunes, tunes or compares systems;
   the experimental ruler of `<plugin>/shared/review-severity-and-paradigm.md` §2): each baseline and why it is the
   right comparison, implemented and tuned with the same budget as the proposed system;
   the hyperparameter search (space, method, budget) for every system compared; the
   number of seeds or runs and how variance is reported; compute (hardware, hours) and
   model sizes; the splits of every evaluation set and its contamination check; the
   ablations, one per credited component; for a closed model, the snapshot or version,
   the dates of the calls and what cannot be reproduced; and, when people judge
   outputs, the human-evaluation protocol (who, how many, the instructions, the pay, and
   agreement). Where the venue sets a checklist for these, answer it and point to the
   section.
6. **Estimation/model spec**: the equation or a plain-language spec; define every symbol once.
7. **Threats to validity, inline**: the top 2 threats with their mitigations here, not hidden
   in limitations. Name the threat type (selection, construct conflation, single-instrument).
   State plainly what this design cannot separate, in Methods and not only in Limitations;
   where our setting removes a confound the canonical setting contains, say so here as part
   of the identification rather than as a consolation.
8. **Robustness plan**: the pre-specified checks (SOP P2), stated as pre-specified.

Justify choices comparatively where a reviewer would ask: why this estimator and not the
obvious alternative — one sentence each, no more.

Must answer: could another team reproduce this from the description alone, or from it plus
one explicitly cited protocol?
In a methods section, replace phrases that tell the reader nothing with facts another team could use:

- "trained coders": two coders, six hours, 200 practice posts.
- "cleaned data": removed 412 duplicate tweets.
- "representative sample": age and region quotas, n = 1,050.
- "active users": ten posts in 30 days.

Let a citation stand in for detail only if that report contains it.

---

## Method (qualitative / interpretive)

Moves:

1. **Approach, named, and why it fits the question**, with its stance in one sentence
   (`<plugin>/rules/preregistration.md` §2, qualitative block).
2. **Setting and participants**: recruitment, inclusion and exclusion, the realized sample
   against the planned one and why it is adequate (as the approach reads adequacy), the
   characteristics the claims need, and pay.
3. **Data generation**: the guide or observation protocol, duration, recording,
   transcription, language.
4. **Analysis**: the approach's steps and who did them; for a coding-reliability or
   codebook approach, the agreement or consensus procedure; for a reflexive approach, the
   process and the reflexive record.
5. **Positionality**: the researcher's relation to the participants and the setting, and
   what it shaped in collection and analysis. Where the venue's papers place it elsewhere
   (venue profile §Norms), follow them.
6. **Quality practices the approach uses**: negative cases, member reflections, an audit
   trail, thick description; only those the study did.
7. **Ethics**: the participant protections and how quotations are protected
   (`venue-statements.md` §1, Ethics / IRB).

## Method (design / artifact)

Moves:

1. **The need and the design rationale**: what the artifact is for, what grounds the
   design (a formative study, prior work, a design space), and what the paper claims it
   does.
2. **The artifact**: what it is and how it works, at the level another team could build or
   use it; what is released.
3. **The evaluation, sized to the claim**: formative (what was learned, no effect claimed)
   or summative (the comparison against the status quo or an alternative, and why that
   one); participants and setting; the measures or the qualitative procedure, each written
   as the quantitative or qualitative Method asks.
4. **Ethics**: as in the qualitative Method, move 7.
