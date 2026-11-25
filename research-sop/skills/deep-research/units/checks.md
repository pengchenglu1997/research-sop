# Checks before delivery

Job: review the survey internally before delivery; the reader does not see this review.

Run every check before the report is called done. A survey whose checks were not run is a draft and is named so.

## Answer (CRITICAL)

Failure: the survey lists works and takes no position, or repeats an existing survey.

- Can the main assertion be put in one sentence that someone could dispute?
- Does each question in the brief receive an answer?
- What does this survey say that existing surveys do not?

Redo: recheck the angle recorded under `research-brief.md`, then regroup with `synthesis.md`.

## Sources (CRITICAL)

Failure: important work is missing, or a source is not verified.

- Which works do the included studies cite often that the survey lacks?
- Did every standpoint reach the text, and does each part of the brief have three works?
- Does every reference carry a grade that permits its use?
- Does any number, finding or assumption come from a work that was not opened? Delete it or open the work.

A finding attributed to a work rests on a verbatim sentence, with page or section, from its opened
text (`citation-protocol.md`, "Support"); one that rests on a title or abstract fails.

- Was `verify_quotes.py` run on every quote (`citation-protocol.md`, "Support"), and is each quote it could not cover
  marked "not script-checked" in the text? A check not run fails this section, and the survey is a draft.

Redo: run a focused search with `search.md`, check the results with `citation-protocol.md`, and update the affected sections. Do not restart the survey. Repeat until no check fails.

## Map (MAJOR)

Failure: groups overlap, leave works out, or merely follow the order of papers.

- Could two readers place the same work in different groups by the stated definitions?
- Which works sit in no group?
- Was search failure ruled out for each empty combination?

Redo: rebuild the groups with `synthesis.md`.

## Wording (MAJOR)

Failure: a claim is stronger or weaker than its evidence, or the language hides the point.

- Does a causal verb rest on a correlational design, such as a platform log without a comparison group?
- Is a well-supported result hedged until it says nothing?
- Does any sentence about absence lack its required search?

Redo: rewrite the passage by `report-form.md`. If the quoted sentence does not support the claim, return to `citation-protocol.md`.

## Comparison (MAJOR)

Failure: works are described in turn, or conflicts are left side by side.

- Could the paragraphs be shuffled without loss?
- Does every table column separate works?
- Is each conflict explained by setting, or is a deciding study named?

Redo: rewrite the section with `synthesis.md`.

## Against ourselves

Read the survey as its best-informed critic would. Ask:

- Would the questions be set differently now?
- Which assumption was never stated? For example, that one platform stands for all social media.
- Was opposing evidence sought, and is it shown?
- Whose discipline, region, method or criticism is absent?

Make corrections in the text, not in a separate apology. If the questions would now differ, say so in the discussion and leave the frozen brief as it is. A worry changes something only when you can point to evidence for it: a passage, a card, a missing work. Without such evidence it changes nothing. Do not invent faults. A check that finds nothing is a valid result.
