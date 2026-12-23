"""Local research records and dependency checks. Runs with the Python standard library."""
from __future__ import annotations

import argparse
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from datetime import datetime, timezone

VIEWS = {
    "questions": {"question", "claim", "inference"},
    "studies": {"study", "evidence"},
    "papers": {"paper", "target", "review"},
    "library": {"source", "method", "venue"},
}
REQUIRED = {
    "question": "stakes", "claim": "scope origin", "study": "unit design",
    "evidence": "locator", "inference": "status basis rival next",
    "paper": "", "target": "paper venue", "review": "issue action status",
    "source": "locator", "method": "scope", "venue": "locator", "decision": "reason",
}
# Permitted inputs. The graph always points from a use back to its basis.
ALLOWED = {
    "question": "question", "claim": "question claim", "study": "question method source",
    "evidence": "study source", "inference": "claim evidence inference",
    "paper": "inference source study", "target": "venue", "review": "paper inference",
    "decision": " ".join(REQUIRED), "method": "source", "source": "", "venue": "",
}
STATUSES = {"supported", "unresolved", "contradicted", "untested"}
ID = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,79}")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def nonempty(v):
    return isinstance(v, str) and bool(v.strip())


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def local(root, name):
    require(nonempty(name) and not Path(name).anchor, f"Expected a relative path: {name}")
    p = (root / name).resolve()
    require(p.is_relative_to(root) and p.is_file(), f"Missing or outside workspace: {name}")
    return p


def load_json(path):
    def unique(pairs):
        obj = {}
        for key, val in pairs:
            require(key not in obj, f"Duplicate JSON key: {key}")
            obj[key] = val
        return obj
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


def validate(nodes):
    for key, node in nodes.items():
        require(ID.fullmatch(key) and isinstance(node, dict), f"Invalid record: {key}")
        kind = node.get("kind")
        require(kind in REQUIRED, f"{key}: unknown kind")
        for field in ["text", *REQUIRED[kind].split()]:
            require(nonempty(node.get(field)), f"{key}: missing {field}")
        uses = node.get("uses", [])
        require(isinstance(uses, list) and all(nonempty(x) for x in uses)
                and len(set(uses)) == len(uses), f"{key}: invalid uses")
        types = []
        for dep in uses:
            require(dep in nodes, f"{key}: missing input {dep}")
            t = nodes[dep]["kind"]
            require(t in ALLOWED[kind].split(), f"{key}: cannot depend on {t}")
            types.append(t)
        if kind == "evidence":
            require(types, f"{key}: name a study or source")
        if kind == "inference":
            status = node["status"]
            require(types.count("claim") == 1 and status in STATUSES,
                    f"{key}: one claim and a judgment required")
            require(status in {"untested", "unresolved"} or "evidence" in types,
                    f"{key}: a finding needs evidence")
        if kind == "paper":
            passages = node.get("passages", {})
            require(isinstance(passages, dict), f"{key}: expected a passage map")
            for ref, locations in passages.items():
                require(ref in uses and nodes[ref]["kind"] == "inference" and nonempty(locations),
                        f"{key}: unlinked inference or empty passage: {ref}")
        if kind == "review":
            require(types.count("paper") == 1 and node["status"] in {"open", "addressed", "declined"},
                    f"{key}: specify one paper and a review status")
        if kind == "target":
            require(nodes.get(node["paper"], {}).get("kind") == "paper", f"{key}: unknown paper")
            areas = node.get("focus_areas", [])
            require(isinstance(areas, list) and all(nonempty(a) for a in areas),
                    f"{key}: focus_areas must be a list")
    order(nodes)


def order(nodes):
    visited, active, result = set(), set(), []

    def visit(key):
        if key in visited:
            return
        require(key not in active, f"Circular reasoning at {key}")
        active.add(key)
        for dep in nodes[key].get("uses", []):
            visit(dep)
        active.remove(key)
        visited.add(key)
        result.append(key)

    for key in nodes:
        visit(key)
    return result


