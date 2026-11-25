# What the prose may claim about results

Job: The results gates G0-G6, contribution-to-evidence tracing, and real versus planned results.

## 1. Results gates: what the prose may claim about the project's own findings

When drafting Results, Discussion, or contribution bullets, check each gate.
These are the writing-side mirror of the SOP's artifact gauntlet (Phase 4).

**A quantity has a value and a referent, and both are checked.** Tracing a number to the
script that produced it establishes only that the value is right. It says nothing about
what the sentence or caption claims the number is *of*: which set, which denominator,
which unit, which window. That second half is where the errors that survive review live,
because a value-only audit passes them. In one check, an interval was exactly correct and
its caption attributed it to the original sample when it came from the held-out one; a
range was exactly correct and was attached to "any single list" when it was the range of
five model means, the single-list range being wider. Fifty-five ledger rows passed, because
no row asked what set the table described.

| Gate | Check | On failure |
|---|---|---|
| G0 provenance | every number traces to a results-log entry, freeze audit, or script output named in the Evidence Map | Draft: `[VERIFY]`; Final: omit the number |
| G0b referent | the set, denominator, unit and window the sentence or caption claims for the number are the ones the producing script actually used; checked against the script or its output, not against the prose that introduced it | correct the claim, or the number comes out; a right value under a wrong referent is a wrong statement |
| G1 gauntlet status | the exhibit has a documented gauntlet record (set comparability, selection, cohort mechanics, censoring, boring explanation tested) | label RAW; neutral verbs only; no enthusiasm adjectives |
| G2 design support | a finding the card did not name passes the design-support check of `<plugin>/rules/insight-card.md` (built comparison, validated measure, sample, robustness, boring explanation) | carried: write it as any finding, with no status label; not carried: a question for the next study, or omit |
| G3 survival rule | borderline findings passed their pre-set survival rule | do not architect a paragraph on it; mention as sensitivity at most |
| G4 instrument version | the number comes from the final (frozen) instrument version | Draft: flag; Final: regenerate or omit |
| G5 claim scope | the claim stays inside the construct boundary (SOP Phase 5, claim-scope discipline: `<plugin>/rules/sop/phase-5.md`) and inside the design's separation; "harm", "benefit", "loss" need a measured quality or welfare outcome | rewrite down to what the design separates |
| G5b claim ceiling | the verb matches the design's ceiling in `<plugin>/rules/identification-and-access.md` §4 (without that module, associational verbs), which the pre-registration fixed before results existed; causal nouns count as causal verbs (`<plugin>/shared/hedge-ladder.md`) | rewrite to the ceiling; a claim resting on an identification our access cannot support is an `E-SCOPE` hold and reopens revision |
| G6 null handling | a null is written as "no support found under design D", never as refutation beyond what red line 6 allows (`<plugin>/rules/red-lines.md`) | rewrite to name all surviving explanations |

## 2. Contribution-to-evidence tracing

Before delivering a full draft, trace every contribution bullet:

```markdown
| Contribution | Section that delivers it | Exhibit / audit record | Evidence status |
|---|---|---|---|
| C1: a posting delay raises replies by ~X% | 5.1 | Fig 2, freeze_audit_v4 §2 | L1 confirmed, gauntlet passed |
| C2: no spillover to other boards | 5.3 | Table 4 | L1 confirmed, surfaced in results, design supports it |
| C3: a linked moderation-log dataset | 3, Appendix A | CODEBOOK.md | deliverable exists |
| C4: mechanism M | none | none | unsupported: downgrade to Discussion proposal |
```

A contribution with no delivering section or exhibit is, in Draft mode,
listed in the delivery note as pending; in Final mode it is downgraded,
moved to future work, or cut. This is the check reviewers quote most
readily when it fails ("the paper claims C4 but never shows it").

## 3. Real vs planned results

- Results the user says are real and frozen: "we observe", "replies rose".
- Results the user says are planned, running, or unfrozen: "we expect",
  "preliminary results suggest", or a `⟨slot⟩` in Draft mode; never presented
  as findings, never given a hypothetical number.
- Any pipeline or instrument upgrade after the numbers were taken invalidates
  them for Final mode until the freeze audit is redone (SOP Phase 4).
