# Idea audit: fatal flaws, substantiveness, dimensions, capacity

Run at kickoff (Phase 0) and as a retrospective sanity check for projects that start
mid-pipeline. The stake test (§0) runs first. The fatal-flaws pass follows and can
short-circuit everything after it: an idea
with a CRITICAL flaw is not scored, it is pivoted. The bar for "fatal" is deliberately high;
writing an idea off stops a researcher from pursuing it, so a flaw is fatal only if it is
observable now, cannot be fixed by better writing or one more robustness check, and a
first-round reviewer would flag it.

## Table of contents

0. Who cares: the stake test, run first
1. Ten fatal flaws, for every paradigm
2. Detection questions and defenses
3. Severity, the verdict ladder, the stake cap and the short-circuit
4. Substantiveness test and gap statement
5. Substitute five dimensions with scoring discipline
6. Capacity and lifecycle match

---

## 0. Who cares: the stake test, run first

Registry R-STAKE. An idea is evaluated from its stake, not from its design. The scores and the
feasibility table say whether an idea can be built and how far it moves a result; neither
says why anyone should want it. So before the paper type, the flaws or any score, write four
lines. Use the researcher's own words where a file holds them (the grill record, the idea log,
the brief).

1. **Who.** A concrete type of person outside the sub-field who is affected, and the actor
   who can act on an answer (spine field 8, `spine-and-logic-chain.md` §0). "Researchers of
   X", "practitioners", "users" and "society" name no one.
2. **Today.** What that person or actor does, decides or believes now, and where this is
   stated or can be seen.
3. **What changes.** What they would do differently if the headline came out one way, and
   what if it came out the other. If neither direction changes anything for them, there is
   no stake.
4. **The social question.** The social process the finding is about, and the public-scale
   question it bears on (§4, Consequential). The reach is spine field 11: another model,
   platform, dataset or category is a second site, never a reach.

Then one check: **can the design move line 3?** It can when the design is able to produce the
observation that would change the main decision in line 3: whether the person or actor does
something different at all. A stake that only a sentence carries does not pass. The check
asks no more than that. Where line 3 also promises a finer choice (which of several remedies,
for whom, by how much) that the design cannot settle, the check still passes: the part the
design cannot reach is entered in the flaw table as F6 at MAJOR, with the change that would
reach it or the narrower line 3 that drops it, and the evaluation goes on. A Hold is kept
for an idea whose main decision the design cannot move.

**Shown every time.** Whoever runs the test shows the researcher all four lines and the
check as five numbered rows, in this order, a failing test included; reporting only the
line that failed is not running the test.

The test fails in one of two ways, and they are different flaws, graded on the spot and not
left for a later step.

- **The stake is not known: F4.** A line cannot be written or is left out, or line 1 names
  only the sub-field. A line that cannot be written reads MISSING with what would fill it (a
  reading, a talk with the affected person, a recut from the consequence); it is never
  invented to pass. A stake the researcher has questioned on file and not accepted is open
  however well the assistant argues it: closing it is the researcher's. The assistant never
  grades this CRITICAL: that it could not name who cares does not show that nobody does
  (red line 8), so the outcome is the Hold of §3. Only the researcher's own ruling that
  nobody outside the sub-field is affected ends the idea on F4.
- **The stake is known and the design cannot reach it: F6** (F3 when the fault is the
  comparison). The four lines are written and the check fails on the main decision. This is a flaw of the
  design, not of the motivation, and it takes the bands of §3: CRITICAL when no design
  within the lifecycle and the access held can produce the observation, which is Reject
  and Pivot with the written stake carried to the pivot as its seed; MAJOR when a named
  change to the design would produce it, which is the Hold of §3 until that change is in
  the design.

When both happen, each is graded, and the ladder of §3 reads them as it reads any flaws: a
CRITICAL decides.

The same order holds when topics are generated and whenever the assistant proposes a
contribution, an angle or a next study: start from who is affected and what they face, then
ask which data and design could answer it. A proposal that starts from the data in hand, a
contrast the data allow or a technique, and adds the stake afterwards, is F9.

## 1. Ten fatal flaws, for every paradigm

This is the one catalogue of fatal flaws. A paradigm changes how a flaw reads, never which
list is used: F3 reads as the counterfactual for an empirical design, as the baseline for a
method, model or benchmark idea (experimental ML-NLP), and as the evaluation for a design or
artifact; another ruler substitutes the readings it names.

The definition is conservative, because calling an idea fatally flawed stops the work on it.
A flaw is fatal only when all three hold: it can be seen in the idea as described, not only
after experiments; stronger baselines or better writing alone cannot fix it; and reviewers
would raise it in the first round.

