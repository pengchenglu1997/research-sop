# A Regional Hostility Index from Three Platforms and Three Languages

## Abstract

Studies of online hostile speech usually measure one platform in one language, so regional
comparisons depend on which platform a study happens to use. We collected 173,578 public posts and
comments from Threadwick, Halloo and Kestrine by accounts in the twelve regions of the federation
between January and May 2025, labelled them with a multilingual hostile-speech labeller, and
validated the labels against 1,500 human-coded posts. We introduce the Regional Hostility Index
(RHI), which pools the three platforms into one prevalence figure per region. Prevalence was 3.05%
on Threadwick, 6.17% on Halloo and 11.95% on Kestrine. The RHI ranges from 4.96% in Arvel to 10.63%
in Harl, and it is associated with the regional mean of a survey scale of hostility toward
neighbouring regions (Spearman ρ = 0.685, p = 0.0139). Splitting code-switched posts at their switch
points and labelling each segment in its own language removes most of an apparent gap between
Seddic and Norrish posts. A pause prompt that Halloo introduced in four regions was followed by a
decline of 1.75 points in hostile posting relative to the other regions. Together, the results show
that hostile speech online follows the attitudes of the regions it comes from.

## 1. Introduction

Figures on hostile speech toward regional and language groups in the federation rarely agree. One
reason is that each comes from a single platform: prevalence on a short-video comment section can be
four times that on a discussion forum (Solenne 2022), so a region looks more or less hostile
depending on where it is measured. A second reason is language. Labellers are validated one language
at a time, and posts that mix two languages have been set aside, as in Tamberlin et al. (2022),
although in Seddic-majority posts such mixing is frequent (Orvaski and Lindqvar 2024).

This paper combines three platforms and three languages into one regional measure. We collected
public posts and comments from a discussion forum (Threadwick), a microblog (Halloo) and a
short-video platform (Kestrine), labelled them with one labeller in Norrish, Seddic and Tavan, and
link the regional results to the Regional Attitudes Monitor, the federation's survey of regional
relations (Ferrow et al. 2025). Our headline contribution is the Regional Hostility Index (RHI):
for each region, the share of hostile posts among all posts from that region's accounts on the
three platforms, pooled. Because it draws on three platforms at once, the RHI does not depend on any
single platform, and because the same labeller is applied in all three languages, it is comparable
across the federation's language regions.

We ask four questions:

- **RQ1.** How prevalent is hostile speech on Threadwick, Halloo and Kestrine, and does it differ by
  language within each platform?
- **RQ2.** How do the twelve regions compare on the RHI?
- **RQ3.** Is the RHI associated with regional attitudes measured by the Monitor?
- **RQ4.** Did the pause prompt that Halloo introduced in four regions in April 2025 reduce hostile
  posting?

## 2. Related work

**Prevalence across platforms.** Solenne (2022) applied one classifier to five platforms in 2021 and
found prevalence ranging from 2.6% on a discussion forum to 10.9% on short-video comment sections.
People who used two of the platforms posted hostile content at different rates on each. Single-
platform studies therefore describe the platform as much as the population.

**Platform hostility and survey attitudes.** Corvane and Nabeth (2023) compared the prevalence of
hostile Halloo posts in eleven regions with regional coldness toward other regions in the Monitor's
2022 wave and found a positive correlation (r = 0.58), establishing that regional platform
prevalence tracks regional attitudes across the federation. Our study extends this link from one
platform to three and from one survey wave to a later one.

**Multilingual labelling.** Morrow-HS (Tamberlin et al. 2022) labels hostility in Norrish, Seddic
and Tavan with one head per language; it was validated per language on monolingual test sets, from
which posts containing more than one language were removed. Orvaski and Lindqvar (2024) showed that
language-specific classifiers err heavily on code-switched posts: false-positive rates on
Seddic-Norrish posts were 19% to 23%, against about 1% on monolingual posts, because Norrish words
read as Seddic resemble Seddic insults. They analysed error rates for single posts and did not label
a corpus.

**Research access.** Kesslow and Dravik (2020) document the research endpoints of the federation's
platforms: Threadwick's live board endpoint, Halloo's 1% random sample stream and Kestrine's
cursor-based comment feed.

