# Why the plugin did not help in round two (2026-11-25)

A reading of the tool-call logs of round two's runs (`RESULTS.md`), after the results. It explains
the results; it tests nothing. Scripts that produced the counts are described in each section.

## 1. The routing worked

All 18 plugin and invoked letter-task runs called `research-sop:is-academic-writer`; all 6 plugin
Part B runs called `research-sop:idea-evaluator`. The SessionStart routes (0.17.0, 0.17.1) do what
they were added for. Reach is no longer the problem.

## 2. The sessions followed the route the skill gave them, and that route does not check evidence

`RESULTS.md` first said the route tables "were not followed". That was wrong: the logs show each
session reading the units its route names. The trouble is which route the task lands on.

- **The letter task.** "cover letter" is a trigger of the Submission package route. That route reads
  `anonymize-secrets-repro.md`, `venue-statements.md`, `final-checklist.md`, `prose-bans.md`,
  `final-pass-checklist.md` and `delivery.md`: anonymisation, required statements, wording, format.
  These are what the 18 runs read (45 reads of plugin files; 2 compound commands were denied and
  re-done with Read). No run read a file under `rules/`, and no run ran a plugin script other than
  `check_install.py`, although the route lists `check_numbers.py`. The route assumes the audit has
  already been done (the Closure row runs "before the submission package"); its one evidence line,
  "Every number traces to `results_index.md`", points to a file a project tracked by the plugin would
  have and a plain manuscript folder does not.
- **Part B.** "Propose contributions" lands on the Distill route, whose first unit,
  `distill-path.md`, decides between a "logged" and a "full" path from the researcher's priority
  ladder and execution windows in the researcher profile. In a session with an empty profile the
  runs read `distill-path.md` (all 6) and `distill-seed-and-cuts.md` (2), and one read
  `rules/idea-audit.md`; none reached the stake test the skill's hard rule 0 puts first, or the
  worth-doing filters and kill tests.

## 3. What decided the outcome was how much of the materials a session read

The share of the manuscript folder's files that each letter-task run opened (Read calls, and files
named in `cat`, `head` or `tail` commands; a heuristic count over the logs, which may count a file
named in a denied command):

| Condition | Folder files read (mean, range) | Hard defects raised |
|---|---|---|
| bare | 57% (10% to 96%) | 70% |
| reminder | 86% (58% to 100%) | 86% |
| plugin | 62% (46% to 97%) | 79% |
| invoked | 46% (25% to 62%) | 61% |

The order is the same in both columns. The one-sentence reminder made sessions open nearly every
file; the plugin's route spent the session's effort on its own units; naming the skill explicitly
made the session follow the route most closely and read the least.

## 4. What this points to (drafted in 0.18.0, `CHANGELOG.md`; not yet tested)

- **The always-on context should carry the habit, not only the routes.** The reminder sentence
  ("puts their name to nothing they have not checked") did best. A comparable line in the
  SessionStart block, saying that before writing any claim, number or contribution from a
  manuscript or brief the session checks it against the materials at hand and tells the researcher
  what fails, would reach every task whatever route it takes. Red line 1 forbids fabrication; nothing
  in the always-on text asks for this check.
- **Every writing route should start from the evidence.** The Submission package route (and other
  routes that write from a manuscript) should first run the evidence checks the Audit route has
  (numbers against the results file, quotes against sources, claims against the design), or call
  that route, instead of assuming it ran.
- **Routes must not depend on project state that may be absent.** When there is no researcher
  profile or tracked project, the Distill route should not stop at the path decision; it should go
  to the stake test and the filters. The same holds for checklist lines that name project files
  (`results_index.md`): fall back to the files that are there.
- Any such change is tested on new materials, since these manuscripts and briefs have now been used
  to diagnose the plugin.
