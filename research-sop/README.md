# research-sop

Start with [research-sop](skills/research-sop/SKILL.md) for computational social science in Codex or Claude. The same entry connects a discussion, data, studies, paper production, revision and a local pre-submission handoff. Its scripts resolve locally. The nine older commands remain available explicitly for prior projects.

## Layout

```
research-sop/
├── .claude-plugin/plugin.json    # the one version
├── PROVENANCE.md
├── README.md
├── rules/                        # what must hold: red-lines.md, decision-rights.md, workers.md, writing.md, gates/ (one file per gate and a common part), the data homes, the external systems; sop/ is the SOP, one unit per phase
├── shared/                       # procedures, reference material and templates that more than one skill reads
├── scripts/                      # verification tools and older helpers
├── skills/                       # research-sop/ plus nine compatibility commands
└── vendor/                       # a note: third-party modules are not shipped
```

Paths in the nine compatibility skills are written from `<plugin>` (this folder as installed) and `<home>` (the researcher's data folder); the two skills that edit the kit's source checkout (retro, and venue-review's calibrate mode) also bind a token for it. Each `SKILL.md` binds them in its `Paths` line, from one call of `scripts/check_install.py`.

## Compatibility commands

| Skill | What it does |
|---|---|
| `/research-sop:sop` | View or query the SOP. |
| `/research-sop:kickoff [project]` | Bring a project under SOP tracking: project profile, frozen research brief, idea audit, `RESEARCH_STATUS.md`. |
| `/research-sop:next` | Reconcile status with evidence, settle the phase, execute the next actions that need no decision of the researcher's and list those that do, route to the right skill. |
| `/research-sop:gate [phase or stage]` | Run a tagged phase-exit or stage gate and write the gate record. |
| `/research-sop:retro` | The iteration engine: self-adversarial pass, then lessons folded into the SOP with a changelog entry. |
| `deep-research` | Survey-grade literature investigation, tech-inspiration and triage modes. |
| `idea-evaluator` | Evaluates an idea before any draft exists; topic distillation; grill mode. |
| `is-academic-writer` | Writes, audits and defends paper prose, from blank page to camera-ready. |
| `venue-review` | Simulates a venue's peer review; calibrates a venue. |

Where each fact and record lives is `rules/data-homes.md`; a fact no file holds, a stop or a question follows `rules/decision-rights.md`, and work without a research-home is its §5, "No research-home". Third-party modules some skills can read are not shipped (`vendor/README.md`).

## Install and enable

Install the plugin from the marketplace (`/plugin install research-sop --marketplace pengchenglu1997/research-sop` in one step on a recent Claude Code), then run `scripts/init_home.py` once to create the research-home (the repository `README.md` gives the commands). Installed at user scope the plugin is on in every project. To have it only in research projects, disable it at user scope and enable it per project with `claude plugin enable research-sop@research-sop --scope local` (or `--scope project` to write the tracked `.claude/settings.json`, which reaches worktrees through git). The repository's `tools/install.py` is optional hardening: it also registers the guard hooks and the red-line block.

## Development

- The single version is `version` in `.claude-plugin/plugin.json`; every router's Release line repeats it, generated.
- Edit rules and skills in the kit's source checkout, never in the installed copy; `docs/maintaining.md` says how a change is checked and released.
- SOP changes go through `/research-sop:retro` and are logged in the research-home's `records/sop-changelog.md`.
