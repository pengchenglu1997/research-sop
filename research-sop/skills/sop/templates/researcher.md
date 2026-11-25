# Researcher profile

<!-- Seed for <home>/researcher.md, copied by <plugin>/scripts/init_home.py when that file is missing. One file per researcher, read from every
project: skills cite it as "researcher profile §<Section>". Replace each {{...}} with your
own entry and delete the example under it. An entry that is empty or past its valid-until
date follows <plugin>/rules/decision-rights.md §3 (its default applies; the researcher's
answer is written here, dated). Project facts belong in
each project's ./RESEARCH_STATUS.md (## Project profile); assistant working rules belong in
<plugin>/rules/behaviour-rules.md; how the researcher wants the
assistant to work belongs in <home>/preferences.md. This file is tracked in the researcher's own data
repository (research-home), kept private; what must not travel goes in the untracked companion named under "Private details"
in ## Identity. The examples come from unrelated fields on purpose. -->

Last reviewed: {{YYYY-MM-DD}}

## Identity

- **Name:** {{name as it appears on papers}}
  - e.g. "Ana Ruiz"
- **Default affiliation:** {{department, institution; used unless a project names another}}
  - e.g. "School of Public Health, a state university"
- **Languages:** {{language to converse in by default; languages for papers}}
  - e.g. "converse in Spanish unless I write in English; papers in English and Spanish"
- **Private details:** the file `researcher-private.md` in `<home>/private/`
  (tracked only for its `README.md`, which states the folder's
  rules; the file itself never travels and is absent on a new machine until the researcher
  writes it; a step that needs an item from it and finds none is `pending: <item>`,
  decision-rights §3, H6). It takes, under the same section names as this file, what a tracked
  profile must not carry: the people around the work (mentors, advisors, instructors,
  collaborators, recommenders) with their affiliations; reviewer roles; submission ids and
  registration ids with embargo dates; the submitted titles of papers under review;
  verbatim claim sentences; named application targets and contact targets; unpublished
  headline numbers; and any closed decision that names a third party or an account of
  conduct. This file keeps a pointer in its place ("private" in a cell, or "names private"),
  and a memory or note file named after a person is cited with a placeholder in its name.
  A skill reads the private file only when it needs one of those items, and copies nothing
  from it into a project file, a digest, a venue study folder, an args file or a commit.

## Spine

The settled research argument that connects the papers. idea-evaluator grades each
candidate topic against it (W1); a candidate off the spine is labelled a side project,
not rejected. "None yet" is a valid entry, and W1 is then graded n/a.

- **Argument:** {{two to four sentences}}
  - e.g. "Rating systems decide which gig workers are visible; visibility decides income;
    income records decide which regulation gets argued for; regulation changes the ratings."
- **Status:** {{settled YYYY-MM-DD | draft | none yet}}
  - e.g. "settled 2026-03-01, agreed with advisor"
- **Coined constructs:** {{terms introduced, one line each}}
  - e.g. "rating debt: the gap between a worker's rating and the rating a newcomer needs to get work"
- **Closed arguments:** {{framings decided against, with the date and the reason}}
  - e.g. "2026-02-10: not framed as algorithmic bias; the claim is about measurement, not intent"

## Methodological commitments

One row per commitment. "Applies to" names the designs where it binds, so each project
records which ones apply (project profile §commitments_applied) and states the cost of
any it keeps beyond what the venue asks.

| Commitment | Applies to | Why it is kept |
|---|---|---|
| {{commitment}} | {{designs where it binds}} | {{the failure it prevents}} |
| e.g. member checking of themes with participants | interview and ethnographic strands | themes read into the data by the coder alone |

## Portfolio

- **Priority ladder** (valid until {{YYYY-MM-DD}}): {{ordered items, highest first}}
  - e.g. "journal revision due 2026-11-30 > grant report > new survey study > everything else (valid until 2026-12-15)"
- **Open execution windows:** {{what is running, with its end date}}
  - e.g. "revise-and-resubmit to an urban-studies journal, ends 2026-11-30"
- **Next scheduled idea review:** {{YYYY-MM-DD}}
  - e.g. "2026-12-01: ideas in the idea log are graded then, not before"
- **Pivot protocol:** {{what happens when the urge to switch projects comes up during a window}}
  - e.g. "write the idea to the idea log with one line on why now, return to the top rung, decide at the scheduled review"

## Own papers

One row per paper, submitted or not. Kickoff seeds each project's
`outputs/group_internal_map.md` from the rows that share data or a question with it, and
idea-evaluator's kill tests check new topics against them.

For a paper under review, the row here carries a working title, "private" in the
Submission id cell and a paraphrased claim; the submitted title, the id and the verbatim
claim sentence are the same row in the private file (Private details, ## Identity).

| Key | Title | Project path | Venue | Status | Submission id | One-line claim | Data |
|---|---|---|---|---|---|---|---|
| {{key}} | {{title, or a working title while under review}} | {{path}} | {{venue}} | {{opens with the status word and date: idea / drafting / submitted / under-review / revise / accepted / rejected / desk-rejected / withdrawn / shelved / published YYYY-MM-DD}} | {{none, or "private" while under review}} | {{claim, paraphrased while under review}} | {{data sources}} |
| e.g. transit-wait | bus reliability and neighbourhood income (working title) | ~/projects/transit-wait | an urban-studies journal | under review | private | late buses cluster in low-income tracts after service cuts | city vehicle-location feed 2019–2024 |

## Idea log

- **Path:** {{default `<home>/idea-log.md`; a project may override it in project profile §idea_log}}
  - e.g. "~/Documents/research/idea-log.md"

## Reference library

- **Library:** {{none, or the cross-project literature library named in `~/.claude/library-root`; its rules are `<plugin>/rules/reference-library.md` §6d}}

## Closed decisions

Cross-project decisions not to reopen.

| Date | Decision | Why | Reopen only if |
|---|---|---|---|
| {{YYYY-MM-DD}} | {{decision}} | {{reason}} | {{condition}} |
| e.g. 2026-05-10 | no second archive for the oral-history line | digitisation cost exceeds the remaining funding | a partner library funds the scans |
