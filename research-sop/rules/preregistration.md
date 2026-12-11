# Pre-registration and identification checklist

Written at the end of Phase 2 and frozen at the framework-freeze gate. The document is
the record of which analyses were planned, and what lets survival rules demote a
borderline finding without argument; whether a claim stands is decided by the evidence
(`<plugin>/rules/insight-card.md`), not by this record. It lives at `outputs/preregistration_v1.md`;
amendments are new numbered sections with a date and a reason, never edits in place.

## 1. Template

```
# Pre-registration v1 — <project>   Frozen: YYYY-MM-DD   Gate record: <path>

## Brief (copied from RESEARCH_STATUS.md, dated)
## Hypotheses / RQs
For each: statement | construct → measure (validity evidence) | prediction | the
observation that would REFUTE it | can the design produce that observation? (yes / no
→ verdict ceiling "cannot distinguish")
For a reference signal an outcome is scored against, say what action it records and when
(judged before consequences / aggregate of prior actions / report after experience).
Agreement with raters is convergent evidence bounded by those raters, not accuracy.
## Design
Sets | selection into sets | counterfactual | unit and period | treatment definition and
timing eligibility (definite_pre / indeterminate / definite_post) | window
## Configuration record (when outcomes are model outputs)
Snapshot | prompt hash | decoding | reasoning mode | repeats K | harness components | run
dates | parse and validity rule; each setting fixed with a reason or registered as a factor
## Confound calendar
Event | date | handling rule (exclude from trend baseline / study as episode / control)
## Main analysis
Each analysis numbered A1, A2, ...: estimator | specification | covariates | inference (SE
clustering, permutation) | SESOI for any equivalence test and its justification
## Robustness family (run regardless of outcome, report all)
Each check numbered R1, R2, ...: alternative operationalizations | alternative windows |
matching calipers | placebo outcomes or timings | subgroup checks
## Survival and demotion rules
Per finding: "claim X only if <threshold>"; borderline handling; what happens on an
instrument upgrade
## Cell counts (from real data, before adopting the design)
Strata × treatment × gates with N per cell; empty identifying cells → design revised here
## Qualitative strand (when project profile §paradigm is qualitative, mixed, or design
science with a qualitative evaluation)
Approach named | protocol | sampling and sample-adequacy rule | analysis plan for the named
approach | positionality | claim ceiling for themes (the qualitative block of §2)
## Human participants (any design with them)
The protections planned (the Human participants block of §2)
## Analysis plan owner and date
```

Sections that do not fit the paradigm (for example the estimator for an interview-only study)
are marked N/A with the reason.
The ids are cited by the results log's Origin column (`<plugin>/rules/gauntlet-form.md` §2b);
an amendment that adds an analysis gives it the next id, and one that drops an analysis names
its id.

## 2. Identification checklist (tick before freeze; each unticked item is a MAJOR)

**Event study / difference-in-differences**
- [ ] Treatment timing is exact for every treated unit; indeterminate cases classified,
      not inferred.
- [ ] Pre-trend test specified (leads), and what a failed pre-trend does to the claim.
- [ ] Staggered adoption handled (Callaway–Sant'Anna or Sun–Abraham, not two-way FE
      alone) or its absence justified.
- [ ] Never-treated vs not-yet-treated controls stated; SUTVA threats (spillover to
      controls) named, and the spillover RQ kept separate from the main estimate.
- [ ] Anticipation window handled.
- [ ] Honest-DiD or Rosenbaum-style sensitivity pre-planned for the headline effect.

**Matching**
- [ ] Balance criterion stated (e.g., |SMD| < 0.1 on every covariate) and what happens
      when it fails; balance reported per period, not pooled.
- [ ] Caliper and replacement rules; N lost to matching reported.
- [ ] Outcome never enters the matching.

**Equivalence / null claims**
- [ ] SESOI stated with a reason (prior effect sizes, practical relevance); TOST or
      equivalence CI planned; "no support" wording pre-written; and its headroom is checked
      on every unit in the roster: an anchor that is meaningful in one model (a top-rating
      shift) says nothing where another model's base rate sits at the floor.

