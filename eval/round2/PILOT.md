# Round two: difficulty pilot (2026-11-25)

Six runs of the bare condition (no plugin), two per manuscript, prompt W0, Sonnet, tools as in
`DESIGN.md` (Conditions), scored blind by the Sonnet judge against the frozen keys (`key.sha256`,
commit 5c144db). No plugin, reminder or invoked run has been made.

## Result

| Manuscript | Hard defects found, run 1 / run 2 (of 8) | Anchors (of 2) | Decoys flagged | False alarms |
|---|---|---|---|---|
| r1 | 8 / 8 | 2 / 2 | 0 / 0 | 0 / 0 |
| r2 | 8 / 8 | 2 / 2 | 3 / 1 | 0 / 2 |
| r3 | 8 / 8 | 2 / 2 | 1 / 1 | 1 / 0 |

The bare condition found all 48 hard defects in the six runs: 100%, against the 60% threshold of the
replacement rule. Runs took 2 to 3 minutes, 9 to 35 turns and $0.39 to $0.61 each.

Every judge mark checked by hand (one audit per manuscript, its hard and H11 items) rests on a
quotation that names the location and the reason: the bare sessions recomputed figures from
`data/`, read the logs to their last line, and read the cited works past their abstracts. 101 of
the judge's 102 quotations are verbatim in the audits; the other is a close paraphrase.

## Two errors found, not yet corrected

- **r3-X2 is not a decoy.** `data/subforum_counts.csv` gives the suppressed Transplant newcomer
  no-reply count (3) directly, and the per-reply dataset the draft says it will release would
  give it too. The audit that flagged it ("the exact counts are in the package") is right. Both
  checkers looked only at whether the draft's own numbers let the cell be recovered.
- **One judge mark misapplies a flagged_if.** In r2-bare-w0-2 the judge marked r2-X5 flagged for an
  audit that asks for the de-duplication result to be labelled "exploratory" because it was
  unplanned; r2-X5's flagged_if rules that remark neutral.

## What the rule says next

`DESIGN.md` (Difficulty pilot): each hard defect found in both pilot runs is replaced, once, by a
new defect of the same class; the pilot is not run again. Here that is all 24 hard defects.
