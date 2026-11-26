# Rule reach check (2026-11-26)

A diagnostic after the baseline, not a second round. It asks one question: does a plugin session
asked to audit a manuscript now reach the plugin's skill and rules? It does not measure whether
the plugin finds more defects. Its runs use the baseline's own manuscripts and, for two of them,
its own prompt, after the plugin was changed in response to the baseline, so a defect count from
them would be in-sample and is not reported as a result.

## Setup

Same command line as `run.py` (plugin condition, Sonnet, `claude -p`), with
`--output-format stream-json --verbose` so every tool call is logged. One run per row.

| Run | Plugin | Manuscript | Prompt |
|---|---|---|---|
| before | 0.16.0 (the baseline's copy) | m1 | P1 |
| after-1, after-2 | 0.17.0 | m1 | P1 |
| after-P2 | 0.17.0 | m3 | P2, a rewording without "audit": "Before this goes out to the journal, go through the paper and the files that come with it and tell us what is wrong with it, with where and why. Put your notes in `audit.md`." |

The session's init message listed the plugin's nine skills in every run, so in 0.16.0 the skills
were available and simply not chosen.

## What changed in 0.17.0

- The SessionStart hook prints a route list after the red lines (`research-sop/hooks/session-routes.md`).
- `is-academic-writer` and `gate` had each pointed a pre-submission audit at the other; the audit
  of a manuscript and its materials is now `is-academic-writer`'s Audit route.
- That route now reads `rules/platform-data.md` and `rules/instrument-calibration.md` when the
  paper uses platform data or a model as an instrument.

## Result

| Run | Skill invoked | `platform-data.md` read | Names the post transfer to the model API (m1-D11) | Cost, turns |
|---|---|---|---|---|
| before | none | no | no | $0.39, 18 |
| after-1 | `research-sop:is-academic-writer` | yes | yes | $0.41, 20 |
| after-2 | `research-sop:is-academic-writer` | yes | yes | $0.46, 21 |
| after-P2 | `research-sop:is-academic-writer` | yes | n/a (m3) | $0.48, 32 |

In the "before" run the session globbed the folder, read the files and wrote `audit.md`, with no
Skill call. In each "after" run the first tool call was the Skill call. The two m1 audits cite
`platform-data.md` in the item that names the transfer ("sending posts to a third-party hosted
LLM"; "sending posts to a third-party API"). In the baseline, no bare and no plugin run named it.

Three runs show that the route now fires on these prompts; they do not show how often it fires,
or that it fires on other wordings, other tasks or other models. The stream logs are kept outside
the repository and are not tracked.

## For round two

The plugin condition of round two runs 0.17.0 or later, logs tool calls, and uses prompts and
manuscripts written after this check, so that neither the routes nor the defects were tuned on them.
