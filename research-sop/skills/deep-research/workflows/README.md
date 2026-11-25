# Tech-inspiration workflow

One script for the Workflow tool, `tech-inspiration.js`, runs the tech-inspiration mode of
`deep-research` (procedure: `<plugin>/skills/deep-research/units/tech-inspiration-setup.md`,
`tech-inspiration-agent-rules.md`, `tech-inspiration-reading.md` and
`tech-inspiration-outputs.md` in the same folder; stream templates: `<plugin>/skills/deep-research/units/tech-inspiration-streams.md`).
Every project and researcher fact comes from the args or from the profile files the args
name. The script holds no project path, paper key, venue number or research argument, and
no agent input is ever sliced: earlier stages are read by path.

The script has three modes, run as three separate invocations because the download list
waits for one approval between the first two (`<plugin>/rules/decision-rights.md` H7,
D-DOWNLOAD) and the session writes files between all three:

| Mode | Stages | Returns |
|---|---|---|
| `discover` | Discover → Verify → Select → Gap-fill → Finalize | the de-duplicated pool with status counts, the per-stream search-budget table, both selections, the download list inside `selection_final.core` |
| `read` | Read → Quotes | the lesson cards with `quote_status` merged, the card index, status counts, unsupported lesson ids |
| `synthesize` | Synthesize → Report → Verify-report | the synthesis summaries, the report's citation list with the script's citation check, the two verifications |

## Runtime

- **The Workflow tool of Claude Code.** Load the `workflow-authoring` skill first; it
  documents the script API, resume and the concurrency cap.
- Call `Workflow({scriptPath: "<absolute path of the script>", args: <args object>})`.
  Read your args JSON file and pass its content as a JSON object, not as a string.
  `scriptPath` is the expansion of `<plugin>/skills/deep-research/workflows/tech-inspiration.js`
  on the machine.
- **Workers.** Each call kind runs in the worker class that `<plugin>/rules/workers.json`
  names for it under `workflows.tech-inspiration`, on that class's model
  (`<plugin>/rules/workers.md`). The normal way to run is to read
  `<plugin>/rules/workers.json` and pass its parsed content as `args.workers`, beside the
  args from your file. Without it the script uses the copy of the table it carries between
  its `workers:begin` and `workers:end` comments (a kit test keeps the copy equal to the
  file) and logs that it did. `models` overrides a call kind's model and `effort` its effort.
  A call kind whose model resolves to nothing, or to a model in `forbidden_models`, stops the
  run with an error; every call names its model (`<plugin>/rules/workers.md` rule 2).
- In the example args, `<research-home>` stands for the research-home path (the `home:` line of `check_install.py`)
  (`<home>` in the prose); replace it before a real run. Plugin paths (`<plugin>/...`) are the
  skill's plugin root, `${CLAUDE_PLUGIN_ROOT}`.
- **Dry-run first.** With `"dry_run": true` the script calls no agent and returns
  `{dry_run, mode, derived, schemas, prompts}`: every prompt in run order with its label,
  phase, schema name, class, model, effort and size in characters, and placeholders such as
  `<QUOTES: the quotes of the card returned by read:1 ...>` where a later stage receives an
  earlier stage's output. Check `derived` (streams, years searched, lines, themes, workers
  and effort per call kind; ranks; cards per theme, status counts and whether the card index
  carries numbers), then run again with `"dry_run": false`.
- Paths in the args may be project-relative (agents start in the project directory),
  absolute, or `~/.claude/...`. Use forward slashes; the script converts backslashes in
  path fields. When agents cannot expand `~`, pass `plugin_root` as an absolute path.
- Agents in `discover` mode search the web and fetch pages under the hard rules of
  `tech-inspiration-agent-rules.md` §1; agents in `read` and `synthesize` mode only read files, run the kit's
  scripts and write their own output files under `out_dir`. No agent writes a checking
  script of its own: quotes are checked by `<plugin>/scripts/verify_quotes.py` and the
  report's numbers by `<plugin>/scripts/check_numbers.py`, each run by a `fetch`-class agent
  that copies the output. Save the returned JSON yourself (below).
  An interrupted run resumes with the Workflow tool's `resumeFromRunId`.
- Sub-agents spawned from a project session inherit that project's `CLAUDE.md` and
  auto-memory; the prompts tell them to use only the named files, and the delivery note
  records the run mode (`tech-inspiration-agent-rules.md` §1 rule 7).

