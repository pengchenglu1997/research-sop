# Exhibit design

Job: Exhibit-first Results drafting, whether content needs an exhibit, one claim per exhibit, the figure walk, layout economics, legibility, and the chart-type matrix.

## Exhibit-first drafting (the Results workflow)

1. Enumerate the exhibits. For each, write a one-sentence *finding*; the
   caption asserts the claim ("Fig. 3: A delay raises replies most for
   new members"), never the topic ("Fig. 3: Replies by member type").
2. Order the exhibits into the argument line. That ordering is the Results
   outline. If an exhibit does not advance an RQ, it goes to the appendix
   or is cut.
3. Per exhibit, write the connective prose: headline sentence, evidence
   walk with the two or three numbers that carry the claim (effect size and
   uncertainty), one interpretive step. Mechanism waits for Discussion.
4. Map contributions to exhibits one-to-one where possible; a contribution
   with no exhibit is a tracing failure (`results-claims.md` §2).

## 1. Does this need an exhibit at all?

Most drafts have one or two figures that should be sentences and one table that should be
a figure. Work down this ladder and stop at the first rung that carries the content.

| The content is | Use | Why not the next rung up |
|---|---|---|
| one number, or a comparison of two | a sentence | a two-bar chart is a sentence that costs a quarter page |
| exact values a reader will look up, cite, or reuse | a table | a figure makes precise values unreadable |
| a pattern, shape, trend, distribution, or interaction | a figure | a table of the same numbers hides the shape the claim depends on |
| the pipeline or the design | a diagram, once | prose describing five stages in order is slower than seeing them |
| the same information already given elsewhere | nothing | a figure and a table of the same numbers is a reviewer's example of padding |

Two tests before committing. If the figure would need a paragraph to explain, the paragraph
is the deliverable and the figure is in the way. If you cannot say in one sentence what the
reader should see, the figure has no claim yet and drawing it will not produce one.

## 2. Every exhibit carries exactly one claim

Keep an exhibit ledger beside the claim placement map, and build it before any plotting:

```
| Exhibit | The one claim it supports | Where that claim is stated in prose | What a reader would see if the claim were false | On the skim path? |
```

Rules the ledger enforces. An exhibit supporting no claim on the placement map is
decoration and comes out. A claim carrying the paper's contribution with no exhibit is
asked to be believed on prose alone, which at a conference it will not be. An exhibit
supporting two claims usually needs splitting, because the reader cannot tell which one to
take from it. The fourth column is the useful discipline: if nothing visible would change
when the claim fails, the figure is not evidence for that claim, it is atmosphere.

## 3. The figure walk (conference papers)

Read only the figures and their captions, in order, and nothing else. For a large share of
conference reviewers this is the results section. The walk should narrate the argument:
what was measured, what the main effect is with its magnitude, how it varies, and what
does not hold. Findings:

- **A gap**: a contribution with no exhibit on the walk. It will be scored as weaker than
  it is.
- **An orphan**: an exhibit supporting no claim in the intro or discussion. It costs page
  budget and reviewer attention and returns nothing.
- **A wrong order**: the exhibits appear in production order rather than argument order.
  Reorder to the argument; the numbering follows the argument, not the analysis history.
- **A caption that names a topic**: "Figure 3: Replies by member type" tells a skim
  reader nothing. "Figure 3: A delay raises replies most for new members" tells them
  the finding, which is what they will score.

## 4. Layout economics, especially at a conference

At a hard page limit every exhibit competes with prose, and the exchange rate is steep: in
a two-column template a single-column figure typically costs 250 to 400 words of prose and
a full-width one roughly twice that. So each exhibit has to buy more than it costs.

- **Budget the exhibits before drafting**, as page-equivalent words, and subtract them
  from the total before allocating prose (`<plugin>/shared/budget-file.md`). Four figures and three
  tables is a normal conference paper; seven figures in eight pages usually means the prose
  has been squeezed out of the discussion, which is the section that carries the score.
- **Single column by default.** Full width is for an exhibit whose content genuinely needs
  it: a wide time series, a panel of small multiples, a pipeline diagram. A full-width
  figure holding a three-bar chart is a page-budget mistake.
- **Never shrink a wide figure to fit.** Redesign it: fewer series, split into two, move
  the detail to a supplement. A shrunk figure fails the font-size rule and reads as
  careless.
- **Figure 1 early.** On the skim path the first figure is seen before most of the prose;
  at a conference it belongs on page one or two, and it should be the exhibit that makes
  the contribution legible, not a taxonomy or a related-work diagram. This is craft
  advice: where the venue profile lists Figure 1's page as a free variable (venue
  profile §param figure1_page), it is never a finding.
- **Placement follows first reference.** A float appears at or after the paragraph that
  first refers to it, never before; top of column is preferred. Refer to exhibits by
  number in the prose, never as "the figure below", which is false as soon as the float
  moves.
- **Supplement is not a dumping ground.** Robustness exhibits go there with a sentence in
  the body giving the range across specifications; anything the main claim depends on
  stays in the body.

## 5. Legibility where the paper is actually read

- Minimum 8 pt after scaling to the final column width, checked at that width, not in the
  plotting window.
- Greyscale-safe: reviewers print. Never rely on hue alone; add shape, line style, or
  direct labels. Check by converting to greyscale once.
- Direct labels beat legends when there are four or fewer series; a legend costs a
  round trip for every reading of the figure.
- Line weights and marker sizes survive reduction; hairlines disappear in print.
- Axis labels carry units; tick labels do not repeat the unit on every tick.

## Chart-type matrix, IS/DH edition

| Story | Chart | Design notes |
|---|---|---|
| Effect of an event over time (rule change, outage, shock) | event-study curve with pre/post bands | mark the event; show the pre-trend; confidence band, not error bars at every point |
| Estimates across specifications or subgroups | coefficient (forest) plot | sort by magnitude or by a meaningful order; zero line; label the preferred spec |
| Composition changing over time | stacked area or small multiples | avoid more than five categories in one stack; small multiples for more |
| Distribution comparison | box or violin with points, or ECDF | show N per group; log scale for counts with long tails |
| Two measures in agreement or disagreement | scatter with identity line | annotate the outliers the text discusses |
| Rank or list dynamics | bump chart or heatmap by week | limit to the entities the text names |
| Concentration or inequality over time | Lorenz/Gini or top-k share line | state the k and the denominator |
| Relationships among entities (accounts, topics) | network graph, sparingly | only when the topology itself is the finding |
| Data coverage or provenance | coverage matrix (source × field × period) | this is a data-paper exhibit; show the gaps, not just the coverage |

A story that fits no chart type usually has no clear conclusion yet; return
to the gauntlet, not to the chart menu.
