# Maintaining research-sop

For whoever changes this repository. Users need only the `README.md`.

The rules and code of a working system for Claude Code, delivered as one
versioned plugin, `research-sop`. The kit holds no data: the researcher's profile, venue
profiles and records live in a separate repository, research-home, and the literature in a
third, the library. The kit reads both; neither holds rules.

`CONTRACT.md` is for the kit's maintainer: the roots and how text cites them, the lint rules,
the tool names, and the one home of each rule. What a session needs at run time is in the
plugin (`research-sop/rules/`). Change a name in `CONTRACT.md` first.

## Layout

| Kit folder | What it holds |
|---|---|
| `research-sop/` | the plugin: `rules/` (what must hold in every skill: red lines, decision rights, workers, the writing rules, the data homes, the external systems, the gates under `rules/gates/`, the SOP units under `rules/sop/`), `shared/` (procedures, reference material and templates more than one skill reads), `skills/` (kickoff, next, gate, retro, sop, is-academic-writer, idea-evaluator, venue-review, deep-research; each cites only its own folders, `rules/`, `shared/`, `scripts/` and `vendor/`), `scripts/` (every script a session runs), `vendor/` (a note; third-party modules are not shipped), `PROVENANCE.md` |
| `.claude-plugin/marketplace.json` | the marketplace `research-sop`, which lists the plugin |
| `tools/` | `install.py`, `release.py`, the checks, `hooks/`, `pilots/` (a note), `tests/`, `fixtures/`, `user-claude-md.md` (the pointer block of the user CLAUDE.md) |

On a maintainer's machine, three things sit under `~/.claude/` beside the kit:

| Path | What it is | Written by |
|---|---|---|
| `kit-root` | one line: where this checkout is | `tools/install.py` |
| `research-home` | one line: where the researcher's data folder is | `tools/install.py` |
| `research-kit/` | the release folder: the plugin as of one commit, and the marketplace Claude Code is pointed at | `tools/release.py`, `tools/install.py`; never by hand |

Claude Code loads the plugin of a local-directory marketplace in place. Pointing it at the
release folder, not at this checkout, is what keeps an edit here out of every session until
it is released.

## The maintainer's install

Users install from the marketplace and run `init_home.py` (`README.md`). This is the other route, for whoever edits
the rules: it adds the release folder and the guard hooks.

Needs git, Python 3 with the packages in `tools/requirements.txt` (`pymupdf`, `pypdf`), and
the Claude Code CLI.

```
git clone <kit remote> <kit>
git clone <research-home remote> <research-home>      # skip on a first machine
pip install -r <kit>/tools/requirements.txt
python <kit>/tools/install.py --research-home <research-home>
```

`install.py` is idempotent and never overwrites data. It writes the two pointer files; makes
research-home a git repository and adds whatever of `research-sop/shared/home-template/` and the two profile
templates it lacks (without `--research-home` it uses the folder the pointer already names,
else a folder named `research-home` beside the kit); exports the committed plugin to the release folder, registers
it as the marketplace and installs the plugin at user scope through the CLI (or prints the
commands); registers the guard hook for Bash and for PowerShell in `~/.claude/settings.json` when
it is missing (after a `settings.json.pre-kit-<date>` copy); generates the kit's two blocks into
`~/.claude/CLAUDE.md` (a missing block is appended, a changed one replaced; the pointer block ends
in a line naming the released version); checks the Python packages and runs `tools/check_sync.py`.
`--dry-run` shows what it would do; `--home <dir>` installs into a test home.

Then choose where the research skills are listed. Installed at user scope, the plugin is on in
every project. To have it only in research projects:

```
claude plugin disable research-sop@research-sop --scope user      # once, from a folder that is no project
claude plugin enable research-sop@research-sop --scope local      # in each research project
```

`--scope local` writes the project's untracked `.claude/settings.local.json`; `--scope project`
writes the tracked `.claude/settings.json`, which also reaches the project's worktrees. Restart
sessions afterwards. Claude Code cloud and remote sessions are not covered: they have neither
the release folder nor the pointer files.

## Working in the kit

- Edit rules under `research-sop/`, tools under `tools/`, and commit. Nothing changes for any
  session until a release.
- Never edit `~/.claude/research-kit/`: `check_sync.py` fails when it differs from its commit.
- Data is not here. A venue profile, the researcher profile, the preferences file and every
  record are edited in research-home and committed there, with no release.
- With remotes set, `git pull --ff-only` both repositories before working on a second machine.

## Release

```
python tools/release.py            # --bump patch|minor|none, --no-install, --dry-run
```