| # | Flaw | What it looks like here |
|---|---|---|
| F1 | No novelty against the closest work | the nearest paper (often in the target venue, or in the same research group) already answers the RQ on comparable data; "we use a bigger corpus" is not an axis |
| F2 | Wrong venue fit | the contribution type is excluded by the venue's scope or desk-reject policy (read at framing time) |
| F3 | The comparison is not the real comparison | no counterfactual, no control set built by the same process, no null model; a trend that is cohort mechanics; or, in a "not X but Y" paper, a rival X tested on a stand-in instead of its real instance, so the design could not have let X win. For a design or artifact contribution, the comparison is the artifact's evaluation against the status quo or an alternative, sized to the claim; a formative or exploratory study that claims no effect needs no counterfactual, only a design rationale grounded in what it studied. For a method, model or benchmark idea: the baseline is weak or outdated, and beating a baseline three years old convinces no one |
| F4 | No compelling motivation | nobody outside the sub-field changes anything if the RQ is answered: the stake test (§0) fails |
| F5 | Capacity mismatch | the design needs more hours, data access, or skills than the timeline allows (§6) |
| F6 | Unverifiable claim | the central claim needs a construct with no data path, or an observation the design cannot produce (RQ–data closure audit fails) |
| F7 | Data-access, license, or ethics blocker | the key data are ToS-bound, proprietary, IRB-dependent, or served by an API that may die; identifiers cannot be published |
| F7b | Identification borrowed from access we do not have | the design that makes the anchor paper persuasive runs on licensed, platform-internal or experimental data, and our version of it on public data cannot reach the same estimand. Not fatal by itself: fatal only when the claim is not lowered to what our access earns, or when no rung of the substitution ladder supports a worthwhile question (`identification-and-access.md`) |
| F8 | Over-scoped | more than four contributions, or contributions of different paper types (dataset + causal finding + theory + tool; benchmark + method + theory + system) |
| F9 | Method looking for a question | the project started from a technique (an LLM labeler, a matching pipeline) and is searching for a phenomenon |
| F10 | No failure case considered | the researcher cannot name two conditions under which the finding would not hold, or the boring explanation that would produce it |

## 2. Detection questions and defenses

