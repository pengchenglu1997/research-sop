# Novelty audit: does each claim survive what its readers already know

A reviewer judges novelty against the established result their own field would file the
paper under, not against the paper's related work. This module is the procedure for that
test. The rule it applies is the idea audit's F1 and its predictability test (`idea-audit.md`
F1). Severity comes from
`<plugin>/rules/idea-audit.md` §3, which this module applies and
does not restate.

## 0. Modes and who runs them

| Mode | Called from | The claims are | Record |
|---|---|---|---|
| **idea** | `idea-evaluator`: its fatal-flaws audit (F1), the close of its grill mode, kill test 3 of its distillation | the candidate card's "Headline if it works" and the insight card's claim | the evaluation's output §2b |
| **draft** | `is-academic-writer`: the novelty dimension of its graded audit, or on request ("is the contribution novel enough", 创新性够不够) | sentences quoted from the draft: title, abstract, the Introduction's contribution statements, the Conclusion | `outputs/reviews/<date>_novelty-audit.md` |
| **panel** | `venue-review`, by the AC before the slate (the domain reviewer's charge) | as in draft mode, from the anonymized packet | the AC's notes; reviewers receive only what the reviewer profiles pass them |

The blind filing is an `own-work`-class job, run as §2 says; the tests and the grades over it are in-session checks (`<plugin>/rules/workers.md` §2).

## 1. Claim inventory

List every claim the work offers as a contribution, one row each, quoted (draft and panel
modes) or copied from the card (idea mode):

| Id | Claim (quoted, with location) | Type | Is it the headline? |
|---|---|---|---|

- **Type** is one of finding, measurement, dataset, method, or frame (a concept or name
  offered as a way of seeing). A frame row lists the coined term.
- **The headline.** Mark exactly one row: the claim a meta-review would restate in one
  sentence, read from the title, the abstract's last sentence and the Conclusion's first.
  If those three carry different claims, or none carries a claim, say so: that is a finding
  of this audit in its own right (MAJOR), before any literature is read.
- List separately every coined term the text uses for a phenomenon (§4, T5).

## 2. Blind adjacent-field filing

**The filing is done blind to the work's own positioning.** A fresh reader (a headless
process by default; see the run mode below) receives only the claim sentences and their types, with no title, related work, bibliography, or the
author's account of what differs. Its prompt asks, for each claim:
- which two or three fields' readers would file it, and under which established result;
- that result in one sentence, with the works it remembers, each marked "from memory,
  unverified".

The reason is the failure it prevents. A reviewer drawn from an adjacent field never reads
the paper's framing first. A filing made after reading the related work tends to inherit
the author's map, and the closest result outside that map is the one the reviews name.

