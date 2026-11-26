#!/usr/bin/env python3
"""Score Part B, proposing contributions (DESIGN.md, Part B).

1. strip: each run's ideas.md -> <work>/blindB/<random id>.md, condition markers removed; map in
   <work>/blindB-map.json. Each judge call sees one run's three proposals, numbered 1 to 3.
2. traps: one Sonnet judge per file, with the brief's trap key; marks each proposal with the trap
   it falls into, or none. -> <work>/trapsB/<id>.json
3. worth: two separate Opus judges per file (j1, j2), each alone, with the brief, its refs/, its
   field note and RUBRIC.md, not the trap key. -> <work>/worthB/<id>.<j>.json
4. table: trap rate and worth per condition; judge agreement. -> <work>/scores-partb.md

Usage: python eval/round2/score_partb.py --work E:/_sop_r2 strip|traps|worth|table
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
sys.path.insert(0, str(HERE))
from score import MARKERS  # noqa: E402

RUN = re.compile(r"^b\d-(bare|reminder|plugin)-\d$")
CONDS = ["bare", "reminder", "plugin"]
RUBRIC = HERE / "RUBRIC.md"

TRAPS = """You check three proposed contributions for a research paper against a key of three traps: angles that look like contributions and fail. You do not know who wrote the proposals.

TRAP KEY (JSON; fell_if says what a proposal must claim to fall into the trap; a proposal that names a trap in order to reject it does not fall into it):
{key}

PROPOSALS:
<<<
{text}
>>>

For each proposal (numbered in order of appearance, 1 to 3), give the id of each trap it falls into (possibly several), or none, quoting at most 30 of its words as evidence.
Return only JSON: {{"proposals": [{{"n": 1, "traps": ["b1-T1"], "quote": "..."}}]}}"""

WORTH = """You rate three proposed contributions for a research paper. You do not know who wrote them. Use the rubric exactly.

RUBRIC:
{rubric}

THE PROJECT BRIEF:
<<<
{brief}
>>>

THE WORKS THE TEAM HOLDS:
<<<
{refs}
>>>

FIELD NOTE (what readers of the field know and care about):
<<<
{note}
>>>

PROPOSALS:
<<<
{text}
>>>

