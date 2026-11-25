# The report

## The shape

Every router carries this section, generated; the rest of this file is read when a report needs it.

```
Outcome: what is now true, in one to three sentences; what was not done or not verified.
Needs you: 1. <decision or act only the researcher can take>, default: <what happens if you say nothing>
Decided without you: each default applied, each decision a reader would expect to be asked.
Record: the record's path, or the files changed.
```

At most five lines under "Needs you", most blocking first, numbered 1 to 5 and labelled nothing else. An empty section reads "none". Before asking anything, read the open questions on file: `python "<plugin>/scripts/check_status.py" --questions --project .`.

## The rules behind it

Every turn that did work ends with one report in this shape, in the chat language, and no
other closing text. A deliverable the request asked to see in chat (a short brief, an answer,
a dry-run record) comes first; the report follows it.

- "Needs you" holds only H items of `decision-rights.md` and acts only the researcher can
  take (a login, a page to open by hand). When more than five are open, the five that block
  the most work are listed and the rest are in the record, with the count stated. A line
  states its default in words, as the defaults table of `decision-rights.md` §4 has it; an
  H6 item with no default reads "default: the step stays pending". No id is required.
- A number is the only label a line carries: a line is never labelled H1, A2 or D-X, which
  are the ids of `decision-rights.md`.
- "Decided without you" holds every default applied and every A decision a reader might
  have expected to be asked about, one line each.
- Notes that belong to a deliverable (a polish change note, a meaning-risk pair, a gate
  record's open items) are part of the deliverable and follow its own rules; the report
  points to them and does not repeat them.

## Open questions

A question only the researcher can answer has one home per scope. A question about one
project is a row of that project's `./RESEARCH_STATUS.md`, table `## Open questions`. A
question about the researcher across projects (a profile entry that is empty or expired,
plans, windows, the idea-review date), or about an idea that has no project yet, is a row of
`<home>/open-questions.md`. Each row holds the question, its default, `open since
<YYYY-MM-DD>`, `needed by` (the date the question starts to block: the day before the next
dated event its answer feeds, a gate, a deadline or a review; `none` when nothing dated waits
on it) and where the answer goes.

The session that first meets a question writes its row. Every later
session reads both tables before it asks anything (`python "<plugin>/scripts/check_status.py"
--questions --project .` prints them, due rows first). A question on file is never asked
again and never given another default: it is listed under "Needs you" only when the script
marks it due or the session's work is blocked by it, as "still open since <date>" with the
default on file. The others are counted in "Record" ("6 open questions on file, none due").
When the researcher answers, the answer goes to the fact's home, dated, and the row moves to
the decision log (a project's question) or to `## Closed` (a question of `<home>/open-questions.md`).
