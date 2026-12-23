---
name: kickoff
disable-model-invocation: true
description: >-
  Use when the researcher starts a new study or wants a project tracked: a new paper, a side project
  turned into a proper study, a collaboration that needs its research questions and record set up.
  Freezes the research brief (questions, angle, reader, contribution type), records the idea-audit
  verdict as an early gate, checks capacity against the venue timeline, and creates
  RESEARCH_STATUS.md. When the idea itself is in question, idea-evaluator runs first; a project that
  already has RESEARCH_STATUS.md continues with next. Triggers: "new paper", "set this up so we can
  track it", "let's start tracking this", "make this a proper study", 新项目, 新开一篇, 开始跟踪这个项目, 立项.
argument-hint: [project-name]
---

**Paths.** `<plugin>` is this plugin's root, `${CLAUDE_PLUGIN_ROOT}`; `<home>` is the researcher's data folder. Take both from one call, `python "${CLAUDE_PLUGIN_ROOT}/scripts/check_install.py"`, whose `plugin:` and `home:` lines print them (exit 1: no research-home, and the skill runs standalone, `<plugin>/rules/decision-rights.md` §5); read no pointer file. `units/`, `templates/` and `workflows/` are this skill's own folders, under `${CLAUDE_SKILL_DIR}`; every script is `<plugin>/scripts/<name>.py`.

<!-- release:begin -->
**Release 0.30.0.** If the research kit block of the user CLAUDE.md names another release, tell the researcher once to restart Claude Code, then go on with the files on disk.
<!-- release:end -->

# Kick off a project under the SOP

Create `RESEARCH_STATUS.md` at the project root with a frozen research brief, an idea-audit
verdict, and the current phase's checklist. The point of doing this at kickoff rather than
later: a brief that drifts silently and a fatal flaw discovered in Phase 4 are the two most
expensive failures in the SOP's changelog.

This file is the only router for the skill: the route table below names the units to read
whole and in order (`units/`, one job per file); the status file's form is
`<plugin>/shared/status-template.md`.

## When NOT to use this skill

- `RESEARCH_STATUS.md` already exists and the user wants to move: `/research-sop:next`.
- The user has only a vague topic and wants to know if it is worth pursuing at all: run
  `idea-evaluator` first (with the IS substitute dimensions in `<plugin>/rules/idea-audit.md`),
  then come back.

## Context sources

Researcher facts come from `<home>/researcher.md` (cited as "researcher
profile §<Section>", read by section: `<plugin>/rules/data-homes.md`, "Reading one section"), project facts from the `## Project profile` block of
`./RESEARCH_STATUS.md`, venue facts from
`<home>/venues/<venue>.md`, shared modules from
`<plugin>/rules/`. A fact no file holds, a stop or a question follows
`<plugin>/rules/decision-rights.md` (searches: `<plugin>/rules/behaviour-rules.md` rule 8).
Kickoff is an interview the researcher asked for (decision-rights §1, last paragraph): its
questions are one batch, and every question that has a default carries it, so kickoff
completes on the defaults when only part of the batch is answered.

## Rules (every kickoff)

- Checklists in `RESEARCH_STATUS.md` are per-project copies, each headed `(from SOP x.y.z,
  YYYY-MM-DD)` (x.y.z is the plugin version in `<plugin>/.claude-plugin/plugin.json`); the
  SOP stays untouched, and `/research-sop:next` reports what changed since, read from
  `<home>/records/sop-changelog.md`.
- Researcher-level facts (spine, priority ladder, execution windows, own papers) live in
  the researcher profile; the status file records only how this study relates to them
  (`spine_fit`, `priority_rank`, `commitments_applied`).
- Convert every relative date to an absolute date.
- Novelty judgments in the audit rest on retrieval or on the user's own literature matrix,
  at the evidence level of `<plugin>/shared/retrieval-tools.md` §2, and
  "not found" is reported as `<plugin>/shared/closest-work.md` says,
  never as proof of novelty (SOP term-provenance and scoop checks still run in Phase 1).
- Chat language: decision-rights D-LANG (the preferences file).

- **Report.** The chat report follows `<plugin>/rules/report.md`: "Outcome"
  gives the current phase, the audit verdict, the three most urgent actions and the skill
  to use next (`/research-sop:next` continues from here); "Needs you" holds the brief
  freeze and the unanswered interview questions with their defaults; "Decided without
  you" lists every default applied.

## Routes

Read the units of the matching row whole, in the order given, skipping any already in
context; each is a file under `units/`.

| Task | The user says | Units, in order | Scripts |
|---|---|---|---|
| Kick off a project | "new paper", "let's start tracking this", 新项目, 新开一篇, 开始跟踪这个项目; an existing project brought under SOP tracking, "set this up so we can track it", "make this a proper study", 立项 | `interview.md`, `map-and-distill.md`, which invokes `idea-evaluator` for the distillation (its Distill a topic row, with that skill's hard rules; the logged path ends kickoff here) and, for a venue without a topic-and-design pass, `venue-review` calibrate mode; then `brief-audit-capacity.md` (a CRITICAL flaw stops here until the researcher decides: decision-rights H1, D-BRIEF), `create-status-file.md`; with `<plugin>/rules/idea-audit.md`, `<plugin>/rules/spine-and-logic-chain.md` (its §0, the spine sketch), `<plugin>/rules/literature-protocol.md` (its §1, the venue fetch), the unit of the phase the project enters under `<plugin>/rules/sop/` (its checklist is copied), `<plugin>/rules/project-layout.md`, the venue profile if it exists; researcher profile §Portfolio, §Spine, §Own papers and §Methodological commitments, and the open questions (`python "<plugin>/scripts/check_status.py" --questions --project .`) | `check_install.py`, `<plugin>/scripts/check_status.py`, `<plugin>/scripts/init_project.py`, `<plugin>/scripts/checkpoint_project.py` |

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
