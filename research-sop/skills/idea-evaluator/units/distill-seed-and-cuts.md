# The seed and the candidate cards

Job: An idea written as three seed sentences, what already exists read first, and two to four candidate topics cut from it, each with its card.

An idea is not yet a paper topic. "LLMs give bad legal advice" is an idea. "Which of two public
sources, statutes or forum answers, moves open-weight models' stated eviction deadlines,
measured against each state's current law" is a topic.

If the user brings a single, well-cut topic, skip the cuts (§2) but fill its card and
grade W1–W6 (`worth-doing-filters.md`), D1–D6 (`doable-filters.md`) and the kill tests
(`kill-tests.md`) on it as a single candidate.

## 1. The seed, and what already exists

**Write the idea as three sentences, the stake first:**
1. who is affected and what they face: a concrete type of person outside the sub-field,
   and the decision or question that is theirs (`<plugin>/rules/idea-audit.md` §0, lines 1
   and 2);
2. the phenomenon: what happens in the world, in plain words;
3. the mechanism you suspect.

If the three sentences cannot be written, the idea is still a topic area. Name the
reading or observation that would sharpen it, and stop. A seed whose first sentence cannot
be written is not sharpened by more data work: the reading or the conversation that would
name the affected person comes first.

**Record** the source and the date.

**Read what already exists before cutting anything** (SOP cross-cutting group 3):
- the idea log (`distill-path.md`);
- the researcher's own papers and the project's group map, as kill test 3 reads them
  (`kill-tests.md`);
- the project's existing outputs.

Say which candidate cards already exist there. A card that restates an existing paper or
queued item is not a new candidate. A fact no file holds follows
`<plugin>/rules/decision-rights.md` §3: if neither own-papers source exists, D-OWNPAPERS
applies, and the overlap checks here and in kill test 3 are INCONCLUSIVE.

## 2. Cut two to four candidate topics

**Candidates are generated from the stake, not from the data.** Before any cut, list two to
four pairs of the seed's first sentence: an affected person or an actor who can act, and
the question they face. Only then ask, for each pair, which data in hand or within reach
could answer it, and by which of the cuts below. A candidate that starts from what a
dataset allows, a contrast that happens to be clean, or a technique, with its stake added
afterwards, is the order `<plugin>/rules/idea-audit.md` §0 rules out.

The same pair can be cut several ways. Write at least two of these cuts, one of them
consequence-first:
- **Consequence-first.** The people affected, what changes for them, and how much.
- **Phenomenon-first.** A named platform, system or record where it happens.
- **Measurement-first.** A construct nobody has measured, and the instrument for it.
- **Comparison-first.** Two records, systems or groups whose difference is the finding.
- **Method-first** (for experimental ML / NLP work). A named task, and the method, model
  or benchmark that changes what can be done on it or what it is taken to measure.

For each candidate, fill a card, its stake row first:

| Field | What to write |
|---|---|
| The stake and its bearer | The four lines of the stake test (`<plugin>/rules/idea-audit.md` §0) for this candidate: who is affected and who can act, what they do today, what changes by the direction of the result, and the social question. A line that cannot be written reads MISSING. |
| Headline if it works | One sentence, in the form of the design's paradigm (project profile §paradigm; a mixed design uses the strand that carries the headline). Quantitative: one number slot and its comparator. For a manipulation: "X moves Y by ⟨n⟩ against Z". For a description or measurement: "Y is ⟨n⟩ where Z would give ⟨m⟩". Qualitative: the theme and its prevalence or scope as the design reports it. The headline stops at what the design measures; a social consequence is the stake, not the finding. Findings of equal weight split the candidate (W5, `worth-doing-filters.md`). |
| Headline if it fails | The null, stated as a bounded finding, and whether it is publishable: the venue profile's Topic and design bar records whether, and how often, its accepted papers report a non-significant result as a finding, with quoted instances. |
| The belief it tests | Fields 1-3 of `<plugin>/rules/spine-and-logic-chain.md` §0, filled for this candidate. |
| The reach | Field 11 of `<plugin>/rules/spine-and-logic-chain.md` §0, filled for this candidate: the social process and the theory or debate it changes, never a second site. |
| The data that carry the evaluation | Which data, and their role (W4). |
| The case and its reason | Why this platform or record: its prominence plus the property the design needs. |
| The closest work | Three to five closest works, including the researcher's own (§1), each with the axis on which the candidate differs, and whether that work could close the gap with one more arm, wording, model or variable. |
