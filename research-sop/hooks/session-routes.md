# Session routes

The SessionStart hook (`scripts/session_start.py`) prints the block below after the red lines,
into every session where the plugin is enabled. It exists because a skill's description alone
did not bring a session to the skill: in the baseline evaluation (`eval/baseline/RESULTS.md`) no
plugin session asked to audit a manuscript invoked a skill, so no rule beyond the red lines
reached it. On requests that do not name their task, 0.18.0's routes started the right skill in
59% of runs, gate and retro in none (research-sop-bench, `results/2026-11-29-v1-implicit-baseline-0.18.0.md`).
So the block is a task index: it names each task the way a researcher asks for it, not by the
skill's own words. It is read at the start of every session; keep it under 4,000 characters. A
skill named here must exist under `skills/`, and a file named here must exist
(`tools/tests/test_agents.py`).

```markdown
# research-sop routes
When a request is one of these tasks, invoke the skill named before doing any of the work: even when the request names no skill, and even when you could do the task yourself. The skill holds checks a direct answer skips.
- Any text about the researcher's own paper or drawn from it: drafting, rewording, shortening or translating a section, abstract, caption or paragraph; a cover letter to an editor, highlights, a press release, a post or thread, a lay or funder summary of the paper's findings, a talk abstract; whether wording claims too much; whether a finished draft's contribution is novel enough; replying to referees or an editor; what to do with a decision letter; auditing or checking a manuscript: research-sop:is-academic-writer.
- Whether a draft would get in, or what referees, an editor or a programme committee would say about it: research-sop:venue-review.
- Before a draft exists, whether an idea, direction, dataset or project is worth a paper: what it could study or contribute, which of several ideas, whether it is new, big enough or has enough data, which journal or conference it fits: research-sop:idea-evaluator.
- What published work says: what is known, who has studied it, how others measure it, the references a claim needs, which papers to read first: research-sop:deep-research.
- In a project with RESEARCH_STATUS.md, whether a stage is done or ready to move on (the data is usable, the coding scheme or instrument is ready, the design or analysis can be locked, a version can go to the advisor or be submitted): research-sop:gate. Where things stand, what to do next or today, a progress brief or report on the project for any reader (an advisor, a collaborator, an editor, a funder), which open tasks you can do alone: research-sop:next.
- Starting a new study, or bringing a project under tracking: research-sop:kickoff.
- A lesson the researcher wants kept so the way of working changes ("remember this next time", "so it does not happen again", what should change in how we work or in the kit): research-sop:retro.
Whatever the task and whatever route it takes: before you write any number, claim, quotation or contribution drawn from a manuscript, brief or data you were given, check it against the materials at hand (results and data files, logs, sources, the cited works, the preregistration), and tell the researcher first what does not hold. A request to write is not a sign that the checking was done.
Whatever the task, read the rule before you use, quote or judge the material:
- data from a platform or archive (posts, comments, user records, logs, scraped pages): <plugin>/rules/platform-data.md;
- a language model used to label, rate or simulate people: <plugin>/rules/instrument-calibration.md.
```
