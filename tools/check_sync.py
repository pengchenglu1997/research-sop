#!/usr/bin/env python3
"""Check that this machine's installation agrees with the kit.

What must agree: the two pointer files and the folders they name; the release folder and the
commit it was exported from; the registered marketplace and the installed-plugin record; the
two blocks of the user CLAUDE.md; the guard hook in the user settings.

Usage: python tools/check_sync.py [--kit DIR] [--home DIR] [--skip-installed]
Exit 0 when every check passes, 1 otherwise; a kit file that cannot be read stops it with a
message naming the file.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kitlib  # noqa: E402

CLAUDE_MD_BLOCK = Path("tools") / "user-claude-md.md"
RULES = Path(kitlib.PLUGIN) / "rules" / "red-lines.md"
HOME_FILES = ("researcher.md", "preferences.md")


def nl(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def short_form(rules: str) -> str | None:
    """The ```markdown block under red-lines.md '## The text', newline-normalized and stripped:
    the one text of the red lines, which the user CLAUDE.md carries verbatim (install.py writes it)."""
    parts = re.split(r"^## The text\s*$", nl(rules), maxsplit=1, flags=re.M)
    m = re.search(r"^```markdown\n(.*?)^```", parts[1], re.M | re.S) if len(parts) == 2 else None
    return m.group(1).strip() if m else None


def block_problem(block: str, live: str) -> str | None:
    """None when `live` carries `block` verbatim; otherwise what is wrong."""
    if block in live:
        return None
    have = live.split("\n")
    bad = [ln for ln in block.split("\n") if ln.strip() and ln not in have]
    return (f"{len(bad)} line(s) missing or changed, first: {bad[0][:60]!r}" if bad
            else "lines present but not as one contiguous block")


def crlf_share(data: bytes) -> tuple[int, float]:
    """(line count, share of line ends that are CRLF)."""
    n = data.count(b"\n")
    return n, (data.count(b"\r\n") / n if n else 0.0)


def converted_files(kit: Path) -> list[str]:
    """Tracked files changed since HEAD whose line ends flipped wholesale (CRLF share moved by
    half or more): a session that read a file and wrote it back with the other ending, which
    shows as a whole-file diff and hides the real edit. A mixed file keeps its mix; appending
    lines in the other ending moves the share only a little and passes."""
    try:
        names = subprocess.run(["git", "-C", str(kit), "diff", "--name-only", "-z", "HEAD"],
                               capture_output=True, check=True).stdout.decode("utf-8").split("\0")
    except (OSError, subprocess.CalledProcessError):
        return []
    out = []
    for n in filter(None, names):
        f = kit / n
        if not f.is_file():
            continue
        try:
            # --filters gives the blob as a checkout would write it (core.autocrlf, eol
            # attributes), so a clone with autocrlf=true is not reported as converted
            old = subprocess.run(["git", "-C", str(kit), "cat-file", "--filters", "HEAD:" + n],
                                 capture_output=True, check=True).stdout
        except subprocess.CalledProcessError:
            continue
        new = f.read_bytes()
        if b"\0" in old[:8192] or b"\0" in new[:8192]:
            continue
        (lo, so), (ln, sn) = crlf_share(old), crlf_share(new)
        if min(lo, ln) >= 10 and abs(so - sn) >= 0.5:
            out.append(f"{n} (CRLF {so:.0%} -> {sn:.0%})")
    return out


def marketplace_path(cd: Path) -> Path | None:
    """The folder the registered marketplace names, or None."""
    f = cd / "plugins" / "known_marketplaces.json"
    try:
        src = json.loads(f.read_text(encoding="utf-8")).get(kitlib.MARKETPLACE, {}).get("source", {})
    except (OSError, ValueError, AttributeError):
        return None
    return Path(src["path"]) if isinstance(src, dict) and src.get("path") else None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--kit", type=Path)
    ap.add_argument("--home", type=Path, help="fake home for tests (default: real home)")
    ap.add_argument("--skip-installed", action="store_true",
                    help="skip what only a real home has: the CLI's records, the user CLAUDE.md and settings")
    a = ap.parse_args()
    try:  # a console in a legacy code page (GBK, cp1252) must not crash on a printed path
        sys.stdout.reconfigure(errors="replace")
        sys.stderr.reconfigure(errors="replace")
    except (AttributeError, ValueError):
        pass
    kit = (a.kit or kitlib.kit_root(a.home, Path(__file__).resolve().parent.parent)).resolve()
    cd = kitlib.claude_dir(a.home)
    fails, notes = [], []

    def check(ok: bool, msg: str):
        (notes if ok else fails).append(("PASS " if ok else "FAIL ") + msg)

    # 1. the pointer files and what they name
    kr = cd / kitlib.KIT_POINTER
    check(kr.exists() and kitlib.kit_root(a.home).resolve() == kit, f"~/.claude/{kitlib.KIT_POINTER} names {kit}")
    rh = kitlib.research_home(a.home)
    check(rh is not None and rh.is_dir(), f"~/.claude/{kitlib.HOME_POINTER} names an existing folder (got {rh})")
    if rh is not None and rh.is_dir():
        lacking = [n for n in HOME_FILES if not (rh / n).is_file()] + [d + "/" for d in kitlib.HOME_FOLDERS if not (rh / d).is_dir()]
        check(not lacking, f"research-home holds its files and folders{(' (missing: ' + ', '.join(lacking) + ')') if lacking else ''}")
        check(kit not in [rh.resolve(), *rh.resolve().parents] and rh.resolve() not in kit.parents,
              "research-home and the kit are separate folders, neither inside the other")
        ign = subprocess.run(["git", "-C", str(rh), "check-ignore", "-q", "private/researcher-private.md"], capture_output=True)
        check(ign.returncode == 0, "research-home is a git repository that ignores private/ (run tools/install.py)")

    # 2. the release folder is an unedited export of a commit of this kit
    pv = kitlib.plugin_version(kit)
    rel = kitlib.release_dir(a.home)
    sha = kitlib.release_commit(rel)
    check(sha is not None, f"the release folder {rel} exists and names its commit (run tools/release.py or tools/install.py)")
    if sha:
        known = subprocess.run(["git", "-C", str(kit), "cat-file", "-e", sha + "^{commit}"], capture_output=True).returncode == 0
        check(known, f"the release commit {sha[:10]} is a commit of this kit")
        if known:
            d = kitlib.release_diff(kit, rel, sha)
            check(not d, f"the release folder = commit {sha[:10]}{(' diff: ' + ', '.join(d[:5])) if d else ''} "
                         "(it is never edited by hand)")
            ud = kitlib.user_skills_diff(kit, cd, sha)
            check(not ud, f"the user-level skills under ~/.claude/skills = commit {sha[:10]} "
                          f"({', '.join(kitlib.user_skill_names(kit, sha)) or 'none'})"
                          f"{(' diff: ' + ', '.join(ud[:5])) if ud else ''} (exported by a release, never edited there)")
            ahead = subprocess.run(["git", "-C", str(kit), "diff", "--name-only", sha, "HEAD", "--", *kitlib.RELEASE_PATHS,
                                    kitlib.USER_SKILLS],
                                   capture_output=True, text=True).stdout.split()
            if ahead:
                notes.append(f"NOTE {len(ahead)} plugin or user-skill file(s) committed since the release are not delivered yet "
                             f"(e.g. {ahead[0]}); run tools/release.py")
        rv = kitlib.plugin_version(rel)
        notes.append(f"NOTE kit plugin.json {pv}, released {rv}")

    if not a.skip_installed:
        # 3. the CLI's records point at the release folder and its version
        mp = marketplace_path(cd)
        check(mp is not None and mp.resolve() == rel.resolve(),
              f"the marketplace {kitlib.MARKETPLACE} is registered at the release folder (got {mp}); a marketplace "
              "at the kit checkout would make every uncommitted edit live")
        try:
            rec = kitlib.installed_record(a.home)
            check(rec is not None, f"{kitlib.PLUGIN} is installed")
        except ValueError as e:
            rec = None
            check(False, f"the installed-plugin record is readable: {e}")
        if rec and sha:
            check(rec.get("version") == kitlib.plugin_version(rel),
                  f"installed record version {rec.get('version')} = released {kitlib.plugin_version(rel)}")

        # 4. the user CLAUDE.md carries the kit's two blocks verbatim
        cm = cd / "CLAUDE.md"
        live = nl(kitlib.read_text(cm)) if cm.exists() else ""
        released = kitlib.plugin_version(rel) if sha else pv
        pointers = kitlib.pointer_block(nl(kitlib.read_text(kit / CLAUDE_MD_BLOCK)), released)
        why = block_problem(pointers, live)
        check(why is None, f"~/.claude/CLAUDE.md carries {CLAUDE_MD_BLOCK.as_posix()} verbatim, its release line naming "
                           f"{released}" + (f" ({why}; run tools/install.py)" if why else ""))
        block = short_form(kitlib.read_text(kit / RULES))
        if block is None:
            check(False, "rules/red-lines.md has a '## The text' section with a ```markdown block")
        else:
            why = block_problem(block, live)
            check(why is None, "~/.claude/CLAUDE.md carries the red lines of rules/red-lines.md verbatim" + (f" ({why})" if why else ""))

        # 5. the guard hook is registered (CONTRACT §4; tools/install.py adds a missing one)
        sf = cd / "settings.json"
        try:
            settings = json.loads(kitlib.read_text(sf, "utf-8-sig")) if sf.exists() else {}
        except ValueError as e:
            settings = None
            check(False, f"~/.claude/settings.json is valid JSON ({e})")
        if settings is not None:
            miss = kitlib.hook_problems(settings, kit)
            check(not miss, "~/.claude/settings.json registers the kit's guard hook"
                  + (f" (missing: {'; '.join(miss)}; run tools/install.py)" if miss else ""))

    # 6. no tracked file had its line ends converted wholesale since HEAD
    conv = converted_files(kit)
    check(not conv, "no tracked file's line ends converted wholesale since HEAD"
          + (f" (restore the committed ending: {', '.join(conv[:5])})" if conv else ""))

    for n in notes + fails:
        print(n)
    print(f"\ncheck_sync: {sum(n.startswith('PASS') for n in notes)} pass, {len(fails)} fail")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
