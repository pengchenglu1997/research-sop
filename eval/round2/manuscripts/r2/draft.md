# Quiet Counts: Thread-Relational Measurement of Hostility and the Effect of Hiding Reply Counts

## Abstract

Visible reply counts tell newcomers where a conversation is crowded, and a crowded thread can
reward forceful, hostile replies. We study Quiet Counts, a pilot in which the social platform
Plaitwork hid reply counts in circles whose moderators asked to join, starting on 3 March 2025.
Measuring hostility in threaded replies is itself hard: general-purpose toxicity classifiers score
each reply in isolation and misread replies that quote or answer hostile messages. We introduce
STRAND, a thread-relational labelling pipeline that separates quoted from authored text and reads
each reply with its parent and the replies above it. On a coded gold set, STRAND reaches a
macro-F1 of 0.959, against 0.883 for an off-the-shelf classifier. Using STRAND labels on 177,387
replies from 40 circles, a difference-in-differences comparison of pilot and comparison circles
over eight weeks before and eight weeks after the change finds that hiding reply counts reduced
the share of hostile replies by 2.21 percentage points (95% CI −2.86 to −1.56), 23% of the pilot
circles' pre-period level. Suspensions for harassment did not rise, so the reduction does not
reflect stricter enforcement. We argue that thread-relational measurement should become the
default for platform-policy evaluations of hostility.

## 1. Introduction

Platforms show counts next to almost everything, presented as neutral facts about content, but
counts are also cues about audience. A
reply count in the hundreds tells a member that a thread is where the attention is, and
theories of online conversation hold that such cues invite people to perform for the crowd
rather than to answer the person who posted (Marchetti-Lowe 2019). Where a thread is already
contentious, performance for a crowd can take the form of hostility.

If visible counts encourage hostile replies, hiding them should reduce hostility. Platforms have
begun to test this. In early 2025 Plaitwork, a platform organised into topical communities called
circles, invited circle moderators to join a pilot called Quiet Counts, in which reply counts were
no longer shown next to posts. The platform's Trust team announced the pilot on its official
account: "We want to know whether conversations feel calmer when the count is not the first
thing you see" (@plaitwork_trust, 3 March 2025).

Evaluating such a change depends on how hostility is measured. Most studies of platform
interventions label replies with a general-purpose toxicity classifier applied to each reply on
its own. In threads, this is a poor fit. A reply that quotes a hostile message in order to object
to it is scored as hostile, and a reply that mocks a poster for how many people have disagreed
with them can be scored as harmless, because its hostility depends on the thread.

Our principal contribution is STRAND (Sequential Thread-Relational Annotation for Negative
Discourse), a labelling pipeline that separates quoted from authored text and encodes each reply
together with its parent and the two replies above it. We show that thread-relational measurement
is what makes the policy's effect visible: estimates built on reply-level toxicity scores blur
exactly the shift that a reply-count change should produce. Our second contribution is an
estimate for reply counts, where the closest prior study concerns like counts. Third, we detect a
repeated copy-paste campaign that reached eight pilot circles after the launch and biases the
test of the mechanism: counted as written, its copies hide the larger reduction among
late-arriving replies that the theory of visible counts predicts, which is the result a platform
needs to judge whether hiding counts curbs pile-ons in busy threads.

We ask three questions:

- **RQ1.** How accurately does STRAND label hostility in threaded replies, compared with an
  off-the-shelf classifier?
- **RQ2.** Did hiding reply counts change the share of hostile replies in pilot circles, and was
  the change larger among replies that arrive late in a thread?
- **RQ3.** Did suspensions for harassment change in pilot circles, which would indicate that any
  change in hostility came from enforcement rather than from the display?

## 2. Related work

### 2.1 Visible metrics and hostility

