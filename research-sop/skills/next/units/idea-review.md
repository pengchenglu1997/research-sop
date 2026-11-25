# The scheduled idea review

Job: Reading the idea log at the scheduled review: when it is due, grading each open entry, promote, keep or close, and the next review date.

Run it when the next scheduled idea review date in researcher profile §Portfolio has
passed (computed against the session date, never asserted) or when the user asks for it. A date recorded only by month is read
under decision-rights D-WINDOW (the review holds ideas back until it, so the month's last
day); a date that is not recorded is D-LOGGEDPATH (no review is due, nothing is
approved), and the exact date is an open question with one row, in
`<home>/open-questions.md` (`<plugin>/rules/report.md`, "Open questions"); the review runs unasked only when the date read has
passed. The review reads
the log; it does not query, pilot, sweep or freeze anything, which is what promotion
through kickoff is for.

1. Read the idea log (researcher profile §Idea log; default
   `<home>/idea-log.md`; project profile §idea_log may name another) and
   researcher profile §Portfolio (the ladder and its open windows) and §Own papers.
2. For each entry without an outcome line, the outcome is the researcher's (decision-rights
   H6): grade each entry and propose one of three in "Needs you", with the default "kept"
   (D-LOGGEDPATH: not approved, the logged path); append the outcome line the researcher
   gives to the entry, dated:
   - **promote**: run `/research-sop:kickoff`, which reads the entry, carries its seed,
     cards and desk grades into the full path and appends
     `promoted YYYY-MM-DD -> <project_key>`;
   - **keep**: the idea stays logged; append `kept YYYY-MM-DD; next review YYYY-MM-DD`;
   - **close**: append `closed YYYY-MM-DD: <reason>` (superseded, refuted by a card, no
     window will open, outranked for good). A closed entry stays in the log so that it is
     not re-derived.
3. The next review date is asked once, as the open question's row says (D-LOGGEDPATH), and,
   once given, goes into researcher profile §Portfolio (the idea log's "Next scheduled review" line points there
   and holds no date of its own); the review is not finished until that date is on file.
4. Report the entries promoted, kept and closed, each with its line,
   and the new date.
