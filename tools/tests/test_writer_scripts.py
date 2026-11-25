#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Tests for the is-academic-writer scripts (textsplit, texclean, sentence_metrics,
section_lengths, scan_submission, disc_screen, readability_scan).

Every fixture is generated into a temporary folder; nothing is written into the kit.
Run:  python tools/tests/test_writer_scripts.py        (or python -m unittest from tools/tests)
Needs pymupdf and pypdf (tools/requirements.txt).
"""
from __future__ import annotations

import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True
KIT = Path(__file__).resolve().parents[2]
SCRIPTS = KIT / "research-sop" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import textsplit  # noqa: E402
import texclean  # noqa: E402

ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")


def run(script: str, *args, cwd=None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, args)], capture_output=True,
                          text=True, encoding="utf-8", env=ENV, cwd=cwd)


# ------------------------------------------------------------------ fixture builders
def make_pdf(path: Path, blocks: list[str], fontsize: float = 8.0) -> None:
    """One text block per entry, separated by a gap, flowing over as many pages as needed.
    A block that contains a newline keeps its own line breaks; others wrap at 110 characters."""
    import pymupdf
    doc = pymupdf.open()
    page = doc.new_page(width=612, height=792)
    y = 50.0
    for b in blocks:
        lines = b.split("\n") if "\n" in b else (textwrap.wrap(b, 110) or [b])
        h = len(lines) * fontsize * 1.3
        if y + h > 750:
            page = doc.new_page(width=612, height=792)
            y = 50.0
        page.insert_text((50, y), "\n".join(lines), fontsize=fontsize)
        y += h + 3 * fontsize
    doc.save(str(path))
    doc.close()


INTRO = ("Posting platforms shape which posts people notice. We study how a synthetic platform "
         "ranks posts, and we compare its ranking with a list kept by editors over ten years.")
RELATED = ("Prior work has measured platform rankings in several domains. Few studies compare a "
           "platform with an editors' list, and none does so for posts.")
RESULTS = ("The platform share rose from 12.5% to 31.2% (95% CI 28.1 to 34.0) across 1,204 posts, "
           "with 204, 311, 402, 517 and 612 titles in the five yearly waves, as Table 2 shows. "
           "Editors kept 48 of the 60 titles in the list.")
DISCUSSION = ("The preregistered comparison did not find a gap in the editors' list. The result may "
              "suggest that the two records agree on the head of the distribution, not on the tail.")
ABSTRACT = ("We compare a platform ranking with an editors' list, e.g. for new fiction. The platform "
            "share rose from 12.5% to 31.2% over ten years. The two records agree on the head of the "
            "distribution. They differ on the tail, which the list leaves out.")


def aaai_blocks() -> list[str]:
    return ["A Synthetic Study of Reading Platforms", "Anonymous submission", "Abstract", ABSTRACT,
            "Copyright \u00a9 2026, Association for the Advancement of Artificial Intelligence (www.aaai.org). "
            "All rights reserved.",
            "1 Introduction", INTRO, "2 Related Work", RELATED, "3 Results", RESULTS,
            "Table 1: Posts per wave and share of platform titles.",
            "4 Discussion", DISCUSSION, "References", "Doe, J. 2020. A study of lists. Journal of Tests 1(2): 3-4."]


def acm_blocks() -> list[str]:
    return ["Reading Together: A Synthetic Interview Study", "ABSTRACT", ABSTRACT, "CCS CONCEPTS",
            "\u2022 Human-centered computing \u2192 Empirical studies in HCI.", "KEYWORDS",
            "interviews, reading, platforms", "ACM Reference Format:",
            "Anonymous Author(s). 2027. Reading Together. In Proceedings of the CHI Conference.",
            "1 INTRODUCTION", INTRO, "2 RELATED WORK", "2.1 Reading Communities", RELATED,
            "3 FINDINGS", RESULTS, "4 DISCUSSION", "4.1 Design Implications", DISCUSSION, "REFERENCES",
            "Jane Doe. 2020. A study of lists. In Proceedings of Tests."]


DOCX_TYPES = ('<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
              '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
              '<Default Extension="xml" ContentType="application/xml"/>'
              '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
              '</Types>')
DOCX_RELS = ('<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
             '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
             '</Relationships>')
W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


def make_docx(path: Path, paras: list[tuple[str | None, str]], creator: str = "Jane Roe",
              styles: dict[str, str] | None = None) -> None:
    body = []
    for style, text in paras:
        ppr = '<w:pPr><w:pStyle w:val="%s"/></w:pPr>' % style if style else ""
        body.append('<w:p>%s<w:r><w:t xml:space="preserve">%s</w:t></w:r></w:p>' % (ppr, text))
    doc = '<?xml version="1.0" encoding="UTF-8"?><w:document %s><w:body>%s</w:body></w:document>' % (W, "".join(body))
    core = ('<?xml version="1.0" encoding="UTF-8"?><cp:coreProperties '
            'xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:creator>%s</dc:creator></cp:coreProperties>' % creator)
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("[Content_Types].xml", DOCX_TYPES)
        z.writestr("_rels/.rels", DOCX_RELS)
        z.writestr("word/document.xml", doc)
        z.writestr("docProps/core.xml", core)
        if styles:
            st = "".join('<w:style w:styleId="%s"><w:name w:val="%s"/></w:style>' % (k, v) for k, v in styles.items())
            z.writestr("word/styles.xml", '<?xml version="1.0" encoding="UTF-8"?><w:styles %s>%s</w:styles>' % (W, st))


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="writer-scripts-"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)


# ------------------------------------------------------------------ textsplit
class TestSentences(Base):
    def test_abbreviations_decimals_and_lone_capitals(self):
        text = ("We follow Smith et al. (2020) and use e.g. surveys. Fig. 2 shows a 3.5 point rise vs. "
                "the baseline in the U.S. sample. Results are in Fig. A1 and Eq. B2 here. "
                "The effect holds on X. We then test i.e. robustness.")
        self.assertEqual(textsplit.split_sentences(text), [
            "We follow Smith et al. (2020) and use e.g. surveys.",
            "Fig. 2 shows a 3.5 point rise vs. the baseline in the U.S. sample.",
            "Results are in Fig. A1 and Eq. B2 here.",
            "The effect holds on X.",
            "We then test i.e. robustness.",
        ])

    def test_hard_wraps_hyphens_and_paragraphs(self):
        text = "The plat-\nform grew fast.\nIt kept\ngrowing.\n\nA heading without period\n\nNext Para here."
        self.assertEqual(textsplit.split_sentences(text), [
            "The platform grew fast.", "It kept growing.", "A heading without period", "Next Para here."])

    def test_column_break_rejoined(self):
        text = "The share rose over the\n\nten years we observed. Then it fell."
        self.assertEqual(textsplit.split_sentences(text),
                         ["The share rose over the ten years we observed.", "Then it fell."])


class TestSectionsPdf(Base):
    def test_aaai_pdf(self):
        pdf = self.tmp / "aaai.pdf"
        make_pdf(pdf, aaai_blocks())
        text = textsplit.read_any(pdf)
        self.assertEqual(textsplit.detect_profile(text), "aaai")
        secs = textsplit.find_sections(text)
        names = [s["name"] for s in secs]
        for want in ("Abstract", "Introduction", "Related Work", "Results", "Discussion", "References"):
            self.assertIn(want, names)
        roles = {s["name"]: s["role"] for s in secs}
        self.assertEqual(roles["Results"], "results")
        self.assertEqual(roles["Introduction"], "intro")
        ab = textsplit.abstract(text)
        self.assertTrue(ab.startswith("We compare a platform ranking"))
        self.assertTrue(ab.endswith("which the list leaves out."))
        self.assertNotIn("Copyright", ab)
        self.assertGreater(textsplit.coverage(secs, len(text.split("\n"))), 0.85)

    def test_acm_pdf(self):
        pdf = self.tmp / "acm.pdf"
        make_pdf(pdf, acm_blocks())
        text = textsplit.read_any(pdf)
        self.assertEqual(textsplit.detect_profile(text), "acm")
        secs = textsplit.find_sections(text)
        by_name = {s["name"]: s for s in secs}
        self.assertEqual(by_name["INTRODUCTION"]["level"], 1)
        self.assertEqual(by_name["INTRODUCTION"]["role"], "intro")
        self.assertEqual(by_name["Reading Communities"]["level"], 2)
        self.assertEqual(by_name["Reading Communities"]["role"], "related")      # inherited
        self.assertEqual(by_name["Design Implications"]["role"], "discussion")   # inherited, not "design"
        self.assertEqual(by_name["FINDINGS"]["role"], "results")
        ab = textsplit.abstract(text)
        self.assertTrue(ab.startswith("We compare a platform ranking"))
        self.assertNotIn("Human-centered", ab)
        self.assertNotIn("interviews", ab)
        # the Introduction section holds its own paragraph and not the front matter
        intro = textsplit.section_text(text, by_name["INTRODUCTION"])
        self.assertIn("Posting platforms shape", intro)
        self.assertNotIn("ACM Reference Format", intro)

    def test_springer_text_runin_abstract(self):
        text = ("A Study of Post Prices\nJane Doe\n"
                "Abstract This paper studies prices of posts across twelve markets and finds a large premium.\n"
                "Keywords Cultural economics \u00b7 Post prices \u00b7 Awards\n"
                "JEL Classification Z11 \u00b7 D40\n"
                "1 Introduction\nBook prices vary across markets.\n2 Data\nWe collected prices.\n")
        self.assertEqual(textsplit.detect_profile(text), "springer")
        self.assertEqual(textsplit.abstract(text),
                         "This paper studies prices of posts across twelve markets and finds a large premium.")
        roles = [s["role"] for s in textsplit.find_sections(text)]
        self.assertEqual(roles, ["abstract", "front", "front", "intro", "data_method"])

    def test_list_items_are_not_sections(self):
        text = ("Abstract\nA short abstract of the paper that has enough words to count here.\n"
                "1 Introduction\nWe make three contributions:\n"
                "2. A description of the categories of use for which users\nemploy the system.\n"
                "3. An account of the roles.\n2 Related Work\nPrior work.\n3 Results\nFindings.\n")
        names = [s["name"] for s in textsplit.find_sections(text, "aaai")]
        self.assertEqual(names, ["Abstract", "Introduction", "Related Work", "Results"])

    def test_markdown_and_table_header(self):
        md = "# Title\n\n## Introduction\n\nText.\n\n## Results\n\nMore text.\n"
        self.assertEqual(textsplit.detect_profile(md), "markup")
        self.assertEqual([s["role"] for s in textsplit.find_sections(md)], [None, "intro", "results"])
        pdf_like = "Abstract\nThe abstract.\n# of users\n# of reviews\n1 Introduction\nText.\n"
        self.assertNotEqual(textsplit.detect_profile(pdf_like), "markup")

    def test_marks_and_coverage(self):
        marks = self.tmp / "marks.json"
        marks.write_text(json.dumps({"source": "manual", "marks": [[1, "abstract"], [3, "intro", "Intro"], [6, "END"]]}),
                         encoding="utf-8")
        secs = textsplit.load_marks(marks)
        self.assertEqual([s["kind"] for s in secs], ["manual", "manual"])
        self.assertTrue(all(s["source"] == "manual" for s in secs))
        self.assertEqual((secs[1]["start"], secs[1]["end"]), (2, 5))
        self.assertAlmostEqual(textsplit.coverage(secs, 10), 0.5)
        lines = ["H1", "a b", "H2", "c", "d", "END", "x", "y", "z", "w"]
        self.assertEqual(textsplit.section_text(lines, secs[1]), "c\nd")

    def test_cli_json(self):
        pdf = self.tmp / "aaai-cli.pdf"
        make_pdf(pdf, aaai_blocks())
        out = self.tmp / "ts" / "sections.json"
        r = run("textsplit.py", pdf, "--json", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(data["profile"], "aaai")
        self.assertGreater(data["coverage"], 0.85)
        self.assertIn("coverage:", r.stdout)


# ------------------------------------------------------------------ LaTeX
class TestLatex(Base):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        (cls.tmp / "sections").mkdir()
        (cls.tmp / "main.tex").write_text(
            "\\documentclass{article}\n\\usepackage{graphicx}\n\\title{A Test}\n\\begin{document}\n\\maketitle\n"
            "\\begin{abstract}\nWe study synthetic manuscripts. The abstract has two sentences.\n\\end{abstract}\n"
            "% \\input{sections/old}\n\\input{sections/intro}\n\\include{sections/discussion}\n\\end{document}\n",
            encoding="utf-8")
        (cls.tmp / "sections" / "intro.tex").write_text(
            "\\section{Introduction}\nPosting platforms shape opinion. % zzcommentzz must not count\n"
            "We measure it in two ways~\\cite{doe2020}.\n", encoding="utf-8")
        (cls.tmp / "sections" / "discussion.tex").write_text(
            "\\section{Discussion}\nWe do not\nclaim that the effect is causal, and a full account is beyond the scope of this\n"
            "paper. The results may perhaps hold elsewhere.\n", encoding="utf-8")
        (cls.tmp / "sections" / "old.tex").write_text("OLDTEXT should not appear.\n", encoding="utf-8")

    def test_flatten_and_clean(self):
        missing: list = []
        flat = texclean.flatten(self.tmp / "main.tex", missing)
        self.assertIn("Posting platforms", flat)
        self.assertIn("beyond the scope", flat)
        self.assertNotIn("OLDTEXT", flat)
        self.assertEqual(missing, [])
        clean = texclean.clean(flat)
        self.assertIn("# Abstract", clean)
        self.assertIn("# Introduction", clean)
        self.assertNotIn("zzcommentzz", clean)
        self.assertIn("[cite]", clean)
        self.assertNotIn("A Test", clean)

    def test_abstract_from_tex(self):
        text = textsplit.read_any(self.tmp / "main.tex")
        self.assertEqual(textsplit.abstract(text), "We study synthetic manuscripts. The abstract has two sentences.")
        raw = (self.tmp / "main.tex").read_text(encoding="utf-8")
        self.assertEqual(textsplit.abstract(raw), "We study synthetic manuscripts. The abstract has two sentences.")

    def test_section_lengths_tex(self):
        budget = self.tmp / "budget.json"
        budget.write_text(json.dumps({"sections": {"abstract": {"budget": 10}, "intro": {"budget": 12},
                                                   "discussion": {"budget": 30}}, "total_words": 7000}),
                          encoding="utf-8")
        r = run("section_lengths.py", self.tmp / "main.tex", "--budget", budget)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("MISSING", r.stdout)
        intro = next(ln for ln in r.stdout.splitlines() if ln.startswith("Introduction"))
        self.assertEqual(int(intro.split()[1]), 11)  # 11 words; the % comment is not counted
        self.assertNotIn("fell under a recognised heading", r.stdout)   # coverage is fine
        self.assertNotIn("not found", r.stdout + r.stderr)               # every input was found
        self.assertIn("total 46 vs limit 7000 -> ok", r.stdout)

    def test_readability_scan_tex(self):
        out = self.tmp / "rs"
        r = run("readability_scan.py", "--in", self.tmp / "main.tex", "--out", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((out / "scan_report.md").exists())
        self.assertTrue((out / "main.clean.txt").exists())
        self.assertIn("status words: none", (out / "scan_report.md").read_text(encoding="utf-8"))


# ------------------------------------------------------------------ docx
class TestDocx(Base):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.docx = cls.tmp / "paper.docx"
        make_docx(cls.docx, [("Title", "Synthetic Paper"), ("Heading1", "Introduction"),
                             (None, "We introduce the study."), ("Heading1", "Limitations"),
                             (None, "It is possible that the sample is biased. The sample covers three cities.")])

    def test_docx_paragraph_levels(self):
        levels = [lv for lv, _ in textsplit.docx_paragraphs(self.docx)]
        self.assertEqual(levels, [1, 1, 0, 1, 0])
        other = self.tmp / "styled.docx"
        make_docx(other, [("berschrift1", "Methods"), (None, "Text.")], styles={"berschrift1": "heading 1"})
        self.assertEqual([lv for lv, _ in textsplit.docx_paragraphs(other)], [1, 0])

    def test_section_lengths_docx(self):
        r = run("section_lengths.py", self.docx)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Limitations", r.stdout)

    def test_scan_submission_docx_metadata(self):
        r = run("scan_submission.py", self.docx, "--authors", "Roe")
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("metadata:creator", r.stdout)


# ------------------------------------------------------------------ submission package
class TestSubmission(Base):
    def test_zip_members_and_file_names(self):
        inner = self.tmp / "inner.zip"
        with zipfile.ZipFile(inner, "w") as z:
            z.writestr("notes.txt", "Collected at Example University in 2025.\n")
        supp = self.tmp / "supplement.zip"
        with zipfile.ZipFile(supp, "w") as z:
            z.writestr("code/run.log", "2026-09-01 12:00 job 42 started by user lu on node7\n")
            z.writestr("code/Lu_analysis.sh", "echo done\n")
            z.write(inner, "data/inner.zip")
            z.writestr("fig/plot.png", b"\x89PNG\r\n\x1a\n\x00\x00\x00binary")
        r = run("scan_submission.py", supp, "--authors", "Lu", "--org", "Example University")
        self.assertEqual(r.returncode, 2, r.stdout)  # the skipped image keeps the package from passing
        self.assertIn("run.log:1", r.stdout)
        self.assertIn("[author name]", r.stdout)
        self.assertIn("[author name in file name]", r.stdout)
        self.assertIn("Lu_analysis.sh", r.stdout)
        self.assertIn("inner.zip!/notes.txt", r.stdout)
        self.assertIn("[organisation]", r.stdout)
        self.assertIn("SKIPPED", r.stdout)
        self.assertIn("plot.png", r.stdout)
        self.assertFalse(any(ln.startswith("CLEAN:") for ln in r.stdout.splitlines()), r.stdout)
        # without the image: findings only, exit 1
        text_only = self.tmp / "supplement-text.zip"
        with zipfile.ZipFile(text_only, "w") as z:
            z.writestr("code/run.log", "job started by user lu\n")
        r = run("scan_submission.py", text_only, "--authors", "Lu")
        self.assertEqual(r.returncode, 1, r.stdout)

    def test_unparseable_pdf_is_unscanned(self):
        folder = self.tmp / "pkg"
        folder.mkdir()
        (folder / "paper.pdf").write_bytes(b"%PDF-1.4\n garbage by Lu, University of Somewhere\n%%EOF\n")
        r = run("scan_submission.py", folder, "--authors", "Lu")
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("UNSCANNED", r.stdout)
        self.assertFalse(any(ln.startswith("CLEAN:") for ln in r.stdout.splitlines()), r.stdout)

    def test_pdf_without_text_layer_is_unscanned(self):
        import pymupdf
        pdf = self.tmp / "blank.pdf"
        doc = pymupdf.open()
        doc.new_page()
        doc.save(str(pdf))
        doc.close()
        r = run("scan_submission.py", pdf, "--authors", "Lu")
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("no text layer", r.stdout)

    def test_clean_folder_and_empty_authors_warning(self):
        folder = self.tmp / "cleanpkg"
        folder.mkdir()
        (folder / "README").write_text("Run the notebook to rebuild the tables.\n", encoding="utf-8")
        r = run("scan_submission.py", folder)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARNING: --authors is empty", r.stdout)
        self.assertIn("CLEAN:", r.stdout)
        r2 = run("scan_submission.py", folder, "--authors", "Roe")
        self.assertNotIn("WARNING", r2.stdout)

    def test_extensionless_text_is_read(self):
        folder = self.tmp / "pkg2"
        folder.mkdir()
        (folder / "Makefile").write_text("OWNER = lu\n", encoding="utf-8")
        r = run("scan_submission.py", folder, "--authors", "Lu")
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("Makefile:1", r.stdout)

    def test_utf16_and_utf32_text_is_decoded_and_the_name_found(self):
        """The planted defect of 2026-09-29: a UTF-16 notes file (PowerShell `>`, Notepad
        'Unicode') with the author's name was reported CLEAN."""
        line = "Collected by Okonkwo at University of Testland in 2025.\n"
        cases = {"bom-le.txt": line.encode("utf-16"), "nobom-le.log": line.encode("utf-16-le"),
                 "nobom-be.txt": line.encode("utf-16-be"), "bom32.txt": line.encode("utf-32"),
                 "bom8.md": line.encode("utf-8-sig"), "member.zip": None}
        for name, blob in cases.items():
            with self.subTest(name=name):
                folder = self.tmp / ("enc-" + name.replace(".", "-"))
                folder.mkdir(exist_ok=True)
                if blob is None:
                    with zipfile.ZipFile(folder / name, "w") as z:
                        z.writestr("notes.txt", line.encode("utf-16"))
                else:
                    (folder / name).write_bytes(blob)
                r = run("scan_submission.py", folder, "--authors", "Okonkwo", "--org", "University of Testland")
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn("[author name]", r.stdout)
                self.assertIn("[organisation]", r.stdout)
                self.assertFalse(any(ln.startswith("CLEAN:") for ln in r.stdout.splitlines()), r.stdout)

    def test_undecodable_text_file_is_unscanned_never_clean(self):
        folder = self.tmp / "enc-bad"
        folder.mkdir()
        (folder / "notes.txt").write_bytes(bytes(range(256)) * 40)            # binary under a text extension
        (folder / "half.log").write_bytes("Okonkwo wrote this.".encode("utf-16-le")[:-1] + b"\xff\xfe\x00\x01" * 400)
        r = run("scan_submission.py", folder, "--authors", "Okonkwo")
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("UNSCANNED", r.stdout)
        self.assertIn("not decoded", r.stdout)
        self.assertFalse(any(ln.startswith("CLEAN:") for ln in r.stdout.splitlines()), r.stdout)
        import scan_submission as ss
        self.assertEqual(ss.decode_text(b"plain ascii\n")[1], "utf-8")
        self.assertEqual(ss.decode_text("caf\u00e9\n".encode("latin-1"))[1], "utf-8 (with replacement characters)")
        self.assertIsNone(ss.decode_text(bytes(range(256)) * 40)[0])

    def test_user_paths_and_hosts_are_flagged_for_a_hand_check(self):
        folder = self.tmp / "paths"
        folder.mkdir()
        (folder / "run.log").write_text(
            "loading /home/okonkwo/projects/run.py\nsaved to C:\\Users\\okonkwo\\Documents\\out.csv\n"
            "scratch /gscratch/scrubbed/lab7/data and /mmfs1/gscratch/lab/x\n"
            "login okonkwo@login.hpc.example.edu\nnothing here on the sixth line\n", encoding="utf-8")
        r = run("scan_submission.py", folder)                       # no --authors: the rule needs no name
        self.assertEqual(r.returncode, 1, r.stdout)
        hits = [ln for ln in r.stdout.splitlines() if "[user path: check by hand]" in ln]
        self.assertEqual(len(hits), 5, r.stdout)
        for needle in ("/home/okonkwo", "Users\\okonkwo", "/gscratch/scrubbed", "/mmfs1/gscratch", "okonkwo@login.hpc.example.edu"):
            self.assertTrue(any(needle in h for h in hits), needle)
        self.assertFalse(any("run.log:5" in h for h in hits))


