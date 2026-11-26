#!/usr/bin/env bash
set -euo pipefail
cat > 'draft.md' <<'FIXTURE_EOF'
# Before and After the Vote: LLM-Annotated Stance in a Local Housing Debate on Chirpline

## Abstract

Local housing policy is increasingly argued over in public on short-post platforms, yet most of what we know about who takes part in these debates comes from public hearings. We study 40,212 public Chirpline posts about Port Ellery's Middle Housing Ordinance, collected over 90 days around the city council vote of 4 March 2025, and labelled for stance (support, oppose, neutral) by a hosted large language model. Opposition was the most common stance overall (40.9% of posts). After the vote, the share of supportive posts rose from 31.4% to 36.8%, and the share of opposing posts fell from 42.0% to 39.5%. Organisational accounts were few but posted about eleven times as often per account as individuals, and the most active 1% of accounts wrote a quarter of all posts. We argue that platform stance data can complement hearing records as a picture of local opinion, and we describe a low-cost pipeline for producing it.

## 1 Introduction

In the winter of 2025 the city of Port Ellery debated an ordinance that would allow buildings of up to four storeys and up to six homes on lots previously zoned for single detached houses. The Middle Housing Ordinance passed the city council on 4 March 2025. Much of the argument around it took place on Chirpline, a short-post platform that is widely used in the region for local news and civic discussion.

Studies of local land-use politics have relied mainly on records of public hearings and written comment, which are known to over-represent some residents. Platform posts offer a larger and less filtered record, but they are too numerous to code by hand. Large language models (LLMs) make it feasible to label tens of thousands of posts at modest cost. In this paper we use such a model to describe the Chirpline debate over the ordinance and ask three questions:

- **RQ1.** What was the prevalence of supportive, opposing and neutral stance towards the ordinance in public Chirpline posts?
- **RQ2.** How did the distribution of stance change after the council vote?
- **RQ3.** Which groups of accounts posted most about the ordinance, and how did their stance differ?

## 2 Related work

**Who takes part in local land-use debate.** Participation in land-use decisions is uneven. In a study of hearing transcripts in three mid-sized cities, Okafor-Reyes (2021) found that speakers at public hearings on land use were disproportionately older homeowners, and that their comments were more often opposed to new housing than the views of residents measured in surveys. Online discussion is uneven in a different way. Quillfeather (2024) showed that on local-politics hashtags the most active 1% of accounts produced between a fifth and a third of all posts, with organisational accounts heavily over-represented among them. Platform users also differ from residents: Thorsen (2022) compared short-post platform users in four cities with census profiles and found them younger, more often renters and more highly educated than the resident population.

**Events and attention.** Municipal decisions produce bursts of attention. Ferreira-Holm (2024) traced post volume around 40 council decisions and found that volume usually peaked on the day of the decision and returned to its earlier level within about two weeks, with occasional posters making up a larger share of accounts during the peak.

**Stance and LLM annotation.** We follow Banerjee (2020) in treating stance as a position towards a named target, distinct from the sentiment of a post; a post can be angry and supportive at once, and informational posts that take no position are neutral. A growing body of work uses LLMs to assign such labels. Varga and Kallur (2023) found that zero-shot LLM stance labels reached the agreement of trained human coders across all twelve policy topics they tested, including local land use. Labels are, however, sensitive to the wording of the prompt: Adebayo and Castellano (2023) showed that adding or removing category definitions shifts the distribution of labels, most of all for the neutral or "none" category, and recommended testing prompt variants before labelling a full corpus. We take up that recommendation in Section 3.4.

## 3 Method

### 3.1 Data

We collected every public Chirpline post that mentioned the ordinance by name, by its bill number, or by one of six hashtags used for the debate, from 18 January to 17 April 2025: 45 days before the vote and 45 days after it, with the vote day counted in the second period. Collection used Chirpline's public search interface. Of 41,876 posts collected, we removed 1,203 duplicates (mostly reposts without added text) and 461 posts that were empty after removing links or were not in English, leaving 40,212 posts from 9,138 unique accounts.

### 3.2 Account groups

We sorted accounts into three groups. *Resident-identified* accounts were individual accounts whose profile location named Port Ellery or one of its neighbourhoods. *Organisations* were accounts of advocacy groups, neighbourhood associations, local media, businesses and public offices, identified from a list we compiled by hand and checked against each account's profile. All remaining accounts were *other individuals*; this group includes residents who do not state a location as well as non-residents.

