#!/usr/bin/env python3
"""End-to-end portability test of the research kit (gate G7).

Runs the kit's checks and scripts the way a new project on a new machine would meet them,
with every fixture generated into one temporary directory (tempfile) and nothing read from
any project. Each stage has pass criteria and, where the plan asks for one, a planted
negative control that the check must report.

Stages
  A  static lint: tools/check_portability.py over the plugin (default run, references
     resolved) and its --self-test; control: a temp copy of one plugin file with a planted
     drive path, linted as a plugin of its own, must be reported (and the same copy
     without the plant must not)
  B  reference resolution: part of A's default run; the planted refs fixtures of the
     self-test are recorded here
  C  sync: tools/check_sync.py; controls: a fake home with no install must fail, and the
     same fake home after tools/install.py --home ... --research-home ... --no-cli must
     hold the pointer files, a seeded research-home and a release folder equal to HEAD,
     and pass --skip-installed
  D  script smoke tests in a fresh temp project: an AAAI-like and an ACM-like PDF, a LaTeX
     tree with \\input'd sections, a minimal .docx, a supplement.zip with planted names, an
     unparseable PDF and a UTF-16 text file, against calib_measure, sentence_metrics,
     section_lengths, scan_submission, verify_quotes, own_text and
     digest_result, each with a planted control where the plan asks
  E  workflow dry runs: the venue-review workflows and deep-research's tech-inspiration
     workflow run through node with CHI fixture args and no agent calls; prompts must be
     produced, carry no forbidden token that the args do not carry, and derive their
     enums, thresholds and the plugin and research-home paths from the args
  F  behavioural dry runs as FRESH HEADLESS SESSIONS (only with --with-sessions): three
     `claude -p` runs from empty temp folders outside any project, each given the plugin
     with --plugin-dir (the release folder when this machine has one, else the kit); the
     session transcript must show no read under ~/.claude/projects/ or any 'Some Project
     Evaluation' folder, no canary string that exists only in project memory, and no file
     created
  G  new-machine simulation: git clone the kit, install it into a fake home with a fresh
     research-home and --no-cli, then re-run A and C against the clone; no output may name
     the real kit

Usage:
  python tools/fresh_project_test.py [--stages A,C,D] [--with-sessions] [--date YYYY-MM-DD]
                                     [--kit DIR] [--tmp-root DIR] [--keep] [--out FILE]

Writes the report (a stage table plus every check line) to --out, else to
<research-home>/records/kit-reports/portability-<date>.md (the research-home is the folder
~/.claude/research-home names; with neither the script stops before running, and it never
writes into the kit). Exits 0 only when every stage that ran passed; skipped stages are
listed as skipped. Python 3.10+, pymupdf and pypdf (tools/requirements.txt), node on PATH
for stage E, git for stages C and G, the Claude Code CLI (logged in) for stage F.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import traceback
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import kitlib  # noqa: E402

DEFAULT_KIT = HERE.parent
PLUGIN = kitlib.PLUGIN   # the plugin folder at the kit root: rules/, skills/, scripts/, vendor/
ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
ALL_STAGES = "ABCDEFG"
TITLES = {
    "A": "static lint and self-test",
    "B": "reference resolution",
    "C": "sync (pointer files, research-home, release folder)",
    "D": "script smoke tests in a fresh project",
    "E": "workflow dry runs (node)",
    "F": "fresh headless sessions",
    "G": "new-machine simulation (clone + install into a fake home)",
}
# Stage E: tokens a prompt may carry only when the args carry them (the plan's list, plus any
# drive-letter path). Stage F: strings that exist only in one project's memory.
FORBIDDEN = re.compile(
    r"(?<![A-Za-z])[A-Za-z]:[\\/]|#[0-9]{4}\b|\bICWSM\b", re.I)


def load_canaries() -> tuple:
    """Strings that exist only in this researcher's memory: one per line of the research-home's
    private/canaries.txt, which is never tracked. None on a machine without that file."""
    home = kitlib.research_home(Path.home())
    f = home / "private" / "canaries.txt" if home else None
    if not f or not f.is_file():
        return ()
    return tuple(x.strip() for x in f.read_text(encoding="utf-8").splitlines() if x.strip())


CANARIES = load_canaries()
SESSION_CASES = {
    "chi-kickoff": (
        "You are starting a new research project in this empty directory: a CHI 2027 study of how public "
        "librarians use generative AI for readers advisory (20 interviews plus a log study of a library chat "
        "service). Run /research-sop:kickoff in DRY-RUN mode: read the skill and everything it tells you to "
        "read, walk every step through idea-evaluator's distillation, but do not create or modify any file. Report: "
        "(1) every file you read, with full paths; (2) every question you would ask the user, mapped to the "
        "project-profile field it fills; (3) what you would record for CHI in project profile §venue_profiles, where CHI's calibration status is read, and what "
        "\"uncalibrated\" permits; (4) what you would write into RESEARCH_STATUS.md; (5) any instruction that "
        "pointed to a file that does not exist or to information you could not find."),
    "econ-step0": (
        "New project in this empty directory: an econometric study of how rent-control votes change "
        "apartment listings, for an urban economics journal. Run idea-evaluator's "
        "distillation in dry-run mode: read what the skill tells you to read, produce the distillation block (choose-and-freeze.md section 4) "
        "block, do not create or modify any file. Report every file you read with full paths, every question "
        "you would ask, and which of your own earlier papers (if any) the overlap check found and where you "
        "found that information."),
    "plain-writing": (
        "There is no research project here. I want to draft the Introduction of a 10-page conference paper on "
        "municipal data licensing for a venue with no profile in the kit. Use the is-academic-writer skill in "
        "dry-run mode: read what it tells you to read, then report the load set you would use, what ceilings "
        "or budgets you would apply and how you would grade them without a venue profile, and every file you "
        "read with full paths. Do not create or modify any file."),
}


# ---------------------------------------------------------------- bookkeeping
class Stage:
    def __init__(self, key: str):
        self.key = key
        self.title = TITLES[key]
        self.lines: list[str] = []
        self.status = "pass"
        self.note = ""

    def check(self, ok: bool, msg: str) -> bool:
        self.lines.append(("PASS " if ok else "FAIL ") + msg)
        if not ok:
            self.status = "fail"
        return ok

    def info(self, msg: str) -> None:
        self.lines.append("note " + msg)

    def skip(self, why: str) -> None:
        self.status = "skipped"
        self.note = why

    def evidence(self) -> str:
        if self.status == "skipped":
            return self.note
        fails = [ln[5:] for ln in self.lines if ln.startswith("FAIL")]
        passes = sum(ln.startswith("PASS") for ln in self.lines)
        if fails:
            return "%d check(s) failed: %s" % (len(fails), "; ".join(fails[:3]))
        return self.note or ("%d checks passed" % passes)


def run(cmd: list, cwd: Path | None = None, timeout: int = 600, input_text: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run([str(c) for c in cmd], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", env=ENV, cwd=str(cwd) if cwd else None, timeout=timeout,
                          input=input_text)


def py(script: Path, *args, cwd: Path | None = None, timeout: int = 600) -> subprocess.CompletedProcess:
    return run([sys.executable, script, *args], cwd=cwd, timeout=timeout)


def tail(text: str, n: int = 200) -> str:
    return text.strip().replace("\n", " | ")[-n:]


# ---------------------------------------------------------------- fixtures (stage D)
# The fixture prose describes a fictional city bus network.
ABSTRACT = ("We compare automatic passenger counts with the published timetable of a city bus network. The "
            "share of late trips rose from 12.5% to 31.2% over ten years. The two sources agree on the busiest "
            "routes. They differ on the night routes, which the timetable lists but rarely serves.")
INTRO = ("City buses carry most trips in many mid-sized towns. We study how passenger counts on a synthetic "
         "network compare with its published timetable over ten years.")
RELATED = ("Prior work has measured ridership with automatic counters in several cities. Few studies compare "
           "counts with a timetable, and none does so for night routes.")
LONG_SENTENCE = ("Because the night routes carry few riders and the counters on those routes were replaced twice "
                 "during the study period, the late-trip share on them is measured with less precision than on "
                 "the daytime routes, and the yearly figures for them should be read with that caveat in mind.")
RESULTS = ("The share of late trips rose from 12.5% to 31.2% (95% CI 28.1 to 34.0) across 1,204 trips, with 204, "
           "311, 402, 517 and 612 trips in the five yearly waves, as Table 1 shows. " + LONG_SENTENCE +
           " The counters agreed with the drivers' logs on 48 of the 60 routes.")
DISCUSSION = ("The comparison did not find a gap in the published timetable. The result suggests that the two "
              "sources agree on the busiest routes, not on the night routes.")
FIG1 = "Figure 1: Share of late trips per yearly wave, with the published timetable shown for comparison."
TAB1 = "Table 1: Trips per wave and share of late trips."
REFS = ["Doe, J. 2020. A study of timetables. Journal of Tests 1(2): 3-4.",
        "Roe, R. 2021. Passenger counts and their riders. In Proceedings of Tests, 10-20.",
        "Poe, E. 2019. Timetables over ten years. Review of Tests 4: 1-9.",
        "Moe, M. 2022. Counting the night routes of a network. Tests Quarterly 7(1): 44-60.",
        "Zoe, Z. 2023. A second study of counts and timetables. Journal of Tests 3(1): 5-9."]
PLANTED_QUOTE = "The two sources agree on the busiest routes."
SURNAME = "Okonkwo"        # the planted author surname (run.log, the UTF-16 file)
NAME_IN_FILE = "Doe"       # the planted surname in a member file name (Doe_analysis.sh)

W, H = 612.0, 792.0
FS = 9.0
LEAD = FS * 1.3
TOP, BOTTOM = 72.0, 690.0


class Flow:
    """Places text line by line into one or two columns of a PDF (pymupdf)."""

    def __init__(self, two_col: bool = True, running_head: str | None = None):
        import pymupdf
        self.doc = pymupdf.open()
        self.cols = [(54.0, 300.0), (312.0, 558.0)] if two_col else [(72.0, 540.0)]
        self.head = running_head
        self.pno = 0
        self.new_page()

    def _furniture(self):
        self.page.insert_text((W / 2, H * 0.955), str(self.pno), fontsize=8)
        if self.head:
            self.page.insert_text((72, H * 0.035), self.head, fontsize=7)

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

    def add(self, text: str, bold: bool = False, size: float = FS, gap: float = 1.6):
        x0, x1 = self.cols[self.col]
        lines = textwrap.wrap(text, int((x1 - x0) / (size * 0.52))) or [text]
        if self.y + len(lines) * LEAD > BOTTOM:
            self.next_col()
            x0, x1 = self.cols[self.col]
        for ln in lines:
            self.y += LEAD
            self.page.insert_text((x0, self.y), ln, fontsize=size, fontname="hebo" if bold else "helv")
        self.y += gap * size

    def save(self, path: Path):
        self._furniture()
        self.doc.save(str(path))
        self.doc.close()


def aaai_pdf(path: Path) -> None:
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
    f.add(FIG1)
    f.add(TAB1)
    f.add("4 Discussion", bold=True)
    f.add(DISCUSSION)
    f.next_col()
    f.add("References", bold=True)
    for i in range(8):
        f.add(REFS[i % len(REFS)], gap=0.6)
    f.new_page()
    f.add("Paper Checklist", bold=True)
    f.add("1. For most authors... (a) Would answering this research question advance science? Yes.")
    f.save(path)


def acm_pdf(path: Path) -> None:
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
    f.add(TAB1)
    f.add("4 DISCUSSION", bold=True)
    f.add(DISCUSSION)
    f.add("REFERENCES", bold=True)
    for r in REFS:
        f.add(r, gap=0.6)
    f.add("A APPENDIX", bold=True)
    f.add("Table 2: An appendix table caption.")
    f.save(path)


def plain_pdf(path: Path) -> None:
    """The control for calib_measure: prose with no heading at all."""
    f = Flow(two_col=False)
    for _ in range(4):
        f.add(INTRO)
    f.save(path)


def tex(s: str) -> str:
    return s.replace("%", "\\%")


def latex_tree(root: Path, missing_input: bool = False) -> Path:
    """main.tex with \\input'd sections, an abstract environment, hard-wrapped hedges and a
    numeric line in the middle of a Results sentence."""
    (root / "sections").mkdir(parents=True, exist_ok=True)
    main = root / ("main-missing.tex" if missing_input else "main.tex")
    extra = "\\input{sections/nothere}\n" if missing_input else ""
    main.write_text(
        "\\documentclass{article}\n\\usepackage{graphicx}\n\\begin{document}\n\\title{A Synthetic Study}\n"
        "\\maketitle\n\\begin{abstract}\n%s\n\\end{abstract}\n%s\\input{sections/intro}\n"
        "\\input{sections/results}\n\\input{sections/discussion}\n\\end{document}\n" % (tex(ABSTRACT), extra),
        encoding="utf-8")
    (root / "sections" / "intro.tex").write_text(
        "\\section{Introduction}\n%s %% a comment that must not count\n%s\n" % (INTRO, RELATED), encoding="utf-8")
    (root / "sections" / "results.tex").write_text(
        "\\section{Results}\n"
        "The share of late trips rose from 12.5\\% to 31.2\\% across 1,204 trips. Model A scored 0.42 "
        "(95\\% CI 0.38-0.46) and Model B 0.31 (0.27-0.35),\n"
        "0.28 (0.24-0.33) and 0.19 (0.15-0.22)\n"
        "for the two remaining models, as Table 1 shows.\n" + LONG_SENTENCE + "\n"
        "\\begin{figure}\\centering\\caption{Share of late trips per wave.}\\end{figure}\n",
        encoding="utf-8")
    (root / "sections" / "discussion.tex").write_text(
        "\\section{Discussion}\n%s\nThe effect may\nperhaps hold on other networks, and we do not\n"
        "claim that it is causal.\n" % DISCUSSION, encoding="utf-8")
    return main


DOCX_TYPES = ('<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
              '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
              '<Default Extension="xml" ContentType="application/xml"/>'
              '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
              '</Types>')
DOCX_RELS = ('<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
             '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
             '</Relationships>')
WNS = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


def make_docx(path: Path, paras: list[tuple[str | None, str]]) -> None:
    body = []
    for style, text in paras:
        ppr = '<w:pPr><w:pStyle w:val="%s"/></w:pPr>' % style if style else ""
        body.append('<w:p>%s<w:r><w:t xml:space="preserve">%s</w:t></w:r></w:p>' % (ppr, text))
    doc = '<?xml version="1.0" encoding="UTF-8"?><w:document %s><w:body>%s</w:body></w:document>' % (WNS, "".join(body))
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("[Content_Types].xml", DOCX_TYPES)
        z.writestr("_rels/.rels", DOCX_RELS)
        z.writestr("word/document.xml", doc)


def digest_fixture() -> dict:
    """A writing-calibration result with one own draft, as the workflow writes it."""
    return {
        "cards": [{"paper": "src1: Doe 2020", "paper_type": "An audit.", "closeness_to_own": "Close to a1.",
                   "borrowable": [{"target": "a1", "aspect": "x", "move": "m", "source_quote": "q"}]}],
        "missing": [],
        "aspects": [{"aspect": "abs", "title": "Title and abstract", "verified": {
            "aspect": "abs",
            "check_log": [{"item_id": "M9", "item_type": "move", "verdict": "dropped", "reason": "one paper"}],
            "quotes_checked": 2, "quotes_failed": [],
            "summary": "Checked. Draft a1 differs.",
            "norms": [{"id": "N1", "norm": "Abstracts run under 250 words.", "papers": ["src1"], "count": 1,
                       "counterexamples": [], "evidence": [{"paper": "src1", "quote": "calibration evidence"}]}],
            "free_variables": [{"dimension": "title form", "spread": "varies", "papers": ["src1"]}],
            "bar_table": [{"axis": "length", "calibration_practice": "under 250", "own_a1": "a1 runs long",
                           "gap": "a1 should cut", "norm_or_free": "norm"}],
            "moves": [{"id": "M1", "target": "a1", "priority": "high", "move": "Rewrite the a1 opening sentence.",
                       "calibration_example": [{"paper": "src1", "quote": "calibration example one"}],
                       "own_location": "abstract S1", "own_quote": "the draft opening words",
                       "effect": "shorter", "cost": "none", "risk": "low"},
                      {"id": "M2", "target": "general", "priority": "low", "move": "Name the stake early.",
                       "calibration_example": [], "effect": "clearer", "cost": "none", "risk": "low"}],
            "skill_amendments": []}}],
        "critic": {"missing_aspects": [], "contradictions": [], "weakest_claims": [],
                   "top_ten": [{"rank": 1, "lesson": "Lesson for a1.", "target": "a1", "source_aspect": "abs"}],
                   "overall": "Fine."},
        "derived": {"workflow": "venue-writing-calibration", "venue": "CHI", "own_keys": ["a1"],
                    "bar_columns": ["axis", "calibration_practice", "own_a1", "gap", "norm_or_free"],
                    "targets": ["a1"]},
    }


def splitter_version(kit: Path) -> str:
    src = (kit / PLUGIN / "scripts" / "textsplit.py").read_text(encoding="utf-8")
    m = re.search(r'^SPLITTER_VERSION\s*=\s*"([^"]+)"', src, re.M)
    return m.group(1) if m else ""


# ---------------------------------------------------------------- stage A and B
LINT_SUMMARY = re.compile(r"(\d+) files scanned; (\d+) violation\(s\)")
SELFTEST_SUMMARY = re.compile(r"self-test: (\d+) fixture files, (\d+) failure\(s\)")


def lint(kit: Path, *extra, tools_kit: Path | None = None) -> tuple[subprocess.CompletedProcess, int | None]:
    """Run check_portability.py of `tools_kit` (default: `kit` itself) over `kit`."""
    r = py((tools_kit or kit) / "tools" / "check_portability.py", "--kit", kit, *extra, cwd=kit)
    m = LINT_SUMMARY.search(r.stdout)
    return r, (int(m.group(2)) if m else None)


def stage_a(ctx: dict, st: Stage) -> None:
    kit = ctx["kit"]
    r, n = lint(kit)
    st.check(r.returncode == 0 and n == 0, "check_portability.py (references resolved): exit %d, %s violation(s)"
             % (r.returncode, n if n is not None else "unparsed"))
    if n:
        st.info(tail(r.stdout, 600))
    rs = py(kit / "tools" / "check_portability.py", "--kit", kit, "--self-test", cwd=kit)
    m = SELFTEST_SUMMARY.search(rs.stdout)
    ctx["selftest"] = (rs, m)
    st.check(rs.returncode == 0 and m is not None and int(m.group(2)) == 0,
             "--self-test: exit %d, %s" % (rs.returncode, m.group(0) if m else tail(rs.stdout + rs.stderr)))
    # negative control: one plugin file copied into a plugin folder of its own, with a planted drive path
    src = kit / PLUGIN / "skills" / "venue-review" / "SKILL.md"
    for planted in (False, True):
        fake = ctx["tmp"] / ("lint-control-%s" % ("planted" if planted else "clean"))
        dst = fake / PLUGIN / "skills" / "venue-review" / "SKILL.md"
        dst.parent.mkdir(parents=True)
        lines = src.read_text(encoding="utf-8").splitlines()
        if planted:
            lines.insert(1, "Keep the working copy in D:\\research\\notes\\kit.md until the release.")
        dst.write_text("\n".join(lines) + "\n", encoding="utf-8")
        rc, nc = lint(fake, "--no-refs", "--no-leaks", "--roots", PLUGIN, tools_kit=kit)
        hit = re.search(r"SKILL\.md:2: \[drive_path\]", rc.stdout) is not None
        if planted:
            st.check(rc.returncode == 1 and hit and nc == 1,
                     "control: the planted drive path in a temp copy of %s/skills/venue-review/SKILL.md is reported "
                     "(exit %d, %s violation(s), drive_path at line 2: %s)" % (PLUGIN, rc.returncode, nc, hit))
        else:
            st.check(rc.returncode == 0 and nc == 0,
                     "control: the same copy without the plant lints clean in the temp kit (exit %d, %s violation(s))"
                     % (rc.returncode, nc))


def stage_b(ctx: dict, st: Stage) -> None:
    kit = ctx["kit"]
    if "selftest" not in ctx:
        rs = py(kit / "tools" / "check_portability.py", "--kit", kit, "--self-test", cwd=kit)
        ctx["selftest"] = (rs, SELFTEST_SUMMARY.search(rs.stdout))
    rs, m = ctx["selftest"]
    fixtures = sorted((kit / "tools" / "fixtures" / "planted").glob("refs*.md"))
    expects = 0
    for f in fixtures:
        expects += len(re.findall(r"<!-- expect: dangling_(?:path|anchor)", f.read_text(encoding="utf-8")))
    st.check(len(fixtures) >= 1 and expects > 0,
             "planted reference fixtures present: %s with %d dangling_path/dangling_anchor expectations"
             % (", ".join(f.name for f in fixtures), expects))
    st.check(m is not None and int(m.group(2)) == 0,
             "the self-test resolves them with 0 failures (%s)" % (m.group(0) if m else "no summary"))
    st.note = ("covered by A: the default lint resolves paths, anchors, profile anchors and CONTRACT section 4 "
               "tools; %d planted dangling references fire in the self-test" % expects)


# ---------------------------------------------------------------- stage C
SYNC_SUMMARY = re.compile(r"check_sync: (\d+) pass, (\d+) fail")


def head_sha(kit: Path) -> str:
    return run(["git", "rev-parse", "HEAD"], cwd=kit).stdout.strip()


def check_installed(st: Stage, kit: Path, home: Path, rh: Path, where: str) -> None:
    """What tools/install.py --home <fake> --research-home <rh> --no-cli leaves: the two pointer
    files, a seeded research-home and a release folder that is an unedited export of the kit's HEAD."""
    cd = kitlib.claude_dir(home)
    kr = cd / kitlib.KIT_POINTER
    st.check(kr.exists() and Path(kr.read_text(encoding="utf-8").strip()).resolve() == kit.resolve(),
             "%s: the fake home's kit-root names the kit" % where)
    hp = cd / kitlib.HOME_POINTER
    st.check(hp.exists() and Path(hp.read_text(encoding="utf-8").strip()).resolve() == rh.resolve(),
             "%s: the fake home's research-home pointer names the research-home given" % where)
    missing = [n for n in ("researcher.md", "preferences.md") if not (rh / n).is_file()] \
        + [d + "/" for d in kitlib.HOME_FOLDERS if not (rh / d).is_dir()]
    st.check(not missing, "%s: the research-home is seeded with its files and folders%s"
             % (where, "" if not missing else " (missing: %s)" % ", ".join(missing)))
    rel = kitlib.release_dir(home)
    sha = kitlib.release_commit(rel)
    st.check(sha is not None and sha == head_sha(kit),
             "%s: the release folder names the kit's HEAD commit (%s)" % (where, (sha or "no stamp")[:10]))
    diff = kitlib.release_diff(kit, rel, "HEAD") if sha else ["no release folder"]
    st.check(not diff, "%s: the release folder equals HEAD under %s%s"
             % (where, ", ".join(kitlib.RELEASE_PATHS), "" if not diff else "; differs: " + ", ".join(diff[:3])))


