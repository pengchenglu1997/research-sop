#!/usr/bin/env python3
"""PreToolUse hook on the sub-agent tool: refuse a call that names no model, or a forbidden one.

rules/workers.md: no stage inherits the session model; every sub-agent call names the model of
its class. A call that omits `model` resolves through the agent definition, an environment
variable or the parent's model, none of which this rule allows. The rule lived only as text and
was broken in the trials (a desk-screen agent started with no model); this hook enforces it.

The hook input of the sub-agent tool (Claude Code hooks reference, PreToolUse): `tool_name` is
"Agent" ("Task" before the 2.1.63 rename; both are matched), and `tool_input` carries `prompt`,
`description`, `subagent_type` and the optional `model` alias. Denies, with the rule as the
reason, a call whose `model` is missing or empty, or names a model in `forbidden_models` of
research-sop/rules/workers.json. Everything else passes.

The rule is the research kit's, so the hook acts only in a research project: the payload's `cwd`
or a folder above it holds RESEARCH_STATUS.md, or a .claude/settings.local.json or
.claude/settings.json that enables the research-sop plugin. The hook is registered in the user
settings and so runs in every project; anywhere else it passes every call.

Registered for the matcher "Agent|Task" (kitlib.HOOKS). Reads the hook JSON on stdin; prints a
PreToolUse decision on stdout; exits 0, and never blocks on a malformed payload.
"""
import json
import sys
from pathlib import Path

TOOLS = ("Agent", "Task")
WORKERS = Path(__file__).resolve().parents[2] / "research-sop" / "rules" / "workers.json"

MISSING = ("Blocked by the agent model guard (research-sop rules/workers.md): this sub-agent call "
           "names no model, so it would inherit one. Name the model of the job's class in the "
           "call's `model` parameter: haiku for fetch, sonnet for extract, opus for judge.")
FORBIDDEN = ("Blocked by the agent model guard (research-sop rules/workers.md): the model '{model}' "
             "is forbidden for any worker. Name the model of the job's class instead.")


def forbidden_models() -> set[str]:
    try:
        return {str(m).lower() for m in json.loads(WORKERS.read_text(encoding="utf-8")).get("forbidden_models", [])}
    except (OSError, ValueError):
        return set()


def research_project(cwd) -> bool:
    """Whether cwd, or a folder above it, is a research project (module docstring)."""
    if not cwd:
        return False
    here = Path(str(cwd))
    for d in (here, *here.parents):
        if (d / "RESEARCH_STATUS.md").is_file():
            return True
        for name in ("settings.local.json", "settings.json"):
            try:
                enabled = json.loads((d / ".claude" / name).read_text(encoding="utf-8")).get("enabledPlugins")
            except (OSError, ValueError, AttributeError):
                continue
            if isinstance(enabled, dict) and any(str(k).startswith("research-sop@") and v for k, v in enabled.items()):
                return True
    return False


def decision(data: dict) -> str | None:
    """The deny reason for a hook payload, or None when the call passes."""
    if data.get("tool_name") not in TOOLS or not research_project(data.get("cwd")):
        return None
    ti = data.get("tool_input") or {}
    model = str(ti.get("model") or "").strip()
    if not model:
        return MISSING
    low = model.lower()
    for bad in forbidden_models():
        if low == bad or low.startswith(f"claude-{bad}"):
            return FORBIDDEN.format(model=model)
    return None


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except (ValueError, OSError):
        return 0
    reason = decision(data) if isinstance(data, dict) else None
    if reason:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
