# Meta-review, decision and the author triage hand-off

Job: What the AC writes after all reviews return (decision on the venue's model, agreement, disagreement, required changes, bar table, verified claims) and the pre-filled triage table.

## 1. Meta-review and decision

The AC reads all reviews, then writes:

1. **Decision** on the venue's scale, with the paragraph of rationale a real meta-review
   gives. The AC decides; it does not average scores. **Decide on the model the venue
   runs**: at a conference, name the one highlight the paper would be accepted for and the
   worst nameable design flaw, which set the decision on the conference model
   (`<plugin>/shared/venue-type.md`); at a journal, judge whether every step is argued and say which
   unargued steps would become the revise-and-resubmit list
   (`<plugin>/shared/venue-type.md` §2). A
   conference
   meta-review that lists six moderate concerns and no highlight has not made a decision.
2. **Agreement**: what two or more reviewers independently raised. This is the paper's
   real exposure and the top of the fix list. After an in-session run (reviewers that inherited the project's memory, `<plugin>/rules/workers.md` rule 4), agreement that
   mirrors the project's own audit, gate or earlier-panel records is discounted: reviewers
   who inherited those records may be repeating them, not converging on them. Name the
   agreement points that survive the discount, and any reviewer that opened with the
   disclosure line.
3. **Disagreement**: where they conflict, and the AC's own read of who is right and why.
   Never smoothed away; a panel that agrees on everything was badly designed.
4. **Required changes**, ranked, each traceable to a reviewer point.
5. **What would change the decision**: the two or three fixes that move it up a level.
6. **Venue-fit note** against the fetched scope. At a review pool whose reviews are
   committed to a venue that decides acceptance (the venue profile's Fetched facts say so),
   the decision is a meta-review score on the form's scale: name the outcome it points to
   (for instance the main conference, Findings, or a resubmission cycle) and say that
   acceptance rests with the committing venue.
7. **Venue bar table** (`<plugin>/shared/calibration-set.md` §4), consolidated from the reviewers' bar
   lines and the AC's own reading.
8. **Verify every single-sided reviewer claim before passing it to the author.** A reviewer
   asserting that the manuscript omits something, contradicts itself, or misstates a number
   is making a checkable claim, and reviewers misread.
   The AC opens the manuscript at the cited location and
   marks each such claim **confirmed**, **misreading**, or **partly** (the observation is
   right, the inference is not), with the quoted text. The AC owns the Triage column of the
   hand-off table; an unverified reviewer claim handed to the author costs a revision round
   spent fixing something that was never wrong. Claims about what an artifact *contains* are
   settled as `<plugin>/rules/sop/cross-cutting.md` group 4, item (5), says.

## 2. Author triage hand-off

Clearly marked as the author's to decide (`<plugin>/rules/decision-rights.md` H3,
D-EDITPLAN), pre-fill one row per distinct point:

```
| ID | Reviewer | Point (verbatim) | W / Q | Type | Triage: real / design-answers / misreading | Kind: fact / contradiction / strengthen / defensive | Proposed action | Effort | Word cost |
```

The Kind column is read before a deadline, when revision closure decides which edits a late round admits.

Types, W versus Q, and the triage vocabulary come from
`<plugin>/shared/response-letter.md` §1. Design-answers
rows carry the
pointer to the section that already answers it; misreading rows carry the disambiguating
sentence to add. A timing complaint ("post hoc", "exploratory") is triaged on whether the
design supports the finding, and its Proposed action is never a timing label or a "fixed in
advance" clause (`response-letter.md` §1, type "timing"). New analyses pass the SOP expansion gates before they enter the plan.
This table feeds the response letter and the next audit.
