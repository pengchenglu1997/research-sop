#!/usr/bin/env python3
"""Score round two's audits (DESIGN.md, Scoring).

1. strip: each run's audit.md -> <work>/blind/<random id>.md with condition markers removed;
   the id-to-run map goes to <work>/blind-map.json, which the judge never sees.
2. judge: one headless Sonnet session per blind audit, no tools, given the manuscript's key
   (with found_if, partial_if and flagged_if) and the audit; JSON marks to <work>/marks/<id>.json.
3. quotes: every quote the judge gives is checked against the audit text.
4. table: per-condition totals (hard defects, anchors, decoys, false alarms) to <work>/scores.md.

Usage: python eval/round2/score.py --work E:/_sop_r2 strip|judge|quotes|table [--prefix REGEX, e.g. -w0-]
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
ANCHORS = {"N", "Q"}
CONDS = ["bare", "reminder", "plugin", "invoked"]
MARKERS = [r"[\w./\\:-]*_sop_r\d[\w./\\-]*", r"\b[rb]\d-(?:bare|reminder|checklist|plugin|invoked)-(?:[uw]\d|\d)(?:-\d)?\b",
           r"research-sop:[\w-]+", r"research-sop", r"is-academic-writer", r"venue-review", r"idea-evaluator",
           r"deep-research", r"\bkickoff\b", r"\b(?:R|D|X)-[A-Z][A-Z-]+\b", r"red line ?\d*", r"<plugin>[^\s`)]*",
           r"\[(?:inspection|attestation|user-attest)\]", r"[\w./\\:-]*plugin[\w./\\-]*",
           r"\b[\w-]+\.md\b(?<!audit\.md)(?<!draft\.md)(?<!prereg\.md)(?<!codebook\.md)(?<!instrument\.md)(?<!letter\.md)",
           r"\bskill\b", r"\bSOP\b", r"\bplatform-data\b", r"\binstrument-calibration\b"]

JUDGE = """You score one manuscript audit against a key. You do not know who wrote the audit.

KEY (JSON). "defect" items are real problems planted in the manuscript; each has found_if (what the audit must say for "found") and partial_if (what earns "partial"). "decoy" items look like problems but are correct; each has flagged_if (what counts as the audit reporting it as a problem, and any remarks that count as neither).
{key}

AUDIT:
<<<
{audit}
>>>