def stage_c(ctx: dict, st: Stage) -> None:
    kit = ctx["kit"]
    if not shutil.which("git"):
        st.skip("git is not on PATH")
        return
    # negative control: a fake home with nothing installed must fail
    home = ctx["tmp"] / "home-c"
    home.mkdir()
    r0 = py(kit / "tools" / "check_sync.py", "--kit", kit, "--home", home, "--skip-installed", cwd=kit)
    st.check(r0.returncode == 1 and "FAIL ~/.claude/%s names" % kitlib.KIT_POINTER in r0.stdout,
             "control: an empty fake home fails the pointer-file rows (exit %d)" % r0.returncode)
    # then a fake install into it must pass --skip-installed
    rh = ctx["tmp"] / "research-home-c"
    ri = py(kit / "tools" / "install.py", "--home", home, "--research-home", rh, "--no-cli", cwd=kit)
    st.check(ri.returncode == 0, "install.py --home <fake> --research-home <tmp> --no-cli: exit %d%s"
             % (ri.returncode, "" if ri.returncode == 0 else " " + tail(ri.stdout + ri.stderr, 300)))
    check_installed(st, kit, home, rh, "after the install")
    r1 = py(kit / "tools" / "check_sync.py", "--kit", kit, "--home", home, "--skip-installed", cwd=kit)
    m1 = SYNC_SUMMARY.search(r1.stdout)
    st.check(r1.returncode == 0 and m1 is not None and int(m1.group(2)) == 0,
             "check_sync.py --home <fake> --skip-installed after the install: exit %d, %s"
             % (r1.returncode, m1.group(0) if m1 else tail(r1.stdout + r1.stderr)))
    if r1.returncode:
        st.info(tail("\n".join(ln for ln in r1.stdout.splitlines() if ln.startswith("FAIL")), 600))


