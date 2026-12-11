# Verdict and the gate record

Job: The silent integrity check, the verdict computed from the rows with the governing CRITICAL named, and the record, the gate log, the phase advance and the open questions.

1. **Silent integrity check** before the verdict: every finding points to a specific
   artifact or quote; the scan scope of every [attestation] is stated; the severity rules of
   `<plugin>/rules/severity-tags.md` hold. Do not print this check.
2. **Verdict**, computed from the rows and the counts, never negotiated (decision-rights
   A5, D-GATE).
   - PASS: zero CRITICAL, zero open MAJOR.
   - PASS WITH CONDITIONS: zero CRITICAL; open MAJORs each with owner and date, and they
     must close before the next gate.
   - FAIL: any CRITICAL, or a [user-attest] item the user declines.
   - PENDING: no CRITICAL from inspection, but [user-attest] answers outstanding (D-ATTEST);
     the record is written with the questions and re-run after answers.
   A refuted premise (the data already contradict the core claim) is CRITICAL and is never
   described as "a little more work away".
   **Rank the CRITICALs and name the one that governs** (the template's slot,
   `<plugin>/rules/gates/common.md` §3). A record with a dozen equal
   CRITICALs is not actionable: the researcher cannot tell which to fix first, and the
   currency stops meaning anything. State which single CRITICAL the others are conditional
   on, then order the rest by execution sequence, marking each as worth doing under any
   outcome or as dependent on a decision. More than about three CRITICALs in one gate means
   the phase is not the unit of failure — say what is.
3. **Check the project's layout.** Run `python "<plugin>/scripts/check_project.py" --project .` when the project has a
   `MATERIALS.md`. Its findings go into the record: a changed or missing data file under "Artifact notes", keyed by
   the file; the rest under "Also noted". They are not graded (`<plugin>/rules/project-layout.md` §5).
   When the project has `outputs/results_index.md`, also run
   `python "<plugin>/scripts/check_trace.py" --project .`: each FAIL goes under "Artifact notes", keyed by its
   finding id or file, and the count of NOTEs under "Also noted". They are not graded either until a gate row names
   them.
4. **Write the record** to `outputs/gates/YYYY-MM-DD_<gate-name>.md` (template in
   `<plugin>/rules/gates/common.md` §3, including the "Also noted" slot for state observed
   outside the rows: stale status file, secrets in tree, no version control). Append a row
   to the Gate log in `RESEARCH_STATUS.md`, adding the section if the file predates it
   (format in `<plugin>/shared/status-template.md`); on a **phase exit's** PASS, or its PASS WITH CONDITIONS with each condition copied into the next phase's checklist as an open item, update the phase history and copy the next phase's checklist in, headed with the plugin version; a stage gate never advances the phase. Skipped entirely in dry-run mode — **except the open
   questions**, which are written in the record's "Questions for the user" section and
   appended to the status file's `## Open questions` table (or to
   `<home>/open-questions.md` when there is no status file), each row as
   `<plugin>/rules/report.md`, "Open questions" says, even by a dry run. A question that lives only inside
   a record the status file does not reference has not been asked: in a dry run, three such questions were still unanswered when the next gate ran two days later.
5. **Checkpoint.** After the record and the status file are written, and not in a dry run: when the preferences file
   says commits are made at checkpoints, run `python "<plugin>/scripts/checkpoint_project.py" --project . --message
   "gate: <gate-name>, <verdict>"`; otherwise the report lists what is uncommitted
   (`<plugin>/rules/project-layout.md` §4).
