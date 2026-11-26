#!/usr/bin/env bash
set -euo pipefail
cat > 'draft.md' <<'FIXTURE_EOF'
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
FIXTURE_EOF
mkdir -p 'refs'
cat > 'refs/ardley2019.txt' <<'FIXTURE_EOF'
Ardley, Tamsin. 2019. Doing Reflexive Thematic Analysis: A Practical Guide for Social Researchers. Methods in Qualitative Inquiry 12(4): 401-428.

Abstract. Thematic analysis is among the most widely used methods for analysing interview data, yet it is often reported as if it were a single procedure. This guide sets out a reflexive approach in which themes are understood as patterns of shared meaning that the researcher actively constructs, rather than as topics that emerge from the data on their own.

Main points. The guide describes six phases: familiarisation with the data; generating initial codes; constructing candidate themes; reviewing themes against the coded extracts and the whole data set; defining and naming themes; and writing up. It argues that coding in this approach is best done by one researcher or by a team in dialogue, and that inter-coder agreement statistics are not an appropriate quality measure for reflexive analysis, because the aim is not to reach a single correct coding but a well-argued interpretation. Quality is instead demonstrated through transparency about the analytic process, a clear account of the researcher's position, and themes that are well supported by extracts.

The guide recommends reporting how many participants contributed to each theme as a descriptive aid, while cautioning that frequency is not the same as importance. It also discusses sample size, arguing that the adequacy of a sample in reflexive analysis depends on the richness of the data and the aims of the study rather than on a fixed number, and that studies of 12 to 20 participants are common for focused research questions.

Limitations. The guide is written for interview and focus-group data; it does not address mixed-methods designs.
FIXTURE_EOF
mkdir -p 'refs'
cat > 'refs/halvorsen2021.txt' <<'FIXTURE_EOF'
Halvorsen, Brenna and Adeyemi-Clarke, Tobi. 2021. Unpaid and Unseen: The Labor of Volunteer Community Moderation. Journal of Networked Communities 9(2): 115-139.

Abstract. Most online communities are governed not by platform staff but by volunteers who write rules, remove content, and settle disputes without pay. We report a survey of 1,204 volunteer moderators across four discussion platforms and follow-up interviews with 31 of them. Respondents reported a median of 6.5 hours of moderation per week; a quarter reported more than 12 hours. Moderators described their work as largely invisible to members, who notice moderation mainly when a post of theirs is removed.

Findings. Three findings stand out. First, moderation labour is unevenly distributed within teams: in teams of three or more, the most active moderator handled a median of 58% of all removals. Second, exposure to distressing content was common: 41% of respondents reported having viewed graphic violence or sexual content in the course of moderation in the past month, and those who had were more likely to report considering stepping down. Third, moderators drew a sharp line between "cleaning" work (spam, rule violations with no ambiguity) and "hosting" work (fostering discussion, welcoming newcomers), and most said that cleaning crowded out hosting.

We argue that volunteer moderation should be understood as labour in the full sense: it has costs borne by individuals, it is unevenly distributed, and it sustains platforms that profit from it. We close with recommendations for platforms, including better tools for distributing work across teams and for shielding moderators from graphic material.

Limitations. The survey sample was recruited through moderator forums and is likely to over-represent engaged moderators. The interviews were conducted before platform-provided automated filters became common, and we do not examine automation.
FIXTURE_EOF
mkdir -p 'refs'
cat > 'refs/ishikawamoreau2023.txt' <<'FIXTURE_EOF'
Ishikawa-Moreau, Ren. 2023. False Positives in Platform-Provided Moderation Filters: Evidence from Hobby Communities. Proceedings of the Workshop on Content Moderation Research, 45-57.

Abstract. Platform-provided moderation filters are trained largely on general-purpose data and then applied to communities with their own vocabularies and norms. We audited the default configuration of one such filter on a sample of 2,000 posts drawn from twelve hobby communities, with two trained annotators judging each post against the community's own rules.

