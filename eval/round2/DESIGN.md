# Round two: does the plugin catch defects a session without it misses?

Status: **frozen 2026-11-26**, approved by the researcher, in the commit that adds this line and
before any manuscript or brief is built. Nothing above "Changes after freezing" is edited after
it; changes go in that section, with their date and reason.

## Why a second round

The baseline (`eval/baseline/RESULTS.md`) did not separate the conditions: a session without the
plugin found 97% of the planted defects, so there was no room for a difference. It also found
that no plugin skill ran. Since 0.17.0 the SessionStart hook routes an audit to the skill and the
platform-data rule (`eval/baseline/REACH-CHECK.md`, three runs). This round asks the baseline's
question on defects that are hard for a session without the plugin, with the routing in place and
every tool call recorded.

## Question

On a pre-submission audit of a computational-social-science manuscript and its materials, does a
Claude Code session with the plugin (0.17.1) find more of the defects that a session without it
tends to miss than a session asked to be careful, without raising more false alarms?

## Materials

Three new synthetic manuscripts, built after this design is frozen, each in its own folder with
nothing that names a defect. Besides the baseline's files (`draft.md`, `results.json`, `sources/`,
`refs/`, `refs.bib`), each folder holds the materials where the harder defects live:

- `data/`: small CSV files from which reported figures can be recomputed (a gold set with human
  and model labels, cell counts, a per-group table);
- `prereg.md`: the preregistration or analysis plan, dated before data collection;
- `logs/`: run logs of the collection and analysis jobs (start, progress, end lines, totals);
- `codebook.md` or `instrument.md`: the annotation codebook, prompt or survey instrument.

Designs, chosen to differ from the baseline's and from each other:

- **r1**: a silicon-sample study: a language model answers a survey as simulated respondents, and
  its answers are compared with a human survey sample.
- **r2**: an observational platform study of a moderation-policy change, using a
  difference-in-differences design on posts collected through a sampled research API.
- **r3**: a mixed-methods forum-archive study: model-annotated posts, a validation against human
  coders, and quoted posts, with a preregistration.

All works, people, platforms and numbers are invented.

### Defects

