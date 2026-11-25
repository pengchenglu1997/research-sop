"""research-sop/scripts/isolated_run.py with a stubbed claude CLI."""
import contextlib
import io
import json
import os
import re
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[2] / "research-sop" / "scripts"
WORKERS = Path(__file__).resolve().parents[2] / "research-sop" / "rules" / "workers.json"
sys.path.insert(0, str(SCRIPTS))
import isolated_run  # noqa: E402

# A stand-in for the claude CLI. STUB_MODE picks its behaviour; the probe gets PROBE_ANSWER
# (default NO); the outside check is denied unless STUB_MODE is "leak"; any other prompt is
# echoed back as the result, with the files of the working folder. The reported model is
# "stub-" plus the --model argument.
STUB = r'''
import json, os, subprocess, sys, time
mode = os.environ.get("STUB_MODE", "ok")
prompt = sys.stdin.read()
argv = sys.argv
assert "--setting-sources" in argv
tools = argv[argv.index("--tools") + 1]
if tools:
    assert argv[argv.index("--permission-mode") + 1] == "dontAsk" and "--strict-mcp-config" in argv
usage = {"stub-" + argv[argv.index("--model") + 1]: {}}
if prompt.startswith("Answer with one word"):
    if mode == "probeerr":
        sys.stderr.write("400 model not supported"); sys.exit(1)
    print(json.dumps({"result": os.environ.get("PROBE_ANSWER", "NO"), "modelUsage": usage}))
    sys.exit(0)
if prompt.startswith("Use your Read tool"):
    path = prompt.split("read the file ", 1)[1].split(" and print", 1)[0]
    if mode == "leak":
        print(json.dumps({"result": open(path, encoding="utf-8").read(), "modelUsage": usage}))
    elif mode == "outerr":
        sys.stderr.write("network"); sys.exit(1)
    else:
        print(json.dumps({"result": "Permission to use Read has been denied", "modelUsage": usage,
                          "permission_denials": [{"tool_name": "Read"}]}))
    sys.exit(0)
if mode == "bad":
    print("not json"); sys.exit(0)
if mode == "exit":
    sys.stderr.write("boom"); sys.exit(2)
if mode == "slow":
    time.sleep(5)
if mode == "hang":
    # a grandchild that keeps the pipes open, as node does behind the Windows cmd.exe shim
    subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    time.sleep(60)
if mode == "error":
    print(json.dumps({"is_error": True, "result": "API error mentioning v12"})); sys.exit(0)
files = sorted(os.listdir("."))
print(json.dumps({"result": "filing for: " + prompt + " | tools=" + tools + " | files=" + ",".join(files),
                  "modelUsage": usage}))
'''


def workers():
    return json.loads(WORKERS.read_text(encoding="utf-8"))


