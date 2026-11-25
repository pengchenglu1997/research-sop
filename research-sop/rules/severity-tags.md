# Tags and severity: one grading currency

Defined here once. The SOP, every gate row, every audit, review and retro, and every skill use
these words as defined here; no other file defines them.

**Tags.** [inspection] verified from an artifact in the project, path noted; [attestation]
a procedure was run and its scope is stated; [user-attest] only the researcher can
confirm. The user's word that something was done is [user-attest], never [attestation].
"Probably done" stays unticked. A gate row marked [advisory] is explained in
`<plugin>/rules/gates/common.md` §1.

**Severity.** CRITICAL: the gate cannot pass (a wrong or unsupported finding, a breach of a
hard rule, a defect that would cost the submission or a month). MAJOR: becomes a condition
on the next gate; typically days of work. MINOR: noted; typically hours. Effort is a
guide, never the definition: a module whose work runs on a longer clock (the idea audit,
`<plugin>/rules/idea-audit.md` §3) keeps its own effort bands under these consequences. The verdict matches the counts, any
CRITICAL forbids PASS or "ready", and nothing is CRITICAL for taste.
