#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Check a research project against the layout of `rules/project-layout.md`. It reports and, with
--record alone, adds new data files to the manifest; it changes nothing else.

What it reports:
  FAIL  a file under data/raw/ or data/raw-private/ whose size or checksum differs from the
        manifest, or that the manifest lists and the folder no longer holds;
  FAIL  a file git tracks under a folder that is to stay out of git, or one over the size limit;
  NOTE  a data file the manifest does not list yet (--record adds it);
  NOTE  a top-level entry, or an item of materials/, that MATERIALS.md does not name;
  NOTE  a folder of the layout that is missing; no git repository; how many files are uncommitted.

Usage:
  python check_project.py [--project DIR] [--record] [--max-mb 50] [--json OUT]
Exit 0 with no FAIL, 1 with one or more, 2 when the folder is not a project (no MATERIALS.md).
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

FOLDERS = ("Reference", "materials", "materials/private", "protocol", "data/raw", "data/raw-private",
           "data/derived", "code", "logs", "outputs", "paper")
UNTRACKED = ("data/raw", "data/raw-private", "materials/private")   # never in git
MANIFESTED = ("data/raw", "data/raw-private")                        # listed with checksums
MANIFEST = "data/MANIFEST.tsv"
MANIFEST_HEADER = "path\tbytes\tsha256\trecorded\n"
INDEX = "MATERIALS.md"
# top-level names that need no row in the index
KNOWN_TOP = {".git", ".gitignore", ".gitattributes", ".claude", "README.md", "LICENSE", "CLAUDE.md"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_manifest(project: Path) -> dict[str, tuple[int, str]]:
    f = project / MANIFEST
    rows: dict[str, tuple[int, str]] = {}
    if not f.is_file():
        return rows
    for line in f.read_text(encoding="utf-8").splitlines()[1:]:
        parts = line.split("\t")
        if len(parts) >= 3 and parts[1].isdigit():
            rows[parts[0]] = (int(parts[1]), parts[2])
    return rows


def data_files(project: Path) -> list[Path]:
    out: list[Path] = []
    for name in MANIFESTED:
        d = project / name
        if d.is_dir():
            out += [p for p in sorted(d.rglob("*")) if p.is_file()]
    return out


def git(project: Path, *args: str) -> tuple[int, str]:
    if not shutil.which("git"):
        return 127, ""
    r = subprocess.run(["git", "-C", str(project), "-c", "core.quotepath=off", *args],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
    return r.returncode, r.stdout


def check(project: Path, record: bool = False, max_mb: float = 50.0) -> list[tuple[str, str]]:
    """The findings as (level, text); level is FAIL or NOTE."""
    out: list[tuple[str, str]] = []
    for name in FOLDERS:
        if not (project / name).is_dir():
            out.append(("NOTE", f"missing folder {name}/ (init_project.py creates it)"))

    # the manifest against the data folders
    listed = read_manifest(project)
    seen: set[str] = set()
    new_rows: list[str] = []
    today = datetime.date.today().isoformat()
    for p in data_files(project):
        rel = p.relative_to(project).as_posix()
        seen.add(rel)
        size = p.stat().st_size
        if rel not in listed:
            if record:
                new_rows.append(f"{rel}\t{size}\t{sha256(p)}\t{today}\n")
                out.append(("NOTE", f"recorded in the manifest: {rel}"))
            else:
                out.append(("NOTE", f"not in the manifest yet: {rel} (--record adds it)"))
        elif size != listed[rel][0] or sha256(p) != listed[rel][1]:
            out.append(("FAIL", f"changed since it was recorded: {rel} (data as collected is never edited)"))
    for rel in sorted(set(listed) - seen):
        out.append(("FAIL", f"in the manifest and no longer in the folder: {rel}"))
    if new_rows:
        f = project / MANIFEST
        f.parent.mkdir(parents=True, exist_ok=True)
        old = f.read_text(encoding="utf-8") if f.is_file() else MANIFEST_HEADER
        if not old.endswith("\n"):
            old += "\n"
        f.write_text(old + "".join(new_rows), encoding="utf-8", newline="\n")

    # the index against what the project holds
    index = (project / INDEX).read_text(encoding="utf-8", errors="replace") if (project / INDEX).is_file() else ""
    for p in sorted(project.iterdir()):
        name = p.name + ("/" if p.is_dir() else "")
        if p.name in KNOWN_TOP or p.name == INDEX or p.name == "data":
            continue
        if f"`{name}`" not in index and f"`{p.name}`" not in index:
            out.append(("NOTE", f"not named in {INDEX}: {name}"))
    mat = project / "materials"
    if mat.is_dir():
        for p in sorted(mat.iterdir()):
            if p.name == "private":
                continue
            if f"materials/{p.name}" not in index:
                out.append(("NOTE", f"not named in {INDEX}: materials/{p.name}"))

    # git
    code, top = git(project, "rev-parse", "--is-inside-work-tree")
    if code != 0 or top.strip() != "true":
        out.append(("NOTE", "no git repository: nothing here is under version control (init_project.py makes one)"))
        return out
    _, tracked = git(project, "ls-files", "-z", "--", ".")
    limit = int(max_mb * 1024 * 1024)
    for rel in filter(None, tracked.split("\0")):
        if any(rel == u or rel.startswith(u + "/") for u in UNTRACKED):
            out.append(("FAIL", f"tracked by git and must not be: {rel}"))
        f = project / rel
        if f.is_file() and f.stat().st_size > limit:
            out.append(("FAIL", f"tracked by git and over {max_mb:g} MB: {rel}"))
    _, status = git(project, "status", "--porcelain", "--", ".")
    n = len([ln for ln in status.splitlines() if ln.strip()])
    if n:
        out.append(("NOTE", f"{n} uncommitted change(s)"))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--project", type=Path, default=Path("."))
    ap.add_argument("--record", action="store_true", help="add data files the manifest does not list")
    ap.add_argument("--max-mb", type=float, default=50.0, help="size limit for a file in git (default 50)")
    ap.add_argument("--json", type=Path, help="also write the findings to this file")
    args = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    project = args.project.expanduser().resolve()
    if not (project / INDEX).is_file():
        print(f"not a project with this layout: {project.as_posix()} has no {INDEX} (init_project.py creates it)")
        return 2
    findings = check(project, args.record, args.max_mb)
    for level, text in findings:
        print(f"{level}  {text}")
    fails = sum(1 for level, _ in findings if level == "FAIL")
    print(f"check_project: {fails} fail, {len(findings) - fails} note(s)")
    if args.json:
        args.json.write_text(json.dumps([{"level": a, "text": b} for a, b in findings], indent=2), encoding="utf-8")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
