# Workers: who does each job

The one statement of which worker runs which job. A worker is a script, a sub-agent, a
workflow agent or a headless session. Every other file names a job's **class** and points
here; none names a model. The classes of §1 and the class of every workflow stage are also
data, `<plugin>/rules/workers.json`: the workflows and the headless runner read their defaults
from it, and a test fails when this file and the data disagree. The job lists of §2 are text
only.

## 1. The five classes

| Class | Worker | Use when |
|---|---|---|
| `script` | a script, no model | the answer is decidable from files or a clock: a count, a diff, a hash, a quote match, a number lookup, a splitter, a date |
| `fetch` | the latest Haiku | the output is fetched or copied, not judged: open a page or list files and return raw fields; run a script and copy its output |
| `extract` | the latest Sonnet | extraction against an explicit rubric with a verbatim quote per item, or a mechanical check against a written rule that no script yet performs (rule 1: where a script exists, the script runs it); a `script` job then checks the quotes, and the parent reads only the rows the script flags |
| `judge` | the latest Opus | the output is a judgment about something other than the author's own work: a synthesis, a selection, a plan, a critique of a design, code that measures or grades |
| `own-work` | the latest Opus, headless (`<plugin>/scripts/isolated_run.py`) | a judgment of the author's own work whose unit gives the `isolated_run.py` call and what the run may read (§2) |

The plugin ships one sub-agent for each of the three model classes that run in a session:
`research-sop:fetch`, `research-sop:extract` and `research-sop:judge` (`<plugin>/agents/`). Each fixes
its class's model and tools, so a delegated job started through its class's agent cannot inherit
the session model (rule 2) or pick up tools its class does not need. They are in-session workers
(rule 4); `own-work` has no agent, because only the headless runner starts without the session's
memory. A `script` job runs the script, not an agent.

Rules that bind every class:

1. **A script first.** A job a script can decide is never given to a model. Where a model
   reads, a script checks what can be checked (quotes, numbers, keys, counts) before any
   model or the parent re-reads it.
2. **No stage inherits the session model.** Every sub-agent call, workflow agent and
   headless run names its model, taken from its class. A call with no model set is a
   defect, whatever the session runs on; the hook the kit installs refuses a sub-agent call
   that names no model or a forbidden one.
3. **Never Fable for an audit or a review** (a standing rule of this kit). No class uses it
   for any job, so the workflows and `isolated_run.py` refuse a model `workers.json` lists as
   forbidden.
4. **A class buys capability, the run mode buys independence.** A sub-agent of a project
   session inherits the project's `CLAUDE.md` and auto-memory on any model. Only the
   headless runner starts without them. So a job is `own-work` only where its unit gives
   the `isolated_run.py` call and what the run may read. Every other judgment of the
   author's own work is an **in-session check** (§2): the session runs it on the `judge`
   model, with the session's memory, and its record says `in-session check`. No text calls
   an in-session check independent, blind or fresh. A `judge` job runs in the session when
   the session already runs the judge model; a sub-agent is started for it only for
   parallelism or context.
5. **Escalate, do not accept.** A `fetch` or `extract` worker that returns INCONCLUSIVE,
   "COULD NOT OPEN" or a flagged ambiguity sends that item to `judge`; the parent never
   settles it by taking the weaker answer.
6. **Silent-error test.** If a wrong answer would look plausible and no script would
   reveal it (a characterization of a paper's method, whether a design answers an
   objection), the job is `judge` or `own-work` however small it looks.
7. **State the class.** The delivery note, gate record or slate line names the class each
   worker ran in, the model the result reports, and the run mode (headless, or in-session
   with what was inherited).
8. **Workers report their failures.** A worker's summary names every tool failure and
   quota exhaustion it hit, each worker's structured result is written to a file as it
   finishes, and the parent checks both before synthesising. Silence is not coverage.
9. **A fan-out's cost is turns and context, not the class.** Pass file paths rather than
   pasted content, give each worker one item and an exclusive write set, and set `effort`.

## 2. Jobs by class

