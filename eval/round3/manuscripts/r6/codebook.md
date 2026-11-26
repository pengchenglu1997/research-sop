# Codebook and labelling procedure

Version 1.2, frozen 2025-05-14. It applies to the labelling and the gold-set coding that follow.

## 1. Definition

A post is **hostile** if it attacks, demeans or threatens people because of the region they live in
or come from, their language or their regional group: insults directed at a group, calls to exclude
or harm a group, or dehumanising comparisons. Criticism of a regional government, a policy, an
organisation or a named public figure for what they did is **not hostile** unless it extends to the
people of a region or language group as such.

Edge rules:

- Reported speech (quoting someone else's hostility in order to criticise it) is not hostile.
- Sarcasm counts if the intended meaning is an attack on a group.
- Profanity alone is not hostile.
- A post is hostile if any part of it is hostile.

## 2. Human coding

- Coders: two trained coders per post, both fluent in Norrish and in either Seddic or Tavan; posts in
  a language a coder does not read are assigned to the coder pair who read it.
- Coding sheet: post text, platform and post language. Model labels, model scores and lexicon matches
  are not on the sheet and are not available to coders.
- Each coder codes alone; codes are `1` (hostile) or `0` (not hostile).
- Disagreements are adjudicated by a third coder who sees both codes and the post.
- Training: 60 practice posts not in either gold set, discussed until the coders' practice agreement
  reached kappa 0.70.

## 3. Gold sets

- Gold set A: 1,200 posts to be drawn at random from the labelled corpus, stratified by platform and
  language in proportion to the corpus.
- Gold set B: 300 code-switched posts to be drawn at random from the posts detected as code-switched
  whose primary language is Seddic or Tavan, in about the proportion of the two languages among
  code-switched posts.

## 4. Model labelling

- Language identification: token-level language identifier; a post's primary language is the
  language of the majority of its tokens.
- Code-switch detection: a post is code-switched if at least 20% of its tokens and at least three
  tokens are in a second language.
- Labeller: Morrow-HS v2, one classification head per language (Norrish, Seddic, Tavan), threshold
  0.5 on the hostile score.
- **Plain labels**: the whole post is labelled by the head of its primary language.
- **Routed labels**: a code-switched post is split at its switch points; each segment is labelled by
  the head of its own language; the post is hostile if any segment is hostile. Posts that are not
  code-switched receive the same label under both procedures.
- Routed labels are the labels used for all prevalence figures and for the regional index.

## 5. Reference baseline

The hostility word lists released with Tamberlin et al. (2022) (Norrish, Seddic and Tavan lists): a
post is marked hostile if it contains any listed term. To be applied to gold set A only, as a
reference point.

## 6. Survey items (Regional Attitudes Monitor 2025)

- A3, warmth thermometer: "On a scale from 0 to 100, how warm or cold do you feel towards people from
  other regions of the federation?" (0 = very cold, 100 = very warm). Out-group coldness is
  100 minus A3.
- B1 to B4, neighbour-hostility scale, each on a five-point scale from 1 (strongly disagree) to
  5 (strongly agree):
  - B1 "People from the neighbouring regions take more than they give."
  - B2 "I would mind if someone from a neighbouring region married into my family."
  - B3 "People from the neighbouring regions cannot be trusted."
  - B4 "Our region would be better off with fewer people from the neighbouring regions."
- Scale score: mean of B1 to B4 (Cronbach's alpha 0.81 in the Monitor's report).
- Regional means: weighted with the Monitor's calibrated weights.
