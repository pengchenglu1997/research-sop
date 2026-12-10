"""Tests for research-sop/scripts/check_trace.py (traceability plan, step B1).

Written before the script (plan B1): until check_trace.py exists, every test here fails with one
message saying so. The fixtures are tools/fixtures/trace/build.py; its PLANTED table is the key.

The interface these tests fix:
  python check_trace.py [--project DIR] [--index PATH] [--notes] [--record] [--json OUT]

  - It reads the project's files and changes nothing, except that --record adds entries to
    outputs/ARTIFACTS.tsv for index rows whose artifact has none. It never overwrites an entry.
  - Findings have a level (FAIL or NOTE), a check (T1 script, T2 artifact, T3 data, L log fields;
    T5 and T6 in a later release) and a subject (a finding id, a plan item or a file).
  - Text output: one line per FAIL, "FAIL  <check>  <subject>  <message>"; NOTEs are counted in one
    line unless --notes lists them, "NOTE  <check>  <subject>  <message>"; the last line is the
    summary, which starts "check_trace:".
  - --json OUT writes {"findings": [{"level", "check", "subject", "message"}], "rows": <rows checked>},
    every NOTE included.
  - Exit 0 with no FAIL, 1 with one or more, 2 when the folder is not a project (no MATERIALS.md).
    A project with no results index yet is one NOTE and exit 0.
  - Superseded rows are not checked.
"""
from __future__ import annotations

import hashlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.dont_write_bytecode = True
KIT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KIT / "research-sop" / "scripts"))
sys.path.insert(0, str(KIT / "tools" / "fixtures" / "trace"))
import build  # noqa: E402

try:
    import check_trace  # noqa: E402
except ModuleNotFoundError:
    check_trace = None

HAS_GIT = shutil.which("git") is not None
PHASE_B = {n: k for n, k in build.PLANTED.items() if k["phase"] == "B"}
PHASE_D = {n: k for n, k in build.PLANTED.items() if k["phase"] == "D"}


def tree_hashes(root: Path) -> dict[str, str]:
    """Every file under root except .git, with its SHA-256."""
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*")) if p.is_file() and ".git" not in p.relative_to(root).parts}


