---
name: is-academic-writer
disable-model-invocation: true
description: >-
  Use for any text about or drawn from the researcher's own paper, whether or not it is called
  writing: drafting, rewording, shortening or translating a section, abstract, caption or paragraph; a
  cover letter to an editor, highlights, a press release, a post or thread, a lay or funder summary of
  the paper's findings (a progress report on the project is research-sop:next's), a talk abstract; whether wording claims too much; whether a finished draft's contribution is novel
  enough; citations, figures, venue format and length; a graded audit of a manuscript and its
  materials; replies to referees and editors; what to do after a decision letter; the submission
  package. Not for job-application letters or other text that is not about a paper. It checks numbers and claims against the materials before
  it writes. Fields: IS, information science, computational social science, digital humanities,
  ML/NLP. Triggers: "help me write", "polish this", "rewrite this paragraph", "cut it to the page
  limit", "does this overclaim", "audit my draft", "check the manuscript", "reply to R2", "we got
  rejected, what now", 帮我写, 润色, 改一下这段, 压缩篇幅, 投前检查, 回复审稿人, 被拒了怎么办.
---

**Paths.** `<plugin>` is this plugin's root, `${CLAUDE_PLUGIN_ROOT}`; `<home>` is the researcher's data folder. Take both from one call, `python "${CLAUDE_PLUGIN_ROOT}/scripts/check_install.py"`, whose `plugin:` and `home:` lines print them (exit 1: no research-home, and the skill runs standalone, `<plugin>/rules/decision-rights.md` §5); read no pointer file. `units/`, `templates/` and `workflows/` are this skill's own folders, under `${CLAUDE_SKILL_DIR}`; every script is `<plugin>/scripts/<name>.py`.

<!-- release:begin -->
**Release 0.30.0.** If the research kit block of the user CLAUDE.md names another release, tell the researcher once to restart Claude Code, then go on with the files on disk.
<!-- release:end -->

# IS Academic Writing Assistant (parent skill for prose)

Writing parent for IS / iSchool / computational social science / cultural analytics / machine learning and NLP
research. It owns every sentence that goes into a manuscript, a response or a letter. When two
rules pull apart, the precedence ladder of `<plugin>/rules/writing.md` §1 decides. This
file is the only router for the skill: the route table below names, for each task, the
units to read whole and in order (`units/`, one job per file), and the scripts to run. The output
language is `units/delivery.md`'s rule. One idea
underlies everything here: **nothing in the text exists that the author cannot trace.**

## When NOT to use this skill

- No frozen findings yet and the question is what to analyze: `/research-sop:next`.
  Drafting an intro around unfrozen results promises a different paper; warn once, then
  comply if asked.
- A literature survey from scratch: invoke `deep-research`, then bring its verified pool
  here.
- Whether an idea is worth a paper, or which venue fits before a draft exists: invoke
  `idea-evaluator` (its venue fit fetches the venue); a new project then starts with
  `/research-sop:kickoff`, an existing one continues with `/research-sop:next`.
- Whether an existing draft fits a venue, or would clear its desk: invoke `venue-review`
  (desk mode). Its format, length and anonymization against that venue stay here (the
  venue check).
- Whether a draft is ready to submit: `/research-sop:gate` pre-submission, which runs this
  skill's audit and venue check, then `venue-review` desk and panel.
- Plotting code: load `dataviz` for the visual system; `units/exhibit-design.md` and
  `units/figure-rules.md` decide what the chart must say.

## Context sources

- **Researcher profile**, `<home>/researcher.md` (spine, commitments,
  portfolio, own papers); cite as "researcher profile §<Section>", and read by section
  (`<plugin>/rules/data-homes.md`, "Reading one section").
- **Project profile**, the `## Project profile` block of `./RESEARCH_STATUS.md` (paradigm,
  papers, venue chain, which venue profiles apply and any pass still due,
  collaborators); cite as
  "project profile §<field>".
- **Venue profile**, `<home>/venues/<venue>.md`, created from `<plugin>/shared/venue-profile-template.md`;
  cite its numbers as "venue profile §param <key>". Current venue facts are fetched
  (rule 7).
- **Shared modules**: `<plugin>/rules/<file>`; the optional HKUST library is
  `<plugin>/vendor/hkust/<path>`.

