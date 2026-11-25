# Tech-inspiration mode: inputs, stages and coverage

Job: What a tech-inspiration scan produces, every input taken from a file into the args, the stages with what each writes and reads, and the coverage assertions.

A scan of technical reports, system cards, model cards, industry research, talks, essays
and interviews for practices a project can borrow: how leading labs and platforms design,
measure, validate and report on a problem. The product is a set of
verified **lesson cards**, a report that cites them, and new rows in the cross-project
inspiration index (`<home>/inspiration-index.md`).

The stream templates are in `tech-inspiration-streams.md`;
the Workflow-tool script and its args schema are in
`<plugin>/skills/deep-research/workflows/` (`tech-inspiration.js`, `README.md`,
`tech-inspiration.args.example.json`; past runs' args are kept in
`<home>/records/workflow-args/deep-research/`).

## 1. Inputs: every fact from a file, then into the args

The scan runs from an args file. Nothing about the project reaches an agent from memory
or from the conversation; the session fills the args from these sources and records the
args file beside the outputs.

| Arg | Source | Rule |
|---|---|---|
| `session_date` | the session | agents search explicitly for that year and the previous one (`tech-inspiration-agent-rules.md` §2) |
| `out_dir` | `outputs/literature/tech-inspiration-<date>/` | every stage writes under it (§2) |
| `researcher_file`, `project_profile_file` | `<home>/researcher.md`; `./RESEARCH_STATUS.md` | agents read researcher profile §Spine and §Methodological commitments, and project profile §one_line and §lines, from these paths; the args carry the paths, not the text |
| `lines` | project profile §lines, as `[{key, desc}]` | the enum every candidate and lesson is tagged with; keys are short slugs |
| `phenomenon`, `why` | the project brief | one sentence each: what the scan is about, and why a technical scan is wanted now |
| `themes` | the session, from the stream keys or the brief | the theme enum the selector balances across |
| `orgs`, `exclusions` | the default organisation list in the streams file, edited | who counts as a top team; what is out of scope and why |
| `already_in_library` | `'auto'` (agents read the inspiration index and `Reference/README.md` themselves) or a list of short citations | items met again are marked, not re-searched |
| `core_size`, `min_per_theme`, `regional_quota`, `max_gaps`, `search_budget` | the session | selection and budget bounds (§3, `tech-inspiration-agent-rules.md` §2) |
| `effort` | `tech-inspiration-outputs.md` §1 | the effort per stage (each stage's class is read from `<plugin>/rules/workers.json`, `workflows.tech-inspiration`) |
| `dry_run` | `true` first | prompts and schemas only, no agent |

A fact no file holds follows `<plugin>/rules/decision-rights.md` §3: a missing researcher
profile §Spine or project profile §lines takes D-SPINE; never paraphrase it into the args.

## 2. Stages, and what each writes and reads

All paths are under `out_dir`. Agents receive **paths**, never an inline dump of an
earlier stage's JSON; the orchestrating session writes each stage's result to disk before
the next stage runs (the Workflow script has no file access, so it returns the objects and
the session writes them; the workflows README says how).

| Stage | Class | Reads | Writes (by the session, from the stage's return) |
|---|---|---|---|
| Discover | `extract` | the args' brief, the stream template, the paths of the inspiration index and `Reference/README.md` | `pool.json` (every candidate with its stream and verification), `searched.md` (per stream: queries run, searches used and refused, blocked fetches) |
| Verify | `extract` | its stream's candidates (from the Discover return, in the same pipeline) | folded into `pool.json` as `verification` per candidate |
| Select | `judge` | `pool.json` by path, the budget table computed by the script | `selection.md` (core, reserve, dropped, gaps, the coverage table, and the download list: file name, source URL, size, text kind) |
| Gap-fill | `extract` | one gap brief each | folded into `pool.json` and `searched.md`; a second Select round writes the final `selection.md` |
| *(one approval of the download list, `<plugin>/rules/decision-rights.md` H7, D-DOWNLOAD; then the session downloads, extracts text, files under `Reference/_tech-inspiration/`, writes `reading-list.json`)* | | | |
| Read | `extract` (`judge` for `anchor_ranks`) | `reading-list.json` by path (one entry by rank), the text file it names | `cards/rank-NN.json` |
| Quote-check | `fetch` (runs the script `<plugin>/scripts/verify_quotes.py`) | one card's quotes, as the workflow lists them, and its text file | `quote-checks/rank-NN.quotes.json` (the quotes sent) and `quote-checks/rank-NN.result.json` (the script's `--json` output) beside the cards; `quote_status` merged into the card; `cards.json` and `cards-index.json` (rank, id, theme, file, lessons with id, status and number values) |
| Synthesize | `judge` | `cards-index.json` and the card files for its theme, by path | `syntheses/<theme>.md` |
| Report | `judge` | the synthesis files and `cards-index.json`, by path; the status counts computed by the script | `report-draft.md` |
| Verify-report (script check) | `fetch` | `report-draft.md`, the reading list's text files, the numbers index the workflow builds from `cards-index.json` | `report-quotes.json` and its result (`verify_quotes.py`), `report-numbers-index.md` and `report-numbers.json` (`check_numbers.py`), `report-verification.md` (part 1: both scripts' output verbatim); the workflow checks the copied citations itself |
| Verify-report (overclaim read) | `judge` | `report-draft.md`, the cards it cites | `report-verification.md` (part 2: problems with exact fixes) |
| *(corrections per `<plugin>/rules/decision-rights.md` D-EDITPLAN: factual errors, unsupported citations and broken references are fixed; a fix that changes a conclusion's wording or strength is left in the draft-vs-corrected diff for the researcher, H3)* | | | `report.md` |

The report cites **card rank and lesson id with the locator** (`[r12:lesson-id, p. 7]`);
the verbatim quotes live in the cards, and a quote appears in the report only when it is
copied from a card whose status is FOUND, LOOSE or REPLACED. A lesson's status is the level
`verify_quotes.py` gave its quote (FOUND, LOOSE, PARTS, WINDOW, NOT_FOUND), or UNCHECKED
when the check did not run or its copied rows did not match the quotes sent. REPLACED is
set only by the session, after a `judge`-class re-read gave a new verbatim quote that the
script then found.

## 3. Coverage assertions (the script stops on a shortfall)

- Read: cards received equals the number of ranks in `reading-list.json`; a missing rank
  is named and the run stops. A rerun with `ranks` limited to the missing ones fills the
  gap; the session merges the cards.
- Quote-check: every lesson id in a card has a status; any status other than FOUND, LOOSE or
  REPLACED (PARTS, WINDOW, NOT_FOUND, UNCHECKED) counts as unsupported.
- Synthesize: each synthesizer returns the ranks it read; the script compares them with the
  ranks of its theme in `cards-index.json` and stops on a shortfall, naming the missing
  ranks. A synthesizer may add
  cards from other themes; it may not skip its own.
- Report: every `[rNN:id]` citation must name a rank and lesson id that exist in
  `cards-index.json` with status FOUND, LOOSE or REPLACED; unknown or unsupported ids are
  listed in the result and passed to the verifier, and the report is not accepted while
  the list is non-empty.
- Every bound the script applies (top-N gaps, a stream that returned nothing, a reader
  that failed) is logged with what was dropped. No stage caps an input silently.
- Status counts (FOUND, LOOSE, PARTS, WINDOW, REPLACED, NOT_FOUND, UNCHECKED; verified, corrected,
  inconclusive, fabricated) are computed by the script from the cards and the pool, and
  passed to the report as numbers; the report copies them and never recounts.
