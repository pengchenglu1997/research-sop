# Check the exit, execute the next actions, update the file

Job: Send a met exit to the gate, rank and execute the next one to three actions, and update the status file and its open questions.

1. **Check the exit.** If every exit criterion has [inspection] or [attestation] evidence,
   do not advance here; run `/research-sop:gate` for the exit so the phase gets its gate
   record (decision-rights A2; its verdict is computed, A5). If the user asks you to just
   advance, run the gate steps inline and still write the record.

2. **Execute the next actions.** Rank the top one to three, each with the reason (deadline
   arithmetic first: days to the deadline minus days the remaining critical path needs;
   blocking dependencies second). Every action that is an A or S item of
   `<plugin>/rules/decision-rights.md` §1 is executed in this turn, within the request's
   scope (D-SCOPE); every H item is listed in "Needs you" with its default, and the work it
   does not block goes on. If a venue deadline is under four weeks away, bias
   everything toward the critical path to submission and say what gets cut. If the next
   scheduled idea review in researcher profile §Portfolio is past (computed against the
   session date, never asserted), the idea review (`idea-review.md`) is the top action.
3. **Update the file.** Rewrite "Next 3 actions", append a dated Weekly-log entry, record
   any decisions made in this conversation in the Decision log, and, if the brief changed,
   add a Brief amendment line. Every open question gets its row as `<plugin>/rules/report.md`, "Open questions" says; an answered row
   moves to the Decision log with the answer.