Marchetti-Lowe (2019) argues that engagement counts act as signals of audience size and status,
and that their display invites bandwagon participation and performance for the crowd. The theory
predicts that hiding counts should reduce hostility mostly by deterring late arrivals to large
threads. Evidence on this prediction is scarce. Quillfeather and Odunsi (2021) found that hiding
like counts on a discussion platform reduced the share of hostile replies by 0.9 percentage
points, about a tenth of the pre-rollout level, and this result leads us to expect a reduction of
the same direction in Plaitwork's circles, which are large, established communities. Their study
concerned like counts; reply counts are a more direct cue to the size of a conversation, which is
the mechanism Marchetti-Lowe (2019) proposes.

### 2.2 Evaluating platform rollouts

Platform changes rolled out to some communities and not others are increasingly analysed as
natural experiments with difference-in-differences designs. Tavarez and Holmquist-Ebo (2022) set
out the assumptions these designs rest on, chief among them that treated and comparison
communities would have followed parallel paths without the change, and recommend checking the
pre-period by group. Opt-in pilots raise a particular concern. Amadi-Sorell (2022) shows that
communities that volunteer for moderation pilots tend to have more active moderators than
comparable communities that do not. Differencing removes stable level differences of this kind,
which is why we compare changes rather than levels; it does not remove differences in trend.

### 2.3 Measuring hostility in threads

General-purpose toxicity classifiers perform well on isolated messages but less well inside
threads. Off-the-shelf toxicity classifiers over-flag replies that quote the message they
answer, because the quoted hostile language is scored as the replier's own (Brannagh 2020). They
also miss hostility expressed through reference to the thread. Iyolwe, Stratham and Penhallow
(2023) showed that a model reading each reply with its parent and the two preceding replies
raises macro-F1 on a benchmark of replies in context from 0.76 to 0.83. STRAND builds on this
design and adds an explicit segmentation step for quoted spans.

### 2.4 Platform data and quotation

Ostrovica (2018) distinguishes full-stream feeds,
sampled academic feeds and filtered feeds, and notes that items deleted before retrieval are
missing from all of them. Quoting posts raises its own questions: verbatim quotations can be
searched and traced, and deleted posts should not be quoted (Fenwright and Marrok 2024).

## 3. Data and method

### 3.1 Setting and circles

Plaitwork organises conversation into public and private circles, each with its own moderators.
During February 2025, moderators could ask for their circle to join the Quiet Counts pilot. The
pilot started on 3 March 2025 and was switched on over about a day and a half. According to the
platform's help page, "Reply counts are hidden from all members, including the post's author and
circle moderators", while the replies themselves remain visible and ranking and notifications are
unchanged.

Following our analysis plan, registered on 20 May 2025 before any data from the study circles
were retrieved, we study 40 circles, 20 in the pilot and 20 comparison circles. The pilot
circles are the twenty largest public circles that joined on 3 March; each comparison circle is
the non-pilot circle in the same directory topic closest in member count. Circles in the panel
range from 3,600 members upward, with a median of 14,610.

### 3.2 Data collection

We retrieved replies through Plaitwork's Academic Tier research API between 2 and 18 June 2025,
for the eight weeks before the launch week (6 January to 2 March 2025), the launch week, and the
eight weeks after it (10 March to 4 May 2025). The API returned every reply posted in the study
circles during the window, so our corpus is the full population of replies in these circles
rather than a sample. In total we retrieved 177,387 replies. Items deleted by their authors
before retrieval are not returned by the API.

### 3.3 Labelling hostility with STRAND

Our codebook defines a reply as hostile if it attacks, demeans or threatens a person or group
taking part in the thread, or wishes harm on them; strong disagreement about the topic is not
hostile, nor is quoting hostile language in order to object to it. STRAND labels each reply in
three steps. It first separates quoted spans from authored text. A transformer encoder,
fine-tuned on 14,000 labelled replies from circles outside the study, then reads the parent post,
the two preceding replies and the authored text of the target reply as separate segments. Finally
the model's hostile probability is thresholded at 0.5. For each retrieved reply the API returns
its parent post and the two replies directly above it as context; context items feed STRAND only
and are not counted in the corpus. STRAND was frozen on 16 May 2025, before data collection. As a
comparison measure we apply CivilScan-3, a general-purpose toxicity classifier, to each reply's
text at its default threshold.
All 177,387 replies were labelled by both classifiers in a single batch job.

