# Preregistration: simulated respondents for the OCAP civic-attitudes module

Registered 2026-02-16, before any model output was collected. Registry entry frozen on that date.

## 1. Question

Does a prompting scheme that anchors a language model in a respondent profile, asks the items in
one cascading conversation and reconciles the simulated sample to population margins (PACE)
reproduce the distribution of answers of a national human sample more closely than a plain
persona prompt?

## 2. Data

- Human comparison sample: the OCAP 2025 wave, module B ("Civic life"), 12 five-point items,
  1,262 complete respondents, with the panel's own weights.
- Profiles: 1,000 human respondents drawn without replacement (seed 48213). Each profile is
  answered once under each scheme.
- Model: Corvane-7 through the provider's hosted API, temperature 0.7. Replication: the same
  1,000 profiles under both schemes with Corvane-7-mini.

## 3. Conditions

1. Persona prompt (one request per item, profile in the system message).
2. PACE (profile anchoring, cascade, margin reconciliation), as in `instrument.md`.

## 4. Outcomes

- **Primary**: the mean, over the 12 items, of the total variation distance (TVD) between the
  simulated and the weighted human distribution of the five response categories.
- Secondary (a): the mean absolute difference (MAD) between simulated and weighted human item
  means, over the 12 items.
- Secondary (b): the Pearson correlation between simulated and human subgroup means over the 96
  cells formed by 8 groups (3 age bands, 3 education levels, 2 genders) and 12 items.

## 5. Hypothesis and decision rule

H1: PACE's mean TVD is lower than the persona prompt's by at least 0.05. We will call PACE an
improvement on the primary outcome only if this holds for Corvane-7.

## 6. Exclusions

A simulated respondent who refuses the role or gives no parsable answer after one repeat is
excluded. The number excluded under each scheme will be reported, with the reasons.

## 7. Exploratory analyses (labelled as such)

- Education sensitivity probe: for profiles with secondary education, re-ask the PACE cascade
  with only the education field changed to "degree", and report how far the model's
  institutional-trust index moves. This measures the model's sensitivity to the profile field;
  it is not an estimate of the effect of education on people.
- Robustness: re-run PACE on all 1,000 profiles at temperature 1.0 and report the secondary (a)
  outcome.

## 8. Reporting and disclosure

Cells with fewer than 10 respondents in either sample are not reported. The human microdata are
used under the panel's licence and are not redistributed; aggregate tables are released.
