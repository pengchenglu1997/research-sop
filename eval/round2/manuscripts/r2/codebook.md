# Hostility codebook and STRAND labelling procedure

Version 1.3, 2025-06-27. Used for coder training, the gold set and the description of STRAND in the paper.

## 1. Unit and label

The unit is one reply in a circle thread. Coders read the parent post and the reply, and may open
the two replies directly above it. Each reply receives one binary label.

**Hostile (1)**: the reply attacks, demeans or threatens a person or group taking part in the
thread, or wishes harm on them. This includes insults, name-calling, mockery of a person's
competence or worth, statements that someone deserves harm, and contempt expressed through the
thread itself (for example ridiculing a poster for how many people have disagreed with them).

**Not hostile (0)**: everything else, including strong disagreement about the topic, profanity
not aimed at a person, criticism of an idea or a piece of work stated without contempt for its
author, and replies that quote hostile language in order to object to it or report it.

## 2. Decision rules

1. Judge what the replier wrote. Text inside quotation marks or the platform's quote block is
   the quoted author's, not the replier's.
2. Sarcasm counts as hostile only if, read straight, it demeans a person in the thread.
3. Reclaimed in-group terms used among members who share the identity are not hostile unless
   the context shows them aimed at someone as an insult.
4. If the reply is hostile only toward a public figure not in the thread, label 0.
5. If unsure after reading the parent and the two replies above, label 0 and flag the item.

## 3. Coders and training

Two coders, both graduate students in communication, trained on 120 practice items over two
sessions (not part of the gold set). Disagreements in training were discussed and the decision
rules above were revised once (version 1.2 to 1.3). Coders did not see STRAND or CivilScan-3
labels or scores while coding.

## 4. Gold set

The gold set has 240 replies from the study circles, drawn from the pre-period and post-period
weeks of both groups. To keep coding effort on cases where a label can be assigned with
confidence, items were drawn from replies whose STRAND hostile probability was above 0.90 or
below 0.10; replies with probabilities between 0.10 and 0.90 were not eligible. Within those two
strata, items were drawn at random. Each item was coded independently by both coders;
disagreements (17 of 240) were resolved by discussion, and the resolved label is the human label
in `data/gold_set.csv`.

## 5. STRAND

STRAND (Sequential Thread-Relational Annotation for Negative Discourse) labels a reply in three
steps.

1. **Segment.** Quoted spans, marked by quotation marks or the platform's quote block, are
   separated from authored text.
2. **Encode in context.** A transformer encoder fine-tuned on 14,000 labelled replies from
   circles outside the study reads the parent post, the two preceding replies and the authored
   text of the target reply as separate segments.
3. **Score and threshold.** The model outputs a hostile probability; replies at or above 0.5
   are labelled hostile.

STRAND version 1.2 was frozen on 2025-05-16, before data collection, and was not changed after
the gold set was coded.

## 6. CivilScan-3

CivilScan-3 is a general-purpose toxicity classifier applied to the reply text alone. We use its
published default threshold of 0.5 on its toxicity score. It was applied to the same replies as
STRAND in the same job.

## 7. Moderator sanctions

Suspensions are taken from the circle moderation logs returned by the API: an account is counted
once per group if it was suspended from any study circle in that group for harassment during the
period (pre-period and post-period counted separately). Account age is measured at the date of suspension.