A fact no file holds follows `<plugin>/rules/decision-rights.md` §3; it is never
guessed and never taken from another project's memory.

## Dependencies

| Dependency | Used for | If absent |
|---|---|---|
| `<plugin>/vendor/hkust/` library | phrasebank, mindset library, figure paradigms | optional; each pointer names its fallback |
| Python 3 with `pymupdf` and `pypdf` | the scripts in `<plugin>/scripts/` on PDF input | a PDF is reported unread, never passed as clean; pass extracted `.txt` instead |

## Hard rules (every task)

1. **Never fabricate.** Every claim comes from the user's files, this conversation,
   verified retrieval, or uncontroversial field knowledge; model memory is never a
   source. `units/evidence-sources.md` defines the evidence hierarchy L0–L4, the
   write-time provenance check, and the IS red-flag families; read it before prose that
   carries numbers, dates, instrument detail, or characterizations of prior work. Exception:
   in a polish the user's own draft is L1 for its own content, so the unit is read
   only if the polish would introduce numbers or claims not already in the draft.
2. **Placeholders by mode.** Draft mode (default) uses the SOP's flags `[VERIFY: ...]`,
   `[CITE: ...]`, `[UNREAD: ...]`, `⟨slot⟩`, never with an invented value beside them.
   Final mode (submission-ready, camera-ready, "no placeholders", "final mode") has zero
   bracketed tags, for the rest of the session once set;
   a sourceless claim is searched, rewritten, or deleted. Settle the mode once; if unstated,
   assume Draft and list it under "Decided without you" (`<plugin>/rules/decision-rights.md` D-MODE).
3. **No AI-tell prose; claims no stronger than the evidence.** Every route that delivers
   prose names the bans and the final-pass checklist, and the checklist runs before the
   prose leaves; a route reads what its row names, and no more.
4. **Meaning preservation when polishing.** Pure language edits are free; an edit that
   might change scientific meaning is not made, or is made and shown as a before/after
   pair. When unsure, treat it as the second class. Small edit over big, no edit over
   small; a deep rewrite is proposed, not performed. Both are the researcher's
   (`<plugin>/rules/decision-rights.md` H3, D-WORDING), delivered per `units/delivery.md`
   without a per-edit "shall I apply this?".
5. **Follow the research SOP** (`<plugin>/rules/sop/`: `phase-5.md`, `track-d.md`,
   `cross-cutting.md`). Read `./RESEARCH_STATUS.md` and its project profile before any
   route but a polish of an excerpt, which needs neither file. If
   there is no status file, the Scope-settle defaults apply, are listed under "Decided
   without you" (`<plugin>/rules/decision-rights.md` A2, D-SCOPE), and the report's Outcome
   names `/research-sop:kickoff`. Without the SOP layout, the Evidence Map
   (`units/evidence-sources.md` §2) is the results index and number trace, the latest audit
   is the gate record, and
   `outputs/` is created on first write.
6. **Citations are verified by a separate verifier** when a draft carries three or more, is a
   full section set, or is in Final mode: `units/citation-verification.md` (an in-session
   check, `<plugin>/rules/workers.md` §2). The discipline never degrades; only the
   mechanism does, and any degradation is disclosed.
7. **Venue facts are fetched, never recalled:** `<plugin>/shared/venue-requirements.md`.
8. **Readable, coherent, economical, by construction; the argument closes in the abstract,
   introduction and discussion.** The rule: `units/closure-and-stake.md` §1; the claim
   placement map is `units/placement-map.md`.
9. **Every paper lands on a societal stake.** The rule, with its data-essay and method-paper
   mappings: `units/closure-and-stake.md` §2.
10. **The insight comes before the data; the evidence decides the claim.** Asked to
    build a paper around results already in hand, or to find their story, follow
    `<plugin>/rules/insight-card.md`: first name the
    question the study asked and draft the insight card (claim, what would refute it, the
    strongest other explanation) as a marked draft (`<plugin>/rules/decision-rights.md` H3,
    D-WORDING), then choose the headline by what the design supports.
    Never weaken, hedge or label a finding for when it was found.
