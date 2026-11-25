# Venue calibration workflows

Three scripts for the Workflow tool that run the full calibration study of
`<plugin>/skills/venue-review/units/calibration-study.md`. Every venue, project and
researcher fact comes from the args or from the profile files the args name. The scripts
hold no project path, paper key, venue number or research argument.

| Script | Study step | Inputs |
|---|---|---|
| `writing-calibration.js` | steps 2–5, writing pass | own drafts optional |
| `design-topic-calibration.js` | steps 2–5, topic-and-design pass | may run alone: `own: []`, no digest |
| `verify-amendments.js` | step 6, amendment check | the applied amendments and their backups; again with `recheck` after its findings are fixed |

## Runtime

- **The Workflow tool of Claude Code.** Load the `workflow-authoring` skill first; it
  documents the script API, resume and the concurrency cap.
- Call `Workflow({scriptPath: "<absolute path of the script>", args: <args object>})`.
  Read your args JSON file and pass its content as a JSON object, not as a string.
  `scriptPath` is the expansion of `<plugin>/skills/venue-review/workflows/<script>` on the
  machine.
- **Workers.** Each call kind (reader, quote check, synthesizer, checker, critic) runs in
  the worker class that `<plugin>/rules/workers.json` names for it under `workflows`, on that
  class's model (`<plugin>/rules/workers.md`). The normal way to run is to read
  `<plugin>/rules/workers.json` and pass its parsed content as `args.workers`, beside the
  args from your file. Without it a script uses the copy of the table it carries between
  its `workers:begin` and `workers:end` comments (a kit test keeps the copy equal to the
  file) and logs that it did. `models` overrides a call kind. A call kind whose model
  resolves to nothing, or to a model in `forbidden_models`, stops the run with an error;
  every call names its model (`<plugin>/rules/workers.md` rule 2). Every dry-run prompt lists its class and model, and
  `derived.workers` lists them per call kind with where each came from.
- In the example args, `<research-home>` stands for the research-home path (the `home:` line of `check_install.py`)
  (`<home>` in the prose) and `<plugin>` for this skill's plugin root, `${CLAUDE_PLUGIN_ROOT}`;
  `<kit>` is the kit checkout (the `kit:` line of `check_install.py`), where amended rule files are
  edited. Replace them with real paths before a real run.
- **A study's object is named in its args, never in the scripts.** A calibration measures and
  may amend other skills' rule files (the writing rules, the idea-evaluation filters). Those
  files are the study's object, so they are named only in the study's args (`lens_files`,
  `aspects[].skill_files`, the amended files of an amendment check) and in the example args;
  the scripts name no file of another skill, and this is the one place where venue-review
  names another skill's units.
- **Dry-run first.** With `"dry_run": true` a script calls no agent and returns
  `{dry_run, derived, schemas, prompts}`: every prompt in run order with its label, phase,
  schema name, class and model, and placeholders such as `<READER CARDS: ...>` where a later stage
  receives an earlier stage's output. Check `derived` (paper count, thresholds per aspect,
  own columns, targets), then run again with `"dry_run": false`.
- Paths in the args may be absolute, project-relative (agents start in the project
  directory) or `~/.claude/...`. Use forward slashes; the scripts convert backslashes in
  path fields. When agents cannot expand `~`, pass `plugin_root` as an absolute path.
- **Quote checks inside the run.** After each reader, after each synthesizer and after
  each checker that repaired or added a quote, a `fetch`-class agent writes the quotes the
  script collected (`verify_quotes.py --quotes` format) under `<out_dir>/quote-checks/`,
  runs `python "<plugin>/scripts/verify_quotes.py"` on them against the papers' `txt` files
  (and the own texts) and copies the result rows; it judges nothing. The script compares the
  rows with the quotes it sent: a missing or changed row, or a failed run, marks that whole
  check `unchecked`. The synthesizer and the critic see each card quote's level; the checker
  reads only the rows the script flagged (NOT_FOUND; WINDOW, the weakest match; PARTS with
  bracketed text the source lacks; every quote of an `unchecked` check) besides its norm-count
  and constraint checks. Quotes still flagged after verification are listed in
  `quote_checks.still_flagged` and in the run's log.
- The agents only read (the quote checkers also write their files under `out_dir`), and "only read" bounds what the prompts allow, not what the agents
  already know. A sub-agent spawned from a project session inherits that project's
  CLAUDE.md and auto-memory, so a reader, synthesizer, checker or critic may carry the
  project's recorded conclusions into the study. The prompts forbid editing files and
  searching the web. Record the run mode in the study folder next to the args, adapting
  the line of `<plugin>/skills/venue-review/units/reviewer-run-modes.md` to a study:
  `in-session agents, memory inherited` for a Workflow or sub-agent run from inside the project (the
  only way the Workflow tool runs), `headless` only when each prompt ran as its own
  `claude -p` process from a temporary directory outside every project and outside the
  home directory, with the flags of reviewer-run-modes.md. Save the returned
  JSON yourself. An interrupted run resumes with the Workflow tool's `resumeFromRunId`.

