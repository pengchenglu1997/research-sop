# Argument reconstruction and its ledgers

Job: Dimension 0, first part: the argument map with the stake check, and the quantity, scope-claim, declaration-surface, sloppiness and repetition ledgers.

Rebuild the paper's argument from the text alone before judging any dimension, so that
sloppiness and repetition are weighed against the argument as a whole rather
than paragraph by paragraph. Three artifacts, all delivered:

*Argument map.* One row per claim the paper makes, from the thesis down: `ID | claim (one
sentence, in the paper's own terms) | every location where it is stated (section, para) |
evidence the paper offers (exhibit, number, citation) | status`. Status is one of:
supported / supported but stated more strongly than the evidence / asserted without
evidence / contradicted elsewhere in the paper / promised (abstract or intro) but never
delivered. Then a two-line summary: does the chain thesis → RQs → findings → contributions
close, and where is the weakest link.

*Societal-stake check (part of the argument map).* Locate the paper's public-scale stake
in its three roles as `closure-and-stake.md` §2 places them (opened, reached, closed); a
data essay at a venue whose required sections have no Discussion or Conclusion is read by
that section's data-essay mapping and graded on its two roles only, and a method paper
(`<plugin>/shared/review-severity-and-paradigm.md` §2) by its method-paper mapping. Findings: stake absent, or the paper
stops at the disciplinary result, CRITICAL (every paper must say why it matters beyond
the field); stake opened but never reached from a finding, or reached with a claim the
evidence does not carry, MAJOR; opening and closing stakes differ, MAJOR; stake stated
in a fourth place or as a bolt-on "broader impacts" paragraph, repetition ledger.

*Quantity ledger (required, not optional).* One row per printed quantity in the
manuscript, including every number in a caption, a table cell reported in prose, and an
abstract figure. Columns: `quantity | value | claimed referent (set, denominator, unit,
window) | source of the value | where the referent was verified | verdict`. The verdict is
two-part and both halves must pass: **value ok** and **referent ok**.

Checking values alone is the failure this ledger exists to prevent. A correct interval
attributed to the wrong sample and a correct range attached to the wrong quantity both
survive a value-only audit, and both are wrong statements in the paper. Verify the
referent against the producing script or its output, never against the prose that
introduced the number, since that prose is the thing under suspicion. A manuscript with no
quantity ledger has not had its numbers audited, whatever else was checked.

*Scope-claim ledger.* A sentence of the form "every X that Y", "all models between A and
B", "each of the N cases" is a **conjunction**, and it is false if any conjunct is false.
For each such sentence: list its qualifiers, then ask of each one, deleting it, is the
sentence still true, and, keeping it, is it true of every member. Two failures to name
explicitly:

- **Half-fixed scope.** Repairing one conjunct by deleting the other is not a repair. A
  roster described as "between 8B and 70B" was false for the interval and true for the
  line; deleting the interval made it true for the interval and false for the line, because
  the line also contains members below the range. Both readings have to be true at once,
  or the sentence is rewritten to say what is actually true.
- **Unenumerated universals.** "Every", "all", "each", "none", "only" require the
  enumeration to have been done and its result stated, not assumed from the cases the
  author happened to look at.

Severity: a false universal on a load-bearing claim is CRITICAL; a false qualifier
elsewhere is MAJOR.

*Declaration-surface consistency.* A claim about the work lives on more than one surface,
and the surfaces contradict each other more often than any of them contradicts itself. Scan
all of them together and compare claim by claim, not string by string: the body, the
abstract, the paper checklist, the ethics or broader-impacts statement, the appendices, any
registration or pre-registration file, the data and code statement, the AI-use disclosure,
and the submission-system form. These are claim surfaces, not packaging, and they are
reviewed here rather than in the submission package. The recurring failure is a body that establishes
something and a checklist that says nothing depends on it, or a disclosure that appears in
three places with three different scopes. Each contradiction is CRITICAL when the claim is
load-bearing, MAJOR otherwise, and it is fixed by deciding which statement is true and
propagating it, never by softening both.

*Sloppiness ledger.* Anything that reads as carelessness to a reviewer: a claim with no
evidence; a number, N, window, or threshold that differs between two places; a construct
named differently in two sections or defined twice; an undefined term used as if defined;
a figure or section referenced that does not exist or shows something else; a hedge that
differs for the same claim in two places ("suggests" in Results, "demonstrates" in
Conclusion); a limitation that contradicts a claim; an abstract number absent from the
body. Each with both locations quoted. Severity: a contradiction or a broken chain is
CRITICAL; an inconsistency in numbers or terms is MAJOR; the rest MINOR.

*Repetition ledger.* The legal maximum for any single finding is abstract, intro
(contributions), results, discussion, conclusion, each in a different role (announce,
promise, show, interpret, close); a finding stated in the same role twice, a paragraph that
restates the previous one, the same limitation in two sections, the same motivation in
intro and discussion, "as noted above" chains, and mini-summaries closing paragraphs are
all repetition. For each: the locations, and which single location keeps it. Severity:
MAJOR when a section's word count is inflated by more than about a fifth; else MINOR.
