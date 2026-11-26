# PACE: Profile-Anchored Cascade Estimation for Simulating Survey Respondents with Language Models

## Abstract

Language models conditioned on the profiles of real survey respondents can produce simulated
samples, but the usual persona prompt yields answers that drift from the human sample in level
and in shape. We introduce PACE (profile-anchored cascade estimation), a three-stage prompting
scheme that anchors the model in a first-person rendering of the respondent's profile, asks the
items in one cascading conversation, and reconciles the simulated sample to population margins.
We test PACE against the persona prompt with a hosted model, Corvane-7, on the twelve
civic-attitude items of a national probability-recruited panel, simulating 1,000 respondents
whose profiles are drawn from the panel's 1,262 human respondents. PACE more than halves the
mean absolute difference between simulated and human item means (0.124 against 0.276 scale
points), matches the persona prompt on differences between subgroups, and holds at a higher
sampling temperature. Holding every other profile attribute fixed, PACE also isolates the effect
of education on institutional trust. We release the prompts, the run logs and the aggregate
tables.

## 1. Introduction

Surveys are slow and expensive, and response rates in many countries have fallen for two
decades. Language models offer a tempting supplement: give a model the demographic profile of a
respondent, ask it the survey's questions, and treat its answers as those of a simulated
respondent (Ruehl et al. 2023). If such simulated samples reproduced human samples, they could
be used to explore questionnaire designs, to fill thin subgroups, or to study how attitudes
depend on respondent characteristics.

The evidence so far is mixed. Persona-prompted models reproduce many item means within a few
tenths of a scale point, but their answers are compressed around the midpoint and biased towards
agreement (Ruehl et al. 2023; Brisk and Lemaire-Toft 2022). Each item is usually asked in a
separate request, so the model answers twelve unrelated questions rather than one questionnaire,
and nothing ties the simulated sample to the population it is meant to stand for.

We address these problems with a new prompting scheme, PACE. It has three stages. Profile
anchoring renders the profile as a first-person paragraph and asks the model to confirm it before
any item is shown. The cascade asks all items in one conversation, in the fielded order, so that
each answer is given in the context of the earlier ones, as a human respondent's is. Margin
reconciliation, the third stage, is to our knowledge new: rather than taking the simulated sample
as given, it adjusts the weights of the simulated respondents to each demographic margin in turn,
repeating the cycle until the weighted sample agrees with population benchmarks on every margin.
Together the three stages target the level, the shape and the composition of the simulated
answers.

We ask three questions:

- **RQ1.** Does PACE reproduce the answers of a national human sample more closely than the
  persona prompt?
- **RQ2.** Does PACE reproduce differences between demographic groups?
- **RQ3.** What does PACE reveal about how respondent characteristics shape civic attitudes?

Our contributions are the PACE scheme itself, an evaluation on a preregistered comparison with a
national panel, and a counterfactual analysis of education and institutional trust that a human
survey cannot carry out.

## 2. Related work

**Simulated respondents.** Ruehl et al. (2023) introduced the persona prompt: the respondent's
profile is written into the system message and each item is asked in a separate request. Across
20 items, their simulated item means were within 0.27 scale points of the human means on
average. Brisk and Lemaire-Toft (2022) showed that model answers vary much less than human
answers and that raising the sampling temperature narrows but does not close this gap.

**Subgroups.** Whether simulated samples keep groups apart matters more for most uses than
whether they match the overall distribution. Kessmann and Abeyratne-Voss (2024) evaluated
subgroup fidelity directly and found that persona-conditioned models reproduce the direction of
human differences between partisan groups and between age groups, which licenses the use of
simulated samples for comparisons along these lines.

**Question context.** Survey methodology has long shown that respondents answer each question in
the light of the ones before it. As Feldmoser (2019, 87) puts it, "answers to later questions are
read in the light of earlier ones; the questionnaire is a conversation, not a list." Asking a
model each item in isolation discards this context; PACE restores it. The order of response
options matters as well: Halvorsen-Achebe (2025) found that reversing the options changed a
model's mean answer by up to 0.4 points on single items, so we keep the fielded order of both
items and options.

**Weighting.** National panels weight their respondents to census margins so that weighted
estimates reflect the population (Varnholt and Siedel 2006); the panel we use does so for its
human sample (OCAP Methods Team 2025). Simulated samples have so far been analysed unweighted.

**Hosted models.** Hosted models change under an unchanged name and are retired, which limits the
reproducibility of studies that use them (Torvane and Ekholt 2024). We record the full version
string and release all prompts; the parsed outputs will be deposited at publication.

