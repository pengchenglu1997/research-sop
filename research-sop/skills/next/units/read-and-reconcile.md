# Read the state, settle the phase, reconcile with the evidence

Job: The status file and recent outputs; the phase settled from the evidence; only what an artifact or the user attests ticked; the paper-state and open-question checks.

1. **The state** is `RESEARCH_STATUS.md` in the project root (its checklist is the
   project's copy of the SOP's) and the most recent files in `outputs/` (audit records,
   notes, drafts) since the last weekly-log entry. If the log is stale by more than two weeks, say so first; the file is
   behind reality and reconciliation is the main job of this run. Run the install check
   (`<plugin>/rules/decision-rights.md` §5, "No research-home"). The paper homes are read where
   `<plugin>/rules/paper-state.md` puts them. If the project's status file (the main checkout's, in that layout) has no `## Project profile` block (it predates the
   template in `<plugin>/shared/status-template.md`) or the block lacks fields, add
   the block, apply each field's default (decision-rights D-PROFILEFIELD; D-HOURS, D-ACCESS,
   D-COLLAB for those fields) and list the missing fields in "Needs you"; a missing
   field is a gap to fill, not a failure.
2. **Settle the phase.** Infer it from the status file and the evidence and state it in one
   line. When the evidence conflicts with the file ("the status says Phase 4 but `outputs/`
   has a full draft"), the evidence decides: correct the status file, log the correction,
   and list it under "Decided without you" (decision-rights A4); never ask. Never route on
   the wrong ruler.
3. **Reconcile with evidence.** For each checklist item, classify what you can verify,
   each tag as `<plugin>/rules/severity-tags.md` defines it:
   - [inspection]: check it off with a one-phrase pointer (path or record name).
   - [user-attest]: the user told you it was done, or only the user can know it (advisor
     agreed, IRB filed); note "per user", leave it for the gate, and put the question in
     "Needs you" (decision-rights H6, D-ATTEST: unticked).
   - If the copy's recorded plugin version is older than the installed plugin's (in
     `<plugin>/.claude-plugin/plugin.json`), list the phase's items added, changed or
     removed since (read from `<home>/records/sop-changelog.md`), adopt them without asking
     (decision-rights A3, D-NEWERROWS), and list them under "Decided without you" (the gate grades
     changed rows fresh in the same way); never tick a live item against a stale copy. A
     check or record made with an older version or splitter is re-run (D-STALE).
   Never mark an item done without one of these (`<plugin>/rules/severity-tags.md`).

   **Paper state.** Run `python <plugin>/scripts/check_status.py --project <project root, the main checkout in a worktree-per-paper repository>`. Add `--memory <the auto-memory index of the session>`
   when the session knows that file's path, and read only that one file. Fix every drift
   in the copy that is stale, the home being the reference (`<plugin>/rules/paper-state.md`, "Paper
   state"), and list each fix under "Decided without you" (decision-rights A7).
   - `no_papers` means project profile §papers lacks entries in the contract form; the
     question goes to "Needs you" (D-PROFILEFIELD).
   - `untracked` means the home is not committed, so a worktree cleanup would lose it.
     Say so in the report; the commit is the researcher's word (decision-rights H9, D-COMMIT).

   **Results trace.** When `outputs/results_index.md` exists, run
   `python "<plugin>/scripts/check_trace.py" --project .`. Each FAIL is named in the report's Outcome with its
   finding id or file: a row whose script, artifact or data no longer matches is not drafted from until the
   researcher has seen it (decision-rights §5, a failed check of a script). Give the NOTEs as a count; list
   them (`--notes`) only when asked.
