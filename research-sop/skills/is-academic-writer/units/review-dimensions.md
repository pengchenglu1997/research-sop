# The five dimensions, venue calibration and the integrity gate

Job: The five review dimensions in order, the venue calibration that sets their bar, retrieval-grounded checks, and the silent integrity gate.

## 1. The five dimensions

In this order:

1. **Macro logic**: intro chain intact (phenomenon, known, gap, stakes,
   this paper, contributions); every contribution maps to a section and an
   exhibit; every RQ is answered in Discussion; Related Work anchors on the
   venue community; the running case (if any) recurs consistently. Every
   break in the chain is CRITICAL.
2. **Evidence and claims**: gates G0-G6 from `results-claims.md` §1;
   hedge strength vs evidence strength; "first"/"novel" backed by a
   documented sweep; nulls not written as refutations; prior work not
   straw-manned. In a graded pre-submission audit, and whenever the user
   asks whether the contribution is novel enough, run
   `<plugin>/rules/novelty-audit.md` in draft mode on the
   claims quoted from the draft. Its headline-alignment verdict and each
   claim's grade enter this dimension at the severity that file gives.
   Where the paper reports tests, estimates or model fit, run the audit
   items of `statistical-reporting.md` §6: a printed statistic that no
   rounding reconciles with the numbers beside it is CRITICAL when it
   carries a claim on the argument path and MAJOR otherwise; a missing
   reporting item is MAJOR when a reader cannot judge the result without
   it and MINOR otherwise.
3. **Writing details**: topic sentences assert; paragraphs one topic and
   under ~10 lines; no orphan paragraphs; no repeated passages; abstract
   carries real numbers.
4. **Register and grammar**: `prose-bans.md` §1-§3 bans and structural tells;
   `prose-positive.md` §2 non-native patterns; tense discipline; statistical reporting
   conventions.
5. **Exhibits and format**: `figure-rules.md` universal rules; captions assert
   findings; the exhibit ledger (every exhibit carries one claim, every
   contribution has an exhibit, no orphans) and the figure walk, which for a
   conference paper is what many reviewers see in place of the results
   section; exhibit page budget and the single-versus-full-width choice;
   legibility at final column width and in greyscale; venue template, page
   limit, anonymization, reference style, data/code availability statement,
   AI-use disclosure if the venue requires it. At a conference an orphan
   exhibit, or a contribution with no exhibit, is MAJOR.

### Venue calibration (when a target venue is known)

Before grading
dimensions 1–5, assemble the calibration set exactly as
`<plugin>/shared/calibration-set.md` prescribes (3–6 papers the
venue published in the last 24 months that resemble this one; the project's `Reference/`
folder first, because those are full text, then the venue's site or OpenAlex/Crossref
restricted to the venue; `<plugin>/scripts/find_calibration.py` finds
the local ones; DOI and fetch date recorded) and derive the venue bar on the six axes
defined in that file's §3 (identification, robustness, transparency, interpretive depth,
framing, length and exhibits); it owns the axis list, so do not re-enumerate it here. For
the length axis, measure the calibration papers' section shares with
`<plugin>/scripts/section_lengths.py` and build or reuse
`outputs/section_budget_<venue>.json` (`budget-allocate-and-check.md`); then run the script on the
manuscript and add the section | budget | actual | ratio table to the Summary: outside
±25% is MAJOR with the destination or source of the words named; over the kit's limit is
CRITICAL; the sections a venue prescribes are graded by `budget-allocate-and-check.md` §3,
from the venue's calibration set. Severity for a missed bar:
- When `<home>/venues/<venue>.md` holds a calibration profile (from the venue calibration study,
  `venue-review` calibrate mode), a missed norm or a
  breached ceiling is MAJOR and cites the count. An item the profile marks "descriptive
  only" or "check" is MINOR. A free variable is never a finding. A measured ceiling
  grades only when the budget's `ceilings.splitter` equals the splitter the measuring
  script ran with; a "not comparable" figure is descriptive, never MAJOR (`review-readability-tests.md`,
  Sentence ceilings and number density).
- With only the 3–6-paper panel set, a finding that the manuscript falls below what all
  calibration papers do on an axis is MAJOR and cites the paper that sets the bar.
- With no profile, the venue is "uncalibrated"
  (`<plugin>/rules/venue-calibration.md`): the axis is reported
  on the manuscript's own values, and the missing study is the open item.
- In every case, a "below the bar" names the calibration paper that sets the bar
  (`<plugin>/shared/calibration-set.md`).

Emit the bar table in the Summary. Without retrieval, say so and grade on the
guidelines alone.

**Retrieval-grounded checks** when the environment has literature search:
When search is available, search on terms taken from the paper's question and its data, such as "rating inflation" with "gig platform". List the three to five nearest published works. If an important one is missing, grade that MAJOR and name the work.
Retrieval supports
metadata-level judgments only (`<plugin>/shared/retrieval-tools.md`
§2). Without retrieval, say so in the summary and skip.

## 2. Integrity gate (run silently)

Each bullet is tagged [inspection] (verifiable from the paper text) or
[attestation], as defined in `<plugin>/rules/severity-tags.md`. Do not print a per-gate report; a failure surfaces as a
finding in the affected dimension.

1. [inspection] Every finding points to exact words in the submission or to a named figure.
2. [inspection] Every CRITICAL says what the author must change.
3. [inspection] Every quotation exists in the submission; search for each one before you keep it.
4. [inspection] Nothing is CRITICAL for taste reasons.
5. [attestation] The banned-lexicon and em-dash scan covered the entire
   text, not a sample; if chunked, the chunking is stated.
6. [inspection] The final recommendation matches the counts.
7. [attestation] Retrieval-grounded checks were run, or their absence is
   stated.
