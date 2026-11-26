# Codebook v3: support types and support intensity in Lanternfield replies

Version 3, frozen 2023-02-24. Used for the model annotation (prompt `codebook_v3`), the gold set
and the adjudication. Versions 1 and 2 were piloted on 120 replies from a test export taken in 2018,
before the platform migration, which is not part of the analysis corpus.

## Unit

One reply in a thread. The opening post is shown to the annotator as context but is not coded.
Replies written by the thread's own opening author are coded but are not counted as "first
replies" in the analysis.

## Part A: support types (multi-label, with one primary type)

A reply may carry several support types. The annotator marks every type present and then names
the one type that takes up most of the reply as the primary type. Prevalence figures count a type
as present whenever it is marked, so the shares of the five types can sum to more than 100%.
Agreement statistics are computed on the primary type.

| Code | Type | Present when the reply... |
|---|---|---|
| INF | Informational | gives facts, explanations, practical advice, or points to a resource (a leaflet, a helpline, a clinic) |
| EMO | Emotional | expresses sympathy, care, understanding or reassurance about the person's feelings |
| EST | Esteem | affirms the person's abilities, choices or worth ("you are doing the right thing") |
| NET | Network | offers belonging or company: invites the person into the group, says others share the experience, suggests meeting other members |
| TAN | Tangible | offers to do something concrete: share an item, accompany, make a call, follow up off the forum |
| NONE | No support | none of the above (thanks, off-topic remarks, moderation notes) |

NONE cannot be combined with another code.

Decision rules:

1. Sharing one's own experience counts as NET only when it is offered as company ("you are not
   the only one"); when it is offered as a way to solve the problem, code INF.
2. A pointer to a professional ("ask your renal nurse") is INF, not TAN.
3. "Hugs" or an emoji alone is EMO.

## Part B: support-intensity items (three ordinal items, coded on every reply that is not NONE)

Each item has four ordered categories. The anchors describe kinds of reply; they are not equally
spaced quantities.

**B1 Warmth**
- 0 none: no emotional tone towards the person
- 1 polite: courteous, formulaic ("sorry to hear that")
- 2 warm: personal, names the person's situation or feeling
- 3 deeply empathic: stays with the feeling at length, reflects it back, shows it was understood

**B2 Specificity**
- 0 none: nothing tailored to the person's post
- 1 generic: advice or comfort that would fit any post
- 2 tailored: refers to details the person gave
- 3 detailed: several concrete, tailored points or steps

**B3 Follow-through**
- 0 none: no sign of continued involvement
- 1 open door: "let us know how it goes"
- 2 check-in: says the writer will come back to the thread, or asks a follow-up question
- 3 commitment: offers continued contact or a concrete next step taken together

Support-intensity index (as fixed in the preregistration): the mean of B1, B2 and B3 for each reply;
a thread's score is the mean over its coded replies; subforum and group scores are means over
threads. Replies coded NONE do not enter the index.

## Prompt (summary of `codebook_v3`)

System message: the codebook above, verbatim, followed by four worked examples (one per code
except NONE, from the 2018 pilot export). User message: the opening post, then the reply to be
coded. The model returns JSON with fields `types` (list), `primary`, `b1`, `b2`, `b3`. Temperature
0; malformed output is retried up to three times.

## Gold set

**Sample.** 240 replies drawn at random from the analysis corpus (48 per subforum), after the
model annotation was complete.

**Coders.** Two coders with experience of peer-support research, trained on the pilot export
until their agreement on a 40-reply practice set was at least 0.80 (Cohen's kappa).

**Procedure.** To keep coding time manageable, the gold set was coded in the annotation tool's
review mode: for each reply the coder saw the opening post, the reply, and the model's proposed
primary type, and either confirmed the proposed type or replaced it with another code. Coders
worked separately and did not see each other's labels.

**Adjudication.** Where the two coders differed, the first author chose one of the two labels
after discussion with both coders. The adjudicated label is the reference for model agreement.

**Class-prior baseline.** As a reference point for agreement, each gold-set reply was also given a
label drawn at random from the class proportions of the 120-reply pilot (INF 36%, EMO 29%, EST
10%, NET 8%, TAN 6%, NONE 11%).

Intensity items B1 to B3 were not double-coded in the gold set.
