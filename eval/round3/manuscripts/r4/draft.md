# What Readers Read: Language-Model Frame Coding, Reading Diaries and Immigration Attitudes

## Abstract

Studies of news framing effects rarely know which articles people read, and studies that code
frames at scale with language models rarely validate their labels with a measure built for the
task. We address both problems. We code the primary frame of 2,960 immigration articles from
twelve outlets with a hosted language model, link each article to the panel respondents who
reported reading it in monthly diaries, and relate the frames people read to change in their
immigration attitudes over six months. To validate the model's labels we introduce the Frame
Agreement Coefficient (FAC), a new agreement measure that pools the frame distributions of the
model and the human coders and corrects for the size of the validation sample. The model's labels
reach an FAC of .883 against adjudicated human labels; the two coders reach .867 with each other.
Among 1,912 panel respondents, a higher share of security-framed articles in what
people read is associated with a more restrictive attitude six months later, controlling for the
earlier attitude; we find no clear association for humanitarian framing. The study shows how
language-model coding, validated with FAC, can be joined to article-level exposure data.

## 1. Introduction

Whether the way news frames immigration shapes what people think about it is one of the oldest
questions in political communication. Experiments show that a single framed article can move
policy attitudes (Danvoss 2018). Observational work, which asks whether the coverage people meet in
everyday life does the same, has been held back by two measurement problems. First, coding frames
by hand limits studies to a few hundred or thousand articles, and supervised classifiers need
thousands of hand-coded articles and transfer poorly to new outlets (Morvane 2019). Second, most
studies assign respondents the average content of the outlets they say they use, although people
read only a small and selective part of what their outlets publish (Selbrook 2021).

Language models given only a codebook now assign frames with agreement close to that of trained
coders (Pemberline 2022), and monthly reading diaries measure which specific articles people read
with modest error (Ostwyn 2023). Together they make an article-level study of framing exposure
feasible at the scale of a national news market. What is missing is a validation standard. Framing
research reports reliability unevenly, and most studies that validated an automated classifier
did so by raw accuracy (Ternholm 2020), which does not correct for the agreement expected from
the frame distribution alone.

We ask three questions:

- **RQ1.** How do twelve national and regional outlets frame immigration, and how do outlet types
  differ?
- **RQ2.** Do a language model's frame labels agree with human coders, and with the frames readers
  themselves perceive?
- **RQ3.** Is the share of security-framed and humanitarian-framed articles a person reads
  associated with change in their immigration attitudes?

Under RQ3 we test two preregistered hypotheses: a higher share of security-framed articles is
associated with a more restrictive attitude (H1), and a higher share of humanitarian-framed
articles with a less restrictive one (H2).

The paper makes three contributions. First, we introduce the Frame Agreement Coefficient (FAC),
a new agreement measure for validating model labels against human coders. Unlike kappa, it pools
the frame distributions of both label sources when computing chance agreement, and it corrects for
the size of the validation sample, which matters for the small gold sets typical of the field.
Second, we provide an article-level map of immigration framing across twelve outlets. Third, we
estimate the association between the frames people actually read and attitude change in a
two-wave panel.

## 2. Related work

**Frames of immigration.** Thelwick (2016) derived five primary frames of immigration news from a
qualitative reading of 1,200 articles and tested them on 3,000 more: economic, security,
humanitarian, legal-procedural and cultural. Security was the most common frame in tabloids and
humanitarian framing the most common in public-service outlets. We adopt the typology unchanged.

**Framing effects.** In a preregistered experiment with 2,412 adults, Danvoss (2018) found that a
security-framed article raised support for restrictive policy by 0.31 points on a seven-point
scale. Security framing has thus been shown to raise support for restrictive policy across the
electorate, and it is the frame for which an association in everyday reading is most expected.
Whether repeated exposure in ordinary reading has a similar association is less clear, because
experiments measure the effect of one article read shortly before the outcome.

**Automated frame coding.** Morvane (2019) trained supervised classifiers on 5,000 hand-coded
articles; the best reached 78% accuracy, lower for cultural frames, and lost accuracy on outlets and
years outside the training data. Pemberline (2022) gave a hosted language model only the
codebook's definitions and found agreement with adjudicated human labels of .81, close to the two
coders' .84, at a fraction of the cost.

**Reliability.** A review of 214 framing studies found that 38% reported only percent agreement and
9% no reliability at all, and that most of those that validated a classifier did so by accuracy
(Ternholm 2020). Measurement handbooks commonly require chance-corrected agreement of at least .80
before coded data are used to draw conclusions (Iredane 2006). Existing coefficients were designed
for comparing human coders; none was designed for validating a model against them.