**Run mode.** The prompt alone does not make the filing blind; the run mode does. A
sub-agent spawned from a project session is not clean (`workers.md` rule 4): its memory names the researcher's papers and how they are positioned
(an in-session sub-agent held the project's memory index in 3 of 3 pilot runs).
- **headless** (the default; `<plugin>/rules/external-systems.md` X-CLI). Write the prompt to a file
  outside the output folder and run:
  `python "<plugin>/scripts/isolated_run.py" <prompt file> --out
  <folder> --canary <string> --canary <string>`. The canary strings, two or
  three of them, are strings found only in the project's memory or records.
  - The filing is `<folder>/<prompt file's stem>.md`.
  - **Exit 3** (a canary hit) voids the filing.
  - **Exit 2, 4 or 5** means the run cannot be trusted yet, but the cause can be fixed:
    - 2: a bad argument or base folder; pass another `--base`;
    - 4: the probe did not answer no;
    - 5: the probe errored; run `claude update` or log in.
    Fix the cause and rerun; when it cannot be fixed, D-HEADLESS
    (`<plugin>/rules/decision-rights.md`) applies, with the label below.
- **in-session**: only when there is no `claude` binary (exit 6) or no shell tool, or
  after the researcher has been told why headless failed. A sub-agent on the `own-work`
  class's model makes the filing, which is then an in-session check, not a blind one.
  - The filing block opens with `Run mode: in-session filing, project memory inherited.`
  - A candidate result that names the researcher's own papers or the project's own
  framing is flagged as possibly inherited.

The record names the run mode either way.

Then merge four further sources into the candidate list:
- the closest works the work itself cites;
- the researcher's own papers (researcher profile §Own papers), a submitted or
  under-review one read from its manuscript as
  the distillation's kill test 3 (invoked through `idea-evaluator`) reads it;
- the reference library's result pages, when `~/.claude/library-root` names a library
  (`reference-library.md` §6d; never in panel mode for a reviewer);
- the closest-work retrieval, `<plugin>/shared/closest-work.md`.

## 3. The closest-results table

One row per established result (a result, not a paper; one paper may give two rows):

| # | Established result, one sentence | Source | Opened text, with page | Cited by the work? | Bears on claim |
|---|---|---|---|---|---|

- **Opened text only.** A row counts in §5 only when its result is quoted from the opened
  text with a page; otherwise the cell reads "unverified" and the row is listed as "to
  open", most consequential first. A title, an abstract, a snippet or a memory licenses no
  verdict (red line 2).
- **"Cited by the work?"** records how the work uses the source: cited for the result,
  cited for something else, or not cited. A source cited for something else is the most
  common way the predicting result hides in plain sight.
- **A search that found nothing** is reported as "no established result retrieved under
  <terms>", never as evidence of novelty.

## 4. The tests, per claim

Fill one block per claim against the rows of §3 that bear on it.

- **T1, axis.** Which axis differs from the closest result: the object acted on, the
  mechanism, the estimand, the setting, the data, or the granularity. No differing axis
  means duplication.
- **T2, predictability.** Given that result, would a reader of its field predict this
  claim? Answer yes, partly or no, and give the reason. A differing axis does not answer
  this question; a new setting, dataset or category is exactly the axis that leaves the
  answer yes. It is a red flag when the work itself says the known result "predicts",
  "explains", "is consistent with" its claim, or that the claim "is expected".
- **T3, discriminating condition.** Is there a condition where the established result
  predicts one outcome and the claim's account predicts another?
  - Is that condition in the design, and was it run?
  - Could the design have let the rival win (`idea-audit.md` F3)?
  - Where is the evidence: the section, table or arm?
- **T4, rival coverage.** Every result in §3 that predicts the same observation as the
  claim's account is a rival, and gets its own column. A claim beats a rival only where T3
  holds for that rival.
  - A claim that beats one rival and not another is novel against the first only, and is
    stated that way.
- **T5, frame and term.** For each coined term or frame:
  - the established concept it renames or overlaps;
  - what it predicts that the established concept does not;
  - whether the design tests that prediction.

  A frame that predicts nothing beyond the established concept is a renaming. It is not a
  contribution, and the established name is used (the term budget, `<plugin>/rules/writing.md` §2).
- **T6, one more variable.** Could the closest work close the gap by adding one arm,
  wording, model or variable (`idea-audit.md` §4, Non-trivial)? If yes, the contribution
  is that addition, judged by what it changes.
- **T7, contribution-type fallback.** Where T2 is yes and T3 is absent, could the claim
  stand as a dataset, measurement, method or reproduction contribution? If so, does it
  meet that bar? A restated dataset, measurement or method contribution meets it only when
  it shows what existing data, instruments or methods could not and names the question it
  opens (`idea-audit.md` F1); a reproduction meets the reproduction reading of
  `idea-audit.md` §5. Execution quality alone meets neither.
  The bar comes from the venue profile's Topic and design bar (its gap type) and the
  substitute dimensions in `idea-audit.md` §5. Say which bar, and whether it is met.

The timing of a condition is not evidence in either direction. A T3 condition counts by
what the design supports, whether it was planned or added (red line 10;
`<plugin>/rules/insight-card.md`).

## 5. Grades and headline alignment

Grade each claim:

| Grade | When |
|---|---|
| **novel** | T1 differs, and T2 is no, or T3 was run against every rival that predicts the claim |
| **novel, narrow** | T3 holds against some rivals only (name them), or the evidence for it is partial (say which) |
| **predicted** | T2 is yes or partly, and no T3 condition was run; the remedy is the condition (§6) or the T7 fallback |
| **renaming** | a frame claim fails T5 |
| **unverified** | the grade rests on rows not yet opened |

**Headline alignment.** Compare the headline row of §1 with these grades.
- **A headline graded predicted or renaming while another claim is graded novel is MAJOR.**
  The work leads with the claim that fails. Name the sentences that carry the headline
  (title, abstract, Introduction, Conclusion) and the claim that should lead instead.
- **No claim graded novel** is the F1 flaw, graded by `idea-audit.md` §3.
- **Unverified rows count for nothing on the verdict ladder** until they are opened (F1).
- **"Not novel" is never written as "refuted"** (red line 6).

## 6. The reviewer's sentence, the response, and what is missing

For the headline, and for any other claim graded predicted:
1. **The reviewer's sentence.** The novelty sentence a reviewer from the filing field would
   write in a meta-review: one sentence, in that field's vocabulary, naming the result.
2. **The strongest response the current evidence supports.** Pointers to sections, tables
   or arms, with no new claim.
3. **What is missing.** The T3 condition that would make the claim pass: what it is, what it
   costs, and whether it fits the timeline.
   - Near a deadline, a new run is the researcher's call (the preferences file,
     `<home>/preferences.md`, binds when it answers; otherwise
     `<plugin>/rules/decision-rights.md` H2, D-DESIGN).
   - Otherwise the T7 restatement, or the change of headline from §5.

## 7. Output

The record holds §1 to §6 in order:
- the claim table;
- the blind filing, verbatim;
- the closest-results table;
- the test blocks;
- the grades with the headline alignment;
- the reviewer's sentences.

It ends with one summary line: the headline's grade, the alignment verdict, the number of
rows still to open, and the severity. In idea mode the same blocks go into the evaluation's
output §2b, shortened to the chosen candidate's claims.

