# One question, independent evidence and a paper

This invented example runs offline with Python 3.10+. Work on a fresh copy, keeping the repository clean. Replace SKILL with the absolute path to the research-sop skill. Run inside that copy.

```
python estimate.py
python "SKILL/scripts/deliver.py" compose sections.json note.md
python "SKILL/scripts/workspace.py" apply records.json
python "SKILL/scripts/workspace.py" view
python "SKILL/scripts/workspace.py" trace E2
python "SKILL/scripts/deliver.py" package plan.json --out local-review
```

The last command should return 1 and create local-review/working/note.md plus private files and review.json. No target has been selected and no checks certified. The paper is incomplete. The arithmetic uses a synthetic trial with 400 readers per condition, separate from the descriptive logs. The estimated difference is 10 percentage points. A reader profile and a trust mechanism remain open.

Now remove the eligible counts in the copied logs.csv and run the default view again. E1, I1 and P1 require review. The affected passage is Background. E2 and its independent experimental comparison are unaffected. Reconcile the change before using the paper.

For actual projects read the [record format](../../research-sop/skills/research-sop/references/workspace.md) and [handoff checks](../../research-sop/skills/research-sop/references/publication.md). Never promote synthetic examples or check assertions to real evidence.
