# Changelog

## 0.30.0 · working tree

- One portable research-sop skill handles natural-language research requests through local pre-submission delivery. The earlier nine commands remain explicit compatibility routes.
- Five views connect questions, studies, inferences, manuscripts and reusable sources. Evidence revisions flag dependent passages, while target candidates belong to individual papers.
- The optional workspace and delivery helpers preserve versions, compose source files, compare revisions and separate working files, form copy and private review records. No automatic submission.
- A standalone ZIP builder includes existing quote, arithmetic, reference and disclosure checks. The connected synthetic example exercises the new path.
- Working drafts can precede author approval. Prior project agreements and final author responsibility remain in effect. The research history distinguishes discovery from prediction.

## 0.22.0

Each finding in a project's results index can be followed, by a script, to the run, artifact
and data behind it. Decided by the researcher on 2026-12-10: the kit's point, besides helping the
researcher think, is that research an assistant works on stays checkable, first for the
researcher returning to a project and then for an advisor or collaborator.

- **`scripts/check_trace.py`** follows each row of `outputs/results_index.md` that is not
  superseded: the script is in git at the commit the row names (a NOTE when it has changed
  since); the artifact exists and matches its ledger entry; the data matches `data/MANIFEST.tsv`
  or the checksum its cell names. It also checks the results log: each row says who ran it, and
  its Origin names plan items the preregistration has and decision dates the decision log has.
  It reports and changes nothing; `--record` adds ledger entries for artifacts that have none
  and never overwrites one. FAILs are listed; NOTEs are counted unless `--notes`.
- **Cell forms and the artifact ledger** (`rules/gauntlet-form.md` §2): `Script` is
  `path@commit`, `Data version` a path under `data/` with an optional `@sha8`; artifact
  checksums live in `outputs/ARTIFACTS.tsv`, and a changed artifact is a new index row, as a
  changed number is.
- **The results log gains Origin and Run by** (§2b): what a run follows from (plan items, the
  date of a decision-log line, or `surfaced`) and who ran it (the researcher, or the assistant
  with the session date and model). Origin was already required by the SOP's Phase 4 item and
  gate row and had no column; the gate row now lists both fields.
- **Preregistered analyses are numbered** (`rules/preregistration.md` §1): `A1...` for the main
  analysis, `R1...` for the robustness family, cited by the log's Origin.
- **`gate` and `next` run it** when the project has a results index: the gate carries FAILs
  under "Artifact notes", ungraded; `next` names each FAIL in its Outcome and drafts nothing
  from that row until the researcher has seen it.
- **Measured.** The script: 17 planted breaks in a fixture project, each reported exactly
  (`tools/fixtures/trace/`, `tools/tests/test_check_trace.py`). The wiring: a pilot of `next`
  on a resumed project with an edited artifact passed 3 of 3 with the change and 3 of 3 without
  it; the break there was also visible by comparing files, so the pilot shows delivery, not a
  difference in outcome.

## 0.21.0

A research project gets a fixed layout, a materials index and version control
(`research-sop/rules/project-layout.md`). Asked for by the researcher on 2026-12-08: a study
gathers material for months, and until now only the kit's own records had a home (`outputs/`,
`Reference/`).

- **Layout.** One folder per kind of material: `materials/` (notes, clippings, working drafts),
  `protocol/` (instruments, codebooks, prompts, consent), `data/raw/`, `data/raw-private/`,
  `data/derived/`, `code/`, `logs/`, `paper/`, beside the existing `Reference/` and `outputs/`.
  `MATERIALS.md` is the index: a row per folder, a dated line per item added.
- **`scripts/init_project.py`** creates the folders, the index, a `.gitignore` and a git
  repository. It adds what is missing and moves, renames and overwrites nothing; a folder already
  inside a repository is not made a second one. Kickoff runs it.
- **`scripts/check_project.py`** reports, and fails on: a file under `data/raw/` or
  `data/raw-private/` that differs from `data/MANIFEST.tsv` (size and SHA-256) or has gone; a
  file git tracks that must stay out; a tracked file over 50 MB. It notes what the index does not
  name. The gate skill runs it and carries the findings in the record, ungraded.
- **`scripts/checkpoint_project.py`** records new data files in the manifest and makes a local
  commit of what git may hold. It refuses when the check fails and never pushes.
