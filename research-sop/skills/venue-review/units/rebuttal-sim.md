# Rebuttal simulation

Job: Each original reviewer judges the response addressed to them under a stated concession threshold, and how to read the result.

Run after a response letter is drafted and its traceability check is complete
(`<plugin>/shared/response-letter.md` §2: every claimed
change verified present, with its verbatim). A simulated reviewer who catches an overstated
change has found what that check finds for free; one who misses it certifies a letter the
editor will catch. For each original reviewer, a separate context in
the panel's run mode (`reviewer-run-modes.md`; fresh only when headless) receives: their own review verbatim,
the part of the response addressed to them, and the revised or added sections it cites.
Nothing else, and not the other reviewers' responses.

The prompt asks one question: does this resolve your concern? Each returns, per point,
resolved / partly resolved / not resolved, the sentence in the response that decides it,
and whether their score moves.

**Concession threshold.** A simulated reviewer that concedes to a confident paragraph is
worse than useless, because it tells the author their letter works when it does not. State
the threshold in the prompt: a concern is resolved only by a change in the manuscript, a
number, or a pointer to text that already answered it and was missed. Argument alone, a
promise of future work, a reframing of the concern, or an appeal to scope moves nothing.
The reviewer is told to expect the author to be persuasive and to hold anyway, and to
record which of the three admissible grounds produced any concession it does make. The AC then restates the decision.

Reading the result: a point unresolved across two rounds needs a change to the paper, not
better wording in the letter. A point resolved only by a promise of future work is not
resolved. A score that moves for the gentle reviewer and not the skeptic tells you the
letter is persuading the wrong person.