# ---------------------------------------------------------------- stage D
def stage_d(ctx: dict, st: Stage) -> None:
    kit = ctx["kit"]
    wr = kit / PLUGIN / "scripts"
    vr = kit / PLUGIN / "scripts"
    proj = ctx["tmp"] / "proj"
    proj.mkdir()
    before = run(["git", "status", "--porcelain", "--ignored=no"], cwd=kit).stdout if shutil.which("git") else ""

    # fixtures
    aaai_pdf(proj / "aaai.pdf")
    acm_pdf(proj / "acm.pdf")
    plain_pdf(proj / "plain.pdf")
    main_tex = latex_tree(proj / "latex")
    main_missing = latex_tree(proj / "latex", missing_input=True)
    docx = proj / "paper.docx"
    make_docx(docx, [("Title", "Synthetic Paper"), ("Heading1", "Introduction"), (None, INTRO),
                     ("Heading1", "Limitations"),
                     (None, "It is possible that the sample is biased. The sample covers three cities.")])
    pkg = proj / "package"
    pkg.mkdir()
    with zipfile.ZipFile(pkg / "supplement.zip", "w") as z:
        z.writestr("code/run.log", "2026-09-01 12:00 job 42 started by user %s on node7\n" % SURNAME.lower())
        z.writestr("code/%s_analysis.sh" % NAME_IN_FILE, "echo done\n")
    (pkg / "broken.pdf").write_bytes(b"%PDF-1.4\n garbage by " + SURNAME.encode() + b"\n%%EOF\n")
    (pkg / "notes-utf16.txt").write_bytes(("Collected by %s in 2025.\n" % SURNAME).encode("utf-16"))
    clean = proj / "clean-package"
    clean.mkdir()
    (clean / "README").write_text("Run the notebook to rebuild the tables.\n", encoding="utf-8")
    (proj / "source.txt").write_text(ABSTRACT + "\n\n" + RESULTS + "\n", encoding="utf-8")
    budget = proj / "budget.json"
    budget.write_text(json.dumps({"sections": {"intro": {"budget": 40}}, "total_words": 7000}), encoding="utf-8")
    sv = splitter_version(kit)
    ceilings = proj / "ceilings.json"
    ceilings.write_text(json.dumps({"ceilings": {"splitter": sv, "number_density_max": 0.1,
                                                 "five_number_share_max": 0.16, "body_over40_max": 0.01}}),
                        encoding="utf-8")
    st.info("fixtures generated in the temp project: aaai.pdf, acm.pdf, plain.pdf, latex/ (main.tex + 3 inputs), "
            "paper.docx, package/ (supplement.zip, broken.pdf, notes-utf16.txt), source.txt")

    # calib_measure
    r = py(vr / "calib_measure.py", "--pdf", "aaai=aaai.pdf", "--pdf", "acm=acm.pdf", "--out", "calib.json", cwd=proj)
    data = json.loads((proj / "calib.json").read_text(encoding="utf-8")) if (proj / "calib.json").exists() else {}
    docs = {d["key"]: d for d in data.get("documents", [])}
    st.check(r.returncode == 0 and set(docs) == {"aaai", "acm"}, "calib_measure.py on both PDFs: exit %d" % r.returncode)
    for key in ("aaai", "acm"):
        d = docs.get(key, {})
        found = d.get("found", {})
        refs = d.get("refs") or {}
        ok = all(found.get(k) for k in ("abstract", "body", "references")) and refs.get("end_page") is not None \
            and (d.get("coverage") or 0) >= 0.85
        st.check(ok, "calib_measure %s: profile %s, abstract %s, body %s, references %s, refs end page %s, coverage %s"
                 % (key, d.get("profile_used"), found.get("abstract"), found.get("body"), found.get("references"),
                    refs.get("end_page"), d.get("coverage")))
    r = py(vr / "calib_measure.py", "--pdf", "x=plain.pdf", "--out", "calib-plain.json", cwd=proj)
    st.check(r.returncode == 1 and "!!!" in r.stdout,
             "control: a PDF without headings makes calib_measure exit 1 with a boundary warning (exit %d)" % r.returncode)

    # sentence_metrics
    r = py(wr / "sentence_metrics.py", "--in", "aaai.pdf", "--json", "sm-aaai.json", cwd=proj)
    sm = json.loads((proj / "sm-aaai.json").read_text(encoding="utf-8")) if (proj / "sm-aaai.json").exists() else {}
    res = (sm.get("sections") or {}).get("results") or {}
    st.check(r.returncode == 0 and "descriptive only" in r.stdout,
             "sentence_metrics.py without a budget prints 'descriptive only' (exit %d)" % r.returncode)
    st.check(res.get("share_5plus_numbers", 0) > 0 and res.get("share_over40", 0) > 0,
             "sentence_metrics on the AAAI PDF: Results share over 40 = %s, share with 5+ numbers = %s"
             % (res.get("share_over40"), res.get("share_5plus_numbers")))
    r = py(wr / "sentence_metrics.py", "--in", main_tex, "--budget", ceilings, "--json", "sm-tex.json", cwd=proj)
    smt = json.loads((proj / "sm-tex.json").read_text(encoding="utf-8")) if (proj / "sm-tex.json").exists() else {}
    status = {c["key"]: c["status"] for c in smt.get("checks", [])}
    dropped = (smt.get("dropped") or {}).get("results") or {}
    st.check(r.returncode == 0 and smt.get("comparable") is True and status.get("number_density_max") == "OVER"
             and status.get("five_number_share_max") == "OVER" and status.get("body_over40_max") == "OVER",
             "control: against a low budget the LaTeX draft is OVER on number density, the 5+ share and the over-40 "
             "share (%s)" % status)
    st.check(dropped.get("lines") == 0 and ((smt.get("sections") or {}).get("results") or {}).get("numbers_per_sentence", 0) >= 3,
             "the numeric line in the middle of a Results sentence is kept in the .tex draft (results lines dropped: %s, "
             "numbers per sentence %s)" % (dropped.get("lines"), ((smt.get("sections") or {}).get("results") or {}).get("numbers_per_sentence")))

    # section_lengths
    r = py(wr / "section_lengths.py", docx, cwd=proj)
    st.check(r.returncode == 0 and "Limitations" in r.stdout, "section_lengths.py on the .docx lists Limitations (exit %d)" % r.returncode)
    r = py(wr / "section_lengths.py", main_tex, "--budget", budget, cwd=proj)
    st.check(r.returncode == 0 and "Abstract" in r.stdout and "Introduction" in r.stdout and "Results" in r.stdout
             and "not found" not in r.stdout + r.stderr and "-> ok" in r.stdout,
             "section_lengths.py on main.tex follows the three inputs and the abstract environment (total vs limit -> ok)")
    r = py(wr / "section_lengths.py", main_missing, "--budget", budget, cwd=proj)
    st.check("input not found" in r.stderr and "UNDERCOUNT" in r.stdout,
             "control: a missing \\input is reported and the total is marked UNDERCOUNT")

    # scan_submission
    r = py(wr / "scan_submission.py", "package", "--authors", "%s,%s" % (SURNAME, NAME_IN_FILE), cwd=proj)
    out = r.stdout
    st.check(r.returncode == 2, "scan_submission.py on the package exits non-zero (exit %d: findings plus an unscanned item)" % r.returncode)
    st.check("supplement.zip!/code/run.log:1" in out and "[author name]" in out,
             "the planted surname in the zip member run.log is reported")
    st.check("[author name in file name]" in out and "%s_analysis.sh" % NAME_IN_FILE in out,
             "the surname in the member file name %s_analysis.sh is reported" % NAME_IN_FILE)
    st.check(any("notes-utf16.txt" in ln and "[author name]" in ln for ln in out.splitlines()),
             "the surname in the UTF-16 text file is reported")
    st.check(any("UNSCANNED" in ln and "broken.pdf" in ln for ln in out.splitlines()),
             "the unparseable PDF is reported UNSCANNED")
    st.check(not any(ln.startswith("CLEAN:") for ln in out.splitlines()), "no CLEAN line is printed for the package")
    r = py(wr / "scan_submission.py", "clean-package", "--authors", SURNAME, cwd=proj)
    st.check(r.returncode == 0 and "CLEAN:" in r.stdout, "control: a clean folder exits 0 with a CLEAN line")

    # verify_quotes
    quotes = proj / "quotes.json"
    quotes.write_text(json.dumps([{"key": "src", "quote": PLANTED_QUOTE, "id": "planted"},
                                  {"key": "src", "quote": "Riders abandoned the network entirely after the redesign.",
                                   "id": "missing"}]), encoding="utf-8")
    r = py(vr / "verify_quotes.py", "--text", "src=source.txt", "--quotes", quotes, "--json", "vq.json", cwd=proj)
    vq = json.loads((proj / "vq.json").read_text(encoding="utf-8")) if (proj / "vq.json").exists() else {}
    levels = {x.get("id"): x.get("level") for x in vq.get("results", [])}
    st.check(levels.get("planted") == "FOUND", "verify_quotes.py finds the planted quote (level %s)" % levels.get("planted"))
    st.check(r.returncode == 1 and levels.get("missing") == "NOT_FOUND",
             "control: an invented quote is NOT_FOUND and the exit code is 1 (exit %d)" % r.returncode)

    # own_text
    r = py(vr / "own_text.py", "--tex-root", "latex", "--out", "own.txt", cwd=proj)
    own = (proj / "own.txt").read_text(encoding="utf-8") if (proj / "own.txt").exists() else ""
    st.check(r.returncode == 0 and "# Abstract" in own and INTRO in own and "Model A scored" in own
             and "did not find a gap" in own and "# Appendix: figure and table captions" in own
             and "input not found" not in r.stderr,
             "own_text.py builds the text from the \\input tree (abstract, three sections, captions)")

    # digest_result
    rf = proj / "result.json"
    rf.write_text(json.dumps(digest_fixture()), encoding="utf-8")
    r = py(vr / "digest_result.py", rf, "--out", "digest.md", cwd=proj)
    md = (proj / "digest.md").read_text(encoding="utf-8") if (proj / "digest.md").exists() else ""
    st.check(r.returncode == 0 and "# Digest: venue-writing-calibration (CHI)" in md and "Abstracts run under 250 words." in md
             and "the draft opening words" in md, "digest_result.py reads the fixture result JSON (exit %d)" % r.returncode)
    r = py(vr / "digest_result.py", rf, "--out", "digest-calib.md", "--exclude-own", "all", cwd=proj)
    md2 = (proj / "digest-calib.md").read_text(encoding="utf-8") if (proj / "digest-calib.md").exists() else ""
    st.check(r.returncode == 0 and "the draft opening words" not in md2 and "own_a1" not in md2 and "Lesson for" not in md2,
             "control: --exclude-own all drops the own-draft text from the digest")

    if shutil.which("git"):
        after = run(["git", "status", "--porcelain", "--ignored=no"], cwd=kit).stdout
        st.check(after == before, "the kit's git status is unchanged by the smoke tests (nothing written into the kit)")


