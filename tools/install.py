#!/usr/bin/env python3
"""Install the research kit on this machine (idempotent; never overwrites user data).

What it does:
  1. writes ~/.claude/kit-root (where this checkout is);
  2. finds or creates the researcher's data folder, research-home (--research-home DIR, else
     the folder ~/.claude/research-home already names, else <kit>/../research-home), makes it a
     git repository when it is none, copies in whatever research-sop/shared/home-template/ and the two
     profile templates provide that the folder lacks, and writes ~/.claude/research-home;
  3. exports the committed plugin to the release folder ~/.claude/research-kit and each
     user-level skill of user-skills/ to ~/.claude/skills/<name>, registers the release
     folder as the marketplace and installs the plugin at user scope through the Claude Code
     CLI (or prints the commands). Sessions read the release folder, never this checkout;
  4. registers the kit's guard hook (kitlib.HOOKS) in <claude dir>/settings.json when missing,
     after copying the file to settings.json.pre-kit-<date>; an unreadable settings file is
     left alone and named;
  5. generates the kit's two blocks into <claude dir>/CLAUDE.md (tools/user-claude-md.md and
     the red lines of rules/red-lines.md): a missing block is appended, a block whose text
     differs from the kit's is replaced (from its heading to the next blank line) after the
     file is copied once to CLAUDE.md.bak-kit-install; nothing else in the file is touched;
  6. checks the Python requirements and runs check_sync.

The plugin is enabled per project, not here: in a research project run
`claude plugin enable research-sop@research-sop --scope local`.

Usage: python tools/install.py [--home DIR] [--research-home DIR] [--dry-run] [--no-cli]
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kitlib  # noqa: E402

KIT = Path(__file__).resolve().parent.parent
TEMPLATE = KIT / kitlib.PLUGIN / "shared" / "home-template"
# research-home file -> the plugin template it starts from
PROFILE_SEEDS = {
    "researcher.md": KIT / kitlib.PLUGIN / "skills" / "sop" / "templates" / "researcher.md",
    "preferences.md": KIT / kitlib.PLUGIN / "skills" / "sop" / "templates" / "preferences.md",
}
NEVER_SEEDED = "private/researcher-private.md"


def seed_home(rh: Path, dry: bool) -> list[str]:
    """Create what a research-home lacks; an existing file is never touched."""
    out = []
    todo: list[tuple[Path, Path]] = []
    for src in sorted(TEMPLATE.rglob("*")):
        if src.is_file():
            rel = src.relative_to(TEMPLATE)
            # a template named "gitignore" becomes ".gitignore" (a real one would hide the kit's files)
            dst = rh / rel.parent / (".gitignore" if rel.name == "gitignore" else rel.name)
            todo.append((src, dst))
    todo += [(src, rh / name) for name, src in PROFILE_SEEDS.items()]
    for src, dst in todo:
        if dst.exists():
            continue
        if not dry:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        out.append(f"seeded  {dst}")
    for folder in kitlib.HOME_FOLDERS:
        if not (rh / folder).is_dir():
            if not dry:
                (rh / folder).mkdir(parents=True, exist_ok=True)
            out.append(f"created {rh / folder}")
    if not (rh / ".git").exists():
        if not dry:
            subprocess.run(["git", "init", "-q", str(rh)], check=False)
        out.append(f"git init {rh} (keep its remote private; private/ is ignored)")
    return out or [f"kept    {rh} (nothing missing)"]


def ensure_hooks(cd: Path, kit: Path, dry: bool) -> str:
    """Add each kitlib.HOOKS entry that settings.json lacks; never rewrite one that is there."""
    sf = cd / "settings.json"
    try:
        settings = json.loads(sf.read_text(encoding="utf-8-sig")) if sf.exists() else {}
    except (OSError, ValueError) as e:
        return f"CONFLICT {sf} is unreadable ({e}); left unchanged; register the hooks by hand (CONTRACT §4)"
    if not isinstance(settings, dict) or not isinstance(settings.get("hooks", {}), dict) \
            or not isinstance(settings.get("hooks", {}).get("PreToolUse", []), list):
        return f"CONFLICT {sf} has an unexpected hooks shape; left unchanged; register the hooks by hand"
    problems = set(kitlib.hook_problems(settings, kit))
    missing = [s for s in kitlib.HOOKS if f"{s['file']} (matcher {s['matcher']})" in problems]
    if not missing:
        return f"hooks   present in {sf}"
    if not dry:
        if sf.exists():
            backup = sf.with_name(f"settings.json.pre-kit-{dt.date.today().isoformat()}")
            if not backup.exists():
                shutil.copy2(sf, backup)
        pre = settings.setdefault("hooks", {}).setdefault("PreToolUse", [])
        for s in missing:
            pre.append({"matcher": s["matcher"], "hooks": [{"type": "command", "command": kitlib.hook_command(kit, s["file"]),
                                                       "timeout": 10, "statusMessage": s["status"]}]})
        cd.mkdir(parents=True, exist_ok=True)
        sf.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return f"hooks   {'would register' if dry else 'registered'} {', '.join(s['file'] for s in missing)} in {sf}"


def claude_md_blocks(version: str, kit: Path = KIT) -> list[str]:
    """The two blocks the user CLAUDE.md carries verbatim: the kit pointers, ending in the line that
    names the release `version`, and the red lines."""
    import check_sync
    blocks = [kitlib.pointer_block(check_sync.nl(kitlib.read_text(kit / "tools" / "user-claude-md.md")), version)]
    short = check_sync.short_form(kitlib.read_text(kit / kitlib.PLUGIN / "rules" / "red-lines.md"))
    if short:
        blocks.append(short)
    return blocks


def ensure_claude_md(cd: Path, dry: bool, version: str, kit: Path = KIT) -> str:
    """Generate the two blocks into the user CLAUDE.md: append a missing one, and replace one
    whose text differs from the kit's (a block runs from its heading line to the next blank line).
    tools/release.py calls it too, so the block's release line follows every release."""
    cm = cd / "CLAUDE.md"
    have = cm.read_text(encoding="utf-8-sig").replace("\r\n", "\n") if cm.exists() else ""
    text, added, replaced = have, 0, 0
    for block in claude_md_blocks(version, kit):
        if block in text:
            continue
        head = block.split("\n", 1)[0]
        lines = text.split("\n")
        if head in lines:
            i = lines.index(head)
            j = i
            while j < len(lines) and lines[j].strip():
                j += 1
            text = "\n".join(lines[:i] + block.split("\n") + lines[j:])
            replaced += 1
        else:
            text = text.rstrip("\n") + ("\n\n" if text.strip() else "") + block + "\n"
            added += 1
    if text == have:
        return f"CLAUDE.md blocks present in {cm} (check_sync compares their text)"
    if not dry:
        cd.mkdir(parents=True, exist_ok=True)
        if cm.exists():
            backup = cm.with_name(cm.name + ".bak-kit-install")
            if not backup.exists():
                shutil.copy2(cm, backup)
        cm.write_text(text, encoding="utf-8", newline="\n")
    return (f"CLAUDE.md {'would write' if dry else 'wrote'} {added} new and {replaced} regenerated block(s) "
            f"{'to' if dry else 'in'} {cm}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--home", type=Path, help="install into this home instead of the real one (tests)")
    ap.add_argument("--research-home", type=Path, help="the researcher's data folder (default: the one "
                    "~/.claude/research-home names, else <kit>/../research-home)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-cli", action="store_true", help="do not call the claude CLI")
    a = ap.parse_args()
    try:  # a console in a legacy code page (GBK, cp1252) must not crash on a printed path
        sys.stdout.reconfigure(errors="replace")
        sys.stderr.reconfigure(errors="replace")
    except (AttributeError, ValueError):
        pass
    cd = kitlib.claude_dir(a.home)
    dry = a.dry_run
    print(f"kit: {KIT}\nclaude dir: {cd}{'  (dry run)' if dry else ''}")

    if not dry:
        cd.mkdir(parents=True, exist_ok=True)
        (cd / kitlib.KIT_POINTER).write_text(KIT.as_posix() + "\n", encoding="utf-8")
    print(f"wrote   {cd / kitlib.KIT_POINTER}")

    rh = (a.research_home or kitlib.research_home(a.home) or KIT.parent / "research-home").resolve()
    for line in seed_home(rh, dry):
        print(line)
    print(f"private {rh / 'private'}: untracked; {NEVER_SEEDED} is written by the first skill that asks, never seeded")
    if not dry:
        (cd / kitlib.HOME_POINTER).write_text(rh.as_posix() + "\n", encoding="utf-8")
    print(f"wrote   {cd / kitlib.HOME_POINTER} -> {rh}")

    rel = kitlib.release_dir(a.home)
    if not dry:
        kitlib.export_release(KIT, rel)
        kitlib.export_user_skills(KIT, cd)
    us = kitlib.user_skill_names(KIT)
    print(f"skills  {cd / kitlib.USER_SKILLS_DEST}: user-level skill(s) as committed at HEAD ({', '.join(us) or 'none'})")
    print(f"release {rel} = the plugin as committed at HEAD ({kitlib.plugin_version(KIT if dry else rel)})")

    claude = shutil.which("claude")
    cmds = [["plugin", "marketplace", "add", str(rel)], ["plugin", "install", kitlib.PLUGIN_KEY, "--scope", "user"]]
    if claude and not a.no_cli and not a.home:
        for c in cmds:
            print("$ claude", " ".join(c))
            if not dry:
                subprocess.run([claude] + c, cwd=cd)  # never from inside a project: its scope would be used
    else:
        print("Register the plugin yourself, from a folder that is not a project:\n"
              f"  claude plugin marketplace add {rel}\n  claude plugin install {kitlib.PLUGIN_KEY} --scope user")

    print(ensure_hooks(cd, KIT, dry))
    print(ensure_claude_md(cd, dry, kitlib.plugin_version(KIT if dry else rel)))

    missing = [m for m in ("pymupdf", "pypdf") if importlib.util.find_spec(m) is None]
    print("python requirements: " + ("ok" if not missing else f"missing {missing}; pip install -r tools/requirements.txt"))

    if not dry:
        args = [sys.executable, str(KIT / "tools" / "check_sync.py")]
        if a.home:
            args += ["--home", str(a.home), "--skip-installed"]
        return subprocess.run(args).returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