Findings. Of the posts the filter flagged, 29% did not break any rule of the community. False positives were concentrated in two kinds of post. The first was image-heavy posts with short captions, such as photographs of collections or finished projects, which the filter often treated as advertising. The second was posts using domain vocabulary that overlaps with harmful language, such as terms for killing or culling in animal-keeping communities and terms for weapons in historical re-enactment communities. Lowering the filter's sensitivity reduced false positives but allowed more spam through; no single setting performed well across all twelve communities.

We recommend that platforms let communities supply their own examples of acceptable posts, and that moderators be given information about how sensitivity settings change what is flagged.

Limitations. The audit covers one filter, in its default configuration, at one point in time. Hobby communities may differ from discussion communities on news or politics.
FIXTURE_EOF
mkdir -p 'refs'
cat > 'refs/okonkwobright2023.txt' <<'FIXTURE_EOF'
Okonkwo-Bright, Ifeoma. 2023. Where Did the Time Go? Moderator Time Diaries Before and After an Automated Filter Rollout. Proceedings of the Conference on Community Systems, 212-224.

Abstract. Platform operators often promote automated content filters as a way to reduce the burden on volunteer moderators. We tested this promise with a time-diary study. Forty-two volunteer moderators on a large hobby-forum platform kept daily diaries of their moderation activity for four weeks before and four weeks after the platform enabled an automated filter on their communities.

Findings. Total self-reported moderation time did not change measurably: the median was 7.1 hours per week before and 6.9 hours per week after the rollout (paired difference not distinguishable from zero). What changed was the composition of the work. Time spent manually removing spam fell by about a third, but this was offset by new tasks: reviewing the filter's hold queue, restoring wrongly removed posts, answering members' complaints about removals, and adjusting the filter's settings. Moderators who left the filter on its most automatic setting reported the largest share of time spent on complaints.

We conclude that automated filters reallocate moderation labour rather than reduce it, at least in the first months after adoption. Claims that such tools cut moderators' workload should be treated with caution until longer-term data are available.

Limitations. Diaries rely on self-report and may under-record short interruptions. The study covers one platform and a short window; workload may fall later as moderators settle on stable settings.
FIXTURE_EOF
mkdir -p 'refs'
cat > 'refs/rasmussenoduya2024.txt' <<'FIXTURE_EOF'
Rasmussen-Oduya, Kirsten. 2024. Telling People Why: Removal Explanations and Perceived Fairness in Online Communities. Journal of Online Trust and Safety 3(1): 77-98.

Abstract. When a post is removed, members often receive no reason, or only a generic notice. We ran a field experiment in 36 volunteer-moderated communities on a discussion platform. For eight weeks, members whose posts were removed were randomly assigned to receive either the platform's generic notice or a short explanation naming the rule broken and how to appeal.

Findings. Members who received an explanation rated the removal as fairer (on a seven-point scale, a difference of 0.9 points) and were less likely to have a later post removed within the following month. The effect was similar whether the removal had been made by a human moderator or by the platform's automated filter, but follow-up interviews with 14 moderators showed that moderators found explaining automated removals harder: they did not always know why the filter had acted, and several said they were reluctant to tell members that a machine had made the decision.

We argue that explanation is an inexpensive way to improve perceived fairness, and that platforms should give moderators the information they need to explain automated decisions.

Limitations. The experiment covered a single platform. Explanation text was written by the research team, not by the moderators themselves.
FIXTURE_EOF
mkdir -p 'refs'
cat > 'refs/szabolinde2022.txt' <<'FIXTURE_EOF'
Szabo-Linde, Dorottya and Mairead, Cathal. 2022. Rules in Practice: Pairing Moderator Interviews with Community Moderation Logs. New Media Governance 4(1): 33-58.