| # | Ask | Red flag | Defense (must be executable within the timeline, else the flaw stays fatal) |
|---|---|---|---|
| F1 | What does this add over the single closest work, in one sentence? | cannot name the axis; the closest work is unread (abstract only); the brief or draft says the known mechanism "predicts" or "explains" the headline | run `novelty-audit.md` (the full procedure: claim inventory, blind adjacent-field filing, closest-results table, per-claim tests, headline alignment); in brief: find the closest work (when `~/.claude/library-root` names a library, start from the library, read in the order `reference-library.md` §6d gives, and search beyond it); close-read the PDF; name the axis (setting, estimand, data, mechanism); then the **predictability test**: given the closest work's result, would a reader of that field predict this idea's headline? If yes, a new setting, data or category is not enough: add a condition where the known result predicts one outcome and the idea predicts another, or restate the contribution as a dataset or measurement and meet that bar: it shows what existing data or instruments could not reveal and names the question it opens, and execution quality alone (validated, versioned, released) does not meet it (a method or reproduction restatement takes its own bar: `novelty-audit.md` T7). A new frame or name for a known phenomenon counts only when it makes such a prediction and the design tests it. A failed test is graded by §3 below: CRITICAL when the distinguishing condition cannot be designed, run and written before the deadline (a frozen design, a late gate), else MAJOR; never MINOR when the predicted headline is the paper's contribution. The test reads the closest work's opened text; judged from memory or a snippet, the result is marked unverified and is not counted on the verdict ladder until retrieval confirms it. |
| F2 | What are the last three papers at this venue with this contribution type? (web-grounded: invoke `idea-evaluator` for its venue fit, which fetches the CFP, exclusions, timeline, and 5–10 recent papers per venue and grades fit Green / Yellow / Red) | none, or a Red on contribution type or exclusions; a Red data-role grade for the idea's data in the venue profile (§param data_role_grades; without a profile the grade reads "unverified" and no other venue's grades stand in). A roster that departs from a roster norm the profile records for LLM audits is an F2 red flag, not a fatal flaw: MAJOR while the roster has neither the norm's model nor a stated rationale and a named limitation, MINOR once both are written, and the norm's model is never prescribed against a reproducibility commitment in researcher profile §Methodological commitments | switch venue or reshape the contribution; name the fallback chain from the similar-venues table |
| F3 | What is the counterfactual, and were both sets built by the same process? If the account you argue against were true, could this design show it? For a design or artifact idea: does the evaluation answer the artifact's claim (a formative study claims no effect and needs no counterfactual)? For an audit that scores outputs against a reference distribution: is the reference what a correct answer to the request looks like? For a benchmark or model idea, name the best published result on that task now, and treat any comparison older than about a year as out of date. | "compared to everything else"; snapshot vs flow; outcome is part of selection; the request names the attribute the audit measures (popular, recent, acclaimed) and no condition omits that word, so the concentration may be the correct answer; a model idea compared with an out-of-date result | write the three-line design (sets / selection / counterfactual) and the boring explanation; test it first. For the named attribute: add a condition whose request omits it; a condition that names the opposite is a second condition, not a substitute, because it moves two things (SOP Phase 2, "A contrast that moves two things"). For a method idea: add the latest state of the art as the primary baseline, or document the recency cutoff and justify it |
| F4 | If this were answered tomorrow, who changes what? (lines 1 to 4 of §0) | "other researchers of this narrow question"; a stake that only a sentence carries; a reach that is a second site; the researcher's own "who cares" on file, unanswered | name the reader outside the sub-field (a practice, a policy, a theory that predicts otherwise) whose decision the finding's direction would change; or recut the topic from the consequence. A stake sentence is not a defence. F4 is never MINOR and never the assistant's CRITICAL: it is a Hold (§0, and §3 below). Whether the design can move that decision is F6 |
| F5 | Hours per week, data in hand, skills on the five axes? | two or more mismatch flags (§6) | narrow, partner, later cycle, or pivot |
| F6 | What observation, if produced, would establish the claim, and can the design produce it? | cannot design it, or it is out of scope; the stake test's check fails (§0) | rewrite the RQ to what the data can close; drop the construct that survives only by redefinition |
| F7 | Is every required source accessible, licensed for what we will publish, and archived? | any missing, or single point of failure; for a dataset contribution, the source's terms forbid redistributing its records under the licence the venue requires (CRITICAL while no route closes within the lifecycle: written permission, a re-sourced build, or a bring-your-own-key design the editors accepted; published datasets whose essays are silent on their sources' terms are no precedent either way, never clearance) | secure access first; classify fields by license; archive raw responses; bulk dumps over APIs |
| F7b | What access made the anchor paper's identification work, and do we have it? | the answer is "we would do the same thing on our data" without naming the difference | run the access audit; work the substitution ladder; write the claim ceiling into the pre-registration; state our setting's own affordance as identification rather than as a shortfall |
| F8 | Count the contribution bullets and their types | more than four, or mixed types | cut to two or three; the rest becomes the next paper with its design preserved |
| F9 | Did the question come from a phenomenon or from a tool? | cannot name the concrete case that motivated it | restart from the phenomenon; one running case that the tool then serves |
| F10 | Under what conditions does the finding fail, and what boring story produces it? | cannot name two | pre-register two failure modes and survival rules before computing |

## 3. Severity, the verdict ladder, the stake cap and the short-circuit

Registry R-VERDICT: this section is the one home of the fatal-flaw bands and the verdict ladder.
Severity words mean what `<plugin>/rules/severity-tags.md` says. The idea audit runs on a longer
clock, so its effort bands are the ones below.

- **CRITICAL**: the flaw cannot be answered with the time and means at hand before the window closes.
  So is a core mechanism the data already refute under the test below. A count of MAJOR flaws never makes a CRITICAL.
- **MAJOR**: answering the flaw takes some weeks of separate work.
- **MINOR**: a few days of writing or a small analysis answers the flaw.
  F1 (novelty) and F4 (motivation), and their substitutes
  in the domain frameworks `idea-evaluator` applies, are never MINOR: writing does not
  defend a contribution the design does not make.

Verdict ladder:

- Any CRITICAL → Reject and Pivot. This version stops.
- Two MAJOR → Accept with Revisions. All of them are answered before data work starts.
- No CRITICAL and at most one MAJOR, with any number of MINOR → Strong Accept is possible if the other steps agree
  (two or more dimensions at 8+, capacity Green).
- **More than two MAJOR flaws**: the direction is wrong, not the
  details; Reject and Pivot. MINOR flaws never count toward this rung.

