# Section moves: conventions and the claim placement map

Job: The conventions every section unit follows (moves, not templates; venue figures; findings by paradigm) and the claim placement map that gives each claim, objection, stake and exhibit one home.

NOT fill-in-the-blank templates. Each section unit lists the rhetorical MOVES the section
must make, plus 2–3 *different* ways the key sentences can be realized. The example sentences
are illustrations of a move — never reuse their wording; a reviewer who has seen "The remainder
of this paper is organized as follows" a thousand times is reading for exactly that. Vary
surface form every time; keep the moves.

**Venue figures.** The section units carry no venue's counts or caps. Each is read from the
target venue's profile: a parameter by its key (venue profile §param <key>, keys in
`<plugin>/shared/venue-profile-template.md`), a norm from the profile's Norms or Topic and design bar section,
with its count there. An `Example (<venue> profile, <year>)` line shows one venue's value
for scale and grades nothing elsewhere. At a venue without a profile no figure applies
(`<plugin>/rules/venue-calibration.md`).

**Findings by paradigm** (project profile §paradigm). Where a section unit asks a finding to
carry its number, magnitude or direction, that holds for a quantitative finding. A
qualitative finding carries its theme and its prevalence or scope as the design reports it
("in 14 of 22 interviews", "at all three sites"). A mixed-methods paper applies each form
to its own strand.

---

## Claim placement map (built before any prose)

Readability and coherence are decided here, not in polishing. From the thinking template
(the RQs, findings, threats, contributions), write one table and keep it with the draft:

```
| Claim / finding | Announced (abstract) | Promised (intro) | Shown (results §) | Interpreted (discussion ¶) | Closed (conclusion) |
| Objection / threat | Answered where (Methods § / alt-explanations ¶ / Limitations / a null's Results slot, for its rival explanations) — once |
| Motivation / stake | Stated where (intro ¶) |
| Societal stake | Opened where (Introduction first paragraph; developed in move 4) → reached where (Discussion implications ¶, from which named finding) → closed where (last paragraph of Conclusion); the three roles are `closure-and-stake.md` §2 |
| Exhibit | Which claim it carries (one), where that claim is stated in prose, and what a reader would see if the claim were false |
```

The exhibit row is the hinge between this map and `exhibit-design.md` §2: a claim that carries the
contribution and has no exhibit will be asked to stand on prose alone, and an exhibit
carrying no claim on this map is decoration that costs page budget. Fill both directions
before any plotting.

The map carries the rules of `closure-and-stake.md`: the one home per role, per objection
and per motivation (§1), the closing of the argument in the abstract, introduction and
discussion, with its chain of links (§1), and the stake's three roles (§2). When drafting a
section, write only what the map assigns to it; when a
sentence wants to say something that belongs elsewhere, it goes there or is cut. The map
is also the reference for the repetition ledger at review time
(`review-argument-ledgers.md`).

Word budgets are set on the map too, per venue: derived in `budget-measure.md` from the
author kit's total, the venue's prescribed sections if any, and the measured section
shares of 3–6 recent papers at that venue (`outputs/section_budget_<venue>.json`). The
generic figures (a full computational paper: abstract 200–250, intro 600–900, related
work 600–900, data and method 1,200–1,800, results 1,200–2,000, discussion 800–1,200,
conclusion 150–250) apply only while no venue is known. A section over budget is cut by
the deletion test or by moving content to its home, not by compressing every sentence;
a section under budget signals a missing move, not a call to pad.