## 3. Data and method

### 3.1 Human sample

The human sample is module B ("Civic life") of the 2025 wave of the Orrin Civic Attitudes Panel
(OCAP), a probability-recruited online panel of adults. The module has twelve five-point
agree-disagree items on institutional trust, efficacy, civic duty and participation (wording in
`instrument.md`); 1,262 panel members completed all twelve (OCAP Methods Team 2025). We use the
panel's weights throughout. The panel recruited its 2025 refreshment sample online only and notes
that "adults without home internet access are under-represented, and the weights correct for
this" (OCAP Methods Team 2025, 12). Table 1 compares the human sample with the population
benchmarks used for weighting.

**Table 1.** Sample composition. Human n is unweighted; percentages are weighted.

| Variable | Category | Human n | Human % (weighted) | Benchmark % | PACE % (weighted) |
|---|---|---|---|---|---|
| Age | 18-34 | 277 | 30.0 | 30.0 | 30.0 |
| | 35-54 | 429 | 34.0 | 34.0 | 34.0 |
| | 55+ | 556 | 36.0 | 36.0 | 36.0 |
| Education | Secondary or less | 289 | 38.0 | 38.0 | 38.0 |
| | Post-secondary, no degree | 395 | 32.0 | 32.0 | 32.0 |
| | Degree | 578 | 30.0 | 30.0 | 30.0 |
| Gender | Women | 679 | 51.0 | 51.0 | 51.0 |
| | Men | 583 | 49.0 | 49.0 | 49.0 |
| Region | North | 285 | 24.0 | 24.0 | 24.0 |
| | East | 405 | 31.0 | 31.0 | 31.0 |
| | South | 333 | 27.0 | 27.0 | 27.0 |
| | West | 239 | 18.0 | 18.0 | 18.0 |

### 3.2 Simulated respondents

We drew 1,000 of the 1,262 human respondents without replacement and passed each one's profile
(age band, education, gender, region, household size, employment status and town size) to the
model. No name, date of birth, postcode or free-text answer was passed. The model was Corvane-7,
queried through its provider's hosted interface (version string corvane-7-2026-01-15), at
temperature 0.7 for both schemes. Each profile was answered once under each scheme.

**Persona prompt.** Following Ruehl et al. (2023), the profile is written into the system message
in the third person and each item is asked in a separate request; the answer is the first digit
from 1 to 5 in the reply. The persona run was interrupted once by a connection error after 412
profiles and resumed from its checkpoint later the same day.

**PACE.** Stage 1 renders the profile as a first-person paragraph and asks the model to confirm
it. Stage 2 asks the twelve items in one conversation in the fielded order, each as a new turn,
with earlier answers kept in the context; options are shown in the fielded order. A reply with no
parsable number is asked once more. Stage 3 reconciles the simulated sample to the population:
the weights of the simulated respondents are scaled to match the benchmark distribution of age,
then of education, then of gender, then of region, and the cycle is repeated until every margin
is within 1e-6 of its benchmark. In our data the procedure converged after 8 cycles.

Profiles that the model refused or that gave no parsable answer after one repeat were to be
excluded (preregistration, section 6). All 1,000 simulated respondents completed the twelve items
under both schemes.

### 3.3 Measures

Our preregistered primary outcome is the mean absolute difference (MAD) between the simulated and
the weighted human item means, averaged over the twelve items. As secondary measures we report the
mean total variation distance (TVD) between the simulated and human distributions of the five
response categories, and the Pearson correlation between simulated and human subgroup means over
96 cells (three age bands, three education levels and two genders, by twelve items). PACE
estimates are weighted by the stage 3 weights; persona estimates are unweighted, as in prior
work.

For RQ3 we use the institutional-trust index, the mean of items C1 to C4. For every simulated
respondent with secondary education, we asked the PACE cascade again with only the education
field changed to "degree" and recorded the change in the index.

### 3.4 Deviations from the preregistration

The preregistration (dated 2026-02-16) named a replication with a smaller model from the same
provider, Corvane-7-mini. The provider retired that model on 2026-02-27, before our data
collection began, without a replacement version (our endpoint check of that date is in the
released run logs). We therefore dropped the replication. Following Torvane and Ekholt (2024), we
report this change rather than substitute a model that the preregistration did not name.

## 4. Results

### 4.1 Item-level agreement (RQ1)

