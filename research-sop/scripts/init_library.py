#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Create the optional cross-project literature library (rules/reference-library.md, section 6d).

It copies the empty library template the plugin ships, makes the folder a git repository when git
is available, and writes the one pointer line `~/.claude/library-root`. It never overwrites a file.
A folder that already has `_system/CONTRACT.md` is a library with its own layout: nothing is added
to it and only the pointer is written.

Usage:
  python init_library.py                  # the folder the pointer names, else ~/research-library
  python init_library.py --library DIR    # use or create DIR, and point at it
  python init_library.py --library DIR --existing   # DIR is a folder with files in it (an Obsidian vault)
  python init_library.py --dry-run        # print what would change, change nothing
  python init_library.py --home DIR       # DIR stands in for the user's home directory (tests)
Exit 0 when the library is in place afterwards (or would be, on a dry run), 1 on an error.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "shared" / "library-template"
FOLDERS = ("questions", "results", "papers", "ledgers")
POINTER = "library-root"


def named_library(user_home: Path) -> Path | None:
    try:
        text = (user_home / ".claude" / POINTER).read_text(encoding="utf-8-sig").strip()
    except (OSError, UnicodeDecodeError):
        return None
    return Path(text) if text else None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--library", type=Path, help="the folder to use or create")
    ap.add_argument("--existing", action="store_true", help="allow a folder that already has files")
    ap.add_argument("--home", type=Path, default=Path.home(), help="the user's home directory (default: this user's)")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    if not TEMPLATE.is_dir():
        print(f"error: the plugin has no library template at {TEMPLATE}")
        return 1
    named = named_library(args.home)
    target = Path(os.path.abspath((args.library or named or args.home / "research-library").expanduser()))
    if target.exists() and not target.is_dir():
        print(f"error: {target} exists and is not a folder")
        return 1
    dry, log = args.dry_run, []
    if (target / "_system/CONTRACT.md").is_file():
        log.append(f"kept    {target} (it has its own _system/CONTRACT.md)")
    else:
        if target.is_dir() and any(target.iterdir()) and not args.existing:
            print(f"error: {target} has files in it; add --existing to put the library there (nothing is overwritten)")
            return 1
        for src in sorted(p for p in TEMPLATE.rglob("*") if p.is_file()):
            rel = src.relative_to(TEMPLATE)
            dst = target / rel.parent / (".gitignore" if rel.name == "gitignore" else rel.name)
            if dst.exists():
                log.append(f"kept    {dst}")
                continue
            if not dry:
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, dst)
            log.append(f"seeded  {dst}")
        for name in FOLDERS:
            if not (target / name).is_dir():
                if not dry:
                    (target / name).mkdir(parents=True)
                log.append(f"created {target / name}")
        if not (target / ".git").exists() and shutil.which("git"):
            if not dry:
                subprocess.run(["git", "init", "-q", str(target)], check=False)
            log.append(f"git init {target} (keep any remote private)")
    if named != target:
        if not dry:
            pointer = args.home / ".claude" / POINTER
            pointer.parent.mkdir(parents=True, exist_ok=True)
            pointer.write_text(target.as_posix() + "\n", encoding="utf-8")
        log.append(f"pointer ~/.claude/{POINTER} -> {target.as_posix()}" + (f" (was {named.as_posix()})" if named else ""))
    print("\n".join(log))
    print(("would be ready" if dry else "ready") + f": library {target.as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
