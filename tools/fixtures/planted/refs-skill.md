# Planted skill-relative references for check_portability.py --self-test (refs)
<!-- lint-as: research-sop/skills/venue-review/units/planted.md -->

This fixture is resolved as if it sat in the venue-review skill (the lint-as line above), so
`units/`, `scripts/` and `workflows/` resolve from that skill's root.

A reference that exists: units/calibration-study.md <!-- expect: none -->
A reference that does not exist: units/no-such-reference.md <!-- expect: dangling_path -->
A script that exists: python <plugin>/scripts/calib_measure.py <!-- expect: none -->
A script that does not exist in this skill: scripts/textsplit.py <!-- expect: dangling_path -->
A workflow file that exists: workflows/README.md <!-- expect: none -->
A workflow file that does not exist: workflows/no-such-workflow.js <!-- expect: dangling_path -->
A template placeholder is not resolved: units/<name>.md <!-- expect: none -->
A sibling skill's path is a bare_path, not a skill-relative one: see the lint fixture. <!-- expect: none -->
