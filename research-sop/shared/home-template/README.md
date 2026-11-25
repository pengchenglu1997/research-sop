# research-home

One researcher's state and data for the research kit. It holds no rules: the rules are the
`research-sop` plugin, which reads this folder and never the other way round. This folder is
its own git repository and is found through one line in `~/.claude/research-home`; skill
text writes it `<home>`.

| Path | What it holds | Written by |
|---|---|---|
| `researcher.md` | the researcher profile: identity, spine, methodological commitments, portfolio, own papers, closed decisions | the skills, when the researcher states a fact |
| `preferences.md` | how the researcher wants the assistant to work, each line dated | the assistant, when the researcher states a preference |
| `idea-log.md` | the cross-project idea log | idea-evaluator |
| `inspiration-index.md` | verified items from tech-inspiration scans | deep-research |
| `open-questions.md` | the open questions about the researcher across projects, and about ideas with no project yet, each with its default and the date it was opened | the session that first meets one (`rules/report.md` in the plugin) |
| `venues/<venue>.md` | one profile per venue: calibration status, parameters, norms, history | venue-review (calibrate), is-academic-writer |
| `venues/seeds.md` | seed facts per venue (format, cycles, tracks, scope, tips), each verified by a fetch before use | `tools/install.py` seeds it; the researcher keeps it |
| `venues/forms.md` | the review forms fetched for simulated reviews, one row per venue with its URL and fetch date | venue-review |
| `venues/<venue>/study-<date>/` | the evidence of a calibration study: set lists with DOIs and text hashes, metrics, fetch notes; never manuscripts or own-paper text | venue-review |
| `records/sop-changelog.md` | what changed in the SOP and the gate rows, with the date and the plugin version | research-sop:retro |
| `records/sop-lessons.md` | lessons graded by a retro on a machine with no source checkout | research-sop:retro |
| `records/kit-reports/` | reviews, audits and pilot reports about the kit itself | whoever ran them |
| `records/workflow-args/<skill>/` | the arguments of past workflow runs, as provenance | the workflow's caller |
| `private/` | untracked: the private companion of the profile, the lint's two lists, case records, pilot run folders (`private/README.md`) | the researcher and the skills |

Keep the remote private. Before a push, run `python <kit>/tools/check_portability.py`: its
private-term pass reads `private/researcher-private.md` and scans every file this repository
tracks.