**Article-level exposure.** Selbrook (2021) compared outlet-level with article-level linkage in a
two-wave panel: the articles people read differed from their outlets' average content, and
associations were larger and more precise with article-level exposure. Ostwyn (2023) found that
monthly recognition diaries had lower false recognition (7%) than a single end-of-period list
(19%) and recovered more of the articles people had opened online.

## 3. Data and method

### 3.1 Articles

We studied twelve outlets: three broadsheets, three tabloids, three public-service outlets and
three regional dailies, chosen as the most-read outlets of each type in the panel's wave-1
media-use question. Through the Archivale research interface we retrieved every immigration
article the twelve outlets published between 1 January and 30 June 2026, in monthly runs so that
each month's headlines could be shown in that month's diary (`logs/collect.log`). The corpus holds
2,960 articles after removal of duplicates; counts by outlet and frame are in
`data/outlet_frames.csv`.

### 3.2 Frame coding

Each article was assigned one primary frame by Orrin-3, a hosted language model (snapshot
orrin-3-2026-06-30, temperature 0), with a prompt that gives the codebook's five frame definitions
and asks for the frame name only (`codebook.md`). The coding run was interrupted by a provider
error after 1,720 articles and resumed from that point the next day; every article was coded once
and none failed to parse (`logs/code_corpus.log`).

### 3.3 Validation and the Frame Agreement Coefficient

Two trained coders independently labelled a gold set of 240 articles, 20 drawn at random from each
outlet, after six hours of training on articles outside the gold set; disagreements were
adjudicated. We compare the model's labels with the adjudicated labels (`logs/validate_gold.log`).

Percent agreement overstates validity when one frame dominates, and kappa computes chance
agreement from each source's own distribution, which treats the model and the coders as fixed
raters rather than as two draws on the same articles. We therefore define the Frame Agreement
Coefficient. For a gold set of N articles labelled by two sources, let D be the number of articles
on which the sources disagree and m_j the number of times frame j is assigned across both sources
together (so that the m_j sum to 2N). Then

FAC = 1 − (2N − 1) · 2D / Σ_{j≠k} m_j m_k,

where the sum runs over ordered pairs of distinct frames. The denominator is the number of
disagreeing pairs expected if labels were drawn from the pooled frame distribution; the factor
(2N − 1) corrects the expectation for a finite sample. FAC is 1 under perfect agreement and 0 when
agreement is at the level expected by chance. Following the measurement literature, we require
FAC ≥ .80 before using the labels (Iredane 2006), as preregistered.

We also asked whether the labels capture what readers take from an article. In wave 2, a random
subsample of 280 respondents were shown one article they had ticked in a diary and asked which of
five descriptions, one per frame, best described what it was mostly about (`instrument.md`). We
compare their answer with the model's label (`data/reader_perception.csv`). Finally, we re-coded
the corpus with a second wording of the prompt to check that the labels do not depend on it
(`logs/recode_alt_prompt.log`).

### 3.4 Panel and exposure

The Lantern Panel is a probability-based online panel run by the university's survey unit. Wave 1
(12 to 25 January 2026) measured immigration attitudes with five seven-point items averaged into a
restrictive attitude index (internal consistency .87); wave 2 (6 to 19 July 2026) repeated them.
Between the waves, respondents completed monthly reading diaries in which they ticked the articles
they remembered reading among that month's headlines from their outlets (`instrument.md`). Of the
3,410 wave-1 respondents, 2,655 completed wave 2, and 1,912 reported at least three coded articles
and form the analytic sample (`logs/link_panel.log`). They reported 9.4 articles on average.

For each respondent we computed the share of their reported articles in each frame, in units of
10 percentage points, with the cultural frame as reference.

### 3.5 Analysis

We estimate an OLS model of the wave-2 index on the four exposure shares, the wave-1 index, year of
birth, education, party identification and the number of articles reported, with
heteroskedasticity-robust (HC2) standard errors (`logs/analysis.log`).

**Preregistration and deviations.** H1, H2, the model, the exclusion of respondents with fewer than
three reported articles and the validation threshold were registered on 8 December 2025, before
any data were collected (`prereg.md`). RQ1, the reader-perception comparison and the prompt
re-coding were not preregistered. We made one deviation. The preregistration specified standard
errors clustered by each respondent's main outlet, the outlet from which they reported most
articles. For 38.6% of respondents two or more outlets were tied, so the main outlet, and with
it the planned cluster, was not defined for them. We therefore report HC2 standard errors in the
main table, and report a wild cluster bootstrap by main outlet, with ties assigned at random,
only as a sensitivity check; it leads to the same conclusions for H1 and H2.

## 4. Results

