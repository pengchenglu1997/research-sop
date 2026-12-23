---
name: deep-research
disable-model-invocation: true
description: >-
  Use whenever the question is what published research says: what is known or disputed about a
  question, who has studied something, how others measure it, the evidence behind a common claim,
  finding the references a claim or contribution needs and taking them apart, which papers on a list
  to read first; also what labs and companies report (technical reports, system cards, talks). Fixes
  the questions, searches from opposed standpoints, verifies every citation for existence and support,
  and writes an argued survey with conflicts and gaps. For scholarly literature, prefer it to a
  general web-research skill. Triggers: "what do we know about X", "who else has studied X", "find the
  references", "survey the literature on X", "which of these should I read", "what do top labs or
  companies do about X", 文献综述, 找文献, 筛一下这批论文.
---

**Paths.** `<plugin>` is this plugin's root, `${CLAUDE_PLUGIN_ROOT}`; `<home>` is the researcher's data folder. Take both from one call, `python "${CLAUDE_PLUGIN_ROOT}/scripts/check_install.py"`, whose `plugin:` and `home:` lines print them (exit 1: no research-home, and the skill runs standalone, `<plugin>/rules/decision-rights.md` §5); read no pointer file. `units/`, `templates/` and `workflows/` are this skill's own folders, under `${CLAUDE_SKILL_DIR}`; every script is `<plugin>/scripts/<name>.py`.

<!-- release:begin -->
**Release 0.30.0.** If the research kit block of the user CLAUDE.md names another release, tell the researcher once to restart Claude Code, then go on with the files on disk.
<!-- release:end -->

# Deep Research

## Overview

The deep-research skill takes a topic or a frozen brief and surveys the research on it. It fixes the questions, searches from opposed standpoints, confirms that each work exists and says what is claimed of it, and groups the works by idea. It then compares results, explains conflicts and reviews its own draft. The product is an argued survey, not a list of summaries. Its conclusions follow from checked sources, and it states plainly what the evidence cannot settle.

This file is the only router for the skill: the route table below names, for each mode, the
units to read whole and in order (`units/`, one job per file).

## Not this skill

- Whether an idea deserves the work: `idea-evaluator`.
- Writing or editing a manuscript: `is-academic-writer`.
- Finding one or two papers: an ordinary search. Use this skill for depth or, in triage mode, to sort a list.

## Capability check

- **Literature search**: prefer a scholarly search tool, then web search, then the open APIs of Crossref,
  OpenAlex, Semantic Scholar, arXiv or DBLP; each counts as the web system (`<plugin>/rules/external-systems.md`
  X-WEB). If none works, decline the survey and say why; memory is not a substitute.
- **Sub-agents**: if available, every
  search perspective runs as its own agent, in a context separate from the
  other perspectives but not clean (`<plugin>/rules/workers.md` rule 4), so a
  perspective can be steered by the project's recorded conclusions (the same
  leak `<plugin>/rules/workers.md` rule 4 names for every in-session worker; a
  headless run from a temporary directory outside every project and outside
  the home directory, with its flags, avoids it).
  Until one is used, the delivery note says "perspective agents ran
  in-session, memory inherited". If there are none, work through the perspectives one after another.
  Worker class: a perspective agent searches and returns cards with verbatim
  quotes or COULD NOT OPEN, which the verification stage re-reads, so it is
  an `extract`-class worker; synthesis and the answers to the research
  questions are `judge`-class (`<plugin>/rules/workers.md`).
- **Blocked pages**: `<plugin>/rules/behaviour-rules.md` rule 6
  (D-BLOCKED); grading and hand-off: `citation-protocol.md`.

## Context sources

