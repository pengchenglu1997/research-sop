#!/usr/bin/env python3
"""Reported statistics in a draft, recomputed from the numbers printed beside them.

`statistical-reporting.md` section 3 lists the arithmetic a reader can redo from the page.
This script does the part that needs no judgment and lists the rest for a hand check. It
changes nothing: a mismatch is the researcher's question (which printed value is wrong),
and the answer is fixed where the number was produced, then in the draft.

What it reads, per line of a .tex, .md or .txt file:
  test statistics   t(df) = x, F(df1, df2) = x, chi2(df) = x, z = x, r(df) = x, each with the
                    p value that follows it in the same passage (p = .xxx, p < .xxx, p > .xxx)
  estimates         b / B / beta / coefficient / estimate = x with SE = x, a 95% CI [lo, hi]
                    (90 and 99 too) and a p value, in any combination
  shares            k of N (x%), k/N (x%), x% (k of N), x% (n = k of N)

Statuses:
  consistent    the printed value is one the printed inputs can round to
  inconsistent  it is not. The run exits 1
  check         a hand check is needed, and the note says why: a p value that matches only
                the one-tailed reading, a p value off by one in its last printed place (as
                truncation gives), an interval not centred on its estimate, an interval
                whose width is not the normal-reference multiple of its SE, a p value that
                differs from estimate / SE under a normal reference. None of these is an
                error by itself (a ratio, a bootstrap interval and a small-sample t all
                produce them); the text has to say which case it is
  format        p = .000 (write p < .001)
  unpaired      a test statistic with no p value after it

Rounding is honoured on both sides: a statistic printed as 2.45 may be anything from 2.445
to 2.455, and a p printed as .017 anything from .0165 to .0175. A value is inconsistent only
when no pair of values inside those ranges agrees.

One more check runs on request, because it needs a fact the page may not state:
  --grim MEAN N [ITEMS]   can a mean of whole-number responses, printed as MEAN, come from
                          N respondents (times ITEMS items averaged per respondent)? It
                          prints the nearest attainable means on each side. Use it only for
                          an unweighted mean of integer data with the analytic N known.

Limits. p values are recomputed for t, F, chi-square, z and r only, from the printed df;
adjusted, exact, bootstrap and permutation p values are outside it, so mark their lines
`stats: ignore` and check them against the output that produced them. Statistics in tables
are read only where a row happens to be written in one of the forms above. A statistic and a
p value split across lines are not paired. The script narrows the hand check; it does not
replace it.

Usage:
  python check_stats.py <draft file or folder> [...] [--all] [--json report.json] [--quiet]
  python check_stats.py --grim 3.47 25
  python check_stats.py --grim 3.47 25 4
Exit 0 when nothing is inconsistent, 1 when something is, 2 on bad input.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

EXTS = {".tex", ".md", ".txt"}
NUM = r"-?(?:\d+\.\d+|\.\d+|\d+)"
Z_FOR_LEVEL = {"90": 1.6449, "95": 1.9600, "99": 2.5758}

# ---------------------------------------------------------------- distributions


def norm_sf(z: float) -> float:
    return 0.5 * math.erfc(z / math.sqrt(2.0))


def _beta_fraction(a: float, b: float, x: float, depth: int) -> float:
    """The continued fraction of DLMF 8.17.22, evaluated from its tail upward."""
    tail = 1.0
    for k in range(depth, 0, -1):
        m = k // 2
        if k % 2:
            coef = -(a + m) * (a + b + m) * x / ((a + k - 1) * (a + k))
        else:
            coef = m * (b - m) * x / ((a + k - 1) * (a + k))
        tail = 1.0 + coef / tail
    return 1.0 / tail


def betai(a: float, b: float, x: float) -> float:
    """Regularized incomplete beta function I_x(a, b)."""
    if x <= 0.0 or x >= 1.0:
        return 0.0 if x <= 0.0 else 1.0
    if x > (a + 1.0) / (a + b + 2.0):  # the fraction converges fast on the other side
        return 1.0 - betai(b, a, 1.0 - x)
    log_front = (math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
                 + a * math.log(x) + b * math.log1p(-x) - math.log(a))
    return math.exp(log_front) * _beta_fraction(a, b, x, 200 + int(8 * math.sqrt(max(a, b))))


def gammq(a: float, x: float) -> float:
    """Regularized upper incomplete gamma function Q(a, x)."""
    if x <= 0.0:
        return 1.0
    log_front = a * math.log(x) - x - math.lgamma(a)
    steps = 400 + int(12 * math.sqrt(max(a, x)))
    if x < a + 1.0:  # the series of DLMF 8.11.4, nested from its last term
        nest = 1.0
        for k in range(steps, 0, -1):
            nest = 1.0 + nest * x / (a + k)
        return 1.0 - math.exp(log_front) * nest / a
    tail = x + 2 * steps + 1.0 - a  # the continued fraction of DLMF 8.9.2 (even part), tail upward
    for k in range(steps, 0, -1):
        tail = x + 2 * k - 1.0 - a - k * (k - a) / tail
    return math.exp(log_front) / tail


def p_t(t: float, df: float) -> float:
    """Two-tailed p for a t statistic."""
    return betai(df / 2.0, 0.5, df / (df + t * t))


def p_f(f: float, d1: float, d2: float) -> float:
    return 1.0 if f <= 0 else betai(d2 / 2.0, d1 / 2.0, d2 / (d2 + d1 * f))


def p_chi2(x: float, df: float) -> float:
    return gammq(df / 2.0, x / 2.0)


def p_z(z: float) -> float:
    """Two-tailed p for a z statistic."""
    return 2.0 * norm_sf(abs(z))


# ---------------------------------------------------------------- reading the text

LATEX = [
    (r"\\chi\s*\^\s*\{?\s*2\s*\}?", "chi2"),
    (r"χ\s*(?:²|\^?\s*\{?2\}?)", "chi2"),
    (r"(?i)\bchi[- ]squared?\b", "chi2"),
    (r"\\beta\b|β", "beta"),
    (r"\\(?:textit|emph|mathit|mathrm|text|textbf)\s*\{([^{}]*)\}", r"\1"),
    (r"\\(?:leq|le)\b|≤", "<="),
    (r"\\(?:geq|ge)\b|≥", ">="),
    (r"\\lt\b", "<"),
    (r"\\gt\b", ">"),
    (r"\\[,;:! ]", " "),
    (r"\\%", "%"),
    (r"[−–]\s*(?=[\d.])", "-"),
    (r"[$*~]", " "),
    (r"\{,\}", ","),
]

STAT_RES = [
    ("t", re.compile(r"(?<![A-Za-z\\])t\s*\(\s*(\d+(?:\.\d+)?)\s*\)\s*=\s*(%s)" % NUM)),
    ("F", re.compile(r"(?<![A-Za-z\\])F\s*\(\s*(\d+(?:\.\d+)?)\s*,\s*(\d+(?:\.\d+)?)\s*\)\s*=\s*(%s)" % NUM)),
    ("chi2", re.compile(r"chi2\s*\(\s*(\d+)\s*(?:,\s*N\s*=\s*[\d,]+\s*)?\)\s*=\s*(%s)" % NUM)),
    ("z", re.compile(r"(?<![A-Za-z\\])z\s*=\s*(%s)" % NUM)),
    ("r", re.compile(r"(?<![A-Za-z\\])r\s*\(\s*(\d+)\s*\)\s*=\s*(%s)" % NUM)),
]
P_RE = re.compile(r"(?<![A-Za-z\\])p\s*(<=|>=|=|<|>)\s*(0?\.\d+|1(?:\.0+)?|0)(?!\d)")
EST_RE = re.compile(r"(?<![A-Za-z\\])(?:b|B|beta|coef(?:ficient)?|estimate)\s*=\s*(%s)" % NUM)
SE_RE = re.compile(r"(?<![A-Za-z\\])(?:SE|s\.e\.)\s*=\s*(%s)" % NUM)
CI_RE = re.compile(r"(90|95|99)\s*%%\s*CI\s*[=:]?\s*[\[(]\s*(%s)\s*,\s*(%s)\s*[\])]" % (NUM, NUM))
SHARE_RES = [
    re.compile(r"(?<![\d.,])(\d[\d,]*)\s*(?:of|out of|/)\s*(\d[\d,]*)\s*\(\s*(\d+(?:\.\d+)?)\s*%\s*\)"),
    re.compile(r"(?<![\d.,])(\d+(?:\.\d+)?)\s*%\s*\(\s*(?:n\s*=\s*)?(\d[\d,]*)\s*(?:of|out of|/)\s*(\d[\d,]*)\s*\)"),
]
WINDOW = 160


def normalise(line: str) -> str:
    for pat, rep in LATEX:
        line = re.sub(pat, rep, line)
    return line


def half_unit(s: str) -> float:
    """Half of the last printed decimal place: the rounding slack of a printed number."""
    s = s.lstrip("-")
    return 0.5 * 10 ** (-len(s.split(".")[1])) if "." in s else 0.5


def fmt_p(p: float) -> str:
    if p < 0.0001:
        return "< .0001"
    return ("%.4f" % p).lstrip("0") if p < 1 else "1.0000"


def p_agrees(op: str, shown: str, p_lo: float, p_hi: float) -> bool:
    """Can a p inside [p_lo, p_hi] be printed as `op shown`?"""
    x, h = float(shown), half_unit(shown)
    if op == "=":
        return p_lo <= x + h and p_hi >= x - h
    if op in ("<", "<="):
        return p_lo < x or (op == "<=" and p_lo <= x)
    return p_hi > x or (op == ">=" and p_hi >= x)


def row(path, n, kind, text, reported, recomputed, status, note=""):
    return {"file": str(path), "line": n, "kind": kind, "text": text.strip(), "reported": reported,
            "recomputed": recomputed, "status": status, "note": note}


def check_test(kind: str, m: re.Match, pm: re.Match | None, path, n) -> dict:
    shown = m.group(m.lastindex)
    val, h = abs(float(shown)), half_unit(shown)
    lo, hi = max(val - h, 0.0), val + h

    def two_tailed(v: float) -> float | None:
        if kind == "t":
            return p_t(v, float(m.group(1)))
        if kind == "F":
            return p_f(v, float(m.group(1)), float(m.group(2)))
        if kind == "chi2":
            return p_chi2(v, float(m.group(1)))
        if kind == "z":
            return p_z(v)
        if v >= 1.0:
            return None
        df = float(m.group(1))
        return p_t(v * math.sqrt(df / (1.0 - v * v)), df)

    text = m.group(0)
    p_mid = two_tailed(val)
    if p_mid is None or (kind in ("t", "F", "r") and float(m.group(1)) <= 0):
        return row(path, n, kind, text, shown, "", "check", "the statistic or its df is outside the range the test allows")
    if pm is None:
        return row(path, n, kind, text, "", "p = " + fmt_p(p_mid), "unpaired", "no p value follows the statistic in this passage")
    op, pshown = pm.group(1), pm.group(2)
    reported = "p %s %s" % (op, pshown)
    text = text + " ... " + pm.group(0)
    p_lo = two_tailed(min(hi, 0.999999) if kind == "r" else hi) or 0.0
    p_hi = two_tailed(lo) or 1.0
    recomputed = "p = " + fmt_p(p_mid)
    if op == "=" and float(pshown) == 0.0:
        return row(path, n, kind, text, reported, recomputed, "format", "write p < .001, never p = .000")
    if p_agrees(op, pshown, p_lo, p_hi):
        return row(path, n, kind, text, reported, recomputed, "consistent")
    if kind in ("t", "z", "r") and p_agrees(op, pshown, p_lo / 2.0, p_hi / 2.0):
        return row(path, n, kind, text, reported, recomputed + " two-tailed, " + fmt_p(p_mid / 2.0) + " one-tailed", "check",
                   "matches the one-tailed value only; the text must state the tail and why")
    unit = 2.0 * half_unit(pshown)
    if op == "=" and p_lo < float(pshown) + unit and p_hi >= float(pshown):
        return row(path, n, kind, text, reported, recomputed, "check",
                   "the recomputed value truncates to the printed one: off by one in the last printed place, as "
                   "cutting digits in place of rounding gives")
    note = "no rounding of the printed statistic gives the printed p"
    if op == "=" and float(pshown) > p_hi:
        note += "; it is larger than the unadjusted value, as a p corrected for multiple tests would be: if it is one, " \
                "the text must say so, and the line is marked `stats: ignore`"
    return row(path, n, kind, text, reported, recomputed, "inconsistent", note)


def check_estimate(seg: str, em: re.Match, path, n, has_test: bool) -> list[dict]:
    out = []
    est_s = em.group(1)
    est, he = float(est_s), half_unit(est_s)
    sm, cm, pm = SE_RE.search(seg), CI_RE.search(seg), P_RE.search(seg)
    if cm:
        lo_s, hi_s = cm.group(2), cm.group(3)
        lo, hi = float(lo_s), float(hi_s)
        slack = he + (half_unit(lo_s) + half_unit(hi_s)) / 2.0
        if not lo <= est <= hi:
            out.append(row(path, n, "estimate-ci", em.group(0) + " ... " + cm.group(0), est_s, "[%s, %s]" % (lo_s, hi_s),
                           "inconsistent", "the estimate lies outside its own interval"))
        elif abs((lo + hi) / 2.0 - est) > slack + 1e-12:
            out.append(row(path, n, "estimate-ci", em.group(0) + " ... " + cm.group(0), est_s, "midpoint %.4g" % ((lo + hi) / 2.0),
                           "check", "the interval is not centred on the estimate: expected for a ratio, a bootstrap or a "
                                    "transformed interval, an error otherwise"))
        else:
            out.append(row(path, n, "estimate-ci", em.group(0) + " ... " + cm.group(0), est_s, "midpoint %.4g" % ((lo + hi) / 2.0), "consistent"))
        if sm and float(sm.group(1)) > 0:
            se_s = sm.group(1)
            se, hs = float(se_s), half_unit(se_s)
            width_slack = (half_unit(lo_s) + half_unit(hi_s)) / 2.0
            half_width = (hi - lo) / 2.0
            m_lo = (half_width - width_slack) / (se + hs)
            m_hi = (half_width + width_slack) / max(se - hs, 1e-12)
            zc = Z_FOR_LEVEL[cm.group(1)]
            status = "consistent" if m_lo <= zc * 1.45 and m_hi >= zc else "check"
            note = "" if status == "consistent" else (
                "the half-width is %.2f SE; a %s%% interval is %.2f SE under a normal reference and wider with few "
                "degrees of freedom" % (half_width / se, cm.group(1), zc))
            out.append(row(path, n, "se-ci", sm.group(0) + " ... " + cm.group(0), "SE = " + se_s, "%.2f SE" % (half_width / se), status, note))
    if sm and pm and not has_test and float(sm.group(1)) > 0:
        se_s = sm.group(1)
        se, hs = float(se_s), half_unit(se_s)
        z_lo = max(abs(est) - he, 0.0) / (se + hs)
        z_hi = (abs(est) + he) / max(se - hs, 1e-12)
        p_mid = p_z(abs(est) / se)
        reported = "p %s %s" % (pm.group(1), pm.group(2))
        text = em.group(0) + " ... " + sm.group(0) + " ... " + pm.group(0)
        if pm.group(1) == "=" and float(pm.group(2)) == 0.0:
            out.append(row(path, n, "estimate-p", text, reported, "p = " + fmt_p(p_mid), "format", "write p < .001, never p = .000"))
        elif p_agrees(pm.group(1), pm.group(2), p_z(z_hi), p_z(z_lo)):
            out.append(row(path, n, "estimate-p", text, reported, "p = " + fmt_p(p_mid), "consistent"))
        else:
            out.append(row(path, n, "estimate-p", text, reported, "p = " + fmt_p(p_mid) + " (normal reference)", "check",
                           "estimate / SE gives a different p under a normal reference; with few degrees of freedom or a "
                           "corrected test the printed value can still be right, and the text should name the test"))
    return out


def check_shares(text: str, path, n) -> list[dict]:
    out = []
    for i, rx in enumerate(SHARE_RES):
        for m in rx.finditer(text):
            k_s, n_s, pct_s = (m.group(1), m.group(2), m.group(3)) if i == 0 else (m.group(2), m.group(3), m.group(1))
            k, total = int(k_s.replace(",", "")), int(n_s.replace(",", ""))
            if total == 0 or k > total:
                continue
            true = 100.0 * k / total
            ok = abs(true - float(pct_s)) <= half_unit(pct_s) + 1e-9
            out.append(row(path, n, "share", m.group(0), pct_s + "%", "%.2f%%" % true, "consistent" if ok else "inconsistent",
                           "" if ok else "%s of %s is %.2f%%" % (k_s, n_s, true)))
    return out


def scan_text(text: str, path) -> list[dict]:
    rows = []
    for n, raw in enumerate(text.splitlines(), 1):
        if "stats: ignore" in raw or raw.lstrip().startswith("%"):
            continue
        line = normalise(raw)
        stats = sorted(((m.start(), kind, m) for kind, rx in STAT_RES for m in rx.finditer(line)), key=lambda x: x[0])
        ests = [m for m in EST_RE.finditer(line)]
        starts = sorted([s for s, _, _ in stats] + [m.start() for m in ests])
        for start, kind, m in stats:
            nxt = min([s for s in starts if s > start] + [m.end() + WINDOW, len(line)])
            pm = P_RE.search(line, m.end(), nxt)
            rows.append(check_test(kind, m, pm, path, n))
        for em in ests:
            nxt = min([e.start() for e in ests if e.start() > em.start()] + [em.end() + WINDOW + 40, len(line)])
            seg = line[em.end():nxt]
            rows += check_estimate(seg, em, path, n, has_test=any(rx.search(seg) for _, rx in STAT_RES))
        rows += check_shares(line, path, n)
    return rows


# ---------------------------------------------------------------- GRIM


def grim(mean_s: str, n: int, items: int = 1) -> dict:
    """Is a mean of whole-number responses, printed as mean_s, attainable from n * items values?"""
    mean, h = float(mean_s), half_unit(mean_s)
    g = n * items
    k0 = int(math.floor(mean * g))
    below = max((k for k in (k0 - 1, k0, k0 + 1) if k / g <= mean + 1e-12), default=k0)
    above = min((k for k in (k0, k0 + 1, k0 + 2) if k / g >= mean - 1e-12), default=k0 + 1)
    reachable = any(abs(k / g - mean) <= h + 1e-12 for k in (below, above))
    decimals = len(mean_s.split(".")[1]) if "." in mean_s else 0
    return {"mean": mean_s, "n": n, "items": items, "reachable": reachable,
            "nearest_below": round(below / g, decimals + 3), "nearest_above": round(above / g, decimals + 3),
            "informative": g < 10 ** decimals}


# ---------------------------------------------------------------- command line


def collect(paths: list[str]) -> list[Path]:
    files = []
    for p in map(Path, paths):
        if p.is_dir():
            files += sorted(f for f in p.rglob("*") if f.suffix.lower() in EXTS)
        elif p.is_file():
            files.append(p)
        else:
            raise FileNotFoundError(str(p))
    return files


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--grim", nargs="+", metavar="VALUE", help="MEAN N [ITEMS]")
    ap.add_argument("--all", action="store_true", help="list consistent rows too")
    ap.add_argument("--json")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if a.grim:
        try:
            mean_s, n = a.grim[0], int(a.grim[1])
            items = int(a.grim[2]) if len(a.grim) > 2 else 1
            float(mean_s)
            if n <= 0 or items <= 0 or len(a.grim) > 3:
                raise ValueError
        except (ValueError, IndexError):
            print("--grim takes MEAN N [ITEMS], with N and ITEMS positive whole numbers", file=sys.stderr)
            return 2
        g = grim(mean_s, n, items)
        if a.json:
            Path(a.json).write_text(json.dumps(g, indent=1), encoding="utf-8")
        if not g["informative"]:
            print("GRIM is not informative here: with %d values every mean printed to this precision is attainable." % (n * items))
            return 0
        print("mean %s from %d values: %s (nearest attainable means %s and %s)" % (
            mean_s, n * items, "attainable" if g["reachable"] else "NOT attainable", g["nearest_below"], g["nearest_above"]))
        return 0 if g["reachable"] else 1
    if not a.paths:
        ap.print_usage(sys.stderr)
        return 2
    try:
        files = collect(a.paths)
    except FileNotFoundError as exc:
        print("not found: %s" % exc, file=sys.stderr)
        return 2
    rows = []
    for f in files:
        rows += scan_text(f.read_text(encoding="utf-8", errors="replace"), f)
    counts: dict[str, int] = {}
    for r in rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    if a.json:
        Path(a.json).write_text(json.dumps({"files": [str(f) for f in files], "counts": counts, "rows": rows},
                                           ensure_ascii=False, indent=1), encoding="utf-8")
    if not a.quiet:
        print("%d file(s), %d statistic(s) read: %s" % (
            len(files), len(rows), ", ".join("%s %d" % kv for kv in sorted(counts.items())) or "none found"))
        for r in rows:
            if a.all or r["status"] != "consistent":
                print("%s:%d  [%s] %s  %s | reported %s | recomputed %s%s" % (
                    r["file"], r["line"], r["status"], r["kind"], r["text"], r["reported"] or "-", r["recomputed"] or "-",
                    " | " + r["note"] if r["note"] else ""))
        if not rows:
            print("Nothing was read. That is not a clean result: statistics written in another form are not covered.")
    return 1 if counts.get("inconsistent") else 0


if __name__ == "__main__":
    sys.exit(main())
