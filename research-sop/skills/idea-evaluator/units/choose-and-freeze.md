# Choose, freeze and record the distillation

Job: The choice table, the insight card, the four brief sentences, the failures this step exists to prevent, and the distillation block.

## 1. Choose, and freeze

Fill one table:

| Candidate | Headline | W1–W6 | D1–D6 | Kill-test result | Verdict |
|---|---|---|---|---|---|

- **Pick one.** The table's verdicts recommend one; the choice and the freeze below are the
  researcher's (`<plugin>/rules/decision-rights.md` H1, D-BRIEF). Record in the decision log why the others lost. Before a project exists,
  the log is the idea log (`distill-path.md`). Move the losers there with their cards, so none is
  re-derived.
- **Write the insight card (`<plugin>/rules/insight-card.md`)** for the chosen candidate before any of its outcome data
  are opened. On the logged path the card is written with the idea-log entry.
- **Freeze the brief (SOP Phase 0).** The card's belief and reach go into
  the brief's spine sketch (`spine_sketch`). Carry four sentences into it, and
  later into the Introduction, not Related Work or Methods. The stake fills the brief's
  societal-stake field; the other three fill `data_role`, `case_reason` and `gap`:
  1. the data-role sentence, of the shape "The ranking system is the audited object, and
     the platform's own engagement logs are the evaluation data".
  2. the case-reason sentence;
  3. the stake with its bearer;
  4. the gap as the venue's papers argue it.

## 2. The insight card

The card's fields, when it is written, and how a finding it did not foresee is judged are one rule,
`<plugin>/rules/insight-card.md`. This step fills the card from the chosen
candidate: the Claim is the "Headline if it works" sentence of its card (`distill-seed-and-cuts.md` §2), the belief and its
holder come from the same card, and "Refuted by" is kill test 2's refuting observation (`kill-tests.md`).

## 3. What this step exists to prevent

## 4. Output

On the full path, write the block to `outputs/distillation-<date>.md` in the project
(created on first write); kickoff records that path in project profile
§distillation_block. On the logged path the block is the idea-log entry (`distill-path.md`).

```
### 0. Distillation
Path: full / logged (reason: execution window / changes a committed project / outranks nothing) / full by override (approved at the review of <date> | committed deliverable, deadline <date>)
Seed: <three sentences>; source, date. Existing cards found: <...>
Candidates: <table of cards>
Worth doing: <W1–W6 per candidate, one-line reason for each fail or fix; "unverified" where retrieval did not run>
Doable: <D1–D6 per candidate; the cheapest design that clears the floor>   (full path only)
Kill tests: <run and returned> / <planned, not run>   (logged path: planned only)
Chosen: <candidate>; why the others lost; logged to <idea log path>
   — or, on the logged path —  Best cut (logged): <candidate>; reopen if <condition>
Four brief sentences (full path): data role / case reason / stake bearer / gap
Insight card (§2): claim / why it matters, to whom / refuted by / strongest other explanation / seen data, dated
```