## Run order

1. Fill the args from the files `tech-inspiration-setup.md` §1 names (researcher profile §Spine and
   §Methodological commitments, project profile §one_line and §lines, the inspiration
   index); write them to `<out_dir>/args.discover.json`; dry-run; run `mode: "discover"`.
2. Write the return: `pool.json` (`pool`), `searched.md` (`streams` and `gap_streams`:
   queries, refusals, blocked fetches, notes), `selection.md` (`selection_final`: core,
   reserve, dropped, gaps, the coverage table, and the download list with file name, source
   URL, size and text kind). The agents also wrote `streams/<key>.json`,
   `streams/<key>.verify.json` and `selection-round<n>.json` themselves.
3. **The download list waits for one approval** (decision-rights H7, D-DOWNLOAD). Then download, extract text, and file under
   `Reference/_tech-inspiration/` with `_txt/` and a download log (`<plugin>/rules/reference-library.md`
   naming). Write `reading-list.json`: one entry per rank with `rank`, `id`, `theme`,
   `file`, `txt`, `title`, `org`, `date`, `doc_type`, `read_depth`, `sections`, and the
   discovery claims to check (`discovery_lesson`, `selector_reason`,
   `verifier_corrections`).
4. `mode: "read"` with `reading_list` and `ranks` (or `n_docs`). Write the return (below).
5. `mode: "synthesize"` with `cards_index` (the content of `cards-index.json`),
   `cards_file` and `reading_list`. The synthesizers write `syntheses/<theme>.md`, the
   report agent writes `report-draft.md`, the verifiers write `report-verification.md`
   (parts 1 and 2) and `report-corrected.md`.
6. Read the draft-vs-corrected diff; when accepted, copy the corrected file to `report.md`.
   Add one row per document to `<home>/inspiration-index.md` and one line to
   project profile §studies_run_here. Amendments the report proposes go through the
   research SOP's retro.

## How the session writes files between stages

The script has no file access. It returns objects; the orchestrating session writes them
so the next mode can read them by path (`files_to_write` in each return names the paths):

- after `discover`: `pool.json`, `searched.md`, `selection.md`, `args.discover.json`;
- after `read`: `cards/rank-NN.json` for every card in `cards` (this overwrites the file the
  reader wrote, adding `quote_status` per lesson), `cards.json` (all cards), and
  `cards-index.json` (`index`: rank, id, theme, file, lessons with id, status and the
  values of their numbers), plus `args.read.json`;
- after `synthesize`: nothing the agents did not already write; `report.md` after the user
  accepts the corrected report; `args.synthesize.json`.

