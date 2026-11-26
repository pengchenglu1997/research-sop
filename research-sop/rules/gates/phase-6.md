# Gate: Phase 6 exit (submission)

The rows of this phase exit; `common.md` in this folder says how they are graded and recorded.

- [inspection] venue formatting checklist green against the fetched format authority (the parent publisher's author kit the CFP points to, e.g. AAAI for ICWSM, ACM for CHI/CSCW/FAccT/JCDL; URL + date on file): template version, page or word limit and what counts, anonymization, required statements, reference style (CRITICAL — these are checked mechanically at submission and are never calibrated away)
- [inspection] typographic and stylistic findings graded against the venue's recent published papers, each marked enforced or not-enforced with the count behind it; a finding reported as a violation that several recent accepted papers also commit is itself a finding against the checklist (MAJOR)
- [attestation] anonymization and secrets scan run with `python <plugin>/scripts/scan_submission.py` on the package; output clean or every hit justified, and a file reported UNSCANNED is not clean (CRITICAL)
- [inspection] reproducibility package graded executed, documented-not-executed or environment-unavailable, or its withholding documented (MAJOR)
- [inspection] the uploaded copy is the one whose sha256 is in the build receipt, hosted copies are re-hashed after upload, the package is enumerated against what its README and the paper say it contains (a matching hash proves identity, not adequacy), and every form field is re-read as displayed (CRITICAL)
- [inspection] the citation pass covers every key the manuscript currently cites (the remainder listed is empty) (CRITICAL)
- [inspection] the simulated panel ran on the submitted version before this gate's verdict, and the verdict consumes it (MAJOR; CRITICAL while a meta-review CRITICAL is neither closed nor answered)
- [inspection] the submission form's item of the final checklist done (`is-academic-writer`, Submission package): every field and slot listed in time, each promised material given a slot or an anonymized host (MAJOR)
- [inspection] AI-use disclosure present where the venue requires it (red line 4, `<plugin>/rules/red-lines.md`) (CRITICAL), and worded and placed per venue policy (MAJOR)
- [inspection] contribution ledger reconciled: each row done or listed as not yet, with what it waits on (MAJOR)
- [inspection] the build (the PDF to be uploaded) re-measured against the venue profile with `python <plugin>/scripts/calib_measure.py` and `python <plugin>/scripts/sentence_metrics.py`, against the same column and under the same rules as the Phase 5 row: the profile's column for the running splitter (its header names the splitter), named in the budget's `ceilings.splitter`; a "not comparable" figure is descriptive, never MAJOR; the "uncalibrated" rule as in Phase 5 (`<plugin>/rules/venue-calibration.md`) (MAJOR)
- [inspection] platform data: each quoted post asked, paraphrased so a search does not find it, or left out; small cells suppressed at a recorded threshold; withdrawn posts dropped or the reason they could not be re-checked stated; the data statement says what was released and withheld (`<plugin>/rules/platform-data.md` §3); N/A with no platform data (MAJOR)
- [user-attest] submitted 24 h or more before the deadline (MINOR)
