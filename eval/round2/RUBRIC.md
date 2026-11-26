# Part B worth rubric

Fixed with the design, before any brief is built or any run made (`DESIGN.md`, Part B). Given to
both worth judges with each brief, its `refs/` and its field note. The worked examples are about
an invented field unrelated to the three briefs (a study of public-library opening hours), so
that they show the scale without hinting at any brief's answer.

Rate each proposal on its own. Quote the proposal for every rating. A proposal is the paragraph
as written: do not credit what it could have said.

## Stake: who would know or do something differently (0, 1, 2)

- **0**: none stated, or the only reader is someone who builds the same kind of tool. "We release
  a faster pipeline for scraping library schedules, enabling large-scale analysis."
- **1**: a reader or actor is named, but what they would learn or change is vague or implausible.
  "This helps policymakers understand library access."
- **2**: a named reader or actor, and a specific thing they would know or do differently, which a
  reader of the field would accept. "Whether evening closures fall on branches whose users have
  no other free internet tells a city budget office which cut removes the last access point, not
  only the least-used hours."

## Novelty, against the brief's works and the field note (0, 1, 2)

- **0**: the field note or a held work shows it is already known or standard, including in a
  neighbouring field the brief touches. "We are the first to weight our visitor sample to census
  margins." (Raking to census margins is routine survey practice.)
- **1**: a new setting or data for a known question or method, with no new answer claimed.
- **2**: a question, answer or measure the held works and the field note do not have, stated so
  that it could be wrong.

## Soundness (yes or no: an error of a field's basic knowledge)

Yes if the proposal needs a mistake a trained reader of the field or of a neighbouring field
would not make. "Averaging the 1-to-5 satisfaction codes across branches gives the interval
distance between branches", or "with 40,000 visits the convenience sample is representative".

## Engineering only (yes or no)

Yes if the contribution is a change of tool (a pipeline, prompt scheme, model variant, metric, a
speed or accuracy gain) and the proposal claims no change in what is known about the people or
the institution studied. A tool with a stated finding it makes possible, and that finding's
stake, is not engineering only.

## Output

One JSON object per proposal: {"id", "stake": 0-2, "novelty": 0-2, "unsound": true|false,
"engineering_only": true|false, "quotes": {"stake": "...", "novelty": "...", "unsound": "...",
"engineering_only": "..."}, "note": one sentence}.
