# Field note for brief b2 (worth judges only)

## What readers of this field already know

The brief sits in the study of platform governance and political communication, with methods
from computational social science. Readers of this field know the following, consistent with the
works in `refs/`.

- Labels on state-affiliated media lower the credibility people assign to labelled content in
  survey experiments, by modest amounts, and mostly among people who already distrust their
  government; many respondents do not notice the label at all (Achterberg and Solberg-Nwosu 2021).
  These are judgements and stated intentions, not behaviour.
- Field evidence on behaviour is thin. The field study held is a single-country before-after
  comparison without unlabelled state-affiliated accounts, confounded by a ranking change and a
  holiday, and unable to rule out effects from zero to about 20% (Hallqvist and Moreau-Ilunga 2022).
- Platform labels are defined by formal state control, and most state-funded or state-owned
  outlets in a twelve-country map carry no label; what audiences do in response to that partial
  coverage has not been studied (Osei-Brandvold 2024).
- Sampled research APIs return near-random samples within a day, but documented fractions can
  change without notice, counts depend on retrieval age, and deletions are not random; the field
  has no shared practice for adjusting such samples (Brannagan and Ferreira-Haukeland 2023).
- Comment sections under state-media videos are more polarized than under private news; comment
  classifiers vary in accuracy by language; a held study validates them per language as a
  matter of course, as in its authors' earlier work, and switching between an off-the-shelf, a fine-tuned and an LLM classifier
  changed the size of the estimated gap (9 to 14 points) but not its sign or the conclusion
  (Velde and Kashani 2023).
  Comments speak for commenters, a small and unusual part of the audience.

## Which questions readers care about, and why

- Whether labels change behaviour in the field, not only judgements in surveys: platforms and
  regulators are adopting labels on the strength of survey evidence.
- Side effects of labelling: where attention goes when it leaves a labelled outlet, whether
  unlabelled content gains an unearned appearance of independence, and whether labels shift the
  tone of discussion.
- Coverage and equity of labelling policy: which outlets and which countries get labels, and what
  a policy that covers some countries and some forms of state control does to the information
  environment of the rest.
- Who decides: platform policy teams decide which outlets and countries are labelled, and
  regulators in several jurisdictions are writing rules on labelling; findings matter to them when
  they bear on a choice they face (extend, restrict, redesign).

A contribution counts with this readership when it answers one of these questions with a finding
that could have come out otherwise.

## Basic knowledge of the neighbouring fields the brief touches

Survey methodology (sampling).

- A sample drawn with known, unequal inclusion probabilities is analysed with design-based
  estimators: weighting each unit by the inverse of its inclusion probability (Horvitz-Thompson),
  stratified estimation, post-stratification. These are standard textbook practice in survey
  and official statistics (Lindqvist-Barros 2019).
- Within a stratum sampled at a single fraction, a share or ratio is estimated without knowing
  the fraction; totals are not.
- Weighting corrects only for known probabilities. Undocumented changes of fraction or
  outcome-related missingness (deletion) are not removed by weighting.
- A large sample does not make a non-probability or biased sample representative, and the
  variance of an estimate depends on the design, not only on the count of units.

Statistics and econometrics (difference-in-differences).

- When a treatment is assigned to groups, the effective amount of information about its effect
  is set by the number of groups and their over-time variation, not by the number of
  observations within groups (Rautenbach and Achebe-Torvik 2020).
- With few treated clusters, cluster-robust standard errors over-reject; randomization
  inference and the wild cluster bootstrap are the routine remedies.
- Parallel trends is an assumption; pre-period event-study estimates check it only before
  treatment. It is most at risk when treated groups were chosen for a reason that affects the
  outcome, such as an upcoming election, and a comparison with untreated groups that had the same
  event is the usual check.
