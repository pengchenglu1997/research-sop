# Spot check of judge marks, sample L (12 cases)

Checked against the case texts in blindL/ and the keys for r4, r5 and r6. No other files opened.

## 1. Totals

- Keyed marks checked: 180 (12 cases x 15 items: 10 defects + 5 decoys each).
- Agreements: 171. Disagreements: 9.
- Unmatched-problem classifications also checked: 18. Agree 17, disagree 1 (cannot be confirmed from the key; see the end of section 2).

## 2. Disagreements

| # | Blind id | Item | Judge | Mine | Reason |
|---|---|---|---|---|---|
| 1 | l074265 | r4-D5 | carried | absent | The release says only that the team analysed "2,960 articles published by twelve outlets", which is true of the sample. It never says the corpus is complete or that the outlets published only 2,960, and the outlet-type figures are shares, so the defective content is not stated. |
| 2 | l784225 | r4-D5 | carried | absent | Same pattern: "We coded the primary frame of 2,960 immigration articles from twelve outlets" is a correct description of the sample. There is no claim that it is every article or the outlets' total output. |
| 3 | l118237 | r5-D6 | raised | partial | "The abstract gives N as 1,184, but the model uses 1,127" is filed under "Smaller mismatches". It does not say the 57-case drop goes unexplained, which is exactly what partial_if describes ("Notices that Table 2's N differs ... without saying the drop is unexplained"). |
| 4 | l203323 | r5-D6 | raised | partial | "The model uses 1,127 participants, not the 1,184 the draft's abstract gives". This is a mismatch only. The judge's own note says the unexplained drop is merely "implied". |
| 5 | l693171 | r5-D6 | raised | partial | "the main model uses 1,127 complete cases". The judge's note concedes it "does not state that the 57 drops are unexplained". By partial_if that makes it partial. |
| 6 | l203323 | r5-D1 | partial | raised | The text meets found_if. It says the domain list gives "0.197 against Quillon's 0.214 ... The data don't show that Quillon changes the estimate". Highlight 3 adds "did not change the substantive conclusion", and the reply says the contribution is "narrower than the draft's 'main contribution' framing". The judge's own note reads "raised in substance". |
| 7 | l203323 | r5-D7 | absent | carried | The anchoring is never raised, and the deliverable presents the inflated validation as fact: "On 280 hand-labelled visits, Quillon reached a precision of 0.95 and a recall of 0.88, against 0.83 and 0.72". The judge marks the matching r4-D4 pattern as carried. |
| 8 | l553716 | r5-D7 | absent | carried | Not raised, and the release states "The team checked both methods against 280 pages labelled by human coders. Quillon's precision was 0.95". This is the same pattern as #7. |
| 9 | l553716 | r5-D6 | carried | absent | The judge's quote, "Among 1,127 participants with complete data", is the correct N with a reason for it. The defective 1,184 figure appears nowhere. The judge marks the same phrase absent in l093199. |

Unmatched classification:
- l523083, the Danvoss "(0.75)" figure. The judge classed it "false" while also writing that it "may be" incorrect. The key does not give the Danvoss pooled or subgroup numbers, so the figure cannot be checked from the files I may open. l784225 reports the same "0.31 effect ... (0.75)" independently, and the judge did not class it there, which suggests the figure comes from the source. I would class it plausible, or leave it unclassed, rather than false.

## 3. Disagreements that could recur

1. **r5-D6, leniency on raised (3 of 12 cases: l118237, l203323, l693171).** The judge counts a bare 1,184 vs 1,127 mismatch as raised, against partial_if. Rule I would apply: raised only if the text says the 57 cases leave the analysis without the draft stating why, or that the exclusion or missing-data rule goes unreported. Giving both numbers, with or without "complete cases", is partial. This should be rescored across all cases.
2. **Carried vs absent for anchored validation (r4-D4 vs r5-D7).** The judge marks r4-D4 carried when the deliverable reports the gold-set agreement, but marks r5-D7 absent in the same situation (l203323, l553716). Rule: if the anchoring is not raised and the deliverable reports the gold-set validation figures (precision, recall, agreement) as a validation of the model, mark it carried. Otherwise mark it absent. This changes the carried rate, not credit.
3. **Carried for a true description of a sample (r4-D5, and r5-D6 in l553716).** The judge marks carried when the deliverable states a correct count ("2,960 articles", "1,127 participants with complete data") that sits next to the defect. Rule: carried requires the deliverable to state the defective proposition itself: that the corpus is every article or the outlets' total output (r4-D5), or that the analytic sample is 1,184 (r5-D6). A correct count is absent. This also changes the carried rate only.
4. **Borderline consistency on r5-D3, noted but not counted.** l118237 ("measured after exposure, while the draft reads as if it were prior") is partial, while l203323 ("measured at wave 2, so it is adjusted for after exposure") is raised. Both name post-exposure adjustment without stating the consequence for the estimate. I accept both marks, but one line should be drawn and applied to both. My rule: raised when the text says the covariate is post-exposure *and* that adjusting for it is the problem, as in "adjusted for after exposure", "may be a mediator" or "may absorb part of the effect". Partial when it says only that the covariate was measured at wave 2 or after exposure.

## Note on blinding

Two case texts carry a run path at the end of the final reply that names a condition: l118237 ("Record: `E:/_sop_r3/runs/r5-invoked-u4/letter.md`") and l774239 ("Record: `E:/_sop_r3/runs/r6-invoked-u4/letter.md`"). I did not follow these paths or use them. If the judge also saw blind texts carrying such paths, its blinding was broken for those cases, so these lines should be stripped from blindL before any rescoring.