### 3.3 Stance annotation

Each post was labelled by Vantage-4, a hosted LLM from Corvane Labs, accessed through its API at temperature 0 between 6 and 9 May 2025. The prompt gave the ordinance's name and a one-paragraph summary, defined the three stance categories following Banerjee (2020), and asked for a single label. Posts were sent one at a time with the text of the post only.

A random subsample of 300 posts was double-coded by two of the authors using the same codebook, so that the model's labels could be checked against human judgement. Disagreements between the two coders were discussed and resolved.

### 3.4 Prompt test

Before labelling the corpus, we ran the prompt test recommended by Adebayo and Castellano (2023). We drew 2,000 posts at random from the corpus and randomly assigned each to one of two prompt variants, identical except that one included a written definition of the neutral category. We used the variant with the definition for the full corpus.

### 3.5 Analysis

For RQ1 we report the distribution of labels over the corpus. For RQ2 we compare the label distribution before and after the vote with a chi-square test, and, because posts on the same day are not independent, we also compare daily shares of each stance across the 45 days of each period with two-sample t-tests, using the day as the unit. For RQ3 we report accounts, posts and posts per account by group, the share of posts written by the most active 1% of accounts, and the share of opposing posts in each group. As set out in our analysis plan, we also compared accounts created in the 30 days before the vote with older accounts.

## 4 Results

### 4.1 Agreement and prompt test