class Workspace:
    def __init__(self, root):
        self.root = Path(root).resolve()
        require(self.root.is_dir(), "Project directory must exist")
        self.path = self.root / "research-state.json"
        require(not self.path.is_symlink(), "State cannot be a symlink")
        self.nodes = {}
        self.history = []
        if self.path.exists():
            doc = load_json(self.path)
            require(doc.get("schema") == 1, "Unknown research-state schema")
            self.history = doc["history"]
            for event in self.history:
                self.nodes.update(event["records"])
            validate(self.nodes)

    def stale(self):
        errors = {}
        for key in order(self.nodes):
            rec = self.nodes[key]
            reasons = []
            for name, expected in rec["_files"].items():
                try:
                    if digest(local(self.root, name)) != expected:
                        reasons.append(f"changed file {name}")
                except (OSError, ValueError):
                    reasons.append(f"unavailable file {name}")
            for dep in rec.get("uses", []):
                if dep in errors or self.nodes[dep]["_revision"] != rec["_inputs"][dep]:
                    reasons.append("recheck " + dep)
            if reasons:
                errors[key] = reasons
        return errors

    def update(self, batch):
        revision = len(self.history)
        require(batch.get("base") == revision, f"Refresh first. Current revision is {revision}")
        require(nonempty(batch.get("reason")), "Record the reason for this change")
        new = deepcopy(batch["records"])
        require(isinstance(new, dict) and new, "Expected records keyed by ID")
        for key, rec in new.items():
            require(isinstance(rec, dict) and not any(k.startswith("_") for k in rec),
                    f"{key}: submit only public fields")
            old = self.nodes.get(key, {})
            require(not old or old["kind"] == rec["kind"], f"{key}: cannot change kind")
            files = rec.get("files", [])
            require(isinstance(files, list) and all(nonempty(f) for f in files),
                    f"{key}: invalid files")
            rec["_files"] = {}
            for name in files:
                path = local(self.root, name)
                require(path != self.path, "State cannot be an input to itself")
                rec["_files"][name] = digest(path)
            rec["_revision"] = revision + 1
        merged = self.nodes | new
        validate(merged)
        for rec in new.values():
            rec["_inputs"] = {d: merged[d]["_revision"] for d in rec.get("uses", [])}
        event = dict(at=datetime.now(timezone.utc).isoformat(), reason=batch["reason"], records=new)
        lock = self.root / ".research-state.lock"
        with lock.open("x") as handle:
            try:
                require(Workspace(self.root).history == self.history, "Concurrent change. Reload first.")
                data = {"schema": 1, "history": self.history + [event]}
                tmp = None
                try:
                    with tempfile.NamedTemporaryFile("w", dir=self.root, delete=False,
                                                     encoding="utf-8") as stream:
                        tmp = Path(stream.name)
                        json.dump(data, stream, ensure_ascii=False, indent=2, allow_nan=False)
                        stream.write("\n")
                    os.replace(tmp, self.path)
                finally:
                    if tmp:
                        tmp.unlink(missing_ok=True)
            finally:
                handle.close()
                lock.unlink()
        self.history.append(event)
        self.nodes = merged

    def neighborhood(self, key):
        require(key in self.nodes, f"Unknown record: {key}")
        upstream = {key}
        downstream = {key}
        for k in reversed(order(self.nodes)):
            if k in upstream:
                upstream.update(self.nodes[k].get("uses", []))
        for k in order(self.nodes):
            if downstream.intersection(self.nodes[k].get("uses", [])):
                downstream.add(k)
        return upstream | downstream

    def view(self, name, key=None):
        stale = self.stale()
        selected = self.neighborhood(key) if key else set(self.nodes)
        records = {k: v for k,v in self.nodes.items()
                   if k in selected and (name == "all" or v["kind"] in VIEWS.get(name, set()))}
        result = {"revision": len(self.history), "recheck": stale}
        if name == "today":
            result["latest"] = self.history[-1]["reason"] if self.history else None
            result["papers"] = {k: v.get("files", []) for k,v in self.nodes.items()
                                if v["kind"] == "paper"}
            result["legacy"] = (self.root / "RESEARCH_STATUS.md").is_file()
            result["open"] = {k: v.get("next", v.get("action")) for k,v in self.nodes.items()
                              if k not in stale and (v["kind"] == "review" and v["status"] == "open"
                              or v["kind"] == "inference" and v["status"] != "supported")}
            result["affected_passages"] = {
                k: {ref: loc for ref, loc in v.get("passages", {}).items()
                    if ref in stale or self.nodes[ref]["_revision"] != v["_inputs"][ref]}
                for k,v in self.nodes.items() if k in stale and v["kind"] == "paper"}
        else:
            result["records"] = records
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("apply").add_argument("batch", type=Path)
    view = commands.add_parser("view")
    view.add_argument("name", choices=["today", "all", *VIEWS], default="today", nargs="?")
    commands.add_parser("trace").add_argument("key")
    commands.add_parser("history").add_argument("key")
    args = parser.parse_args()
    ws = Workspace(args.root)
    if args.command == "apply":
        ws.update(load_json(args.batch))
        result = ws.view("today")
    elif args.command == "history":
        require(args.key in ws.nodes, "Unknown ID")
        result = [{"at": e["at"], "reason": e["reason"], "record": e["records"][args.key]}
                  for e in ws.history if args.key in e["records"]]
    elif args.command == "trace":
        result = ws.view("all", args.key)
    else:
        result = ws.view(args.name)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        sys.exit(f"Workspace error: {exc}")
