#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Say whether the research kit is installed on this machine, and print the three paths a session binds.

The kit is installed when ~/.claude/research-home exists, names a folder, and that folder
holds researcher.md. The script changes nothing. Installed, it prints four lines, and a
session takes its paths from them instead of reading the pointer files:
  installed
  home: <the research-home>
  kit: <the kit's source checkout, from ~/.claude/kit-root, or "none">
  plugin: <this plugin's root, the folder this script ships in>
Not installed, it prints two lines, and a skill then runs standalone:
  standalone: <what is missing>; no profile, preferences or records are on file. To keep them: python <this plugin>/scripts/init_home.py
  plugin: <this plugin's root>
The rule it serves is <plugin>/rules/decision-rights.md §5 ("No research-home").

Usage: python check_install.py [--home DIR]   (DIR stands in for the user's home directory)
Exit 0 when installed, 1 when not.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent


def _pointer(user_home: Path, name: str) -> tuple[str | None, Path | None]:
    """(what is wrong with the pointer file, or None; the path it names)."""
    pointer = user_home / ".claude" / name
    if not pointer.is_file():
        return f"no pointer file {pointer}", None
    try:
        text = pointer.read_text(encoding="utf-8-sig").strip()
    except (OSError, UnicodeDecodeError) as e:
        return f"the pointer file {pointer} cannot be read ({e})", None
    if not text:
        return f"the pointer file {pointer} is empty", None
    return None, Path(text)


def problem(user_home: Path) -> tuple[str | None, Path | None]:
    """(what is missing, or None; the research-home folder when the pointer names one)."""
    why, home = _pointer(user_home, "research-home")
    if why:
        return why, None
    if not home.is_dir():
        return f"the research-home {home} named by {user_home / '.claude' / 'research-home'} does not exist", home
    if not (home / "researcher.md").is_file():
        return f"the research-home {home} has no researcher.md", home
    return None, home


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--home", type=Path, default=Path.home(),
                    help="the user's home directory (default: this user's)")
    args = ap.parse_args(argv)
    try:  # a path with non-ASCII characters must print on a legacy console code page
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    missing, home = problem(args.home)
    if missing:
        print(f"standalone: {missing}; no profile, preferences or records are on file. "
              f"To keep them: python \"{PLUGIN_ROOT.as_posix()}/scripts/init_home.py\"")
        print(f"plugin: {PLUGIN_ROOT.as_posix()}")
        return 1
    _, kit = _pointer(args.home, "kit-root")
    print("installed")
    print(f"home: {home.as_posix()}")
    print(f"kit: {kit.as_posix() if kit else 'none'}")
    print(f"plugin: {PLUGIN_ROOT.as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
