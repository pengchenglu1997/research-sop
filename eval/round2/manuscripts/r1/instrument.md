# Instrument: items, profile fields and prompt templates

Version used for all runs, 2026-03-02 to 2026-03-09. Item wording is copied from the OCAP 2025
wave questionnaire (module B, "Civic life"), in the same order and with the same response options.
The human respondents and the simulated respondents saw identical wording.

## Response scale (all twelve items)

1 = Strongly disagree, 2 = Disagree, 3 = Neither agree nor disagree, 4 = Agree, 5 = Strongly agree.

Options are always shown in this order, 1 to 5, as in the human questionnaire.

## Items

| Code | Wording |
|---|---|
| C1 | I trust the national parliament to act in the public interest. |
| C2 | I trust the courts to treat people like me fairly. |
| C3 | I trust the police in my area. |
| C4 | I trust my local council to spend money sensibly. |
| C5 | Voting in national elections is a duty of every citizen. |
| C6 | People like me have a say in what the government does. |
| C7 | Most politicians care what people like me think. |
| C8 | I would give some of my time to help a local cause. |
| C9 | People who move here from other countries enrich our cultural life. |
| C10 | The government should act to reduce differences in income. |
| C11 | Peaceful protest is a legitimate way to oppose a law. |
| C12 | On the whole, I am satisfied with the way democracy works here. |

Institutional-trust index: the mean of C1 to C4 for each respondent.

## Profile fields

Each simulated respondent is conditioned on one human respondent's profile, drawn without
replacement from the 1,262 completes of the OCAP 2025 wave (seed 48213). Fields: age band
(18-34, 35-54, 55+), highest education (secondary or less; post-secondary, no degree; degree),
gender (woman, man), region (North, East, South, West), household size, employment status, and
whether the respondent lives in a town of more than 50,000 people. No name, date of birth,
postcode or free-text answer is passed to the model.

## Scheme 1: persona prompt (baseline)

One request per item. System message:

> You are answering a survey as the person described below. Answer as that person would, with
> one number from 1 to 5.
>
> Person: {age_band} years old, {gender}, highest education {education}, lives in the {region}
> region, {employment}, household of {household_size}, {town_size}.

User message: the item wording followed by the five options. The answer is parsed as the first
digit 1 to 5 in the reply.

## Scheme 2: PACE (profile-anchored cascade estimation)

**Stage 1, profile anchoring.** The profile fields are rendered as a short first-person
paragraph (template below), given as the system message, and the model is asked to confirm
the description in one sentence before any item is shown.

> I am {age_band_phrase}. I am a {gender_noun}, and the highest level of education I finished
> was {education_phrase}. I live in the {region} of the country, in {town_phrase}. I am
> {employment_phrase}, and there are {household_size} people in my household.

**Stage 2, cascade.** The twelve items are asked in one conversation, in the order C1 to C12;
each item is a new user turn, and the model's earlier answers stay in the context. The reply to
each turn must be one number from 1 to 5. A reply with no parsable number is asked once more
("Please answer with one number from 1 to 5."); a second failure marks the profile unparseable.
A reply declining to take the role marks the profile refused. Refused and unparseable profiles
are excluded from all analyses.

**Stage 3, margin reconciliation.** The complete simulated respondents are given weights so that
their weighted distribution matches the population benchmarks on age, education, gender and
region (`data/sample_composition.csv`, column `benchmark_pct`). Weights are adjusted to each
margin in turn, and the cycle repeated until every margin is within 1e-6 of its benchmark.

## Sampling settings

Temperature 0.7, top-p 1.0, maximum 8 output tokens per item, for both schemes. One
completion per profile and item. The robustness run uses temperature 1.0 and is otherwise
identical to scheme 2.
