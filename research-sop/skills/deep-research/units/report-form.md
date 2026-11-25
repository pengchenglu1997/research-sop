# The survey report

Job: give the survey a fixed form and wording that matches its evidence.

## Order of parts

1. Abstract.
2. Introduction, with the questions.
3. How the search was done.
4. The map of the field.
5. One section per group.
6. Discussion across groups.
7. Open questions.
8. Conclusion, answering each question.
9. References.

Within each part, let evidence come before the verdict. Set no length limit, but make each paragraph serve a question. Cut any paragraph that serves none.

## Titles

Make titles state an angle. "Content moderation research" names a topic. "Moderation studies measure removal, rarely what users do next" states an angle, provided that the corpus supports it.

## Search account

State the search tools, the terms, the dates, the inclusion rules and the corpus size. Give enough detail for another researcher to repeat the search. List the assumptions made about scope.

## Evidence

Where experiments, observational studies, qualitative work and simulations are mixed, add a small table. Give each kind a row. Say how far it is trusted, for which claims, and why.

Strong evidence differs by field:

- Computer science: comparison with fair baselines on shared data, ablations, released code, tests on unseen data.
- Health: preregistered randomised trials and systematic reviews; well-controlled cohorts where trials are not possible.
- Social science: validated measures, defensible samples, replication; for qualitative work, depth and a clear path from material to claim.
- Economics: a credible source of identifying variation, stated assumptions, robustness checks.
- Mixed topics: judge each work by its own field, then ask whether independent methods agree.

## What an unopened work may say

A work graded PAYWALL contributes its existence, topic and method family. Its numbers, findings and
assumptions stay out of every part of the report, tables and abstract included. A general warning that
figures are unchecked does not license printing them.

## Claim wording

Follow `<plugin>/shared/hedge-ladder.md`. Write no stronger than the evidence, and no weaker.

Too strong: a one-wave survey links feed use to loneliness, and the report says that feeds make users lonely. Write that the two are associated in that sample.

Too weak: several preregistered field experiments agree that a prompt reduces sharing of false posts, and the report says that prompts might perhaps play a role. State that the prompt reduced sharing in those settings.

Use plain language. Prefer a common word to a technical one. Define each technical term once and keep it. Do not use praise such as "seminal" in place of a reason.

## Open questions

For each open question, name what is missing and why it matters. "More work is needed" is not an open question. "No included study compares annotator agreement across dialects, so error rates for dialect speakers are unknown" is one. Any claim of absence needs `<plugin>/rules/literature-protocol.md` §5.

## Conclusion

Answer each question in turn, with the confidence its evidence allows. Say where an answer is partial. Add no new evidence.

## References

Number references in order of first use. End each with its DOI; if it has none, use the arXiv id or the URL. The library is keyed by DOI (`<plugin>/rules/reference-library.md`). Include no unverified reference. Every entry must be used in the text, and every number in the text must have an entry.