It runs on branch main with every tracked change committed and no untracked file under
`research-sop/` (or `user-skills/`, empty today). It refuses while the portability lint (reference resolution
included), `check_rules.py`, the lint's self-test, `build_routes.py --check` or the test suites
fail. Otherwise it bumps the version in `research-sop/.claude-plugin/plugin.json` (the kit's
only version marker), regenerates every router's Release line to name it, commits those files
as `release research-sop <version>`, exports the commit to the release folder, rewrites the
user CLAUDE.md blocks (the pointer block's release line), updates the installed record through
the CLI (run from a folder that is no project, at user scope, with the installed version read
back), and runs `tools/check_sync.py`. A session opened before the release sees its router's
Release line differ from the CLAUDE.md block it loaded, and asks for a restart.

## Checks

- `python tools/check_portability.py` lints the plugin's text: no drive or home paths outside
  `Provenance:` lines, no project-memory pointers or slugs, no project facts outside tagged
  examples and history, no project-possessive wording, no path form that names no place, no
  venue figures in rule text, the Paths line in every SKILL.md; the layer rules: dependencies
  run one way (`dependency`: a skill cites only its own folders, `rules/`, `shared/`,
  `scripts/` and `vendor/`; `rules/` and `shared/` cite nothing inside a skill), `<kit>` only in
  the kit-editing skills (`kit_token`), nothing tells a session to write into the plugin
  (`plugin_write`), a passage that starts a worker names its class (`worker_class`), no file
  but `rules/workers.md` and `workers.json` names a model or a tier (`model_choice`), and no
  file but `rules/decision-rights.md` tells the assistant to stop, wait or ask without citing
  an item of it (`stop_uncited`); and no trigger phrase claimed by two skills' descriptions
  (`trigger_twice`). It resolves every `<plugin>/`
  and `<kit>/` path, every skill-relative `units/`, `templates/` and `workflows/` path,
  every `<file>.md §n` anchor, every profile anchor and every tool name in CONTRACT §4
  (`--no-refs` skips the resolution). From research-home it reads the venue profiles (checked
  against the template) and, in `private/`, the two optional lists `memory-slugs.txt` and
  `denylist.txt` and the private companion, whose terms it matches against every file the two
  repositories track (rule `private_term`). `--self-test` requires the planted defects in
  `tools/fixtures/planted/` to be caught. Exceptions go in `tools/portability-allowlist.txt`,
  each with a reason.
- `python tools/check_rules.py` fails when a rule registered in CONTRACT §5 is missing from
  its home, or when another file shares a run of ten words with its home passage; it scans
  the plugin, the kit's READMEs and CONTRACT, `tools/user-claude-md.md`, and the research-home's
  preferences and README and the library's `_system/CONTRACT.md`.
- `python tools/build_routes.py` writes the generated report shape and Release line of every
  SKILL.md whose skill has a `units/` folder; `--check` writes nothing and fails on a stale
  block, a route to a missing unit, a unit no route names, a unit without its `Job:` line or
  with a load list of its own, a trigger phrase of a description that no route row carries,
  a shared file no file cites, or a locator heading the home template lacks (CONTRACT §1,
  "Routing has two layers"); `--list` prints the skill catalogue.
- `python tools/check_version.py` fails when `research-sop/` changed since the commit that introduced
  the current version: users' copies update only when the version does, and they follow main.
- `python tools/check_sync.py` checks this machine: the pointer files and what they name, the
  release folder against its commit, the registered marketplace and installed record, the two
  blocks of the user CLAUDE.md (the pointer block naming the released version), the guard hooks
  (the heredoc guard for both shells, the agent model guard for the Agent and Task tools).
- `python -m unittest discover -s tools/tests` runs the test suites (every test is a
  `unittest.TestCase` method; node on PATH for the workflow dry runs).
- `python tools/fresh_project_test.py [--stages A,C,D] [--with-sessions]` runs the end-to-end
  stages and writes its report to research-home's `records/kit-reports/`; exit 0 only when
  every stage run passed.

## Privacy and licences

- **Nothing personal is tracked here.** The researcher profile, idea log and change history live in a
  separate research-home repository that you keep private; rule text carries only anonymised examples.
- **Names stay in research-home's `private/`**, which git ignores; the lint reads it at run time
  when it exists. Tracked text carries roles and placeholders: `<project-root>/` for a project path.
- **Machine files stay out.** `.gitignore` excludes caches and logs; the pointer files and the
  release folder live outside the repository.
- **Third-party material keeps its licence.** `research-sop/vendor/README.md` says what is not
  shipped; `research-sop/PROVENANCE.md` lists every borrowed source. Check both before
  redistributing anything.
