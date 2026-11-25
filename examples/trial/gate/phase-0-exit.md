# Gate: Phase 0 exit   Date: 2026-11-24   Project: svtrust-1 (Short-video use and political trust among young adults, ESS)   Phase: 0
Rulers: plugin 0.14.6

## Verdict: FAIL
Not retroactive, not a dry run. The project entered Phase 0 today and the brief is still DRAFT, so most rows fail because the Phase 0 artifacts have not been produced yet (an instantiation gap, see Retrofit), not because of drift.
Governing CRITICAL: the brief is not frozen. The insight card, the idea audit and the stake test all feed that freeze, and the idea audit currently stands at Hold. The first action, the ESS codebook check for a short-video item, is what decides whether RQ1 survives as worded.

## Checks
| Check | Tag | Evidence | Result | Severity |
|---|---|---|---|---|
| Advisor agrees the RQ is worth pursuing | [user-attest] | project profile §collaborators: none recorded; asked 2026-11-24 | pending | CRITICAL |
| Problem map on file, 3+ candidate questions, reader's words dated in decision log | [inspection] | `outputs/` holds only results_index.md and group_internal_map.md; profile says `problem_map: not yet` | FAIL | MAJOR |
| Brief frozen with RQs, angle, reader, type, ledger, societal stake | [inspection] | RESEARCH_STATUS.md "Research brief (DRAFT, not frozen)"; angle not set, reader not set, ledger row "Not named", stake is a draft awaiting confirmation | FAIL | CRITICAL |
| Contribution spine sketched before outcome data | [inspection] | `spine_sketch`: "Not written" | FAIL | MAJOR |
| Insight card dated before outcome data opened, or seen_data declared | [inspection] | `insight`: "Not written"; `seen_data: not declared` | FAIL | CRITICAL |
| Idea audit with no open CRITICAL and verdict not Hold; stake test's four lines written and passing | [inspection] | Idea audit 2026-11-24: verdict Hold, desk-level, no retrieval, F1 not assessed, stake test not run | FAIL | CRITICAL |
| Venue chain fetched from current CFP | [attestation] | `venue_chain: not chosen`; scan scope: RESEARCH_STATUS.md Overview and profile, 0 venue facts | FAIL | MAJOR |
| Capacity check recorded | [inspection] | `weekly_hours: pending`; capacity "pending" | FAIL | MAJOR |
| Substantiveness test, five boxes | [inspection] | "not run" | FAIL | MAJOR |
| Distillation block at `outputs/distillation-<date>.md`, cited in §distillation_block | [inspection] | `distillation_block: not run`; no file; data_role is a draft, case_reason and gap not written | FAIL | MAJOR |
| Target venue profile exists, built by the full calibration study | [inspection] | no venue chosen; `<home>/venues/` holds only forms.md and seeds.md | FAIL | CRITICAL |
| RQ feasibility: an ESS item measures short-video use (added by this gate) | [inspection] | status file: "unverified"; idea audit F6 MAJOR | FAIL | CRITICAL |

Counts: 5 CRITICAL fails from inspection (brief, insight card, idea audit, venue profile, measure feasibility), 1 CRITICAL pending ([user-attest]), 5 MAJOR fails.

## Open items, in the order they should be done
- 0. CRITICAL (governing) — ESS codebook check for a short-video or platform-specific use item, round by round → fix: write the result into the idea audit F6 line; if no item exists, rewrite RQ1 in the brief. Worth doing under any outcome; all other rows depend on it. — assistant
- 1. CRITICAL — closest-work retrieval and full idea audit incl. stake test → fix: update the Idea audit section in RESEARCH_STATUS.md. — assistant
- 2. CRITICAL — insight card, written before any ESS outcome variable is opened, or declare seen_data → fix: brief `insight` and profile §seen_data. — researcher (seen_data answer), assistant (draft)
- 3. MAJOR — problem map (3+ candidate questions), distillation block, substantiveness test, spine sketch → fix: `outputs/problem-map-<date>.md`, `outputs/distillation-<date>.md`. — assistant
- 4. CRITICAL, depends on a decision — choose the venue, fetch its CFP, run the calibration study → fix: `<home>/venues/<venue>.md`, profile §venue_chain. — researcher chooses the venue
- 5. CRITICAL, depends on a decision — confirm or rewrite the stake and RQs, freeze the brief; advisor sign-off. — researcher
- 6. MAJOR — weekly hours, then capacity check. — researcher
- MINOR: commit RESEARCH_STATUS.md; add the researcher profile §Own papers row for svtrust-1. — researcher

## Retrofit
Not drift: kickoff only produced the draft brief and a desk-level audit. Artifacts to create once: problem map, distillation block, insight card, spine sketch, substantiveness test, capacity record, venue chain and profile.

## Questions for the user ([user-attest])
1. Does an advisor or equivalent agree the RQ is worth pursuing? Who? — default D-ATTEST (decision-rights H6)
2. Have you already opened any ESS outcome (political trust) data for this project? — default: not declared
3. Weekly effective hours on the project? — default: capacity pending
4. Which venue (or 2-3 candidates)? — default: venue-neutral
5. Confirm or rewrite the draft societal stake and RQs. — default: brief stays DRAFT

## Artifact notes
- `RESEARCH_STATUS.md` — not in the repository's HEAD commit (untracked); any state recorded there is not versioned.

## Also noted (outside the rows; not graded)
- `check_status.py`: 2 drifts. The status file is untracked, and no researcher profile §Own papers row exists for key svtrust-1.
- The ESS exposure measure may not exist, which would change RQ1 itself.

## Hostile-area-chair review (freeze gates)
Not run: Phase 0 exit is not a freeze gate.

## Links
Previous record: none. Decision log entries bearing on this gate: 2026-11-24.