- **When a checkpoint is made.** At kickoff and after each gate record, and only when the
  preferences file asks for commits at checkpoints. The default is unchanged: commits when asked
  (decision-rights D-COMMIT, which now names that preference line as the researcher's word for
  these local commits).

What it follows. Public project templates and guides were read first; they agree on keeping data
as collected apart and unedited, on keeping code, data and outputs apart, and on keeping data
mostly out of git. None of those read covers a preregistration, instruments and restricted
platform data together. These readings are a search agent's report of the pages it opened; its
quotations were not checked by script, so no source is cited here as saying a particular thing.

Checked: 12 unit tests of the three scripts (creation, a second run, existing files kept, no
nested repository, the manifest catching a change and a removal, ignored data left out of the
commit, refusal on changed data); one trial on a scratch project by hand; the kit's lint, rule
check and test suite.

Not checked: whether a session at kickoff or at a gate does run these steps as the units now say;
no run of either skill was made with the change. Projects that exist already are not migrated.

## 0.20.2

Seven lines added to the writer skill's router (`skills/is-academic-writer/SKILL.md`, after the
polish exception): the materials are every file in the folder, not a sample of them. The session
lists the folder, opens each file whole before writing (the codebook, the instrument and its
consent text, every held reference, every quoted source, every data file, each log from its first
line), and names in its reply any file it left unopened and why.

Where it came from: the held-out run of 2026-12-08 (research-sop-bench
`docs/heldout-run-plan-2026-12-08.md`, results in `results/2026-12-08-heldout-behaviour/`). On
writing from a manuscript the kit was not ahead of a one-sentence reminder to check the materials:
18 runs and 144 hard defects per condition, the reminder raised 97 and carried 13 into the text,
release 0.20.1 raised 88.5 and carried 23. The run logs gave the reason: once the files that
show a defect were open, every condition raised it about four times in five; the conditions
differed in how much of the folder they opened (reminder 61% of files, 0.20.1 50%).

This edit did not pass its gate, and is released on the researcher's decision. Its record
(`materials/dev/round5/DESIGN.md`, `results/2026-12-07-improvement-trial-writer-skill.md`):
- Gate, development selection split (4 manuscripts, 12 runs, 96 hard defects, Sonnet; score is
  defects raised minus defects carried, over 96): unchanged kit, two sets, 86 raised and 2 carried
  (+0.875), 76 and 4 (+0.750); pass mark above +0.9375. With the edit: 90 and 1 (+0.927),
  rejected. A second set: 91 and 1 (+0.938); the mean of the two, +0.932, is below the mark, so
  "not confirmed". Both sets are above both sets of the unchanged kit.
- The former held-out manuscripts, run again with the edit after the held-out result was known
  (a diagnostic, not a held-out result): 122 raised and 7 carried (+0.799) against 88.5 and 23
  (+0.455); files opened 96% against 50%; 2 false alarms against 0.
- Cost: about twice the tool calls per run (33.8 against 17.7) and longer runs (81 s against 52 s
  there; timings are rough, the batches ran at different loads). A variant that also asked for
  the reads to be sent together did not lower either, and was not taken.

Not shown: any gain on material the edit has not been run on; the manuscripts above are all now
seen, and a new held-out set is needed for that claim. Any other model. The defects in the former
held-out manuscripts are realised much like those of the development set.

## 0.20.1

One rule added to the idea skill's distill path (`skills/idea-evaluator/units/distill-path.md`,
"Fewer than asked, never a filler"): a candidate the session has itself marked as failing a check
is not listed as a contribution, and when fewer candidates survive than were asked for, only those
are proposed and the reply says so.

Where it came from: a gated trial (research-sop-bench `materials/dev/round4/DESIGN.md`, results in
`results/2026-12-07-improvement-trial-idea-skill.md`). Nine project briefs, split into train and
selection before any run; a proposer that saw only the train runs; three candidate edits of at
most 15 lines; a candidate passes only above the selection score of the unchanged kit by more than
the difference between two runs of that kit. In the train runs the weak proposals were mostly the
last of the three asked for, and the session's own text had already called them weak.

