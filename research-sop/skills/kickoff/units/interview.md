# Files, an existing status file, and the interview

Job: The install check, never overwriting a status file, and the project profile gathered in one interview batch with fetched venue facts.

1. **Check the install** first (`<plugin>/rules/decision-rights.md` §5, "The kit is not
   installed"). A gate row with no
   SOP item behind it is advisory (`<plugin>/rules/gates/common.md` §1, "Which ruler governs").
2. **Check for an existing `RESEARCH_STATUS.md`.** If present, do not overwrite
   (decision-rights D-OVERWRITE); add what it lacks (a draft brief, a gate log, a
   `## Project profile` block) and list the additions under "Decided without you" (A4).
3. **Gather the project profile** from the argument, the conversation, and project files
   (CLAUDE.md, README, drafts, `outputs/*.md`). Decide the distillation's path first (`map-and-distill.md`: the
   ladder and windows, the override, an idea-log entry to promote); on the logged path,
   fetch only each venue's deadline and skip the batch. Ask the user only for what cannot
   be inferred, in the one interview batch, covering every field of the `## Project profile` block in
   `<plugin>/shared/status-template.md`, each question with its default (decision-rights §4): project key and one line (D-PROFILEFIELD); paradigm (quantitative, qualitative,
   design science or mixed, with its strands; D-PROFILEFIELD); papers and research lines (D-PROFILEFIELD); RQs even if draft (H1, D-BRIEF); current phase
   (many projects start mid-pipeline; D-PROFILEFIELD); target venue chain and deadlines (D-VENUECHOICE; a deadline known only by month, D-WINDOW); collaborators and
   advisor, each with role and affiliation (D-COLLAB); data sources and access tier (D-ACCESS); which outcome data have already been opened, when, and what they showed (project profile §seen_data; "none" is an answer; D-SEENDATA); weekly effective
   hours on the project (D-HOURS); which of researcher profile §Methodological commitments apply to
   this design, with the reason for any that does not (D-COMMITMENTS); the project's rank on researcher
   profile §Portfolio (D-LADDER); the idea-log path (default: the researcher profile's); the library
   map (default: `Reference/` and `outputs/group_internal_map.md`); kit studies run from
   the project (default: none). Write the answers into the block, and each unanswered
   question into the status file's open questions (`<plugin>/rules/report.md`, "Open questions"). For every venue
   named, run the fetch of `<plugin>/rules/literature-protocol.md` §1 (load
   `WebSearch`/`WebFetch` via `ToolSearch`) and record scope, exclusions, deadline,
   notification, and the URL + fetch date in the status file.