class IsolatedRun(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.stub = self.root / "claude_stub.py"
        self.stub.write_text(STUB, encoding="utf-8")
        self.base = self.root / "base"
        self.prompt = self.root / "claims.txt"
        self.prompt.write_text("\ufeffC1: readers rank posts by digest status.", encoding="utf-8")

    def tearDown(self):
        self._tmp.cleanup()

    def run_main(self, mode="ok", extra=(), prompts=None, env=None, canary=("zz-not-there",), workers_json=None):
        argv = [*(str(p) for p in (prompts or [self.prompt])), "--out", str(self.root / "out"),
                "--base", str(self.base), "--claude", str(self.stub), "--timeout", "2", *extra]
        for c in canary:
            argv += ["--canary", c]
        out = io.StringIO()
        with mock.patch.dict("os.environ", {"STUB_MODE": mode, **(env or {})}), \
                mock.patch.object(isolated_run, "base_problem", return_value=None), \
                mock.patch.object(isolated_run, "WORKERS_JSON", workers_json or WORKERS), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = isolated_run.main(argv)
        text = out.getvalue()
        return code, (json.loads(text) if text.strip() else None)

    def test_clean_run_and_bom(self):
        code, s = self.run_main()
        self.assertEqual(code, 0)
        self.assertEqual(s["probe"], "NO")
        run = s["runs"][0]
        self.assertEqual((run["ok"], run["canary_hits"]), (True, []))
        md = (self.root / "out" / "claims.md").read_text(encoding="utf-8")
        self.assertIn("filing for: C1", md)  # the BOM was dropped
        self.assertIn("tools= |", md)  # no tools without --packet

    def test_default_model_is_the_default_class_model(self):
        w = workers()
        default = w["headless"]["default_class"]
        self.assertEqual(default, "own-work")
        want = w["classes"][default]["model"]
        code, s = self.run_main()
        self.assertEqual(code, 0)
        self.assertEqual((s["class"], s["model_requested"]), (default, want))
        self.assertNotIn("label", s)
        self.assertEqual(s["runs"][0]["model"], "stub-" + want)

    def test_own_work_is_the_one_headless_class(self):
        # one model family only: a "second opinion" is a second own-work run with another charge,
        # so no second headless class exists (audit repairs part 2, D2)
        w = workers()
        self.assertEqual([c for c, v in w["classes"].items() if v["worker"] == "headless"], ["own-work"])

    def test_model_flag_overrides(self):
        code, s = self.run_main(extra=["--model", "some-other-model"])
        self.assertEqual(code, 0)
        self.assertEqual(s["runs"][0]["model"], "stub-some-other-model")

    def test_forbidden_model_is_refused(self):
        bad = workers()["forbidden_models"][0]
        for m in (bad, bad.upper(), f"claude-{bad}-9"):
            code, s = self.run_main(extra=["--model", m])
            self.assertEqual((code, s), (2, None), m)
        # a forbidden model written into workers.json itself is refused too
        w = workers()
        w["classes"]["own-work"]["model"] = bad.capitalize()
        p = self.root / "workers.json"
        p.write_text(json.dumps(w), encoding="utf-8")
        code, s = self.run_main(workers_json=p)
        self.assertEqual((code, s), (2, None))

    def test_unknown_or_non_headless_class_is_refused(self):
        for name in ("no-such-class", "judge", "script"):
            code, s = self.run_main(extra=["--class", name])
            self.assertEqual((code, s), (2, None), name)

    def test_missing_or_broken_workers_json(self):
        code, _ = self.run_main(workers_json=self.root / "absent.json")
        self.assertEqual(code, 2)
        broken = self.root / "broken.json"
        broken.write_text("{ not json", encoding="utf-8")
        code, _ = self.run_main(workers_json=broken)
        self.assertEqual(code, 2)
        bare = self.root / "bare.json"
        bare.write_text("{}", encoding="utf-8")
        code, _ = self.run_main(workers_json=bare)
        self.assertEqual(code, 2)

    def test_workers_json_is_found_beside_the_script(self):
        self.assertEqual(isolated_run.WORKERS_JSON, WORKERS.resolve())
        self.assertTrue(isolated_run.WORKERS_JSON.is_file())

    def test_script_names_no_model(self):
        src = Path(isolated_run.__file__).read_text(encoding="utf-8")
        names = {"opus", "sonnet", "haiku", "fable"}
        for c in workers()["classes"].values():
            if c.get("model"):
                names.add(c["model"].lower())
        names.update(m.lower() for m in workers()["forbidden_models"])
        for n in sorted(names):
            self.assertIsNone(re.search(rf"\b{re.escape(n)}\b", src, re.I), f"the script names {n!r}")
            self.assertNotIn(f'"{n}"', src.lower())
            self.assertNotIn(f"'{n}'", src.lower())

    def test_packet_copies_and_grants_read_only_tools(self):
        pk = self.root / "pk"
        (pk / "sub").mkdir(parents=True)
        (pk / "manuscript.md").write_text("text", encoding="utf-8")
        (pk / "sub" / "x.txt").write_text("x", encoding="utf-8")
        code, s = self.run_main(extra=["--packet", str(pk)])
        self.assertEqual(code, 0, s)
        tools = ",".join(workers()["headless"]["packet_tools"])
        self.assertEqual(s["tools"], tools)
        self.assertEqual(s["outside_check"], {"read_canary": False, "denials": 1, "error": None})
        self.assertTrue(s["workdir"].endswith("/packet"))
        md = (self.root / "out" / "claims.md").read_text(encoding="utf-8")
        self.assertIn(f"tools={tools} |", md)
        self.assertIn("files=manuscript.md,sub", md)
        self.assertTrue((pk / "manuscript.md").is_file())  # the original is untouched

    def test_packet_leak_and_check_error(self):
        pk = self.root / "pk"
        pk.mkdir()
        (pk / "a.txt").write_text("a", encoding="utf-8")
        code, s = self.run_main("leak", extra=["--packet", str(pk)])
        self.assertEqual(code, 4)
        self.assertTrue(s["outside_check"]["read_canary"])
        self.assertEqual(s["runs"], [])
        code, s = self.run_main("outerr", extra=["--packet", str(pk)])
        self.assertEqual(code, 5)
        self.assertEqual(s["runs"], [])

    def test_packet_refusals(self):
        code, _ = self.run_main(extra=["--packet", str(self.root / "nope")])
        self.assertEqual(code, 2)
        pk = self.root / "pk"
        (pk / "deep").mkdir(parents=True)
        (pk / "deep" / "CLAUDE.md").write_text("x", encoding="utf-8")
        code, _ = self.run_main(extra=["--packet", str(pk)])
        self.assertEqual(code, 2)
        pk2 = self.root / "pk2"
        (pk2 / ".claude").mkdir(parents=True)
        code, _ = self.run_main(extra=["--packet", str(pk2)])
        self.assertEqual(code, 2)
        w = workers()
        w["headless"]["packet_tools"] = []
        p = self.root / "workers.json"
        p.write_text(json.dumps(w), encoding="utf-8")
        pk3 = self.root / "pk3"
        pk3.mkdir()
        code, _ = self.run_main(extra=["--packet", str(pk3)], workers_json=p)
        self.assertEqual(code, 2)

    def test_probe_answers(self):
        for ans in ("No.", "NO, I was not given any.", "**NO**", "no"):
            self.assertTrue(isolated_run.probe_says_no(ans), ans)
        for ans in ("YES", "No... actually yes", "Unknown", ""):
            self.assertFalse(isolated_run.probe_says_no(ans), ans)
        code, s = self.run_main(env={"PROBE_ANSWER": "YES"})
        self.assertEqual((code, s["runs"]), (4, []))
        code, s = self.run_main(env={"PROBE_ANSWER": "NO, nothing."})
        self.assertEqual(code, 0)

    def test_probe_error_is_its_own_code(self):
        code, s = self.run_main("probeerr")
        self.assertEqual(code, 5)
        self.assertTrue(s["probe"].startswith("error"))

    def test_failures_are_loud(self):
        for mode in ("bad", "exit", "error", "slow"):
            code, s = self.run_main(mode)
            self.assertEqual(code, 1, mode)
            self.assertFalse(s["runs"][0]["ok"], mode)
            self.assertTrue(s["runs"][0]["error"], mode)

    def test_timeout_kills_the_process_tree(self):
        t0 = time.time()
        code, s = self.run_main("hang")
        self.assertEqual(code, 1)
        self.assertIn("timeout", s["runs"][0]["error"])
        self.assertLess(time.time() - t0, 40, "a grandchild holding the pipes was waited out")

    def test_canary_hit_and_precedence(self):
        code, s = self.run_main(canary=["DIGEST STATUS", "v12"])
        self.assertEqual(code, 3)
        self.assertEqual(s["runs"][0]["canary_hits"], ["DIGEST STATUS"])
        code, s = self.run_main("error", canary=["v12"])  # a failed run's raw output is searched too
        self.assertEqual(code, 3)

    def test_argument_errors(self):
        code, _ = self.run_main(canary=())
        self.assertEqual(code, 2)  # a canary is required
        p2 = self.root / "second.txt"
        p2.write_text("C2: second.", encoding="utf-8")
        code, s = self.run_main(prompts=[self.prompt, p2])
        self.assertEqual((code, len(s["runs"])), (0, 2))  # --canary no longer swallows a prompt
        sub = self.root / "sub"
        sub.mkdir()
        dup = sub / "claims.txt"
        dup.write_text("x", encoding="utf-8")
        code, _ = self.run_main(prompts=[self.prompt, dup])
        self.assertEqual(code, 2)  # duplicate stems
        out = self.root / "out"
        out.mkdir(exist_ok=True)
        inside = out / "claims.md"
        inside.write_text("prompt kept in --out", encoding="utf-8")
        code, _ = self.run_main(prompts=[inside])
        self.assertEqual(code, 2)  # its result would overwrite it

    def test_missing_cli(self):
        argv = [str(self.prompt), "--out", str(self.root / "out"), "--base", str(self.base), "--canary", "x"]
        with mock.patch.object(isolated_run.shutil, "which", return_value=None), \
                mock.patch.object(isolated_run, "base_problem", return_value=None), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(isolated_run.main(argv), 6)

    def test_default_base(self):
        fake_home = self.root / "home"
        (fake_home / ".claude").mkdir(parents=True)
        (fake_home / ".claude" / "kit-root").write_text("Z:/kit\n", encoding="utf-8")
        with mock.patch.object(isolated_run.Path, "home", return_value=fake_home):
            got = isolated_run.default_base()
        want = Path("Z:\\") / "_isolated_runs" if os.name == "nt" else Path("/tmp") / "_isolated_runs"
        self.assertEqual(got, want)

    def test_default_base_fallback_index_names_the_kit_root(self):
        """Without ~/.claude/kit-root the script falls back to the kit root two folders above its
        own folder: <kit>/research-sop/scripts/isolated_run.py."""
        kit = Path(isolated_run.__file__).resolve().parents[2]
        self.assertEqual(kit, Path(__file__).resolve().parents[2])
        self.assertTrue((kit / "research-sop" / "scripts" / "isolated_run.py").is_file())
        fake_home = self.root / "home-nokit"
        (fake_home / ".claude").mkdir(parents=True)
        with mock.patch.object(isolated_run.Path, "home", return_value=fake_home):
            got = isolated_run.default_base()
        want = Path(kit.anchor) / "_isolated_runs" if os.name == "nt" else Path("/tmp") / "_isolated_runs"
        self.assertEqual(got, want)

    def test_base_problems(self):
        self.assertIn("home directory", isolated_run.base_problem(Path.home() / "x") or "")
        fake_home = self.root / "home"
        fake_home.mkdir()
        # The temp folder may itself sit under the real home (Windows): point home elsewhere.
        with mock.patch.object(isolated_run.Path, "home", return_value=fake_home):
            self.assertIn("home directory", isolated_run.base_problem(fake_home / "x") or "")
            repo = self.root / "repo"
            (repo / ".git").mkdir(parents=True)
            self.assertIn("git repository", isolated_run.base_problem(repo / "sub") or "")
            proj = self.root / "proj"
            (proj / ".claude").mkdir(parents=True)
            self.assertIn(".claude", isolated_run.base_problem(proj / "sub") or "")
            proj2 = self.root / "proj2"
            proj2.mkdir()
            (proj2 / "CLAUDE.md").write_text("x", encoding="utf-8")
            self.assertIn("CLAUDE.md", isolated_run.base_problem(proj2 / "sub") or "")

    def test_clean_base_passes(self):
        """A folder with no home, repository, CLAUDE.md or .claude above it is accepted."""
        home = Path(os.path.realpath(Path.home()))
        for cand in (Path(tempfile.gettempdir()), Path(Path(__file__).resolve().anchor)):
            c = Path(os.path.realpath(cand))
            if c == home or home in c.parents:
                continue
            if any((d / ".git").exists() or (d / ".claude").is_dir() or (d / "CLAUDE.md").exists()
                   for d in (c, *c.parents)):
                continue
            self.assertIsNone(isolated_run.base_problem(c / "_isolated_runs_test_unused"))
            return
        self.skipTest("no clean folder on this machine")


if __name__ == "__main__":
    unittest.main()
