---
name: idea-evaluator
description: >-
  Judges a research idea before a draft exists: who cares about the answer, fatal flaws, scores on a ruler that fits its method, capacity against the time window, ambition, and a verdict with reasons. With web access it also finds the closest prior work and grades venue fit. Turns a raw idea or a project into a paper topic and its contributions; takes benchmark and dataset ideas; grill mode is a one-question-at-a-time dialogue that finds a paper's angle; the novelty check runs the shared novelty audit. Triggers: "evaluate this idea", "score this idea", "novelty check", "is this novel", "does this fit venue X", "which venue should this go to", "distill a topic", "what could this paper contribute", "grill me", "brainstorm this with me", "help me find the angle", 值得做吗, 这个方向行不行, 投哪里, 从idea提炼题目, 选题, 帮我想角度, 拷问我这个idea, 跟我讨论这个想法, 头脑风暴, 创新性够不够, 新颖性. Not for an existing draft: its novelty and compliance are is-academic-writer's, its venue fit or desk check is venue-review desk mode.
---

**Paths.** `<plugin>` is this plugin's root, `${CLAUDE_PLUGIN_ROOT}`; `<home>` is the researcher's data folder. Take both from one call, `python "${CLAUDE_PLUGIN_ROOT}/scripts/check_install.py"`, whose `plugin:` and `home:` lines print them (exit 1: the kit is not installed, `<plugin>/rules/decision-rights.md` §5); read no pointer file. `units/`, `templates/` and `workflows/` are this skill's own folders, under `${CLAUDE_SKILL_DIR}`; every script is `<plugin>/scripts/<name>.py`.

<!-- release:begin -->
**Release 0.17.1.** If the research kit block of the user CLAUDE.md names another release, tell the researcher once to restart Claude Code, then go on with the files on disk.
<!-- release:end -->

# Idea Evaluator

## Overview

This skill judges an early research idea as a demanding reviewer and a mentor would. It begins with the stake: who cares about the answer, what they would do differently if they had it, and which social question it serves. Then it looks for flaws, scores the idea, checks capacity and probes ambition. The verdict is Strong Accept, Accept with Revisions or Reject and Pivot, or a Hold while the stake is open. The aim is to stop weak ideas early and strengthen good ones that are unfinished.

This file is the only router. Its route table names the units to read whole, in the order given. Units live in `units/`, one job per file.

## Not this skill

- Work already done and being written up goes to `is-academic-writer`. Whether an existing draft fits a venue or passes its desk goes to `venue-review` desk mode.
- Thinking an idea through rather than judging it ("grill me", "brainstorm", 帮我想角度) goes to the Grill row. An existing manuscript goes to `venue-review` for a simulated review, or to `is-academic-writer` for an audit before submission.

## Context sources

- Researcher facts (spine, methodological commitments, priority ladder
  and execution windows, own papers, idea log):
  `<home>/researcher.md`, cited as researcher profile
  §<Section> and read by section (`<plugin>/rules/data-homes.md`, "Reading one section");
  one idea-log entry is read by its date the same way.
- Project facts (paradigm, venue chain, weekly hours, access tier):
  `./RESEARCH_STATUS.md`, "Project profile" block, cited as project
  profile §<field>.
- Venue facts: `<home>/venues/<venue>.md`,
  cited as venue profile §param <key>.
- Shared research-SOP modules: `<plugin>/rules/<file>`.

A fact no file holds follows `<plugin>/rules/decision-rights.md` §3,
with the default the step names (D-LADDER, D-LOGGEDPATH, D-SPINE,
D-COMMITMENTS, D-OWNPAPERS, D-HOURS, D-SEENDATA, D-PROFILEFIELD).
Never guess it, and never read another project's memory.

## Hard rules (every route)

0. **Who cares comes first.** The stake test opens every evaluation, every distillation
   card and every grill, before the venue fit, the design or any score; its lines, and the
   Hold an open stake gives, are `<plugin>/rules/idea-audit.md` §0 and §3. The engineering
   questions (can it be built, how clean is the contrast) are asked of an idea that has
   passed it, never in its place.
1. **The venue fit is mandatory, not optional, and runs before the fatal-flaws audit** so
   that F1 and F2 rest on retrieval rather than on impression; what it fetches, and how a
   missing web is labelled, is `<plugin>/shared/retrieval-tools.md`.
2. **Stop at a CRITICAL flaw.** If any flaw is CRITICAL under
   `<plugin>/rules/idea-audit.md` §3, the verdict is Reject and Pivot at once. Output only
   these sections: 0 (Distillation, when it ran; its losing candidates are options for the
   pivot), 1, 2 (with that flaw), 2b if the venue fit ran, and 7. Give no scores, ambition
   probe, feasibility or final check. Do not soften the verdict because other parts of the
   idea look good.