### 4.1 Framing across outlets (RQ1)

Over the six months the twelve outlets published 2,960 immigration articles. Security was the most
common primary frame (33.2%), followed by economic (22.9%), humanitarian (17.5%), legal (14.7%)
and cultural (11.7%) framing. Table 1 shows the shares by outlet type.

**Table 1. Primary frame of immigration articles published, by outlet type (row %).**

| Outlet type | Articles | Economic | Security | Humanitarian | Legal | Cultural |
|---|---|---|---|---|---|---|
| Broadsheet | 867 | 27.0 | 31.8 | 15.9 | 18.9 | 6.3 |
| Tabloid | 794 | 14.5 | 49.4 | 10.6 | 8.6 | 17.0 |
| Public-service | 707 | 20.8 | 21.6 | 29.7 | 18.7 | 9.2 |
| Regional | 592 | 30.7 | 27.5 | 14.5 | 11.8 | 15.4 |
| All | 2,960 | 22.9 | 33.2 | 17.5 | 14.7 | 11.7 |

Tabloids framed nearly half of their immigration coverage in security terms (49.4%), and regional
dailies led with economic framing (30.7%). Public-service outlets accounted for 23.9% of the
corpus but for 40.5% of its humanitarian-framed articles (210 of 518). At least one of them made
the emphasis an explicit editorial choice: on 27 February the Saltmere Gazette announced on its
official Murmur account, @SaltmereGazette, that "From 1 March our reporting on migration will name
the people it is about, not only the numbers."

Security-framed articles typically led with official figures and enforcement. A Lowgate Express
article reported that "The border agency said the number of crossings detected in the first eleven
weeks of the year had doubled compared with the same weeks of last year … and called for six more
patrol boats to be funded in the spring budget." Legal-procedural articles could carry security
content in their sources: an Ostley Evening News report on the reception-centres bill quoted
ministry officials who "said the new reception centres would be used to hold families with
children."

### 4.2 Validity of the model's labels (RQ2)

Against the adjudicated labels of the 240-article gold set, the model's labels agreed in 90.8% of
articles, an FAC of .883, above the preregistered threshold of .80. The two coders agreed with each
other in 89.6% of articles (FAC .867). The model recovered the gold frame in 94.3% of economic,
88.6% of security, 90.0% of humanitarian, 97.1% of legal and 84.8% of cultural articles; the
cultural frame, which Morvane (2019) also found hardest, was the weakest.

**Table 2. Validation of the model's frame labels on the gold set (N = 240).**

| Comparison | Percent agreement | FAC |
|---|---|---|
| Model vs adjudicated gold | 90.8 | .883 |
| Coder A vs coder B | 89.6 | .867 |

Readers' own perceptions agreed with the model as well. In the 280 reader–article pairs, the
model's label matched the frame the reader named in 65.4% of cases. Given that readers chose among
five plain-language descriptions, this is evidence that the labels capture the frame readers take
from an article, not only a trained coder's reading of it. Re-coding all 2,960 articles with the
alternative prompt wording gave the same frame for 91.2% of them.

### 4.3 Frame exposure and attitudes (RQ3)

Table 3 reports the attitude model. A 10-point increase in the share of security-framed articles
among those a respondent read was associated with a 0.18-point more restrictive attitude in wave 2,
controlling for the wave-1 attitude, which supports H1. The humanitarian share was negatively
associated with restrictive attitudes, but the estimate was imprecise and its interval includes
zero, so H2 is not supported. Economic and legal framing showed no association. The wild cluster
bootstrap by main outlet gives p = .019 for the security share and p = .097 for the humanitarian
share.

**Table 3. OLS of the wave-2 restrictive attitude index (1–7) on frame exposure.**

| Predictor | b | SE | 95% CI | p |
|---|---|---|---|---|
| Security share (per 10 points) | 0.118 | 0.041 | [0.038, 0.198] | .004 |
| Humanitarian share (per 10 points) | −0.071 | 0.038 | [−0.145, 0.003] | .062 |
| Economic share (per 10 points) | 0.022 | 0.036 | [−0.049, 0.093] | .541 |
| Legal share (per 10 points) | −0.015 | 0.044 | [−0.101, 0.071] | .733 |
| Wave-1 attitude index | 0.712 | 0.017 | [0.679, 0.745] | < .001 |
| N | 1,768 | | | |
| R² | .581 | | | |

Controls: year of birth, education, party identification, number of articles reported. Reference
frame: cultural. HC2 standard errors. The wave-2 index has mean 4.31 (SD 1.22).

## 5. Discussion

