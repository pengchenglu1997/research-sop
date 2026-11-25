"""Tests for tools/check_version.py on a throwaway repository."""
from __future__ import annotations

import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_version  # noqa: E402


class CheckVersion(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self._tmp.name)
        self.git("init", "-q")
        self.put("0.1.0", "a")
        self.commit()

    def tearDown(self):
        self._tmp.cleanup()

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.repo), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                        *args], check=True, capture_output=True)

    def put(self, version, rule):
        m = self.repo / check_version.MANIFEST
        m.parent.mkdir(parents=True, exist_ok=True)
        m.write_text(json.dumps({"version": version}), encoding="utf-8")
        (self.repo / "research-sop" / "rule.md").write_text(rule, encoding="utf-8")

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "x")

    def code(self):
        with redirect_stdout(io.StringIO()):
            return check_version.main(["--repo", str(self.repo)])

    def test_changed_rule_needs_a_new_version(self):
        self.assertEqual(self.code(), 0)
        self.put("0.1.0", "b")
        self.assertEqual(self.code(), 1)
        self.commit()
        self.assertEqual(self.code(), 1)
        self.put("0.1.1", "b")
        self.assertEqual(self.code(), 0)
        self.commit()
        self.assertEqual(self.code(), 0)
        (self.repo / "research-sop" / "new.md").write_text("c", encoding="utf-8")
        self.assertEqual(self.code(), 1)

    def test_a_file_outside_the_plugin_needs_none(self):
        (self.repo / "README.md").write_text("x", encoding="utf-8")
        self.commit()
        self.assertEqual(self.code(), 0)


if __name__ == "__main__":
    unittest.main()
