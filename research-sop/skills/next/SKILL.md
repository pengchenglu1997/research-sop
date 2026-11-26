---
name: next
description: Guided next step for the current research project - reads RESEARCH_STATUS.md and the SOP, confirms the phase, reconciles the status file against what is actually on disk, routes to the right module through its route table, executes the next actions that need no decision of the researcher's and lists those that do, and writes a short brief for an advisor, a collaborator, or an editor. Use when the user asks "what's next", "where are we", "brief", 下一步, 现在到哪了, 到哪一步了, 写个brief, wants a status check, resumes work after a break, asks which skill to use now, asks for a Phase 1–4 module (literature intake, filing papers into Reference/; a preregistration, 帮我写预注册; calibrating a labeler or instrument, 校准标注器; an exhibit gauntlet), or needs a one-page brief for an advisor, collaborator, or editor. Informal reconciliation only; to formally pass a phase or stage use research-sop:gate.
---

**Paths.** `<plugin>` is this plugin's root, `${CLAUDE_PLUGIN_ROOT}`; `<home>` is the researcher's data folder. Take both from one call, `python "${CLAUDE_PLUGIN_ROOT}/scripts/check_install.py"`, whose `plugin:` and `home:` lines print them (exit 1: the kit is not installed, `<plugin>/rules/decision-rights.md` §5); read no pointer file. `units/`, `templates/` and `workflows/` are this skill's own folders, under `${CLAUDE_SKILL_DIR}`; every script is `<plugin>/scripts/<name>.py`.

<!-- release:begin -->
**Release 0.17.1.** If the research kit block of the user CLAUDE.md names another release, tell the researcher once to restart Claude Code, then go on with the files on disk.
<!-- release:end -->

# Advance the project per the SOP

This file is the only router for the skill: the route table below names, for each task, the
units and modules to read whole and in order (`units/`, one job per file).

## When NOT to use this skill

- No `RESEARCH_STATUS.md`: route to `/research-sop:kickoff` and run its steps
  (decision-rights A2); its questions are the kickoff interview's one batch.
- The user wants to pass a phase exit formally: `/research-sop:gate` (this skill routes
  there when the exit criteria look met; it does not pass gates itself).
- The user has a lesson to record: `/research-sop:retro`.

## Context sources

