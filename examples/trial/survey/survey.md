# LLM labels as regression variables: the error is large enough to flip conclusions, and the fixes all need some human labels

Small survey, 6 works, English, 2023–2025. Date of search: 2026-11-24. Status: **DRAFT** (brief drafted by the agent, not frozen by the researcher; see "Search account").

## Abstract

Six works were opened and read. They agree that using LLM labels directly in a regression gives biased estimates and invalid confidence intervals, even when label accuracy looks high. One replication study reports wrong conclusions in about 31% of tested hypotheses for state-of-the-art LLMs. Two correction families appear: (1) estimators that combine many LLM labels with a smaller human-labeled set (DSL, PPI) and (2) econometric bias corrections for generated variables. Both rest on a human-labeled sample. The one head-to-head benchmark found DSL often beat PPI on bias but with less consistent results. No included work gives a single "typical bias" number that transfers across tasks.

## Introduction: the brief (DRAFT)

- **Topic:** LLM-generated labels (classification of text) used as outcome or regressor variables in social-science regressions.
- **Angle:** the error is task-dependent and not captured by accuracy; correction methods need a gold-standard sample.
- **Reader:** a social scientist deciding whether and how to use LLM labels.
- **RQ1.** How large are the errors when LLM labels enter regressions?
- **RQ2.** Which correction methods exist, and how do they compare?

## Search account

- Tool: web search (3 queries, 2026-11-24), then page opening of each kept work (arXiv abstract page plus HTML full text where available) by page-reading agents. No PDFs were saved.
- Queries: design-based supervised learning / LLM annotations / regression bias; LLM hacking annotation risks; prediction-powered inference / LLM annotations / downstream regression.
- Inclusion: English, 2023–2025, concerns error in model-generated labels or variables used in downstream inference. Capped at 6 works.
- Only the measurement-and-method standpoint and the proponents of corrections were searched in depth. No sceptic-of-correction, practice/regulation, or non-English search was run. Perspectives ran in-session, memory inherited; not in separate headless agents.
- Pages longer than ~39k characters were only partly read verbatim by the reader. Every figure below is from verbatim-read text; figures that came only from a model-written summary of the page were left out.
- Search results also listed arXiv items with IDs dated 2026 and a 2026 guide; they fall outside the 2023–2025 window and were not used.

## Evidence kinds

| Kind | Works | Trusted for | Not for |
|---|---|---|---|
| Simulation / theory | Egami et al.; Battaglia et al.; Angelopoulos et al. | Whether an estimator is valid under stated assumptions | How big the error is in real tasks |
| Replication across real tasks | Baumann et al.; Pangakis et al. | Spread of error across real annotation tasks | Causal claims about why |
| Benchmark | de Pieuchon et al. | Relative performance of two methods on four datasets | Other languages, text lengths, non-binary outcomes |

## Map of the field

Two groups, defined by the question a work answers.

- **A. Size of error** (how wrong are LLM labels or conclusions built on them): Pangakis et al.; Baumann et al.; the problem statements of Egami et al. and Battaglia et al.
- **B. Correction** (how to get valid inference despite error): Egami et al. (DSL); Angelopoulos et al. (PPI); Battaglia et al. (bias correction, joint estimation); de Pieuchon et al. (comparison); Baumann et al. (tests corrections too).

A work may sit in both (Egami, Baumann). That overlap is a link between the groups, not a fault: every correction is justified by an error claim.

## A. How large are the errors

**Label level.** Pangakis et al. replicated 27 annotation tasks from 11 social-science datasets with GPT-4 and report "a median accuracy of 0.850 and a median F1 of 0.707" (Sec. 1). They also state that "LLM performance varied substantially across tasks within a single dataset" (Sec. 3) and that "nine of the 27 tasks had either precision or recall below 0.5" (Sec. 1). Label quality is therefore uneven even inside one dataset. [1]

**Inference level.** Moving from labels to regression results is where the harm is measured. Baumann et al. replicated 37 annotation tasks from 21 published studies with 18 models and 13 million labels, testing 2,361 hypotheses. Their v2 abstract states: "We find incorrect conclusions in approximately 31% of hypotheses for state-of-the-art LLMs, and in half the hypotheses for smaller language models." [2] The only simulated figure in the group comes from Egami et al.: "even with surrogate accuracy of 90%, the bias is substantial and the coverage of a 95% confidence interval is only 40% in downstream regression" (Sec. 1). This is a simulated example, not a measured rate in real data. [3] Battaglia et al. state in their abstract that "naively treating AI/ML-generated variables as 'data' leads to biased estimates and invalid inference." [4]

**Reading across the group.** The two real-task replications use different units (task accuracy vs. hypothesis outcome) and cannot be added up. The works agree on direction: high accuracy does not make a downstream regression safe. Pangakis et al.'s spread of task accuracy is consistent with Baumann et al.'s ~31% rate, but neither study tests that link directly. Treat it as a reading, not a finding.

## B. Correction methods

| Method | Work | Needs | Stated condition |
|---|---|---|---|
| Design-based supervised learning (DSL) | Egami et al. [3] | Small gold-standard sample drawn with known probability | "the sampling probability for gold-standard labeling is known and bounded away from zero" (Sec. 2, Assumption 1) |
| Prediction-powered inference (PPI) | Angelopoulos et al. [5] | Small gold-standard set, large predicted set (N≫n) | i.i.d. samples from one distribution (Sec. 1.2), extended to distribution shift in Sec. 4.2 per the text; no assumptions on the ML model (abstract) |
| Bias correction and joint estimation | Battaglia et al. [4] | Not stated in the abstract (full text not opened) | not reported |
| Human annotation as protection | Baumann et al. [2] | Human labels | "human annotations provide crucial protection against false positives" (v2 abstract) |