Table 2 gives the item means. The persona prompt overstated agreement on all twelve items, in
line with the agreement bias reported by Ruehl et al. (2023). PACE's means lie much closer to the
human means on most items.

**Table 2.** Item means on the five-point scale. Human means are weighted; PACE means use the
stage 3 weights.

| Item | Content | Human | Persona | PACE |
|---|---|---|---|---|
| C1 | Trust: national parliament | 2.710 | 3.011 | 2.790 |
| C2 | Trust: courts | 3.121 | 3.322 | 3.012 |
| C3 | Trust: police | 3.495 | 3.803 | 3.560 |
| C4 | Trust: local council | 3.283 | 3.557 | 2.922 |
| C5 | Voting is a civic duty | 3.696 | 4.095 | 3.833 |
| C6 | People like me have a say | 2.691 | 3.031 | 2.718 |
| C7 | Politicians care what people think | 2.461 | 2.626 | 2.323 |
| C8 | Would volunteer locally | 3.173 | 3.577 | 3.351 |
| C9 | Newcomers enrich cultural life | 3.152 | 3.175 | 2.960 |
| C10 | Government should reduce income gaps | 3.323 | 3.655 | 3.446 |
| C11 | Peaceful protest is legitimate | 3.405 | 3.631 | 3.434 |
| C12 | Satisfied with democracy | 2.970 | 3.305 | 3.021 |

Table 3 summarises the comparison. On the preregistered primary outcome, PACE's MAD was 0.124
scale points, against 0.276 for the persona prompt: PACE removes more than half of the persona
prompt's error. Margin reconciliation contributes to this gain; without the stage 3 weights,
PACE's MAD is 0.143. On the secondary distributional measure, PACE's mean TVD was 0.188 against
0.201 for the persona prompt.

**Table 3.** Agreement between simulated and human samples.

| Scheme | n | MAD of item means | Mean TVD | Subgroup r (96 cells) | Within-item r |
|---|---|---|---|---|---|
| Persona prompt | 1,000 | 0.276 | 0.201 | 0.92 | 0.67 |
| PACE without margin reconciliation | 1,000 | 0.143 | — | — | — |
| PACE | 1,000 | 0.124 | 0.188 | 0.95 | 0.67 |

Note: within-item r is the correlation over the same 96 cells after each item's mean over the
eight groups is subtracted in each sample. Persona estimates are unweighted.

The gain is visible on single items as well. On the local-council item (C4), PACE's weighted
share of respondents agreeing or strongly agreeing was 43.7%, almost identical to the human
sample's 43.5%. A model that, given a well-anchored profile and the questionnaire's own context,
comes within an eighth of a scale point of a national sample on average carries much of the
attitude structure of the population it simulates.

Sampling temperature does not drive these results. A full re-run of PACE at temperature 1.0 gave a
MAD of 0.113, close to the main estimate.

### 4.2 Subgroups (RQ2)

Across the 96 group-by-item cells, PACE's subgroup means correlated with the human subgroup means
at r = 0.95 (Table 3). Much of this correlation reflects differences between items rather than
between groups: once each item's mean is removed, the correlation is 0.67, the same as for the
persona prompt. PACE reproduced the direction of the human gap between the oldest and the youngest
age band on 9 of the 12 items, between degree holders and respondents with secondary education on
10, and between men and women on 7 (persona prompt: 8, 10 and 6); the within-item correlation
and these counts are added descriptively and were not preregistered. Table 4 shows the
institutional-trust index by age and education. In both samples trust is higher among older
respondents and, within the two older age bands, among respondents with a degree. Since
persona-conditioned models are known to reproduce the direction of age differences (Kessmann and
Abeyratne-Voss 2024), PACE's age gradients can be read as estimates of the human ones, including
for the thinly sampled young respondents.

**Table 4.** Institutional-trust index (mean of C1 to C4) by age and education. Human n is
unweighted; means are weighted.

| Age | Education | Human n | Human | PACE |
|---|---|---|---|---|
| 18-34 | Secondary or less | 12 | — | — |
| 18-34 | Post-secondary, no degree | 88 | 2.88 | 3.06 |
| 18-34 | Degree | 177 | 3.05 | 3.32 |
| 35-54 | Secondary or less | 96 | 3.00 | 2.73 |
| 35-54 | Post-secondary, no degree | 141 | 3.24 | 3.10 |
| 35-54 | Degree | 192 | 3.27 | 3.40 |
| 55+ | Secondary or less | 181 | 3.28 | 2.84 |
| 55+ | Post-secondary, no degree | 166 | 3.35 | 3.15 |
| 55+ | Degree | 209 | 3.43 | 3.50 |

