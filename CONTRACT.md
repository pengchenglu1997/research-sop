# Kit contract: what the kit's maintainer keeps consistent

This file is for whoever changes the kit: the layout, how text cites a place, the lint rules,
the tool names and the one home of each rule. Nothing a session needs at run time lives here
(§2): a plugin file cites this file only in a retro unit, the one place that changes the
kit's rules (`tools/check_portability.py`, rule `kit_token`). Change a name here first, then
everywhere it is used, then run `python tools/check_portability.py`.

## Current product boundary

Starting with 0.30 the primary entry is `research-sop/skills/research-sop/SKILL.md`. Its five views share one set of references and two local helpers. This skill resolves its own directory without host variables, is independent of user-level pointers and is included in the plugin and the standalone archive. Use `python tools/pack_skill.py fresh.zip` to export the latter from the working tree. The skill has no units directory or generated report. Validate it with the portability checks and `tools/tests/test_research_sop.py`, including extraction and CLI execution.

The nine original routers and their rules, gates, worker conventions, generated report, pointer bindings and project layouts below describe the compatibility system. Keep their assets usable by explicit request. Their phase order, calibration and project setup do not govern the new default. The hook and the manifest select the new entry. The plugin version remains authoritative. A local build does not update an installed copy.

## 1. Layout and runtime paths

Three roots, one kind of thing in each. The kit reads the two data roots; neither holds rules.

