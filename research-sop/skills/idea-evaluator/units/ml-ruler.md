# Ruler for Model, Algorithm and Benchmark Ideas

Job: Score an idea whose core is a model, an algorithm or a benchmark on five dimensions.

The claim must name a comparison: what the idea is set against, on which task, by which measure. "Our labeller is accurate" cannot be scored. "Our labeller agrees with trained coders more often than the dictionary now in use" can. Take the strongest alternative a user would really choose. For a benchmark, the comparison is the test people rely on today.

The discipline of scoring is `<plugin>/rules/idea-audit.md` §5. This file supplies only the dimensions and their levels. A score below 3 means the researcher's text gives the dimension almost nothing to stand on.

## Performance

Question: does it do the task better, by a measure users need?

- 9-10: a large gain over the strongest alternative, on a measure that changes what users can conclude.
- 6-8: a clear gain on a relevant measure, with some doubt about its size or the choice of alternative.
- 3-5: a small gain, a weak alternative, or a measure few users need.

Usually strengthened by replacing a convenient measure with the one the downstream analysis depends on.

Example: a stance labeller for council minutes improves overall accuracy by two points. Users need the rare "opposed" class, so recall on that class decides the score.

## Cost

Question: does it need less compute, time, money or human labelling for the same quality?

- 9-10: the saving lets people run studies they could not afford before, and quality is shown to hold.
- 6-8: a substantial saving, with quality close to the costly option.
- 3-5: a modest saving, or a saving whose loss of quality is not measured.

Usually strengthened by reporting quality and total cost together at several budgets, with setup and checking included.

Example: a procedure codes open survey answers with 300 human labels instead of 3,000. The saving counts only if the final regression estimates stay close to those from the full set.

## Reliability

Question: does it hold under shift, noise, rewording and reruns?

- 9-10: stable under the disturbances users will meet, with the points of failure located.
- 6-8: stable under most of them, with one important disturbance untested.
- 3-5: tested on one sample, one wording or one run.

Usually strengthened by choosing the likeliest disturbance in real use and making it a planned test.

Example: simulated respondents match a trust survey under one question wording. The idea reaches 6 only if the match survives reordered options and repeated runs.

## Reach

Question: does it work for tasks or groups it was not built on, or replace several tools?

- 9-10: holds on clearly different tasks or groups without rebuilding, or one tool takes over the work of several.
- 6-8: extends to neighbouring tasks or groups with light adjustment.
- 3-5: extension is promised, or shown on material almost identical to the original.

Usually strengthened by naming in advance a distant case where transfer should succeed and one where it should fail.

Example: a harassment detector built on a gaming forum is tried on a parenting forum and on local news comments. Two more gaming forums would show little.

## Understanding

Question: does it show why something works or fails, so that others can predict?

- 9-10: an explanation that correctly predicts behaviour on cases not used to form it.
- 6-8: a supported explanation, with prediction tested narrowly.
- 3-5: a description of errors, or an explanation offered after the fact.

Usually strengthened by turning the explanation into a prediction about new cases and stating what would refute it.

Example: a study claims that models misread irony in petitions when the target of the complaint is unnamed. It predicts that adding the target will remove the error, then tests this on petitions from another region.
