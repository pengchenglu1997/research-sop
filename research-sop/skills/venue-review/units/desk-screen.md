# Desk screen

Job: The editor's first screen: scope, track, format and obvious fatal flaws, stopping at the first fatal one, and the desk verdict.

The editor's or AC's first screen, which decides whether a submission reaches reviewers at
all. Fetch the venue's scope statement, track list, exclusion or desk-reject policy, and
format requirements from the current cycle. Fetching and returning the pages' fields is the
`fetch` class's job (`<plugin>/rules/workers.md`): the session fetches them itself, or starts
one worker on that class's model, never a worker with no model named. Then check, in this
order, stopping at the first fatal one:

- **Scope**: does this contribution type appear in the venue's recent output, and does any
  stated exclusion bite? Quote the policy line.
- **Track**: is it submitted to the right track, and would the editor move it?
- **Format**: template, length against the author kit's limit, anonymization, required
  statements. Run `python <plugin>/scripts/scan_submission.py`
  for anonymization leaks.
- **Obvious fatal flaws** a screener sees in ten minutes: no stated contribution, results
  that do not answer the RQs, a claim the design cannot support, missing ethics statement
  where the venue requires one.

Output: `DESK PASS` / `DESK PASS WITH FIXES` / `LIKELY DESK REJECT`, each finding with the
policy line quoted, and for a likely reject the two or three venues where it would pass
(for a fuller search, invoke `idea-evaluator` for its venue fit).
Under 400 words.