A survey needs no project. When it serves one (Phase 1 of the research SOP,
or the groundwork for a paper's related work), facts come only from these
places, never from another project's memory:

- **Project**: project profile §one_line and §lines in `./RESEARCH_STATUS.md`
  (what the survey is for), and the project's `Reference/` library with its
  `Reference/README.md` (works already held). A fact no file holds follows
  `<plugin>/rules/decision-rights.md` §3: an empty §lines takes D-SPINE, an
  empty §one_line D-PROFILEFIELD.
- **Researcher**: `<home>/researcher.md`, read by section (`<plugin>/rules/data-homes.md`,
  "Reading one section") by the
  tech-inspiration mode only (researcher profile §Spine, §Methodological
  commitments).
- **Shared modules**: `<plugin>/rules/literature-protocol.md` (the SOP's Phase-1
  literature rules and grades), `<plugin>/rules/reference-library.md` (naming, intake and
  the verbatim-quote file for anything filed in `Reference/`),
  `<plugin>/rules/behaviour-rules.md` (conditions on delegated search and verification).

**Serving a project.** The venue community's literature is searched first; every
positioning claim rests on a PDF in hand; anything downloaded lands in `Reference/` the same
session (`<plugin>/rules/reference-library.md`); this skill's citation grades map to
`<plugin>/rules/literature-protocol.md`.

## Bracketed notes

`[unconfirmed: ...]` belongs in survey reports only, never in a manuscript (`citation-protocol.md`, "What stays out").

## Output language

The report is a record, so it is written in the language the researcher
keeps records in (the preferences file, `<home>/preferences.md`;
English when none is recorded); the chat summary follows the language of the
request. If the user names a language, use it. Chinese reports leave technical
terms in English, set off by single spaces.

## Delivery

Save a full survey as one Markdown file, tables and references included; answer a small
literature question in chat. Weaker means (perspectives run serially, weaker
retrieval for some literature, blocked fetches graded INCONCLUSIVE,
perspective agents run in-session with the project's memory inherited rather
than headless) are disclosed in a short note. The chat report follows
`<plugin>/rules/report.md`.

## Routes

Read the units of the matching row whole, in the order given, skipping any already in
context; each is a file under `units/`. Scripts are run as `python "<plugin>/scripts/<name>.py"`.

| Task | The user says | Units, in order | Scripts |
|---|---|---|---|
| Survey | "survey the literature on X", "what is known and disputed about X", "map this field", "related-work groundwork"; the groundwork for a paper's related work (SOP Phase 1), "what do we know about X", "who else has studied X", "find the references", 文献综述, 找文献 | `research-brief.md`, `search.md`, `citation-protocol.md`, `synthesis.md`, `report-form.md` (with `<plugin>/shared/hedge-ladder.md`), `checks.md` (a failure in its Sources check sends the work back to `search.md`) | `verify_quotes.py` on the report's quotes (`citation-protocol.md`, "Support") |
| Triage a list | "which of these should I read", "triage these papers", 筛一下这批论文; a list that already exists (a new preprint batch, a venue's proceedings or accepted-papers page, a report's bibliography, a colleague's reading list). Not for finding papers on a topic (the Survey row, or a scoped search that then hands its list here), nor for deciding what a paper shows (a close read, a matrix row) | `research-brief.md` only when no brief is frozen; `triage.md`, `citation-protocol.md`; none of the checks runs | |
| Tech-inspiration scan | "what do top labs or companies do about X"; technical reports, system cards, important talks, industry research (SOP Phase 1, optional) | `tech-inspiration-setup.md`, `tech-inspiration-streams.md`, `tech-inspiration-agent-rules.md`, `tech-inspiration-reading.md`, `tech-inspiration-outputs.md`; `workflows/README.md` (runtime, the three modes, args). After the read mode, the quote levels are re-checked on the saved cards, not taken from the run's own report: per card, `python "<plugin>/scripts/verify_quotes.py" --text r<rank>=<the entry's txt> --result <the card file> --json <out_dir>/quote-recheck/rank-<NN>.json`; a lesson is used at the level this re-check gives | `verify_quotes.py`, `check_numbers.py`; `workflows/tech-inspiration.js` through the Workflow tool |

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