## Run order

1. Fetch the venue's CFP and author kit and write a fetch note (URL, date, the quoted
   lines) in the project, e.g. `outputs/reviews/<venue>-calibration-<date>/`.
2. Extract the text of every calibration paper into `Reference/.text/<stem>.txt` through
   the intake step of `<plugin>/rules/reference-library.md` §2 (PyMuPDF for a PDF; for an essay
   published as a web page, the saved page's visible text under the same stem, headings
   kept as `#` lines). These files are the `papers[].txt` of step 5 and the texts step 4
   measures; `calib_measure.py --dump-text DIR` writes the measured text of a PDF when none
   exists yet, and `find_calibration.py` reports which candidates still lack one.
3. `python <plugin>/scripts/own_text.py` builds clean text for each own
   draft (skip when there is none; `--help` lists the arguments).
4. `python <plugin>/scripts/calib_measure.py` measures the calibration
   texts (a PDF, or a text-only manifest entry for a web-page essay, with `--marks` where
   headings are not detected; calibration-study.md step 1) and any own draft (built PDF,
   or clean text with `--marks`); its JSON is
   `metrics_file`. It prints and files (`dropped`) what its prose filter left out, never
   silently, and records its tool and `textsplit.SPLITTER_VERSION` strings: the study
   folder files the block under that splitter string, and the venue profile carries one
   value column per splitter version, the running splitter first. With `--budget`, the
   ceilings compare only when the budget's `ceilings.splitter` equals the running version
   ("not comparable" otherwise), and a placeholder or prose ceiling is INVALID with exit 2.
   No workflow writes a ceilings block; the profile's column is copied by hand into the
   project's budget file with its splitter string
   (`<plugin>/shared/budget-file.md`).
5. `writing-calibration.js`.
6. `python <plugin>/scripts/digest_result.py` turns the result JSON into
   a digest; `--exclude-own` makes the copy for the study folder.
7. `design-topic-calibration.js`, with `digest` set to the full digest from step 6.
8. Write the venue profile values without asking (each parameter key from the study output
   that fills it, calibration-record.md; `<plugin>/rules/decision-rights.md`
   D-PROFILEVALUE). Draft the skill amendments the study proposes and list them for one
   approval of the set (decision-rights H8, D-AMEND); once approved, write the
   approved-amendments file (below), back up each target file, apply, then run
   `verify-amendments.js` with `amendments` naming that file. Fix what it finds and run it
   again with `recheck`. The quote checks inside the passes (Runtime, quote checks) are a
   pre-filter, not the levels a profile line rests on: before any profile line is written,
   the session re-runs the check on the saved result (the command is in the router's
   Calibrate a venue row), and a quote this re-check does not rate FOUND
   or LOOSE is settled by a `judge`-class reader against the text, whatever
   `quote_checks.still_flagged` says.

At Phase 0, before any draft or writing pass: steps 1, 2 and 4 (calibration papers only),
then step 7 alone with `own: []` (or the research brief and distillation block as `own`
entries) and no `digest`.

## Args

### writing-calibration.js and design-topic-calibration.js