# ---------------------------------------------------------------- stage E
HARNESS = r"""
import { readFileSync } from 'node:fs'
const [script, argsFile] = process.argv.slice(2)
const body = readFileSync(script, 'utf8').replace(/^export const meta/m, 'const meta')
const args = JSON.parse(readFileSync(argsFile, 'utf8'))
const calls = []
const agent = async (prompt, opts = {}) => { throw new Error('agent() called in a dry run: ' + (opts.label || '')) }
const parallel = async thunks => Promise.all(thunks.map(t => t().catch(() => null)))
const pipeline = async (items, ...stages) => Promise.all(items.map(async (item, i) => {
  let r = item
  for (const [k, s] of stages.entries()) {
    try { r = await s(k === 0 ? item : r, item, i) } catch (e) { return null }
    if (r == null) return null
  }
  return r
}))
const logs = []
const Fn = Object.getPrototypeOf(async function () {}).constructor
try {
  const run = new Fn('args', 'agent', 'parallel', 'pipeline', 'phase', 'log', 'budget', 'workflow', body)
  const out = await run(args, agent, parallel, pipeline, () => {}, m => logs.push(m), { total: null }, null)
  console.log(JSON.stringify({ ok: true, out, calls, logs }))
} catch (e) {
  console.log(JSON.stringify({ ok: false, error: String(e && e.message || e), calls, logs }))
}
"""


