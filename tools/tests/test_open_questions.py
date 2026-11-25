"""check_status.py --questions: the open questions of a project and of the research home."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "research-sop" / "scripts" / "check_status.py"

STATUS = """# Project

## Open questions

| Question | Default | Open since | Needed by | Answer goes to |
|---|---|---|---|---|
| weekly hours | capacity check pending | 2026-11-01 | 2026-11-25 | project profile §weekly_hours |
| access tier | public data only | 2026-11-01 | 2027-03-01 | project profile §access_tier |
| {{template row}} | {{x}} | {{YYYY-MM-DD}} | {{none}} | {{y}} |

## Decision log
"""

HOME = """# Open questions

## Open

| Question | Default | Open since | Needed by | Answer goes to |
|---|---|---|---|---|
| idea review date | no review date | 2026-09-29 | none | researcher profile §Portfolio |
| ladder expiry | expired | 2026-09-29 | soon | researcher profile §Portfolio |

## Closed

| Question | Answer | Answered | Written to |
|---|---|---|---|
| capstone | AgentCore | 2026-10-23 | §Own papers |
"""


def run(status, home, today="2026-11-23", js=True):
    with tempfile.TemporaryDirectory() as td:
        proj = Path(td) / "p"
        proj.mkdir()
        if status is not None:
            (proj / "RESEARCH_STATUS.md").write_text(status, encoding="utf-8")
        hq = Path(td) / "open-questions.md"
        if home is not None:
            hq.write_text(home, encoding="utf-8")
        args = [sys.executable, str(SCRIPT), "--questions", "--project", str(proj), "--home-questions", str(hq),
                "--today", today] + (["--json"] if js else [])
        p = subprocess.run(args, capture_output=True, text=True, encoding="utf-8")
        return p.returncode, (json.loads(p.stdout) if js and p.returncode == 0 else p.stdout)


class OpenQuestions(unittest.TestCase):
    def test_states_and_order(self):
        code, out = run(STATUS, HOME)
        self.assertEqual(code, 0)
        states = [(r["question"], r["state"], r["scope"]) for r in out["rows"]]
        self.assertEqual(states[0], ("weekly hours", "due", "project"))
        self.assertIn(("access tier", "open", "project"), states)
        self.assertIn(("idea review date", "no date", "researcher"), states)
        self.assertIn(("ladder expiry", "bad date", "researcher"), states)
        self.assertNotIn("capstone", [r["question"] for r in out["rows"]])  # answered rows are not open
        self.assertNotIn("{{template row}}", [r["question"] for r in out["rows"]])

    def test_a_date_past_or_within_a_week_is_due(self):
        code, out = run(STATUS, None, today="2027-03-05")
        self.assertEqual(code, 0)
        self.assertEqual({r["state"] for r in out["rows"]}, {"due"})

    def test_before_a_project_the_home_alone_is_read(self):
        code, out = run(None, HOME)
        self.assertEqual(code, 0)
        self.assertEqual({r["scope"] for r in out["rows"]}, {"researcher"})

    def test_nothing_readable(self):
        code, _ = run(None, None)
        self.assertEqual(code, 2)

    def test_text_output_ends_in_a_count(self):
        code, out = run(STATUS, HOME, js=False)
        self.assertEqual(code, 0)
        self.assertTrue(out.strip().endswith("4 open question(s), 1 due"), out)

    def test_the_home_template_has_the_table_the_script_reads(self):
        sys.path.insert(0, str(SCRIPT.parent))
        import check_status
        tmpl = (ROOT / "research-sop" / "shared" / "home-template" / "open-questions.md").read_text(encoding="utf-8")
        self.assertIn("## Open", tmpl)
        status_tmpl = (ROOT / "research-sop" / "shared" / "status-template.md").read_text(encoding="utf-8")
        self.assertIn("## Open questions", status_tmpl)
        self.assertEqual(check_status.table_rows(status_tmpl, "Open questions"), [])  # only a {{template}} row


if __name__ == "__main__":
    unittest.main()
