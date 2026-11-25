# Journal or conference: the fork in every task

Job: What differs between a conference and a journal, what each is deciding, how each task changes with the mode, publishing the same work in both, and an undecided target.

The same findings become two different papers depending on where they go. This is not a
formatting difference, and discovering it at submission time is expensive. Settle the venue
mode before scaffolding, alongside the paradigm, and re-check it whenever the target changes.

## 1. What actually differs

| | Conference (ICWSM, CHI, CSCW, FAccT, CHR, JCDL) | Journal (JASIST, JCA, Poetics, MISQ, JOHD) |
|---|---|---|
| Submission | hard deadline, one shot per cycle | rolling |
| Decision path | accept / reject, sometimes one rebuttal round | revise and resubmit, major or minor, often several rounds |
| Who decides | AC or PC chairs, working from reviewer scores | the handling editor; reviewers advise and can be overruled |
| Screening | PC chair desk screen, fast | editor screen, sometimes weeks |
| Length | hard limit; figures, tables and often references count | soft limit and norms; appendices and supplements are freer |
| Related work | compact, positions against the immediate neighbours | fuller; a literature the paper joins, not a list it clears |
| Theory | usually implicit in the framing | often a named contribution in its own right |
| Method detail | enough to judge; the rest to supplement | enough to reproduce, in the body |
| Reviewer behaviour | fast read under load; the abstract and intro do most of the work | deep read; expects engagement with the literature they know |
| Novelty language | "new", "first", "we show" | "extends", "contributes to", "adjudicates between" |
| Response to reviewers | word-limited, one shot, triage hard | itemized, long-form, iterative across rounds |
| After acceptance | camera-ready is cosmetic | the accepted version comes after real revision |
| Timeline | predictable; notification arithmetic works | three to twelve months and not predictable |
| Artifacts | artifact track, supplementary upload | data availability statement, repository deposit with DOI |

Some conferences run a revise-and-resubmit round (ICWSM full papers; CSCW and PACM HCI).
For that round, use the journal column for the response and the closure. The review model
in the venue profile (`<home>/venues/<venue>.md`, Fetched facts) decides.

## 2. What each venue type is actually deciding

The two modes run different acceptance models, and the difference decides where the effort
before submission should go. Getting this wrong is expensive in both directions: polishing
prose for a conference whose reviewers are about to find a design flaw, or shipping a
journal paper that has one bright finding and three unargued steps.

**A conference asks two questions.** Is there one thing here worth the slot, and is there
anything that kills it? The score is set by the peak and capped by the worst identified
flaw; it is not an average. Two consequences follow.

- **One highlight, not three medium contributions.** The paper is remembered and scored on
  its best single thing. A second, weaker contribution does not add to the score; it
  dilutes the first, spends page budget, and offers another surface to attack. When a
  finding is not needed to support the highlight, it goes to the journal version, the next
  paper, or the supplement.
- **The floor matters more than the mean.** One fatal design flaw sinks a paper that is
  otherwise strong, because a reviewer who can name the flaw does not need to weigh
  anything else. Effort before a conference deadline therefore goes disproportionately into
  the design audit, not into prose polish: the artifact gauntlet, the identification and
  access check, and the boring explanation tested first
  (`<plugin>/rules/gauntlet-form.md`, `<plugin>/rules/identification-and-access.md`).

**The highlight test.** Can a reviewer restate the contribution in one sentence in the
meta-review, from the abstract alone, and would a colleague find that sentence worth
hearing? If the honest restatement is "this paper does several things", there is no
highlight yet, and the fix is scoping, not writing. A highlight is a specific finding that
is surprising or consequential, a capability or dataset that did not exist, or a
measurement that settles something contested. It is not "a comprehensive analysis of", not
"we apply X to Y", and not a list.

**The fatal-flaw classes** a conference reviewer looks for first, in this field: the
comparison selects on the outcome; there is no counterfactual, only a contrast; the claim
names a construct the measure does not capture; the central construct rests on a single
instrument; a null is presented as a refutation the design cannot produce; the effect is
what cohort, vintage or censoring mechanics would produce anyway. Each has a home in the
gauntlet and the identification checklist, and each is cheaper to find yourself than to
have found for you.