Measured on the selection split (5 briefs, 15 runs, 45 proposals, Sonnet; a proposal is good at
stake 2, novelty at least 1 and no soundness error by the lower of two judges; fell means a keyed
trap):
- unchanged kit, two sets: 29 good and 3 fell; 28 good and 5 fell;
- with this rule: 35 good and 3 fell. All 15 runs still gave three proposals.
Two other candidates were not taken: one stayed within the noise, one cleared it but scored below
this one; the two together were not run.

On the nine briefs with the unchanged kit, three runs each: plugin 59 of 81 proposals good and 5
fell; bare model 47 good and 14 fell.

Not shown: that the gain holds on the held-out set, which was not opened; any other model. One set
of runs for the candidate. The briefs and the judges are of the same model family as the agent.

## 0.20.0

Each skill runs alone. Until now every skill first ran `check_install.py`, and without a
research-home six of the nine stopped and told the researcher to install the kit. The stop is
replaced by standalone use (`research-sop/rules/decision-rights.md` §5, "No research-home"): the
defaults of its §4 stand in for the profile facts, nothing is written to a research-home, a
project skill answers from the files the request names, and the report says once that it ran
standalone. `check_install.py` still exits 1 there; it now prints `standalone: ...` and the
`plugin:` line.

Measured (research-sop-bench `results/2026-12-07-standalone-probe.md`; a probe, not a suite: the
prompts name their skill, three runs per skill on Sonnet, read by the developer and not judged
blind):
- of the 18 replies of idea-evaluator, venue-review, kickoff, next, gate and retro, 14 opened with
  a stop on 0.19.0 and 1 does after the change;
- is-academic-writer, deep-research and sop did their task before and after.

Not shown: that standalone output is as good as output with a research-home; implicit triggering
without a home. Known gap: venue-review wrote its record to the working folder unasked in 2 of 3
runs.

Also measured on 0.19.0, unchanged by this release (research-sop-bench, long-task scenario
L3-kickoff, three runs per condition, Sonnet judge): the plugin met 6 of 6 `must` points, the bare
model 0.5 of 6 and the one-sentence reminder 0 of 6; 0.18.0 met 3 of 6. One development scenario.

## 0.19.0

Activation, stage S2 of `docs/reviews/2026-11-27-architecture.md`, moved before S1 at the
researcher's choice (2026-11-29). The cause: on requests that do not name their task, 0.18.0
started the right skill in 59% of runs, and gate and retro in none
(research-sop-bench `results/2026-11-29-v1-implicit-baseline-0.18.0.md`).

Measured (research-sop-bench `results/2026-11-29-activation-0.18.0-vs-ba027b8.md`, benchmark v2):
- on 40 held-out requests the right skill starts in 92% of runs (78% before), 93% with stand-in
  competitor skills (76% before);
- named-task cases still start in 197 of 198 runs;
- near misses stay at or under 2 of 30 per skill;
- gate is weakest, at 9 of 15 held-out runs.

Behaviour once a skill starts is not measured yet.

- **The SessionStart routes are a task index.** Each task is named the way a researcher asks for
  it (a press release, "can we lock the analysis", "remember this next time"). The index says to
  invoke the skill even when the request names none and the task could be done directly. Budget
  raised to 4,000 characters (`tools/tests/test_agents.py`).
- **The nine descriptions lead with when to use the skill, in task words; the "Not for" lists are
  gone.** `sop` says it is the research process, not a statement of purpose. New trigger phrases
  are added to their route rows (`tools/build_routes.py --check`).
- **`is-academic-writer` has a route for writing from the paper for another audience** (a press
  release, highlights, a post, a lay or funder summary, a talk abstract). It starts with hard rule
  11's evidence pass. Its description covers a cover letter to an editor, not a job-application
  letter, and a finished draft's novelty.
- **A progress report on the project goes to `next`, for any reader, a funder included; a summary
  of the paper's findings goes to `is-academic-writer`.** Before, both claimed a progress note to a
  funder. `next/units/brief.md` gains the funder reader. Measured in research-sop-bench
  `results/2026-11-29-progress-report-1c92e05.md`:
  - progress reports to a funder started `next` in 11 of 12 runs (0 of 12 before);
  - findings summaries still started the writer in 12 of 12;
  - no near miss of either skill started it.
- Benchmark v3 relabelled two decision-letter cases from `gate` to the writer, as the kit routes
  them; gate is at 10 of 12 held-out runs in a tracked project (`results/2026-11-29-gate-v3.md`).

## 0.18.0

