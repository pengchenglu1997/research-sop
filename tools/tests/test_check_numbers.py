"""scripts/check_numbers.py: every number in a draft against the results index."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[2]
SCRIPT = KIT / "research-sop" / "scripts" / "check_numbers.py"
sys.path.insert(0, str(SCRIPT.parent))
import check_numbers as cn  # noqa: E402

INDEX = """# Results index

| # | Location | Quantity as printed | Owner | Status |
|---|---|---|---|---|
| 1 | Intro | 1,250 works; 62.5% of events; median 43 | a.json | DESCRIPTIVE |
| 2 | 4.1 | coverage .681 to .749; 7 of 18 lists | b.json | FINDING |
| 3 | 4.2 | gap 12.34 points | c.json | RAW |
| 4 | 4.3 | old share .40 | d.json | FINDING (superseded by 5) |
| 5 | 4.3 | share .44 | d.json | FINDING |
| 6 | 4.4 | 98% of matched slots | e.json | FINDING |
"""


class CheckNumbers(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.tmp = Path(d.name)
        self.index = self.tmp / "results_index.md"
        self.index.write_text(INDEX, encoding="utf-8")

    def run_on(self, name, text, *extra):
        f = self.tmp / name
        f.write_text(text, encoding="utf-8")
        out = self.tmp / "out.json"
        p = subprocess.run([sys.executable, str(SCRIPT), str(f), "--index", str(self.index),
                            "--ok-status", "FINDING,DESCRIPTIVE", "--json", str(out), *extra],
                           capture_output=True, text=True, encoding="utf-8")
        data = json.loads(out.read_text(encoding="utf-8")) if out.exists() else None
        return p.returncode, data

    def cats(self, data):
        return {(x["number"], x["category"]) for x in data["numbers"]}

    def test_matched_rounded_status_superseded_missing(self):
        # one source row per line, so the line-level isolation check stays out of the way
        rc, data = self.run_on("a.tex", "We read 1,250 works.\nCoverage ran .681 to .749 over 7 of 18 lists.\n"
                                        "The gap is 12.3 points.\nThe share was .40.\nA new value: 55.5.\n")
        got = self.cats(data)
        self.assertIn(("1,250", "matched"), got)
        self.assertIn((".681", "matched"), got)
        self.assertIn(("12.3", "status"), got)          # only in a RAW row
        self.assertIn((".40", "superseded"), got)
        self.assertIn(("55.5", "missing"), got)
        self.assertEqual(rc, 1)

    def test_rounding_and_percent_equivalence(self):
        rc, data = self.run_on("b.md", "Coverage reached .68.\nThe head held 62.5\\%.\nAbout .98 of slots matched.\n")
        got = self.cats(data)
        self.assertIn((".68", "matched-rounded"), got)
        self.assertIn((".98", "matched"), got)           # 98% in the index
        self.assertEqual(rc, 0)

    def test_ignored_contexts(self):
        text = ("See Table~2, Section 4 and Appendix B; published in 2021 (Smith 2019, \\cite{smith2019}). "
                "Model v61 and Qwen3.8 ran \\vspace{12pt} once. % 99 in a comment\n"
                "A line we skip 77.7 % numbers: ignore\n")
        rc, data = self.run_on("c.tex", text)
        checked = [x for x in data["numbers"] if x["category"] != "ignored"]
        self.assertEqual(checked, [], checked)
        self.assertEqual(rc, 0)

    def test_isolated_is_listed_but_does_not_fail(self):
        # 43 comes from row 1, .749 and 7 from row 2: 43 shares no row with the others
        rc, data = self.run_on("d.md", "Coverage .749 in 7 lists, median 43.\n")
        self.assertIn(("43", "isolated"), self.cats(data))
        self.assertEqual(rc, 0)

    def test_leading_dot_and_unicode_minus(self):
        n = cn.parse_number(".015")
        self.assertEqual(str(n.value), "0.015")
        self.assertEqual([x[0].text for x in cn.numbers_in("a drop of −0.4 points")], ["-0.4"])

    def test_bad_input_exits_2(self):
        f = self.tmp / "e.md"
        f.write_text("1\n", encoding="utf-8")
        self.assertEqual(subprocess.run([sys.executable, str(SCRIPT), str(f), "--index", str(self.tmp / "none.md")],
                                        capture_output=True).returncode, 2)
        bad = self.tmp / "noindex.md"
        bad.write_text("| a | b |\n|---|---|\n| 1 | 2 |\n", encoding="utf-8")
        self.assertEqual(subprocess.run([sys.executable, str(SCRIPT), str(f), "--index", str(bad)],
                                        capture_output=True).returncode, 2)


if __name__ == "__main__":
    unittest.main()
