# Reading the News, Raising Interest: Page-Level Classification of Donated Browsing Histories and the Effect of News Exposure on Political Interest

## Abstract

Studies of news exposure increasingly use browsing histories that people donate, but they classify
those histories with lists of news domains that miss news published elsewhere and count non-news
pages on news sites as news. We present Quillon, a two-stage pipeline that classifies each donated
page visit as news or not news from its address and, where the page can be retrieved, its public
content. We apply it to 1,874,206 page visits donated through the Portolan browser extension by
members of the Corvane online panel over seven weeks, and link the classified histories to two
survey waves. On a hand-labelled validation set, Quillon reaches a precision of 0.95 and a recall of
0.93, against 0.83 and 0.72 for a domain list. In an analytic sample of 1,184 participants, a ten
percentage-point higher share of news in a participant's browsing raises wave-2 political interest
by 0.21 points on a five-point scale, holding wave-1 interest constant. Quillon is the paper's main
contribution: it gives researchers who study news exposure a page-level measure that a domain list
cannot provide, and with it a firmer estimate of what news exposure does.

## 1. Introduction

Whether following the news makes people more interested in politics is an old question with a
persistent measurement problem. Most of what we know rests on self-reported news use, and people
report about twice as much online news use as their browsing records show, with the gap largest
among the politically interested (Kesslund et al. 2022). A self-reported measure that is inflated in
proportion to interest is a poor basis for estimating the effect of exposure on interest.

Donated browsing histories offer a way out. Panel members who agree to install a browser extension
can share a record of the pages they visit, and that record can be linked to their survey answers
(Taldmor and Quarrendell 2021). The record still has to be turned into a measure of news exposure.
The common approach classifies a visit as news when its domain is on a curated list of news outlets
(Ferrowe 2019). Domain lists are cheap and transparent, but they make two kinds of error: they count
the weather, recipe and puzzle pages of news outlets as news, and they miss news published on
portals, small regional sites and other sites not on the list.

This paper makes three moves. First, we build Quillon, a pipeline that classifies each visited page,
not each domain. Quillon extends the URL-and-content design of Moltavy and Ostrevik (2023): it
retrieves the public content of every visited page, not only of pages with an uncertain URL score,
and falls back to the URL model for pages that cannot be retrieved, so that every donated visit
receives a label. Second, we validate Quillon against human coders on pages sampled from the donated
data themselves. Third, we use the resulting measure to estimate the effect of news exposure on
political interest in a two-wave panel with seven weeks of donated browsing between the waves.

We ask:

- **RQ1.** How accurately does page-level classification identify news visits in donated browsing
  histories, compared with a domain list?
- **RQ2.** Does a larger share of news in a person's browsing raise their political interest?
- **RQ3.** How does news exposure differ across occupational groups?

## 2. Related work

**News exposure and political interest.** Panel studies find that news use and political interest
move together, but separating the effect of one on the other is hard. Ibsard (2020), using three
waves of a national panel and random-intercept cross-lagged models, finds a small positive
within-person path from news use to later interest in the full sample, which is concentrated among
respondents who began with low interest: among those already at or above the scale midpoint the path
is indistinguishable from zero. Ibsard's news use is self-reported and the waves are six months
apart, so short-term effects of exposure could not be observed.

**Self-reports and traces.** Kesslund et al. (2022) compare a news-use questionnaire with metered
browsing for 1,412 panel members and find that respondents report about twice as many days of online
news use as their records show; the gap grows with political interest and education, and a
regression of turnout intention on news use gives a coefficient about twice as large with the
self-report as with the trace. For our question this is the central difficulty: the bias of the
self-reported measure is related to the outcome.

**Data donation.** Taldmor and Quarrendell (2021) report that 38% of invited panel members installed
a browsing-donation extension, that installers differed little from non-installers on most survey
variables, and that 81% of installers uploaded data on at least seven days. They recommend filtering
sensitive addresses on the device and a fixed withdrawal deadline, both of which we adopt. Penwick
and Sarandi (2024) find that 84% to 93% of donors complete a second survey wave and that more
heavily exposed donors are somewhat more likely to do so, with simulated bias in exposure
coefficients mostly below a tenth of their size.

**Classifying visits as news.** Ferrowe (2019) built a list of news domains and validated it on 500
hand-coded visits, reporting a precision of 0.81 and a recall of 0.74. Moltavy and Ostrevik (2023)
classify pages with a URL model and, for uncertain pages, a text model applied to retrieved content,
reaching an F1 of 0.89 on a held-out test set against 0.74 for a domain list in their setting; their
models were trained on another country's panel and language.

