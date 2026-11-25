#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Create the research-home (the researcher's data folder) so the plugin works with no kit checkout.

A plugin installed from the marketplace has no `tools/install.py` beside it. This script is the
whole first-run setup that needs nothing but the plugin: it creates the research-home from the
templates the plugin ships, makes it a git repository when git is available, and writes the one
pointer line `~/.claude/research-home` that `check_install.py` reads. It never overwrites a file,
never touches `~/.claude/settings.json` or `~/.claude/CLAUDE.md`, and never reads project data.

Usage:
  python init_home.py                       # research-home = the folder the pointer names, else ~/research-home
  python init_home.py --research-home DIR   # use or create DIR, and point at it
  python init_home.py --dry-run             # print what would change, change nothing
  python init_home.py --home DIR            # DIR stands in for the user's home directory (tests)
Exit 0 when the research-home is complete afterwards (or would be, on a dry run), 1 on an error.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = PLUGIN_ROOT / "shared" / "home-template"
PROFILE_SEEDS = {
    "researcher.md": PLUGIN_ROOT / "skills" / "sop" / "templates" / "researcher.md",
    "preferences.md": PLUGIN_ROOT / "skills" / "sop" / "templates" / "preferences.md",
}
FOLDERS = ("venues", "records", "private")
POINTER = "research-home"


def named_home(user_home: Path) -> Path | None:
    pointer = user_home / ".claude" / POINTER
    if not pointer.is_file():
        return None
    try:
        text = pointer.read_text(encoding="utf-8-sig").strip()
    except (OSError, UnicodeDecodeError):
        return None
    return Path(text) if text else None


def plan(target: Path) -> list[tuple[Path, Path]]:
    """(source, destination) for every template file the target lacks."""
    todo: list[tuple[Path, Path]] = []
    for src in sorted(TEMPLATE.rglob("*")):
        if src.is_file():
            rel = src.relative_to(TEMPLATE)
            # a template named "gitignore" becomes ".gitignore" (a real one would hide files in the plugin)
            dst = target / rel.parent / (".gitignore" if rel.name == "gitignore" else rel.name)
            todo.append((src, dst))
    todo += [(src, target / name) for name, src in PROFILE_SEEDS.items()]
    return [(s, d) for s, d in todo if not d.exists()]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--research-home", type=Path, help="the data folder to use or create")
    ap.add_argument("--home", type=Path, default=Path.home(), help="the user's home directory (default: this user's)")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    if not TEMPLATE.is_dir():
        print(f"error: the plugin has no home template at {TEMPLATE}")
        return 1
    target = args.research_home or named_home(args.home) or (args.home / "research-home")
    target = target.expanduser()
    if target.exists() and not target.is_dir():
        print(f"error: {target} exists and is not a folder")
        return 1
    dry = args.dry_run
    log: list[str] = []
    for src, dst in plan(target):
        if not dry:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        log.append(f"seeded  {dst}")
    for name in FOLDERS:
        if not (target / name).is_dir():
            if not dry:
                (target / name).mkdir(parents=True, exist_ok=True)
            log.append(f"created {target / name}")
    if not (target / ".git").exists() and shutil.which("git"):
        if not dry:
            subprocess.run(["git", "init", "-q", str(target)], check=False)
        log.append(f"git init {target} (keep any remote private; private/ is ignored)")
    pointer = args.home / ".claude" / POINTER
    if named_home(args.home) != target:
        if not dry:
            pointer.parent.mkdir(parents=True, exist_ok=True)
            pointer.write_text(target.as_posix() + "\n", encoding="utf-8")
        log.append(f"pointer {pointer} -> {target.as_posix()}")
    print("\n".join(log) if log else f"kept    {target} (nothing missing)")
    print(("would be ready" if dry else "ready") + f": research-home {target.as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