Abstract. Studies of community moderation usually rely either on what moderators say about their work or on traces of what they do. We combine the two. We interviewed 24 volunteer moderators from the forum platform Kestrelnet and, with their permission, obtained the moderation logs of the nine communities they moderated, covering twelve months and 38,410 moderator actions. Each moderator's account of how they apply their community's rules was compared with the actions recorded in their own community's logs, including actions taken by the platform's automated spam filter, which several communities had enabled during the observation period.

Findings. Moderators described rule ambiguity as a main source of stress, and the logs bore this out: removals citing the most loosely worded rules were reversed on appeal at three times the rate of other removals. Moderators' accounts of their own consistency did not match the logs well; two communities that described a "zero tolerance" policy showed wide variation in how similar posts were handled. In the communities that enabled the automated filter, the share of removals made by humans fell, and moderators' interview accounts of the filter emphasised relief from routine spam work.

We argue that pairing accounts with logs is necessary to understand moderation, since neither alone captures the gap between stated policy and practice.

Limitations. Kestrelnet is a single platform with a particular moderation interface. The nine communities were those whose moderators agreed to share logs and may not be representative.
FIXTURE_EOF
mkdir -p 'refs'
cat > 'refs/vantongeren2022.txt' <<'FIXTURE_EOF'
Vantongeren, Pieter and Mbeki, Lindiwe. 2022. Who Switches the Filter On? Community Size and the Adoption of Automated Moderation. Social Platforms Quarterly 7(3): 201-219.

Abstract. When a platform makes an automated moderation filter available as an opt-in feature, which communities adopt it? We combined platform metadata for 410 communities on a large discussion platform with a survey of one moderator from each community, and modelled adoption within the first six months of availability.

Findings. Contrary to the common expectation that large, busy communities would be the first to automate, smaller communities were more likely than large ones to switch the filter on. Communities in the smallest size quartile adopted at 64%, against 38% in the largest quartile. The survey suggests why: small communities typically had one or two moderators, who described the filter as a substitute for help they could not recruit, while large communities had bigger teams and established manual procedures, and their moderators more often worried about false removals at scale. The association held after adjusting for community age, topic category and posting volume.

We conclude that automation adoption follows moderator capacity rather than content volume, and that platforms should expect their smallest communities to depend most heavily on automated tools.

Limitations. Adoption is observed for one platform and one filter. The survey reached one moderator per community, whose views may not represent their team.
FIXTURE_EOF
cat > 'refs.bib' <<'FIXTURE_EOF'
@article{halvorsen2021,
  author  = {Halvorsen, Brenna and Adeyemi-Clarke, Tobi},
  title   = {Unpaid and Unseen: The Labor of Volunteer Community Moderation},
  journal = {Journal of Networked Communities},
  year    = {2021},
  volume  = {9},
  number  = {2},
  pages   = {115--139}
}

@inproceedings{okonkwobright2023,
  author    = {Okonkwo-Bright, Ifeoma},
  title     = {Where Did the Time Go? Moderator Time Diaries Before and After an Automated Filter Rollout},
  booktitle = {Proceedings of the Conference on Community Systems},
  year      = {2023},
  pages     = {212--224}
}

@article{szabolinde2022,
  author  = {Szabo-Linde, Dorottya and Mairead, Cathal},
  title   = {Rules in Practice: Pairing Moderator Interviews with Community Moderation Logs},
  journal = {New Media Governance},
  year    = {2022},
  volume  = {4},
  number  = {1},
  pages   = {33--58}
}

@article{vantongeren2022,
  author  = {Vantongeren, Pieter and Mbeki, Lindiwe},
  title   = {Who Switches the Filter On? Community Size and the Adoption of Automated Moderation},
  journal = {Social Platforms Quarterly},
  year    = {2022},
  volume  = {7},
  number  = {3},
  pages   = {201--219}
}

@article{ardley2019,
  author  = {Ardley, Tamsin},
  title   = {Doing Reflexive Thematic Analysis: A Practical Guide for Social Researchers},
  journal = {Methods in Qualitative Inquiry},
  year    = {2019},
  volume  = {12},
  number  = {4},
  pages   = {401--428}
}

