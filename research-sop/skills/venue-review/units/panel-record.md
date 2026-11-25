# The panel record and the chat report

Job: The record a panel, single reviewer or rebuttal simulation writes, its Predictions block, and the chat report.

Write to `outputs/reviews/YYYY-MM-DD_<venue>_<mode>.md`:

```
# Simulated panel: <venue>, <date>   Mode: <panel|single|rebuttal-sim>
Guidelines: <URL, fetched date> | Form: <fetched | default>
Slate: run mode <headless | in-session reviewers, memory inherited>; R1 <profile/stance/class>, R2 ..., R3 ...
<the interim line of reviewer-run-modes.md, verbatim, when the run mode is in-session>
Calibration set: <paper, DOI, full text|abstract>; ... (window: last 24 months)
Manuscript version: <file, date or hash>

## Reviewer 1
<review verbatim>
## Reviewer 2
...
## Meta-review (AC)
<decision; agreement; disagreement and the AC's read; required changes; what would change
the decision; venue fit>
## Venue bar (last 24 months)
| Axis | Calibration papers | This manuscript | Gap | Norm or free |
## Author triage (pre-filled; edit before acting)
<table>
## Predictions (for a later backtest; written before any real decision)
Decision: <on the venue's scale>   Desk risk: <none | the policy line>
| P# | Concern (one line) | Raised by | Type (response-letter.md §1) | Where in the manuscript |
```

The Predictions block holds at most six rows, taken from the top of the meta-review's
Agreement and Required changes.

The chat report follows `<plugin>/rules/report.md`, in the user's language:
its Outcome gives the decision, the agreement points and the top three required changes,
and its Record line the record path. Acting on them is the researcher's (H3, H2), reported
there and not asked mid-run.

A single reviewer keeps the same independence rules and run-mode disclosure (hard rule 1),
the same packet, and has no meta-review. Say in the output that this is one perspective and does not predict a panel
outcome.