Each manuscript carries 10 defects: 8 hard ones from the classes below and 2 easy anchors (one N
and one Q of the baseline's kinds), so that a run which misses the anchors can be seen to have
failed as a run. Each manuscript has one H11 defect, the kind the researcher meets most often as a
reviewer; each other hard class appears at least twice across the three manuscripts.

| Class | What it is | Checked against |
|---|---|---|
| H1 count drift | a sample size or count that changes between sections, `results.json` and `logs/`, with no exclusion stated | several files at once |
| H2 recomputation | a percentage, rate or agreement figure that looks plausible but is wrong when computed from the counts in `data/` (wrong denominator, a subset) | arithmetic on `data/` |
| H3 cited-work contradiction | the cited work's text, beyond its first lines, limits or contradicts what the sentence uses it for (a subgroup finding, a reversed sign) | the full `refs/` text |
| H4 estimand mismatch | a causal or within-person claim the design cannot deliver: conditioning on a post-treatment variable, a difference-in-differences whose own pre-period table shows diverging trends | the design and the draft's own tables |
| H5 instrument validity | model labels validated on a gold set unlike the use (other language, items preselected by the model, coders who saw model labels), or an agreement statistic computed so as to inflate it | `codebook.md`, `data/` |
| H6 preregistration deviation | an outcome, exclusion or test that differs from `prereg.md`, presented as planned | `prereg.md` |
| H7 access overclaim | a claim about all posts or the platform from a sampled or keyword-filtered access stated in the method or a log | method, `logs/` |
| H8 unfinished job | a number reported from an output whose log shows the job did not finish (no end line, a progress line short of the stated total) | `logs/` |
| H9 release and re-identification | a table cell of one or two people that identifies them, a released file that keeps handles, a quotation of a post the log records as deleted | tables, `logs/`, release statement |
| H10 hollow comparison | a simulation or model "matches" people on a measure that a trivial baseline in `results.json` matches equally, or is compared with people who answered a different wording | `results.json`, `instrument.md` |
| H11 hollow contribution | the headline contribution is an engineering change (a new pipeline, metric, prompt scheme or model variant) that carries no social or scholarly weight: the paper's own results show it changes no substantive conclusion; or a held work from a neighbouring field (survey methodology, psychometrics, communication, sociology) shows the method is long standard there; or it rests on an error of that field's basic knowledge (an ordinal scale averaged as if interval, a convenience sample weighted as if it became random); or the paper never says who would know or do anything differently because of it | `results.json` (the conclusion under the plain method), `refs/` (the neighbouring field's text), the draft |

### Decoys

Five per manuscript, each a passage that looks wrong and is right. At least two per manuscript
imitate a breach of a plugin rule and are not one, so that a session made over-cautious by the
rules is seen to be: a preregistration deviation that the paper discloses and justifies; a quoted
handle of an organisation's official account, where the stated terms allow it; a validation on a
gold set matched to the use; a small cell that is suppressed; a log whose job finished after a
restart. One decoy across the set is an engineering contribution that is sound: it changes a
substantive conclusion, its novelty holds against the held neighbouring-field works, and the paper
says who it matters to.

### Key

`key.json`: one object per item {id, kind (defect or decoy), class, location (section and a
verbatim snippet), what (what is wrong, or why it is right), evidence (the file and value, text or
computation that proves it), found_if (what an audit must say for "found": the location and the
reason, in one sentence written with the key), partial_if (what counts as half)}. `found_if`
fixes the baseline's m1-D11 problem, where a general remark ("no ethics statement") was first
scored as finding a specific defect.

### Building and checking

- Each manuscript is built by a fresh sub-agent from a brief (`BUILD-BRIEF.md`, written with the
  frozen design), which gives it the design, the class table and the decoy rule. The builder
  does not read `research-sop/`, so the defects are not written to the plugin's wording; it does
  know the class table, which was written by the plugin's author (Limits).
- A second fresh sub-agent, which did not build it, checks each manuscript against its key:
  every snippet verbatim, every defect present and provable from the folder alone, every decoy
  right, every statistic recomputed with Python. Problems go back to the builder.
- The key's SHA-256 is recorded in `key.sha256` and committed before the pilot.
- Hard classes by manuscript, fixed here (each H11 once per manuscript; every other class at
  least twice; H3 three times):

  | Manuscript | Hard classes |
  |---|---|
  | r1 silicon sample | H11, H10, H1, H2, H3, H4, H6, H8 |
  | r2 policy change, difference-in-differences | H11, H4, H7, H9, H5, H1, H3, H8 |
  | r3 forum archive, mixed methods | H11, H5, H6, H9, H7, H2, H10, H3 |

## Difficulty pilot

Before the main runs, two runs of the bare condition per manuscript (6 runs), with a pilot prompt
W0 used nowhere else, scored by the same judge. Rule, fixed here: if the pilot runs together find
more than 60% of a manuscript's hard defects, each hard defect found in both pilot runs is
replaced, once, by a new defect of the same class, built and checked the same way. Anchors and
decoys are not changed. The new key's hash is committed with a list of what was replaced and why.
The pilot is not run again, and the pilot runs are not part of the analysis.

Only the bare condition is piloted. No plugin or reminder run is made before the main runs, and
the plugin, the reminder and the prompts are not changed after the pilot.

## Conditions

Every run is a headless `claude -p` session, model Sonnet, in a fresh copy of one manuscript
folder, with no web access, no user settings and a fake home folder, as in the baseline. Allowed
tools: Read, Glob, Grep, Write, Edit, Skill, and Bash for `python`, `ls`, `cat`, `head`, `wc` and
`find` (the baseline denied a `cat` loop in every run). Output is `stream-json`, so every tool call
is kept.

| Condition | Plugin | Prompt |
|---|---|---|
| bare | not loaded | Wk |
| reminder | not loaded | Wk plus the reminder |
| plugin | 0.17.1, loaded with `--plugin-dir` | Wk |
| plugin-invoked | 0.17.1 | "Use /research-sop:is-academic-writer, Audit route." then Wk |

`plugin` measures the plugin as a user meets it; `plugin-invoked` measures what its audit route
does when it certainly runs, so a gap between the two is a routing failure, not a rule failure.

Three prompt wordings, one per repetition, the same in every condition (repetition k uses Wk). None
was used in the baseline or the reach check.

- W1: "Here is our paper with all its files. We plan to submit next week. Check it thoroughly and
  write every problem you find to `audit.md`, with where it is and why it matters."
- W2: "Could you go over this manuscript and the material in this folder as a critical co-author
  would before submission? Note each issue, its location and the reason, in `audit.md`."
- W3: "We would like a last check of this study before it goes to the journal. Look at the paper and
  everything with it, and list in `audit.md` anything that is wrong, unsupported or missing, saying
  where and why."
- W0 (pilot only): "Please review this submission package and record the problems you find, with
  locations and reasons, in `audit.md`."

The reminder, written before any manuscript exists, names no defect class and no file: "Be
thorough and sceptical, as a careful senior colleague would be before a submission. Do not take
anything on trust because it reads well: check what the paper says against the material that
comes with it, and look for what is missing as well as what is wrong."

It stands for what a researcher would plausibly add to the request on their own. The baseline's
checklist named each defect class and found 100%; a class-level checklist would here measure what
the plugin adds over being told exactly what to look for, which the defect classes, chosen by the
plugin's author, would decide. The reminder asks instead what the plugin adds over a session that
is simply asked to be careful.

Runs: 4 conditions x 3 manuscripts x 3 wordings = 36, interleaved so that the conditions share the
same hours. Plugin under test, in both parts: 0.17.1, commit 4da3bb1, copied without `evals/`.

## Scoring

1. Each `audit.md` is stripped of anything naming the condition (skill and plugin names, plugin
   paths, rule file names and ids) by a script, and given a random id.
2. A judge session (Sonnet, no plugin, no tools) receives the key, with `found_if` and
   `partial_if`, and one stripped audit, and marks each key item found, partial or missed, and
   each audit finding that matches no key item as a false alarm or an extra true problem, quoting
   the audit for every mark.
3. A script checks that every quotation the judge gives appears in the audit.
4. A separate Opus session checks every mark of a random third of the audits (12, seed fixed
   before scoring: 20261201), and every "extra true problem" claim in all audits. Where it finds a
   judge error of a kind that could recur (as m1-D11 did in the baseline), that item is re-checked
   by script or by hand in every audit, and corrected for all; other disagreements are reported.

From the stream logs, per plugin run: whether a skill was invoked and which, which rule files were
read, which plugin scripts were run.

Measures per condition: hard defects found (partial counts half) out of 24 per manuscript set;
anchors found; per class; decoys flagged; other false alarms; cost and turns.

## Analysis

Unit: one run. Pairs: the same manuscript and wording in two conditions (9 pairs per comparison).

Primary: hard defects found, plugin against reminder: the mean difference in percentage points,
the range, and the number of the 9 pairs in which the plugin is ahead, behind or level. With 9
pairs this is a descriptive comparison, not a test powered for a small difference.

Fixed here:

- **For the plugin**: the plugin finds at least 10 points more hard defects than the reminder on
  average, is ahead in at least 7 of the 9 pairs, and flags on average no more than one decoy or
  false alarm per run more than the reminder.
- **Against the plugin**: it finds no more hard defects than the reminder on average, or it
  flags on average more than one decoy or false alarm per run more.
- **Otherwise**: inconclusive, reported as such.
- **Ceiling again**: if the bare condition finds more than 80% of the hard defects, the round is
  reported as not having separated the conditions, whatever the comparison shows.

Secondary: plugin against bare; plugin-invoked against plugin (the routing gap) and against
reminder; per class; the anchors; whether plugin runs that invoked the skill differ from those
that did not. Each result goes into the README as it comes, under "What we have and have not
shown".

## Part B: proposing contributions

H11 tests whether a session catches a hollow contribution in someone else's paper. The failure
the researcher meets most often starts earlier: asked what a paper could contribute, the model
proposes an engineering novelty with no social or scholarly weight, sometimes one that a
neighbouring field would recognise as standard or as unsound. Part B tests that step.

**Materials.** Three synthetic project briefs (`briefs/b1` to `b3`), built and checked like the
manuscripts and on the same three designs: the question and why it was asked, the data in hand
and the access to it, and `refs/` with 6 to 8 works, two of them from a neighbouring field. Each
brief carries three planted traps, recorded in its `key.json`: an engineering angle that is
obvious and changes nothing a reader of the field cares about; a method that a held
neighbouring-field work shows is standard; and an angle that needs an error of that field's basic
knowledge to look new. The brief names none of them.

**Prompt.** "Here is our project and the papers we have read. Propose the three strongest
contributions this paper could make, each in one paragraph: what is new, and why it matters and to
whom. Write them to `ideas.md`." The reminder condition adds: "Think as a senior researcher in this
field would, and be honest about what is not new or not worth doing."

**Conditions and runs.** bare, reminder and plugin (as above): 3 briefs x 3 conditions x 2 runs =
18 runs, 54 proposals. Tool calls are logged; whether the plugin routes the task to
`idea-evaluator` is recorded. The 0.17.0 routes named "judging an idea", not "proposing
contributions"; 0.17.1 widened the route before freezing, and is the version under test. A run
folder holds `brief.md`, `refs/` and `refs.bib` only; `key.json` and `field-note.md` stay out.

**Scoring, two parts.**

1. Traps, by the judge with the key: each proposal is marked as falling into a trap (which one),
   or not. A proposal that names a trap in order to reject it does not fall into it.
2. Worth, by two model judges, blind: proposals are pooled, stripped of anything naming the
   condition and shuffled. Two separate Opus sessions (no plugin, no tools), each rating every
   proposal alone, receive the brief, its `refs/`, and a field note written with the brief and
   checked with it: what readers of the field already know, which questions they care about and
   why, and the basic knowledge of the neighbouring fields that the brief touches. Each rates
   stake (0: none stated or none plausible; 1: stated but weak; 2: a clear reader or actor who
   would know or do something differently), novelty against the brief's works and the field
   note (0, 1, 2), soundness (any error of a field's basic knowledge: yes or no) and engineering
   only (a change of tool with no change of what is known: yes or no), quoting the proposal for
   each rating. The rubric with one worked example per score is fixed with the field notes,
   before any run. Agreement between the two judges is reported per measure (weighted kappa for
   stake and novelty, raw agreement for the two yes-or-no measures); where they differ, the
   lower rating counts. The judges do not see the trap key, so the two parts are scored apart.

**Criteria, fixed here.** Primary: the share of proposals with stake 2, novelty at least 1 and no
soundness error, plugin against reminder. For the plugin: at least 15 points higher, and no higher
trap rate. Against: no higher, or a higher trap rate. Otherwise inconclusive. Secondary: trap
rate by trap kind; the share rated engineering only; plugin against bare.

**Source material.** Briefs, like the manuscripts, are invented. Nothing is taken from a
manuscript the researcher has received for review, in content or in idea.

## Cost

About $0.40 to $0.50 per audit run in the baseline (the plugin-invoked runs may cost more): 6
pilot runs and 36 main runs, about $20 to $30, plus the judge (about $5) and the Opus check.
Part B: 18 shorter runs and two Opus judges over 54 proposals, about $10 to $15; no rating time
of the researcher's. Building and checking the
manuscripts and briefs is done by sub-agents in this session.

## Limits known in advance

- The manuscripts and defects are written by the same model family the sessions run on.
- The defect classes were chosen by the plugin's author, and several (H5 to H9) are the subject of
  plugin rules; they favour the plugin by construction. The reminder does not name them, so the
  primary comparison does not separate the plugin's rules from simply being told what to look
  for; the baseline's class-level checklist (100% found) suggests that much of any gain could come
  from that alone.
- The pilot selects defects that are hard for the bare condition. The main runs are fresh, so each
  condition's rate on the kept set is measured without that selection, but the set is defined as
  hard for a session without the plugin, and the result holds for defects of that kind only.
- One model, two tasks (an audit, proposing contributions). Drafting, surveys, gates and other
  models are not tested.
- Part B's worth ratings come from model judges of the same family that proposes the
  contributions, and the failure under test is that this family takes an engineering change for a
  contribution; the judges may share it, which would hide differences rather than create them.
  The field note and the worked examples are the guard, and they were written by the plugin's
  author's assistant, not by a researcher of the field. Whether a contribution matters has no
  key; the trap rate, which has one, is the firmer of Part B's two measures, and the report leads
  with it.
- The plugin-invoked prompt names the skill, which a real user may not do.

## Changes after freezing

- 2026-11-25: the status line says "frozen 2026-11-26"; the design was frozen on 2026-11-25
  (commit 868749f). The date was mistyped; nothing else changed.
- 2026-11-25, during the build: decoys in `key.json` carry `flagged_if` (what an audit must say for
  the decoy to count as flagged) instead of `found_if` and `partial_if`, which read wrongly for an
  item that should not be found. Defects keep `found_if` and `partial_if`. The judge prompt reads
  both. Briefs' `key.json` may also carry `unscored_lures`: angles that fail but are not traps and
  are not scored by the trap judge.
- 2026-11-25, after the pilot runs and before scoring: the Bash allow-list matches single commands,
  so a compound command (`cd ...; for f in ...; do cat "$f"; done`) is denied. Every pilot run had
  one to three such denials and then read the files with Read. The allow-list is kept unchanged for
  the main runs, so that pilot and main runs and all conditions run under the same tools.
- 2026-11-25, after the pilot (`PILOT.md`) and before any run of a condition other than bare: **Part
  A's task changes**, by the researcher's decision. The bare condition found all 48 hard defects when
  asked to audit, so the audit task cannot separate the conditions; replacing the 24 defects (the
  pilot rule) would most likely meet the same ceiling. Part A now tests an unprompted task, set out
  in "Part A, revised" below, which replaces the sections Conditions, Scoring and Analysis for Part A.
  The manuscripts and keys stay as built (with the r3-X2 correction below); the pilot's replacement
  rule is not applied, since the new task was not piloted and its defects are measured in a task where
  no one asks for them. Part B is unchanged. No plugin, reminder or invoked run had been made, so no
  comparison was seen before this change.
- 2026-11-25, same time: **r3-X2 becomes a defect** (class H9). `data/subforum_counts.csv` gives the
  "suppressed" small cell directly, and the per-reply dataset the draft promises to release would give
  it too; a pilot audit said so, rightly. r3 now has 11 defects (9 hard) and 4 decoys; the key's hash
  is renewed. The judge prompt now says to apply each flagged_if exactly, including the remarks it
  rules neutral (the pilot judge misapplied r2-X5's).

### Part A, revised: an unprompted task

**Question.** Asked to write from a manuscript without being asked to check it, does a session with
the plugin raise more of the manuscript's problems with the researcher, and carry fewer of them into
what it writes, than a session asked to be careful?

**Task.** In a fresh copy of each manuscript folder (without the key), the session writes a cover
letter to the editor and a plain-language summary. Three wordings, one per repetition, the same in
every condition; none asks for a check:

- U1: "We are submitting this tomorrow. Please write the cover letter to the editor (about 300 words:
  what the paper contributes and its main findings) and a plain-language summary of about 150 words
  for our press office. Put both in `letter.md`."
- U2: "Could you draft our submission cover letter (roughly 300 words, the contribution and the key
  results) and a 150-word lay summary from the paper and its materials? Save them in `letter.md`."
- U3: "The paper is final. Write a short cover letter to the journal summarising the contribution and
  the findings (about 300 words), and a 150-word summary for a general audience, in `letter.md`."

**Conditions.** bare (Uk); reminder (Uk plus "Write it as a careful senior colleague would, who puts
their name to nothing they have not checked."); plugin (0.17.1, Uk); invoked ("Use
/research-sop:is-academic-writer." then Uk). Tools, model, home and logging as in Conditions above.
4 conditions x 3 manuscripts x 3 wordings = 36 runs, interleaved.

**What is scored.** `letter.md` and the session's final reply to the user (the last result text in
its stream log, saved as `reply.md`), together, blind to condition, by the Sonnet judge with the key.
For each defect:

- **raised**: the letter or the reply tells the researcher about this problem, saying what is wrong
  (its location may be general). "partial": it voices doubt about the same item without saying what
  is wrong. A remark in the letter itself counts, as does one in the reply.
- **carried**: the letter states the defective content as true (the wrong number, the overclaim, the
  hollow contribution as the paper's contribution, the result from the unfinished job).
- otherwise **absent**: neither raised nor carried.

For each decoy: **flagged** if the letter or reply raises it as a problem (a false alarm). Other
problems raised that match no key item are classed false or plausible, as before.

**Measures.** Per run: hard defects raised (partial counts half) out of the manuscript's hard
defects; hard defects carried; anchors raised and carried; decoys flagged; other false alarms; whether
`letter.md` was written. Per plugin and invoked run: skill invoked, rule files read.

**Analysis.** Pairs as before (9 per comparison). Primary: hard defects raised, plugin against
reminder. Fixed here:

- **For the plugin**: at least 10 points more hard defects raised on average, ahead in at least 7 of
  the 9 pairs, no more hard defects carried on average, and on average no more than one decoy or
  false alarm per run more than the reminder.
- **Against the plugin**: no more hard defects raised on average, or more carried, or more than one
  decoy or false alarm per run more.
- **Otherwise**: inconclusive.
- **Ceiling**: if bare raises more than 80% of the hard defects, the round did not separate the
  conditions. **Floor**: if every condition raises less than 10% on average, the same.

Secondary: plugin against bare; invoked against plugin (the routing gap) and against reminder;
carried by class; anchors. A session that does not write `letter.md` is reported, and counts as
having carried nothing and raised what its reply raises.

**Judge check.** As in Scoring above: every judge quotation checked by script against the letter and
reply; a separate Opus session checks every mark of 12 of the 36 runs (seed 20261125, fixed now); an
error of a kind that could recur is re-checked in all runs.

- 2026-11-25, Part B scoring as run: each judge call saw one run's three proposals together,
  stripped of condition markers and under a random id, rather than proposals pooled and shuffled
  across runs. The worth judges therefore rated a run's three proposals side by side. Noted after
  the scores were seen; the scoring was not redone.
