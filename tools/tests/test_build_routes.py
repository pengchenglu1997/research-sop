"""build_routes.py: the generated report shape and Release line, and --check on a stale block, a
route to a missing unit, an orphan unit, a unit without a Job line, a unit that lists a load, a
units table brought back and a locator heading the home template lacks; --list prints the
catalogue and writes no file; the real kit passes --check."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent
SCRIPT = TOOLS / "build_routes.py"

SKILL_MD = """---
name: demo
description: A demo skill.
---

<!-- release:begin -->
<!-- release:end -->

# Demo

## Routes

| Task | The user says | Units, in order | Scripts |
|---|---|---|---|
| Write | "write" | `alpha.md`, `beta.md`; also `<plugin>/rules/red-lines.md` | |

Hard rule: read `units/alpha.md` first.

## The report

<!-- report:begin -->
<!-- report:end -->
"""


def unit(title: str, job: str | None, body: str = "Some text of the unit.") -> str:
    return f"# {title}\n\n" + (f"Job: {job}\n\n" if job is not None else "") + body + "\n"


class BuildRoutes(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.kit = Path(self.td.name)
        self.skill = self.kit / "research-sop" / "skills" / "demo"
        (self.skill / "units").mkdir(parents=True)
        (self.skill / "SKILL.md").write_text(SKILL_MD, encoding="utf-8")
        (self.skill / "units" / "alpha.md").write_text(unit("Alpha", "Does alpha."), encoding="utf-8")
        (self.skill / "units" / "beta.md").write_text(unit("Beta", "Does beta."), encoding="utf-8")
        (self.kit / "research-sop" / "rules").mkdir()
        (self.kit / "research-sop" / ".claude-plugin").mkdir()
        self.set_version("0.1.0")
        (self.kit / "research-sop" / "rules" / "report.md").write_text(
            "# The report\n\n## The shape\n\nEvery router carries this section.\n\nOutcome: one line.\nNeeds you: at most five.\n\n"
            "## The rules behind it\n\nDetail no router carries.\n", encoding="utf-8")
        # a skill without units/ is not checked
        (self.kit / "research-sop" / "skills" / "plain").mkdir()
        (self.kit / "research-sop" / "skills" / "plain" / "SKILL.md").write_text("# Plain\n", encoding="utf-8")

    def tearDown(self):
        self.td.cleanup()

    def set_version(self, v):
        (self.kit / "research-sop" / ".claude-plugin" / "plugin.json").write_text(
            '{"name": "research-sop", "version": "%s"}' % v, encoding="utf-8")

    def test_the_release_line_names_the_plugin_version(self):
        self.assertIn("**Release 0.1.0.**", self.built())
        self.assertEqual(self.run_tool("--check").returncode, 0)
        self.set_version("0.1.1")  # a bump without regenerating: the router names the old release
        p = self.run_tool("--check")
        self.assertEqual(p.returncode, 1, p.stdout)
        self.assertIn("a generated block is stale", p.stdout)
        self.assertIn("**Release 0.1.1.**", self.built())
        (self.skill / "SKILL.md").write_text(SKILL_MD.replace("<!-- release:end -->\n", ""), encoding="utf-8")
        p = self.run_tool("--check")
        self.assertIn("release:begin", p.stdout)

    def run_tool(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), "--kit", str(self.kit), *args],
                              capture_output=True, text=True, encoding="utf-8")

    def test_the_report_copy_is_the_shape_alone(self):
        text = self.built()
        self.assertIn("Needs you: at most five.", text)
        self.assertNotIn("Detail no router carries.", text)
        self.assertNotIn("Every router carries this section.", text)
        self.assertIn("`<plugin>/rules/report.md`", text)
        self.assertEqual(self.run_tool("--check").returncode, 0)
        (self.kit / "research-sop" / "rules" / "report.md").write_text(
            "# The report\n\n## The shape\n\nOutcome: two lines.\n", encoding="utf-8")
        p = self.run_tool("--check")
        self.assertEqual(p.returncode, 1, p.stdout)
        self.assertIn("a generated block is stale", p.stdout)

    def test_a_router_without_report_markers_is_a_problem(self):
        (self.skill / "SKILL.md").write_text(SKILL_MD.replace("<!-- report:end -->\n", ""), encoding="utf-8")
        p = self.run_tool("--check")
        self.assertEqual(p.returncode, 1, p.stdout)
        self.assertIn("report:begin", p.stdout)

    def built(self):
        p = self.run_tool()  # writes the block; exits 1 when a problem other than staleness remains
        self.assertIn("build_routes:", p.stdout, p.stderr)
        return (self.skill / "SKILL.md").read_text(encoding="utf-8")

    def test_no_units_table_and_check_passes(self):
        text = self.built()
        self.assertNotIn("Does alpha.", text)
        p = self.run_tool("--check")
        self.assertEqual(p.returncode, 0, p.stdout)
        self.assertIn("0 problem(s)", p.stdout)
        (self.skill / "SKILL.md").write_text(text + "\n<!-- units:begin -->\n<!-- units:end -->\n", encoding="utf-8")
        p = self.run_tool("--check")
        self.assertEqual(p.returncode, 1)
        self.assertIn("a units table is back", p.stdout)

    def test_a_unit_that_lists_a_load_fails_and_a_conditional_one_passes(self):
        (self.skill / "units" / "alpha.md").write_text(
            unit("Alpha", "Does alpha.", "1. **Read** `<plugin>/rules/red-lines.md` and `beta.md` first."), encoding="utf-8")
        self.built()
        p = self.run_tool("--check")
        self.assertEqual(p.returncode, 1)
        self.assertIn("alpha.md: lists a load of its own", p.stdout)
        (self.skill / "units" / "alpha.md").write_text(
            unit("Alpha", "Does alpha.", "Read `beta.md` when the draft reports statistics. The rule is in `beta.md`."),
            encoding="utf-8")
        p = self.run_tool("--check")
        self.assertEqual(p.returncode, 0, p.stdout)

    def test_a_locator_names_a_heading_of_the_home_template(self):
        tmpl = self.kit / "research-sop" / "shared" / "home-template"
        tmpl.mkdir(parents=True)
        (tmpl / "open-questions.md").write_text("# Open questions\n\n## Open\n\n## Closed\n", encoding="utf-8")
        (tmpl / "idea-log.md").write_text("# Idea log\n\n## Entries\n", encoding="utf-8")
        (self.skill / "units" / "beta.md").write_text(
            unit("Beta", "Does beta.", "Read the open questions,\n§Open and the idea log, §Entries."), encoding="utf-8")
        self.built()
        self.assertEqual(self.run_tool("--check").returncode, 0)
        (self.skill / "units" / "beta.md").write_text(
            unit("Beta", "Does beta.", "Read the open questions, §Pending first."), encoding="utf-8")
        p = self.run_tool("--check")
        self.assertEqual(p.returncode, 1)
        self.assertIn("the open questions, §Pending: no such heading", p.stdout)

    def test_route_to_missing_unit_fails(self):
        (self.skill / "units" / "beta.md").unlink()
        self.built()
        p = self.run_tool("--check")
        self.assertEqual(p.returncode, 1)
        self.assertIn("a route names beta.md, which is not in units/", p.stdout)

    def test_orphan_unit_fails(self):
        (self.skill / "units" / "gamma.md").write_text(unit("Gamma", "Does gamma."), encoding="utf-8")
        self.built()
        p = self.run_tool("--check")
        self.assertEqual(p.returncode, 1)
        self.assertIn("units/gamma.md is named by no route", p.stdout)

    def test_unit_without_job_line_fails(self):
        (self.skill / "units" / "beta.md").write_text(unit("Beta", None), encoding="utf-8")
        p = self.run_tool("--check")
        self.assertEqual(p.returncode, 1)
        self.assertIn("beta.md: no 'Job:' line", p.stdout)

    def test_cited_unit_path_must_exist(self):
        (self.skill / "SKILL.md").write_text(SKILL_MD.replace("units/alpha.md", "units/delta.md"), encoding="utf-8")
        self.built()
        p = self.run_tool("--check")
        self.assertEqual(p.returncode, 1)
        self.assertIn("cites units/delta.md, which does not exist", p.stdout)

    def test_list_prints_the_catalogue_and_writes_no_file(self):
        scripts = self.kit / "research-sop" / "scripts"
        scripts.mkdir()
        (scripts / "tool.py").write_text('"""Count the words. More text follows here."""\n', encoding="utf-8")
        p = self.run_tool("--list")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("### `demo`", p.stdout)
        self.assertIn("A demo skill.", p.stdout)
        self.assertIn("- Routes: Write.", p.stdout)
        self.assertIn("2 units, 20 words", p.stdout)
        self.assertIn("| `tool.py` | Count the words. |", p.stdout)
        self.assertFalse((self.kit / "research-sop" / "skill-index.md").exists())

    def test_the_shared_layer_is_cited_carries_job_lines_and_exists(self):
        shared = self.kit / "research-sop" / "shared"
        shared.mkdir()
        (shared / "common.md").write_text(unit("Common", "Does what two skills read."), encoding="utf-8")
        (shared / "form-template.md").write_text("# <Project>: a form copied whole\n", encoding="utf-8")
        p = self.run_tool("--check")
        self.assertIn("shared/common.md is cited by no router, unit or rules file", p.stdout)
        self.assertNotIn("form-template.md: no 'Job:' line", p.stdout)    # a template carries none
        (shared / "common.md").write_text("# Common\n\nNo job line.\n", encoding="utf-8")
        cited = SKILL_MD.replace("Hard rule:", "See `<plugin>/shared/common.md`, `<plugin>/shared/form-template.md` "
                                               "and `<plugin>/shared/gone.md`. Hard rule:")
        (self.skill / "SKILL.md").write_text(cited, encoding="utf-8")
        self.built()
        p = self.run_tool("--check")
        self.assertEqual(p.returncode, 1)
        self.assertIn("shared/common.md: no 'Job:' line", p.stdout)
        self.assertIn("cites <plugin>/shared/gone.md, which does not exist", p.stdout)
        self.assertNotIn("is cited by no router", p.stdout)

    def test_a_described_trigger_needs_a_route_row(self):
        desc = 'description: A demo skill. Triggers: "write", "check my table", 帮我写.'
        (self.skill / "SKILL.md").write_text(SKILL_MD.replace("description: A demo skill.", desc), encoding="utf-8")
        self.built()
        p = self.run_tool("--check")
        self.assertEqual(p.returncode, 1, p.stdout)
        self.assertIn('trigger "check my table" appears in no row', p.stdout)
        self.assertIn('trigger "帮我写" appears in no row', p.stdout)
        self.assertNotIn('trigger "write" appears', p.stdout)
        fixed = SKILL_MD.replace("description: A demo skill.", desc).replace('| "write" |', '| "write", "Check my table", 帮我写 |')
        (self.skill / "SKILL.md").write_text(fixed, encoding="utf-8")
        self.built()
        p = self.run_tool("--check")
        self.assertEqual(p.returncode, 0, p.stdout)

    def test_the_kit_passes_check(self):
        p = subprocess.run([sys.executable, str(SCRIPT), "--check"], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)


if __name__ == "__main__":
    unittest.main()
