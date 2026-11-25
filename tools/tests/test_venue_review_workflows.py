#!/usr/bin/env python3
"""Tests for the venue-review calibration workflows (skills/venue-review/workflows/*.js), the
deep-research tech-inspiration workflow, the venue-review protocol text, and the kit tools
(tools/install.py, tools/check_sync.py).

The workflow scripts target the Claude Code Workflow tool, whose body may `return` at top
level. Node runs them here with stub agent(), parallel(), pipeline(), phase() and log(), so
the tests check the dry-run prompts, the derived schema values and the real-run control
flow without calling any model. The kit-tool tests run install.py and check_sync.py against
a minimal fake kit and a fake home, never the real kit or the real ~/.claude. Every
generated file goes into a temporary directory.

Run:  python tools/tests/test_venue_review_workflows.py      (workflow tests need node on PATH)
"""
from __future__ import annotations

import copy
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
KIT = Path(__file__).resolve().parents[2]
PLUGIN_SRC = KIT / "research-sop"
SKILLS = PLUGIN_SRC / "skills"
WF = SKILLS / "venue-review" / "workflows"
SCRIPTS = ["writing-calibration", "design-topic-calibration", "verify-amendments"]
NODE = shutil.which("node")
ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")


def targets_for(own_keys: list[str]) -> list[str]:
    """The target enum the workflows derive from the own-draft keys (see
    test_schema_enums_and_columns_follow_own_keys): no drafts -> general, one -> it alone,
    two -> both, more -> all."""
    if not own_keys:
        return ["general"]
    return own_keys + ([] if len(own_keys) == 1 else ["both"] if len(own_keys) == 2 else ["all"])


def own_columns(own_keys: list[str]) -> list[str]:
    return ["own_" + re.sub(r"[^A-Za-z0-9]", "_", k) for k in own_keys]

# Tokens that must not appear in prompts built from args that do not contain them.
FORBIDDEN = re.compile(
    r"(?<![A-Za-z])[A-Za-z]:[\\/]|#[0-9]{4}\b|\bICWSM\b|\bours\b|\bour (?:paper|submission)s?\b",
    re.I,
)

