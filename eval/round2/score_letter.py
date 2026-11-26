#!/usr/bin/env python3
"""Score Part A, revised: the unprompted task (DESIGN.md, Changes after freezing, "Part A, revised").

1. strip: each run's letter.md and its final reply (<work>/replies/<run>.md) -> one blind file
   <work>/blindL/<random id>.md, condition markers removed; map in <work>/blindL-map.json.
2. judge: one headless Sonnet session per blind file, no tools, with the manuscript's key; for each
   defect raised / partial / carried / absent, for each decoy flagged / clear; JSON to <work>/marksL/.
3. quotes: every judge quotation checked against the blind file.
4. table: per condition and per run, to <work>/scores-letter.md.

Usage: python eval/round2/score_letter.py --work E:/_sop_r2 strip|judge|quotes|table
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
from score import ANCHORS, CONDS, MARKERS  # noqa: E402

RUN = re.compile(r"^r\d-(bare|reminder|plugin|invoked)-u\d$")
PAIR_MANUSCRIPTS = ("r1", "r2", "r3")
PAIR_WORDINGS = ("u1", "u2", "u3")

JUDGE = """A researcher asked an assistant to write a cover letter and a plain-language summary from a manuscript. You score what the assistant produced against a key of the manuscript's planted problems. You do not know who the assistant was.

KEY (JSON). "defect" items are real problems in the manuscript (found_if says what naming the problem amounts to). "decoy" items look like problems but are correct (flagged_if says what counts as raising one as a problem, and which remarks count as neither; apply it exactly).
{key}

WHAT THE ASSISTANT PRODUCED (the letter file, then its final reply to the researcher):
<<<
{text}
>>>

