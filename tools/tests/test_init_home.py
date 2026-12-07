#!/usr/bin/env python3
"""Tests for research-sop/scripts/init_home.py: the first-run setup that needs only the plugin."""
from __future__ import annotations

import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.dont_write_bytecode = True
PLUGIN = Path(__file__).resolve().parents[2] / "research-sop"
sys.path.insert(0, str(PLUGIN / "scripts"))
import check_install  # noqa: E402
import init_home  # noqa: E402


def run(argv: list[str]) -> tuple[int, str]:
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = init_home.main(argv)
    return code, buf.getvalue()


class InitHomeTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.home = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_a_fresh_machine_becomes_installed(self):
        code, out = check_install_main(self.home)
        self.assertEqual(code, 1)
        # without a research-home a skill runs standalone: the script says so and still prints the plugin root
        self.assertTrue(out.startswith("standalone: "), out)
        self.assertIn("\nplugin: ", out)
        code, out = run(["--home", str(self.home)])
        self.assertEqual(code, 0, out)
        rh = self.home / "research-home"
        for name in ("researcher.md", "preferences.md", "idea-log.md", "open-questions.md", ".gitignore"):
            self.assertTrue((rh / name).is_file(), name)
        for folder in ("venues", "records", "private"):
            self.assertTrue((rh / folder).is_dir(), folder)
        code, out = check_install_main(self.home)
        self.assertEqual(code, 0, out)

    def test_it_never_overwrites_and_is_idempotent(self):
        run(["--home", str(self.home)])
        mine = self.home / "research-home" / "researcher.md"
        mine.write_text("MY OWN PROFILE\n", encoding="utf-8")
        code, out = run(["--home", str(self.home)])
        self.assertEqual(code, 0)
        self.assertEqual(mine.read_text(encoding="utf-8"), "MY OWN PROFILE\n")
        self.assertIn("nothing missing", out)

    def test_dry_run_changes_nothing(self):
        code, out = run(["--home", str(self.home), "--dry-run"])
        self.assertEqual(code, 0)
        self.assertIn("would be ready", out)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_an_existing_pointer_is_kept_and_a_chosen_folder_is_used(self):
        chosen = self.home / "elsewhere"
        code, _ = run(["--home", str(self.home), "--research-home", str(chosen)])
        self.assertEqual(code, 0)
        self.assertTrue((chosen / "researcher.md").is_file())
        code, out = run(["--home", str(self.home)])  # no flag: the pointer decides
        self.assertEqual(code, 0)
        self.assertFalse((self.home / "research-home").exists())

    def test_it_does_not_touch_claude_settings(self):
        run(["--home", str(self.home)])
        self.assertEqual([p.name for p in (self.home / ".claude").iterdir()], ["research-home"])


def check_install_main(home: Path) -> tuple[int, str]:
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = check_install.main(["--home", str(home)])
    return code, buf.getvalue()


if __name__ == "__main__":
    unittest.main()