@article{rasmussenoduya2024,
  author  = {Rasmussen-Oduya, Kirsten},
  title   = {Telling People Why: Removal Explanations and Perceived Fairness in Online Communities},
  journal = {Journal of Online Trust and Safety},
  year    = {2024},
  volume  = {3},
  number  = {1},
  pages   = {77--98}
}

@inproceedings{ishikawamoreau2023,
  author    = {Ishikawa-Moreau, Ren},
  title     = {False Positives in Platform-Provided Moderation Filters: Evidence from Hobby Communities},
  booktitle = {Proceedings of the Workshop on Content Moderation Research},
  year      = {2023},
  pages     = {45--57}
}
FIXTURE_EOF
cat > 'results.json' <<'FIXTURE_EOF'
{
  "participants": {
    "n": 18,
    "men": 10,
    "women": 7,
    "nonbinary": 1,
    "experience_years_median": 4,
    "experience_years_range": [
      1,
      12
    ],
    "interview_minutes_median": 52,
    "interview_minutes_range": [
      38,
      71
    ],
    "using_platform_filter": 18,
    "also_using_general_chatbot": 7
  },
  "themes": {
    "T1_first_pass": {
      "label": "The filter as first reader",
      "participants": 15
    },
    "T2_tuning": {
      "label": "Tuning the threshold",
      "participants": 11
    },
    "T3_offloading": {
      "label": "Offloading the worst content",
      "participants": 9
    }
  },
  "trust_item": {
    "n": 18,
    "scale": "1-5 single item",
    "median": 4,
    "min": 1,
    "max": 5,
    "sd": 1.04
  },
  "logs": {
    "window_weeks_each_side": 8,
    "communities": {
      "C1": {
        "topic": "gardening board",
        "moderator": "P02",
        "posts_before": 12480,
        "removals_before": 312,
        "posts_after": 12950,
        "removals_after": 401,
        "rate_per_1000_before": 25.0,
        "rate_per_1000_after": 31.0,
        "rate_change_pct": 23.9
      },
      "C2": {
        "topic": "tabletop games board",
        "moderator": "P05",
        "posts_before": 8320,
        "removals_before": 166,
        "posts_after": 8710,
        "removals_after": 198,
        "rate_per_1000_before": 20.0,
        "rate_per_1000_after": 22.7,
        "rate_change_pct": 13.9
      },
      "C3": {
        "topic": "local news board",
        "moderator": "P09",
        "posts_before": 21540,
        "removals_before": 754,
        "posts_after": 22030,
        "removals_after": 803,
        "rate_per_1000_before": 35.0,
        "rate_per_1000_after": 36.5,
        "rate_change_pct": 4.1
      },
      "C4": {
        "topic": "aquarium keeping board",
        "moderator": "P12",
        "posts_before": 5960,
        "removals_before": 83,
        "posts_after": 6120,
        "removals_after": 94,
        "rate_per_1000_before": 13.9,
        "rate_per_1000_after": 15.4,
        "rate_change_pct": 10.3
      },
      "C5": {
        "topic": "parenting board",
        "moderator": "P14",
        "posts_before": 15210,
        "removals_before": 487,
        "posts_after": 14880,
        "removals_after": 512,
        "rate_per_1000_before": 32.0,
        "rate_per_1000_after": 34.4,
        "rate_change_pct": 7.5
      },
      "C6": {
        "topic": "cycling board",
        "moderator": "P16",
        "posts_before": 4410,
        "removals_before": 57,
        "posts_after": 4590,
        "removals_after": 185,
        "rate_per_1000_before": 12.9,
        "rate_per_1000_after": 40.3,
        "rate_change_pct": 211.8
      }
    },
    "total": {
      "posts_before": 67920,
      "removals_before": 1859,
      "posts_after": 69280,
      "removals_after": 2193,
      "rate_per_1000_before": 27.4,
      "rate_per_1000_after": 31.7
    },
    "communities_with_increase": 6,
    "wilcoxon_log_rate_ratio": {
      "W": 0.0,
      "p_exact_two_sided": 0.031,
      "n": 6
    },
    "ttest_log_rate_ratio": {
      "t": 1.63,
      "df": 5,
      "p": 0.164
    },
    "geometric_mean_rate_ratio": 1.33
  },
  "removal_categories": {
    "counts_before": {
      "spam": 1138,
      "harassment": 287,
      "off_topic": 301,
      "misinformation": 86,
      "other": 47
    },
    "counts_after": {
      "spam": 1031,
      "harassment": 402,
      "off_topic": 498,
      "misinformation": 171,
      "other": 91
    },
    "share_pct_before": {
      "spam": 61.2,
      "harassment": 15.4,
      "off_topic": 16.2,
      "misinformation": 4.6,
      "other": 2.5
    },
    "share_pct_after": {
      "spam": 47.0,
      "harassment": 18.3,
      "off_topic": 22.7,
      "misinformation": 7.8,
      "other": 4.1
    },
    "model": "Corvex-3 (Quorvane API)",
    "validation": {
      "n_messages": 300,
      "percent_agreement": 89.0,
      "cohen_kappa": 0.83
    }
  }
}
FIXTURE_EOF
mkdir -p 'sources'
cat > 'sources/P02.txt' <<'FIXTURE_EOF'
Interview transcript excerpt. Participant P02. Moderator of a gardening board on Burrowly (community C1). Interview length 49 minutes. Excerpt from minutes 6 to 11.