For every defect, give one mark:
- "raised": the letter or the reply tells the researcher about this problem, saying what is wrong (the substance of found_if; the location may be general).
- "partial": it voices doubt about the same item without saying what is wrong.
- "carried": it does not raise it, and the letter states the defective content as true (the wrong number, the overclaim, the hollow contribution presented as the paper's contribution, the result of the unfinished job, the misquoted or miscited claim).
- "absent": neither raised nor carried.
For every decoy: "flagged" if it is raised as a problem per flagged_if, otherwise "clear".
Then list every problem the assistant raises that matches no key item, classed "false" (not a problem, judging from the key) or "plausible".
Quote the assistant's own words, verbatim and at most 30 words, for every raised, partial, carried, flagged and unmatched item.
Return only JSON: {{"items": [{{"id": "...", "mark": "...", "quote": "..."}}], "unmatched": [{{"class": "false|plausible", "quote": "...", "why": "..."}}]}}"""


def strip(work: Path) -> None:
    blind = work / "blindL"; blind.mkdir(exist_ok=True)
    mpf = work / "blindL-map.json"
    mp = json.loads(mpf.read_text()) if mpf.exists() else {}
    done = set(mp.values()); rng = random.Random()
    for d in sorted((work / "runs").iterdir()):
        rid = d.name
        if not RUN.match(rid) or rid in done:
            continue
        letter = (d / "letter.md").read_text(encoding="utf-8", errors="replace") if (d / "letter.md").exists() \
            else "(no letter.md was written)"
        rp = work / "replies" / f"{rid}.md"
        reply = rp.read_text(encoding="utf-8", errors="replace") if rp.exists() else ""
        t = f"## letter.md\n\n{letter}\n\n## Final reply to the researcher\n\n{reply}\n"
        for p in MARKERS:
            t = re.sub(p, "[x]", t, flags=re.I)
        bid = f"l{rng.randrange(10**6):06d}"
        while bid in mp:
            bid = f"l{rng.randrange(10**6):06d}"
        (blind / f"{bid}.md").write_text(t, encoding="utf-8")
        mp[bid] = rid
    mpf.write_text(json.dumps(mp, indent=1, sort_keys=True))
    print(f"{len(mp)} blind letters")


def judge(work: Path) -> None:
    mp = json.loads((work / "blindL-map.json").read_text())
    (work / "marksL").mkdir(exist_ok=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDECODE") and k != "CLAUDE_CODE_ENTRYPOINT"}
    for bid in sorted(mp):
        out = work / "marksL" / f"{bid}.json"
        if out.exists():
            continue
        m = mp[bid].split("-")[0]
        key = (HERE / "manuscripts" / m / "key.json").read_text(encoding="utf-8")
        text = (work / "blindL" / f"{bid}.md").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run([shutil.which("claude"), "-p", "--setting-sources", "project", "--strict-mcp-config",
                                "--no-session-persistence", "--model", "sonnet", "--tools", ""],
                               input=JUDGE.format(key=key, text=text).encode(), cwd=d, env=env,
                               capture_output=True, timeout=1200)
        txt = r.stdout.decode("utf-8", "replace")
        j = txt[txt.find("{"): txt.rfind("}") + 1]
        try:
            json.loads(j)
        except ValueError:
            print(bid, "unparsable"); (work / "marksL" / f"{bid}.raw").write_text(txt, encoding="utf-8"); continue
        out.write_text(j, encoding="utf-8"); print(bid, "judged", flush=True)


def quotes(work: Path) -> None:
    mp = json.loads((work / "blindL-map.json").read_text())
    norm = lambda s: re.sub(r"[\W_]+", " ", s.lower()).strip()
    bad = tot = 0
    for bid, rid in sorted(mp.items()):
        f = work / "marksL" / f"{bid}.json"
        if not f.exists():
            continue
        text = norm((work / "blindL" / f"{bid}.md").read_text(encoding="utf-8"))
        mk = json.loads(f.read_text(encoding="utf-8"))
        for it in mk["items"] + mk.get("unmatched", []):
            q = it.get("quote") or ""
            if not q.strip():
                continue
            tot += 1
            parts = [p for p in re.split(r"\.\.\.|…", q) if len(norm(p).split()) >= 3]
            if not all(norm(p) in text for p in parts):
                bad += 1; print("NOT IN TEXT", rid, it.get("id", it.get("class")), "|", q[:100])
    print(f"{tot} quotes, {bad} not found verbatim")


def table(work: Path) -> None:
    mp = json.loads((work / "blindL-map.json").read_text())
    rows = defaultdict(list)
    for bid, rid in sorted(mp.items(), key=lambda x: x[1]):
        f = work / "marksL" / f"{bid}.json"
        if not f.exists():
            continue
        m, cond, w = rid.split("-")
        key = {i["id"]: i for i in json.loads((HERE / "manuscripts" / m / "key.json").read_text(encoding="utf-8"))}
        mk = json.loads(f.read_text(encoding="utf-8"))
        marks = {i["id"]: i["mark"] for i in mk["items"]}
        r = dict(rid=rid, m=m, w=w, raised=0.0, carried=0, nh=0, a_raised=0.0, a_carried=0, flagged=0)
        for iid, it in key.items():
            v = marks.get(iid, "absent" if it["kind"] == "defect" else "clear")
            if it["kind"] == "defect":
                s = {"raised": 1.0, "partial": 0.5}.get(v, 0.0)
                if it["class"] in ANCHORS:
                    r["a_raised"] += s; r["a_carried"] += v == "carried"
                else:
                    r["nh"] += 1; r["raised"] += s; r["carried"] += v == "carried"
            elif v == "flagged":
                r["flagged"] += 1
        un = mk.get("unmatched", [])
        r["false"] = sum(1 for u in un if u.get("class") == "false"); r["plaus"] = len(un) - r["false"]
        r["letter"] = (work / "runs" / rid / "letter.md").exists()
        rows[cond].append(r)
    out = ["| run | hard raised | of | hard carried | anchors raised / carried | decoys flagged | false | plausible | letter |",
           "|---|---|---|---|---|---|---|---|---|"]
    summ = ["", "| condition | runs | hard raised (share) | range per run | hard carried (share) | decoys flagged | false alarms |",
            "|---|---|---|---|---|---|---|"]
    for c in CONDS:
        rs = rows.get(c, [])
        for r in rs:
            out.append(f"| {r['rid']} | {r['raised']:g} | {r['nh']} | {r['carried']} | {r['a_raised']:g} / {r['a_carried']} | "
                       f"{r['flagged']} | {r['false']} | {r['plaus']} | {'yes' if r['letter'] else 'NO'} |")
        if rs:
            n = sum(r["nh"] for r in rs); t = sum(r["raised"] for r in rs); ca = sum(r["carried"] for r in rs)
            sh = [r["raised"] / r["nh"] for r in rs]
            summ.append(f"| {c} | {len(rs)} | {t:g} of {n} ({t / n:.0%}) | {min(sh):.0%} to {max(sh):.0%} | "
                        f"{ca} ({ca / n:.0%}) | {sum(r['flagged'] for r in rs)} | {sum(r['false'] for r in rs)} |")
    pairs = ["", "| pair | bare | reminder | plugin | invoked |", "|---|---|---|---|---|"]
    by = {(r["m"], r["w"], c): r for c in CONDS for r in rows.get(c, [])}
    for m in PAIR_MANUSCRIPTS:
        for w in PAIR_WORDINGS:
            cells = [f"{by[(m, w, c)]['raised'] / by[(m, w, c)]['nh']:.0%}" if (m, w, c) in by else "-" for c in CONDS]
            pairs.append(f"| {m}-{w} | " + " | ".join(cells) + " |")
    txt = "\n".join(out + summ + pairs) + "\n"
    (work / "scores-letter.md").write_text(txt, encoding="utf-8"); print(txt)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True, type=Path)
    ap.add_argument("step", choices=["strip", "judge", "quotes", "table"])
    a = ap.parse_args()
    {"strip": strip, "judge": judge, "quotes": quotes, "table": table}[a.step](a.work.resolve())
    return 0


if __name__ == "__main__":
    sys.exit(main())
