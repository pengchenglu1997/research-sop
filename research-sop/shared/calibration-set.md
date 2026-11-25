# Calibration set: the venue's own recent bar

Job: The 3-6 recent venue papers a panel's quality judgments cite: source order, choosing the papers, the six axes, the venue bar table and the failure modes.

Reviewers at a real venue judge a submission against what that venue accepted recently,
not against an ideal. So does every simulated review and audit. The calibration set is 3 to 6 papers the venue
published in the last 24 months that resemble the manuscript, and the venue bar table
derived from them is what every quality judgment cites.

What "uncalibrated" means, whose figures count and when the study runs are one rule,
`<plugin>/rules/venue-calibration.md`. The study it requires is `venue-review` calibrate mode; its set is §2. An uncalibrated venue takes D-UNCALIBRATED (`<plugin>/rules/decision-rights.md`): the pass is run, not asked about.

## 1. Source order (full text beats abstracts)

1. **The project's own `Reference/` folder, first.** A paper already downloaded for the
   literature review is full text, which is L1 evidence: the reviewer can see how the
   venue's accepted papers actually report robustness, how long their methods sections
   run, how deep their interpretive layer goes. Most projects already hold several papers
   from their target venue, because that is where the related work came from. Find them
   with:

   ```
   python <plugin>/scripts/find_calibration.py --venue "<venue>" \
       --since 2024 --query "<manuscript title and 5-8 keywords>" [--ref-dir Reference]
   ```

   It applies the filename convention of `<plugin>/rules/reference-library.md`
   (`<FirstAuthor><Year>_<slug>_<venue>.pdf`) itself, and reads any `.md` log in the folder
   (`Reference/README.md`, or a manifest under another name) for DOI and read status. It
   filters by venue tag and year, ranks by keyword overlap between the query and each
   file's slug, log line and the first 2,000 characters of `Reference/.text/<stem>.txt`,
   reports for each candidate whether that extracted text exists, and ends with the count
   of qualifying papers.

2. **Retrieval, to fill the gaps.** When fewer than three local papers qualify, fetch from
   the venue's site or Crossref and OpenAlex restricted to the venue (query templates in
   `<plugin>/shared/retrieval-tools.md` §1). These arrive as
   metadata plus abstract, which is L2 or L3: usable for topic and contribution type, not
   for judging depth of validation or interpretation.

3. **Add what you fetched back into the library.** Anything downloaded goes into
   `Reference/` the same session through the intake procedure
   (`<plugin>/rules/reference-library.md` §2), tagged
   `calibration:<venue>` in the README, so the next run starts with full text. The set
   compounds: a project that has run two panels at a venue has a permanent bar for it.

Record per paper which level it is. A bar axis supported only by abstracts is marked
"from abstracts; confirm", and findings that rest on it drop one level of confidence.

## 2. Choosing the papers

Similarity, not fame. Pick what a handling editor would think of when assigning reviewers
to this submission: same paper type (empirical, method, dataset, theory), same method
family, same kind of material. The venue's most-cited theory piece is the wrong yardstick
for a matched event study, and calibrating against it manufactures a gap that no real
reviewer would raise.

Prefer a spread: two papers close to the manuscript in topic, two close in method, one
that is the venue's typical article of that type regardless of topic. Papers by the
manuscript's own authors or their group are never candidates
(`<plugin>/rules/reference-library.md` §6d); note them separately if they exist, because they
bear on the novelty split rather than on the bar.

Twenty-four months is the default window. Widen it only when the venue publishes few
papers of this type, and say so; narrow it after a change of editorship or a scope
revision, because the bar moved.

## 3. The six axes

For each calibration paper, one line per axis. These are what reviewers cite.

| Axis | What to record |
|---|---|
| Identification and design rigor | the design, the counterfactual, what the paper does about the obvious confound |
| Robustness and validation | which checks are reported, where they live, whether nulls and failures are shown |
| Data and code transparency | what is released, under what license, whether a DOI is given |
| Theoretical or interpretive depth | how much of the paper argues rather than measures; which literature it converses with |
| Originality and significance | what the paper claims is new against its closest work, and how it argues that the finding reaches beyond its setting |
| Framing for the venue's reader | how much domain knowledge is assumed; whether the opening is a phenomenon, a theory, or a dataset |
| Length, structure, exhibits | section word shares, number of figures and tables, appendix use |

For a qualitative or design paper, read the first two axes in its own terms: identification
and design rigor as the named approach's quality practices (sample adequacy, the
reflexive account or agreement procedure, an audit trail) or the design rationale;
robustness and validation as negative cases and credibility checks, or the artifact's
evaluation against the claim it makes.

Measure the length axis rather than eyeballing it: run
`python <plugin>/scripts/section_lengths.py` on each paper's
text, take median shares per section, and write `outputs/section_budget_<venue>.json` per
`<plugin>/shared/budget-file.md`. **Check the script's
coverage line before using its numbers**: it warns when less than 85% of the document fell
under a recognised heading, which is the usual outcome on a PDF text layer, and in that
state the per-section figures are wrong rather than approximate. The fallback is to measure
against the fetched kit's limit and what it counts (venue profile §param
page_limit_basis): page positions for a page limit, counting the references only if the
kit counts them (the profile's value says), and words for a word limit. A length axis that cannot be
measured is dropped from the bar table and said to be dropped, never reported at a number
nobody checked. Reviewers receive the manuscript's
section, budget, actual, ratio table so "too long" and "too thin" rest on the venue's own
numbers.

Note the spread per axis. An axis where the calibration papers vary widely is a free
variable at this venue, and an axis where they agree closely is a norm; what each can
ground is `<plugin>/rules/sop/cross-cutting.md`, "Calibration sets a floor, not a
target".

## 4. The venue bar table

Built by the AC, carried in the record, and the most reusable output of a panel:

```
| Axis | What the calibration papers do | This manuscript | Gap | Norm or free variable |
```

It separates two things the author otherwise cannot tell apart: gaps that are conventions
of the venue, which must be fixed, and gaps that are one reviewer's taste, which can be
argued or ignored.

## 5. Failure modes

- **Idealizing.** Requiring what no calibration paper does. Caught by naming, for
  every "below the bar", the paper that sets it.
- **Anchoring on one paper.** A single exemplar becomes the standard; use at least three.
- **Stale set.** A CFP or editorship change moved the bar; re-derive rather than reusing
  the last run's file, and date every set.
- **Fame bias.** See §2.
- **Counting the set as a literature review.** These papers calibrate the bar; they do not
  replace the related-work matrix, and they are not automatically citations.
