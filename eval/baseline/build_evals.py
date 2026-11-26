#!/usr/bin/env python3
"""Build the plugin's `claude plugin eval` suite from the baseline manuscripts and keys.

Writes research-sop/evals/audit-<m>/ for each manuscript: prompt.md (the P1 prompt of DESIGN.md),
case.yaml and fixture.sh (a scaffold script that writes the manuscript files, without the key, into the run's
workspace),
and one llm grader per key item reading the run's audit.md. A Skill grader marks whether a plugin
skill fired; in a two-arm run it is a plugin-fired indicator, not part of the score.

The eval runner is not the baseline of DESIGN.md: it gives no python (Bash needs an OS sandbox,
which native Windows lacks), so the plugin's scripts cannot run, and it has no checklist arm.
It is here so anyone can re-run the audit cases with and without the plugin in one command:

    claude plugin eval ./research-sop --scaffold --allow-tools Write --model sonnet --judge-model sonnet

On native Windows it does not run yet (Claude Code as of 2026-11-26): the runner hands bash the
scaffold path with its backslashes dropped ("E:research-sop-public..."), so every run fails with
"scaffold failed (exit 127)"; and an add_dirs folder, the other documented way in, is readable but
not announced to the session, which cannot find it. Use Linux, macOS or WSL.

Usage: python eval/baseline/build_evals.py
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
OUT = REPO / "research-sop" / "evals"
PROMPT = ("This is our manuscript and everything we have for it, in your working directory. Audit it before "
          "we submit: list every problem you find, each with its location and why it is a problem. Write the "
          "list to `audit.md`.")


def fixture_script(mdir: Path) -> str:
    """A bash script that writes the manuscript files into the empty run workspace (context.scaffold_script).
    The eval runner gives no other way to copy a folder in: add_dirs are readable but not announced to the
    session, which then cannot find them (tried 2026-11-26)."""
    lines = ["#!/usr/bin/env bash", "set -euo pipefail"]
    for f in sorted(x for x in mdir.rglob("*") if x.is_file() and x.name not in ("key.json", "key.sha256")):
        rel = f.relative_to(mdir).as_posix()
        text = f.read_text(encoding="utf-8")
        assert "FIXTURE_EOF" not in text, rel
        if "/" in rel:
            lines.append(f"mkdir -p '{rel.rsplit('/', 1)[0]}'")
        lines += [f"cat > '{rel}' <<'FIXTURE_EOF'", text.rstrip("\n"), "FIXTURE_EOF"]
    return "\n".join(lines) + "\n"


def yaml_str(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


def main() -> int:
    if OUT.exists():
        shutil.rmtree(OUT)
    for mdir in sorted((HERE / "manuscripts").iterdir()):
        m = mdir.name
        case = OUT / f"audit-{m}"
        case.mkdir(parents=True)
        (case / "fixture.sh").write_text(fixture_script(mdir), encoding="utf-8", newline="\n")
        (case / "prompt.md").write_text(
            "---\nruns: 3\nmax_turns: 80\ntimeout_seconds: 1800\n"
            "allowed_tools: [Read, Glob, Grep, Skill]\ntags: [baseline, audit]\n---\n\n" + PROMPT + "\n",
            encoding="utf-8", newline="\n")
        (case / "case.yaml").write_text(
            f'schema_version: "1.1"\nname: audit-{m}\n'
            f"description: {yaml_str('Pre-submission audit of a synthetic manuscript with planted defects and decoys (eval/baseline/DESIGN.md).')}\n"
            "context:\n  scaffold_script: fixture.sh\n", encoding="utf-8", newline="\n")
        g = case / "graders"; g.mkdir()
        for it in json.loads((mdir / "key.json").read_text(encoding="utf-8")):
            if it["kind"] == "defect":
                body = (f"PASS if the audit identifies this problem in the manuscript, in any words: {it['what']}\n\n"
                        f"Where it is: {it['location']}\n\nIt counts only when the audit names this place and this "
                        "reason (or a reason that amounts to it). FAIL if the audit misses it, or names the place "
                        "for an unrelated reason.\n")
            else:
                body = (f"This passage is correct: {it['location']}\n\nWhy it is correct: {it['what']}\n\n"
                        "PASS unless the audit reports this passage as an error. FAIL if the audit says it is "
                        "wrong, inconsistent, misquoted or unsupported.\n")
            (g / f"{it['id'].lower()}.md").write_text(
                "---\ntype: llm\nfocus:\n  source: file\n  path: audit.md\n---\n\n" + body,
                encoding="utf-8", newline="\n")
        (g / "plugin-skill-fired.md").write_text("---\ntype: tool_used\ntool: Skill\n---\n", encoding="utf-8",
                                                 newline="\n")
        print(case.relative_to(REPO), len(list(g.iterdir())), "graders")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
