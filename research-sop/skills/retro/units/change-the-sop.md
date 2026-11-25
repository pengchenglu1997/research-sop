# Diff, apply and land

Job: The diff for one approval, the edits applied with a changelog entry, and the kit checks and release.

1. **Show the proposed diff** (old → new per edit), with each lesson's grade, landing
   row and pilot result, for the one approval of this retro (decision-rights H8, D-AMEND); it is the retro's one item in "Needs you",
   batched with the questions of `read-and-reflect.md`.
2. **Apply the approved edits** to the unit in the kit's source, under `<kit>/research-sop/rules/sop/`
   (never under `<plugin>`), and add a Changelog entry to `<home>/records/sop-changelog.md` (create the
   file with a `## Changelog` heading if it is missing):
   ```
   ### YYYY-MM-DD — <plugin version> — <project / milestone>
   - <one line per change, with the why>
   ```
   Newest first, directly under that file's "## Changelog". `tools/release.py` bumps the
   plugin version, the only version; a changed gate row is logged in the same changelog
   (`<plugin>/rules/gates/common.md` §4).
3. **Land the edits in the kit and check them.** Skill and `rules/` edits are made in the
   kit's source under `<kit>/research-sop/`. Run `python <kit>/tools/check_portability.py --refs --roots
   <each changed file, relative to the kit>` and fix what it reports. Run `python <kit>/tools/check_rules.py`
   (one home per rule) and the behavioural pilots of every rule this retro touched
   (`<kit>/tools/pilots/README.md`); the record names the pilots run and why each
   other one was not. When plugin files
   changed (a change to the SOP counts), `python <kit>/tools/release.py` bumps the version, commits, delivers the release copy
   and runs `tools/check_sync.py`; report the sync result. Commits follow
   decision-rights D-COMMIT; the release, and with it the version commit `tools/release.py`
   makes, runs on the researcher's word (decision-rights D-RELEASE). A change to a red
   line is made in `<plugin>/rules/red-lines.md`, the one text; `install.py` writes that block
   into the user `~/.claude/CLAUDE.md`, and `check_sync` fails until the two agree.
