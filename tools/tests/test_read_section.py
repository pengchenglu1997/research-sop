"""research-sop/scripts/read_section.py: one section of a home file, by its heading."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "research-sop" / "scripts" / "read_section.py"

DOC = """# Researcher profile

Intro.

## Identity

Name.

## Portfolio

Ladder.

### Windows

```
## not a heading
```

## Own papers

Rows.
"""

LOG = """# Idea log

## Entries

### 2026-09-29 First idea

A.

### 2026-09-29 Second idea

B.

### 2026-10-01 Third

C.
"""


def run(text, *args):
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "f.md"
        f.write_text(text, encoding="utf-8")
        p = subprocess.run([sys.executable, str(SCRIPT), str(f), *args], capture_output=True, text=True, encoding="utf-8")
        return p.returncode, p.stdout, p.stderr


class ReadSection(unittest.TestCase):
    def test_a_section_runs_to_the_next_heading_of_its_level(self):
        code, out, _ = run(DOC, "Portfolio")
        self.assertEqual(code, 0)
        self.assertIn("Ladder.", out)
        self.assertIn("### Windows", out)
        self.assertIn("## not a heading", out)  # inside a fence: not a heading, so not an end
        self.assertNotIn("Rows.", out)
        self.assertNotIn("Name.", out)

    def test_the_section_sign_and_case_are_ignored(self):
        self.assertIn("Rows.", run(DOC, "§own papers")[1])

    def test_a_date_prefix_prints_every_entry_of_that_date(self):
        code, out, _ = run(LOG, "2026-09-29")
        self.assertEqual(code, 0)
        self.assertIn("A.", out)
        self.assertIn("B.", out)
        self.assertNotIn("C.", out)

    def test_no_match_lists_the_headings(self):
        code, out, err = run(DOC, "Spine")
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("## Portfolio", err)

    def test_list(self):
        code, out, _ = run(DOC, "--list")
        self.assertEqual(code, 0)
        self.assertIn("## Identity", out)
        self.assertNotIn("not a heading", out)


if __name__ == "__main__":
    unittest.main()