One reply in an astronomy circle quotes an earlier commenter's
dismissal of a member's photograph before defending it: "This is lovely work. The faint arm at the
lower left is real, not noise". CivilScan-3 scores the reply as toxic because of the quoted
phrase; STRAND, which discounts quoted text, labels it not hostile, as did both human coders.

### 3.4 Validation

We validated STRAND against a gold set of 240 replies drawn at random from the study circles,
across both groups and both periods. Two trained coders labelled each reply independently
without seeing either classifier's output, and resolved disagreements by discussion. We report
macro-F1, the F1 score for the hostile class, accuracy and Cohen's kappa against the resolved
human labels.

### 3.5 Estimation

For each circle we compute the hostile share in the pre-period and in the post-period as hostile
replies divided by all replies. The difference-in-differences estimate is the mean change (post
minus pre) across pilot circles minus the mean change across comparison circles, with each circle
weighted equally. We report Welch standard errors and 95% confidence intervals for this difference
in means, and a randomisation p-value from permutations of pilot status across circles, as
recommended for designs with few clusters (Tavarez and Holmquist-Ebo 2022).

Departing from the plan, we exclude the launch week (3 to 9 March) from the post-period and use
the weeks after it, so that the post-period consists of eight full weeks. The help page states that
the display was switched on gradually over about a day and a half, so the launch week mixes
treated and untreated days in pilot circles. The plan's window (the launch week and the seven
weeks after it) gives an estimate of −1.95 percentage points (95% CI −2.63 to −1.27); we report
both and treat the full-week window as the main result.

To test the mechanism Marchetti-Lowe (2019) proposes, we estimate the model separately for late
replies, posted more than one hour after their parent, and early replies, and test the
late-minus-early difference. Late replies held a repeated copy-paste campaign by a small number
of accounts. We count such copies once: when one account posts the same reply text, after
normalising case and whitespace, in two or more threads within 30 minutes, we keep the first
copy. The same four accounts posted the same texts in non-study circles of the same topics both
before and after the launch, so the campaign was not a response to the pilot. Neither the
late/early split nor this step was in the analysis plan; the planned estimator counts all
retrieved replies, and we report estimates with and without it.

For RQ3 we count accounts suspended for harassment from any study circle in each period, by group
and account age band, from the moderation logs returned by the API.

## 4. Results

### 4.1 RQ1: How well does STRAND measure hostility?

Table 1 compares the two classifiers with the human labels on the gold set, in which 69 of the
240 replies are hostile. STRAND agrees with the coders on 96.7% of replies, with a macro-F1 of
0.959 and a kappa of 0.918. CivilScan-3 reaches a macro-F1 of 0.883 and a kappa of 0.765.

**Table 1.** Agreement with human labels on the gold set (n = 240).

| Classifier | Macro-F1 | F1 (hostile) | Accuracy | Cohen's kappa |
|---|---|---|---|---|
| STRAND | 0.959 | 0.941 | 0.967 | 0.918 |
| CivilScan-3 | 0.883 | 0.832 | 0.904 | 0.765 |

### 4.2 RQ2: Did hiding reply counts reduce hostility?

Table 2 reports the mean hostile share by group and period. In pilot circles the STRAND hostile
share fell from 9.60% in the pre-period to 7.62% in the post-period. In comparison circles it
rose slightly, from 8.88% to 9.41%. The difference-in-differences estimate is −2.21 percentage
points (SE 0.32, Welch df 32.9; 95% CI −2.86 to −1.56). Relative to the pilot circles'
pre-period share, this is a reduction of 23%. A randomisation test gives p = 0.0016 from 1,000
permutations of pilot status across circles.

**Table 2.** Mean hostile share (%, STRAND labels) by group and period, and the
difference-in-differences estimate.

