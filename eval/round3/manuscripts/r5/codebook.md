# Codebook: news-page annotation for the Quillon validation set

Version of 2025-07-03, written after classification ended and before annotation; section 4 (the
file description) added 2025-07-08. Annotation of the validation set was scheduled for 4 to 7 July
2025.

## 1. Sample

280 page visits drawn at random, after the withdrawal deadline, from all visits donated by the
1,296 retained donors, one visit per donor at most. Each sampled address was opened by the
annotators in a clean browser with no log-in. Whether Quillon's content fetch had succeeded for the
page is recorded in `fetch_ok` (1 = content retrieved, 0 = fetch failed and Quillon used its URL
model alone).

## 2. Definition

A page is **news** when its main content is a report, analysis or commentary on current public
affairs, politics, the economy, society, or events, produced by an organisation that publishes such
content regularly. This includes articles, live blogs, opinion columns and news video pages, and
the front and section pages of news outlets.

A page is **not news** when its main content is anything else, including on a news outlet's site:
weather forecasts, recipes, puzzles, horoscopes, classified advertising, shopping, television
listings, account and subscription pages, and sports results pages without accompanying reporting.

Paywalled pages are judged from what the page shows without logging in (headline, standfirst,
first paragraph).

## 3. Procedure

1. The annotation tool shows the page address, a live link to the page, and Quillon's label for
   the page, pre-selected in the label field to speed up annotation.
2. Each annotator confirms the pre-selected label or changes it, and may add a note.
3. Two annotators (A and B) label every page; they work separately and do not see each other's
   labels.
4. Pages on which A and B disagree go to a third annotator, who sees both labels and notes and
   decides. The adjudicated label is `human_label`.
5. Annotators were trained on 40 practice pages not in the validation set.

## 4. File

`data/validation_gold.csv`, one row per page:

| Column | Content |
|---|---|
| page_id | G001 to G280 |
| fetch_ok | 1 if Quillon retrieved the page content, 0 if not |
| coder_a, coder_b | labels of annotators A and B (news / not_news) |
| human_label | adjudicated label |
| quillon_label | Quillon's label |
| domainlist_label | news if the page's domain is on the 412-domain list, else not_news |
