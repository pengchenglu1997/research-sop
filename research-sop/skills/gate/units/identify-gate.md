# Identify the gate and its mode

Job: Which gate runs and how: phase exit or stage gate, dry run, retroactive and full modes, Phase 0 first at a late gate, the retrofit check, worktree homes and a missing project profile.

1. **Identify the gate and its mode.** First the install check
   (`<plugin>/rules/decision-rights.md` §5, "The kit is not installed"). The record's `Rulers:` line needs the plugin version (in
   `<plugin>/.claude-plugin/plugin.json`). Then, from the argument or context: a phase exit or a
   stage gate. The checkable rows live in the gate's own file under `<plugin>/rules/gates/`; they expand the
   SOP's exit criteria into verifiable form; when the two differ, `<plugin>/rules/gates/common.md`
   §1 "Which ruler governs" decides, and the record notes the difference as its §2 says. A dry run: run everything, print the record in full, write nothing.
   If the status file says the project is already past this phase, run the gate
   **retroactively** against the current artifacts and say so in the record; a later
   rebuild that re-opened an earlier phase is itself a decision-log entry to add.
   A whole-project audit: run every phase gate in order plus Track D, and emit **one** record with a section per phase. In that mode,
   grade every phase but mark the ones downstream of an open CRITICAL, merge the
   `[user-attest]` questions into a single de-duplicated list (eight gates ask the same
   three questions), and order the Open items as the record template of `<plugin>/rules/gates/common.md` §3 orders them.
   **Phase 0 first, at a late gate on a project with no Phase 0 gate record.** At any
   pre-submission, draft-freeze or Phase 5/6 gate, if `outputs/gates/` holds no Phase 0
   record and the status file records no idea-audit verdict, first run the Phase 0
   CRITICAL rows retroactively: the idea audit (`<plugin>/rules/idea-audit.md`, with retrieval
   and the F1 predictability test) and the insight card. An open CRITICAL flaw there does
   not stop the gate: the later rows are graded and marked downstream of it, and submit or
   hold goes to "Needs you" (decision-rights H4, D-SEND: not submitted). A missing Phase 0
   artifact is not such a flaw: it goes to the `## Retrofit` block below, and only the
   audit's substantive flaws (F1 to F10) go to submit or hold. A retroactive insight card
   fills its Seen data field with the outcome data already opened and when
   (`<plugin>/rules/insight-card.md`).
   **Retrofit check, in `full` mode and whenever Phase 0/1 rows fail:** if the project has
   no kickoff record, or `RESEARCH_STATUS.md` predates the current template, the missing
   Phase 0/1 artifacts are an instantiation gap, not researcher drift. Emit them as a
   `## Retrofit` block — the artifacts to create once — and keep the rows that describe
   genuine drift (a stale decision log, unrun robustness, a superseded number still
   standing) separate. Grading a retrofitted project as eight CRITICAL failures of
   discipline is accurate about the state and wrong about the cause.
   Which file is a paper's home, in a worktree-per-paper repository too, is
   `<plugin>/rules/paper-state.md`.
   **A project status file without the `## Project profile` block** (the main checkout's, in a worktree-per-paper repository; or with fields missing) is the
   commonest retrofit: list the missing fields in the `## Retrofit` block and put them in
   the report's "Needs you" with the `[user-attest]` questions (decision-rights D-PROFILEFIELD;
   access_tier is D-ACCESS); answers are written into the block. A row that needs a missing
   field (paradigm, venue_profiles) takes D-PROFILEFIELD, not a failure for the gap; a
   row that needs access_tier is graded under the D-ACCESS tier.
