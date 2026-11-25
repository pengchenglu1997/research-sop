# Verdict and integrity gate

Job: The feasibility check, the three verdicts on the scoring side of the flaw ladder, the mechanism-based qualification, and the silent integrity gate run before the verdict is returned.

## 0. Feasibility check

Judge the idea against what the researcher said they have, not against an ideal lab. Check four things: computing, data they can really obtain, skills, and time against the window of `capacity.md`. Rate four named risks as low, medium or high, each with a reason: Compute, Data, Engineering, Timeline. Data that is promised but not yet in hand is not obtained. A high risk must come with a concrete way to lower it. Example: Data is high because a platform may refuse access to deleted posts; request a sample of 500 this week, and keep an archived forum corpus as the fallback.

## 1. The verdict

Issue one of three verdicts; the fourth, Hold, is issued earlier, at the stake test, and
never here (`<plugin>/rules/idea-audit.md` §3, the stake cap).

The flaw side of each verdict is the ladder in `<plugin>/rules/idea-audit.md`
§3 (the one home); the lines below add the scoring side.

- **Strong Accept**: start. At least two dimensions score 8 or more, the flaw ladder gives its Strong Accept line, and capacity is Green.
- **Accept with Revisions**: change the scope first. Some dimensions are weak, the ladder gives its line of that name, or capacity has a problem that can be fixed.
- **Reject and Pivot**: leave this version. Earlier work already does it, capacity cannot be fixed, or the ladder gives one of its Reject lines.

If high scores rest on mechanism arguments, mark the verdict `promising, test first`. Make the settling experiment one of the three listed actions, and say which score it would confirm or overturn.

## 2. Integrity gate

Run this check silently before you write the verdict. Tags are defined in `<plugin>/rules/severity-tags.md`. Settle each inspection item yourself. An attestation stays the user's to verify. Do not print the checklist.

1. **[inspection]** Every score points to the user's own words.
2. **[inspection]** Feasibility is judged on the user's resources: their data access, budget, time and skills. Platform data they cannot obtain do not count.
3. **[inspection]** Every novelty claim cites work or carries the no-retrieval label of `<plugin>/shared/retrieval-tools.md` §1.
4. **[inspection]** Every flaw is concrete enough to act on. "Sampling is weak" fails; "the panel excludes users who deleted their accounts" passes.
5. **[inspection]** The verdict agrees with the scores and the ladder (`<plugin>/rules/idea-audit.md` §3).
6. **[inspection]** A claim that the idea changes its field names the ambition question that supports it.
7. **[attestation]** The window estimate is reasonable for this topic and field.
8. **[attestation]** When the venue fit ran, every venue fact and every closest-work entry carries a URL or
   DOI retrieved this session, the search date is stated, and failed searches are listed as INCONCLUSIVE;
   when it did not run, fit and novelty are labelled "unverified".

If an inspection fails, lower the verdict and mark that section `needs user attention`.
