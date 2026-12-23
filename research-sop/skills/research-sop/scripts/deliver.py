"""Compose editable drafts and stage a local pre-submission handoff. Never transmits files."""
from __future__ import annotations

import argparse
import difflib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
from datetime import date

from workspace import Workspace, digest, load_json, local, nonempty, require

CHECKS = ("argument", "citations", "numbers", "render", "format", "anonymity",
          "privacy", "disclosures", "supplements", "form_consistency", "eligibility")
GROUPS = ("manuscript", "supplements", "forms", "private")


def destination(root, name):
    p = root / name
    require(not Path(name).anchor and p.resolve().is_relative_to(root) and
            p.parent.is_dir() and not p.is_symlink() and not p.exists(),
            f"Use a new local path with an existing parent: {name}")
    return p


def compose(root, spec, output, previous):
    paths = load_json(local(root, spec))
    require(isinstance(paths, list) and paths, "Supply a nonempty section list")
    inputs = [local(root, name) for name in paths]
    require(len(set(inputs)) == len(inputs), "Duplicate section")
    parts = [p.read_text(encoding="utf-8-sig").strip() for p in inputs]
    require(all(parts), "Empty section")
    text = "\n\n".join(parts) + "\n"
    path = destination(root, output)
    if previous:
        old = local(root, previous).read_text(encoding="utf-8-sig")
        delta = "".join(difflib.unified_diff(old.splitlines(True), text.splitlines(True),
                                              fromfile=previous, tofile=output))
        diff_path = destination(root, output + ".diff")
    with path.open("x", encoding="utf-8", newline="\n") as f:
        f.write(text)
    if previous:
        with diff_path.open("x", encoding="utf-8", newline="\n") as f:
            f.write(delta)
    return {"draft": output, "sha256": digest(path), "compared": previous}


def review_scope(ws, plan):
    """A change of audience needs a new check even for byte-identical files."""
    scoped = {}
    for key in [plan["paper"], plan.get("target")]:
        if key in ws.nodes:
            scoped[key] = ws.nodes[key]["_revision"]
    return scoped


def assess(ws, plan, inventory_hashes):
    paper = plan["paper"]
    rec = ws.nodes.get(paper, {})
    require(rec.get("kind") == "paper", "Name a tracked paper")
    target = plan.get("target")
    t = ws.nodes.get(target, {})
    if target is not None:
        require(t.get("kind") == "target" and t["paper"] == paper, "Wrong target for this paper")
    issues = []
    if plan.get("base") != len(ws.history):
        issues.append("State changed or review revision unspecified")
    if plan.get("reviewed_for") != review_scope(ws, plan):
        issues.append("Review the selected paper and target versions")
    if plan.get("reviewed") != inventory_hashes:
        issues.append("Exact files have not been reviewed")
    if not any(inventory_hashes.get(f, {}).get("group") in {"private", "manuscript"}
               for f in rec.get("files", [])):
        issues.append("Include the tracked manuscript source or proof")
    if not rec.get("passages") or any(ws.nodes[d]["kind"] == "inference"
                                      and d not in rec["passages"] for d in rec.get("uses", [])):
        issues.append("Check the paper's passage links")
    stale = ws.stale()
    for key in [paper, target]:
        if key in stale:
            issues.append(f"Recheck {key}: {stale[key]}")
    for key, row in ws.nodes.items():
        if row["kind"] == "review" and paper in row.get("uses", []):
            if row["status"] == "open" or key in stale:
                issues.append(f"Resolve or recheck review {key}")
    if not t:
        issues.append("Target undecided")
    else:
        if not t.get("edition") or t.get("fit") != "suitable" or t.get("window") != "eligible":
            issues.append("Verify the edition, fit and route eligibility")
        if t.get("verified_on") != date.today().isoformat() or not t.get("uses"):
            issues.append("Verify official route sources on the day of staging")
    for name in CHECKS:
        item = plan.get("checks", {}).get(name, {})
        if (item.get("status") not in {"verified", "inapplicable"}
                or not nonempty(item.get("basis"))
                or (name in {"argument", "render", "format", "privacy", "eligibility"}
                    and item.get("status") != "verified")):
            issues.append("Check " + name)
    return issues


def inventory(root, plan):
    groups = plan["files"]
    require(isinstance(groups, dict) and set(groups) <= set(GROUPS), "Unexpected file group")
    require(isinstance(groups.get("manuscript"), list) and len(groups["manuscript"]) == 1,
            "Provide one main manuscript")
    files = {}
    seen, basenames = set(), set()
    for group, names in groups.items():
        require(isinstance(names, list), f"Expected a list for {group}")
        for name in names:
            src = local(root, name)
            base = src.name.casefold()
            require(src not in seen and base not in basenames, "Duplicate file or basename")
            require(not base.startswith(".") and base != "research-state.json"
                    and src.stat().st_size > 0, f"Internal or empty file: {name}")
            seen.add(src)
            basenames.add(base)
            files[name] = (src, group)
    return files


def package(root, spec, out=None):
    plan = load_json(local(root, spec))
    ws = Workspace(root)
    files = inventory(root, plan)
    hashes = {name: {"group": group, "sha256": digest(src)}
              for name, (src, group) in files.items()}
    require(local(root, spec) not in {src for src, _ in files.values()},
            "The review plan is internal")
    issues = assess(ws, plan, hashes)
    report = {"revision": len(ws.history), "hashes": hashes, "outstanding": issues,
              "scope": review_scope(ws, plan),
              "state": "working-copy" if issues else "candidate-for-author-review",
              "author_approval": "unconfirmed", "submitted": False}
    if out is None:
        return report
    dest = destination(root, out)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        stage = Path(tmp) / "bundle"
        for name, (src, group) in files.items():
            folder = group if group in {"forms", "private"} else ("working" if issues else "candidate")
            copy = stage / folder / src.name
            copy.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, copy)
            require(digest(copy) == hashes[name]["sha256"], "File changed during staging")
        (stage / "review.json").write_text(
            json.dumps({"report": report, "plan": plan}, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8")
        require(Workspace(root).history == ws.history and assess(ws, plan, hashes) == issues,
                "State or evidence changed during staging")
        require(not dest.exists(), "Destination already exists")
        os.rename(stage, dest)
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=Path.cwd())
    cmds = ap.add_subparsers(dest="command", required=True)
    c = cmds.add_parser("compose")
    c.add_argument("sections")
    c.add_argument("output")
    c.add_argument("--previous")
    p = cmds.add_parser("package")
    p.add_argument("plan")
    p.add_argument("--out", help="Omit for read-only inspection")
    args = ap.parse_args()
    root = args.root.resolve()
    if args.command == "compose":
        report = compose(root, args.sections, args.output, args.previous)
    else:
        report = package(root, args.plan, args.out)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if report.get("outstanding") else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except (ValueError, KeyError, TypeError, OSError, AttributeError) as exc:
        print(f"Delivery error: {exc}", file=sys.stderr)
        sys.exit(2)