| Field | Required | Meaning |
|---|---|---|
| `dry_run` | no | `true` returns prompts and schemas without calling agents |
| `venue.name` | yes | short name as reviewers use it (e.g. `CHI`) |
| `venue.long_name` | no | full name, shown after the short name in the reader prompt |
| `venue.cfp_url`, `venue.fetched` | yes | where and when the CFP text was fetched |
| `venue.cfp_text` | yes | quoted CFP clauses: format and length rules for the writing pass; scope, desk-reject and policy clauses for the topic-and-design pass |
| `venue.profile` | no | venue profile path; default `<home_root>/venues/<name>.md` (set it when the name carries a year); required when `home_root` is not given |
| `out_dir` | yes | the study folder, e.g. `outputs/reviews/<venue>-calibration-<date>`; the quote checks write `quote-checks/<check>.quotes.json` and `.result.json` there |
| `papers[]` | yes | calibration papers: `key`, `txt` (full text), optional `pdf`, `note` (shown to its reader), `metrics` (a measured-summary line), `excluded_axes` |
| `papers[].excluded_axes` | no | an aspect key leaves the paper out of that aspect; any other string names an axis on which the synthesizer leaves it out |
| `own[]` | no | 0..n own drafts or design documents: `key`, `text` (clean text), optional `title`, `note` (e.g. status), `abstract` (writing pass; if absent the reader takes it from `text`), `design_sections` (topic-and-design pass) |
| `aspects[]` | yes | `key`, `title`, `scope`, `skill_files` (list or one string); the aspects of calibration-study.md step 3 |
| `lens_files` | yes | writing pass: the rule files every reader reads before its paper, the writing rules the study measures; topic-and-design pass: the rule files a synthesizer applies; an aspect without `skill_files` falls back to them |
| `metrics_file`, `metrics_text` | no | writing pass: the measurement JSON from step 4, and an optional summary line |
| `diagnosis` | no | writing pass: `{file, note}`, a readability diagnosis of the own drafts |
| `context` | no | topic-and-design pass: `{researcher_file, project_profile_file}` |
| `digest` | no | topic-and-design pass: the writing-pass digest |
| `repo_root` | no | topic-and-design pass: a folder agents may Glob and Grep, read-only, for plan files; the search stays inside it (`<plugin>/rules/behaviour-rules.md` rule 8) |
| `plugin_root` | yes on a marketplace install | the plugin folder (the `plugin:` line of `check_install.py`); the default, `~/.claude/research-kit/research-sop`, exists only with the maintainer's install; skills are read from `<plugin_root>/skills/<skill>/`, the SOP units from `<plugin_root>/rules/sop/`, the scripts from `<plugin_root>/scripts/` |
| `home_root` | when `venue.profile` is not given | the research-home path (the `home:` line of `check_install.py`); the venue profile default is `<home_root>/venues/<name>.md` |
| `workers` | no (pass it) | the parsed content of `<plugin>/rules/workers.json`; call kinds `read` (`extract`), `quotes` (`fetch`), `synth`, `verify`, `critic` (`judge`) as the file states them |
| `models` | no | `{<call kind>: <model>}`; overrides a call kind's class default from `<plugin>/rules/workers.json`. A forbidden model is refused |

### verify-amendments.js

| Field | Required | Meaning |
|---|---|---|
| `venue` | yes | `name`, `fetched`; optional `cfp_url`, `fetch_note` (the source for venue facts), `profile` (default `<home_root>/venues/<name>.md`; give `profile` or `home_root`) |
| `plugin_root`, `home_root` | no | as above |
| `amendments` | yes | the approved-amendments file (format below); the checkers count its rows |
| `files[]` | yes | every amended file as `{path, backup}`; `backup: null` marks a new file |
| `related[]` | no | further files the consistency checker reads whole |
| `report`, `digest` | no | the study report and the verified digest, for the numbers check |
| `n_papers` | no | number of calibration papers, for the context line |
| `own[]` | no | `{key}` of the own papers whose claims the numbers check compares with the report |
| `check_notes` | no | `{fidelity, consistency, numbers}`: run-specific points appended to each check |
| `recheck` | no | `{findings, deviations, notes: {resolution, consistency}}`: switches to the recheck after fixes (resolution audit and a fresh consistency sweep) |
| `workers` | no (pass it) | the parsed content of `<plugin>/rules/workers.json`; call kinds `fidelity`, `consistency`, `resolution`, `sweep` (`judge`) and `numbers` (`extract`: a mechanical check against a written rule) |
| `models` | no | `{<call kind>: <model>}`; overrides a call kind's class default from `<plugin>/rules/workers.json`. A forbidden model is refused |

### The approved-amendments file

`verify-amendments.js` counts the entries of this file and checks each against the diff, so
the file exists before the workflow runs. The session writes it, at
`outputs/reviews/<venue>-calibration-<date>/amendments-approved.md`, after the one approval
of the set (decision-rights H8, D-AMEND) and before any target file is edited
(calibration-record.md). It holds a one-line provenance (the study folder, the digest its evidence lines
cite, the date) and one table, one row per approved amendment:

```
| # | Source (aspect, item) | Target (file, section) | Final wording | Evidence | Disposition |
```

- *Source*: the aspect and the `skill_amendments` entry it came from, as the digest prints
  them (e.g. `methods #2`).
- *Target*: the file and the section or move the text goes into (a rule file is the
  source under `<kit>/research-sop/`, never the `<plugin>` copy); a number that holds
  only at this venue targets the venue profile in `<home>/venues/`.
- *Final wording*: the text as it will stand in the file after the edit, in full; for a
  text longer than a few sentences, a label such as `text 7` naming a fenced block under
  the table.
- *Evidence*: the verified digest line the rule rests on (aspect, norm id, count n/N) or
  the fetched clause (page, fetch date); never a count the checkers demoted.
- *Disposition*: `accept`; `accept, merged` (which entries); `accept, modified` (what
  changed and why); or `to profile`.