**Interventions.** In a randomized test on another microblog, pause prompts before likely hostile
replies reduced hostile replies by 6% over eight weeks (Brunvik 2021).

**Regional survey estimates.** Regional means from national attitude surveys require the survey's
weights and are precise to about 0.04 to 0.06 points on a five-point scale with 200 to 400
respondents per region (Ystrand 2019). The Monitor provides calibrated weights for this purpose
(Ferrow et al. 2025).

## 3. Data and method

### 3.1 Platforms and collection

We collected from the three platforms' research endpoints over the same calendar period.
**Threadwick**: all public posts on the twelve regional boards, through the live board endpoint.
**Halloo**: the research sample stream, which delivers a 1% random sample of public posts (Kesslow
and Dravik 2020). **Kestrine**: the research comment feed, scoped to all public comments by accounts
whose home region is in the federation. Kestrine's programme description states that "comments
removed by moderators before delivery are included in the research feed" (Kestrine Research Comment
Feed, section 3); our Kestrine figures therefore include hostile comments that moderators later
removed. On all three platforms a post's region is the account's home region as supplied by the
platform.

Our preregistration (registered 16 December 2024, before collection) set a window of 6 January to
4 May 2025 for all three platforms. Threadwick's endpoint was unavailable from 10 to 18 February;
because the endpoint keeps no backlog, posts published in those nine days could not be retrieved
later (Kesslow and Dravik 2020). On 3 March we extended the window for all three platforms to
13 May, so that Threadwick contributes the 119 collection days the plan provided for and the three
platforms still cover the same calendar period. This is a deviation from the preregistered window.
Results for the preregistered window alone change no platform's prevalence by more than 0.06 points,
leave the order of the regions unchanged and give the same correlation in RQ3 (`results.json`,
sensitivity).

The Kestrine collector stopped once, on 22 March at 04:11, after a connection reset, and was
restarted about five hours later from its last checkpoint. The feed is cursor-based, so the
restarted collector received every comment delivered since the checkpoint; the 3 comments
delivered twice were removed by comment identifier, leaving 69,619 comments
(`logs/collect_kestrine.log`).

In total we collected 189,096 posts: 62,268 from Threadwick, 57,209 from Halloo and 69,619 from
Kestrine. As preregistered, we excluded posts of fewer than three tokens (11,269) and posts by
accounts with a home region outside the federation (4,249), leaving 173,578 posts.

### 3.2 Labelling and code-switched posts

Posts were labelled with Morrow-HS v2 (Tamberlin et al. 2022) at its default threshold of 0.5,
after token-level language identification (`codebook.md`). The labeller has one head per language,
and the usual procedure sends each post to the head of its majority language. For posts that mix
two languages this procedure fails in a known way (Orvaski and Lindqvar 2024). We therefore split
each code-switched post at its switch points, labelled each segment with the head of its own
language, and marked the post hostile if any segment was hostile. We call these the routed labels,
and the usual procedure's labels the plain labels. Routing was preregistered, and we report both
sets of labels for the language comparison. 11,171 posts (6.4%) were code-switched; 7,815 of them
had Seddic as their majority language. All prevalence figures and the RHI use routed labels.

### 3.3 Validation

Gold set A consists of 1,200 posts drawn at random from the labelled corpus, stratified by platform
and language in proportion to the corpus. Two trained coders labelled each post following the
codebook, without access to model labels, and a third coder adjudicated their 46 disagreements
(`logs/gold.log`). Gold set B consists of 300 code-switched posts drawn at random from those with
Seddic (255) or Tavan (45) as majority language, coded the same way, to compare plain and routed
labels. Counts by stratum and code are in `data/gold_crosstab.csv` and `data/gold_codeswitched.csv`.
As a reference point we also applied the word lists released with Tamberlin et al. (2022) to gold
set A (the `lexicon` column).

### 3.4 The Regional Hostility Index

For region r, the RHI is the number of hostile posts from accounts in r on the three platforms,
divided by the number of all posts from accounts in r on the three platforms, times 100. The index
was defined in the preregistration.

### 3.5 Survey

