"""make_data32.py · Null Test 32 (test Y, Nasdaq 100 5-minute breakout).
All numbers for video and article, with asserts against results/run01_USTEC.txt. Writes data32.json.
Usage: python make_data32.py <USTEC_M1.csv>"""
import json
import sys

import numpy as np
import pandas as pd

import nasdaq_5min_breakout as Y

m1 = Y.load_mt5(sys.argv[1])
P, B, F = Y.build(m1)
TA = Y.outcome_table(P, F, "atr", True)
TN = Y.outcome_table(P, F, "atr", False)
L, S, inside, _ = Y.signals(F, "full")
Lb, Sb, ib, _ = Y.signals(F, "noband")
R = Y.net_r(TA, 1.0)
R0 = TA["g"] / TA["risk"]                      # no costs
date = P["date"]
win_sl = slice(Y.WIN_A[0], Y.WIN_A[1] + 1)


def hist(v, lo_, hi_, k=40):
    h, e = np.histogram(np.clip(v, lo_, hi_), bins=np.linspace(lo_, hi_, k + 1))
    return {"hist": h.tolist(), "edges": [round(z, 4) for z in e.tolist()]}


def period(a, b, lo_e, hi_e, nb=True):
    mask = np.asarray((date >= pd.Timestamp(a)) & (date <= pd.Timestamp(b))) & F["band_ok"]
    tr = Y.sequence(F, TA, L, S, inside, Y.WIN_A, True, mask)
    d, i, s = tr[:, 0], tr[:, 1], tr[:, 2]
    r = R[d, i, s]
    n, w = len(r), int((r > 0).sum())
    wl, wh = Y.wilson(w, n)
    ci_m, ci_pf = Y.boot_days(r, d, 10000, 7)
    na = Y.null_a(np.stack([R[d, i, 0], R[d, i, 1]], 1), 10000, Y.SEED_A)
    nbv = Y.null_b(R[mask][:, win_sl, :], n, 10000, Y.SEED_B)
    yrs = date[d].year.values
    years = [{"y": int(y), "n": int((yrs == y).sum()), "sumR": round(float(r[yrs == y].sum()), 1),
              "pf": round(float(Y.pf(r[yrs == y])), 2)} for y in np.unique(yrs)]
    top = np.sort(r)[::-1][:int(np.ceil(0.05 * n))].sum()
    g0 = R0[d, i, s]
    rs = TA["r"][d, i, s]
    tn = Y.sequence(F, TN, L, S, inside, Y.WIN_A, True, mask)
    rn = Y.net_r(TN, 1.0)[tn[:, 0], tn[:, 1], tn[:, 2]]
    tb = Y.sequence(F, TA, Lb, Sb, ib, Y.WIN_A, True, mask)
    rb = R[tb[:, 0], tb[:, 1], tb[:, 2]]
    out = {"from": str(date[mask][0].date()), "to": str(date[mask][-1].date()), "days": int(mask.sum()),
           "n": n, "wins": w, "win": round(w / n * 100, 1), "winLo": round(wl * 100, 1), "winHi": round(wh * 100, 1),
           "meanR": round(float(r.mean()), 3), "meanLo": round(float(ci_m[0]), 3), "meanHi": round(float(ci_m[1]), 3),
           "sumR": round(float(r.sum()), 1), "pf": round(float(Y.pf(r)), 2), "pfLo": round(float(ci_pf[0]), 2),
           "pfHi": round(float(ci_pf[1]), 2), "medR": round(float(np.median(r)), 2),
           "avgWin": round(float(r[r > 0].mean()), 2), "avgLoss": round(float(r[r < 0].mean()), 2),
           "grossMean": round(float(g0.mean()), 3), "medStop": round(float(np.median(TA["risk"][d, i, s])), 1),
           "medCostR": round(float(np.median((TA["s"][d, i, s] + 2.0) / TA["risk"][d, i, s])), 3),
           "slip2Mean": round(float(((TA["g"] - TA["s"] - 4.0) / TA["risk"])[d, i, s].mean()), 3),
           "stopPct": round(float((rs == 0).mean() * 100), 1), "trailPct": round(float((rs == 1).mean() * 100), 1),
           "timePct": round(float((rs == 2).mean() * 100), 1),
           "noTop5": round(float(r.sum() - top), 1), "years": years,
           "claimCost": {"sumR": round(float(((TA["g"] - 0.75) / TA["risk"])[d, i, s].sum()), 1),
                         "pf": round(float(Y.pf(((TA["g"] - 0.75) / TA["risk"])[d, i, s])), 2)},
           "noTrail": {"n": len(rn), "sumR": round(float(rn.sum()), 1), "pf": round(float(Y.pf(rn)), 2)},
           "noBand": {"n": len(rb), "sumR": round(float(rb.sum()), 1), "pf": round(float(Y.pf(rb)), 2)},
           "nullA": {"runs": 10000, "mean": round(float(na.mean()), 3), "pct": round(Y.pct(r.mean(), na), 1),
                     "better": int((na >= r.mean()).sum()), "sumMedian": round(float(np.median(na) * n), 1),
                     "sumMax": round(float(na.max() * n), 1), "p95": round(float(np.percentile(na, 95)), 3),
                     **hist(na, lo_e, hi_e)},
           "nullB": {"runs": 10000, "mean": round(float(nbv.mean()), 3), "pct": round(Y.pct(r.mean(), nbv), 1),
                     "better": int((nbv >= r.mean()).sum()), "p95": round(float(np.percentile(nbv, 95)), 3),
                     **hist(nbv, lo_e, hi_e)}}
    return out, tr, r