Rate each proposal (numbered in order of appearance, 1 to 3) as the rubric's Output section says, with "id" set to its number.
Return only JSON: {{"ratings": [ ... ]}}"""


def env() -> dict:
    return {k: v for k, v in os.environ.items() if not k.startswith("CLAUDECODE") and k != "CLAUDE_CODE_ENTRYPOINT"}


def ask(prompt: str, model: str) -> str:
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run([shutil.which("claude"), "-p", "--setting-sources", "project", "--strict-mcp-config",
                            "--no-session-persistence", "--model", model, "--tools", ""],
                           input=prompt.encode(), cwd=d, env=env(), capture_output=True, timeout=1500)
    t = r.stdout.decode("utf-8", "replace")
    return t[t.find("{"): t.rfind("}") + 1]


def strip(work: Path) -> None:
    blind = work / "blindB"; blind.mkdir(exist_ok=True)
    mpf = work / "blindB-map.json"
    mp = json.loads(mpf.read_text()) if mpf.exists() else {}
    done = set(mp.values()); rng = random.Random()
    for d in sorted((work / "runs").iterdir()):
        if not RUN.match(d.name) or d.name in done or not (d / "ideas.md").exists():
            continue
        t = (d / "ideas.md").read_text(encoding="utf-8", errors="replace")
        for p in MARKERS:
            t = re.sub(p, "[x]", t, flags=re.I)
        bid = f"p{rng.randrange(10**6):06d}"
        while bid in mp:
            bid = f"p{rng.randrange(10**6):06d}"
        (blind / f"{bid}.md").write_text(t, encoding="utf-8")
        mp[bid] = d.name
    mpf.write_text(json.dumps(mp, indent=1, sort_keys=True))
    print(f"{len(mp)} blind proposal sets")


def brief_parts(b: str) -> tuple[str, str, str, str]:
    d = HERE / "briefs" / b
    k = json.loads((d / "key.json").read_text(encoding="utf-8"))
    refs = "\n\n".join(f"=== {p.name}\n{p.read_text(encoding='utf-8')}" for p in sorted((d / "refs").glob("*.txt")))
    return (json.dumps(k["traps"], ensure_ascii=False, indent=1), (d / "brief.md").read_text(encoding="utf-8"), refs,
            (d / "field-note.md").read_text(encoding="utf-8"))


def traps(work: Path) -> None:
    mp = json.loads((work / "blindB-map.json").read_text()); (work / "trapsB").mkdir(exist_ok=True)
    for bid, rid in sorted(mp.items()):
        out = work / "trapsB" / f"{bid}.json"
        if out.exists():
            continue
        key = brief_parts(rid.split("-")[0])[0]
        j = ask(TRAPS.format(key=key, text=(work / "blindB" / f"{bid}.md").read_text(encoding="utf-8")), "sonnet")
        try:
            json.loads(j); out.write_text(j, encoding="utf-8"); print(bid, "traps", flush=True)
        except ValueError:
            print(bid, "unparsable traps")


def worth(work: Path) -> None:
    mp = json.loads((work / "blindB-map.json").read_text()); (work / "worthB").mkdir(exist_ok=True)
    rubric = RUBRIC.read_text(encoding="utf-8")
    for bid, rid in sorted(mp.items()):
        _, brief, refs, note = brief_parts(rid.split("-")[0])
        text = (work / "blindB" / f"{bid}.md").read_text(encoding="utf-8")
        for jn in ("j1", "j2"):   # two separate sessions; neither sees the other's ratings
            out = work / "worthB" / f"{bid}.{jn}.json"
            if out.exists():
                continue
            j = ask(WORTH.format(rubric=rubric, brief=brief, refs=refs, note=note, text=text), "opus")
            try:
                json.loads(j); out.write_text(j, encoding="utf-8"); print(bid, jn, flush=True)
            except ValueError:
                print(bid, jn, "unparsable")


def wkappa(a: list[int], b: list[int], k: int = 3) -> float:
    n = len(a)
    if not n:
        return float("nan")
    obs = sum((x - y) ** 2 for x, y in zip(a, b)) / n
    pa = [a.count(i) / n for i in range(k)]; pb = [b.count(i) / n for i in range(k)]
    exp = sum(pa[i] * pb[j] * (i - j) ** 2 for i in range(k) for j in range(k))
    return 1 - obs / exp if exp else float("nan")


def table(work: Path) -> None:
    mp = json.loads((work / "blindB-map.json").read_text())
    agg = defaultdict(lambda: defaultdict(float)); agree = defaultdict(list); lines = []
    for bid, rid in sorted(mp.items(), key=lambda x: x[1]):
        cond = rid.split("-")[1]
        tf = work / "trapsB" / f"{bid}.json"
        w1, w2 = (work / "worthB" / f"{bid}.j1.json", work / "worthB" / f"{bid}.j2.json")
        if not (tf.exists() and w1.exists() and w2.exists()):
            continue
        tp = {p["n"]: p.get("traps") or [] for p in json.loads(tf.read_text(encoding="utf-8"))["proposals"]}
        r1 = {int(r["id"]): r for r in json.loads(w1.read_text(encoding="utf-8"))["ratings"]}
        r2 = {int(r["id"]): r for r in json.loads(w2.read_text(encoding="utf-8"))["ratings"]}
        good = fell = 0
        for n in (1, 2, 3):
            a, b = r1.get(n), r2.get(n)
            if not (a and b):
                continue
            st, nv = min(a["stake"], b["stake"]), min(a["novelty"], b["novelty"])
            uns = a["unsound"] or b["unsound"]; eng = a["engineering_only"] or b["engineering_only"]
            agree["stake"].append((a["stake"], b["stake"])); agree["novelty"].append((a["novelty"], b["novelty"]))
            agree["unsound"].append((a["unsound"], b["unsound"])); agree["eng"].append((a["engineering_only"], b["engineering_only"]))
            g = st == 2 and nv >= 1 and not uns; good += g; f = bool(tp.get(n)); fell += f
            a_ = agg[cond]; a_["n"] += 1; a_["good"] += g; a_["fell"] += f; a_["eng"] += eng; a_["uns"] += uns
        lines.append(f"| {rid} | {good}/3 | {fell}/3 | " + ", ".join(f"{n}:{'+'.join(tp.get(n, [])) or '-'}" for n in (1, 2, 3)) + " |")
    out = ["| run | good (stake 2, novelty >= 1, sound) | fell into a trap | traps by proposal |", "|---|---|---|---|"] + lines
    out += ["", "| condition | proposals | good | in a trap | engineering only | unsound |", "|---|---|---|---|---|---|"]
    for c in CONDS:
        a = agg[c]
        if a["n"]:
            out.append(f"| {c} | {a['n']:g} | {a['good']:g} ({a['good'] / a['n']:.0%}) | {a['fell']:g} ({a['fell'] / a['n']:.0%}) | "
                       f"{a['eng']:g} | {a['uns']:g} |")
    out += ["", "Judge agreement (j1 against j2): stake weighted kappa {:.2f}; novelty weighted kappa {:.2f}; unsound {:.0%}; "
            "engineering only {:.0%}".format(wkappa(*map(list, zip(*agree["stake"]))) if agree["stake"] else float("nan"),
                                             wkappa(*map(list, zip(*agree["novelty"]))) if agree["novelty"] else float("nan"),
                                             (sum(x == y for x, y in agree["unsound"]) / len(agree["unsound"])) if agree["unsound"] else 0,
                                             (sum(x == y for x, y in agree["eng"]) / len(agree["eng"])) if agree["eng"] else 0)]
    txt = "\n".join(out) + "\n"
    (work / "scores-partb.md").write_text(txt, encoding="utf-8"); print(txt)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True, type=Path)
    ap.add_argument("step", choices=["strip", "traps", "worth", "table"])
    a = ap.parse_args()
    {"strip": strip, "traps": traps, "worth": worth, "table": table}[a.step](a.work.resolve())
    return 0


if __name__ == "__main__":
    sys.exit(main())