@unittest.skipUnless(HAS_GIT, "git not installed")
class CheckTrace(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls._tmp.name).resolve()
        cls.clean = cls.root / "clean"
        cls.commits = build.build_clean(cls.clean)

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def setUp(self):
        if check_trace is None:
            self.fail("research-sop/scripts/check_trace.py is not built yet (traceability plan B2)")

    # helpers ------------------------------------------------------------------------------
    def copy(self, name: str) -> Path:
        """A fresh copy of the clean fixture (never deleted in place: git objects are read-only on Windows)."""
        target = self.root / f"{self.id().rsplit('.', 1)[-1]}-{name}"
        n = 0
        while target.exists():
            n += 1
            target = target.with_name(f"{target.name}-{n}")
        shutil.copytree(self.clean, target)
        return target

    def planted(self, name: str) -> Path:
        p = self.copy(name)
        build.plant(p, name, self.commits)
        return p

    def run_check(self, project: Path, *args: str) -> tuple[int, str, dict]:
        out = project.parent / f"{project.name}.json"
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = check_trace.main(["--project", str(project), "--json", str(out), *args])
        data = json.loads(out.read_text(encoding="utf-8")) if out.is_file() else {}
        out.unlink(missing_ok=True)
        return code, buf.getvalue(), data

    @staticmethod
    def keys(data: dict) -> set[tuple[str, str, str]]:
        return {(f["level"], f["check"], f["subject"]) for f in data.get("findings", [])}

    # the clean project ---------------------------------------------------------------------
    def test_clean_project_has_no_finding(self):
        code, out, data = self.run_check(self.copy("clean"))
        self.assertEqual(code, 0, out)
        self.assertEqual(data["findings"], [], out)
        self.assertEqual(data["rows"], 2, "F1 and F2 are checked; the superseded F0 is not")
        lines = [ln for ln in out.splitlines() if ln.strip()]
        self.assertEqual(len(lines), 1, out)
        self.assertTrue(lines[0].startswith("check_trace:"), out)

    def test_a_run_without_record_changes_no_file(self):
        p = self.planted("artifact_unrecorded")
        before = tree_hashes(p)
        self.run_check(p, "--notes")
        self.assertEqual(tree_hashes(p), before)

    # each planted break of phase B ----------------------------------------------------------
    def test_each_break_gives_exactly_its_finding(self):
        for name, key in PHASE_B.items():
            with self.subTest(name=name):
                code, out, data = self.run_check(self.planted(name), "--notes")
                if key["level"] == "silent":
                    self.assertEqual(data["findings"], [], out)
                    self.assertEqual(code, 0, out)
                    continue
                self.assertEqual(self.keys(data), {(key["level"], key["check"], key["subject"])}, out)
                self.assertEqual(code, 1 if key["level"] == "FAIL" else 0, out)

    def test_text_lines_carry_level_check_and_subject(self):
        for name in ("script_absent", "artifact_unrecorded"):
            key = build.PLANTED[name]
            with self.subTest(name=name):
                _, out, _ = self.run_check(self.planted(name), "--notes")
                hits = [ln.split() for ln in out.splitlines() if ln.startswith(key["level"])]
                self.assertEqual(len(hits), 1, out)
                self.assertEqual(hits[0][:3], [key["level"], key["check"], key["subject"]], out)

    def test_notes_are_one_line_unless_asked(self):
        p = self.planted("data_free_text")
        code, out, data = self.run_check(p)
        self.assertEqual(code, 0, out)
        self.assertEqual(len(data["findings"]), 1, "the JSON lists every NOTE")
        self.assertFalse([ln for ln in out.splitlines() if ln.startswith("NOTE  ")], out)
        self.assertIn("--notes", out, "the summary says how to list the notes")
        _, out2, _ = self.run_check(p, "--notes")
        self.assertEqual(len([ln for ln in out2.splitlines() if ln.startswith("NOTE  ")]), 1, out2)

    # --record -------------------------------------------------------------------------------
    def test_record_fills_a_missing_ledger_entry_once(self):
        p = self.planted("artifact_unrecorded")
        ledger = p / "outputs" / "ARTIFACTS.tsv"
        n = len(ledger.read_text(encoding="utf-8").splitlines())
        code, out, data = self.run_check(p, "--record")
        self.assertEqual(code, 0, out)
        self.assertEqual(len(ledger.read_text(encoding="utf-8").splitlines()), n + 1)
        self.assertIn("outputs/table2.csv", ledger.read_text(encoding="utf-8"))
        after = ledger.read_bytes()
        code, out, data = self.run_check(p, "--record")
        self.assertEqual(data["findings"], [], out)
        self.assertEqual(ledger.read_bytes(), after, "a second --record adds nothing")

    def test_record_never_overwrites_an_entry(self):
        p = self.planted("artifact_changed")
        ledger = p / "outputs" / "ARTIFACTS.tsv"
        before = ledger.read_bytes()
        code, out, data = self.run_check(p, "--record")
        self.assertEqual(code, 1, out)
        self.assertIn(("FAIL", "T2", "F1"), self.keys(data))
        self.assertEqual(ledger.read_bytes(), before)

    # edges ------------------------------------------------------------------------------------
    def test_a_folder_that_is_no_project_exits_2(self):
        empty = self.root / f"{self.id().rsplit('.', 1)[-1]}-empty"
        empty.mkdir()
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = check_trace.main(["--project", str(empty)])
        self.assertEqual(code, 2)

    def test_a_project_without_an_index_is_one_note(self):
        p = self.copy("no-index")
        (p / "outputs" / "results_index.md").unlink()
        code, out, data = self.run_check(p, "--notes")
        self.assertEqual(code, 0, out)
        self.assertEqual(len(data["findings"]), 1, out)
        self.assertEqual(data["findings"][0]["level"], "NOTE")

    def test_a_missing_column_is_one_note_not_a_crash(self):
        p = self.copy("no-data-column")
        idx = p / "outputs" / "results_index.md"
        lines = idx.read_text(encoding="utf-8").splitlines()
        out_lines = []
        for ln in lines:
            if ln.startswith("|"):
                cells = ln.strip().strip("|").split("|")
                del cells[5]                       # the Data version column
                ln = "|" + "|".join(cells) + "|"
            out_lines.append(ln)
        idx.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
        code, out, data = self.run_check(p, "--notes")
        self.assertEqual(code, 0, out)
        notes = [f for f in data["findings"] if f["level"] == "NOTE"]
        self.assertEqual(len(notes), 1, out)
        self.assertIn("Data version", notes[0]["message"])

    # phase D (0.23.0) -------------------------------------------------------------------------
    @unittest.skip("phase D: T5 and T6 are built for 0.23.0 (traceability plan D1, D2)")
    def test_phase_d_breaks(self):
        for name, key in PHASE_D.items():
            with self.subTest(name=name):
                _, out, data = self.run_check(self.planted(name), "--notes")
                self.assertEqual(self.keys(data), {(key["level"], key["check"], key["subject"])}, out)


if __name__ == "__main__":
    unittest.main()
