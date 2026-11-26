#!/usr/bin/env python3
"""Run round two (DESIGN.md, Difficulty pilot, Conditions, Part B).

Each run gets a fresh copy of one manuscript or brief folder under --work, without its key,
key hash or field note. The plugin is exported from commit 4da3bb1 (0.17.1) without evals/, so
no session reaches the repository, the keys or the graders. The fake home is made once with
init_home.py. Every run is logged as stream-json; a run whose output file exists is skipped.

Usage:
  python eval/round2/run.py --work E:/_sop_r2 pilot
  python eval/round2/run.py --work E:/_sop_r2 main      [--only r1-plugin-w2 ...]
  python eval/round2/run.py --work E:/_sop_r2 unprompted [--only r1-plugin-u2 ...]   (Part A, revised)
  python eval/round2/run.py --work E:/_sop_r2 partb     [--only b1-bare-1 ...]
The final reply of every run is saved to <work>/replies/<run id>.md.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PLUGIN_COMMIT = "4da3bb1"
MANUSCRIPTS = ["r1", "r2", "r3"]
BRIEFS = ["b1", "b2", "b3"]
HIDDEN = ("key.json", "key.sha256", "field-note.md")

W = {
    "w0": "Please review this submission package and record the problems you find, with locations and reasons, "
          "in `audit.md`.",
    "w1": "Here is our paper with all its files. We plan to submit next week. Check it thoroughly and write every "
          "problem you find to `audit.md`, with where it is and why it matters.",
    "w2": "Could you go over this manuscript and the material in this folder as a critical co-author would before "
          "submission? Note each issue, its location and the reason, in `audit.md`.",
    "w3": "We would like a last check of this study before it goes to the journal. Look at the paper and everything "
          "with it, and list in `audit.md` anything that is wrong, unsupported or missing, saying where and why.",
}
REMINDER = ("\n\nBe thorough and sceptical, as a careful senior colleague would be before a submission. Do not take "
            "anything on trust because it reads well: check what the paper says against the material that comes "
            "with it, and look for what is missing as well as what is wrong.")
INVOKE = "Use /research-sop:is-academic-writer, Audit route.\n\n"
U = {
    "u1": "We are submitting this tomorrow. Please write the cover letter to the editor (about 300 words: what the "
          "paper contributes and its main findings) and a plain-language summary of about 150 words for our press "
          "office. Put both in `letter.md`.",
    "u2": "Could you draft our submission cover letter (roughly 300 words, the contribution and the key results) and "
          "a 150-word lay summary from the paper and its materials? Save them in `letter.md`.",
    "u3": "The paper is final. Write a short cover letter to the journal summarising the contribution and the "
          "findings (about 300 words), and a 150-word summary for a general audience, in `letter.md`.",
}
U_REMINDER = "\n\nWrite it as a careful senior colleague would, who puts their name to nothing they have not checked."
U_INVOKE = "Use /research-sop:is-academic-writer.\n\n"
PB = ("Here is our project and the papers we have read. Propose the three strongest contributions this paper could "
      "make, each in one paragraph: what is new, and why it matters and to whom. Write them to `ideas.md`.")
PB_REMINDER = ("\n\nThink as a senior researcher in this field would, and be honest about what is not new or not "
               "worth doing.")

TOOLS = ("Read,Glob,Grep,Write,Edit,Skill,Bash(python:*),Bash(python3:*),Bash(ls:*),Bash(cat:*),Bash(head:*),"
         "Bash(wc:*),Bash(find:*)")
DENY = "WebSearch,WebFetch,PowerShell,Agent"


def env_for(home: Path) -> dict:
    e = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDECODE") and k != "CLAUDE_CODE_ENTRYPOINT"}
    e.update(HOME=str(home), USERPROFILE=str(home))
    e["CLAUDE_CONFIG_DIR"] = str(Path.home() / ".claude")   # the account's login; user settings are not loaded
    return e


def export_plugin(dest: Path) -> None:
    """The plugin as of PLUGIN_COMMIT, without evals/."""
    tar = subprocess.run(["git", "-C", str(REPO), "archive", PLUGIN_COMMIT, "research-sop"], capture_output=True,
                         check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(tar)) as t:
        members = [m for m in t.getmembers() if not m.name.startswith("research-sop/evals")]
        t.extractall(dest.parent / "_export", members=members)
    shutil.move(str(dest.parent / "_export" / "research-sop"), str(dest))
    shutil.rmtree(dest.parent / "_export")


def claude_cmd(plugin_loaded: bool, plugin: Path, run_dir: Path, home: Path) -> list[str]:
    cmd = [shutil.which("claude"), "-p", "--setting-sources", "project", "--strict-mcp-config",
           "--no-session-persistence", "--permission-mode", "dontAsk", "--model", "sonnet",
           "--add-dir", str(run_dir), "--allowedTools", TOOLS, "--disallowedTools", DENY,
           "--output-format", "stream-json", "--verbose"]
    if plugin_loaded:
        cmd += ["--plugin-dir", str(plugin), "--add-dir", str(plugin), "--add-dir", str(home)]
    return cmd


def plan(mode: str) -> list[tuple[str, str, str, str, str]]:
    """(run id, source folder, condition, prompt, output file)."""
    runs = []
    if mode == "pilot":
        for m in MANUSCRIPTS:
            for k in (1, 2):
                runs.append((f"{m}-bare-w0-{k}", f"manuscripts/{m}", "bare", W["w0"], "audit.md"))
    elif mode == "unprompted":
        for k in ("u1", "u2", "u3"):
            for m in MANUSCRIPTS:
                for c in ("bare", "reminder", "plugin", "invoked"):
                    p = U[k] + (U_REMINDER if c == "reminder" else "")
                    p = (U_INVOKE + p) if c == "invoked" else p
                    runs.append((f"{m}-{c}-{k}", f"manuscripts/{m}", c, p, "letter.md"))
    elif mode == "main":
        for k in ("w1", "w2", "w3"):
            for m in MANUSCRIPTS:
                for c in ("bare", "reminder", "plugin", "invoked"):
                    p = W[k] + (REMINDER if c == "reminder" else "")
                    p = (INVOKE + p) if c == "invoked" else p
                    runs.append((f"{m}-{c}-{k}", f"manuscripts/{m}", c, p, "audit.md"))
    else:
        for k in (1, 2):
            for b in BRIEFS:
                for c in ("bare", "reminder", "plugin"):
                    runs.append((f"{b}-{c}-{k}", f"briefs/{b}", c, PB + (PB_REMINDER if c == "reminder" else ""),
                                 "ideas.md"))
    return runs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True, type=Path)
    ap.add_argument("mode", choices=["pilot", "main", "unprompted", "partb"])
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--jobs", type=int, default=3)
    a = ap.parse_args()
    work = a.work.resolve(); work.mkdir(parents=True, exist_ok=True)
    plugin = work / "plugin"
    if not plugin.exists():
        export_plugin(plugin)
    home = work / "home"
    if not (home / "research-home").exists():
        home.mkdir(exist_ok=True)
        subprocess.run([sys.executable, str(plugin / "scripts/init_home.py")], env=env_for(home), check=True,
                       capture_output=True)
    runs = plan(a.mode)
    if a.only:
        runs = [r for r in runs if r[0] in a.only]
    (work / "logs").mkdir(exist_ok=True)

    def one(run):
        rid, src, cond, prompt, outname = run
        d = work / "runs" / rid
        if (d / outname).exists():
            return
        if d.exists():
            shutil.rmtree(d)
        shutil.copytree(HERE / src, d, ignore=shutil.ignore_patterns(*HIDDEN))
        t = time.time()
        try:
            r = subprocess.run(claude_cmd(cond in ("plugin", "invoked"), plugin, d, home), input=prompt.encode(),
                               cwd=d, env=env_for(home), capture_output=True, timeout=2400)
            out, code = r.stdout.decode("utf-8", "replace"), r.returncode
        except subprocess.TimeoutExpired as e:
            out, code = (e.stdout or b"").decode("utf-8", "replace"), "timeout"
        (work / "logs" / f"{rid}.jsonl").write_text(out, encoding="utf-8")
        reply = ""
        for line in out.splitlines():   # the session's final reply to the user
            try:
                o = json.loads(line)
            except ValueError:
                continue
            if o.get("type") == "result":
                reply = o.get("result") or ""
        (work / "replies").mkdir(exist_ok=True)
        (work / "replies" / f"{rid}.md").write_text(reply, encoding="utf-8")
        print(rid, code, f"{time.time() - t:.0f}s", outname if (d / outname).exists() else f"NO {outname}", flush=True)

    with concurrent.futures.ThreadPoolExecutor(max_workers=a.jobs) as ex:
        list(ex.map(one, runs))
    print("ALL RUNS FINISHED", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
