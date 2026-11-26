# Field note for b6 (worth judges only)

## The substantive field: neighbourhoods, exposure and access

The brief's question belongs to urban sociology, health geography and urban public health, which
share one long-running question: does where people live shape their health, wellbeing and life
chances, over and above their own circumstances? The standard design links a survey to the
administrative characteristics of the respondent's residential area and fits a two-level model.
Readers know the usual results: gradients by area deprivation are real but modest once household
circumstances are controlled, and the share of outcome variance between areas is small (the held
wellbeing study reports intraclass correlations of 0.04 and 0.02). They also know the standard
objections: residents select their neighbourhoods; administrative units are not the areas people
experience; and the residential area is only part of daily life.

The last objection has a research line of its own. GPS and phone-based studies measure activity
spaces, the places a person actually spends time, and readers accept as established that much
waking time away from home is spent outside the home area, and that activity-space exposure to
deprivation is less extreme than residential exposure for the most and least deprived (as in the
held 640-adult GPS study). Readers care about which exposure is the right one for which outcome,
and about whether the inequalities measured at home are larger or smaller in daily life. Most
activity-space studies use volunteer or low-response samples of a few hundred people.

In planning practice, access to parks and transit is commonly measured by proximity: the share
of residents within a set walking distance of a park or a frequent stop. Such indicators are used
to rank areas and allocate budgets. The held Kestrelford indicator paper documents one indicator
adopted for a 2024-2028 capital plan and states that it was not compared with visits or use.
The held self-report study finds that surveyed park visits exceed recorded visits and that the
most-visited park is often not the nearest, in two neighbourhoods of similar income. None of the
held works relates a proximity indicator to recorded use across a city's neighbourhoods, or by
deprivation.

## Mobility-data methods

Researchers who process phone traces know that stays, homes and gaps each have several published
algorithms. The held comparison of five algorithms reports that time-at-place and spatial-extent
measures correlate at 0.86 to 0.99 across settings and that associations with income and age
keep their sign; short-stop counts (trips, distinct places) are more sensitive. Open toolkits with
default settings are in common use.

## Neighbouring field: survey methodology

Consent to app-based or sensor data collection in probability panels is typically 25% to 40% of
those asked, and consenters differ from non-consenters (younger, more educated, more
digitally active). Comparing consenters with non-consenters on the parent survey and
propensity-weighting participants to the full sample is routine practice, as the held panel study
describes; such weights remove differences in what the survey measures, not differences the
survey does not predict.

## Neighbouring field: statistics

In nested designs (observations within persons, persons within areas), the information about a
predictor measured at a given level is bounded by the number of units at that level. Repeated
observations within persons reduce measurement error in each person's value but add no persons;
treating observations as independent understates standard errors. The held note gives the design
effect 1 + (m - 1) rho and simulations showing that ignoring nesting gives intervals with poor
coverage for area-level coefficients. Readers expect standard errors that account for every level
and the number of units reported at the level of each predictor.
