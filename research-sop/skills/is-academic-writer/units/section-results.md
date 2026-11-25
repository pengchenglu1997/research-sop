# Results and qualitative Findings

Job: The Results moves (headline first, pooled first, no status label, nulls keep their slot) and the per-theme moves of qualitative Findings.

## Findings (qualitative)

Moves, per theme:

1. **The theme heading states the claim**, not a topic ("Participants treat the ranking as
   a verdict on their work", not "Rankings").
2. **What the theme is and its scope**, in the form `placement-map.md`, "Findings by paradigm", gives.
3. **Evidence**: excerpts with participant identifiers, chosen to show the theme's range,
   each followed by the interpretation it supports; an excerpt never stands alone.
4. **Variation and negative cases**: where the theme does not hold, and for whom.
5. Literature enters Findings only where the venue's papers integrate it there (venue
   profile §Norms); otherwise it waits for the Discussion.

## Results

Exhibit-first (see `exhibit-design.md`, "Exhibit-first drafting"). Per finding:

1. **Headline sentence asserts the finding** — before the table reference, in words a
   reviewer could quote in the meta-review, with its number and no qualifier; scope and
   tests come in the sentences after it (`readability.md`).
2. **Evidence walk**: the exhibit reference plus the 2–3 numbers that carry the claim, with
   effect size and uncertainty (`prose-positive.md` §1, Statistical reporting). **Pooled first,
   units after**: state the pooled result, or the range across units (models,
   configurations, subgroups), first. An exception that is part of the claim (a reversed
   direction, for example) may be named in a clause of the headline sentence; its values,
   threshold or interval statuses, and any other unit-level exceptions go in the next
   sentence, or in a dedicated "by model" paragraph when there are several. Lists of
   per-unit values go to the table or figure; the prose gives the range and names the
   exception. A sentence carrying five or more numbers is flagged (`review-readability-tests.md`,
   number density). Quote a condition's exact wording once, then call it by a short
   label.
3. **One interpretive step**, varied in form ("consistent with", "indicates", or a flat
   claim) — mechanism and theory wait for Discussion.
4. **No status label**: a result the design supports reads the same whether it was planned or found in the data; one the design cannot carry is not written as a result (`<plugin>/rules/insight-card.md`).
5. **Robustness**: one summarizing sentence with the range across specifications; details
   to appendix.
6. **Headings**: follow the venue's Results heading form (venue profile §param
   `results_heading_form`). Where its papers head subsections with the finding or the
   question, each heading states its finding or asks its RQ; a heading that names only a
   coined frame or a design object is rewritten. Where they use topic or RQ headings with
   the claim in a run-in head, that form meets the venue's practice, and a claim heading is
   a departure the profile grades (§param `results_heading_form` says whether it is
   permitted). Where the paper labels its RQs, the
   label goes where Introduction move 5 allows (a heading, a closing run-in or a section
   pointer). A miss is
   graded as the profile grades the item: a norm, a check or a free variable.

Captions assert claims, not topics. No enthusiasm adjectives on any finding that hasn't
passed the artifact gauntlet — the numbers make the case or they don't.

Finding micro-structure, when the venue or the argument benefits from numbered findings
(one per RQ or per exhibit; vary the surface form so the section does not read as a list):

```
Lead: the result in one sentence a reviewer could quote.
Evidence: the numbers, the exhibit, the conditions.
Qualification: scope and boundary (window, sample, instrument, spec range).
Pointer: what it implies for the next finding or for Discussion — one clause.
```

Each finding is specific, supported by an exhibit, and bounded; "surprising" is not a
requirement and is not asserted. Every RQ maps to a subsection or a labelled finding, so
Discussion can answer them one by one.

**Nulls keep their slot.** A direction the paper tested that did not hold, planned or not, gets
its own finding slot in the Results sequence, under the RQ it tests and in the same order
as the directions that held. It opens with a plain declarative sentence carrying its
number, followed by the rival explanations that bear on it. Those rival explanations then
have their one home here: the Discussion does not re-argue them, and where the null is on
the argument chain it names the surviving explanation in one interpretive clause (the
stated exception in `coherence-and-economy.md`, "Defence has a place"). It is
never placed under a robustness, sensitivity or alternative-explanations heading: that
block is for checks on findings, not for findings. Where the venue profile's Norms,
Results record where the venue's papers place nulls, that count is the venue's evidence
for this rule.