**Model-output studies**
- [ ] SEs over the sampled unit; paired contrasts on shared items.
- [ ] Failure outcomes (invalid, refused, abstained) per arm.
- [ ] Judge audited in the same model as the effect; judge families reported separately.
- [ ] Comparator ladder on one metric: chance, popularity-only, one simple baseline; a
      comparator selected on the outcome (seeds chosen to be extreme) regresses toward the
      catalogue, so the benchmark is a set that shares the selection.
- [ ] Exposure: all-items and screen-clean estimates, the less favourable headlined;
      saturated strata "not estimable".
- [ ] Concentration claims name their level and fixed bands; if the treatment changes
      which units have outcomes, report the all-unit and the conditional estimate, the
      conditional one labelled non-causal.
- [ ] A wording or framing contrast isolates the property it credits. Each string is rated
      before the run on the rival properties (valence, informativeness, naturalness), and
      at least one pair differs in the credited property alone. An explicit-against-implicit
      contrast states the same content both ways. (The randomized-experiment block's
      matched-control item is the participant-study twin.)
- [ ] Rival accounts that the paper decomposes are crossed wherever an interaction could
      carry the effect (form × name, issuer × form), and each rival is tested on its real
      instance, not on a stand-in.
- [ ] The model roster is fixed before the first run: which releases enter, what happens to
      releases that appear mid-project, the exclusion flags, and what a flagged model still
      counts for. Every count in the paper uses that roster.
