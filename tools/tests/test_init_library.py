"""Tests for research-sop/scripts/init_library.py and the ledger check on a real PDF."""
from __future__ import annotations

import io
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.dont_write_bytecode = True
PLUGIN = Path(__file__).resolve().parents[2] / "research-sop"
sys.path.insert(0, str(PLUGIN / "scripts"))
import init_library  # noqa: E402


class InitLibrary(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.home = Path(self._tmp.name).resolve()
        self.lib = self.home / "research-library"
        self.pointer = self.home / ".claude" / "library-root"

    def tearDown(self):
        self._tmp.cleanup()

    def run_it(self, *argv):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = init_library.main(["--home", str(self.home), *map(str, argv)])
        return code, buf.getvalue()

    def test_creates_and_is_idempotent(self):
        self.assertEqual(self.run_it()[0], 0)
        for f in ("_system/CONTRACT.md", "_system/templates/ledger.md", ".gitignore", "papers", "ledgers"):
            self.assertTrue((self.lib / f).exists(), f)
        self.assertEqual(self.pointer.read_text(encoding="utf-8").strip(), self.lib.as_posix())
        (self.lib / "README.md").write_text("mine", encoding="utf-8")
        self.assertEqual(self.run_it()[0], 0)
        self.assertEqual((self.lib / "README.md").read_text(encoding="utf-8"), "mine")

    def test_dry_run_changes_nothing(self):
        self.assertEqual(self.run_it("--dry-run")[0], 0)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_a_library_with_its_own_contract_is_left_alone(self):
        own = self.home / "own"
        (own / "_system").mkdir(parents=True)
        (own / "_system" / "CONTRACT.md").write_text("own layout", encoding="utf-8")
        self.assertEqual(self.run_it("--library", own)[0], 0)
        self.assertEqual([p.name for p in own.iterdir()], ["_system"])
        self.assertEqual((own / "_system" / "CONTRACT.md").read_text(encoding="utf-8"), "own layout")
        self.assertEqual(self.pointer.read_text(encoding="utf-8").strip(), own.as_posix())

    def test_a_folder_with_files_needs_existing(self):
        vault = self.home / "vault"
        vault.mkdir()
        (vault / "README.md").write_text("notes", encoding="utf-8")
        self.assertEqual(self.run_it("--library", vault)[0], 1)
        self.assertFalse(self.pointer.exists())
        self.assertEqual(self.run_it("--library", vault, "--existing")[0], 0)
        self.assertEqual((vault / "README.md").read_text(encoding="utf-8"), "notes")
        self.assertTrue((vault / "_system" / "CONTRACT.md").is_file())

    def test_the_ledger_check_reads_a_pdf(self):
        import pymupdf
        pdf, ledger = self.home / "a.pdf", self.home / "a.md"
        with pymupdf.open() as doc:
            doc.new_page().insert_text((72, 72), "Trust fell in every town we surveyed.")
            doc.save(str(pdf))
        tpl = (PLUGIN / "shared/library-template/_system/templates/ledger.md").read_text(encoding="utf-8")
        row = '- quote:: "%s" \u00b7 page:: 1 \u00b7 pidx:: 0 \u00b7 check:: \u23f3\n'
        ledger.write_text(tpl + row % "Trust fell in every town" + row % "Trust rose in every town we surveyed", encoding="utf-8")
        cmd = [sys.executable, str(PLUGIN / "scripts/verify_quotes.py"), "--ledger", str(ledger)]
        self.assertEqual(subprocess.run(cmd + ["--pdf", str(pdf)], capture_output=True).returncode, 1)
        text = ledger.read_text(encoding="utf-8")
        self.assertIn("quotes_checked: 1/2", text)
        self.assertEqual(text.count("\u2705 verbatim"), 1)
        self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 2)
        blank = self.home / "blank.pdf"
        with pymupdf.open() as doc:
            doc.new_page()
            doc.save(str(blank))
        self.assertEqual(subprocess.run(cmd + ["--pdf", str(blank)], capture_output=True).returncode, 2)


if __name__ == "__main__":
    unittest.main()
