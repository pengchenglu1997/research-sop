# Data homes: where each fact and record lives

Skills and modules state rules; the facts they apply come from the homes below, each cited as
shown. A fact no home holds, a stop or a question follows `<plugin>/rules/decision-rights.md`.
One project's session state lives in that project's memory and is never cited by a skill.

## Homes of facts

- **The idea log**, `<home>/idea-log.md`, unless researcher profile §Idea log or project
  profile §idea_log names another path; cited as "the idea log"; created on first write.
- **The inspiration index**, `<home>/inspiration-index.md`: the technical-inspiration items
  already verified; cited as "the inspiration index"; created by the install or on first write.
- **The red lines**, `<plugin>/rules/red-lines.md`, cited as "red line N".
- **Who decides, when to stop, what to ask and the report**, `<plugin>/rules/decision-rights.md`
  and `<plugin>/rules/report.md`, cited by item id.
- **Which worker runs a job**, `<plugin>/rules/workers.md`, cited by class.
- **A paper's state**, its home `RESEARCH_STATUS.md`: `<plugin>/rules/paper-state.md`.
- **Assistant working rules**, `<plugin>/rules/behaviour-rules.md`.

## Reading one section

A route that needs one part of a home file names it by a locator, the file plus a heading:
"researcher profile §Portfolio", "the idea log, the entry of <date>", "the open questions,
§Open". The session reads that section alone,
`python "<plugin>/scripts/read_section.py" <file> "<heading>"` (`--list` prints the
headings), and reads the whole file only when the task needs all of it. Every heading a
plugin file names this way exists in the home template, which the kit's route check enforces.

## The researcher profile, `<home>/researcher.md`

Section names (cite as "researcher profile §<name>"):
- `## Identity`: name, default affiliation, languages.
- `## Spine`: the settled research argument, its status and closed arguments.
- `## Methodological commitments`: each commitment with where it applies.
- `## Portfolio`: priority ladder with a valid-until date; open execution windows with end
  dates; next scheduled idea review; the pivot protocol.
- `## Own papers`: one row per paper (key, title, project path, venue, status, submission
  id, one-line claim, data).
- `## Idea log`: the idea-log path (default `<home>/idea-log.md`).
- `## Reference library`: the cross-project literature library, found through
  `~/.claude/library-root` (optional), and where its rules live
  (`<plugin>/rules/reference-library.md` §6d).
- `## Closed decisions`: cross-project decisions not to reopen.

People with affiliations, submission and registration ids, the submitted titles of papers
under review and verbatim claim sentences live in the private companion
`<home>/private/researcher-private.md` (cite as "researcher profile, private details"); the
tracked profile carries paper keys and working titles and points there from §Identity, §Own
papers and §Closed decisions. A skill reads the companion only when the task needs one of
those items and copies nothing from it into a project file, a digest, a study folder, an args
file or a commit. A fresh clone has no companion: the user writes it when a skill first asks
(`<home>/private/README.md`).

## The preferences file, `<home>/preferences.md`

How the researcher wants the assistant to work in every research project (language, commits,
pilot sizing, deadlines, citations, workers), one dated line each. A recorded preference binds
(`<plugin>/rules/decision-rights.md` §3). Auto-memory keeps no copy
(`<plugin>/rules/behaviour-rules.md` rule 9).

## The project profile, `./RESEARCH_STATUS.md` → `## Project profile`

A key: value block at the top; cite as "project profile §<field>". Fields: `project_key`,
`one_line`, `paradigm` (quantitative, which may be marked experimental ML-NLP | qualitative |
design science | mixed, with strands), `papers`, `lines`, `venue_chain`, `venue_profiles`
(per venue: the profile, and a missing pass with the date it is due; the status is the
profile's `## Calibration status` block, never copied here), `collaborators` (name; role;
affiliation), `weekly_hours`, `access_tier`, `commitments_applied`, `spine_fit`,
`priority_rank`, `idea_log` (override path, else the researcher default), `library_map`,
`studies_run_here`. `papers` holds one entry per paper, each on its own line under the key,
in the form `<plugin>/rules/paper-state.md` gives. The Research brief section gains:
`data_role`, `case_reason`, `gap`, `distillation_block` (path), `spine_sketch`, plus the
existing societal stake. The file's form is `<plugin>/shared/status-template.md`.

## Venue data, `<home>/venues/`

- **A venue profile**, `<home>/venues/<venue>.md`, created from
  `<plugin>/shared/venue-profile-template.md`. Its `## Venue-tunable parameters` table carries
  the template's keys (cite as "venue profile §param <key>"). Its `## Calibration status`
  block, its first section, is the one home of the venue's calibration status
  (`<plugin>/rules/venue-calibration.md`), filled only from the profile's own study record
  ("not recorded" where the record is silent); project profile §venue_profiles points to it
  and does not copy it.
- **Study evidence**, `<home>/venues/<venue>/study-<date>/`: set list with DOIs and text
  hashes, calibration-paper metrics, args, fetch note; never manuscripts or own-paper text.
- **Venue seeds**, `<home>/venues/seeds.md`: seed facts per venue (format, cycles, tracks,
  scope, tips), data and not rules, never a source until the current cycle's fetch confirms
  them (`<plugin>/shared/venue-requirements.md`). It is not a venue profile.
- **Review forms**, `<home>/venues/forms.md`: the forms fetched for simulated reviews, one row
  per venue with its URL and fetch date. It is not a venue profile.

## Where records live

A record's home is decided by what the record is about, not by the branch the session
happens to run on:

| The record is about | Its home |
|---|---|
| the kit's design (reviews, pilots, audits of skills) | `<home>/records/kit-reports/<YYYY-MM-DD>-<topic>/`. Project-case details and pilot run folders go to `<home>/private/` |
| several papers of one project (calibration across drafts, a portfolio decision) | the project's main checkout, `outputs/` |
| a rule change (the SOP, a gate row, a rule's home) | one entry in `<home>/records/sop-changelog.md`, with the date and the plugin version that ships it |
| a workflow run's arguments | `<home>/records/workflow-args/<skill>/` |
| a project's materials (notes, instruments, data, code, logs, drafts) | the folder `<plugin>/rules/project-layout.md` §1 gives that kind, named in the project's `MATERIALS.md` |
| one paper (its reviews, decision, audits, panels) | that paper's home folder: its worktree, or its paper folder, under `outputs/` |

A record that cannot be written to its home is written where the session is, for example
because a guard blocks the write. The auto-memory pointer to it then reads
`TO MOVE: <path> -> <home>` until the record is moved.
