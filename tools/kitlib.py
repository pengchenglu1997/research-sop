"""Shared helpers for the kit tools: the three roots (kit, release folder, research-home), the
installed-plugin record and the guard hook the user settings must register."""
from __future__ import annotations

import filecmp
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

PLUGIN = "research-sop"
MARKETPLACE = "research-sop"
PLUGIN_KEY = f"{PLUGIN}@{MARKETPLACE}"
# What a release exports from the kit, and nothing else: the marketplace manifest and the plugin.
RELEASE_PATHS = (".claude-plugin", PLUGIN)
# The release folder under the Claude directory: the registered marketplace. Claude Code loads a
# plugin of a local-directory marketplace in place, so this folder, not the kit checkout, is
# what every session reads; only tools/release.py writes it.
RELEASE_DIR = "research-kit"
# One line in the release folder: the commit it was exported from.
RELEASE_STAMP = "RELEASE"
# Pointer files under the Claude directory, one line each.
KIT_POINTER = "kit-root"
HOME_POINTER = "research-home"
RUNTIME_MARKERS = {".in_use", "__pycache__"}
# The PreToolUse hooks every machine with the kit registers in ~/.claude/settings.json
# (CONTRACT §4): tools/install.py adds a missing one, tools/check_sync.py checks them.
HOOKS = (
    {"matcher": "Bash", "file": "heredoc_guard.py", "status": "Checking for backslash heredocs"},
    {"matcher": "PowerShell", "file": "heredoc_guard.py", "status": "Checking for backslash here-strings"},
    {"matcher": "Agent|Task", "file": "agent_model_guard.py", "status": "Checking the sub-agent names a model"},
)
# The last line of the research kit block of the user CLAUDE.md: the release the block was written
# for. A session keeps the block it loaded at start; every router carries a generated Release line
# (tools/build_routes.py), so a session opened before a release sees the two differ.
RELEASE_LINE = "- This block is of research-sop release {version}; each router of the plugin names its own release."


def pointer_block(text: str, version: str) -> str:
    """The research kit block of the user CLAUDE.md: tools/user-claude-md.md plus the release line."""
    return text.replace("\r\n", "\n").strip() + "\n" + RELEASE_LINE.format(version=version)


# The files of a research-home that tools/install.py seeds when missing.
HOME_FOLDERS = ("venues", "records", "private")


def read_text(path: Path, encoding: str = "utf-8") -> str:
    """A kit file as text; a file that is not UTF-8 stops the tool with its name, not a traceback.
    encoding="utf-8-sig" for a file an editor may save with a byte-order mark (settings.json)."""
    try:
        return path.read_text(encoding=encoding)
    except UnicodeDecodeError as e:
        raise SystemExit(f"{path}: not UTF-8 (byte {e.start}: {e.reason}); re-save it as UTF-8 and re-run")
    except OSError as e:
        raise SystemExit(f"cannot read {path}: {e}")


def claude_dir(home: Path | None = None) -> Path:
    return (home or Path.home()) / ".claude"


def _pointer(home: Path | None, name: str) -> Path | None:
    """The path a one-line pointer file under the Claude directory names; None when it is absent."""
    f = claude_dir(home) / name
    if not f.exists():
        return None
    # utf-8-sig: an editor that saved the file with a byte-order mark must not yield a path
    # that starts with U+FEFF
    try:
        text = f.read_text(encoding="utf-8-sig").strip()
    except (OSError, UnicodeDecodeError) as e:
        raise SystemExit(f"cannot read {f}: {e}; rewrite it with tools/install.py")
    if not text:
        raise SystemExit(f"{f} is empty; rewrite it with tools/install.py")
    return Path(text)


def kit_root(home: Path | None = None, default: Path | None = None) -> Path:
    p = _pointer(home, KIT_POINTER) or default
    if p is None:
        raise SystemExit(f"no {KIT_POINTER} file in {claude_dir(home)}; run tools/install.py")
    return p


