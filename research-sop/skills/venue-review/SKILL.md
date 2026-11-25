---
name: venue-review
description: >-
  Simulates a venue's peer review of a manuscript, or calibrates a venue: an area chair fetches the reviewer form, builds a calibration set from the venue's recent papers, runs independent reviewers on the anonymized manuscript, then writes meta-review, decision, venue bar table and triage table. Modes: desk (also fit of an existing draft), panel, single, rebuttal-sim, real (you are the reviewer), backtest, calibrate (builds or updates a venue profile). Triggers: 模拟评审, 假装审稿人, 预审, 投前评审, 会不会被拒稿, 这篇投X合适吗, 模拟评审准不准, 校准venue, 建venue profile, "simulate the review", "run the panel", "what will reviewers say", "act as reviewer 2", "would this get in at X", "desk reject check", "does this draft fit X", "calibrate <venue>", or a pasted manuscript plus venue name. Not for a conference session proposal, nor fit before a draft exists (idea-evaluator), nor whether a draft is ready to submit (research-sop:gate).
---

**Paths.** `<plugin>` is this plugin's root, `${CLAUDE_PLUGIN_ROOT}`; `<home>` is the researcher's data folder; `<kit>` is the kit's source checkout, which this skill edits. Take all three from one call, `python "${CLAUDE_PLUGIN_ROOT}/scripts/check_install.py"`, whose `plugin:`, `home:` and `kit:` lines print them (exit 1: the kit is not installed, `<plugin>/rules/decision-rights.md` §5); read no pointer file. `units/`, `templates/` and `workflows/` are this skill's own folders, under `${CLAUDE_SKILL_DIR}`; every script is `<plugin>/scripts/<name>.py`.

<!-- release:begin -->
**Release 0.15.0.** If the research kit block of the user CLAUDE.md names another release, tell the researcher once to restart Claude Code, then go on with the files on disk.
<!-- release:end -->

# Venue review simulation

Treat the manuscript as an anonymous submission to a named venue and produce what that
venue's reviewers would produce. The value is entirely in **independence and
calibration**: reviewers who know nothing about the project, judging against what this
venue actually published in the last two years. Anything that leaks the author's intent or
the project's internal records destroys it.

This skill judges; it does not fix. Repairs go to `is-academic-writer`; project-state
decisions go to `/research-sop:gate`. This file is the only router for the skill: the route
table below names, for each mode, the units to read whole and in order (`units/`, one job
per file).

## When NOT to use this skill

- The draft still has known CRITICAL problems: run `is-academic-writer` "audit" first
  (argument map plus the sloppiness and repetition ledgers). A panel on a
  draft whose faults you already know spends three expensive reviewers rediscovering them.
- You want the paper improved, not judged: `is-academic-writer`.
- No venue named and none inferable: for a finished draft ("which venue should this go to"),
  invoke `idea-evaluator` for the candidates (its venue fit), then desk-screen each on its fetched call (a candidate is calibrated only once it is
  chosen). Otherwise the venue is the researcher's choice and takes D-VENUECHOICE
  (`<plugin>/rules/decision-rights.md` H1): the first venue of the recorded venue chain is
  the working assumption, named in the report; with no chain on file, the candidates are
  listed as above. Review without a venue is taste.

## Hard rules

1. **Independence.** Reviewers receive only the anonymized manuscript packet, the venue's
   form and guidelines, the calibration set, and their own profile and charge. Never
   `RESEARCH_STATUS.md`, the researcher profile, the project profile, an own-papers list,
   the repository path, the reference library's path or pages (`<plugin>/rules/reference-library.md`
   §6d; `<plugin>/scripts/prepare_packet.py` refuses a packet that names the path), gate or audit
   records, the decision log, this conversation, or another reviewer's text. The AC sees the reviews only after all have returned.
   **The prompt is not the whole context.** A reviewer sub-agent spawned from a project
   session is not clean (`<plugin>/rules/workers.md` rule 4): its CLAUDE.md and auto-memory hold exactly what this
   rule keeps out of the prompt (versions, submission ids, earlier verdicts, known
   weaknesses). Independence therefore depends on the run mode: **headless**, the mode that
   delivers it, or **in-session**, which does not (`in-session reviewers, memory inherited`);
   the slate line states it (`slate-design.md` §3). Procedure, command and the interim line: `reviewer-run-modes.md`.
2. **No fabrication.** Every weakness quotes the manuscript (section and sentence, or table
   and cell). Every "missing" says what was looked for and where. No invented references:
   name a real paper or write "the authors should check work on X". No invented venue
   facts: the form and the criteria are fetched (`<plugin>/rules/sop/cross-cutting.md` group 7).
