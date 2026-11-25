#!/usr/bin/env python3
"""Tests for the vendored library and the install check.

- every third-party file under research-sop/vendor/hkust/ but a skill's SKILL.md is named, by
  its <plugin>/vendor/hkust/ path, in a SKILL.md or a unit of a plugin skill (vendor/README.md
  does not count: reading is routed by the routers);
- every SKILL.md kept there sits beside at least one such named file (it is kept for the
  licence of the files it ships with), and vendor/README.md names every kept file;
- research-sop/scripts/check_install.py reports installed, and each missing piece, with the
  exit code decision-rights section 5 relies on.

Run:  python -m unittest discover -s tools/tests
"""
from __future__ import annotations

import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.dont_write_bytecode = True
KIT = Path(__file__).resolve().parents[2]
PLUGIN = KIT / "research-sop"
VENDOR = PLUGIN / "vendor" / "hkust"
sys.path.insert(0, str(PLUGIN / "scripts"))
import check_install  # noqa: E402


def skill_text() -> str:
    files = sorted((PLUGIN / "skills").glob("*/SKILL.md")) + sorted((PLUGIN / "skills").glob("*/units/*.md"))
    return "\n".join(f.read_text(encoding="utf-8") for f in files)


class VendorTest(unittest.TestCase):
    def test_every_vendor_file_is_named(self):
        text = skill_text()
        readme = (PLUGIN / "vendor" / "README.md").read_text(encoding="utf-8")
        for f in sorted(VENDOR.rglob("*")):
            if not f.is_file() or f.name == "SKILL.md":
                continue
            rel = f.relative_to(PLUGIN).as_posix()
            with self.subTest(file=rel):
                self.assertIn(f"<plugin>/{rel}", text, f"{rel} is named by no route or unit: delete it")
                self.assertIn(f.name, readme, f"{rel} is missing from vendor/README.md")

    def test_the_vendored_licence_is_stated_once(self):
        """The licence of the vendored modules has one home, vendor/README.md: the kit README,
        PROVENANCE.md and CONTRACT.md point there and state none."""
        import re
        licence = re.compile(r"CC[- ]BY(?:-NC)?-SA|CC[- ]BY[- ]4\.0", re.I)
        self.assertRegex((PLUGIN / "vendor" / "README.md").read_text(encoding="utf-8"), licence)
        for f in (KIT / "README.md", PLUGIN / "PROVENANCE.md", KIT / "CONTRACT.md", PLUGIN / "README.md"):
            with self.subTest(file=f.name):
                self.assertIsNone(licence.search(f.read_text(encoding="utf-8")), f"{f.name} states a vendored licence")

    def test_kept_skill_md_ships_a_named_file(self):
        for skill_md in sorted(VENDOR.glob("*/SKILL.md")):
            with self.subTest(skill=skill_md.parent.name):
                others = [f for f in skill_md.parent.rglob("*") if f.is_file() and f.name != "SKILL.md"]
                self.assertTrue(others, f"{skill_md.parent.name}: a SKILL.md kept with no module beside it")


class InstallCheckTest(unittest.TestCase):
    def run_check(self, home: Path) -> tuple[int, str]:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = check_install.main(["--home", str(home)])
        return code, buf.getvalue()

    def test_states(self):
        with tempfile.TemporaryDirectory() as d:
            user = Path(d) / "user"
            (user / ".claude").mkdir(parents=True)
            code, out = self.run_check(user)
            self.assertEqual(code, 1)
            self.assertIn("no pointer file", out)
            home = Path(d) / "research-home"
            (user / ".claude" / "research-home").write_text(str(home) + "\n", encoding="utf-8")
            code, out = self.run_check(user)
            self.assertEqual(code, 1)
            self.assertIn("does not exist", out)
            home.mkdir()
            code, out = self.run_check(user)
            self.assertEqual(code, 1)
            self.assertIn("no researcher.md", out)
            self.assertIn("init_home.py", out)
            (home / "researcher.md").write_text("# Researcher\n", encoding="utf-8")
            code, out = self.run_check(user)
            self.assertEqual(code, 0)
            lines = out.splitlines()
            self.assertEqual(lines[0], "installed")
            self.assertEqual(lines[1], f"home: {home.as_posix()}")
            self.assertEqual(lines[2], "kit: none")  # no kit-root pointer on this machine
            self.assertEqual(lines[3], f"plugin: {PLUGIN.resolve().as_posix()}")
            (user / ".claude" / "kit-root").write_text("D:/kit\n", encoding="utf-8")
            code, out = self.run_check(user)
            self.assertEqual(out.splitlines()[2], "kit: D:/kit")


if __name__ == "__main__":
    unittest.main()