HARNESS = r"""
import { readFileSync } from 'node:fs'
const [script, argsFile, mode, stubFile] = process.argv.slice(2)
const body = readFileSync(script, 'utf8').replace(/^export const meta/m, 'const meta')
const raw = readFileSync(argsFile, 'utf8')
const args = mode === 'string-args' ? raw : JSON.parse(raw)
const stubs = stubFile ? JSON.parse(readFileSync(stubFile, 'utf8')) : {}
const calls = []
const agent = async (prompt, opts = {}) => {
  if (mode !== 'live') throw new Error('agent() called in a dry run: ' + opts.label)
  calls.push({ label: opts.label, phase: opts.phase, model: opts.model || null, required: opts.schema ? opts.schema.required : null, prompt })
  if (opts.label in stubs) return stubs[opts.label]
  const m = opts.label.match(/^([a-z-]+):/)
  if (m && ('*' + m[1]) in stubs) return stubs['*' + m[1]]
  return { stub: opts.label }
}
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


def load_example(name: str) -> dict:
    return json.loads((WF / f"{name}.args.example.json").read_text(encoding="utf-8"))


WORKERS_JSON = PLUGIN_SRC / "rules" / "workers.json"


def workers() -> dict:
    return json.loads(WORKERS_JSON.read_text(encoding="utf-8"))


# The call kind of each prompt label, per workflow (label prefix -> key under
# workers.json workflows.<name>).
KIND = {
    "writing-calibration": {"read": "read", "quotes": "quotes", "synth": "synth", "verify": "verify", "critic": "critic"},
    "design-topic-calibration": {"read": "read", "quotes": "quotes", "synth": "synth", "verify": "verify", "critic": "critic"},
    "verify-amendments": {"check:fidelity": "fidelity", "check:consistency": "consistency", "check:numbers": "numbers",
                          "recheck:resolution": "resolution", "recheck:consistency": "sweep"},
}


def expected_model(name: str, label: str, table: dict | None = None) -> str:
    """The model workers.json gives the call kind behind a label."""
    t = table or workers()
    kinds = KIND[name]
    kind = kinds.get(label) or kinds[label.split(":")[0]]
    return t["classes"][t["workflows"][name][kind]]["model"]


@unittest.skipUnless(NODE, "node is not on PATH")
class WorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(prefix="vr-workflows-")
        cls.dir = Path(cls.tmp.name)
        (cls.dir / "harness.mjs").write_text(HARNESS, encoding="utf-8")
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def run_wf(self, name: str, args, mode: str = "dry", stubs: dict | None = None) -> dict:
        type(self).n += 1
        f = self.dir / f"args-{self.n}.json"
        f.write_text(args if isinstance(args, str) else json.dumps(args), encoding="utf-8")
        cmd = [NODE, str(self.dir / "harness.mjs"), str(WF / f"{name}.js"), str(f), mode]
        if stubs is not None:
            sf = self.dir / f"stubs-{self.n}.json"
            sf.write_text(json.dumps(stubs), encoding="utf-8")
            cmd.append(str(sf))
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(p.returncode, 0, p.stderr)
        return json.loads(p.stdout)

    def dry(self, name: str, args) -> dict:
        r = self.run_wf(name, args)
        self.assertTrue(r["ok"], r.get("error"))
        self.assertEqual(r["calls"], [])
        self.assertTrue(r["out"]["dry_run"])
        return r["out"]

    # ------------------------------------------------------------ static checks
    def test_meta_is_first_and_a_pure_literal(self):
        for name in SCRIPTS:
            src = (WF / f"{name}.js").read_text(encoding="utf-8")
            self.assertTrue(src.startswith("export const meta = {"), name)
            block = src[: src.index("\n}\n") + 2]
            rest = re.sub(r"'(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\"", "S", block)
            self.assertNotIn("`", rest, name)
            self.assertNotIn("...", rest, name)
            rest = re.sub(r"\b\w+\s*:", "", rest.replace("export const meta =", ""))
            self.assertRegex(rest, r"^[\s{}\[\],S]*$", f"{name}: meta has a non-literal part: {rest!r}")
            titles = re.findall(r"title: '([^']+)'", block)
            for t in set(re.findall(r"phase\('([^']+)'\)", src)):
                self.assertIn(t, titles, f"{name}: phase('{t}') missing from meta.phases")

    def test_no_forbidden_constructs_or_project_text(self):
        for name in SCRIPTS:
            src = (WF / f"{name}.js").read_text(encoding="utf-8")
            for bad in ["Date.now", "Math.random", "new Date(", "require(", "import ", "interface "]:
                self.assertNotIn(bad, src, f"{name}: {bad}")
            self.assertNotIn("\\\\\\\\", src, f"{name}: escaped backslash path literal")
            self.assertIsNone(FORBIDDEN.search(src), f"{name}: {FORBIDDEN.search(src)}")
        for name in SCRIPTS:
            ex = (WF / f"{name}.args.example.json").read_text(encoding="utf-8")
            self.assertIsNone(FORBIDDEN.search(ex), f"{name} example: {FORBIDDEN.search(ex)}")

    def test_module_syntax(self):
        # The raw files use the Workflow runtime's top-level return; wrap the body in an
        # async function so node's module check can parse it.
        for name in SCRIPTS:
            src = (WF / f"{name}.js").read_text(encoding="utf-8")
            meta, body = src.split("\n}\n", 1)
            wrapped = f"{meta}\n}}\nexport async function main(args, agent, parallel, pipeline, phase, log) {{\n{body}\n}}\n"
            p = subprocess.run([NODE, "--input-type=module", "--check"], input=wrapped,
                               capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(p.returncode, 0, f"{name}: {p.stderr}")

    # ------------------------------------------------------------ CHI examples (Stage E)
    def test_chi_examples_dry_run_clean(self):
        # papers: reader + quote check; aspects: synth + quote check + verify + final quote check; critic
        expected = {"writing-calibration": 2 * 2 + 3 * 4 + 1, "design-topic-calibration": 2 * 2 + 3 * 4 + 1, "verify-amendments": 3}
        for name in SCRIPTS:
            out = self.dry(name, load_example(name))
            self.assertEqual(len(out["prompts"]), expected[name], name)
            for p in out["prompts"]:
                self.assertIn(p["schema"], out["schemas"], name)
                hit = FORBIDDEN.search(p["prompt"])
                self.assertIsNone(hit, f"{name} {p['label']}: {hit and p['prompt'][max(0, hit.start() - 60):hit.end() + 20]}")

    def test_design_topic_runs_alone_at_phase_0(self):
        args = load_example("design-topic-calibration")
        args.pop("context", None)
        self.assertEqual(args["own"], [])
        self.assertNotIn("digest", args)
        out = self.dry("design-topic-calibration", args)
        self.assertEqual(out["derived"]["bar_columns"], ["axis", "calibration_practice", "gap", "norm_or_free"])
        bar = out["schemas"]["synthesis"]["properties"]["bar_table"]["items"]
        self.assertEqual(bar["required"], ["axis", "calibration_practice", "gap", "norm_or_free"])
        for p in out["prompts"]:
            self.assertNotIn("digest", p["prompt"].lower(), p["label"])
            self.assertNotIn("researcher.md", p["prompt"], p["label"])
        synth = next(p for p in out["prompts"] if p["label"].startswith("synth:"))
        self.assertIn("no researcher or project profile was given", synth["prompt"])
        self.assertIn("leave it empty", synth["prompt"])

    # ------------------------------------------------------------ derived values
    def test_schema_enums_and_columns_follow_own_keys(self):
        base = load_example("writing-calibration")
        cases = {
            0: (["general"], []),
            1: (["alpha"], ["own_alpha"]),
            2: (["alpha", "b-2", "both"], ["own_alpha", "own_b_2"]),
            3: (["alpha", "b-2", "c3", "all"], ["own_alpha", "own_b_2", "own_c3"]),
        }
        keys = ["alpha", "b-2", "c3"]
        for k, (targets, cols) in cases.items():
            args = copy.deepcopy(base)
            args["own"] = [{"key": key, "text": f"outputs/own/{key}.txt"} for key in keys[:k]]
            out = self.dry("writing-calibration", args)
            card = out["schemas"]["card"]["properties"]["borrowable"]["items"]["properties"]["target"]
            move = out["schemas"]["synthesis"]["properties"]["moves"]["items"]
            bar = out["schemas"]["synthesis"]["properties"]["bar_table"]["items"]
            self.assertEqual(card["enum"], targets)
            self.assertEqual(move["properties"]["target"]["enum"], targets)
            self.assertEqual(out["derived"]["targets"], targets)
            self.assertEqual(bar["required"], ["axis", "calibration_practice", *cols, "gap", "norm_or_free"])
            self.assertEqual("own_location" in move["required"], k > 0)
            self.assertEqual(out["schemas"]["verified"]["properties"]["bar_table"], out["schemas"]["synthesis"]["properties"]["bar_table"])
        dt = copy.deepcopy(load_example("design-topic-calibration"))
        dt["own"] = [{"key": "alpha", "text": "outputs/own/alpha.txt", "design_sections": ["methods"]}]
        out = self.dry("design-topic-calibration", dt)
        self.assertEqual(out["derived"]["bar_columns"], ["axis", "calibration_practice", "own_alpha", "gap", "norm_or_free"])

    def test_threshold_is_two_thirds_rounded_down_per_axis(self):
        base = load_example("writing-calibration")
        for n in range(2, 13):
            args = copy.deepcopy(base)
            args["papers"] = [{"key": f"p{i}", "txt": f"Reference/.text/p{i}.txt"} for i in range(n)]
            args["papers"][0]["excluded_axes"] = ["title_abstract"]
            args["papers"][1]["excluded_axes"] = ["appendix structure"]
            out = self.dry("writing-calibration", args)
            norms = {a["aspect"]: a for a in out["derived"]["norms"]}
            ta = norms["title_abstract"]
            self.assertEqual((ta["applicable"], ta["threshold"]), (n - 1, math.floor(2 * (n - 1) / 3)), n)
            self.assertEqual(ta["excluded"], ["p0"])
            other = norms["findings_exhibits"]
            self.assertEqual((other["applicable"], other["threshold"]), (n, math.floor(2 * n / 3)), n)
            # p0's exclusion names an aspect, so it flags p0 only there; p1 names an axis.
            self.assertEqual([f["key"] for f in other["flagged"]], ["p1"])
            self.assertEqual([f["key"] for f in ta["flagged"]], ["p1"])
            synth = next(p for p in out["prompts"] if p["label"] == "synth:findings_exhibits")["prompt"]
            self.assertIn(f"at least {math.floor(2 * n / 3)} of the {n} applicable papers", synth)
            if n > 2:
                self.assertIn(f"{math.floor(2 * (n - 1) / 3)} of {n - 1}", synth)
            ver = next(p for p in out["prompts"] if p["label"] == "verify:title_abstract")["prompt"]
            self.assertIn(f"fewer than {math.floor(2 * (n - 1) / 3)} of the {n - 1} applicable papers", ver)

    def test_path_fields_get_forward_slashes(self):
        args = load_example("writing-calibration")
        args["papers"][0]["txt"] = "Reference\\.text\\Lee2025.txt"
        args["own"] = [{"key": "k", "text": "outputs\\own\\k.txt"}]
        out = self.dry("writing-calibration", args)
        joined = "\n".join(p["prompt"] for p in out["prompts"])
        self.assertIn("Reference/.text/Lee2025.txt", joined)
        self.assertIn("outputs/own/k.txt", joined)
        self.assertNotIn("\\", joined.replace("\\n", ""))

    # ------------------------------------------------------------ args validation
    def test_invalid_args_fail_with_a_named_field(self):
        bad = load_example("writing-calibration")
        del bad["venue"]["name"]
        bad["papers"].append(copy.deepcopy(bad["papers"][0]))
        r = self.run_wf("writing-calibration", bad)
        self.assertFalse(r["ok"])
        self.assertIn("venue.name is required", r["error"])
        self.assertIn("duplicate papers keys: lee2025", r["error"])
        r = self.run_wf("design-topic-calibration", {"venue": {"name": "X"}})
        self.assertFalse(r["ok"])
        self.assertIn("papers must list", r["error"])
        self.assertIn("out_dir (the study folder", r["error"])
        for name in ("writing-calibration", "design-topic-calibration"):
            args = load_example(name)
            del args["out_dir"]
            r = self.run_wf(name, args)
            self.assertFalse(r["ok"], name)
            self.assertIn("out_dir (the study folder", r["error"], name)
        r = self.run_wf("verify-amendments", {"venue": {"name": "X", "fetched": "2026-01-01"}, "amendments": "a.md", "files": [{"path": "x.md"}]})
        self.assertFalse(r["ok"])
        self.assertIn("backup (null for a new file)", r["error"])

    def test_args_passed_as_a_json_string_still_work(self):
        r = self.run_wf("verify-amendments", json.dumps(load_example("verify-amendments")), "string-args")
        self.assertTrue(r["ok"], r.get("error"))

    # ------------------------------------------------------------ verify-amendments
    def test_verify_amendments_modes(self):
        args = load_example("verify-amendments")
        out = self.dry("verify-amendments", args)
        self.assertEqual([p["label"] for p in out["prompts"]], ["check:fidelity", "check:consistency", "check:numbers"])
        fid = out["prompts"][0]["prompt"]
        self.assertIn("(new file, no backup: read it whole)", fid)
        self.assertIn("count them first", fid)
        args["check_notes"] = {"numbers": "UNIQUE-NOTE-7"}
        out = self.dry("verify-amendments", args)
        self.assertIn("UNIQUE-NOTE-7", out["prompts"][2]["prompt"])
        self.assertNotIn("UNIQUE-NOTE-7", out["prompts"][0]["prompt"])
        args["recheck"] = {"findings": "outputs/f.txt", "deviations": "- F1 kept", "notes": {"resolution": "RES-NOTE"}}
        out = self.dry("verify-amendments", args)
        self.assertEqual([p["label"] for p in out["prompts"]], ["recheck:resolution", "recheck:consistency"])
        self.assertIn("RES-NOTE", out["prompts"][0]["prompt"])
        self.assertIn("- F1 kept", out["prompts"][1]["prompt"])

    # ------------------------------------------------------------ real-run control flow
    def test_live_path_with_stub_agents(self):
        for name in SCRIPTS:
            args = load_example(name)
            args["dry_run"] = False
            r = self.run_wf(name, args, "live")
            self.assertTrue(r["ok"], f"{name}: {r.get('error')}")
            labels = [c["label"] for c in r["calls"]]
            if name == "verify-amendments":
                self.assertEqual(sorted(labels), ["check:consistency", "check:fidelity", "check:numbers"])
                self.assertEqual(set(r["out"]), {"fidelity", "consistency", "numbers", "derived"})
            else:
                n, a = len(args["papers"]), len(args["aspects"])
                # stub cards carry no quotes, so no quote check runs: readers, synth + verify, critic
                self.assertEqual(len(labels), n + 2 * a + 1, name)
                self.assertEqual(labels[-1], "critic")
                self.assertEqual(len(r["out"]["aspects"]), a)
                self.assertEqual(set(r["out"]), {"cards", "missing", "quote_checks", "aspects", "critic", "derived"})
                self.assertEqual(r["out"]["quote_checks"]["cards"]["lee2025"]["reason"], "no quotes")
        args = load_example("verify-amendments")
        args.update({"dry_run": False, "recheck": {"findings": "outputs/f.txt"}})
        r = self.run_wf("verify-amendments", args, "live")
        self.assertEqual(sorted(c["label"] for c in r["calls"]), ["recheck:consistency", "recheck:resolution"])

    # ------------------------------------------------------------ workers: class and model per call kind
    def all_runs(self):
        """Every workflow in every mode: (name, args, mode) for dry and live runs."""
        for name in SCRIPTS:
            for live in (False, True):
                args = load_example(name)
                args["dry_run"] = not live
                yield name, args, "live" if live else "dry"
        for live in (False, True):
            args = load_example("verify-amendments")
            args.update({"dry_run": not live, "recheck": {"findings": "outputs/f.txt"}})
            yield "verify-amendments", args, "live" if live else "dry"

    def models_of(self, r: dict, mode: str) -> list[tuple[str, str]]:
        self.assertTrue(r["ok"], r.get("error"))
        rows = r["calls"] if mode == "live" else r["out"]["prompts"]
        self.assertTrue(rows)
        return [(x["label"], x["model"]) for x in rows]

    def test_every_call_takes_its_model_from_workers_json(self):
        """No call without a model, in every dry and live run of every workflow and mode; the
        model is the class model workers.json gives the call kind, with or without args.workers."""
        for with_table in (False, True):
            for name, args, mode in self.all_runs():
                if with_table:
                    args["workers"] = workers()
                for label, model in self.models_of(self.run_wf(name, args, mode), mode):
                    self.assertIsInstance(model, str, f"{name} {mode} {label}")
                    self.assertTrue(model and model != "inherit", f"{name} {mode} {label}")
                    self.assertEqual(model, expected_model(name, label), f"{name} {mode} {label}")
        out = self.dry("writing-calibration", load_example("writing-calibration"))
        by = {p["label"]: p for p in out["prompts"]}
        self.assertEqual(by["quotes:lee2025"]["class"], "fetch")
        self.assertEqual(by["read:lee2025"]["class"], "extract")
        self.assertEqual(by["verify:title_abstract"]["class"], "judge")
        self.assertEqual(out["derived"]["workers"]["quotes"]["from"], "fallback")

    def test_args_workers_is_the_source_and_models_override(self):
        table = workers()
        table["classes"]["judge"]["model"] = "judge-model-x"
        table["workflows"]["writing-calibration"]["read"] = "judge"
        args = load_example("writing-calibration")
        args.update({"dry_run": False, "workers": table})
        calls = self.run_wf("writing-calibration", args, "live")["calls"]
        self.assertTrue(calls)
        for c in calls:
            self.assertEqual(c["model"], expected_model("writing-calibration", c["label"], table), c["label"])
        self.assertTrue(any(c["label"] == "read:lee2025" and c["model"] == "judge-model-x" for c in calls))
        out = self.dry("writing-calibration", dict(args, dry_run=True))
        self.assertEqual(out["derived"]["workers"]["read"], {"class": "judge", "model": "judge-model-x", "from": "args.workers"})
        # args.models overrides one call kind and nothing else
        args = load_example("writing-calibration")
        args.update({"dry_run": False, "models": {"read": "model-y"}})
        calls = self.run_wf("writing-calibration", args, "live")["calls"]
        for c in calls:
            want = "model-y" if c["label"].startswith("read:") else expected_model("writing-calibration", c["label"])
            self.assertEqual(c["model"], want, c["label"])
        args = load_example("verify-amendments")
        args.update({"dry_run": False, "recheck": {"findings": "outputs/f.txt"}, "models": {"sweep": "model-z"}})
        self.assertEqual({c["label"]: c["model"] for c in self.run_wf("verify-amendments", args, "live")["calls"]},
                         {"recheck:resolution": expected_model("verify-amendments", "recheck:resolution"), "recheck:consistency": "model-z"})
        for bad in ({"reader": "x"}, {"read": None}, {"read": ""}):
            args = load_example("writing-calibration")
            args["models"] = bad
            r = self.run_wf("writing-calibration", args)
            self.assertFalse(r["ok"], bad)
            self.assertIn("models.", r["error"])

    def test_forbidden_or_missing_model_stops_the_run(self):
        for name in SCRIPTS:
            kind = next(iter(workers()["workflows"][name]))
            args = load_example(name)
            args["models"] = {kind: "claude-fable-9"}
            r = self.run_wf(name, args)
            self.assertFalse(r["ok"], name)
            self.assertIn("is forbidden", r["error"], name)
            # a table whose class has no model: an error, never an inherited model
            table = workers()
            table["classes"]["judge"]["model"] = None
            table["classes"]["extract"]["model"] = None
            table["classes"]["fetch"]["model"] = None
            args = load_example(name)
            args["workers"] = table
            r = self.run_wf(name, args)
            self.assertFalse(r["ok"], name)
            self.assertIn("no model for the call kind", r["error"], name)
            # a table without this workflow, or naming an unknown or non-agent class
            table = workers()
            del table["workflows"][name]
            args["workers"] = table
            r = self.run_wf(name, args)
            self.assertFalse(r["ok"], name)
            self.assertIn(f"no workflows.{name}", r["error"], name)
            table = workers()
            table["workflows"][name][kind] = "own-work"
            args["workers"] = table
            r = self.run_wf(name, args)
            self.assertFalse(r["ok"], name)
            self.assertIn("not a workflow agent", r["error"], name)
        args = load_example("writing-calibration")
        args["workers"] = "not a table"
        r = self.run_wf("writing-calibration", args)
        self.assertFalse(r["ok"])
        self.assertIn("workers must be the parsed content", r["error"])

    # ------------------------------------------------------------ quote checks by verify_quotes.py
    def quote_stubs(self, name: str, flag_in_synth: bool = True) -> dict:
        """Cards and syntheses with quotes, and quote-check stubs that echo the quotes sent
        (FOUND for each, NOT_FOUND for the one marked BADQUOTE)."""
        if name == "writing-calibration":
            card = {"paper": "p", "abstract": {"moves": [{"n": 1, "moves": "stake", "quote": "card quote one"}]},
                    "borrowable": [{"target": "general", "aspect": "a", "move": "m", "source_quote": "card quote two"}]}
            syn = {"aspect": "a", "norms": [{"id": "N1", "norm": "n", "papers": ["lee2025"], "count": 1, "counterexamples": [],
                                             "evidence": [{"paper": "lee2025", "quote": "BADQUOTE synth" if flag_in_synth else "synth ok"}]}],
                   "free_variables": [], "bar_table": [], "moves": [], "skill_amendments": [], "caveats": ""}
        else:
            card = {"paper": "p", "quotes": [{"field": "design.family", "quote": "card quote one"}],
                    "borrowable": [{"target": "general", "move": "m", "source_quote": "card quote two"}]}
            syn = {"aspect": "a", "norms": [{"id": "N1", "norm": "n", "papers": ["lee2025"], "count": 1, "counterexamples": [],
                                             "evidence": [{"paper": "lee2025", "quote": "BADQUOTE synth" if flag_in_synth else "synth ok"}]}],
                   "free_variables": [], "bar_table": [], "recommendations": [], "pipeline": [], "skill_amendments": [], "caveats": ""}
        ver = dict(syn, check_log=[], quotes_checked=1, quotes_failed=[], summary="s")
        ver["norms"] = [dict(syn["norms"][0], evidence=[{"paper": "lee2025", "quote": "repaired quote"}])]
        return {"*read": card, "*synth": syn, "*verify": ver}

    def echo_rows(self, prompt: str) -> dict:
        items = json.loads(prompt.split("QUOTES (JSON): ", 1)[1])
        return {"command": "python verify_quotes.py ...", "exit_code": 0,
                "results": [{"id": i["id"], "level": "NOT_FOUND" if "BADQUOTE" in i["quote"] else "FOUND", "info": "", "quote": i["quote"]} for i in items]}

    def run_with_quote_echo(self, name: str, args: dict, stubs: dict) -> dict:
        """Run twice: first to read the quote-check prompts, then with stubs that echo them."""
        r = self.run_wf(name, args, "live", stubs)
        self.assertTrue(r["ok"], r.get("error"))
        echo = dict(stubs)
        for c in r["calls"]:
            if c["label"].startswith("quotes:"):
                echo[c["label"]] = self.echo_rows(c["prompt"])
        r = self.run_wf(name, args, "live", echo)
        self.assertTrue(r["ok"], r.get("error"))
        return r

    def test_quotes_step_runs_verify_quotes_and_feeds_the_verifier(self):
        for name in ("writing-calibration", "design-topic-calibration"):
            args = load_example(name)
            args["dry_run"] = False
            r = self.run_with_quote_echo(name, args, self.quote_stubs(name))
            labels = [c["label"] for c in r["calls"]]
            n, a = len(args["papers"]), len(args["aspects"])
            self.assertEqual(len(labels), 2 * n + 4 * a + 1, f"{name}: {labels}")
            for p in args["papers"]:
                self.assertIn(f"quotes:{p['key']}", labels, name)
            by = {c["label"]: c for c in r["calls"]}
            q = by["quotes:lee2025"]
            self.assertEqual(q["model"], expected_model(name, "quotes:lee2025"), name)
            self.assertIn("scripts/verify_quotes.py", q["prompt"])
            self.assertIn('--text "lee2025=Reference/.text/Lee2025', q["prompt"])
            self.assertIn("outputs/reviews/chi-calibration-2026-10-05/quote-checks/card-lee2025.quotes.json", q["prompt"])
            self.assertIn("write no script of your own", q["prompt"])
            sent = json.loads(q["prompt"].split("QUOTES (JSON): ", 1)[1])
            self.assertEqual(sorted(i["quote"] for i in sent), ["card quote one", "card quote two"])
            self.assertTrue(all(i["key"] == "lee2025" for i in sent))
            # the synthesizer sees each card quote's level; the verifier only the flagged rows
            synth = next(c for c in r["calls"] if c["label"].startswith("synth:"))["prompt"]
            self.assertIn('"quote_check":{"status":"checked"', synth)
            self.assertIn('"FOUND"', synth)
            ver = next(c for c in r["calls"] if c["label"].startswith("verify:"))["prompt"]
            check = json.loads(ver.split("QUOTE CHECK (JSON): ", 1)[1].split("\n\nSYNTHESIS", 1)[0])
            self.assertEqual(check["status"], "checked")
            self.assertEqual([f["quote"] for f in check["flagged"]], ["BADQUOTE synth"])
            self.assertEqual(check["flagged"][0]["level"], "NOT_FOUND")
            # a final check runs on the quote the verifier repaired, and only on it
            fin = json.loads(next(c for c in r["calls"] if c["label"].startswith("quotes:final:"))["prompt"].split("QUOTES (JSON): ", 1)[1])
            self.assertEqual([i["quote"] for i in fin], ["repaired quote"])
            qc = r["out"]["quote_checks"]
            self.assertEqual(qc["cards"]["lee2025"]["counts"]["FOUND"], 2)
            self.assertEqual(qc["still_flagged"], [])
            # the returned cards carry no quote_check (verify_quotes.py --result reads them)
            self.assertNotIn("quote_check", r["out"]["cards"][0])

    def test_quote_rows_that_do_not_match_make_the_check_unchecked(self):
        name = "writing-calibration"
        args = load_example(name)
        args["dry_run"] = False
        stubs = self.quote_stubs(name, flag_in_synth=False)
        r = self.run_wf(name, args, "live", stubs)
        echo = dict(stubs)
        for c in r["calls"]:
            if c["label"].startswith("quotes:"):
                rows = self.echo_rows(c["prompt"])
                if c["label"].startswith("quotes:synth:"):
                    rows["results"][0]["quote"] = "a quote the agent changed"
                echo[c["label"]] = rows
        echo["quotes:okafor2026"] = None  # the checker died
        r = self.run_wf(name, args, "live", echo)
        self.assertTrue(r["ok"], r.get("error"))
        qc = r["out"]["quote_checks"]
        self.assertEqual(qc["cards"]["okafor2026"]["status"], "unchecked")
        self.assertIn("returned nothing", qc["cards"]["okafor2026"]["reason"])
        synth_check = qc["syntheses"]["title_abstract"]
        self.assertEqual(synth_check["status"], "unchecked")
        self.assertIn("do not match the quotes sent", synth_check["reason"])
        ver = next(c for c in r["calls"] if c["label"] == "verify:title_abstract")["prompt"]
        check = json.loads(ver.split("QUOTE CHECK (JSON): ", 1)[1].split("\n\nSYNTHESIS", 1)[0])
        self.assertEqual([(f["quote"], f["level"]) for f in check["flagged"]], [("synth ok", "UNCHECKED")])  # every quote goes to the verifier

    def test_verify_prompt_reads_only_flagged_quotes(self):
        for name in ("writing-calibration", "design-topic-calibration"):
            out = self.dry(name, load_example(name))
            ver = next(p for p in out["prompts"] if p["label"].startswith("verify:"))["prompt"]
            self.assertIn("Do not re-check a quote the script found", ver)
            self.assertIn('Read only the rows in its "flagged" list', ver)
            self.assertIn("WINDOW, its weakest match", ver)
            self.assertIn("Norm counts", ver)
            self.assertIn("QUOTE CHECK (JSON): <QUOTE CHECK", ver)
            self.assertNotIn("For every item in the synthesis below", ver)
            self.assertNotIn("find each in the named paper's text", ver)
            self.assertNotIn("Own quotes: find them", ver)
            labels = [p["label"] for p in out["prompts"]]
            self.assertEqual(labels.index("quotes:lee2025"), len(load_example(name)["papers"]))  # right after the readers
            for p in out["prompts"]:
                if p["label"].startswith("quotes:"):
                    self.assertEqual((p["phase"], p["schema"], p["class"]), ("Quotes", "quote_check", "fetch"), p["label"])
                    self.assertIn("verify_quotes.py", p["prompt"])
        readme = (WF / "README.md").read_text(encoding="utf-8")
        run_order = readme[readme.index("## Run order"):readme.index("## Args")]
        self.assertNotIn("re-checks the quotes", run_order)
        self.assertNotIn("python <plugin>/scripts/verify_quotes.py", run_order)

    # ------------------------------------------------------------ plugin_root and home_root
    # The scripts derive every path from two args: plugin_root (the plugin's research-sop folder,
    # default the fixed release folder) and home_root (the researcher's data folder, no default).
    DEFAULT_PLUGIN = "~/.claude/research-kit/research-sop"

    def prompts_text(self, out) -> str:
        return "\n".join(p["prompt"] for p in out["prompts"])

    def test_plugin_root_defaults_to_the_release_folder_and_can_be_set(self):
        args = load_example("design-topic-calibration")
        text = self.prompts_text(self.dry("design-topic-calibration", args))
        self.assertIn(f"{self.DEFAULT_PLUGIN}/rules/sop/", text)
        self.assertIn("phase-2.md for research design", text)
        self.assertIn("rules for the skill files listed under Skills to apply", text)  # the study's object comes from args
        self.assertIn(f"{self.DEFAULT_PLUGIN}/scripts/verify_quotes.py", text)
        self.assertNotIn("~/.claude/skills", text)
        self.assertNotIn("~/.claude/research-sop", text)
        args["plugin_root"] = "/opt/p/research-sop/"
        text = self.prompts_text(self.dry("design-topic-calibration", args))
        self.assertIn("/opt/p/research-sop/rules/sop/", text)
        self.assertIn("/opt/p/research-sop/scripts/verify_quotes.py", text)
        self.assertNotIn(self.DEFAULT_PLUGIN, text)
        # the old roots are no longer read
        args = load_example("design-topic-calibration")
        args.update({"skills_root": "/old/skills", "sop_root": "/old/sop"})
        text = self.prompts_text(self.dry("design-topic-calibration", args))
        self.assertNotIn("/old/", text)
        self.assertIn(f"{self.DEFAULT_PLUGIN}/rules/sop/", text)
        # no prompt or example names a moved path
        for name in SCRIPTS:
            texts = [self.prompts_text(self.dry(name, load_example(name))), (WF / f"{name}.args.example.json").read_text(encoding="utf-8"),
                     (WF / f"{name}.js").read_text(encoding="utf-8")]
            for t in texts:
                self.assertIsNone(re.search(r"shared/SOP\.md|shared/behaviour-rules|skills/[a-z-]+/scripts/|skill-index\.md §5|section 5 \(the tier", t), name)
        # the writing pass names no skill's file in its code: the readers' lens is the study's object,
        # listed in its args (lens_files), and an aspect without skill_files falls back to it
        js = "".join((WF / f"{n}.js").read_text(encoding="utf-8") for n in SCRIPTS)
        self.assertIsNone(re.search(r"skills/(?!venue-review/)[a-z-]+/(?:units|templates)/", js))
        args = load_example("writing-calibration")
        for a in args["aspects"]:
            a.pop("skill_files", None)
        args["lens_files"] = ["/opt/p/lens/readability.md", "/opt/p/lens/section-results.md"]
        text = self.prompts_text(self.dry("writing-calibration", args))
        self.assertIn("- /opt/p/lens/readability.md\n- /opt/p/lens/section-results.md", text)
        self.assertIn("/opt/p/lens/readability.md; /opt/p/lens/section-results.md", text)
        args.pop("lens_files")
        r = self.run_wf("writing-calibration", args)
        self.assertIn("lens_files", json.dumps(r))

    def test_venue_profile_defaults_under_home_root_and_one_of_the_two_is_required(self):
        for name in SCRIPTS:
            args = load_example(name)
            args["home_root"] = "/data/research-home/"
            args["venue"].pop("profile", None)
            text = self.prompts_text(self.dry(name, args))
            self.assertIn("/data/research-home/venues/chi.md", text, name)
            # an explicit profile wins, and then home_root is not needed
            args["venue"]["profile"] = "/elsewhere/chi-2026.md"
            args.pop("home_root")
            text = self.prompts_text(self.dry(name, args))
            self.assertIn("/elsewhere/chi-2026.md", text, name)
            self.assertNotIn("/data/research-home/venues/chi.md", text, name)
            # neither: a named problem
            del args["venue"]["profile"]
            r = self.run_wf(name, args)
            self.assertFalse(r["ok"], name)
            self.assertIn("venue.profile (path of the venue profile) or home_root", r["error"], name)

    def test_examples_use_placeholders_not_machine_paths(self):
        for name in SCRIPTS:
            ex = (WF / f"{name}.args.example.json").read_text(encoding="utf-8")
            self.assertNotIn("skills_root", ex, name)
            self.assertNotIn("sop_root", ex, name)
            self.assertNotIn("<home>", ex, name)
            self.assertNotIn("~/.claude", ex, name)
            self.assertNotRegex(ex, r"\.claude[\\/]skills|references[\\/]venues", name)


# ====================================================================== tech-inspiration
# The deep-research tech-inspiration workflow (skills/deep-research/workflows/tech-inspiration.js).
# This harness also takes a stub file: {label: return value} or {"*<stage>": value} for every
# label of that stage, so the real-run control flow, the coverage assertions and the
# forbidden-token check can be exercised without a model.
DR = SKILLS / "deep-research"
TI = DR / "workflows"
STUB_HARNESS = r"""
import { readFileSync } from 'node:fs'
const [script, argsFile, mode, stubFile] = process.argv.slice(2)
const body = readFileSync(script, 'utf8').replace(/^export const meta/m, 'const meta')
const args = JSON.parse(readFileSync(argsFile, 'utf8'))
const stubs = stubFile ? JSON.parse(readFileSync(stubFile, 'utf8')) : {}
const calls = []
const agent = async (prompt, opts = {}) => {
  if (mode === 'dry') throw new Error('agent() called in a dry run: ' + opts.label)
  calls.push({ label: opts.label, phase: opts.phase, model: opts.model || null, effort: opts.effort || null, chars: prompt.length, sliced: /\.slice\(/.test(prompt), prompt })
  if (opts.label in stubs) return stubs[opts.label]
  const m = opts.label.match(/^([a-z-]+):/)
  if (m && ('*' + m[1]) in stubs) return stubs['*' + m[1]]
  return { stub: opts.label }
}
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


def ti_example() -> dict:
    return json.loads((TI / "tech-inspiration.args.example.json").read_text(encoding="utf-8"))


def ti_model(kind: str, table: dict | None = None) -> str:
    t = table or workers()
    return t["classes"][t["workflows"]["tech-inspiration"][kind]]["model"]


def ti_class(kind: str) -> str:
    return workers()["workflows"]["tech-inspiration"][kind]


def ti_echo(prompt: str, level_of=lambda q: "FOUND") -> dict:
    """A quote-check return that copies the quotes sent, with the level level_of gives."""
    items = json.loads(prompt.split("QUOTES (JSON): ", 1)[1])
    return {"command": "python verify_quotes.py ...", "exit_code": 0, "quotes_file": "q", "output_file": "o",
            "results": [{"id": i["id"], "key": i["key"], "source": i["key"], "level": level_of(i["quote"]), "info": "", "quote": i["quote"]} for i in items]}


def ti_card(rank: int, theme: str, line: str) -> dict:
    return {"rank": rank, "id": f"doc-{rank}", "theme": theme, "file": f"Reference/_tech-inspiration/doc-{rank}.pdf",
            "title": f"Doc {rank}", "org": "Org", "date": "2026-01", "citable_as": "blog post", "self_report": False,
            "claim_type": "n/a", "what_it_is": "w", "read_scope": "s",
            "lessons": [{"id": "l1", "practice": "p", "quote": "q", "locator": "p. 1", "transfer": "direct", "numbers": [],
                         "applies_to": [line], "kind": "measurement", "how_to_apply": "h", "our_inference": "", "secondhand": ""}],
            "discovery_claims_checked": [], "caveats": [], "cite_warnings": []}


@unittest.skipUnless(NODE, "node is not on PATH")
class TechInspirationWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(prefix="ti-workflow-")
        cls.dir = Path(cls.tmp.name)
        (cls.dir / "harness.mjs").write_text(STUB_HARNESS, encoding="utf-8")
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def run_wf(self, args, mode="dry", stubs=None) -> dict:
        type(self).n += 1
        f = self.dir / f"args-{self.n}.json"
        f.write_text(json.dumps(args), encoding="utf-8")
        cmd = [NODE, str(self.dir / "harness.mjs"), str(TI / "tech-inspiration.js"), str(f), mode]
        if stubs is not None:
            sf = self.dir / f"stubs-{self.n}.json"
            sf.write_text(json.dumps(stubs), encoding="utf-8")
            cmd.append(str(sf))
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(p.returncode, 0, p.stderr)
        return json.loads(p.stdout)

    def dry(self, args) -> dict:
        r = self.run_wf(args)
        self.assertTrue(r["ok"], r.get("error"))
        self.assertEqual(r["calls"], [])
        self.assertTrue(r["out"]["dry_run"])
        return r["out"]

    def read_args(self, n=3, anchor=(2,)) -> dict:
        a = ti_example()
        a.update({"mode": "read", "reading_list": "outputs/literature/x/reading-list.json", "n_docs": n, "anchor_ranks": list(anchor)})
        return a

    def synth_args(self) -> dict:
        a = ti_example()
        t = a["themes"]
        a.update({"mode": "synthesize", "reading_list": "outputs/literature/x/reading-list.json", "cards_file": "outputs/literature/x/cards.json",
                  "cards_index": [
                      {"rank": 1, "id": "a", "theme": t[0], "file": "outputs/literature/x/cards/rank-01.json", "lessons": [{"id": "l1", "status": "FOUND"}, {"id": "l2", "status": "NOT_FOUND"}]},
                      {"rank": 2, "id": "b", "theme": t[2], "file": "outputs/literature/x/cards/rank-02.json", "lessons": [{"id": "m1", "status": "LOOSE"}]},
                  ]})
        return a

    # ------------------------------------------------------------ static checks
    def test_meta_is_first_and_a_pure_literal(self):
        src = (TI / "tech-inspiration.js").read_text(encoding="utf-8")
        self.assertTrue(src.startswith("export const meta = {"))
        block = src[: src.index("\n}\n") + 2]
        rest = re.sub(r"'(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\"", "S", block)
        self.assertNotIn("`", rest)
        self.assertNotIn("...", rest)
        rest = re.sub(r"\b\w+\s*:", "", rest.replace("export const meta =", ""))
        self.assertRegex(rest, r"^[\s{}\[\],S]*$", f"meta has a non-literal part: {rest!r}")
        titles = re.findall(r"title: '([^']+)'", block)
        for t in set(re.findall(r"phase\('([^']+)'\)", src)):
            self.assertIn(t, titles, f"phase('{t}') missing from meta.phases")

    def test_module_syntax(self):
        src = (TI / "tech-inspiration.js").read_text(encoding="utf-8")
        meta, body = src.split("\n}\n", 1)
        wrapped = f"{meta}\n}}\nexport async function main(args, agent, parallel, pipeline, phase, log) {{\n{body}\n}}\n"
        p = subprocess.run([NODE, "--input-type=module", "--check"], input=wrapped, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(p.returncode, 0, p.stderr)

    def test_no_slice_no_forbidden_constructs_no_project_text(self):
        src = (TI / "tech-inspiration.js").read_text(encoding="utf-8")
        for bad in [".slice(", ".substring(", ".substr(", "Date.now", "Math.random", "new Date(", "require(", "import ", "interface "]:
            self.assertNotIn(bad, src, bad)
        self.assertIsNone(FORBIDDEN.search(src), FORBIDDEN.search(src))
        for name in ["tech-inspiration.args.example.json", "README.md"]:
            # Example and Provenance lines may name the first run's project (CONTRACT §3); rule text may not.
            text = "\n".join(ln for ln in (TI / name).read_text(encoding="utf-8").splitlines()
                             if not re.match(r"^\s*(?:-\s*)?(?:Example \(|Provenance:)", ln))
            hit = FORBIDDEN.search(text)
            self.assertIsNone(hit, f"{name}: {hit and text[max(0, hit.start() - 60):hit.end() + 20]}")

    def test_stream_keys_match_the_streams_reference(self):
        src = (TI / "tech-inspiration.js").read_text(encoding="utf-8")
        block = src[src.index("const TEMPLATES = {"): src.index("\n}\n", src.index("const TEMPLATES = {"))]
        in_script = re.findall(r"^\s*'([a-z-]+)':", block, re.M)
        ref = (DR / "units" / "tech-inspiration-streams.md").read_text(encoding="utf-8")
        in_ref = re.findall(r"^### `([a-z-]+)`", ref, re.M)
        self.assertEqual(in_script, in_ref)
        self.assertEqual(len(in_script), 6)
        for slot in ["{phenomenon}", "{orgs}", "{years}"]:
            self.assertIn(slot, block, slot)

    def test_contract_names_the_shipped_files(self):
        for name in ["tech-inspiration.js", "README.md", "tech-inspiration.args.example.json"]:
            self.assertTrue((TI / name).exists(), name)
        for name in ["tech-inspiration-setup.md", "tech-inspiration-agent-rules.md", "tech-inspiration-reading.md",
                     "tech-inspiration-outputs.md", "tech-inspiration-streams.md"]:
            self.assertTrue((DR / "units" / name).exists(), name)

    # ------------------------------------------------------------ dry runs
    def test_discover_dry_run(self):
        out = self.dry(ti_example())
        labels = [p["label"] for p in out["prompts"]]
        self.assertEqual(labels[:6], [f"discover:{k}" for k in out["derived"]["streams"]])
        self.assertEqual(labels[6:12], [f"verify:{k}" for k in out["derived"]["streams"]])
        self.assertEqual(labels[12:], ["select:round1", "discover:gap-1", "verify:gap-1", "select:round2"])
        self.assertEqual(out["derived"]["years_searched"], "2026 and 2025")
        for p in out["prompts"]:
            self.assertIn(p["schema"], out["schemas"])
            self.assertGreater(p["chars"], 0)
            hit = FORBIDDEN.search(p["prompt"])
            self.assertIsNone(hit, f"{p['label']}: {hit and p['prompt'][max(0, hit.start() - 60):hit.end() + 20]}")
        by = {p["label"]: p for p in out["prompts"]}
        self.assertEqual((by["discover:model-reports"]["model"], by["discover:model-reports"]["effort"]), (ti_model("discover"), "medium"))
        self.assertEqual((by["verify:model-reports"]["model"], by["verify:model-reports"]["effort"]), (ti_model("verify"), "low"))
        self.assertEqual((by["discover:gap-1"]["model"], by["verify:gap-1"]["model"]), (ti_model("gapfill"), ti_model("verify")))
        # no stage inherits the session model: every call kind names its model
        self.assertEqual((by["select:round1"]["model"], by["select:round1"]["effort"]), (ti_model("select"), "xhigh"))
        self.assertEqual(by["select:round2"]["model"], ti_model("finalize"))
        self.assertNotIn("inherit", {p["model"] for p in out["prompts"]})
        disc = by["discover:talks-essays"]["prompt"]
        self.assertIn("2026 and 2025", disc)
        self.assertIn("never fetch a URL that ends in .pdf".lower(), disc.lower())
        self.assertIn("assistant-design keynote", disc)  # must_check reached the stream
        self.assertIn("at most 40 searches", disc)
        sel = by["select:round1"]["prompt"]
        self.assertIn("Core size 20-30", sel)
        self.assertIn("labs outside North America", sel)
        self.assertIn("streams/model-reports.verify.json", sel)
        self.assertNotIn("technical_lesson\":", sel)  # candidates reach the selector by path, not as a dump
        cand = out["schemas"]["discovery"]["properties"]["candidates"]["items"]["properties"]
        self.assertEqual(cand["lines"]["items"]["enum"], ["explain_lab", "field_log"])
        self.assertEqual(cand["layers"]["items"]["enum"], ["measure", "use"])
        self.assertEqual(out["schemas"]["selection"]["properties"]["core"]["items"]["properties"]["theme"]["enum"], ti_example()["themes"])

    def test_read_and_synthesize_dry_runs(self):
        out = self.dry(self.read_args())
        labels = [(p["label"], p["class"], p["model"], p["effort"]) for p in out["prompts"]]
        r, ra, q = ("read", "read_anchor", "quotes")
        self.assertEqual(labels, [("read:1", ti_class(r), ti_model(r), "high"), ("read:2", ti_class(ra), ti_model(ra), "xhigh"), ("read:3", ti_class(r), ti_model(r), "high"),
                                  ("quotes:1", "fetch", ti_model(q), "low"), ("quotes:2", "fetch", ti_model(q), "low"), ("quotes:3", "fetch", ti_model(q), "low")])
        self.assertIn("rank-02.json", out["prompts"][1]["prompt"])
        qp = out["prompts"][3]["prompt"]
        self.assertIn("<QUOTES: the quotes of the card returned by read:1", qp)
        self.assertIn('scripts/verify_quotes.py" --text "r1=<TXT>" --quotes "outputs/literature/tech-inspiration-2026-11-03/quote-checks/rank-01.quotes.json"', qp)
        self.assertIn("write no script of your own", qp)
        self.assertNotIn("Write a short Python script", qp)
        self.assertNotIn("replacement_quote", json.dumps(out["schemas"]["quote_check"]))
        card = out["schemas"]["card"]["properties"]
        self.assertEqual(card["lessons"]["items"]["properties"]["applies_to"]["items"]["enum"], ["explain_lab", "field_log", "general"])
        self.assertEqual(card["lessons"]["items"]["properties"]["transfer"]["enum"], ["direct", "analogy"])
        out = self.dry(self.synth_args())
        labels = [p["label"] for p in out["prompts"]]
        self.assertEqual(len(labels), 6 + 3)
        self.assertEqual(labels[-3:], ["report", "verify-report:script", "verify-report:overclaim"])
        by = {p["label"]: p for p in out["prompts"]}
        self.assertEqual((by["verify-report:script"]["class"], by["verify-report:script"]["model"], by["verify-report:script"]["effort"]), ("fetch", ti_model("report_check"), "low"))
        self.assertEqual((by["verify-report:overclaim"]["model"], by["verify-report:overclaim"]["effort"]), (ti_model("overclaim"), "high"))
        self.assertEqual(by["synth:model-report-eval-methodology"]["model"], ti_model("synth"))
        self.assertEqual(out["derived"]["status_counts"], {"FOUND": 1, "LOOSE": 1, "PARTS": 0, "WINDOW": 0, "REPLACED": 0, "NOT_FOUND": 1, "UNCHECKED": 0})
        self.assertIn("FOUND 1, LOOSE 1, PARTS 0, WINDOW 0, REPLACED 0, NOT_FOUND 1, UNCHECKED 0", by["report"]["prompt"])
        script = by["verify-report:script"]["prompt"]
        self.assertIn("scripts/verify_quotes.py", script)
        self.assertIn("write no script of your own", script)
        self.assertNotIn("Write and run a Python script", script)
        self.assertIn("No card in the index carries its numbers", script)  # the synth args carry no numbers
        self.assertIn("no number was checked", by["verify-report:overclaim"]["prompt"])
        # with numbers in the index, check_numbers.py runs on an index the script builds
        a = self.synth_args()
        a["cards_index"][0]["lessons"][0]["numbers"] = ["12.3% | n=400"]
        out = self.dry(a)
        script = next(p for p in out["prompts"] if p["label"] == "verify-report:script")["prompt"]
        self.assertIn("scripts/check_numbers.py", script)
        self.assertIn("--ok-status FOUND,LOOSE,REPLACED,COUNT", script)
        self.assertIn("| r1:l1 | 12.3% / n=400 | FOUND |", script)
        self.assertIn("| status counts | 2 cards, 3 lessons;", script)
        self.assertNotIn("no number was checked", next(p for p in out["prompts"] if p["label"] == "verify-report:overclaim")["prompt"])
        self.assertIn("cards-index.json", by["synth:model-report-eval-methodology"]["prompt"])
        self.assertIn("list them in ranks_read): 1.", by["synth:model-report-eval-methodology"]["prompt"])

    def test_invalid_args_fail_with_a_named_field(self):
        bad = ti_example()
        bad["mode"] = "wander"
        del bad["lines"]
        r = self.run_wf(bad)
        self.assertFalse(r["ok"])
        self.assertIn("mode must be discover, read or synthesize", r["error"])
        self.assertIn("lines must list the project lines", r["error"])
        a = ti_example()
        a["lines"][0]["key"] = "Explain Lab"
        r = self.run_wf(a)
        self.assertFalse(r["ok"])
        self.assertIn("line keys are slugs", r["error"])
        s = self.synth_args()
        s["cards_index"][0]["theme"] = "no such theme"
        r = self.run_wf(s)
        self.assertFalse(r["ok"])
        self.assertIn("is not in themes", r["error"])
        s = self.synth_args()
        s["synthesis_tier"] = "judge"
        r = self.run_wf(s)
        self.assertFalse(r["ok"])
        self.assertIn("synthesis_tier is no longer read", r["error"])
        for bad, msg in (({"effort": {"floor": "low"}}, "effort.floor"), ({"effort": {"read": "huge"}}, "effort.read"),
                         ({"models": {"floor": "x"}}, "models.floor"), ({"models": {"select": "claude-fable-2"}}, "is forbidden")):
            a = ti_example()
            a.update(bad)
            r = self.run_wf(a)
            self.assertFalse(r["ok"], bad)
            self.assertIn(msg, r["error"], bad)

    def test_models_come_from_workers_json_in_every_mode(self):
        modes = [ti_example(), self.read_args(), self.synth_args()]
        for with_table in (False, True):
            for a in modes:
                a = copy.deepcopy(a)
                if with_table:
                    a["workers"] = workers()
                out = self.dry(a)
                for p in out["prompts"]:
                    self.assertTrue(isinstance(p["model"], str) and p["model"] and p["model"] != "inherit", p["label"])
                    self.assertTrue(p["effort"], p["label"])
                kinds = out["derived"]["workers"]
                self.assertEqual({k: v["model"] for k, v in kinds.items()}, {k: ti_model(k) for k in workers()["workflows"]["tech-inspiration"]})
        table = workers()
        table["classes"]["judge"]["model"] = "judge-x"
        a = ti_example()
        a.update({"workers": table, "models": {"discover": "disc-y"}})
        by = {p["label"]: p["model"] for p in self.dry(a)["prompts"]}
        self.assertEqual((by["select:round1"], by["discover:model-reports"], by["verify:model-reports"]), ("judge-x", "disc-y", ti_model("verify")))
        table["classes"]["extract"]["model"] = None
        a = ti_example()
        a["workers"] = table
        r = self.run_wf(a)
        self.assertFalse(r["ok"])
        self.assertIn("no model for the call kind", r["error"])

    # ------------------------------------------------------------ real-run control flow with stubs
    def discover_stubs(self) -> dict:
        t = ti_example()["themes"]
        cand = {"id": "org-2026-a", "title": "T", "org": "O", "date": "2026-01", "doc_type": "blog_post", "canonical_url": "https://example.org/a",
                "opened": True, "evidence_quote": "q", "lines": ["explain_lab"], "technical_lesson": "l"}
        return {
            "*discover": {"stream": "s", "file": "f", "candidates": [cand], "searched": ["q1", "q2"], "searches_used": 2, "searches_refused": ["q3: refused"], "failed_or_blocked": []},
            "*verify": {"stream": "s", "file": "f", "results": [{"id": "org-2026-a", "status": "verified", "quote_found": True, "text_available": "html"}], "failed_or_blocked": []},
            "select:round1": {"file": "sel1", "core": [{"id": "org-2026-a", "rank": 1, "theme": t[0], "reason": "r", "proposed_filename": "x.pdf", "source_url": "u", "text_kind": "html", "read_depth": "full"}],
                              "reserve": [], "dropped": [], "gaps": [{"query_brief": "g", "why": "w"}], "coverage_table": "t", "under_searched": []},
            "select:round2": {"file": "sel2", "core": [], "reserve": [], "dropped": [], "gaps": [], "coverage_table": "t", "under_searched": []},
        }

    def test_discover_live_with_stubs(self):
        args = ti_example()
        args["dry_run"] = False
        r = self.run_wf(args, "live", self.discover_stubs())
        self.assertTrue(r["ok"], r.get("error"))
        labels = [c["label"] for c in r["calls"]]
        self.assertEqual(labels[:6], [f"discover:{k}" for k in r["out"]["derived"]["streams"]])
        self.assertEqual(sorted(labels[6:12]), sorted(f"verify:{k}" for k in r["out"]["derived"]["streams"]))
        self.assertEqual(labels[12:], ["select:round1", "discover:gap-1", "verify:gap-1"])  # the gap found nothing new: no round 2
        self.assertFalse(any(c["sliced"] for c in r["calls"]))
        self.assertEqual(r["out"]["status_counts"], {"verified": 1})
        self.assertEqual(r["out"]["streams"][0]["refused"], 1)
        self.assertIn("| model-reports | 1 | 2 | 1 | 0 |", r["out"]["budget_table"])
        self.assertEqual(r["out"]["gap_streams"][0]["stream"], "gap-1")
        self.assertIn("failed_or_blocked", r["out"]["gap_streams"][0])
        self.assertTrue(any("searches used 12, refused 6" in l for l in r["logs"]), r["logs"])

    def test_forbidden_fetch_route_fails_the_run(self):
        args = ti_example()
        args["dry_run"] = False
        for bad in ["https://r.jina.ai/https://example.org (403 without it)", "curl -k https://example.org/x.pdf", "retried with User-Agent: Mozilla/5.0"]:
            stubs = self.discover_stubs()
            stubs["*discover"]["failed_or_blocked"] = [bad]
            r = self.run_wf(args, "live", stubs)
            self.assertFalse(r["ok"], bad)
            self.assertIn("forbidden fetch route", r["error"])
            self.assertIn("model-reports:", r["error"])

    def test_missing_stream_stops_before_selection(self):
        args = ti_example()
        args["dry_run"] = False
        stubs = self.discover_stubs()
        stubs["discover:eval-science"] = None
        r = self.run_wf(args, "live", stubs)
        self.assertFalse(r["ok"])
        self.assertIn("1 of 6 streams returned nothing (eval-science)", r["error"])
        self.assertNotIn("select:round1", [c["label"] for c in r["calls"]])

    def test_read_coverage_shortfall_throws_and_full_run_merges_statuses(self):
        args = self.read_args()
        args["dry_run"] = False
        t = ti_example()["themes"][0]
        cards = {i: ti_card(i, t, "explain_lab") for i in (1, 2, 3)}
        cards[2]["lessons"][0]["quote"] = "q2 window"
        cards[3]["lessons"][0]["quote"] = "q3 missing"
        cards[1]["lessons"][0]["numbers"] = [{"value": "12.3%", "evidence_type": "empirical", "locator": "Table 2"}]
        level = lambda q: "WINDOW" if "window" in q else "NOT_FOUND" if "missing" in q else "FOUND"
        stubs = {"read:1": cards[1], "read:2": None, "read:3": cards[3],
                 "quotes:1": ti_echo('QUOTES (JSON): [{"id": "L1:l1", "key": "r1", "quote": "q"}]'),
                 "quotes:3": ti_echo('QUOTES (JSON): [{"id": "L1:l1", "key": "r3", "quote": "q3 missing"}]', level)}
        r = self.run_wf(args, "live", stubs)
        self.assertFalse(r["ok"])
        self.assertIn("cards received 2 of 3; missing ranks 2", r["error"])
        self.assertFalse(any(c["sliced"] for c in r["calls"]))
        q1 = next(c for c in r["calls"] if c["label"] == "quotes:1")
        self.assertEqual(json.loads(q1["prompt"].split("QUOTES (JSON): ", 1)[1]), [{"id": "L1:l1", "key": "r1", "quote": "q"}])
        self.assertEqual(q1["model"], ti_model("quotes"))
        stubs["read:2"] = cards[2]
        stubs["quotes:2"] = ti_echo('QUOTES (JSON): [{"id": "L1:l1", "key": "r2", "quote": "q2 window"}]', level)
        r = self.run_wf(args, "live", stubs)
        self.assertTrue(r["ok"], r.get("error"))
        out = r["out"]
        self.assertEqual([c["label"] for c in r["calls"] if c["label"].startswith("read:")], ["read:1", "read:2", "read:3"])
        read2 = next(c for c in r["calls"] if c["label"] == "read:2")
        self.assertEqual((read2["model"], read2["effort"]), (ti_model("read_anchor"), "xhigh"))  # anchor rank
        read1 = next(c for c in r["calls"] if c["label"] == "read:1")
        self.assertEqual((read1["model"], read1["effort"]), (ti_model("read"), "high"))
        self.assertEqual(out["status_counts"], {"FOUND": 1, "LOOSE": 0, "PARTS": 0, "WINDOW": 1, "REPLACED": 0, "NOT_FOUND": 1, "UNCHECKED": 0})
        self.assertEqual(out["cards"][1]["lessons"][0]["quote"], "q2 window")  # the script never replaces a quote
        self.assertEqual(out["cards"][2]["lessons"][0]["quote_status"], "NOT_FOUND")
        self.assertEqual(out["unsupported"], ["2:l1", "3:l1"])
        self.assertEqual(out["index"][0]["lessons"][0]["numbers"], ["12.3%"])
        self.assertEqual(out["cards"][0]["quote_check"]["status"], "checked")
        self.assertEqual([c["file"] for c in out["index"]], [f"outputs/literature/tech-inspiration-2026-11-03/cards/rank-0{i}.json" for i in (1, 2, 3)])
        self.assertEqual(out["missing"], [])
        # a return whose rows do not match the quotes sent leaves the card UNCHECKED
        stubs["quotes:1"] = ti_echo('QUOTES (JSON): [{"id": "L1:l1", "key": "r1", "quote": "another quote"}]')
        out = self.run_wf(args, "live", stubs)["out"]
        self.assertEqual(out["cards"][0]["lessons"][0]["quote_status"], "UNCHECKED")
        self.assertIn("do not match", out["cards"][0]["quote_check"]["reason"])

    def test_synthesize_coverage_and_citation_check(self):
        args = self.synth_args()
        args["dry_run"] = False
        t = args["themes"]
        synth = {"theme": "t", "file": "f", "ranks_read": [1], "ranks_borrowed": [], "lessons_used": [], "lessons_excluded": [], "practices": 2, "summary": "s"}
        stubs = {"*synth": synth,
                 "report": {"file": "r", "sections": ["a"], "quotes_copied": 1, "word_count": 10,
                            "citations": [{"rank": 1, "lesson_id": "l1", "locator": "p1", "section": "2"}, {"rank": 1, "lesson_id": "l2", "locator": "p1", "section": "2"}, {"rank": 9, "lesson_id": "zz", "locator": "", "section": "2"}]},
                 "verify-report:script": {"file": "v", "quote_command": "python verify_quotes.py ...", "quote_exit_code": 1,
                                          "quote_rows": [{"id": "q1", "key": "r1", "level": "FOUND", "quote": "a"}, {"id": "q2", "key": "r2", "level": "NOT_FOUND", "quote": "b"}],
                                          "number_command": "skipped", "number_exit_code": -1, "number_rows": [],
                                          "file_citations": [{"rank": 1, "lesson_id": "l1"}, {"rank": 2, "lesson_id": "m1"}, {"rank": 7, "lesson_id": "x"}]},
                 "verify-report:overclaim": {"file": "v", "problems": [], "citations_checked": 3, "citations_bad": [], "quotes_checked": 1, "numbers_checked": 0}}
        r = self.run_wf(args, "live", stubs)
        self.assertFalse(r["ok"])  # the theme that owns rank 2 reported reading only rank 1
        self.assertIn("ranks 2 not read", r["error"])
        self.assertNotIn("report", [c["label"] for c in r["calls"]])
        stubs["synth:evaluation-science-and-harness-sensitivity"] = dict(synth, ranks_read=[2])
        r = self.run_wf(args, "live", stubs)
        self.assertTrue(r["ok"], r.get("error"))
        cc = r["out"]["citation_check"]
        self.assertEqual((cc["unknown"], cc["unsupported"], cc["cards_uncited"], cc["ok"]), (["9:zz"], ["1:l2 (NOT_FOUND)"], [2], False))
        labels = [c["label"] for c in r["calls"]]
        self.assertEqual(labels[-3:], ["report", "verify-report:script", "verify-report:overclaim"])
        over = next(c for c in r["calls"] if c["label"] == "verify-report:overclaim")["prompt"]
        self.assertIn("9:zz, 1:l2 (NOT_FOUND)", over)  # the flagged citations reach the overclaim reader
        flagged = json.loads(over.split("ROWS THE SCRIPTS FLAGGED (JSON): ", 1)[1])
        self.assertEqual([q["id"] for q in flagged["quotes"]], ["q2"])  # only the rows below LOOSE
        self.assertEqual(flagged["citations_unknown"], ["7:x"])
        self.assertEqual(flagged["citations_not_returned"], ["2:m1", "7:x"])
        self.assertEqual(r["out"]["script_check"]["citations_unknown"], ["7:x"])
        self.assertEqual(r["out"]["citation_check"]["file"]["unknown"], ["7:x"])
        by = {c["label"]: c for c in r["calls"]}
        self.assertEqual(by["verify-report:script"]["model"], ti_model("report_check"))
        self.assertEqual(by["verify-report:overclaim"]["model"], ti_model("overclaim"))
        self.assertFalse(any(c["sliced"] for c in r["calls"]))
        self.assertEqual(len(t), 6)

    # ------------------------------------------------------------ reconstructed provenance args
    def test_plugin_root_and_home_root(self):
        text = lambda out: "\n".join(p["prompt"] for p in out["prompts"])
        a = ti_example()
        out = self.dry(a)
        self.assertIn("~/.claude/research-kit/research-sop/skills/deep-research/units/tech-inspiration-setup.md", text(out))
        self.assertIn("<research-home>/inspiration-index.md", text(out))
        self.assertNotIn("~/.claude/skills", text(out))
        self.assertNotIn("~/.claude/research-sop", text(out))
        a["plugin_root"] = "/opt/p/research-sop/"
        a.update({"skills_root": "/old/skills", "sop_root": "/old/sop"})
        out = self.dry(a)
        self.assertIn("/opt/p/research-sop/skills/deep-research/units/tech-inspiration-setup.md", text(out))
        self.assertNotIn("/old/", text(out))
        # the inspiration index defaults under home_root; one of the two is required when it is read by path
        a = ti_example()
        del a["inspiration_index"]
        a["home_root"] = "/data/research-home/"
        self.assertIn("/data/research-home/inspiration-index.md", text(self.dry(a)))
        del a["home_root"]
        r = self.run_wf(a)
        self.assertFalse(r["ok"])
        self.assertIn("home_root (the research-home path) or inspiration_index is required", r["error"])
        a["already_in_library"] = ["Smith 2025"]
        self.assertTrue(self.run_wf(a)["ok"])

    def test_example_uses_placeholders_not_machine_paths(self):
        ex = (TI / "tech-inspiration.args.example.json").read_text(encoding="utf-8")
        for bad in ("skills_root", "sop_root", "<home>", "~/.claude"):
            self.assertNotIn(bad, ex, bad)

    def test_no_moved_path_in_prompts_or_files(self):
        texts = ["\n".join(p["prompt"] for p in self.dry(a)["prompts"]) for a in (ti_example(), self.read_args(), self.synth_args())]
        texts += [(TI / n).read_text(encoding="utf-8") for n in ("tech-inspiration.js", "tech-inspiration.args.example.json")]
        for t in texts:
            self.assertIsNone(re.search(r"/shared/|shared/SOP\.md|skills/[a-z-]+/scripts/|skill-index\.md §5|floor tier|judge tier|mid tier", t))


# ====================================================================== protocol text
class ProtocolTextTests(unittest.TestCase):
    """The text test that would have caught the 2026-09-29 independence finding: a reviewer
    sub-agent spawned from a project session is not a fresh context, so the protocol names
    the two run modes, rule 1 and the workflow README carry the in-session wording, and no
    rule line promises a fresh or clean context on its own."""
    VR = SKILLS / "venue-review"
    FRESH = re.compile(r"\b(fresh|clean) context\b", re.I)
    ALLOWED = re.compile(r"headless|not a fresh", re.I)

    @staticmethod
    def between(text: str, start: str, stop: str) -> str:
        i = text.index(start)
        return text[i:text.index(stop, i + len(start))]

    def test_reviewer_run_modes_unit_names_both_run_modes(self):
        sec4 = (self.VR / "units" / "reviewer-run-modes.md").read_text(encoding="utf-8")
        for needle in ("headless", "in-session reviewers, memory inherited", "is not a fresh context"):
            self.assertIn(needle, sec4, needle)

    def test_rule_one_and_the_workflow_readme_carry_the_inherited_memory_line(self):
        skill = (self.VR / "SKILL.md").read_text(encoding="utf-8")
        rule1 = self.between(skill, "\n1. **Independence.**", "\n2. **")
        self.assertIn("memory inherited", rule1)
        self.assertIn("memory inherited", (self.VR / "workflows" / "README.md").read_text(encoding="utf-8"))

    def test_no_rule_line_promises_a_fresh_context(self):
        files = sorted(self.VR.rglob("*.md")) + [SKILLS / "deep-research" / "SKILL.md"]
        self.assertGreater(len(files), 3)
        bad = []
        for f in files:
            for n, ln in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                if self.FRESH.search(ln) and not self.ALLOWED.search(ln):
                    bad.append("%s:%d: %s" % (f.relative_to(KIT).as_posix(), n, ln.strip()))
        self.assertEqual(bad, [])
        # planted case: the pre-fix protocol line must fail the rule above
        planted = "Spawn one sub-agent per reviewer, in parallel, fresh context."
        self.assertTrue(self.FRESH.search(planted) and not self.ALLOWED.search(planted))
        kept = "A sub-agent spawned from a project session is not a fresh context."
        self.assertTrue(self.FRESH.search(kept) and self.ALLOWED.search(kept))


if __name__ == "__main__":
    unittest.main(verbosity=2)
