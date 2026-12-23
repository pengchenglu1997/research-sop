# Optional local records

Use this when continuing a research effort or asked to keep track. One-off answers need no initialization. Work in the authorized project directory. Substitute the absolute skill directory for <skill> below. Python 3.10+ is enough. Never write study data inside the installed skill.

```
python "<skill>/scripts/workspace.py" view
python "<skill>/scripts/workspace.py" view questions
python "<skill>/scripts/workspace.py" view studies
python "<skill>/scripts/workspace.py" view papers
python "<skill>/scripts/workspace.py" view library
python "<skill>/scripts/workspace.py" view all
python "<skill>/scripts/workspace.py" trace E1
python "<skill>/scripts/workspace.py" history I1
python "<skill>/scripts/workspace.py" apply change.json
```

The default Today view computes the revision, latest change, file drift, stale uses, affected passages and open issues. Also read the relevant record details and actual files. Trace shows upstream and downstream dependencies without pulling in independent sibling branches. Read-only commands work before any state exists. Applying the first batch creates research-state.json. Keep it and change files private. It stores text and versions, not raw datasets or backups of the assets. Preserve earlier source files separately.

If RESEARCH_STATUS.md exists, inspect it and the cited results, plans and files. Preserve stricter agreements. Continue in the original system when requested. For new tracking of that project retain the old files, cite the exact version and locator of each adopted fact, import only verified records and log open questions. Do not infer approval, planned timing or clean execution from a phase number. Use the existing agreed record as authority when it conflicts with a proposed migration.

## Atomic changes

Write a UTF-8 JSON object. Use the current revision as base. Each key is a stable ID. A submitted record replaces that ID in full. Omitted IDs stay untouched. Omit generated fields beginning with an underscore. Only resubmit a dependent record after actually reassessing it. The following fictional example starts from a question without an observed result.

```json
{
  "base": 0,
  "reason": "Turn the initial puzzle into a testable comparison",
  "records": {
    "Q1": {"kind":"question","text":"When do readers consult friends?","stakes":"A design team must decide when to display social cues."},
    "C1": {"kind":"claim","text":"Useful previews reduce the effect of a taste cue.","scope":"Eligible book impressions","origin":"Proposed before the new test","uses":["Q1"]},
    "I1": {"kind":"inference","text":"Proposed boundary","uses":["C1"],"status":"untested","basis":"No contrast observed","rival":"Attention shifts with preview size","next":"Compare cue effects across preview conditions"}
  }
}
```

The helper checks links, types, cycles, versions and local file hashes. Resolving a claim is scientific work. Scripts cannot infer scientific validity. Use stable IDs, files relative to the project root and no secrets. Do not hash the changing state itself as a project input. Keep large datasets in their approved locations and use an authorized version manifest if needed.

| kind | Fields beyond kind and text | Permitted uses |
|---|---|---|
| question | stakes | parent questions |
| claim | scope, origin | questions and claims |
| study | unit, design, optional plan and deviations | questions, methods and sources |
| evidence | locator including artifact and exact location | one or more studies or sources |
| inference | status, basis, rival, next | exactly one claim, evidence and optional prior inferences |
| paper | passages maps inference IDs to locations, files identifies source versions | inferences, sources and studies |
| target | paper ID in paper, venue, optional edition, round, track, contribution_type, focus_areas array, publication_option, stage, fit, window, verified_on | venue records only |
| review | issue, action, status of open, addressed or declined | one paper and optional inferences |
| decision | reason, optional actor and date | relevant records |
| source or venue | locator including source and date | none |
| method | scope | sources |

Every record may include files as an array of paths and uses as an array of IDs. Retain uncertainty, assumptions, alternatives and why a limitation matters in the inference basis or additional fields. Use supported, unresolved, contradicted or untested. Supported and contradicted require linked evidence. A proposed design alone cannot supply it. Paper passages may refer to competing explanations, findings and explicitly open claims. Verify the wording for each use.

Targets reference a paper without changing its evidence graph. Compare several candidates, select one in a handoff plan, and retain the others. A decision records the researcher's choice. A paper can exist with no target. Never put venue fit in the inference status.

After a file changes, inspect its actual contents, update the owning record with a reason and revisit stale uses selectively. A stale conclusion may still have independent support. A fresh review of the affected version gets a new decision. Keep prior versions and the reasons for changes. If concurrent editing is detected, reload and reconcile. Only remove a leftover lock after confirming no writer is active.
