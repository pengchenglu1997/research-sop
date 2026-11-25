# The hostile-area-chair review at a freeze gate

Job: The hostile-area-chair review of a frozen artifact, run headless once the CRITICALs are closed, whose findings enter the gate as evidence.

**When.** At framework freeze, instrument freeze, analysis freeze (the Phase 4 exit) and draft
freeze, once the gate's CRITICALs are closed: a hostile pass over exhibits with no gauntlet
record duplicates the gauntlet work. What the reviewer may do, and how its output is
triaged, is `<plugin>/rules/sop/cross-cutting.md` group 5 (the hostile-area-chair review)
and the Phase 5 external-critique rules.

**The run.** It is an `own-work`-class job (`<plugin>/rules/workers.md` §2), run headless so
that it does not inherit the project's memory:

1. Copy into a new packet folder outside the project only the frozen artifact the gate
   freezes (the pre-registration, the calibration report, the freeze audit and its
   exhibits, or the anonymized draft built by `python "<plugin>/scripts/prepare_packet.py"`)
   and the venue's call. Nothing else goes in: no status file, decision log, gate or audit
   record, memory file or `CLAUDE.md`.
2. Write the charge to a prompt file outside the packet: a hostile area chair at the target
   venue, who looks for what the working context has normalized (desk-reject exposure, a
   design that cannot show the rival account, an estimand stated beyond the design, a wrong
   control), quotes the artifact for every finding, grades each by
   `<plugin>/rules/severity-tags.md`, and proposes no new experiment.
3. Run `python "<plugin>/scripts/isolated_run.py" <prompt file> --packet <packet folder> --out
   outputs/gates/<date>_freeze-review --canary <string> --canary <string>`, with two or three
   canary strings found only in the project's memory or records. The session reads the copy
   of the packet and nothing else. Exit 3 voids the review; exits 2, 4 and 5 are fixed and
   rerun as `<plugin>/rules/novelty-audit.md` §2 lists them.
4. When headless is unavailable, D-HEADLESS applies (`<plugin>/rules/decision-rights.md`):
   the review runs in-session on the class's model, and the record says `in-session, memory
   inherited`; it is then an in-session check.

The gate record's "Hostile-area-chair review" section names the run mode, the class, the
model the result reports and the record path, and the triage of each finding.
