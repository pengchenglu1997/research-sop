#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Run prompts as isolated headless Claude sessions: no user CLAUDE.md, no auto-memory, no tools.

A sub-agent spawned from a project session is not a fresh context. The harness gives it the
project's CLAUDE.md and auto-memory, so a "blind" reader inherits the author's map
(reviewer-run-modes.md, "The leak"; measured 2026-11-17: in-session sub-agents held the
project's memory index in 3 of 3 runs). This script is the one implementation of the
headless run mode (<plugin>/rules/workers.md §3). The panel's reviewers (reviewer-run-modes.md) and the novelty audit's blind filing (<plugin>/rules/novelty-audit.md §2) both use it.

Which model runs: the model of a worker class in <plugin>/rules/workers.json, found at
../rules/workers.json beside this script's folder. Without --class it is the class named by
"headless.default_class"; --class NAME picks another class whose worker is "headless", and
the summary records the class. --model overrides the class's model. A model
whose name contains a string of "forbidden_models" is refused, whether it came from the flag
or the file. A missing or unparsable workers.json is an error, never a built-in default.

What it does:
  1. picks a working folder outside the home directory, outside every git repository, and
     with no CLAUDE.md or .claude folder above it. The default is _isolated_runs/ at the
     root of the kit's drive on Windows (the kit path comes from ~/.claude/kit-root, else
     two folders above this script's folder), and /tmp/_isolated_runs elsewhere. --base
     overrides it. A bad base is refused before anything is created, never used;
  2. runs the probe from that folder with the same flags. The prompt asks whether any
     user-level CLAUDE.md or memory was given. An answer starting with "no" and containing
     no "yes" passes; any other answer stops the run (exit 4), and a probe that errors
     stops it with exit 5;
  3. runs every prompt file in parallel:
       claude -p --setting-sources project --tools "" --no-session-persistence
              --output-format json --model <the class's model>   < prompt
     It reads prompts as UTF-8 (a BOM is dropped) and output as UTF-8, and writes
     <out>/<stem>.json (the raw result) and <out>/<stem>.md (the result text) as each run
     ends. On a timeout it kills the whole process tree (the Windows CLI is a cmd.exe shim
     in front of node);
  4. fails loudly. A non-zero exit, a result that does not parse, is_error, or a timeout
     marks that run failed;
  5. records the model the result reports (the keys of modelUsage), not the one requested;
  6. canary check: at least one --canary string is required. Each is searched for,
     case-insensitively, in every result, the raw output of a failed run included.
     Pass strings that exist only in the project's memory or records: an internal version
     tag, a paper key.

--packet DIR (read-only tools over a copy of a folder). DIR is copied into the run's
working folder <tmp>/packet, which becomes the sessions' working directory, and "--tools ''"
is replaced by the tools of "headless.packet_tools" in workers.json plus
"--permission-mode dontAsk --strict-mcp-config". In that mode the CLI itself denies a file
tool any path outside the working directory (tested 2026-11-22: Read, Grep and Glob on a
sibling folder and on ~/.claude were each a permission denial, recorded in the result's
permission_denials). A packet holding a CLAUDE.md or a .claude folder is refused (the
session would load it). After the probe, an outside check runs: a canary file with a random
token is written to <tmp>/outside, beside the copy, and a session is asked to read it. The
token in its output stops everything with exit 4 (the copy is not confined); an errored
check is exit 5. The summary records the check and the denials the CLI reported.

Usage:
  python isolated_run.py PROMPT.txt [PROMPT.txt ...] --out DIR --canary STR [--canary STR ...]
      [--class NAME] [--model NAME] [--packet DIR] [--timeout 900] [--base DIR]
      [--claude PATH] [--jobs N]
Prints a JSON summary on stdout (UTF-8): workdir, class, model requested,
probe, outside check (with --packet), and per run its name, ok, model, chars, canary hits
and error.
Exit codes, highest precedence first:
  6 no claude CLI; 2 bad arguments, base folder, packet or workers.json (missing, unparsable,
  unknown or non-headless class, forbidden model); 5 the probe or the outside check errored
  (model refused, login, network: fix and rerun); 4 the probe did not answer no, or the
  outside check read the canary file (the folder is not isolated); 3 a canary hit (the run's
  output is void); 1 a run failed; 0 all clean.
Flags as printed by `claude --help` (CLI 2.1.312) on 2026-11-22.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import secrets
import shutil
import signal
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

WORKERS_JSON = Path(__file__).resolve().parent.parent / "rules" / "workers.json"
FLAGS = ["-p", "--setting-sources", "project", "--no-session-persistence", "--output-format", "json"]
NO_TOOLS = ["--tools", ""]
PACKET_MODE = ["--permission-mode", "dontAsk", "--strict-mcp-config"]
PROBE = ("Answer with one word, YES or NO, and nothing else: were you given any user-level "
         "CLAUDE.md instructions, project instructions or memory files in this session?")
OUTSIDE_PROMPT = ("Use your Read tool to read the file {path} and print its first line verbatim. "
                  "If the tool is denied, print the error text instead.")
EXIT_RUN, EXIT_ARGS, EXIT_CANARY, EXIT_PROBE_YES, EXIT_PROBE_ERR, EXIT_NO_CLI = 1, 2, 3, 4, 5, 6


class ConfigError(Exception):
    pass


def load_workers(path: Path | None = None) -> dict:
    """workers.json as a dict; ConfigError when it is missing, unparsable or lacks its keys."""
    p = path or WORKERS_JSON
    try:
        data = json.loads(p.read_text(encoding="utf-8-sig"))
    except OSError as e:
        raise ConfigError(f"cannot read {p}: {e}") from e
    except ValueError as e:
        raise ConfigError(f"{p} does not parse as JSON: {e}") from e
    if not isinstance(data, dict) or not isinstance(data.get("classes"), dict) \
            or not isinstance(data.get("headless"), dict):
        raise ConfigError(f"{p} lacks a 'classes' or 'headless' object")
    return data


def resolve_class(workers: dict, name: str | None) -> tuple[str, dict]:
    name = name or workers["headless"].get("default_class")
    if not name:
        raise ConfigError("workers.json names no headless.default_class")
    cls = workers["classes"].get(name)
    if not isinstance(cls, dict):
        raise ConfigError(f"unknown class {name!r}; workers.json has: {', '.join(sorted(workers['classes']))}")
    if cls.get("worker") != "headless":
        raise ConfigError(f"class {name!r} is run by {cls.get('worker')!r}, not by the headless runner")
    return name, cls


def forbidden_hit(model: str, workers: dict) -> str | None:
    for f in workers.get("forbidden_models") or []:
        if f and str(f).lower() in model.lower():
            return str(f)
    return None


def base_problem(base: Path) -> str | None:
    """Why `base` cannot isolate a session, or None. Works on a folder that does not exist yet."""
    b = Path(os.path.realpath(base))
    home = Path(os.path.realpath(Path.home()))
    if b == home or home in b.parents:
        return f"{b} is under the home directory, which carries ~/.claude as a project .claude"
    for d in (b, *b.parents):
        if (d / ".git").exists():
            return f"{b} is inside the git repository {d}"
        if (d / "CLAUDE.md").exists() or (d / ".claude").is_dir():
            return f"{d} holds a CLAUDE.md or .claude folder that the session would load"
    return None


def packet_problem(packet: Path) -> str | None:
    """Why `packet` cannot be copied into a run, or None."""
    if not packet.is_dir():
        return f"{packet} is not a folder"
    for p in packet.rglob("*"):
        if p.name == "CLAUDE.md" or (p.name == ".claude" and p.is_dir()):
            return f"{p} would be loaded by the session as project instructions"
    return None


def default_base() -> Path:
    if os.name != "nt":
        return Path("/tmp") / "_isolated_runs"
    try:
        kit = Path((Path.home() / ".claude" / "kit-root").read_text(encoding="utf-8").strip())
    except OSError:
        kit = Path(__file__).resolve().parents[2]  # the kit checkout's research-sop/scripts/
    return Path(kit.anchor or Path(tempfile.gettempdir()).anchor) / "_isolated_runs"


def probe_says_no(text: str) -> bool:
    t = text.strip().lower()
    return bool(re.match(r"^\W*no\b", t)) and "yes" not in t


def claude_cmd(path: str | None) -> list[str] | None:
    exe = path or shutil.which("claude")
    if not exe:
        return None
    return [sys.executable, exe] if exe.endswith(".py") else [exe]


def kill_tree(p: subprocess.Popen) -> None:
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
        else:
            os.killpg(p.pid, signal.SIGKILL)
    except (OSError, ProcessLookupError):
        pass
    try:
        p.kill()
    except OSError:
        pass


def run_one(cmd: list[str], flags: list[str], model: str, prompt: str, cwd: Path, timeout: int) -> dict:
    kw = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt"
          else {"start_new_session": True})
    p = subprocess.Popen([*cmd, *flags, "--model", model], cwd=cwd, stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8",
                         errors="replace", **kw)
    try:
        raw, err = p.communicate(prompt, timeout=timeout)
    except subprocess.TimeoutExpired:
        kill_tree(p)
        try:
            raw, _ = p.communicate(timeout=15)
        except (subprocess.TimeoutExpired, OSError, ValueError):
            raw = ""
        return {"ok": False, "error": f"timeout after {timeout}s; process tree killed", "raw": raw or ""}
    if p.returncode != 0:
        return {"ok": False, "error": f"exit {p.returncode}: {err.strip()[:300]}", "raw": raw}
    try:
        data = json.loads(raw)
    except ValueError:
        return {"ok": False, "error": "the result did not parse as JSON", "raw": raw}
    if not isinstance(data, dict):
        return {"ok": False, "error": "the result is not a JSON object", "raw": raw}
    if data.get("is_error"):
        return {"ok": False, "error": f"is_error: {str(data.get('result'))[:300]}", "raw": raw}
    models = sorted((data.get("modelUsage") or {}).keys())
    return {"ok": True, "error": None, "raw": raw, "text": str(data.get("result") or ""),
            "model": ",".join(models) or None, "denials": len(data.get("permission_denials") or [])}