**The stake cap.** While the stake test fails (§0), no verdict of the Accept family is issued,
whatever the other flaws and scores say. Which verdict it gives is fixed by how it fails
(§0): a check that fails at CRITICAL is Reject and Pivot, as any CRITICAL flaw; an unknown
stake (F4), or a check that fails at MAJOR, is **Hold: stake open**, with the failing row
named. In a Hold the evaluation stops after the stake test and
is not scored, unless the researcher asks for the rest. The rest is then run on a stated
basis: the named change to the design when the check failed, or the assumed stake when a
line was MISSING. The verdict stays Hold and is written first. Under it goes one
conditional line, "If <the basis> is adopted: <the verdict the ladder gives on it>", and
every section run on the basis carries its name. The conditional line lifts nothing: it
becomes the verdict only when the researcher adopts the change or confirms the stake, and
until then no brief is frozen and nothing is run on it. The first of the top three actions is the one that would make
the test pass, and the failing row is listed for the researcher as an open question. A Hold is not a
rejection: the idea is kept, and it is evaluated in full once the test passes.

Verdict names map as: Reject and Pivot → Pivot (stop here; do not score); Hold: stake open →
Hold (no brief is frozen on it); Accept with Revisions → Proceed with revisions (defend all
before Phase 2 exits); Strong Accept → Proceed.

**The data-refuted mechanism.** Two cases, kept apart because red line 6 forbids writing "refuted"
for "no support found".

**Refuted.** The mechanism lost to a comparison fixed before the result was known: a planned baseline, a registered test or a held-out check. The design must have given it a fair chance to win. Synthetic example: a team registers that accuracy prompts cut sharing of false posts. With 6,000 users per arm and power of about 0.9 for a two-point drop, the prompted arm shares 14.1% and the control arm 11.3%; the 95% interval for the difference runs from 1.6 to 4.0 points, in the wrong direction. Grade the idea CRITICAL and give the verdict Reject and Pivot. Do not lead any section with the losing metric. Do not write an argument for the mechanism. Do not devise an easier success bar, such as a subgroup chosen afterwards. Do not report the idea as nearly working. The idea itself must change.

**No support found.** The mechanism is **matched** by the baseline, or is
beaten only in a comparison the design did not build (one contrast picked
from many slices searched), or on data that cannot separate the two. This
is not a refutation and is never written as one. It is a MAJOR flaw (F3 or
F6 by its shape): the idea proceeds only with a comparison the design builds
and that could let the mechanism lose, named in the top-three actions, and
the matched metric headlines nothing until it has run (a new insight card; the
evidence decides, not when the comparison was found: `<plugin>/rules/insight-card.md` rule 1). The same three bans apply: no defense written for the matched
result, no optimistic threshold, no "hours away".

Untested is neither refuted nor unsupported. When an untested idea has a sound mechanism, score it on that mechanism and name the experiment that would settle it, as the scoring reference sets out. Do not use this section to dismiss it. A planned annotation study with no labels yet has not failed.

## 4. Substantiveness test and gap statement

Exit test for Phase 0, all five required (the fifth when the target is a conference):

- [ ] **Consequential**: a named practice, policy, or theory changes if the RQ is answered,
  **and** the answer bears on a societal-scale question stated in one sentence (the
  paper's stake: e.g., a study of gig-platform scheduling lands on whether algorithmic
  management shifts risk onto workers; a study of health search results lands on whether
  people can tell reliable medical advice from marketing). The stake is the research
  motive and the conclusion's landing point; an idea whose stake cannot be named, or whose
  findings cannot reach it without overclaiming, fails this box (F4).
- [ ] **Measurable**: the gap can be stated with a construct that has a data path.
- [ ] **Non-trivial**: the nearest existing study cannot be re-run with one more variable to
  close it, **and the project has not already computed it**. Before a design is drafted,
  list the project's existing scripts and their outputs and read the audit records: a
  literature sweep can return an idea the project has already had and written down. The
  delta against what is on disk is the contribution, and it is usually smaller and sharper
  than the idea looked.
- [ ] **Actionable**: answering it opens a concrete next question.
- [ ] **Has a highlight, when the target is a conference**: the contribution can be
  restated in one sentence a reviewer would write in a meta-review, and a colleague would
  find that sentence worth hearing. A conference scores the peak and caps it at the worst
  design flaw, so an idea that is three medium things has no highlight and needs scoping
  before it needs work. A journal target relaxes this and demands instead that every step
  be argueable
  (`<plugin>/shared/venue-type.md`, the journal reading).

Novelty statement against prior work, filled in the researcher's words (specific,
surprising, consequential). It positions the idea; it is not the brief's `gap`, which is
the spine's field 4, a fact about the world (`spine-and-logic-chain.md` §0):

