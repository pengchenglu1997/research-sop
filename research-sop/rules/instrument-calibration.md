# Instrument calibration kit (LLM or rule-based labelers as measurement instruments)

Runs before any labeler touches production data. It turns the SOP's Phase 3 rules into a
fixed sequence with a report the paper can cite. Two facts drive the order: spot-checking
shows precision only and can never reveal recall; and the first run always grades the exam
itself before it grades the model.

## 1. Gold set

- Build gold from free deterministic sources first: exact-ID pairs, official labels (a
  publisher's or a registry's own category, a standard classification scheme), prior human
  annotations. Aim for every class the instrument must emit, with at least 50 items in the
  smallest class.
- Stratify by the strata that matter downstream (the groups the analysis compares or
  conditions on, such as period, source, or head vs tail of a popularity distribution),
  not by convenience.
- Freeze it: `outputs/instruments/<name>/gold_v1.csv` with a README stating source,
  date, and the labeler who must never have seen it.
- Beside the random gold set, a small challenge set of borderline items, accuracy reported
  on both.

## 2. Exam the exam

Before judging the instrument, audit the gold: sample 30–50 gold labels and check them by
hand; every "model error" in the first run is first checked for gold-label noise. Record
the gold's own estimated error rate; an instrument cannot be measured below it. Record the
domain where the instrument was validated; the instrument does not carry claims outside it.
The validated domain is where the outcomes will fall, not only the extremes that show the
instrument separates: a threshold validated on openly hostile against plainly friendly posts says
little about the middle, where most posts fall.

## 3. Cheapest-model pilot

Run the prompt on the cheapest capable model on 100–300 gold items first. "Cheapest
capable" means the cheapest model of the **current generation**, not an older one: a
pilot on a stale model measures a different instrument from the one that will run in
production, so its ceilings and failure modes do not transfer. This catches for
pennies what would invalidate a full run: a response scale with a ceiling (most answers in the top two
points), byte-identical temperature-0 repeats (a determinism check, not
measurement), label leakage from the input text, and prompt instructions the model ignores.
Fix the instrument, not the threshold.

## 3b. Iterating the instrument against gold (before the freeze)

Once the prompt or rubric is revised against gold more than once, scoring gold becomes a
search, and the best of many tries overstates the instrument. Iterate only before the
instrument freezes; afterwards a change is an amendment (`preregistration.md` §4). Before
the first revision:

- **Split the gold** into dev and held-out, stratified as §1, with held-out alone meeting
  §1's minimum and sized for §6's intervals. Held-out lives outside the folder the search
  works in, and the researcher scores it. The search never reads, scores or edits a
  held-out file, including a copy it happens to be able to reach; recording its hash is not
  a look.
- **Freeze the construct.** Definitions and decision rules sit in one file, hashed (git
  blob) with the gold, the scorer, the split and the model snapshot. The search edits only a
  format file: output format, ordering, worked examples taken from dev, how to read the
  input. A changed definition, gold label, split, scorer or snapshot starts a new segment
  with the researcher's yes and a decision-log entry (`<plugin>/rules/decision-rights.md`
  H2, D-DESIGN); it is never a step of the search.
  §2's gold audit and §5's production snapshot and settings come first.
- **Pin the predicate** in the decision log before the first run: the verify command (it
  prints `METRIC <name>=<number>` and writes item-level predictions), the guards (valid
  schema; no gold item in the format file; each class's predicted share on dev within the
  researcher's bound of that class's share in the dev gold, so a fix that corrects a biased
  starting instrument passes and one that moves a threshold past the gold does not), the
  budget (runs, wall time) and the smallest difference worth keeping. With nobody to set a
  value (`<plugin>/rules/decision-rights.md` D-PINVALUE), the search sets it before the first run, marks it provisional and lists it for the
  researcher; it never changes a pinned value after a run has been scored.
