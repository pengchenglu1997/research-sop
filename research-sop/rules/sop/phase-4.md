# Phase 4 — Analysis

**Goal:** Findings that are correct, robust, and honestly reported.

**Checklist:**
- [ ] Exploratory pass first: distributions, missingness, outliers; write down anything surprising before modeling.
- [ ] Run the pre-specified main analysis; keep a results log of every run, the discarded and failed ones included (`<plugin>/rules/gauntlet-form.md` §2b), so the paper can report every analysis tried.
- [ ] Run the pre-specified robustness checks; report them regardless of outcome.
- [ ] **Any instrument/pipeline upgrade ⇒ full downstream re-run + a freeze audit that diffs versions** — findings that flip across versions are measurement-sensitive; do not lean narrative weight on them.
- [ ] Record each finding's origin (planned, or surfaced in the results) in the results log, and for one the card did not name, whether the design supports it (`<plugin>/rules/insight-card.md`); the record keeps the facts straight and is not a label on the paper's claims.
- [ ] Make every figure/table reproducible from a script.
- [ ] **Artifact gauntlet — no number leaves the bench without it.** Before ANY new exhibit (curve, comparison, effect) is presented as a finding, answer in writing: (1) were the compared sets constructed by the SAME process (flow vs snapshot, same window, same size, same selection rule)? (2) what selected units INTO each set — is the outcome itself part of the selection (survivorship, reverse causality)? (3) could cohort/vintage/age-in-window mechanically produce the pattern? (4) denominators, partial periods, edge censoring? (5) write the most plausible BORING explanation and test it FIRST. Until this is documented, the output is labeled RAW, not a finding, and gets no narrative enthusiasm.
- [ ] For novel comparison designs: write the design in 3 lines (sets / selection / counterfactual) and pass it by the PI BEFORE computing (`<plugin>/rules/decision-rights.md` H2, D-DESIGN) — a glance at the design catches what a glance at the result cannot.
- [ ] **Attribution cap**: when an impressive result plausibly comes from something peripheral (window choice, cohort entry, selection, a favourable subgroup, an availability margin), cap the claim until the gauntlet isolates the mechanism; write the peripheral explanation down *before* the mechanism story.
- [ ] **Exhibit acceptance gate**: an exhibit is called a finding only after its gauntlet record exists; until then it is RAW in every file name, caption and message, and it sits in `outputs/results_index.md` with status RAW.

**Exit criteria:** Main findings stable across robustness checks AND across the final instrument version; results log complete; figures regenerate from scripts.

**Known pitfalls:**
- Deciding a result is "real" before checking whether it survives an alternative operationalization.
- **Architecting the paper's through-line on a borderline finding** — a p≈.05 correlation that dies on the next measurement upgrade takes the narrative down with it; let pre-set survival rules decide, then build the story on what survived.
- **Comparing sets built by different processes reads as a trend**: a set chosen in hindsight vs a set accumulated as events happened; cohort entry masquerades as growth; survivorship masquerades as persistence; window-edge censoring masquerades as decline.
- Internal consistency audits (numbers reconcile across files) say NOTHING about validity (numbers measure what you claim); a full pass can sit on top of rotten measurement.
- Losing track of which numbers came from which script version — regenerate all numbers at submission time.
- **When aligning two time-indexed datasets, choose the offset by CONTENT agreement, never by join-row counts** — join counts are insensitive to misalignment, so a wrong offset can join as many rows as the right one.
