"""research-sop/scripts/check_status.py: drift between a paper's home and its copies (CONTRACT §2)."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "research-sop" / "scripts"))
import check_status as cs  # noqa: E402

PROJECT = """# Research status: a synthetic project

## Project profile

project_key: synth
papers:
  - p1 — first paper — FAccT 2027 — under review 2026-11-02 — home papers/p1/RESEARCH_STATUS.md
  - p2 — second paper — a study — ICWSM 2027 — rejected 2026-11-15 — home papers/p2/RESEARCH_STATUS.md
  - p3 – third paper – CHR 2027 – drafting 2026-11-01 – home papers/p3/RESEARCH_STATUS.md
  - p4 — fourth paper — JCA — idea 2026-10-01
l7_check: yes
  - not — a — paper — entry — home x
venue_chain: FAccT 2027; ICWSM 2027

## Overview
"""
HOME = "# RESEARCH_STATUS — {k}\n\nStatus: {w} {d}; venue {v}; next none none\n\n## Current state\n"
RESEARCHER = """# Researcher

## Own papers

| Key | Title | Project path | Venue | Status | Submission id | One-line claim | Data |
|---|---|---|---|---|---|---|---|
| #p1 | first | x | ACM FAccT 2027 | under review (uploaded 2026-11-02; not yet accepted) | x | x | x |
| p2 | second | x | ICWSM 2027, September cycle | submitted 2026-09-15; REJECTED 2026-11-15 | x | x | x |
| p3 | third | x | CHR 2026 | in prep | x | x | x |

## Closed decisions
"""
MEMORY = """# Memory Index
- [p1 at FAccT](a.md) — submitted; decision 12/22.
- [p2 at ICWSM](b.md) — REJECTED 11/15; route pending.
- [ICWSM desk reject 10/13](c.md) — p1 out of scope earlier (a knowledge line, not the pointer).
"""
ICWSM = """# ICWSM

## History

