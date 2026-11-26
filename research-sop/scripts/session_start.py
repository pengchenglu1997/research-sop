#!/usr/bin/env python3
"""SessionStart hook of the plugin: put the red lines and the session routes into every session.

Reads two fenced blocks: the one text of the red lines (rules/red-lines.md) and the routes
that send a task to its skill or rule (hooks/session-routes.md). It points their paths at
this plugin's own folder and prints them as the hook's additionalContext. It prints even when
the user CLAUDE.md also carries the red lines (tools/install.py writes them there): a session
started with --setting-sources or another config folder may not load that file, and a hook
cannot tell which was loaded. A block that cannot be read is left out; any failure prints
nothing and exits 0: a hook must not stop a session from starting.

Usage (hooks/hooks.json): python3 "${CLAUDE_PLUGIN_ROOT}/scripts/session_start.py"
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1]
BLOCKS = [
    (PLUGIN / "rules" / "red-lines.md", "# Red lines (every project, always in force)"),
    (PLUGIN / "hooks" / "session-routes.md", "# research-sop routes"),
]


def block(path: Path, head: str) -> str | None:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None
    m = re.search(r"```markdown\n(.*?)\n```", text, re.S)
    if not m or not m.group(1).startswith(head):
        return None
    root = PLUGIN.as_posix() + "/"
    return m.group(1).replace("~/.claude/research-kit/research-sop/", root).replace("<plugin>/", root)


def context() -> str | None:
    parts = [b for b in (block(p, h) for p, h in BLOCKS) if b]
    return "From the research-sop plugin:\n" + "\n\n".join(parts) if parts else None


def main() -> int:
    try:
        c = context()
        if c:
            out = {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": c}}
            sys.stdout.write(json.dumps(out))
    except Exception:  # noqa: BLE001 - a hook never blocks a session
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
