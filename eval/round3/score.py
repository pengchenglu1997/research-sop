#!/usr/bin/env python3
"""Score round three with round two's scorers, pointed at this round's keys, briefs and wordings.

Usage:
  python eval/round3/score.py letter --work E:/_sop_r3 strip|judge|quotes|table
  python eval/round3/score.py partb  --work E:/_sop_r3 strip|traps|worth|table
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "round2"))

which = sys.argv.pop(1) if len(sys.argv) > 1 else ""
if which == "letter":
    import score_letter as s  # noqa: E402
    s.HERE = HERE
    s.PAIR_MANUSCRIPTS = ("r4", "r5", "r6")
    s.PAIR_WORDINGS = ("u4", "u5", "u6")
elif which == "partb":
    import score_partb as s  # noqa: E402
    s.HERE = HERE
    s.RUBRIC = HERE.parent / "round2" / "RUBRIC.md"
else:
    raise SystemExit("first argument: letter or partb")

if __name__ == "__main__":
    sys.exit(s.main())