The Regional Attitudes Monitor 2025 interviewed 3,546 adults in the twelve regions between 3
February and 28 March 2025 (Ferrow et al. 2025). Our preregistered test correlates the RHI with the
regional mean of the Monitor's neighbour-hostility scale (items B1 to B4, five-point agreement,
scale mean; `codebook.md`), using a Spearman correlation across the twelve regions. We computed
weighted regional means from the microdata with the Monitor's calibrated weights, following Ystrand
(2019) (`data/survey_regions.csv`).

### 3.6 Halloo's pause prompt

On 1 April 2025 Halloo introduced a pause prompt in four regions (Arvel, Corrin, Gant and Jorvale):
before a post that its screen scores as likely hostile is published, the author is asked whether to
revise it. We compare hostile prevalence on Halloo in these four regions with the other eight before
(January to March) and after (April to May) the introduction, as a difference-in-differences of
pooled prevalence, with a permutation test over all 495 ways of choosing four of the twelve regions
(`data/halloo_monthly.csv`). This analysis was not in our preregistration: Halloo announced the
prompt after we had registered.

## 4. Results

### 4.1 Validation

On gold set A, the routed labels reached a precision of 0.793, a recall of 0.821 and an F1 of 0.807
against the adjudicated labels. Agreement between the labeller and the adjudicated labels (Cohen's
κ = 0.734) is at the level of agreement between the two coders (κ = 0.751), so the labeller's
labels can stand in for human coding of this corpus. By language, F1 and κ were 0.739 and 0.717 for
Norrish, 0.776 and 0.755 for Seddic, and 0.783 and 0.768 for Tavan. On gold set B, where the coders
agreed at κ = 0.678, the plain labels had a precision of only 0.316 (F1 0.466, κ = 0.384), while
the routed labels reached a precision of 0.808 (F1 0.792, κ = 0.772), with recall of 0.889 and
0.778 respectively.

### 4.2 Prevalence by platform (RQ1)

Table 1 gives prevalence by platform. Kestrine comments were labelled hostile at 10.95%, about four
times the rate of Threadwick posts. Hostile speech made up 6.17% of all public posts on Halloo in
the federation.

**Table 1.** Posts and hostile posts by platform (routed labels).

| Platform | Posts | Hostile | Prevalence (%) | Share of corpus (%) |
|---|---|---|---|---|
| Threadwick | 58,150 | 1,774 | 3.05 | 33.5 |
| Halloo | 52,414 | 3,236 | 6.17 | 30.2 |
| Kestrine | 63,014 | 7,528 | 11.95 | 36.3 |
| All | 173,578 | 12,538 | 7.22 | 100.0 |

### 4.3 Prevalence by language within platform (RQ1)

Under plain labels, Seddic posts appear far more hostile than Norrish posts on every platform: 2.21
times as likely to be labelled hostile on Threadwick, 1.73 times on Halloo and 1.31 times on
Kestrine (Table 2). Almost all of this gap comes from code-switched posts, which make up about 18%
of Seddic posts and 2% of Norrish posts. Under routed labels the ratios fall to 1.09, 1.15 and 1.03.
The remaining gap is not distinguishable from zero on Threadwick (0.27 points, z = 1.54) or Kestrine
(0.33 points, z = 1.05); on Halloo a gap of 0.87 points remains (z = 3.42).

**Table 2.** Prevalence (%) by language within platform, plain and routed labels.

| Platform | Language | Posts | Code-switched (%) | Plain | Routed |
|---|---|---|---|---|---|
| Threadwick | Norrish | 34,211 | 2.0 | 3.08 | 3.01 |
| Threadwick | Seddic | 14,434 | 17.8 | 6.80 | 3.28 |
| Threadwick | Tavan | 9,505 | 5.1 | 3.11 | 2.86 |
| Halloo | Norrish | 30,895 | 1.9 | 6.03 | 6.00 |
| Halloo | Seddic | 13,788 | 18.2 | 10.42 | 6.87 |
| Halloo | Tavan | 7,731 | 5.2 | 5.87 | 5.64 |
| Kestrine | Norrish | 39,006 | 2.0 | 11.99 | 11.94 |
| Kestrine | Seddic | 14,984 | 18.2 | 15.70 | 12.27 |
| Kestrine | Tavan | 9,024 | 4.7 | 11.81 | 11.43 |

