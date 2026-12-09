"""Tests for research-sop/scripts/init_project.py, check_project.py and checkpoint_project.py."""
from __future__ import annotations

import io
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.dont_write_bytecode = True
PLUGIN = Path(__file__).resolve().parents[2] / "research-sop"
sys.path.insert(0, str(PLUGIN / "scripts"))
import check_project  # noqa: E402
import checkpoint_project  # noqa: E402
import init_project  # noqa: E402

HAS_GIT = shutil.which("git") is not None


def run(mod, *argv):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = mod.main([str(a) for a in argv])
    return code, buf.getvalue()


class ProjectLayout(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.p = Path(self._tmp.name).resolve() / "study"

    def tearDown(self):
        self._tmp.cleanup()

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.p), "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
                              capture_output=True, text=True, check=False)

    def init(self):
        self.assertEqual(run(init_project, "--project", self.p)[0], 0)
        if HAS_GIT:
            self.git("config", "user.name", "t")
            self.git("config", "user.email", "t@example.invalid")

    def test_init_creates_the_layout_and_is_idempotent(self):
        self.init()
        for f in ("MATERIALS.md", ".gitignore", "data/MANIFEST.tsv", "data/raw", "data/raw-private",
                  "materials/private", "protocol", "code", "logs", "outputs", "paper", "Reference"):
            self.assertTrue((self.p / f).exists(), f)
        (self.p / "MATERIALS.md").write_text("mine", encoding="utf-8")
        code, out = run(init_project, "--project", self.p)
        self.assertEqual(code, 0)
        self.assertEqual((self.p / "MATERIALS.md").read_text(encoding="utf-8"), "mine")
        self.assertNotIn("created", out)

    def test_init_dry_run_changes_nothing(self):
        self.assertEqual(run(init_project, "--project", self.p, "--dry-run")[0], 0)
        self.assertFalse(self.p.exists())

    def test_init_keeps_existing_work_and_adds_only_what_is_missing(self):
        (self.p / "outputs").mkdir(parents=True)
        (self.p / "outputs" / "note.md").write_text("kept", encoding="utf-8")
        (self.p / ".gitignore").write_text("mine\n", encoding="utf-8")
        self.init()
        self.assertEqual((self.p / "outputs" / "note.md").read_text(encoding="utf-8"), "kept")
        self.assertEqual((self.p / ".gitignore").read_text(encoding="utf-8"), "mine\n")
        self.assertTrue((self.p / "data" / "raw").is_dir())

    @unittest.skipUnless(HAS_GIT, "git not installed")
    def test_init_does_not_nest_a_repository(self):
        outer = self.p.parent / "outer"
        outer.mkdir()
        subprocess.run(["git", "init", "-q", str(outer)], check=True)
        inner = outer / "paper-a"
        code, out = run(init_project, "--project", inner)
        self.assertEqual(code, 0)
        self.assertFalse((inner / ".git").exists())
        self.assertIn("already in", out)

    def test_check_needs_the_index(self):
        self.p.mkdir(parents=True)
        self.assertEqual(run(check_project, "--project", self.p)[0], 2)

    def test_manifest_records_new_data_and_catches_a_change_and_a_removal(self):
        self.init()
        raw = self.p / "data" / "raw" / "posts.csv"
        raw.write_text("id,text\n1,a\n", encoding="utf-8")
        code, out = run(check_project, "--project", self.p)
        self.assertEqual(code, 0)
        self.assertIn("not in the manifest yet: data/raw/posts.csv", out)
        code, out = run(check_project, "--project", self.p, "--record")
        self.assertEqual(code, 0)
        self.assertIn("data/raw/posts.csv\t", (self.p / "data" / "MANIFEST.tsv").read_text(encoding="utf-8"))
        code, out = run(check_project, "--project", self.p)
        self.assertNotIn("manifest", out)
        raw.write_text("id,text\n1,b\n", encoding="utf-8")
        code, out = run(check_project, "--project", self.p, "--record")
        self.assertEqual(code, 1)
        self.assertIn("FAIL  changed since it was recorded: data/raw/posts.csv", out)
        raw.unlink()
        code, out = run(check_project, "--project", self.p)
        self.assertEqual(code, 1)
        self.assertIn("no longer in the folder: data/raw/posts.csv", out)

    def test_unindexed_entries_are_named(self):
        self.init()
        (self.p / "scratch").mkdir()
        (self.p / "materials" / "interview-01.md").write_text("notes", encoding="utf-8")
        code, out = run(check_project, "--project", self.p)
        self.assertEqual(code, 0)
        self.assertIn("not named in MATERIALS.md: scratch/", out)
        self.assertIn("not named in MATERIALS.md: materials/interview-01.md", out)
        with (self.p / "MATERIALS.md").open("a", encoding="utf-8") as f:
            f.write("2026-01-01 | materials/interview-01.md | interview notes | the researcher\n")
        self.assertNotIn("interview-01", run(check_project, "--project", self.p)[1])

    @unittest.skipUnless(HAS_GIT, "git not installed")
    def test_checkpoint_commits_locally_and_leaves_ignored_data_out(self):
        self.init()
        (self.p / "data" / "raw" / "posts.csv").write_text("id\n1\n", encoding="utf-8")
        (self.p / "materials" / "private" / "names.txt").write_text("a person", encoding="utf-8")
        (self.p / "code" / "clean.py").write_text("print(1)\n", encoding="utf-8")
        code, out = run(checkpoint_project, "--project", self.p, "--message", "kickoff")
        self.assertEqual(code, 0, out)
        self.assertIn("nothing pushed", out)
        tracked = self.git("ls-files").stdout.splitlines()
        self.assertIn("code/clean.py", tracked)
        self.assertIn("data/MANIFEST.tsv", tracked)
        self.assertNotIn("data/raw/posts.csv", tracked)
        self.assertNotIn("materials/private/names.txt", tracked)
        self.assertEqual(self.git("status", "--porcelain").stdout.strip(), "")
        self.assertEqual(run(checkpoint_project, "--project", self.p, "--message", "again")[1].strip(), "nothing to commit")

    @unittest.skipUnless(HAS_GIT, "git not installed")
    def test_checkpoint_refuses_when_raw_data_changed(self):
        self.init()
        raw = self.p / "data" / "raw" / "posts.csv"
        raw.write_text("id\n1\n", encoding="utf-8")
        self.assertEqual(run(checkpoint_project, "--project", self.p, "--message", "one")[0], 0)
        raw.write_text("id\n2\n", encoding="utf-8")
        (self.p / "code" / "x.py").write_text("x = 1\n", encoding="utf-8")
        code, out = run(checkpoint_project, "--project", self.p, "--message", "two")
        self.assertEqual(code, 1)
        self.assertIn("nothing committed", out)
        self.assertNotIn("code/x.py", self.git("ls-files").stdout)

    @unittest.skipUnless(HAS_GIT, "git not installed")
    def test_a_tracked_file_that_must_stay_out_fails(self):
        self.init()
        f = self.p / "data" / "raw" / "posts.csv"
        f.write_text("id\n1\n", encoding="utf-8")
        self.git("add", "-f", "data/raw/posts.csv")
        code, out = run(check_project, "--project", self.p, "--record")
        self.assertEqual(code, 1)
        self.assertIn("tracked by git and must not be: data/raw/posts.csv", out)

    @unittest.skipUnless(HAS_GIT, "git not installed")
    def test_a_large_tracked_file_fails(self):
        self.init()
        (self.p / "outputs" / "big.bin").write_bytes(b"0" * 4096)
        self.git("add", "outputs/big.bin")
        code, out = run(check_project, "--project", self.p, "--max-mb", "0.001")
        self.assertEqual(code, 1)
        self.assertIn("over 0.001 MB: outputs/big.bin", out)

    def test_no_repository_is_a_note_and_the_checkpoint_stops(self):
        self.init()
        shutil.rmtree(self.p / ".git", ignore_errors=True)
        if (self.p / ".git").exists():
            self.skipTest("could not remove .git")
        outer = subprocess.run(["git", "-C", str(self.p), "rev-parse", "--is-inside-work-tree"],
                               capture_output=True, text=True, check=False) if HAS_GIT else None
        if outer is not None and outer.returncode == 0:
            self.skipTest("the temporary folder is inside a git work tree")
        self.assertIn("no git repository", run(check_project, "--project", self.p)[1])
        self.assertEqual(run(checkpoint_project, "--project", self.p, "--message", "m")[0], 2)


if __name__ == "__main__":
    unittest.main()
