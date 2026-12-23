"""Exercise the installed skill on independent branches of a synthetic paper."""
from datetime import date
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

KIT = Path(__file__).resolve().parents[2]
SKILL = KIT / "research-sop" / "skills" / "research-sop"


def run(cwd, *args, code=0):
    p = subprocess.run([sys.executable, *map(str, args)], cwd=cwd, capture_output=True,
                       encoding="utf-8", timeout=35)
    if p.returncode != code:
        raise AssertionError((p.args, p.returncode, p.stderr, p.stdout))
    return p.stdout


def write(folder, name, data):
    (folder / name).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


class Portable(unittest.TestCase):
    def test_export(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            out = root / "skill.zip"
            run(root, KIT / "tools/pack_skill.py", out)
            with zipfile.ZipFile(out) as z:
                self.assertFalse(any("research-state" in name or "pycache" in name for name in z.namelist()))
                z.extractall(root)
            home = root / "research-sop"
            for md in [home / "SKILL.md", *home.glob("references/*.md")]:
                for href in re.findall(r"\]\(([^)]+)\)", md.read_text(encoding="utf-8")):
                    self.assertTrue((md.parent / href).is_file(), href)
            for script in ("workspace", "deliver", "check_stats", "verify_quotes",
                           "scan_submission", "cite_keys"):
                run(root, home / "scripts" / f"{script}.py", "--help")
            self.assertIn("inconsistent", run(root, home / "scripts/check_stats.py",
                                              KIT / "examples/demo/draft.md", code=1))
            self.assertIn("NOT_FOUND", run(root, home / "scripts/verify_quotes.py",
                                          "--text", f"src={KIT / 'examples/demo/source.txt'}",
                                          "--quotes", KIT / "examples/demo/quotes.json", code=1))

    def test_default_route(self):
        output = run(KIT, KIT / "research-sop/scripts/session_start.py")
        hook = json.loads(output)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("research-sop:research-sop", hook)
        for f in SKILL.parent.glob("*/SKILL.md"):
            disabled = "disable-model-invocation: true" in f.read_text(encoding="utf-8")
            self.assertEqual(disabled, f.parent != SKILL)


class Connected(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "试验 folder"
        shutil.copytree(KIT / "examples/connected", self.root)
        self.records = self.read("records.json")["records"]

    def read(self, name):
        return json.loads((self.root / name).read_text(encoding="utf-8"))

    def ws(self, *args, code=0):
        text = run(self.root, SKILL / "scripts/workspace.py", *args, code=code)
        return json.loads(text) if code == 0 else text

    def deliver(self, *args, code=0):
        result = run(self.root, SKILL / "scripts/deliver.py", *args, code=code)
        return json.loads(result) if code != 2 else None

    def start(self):
        run(self.root, "estimate.py")
        self.deliver("compose", "sections.json", "note.md")
        self.assertIn("10.0 percentage points", (self.root / "note.md").read_text(encoding="utf-8"))
        return self.ws("apply", "records.json")

    def apply(self, records, base=1, code=0):
        write(self.root, "change.json", {"records": records, "reason": "复查", "base": base})
        return self.ws("apply", "change.json", code=code)

    def test_legacy_read_only(self):
        legacy = self.root / "RESEARCH_STATUS.md"
        legacy.write_bytes(b"existing")
        self.assertTrue(self.ws("view")["legacy"])
        self.assertFalse((self.root / "research-state.json").exists())
        self.start()
        self.assertEqual(legacy.read_bytes(), b"existing")

    def test_independent_evidence_and_rollback(self):
        self.assertEqual(self.start()["recheck"], {})
        self.assertEqual(set(self.ws("trace", "E1")["records"]), {"Q1","Q2","S1","E1","I1","P1"})
        (self.root / "logs.csv").write_bytes(b"no denominator")
        view = self.ws("view")
        self.assertEqual(set(view["recheck"]), {"E1","I1","P1"})
        self.assertEqual(view["affected_passages"], {"P1": {"I1":"Background"}})
        e = dict(self.records["E1"], text="Saving events only")
        self.assertEqual(set(self.apply({"E1": e})["recheck"]), {"I1","P1"})
        self.assertEqual(len(self.ws("history", "E1")), 2)
        self.apply({"E1": e}, code=1)
        self.assertEqual(self.ws("view")["revision"], 2)
        self.assertEqual(self.ws("view", "questions")["records"]["I2"]["status"], "supported")

    def test_conflicts_rejected_before_commit(self):
        self.start()
        cases = [
            {"Q1":dict(self.records["Q1"], uses=["Q1"])},
            {"I1":dict(self.records["I1"], uses=["C1"])},
            {"I2":dict(self.records["I2"], uses=["E2","C2","T2"])},
            {"P1":dict(self.records["P1"], uses=["missing"])},
            {"S1":dict(self.records["S1"], files=["../bad"])},
            {"C3":dict(self.records["C3"], files=["research-state.json"])},
            {"T1":dict(self.records["T1"], paper="C1")},
        ]
        for change in cases:
            self.apply(change, code=1)
        self.assertEqual(self.ws("view")["revision"], 1)

    def test_revision_and_unselected_venue(self):
        self.start()
        (self.root / "discussion.md").write_bytes(b"New discussion.")
        self.deliver("compose","sections.json","new.md","--previous","note.md")
        self.assertIn("+New discussion.", (self.root / "new.md.diff").read_text(encoding="utf-8"))
        self.deliver("compose","sections.json","new.md",code=2)
        report = self.deliver("package","plan.json","--out","draft",code=1)
        self.assertIn("Target undecided", report["outstanding"])
        self.assertTrue((self.root / "draft/working/note.md").is_file())
        self.assertFalse((self.root / "draft/candidate").exists())
        self.assertFalse(report["submitted"])

    def test_candidate_bound_to_files_and_review(self):
        self.start()
        v = {"kind":"venue", "text":"Fixture call", "locator":"Synthetic example"}
        t = dict(self.records["T1"], uses=["V"], edition="sample", fit="suitable", window="eligible",
                 verified_on=date.today().isoformat())
        self.assertEqual(self.apply({"V":v,"T1":t})["recheck"], {})
        plan = dict(self.read("plan.json"), target="T1", base=2)
        plan["checks"] = {k:{"status":"verified", "basis":"Fixture assertion only"}
                          for k in ("argument","citations","numbers","render","format","anonymity",
                                    "privacy","disclosures","supplements","form_consistency","eligibility")}
        write(self.root, "plan.json", plan)
        inspected = self.deliver("package","plan.json",code=1)
        plan["reviewed"] = inspected["hashes"]
        plan["reviewed_for"] = inspected["scope"]
        write(self.root,"plan.json",plan)
        result = self.deliver("package","plan.json","--out","proof")
        self.assertEqual(result["author_approval"], "unconfirmed")
        self.assertEqual([p.name for p in (self.root / "proof/candidate").iterdir()], ["note.md"])
        self.assertTrue((self.root / "proof/private/trial.csv").exists())
        self.deliver("package","plan.json","--out","proof",code=2)
        write(self.root, "plan.json", dict(plan, target="T2"))
        self.assertIn("Review the selected paper and target versions",
                      self.deliver("package","plan.json",code=1)["outstanding"])
        plan["files"]["supplements"] = [plan["files"]["private"].pop()]
        write(self.root,"plan.json",plan)
        self.assertIn("Exact files have not been reviewed",
                      self.deliver("package","plan.json",code=1)["outstanding"])
        (self.root / "trial.csv").unlink()
        self.deliver("package","plan.json",code=2)

    def test_open_review_and_source_drift(self):
        self.start()
        self.apply({"R": {"kind":"review", "text":"Review one", "uses":["P1"],
                          "issue":"Meaning of saving", "action":"Verify wording", "status":"open"}})
        plan = dict(self.read("plan.json"), base=2)
        write(self.root, "plan.json", plan)
        report = self.deliver("package", "plan.json", code=1)
        self.assertIn("Resolve or recheck review R", report["outstanding"])
        (self.root / "trial.csv").write_bytes(b"revised")
        report = self.deliver("package", "plan.json", "--out", "after", code=1)
        self.assertTrue(any(s.startswith("Recheck P1") for s in report["outstanding"]))
        self.assertFalse((self.root / "after/candidate").exists())
        self.assertEqual(self.ws("view")["affected_passages"]["P1"], {"I2":"Results and discussion"})

    def test_retarget_keeps_science(self):
        self.start()
        previous = self.ws("view","questions")["records"]
        target = dict(self.records["T2"], focus_areas=["Experiences and interactions"])
        self.apply({"T2":target})
        self.assertEqual(self.ws("view","questions")["records"], previous)
        self.assertEqual(self.ws("view")["recheck"], {})
        plan = dict(self.read("plan.json"),target="T2",paper="P2")
        write(self.root,"plan.json",plan)
        self.deliver("package","plan.json",code=2)


if __name__ == "__main__":
    unittest.main()
