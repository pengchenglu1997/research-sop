# Planted dependency defects of a skill file for check_portability.py --self-test
<!-- lint-as: research-sop/skills/demo/units/planted.md -->

This fixture is linted as if it were a unit of a skill named demo (the lint-as line above).

A unit that cites another skill's unit: read `<plugin>/skills/venue-review/units/meta-review.md`. <!-- expect: dependency -->

A unit that cites another skill's template: from `<plugin>/skills/kickoff/templates/status.md`. <!-- expect: dependency -->

A unit that cites its own skill's unit, a shared file and a rule: `<plugin>/skills/demo/units/other.md`, `<plugin>/shared/closest-work.md`, `<plugin>/rules/gates/common.md`. <!-- expect: none -->

A unit that invokes another skill for its whole job: invoke `venue-review` calibrate mode. <!-- expect: none -->

A skill that does not edit the kit names it: run `<kit>/tools/check_sync.py`. <!-- expect: kit_token -->

A unit that cites another skill's router by path: the route table of `<plugin>/skills/next/SKILL.md`. <!-- expect: dependency -->