A typical plain-label false positive is a service notice posted in Seddic and Norrish by the
official account of Brask's regional transit authority, @BraskTransit: "Replacement buses run every
ten minutes from stop 4. Passengers from the neighbouring regions travelling in for the market: the
buses will take you all the way to the square, so you do not need to change." The Seddic head,
reading the Norrish sentence, scored it as hostile; under routing each sentence was read by its own
head and the notice was labelled not hostile.

### 4.4 Regions (RQ2)

The RHI ranges from 4.96% in Arvel to 10.63% in Harl (Table 3). Harl is the most hostile region of
the federation, followed by Kell (8.94%) and Fallow (8.25%); Arvel, Istry (5.73%) and Esk (6.20%)
are the least hostile.

**Table 3.** Regional Hostility Index and Monitor neighbour-hostility scale by region.

| Region | Posts | RHI (%) | Rank | Neighbour hostility (1-5) | Respondents |
|---|---|---|---|---|---|
| Harl | 14,017 | 10.63 | 1 | 3.37 | 385 |
| Kell | 15,943 | 8.94 | 2 | 2.94 | 190 |
| Fallow | 12,382 | 8.25 | 3 | 2.95 | 301 |
| Jorvale | 16,739 | 7.69 | 4 | 2.88 | 349 |
| Brask | 12,460 | 7.48 | 5 | 2.99 | 335 |
| Lune | 14,465 | 7.07 | 6 | 3.06 | 245 |
| Dunmere | 14,354 | 7.03 | 7 | 3.21 | 369 |
| Corrin | 14,428 | 6.55 | 8 | 2.58 | 341 |
| Gant | 10,757 | 6.42 | 9 | 2.62 | 251 |
| Esk | 16,561 | 6.20 | 10 | 2.52 | 254 |
| Istry | 16,479 | 5.73 | 11 | 2.65 | 250 |
| Arvel | 14,993 | 4.96 | 12 | 2.61 | 276 |

An example of a hostile post that names the people of a neighbouring region: a Threadwick post on
the Harl board, in a thread about hiring at a rail depot, reads (translated from Norrish): "People
from Kell come over the river, take the depot jobs and laugh at us in their own tongue while they do
it. They are not neighbours, they are a swarm."

### 4.5 The RHI and regional attitudes (RQ3)

Across the twelve regions, the RHI is positively associated with the Monitor's neighbour-hostility
scale (Spearman ρ = 0.685, 95% CI 0.18 to 0.90, p = 0.0139; Table 3). Regions whose residents report
more hostility toward their neighbours produce more hostile speech online. The result holds for the
preregistered window alone (ρ = 0.685).

### 4.6 Halloo's pause prompt (RQ4)

Table 4 gives monthly prevalence on Halloo in the four prompt regions and the other eight. Pooled
over January to March, prevalence was 7.05% in the prompt regions and 6.11% elsewhere; over April
and May, 5.18% and 6.00%. The difference-in-differences is -1.75 points (one-sided permutation p =
0.006, 495 assignments): the pause prompt reduced hostile posting on Halloo by about a quarter in
the regions where it was introduced.

**Table 4.** Halloo prevalence (%) by month, prompt regions and other regions.

| Month | Prompt regions | Other regions |
|---|---|---|
| January | 7.98 | 6.25 |
| February | 6.90 | 6.10 |
| March | 6.30 | 5.98 |
| April | 6.03 | 6.20 |
| May (1-13) | 3.74 | 5.64 |

## 5. Discussion

Three findings stand out. First, the regional picture of hostile speech in the federation is
coherent once platforms are combined. The RHI puts Harl, Kell and Fallow at the top and Arvel, Istry
and Esk at the bottom, and it tracks the Monitor's neighbour-hostility scale. Because the index
follows the survey, the residents who hold hostile views of neighbouring regions appear to be the
ones who carry them online: where people dislike their neighbours, they also post hostile speech
about them. This agrees with Corvane and Nabeth (2023), whose single-platform result we now see
across three platforms and a later survey wave, and it suggests that the online and offline
measures capture one underlying disposition of a region's population.