```
Prior work on [PHENOMENON] measures [WHAT IT MEASURES] under the assumption that
[IMPLICIT ASSUMPTION]. In [OUR SETTING], [WHY THE ASSUMPTION FAILS]. This leaves
[SPECIFIC CAPABILITY OR EFFECT] unmeasured, which means [CONSEQUENCE FOR THEORY OR
PRACTICE].
```

## 5. Substitute five dimensions with scoring discipline

A model, algorithm or benchmark idea is scored on the machine-learning ruler of `idea-evaluator`. For IS, DH, and
data-analysis work, score these instead, 1–10 each:

| Dimension | Question | 9–10 | 6–8 | 3–5 |
|---|---|---|---|---|
| Empirical discovery | Does it establish a pattern nobody has measured? | new pattern with a credible design and stated scope | a known pattern in a new setting, where the closest result would not have predicted it there, with a design that adds identification | replication without added identification; a known pattern in a setting where the closest result predicts it |
| Identification quality | How credible is the causal or comparative claim? | randomized or a natural experiment with pre-registered survival rules | matched or event-study design with a confound calendar and boring explanation tested | cross-sectional association |
| Data contribution | Does the dataset or linkage outlive the paper? | linked, validated, versioned, licensed, deposited, and it opens a question existing data could not answer | reusable with documentation; or 9–10's execution with no question it opens | single-use |
| Methodological contribution | Does the measurement or pipeline transfer? | calibrated instrument with released prompts, gold, precision/recall, which reveals what existing instruments miss | a documented pipeline others can adapt; or a calibrated instrument that measures what existing ones already do | ad hoc |
| Theoretical and practical significance | What changes in a theory, a practice, or a policy? | a standing prediction confirmed or overturned with stakes named | a mechanism proposed and partly tested | "implications for stakeholders" |

A reproduction, negative-result or benchmark-audit idea is scored, before any data, on
what its design can settle about a published claim, whichever way the result comes out.
Empirical discovery reads 9–10 when the target is a widely used result, the setup is
faithful to the original, and the criterion under which the result would be judged not
to hold is stated in advance, so either outcome changes what the field can rely on; 6–8
when the target is less central or the setup only partly faithful; 3–5 when no outcome
would change how the result is used. Methodological contribution counts the released
reproduction package. The ML rubric of an idea evaluation points here, since such an
idea advances no axis. How the outcome is worded follows red line 6
(`<plugin>/rules/red-lines.md`).

Scoring discipline, the one statement for every paradigm (an idea evaluation's ML rubric applies it to its five dimensions): Begin every dimension at 5. Move it only for results the researcher reports, which you quote, or for a sound mechanism argument, which you label `mechanism-based, not yet confirmed by data`. Do not hold good untested ideas to a maximum of 7. Inventing numbers is the absolute red line. Cap a dimension when the gain may come from something incidental, and keep the cap until a controlled comparison isolates the mechanism. Social science: a moderation rule seems to reduce abuse, but a ban wave removed the worst accounts that week. ML: a new topic labeller wins after near-duplicate posts leaked into the test set.
Aggregation: top dimension at 8+ and a second at 6+ is the paper's thesis; three or more at 5 or below means the idea is thin; if no
dimension reaches 7, the idea is vague and the researcher names the single dominant axis before re-scoring.

## 6. Capacity and lifecycle match

Estimate execution as data acquisition and cleaning + measurement construction and
calibration + analysis and gauntlet + writing (default 3–6 weeks) + internal review and
revision (2–4 weeks). Compare with the venue's decision timeline from primary sources
(deadline, notification, R&R rounds) and with the weekly effective hours in project profile
§weekly_hours (a fact no file holds follows `<plugin>/rules/decision-rights.md` §3: an
empty field takes default D-HOURS):

| Hours per week | Realistic |
|---|---|
| under 10 | a short paper or a data paper; a full empirical paper at a top venue is unlikely in one cycle |
| 10–20 | one full paper per cycle if data are in hand |
| 20–35 | a full paper plus a companion data paper |
| over 35 | two parallel tracks with separate freeze dates |

Skill axes, 1–5 each: data engineering; statistics and identification; measurement and
instrument calibration (including LLM-as-instrument); domain literature; writing. Infra
flags: data access secured; archive of raw responses; compute or API budget approved.
Mismatch flag, graded MAJOR, when realistic execution exceeds roughly 1.3× the time
available or two skill axes sit at 1–2 with no partner. Recovery: narrow scope; partner; a later cycle in the
fallback chain; change the contribution type (e.g., data paper first); or pivot. Three or
more mismatch flags mean pivot.
