"""The private-term pass of check_portability.py, on a synthetic companion (no private data)."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import check_portability as cp  # noqa: E402

COMPANION = """# Researcher profile, private details

## Own papers

| Key | Title | Project path | Venue | Status |
|---|---|---|---|---|
| p1 | A Synthetic Title About Four Words (earlier "Old") | X | V | under review |
| p2 | Published Paper Title Here | X | V | accepted |

## Names

- moved: record path `Q:\\Some Folder\\outputs\\x.md`.

```leak-terms
# people
Ada Example
```
"""


class LeakCheck(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.kit = Path(self.tmp.name)
        self.terms = cp.companion_terms(COMPANION)

    def tearDown(self):
        self.tmp.cleanup()

    def scan(self, text, name="home/data.md", allow=()):
        f = self.kit / name
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
        return cp.leak_check(self.kit, [f], self.terms, list(allow))

    def test_terms_harvested(self):
        # block name, the under-review title (not the accepted one), the path's drive and top folder
        self.assertEqual(len(self.terms), 3)
        self.assertEqual(sum(t.is_path for t in self.terms), 1)

    def test_hits_and_masking(self):
        vs = self.scan("row: ada example wrote it\nsee q:/some folder/x\nA Synthetic Title About Four Words\n")
        self.assertEqual([v.line for v in vs], [1, 2, 3])
        self.assertTrue(all("[private term]" in v.text for v in vs))
        self.assertFalse(any("Ada" in v.text or "Synthetic" in v.text for v in vs))

    def test_every_term_on_a_line_masked(self):
        vs = self.scan("Ada Example and A Synthetic Title About Four Words\n")
        self.assertEqual(vs[0].text, "[private term] and [private term]")

    def test_term_wrapped_across_lines(self):
        vs = self.scan("intro A Synthetic Title\nAbout Four Words end\n")
        self.assertEqual([v.line for v in vs], [1])
        self.assertNotIn("Synthetic", vs[0].text)

    def test_quoted_title_cell_and_rejected_row(self):
        terms = cp.companion_terms(COMPANION.replace(
            "| p2 | Published Paper Title Here | X | V | accepted |",
            '| p2 | "Another Rejected Title Here" | X | V | rejected 2026 |'))
        f = self.kit / "home" / "t.md"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text("Another Rejected Title Here\n", encoding="utf-8")
        self.assertEqual(len(cp.leak_check(self.kit, [f], terms, [])), 1)

    def test_json_escaped_name(self):
        # json.dump(ensure_ascii=True) form of the name: only the decoding pass can find it
        vs = self.scan('{"who": "Ad\\u0061 Example"}\n', name="tools/a.json")
        self.assertEqual(len(vs), 1)
        self.assertEqual(self.scan('{"who": "Ad\\u0061 Example"}\n', name="tools/a.txt"), [])

    def test_allowlist_does_not_hide_a_second_term(self):
        allow = [("home/*.md", "private_term", "published thanks")]
        vs = self.scan("published thanks to Ada Example in A Synthetic Title About Four Words\n", allow=allow)
        self.assertEqual(len(vs), 1)

    def test_file_path_named_after_a_term(self):
        f = self.kit / "home" / "notes-ada-example.md"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text("plain\n", encoding="utf-8")
        vs = cp.leak_check_git(self.kit, [f], self.terms, [])
        self.assertEqual([v.text for v in vs], ["[file path names a private term]"])

    def test_clean_and_word_boundary(self):
        self.assertEqual(self.scan("Published Paper Title Here\nAda Examples is another name\n"), [])

    def test_path_allowed_on_provenance_line_only(self):
        self.assertEqual(self.scan("- **Provenance:** `Q:\\Some Folder\\out`\n"), [])
        self.assertEqual(len(self.scan("- **Provenance:** Ada Example\n")), 1)

    def test_no_example_exemption(self):
        self.assertEqual(len(self.scan("Example (Project, 2026): Ada Example said so\n")), 1)

    def test_allowlist(self):
        allow = [("home/*.md", "private_term", "published thanks")]
        self.assertEqual(self.scan("published thanks to Ada Example\n", allow=allow), [])


if __name__ == "__main__":
    unittest.main()