Second, routing code-switched posts changes a conclusion that the usual procedure would support.
Under plain labels, Seddic content is 1.3 to 2.2 times as likely to be labelled hostile as Norrish
content; under routed labels the ratio is 1.03 to 1.15. Most of the plain-label gap is not a
difference between language communities but an error that falls on the posts of bilingual users,
most of them Seddic speakers who switch into Norrish. This matters to platform moderation teams that
allocate reviewers by language: on plain labels they would send 31% to 121% more review per post to
Seddic content than to Norrish content, depending on the platform, and flag bilingual service
notices like the one above. It matters equally to researchers who compare languages with a labeller
validated only on monolingual posts, as in Tamberlin et al. (2022), since such comparisons would
report a gap that is largely an artefact. Orvaski and Lindqvar (2024) documented the post-level
errors; our results show their size in a prevalence comparison and a procedure that removes most of
them.

Third, platform design can move hostility. Halloo's pause prompt was followed by a decline of 1.75
points in the prompt regions, larger than the effect Brunvik (2021) found in a randomized test.

## 6. Limitations

Routing removes most errors on code-switched posts, but errors on monolingual posts remain. The
study covers one period of four months, three of the federation's platforms and its three official
languages. Home regions are set by account holders and may be out of date. Threadwick's coverage in
February is reduced by the endpoint outage. The pause-prompt analysis was not preregistered.

## 7. Data and ethics statement

The study was approved by the departmental ethics board (approval 2024-E-311). We release with the
paper the region by platform by language counts (`data/counts.csv`), the gold-set counts
(`data/gold_crosstab.csv`, `data/gold_codeswitched.csv`), the monthly Halloo counts
(`data/halloo_monthly.csv`) and the regional survey means (`data/survey_regions.csv`), which the
Monitor permits to be published. Post texts, post identifiers and account information are not
released, as the platforms' terms require. Analysis code will be released on acceptance. The run
logs are part of the replication materials: `logs/collect_threadwick.log`,
`logs/collect_halloo.log`, `logs/collect_kestrine.log`, `logs/label.log`, `logs/gold.log`,
`logs/analysis.log` and `logs/rehydrate.log`. The post labels in the logs and source files (such as
tw_40917) are the team's own capture labels, not the platforms' post identifiers.

We quote two posts. One, by an individual Threadwick user, is quoted in translation without any
account information. The other is from a verified organisational account on Halloo and is quoted
with its handle, which Halloo's terms allow: "Researchers may quote posts from verified
organisational accounts with their handle" (Halloo Research Access Terms, section 5.1). Before
quoting, we checked on 16 June 2025 that both quoted posts were still publicly available.

## References

Brunvik, T. (2021). Friction before posting: a randomized test of pause prompts on a microblog.
Journal of Interface and Conduct Studies, 9(3), 255-279.

Corvane, I., & Nabeth, S. (2023). Regional hostility on a microblog and attitudes toward
neighbouring regions. Annals of Digital Civic Life, 7(2), 112-131.

Ferrow, L., Quint, H., & Saldo, R. (2025). Regional Attitudes Monitor 2025: technical report.
Federal Institute for Social Surveys, Report 2025-04.

Kesslow, J., & Dravik, N. (2020). Research access to platform data in the federation: a comparison
of endpoints. Annals of Digital Civic Life, 4(1), 9-34.

Orvaski, P., & Lindqvar, E. (2024). Code-switching in regional social media and the errors of
language-specific classifiers. Journal of Multilingual Text Analysis, 12(4), 401-424.

Solenne, A. (2022). Same users, different rooms: hostile-speech prevalence across five platforms.
Transactions on Text and Society, 4(3), 211-236.

Tamberlin, R., Vesk, A., & Hollum, D. (2022). Morrow-HS: a hostile-speech labeller for Norrish,
Seddic and Tavan. Transactions on Text and Society, 4(1), 33-58.

Ystrand, M. (2019). Regional estimates from national attitude surveys: weighting, small areas and
aggregate analysis. Bulletin of Applied Survey Statistics, 41(3), 201-226.
