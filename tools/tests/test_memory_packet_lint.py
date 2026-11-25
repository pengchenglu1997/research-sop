"""check_memory's hash rule, prepare_packet's library refusal (R-ISOLATE) and the lint's venue
names, venue sections, not-UTF-8 rule and Paths line rule."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
KIT = TOOLS.parent
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(KIT / "research-sop" / "scripts"))
import check_memory  # noqa: E402
import check_portability as cp  # noqa: E402

PACKET = KIT / "research-sop" / "scripts" / "prepare_packet.py"


class MemoryHashes(unittest.TestCase):
    def rules(self, line):
        return [k for _, k, _ in check_memory.check(f"- [x](x.md) {line}\n", 200, 30)]

    def test_short_and_long_hashes_are_caught(self):
        self.assertIn("hash", self.rules("landed in df81475"))
        self.assertIn("hash", self.rules("receipt 3f2a9c1e7b"))

    def test_dates_versions_and_six_characters_pass(self):
        self.assertEqual(self.rules("decision 2026-12-22, plugin 0.6.37, id abc123"), [])


class PacketIsolation(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.tmp = Path(d.name)
        self.lib = self.tmp / "My Library"
        self.lib.mkdir()

    def run_packet(self, body):
        ms = self.tmp / "paper.md"
        ms.write_text("# Title\n\nAnon Author\n\n## Introduction\n\n" + body + "\n", encoding="utf-8")
        out = self.tmp / "packet"
        p = subprocess.run([sys.executable, str(PACKET), str(ms), "--authors", "Anon Author",
                            "--out", str(out), "--library-root", str(self.lib)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        return p.returncode, out

    def test_a_manuscript_naming_the_library_is_refused(self):
        rc, out = self.run_packet("Our notes are in " + str(self.lib).replace("\\", "/") + "/map.md.")
        self.assertEqual(rc, 3)
        self.assertFalse((out / "packet.md").exists())

    def test_a_clean_manuscript_gets_a_packet(self):
        rc, out = self.run_packet("We study a public corpus.")
        self.assertEqual(rc, 0)
        packet = (out / "packet.md").read_text(encoding="utf-8")
        self.assertNotIn("Anon Author", packet)


class LintVenues(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.kit = Path(d.name) / "kit"
        self.vdir = Path(d.name) / "research-home" / "venues"  # profiles are data, outside the kit
        self.vdir.mkdir(parents=True)
        real = cp.RESEARCH_HOME
        self.addCleanup(cp.set_home, real)
        self.real_profiles = cp.venue_profiles()
        (self.kit / cp.VENUE_TEMPLATE).parent.mkdir(parents=True)
        (self.kit / cp.VENUE_TEMPLATE).write_text(
            "# <Venue name> (<conference>)\n\n## Calibration status\n\n## Fetched facts (re-fetch)\n\n"
            "## Best papers (best-papers.md)\n\n## History\n", encoding="utf-8")

    def sections(self, heads):
        p = self.vdir / "demo.md"
        p.write_text("# Demo (conference)\n\n" + "".join(f"## {h}\n\nx\n\n" for h in heads), encoding="utf-8")
        return [v.text for v in cp.venue_section_violations(self.kit, [p])]

    def test_every_profile_name_is_a_venue_name(self):
        import re
        names = re.compile(r"\b" + cp.VENUE_NAMES + r"\b")
        if not self.real_profiles:
            self.skipTest("no research-home on this machine: no venue profiles to check")
        for n in cp.profile_venue_names(KIT):
            self.assertTrue(names.fullmatch(n) or names.search(n), n)

    def test_heading_names_parse_and_an_unparsed_heading_is_reported(self):
        for name, heading in (("bds", "# Big Data & Society (journal)"), ("acl", "# ACL-IJCNLP (conference)"),
                              ("pacm", "# Proc. ACM HCI (journal)"), ("bad", "# (no name) here")):
            (self.vdir / f"{name}.md").write_text("﻿" * (name == "acl") + heading + "\n", encoding="utf-8")
        unparsed = []
        cp.set_home(self.vdir.parent)
        names = cp.profile_venue_names(self.kit, unparsed)
        self.assertEqual(sorted(names), ["ACL-IJCNLP", "Big Data & Society", "Proc. ACM HCI"])
        self.assertEqual(unparsed, ["bad.md"])

    def test_sections_follow_the_template(self):
        self.assertEqual(self.sections(["Calibration status", "Fetched facts (re-fetch every cycle)", "History"]), [])
        self.assertEqual(len(self.sections(["Calibration status", "History", "Fetched facts"])), 1)
        got = self.sections(["Calibration status", "Notes", "Fetched facts"])
        self.assertTrue(any("not in the template" in g for g in got) and any("missing" in g for g in got), got)

    def test_real_profiles_follow_the_template(self):
        self.assertEqual([v.text for v in cp.venue_section_violations(KIT)], [])

    def test_a_non_utf8_file_is_reported(self):
        f = self.kit / "research-sop" / "skills" / "demo" / "SKILL.md"
        f.parent.mkdir(parents=True)
        f.write_bytes("caf\xe9\n".encode("latin-1"))
        self.assertIn("not_utf8", {v.rule for v in cp.lint_file(self.kit, f, [], [])})


class LintPathsLine(unittest.TestCase):
    """Rule paths_line: every SKILL.md carries its Paths line word for word, the kit form in the
    kit-editing skills (CONTRACT §1)."""

    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.kit = Path(d.name)

    def skill(self, name, line):
        f = self.kit / cp.PLUGIN / "skills" / name / "SKILL.md"
        f.parent.mkdir(parents=True)
        f.write_text(f"---\nname: {name}\n---\n\n{line}\n", encoding="utf-8")

    def test_the_right_line_passes_and_a_missing_or_wrong_one_is_reported(self):
        self.skill("gate", cp.PATHS_LINE)
        self.skill("retro", cp.PATHS_LINE_KIT)
        self.skill("next", cp.PATHS_LINE.replace("one call", "a call"))
        self.skill("venue-review", cp.PATHS_LINE)  # a kit-editing skill needs the kit form
        bad = sorted(Path(v.file).parent.name for v in cp.paths_line_violations(self.kit))
        self.assertEqual(bad, ["next", "venue-review"])

    def test_the_real_skills_carry_the_line(self):
        self.assertEqual([v.file for v in cp.paths_line_violations(KIT)], [])


if __name__ == "__main__":
    unittest.main()
