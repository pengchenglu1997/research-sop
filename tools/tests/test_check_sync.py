"""check_sync.py: the user CLAUDE.md must carry the kit pointers and the red-lines.md
form verbatim."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent
KIT = TOOLS.parent
sys.path.insert(0, str(TOOLS))
import check_sync  # noqa: E402

RULES = KIT / "research-sop" / "rules" / "red-lines.md"
POINTERS = KIT / "tools" / "user-claude-md.md"


def report_line(home: Path, what: str = "red lines") -> str:
    p = subprocess.run([sys.executable, str(TOOLS / "check_sync.py"), "--kit", str(KIT), "--home", str(home)],
                       capture_output=True, text=True, encoding="utf-8")
    return next(ln for ln in p.stdout.splitlines() if what in ln)


short_form_line = report_line


class ShortFormSync(unittest.TestCase):
    def setUp(self):
        self.block = check_sync.short_form(RULES.read_text(encoding="utf-8"))
        self.td = tempfile.TemporaryDirectory()
        self.home = Path(self.td.name)
        (self.home / ".claude").mkdir()

    def tearDown(self):
        self.td.cleanup()

    def write(self, text: str):
        (self.home / ".claude" / "CLAUDE.md").write_bytes(text.encode("utf-8"))  # exact bytes: CRLF stays CRLF

    def test_block_parses(self):
        self.assertIsNotNone(self.block)
        self.assertTrue(self.block.startswith("# Red lines"))
        self.assertEqual(sum(ln[:2] in {f"{i}." for i in range(1, 10)} for ln in self.block.split("\n")), 9)

    def test_verbatim_passes(self):
        self.write("# Other section\n- x\n\n" + self.block.replace("\n", "\r\n") + "\n")
        self.assertTrue(short_form_line(self.home).startswith("PASS"))

    def test_edited_line_fails(self):
        lines = self.block.split("\n")
        i = next(n for n, ln in enumerate(lines) if ln.startswith("7. "))
        lines[i] = lines[i] + " (edited)"  # planted edit, independent of the rule's wording
        self.write("\n".join(lines))
        line = short_form_line(self.home)
        self.assertTrue(line.startswith("FAIL") and "7. No number reported" in line, line)

    def test_missing_file_fails(self):
        self.assertTrue(short_form_line(self.home).startswith("FAIL"))

    def test_the_pointer_block_is_checked_the_same_way(self):
        import kitlib
        version = kitlib.plugin_version(KIT)  # no release folder in this home: the kit's own version
        pointers = kitlib.pointer_block(check_sync.nl(POINTERS.read_text(encoding="utf-8")), version)
        self.assertTrue(pointers.startswith("# Research kit pointers"))
        self.write(pointers + "\n\n" + self.block + "\n")
        self.assertTrue(report_line(self.home, "user-claude-md.md").startswith("PASS"))
        self.write(pointers.replace("researcher profile", "someone's profile") + "\n\n" + self.block + "\n")
        self.assertTrue(report_line(self.home, "user-claude-md.md").startswith("FAIL"))
        self.assertTrue(short_form_line(self.home).startswith("PASS"))
        # a block written for another release (a session's CLAUDE.md before the last release) fails
        self.write(kitlib.pointer_block(check_sync.nl(POINTERS.read_text(encoding="utf-8")), "0.0.0") + "\n\n"
                   + self.block + "\n")
        self.assertTrue(report_line(self.home, "user-claude-md.md").startswith("FAIL"))


if __name__ == "__main__":
    unittest.main()
