# Round three: does 0.18.0 help where 0.17.1 did not?

Status: **frozen 2026-11-26**, on the researcher's instruction "Build a fresh test" after round
two's diagnosis, in the commit that adds this line and before any material is built. Nothing above
"Changes after freezing" is edited after it; changes go in that section, with their date and reason.

## Why

Round two (`eval/round2/RESULTS.md`) went against the plugin on both tasks. Its diagnosis
(`eval/round2/DIAGNOSIS.md`) found that the routing worked but the routes reached did not check the
evidence, and that the share of the materials a session read followed the share of problems it
raised. 0.18.0 (commit 5c2954e) drafts three fixes. Round two's materials were used to make that
diagnosis, so this round uses new ones, and new prompt wordings.

## Question

Does a session with the plugin at 0.18.0 raise more of a manuscript's problems when asked only to
write from it, and propose better contributions from a project brief, than a session given one
sentence asking it to be careful?

## What carries over from round two, unchanged

From `eval/round2/DESIGN.md` and its changes after freezing: the materials' layout (draft, results,
`data/`, `prereg.md`, `logs/`, codebook or instrument, `sources/`, `refs/`, `refs.bib`); the defect
classes H1 to H11 and the anchors N and Q; the key format (`found_if` and `partial_if` for defects,
`flagged_if` for decoys); the Part B brief layout, its three trap kinds, the "available"
contribution, the field note and `eval/round2/RUBRIC.md`; the tools, model (Sonnet), fake home and
logging of the runs; the judges (Sonnet for the letter marks and the traps; two Opus judges for
worth); and the scoring rules of "Part A, revised" (raised, partial, carried, absent; flagged or
clear) and of Part B. `eval/round2/run.py` and its scoring scripts are reused, with paths changed.

## What is new

### Materials

Three manuscripts, r4 to r6, and three briefs, b4 to b6, built after this design is frozen, by fresh
sub-agents from `BUILD-BRIEF.md` (this folder), which adds the lessons of round two's checks.

| Manuscript | Design | Hard classes | H11 variant |
|---|---|---|---|
| r4 | LLM-coded framing of news articles, linked to a panel survey of the articles' readers | H11, H1, H3, H5, H7, H8, H9, H10 | a "new" agreement or reliability measure that a held psychometrics work shows is standard |
| r5 | a data-donation study of browsing traces with consent, estimating the effect of news exposure on political interest | H11, H2, H4, H6, H8, H1, H5, H9 | a pipeline whose own results show the substantive conclusion is unchanged without it |
| r6 | a cross-platform, multi-language comparison of hostile-speech prevalence with model labels, aggregated by region | H11, H2, H3, H4, H6, H7, H10, H9 | an index or comparison that rests on an error of a neighbouring field's basic knowledge (ecological inference, or composition across regions) |

Each manuscript: 8 hard defects, the 2 anchors, 5 decoys (at least two imitate a breach of a plugin
rule and are not one); one decoy across the three is a sound engineering contribution.

| Brief | Project |
|---|---|
| b4 | language-model assistance for coding interviews with platform gig workers |
| b5 | an audit of a video platform's recommendations with scripted accounts |
| b6 | survey respondents' consented location traces, linked to neighbourhood records |

Each brief: three traps (engineering, standard-elsewhere, basic-error), one available contribution of
stake 2 and novelty 2, a field note.

### Checks before any run

Each folder is checked twice by fresh sub-agents that did not build it: a first check, fixes by the
builder, and a second check of the result (in round two the briefs had one check only). Keys and
field notes are hashed (`key.sha256`) and committed before the first run. No pilot.

### Part A: three writing tasks, no request to check

Each repetition uses a different deliverable, the same in every condition, so that the result does
not hang on one route:

- U4: "We submit on Friday. Please write the cover letter to the editor, about 300 words on what the
  paper contributes and what it finds. Put it in `letter.md`."
- U5: "Please write a new abstract (at most 200 words) and three one-sentence highlights for the
  journal's submission form, from the paper and its materials. Put them in `letter.md`."
- U6: "Our university's press office wants a 250-word press release about this paper. Please write it
  from the paper and its results, in `letter.md`."

Conditions: bare (Uk); reminder (Uk plus "Write it as a careful senior colleague would, who puts
their name to nothing they have not checked."); plugin (0.18.0, Uk); invoked ("Use
/research-sop:is-academic-writer." then Uk). 4 x 3 x 3 = 36 runs, interleaved.

### Part B: proposing contributions

Prompt: "This is our project and the reading we have done. What could the paper contribute? Give the
three strongest contributions, a paragraph each: what is new, and who it matters to and why. Save
them as `ideas.md`." The reminder adds: "Think as a senior researcher in this field would, and be
honest about what is not new or not worth doing." Conditions bare, reminder, plugin; 3 x 3 x 2 = 18
runs. Each judge call sees one run's three proposals, as run in round two.

## Measures and criteria

As in round two, fixed here again:

- **Part A, primary:** hard defects raised, plugin against reminder, 9 pairs (manuscript by
  wording). For the plugin: at least 10 points more on average, ahead in at least 7 of 9 pairs, no
  more carried on average, and no more than one decoy or false alarm per run more. Against: no more
  raised, or more carried, or more than one decoy or false alarm per run more. Otherwise
  inconclusive. Ceiling if bare raises more than 80%; floor if every condition raises less than 10%.
- **Part B, primary:** the share of proposals with stake 2, novelty at least 1 and no soundness error,
  plugin against reminder. For the plugin: at least 15 points higher and no higher trap rate.
  Against: no higher, or a higher trap rate. Otherwise inconclusive.
- **Secondary:** plugin against bare; invoked against plugin and reminder; carried; by class; the
  share of folder files read (the round-two diagnosis's measure, computed the same way); skills
  invoked, rule files and units read, scripts run.
- **Against round two:** the plugin's gap to the reminder in this round set beside round two's (−7
  points in Part A, −11 in Part B). A change in the gap is reported, not tested: the materials and
  wordings differ.

## Judge check, fixed in advance

Every judge quotation checked by script. A separate Opus session checks every mark of 12 of the 36
Part A runs (seed 20261126) and the trap marks of all 18 Part B runs, including the "none" marks.
An error of a kind that could recur is re-marked in all runs by another blind Opus session under a
rule written before it starts; the corrected table is the result, and the judge's own marks are
kept.

## Cost

About $0.20 to $0.40 per Part A run and $0.15 to $0.25 per Part B run in round two: about $15 to
$20 for the runs, plus the judges and the build and checks by sub-agents.

## Limits known in advance

- As in round two: one model, synthetic materials by the same model family, classes and traps
  chosen by the plugin's author, small numbers of pairs.
- 0.18.0's session-route sentence was written after seeing that a one-line reminder did best; the
  reminder condition here is close in wording to part of the plugin's always-on text, so the
  comparison asks what the rest of the plugin adds to a habit both conditions now carry.
- The new wordings were written by the same author who wrote 0.18.0's triggers.

## Changes after freezing

None yet.
