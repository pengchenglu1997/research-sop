"""scripts/check_stats.py: reported statistics recomputed from the page."""
import json
import math
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[2]
SCRIPT = KIT / "research-sop" / "scripts" / "check_stats.py"
sys.path.insert(0, str(SCRIPT.parent))
import check_stats as cs  # noqa: E402


class Distributions(unittest.TestCase):
    """The tail functions against closed forms, so no statistics library is needed."""

    def test_normal(self):
        self.assertAlmostEqual(cs.p_z(1.959964), 0.05, places=6)
        self.assertAlmostEqual(cs.p_z(0.0), 1.0, places=12)

    def test_chi2_two_df_is_exponential(self):
        for x in (0.5, 3.0, 8.34, 25.0):
            self.assertAlmostEqual(cs.p_chi2(x, 2), math.exp(-x / 2.0), places=10)

    def test_chi2_one_df_is_squared_normal(self):
        for z in (0.3, 1.5, 2.6, 4.0):
            self.assertAlmostEqual(cs.p_chi2(z * z, 1), cs.p_z(z), places=9)

    def test_t_with_one_and_two_df(self):
        for t in (0.4, 1.0, 2.45, 12.0):
            self.assertAlmostEqual(cs.p_t(t, 1), 1.0 - 2.0 / math.pi * math.atan(t), places=10)
            self.assertAlmostEqual(cs.p_t(t, 2), 1.0 - t / math.sqrt(2.0 + t * t), places=10)

    def test_f_with_two_numerator_df(self):
        for f, d2 in ((0.7, 10), (4.56, 87), (9.0, 30)):
            self.assertAlmostEqual(cs.p_f(f, 2, d2), (1.0 + 2.0 * f / d2) ** (-d2 / 2.0), places=10)

    def test_t_squared_is_f(self):
        for t, df in ((2.45, 58), (1.1, 7), (3.3, 240)):
            self.assertAlmostEqual(cs.p_t(t, df), cs.p_f(t * t, 1, df), places=10)

    def test_t_approaches_normal(self):
        self.assertAlmostEqual(cs.p_t(1.96, 1e6), cs.p_z(1.96), places=5)


class Scan(unittest.TestCase):
    def statuses(self, text):
        return [(r["kind"], r["status"]) for r in cs.scan_text(text, "draft.tex")]

    def test_consistent_tests(self):
        text = ("The groups differ, t(58) = 2.45, p = .017.\n"
                "The omnibus test, F(2, 87) = 4.56, p = .013.\n"
                "Association, $\\chi^2(2, N = 150) = 8.34$, $p = .015$.\n"
                "Correlation, r(48) = .31, p = .03, and z = 3.50, p < .001.\n")
        self.assertEqual(self.statuses(text), [("t", "consistent"), ("F", "consistent"), ("chi2", "consistent"),
                                               ("r", "consistent"), ("z", "consistent")])

    def test_planted_wrong_p_is_inconsistent(self):
        self.assertEqual(self.statuses("t(58) = 2.45, p = .007."), [("t", "inconsistent")])
        self.assertEqual(self.statuses("F(2, 87) = 4.56, p = .13."), [("F", "inconsistent")])
        self.assertEqual(self.statuses("chi2(2) = 8.34, p > .05."), [("chi2", "inconsistent")])

    def test_rounding_of_the_statistic_is_honoured(self):
        # t(58) = 2.0 may be anything from 1.95 to 2.05: p runs from about .045 to .056
        self.assertEqual(self.statuses("t(58) = 2.0, p = .05."), [("t", "consistent")])
        self.assertEqual(self.statuses("t(58) = 2.00, p = .06."), [("t", "inconsistent")])

    def test_one_tailed_match_is_a_hand_check(self):
        rows = cs.scan_text("t(58) = 2.45, p = .009.", "d.md")
        self.assertEqual(rows[0]["status"], "check")
        self.assertIn("one-tailed", rows[0]["note"])

    def test_off_by_one_in_the_last_place_is_a_hand_check(self):
        # t(32) = 2.154 gives p = .0389: a paper that truncates prints .038
        rows = cs.scan_text("t(32) = 2.154, p = 0.038.", "d.md")
        self.assertEqual(rows[0]["status"], "check")
        self.assertIn("last printed place", rows[0]["note"])
        self.assertEqual(self.statuses("t(32) = 2.154, p = 0.036."), [("t", "inconsistent")])
        # truncation only ever prints a smaller value: one place too high is not excused
        self.assertEqual(self.statuses("t(32) = 2.154, p = 0.040."), [("t", "inconsistent")])

    def test_a_larger_p_is_inconsistent_and_names_the_adjusted_case(self):
        rows = cs.scan_text("z = 0.44, p = 1.00.", "d.md")
        self.assertEqual(rows[0]["status"], "inconsistent")
        self.assertIn("corrected for multiple tests", rows[0]["note"])
        self.assertNotIn("corrected for multiple tests", cs.scan_text("F(2, 1030) = 0.221, p = 0.638.", "d.md")[0]["note"])

    def test_p_zero_is_a_format_finding(self):
        self.assertEqual(self.statuses("t(58) = 6.10, p = .000."), [("t", "format")])

    def test_latex_and_markdown_forms(self):
        self.assertEqual(self.statuses("\\textit{t}(58) = 2.45, \\textit{p} = .017"), [("t", "consistent")])
        self.assertEqual(self.statuses("*t*(58) = −2.45, *p* = .017"), [("t", "consistent")])
        self.assertEqual(self.statuses("χ²(2) = 8.34, p = .015"), [("chi2", "consistent")])

    def test_statistic_without_p_is_unpaired(self):
        self.assertEqual(self.statuses("We report t(58) = 2.45 here."), [("t", "unpaired")])

    def test_each_statistic_takes_its_own_p(self):
        text = "First t(58) = 2.45, p = .017; second t(58) = 0.50, p = .62."
        self.assertEqual(self.statuses(text), [("t", "consistent"), ("t", "consistent")])

    def test_ignore_marker_and_tex_comment(self):
        self.assertEqual(self.statuses("t(58) = 2.45, p = .007. % stats: ignore\n% t(58) = 2.45, p = .007\n"), [])

    def test_shares(self):
        self.assertEqual(self.statuses("50 of 120 (42%) agreed; 1,250/5,000 (25.0%) did not."),
                         [("share", "consistent"), ("share", "consistent")])
        self.assertEqual(self.statuses("50 of 120 (45%) agreed."), [("share", "inconsistent")])
        self.assertEqual(self.statuses("A share of 41.7% (n = 50 of 120)."), [("share", "consistent")])

    def test_estimate_with_interval_and_se(self):
        self.assertEqual(self.statuses("b = 0.42, SE = 0.11, 95% CI [0.20, 0.64]."),
                         [("estimate-ci", "consistent"), ("se-ci", "consistent")])
        self.assertEqual(self.statuses("b = 0.42, 95% CI [0.31, 0.63]."), [("estimate-ci", "check")])
        self.assertEqual(self.statuses("b = 0.42, 95% CI [0.51, 0.63]."), [("estimate-ci", "inconsistent")])
        self.assertEqual(self.statuses("b = 0.42, SE = 0.11, 95% CI [0.32, 0.52]."),
                         [("estimate-ci", "consistent"), ("se-ci", "check")])

    def test_estimate_and_p_under_a_normal_reference(self):
        self.assertEqual(self.statuses("beta = 0.42, SE = 0.11, p < .001."), [("estimate-p", "consistent")])
        self.assertEqual(self.statuses("beta = 0.42, SE = 0.11, p = .20."), [("estimate-p", "check")])

    def test_p_after_a_test_statistic_belongs_to_that_statistic(self):
        # the p value is checked against t(95), not a second time against estimate / SE
        text = "B = 0.34, SE = 0.12, t(95) = 2.83, p = .006, 95% CI [0.10, 0.58]."
        self.assertEqual(self.statuses(text), [("t", "consistent"), ("estimate-ci", "consistent"), ("se-ci", "consistent")])


