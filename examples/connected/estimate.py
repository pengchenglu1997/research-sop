"""One fixed synthetic exercise. Run from a working copy of the example."""
import csv
from math import sqrt
from statistics import NormalDist

with open("trial.csv", encoding="utf-8-sig") as source:
    rows = list(csv.DictReader(source))
assert [r["cue"] for r in rows] == ["hidden", "shown"]
n = [int(r["readers"]) for r in rows]
rates = [int(r["saves"]) / m for r,m in zip(rows, n)]
assert all(0 <= p <= 1 for p in rates)
delta = 100 * (rates[1] - rates[0])
width = NormalDist().inv_cdf(.975) * 100 * sqrt(sum(p*(1-p)/m for p,m in zip(rates,n)))
with open("result.md", "x", encoding="utf-8") as out:
    out.write("## Results\n\n")
    out.write(f"In the display arm {rows[1]['saves']} of {n[1]} ({rates[1]:.1%}) readers saved the book. "
              f"In the hidden arm {rows[0]['saves']} of {n[0]} ({rates[0]:.1%}) did so. ")
    out.write(f"In the synthetic trial, the estimated increase was {delta:.1f} percentage points "
              f"(approximate 95% interval, {delta-width:.1f} to {delta+width:.1f}).\n")