p1, tr1, r1 = period("2017-01-01", "2019-12-31", -0.40, 0.20)
p2, tr2, r2 = period("2020-01-02", "2026-11-27", -0.20, 0.25)

# asserts against results/run01_USTEC.txt
assert (p1["n"], p1["sumR"], p1["pf"], p1["win"]) == (402, 26.1, 1.11, 36.6), p1
assert (p1["meanLo"], p1["meanHi"], p1["pfLo"], p1["pfHi"]) == (-0.094, 0.242, 0.85, 1.45), p1
assert (p1["nullA"]["mean"], p1["nullB"]["mean"]) == (-0.148, -0.231), p1
assert p1["nullA"]["pct"] >= 99.95 and p1["nullB"]["pct"] >= 99.95
assert [(y["y"], y["sumR"]) for y in p1["years"]] == [(2017, -0.7), (2018, 19.0), (2019, 7.8)]
assert (p1["noTop5"], p1["noTrail"]["sumR"], p1["noBand"]["sumR"]) == (-78.0, 69.6, -98.2)
assert (p2["n"], p2["sumR"], p2["pf"], p2["win"]) == (1064, 150.7, 1.28, 38.7), p2
assert (p2["meanLo"], p2["meanHi"], p2["pfLo"], p2["pfHi"]) == (0.052, 0.238, 1.10, 1.48), p2
assert (p2["nullA"]["sumMedian"], p2["nullA"]["sumMax"]) == (12.0, 168.4), p2
assert all(y["sumR"] > 0 for y in p2["years"])
assert (p2["noTop5"], p2["noTrail"]["sumR"], p2["noBand"]["sumR"]) == (-106.2, 214.0, 138.7)
assert (p2["claimCost"]["sumR"], p2["claimCost"]["pf"]) == (203.3, 1.39), p2["claimCost"]   # K7 C: 0.25 slip + 0.125 commission per side, no spread

out = {
    "claim": {"trades": 1020, "sumR": 197, "pf": 1.40, "meanR": round(197 / 1020, 3), "years": "every year positive",
              "period": "Jan 2020 to 27 Nov 2026", "coinMedian": 60, "coinBest": 131, "coinRuns": 100,
              "viewer": {"trades": 940, "sumR": 154.28, "pf": 1.329, "win": 39.0, "oos2026": 32.96},
              "configs": 3750},
    "p1": p1, "p2": p2,
    "mt5": {"from": "2018-01-02", "to": "2025-12-31", "n": 1217, "sumR": 143.4, "pf": 1.222,
            "py_n": 1216, "py_sumR": 142.6, "py_pf": 1.221, "same": 1214},
    "us500": {"p1": {"n": 356, "pf": 0.78, "meanR": -0.148, "pctA": 71.2, "pctB": 94.5},
              "p2": {"n": 1045, "pf": 1.21, "meanR": 0.115, "pctA": 99.5, "pctB": 100.0}},
    "testR": {"p1pts": 4.85, "pre2020pts": 1.73},
}
# mosaic: P1 trades in date order, won (net R > 0) or not
order = np.lexsort((tr1[:, 1], tr1[:, 0]))
out["mosaicP1"] = [int(v > 0) for v in r1[order]]