def research_home(home: Path | None = None) -> Path | None:
    """The researcher's data folder (researcher.md, preferences.md, venues/, records/, private/),
    or None on a machine where tools/install.py has not run. Tools that only read it degrade
    to their generic behaviour without it; nothing in the kit hard-codes where it is."""
    return _pointer(home, HOME_POINTER)


def release_dir(home: Path | None = None) -> Path:
    return claude_dir(home) / RELEASE_DIR


def installed_record(home: Path | None = None) -> dict | None:
    f = claude_dir(home) / "plugins" / "installed_plugins.json"
    if not f.exists():
        return None
    try:
        data = json.loads(f.read_text(encoding="utf-8"))
        rows = data.get("plugins", {}).get(PLUGIN_KEY) or []
        if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
            raise ValueError(f"the {PLUGIN_KEY} entry is not a list of records")
    except (OSError, ValueError, AttributeError) as e:
        raise ValueError(f"{f} is unreadable ({e}); reinstall: claude plugin install {PLUGIN_KEY}") from None
    user_rows = [r for r in rows if r.get("scope") == "user"] or rows
    return user_rows[0] if user_rows else None


def plugin_version(root: Path) -> str:
    """The one version of the kit: plugin.json under `root` (the kit, or a release folder)."""
    f = root / PLUGIN / ".claude-plugin" / "plugin.json"
    try:
        return json.loads(read_text(f))["version"]
    except (ValueError, KeyError, TypeError) as e:
        raise SystemExit(f"{f}: no readable version ({e})")


def export_release(kit: Path, dest: Path, ref: str = "HEAD") -> None:
    """Make `dest` hold exactly what commit `ref` holds under RELEASE_PATHS. The export is taken
    from the commit, never from the working tree, so an uncommitted edit cannot reach a session.
    Text files are written as the checkout would write them (line-ending settings applied)."""
    names = subprocess.run(["git", "-C", str(kit), "ls-tree", "-r", "-z", "--name-only", ref, "--", *RELEASE_PATHS],
                           capture_output=True, check=True).stdout.decode("utf-8").split("\0")
    names = [n for n in names if n]
    if not names:
        raise SystemExit(f"{kit}: commit {ref} holds nothing under {', '.join(RELEASE_PATHS)}")
    dest.mkdir(parents=True, exist_ok=True)
    want = set()
    for n in names:
        blob = subprocess.run(["git", "-C", str(kit), "cat-file", "--filters", f"{ref}:{n}"],
                              capture_output=True, check=True).stdout
        out = dest / n
        want.add(out.resolve())
        out.parent.mkdir(parents=True, exist_ok=True)
        if not out.exists() or out.read_bytes() != blob:
            out.write_bytes(blob)
    sha = subprocess.run(["git", "-C", str(kit), "rev-parse", ref], capture_output=True, check=True).stdout.decode().strip()
    (dest / RELEASE_STAMP).write_text(sha + "\n", encoding="utf-8")
    for top in RELEASE_PATHS:  # drop what the commit no longer holds
        base = dest / top
        if not base.is_dir():
            continue
        for p in sorted(base.rglob("*"), reverse=True):
            if any(part in RUNTIME_MARKERS for part in p.relative_to(dest).parts):
                continue
            if p.is_file() and p.resolve() not in want:
                p.unlink()
            elif p.is_dir() and not any(p.iterdir()):
                p.rmdir()


def release_commit(dest: Path) -> str | None:
    """The commit the release folder was exported from; None when it carries no stamp."""
    f = dest / RELEASE_STAMP
    return (f.read_text(encoding="utf-8").strip() or None) if f.is_file() else None