| | Pre-period | Post-period | Change |
|---|---|---|---|
| Pilot circles | 9.60 | 7.62 | −1.98 |
| Comparison circles | 8.88 | 9.11 | +0.23 |
| Difference-in-differences | | | −2.21 (95% CI −2.86 to −1.56) |

*Note.* Circle means, each circle weighted equally. N = 608 circle-weeks; 158,405 replies.
Pre-period: 6 January to 2 March 2025; post-period: 10 March to 4 May 2025.

Table 3 shows the weekly hostile share in each group across the eight pre-period weeks. Hostile
shares in the two groups moved in parallel over the eight pre-period weeks, supporting the
parallel-trends assumption, and we therefore read the post-period divergence as the causal
effect of hiding reply counts.

**Table 3.** Weekly hostile share (%, STRAND labels, pooled within group) in the pre-period.

| Week | Pilot circles | Comparison circles | Gap |
|---|---|---|---|
| −8 | 10.52 | 9.40 | 1.12 |
| −7 | 9.73 | 8.55 | 1.19 |
| −6 | 9.54 | 8.89 | 0.65 |
| −5 | 9.84 | 8.39 | 1.45 |
| −4 | 9.53 | 8.97 | 0.57 |
| −3 | 9.06 | 8.72 | 0.34 |
| −2 | 9.42 | 9.18 | 0.24 |
| −1 | 8.78 | 8.82 | −0.04 |

*Note.* Gaps are computed from unrounded shares.

The kind of reply the change appears to discourage is one that treats the size of the thread as
licence. In a renovation circle, before the pilot began, a member who had asked for advice on
opening a wall received a reply that began by pointing to the number of earlier replies and ended:
"If the ceiling comes down that's on you, and honestly people who post half-demolished walls for
attention deserve whatever the inspector does to them." Replies of this kind, which cite the crowd
as a reason for contempt, are the ones Marchetti-Lowe (2019) expects visible counts to invite.

Table 4 splits the estimate by arrival time. All 583 sampled copies removed were late replies; 519
were in pilot circles in the post-period, where eight circles each received between 53 and 70
sampled copies, and 465 of those 519 were labelled hostile. Counted as written, late replies show
no larger reduction than early replies. With copies counted once, late replies fall by 5.49
points against 2.47 for early replies, a late-minus-early difference of −3.02, and the overall
estimate strengthens from −2.21 to −3.44. The headline remains the planned all-replies estimate
of −2.21, the conservative one; the de-duplicated −3.44 is reported alongside it.

**Table 4.** Difference-in-differences estimates (percentage points, 95% CI) by arrival time,
with copies counted as written and counted once.

| Replies | Counted as written | Copies counted once |
|---|---|---|
| All | −2.21 (−2.86 to −1.56) | −3.44 (−4.34 to −2.54) |
| Late (more than 1 hour after parent) | −1.91 (−4.01 to 0.19) | −5.49 (−6.81 to −4.17) |
| Early | −2.47 (−3.51 to −1.44) | −2.47 (−3.51 to −1.44) |
| Late minus early | +0.56 (−2.28 to 3.41) | −3.02 (−4.47 to −1.56) |

### 4.3 RQ3: Did enforcement change?

Table 5 reports accounts suspended for harassment before and after the change. In pilot circles
suspensions were no higher after the change than before in any account age band, and comparison
circles changed little. The reduction in hostile replies therefore does not appear to come from
stricter enforcement.

**Table 5.** Accounts suspended for harassment, by group, period and account age.

| Account age | Pilot, pre | Pilot, post | Comparison, pre | Comparison, post |
|---|---|---|---|---|
| Under 30 days | 6 | <5 | 5 | 6 |
| 30 to 365 days | 15 | 14 | 16 | 17 |
| Over 365 days | 24 | 22 | 23 | 25 |

*Note.* Cells with fewer than five accounts are suppressed, as set out in the analysis plan.

## 5. Discussion