Rejected amendments and ones already present in the files go in a second list under the
table, not in it, so the count the checkers read is the count of approved texts. A review
record that holds a dispositions table with these columns (a retro's landing record) serves
as this file when `amendments` names it and `check_notes.fidelity` names the table's
section.

### Derived by the scripts

- **Norm threshold**, per aspect: m is the number of papers not excluded from it, and a
  norm needs at least two-thirds of m, rounded down (`Math.floor(2*m/3)`: 9→6, 8→5, 7→4,
  6→4). On an axis named in a paper's `excluded_axes`, the same formula applies to the
  papers that remain. Fewer than six papers triggers a log line, since calibration-study.md asks for six to nine.
- **Own columns**: each bar table has one column `own_<key>` per own entry (characters
  outside `[A-Za-z0-9_]` become `_`) and none when `own` is empty.
- **Targets**: in the writing pass, the enum is the own keys plus `both` (two drafts) or
  `all` (three or more), or `general` when there is no draft. In the topic-and-design pass,
  a target is an own key, a paper or project named in the profiles, or `general`.

### Facts never put in the args

The spine, the methodological commitments that the over-engineering check must not flag,
the priority ladder, the pipeline projects and the next idea review are read by the agents
from researcher profile §Spine, §Methodological commitments, §Portfolio and §Own papers,
and from the project profile (fields `papers`, `lines`, `spine_fit`, `commitments_applied`,
`priority_rank`). A section or field a run needs that no file holds follows
`<plugin>/rules/decision-rights.md` §3 with its default (D-SPINE for the spine or the lines,
D-LADDER for the priority ladder, D-LOGGEDPATH for the next idea review, D-PROFILEFIELD for
any other project-profile field). Without `context`, no spine or protected commitment applies, and
pivot-level items are still only flagged.

Own-paper text enters by path. An inline `abstract` is allowed for a run, but the copy of
the args saved in the study folder drops it (calibration-record.md).

## Outputs

- `writing-calibration.js`: `{cards, missing, quote_checks, aspects: [{aspect, title, synth, verified}], critic, derived}`.
  `quote_checks` holds `cards`, `syntheses` and `verified` (per paper or aspect: status,
  counts per level, the level of each quote, the flagged rows, the files and the command)
  and `still_flagged`.
- `design-topic-calibration.js`: the same keys; each verified aspect also has
  `recommendations` and `pipeline`, and the critic has `pivot_flags`.
- `verify-amendments.js`: `{fidelity, consistency, numbers, derived}`, or with `recheck`
  `{resolution, consistency, derived}`.

Save each result JSON in the project (`outputs/reviews/<venue>-calibration-<date>/`) with
the args used. What travels with the venue profile is listed in calibration-study.md
step 6.

A pass costs one reader and one quote check per paper, a synthesizer, a quote check and a
checker per aspect, a final quote check per aspect whose checker changed a quote, and one
critic; the amendment check costs three agents and the recheck two.

## Without the Workflow tool

The same prompts run as sequential sub-agents:

1. Get the prompts from a dry run. Without the Workflow tool, node prints them (save as
   `dry-run.mjs` in a scratch folder):

   ```js
   // node dry-run.mjs <script.js> <args.json> <plugin>/rules/workers.json  ->  {dry_run, derived, schemas, prompts}
   import { readFileSync } from 'node:fs'
   const [script, argsFile, workersFile] = process.argv.slice(2)
   const body = readFileSync(script, 'utf8').replace(/^export const meta/m, 'const meta')
   const workers = JSON.parse(readFileSync(workersFile, 'utf8'))
   const args = { ...JSON.parse(readFileSync(argsFile, 'utf8')), workers, dry_run: true }
   const stop = () => { throw new Error('agent() called in a dry run') }
   const Fn = Object.getPrototypeOf(async function () {}).constructor
   const run = new Fn('args', 'agent', 'parallel', 'pipeline', 'phase', 'log', body)
   console.log(JSON.stringify(await run(args, stop, stop, stop, () => {}, () => {}), null, 1))
   ```

2. Run each prompt in a new sub-agent (separate from the others, not fresh with respect to
   the project's memory; see Runtime), on the model the prompt lists, in the order given:
   every `read:*` prompt, each followed by its `quotes:*` check; then, per aspect,
   `synth:<key>`, `quotes:synth:<key>`, `verify:<key>` and, when the checker changed a
   quote, `quotes:final:<key>`; then `critic`. A `quotes:*` placeholder is the list of
   `{id, key, quote}` taken from the previous output (every `quote`, `*_quote` and
   `*_quotes` field; ids name the field's path), and a checker's placeholder is that
   check's levels and flagged rows. Ask each sub-agent to return only JSON that matches
   `schemas[<schema>]`, and check it against the schema before the next stage.
3. Assemble the output object listed above, with `missing` naming any paper whose reader
   failed.

## Examples

- `*.args.example.json`: a fictional CHI project with two papers, no own draft and no
  digest. Its CFP text is a placeholder. Use it for dry runs and the kit's workflow tests.
- Args records of real runs are kept in `<home>/records/workflow-args/venue-review/`.

