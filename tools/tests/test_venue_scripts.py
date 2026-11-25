#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Tests for the venue-review scripts (calib_measure, own_text, verify_quotes, digest_result).

Every fixture is generated into a temporary folder; nothing is written into the kit. The
fixture prose is about a fictional city bus network.
Run:  python tools/tests/test_venue_scripts.py        (or python -m unittest from tools/tests)
Needs pymupdf (tools/requirements.txt); the git-ref test is skipped when git is missing.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
KIT = Path(__file__).resolve().parents[2]
VR = KIT / "research-sop" / "scripts"
WR = KIT / "research-sop" / "scripts"
for p in (VR, WR):
    sys.path.insert(0, str(p))

import textsplit  # noqa: E402

ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
DRIVE = "Q" + ":"   # built at run time, so no drive-letter path sits in this file


def run(script: str, *args, cwd=None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(VR / script), *map(str, args)], capture_output=True,
                          text=True, encoding="utf-8", env=ENV, cwd=cwd)


# ------------------------------------------------------------------ PDF fixtures
W, H = 612.0, 792.0
FS = 9.0
LEAD = FS * 1.3
TOP, BOTTOM = 72.0, 690.0


class Flow:
    """Places text line by line into one or two columns and records where each item ends."""

    def __init__(self, two_col: bool = True, running_head: str | None = None):
        import pymupdf
        self.doc = pymupdf.open()
        self.cols = [(54.0, 300.0), (312.0, 558.0)] if two_col else [(72.0, 540.0)]
        self.head = running_head
        self.pno = 0
        self.log: dict[str, tuple] = {}
        self.new_page()

    def _furniture(self):
        # written after the page's text, as typesetters usually emit it
        self.page.insert_text((W / 2, H * 0.955), str(self.pno), fontsize=8)          # footer band
        if self.head:
            self.page.insert_text((72, H * 0.035), self.head, fontsize=7)               # header band

    def new_page(self):
        if self.pno:
            self._furniture()
        self.page = self.doc.new_page(width=W, height=H)
        self.pno += 1
        self.col, self.y = 0, TOP

    def next_col(self):
        if self.col + 1 < len(self.cols):
            self.col, self.y = self.col + 1, TOP
        else:
            self.new_page()

    def add(self, text: str, bold: bool = False, label: str | None = None, size: float = FS, gap: float = 1.6):
        x0, x1 = self.cols[self.col]
        lines = textwrap.wrap(text, int((x1 - x0) / (size * 0.52))) or [text]
        if self.y + len(lines) * LEAD > BOTTOM:
            self.next_col()
            x0, x1 = self.cols[self.col]
        for ln in lines:
            self.y += LEAD
            self.page.insert_text((x0, self.y), ln, fontsize=size, fontname="hebo" if bold else "helv")
        if label:
            self.log[label] = (self.pno, "L" if self.col == 0 and len(self.cols) == 2 else
                               ("R" if len(self.cols) == 2 else "full"), (self.y + 0.3 * size) / H)
        self.y += gap * size

    def save(self, path: Path):
        self._furniture()
        self.doc.save(str(path))
        self.doc.close()


ABSTRACT = ("We compare automatic passenger counts with the published timetable of a city bus network. The "
            "share of late trips rose from 12.5% to 31.2% over ten years. The two sources agree on the busiest "
            "routes. They differ on the night routes, which the timetable lists but rarely serves.")
INTRO = ("City buses carry most trips in many mid-sized towns. We study how passenger counts on a synthetic "
         "network compare with its published timetable over ten years.")
RELATED = ("Prior work has measured ridership with automatic counters in several cities. Few studies compare "
           "counts with a timetable, and none does so for night routes.")
RESULTS = ("The share of late trips rose from 12.5% to 31.2% (95% CI 28.1 to 34.0) across 1,204 trips, with 204, "
           "311, 402, 517 and 612 trips in the five yearly waves, as Table 1 shows. Counter-7 and Counter-7 "
           "agreed with the drivers' logs on 48 of the 60 routes.")
DISCUSSION = ("The comparison did not find a gap in the published timetable. The result suggests that the two "
              "sources agree on the busiest routes, not on the night routes.")
FIG1 = "Figure 1: Share of late trips per yearly wave, with the published timetable shown for comparison."
TAB1 = "Table 1: Trips per wave and share of late trips."
REFS = ["Doe, J. 2020. A study of timetables. Journal of Tests 1(2): 3-4.",
        "Roe, R. 2021. Passenger counts and their riders. In Proceedings of Tests, 10-20.",
        "Poe, E. 2019. Timetables over ten years. Review of Tests 4: 1-9.",
        "Moe, M. 2022. Counting the night routes of a network. Tests Quarterly 7(1): 44-60.",
        "Zoe, Z. 2023. A second study of counts and timetables. Journal of Tests 3(1): 5-9."]


def aaai_pdf(path: Path, n_refs: int = 5, checklist_break: str = "page") -> dict:
    f = Flow(two_col=True)
    f.add("A Synthetic Study of Bus Ridership", bold=True, size=12)
    f.add("Abstract", bold=True)
    f.add(ABSTRACT)
    f.add("Copyright \u00a9 2026, Association for the Advancement of Artificial Intelligence (www.aaai.org). "
          "All rights reserved.", size=7)
    f.add("1 Introduction", bold=True)
    f.add(INTRO)
    f.add("2 Related Work", bold=True)
    f.add(RELATED)
    f.add("3 Results", bold=True)
    f.add(RESULTS)
    f.add(FIG1, label="fig1")
    f.add(TAB1, label="tab1")
    f.add(RESULTS)
    f.add("4 Discussion", bold=True)
    f.add(DISCUSSION)
    f.next_col()
    f.add("References", bold=True, label="refs_head")
    for i in range(n_refs):
        f.add(REFS[i % len(REFS)], label="ref_last", gap=0.6)
    if checklist_break == "page":
        f.new_page()
    else:
        f.next_col()
    f.add("Paper Checklist", bold=True, label="checklist")
    f.add("1. For most authors... (a) Would answering this research question advance science? Yes.")
    f.add("Appendix", bold=True)
    f.add("Figure 2: An appendix figure caption that must not count as a main-text exhibit.")
    f.save(path)
    return f.log


def acm_pdf(path: Path) -> dict:
    f = Flow(two_col=False, running_head="CHI '27, Somewhere, Nowhere   Anonymous et al.")
    f.add("Riding Together: A Synthetic Interview Study", bold=True, size=12)
    f.add("ABSTRACT", bold=True)
    f.add(ABSTRACT)
    f.add("CCS CONCEPTS", bold=True)
    f.add("\u2022 Human-centered computing \u2192 Empirical studies in HCI.")
    f.add("KEYWORDS", bold=True)
    f.add("interviews, transit, buses")
    f.add("ACM Reference Format:", bold=True)
    f.add("Anonymous Author(s). 2027. Riding Together. In Proceedings of the CHI Conference.")
    f.add("1 INTRODUCTION", bold=True)
    f.add(INTRO)
    f.add("2 RELATED WORK", bold=True)
    f.add(RELATED)
    f.add("3 FINDINGS", bold=True)
    f.add(RESULTS)
    f.add(TAB1, label="tab1")
    f.add("4 DISCUSSION", bold=True)
    f.add(DISCUSSION)
    f.add("REFERENCES", bold=True, label="refs_head")
    for r in REFS:
        f.add(r, label="ref_last", gap=0.6)
    f.add("A APPENDIX", bold=True, label="appendix")
    f.add("Table 2: An appendix table caption.")
    f.save(path)
    return f.log


def plain_pdf(path: Path) -> None:
    f = Flow(two_col=False)
    for _ in range(4):
        f.add(INTRO)
    f.save(path)


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="venue-scripts-"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def measure(self, *args, cwd=None) -> tuple[subprocess.CompletedProcess, dict]:
        out = self.tmp / ("m%d.json" % len(list(self.tmp.glob("m*.json"))))
        r = run("calib_measure.py", *args, "--out", out, cwd=cwd)
        data = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
        return r, data

    @staticmethod
    def doc(data: dict, key: str) -> dict:
        return next(d for d in data["documents"] if d["key"] == key)