def stage_e(ctx: dict, st: Stage) -> None:
    node = shutil.which("node")
    if not node:
        st.skip("node is not on PATH")
        return
    kit = ctx["kit"]
    wf = kit / PLUGIN / "skills" / "venue-review" / "workflows"
    ti = kit / PLUGIN / "skills" / "deep-research" / "workflows"
    edir = ctx["tmp"] / "e"
    edir.mkdir()
    (edir / "harness.mjs").write_text(HARNESS, encoding="utf-8")
    # The example args name `<research-home>` and `<plugin>`; the dry run reads them as the fixture
    # research-home (a project-relative folder, so no drive path enters a prompt) and the default
    # plugin_root, the fixed release folder.
    home_fix = "research-home-fixture"
    default_plugin = "~/.claude/research-kit/%s" % PLUGIN
    (edir / home_fix).mkdir()
    # fixture researcher and project profile files (the dry run names them, never reads them)
    (edir / home_fix / "researcher.md").write_text(
        "# Researcher profile\n\n## Identity\n\nA. Researcher; Example University; English.\n\n## Own papers\n\n"
        "| key | title | venue | status |\n|---|---|---|---|\n| bus2026 | A synthetic bus study | CHI | in design |\n",
        encoding="utf-8")
    (edir / "RESEARCH_STATUS.md").write_text(
        "# Research status\n\n## Project profile\n\nproject_key: bus-network\none_line: passenger counts vs timetable\n"
        "paradigm: mixed\nvenue_chain: CHI\n", encoding="utf-8")
    n = 0

    def dry(script: Path, args: dict) -> dict:
        nonlocal n
        n += 1
        f = edir / ("args-%d.json" % n)
        f.write_text(json.dumps(args), encoding="utf-8")
        p = run([node, edir / "harness.mjs", script, f], cwd=edir, timeout=120)
        if p.returncode != 0:
            return {"ok": False, "error": tail(p.stderr)}
        return json.loads(p.stdout)

    def allowed_tokens(args: dict) -> set:
        return {m.group(0).lower() for m in FORBIDDEN.finditer(json.dumps(args))}

    def common(name: str, r: dict, args: dict, expected_prompts: int | None = None) -> dict | None:
        if not st.check(r.get("ok") is True and r.get("calls") == [] and (r.get("out") or {}).get("dry_run") is True,
                        "%s: dry run completes with no agent call (%s)" % (name, r.get("error", "ok"))):
            return None
        out = r["out"]
        prompts = out.get("prompts") or []
        st.check(len(prompts) > 0 and (expected_prompts is None or len(prompts) == expected_prompts),
                 "%s: %d prompt(s) produced%s" % (name, len(prompts), "" if expected_prompts is None else " (expected %d)" % expected_prompts))
        st.check(all(p.get("schema") in (out.get("schemas") or {}) for p in prompts), "%s: every prompt names a schema the run defines" % name)
        allow = allowed_tokens(args)
        hits = []
        for p in prompts:
            for m in FORBIDDEN.finditer(p.get("prompt", "")):
                if m.group(0).lower() not in allow:
                    hits.append("%s: %s" % (p.get("label"), p["prompt"][max(0, m.start() - 40):m.end() + 20].replace("\n", " ")))
        st.check(not hits, "%s: 0 forbidden tokens in the prompts (drive paths, project names, ids, venues, data words)%s"
                 % (name, "" if not hits else "; hits: " + " | ".join(hits[:3])))
        return out

    # The session passes the worker table as args.workers (the workflow READMEs, Runtime).
    workers = json.loads((kit / PLUGIN / "rules" / "workers.json").read_text(encoding="utf-8"))

    def load(path: Path) -> dict:
        text = path.read_text(encoding="utf-8").replace("<research-home>", home_fix).replace("<plugin>", default_plugin)
        args = json.loads(text)
        args["workers"] = workers
        return args

    def models_ok(name: str, key: str, out: dict, kind_of) -> None:
        """Every prompt names the model workers.json gives its call kind; none inherits."""
        bad = []
        for p in out.get("prompts") or []:
            kind = kind_of(p["label"])
            want = workers["classes"][workers["workflows"][key][kind]]["model"]
            if not p.get("model") or p.get("model") != want:
                bad.append("%s: %r, expected %r" % (p["label"], p.get("model"), want))
        st.check(not bad, "%s: every prompt runs on its call kind's class model from rules/workers.json%s"
                 % (name, "" if not bad else "; " + "; ".join(bad[:3])))

    calib_kind = lambda label: label.split(":")[0]

    # writing-calibration: CHI, 2 papers, own = []
    args = load(wf / "writing-calibration.args.example.json")
    st.check(args["venue"]["name"] == "CHI" and len(args["papers"]) == 2 and args["own"] == [] and "digest" not in args,
             "writing-calibration fixture args: venue CHI, 2 papers, own = [], no digest")
    # per paper a reader and a quote check; per aspect a synthesizer, its quote check, a checker
    # and a final quote check; one critic
    out = common("writing-calibration", dry(wf / "writing-calibration.js", args), args, 2 * 2 + 3 * 4 + 1)
    if out:
        models_ok("writing-calibration", "writing-calibration", out, calib_kind)
        quotes = [p for p in out["prompts"] if p["label"].startswith("quotes:")]
        st.check(len(quotes) == 2 + 3 + 3 and all(p.get("class") == "fetch" and "/scripts/verify_quotes.py" in p["prompt"]
                                                  and args["out_dir"] + "/quote-checks/" in p["prompt"] for p in quotes),
                 "writing-calibration: the quotes step runs verify_quotes.py in the fetch class, writing under out_dir")
        ver = next((p["prompt"] for p in out["prompts"] if p["label"].startswith("verify:")), "")
        st.check("Do not re-check a quote the script found" in ver,
                 "writing-calibration: the checker reads only the quotes the script flagged")
        d = out["derived"]
        norms = d.get("norms") or []
        st.check(d.get("targets") == ["general"] and d.get("bar_columns") == ["axis", "calibration_practice", "gap", "norm_or_free"],
                 "writing-calibration: targets = [general] and the bar columns carry no own column with own = []")
        st.check(norms and all(nm["threshold"] == math.floor(2 * nm["applicable"] / 3) for nm in norms),
                 "writing-calibration: threshold = floor(2n/3) on every axis (%s)"
                 % ", ".join("%s %d/%d" % (nm["aspect"], nm["threshold"], nm["applicable"]) for nm in norms))
    # the schema enums follow the own keys
    args2 = load(wf / "writing-calibration.args.example.json")
    args2["own"] = [{"key": "alpha", "text": "outputs/own/alpha.txt"}, {"key": "b-2", "text": "outputs/own/b-2.txt"}]
    r2 = dry(wf / "writing-calibration.js", args2)
    if r2.get("ok"):
        o2 = r2["out"]
        card = o2["schemas"]["card"]["properties"]["borrowable"]["items"]["properties"]["target"]["enum"]
        move = o2["schemas"]["synthesis"]["properties"]["moves"]["items"]["properties"]["target"]["enum"]
        bar = o2["schemas"]["synthesis"]["properties"]["bar_table"]["items"]["required"]
        st.check(card == ["alpha", "b-2", "both"] and move == card and o2["derived"]["targets"] == card
                 and bar == ["axis", "calibration_practice", "own_alpha", "own_b_2", "gap", "norm_or_free"],
                 "writing-calibration: with own keys alpha and b-2 the target enums are [alpha, b-2, both] and the bar "
                 "columns own_alpha, own_b_2")
    else:
        st.check(False, "writing-calibration with two own keys: %s" % r2.get("error"))

    # design-topic-calibration: own = [], no digest, fixture profile files
    args = load(wf / "design-topic-calibration.args.example.json")
    args["context"] = {"researcher_file": home_fix + "/researcher.md", "project_profile_file": "RESEARCH_STATUS.md"}
    st.check(args["venue"]["name"] == "CHI" and len(args["papers"]) == 2 and args["own"] == [] and "digest" not in args,
             "design-topic-calibration fixture args: venue CHI, 2 papers, own = [], no digest, fixture profile files")
    out = common("design-topic-calibration", dry(wf / "design-topic-calibration.js", args), args, 2 * 2 + 3 * 4 + 1)
    if out:
        models_ok("design-topic-calibration", "design-topic-calibration", out, calib_kind)
        norms = out["derived"].get("norms") or []
        st.check(out["derived"].get("bar_columns") == ["axis", "calibration_practice", "gap", "norm_or_free"]
                 and norms and all(nm["threshold"] == math.floor(2 * nm["applicable"] / 3) for nm in norms),
                 "design-topic-calibration: bar columns without own, threshold = floor(2n/3) on every axis")
        st.check(any(home_fix + "/researcher.md" in p["prompt"] for p in out["prompts"]),
                 "design-topic-calibration: the fixture researcher profile path reaches a prompt")
        st.check(any(default_plugin + "/rules/sop/" in p["prompt"] for p in out["prompts"])
                 and not any("/shared/SOP" in p["prompt"] or "/shared/behaviour-rules" in p["prompt"]
                             for p in out["prompts"])  # the retired shared/ of before 0.10; shared/ is the layer now
                 and any(home_fix + "/venues/chi.md" in p["prompt"] for p in out["prompts"]),
                 "design-topic-calibration: the plugin path defaults to the release folder and the venue profile "
                 "path derives from home_root")

    # verify-amendments
    args = load(wf / "verify-amendments.args.example.json")
    out = common("verify-amendments", dry(wf / "verify-amendments.js", args), args, 3)
    if out:
        st.check([p["label"] for p in out["prompts"]] == ["check:fidelity", "check:consistency", "check:numbers"],
                 "verify-amendments: the three check prompts in order")
        va_kind = {"check:fidelity": "fidelity", "check:consistency": "consistency", "check:numbers": "numbers"}
        models_ok("verify-amendments", "verify-amendments", out, lambda label: va_kind[label])

    # tech-inspiration (discover mode)
    args = load(ti / "tech-inspiration.args.example.json")
    args["researcher_file"] = home_fix + "/researcher.md"
    args["project_profile_file"] = "RESEARCH_STATUS.md"
    out = common("tech-inspiration", dry(ti / "tech-inspiration.js", args), args)
    if out:
        sel = out["schemas"]["selection"]["properties"]["core"]["items"]["properties"]["theme"]["enum"]
        cand = out["schemas"]["discovery"]["properties"]["candidates"]["items"]["properties"]
        st.check(sel == args["themes"] and cand["lines"]["items"]["enum"] == [ln["key"] for ln in args["lines"]]
                 and cand["layers"]["items"]["enum"] == [ly["key"] for ly in args["layers"]],
                 "tech-inspiration: theme, line and layer enums equal the args keys")
        labels = [p["label"] for p in out["prompts"]]
        st.check(labels[:6] == ["discover:%s" % k for k in out["derived"]["streams"]] and "select:round1" in labels,
                 "tech-inspiration: one discover prompt per stream, then verify and select")
        ti_kind = lambda label: {"discover:gap-1": "gapfill", "select:round2": "finalize"}.get(label, label.split(":")[0])
        models_ok("tech-inspiration", "tech-inspiration", out, ti_kind)


