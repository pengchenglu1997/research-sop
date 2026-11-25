# Reviewer expertise profiles

Job: The expertise profiles a slate draws from, one per reviewer, covering the paper's exposure surface.

A slate is three decisions per reviewer: what they know (profile), how they read
(stance), and what the AC asks them to test hard (charge). Together they decide whether
the simulation covers the manuscript's real exposure or just produces three variations of
the same polite reading.

Pick to cover the paper's exposure surface, one profile per reviewer, no overlap.

| Profile | Scrutinizes | Typical opening move |
|---|---|---|
| Methods and identification | design, counterfactual, confounds, inference, robustness, whether the estimand matches the claim, **and whether the design the paper borrows from its anchor literature is one the authors' data access can actually support** | reconstructs the design from the Methods section and asks what it cannot separate |
| Measurement and data | operationalization, instrument validity, linkage quality, coverage, missingness, whether the data can carry the construct | goes to the validity table first, then to what is missing from it |
| Domain and theory | the phenomenon, the literature, whether the framing joins the right conversation, whether the theoretical contribution is real | checks what the paper claims to add against what they already know exists |
| The venue's home reader | whether the paper is legible and interesting to this community (a literary or cultural scholar at JCA or CHR; an information-science theorist at JASIST or ASIS&T; a platform researcher at ICWSM or CSCW; a critical or policy reader at FAccT) | reads the intro and discussion, skims the method, asks what the paper is *for* |
| Qualitative methods | whether the named approach is followed on its own terms, sample adequacy, the reflexive account or the agreement procedure the approach calls for, whether themes are interpreted claims, whether excerpts carry the claims, positionality | reads the Method for the approach, then tests each theme against its excerpts |
| HCI and design | the contribution type, the design rationale, whether the artifact's evaluation answers the claim it makes (a formative study claims no effect), participants and setting, implications a designer could act on | asks what a designer or builder could do differently after reading it |
| ML / NLP methods | baselines (current, and tuned with the same budget), ablations that isolate each credited component, variance across seeds or runs, contamination of every evaluation set, whether the metric measures the claim, human-evaluation protocol | lists the baselines and ablations the calibration papers carry and checks which are missing (asking for a new experiment only under `reviewer-run-modes.md`'s conduct rules) |
| Reproducibility | whether another team could rerun the work: code, data and prompt release, exact model versions and dates (a closed model's snapshot), hyperparameter search, compute, seeds, the steps the paper leaves implicit | tries to write the rerun plan from the paper alone and notes where it stops |
| Data-paper reviewer | provenance, validation numbers, codebook semantics, license, differentiation from existing datasets, reuse value | tries to imagine using the dataset for their own question |
| Ethics and policy | consent, harm, representational claims, deployment implications, disclosure | reads the ethics statement and the discussion's implications |
| The loaded reviewer (conference slates) | whether the paper's contribution survives a skim: the skim path of `<plugin>/shared/two-section-read.md`, whose text the AC copies into this profile's line of the prompt | reads only the skim path and scores from it, by design |

**Put a loaded reviewer on every conference slate.** A share of real conference reviewers
score from the introduction and the discussion without reading the method or the results
tables closely, and a paper whose contribution is legible only in Section 5 loses points it
earned. This profile is instructed to read *only* the skim path, to say what it could and
could not determine from it, and to give the score that reading produces. Its charge is
always the two-section test
(`<plugin>/shared/two-section-read.md`):
can it name the data, the design and its limits, the finding with its magnitude, the
meaning, and why it matters. Where it cannot, that is the finding, and it is worth more to
the author than a careful reviewer's page-by-page notes. Journal slates do not get this
profile.

**Findability is not readability.** A model can pull every link out of a dense abstract
that a tired human reader gives up on, so a loaded reviewer that finds everything has not
shown that the paper reads well. Its report therefore also quotes each sentence on its
path (abstract, Introduction, Discussion) that it had to parse twice or that stacks more
than one qualifier, and states the one-sentence headline, with its number, that a reader
would keep after one pass. Every other reviewer on the slate does the same for the Results
prose it reads: a Results paragraph that does not open on its finding, or buries the
number under its tests, is quoted as a legibility weakness. Stacked qualifiers in the
abstract are a legibility weakness in the review and a row of their own in the triage
table (`<plugin>/shared/meta-review.md` §2), whatever the score.
The AC reports these next to the verdict, never folded into it: an Accept from a panel of
patient model readers does not certify that the paper is readable.

**Use it again as a regression test after a legibility fix.** An edit that was made is not
the same as an edit that landed: a contribution rewritten to carry its magnitude can still
be invisible if it sits where the skim path does not cross. Re-run the loaded reviewer on
the revised draft and ask only whether it can now find the thing the fix was for. This is
the cheapest check in the skill, and it is what distinguishes "we changed the sentence"
from "a reviewer will now see it".

Every slate at JCA, CHR, or another humanities-facing venue includes the home reader;
that is the reviewer most likely to be assigned and the one a computational paper most
often fails.
