#!/usr/bin/env python3
"""SessionStart hook of the plugin: put the red lines into every session's context.

Reads the one text of the red lines, the fenced block of rules/red-lines.md, points its
"Cases and scope" path at this plugin's own folder, and prints it as the hook's
additionalContext. It prints even when the user CLAUDE.md also carries the block
(tools/install.py writes it there): a session started with --setting-sources or another
config folder may not load that file, and a hook cannot tell which was loaded. Any failure
prints nothing and exits 0: a hook must not stop a session from starting.

Usage (hooks/hooks.json): python3 "${CLAUDE_PLUGIN_ROOT}/scripts/session_start.py"
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1]
HEAD = "# Red lines (every project, always in force)"


def block() -> str | None:
    text = (PLUGIN / "rules" / "red-lines.md").read_text(encoding="utf-8")
    m = re.search(r"```markdown\n(.*?)\n```", text, re.S)
    if not m or not m.group(1).startswith(HEAD):
        return None
    return m.group(1).replace("~/.claude/research-kit/research-sop/", PLUGIN.as_posix() + "/")


def main() -> int:
    try:
        b = block()
        if b:
            out = {"hookSpecificOutput": {"hookEventName": "SessionStart",
                                          "additionalContext": "From the research-sop plugin:\n" + b}}
            sys.stdout.write(json.dumps(out))
    except Exception:  # noqa: BLE001 - a hook never blocks a session
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