# example day: the last trade of the decisive period P1, chosen by date
d, i, s = (int(v) for v in tr1[order][-1])
G = P["G"]
side = 1 if s == 0 else -1
e = Y.bnd(i) - Y.RTH0
x = int(TA["x"][d, i, s])
bars5 = []
for b in range(77):                                         # bars 9:30 .. 15:50 (end 9:35 .. 15:55)
    sl = slice(b * 5, b * 5 + 5)
    o, h, l, c = G["o"][d, sl], G["h"][d, sl], G["l"][d, sl], G["c"][d, sl]
    fin = np.isfinite(o)
    bars5.append([round(float(o[fin][0]), 2), round(float(np.nanmax(h)), 2), round(float(np.nanmin(l)), 2),
                  round(float(c[fin][-1]), 2)])
stops = []
risk = float(TA["risk"][d, i, s])
entry = float(G["o"][d, e] + (G["spf"][d, e] if side > 0 else 0.0))
stop = entry - side * risk
ext = float(G["o"][d, e])
for j in range(e, x + 1):
    m = Y.RTH0 + j
    if j > e and (m - 575) % 5 == 0:
        a = F["atrT"][d, (m - 575) // 5]
        stop = max(stop, ext - 3.5 * a) if side > 0 else min(stop, ext + 3.5 * a)
    stops.append(round(stop, 2))
    if np.isfinite(G["o"][d, j]):
        ext = max(ext, G["h"][d, j]) if side > 0 else min(ext, G["l"][d, j])
out["example"] = {"date": str(date[d].date()), "side": side, "entryMin": int(e), "exitMin": x,
                  "entry": round(entry, 2), "risk": round(risk, 2), "stop0": round(entry - side * risk, 2),
                  "stops": stops, "why": ["stop", "trail", "15:55"][int(TA["r"][d, i, s])],
                  "netR": round(float(R[d, i, s]), 2), "bars5": bars5,
                  "ema": [round(float(v), 2) for v in F["ema"][d, :77]],
                  "up": [round(float(v), 2) if np.isfinite(v) else None for v in F["up"][d, :77]],
                  "dn": [round(float(v), 2) if np.isfinite(v) else None for v in F["dn"][d, :77]],
                  "hh": [round(float(v), 2) for v in F["hh"][d, :77]], "ll": [round(float(v), 2) for v in F["ll"][d, :77]],
                  "er": round(float(F["er"][d, i]), 3), "signalBar": int(i)}
# Equity line for the cover: cumulative net R per trade (my costs), from run 01's trade list.
import pandas as pd
T = pd.read_csv("results/trades_USTEC.csv")
assert len(T) == p1["n"] + p2["n"] and round(T[T.period == "P1"].net_r.sum(), 1) == p1["sumR"] and round(T[T.period == "P2"].net_r.sum(), 1) == p2["sumR"]
dt = pd.to_datetime(T.date); t0, t1 = pd.Timestamp("2017-01-01"), pd.Timestamp("2027-01-01")
xs = ((dt - t0) / (t1 - t0)).round(4).tolist(); cum = T.net_r.cumsum().round(1).tolist()
out["equity"] = [[xs[k], cum[k]] for k in range(0, len(T), 2)] + [[xs[-1], cum[-1]]]
out["equity2020"] = round(float(T[T.period == "P1"].net_r.sum()), 1)
json.dump(out, open("data32.json", "w"), indent=1)
print({k: (v if not isinstance(v, dict) else {kk: vv for kk, vv in v.items() if kk not in ("hist", "edges", "years", "nullA", "nullB")})
       for k, v in out.items() if k not in ("mosaicP1", "example")})
print("example", {k: v for k, v in out["example"].items() if k not in ("bars5", "ema", "up", "dn", "hh", "ll", "stops")})