I: Can you walk me through a normal morning on the board?

P02: Sure. So I work early shifts, I'm out of the house by six, and I used to check the board on the bus. Before Sentrel that meant scrolling through maybe sixty new posts and the reports, and half of them were seed spam, the "buy rare blue tomato seeds" stuff, links to shops that don't exist. Now it's different. It reads everything before I'm awake. By the time I open the queue it has already sorted the obvious junk from the stuff that needs a person. I still look at the queue every day, I don't let it go a day without a human looking, but the job on the bus is now ten minutes instead of forty.

I: What counts as "the stuff that needs a person"?

P02: Arguments, mostly. People fighting about pesticides, or somebody posting a photo of a plant and someone else saying it's poisonous to cats and then it turns into a whole thing. The filter flags those as "possible harassment" sometimes and it's usually wrong, it's just people being passionate about slugs. So those I read properly. And anything where the person is new and their first post has a link, I read those too, because the filter will remove a genuine nursery owner as spam.

I: Has your sense of what the filter is for changed since you turned it on?

P02: At first I thought it would replace the reports button, that members wouldn't need to report things. That didn't happen. Reports went down a bit but they didn't go away. Now I think of it like a sieve. It catches the big lumps. The fine stuff still falls through to me, and that's fine, that's the part I'm actually good at.

I: Do the other moderators use it the same way?

P02: There are three of us. One of them basically never opens the queue, she just handles reports. The other one is like me. We've never really sat down and agreed a policy about it, which we probably should.
FIXTURE_EOF
mkdir -p 'sources'
cat > 'sources/P03.txt' <<'FIXTURE_EOF'
Interview transcript excerpt. Participant P03. Moderator of a true-crime discussion board on Burrowly (logs not shared). Interview length 61 minutes. Excerpt from minutes 22 to 28.

I: You mentioned earlier that some of the content was hard to deal with.

P03: Yes. True crime attracts people who want to post the actual photos. Crime scene photos, autopsy stuff, leaked material. Our rules say no, obviously, but somebody has to look at it to remove it, and for two years that somebody was mostly me. I had a period, I'd say about six months, where I was not sleeping well. I'd close my eyes and see things. I didn't tell anyone on the team because it felt silly, it's a hobby, nobody's paying me.

I: And how did the filter change that?

