#!/usr/bin/env python3
"""Tests for the worker table: research-sop/rules/workers.md (prose) and
research-sop/rules/workers.json (the same table as data), and the workflows that read it.

- workers.json parses, and every workflows.* value is a class of classes;
- the classes table of workers.md section 1 lists exactly those classes, each with the same
  model family word (Haiku, Sonnet, Opus, or none for a script);
- every workflow script's fallback block (between "// workers:begin" and "// workers:end")
  equals workers.json for that workflow;
- every workflow named in workers.json exists as a file, and every workflow file is named;
- no file under research-sop/ (vendor/ excepted) other than the two table files holds a quoted
  model literal ('sonnet', "opus", ...) outside a generated fallback block.

Run:  python -m unittest discover -s tools/tests
"""
from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
KIT = Path(__file__).resolve().parents[2]
PLUGIN = KIT / "research-sop"
RULES = PLUGIN / "rules"
WORKERS_MD = RULES / "workers.md"
WORKERS_JSON = RULES / "workers.json"
SKILLS = PLUGIN / "skills"

BLOCK = re.compile(r"^// workers:begin\b[^\n]*\n(?P<body>.*?)^// workers:end[^\n]*$", re.M | re.S)
MODEL_LITERAL = re.compile(r"""(['"])(?:sonnet|opus|haiku)\1""", re.I)
FAMILY = re.compile(r"\b(Haiku|Sonnet|Opus)\b")


def load() -> dict:
    return json.loads(WORKERS_JSON.read_text(encoding="utf-8"))


def workflow_files() -> dict[str, Path]:
    """Every Workflow tool script of the plugin, by its stem."""
    return {p.stem: p for p in sorted(SKILLS.glob("*/workflows/*.js"))}


def expected_fallback(name: str, table: dict) -> dict:
    return {"classes": table["classes"], "forbidden_models": table["forbidden_models"],
            "workflows": {name: table["workflows"][name]}}


def fallback_of(path: Path) -> dict | None:
    """The table in a script's fallback block, or None when it has none."""
    m = BLOCK.search(path.read_text(encoding="utf-8"))
    if not m:
        return None
    body = m.group("body").strip()
    prefix = "const WORKERS_FALLBACK ="
    if not body.startswith(prefix):
        raise AssertionError("%s: the fallback block must be one 'const WORKERS_FALLBACK = {...}' literal" % path.name)
    return json.loads(body[len(prefix):].strip())


def section_1_rows(md: str) -> list[tuple[str, str]]:
    """(class, worker cell) of each row of the table in workers.md section 1."""
    sec = md[md.index("\n## 1."):md.index("\n## 2.")]
    rows = []
    for ln in sec.splitlines():
        cells = [c.strip() for c in ln.strip().strip("|").split("|")] if ln.lstrip().startswith("|") else []
        if len(cells) >= 2 and re.fullmatch(r"`[a-z-]+`", cells[0]):
            rows.append((cells[0].strip("`"), cells[1]))
    return rows


class WorkersTableTests(unittest.TestCase):
    def test_json_parses_and_workflows_name_known_classes(self):
        t = load()
        for key in ("classes", "forbidden_models", "workflows"):
            self.assertIn(key, t)
        self.assertTrue(t["classes"])
        for cls, spec in t["classes"].items():
            self.assertIn("model", spec, cls)
            self.assertIn("worker", spec, cls)
        for wf, kinds in t["workflows"].items():
            self.assertTrue(kinds, wf)
            for kind, cls in kinds.items():
                self.assertIn(cls, t["classes"], "%s.%s names the unknown class %r" % (wf, kind, cls))
        self.assertTrue(all(isinstance(m, str) and m for m in t["forbidden_models"]))

    def test_md_section_1_lists_the_same_classes_and_model_families(self):
        t = load()
        rows = section_1_rows(WORKERS_MD.read_text(encoding="utf-8"))
        self.assertEqual([r[0] for r in rows], list(t["classes"]), "workers.md section 1 and workers.json list different classes")
        for cls, worker in rows:
            words = {w.lower() for w in FAMILY.findall(worker)}
            model = t["classes"][cls]["model"]
            if model is None:
                self.assertEqual(words, set(), "%s: workers.md names a model family, workers.json none" % cls)
            else:
                self.assertEqual(words, {model.lower()}, "%s: workers.md says %r, workers.json %r" % (cls, worker, model))

    def test_fallback_blocks_equal_workers_json(self):
        t = load()
        files = workflow_files()
        self.assertTrue(files)
        for name, path in files.items():
            got = fallback_of(path)
            if got is None:
                continue
            want = expected_fallback(name, t)
            self.assertEqual(got, want, "%s: the fallback block differs from rules/workers.json; replace its body with:\n"
                             "const WORKERS_FALLBACK = %s" % (path.name, json.dumps(want, indent=2)))
            src = path.read_text(encoding="utf-8")
            self.assertEqual(len(BLOCK.findall(src)), 1, path.name)
            self.assertIn("const WF_KEY = '%s'" % name, src, path.name)

    def test_every_listed_workflow_exists_and_every_file_is_listed(self):
        listed = set(load()["workflows"])
        files = set(workflow_files())
        self.assertEqual(listed - files, set(), "listed in workers.json but no such workflow file")
        self.assertEqual(files - listed, set(), "workflow files missing from workers.json workflows")

    def test_no_quoted_model_literal_outside_the_table(self):
        allowed = {WORKERS_MD.resolve(), WORKERS_JSON.resolve()}
        bad = []
        for p in sorted(PLUGIN.rglob("*")):
            if not p.is_file() or "vendor" in p.relative_to(PLUGIN).parts or p.resolve() in allowed:
                continue
            try:
                text = p.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            text = BLOCK.sub("", text) if p.suffix == ".js" else text
            for n, ln in enumerate(text.splitlines(), 1):
                if MODEL_LITERAL.search(ln):
                    bad.append("%s:%d: %s" % (p.relative_to(KIT).as_posix(), n, ln.strip()[:120]))
        self.assertEqual(bad, [], "a model is named outside rules/workers.md and rules/workers.json")

    def test_planted_cases(self):
        self.assertTrue(MODEL_LITERAL.search("const TIER = { floor: 'sonnet' }"))
        self.assertTrue(MODEL_LITERAL.search('ap.add_argument("--model", default="opus")'))
        self.assertFalse(MODEL_LITERAL.search("the latest Sonnet"))
        src = "a\n// workers:begin (generated)\nconst WORKERS_FALLBACK = {\"x\": \"opus\"}\n// workers:end\nb"
        self.assertFalse(MODEL_LITERAL.search(BLOCK.sub("", src)))
        md = "\n## 1. C\n\n| Class | Worker | Use |\n|---|---|---|\n| `fetch` | the latest Haiku | x |\n| `script` | a script, no model | y |\n\n## 2. J\n"
        self.assertEqual(section_1_rows(md), [("fetch", "the latest Haiku"), ("script", "a script, no model")])


if __name__ == "__main__":
    unittest.main(verbosity=2)
