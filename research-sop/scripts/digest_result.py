#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Readable Markdown digest of a calibration workflow's result JSON.

Usage:
  python digest_result.py RESULT.json [--out digest.md] [--exclude-own KEY[,KEY] | --exclude-own all]
                          [--project-root DIR] [--width N] [--leak-check OWN_TEXT ...] [--scrub]

RESULT.json is the output of writing-calibration.js, design-topic-calibration.js or
verify-amendments.js (the Workflow tool's output file, possibly wrapped as
{"result": ...}). The digest walks whatever the result carries: reader cards, verified
aspects (check log, failed quotes, summary, norms, free variables, bar table, moves or
recommendations, pipeline, skill amendments, dropped and demoted items), the critic, the
amendment-check findings and the derived block. Unknown fields, and items of an
unexpected shape, are printed as they are, so a changed schema is not silently dropped.

--exclude-own makes pass 1 of the calibration-only digest filed beside a venue profile
(calibration-record.md). For the named own drafts ("all" = every own key the
result carries, from derived.own_keys or the own_<key> bar-table columns) it drops:
  - their bar-table columns, and the gap column (it compares with the drafts);
  - the text of every move, recommendation and critic lesson whose target is not
    "general" or a kept draft, that is, edits to the drafts and plans for named projects
    (id, rank, priority and calibration examples stay), own-draft quotes and locations,
    and evidence items from the drafts;
  - the cards' closeness-to-own notes, the pipeline, and every critic block other than
    the lessons (missing aspects, contradictions, weakest claims, pivot flags, overall),
    since the critic assesses what was proposed for the drafts;
it rewrites such targets as "own" or "project", replaces the remaining mentions of the
excluded keys with "[own]", and rewrites absolute paths: under --project-root (default:
the current folder) to project-relative, under a home folder to "~/...", any other to
"[path]/<file name>". A key that is an ordinary word ("brief") is replaced only in its
own_/ours_/our_/# forms and in targets; its bare mentions stay, with a warning.

Pass 1 is not a filable digest. Check-log summaries and reasons, skill-amendment
evidence, norms and any other kept free text may still describe the drafts or the
project; the digest header and stderr say so. Pass each draft's clean text (own_text.py
output) to --leak-check, which fails on any eight-word run the digest shares with it
(case, punctuation and hyphens ignored); --scrub replaces each such run by "[own text]",
line by line, and checks again. A clean leak check does not catch paraphrase, so pass 2
is a read of every line by hand, cutting what still describes the drafts, before filing.
Never overwrite a filed digest with a pass-1 output.

--width N cuts every field to N characters (default 0: nothing is cut).
Exit codes: 0 written; 1 the leak check found shared text (the digest is written, but
must not be filed); 2 bad arguments or an unreadable file.

