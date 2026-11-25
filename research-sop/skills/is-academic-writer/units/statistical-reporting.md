# Statistical reporting and arithmetic checks

Job: What every reported analysis carries, the extras per analysis family, the arithmetic a reader can redo, the script and the audit items.

The prose conventions (effect size before significance, exact p, the base N of every percentage, the
plain-language magnitude sentence) stay in `prose-positive.md` §1, "Statistical reporting".
Table layout stays in `figure-rules.md`. This unit adds two things: what a reported analysis
must carry so a reader can judge it, and the arithmetic a reader can redo from the page.

## 1. What every reported analysis carries

A reader who has only the paper needs each of these, in the text, a table or its note.
An item that does not apply is skipped; an item that applies and is absent is a finding.

- **Who is in it.** The analytic N, and the N of each group or cell compared. Where N
  differs between analyses, each difference has a stated reason.
- **Description before inference.** For each variable an analysis rests on: its centre and
  spread (or counts with their shares for a categorical variable), and its range where the
  scale is bounded.
- **The estimate and its uncertainty.** A point estimate in a named unit, with a standard
  error or an interval. An interval names its level and how it was built (analytic,
  bootstrap, cluster-robust).
- **The test, if one is reported.** Its name, its statistic, its degrees of freedom and
  the p value, and the tail when the test is one-sided.
- **How many tests.** When a family of tests answers one question, the paper says how many
  there are and what correction was applied, or why none was.
- **What happened to missing data.** How much is missing on each variable an analysis
  uses, and what was done about it.
- **What ran it.** The software and version, and the package for any estimator that is not
  the package's default.

A result that did not reach significance carries the same items as one that did; its place
in the Results is set by `section-results.md`.

## 2. By analysis family

What a reviewer in information systems, computational social science or NLP looks for
beyond §1. The paper follows the venue's own reporting standard where it has one; this
table is the floor.

| Analysis | The report also carries |
|---|---|
| Comparison of groups (t, ANOVA, rank tests) | which variant was run (paired or independent, equal or unequal variances) and why; for more than two groups, which pairwise comparisons were made |
| Linear regression, panel and fixed-effects models | the estimating equation or a plain statement of it; every fixed effect named; the standard-error type and, for clustered errors, the level and the number of clusters; N and a fit statistic per model |
| Logit, probit and count models | the effect in a unit a reader can use (an odds or rate ratio, or a marginal effect beside the baseline rate), never the raw coefficient alone |
| Multilevel models | the levels and the number of units at each; the share of variance between units; which effects are random; how predictors were centred |
| Latent-variable models (factor analysis, SEM, PLS) | the estimator; loadings; reliability and discriminant-validity evidence; the fit indices together with the cutoff convention the paper follows and its source |
| Agreement between annotators or coders | the coefficient by name, the number of items and of raters, the categories, and agreement per category where categories differ in frequency |
| A classifier or a language model used as an instrument | precision and recall per class with the number of gold items in each, how the gold set was drawn, and an interval; the procedure is `<plugin>/rules/instrument-calibration.md` |
| Resampling (bootstrap, permutation) | what unit was resampled, how many times, and the seed |
| Repeated runs of a stochastic system | the number of runs or seeds and how their spread is shown |

A cutoff ("acceptable fit", "adequate agreement") is a convention with a source. The paper
names the source it follows; this file sets none.

## 3. Arithmetic a reader can redo

Printed statistics constrain each other. Where the page gives enough to recompute a value,
the recomputed value and the printed one must agree up to rounding. Each check has a
boundary; outside it the honest answer is "not computable from the page", never an
improvised calculation.

| Check | Needs | Not computable when |
|---|---|---|
| p from a test statistic | the test family (t, F, chi-square, z, r), the statistic, its df | the p value is adjusted, exact, bootstrap or permutation-based and the procedure's inputs are not printed |
| An estimate against its interval | the estimate and the interval | never: an estimate outside its own interval is an error. An interval that is not centred on the estimate is expected for a ratio, a bootstrap or a transformed interval |
| An interval against its standard error | the interval, its level and the SE | the reference distribution is not the normal and its df are not printed |
| p from estimate and standard error | the estimate, the SE, the reference distribution | the test is corrected (few clusters, small sample) and the correction's inputs are not printed |
| A share against its count | k, N and the printed percentage | never |
| N from df | the df and the named identity for that test (N − 1 for a one-sample or paired t; N₁ + N₂ − 2 for an equal-variance independent t) | the df are corrected or approximated (unequal variances, mixed models, multiple imputation); a chi-square df encodes the table's shape, not N |
| A mean of whole-number responses (GRIM) | an unweighted mean, the analytic N, the number of items averaged, the printed precision | the data are continuous, weighted, imputed or transformed, or the N for that item is not known |
| Stars against the estimate | the estimate, its SE and the table's star convention | the test is not the plain ratio of estimate to SE |

Four rules for reading a mismatch:
- A printed p that matches only the one-sided value is not an error and not a pass. The
  text must state the tail and the reason for it.
- A printed p larger than the recomputed one is what a correction for multiple tests
  produces. If it is a corrected value, the text says so beside it; if it is not, it is
  an error.
- A printed p that differs by one in its last place is what truncation produces. It is
  noted, not graded.
- A mismatch says that two printed values cannot both be right. It does not say which one
  is wrong. In one's own draft the answer comes from the output that produced the number,
  and the correction enters through the results index, not through the sentence. In a
  paper under review it is a question for the authors, quoted with both values.

## 4. The script

`python "<plugin>/scripts/check_stats.py" <draft file or folder>`
reads statistics written in the common inline forms and runs the first five checks of §3.
`--grim MEAN N [ITEMS]` runs the GRIM check on one mean. N from df and stars in tables are
checked by hand.

Its statuses: `consistent`; `inconsistent` (the run exits 1); `check` (a hand check, with
the reason); `format` (p printed as .000); `unpaired` (a statistic with no p after it). It
honours rounding on both sides, so it flags only values that no rounding can reconcile.

What it cannot see is most of what matters: statistics inside tables, values written in
another form, and every item of §1 and §2. A run that reads nothing is not a clean result,
and the script says so. Mark a line `stats: ignore` when its p value comes from a
procedure the script does not model, and check that line against the output instead.

## 5. What this unit does not judge

- Whether an analysis was planned. The rule on planned and found results is
  `<plugin>/rules/insight-card.md`, and an analysis
  outside a signed plan is handled by `<plugin>/rules/preregistration.md` §5.
- Whether an effect is "small" or "large". The magnitude sentence of `prose-positive.md` §1
  states the size in the paper's own units; borrowed size labels are not used.
- Whether the design identifies the effect. That is `<plugin>/shared/review-severity-and-paradigm.md` §2 and the
  venue's calibrated bar.

## 6. Audit items

Tagged as in `<plugin>/rules/severity-tags.md`.

- [inspection] Every analysis the argument rests on carries the items of §1; each absence
  is quoted with its location.
- [inspection] Each analysis carries its row of §2, or the venue's reporting standard
  where that asks for more.
- [inspection] `check_stats.py` was run on the draft; every `inconsistent` row is resolved
  at its source and every `check` row is answered in the text or marked with its reason.
- [inspection] The checks of §3 that the script does not run (N from df, stars in tables)
  were done by hand on the main results table.
- [attestation] Where the script read no statistics, the audit says so and names how the
  statistics were checked instead.
