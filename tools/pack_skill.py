"""Export just the standalone research-sop skill, including shared verification tools."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

PLUGIN = Path(__file__).resolve().parents[1] / "research-sop"
SKILL = PLUGIN / "skills" / "research-sop"
TOOLS = ("check_stats", "verify_quotes", "textsplit", "texclean", "cite_keys", "scan_submission")


def sources():
    yield "SKILL.md", SKILL / "SKILL.md"
    for pattern in ("scripts/*.py", "references/*.md"):
        for path in sorted(SKILL.glob(pattern)):
            yield path.relative_to(SKILL).as_posix(), path
    for name in TOOLS:
        yield f"scripts/{name}.py", PLUGIN / "scripts" / f"{name}.py"
    for path in [PLUGIN / "LICENSE", PLUGIN / "THIRD_PARTY_NOTICES.md",
                 PLUGIN / "PROVENANCE.md", *sorted((PLUGIN / "LICENSES").rglob("*"))]:
        if path.is_file():
            yield path.relative_to(PLUGIN).as_posix(), path


def export(output):
    version = json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))["version"]
    files = dict(sources())
    for path in files.values():
        if path.is_symlink() or not path.resolve().is_relative_to(PLUGIN) or not path.is_file():
            raise ValueError(f"Invalid package input: {path}")
    with ZipFile(output, "x", compression=ZIP_DEFLATED) as archive:
        for name, path in files.items():
            member = ZipInfo("research-sop/" + name)
            archive.writestr(member, path.read_bytes(), compress_type=ZIP_DEFLATED)
        archive.writestr(ZipInfo("research-sop/VERSION"), version + "\n")
    with ZipFile(output) as archive:
        if archive.testzip() is not None:
            raise ValueError("Unreadable package")
    return version


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path, help="New zip file in an existing directory")
    args = cli.parse_args()
    print("research-sop", export(args.output), args.output)
