"""Run 01 test X, hypothese v1.0 (SHA-256 fee4c8d3...). Eenmalig. Eerst de controlegroepen, dan de regel."""
import sys
import numpy as np
import pandas as pd
import data_load as dfx
import rsi_kde as fk

RUNS = 10000
SEED = 41
START = {"BTCUSDT": "2019-01-01", "XAUUSD": "2017-05-01", "US500": "2017-04-01", "EURGBP": "1999-01-01"}
P0 = ("2024-12-19", "2026-07-22 23:59")
rng = np.random.default_rng(SEED)


def cost_fn_for(name, spread):
    if name == "XAUUSD":
        return lambda en, xp, ei, xi: np.full(en.size, 0.40)
    if name == "BTCUSDT":
        return lambda en, xp, ei, xi: 0.0006 * (en + xp)
    if name == "EURGBP":
        return lambda en, xp, ei, xi: np.full(en.size, 0.00012)
    if name == "US500":
        return lambda en, xp, ei, xi: (spread[ei] + spread[xi]) / 2 * 0.01 + 2 * 0.25
    raise ValueError(name)


def wilson(k, n):
    if n == 0:
        return (np.nan, np.nan)
    z = 1.96
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return c - h, c + h


def pf(r):
    g = r[r > 0].sum()
    l = -r[r < 0].sum()
    return g / l if l > 0 else np.inf


def boot(r, B=10000, seed=5):
    g = np.random.default_rng(seed)
    idx = g.integers(0, r.size, (B, r.size))
    s = r[idx]
    means = s.mean(1)
    gs = np.where(s > 0, s, 0).sum(1)
    ls = -np.where(s < 0, s, 0).sum(1)
    pfs = np.where(ls > 0, gs / np.where(ls > 0, ls, 1), np.inf)
    return np.percentile(means, [2.5, 97.5]), np.percentile(pfs, [2.5, 97.5])


def stats(label, r, wins=None):
    n = r.size
    if n == 0:
        return f"{label}: 0 trades"
    k = int((r > 0).sum())
    lo, hi = wilson(k, n)
    (m_lo, m_hi), (p_lo, p_hi) = boot(r)
    eq = np.cumsum(r)
    dd = (eq - np.maximum.accumulate(np.r_[0, eq])[1:]).min()
    streak = mx = 0
    for v in r:
        streak = streak + 1 if v <= 0 else 0
        mx = max(mx, streak)
    return (f"{label}: {n} trades, winrate {100*k/n:.2f}% ({100*lo:.1f}-{100*hi:.1f}), netto {r.mean():+.3f} R "
            f"({m_lo:+.3f} tot {m_hi:+.3f}), PF {pf(r):.2f} ({p_lo:.2f}-{p_hi:.2f}), som {r.sum():+.1f} R, "
            f"langste verliesreeks {mx}, grootste daling {dd:.1f} R")