Researcher facts come from `<home>/researcher.md` (cited as "researcher
profile §<Section>", read by section: `<plugin>/rules/data-homes.md`, "Reading one section"), project facts from the `## Project profile` block of
`./RESEARCH_STATUS.md`, venue facts from
`<home>/venues/<venue>.md`, shared modules from
`<plugin>/rules/`. A fact no file holds, a stop or a question follows
`<plugin>/rules/decision-rights.md` (searches: `<plugin>/rules/behaviour-rules.md` rule 8).

## Rules (every run)

- **Route** (after `read-and-reconcile.md`, before the actions of `next-actions.md`). Choose the module or skill that does the next unit of
  work from the route table below (decision-rights A2; never asked), and state the parent rules
  that override it (`<plugin>/rules/cooperation.md`). **When the next unit of work touches a
  data file, script or result artifact, its artifact notes are read first**
  (`<plugin>/rules/sop/cross-cutting.md` group 1), and the routing line repeats what they say.

- **Report.** The chat report follows `<plugin>/rules/report.md`: the phase,
  what was executed and the top actions in "Outcome"; the H items in "Needs you"; the
  reconciliation, adoptions, re-runs and routing in "Decided without you".

- Severity as defined in `<plugin>/rules/severity-tags.md`; the top action is always the highest-severity open item on the
  critical path.
- The AI-analyst trust protocol (`<plugin>/rules/behaviour-rules.md`) applies to any analysis
  you propose: a novel comparison design is written in three lines (sets / selection /
  counterfactual) and shown to the user before computing (decision-rights H2, D-DESIGN);
  first-pass exhibits are RAW.
- If the same lesson keeps recurring across runs, suggest `/research-sop:retro`; do not
  edit the SOP from this skill.
- Chat language: decision-rights D-LANG (the preferences file).

## Routes

Read the units and modules of the matching row whole, in the order given, skipping any already
in context; a bare name is a file under `units/`. Scripts are run as
`python "<plugin>/scripts/<name>.py"`.

| Task | The user says | Units, in order | Scripts |
|---|---|---|---|
| Next step | "what's next", "where are we", 下一步, 现在到哪了, 到哪一步了; a status check; work resumed after a break; which skill to use now | `read-and-reconcile.md`, `next-actions.md`; researcher profile §Portfolio (the review date and the windows) and the open questions (`python "<plugin>/scripts/check_status.py" --questions --project .`); when the status file's checklist names an older plugin version, the current phase's unit under `<plugin>/rules/sop/`; the next unit of work is routed by the rows below | `check_install.py`, `<plugin>/scripts/check_status.py` (the paper state, then `--questions`) |
| Define (Phase 0) | a problem map, a raw idea, distilling a topic, the idea audit, the insight card, freezing the brief | invoke `idea-evaluator` (its Distill a topic and Evaluate an idea rows); a venue without a topic-and-design pass invokes `venue-review` calibrate mode (`<plugin>/rules/venue-calibration.md`); with `<plugin>/rules/idea-audit.md`, `<plugin>/rules/insight-card.md` and `<plugin>/rules/spine-and-logic-chain.md` §0; freezing the brief is the researcher's (`<plugin>/rules/decision-rights.md` H1, D-BRIEF) | |
| Literature intake (Phase 1) | literature intake, filing papers into Reference/; a survey | `<plugin>/rules/reference-library.md`, `<plugin>/rules/literature-protocol.md`; for an anchor paper, `<plugin>/rules/identification-and-access.md`; a survey invokes `deep-research` | |
| Design and preregistration (Phase 2) | a preregistration, 帮我写预注册 | `<plugin>/rules/preregistration.md` (a qualitative or mixed project adds its qualitative block), `<plugin>/rules/idea-audit.md`, `<plugin>/rules/identification-and-access.md` (when the design is borrowed from richer data than the project's own access), the venue profile's Topic and design bar | |
| Instrument (Phase 3) | calibrating a labeler or instrument, 校准标注器 | `<plugin>/rules/instrument-calibration.md`, before any labeler runs at scale; optionally `<plugin>/vendor/hkust/benchmark-paper-template/references/construction-pipeline.md` (without it, the instrument rules alone) | |
| Exhibit (Phase 4) | an exhibit gauntlet | `<plugin>/rules/gauntlet-form.md`, before any narrative | |
| Writing (Phase 5) | prose of the paper | invoke `is-academic-writer` | |
| Submission and revision (Phase 6) | the formatting check, the package, the upload, reviews received | invoke `is-academic-writer` (its Venue check, Submission package and Respond to reviews rows), then `/research-sop:gate` pre-submission before the upload | `<plugin>/scripts/check_status.py` |
| Data paper (Track D) | a dataset-as-contribution project; the compliance table, the release | `<plugin>/rules/sop/track-d.md`; invoke `venue-review` calibrate mode on the venue's published data essays and `is-academic-writer` (its Track D data paper row) | |
| Decision letter | a decision letter, in the project or in the conversation | invoke `is-academic-writer` first (its Decision letter row, which runs the triage the day the letter arrives), then `/research-sop:retro` | `<plugin>/scripts/check_status.py` |
| Brief | "brief", "advisor meeting", "what do I tell <name>", 写个brief; a one-page brief for an advisor, collaborator, or editor | `read-and-reconcile.md`, `brief.md` | |
| Idea review | "idea review", "review the log", "what did I park"; the scheduled review date in researcher profile §Portfolio has passed | `idea-review.md` | |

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
