# Grade each lesson and translate it into edits

Job: Each lesson graded by what it would have saved, turned into one kind of edit, and routed to the assistant side, the researcher side or both, and the five-answer collision check before any diff.

1. **Grade each lesson** by what it would have saved, in the severity words of
   `<plugin>/rules/severity-tags.md`: a wrong finding, a wasted month or a refuted premise is
   CRITICAL, days of work MAJOR, hours MINOR. CRITICAL and MAJOR lessons
   become checklist items or pitfalls; MINOR lessons become a clause in an existing item
   or are dropped.
2. **Translate lessons into edits.** Each becomes ONE of: a new checklist item in the
   relevant phase (actionable, starts with a verb, states the failure it prevents); a new
   Known-pitfall bullet (the failure mode, not "be careful"); a revision or deletion of an
   existing item; a cross-cutting practice (only if it applies to every phase); or a change
   to a *skill* rather than the SOP, when the defect is in how the assistant works (if the
   same tell or the same analysis error keeps recurring, fix the skill's instruction, not
   the output).

   **Route by who executes the practice, and check the other side.** The SOP is what the
   researcher follows; `<plugin>/rules/*.md` and the skill files are what the assistant
   executes. A lesson placed only in the SOP does not change assistant behaviour, because
   only `next`, `kickoff`, `gate` and `sop` read the SOP, and then only its phase checklists; a lesson placed only in a skill does not reach the
   researcher's own checklist. So for every lesson, answer both questions:

   - *Does the assistant have to do something differently?* Then it needs a home in
     `<plugin>/rules/` (behaviour-rules, red-lines, gates, preregistration, idea-audit,
     novelty-audit, literature-protocol, reference-library, gauntlet-form, instrument-calibration,
     identification-and-access, spine-and-logic-chain) or in the skill that runs that step,
     named by file. Edit the source under `<kit>/research-sop/` (`change-the-sop.md`), never `<plugin>`,
     which is the release copy.
   - *Does the researcher have to do something differently?* Then it needs a home in the
     SOP, as a phase item, a pitfall, or a cross-cutting practice.

   Many lessons need both, and then one side states the rule and the other points to it
   rather than restating it. A lesson that produces an artifact on one side and a duty to
   read it on the other is the case most often left half-wired: the writer and the reader
   are different files, and both have to be edited. Record the routing in the retro's
   landing table, one row per lesson, with the file each half landed in.

3. **Collision check, before any diff.** For each edit, write five answers: (1) the
   rule's one home (an existing rule keeps its home; a new rule gets a registry row in
   `<kit>/CONTRACT.md` §5); (2) the budget it consumes (always-loaded lines, abstract or
   page space, a phase's item count, the term budget, the stake's roles); (3) what makes
   room for it; (4) which existing rule it collides with and which precedence rule decides
   (`<plugin>/rules/writing.md` §1; `<plugin>/rules/gates/common.md` §1); (5) the
   regression test that shows nothing else broke. An edit without all five gets no diff.
