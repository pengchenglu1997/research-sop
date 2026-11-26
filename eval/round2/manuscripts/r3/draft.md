# Measuring the Intensity of Peer Support: Model Annotation of a Kidney-Disease Forum Archive

## Abstract

Peer-support forums are where many people with a chronic illness turn between clinic visits, yet research on them mostly counts which kinds of support are given and says little about how much. We introduce a support-intensity index (SII) that combines three model-coded ordinal items (warmth, specificity and follow-through) into a single score for every reply, and apply it to the archive of Lanternfield, a peer-support forum for people with chronic kidney disease. A language model annotated 21,377 replies in 4,812 threads posted between 2019 and 2022 against a codebook of five support types; its labels agreed with adjudicated human labels on a gold set of 240 replies as closely as two human coders agreed with each other. Across Lanternfield, informational support appears in 52.3% of replies and emotional support in 41.2%. Following a preregistered plan, we find that threads opened by newcomers are more likely than threads opened by veterans to receive emotional support in their first reply (45.9% against 43.0%). The SII shows that support is not spread evenly: Dialysis threads receive support twice as intense as threads about diet and fluids, and newcomers' threads receive support 36% more intense than veterans'. The annotated dataset and the codebook will be released on acceptance.

## 1. Introduction

People living with chronic kidney disease manage a demanding regime of diet, fluids, medicines and, for many, dialysis, with only occasional contact with their clinical teams. Support from other people matters for how well they manage: in a survey of renal outpatients, perceived emotional support was associated with better adherence to diet and fluid advice (Lanchester 2016). Online peer-support forums are one of the few places where such support is available at any hour, from people who have lived through the same treatments.

Research on these forums has built a reliable vocabulary for the kinds of support members give one another: informational, emotional, esteem, network and tangible (Illingsworth and Pemberly 2020). What it lacks is a way to say how much support a reply gives. A reply that says "sorry to hear that" and a reply that stays with a frightened newcomer's fear for several paragraphs, asks a follow-up question and promises to check in tomorrow are both coded as emotional support. The type is the same; the intensity is not.

This paper makes three contributions. First, and principally, we introduce the support-intensity index (SII), which scores every reply on three ordinal items and combines them into one number that can be compared across threads, subforums and groups of members. Second, we show that a language model can annotate a forum archive against a support-type codebook as reliably as a trained human coder, which makes such measurement possible at the scale of a whole archive. Third, we use both to describe the support given on Lanternfield, a forum for people with chronic kidney disease run by the Halden Kidney Trust.

We ask three research questions:

- **RQ1.** Which kinds of support do Lanternfield members give one another, and in what proportions?
- **RQ2.** Are threads opened by newcomers more likely than threads opened by veterans to receive emotional support in their first reply? (preregistered as H1)
- **RQ3.** How does the intensity of support, measured by the SII, differ between subforums and between newcomers and veterans?

## 2. Related work

**Kinds of support in online health communities.** Coding schemes for online support have multiplied; Illingsworth and Pemberly (2020) consolidated 64 of them into five types with decision rules for the boundaries coders most often disagree on, and showed that replies routinely mix types, so that prevalence is best reported as the share of replies in which each type is present. We adopt their typology and their multi-label rule.

**Newcomers and the first reply.** What happens to a newcomer's first thread predicts whether the newcomer stays. Ashby-Kerr (2017) followed 9,850 newcomers across three health forums and found that a first reply within a day, and a first reply containing emotional support, were each associated with posting again. Prior work found that newcomers to patient forums receive more emotional support than established members (Fenwright 2019), and we expected the same at Lanternfield.

**Support and self-management in kidney disease.** Lanchester (2016) surveyed 1,412 renal outpatients and found perceived emotional support associated with adherence, most strongly in the first year after diagnosis and in the first months of dialysis. One respondent in five had received support from other patients, most often in waiting rooms or through online forums. This is the population Lanternfield serves.

**Language models as annotators.** The use of language models to label text has grown quickly in computational social science, from under 2% of papers in 2019 to nearly a quarter in 2022 in the journals surveyed by Velloso-Ruiz and Wrexley (2023). For peer support specifically, Marchbank and Quennell (2022) found that the best of three instruction-tuned models reached agreement with adjudicated human labels within the range of human-human agreement on the same items.