Egami et al. claim the DSL estimator "is consistent and asymptotically normal, and its corresponding confidence interval is valid, without any further modeling assumptions even when the surrogates are arbitrarily biased" (Sec. 1). [3] PPI's key idea is "to use the gold-standard dataset to quantify how the prediction errors affect the imputed estimate" and adjust the confidence set (Sec. 1.1); its theory covers estimands including "linear and logistic regression coefficients" (Sec. 2). [5] Both therefore share one design: a small human sample measures the LLM's error and the estimate is adjusted. Battaglia et al. propose two methods: "(1) an explicit bias correction with bias-corrected confidence intervals, and (2) joint estimation of the regression parameters and latent variables" (abstract only; this work was read at abstract level, so nothing about its conditions or performance is claimed here). [4]

**Comparison.** de Pieuchon et al. benchmark PPI and DSL on four datasets with four annotation procedures. They find "although both achieve low bias with large datasets, DSL often outperforms PPI on bias reduction and empirical efficiency, but its performance is less consistent across datasets" (abstract). Their stated limits: two methods only, binary outcomes, and four short-text datasets in English or German (Limitations). [6]

## Discussion: a conflict and what would settle it

**Do corrections work?** Baumann et al.'s two versions disagree. The v1 abstract says correction techniques "are largely ineffective in reducing LLM hacking risk, as they heavily trade off Type I vs. Type II errors"; the v2 abstract says "Common regression estimator correction techniques can restore valid inference but trade off Type I vs. Type II errors." [2] Both versions say there is a trade-off; they differ on the verdict. The reader saw only the abstracts verbatim; the per-method numbers behind the trade-off were not read verbatim and are not reported. Explanation by setting is not possible from what was read. A deciding comparison: run DSL, PPI and the Battaglia et al. correction on Baumann et al.'s 2,361 hypotheses with the same gold-standard sample sizes, and report Type I and Type II rates at each size.

**What the group does not say.** Pangakis et al. recommend that "researchers validate the performance of LLMs on a task-by-task basis" (Sec. 5). [1] Every correction in group B also needs human labels. The works therefore converge on one message: LLM labels cannot replace human labels for inference; they can reduce how many are needed.

## Open questions

1. No included work measures correction methods on regressions where the LLM label is a *predictor* rather than an outcome using real, non-simulated tasks; Egami et al. and Battaglia et al. cover the theory, de Pieuchon et al. test binary outcomes only. Whether results carry over is unknown. (Absence claim limited to this 6-work corpus and three searches.)
2. No included work reports how many gold-standard labels are enough across task types; the benchmark varied label counts on four datasets only.
3. Non-English and long-text settings are untested in the included benchmark.
4. The v1/v2 disagreement on whether corrections work in Baumann et al. is unresolved here.

## Conclusion

- **RQ1 (size of error):** Large and task-dependent. Median label accuracy 0.850 (but F1 0.707, with some tasks below 0.5 precision or recall) [1]; wrong conclusions in about 31% of hypotheses for state-of-the-art models [2]; simulated 40% coverage of a nominal 95% interval at 90% accuracy [3]. Confidence: moderate on direction, low on any transferable magnitude.
- **RQ2 (corrections):** DSL, PPI and the Battaglia et al. bias correction / joint estimation exist; DSL and PPI are the two compared directly. All need human labels. Which works best is partial: one benchmark favours DSL on bias with less consistency [6], and one replication study is ambiguous on how far corrections help [2].

## Limits of this survey

Six works is a floor, not a map. Some works (Baumann, DSL, PPI) were only partly read verbatim, and statements here are restricted to the read parts. Venue status: Egami et al. is NeurIPS 2023 per its arXiv comments; de Pieuchon et al. is marked "to appear" at EMNLP 2025 in arXiv comments, not otherwise confirmed; the others were seen as arXiv preprints only. The checks in the skill's checks unit were applied by the author of the draft, not by an independent reader.

## References

1. Pangakis, N., Wolken, S., Fasching, N. (2023). Automated Annotation with Generative AI Requires Validation. arXiv:2306.00176.
2. Baumann, J., Röttger, P., Urman, A., Wendsjö, A., Plaza-del-Arco, F. M., Gruber, J. B., Hovy, D. (2025). Large Language Model Hacking: Quantifying the Hidden Risks of Using LLMs for Text Annotation. arXiv:2509.08825 (v2).
3. Egami, N., Hinck, M., Stewart, B. M., Wei, H. (2023). Using Imperfect Surrogates for Downstream Inference: Design-based Supervised Learning for Social Science Applications of Large Language Models. NeurIPS 2023. arXiv:2306.04746.
4. Battaglia, L., Christensen, T., Hansen, S., Sacher, S. (2024, rev. 2025). Inference for Regression with Variables Generated by AI or Machine Learning. arXiv:2402.15585 (abstract page only).
5. Angelopoulos, A. N., Bates, S., Fannjiang, C., Jordan, M. I., Zrnic, T. (2023). Prediction-Powered Inference. arXiv:2301.09633.
6. de Pieuchon, N. A., Daoud, A., Jerzak, C. T., Johansson, M., Johansson, R. (2025). Benchmarking Debiasing Methods for LLM-based Parameter Estimates. arXiv:2506.09627 (EMNLP 2025, per arXiv comments).
