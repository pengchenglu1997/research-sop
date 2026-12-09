#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Make a checkpoint of a research project: record new data files in the manifest, run
check_project.py, and commit what git may hold. The commit is local; this script never pushes,
never changes a remote and never commits a file the project's ignore rules exclude.

It refuses, and commits nothing, when check_project.py reports a FAIL (data as collected was
changed or removed, a file that must stay out of git is tracked, a tracked file is over the size
limit). When the commit is made is `rules/project-layout.md`, "Checkpoints".

Usage:
  python checkpoint_project.py --message "gate: phase-2 exit, PASS" [--project DIR] [--dry-run]
Exit 0 when a commit was made or nothing needed one, 1 when it refused or git failed, 2 when the
folder is not a project with this layout or has no git repository.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_project  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--project", type=Path, default=Path("."))
    ap.add_argument("--message", required=True, help="the commit message: the point reached, in one line")
    ap.add_argument("--dry-run", action="store_true", help="check and list, commit nothing")
    args = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    project = args.project.expanduser().resolve()
    if not (project / check_project.INDEX).is_file():
        print(f"not a project with this layout: {project.as_posix()} has no {check_project.INDEX}")
        return 2
    code, top = check_project.git(project, "rev-parse", "--is-inside-work-tree")
    if code != 0 or top.strip() != "true":
        print("no git repository here: nothing committed (init_project.py makes one)")
        return 2
    findings = check_project.check(project, record=not args.dry_run)
    fails = [t for level, t in findings if level == "FAIL"]
    for t in fails:
        print(f"FAIL  {t}")
    if fails:
        print(f"checkpoint refused: {len(fails)} fail(s); nothing committed")
        return 1
    _, status = check_project.git(project, "status", "--porcelain", "--", ".")
    changed = [ln for ln in status.splitlines() if ln.strip()]
    if not changed:
        print("nothing to commit")
        return 0
    if args.dry_run:
        print(f"would commit {len(changed)} change(s): {args.message}")
        return 0
    code, _ = check_project.git(project, "add", "-A", "--", ".")
    if code != 0:
        print("git add failed; nothing committed")
        return 1
    code, out = check_project.git(project, "commit", "-q", "-m", args.message, "--", ".")
    if code != 0:
        print("git commit failed (is user.name and user.email set?); nothing committed")
        return 1
    _, head = check_project.git(project, "log", "--oneline", "-1")
    print(f"committed {len(changed)} change(s): {head.strip()} (local; nothing pushed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