**From codes to scores.** A single coded item is noisy, and multi-item composites are more reliable than single codes when the items measure one construct (Dovecote 2018). The SII applies this logic to the coding of support: rather than rely on a single judgement of how supportive a reply is, it combines three items that each capture one facet of intensity.

**Quoting forum posts.** Verbatim quotations from health forums can usually be traced to the post and its author, and members of health forums often delete posts after a crisis passes (Thornquist 2021). We follow Thornquist's recommendations and the forum's own research terms in what we quote (Section 8).

## 3. Data

Lanternfield is a public peer-support forum for people with chronic kidney disease, operated by the Halden Kidney Trust, a patient charity. Members post in topical subforums; most threads open with a question or an account of a difficult moment and draw several replies from other members. The Trust's staff post through a verified team account.

Through the Trust's research export service we obtained the public threads of five subforums (Newly diagnosed, Living with CKD, Dialysis, Transplant, and Diet and fluids) posted between 1 April 2019 and 31 December 2022, with all their replies and author metadata. The export holds 4,812 threads and 21,377 replies written by 2,914 distinct members. Following the preregistration, a thread's author is a newcomer if the thread is the account's first and the account is less than 30 days old; 2,047 threads were opened by newcomers and 2,765 by veterans (Table 1).

**Deviation from the preregistration.** The preregistered window began on 1 January 2019. The archive retains no threads from before 1 April 2019, because threads posted before the forum's platform migration in March 2019 were not carried over (export log). Our window therefore begins on 1 April 2019. The change shortens the window by three months and could not be avoided.

**Table 1.** Threads by subforum and author status, and threads that received no reply.

| Subforum | Newcomer threads | Veteran threads | Newcomer threads, no reply | Veteran threads, no reply |
|---|---|---|---|---|
| Newly diagnosed | 610 | 212 | 39 | 15 |
| Living with CKD | 498 | 701 | 43 | 49 |
| Dialysis | 402 | 655 | (s) | 37 |
| Transplant | 148 | 331 | <5 | 19 |
| Diet and fluids | 389 | 866 | 48 | 76 |
| Total | 2,047 | 2,765 | 155 | 196 |

*Note.* Cells below 5 are shown as "<5". One further cell in the same column, marked (s), is suppressed so that the small cell cannot be recovered from the column total.

## 4. Method

### 4.1 Codebook

The codebook (supplementary file; version 3, frozen before annotation) has two parts. Part A codes the five support types of Illingsworth and Pemberly (2020) plus a no-support code. A reply may carry several types; the annotator marks all that are present and names one as primary. Part B codes three intensity items on every reply that offers some support, each on four ordered categories: warmth (none, polite, warm, deeply empathic), specificity (none, generic, tailored, detailed) and follow-through (none, open door, check-in, commitment), coded 0 to 3.

### 4.2 Model annotation

Each reply was annotated by Corvane-8B-Instruct, an open-weight instruction-tuned model run locally at temperature 0. The prompt gives the codebook verbatim with four worked examples, then the opening post and the reply to be coded, and asks for structured output with the support types, the primary type and the three intensity codes. The model version and prompt were fixed before the export was opened. The annotation job stopped once, on a memory error at 61% of the corpus, and was resumed from its last verified checkpoint the next morning; all 21,377 replies were annotated, with no reply left unparsed (annotation log).

### 4.3 Validation against human coders

Two coders with experience of peer-support research, trained on a pilot export until they reached κ = 0.80 on a practice set, coded the primary support type of a random gold set of 240 replies, 48 from each subforum. The coders worked independently and did not see each other's labels; disagreements were adjudicated by the first author after discussion with both coders. We report percent agreement and Cohen's κ between the coders and between the model and the adjudicated labels, as preregistered, and compare the prevalence of each primary type under the model's labels with its prevalence under the adjudicated labels.

### 4.4 The support-intensity index

For each reply that offers some support, the SII is the mean of its three intensity codes, so it runs from 0 to 3. A thread's SII is the mean over its coded replies, and the SII of a subforum or a group of members is the mean over its threads. The index was specified in the preregistration as a secondary measure. Because the three items share a scale and each captures one facet of how much a reply gives, their mean summarises intensity in a single number that can be compared directly across groups. A random sample of 250 coded replies with their three item codes is provided with the supplementary material.

### 4.5 Analysis

