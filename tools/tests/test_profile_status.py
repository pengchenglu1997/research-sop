"""check_portability.profile_status_violations: the venue profile's Calibration status block."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_portability as cp  # noqa: E402

GOOD = {
    "status": "partial",
    "topic-design pass": "2026-11-10",
    "writing pass": "not run",
    "papers read": "8",
    "facts fetched": "2026-11-10",
    "study record": "`demo/study-2026-11-10/`",
    "run mode": "in-session, memory inherited",
    "open gaps": "the writing pass has not run",
}


def profile(tmp_path: Path, rows: dict | None = None, blocks: int = 1, extra: str = "",
            study: bool = True) -> Path:
    vdir = tmp_path / "venues"
    vdir.mkdir(exist_ok=True)
    if study:
        (vdir / "demo" / "study-2026-11-10").mkdir(parents=True, exist_ok=True)
    rows = GOOD if rows is None else rows
    block = "## Calibration status\n\n" + "".join(f"- {k}: {v}\n" for k, v in rows.items()) + extra
    p = vdir / "demo.md"
    p.write_text("# Demo (conference)\n\n" + (block + "\n") * blocks + "## Fetched facts\n- x\n",
                 encoding="utf-8")
    return p


def rules(tmp_path, p):
    return [v.text for v in cp.profile_status_violations(tmp_path, [p])]


class ProfileStatus(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.tmp_path = Path(d.name)

    def test_good_block_is_clean(self):
        tmp_path = self.tmp_path
        assert rules(tmp_path, profile(tmp_path)) == []


    def test_missing_and_doubled_blocks(self):
        tmp_path = self.tmp_path
        assert any("0 '## Calibration status'" in t for t in rules(tmp_path, profile(tmp_path, blocks=0)))
        assert any("2 '## Calibration status'" in t for t in rules(tmp_path, profile(tmp_path, blocks=2)))


    def test_missing_key_bad_form_and_duplicate(self):
        tmp_path = self.tmp_path
        rows = dict(GOOD)
        del rows["run mode"]
        rows["papers read"] = "about eight"
        got = rules(tmp_path, profile(tmp_path, rows, extra="- status: partial\n"))
        assert any("'run mode' missing" in t for t in got)
        assert any("'papers read: about eight'" in t for t in got)
        assert any("'status' given twice" in t for t in got)


    def test_status_must_follow_the_passes(self):
        tmp_path = self.tmp_path
        for status, topic, writing, want in [
            ("calibrated", "2026-11-10", "not run", "partial"),
            ("partial", "2026-11-10", "2026-11-12", "calibrated"),
            ("partial", "not run", "partial 2026-10-08", "uncalibrated"),
        ]:
            rows = dict(GOOD, status=status, **{"topic-design pass": topic, "writing pass": writing})
            got = rules(tmp_path, profile(tmp_path, rows))
            assert any(f"make it '{want}'" in t for t in got), (status, got)
        rows = dict(GOOD, status="uncalibrated", **{"topic-design pass": "not run", "writing pass": "partial 2026-10-08"})
        assert rules(tmp_path, profile(tmp_path, rows)) == []


    def test_study_record_must_exist_and_be_this_venues(self):
        tmp_path = self.tmp_path
        got = rules(tmp_path, profile(tmp_path, study=False))
        assert any("not found beside the profile" in t for t in got)
        got = rules(tmp_path, profile(tmp_path, dict(GOOD, **{"study record": "`other/study-2026-11-10/`"})))
        assert any("belongs to another venue" in t for t in got)


    def test_study_record_none_only_when_no_pass_ran(self):
        tmp_path = self.tmp_path
        got = rules(tmp_path, profile(tmp_path, dict(GOOD, **{"study record": "none"}), study=False))
        assert any("'none' although a pass has a date" in t for t in got)
        rows = dict(GOOD, status="uncalibrated", **{"topic-design pass": "not run", "writing pass": "not run",
                                                    "study record": "none", "papers read": "not recorded"})
        assert rules(tmp_path, profile(tmp_path, rows, study=False)) == []


    def test_dates_real_and_not_future(self):
        tmp_path = self.tmp_path
        got = rules(tmp_path, profile(tmp_path, dict(GOOD, **{"facts fetched": "2026-13-45"})))
        assert any("is not a date" in t for t in got)
        got = rules(tmp_path, profile(tmp_path, dict(GOOD, **{"facts fetched": "2099-01-01"})))
        assert any("in the future" in t for t in got)


    def test_first_section_and_no_stray_lines(self):
        tmp_path = self.tmp_path
        p = profile(tmp_path, extra="> Status: calibrated 2026-10-01\n- stauts: partial\n")
        got = rules(tmp_path, p)
        assert sum("not one of the block's keys" in t for t in got) == 2
        text = p.read_text(encoding="utf-8").replace("# Demo (conference)\n\n", "# Demo (conference)\n\n## Intro\n- x\n\n")
        p.write_text(text, encoding="utf-8")
        assert any("not the profile's first section" in t for t in rules(tmp_path, p))


    def test_template_keys_must_match(self):
        tmp_path = self.tmp_path
        tpl = tmp_path / cp.VENUE_TEMPLATE
        tpl.parent.mkdir(parents=True)
        tpl.write_text("# T\n\n## Calibration status\n\n<!-- a comment -->\n\n- status: <...>\n\n## Fetched facts\n",
                       encoding="utf-8")
        got = [v.text for v in cp.profile_status_violations(tmp_path, [])]
        assert any("template's block keys" in t for t in got)


    def test_real_profiles_are_clean(self):
        kit = Path(__file__).resolve().parents[2]
        if not cp.venue_profiles():
            self.skipTest("no research-home on this machine: no venue profiles to check")
        assert [f"{v.file}: {v.text}" for v in cp.profile_status_violations(kit)] == []

if __name__ == "__main__":
    unittest.main()
