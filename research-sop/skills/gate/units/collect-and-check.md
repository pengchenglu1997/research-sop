# Collect the evidence and run the checks

Job: Carrying artifact notes forward, reading the evidence, and one tagged row per check: the three tags, added rows, not due, open conditions, carried-forward rows, aged questions, worker classes and split rows.

1. **Collect the evidence.** Read any `## Artifact notes` block in the previous gate records
   first (`<plugin>/rules/sop/cross-cutting.md` group 1, the artifact-notes item), and carry
   forward every entry whose file still exists — an unfixed trap is still a trap.
   Then read the audit records, results logs, freeze audits, validity
   tables, decision log, and any file a check names. Do not ask the user for anything an
   [inspection] check can read from the project (decision-rights S1, S4). Scope keyword scans to documents and
   scripts, never to data files (titles in a CSV will false-positive).
2. **Run the checks**, one row per check: `check | tag | evidence (path or quote) |
   result | severity`, each tag as `<plugin>/rules/severity-tags.md` defines it.
   - An earlier session's audit record counts as [inspection] evidence only as
     `<plugin>/rules/sop/cross-cutting.md` group 6 allows (its headline numbers spot-checked
     against the underlying artifact: a JSON, a log, a table); a record you did not check
     against its artifact is [attestation, prior session], graded one level less trusted.
     Earlier AI-written records get the same rule as sub-agents: completion is not
     acceptance.
   - A [user-attest] row (decision-rights H6, D-ATTEST) stays unticked with result
     `pending`, the gate runs on, and the question goes to "Needs you" in the one batch at
     the end of the turn.
   - A row you add because the project state demands it (a pending sign-off, an
     instrument version in doubt) is allowed and is marked "added by this gate".
   - A row whose object does not exist (no figure scripts because no figures were ever
     scripted) fails at the row's severity; it is N/A only when the phase genuinely has no
     such object, with the reason stated.
   - **not due** is a fourth result, distinct from N/A and from FAIL. When a phase's entry
     precondition fails, the precondition row fails at its own severity and the phase's
     remaining rows are graded *not due*, each with a one-line reason; the phase is then
     reported as **NOT ENTERED**, not FAIL. Draft-freeze rows with no draft are the
     standing case: grading them CRITICAL double-charges failures already booked upstream
     and pushes the researcher to write prose on a design that is still under challenge.
   - **Grade the conditions left open.** At a phase exit, read the previous phase exit's
     record and grade each of its conditions: closed (with the artifact), or open, graded
     at its own severity again. A condition still open at this gate is a finding of this
     gate.
   - **Carry forward what has not changed.** If a previous record for this gate exists,
     list in `## Carried forward` the rows whose cited artifacts are untouched since it
     (same path, same mtime or hash) and re-check them cheaply rather than re-inspecting;
     everything else is graded fresh. A re-run that re-derives every finding from scratch
     costs the same as the first run and buys nothing. Compare the `Rulers:` lines too:
     when the plugin version is newer than the one the previous record names, the rows that
     changed between the two versions (read from `<home>/records/sop-changelog.md`) are
     graded fresh and marked in the record as newer than any earlier record (SOP
     cross-cutting, "Rulers are versioned"), never carried forward, because the earlier
     record did not hold that obligation; a status file or template that still names the older version
     goes in "Also noted", not rewritten by the gate.
   - **Age the `[user-attest]` rows** (D-ATTEST). Each carries asked-on / re-asked-on / days-open. A
     question open across two gates is escalated to MAJOR — *the gate cannot close because
     the researcher has not answered* — so that silence becomes visible instead of parking
     as `pending` forever.
   - **Class the work** by `<plugin>/rules/workers.md` §2 (evidence collection and the
     re-checks of earlier records are `extract`; the severity judgments, steelmen and verdict
     are an in-session check, recorded as `in-session check`; the freeze review is headless,
     `freeze-review.md`), and record which class ran what (its rule 7).
   - A row whose halves split (the version diff passes, the robustness half fails) is
     graded at the failing half's severity, with the passing half noted.
   - Every failed check carries a severity and a concrete upstream fix. For a missing
     artifact the fix is the named list of artifacts to produce and where they go; that is
     not "redo".