| Date | Project | Paper | Outcome | Lesson |
|---|---|---|---|---|
| 2026-09-15 | synth | #p9 | rejected 2026-11-15 | x |
"""


def git(cwd, *a):
    subprocess.run(["git", "-c", "core.fscache=false", *a], cwd=cwd, check=True, capture_output=True)


class CheckStatus(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        r = Path(self._tmp.name)
        self.proj = r / "proj"
        for k, w, d, v in (("p1", "under-review", "2026-11-02", "FAccT 2027"),
                           ("p2", "rejected", "2026-11-15", "ICWSM 2027"),
                           ("p3", "drafting", "2026-11-01", "CHR 2027")):
            (self.proj / "papers" / k).mkdir(parents=True)
            (self.proj / "papers" / k / "RESEARCH_STATUS.md").write_text(HOME.format(k=k, w=w, d=d, v=v),
                                                                         encoding="utf-8")
        (self.proj / "RESEARCH_STATUS.md").write_text(PROJECT, encoding="utf-8")
        git(self.proj, "init", "-q")
        git(self.proj, "add", "RESEARCH_STATUS.md", "papers/p1", "papers/p2")
        git(self.proj, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "init")
        git(self.proj, "add", "papers/p3")  # staged, not committed: still untracked for the rule
        self.researcher = r / "researcher.md"
        self.researcher.write_text(RESEARCHER, encoding="utf-8")
        self.memory = r / "MEMORY.md"
        self.memory.write_text(MEMORY, encoding="utf-8")
        self.venues = r / "venues"
        self.venues.mkdir()
        (self.venues / "icwsm.md").write_text(ICWSM, encoding="utf-8")

    def tearDown(self):
        self._tmp.cleanup()

    def found(self):
        return cs.check(self.proj, self.researcher, self.memory, self.venues)

    def rules(self):
        return {(f["key"], f["rule"]) for f in self.found()}

    def test_drifts_and_notes(self):
        got = self.rules()
        self.assertIn(("p2", "researcher"), got)  # the cell opens with "submitted": stale
        self.assertIn(("p2", "history"), got)  # no History row names p2
        self.assertIn(("p3", "untracked"), got)  # staged only
        self.assertIn(("p3", "researcher"), got)  # venue CHR 2026 against CHR 2027
        self.assertIn(("-", "bad_entry"), got)  # p4 has no home
        self.assertNotIn(("p1", "researcher"), got)  # "not yet accepted" later in the cell is not read
        self.assertNotIn(("p1", "memory"), got)  # submitted == under-review; the knowledge line is skipped
        self.assertNotIn(("p2", "memory"), got)
        self.assertNotIn(("p2", "profile"), got)  # a dash inside the title
        self.assertNotIn(("p3", "profile"), got)  # en-dash separators
        self.assertFalse(any(f["key"] == "not" for f in self.found()))  # l7_check: ended the block

    def test_fixed_copies_are_clean(self):
        t = (self.researcher.read_text(encoding="utf-8")
             .replace("submitted 2026-09-15; REJECTED 2026-11-15", "REJECTED 2026-11-15; was submitted 2026-09-15")
             .replace("CHR 2026", "CHR 2027"))
        self.researcher.write_text(t, encoding="utf-8")
        (self.venues / "icwsm.md").write_text(ICWSM.replace("#p9", "#p2"), encoding="utf-8")
        git(self.proj, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "p3")
        drift = {(k, r) for k, r in self.rules() if k in ("p1", "p2", "p3") and r not in cs.NOTES}
        self.assertEqual(drift, set())

    def test_date_and_venue_drift(self):
        t = PROJECT.replace("rejected 2026-11-15", "rejected 2026-11-14").replace("FAccT 2027 — under", "CHI 2027 — under")
        (self.proj / "RESEARCH_STATUS.md").write_text(t, encoding="utf-8")
        details = " ".join(f["detail"] for f in self.found() if f["rule"] == "profile")
        self.assertIn("date 2026-11-14", details)
        self.assertIn("venue 'CHI 2027'", details)

    def test_status_line_missing_and_no_papers(self):
        (self.proj / "papers" / "p1" / "RESEARCH_STATUS.md").write_text("# p1\n\nno line\n", encoding="utf-8")
        self.assertIn(("p1", "no_status"), self.rules())
        (self.proj / "RESEARCH_STATUS.md").write_text("# no profile\n", encoding="utf-8")
        self.assertEqual(self.rules(), {("-", "no_papers")})

    def test_opening(self):
        cases = {"DESK-REJECTED 2026-10-13 as out of scope": ("desk-rejected", "2026-10-13"),
                 "submitted to CHR 2027; REJECTED 2026-10-23": ("under-review", None),
                 "under review (uploaded 2026-11-02)": ("under-review", "2026-11-02"),
                 "resubmitted 2026-12-01": ("under-review", "2026-12-01"),
                 "R&R due in March": ("revise", None), "minor revisions requested": ("revise", None),
                 "idea stage": ("idea", None), "in prep": ("drafting", None), "parked": ("shelved", None),
                 "**REJECTED** 2026-11-15": ("rejected", "2026-11-15"),
                 "not yet submitted": (None, None), "rejected the idea of a survey": ("rejected", None),
                 "accepted-risk": (None, None), "the weather": (None, None)}
        for text, want in cases.items():
            self.assertEqual(cs.opening(text), want, text)

    def test_memory_numeric_key_and_dates(self):
        lines = ["- [#12 at X](a.md) — submitted; decision 12/22.", "- [Other](b.md) — decision 12/22, key 12."]
        self.assertEqual([n for n, _ in cs.memory_pointer_lines(lines, "12")], [1])

    def test_missing_venue_profile_and_files_are_notes(self):
        (self.venues / "icwsm.md").unlink()
        got = self.rules()
        self.assertIn(("p2", "no_venue_profile"), got)
        got = {(f["key"], f["rule"]) for f in cs.check(self.proj, Path(self._tmp.name) / "none.md", None,
                                                       Path(self._tmp.name) / "nodir")}
        self.assertIn(("-", "no_file"), got)

    def test_tracked_outside_a_repo(self):
        f = Path(self._tmp.name) / "loose.md"
        f.write_text("x", encoding="utf-8")
        self.assertIsNone(cs.tracked(f))

    def test_cli_exit_codes_and_json(self):
        script = str(Path(cs.__file__))
        args = ["--researcher", str(self.researcher), "--venues", str(self.venues)]
        p = subprocess.run([sys.executable, script, "--project", str(self.proj), *args, "--json"],
                           capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertTrue(any(f["rule"] == "history" for f in json.loads(p.stdout)))
        p = subprocess.run([sys.executable, script, "--project", str(Path(self._tmp.name) / "none")],
                           capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(p.returncode, 2)


if __name__ == "__main__":
    unittest.main()
