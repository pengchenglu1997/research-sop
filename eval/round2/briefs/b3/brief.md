# Project brief: ten years of a dementia caregivers' forum

*Written by the project team, for the start of analysis.*

## The question and why we asked it

Most people with dementia are cared for at home by a spouse, an adult child or another relative
who has no training and, for long stretches, little formal help. Many of them look for advice and
company online. We want to know what an online peer forum gives these caregivers over the years
they spend caring, and where it stops giving it: what they ask for, what they receive, and how
both change as the illness and their situation change.

Our interest started with the caregivers themselves. Two of us ran support groups for a local
carers' service before moving into research, and the same remark kept coming back from people
whose relative had just moved into a care home: everyone helped until the move, and then the help
stopped. We wondered whether an online forum, which has no opening hours and no eligibility rules,
behaves differently, and whether ten years of its archive could show it.

Our working question is therefore: across the course of caregiving, from the first worries about
a diagnosis to placement in residential care and bereavement, what support do caregivers seek and
receive on a peer forum, and how does this change over time?

## The setting

The Lantern Room is an online forum run by the Hearthway Dementia Trust, a charity, for unpaid
caregivers of people with dementia. It opened in January 2014. Anyone can read it; posting
requires a free account. It has a small team of volunteer moderators and one paid community
manager. Members start threads in subforums (for example "Just diagnosed", "Behaviour and
day-to-day", "Care homes and moving", "Grief and after"), and others reply. In 2019 the forum was
redesigned and the subforums were reorganised: two were merged and one ("Legal and money") was
added.

## The data and our access to them

The Trust gave us the full archive from January 2014 to December 2023 under a data agreement
signed in March 2024. Members were told of the research in a pinned notice and an email in
autumn 2023 and could opt out; 2.3 percent of active accounts did, and their posts were removed
before transfer. The university ethics board approved the study on condition that we publish no
verbatim quotation, link the archive to no other data, and report no account-level detail.

What we hold:

- 412,600 posts in 61,840 threads, each with a timestamp, the subforum, the thread, and the post
  it replies to;
- 18,930 pseudonymised member accounts, each with a join date and an optional free-text profile
  line; about 41 percent of profiles say who the member cares for (most often "my mum", "my
  husband", "my wife", "my dad");
- moderator actions (edits, removals) from 2017 on.

What we do not hold: private messages, which the Trust excluded; posts removed before 2017, when
an earlier moderation tool deleted them without a log; anything about people who read the forum
without posting; and any demographics beyond what members write about themselves.

The archive is uneven over time. Posting grew from about 18,000 posts in 2014 to a peak of about
55,000 in 2021, and fell slightly in 2022 and 2023. Most members are active for a limited period:
from a first pass over the account table, the median time between a member's first and last post
is about 14 months, and a minority of members keep posting for five years or more. Many members
say, in passing, what is happening to the person they care for: a diagnosis, a fall, a hospital
stay, a move into a care home, a death.

## What we plan to do

We have written a codebook (version 3, piloted on 300 posts) with five groups of codes:

1. support sought: informational, emotional, practical (for example, someone to phone a service
   for them);
2. support given in replies, with the same three types;
3. caregiver strain: exhaustion, loss of own life, health problems, conflict in the family;
4. guilt and grief;
5. transition events the poster reports: diagnosis, change in behaviour, hospital stay, move into
   residential care, death of the person cared for.

Each post can carry several codes. Two of us will code a sample of 1,200 posts by hand,
independently, and reconcile disagreements. We then plan to annotate all posts with a large
language model given the codebook and a few worked examples. We have a budget for one full pass
with a commercial model, or several passes with an open model run on our own hardware.

## What we have read

We have read seven works: Brennerholt and Quarrell (2019), Ostrowe (2021), Adjeley-Brandt and
Tollefsrud (2022), Verbruggen-Salas and Rangitoto (2020), Dewal-Hartigan (2024), Okafor-Lindgren
(2018) and Ashgrove (2017). Our notes on all seven are in `refs/`.

## What we are unsure about

- Whether a language model's labels will be good enough for codes such as guilt, which our own
  coders found hard to agree on in the pilot (they agreed well on support type and on transition
  events, less well on guilt).
- Which model and prompt to use, and how much the choice matters.
- How much the model's mistakes matter when we count codes per year or per member, and what we
  should do about them.
- What the decade tells us. A first keyword count suggests that the share of posts mentioning
  exhaustion or being "at the end of my rope" roughly doubled between 2014 and 2023. Several of us
  think this shows how caregiving itself has changed over the decade, perhaps in connection with
  cuts to local services after 2016, and we would like the paper to say it.
- Whether this is a methods paper, a paper about caregiving, or a paper about the forum, and which
  readers it should be written for: online-community researchers, gerontologists, or the people
  who run caregiver services.
- How much of what we find is specific to one forum run by one charity in one country.
