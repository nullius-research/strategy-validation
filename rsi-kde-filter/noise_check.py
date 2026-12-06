"""Ruiscontrole test X (hypothese v1.0, sectie 8): 24 nepmarkten van 30-minutenbars zonder geheugen, 60 stappen per bar.
Null B en Null A moeten gemiddeld tussen percentiel 35 en 65 liggen, hooguit 3 van 24 boven 95."""
import math
import sys
import numpy as np
import rsi_kde as fk

SETS = int(sys.argv[1]) if len(sys.argv) > 1 else 24
NBARS = int(sys.argv[2]) if len(sys.argv) > 2 else 60000
RUNS = 2000
COST_PCT_RT = 0.0002  # 2 bp round trip op nepdata


def fake(n, seed, vol=0.003, sub=60):
    g = np.random.default_rng(seed)
    steps = g.normal(0, vol / math.sqrt(sub), (n, sub))
    path = 100 * np.exp(np.cumsum(steps.ravel())).reshape(n, sub)
    o = np.r_[100.0, path[:-1, -1]]
    h = np.maximum(path.max(1), o)
    l = np.minimum(path.min(1), o)
    return o, h, l, path[:, -1]


rows = []
for sset in range(SETS):
    o, h, l, c = fake(NBARS, 1000 + sset)
    S = fk.signals(o, h, l, c)
    idx, dirs, filt = S["idx_all"], S["dir_all"], S["filt"]
    ex, en, xp, rk = fk.outcomes(o, h, l, c, S["atr"], idx, dirs, 0, 2.0)
    valid = ex >= 0
    R = np.where(valid, dirs * (xp - en) / np.where(rk > 0, rk, 1) - COST_PCT_RT / 2 * (en + xp) / np.where(rk > 0, rk, 1), 0.0)
    taken = fk.take_sequential(idx, ex, valid & filt)
    n_rule = int(taken.sum())
    m_rule = R[taken].mean() if n_rule else np.nan
    # Null B
    pB = fk.calibrate_p(fk.sim_null, (idx, ex, R, valid), n_rule, seed=7)
    sB, cB = fk.sim_null(idx, ex, R, valid, pB, RUNS, 100 + sset)
    mB = sB / np.maximum(cB, 1)
    pctB = fk.percentile(m_rule, mB)
    # Null A: alle klare bars, beide richtingen
    bars = np.where(S["ready"])[0]
    one = np.ones(bars.size, np.int64)
    exL, enL, xpL, rkL = fk.outcomes(o, h, l, c, S["atr"], bars, one, 0, 2.0)
    exS, enS, xpS, rkS = fk.outcomes(o, h, l, c, S["atr"], bars, -one, 0, 2.0)
    vA = (exL >= 0) & (exS >= 0)
    RL = np.where(vA, (xpL - enL) / np.where(rkL > 0, rkL, 1) - COST_PCT_RT / 2 * (enL + xpL) / np.where(rkL > 0, rkL, 1), 0.0)
    RS = np.where(vA, (enS - xpS) / np.where(rkS > 0, rkS, 1) - COST_PCT_RT / 2 * (enS + xpS) / np.where(rkS > 0, rkS, 1), 0.0)
    pA = fk.calibrate_p(fk.sim_null_a, (bars, exL, RL, exS, RS, vA), n_rule, seed=8)
    sA, cA = fk.sim_null_a(bars, exL, RL, exS, RS, vA, pA, RUNS, 200 + sset)
    mA = sA / np.maximum(cA, 1)
    pctA = fk.percentile(m_rule, mA)
    ready = S["ready"]
    lpr = S["lowP"][ready]
    rows.append((sset, idx.size, int(filt.sum()), n_rule, m_rule, pctB, pctA, np.nanmin(lpr), np.nanmax(lpr)))
    print(f"set {sset:2d}: klassiek {idx.size:4d}, door filter {int(filt.sum()):4d} ({100*filt.mean():.0f}%), trades {n_rule:4d}, "
          f"R {m_rule:+.3f}, Null B pct {pctB:5.1f} (gem. {cB.mean():.0f} trades), Null A pct {pctA:5.1f}, "
          f"lowP na opwarming {np.nanmin(lpr):.2f}-{np.nanmax(lpr):.2f}", flush=True)

a = np.array([r[5] for r in rows])
b = np.array([r[6] for r in rows])
f = np.array([r[2] / r[1] for r in rows])
print(f"\nNull B: gemiddeld percentiel {a.mean():.1f}, boven 95: {int((a > 95).sum())} van {len(a)}")
print(f"Null A: gemiddeld percentiel {b.mean():.1f}, boven 95: {int((b > 95).sum())} van {len(b)}")
print(f"Aandeel signalen door het filter op ruis: gemiddeld {100*f.mean():.0f}% (min {100*f.min():.0f}, max {100*f.max():.0f})")
okB = 35 <= a.mean() <= 65 and (a > 95).sum() <= 3
okA = 35 <= b.mean() <= 65 and (b > 95).sum() <= 3
print("RUISCONTROLE", "Null B GESLAAGD" if okB else "Null B GEZAKT", "|", "Null A GESLAAGD" if okA else "Null A GEZAKT")