RQ1 is descriptive: the share of replies in which each type is present. For RQ2 (H1), the unit is the thread and the outcome is whether the first reply by someone other than the opening author contains emotional support; threads with no such reply are excluded, as planned. As preregistered, we tested H1 with a one-sided test of the difference in proportions at α = 0.05, and report the odds ratio with a 95% confidence interval. RQ3 compares SII means.

## 5. Results

### 5.1 Validation

The two coders agreed on the primary type of 89.2% of gold-set replies (κ = 0.86). The model agreed with the adjudicated labels on 90.4% (κ = 0.87). Model-human agreement thus matched human-human agreement, and we treat the model's labels as equivalent to those of a trained coder. The model's labels also reproduce the human prevalence of each primary type to within 1.25 percentage points on average (mean absolute difference over the six codes), which shows that the model captures the mix of support that members give one another and can be relied on for prevalence estimates across the archive.

### 5.2 RQ1: kinds of support

Table 2 gives the share of replies in which each support type is present. Informational support is the most common, followed by emotional support; esteem, network and tangible support are less frequent. Because a reply may carry several types, the five shares sum to more than 100% (128.3%); 89.0% of replies carry at least one type.

**Table 2.** Support types across all 21,377 replies (multi-label).

| Support type | Replies | Share of replies |
|---|---|---|
| Informational (INF) | 11,180 | 52.3% |
| Emotional (EMO) | 8,807 | 41.2% |
| Esteem (EST) | 3,976 | 18.6% |
| Network (NET) | 2,095 | 9.8% |
| Tangible (TAN) | 1,368 | 6.4% |
| At least one type | 19,025 | 89.0% |

On Lanternfield as a whole, then, four replies in ten offer emotional support and more than half offer information. The forum is above all a place where members explain to one another how treatments work, what to ask and where to find help. Members valued that practical help: a dialysis patient, thanking those who had replied to their opening post, wrote that "honestly the advice helped more than knowing someone had read it". The Trust's own staff contribute to this informational core. Replying to a member whose potassium had come back high, the @HaldenTrust_Team account advised that "it is worth asking your unit whether the result has been repeated" and pointed to the Trust's dietitian line.

Newcomers' opening posts are often requests for exactly this kind of guidance. One newly diagnosed member wrote: "I think what I want to know is what the next four months are supposed to look like."

### 5.3 RQ2: emotional support in the first reply

Across all 4,812 threads, the first reply offered emotional support in 44.2% of cases. Table 3 compares newcomers and veterans among threads that received a reply. Newcomers' threads were more likely to receive an emotional first reply (45.9% against 43.0%, a difference of 2.9 percentage points; z = 1.93, one-sided p = 0.027). H1 is supported. By subforum, as the preregistration planned, the newcomer share is at least as high as the veteran share in every subforum (newcomer against veteran threads, rounded to whole percentages so that the suppressed cells of Table 1 cannot be recovered: Newly diagnosed 48% against 43%, Living with CKD 45% against 43%, Dialysis 48% against 47%, Transplant 43% against 43%, Diet and fluids 41% against 40%).

**Table 3.** Emotional support in the first reply, by author status (threads with a reply).

| Author status | Threads with a reply | Emotional first reply | Share |
|---|---|---|---|
| Newcomer | 1,892 | 868 | 45.9% |
| Veteran | 2,569 | 1,104 | 43.0% |
| Odds ratio (95% CI) | | | 1.12 (1.00 to 1.27) |

Veterans' threads that drew emotional replies often came from members whose histories others knew. A long-standing member of the Transplant subforum, back in hospital with a rejection episode, wrote that "when I say 'rejection' to anyone outside this forum they hear the end of the story, and it isn't, or at least I am trying to believe it isn't", and asked only to hear from others who had come through.

### 5.4 RQ3: the intensity of support

Table 4 gives the SII by subforum and author status. Intensity varies more than type prevalence does. Dialysis threads have the highest SII (1.62) and Diet and fluids threads the lowest (0.81): support in Dialysis threads is twice as intense as support in threads about diet and fluids. Newcomers' threads score 1.51 and veterans' 1.11, so newcomers receive support 36% more intense than veterans. The gap of 0.40 points is two fifths of the distance between a polite reply and a warm one, a substantial difference in what a newcomer is offered. The newcomer advantage holds in every subforum, from 0.25 points in Diet and fluids to 0.45 in Newly diagnosed.

**Table 4.** Support-intensity index (0 to 3) by subforum and author status (thread means).