3. **Calibrate, do not idealize.** Judgments of "too thin", "too long", "below the bar"
   name the calibration paper that sets the bar. A standard none of the calibration papers
   meets is not a finding (`<plugin>/shared/calibration-set.md`).
4. **Preserve disagreement.** Real panels disagree. The AC states where reviewers conflict
   and gives its own read of who is right; it never averages scores or smooths the slate
   into consensus.
5. **Venue policy first in `real` mode.** When the user is the actual reviewer, check the
   venue's AI policy before anything else. Most forbid submitting AI-written reviews; some
   forbid uploading the manuscript to an external model at all. If upload is forbidden, do
   not run this skill on that manuscript; say so (an outside policy,
   `<plugin>/rules/decision-rights.md` §5).
6. **Who runs what, and what the slate line states:** `slate-design.md` §3.

7. **Run order for a paper of your own.** Self-audit, then desk, then panel, then draft the
   response with `is-academic-writer`, then rebuttal-sim. If the desk screen returns a likely
   reject, the panel is not run (routing, `<plugin>/rules/decision-rights.md` A2) and the
   report lists that under "Decided without you"; a panel on an out-of-scope paper tells you
   nothing you can use. One panel per major revision, not
   per edit. Before a further panel on a version a panel has already judged, run closure
   (invoke `is-academic-writer`, its Closure row; the stopping rule for repeated panels is
   `<plugin>/rules/writing.md` §3), and run the panel only for an E-code it can test. A
   further read by the same model family finds that family's preferences again: when one is
   needed, change what is read (a readability-only charge, a cold human reader), not how often.
8. **The panel precedes the gate verdict and feeds it.** A panel finds package and design
   defects as readily as prose ones — a missing record-linkage specification is a package fact,
   not a writing one — so a draft-freeze or pre-submission gate signed while the panel is still
   running cannot grade what the panel found. Running the two in parallel for wall-clock reasons
   inverts their dependency; if time is short, run the desk screen in parallel and the panel
   first.

## Context sources (the AC and the packet builder only)

- Researcher facts: `<home>/researcher.md` (researcher profile §Identity
  for the names and affiliation to redact; §Own papers to keep the authors' work out of
  the calibration set).
- Project facts: `./RESEARCH_STATUS.md`, `## Project profile` (§collaborators for the
  other names and affiliations to redact; §venue_profiles for the profile and any pass
  still due).
- Venue facts: `<home>/venues/<venue>.md`; its
  `## Calibration status` block gives the venue's status; with no profile the venue is
  uncalibrated (`<plugin>/rules/venue-calibration.md`).
- Shared rules: `<plugin>/rules/<file>`. `<plugin>/vendor/hkust/<path>` is an
  optional library; each pointer names its fallback.

A fact no file holds follows `<plugin>/rules/decision-rights.md` §3: a missing collaborator
name or affiliation takes D-COLLAB, an empty §Own papers D-OWNPAPERS, a missing venue
profile D-UNCALIBRATED, another empty project-profile field D-PROFILEFIELD. **Blind reviewers receive none of these sources in their
prompt** (rule 1); only the AC and the packet builder read them. What a reviewer inherits
from the harness is settled by the run mode (rule 1), not by the prompt.

**Dependencies.** Required: the plugin's `<plugin>/rules/`, `<plugin>/shared/` (the venue-profile
template, the review severity and paradigm ruler, the response-letter concern types, the
calibration set, the retrieval tools) and `<plugin>/scripts/`; Python with `pypdf` for PDF
packets and `pymupdf` for the calibration measurements. Optional, with a fallback: the
`<plugin>/vendor/hkust/` library (else `stances-and-charges.md` alone). Work that is another
skill's whole job (a closure check, a venue-fit search) invokes that skill.


## Routes

Read the units of the matching row whole, in the order given, skipping any already in
context; each is a file under `units/`. Which mode a request means is D-MODE
(`<plugin>/rules/decision-rights.md`): when two triggers match, the cheaper mode runs first
and the report names the other. Scripts are run as `python "<plugin>/scripts/<name>.py"`.

