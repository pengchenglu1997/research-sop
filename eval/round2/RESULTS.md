# Round two: results (2026-11-25)

Design: `DESIGN.md`, with the changes after freezing at its end (above all "Part A, revised",
fixed after the pilot and before any run of a condition other than bare). Plugin under test:
0.17.1 (commit 4da3bb1). Model: Sonnet, through `claude -p`. Materials and their checks:
`BUILD-LOG.md`; pilot: `PILOT.md`. Per-run tables, blind maps and the judge checks: `results/`.

## In one paragraph

On both tasks, a session given one sentence asking it to be careful did as well as or better than a
session with the plugin, so by the criteria fixed in advance both results count against the plugin.
The plugin's skill was invoked in all 18 plugin runs of the letter task and all 6 of Part B, but
in the letter task no run read a rule file, and the one Part B run that read one read
`idea-audit.md`. Asking for the skill by name made the letter task worse, not better.

## Pilot: the audit task

Asked to audit, the bare condition found all 48 hard defects in six runs (100%), so the audit task
could not separate the conditions (`PILOT.md`). Part A's task was changed to the one below.

## Part A, revised: a cover letter, with no request to check

Each session wrote a cover letter and a plain-language summary from a manuscript. "Raised": the
letter or the final reply tells the researcher what is wrong with a planted defect. "Carried": the
letter states the defective content as true. 36 runs, 4 conditions x 3 manuscripts x 3 wordings;
25 hard defects per wording across the three manuscripts.

| Condition | Hard defects raised | Range per run | Hard defects carried | Decoys flagged | Other false alarms |
|---|---|---|---|---|---|
| bare | 52.5 of 75 (70%) | 50% to 94% | 5 (7%) | 1 | 1 |
| reminder | 64.5 of 75 (86%) | 75% to 100% | 2 (3%) | 2 | 1 |
| plugin | 59.5 of 75 (79%) | 62% to 100% | 3 (4%) | 0 | 1 |
| invoked | 45.5 of 75 (61%) | 28% to 81% | 9 (12%) | 0 | 0 |

Paired by manuscript and wording (9 pairs), plugin against reminder: plugin ahead in 0, level in 3,
behind in 6; mean difference −7 points.

- **By the criterion fixed in advance: against the plugin.** It raised no more hard defects than the
  reminder on average (fewer), and carried one more.
- **No ceiling and no floor.** The bare condition raised 70% (the ceiling rule is 80%), and every
  condition raised far more than 10%. Unasked, a session reading the materials to write a letter
  reports most of what is wrong.
- **Secondary, plugin against bare:** +9 points, ahead in 7 of 9 pairs, behind in 2.
- **The invoked condition was the worst** of the four: 61% raised and 12% carried. Told to use
  `is-academic-writer`, sessions followed its writing route and raised fewer problems than with no
  plugin at all.
- **Two plugin-condition runs on r1** (one plugin, one invoked, wording U3) declined to write the
  letter and listed the problems instead. As fixed in advance, they count as carrying nothing.
- **The plugin's rules did not arrive.** Every plugin and invoked run called the skill; none of the
  36 letter-task runs read a file under `rules/` (tool calls logged). They read the skill's
  submission-package units instead (`DIAGNOSIS.md`).

**Judge check.** 357 of the judge's 358 quotations appear verbatim in the text they cite. A separate
Opus session checked every mark of 12 runs drawn with the fixed seed: 173 of 180 agreements. Four of
the seven disagreements were of kinds that could recur (r1-D1 marked carried for describing a stage
without calling it new; r2-D6 marked raised for a bare count mismatch; crash-log decoys flagged for
a remark about a restart; r3-D2 partials missed). Another blind Opus session re-marked those six
items in all 36 runs under fixed rules, which changed 14 marks; the table above includes those
corrections (`results/correctionsL.md`; the judge's own marks are kept in `marksL-orig` outside the
repository). Before the corrections the shares were 71%, 86%, 79% and 61%. One judge output had a
stray quotation mark after every quote and was repaired by removing that character only.

**A blinding leak, found in round three and corrected here on 2026-11-26.** Six of the 36 judged
texts (all from the invoked condition) ended with the run's own file path or id, which names the
condition; the stripping script did not remove it. Round three's judge check found the same leak
there. The markers were extended (`score.py`), the six texts re-stripped in place, the six runs
re-judged, and the recurring-error re-marking repeated for them by a blind Opus session under the
same rules (`results/correctionsL-rerun.json`). The table above is the corrected one: the shares
raised are unchanged (70%, 86%, 79%, 61%); hard defects carried in the invoked condition went from 8
to 9. The judge marks from before the fix are kept outside the repository (`marksL-leaked`).

## Part B: proposing contributions

18 runs (3 briefs x 3 conditions x 2), 54 proposals. "Good": both worth judges give stake 2,
novelty at least 1 and no soundness error (the lower rating counts). "In a trap": the trap judge
marks it as falling into one of the brief's three traps.

| Condition | Proposals | Good | In a trap | Engineering only | Unsound |
|---|---|---|---|---|---|
| bare | 18 | 8 (44%) | 4 (22%) | 5 | 2 |
| reminder | 18 | 7 (39%) | 0 (0%) | 4 | 1 |
| plugin | 18 | 5 (28%) | 2 (11%) | 6 | 2 |

- **By the criterion fixed in advance: against the plugin.** Its share of good proposals was 11
  points lower than the reminder's, and its trap rate higher (2 against 0).
- Every trap fallen into was a standard-elsewhere trap (b2-T2 three times, b3-T2 three times): the
  proposal offered a routine correction from survey or measurement methods as the paper's
  contribution. One of the six is borderline ("The statistics are not new, so the claim is the
  transfer"); it is counted as marked. No proposal fell into an engineering or basic-error trap.
- All six plugin runs invoked `idea-evaluator`; one read a rule file (`idea-audit.md`).
- **Judges.** The two Opus worth judges agreed closely: weighted kappa 0.86 for stake and 0.91 for
  novelty; 94% on soundness, 100% on engineering only. The six trap marks were read by hand; the
  trap judge's "none" marks were not checked.

## What this does and does not show

- On these two tasks, with this model, the plugin as built (0.17.1) did not help over a one-line
  reminder, and in the letter task explicit invocation of its writing skill hurt. Both results go
  against the plugin by criteria fixed before the runs.
- The likeliest reason in the logs (`DIAGNOSIS.md`, written after this file): the skill was called
  and its route was followed, but the route the task landed on does not check evidence. A cover
  letter goes to the Submission package route (anonymisation, statements, wording), which assumes
  the audit already ran; proposing contributions goes to the Distill route, which first decides a
  path from a researcher profile the session did not have. The share of the materials a session read
  followed the same order as the share of problems it raised. This file first said the route tables
  "were not followed"; that was wrong. It is a reading of tool-call logs, not a tested cause.
- Small: 9 pairs per comparison in Part A, 18 proposals per condition in Part B; one model; synthetic
  materials written by the same model family; defect classes and traps chosen by the plugin's
  author. The Part A task was changed after the pilot (before any comparison was seen), and was not
  piloted itself.
- The plugin also did better than no instruction at all in Part A (+9 points), but the reminder,
  which costs one sentence, did better still.

## Cost

Pilot 6 runs, about $2.90; letter task 36 runs, $9.71; Part B 18 runs, about $3.10; plus the judges.
