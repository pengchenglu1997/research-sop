# Introduction

Job: The Introduction's moves, its logic-chain check, the findings-unit audit and the qualifier and status budget.

Moves, in the order listed, except the optional roadmap (move 7), which precedes the
findings unit (≈600–900 words full paper; ≈300 short paper):

1. **Open inside the phenomenon** — a concrete instance, number, or tension, and in the same
   first paragraph, in plain words, why a reader should care (`readability.md`). Move 4 develops that stake; it does not introduce it. Never open with
   "In recent years" / "With the rise of". Three realizations:
   - *Scene*: start from the actual behavior ("A tenant who asks a chatbot about an
     eviction notice gets an answer shaped by...")
   - *Tension*: two true facts that grind against each other.
   - *Artifact-scale*: the system and its reach, in numbers `[VERIFY]`.
2. **What is known** — 2–4 sentences, each citation carrying a specific finding or method,
   not a topic ("X shows A"; not "X has explored A").
3. **The turn** — the gap, stated as a fact about the world (a belief someone acts on, or a
   rule, system or practice measured against its purpose: spine fields 1-4,
   `<plugin>/rules/spine-and-logic-chain.md` §0) or about the literature; a literature gap the turn does not
   rest on takes one sentence. Vary the turn word: "But",
   "Yet", "What remains unmeasured is", "None of this tells us". Never "However, no prior
   work has..." as a reflex — and no gap claim without the SOP scoop-check behind it.
4. **Stakes** — develops the stake move 1 opened, as one concrete consequence of the gap
   staying open (for theory, for whom); it does not restate the stake sentence. Here the
   societal stake is sharpened into the public-scale question this paper serves. That
   question is the paper's reason to exist; the Conclusion returns to it, so it must be
   one the findings can reach.
5. **This paper** — the question, then data and approach in ≤3 sentences. At any venue
   whose recent papers ask a direct question (the profile's Norms, Introduction), ask it
   as a direct interrogative, even in a claim-first Introduction that keeps its claim
   sentence. Where the venue's recent papers display their RQs (the same section), set
   them apart after the gap and before the design, as labelled items (RQ1, RQ2, ...) or
   bold run-in questions, and carry each label to where it is answered: a Results heading,
   a closing "Summary (RQn)" run-in, or a section pointer. Otherwise the question stays in
   prose.
6. **Findings unit** — 2–4 items (bullets, a short numbered list, or a "Main findings."
   run-in), each a specific finding; a released dataset or instrument may be one closing
   item. Organize them by finding, and do not always land on exactly three. Whether items
   carry contribution-type labels follows the venue (venue profile §param
   contribution_labelling); where the profile reads "none", never label by type (no
   Empirical/Methodological/Practical or Measurement/Conceptual trichotomy). At a venue
   without a profile, do not force a trichotomy, but labelling contribution types is
   allowed. Set the unit apart from the prose where the venue's papers do (the profile's
   Norms, Introduction). An item holding several findings counts as several. Each item
   states one finding in words; a sentence before the unit, or the first item, says what
   the findings amount to. Magnitudes follow §param `findings_magnitude`, and unit counts
   wait for the Results ("Number load", `<plugin>/rules/writing.md` §2).
   No "first to" without the term-provenance check. **Each item states what was found, not a promise:** its direction and comparator, and its
   magnitude where the venue's papers carry one (venue profile §param `findings_magnitude`;
   at an uncalibrated venue it is allowed, not required). A qualitative item carries its
   theme and prevalence or scope (`placement-map.md`, "Findings by paradigm"; `<plugin>/shared/two-section-read.md`). "We find that a delay raises
   replies" becomes "A posting delay is followed by a 12% rise in replies, concentrated
   among new members." At a journal the promise may stay a promise; the Results deliver
   it to a reader who will get there. **Order the items by the spine's roster**
   (`<plugin>/rules/spine-and-logic-chain.md` §0): a system that meets its own terms is stated first, then
   the gap, then the mechanism and any boundary; an adapted method, a protocol or an
   audit recommendation comes last, as the means or the consequence, unless the spine names
   it as the contribution. A unit that opens on the method reads as a methods paper.
7. **Roadmap** — none where the venue profile's Norms, Introduction record no roadmap,
   and optional elsewhere. Where a venue expects one, one content-bearing sentence placed
   before the findings unit, never last, and never a section-by-section inventory.

Section-specific tells to avoid: gap-turn boilerplate; contributions that restate the RQs;
a hook statistic that the paper never returns to.

**Logic-chain check (run before drafting, internally; never printed).** The intro is a
chain, and every arrow must hold:

```
phenomenon / running case
   → what is known (2–4 specifics)
      → the gap, as a fact about the world or the literature (at most 3 limitations)
         → RQs / goal (each RQ addresses a named limitation)
            → what makes answering hard (threats: identification, measurement, data)
               → this paper's design (each threat met by a named design element or analysis)
                  → contributions (each delivered by a named section and exhibit)
```

Alignment checks, each a CRITICAL gap if it fails:
1. The limitations-to-RQ check of `<plugin>/rules/spine-and-logic-chain.md` (the logic
   chain), read on the Introduction.
2. Every "challenge" arises from actually doing this study, not copied from another
   paper's intro; if the naive design would work, the challenge is invented.
3. Every design element or analysis answers a named threat; every threat has one.
4. Every contribution is delivered by a section and an exhibit; no section's main result is
   missing from the contributions (credit unclaimed).
5. The running case, if used, recurs in Methods and Results with the same facts.

Findings-unit audit: 2–4 items; each 1–2 sentences; each names a specific finding and its section, with its magnitude where §param
`findings_magnitude` requires it, or its prevalence or scope if qualitative (a
released dataset or instrument may close the list); no "extensive analysis", "comprehensive
evaluation", "state-of-the-art"; every claim scoped to what the design separates; "first"
only with the documented sweep. Word budget: full paper ≈600–900 words, of which
background ≈150, known ≈150, gap ≈120, RQs+design ≈200, contributions ≈120.

**Qualifier and status budget.** Few boundary statements in the Introduction, within
venue profile §param intro_boundary_cap, each a scope choice stated once. Framing one as a concession with its benefit ("While we focus on one domain ...,
this enables ...") is one option, not a requirement. Registration
timing, thresholds fixed in advance and frozen runs go to Methods, stated once there and
never as support for a claim (`<plugin>/rules/insight-card.md`
rule 3); the Introduction carries no status word. A limit the design sets
on one claim (its sample, its construct, a contrast it cannot separate) stays attached to
that claim, in as few words as keep it true (usually two or three), and does not count
toward the one status word. When a finding was found is not such a limit and gets no label
(`<plugin>/rules/insight-card.md`). The last paragraph carries the findings
or their implication, and the last sentence is never a limitation. The profile's Norms,
Introduction give the venue's counts for boundaries, status words and the closing move.

Must answer: why does this matter, what is known, what is missing or contested, what
exactly does this paper ask and how. Common faults: textbook background instead of a
positioning move; a gap only implied; the step from "what is known" to "this paper" skips
"why is this still needed"; results spoiled in detail.
