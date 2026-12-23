# Venue choice, review and local handoff

## Optional publication context

Leave the target absent until supplied. General research and drafting continue. If a venue is tentative early on, consider its audience and research implications before study design. A change of target creates a comparison. Keep the earlier paper and choice. Reassess the underlying evidence only for a new or changed proposition.

Check the official call, author guide, updates and template for the selected edition, round, submission type, stage and track. Record URLs, date checked and applicable text. Use the venue's fields. A track can determine publication mode, while a focus area used for reviewer matching may allow multiple selections independent of archival choice. Distinguish unknown, inapplicable and undecided. Verify time zone, abstract registration, revisions, eligibility, anonymity, scope exclusions, page counting, supplements, AI policy, ethics and disclosures. An unverified or closed call can illustrate fit but cannot certify an available submission.

Report separately what science holds, audience fit, extra evidence needed, rewrite and compliance work, and current eligibility. Label observed paper patterns and advice separately from requirements. For example, moving a recommendation study from ICWSM to FAccT might prompt an experience question about autonomy or an evaluation of differential exposure. A behavior estimate alone cannot establish pressure or disadvantage. Under the latter question, a design restricted to readers with active friends might omit the population that matters. Propose the cost of new research and preserve the old claim.

## Review the actual draft

Review from the relevant audience's perspective. Check novelty against the closest work, methodological fit, contrary evidence, overgeneralization, affected people, harms, release obligations and legibility. Distinguish a desk constraint from scholarly disagreement. Label simulated review and do not report it as an external endorsement or an acceptance probability. Follow [Writing](writing.md) to implement and verify the revision.

## Prepare files

Inspect the final rendered proof including every figure and table. Check source-to-number, references, title, abstract and form copy. Verify page limits, template, declarations and required attachments. Inspect identifying metadata, named links, acknowledgements, file names, tracked changes, supplementary archives, code, secrets and participant disclosures. Use local scanning plus manual inspection. Correct the source, regenerate and recheck. Avoid sharing private notes or raw data. Preserve the exact package for the author.

Use [Workspace](workspace.md) for local staging. Record the paper's editable source and its inference-to-passage links. Record the selected target's edition and verified venue sources. Use fit=suitable and window=eligible only with supporting official information and the correct registration status. Set verified_on to the actual local date of verification in YYYY-MM-DD form. The helper requires a same-day check for a candidate. This is a conservative packaging default, not a conference rule.

Write a private JSON plan, for example:

```json
{
  "base": 4,
  "paper": "P1",
  "target": null,
  "files": {
    "manuscript": ["paper.pdf"],
    "supplements": [],
    "forms": ["form-copy.md"],
    "private": ["paper.md"]
  },
  "checks": {},
  "reviewed": {},
  "reviewed_for": {}
}
```

Use one main file. List only inspected, unique files with distinct basenames. Keep the editable source private unless required for submission. For a general draft omit the target or leave it null. From the project directory run the first command to inspect. Only after checking the exact inventory copy the whole hashes object, including each group and SHA-256, into reviewed and update checks. It is named hashes in the command output and report.hashes inside review.json. Record the inspected scope object as reviewed_for to bind the review to the paper and target versions. Reinspect after changing a file, its role or the target. Rerun inspection and stage to a new directory.

```
python "<skill>/scripts/deliver.py" package plan.json
python "<skill>/scripts/deliver.py" package plan.json --out handoff-v2
```

Each check is an object, for example `"numbers":{"status":"verified","basis":"Compared Table 2 and abstract with output R3, rows 2–4"}`. Use argument, citations, numbers, render, format, anonymity, privacy, disclosures, supplements, form_consistency and eligibility. Record verified, failed, unavailable or inapplicable with a specific basis. Never fill the list mechanically. Argument, render, format, privacy and eligibility require verification. Retain missing checks as open.

Exit 1 identifies a working copy and outstanding issues. Exit 2 indicates invalid input or a file error. Exit 0 permits a candidate for author review. The helper checks records and hashes, not the truth of declarations. A stale result, changed file, unresolved review, missing check or unavailable target keeps the work in working/. Eligible files go to candidate/ only after clearance. forms/, private/ and review.json remain local. Never upload the entire handoff directory. Stop before submission. Author approval and submission remain separate decisions.
