# Kill tests

Job: The five kill tests run in order of cost: cheapest falsification, refuting observation, scoop and overlap, a provisional fatal-flaw screen, and the null plan.

Run them in order of cost.

1. **The cheapest falsification.** Choose the one count, lookup or pilot, taking two days
   at most, whose result would end the candidate. Examples: the coverage count, the size
   of the comparison arm, a ten-item pilot, or a lookup in the project's outputs or the
   researcher's own papers (`distill-seed-and-cuts.md` §1) showing that an existing paper already answers it. Run it
   first. An arm that was never sized, or a field with no data in the window, kills a
   candidate for a day's cost instead of a month's.
2. **The refuting observation.** Write down what result would refute the headline. If the
   design cannot produce it, the verdict ceiling is "cannot distinguish", and the topic is
   reworded now. For a concentration or diversity headline, write the refuting observation
   for both directions and for neither; a design that measures only what a system shows
   keeps its verb at the exposure layer (`<plugin>/rules/identification-and-access.md` §4).
3. **Scoop and overlap.**
   - Search proceedings and preprints from the last twelve months, and the researcher's own
     papers: submitted, registered, or in preparation (researcher profile §Own papers and
     the project's `outputs/group_internal_map.md`; `distill-seed-and-cuts.md` §1).
   - For each own paper that is submitted or under review, read its abstract and its RQ or
     expectation lines, and its table titles, from the manuscript source, not the
     profile's one-line claim: an analysis the one-liner leaves out overlaps all the same.
   - If one of those papers overlaps, check the venue's concurrent-submission policy and
     write an overlap memo before anything is frozen. Some venues penalize violations by
     disqualifying all of an author's submissions.
   - With neither own-papers source and no list from the user, the own-paper half of this
     test is INCONCLUSIVE, and no candidate is frozen on it.
   - Without retrieval, this test is INCONCLUSIVE, and no candidate is frozen on it.
4. **A provisional fatal-flaw screen,** desk-only:
   - F2 from W4's grade (`worth-doing-filters.md`);
   - F6 from the refuting observation;
   - F8 from W5.

   The full F1–F10 audit is `flaw-audit.md`, on the chosen topic, against
   the one catalogue (`<plugin>/rules/idea-audit.md`).
5. **The null plan.** Decide now how a null will be read: a bound fixed in advance, or a
   descriptive null bounded by the design's comparator. A candidate whose null cannot be
   published and whose positive result is uncertain carries double risk; say so in the
   table.
