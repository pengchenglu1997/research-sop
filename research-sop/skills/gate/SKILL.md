---
name: gate
disable-model-invocation: true
description: >-
  Use in a project tracked in RESEARCH_STATUS.md whenever the researcher asks whether a stage is
  really finished or ready to move on: the data delivery is usable, the coding scheme or instrument is
  ready, the design or analysis can be locked, a version can go to the advisor or be submitted, the
  next phase can start. Runs the phase or stage gate with tagged checks ([inspection], [attestation],
  [user-attest]) and CRITICAL / MAJOR / MINOR severity, and writes the record to outputs/gates/.
  Triggers: "can we start the analysis", "is the data ready", "can we lock it", "is this the final
  version", "is this ready to submit", "can we move to the next phase", "freeze", "gate", 数据能用了吗,
  能开始分析了吗, 能进下一阶段吗, 可以投了吗, 过门, 冻结.
argument-hint: "[phase N | stage name] [--dry-run]"
---

**Paths.** `<plugin>` is this plugin's root, `${CLAUDE_PLUGIN_ROOT}`; `<home>` is the researcher's data folder. Take both from one call, `python "${CLAUDE_PLUGIN_ROOT}/scripts/check_install.py"`, whose `plugin:` and `home:` lines print them (exit 1: no research-home, and the skill runs standalone, `<plugin>/rules/decision-rights.md` §5); read no pointer file. `units/`, `templates/` and `workflows/` are this skill's own folders, under `${CLAUDE_SKILL_DIR}`; every script is `<plugin>/scripts/<name>.py`.

<!-- release:begin -->
**Release 0.30.0.** If the research kit block of the user CLAUDE.md names another release, tell the researcher once to restart Claude Code, then go on with the files on disk.
<!-- release:end -->

# Run a gate

The SOP's cross-cutting rule is build → audit → gate (`<plugin>/rules/sop/cross-cutting.md`,
group 1); this skill is that gate. Its value is honesty about what was actually verified, which is why every check
carries an enforceability tag and why the verdict must match the findings.

This file is the only router for the skill: the route table below names the units to read
whole and in order (`units/`, one job per file).

## When NOT to use this skill

- Nothing is ready to be judged yet: `/research-sop:next` to find the next unit of work.
- The user wants prose reviewed: `is-academic-writer` ("audit" / "rev2") does manuscript
  review; this skill gates the *project state* (the draft-freeze gate checks that the
  review happened and its CRITICALs are closed, not the prose itself).

## Context sources

Researcher facts come from `<home>/researcher.md` (cited as "researcher
profile §<Section>", read by section: `<plugin>/rules/data-homes.md`, "Reading one section"), project facts from the `## Project profile` block of
`./RESEARCH_STATUS.md`, venue facts from
`<home>/venues/<venue>.md`, shared modules from
`<plugin>/rules/`. A fact no file holds, a stop or a question follows
`<plugin>/rules/decision-rights.md` (searches: `<plugin>/rules/behaviour-rules.md` rule 8).

## Rules (every gate)

- **Overrides are recorded, not silent.** The user may proceed past a FAIL; that is their
  call (decision-rights H5, D-GATE) and the gate does not block work. But the record gets an `## Override` block naming
  who decided, on what date, which CRITICAL rows were accepted, the reason given, and what
  would have to be true later for the decision to have been right. An override that leaves
  no trace is indistinguishable from a gate that was never run, and the next session cannot
  tell them apart.
- A gate record is append-only history; a re-run writes a new record and links the old one.
  "Decision log entries" in the record lists the dates that bear on this gate, not all.
- Respond in the chat language (decision-rights D-LANG); the gate record itself is written
  in English so it can be quoted in the paper's audit trail.

- **Report.** The chat report follows `<plugin>/rules/report.md`: the verdict
  and the governing CRITICAL with its upstream fix in "Outcome", the [user-attest]
  questions, missing fields and any submit-or-hold in "Needs you", and the record path in
  "Record"; the full CRITICAL and MAJOR list stays in the record.

## Routes

Read the units of the matching row whole, in the order given, skipping any already in
context; each is a file under `units/`. Every row also reads `<plugin>/rules/gates/common.md` (the ruler and the record template) and
the gate's own file in `<plugin>/rules/gates/` (`phase-<N>.md`, `track-d.md`, or the stage
gate's file, which names any phase file it also grades), and `<plugin>/rules/severity-tags.md`
for the severity words; the Phase 0, 2, 5, 6 and Track D gates read the venue profile,
`<home>/venues/<venue>.md`. Scripts are run as `python "<plugin>/scripts/<name>.py"`.

| Task | The user says | Units, in order | Scripts |
|---|---|---|---|
| Phase or stage gate | "gate", "freeze", "can we move to the next phase", "is the data ready", "audit this stage", "sign off on", "pass the gate for", 过门, 冻结, 数据能用了吗, 能进下一阶段吗, "can we start the analysis", "can we lock it", "is this the final version", 能开始分析了吗 | `identify-gate.md`, `collect-and-check.md`; at a freeze gate (framework freeze, instrument freeze, analysis freeze = Phase 4 exit, draft freeze) `freeze-review.md`; then `verdict-and-record.md` (with `<plugin>/rules/project-layout.md`) | `check_install.py`, `<plugin>/scripts/check_status.py`, `<plugin>/scripts/check_project.py`, `<plugin>/scripts/check_trace.py`, `<plugin>/scripts/checkpoint_project.py` |
| Dry run | "dry-run the gate", "preview", `--dry-run` | as the Phase or stage gate row; nothing is written but the open questions | |
| Whole-project audit | "audit the whole project", `full` | as the Phase or stage gate row, every phase gate in order plus Track D, one record | `<plugin>/scripts/check_status.py` |
| Pre-submission | "is this ready to submit", 可以投了吗, 能投了吗 | invoke `is-academic-writer` for its audit and venue check (its Audit or rev2 and Venue check rows), then `venue-review` desk, then panel (its Desk screen and Panel rows); then the Phase or stage gate row, the panel's findings among the evidence | `<plugin>/scripts/check_status.py` |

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