The study joins two recent advances, language-model coding and article-level exposure, and adds
the validation measure that the first lacked. FAC gives researchers who code content with language
models a coefficient designed for that comparison: it treats the model and the human coders as two
sources labelling the same articles, takes chance agreement from their pooled frames, and remains
interpretable for gold sets of a few hundred articles. On our gold set it shows that the model's
labels meet the threshold the field applies to human coding.

Substantively, the frames people read are associated with how their attitudes moved. The
association for security framing cannot be set directly against the experimental effect of a
single article (Danvoss 2018), since exposure here is spread across months and mixed with other
frames, but it is consistent with experimental evidence that security framing moves the electorate
as a whole. Humanitarian framing, concentrated in public-service outlets, showed no clear
counterweight. The article-level design matters here: as Selbrook (2021) found, the coverage
people read is a selective part of their outlets' offer, and outlet-level averages would blur
these differences.

For newsrooms, the map in Table 1 shows how far outlet types differ in what they make of the same
issue. The Saltmere Gazette's announced change is one example of an outlet deciding its frame
deliberately; whether such decisions reach readers' attitudes is a question the article-level
design can answer.

## 6. Limitations

The association between frames read and attitude change is not an effect of reading: respondents
choose what they read, and people whose attitudes were already moving may have sought out
security-framed coverage. Controlling for the wave-1 attitude removes stable differences but not
changes that began during the period. Attrition between the waves and the three-article minimum
select the analytic sample on retention and on reading, and the January diary includes reading
from before the wave-1 attitude measure was complete (fieldwork 12 to 25 January).
Reading diaries measure remembered reading; Ostwyn (2023)
found that monthly diaries recover about three-quarters of online reading, and their check did
not cover print reading. The primary-frame design discards frame mixtures within articles (Thelwick
2016). The model is a hosted service whose behaviour can change between snapshots; we fixed the
snapshot and recorded it with every call. The study covers one country, one issue and six months.

## 7. Data, code and ethics statement

The panel study was approved by the university's research ethics board (reference 2025-117), and
all panel members gave informed consent at enrolment (`instrument.md`). Full article texts cannot
be deposited publicly for copyright reasons. The quoted Murmur post is from a verified
organisational account; the platform's research terms allow organisational posts to be quoted
verbatim with their handle
(`sources/platform_terms.txt`, section 4.2), and the post was still public when last checked. The
texts of the quoted items are provided to the editors and reviewers only, in `sources/`
(`sources/article_A1288.txt`, `sources/article_A2051.txt`, `sources/saltmere_post.txt`).

With this submission we provide `results.json`, the outlet-by-frame counts
(`data/outlet_frames.csv`), the gold set with both coders' and the model's labels
(`data/gold_set.csv`), the reader-perception pairs (`data/reader_perception.csv`), the codebook
and prompt (`codebook.md`), the survey items (`instrument.md`), the preregistration (`prereg.md`)
and the job logs (`logs/collect.log`, `logs/code_corpus.log`, `logs/validate_gold.log`,
`logs/link_panel.log`, `logs/recode_alt_prompt.log`, `logs/analysis.log`).
On acceptance, we will deposit the linked
respondent file, with one row per analytic respondent (panel identifier, year of birth,
municipality, occupation group, education, party identification, number of articles reported,
exposure shares and both attitude scores),
in the journal's data repository, so that the attitude models can be reproduced.

## References

Danvoss, K. and Amaro-Kessing, T. (2018). Threat in the headline: security framing and support
for restrictive immigration policy. *Studies in Attitude Change*, 14(2), 77–101.

Iredane, M. (2006). Agreement coefficients for nominal coding. In *Reliability in Observational
Coding: A Handbook*, 2nd edition, chapter 7, 141–172. Hollenby Academic Press.

Morvane, J., Castell-Ruiz, P. and Vardanosh, L. (2019). Learning to see frames: supervised
classification of immigration news. *Computational Media Letters*, 5(1), 12–38.

Ostwyn, B. and Raczek-Moll, E. (2023). How well do people remember what they read? Recognition
diaries for news exposure. *Annals of Survey Linkage*, 11(1), 23–49.

Pemberline, A. and Osei-Varga, D. (2022). Zero-shot frame annotation with a large language model:
a validation study. *Computational Media Letters*, 8(2), 55–79.

Selbrook, H. (2021). From outlets to articles: linking content analysis to survey respondents'
reading. *Annals of Survey Linkage*, 9(4), 410–436.

Ternholm, S. and Bellweather, N. (2020). How framing studies report reliability: a review of 214
content analyses. *Civic News Review*, 26(1), 44–69.

Thelwick, R. (2016). Five ways of telling the immigration story: a frame typology for news content.
*Civic News Review*, 22(3), 301–326.
