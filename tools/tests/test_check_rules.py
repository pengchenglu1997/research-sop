"""check_rules.py: a rule's home passage repeated in another file fails, a citation of it passes; RUN
is checked against the real tree (no hit) and against every registered rule (its home passage
pasted into another file is caught)."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent
KIT = TOOLS.parent
sys.path.insert(0, str(TOOLS))
import check_rules as cr  # noqa: E402

REGISTRY = """## 5. Rules and their homes

| Id | Home | Home anchor |
|---|---|---|
| R-X | `research-sop/rules/gates.md` §0 | `Severity\\.\\*\\* MAJOR` |
"""
HOME = ("**Severity.** MAJOR means a condition on the next gate: the gate passes with the condition "
        "written into the next phase's checklist, and the condition is closed before that gate runs.\n")


class CheckRules(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.kit = Path(self.td.name)
        rules = self.kit / "research-sop" / "rules"
        rules.mkdir(parents=True)
        (rules / "gates.md").write_text(HOME, encoding="utf-8")
        (self.kit / "research-sop" / "skills").mkdir()
        (self.kit / "CONTRACT.md").write_text(REGISTRY, encoding="utf-8")

    def tearDown(self):
        self.td.cleanup()

    def run_check(self, *extra):
        return subprocess.run([sys.executable, str(TOOLS / "check_rules.py"), "--kit", str(self.kit), "--no-data-roots",
                               *extra], capture_output=True, text=True, encoding="utf-8")

    def test_clean_passes(self):
        p = self.run_check()
        self.assertEqual(p.returncode, 0, p.stdout)

    def test_restatement_fails_rewrapped_and_repunctuated(self):
        (self.kit / "research-sop" / "skills" / "other.md").write_text(
            "Intro.\n\nAs a rule, MAJOR means: a condition on the next gate; the gate passes\nwith the condition "
            "written into the next phase's checklist.\n", encoding="utf-8")
        p = self.run_check()
        self.assertEqual(p.returncode, 1, p.stdout)
        self.assertIn("research-sop/skills/other.md:3", p.stdout)

    def test_a_citation_passes(self):
        (self.kit / "research-sop" / "skills" / "other.md").write_text(
            "A MAJOR finding is graded as `<plugin>/rules/gates.md` §0 says (registry R-X): a condition on the "
            "next gate.\n", encoding="utf-8")
        p = self.run_check()
        self.assertEqual(p.returncode, 0, p.stdout)

    def test_the_user_claude_md_block_and_a_data_root_are_scanned(self):
        (self.kit / "tools").mkdir()
        (self.kit / "tools" / "user-claude-md.md").write_text(HOME, encoding="utf-8")
        p = self.run_check()
        self.assertIn("tools/user-claude-md.md:1", p.stdout)
        (self.kit / "tools" / "user-claude-md.md").unlink()
        home = self.kit / "home"
        home.mkdir()
        (home / "preferences.md").write_text("- 2026-11-03: " + HOME, encoding="utf-8")
        p = subprocess.run([sys.executable, str(TOOLS / "check_rules.py"), "--kit", str(self.kit), "--home", str(home)],
                           capture_output=True, text=True, encoding="utf-8")
        self.assertIn("<home>/preferences.md:1", p.stdout)

    def test_missing_anchor_and_old_registry_rows_fail(self):
        (self.kit / "research-sop" / "rules" / "gates.md").write_text("nothing here\n", encoding="utf-8")
        p = self.run_check()
        self.assertEqual(p.returncode, 1, p.stdout)
        self.assertIn("home anchor not found", p.stdout)
        (self.kit / "CONTRACT.md").write_text(REGISTRY.replace("| R-X |", "| R-X | a restated rule |"), encoding="utf-8")
        p = self.run_check()
        self.assertNotEqual(p.returncode, 0)


class RunLengthOnTheRealTree(unittest.TestCase):
    """The two bounds RUN was chosen between: the real tree passes, and every registered rule's home
    passage, pasted into another file, is caught."""

    @classmethod
    def setUpClass(cls):
        cls.rows = cr.registry_rows((KIT / "CONTRACT.md").read_text(encoding="utf-8"))

    def test_the_real_tree_passes(self):
        p = subprocess.run([sys.executable, str(TOOLS / "check_rules.py"), "--no-data-roots"],
                           capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(p.returncode, 0, p.stdout)

    def test_every_rule_pasted_elsewhere_is_caught(self):
        self.assertEqual(len(self.rows), 38)
        files = [(rel, cr.paragraphs(rel, f)) for rel, f in cr.scanned_files(KIT, {})]
        self.assertEqual(cr.problems(KIT, self.rows, files), [])
        with tempfile.TemporaryDirectory() as d:
            paste = Path(d) / "pasted.md"
            for rid, home, anchor in self.rows:
                with self.subTest(rule=rid):
                    passage = cr.home_passage(cr.paragraphs(home, KIT / home), anchor)
                    self.assertIsNotNone(passage, rid)
                    self.assertGreaterEqual(len(cr.words(passage)), cr.RUN, f"{rid}: home passage shorter than RUN")
                    paste.write_text("A copied rule:\n\n" + passage + "\n", encoding="utf-8")
                    got = cr.problems(KIT, [(rid, home, anchor)], files + [("pasted.md", cr.paragraphs("pasted.md", paste))])
                    self.assertTrue(any(g.startswith(f"{rid}: restated outside {home}: pasted.md:3") for g in got), got)


if __name__ == "__main__":
    unittest.main()
