# Research-SOP

**Computational social science from an initial question to a pre-submission package.** [中文说明](README.zh-CN.md) · [Skill entry](research-sop/skills/research-sop/SKILL.md) · [Runnable example](examples/connected/README.md)

Start with an idea, a file, a paper or a reviewer comment. Ask a focused question or commission the entire paper. The assistant writes editable prose and code, checks its claims against evidence, revises the draft and prepares local files for the author's decision. No submission is performed.

> I have book recommendation logs. Can we infer a stable reader profile? Analyze what the records support, draft the paper and compare two venues. Keep unresolved assumptions visible.

## Start from source

For Codex, use the folder [research-sop/skills/research-sop](research-sop/skills/research-sop/) or build a standalone copy with the verification tools included.

```
python tools/pack_skill.py research-sop.zip
```

Extract the single research-sop folder into your chosen skills directory without replacing existing work. The skill name is `$research-sop`. For Claude use the plugin folder from this revision and the command `/research-sop:research-sop`. A marketplace installation can still point to a previous release. Python 3.10+ runs the local record and delivery helpers. PDF extraction and scanning use the packages in `tools/requirements.txt`. A model, appropriate data access and project-specific analysis or rendering tools are needed for the corresponding work.

| View | What it connects |
|---|---|
| Today | Latest decisions, changed artifacts, affected passages and open questions |
| Questions | Theory, rivals, scope, consequences and predictions |
| Studies | Protocols, original data, executed analyses, results and limitations |
| Papers | Draft versions, linked inferences, reviews, candidate venues and track requirements |
| Library | Verified sources, methods, instruments and official venue facts |

Choose a target whenever it helps. Leave it blank to continue research and drafting. The [production guide](research-sop/skills/research-sop/references/production.md) covers deliverables. The [workspace guide](research-sop/skills/research-sop/references/workspace.md) explains optional records. The [handoff guide](research-sop/skills/research-sop/references/publication.md) distinguishes a working package from a reviewed candidate. The helpers check files and links. The researcher evaluates scientific judgments and approves the final version.

Existing projects keep their original records. Use the older commands explicitly to continue their agreed procedures. The evaluation results later on this page describe those earlier releases. They do not measure the current architecture.

## Verification tools

## Try it in two minutes (no Claude session needed)

Two planted defects in `examples/demo/`: a p-value that does not match its own t statistic,
and a quote that is not in its source.

```
git clone https://github.com/pengchenglu1997/research-sop
cd research-sop
pip install -r tools/requirements.txt
python research-sop/scripts/check_stats.py examples/demo/draft.md
python research-sop/scripts/verify_quotes.py --text src=examples/demo/source.txt --quotes examples/demo/quotes.json --all
```

```
1 file(s), 1 statistic(s) read: inconsistent 1
examples/demo/draft.md:3  [inconsistent] t  t(28) = 2.10 ... p = .001 | reported p = .001 | recomputed p = .0449 | no rounding of the printed statistic gives the printed p
[FOUND] src (1): Human annotations provide crucial protection against false positives.
[NOT_FOUND] src (2): LLM annotation is always safe to use without validation.
      0/4 six-word windows; longest run 1/9 words
2 quotes: FOUND 1, LOOSE 0, PARTS 0, WINDOW 0, NOT_FOUND 1; not verbatim 1
```

Both exit non-zero, so they work as CI gates on a manuscript repository. A related check,
`check_stats.py --grim 3.50 25`, tells you whether a mean of 3.50 from 25 one-item responses
is even attainable (it is not: the nearest attainable means are 3.48 and 3.52).

## Marketplace and optional compatibility setup

Needs the Claude Code CLI, Python 3.10+ and git. Two steps inside Claude Code, one in a shell:

```
/plugin marketplace add pengchenglu1997/research-sop
/plugin install research-sop@research-sop
```

The following optional setup supports the older commands. To keep a profile,
preferences, an idea log and venue profiles across projects, create the data folder once. The
plugin prints the exact command when a skill runs without one; it looks like this:

```
python <plugin folder>/scripts/init_home.py --dry-run     # shows what it would create
python <plugin folder>/scripts/init_home.py
```

`init_home.py` makes a `research-home` folder (your profile, preferences, idea log, venue
profiles and records; a git repository; never overwritten) and writes one pointer line,
`~/.claude/research-home`. It touches nothing else: no settings, no `CLAUDE.md`. Install the
Python helpers the scripts use with `pip install pymupdf pypdf`. Then, in a research project:

