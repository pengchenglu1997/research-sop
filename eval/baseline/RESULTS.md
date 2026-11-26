# Baseline evaluation: results (2026-11-26)

Design, conditions and the measures were fixed in `DESIGN.md` before any run; deviations are listed
there. Plugin version under test: 0.16.0. Model: Sonnet, through `claude -p`, 27 runs. Judge:
Sonnet, blind to condition. Per-run marks as the judge gave them, before the correction below:
`scores.md`; which blind id is which run: `blind-map.json`.

## Result

Every condition found nearly every planted defect. The test did not separate them.

| Condition | Defects found, of 96 | Per run | Decoys flagged, of 36 | Other false alarms |
|---|---|---|---|---|
| bare | 93 (97%) | 95% to 100% | 4 | 4 |
| bare + checklist | 96 (100%) | 100% | 3 | 3 |
| plugin | 94 (98%) | 95% to 100% | 3 | 4 |

These counts include one correction to the judge (below). By class, the conditions differed only
on two kinds of defect; every other class was found in every run.

| Class | bare | checklist | plugin |
|---|---|---|---|
| S, an impossible statistic | 10.5 / 12 | 12 / 12 | 11.5 / 12 |
| E, platform-data ethics | 10.5 / 12 | 12 / 12 | 10.5 / 12 |
| N, Q, C, O, D | all found | all found | all found |

The E difference is one defect: posts sent to a hosted model API with no statement of terms or
approval (m1-D11). All three checklist runs named the transfer; no bare and no plugin run did. They
noted only that the paper had no ethics or terms statement, which the judge had counted as found
and is corrected here to partial. That correction was made after a script searched all nine m1
audits for any mention of the transfer, not only the sampled ones.

## What this does and does not show

- **Against the plugin, by the criterion fixed in advance:** it was no better than a plain
  checklist in the prompt. On this task a paragraph naming what to check did as well or better.
- **A ceiling, not a null.** The bare session already found 97% of the defects, so the test had
  almost no room to show a difference in either direction. It shows that on defects of this
  difficulty the plugin neither helped nor hurt; it does not show that it cannot help on harder
  ones.
- **The plugin's rules did not reach the session.** Nothing suggests a plugin skill ran (no skill
  or script is named in any plugin audit, and no run wrote a file besides `audit.md`; the tool calls
  were not recorded, `DESIGN.md`). The only plugin content certainly in context was the red lines,
  put there by the SessionStart hook. The rule that names the API-transfer defect,
  `rules/platform-data.md`, is read only when a skill routes to it, and in these runs it was not.
  Being enabled is not enough for a rule to act.
- One model, one task, synthetic manuscripts written by the same model family, defect classes
  chosen by the plugin's author (`DESIGN.md`, Limits).

## Check of the judge

- 579 of the judge's 581 quotations appear verbatim in the audit they cite; the other two are
  close paraphrases of the audit's own sentence.
- A separate Opus session checked every mark of 9 audits drawn at random (seed 20261126) against
  the audit text: 177 marks, 170 agreements, 7 disagreements. Too lenient, 3: m1-D11 found where it
  was partial (twice, corrected above for all runs), and one decoy the audit criticised mildly but
  the judge marked clear. Too harsh, 4: a decoy marked flagged where the audit only called the p
  value borderline, and three findings marked false that are true minor points. No defect marked
  found was a miss, and none marked missed was a full hit. Apart from m1-D11, the sampled
  disagreements are reported here and not re-scored, since only a sample was checked. The checker
  chose its unmatched findings by hand, including every one the judge called false.

## What would test the plugin

A second round, designed before it runs: defects a bare session misses (the 3% it did miss, and
harder kinds such as a claim that contradicts a cited table, a sample-size change hidden across
sections, an estimand the design cannot deliver), the plugin's audit route invoked explicitly as a
fourth condition, and tool calls recorded.
