# First Reader, Not Final Judge: How Volunteer Moderators Work with AI Filters

## Abstract

Discussion platforms increasingly offer volunteer moderators automated filters that flag or remove content before any person sees it. We ask how moderators fold these tools into their routines, how they communicate AI-assisted decisions to the members of their communities, and how removals changed after a filter was switched on. We interviewed 18 volunteer moderators on the discussion platform Burrowly and analysed the moderation logs of six of their communities for eight weeks before and eight weeks after each enabled the platform's filter, Sentrel. Moderators described the filter as a first reader that sorts routine material from cases that need a person, and they spent sustained effort tuning its sensitivity to their community's vocabulary. Removal rates per 1,000 posts were higher after adoption in all six communities, and the mix of removals shifted away from spam toward harassment and off-topic content. We discuss implications for the design of moderation tools.

## 1. Introduction

Most online communities are governed by volunteers. They write the rules, remove what breaks them, and settle the disputes that follow, usually without pay and often without much recognition from the platforms whose content they maintain (Halvorsen and Adeyemi-Clarke 2021). Over the past few years, platforms have begun to offer these volunteers automated tools: filters that score each new post and hold or remove those that look like spam, harassment or other rule violations. On Burrowly, a large discussion platform organised into topic boards, the built-in filter Sentrel became available to every board in 2024 as an opt-in feature with a single sensitivity setting.

Platforms present such tools as relief for overstretched moderators. Whether they deliver that relief, and what they change about the work, is less clear. A filter that removes content on its own changes who makes decisions, how errors are found, and what members experience when their post disappears. To our knowledge, this is the first study to pair moderators' own accounts of AI-assisted moderation with the moderation logs of the communities they run.

We address three research questions:

- **RQ1.** How do volunteer moderators integrate AI filters into their moderation routines?
- **RQ2.** How do moderators communicate AI-assisted moderation decisions to the members of their communities?
- **RQ3.** How did the volume and composition of removals change after communities adopted an AI filter?

## 2. Related work

**Moderation as volunteer labour.** Halvorsen and Adeyemi-Clarke (2021) surveyed over a thousand volunteer moderators and found that the work is unevenly distributed within teams and that routine "cleaning" crowds out the "hosting" work moderators value most. Exposure to distressing material was common and associated with thoughts of stepping down. Szabo-Linde and Mairead (2022) found that moderators describe rule ambiguity as a main source of stress, and that removals under loosely worded rules were reversed on appeal far more often than others.

**Automated filters in communities.** Platform-provided filters are typically trained on general data and then applied to communities with their own vocabularies. Ishikawa-Moreau (2023) audited one such filter in twelve hobby communities and found that 29% of flagged posts broke no community rule, with false positives concentrated in image-heavy posts and in domain vocabulary that resembles harmful language. Adoption of these tools is not driven only by volume. Counterintuitively, smaller communities were more likely than large ones to switch such filters on, apparently because they had fewer moderators to share the work (Vantongeren and Mbeki 2022). Where filters are adopted, the evidence suggests they lighten the load: automated filters cut moderators' total workload by roughly a third in the months after adoption (Okonkwo-Bright 2023).

**Explaining removals.** Members who are told why their post was removed judge the removal as fairer and are less likely to have a later post removed (Rasmussen-Oduya 2024). The same study noted that moderators found automated removals harder to explain, which motivates our second research question.

## 3. Method

### 3.1 Participants and interviews

We recruited moderators through a pinned call in Burrowly's moderator help board and through snowball referrals. Eighteen moderators took part (10 men, 7 women, 1 non-binary), each moderating at least one board that had enabled Sentrel for at least three months. Their moderation experience ranged from 1 to 12 years (median 4). All 18 used Sentrel; seven also used a general-purpose chatbot for tasks such as drafting rules posts. Semi-structured interviews were held over video between February and May 2025 and lasted a median of 52 minutes (range 38 to 71). The protocol covered how participants set up and used the filter, how they handled its errors, and how they dealt with members' questions about removals. At the end of each interview, participants rated their trust in the filter's decisions on a single item from 1 (not at all) to 5 (completely).