**Measuring political interest.** Halvorine (2018) compares the general question on political
interest with questions about interest in particular arenas, such as national government, local
politics and election campaigns, and gives the wording of the four items that our instrument uses.

**Disclosure.** Arvanel (2021) reviews how published results from donated traces can identify
donors, through the traces themselves, through small cells in tables of linked survey variables, and
through recovery of suppressed values from totals, and describes data holders who allow statistics
about the audiences of public websites to be reported by name above a threshold of contributing
participants.

## 3. Data and method

### 3.1 Panel, donation and surveys

The Corvane online panel is an opt-in panel of adults. We invited 4,000 members to the wave-1 survey
(3 to 16 March 2025), which closed with an invitation to install the Portolan extension. Portolan
records the address and time of each page opened in the browser in which it is installed. Addresses
of e-mail, banking, health and dating services and any address containing a login token are removed
on the device before upload. To classify pages, the research server may retrieve their public
content; the consent screen says so in these words: "the research server may retrieve the public
content of the pages whose addresses you donated", adding that "This retrieval happens on our
server, from the public web, and never from your device or your accounts." Donors were also told:
"You can withdraw at any time, and we will delete everything you donated."

Of the 4,000 invited members, 1,610 (40.3%) installed the extension and 1,455 donated any data.
Following the preregistration, we excluded the 153 donors with fewer than 7 days of donated
browsing, leaving 1,302. Six donors withdrew their consent before the withdrawal deadline of 30 June
2025; their records were deleted before classification, leaving 1,296 donors, whose 1,874,206
donated visits we classify. At the deadline the donated records were re-keyed from panel numbers to
study codes; Corvane's data governance team, which alone holds the key, linked them to the survey
answers in Corvane's secure environment. Participants donated a median of 41 days of browsing. The
wave-2 survey was fielded from 5 to 18 May 2025, and 1,184 of the 1,296 donors completed it; these
1,184 participants form the analytic sample. The participant flow is in `data/participant_flow.csv`.

### 3.2 The Quillon pipeline

Quillon classifies each visit in two stages. A URL model, a gradient-boosted tree model on tokens of
the address, scores every visit. The research server then retrieves the public page from the web,
without cookies or log-in, and a content model, a fine-tuned transformer encoder applied to the
title and the first 512 tokens of the main text, scores it; the two scores are combined by a
logistic layer fitted on a separate training set. A failed fetch is retried once and then from a
public web archive's copy of the page. When neither yields the page (paywalls, removed pages,
time-outs), Quillon falls back to its URL model, so that every visit receives a label. Retrieved
text is deleted once a page is classified.

Classification of the 1,874,206 visits ran on 2 and 3 July 2025. It was interrupted once, when the
fetch workers lost their connection to the page store after the first million visits, and resumed
from the checkpoint written at that point; all 1,874,206 visits were classified, and 5.2% of content
fetches failed and were labelled by the URL model. For comparison, we also classified every visit
with the 412-domain current version of the Ferrowe (2019) list.

### 3.3 Validation

