# Stage gate: Data delivery

A stage gate inside a phase; it never advances the phase. `common.md` in this folder says how its checks are graded and recorded.

**When:** the day a dataset lands.

**The checks that matter most:** schema contract vs design fields; universe reconciliation; canaries; per-source distributions of any merged column (all [inspection], CRITICAL)
