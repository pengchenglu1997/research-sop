"""The plugin's class agents match rules/workers.json, and its SessionStart hook prints the red lines."""
import json
import os
import pathlib
import re
import subprocess
import sys
import unittest

PLUGIN = pathlib.Path(__file__).resolve().parents[2] / "research-sop"


def front(path: pathlib.Path) -> dict:
    m = re.match(r"---\n(.*?)\n---\n", path.read_text(encoding="utf-8"), re.S)
    return dict(line.split(": ", 1) for line in m.group(1).splitlines())


class ClassAgents(unittest.TestCase):
    def test_one_agent_per_in_session_class(self):
        classes = json.loads((PLUGIN / "rules/workers.json").read_text(encoding="utf-8"))["classes"]
        agents = {p.stem: front(p) for p in (PLUGIN / "agents").glob("*.md")}
        want = {k for k, v in classes.items() if v["worker"] == "agent"}
        self.assertEqual(set(agents), want)
        for name, f in agents.items():
            with self.subTest(agent=name):
                self.assertEqual(f["name"], name)
                self.assertEqual(f["model"], classes[name]["model"])
                self.assertNotIn(f["model"], json.loads((PLUGIN / "rules/workers.json").read_text(encoding="utf-8"))["forbidden_models"])


class SessionStartHook(unittest.TestCase):
    def test_prints_the_red_lines(self):
        hooks = json.loads((PLUGIN / "hooks/hooks.json").read_text(encoding="utf-8"))
        self.assertIn("session_start.py", hooks["hooks"]["SessionStart"][0]["hooks"][0]["command"])
        r = subprocess.run([sys.executable, str(PLUGIN / "scripts/session_start.py")], capture_output=True,
                           text=True, encoding="utf-8", env=dict(os.environ), timeout=60)
        self.assertEqual(r.returncode, 0)
        ctx = json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("# Red lines (every project, always in force)", ctx)
        self.assertIn("\n10. ", ctx)
        self.assertNotIn("~/.claude/research-kit", ctx)


if __name__ == "__main__":
    unittest.main()