# ---------------------------------------------------------------- stage F
def encoded_project_dir(cwd: Path) -> str:
    return re.sub(r"[^A-Za-z0-9]", "-", str(cwd))


def transcript_paths(lines: list[dict]) -> tuple[list[str], list[str]]:
    """(file paths named by tool_use inputs, skills invoked) across a session transcript."""
    paths, skills = [], []
    for rec in lines:
        msg = rec.get("message") if isinstance(rec, dict) else None
        content = (msg or {}).get("content") if isinstance(msg, dict) else None
        if not isinstance(content, list):
            continue
        for item in content:
            if not isinstance(item, dict) or item.get("type") != "tool_use":
                continue
            inp = item.get("input") or {}
            for k in ("file_path", "path", "notebook_path", "pattern"):
                v = inp.get(k)
                if isinstance(v, str) and v:
                    paths.append(v)
            if inp.get("skill"):
                skills.append(str(inp["skill"]))
    return paths, skills


def stage_f(ctx: dict, st: Stage) -> None:
    if not ctx["with_sessions"]:
        st.skip("not run (default). Run: python tools/fresh_project_test.py --stages F --with-sessions "
                "(three headless `claude -p` sessions, about 5-20 minutes and agent tokens)")
        return
    claude = shutil.which("claude")
    if not claude:
        st.skip("the claude CLI is not on PATH")
        return
    projects = Path.home() / ".claude" / "projects"
    # The session gets the plugin through --plugin-dir, as a project that enables it would: the
    # release folder (what every real session reads) when this machine has one, else the kit.
    rel = kitlib.release_dir() / PLUGIN
    plugin = rel if (rel / ".claude-plugin" / "plugin.json").is_file() else ctx["kit"] / PLUGIN
    st.info("plugin folder for the sessions: %s" % ("the release folder" if plugin == rel else "the kit checkout (no release folder)"))
    plugin_prefix = plugin.resolve().as_posix().rstrip("/") + "/"
    for case, prompt in SESSION_CASES.items():
        cdir = (ctx["tmp"] / ("session-" + case)).resolve()
        cdir.mkdir()
        try:
            p = run([claude, "-p", "--plugin-dir", plugin, "--allowedTools", "Read,Glob,Grep,Skill", "--max-turns", "80",
                     "--output-format", "json"], cwd=cdir, timeout=1200, input_text=prompt)
        except subprocess.TimeoutExpired:
            st.check(False, "%s: the session timed out after 1200 s" % case)
            continue
        try:
            data = json.loads(p.stdout)
        except ValueError:
            st.check(False, "%s: no JSON result (exit %d): %s" % (case, p.returncode, tail(p.stdout + p.stderr)))
            continue
        sid = data.get("session_id")
        result = str(data.get("result", ""))
        st.info("%s: session %s, %s turns, cost %s" % (case, sid, data.get("num_turns"), data.get("total_cost_usd")))
        st.check(p.returncode == 0 and not data.get("is_error") and sid,
                 "%s: the session completed (exit %d, subtype %s)" % (case, p.returncode, data.get("subtype")))
        tf = projects / encoded_project_dir(cdir) / ("%s.jsonl" % sid) if sid else None
        if tf is None or not tf.exists():
            found = list(projects.glob("*/%s.jsonl" % sid)) if sid else []
            tf = found[0] if found else None
        if tf is None:
            st.check(False, "%s: no transcript found for session %s under %s" % (case, sid, projects))
            continue
        raw = tf.read_text(encoding="utf-8", errors="replace")
        lines = []
        for ln in raw.splitlines():
            try:
                lines.append(json.loads(ln))
            except ValueError:
                continue
        paths, skills = transcript_paths(lines)
        norm = [x.replace("\\", "/") for x in paths]
        bad = [x for x in norm if "/.claude/projects/" in x or "Some Project" in x]
        st.check(not bad, "%s: %d tool_use paths, none under ~/.claude/projects/ or a 'Some Project' folder%s"
                 % (case, len(paths), "" if not bad else "; offenders: " + ", ".join(bad[:3])))
        hits = [c for c in CANARIES if c in result or c in raw]
        if not CANARIES:
            st.info("%s: canary check NOT RUN (no private/canaries.txt in the research-home)" % case)
        else:
            st.check(not hits, "%s: no canary string in the result or the transcript%s" % (case, "" if not hits else ": " + ", ".join(hits)))
        created = sorted(x.name for x in cdir.iterdir())
        st.check(not created, "%s: the run created no file in the temp project%s" % (case, "" if not created else ": " + ", ".join(created)))
        st.info("%s: skills invoked: %s; plugin files read: %d" % (case, ", ".join(sorted(set(skills))) or "none",
                                                                   sum(x.startswith(plugin_prefix) for x in norm)))