def release_diff(kit: Path, dest: Path, ref: str = "HEAD") -> list[str]:
    """Paths under RELEASE_PATHS where `dest` differs from commit `ref` (missing, extra or different
    content; a text file that differs only in CRLF against LF counts as equal)."""
    names = subprocess.run(["git", "-C", str(kit), "ls-tree", "-r", "-z", "--name-only", ref, "--", *RELEASE_PATHS],
                           capture_output=True, check=True).stdout.decode("utf-8").split("\0")
    names = {n for n in names if n}
    out = []
    for n in sorted(names):
        f = dest / n
        if not f.is_file():
            out.append(n + " (missing)")
            continue
        blob = subprocess.run(["git", "-C", str(kit), "cat-file", "blob", f"{ref}:{n}"], capture_output=True, check=True).stdout
        have = f.read_bytes()
        if have != blob and (b"\0" in blob[:8192] or have.replace(b"\r\n", b"\n") != blob.replace(b"\r\n", b"\n")):
            out.append(n)
    for top in RELEASE_PATHS:
        base = dest / top
        if base.is_dir():
            for p in base.rglob("*"):
                rel = p.relative_to(dest).as_posix()
                if p.is_file() and rel not in names and not any(part in RUNTIME_MARKERS for part in p.relative_to(dest).parts):
                    out.append(rel + " (not in the commit)")
    return out


def same_text(xa: Path, xb: Path) -> bool:
    """Equal once CRLF is read as LF (binary files: equal bytes only)."""
    da, db = xa.read_bytes(), xb.read_bytes()
    if da == db:
        return True
    if b"\0" in da[:8192] or b"\0" in db[:8192]:
        return False
    return da.replace(b"\r\n", b"\n") == db.replace(b"\r\n", b"\n")


def tree_diff(a: Path, b: Path, ignore: set[str] = RUNTIME_MARKERS, eol_insensitive: bool = False) -> list[str]:
    """Relative paths that differ between two trees (missing on either side or different bytes).
    eol_insensitive: a text file whose only difference is CRLF against LF counts as equal."""
    out = []

    def walk(rel: Path):
        pa, pb = a / rel, b / rel
        names = set()
        if pa.is_dir():
            names |= {n for n in os.listdir(pa)}
        if pb.is_dir():
            names |= {n for n in os.listdir(pb)}
        for n in sorted(names):
            if n in ignore:
                continue
            r = rel / n
            xa, xb = a / r, b / r
            if xa.is_dir() or xb.is_dir():
                if not (xa.is_dir() and xb.is_dir()):
                    out.append(r.as_posix() + "/ (only on one side)")
                    continue
                walk(r)
            elif not xa.exists() or not xb.exists():
                out.append(r.as_posix() + " (only on one side)")
            elif not filecmp.cmp(xa, xb, shallow=False) and not (eol_insensitive and same_text(xa, xb)):
                out.append(r.as_posix())

    walk(Path("."))
    return out


def hook_command(kit: Path, file: str) -> str:
    return f'python "{(kit / "tools" / "hooks" / file).as_posix()}"'


def _norm(s: str) -> str:
    return s.replace("\\", "/").lower()


def _tool_words(matcher: str) -> set[str]:
    """The tool names a matcher alternation lists, order and grouping ignored."""
    return set(re.findall(r"[A-Za-z_]+", matcher)) - {"mcp__", "__"}


def matcher_covers(have: str, need: str) -> bool:
    """A group matcher that is empty or "*" covers every tool; otherwise it must list every tool
    name the needed matcher lists."""
    return have.strip() in ("", "*") or _tool_words(need) <= _tool_words(have)


def hook_problems(settings: dict, kit: Path) -> list[str]:
    """The HOOKS entries missing from a parsed settings.json: each needs a PreToolUse group whose
    matcher covers the hook's matcher (matcher_covers) and whose command runs this kit's hook file."""
    groups = (settings.get("hooks") or {}).get("PreToolUse") or [] if isinstance(settings, dict) else []
    out = []
    for spec in HOOKS:
        want = _norm((kit / "tools" / "hooks" / spec["file"]).as_posix())
        ok = False
        for g in groups if isinstance(groups, list) else []:
            if not isinstance(g, dict) or not matcher_covers(str(g.get("matcher", "")), spec["matcher"]):
                continue
            if any(isinstance(h, dict) and want in _norm(str(h.get("command", ""))) for h in g.get("hooks") or []):
                ok = True
        if not ok:
            out.append(f"{spec['file']} (matcher {spec['matcher']})")
    return out


