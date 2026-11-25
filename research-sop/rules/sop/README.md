# Research SOP — IS & data analysis projects

The reusable process, one unit per phase. It is instantiated per project by
`/research-sop:kickoff` and changed only by `/research-sop:retro`; every change is recorded in
`<home>/records/sop-changelog.md`.

## The units

| Unit | Holds |
|---|---|
| `phase-0.md` | Discover and define: the problem, the question, the insight |
| `phase-1.md` | Literature positioning |
| `phase-2.md` | Research design |
| `phase-3.md` | Data collection and measurement construction |
| `phase-4.md` | Analysis |
| `phase-5.md` | Writing |
| `phase-6.md` | Submission and revision |
| `track-d.md` | The data-paper addendum (a dataset as the contribution) |
| `cross-cutting.md` | Eight groups of practices that apply in every phase |

Read the unit of the current phase and `cross-cutting.md`; read another unit when a step
names it. "SOP Phase 4" in any file means `phase-4.md` here.

## How to use the units

- Each phase has a **Goal**, a **Checklist**, **Exit criteria** (definition of done) and
  **Known pitfalls** (grown from retrospectives).
- Phases are roughly sequential, but iteration between adjacent phases is normal (analysis
  often sends you back to data collection).
- Per-project progress lives in that project's `RESEARCH_STATUS.md`, not here.
- Facts come from three profiles: the researcher profile (`<home>/researcher.md`), the project profile (the
  `## Project profile` block of `./RESEARCH_STATUS.md`) and the venue profile
  (`<home>/venues/<venue>.md`). A step that needs a fact no file holds follows
  `<plugin>/rules/decision-rights.md` (missing facts).
- Which skill runs each step is the routers' business (the route table of `/research-sop:next`, and the skill descriptions);
  a unit names a skill only as the thing to invoke.
- To change a unit, run `/research-sop:retro`. It edits the unit's source in the kit's checkout,
  never the installed copy, and the change reaches sessions through a release on the
  researcher's word (`<plugin>/rules/decision-rights.md` D-AMEND, D-RELEASE).

## The four stages (double diamond)

The phases run inside two diamonds. Each diamond opens before it closes, and each exit has
a human reader whose words are written into the decision log, verbatim and dated, the same
day.

| Stage | What opens or closes | Phases | Exit and its reader |
|---|---|---|---|
| Discover | opens the problem: the phenomenon, who it affects, what exists, what data could show, several ways to ask | Phase 0, the problem map | the problem map, read by the advisor or a person in the domain |
| Define | closes on one question and one insight written before the outcome data are seen | Phase 0, distillation to the frozen brief | the brief with its insight card and contribution ledger; the idea audit |
| Develop | opens the design: positioning, alternatives, pilots, instruments, the results that would change the plan | Phases 1–3 | the framework and instrument freezes |
| Deliver | closes on findings and a contribution that reaches the people the ledger names | Phases 4–6 and the decision | the submission, the decision triage, the retro |

- **Insight before data.** The insight card is written before the outcome data are opened;
  what counts as seen data, and what a finding from it may claim, is defined in
  `<plugin>/rules/insight-card.md`.
- **A working system is a means, not the contribution.** The contribution ledger names who
  gains what, and how they will know; it is built at Define and reconciled at Deliver.
- **Three feedback loops.** People: the exit readers above. Reality: real reviews,
  backtested against the simulated panel, and the use of what was released. The kit:
  retro, pilots and the trigger matrix.
