# RESEARCH_STATUS — {{project name}}

> Managed by the research-sop plugin. `/research-sop:next` reads and updates this file;
> `/research-sop:gate` appends to the gate log. SOP reference: <plugin>/rules/sop/ (plugin version at kickoff: {{x.y.z}})

## Project profile

<!-- key: value lines; skills cite them as "project profile §<field>". An empty field
follows <plugin>/rules/decision-rights.md §3 (D-PROFILEFIELD, or the field's own default);
its question waits in ## Open questions. Researcher-level facts (spine,
priority ladder, execution windows, own papers, methodological commitments) live in
<home>/researcher.md; the fields below record only how this study relates
to them. -->

project_key: {{short key used in file names and paper keys}}
one_line: {{one-line description}}
paradigm: {{quantitative | quantitative, experimental ML-NLP (the contribution is a method, model, training recipe or benchmark) | qualitative | design science (an artifact and its evaluation) | mixed (strands: ...)}}
papers:
  - {{key}} — {{working title}} — {{target venue and year}} — {{status word}} {{YYYY-MM-DD}} — home {{path of the paper's RESEARCH_STATUS.md, relative to the project root}}
  (one line per paper; form and status words in `<plugin>/rules/paper-state.md`)
lines: {{key — one line per research line the study serves}}
venue_chain: {{venue 1 — deadline — notification; fallback venue 2 — ...}}
venue_profiles:
  - {{venue}} — {{venues/<venue>.md | no profile yet}} — {{missing: <topic-design | writing> pass, due YYYY-MM-DD (a `partial` pass counts as missing) | none missing}}
  (one line per venue; the status itself is the profile's ## Calibration status block, never copied here)
problem_map: {{outputs/problem-map-<date>.md | not yet}}
seen_data: {{none | which outcome data were opened, when, and what they showed (`<plugin>/rules/insight-card.md`)}}
collaborators: {{name; role; affiliation — one entry per person, advisor included; who claims what is in outputs/group_internal_map.md}}
weekly_hours: {{n}}
access_tier: {{tier from the table in <plugin>/rules/identification-and-access.md §1, with what can and cannot be run because of it}}
commitments_applied: {{which of researcher profile §Methodological commitments apply to this design; the reason for any that does not}}
spine_fit: {{on the spine | side project | n/a (no spine recorded) — one line from idea-evaluator W1}}
priority_rank: {{place on researcher profile §Portfolio ladder, with the ladder's valid-until date}}
idea_log: {{researcher default | path of a project-specific idea log}}
library_map: {{Reference/ and outputs/group_internal_map.md | other locations}}
studies_run_here: {{kit studies run from the project (venue calibration, tech inspiration), with dates and paths | none}}

## Overview

- **Venue facts (fetched):** {{per venue: scope/exclusion note — CFP URL, fetched YYYY-MM-DD}}
- **Data sources:** {{sources, with origin papers read (Y/N)}}
- **Started tracking:** {{YYYY-MM-DD}}

## Research brief ({{frozen YYYY-MM-DD | DRAFT, not frozen (D-BRIEF)}})

- **Topic:** {{one line}}
- **RQ1:** {{answerable question}}
- **RQ2:** {{...}}
- **RQ3 (optional):** {{...}}
- **Angle:** {{the sentence that distinguishes this paper from its nearest neighbor}}
- **Societal stake:** {{the public-scale question this paper ultimately serves and who bears it, in one sentence; it is why the RQ is asked and where the conclusion lands. For instance: "whether algorithmic shift scheduling makes low-wage income less predictable"; "whether open-data portals widen who can scrutinize public spending"}}
- **Path from findings to stake:** {{which finding bears on it, and how far the evidence carries the claim}}
- **Insight (`insight`):** {{the `<plugin>/rules/insight-card.md` card, dated: claim / why it matters, to whom / refuted by / strongest other explanation / seen data}}
- **Spine sketch (`spine_sketch`):** {{`<plugin>/rules/spine-and-logic-chain.md` §0 fields 1 (with where the belief is stated), 5, 9 and 11 (the reach, read for the contribution type), each marked planned}}
- **Contribution ledger:**

  | Who benefits | What they get | How they will know | Evidence | Not yet done |
  |---|---|---|---|---|
  | {{named group or practice}} | {{finding, tool, data, standard}} | {{where it is published, released, or handed over}} | {{exhibit or record}} | {{...}} |
- **Data role (`data_role`):** {{one sentence naming what is studied and the role each data source plays in it (the audited object, the evaluation data, the context)}}
- **Case reason (`case_reason`):** {{one sentence: why this case and not another}}
- **Gap (`gap`):** {{the spine's gap (`<plugin>/rules/spine-and-logic-chain.md` §0 field 4, a fact about the world), worded the way the venue's own papers argue a gap}}
- **Distillation block (`distillation_block`):** {{outputs/distillation-<date>.md, the distillation block the distillation wrote}}
- **Intended reader:** {{venue community}}
- **Contribution type:** {{empirical (substantive: what it shows about a social process, and what it changes in the theory that explains it) / methodological / theoretical / dataset / artifact / survey / position}}
- **Brief amendments:** {{none | YYYY-MM-DD: what changed and why (also in decision log)}}

## Idea audit ({{YYYY-MM-DD}})

- **Verdict:** {{Proceed / Proceed with revisions / Hold / Pivot}}
- **Flags:** {{F# severity one-line, ... | none}}
- **Capacity:** {{estimate vs timeline; Green / Yellow / Red}}
- **Substantiveness:** {{the five boxes of <plugin>/rules/idea-audit.md §4, each pass or fail with its line}}

## Current phase: {{Phase N — name}}

### Phase checklist
{{copy of this phase's checklist from its unit under <plugin>/rules/sop/, checkboxes preserved; each checked item carries a one-phrase evidence note}}

### Exit criteria
{{copy from the phase's unit under <plugin>/rules/sop/}}

### Skill routing for this phase
{{from the route table of `/research-sop:next`, the row of this phase: primary skill, the units or modules it reads, adaptation note}}

## Next 3 actions

1. {{action — why now (deadline / dependency)}}
2. {{action}}
3. {{action}}

## Blocked / waiting on

- {{blocker, owner, since when | "nothing"}}

## Open questions

<!-- The questions about the project only the researcher can answer, one row each, so the
next session neither re-asks nor forgets. Who writes a row, who reads it and when it is
listed again: <plugin>/rules/report.md, "Open questions". Needed by is a date (YYYY-MM-DD) or
"none", never an event ("before the analysis plan"): write that step's planned date, and the
event in the question. The default is in force from the
day the row is opened; an answered row moves to the decision log with the answer. -->
| Question | Default | Open since | Needed by | Answer goes to |
|----------|---------|------------|-----------|----------------|
| {{weekly effective hours on the project}} | {{capacity check pending: weekly hours}} | {{YYYY-MM-DD}} | {{YYYY-MM-DD, or none}} | {{project profile §weekly_hours}} |

## Future-work buffer

<!-- Analyses and extensions that did not pass the expansion admission gates or closure, each with its full design preserved as the next paper's seed. -->
- {{YYYY-MM-DD — item — why deferred — where its design is recorded | "empty"}}

## Gate log

| Date | Gate | Verdict | Conditions / CRITICAL | Record |
|------|------|---------|-----------------------|--------|
| {{YYYY-MM-DD}} | {{Phase N exit / stage name}} | {{PASS / PASS WITH CONDITIONS / FAIL}} | {{...}} | {{outputs/gates/....md}} |

## Decision log

<!-- One line per non-obvious decision (scoping, exclusion, operationalization, brief amendment): -->
| Date | Decision | Why | Agreed by |
|------|----------|-----|-----------|
| {{YYYY-MM-DD}} | {{decision}} | {{rationale}} | {{who}} |

## Phase history

| Phase | Entered | Exited | Gate record |
|-------|---------|--------|-------------|
| {{Phase N}} | {{YYYY-MM-DD}} | — | |

## Weekly log

<!-- Appended by /research-sop:next or manually. Newest first. -->
### {{YYYY-MM-DD}}
- Moved: {{what progressed}}
- Blocked: {{what's stuck}}
- Next: {{top actions}}