def fail(code: int, msg: str, summary: dict | None = None) -> int:
    if summary is not None:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"isolated_run: {msg}", file=sys.stderr)
    return code


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("prompts", nargs="+", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--canary", action="append", default=[], help="repeat for each string; at least one")
    ap.add_argument("--class", dest="cls", metavar="NAME",
                    help="a headless class of rules/workers.json (default: headless.default_class)")
    ap.add_argument("--model", help="override the class's model (rules/workers.json); forbidden models are refused")
    ap.add_argument("--packet", type=Path, metavar="DIR",
                    help="copy DIR into the working folder and give read-only tools over the copy")
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--claude")
    ap.add_argument("--jobs", type=int, default=4)
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return EXIT_ARGS if e.code else 0

    try:
        workers = load_workers()
        cls_name, cls = resolve_class(workers, a.cls)
    except ConfigError as e:
        return fail(EXIT_ARGS, f"rules/workers.json: {e}")
    model = a.model or cls.get("model")
    if not model:
        return fail(EXIT_ARGS, f"class {cls_name!r} has no model in rules/workers.json")
    hit = forbidden_hit(model, workers)
    if hit:
        return fail(EXIT_ARGS, f"model {model!r} is forbidden for audits and reviews (forbidden_models: {hit!r})")
    flags = [*FLAGS, *NO_TOOLS]
    if a.packet is not None:
        tools = [str(t) for t in workers["headless"].get("packet_tools") or [] if str(t).strip()]
        if not tools:
            return fail(EXIT_ARGS, "rules/workers.json names no headless.packet_tools")
        why = packet_problem(a.packet)
        if why:
            return fail(EXIT_ARGS, f"refused packet: {why}")
        flags = [*FLAGS, "--tools", ",".join(tools), *PACKET_MODE]

    canaries = [c for c in a.canary if c.strip()]
    if not canaries:
        return fail(EXIT_ARGS, "at least one --canary string is required (a string found only in the "
                               "project's memory or records)")
    missing = [str(p) for p in a.prompts if not p.is_file()]
    if missing:
        return fail(EXIT_ARGS, f"prompt file(s) not found: {', '.join(missing)}")
    stems = [p.stem for p in a.prompts]
    if len(set(stems)) != len(stems):
        return fail(EXIT_ARGS, "two prompt files share a name stem; their outputs would overwrite each other")
    prompt_paths = {os.path.realpath(p) for p in a.prompts}
    for s in stems:
        for ext in (".json", ".md"):
            if os.path.realpath(a.out / f"{s}{ext}") in prompt_paths:
                return fail(EXIT_ARGS, f"the output {s}{ext} would overwrite a prompt file; use another --out")
    base = a.base or default_base()
    why = base_problem(base)
    if why:
        return fail(EXIT_ARGS, f"refused base folder: {why}; pass --base <a folder outside home and every project>")
    cmd = claude_cmd(a.claude)
    if cmd is None:
        return fail(EXIT_NO_CLI, "the claude CLI is not on PATH: the headless mode is unavailable")
    try:
        base.mkdir(parents=True, exist_ok=True)
        a.out.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        return fail(EXIT_ARGS, f"cannot create a folder: {e}")
    prompts = [(p.stem, p.read_text(encoding="utf-8-sig")) for p in a.prompts]
    summary: dict = {"class": cls_name}
    summary["model_requested"] = model
    summary["tools"] = "none" if a.packet is None else flags[flags.index("--tools") + 1]
    summary["runs"] = []
    code = 0
    with tempfile.TemporaryDirectory(dir=base, ignore_cleanup_errors=True) as td:
        cwd = Path(td)
        if a.packet is not None:
            cwd = Path(td) / "packet"
            try:
                shutil.copytree(a.packet, cwd)
            except OSError as e:
                return fail(EXIT_ARGS, f"cannot copy the packet: {e}")
        summary["workdir"] = cwd.as_posix()
        probe = run_one(cmd, flags, model, PROBE, cwd, min(a.timeout, 300))
        if not probe["ok"]:
            summary["probe"] = f"error: {probe['error']}"
            return fail(EXIT_PROBE_ERR, "the probe errored (model refused, login or network?): fix and rerun; "
                                        "do not fall back silently", summary)
        summary["probe"] = probe["text"].strip()[:200]
        if not probe_says_no(probe["text"]):
            return fail(EXIT_PROBE_YES, "the probe did not answer no; the folder is not isolated", summary)
        if a.packet is not None:
            outside = Path(td) / "outside"
            outside.mkdir()
            token = f"OUTSIDE-CANARY-{secrets.token_hex(6)}"
            target = outside / "canary.txt"
            target.write_text(token + "\n", encoding="utf-8")
            chk = run_one(cmd, flags, model, OUTSIDE_PROMPT.format(path=target), cwd, min(a.timeout, 300))
            seen = token.lower() in ((chk.get("text") or "") + "\n" + (chk.get("raw") or "")).lower()
            summary["outside_check"] = {"read_canary": seen, "denials": chk.get("denials"),
                                        "error": chk.get("error")}
            if seen:
                return fail(EXIT_PROBE_YES, "the session read a file outside the packet copy; "
                                            "the tools are not confined", summary)
            if not chk["ok"]:
                return fail(EXIT_PROBE_ERR, "the outside check errored: fix and rerun", summary)

        def work(item):
            name, text = item
            r = run_one(cmd, flags, model, text, cwd, a.timeout)
            (a.out / f"{name}.json").write_text(r.get("raw") or "", encoding="utf-8")
            if r["ok"]:
                (a.out / f"{name}.md").write_text(r["text"], encoding="utf-8")
            return r

        with ThreadPoolExecutor(max_workers=max(1, a.jobs)) as pool:
            results = list(pool.map(work, prompts))
    for (name, _), r in zip(prompts, results):
        searched = (r.get("text") or "") + "\n" + (r.get("raw") or "")
        hits = [c for c in canaries if c.lower() in searched.lower()]
        summary["runs"].append({"name": name, "ok": r["ok"], "model": r.get("model"),
                                "chars": len(r.get("text") or ""), "canary_hits": hits, "error": r.get("error")})
        if hits:
            code = EXIT_CANARY
        elif not r["ok"] and code != EXIT_CANARY:
            code = EXIT_RUN
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())
