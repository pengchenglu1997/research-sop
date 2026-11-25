# Gates: what every gate reads

Every gate run reads this file and its own gate file in this folder (`phase-<N>.md`,
`track-d.md`, or the stage gate's file, with any phase file that gate file names), nothing
else of the gate rows.

## 1. Which ruler governs

The three tags and the three severities used in every gate row are defined once, in
`<plugin>/rules/severity-tags.md`. A row marked [advisory] is explained in (2) below.

**Which ruler governs.** (1) A row that checks an SOP item decides how that item is checked
and graded; the SOP's one line is shorter, not more lenient. (2) A row with no SOP item
behind it carries [advisory] and is graded at most MINOR until a retro adopts it into the
SOP, rewrites it or deletes it (retro, when it settles the rows ahead of the SOP); no row
stays [advisory] past two retros. (3) A row wins over a module's own severity clause: the
module says what to do, the row grades it. (4) A project's copied checklist never governs;
it is reconciled against the SOP (`/research-sop:next`, when it reconciles). Every record states the
plugin version (x.y.z).

Results are pass / partial / FAIL / pending / N/A / **not due**, the last for rows whose
phase was never legitimately entered, reported as NOT ENTERED rather than failed.

## 2. Phase exit rows

The analysis freeze is the Phase 4 exit (`phase-4.md`).

These rows expand the SOP's exit criteria into checkable form and include the SOP's mandatory checklist items (the artifact gauntlet, survival rules, freeze audits) that the SOP's one-line exit criteria leave implicit. Where a row and the SOP differ, §1 "Which ruler governs" decides; note the difference in the record so retro can align the SOP.

## 3. Gate record template

Write to `outputs/gates/YYYY-MM-DD_<gate-name>.md`:

```
# Gate: <name>   Date: YYYY-MM-DD   Project: <name>   Phase: <N>
Rulers: plugin <x.y.z, from .claude-plugin/plugin.json>   <mark any row that exists only in the newer ruler>

## Verdict: PASS | PASS WITH CONDITIONS | FAIL | PENDING | NOT ENTERED
<one line: retroactive? dry run? what re-opened the phase, if anything>
<when there is more than one CRITICAL: name the one the others are conditional on>

## External critique (when one arrived that is not an artifact)
<source, date, verbatim claim, how it was adjudicated, and the decision-log line it becomes.
 A verbal critique from an advisor or collaborator has no file to cite, so it belongs here
 rather than being injected as an "added by this gate" row in several phases at once.>

## Carried forward from <previous record>
<rows whose cited artifacts are unchanged; re-checked, not re-inspected>

## Checks
| Check | Tag | Evidence | Result | Severity |
|---|---|---|---|---|
| ... | [inspection] | <audit record> §n, spot-checked against <artifact> | pass | |
| ... | [attestation] | secrets scan over <paths>, <n> files, 0 hits | pass | |
| ... | [attestation, prior session] | outputs/x_audit.md asserts it; artifact not re-read | partial | MAJOR |
| ... | [user-attest] | question asked 2026-09-09; pending | pending | |
| ... (added by this gate) | [inspection] | missing | FAIL | CRITICAL |
| ... | [inspection] | precondition failed upstream | not due | — |
| ... | [user-attest] | asked 2026-09-09, re-asked 2026-09-11, 2 days open | pending | MAJOR |

## Open items, in the order they should be done
<ordered by execution, not by severity; each carries an owner — researcher / assistant /
 external — because a fix list with no owner does not move, and each says whether it is
 worth doing under any outcome or waits on a decision>
- 0. CRITICAL — <the governing item> → fix: <artifacts to produce, where> — owner
- 1. CRITICAL — <item worth doing under either branch> → fix — owner
- n. MAJOR (conditions on the next gate) → fix — owner, date
- MINOR: <item> — owner

## Questions for the user ([user-attest])
1. ... — default D-ATTEST (`<plugin>/rules/decision-rights.md` H6)

## Artifact notes (keyed by file path; read before that file is used again)
<Defects and traps found in a specific artifact during this gate, each keyed by the path it
 concerns, so that the next script to touch that file meets the warning. A finding parked in
 "Also noted" is inert.>
- `path/to/file` — <the trap, and what it breaks>

## Also noted (outside the rows; not graded)
- <stale status file, secrets in tree, no version control, drift found and fixed, ...>

## Hostile-area-chair review (freeze gates)
<run mode and record path of the review, its triage, or "not run: <why>">

## Links
Previous record: <path or none>. Decision log entries bearing on this gate: <dates>.
```

## 4. Row changes

Row changes are logged in `<home>/records/sop-changelog.md`.
