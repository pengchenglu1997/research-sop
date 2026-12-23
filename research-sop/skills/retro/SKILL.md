---
name: retro
disable-model-invocation: true
description: >-
  Use whenever the researcher wants a lesson kept so the way of working changes: something went wrong
  (a desk rejection, lost weeks, a broken pipeline) or went right, "remember this next time", "so it
  doesn't happen again", what should change in how we work or in the kit; also after a milestone, a
  submission, a decision letter or a failed gate. Runs a self-adversarial pass, extracts what worked
  and what failed, and folds the lessons into the research SOP with a changelog entry; every edit to
  the SOP goes through it. Triggers: "retro", "lesson learned", "remember this for next time", "add
  this to my SOP", "we should never do that again", 复盘, 教训, 记一下教训, 下次注意, 加进SOP, 改SOP.
argument-hint: [milestone or lesson, optional]
---

**Paths.** `<plugin>` is this plugin's root, `${CLAUDE_PLUGIN_ROOT}`; `<home>` is the researcher's data folder; `<kit>` is the kit's source checkout, which this skill edits. Take all three from one call, `python "${CLAUDE_PLUGIN_ROOT}/scripts/check_install.py"`, whose `plugin:`, `home:` and `kit:` lines print them (exit 1: no research-home, and the skill runs standalone, `<plugin>/rules/decision-rights.md` §5); read no pointer file. `units/`, `templates/` and `workflows/` are this skill's own folders, under `${CLAUDE_SKILL_DIR}`; every script is `<plugin>/scripts/<name>.py`.

<!-- release:begin -->
**Release 0.30.0.** If the research kit block of the user CLAUDE.md names another release, tell the researcher once to restart Claude Code, then go on with the files on disk.
<!-- release:end -->

# Retrospective → SOP update

The SOP, the folder `<plugin>/rules/sop/`, only improves if lessons are written back into
it. This skill does that, with a changelog, and with one guard against the two ways retros
go wrong: recording nothing because the session felt fine, and recording everything so the
checklists bloat.

This file is the only router for the skill: the route table below names the units to read
whole and in order (`units/`, one job per file).

## Rules (every retro)

- Keep the SOP lean: prefer revising an existing item over adding one; if a phase's
  checklist exceeds about twelve items, propose consolidation in the same retro.
- Lessons must generalize across projects; project facts belong in `RESEARCH_STATUS.md`.
  A project instance kept as illustration is written `Example (<project>, <year>): ...`,
  because `tools/release.py` refuses a SOP whose body fails the portability lint.
- How a change reaches sessions is `<kit>/CONTRACT.md` §1 ("Changing the kit"): retro
  edits the kit source under `<kit>/research-sop/`; the release (`python <kit>/tools/release.py`) runs on the researcher's word (D-RELEASE).
- **No source checkout** (`check_install.py` prints `kit: none`): the plugin cannot be edited, and an installed copy never is.
  The graded lesson and its proposed wording go to `<home>/records/sop-lessons.md` on the researcher's approval (decision-rights H8, D-AMEND); a lesson about
  how the assistant works also goes, in one dated line, to `<home>/preferences.md`, which sessions read. The report says the
  SOP itself is unchanged and that the wording can be proposed to the plugin's repository.
- If the self-adversarial pass (`read-and-reflect.md`) comes back clean and the user has no lessons, say so and write nothing; a
  retro that manufactures self-criticism is worse than none.
- **A landed rule is stable.** It changes again only on new evidence: a real review or
  decision, a failed pilot, or a named contradiction with another rule. Unease alone
  changes nothing (`pilot-a-rule.md`, the concession rules).
- Chat language: decision-rights D-LANG (the preferences file).

- **Report.** The chat report follows `<plugin>/rules/report.md`: before the
  approval, the drafted diff and the questions of `read-and-reflect.md` are "Needs you"; after it, "Outcome"
  names the edits landed, the checks and pilots run and the sync result.

## Routes

Read the units of the matching row whole, in the order given, skipping any already in
context; each is a file under `units/`.

| Task | The user says | Units, in order | Scripts |
|---|---|---|---|
| Retro | "retro", "lesson learned", "add this to my SOP", "we should never do that again", 复盘, 教训, 记一下教训, 加进SOP, 改SOP; after a milestone, gate, submission, decision letter or a painful lesson; after any gate verdict of FAIL, "remember this for next time", 下次注意 | `read-and-reflect.md`, `grade-and-route-lessons.md` (with the collision check), `pilot-a-rule.md` (its pilots for each CRITICAL assistant-side lesson; its concession rules always), `change-the-sop.md`; with `<plugin>/rules/sop/README.md`, `<plugin>/rules/sop/cross-cutting.md`, the unit of each phase the lessons touch, `<plugin>/rules/severity-tags.md` and `<kit>/CONTRACT.md` §5 | `check_install.py`, `<kit>/tools/check_portability.py`, `<kit>/tools/check_rules.py`, `<kit>/tools/pilots/README.md`, `<kit>/tools/release.py` |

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