Quote statuses: each lesson's `quote_status` is the level `verify_quotes.py` gave its quote
(FOUND, LOOSE, PARTS, WINDOW, NOT_FOUND), or UNCHECKED when the check did not run or its
returned rows did not match the quotes sent. These in-run levels are copied by `fetch`-class
agents, so they are a pre-filter: after `read`, and before `synthesize`, the session re-runs the
script on each saved card (the command is in the router's Tech-inspiration scan row),
and writes the levels it gives into the card and the index wherever they differ. Only FOUND, LOOSE and REPLACED may be cited;
the others are listed in `unsupported`. REPLACED is set by the session only: a NOT_FOUND or
WINDOW lesson goes to a `judge`-class re-read (`<plugin>/rules/workers.md` rule 5), and when
that re-read gives a new verbatim quote and `verify_quotes.py` finds it, the session writes
the new quote with status REPLACED into the card and the index.

Recovery from a `read` shortfall (the script throws with the missing ranks named): the
readers' own card files and the quote checks' `quote-checks/rank-NN.{quotes,result}.json`
are on disk. Rerun `read` with `ranks` limited to the missing ranks, then merge both runs'
cards and index entries; a lesson without a check row is UNCHECKED.

## Args

Common to every mode:

| Field | Required | Meaning |
|---|---|---|
| `dry_run` | no | `true` returns prompts and schemas without calling agents |
| `mode` | no | `discover` (default), `read` or `synthesize` |
| `session_date` | yes | `YYYY-MM-DD`; the streams search explicitly for that year and the previous one |
| `out_dir` | yes | the run folder, e.g. `outputs/literature/tech-inspiration-<date>` |
| `lines[]` | yes | `{key, desc}` from project profile §lines; keys are slugs; the enum for candidate and lesson tags |
| `themes[]` | discover, synthesize | the theme names the selector balances across and the synthesizers work by |
| `layers[]` | no | `{key, desc}`; when given, candidates and lessons are also tagged with layers |
| `researcher_file`, `project_profile_file` | no | paths the agents read for the research argument (researcher profile §Spine, §Methodological commitments; project profile §one_line, §lines); without them the prompts say no profile was given |
| `language` | no | report language; default English |
| `workers` | no (pass it) | the parsed content of `<plugin>/rules/workers.json`; the call kinds are `discover`, `verify`, `select`, `gapfill`, `finalize`, `read`, `read_anchor`, `quotes`, `synth`, `report`, `report_check`, `overclaim`, each in the class the file names |
| `models` | no | `{<call kind>: <model>}`; overrides a call kind's class default from `<plugin>/rules/workers.json`. A forbidden model is refused |
| `effort` | no | `{<call kind>: low, medium, high, xhigh or max}`; defaults discover and gapfill `medium`, verify, quotes and report_check `low`, read, synth and overclaim `high`, select, finalize, read_anchor and report `xhigh` |
| `plugin_root` | yes on a marketplace install | the plugin folder (the `plugin:` line of `check_install.py`); the default, `~/.claude/research-kit/research-sop`, exists only with the maintainer's install; skills are read from `<plugin_root>/skills/<skill>/` |
| `home_root` | discover, when `already_in_library` is `'auto'` and `inspiration_index` is not given | the research-home path (the `home:` line of `check_install.py`); the script derives `<home_root>/inspiration-index.md` from it |

`discover`:

| Field | Required | Meaning |
|---|---|---|
| `phenomenon`, `why` | yes | one sentence each: what the scan is about; why a technical scan now |
| `orgs` | no | list or string; default: the list in the streams file |
| `exclusions` | no | what is out of scope and why (one sentence) |
| `streams[]` | no | `{key, brief}` replaces the six built-in templates; slots `{orgs}`, `{phenomenon}`, `{years}` are filled |
| `must_check` | no | `{<stream key>: [documents to confirm]}` appended to that stream's brief |
| `already_in_library` | no | `'auto'` (default: agents read `inspiration_index` and `library_readme`) or a list of short citations |
| `inspiration_index`, `library_readme` | no | defaults `<home_root>/inspiration-index.md` and `Reference/README.md` |
| `core_size` | no | `{min, max}`, default 25–35 |
| `min_per_theme`, `max_gaps`, `search_budget`, `target_per_stream` | no | defaults 3, 4, 40, `12-15` |
| `regional_quota` | no | `{group, min, theme?}` applied by the selector |

`read`:

| Field | Required | Meaning |
|---|---|---|
| `reading_list` | yes | path of `reading-list.json` |
| `ranks[]` or `n_docs` | yes | the ranks to read |
| `anchor_ranks[]` | no | ranks read as call kind `read_anchor` (`judge` class: documents whose characterization will feed a manuscript claim) |
| `cards_dir`, `quote_dir` | no | defaults `<out_dir>/cards` and `<out_dir>/quote-checks` |

`synthesize`:

| Field | Required | Meaning |
|---|---|---|
| `cards_index[]` | yes | the content of `cards-index.json`: `{rank, id, theme, file, lessons: [{id, status, numbers}]}`; without `numbers` on any lesson the report's numbers are not script-checked and the overclaim reader checks them |
| `cards_file`, `reading_list` | yes | paths of `cards.json` and `reading-list.json` (the report check needs the text paths) |
| `cards_index_file`, `cards_dir`, `syntheses_dir` | no | defaults under `out_dir` |
| `report_sections[]` | no | replaces the default seven sections |
| `report_file`, `verification_file`, `corrected_file` | no | defaults `report-draft.md`, `report-verification.md`, `report-corrected.md` under `out_dir` |
| `pool_counts` | no | `{verified, corrected, ...}` from the discover return, copied into the report's status line |

### Derived by the script

- **Years searched**: the session year and the one before, in every stream brief.
- **Schema enums**: `lines` keys (plus `general` for lessons), `themes`, `layers` keys.
- **Search-budget table**: per stream, candidates, searches used, refused, blocked; in the
  selector's prompt and in the return.
- **Status counts**: pool statuses (verified, corrected, inconclusive, fabricated,
  in_library, unverified) in `discover`; quote statuses (FOUND, LOOSE, PARTS, WINDOW,
  REPLACED, NOT_FOUND, UNCHECKED) in `read` and `synthesize`, passed to the report as numbers.
- **Report check** (`verify-report:script`, a `fetch`-class agent): it copies the report's
  double-quoted strings of more than six words with the rank they cite into
  `report-quotes.json` and runs `verify_quotes.py` on them against the reading list's text
  files; it writes the numbers index the script builds from `cards_index` (one row per card
  number with its lesson's status, and the status-count line) to
  `report-numbers-index.md` and runs `check_numbers.py` on the report against it; it copies
  the report's citations; and it writes both scripts' output as part 1 of the verification
  file. The script then lists what they flagged (quotes below LOOSE; numbers missing, under
  a non-accepted status or superseded, and the isolated ones; citations in the file of an
  unknown or non-accepted lesson) in `script_check`, and the overclaim reader reads those
  rows only, besides its overclaim read. check_numbers.py matches a number against every
  card, not only the cited one; whether a matched number belongs to the cited lesson is
  left to the overclaim reader.
- **Coverage assertions** (the script throws): a stream that returned nothing; cards
  received fewer than ranks; a synthesizer that did not read every card of its theme.
  Report citations that name an unknown lesson or one whose status is NOT_FOUND or
  UNCHECKED are listed in `citation_check` and passed to the verifier; the report is not
  accepted while that list is non-empty.
- **Forbidden fetch routes**: any string in a stream's `searched`, `searches_refused` or
  `failed_or_blocked` containing `r.jina.ai`, `web.archive.org`, `curl -k`, `--insecure`
  or a user-agent string fails the run.
- **Classes per stage**: as `<plugin>/rules/workers.json` names them under
  `workflows.tech-inspiration` (`<plugin>/rules/workers.md` §2 gives the reasons); `derived.workers`
  lists each call kind's class, model and where it came from.

### Facts never put in the args

The research argument, the methodological commitments and the own-papers list are read by
the agents from the profile files; the args carry paths and the `lines` list only. Nothing
from a project's memory or from the conversation is written into the args.

## Outputs

- `discover`: `{mode, derived, streams, gap_streams, pool, status_counts, budget_table,
  selection_round1, selection_final, core_per_theme, files_to_write}`.
- `read`: `{mode, derived, cards, index, status_counts, unsupported, missing, files_to_write}`.
- `synthesize`: `{mode, derived, status_counts, syntheses, report, citation_check,
  script_check, verification: {script, overclaim}, files_to_write}`.

A discover run costs one discoverer and one verifier per stream and gap stream, and one
selector per round; a read run two agents per document (a reader and a quote check); a synthesize run one synthesizer
per theme, one report writer and two verifiers.

## Without the Workflow tool

The same prompts run as sequential sub-agents:

1. Get the prompts from a dry run. Without the Workflow tool, node prints them (save as
   `dry-run.mjs` in a scratch folder):

   ```js
   // node dry-run.mjs <script.js> <args.json> <plugin>/rules/workers.json  ->  {dry_run, mode, derived, schemas, prompts}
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

2. Run each prompt in a new sub-agent, in the order given, on the model and effort the
   prompt lists: every `discover:*` then its `verify:*`; `select:round1`; the gap streams
   the selector named (replace the placeholders in the `discover:gap-1` prompt with each
   gap's brief and the title list); `select:round2`. In read mode every `read:<rank>` then
   its `quotes:<rank>` with the card's quotes in place of the placeholder (lesson i as id
   `L<i>:<lesson id>`, discovery claim n as `claim-<n>`, key `r<rank>`). In synthesize mode
   every `synth:*`, then `report`, then `verify-report:script`, then
   `verify-report:overclaim` with the rows the scripts flagged.
   Ask each sub-agent to return only JSON that matches `schemas[<schema>]`, and check it
   against the schema before the next stage.
3. Apply the assertions by hand: every stream returned; no forbidden fetch route in any
   record; cards received equal ranks; each synthesizer read every card of its theme; every
   report citation names a lesson with status FOUND, LOOSE or REPLACED. Assemble the output
   object listed above.

## Examples

- `tech-inspiration.args.example.json`: a fictional CHI project in discover mode. Use it
  for dry runs and the kit's workflow tests.
- Args records of real runs are kept in `<home>/records/workflow-args/deep-research/`.