markets = {}
for name in ("BTCUSDT", "XAUUSD", "US500", "EURGBP"):
    d = dfx.load(name)
    d = d[d.time >= START[name]].reset_index(drop=True)
    o, h, l, c = (d[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    spread = d["spread"].to_numpy(float)
    S = fk.signals(o, h, l, c)
    idx, dirs, filt = S["idx_all"], S["dir_all"], S["filt"]
    cf = cost_fn_for(name, spread)
    res = {}
    for mode, act in (("A", 2.0), ("B", 2.0)):
        tm = 0 if mode == "A" else 1
        ex, en, xp, rk = fk.outcomes(o, h, l, c, S["atr"], idx, dirs, tm, act)
        valid = ex >= 0
        exs = np.where(valid, ex, 0)
        R = {}
        for cm in (0.0, 1.0, 2.0):
            R[cm] = np.where(valid, fk.r_values(dirs, en, xp, np.where(rk > 0, rk, 1), cf, cm, idx, exs), 0.0)
        res[mode] = (ex, valid, R)
    ex, valid, R = res["A"]
    taken = fk.take_sequential(idx, ex, valid & filt)
    taken_classic = fk.take_sequential(idx, ex, valid)
    first_ready = int(np.argmax(S["ready"]))
    markets[name] = dict(d=d, o=o, h=h, l=l, c=c, S=S, idx=idx, dirs=dirs, filt=filt, ex=ex, valid=valid, R=R, res=res,
                         taken=taken, taken_classic=taken_classic, first_ready=first_ready, cf=cf)
    print(f"{name}: {len(d)} bars vanaf {d.time.iloc[0]:%Y-%m-%d}, klaar na opwarming vanaf {d.time.iloc[first_ready]:%Y-%m-%d}, "
          f"klassieke signalen {idx.size}, door filter {int(filt.sum())} ({100*filt.mean():.1f}%), "
          f"trades regel {int(taken.sum())} (vervallen tijdens een trade {int((valid & filt).sum() - taken.sum())}), "
          f"trades klassiek {int(taken_classic.sum())}", flush=True)

# ---------------------------------------------------------------- controlegroepen eerst
print("\n=== CONTROLEGROEPEN (P1, alle markten samen, 10.000 runs) ===")
sumB = np.zeros(RUNS)
cntB = np.zeros(RUNS)
sumA = np.zeros(RUNS)
cntA = np.zeros(RUNS)
for j, (name, M) in enumerate(markets.items()):
    n_rule = int(M["taken"].sum())
    R1 = M["R"][1.0]
    pB = fk.calibrate_p(fk.sim_null, (M["idx"], M["ex"], R1, M["valid"]), n_rule, seed=11 + j)
    sB, cB = fk.sim_null(M["idx"], M["ex"], R1, M["valid"], pB, RUNS, 1000 + j)
    sumB += sB
    cntB += cB
    S = M["S"]
    bars = np.where(S["ready"])[0]
    one = np.ones(bars.size, np.int64)
    o, h, l, c = M["o"], M["h"], M["l"], M["c"]
    exL, enL, xpL, rkL = fk.outcomes(o, h, l, c, S["atr"], bars, one, 0, 2.0)
    exS, enS, xpS, rkS = fk.outcomes(o, h, l, c, S["atr"], bars, -one, 0, 2.0)
    vA = (exL >= 0) & (exS >= 0)
    RL = np.where(vA, fk.r_values(one, enL, xpL, np.where(rkL > 0, rkL, 1), M["cf"], 1.0, bars, np.where(exL >= 0, exL, 0)), 0.0)
    RS = np.where(vA, fk.r_values(-one, enS, xpS, np.where(rkS > 0, rkS, 1), M["cf"], 1.0, bars, np.where(exS >= 0, exS, 0)), 0.0)
    pA = fk.calibrate_p(fk.sim_null_a, (bars, exL, RL, exS, RS, vA), n_rule, seed=21 + j)
    sA, cA = fk.sim_null_a(bars, exL, RL, exS, RS, vA, pA, RUNS, 2000 + j)
    sumA += sA
    cntA += cA
    M["nullB_market"] = sB / np.maximum(cB, 1)
    M["nullA_market"] = sA / np.maximum(cA, 1)
    print(f"{name}: Null B p={pB:.4f}, gem. {cB.mean():.1f} trades, mediaan {np.median(M['nullB_market']):+.3f} R | "
          f"Null A p={pA:.6f}, gem. {cA.mean():.1f} trades, mediaan {np.median(M['nullA_market']):+.3f} R", flush=True)
mB = sumB / cntB
mA = sumA / cntA
print(f"Samen Null B: mediaan {np.median(mB):+.4f} R, 5e {np.percentile(mB,5):+.4f}, 95e {np.percentile(mB,95):+.4f}")
print(f"Samen Null A: mediaan {np.median(mA):+.4f} R, 5e {np.percentile(mA,5):+.4f}, 95e {np.percentile(mA,95):+.4f}")

# ---------------------------------------------------------------- de regel
print("\n=== REGEL P1 (beslissend) ===")
allR = np.concatenate([M["R"][1.0][M["taken"]] for M in markets.values()])
rule_mean = allR.mean()
print(stats("Alle markten samen", allR))
print(f"Percentiel Null B (beslissend C1): {fk.percentile(rule_mean, mB):.1f} "
      f"({int((mB >= rule_mean).sum())} van {RUNS} runs gelijk of hoger)")
print(f"Percentiel Null A (aanvullend C5): {fk.percentile(rule_mean, mA):.1f} "
      f"({int((mA >= rule_mean).sum())} van {RUNS} runs gelijk of hoger)")
for name, M in markets.items():
    r = M["R"][1.0][M["taken"]]
    print("  " + stats(name, r) + f" | pct Null B {fk.percentile(r.mean(), M['nullB_market']):.1f}, Null A {fk.percentile(r.mean(), M['nullA_market']):.1f}")

print("\n=== Long en short apart (P1) ===")
for sgn, lab in ((1, "long"), (-1, "short")):
    r = np.concatenate([M["R"][1.0][M["taken"] & (M["dirs"] == sgn)] for M in markets.values()])
    print(stats(lab, r))

print("\n=== Klassieke RSI zonder filter (P1, beschrijvend C6) ===")
allC = np.concatenate([M["R"][1.0][M["taken_classic"]] for M in markets.values()])
print(stats("Alle markten samen", allC))
for name, M in markets.items():
    print("  " + stats(name, M["R"][1.0][M["taken_classic"]]))

print("\n=== Gevoeligheid (P1, niet beslissend) ===")
for cm in (0.0, 2.0):
    r = np.concatenate([M["R"][cm][M["taken"]] for M in markets.values()])
    print(stats(f"kosten {cm:.0f}x", r))
rB = []
for M in markets.values():
    exB, vB, RB = M["res"]["B"]
    tB = fk.take_sequential(M["idx"], exB, vB & M["filt"])
    rB.append(RB[1.0][tB])
print(stats("K3-B (meelopen pas na 2x ATR winst)", np.concatenate(rB)))

# zonder de 5 beste dagen
rows = []
for name, M in markets.items():
    t = M["d"].time.to_numpy()[M["idx"][M["taken"]] + 1]
    rows.append(pd.DataFrame({"dag": pd.to_datetime(t).normalize(), "R": M["R"][1.0][M["taken"]]}))
df = pd.concat(rows)
perday = df.groupby("dag")["R"].sum().sort_values(ascending=False)
best5 = perday.index[:5]
rest = df[~df.dag.isin(best5)]["R"].to_numpy()
print(f"Zonder de 5 beste dagen: som {rest.sum():+.1f} R, PF {pf(rest):.2f}; 5 beste dagen samen {perday.iloc[:5].sum():+.1f} R "
      f"({', '.join(f'{d:%Y-%m-%d}' for d in best5)})")
df["jaar"] = df.dag.dt.year
print("Per jaar (som R, trades): " + ", ".join(f"{y} {g.R.sum():+.1f} ({len(g)})" for y, g in df.groupby("jaar")))

print("\n=== P0: claimperiode 19 dec 2024 tot 22 jul 2026 (reproductie, beschrijvend) ===")
for lab, key in (("KDE boven 50%", "taken"), ("klassiek", "taken_classic")):
    parts = []
    for name, M in markets.items():
        t = M["d"].time.to_numpy()[M["idx"] + 1]
        inP0 = (t >= np.datetime64(P0[0])) & (t <= np.datetime64(P0[1]))
        r = M["R"][1.0][M[key] & inP0]
        parts.append(r)
        print(f"  {lab} {name}: " + stats("", r))
    print(stats(f"{lab} samen", np.concatenate(parts)))
print("\nKlaar.")