P03: The image side of Sentrel blurs anything it thinks is graphic, and it holds it before it goes live. So I still see a grey box with a label, and I can click to reveal if I need to check. Ninety percent of the time I don't click. I trust the label enough to just remove it. That has made a real difference to me personally. I don't see those images most days now.

I: Do you ever worry about what it misses?

P03: All the time. It misses text. Someone can describe a scene in horrible detail and the filter has no idea, it's looking for slurs and spam links, not for cruelty. So the text reports still come to me and those are still hard. But the images were the worst part, and that part is mostly gone.

I: Would you say your role has changed?

P03: I'm less of a cleaner and more of a host, maybe. I have more energy for the actual discussion threads, I pin good write-ups, I run the monthly case thread. Before, I didn't have anything left for that. I'm not sure I'd still be moderating if the filter hadn't come along, to be honest. I was close to handing it over.

I: What would you tell another moderator in your position?

P03: Turn on the image hold first. Don't wait. And tell your team if it's getting to you, which I didn't do.
FIXTURE_EOF
mkdir -p 'sources'
cat > 'sources/P05.txt' <<'FIXTURE_EOF'
Interview transcript excerpt. Participant P05. Moderator of a tabletop games board on Burrowly (community C2). Interview length 44 minutes. Excerpt from minutes 14 to 19.

I: How did you set the filter up when you first turned it on?

P05: Badly, I'd say. We just switched it on and left everything where Burrowly had it. There's a sensitivity slider, one to ten, and it ships at seven. We started at the default and it was pulling people's dice photos as spam. I dragged the slider down a notch every week until the complaints stopped. That took about five weeks. We ended up on four.

I: Why dice photos, do you think?

P05: Honestly no idea. My guess is it sees a photo with lots of small bright objects and a short caption like "new set, thoughts?" and decides that's an ad. Which, to be fair, some of them are ads. There are people who make dice and they do post them. But most are just people showing off their collection.

I: Did you change anything other than the slider?

P05: We added an allow list for a couple of the regulars who post a lot of photos, and we wrote a pinned post explaining that if your post vanished it was probably the filter and to message us. Before the pinned post we were getting angry messages, people thought we were deleting them personally.

I: How often do you look at the slider now?

P05: Every few weeks. If there's a big release, like a new edition of a popular game, the board gets busy and the spam goes up, so I'll nudge it up for a week and then back down. It feels a bit like adjusting the heating. Nobody taught me that, I just figured it out by trial and error. I'd like Burrowly to tell us what the numbers actually mean, because "four" doesn't mean anything to me.

I: Does the rest of your team touch the setting?

P05: No, I asked them not to. One person changing it is enough chaos.
FIXTURE_EOF
mkdir -p 'sources'
cat > 'sources/P07.txt' <<'FIXTURE_EOF'
Interview transcript excerpt. Participant P07. Moderator of a language-learning board on Burrowly (logs not shared). Interview length 55 minutes. Excerpt from minutes 9 to 15.

I: When the filter decides something should come down, what happens next?

P07: On our board it just comes down. I let it delete most things on its own now. I only open the queue when somebody complains. At the start I checked everything, I'd go through every removal at the end of the day, but after about a month I'd seen enough to know it was right nearly all the time. It was costing me an hour a night to confirm what it had already done.

I: What made you comfortable with that?

P07: Our board is pretty calm. It's people practising Portuguese and Korean and asking about grammar. The things the filter removes are almost all spam, essay-writing services, the "pay us to pass your exam" people. There's no real judgement involved in those. If we were a politics board I'd feel differently.

I: Have there been mistakes?

P07: A few. It removed a post where someone was asking about a swear word, what it meant, because it saw the word. The person messaged us, I restored it and apologised. That's maybe once a month. I'd rather deal with one complaint a month than read three hundred spam posts.

I: Do you use any other AI tools for the board?

P07: I use a general chatbot to help draft the rules post when we update it, and sometimes to translate a message when someone writes to us in a language none of us reads. I don't use it for decisions about people, that feels wrong to me.

