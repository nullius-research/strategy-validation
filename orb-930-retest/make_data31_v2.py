"""make_data31_v2.py · Null Test 31 (test R2, main measurement v2.0, with v1.1 alongside).
All numbers for video and article, with asserts against run01_v2_*.txt and run01_US500.txt. Writes data31.json.
Usage: python make_data31_v2.py <US500_M1.csv>"""
import json
import sys

import numpy as np
import pandas as pd

import orb_930_retest_v2 as V

P = V.prepare(V.load_mt5(sys.argv[1]))
T, f = V.find_trades(P, 0.25)
assert len(T) == 600
x = T["net_r"].values
n, w = len(x), int((x > 0).sum())
lo, hi = V.wilson(w, n)
mlo, mhi = V.boot(x, np.mean, 10000, 5)
plo, phi = V.boot(x, V.pf, 2000, 6)
A, B = V.null_tables(P, T, 0.25)
na = V.null_a_runs(A, 10000, V.SEED_A)
nb = V.null_b_runs(B, 10000, V.SEED_B)
pa, pb = V.pct(x.mean(), na), V.pct(x.mean(), nb)
assert (w, round(w / n * 100, 2), round(lo * 100, 2), round(hi * 100, 2)) == (120, 20.00, 16.99, 23.39)
assert (round(x.mean(), 3), round(mlo, 3), round(mhi, 3)) == (-3.315, -5.380, -0.676)
assert (round(V.pf(x), 3), round(plo, 3), round(phi, 3)) == (0.327, 0.093, 0.823)
assert (round(pa, 1), round(pb, 1), round(na.mean(), 3), round(nb.mean(), 3)) == (68.8, 83.0, -3.526, -3.926)
g = T["gross_r"].values
assert (round(g.mean(), 3), round(V.pf(g), 3)) == (1.499, 2.775)
# descriptive, after the run: Null A without costs (same entries and distances, coin-flip direction)
Ag = np.zeros_like(A)
for i, t in enumerate(T.itertuples()):
    for s_i, side in enumerate((1, -1)):
        stop = t.entry - side * t.risk; tgt = t.entry + side * t.tgtR * t.risk
        ex, _, _ = V.walk(P["G"]["o"][t.k], P["G"]["h"][t.k], P["G"]["l"][t.k], P["G"]["c"][t.k], t.je, side, t.entry, stop, tgt)
        Ag[i, s_i] = side * (ex - t.entry) / t.risk
assert np.allclose(Ag[np.arange(n), (T.side.values < 0).astype(int)], g)
rng = np.random.default_rng(V.SEED_A)
pfs = []
for _ in range(2000):
    pick = rng.integers(0, 2, n)
    pfs.append(V.pf(Ag[np.arange(n), pick]))
pfs = np.array(pfs)


def hist(v, lo_, hi_, k=40):
    h, e = np.histogram(np.clip(v, lo_, hi_), bins=np.linspace(lo_, hi_, k + 1))
    return {"hist": h.tolist(), "edges": [round(z, 4) for z in e.tolist()]}


lo_e, hi_e = -6.5, -0.5
assert lo_e < x.mean() < hi_e
p1 = T[(T.date >= "2020-01-02") & (T.date <= "2024-12-13")]
x1 = p1.net_r.values
assert (len(x1), round((x1 > 0).mean() * 100, 2), round(V.pf(x1), 3)) == (332, 21.39, 0.247)
out = {
    "claim": {"trades": 1306, "wins": 773, "losses": 533, "win": 59.2, "pf": 4.15},
    "v2": {"from": "2017-01-02", "to": str(T.date.max().date()), "days": int(len(P["days"])), "n": n, "wins": w,
           "win": round(w / n * 100, 1), "winLo": round(lo * 100, 1), "winHi": round(hi * 100, 1),
           "meanR": round(x.mean(), 2), "meanLo": round(mlo, 2), "meanHi": round(mhi, 2),
           "pf": round(V.pf(x), 2), "pfLo": round(plo, 2), "pfHi": round(phi, 2),
           "grossR": round(g.mean(), 2), "grossPf": round(V.pf(g), 2), "grossWin": round((g > 0).mean() * 100, 1),
           "medStop": round(float(T.risk.median()), 2), "medCostR": round(float(((T.spread + 0.5) / T.risk).median()), 2),
           "medTgtR": round(float(T.tgtR.median()), 2), "lodPct": round(T.lod.mean() * 100, 1),
           "stopPct": round((T.why == "stop").mean() * 100, 1), "targetPct": round((T.why == "target").mean() * 100, 1),
           "funnel": f},
    "nullA": {"runs": 10000, "mean": round(na.mean(), 2), "pct": round(pa, 1), "better": int((na >= x.mean()).sum()),
              **hist(na, lo_e, hi_e)},
    "nullB": {"runs": 10000, "mean": round(nb.mean(), 2), "pct": round(pb, 1), "better": int((nb >= x.mean()).sum()),
              **hist(nb, lo_e, hi_e)},
    "nullAgross": {"runs": 2000, "pfMedian": round(float(np.median(pfs)), 2), "pfP5": round(float(np.percentile(pfs, 5)), 2),
                   "pfP95": round(float(np.percentile(pfs, 95)), 2), "pctRule": round(V.pct(V.pf(g), pfs), 1)},
    "p1v2": {"n": len(x1), "win": round((x1 > 0).mean() * 100, 1), "pf": round(V.pf(x1), 2),
             "grossPf": round(V.pf(p1.gross_r.values), 2), "pctA": 32.6, "pctB": 23.4},
    "v1": {"n": 462, "win": 29.2, "pf": 0.45, "grossPf": 0.85, "pctA": 1.7, "pctB": 7.8, "sameBar": 48.9},
    "ustec": {"n": 542, "win": 23.4, "pf": 0.49, "pctA": 24.1, "pctB": 85.5},
    "k1c": {"n": 171, "win": 18.7, "pf": 0.64, "grossPf": 4.15, "pctA": 86.9, "pctB": 91.6},
}
yrs = []
for y, q in T.groupby("yr"):
    xv = q.net_r.values
    yrs.append({"y": int(y), "n": len(xv), "win": round((xv > 0).mean() * 100, 1), "pf": round(V.pf(xv), 2)})
out["years"] = yrs
# example: the last trade of the decisive period, chosen by date
ex = T.iloc[-1]
k = int(ex.k); G = P["G"]
lastbar = min(int(ex.jx) + 8, V.EXIT_COL)
out["example"] = {"date": str(ex.date.date()), "side": int(ex.side), "rh": float(ex.rh), "rl": float(ex.rl),
                  "brk": int(ex.brk), "sig": int(ex.sig), "je": int(ex.je), "entry": float(ex.entry),
                  "stop": round(float(ex.stop), 2), "target": round(float(ex.target), 2), "tgtR": round(float(ex.tgtR), 2),
                  "lod": bool(ex.lod), "exit": round(float(ex.exit), 2), "jx": int(ex.jx), "why": ex.why,
                  "netR": round(float(ex.net_r), 2), "grossR": round(float(ex.gross_r), 2), "spread": float(ex.spread),
                  "bars": [[round(float(G[c][k, j]), 2) for c in ("o", "h", "l", "c")] for j in range(0, lastbar + 1)]}
json.dump(out, open("data31.json", "w"), indent=1)
print(json.dumps({k_: v for k_, v in out.items() if k_ not in ("example", "nullA", "nullB")})[:1800])
print("example", {k_: v for k_, v in out["example"].items() if k_ != "bars"})
