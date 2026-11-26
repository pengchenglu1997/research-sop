# Field note for brief b1 (worth judges only)

## What readers of this field already know

Readers are computational social scientists and survey researchers who follow work on language
models as simulated survey respondents ("silicon samples"). They take as known:

- On salient national questions, silicon samples can match national item means and the ranking of
  institutions fairly well (Branwick and Oderwald 2023). Matching a survey that already exists is no
  longer news on its own.
- Fit is uneven across groups: models are closest to educated, urban, middle-aged respondents and
  give other groups a softened version of the national average (Ashgrove and Pelletard 2024).
- Fit moves a lot with persona format and elicitation scheme; the format chosen on one set of items
  shows no reliable gain on held-out items (+0.03 in correlation over a random format), and
  automatic prompt optimisation raises tuning-set fit with no held-out gain (Ferrecht 2024).
- Silicon answers are compressed (less spread, almost no "don't know") and dependent: respondents
  from one model share its systematic tendency, with a residual correlation of about .30 after
  persona effects (Quennell and Marrowby 2025).
- Models know much less about small places than large ones, know local events covered only by
  local media worst, and fill gaps with what is typical of a place of that kind (Sandquist-Hode and
  Tavenor 2024). That work concerns facts, not attitudes.

The held works compare silicon samples with human opinion at the national level or by demographic
group (down to an urban/rural split); none studies attitudes about a subnational area or its own
institutions.

## Which questions they care about and why

The practical pressure comes from public bodies and consultancies that want to use silicon samples
in place of consultations and surveys. Readers care about when the method fails and for whom, in a
form a user could act on before trusting it on a question with no human benchmark. They value
findings about the conditions of failure, stated so they could be wrong, over further evidence of
average fit.

## Basic knowledge of the neighbouring fields

Research on institutional trust (general knowledge of the area):

- Trust in local institutions often differs from trust in national institutions of the same type,
  and varies between places.
- Trust in a service provider rests heavily on direct experience of its service. A visible local
  failure lowers trust in the responsible body, most among those directly affected, and recovery
  tends to be slow.
- "Don't know" on trust items is common for institutions people rarely deal with, such as courts.

Survey methodology (Corbelin 2019):

- Weighting a sample to population margins, by raking (iterative proportional fitting) or
  post-stratification on age, sex, education and region, has been the routine first adjustment
  for decades, for probability, quota and opt-in samples alike. It corrects composition only, not
  differences within cells.
- Total error is variance plus bias. Variance falls with sample size; bias does not. A larger sample
  from a biased procedure gives a more precise estimate of the wrong value.
- Small-area estimates that borrow strength from a wider pattern pull each area toward that pattern;
  they are judged by their bias in areas with known values.
- Small human subgroups (here, districts of 62 to under 100 respondents) carry sampling error that a
  comparison must account for.
- Two surveys with different modes, sampling frames and response rates (here ORCS, push-to-web
  with paper, 23%, against the national panel) differ for design reasons as well as opinion
  ("house" and mode effects); a gap between them is not purely a difference in what people think.

Psychometrics (Estrevik and Mbaye-Lorne 2021):

- Before comparing scale means across groups, measurement invariance (configural, metric, scalar)
  is tested with multi-group factor analysis for ordinal items; this is routine in comparative
  research and often expected by reviewers.
- High internal consistency (alpha) can arise from answering all items alike and is not by itself
  evidence of better measurement. An item that works differently between groups is itself a finding
  about what the item means to them; heavy "don't know" or middle-category use often signals low
  knowledge of the object.
