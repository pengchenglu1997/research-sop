# Project brief: state-media labels on Tessavid

*Written by the project team, November 2026. Stage: data in hand, no analysis run, nothing drafted.*

## The question and why we asked it

On 4 March 2025, the video-sharing platform Tessavid began attaching a label ("State-affiliated
media") under videos posted by channels it classed as state-affiliated media. It did so in six
countries only. In the other countries where Tessavid operates, the same channels kept posting
with no label. The platform's announcement said the six countries were chosen because "national
elections are due within the coming year", and that the rollout elsewhere would "follow review".
At the time of writing, eighteen months later, it has not.

Our question is what the label did to the audience of labelled channels: whether people watched
and commented on their videos less, and whether the comments under those videos changed. We asked
it because most of what is known about labels of this kind comes from survey experiments, in
which respondents rate the credibility of a post shown with or without a label. Those studies find
that labels lower credibility ratings, but they cannot say whether people who meet a label in
their own feed, with no researcher asking them anything, watch less, comment less, or keep going
as before. The one field study of a comparable policy that we know of (Hallqvist and Moreau-Ilunga
2022) compared one country before and after a label, with no state-affiliated accounts left
unlabelled to compare against, and could not tell
the label from anything else that changed at the same moment. A rollout in some countries and not
others, on a known date, looked to us like a chance to do better.

## The setting

Tessavid hosts short and long videos and is used in about forty countries. A channel is labelled
if the platform's own policy team classes it as "state-affiliated media": an outlet whose editorial
line the platform judges to be under the control of a government, usually through ownership or
direct funding. The platform publishes the list of labelled channels. The label is a grey line of
text under the video player with a link to a help page; it does not reduce a video's ranking,
according to the platform's policy page, though we cannot check that.

The six labelled countries are of different sizes and regions. We chose fifteen unlabelled
countries as comparisons, where the same or similar state-affiliated channels are active and the
platform's research API offers enough data. We picked them before looking at any outcome data, by
language and by the presence of at least one channel on the platform's list.

Alongside the platform's list, we built our own list of 212 channels with documented state funding
or ownership that the platform did not label: outlets registered as private companies but funded
by a ministry, regional broadcasters owned by a state holding company, and channels run by
state-funded "cultural" agencies. We built it from public funding records and the mapping work of
Osei-Brandvold (2024). These channels went unlabelled in every country, including the six.

## The data and our access to them

All our data come from the Tessavid Researcher API, to which our university was admitted in 2024.
The API does not return all public videos. For each country and day it returns a random sample of
the videos uploaded that day, at a sampling fraction that Tessavid documents per country: 1% for
the largest countries, 5% for mid-sized ones and 20% for the smallest. The fractions did not
change during our window, according to the documentation; Brannagan and Ferreira-Haukeland (2023) report that on
another platform such fractions did change without notice, and we have no way of checking this
for Tessavid. Within a sampled video we get its channel, upload date, title, duration, the view
count at the time we retrieved it, and up to the first 500 comments with their timestamps and
text. Commenter identifiers are hashed per video, so we cannot follow one person across videos.

We collected data for 20 weeks before and 20 weeks after 4 March 2025, in all 21 countries. In
total we hold 48,310 sampled videos from 1,906 channels (the platform's labelled channels, our 212
unlabelled state-linked channels, and a random set of other news and politics channels), and about
2.4 million comments. We retrieved each video once, between 30 and 60 days after its upload, so
view counts are cumulative to an age that varies by up to a month. Videos deleted before
retrieval are missing; we do not know how many.

To describe comments we ran an off-the-shelf multilingual sentiment model over all of them and a
keyword list for hostility toward the outlet ("propaganda", "liar" and their translations). We
hand-coded 300 comments in two of the languages and the model's agreement with us was moderate; in
the other languages we have not checked it.

## What we have read

Achterberg and Solberg-Nwosu (2021), a survey experiment on how labels shift credibility ratings.
Hallqvist and Moreau-Ilunga (2022), the single-country field study above. Brannagan and
Ferreira-Haukeland (2023), on what sampled research APIs return and miss. Osei-Brandvold (2024), on state-linked
channels that labelling policies do not cover. Velde and Kashani (2023), on comment sections under
state-media videos and the classifiers used to describe them. From outside our field, a colleague
pointed us to Lindqvist-Barros (2019) on estimation from samples drawn with unequal
probabilities, and to Rautenbach and Achebe-Torvik (2020) on difference-in-differences when the
treatment is assigned to a small number of groups.

## What we are unsure about

We are unsure what the paper's contribution should be.

We are unsure how to handle the differing sampling fractions across countries, and whether the
API's view counts, taken at different ages, can be compared before and after the change.

We are unsure about the comparison countries. The platform chose the six countries for their
coming elections, and election campaigns change how much people watch news channels, state or
not. We do not know how far this undermines a comparison with countries that had no election.

We are unsure whether the sentiment model is good enough to say anything about the comments, and
whether the hostility keywords mean the same thing in every language.

We are unsure whether our list of unlabelled state-linked channels is complete or consistent
across countries; it is better in the countries whose languages we read.

Finally, we are unsure which readers to write for: researchers of platform governance and
political communication, who know the label studies, or the platform policy and regulatory
people who decide where labels go.