```
/research-sop:kickoff        # freeze a brief, record the idea audit, create RESEARCH_STATUS.md and the project's folders
/research-sop:next           # where am I, what needs no decision from me, what does
```

**Optional: Zotero and Obsidian.** No MCP server is bundled. `docs/zotero-obsidian.md` shows how to
connect a Zotero MCP server and how `init_library.py` makes a literature library you can open in
Obsidian.

The plugin puts the ten red lines into every session where it is enabled, through a
SessionStart hook (`research-sop/hooks/hooks.json`); it edits none of your files.

**Optional hardening.** `python tools/install.py` (from a clone of this repository) also registers
two guard hooks in `~/.claude/settings.json` and adds the red lines to `~/.claude/CLAUDE.md`,
so sessions where the plugin is not enabled carry them too. It saves a backup of each file
first; read `--dry-run` before you run it.

## Update and uninstall

Claude Code updates a plugin only when its version number changes; every release here bumps it.
In a shell:

```
claude plugin marketplace update research-sop
claude plugin update research-sop@research-sop
```

Restart Claude Code afterwards. To remove the plugin:

```
claude plugin uninstall research-sop@research-sop
claude plugin marketplace remove research-sop
```

Uninstalling leaves your data alone: the `research-home` folder, a literature library if you made
one, and their pointer files `~/.claude/research-home` and `~/.claude/library-root`. Delete them
yourself if you want them gone. If you ran `tools/install.py`, remove its hook from
`~/.claude/settings.json` and its two blocks from `~/.claude/CLAUDE.md` by hand, or restore the
backups it made next to them (`settings.json.pre-kit-<date>`, `CLAUDE.md.bak-kit-install`).

## Explicit compatibility commands

| Skill | Use it when |
|---|---|
| `kickoff` | a new project: research brief, project profile, idea audit as the first gate |
| `next` | resuming: reconciles the status file with what is actually on disk and routes you |
| `gate` | "can we freeze this?": tagged phase and stage gates (data delivery, instrument freeze, analysis freeze, pre-submission), each item marked `[inspection]`, `[attestation]` or `[user-attest]` |
| `idea-evaluator` | before building: who cares, fatal flaws, venue fit, closest prior work; a "grill" mode for finding the angle |
| `deep-research` | a literature survey: each citation is checked and graded, and a work that was not opened may not supply a finding |
| `is-academic-writer` | drafting and auditing prose, claims calibrated against the evidence, response letters |
| `venue-review` | simulated peer review, and a calibration study that measures a venue's accepted papers before you write |
| `retro` | after a failure: grades the lesson and drafts the rule change (applied in a source checkout; otherwise kept in your data folder) |
| `sop` | read-only view of the process |

Under them: `rules/red-lines.md` (ten things the assistant never does, such as presenting an
unopened paper's title as evidence), `rules/decision-rights.md` (what the assistant may do
alone and when it must stop for you), and `rules/workers.md` (which job goes to a script, a
small model, or a large one, and why).

## Specialist assets in the full plugin

| Your situation | What the kit gives you |
|---|---|
| An LLM labels your text data | `rules/instrument-calibration.md`: a human gold set, an "exam the exam" step, a cheapest-model pilot, iteration against gold before a freeze, a stimulus-leak audit, and a calibration report the paper can cite |
| The model is the thing you measure | the same file, section 8, and a rule that a comparison must be a real comparison |
| Platform or archive data | `rules/identification-and-access.md`: record what access you had, and what each access tier lets you claim; `rules/platform-data.md`: terms, quotation, deletions, sending posts to a model API, what is released |
| A claim about a population from a convenience source | the idea audit's flaw catalogue (F1-F10) and the gate that stops a claim the design cannot carry |
| Numbers in the draft | `check_numbers.py` (draft against results file), `check_stats.py` (recomputed p, GRIM), `number_sentences.py` |
| Citations | `verify_quotes.py` and `cite_keys.py`; the rule that a title or DOI licenses nothing without the opened text |
| Pre-registration and forking paths | `rules/preregistration.md`, and the framework and analysis freeze gates |
| A venue with its own norms (ICWSM, CHI, CSCW, FAccT, JASIST ...) | `venue-review` calibrate mode: measure the venue's accepted papers, then write to them |

## What we have and have not shown