| Root | Token in text | What it holds | Found through | Tracked |
|---|---|---|---|---|
| the plugin | `<plugin>` | rules and code: `rules/` (what must hold: the red lines, decision rights, workers, the writing rules, the data homes, the external systems, the gates under `rules/gates/` (a common part and one file per gate), the SOP units under `rules/sop/`), `shared/` (procedures, reference material and templates that more than one skill reads), `skills/<skill>/` (the main skill and nine compatibility commands), `scripts/` (shared tools), `vendor/` (a note: third-party modules are optional and not shipped; `vendor/README.md`) | `${CLAUDE_PLUGIN_ROOT}` in a SKILL.md, and the `plugin:` line of `scripts/check_install.py` | in the kit, as `research-sop/` |
| research-home | `<home>` | one researcher's state and data: `researcher.md`, `preferences.md`, `idea-log.md`, `inspiration-index.md`, `open-questions.md`, `venues/`, `records/`, `private/` | one line in `~/.claude/research-home`, which a session takes from the `home:` line of `scripts/check_install.py` | its own git repository; `private/` untracked but for its README |
| the kit | `<kit>` | the source checkout: `research-sop/` (the plugin's source), `user-skills/` (user-level skills, below; none today), `tools/`, this file, `README.md`, `.claude-plugin/marketplace.json` | one line in `~/.claude/kit-root` (the `kit:` line of `scripts/check_install.py`); bound only in the skills that edit the kit's source, retro and venue-review | yes |
| the literature library | (none) | the researcher's cross-project library (a git repository and Obsidian vault; its `_system/CONTRACT.md` is the one file the kit knows of it). Optional: absent means no library on this machine (`<plugin>/rules/reference-library.md` §6d) | one line in `~/.claude/library-root` | its own repository |

**Delivery to users.** A user installs the plugin from the marketplace (`README.md`); Claude Code copies it to its
plugin cache, and `scripts/init_home.py` makes the research-home (and `scripts/init_library.py`, when asked, a library). No release folder exists there, so `<plugin>` is
taken from `${CLAUDE_PLUGIN_ROOT}` or the `plugin:` line of `scripts/check_install.py`.

**Delivery to the maintainer** (the optional `tools/install.py` setup). A session never reads the kit checkout. `tools/release.py` exports a commit's
`research-sop/` and marketplace manifest to the release folder `~/.claude/research-kit/`, which
is the registered marketplace `research-sop`; Claude Code loads the plugin of a
local-directory marketplace in place, so on that machine that folder is what every session reads. The plugin is
installed at user scope and enabled per project (`enabledPlugins` in a project's
`.claude/settings.local.json` or `.claude/settings.json`; a project layer outranks the user
layer). The kit has one version, the `version` of `research-sop/.claude-plugin/plugin.json`;
every router carries it in a generated Release line and the research kit block of the user
CLAUDE.md ends in a line naming it, so a session opened before a release sees the two differ.

**Two deliveries, one home per skill.** Research skills are delivered by the plugin, per
project. General-purpose skills, if the kit holds any, are delivered user-level, to every project:
their source would be `<kit>/user-skills/<name>/` (none is shipped today), which is not part
of the plugin, and `tools/release.py` and `tools/install.py` export each from the commit to
`~/.claude/skills/<name>/`, which `tools/check_sync.py` compares with that commit. A skill is in
exactly one of the two; a research skill that hands work to a user-level skill calls it by
its plain name. A user-level skill keeps its own `scripts/` folder and is not bound by the
Paths line; the lint's portability and private-term rules apply to it.

**Changing the kit.** Rules are edited in `<kit>`, committed, and reach sessions only through
`python <kit>/tools/release.py`. Nothing under `<plugin>` is edited: it is the release copy,
and `tools/check_sync.py` fails when it differs from the commit it names. Data in `<home>` is
written in place by the skills and committed there; it needs no release.

Rules for skill text:
- A plugin file is cited as `<plugin>/<path>`, a data file as `<home>/<path>`, a project file
  by its project-relative path (`./RESEARCH_STATUS.md`, `outputs/`, `Reference/`). Inside a
  skill, `units/`, `templates/` and `workflows/` name that skill's own folders. A kit file
  outside the plugin is cited as `<kit>/<path>` only in the skills that edit the kit (retro,
  venue-review; rule `kit_token`). No other form names a place.
- **Routing has two layers.** A skill's description picks the skill; its SKILL.md picks the
  units. A skill with a `units/` folder has one router, its SKILL.md: one route table under
  `## Routes` (task, what the user says, the units and files to read whole and in order,
  scripts). The route row is the one list of what a route loads: a unit adds no load of its
  own except one stated under a condition, and a home file is named by a locator (the file
  and a heading, `rules/data-homes.md`). Every trigger phrase its description quotes appears in the "The user
  says" cell of a row. A unit does one job, is read whole, carries a `Job:` line directly
  under its H1, and contains no routing: no stage, no trigger phrase, no list of what a task
  loads; it may cite another unit by file name for a definition it uses. `tools/build_routes.py
  --check` fails on a stale generated block (the report shape, the Release line), a route
  to a missing unit, a unit no route names, a unit that lists a load of its own, a described
  trigger no row carries, a shared file no file cites, or a locator heading the home
  template lacks; `--list` prints the skill catalogue, which no file keeps. No trigger phrase is claimed by two skills' descriptions
  (`tools/check_portability.py`, rule `trigger_twice`).
- **Cooperation between skills** (what a caller states when it hands work on, what comes back,
  the division of labour) is `<plugin>/rules/cooperation.md`.
- **Dependencies run one way.** `rules/` holds rules, what must hold in every skill;
  `shared/` holds procedures, reference material and templates that more than one skill
  reads, one job per file. A unit used by two or more skills is not a skill's unit: it lives
  in `shared/`, cited by path from the routes and units of any skill; a skill that needs
  another skill's whole job invokes that skill (its router, with its hard rules) and loads
  none of its units. So a file under a skill cites only its own `units/`, `templates/` and
  `workflows/`, or `rules/`, `shared/`, `scripts/` and `vendor/`; a file under `rules/` or
  `shared/` cites nothing under `skills/`, neither by path nor by a skill file's name; and in
  `rules/` and `shared/` a skill is named only as the thing to invoke, never as
  "<skill>'s <something>" (`tools/check_portability.py`, rule `dependency`). One exemption: a
  venue calibration's object is other skills' rule text, so the example args of
  venue-review's workflows name the rule files a study measures and may amend; the workflow
  scripts name none.
- Every SKILL.md carries its Paths line, word for word (`PATHS_LINE`, and `PATHS_LINE_KIT` for
  the kit-editing skills, in `tools/check_portability.py`, rule `paths_line`): only SKILL.md
  text has `${CLAUDE_PLUGIN_ROOT}` substituted, so that line is where the tokens are bound.
  It tells the session to take them from one call of `scripts/check_install.py`.
- A script is run as `python "<plugin>/scripts/<name>.py"`, never by a
  relative `scripts/` path, which would hit the project's own folder.
- A drive letter or a home path (`E:\`, `C:\Users\...`, `/c/Users/...`) appears only on a
  line that starts with `Provenance:`.
- The lint resolves every `<plugin>/` and `<kit>/` path against the kit, and checks the first
  segment of a `<home>/` path against the entries a research-home has (rule `dangling_path`).
- Nothing under `research-sop/` tells a session to write into `<plugin>` (rule
  `plugin_write`): fetched facts and caches are data and live in `<home>`.
- A passage that starts a worker names its class from `<plugin>/rules/workers.md` (rule
  `worker_class`).

## 2. Run-time facts live in the plugin

What a session needs while it works is in the plugin, never here:
- the external systems (what the assistant may read and write in mail, the reference
  manager, the web, the library, the CLI, the portals): `<plugin>/rules/external-systems.md`,
  whose table is also the list of `X-` ids the lint accepts (rule `unknown_system`);
- where each fact and record lives, the researcher-profile sections, the project-profile
  fields, the venue data: `<plugin>/rules/data-homes.md`;
- a paper's state, its status line and its copies: `<plugin>/rules/paper-state.md`, checked
  by `<plugin>/scripts/check_status.py`;
- the venue-profile parameter keys: the table of `<plugin>/shared/venue-profile-template.md`;
  the status file's form: `<plugin>/shared/status-template.md`;
- the section budget file: `<plugin>/shared/budget-file.md`, read by the length and ceiling
  scripts.

## 3. Examples and provenance

- Project material appears only as `Example (<project>, <year>): ...`, on `Provenance:`
  lines, in a `## History` or `## Changelog` section, or in a venue profile's history
  table (which has a Project column). An example that opens its line (or list item) is
  exempt with the lines that continue it; an example tag in mid-line exempts only the
  passage from the tag to the end of the line, and the rule text before it is linted
  (`tools/check_portability.py`, `example_cuts`).
- Rule text carries no venue's figures, labelled or not: it names the key ("venue profile §param <key>") or the profile's section, and the figure lives only in the profile. A worked figure may stand in an `Example (<venue> profile, <year>): ...` line. Venue data files (the profiles, `<home>/venues/seeds.md`, `<home>/venues/forms.md` and their template copies) are exempt. `tools/check_portability.py` fails on a venue name followed by a count in any other line or pair of adjacent lines (rule `venue_number`). A count the profile marks "check" keeps that word wherever it is quoted.
- Rule text carries no venue's facts or rules either: no venue is the default that the others reach through a pointer. A venue-labelled clause ("(ICWSM: the Acknowledgements)", "**(ICWSM)** At ICWSM ...") becomes the §param key or profile section that holds it, plus at most an `Example (<venue> profile, <year>): ...` line; a list of venue names as kinds ("a conference with an AC (ICWSM, CHI)") is not a label. The checker fails on the label forms (rule `venue_label`).
- Every venue profile's parameter table carries every key of `<plugin>/shared/venue-profile-template.md`'s table (keys marked "data venue only" excepted), with "not measured" or "free variable" where the study gave no value, so that a rule citing a key finds a row at every venue (rule `profile_key_missing`). A key added to the template is added to every existing profile in the same change.
- Every venue profile carries exactly one `## Calibration status` block with each of the
  template's keys once, in its form; its status agrees with the two passes (calibrated: both
  run; partial: one; uncalibrated: neither, a `partial` pass not counting); its study record
  exists beside the profile (rule `profile_status`).
- Project-possessive wording ("our paper", "our submission", "ours", "this project") is
  not used in rule text.
- An own paper under review is named by its key (researcher profile §Own papers) in every
  tracked file: history tables, args files, fixtures and tests. Its submitted title, its
  submission id with a system prefix and the people around it live only in the private
  companion (`<plugin>/rules/data-homes.md`). A project path in a tracked args file is written `<project-root>/...`.
  `tools/check_portability.py` enforces this over every file that git tracks or would add in
  the kit and in research-home, data files included (rule `private_term`): it reads the companion's `leak-terms` block, its
  §Own papers titles under review and its backticked paths at run time
  (`<home>/private/README.md`).

## 4. Tools and their names

`scripts/` (the plugin's one script folder, `<plugin>/scripts/`): `textsplit.py` (the one sentence splitter and section
detector), `sentence_metrics.py`, `section_lengths.py`,
`scan_submission.py`, `texclean.py`, `readability_scan.py`, `disc_screen.py`,
`check_numbers.py` (every number in a draft looked up in the results index; it reports and
changes nothing), `check_status.py` (a paper's status copies against its home, the paper-state rule; reads
only the files it is given or the project file names; with its questions flag, the open questions
of the project and the research-home, due ones first), `read_section.py` (one section of a
home file, the locator a route names), `check_memory.py` (an auto-memory index
against behaviour-rules rule 9; reads only the index file it is given), `check_stats.py` (printed test statistics, intervals, standard errors and
shares recomputed from the numbers beside them, and the GRIM check on request; it reports
and changes nothing), `calib_measure.py`, `own_text.py`, `verify_quotes.py` (the one quote check and the one definition of verbatim, used by every
workflow and reader and, through its ledger mode, by the literature library's check command), `digest_result.py`, `find_calibration.py`, `prepare_packet.py`,
`isolated_run.py` (the headless run mode: every headless job of
`<plugin>/rules/workers.md`; its defaults come from that file's data twin), `number_sentences.py` (a
numbered sentence file for readers), `cite_keys.py` (the keys a
manuscript cites against its citation verification record), `check_install.py` (whether this
machine has the research-home pointer, the research-home and its researcher profile:
decision-rights §5; installed, it prints the home, kit and plugin paths every Paths line
takes), `init_project.py` (a project's folders, materials index and git repository; it adds
what is missing and moves nothing), `check_project.py` (a project against that layout: data
files against the manifest, what git tracks, what the index does not name; it reports, and
records new data files on request), `checkpoint_project.py` (a local commit of what the
layout lets git hold, refused when the check fails; it never pushes) and `check_trace.py`
(each row of the results index followed to its script at the named commit, its artifact
against the artifact ledger and its data against the manifest, and the results log's Origin
and Run by cells; it reports, and adds missing ledger entries on request, never overwriting
one).

`rules/`: `workers.md` and `workers.json` (one table, as text and as data), `decision-rights.md`,
`red-lines.md`, `severity-tags.md`, `cooperation.md`, `external-systems.md`, `data-homes.md`,
`paper-state.md`.

`venue-review/workflows/`: `writing-calibration.js`, `design-topic-calibration.js`,
`verify-amendments.js`, `README.md`, `*.args.example.json`.

`deep-research/workflows/`: `tech-inspiration.js`, `README.md`,
`tech-inspiration.args.example.json`; procedure in
`deep-research/units/tech-inspiration-setup.md`, `tech-inspiration-agent-rules.md`,
`tech-inspiration-reading.md`, `tech-inspiration-outputs.md` and `tech-inspiration-streams.md`
(shipped 2026-09-29, gate G6).

Kit tools (`tools/`): `check_portability.py` (the lint, §1 and §3), `check_sync.py` (this
machine's installation against the kit: the pointer files, the release folder against its
commit, the registered marketplace and installed record, the user CLAUDE.md blocks, the hook),
`release.py` (checks, the version commit, the export to the release folder, the CLI update),
`install.py` (pointer files, a seeded research-home from the plugin template folder and the two profile
templates, the release folder, the marketplace, the hook, the CLAUDE.md blocks),
`kitlib.py`, `check_rules.py` (one home per rule, §5), `build_routes.py` (the generated report
shape and Release line of each router, the routing checks, §1 "Routing has two layers", and the
catalogue on demand), `fresh_project_test.py` (the end-to-end portability test,
gate G7), `user-claude-md.md` (the pointer block the user CLAUDE.md carries verbatim),
`requirements.txt`, `portability-allowlist.txt`,
`tools/hooks/heredoc_guard.py` (a PreToolUse hook on Bash and on PowerShell, registered in the user settings by
`install.py` and checked by `check_sync.py`, both from the HOOKS list in `kitlib.py`, that
refuses a backslash-bearing script passed through either shell: behaviour-rules rule 5),
`tools/hooks/agent_model_guard.py` (a PreToolUse hook on the Agent and Task tools, registered and checked
the same way, that refuses a sub-agent call naming no model or a forbidden one: workers.md
rule 2),
`tools/pilots/README.md` (how a rule pilot is written), `fixtures/`, `tests/`.

Every script takes its inputs as arguments, uses forward-slash-safe `pathlib`, and never
contains a project path, paper key or project context. The lint resolves every name in
this section against the kit (`missing_tool`); a name marked "(planned ...)" is exempt.

The test command is `python -m unittest discover -s tools/tests`, plus
`python tools/check_portability.py --self-test`; `release.py` runs both, the lint,
`check_rules.py` and `build_routes.py --check`, and refuses on a failure. The runner collects `unittest.TestCase` methods only, so every test is written as
one; `test_release_install.py` fails on a module-level test function, which the runner
would skip without a word.

## 5. Rules and their homes

Each rule below is stated in full in its home and nowhere else; every other file names it and
points there. `tools/check_rules.py` fails when the home anchor is missing from the home, and when
another scanned file shares a run of its word length (`RUN` in that script) with the rule's home
passage: the paragraph the anchor matches, or a heading's section. The check is derived from the
home text, so the table states no rule. Inside a cell, write a regex alternation bar as `\|`. A
home is a kit-relative path. A new rule enters this table in the same retro that creates it
(retro's collision check); a rule's home moves only through a retro, or a recorded architecture
step (`<home>/records/kit-reports/`).

| Id | Home | Home anchor |
|---|---|---|
| R-SEV | `research-sop/rules/severity-tags.md` | `Severity\.\*\* CRITICAL` |
| R-TAG | `research-sop/rules/severity-tags.md` | `Tags\.\*\* \[inspection\]` |
| R-PREC-P | `research-sop/rules/gates/common.md` §1 | `Which ruler governs\.\*\*` |
| R-PREC-W | `research-sop/rules/writing.md` §1 | `^## 1\. Precedence` |
| R-CHG | `research-sop/skills/retro/units/grade-and-route-lessons.md` "Collision check", then `change-the-sop.md` | `\*\*Collision check, before any diff` |
| R-VNUM | `research-sop/rules/venue-calibration.md` | `A venue's measured figures serve that venue only` |
| R-INSIGHT | `research-sop/rules/insight-card.md` | `The evidence decides a claim, not when it was found` |
| R-VERDICT | `research-sop/rules/idea-audit.md` §3 | `this section is the one home of the fatal-flaw bands` |
| R-STAKE | `research-sop/rules/idea-audit.md` §0 | `An idea is evaluated from its stake, not from its design` |
| R-SECT | `research-sop/skills/is-academic-writer/units/budget-allocate-and-check.md` §3 | `is graded here and nowhere\s+else` |
| R-POSTHOC | `research-sop/rules/sop/phase-5.md` item 1 | `a thinner contrast never overturns a better-supported one` |
| R-PANELSTOP | `research-sop/rules/writing.md` §3 | `A simulated panel is a critique` |
| R-DEVIATION | `research-sop/rules/preregistration.md` §5 | `A requested analysis the plan excludes is the researcher's call` |
| R-SPINE | `research-sop/rules/spine-and-logic-chain.md` §0 | `^## 0\. The contribution spine` |
| R-PLATFORM | `research-sop/rules/platform-data.md` | `"Public" says who could see a post` |
| R-LATEFILTER | `research-sop/rules/writing.md` §3 | `The last rounds before a deadline admit three kinds of edit` |
| R-ONECLAIM | `research-sop/skills/is-academic-writer/units/section-title-abstract.md` | `Findings serve one claim\.` |
| R-NUMLOAD | `research-sop/rules/writing.md` §2, "Number load" | `Number load\.` |
| R-ONEROSTER | `research-sop/rules/writing.md` §2, "Qualifiers live with their evidence" | `Counts on the argument path share one denominator` |
| R-POSTUPLOAD | `research-sop/skills/is-academic-writer/units/final-checklist.md` | `After upload, every record re-read against the current files` |
| R-BESTPAPER | `research-sop/skills/venue-review/units/best-papers.md` | `^# Best papers` |
| R-PREDICT | `research-sop/rules/idea-audit.md` F1 | `the \*\*predictability test\*\*` |
| R-NAMED | `research-sop/rules/idea-audit.md` F3 | `is the reference what a correct answer to the request looks like` |
| R-LATEGATE | `research-sop/skills/gate/units/identify-gate.md` | `Phase 0 first, at a late gate` |
| R-ISOLATE | `research-sop/rules/reference-library.md` §6d | `\*\*Reviewer isolation\.\*\*` |
| R-NOVBLIND | `research-sop/rules/novelty-audit.md` §2 | `The filing is done blind to the work's own positioning` |
| R-HEADALIGN | `research-sop/rules/novelty-audit.md` §5 | `A headline graded predicted or renaming while another claim is graded novel is MAJOR` |
| R-ITERATE | `research-sop/rules/instrument-calibration.md` §3b | `One look at held-out per instrument version` |
| R-GRILL | `research-sop/skills/idea-evaluator/units/grill.md` §3 | `One question per turn, asked open: no recommended answer` |
| R-ROUTEDATE | `research-sop/skills/is-academic-writer/units/decision-triage.md` step 3 | `Each route names its venue's next submission date` |
| R-OWNREAD | `research-sop/skills/idea-evaluator/units/kill-tests.md` test 3 | `read its abstract and its RQ or` |
| R-PRECOND | `research-sop/shared/venue-requirements.md` "Submission preconditions" | `Read the venue's submission preconditions` |
| R-REDLINE | `research-sop/rules/red-lines.md` | `No fabricated data, numbers, results or citations` |
| R-WORKERS | `research-sop/rules/workers.md` | `No stage inherits the session model` |
| R-STOP | `research-sop/rules/decision-rights.md` | `The assistant stops, meaning it ends its turn` |
| R-REPORT | `research-sop/rules/report.md` | `Every turn that did work ends with one report in this shape` |
| R-OPENQ | `research-sop/rules/report.md` "Open questions" | `has one home per scope` |
| R-RELEASE | `CONTRACT.md` §1 | `reach sessions only through` |
| R-LAYOUT | `research-sop/rules/project-layout.md` §1 | `Every kind of project material has one folder` |
| R-PROFILE | `research-sop/rules/data-homes.md` | `Section names \(cite as` |
