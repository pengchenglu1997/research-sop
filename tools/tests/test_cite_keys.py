"""research-sop/scripts/cite_keys.py on .aux, .tex and .md manuscripts and Markdown/TSV/CSV records."""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "research-sop" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import cite_keys  # noqa: E402

TEX = r"""\section{Intro}
Prior work \citep{smith2020,jones2019} and \citet[p.~3]{lee2021}.
See also \cite*{wu2018} and \parencite[see][12]{ng2017}; \textcite{ko2016}.
\autocite{Park2015} \citealp{mo2014} \Citet{zhou2013}.
% \cite{commented2000} is not cited
\nocite{*}
\nocite{silent2001}
"""
AUX = r"""\relax
\citation{smith2020,jones2019}
\citation{lee2021}
\abx@aux@cite{0}{wu2018}
\bibdata{refs}
"""
MD = """Readers rank posts [@smith2020; see @jones2019, p. 3]. As [-@lee2021] showed,
the effect holds. Mail me at [someone@example.org]. A @bare mention is not a citation.
"""
RECORD_MD = """# Citation verification, pass of 2026-11-20 (34 keys)

| ID | status | evidence | proposed fix |
|---|---|---|---|
| `smith2020` | VERIFIED | metadata | keep |
| jones2019 | VERIFIED | L1 | keep |
| old2010 | VERIFIED | L1 | keep |

Notes:
- `park2015` METADATA_MISMATCH, corrected
- a line without a key
"""
BIB = """@article{smith2020, title={A}}
@book{jones2019,
  title={B}}
@string{foo = "bar"}
@comment{ignored,}
"""


def run(argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        code = cite_keys.main([str(a) for a in argv])
    return code, out.getvalue()


def section(text, head):
    """The indented keys listed under the line that starts with `head`."""
    lines = text.splitlines()
    i = next(n for n, ln in enumerate(lines) if ln.startswith(head))
    got = []
    for ln in lines[i + 1:]:
        if not ln.startswith("  "):
            break
        got.append(ln.split()[0])
    return got, int(lines[i].rsplit(":", 1)[1])


class CiteKeys(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, name, text):
        p = self.root / name
        p.write_text(text, encoding="utf-8")
        return p

    def test_tex_keys(self):
        keys = cite_keys.cited_keys(self.write("m.tex", TEX))
        self.assertEqual(keys, ["smith2020", "jones2019", "lee2021", "wu2018", "ng2017", "ko2016",
                                "Park2015", "mo2014", "zhou2013"])

    def test_aux_keys(self):
        keys = cite_keys.cited_keys(self.write("m.aux", AUX))
        self.assertEqual(keys, ["smith2020", "jones2019", "lee2021", "wu2018"])

    def test_md_keys(self):
        keys = cite_keys.cited_keys(self.write("m.md", MD))
        self.assertEqual(keys, ["smith2020", "jones2019", "lee2021"])

    def test_markdown_record(self):
        keys = cite_keys.record_keys(self.write("rec.md", RECORD_MD))
        self.assertEqual(keys, ["smith2020", "jones2019", "old2010", "park2015"])

    def test_tsv_and_csv_records(self):
        tsv = self.write("rec.tsv", "status\tcitekey\tnote\nVERIFIED\tsmith2020\tx\nVERIFIED\t`lee2021`\t\n")
        self.assertEqual(cite_keys.record_keys(tsv), ["smith2020", "lee2021"])
        csv_ = self.write("rec.csv", "key,status\nsmith2020,VERIFIED\n\"jones2019; wu2018\",VERIFIED\n")
        self.assertEqual(cite_keys.record_keys(csv_), ["smith2020", "jones2019", "wu2018"])
        first = self.write("first.csv", "entry,status\nko2016,VERIFIED\n")
        self.assertEqual(cite_keys.record_keys(first), ["ko2016"])  # no key column: the first

    def test_report_and_exit_codes(self):
        tex = self.write("m.tex", TEX)
        rec = self.write("rec.md", RECORD_MD)
        bib = self.write("refs.bib", BIB)
        code, out = run(["--manuscript", tex, "--record", rec, "--bib", bib])
        self.assertEqual(code, 1)
        self.assertIn("cited: 9 keys in 1 manuscript file(s)", out)
        self.assertIn("record: 4 keys (rec.md)", out)
        missing, n = section(out, "missing from the record")
        self.assertEqual(n, 7)
        self.assertEqual(missing, ["lee2021", "wu2018", "ng2017", "ko2016", "Park2015", "mo2014", "zhou2013"])
        self.assertIn("case differs", out)  # Park2015 against park2015
        stale, n = section(out, "in the record, no longer cited")
        self.assertEqual((stale, n), (["old2010", "park2015"], 2))
        absent, n = section(out, "cited, absent from the .bib")
        self.assertEqual(n, 7)
        self.assertNotIn("smith2020", absent)

    def test_clean_pass_and_several_manuscripts(self):
        a = self.write("a.tex", r"\cite{smith2020}")
        b = self.write("b.md", "Text [@jones2019].")
        rec = self.write("rec.md", RECORD_MD)
        code, out = run(["--manuscript", a, b, "--record", rec])
        self.assertEqual(code, 0)
        self.assertIn("missing from the record: 0", out)
        self.assertNotIn("absent from the .bib", out)

    def test_bad_arguments(self):
        rec = self.write("rec.md", RECORD_MD)
        tex = self.write("m.tex", TEX)
        self.assertEqual(run(["--manuscript", self.root / "none.tex", "--record", rec])[0], 2)
        self.assertEqual(run(["--manuscript", self.write("m.docx", "x"), "--record", rec])[0], 2)
        self.assertEqual(run(["--manuscript", tex, "--record", self.write("r.json", "{}")])[0], 2)
        self.assertEqual(run(["--manuscript", tex])[0], 2)
        self.assertEqual(run([])[0], 2)

    def test_reads_only(self):
        tex = self.write("m.tex", TEX)
        rec = self.write("rec.md", RECORD_MD)
        before = {p.name: p.read_bytes() for p in self.root.iterdir()}
        run(["--manuscript", tex, "--record", rec])
        self.assertEqual({p.name: p.read_bytes() for p in self.root.iterdir()}, before)


if __name__ == "__main__":
    unittest.main()