Read this before you rely on it.

- It is one researcher's system, developed over one field, with rules added
  after specific failures. Whether the gates catch defects better than a careful person
  **has not been measured here**.
- **One baseline, and it did not favour the plugin** (`eval/baseline/`, design fixed before the runs). On a
  pre-submission audit of three synthetic manuscripts with 96 planted defects over 27 runs, a session
  without the plugin found 97%, one given a short checklist in its prompt 100%, and one with the
  plugin 98%, with similar false alarms. The defects were too easy to separate the conditions, and
  no plugin skill appears to have run: enabling the plugin put its red lines in context, but its
  rules reach a session only through a skill. Since 0.17.0 the hook also routes tasks to skills; in a
  three-run check every plugin session then invoked the audit skill and read the platform-data rule
  (`eval/baseline/REACH-CHECK.md`; a check that the rules arrive, not that they help).
- **A second round also went against the plugin** (`eval/round2/RESULTS.md`, design and criteria fixed
  before the runs, changes logged). Asked to audit harder manuscripts, a session without the plugin
  still found all 48 hard defects in a pilot. Asked instead only to write a cover letter, it raised
  70% of the manuscripts' problems unprompted; a session told in one sentence to be careful raised
  86%, one with the plugin 79%, and one told to use the plugin's writing skill 61%. Asked to propose
  a paper's contributions, the plugin's proposals were judged good less often than the reminder's
  (28% against 39%) and fell into a planted trap more often (2 against 0 of 18). The skills were
  invoked and their routes followed, but those routes (a submission package; choosing an idea's
  path from a researcher profile) do not check the evidence, and sessions that followed them read
  less of the materials (`eval/round2/DIAGNOSIS.md`).
- **A third round, after fixes, still did not pass the reminder** (`eval/round3/RESULTS.md`, new
  materials and wordings, design fixed before the build). With 0.18.0, writing a cover letter, an
  abstract or a press release, a session with the plugin raised 76% of the problems against 77% with
  the one-line reminder and 58% with neither, and carried more into the text (8% against 4%); told to
  use the writing skill it raised 83%. Proposing contributions, 44% of the plugin's proposals were
  judged good against 50% of the reminder's. By the criteria fixed in advance both still count
  against the plugin; the gap narrowed from round two. The sessions read the materials more, but
  none ran the plugin's checking scripts.
- **Trial runs** with planted defects, failures included, are in `examples/trial/`. There was no run
  without the plugin, so they show that it runs, not that it helps.
- Before those, the only measurements were two small runs in `research-sop/rules/workers.md` (section 4): a
  manuscript audit with eight known defects, and one paper's calibration cards. They decided
  which model handles which job; they do not show that the kit improves integrity.
- A rule here is a rule a model is asked to follow. Only the scripts enforce anything. Where a
  check cannot be scripted, a gate item is tagged `[attestation]` or `[user-attest]` and says so.
- Neighbouring projects do overlapping work and are worth a look: Academic Research Skills
  (`imbad0202`), `researcher` (`sokolmarek`), `claude-academic-research` (`mronkko`),
  Auto-claude-code-research-in-sleep (`wanshuiyin`). We have read their
  READMEs, not their code, so we claim no novelty over them. The parts we would point to here
  are the decision-rights rule, the worker-class table, the retro step that amends the rules, and
  the instrument rules above.

**Help wanted:** a seeded-defect evaluation (plant fabricated citations, unsupported numbers,
overclaims and patched-downstream failures in public manuscripts; compare a bare session, this
kit and a neighbour); a user in another field; a review of the platform-data rules by someone who
works with an ethics board. Open an issue.

## Licence and lineage

MIT (`LICENSE`), except where `THIRD_PARTY_NOTICES.md` says otherwise. Earlier text from
HKUSTDial/Supervisor-Skills was removed and rewritten; `research-sop/PROVENANCE.md` lists each source and how the
removal was checked. No lawyer has reviewed it. Third-party
modules the skills can optionally read are **not** shipped here (`research-sop/vendor/README.md`
says why and what replaces each).

If you use this for a paper, check your venue's AI-use policy: red line 4 forbids undisclosed AI
prose where a venue requires disclosure, and red line 3 keeps the assistant's prose out of a
manuscript until you have verified it sentence by sentence.

Maintainer notes (layout, release, checks): `docs/maintaining.md`, `CONTRACT.md`.