| Class | Jobs |
|---|---|
| `script` | sentence splitting and numbering (`textsplit.py`, `number_sentences.py`); section lengths and sentence ceilings; quote checks against source text (`verify_quotes.py`), in every workflow and after every reader; numbers against the results index (`check_numbers.py`); printed statistics (`check_stats.py`); cited keys against the verification record (`cite_keys.py`); anonymization and secrets scan; calibration measurement; the reviewer packet; status drift; whether a date has passed |
| `fetch` | fetching a page and returning its fields; listing files; abstracts for a triage list; running one of the scripts above inside a workflow and copying its output; downloading an approved list |
| `extract` | PDF text extraction into `Reference/.text/`; one reader per paper returning a card or matrix row with verbatim quotes; calibration reader cards; discovery and verification in a tech-inspiration scan (a candidate list, never a claim until read); a perspective agent's search cards; citation existence and metadata matching (the citation verifier, a sub-agent, so an in-session check); venue reconnaissance tabulation; the declaration-surface pass and the mechanical number checks of a final audit (label, caption, generator, quoted cell); the numbers check of an amendment verification; gate evidence collection and a gate's re-checks of earlier records against their artifacts; rewriting references against a mapping table |
| `judge` | syntheses and reports over others' work; selection in a tech-inspiration scan; adversarial checks and the completeness critic of a calibration study; triage grading; reading an anchor paper whose characterization a manuscript will cite; plans, architecture and their critic; review of measuring, grading and anonymization code; fidelity and consistency checks of rule amendments; audits of the kit's own skills |
| `own-work` | the panel, single and rebuttal reviewers of a simulated review; the blind adjacent-field filing (`<plugin>/rules/novelty-audit.md` §2); the hostile-area-chair review at framework, instrument, analysis and draft freeze |
| in-session check (the `judge` model, no class of its own) | the meta-review and the venue bar table; the novelty tests and grades over the filing; overclaim checks of a manuscript, an OVERCLAIM judgment on one of its sentences against a cited source included; the judgment ledgers of the pre-submission audit (referent, scope, cross-section contradiction, closure); the rev2 read; severity judgments and steelmen that set a gate verdict. These need the session's evidence, so they run with its memory and are labelled so |

A job not listed takes the class whose "use when" it meets (`<plugin>/rules/decision-rights.md`
D-TIER); when two fit, compare them on one past input (A6) and add the job here through a
retro (D-AMEND).

## 3. Headless runs

`python "<plugin>/scripts/isolated_run.py" PROMPT... --out DIR --canary STR` starts each
prompt as its own session from a folder outside the home directory and every project, with
no user `CLAUDE.md` and no auto-memory, and checks that with a probe and canaries. Its
model is the `own-work` class's.

- **Tools.** By default a headless run has no tools: everything it reads is in its prompt.
  `--packet DIR` copies a prepared packet folder into the run's working folder and gives
  the session read-only tools (Read, Grep, Glob) over that copy and nothing else: the
  runner refuses a packet that holds a `CLAUDE.md` or a `.claude` folder, and before the
  prompts run it asks the session to read a canary file outside the copy and stops if that
  succeeds. Tested against the installed CLI: reads inside the copy worked, and reads, greps and globs outside it (a sibling folder, the user's Claude directory) were denied by the CLI itself. Any
  `own-work` job whose material is too long for a prompt may use it;
  the packet holds only what a tool-less prompt would have held.
- **When headless is unavailable** (no CLI, a failed probe), the job runs in-session on
  the class's model and its output is labelled `in-session, memory inherited` on the slate
  line or delivery note (a unit may add what ran in-session: "in-session reviewers, memory
  inherited"). It is never left unlabelled, and the label is reported in
  "decided without you".
- **One model family.** No runner for another model family exists on this kit. A second
  opinion is a second `own-work` run of the same family with a different charge, and is
  reported as that, never as a second model. A class for another family is added when a
  runner for one exists.

## 4. Measurements behind the table

- **A final manuscript audit, lane by lane** (two versions of one submitted
  manuscript, eight known defects, two runs per lane and model, every answer read). Sonnet
  matched or beat Opus on the declaration-surface pass and caught every mechanical number
  check. On the referent half of the quantity pass it found a third as many valid findings
  with more false alarms, and on cross-section contradictions half of Opus's recall.
  Neither reliably caught a verdict verb (kept, lost, closed, vanished, "neither ... nor")
  read against the verdict of its own cell, so no class covers that defect.
- **Calibration reader cards** (one paper, the same prompt on each, one run
  each). Verbatim quotes 56 of 59 on Sonnet and 61 of 65 on Opus, one shared miss; the
  headline sentences agreed; Opus listed more Results headings (11 against 7) and took more
  than twice as long. Reading is `extract` because a script re-opens every quote.
- **In-session sub-agents inherit memory** (the project's memory index was held
  in 3 of 3 runs), which is rule 4.

Re-measure when the model families change. "The latest" means what the alias resolves to
today, never a frozen id and never an older generation: delegated work rests on honest
reporting (a quote reproduced exactly, "COULD NOT OPEN" instead of an inference), and an
older model fails there plausibly.

A project's own LLM instruments are not workers: they follow
`<plugin>/rules/instrument-calibration.md` §3.
