# Scaffold and outline

Job: From a research core to a spine, an outline, a spec-abstract and the working files, then the outline of each section.

## 1. Scaffold

1. Extract the research core: phenomenon, data and method, contribution type (empirical /
   methodological / framework / dataset), target community. Pull these from
   `RESEARCH_STATUS.md` when it exists; an element no file or message holds follows
   `<plugin>/rules/decision-rights.md` §3 (H6).
2. Fill the contribution spine (`<plugin>/rules/spine-and-logic-chain.md` §0; read the target venue profile's
   "Contribution pattern" section first when it has one) and write it to
   `outputs/spine-card-<date>.md`; then fill the IS thinking template and run its five
   consistency checks (§1-§2). Every failure is fixed before any prose. Without the
   research-sop plugin this step is skipped with a one-line warning (SKILL.md,
   Dependencies).
3. Propose a numbered section outline with a one-sentence job per section. Default for
   computational papers: Intro / Related Work / Data and Context / Method / Results /
   Discussion / Conclusion; data papers follow the venue's essay structure (Track D).
4. Write the spec-abstract: a rough abstract plus 2–4 contribution bullets with `⟨slot⟩` or
   `[VERIFY]` for numbers, built from the spine: the takeaway, then the findings in roster
   order, then the stake. Outline and spec are delivered as a marked draft, and the
   report lists them under "Needs you" (`<plugin>/rules/decision-rights.md` H3, D-WORDING).
5. Start the Evidence Map (`evidence-sources.md` §2), the contribution-to-evidence
   trace (`results-claims.md` §2), and the **claim placement map** (`placement-map.md`) as
   working files in `outputs/`; they travel with the draft. The placement map is where
   readability is decided: one home per claim per role, one home per objection, one home
   per motivation, word budget per section. The budget comes from `budget-measure.md`:
   the venue's author kit (total and prescribed sections), the measured section shares of
   the calibration papers, and the paper type; written to
   `outputs/section_budget_<venue>.json` and copied onto the map. Changing the venue
   re-derives it and re-sizes the map.

## 2. Outline

Per section: Goal (one sentence), Moves (3–5 beats), Transition. Each move is one step of
the argument and one paragraph; the moves' topic sentences, read in sequence across the
section, must state the argument with no gap and no repeat (write those sentences here,
as the outline). Objections appear only in the moves the placement map assigns them. Related Work clusters by
conversation with venue-community anchors first; each cluster ends with what it offers the
design and what it leaves open. Methods run design → data → operationalization →
estimation → threats, with the top two threats inline. Run the intro logic-chain check
(`section-introduction.md`) here; every failed arrow is fixed before drafting.