- [ ] The outcome nearest the stake (a choice, a ranked list, the deployed product's output)
      is measured, and a premise-framed probe is reported as a mechanism probe. The audited
      object is the system the motivation names, or the motivation is scoped to the object
      audited (API, system prompt, turns).

**Randomized experiment with participants**
- [ ] Two outcome families, what each participant was shown and what they did; their link
      is associational unless randomized.
- [ ] The confirmatory contrast isolates the credited component (matched control of the
      same length, direction and cue). (The Model-output block's wording-contrast item is
      the model-output twin.)
- [ ] The headline outcome depth is named before data.
- [ ] Harm or benefit direction fixed by the affected population's own criterion.
- [ ] Simulated participants pilot only.

**Interview and other qualitative strands** (the qualitative block; for a mixed project, per
strand)
- [ ] Approach named, with the quality criteria that approach uses: coding-reliability or
      codebook thematic analysis, reflexive thematic analysis, grounded theory, an
      interpretative, phenomenological or ethnographic approach, or another named one. The
      items below apply as that approach reads them.
- [ ] Protocol frozen before fieldwork: the interview or observation guide, each question
      traced to an RQ; a later change is an amendment (§4).
- [ ] Sampling: recruitment criteria, the variation the sample must cover, the recruitment
      channels, who is excluded and why, and the planned range of participants.
- [ ] Sample adequacy. For an approach that stops on saturation: the stopping rule as an
      observable criterion (for example, a set number of consecutive interviews that add no
      new code at the chosen level, or the theoretical saturation of categories in grounded
      theory) and how it will be recorded. For a reflexive or
      interpretive approach, which does not use saturation as a stopping rule: why the
      planned participants can answer the question (their fit and the richness of what
      they can say), and how the decision to stop will be recorded. A planned N alone is
      neither.
- [ ] Coding. For a coding-reliability approach: deductive codebook, inductive procedure, or
      both; who codes; the share double-coded, the agreement measure and its threshold; how
      disagreements are resolved and logged. For a codebook approach: the codebook and either
      that agreement procedure or the consensus procedure used instead, and why. For a
      reflexive approach, no agreement statistic: the analytic process (familiarization,
      coding, developing and reviewing themes), the part a second researcher plays if any
      (questioning interpretations, not measuring agreement), and the reflexive record kept
      (memos or a journal). For another named approach (grounded theory, an interpretative
      or ethnographic one): the analytic procedure it prescribes, in its own terms, with the
      methodological source the paper will cite.
- [ ] Positionality: the researcher's relation to the participants and the setting, and what
      the design does about it.
- [ ] Claim ceiling: each theme is reported with its scope or prevalence ("n of N
      participants"), with no frequency wording beyond it, and the claim is transferability
      to named settings, not statistical generalization.

**Human participants** (any design with them: interviews, user studies, experiments, crowd work)
- [ ] Protections planned with the ethics review: consent, including consent to recording;
      the right to withdraw; any deception and the debriefing; pay, its basis (the expected
      completion time) and why it is fair for the participants' location; protections for
      any vulnerable group; how distress is handled; how recordings and data are stored,
      retained and de-identified; for crowd work, the platform, the quality checks, how
      worker identifiers are handled, and how excluded workers are treated and paid; for
      quoted public posts, how a quotation is kept from being searched back to its author.
      The write-up reports them (is-academic-writer, submission package: the ethics statements).

**Access feasibility** (`identification-and-access.md`)
- [ ] Our access tier is stated, and every element of this design is executable at it.
- [ ] Any design element borrowed from a paper with a higher access tier has been
      re-derived for the project's tier, or replaced from the substitution ladder; the
      borrowed original is named so the difference is deliberate rather than discovered in
      review.
- [ ] The claim ceiling this design earns is written here, before results exist, using the
      verb table in that file; the pre-registration carries the ceiling, and the draft
      inherits it.
- [ ] Where our setting removes a confound the canonical setting contains, that removal is
      stated as part of the identification, not as a limitation.

**Coverage: every variable counted before the design is written**
- [ ] For each variable the design names: the field exists in the delivered data; its
      missing rate in the analysis window is known; the number of units it actually
      identifies is known; and the join key it depends on survives the join.
- [ ] Each design cell the comparison rests on has been sized from real data, including
      the control arm, and including after any filter that differs by unit (a recognition
      gate), so that no unit's estimate rests on a handful of cases.
- [ ] Identifier fields that look categorical are checked for casing and encoding variants,
      and against any dictionary that claims to enumerate them.

This is one step past the RQ–data closure audit, which asks whether a construct has a data
path. Here the path is queried before the design is written down rather than after. A design
document reads as though every variable is in hand; only the coverage query distinguishes
the ones that are. The failure it prevents: a comparison arm that was never sized, a code
list that turns out to be a third the size it appeared, and a design built on a join key
that does not match.

**Any comparison**
- [ ] Three-line design (sets / selection / counterfactual) written and shown to the PI
      before compute.
- [ ] The boring explanation named and its test listed under robustness.

## 3. Power and minimal detectable effect (quantitative strands; one paragraph, not a ritual)

State the N per arm after cell counts, the outcome's variance from the exploratory pass,
and the resulting minimal detectable effect at the planned inference. If the MDE is
larger than the effect the literature reports, the study is a null-prone design and the
brief says so now. When items are shared across arms, size with the paired, clustered
form; size equivalence margins separately.

## 4. Amendment discipline

An amendment records: what changed, why, whether it was made before or after seeing the
affected results, and which findings it touches; each of those is checked again for design
support (`<plugin>/rules/insight-card.md`). The
change-propagation checklist (SOP Phase 5) runs after every amendment.

## 5. Requested analyses and the planned record

- **A requested analysis the plan excludes is the researcher's call, before it runs**
  (`<plugin>/rules/decision-rights.md` H2, D-DESIGN).
  Before running an analysis that a reviewer, a co-author or a simulated panel asks for,
  check it against the signed plan and its amendments. If the plan rules it out (a
  contrast named as out of bounds, an outcome or sample it does not license), it is not
  run, and the report carries it with the clause quoted. If it runs, it is
  listed in the change record (an appendix or supplement list), and its result stands or
  falls on design support like any other.
- **Whether an analysis was planned is read from the frozen record, not from memory**:
  from the frozen plan and the frozen analysis code (which arms and contrasts it
  computes), never from a recollection of how a result arose. Where the two disagree, the
  plan wins and the disagreement is an amendment question (§4).
- **The change record is one table**, in the supplement or an appendix: registered plan,
  executed analysis, reason for any difference, and whether the analysis was registered
  or added. It stays off the argument path (red line 10).
