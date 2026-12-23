---
name: sop
disable-model-invocation: true
description: >-
  Use to read the researcher's research SOP (the research process, not a statement of purpose): what
  the process is, what a phase's checklist holds, what the SOP says about a step. Read-only; changing
  the SOP is retro, acting on a live project is next. Triggers: "what does my SOP say", "what's in
  phase N", 我的SOP, 流程清单, 第N阶段要做什么.
---

**Paths.** `<plugin>` is this plugin's root, `${CLAUDE_PLUGIN_ROOT}`; `<home>` is the researcher's data folder. Take both from one call, `python "${CLAUDE_PLUGIN_ROOT}/scripts/check_install.py"`, whose `plugin:` and `home:` lines print them (exit 1: no research-home, and the skill runs standalone, `<plugin>/rules/decision-rights.md` §5); read no pointer file. `units/`, `templates/` and `workflows/` are this skill's own folders, under `${CLAUDE_SKILL_DIR}`; every script is `<plugin>/scripts/<name>.py`.

<!-- release:begin -->
**Release 0.30.0.** If the research kit block of the user CLAUDE.md names another release, tell the researcher once to restart Claude Code, then go on with the files on disk.
<!-- release:end -->

# View / consult the research SOP

The user keeps ONE living SOP shared across all research projects, the folder
`<plugin>/rules/sop/` (`README.md`, `phase-0.md` to `phase-6.md`, `track-d.md`,
`cross-cutting.md`). It holds the reusable process: per phase,
a Goal, a Checklist, Exit criteria, and Known pitfalls grown from retrospectives, plus
cross-cutting practices; its change history is `<home>/records/sop-changelog.md`.

This file is the only router for the skill: the route table below names the unit to read
whole (`units/`). The researcher-profile and preferences templates that `<plugin>/scripts/init_home.py`
seeds a research home from are `templates/researcher.md` and `templates/preferences.md`.

## When NOT to use this skill

- The user wants to advance a specific project: `/research-sop:next`.
- The user wants to run a gate: `/research-sop:gate`.
- The user has a lesson to fold in, or wants any change to the SOP: `/research-sop:retro`,
  through which every edit goes (its collision check, the diff for one approval).

## Rules (every answer)

- **Report.** This skill reads and answers; it asks nothing. The answer closes with the
  report of `<plugin>/rules/report.md`.
  - "Is the installed plugin current?": compare this router's Release line with the release
    line of the research kit block in the user CLAUDE.md, and answer from the two. A full
    check of the installation is the kit's `tools/check_sync.py`, which the researcher runs
    in the kit's checkout; this skill does not run it.

- A rule change reaches sessions only through `/research-sop:retro` and a release, each on
  the researcher's word (`<plugin>/rules/decision-rights.md` D-AMEND, D-RELEASE); this skill
  edits nothing.
- The behavioural preamble in `<plugin>/rules/behaviour-rules.md` applies to every phase; when
  the user asks "can the AI do X here", answer from it and from
  `<plugin>/rules/decision-rights.md` §1 (who decides).
- Chat language: decision-rights D-LANG (the preferences file).

## Routes

Read the units of the matching row whole, in the order given.

| Task | The user says | Units, in order | Scripts |
|---|---|---|---|
| Consult the SOP | "what does my SOP say", 我的SOP, 流程清单, 第N阶段要做什么; their research process, what a phase's checklist contains, which skill for X, "what's in phase N" | `answer-from-the-sop.md`; with the unit the question names under `<plugin>/rules/sop/` (no specific question: `<plugin>/rules/sop/README.md`) | `check_install.py` |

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