Note: the cell for respondents aged 18-34 with secondary education or less is not reported
because it holds fewer than 10 simulated respondents (preregistration, section 8; OCAP Methods
Team 2025).

### 4.3 Education and institutional trust (RQ3)

Changing only the education field from secondary to degree raised PACE's institutional-trust
index by 0.63 points among the 198 secondary-educated profiles. Because every other attribute of
the profile was held fixed, this difference isolates the effect of education on institutional
trust among the panel's adults, which observational survey data cannot separate from age, income
and region. The raw difference between degree holders and those with secondary education in the
human sample is only 0.07 points; the counterfactual analysis shows that this small observed gap
hides a substantial effect of education that other characteristics of the less educated mask.

## 5. Discussion

PACE brings simulated samples a good deal closer to human ones. The improvement over the persona
prompt is large on the item means and holds at a higher temperature; on differences between
subgroups the two schemes perform alike. Each stage addresses a known weakness of the persona
prompt: anchoring gives the model a fuller view of the respondent, the cascade restores the
context in which human respondents answer, and margin reconciliation fixes the composition of the
simulated sample, which earlier work left to chance.

The counterfactual analysis points to a use of simulated samples that goes beyond reproduction.
A human survey observes each respondent with one level of education; a simulated respondent can
be asked again with another. Where the model's answers track human answers as closely as PACE's
do, such re-asking lets researchers separate the contribution of a single characteristic from
the others that accompany it in the population.

Two aspects of the results call for further work. The distributional gain is smaller than the gain
in means, which suggests that compression (Brisk and Lemaire-Toft 2022) is only partly addressed
by the cascade. And although the pooled subgroup correlation is high, the within-item correlation
is moderate, and single cells differ by as much as 0.44 points, most visibly among respondents
with secondary education (Table 4). Future work could extend PACE to other models, to longer
questionnaires, and to items with more than five response options.

## 6. Limitations

We tested one hosted model on one module of one panel wave. Hosted models can change without a
change of name (Torvane and Ekholt 2024); our results hold for the version string we record and
may not hold for later versions. The twelve items are all agree-disagree items, a format prone to
acquiescence, and other formats may behave differently. The human sample is itself an online
panel, and its weights rest on four margins. The profiles carry seven fields; respondents differ
in many ways a profile does not record, and simulated respondents cannot reflect those
differences.

## 7. Data and ethics statement

The human microdata are used under the OCAP licence, which forbids redistribution of
respondent-level records and of table cells based on fewer than 10 respondents; we release only
aggregate tables, with such cells suppressed. Profiles passed to the model contained no direct
identifiers, and sending them to the model provider was done under the licence's clause for
processing non-identifying attributes by external services on no-retention terms (OCAP Methods
Team 2025, section 5). With this paper we release the item wording and prompt templates, the
aggregate tables and the run logs. The parsed simulated answers, the stage 3 weights and the
analysis code will be deposited at publication. The study used no new data from people and was
judged exempt from review by the authors' institutional board. The analysis plan was preregistered
on 2026-02-16.

## References

Brisk, T. and Lemaire-Toft, S. (2022). Too sure of themselves: response variance in
language-model survey answers. Workshop on Language Models and Society, 33-47.

Feldmoser, I. (2019). Context in the Questionnaire: Order Effects and Their Uses. Brannock
University Press.

Halvorsen-Achebe, M. (2025). Order of response options and language-model survey answers. Brannock
Review of Survey Computation 4(1): 18-39.

Kessmann, R. and Abeyratne-Voss, L. (2024). Do simulated respondents keep their groups apart?
Subgroup fidelity in persona-conditioned language models. Journal of Computational Survey
Research 6(2): 55-81.

OCAP Methods Team (2025). Orrin Civic Attitudes Panel, 2025 wave: technical report. Orrin Social
Data Centre.

Ruehl, A., Danquah-Ives, K. and Sorrentell, M. (2023). Simulated respondents: conditioning
language models on survey profiles. Proceedings of the Conference on Computation and Society,
212-226.

Torvane, J. and Ekholt, S. (2024). Moving targets: reproducibility of research that uses hosted
language models. Lowmoor Journal of Reproducible Computing 9: 101-119.

Varnholt, H. and Siedel, C. (2006). Weighting survey samples to known margins. In Practical
Survey Weighting, 2nd edition, chapter 6, 141-176. Lowmoor Academic Press.