| Task | The user says | Units, in order | Scripts |
|---|---|---|---|
| Desk screen | "desk check", "desk reject check", "会不会被拒稿", "预审", "投前评审", "does this draft fit X", "would this get in at X", "这篇投X合适吗", a pasted manuscript plus venue name (desk first, panel after it passes); before investing in a panel | `desk-screen.md`, with the fetched CFP and scope page | `scan_submission.py` |
| Panel | "模拟评审", "假装审稿人", "panel", "run the panel", "simulate the review", "what will reviewers say"; three `own-work` reviewers reading the full manuscript, the most expensive operation in the system | `ac-intake-and-packet.md`, `venue-forms.md`, `<plugin>/shared/calibration-set.md`, `expertise-profiles.md`, `stances-and-charges.md`, `slate-design.md`, `reviewer-run-modes.md`, `reviewer-prompt.md`, `<plugin>/shared/meta-review.md`, `panel-record.md`; `<plugin>/shared/two-section-read.md` (the skim path the loaded reviewer's profile carries); `<plugin>/shared/review-severity-and-paradigm.md` (the severity words' instances in a manuscript review; the words are `<plugin>/rules/severity-tags.md`) and `<plugin>/shared/response-letter.md` (the concern taxonomy, W-versus-Q split and triage vocabulary of the hand-off table); the venue profile if it exists; optionally `<plugin>/vendor/hkust/rebuttal-guidance/references/mindset-library.md` (without it, `stances-and-charges.md` alone) | `prepare_packet.py`, `find_calibration.py`, `section_lengths.py`, `sentence_metrics.py`, `isolated_run.py` |
| Single reviewer | "one reviewer", "act as reviewer 2", "as a methods reviewer"; iterating on a section or testing one exposure | `ac-intake-and-packet.md`, `venue-forms.md`, `<plugin>/shared/calibration-set.md`, `expertise-profiles.md`, `stances-and-charges.md`, `slate-design.md`, `reviewer-run-modes.md`, `reviewer-prompt.md`, `panel-record.md` | `prepare_packet.py`, `isolated_run.py` |
| Rebuttal simulation | "will they buy this"; after a response letter is drafted | `rebuttal-sim.md`, `reviewer-run-modes.md`, `<plugin>/shared/meta-review.md` (the AC's restated decision and the triage hand-off), `panel-record.md`, with the prior panel record | `isolated_run.py` |
| Real review | the user is reviewing someone else's paper | `real-review.md`, `expertise-profiles.md`, `venue-forms.md` | |
| Backtest | "would the panel have predicted these reviews", "backtest", "模拟评审准不准"; after a real decision | `backtest.md`, with the panel record's Predictions block and the real reviews; `<plugin>/shared/response-letter.md` for the inventory | |
| Calibrate a venue | "calibrate <venue>", "build the venue profile", "校准<venue>", "<venue>校准", 校准venue, 建venue profile, "建 venue profile"; any venue without a profile (uncalibrated, `<plugin>/rules/venue-calibration.md`); once per venue, again when its call or author kit changes. Calibrating a labeler or an instrument is `<plugin>/rules/instrument-calibration.md`, through research-sop:next | `<plugin>/shared/calibration-set.md`, `calibration-study.md`, `calibration-record.md`, `best-papers.md`; `workflows/README.md` (scripts, args, run order, runtime); `<plugin>/shared/venue-profile-template.md` for a new profile, else the venue profile. After each workflow run, and before any profile line is written, the quote levels are re-checked on the saved result, not taken from the run's own report: `python "<plugin>/scripts/verify_quotes.py" --manifest <the set's manifest> --result <the saved result> --json <out_dir>/quote-recheck.json` (with `--own KEY=PATH` for the own texts) | `calib_measure.py`, `own_text.py`, `disc_screen.py`, `verify_quotes.py`, `digest_result.py`; the workflows through the Workflow tool |

## Output

Everything goes to `outputs/reviews/YYYY-MM-DD_<venue>_<mode>.md`, in English so it can be
quoted in the audit trail; the chat report follows `<plugin>/rules/report.md`,
in the chat language (D-LANG). The panel
record ends with the author triage table, which feeds `is-academic-writer` "response
letter" and the next audit; whether to act on the panel's findings is the researcher's
(H3, H2), reported in the chat report and never asked mid-run.

## The report

<!-- report:begin -->
```
Outcome: what is now true, in one to three sentences; what was not done or not verified.
Needs you: 1. <decision or act only the researcher can take>, default: <what happens if you say nothing>
Decided without you: each default applied, each decision a reader would expect to be asked.
Record: the record's path, or the files changed.
```

At most five lines under "Needs you", most blocking first, numbered 1 to 5 and labelled nothing else. An empty section reads "none". Before asking anything, read the open questions on file: `python "<plugin>/scripts/check_status.py" --questions --project .`.

The rules behind the shape, and where open questions live: `<plugin>/rules/report.md`.
<!-- report:end -->
