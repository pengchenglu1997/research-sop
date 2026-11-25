# Final-pass checklist

Job: The mechanical checklist run over every block of prose before it leaves.

Run mechanically over every block of prose before output:

1. Search for every banned word and frame of `prose-bans.md` §1 and §2 — zero hits.
2. Count triads on the page — more than 2, break some.
3. Read the first sentence of each paragraph alone — does the sequence of topic sentences
   state the argument? Any that merely announce, rewrite.
4. Any number without a source in the results log or conversation → `[VERIFY: ...]`.
5. Any empirical claim without a citation the user actually holds → `[CITE: ...]`.
6. Sentence lengths: any 3+ consecutive sentences within ±4 words of each other, vary.
6b. Long-sentence share: `python "<plugin>/scripts/sentence_metrics.py"` with the budget
   file, against venue profile §Venue-tunable parameters, meeting every ceiling it reports
   breached; with no venue profile (no venue named, or an uncalibrated one), or a "not
   comparable" report, the shares are reported on their own and no ceiling applies.

   Where a ceiling is exceeded, split sentences until it is met, starting with any over 60
   words. Each split puts the claim and its number first, and the qualifier goes where
   `<plugin>/rules/writing.md` §2 places it. A split that adds words is paid for in the same paragraph
   (`<plugin>/rules/writing.md` §2, "Hedges are net-zero"). Item 6 alone passes prose whose lengths vary
   but are all long.
7. Hedges: any double hedge, collapse; any observation hedged, unhedge; any inference
   asserted flat, hedge once.
8. "First/Second/Third": at most one enumerated passage per section.
9. Em-dashes ≤1 per paragraph; no bold mid-prose and no bullets in running text, except the
   displayed RQs, the findings unit and run-in labels (`section-introduction.md`, `section-discussion-conclusion.md`).
10. Last sentence of each section: a finding, an implication or a specific stake; never a
    grandiose widening or a caveat.
11. Tense check: past for what was done and found; present for what the paper argues,
    what exhibits show, and standing claims in the literature.
12. Enthusiasm check: "striking", "remarkable", "surprising", "headline" appear only if the
    finding has passed the SOP artifact gauntlet, as its gauntlet record shows; without a
    record, the neutral verb, and in the author's own text a before/after pair (D-WORDING).
13. Signal families (`prose-bans.md` §4): -ing tails, copula avoidance, fake ranges, synonym cycling — zero.
14. Claim-inflation wordlist (`prose-bans.md` §5, which says what a hit becomes in a
    draft and in a polish).
15. Prior work characterized precisely, never as a straw man; every characterization above
    citation level rests on a PDF actually read (else `[UNREAD]` in Draft, rewritten in Final).
16. Mode check: Final mode → zero bracketed tags of any kind; Draft mode → only the four
    sanctioned flags, none carrying an invented value.
17. Lifelessness check after stripping tells: sentence lengths vary, at least one concrete
    trade-off or limitation is stated plainly, no paragraph is all hedges.
18. Topic-sentence read: the first sentences of the section, read alone, state the argument
    in order with no gap and no repeat; any paragraph that restates its predecessor merges.
18b. Sentence links (abstract, Introduction, Results openers, Discussion, Conclusion): each
    adjacent pair has a nameable relation (cause, contrast, example, consequence,
    elaboration). The connective, if any, names the true one. Each pronoun's referent is
    the nearest candidate. A pair with no nameable relation is reordered or linked by the
    repeated key word.
19. Repetition: no finding, motivation, or limitation appears twice in the same role; the
    claim placement map (or, for an excerpt, the surrounding section) is the reference.
19b. Argument closure (full drafts): every chain link is present in the abstract, intro or
    discussion, and none is delivered as a pointer to another section.
20. Deletion test on every paragraph: it re-motivates, re-summarizes, or re-hedges only →
    delete.