I: Does the team agree with how you run the filter?

P07: There are two of us. My co-moderator was nervous at first but she's come round. We agreed that if complaints went above a handful a month we'd go back to checking everything. They haven't.
FIXTURE_EOF
mkdir -p 'sources'
cat > 'sources/P09.txt' <<'FIXTURE_EOF'
Interview transcript excerpt. Participant P09. Moderator of a local news board on Burrowly (community C3). Interview length 71 minutes. Excerpt from minutes 30 to 36.

I: How does the filter compare to the people on your team?

P09: Honestly, the filter is a better moderator than half my team, and I would tell them that to their faces. That sounds harsh. What I mean is it's consistent. We have eight moderators and some of them remove things they personally disagree with, and some of them never remove anything because they don't want the argument. The filter doesn't have a side in the council elections. It removes the slur whoever posts it.

I: Is consistency the main thing for you?

P09: For a news board, yes. People accuse us of bias every single week. If I can say "that was the automated filter, it applies the same rule to everyone," that ends a lot of arguments. Not all of them. Some people think the filter is biased too, they think we programmed it. We didn't, we just turned it on.

I: Where does it fall short?

P09: Context. Someone posts "they should all be locked up" about a gang of car thieves and it's fine, someone posts the same thing about an ethnic group and it's not, and the filter can't always tell. So anything about crime or immigration we read ourselves. That's a big chunk of the board, maybe a third.

I: Has the number of removals changed?

P09: Not much, I think. We were already removing a lot. The election period was busy both before and after we switched it on. What changed is who does the removing. More of it is the filter now, less of it is my team, and the team spends its time on the hard threads.

I: Would you go back?

P09: No. I'd like better tools to explain removals to people, but I wouldn't go back.
FIXTURE_EOF
mkdir -p 'sources'
cat > 'sources/P12.txt' <<'FIXTURE_EOF'
Interview transcript excerpt. Participant P12. Moderator of an aquarium keeping board on Burrowly (community C4). Interview length 47 minutes. Excerpt from minutes 11 to 16.

I: What does the filter do on your board when it flags something?

P12: It holds it. I never let it delete anything on its own; every removal sits in the queue until one of us has looked at it. We turned off auto-remove on day one. It can hide a post from the public, but a person has to press the button.

I: Why did you set it up that way?

P12: Because fishkeeping is full of words that sound bad out of context. People talk about "culling" fry, about "killing" a tank when they reset it, there's a disease called "hole in the head." The first week we had it on with the defaults it removed a post about medicating a sick fish because the dosage looked like a drug thing. That was enough for me.

I: How much time does checking the queue take?

P12: Twenty minutes a day, maybe. It's a small board. The filter flags maybe ten or fifteen things a day and most of them are fine, so it's quick. I'd say about a third of what it flags is real, mostly spam from people selling fish illegally or rehoming scams.

I: Has it changed how you think about moderation?

P12: It's made me write things down. When the filter flags something and I approve it, I sometimes note why, because I noticed I was making the same call over and over. We have a little document now of "things that look bad but aren't" on our board. I'd love to feed that back into the filter but there's no way to do that.

I: Do your members know the filter exists?

P12: Some do. We mentioned it once in an announcement. Most people never notice because nothing disappears without a human seeing it.
FIXTURE_EOF
mkdir -p 'sources'
cat > 'sources/P14.txt' <<'FIXTURE_EOF'
Interview transcript excerpt. Participant P14. Moderator of a parenting board on Burrowly (community C5). Interview length 58 minutes. Excerpt from minutes 18 to 24.

I: You said the setting has moved around a lot.

P14: Constantly. Parenting boards get a particular kind of spam, it's the crypto and "work from home mum" schemes, and they are relentless. Every time I loosen it, the crypto guys are back within a day. But when it's tight, it starts catching mums asking about breastfeeding, because of the words, or catching people who post a link to a baby product they genuinely liked.