3. **One catalogue of fatal flaws.** The flaws, their severity, the substantiveness test and
   the substitute dimensions are `<plugin>/rules/idea-audit.md`; the paradigm sets how F3
   reads (its §1), never which list is used.

## Routes

Read the units of the matching row whole, in the order given, skipping any already in
context; each is a file under `units/`. Scripts are run as
`python "<plugin>/scripts/<name>.py"`.

| Task | The user says | Units, in order | Scripts |
|---|---|---|---|
| Grill an idea | "grill me", "brainstorm this with me", "help me find the angle", 帮我想角度, 拷问我这个idea, 跟我讨论这个想法, 头脑风暴; a raw idea, an observation or a topic area to think through, not to judge | `grill.md`, `distill-path.md`, `distill-seed-and-cuts.md` (the card format); after the close, the full path continues with the Distill row from `worth-doing-filters.md` on, and the logged path writes the idea-log entry | `isolated_run.py` (node 5's blind filing) |
| Distill a topic | "distill a topic", "what could this paper contribute", "propose contributions", 从idea提炼题目, 选题; a project brief whose contributions are to be proposed; any new idea before a brief is frozen (SOP Phase 0, "Distill before freezing"; kickoff runs it) | `distill-path.md`; the logged path stops after its entry; the full path reads `distill-seed-and-cuts.md`, `<plugin>/shared/retrieval-tools.md` (W3's evidence level and no-retrieval label), `worth-doing-filters.md`, `doable-filters.md`, `kill-tests.md` (on the one or two survivors of the filters), `choose-and-freeze.md`, then the Evaluate row on the chosen topic | |
| Evaluate an idea | "evaluate this idea", "score this idea", 值得做吗, 这个方向行不行; before committing to a paper scope or starting implementation; two or three candidate ideas to trade off; a suspected scope creep | a raw idea runs the Distill row first; then `<plugin>/rules/idea-audit.md` (its §0, the stake test, and §3, the stake cap), `first-impression.md` (hard rule 0 stops here on an open stake), `framework-choice.md` (an idea outside machine learning is scored on the dimensions of `<plugin>/rules/idea-audit.md` §5, which replace `ml-ruler.md`), `<plugin>/shared/retrieval-tools.md`, `<plugin>/shared/venue-reconnaissance.md`, `<plugin>/shared/closest-work.md`, `fit-analysis.md`, `flaw-audit.md` (its catalogue of fatal flaws is the rules file read first; hard rule 2 stops here on a CRITICAL flaw), `capacity.md`, `ml-ruler.md` (model, algorithm or benchmark ideas only), `scoring-rubric.md`, `ambition-probe.md`, `verdict.md` (its §0 is the feasibility check), `evaluation-output.md`; optionally `worked-examples.md` to calibrate the scores | `isolated_run.py` (F1's blind filing) |
| Venue fit before a draft | "does this fit venue X", "which venue should this go to", 投哪里 | `<plugin>/shared/retrieval-tools.md`, `<plugin>/shared/venue-reconnaissance.md`, `<plugin>/shared/closest-work.md`, `fit-analysis.md`, `evaluation-output.md` (its section 2b alone, as a standalone report) | |
| Novelty check of an idea | "novelty check", "is this novel", 创新性够不够, 新颖性 | `<plugin>/shared/retrieval-tools.md`, `<plugin>/shared/closest-work.md`, then `<plugin>/rules/novelty-audit.md` in idea mode | `isolated_run.py` |
| Benchmark or dataset idea | a benchmark or dataset contribution | the Evaluate row, with `<plugin>/rules/idea-audit.md` (IS fatal flaws F1-F10, the substantiveness test and its Data contribution dimension) as the ruler for the data role | |

## The report

<!-- report:begin -->
```
Outcome: what is now true, in one to three sentences; what was not done or not verified.
Needs you: 1. <decision or act only the researcher can take>, default: <what happens if you say nothing>
Decided without you: each default applied, each decision a reader would expect to be asked.
Record: the record's path, or the files changed.
```

At most five lines under "Needs you", most blocking first, numbered 1 to 5 and labelled nothing else. An empty section reads "none". Before asking anything, read the open questions on file: `python "<plugin>/scripts/check_status.py" --questions --project .`.

The rules behind the shape, and where open questions live: `<plugin>/rules/report.md`.
<!-- report:end -->