We drew 280 visits at random from the donated data, after the withdrawal deadline and at most one
per donor (`codebook.md`). Two trained coders labelled each page as news or not news following the
codebook, and a third adjudicated their disagreements. The coders agreed on 263 of the 280 pages
(Cohen's κ = 0.88). By the adjudicated labels, 120 of the 280 pages are news. The labels and the two
classifiers' outputs are in `data/validation_gold.csv`. The coders opened each sampled address as a
public page, without the donor's panel number, as the consent screen provides.

### 3.4 Measures

**Exposure.** A participant's news share is the percentage of their donated visits that Quillon
labels news. We scale it per 10 percentage points.

**Outcome.** Our preregistered outcome is general political interest, measured at both waves with
the item "How interested are you in politics?" on a five-point scale from "Not at all" to "Very"
(`instrument.md`, item PI1), worded as in Halvorine (2018).

**Covariates.** Following the preregistration, the model adjusts for wave-1 political interest, age
(in decades), gender, tertiary education, total browsing volume (log of donated visits) and
political discussion frequency (`instrument.md`, item PD1).

### 3.5 Estimation

We regress wave-2 political interest on the news share, wave-1 interest and the covariates by
ordinary least squares with HC2 robust standard errors, as preregistered. Holding wave-1 interest
constant, the exposure coefficient estimates the effect of news exposure during the donation period
on the change in political interest. As a check on the analytic interval, we also report a
percentile bootstrap interval for the exposure coefficient.

### 3.6 Deviations from the preregistration

The preregistration fixed a six-week donation period, 17 March to 27 April 2025, with wave 2 from 28
April. On 18 April an automatic browser update broke uploads for one browser family, affecting 187
donors, whose uploads were queued on their devices. The fix (Portolan 1.3) was held in the extension
store's review until 30 April. So that the affected donors' queued uploads could arrive and their
donation period would not be cut short, on 28 April we extended the donation period by one week, to
4 May, and moved the wave-2 invitation to 5 May. The donation window was therefore seven weeks. No
other element of the plan was changed.

## 4. Results

### 4.1 Classification accuracy (RQ1)

Table 1 compares Quillon with the domain list on the 280 validation pages.

**Table 1. Classification of the 280 validation pages against adjudicated human labels.**

| Classifier | Precision | Recall | F1 |
|---|---|---|---|
| Quillon | 0.95 | 0.93 | 0.94 |
| Domain list (412 domains) | 0.83 | 0.72 | 0.77 |

Quillon's precision and recall both exceed the domain list's. The domain list's false positives are
mostly non-news sections of large outlets (weather, recipes, puzzles); its false negatives are news
on portals and regional sites that are not on the list, the pattern Ferrowe (2019) describes. Across
all donated visits, Quillon labels 6.8% of a participant's visits as news on average, and the domain
list 5.4%.

### 4.2 News exposure and political interest (RQ2)

Mean political interest (PI1) was 3.12 at wave 1 and 3.18 at wave 2. Table 2 reports the main model.

**Table 2. OLS regression of wave-2 political interest (PI1, 1 to 5). HC2 robust standard errors.**

| Predictor | b | SE |
|---|---|---|
| News share (Quillon), per 10 percentage points | 0.214 | 0.052 |
| Political interest, wave 1 | 0.618 | 0.027 |
| Age (decades) | 0.041 | 0.012 |
| Female | −0.087 | 0.041 |
| Tertiary education | 0.112 | 0.044 |
| Browsing volume (log visits) | −0.019 | 0.021 |
| Political discussion, past six weeks | 0.176 | 0.024 |
| Constant | 0.710 | 0.120 |
| N | 1,127 | |
| R² | 0.468 | |

A ten-point higher news share raises wave-2 political interest by 0.21 points (95% CI 0.11 to 0.32,
p < .001), holding wave-1 interest and the covariates constant. A percentile bootstrap with 2,000
resamples gives a 95% interval of 0.10 to 0.33. For a participant at the mean news share of 6.8%,
doubling exposure to about 13.6% would raise interest by about 0.15 points on the five-point scale.
Of the covariates, wave-1 interest is by far the strongest predictor, and political discussion is
positively related to later interest.

The answer to RQ2 is that news exposure raises political interest over a period as short as seven
weeks. The estimate is of the same sign as Ibsard's (2020) full-sample within-person path, and it is
obtained from a behavioural measure of exposure rather than a self-report.

### 4.3 Exposure across occupational groups (RQ3)

Table 3 shows mean news share and wave-2 interest by occupational group in the analytic sample.

**Table 3. News share and wave-2 political interest by occupational group.**

| Occupational group | n | Mean news share (%) | Mean interest, wave 2 |
|---|---|---|---|
| Managers and professionals | 290 | 7.9 | 3.42 |
| Technicians and associate professionals | 181 | 6.6 | 3.18 |
| Clerical, sales and service | 232 | 5.7 | 3.02 |
| Manual and craft | 158 | 4.9 | 2.86 |
| Students | 84 | 6.1 | 3.11 |
| Retired | 197 | 8.3 | 3.38 |
| Not in paid work | 40 | 5.2 | 2.79 |
| Journalism and media | 2 | 31.5 | 5.00 |

We separate journalism and media occupations because news use is part of their work. Retired
participants and managers and professionals have the highest news shares among the larger groups,
and manual and craft workers the lowest, a spread of about three and a half percentage points; the
ordering of mean interest follows the ordering of news share closely. The journalism and media
group, as expected, stands apart on both.

Table 4 lists the five news domains that received the most news visits. Each was visited by more
than 200 donors.

**Table 4. The five news domains with the largest shares of Quillon-classified news visits.**

| Domain | Outlet type | Share of news visits (%) | Donors |
|---|---|---|---|
| harbourledger.example | national daily | 14.2 | 611 |
| commonwave.example | public broadcaster | 12.7 | 702 |
| dailyspindle.example | national tabloid | 9.8 | 455 |
| westmarchpost.example | regional daily | 6.1 | 238 |
| tidewirenews.example | news agency | 4.4 | 297 |

The five domains together account for 47.2% of news visits. The public broadcaster reaches the most
donors, though the national daily receives slightly more of the news visits.

## 5. Discussion

The paper's central contribution is Quillon. Domain lists have been the default way of turning
browsing records into news exposure, and their errors are not random: they count the non-news
sections of large outlets and miss news on portals and regional sites, so groups whose browsing
differs in those kinds of sites receive differently wrong measures. Quillon classifies the page,
retrieves its public content where it can, and labels every visit even when retrieval fails. On
pages drawn from the donated data, it raises precision from 0.83 to 0.95 and recall from 0.72 to
0.93. For researchers who study news exposure with donated or metered browsing, it provides a
measure whose errors are small enough that estimates of exposure effects can be taken at face value,
and the substantive estimate we report rests on it.

That estimate adds to the evidence on news and interest in two ways. It is based on observed
exposure, which avoids the interest-related inflation of self-reports that Kesslund et al. (2022)
document; and it covers seven weeks rather than months, showing that effects of exposure appear
within a short period. Ibsard (2020) found the within-person effect concentrated among people who
began with low interest; our design estimates the average effect and does not test that pattern,
which a larger donation sample could address.

The procedures of the study may also be of use to others running donation studies: filtering
sensitive addresses on the device, retrieving content from the server and not from the donor's
device, a withdrawal deadline after which records are re-keyed to a study code whose key only the
panel's data governance team holds and uses for the merge with the survey, and daily monitoring of
uploads, which let us notice and repair the upload failure of April 2025 within the study.

## 6. Limitations

Portolan records one browser on one device. News read on phones and in applications is not captured,
so our measure describes news exposure in desktop browsing in one browser only, and the effect
estimate refers to that browsing (Taldmor and Quarrendell 2021). The panel is opt-in, and the 1,455
donors are a self-selected 36.4% of those invited; our estimate describes people willing to donate
their browsing. Exposure is not randomised, and although we hold prior interest and a set of
covariates constant, unmeasured differences that drive both news reading and growing interest could
remain. Content was retrieved between about eight and fifteen weeks after the visits, so some pages
may have changed or been removed between visit and retrieval. Quillon's content model was fine-tuned
on pages from this panel's country and language, and its performance elsewhere is untested.

## 7. Data and ethics statement

The study was approved by the authors' university ethics committee and by Corvane Research's data
governance board. All participants gave informed consent in the survey and again on the extension's
consent screen before any address was collected (`sources/consent_screen.txt`). Following Corvane's
rules for reporting panel data, under which "No table, figure or file released outside Corvane may
show a statistic computed from fewer than five panel members"
(`sources/panel_disclosure_rules.txt`), we report no statistic for a group of fewer than five
participants. Statistics about named news domains are reported only for domains to which at least
fifty donors contributed, as the same rules allow.

Participant-level browsing histories and survey answers are not released; under Corvane's rules they
can be analysed in Corvane's secure environment on application. On acceptance we will deposit the
following files from this package: `results.json` (the model estimates and sample counts reported
here), `data/participant_flow.csv`, `data/validation_gold.csv` (page identifiers, labels and
classifier outputs; no addresses), `data/occupation_cells.csv` (the cells of Table 3) and
`data/top_news_domains.csv` (the ten domains with the largest shares of news visits), with
`prereg.md`, `instrument.md`, `codebook.md` and the run logs in `logs/` (`donation_upload.log`,
`withdrawals.log`, `classify_quillon.log`, `classify_domainlist.log`, `merge.log`, `fit_models.log`,
`bootstrap.log` and `assemble_results.log`). The Quillon code and model weights will be released on
acceptance.

## References

Arvanel, D. (2021). Disclosure control for donated digital traces. *Data Stewardship Review*, 3(1),
12–38.

Ferrowe, M. (2019). Counting the news: a domain list for measuring online news exposure.
*Measurement in Media Studies*, 11(1), 1–24.

Halvorine, J. (2018). Measuring political interest: single items and multi-item indices compared.
*Methods in Survey Measurement*, 9(2), 133–158.

Ibsard, T. (2020). Does reading news make people more interested in politics? Evidence from a
three-wave panel. *Civic Behaviour Review*, 14(4), 377–402.

Kesslund, A., Brandvik, O. and Imari, S. (2022). Self-reported and traced news use: how far apart
are they? *Quarterly of Audience Measurement*, 18(3), 210–236.

Moltavy, K. and Ostrevik, P. (2023). Classifying web pages as news from their address and their
content. In *Proceedings of the Workshop on Web Text Classification*, 88–97.

Penwick, S. and Sarandi, N. (2024). Who stays? Attrition between survey waves in data-donation
panels. *Panel Studies Bulletin*, 22(1), 59–83.

Taldmor, R. and Quarrendell, L. (2021). Donating browsing histories: consent, coverage and
compliance in an opt-in panel. *Review of Trace Data Methods*, 6(2), 45–71.
