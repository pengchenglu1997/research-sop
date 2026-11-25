"""research-sop/scripts/number_sentences.py on LaTeX and Markdown fixtures."""
import contextlib
import hashlib
import io
import re
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "research-sop" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import number_sentences  # noqa: E402
import textsplit  # noqa: E402

MD = """# Introduction

We study how readers rank posts. Prior work used digest lists, e.g. the Digest list.
This paper asks a narrower question.

# Data and Methods

We collected 1,204 reviews from two platforms. Each review was coded twice.

## Coding

Two coders read every review. They agreed on 91% of items.

# Results

Readers ranked pinned posts higher. The effect held in both platforms!

# References

Smith, J. 2020. A book. Press.
"""

TEX = r"""\documentclass{article}
\begin{document}
\section{Introduction}
We study how readers rank posts.
Prior work used digest lists.

\section{Results}\label{sec:res}
Readers ranked pinned posts higher (Table~\ref{t1}).
The effect held on both platforms.
% a comment that is not a sentence
\subsection{Robustness}
A second sample gave the same answer.
\end{document}
"""

ID = re.compile(r"^S\d+\.\d+$")


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = number_sentences.main([str(a) for a in argv])
    return code, out.getvalue()


def body(text):
    return [ln.split("\t") for ln in text.splitlines() if ln and not ln.startswith("#")]


class NumberSentences(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.md = self.root / "paper.md"
        self.md.write_text(MD, encoding="utf-8")
        self.tex = self.root / "paper.tex"
        self.tex.write_text(TEX, encoding="utf-8")

    def tearDown(self):
        self._tmp.cleanup()

    def test_markdown_ids_stable_and_unique(self):
        code, a = run([self.md])
        self.assertEqual(code, 0)
        code, b = run([self.md])
        self.assertEqual(a, b)  # stable across runs
        rows = body(a)
        ids = [r[0] for r in rows]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(ID.match(i) for i in ids), ids)
        self.assertTrue(all(len(r) == 3 for r in rows))
        got = {(r[0], r[1]): r[2] for r in rows}
        self.assertEqual(got[("S1.1", "Introduction")], "We study how readers rank posts.")
        # "e.g." does not end a sentence; the hard wrap is joined
        self.assertEqual(got[("S1.2", "Introduction")],
                         "Prior work used digest lists, e.g. the Digest list.")
        self.assertEqual(got[("S1.3", "Introduction")], "This paper asks a narrower question.")
        self.assertIn(("S3.1", "Coding"), got)  # a subsection is its own section
        self.assertIn(("S4.2", "Results"), got)
        self.assertFalse(any("Smith" in r[2] for r in rows))  # references left out

    def test_header_and_count_line(self):
        code, text = run([self.md])
        lines = text.splitlines()
        self.assertTrue(lines[0].startswith("# number_sentences: paper.md"))
        self.assertIn(textsplit.SPLITTER_VERSION, lines[0])
        self.assertIn(hashlib.sha256(self.md.read_bytes()).hexdigest(), lines[0])
        rows = body(text)
        n_secs = len({r[0].split(".")[0] for r in rows})
        self.assertEqual(lines[-1], f"# sentences: {len(rows)} in {n_secs} sections")
        self.assertEqual(len(rows), 9)

    def test_section_filter_keeps_ids(self):
        _, full = run([self.md])
        code, part = run([self.md, "--section", "results", "coding"])
        self.assertEqual(code, 0)
        rows = body(part)
        self.assertEqual({r[1] for r in rows}, {"Results", "Coding"})
        full_rows = {tuple(r) for r in body(full)}
        self.assertTrue(all(tuple(r) in full_rows for r in rows))  # not renumbered
        self.assertTrue(part.splitlines()[-1].startswith(f"# sentences: {len(rows)} in 2 sections"))
        code, refs = run([self.md, "--section", "references"])
        self.assertTrue(any("Smith" in r[2] for r in body(refs)))  # named, so included
        code, none = run([self.md, "--section", "nothing-like-this"])
        self.assertEqual(code, 0)
        self.assertEqual(body(none), [])
        self.assertIn("no section matched", none)

    def test_latex_fixture(self):
        code, text = run([self.tex])
        self.assertEqual(code, 0)
        rows = body(text)
        titles = [r[1] for r in rows]
        self.assertIn("Introduction", titles)
        self.assertIn("Robustness", titles)
        sents = [r[2] for r in rows]
        self.assertIn("We study how readers rank posts.", sents)
        self.assertIn("A second sample gave the same answer.", sents)
        self.assertFalse(any("comment" in s or "\\section" in s for s in sents))
        ids = [r[0] for r in rows]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(text.splitlines()[-1].startswith(f"# sentences: {len(rows)} in "))

    def test_out_file_and_bad_input(self):
        out = self.root / "o" / "ids.tsv"
        code, msg = run([self.md, "--out", out])
        self.assertEqual(code, 0)
        _, std = run([self.md])
        self.assertEqual(out.read_text(encoding="utf-8"), std)
        self.assertIn("->", msg)
        code, _ = run([self.root / "missing.md"])
        self.assertEqual(code, 2)
        code, _ = run([])
        self.assertEqual(code, 2)

    def test_no_heading_text(self):
        p = self.root / "plain.txt"
        p.write_text("One sentence here. Another one follows.\n", encoding="utf-8")
        code, text = run([p])
        self.assertEqual(code, 0)
        rows = body(text)
        self.assertEqual([r[0] for r in rows], ["S0.1", "S0.2"])


if __name__ == "__main__":
    unittest.main()
