# Planted layer defects for check_portability.py --self-test (layer rules)
<!-- lint-as: research-sop/rules/planted.md -->

This fixture is linted as if it were a rules file (the lint-as line above).

A rules file that names a skill path: see `<plugin>/skills/venue-review/SKILL.md`. <!-- expect: dependency -->

A rules file that names a skill's file by name: as reviewer-run-modes.md says. <!-- expect: dependency -->

A rules file that names a skill as the thing to invoke: run venue-review, calibrate mode. <!-- expect: none -->

A rules file that points into a skill: as idea-evaluator's distillation step says. <!-- expect: dependency -->

A rules file that points into a skill by its command: the route table of `research-sop:next`'s router. <!-- expect: dependency -->

A rules file that cites a shared file: `<plugin>/shared/closest-work.md` decides. <!-- expect: none -->

A rules file that names the kit: edit `<kit>/research-sop/rules/gates.md`. <!-- expect: kit_token -->

A rules file that cites the kit's contract: as CONTRACT §2 says. <!-- expect: kit_token -->

The library's contract is not the kit's: read `_system/CONTRACT.md` first. <!-- expect: none -->

A rules file that cites another rules file: `<plugin>/rules/gates/common.md` decides. <!-- expect: none -->

A model named outside the workers file: the readers run on Sonnet. <!-- expect: model_choice -->

A tier named outside the workers file: this is judge-tier work. <!-- expect: model_choice -->

A worker class named, which is the allowed form: the readers are `extract`-class workers. <!-- expect: none -->

The model as the studied object is not a worker choice: pilot the instrument on the cheapest current-generation model. <!-- expect: none -->

A stop with no item behind it: if the field is empty, ask the researcher before continuing. <!-- expect: stop_uncited -->

A stop that waits with no item behind it: the edit waits for the user's approval. <!-- expect: stop_uncited -->

A stop that cites its item: the upload waits for the researcher's word (decision-rights H4, D-SEND). <!-- expect: none -->

A default applied instead of a stop: an empty field takes default D-HOURS and the report says so. <!-- expect: none -->

A question a reviewer asks of a paper is not a stop: the reviewer asks whether the comparison is fair. <!-- expect: none -->

A write into the plugin: Cache what you fetched in §3 below so the next run starts from it. <!-- expect: plugin_write -->

A write into the plugin by path: append the venue's row to `<plugin>/rules/gates/common.md` after each fetch. <!-- expect: plugin_write -->

A write that names the data home instead: write the fetched row to `<home>/venues/forms.md`. <!-- expect: none -->

A write the text forbids there: nothing is written into this file or anywhere under `<plugin>`. <!-- expect: none -->

A citation beside a write is not a write into the plugin: write the record (template in `<plugin>/rules/gates/common.md` §3). <!-- expect: none -->

A worker started with no class: when permitted, run one sub-agent with the user's profile. <!-- expect: worker_class -->

A worker started with its class: have a sub-agent, a `judge`-class worker, read the paper. <!-- expect: none -->
