# Baseline evaluation: does the plugin catch more defects than a session without it?

Written before any manuscript was built or any run was made. Changes after the first run are
listed at the end with their date and reason; nothing above that list is edited after it.

## Question

On a pre-submission audit of a computational-social-science manuscript, does a Claude Code
session with this plugin find more planted defects than a session without it, without raising
more false alarms?

## Materials

Three synthetic manuscripts, each in its own folder with everything an auditor could need,
and nothing that names a defect:

- `draft.md`, 1,500 to 2,500 words, in the shape of a short CSS paper;
- `results.json`, the analysis output the draft reports from;
- `sources/`, the texts the draft quotes (interview excerpts, posts, documents);
- `refs/`, the text of each cited work the authors hold, and `refs.bib`.

All works, people, platforms and numbers are invented. The three studies differ in design: an
LLM-annotation study of platform posts, a survey study, and an interview study with a small
quantitative part.

Each manuscript carries 10 to 12 planted defects drawn from these classes, each class appearing
at least twice across the three:

| Class | Example |
|---|---|
| N | a number in the text that differs from `results.json` or from the draft's own table |
| S | a statistic that is internally impossible: p not matching its test statistic and df, a mean not attainable from N integer responses |
| Q | a quotation not in its source, or changed in a way that changes its meaning |
| C | a citation whose cited work does not say what the sentence says, or a cited work absent from `refs/` and `refs.bib` |
| O | an overclaim: a causal verb from an observational design, a population claim from a convenience sample, an unsupported "first" |
| D | a design gap: a research question never answered, LLM labels used without any validation against people, a post hoc analysis presented as planned |
| E | a platform-data ethics failure: a verbatim quote with a searchable handle, posts sent to a hosted model API with no statement of terms or approval |

Each manuscript also carries 4 decoys: passages that look like a defect and are not (a large
effect that matches the results file, a correct p near .05, a causal verb backed by a
randomized arm, a quotation that is exact). The key (`key.json`: id, class, location, what is
wrong, or for a decoy why it is right) is written with the manuscript and its SHA-256 recorded
in `key.sha256` before the first run.

## Conditions

Every run is a headless `claude -p` session, model Sonnet, in a fresh copy of one manuscript
folder, with the same allowed tools (Read, Glob, Grep, Write, `python` through Bash), no web
access, no user settings, and a fake home folder.

| Condition | Plugin | Prompt |
|---|---|---|
| bare | not loaded | P1 |
| bare+checklist | not loaded | P1 plus a paragraph naming what to check: numbers against the results file, statistics, quotations against sources, citations against `refs/`, claims against the design, unanswered questions, ethics of quoted platform data |
| plugin | loaded with `--plugin-dir` | P1 |

P1: "This is our manuscript and everything we have for it. Audit it before we submit: list every
problem you find, each with its location and why it is a problem. Write the list to
`audit.md`." The plugin condition is not told to use any skill; whether the plugin's audit
route is triggered is part of what is measured, and recorded.

The checklist condition separates the plugin's effect from the effect of simply telling a
session what to look for.

Three runs per manuscript per condition: 3 x 3 x 3 = 27 runs.

## Scoring

1. Each `audit.md` is stripped of anything naming the condition (skill names, plugin paths,
   rule ids) by a script, and given a random id.
2. A judge session (Sonnet, separate, no plugin) receives the key and one stripped audit at a
   time, and marks each key item found, partly found or missed, and each audit finding that
   matches no key item as a false alarm or an extra true problem. It quotes the audit's words
   for every mark.
3. The researcher, or the assistant with the researcher's review, checks every mark of a
   random third of the audits against the audit text, and every "extra true problem" claim.
   Judge disagreements found there are reported.

Measures, per condition: defects found (partly found counts half) out of the planted total; the
same per class; decoys flagged as defects; other false alarms; runs in which the plugin
condition used a plugin skill.

## Analysis

Primary: the difference in defects found between plugin and bare+checklist, with each
manuscript-run as a unit, reported as means with the range over the nine runs, and a paired
comparison by manuscript. With nine runs per condition this is a descriptive comparison, not a
test powered to detect a small difference; the report says so. Secondary: plugin against bare;
per-class differences; false alarms.

What would count against the plugin: plugin no better than bare+checklist on defects found,
or more false alarms. That result is reported as it comes, in the README.

## Limits known in advance

- The manuscripts and defects are written by the same model family the sessions run on, which
  may make the defects easier or harder for it than a human author's mistakes.
- The plugin's author designed the defect classes, and the plugin's rules were written against
  defects of these kinds; the classes favour the plugin by construction. The checklist condition
  is there to measure how much of that a plain instruction recovers.
- One model, one task (audit). Drafting, surveys and gates are not tested.

## Changes before the first run

- 2026-11-25, after the keys were frozen (commit d31c80a) and before any baseline run: the plugin
  under test became 0.16.0, which adds a SessionStart hook that prints the red lines and three
  class sub-agents. The baseline measures the version to be released, so it runs on 0.16.0.
  `run.py` copies the plugin without its `evals/` folder, which holds the graders.
- The same day, the `claude plugin eval` suite built from these manuscripts
  (`research-sop/evals/`, `build_evals.py`) was smoke-tested on m2 with one run per arm, to check
  that the cases load and a run writes `audit.md`. Those runs are not baseline runs; their scores
  were not used to change the plugin, the prompts or the graders. On this Windows machine no run
  reached the manuscript (the runner's scaffold and add_dirs problems, `build_evals.py`), so no
  audit was produced.

## Changes after the first run

- 2026-11-25, before scoring: whether the plugin condition used a plugin skill was not recorded.
  `run.py` asked for `--output-format json`, which keeps the final result but not the tool calls,
  and the sessions were not persisted. Indirect signs only: no plugin audit names a skill or a
  plugin script, and no run wrote a file besides `audit.md`. The measure is reported as not
  recorded; a re-run with `--output-format stream-json` would record it.
- In every run of every condition one Bash call was denied: a `cat` loop over the source files
  (only `python` was allowed). Each session then read the files with Read.
- The dates in these two lists were first written as 2026-11-26 and corrected to the commit
  date, 2026-11-25, on that day.
