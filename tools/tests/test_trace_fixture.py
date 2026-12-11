"""The trace fixtures (tools/fixtures/trace/build.py) hold what they claim.

These tests do not run check_trace.py. They confirm, with git and checksums directly, that the
clean fixture has every link intact and that each planted break breaks exactly the link its key
names, so that a later test of check_trace.py measures the script and not the fixture.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
KIT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KIT / "tools" / "fixtures" / "trace"))
import build  # noqa: E402

HAS_GIT = shutil.which("git") is not None


def table(path: Path, after: str = "") -> list[dict[str, str]]:
    """Rows of the first Markdown table in a file (after a heading, if given), keyed by header."""
    text = path.read_text(encoding="utf-8")
    if after:
        text = text.split(after, 1)[1]
    lines = text.splitlines()
    for i, ln in enumerate(lines):
        if ln.startswith("|") and i + 1 < len(lines) and set(lines[i + 1].replace("|", "").strip()) <= set("-: "):
            cols = [c.strip() for c in ln.strip("|").split("|")]
            rows = []
            for r in lines[i + 2:]:
                if not r.startswith("|"):
                    break
                cells = [c.strip() for c in r.strip("|").split("|")]
                rows.append(dict(zip(cols, cells)))
            return rows
    return []


def git_ok(p: Path, *args: str) -> bool:
    return subprocess.run(["git", "-C", str(p), *args], capture_output=True).returncode == 0


@unittest.skipUnless(HAS_GIT, "git not installed")
class TraceFixture(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.p = Path(self._tmp.name).resolve() / "study"
        self.commits = build.build_clean(self.p)

    def tearDown(self):
        self._tmp.cleanup()

    # facts about one fixture -------------------------------------------------------------
    def row(self, fid):
        return next(r for r in table(self.p / "outputs/results_index.md") if r["Finding id"] == fid)

    def script_ok(self, fid):
        path, _, ver = self.row(fid)["Script (path@version)"].partition("@")
        return git_ok(self.p, "rev-parse", "--verify", f"{ver}^{{commit}}") and git_ok(self.p, "cat-file", "-e", f"{ver}:{path}")

    def script_unchanged(self, fid):
        path, _, ver = self.row(fid)["Script (path@version)"].partition("@")
        return git_ok(self.p, "diff", "--quiet", ver, "HEAD", "--", path)

    def ledger(self):
        return {r[0]: r for r in (l.split("\t") for l in (self.p / "outputs/ARTIFACTS.tsv").read_text(encoding="utf-8").splitlines()[1:])}

    def artifact_state(self, fid):
        rel = self.row(fid)["Artifact (path)"]
        f = self.p / rel
        if not f.is_file():
            return "absent"
        entry = self.ledger().get(rel)
        if entry is None:
            return "unrecorded"
        return "ok" if build.check_project.sha256(f) == entry[2] else "changed"

    def data_state(self, fid):
        cell = self.row(fid)["Data version"]
        rel, _, sha8 = cell.partition("@")
        if not rel.startswith("data/"):
            return "free text"
        f = self.p / rel
        if rel.startswith("data/raw"):
            entry = build.check_project.read_manifest(self.p).get(rel)
            if entry is None:
                return "not in manifest"
            return "ok" if f.is_file() and build.check_project.sha256(f) == entry[1] else "changed"
        if sha8:
            return "ok" if f.is_file() and build.check_project.sha256(f).startswith(sha8) else "changed"
        return "ok"

    def log_rows(self):
        return table(self.p / "outputs/results_log.md")

    def decision_dates(self):
        return {r["Date"] for r in table(self.p / "RESEARCH_STATUS.md", after="## Decision log")}

    def plan_ids(self):
        text = (self.p / "outputs/preregistration_v1.md").read_text(encoding="utf-8")
        return {ln.split(":")[0] for ln in text.splitlines() if ln[:1] in "AR" and ln[1:2].isdigit()}

    # tests --------------------------------------------------------------------------------
    def test_clean_fixture_has_every_link_intact(self):
        for fid in ("F1", "F2"):
            self.assertTrue(self.script_ok(fid), fid)
            self.assertTrue(self.script_unchanged(fid), fid)
            self.assertEqual(self.artifact_state(fid), "ok", fid)
            self.assertEqual(self.data_state(fid), "ok", fid)
        for r in self.log_rows():
            self.assertTrue(r["Run by"], r)
            for part in (s.strip() for s in r["Origin"].split(";")):
                if part.startswith("decision "):
                    self.assertIn(part.split()[1], self.decision_dates())
                elif part != "surfaced":
                    self.assertIn(part, self.plan_ids())
        reported = {p.strip() for r in self.log_rows() for p in r["Origin"].split(";")}
        self.assertLessEqual(self.plan_ids(), reported)
        self.assertIn("supersed", self.row("F0")["Status"])
        self.assertFalse((self.p / "code/old.py").exists())

    def test_every_planted_break_breaks_its_link(self):
        expect = {
            "script_absent": lambda: not self.script_ok("F1"),
            "version_not_commit": lambda: not self.script_ok("F1"),
            "script_not_at_version": lambda: not self.script_ok("F2") and (self.p / "code/robust2.py").is_file(),
            "script_changed_since": lambda: self.script_ok("F1") and not self.script_unchanged("F1"),
            "artifact_absent": lambda: self.artifact_state("F1") == "absent",
            "artifact_changed": lambda: self.artifact_state("F1") == "changed",
            "artifact_unrecorded": lambda: self.artifact_state("F2") == "unrecorded",
            "data_not_in_manifest": lambda: self.data_state("F1") == "not in manifest",
            "raw_data_changed": lambda: self.data_state("F1") == "changed",
            "derived_data_changed": lambda: self.data_state("F2") == "changed",
            "data_free_text": lambda: self.data_state("F2") == "free text",
            "log_run_by_empty": lambda: any(not r["Run by"] for r in self.log_rows()),
            "log_decision_unlogged": lambda: "2026-11-09" not in self.decision_dates()
                and any("decision 2026-11-09" in r["Origin"] for r in self.log_rows()),
            "log_plan_id_unknown": lambda: "A9" not in self.plan_ids()
                and any(r["Origin"] == "A9" for r in self.log_rows()),
            "superseded_row_broken": lambda: not (self.p / "code/old.py").exists(),
            "prereg_item_unreported": lambda: "R2" in self.plan_ids()
                and not any("R2" in r["Origin"] for r in self.log_rows()),
            "brief_unpointed": lambda: "robust across specifications." in
                (self.p / "outputs/brief_2026-12-10.md").read_text(encoding="utf-8"),
        }
        self.assertEqual(set(expect), set(build.PLANTED), "every planted break has a test here")
        clean = self.p
        for name, key in build.PLANTED.items():
            if key["level"] != "silent":
                with self.subTest(clean_for=name):
                    self.assertFalse(expect[name](), f"{name}: the clean fixture already shows this break")
        for name in build.PLANTED:
            with self.subTest(name=name):
                # a fresh copy per break: git's object files are read-only on Windows, so a
                # copy is never deleted and rebuilt in place; the temporary folder goes at the end
                self.p = clean.parent / name
                shutil.copytree(clean, self.p)
                build.plant(self.p, name, self.commits)
                self.assertTrue(expect[name](), name)
        self.p = clean

    def test_cli_lists_and_refuses_a_full_folder(self):
        import io
        from contextlib import redirect_stdout
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(build.main(["--list"]), 0)
        self.assertEqual(len(buf.getvalue().splitlines()), len(build.PLANTED))
        with self.assertRaises(SystemExit):
            with redirect_stdout(io.StringIO()):
                build.main([str(self.p)])


if __name__ == "__main__":
    unittest.main()