# ------------------------------------------------------------------ calib_measure
class TestCalibMeasureAAAI(Base):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.pdf = cls.tmp / "aaai.pdf"
        cls.log = aaai_pdf(cls.pdf, n_refs=26)   # the list runs into the right column
        cls.pdf_l = cls.tmp / "aaai_left.pdf"
        cls.log_l = aaai_pdf(cls.pdf_l, n_refs=3, checklist_break="col")

    def test_text_measures(self):
        r, data = self.measure("--pdf", "p1=%s" % self.pdf)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        d = self.doc(data, "p1")
        self.assertEqual(d["profile_used"], "aaai")
        self.assertEqual(d["abstract"]["words"], textsplit.count_words(ABSTRACT))
        self.assertEqual(d["abstract"]["sentences"], 4)
        self.assertTrue(all(d["found"][k] for k in ("abstract", "body", "intro", "results", "discussion",
                                                    "references")))
        self.assertIn("results", d["sections"])
        self.assertGreater(d["results"]["numbers_per_sentence"], 3)
        self.assertGreater(d["ird"]["sentences"], 0)
        self.assertEqual(data["tool"].split()[0], "calib_measure")
        self.assertEqual(data["splitter"], textsplit.SPLITTER_VERSION)
        self.assertIn("abstract %d words" % textsplit.count_words(ABSTRACT), d["metrics_line"])
        self.assertGreaterEqual(d["coverage"], 0.85)
        self.assertIn("body", d["dropped"])                     # the prose() drop record per role
        self.assertIn("results", d["dropped"])
        self.assertGreater(d["dropped"]["body"]["lines"] + d["dropped"]["body"]["paragraphs"], 0)  # the copyright line
        self.assertIn("NOTE p1:", r.stderr)

    def test_mask_lowers_number_count(self):
        _, plain = self.measure("--pdf", "p1=%s" % self.pdf)
        _, masked = self.measure("--pdf", "p1=%s" % self.pdf, "--mask", "Counter-7")
        self.assertLess(self.doc(masked, "p1")["results"]["numbers_per_sentence"],
                        self.doc(plain, "p1")["results"]["numbers_per_sentence"])

    def test_references_end_right_column_next_page_checklist(self):
        _, data = self.measure("--pdf", "p1=%s" % self.pdf)
        ref = self.doc(data, "p1")["refs"]
        page, col, bottom = self.log["ref_last"]
        self.assertEqual(col, "R")
        self.assertEqual((ref["end_page"], ref["column"]), (page, "R"))
        self.assertAlmostEqual(ref["bottom"], bottom, delta=0.02)
        self.assertEqual(ref["heading_page"], self.log["refs_head"][0])
        self.assertLess(self.log["checklist"][0], page + 2)
        self.assertGreater(self.log["checklist"][0], page)
        self.assertEqual(ref["post_reference_heading"]["text"], "Paper Checklist")
        # the page number in the footer band is not a reference line
        self.assertTrue(all(v < 0.93 for v in ref["column_bottoms"].values()))

    def test_references_end_left_column_when_checklist_opens_the_right(self):
        _, data = self.measure("--pdf", "p1=%s" % self.pdf_l)
        ref = self.doc(data, "p1")["refs"]
        page, col, bottom = self.log_l["ref_last"]
        self.assertEqual(col, "L")
        self.assertEqual((ref["end_page"], ref["column"]), (page, "L"))
        self.assertAlmostEqual(ref["bottom"], bottom, delta=0.02)

    def test_captions_and_exhibits(self):
        _, data = self.measure("--pdf", "p1=%s" % self.pdf)
        d = self.doc(data, "p1")
        self.assertEqual(d["exhibits"], dict(main_figures=1, main_tables=1, all_figures=2, all_tables=1))
        self.assertEqual(d["captions"]["figure"]["words"], [textsplit.count_words(FIG1)])
        self.assertEqual(d["captions"]["table"]["words"], [textsplit.count_words(TAB1)])

    def test_dump_text_and_results_ranges(self):
        dump = self.tmp / "dump"
        r, data = self.measure("--pdf", "p1=%s" % self.pdf, "--dump-text", dump)
        text = (dump / "p1.txt").read_text(encoding="utf-8")
        lines = text.split("\n")
        at = next(i for i, ln in enumerate(lines) if ln.startswith("The share of late trips rose")) + 1
        ranges = self.tmp / "ranges.json"
        ranges.write_text(json.dumps({"p1": [[at, at + 3]]}), encoding="utf-8")
        _, data2 = self.measure("--pdf", "p1=%s" % self.pdf, "--results-ranges", ranges)
        res = self.doc(data2, "p1")["results"]
        self.assertEqual(res["source"], "manual ranges")
        self.assertGreaterEqual(res["sentences"], 1)
        bad = self.tmp / "bad_ranges.json"
        bad.write_text(json.dumps({"p1": [[1, 99999]]}), encoding="utf-8")
        r3, _ = self.measure("--pdf", "p1=%s" % self.pdf, "--results-ranges", bad)
        self.assertEqual(r3.returncode, 2)
        self.assertIn("outside", r3.stderr)


class TestCalibMeasureACM(Base):
    def test_acm_single_column(self):
        pdf = self.tmp / "acm.pdf"
        log = acm_pdf(pdf)
        r, data = self.measure("--pdf", "c1=%s" % pdf)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        d = self.doc(data, "c1")
        self.assertEqual(d["profile_used"], "acm")
        self.assertFalse(d["two_column"])
        self.assertEqual(d["abstract"]["words"], textsplit.count_words(ABSTRACT))
        self.assertTrue(d["found"]["results"] and d["found"]["discussion"])
        ref = d["refs"]
        page, col, bottom = log["ref_last"]
        self.assertEqual((ref["end_page"], ref["column"]), (page, "full"))
        self.assertAlmostEqual(ref["bottom"], bottom, delta=0.02)
        self.assertEqual(ref["post_reference_heading"]["text"], "A APPENDIX")
        self.assertEqual(d["exhibits"]["main_tables"], 1)
        self.assertEqual(d["exhibits"]["all_tables"], 2)

    def test_template_flag_is_recorded(self):
        pdf = self.tmp / "acm2.pdf"
        acm_pdf(pdf)
        _, data = self.measure("--pdf", "c1=%s" % pdf, "--template", "acm")
        self.assertEqual(self.doc(data, "c1")["template"], "acm")
        self.assertEqual(data["args"]["template"], "acm")


OWN_TEXT = """\
# Abstract

%s

# 1 Introduction

%s

# 3 Results

%s

# 4 Discussion

%s

# Appendix: figure and table captions

Figure 1: A caption of exactly nine words for this test.

Figure 2 (appendix): An appendix caption.
"""


