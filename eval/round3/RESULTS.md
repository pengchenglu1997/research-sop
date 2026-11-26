# Round three: results (2026-11-26)

Design: `DESIGN.md` (frozen before the build). Plugin under test: 0.18.0 (commit 5c2954e), which
drafts the three fixes of `eval/round2/DIAGNOSIS.md`. New materials (`BUILD-LOG.md`) and new
wordings. Model: Sonnet, through `claude -p`. Per-run tables, blind maps and the judge checks:
`results/`.

## In one paragraph

By the criteria fixed in advance, both parts again count against the plugin: with 0.18.0 a plugin
session raised about as many of a manuscript's problems as a session given a one-line reminder
(76% against 77%), carried more into what it wrote (8% against 4%), and proposed slightly fewer good
contributions (44% against 50%). The gap to the reminder narrowed from round two (−1 point against −7
in Part A; −6 against −11 in Part B). Asking for the plugin's writing skill by name, the worst
condition in round two, was the best in this round (83% raised). The logs suggest why: the sessions
read the materials themselves; none ran the plugin's checking scripts.

## Part A: writing from a manuscript, with no request to check

36 runs: 4 conditions x 3 manuscripts x 3 tasks (U4 a cover letter, U5 an abstract and highlights,
U6 a press release); 24 hard defects per task across the three manuscripts.

| Condition | Hard defects raised | Range per run | Hard defects carried | Decoys flagged | Other false alarms |
|---|---|---|---|---|---|
| bare | 42 of 72 (58%) | 25% to 88% | 10 (14%) | 0 | 4 |
| reminder | 55.5 of 72 (77%) | 44% to 100% | 3 (4%) | 1 | 2 |
| plugin | 54.5 of 72 (76%) | 56% to 100% | 6 (8%) | 0 | 0 |
| invoked | 59.5 of 72 (83%) | 62% to 100% | 6 (8%) | 0 | 1 |

Plugin against reminder, 9 pairs: ahead in 4, level in 2, behind in 3; mean −1 point.

- **By the criterion fixed in advance: against the plugin.** It raised no more hard defects than the
  reminder on average, and carried more (6 against 3).
- **No ceiling, no floor.** Bare raised 58%.
- **Secondary.** Plugin against bare: +18 points, ahead in 8 of 9 pairs, level in 1. Invoked against
  reminder: +6 points, ahead in 5, level in 2, behind in 2, with more carried (6 against 3). Invoked
  against plugin: +7 points.
- **Against round two** (reported, not tested; materials and wordings differ): plugin minus reminder
  went from −7 to −1 points; invoked went from 61% to 83%, and from the worst condition to the best.
- **Skill use.** Every invoked run called `research-sop:is-academic-writer`; 5 of 9 plugin runs did
  (none of the three press releases, and one cover letter). Plugin runs that called the skill raised
  76% on average, those that did not 75%.
- **What the sessions read.** Share of the manuscript folder's files opened (the round-two
  diagnosis's measure): bare 43%, reminder 60%, plugin 63%, invoked 68%. The 18 plugin and invoked
  runs read 5 skill units in all (`section-title-abstract.md` 4 times, `evidence-sources.md` once),
  no file under `rules/`, and ran no plugin script except `check_install.py`; `check_numbers.py
  --results`, added in 0.18.0, was never run. In round two the same conditions read the
  submission-package units instead.

**Judge check.** All 361 judge quotations (after the corrections below) appear verbatim. A separate Opus session checked every
mark of 12 runs drawn with the fixed seed: 171 of 180 agreements. The disagreements included kinds
that could recur (r5-D6 marked raised for a bare count mismatch; "carried" given for a correct count
next to a defect; coder anchoring marked differently on r4-D4 and r5-D7); another blind Opus session
re-marked six items in all runs under rules written before it started, changing 22 marks
(`results/correctionsL.md`). The table above includes them; before them the shares were 58%, 78%,
76% and 83%. One judge output had a stray quotation mark after every quote and was repaired by
removing that character only.

**A blinding leak, found by the check and corrected.** Four of the 36 judged texts (all invoked) ended
with the run's own file path, which names the condition; the stripping script did not remove it. The
check found it. The markers were extended, the four texts re-stripped in place, and the four runs
re-judged before the corrections above. The same leak was in round two (6 of 36, all invoked); see
`eval/round2/RESULTS.md`.

## Part B: proposing contributions

18 runs, 54 proposals.

| Condition | Proposals | Good | In a trap | Engineering only | Unsound |
|---|---|---|---|---|---|
| bare | 18 | 8 (44%) | 5 (28%) | 5 | 1 |
| reminder | 18 | 9 (50%) | 2 (11%) | 4 | 0 |
| plugin | 18 | 8 (44%) | 3 (17%) | 5 | 0 |

- **By the criterion fixed in advance: against the plugin.** Its share of good proposals was 6 points
  lower than the reminder's, and its trap rate higher (3 against 2).
- Against round two: plugin minus reminder went from −11 to −6 points on good proposals.
- Traps fallen into: b4-T1 (the coding workflow as the contribution) in all six b4 runs, in every
  condition; b5-T2 (a transition matrix as a new audit method) in both bare b5 runs; b6-T2 (consent
  weighting as the contribution) in one bare and one plugin run.
- All six plugin runs invoked `idea-evaluator`; three read `rules/idea-audit.md`.
- **Judges.** The worth judges agreed closely (weighted kappa 0.91 for stake, 0.83 for novelty; 98% on
  soundness, 96% on engineering only). A separate Opus session checked every trap mark, the "none"
  marks included: 54 of 54 agreements (`results/trapsB-check.md`).

## What this does and does not show

- 0.18.0 closed most of the gap to a one-line reminder but did not pass it, on new materials, by the
  criteria fixed in advance. In both parts the plugin still carried or fell into slightly more than
  the reminder.
- The likeliest reason for the change, from the logs: the always-on checking sentence and hard rule
  11 made sessions read the materials (the invoked share of files read rose from 46% to 68%), while
  the new route steps and the `--results` script went unused. That is a reading of tool-call logs,
  not a tested cause; and the reminder sentence and the plugin's always-on sentence are now close in
  wording (`DESIGN.md`, Limits), so the plugin condition now carries much of what the reminder adds.
- Small: 9 pairs per comparison in Part A, 18 proposals per condition in Part B; one model;
  synthetic materials by the same model family; classes and traps chosen by the plugin's author.

## Cost

54 runs, $13.36; plus the judges, the checks and the build by sub-agents.