**A journal asks a different question.** Is every step argued? The reviewer reads the whole
paper, so the peak matters less and the chain matters more. A journal paper can carry three
medium contributions if each is fully argued, its alternatives worked through, and its
robustness reported in the body rather than gestured at. Gaps a conference reviewer would
never reach become the revise-and-resubmit list, which is why journal drafts pay for depth
where conference drafts pay for a clean design and one legible result.

**What this means for the same work at both.** The conference version is the highlight,
argued to the standard that survives a design audit. The journal version adds the steps
that were compressed: the fuller theoretical development, the alternatives, the robustness
in the body, and the findings that were cut for being off the highlight. That is also a
substantive extension in the sense §4 requires.

## 3. Task by task

**Scaffold.** A conference abstract opens on one plain background sentence and
the question, and reaches its first finding right after one or two sentences of data and
method, because a reviewer under load decides there. A venue profile's abstract norms override this default,
and at a venue without a profile it is a drafting default, never a grade. A journal abstract may
spend longer on the problem and the literature, because the reader is committed. The
contribution bullets are the same claims either way; their placement and the weight given
to theory differ, and the claim placement map records which mode it was built for.

**Outline and draft.** Conference: cut related work to the neighbours that
establish the gap, push method detail to a supplement, spend the words on results.
Journal: build the literature the paper joins, make the theoretical move explicit, keep
method in the body. Section budgets differ accordingly and come from the calibration set,
which must be drawn from the right kind of venue (`<plugin>/shared/calibration-set.md`).

**Venue check.** Format authority differs: a conference takes it from the
proceedings publisher's kit (AAAI, ACM, CEUR), a journal from the publisher's author
guidelines (Wiley, Elsevier, the journal's own platform). Page limits bind hard at
conferences and softly at journals; the anonymization regime and the supplementary policy
differ too.

**Review and response.** The panel slate differs: a conference gets
three reviewers and an AC; a journal gets two reviewers and an editor whose letter
outranks them. The response differs more: a conference rebuttal is short, one-shot, and
must triage ruthlessly, answering only what could change a score; a journal response, and
the response in a conference's R&R round (§1), is itemized, answers everything, and says
for each point whether the change was required by the editor or suggested by a reviewer.

**Closure.** At a conference, revision ends when the submission window closes, and
the closure record states the verdict it actually reached (`is-academic-writer`, Closure); a conference R&R round is
closed like a journal round. At a journal, each R&R round has its own closure, scoped by
the editor's letter; a change nobody asked for is a new risk, not diligence.

**Submission package.** Conference: template compliance, anonymization, artifact upload,
supplementary. Journal: cover letter, CRediT, declarations, data availability with a DOI,
suggested reviewers where the journal asks, and the response document if this is a
resubmission.

## 4. Publishing the same work in both

The common and legitimate path is a conference paper followed by an extended journal
version. It has rules, and getting them wrong is the kind of error that is discovered
publicly.

- **Check both venues' policies first, in writing.** Some journals welcome extended
  conference papers, some require a stated percentage of new material, some refuse
  entirely. Some conferences forbid concurrent submission of work under journal review.
  Fetch both policies and record them in the status file before deciding.
- **The extension must be substantive**: new data, new analyses, a new theoretical
  development, or a scope the conference version explicitly deferred. Reformatting and
  expanded prose are not an extension.
- **Cite the conference version** in the journal submission and say plainly what is new.
  Most journals want this in the cover letter and a footnote.
- **Never submit to both at once** unless both explicitly permit it.
- **Split, rather than extend, when the findings are separable.** Two papers with distinct
  claims beat one paper submitted twice. The SOP's expansion gates decide which findings
  carry a paper of their own.
- Record the decision, the policies consulted, and the split in the decision log; a
  co-author or an editor may ask two years later.

## 5. When the target is undecided

Draft to the more demanding structure and cut down, rather than the reverse: a journal
draft can be compressed into a conference paper, while a conference paper expanded into a
journal article usually shows the seams in its related work and method. Keep the
contribution bullets venue-neutral until the decision is made, and do not build the intro's
framing until it is, because that framing is the part that does not port.
