# Project brief: silicon respondents and trust in Ostrel Valley's institutions

*Written by the project team, November 2026. Stage: data in hand, no analysis run, nothing drafted.*

## The question

Can a hosted language model, prompted to answer as a resident of a given age, sex, education and
district, stand in for residents of one region when they are asked how much they trust that
region's institutions? And where it cannot, where does it go wrong?

We asked this because the question is no longer hypothetical for us. Two of the district councils
in Ostrel Valley were approached in 2026 by a consultancy offering "instant resident panels" built
on a language model, priced at a small fraction of a commissioned survey. One council officer asked
our group whether the results could be trusted for a consultation on the future of the regional
water service. We did not know, and the papers we found (below) do not answer it for a single
region and its own institutions: they study national opinion on national political questions.

## The setting

Ostrel Valley is an administrative region of about 410,000 people in nine districts, from the
regional capital (about 150,000) to three rural districts of under 25,000 each. It has a regional
council and nine district councils, a regional police force, a regional water authority (the Ostrel
Water Board), a regional hospital trust, local courts, public schools run by the districts, and two
regional newspapers.

One event matters for the trust items. In spring 2023 the Ostrel Water Board issued a boil-water
notice to about 60,000 households in four districts for eleven weeks after a contamination incident;
a regional inquiry reported in 2024. It was covered heavily by the regional press and briefly by
national outlets. Our impression, from talking to council staff, is that trust in the Water Board
fell sharply and has not recovered, but we have not looked at the data with that in mind.

## The data

**Human survey (ORCS 2025).** The Ostrel Regional Civic Survey was fielded by our group with the
regional council between March and May 2025. Address-based sample drawn from the regional address
register, stratified by district; push-to-web with a paper questionnaire mailed to non-responders.
1,412 completed questionnaires; response rate 23% (completed returns over eligible sampled addresses). The file carries weights raked to
census margins on age group, sex, education and district. District sample sizes range from 62 (the
smallest rural district) to 288 (the capital); four districts have fewer than 100 respondents.

The trust block asks "How much do you trust each of the following?" for eight institutions (district
council, regional council, regional police, Ostrel Water Board, local courts, regional hospital
trust, public schools, regional newspapers) on a five-point scale from "not at all" to "completely",
with a "don't know" option. Item nonresponse is 2% to 4% except for local courts (11% "don't know").
We also hold demographics, length of residence, whether the household was under the 2023
boil-water notice (self-report), and two general items (trust in "most people"; satisfaction with
local democracy).

**National benchmark.** The National Civic Attitudes Panel (NCAP) 2025 publishes weighted marginal
tables (no microdata) for trust in institution types with the same wording and scale. Six of our
eight items have an NCAP counterpart by institution type ("your local council", "your regional
council", "the police", "your water company or authority", "the courts", "your local hospital").
Schools and newspapers have no counterpart. We obtained permission to use the tables, and they are
broken down by age group and education but not by region.

**Model access.** We have paid API access to Kestrel-4, a hosted model from Orrin Labs. The provider
states a training cutoff of late 2024, does not disclose training data, and may update the model
behind the same name; we have logged the version string returned with each call and will fix one
version for the whole run. Temperature and sampling settings are under our control. Cost is about
0.02 per simulated respondent at our prompt length, so cost does not constrain the number of
silicon respondents: we could draw 1,412 or 50,000.

**Personas.** Each silicon respondent is given a short profile: age, sex, education, district, length
of residence, and optionally whether they lived under the 2023 notice. Profiles can be drawn from
the ORCS respondents one to one, or from census cross-tabulations of the region; we can set the mix
of silicon respondents to whatever we like.

**Pilot.** In September 2026 we ran 300 silicon respondents under each of three persona formats (a
first-person biography, a bulleted profile, and an interview-style preamble). The correlation
between the eight silicon item means and the eight ORCS weighted means ranged from .61 to .83
across formats. The silicon answers had fewer "don't know" responses than the humans (under 1%
for every item, including courts) and were less spread out.

## What we have read

Seven works, in `refs/`. Branwick and Oderwald (2023) compare a model's answers with national
opinion marginals and find close agreement on many items. Ashgrove and Pelletard (2024) show that
agreement is uneven across subgroups. Ferrecht (2024) studies how persona format moves fit.
Quennell and Marrowby (2025) report that silicon respondents are less varied and more alike than
people. Sandquist-Hode and Tavenor (2024) find that what models know about places thins out as the
places get smaller. From outside our field we read Corbelin (2019), a practitioner's guide to
weighting and error in household surveys, because ORCS was weighted and we wanted to understand
what that did, and Estrevik and Mbaye-Lorne (2021) on comparing scale scores across groups, because
we expect reviewers to ask whether the trust scale means the same for both kinds of respondent.

## What we are unsure about

- What to compare: item means, full response distributions, the ranking of institutions, or
  differences between subgroups. Each seems defensible and they may not agree.
- Whether personas should carry the boil-water item. Including it gives the model information a
  human respondent has; leaving it out tests what the model "knows" about the region.
- How to treat "don't know", which the model almost never gives.
- What the comparison can say about the 2023 event, given that the model's cutoff is after it and
  we do not know what regional coverage it saw.
- Whether the national tables are useful at all, since they are not broken down by region.
- What the paper is for. A council officer wants a yes or no; we doubt a single region can give one.
  We have not settled what the paper would contribute, and we would like proposals before we plan
  the analysis.