class Grim(unittest.TestCase):
    def test_unattainable_and_attainable_means(self):
        g = cs.grim("3.47", 25)
        self.assertFalse(g["reachable"])
        self.assertEqual((g["nearest_below"], g["nearest_above"]), (3.44, 3.48))
        self.assertTrue(cs.grim("3.48", 25)["reachable"])
        four_items = cs.grim("3.47", 25, 4)  # 100 values: every two-decimal mean is attainable
        self.assertTrue(four_items["reachable"])
        self.assertFalse(four_items["informative"])

    def test_large_samples_are_not_informative(self):
        self.assertFalse(cs.grim("3.47", 250)["informative"])


class CommandLine(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.tmp = Path(d.name)

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, encoding="utf-8")

    def test_exit_codes_and_json(self):
        good, bad = self.tmp / "good.md", self.tmp / "bad.md"
        good.write_text("t(58) = 2.45, p = .017.\n", encoding="utf-8")
        bad.write_text("t(58) = 2.45, p = .007.\n50 of 120 (45%).\n", encoding="utf-8")
        out = self.tmp / "r.json"
        self.assertEqual(self.run_cli(str(good)).returncode, 0)
        p = self.run_cli(str(bad), "--json", str(out))
        self.assertEqual(p.returncode, 1)
        data = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(data["counts"], {"inconsistent": 2})
        self.assertEqual([r["line"] for r in data["rows"]], [1, 2])
        self.assertEqual(self.run_cli(str(self.tmp / "absent.md")).returncode, 2)
        self.assertEqual(self.run_cli().returncode, 2)

    def test_a_hand_check_does_not_fail_the_run(self):
        f = self.tmp / "c.md"
        f.write_text("t(58) = 2.45, p = .009.\n", encoding="utf-8")
        p = self.run_cli(str(f))
        self.assertEqual(p.returncode, 0)
        self.assertIn("[check]", p.stdout)

    def test_nothing_read_is_not_reported_as_clean(self):
        f = self.tmp / "e.md"
        f.write_text("No statistics here.\n", encoding="utf-8")
        self.assertIn("not a clean result", self.run_cli(str(f)).stdout)

    def test_grim_command(self):
        self.assertEqual(self.run_cli("--grim", "3.47", "25").returncode, 1)
        self.assertEqual(self.run_cli("--grim", "3.48", "25").returncode, 0)
        self.assertEqual(self.run_cli("--grim", "3.47").returncode, 2)


if __name__ == "__main__":
    unittest.main()