"""
from __future__ import annotations

import argparse
import copy
import datetime
import hashlib
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

WRITER_SCRIPTS = Path(__file__).resolve().parent   # every kit script sits in this one folder
if str(WRITER_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(WRITER_SCRIPTS))

VERSION = "digest_result 1.1 (2026-09-29)"
OWN_COL = re.compile(r"^(?:own_|ours_)(.+)$")  # "ours_<key>": the legacy column prefix of older results
OWN_QUOTE_FIELDS = ("own_location", "own_quote", "our_location", "our_quote")
CARD_FIELDS = ("paper_type", "venue_evidence", "closeness_to_own", "closeness_to_ours", "minimal_bar",
               "weaknesses_that_got_through")
SHINGLE = 8
PASS1_NOTE = ("pass 1 of 2, not filable: check-log summaries and reasons, skill-amendment evidence, norms and any "
              "other kept free text may still describe the own drafts or the project. Read every line and cut "
              "them before filing (calibration-record.md); a clean leak check does not make a digest "
              "filable, and a filed digest is never overwritten by a pass-1 output.")


# ------------------------------------------------------------------ loading
RESULT_KEYS = ("cards", "aspects", "critic", "fidelity", "consistency", "numbers", "resolution")


def unwrap(res):
    """The result inside a wrapper such as {"result": ..., "runId": ...}; a JSON string is parsed."""
    if isinstance(res, str):
        res = json.loads(res)
    while isinstance(res, dict) and "result" in res and not any(k in res for k in RESULT_KEYS):
        res = res["result"]
        if isinstance(res, str):
            res = json.loads(res)
    return res


def san(k: str) -> str:
    return re.sub(r"[^A-Za-z0-9_]", "_", str(k))


def _dict(x) -> dict:
    return x if isinstance(x, dict) else {}


def _list(x) -> list:
    if x is None:
        return []
    return x if isinstance(x, list) else [x]


def own_keys(res: dict) -> dict[str, set[str]]:
    """{own key: its bar-table column names} from derived.own_keys and the bar tables."""
    keys: dict[str, set[str]] = {}
    for k in _list(_dict(res.get("derived")).get("own_keys")):
        if isinstance(k, (str, int)):
            keys.setdefault(str(k), set()).add("own_" + san(k))
    for a in _list(res.get("aspects")):
        for part in ("verified", "synth"):
            for row in _list(_dict(_dict(a).get(part)).get("bar_table")):
                for col in _dict(row):
                    m = OWN_COL.match(str(col))
                    if m:
                        match = next((k for k in keys if san(k) == m.group(1) or k == m.group(1)), m.group(1))
                        keys.setdefault(match, set()).add(col)
    return keys


# ------------------------------------------------------------------ paths
_WORD = r"[^\\/\s\"'`;,()<>|]+"
_SEG = _WORD + r"(?: " + _WORD + r"){0,3}"   # a folder name of up to four words
_LAST = r"[^\s\\/\"'`;,()<>|]*"


class PathRewriter:
    """Absolute paths in free text: under the project root to project-relative, under a
    home folder to "~/...", any other to "[path]/<file name>"."""

    def __init__(self, project_root: Path | None):
        self.count = 0
        self.roots: list[re.Pattern] = []
        if project_root is not None:
            forms = set()
            for r in {str(Path(project_root).resolve()), os.path.abspath(str(project_root))}:
                r = r.rstrip("\\/")
                forms |= {r, r.replace("\\", "/"), r.replace("/", "\\")}
                m = re.match(r"^([A-Za-z]):[\\/](.*)$", r)
                if m:  # the same folder as Git Bash writes it: /e/folder
                    forms.add("/%s/%s" % (m.group(1).lower(), m.group(2).replace("\\", "/")))
            for f in sorted(forms, key=len, reverse=True):
                self.roots.append(re.compile(r"(?<![A-Za-z0-9])" + re.escape(f) +
                                             r"(?:[\\/]+((?:%s[\\/]+)*%s))?(?![A-Za-z0-9])" % (_SEG, _LAST), re.I))
        self.home = re.compile(r"(?<![A-Za-z0-9])(?:[A-Za-z]:[\\/]+(?:Users|Documents and Settings)[\\/]+|"
                               r"/(?:[a-z]/)?Users/|/home/)[^\\/\n\"'`]+[\\/]+((?:%s[\\/]+)*%s)" % (_SEG, _LAST), re.I)
        self.other = re.compile(r"(?<![A-Za-z0-9])[A-Za-z]:[\\/]+(?:%s[\\/]+)*(%s)" % (_SEG, _LAST))

    @staticmethod
    def _slashes(s: str) -> str:
        return re.sub(r"[\\/]+", "/", s)

    def __call__(self, s: str) -> str:
        n0 = 0
        for p in self.roots:
            s, n = p.subn(lambda m: self._slashes(m.group(1)) if m.group(1) else ".", s)
            n0 += n
        s, n = self.home.subn(lambda m: "~/" + self._slashes(m.group(1)), s)
        n0 += n
        s, n = self.other.subn(lambda m: "[path]/" + m.group(1), s)
        self.count += n0 + n
        return s


# ------------------------------------------------------------------ exclusion
class Excluder:
    def __init__(self, res: dict, spec: str | None, project_root: Path | None = None):
        self.keys = own_keys(res)
        self.excluded: set[str] = set()
        self.unknown: list[str] = []
        self.redactions = 0
        if spec:
            names = [s.strip() for s in spec.split(",") if s.strip()]
            if any(n.lower() == "all" for n in names):
                self.excluded = set(self.keys)
            for n in names:
                if n.lower() == "all":
                    continue
                hit = next((k for k in self.keys if k == n or san(k) == san(n)), None)
                if hit is None:
                    self.unknown.append(n)
                    self.excluded.add(n)
                else:
                    self.excluded.add(hit)
        self.active = bool(self.excluded) or bool(spec)
        self.cols = set()
        for k in self.excluded:
            self.cols |= self.keys.get(k, set()) | {"own_" + san(k), "ours_" + san(k), "ours_" + k}
        self.kept = [k for k in self.keys if k not in self.excluded]
        # a key made of letters only may be an ordinary word ("brief"): in free text only its
        # own_/ours_/our_/# forms are replaced; targets are matched on the bare key as well
        self.word_keys = sorted(k for k in self.excluded if re.fullmatch(r"[A-Za-z]+", k))
        order = sorted(self.excluded, key=len, reverse=True)
        self.patterns = [re.compile(r"(?<![A-Za-z0-9_])" +
                                    (r"(?:#|own_|ours_|our_)" if k in self.word_keys else r"#?(?:own_|ours_|our_)?") +
                                    re.escape(k) + r"(?![A-Za-z0-9])") for k in order]  # "own_d1_text.txt" counts
        self.target_patterns = [re.compile(r"(?<![A-Za-z0-9_])#?(?:own_|ours_|our_)?" + re.escape(k) +
                                           r"(?![A-Za-z0-9])") for k in order]
        self.paths = PathRewriter(project_root) if self.active else None
        self.critic_left_out: list[str] = []
        self.lessons_omitted = 0

    def is_excluded(self, name) -> bool:
        if name is None:
            return False
        n = str(name)
        m = OWN_COL.match(n)
        n2 = m.group(1) if m else n
        return any(n in (k, san(k)) or n2 in (k, san(k)) for k in self.excluded)

    def redact(self, obj):
        if isinstance(obj, str):
            for p in self.patterns:
                obj, n = p.subn("[own]", obj)
                self.redactions += n
            return self.paths(obj) if self.paths else obj
        if isinstance(obj, list):
            return [self.redact(x) for x in obj]
        if isinstance(obj, dict):
            return {k: self.redact(v) for k, v in obj.items()}
        return obj

    def _evidence(self, items):
        if not isinstance(items, list):
            return items
        return [e for e in items if not (isinstance(e, dict) and self.is_excluded(e.get("paper")))]

    def about_excluded(self, t) -> bool:
        """A target that names an excluded draft ("d1", "own_d1", "d1-rev") or all drafts."""
        if not self.excluded or t is None:
            return False
        t = str(t)
        return bool(re.match(r"(?:both|all)(?![A-Za-z0-9])", t)) or self.is_excluded(t) \
            or any(p.search(t) for p in self.target_patterns)

    def _kept_target(self, t) -> bool:
        return t is None or str(t) == "general" or (str(t) in self.kept and not self.about_excluded(t))

    def target(self, t):
        if self._kept_target(t):
            return t
        return "own" if self.about_excluded(t) else "project"

    def _move(self, m):
        if not isinstance(m, dict):
            return m
        m = dict(m)
        if not self._kept_target(m.get("target")):
            # an edit to an excluded draft or a plan for a named project: keep the venue evidence only
            keep = {k: m[k] for k in ("id", "priority", "pivot_level") if k in m}
            keep["target"] = self.target(m.get("target"))
            keep["calibration_example"] = self._evidence(m.get("calibration_example"))
            keep["omitted"] = "text aimed at an excluded draft or a named project"
            return keep
        keep_own = m.get("target") in self.kept and not self.is_excluded(m.get("target"))
        for f in OWN_QUOTE_FIELDS:
            if f in m and not keep_own:
                del m[f]
        if "target" in m:
            m["target"] = self.target(m["target"])
        if "calibration_example" in m:
            m["calibration_example"] = self._evidence(m["calibration_example"])
        return m

    def _lesson(self, t):
        """A critic lesson keeps its text only when it is aimed at "general" or a kept draft."""
        tgt = t.get("target") if isinstance(t, dict) else None
        if isinstance(t, dict) and tgt is not None and self._kept_target(tgt):
            return t
        self.lessons_omitted += 1
        keep = {"rank": t["rank"]} if isinstance(t, dict) and "rank" in t else {}  # its source field is free text too
        keep["target"] = self.target(tgt) if tgt is not None else "none given"
        keep["omitted"] = "lesson aimed at an excluded draft, a named project or no stated target"
        return keep

    def aspect(self, v: dict) -> dict:
        v = dict(v)
        if isinstance(v.get("bar_table"), list):
            v["bar_table"] = [{c: x for c, x in row.items() if c not in self.cols and not (c == "gap" and self.excluded)}
                              if isinstance(row, dict) else row for row in v["bar_table"]]
        for f in ("moves", "recommendations"):
            if isinstance(v.get(f), list):
                v[f] = [self._move(m) for m in v[f]]
        if isinstance(v.get("norms"), list):
            v["norms"] = [dict(n, evidence=self._evidence(n.get("evidence"))) if isinstance(n, dict) else n
                          for n in v["norms"]]
        if "quotes_failed" in v:
            v["quotes_failed"] = self._evidence(v["quotes_failed"])
        v.pop("pipeline", None)
        return v

    def apply(self, res: dict) -> dict:
        if not self.active:
            return res
        res = copy.deepcopy(res)
        for c in _list(res.get("cards")):
            if not isinstance(c, dict):
                continue
            for f in list(c):
                if f.startswith("closeness_to_"):
                    del c[f]
            for b in _list(c.get("borrowable")):
                if isinstance(b, dict) and "target" in b:
                    b["target"] = self.target(b["target"])
        for a in _list(res.get("aspects")):
            if not isinstance(a, dict):
                continue
            for part in ("verified", "synth"):
                if isinstance(a.get(part), dict):
                    a[part] = self.aspect(a[part])
        cr = res.get("critic")
        if cr is not None:
            crd = _dict(cr)
            self.critic_left_out = [f for f, val in crd.items() if f != "top_ten" and val] if crd else ["critic"]
            res["critic"] = {"top_ten": [self._lesson(t) for t in _list(crd.get("top_ten"))],
                             "left_out": self.critic_left_out}
        d = res.get("derived")
        if isinstance(d, dict):
            if isinstance(d.get("own_keys"), list):
                d["own_keys"] = [k for k in d["own_keys"] if not self.is_excluded(k)]
            if isinstance(d.get("bar_columns"), list):
                d["bar_columns"] = [c for c in d["bar_columns"]
                                    if c not in self.cols and not (c == "gap" and self.excluded)]
            if isinstance(d.get("targets"), list):
                d["targets"] = [t for t in d["targets"] if not self.is_excluded(t) and t not in ("both", "all")]
        return self.redact(res)


# ------------------------------------------------------------------ rendering
class Writer:
    def __init__(self, width: int):
        self.width = width
        self.lines: list[str] = []

    def t(self, s) -> str:
        if s is None:
            return ""
        if not isinstance(s, str):
            s = json.dumps(s, ensure_ascii=False)
        s = re.sub(r"\s+", " ", s).strip()
        return (s[:self.width] + "...") if self.width and len(s) > self.width else s

    def w(self, s: str = "") -> None:
        self.lines.append(s)

    def item(self, obj, indent: int = 0) -> None:
        """Generic bullet for an object of unknown shape."""
        pad = "  " * indent
        if isinstance(obj, dict):
            for i, (k, v) in enumerate(obj.items()):
                lead = "-" if i == 0 else " "
                if isinstance(v, dict) or (isinstance(v, list) and any(isinstance(x, (dict, list)) for x in v)):
                    self.w("%s%s %s:" % (pad, lead, k))
                    for x in (v if isinstance(v, list) else [v]):
                        self.item(x, indent + 2)
                else:
                    self.w("%s%s %s: %s" % (pad, lead, k, self.t(v)))
        else:
            self.w("%s- %s" % (pad, self.t(obj)))


def _examples(w: Writer, items) -> str:
    return "; ".join('%s: "%s"' % (e.get("paper"), w.t(e.get("quote"))) for e in _list(items) if isinstance(e, dict))


HANDLED_ASPECT = {"aspect", "check_log", "quotes_checked", "quotes_failed", "summary", "norms", "free_variables",
                  "bar_table", "moves", "recommendations", "pipeline", "skill_amendments", "caveats"}


def render_aspect(w: Writer, a: dict) -> None:
    v = a.get("verified") or {}
    src = "verified"
    if not v and a.get("synth"):
        v, src = a["synth"], "synthesis only (not verified)"
    w.w("## Aspect %s: %s" % (a.get("aspect"), a.get("title", "")))
    w.w()
    if not isinstance(v, dict):
        w.w("- source: %s (not an object; printed as it is)" % src)
        for x in _list(v):
            w.item(x)
        w.w()
        return
    log = _list(v.get("check_log"))
    w.w("- source: %s" % src)
    w.w("- check log: %s" % (dict(Counter(x.get("verdict") for x in log if isinstance(x, dict))) or "none"))
    if "quotes_checked" in v:
        failed = _list(v.get("quotes_failed"))
        w.w("- quotes checked %s; failed %d" % (v.get("quotes_checked"), len(failed)))
        for f in failed:
            if isinstance(f, dict):
                w.w('  - %s: "%s"' % (f.get("paper"), w.t(f.get("quote"))))
            else:
                w.w("  - %s" % w.t(f))
    if v.get("summary"):
        w.w("- summary: %s" % w.t(v["summary"]))
    if v.get("caveats"):
        w.w("- caveats: %s" % w.t(v["caveats"]))
    if v.get("norms"):
        w.w()
        w.w("### Norms")
        for n in _list(v["norms"]):
            if not isinstance(n, dict):
                w.item(n)
                continue
            w.w("- [%s] (%s; papers %s; counter %s) %s" % (
                n.get("id"), n.get("count"), ", ".join(map(str, _list(n.get("papers")))),
                ", ".join(map(str, _list(n.get("counterexamples")))) or "none", w.t(n.get("norm"))))
    if v.get("free_variables"):
        w.w()
        w.w("### Free variables")
        for f in _list(v["free_variables"]):
            if isinstance(f, dict):
                w.w("- %s: %s" % (f.get("dimension"), w.t(f.get("spread"))))
            else:
                w.item(f)
    if v.get("bar_table"):
        w.w()
        w.w("### Bar table")
        for b in _list(v["bar_table"]):
            if not isinstance(b, dict):
                w.item(b)
                continue
            w.w("- %s [%s]" % (b.get("axis"), b.get("norm_or_free")))
            w.w("  - calibration: %s" % w.t(b.get("calibration_practice")))
            for c, x in b.items():
                if c not in ("axis", "norm_or_free", "calibration_practice"):
                    w.w("  - %s: %s" % (c, w.t(x)))
    if v.get("moves"):
        w.w()
        w.w("### Moves")
        for m in _list(v["moves"]):
            if not isinstance(m, dict):
                w.item(m)
                continue
            w.w("- (%s) [%s] [%s] %s" % (m.get("id"), m.get("priority"), m.get("target"),
                                         w.t(m.get("move")) or "(%s omitted)" % m.get("omitted", "text")))
            if m.get("calibration_example"):
                w.w("  - example: %s" % _examples(w, m["calibration_example"]))
            loc = m.get("own_location", m.get("our_location"))
            quo = m.get("own_quote", m.get("our_quote"))
            if loc or quo:
                w.w('  - own draft (%s): "%s"' % (w.t(loc), w.t(quo)))
            for f in ("effect", "cost", "risk"):
                if m.get(f):
                    w.w("  - %s: %s" % (f, w.t(m[f])))
    if v.get("recommendations"):
        w.w()
        w.w("### Recommendations")
        for r in _list(v["recommendations"]):
            if not isinstance(r, dict):
                w.item(r)
                continue
            w.w("- (%s) [%s] [%s] pivot=%s %s" % (r.get("id"), r.get("priority"), r.get("target"), r.get("pivot_level"),
                                                  w.t(r.get("recommendation")) or
                                                  "(%s omitted)" % r.get("omitted", "text")))
            if r.get("calibration_example"):
                w.w("  - example: %s" % _examples(w, r["calibration_example"]))
            for f in ("rationale", "cost", "risk"):
                if r.get(f):
                    w.w("  - %s: %s" % (f, w.t(r[f])))
    if v.get("pipeline"):
        w.w()
        w.w("### Pipeline")
        for p in _list(v["pipeline"]):
            if not isinstance(p, dict):
                w.item(p)
                continue
            w.w("- %s (pivot=%s)" % (p.get("project"), p.get("pivot_level")))
            for f, x in p.items():
                if f not in ("project", "pivot_level"):
                    w.w("  - %s: %s" % (f, w.t(x)))
    if v.get("skill_amendments"):
        w.w()
        w.w("### Skill amendments")
        for s in _list(v["skill_amendments"]):
            if not isinstance(s, dict):
                w.item(s)
                continue
            w.w("- %s: %s" % (s.get("skill_file"), w.t(s.get("proposed_rule"))))
            if s.get("evidence"):
                w.w("  - evidence: %s" % w.t(s["evidence"]))
    dd = [x for x in log if isinstance(x, dict) and x.get("verdict") in ("dropped", "demoted")]
    if dd:
        w.w()
        w.w("### Dropped or demoted")
        for x in dd:
            w.w("- %s%s %s: %s" % (x.get("item_id"), " (%s)" % x["item_type"] if x.get("item_type") else "",
                                  x.get("verdict"), w.t(x.get("reason"))))
    for f, val in v.items():
        if f in HANDLED_ASPECT or not val:
            continue
        w.w()
        w.w("### %s" % f)
        for x in _list(val):
            w.item(x)
    w.w()


def render_cards(w: Writer, res: dict) -> None:
    cards = _list(res.get("cards"))
    w.w("## Cards (%d)" % len(cards))
    w.w()
    if res.get("missing"):
        w.w("- missing: %s" % ", ".join(map(str, _list(res["missing"]))))
    for c in cards:
        if not isinstance(c, dict):
            w.item(c)
            continue
        w.w("- **%s**" % w.t(c.get("paper")))
        for f in CARD_FIELDS:
            if isinstance(c.get(f), str) and c[f].strip():
                w.w("  - %s: %s" % (f, w.t(c[f])))
    w.w()


def render_critic(w: Writer, cr: dict) -> None:
    w.w("## Critic")
    w.w()
    if "left_out" in cr:
        w.w("- calibration-only digest: every lesson aimed at an excluded draft, a named project or no stated "
            "target has its text omitted; left out: %s" % (", ".join(map(str, cr["left_out"])) or "nothing else"))
        w.w()
    if cr.get("top_ten"):
        w.w("### Top ten")
        for t in _list(cr["top_ten"]):
            if not isinstance(t, dict):
                w.item(t)
                continue
            src = t.get("source_aspect", t.get("source"))
            w.w("%s. [%s]%s %s" % (t.get("rank"), t.get("target"), " (%s)" % w.t(src) if src else "",
                                   w.t(t.get("lesson")) or "(%s omitted)" % t.get("omitted", "lesson")))
        w.w()
    done = {"top_ten", "overall", "left_out"}
    for f in ("missing_aspects", "missing", "contradictions", "weakest_claims", "pivot_flags"):
        if f not in cr:
            continue
        done.add(f)
        w.w("### %s" % f.replace("_", " ").capitalize())
        if not cr[f]:
            w.w("- none")
        for x in _list(cr[f]):
            if not isinstance(x, dict):
                w.w("- %s" % w.t(x))
            elif f == "contradictions":
                w.w("- %s: %s => %s" % (x.get("between"), w.t(x.get("issue")), w.t(x.get("resolution"))))
            elif f == "weakest_claims":
                w.w("- %s / %s: %s" % (x.get("aspect"), w.t(x.get("item")), w.t(x.get("reason"))))
            elif f == "pivot_flags":
                w.w("- %s: %s" % (w.t(x.get("item")), w.t(x.get("why_it_is_pivot_level"))))
            else:
                w.w("- %s: %s || %s" % (x.get("aspect"), w.t(x.get("why")),
                                        w.t(x.get("evidence_in_cards", x.get("evidence")))))
        w.w()
    for f, val in cr.items():
        if f in done or not val:
            continue
        w.w("### %s" % f)
        for x in _list(val):
            w.item(x)
        w.w()
    if cr.get("overall"):
        w.w("**Overall:** %s" % w.t(cr["overall"]))
        w.w()


SEVERITY = ("CRITICAL", "MAJOR", "MINOR")


def render_check(w: Writer, name: str, block: dict) -> None:
    w.w("## %s" % name.capitalize())
    w.w()
    for f in ("checked", "resolved", "deliberate_ok"):
        if f in block:
            w.w("- %s: %s" % (f, w.t(block[f])))
    if block.get("summary"):
        w.w("- summary: %s" % w.t(block["summary"]))
    for f in ("findings", "open"):
        if block.get(f) is None:
            continue
        items = _list(block[f])
        w.w()
        w.w("### %s (%d)" % ("Findings" if f == "findings" else "Open", len(items)))
        rank = [SEVERITY.index(x.get("severity")) if isinstance(x, dict) and x.get("severity") in SEVERITY else 3
                for x in items]
        for _, x in sorted(zip(rank, range(len(items))), key=lambda p: p):
            x = items[x]
            if not isinstance(x, dict):
                w.item(x)
                continue
            w.w("- [%s] %s %s%s: %s" % (x.get("severity"), x.get("id"), x.get("file"),
                                       " (%s)" % x["location"] if x.get("location") else "", w.t(x.get("problem"))))
            for g in ("evidence", "fix"):
                if x.get(g):
                    w.w("  - %s: %s" % (g, w.t(x[g])))
    for f, val in block.items():
        if f in ("checked", "resolved", "deliberate_ok", "summary", "findings", "open") or not val:
            continue
        w.w()
        w.w("### %s" % f)
        for x in _list(val):
            w.item(x)
    w.w()


def digest(res: dict, src_name: str, src_hash: str, ex: Excluder, width: int) -> str:
    w = Writer(width)
    d = _dict(res.get("derived"))
    kind = d.get("workflow") or ("calibration" if "aspects" in res else
                                 "amendment check" if any(k in res for k in ("fidelity", "resolution")) else "result")
    w.w("# Digest: %s%s" % (kind, " (%s)" % d["venue"] if d.get("venue") else ""))
    w.w()
    w.w("- source: %s, sha256 %s" % (src_name, src_hash))
    w.w("- made by %s on %s" % (VERSION, datetime.date.today().isoformat()))
    if "cards" in res or "aspects" in res:
        w.w("- cards %d; aspects %d; own drafts: %s" % (len(_list(res.get("cards"))), len(_list(res.get("aspects"))),
                                                        ", ".join(ex.kept) or "none"))
    if ex.active:
        w.w("- calibration-only digest: %d own draft(s) excluded: their bar-table columns and the gap column, "
            "the text of moves, recommendations and critic lessons aimed at a draft or a named project, "
            "own-draft quotes and evidence, closeness notes, the pipeline and every other critic block are left "
            "out; %d mention(s) of their keys replaced by [own]; %d absolute path(s) rewritten"
            % (len(ex.excluded), ex.redactions, ex.paths.count if ex.paths else 0))
        w.w("- %s" % PASS1_NOTE)
    w.w()
    if "cards" in res:
        render_cards(w, res)
    for a in _list(res.get("aspects")):
        if isinstance(a, dict):
            render_aspect(w, a)
        else:
            w.w("## Aspect (unexpected shape)")
            w.w()
            w.item(a)
            w.w()
    if res.get("critic") is not None:
        if isinstance(res["critic"], dict):
            render_critic(w, res["critic"])
        else:
            w.w("## Critic")
            w.w()
            for x in _list(res["critic"]):
                w.item(x)
            w.w()
    for name in ("fidelity", "consistency", "numbers", "resolution"):
        if isinstance(res.get(name), dict):
            render_check(w, name, res[name])
    handled = {"aspects", "critic"} | ({"cards", "missing"} if "cards" in res else set())
    handled |= {f for f in ("derived", "fidelity", "consistency", "numbers", "resolution") if isinstance(res.get(f), dict)}
    for f, val in res.items():
        if f in handled or not val:
            continue
        w.w("## %s" % f)
        for x in _list(val):
            w.item(x)
        w.w()
    if d:
        w.w("## Derived")
        w.w()
        w.w("```json")
        w.w(json.dumps(d, ensure_ascii=False, indent=1))
        w.w("```")
    return "\n".join(w.lines).rstrip() + "\n"


# ------------------------------------------------------------------ leak check and scrub
def _loose_tok(tok: str) -> str:
    import unicodedata
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKC", tok).lower())


def _loose_words(text: str) -> list[str]:
    return [t for t in (_loose_tok(x) for x in text.split()) if t]


def own_grams(own_path: Path) -> set[str]:
    """Every eight-word run of an own text (case, punctuation and hyphens ignored); runs of
    under 30 letters and digits are too generic to count."""
    import textsplit
    own = _loose_words(textsplit.read_any(own_path))
    grams = (" ".join(own[i:i + SHINGLE]) for i in range(len(own) - SHINGLE + 1))
    return {g for g in grams if len(g) >= 30}


def leak_check(digest_text: str, grams: set[str]) -> list[str]:
    dig = _loose_words(digest_text)
    hits, last = [], -SHINGLE
    for i in range(len(dig) - SHINGLE + 1):
        g = " ".join(dig[i:i + SHINGLE])
        if g in grams:
            if i >= last + SHINGLE:
                hits.append(g)
            last = i
    return hits


def scrub(text: str, grams: set[str]) -> tuple[str, int]:
    """Replace every run of words shared with an own text by "[own text]", line by line."""
    toks = [(m.start(), m.end(), _loose_tok(m.group(0))) for m in re.finditer(r"\S+", text)]
    idx = [i for i, t in enumerate(toks) if t[2]]
    marked: set[int] = set()
    for j in range(len(idx) - SHINGLE + 1):
        if " ".join(toks[idx[k]][2] for k in range(j, j + SHINGLE)) in grams:
            marked.update(range(idx[j], idx[j + SHINGLE - 1] + 1))
    out, pos, i, runs = [], 0, 0, 0
    while i < len(toks):
        if i not in marked:
            i += 1
            continue
        j = i
        while j + 1 < len(toks) and j + 1 in marked and "\n" not in text[toks[j][1]:toks[j + 1][0]]:
            j += 1
        out.append(text[pos:toks[i][0]])
        out.append("[own text]")
        pos, i, runs = toks[j][1], j + 1, runs + 1
    out.append(text[pos:])
    return "".join(out), runs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Markdown digest of a calibration workflow result.",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("result", help="the workflow result JSON")
    ap.add_argument("--out", help="write the digest here (default: print)")
    ap.add_argument("--exclude-own", metavar="KEY[,KEY]|all", help="drop these own drafts (calibration-only digest)")
    ap.add_argument("--project-root", help="with --exclude-own: absolute paths under this folder become "
                                           "project-relative (default: the current folder)")
    ap.add_argument("--width", type=int, default=0, help="cut each field to N characters (default 0: no cut)")
    ap.add_argument("--leak-check", action="append", metavar="OWN_TEXT",
                    help="an own draft's clean text; fails on any eight-word run it shares with the digest")
    ap.add_argument("--scrub", action="store_true",
                    help="with --leak-check: replace every shared run by [own text], then check again")
    a = ap.parse_args(argv)
    if a.scrub and not a.leak_check:
        ap.error("--scrub needs the own texts, given with --leak-check")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    path = Path(a.result)
    if not path.is_file():
        print("ERROR: file not found: %s" % path, file=sys.stderr)
        return 2
    raw = path.read_bytes()
    try:
        res = unwrap(json.loads(raw.decode("utf-8")))
    except (ValueError, UnicodeDecodeError) as exc:
        print("ERROR: %s is not a JSON result (%s)" % (path, exc), file=sys.stderr)
        return 2
    if not isinstance(res, dict):
        print("ERROR: %s: expected a JSON object" % path, file=sys.stderr)
        return 2
    root = Path(a.project_root) if a.project_root else Path.cwd()
    ex = Excluder(res, a.exclude_own, root)
    res2 = ex.apply(res)
    text = digest(res2, path.name, hashlib.sha256(raw).hexdigest()[:16], ex, a.width)
    if ex.unknown:
        print("WARNING: --exclude-own names keys the result does not carry: %s (their mentions are still "
              "replaced)" % ", ".join(ex.unknown), file=sys.stderr)
    if ex.word_keys:
        print("WARNING: %s is an ordinary word, so only its own_/ours_/our_/# forms and targets were replaced; "
              "its bare mentions stay as they are: check them by eye" % ", ".join(ex.word_keys), file=sys.stderr)
    if a.exclude_own and not ex.keys:
        print("NOTE: the result carries no own drafts", file=sys.stderr)
    if ex.active:
        print("NOTE: %s" % PASS1_NOTE, file=sys.stderr)
    checks = []
    for lp in a.leak_check or []:
        p = Path(lp)
        if not p.is_file():
            print("ERROR: leak-check text not found: %s" % p, file=sys.stderr)
            return 2
        try:
            checks.append((p, own_grams(p)))
        except SystemExit as exc:
            print("ERROR: leak-check text %s: %s" % (p, exc.code), file=sys.stderr)
            return 2
        except (OSError, ValueError) as exc:
            print("ERROR: leak-check text %s: %s" % (p, exc), file=sys.stderr)
            return 2
    if a.scrub:
        total = 0
        for p, grams in checks:
            text, n = scrub(text, grams)
            total += n
            print("scrub %s: %d run(s) replaced by [own text]" % (p.name, n), file=sys.stderr)
        head_end = text.find("\n\n", text.find("\n\n") + 2)  # the end of the header list
        head_end = head_end if head_end >= 0 else len(text.rstrip("\n"))
        text = text[:head_end] + "\n- scrubbed: %d run(s) shared with the own drafts' text replaced by [own text]" \
            % total + text[head_end:]
    leaked = False
    for p, grams in checks:
        hits = leak_check(text, grams)
        if hits:
            leaked = True
            print("LEAK: %d eight-word run(s) of %s appear in the digest; do not file it (or use --scrub). "
                  "First: %s" % (len(hits), p.name, " | ".join(hits[:5])), file=sys.stderr)
        else:
            print("leak check %s: no shared eight-word run (paraphrase is not checked)" % p.name, file=sys.stderr)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text, encoding="utf-8", newline="\n")
        print("%d characters -> %s" % (len(text), a.out))
    else:
        print(text)
    return 1 if leaked else 0


if __name__ == "__main__":
    sys.exit(main())