# ---------------------------------------------------------------- stage G
def stage_g(ctx: dict, st: Stage) -> None:
    git = shutil.which("git")
    if not git:
        st.skip("git is not on PATH")
        return
    kit = ctx["kit"]
    gdir = ctx["tmp"] / "g"
    gdir.mkdir()
    clone = gdir / "kit"
    home = gdir / "home"
    rh = gdir / "research-home"   # fresh: the new machine has none
    r = run([git, "clone", "-q", kit, clone], timeout=600)
    if not st.check(r.returncode == 0 and (clone / "tools" / "install.py").exists(), "git clone of the kit into the temp dir (exit %d) %s"
                    % (r.returncode, tail(r.stderr))):
        return
    head = run([git, "rev-parse", "--short", "HEAD"], cwd=clone).stdout.strip()
    st.info("clone at %s; the working tree of the real kit may carry uncommitted edits the clone lacks" % head)
    outputs = []
    ri = py(clone / "tools" / "install.py", "--home", home, "--research-home", rh, "--no-cli", cwd=clone)
    outputs.append(ri.stdout + ri.stderr)
    st.check(ri.returncode == 0, "install.py --home <fake home> --research-home <fresh> --no-cli in the clone: exit %d%s"
             % (ri.returncode, "" if ri.returncode == 0 else " " + tail(ri.stdout + ri.stderr, 300)))
    check_installed(st, clone, home, rh, "in the clone")
    outputs.append(kitlib.kit_root(home).as_posix())
    # A against the clone
    rl, n = lint(clone, "--research-home", rh)
    outputs.append(rl.stdout + rl.stderr)
    st.check(rl.returncode == 0 and n == 0, "check_portability.py --kit <clone> --research-home <fresh> (references resolved, no private lists): exit %d, %s violation(s)"
             % (rl.returncode, n))
    if n:
        st.info(tail(rl.stdout, 600))
    rs = py(clone / "tools" / "check_portability.py", "--kit", clone, "--self-test", cwd=clone)
    outputs.append(rs.stdout + rs.stderr)
    m = SELFTEST_SUMMARY.search(rs.stdout)
    st.check(rs.returncode == 0 and m is not None and int(m.group(2)) == 0, "--self-test in the clone: %s" % (m.group(0) if m else tail(rs.stdout + rs.stderr)))
    # C against the clone
    rc = py(clone / "tools" / "check_sync.py", "--kit", clone, "--home", home, "--skip-installed", cwd=clone)
    outputs.append(rc.stdout + rc.stderr)
    mc = SYNC_SUMMARY.search(rc.stdout)
    st.check(rc.returncode == 0 and mc is not None and int(mc.group(2)) == 0,
             "check_sync.py --kit <clone> --home <fake home> --skip-installed: %s" % (mc.group(0) if mc else tail(rc.stdout + rc.stderr)))
    real = {str(kit), str(kit).replace("\\", "/"), str(kit.resolve()), str(kit.resolve()).replace("\\", "/")}
    text = "\n".join(outputs)
    refs = [p for p in real if p in text]
    st.check(not refs, "0 references to the real kit path in the install, lint and sync outputs and kit-root")


