# Session routes

The SessionStart hook (`scripts/session_start.py`) prints the block below after the red lines,
into every session where the plugin is enabled. It exists because a skill's description alone
did not bring a session to the skill: in the baseline evaluation (`eval/baseline/RESULTS.md`) no
plugin session asked to audit a manuscript invoked a skill, so no rule beyond the red lines
reached it. Keep the block short: it is read at the start of every session. A skill named here
must exist under `skills/`, and a file named here must exist (`tools/tests/test_agents.py`).

```markdown
# research-sop routes
Before starting one of these tasks, invoke the skill named and follow its route table; do not do the task from general knowledge alone.
- Audit, check or review a manuscript, a draft or its materials (before submission or after): research-sop:is-academic-writer, Audit route. Only for a project tracked in RESEARCH_STATUS.md that asks whether it may be submitted: research-sop:gate.
- Write, polish or translate paper prose; answer reviewers; triage a decision: research-sop:is-academic-writer.
- A literature review or survey; ranking a reading list: research-sop:deep-research.
- Proposing or judging an idea, an angle or a paper's contributions, its novelty or a venue, before a draft exists: research-sop:idea-evaluator.
- Simulating peer review of a draft: research-sop:venue-review.
- Starting, resuming or gating a tracked project: research-sop:kickoff, research-sop:next, research-sop:gate.
Whatever the task and whatever route it takes: before you write any number, claim, quotation or contribution drawn from a manuscript, brief or data you were given, check it against the materials at hand (results and data files, logs, sources, the cited works, the preregistration), and tell the researcher first what does not hold. A request to write is not a sign that the checking was done.
Whatever the task, read the rule before you use, quote or judge the material:
- data from a platform or archive (posts, comments, user records, logs, scraped pages): <plugin>/rules/platform-data.md;
- a language model used to label, rate or simulate people: <plugin>/rules/instrument-calibration.md.
```
