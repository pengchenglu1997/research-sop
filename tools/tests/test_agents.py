"""The plugin's class agents match rules/workers.json, and its SessionStart hook prints the red lines and routes."""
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
        self.assertIn("# research-sop routes", ctx)
        self.assertNotIn("<plugin>/", ctx)

    def test_routes_name_real_skills_and_files(self):
        text = (PLUGIN / "hooks/session-routes.md").read_text(encoding="utf-8")
        routes = re.search(r"```markdown\n(.*?)\n```", text, re.S).group(1)
        skills = set(re.findall(r"research-sop:([a-z-]+)", routes))
        self.assertTrue(skills)
        for s in skills:
            with self.subTest(skill=s):
                self.assertTrue((PLUGIN / "skills" / s / "SKILL.md").exists())
        for f in re.findall(r"<plugin>/([\w/.-]+\.md)", routes):
            with self.subTest(file=f):
                self.assertTrue((PLUGIN / f).exists())
        # The always-on budget of docs/reviews/2026-11-27-architecture.md is about 8,000 characters with
        # the red lines (4,456); the task index takes at most 4,000 of it.
        self.assertLess(len(routes), 4000, "the routes are read at the start of every session: keep them short")


if __name__ == "__main__":
    unittest.main()
