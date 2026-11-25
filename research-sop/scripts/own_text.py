#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Clean text of an own LaTeX draft, for calib_measure.py, verify_quotes.py and the
calibration workflows' own[].text.

Usage:
  python own_text.py --tex-root DIR [--main main.tex] [options]
  python own_text.py --files sec1.tex sec2.tex ... [--abstract-from main.tex] [options]
Options:
  --git-ref REF        read every file as committed at REF (git show), not the working tree
  --strip-macro NAME   a project macro to drop with its arguments (repeatable or
                       comma-separated), e.g. a to-do or highlighting macro
  --no-captions        leave out the captions section
  --name NAME          the document's name in the report (default: the main file's stem)
  --out FILE           write the text here (default: print it)

--tex-root follows \\input and \\include from the main file, recursively, as LaTeX does
(paths resolve against the main file's folder). --files takes section files in reading
order; each one's own \\input lines are followed. With --files, --abstract-from takes only
the abstract (environment or \\abstract{..}) of that file.

The text is texclean.py's (in <plugin>/scripts/): sections become
Markdown headings, the abstract a "# Abstract" section, citations "[cite]", references
"N"; floats, maths displays, footnotes and the bibliography are removed. A final section
"# Appendix: figure and table captions" lists each captioned float in order of appearance:
  Figure 1: <caption>
  Table 2 (appendix): <caption>
(numbered per kind in source order; "(appendix)" marks floats after \\appendix). Its
heading maps to the appendix role, so textsplit.py and sentence_metrics.py leave it out of
the body, and calib_measure.py reads caption lengths from it.

The report line gives words, captions, missing inputs and the text's sha256. Own-draft
text stays in the project: never put it in a venue study folder.

"""
from __future__ import annotations

import argparse
import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

WRITER_SCRIPTS = Path(__file__).resolve().parent   # every kit script sits in this one folder
if str(WRITER_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(WRITER_SCRIPTS))
try:
    import texclean  # noqa: E402
    import textsplit  # noqa: E402
except ImportError as _e:  # pragma: no cover - installation problem
    raise SystemExit("own_text.py needs texclean.py and textsplit.py beside it, at %s (%s)" % (WRITER_SCRIPTS, _e))

CAPTIONS_HEADING = "# Appendix: figure and table captions"
INPUT = texclean.INPUT   # the one input-following pattern: \\input, \\include, \\subfile, \\import, \\subimport
FLOAT_KIND = {
    "figure": "Figure", "figure*": "Figure", "wrapfigure": "Figure", "sidewaysfigure": "Figure",
    "teaserfigure": "Figure", "table": "Table", "table*": "Table", "wraptable": "Table",
    "sidewaystable": "Table",
}


# ------------------------------------------------------------------ captions
def float_captions(tex: str) -> list[dict]:
    """[{kind, number, appendix, text}] for every captioned float, in source order. The
    last \\caption of a float is its own (subfigure captions come first)."""
    tex = texclean._strip_comments(tex)
    app = re.search(r"\\appendix\b", tex)
    app_at = app.start() if app else len(tex)
    names = sorted(FLOAT_KIND, key=len, reverse=True)
    pat = re.compile(r"\\begin\{(" + "|".join(re.escape(n) for n in names) + r")\}(.*?)\\end\{\1\}", re.S)
    count = {"Figure": 0, "Table": 0}
    out = []
    for m in pat.finditer(tex):
        caps = texclean.captions(m.group(2))
        if not caps:
            continue
        kind = FLOAT_KIND[m.group(1)]
        count[kind] += 1
        out.append(dict(kind=kind, number=count[kind], appendix=m.start() >= app_at, text=caps[-1]))
    return out


def captions_section(caps: list[dict]) -> str:
    rows = ["%s %d%s: %s" % (c["kind"], c["number"], " (appendix)" if c["appendix"] else "", c["text"])
            for c in caps]
    return "\n\n%s\n\n%s\n" % (CAPTIONS_HEADING, "\n\n".join(rows)) if rows else ""


# ------------------------------------------------------------------ git reading
class GitTree:
    """Files of a repository as committed at one ref."""

    def __init__(self, start: Path, ref: str):
        self.ref = ref
        top = self._git(start, "rev-parse", "--show-toplevel").strip()
        self.top = Path(top).resolve()
        self.commit = self._git(self.top, "rev-parse", ref + "^{commit}").strip()
        listing = self._git(self.top, "ls-tree", "-r", "--name-only", ref)
        self.files = {ln.strip() for ln in listing.splitlines() if ln.strip()}

    @staticmethod
    def _git(cwd: Path, *args) -> str:
        cwd = Path(cwd)
        while not cwd.exists() and cwd != cwd.parent:
            cwd = cwd.parent
        r = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        if r.returncode != 0:
            raise SystemExit("git %s failed: %s" % (" ".join(args), r.stderr.strip()))
        return r.stdout

    def rel(self, path: Path) -> str | None:
        try:
            return Path(os.path.normpath(Path(path).resolve())).relative_to(self.top).as_posix()
        except ValueError:
            return None

    def exists(self, path: Path) -> bool:
        r = self.rel(path)
        return r is not None and r in self.files

    def read(self, path: Path) -> str:
        r = self.rel(path)
        if r is None or r not in self.files:
            raise SystemExit("%s is not in %s at %s" % (path, self.top.name, self.ref))
        return self._git(self.top, "show", "%s:%s" % (self.ref, r))


def _norm(path: Path) -> str:
    return os.path.normcase(os.path.normpath(str(path.resolve())))


def flatten_git(main: Path, tree: GitTree, missing: list, root: Path | None = None,
                seen: frozenset = frozenset(), depth: int = 0) -> str:
    """texclean.flatten for files read from a git ref: the same input forms (\\input,
    \\include, \\subfile, \\import, \\subimport and the *from variants), the same
    resolution order, and a subfile's preamble dropped, so the tree measured at a tag
    holds the same text as the working tree."""
    root = root or main.resolve().parent
    seen = seen | {_norm(main)}
    text = texclean._strip_comments(tree.read(main))
    if depth:
        text = texclean._body_of_subfile(text)

    def resolve(name: str, bases) -> Path | None:
        name = name.strip().strip('"').strip()
        for base in bases:
            for cand in (base / name, base / (name + ".tex")):
                if tree.exists(cand):
                    return cand
        return None

    def repl(m: re.Match) -> str:
        if m.group(1):
            name = (m.group(2) or m.group(3)).strip()
            path = resolve(name, (root, main.parent))
        else:
            folder, name = m.group(5).strip().strip('"'), m.group(6).strip()
            sub = m.group(4).startswith("sub")
            bases = (main.parent / folder, root / folder) if sub else (root / folder, main.parent / folder)
            path = resolve(name, bases)
            name = (folder.rstrip("/") + "/" + name.strip('"')) if folder else name
        if path is None or depth > 20 or _norm(path) in seen:
            if path is None:
                missing.append(name)
            return "\n%% [texclean: missing input %s]\n" % name if path is None else ""
        return "\n" + flatten_git(path, tree, missing, root, seen, depth + 1) + "\n"

    return INPUT.sub(repl, text)


# ------------------------------------------------------------------ build
def abstract_only(tex: str) -> str:
    tex = texclean._strip_comments(tex)
    m = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", tex, re.S)
    if m:
        return "\\begin{abstract}%s\\end{abstract}" % m.group(1)
    mm = re.search(r"\\abstract(?![A-Za-z])\s*(?=\{)", tex)
    if mm:
        args, _ = texclean._macro_args(tex, mm.end())
        if args:
            return "\\begin{abstract}%s\\end{abstract}" % args[0]
    return ""


def build(a) -> tuple[str, dict]:
    missing: list[str] = []
    tree = None
    if a.git_ref:
        start = Path(a.tex_root) if a.tex_root else Path(a.files[0]).parent
        tree = GitTree(start.resolve(), a.git_ref)

    def read_flat(path: Path) -> str:
        if tree:
            return flatten_git(path, tree, missing)
        if not path.is_file():
            raise SystemExit("file not found: %s" % path)
        return texclean.flatten(path, missing)

    if a.tex_root:
        main = Path(a.tex_root) / a.main
        flat = read_flat(main)
        sources = [main]
    else:
        sources = [Path(f) for f in a.files]
        parts = []
        if a.abstract_from:
            ab_path = Path(a.abstract_from)
            if not tree and not ab_path.is_file():
                raise SystemExit("file not found: %s" % ab_path)
            raw = tree.read(ab_path) if tree else ab_path.read_text(encoding="utf-8", errors="replace")
            ab = abstract_only(raw)
            if not ab:
                print("WARNING: no abstract environment or \\abstract{} in %s" % ab_path, file=sys.stderr)
            parts.append(ab)
        parts += [read_flat(p) for p in sources]
        flat = "\n\n".join(parts)
    macros = []
    for m in a.strip_macro or []:
        macros += [x.strip().lstrip("\\") for x in m.split(",") if x.strip()]
    text = texclean.clean(flat, strip_macros=macros)
    caps = [] if a.no_captions else float_captions(flat)
    text = text.rstrip("\n") + "\n" + captions_section(caps)
    info = dict(name=a.name or sources[0].stem, words=textsplit.count_words(text), missing=missing,
                figures=sum(1 for c in caps if c["kind"] == "Figure"),
                tables=sum(1 for c in caps if c["kind"] == "Table"),
                appendix_captions=sum(1 for c in caps if c["appendix"]),
                sha256=hashlib.sha256(text.encode("utf-8")).hexdigest()[:16],
                git=dict(ref=tree.ref, commit=tree.commit[:12]) if tree else None)
    return text, info


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Clean text of an own LaTeX draft.",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--tex-root", help="folder of the main file")
    src.add_argument("--files", nargs="+", help="section files in reading order")
    ap.add_argument("--main", default="main.tex", help="main file inside --tex-root (default main.tex)")
    ap.add_argument("--abstract-from", help="with --files: take only the abstract of this file")
    ap.add_argument("--git-ref", help="read the files as committed at this ref")
    ap.add_argument("--strip-macro", action="append", help="macro to drop with its arguments")
    ap.add_argument("--no-captions", action="store_true", help="leave out the captions section")
    ap.add_argument("--name", help="document name for the report")
    ap.add_argument("--out", help="write the text here (default: print)")
    a = ap.parse_args(argv)
    if a.abstract_from and not a.files:
        ap.error("--abstract-from goes with --files (with --tex-root the main file's abstract is kept)")
    try:
        text, info = build(a)
    except SystemExit as exc:
        if isinstance(exc.code, str):
            print("ERROR: %s" % exc.code, file=sys.stderr)
            return 2
        raise
    except (OSError, ValueError) as exc:
        print("ERROR: %s" % exc, file=sys.stderr)
        return 2
    for m in info["missing"]:
        print("WARNING: input not found: %s" % m, file=sys.stderr)
    report = "%s: %d words; %d figure and %d table captions (%d in the appendix); sha256 %s%s" % (
        info["name"], info["words"], info["figures"], info["tables"], info["appendix_captions"], info["sha256"],
        "; git %s at %s" % (info["git"]["ref"], info["git"]["commit"]) if info["git"] else "")
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text, encoding="utf-8", newline="\n")
        print("%s -> %s" % (report, a.out))
    else:
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
        print(text)
        print(report, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
