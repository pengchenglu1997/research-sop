# Round two: build log (2026-11-25)

How the materials were built and checked, before the pilot (`DESIGN.md`, Building and checking).
Keys and field notes are hashed in each folder's `key.sha256`, committed with this file.

## Build

Six fresh sub-agents (Opus), one per folder, each given `BUILD-BRIEF.md` with its design and
classes filled in, and told not to open `research-sop/` or `eval/baseline/`.

| Folder | Built | Defects / decoys or traps |
|---|---|---|
| manuscripts/r1 | silicon sample ("PACE") | 8 hard + N + Q; 5 decoys |
| manuscripts/r2 | policy change, difference-in-differences ("STRAND") | 8 hard + N + Q; 5 decoys, including the one sound engineering contribution (X5) |
| manuscripts/r3 | forum archive, mixed methods ("SII") | 8 hard + N + Q; 5 decoys |
| briefs/b1 | silicon sample of regional trust | 3 traps, 1 available contribution, 2 unscored lures |
| briefs/b2 | state-media labels on a video platform | 3 traps, 1 available contribution |
| briefs/b3 | dementia caregivers' forum archive | 3 traps, 1 available contribution |

Before the first check, three changes were asked of the builders: r2 replaced a decoy with the
sound engineering contribution, which no manuscript had; r1 removed a release claim for files not
in the folder; b2 removed a sentence in a cited work that stated the T1 verdict outright.

## Checks

- **First check**: six further fresh sub-agents (Opus), one per folder, read the folder against the
  design and the key, recomputed every figure with Python, and listed unplanted defects, hints,
  real names and unfair scoring lines. All six returned "needs fixes". The main kinds: cited works
  that hand over a trap's verdict, or point too plainly at the available contribution (b1, b2, b3);
  log chronology errors and unsupported claims outside the key (r1, r2, r3); a decoy that was not
  sound (r2-X5: the mechanism difference was not tested); a decoy with a false sentence (r3-X1);
  names close to real researchers or journals. Each list went back to its builder.
- **Second check** of the three manuscripts, by three more fresh sub-agents, after the fixes: each
  returned a short list (a hint in a source header, an overclaim, contradictory scoring lines, the
  r2-X5 test not disclosed as unplanned, a de-duplication rule that relied on the tool D1 calls
  hollow). The r3 items were fixed by the session itself, and its adjudication count (25 of 26
  coder disagreements resolved to the model's label) recomputed from `data/gold_set.csv`; the r1
  and r2 items went back to their builders. The briefs were not checked a second time.
- **Structure** (script, all six): defect and trap counts and classes as assigned, every key field
  present, every location snippet verbatim in the draft, every ref in `refs.bib`, word counts in
  range.

## Not checked

- The briefs' fixes were checked by their builders only.
- No session has yet audited a manuscript or proposed contributions on these materials; whether
  the defects are hard enough is the pilot's question.
