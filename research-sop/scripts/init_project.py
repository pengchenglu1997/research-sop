#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Give a research project its folders, its materials index and a git repository.

The layout is the one of `rules/project-layout.md`. The script creates what is missing and nothing
else: it never overwrites, moves or deletes a file, so it is safe on a project that already has
work in it. A folder that lies inside a git work tree already is not made a second repository.

Usage:
  python init_project.py                 # the current folder
  python init_project.py --project DIR   # use or create DIR
  python init_project.py --dry-run       # print what would change, change nothing
Exit 0 when the layout is complete afterwards (or would be, on a dry run), 1 on an error.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = PLUGIN_ROOT / "shared" / "project-template"
# The folders of rules/project-layout.md. A folder git ignores is still created, so that the
# first file has a place to go.
FOLDERS = ("Reference", "materials", "materials/private", "protocol", "data/raw", "data/raw-private",
           "data/derived", "code", "logs", "outputs", "paper")
MANIFEST = "data/MANIFEST.tsv"
MANIFEST_HEADER = "path\tbytes\tsha256\trecorded\n"


def in_work_tree(folder: Path) -> bool:
    """True when the folder is already inside a git work tree (its own or a parent's)."""
    if not shutil.which("git") or not folder.is_dir():
        return False
    r = subprocess.run(["git", "-C", str(folder), "rev-parse", "--is-inside-work-tree"],
                       capture_output=True, text=True, check=False)
    return r.returncode == 0 and r.stdout.strip() == "true"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--project", type=Path, default=Path("."), help="the project folder (default: the current folder)")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    if not TEMPLATE.is_dir():
        print(f"error: the plugin has no project template at {TEMPLATE}")
        return 1
    target = args.project.expanduser().resolve()
    if target.exists() and not target.is_dir():
        print(f"error: {target} exists and is not a folder")
        return 1
    dry = args.dry_run
    log: list[str] = []
    for name in FOLDERS:
        d = target / name
        if d.exists() and not d.is_dir():
            print(f"error: {d} exists and is not a folder")
            return 1
        if not d.is_dir():
            if not dry:
                d.mkdir(parents=True, exist_ok=True)
            log.append(f"created {name}/")
    for src in sorted(p for p in TEMPLATE.rglob("*") if p.is_file()):
        rel = src.relative_to(TEMPLATE)
        # a template named "gitignore" becomes ".gitignore" (a real one would hide files in the plugin)
        dst = target / rel.parent / (".gitignore" if rel.name == "gitignore" else rel.name)
        if dst.exists():
            log.append(f"kept    {dst.relative_to(target).as_posix()}")
            continue
        if not dry:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
        log.append(f"seeded  {dst.relative_to(target).as_posix()}")
    manifest = target / MANIFEST
    if not manifest.exists():
        if not dry:
            manifest.write_text(MANIFEST_HEADER, encoding="utf-8", newline="\n")
        log.append(f"seeded  {MANIFEST}")
    if not shutil.which("git"):
        log.append("no git on this machine: the project is not under version control")
    elif in_work_tree(target):
        log.append("kept    the git repository this folder is already in")
    else:
        if not dry:
            subprocess.run(["git", "init", "-q", str(target)], check=False)
        log.append("git init (data/raw/, data/raw-private/ and materials/private/ are ignored; keep any remote private)")
    print("\n".join(log))
    print(("would be ready" if dry else "ready") + f": project {target.as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