- **Keep a change only on a paired comparison.** Compare the candidate with the incumbent
  on the same dev items: McNemar for accuracy, a paired bootstrap for kappa or F1. Keep it
  when the difference exceeds that minimum and its interval excludes zero. Repeated calls
  at temperature 0 are a determinism check, not a noise estimate (§3).
- **Log every run** in `outputs/instruments/<name>/runs.jsonl`, one line per run: commit,
  status (kept, discarded, crashed, guard failed), metric, paired difference. A discarded
  change is reverted, never deleted from the log.
- **One look at held-out per instrument version**, after the search stops. The researcher
  scores held-out, reads the result beside the run log and the kept change as one diff, and
  accepts or not. A failed look is reported as failed; a redesign and a second look is the
  researcher's decision (`<plugin>/rules/decision-rights.md` H2), and the report says it was
  a second look.
- **Report held-out figures only.** After a search the dev figure is a biased maximum: it
  is the search figure, never the instrument's accuracy.

## 4. Stimulus-leak audit

If the instrument sees per-item text, grep the stimuli for treatment-revealing wording (an
endorsement, a ranking, an award, a label that names the arm) and cross-tabulate hits by
arm. A cue correlated with the treatment is an unrandomized confound. Remedy: a frozen
blinding codebook, a least-destructive transformation ladder (endorsement block → claim
sentence → modifier → whole sentence), no redaction markers, per-arm modification rates
reported.

## 4b. Recall or exposure screens

A screen that decides whether a model knows or has seen an item is an instrument with a
sensitivity, so a negative is a bound: write "not detected at this sensitivity". Set the
threshold on negative controls that cannot be in the weights (items after every model's
cutoff), fix exact and approximate tiers in advance, and state which way the screen errs.

## 5. Production settings

Version-pinned dated snapshot; the decoding settings actually sent (temperature,
top-p/top-k, penalties, max tokens, reasoning-mode switch) recorded per call, never
"provider default"; temperature 0 for a labeler applied to data (a model whose own output
is measured: `preregistration.md` §1 configuration record); an explicit "unsure" output
with a fallback rule; post-hoc consistency rules (a sub-label must belong to its parent
label); resume-safe append-only output keyed by id; queue ordered by downstream impact; raw
responses archived.

## 6. Calibration report (the paper cites this)

`outputs/instruments/<name>/calibration_v<k>.md`:

```
Instrument: <name, model, version, temperature, prompt hash>
Gold: <n, source, strata, gold error rate from §2>
Pilot: <model, n, findings, changes made>
Results on gold: precision / recall / F1 per class with 95% CI; agreement (kappa) where applicable
  (on held-out when §3b ran)
Search (§3b): <variants tried, segments, held-out looks, run log path>, or "no search"
Challenge set: <n, accuracy beside the gold-set figure>
Validated domain: <where the instrument was validated; it carries no claim outside it>
Estimator and coverage: <when gold is human judgment, the agreement estimator and its item coverage>
Confusion table
Known failure modes: <list with examples>
Stimulus-leak audit: <hit rates by arm, remedy applied>
Consistency rules applied post hoc: <list>
Release: prompt file, gold set, annotations, this report → <paths>
```

A second instrument version means a new report and a full downstream re-run with a freeze
audit that diffs versions (SOP Phase 4); findings that flip across versions carry no
narrative weight.

## 7. Gate rows this satisfies

Phase 3 exit: validity table per construct (this report is the row); instrument-freeze
stage gate: §1–§4 done (§3b too when the instrument was iterated), report on file, pilot
artifacts kept.

## 8. When the model is the measured object

No gold set exists. Each condition carries a setting card (checkpoint, base or instruct,
decoding, reasoning mode, scoring vs sampling, prompt format, label tokens, option order,
shots); scores are reported "under card X", never against developer-reported numbers;
token probabilities are read as ranks unless calibration on a checkable anchor set in the
same format is shown.
