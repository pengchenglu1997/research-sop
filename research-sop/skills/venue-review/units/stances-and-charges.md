# Reviewer stances and charges

Job: The spread of reviewer stances with what moves each, and the charges the AC gives each reviewer.

## 1. Stances

Real panels are not uniformly anything. Assign a spread, weighted roughly as reviewer
pools actually behave: precise-constructive is the most common, then mild-skeptic, then
the harsher and the gentler extremes.

| Stance | Reads like | What moves them |
|---|---|---|
| Precise constructive | specific, itemized, wants the paper to succeed | a clear change list and evidence that the change was made |
| Mild skeptic | unconvinced by the identification or the measurement, asks for one more thing | a robustness result or a bounded claim, not an argument |
| Authoritative negativist | short, confident, cites their own frame of reference, doubts the contribution | conceding the frame and showing the paper still stands inside it |
| Harsh dismissive | brief, doubts novelty and fit, may not have read past the intro | rarely moved by text; a decisive new analysis, or the AC discounting them |
| Gentle constructive | positive, notes clarity and presentation issues | almost anything; their score is not the risk |

At least one skeptic on every slate. Never all harsh: a slate of three hostile reviewers
is not a simulation of anything and gives the author no signal about what is actually
wrong. Deeper signals and what each cluster responds to are in
`<plugin>/vendor/hkust/rebuttal-guidance/references/mindset-library.md` (optional library): read it when
designing the slate or when real reviews arrive; if it is not installed, the table above
is enough.

## 2. Charges

Each reviewer gets two or three things the AC wants tested hard, derived from the
manuscript's load-bearing claims, not from a template. A charge names a specific claim and
the doubt about it.

For example, charges for an event study of a forum rule change:

- "Test whether the cross-board spillover null is an equivalence result or a power failure."
- "Check whether the introduction promises a causal claim the design delivers."
- "Decide whether a reader of this journal learns something about public discussion, or only about a
  forum's logs."
- "The paper positions against a study built on licensed retail data. Decide whether its
  own design reaches the estimand it claims, or whether the claim should be lowered."

Include that last charge, adapted, on any paper whose anchor literature had richer data
access than the authors. It is the question a methods reviewer asks first, and a paper that
has not answered it in the text is answering it in the rebuttal instead.

Include, adapted, on any paper that scores pretrained models: "Does each score name its
full setting; is 'the model does not know X' a floor at a named sensitivity; do model gaps
exceed both the clustered CI and the configuration spread; was the judge audited in the
model that estimates the effect?"

Include, adapted, on every slate, for the domain reviewer or the home reader: "Decide
whether a reader outside this setting learns something about <the phenomenon or social
process>, and what it changes in the theory that explains it, or only about <this system,
platform or dataset>; name what would carry the finding to a setting the paper did not
study."

Include, adapted, on every slate, for the domain reviewer: "Name the established result
a reader from the nearest adjacent field would file this finding under. Search that field
yourself; do not take the paper's related work as the map. Given that result, would you
have predicted this paper's headline? If so, score novelty on what the paper shows that the
result does not." The test is the idea audit's predictability test
(`<plugin>/rules/idea-audit.md` F1), asked of the finished paper.
A headless reviewer has no tools (`reviewer-run-modes.md`), so before the panel
the AC runs that search as the novelty audit's panel mode, steps 1 to 3
(`<plugin>/rules/novelty-audit.md`: the claim inventory, the blind filing,
the closest-results table). It names the adjacent field from the paper's finding, not from
its related work, and never from the author's library (`<plugin>/rules/reference-library.md` §6d). It opens
the established result's own text and pastes into the domain reviewer's charge the result
sentence, its source and page. The charge then reads "Here is the established result a
reader from <field> would file this under: <sentence> (<source>, p. <n>). Given it, would
you have predicted this paper's headline? You may name a closer one from what you know;
mark it 'from memory'." A result named from memory is reported and not counted toward the
novelty score, as in the audit. In-session reviewers search themselves.

Include, adapted, for the measurement reviewer, when a construct carries the name of a
platform or community the data do not come from: "Does the paper validate the data
against that source, or name the construct after the data's source?"

**Charges from real decisions.** When the author holds real reviews of earlier work (this
paper at another venue, or a sibling paper with the same design) or a desk-reject letter,
turn each concern those readers raised into a charge, and when the real slate had a
disciplinary stance the simulated one lacks, add a reviewer with that stance. The AC
paraphrases: a charge names the concern and the claim it touches, never the venue, a
quotation from the review, or anything that tells the reviewer the work was reviewed
before (SKILL.md hard rule 1). A desk reject's stated reason (scope, policy) becomes the charge
of the reviewer nearest the editor's seat. Real readers' concerns recur at the next venue;
a generic slate tests the paper the AC imagines.

Charges are the AC's judgment and stay internal to the AC's notes; the reviewer receives
theirs, not the others'.
