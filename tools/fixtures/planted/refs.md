# Planted dangling references for check_portability.py --self-test (refs)
<!-- lint-as: research-sop/skills/kickoff/planted.md -->

This fixture is resolved as if it sat in the plugin's kickoff skill (the lint-as line above), so
`references/` and the like would resolve from there. Each line carries the rule the lint must report, or "none".

A path that exists: <plugin>/skills/venue-review/SKILL.md <!-- expect: none -->
A path that does not exist: <plugin>/skills/venue-review/units/no-such-file.md <!-- expect: dangling_path -->
A shared module that exists: <plugin>/rules/gates/common.md <!-- expect: none -->
A shared module that does not exist: <plugin>/shared/no-such-module.md <!-- expect: dangling_path -->
A second module that does not exist: <plugin>/shared/no-such-skill/SKILL.md <!-- expect: dangling_path -->
The same root by its fixed path: ~/.claude/research-kit/research-sop/rules/behaviour-rules.md <!-- expect: none -->
The fixed path to a file that does not exist: ~/.claude/research-kit/research-sop/shared/no-such-module.md <!-- expect: dangling_path -->
A kit file that exists: <kit>/tools/release.py <!-- expect: none -->
A kit file that does not exist: <kit>/tools/no-such-tool.py <!-- expect: dangling_path -->
A research-home file, data and absent on a fresh clone: <home>/researcher.md <!-- expect: none -->
A private research-home file, untracked: <home>/private/no-such-private-file.md <!-- expect: none -->
A venue profile, by placeholder and by name: <home>/venues/<venue>.md and <home>/venues/nowhere.md <!-- expect: none -->
An entry no research-home has: <home>/no-such-entry.md <!-- expect: dangling_path -->
A placeholder path is not resolved: <plugin>/skills/<skill>/scripts/<name>.py <!-- expect: none -->
An anchor that exists: calibration-set.md §2 <!-- expect: none -->
An anchor that does not exist: calibration-set.md §97 <!-- expect: dangling_anchor -->
An anchor on a file the kit does not have: nofile.md §9 <!-- expect: dangling_anchor -->
An anchor on a project file is the project's business: outputs/freeze_audit.md §3 <!-- expect: none -->
Not a path: the I/O budget of the run. <!-- expect: none -->

Profile anchors (CONTRACT §2):
A researcher section that exists: researcher profile §Methodological commitments apply here. <!-- expect: none -->
A researcher section that does not exist: researcher profile §Nowhere. <!-- expect: dangling_anchor -->
A project field that exists: project profile §venue_profiles. <!-- expect: none -->
A project field that does not exist: project profile §no_such_field. <!-- expect: dangling_anchor -->
A venue parameter that exists: venue profile §param caption_words_max. <!-- expect: none -->
A venue parameter that does not exist: venue profile §param no_such_key. <!-- expect: dangling_anchor -->

Exempt lines are not resolved:
- Example (Some project, 2025): the run cited <plugin>/skills/venue-review/units/gone.md and <kit>/tools/gone.py. <!-- expect: none -->
