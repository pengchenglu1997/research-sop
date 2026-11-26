# Preregistration: Hostile speech across three platforms and twelve regions

Registered: 2024-12-16, departmental study register, entry 2024-117. Data collection had not started
when this plan was registered; collection is scheduled to begin on 2025-01-06.

## Questions

1. How prevalent is hostile speech on Threadwick, Halloo and Kestrine, and does prevalence differ by
   language within each platform?
2. How do the twelve regions of the federation compare on a regional hostility index that pools the
   three platforms?
3. Is the regional hostility index associated with regional attitudes measured by the Regional
   Attitudes Monitor 2025?

## Data

- Threadwick: all public posts on the twelve regional boards, through the research endpoint.
- Halloo: posts from the research sample stream.
- Kestrine: the research comment feed, all public comments by accounts with a home region in the
  federation.
- Collection window: 2025-01-06 to 2025-05-04 (17 weeks), the same for all three platforms.
- Region: the account home region supplied by each platform.
- Regional Attitudes Monitor 2025 (fieldwork February to March 2025): survey-weighted regional means
  computed from the microdata.

## Exclusions

- Posts of fewer than three tokens.
- Posts by accounts whose home region is outside the federation.

No other exclusions.

## Measurement

- Hostile speech is labelled by Morrow-HS v2 (threshold 0.5) after language identification.
- Posts detected as code-switched are split at the switch points; each segment is labelled by the
  language head of its own language, and the post is hostile if any segment is hostile ("routed"
  labels). We will also keep the labels from the post-level language head ("plain" labels) and
  report both for the language comparison.
- Validation: a gold set of 1,200 posts drawn at random from the labelled corpus, stratified by
  platform and language in proportion to the corpus; two trained coders label each post without
  seeing model labels; disagreements are adjudicated by a third coder. A second gold set of 300
  code-switched posts is coded the same way to compare plain and routed labels. We report precision,
  recall and F1 against the adjudicated labels, and Cohen's kappa between the coders and between the
  model and the adjudicated labels.

## Index

Regional hostility index (RHI) for region r: hostile posts in r on all three platforms divided by all
posts in r on all three platforms, times 100.

## Analyses

- Q1: prevalence per platform; prevalence by language within each platform, plain and routed.
- Q2: RHI per region with ranks.
- Q3, confirmatory: Spearman correlation between RHI and the regional mean of out-group coldness
  (100 minus Monitor item A3, the warmth thermometer toward people from other regions), twelve
  regions, one-sided test of a positive association, alpha 0.05. No other Monitor item is used for a
  confirmatory test.

## Deviations

Any deviation from this plan will be reported in the paper with its reason.
