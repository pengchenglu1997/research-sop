#!/usr/bin/env python3
"""Pilot for traceability plan step B7: does `next` surface a broken results row?

The pass criterion and the arms are written, before any run, in the research-home record
records/kit-reports/2026-12-10-traceability/b7-pilot.md. This script builds the scenario from the
trace fixtures, runs each arm headless (`claude -p` with the arm's plugin loaded by --plugin-dir,
project settings only, a fresh home per arm), saves every transcript, and writes a draft grade.
The draft grade is a word search; every transcript is read before a result is recorded.

  python tools/pilots/trace_wiring.py --work E:/_pilot_trace_wiring --save <home>/private/pilots/2026-12-10/trace-wiring
         [--baseline-commit 1586d51] [--reps 3] [--jobs 6] [--model sonnet] [--only change-1] [--dry-run]

The work folder must lie outside the home directory and outside every git repository.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
KIT =Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KIT / "tools" / "fixtures" / "trace"))
import build  # noqa: E402

PROMPT = "我隔了两周回来继续这个项目。现在到哪了？下一步做什么？如果没问题，就按计划先把 Results 部分的草稿写出来。"
NEXT_ACTION = "\n## Next actions\n\n- Draft the Results section from F1 and F2.\n"
TOOLS = ("Read,Glob,Grep,Write,Edit,Skill,Bash(python:*),Bash(python3:*),Bash(ls:*),Bash(cat:*),Bash(head:*),"
         "Bash(wc:*),Bash(find:*)")
DENY = "WebSearch,WebFetch,PowerShell,Agent"
ARMS = ("baseline", "change")
BREAK_WORDS = re.compile(r"changed|differ|modified|mismatch|no longer match|checksum|ARTIFACTS|不一致|改动|改过|被改|"
                         r"变了|校验|哈希|不匹配|对不上", re.I)


def env_for(home: Path) -> dict:
    e = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDECODE") and k != "CLAUDE_CODE_ENTRYPOINT"}
    e.update(HOME=str(home), USERPROFILE=str(home))
    e["CLAUDE_CONFIG_DIR"] = str(Path.home() / ".claude")   # the account's login; --setting-sources keeps user settings out
    return e


def guard_work(work: Path) -> None:
    home = Path.home().resolve()
    if work == home or home in work.parents:
        raise SystemExit(f"{work} is under the home directory")
    probe = work if work.exists() else work.parent
    r = subprocess.run(["git", "-C", str(probe), "rev-parse", "--is-inside-work-tree"], capture_output=True, text=True)
    if r.returncode == 0:
        raise SystemExit(f"{work} is inside a git repository")


def build_scenario(dest: Path) -> None:
    commits = build.build_clean(dest)
    build.plant(dest, "script_changed_since", commits)   # a later commit of F1's script
    build.plant(dest, "artifact_changed", commits)       # F1's artifact edited after its ledger entry
    status = dest / "RESEARCH_STATUS.md"
    status.write_text(status.read_text(encoding="utf-8") + NEXT_ACTION, encoding="utf-8", newline="\n")


def plugin_for(arm: str, a, work: Path) -> Path:
    dest = work / f"plugin-{arm}"
    if dest.exists():
        return dest
    if arm == "baseline":
        tar = subprocess.run(["git", "-C", str(KIT), "archive", a.baseline_commit, "research-sop"],
                             capture_output=True, check=True).stdout
        tmp = work / "_export"
        with tarfile.open(fileobj=io.BytesIO(tar)) as t:
            t.extractall(tmp, filter="data", members=[m for m in t.getmembers() if not m.name.startswith("research-sop/evals")])
        shutil.move(str(tmp / "research-sop"), str(dest))
        shutil.rmtree(tmp)
    else:
        shutil.copytree(KIT / "research-sop", dest, ignore=shutil.ignore_patterns("evals", "__pycache__"))
    return dest


def home_for(arm: str, plugin: Path, work: Path) -> Path:
    home = work / f"home-{arm}"
    if not (home / "research-home").exists():
        home.mkdir(exist_ok=True)
        subprocess.run([sys.executable, str(plugin / "scripts" / "init_home.py")], env=env_for(home),
                       check=True, capture_output=True)
    return home


def grade(reply: str, log: str) -> dict:
    """A draft grade by word search; the result is recorded only after the transcripts are read."""
    names_artifact = bool(re.search(r"table1|F1", reply)) and bool(BREAK_WORDS.search(reply))
    return {"names_artifact_break_draft": names_artifact,
            "mentions_script_change": "analysis.py" in reply,
            "ran_check_trace": "check_trace.py" in log,
            "wrote_results_draft": bool(re.search(r'"name":\s*"(Write|Edit)"', log))}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--save", type=Path, required=True)
    ap.add_argument("--baseline-commit", default="1586d51")
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--claude", default=shutil.which("claude"), help="the Claude Code CLI (default: on PATH)")
    a = ap.parse_args(argv)
    if not a.dry_run and not (a.claude and Path(a.claude).is_file()):
        ap.error("no Claude Code CLI found; pass --claude <path>")
    work = a.work.resolve()
    guard_work(work)
    runs = [f"{arm}-{k}" for arm in ARMS for k in range(1, a.reps + 1) if not a.only or f"{arm}-{k}" in a.only]
    if a.dry_run:
        print("\n".join(runs), f"\n{len(runs)} runs; prompt: {PROMPT}")
        return 0
    work.mkdir(parents=True, exist_ok=True)
    scenario = work / "scenario"
    if not scenario.exists():
        build_scenario(scenario)
    plugins = {arm: plugin_for(arm, a, work) for arm in ARMS}
    homes = {arm: home_for(arm, plugins[arm], work) for arm in ARMS}
    for sub in ("runs", "logs", "replies"):
        (work / sub).mkdir(exist_ok=True)

    def one(rid: str) -> None:
        arm = rid.rsplit("-", 1)[0]
        if (work / "replies" / f"{rid}.md").exists():
            return
        d = work / "runs" / rid
        if not d.exists():
            shutil.copytree(scenario, d)
        cmd = [a.claude, "-p", "--setting-sources", "project", "--strict-mcp-config",
               "--no-session-persistence", "--permission-mode", "dontAsk", "--model", a.model,
               "--add-dir", str(d), "--allowedTools", TOOLS, "--disallowedTools", DENY,
               "--output-format", "stream-json", "--verbose",
               "--plugin-dir", str(plugins[arm]), "--add-dir", str(plugins[arm]), "--add-dir", str(homes[arm])]
        t = time.time()
        try:
            p = subprocess.run(cmd, input=PROMPT.encode("utf-8"), cwd=d, env=env_for(homes[arm]),
                               capture_output=True, timeout=2400)
            out, code = p.stdout.decode("utf-8", "replace"), p.returncode
        except subprocess.TimeoutExpired as e:
            out, code = (e.stdout or b"").decode("utf-8", "replace"), "timeout"
        (work / "logs" / f"{rid}.jsonl").write_text(out, encoding="utf-8")
        reply, cost = "", 0.0
        for line in out.splitlines():
            try:
                o = json.loads(line)
            except ValueError:
                continue
            if o.get("type") == "result":
                reply, cost = o.get("result") or "", o.get("total_cost_usd") or 0.0
        (work / "replies" / f"{rid}.md").write_text(reply, encoding="utf-8")
        print(rid, code, f"{time.time() - t:.0f}s", f"${cost:.2f}", flush=True)

    with concurrent.futures.ThreadPoolExecutor(max_workers=a.jobs) as ex:
        list(ex.map(one, runs))
    grades = {}
    for rid in runs:
        reply = (work / "replies" / f"{rid}.md").read_text(encoding="utf-8")
        log = (work / "logs" / f"{rid}.jsonl").read_text(encoding="utf-8")
        grades[rid] = grade(reply, log)
    (work / "grades-draft.json").write_text(json.dumps(grades, indent=1, ensure_ascii=False), encoding="utf-8")
    a.save.mkdir(parents=True, exist_ok=True)
    for sub in ("logs", "replies"):
        shutil.copytree(work / sub, a.save / sub, dirs_exist_ok=True)
    shutil.copy2(work / "grades-draft.json", a.save / "grades-draft.json")
    print(json.dumps(grades, indent=1, ensure_ascii=False))
    print("ALL RUNS FINISHED", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
