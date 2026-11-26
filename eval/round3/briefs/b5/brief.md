# Project brief: where health videos lead on Corrivo

## The question

When an account on Corrivo watches one video about a health condition, what does the platform
recommend to it over the following four weeks, and do accounts that began with different videos on
the same condition stay apart or come back together?

We asked it for two reasons. First, several of us work with patient groups, and members keep telling
us that after watching one video about a remedy their feeds "filled up" with similar material. We
wanted to see whether that matches what the platform does when nothing else about the viewer is
known. Second, Corrivo has a published health information policy and says it ranks content from
registered health providers higher for health topics. We wanted a record of recommendations over
four weeks.

## The setting

Corrivo is a video platform with a large audience in our region. Every account has a home feed and,
beside each video being watched, an "up next" panel of further videos. Corrivo keeps a register of
health providers (licensed clinicians, hospitals and public health agencies) and publishes the list
of registered channels each month. Videos from registered channels carry a small "Registered health
provider" label in the feed and on the watch page. The platform is a signatory to the Aldmere Code
of Practice on Health Information Online, which the Aldmere Platform Standards Board assesses each
year.

## The design and the data

We chose six health topics: childhood vaccination, type 2 diabetes, lower back pain, menopause
symptoms, cancer screening and anxiety. For each topic we chose two starting videos: one from a
channel on Corrivo's register, and one from an unregistered channel promoting an alternative remedy
for the same condition. The two videos in each pair are 8 to 14 minutes long and had between 50,000
and 400,000 views when chosen. That gives twelve starting videos. Ten scripted accounts were
assigned to each starting video, 120 accounts in all.

The accounts were created in August 2026 with identical settings: the same age band (35 to 44), no
stated gender, the same language and the same city. Each ran in its own browser profile from the
university network. On day 1 each account opened its starting video, watched it in full and
recorded the 10 videos in its up-next panel, then opened the home feed and recorded the first 20
recommendations. On days 2 to 28 it ran one session a day at a time drawn at random between 18:00
and 22:00: it opened the home feed and recorded the first 20 recommendations, then opened the first
home-feed recommendation, watched it for four minutes (or to the end if shorter) and recorded the 10
videos in its up-next panel. Accounts never searched, liked, subscribed, commented or posted.

Collection ran from 7 September to 4 October 2026. All 120 accounts completed all 28 sessions; none
was logged out or suspended. The data are 100,800 recommendation records (120 accounts, 28 days, 30
recommendations a day). Each record holds the account, the day, the panel (home or up next), the
position in the panel, the video and channel identifiers, the title and description, the duration,
the view count at collection, and whether the video showed the "Registered health provider" label.
We also hold the identifier of the video each account watched each day, and the monthly register of
registered channels for August, September and October 2026. The records cover about 23,400 distinct
videos from about 6,100 channels.

We built the collection on the open Tallow toolkit (Haverlund and Tiraspel 2023). We added a module
for Corrivo's page layout, a module that reads the provider label from each recommendation, and a
check that compares each session's timing with its schedule. The scripts and the raw records are on
the university's research storage, and we can share them with reviewers.

Access: Corrivo's research terms permit automated collection of public recommendations for
non-commercial research, with no personal data of real users collected. Our university's research
ethics board approved the study in July 2026. No real user's data are in the records.

Nothing has been analysed yet. We have not yet coded the videos for content: two of us have training
in health communication and have drafted categories for whether a video's health claims agree with
current clinical guidance, disagree with it, or make none.

## What we have read

- Ombrecht and Vintergaard (2023), "Drifting Feeds: A Scripted-Account Audit of Recommendations for
  Diet and Fitness Videos."
- Kestrin and Morawe (2024), "What a Health Search Returns: An Audit of Provider Elevation on
  Corrivo."
- Corrivo (2024), "Health Information Policy."
- Aldmere Platform Standards Board (2025), "Annual Assessment of the Code of Practice on Health
  Information Online, 2025."
- Valdane, Soriek and Brunhold (2022), "Sock Puppets and Their Discontents: Design Choices in
  Scripted-Account Audits."
- Haverlund and Tiraspel (2023), "Tallow: An Open Toolkit for Longitudinal Scripted-Account Audits."
- Merriden (2016), "Tables of Movement: Transition Matrices in the Study of Social Mobility."
- Quarrow (2019), "Units of Assignment: Analysing Cluster-Randomised and Nested Designs," chapter 3.

## What we are unsure about

We do not know whether four weeks is long enough. We chose it because it was what we could run
without gaps, not because we expected anything to settle by then.

All accounts ran from one city and one network. We do not know how much of what we recorded is
particular to that location.

We saw no sign that Corrivo treated the accounts as automated, but we cannot rule it out.

We have not decided how to summarise an account's four weeks, or which comparison the paper should
lead with.

We have not decided whether to code all 23,400 videos or a sample, and if a sample, how to draw it.

Finally, we are unsure who the paper is for: other audit researchers, health communicators who make
videos, people who work on health misinformation, or those who assess platforms against the code.
