# Revision closure: when to stop revising

Job: Whether revision can stop: four verdicts, hold codes, what is not a blocker, the passes run before stopping, and what follows a round.

This skill can now generate an audit, a simulated panel, a sentence-level sweep and a
rebuttal simulation. Each one finds something. Without a stopping rule that is a machine
for producing infinite rounds, and the manuscript never reaches a defensible stop. Closure
is that rule: a read-only assessment that asks whether any **material root cause** justifies
reopening revision, and returns one of four verdicts.

Two things it is not. It is not a quality judgment: a closed manuscript is not a good one,
it is one whose remaining problems are not fixable by more revision. Nor does **closure say
the paper is ready to submit**: the argument may be settled with
formatting, anonymization, citations, declarations and deposits remain open. Those are
work of the submission package and never reopen the argument.

## 1. The four verdicts

- **STOP_REVISING**. No open evidence-side blocker with material impact on a load-bearing
  claim, **and the three fact-check passes in §3b have been run on this version**.
  Remaining items are taste, polish, or work of the submission package.
- **ONE_BOUNDED_ROUND**. Exactly one localized evidence-side blocker, fixable without
  touching the argument structure. The round is scoped in advance: which sections may be
  touched, what change is authorized, what is explicitly out of bounds. When the round
  closes, re-assess once; a second bounded round on the same blocker means it was not
  local, and the verdict becomes REOPEN.
- **REOPEN_SUBSTANTIVE_REVISION**. A blocker touches a central claim: its scope exceeds
  what the design separates, its type is misrepresented, its exhibit has no gauntlet
  record, a null is written as a refutation, or the thesis and a finding contradict each
  other. This is real work, and it goes back through the placement map and, where a number
  moves, the change-propagation checklist.
- **UNASSESSED**. The manuscript, the results index, or the gate records needed to judge
  are unavailable (a project without the SOP layout uses the substitutes in §4). Say what
  is missing; do not guess a verdict.

## 2. Hold codes

Blockers are recorded with a code from this fixed vocabulary, not in free text. The note
beside the code is free text; the code is not, so that a gate or a later run can match on
it exactly. Only **E-codes** can justify reopening revision.

**Evidence side (may reopen revision)**

| Code | Meaning |
|---|---|
| `E-SOURCE` | a load-bearing claim's source is unverified, or the citation pass left it unresolved |
| `E-MISSING` | a number or exhibit the claim requires does not exist |
| `E-CONFLICT` | two places in the manuscript disagree, or a limitation contradicts a claim |
| `E-STATUS` | a claim stated as a stronger kind than it is, or an evidence level the source cannot carry |
| `E-SCOPE` | the claim exceeds what the design separates |
| `E-GAUNTLET` | an exhibit presented as a finding has no gauntlet record |
| `E-NULL` | a null reported as a refutation the design cannot support |
| `E-STAKE` | the societal stake is absent, unreached from any finding, or drifts between opening and close |
| `E-REFERENT` | a quantity whose value is right but whose claimed set, denominator, unit or window is not; the failure a value-only number audit passes |
| `E-SCOPE-CONJ` | a scope claim ("every X that Y", "all A between B and C") with a false conjunct, including one produced by deleting the other conjunct to repair the first |
| `E-SURFACE` | two declaration surfaces disagree: body, abstract, paper checklist, ethics or broader-impacts statement, appendix, registration file, data and code statement, AI-use disclosure, submission form |
| `E-ARTIFACT` | a fix that exists only in a built artifact and not in the code, template or configuration that generates it |
| `E-OTHER` | an evidence matter that needs the author's decision; must be described |

**Submission side (never reopens revision; closed in the submission package)**

| Code | Meaning |
|---|---|
| `S-FORMAT` | template, length, section structure, reference style against the author kit |
| `S-ANON` | anonymization leak |
| `S-RIGHTS` | quotation permissions, image rights, data license |
| `S-META` | author metadata, CRediT, declarations, conflicts |
| `S-DATA` | data or code availability, deposit, checksums |
| `S-AI` | AI-use disclosure wording per the venue |
| `S-TRACK` | tracked changes, comments, or review artifacts left in the file |
| `S-OTHER` | a submission matter needing clarification; must be described |

## 3. What is not a blocker

The discipline lives here. None of the following justifies another round:

- A sentence that could be better written, a paragraph that could be tighter, a figure
  that could be prettier.
- A reviewer point the design already answers, once the answer is in the text.
- A limitation that is real, stated, and bounded. Limitations are not defects.
- A finding that is smaller than hoped, when it is correctly reported.
- A new idea for an additional analysis. That goes through the SOP expansion gates, and if
  it does not pass them it goes to the future-work buffer (the Future-work buffer section
  of `./RESEARCH_STATUS.md`; without a status file, `outputs/future_work.md`) with its
  design preserved.
