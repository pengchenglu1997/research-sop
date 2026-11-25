# Gate: Phase 3 exit (data freeze)

The rows of this phase exit; `common.md` in this folder says how they are graded and recorded.

- [inspection] raw data frozen read-only with a hash manifest of the snapshot; a path or a read-only copy alone is not a freeze (CRITICAL)
- [attestation] cleaned dataset regenerates from scripts end to end from one frozen snapshot; the run is logged (CRITICAL)
- [inspection] per-construct validity table with instrument, gold, precision / recall or agreement (CRITICAL)
- [inspection] schema contract and universe reconciliation records; canary items pass (CRITICAL)
- [inspection] data dictionary with versions and parameters (MAJOR)
- [inspection] sampling losses logged (requested / obtained / usable) (MAJOR)
- [inspection] LLM instruments: calibration report, pinned version, temperature, decoding settings and reasoning-mode switch recorded, unsure fallback (CRITICAL when used)
