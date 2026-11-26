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
