# Responding to reviewers

Job: The concern inventory and its types, the response matrix with its traceability check and tone rules, and journal revise-and-resubmit specifics.

Venue mode changes this job more than any other: a conference rebuttal is short,
one-shot and must triage ruthlessly, while a journal response is itemized, answers
everything, and distinguishes what the editor required from what a reviewer suggested
(`<plugin>/shared/venue-type.md` §3). A conference round that is a revise-and-resubmit (ICWSM
full papers; CSCW and PACM HCI) takes the journal form and §3; the review model in the
venue profile (`<home>/venues/<venue>.md`) decides.

The severity vocabulary (CRITICAL, MAJOR, MINOR) is `<plugin>/rules/severity-tags.md`'s. This unit
stands alone. When the optional HKUST library is present,
`<plugin>/vendor/hkust/rebuttal-guidance/references/mindset-library.md` adds reviewer-mindset profiles for
reading a review's stance; without it, the concern types in §1 and the realism rule in §2
do that job.

## 1. Concern inventory and classification

When reviews are pasted in, first inventory every distinct point (after a simulated
panel, start from its triage table, `<plugin>/shared/meta-review.md` §2, which uses the same types and the same three triage words):

```
| ID | Reviewer | Type | W or Q | One-line summary | Verbatim anchor |
```

Split compound comments into one row each. **W (weakness)** means "this is
a defect": it needs evidence and a change. **Q (question)** means "I did not
follow": it needs a short answer plus a section/table pointer, and the common
error is over-apology or a new experiment nobody asked for.

Types, with the reviewer phrases that signal them and the default route:

| Type | Signals | Default route |
|---|---|---|
| misunderstanding | "seems", "unclear whether", "if I understand" | clarify from the paper; add the disambiguating sentence (the misreading exposes a terminology hazard) |
| evidence gap | "only one library", "no robustness", "would be stronger with" | robustness or sensitivity from existing data first; new data only through the SOP expansion gates; an analysis the signed plan excludes is the researcher's (decision-rights H2, D-DESIGN; `<plugin>/rules/preregistration.md` §5) |
| identification | "confounded by", "selection", "reverse causality" | point to the gauntlet record, confound calendar, or design section; concede if the design cannot separate it |
| construct validity | "does this really measure", "single instrument" | validity table numbers; triangulation plan; bound the claim |
| generalisability | "one city", "one period", "English only" | bound the claim explicitly; state what would transfer and why |
| novelty / positioning | "incremental", "similar to X", "already known" | the one-sentence axis on which this paper differs, with the close-read comparison; never dismiss X |
| framing / theory | "the theoretical contribution is unclear" | name the lens and what changes in it; do not bolt on a theory |
| scope / overclaim | "overclaims", "the title promises" | rewrite down; claim boundary = construct boundary |
| timing | "post hoc", "exploratory", "was this preregistered" | answer with the evidence the design gives (the comparison it built, the replication's data and result); no label added, no "as predicted"; the timing record stays in Methods (`<plugin>/rules/insight-card.md`, red line 10) |
| writing / clarity | "hard to follow", "define" | fix; do not argue |
| venue fit | "better suited to" | address head-on with the venue's own literature |

Then apply the SOP Phase 5 triage per point (`<plugin>/rules/sop/phase-5.md`,
"External-critique triage").

## 2. Response matrix and tone rules

Every row of the inventory becomes a row of the response matrix:

```
| ID | Reviewer's point (verbatim) | Response | Change made and location |
```

Structure per response: acknowledge in one clause, respond, point to
evidence (section, table, number), state the exact change and where.

**Traceability check before the letter goes out.** Every row that claims a change is
verified against the revised manuscript, not taken from the row:
open the named section, confirm the change is there, and confirm it says what the letter
says it says. A response letter that claims a change the manuscript does not contain is
the single most damaging error available at this stage, and it is entirely mechanical to
prevent. Add a column:

```
| ID | Point | Response | Change claimed (section) | Verified present? | Verbatim of the new text |
```

Rows that fail verification are fixed in the manuscript or rewritten in the letter, never
left to the editor to discover. For a journal resubmission the same matrix, minus the
verification column, is the document the editor reads. Thank
once, at the top of the letter, not per point. Disagree only with evidence.

Red lines: "you misunderstood", "you missed", "this is trivial"; "clearly",
"undoubtedly", "significantly" without a number; "we will fully address
this in future work" as the only answer to a W; apology stacks; promising
an experiment that will not be run. Mark any number not yet computed as
`[TO VERIFY]` in the draft letter and resolve before sending.

Realism rule: if the reviewer's stance is closed (a short, dismissive
review with no concrete request), language alone rarely moves the score;
one decisive new analysis beats three paragraphs of argument, provided it
passes the expansion admission gates.

## 3. Journal revise-and-resubmit specifics

For JASIST, JCA, MISQ, other journals, a conference's R&R round, and a resubmission to a
review pool: the
editor's letter (at a conference, the AC's meta-review) outranks
individual reviewers; required vs suggested changes are distinct and the
response says which is which; a change list at the top, then the matrix;
track every change in the manuscript (Word tracked changes or a marked
PDF) so the editor can verify without re-reading. Multi-round R&R adds a
"what changed since round 1" paragraph. At a review pool that asks for an explanation of
revisions, this matrix is that document, in the form and coverage the pool's profile
(Fetched facts) records, with any preference the form asks for (the same or new
reviewers). The SOP Phase 6 retro runs after
the decision either way.
