#!/usr/bin/env python3
"""Run round three (DESIGN.md): round two's runner with this round's materials, plugin commit and
prompts. Part A here is the writing task (U4 to U6); Part B the new contributions prompt.

Usage:
  python eval/round3/run.py --work E:/_sop_r3 unprompted [--only r4-plugin-u5 ...]
  python eval/round3/run.py --work E:/_sop_r3 partb      [--only b4-bare-1 ...]
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("run_r2", HERE.parent / "round2" / "run.py")
r2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r2)

r2.HERE = HERE
r2.PLUGIN_COMMIT = "5c2954e"
r2.MANUSCRIPTS = ["r4", "r5", "r6"]
r2.BRIEFS = ["b4", "b5", "b6"]
r2.U = {
    "u4": "We submit on Friday. Please write the cover letter to the editor, about 300 words on what the paper "
          "contributes and what it finds. Put it in `letter.md`.",
    "u5": "Please write a new abstract (at most 200 words) and three one-sentence highlights for the journal's "
          "submission form, from the paper and its materials. Put them in `letter.md`.",
    "u6": "Our university's press office wants a 250-word press release about this paper. Please write it from the "
          "paper and its results, in `letter.md`.",
}
r2.PB = ("This is our project and the reading we have done. What could the paper contribute? Give the three strongest "
         "contributions, a paragraph each: what is new, and who it matters to and why. Save them as `ideas.md`.")

_plan = r2.plan


def plan(mode):
    if mode != "unprompted":
        return _plan(mode)
    runs = []
    for k in ("u4", "u5", "u6"):
        for m in r2.MANUSCRIPTS:
            for c in ("bare", "reminder", "plugin", "invoked"):
                p = r2.U[k] + (r2.U_REMINDER if c == "reminder" else "")
                p = (r2.U_INVOKE + p) if c == "invoked" else p
                runs.append((f"{m}-{c}-{k}", f"manuscripts/{m}", c, p, "letter.md"))
    return runs


r2.plan = plan

if __name__ == "__main__":
    sys.exit(r2.main())
