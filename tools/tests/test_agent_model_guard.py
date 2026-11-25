"""tools/hooks/agent_model_guard.py: which sub-agent calls it refuses, and its registration."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[1]
HOOK = TOOLS_DIR / "hooks" / "agent_model_guard.py"
sys.path.insert(0, str(TOOLS_DIR))
import kitlib  # noqa: E402


def decide(payload):
    p = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(payload) if not isinstance(payload, str) else payload,
                       capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    return json.loads(p.stdout)["hookSpecificOutput"]["permissionDecision"] if p.stdout.strip() else "pass"


def agent(tool="Agent", **ti):
    base = {"description": "Fetch a page", "prompt": "Read the page", "subagent_type": "general-purpose"}
    base.update(ti)
    return {"hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": base, "cwd": PROJECT}


_TD = tempfile.TemporaryDirectory()
PROJECT = str(Path(_TD.name) / "project" / "sub")      # a folder below the status file
Path(PROJECT).mkdir(parents=True)
(Path(PROJECT).parent / "RESEARCH_STATUS.md").write_text("# status", encoding="utf-8")
OTHER = str(Path(_TD.name) / "other")
Path(OTHER).mkdir()
ENABLED = str(Path(_TD.name) / "enabled")
(Path(ENABLED) / ".claude").mkdir(parents=True)
(Path(ENABLED) / ".claude" / "settings.local.json").write_text(
    json.dumps({"enabledPlugins": {"research-sop@research-sop": True}}), encoding="utf-8")


class AgentModelGuard(unittest.TestCase):
    def test_a_call_without_a_model_is_denied(self):
        self.assertEqual(decide(agent()), "deny")
        self.assertEqual(decide(agent(model="")), "deny")
        self.assertEqual(decide(agent(model=None)), "deny")

    def test_outside_a_research_project_every_call_passes(self):
        self.assertEqual(decide({**agent(), "cwd": OTHER}), "pass")
        payload = agent()
        del payload["cwd"]
        self.assertEqual(decide(payload), "pass")
        self.assertEqual(decide({**agent(), "cwd": ENABLED}), "deny")

    def test_the_old_tool_name_is_covered(self):
        self.assertEqual(decide(agent(tool="Task")), "deny")
        self.assertEqual(decide(agent(tool="Task", model="haiku")), "pass")

    def test_a_named_model_passes(self):
        for m in ("haiku", "sonnet", "opus"):
            self.assertEqual(decide(agent(model=m)), "pass", m)

    def test_a_forbidden_model_is_denied(self):
        forbidden = json.loads((TOOLS_DIR.parent / "research-sop" / "rules" / "workers.json")
                               .read_text(encoding="utf-8"))["forbidden_models"]
        self.assertTrue(forbidden)
        for m in forbidden:
            self.assertEqual(decide(agent(model=m)), "deny", m)

    def test_other_tools_and_bad_payloads_pass(self):
        self.assertEqual(decide({"tool_name": "Bash", "tool_input": {"command": "ls"}}), "pass")
        self.assertEqual(decide("not json"), "pass")

    def test_install_registers_it_beside_the_heredoc_guard(self):
        files = {(s["matcher"], s["file"]) for s in kitlib.HOOKS}
        self.assertIn(("Agent|Task", "agent_model_guard.py"), files)
        self.assertIn(("Bash", "heredoc_guard.py"), files)
        kit = TOOLS_DIR.parent
        ok = {"hooks": {"PreToolUse": [{"matcher": s["matcher"], "hooks": [
            {"type": "command", "command": kitlib.hook_command(kit, s["file"])}]} for s in kitlib.HOOKS]}}
        self.assertEqual(kitlib.hook_problems(ok, kit), [])
        without = {"hooks": {"PreToolUse": [g for g in ok["hooks"]["PreToolUse"] if g["matcher"] != "Agent|Task"]}}
        self.assertEqual(kitlib.hook_problems(without, kit), ["agent_model_guard.py (matcher Agent|Task)"])


if __name__ == "__main__":
    unittest.main()
