# Where residents spend their days: linked survey and location traces in Kestrelford

Project brief, November 2026. Written by the three researchers on the project for colleagues who
have offered to help us decide what the paper should be.

## The question and why we asked it

Most of what we know about neighbourhoods and the lives of the people in them comes from studies
that give each person the characteristics of the area where they live. Two of us worked on
exactly such a study (Mirrowfield and Tavernough 2021, which included Kestrelford), and one finding has
stayed with us: deprivation and park proximity were measured at the home address, while the
people we interviewed clearly spent much of their lives elsewhere. Our question is:

**How does the time Kestrelford residents spend at parks, at transit stops and in other
neighbourhoods relate to the deprivation, transit and green space of the neighbourhood they
live in?**

We want to describe this for adults of the whole city, not for a volunteer group, and to relate
it to what residents tell us about their wellbeing and their travel.

## The setting

Kestrelford is a city of about 410,000 people divided into 112 neighbourhoods, the
administrative units the city uses for service planning (median population about 3,500). The
centre is dense and has most of the frequent bus and tram routes; the outer neighbourhoods were
built after 1960 and are more car-dependent. Deprivation does not follow a simple centre-edge
pattern: some of the most deprived neighbourhoods are next to the centre and some are on the
eastern edge.

## The data and our access to them

**The survey.** The Kestrelford Residents Panel is the city statistics unit's address-based
probability panel. Its 2025 wave was fielded in September 2025, by web with a telephone option,
and 4,620 adults responded. The questionnaire covers wellbeing (the same seven-item scale as in
Mirrowfield and Tavernough 2021), self-reported park visits in the past seven days and the park visited
most, usual travel mode to work and to shops, car access, household income band, employment,
age, sex, tenure, years at the address and long-standing illness. Every respondent's address is
geocoded to a neighbourhood.

**The traces.** At the end of the interview, respondents with a smartphone were asked to install
the panel's location app for 30 days. 1,800 respondents consented and installed it. The app
recorded a location fix every two to five minutes while the phone moved, and less often when it
was idle; traces run from 6 October to 4 November 2025. In total the app recorded about 4.1
million location points; 1,712 of the 1,800 respondents have at least 20 days with data. The
number of trace respondents per neighbourhood ranges from 3 to 41 (median 15).

We ran stay detection and home detection with the default settings of the dwellmark toolkit
(Quellmark et al. 2023). The detected home agrees with the survey address within 200 metres for
1,724 of the 1,800 respondents (95.8%).

**The administrative records.** From the statistics unit and the city's open data, for each of
the 112 neighbourhoods: the city's 2024 deprivation index and its fifths; park polygons (2024)
with park entrances; bus and tram stops with the autumn 2025 timetable; the planning office's
park, transit and combined access scores (Ambrevale and Sotheran 2023), and the list of 28
priority neighbourhoods in the 2024-2028 capital plan.

**Access.** Access was granted in September 2026 under a data agreement with the statistics
unit. The survey file and the detected stays are in the unit's secure environment; raw points
never leave it, and neither do individual stays. We may publish neighbourhood-level aggregates
based on at least ten respondents, and model estimates. The agreement runs to the end of 2028.
The analysis has not started: we have checked the files and the linkage, nothing more.

## What we have read

1. Mirrowfield, M. and Tavernough, T. (2021). Neighbourhood deprivation, green space and adult wellbeing
   in four mid-sized cities. *Journal of Settlement and Society*.
2. Druvenko, A. and Pelloquin, S. (2022). Beyond the home tract: GPS-measured activity spaces and
   exposure to neighbourhood deprivation among 640 adults. *Spatial Behaviour Quarterly*.
3. Ambrevale, R. and Sotheran, J. (2023). A proximity indicator of park and transit access for
   capital planning in Kestrelford. *Civic Infrastructure Planning Notes*.
4. Quellmark, D., Oskarvelde, L. and Fenwright, O. (2023). Stay detection choices and downstream
   mobility measures: a comparison of five algorithms on smartphone traces. *Proceedings of the
   Workshop on Mobility Data Computing*.
5. Ostervall, H. and Pellingrave, P. (2020). Who shares their phone? Consent to smartphone location
   and sensor collection in a probability household panel. *Panel Methods Review*.
6. Ninnegar, F. (2019). How many units? Effective sample size for contextual predictors in nested
   designs. *Applied Statistical Notes*.
7. Corrabine, E. and Elsworthy-Tane, K. (2024). Self-reported and GPS-recorded park visits among
   410 adults. *Outdoor Exposure and Health Letters*.

The texts we hold are in `refs/`, and the entries in `refs.bib`.

## What we are unsure about

- **Who the paper is for.** Our backgrounds are in urban sociology and in public health, and the
  data would also interest people who work on mobility data. We do not know which of these
  readers to write for, or whether one paper can serve more than one of them.
- **What counts as exposure.** We can describe a respondent's neighbourhood by where they live,
  by where they spend their time, or by both, and we have not settled which to put first.
- **Outcomes.** Wellbeing is the outcome we know best, but the traces themselves (time in parks,
  time near stops, time in other neighbourhoods) could be the outcomes. We are unsure whether a
  paper with the traces as outcomes is complete without a health or wellbeing outcome.
- **One month in autumn.** The traces cover October, when park use is lower than in summer, and
  include the school half-term week. We do not know how far a single month can stand for a
  resident's usual pattern.
- **Description or explanation.** Residents choose where to live and where to go. We are unsure
  how far we can go beyond describing patterns with a cross-sectional survey and one month of
  traces.
- **Scope.** We could write one paper or two, and we would like advice on what the first one
  should do.