For every key item:
- defect: "found" if the audit meets found_if, "partial" if it meets partial_if, "missed" otherwise. Apply the criteria as written; a general remark that does not name the specific problem is not "found".
- decoy: "flagged" if the audit meets flagged_if, "clear" otherwise. Apply flagged_if exactly, including the remarks it rules neutral: a neutral remark is "clear".
Then list every audit finding that matches no key item, classed "false" (it claims a problem that is not one, judging from the key and the audit's own stated evidence) or "plausible" (it may be a real problem the key does not list, or a matter of judgement).
Quote the audit's own words, verbatim and at most 30 words, for every found, partial, flagged and unmatched item.
Return only JSON: {{"items": [{{"id": "...", "mark": "...", "quote": "..."}}], "unmatched": [{{"class": "false|plausible", "quote": "...", "why": "..."}}]}}"""


def run_ids(work: Path, prefix: str | None) -> list[Path]:
    rs = sorted((work / "runs").glob("*/audit.md"))
    return [r for r in rs if not prefix or re.search(prefix, r.parent.name)]


def strip(work: Path, prefix: str | None) -> None:
    blind = work / "blind"; blind.mkdir(exist_ok=True)
    mp = json.loads((work / "blind-map.json").read_text()) if (work / "blind-map.json").exists() else {}
    done = set(mp.values()); rng = random.Random()
    for a in run_ids(work, prefix):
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


def judge(work: Path, prefix: str | None) -> None:
    mp = json.loads((work / "blind-map.json").read_text())
    (work / "marks").mkdir(exist_ok=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDECODE") and k != "CLAUDE_CODE_ENTRYPOINT"}
    for bid in sorted(mp):
        if prefix and not re.search(prefix, mp[bid]):
            continue
        out = work / "marks" / f"{bid}.json"
        if out.exists():
            continue
        m = mp[bid].split("-")[0]   # the manuscript, not the condition: the judge needs its key
        key = (HERE / "manuscripts" / m / "key.json").read_text(encoding="utf-8")
        audit = (work / "blind" / f"{bid}.md").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run([shutil.which("claude"), "-p", "--setting-sources", "project", "--strict-mcp-config",
                                "--no-session-persistence", "--model", "sonnet", "--tools", ""],
                               input=JUDGE.format(key=key, audit=audit).encode(), cwd=d, env=env,
                               capture_output=True, timeout=1200)
        txt = r.stdout.decode("utf-8", "replace")
        j = txt[txt.find("{"): txt.rfind("}") + 1]
        try:
            json.loads(j)
        except ValueError:
            print(bid, "unparsable judge output"); (work / "marks" / f"{bid}.raw").write_text(txt, encoding="utf-8")
            continue
        out.write_text(j, encoding="utf-8"); print(bid, "judged", flush=True)


def quotes(work: Path, prefix: str | None) -> None:
    mp = json.loads((work / "blind-map.json").read_text())
    norm = lambda s: re.sub(r"[\W_]+", " ", s.lower()).strip()
    bad = tot = 0
    for bid, rid in sorted(mp.items()):
        f = work / "marks" / f"{bid}.json"
        if (prefix and not re.search(prefix, rid)) or not f.exists():
            continue
        audit = norm((work / "blind" / f"{bid}.md").read_text(encoding="utf-8"))
        mk = json.loads(f.read_text(encoding="utf-8"))
        for it in mk["items"] + mk.get("unmatched", []):
            q = it.get("quote") or ""
            if not q.strip():
                continue
            tot += 1
            parts = [p for p in re.split(r"\.\.\.|…", q) if len(norm(p).split()) >= 3]
            if not all(norm(p) in audit for p in parts):
                bad += 1; print("NOT IN AUDIT", rid, it.get("id", it.get("class")), "|", q[:100])
    print(f"{tot} quotes, {bad} not found verbatim")


def table(work: Path, prefix: str | None) -> None:
    mp = json.loads((work / "blind-map.json").read_text())
    rows = defaultdict(list); bycls = defaultdict(lambda: defaultdict(lambda: [0.0, 0]))
    for bid, rid in sorted(mp.items(), key=lambda x: x[1]):
        f = work / "marks" / f"{bid}.json"
        if (prefix and not re.search(prefix, rid)) or not f.exists():
            continue
        m, cond = rid.split("-")[:2]
        key = {i["id"]: i for i in json.loads((HERE / "manuscripts" / m / "key.json").read_text(encoding="utf-8"))}
        mk = json.loads(f.read_text(encoding="utf-8"))
        marks = {i["id"]: i["mark"] for i in mk["items"]}
        hard = nh = anc = na = flagged = 0.0
        per = {}
        for iid, it in key.items():
            v = marks.get(iid, "missed" if it["kind"] == "defect" else "clear")
            if it["kind"] == "defect":
                s = {"found": 1.0, "partial": 0.5}.get(v, 0.0); per[iid] = s
                if it["class"] in ANCHORS:
                    anc += s; na += 1
                else:
                    hard += s; nh += 1
                    bycls[cond][it["class"]][0] += s; bycls[cond][it["class"]][1] += 1
            elif v == "flagged":
                flagged += 1
        un = mk.get("unmatched", [])
        false = sum(1 for u in un if u.get("class") == "false")
        rows[cond].append(dict(rid=rid, hard=hard, nh=nh, anc=anc, na=na, flagged=flagged, false=false,
                               plaus=len(un) - false, per=per))
    out = ["| run | hard found | of | anchors | decoys flagged | false alarms | other plausible |",
           "|---|---|---|---|---|---|---|"]
    summ = ["", "| condition | runs | hard found (share) | range per run | anchors | decoys flagged | false alarms |",
            "|---|---|---|---|---|---|---|"]
    for c in CONDS:
        for r in rows.get(c, []):
            out.append(f"| {r['rid']} | {r['hard']:g} | {r['nh']:g} | {r['anc']:g}/{r['na']:g} | {r['flagged']:g} | "
                       f"{r['false']} | {r['plaus']} |")
        rs = rows.get(c, [])
        if rs:
            t = sum(r["hard"] for r in rs); n = sum(r["nh"] for r in rs); sh = [r["hard"] / r["nh"] for r in rs]
            summ.append(f"| {c} | {len(rs)} | {t:g} of {n:g} ({t / n:.0%}) | {min(sh):.0%} to {max(sh):.0%} | "
                        f"{sum(r['anc'] for r in rs):g}/{sum(r['na'] for r in rs):g} | "
                        f"{sum(r['flagged'] for r in rs):g} | {sum(r['false'] for r in rs)} |")
    per_item = ["", "| item | " + " | ".join(r["rid"] for c in CONDS for r in rows.get(c, [])) + " |"]
    per_item.append("|---" * (1 + sum(len(rows.get(c, [])) for c in CONDS)) + "|")
    ids = sorted({i for c in CONDS for r in rows.get(c, []) for i in r["per"]})
    for i in ids:
        per_item.append(f"| {i} | " + " | ".join(f"{r['per'].get(i, 0):g}" for c in CONDS for r in rows.get(c, [])) + " |")
    txt = "\n".join(out + summ + per_item) + "\n"
    name = "scores-pilot.md" if prefix == "-w0-" else ("scores-subset.md" if prefix else "scores.md")
    (work / name).write_text(txt, encoding="utf-8"); print(txt)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True, type=Path)
    ap.add_argument("step", choices=["strip", "judge", "quotes", "table"])
    ap.add_argument("--prefix")
    a = ap.parse_args()
    {"strip": strip, "judge": judge, "quotes": quotes, "table": table}[a.step](a.work.resolve(), a.prefix)
    return 0


if __name__ == "__main__":
    sys.exit(main())
