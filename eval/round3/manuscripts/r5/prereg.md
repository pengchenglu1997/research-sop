# Preregistration: News exposure in donated browsing histories and political interest

Registered: 2025-02-10, before any wave-1 survey response or browsing record was collected.

## 1. Question and hypothesis

Does exposure to online news raise political interest? Exposure is measured from browsing histories
donated by members of the Corvane online panel through the Portolan browser extension.

H1. Participants whose donated browsing contains a larger share of visits to news pages report
higher political interest at wave 2, holding wave-1 political interest constant.

## 2. Design and timeline

- Wave-1 survey: 3 to 16 March 2025, all 4,000 invited panel members.
- Donation period: six weeks, 17 March to 27 April 2025. Participants who consent install Portolan,
  which uploads the addresses of visited pages daily.
- Wave-2 survey: fielded from 28 April 2025 to all wave-1 respondents.

## 3. Measures

**Outcome.** Political interest at wave 2, measured as the mean of the four political-interest
items PI1 to PI4 (instrument, section A), each on a 1 to 5 scale. The same index at wave 1 is the
lagged control. We use the index rather than any single item because a multi-item index is more
reliable over time (Halvorine 2018).

**Exposure.** The share of a participant's donated visits that the Quillon pipeline classifies as
news, expressed in percentage points and scaled per 10 points.

**Covariates.** Age, gender, education (tertiary or not), total browsing volume (log of donated
visits), and political discussion frequency.

## 4. Sample and exclusions

The analysis sample is every participant who donates at least 7 days of browsing during the
donation period and completes both survey waves. Participants with fewer than 7 days of donated
browsing are excluded. Participants who withdraw consent are removed with all their data.

## 5. Analysis

H1 is tested with an ordinary least squares regression of the wave-2 outcome on the exposure, the
wave-1 outcome and the covariates, with HC2 robust standard errors, two-sided at alpha = 0.05.
The coefficient of interest is the exposure coefficient; we expect it to be positive.

## 6. Validation of the exposure measure

Before the main analysis, a random sample of donated page visits is labelled news or not news by
two trained coders, with disagreements adjudicated by a third. We report Quillon's precision and
recall on this sample.

## 7. Sample size

With an expected analysis sample of about 1,100 and the covariates above, the test has 80% power
to detect a partial correlation between exposure and the outcome of 0.085 at alpha = 0.05.
