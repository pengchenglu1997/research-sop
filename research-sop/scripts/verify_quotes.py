#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Check quotes against their source texts: the one quote check of the kit and of the literature library.

Usage:
  python verify_quotes.py (--text KEY=PATH ... | --manifest set.json) [--own KEY=PATH ...]
                          (--quotes quotes.json | --result result.json)
                          [--window-share 0.5] [--all] [--json out.json]
  python verify_quotes.py --ledger LEDGER.md (--pages PAGES.json | --pdf FILE.pdf) [--dry-run]

Ledger mode reads the quote rows of a literature-library evidence ledger
(`quote:: "..." · page:: <label> · pidx:: <n> · check:: <...>`; rows inside HTML comments are
template examples and are left alone), checks each quote on its page and the next (PAGES.json
is the list of the PDF's page texts, zero-based; --pdf reads them from the PDF with PyMuPDF), and
rewrites its check:: field: "✅ verbatim <date>"; "❌ approximate (<level>) <date>" when the
nearest match on those pages is not verbatim; "❌ wrong page, found at pidx <n> <date>" when the
quote is verbatim on another page; "❌ not found <date>". It also writes quotes_checked
(verbatim/total) in the front matter. --dry-run prints and writes nothing.

Sources: --text (repeatable) and --own name a text per key; --manifest takes the "text" of
each entry, else its "pdf" (the same manifest calib_measure.py reads). Any file
textsplit.py reads works: .txt/.md, .pdf (text layer), .tex (flattened), .docx.

Quotes:
  --quotes   a JSON list of {"key": .., "quote": ..} (also "paper" for "key", and an
             optional "id"), or of [key, quote] or [id, key, quote] rows.
  --result   a calibration workflow's result JSON (possibly wrapped as {"result": ..}):
             every "quote" field and every *_quote(s) field of the cards, norms, moves,
             recommendations and critic. A card's quotes belong to its paper; an evidence
             item names its paper; an own-draft quote belongs to the move's target. The
             already-failed quotes (quotes_failed) are left out. A JSON object with none of
             cards, aspects or critic is one saved card (a tech-inspiration reader's card
             file): every quote field in it, the re-check a route runs after the workflow.
  A quote's key names its source when it equals a source key, starts with one followed by
  ":" or a space ("lee2025: Lee et al."), or contains exactly one as a whole token. Any
  other key (none or several match) is searched in every source and printed with "*".

Levels, strongest first:
  FOUND      verbatim, up to whitespace and a word hyphenated at a line end
  LOOSE      verbatim once case, punctuation, spacing, hyphens, ligatures and quote marks
             are ignored
  PARTS      a quote with an ellipsis ("..." or the ellipsis character) or a bracketed
             insertion that is not verbatim as a whole, but whose parts are all found (LOOSE
             rules) in the source's order, a one-word part close to its neighbour. The
             bracketed text the source lacks is printed: read it, since it may change a
             number or the sense
  WINDOW     at least --window-share of its six-word windows occur (LOOSE rules): a
             changed word, a page break or an omitted citation; or a split quote whose
             parts are all found but not in the source's order; read it by eye
  NOT_FOUND  none of these; the longest run of consecutive words found is reported
The whole quote is always tried first. It is split only when it is neither FOUND nor
LOOSE: on every ellipsis, and on a [...] only when that bracketed text is absent from
the source (a bracket the source has, such as "[0.76-0.81]", stays part of the text).

**Verbatim**, the one definition every use that says "verbatim" or "checked" relies on: the
quote, or each piece between its elisions ("..." or the ellipsis character) in the source's
order, occurs in the source exactly after one normalisation, `exact_norm`: Unicode NFKC,
dashes and quote marks unified, a word hyphenated at a line end rejoined, markdown emphasis
(* and _) dropped, heading, quote and table marks (# > |) read as spaces, a bracketed number
"[12]" read as "12", whitespace collapsed, case ignored. Letters, digits, spaces and every
other punctuation mark (a decimal point, a comma) must match. A quote with bracketed text the
source lacks is not verbatim. LOOSE, which also ignores spaces and punctuation, is a level of
its own and, like WINDOW and NOT_FOUND, not verbatim: a WINDOW or LOOSE quote is an
approximate match to read by eye, never a pass.

Prints every quote below FOUND (all of them with --all) and a count per level; each result in
--json carries "verbatim": true or false.
Exit codes: 0 every quote verbatim; 1 at least one is not; 2 bad arguments, an unreadable
source, or a quotes, result, ledger or pages file that is missing or not valid.

"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

WRITER_SCRIPTS = Path(__file__).resolve().parent   # every kit script sits in this one folder
if str(WRITER_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(WRITER_SCRIPTS))
try:
    import textsplit  # noqa: E402
except ImportError as _e:  # pragma: no cover - installation problem
    raise SystemExit("verify_quotes.py needs textsplit.py beside it, at %s (%s)"
                     % (WRITER_SCRIPTS, _e))

LEVELS = ("FOUND", "LOOSE", "PARTS", "WINDOW", "NOT_FOUND")
MARKS = {"’": "'", "‘": "'", "“": '"', "”": '"', "–": "-", "—": "-",
         "−": "-", "­": "", " ": " "}
PAGE_MARK = re.compile(r"^[^\n]*=+\s*PAGE\s*\d+\s*=+[^\n]*$", re.M)
SPLIT_PARTS = re.compile(r"\.\s?\.\s?\.|…|\[[^\]]{0,80}\]")
WINDOW = 6
ATTACH = 200       # a one-word part must lie within this many letters and digits of its neighbour
MAX_STEPS = 20000  # search budget for the in-order match of a split quote


# ------------------------------------------------------------------ normalisation
def _ws(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def strict_forms(text: str) -> tuple[str, str]:
    """Whitespace collapsed, with line-end hyphenation dropped and kept."""
    t = PAGE_MARK.sub("", text.replace("\r\n", "\n"))
    return (_ws(re.sub(r"(\w)-[ \t]*\n\s*(\w)", r"\1\2", t)), _ws(re.sub(r"-[ \t]*\n\s*", "-", t)))


def loose(s: str) -> str:
    s = unicodedata.normalize("NFKC", s)
    for k, v in MARKS.items():
        s = s.replace(k, v)
    s = re.sub(r"(\w)-[ \t]*\n\s*(\w)", r"\1\2", s)
    return re.sub(r"[^a-z0-9]", "", s.lower())


class Source:
    def __init__(self, key: str, path: Path | None = None, text: str | None = None):
        self.key, self.path = key, path
        if text is not None:
            raw = text
        else:
            try:
                raw = textsplit.read_any(path)
            except SystemExit:
                raise
            except Exception as exc:
                raise SystemExit("%s: cannot read %s (%s)" % (key, path, exc))
        raw = PAGE_MARK.sub("", raw)
        self.strict = strict_forms(raw)
        self.marked = tuple(_marks(s) for s in self.strict)  # for finding a bracket in the source
        self.loose = loose(raw)
        self.exact = exact_norm(raw)
        self.words = _ws(raw).split()


def _marks(s: str) -> str:
    s = unicodedata.normalize("NFKC", s)
    for k, v in MARKS.items():
        s = s.replace(k, v)
    return s


def check_part(part: str, src: Source, share: float) -> tuple[str, str]:
    q = _ws(part)
    if any(q in s for s in src.strict):
        return "FOUND", ""
    lq = loose(q)
    if lq and lq in src.loose:
        return "LOOSE", ""
    words = q.split()
    if len(words) >= WINDOW:
        n = len(words) - WINDOW + 1
        hits = sum(1 for i in range(n) if loose(" ".join(words[i:i + WINDOW])) in src.loose)
        if hits / n >= share:
            return "WINDOW", "%d/%d six-word windows" % (hits, n)
        info = "%d/%d six-word windows" % (hits, n)
    else:
        info = "shorter than six words"
    best = 0
    for i in range(len(words)):
        j = i + best + 1
        while j <= len(words) and loose(" ".join(words[i:j])) in src.loose:
            best = j - i
            j += 1
    return "NOT_FOUND", "%s; longest run %d/%d words" % (info, best, len(words))


def split_quote(quote: str, src: Source) -> tuple[list[str], list[str]] | None:
    """The parts of a quote between its ellipses and the bracketed text the source lacks,
    and that bracketed text; None when nothing splits. A bracket the source has (a
    confidence interval, a citation number) stays inside its part."""
    cuts, inserted = [], []
    for m in SPLIT_PARTS.finditer(quote):
        tok = m.group(0)
        if tok.startswith("["):
            if any(_ws(_marks(tok)) in s for s in src.marked):
                continue
            if not re.fullmatch(r"\[\s*(?:\.\s?){3}\s*\]|\[\s*…\s*\]", tok):
                inserted.append(_ws(tok))
        cuts.append((m.start(), m.end()))
    if not cuts:
        return None
    parts, pos = [], 0
    for a, b in cuts:
        parts.append(quote[pos:a])
        pos = b
    parts.append(quote[pos:])
    return parts, inserted


def _in_order(lparts: list[str], short: list[bool], text: str) -> bool:
    """Whether every part occurs in order, each after the previous one ends; a pair with a
    one-word part must lie within ATTACH characters of each other."""
    steps = [0]

    def go(i: int, start: int) -> bool:
        if i == len(lparts):
            return True
        near = i > 0 and (short[i] or short[i - 1])
        pos = text.find(lparts[i], start)
        while pos >= 0:
            steps[0] += 1
            if steps[0] > MAX_STEPS or (near and pos - start > ATTACH):
                return False
            if go(i + 1, pos + len(lparts[i])):
                return True
            pos = text.find(lparts[i], pos + 1)
        return False

    return go(0, 0)


def check(quote: str, src: Source, share: float) -> tuple[str, str]:
    """The quote's level and a note. The whole quote is tried first; a split quote is never
    FOUND or LOOSE."""
    q = _ws(quote)
    if any(q in s for s in src.strict):
        return "FOUND", ""
    lq = loose(q)
    if lq and lq in src.loose:
        return "LOOSE", ""
    split = split_quote(quote, src)
    if split is None:
        return check_part(quote, src, share)
    parts, inserted = split
    parts = [p for p in parts if loose(p)]  # a part of punctuation alone has nothing to check
    ins = ("; bracketed text not in the source: %s" % ", ".join(inserted)) if inserted else ""
    if not parts:
        return "NOT_FOUND", "no words outside the ellipses and brackets" + ins
    if _in_order([loose(p) for p in parts], [len(p.split()) < 2 for p in parts], src.loose):
        return "PARTS", "%d part(s) found in order%s" % (len(parts), ins)
    worst, notes = "WINDOW", []
    for p in parts:
        lvl, info = check_part(p, src, share)
        if LEVELS.index(lvl) > LEVELS.index(worst):
            worst = lvl
        if info:
            notes.append("part '%s...': %s" % (" ".join(p.split()[:4]), info))
    if worst == "WINDOW" and not notes:
        notes.append("every part found, but not in the source's order (or a one-word part far from its neighbour)")
    return worst, "; ".join(notes) + ins


def exact_norm(s: str) -> str:
    """The normalisation of the verbatim definition (module docstring)."""
    s = unicodedata.normalize("NFKC", s)
    s = re.sub(r"[‐-―−]", "-", s)
    s = re.sub(r"[‘’‚‛`]", "'", s)
    s = re.sub(r"[“”„‟]", '"', s)
    s = re.sub(r"(\w)-[ \t]*\n\s*(\w)", r"\1\2", s)
    s = re.sub(r"[*_]", "", s)
    s = re.sub(r"[#>|]", " ", s)
    s = re.sub(r"\[(\d+)\]", r" \1 ", s)
    return re.sub(r"\s+", " ", s).strip().lower()


ELISION = re.compile(r"\s*(?:…|\.\s?\.\s?\.)\s*")


def is_verbatim(quote: str, src: Source, level: str | None = None) -> bool:
    """The one definition (module docstring): the quote, or its pieces between elisions in order,
    found in the source after exact_norm. `level` is not consulted; it is kept for callers."""
    split = split_quote(quote, src)
    if split is not None and split[1]:
        return False  # bracketed text the source lacks
    pieces = [exact_norm(p) for p in ELISION.split(quote) if exact_norm(p).strip(" .")]
    if not pieces:
        return False
    # in order; a one-word piece must lie within ATTACH characters of its neighbour, as for PARTS,
    # so a single word cannot be found anywhere on the page
    short = [len(p.split()) < 2 for p in pieces]
    return _in_order(pieces, short, src.exact)


# ------------------------------------------------------------------ the library's evidence ledgers
LEDGER_ROW = re.compile(
    r'quote:: "(?P<q>.+?)"(?= · page::)(?P<mid>.*?)pidx:: (?P<pidx>\d+)(?P<mid2>.*?)check:: (?P<check>[^·\n]*)')


def check_ledger(text: str, pages: list[str], today: str, share: float = 0.5) -> tuple[str, list[dict]]:
    """The ledger with every quote row's check:: field rewritten, and one result per quote. A quote
    is checked on its page and the next one (a quote may run over a page break); a template row
    (an empty quote, or one inside an HTML comment) is left as it is."""
    page_src = [Source("p%d" % i, text=p) for i, p in enumerate(pages)]
    results: list[dict] = []

    def judge(m: re.Match) -> str:
        q, pidx = m.group("q"), int(m.group("pidx"))
        if not q.strip(" …."):
            return m.group(0)
        window = Source("pidx %d" % pidx, text="\n".join(pages[pidx:pidx + 2])) if pidx < len(pages) else None
        level, info = check(q, window, share) if window else ("NOT_FOUND", "pidx past the last page")
        if window and is_verbatim(q, window, level):
            verdict = "✅ verbatim %s" % today
        else:
            hit = next((i for i, s in enumerate(page_src)
                        if is_verbatim(q, s, check(q, s, share)[0])), None)
            if hit is not None:
                verdict = "❌ wrong page, found at pidx %d %s" % (hit, today)
            elif level != "NOT_FOUND":
                verdict = "❌ approximate (%s) %s" % (level, today)
            else:
                verdict = "❌ not found %s" % today
        results.append(dict(pidx=pidx, quote=q, level=level, info=info, verbatim=verdict.startswith("✅"),
                            check=verdict))
        return 'quote:: "%s"%spidx:: %d%scheck:: %s ' % (q, m.group("mid"), pidx, m.group("mid2"), verdict)

    parts = re.split(r"(<!--.*?-->)", text, flags=re.S)
    out = "".join(p if p.startswith("<!--") else LEDGER_ROW.sub(judge, p) for p in parts)
    passed = sum(1 for r in results if r["verbatim"])
    out = re.sub(r"^quotes_checked:.*$", "quotes_checked: %d/%d" % (passed, len(results)), out, count=1, flags=re.M)
    out = re.sub(r"check:: (✅|❌)([^·\n]*?) +·", r"check:: \1\2 ·", out)
    out = re.sub(r"check:: (✅|❌)([^·\n]*?) +\n", r"check:: \1\2\n", out)
    return out, results


def pdf_pages(path) -> list[str]:
    """The PDF's page texts; a missing package, an unreadable file or no text layer ends the run with exit 2."""
    try:
        import pymupdf
    except ImportError:
        raise SystemExit("--pdf needs PyMuPDF: pip install pymupdf")
    try:
        with pymupdf.open(path) as doc:
            pages = [p.get_text() for p in doc]
    except Exception as exc:
        raise SystemExit("--pdf %s: cannot read (%s)" % (path, exc))
    if not any(p.strip() for p in pages):
        raise SystemExit("--pdf %s: no text layer, so no quote can be checked" % path)
    return pages


def ledger_main(a) -> int:
    import datetime as dt
    try:
        text = Path(a.ledger).read_text(encoding="utf-8")
        pages = pdf_pages(a.pdf) if a.pdf else read_json(a.pages, "--pages")
    except OSError as exc:
        print("ERROR: %s" % exc, file=sys.stderr)
        return 2
    except SystemExit as exc:
        print("ERROR: %s" % exc.code, file=sys.stderr)
        return 2
    if not isinstance(pages, list) or not all(isinstance(p, str) for p in pages):
        print("ERROR: --pages %s: expected a JSON list of page texts" % a.pages, file=sys.stderr)
        return 2
    out, results = check_ledger(text, pages, dt.date.today().isoformat(), a.window_share)
    for r in results:
        print("[%s] p%d %s: %s" % (r["check"], r["pidx"], r["level"], _ws(r["quote"])[:70]))
    passed = sum(1 for r in results if r["verbatim"])
    print("%d/%d quotes verbatim" % (passed, len(results)))
    if not a.dry_run:
        Path(a.ledger).write_text(out, encoding="utf-8", newline="\n")
    return 0 if passed == len(results) else 1


# ------------------------------------------------------------------ quotes
def resolve_key(name, keys: list[str]) -> str | None:
    """The source key a quote's key names: an exact match (also after an own_/our_/ours_
    prefix), then a key the name starts with, followed by ":" or a space, then the one key
    found as a whole token. None when no key or several keys match."""
    if name is None:
        return None
    name = str(name).strip()
    stripped = re.sub(r"^(?:own_|our_|ours_)", "", name)
    for n in (name, stripped):
        if n in keys:
            return n
    low = name.lower()
    starts = [k for k in keys if re.match(re.escape(k.lower()) + r"(?:[:\s]|$)", low)]
    if len(starts) == 1:
        return starts[0]
    tokens = [k for k in keys if re.search(r"(?<![A-Za-z0-9])" + re.escape(k.lower()) + r"(?![A-Za-z0-9])", low)]
    return tokens[0] if len(tokens) == 1 else None


def read_json(path, what: str):
    """A JSON file's content; a missing file or invalid JSON ends the run with exit 2."""
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise SystemExit("%s %s: %s" % (what, path, exc))


def load_quotes(path) -> list[dict]:
    data = read_json(path, "--quotes")
    if isinstance(data, dict):
        data = data.get("quotes", [])
    if not isinstance(data, list):
        raise SystemExit("--quotes %s: expected a JSON list of quotes (or an object with a \"quotes\" list)" % path)
    out = []
    for i, it in enumerate(data):
        if isinstance(it, dict):
            q = it.get("quote")
            k = it.get("key", it.get("paper"))
            qid = str(it.get("id", i + 1))
        elif isinstance(it, (list, tuple)) and len(it) == 2:
            k, q, qid = it[0], it[1], str(i + 1)
        elif isinstance(it, (list, tuple)) and len(it) == 3:
            qid, k, q = str(it[0]), it[1], it[2]
        else:
            raise SystemExit("%s: entry %d is not {key, quote}, [key, quote] or [id, key, quote]" % (path, i + 1))
        if isinstance(q, str) and q.strip():
            out.append(dict(id=qid, key=k, quote=q))
    return out


def unwrap(res):
    """The result inside a wrapper such as {"result": ..., "runId": ...}; a JSON string is parsed."""
    if isinstance(res, str):
        res = json.loads(res)
    while isinstance(res, dict) and "result" in res and not any(k in res for k in ("cards", "aspects", "critic")):
        res = res["result"]
        if isinstance(res, str):
            res = json.loads(res)
    return res


def _is_quote_field(name: str) -> bool:
    return name == "quote" or name.endswith("_quote") or name.endswith("_quotes") or name == "quotes"


def quotes_from_result(res, keys: list[str]) -> list[dict]:
    try:
        res = unwrap(res)
    except ValueError as exc:
        raise SystemExit("--result: a wrapped result is not valid JSON (%s)" % exc)
    if not isinstance(res, dict):
        raise SystemExit("--result: expected a JSON object, got a %s" % type(res).__name__)
    out: list[dict] = []

    def add(key, q, where):
        if isinstance(q, str) and q.strip():
            out.append(dict(id=where, key=key, quote=q))

    def walk(obj, key, where):
        if isinstance(obj, dict):
            own_key = key
            if "paper" in obj and isinstance(obj.get("paper"), str) and ("quote" in obj):
                own_key = obj["paper"]
            for f, v in obj.items():
                if f == "quotes_failed":
                    continue
                if f in ("own_quote", "our_quote"):
                    add(obj.get("target"), v, "%s.%s" % (where, f))
                    continue
                if _is_quote_field(f) and isinstance(v, str):
                    add(own_key, v, "%s.%s" % (where, f))
                elif _is_quote_field(f) and isinstance(v, list) and all(isinstance(x, str) for x in v):
                    for i, x in enumerate(v):
                        add(own_key, x, "%s.%s[%d]" % (where, f, i))
                elif isinstance(v, (dict, list)):
                    walk(v, own_key, "%s.%s" % (where, f))
        elif isinstance(obj, list):
            for i, x in enumerate(obj):
                walk(x, key, "%s[%d]" % (where, i))

    for i, c in enumerate(res.get("cards") or []):
        walk(c, c.get("paper") if isinstance(c, dict) else None, "cards[%d]" % i)
    for a in res.get("aspects") or []:
        if isinstance(a, dict):
            walk(a.get("verified") or a.get("synth") or {}, None, "aspect %s" % a.get("aspect"))
    if isinstance(res.get("critic"), dict):
        walk(res["critic"], None, "critic")
    if not any(k in res for k in ("cards", "aspects", "critic")):
        # one saved card (a tech-inspiration reader's card file): every quote field in it
        walk(res, res.get("paper") if isinstance(res.get("paper"), str) else None, "card")
    return out


# ------------------------------------------------------------------ CLI
def _pair(spec: str) -> tuple[str, str]:
    if "=" in spec:
        k, v = spec.split("=", 1)
        if k.strip() and v.strip():
            return k.strip(), v.strip()
    return Path(spec).stem, spec


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Check quotes against their source texts.",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("--text", action="append", metavar="KEY=PATH", help="a source text (repeatable)")
    ap.add_argument("--own", action="append", metavar="KEY=PATH", help="an own draft's text (repeatable)")
    ap.add_argument("--manifest", help="calibration manifest (text, else pdf, per key)")
    q = ap.add_mutually_exclusive_group()
    q.add_argument("--quotes", help="JSON list of {key, quote}")
    q.add_argument("--result", help="a calibration workflow's result JSON")
    q.add_argument("--ledger", help="a literature-library evidence ledger (with --pages or --pdf)")
    ap.add_argument("--pages", help="ledger mode: JSON list of the PDF's page texts, zero-based")
    ap.add_argument("--pdf", help="ledger mode: the PDF itself, instead of --pages")
    ap.add_argument("--dry-run", action="store_true", help="ledger mode: print, write nothing")
    ap.add_argument("--window-share", type=float, default=0.5,
                    help="share of six-word windows that makes WINDOW (default 0.5)")
    ap.add_argument("--all", action="store_true", help="print FOUND quotes too")
    ap.add_argument("--json", help="write every result here")
    a = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    if a.ledger:
        if bool(a.pages) == bool(a.pdf):
            ap.error("--ledger needs --pages or --pdf, one of them")
        return ledger_main(a)
    if not (a.quotes or a.result):
        ap.error("give --quotes, --result or --ledger")
    specs: dict[str, Path] = {}
    try:
        if a.manifest:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            import calib_measure
            for e in calib_measure.load_manifest(a.manifest):
                specs[e["key"]] = e["text_path"] or e["pdf_path"]
        for spec in (a.text or []) + (a.own or []):
            k, v = _pair(spec)
            specs[k] = Path(v).expanduser()
        if not specs:
            ap.error("give the source texts with --text, --own or --manifest")
        for k, p in specs.items():
            if not Path(p).is_file():
                raise SystemExit("%s: file not found: %s" % (k, p))
        sources = {k: Source(k, Path(p)) for k, p in specs.items()}
        quotes = load_quotes(a.quotes) if a.quotes else quotes_from_result(
            read_json(a.result, "--result"), list(sources))
    except SystemExit as exc:
        if isinstance(exc.code, str):
            print("ERROR: %s" % exc.code, file=sys.stderr)
            return 2
        raise
    except (OSError, ValueError) as exc:
        print("ERROR: %s" % exc, file=sys.stderr)
        return 2
    keys = list(sources)
    results = []
    unresolved = set()
    for it in quotes:
        k = resolve_key(it["key"], keys)
        if k is not None:
            lvl, info = check(it["quote"], sources[k], a.window_share)
            shown = k
            verb = is_verbatim(it["quote"], sources[k], lvl)
        else:
            unresolved.add(str(it["key"]) if it["key"] is not None else "(no key)")
            best = ("NOT_FOUND", "not found in any source", "")
            for kk, src in sources.items():
                lvl, info = check(it["quote"], src, a.window_share)
                if LEVELS.index(lvl) < LEVELS.index(best[0]):
                    best = (lvl, info, kk)
            lvl, info = best[0], best[1]
            shown = "*" + best[2]
            verb = bool(best[2]) and is_verbatim(it["quote"], sources[best[2]], lvl)
        results.append(dict(id=it["id"], key=it["key"], source=shown, level=lvl, info=info, verbatim=verb,
                            quote=it["quote"]))
    counts = {lvl: sum(1 for r in results if r["level"] == lvl) for lvl in LEVELS}
    not_verbatim = sum(1 for r in results if not r["verbatim"])
    for r in results:
        if r["level"] != "FOUND" or a.all:
            print("[%s] %s (%s): %s%s" % (r["level"], r["source"], r["id"], _ws(r["quote"])[:140],
                                         ("\n      " + r["info"]) if r["info"] else ""))
    if unresolved:
        print("keys not among the sources, searched in all (*): %s" % ", ".join(sorted(unresolved)[:20]))
    print("%d quotes: %s; not verbatim %d" % (len(results), ", ".join("%s %d" % (k, v) for k, v in counts.items()),
                                               not_verbatim))
    if a.json:
        Path(a.json).parent.mkdir(parents=True, exist_ok=True)
        Path(a.json).write_text(json.dumps(dict(counts=counts, not_verbatim=not_verbatim, results=results), indent=1,
                                           ensure_ascii=False), encoding="utf-8", newline="\n")
        print("-> %s" % a.json)
    return 1 if not_verbatim else 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # a legacy console code page must not crash a print
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