class TestCalibMeasureInputs(Base):
    def test_missing_boundaries_fail_loudly(self):
        pdf = self.tmp / "plain.pdf"
        plain_pdf(pdf)
        r, data = self.measure("--pdf", "x=%s" % pdf)
        self.assertEqual(r.returncode, 1)
        self.assertIn("!!!", r.stdout)
        self.assertIn("!!!", r.stderr)
        d = self.doc(data, "x")
        self.assertIsNone(d["abstract"])
        self.assertTrue(d["essential_missing"])
        self.assertTrue(any("References heading not found" in w for w in d["warnings"]))

    def test_manifest_forms_and_relative_paths(self):
        sub = self.tmp / "proj"
        (sub / "Reference").mkdir(parents=True, exist_ok=True)
        aaai_pdf(sub / "Reference" / "a.pdf")
        m1 = sub / "set.json"
        m1.write_text(json.dumps({"_comment": "x", "a": {"pdf": "Reference/a.pdf", "note": "n1",
                                                         "excluded_axes": ["topic"]}}), encoding="utf-8")
        r, data = self.measure("--manifest", m1, cwd=self.tmp)   # resolves against the manifest's folder
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        d = self.doc(data, "a")
        self.assertEqual((d["note"], d["excluded_axes"]), ("n1", ["topic"]))
        self.assertTrue(d["pdf_sha256"])
        m2 = sub / "list.json"
        m2.write_text(json.dumps([{"key": "a", "pdf": "Reference/a.pdf"}]), encoding="utf-8")
        self.assertEqual(self.measure("--manifest", m2, cwd=sub)[0].returncode, 0)
        m3 = sub / "args.json"
        m3.write_text(json.dumps({"papers": [{"key": "a", "pdf": "Reference/a.pdf"}], "own": []}),
                      encoding="utf-8")
        _, d3 = self.measure("--manifest", m3, cwd=sub)
        self.assertEqual([x["key"] for x in d3["documents"]], ["a"])
        self.assertIn("abstract.words", d3["summary"])

    def test_example_manifest_is_valid_json(self):
        data = json.loads((VR / "set.example.json").read_text(encoding="utf-8"))
        self.assertTrue(all("pdf" in v for k, v in data.items() if not k.startswith("_")))

    def test_unreadable_file_is_exit_2(self):
        r = run("calib_measure.py", "--pdf", "x=%s" % (self.tmp / "missing.pdf"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("file not found", r.stderr)

    def test_bad_input_files_are_exit_2_without_traceback(self):
        txt = self.tmp / "own_bad.txt"
        txt.write_text(OWN_TEXT % (ABSTRACT, INTRO, RESULTS, DISCUSSION), encoding="utf-8")
        broken = self.tmp / "broken.json"
        broken.write_text("{not json", encoding="utf-8")
        shape = self.tmp / "shape.json"
        shape.write_text(json.dumps({"d": [1, 2]}), encoding="utf-8")
        cases = [
            ("--manifest", self.tmp / "no_such_manifest.json"),
            ("--manifest", broken),
            ("--results-ranges", broken),
            ("--results-ranges", shape),
            ("--budget", broken),
            ("--mask", "Counter-(7"),
        ]
        for flag, val in cases:
            with self.subTest(flag=flag, value=str(val)):
                args = ["--own", "d=%s" % txt, flag, val] if flag != "--manifest" else [flag, val]
                r = run("calib_measure.py", *args)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("ERROR:", r.stderr)
                self.assertNotIn("Traceback", r.stderr)
        # the budget file is read before anything is measured or printed
        r = run("calib_measure.py", "--own", "d=%s" % txt, "--budget", broken)
        self.assertEqual(r.stdout.strip(), "")

    def test_marks_text_budget_and_captions_section(self):
        txt = self.tmp / "own.txt"
        txt.write_text(OWN_TEXT % (ABSTRACT, INTRO, RESULTS, DISCUSSION), encoding="utf-8")
        budget = self.tmp / "budget.json"
        ceilings = {"abstract_words": 30, "body_over40_max": 0.9, "caption_words_max": {"figure": 5, "table": 100},
                    "number_density_max": "descriptive only"}
        budget.write_text(json.dumps({"ceilings": dict(ceilings, splitter=textsplit.SPLITTER_VERSION)}),
                          encoding="utf-8")
        r, data = self.measure("--own", "d=%s" % txt, "--budget", budget)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        d = self.doc(data, "d")
        self.assertTrue(d["own"])
        self.assertEqual(d["exhibits"], dict(main_figures=1, main_tables=0, all_figures=2, all_tables=0))
        self.assertEqual(d["captions"]["figure"]["words"], [textsplit.count_words(
            "A caption of exactly nine words for this test.")])
        st = {c["key"]: c["status"] for c in data["checks"]["d"]}
        self.assertEqual(st["abstract_words"], "OVER")
        self.assertEqual(st["body_over40_max"], "ok")
        self.assertEqual(st["caption_words_max.figure"], "OVER")
        self.assertEqual(st["caption_words_max.table"], "not found")
        self.assertEqual(st["number_density_max"], "descriptive")
        self.assertEqual(data["summary"], {})  # own drafts are not in the calibration summary
        self.assertTrue(data["comparable"])
        # the same ceilings without a splitter field, or with another splitter's, grade nothing
        for name, extra in (("nosplit", {}), ("v0", {"splitter": "splitter v0"})):
            with self.subTest(name=name):
                b2 = self.tmp / ("budget-%s.json" % name)
                b2.write_text(json.dumps({"ceilings": dict(ceilings, **extra)}), encoding="utf-8")
                r2, data2 = self.measure("--own", "d=%s" % txt, "--budget", b2)
                self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
                self.assertIn("WARNING: the budget's ceilings were measured with", r2.stdout)
                self.assertFalse(data2["comparable"])
                st2 = {c["key"]: c["status"] for c in data2["checks"]["d"]}
                self.assertTrue(st2["abstract_words"].startswith("not comparable (ceiling splitter"), st2)
                self.assertTrue(st2["body_over40_max"].startswith("not comparable"), st2)
                self.assertEqual(st2["number_density_max"], "descriptive")
                self.assertEqual(st2["caption_words_max.table"], "not found")
                self.assertNotIn("OVER", r2.stdout)
        # hand marks: labelled manual, no coverage warning
        n_lines = len(txt.read_text(encoding="utf-8").split("\n"))
        marks = self.tmp / "marks.json"
        marks.write_text(json.dumps({"source": "manual", "documents": {"d": {"marks": [
            [1, "abstract"], [5, "intro"], [9, "results"], [13, "discussion"], [16, "END"]]}}}), encoding="utf-8")
        r2, data2 = self.measure("--own", "d=%s" % txt, "--marks", marks)
        d2 = self.doc(data2, "d")
        self.assertEqual(d2["profile_used"], "manual marks")
        self.assertFalse(any("coverage" in w for w in d2["warnings"]))
        self.assertGreater(n_lines, 16)

    def test_parse_ceiling_is_sentence_metrics_reader(self):
        import calib_measure as cm
        import sentence_metrics as sm
        self.assertIs(cm.parse_ceiling, sm.parse_ceiling)      # one implementation for both scripts
        cases = [
            (".25, about one Results sentence in four (range 3\u201325%, median about 6%)", 0.25),
            ("2.5 numbers per Results sentence (range 0.9\u20132.5)", 2.5),
            ("1", 1.0), (".20", 0.20), ("25%", 0.25), ("3 to 25%", 0.25), ("1,204 words", 1204.0), ("2.5.", 2.5),
            ("120\u2013240", 240.0), ("100-300 (median 180)", 300.0),
            (7, 7.0), ([100, 250], 250.0), ("descriptive only", None), ("free variable: never a finding", None),
            (None, None),
        ]
        for value, want in cases:
            with self.subTest(value=value):
                got, desc = cm.parse_ceiling(value)
                self.assertEqual(desc, want is None)
                if want is not None:
                    self.assertAlmostEqual(got, want)
        self.assertEqual(cm.parse_ceiling({"max": 3}), (3.0, False))
        # INVALID, not descriptive: prose that does not open with its number, several numbers, placeholders
        for value in ("120\u2013240 (median 200); drafting target 230 or fewer", "about 70", True, "<param>",
                      "at most .18 over 40 and .07 over 60", "at most one"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    cm.parse_ceiling(value, "abstract_words")
        fig = cm._caption_value("figure 55 (target); table about 70", "figure")
        tab = cm._caption_value("figure 55 (target); table about 70", "table")
        self.assertEqual(cm.parse_ceiling(fig), (55.0, False))
        with self.assertRaises(ValueError):
            cm.parse_ceiling(tab)

    def test_invalid_and_null_ceilings(self):
        """A typo'd share (16 for .16) is INVALID with exit 2 here as in sentence_metrics, and
        the documented no-profile budget ("ceilings": null) runs descriptively."""
        txt = self.tmp / "own_null.txt"
        txt.write_text(OWN_TEXT % (ABSTRACT, INTRO, RESULTS, DISCUSSION), encoding="utf-8")
        bad = self.tmp / "bad_share.json"
        bad.write_text(json.dumps({"ceilings": {"splitter": textsplit.SPLITTER_VERSION, "five_number_share_max": 16,
                                                "abstract_words": "<param>"}}), encoding="utf-8")
        r, data = self.measure("--own", "d=%s" % txt, "--budget", bad)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        st = {c["key"]: c["status"] for c in data["checks"]["d"]}
        self.assertTrue(st["five_number_share_max"].startswith("INVALID: five_number_share_max is a share"), st)
        self.assertTrue(st["abstract_words"].startswith("INVALID: abstract_words"), st)
        self.assertIn("INVALID budget value", r.stderr)
        self.assertNotIn("descriptive", st["five_number_share_max"])
        for name, content in (("null", {"total_words": 7000, "ceilings": None, "sections": {"intro": {"budget": 800}}}),
                              ("absent", {"total_words": 7000, "sections": {}})):
            with self.subTest(name=name):
                b = self.tmp / ("ceil-%s.json" % name)
                b.write_text(json.dumps(content), encoding="utf-8")
                r2, data2 = self.measure("--own", "d=%s" % txt, "--budget", b)
                self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
                self.assertIn("descriptive only", r2.stdout)
                self.assertNotIn("ERROR", r2.stderr)
                self.assertEqual(data2["checks"], {})
                self.assertIsNone(data2["comparable"])
        text_ceil = self.tmp / "ceil-text.json"
        text_ceil.write_text(json.dumps({"ceilings": "0 status terms"}), encoding="utf-8")
        r3 = run("calib_measure.py", "--own", "d=%s" % txt, "--budget", text_ceil)
        self.assertEqual(r3.returncode, 2)
        self.assertIn("must be an object or null", r3.stderr)

    def test_budget_from_the_venue_profile_strings(self):
        """The venue profile's sentence-ceiling cells, copied verbatim with the splitter they
        were measured with, are compared on their one leading number: a draft whose every
        Results sentence carries five or more numbers is OVER, never ok. Cells that are prose
        with several numbers (abstract_words, the caption target) are INVALID, exit 2, and
        say so, instead of a silent downgrade."""
        # a profile in the shape of shared/venue-profile-template.md, built here in a temporary venues
        # folder: the test never reads the researcher's own venue profiles
        venues = self.tmp / "venues"
        venues.mkdir(exist_ok=True)
        prof = venues / "fixture.md"
        prof.write_text("\n".join([
            "# Fixture venue profile", "", "## Venue-tunable parameters", "",
            "| Key | Value, %s | Source / count |" % textsplit.SPLITTER_VERSION, "|---|---|---|",
            "| `abstract_words` | 150-250 words (median 200) | 8/8 |",
            "| `abstract_over40_max` | 0.10 (range 0.00-0.10) | 8/8 |",
            "| `body_over40_max` | 0.20 (range 0.05-0.20) | 8/8 |",
            "| `ird_over40_max` | 0.20 (range 0.05-0.20) | 8/8 |",
            "| `ird_over60_max` | 0.05 (range 0.00-0.05) | 8/8 |",
            "| `number_density_max` | 1.50 per sentence (range 0.5-1.5) | 8/8 |",
            "| `five_number_share_max` | 0.10 (range 0.00-0.10) | 8/8 |",
            "| `caption_words_max.figure` | 60 words (range 20-60) | 8/8 |", ""]), encoding="utf-8")
        text = prof.read_text(encoding="utf-8")
        # the first value cell after each key, copied below, is the running splitter's column:
        # its heading names textsplit.SPLITTER_VERSION, so a splitter bump without a whole
        # re-measure of the profile fails here instead of grading a draft against a stale column
        at = text.find("## Venue-tunable parameters")
        self.assertGreater(at, -1)
        header = next((ln for ln in text[at:].splitlines() if ln.startswith("| Key")), None)
        self.assertIsNotNone(header)
        first_value_heading = [c.strip() for c in header.strip().strip("|").split("|")][1]
        sv = re.match(r"^(.+?)\s*\((\d{4}-\d{2}-\d{2})\)$", textsplit.SPLITTER_VERSION)
        self.assertIsNotNone(sv, textsplit.SPLITTER_VERSION)
        self.assertIn(sv.group(1), first_value_heading, (first_value_heading, textsplit.SPLITTER_VERSION))
        self.assertIn(sv.group(2), first_value_heading, (first_value_heading, textsplit.SPLITTER_VERSION))
        table = {}
        for ln in text.splitlines():
            m = re.match(r"^\|\s*`([a-z0-9_]+)`\s*\|\s*(.*?)\s*\|", ln)
            if m:
                table[m.group(1)] = m.group(2)
        needed = ("five_number_share_max", "number_density_max", "abstract_over40_max", "body_over40_max",
                  "ird_over40_max", "ird_over60_max")
        if not all(k in table for k in needed):
            self.skipTest("the venue profile's parameter table has changed shape")
        txt = self.tmp / "dense.txt"
        dense = " ".join("In wave %d the counts were %d, %d, %d, %d and %d trips." % (i, i + 10, i + 20, i + 30,
                                                                                    i + 40, i + 50)
                         for i in range(1, 7))
        txt.write_text(OWN_TEXT % (ABSTRACT, INTRO, dense, DISCUSSION), encoding="utf-8")
        budget = self.tmp / "profile_budget.json"
        budget.write_text(json.dumps({"ceilings": dict({k: table[k] for k in needed}, splitter=textsplit.SPLITTER_VERSION)}),
                          encoding="utf-8")
        r, data = self.measure("--own", "d=%s" % txt, "--budget", budget)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        d = self.doc(data, "d")
        self.assertEqual(d["results"]["share_5plus_numbers"], 1.0)
        chk = {c["key"]: c for c in data["checks"]["d"]}
        five = chk["five_number_share_max"]
        self.assertEqual(five["status"], "OVER", five)
        self.assertLess(five["ceiling"], 1.0)
        self.assertEqual(chk["number_density_max"]["status"], "OVER")
        for c in chk.values():   # a parsed share ceiling is a share
            if c["key"] in ("body_over40_max", "ird_over40_max", "ird_over60_max", "five_number_share_max") \
                    and c["ceiling"] is not None:
                self.assertLessEqual(c["ceiling"], 1.0)
        whole = self.tmp / "profile_budget_whole.json"
        whole.write_text(json.dumps({"ceilings": dict(table, splitter=textsplit.SPLITTER_VERSION)}), encoding="utf-8")
        r2, data2 = self.measure("--own", "d=%s" % txt, "--budget", whole)
        chk2 = {c["key"]: c for c in data2["checks"]["d"]}
        self.assertEqual(chk2["five_number_share_max"]["status"], "OVER")
        invalid = [k for k, c in chk2.items() if c["status"].startswith("INVALID")]
        if invalid:      # prose cells: the run says which, and exits 2 instead of downgrading them
            self.assertEqual(r2.returncode, 2, r2.stdout)
            self.assertTrue(all(k in ("abstract_words", "caption_words_max.figure", "caption_words_max.table")
                                for k in invalid), invalid)
        else:
            self.assertEqual(r2.returncode, 0, r2.stdout)

    def test_structure_warnings_reach_the_record(self):
        md = self.tmp / "roleless.md"
        md.write_text("# Abstract\n\n%s\n\n# 1 Introduction\n\n%s\n\n# 2 Something Else Entirely\n\n%s\n\n%s\n\n%s\n\n"
                      "# 3 Results\n\n%s\n\n# 4 Discussion\n\n%s\n" % (ABSTRACT, INTRO, RELATED, RELATED, RELATED,
                                                                    RESULTS, DISCUSSION), encoding="utf-8")
        r, data = self.measure("--own", "x=%s" % md)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        w = self.doc(data, "x")["warnings"]
        self.assertTrue(any("without a role" in x for x in w), w)
        self.assertIn("WARNING x: sections without a role", r.stdout)
        self.assertFalse(any(x.startswith("coverage") for x in w))   # no duplicate of the coverage line

    def test_hard_wrapped_draft_keeps_every_number(self):
        # planted 2026-09-29 (second pass): a hard-wrapped .md/.tex draft lost number-heavy Results lines
        # at 4 to 14 of 26 wrap widths, so number density was under-measured; the draft's source now
        # reaches prose() through sections_by_role and every number of the wrapped sentence is counted
        block = ("Model A scored 0.42 (95% CI 0.38-0.46) and Model B 0.31 (0.27-0.35)\n"
                 "Model C 0.28 (0.24-0.33) and Model D 0.19\n"
                 "Model E 0.17 (0.15-0.22) and Model F 0.12.\n")
        md = self.tmp / "wrapped_own.md"
        md.write_text("# Abstract\n\n%s\n\n# 1 Introduction\n\n%s\n\n# 2 Results\n\n%s\n# 3 Discussion\n\n%s\n"
                      % (ABSTRACT, INTRO, block, DISCUSSION), encoding="utf-8")
        r, data = self.measure("--own", "w=%s" % md)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        res = self.doc(data, "w")["results"]
        self.assertEqual(res["sentences"], 1)
        self.assertEqual(res["numbers_per_sentence"], 15.0)
        self.assertEqual(self.doc(data, "w")["dropped"]["results"]["lines"], 0)
        self.assertNotIn("prose filter dropped", r.stderr)
        # the same lines in a plain-text file (a PDF layer's shape, where a table can sit inside a
        # paragraph) show no sign of prose: they are dropped, counted and said, never silently
        txt = self.tmp / "wrapped_own.txt"
        txt.write_text(md.read_text(encoding="utf-8"), encoding="utf-8")
        r2, data2 = self.measure("--own", "p=%s" % txt)
        self.assertEqual(self.doc(data2, "p")["dropped"]["results"]["lines"], 3)
        self.assertIn("prose filter dropped 3 line(s)", r2.stderr)

    def test_tex_input_and_run_on_text_warning(self):
        root = self.tmp / "texpaper"
        root.mkdir(exist_ok=True)

        def tex(s):
            return s.replace("%", "\\%")
        (root / "main.tex").write_text(
            "\\documentclass{article}\n\\begin{document}\n\\begin{abstract}\n%s\n\\end{abstract}\n"
            "\\input{sec}\n\\end{document}\n" % tex(ABSTRACT), encoding="utf-8")
        (root / "sec.tex").write_text(
            "\\section{Introduction}\n%s\n\\section{Results}\n%s\n"
            "\\begin{figure}\\centering\\caption{Five words in this caption.}\\end{figure}\n"
            "\\section{Discussion}\n%s\n" % (INTRO, tex(RESULTS), DISCUSSION), encoding="utf-8")
        r, data = self.measure("--own", "t=%s" % (root / "main.tex"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        d = self.doc(data, "t")
        self.assertEqual(d["abstract"]["words"], textsplit.count_words(ABSTRACT))
        self.assertEqual(d["captions"]["figure"]["words"], [5])
        # a long text without blank lines is flagged
        run_on = self.tmp / "runon.txt"
        run_on.write_text("Abstract\n" + "\n".join([INTRO] * 250) + "\n", encoding="utf-8")
        _, data3 = self.measure("--own", "r=%s" % run_on)
        self.assertTrue(any("almost no blank lines" in w for w in self.doc(data3, "r")["warnings"]))


# ------------------------------------------------------------------ find_calibration
ROW = re.compile(r"^(\d+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(yes|NO)\s+(\S+)\s+([\d.]+)")


class TestFindCalibration(Base):
    """The Reference/ folder of a fictional transit study: text in the intake folder (.text),
    beside the PDFs (_txt), in a sub-library's own _txt, and one paper without any."""

    def library(self) -> Path:
        ref = self.tmp / "Reference"
        for d in (ref / ".text", ref / "_txt", ref / "_transit" / "_txt"):
            d.mkdir(parents=True, exist_ok=True)
        placed = {"Doe2024_bus-counts_JCA": ref / ".text", "Roe2025_night-routes_JCA": ref / "_txt",
                  "Poe2023_timetables_JCA": None, "Moe2025_counters_JCA": ref / "_transit" / "_txt",
                  "Zoe2025_other-topic_Poetics": ref / ".text"}
        for stem, tdir in placed.items():
            folder = ref / "_transit" if stem.startswith("Moe") else ref
            (folder / (stem + ".pdf")).write_bytes(b"%PDF-1.4\n%%EOF\n")
            if tdir:
                (tdir / (stem + ".txt")).write_text("bus counts and the night routes of one network.\n", encoding="utf-8")
        (ref / "README.md").write_text("| Doe2024_bus-counts_JCA.pdf | 2024-01-01 | doi | full |\n"
                                       "| Roe2025_night-routes_JCA.pdf | 2025-02-02 | doi | unread |\n", encoding="utf-8")
        (ref / "_transit" / "README.md").write_text("| Moe2025_counters_JCA.pdf | 2025-03-03 | doi | methods+data |\n",
                                                    encoding="utf-8")
        return ref

    @staticmethod
    def rows(stdout: str) -> dict:
        out = {}
        for ln in stdout.splitlines():
            m = ROW.match(ln)
            if m:
                out[m.group(2)] = dict(year=m.group(3), venue=m.group(4), text=m.group(5), read=m.group(6),
                                       score=float(m.group(7)))
        return out

    def test_text_is_found_in_every_convention_and_the_folders_are_named(self):
        self.library()
        r = run("find_calibration.py", "--venue", "JCA", "--since", "2024", "--query", "bus counts night routes",
                cwd=self.tmp)
        self.assertEqual(r.returncode, 0, r.stderr)
        rows = self.rows(r.stdout)
        self.assertEqual(set(rows), {"Doe2024_bus-counts_JCA", "Roe2025_night-routes_JCA", "_transit/Moe2025_counters_JCA"})
        self.assertTrue(all(v["text"] == "yes" for v in rows.values()), rows)
        self.assertEqual(rows["Doe2024_bus-counts_JCA"]["read"], "full")
        self.assertEqual(rows["Roe2025_night-routes_JCA"]["read"], "unread")
        self.assertEqual(rows["_transit/Moe2025_counters_JCA"]["read"], "methods")
        self.assertTrue(all(v["score"] > 0.5 for v in rows.values()), rows)      # the text body was read
        self.assertIn("text folders searched: Reference/.text, Reference/_txt, Reference/_transit/.text, "
                      "Reference/_transit/_txt", r.stdout)
        self.assertNotIn("No extracted text", r.stdout)
        self.assertIn("qualifying: 3", r.stdout)
        self.assertNotIn("fetch to fill", r.stdout)

    def test_text_dir_flag_and_the_missing_text_hint(self):
        ref = self.library()
        r = run("find_calibration.py", "--venue", "JCA", "--since", "2023", "--ref-dir", ref)
        self.assertEqual(r.returncode, 0, r.stderr)
        rows = self.rows(r.stdout)
        self.assertEqual(rows["Poe2023_timetables_JCA"]["text"], "NO")
        self.assertIn("No extracted text (text?=NO): extract to <folder>/.text/<stem>.txt (or _txt/)", r.stdout)
        self.assertIn("qualifying: 4", r.stdout)
        (ref / "extracted").mkdir()
        (ref / "extracted" / "Poe2023_timetables_JCA.txt").write_text("timetables.\n", encoding="utf-8")
        r2 = run("find_calibration.py", "--venue", "JCA", "--since", "2023", "--ref-dir", ref, "--text-dir", "extracted")
        rows2 = self.rows(r2.stdout)
        self.assertEqual(rows2["Poe2023_timetables_JCA"]["text"], "yes")
        self.assertEqual(rows2["Roe2025_night-routes_JCA"]["text"], "yes")         # _txt is probed as well
        self.assertEqual(rows2["Doe2024_bus-counts_JCA"]["text"], "NO")            # .text is not, once replaced
        folders = next(ln for ln in r2.stdout.splitlines() if ln.startswith("text folders searched:"))
        self.assertIn("/extracted", folders)
        self.assertNotIn("/.text", folders)
        self.assertIn("extract to <folder>/extracted/<stem>.txt", r2.stdout)

    def test_no_library_and_no_match(self):
        r = run("find_calibration.py", "--venue", "JCA", "--ref-dir", self.tmp / "nowhere")
        self.assertEqual(r.returncode, 0)
        self.assertIn("qualifying: 0", r.stdout)
        ref = self.library()
        r2 = run("find_calibration.py", "--venue", "Nature", "--ref-dir", ref)
        self.assertIn("no local papers", r2.stdout)
        self.assertIn("qualifying: 0  -> fetch to fill (need 3+)", r2.stdout)


# ------------------------------------------------------------------ own_text
class TestOwnText(Base):
    def tree(self, root: Path) -> None:
        (root / "sections").mkdir(parents=True, exist_ok=True)
        (root / "main.tex").write_text(textwrap.dedent("""\
            \\documentclass{article}
            \\newcommand{\\todo}[1]{}
            \\begin{document}
            \\title{A Title}
            \\begin{abstract}
            The abstract sentence of the draft.
            \\end{abstract}
            \\input{sections/intro}
            % \\input{sections/unused}
            \\include{sections/results.tex}
            \\subfile{sections/sub}
            \\subimport{sections/}{imported}
            \\appendix
            \\section{More}
            \\begin{table}\\caption{An appendix table.}\\end{table}
            \\end{document}
            """), encoding="utf-8")
        (root / "sections" / "intro.tex").write_text(
            "\\section{Introduction}\nThe introduction text here.\\todo{fix this later}\n", encoding="utf-8")
        (root / "sections" / "results.tex").write_text(textwrap.dedent("""\
            \\section{Results}
            The results text here.
            \\begin{figure*}
            \\begin{subfigure}{0.4\\textwidth}\\caption{Left panel.}\\end{subfigure}
            \\caption{The main figure caption.}
            \\end{figure*}
            \\begin{table}\\caption{A main table.}\\end{table}
            """), encoding="utf-8")
        (root / "sections" / "sub.tex").write_text(
            "\\documentclass[../main.tex]{subfiles}\n\\begin{document}\nSUBFILEBODY text here.\n\\end{document}\n",
            encoding="utf-8")
        (root / "sections" / "imported.tex").write_text("SUBIMPORTED text here.\n", encoding="utf-8")

    def test_tree_follows_inputs_and_lists_captions(self):
        root = self.tmp / "p"
        self.tree(root)
        out = self.tmp / "p.txt"
        r = run("own_text.py", "--tex-root", root, "--out", out, "--strip-macro", "todo")
        self.assertEqual(r.returncode, 0, r.stderr)
        text = out.read_text(encoding="utf-8")
        self.assertIn("# Abstract", text)
        self.assertIn("The introduction text here.", text)
        self.assertIn("The results text here.", text)
        self.assertIn("SUBFILEBODY", text)
        self.assertIn("SUBIMPORTED", text)
        self.assertNotIn("subfiles", text)
        self.assertNotIn("fix this later", text)
        self.assertNotIn("unused", text)
        self.assertIn("# Appendix: figure and table captions", text)
        self.assertIn("Figure 1: The main figure caption.", text)
        self.assertIn("Table 1: A main table.", text)
        self.assertIn("Table 2 (appendix): An appendix table.", text)
        self.assertIn("1 figure and 2 table captions (1 in the appendix)", r.stdout)
        secs = textsplit.find_sections(text)
        roles = {s["name"]: s["role"] for s in secs}
        self.assertEqual(roles["Appendix: figure and table captions"], "appendix")

    def test_files_mode_with_abstract_from(self):
        root = self.tmp / "q"
        self.tree(root)
        r = run("own_text.py", "--files", root / "sections" / "intro.tex", root / "sections" / "results.tex",
                "--abstract-from", root / "main.tex", "--no-captions")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(r.stdout.lstrip().startswith("# Abstract"))
        self.assertIn("The abstract sentence of the draft.", r.stdout)
        self.assertNotIn("figure and table captions", r.stdout)
        self.assertNotIn("An appendix table", r.stdout)

    def test_missing_file_is_exit_2(self):
        r = run("own_text.py", "--tex-root", self.tmp / "nowhere")
        self.assertEqual(r.returncode, 2)

    def test_missing_abstract_from_is_exit_2(self):
        root = self.tmp / "q2"
        self.tree(root)
        r = run("own_text.py", "--files", root / "sections" / "intro.tex",
                "--abstract-from", root / "no_such_main.tex")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("file not found", r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    @unittest.skipUnless(shutil.which("git"), "git not installed")
    def test_git_ref_reads_the_committed_version(self):
        repo = self.tmp / "repo"
        self.tree(repo / "latex")
        g = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
             "-c", "commit.gpgsign=false"]
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        subprocess.run(g + ["add", "-A"], check=True)
        subprocess.run(g + ["commit", "-q", "-m", "v1"], check=True)
        (repo / "latex" / "sections" / "intro.tex").write_text("\\section{Introduction}\nCHANGED LATER.\n",
                                                               encoding="utf-8")
        r = run("own_text.py", "--tex-root", repo / "latex", "--git-ref", "HEAD")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("The introduction text here.", r.stdout)
        self.assertNotIn("CHANGED LATER", r.stdout)
        self.assertIn("git HEAD at", r.stderr)
        # the committed tree holds the same text as the working tree: \subfile and \subimport
        # are followed in both modes, and the subfile's preamble is dropped in both
        self.assertIn("SUBFILEBODY", r.stdout)
        self.assertIn("SUBIMPORTED", r.stdout)
        self.assertNotIn("subfiles", r.stdout)
        self.assertNotIn("input not found", r.stderr)
        r2 = run("own_text.py", "--tex-root", repo / "latex")
        self.assertIn("CHANGED LATER", r2.stdout)
        strip = lambda s: re.sub(r"\s+", " ", s.split("# Appendix")[0])
        self.assertEqual(strip(r.stdout).replace("The introduction text here.", "CHANGED LATER."),
                         strip(r2.stdout))


# ------------------------------------------------------------------ verify_quotes
SOURCE = ("The share of late trips rose sharply over the ten years we observed, and the time-\n"
          "table kept most of its routes. We call this the \u201c\ufb01rst finding\u201d of the study.\n"
          "===== PAGE 2 =====\n"
          "A second paragraph closes the source text with one more sentence.\n")
SOURCE_CI = ("On the held-out routes, recall (0.79; 95% CI = [0.76-0.81]) was higher than precision "
             "(0.41; 95% CI = [0.39-0.44]), and both fell on the night routes.\n")
SOURCE_FAR = ("Alpha beta gamma delta epsilon. " + " ".join("filler%d" % i for i in range(80)) + " omega.\n")


class TestVerifyQuotes(Base):
    def setUp(self):
        self.src = self.tmp / "src1.txt"
        self.src.write_text(SOURCE, encoding="utf-8")
        self.draft = self.tmp / "d1.txt"
        self.draft.write_text("The draft sentence here is quoted.\n", encoding="utf-8")

    def check(self, quotes, *extra, texts=None):
        qf = self.tmp / "q.json"
        qf.write_text(json.dumps(quotes), encoding="utf-8")
        out = self.tmp / "vq.json"
        if out.exists():
            out.unlink()
        texts = texts or ["src1=%s" % self.src]
        args = []
        for t in texts:
            args += ["--text", t]
        r = run("verify_quotes.py", *args, "--quotes", qf, "--json", out, *extra)
        return r, (json.loads(out.read_text(encoding="utf-8")) if out.exists() else {})

    def test_levels_and_exit_codes(self):
        quotes = [
            {"key": "src1", "quote": "The share of late trips rose sharply over the ten years we observed, and the "
                                     "timetable kept most of its routes.", "id": "strict"},
            {"key": "src1", "quote": 'We call this the "first finding" of the study.', "id": "loose"},
            {"key": "src1", "quote": "The share of late trips rose sharply over the twelve years we observed, and "
                                     "the timetable kept most of its routes.", "id": "window"},
            {"key": "src1", "quote": "Riders abandoned the network entirely after the redesign of its timetable page.",
             "id": "missing"},
            {"key": "src1", "quote": "The share of late trips rose sharply ... kept most of its routes.",
             "id": "ellipsis"},
            ["src1", "A second paragraph closes the source text"],
            ["x3", "Source text (Doe 2026)", "A second paragraph closes the source text"],
        ]
        r, data = self.check(quotes)
        self.assertEqual(r.returncode, 1, r.stdout)
        lv = {x["id"]: x["level"] for x in data["results"]}
        self.assertEqual(lv["strict"], "FOUND")
        self.assertEqual(lv["loose"], "LOOSE")
        self.assertEqual(lv["window"], "WINDOW")
        self.assertEqual(lv["missing"], "NOT_FOUND")
        self.assertEqual(lv["ellipsis"], "PARTS")   # a split quote is never FOUND
        self.assertEqual(lv["6"], "FOUND")
        self.assertEqual(lv["x3"], "FOUND")          # unknown key: searched in every source
        self.assertEqual(next(x for x in data["results"] if x["id"] == "x3")["source"], "*src1")
        # verbatim: FOUND, LOOSE, or PARTS made of elisions only; a WINDOW is approximate and fails
        verb = {x["id"]: x["verbatim"] for x in data["results"]}
        self.assertEqual((verb["strict"], verb["loose"], verb["ellipsis"]), (True, True, True))
        self.assertEqual((verb["window"], verb["missing"]), (False, False))
        self.assertEqual(data["not_verbatim"], 2)
        r2, _ = self.check(quotes[:2])
        self.assertEqual(r2.returncode, 0)
        r2, _ = self.check(quotes[:3])
        self.assertEqual(r2.returncode, 1, "an approximate (WINDOW) quote is not verbatim")
        r3, d3 = self.check(quotes[2:3], "--window-share", "0.9")
        self.assertEqual(d3["results"][0]["level"], "NOT_FOUND")

    def test_split_quotes_are_checked_whole_first_and_in_order(self):
        ci = self.tmp / "ci.txt"
        ci.write_text(SOURCE_CI, encoding="utf-8")
        far = self.tmp / "far.txt"
        far.write_text(SOURCE_FAR, encoding="utf-8")
        quotes = [
            {"id": "ci_ok", "key": "ci", "quote": "recall (0.79; 95% CI = [0.76-0.81]) was higher than precision "
                                                  "(0.41; 95% CI = [0.39-0.44])"},
            {"id": "ci_changed", "key": "ci", "quote": "recall (0.79; 95% CI = [0.12-0.99]) was higher than "
                                                       "precision (0.41; 95% CI = [0.01-0.02])"},
            {"id": "inserted", "key": "src1", "quote": "The share of late trips [never] rose sharply over the ten years"},
            {"id": "reversed", "key": "src1", "quote": "of the study ... The share of late trips rose"},
            {"id": "near", "key": "far", "quote": "Alpha beta gamma ... epsilon"},
            {"id": "far", "key": "far", "quote": "Alpha beta gamma delta ... omega"},
        ]
        r, data = self.check(quotes, texts=["src1=%s" % self.src, "ci=%s" % ci, "far=%s" % far])
        res = {x["id"]: x for x in data["results"]}
        self.assertEqual(res["ci_ok"]["level"], "FOUND")
        self.assertEqual(res["ci_changed"]["level"], "PARTS")
        self.assertIn("[0.12-0.99]", res["ci_changed"]["info"])
        self.assertIn("[0.01-0.02]", res["ci_changed"]["info"])
        self.assertEqual(res["inserted"]["level"], "PARTS")
        self.assertIn("[never]", res["inserted"]["info"])
        self.assertEqual(res["reversed"]["level"], "WINDOW")
        self.assertIn("order", res["reversed"]["info"])
        self.assertEqual(res["near"]["level"], "PARTS")
        self.assertEqual(res["far"]["level"], "WINDOW")
        self.assertFalse(any(x["level"] == "FOUND" for k, x in res.items() if k != "ci_ok"))
        # a PARTS with bracketed text the source lacks is not verbatim; one of elisions only is
        self.assertEqual({k: x["verbatim"] for k, x in res.items()},
                         {"ci_ok": True, "ci_changed": False, "inserted": False, "reversed": False, "near": True, "far": False})
        self.assertEqual(r.returncode, 1, r.stdout)

    def test_verbatim_keeps_digits_spaces_and_punctuation(self):
        src = self.tmp / "acc.txt"
        src.write_text("The model reached an accuracy of 75 percent on the held-out set, which is not significant.\n",
                       encoding="utf-8")
        quotes = [{"id": "decimal", "key": "acc", "quote": "an accuracy of 7.5 percent on the held-out set"},
                  {"id": "comma", "key": "acc", "quote": "which is not, significant"},
                  {"id": "space", "key": "acc", "quote": "held-outset"},
                  {"id": "case_marks", "key": "acc", "quote": "An Accuracy of 75 Percent on the held‑out set"}]
        r, data = self.check(quotes, texts=["acc=%s" % src])
        res = {x["id"]: x for x in data["results"]}
        self.assertEqual(res["decimal"]["level"], "LOOSE")       # an approximate level of its own
        self.assertEqual({k: x["verbatim"] for k, x in res.items()},
                         {"decimal": False, "comma": False, "space": False, "case_marks": True})
        self.assertEqual(r.returncode, 1)

    def test_ledger_mode_writes_the_check_fields(self):
        pages = ["The share of late trips rose sharply over the ten years we observed.",
                 "A second paragraph closes the source text with one more sentence.",
                 "Riders were counted at every stop of the network."]
        pf = self.tmp / "pages.json"
        pf.write_text(json.dumps(pages), encoding="utf-8")
        ledger = self.tmp / "ledger.md"
        ledger.write_text(
            "---\nquotes_checked: 0/0\n---\n"
            '- quote:: "The share of late trips rose sharply" · page:: 1 · pidx:: 0 · check:: ⏳\n'
            '- quote:: "closes the source text … one more sentence" · page:: 1 · pidx:: 0 · check:: ⏳\n'
            '- quote:: "Riders were counted at every stop" · page:: 1 · pidx:: 0 · check:: ⏳\n'
            '- quote:: "The share of late trips rose sharply over the ten years we noted" · page:: 1 · pidx:: 0 · check:: ⏳\n'
            '- quote:: "No such sentence exists anywhere in the paper" · page:: 1 · pidx:: 0 · check:: ⏳\n'
            '<!-- - quote:: "a template example" · page:: 1 · pidx:: 0 · check:: ⏳ -->\n', encoding="utf-8")
        r = run("verify_quotes.py", "--ledger", ledger, "--pages", pf)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        out = ledger.read_text(encoding="utf-8").splitlines()
        self.assertEqual(out[1], "quotes_checked: 2/5")
        self.assertRegex(out[3], r"check:: ✅ verbatim \d{4}-\d{2}-\d{2}$")
        self.assertRegex(out[4], r"check:: ✅ verbatim")             # an elision, both pieces on the two pages
        self.assertRegex(out[5], r"check:: ❌ wrong page, found at pidx 2 ")
        self.assertRegex(out[6], r"check:: ❌ approximate \(WINDOW\) ")
        self.assertRegex(out[7], r"check:: ❌ not found ")
        self.assertIn("check:: ⏳ -->", out[8])                       # a template row is left alone
        before = ledger.read_text(encoding="utf-8")
        r = run("verify_quotes.py", "--ledger", ledger, "--pages", pf, "--dry-run")
        self.assertEqual(ledger.read_text(encoding="utf-8"), before)
        bad = self.tmp / "bad_pages.json"
        bad.write_text(json.dumps({"not": "a list"}), encoding="utf-8")
        self.assertEqual(run("verify_quotes.py", "--ledger", ledger, "--pages", bad).returncode, 2)

    def test_keys_match_at_token_boundaries(self):
        a = self.tmp / "lee2025.txt"
        a.write_text("An unrelated sentence about depot staffing levels.\n", encoding="utf-8")
        b = self.tmp / "b.txt"
        b.write_text("The quoted sentence about weekend service lives only here.\n", encoding="utf-8")
        quotes = [{"id": "q1", "key": "lee2025b", "quote": "The quoted sentence about weekend service lives only here."},
                  {"id": "q2", "key": "lee2025: Lee et al.", "quote": "An unrelated sentence about depot staffing"}]
        r, data = self.check(quotes, texts=["lee2025=%s" % a, "b=%s" % b])
        res = {x["id"]: x for x in data["results"]}
        self.assertEqual((res["q1"]["level"], res["q1"]["source"]), ("FOUND", "*b"))
        self.assertEqual((res["q2"]["level"], res["q2"]["source"]), ("FOUND", "lee2025"))
        self.assertEqual(r.returncode, 0)

    def test_result_extraction(self):
        result = {"result": {
            "cards": [{"paper": "src1: Doe 2026",
                       "abstract": {"moves": [{"n": 1, "moves": "x",
                                               "quote": "We call this the \u201cfirst finding\u201d of the study."}]},
                       "results": {"opening_quotes": ["The share of late trips rose sharply over the ten years"]}}],
            "aspects": [{"aspect": "a", "verified": {
                "norms": [{"id": "N1", "evidence": [{"paper": "src1", "quote": "kept most of its routes"}]}],
                "moves": [{"id": "M1", "target": "d1", "own_quote": "The draft sentence here is quoted.",
                           "calibration_example": [{"paper": "src1",
                                                    "quote": "an invented sentence that the source never had"}]}],
                "quotes_failed": [{"paper": "src1", "quote": "left out because it already failed"}]}}],
            "critic": {"top_ten": []}}}
        rf = self.tmp / "result.json"
        rf.write_text(json.dumps(result), encoding="utf-8")
        out = self.tmp / "vqr.json"
        r = run("verify_quotes.py", "--text", "src1=%s" % self.src, "--own", "d1=%s" % self.draft,
                "--result", rf, "--json", out)
        data = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(r.returncode, 1)
        self.assertEqual(len(data["results"]), 5)
        by = {x["quote"][:12]: x for x in data["results"]}
        self.assertEqual(by["The draft se"]["source"], "d1")
        self.assertEqual(by["The draft se"]["level"], "FOUND")
        self.assertEqual(by["an invented "]["level"], "NOT_FOUND")
        self.assertEqual(by["We call this"]["level"], "LOOSE")
        self.assertFalse(any("already failed" in x["quote"] for x in data["results"]))

    def test_one_saved_card_is_re_checked_whole(self):
        # the route's re-check after a tech-inspiration read (audit repairs part 2, D4): the levels a
        # lesson is used at come from this run on the saved card, not from the workflow's report
        card = {"rank": 3, "id": "x", "lessons": [
            {"id": "L1", "quote": "kept most of its routes"},
            {"id": "L2", "quote": "an invented sentence that the source never had"}],
            "discovery_claims_checked": [{"claim": "c", "quote": "The share of late trips rose sharply over the ten years"}]}
        cf = self.tmp / "rank-03.json"
        cf.write_text(json.dumps(card), encoding="utf-8")
        out = self.tmp / "card.json"
        r = run("verify_quotes.py", "--text", "r3=%s" % self.src, "--result", cf, "--json", out)
        data = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(r.returncode, 1)
        self.assertEqual(len(data["results"]), 3)
        self.assertEqual(sum(x["level"] == "NOT_FOUND" for x in data["results"]), 1)

    def test_missing_source_is_exit_2(self):
        qf = self.tmp / "q2.json"
        qf.write_text("[]", encoding="utf-8")
        r = run("verify_quotes.py", "--text", "a=%s" % (self.tmp / "none.txt"), "--quotes", qf)
        self.assertEqual(r.returncode, 2)

    def test_bad_quote_and_result_files_are_exit_2(self):
        broken = self.tmp / "broken_q.json"
        broken.write_text("[{not json", encoding="utf-8")
        listed = self.tmp / "listed_result.json"
        listed.write_text(json.dumps([{"quote": "x"}]), encoding="utf-8")
        scalar = self.tmp / "scalar_quotes.json"
        scalar.write_text(json.dumps("just a string"), encoding="utf-8")
        cases = [("--result", self.tmp / "no_such_result.json", "no_such_result"),
                 ("--result", broken, "broken_q"),
                 ("--quotes", broken, "broken_q"),
                 ("--result", listed, "expected a JSON object"),
                 ("--quotes", scalar, "expected a JSON list")]
        for flag, path, needle in cases:
            with self.subTest(flag=flag, path=path.name):
                r = run("verify_quotes.py", "--text", "src1=%s" % self.src, flag, path)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("ERROR:", r.stderr)
                self.assertIn(needle, r.stderr)
                self.assertNotIn("Traceback", r.stderr)


# ------------------------------------------------------------------ digest_result
def writing_result(prefix: str = "own_") -> dict:
    """A writing-pass result with own drafts a1 and b2; prefix "ours_" gives the legacy field names."""
    a, b = prefix + "a1", prefix + "b2"
    loc, quo = ("own_location", "own_quote") if prefix == "own_" else ("our_location", "our_quote")
    return {
        "cards": [{"paper": "src1: Doe 2026", "paper_type": "An audit.", "closeness_to_own": "Close to a1.",
                   "borrowable": [{"target": "a1", "aspect": "x", "move": "m", "source_quote": "q"}]}],
        "missing": [],
        "aspects": [{"aspect": "abs", "title": "Title and abstract", "verified": {
            "aspect": "abs",
            "check_log": [{"item_id": "M9", "item_type": "move", "verdict": "dropped", "reason": "one paper"}],
            "quotes_checked": 3,
            "quotes_failed": [{"paper": a, "quote": "a failed draft quote"}],
            "summary": "Checked. Draft a1 differs.",
            "norms": [{"id": "N1", "norm": "Abstracts run under 250 words.", "papers": ["src1"], "count": 1,
                       "counterexamples": [], "evidence": [{"paper": "src1", "quote": "calibration evidence"}]}],
            "free_variables": [{"dimension": "title form", "spread": "varies", "papers": ["src1"]}],
            "bar_table": [{"axis": "length", "calibration_practice": "under 250", a: "a1 runs long",
                           b: "b2 fine", "gap": "a1 should cut", "norm_or_free": "norm"}],
            "moves": [
                {"id": "M1", "target": "a1", "priority": "high", "move": "Rewrite the a1 opening sentence.",
                 "calibration_example": [{"paper": "src1", "quote": "calibration example one"}],
                 loc: "abstract S1", quo: "the draft opening words",
                 "effect": "shorter", "cost": "none", "risk": "low"},
                {"id": "M2", "target": "general", "priority": "low", "move": "Name the stake early.",
                 "calibration_example": [{"paper": "src1", "quote": "calibration example two"}],
                 "effect": "clearer", "cost": "none", "risk": "low"},
                {"id": "M3", "target": "both", "priority": "medium", "move": "Cut both status clauses.",
                 "calibration_example": [], "effect": "e", "cost": "c", "risk": "r"}],
            "skill_amendments": [{"skill_file": "prose-bans.md", "proposed_rule": "A rule.", "evidence": "src1"}]}}],
        "critic": {"missing_aspects": [], "contradictions": [], "weakest_claims": [],
                   "top_ten": [{"rank": 1, "lesson": "Lesson for b2.", "target": "b2", "source_aspect": "abs"}],
                   "overall": "Fine."},
        "derived": {"workflow": "venue-writing-calibration", "venue": "CHI", "own_keys": ["a1", "b2"],
                    "bar_columns": ["axis", "calibration_practice", a, b, "gap", "norm_or_free"],
                    "targets": ["a1", "b2", "both"]},
    }


class TestDigestResult(Base):
    def digest(self, res, *args) -> tuple[subprocess.CompletedProcess, str]:
        rf = self.tmp / ("r%d.json" % len(list(self.tmp.glob("r*.json"))))
        rf.write_text(json.dumps(res), encoding="utf-8")
        out = self.tmp / (rf.stem + ".md")
        r = run("digest_result.py", rf, "--out", out, *args)
        return r, out.read_text(encoding="utf-8") if out.exists() else ""

    def test_full_digest(self):
        r, md = self.digest({"result": writing_result(), "runId": "wf_1", "status": "completed",
                             "usage": {"agents": 3}})
        self.assertEqual(r.returncode, 0, r.stderr)
        for s in ("# Digest: venue-writing-calibration (CHI)", "own drafts: a1, b2", "own_a1: a1 runs long",
                  "own_b2: b2 fine", "gap: a1 should cut", 'own draft (abstract S1): "the draft opening words"',
                  "[N1] (1; papers src1; counter none)", "### Dropped or demoted", "1. [b2] (abs) Lesson for b2.",
                  "**Overall:** Fine.", "## Derived"):
            self.assertIn(s, md)
        self.assertNotIn("pass 1 of 2", md)

    def test_exclude_all(self):
        r, md = self.digest(writing_result(), "--exclude-own", "all")
        self.assertEqual(r.returncode, 0, r.stderr)
        for s in ("own_a1", "own_b2", "gap:", "the draft opening words", "Rewrite the", "Cut both",
                  "a failed draft quote", "Close to", "a1", "b2", "Lesson for", "Overall"):
            self.assertNotIn(s, md)
        self.assertIn("(M1) [high] [own] (text aimed at an excluded draft or a named project omitted)", md)
        self.assertIn("(M3) [medium] [own]", md)
        self.assertIn("(M2) [low] [general] Name the stake early.", md)
        self.assertIn('example: src1: "calibration example one"', md)
        self.assertIn("1. [own] (lesson aimed at an excluded draft", md)   # its source field goes too
        self.assertIn("calibration-only digest: 2 own draft(s) excluded", md)
        self.assertIn('"own_keys": []', md)
        self.assertIn("pass 1 of 2, not filable", md)
        self.assertIn("pass 1 of 2, not filable", r.stderr)

    def test_exclude_critic_free_text_and_paths(self):
        res = writing_result()
        res["cards"][0]["venue_evidence"] = "Read in full: " + DRIVE + "\\Other Place\\Reference\\doe2026.pdf, p. 1-9."
        res["cards"][0]["paper"] = "src1: Doe 2026, " + str(self.tmp / "Reference" / "doe2026.txt")
        res["cards"][0]["paper_type"] = "Checked against C" + ":/Users/Some One/Documents/notes.md."
        cr = res["critic"]
        cr["top_ten"] += [{"rank": 2, "lesson": "Open the abstract on the finding.", "target": "general",
                           "source_aspect": "abs"},
                          {"rank": 3, "lesson": "Both drafts bury their finding in sentence four.", "target": "both",
                           "source_aspect": "abs; seen in the a1 draft's second version"},
                          {"rank": 4, "lesson": "The a1 draft needs a shorter title.", "target": "a1 (primary)"},
                          {"rank": 5, "lesson": "Plan the follow-up study.", "target": "proj_x"},
                          {"rank": 6, "lesson": "A lesson without a target that describes 76 of 90 routes."}]
        cr["contradictions"] = [{"between": "abs/intro", "issue": "The a1 abstract runs 280 words.",
                                 "resolution": "Cut the a1 abstract."}]
        cr["weakest_claims"] = [{"aspect": "abs", "item": "M1", "reason": "caption lengths 69, 101, 65 and 155"}]
        cr["missing_aspects"] = [{"aspect": "ethics", "why": "the drafts skip it", "evidence": "none"}]
        res["aspects"][0]["verified"]["summary"] = "Checked; one label is missing from ours_a1_fulltext.txt."
        r, md = self.digest(res, "--exclude-own", "all", "--project-root", self.tmp)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("missing from [own]_fulltext.txt", md)
        self.assertIn("2. [general] (abs) Open the abstract on the finding.", md)
        for s in ("Both drafts bury", "second version", "shorter title", "follow-up study", "76 of 90", "280 words",
                  "69, 101, 65", "skip it", "Lesson for", DRIVE, "Some One", str(self.tmp)):
            self.assertNotIn(s, md)
        self.assertIn("left out: missing_aspects, contradictions, weakest_claims, overall", md)
        self.assertIn("[path]/doe2026.pdf", md)
        self.assertIn("src1: Doe 2026, Reference/doe2026.txt", md)
        self.assertIn("Checked against ~/Documents/notes.md.", md)
        self.assertRegex(md, r"\d+ absolute path\(s\) rewritten")

    def test_word_like_key_keeps_ordinary_words(self):
        res = writing_result()
        v = res["aspects"][0]["verified"]
        v["norms"][0]["norm"] = "Abstracts stay brief and the design section is brief too."
        v["summary"] = "Short, brief summaries win; own_brief and #brief differ."
        v["bar_table"][0]["own_brief"] = "the brief runs long"
        res["derived"]["own_keys"].append("brief")
        r, md = self.digest(res, "--exclude-own", "brief")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Abstracts stay brief and the design section is brief too.", md)
        self.assertIn("Short, brief summaries win; [own] and [own] differ.", md)
        self.assertNotIn("the brief runs long", md)
        self.assertIn("ordinary word", r.stderr)

    def test_old_column_names(self):
        res = writing_result(prefix="ours_")
        res.pop("derived")
        _, md = self.digest(res, "--exclude-own", "all")
        self.assertNotIn("ours_a1", md)
        self.assertNotIn("the draft opening words", md)
        self.assertIn("2 own draft(s) excluded", md)

    def test_leak_check_and_scrub(self):
        own = self.tmp / "own_a1.txt"
        own.write_text("Intro.\n\nThe stake should be named early because riders of the network expect it.\n",
                       encoding="utf-8")
        res = writing_result()
        res["aspects"][0]["verified"]["moves"][1]["move"] = (
            "Name the stake early: 'The stake should be named early because riders of the network expect it.'")
        r, md = self.digest(res, "--exclude-own", "all", "--leak-check", own)
        self.assertEqual(r.returncode, 1)
        self.assertIn("LEAK", r.stderr)
        r2, md2 = self.digest(res, "--exclude-own", "all", "--leak-check", own, "--scrub")
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertIn("[own text]", md2)
        self.assertNotIn("riders of the network expect it", md2)
        self.assertIn("- scrubbed: 1 run(s)", md2)
        self.assertIn("pass 1 of 2", md2)   # a clean leak check does not make it filable
        r3 = run("digest_result.py", self.tmp / "r0.json", "--scrub")
        self.assertEqual(r3.returncode, 2)

    def test_design_topic_shape(self):
        res = writing_result()
        v = res["aspects"][0]["verified"]
        v.pop("moves")
        v["recommendations"] = [
            {"id": "R1", "target": "proj_x", "priority": "high", "recommendation": "Plan for a named project.",
             "calibration_example": [{"paper": "src1", "quote": "ex"}], "rationale": "r", "cost": "c",
             "risk": "k", "pivot_level": False},
            {"id": "R2", "target": "general", "priority": "low", "recommendation": "Any project can do this.",
             "calibration_example": [], "rationale": "r", "cost": "c", "risk": "k", "pivot_level": False}]
        v["pipeline"] = [{"project": "proj_x", "venue_fit": "fits", "policy_risk": "low",
                          "design_gaps_vs_bar": "g", "over_engineering_vs_bar": "o", "recommendation": "go",
                          "pivot_level": True}]
        res["critic"]["pivot_flags"] = [{"item": "proj_x venue", "why_it_is_pivot_level": "scope"}]
        _, full = self.digest(res)
        self.assertIn("### Pipeline", full)
        self.assertIn("### Pivot flags", full)
        _, md = self.digest(res, "--exclude-own", "all")
        self.assertNotIn("### Pipeline", md)
        self.assertNotIn("Pivot flags", md)
        self.assertNotIn("proj_x venue", md)
        self.assertNotIn("Plan for a named project", md)
        self.assertIn("(R1) [high] [project] pivot=False (text aimed at an excluded draft or a named project "
                      "omitted)", md)
        self.assertIn("(R2) [low] [general] pivot=False Any project can do this.", md)

    def test_amendment_check_and_unknown_fields(self):
        res = {"fidelity": {"checked": 4, "summary": "ok", "findings": [
                   {"id": "F2", "severity": "MINOR", "file": "b.md", "location": "l2", "problem": "p2",
                    "evidence": "e", "fix": "f"},
                   {"id": "F1", "severity": "CRITICAL", "file": "a.md", "location": "l1", "problem": "p1",
                    "evidence": "e", "fix": "f"}]},
               "consistency": {"checked": 1, "summary": "s", "findings": []},
               "extra_block": [{"k": "v"}],
               "derived": {"workflow": "venue-verify-amendments", "venue": "CHI"}}
        r, md = self.digest(res)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertLess(md.index("[CRITICAL] F1"), md.index("[MINOR] F2"))
        self.assertIn("## Consistency", md)
        self.assertIn("## extra_block", md)
        self.assertIn("- k: v", md)

    def test_off_schema_items_render_without_crashing(self):
        res = writing_result()
        res["aspects"].append("a bare string aspect")
        res["aspects"].append({"aspect": "odd", "verified": ["a list, not an object"]})
        res["aspects"][0]["verified"]["norms"].append("a bare norm string")
        res["aspects"][0]["verified"]["moves"].append("a bare move string")
        res["fidelity"] = {"checked": 1, "findings": ["a bare finding string",
                                                      {"id": "F1", "severity": "MAJOR", "problem": "p"}]}
        for args in ((), ("--exclude-own", "all")):
            with self.subTest(args=args):
                r, md = self.digest(res, *args)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertNotIn("Traceback", r.stderr)
                for s in ("a bare string aspect", "a list, not an object", "a bare norm string",
                          "a bare finding string", "[MAJOR] F1"):
                    self.assertIn(s, md)

    def test_bad_input(self):
        bad = self.tmp / "bad.json"
        bad.write_text("not json", encoding="utf-8")
        self.assertEqual(run("digest_result.py", bad).returncode, 2)
        r, _ = self.digest(writing_result(), "--exclude-own", "zz9")
        self.assertIn("does not carry: zz9", r.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
