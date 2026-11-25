#!/usr/bin/env python3
"""Release the kit: check it, bump the one version, commit, and deliver the commit.

A session never reads the kit checkout. It reads the release folder, ~/.claude/research-kit,
which is the registered marketplace and which only this script (and install.py) writes, from a
commit. So an edit in the kit reaches sessions when it is released and not before.

Steps, in order:
  0. refuse unless this is a git checkout on branch main with no uncommitted change to a
     tracked file and no untracked file under research-sop/ or user-skills/ (a release ships a
     commit, and the checks read the working tree); other untracked files are named and left
     alone; --dry-run only reports;
  1. refuse if the kit fails the portability lint with reference resolution
     (python tools/check_portability.py), tools/check_rules.py, the lint's self-test,
     tools/build_routes.py --check or the test suites;
  2. bump the plugin version in research-sop/.claude-plugin/plugin.json, the kit's only
     version marker, regenerate every router's Release line to name it, and commit those
     files as "release research-sop <version>";
  3. export the commit's plugin and marketplace manifest to the release folder, and
     regenerate the two blocks of the user CLAUDE.md (the pointer block's last line names the
     release);
  4. tell the Claude Code CLI (marketplace update, plugin update at user scope, run from a
     folder that is no project) and read the installed version back; without the CLI, print
     the commands;
  5. run check_sync.py.

Usage: python tools/release.py [--bump patch|minor|none] [--no-install] [--dry-run] [--home DIR]
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kitlib  # noqa: E402

KIT = Path(__file__).resolve().parent.parent
PLUGIN_JSON = f"{kitlib.PLUGIN}/.claude-plugin/plugin.json"


def update_installed(claude: str, want: str, dry: bool, runner=subprocess.run, record=None) -> bool:
    """Update the installed plugin and prove it: True only when the user-scope record reads `want`.

    The CLI is run from an empty folder, never from a project: there a project-scope enablement
    would be the scope it acts on. `--scope user` names the install this script checks. The
    return code is not trusted on its own: the installed record is read back.
    """
    cmds = [[claude, "plugin", "marketplace", "update", kitlib.MARKETPLACE],
            [claude, "plugin", "update", kitlib.PLUGIN_KEY, "--scope", "user"]]
    for cmd in cmds:
        print("$", " ".join(cmd))
    if dry:
        return True
    with tempfile.TemporaryDirectory() as neutral:
        codes = [runner(cmd, cwd=neutral).returncode for cmd in cmds]
    rec = (record or kitlib.installed_record)()
    have = (rec or {}).get("version")
    if any(codes) or have != want:
        print(f"installed plugin NOT updated: the user-scope record reads {have}, the kit is at {want} "
              f"(CLI exit codes {codes}). Run the two commands above from a folder that is not a project.")
        return False
    return True


def bump(v: str, how: str) -> str:
    a, b, c = (int(x) for x in v.split("."))
    return {"patch": f"{a}.{b}.{c + 1}", "minor": f"{a}.{b + 1}.0", "none": v}[how]


def checkout_problems(kit: Path) -> tuple[list[str], list[str]]:
    """(why a release from `kit` is refused, the untracked files it would leave out)."""
    def git(*args: str) -> str:
        p = subprocess.run(["git", *args], cwd=kit, capture_output=True, text=True, encoding="utf-8")
        return p.stdout if p.returncode == 0 else ""

    if not git("rev-parse", "--git-dir").strip():
        return ["not a git checkout"], []
    out = []
    branch = git("branch", "--show-current").strip()
    if branch != "main":
        out.append(f"the checkout is on branch '{branch or 'detached'}', not main")
    rows = [e for e in git("-c", "core.quotepath=false", "status", "--porcelain", "-z").split("\0") if len(e) > 3]
    dirty = [e[3:] for e in rows if not e.startswith("??")]
    if dirty:
        out.append(f"{len(dirty)} uncommitted change(s) to tracked files, e.g. {', '.join(dirty[:3])}; "
                   "commit them first: a release ships a commit")
    untracked = [e[3:] for e in rows if e.startswith("??")]
    # the checks read the working tree and the export reads the commit: an untracked file under what a
    # release ships would pass the lint and the route check and then be missing from every session
    shipped = [u for u in untracked if u.split("/", 1)[0] in (kitlib.PLUGIN, kitlib.USER_SKILLS)]
    if shipped:
        out.append(f"{len(shipped)} untracked file(s) under {kitlib.PLUGIN}/ or {kitlib.USER_SKILLS}/, e.g. "
                   f"{', '.join(shipped[:3])}; commit or delete them first: the checks would see what the export omits")
    return out, [u for u in untracked if u not in shipped]


def run_checks(kit: Path) -> list[str]:
    """The checks a release must pass (CONTRACT §4); the names of the ones that failed."""
    tools = kit / "tools"
    failed = []
    for name, cmd in (("the portability lint", [sys.executable, str(tools / "check_portability.py")]),
                      ("check_rules (a rule restated outside its home)", [sys.executable, str(tools / "check_rules.py")]),
                      ("the lint self-test", [sys.executable, str(tools / "check_portability.py"), "--self-test"]),
                      ("build_routes --check (a router's units table or routes)", [sys.executable, str(tools / "build_routes.py"), "--check"]),
                      ("the test suites", [sys.executable, "-m", "unittest", "discover", "-q", "-s", str(tools / "tests")])):
        p = subprocess.run(cmd, cwd=kit, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if p.returncode:
            print((p.stdout + p.stderr)[-3000:])
            failed.append(name)
    return failed


def commit_version(kit: Path, version: str) -> int:
    """Write the version into plugin.json, regenerate every router's Release line to name it
    (tools/build_routes.py), and commit those files and nothing else."""
    import build_routes
    pj = kit / PLUGIN_JSON
    meta = json.loads(pj.read_text(encoding="utf-8"))
    if meta["version"] == version:
        print(f"plugin version stays {version}; nothing to commit")
        return 0
    meta["version"] = version
    pj.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    files = [PLUGIN_JSON, *build_routes.regenerate(kit)]
    msg = f"release {kitlib.PLUGIN} {version}"
    for args in (["add", "--", *files], ["commit", "-q", "-m", msg, "--", *files]):
        if subprocess.run(["git", *args], cwd=kit).returncode:
            print("commit failed; the release stops here")
            return 1
    print("committed: " + msg)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bump", choices=["patch", "minor", "none"], default="patch")
    ap.add_argument("--no-install", action="store_true", help="skip the CLI update (tests, fresh homes)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--home", type=Path, help="a test home: its .claude folder gets the release folder")
    a = ap.parse_args()
    try:  # a console in a legacy code page (GBK, cp1252) must not crash on a printed path
        sys.stdout.reconfigure(errors="replace")
        sys.stderr.reconfigure(errors="replace")
    except (AttributeError, ValueError):
        pass
    dry = a.dry_run

    # 0. a release ships a commit of main
    problems, untracked = checkout_problems(KIT)
    for p in problems:
        print(("dry run, would refuse: " if dry else "release refused: ") + p)
    if problems and not dry:
        return 1
    if untracked:
        print(f"untracked, not part of the release ({len(untracked)}): {', '.join(untracked[:8])}"
              f"{' ...' if len(untracked) > 8 else ''}")

    # 1. the checks
    failed = run_checks(KIT)
    if failed:
        print(f"release refused: {'; '.join(failed)} failed")
        return 1
    print("portability lint, check_rules, lint self-test, build_routes --check and test suites: pass")

    # 2. the one version
    new_v = bump(kitlib.plugin_version(KIT), a.bump)
    print(f"plugin version -> {new_v}")
    if not dry and commit_version(KIT, new_v):
        return 1

    # 3. the release folder
    rel = kitlib.release_dir(a.home)
    if not dry:
        kitlib.export_release(KIT, rel)
        for name in kitlib.export_user_skills(KIT, kitlib.claude_dir()):
            print(f"exported user-level skill {name} to {kitlib.claude_dir() / kitlib.USER_SKILLS_DEST / name}")
    print(f"release folder {rel} = HEAD")
    # the user CLAUDE.md blocks, regenerated from the commit just exported: the pointer block's release
    # line names the new version, and a changed red line reaches the block in the same step
    import install
    print(install.ensure_claude_md(kitlib.claude_dir(a.home), dry, new_v))

    # 4. the installed record
    ok = True
    if not a.no_install:
        claude = shutil.which("claude")
        if claude:
            ok = update_installed(claude, new_v, dry)
        else:
            print(f"claude CLI not found. From a folder that is not a project, run:\n  claude plugin marketplace update "
                  f"{kitlib.MARKETPLACE}\n  claude plugin update {kitlib.PLUGIN_KEY} --scope user")
        print("Restart Claude Code sessions to load the new plugin version.")
    if dry:
        return 0

    # 5. sync check
    args = [sys.executable, str(KIT / "tools" / "check_sync.py")]
    if a.home:
        args += ["--home", str(a.home)]
    if a.no_install:
        args += ["--skip-installed"]
    rc = subprocess.run(args, cwd=KIT).returncode
    return rc or (0 if ok else 1)


if __name__ == "__main__":
    sys.exit(main())