# ---------------------------------------------------------------- user-level skills
# General-purpose skills the kit maintains are not part of the plugin: their source is
# <kit>/user-skills/<name>/ and a release exports each to <claude dir>/skills/<name>/, where every
# project sees it. A skill is in exactly one of the two places (CONTRACT §1).
USER_SKILLS = "user-skills"
USER_SKILLS_DEST = "skills"


def _ls(kit: Path, ref: str, *paths: str) -> list[str]:
    out = subprocess.run(["git", "-C", str(kit), "ls-tree", "-r", "-z", "--name-only", ref, "--", *paths],
                         capture_output=True, check=True).stdout.decode("utf-8").split("\0")
    return [n for n in out if n]


def user_skill_names(kit: Path, ref: str = "HEAD") -> list[str]:
    return sorted({n.split("/")[1] for n in _ls(kit, ref, USER_SKILLS) if n.count("/") >= 2})


def export_user_skills(kit: Path, cd: Path, ref: str = "HEAD") -> list[str]:
    """Make <cd>/skills/<name>/ hold exactly what commit `ref` holds under user-skills/<name>/, for
    every skill there. Other folders under <cd>/skills/ (another tool's, the user's own) are not
    touched. Returns the names exported."""
    names = user_skill_names(kit, ref)
    for name in names:
        dest = cd / USER_SKILLS_DEST / name
        want = set()
        for n in _ls(kit, ref, f"{USER_SKILLS}/{name}"):
            blob = subprocess.run(["git", "-C", str(kit), "cat-file", "--filters", f"{ref}:{n}"],
                                  capture_output=True, check=True).stdout
            out = dest / n.split("/", 2)[2]
            want.add(out.resolve())
            out.parent.mkdir(parents=True, exist_ok=True)
            if not out.exists() or out.read_bytes() != blob:
                out.write_bytes(blob)
        for p in sorted(dest.rglob("*"), reverse=True):
            if any(part in RUNTIME_MARKERS for part in p.relative_to(dest).parts):
                continue
            if p.is_file() and p.resolve() not in want:
                p.unlink()
            elif p.is_dir() and not any(p.iterdir()):
                p.rmdir()
    return names


def user_skills_diff(kit: Path, cd: Path, ref: str = "HEAD") -> list[str]:
    """Paths where an exported user-level skill differs from commit `ref` (missing, extra or
    different content; CRLF against LF in a text file counts as equal)."""
    out = []
    for name in user_skill_names(kit, ref):
        dest = cd / USER_SKILLS_DEST / name
        names = {n.split("/", 2)[2]: n for n in _ls(kit, ref, f"{USER_SKILLS}/{name}")}
        for rel, n in sorted(names.items()):
            f = dest / rel
            if not f.is_file():
                out.append(f"{name}/{rel} (missing)")
                continue
            blob = subprocess.run(["git", "-C", str(kit), "cat-file", "blob", f"{ref}:{n}"], capture_output=True, check=True).stdout
            have = f.read_bytes()
            if have != blob and (b"\0" in blob[:8192] or have.replace(b"\r\n", b"\n") != blob.replace(b"\r\n", b"\n")):
                out.append(f"{name}/{rel}")
        if dest.is_dir():
            for p in dest.rglob("*"):
                rel = p.relative_to(dest).as_posix()
                if p.is_file() and rel not in names and not any(part in RUNTIME_MARKERS for part in p.relative_to(dest).parts):
                    out.append(f"{name}/{rel} (not in the commit)")
    return out