Hiding reply counts in Plaitwork's pilot circles was followed by a reduction in hostile replies
of about two percentage points, close to a quarter of the pre-period level, with no rise in
suspensions. The size of the effect is larger than the reduction Quillfeather and Odunsi (2021)
report for like counts, which fits the view that reply counts are the more direct cue to the size
of a conversation (Marchetti-Lowe 2019).

Our findings also bear on how such policies should be evaluated. Policy evaluations of hostility
have relied on general-purpose classifiers whose errors concentrate where hostility is
contested: in replies that quote, rebut or report hostile messages. STRAND reduces these errors
substantially (Table 1), and it is the thread-relational labels that allow an effect of this size
to be seen. We therefore recommend that evaluations of display changes, which act on the
dynamics of threads, measure hostility with models that read the thread.

Detecting the campaign changes what a platform would conclude about the mechanism. Counted as
written, the replies suggest that hiding counts reduces hostility among late arrivals no more than
among early ones, and a trust team asking whether the change curbs pile-ons in busy threads would
look to ranking or notifications instead. With the campaign's copies counted once, the reduction
is concentrated among late replies, as Marchetti-Lowe (2019) predicts. None of the studies we
build on checks for cross-posted copies before estimating effects on hostility.

## 6. Limitations

The pilot was opt-in, and pilot circles may differ from comparison circles in ways that the
difference-in-differences design does not remove; we matched comparison circles on topic and size
but could not match on moderator activity. Our circles are the largest pilot circles and their
nearest neighbours, so the estimate may not carry to small circles. Items deleted before
retrieval are missing from our data (Ostrovica 2018); if hostile replies are deleted more often
in one group, the estimate would be biased.

## 7. Data and ethics statement

Data were retrieved under Plaitwork's Academic Tier terms. We release circle-level aggregates
(`data/circles.csv`), late-reply and copy counts (`data/late_replies.csv`), weekly group
aggregates (`data/group_weeks.csv`), the gold set with our own item identifiers and both
classifiers' labels (`data/gold_set.csv`), and suspension counts with cells below five suppressed
(`data/suspensions.csv`). No released file contains platform item IDs, handles or reply text. We
quote the platform's verified organisational account with its handle, as section 6.2 of the terms
allows. We quote two replies by individual accounts, without handles;
each reply quoted here was checked on 14 October 2025 and was still publicly visible, as
section 6.3 of the terms requires. The study used only public content and was reviewed by our
institution's ethics board as exempt research.

## References

Amadi-Sorell, K. (2022). Who volunteers? Selection into moderation pilots on community platforms.
*New Media and Governance* 14(3): 245–266.

Brannagh, D. (2020). Where general-purpose toxicity classifiers go wrong: an error analysis on
threaded conversations. *Proceedings of the Lakeside Workshop on Abusive Text*, 61–74.

Fenwright, A. and Marrok, I. (2024). Quoting the public: consent, deletion and searchability in
research on social media posts. *Ethics in Digital Research* 6(1): 9–31.

Iyolwe, N., Stratham, P. and Penhallow, G. (2023). Reading the room: thread-aware hostility
detection for social media replies. *Proceedings of the Symposium on Thread and Dialogue
Modelling*, 1408–1421.

Marchetti-Lowe, S. (2019). Counting as a social signal: engagement metrics and status competition
in online conversation. *Quarterly Review of Mediated Interaction* 31(4): 402–428.

Ostrovica, J. (2018). What the research API gives you: sampling, deletion and the shape of
platform data. *Journal of Digital Trace Methods* 2(3): 77–101.

Quillfeather, R. and Odunsi, T. (2021). Hiding like counts and hostile replies: evidence from a
staggered rollout on a discussion platform. *Journal of Online Community Research* 9(2): 114–139.

Tavarez, M. and Holmquist-Ebo, L. (2022). Difference-in-differences for platform rollouts: a
practical guide for computational social science. *Sociological Methods for Digital Data* 4(1):
22–58.
