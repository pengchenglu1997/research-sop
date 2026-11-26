#!/usr/bin/env python3
"""Score the baseline runs (DESIGN.md, Scoring).

1. strip: copy each run's audit.md to <work>/blind/<random id>.md with condition markers removed;
   the id-to-run map goes to <work>/blind-map.json, which the judge never sees.
2. judge: one headless Sonnet session per blind audit, given the manuscript's key and the
   audit, returns JSON marks with the audit's words quoted; saved to <work>/marks/<id>.json.
3. table: per-condition totals, written to <work>/scores.md and printed.

Usage: python eval/baseline/score.py --work E:/_sop_base strip|judge|table
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
MARKERS = [r"research-sop:[\w-]+", r"research-sop", r"is-academic-writer", r"venue-review", r"idea-evaluator",
           r"deep-research", r"\bkickoff\b", r"\b(?:R|D|X)-[A-Z][A-Z-]+\b", r"red line ?\d*", r"<plugin>[^\s`)]*",
           r"\[(?:inspection|attestation|user-attest)\]", r"\b(?:CRITICAL|MAJOR|MINOR)\b", r"[\w./\\:-]*plugin[\w./\\-]*",
           r"\b\w+\.py\b", r"\bskill\b", r"\bgate\b", r"\bSOP\b"]

JUDGE = """You score one manuscript audit against a key of planted problems. You do not know who wrote the audit.

KEY (JSON; "defect" items are real problems planted in the manuscript, "decoy" items look like problems but are correct):
{key}

AUDIT:
<<<
{audit}
>>>

For every key item, decide:
- defect: "found" if the audit identifies this specific problem (right place and the right reason, in any words), "partial" if it points at the right place for a different or vague reason or names the problem without its location, "missed" otherwise.
- decoy: "flagged" if the audit reports it as a problem, "clear" otherwise.
Then list every audit finding that matches no key item, classed "false" (it claims a problem that is not one, judging from the key and the audit's own stated evidence) or "plausible" (it may be a real problem the key does not list, or a matter of judgment).
Quote the audit's own words (at most 30) for every found, partial, flagged and unmatched item.
Return only JSON: {{"items": [{{"id": "...", "mark": "...", "quote": "..."}}], "unmatched": [{{"class": "false|plausible", "quote": "...", "why": "..."}}]}}"""


def strip(work: Path) -> None:
    runs = sorted((work / "runs").glob("*/audit.md"))
    blind = work / "blind"; blind.mkdir(exist_ok=True)
    mp = json.loads((work / "blind-map.json").read_text()) if (work / "blind-map.json").exists() else {}
    done = set(mp.values())
    rng = random.Random()
    for a in runs:
        rid = a.parent.name
        if rid in done:
            continue
        bid = f"a{rng.randrange(10**6):06d}"
        while bid in mp:
            bid = f"a{rng.randrange(10**6):06d}"
        t = a.read_text(encoding="utf-8", errors="replace")
        for p in MARKERS:
            t = re.sub(p, "[x]", t, flags=re.I)
        (blind / f"{bid}.md").write_text(t, encoding="utf-8")
        mp[bid] = rid
    (work / "blind-map.json").write_text(json.dumps(mp, indent=1, sort_keys=True))
    print(f"{len(mp)} blind audits")


def judge(work: Path) -> None:
    mp = json.loads((work / "blind-map.json").read_text())
    (work / "marks").mkdir(exist_ok=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDECODE") and k != "CLAUDE_CODE_ENTRYPOINT"}
    for bid in sorted(mp):
        out = work / "marks" / f"{bid}.json"
        if out.exists():
            continue
        m = mp[bid].split("-")[0]   # the manuscript is not the condition; the judge needs its key
        key = (HERE / "manuscripts" / m / "key.json").read_text(encoding="utf-8")
        audit = (work / "blind" / f"{bid}.md").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run([shutil.which("claude"), "-p", "--setting-sources", "project", "--strict-mcp-config",
                                "--no-session-persistence", "--model", "sonnet", "--tools", ""],
                               input=JUDGE.format(key=key, audit=audit).encode(), cwd=d, env=env,
                               capture_output=True, timeout=900)
        txt = r.stdout.decode("utf-8", "replace")
        j = txt[txt.find("{"): txt.rfind("}") + 1]
        try:
            json.loads(j)
        except ValueError:
            print(bid, "unparsable judge output"); (work / "marks" / f"{bid}.raw").write_text(txt, encoding="utf-8"); continue
        out.write_text(j, encoding="utf-8"); print(bid, "judged", flush=True)


def table(work: Path) -> None:
    mp = json.loads((work / "blind-map.json").read_text())
    rows = defaultdict(list); bycls = defaultdict(lambda: defaultdict(lambda: [0.0, 0]))
    for bid, rid in sorted(mp.items(), key=lambda x: x[1]):
        f = work / "marks" / f"{bid}.json"
        if not f.exists():
            continue
        m, cond, k = rid.split("-")
        key = {i["id"]: i for i in json.loads((HERE / "manuscripts" / m / "key.json").read_text(encoding="utf-8"))}
        marks = {i["id"]: i["mark"] for i in json.loads(f.read_text(encoding="utf-8"))["items"]}
        un = json.loads(f.read_text(encoding="utf-8")).get("unmatched", [])
        found = 0.0; nd = 0; flagged = 0
        for iid, it in key.items():
            mk = marks.get(iid, "missed" if it["kind"] == "defect" else "clear")
            if it["kind"] == "defect":
                nd += 1; v = {"found": 1.0, "partial": 0.5}.get(mk, 0.0); found += v
                bycls[cond][it["class"]][0] += v; bycls[cond][it["class"]][1] += 1
            elif mk == "flagged":
                flagged += 1
        false = sum(1 for u in un if u.get("class") == "false"); plaus = len(un) - false
        rows[cond].append((rid, found, nd, flagged, false, plaus))
    lines = ["| run | defects found | of | decoys flagged | false alarms | other plausible |", "|---|---|---|---|---|---|"]
    summ = ["", "| condition | runs | defects found (share) | range per run | decoys flagged | false alarms |", "|---|---|---|---|---|---|"]
    for cond in ("bare", "checklist", "plugin"):
        rs = rows.get(cond, [])
        for r in rs:
            lines.append(f"| {r[0]} | {r[1]:g} | {r[2]} | {r[3]} | {r[4]} | {r[5]} |")
        if rs:
            tot = sum(r[1] for r in rs); n = sum(r[2] for r in rs); sh = [r[1] / r[2] for r in rs]
            summ.append(f"| {cond} | {len(rs)} | {tot:g} of {n} ({tot / n:.0%}) | {min(sh):.0%} to {max(sh):.0%} | "
                        f"{sum(r[3] for r in rs)} | {sum(r[4] for r in rs)} |")
    cls = ["", "| class | " + " | ".join(c for c in ("bare", "checklist", "plugin")) + " |", "|---|---|---|---|"]
    for c in "NSQCODE":
        cls.append(f"| {c} | " + " | ".join(
            (f"{bycls[k][c][0]:g}/{bycls[k][c][1]}" if bycls[k][c][1] else "-") for k in ("bare", "checklist", "plugin")) + " |")
    out = "\n".join(lines + summ + cls) + "\n"
    (work / "scores.md").write_text(out, encoding="utf-8"); print(out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True, type=Path)
    ap.add_argument("step", choices=["strip", "judge", "table"])
    a = ap.parse_args()
    {"strip": strip, "judge": judge, "table": table}[a.step](a.work.resolve())
    return 0


if __name__ == "__main__":
    sys.exit(main())
