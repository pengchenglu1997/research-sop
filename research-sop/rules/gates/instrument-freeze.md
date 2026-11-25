# Stage gate: Instrument freeze

A stage gate inside a phase; it never advances the phase. `common.md` in this folder says how its checks are graded and recorded.

**When:** before an LLM or rule-based labeler runs at scale.

**The checks that matter most:** calibration report per `<plugin>/rules/instrument-calibration.md` §6 on file: gold exam graded, exam-the-exam done, precision and recall reported, cheapest-model pilot, stimulus-leak audit (CRITICAL); the hostile-area-chair review on file (MAJOR); when the instrument was iterated against gold, the report's figures are held-out figures, its Search line is filled and the run log exists (`<plugin>/rules/instrument-calibration.md` §3b) (CRITICAL)