| Subforum | All threads | Newcomer | Veteran |
|---|---|---|---|
| Newly diagnosed | 1.54 | 1.66 | 1.21 |
| Living with CKD | 1.24 | 1.43 | 1.10 |
| Dialysis | 1.62 | 1.85 | 1.48 |
| Transplant | 1.38 | 1.57 | 1.29 |
| Diet and fluids | 0.81 | 0.98 | 0.73 |
| All subforums | 1.28 | 1.51 | 1.11 |

## 6. Discussion

Lanternfield's members give one another a great deal of support, and most of it is informational. That fits what many newcomers ask for, as the opening post we quote illustrates. Emotional support is common too, and it reaches newcomers' first threads slightly more often than veterans', as we expected from earlier work on patient forums.

The SII adds what type counts cannot show: how much a reply gives, not only which kind of support it offers, and the index ranks the subforums on it. Dialysis threads receive the most intense support; threads about diet and fluids, which are mostly practical exchanges about food, the least. Newcomers receive markedly more intense support than veterans in every subforum, which suggests that the forum's members invest more in people who have just arrived.

Methodologically, the index shows what model annotation makes possible. Coding three intensity items on more than twenty thousand replies would take trained human coders months; the model did it over two days. Because the SII is built from a published codebook and an open-weight model run at temperature 0, it can be recomputed exactly and applied to other forums, other conditions and other periods, giving the field a scalable and interpretable measure of support intensity to set beside the established typology of support types. We see the index as a general instrument for the study of online support, and we will release the codebook and the annotated data so that others can apply it.

## 7. Limitations

Lanternfield is one forum, for one condition, run by one charity, and its members are those who choose to write in public; people who only read are invisible to us. The newcomer definition relies on account dates and misses members who return under a new account. The model was validated on primary support type; the three intensity items were not double-coded by humans, and their validity rests on the codebook's anchors. The SII weights the three items equally; other weightings are possible. Our design is observational, and the association between newcomer status and emotional support may reflect differences in what newcomers and veterans write in their opening posts rather than in how members treat them. Finally, the archive begins in April 2019 rather than January 2019 (Section 3).

## 8. Data, ethics and release

The study was approved by our institutional review board (protocol 2023-117) and conducted under the Lanternfield Research Terms (version 4), to which the Halden Kidney Trust admitted us through its research export service. Member handles were replaced with pseudonymous identifiers before analysis. Following Thornquist (2021) and the terms, we quote members only briefly, without handles, and only from posts that were public when we last checked; every quoted post was still public at our last deletion check. Posts by the Trust's verified team account are public statements of the organisation and, as the terms permit (clause 4.3), are quoted with the account's handle.

We will release the annotated dataset: one row per reply, with a salted hash identifier, subforum, author status, the model's support-type labels and the three intensity codes. The file contains no post text and no handles, and posts that the deletion check found to be no longer public are excluded from it. The dataset, the codebook, the prompt and the analysis code will be deposited at an anonymised repository on acceptance. The study was preregistered on the Open Protocol Register (OPR-2023-0417) before the export was requested.

## References

Ashby-Kerr, Hollis. 2017. "The first reply: Response to opening posts and newcomer retention in online support groups." Social Computing Review 9 (4): 301-322.

Dovecote, Magdalen. 2018. "Scores from codes: Building composites from ordinal ratings." In Measurement for the Social and Health Sciences, 2nd ed., 158-189. Harlowe Academic Press.

Fenwright, Odalys. 2019. "Who gets comforted? Newcomer status and emotional replies in five online health forums." Journal of Online Health Communication 11 (2): 141-163.

Illingsworth, Corliss, and Rhian Pemberly. 2020. "A typology of support for online health communities: Five types and their decision rules." Health Communication Methods 6 (1): 22-47.

Lanchester, Priya. 2016. "Perceived support and self-management in chronic kidney disease: A survey of renal outpatients." Journal of Chronic Illness and Care 14 (3): 210-228.

Marchbank, Tobiah, and Ines Quennell. 2022. "Language models as annotators of peer support: Agreement, drift and validation design." Computational Communication Notes 4: 77-101.

Thornquist, Siv. 2021. "Quoting the vulnerable: Verbatim forum posts in health research." Research Ethics in Digital Settings 3 (2): 55-79.

Velloso-Ruiz, Amparo, and Tamsin Wrexley. 2023. "Annotation at scale: Language-model coding in computational social science, 2019-2022." Annual Review of Computational Social Inquiry 2: 1-28.
