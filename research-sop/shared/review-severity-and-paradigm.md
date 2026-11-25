# Review severity and paradigm

Job: What CRITICAL, MAJOR and MINOR look like in a manuscript review, how venue mode reweights them, and which paradigm's ruler a review applies.

## 1. Severity taxonomy

The words mean what `<plugin>/rules/severity-tags.md` defines; below are their
instances in a manuscript review.

- **CRITICAL**: blocks submission. A contribution with no delivering
  section or exhibit; an intro that promises a different paper from the one
  the results deliver; a positioning claim about an unread paper; a headline
  number without a gauntlet record; anonymization leak; page-limit
  violation; a desk-reject scope mismatch with the venue's stated exclusions.
- **MAJOR**: a first-round reviewer will flag it. Single-instrument threat
  unaddressed; a result the design cannot carry written as a finding, or a supported finding labelled or hedged for when it was found;
  correlation written as mechanism; a canonical venue-community paper
  missing from Related Work; three or more banned-lexicon hits; topic
  sentences that announce rather than assert in three or more paragraphs;
  effect reported without uncertainty.
- **MINOR**: polish. Sentence-length monotony; one article error; a caption
  that names the topic rather than the finding; an em-dash-heavy paragraph.

Grade neither too softly nor too harshly. If you list small problems and miss the decisive one, you mislead the author. If you call preferences CRITICAL, the grades become useless. A biased sampling frame may be CRITICAL; a disliked chart style is not. Keep two limits. A paper with an open CRITICAL is never "ready to submit". A nearly ready paper has no CRITICAL and no more than two MAJOR.

Time-to-fix is a useful second axis when the author is triaging: MAJOR
typically means days of work, MINOR hours at most (`<plugin>/rules/severity-tags.md`).

**Venue mode reweights the same findings.** A conference score is set by the peak and
capped by the worst design flaw, so a flaw in the identification or the comparison is
CRITICAL there even when the prose is excellent, and so is a readability failure, which the
writing rules rank above polish (`<plugin>/rules/writing.md` §1); polish stays MINOR. A journal reviewer reads the whole paper, so
an unargued step, a missing alternative explanation, or robustness gestured at rather than
reported is MAJOR there even when the design is clean. Judge against the model the venue
actually runs (`<plugin>/shared/venue-type.md` §2).

**At a conference, also ask whether there is a highlight at all.** If the contribution
cannot be restated in one sentence a reviewer would put in a meta-review, that is a
CRITICAL finding of scoping, not of writing, and the fix is deciding what the paper is
about rather than rewriting the introduction.

## 2. Paradigm: which ruler applies

Settle the paradigm by research *method* before reviewing; the ruler
differs.

- **Computational / quantitative IS** (the default here): weight the
  RQ-to-analysis-to-finding chain; operationalization and validity evidence
  per construct; the identification argument and its boring alternatives;
  robustness reported regardless of outcome; conclusions bounded by the
  sample, window, and instrument. Do not demand ML-style baselines or
  ablations (they belong to the experimental ruler below); demand the
  artifact gauntlet and the confound calendar.
- **Experimental ML / NLP** (a *method paper*: its contribution is a
  method, model, training recipe or benchmark that others will use on a
  named task, and its headline is what that changes on the task): weight
  whether the claimed effect is attributable and would reproduce. A claimed
  improvement needs current baselines, implemented and tuned with the same
  search budget as the proposed system, ablations that isolate each
  component the paper credits, and a significance test or interval for each
  comparison it rests on (variance across seeds alone is not a test). Every
  claim needs the number of seeds or runs and the variance across them; for
  a pretrained model, each evaluation set checked for contamination; the
  metric's validity for the claim argued; the compute, the hyperparameter
  search and the exact model versions reported (for a closed model, the
  snapshot and dates, and what cannot be reproduced); the code, data, model
  and prompts (when the prompt is the method) released, with their licences;
  a human-evaluation protocol whenever people judge outputs; and limitations
  stated. A benchmark paper also takes the data-paper ruler's demands for the
  benchmark itself: annotation protocol and agreement, construction
  validity, licence and documentation. A paper whose contribution is a
  finding about models (an evaluation, an audit, an analysis) is not a method
  paper: it keeps the quantitative ruler and its stake rules, and adds this
  ruler's reporting demands (runs and variance, contamination, versions,
  human evaluation); a study that uses a model only as an instrument follows
  its instrument rules (`<plugin>/rules/instrument-calibration.md`).
- **Qualitative / interpretive**: Look for a thesis that someone could dispute.
  Check that key concepts keep one meaning throughout; "community" should not shift
  from a forum to a friendship group. Ask whether the interviews, posts or documents
  suffice for the claims. Check that the argument accumulates from section to section.
  Do not count the absence of a results table as a defect.
  Judge rigor by the approach the paper names:
  intercoder agreement belongs to coding-reliability approaches (a codebook
  approach may use a consensus procedure instead), and saturation to the
  approaches that stop on it; a reflexive or interpretive approach is asked
  instead for a reflexive account, a sample adequate to the question, and
  themes that are interpreted claims rather than topic summaries; any
  other named approach, for the procedure it prescribes.
- **Mixed methods**: both of the above, plus whether the integration point
  is real (the qualitative strand changes what the quantitative strand
  measures, or explains it) rather than decorative.
- **Design science / systems**: weight the artifact's evaluation against a
  stated need, and whether the design rationale is traceable.
- **Data paper**: weight provenance, coverage, validation numbers,
  differentiation from the nearest dataset, license and provenance
  classification per field, and codebook semantics (SOP Track D).
