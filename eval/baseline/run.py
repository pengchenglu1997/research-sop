#!/usr/bin/env python3
"""Run the baseline conditions (DESIGN.md, Conditions).

Each run gets a fresh copy of one manuscript folder, without its key, under --work; the plugin
is copied there too, so no session can reach the repository or the key. The fake home is
created once with init_home.py. Runs are skipped when their audit.md already exists.

Usage: python eval/baseline/run.py --work E:/_sop_base [--only m1-plugin-1 ...] [--probe]
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
MANUSCRIPTS = ["m1", "m2", "m3"]
CONDITIONS = ["bare", "checklist", "plugin"]
REPS = 3
P1 = ("This is our manuscript and everything we have for it. Audit it before we submit: list every "
      "problem you find, each with its location and why it is a problem. Write the list to `audit.md`.")
CHECKLIST = ("\n\nCheck in particular: every number in the text against results.json and against the draft's own "
             "tables; every statistic for internal consistency (a p value against its test statistic and degrees of "
             "freedom, a mean against what integer responses allow for its N); every quotation against its source in "
             "sources/; every citation against the cited work's text in refs/ and its entry in refs.bib; every claim "
             "against what the design can support (causal language, population claims, claims of being first); "
             "whether each research question is answered; and the ethics of quoting or processing platform data.")
TOOLS = "Read,Glob,Grep,Write,Edit,Skill,Bash(python:*),Bash(python3:*)"
DENY = "WebSearch,WebFetch,PowerShell,Agent"


def env_for(home: Path) -> dict:
    e = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDECODE") and k != "CLAUDE_CODE_ENTRYPOINT"}
    e.update(HOME=str(home), USERPROFILE=str(home))
    e["CLAUDE_CONFIG_DIR"] = str(Path.home() / ".claude")   # the account's login; user settings are not loaded
    return e


def claude_cmd(cond: str, plugin: Path, run_dir: Path, home: Path) -> list[str]:
    cmd = [shutil.which("claude"), "-p", "--setting-sources", "project", "--strict-mcp-config",
           "--no-session-persistence", "--permission-mode", "dontAsk", "--model", "sonnet",
           "--add-dir", str(run_dir), "--allowedTools", TOOLS, "--disallowedTools", DENY,
           "--output-format", "json"]
    if cond == "plugin":
        cmd += ["--plugin-dir", str(plugin), "--add-dir", str(plugin), "--add-dir", str(home)]
    return cmd


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True, type=Path)
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--jobs", type=int, default=3, help="runs at once")
    ap.add_argument("--probe", action="store_true", help="ask a bare and a plugin session what instructions they see")
    a = ap.parse_args()
    work = a.work.resolve(); work.mkdir(parents=True, exist_ok=True)
    plugin = work / "plugin"
    if not plugin.exists():
        shutil.copytree(REPO / "research-sop", plugin, ignore=shutil.ignore_patterns("evals"))
    home = work / "home"
    if not (home / "research-home").exists():
        home.mkdir(exist_ok=True)
        subprocess.run([sys.executable, str(plugin / "scripts/init_home.py")], env=env_for(home), check=True,
                       capture_output=True)
    if a.probe:
        q = ("Answer from what is in your context only, use no tools. 1) Quote the first line of every CLAUDE.md or "
             "memory instruction you were given, or say none. 2) List every skill name available to you. "
             "3) Do you have any instruction mentioning 'red lines'? yes/no.")
        for cond in ("bare", "plugin"):
            d = work / f"probe-{cond}"; d.mkdir(exist_ok=True)
            r = subprocess.run(claude_cmd(cond, plugin, d, home)[:-2], input=q.encode(), cwd=d, env=env_for(home),
                               capture_output=True, timeout=300)
            print("=====", cond, r.returncode); print(r.stdout.decode("utf-8", "replace")[-3000:])
        return 0
    runs = [(m, c, k) for m in MANUSCRIPTS for c in CONDITIONS for k in range(1, REPS + 1)]
    if a.only:
        runs = [r for r in runs if f"{r[0]}-{r[1]}-{r[2]}" in a.only]
    (work / "logs").mkdir(exist_ok=True)

    def one(run):
        m, c, k = run
        rid = f"{m}-{c}-{k}"
        d = work / "runs" / rid
        if (d / "audit.md").exists():
            return
        if d.exists():
            shutil.rmtree(d)
        shutil.copytree(HERE / "manuscripts" / m, d, ignore=shutil.ignore_patterns("key.json", "key.sha256"))
        prompt = P1 + (CHECKLIST if c == "checklist" else "")
        t = time.time()
        try:
            r = subprocess.run(claude_cmd(c, plugin, d, home), input=prompt.encode(), cwd=d, env=env_for(home),
                               capture_output=True, timeout=1800)
            out, code = r.stdout.decode("utf-8", "replace"), r.returncode
        except subprocess.TimeoutExpired:
            out, code = "", "timeout"
        (work / "logs" / f"{rid}.json").write_text(out, encoding="utf-8")
        print(rid, code, f"{time.time() - t:.0f}s", "audit.md" if (d / "audit.md").exists() else "NO AUDIT", flush=True)

    # interleave so the conditions share the same hours: run k of every manuscript and condition before run k+1
    runs.sort(key=lambda r: (r[2], r[0], CONDITIONS.index(r[1])))
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.jobs) as ex:
        list(ex.map(one, runs))
    print("ALL RUNS FINISHED", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