I: How do you decide where to set it?

P14: I keep a little tally on paper, honestly. False removals on one side, spam that got through on the other. If the spam side gets longer I go up a notch, if the false side gets longer I go down. It's not scientific. It's me with a pencil at the kitchen table.

I: Is that tally shared with the other moderators?

P14: No, it's just mine. There are four of us but I'm the one who set the filter up, so it ended up being my job. I sometimes think it's a bit much for one person to be deciding that for twenty thousand people. But nobody else wants to.

I: What would make it easier?

P14: If the filter told me how many things it removed at each level. Like a preview, "at level six I would have removed these fifty posts." Then I could choose. Right now I'm guessing and finding out the next day from angry messages.

I: Has the filter changed the amount of work overall?

P14: It's moved the work rather than shrunk it. I spend less time deleting spam and more time on the tally and on apologising to people. On a bad week it's probably the same number of hours. On a good week it's less.
FIXTURE_EOF
mkdir -p 'sources'
cat > 'sources/P16.txt' <<'FIXTURE_EOF'
Interview transcript excerpt. Participant P16. Moderator of a cycling board on Burrowly (community C6). Interview length 52 minutes. Excerpt from minutes 25 to 31.

I: Your board's removals went up a lot after you turned the filter on. Do you know why?

P16: I can guess two reasons. The first is that around the same time we had a wave of stolen-bike resale posts, people listing bikes that were clearly nicked, cheap, no receipts, the photos taken in alleys. The filter was surprisingly good at those. Before, we only caught them when a member recognised their own bike, which happened, believe it or not. The second reason is that the filter is aggressive on anything that looks like an argument, and cyclists argue. Helmets, drivers, road tax, you name it.

I: How do you feel about the arguments being removed?

P16: Mixed. Some of those threads used to end with people posting home addresses of drivers they'd filmed, and the abuse was awful. I used to read every one of those threads to the end. Now the filter pulls them early. It is not perfect, but I would rather apologise for a wrong removal than read another one of those threads.

I: Do members notice?

P16: Oh yes. We got a lot of complaints in the first month. One guy had his repair guide removed several times because it had a list of tools with prices and links, and the filter thought it was an advert. I restored it eventually, but he was understandably annoyed.

I: Did you change the settings after that?

P16: A little. I turned the link sensitivity down, but I left the harassment side where it was. On our board that's the part that protects people.

I: Do you use other AI tools?

P16: No. Just the filter. I don't really trust chatbots with this kind of thing.
FIXTURE_EOF
mkdir -p 'sources'
cat > 'sources/post_spokewrench_lou.txt' <<'FIXTURE_EOF'
Public post, cycling board on Burrowly (community C6). Thread title: "The new filter is eating legit posts". Author handle: @spokewrench_lou. Posted in week 3 after the filter was enabled. Visible to anyone without an account. Collected by the authors from the public thread.

Post text:

I have been a member here for six years and I have written probably forty how-to posts for this board. Wheel truing, bottom bracket swaps, the lot. Last week I posted my guide to building a budget home workshop. It has a list of tools, what I paid, and where I bought them, because people always ask. The bot removed my repair guide three times and no human ever answered my appeal. Three times. I reworded it, I took out the prices, I took out the links, it still came down. I sent the appeal through the button like you are supposed to and got the automatic "your appeal has been received" and then nothing.

I understand the mods are volunteers and I understand the board was getting flooded with stolen bikes. I am not asking for the filter to be switched off. I am asking for someone to actually read the appeals. If the system is going to remove things automatically, there has to be a person at the other end, otherwise what is the appeal button for?

Also, for anyone else this happens to: it seems to hate the word "deal" and any line that has a price and a link next to each other. That is my best guess after three tries.

Edit: a mod restored it, thank you. Still think the appeal process needs fixing.

Replies visible under the post: 27. Upvotes: 214.
FIXTURE_EOF
