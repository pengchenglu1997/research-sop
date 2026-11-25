# Pilot a CRITICAL assistant-side rule, and the concession rules

Job: A CRITICAL assistant-side rule watched working in fresh headless sessions before it lands, and the concession rules when a lesson contradicts an existing item.

1. **Watch a CRITICAL assistant-side rule work before it lands.** A rule written into a
   file is not yet a rule the assistant follows: it has to be in context when the situation
   arises, and its wording has to name the action. For each CRITICAL lesson whose fix
   changes assistant behaviour (the first question of the translation step, `grade-and-route-lessons.md`), test it in fresh headless
   sessions (`<plugin>/rules/external-systems.md` X-CLI) before the diff of `change-the-sop.md`:
   - *Scenario.* Rebuild the incident synthetically: a fixture that reproduces the
     situation, the pressure the user applied (time, a claim that the work is done, "no
     caveats"), and a pass criterion written down before any run. Never use project data,
     and never reuse numbers the rule text quotes from the case, or the rule hands the
     with-rule arm its answer. Write it as a script beside
     `<kit>/tools/pilots/README.md`, with its temporary folders outside the home
     directory (a folder under `~` inherits `~/.claude` and is not isolated).
   - *Arms.* The real setup as it stands (baseline), then the real setup with the drafted
     rule in its intended home. Three runs each. Read every transcript; the automatic
     grade is a draft.
   - *Reading the result.* Baseline passes: the rule is not what was missing; say so and
     route the lesson to the researcher side or drop it. With-rule fails: check delivery
     before wording, by asking whether anything loads that file in the real setup at that
     moment; a red line that must hold everywhere belongs in
     `<plugin>/rules/red-lines.md` as well. With-rule passes by luck rather than by the
     action the rule names (the agent noticed something by chance): tighten the wording and
     run again.
   - *Record.* In the landing table: scenario, baseline n/3, with-rule n/3, the run folder
     under `<home>/private/pilots/`. Each arm costs several agent sessions; the pilots
     are run without asking (decision-rights A2), and when the researcher has declined
     them, the row reads "untested", never blank.

2. **Concession rules** when a lesson contradicts an existing SOP item: counter-evidence
   overturns it, rewrite; weakens it, keep and qualify; a compatible perspective, keep
   both; a vague unease with no locatable evidence, change nothing (do not soften a rule
   that has earned its place to perform humility).
