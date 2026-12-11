# Artifact gauntlet form and results index

The SOP's Phase 4 rule: no number leaves the bench without the gauntlet. This file makes
that a document, one per exhibit, plus the single results index that replaces numbers
scattered across audit records. An exhibit without a gauntlet record is RAW in every file
name, caption, and message; `/research-sop:gate exhibit` checks for the record, not for the
number.

## 0. Read the artifact notes first

Before building an exhibit from a data file, script or result JSON, read the `ARTIFACT
NOTES` block for that path in the most recent gate record (`<plugin>/rules/gates/common.md` §3), as
`sop/cross-cutting.md` group 1 requires before any use of a file.

If the file has no notes, that is also information: nobody has audited it yet, so the
gauntlet below carries the whole load.

## 1. Gauntlet record, one per exhibit

Write to `outputs/gauntlet/<exhibit-id>.md` before the exhibit is shown to anyone as a
finding. Fill every field in the researcher's words; "n/a" needs a reason.

```
# Gauntlet: <exhibit id and one-line description>
Date: YYYY-MM-DD | Script: <path> | Data version: <freeze id / snapshot hash> | Author: <who>

## The comparison in three lines
Sets: <what is compared with what; how each set was constructed>
Selection: <what put units INTO each set; is the outcome part of the selection?>
Counterfactual: <what the comparison assumes would have happened otherwise>

## Q1 Same-process construction
Were the compared sets built by the same process (flow vs snapshot, same window, same size
rule, same selection threshold)? <yes / no + what differs and how it was equalized>

## Q2 Selection into the set
Could survivorship, reverse causality, or eligibility rules produce the pattern? Does the
treatment change which units have a defined outcome? <analysis>

## Q3 Cohort, vintage, age-in-window
Could cohort entry, publication vintage, or time-since-entry mechanically produce it?
<analysis; the check run>

## Q4 Denominators, partial periods, edge censoring
<what the denominator is; partial first/last periods handled how; censoring at window edges>

## Q5 The boring explanation, tested first
Most plausible boring explanation: <one sentence>
When the exhibit reports agreement with a record, popularity is the first boring
explanation, scored with the same metric; for a model-output exhibit, a gap inside the
spread across registered configuration levels is CANNOT DISTINGUISH.
Test: <what was run> Result: <numbers> Verdict: <survives / does not survive / cannot distinguish>

## Refuting observation (pre-stated)
What observation would falsify the finding: <…> Can this design produce it? <yes / no>

## Status
RAW → FINDING | RAW (fails Q<n>) | CANNOT DISTINGUISH (name all surviving explanations)
Origin: planned (rule <id>) | surfaced in the results. If surfaced, design support (<plugin>/rules/insight-card.md): <carried: comparison, measure, sample | not carried: why>
Survival rule applied: <rule text> → <pass / demoted>
Narrative weight allowed: <headline / supporting / sensitivity only / none>
Reviewed by PI (adversarial glance): <date> | <not yet>
```

Enthusiasm language ("striking", "headline") is licensed only by Status = FINDING with
narrative weight = headline. Any instrument or pipeline upgrade after the record's data
version re-opens the record.

## 2. Results index, one per project

`outputs/results_index.md`, one row per finding, kept current by the person who runs the
script. This is the file every number in the paper traces to.

```
| Finding id | One-line claim | Exhibit | Script (path@version) | Artifact (path) | Data version | Date | Gauntlet record | Status | Label | Narrative weight | Where cited in draft |
```

Rules: a row is added when the exhibit is first produced, with Status RAW; the gauntlet
record path is filled when it exists; a number changes only through a new row with the
new date and the old row marked superseded; the draft-freeze gate checks that every number
in the manuscript has a row with Status FINDING and the same value.

Cell forms, so that `<plugin>/scripts/check_trace.py` can follow each row: `Script` is
`<path from the project root>@<git commit>`; `Artifact` is a path; `Data version` is a path
under `data/`, with `@<first eight characters of its SHA-256>` when the file is rewritten in
place. A cell in another form is reported once as not checked. Each artifact's checksum is kept
in `outputs/ARTIFACTS.tsv` (path, bytes, SHA-256, date recorded, finding id), which the script
fills with `--record`. An entry is never overwritten: a changed artifact is a new index row,
as a changed number is.

## 2b. Results log, one per project

The index holds findings; the log holds every run. A run that was discarded, failed, or
never became an exhibit is recorded nowhere else, and without it the paper cannot report
what was tried (`preregistration.md` §5, the change record). `outputs/results_log.md` (or
`.jsonl`), one row per run, added by the person who runs the script when the run ends:

```
| Date | Script (path@version) | Data version | Specification (one line) | Origin | Run by | Key numbers | Status | Index row | Interpretation |
```

Origin is what the run follows from: the plan items it carries out (`A1`, `R2`:
`preregistration.md` §1), the date of the decision-log line its specification rests on, or
`surfaced` for a pattern the plan did not name, combined when more than one holds
(`A1; decision 2026-11-03`). Run by is `researcher`, or `assistant`, with the session date and
the model that ran it. Cells use the forms of §2.

Status is one of kept (it became or updated an index row), discarded (with the reason),
failed (crashed or a check failed) or superseded (by a later row, named). A row is never
deleted or edited after the fact; a correction is a new row. The log reports what was
tried; it never labels a finding by when it was found (red line 10). An instrument search
keeps its own run log (`instrument-calibration.md` §3b).

## 3. How the gates use these

- `gate exhibit`: [inspection] the gauntlet record exists and all five questions carry an
  analysis; Q5 was run; the refuting observation is stated; status is consistent with the
  answers. Missing record = FAIL, CRITICAL.
- `gate phase 4`: [inspection] every exhibit in the results index has a record. (A dated PI
  review of each headline row is the researcher's practice; the gate does not grade it.)
- `gate draft-freeze`: [inspection] every number in the draft appears in the index at the
  same value with Status FINDING. `<plugin>/scripts/check_numbers.py`
  lists each number and where the index has it; its missing, status and isolated items are
  checked by hand, and numbers written as words are checked by reading.