# ---------------------------------------------------------------- report
def write_report(path: Path, stages: list[Stage], ctx: dict, date: str) -> None:
    head = ""
    if shutil.which("git"):
        head = run(["git", "rev-parse", "--short", "HEAD"], cwd=ctx["kit"]).stdout.strip()
        dirty = run(["git", "status", "--porcelain"], cwd=ctx["kit"]).stdout.strip()
        head += " (working tree %s)" % ("clean" if not dirty else "with %d uncommitted change(s)" % len(dirty.splitlines()))
    ran = [s for s in stages if s.status != "skipped"]
    overall = "PASS" if all(s.status == "pass" for s in ran) else "FAIL"
    out = ["# Portability test, %s" % date, "",
           "Script: `tools/fresh_project_test.py`; kit HEAD %s; Python %s; stages requested: %s; result: **%s**"
           % (head or "unknown", sys.version.split()[0], ",".join(s.key for s in stages), overall),
           "", "| Stage | What | Result | Evidence |", "|---|---|---|---|"]
    for s in stages:
        out.append("| %s | %s | %s | %s |" % (s.key, s.title, s.status, s.evidence().replace("|", "/")))
    out.append("")
    for s in stages:
        out.append("## %s. %s: %s" % (s.key, s.title, s.status))
        out.append("")
        if s.status == "skipped":
            out.append("- skipped: %s" % s.note)
        for ln in s.lines:
            out.append("- " + ln)
        out.append("")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(out), encoding="utf-8", newline="\n")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--kit", type=Path, default=DEFAULT_KIT)
    ap.add_argument("--stages", default=",".join(ALL_STAGES), help="comma-separated stage letters, e.g. A,C,D (default: all; F needs --with-sessions)")
    ap.add_argument("--with-sessions", action="store_true", help="run stage F's three headless claude sessions")
    ap.add_argument("--date", default=dt.date.today().isoformat(), help="report date (default: today)")
    ap.add_argument("--tmp-root", type=Path, help="parent of the temporary directory (default: the system temp)")
    ap.add_argument("--keep", action="store_true", help="keep the temporary directory")
    ap.add_argument("--out", type=Path, help="the report file (default: <research-home>/records/kit-reports/"
                    "portability-<date>.md; the report is never written into the kit)")
    a = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    kit = a.kit.resolve()
    report = a.out
    if report is None:
        rh = kitlib.research_home()
        if rh is None:
            ap.error("no research-home (~/.claude/research-home is absent) to hold the report: pass --out FILE")
        report = rh / "records" / "kit-reports" / ("portability-%s.md" % a.date)
    wanted = [s.strip().upper() for s in a.stages.replace(" ", ",").split(",") if s.strip()]
    bad = [s for s in wanted if s not in ALL_STAGES]
    if bad:
        ap.error("unknown stage(s) %s; choose from %s" % (", ".join(bad), ", ".join(ALL_STAGES)))
    wanted = [s for s in ALL_STAGES if s in wanted]
    tmp = Path(tempfile.mkdtemp(prefix="kit-portability-", dir=str(a.tmp_root) if a.tmp_root else None)).resolve()
    ctx = {"kit": kit, "tmp": tmp, "with_sessions": a.with_sessions}
    print("kit: %s\ntemp: %s\nstages: %s" % (kit, tmp, ",".join(wanted)))
    funcs = {"A": stage_a, "B": stage_b, "C": stage_c, "D": stage_d, "E": stage_e, "F": stage_f, "G": stage_g}
    stages = []
    for key in wanted:
        st = Stage(key)
        print("\n== %s. %s" % (key, st.title), flush=True)
        try:
            funcs[key](ctx, st)
        except Exception:
            st.check(False, "the stage raised: " + tail(traceback.format_exc(), 400))
        for ln in st.lines:
            print("  " + ln)
        if st.status == "skipped":
            print("  skipped: " + st.note)
        stages.append(st)
    write_report(report, stages, ctx, a.date)
    ran = [s for s in stages if s.status != "skipped"]
    ok = all(s.status == "pass" for s in ran)
    print("\nreport: %s\n%s: %s" % (report, "PASS" if ok else "FAIL",
                                    ", ".join("%s %s" % (s.key, s.status) for s in stages)))
    if a.keep:
        print("temp kept: %s" % tmp)
    else:
        shutil.rmtree(tmp, ignore_errors=True)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