Interviews were transcribed and analysed with reflexive thematic analysis (Ardley 2019). The first author coded all transcripts; codes and candidate themes were discussed in weekly meetings with the second author and revised against the full data set. Following Ardley (2019), we report the number of participants contributing to each theme as a descriptive aid, not as a measure of importance.

### 3.2 Moderation logs

Six participants, each from a different board, agreed to export their board's moderation log. For each board we took the eight weeks before and the eight weeks after the date Sentrel was enabled, and counted posts and removals (by moderators or by the filter) in each window. Because the boards differ greatly in size, we compare removal rates per 1,000 posts. We tested whether the rate ratio (after over before) differed from one across boards with an exact Wilcoxon signed-rank test on the log rate ratios and, as a check, a one-sample t-test on the same values.

To characterise what was removed, we exported the text of each removed message together with the moderator's removal note and coded each removal into one of five categories (spam, harassment, off-topic, misinformation, other) with the large language model Corvex-3, accessed through the Quorvane API with a fixed prompt containing the category definitions and two examples per category. To check the model's coding, two authors independently coded a random sample of 300 removals and resolved disagreements by discussion; the model agreed with the resolved human codes on 89.0% of them (Cohen's κ = 0.83).

### 3.3 Ethics

The study was approved by our university's research ethics board. Moderators gave written informed consent to be interviewed and to share their board's moderation log. We refer to moderators by participant number and to boards by topic only.

## 4. Results

### 4.1 The filter as first reader

Fifteen of the 18 moderators described the filter as a first reader: a pass over every new post that separates routine material from cases that need human judgement. For P02, who moderates a gardening board before an early work shift, the change was one of timing as much as volume: "It reads everything before I'm awake. By the time I open the queue it has already sorted the obvious junk from the stuff that needs a person." Moderators differed in how much they let the filter act alone. Some allowed it to remove content without review; others kept it on a short leash: "I never let it delete anything on its own; every removal sits in the queue until one of us has looked at it" (P07).

Moderators also compared the filter to human colleagues, not always to the colleagues' advantage. A moderator of a local news board valued its consistency during contested local elections: "Honestly, the filter is a better moderator than half my team, and I would tell them that to their faces" (P09). Asked at the end of the interview how far they trusted the filter's decisions, participants gave moderate ratings (M = 3.42, SD = 1.04, median 4).

### 4.2 Tuning the threshold

Eleven moderators described ongoing work to tune the filter's single sensitivity setting to their board. The default setting removed legitimate posts that resembled advertising or used vocabulary that sounds harmful out of context, as Ishikawa-Moreau (2023) also found. P05, who moderates a tabletop games board, described a slow descent: "We started at the default and it was pulling people's dice photos as spam. I dragged the slider down a notch every week until the complaints stopped." Loosening the setting had its own cost. On a parenting board, P14 kept a paper tally of false removals and spam that got through and moved the setting with it: "Every time I loosen it, the crypto guys are back within a day." No participant had received guidance from the platform on what the setting's levels meant; tuning was learned by trial and error and usually fell to a single moderator.

### 4.3 Offloading the worst content

Nine moderators said the filter shielded them from the most distressing material. A moderator of a true-crime board, who had spent two years removing graphic images by hand, doubted they would still be moderating without the image hold: "The filter took the part of the job that was eating me alive and left me the part I actually signed up for" (P03). On a cycling board where heated threads had escalated into the posting of drivers' home addresses, P16 accepted the filter's errors as the price of not reading such threads to the end: "It is not perfect, but I would rather apologise for a wrong removal than read another one of those threads."

The members on the other side of those errors saw it differently. As one long-standing member of the cycling board wrote in a public thread after the rollout, "The bot removed my repair guide three times and no human ever answered my appeal" (@spokewrench_lou).

### 4.4 Removals before and after adoption

Table 1 shows posts, removals and removal rates for the six boards. The removal rate per 1,000 posts was higher after adoption in every board (exact Wilcoxon signed-rank test on the log rate ratios, W = 0, p = .031). The geometric mean rate ratio was 1.33, but the increase was uneven: in the cycling board the removal rate rose by 211.8%, from 12.9 to 40.3 removals per 1,000 posts, while in the other five boards the increase ranged from 4.1% to 23.9%. Because the cycling board dominates the mean, the one-sample t-test on the log rate ratios did not reach significance (t(5) = 1.63, p = .164). P16 attributed the cycling board's jump to a wave of stolen-bike resale listings in the same weeks and to the filter's sensitivity to argumentative threads.

**Table 1.** Posts and removals in the eight weeks before and after each board enabled Sentrel.

| Board | Posts before | Removals before | Rate before | Posts after | Removals after | Rate after | Change |
|---|---|---|---|---|---|---|---|
| Gardening (C1) | 12,480 | 312 | 25.0 | 12,950 | 401 | 31.0 | +23.9% |
| Tabletop games (C2) | 8,320 | 166 | 20.0 | 8,710 | 198 | 22.7 | +13.9% |
| Local news (C3) | 21,540 | 754 | 35.0 | 22,030 | 803 | 36.5 | +4.1% |
| Aquarium keeping (C4) | 5,960 | 83 | 13.9 | 6,120 | 94 | 15.4 | +10.3% |
| Parenting (C5) | 15,210 | 487 | 32.0 | 14,880 | 512 | 34.4 | +7.5% |
| Cycling (C6) | 4,410 | 57 | 12.9 | 4,590 | 185 | 40.3 | +211.8% |
| All boards | 67,920 | 1,859 | 27.4 | 69,280 | 2,193 | 31.7 | |

*Rates are removals per 1,000 posts.*

The composition of removals also changed. Across the six boards, the share of removals coded as spam fell from 61.2% to 44.0%, while the shares coded as harassment (15.4% to 18.3%), off-topic (16.2% to 22.7%) and misinformation (4.6% to 7.8%) rose. Moderators' accounts are consistent with this shift: with the filter catching routine spam early, more of the removals that remained in the logs concerned contested content.

## 5. Discussion

Our first question asked how moderators integrate AI filters into their routines. The answer is that the filter has become a first reader rather than a final judge. Moderators let it sort, and in some boards let it act, but they kept the judgement calls for themselves and spent real effort calibrating its single setting to their board's vocabulary. That calibration work is invisible to the platform, falls on one person, and is done without information about what each level of the setting will do. The pattern was consistent across our participants, which suggests that moderators of online communities in general now treat automated filters as a first pass that frees them for the work they care about.

Our third question asked how removals changed. Removal rates rose in all six boards, and the mix moved from spam toward harassment and off-topic content. We read this as a shift in where moderators' attention goes rather than as evidence that the boards became more hostile: once the filter absorbs routine spam, what remains for people is the contested material.
For platform design, filters should show moderators what each sensitivity level would remove before it is applied, and the image hold that shielded P03 from graphic material should be the default.

## 6. Limitations

Our participants were volunteers recruited through a moderator help board and by referral, and they had all kept the filter switched on for at least three months; moderators who tried the filter and abandoned it are absent. The log analysis covers six boards whose moderators agreed to share them, over a short window, with no comparison boards that did not adopt the filter, so the changes in Table 1 cannot be attributed to the filter alone. The trust rating is a single item. Finally, we studied one platform and one filter.

## References

Ardley, T. (2019). Doing reflexive thematic analysis: A practical guide for social researchers. *Methods in Qualitative Inquiry*, 12(4), 401–428.

Halvorsen, B., and Adeyemi-Clarke, T. (2021). Unpaid and unseen: The labor of volunteer community moderation. *Journal of Networked Communities*, 9(2), 115–139.

Ishikawa-Moreau, R. (2023). False positives in platform-provided moderation filters: Evidence from hobby communities. In *Proceedings of the Workshop on Content Moderation Research* (pp. 45–57).

Okonkwo-Bright, I. (2023). Where did the time go? Moderator time diaries before and after an automated filter rollout. In *Proceedings of the Conference on Community Systems* (pp. 212–224).

Rasmussen-Oduya, K. (2024). Telling people why: Removal explanations and perceived fairness in online communities. *Journal of Online Trust and Safety*, 3(1), 77–98.

Szabo-Linde, D., and Mairead, C. (2022). Rules in practice: Pairing moderator interviews with community moderation logs. *New Media Governance*, 4(1), 33–58.

Vantongeren, P., and Mbeki, L. (2022). Who switches the filter on? Community size and the adoption of automated moderation. *Social Platforms Quarterly*, 7(3), 201–219.