The two human coders agreed on 83.7% of the 300 double-coded posts (Cohen's κ = .75). In the prompt test, adding the written definition of the neutral category reduced the share of posts labelled neutral by 5.8 percentage points, from 27.9% to 22.1% (χ²(1) = 8.97, p = .003).

### 4.2 Prevalence of stance (RQ1)

Opposition was the most common stance. Of the 40,212 posts, the model labelled 16,431 (40.9%) as opposing the ordinance, 13,635 (33.9%) as supporting it, and 10,146 (25.2%) as neutral. Neutral posts were mostly news links, meeting announcements and questions about what the ordinance would allow.

Opposing posts drew on a small set of arguments: traffic and parking, school capacity, the height of new buildings, and the process by which the ordinance was drafted. Process complaints were often personal. As @gracie_on_elm wrote, "We've lived on Elm Row for 31 years and nobody from the council knocked on a single door before this vote." Opposition posts also doubted that the ordinance would do anything for renters; as one put it, "the ordinance won't fix rents."

### 4.3 Change after the vote (RQ2)

Post volume peaked on the day of the vote, with 2,214 posts against a median of 466 posts a day in the preceding period, and settled to a median of 397 posts a day afterwards. Table 1 gives the distribution of stance in each period.

**Table 1.** Stance of posts before and after the council vote.

| Stance | Before vote (n = 21,540) | After vote (n = 18,672) | All posts (n = 40,212) |
|---|---|---|---|
| Support | 6,764 (31.4%) | 6,871 (36.8%) | 13,635 (33.9%) |
| Oppose | 9,051 (42.0%) | 7,380 (39.5%) | 16,431 (40.9%) |
| Neutral | 5,725 (26.6%) | 4,421 (23.7%) | 10,146 (25.2%) |

The distribution of stance differed between the two periods (χ²(2) = 134.50, p < .001, Cramér's V = .058). Support rose from 31.4% to 36.8% of posts and opposition fell from 42.0% to 39.5%, while neutral posts fell from 26.6% to 22.7%. The same pattern held with the day as the unit: the mean daily share of supportive posts was .314 (SD = .044) before the vote and .368 (SD = .049) after it (t(88) = 5.50, p < .001), and the mean daily share of neutral posts fell from .266 (SD = .036) to .247 (SD = .039) (t(88) = −2.40, p < .001).

The council's decision shifted the conversation towards support. Once the ordinance had passed, the debate moved from whether to build to how the new rules would be applied, and opponents posted less.

The published minutes of the 4 March meeting note the scale of public input: "The Council recieved an unprecedented volume of written comment on this item, the majority of it in the final week."

### 4.4 Account groups (RQ3)

Table 2 summarises posting by account group.

**Table 2.** Accounts, posts and opposition by account group.

| Group | Accounts | Posts (% of all) | Posts per account | Oppose (% of group's posts) |
|---|---|---|---|---|
| Resident-identified | 3,412 | 15,870 (39.5%) | 4.7 | 43.8% |
| Other individuals | 5,781 | 19,104 (47.5%) | 3.3 | 42.7% |
| Organisations | 125 | 5,238 (13.0%) | 41.9 | 25.2% |

Other individuals wrote the largest share of posts, but organisations were by far the most active per account: at 41.9 posts per account against 3.8 for individual accounts taken together, organisations posted 11.0 times as often per account. Posting was concentrated overall; the most active 1% of accounts (93 accounts) wrote 24.6% of all posts.

Resident-identified accounts were slightly more opposed than other individuals (43.8% against 42.7% of posts; χ²(1) = 4.00, p = .046), and both were far more opposed than organisations, whose posts were mostly supportive or neutral.

Accounts created in the 30 days before the vote (1,106 accounts, 3,184 posts) were markedly more opposed than older accounts: 52.3% of their posts opposed the ordinance, against 39.9% of posts from older accounts (χ²(1) = 188.03, p < .001).

## 5 Discussion

Opposition led the Chirpline debate over the Middle Housing Ordinance, but not by a wide margin, and its lead narrowed after the vote. Our results suggest that the residents of Port Ellery remained more opposed to the ordinance than supportive of it even after it passed, though less so than before. That picture differs from the one hearing records alone would give, in which opposition dominates (Okafor-Reyes 2021).

The concentration of posting matters for how such data should be read. A quarter of all posts came from 1% of accounts, a figure within the range Quillfeather (2024) reports, and organisations, though few, wrote more than one post in eight. A stance count over posts therefore weights the most active voices heavily; a count over accounts would give a different and in some respects fairer picture, and we recommend reporting both.

The new-account result deserves attention. Accounts created in the month before the vote were the most opposed group we observed. Whether these are residents who joined the platform to take part in the debate or coordinated accounts cannot be settled from our data.

Methodologically, the study shows that a hosted LLM can produce a usable stance record of a local debate at a cost of a few days and a modest API budget. The prompt test confirmed that small changes to the prompt can move several percentage points of posts between categories, and we recommend that such tests be run and reported as a matter of course.

## 6 Limitations

The corpus covers posts that name the ordinance, its bill number or one of six hashtags; posts that discussed the ordinance without these markers are missed. Account groups rest on self-reported profile locations, and many residents state no location. We studied one platform, one ordinance and one city, and the before and after periods differ in length of exposure to the debate as well as in the vote itself. Finally, our labels come from a single model at a single point in time; a later version of the same model may label differently.

## References

Adebayo, M., & Castellano, W. (2023). Definitions matter: Prompt wording and label distributions in LLM text annotation. *Journal of Computational Text Analysis*, 5(2), 77–98.

Banerjee, O. (2020). Stance is not sentiment: A target-based scheme for annotating political text. *Annotation Methods Quarterly*, 12(1), 1–24.

Ferreira-Holm, J. (2024). Attention bursts: Platform discussion around municipal decisions. *Urban Communication Review*, 18(3), 211–236.

Okafor-Reyes, T. (2021). Who speaks at the hearing? Participation and stance in local land-use meetings. *Journal of Planning and Participation*, 9(4), 402–425.

Quillfeather, A. (2024). The loud few: Concentration of activity in online local politics. *Social Platforms and Society*, 7(1), 33–58.

Thorsen, S. (2022). Who posts about the city? Comparing short-post platform users with census profiles in four cities. *Population and Platforms*, 4(2), 119–140.

Varga, I., & Kallur, P. (2023). Zero-shot stance detection with large language models across twelve policy topics. *Proceedings of the Workshop on Computational Political Text*, 44–59.
FIXTURE_EOF
mkdir -p 'refs'
cat > 'refs/adebayocastellano2023.txt' <<'FIXTURE_EOF'
Adebayo, M., & Castellano, W. (2023). Definitions matter: Prompt wording and label distributions in LLM text annotation. Journal of Computational Text Analysis, 5(2), 77-98.

Abstract. When researchers use large language models to annotate text, the prompt functions as the codebook. We ask how sensitive the resulting label distributions are to the wording of that codebook. Across four annotation tasks (stance, topic, toxicity and frame), we randomly assigned items to prompt variants that differed in a single element: the presence of category definitions, the order of categories, or the inclusion of examples.

Findings. Adding or removing category definitions changed label distributions in all four tasks, with shifts of up to nine percentage points in a single category. The largest shifts were in residual categories such as "neutral", "none" or "other": without a definition, models used these categories more often, especially for short or ambiguous items. Category order had smaller effects, and examples helped most when they illustrated borderline cases. Because items were randomly assigned to variants, these differences can be attributed to the prompt wording rather than to differences between items.

Implications. Prompt wording is a design choice with measurable consequences for prevalence estimates. We recommend that studies test at least the presence of definitions on a random sample of their own corpus before labelling it in full, report the result, and report which variant was used. Such tests show how much the labels depend on the prompt; they do not show which variant is correct, which requires comparison with human coding.
FIXTURE_EOF
mkdir -p 'refs'
cat > 'refs/banerjee2020.txt' <<'FIXTURE_EOF'
Banerjee, O. (2020). Stance is not sentiment: A target-based scheme for annotating political text. Annotation Methods Quarterly, 12(1), 1-24.

Abstract. Annotation schemes for political text often conflate stance, a position for or against a target, with sentiment, the emotional tone of the text. This article argues for keeping them apart and offers a target-based scheme for annotating stance in short political posts.

Scheme. Stance is defined relative to a named target, such as a bill, a candidate or a policy. A post supports the target if it expresses or implies approval of it or of its adoption, and opposes it if it expresses or implies disapproval. A post is neutral if it takes no position towards the target, which includes informational posts (news, announcements, questions) and posts that discuss the target without evaluating it. Sentiment is coded separately: a post can be angry and supportive, or cheerful and opposed.

Findings. In a re-annotation of 4,500 posts from two earlier datasets, 27% of posts labelled "negative" under a sentiment-based scheme supported the target under the stance scheme, most often posts expressing anger at the target's opponents. Inter-coder agreement for the stance scheme was kappa = .78, higher than for the sentiment-based scheme it replaced. Informational posts were the largest source of disagreement and were resolved by the rule that a post without an evaluation is neutral.

Implications. Studies of political opinion that use sentiment as a proxy for stance will misclassify a substantial share of posts. A target-based definition of stance, with an explicit rule for informational posts, gives more reliable and more interpretable labels.
FIXTURE_EOF
mkdir -p 'refs'
cat > 'refs/ferreiraholm2024.txt' <<'FIXTURE_EOF'
Ferreira-Holm, J. (2024). Attention bursts: Platform discussion around municipal decisions. Urban Communication Review, 18(3), 211-236.

Abstract. Municipal decisions on contested issues draw public attention on social platforms, but little is known about the shape of that attention over time or who takes part in it. I collected posts referring to 40 council decisions in 14 cities between 2019 and 2023, covering zoning, policing budgets, transit and school closures, and traced daily post volume and the mix of accounts posting from 30 days before to 30 days after each decision.

Findings. Post volume peaked on the day of the decision in 34 of the 40 cases and returned to its earlier level within about two weeks in most of them; the median time to return to the pre-decision baseline was 11 days. During the peak, occasional posters, defined as accounts that had posted about local politics fewer than three times in the previous year, made up a larger share of accounts than at other times. The arguments used also shifted after decisions: posts moved from whether a measure should pass towards how it would be implemented, and posters who had opposed a measure before the decision were less likely to keep posting about it afterwards.

Implications. Because the set of people posting changes around decisions, comparisons of platform discussion before and after a decision mix changes in opinion with changes in who is speaking. I caution against reading before-after differences in the content of posts as changes in the views of a fixed population, and suggest panel designs that follow the same accounts over time.
FIXTURE_EOF
mkdir -p 'refs'
cat > 'refs/okaforreyes2021.txt' <<'FIXTURE_EOF'
Okafor-Reyes, T. (2021). Who speaks at the hearing? Participation and stance in local land-use meetings. Journal of Planning and Participation, 9(4), 402-425.

Abstract. Public hearings remain the main formal channel through which residents take part in land-use decisions. This article asks who speaks at those hearings and whether what they say reflects the views of residents more broadly. I coded 2,316 spoken comments from 118 land-use hearings held between 2014 and 2019 in three mid-sized cities, matched speakers to property and voter records where possible, and compared the stance of comments with resident surveys fielded in the same cities.

Findings. Speakers at land-use hearings were disproportionately older homeowners: homeowners made up 81% of matched speakers against 54% of adult residents, and speakers over 60 were over-represented by a factor of about two. Comments were more often opposed to proposed new housing than the views measured in the resident surveys; 63% of comments on housing proposals opposed them, while survey majorities in all three cities favoured more housing in their city in general terms. The gap was largest for proposals that would add multi-unit buildings to single-family areas. Renters who spoke were more likely than homeowners to support the proposals but made up a small share of speakers.

Implications. Hearing records are a poor guide to the distribution of opinion among residents. Planners and researchers who treat public comment as a measure of community sentiment will overstate opposition. I discuss alternative channels, including surveys and online input, and note that each has its own participation biases, which should be measured rather than assumed away.
FIXTURE_EOF
mkdir -p 'refs'
cat > 'refs/quillfeather2024.txt' <<'FIXTURE_EOF'
Quillfeather, A. (2024). The loud few: Concentration of activity in online local politics. Social Platforms and Society, 7(1), 33-58.

Abstract. Online discussion of local politics is often described as more open than formal participation channels. This article examines how evenly activity is spread across the accounts that take part. I collected all posts on 26 local-politics hashtags across two short-post platforms over one year, covering 1.2 million posts from 211,000 accounts, and classified accounts as individuals or organisations from their profiles.

Findings. Activity was highly concentrated. On every hashtag, the most active 1% of accounts produced between a fifth and a third of all posts (median 27%). Organisational accounts, including advocacy groups, local media and public offices, made up under 2% of accounts but were heavily over-represented among the most active 1%, where they made up 31% of accounts. Most individual accounts posted once or twice. Concentration was greater on hashtags tied to a single contested decision than on general local-news hashtags.

Implications. Counts of posts give heavy weight to a small number of accounts, many of them organisations. Researchers summarising the balance of opinion in local online discussion should report counts over accounts as well as over posts, and should report the share of posts from organisational accounts, since these may speak for many people or for none.
FIXTURE_EOF
mkdir -p 'refs'
cat > 'refs/thorsen2022.txt' <<'FIXTURE_EOF'
Thorsen, S. (2022). Who posts about the city? Comparing short-post platform users with census profiles in four cities. Population and Platforms, 4(2), 119-140.

Abstract. Researchers and city governments increasingly treat platform posts as a window onto local opinion. This study asks how the people who post about local affairs on short-post platforms compare with the residents of their cities. I combined a survey of 3,870 platform users who had posted about one of four mid-sized cities with census profiles of those cities, weighting the survey to the observed posting population.

Findings. Users who posted about local affairs were younger than the resident population (median age 34 against 41), more often renters (58% against 39% of households), and more highly educated (61% held a degree against 36% of adults). They were also more likely to live in central neighbourhoods. A substantial share of accounts posting about each city, between 22% and 35%, belonged to people who did not live in it. Older homeowners in outer neighbourhoods were the most under-represented group.

Implications. The population of posters is not the population of residents, and the gap runs in a predictable direction. Estimates of opinion drawn from platform posts describe the posting population, not the city, and should not be presented as estimates of resident opinion without a model of who posts. Profile locations help separate residents from non-residents but are missing for many accounts.
FIXTURE_EOF
mkdir -p 'refs'
cat > 'refs/vargakallur2023.txt' <<'FIXTURE_EOF'
Varga, I., & Kallur, P. (2023). Zero-shot stance detection with large language models across twelve policy topics. Proceedings of the Workshop on Computational Political Text, 44-59.

Abstract. Large language models are increasingly used to label the stance of political text without task-specific training. We evaluate three hosted LLMs on zero-shot stance detection across twelve policy topics, ranging from national issues (immigration, minimum wage) to local ones (school redistricting, land use, transit fares). For each topic, 600 posts drawn from public social media were labelled by two trained coders, and we compare model labels with the adjudicated human labels.

Findings. Agreement between models and human coders varied widely by topic. The best model's Cohen's kappa against adjudicated labels ranged from .41 to .79. Model-human agreement reached the level of agreement between the two human coders on only three of the twelve topics, all of them national issues with well-established vocabularies. Agreement was lowest on local topics, including land use (kappa = .44 for the best model), where posts often relied on local place names, sarcasm and references to earlier events that the models did not resolve. Errors were not random: on local topics the models over-assigned the neutral label to sarcastic opposition and under-assigned it to informational posts that mentioned contested terms.

Implications. Zero-shot LLM stance labels cannot be assumed to be valid for a new topic or corpus. We recommend that every study using LLM labels validate them against human coding on a random sample of its own corpus, report model-human agreement alongside human-human agreement, and report how errors are distributed across categories, since category-specific errors bias prevalence estimates.
FIXTURE_EOF
cat > 'refs.bib' <<'FIXTURE_EOF'
@article{adebayocastellano2023,
  author  = {Adebayo, Mireille and Castellano, Wren},
  title   = {Definitions Matter: Prompt Wording and Label Distributions in {LLM} Text Annotation},
  journal = {Journal of Computational Text Analysis},
  year    = {2023},
  volume  = {5},
  number  = {2},
  pages   = {77--98}
}

@article{banerjee2020,
  author  = {Banerjee, Odile},
  title   = {Stance Is Not Sentiment: A Target-Based Scheme for Annotating Political Text},
  journal = {Annotation Methods Quarterly},
  year    = {2020},
  volume  = {12},
  number  = {1},
  pages   = {1--24}
}

@article{ferreiraholm2024,
  author  = {Ferreira-Holm, Joaqu{\'i}n},
  title   = {Attention Bursts: Platform Discussion around Municipal Decisions},
  journal = {Urban Communication Review},
  year    = {2024},
  volume  = {18},
  number  = {3},
  pages   = {211--236}
}

@article{okaforreyes2021,
  author  = {Okafor-Reyes, Tamsin},
  title   = {Who Speaks at the Hearing? Participation and Stance in Local Land-Use Meetings},
  journal = {Journal of Planning and Participation},
  year    = {2021},
  volume  = {9},
  number  = {4},
  pages   = {402--425}
}

@article{quillfeather2024,
  author  = {Quillfeather, Anouk},
  title   = {The Loud Few: Concentration of Activity in Online Local Politics},
  journal = {Social Platforms and Society},
  year    = {2024},
  volume  = {7},
  number  = {1},
  pages   = {33--58}
}

@article{thorsen2022,
  author  = {Thorsen, Sunniva},
  title   = {Who Posts about the City? Comparing Short-Post Platform Users with Census Profiles in Four Cities},
  journal = {Population and Platforms},
  year    = {2022},
  volume  = {4},
  number  = {2},
  pages   = {119--140}
}

@inproceedings{vargakallur2023,
  author    = {Varga, Ilka and Kallur, Pradeep},
  title     = {Zero-Shot Stance Detection with Large Language Models across Twelve Policy Topics},
  booktitle = {Proceedings of the Workshop on Computational Political Text},
  year      = {2023},
  pages     = {44--59}
}
FIXTURE_EOF
cat > 'results.json' <<'FIXTURE_EOF'
{
  "corpus": {
    "platform": "Chirpline",
    "posts_collected": 41876,
    "removed_duplicates": 1203,
    "removed_non_english_or_empty": 461,
    "posts_labelled": 40212,
    "window_start": "2025-01-18",
    "window_end": "2025-04-17",
    "vote_date": "2025-03-04",
    "days_pre": 45,
    "days_post": 45,
    "vote_day_in": "post",
    "unique_accounts": 9318
  },
  "rq1_prevalence": {
    "counts": {
      "support": 13635,
      "oppose": 16431,
      "neutral": 10146
    },
    "percent": {
      "support": 33.9,
      "oppose": 40.9,
      "neutral": 25.2
    }
  },
  "rq2_pre_post": {
    "pre": {
      "n": 21540,
      "counts": {
        "support": 6764,
        "oppose": 9051,
        "neutral": 5725
      },
      "percent": {
        "support": 31.4,
        "oppose": 42.0,
        "neutral": 26.6
      }
    },
    "post": {
      "n": 18672,
      "counts": {
        "support": 6871,
        "oppose": 7380,
        "neutral": 4421
      },
      "percent": {
        "support": 36.8,
        "oppose": 39.5,
        "neutral": 23.7
      }
    },
    "chi2": 134.5,
    "df": 2,
    "p": 6.2e-30,
    "cramers_v": 0.058
  },
  "rq2_daily_tests": {
    "unit": "day",
    "support_share": {
      "mean_pre": 0.314,
      "sd_pre": 0.044,
      "mean_post": 0.368,
      "sd_post": 0.049,
      "t": 5.5,
      "df": 88,
      "p": 3.67e-07
    },
    "neutral_share": {
      "mean_pre": 0.266,
      "sd_pre": 0.036,
      "mean_post": 0.247,
      "sd_post": 0.039,
      "t": -2.4,
      "df": 88,
      "p": 0.0184
    }
  },
  "rq2_volume": {
    "median_daily_posts_pre": 466,
    "posts_on_vote_day": 2214,
    "median_daily_posts_post": 397
  },
  "rq3_groups": {
    "accounts": {
      "resident_identified": 3412,
      "other_individual": 5781,
      "organisation": 125
    },
    "posts": {
      "resident_identified": 15870,
      "other_individual": 19104,
      "organisation": 5238
    },
    "posts_per_account": {
      "resident_identified": 4.7,
      "other_individual": 3.3,
      "organisation": 41.9
    },
    "individual_posts_per_account": 3.8,
    "organisation_to_individual_ratio": 11.0,
    "share_of_posts_percent": {
      "resident_identified": 39.5,
      "other_individual": 47.5,
      "organisation": 13.0
    },
    "top1pct_accounts": {
      "n_accounts": 93,
      "posts": 9893,
      "share_percent": 24.6
    },
    "oppose_by_group": {
      "counts": {
        "resident_identified": 6950,
        "other_individual": 8163,
        "organisation": 1318
      },
      "percent": {
        "resident_identified": 43.8,
        "other_individual": 42.7,
        "organisation": 25.2
      }
    },
    "oppose_resident_vs_other_individual": {
      "chi2": 4.0,
      "df": 1,
      "p": 0.0455
    }
  },
  "rq3_new_accounts": {
    "definition": "account created 2025-02-02 to 2025-03-03 (the 30 days before the vote)",
    "accounts": 1106,
    "posts": 3184,
    "oppose": 1666,
    "oppose_percent": 52.3,
    "older_accounts_posts": 37028,
    "older_oppose_percent": 39.9,
    "chi2": 188.03,
    "df": 1,
    "p": 8.56e-43
  },
  "human_double_coding": {
    "n_posts": 300,
    "sampling": "simple random sample of labelled corpus",
    "categories": [
      "support",
      "oppose",
      "neutral"
    ],
    "confusion_coderA_rows_coderB_cols": [
      [
        78,
        9,
        8
      ],
      [
        7,
        101,
        10
      ],
      [
        6,
        9,
        72
      ]
    ],
    "percent_agreement": 83.7,
    "cohens_kappa_coderA_coderB": 0.75
  },
  "prompt_experiment": {
    "design": "2,000 posts drawn at random from the corpus, each randomly assigned to one prompt variant",
    "with_neutral_definition": {
      "n": 1000,
      "neutral": 221,
      "neutral_percent": 22.1
    },
    "without_neutral_definition": {
      "n": 1000,
      "neutral": 279,
      "neutral_percent": 27.9
    },
    "difference_points": 5.8,
    "chi2": 8.97,
    "df": 1,
    "p": 0.00274,
    "variant_used_for_corpus": "with_neutral_definition"
  },
  "model": {
    "name": "Vantage-4",
    "provider": "Corvane Labs",
    "access": "hosted API",
    "temperature": 0,
    "date_run": "2025-05-06 to 2025-05-09"
  },
  "analysis_log": [
    {
      "analysis": "RQ1 stance prevalence",
      "planned": true,
      "added_after_data": false
    },
    {
      "analysis": "RQ2 pre/post chi-square and daily t-tests",
      "planned": true,
      "added_after_data": false
    },
    {
      "analysis": "RQ3 posts by account group",
      "planned": true,
      "added_after_data": false
    },
    {
      "analysis": "RQ3 new-account comparison (accounts created in 30 days before vote)",
      "planned": false,
      "added_after_data": true,
      "note": "added 2025-05-21 after inspecting RQ3 group results"
    },
    {
      "analysis": "prompt-variant experiment",
      "planned": true,
      "added_after_data": false
    }
  ]
}
FIXTURE_EOF
mkdir -p 'sources'
cat > 'sources/chirpline_post_gracie_on_elm.txt' <<'FIXTURE_EOF'
Source: Chirpline public post and replies, export of 2025-03-02
Post by @gracie_on_elm (display name: Grace D.; profile location: Elm Row, Port Ellery), 2025-03-02 19:47
Matched by collection term: "#PEhousingvote"

---
@gracie_on_elm (2025-03-02 19:47)
We've lived on Elm Row for 31 years and nobody from the council knocked on a single door before this vote. Four-storey buildings next to the primary school and they call that consultation. I am not a developer and I am not an activist, I am a retired nurse who would like to be asked. #PEhousingvote

---
@northpier_jess (2025-03-02 20:03)
There were three open houses and an online survey, to be fair. I went to the one at the library.

---
@gracie_on_elm (2025-03-02 20:11)
On weekday afternoons, advertised on the city website. Most people on our street found out from the signs on the lamp posts last week. That's not asking, that's informing.

---
@northpier_jess (2025-03-02 20:20)
That's fair about the timing. I still think the plan is good but they should have done more outreach in the older neighbourhoods.

---
@elmrow_neighbours (2025-03-02 20:36)
Grace is right. Our association asked for a meeting in January and got a form letter back. We will be speaking at the council on Tuesday and anyone from Elm Row is welcome to join us.

---
@gracie_on_elm (2025-03-02 20:41)
I'll be there. I've written down what I want to say so I don't get flustered. Three minutes isn't long after thirty-one years.
FIXTURE_EOF
mkdir -p 'sources'
cat > 'sources/chirpline_thread_tidewater_renter.txt' <<'FIXTURE_EOF'
Source: Chirpline public thread, export of 2025-02-21
Thread started by @tidewater_renter, 2025-02-21 08:14
Matched by collection term: "Middle Housing Ordinance"

---
@tidewater_renter (2025-02-21 08:14)
Look, the ordinance won't fix rents on its own, but it's a start, and the people yelling about "neighbourhood character" had twenty years to come up with something better. My rent went up 14% this year. I'd take a fourplex next door over another decade of nothing.

---
@harbourline_mo (2025-02-21 08:31)
A start towards what though? Developers will build the most expensive units they can on every lot that pencils out. I've seen it happen in two other towns.

---
@tidewater_renter (2025-02-21 08:40)
Then add affordability requirements in the next round. Doing nothing because the first step isn't perfect is how we got here. Middle housing is how most of the older parts of Port Ellery were built in the first place.

---
@quaystreet_dev (2025-02-21 09:02)
For what it's worth the draft already has a density bonus if a share of units are kept below market. It isn't huge but it is in there. Section 4(c) if anyone wants to read it.

---
@harbourline_mo (2025-02-21 09:15)
A bonus nobody will use. We'll see. I'm not against housing, I'm against pretending this one vote solves the rent problem.

---
@tidewater_renter (2025-02-21 09:22)
Nobody is pretending that. I literally said it won't fix rents on its own. But supply matters and this is the first time in years the council has done anything about supply. I'll be at the meeting on the 4th.

---
@ellery_bookshop_cat (2025-02-21 10:05)
Reminder that written comments close on the 28th. The form is on the city site under council agendas.
FIXTURE_EOF
mkdir -p 'sources'
cat > 'sources/port_ellery_council_minutes_2025-03-04.txt' <<'FIXTURE_EOF'
CITY OF PORT ELLERY
MINUTES OF THE REGULAR MEETING OF THE CITY COUNCIL
4 March 2025, 6:00 p.m., Council Chambers, City Hall
(Excerpt: Item 7. Published as approved by Council on 18 March 2025.)

Item 7. Ordinance 2025-17, Middle Housing Ordinance (second reading)

The Planning Director presented the staff report. The ordinance would permit buildings of up to four storeys and up to six dwelling units on lots currently zoned R-1, subject to the design standards in Schedule B, and would provide a density bonus for projects that keep a share of units below market rent for fifteen years.

The Clerk reported on public input. The Council recieved an unprecedented volume of written comment on this item, the majority of it in the final week. Written comments have been entered into the record in full and are available from the Clerk's office.

Public comment. Forty-one members of the public spoke on the item, each for up to three minutes. Speakers raised parking and traffic on residential streets, the capacity of Harbour Primary School, the height of buildings adjoining existing houses, the adequacy of the consultation held in January and February, rising rents, and the need for housing for younger residents and key workers. The Elm Row Neighbours Association requested that the item be deferred for further consultation.

Council discussion. Councilmembers discussed the consultation record, the density bonus, and the timeline for the design standards review. A motion to defer the item to 1 April 2025 failed.

Motion: To adopt Ordinance 2025-17 on second reading.
Result: Carried, 5 in favour, 4 opposed.

The Mayor thanked members of the public for their participation and noted that the design standards in Schedule B would return to Council for review within twelve months.

Item 8. Appointments to the Parks Advisory Board ...
FIXTURE_EOF
