# Preregistration: frame exposure and immigration attitudes

Registered: 2025-12-08, department study register, entry 2025-31. Registered before any article
was collected and before wave 1 of the panel was fielded (wave 1 field dates: 2026-01-12 to
2026-01-25).

## Question

Is exposure to particular frames in the immigration coverage people actually read associated with
change in their immigration attitudes over six months?

## Hypotheses

- H1. A higher share of security-framed articles among those a respondent reads is associated with
  a more restrictive attitude in wave 2, controlling for the wave-1 attitude.
- H2. A higher share of humanitarian-framed articles among those a respondent reads is associated
  with a less restrictive attitude in wave 2, controlling for the wave-1 attitude.

## Data

- Articles: immigration articles of twelve national and regional outlets, published 2026-01-01 to
  2026-06-30, retrieved monthly through the Archivale research interface.
- Frames: one primary frame per article (economic, security, humanitarian, legal-procedural,
  cultural), assigned by a hosted language model with the codebook's prompt.
- Panel: the Lantern Panel, wave 1 (January 2026) and wave 2 (July 2026), with monthly reading
  diaries in between in which respondents mark the listed articles they read.

## Validation of the frame labels

Two trained coders label a gold set of 240 articles (20 per outlet, drawn at random within outlet).
The model's labels are used only if their chance-corrected agreement with the adjudicated human
labels is at least .80.

## Exclusions

Respondents who complete wave 2 and report fewer than three coded articles across the diaries are
excluded. No other exclusions.

## Analysis

- Exposure: for each respondent, the share of their reported articles in each frame, in units of
  10 percentage points; the cultural frame is the reference category.
- Model: OLS of the wave-2 restrictive attitude index (five items, 1 to 7) on the four exposure
  shares, the wave-1 index, year of birth, education, party identification and the number of articles
  reported.
- Inference: standard errors clustered by the respondent's main outlet (the outlet from which they
  report most articles). Two-sided tests at alpha = .05; H1 and H2 are each tested once.

## What is not planned

No subgroup analyses are planned. Any further analysis will be reported as not preregistered.