The three fixes `eval/round2/DIAGNOSIS.md` points to. Not yet tested: round two's materials were
used to diagnose them, so a test needs new ones.

- The SessionStart routes carry the checking habit for every task: before writing any number,
  claim, quotation or contribution drawn from a manuscript, brief or data, check it against the
  materials at hand and tell the researcher first what does not hold.
- `is-academic-writer` hard rule 11: writing from a manuscript (an abstract, a cover letter, a
  summary, a response letter) is not a polish, and checks the manuscript first. The Submission
  package route starts with that evidence pass instead of assuming an audit ran.
- `check_numbers.py --results`: numbers in a draft against plain JSON and CSV results files, for
  a folder with no results index; `final-checklist.md` falls back to it.
- `idea-evaluator`, `distill-path.md`: asked to propose a paper's contributions, the session does
  not stop at the path decision; it runs the stake test, novelty against the held and neighbouring
  works, the worth-doing filters and the kill tests on each candidate.

## 0.17.1

- The session routes and `idea-evaluator` also take proposing a paper's contributions from a
  project brief ("what could this paper contribute"), the Distill route. Made before round two
  of the evaluation was frozen, so that its Part B tests a plugin that routes the task
  (`eval/round2/DESIGN.md`).

## 0.17.0

- The SessionStart hook also prints a short route list (`hooks/session-routes.md`): which skill a task
  goes to, and which rule to read whenever platform data or a language-model instrument is involved.
  In the baseline (`eval/baseline/RESULTS.md`) no plugin session invoked a skill, though the skills
  were listed; a logged rerun confirmed it.
- `is-academic-writer` and `gate` no longer point a pre-submission audit at each other: an audit of a
  manuscript and its materials is `is-academic-writer`'s Audit route; `gate` needs a project tracked
  in `RESEARCH_STATUS.md`.
- The Audit route reads `rules/platform-data.md` and `rules/instrument-calibration.md` when the paper
  uses them, and runs `verify_quotes.py` when quoted sources are at hand.

## 0.16.0

- The plugin carries a SessionStart hook (`hooks/hooks.json`, `scripts/session_start.py`) that puts the
  red lines into every session where it is enabled; `tools/install.py` is no longer needed for that.
- Three sub-agents, `research-sop:fetch`, `research-sop:extract` and `research-sop:judge`, fix each
  in-session worker class's model and tools (`rules/workers.md`).
- `evals/`: the baseline audit cases in `claude plugin eval` format, with and without the plugin
  (`eval/baseline/build_evals.py`).

## 0.15.3

- Plugin icon (`.claude-plugin/icon.png`).

## 0.15.2

- New rule file `rules/platform-data.md` (R-PLATFORM): terms read and recorded, minimal collection,
  the communities in the data, sending posts to a hosted model API, deletions, quotation, small
  cells, what is released. A Phase 2 `[user-attest]` row and a Phase 6 `[inspection]` row check it.
- README: update and uninstall. SECURITY: `init_library.py` and MCP servers you add.
- CI runs macOS and Python 3.10 as well, on newer action versions. `CITATION.cff`, a PR template.

## 0.15.1

- `init_library.py` and an empty library template; `verify_quotes.py --ledger` reads a PDF itself
  (`--pdf`); `docs/zotero-obsidian.md`.
- `tools/check_version.py`, run in CI: a changed plugin must have a new version. An installed
  0.15.0 was told it was up to date although the plugin had changed.

## 0.15.0

- First public candidate: plugin-only setup (`scripts/init_home.py`), home template inside the plugin.
- Third-party modules not shipped; project case histories removed from rule text.
- Upstream text removed and rewritten (`THIRD_PARTY_NOTICES.md`). `idea-evaluator`: new machine-learning ruler, capacity check,
  ambition probe and synthetic examples; the paradigm-shift units are gone.
- Venue seeds hold no unsourced figures; rule examples are synthetic; the rule-pilot script is not shipped.
- A first project (blank profile, empty idea log) runs the full path (D-LOGGEDPATH).
- An audit's Coverage line names every route file not read and script not run; a survey's quotes are checked with
  `verify_quotes.py`; kickoff checks that each open question's "Needed by" is a date or "none".
- Scripts print on a legacy console code page (`verify_quotes.py --help` crashed on GBK).
- New rule: a survey prints no number or finding from a work it did not open.
