# Create the status file and the project's records

Job: RESEARCH_STATUS.md from the template with the profile, checklist, gate log and skill routing, plus the reference log, the results index and the group-internal map.

0. **Check the distillation first.** On the full path, `outputs/distillation-<date>.md` exists, or the researcher's
   words that set it aside are the first decision-log row. With neither, go back to `map-and-distill.md`; a desk
   audit does not stand in for it.
1. **Create `RESEARCH_STATUS.md`** from `<plugin>/shared/status-template.md`,
   with the `## Project profile` block filled from the interview (`interview.md`) and the map
   and distillation (`map-and-distill.md`), and the override statement of `map-and-distill.md`,
   when there was one, as the first decision-log row.
   Copy the current phase's checklist from its unit under `<plugin>/rules/sop/` so items can be checked per project;
   add the gate log header; fill the "Skill routing" section from the route table of
   `/research-sop:next` (the row of the current phase). Create `Reference/README.md` per
   `<plugin>/rules/reference-library.md` §1 if the folder has no log yet,
   `outputs/results_index.md` per `<plugin>/rules/gauntlet-form.md` §2 (empty header) so
   every later number has a home, and `outputs/group_internal_map.md` per
   `<plugin>/rules/reference-library.md` §5, seeded with the rows of researcher profile §Own
   papers that share data or a question with this study and with the collaborators' work
   named in the interview.
2. **Give the project its layout.** Run `python "<plugin>/scripts/init_project.py" --project .`: it creates the
   folders, the materials index and the git repository of `<plugin>/rules/project-layout.md`, adds only what is
   missing and moves nothing. Write a line in `MATERIALS.md` for each item the interview brought in, and a row for
   each folder the project already has that the index does not name.
3. **Check the open questions parse.** Run `python "<plugin>/scripts/check_status.py" --questions --project .` on the
   written file. A `bad date` row is corrected now: its "Needed by" cell takes a date (YYYY-MM-DD) or "none". If the
   script could not run, the report says so.
4. **Checkpoint.** When the preferences file says commits are made at checkpoints, run
   `python "<plugin>/scripts/checkpoint_project.py" --project . --message "kickoff: <project>"`; otherwise the
   report lists what is uncommitted (`<plugin>/rules/project-layout.md` §4).