- Unease with no locatable cause. Name the sentence and the code, or it is not a blocker.
- A simulated panel's request that reverses an earlier panel's request on the same point
  (add a policy tie-in, then scale it back). The paper keeps the version the planned
  evidence and the venue profile support; the reversal itself is panel noise.

When revision stops, and which edits the last rounds admit, is `<plugin>/rules/writing.md` §3.

**Venue mode changes what closure is waiting on.** Before a conference deadline, the only
codes that should still be open are design-side ones (`E-SCOPE`, `E-GAUNTLET`, `E-NULL`,
`E-STATUS`): the score is capped by the worst nameable flaw, so an open design code blocks,
and so does a failed first-pass read (`<plugin>/rules/writing.md` §1, level 2); open polish does not.
If the design codes are closed, the first-pass read passes and what remains is polish, the
verdict is STOP_REVISING and the remaining time goes to the design audit of
whatever is still untested, not to another polish pass. Before a journal submission the
weighting reverses: an unargued step or an unreported alternative is worth a bounded round,
because the reviewer will read it and ask (`<plugin>/shared/venue-type.md` §2).

## 3b. Three passes that must have been run before STOP_REVISING

Closure asks whether the open items justify another round. Its blind spot is that it can
only see items someone already wrote down: a verdict built from the audit's leftovers
certifies that nothing *known* is outstanding, not that the paper is right. Two
STOP_REVISING verdicts were issued in one session and a reader then found a CRITICAL
factual error in a disclosure and two quantities whose referents were wrong, none of which
was an open item because none had ever been looked for.

So these three are preconditions of STOP_REVISING, not findings that might turn up:

1. **Quantity referents.** Every printed number checked for value *and* claimed referent
   against its producing source (`review-argument-ledgers.md`, quantity ledger). Any
   failure is `E-REFERENT`.
2. **Scope claims.** Every "every / all / each / none / only" sentence and every
   multi-qualifier claim enumerated and each conjunct tested. Any failure is
   `E-SCOPE-CONJ`.
3. **Declaration surfaces.** Body, abstract, checklist, ethics statement, appendices,
   registration file, data and code statement, AI disclosure and submission form compared
   claim by claim. Any disagreement is `E-SURFACE`.

If a pass has not been run on the current version, the verdict is **UNASSESSED** with the
missing pass named, never STOP_REVISING. A pass run on an earlier version does not carry
forward through a round that touched the affected text.

## 4. Procedure

Read-only. Assemble: the manuscript, `outputs/results_index.md`, the latest gate record,
any audit and panel records, and the open items from each. Without the
research-sop layout, the Evidence Map (`evidence-sources.md` §2) serves as the results
index and the latest audit as the gate record, so closure can still reach STOP_REVISING.
For every open item, assign a code or discard it under §3. Then:

1. List E-codes with the claim each touches and whether that claim is load-bearing.
2. List S-codes; they do not affect the verdict.
3. Apply §1. Any load-bearing E-code, or more than one E-code anywhere, is REOPEN_SUBSTANTIVE_REVISION; exactly
   one local E-code on a non-central claim is ONE_BOUNDED_ROUND; none is STOP_REVISING.
4. When the verdict is ONE_BOUNDED_ROUND, write the scope of that round before it starts:
   sections in bounds, the authorized change, what must not be touched.

Output to `outputs/reviews/YYYY-MM-DD_closure.md`:

```
# Revision closure — <manuscript>, <date>
## Verdict: STOP_REVISING | ONE_BOUNDED_ROUND | REOPEN_SUBSTANTIVE_REVISION | UNASSESSED
Basis: <files read>
## Evidence-side holds
| Code | Claim touched | Load-bearing? | Note | Source record |
## Submission-side holds (do not reopen revision)
| Code | Note |
## Discarded as non-blockers
| Item | Why it is not a blocker (§3 clause) |
## If ONE_BOUNDED_ROUND: the scope of the round
In bounds: ... | Authorized change: ... | Out of bounds: ...
```

## 5. After a revision round

Closing actions after a round:

- **Re-measure the length budget** (`budget-allocate-and-check.md` §3). Drift is per-sentence and
  nobody owns it; where the limit is pages, build the document and look at the last page.
  Run `<plugin>/scripts/sentence_metrics.py` on the versions before and after the round and write
  the delta into the round's record (body and abstract words, share of sentences over 40
  words). A round that grows the body without adding a finding is not closed until the
  growth is cut back or the author accepts it in writing (decision-rights H5).
- **Rebuild any artifact the round touched** and diff it against the copy that was
  inspected, because a fix applied to the artifact rather than its generator reverts on the
  next build (`anonymize-secrets-repro.md` §4).
- **Re-render any page whose figures changed** and look at it; layout findings are not
  supported by reading the plotting script (`figure-audit.md`).