11. **Writing from a manuscript checks it first.** New prose that restates a manuscript's
    numbers, claims or contribution (an abstract, a cover letter, a summary, a response letter,
    slides) is not a polish: the draft is not the source of its own numbers. Before writing,
    check what the new prose will carry against the materials at hand: numbers against the
    results, data and log files (a job's log ends with its completion line), quotations against
    their sources, citations against the held works, claims against the design and the
    preregistration, the contribution against the held works and the neighbouring fields they
    cite. Tell the researcher first what does not hold, and do not carry it into the
    deliverable. An audit of this draft already on record serves, with its open items. Rule 1's
    polish exception still holds for an excerpt that comes without materials.
    The materials are every file in the folder, not a sample of them: list the folder, then
    open each file whole before writing, the codebook, the instrument and its consent text,
    every held reference, every quoted source and every data file, and each log from its first
    line, since a log's header records how the job was set up and its tail only whether it
    ended. A file read by its name, its first lines or its last lines has not been checked.
    In the reply, name any file left unopened and why, so the researcher sees what was not
    checked.

## Scope settle (once, quietly)

| Setting | Options | Default |
|---|---|---|
| Granularity | paragraph / section / full draft / data essay | what the user pasted or named |
| Paradigm (by method) | computational-quantitative / experimental ML-NLP / qualitative-interpretive / mixed / design science / data paper | project profile §paradigm, else computational-quantitative; a quantitative project whose contribution is a method, model, training recipe or benchmark reads experimental ML-NLP (`<plugin>/shared/review-severity-and-paradigm.md` §2; an evaluation or audit of models stays computational-quantitative) |
| Mode | Draft / Final | Draft |
| Venue | any; fetched, not recalled | project profile §venue_chain: its first venue, marked as the working assumption; with no chain, venue-neutral (`<plugin>/rules/decision-rights.md` D-VENUECHOICE) |
| Venue mode | conference / journal / data venue | from the venue; until a venue is chosen, scaffold and outline only (`<plugin>/shared/venue-type.md` §2, `<plugin>/shared/two-section-read.md`) |

A setting the request and the project's files do not settle takes its default above and is
listed under "Decided without you" (`<plugin>/rules/decision-rights.md` D-SCOPE, D-MODE);
whether there is a draft is read from the project's files, not asked.

## Routes

Read the units of the matching row whole, in the order given, skipping any already in
context; each is a file under `units/`. Where a row marks the venue profile required, a
missing one means the calibration study runs first
(`<plugin>/rules/venue-calibration.md`, `<plugin>/rules/decision-rights.md` D-UNCALIBRATED;
the study is `venue-review` calibrate mode, invoked); where a row says "if it exists", a missing
profile is an uncalibrated venue and the row runs on. Scripts are
run as `python "<plugin>/scripts/<name>.py"`.

| Task | The user says | Units, in order | Scripts |
|---|---|---|---|
| Scaffold a paper | "I have an idea", "structure this paper" | `scaffold-and-outline.md`, `sop-integration-map.md`, `<plugin>/rules/writing.md`, `readability.md`, `closure-and-stake.md`, `placement-map.md`, `section-introduction.md`, `evidence-sources.md`, `results-claims.md`; with the venue mode open, `<plugin>/shared/venue-type.md` and `<plugin>/shared/two-section-read.md`; with a venue known, `budget-measure.md` and `budget-allocate-and-check.md`. Also `<plugin>/rules/spine-and-logic-chain.md` | `section_lengths.py` |
| Outline | "flesh out the sections", bullets pasted | `scaffold-and-outline.md`, `closure-and-stake.md`, `placement-map.md`, `section-introduction.md`, `section-related-work.md`, `section-methods.md`, `section-results.md`, `section-discussion-conclusion.md`, `section-title-abstract.md`; a data paper reads `section-data-paper.md` in place of the middle four | |
| Draft a section | "write / draft [section]", "help me write", 帮我写, "figure-first" (exhibit-first Results) | `draft.md`, `<plugin>/rules/writing.md`, `readability.md`, `closure-and-stake.md`, `evidence-sources.md`, `results-claims.md`, `prose-bans.md`, `prose-positive.md`, `coherence-and-economy.md`, `placement-map.md`, the section's own unit (`section-introduction.md`, `section-related-work.md`, `section-methods.md`, `section-results.md`, `section-discussion-conclusion.md`, `section-title-abstract.md` or `section-data-paper.md`), `delivery.md`, `final-pass-checklist.md`; a Results section adds `exhibit-design.md`, `figure-rules.md`, `figure-audit.md`, and `statistical-reporting.md` when it reports tests, estimates or model fit; the venue profile is required. On a paper whose home Status reads rejected, desk-rejected or withdrawn and whose decision record names no route, `decision-triage.md` runs first, for its routes; the route is the researcher's (`<plugin>/rules/decision-rights.md` H1, D-VENUECHOICE), so nothing is drafted for a venue the researcher has not chosen | `sentence_metrics.py` |
| Track D data paper | a dataset-as-contribution project; "compliance table"; before the essay, codebook or release is drafted | `data-paper.md` with the venue profile (required) and the study's fetch note; then the Draft a section row with `section-data-paper.md` | |
| Polish an excerpt (under about 400 words) | prose pasted + "polish", "polish this", 润色, "rewrite", "de-AI", "translate"; "de-ai this" alone runs every step but restructures nothing (step 2 reports); "别改意思", "don't change the meaning": the strict class, language edits only, every possible change of meaning shown as a before/after pair and left to the author, "rewrite this paragraph", 改一下这段 | `polish.md`, `prose-bans.md`, `coherence-and-economy.md`, `<plugin>/rules/writing.md` (§2, the sentence-level readability rules), `final-pass-checklist.md`, `delivery.md` | |
| Polish a section, or translate Chinese into English | the same phrases, on a section or more | `polish.md`, `prose-bans.md`, `prose-positive.md`, `coherence-and-economy.md`, `final-pass-checklist.md`, `<plugin>/rules/writing.md`, `readability.md`, `delivery.md`; optionally `<plugin>/vendor/hkust/paper-polish/references/academic-phrasebank.md` (without it, the hedge and verb guidance of `prose-positive.md` serves) | |
| Venue check | "submit to X", "check format and length for X", "cut it to the page limit", 压缩篇幅 | `venue-check.md`, `<plugin>/shared/venue-requirements.md`, `<home>/venues/seeds.md`, the venue profile if it exists (calibrated bar and sentence ceilings), the fetched CFP; `budget-measure.md` and `budget-allocate-and-check.md` for the length table; `<plugin>/shared/retrieval-tools.md` and `<plugin>/shared/venue-reconnaissance.md` for fetch fallbacks | `section_lengths.py`, `sentence_metrics.py` |
| Audit or rev2 | "rev2", "audit my draft", "review this", "check the draft", "audit it before we submit", "check the manuscript", 投前检查; a manuscript folder with its results, sources or references | `<plugin>/shared/review-severity-and-paradigm.md`, `review-argument-ledgers.md`, `review-readability-tests.md`, `discussion-screen.md`, `review-dimensions.md`, `review-output.md`, `<plugin>/rules/writing.md`, `readability.md`, `closure-and-stake.md`, `prose-bans.md`, `prose-positive.md`, `final-pass-checklist.md`, `figure-audit.md`; `statistical-reporting.md` when the paper reports tests, estimates or model fit; `<plugin>/rules/platform-data.md` when it uses posts, comments, user records or logs from a platform or archive (its §4 is the checklist); `<plugin>/rules/instrument-calibration.md` when a language model labels, rates or simulates people; the venue profile if it exists; optionally `<plugin>/vendor/hkust/pre-submission-reviewer/references/grammar-rules.md` for grammar findings | `sentence_metrics.py`, `disc_screen.py`, `section_lengths.py`, `find_calibration.py`, `check_stats.py`, `check_numbers.py`; `verify_quotes.py` when quoted sources are at hand |
| Claim calibration | "does this overclaim", "calibrating claims", "is this claim too strong"; a claim, a findings paragraph or an abstract pasted to check its strength against its evidence | `results-claims.md` (the results gates), `<plugin>/shared/hedge-ladder.md`, `prose-bans.md` (claim inflation), `final-pass-checklist.md` before a rewritten claim leaves; where the text reports statistics, run the two scripts on it | `check_stats.py`, `check_numbers.py` |
| Write from the paper for another audience | a press release, highlights, a post or thread, a lay or funder summary of the paper's findings (a progress report on the project is `next`'s Brief row), a talk abstract, "write it up for the lab website", 写个新闻稿, 写个通俗版 | hard rule 11 first: `evidence-sources.md`, `results-claims.md`, with `check_numbers.py` (`--index` on the results index, or `--results` on the results and data files) and `verify_quotes.py` against the sources; then `<plugin>/rules/writing.md`, `readability.md`, `prose-bans.md`, `delivery.md` | `check_numbers.py`, `verify_quotes.py`, `sentence_metrics.py` |
| Check an abstract | "check my abstract", 看看摘要 | `section-title-abstract.md`, `<plugin>/rules/writing.md`, `readability.md`, `prose-bans.md`, `final-pass-checklist.md`, `delivery.md` | `sentence_metrics.py` |
| Is the contribution novel enough | "is the contribution novel enough", 创新点够不够 | `review-dimensions.md`, running only its evidence dimension's novelty audit, `<plugin>/rules/novelty-audit.md` in draft mode | `isolated_run.py` |
| Logic check | "logic check" | `closure-and-stake.md`, `review-argument-ledgers.md`, `review-readability-tests.md`, `discussion-screen.md` | `sentence_metrics.py`, `disc_screen.py` |
| Closure | "还要不要再改", "closure", "can I stop"; after any review round; before the submission package | `revision-closure.md`, `<plugin>/rules/writing.md` §3 (when revision stops), with the open items from the audit and panel records | |
| Panel | "panel [venue]", "模拟评审" | none: invoke `venue-review`, which owns the simulation and hands back a triage table for Respond. The audit runs first; a panel on a draft with known CRITICALs wastes three reviewers | |
| Decision letter | a decision letter, "we got rejected, what now", 被拒了怎么办 | `decision-triage.md` (run the day the letter arrives, asked or not), `<plugin>/shared/response-letter.md`; then the next target's venue profile and fetched call | `<plugin>/scripts/check_status.py` |
| Respond to reviews | reviews pasted, "reply to R2", 回复审稿人, rebuttal or resubmission due | `<plugin>/shared/response-letter.md`, `prose-bans.md`, `final-pass-checklist.md`, `delivery.md` (the prose delivered); `<plugin>/shared/venue-type.md` when the venue mode is not obvious; optionally `<plugin>/vendor/hkust/rebuttal-guidance/references/mindset-library.md` | |
| Exhibits | "design / check figure N", "caption for" | `exhibit-design.md`, `figure-rules.md`, `figure-audit.md`, `<plugin>/shared/venue-requirements.md` (the format authority the figure rules cite); for a caption, `prose-bans.md`, `final-pass-checklist.md`, `delivery.md` (the prose delivered); load `dataviz` before any plotting code; for a Figure 1 or pipeline overview, optionally `<plugin>/vendor/hkust/figure-designer/references/motivated-example.md` and `<plugin>/vendor/hkust/figure-designer/references/solution-overview.md` | |
| Submission package | "package", "anonymize", "cover letter"; one week before the deadline; a Track D release | first the evidence pass of hard rule 11: with no audit of this draft on record, the Audit route's evidence checks (`evidence-sources.md`, `results-claims.md`, `statistical-reporting.md` when it reports tests, `<plugin>/rules/platform-data.md` and `<plugin>/rules/instrument-calibration.md` when they apply), with `check_numbers.py` (`--index` on the results index, or `--results` on the results and data files when there is none) and `verify_quotes.py` against the sources; then `anonymize-secrets-repro.md`, `venue-statements.md`, `final-checklist.md`, `prose-bans.md`, `final-pass-checklist.md`, `delivery.md` (the prose delivered), `<plugin>/shared/venue-requirements.md`, `<home>/venues/seeds.md`, the venue profile if it exists, the fetched CFP | `scan_submission.py`, `cite_keys.py`, `check_numbers.py`, `<plugin>/scripts/check_status.py` |
| Statistical reporting | "check the statistics"; before a draft freeze; reviewing someone else's quantitative paper (with `venue-review` real mode) | `statistical-reporting.md` | `check_stats.py` |
| Citation verification | "verify citations"; hard rule 6 | `citation-verification.md` | `cite_keys.py` |
| Section budget | "budget [venue]" | `budget-measure.md`, `budget-allocate-and-check.md`; build or refresh `outputs/section_budget_<venue>.json`, then report section, budget, actual, ratio | `section_lengths.py`, `calib_measure.py` |

## Delivery

Every deliverable follows `units/delivery.md`; chat language: decision-rights D-LANG (the
preferences file).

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