# ------------------------------------------------------------------ metrics
class TestMetrics(Base):
    def test_sentence_metrics_budget_and_descriptive(self):
        pdf = self.tmp / "aaai.pdf"
        make_pdf(pdf, aaai_blocks())
        r = run("sentence_metrics.py", "--in", pdf)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("descriptive only", r.stdout)
        budget = self.tmp / "b.json"
        budget.write_text(json.dumps({"ceilings": {"splitter": textsplit.SPLITTER_VERSION,
                                                   "abstract_over40_max": 1, "body_over40_max": 0.2,
                                                   "ird_over40_max": 0.18, "ird_over60_max": "descriptive only",
                                                   "number_density_max": 0.1, "five_number_share_max": 0.16}}),
                          encoding="utf-8")
        out = self.tmp / "sm.json"
        r = run("sentence_metrics.py", pdf, "--budget", budget, "--json", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(data["mode"], "budget")
        self.assertTrue(data["comparable"])
        status = {c["key"]: c["status"] for c in data["checks"]}
        self.assertEqual(status["number_density_max"], "OVER")
        self.assertEqual(status["ird_over60_max"], "descriptive")
        self.assertEqual(status["abstract_over40_max"], "ok")
        res = data["sections"]["results"]
        self.assertGreaterEqual(res["share_5plus_numbers"], 0.5)   # the long numeric sentence
        self.assertEqual(data["sections"]["abstract"]["sentences"], 4)
        self.assertIn("body", data["dropped"])                        # what prose() left out is filed
        self.assertIn("results", data["dropped"])

    def test_number_counting(self):
        import sentence_metrics as sm
        self.assertEqual(sm.number_load("It rose in eight of the nine models, by 0.2 points (Smith 2020) [12, 13]."), (3, 1))
        self.assertEqual(sm.number_load("The real name outweighed an invented one, as in Table 2."), (0, 0))
        self.assertEqual(sm.number_load("All nine models moved, and half of readers did."), (2, 1))
        self.assertEqual(sm.number_load("Readers share fewer than three of ten posts."), (2, 1))
        self.assertEqual(sm.count_numbers("As Table 2 and Section 3.1 show, 12.5% of 1,204 rose by .4 (95% CI 3 to 5)."), 6)

    def test_disc_screen_headings_markers_and_screen(self):
        md = self.tmp / "draft.md"
        md.write_text("# Results\n\nWe found 3 effects.\n\n# Discussion\n\n" + DISCUSSION + "\n\n# Conclusion\n\nDone here now.\n",
                      encoding="utf-8")
        budget = self.tmp / "screen.json"
        budget.write_text(json.dumps({"discussion_screen": {"status_max": 0, "neg_per100_max": 1.4,
                                                            "hedge_per100_min": 0.5}}), encoding="utf-8")
        out = self.tmp / "ds.json"
        r = run("disc_screen.py", md, "--budget", budget, "--json", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        res = json.loads(out.read_text(encoding="utf-8"))["results"]["draft.md"]
        d = res["discussion"]
        self.assertEqual(d["status_terms"], 1)
        self.assertGreater(d["neg_per100"], 0)
        self.assertGreater(d["hedge_per100"], 0)
        self.assertEqual(d["screen"], "SCREEN (status terms)")
        self.assertIn("dropped", d)                       # the prose() drop record travels with the part
        self.assertIsNone(res["conclusion"])              # "Done here now." is under STAT_MIN_WORDS, as in sentence_metrics
        self.assertIn("no sentences", r.stdout)
        markers = self.tmp / "markers.json"
        markers.write_text(json.dumps({"source": "manual", "documents": {"draft": {
            "discussion": {"start": "The preregistered", "end": "# Conclusion"}}}}), encoding="utf-8")
        r = run("disc_screen.py", md, "--markers", markers)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("markers (manual)", r.stdout)
        self.assertIn("descriptive only", r.stdout)
        # the negation lexicon can be swapped; with no terms nothing is counted
        r = run("disc_screen.py", md, "--neg", "", "--json", out)
        d = json.loads(out.read_text(encoding="utf-8"))["results"]["draft.md"]["discussion"]
        self.assertEqual(d["neg_per100"], 0)

    def test_readability_status_words(self):
        md = self.tmp / "status.md"
        md.write_text("# Results\n\nThe exploratory estimate holds only within the sample of ten cities studied here.\n",
                      encoding="utf-8")
        out1, out2 = self.tmp / "r1", self.tmp / "r2"
        run("readability_scan.py", "--in", md, "--out", out1)
        run("readability_scan.py", "--in", md, "--out", out2, "--status-words", "exploratory,post hoc")

        def dense(folder):
            rep = (folder / "scan_report.md").read_text(encoding="utf-8")
            block = rep.split("### Qualifier-dense")[1].split("###")[0]
            return "exploratory estimate" in block
        self.assertFalse(dense(out1))
        self.assertTrue(dense(out2))


# ------------------------------------------------------------------ second pass: robustness
GENERIC_ABSTRACT = ("We study how readers find posts on a platform and how the platform ranks them over "
                    "time. We compare the ranking with an editors' list and report where the two agree.")


def generic_blocks() -> list[str]:
    """A paper with no template signal, carrying the lines that misled the generic parse:
    acronym lines, numbered list items that read as sentences, a '# of' table line and a
    heading wrapped over two upper-case lines."""
    return [
        "Finding Posts on a Platform", "Abstract", GENERIC_ABSTRACT, "Keywords: posts, platforms, rankings",
        "1 Introduction", INTRO,
        "We make three contributions.",
        "2. While others have shown that platforms are able to reorder the lists that readers see every week,\n"
        "we measure the systematic biases in what the platform shows and what it hides from its readers.",
        "3 This bias aligns with that present in the gen-\n"
        "eral web, as reflected in search results. It confirms earlier findings about duplication.",
        "4 Disparity in exposure leads to disparity in\n"
        "downstream reading. Readers open more of the posts the platform shows them first.",
        "2 Related Work", RELATED,
        "3 Methods", "We sampled 1,204 posts from the platform and the list.",
        "5USA, UK, IRL, AU, NZ, CAN",
        "MANOVA",
        "AIC, BIC",
        "4 Results", RESULTS,
        "# of posts per list\n12 14 16",
        "ANOVA",
        "4.1 Card Content", "The card content differed between the two records in most weeks.",
        "5 Discussion", DISCUSSION,
        "5.1 Design Implications", "Designers could show the list beside the ranking so readers see both records.",
        "5.2 Limitations", "The sample covers one platform and one list over ten years only.",
        "6\nRELATED WORK ON EYETRACKING\nIN INFORMATION SEARCH",
        "Eye tracking studies of search pages are few and small in scale.",
        "7 Conclusion", "The two records agree on the head and differ on the tail.",
        "References", "Doe, J. 2020. A study of lists. Journal of Tests 1(2): 3-4.",
    ]


class TestSectionsRobust(Base):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.pdf = cls.tmp / "generic.pdf"
        make_pdf(cls.pdf, generic_blocks())
        cls.text = textsplit.read_any(cls.pdf)
        cls.secs = textsplit.find_sections(cls.text)

    def test_pdf_text_is_never_markup(self):
        self.assertEqual(self.text.source, "pdf")
        self.assertIn("# of posts per list", self.text)
        self.assertNotEqual(self.secs[0]["profile"], "markup")
        self.assertNotIn("of posts per list", [s["name"] for s in self.secs])

    def test_acronyms_and_list_items_are_not_headings(self):
        names = [((s["number"] or "") + " " + s["name"]).strip() for s in self.secs]
        self.assertEqual(names, ["Abstract", "Keywords", "1 Introduction", "2 Related Work", "3 Methods",
                                 "4 Results", "4.1 Card Content", "5 Discussion", "5.1 Design Implications",
                                 "5.2 Limitations", "6 RELATED WORK ON EYETRACKING IN INFORMATION SEARCH",
                                 "7 Conclusion", "References"])

    def test_roles_limitations_subsection_keeps_its_own(self):
        roles = {s["name"]: s["role"] for s in self.secs}
        self.assertEqual(roles["Design Implications"], "discussion")   # inherited
        self.assertEqual(roles["Limitations"], "limitations")         # its own
        self.assertEqual(roles["Results"], "results")
        by_role = textsplit.sections_by_role(self.text, self.secs)
        self.assertNotIn("one platform and one list", by_role["discussion"])
        self.assertIn("one platform and one list", by_role["limitations"])

    def test_no_warnings_on_a_clean_parse(self):
        self.assertEqual(textsplit.structure_warnings(self.text, self.secs), [])
        self.assertGreater(textsplit.coverage(self.secs, len(self.text.split("\n"))), 0.85)

    def test_sentence_like_rule(self):
        self.assertTrue(textsplit._sentence_like("While others have shown that platforms are able", ""))
        self.assertTrue(textsplit._sentence_like("Disparity in exposure leads to disparity in", "downstream"))
        self.assertFalse(textsplit._sentence_like("When Rankings Diverge From the Editors' List", ""))
        self.assertFalse(textsplit._sentence_like("The multinomial distribution and the log-likelihood function", ""))

    def test_caps_line_rule(self):
        for s in ("MANOVA", "AIC, BIC", "5USA, UK, IRL, AU, NZ, CAN", "PRODID2:DAY2", "SURENESS ~ PRODID ~1",
                  "BBIP/BCALA"):
            self.assertFalse(textsplit._caps_line(s), s)
        for s in ("IMPLICIT FEEDBACK IN RETRIEVAL", "USER STUDY"):
            self.assertTrue(textsplit._caps_line(s), s)

    def test_prompt_lines_late_in_plain_text_are_not_markup(self):
        body = "\n".join(["Abstract", GENERIC_ABSTRACT, "1 Introduction", INTRO, "2 Methods", RELATED,
                          "3 Results", RESULTS, "4 Discussion", DISCUSSION, "References", "Doe 2020.",
                          "Appendix", "# train", "# dev", "### Category 0 Characteristics:", "Some prompt text.",
                          "### Category 1 Characteristics:", "More prompt text."])
        self.assertNotEqual(textsplit.detect_profile(body), "markup")        # source unknown: position guard
        roles = [s["role"] for s in textsplit.find_sections(body)]
        self.assertIn("results", roles)
        md = "# Title\n\nAbstract: a short draft abstract of the paper.\n\n## Introduction\n\nText.\n\n## Results\n\nMore.\n"
        self.assertEqual(textsplit.detect_profile(md), "markup")             # a draft's own headings

    def test_warnings_fire_on_a_broken_parse(self):
        text = "\n".join(["Some title", "SOME RUNNING HEAD", "1 Institute of Management", "Text " * 60,
                          "2 Booth School of Business", "Text " * 60, "3 Predicted rating", "Text " * 60,
                          "Discussion", "Words " * 20])
        secs = textsplit.find_sections(text, source="pdf")
        warns = textsplit.structure_warnings(text, secs)
        self.assertTrue(any("without a role" in w for w in warns), warns)
        self.assertTrue(any("intro" in w and "results" in w for w in warns), warns)

    def test_generic_captured_by_numbered_affiliations_falls_back(self):
        # numbered affiliation lines take the numbered slots; the real headings are unnumbered
        blocks = ["Paradox of Publicity", "1 Institute of Management and Organization",
                  "2 Booth School of Business", "Abstract", GENERIC_ABSTRACT, "INTRODUCTION", INTRO,
                  "METHOD", "We sampled 1,204 posts from the platform and the list.",
                  "RESULTS", RESULTS, "DISCUSSION", DISCUSSION, "REFERENCES", "Doe 2020."]
        pdf = self.tmp / "unnumbered.pdf"
        make_pdf(pdf, blocks)
        text = textsplit.read_any(pdf)
        roles = {s["role"] for s in textsplit.find_sections(text)}
        self.assertTrue({"intro", "data_method", "results", "discussion"} <= roles, roles)

    def test_cli_prints_structure_warnings(self):
        md = self.tmp / "nores.md"
        md.write_text("# Introduction\n\nText here.\n\n# Theory\n\nMore text.\n", encoding="utf-8")
        r = run("textsplit.py", md)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("WARNING: no section took the role results, discussion", r.stdout)


class TestLatexInputs(Base):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        t = cls.tmp
        (t / "sec parts").mkdir()
        (t / "chap").mkdir()
        (t / "main.tex").write_text(
            "\\documentclass{article}\n\\newcommand{\\secdir}{sections}\n\\begin{document}\n"
            "\\begin{abstract}\nA short abstract of the study.\n\\end{abstract}\n"
            "\\iffalse\nHIDDENTEXT should not count.\n\\fi\n"
            "\\section{Introduction}\nPrices were \\$5 and the effect $\\alpha$ was large.\n"
            "We counted posts\n\\# of posts per list, and more.\n\\todo{TODONOTE fix this}\n"
            "\\input{\"sec parts/extra\"}\n"
            "\\input{\\secdir/intro}\n"
            "\\input{sections/discussion}\n"
            "\\subimport{chap/}{one}\n"
            "\\subfile{chap/two}\n"
            "\\end{document}\n", encoding="utf-8")
        (t / "sec parts" / "extra.tex").write_text("QUOTEDNAME text in a spaced folder.\n", encoding="utf-8")
        (t / "chap" / "one.tex").write_text("SUBIMPORTED chapter. \\input{nested}\n", encoding="utf-8")
        (t / "chap" / "nested.tex").write_text("NESTEDREL file next to its includer.\n", encoding="utf-8")
        (t / "chap" / "two.tex").write_text(
            "\\documentclass[../main.tex]{subfiles}\n\\begin{document}\nSUBFILEBODY text.\n\\end{document}\n",
            encoding="utf-8")
        budget = t / "b.json"
        budget.write_text(json.dumps({"sections": {"intro": {"budget": 20}}, "total_words": 7000}), encoding="utf-8")
        cls.budget = budget

    def test_flatten_follows_every_input_form(self):
        missing: list = []
        flat = texclean.flatten(self.tmp / "main.tex", missing)
        for word in ("QUOTEDNAME", "SUBIMPORTED", "NESTEDREL", "SUBFILEBODY"):
            self.assertIn(word, flat)
        self.assertEqual(missing, ["\\secdir/intro", "sections/discussion"])
        self.assertEqual(flat.count("\\begin{document}"), 1)  # the subfile's preamble is dropped

    def test_clean_gaps(self):
        text = texclean.clean(texclean.flatten(self.tmp / "main.tex"))
        self.assertNotIn("HIDDENTEXT", text)
        self.assertNotIn("TODONOTE", text)
        self.assertIn("Prices were $5 and the effect was large.", text)
        self.assertIn("We counted posts # of posts per list", text)
        self.assertNotIn("of posts per list", [s["name"] for s in textsplit.find_sections(text)])

    def test_read_any_reports_missing_inputs(self):
        r = run("textsplit.py", self.tmp / "main.tex")
        self.assertIn("WARNING: input not found: \\secdir/intro", r.stderr)
        self.assertIn("WARNING: input not found: sections/discussion", r.stderr)
        self.assertIn("2 LaTeX input(s) not found", r.stdout)

    def test_section_lengths_warns_and_does_not_pass_the_total(self):
        r = run("section_lengths.py", self.tmp / "main.tex", "--budget", self.budget)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("input not found", r.stderr)
        self.assertIn("2 LaTeX input(s) not found", r.stdout)
        self.assertIn("UNDERCOUNT", r.stdout)
        self.assertNotIn("-> ok", r.stdout)

    def test_sentence_metrics_warns(self):
        r = run("sentence_metrics.py", "--in", self.tmp / "main.tex")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("WARNING: 2 LaTeX input(s) not found", r.stdout)

    def test_strip_macros_passes_through(self):
        md = self.tmp / "hl.tex"
        md.write_text("\\begin{document}\n\\section{Introduction}\nKept text here. \\note{NOTEMACRO drop me}\n"
                      "\\section{Results}\nMore kept text.\n\\end{document}\n", encoding="utf-8")
        r = run("section_lengths.py", md, "--strip-macros", "note")
        intro = next(ln for ln in r.stdout.splitlines() if ln.startswith("Introduction"))
        self.assertEqual(int(intro.split()[1]), 3)


# the venue-profile wording of each ceiling, as ICWSM's profile printed it on 2026-09-29
ICWSM_STRINGS = {
    "abstract_over40_max": ("1", 1.0),
    "body_over40_max": (".20", 0.20),
    "ird_over40_max": (".18 (Introduction, Results and Discussion pooled)", 0.18),
    "ird_over60_max": (".07 (same pool)", 0.07),
    "number_density_max": ("2.3 numbers per Results sentence (range 0.9\u20132.3)", 2.3),
    "five_number_share_max": (".16, about one Results sentence in six (range 3\u201316%, median about 6%)", 0.16),
}


def splitter_tokens() -> tuple[str, str]:
    """The name-and-version and the date of textsplit.SPLITTER_VERSION ("textsplit 1.2 (2026-09-29)"
    -> "textsplit 1.2", "2026-09-29"), the two tokens a profile's column heading carries."""
    m = re.match(r"^(.+?)\s*\((\d{4}-\d{2}-\d{2})\)$", textsplit.SPLITTER_VERSION)
    return (m.group(1), m.group(2)) if m else (textsplit.SPLITTER_VERSION, "")


def assert_profile_column_names_the_splitter(test: unittest.TestCase, profile_text: str) -> None:
    """The parameter table's first value column (the one the profile-reading tests copy from)
    is headed by the running splitter; a splitter bump without a whole re-measure of the
    profile fails here, loudly, instead of grading a draft against a stale column."""
    at = profile_text.find("## Venue-tunable parameters")
    test.assertGreater(at, -1, "no parameter-table section in the profile")
    header = next((ln for ln in profile_text[at:].splitlines() if ln.startswith("| Key")), None)
    test.assertIsNotNone(header, "no parameter-table header line after the section heading")
    cells = [c.strip() for c in header.strip().strip("|").split("|")]
    test.assertGreaterEqual(len(cells), 3, header)
    name, date = splitter_tokens()
    test.assertIn(name, cells[1], "first value column %r is not headed by the running splitter %s"
                  % (cells[1], textsplit.SPLITTER_VERSION))
    test.assertIn(date, cells[1], "first value column %r does not carry the splitter's date %s" % (cells[1], date))


class TestCeilings(Base):
    def test_profile_strings_parse_to_their_one_leading_number(self):
        import sentence_metrics as sm
        for key, (value, want) in ICWSM_STRINGS.items():   # the parenthetical range is prose
            self.assertAlmostEqual(sm._ceiling(value, key)[0], want, msg=key)
        self.assertAlmostEqual(sm._ceiling("20%", "body_over40_max")[0], 0.20)
        self.assertAlmostEqual(sm._ceiling("0.9-2.3", "number_density_max")[0], 2.3)
        self.assertAlmostEqual(sm._ceiling("3 to 25%", "five_number_share_max")[0], 0.25)
        self.assertEqual(sm._ceiling("descriptive only", "ird_over60_max"), (None, True))
        self.assertEqual(sm._ceiling(None, "ird_over60_max"), (None, True))

    def test_invalid_ceilings_raise_and_name_the_key(self):
        """The planted defects: a budget copied from the template with its placeholders, the
        profile's Sentence-ceilings bullets, a typo, a word count where the count belongs."""
        import sentence_metrics as sm
        bad = [
            ("<param>", "body_over40_max", "placeholder"),
            ("at most one sentence over 40 words", "abstract_over40_max", "open with its number"),
            ("at most .18 over 40 and .07 over 60", "ird_over60_max", "numbers"),
            ("at most one", "abstract_over40_max", "no number"),
            ("about 70", "number_density_max", "open with its number"),
            ("40", "abstract_over40_max", "count of sentences"),
            ("16", "five_number_share_max", "share between 0 and 1"),
            (True, "body_over40_max", "true/false"),
            ({"figure": 60}, "body_over40_max", "max"),
            (["a", "b"], "body_over40_max", "list"),
        ]
        for value, key, needle in bad:
            with self.subTest(value=value):
                with self.assertRaises(ValueError) as cm:
                    sm.parse_ceiling(value, key)
                self.assertIn(key, str(cm.exception))
                self.assertIn(needle, str(cm.exception))
        self.assertIs(sm._ceiling, sm.parse_ceiling)

    def test_ceiling_splitter_field_gates_the_comparison(self):
        md = self.tmp / "gate.md"
        md.write_text("# Introduction\n\nThe study measures ten things in two cities over three years.\n\n"
                      "# Results\n\nThe share rose from 12% to 31% across 1,204 posts in 5 waves of 60 titles.\n",
                      encoding="utf-8")
        cases = {"missing": {}, "v0": {"splitter": "splitter v0"}, "other": {"splitter": "textsplit 1.1 (2026-09-29)"}}
        for name, extra in cases.items():
            with self.subTest(name=name):
                b = self.tmp / ("gate-%s.json" % name)
                b.write_text(json.dumps({"ceilings": dict(extra, number_density_max=0.1,
                                                          five_number_share_max=".16")}), encoding="utf-8")
                out = self.tmp / ("gate-%s-out.json" % name)
                r = run("sentence_metrics.py", md, "--budget", b, "--json", out)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertIn("WARNING: the budget's ceilings were measured with", r.stdout)
                data = json.loads(out.read_text(encoding="utf-8"))
                self.assertFalse(data["comparable"])
                for c in data["checks"]:
                    self.assertTrue(c["status"].startswith("not comparable (ceiling splitter"), c)
                    self.assertIn("measured with %s" % textsplit.SPLITTER_VERSION, c["status"])
                    self.assertNotIn("OVER", c["status"])
        good = self.tmp / "gate-good.json"
        good.write_text(json.dumps({"ceilings": {"splitter": textsplit.SPLITTER_VERSION, "number_density_max": 0.1}}),
                        encoding="utf-8")
        out = self.tmp / "gate-good-out.json"
        r = run("sentence_metrics.py", md, "--budget", good, "--json", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("not comparable", r.stdout)
        self.assertEqual(json.loads(out.read_text(encoding="utf-8"))["checks"][0]["status"], "OVER")
        # an INVALID value stays INVALID (exit 2) whatever the splitter
        bad = self.tmp / "gate-bad.json"
        bad.write_text(json.dumps({"ceilings": {"splitter": "splitter v0", "body_over40_max": "<param>"}}), encoding="utf-8")
        r = run("sentence_metrics.py", md, "--budget", bad)
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("INVALID: body_over40_max", r.stdout)

    def test_profile_rows_are_valid_ceilings(self):
        import sentence_metrics as sm
        # a profile in the shape of shared/venue-profile-template.md, built in a temporary venues folder:
        # the test never reads the researcher's own venue profiles
        venues = self.tmp / "venues"
        venues.mkdir(exist_ok=True)
        prof = venues / "fixture.md"
        rows = ["| `%s` | %s | 8/8 |" % (k, v) for k, (v, _) in ICWSM_STRINGS.items()]
        prof.write_text("\n".join(["# Fixture venue profile", "", "## Venue-tunable parameters", "",
                                   "| Key | Value, %s | Source / count |" % textsplit.SPLITTER_VERSION, "|---|---|---|",
                                   *rows, ""]), encoding="utf-8")
        text = prof.read_text(encoding="utf-8")
        # the first value cell after each key is the running splitter's column, or this fails
        assert_profile_column_names_the_splitter(self, text)
        rows = dict(re.findall(r"^\|\s*`(\w+)`\s*\|\s*([^|]+?)\s*\|", text, re.M))
        for key in sm.BUDGET_KEYS:
            if key in rows:
                ceil, descriptive = sm._ceiling(rows[key], key)
                self.assertFalse(descriptive, key)
                if key in sm.SHARE_KEYS:
                    self.assertLessEqual(ceil, 1, key)

    def test_budget_with_profile_strings_can_fail(self):
        pdf = self.tmp / "aaai.pdf"
        make_pdf(pdf, aaai_blocks())
        budget = self.tmp / "icwsm-budget.json"
        budget.write_text(json.dumps({"ceilings": dict({k: v for k, (v, _) in ICWSM_STRINGS.items()},
                                                       splitter=textsplit.SPLITTER_VERSION)}), encoding="utf-8")
        out = self.tmp / "sm.json"
        r = run("sentence_metrics.py", pdf, "--budget", budget, "--json", out)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        status = {c["key"]: c["status"] for c in json.loads(out.read_text(encoding="utf-8"))["checks"]}
        self.assertEqual(status["five_number_share_max"], "OVER")   # 0.5 of Results sentences > .16
        self.assertEqual(status["number_density_max"], "OVER")
        # a budget copied from the budget-file template (budget-allocate-and-check.md), placeholders and all, is INVALID, not descriptive
        tmpl = self.tmp / "template-budget.json"
        tmpl.write_text(json.dumps({"ceilings": {"from": "venues/<venue>.md, YYYY-MM-DD", "abstract_over40_max": "<param>",
                                                 "body_over40_max": "<param>", "ird_over40_max": "<param>",
                                                 "ird_over60_max": "<param>", "five_number_share_max": "<param>"}}),
                        encoding="utf-8")
        r = run("sentence_metrics.py", pdf, "--budget", tmpl)
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertEqual(r.stdout.count("INVALID: "), 5)
        self.assertNotIn("descriptive", r.stdout.split("Against")[1])

    def test_invalid_share_and_null_ceilings(self):
        md = self.tmp / "m.md"
        md.write_text("# Introduction\n\nThe study measures ten things in two cities over three years.\n\n"
                      "# Results\n\nThe share rose from 12% to 31% across 1,204 posts in 5 waves of 60 titles.\n",
                      encoding="utf-8")
        bad = self.tmp / "bad.json"
        bad.write_text(json.dumps({"ceilings": {"five_number_share_max": "16"}}), encoding="utf-8")
        r = run("sentence_metrics.py", md, "--budget", bad)
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("INVALID", r.stdout)
        null = self.tmp / "null.json"
        null.write_text(json.dumps({"venue": "x", "ceilings": None, "sections": {}}), encoding="utf-8")
        out = self.tmp / "null-out.json"
        r = run("sentence_metrics.py", md, "--budget", null, "--json", out)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("descriptive only", r.stdout)
        self.assertEqual(json.loads(out.read_text(encoding="utf-8"))["mode"], "descriptive only")
        nokey = self.tmp / "nokey.json"
        nokey.write_text(json.dumps({"venue": "x", "sections": {}}), encoding="utf-8")
        r = run("sentence_metrics.py", md, "--budget", nokey)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("descriptive only", r.stdout)
        text_ceil = self.tmp / "textceil.json"
        text_ceil.write_text(json.dumps({"ceilings": "0 status terms"}), encoding="utf-8")
        r = run("sentence_metrics.py", md, "--budget", text_ceil)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("must be an object or null", r.stderr)

    def test_marks_give_the_abstract(self):
        md = self.tmp / "marked.txt"
        md.write_text("Title line\nThis abstract has more than four words in it.\nIntro\nIntro text of the paper here.\n",
                      encoding="utf-8")
        marks = self.tmp / "m.json"
        marks.write_text(json.dumps({"source": "manual", "marks": [[1, "abstract"], [3, "intro"], [5, "END"]]}),
                         encoding="utf-8")
        out = self.tmp / "marked.json"
        r = run("sentence_metrics.py", md, "--marks", marks, "--json", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(out.read_text(encoding="utf-8"))["sections"]["abstract"]["sentences"], 1)
        self.assertNotIn("supply --marks", r.stdout)


# the audit's reproductions of 2026-09-29: a statistics-dense Results paragraph, a hard-wrapped
# numeric line, table rows inside blank-line-less text
DENSE = ("Model A scored 0.42 (95% CI 0.38-0.46), Model B 0.31 (95% CI 0.27-0.35), Model C 0.28 (0.24-0.33) and "
         "Model D 0.19 (0.15-0.22), p < .001. Across all four, the head share was 61.2% (SD 4.1), 58.9% (SD 3.7), "
         "55.0% (SD 5.2) and 49.8% (SD 6.0).")
WRAPPED = ("The mean score was 0.42\n(95\\% CI 0.38--0.46), n = 1,204;\nthe median was 0.39, and 12.3\\% of items\n"
           "scored above 0.5 (SD 0.11, range 0.02 to 0.98).\n")
TABLE = "Model Precision Recall F1 Support\nGPT-4 0.42 0.38 0.46 1204 0.39\nLlama 3 0.31 0.27 0.35 1102 0.30\nMistral 0.28 0.24 0.33 998 0.27\n"
# the audit's W-02 paragraph (34 words, 21 numbers, alpha .33), a four-CI paragraph and the TC-02 sentence
W02 = ("The per-genre estimates are 0.08, 0.11, 0.14, 0.09, 0.12, 0.10 and 0.15, with SEs of 0.02, 0.03, 0.02, "
       "0.02, 0.03, 0.02 and 0.03, and N of 180, 210, 240, 170, 200, 220 and 190.")
CI4 = ("Model A scored 0.42 (95% CI 0.38-0.46), Model B 0.31 (95% CI 0.27-0.35), Model C 0.28 (95% CI 0.24-0.33) "
       "and Model D 0.19 (95% CI 0.15-0.22).")
TC02 = ("The mean score was 0.42 (95% CI 0.38-0.46), n = 1,204; the median was 0.39, and 12.3% of items scored "
        "above 0.5 (SD 0.11, range 0.02 to 0.98).")
# a block a hard-wrapped draft can produce: no line shows a sign of prose on its own
OPEN_BLOCK = ("Model A scored 0.42 (95% CI 0.38-0.46) and Model B 0.31 (0.27-0.35)\n"
              "Model C 0.28 (0.24-0.33) and Model D 0.19\n"
              "Model E 0.17 (0.15-0.22) and Model F 0.12.\n")
# the same with a clause-shaped first line: in plain text line 2 goes and the 19-word remainder
# (alphabetic share .44) must survive the alpha rule
PROTECT_BLOCK = ("Model A scored 0.42 (95% CI 0.38-0.46), above the 0.31 (0.27-0.35) of B\n"
                 "Model C 0.28 (0.24-0.33) and Model D 0.19\n"
                 "Model E 0.17 and F 0.12.\n")


class TestProse(Base):
    def test_number_dense_results_paragraph_is_kept_and_counted(self):
        d = textsplit.new_dropped()
        self.assertEqual(textsplit.prose(DENSE, d), DENSE)      # alpha .39, ends a sentence, 44 words: kept
        self.assertEqual((d["lines"], d["paragraphs"]), (0, 0))
        md = self.tmp / "numdense.md"
        md.write_text("# Introduction\n\nWe compare four models on one record of posts.\n\n# Results\n\n"
                      "The first finding is that the head of the list is stable across models.\n\n" + DENSE + "\n\n"
                      "The tail differs between the two records in most weeks.\n", encoding="utf-8")
        out = self.tmp / "numdense.json"
        r = run("sentence_metrics.py", md, "--json", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads(out.read_text(encoding="utf-8"))
        res = data["sections"]["results"]
        self.assertEqual(res["sentences"], 4)                    # two prose sentences + the two dense ones
        self.assertGreater(res["numbers_per_sentence"], 4)
        self.assertEqual(res["share_5plus_numbers"], 0.5)
        self.assertEqual(data["dropped"]["results"]["paragraphs"], 0)
        self.assertNotIn("results: prose filter dropped", r.stderr)

    def test_hard_wrapped_numeric_line_stays_inside_its_sentence(self):
        import sentence_metrics as sm
        tex = self.tmp / "wrapped.tex"
        tex.write_text("\\documentclass{article}\n\\begin{document}\n\\section{Results}\n" + WRAPPED +
                       "\n\\section{Discussion}\nWe cannot separate record quality from model familiarity.\n"
                       "\\end{document}\n", encoding="utf-8")
        text = textsplit.read_any(tex)
        d = textsplit.new_dropped()
        ss = sm.sentences_of(textsplit.sections_by_role(text)["results"], d)
        self.assertEqual(len(ss), 1)
        self.assertIn("n = 1,204; the median was 0.39", ss[0])
        self.assertGreaterEqual(sm.count_numbers(ss[0]), 10)     # every number of the wrapped sentence
        self.assertEqual(d["lines"], 0)
        out = self.tmp / "wrapped.json"
        r = run("sentence_metrics.py", tex, "--json", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        res = json.loads(out.read_text(encoding="utf-8"))["sections"]["results"]
        self.assertEqual(res["sentences"], 1)
        self.assertGreaterEqual(res["numbers_per_sentence"], 10)

    def test_table_rows_are_dropped_and_reported(self):
        md = self.tmp / "rows.md"
        md.write_text("# Introduction\n\nWe compare four models on one record of posts.\n\n"
                      "# Results\n\nThe first finding holds in every wave we measured across the ten years.\n\n"
                      + TABLE + "\nThe second finding holds too.\n", encoding="utf-8")
        d = textsplit.new_dropped()
        got = textsplit.prose(md.read_text(encoding="utf-8"), d)
        self.assertNotIn("0.42", got)
        self.assertIn("The second finding holds too.", got)
        self.assertGreaterEqual(d["lines"] + d["paragraphs"], 3)
        self.assertGreater(d["rules"]["table_line"], 0)
        out = self.tmp / "rows.json"
        r = run("sentence_metrics.py", md, "--json", out)
        data = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(data["sections"]["results"]["sentences"], 2)
        self.assertIn("NOTE: results: prose filter dropped", r.stderr)
        self.assertGreater(data["dropped"]["results"]["words"], 0)
        self.assertIn("prose filter dropped", textsplit.dropped_line(data["dropped"]["results"]))

    def test_table_inside_a_sentence_without_blank_lines(self):
        # a regression table interrupting a sentence in text that has no blank lines (a plain-text
        # layer): the coefficient and standard-error rows go, the sentence stays
        block = ("Although we asked participants to evaluate the explanations\n"
                 "Cognitive Affective Utilitarian UserIntent\nIntercept 4.959*** 5.030*** 5.172*** 4.849***\n"
                 "(0.088) (0.087) (0.084) (0.112)\n(0.102) (0.100) (0.097) (0.127)\n"
                 "rather than the recommended movies, interviews revealed that many users evaluated the two together.\n")
        d = textsplit.new_dropped()
        got = textsplit.prose(block, d)
        self.assertNotIn("4.959", got)
        self.assertNotIn("(0.088)", got)
        self.assertIn("interviews revealed", got)
        self.assertEqual(d["rules"]["table_line"], 3)
        # a long block that opens with a caption loses the caption sentence, not the prose after it
        glued = "Table 1: Summary of the two datasets. " + ("The prose after the caption goes on for a while. " * 30)
        d = textsplit.new_dropped()
        got = textsplit.prose(glued, d)
        self.assertNotIn("Table 1", got)
        self.assertGreater(textsplit.count_words(got), 200)
        self.assertEqual(d["rules"]["caption"], 1)

    def test_digit_may_open_a_sentence(self):
        self.assertEqual(textsplit.split_sentences(
            "They were shown (in a randomized order and masked). 44 sets of items followed. See Fig. 3 and Smith et al. "
            "2020, No. 5 and p. 12 here."),
            ["They were shown (in a randomized order and masked).", "44 sets of items followed.",
             "See Fig. 3 and Smith et al. 2020, No. 5 and p. 12 here."])

    def test_lone_number_before_the_title_is_not_a_heading(self):
        src = ("1\n\nA Study of Things\n\nAbstract\n\nA short abstract of the paper that has enough words to count.\n\n"
               "1 Introduction\n\nText here.\n\n2 Methods\n\nMore.\n\nReferences\n\nDoe 2020.\n")
        got = [(s["number"], s["name"], s["role"]) for s in textsplit.find_sections(src, source="text")]
        self.assertEqual(got, [(None, "Abstract", "abstract"), ("1", "Introduction", "intro"),
                               ("2", "Methods", "data_method"), (None, "References", "references")])
        # "3" above "Results" (a text layer's own layout) is still paired
        src2 = "Abstract\n\nA short abstract of the paper that has enough words.\n\n1 Introduction\n\nText.\n\n2\nResults\n\nFound.\n"
        self.assertIn(("2", "Results"), [(s["number"], s["name"]) for s in textsplit.find_sections(src2, source="text")])

    def test_soft_hyphens_are_removed(self):
        self.assertEqual(textsplit.soft_hyphens("sys\u00ad tems and infor\u00admation and sys\u00ad\ntems"),
                         "systems and information and systems")
        self.assertEqual(textsplit.count_words(textsplit.soft_hyphens("sys\u00ad tems")), 1)

    def test_readability_scan_counts_like_sentence_metrics(self):
        md = self.tmp / "rd.md"
        md.write_text("# Results\n\nThe first finding holds in every wave we measured across the ten years.\n\n"
                      + TABLE + "\nA lone label\n\nThe second finding holds in every wave as well, over the same ten years.\n",
                      encoding="utf-8")
        out = self.tmp / "rd"
        r = run("readability_scan.py", "--in", md, "--out", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        rep = (out / "scan_report.md").read_text(encoding="utf-8")
        self.assertIn("2 sentences", rep)                # the table rows and the label are not sentences
        self.assertIn("prose filter dropped", rep)
        self.assertIn("splitter: %s" % textsplit.SPLITTER_VERSION, rep)

    # -- second pass (2026-09-29): the verifier's wrap-width sweep and the rows it found
    def test_wrap_width_sweep_loses_no_words(self):
        # planted: under the first 1.2 line rule the H1 paragraph lost 13-44 words at 8 of the 26 widths
        # 50-100 (Emacs's fill-column 70 included), W-02 vanished whole at 58/60/86/88, the four-CI
        # paragraph at 14 widths and TC-02 at 50/52; the paragraph is now whole at every width, in a
        # markup draft (.md/.tex) and in plain text alike, and nothing is counted as dropped
        for src in ("md", "tex", "text", "pdf", None):
            for name, p in (("H1", DENSE), ("W02", W02), ("CI4", CI4), ("TC02", TC02)):
                full = textsplit.count_words(p)
                for w in range(50, 101, 2):
                    wrapped = "\n".join(textwrap.wrap(p, w))
                    d = textsplit.new_dropped()
                    got = textsplit.prose(textsplit.tagged(wrapped, src) if src else wrapped, d)
                    self.assertEqual(textsplit.count_words(got), full, "%s %s width %d: %s" % (src, name, w, d))
                    self.assertEqual(d["lines"] + d["paragraphs"], 0, "%s %s width %d: %s" % (src, name, w, d))
                    self.assertEqual(textsplit.split_sentences(got), textsplit.split_sentences(p))

    def test_open_sentence_rule_by_source(self):
        # planted: number-heavy lines that show no sign of prose on their own ("Model A scored 0.42 (95%
        # CI 0.38-0.46) and Model B 0.31 (0.27-0.35)" / "Model C 0.28 (0.24-0.33) and Model D 0.19") are
        # prose in a .tex/.md draft, where a table is never a line inside a paragraph; in plain text (a
        # PDF layer, where a table can follow a prose line) a line without a sign is dropped and counted,
        # never silently, and the paragraph it came from is kept, not lost to the alpha rule
        for src in ("tex", "md", "docx"):
            d = textsplit.new_dropped()
            self.assertEqual(textsplit.prose(textsplit.tagged(OPEN_BLOCK, src), d),
                             " ".join(OPEN_BLOCK.split("\n")).strip())
            self.assertEqual((d["lines"], d["paragraphs"]), (0, 0))
            d = textsplit.new_dropped()   # a run of bare numbers is a table row in a draft too
            self.assertNotIn("0.42 0.38", textsplit.prose(textsplit.tagged(TABLE, src), d))
            self.assertEqual(d["rules"]["table_line"], 3)
        d = textsplit.new_dropped()
        self.assertEqual(textsplit.prose(OPEN_BLOCK, d), "")        # plain text: no sign on any line
        self.assertEqual((d["lines"], d["rules"]["table_line"], d["words"]), (3, 3, 28))
        d = textsplit.new_dropped()
        got = textsplit.prose(PROTECT_BLOCK, d)                       # line 1 reads as a clause; line 2 goes
        self.assertNotIn("Model C", got)
        self.assertIn("F 0.12.", got)
        self.assertEqual((d["lines"], d["rules"]["table_line"], d["paragraphs"]), (1, 1, 0))
        # without the protection the 19-word remainder (alpha .44) would have gone to the alpha rule
        self.assertLess(textsplit._alpha_ratio(got), textsplit.PARA_ALPHA)
        self.assertLess(textsplit.count_words(got), textsplit.PARA_KEEP_WORDS)
        # the text read_any produces carries its source, and sections_by_role passes it on to every role
        tex = self.tmp / "open.tex"
        tex.write_text("\\documentclass{article}\n\\begin{document}\n\\section{Introduction}\nWe compare six models.\n"
                       "\\section{Results}\n" + OPEN_BLOCK.replace("%", "\\%") + "\\end{document}\n", encoding="utf-8")
        text = textsplit.read_any(tex)
        self.assertEqual(text.source, "tex")
        self.assertEqual(textsplit.sections_by_role(text)["results"].source, "tex")
        import sentence_metrics as sm
        d = textsplit.new_dropped()
        ss = sm.sentences_of(textsplit.sections_by_role(text)["results"], d)
        self.assertEqual(len(ss), 1)
        self.assertEqual(sm.count_numbers(ss[0]), 15)
        self.assertEqual(d["lines"], 0)
        # plain-text signs of an open sentence: an abbreviation, an operator, an open bracket, a
        # function word; a bracketed statistic is not one
        for prev in ("as Smith et al.", "n =", "(95% CI", "of the 1,204 posts across", "Model A scored"):
            self.assertTrue(textsplit._mid_sentence(prev), prev)
        for prev in ("Model B 0.31 (0.27-0.35)", "Human vs CAI", "The head share was 0.42.", ""):
            self.assertFalse(textsplit._mid_sentence(prev), prev)

    def test_number_only_rows_with_thousands_separators_are_dropped(self):
        # planted: mousavi2024 lines 427-432 ("NE 8,943" / "13.98 % 7,645 92.35 %") survived as a 49-digit
        # "sentence" because the thousands separator counted as a prose comma
        rows = "NE 8,943\n13.98 % 7,645 92.35 %\nL1 8,912\n11.74 % 7,804 87.03 %\nL2 8,959 10.36 % 7,952 89.96 %\n"
        d = textsplit.new_dropped()
        self.assertEqual(textsplit.prose(rows, d), "")
        self.assertEqual(d["rules"]["table_line"], 5)
        self.assertIsNone(textsplit._PROSE_COMMA.search("13.98 % 7,645 92.35 %"))
        self.assertIsNotNone(textsplit._PROSE_COMMA.search("0.08, 0.11, 0.14,"))
        self.assertIsNotNone(textsplit._PROSE_COMMA.search("1,204, 311 and 402"))
        # a wrapped list of numbers alone is still inside its sentence, and the number that closes the
        # sentence on its own line is its end ("... 220 and" / "190.")
        d = textsplit.new_dropped()
        got = textsplit.prose("with SEs of 0.02, 0.03, 0.02, 0.02, 0.03,\n0.02, 0.03, 0.02, 0.03, 0.02, 0.03, 0.02,\n"
                              "0.02 and 0.03, and N of 180, 210, 240, 170, 200, 220 and\n190.\n", d)
        self.assertIn("220 and 190.", got)
        self.assertEqual(d["lines"], 0)
        # a cell whose period sits inside a bracket does not close a sentence
        d = textsplit.new_dropped()
        self.assertNotIn("0.02", textsplit.prose("Human vs CAI\n0.02 (n.s.)\n", d))
        self.assertEqual(d["rules"]["table_line"], 1)

    def test_pipe_tables_are_table_lines(self):
        md = ("# Results\n\nThe first finding holds in every wave we measured across the ten years.\n\n"
              "| Model | P | R |\n|---|---|---|\n| GPT-4 | 0.42 | 0.38 |\n| Llama 3 | 0.31 | 0.27 |\n\n"
              "The second finding holds in every wave as well.\n")
        d = textsplit.new_dropped()
        got = textsplit.prose(textsplit.tagged(md, "md"), d)
        self.assertNotIn("0.42", got)
        self.assertNotIn("|", got)
        self.assertIn("The second finding", got)
        self.assertEqual(d["rules"]["table_line"], 4)

    def test_headings_are_not_counted_as_dropped(self):
        # planted: the textsplit CLI on a four-heading .md printed "dropped 3 line(s) and 5 paragraph(s)"
        # and readability_scan wrote "4 paragraph(s) ... (short 4)" for a draft with no dropped prose
        md = self.tmp / "heads.md"
        md.write_text("# Introduction\n\nWe compare four models on one record of posts today.\n\n## Data\n\n"
                      "### A subsection\n\n# Results\n\nThe first finding holds in every wave we measured.\n",
                      encoding="utf-8")
        d = textsplit.new_dropped()
        got = textsplit.prose(md.read_text(encoding="utf-8"), d)
        self.assertEqual((d["lines"], d["paragraphs"]), (0, 0))
        self.assertNotIn("Introduction", got)
        self.assertEqual(textsplit.paragraphs("\\section{Results}\nText here.\n"), ["Results", "Text here."])
        r = run("textsplit.py", md)
        self.assertNotIn("prose filter dropped", r.stdout)
        out = self.tmp / "heads"
        r = run("readability_scan.py", "--in", md, "--out", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        rep = (out / "scan_report.md").read_text(encoding="utf-8")
        self.assertIn("prose filter dropped nothing", rep)
        self.assertNotIn("prose filter dropped %d" % 1, rep)
        self.assertNotRegex(rep, r"prose filter dropped \d")


ELSEVIER = "\n".join([
    "Contents lists available at ScienceDirect", "International Journal of Human - Computer Studies",
    "A cross-domain study of a synthetic reading platform", "Anonymous Author a, b",
    "a Department of Computer Science, Some University", "H I G H L I G H T S",
    "\u2022 Prompt guidance shapes how readers engage with the platform's recommendations in every domain studied.",
    "\u2022 Readers explore novel items more in low-stakes domains, while high-stakes domains need more trust.",
    "\u2022 The platform improves usability and personalisation but needs more accurate and detailed information.",
    "A R T I C L E  I N F O", "Keywords:", "Posting platforms", "Recommendations", "A B S T R A C T",
    "Posting platforms allow users to express preferences and receive suggestions through natural language. We study",
    "how prompt guidance and the recommendation domain interact to shape the user experience with one hundred",
    "participants in a within-subject design. Results show that guidance improves explainability and ease of use.",
    "1 . Introduction", "Advanced conversational systems have reshaped how readers find posts.", "",
    "2 . Related work", "2.1 . Recommendation domains", "Prior work has measured platforms in several domains.",
    "3 . Experimental setup", "3.1 . Procedure", "We recruited one hundred participants.",
    "4 This evaluation was subjective and mainly", "assessed the following questions:",
    "4 . Results: dialogue behavior", "The share of late trips rose from 12.5% to 31.2% across 1,204 sessions.",
    "5 . Discussion and practical implications", "The comparison did not find a gap in the published list.",
    "6 . Limitations", "6.1 . Internal validity", "The sample covers three cities.",
    "7 . Conclusion", "The two records agree on the head and differ on the tail.",
    "CRediT authorship contribution statement", "Anonymous: Conceptualization, Writing.",
    "Declaration of competing interest", "The authors declare no competing interests.",
    "Data availability", "The data are available on request.", "References",
    "Doe, J., 2020. A study of lists. Journal of Tests 1, 3-4.", ""])


class TestElsevierLayout(Base):
    def test_spaced_capitals_dotted_numbers_and_back_matter(self):
        secs = textsplit.find_sections(ELSEVIER, source="pdf")
        roles = {s["name"]: s["role"] for s in secs}
        self.assertEqual(roles["Introduction"], "intro")
        self.assertEqual(roles["Discussion and practical implications"], "discussion")
        self.assertEqual(roles["Conclusion"], "conclusion")
        self.assertEqual(roles["Results: dialogue behavior"], "results")
        self.assertEqual(roles["Limitations"], "limitations")
        self.assertEqual(roles["Experimental setup"], "data_method")
        self.assertEqual(roles["HIGHLIGHTS"], "front")
        self.assertEqual(roles["ARTICLE INFO"], "front")
        self.assertEqual(roles["ABSTRACT"], "abstract")
        self.assertEqual(roles["Data availability"], "acknowledgments")       # not data_method
        self.assertEqual(roles["Declaration of competing interest"], "acknowledgments")
        self.assertNotIn("This evaluation was subjective and mainly", roles)  # the footnote is not section 4
        self.assertEqual([s["number"] for s in secs if s["level"] == 1 and s["number"]],
                         ["1", "2", "3", "4", "5", "6", "7"])
        ab = textsplit.abstract(ELSEVIER, source="pdf")
        self.assertTrue(ab.startswith("Posting platforms allow users"), ab)
        self.assertNotIn("\u2022", ab)
        self.assertNotIn("Keywords", ab)
        self.assertEqual(textsplit.structure_warnings(ELSEVIER, secs), [])
        by_role = textsplit.sections_by_role(ELSEVIER, secs)
        self.assertNotIn("available on request", by_role.get("data_method", ""))
        self.assertIn("one hundred participants", by_role["data_method"])

    def test_highlights_without_an_abstract_heading_warn(self):
        text = ELSEVIER.replace("A B S T R A C T\n", "")
        secs = textsplit.find_sections(text, source="pdf")
        self.assertFalse(any(s["role"] == "abstract" for s in secs))
        warns = textsplit.structure_warnings(text, secs)
        self.assertTrue(any("Highlights block" in w for w in warns), warns)
        ab = textsplit.abstract(text, source="pdf")
        self.assertTrue(ab is None or not ab.startswith("\u2022"), ab)   # bullets are never the abstract
        r = run("textsplit.py", self._write(text))
        self.assertIn("WARNING: no Abstract heading; a Highlights block is present", r.stdout)

    def _write(self, text) -> Path:
        p = self.tmp / "elsevier.txt"
        p.write_text(text, encoding="utf-8")
        return p


class TestSectionMap(Base):
    def test_map_keeps_subsection_inheritance(self):
        md = self.tmp / "disc.md"
        md.write_text("# Introduction\n\nOne two three four five.\n\n# Discussion\n\n" + "word " * 10 +
                      "\n\n## Design Implications\n\n" + "word " * 12 + "\n\n## Model Limitations\n\n" + "word " * 8 +
                      "\n", encoding="utf-8")
        budget = self.tmp / "disc-budget.json"
        budget.write_text(json.dumps({"sections": {"discussion": {"budget": 22}, "limitations": {"budget": 8},
                                                   "data_method": {"budget": 10}}}), encoding="utf-8")
        for extra in ([], ["--map", "Introduction=intro"]):
            r = run("section_lengths.py", md, "--budget", budget, *extra)
            self.assertEqual(r.returncode, 0, r.stderr)
            rows = {ln.split()[0]: ln for ln in r.stdout.splitlines() if ln.startswith("  ")}
            self.assertIn("actual     22", rows["discussion"], (extra, r.stdout))
            self.assertIn("actual      8", rows["limitations"], (extra, r.stdout))
            self.assertIn("MISSING", rows["data_method"], (extra, r.stdout))

    def test_mapped_parent_passes_its_role_on(self):
        md = self.tmp / "refl.md"
        md.write_text("# Reflections\n\n" + "word " * 5 + "\n\n## What designers can do\n\n" + "word " * 7 + "\n",
                      encoding="utf-8")
        budget = self.tmp / "refl-budget.json"
        budget.write_text(json.dumps({"sections": {"discussion": {"budget": 12}}}), encoding="utf-8")
        r = run("section_lengths.py", md, "--budget", budget, "--map", "Reflections=discussion")
        self.assertIn("actual     12", r.stdout)



def make_docx_xml(path: Path, document_xml: str, rels: str | None = None) -> None:
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("[Content_Types].xml", DOCX_TYPES)
        z.writestr("_rels/.rels", DOCX_RELS)
        z.writestr("word/document.xml", document_xml)
        if rels:
            z.writestr("word/_rels/document.xml.rels", rels)


class TestSubmissionGaps(Base):
    def test_git_folder_is_listed_as_skipped(self):
        folder = self.tmp / "pkg-git"
        (folder / ".git").mkdir(parents=True)
        (folder / ".git" / "config").write_text("[user]\n  name = Jane Roe\n[remote]\n  url = https://github.com/jroe/x\n",
                                                encoding="utf-8")
        (folder / "README.md").write_text("Run make.\n", encoding="utf-8")
        r = run("scan_submission.py", folder, "--authors", "Roe")
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("SKIPPED", r.stdout)
        self.assertIn(".git", r.stdout)
        self.assertFalse(any(ln.startswith("CLEAN:") for ln in r.stdout.splitlines()), r.stdout)

    def test_name_split_across_runs_and_hyperlink_target(self):
        doc = ('<?xml version="1.0" encoding="UTF-8"?><w:document %s><w:body>'
               '<w:p><w:r><w:t xml:space="preserve">Jane Ro</w:t></w:r><w:r><w:rPr><w:b/></w:rPr>'
               '<w:t xml:space="preserve">e, University</w:t></w:r></w:p>'
               '<w:p><w:r><w:t>Code is available.</w:t></w:r></w:p></w:body></w:document>' % W)
        rels = ('<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId9" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink" '
                'Target="https://github.com/jroe/code" TargetMode="External"/></Relationships>')
        docx = self.tmp / "split.docx"
        make_docx_xml(docx, doc, rels)
        r = run("scan_submission.py", docx, "--authors", "Roe")
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("[author name]", r.stdout)
        self.assertIn("github.com/jroe", r.stdout)

    def test_empty_folder_is_not_clean(self):
        folder = self.tmp / "empty-pkg"
        folder.mkdir()
        r = run("scan_submission.py", folder, "--authors", "Roe")
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("nothing scanned", r.stdout)

    def test_deeply_nested_archive_is_unscanned(self):
        blob = b"author Roe\n"
        name = "note.txt"
        for level in range(7):
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w") as z:
                z.writestr(name, blob)
            blob, name = buf.getvalue(), "level%d.zip" % level
        deep = self.tmp / "deep.zip"
        deep.write_bytes(blob)
        r = run("scan_submission.py", deep, "--authors", "Roe")
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("nested more than", r.stdout)


class TestDiscScreenGaps(Base):
    def test_missing_marker_entry_and_prose_threshold(self):
        md = self.tmp / "d2.md"
        md.write_text("# Discussion\n\n" + DISCUSSION + "\n\n# Conclusion\n\nDone here now for good.\n", encoding="utf-8")
        markers = self.tmp / "mk.json"
        markers.write_text(json.dumps({"source": "manual", "documents": {"other-paper": {
            "discussion": {"start": "x", "end": None}}}}), encoding="utf-8")
        budget = self.tmp / "prose.json"
        budget.write_text(json.dumps({"discussion_screen": "0 status terms; negation markers 1.38 or fewer"}),
                          encoding="utf-8")
        out = self.tmp / "d2.json"
        r = run("disc_screen.py", md, "--markers", markers, "--budget", budget, "--json", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("has no entry in the markers file", r.stdout)
        self.assertIn("descriptive only", r.stdout)
        data = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(data["parts_source"]["d2.md"], "headings")
        self.assertIsNotNone(data["results"]["d2.md"]["discussion"])

    def test_nested_discussion_screen_is_descriptive_and_says_so(self):
        """Planted 2026-09-29: a budget whose discussion_screen object sits inside "ceilings"
        (beside the sentence ceilings) never screens, because disc_screen.py --budget reads
        the top-level key only; the run must say so, not pass silently. The same object at
        the top level, a sibling of ceilings, screens."""
        md = self.tmp / "d3.md"
        md.write_text("# Results\n\nWe found 3 effects.\n\n# Discussion\n\n" + DISCUSSION +
                      "\n\n# Conclusion\n\nDone here now for good.\n", encoding="utf-8")
        th = {"status_max": 0, "neg_per100_max": 1.4, "hedge_per100_min": 0.5}
        nested = self.tmp / "nested.json"
        nested.write_text(json.dumps({"ceilings": {"splitter": textsplit.SPLITTER_VERSION, "discussion_screen": th}}),
                          encoding="utf-8")
        out = self.tmp / "nested-out.json"
        r = run("disc_screen.py", md, "--budget", nested, "--json", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("No screen thresholds (budget discussion_screen): descriptive only.", r.stdout)
        self.assertNotIn("SCREEN", r.stdout)
        data = json.loads(out.read_text(encoding="utf-8"))
        self.assertIsNone(data["thresholds"])
        self.assertEqual(data["results"]["d3.md"]["discussion"]["screen"], "")
        top = self.tmp / "top.json"
        top.write_text(json.dumps({"ceilings": {"splitter": textsplit.SPLITTER_VERSION}, "discussion_screen": th}),
                       encoding="utf-8")
        r2 = run("disc_screen.py", md, "--budget", top, "--json", out)
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertNotIn("No screen thresholds", r2.stdout)
        data2 = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(data2["thresholds"], th)
        self.assertEqual(data2["results"]["d3.md"]["discussion"]["screen"], "SCREEN (status terms)")


if __name__ == "__main__":
    unittest.main(verbosity=2)
