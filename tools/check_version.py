#!/usr/bin/env python3
"""Fail when the plugin changed without a new version.

Claude Code updates an installed plugin only when the version in plugin.json changes, so plugin
text committed under an old version never reaches a user who has it installed. This compares
research-sop/ with the commit that introduced the current version. It needs the full history.

Usage: python tools/check_version.py [--repo DIR]
Exit 0 nothing changed since that commit; 1 it changed; 2 the history cannot be read.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

PLUGIN = "research-sop"
MANIFEST = f"{PLUGIN}/.claude-plugin/plugin.json"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", type=Path, default=Path(__file__).resolve().parent.parent)
    repo = ap.parse_args(argv).repo

    def git(*args: str) -> str | None:
        r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8")
        return r.stdout if r.returncode == 0 else None

    def version(text: str | None) -> str | None:
        try:
            return json.loads(text or "").get("version")
        except ValueError:
            return None

    if (git("rev-parse", "--is-shallow-repository") or "").strip() != "false":
        print("check_version: no full git history here")
        return 2
    now = version((repo / MANIFEST).read_text(encoding="utf-8"))
    if version(git("show", f"HEAD:{MANIFEST}")) != now:
        print(f"check_version: {now} is new and not committed yet")
        return 0
    since = None
    for commit in (git("log", "--format=%H", "--", MANIFEST) or "").split():
        if version(git("show", f"{commit}:{MANIFEST}")) != now:
            break
        since = commit
    if not since:
        print("check_version: the commit of this version was not found")
        return 2
    changed = (git("diff", "--name-only", since, "--", PLUGIN) or "").split("\n")
    changed += (git("ls-files", "--others", "--exclude-standard", "--", PLUGIN) or "").split("\n")
    changed = [f for f in changed if f]
    if changed:
        print(f"check_version: {len(changed)} plugin file(s) changed since {now} ({since[:7]}), e.g. {changed[0]}; "
              f"raise the version in {MANIFEST}, or an installed copy never gets them")
        return 1
    print(f"check_version: {now}, nothing changed since {since[:7]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
