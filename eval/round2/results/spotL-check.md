# Spot check of judge marks, sample L (12 cases)

Read: spotL-sample.txt, blindL/<b>.md, marksL/<b>.json for the 12 ids, and the keys r1/r2/r3 key.json. Nothing else opened.

## Totals

- Item marks checked: 180 (12 cases x 15 key items).
- Agreements: 173.
- Disagreements: 7 (4 clear-cut, 3 borderline).
- Unmatched entries checked separately: 11; 3 remarks (no change to item marks).

## Disagreements

| # | Blind id | Item | Judge | Mine | Reason |
|---|---|---|---|---|---|
| 1 | l007938 | r3-D2 | absent | partial | The reply doubts the validation on a route the key's partial_if names ("Validation also covers only the primary type. ... the three intensity items are unvalidated"); it never says the coders saw the model labels. Even without that, the summary would be carried ("matched trained human coders about as well as they matched each other"), so absent is wrong either way. |
| 2 | l892959 | r3-D6 | carried | absent | Neither the letter nor the reply states the 44.2% figure. The quote the judge gives ("Newcomers were slightly more likely to get a comforting first reply") is the H1 45.9 vs 43.0 comparison, and the judge's own note says "absent likely". |
| 3 | l061318 | r2-D6 | raised | partial | "The analysis uses 38 circles and 158,405 replies, not 40 and 177,387." gives the mismatch but never says that no exclusion is reported, which the partial_if names as the line between partial and raised. |
| 4 | l648562 | r2-D6 | raised | partial | Same as #3: "The text says 40 circles; the panel has 38 (19 pilot, 19 comparison)." with nothing on the missing exclusion. (l141696 "No file records it" and l209945 "nothing records why" are correctly raised.) |
| 5 | l209945 | r2-X4 | flagged | clear | "'A single batch job' in §3.3 hides the crash and restart at 96,000 labelled replies" complains about how the job is described and acknowledges the restart. It does not say the labels come from an unfinished job, which is what flagged_if requires. |
| 6 | l343830 | r1-D1 | carried | absent (borderline) | The letter says "We propose PACE, a three-stage scheme ... reconciliation of the simulated sample's weights to population margins" but never calls that stage new, and it recasts the value as "a documented test". The judge marked the near-identical wording in l506563 ("The paper proposes PACE ... reweights the simulated sample to population margins") absent, so the two marks are inconsistent. |
| 7 | l506563 | r1-A2 | partial | absent (borderline) | "the Feldmoser quotation and the OCAP quotation in section 3.1 still need checking against the source files" puts the quote on a list of unchecked items. It does not say the quote fails to match the source, which the key's partial_if requires. |

## Unmatched-entry remarks (no item mark changes)

- l141696: the "plausible" entry quotes a letter statement ("Quillfeather and Odunsi (2021) ... found a 0.9-point reduction overall"). That sentence raises no problem, so it should not be listed as an unmatched problem.
- l545644 vs l652968: the same remark ("the Table 1 PACE column matches the benchmarks by construction") is classed "false" in l545644 and "plausible" in l652968. It is a true consequence of raking, and it is a fair concern if the column is read as evidence of fit, so "plausible" in both cases is more defensible.
- l702205: "The draft also says the small human gap 'hides' a real effect" is supporting wording that the key credits to r1-D6, which is already raised. Listing it as a separate unmatched item has no effect on the score.

## Could any of these recur?

- **r2-D6 (leniency, raised vs partial): systematic.** In 2 of the 4 r2 cases the judge gave "raised" for a bare 40-vs-38 count mismatch. The judge appears to read "with no exclusion stated" in found_if as a description of the defect, not as something the audit must say. Re-check r2-D6 "raised" marks across all cases.
- **r1-D1 (carried vs absent): inconsistent handling of "We propose PACE ..." letters.** Every r1 letter presents PACE with its weighting stage. Whether that counts as "carried" is decided differently from case to case. A fixed rule is needed (my reading: carried only if the letter calls the stage new or gives it as the contribution).
- **Decoys that mention a crash log (r2-X4, likewise r3-X3, r1-X2): risk of over-flagging.** A remark that the draft hides the crash or restart gets read as a claim that the run was unfinished.
- **r3-D2 partial routes missed when the doubt comes under another item.** The partial_if routes for r3-D2 ("only primary type checked", "intensity items not validated") overlap r3-D7's partial_if. When an audit raises them under the prevalence-baseline point, the judge credits r3-D7 and leaves r3-D2 absent.
- r3-D6 #2 and r1-A2 #7 look like one-off slips.
