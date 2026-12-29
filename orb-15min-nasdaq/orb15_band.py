#!/usr/bin/env python3
"""
orb15_band.py, Nullius Research
Measurement script for test AE: 15-minute opening range breakout with a noise band, Nasdaq 100.
Hypothesis version 1.1, 29 Dec 2026 (K1 C, K2 A, K3 A, K4 A; v1.1: the drawdown control is scaled to equal trade size).

    python orb15_band.py --selftest
    python orb15_band.py --noise [--sets 200]
    python orb15_band.py --datacheck FILE
    python orb15_band.py --signals FILE --out DIR     (dates, times, directions only, no results)
    python orb15_band.py --real FILE --out DIR

Input: MT5 M1 export, bid prices, server time = New York + 7 hours.
Nothing here changes after the first run on real data.
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd
from numba import njit

POINT = 0.01
S0, N = 16 * 60 + 30, 390        # 9:30 New York in server time; minutes 9:30 to 15:59
LOOK, NSLOT = 14, 26
TARGET_R, MIN_TGT = 1.75, 10.0
FIRST_SLOT, LAST_SLOT = 1, 21    # signal bars closing 10:00 to 15:00
OUT = 385                        # 15:55
SLIP = 1.0
HALTS = ["2020-03-09", "2020-03-12", "2020-03-16"]
PERIODS = [("P1", "2017-04-04", "2019-05-29"), ("P2", "2019-05-30", "2026-11-27")]
C_WR, C_PF, C_AVG = 54.1, 1.24, 10.48
W_WR, W_PF, W_AVG = 10.0, 0.40, 15.0
MIN_TRADES, NRUNS = 100, 10000
SEED_A, SEED_B, SEED_BOOT = 41, 42, 43
STOP, TARGET, TIME = 1, 2, 3


def load_mt5(path):
    with open(path, encoding="utf-8-sig") as f:
        head = f.readline()
    sep = "\t" if "\t" in head else ","
    d = pd.read_csv(path, sep=sep)
    d.columns = [c.strip().strip("<>").lower() for c in d.columns]
    raw = d["date"].astype(str) + " " + d["time"].astype(str)
    ts = pd.to_datetime(raw, format="%Y.%m.%d %H:%M:%S")
    d = d[["open", "high", "low", "close", "spread"]].astype(float)
    d.index = pd.DatetimeIndex(ts)
    return d[~d.index.duplicated()].sort_index()


def build(m1):
    minute = (m1.index.hour * 60 + m1.index.minute).values - S0
    m = m1[(minute >= 0) & (minute < N)]
    pos = m.index.hour.values * 60 + m.index.minute.values - S0
    day = m.index.normalize()
    days = day.unique()
    di = days.get_indexer(day)
    A = {}
    for k, col in (("o", "open"), ("h", "high"), ("l", "low"), ("c", "close"), ("sp", "spread")):
        a = np.full((len(days), N), np.nan)
        a[di, pos] = m[col].values
        A[k] = a
    A["sp"] = A["sp"] * POINT
    have = ~np.isnan(A["c"])
    last = pd.DataFrame(A["c"]).ffill(axis=1).values[:, -1]
    prev_close = np.r_[np.nan, last[:-1]]                       # includes short sessions
    slots = have.reshape(len(days), NSLOT, 15).any(2).all(1)
    valid = (have.sum(1) >= 0.9 * N) & slots & have[:, 0]
    empty = np.isnan(A["sp"]) | (A["sp"] <= 0)
    A["empty_share"] = pd.Series((empty & have).sum(1) / np.maximum(have.sum(1), 1), index=days)
    for y in np.unique(days.year):                             # empty spread: median of the year
        r = days.year == y
        good = A["sp"][r][~empty[r]]
        block = A["sp"][r]
        block[empty[r]] = np.median(good) if len(good) else 0.0
        A["sp"][r] = block
    c = pd.DataFrame(A["c"]).ffill(axis=1).values
    for k in ("o", "h", "l"):
        A[k] = np.where(have, A[k], c)
    A["c"] = c
    out = {k: A[k][valid] for k in ("o", "h", "l", "c", "sp")}
    out["days"], out["pc"] = days[valid], prev_close[valid]
    out["all_days"], out["empty_share"] = days, A["empty_share"][valid]
    return out


def bands(A):
    """Average absolute move per 15-minute slot over the previous 14 valid sessions (5.3)."""
    qc = A["c"][:, 14::15]
    mv = np.abs(qc / A["o"][:, [0]] - 1)
    sg = pd.DataFrame(mv).rolling(LOOK).mean().shift(1).values
    o, p = A["o"][:, [0]], A["pc"][:, None]
    return np.maximum(o, p) * (1 + sg), np.minimum(o, p) * (1 - sg)


@njit(cache=True)
def walk(o, h, l, sp, t0, d, E, stop, tgt):
    """Minute path from the entry minute. Longs exit on bid, shorts on ask. Returns (price, minute, kind)."""
    for t in range(t0, OUT):
        s = 0.0 if d == 1 else sp[t]
        if d == 1:
            if o[t] <= stop:
                return o[t], t, STOP
            if l[t] <= stop:
                return stop, t, STOP
            if h[t] >= tgt:
                return tgt, t, TARGET
        else:
            if o[t] + s >= stop:
                return o[t] + s, t, STOP
            if h[t] + s >= stop:
                return stop, t, STOP
            if l[t] + s <= tgt:
                return tgt, t, TARGET
    return o[OUT] + (0.0 if d == 1 else sp[OUT]), OUT, TIME


@njit(cache=True)
def trade(o, h, l, sp, te, d, D):
    E = o[te] + (sp[te] if d == 1 else 0.0)
    x, t, kind = walk(o, h, l, sp, te, d, E, E - d * D, E + d * TARGET_R * D)
    return E, x, t, kind


@njit(cache=True)
def rule(o, h, l, c, sp, ub, lb, skip, use_band):
    out = []
    for i in range(o.shape[0]):
        if skip[i] or np.isnan(ub[i, 1]):                      # same days with and without the band
            continue
        H, L = h[i, :15].max(), l[i, :15].min()
        if H <= L:
            continue
        done_l = done_s = False
        busy = -1
        for k in range(FIRST_SLOT, LAST_SLOT + 1):
            q = 15 * k + 14
            if busy > q:
                continue
            px = c[i, q]
            d = 1 if px > H else (-1 if px < L else 0)
            if d == 0 or (d == 1 and done_l) or (d == -1 and done_s):
                continue
            if use_band and not (px > ub[i, k] if d == 1 else px < lb[i, k]):
                continue
            stop = L if d == 1 else H
            if TARGET_R * abs(px - stop) < MIN_TGT:
                continue
            te = q + 1
            E = o[i, te] + (sp[i, te] if d == 1 else 0.0)
            D = (E - stop) * d
            if D <= 0:
                continue
            x, t, kind = walk(o[i], h[i], l[i], sp[i], te, d, E, stop, E + d * TARGET_R * D)
            if d == 1:
                done_l = True
            else:
                done_s = True
            busy = t
            out.append((float(i), float(d), float(te), E, D, x, float(t), float(kind)))
    return out


def run(A, use_band=True):
    ub, lb = bands(A)
    skip = A["days"].isin(pd.DatetimeIndex(HALTS)) | np.isnan(A["pc"])
    r = rule(A["o"], A["h"], A["l"], A["c"], A["sp"], ub, lb, np.asarray(skip), use_band)
    T = pd.DataFrame(r, columns=["i", "dir", "te", "entry", "D", "exit", "tx", "kind"])
    for k in ("i", "dir", "te", "tx", "kind"):
        T[k] = T[k].astype(int)
    i = T["i"].values
    T.insert(0, "day", A["days"][i])
    T["spread"] = np.where(T["dir"] == 1, A["sp"][i, T["te"]], A["sp"][i, T["tx"]])
    T["gross"] = (T["exit"] - T["entry"]) * T["dir"]           # spread already paid
    T["net"] = T["gross"] - 2 * SLIP
    return T


def flipped(A, T):
    """Net result of the same entry minute and distance in the opposite direction (Null A)."""
    out = np.empty(len(T))
    for j, (i, d, te, D) in enumerate(zip(T["i"], T["dir"], T["te"], T["D"])):
        E, x, _, _ = trade(A["o"][i], A["h"][i], A["l"][i], A["sp"][i], te, -d, D)
        out[j] = (x - E) * -d - 2 * SLIP
    return out


def same_rule_check(A, T):
    """trade() with the real direction must reproduce the rule."""
    for i, d, te, D, x in zip(T["i"], T["dir"], T["te"], T["D"], T["exit"]):
        if abs(trade(A["o"][i], A["h"][i], A["l"][i], A["sp"][i], te, d, D)[1] - x) > 1e-6:
            return False
    return True


@njit(cache=True)
def maxdd(x):
    eq = pk = dd = 0.0
    for v in x:
        eq += v
        pk = max(pk, eq)
        dd = max(dd, pk - eq)
    return dd


@njit(cache=True)
def null_a(real, flip, runs, seed):
    np.random.seed(seed)
    out = np.empty(runs)
    for r in range(runs):
        s = 0.0
        for j in range(len(real)):
            s += real[j] if np.random.random() < 0.5 else flip[j]
        out[r] = s / len(real)
    return out


@njit(cache=True)
def null_b(net, start, size, take, runs, seed):
    """Per year: draw as many unfiltered trades as the rule took, no replacement, in time order."""
    np.random.seed(seed)
    n = take.sum()
    mean, dd = np.empty(runs), np.empty(runs)
    pick = np.empty(n)
    for r in range(runs):
        w = 0
        for y in range(len(start)):
            need, left = take[y], size[y]
            for j in range(start[y], start[y] + size[y]):
                if need == 0:
                    break
                if np.random.random() * left < need:
                    pick[w] = net[j]
                    w += 1
                    need -= 1
                left -= 1
        mean[r] = pick.mean()
        dd[r] = maxdd(pick)
    return mean, dd


def controls(A, T, U, runs):
    a = null_a(T["net"].values, flipped(A, T), runs, SEED_A)
    yt, yu = T["day"].dt.year.values, U["day"].dt.year.values
    ys = np.unique(yu)
    size = np.array([(yu == y).sum() for y in ys])
    take = np.array([(yt == y).sum() for y in ys])
    assert (take <= size).all() and take.sum() == len(T)
    start = np.r_[0, np.cumsum(size)[:-1]]
    m, raw = null_b(U["net"].values, start, size, take, runs, SEED_B)
    gt, gu = (T["gross"] + T["spread"]).values, (U["gross"] + U["spread"]).values
    k = gt.std() / gu.std()                                    # v1.1: equal trade size, before costs
    _, dd = null_b(k * gu - U["spread"].values - 2 * SLIP, start, size, take, runs, SEED_B)
    x = T["net"].values
    return {"k": k, "raw": raw, "praw": 100 * np.mean(raw > maxdd(x)), "a": a, "bm": m, "bd": dd, "pa": 100 * np.mean(a < x.mean()),
            "pb": 100 * np.mean(m < x.mean()), "pd": 100 * np.mean(dd > maxdd(x))}


def wilson(k, n, z=1.959964):
    p, den = k / n, 1 + z * z / n
    mid, hw = (p + z * z / (2 * n)) / den, z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return 100 * (mid - hw), 100 * (mid + hw)


def pf(x):
    ls = -x[x < 0].sum()
    return x[x > 0].sum() / ls if ls > 0 else np.inf


def boot(T, x):
    """Bootstrap per trading day."""
    g = pd.DataFrame({"d": T["day"].values, "s": x, "w": np.maximum(x, 0), "l": np.maximum(-x, 0), "n": 1.0})
    g = g.groupby("d")[["s", "w", "l", "n"]].sum().values
    rng = np.random.default_rng(SEED_BOOT)
    ms, ps = [], []
    for _ in range(NRUNS):
        b = g[rng.integers(0, len(g), len(g))].sum(0)
        ms.append(b[0] / b[3])
        ps.append(b[1] / b[2])
    return np.percentile(ms, [2.5, 97.5]), np.percentile(ps, [2.5, 97.5])


def stats(T, x=None):
    x = T["net"].values if x is None else np.asarray(x)
    k, n = int((x > 0).sum()), len(x)
    am, ap = boot(T, x)
    return dict(n=n, wr=100 * k / n, wci=wilson(k, n), pf=pf(x), pci=ap, avg=x.mean(), aci=am,
                r=(x / T["D"].values).mean(), tot=x.sum(), dd=maxdd(x))


def line(lab, s):
    return (f"{lab}: {s['n']} trades | {s['wr']:.2f}% ({s['wci'][0]:.2f} to {s['wci'][1]:.2f}) | PF {s['pf']:.3f} "
            f"({s['pci'][0]:.3f} to {s['pci'][1]:.3f}) | {s['avg']:+.2f} pt ({s['aci'][0]:+.2f} to {s['aci'][1]:+.2f}) | "
            f"{s['r']:+.3f} R | total {s['tot']:+.0f} pt = ${2 * s['tot']:+.0f} per MNQ | max drawdown {s['dd']:.0f} pt "
            f"= ${2 * s['dd']:.0f}")


def verdicts(s, q):
    out = []
    for c, ci, claim, lim in (("C1 win rate", s["wci"], C_WR, W_WR), ("C2 profit factor", s["pci"], C_PF, W_PF),
                              ("C3 average", s["aci"], C_AVG, W_AVG)):
        w = ci[1] - ci[0]
        v = ("insufficient precision" if s["n"] < MIN_TRADES or w > lim
             else "falsified" if ci[1] < claim else "not falsified")
        out.append(f"  {c}: {v} (upper bound {ci[1]:.3f}, claim {claim}, width {w:.3f}, limit {lim})")
    for c, p in (("C4 against Null A", q["pa"]), ("C5 average against Null B", q["pb"]),
                 ("C6 drawdown against Null B", q["pd"])):
        v = "insufficient" if s["n"] < MIN_TRADES else "not falsified" if p > 95 else "falsified"
        out.append(f"  {c}: {v} (percentile {p:.2f})")
    return out


def fake(rng, nd=1500):
    """Random walk, no drift, no pattern. 60 steps per minute, overnight gap, level near the Nasdaq 100."""
    sd = 0.20 / np.sqrt(252) / np.sqrt(2)                      # half the daily variance in the session
    st = rng.normal(0, sd / np.sqrt(N * 60), (nd, N * 60))
    gap = rng.normal(0, sd, nd)
    inc = np.cumsum(st, axis=1)
    base = 15000.0
    path = base * (1 + inc)                                    # each day around the same level
    p = path.reshape(nd, N, 60)
    A = {"o": p[:, :, 0].copy(), "h": p.max(2), "l": p.min(2), "c": p[:, :, -1].copy(), "sp": np.ones((nd, N))}
    A["pc"] = A["o"][:, 0] * (1 - gap)
    A["days"] = pd.bdate_range("2010-01-04", periods=nd)
    return A


def noise(sets, seed=7, runs=2000):
    rng = np.random.default_rng(seed)
    P = []
    for s in range(sets):
        A = fake(rng)
        T, U = run(A), run(A, False)
        q = controls(A, T, U, runs)
        P.append((q["pa"], q["pb"], q["pd"], len(T), len(U), T["net"].mean(), U["net"].mean()))
    P = np.array(P)
    ok = True
    for j, lab in enumerate(("Null A", "Null B average", "Null B drawdown")):
        m, hi = P[:, j].mean(), np.mean(P[:, j] > 95) * 100
        good = 45 <= m <= 55 and hi <= 10
        ok &= good
        print(f"{lab}: mean percentile {m:.1f}, above 95 in {hi:.1f}% of markets, {'ok' if good else 'FAIL'}")
    print(f"trades per market {P[:, 3].mean():.0f} with band, {P[:, 4].mean():.0f} without; "
          f"average net {P[:, 5].mean():+.2f} and {P[:, 6].mean():+.2f} pt")
    print("noise check:", "passed" if ok else "FAILED")
    return ok


def selftest():
    good = []

    def chk(name, got, exp):
        ok = np.allclose(got, exp)
        good.append(ok)
        print(("OK   " if ok else "FAIL ") + name, np.round(got, 4).tolist(), "expected", exp)

    def day(level=1000.0):
        o = np.full(N, level)
        h, l, c, sp = o + 1, o - 1, o.copy(), np.full(N, 0.5)
        h[5], l[7] = level + 10, level - 10
        return [o, h, l, c, sp]

    def put(d, a, b, px):
        d[0][a:b], d[3][a:b], d[1][a:b], d[2][a:b] = px, px, px + 1, px - 1

    def go(d, ub=1012.0, lb=988.0, band=True):
        a = [x[None] for x in d]
        return rule(*a, np.full((1, NSLOT), ub), np.full((1, NSLOT), lb), np.array([False]), band)

    # range 990 to 1010. 10:00 close 1011: outside range, inside band, skipped. 10:15 close 1015: long at 1015.5
    d = day(); put(d, 29, 44, 1011.0); put(d, 44, N, 1015.0)
    r = go(d); chk("skip inside band, later close counts", [len(r), *r[0][1:6]], [1, 1, 45, 1015.5, 25.5, 1015.0])
    chk("no band enters at 10:00", go(d, band=False)[0][2], 30)
    d = day(); put(d, 29, N, 1015.0); d[1][100] = 1015.5 + 1.75 * 25.5
    chk("target", go(d)[0][5:8], [1015.5 + 1.75 * 25.5, 100, TARGET])
    d[2][100] = 989.0
    chk("stop and target in one minute is stop", go(d)[0][5:8], [990.0, 100, STOP])
    d = day(); put(d, 29, 80, 1015.0); put(d, 80, N, 980.0)
    r = go(d); chk("gap through stop, then short same day",
                   [r[0][5], r[0][7], len(r), r[1][1], r[1][2], r[1][3], r[1][4]], [980, STOP, 2, -1, 90, 980, 30])
    chk("short time exit on ask at 15:55", r[1][5:8], [980.5, 385, TIME])
    d = day(); put(d, 29, N, 985.0); d[1][60] = 1009.6
    chk("short stop triggers on ask", go(d)[0][5:8], [1010.0, 60, STOP])
    d = day(); put(d, 329, N, 1015.0); chk("last signal 15:00", [len(go(d)), go(d)[0][2]], [1, 330])
    d = day(); put(d, 344, N, 1015.0); chk("15:15 is too late", len(go(d)), 0)
    d = day(); d[1][5], d[2][7] = 1002.0, 998.0; put(d, 29, N, 1003.0)
    d[2][29:] = 1002.9
    chk("target under 10 points skipped", len(go(d, 1002.5, 990)), 0)
    d = day(); put(d, 29, 60, 1015.0); put(d, 60, 100, 989.9); put(d, 100, N, 1020.0)
    chk("one long per day", len(go(d, lb=900.0)), 1)
    # band by hand: 14 days with a 1% move at every slot, then today
    c = np.full((16, N), 1010.0); o = np.full((16, N), 1000.0)
    ub, lb = bands({"o": o, "c": c, "pc": np.full(16, 1020.0)})
    chk("band uses max and min of open and prior close", [ub[14, 3], lb[14, 3]], [1020 * 1.01, 1000 * 0.99])
    chk("no band before 14 sessions", float(np.isnan(ub[13, 3])), 1.0)
    chk("max drawdown", maxdd(np.array([5.0, -3, -4, 10, -1])), 7)
    A = fake(np.random.default_rng(1), 300); T, U = run(A), run(A, False)
    chk("trade() reproduces the rule", float(same_rule_check(A, T) and same_rule_check(A, U)), 1.0)
    print("selftest:", "passed" if all(good) else "FAILED")
    return all(good)


def datacheck(path):
    A = build(load_mt5(path))
    print("year | sessions | valid | median spread pt | share of minutes without spread")
    for y in np.unique(A["all_days"].year):
        r = A["days"].year == y
        print(y, "|", (A["all_days"].year == y).sum(), "|", r.sum(), "|",
              f"{np.median(A['sp'][r]):.2f} | {A['empty_share'][r].mean():.3f}" if r.any() else "-")
    print("first valid", A["days"][0].date(), "last", A["days"][-1].date())


def signals(path, out):
    T = run(build(load_mt5(path)))
    t = pd.to_timedelta(9 * 60 + 30 + T["te"], unit="min")
    os.makedirs(out, exist_ok=True)
    pd.DataFrame({"date": T["day"].dt.date, "entry_ny": (T["day"] + t).dt.strftime("%H:%M"),
                  "dir": T["dir"]}).to_csv(os.path.join(out, "signals.csv"), index=False)
    print(len(T), "signals written, no results shown")


def maker_net(T):
    return T["gross"] + T["spread"] - 0.94 - 0.25 - 0.25 * (T["kind"] != TARGET)


def real(path, out):
    os.makedirs(out, exist_ok=True)
    A = build(load_mt5(path))
    T0, U0 = run(A), run(A, False)
    assert same_rule_check(A, T0)
    T0.to_csv(os.path.join(out, "trades_band.csv"), index=False)
    U0.to_csv(os.path.join(out, "trades_no_band.csv"), index=False)
    L = []

    def emit(s):
        print(s)
        L.append(s)

    emit("test AE, hypothesis v1.1, run 01")
    for lab, a, b in PERIODS:
        T, U = (X[(X["day"] >= a) & (X["day"] <= b)].reset_index(drop=True) for X in (T0, U0))
        q = controls(A, T, U, NRUNS)
        emit(f"\n=== {lab} {a} to {b} (decisive)")
        emit(f"CONTROL Null A mean {q['a'].mean():+.2f} pt, p95 {np.percentile(q['a'], 95):+.2f}")
        emit(f"CONTROL Null B mean {q['bm'].mean():+.2f} pt, p95 {np.percentile(q['bm'], 95):+.2f}; drawdown median "
             f"{np.median(q['bd']):.0f} pt, p5 {np.percentile(q['bd'], 5):.0f} pt")
        s = stats(T)
        emit(line("RULE", s))
        for v in verdicts(s, q):
            emit(v)
        emit("supplementary, not decisive")
        emit(f"drawdown Null B unscaled: median {np.median(q['raw']):.0f} pt, percentile {q['praw']:.2f}; scale k {q['k']:.3f}")
        emit(line("no band", stats(U)))
        for sl in (0, 2):
            emit(line(f"slippage {sl}", stats(T, T["gross"] - 2 * sl)))
        emit(line("maker costs", stats(T, maker_net(T))))
        emit(line("no band, maker costs", stats(U, maker_net(U))))
        emit(line("no costs", stats(T, T["gross"] + T["spread"])))
        for d, n in ((1, "long"), (-1, "short")):
            emit(line(n, stats(T[T["dir"] == d])))
        x = T["net"].values
        cut = np.sort(x)[:len(x) - int(np.ceil(0.05 * len(x)))]
        emit(f"without best 5%: total {cut.sum():+.0f} pt")
        emit("exits: " + ", ".join(f"{n} {100 * (T['kind'] == k).mean():.1f}%"
                                   for k, n in ((STOP, "stop"), (TARGET, "target"), (TIME, "15:55"))))
        emit(f"average win {x[x > 0].mean():+.1f}, loss {x[x < 0].mean():+.1f}, median stop {T['D'].median():.1f} pt")
        emit("year | trades | win% | net pt | $ per MNQ | $ maker costs")
        for y, g in T.groupby(T["day"].dt.year):
            emit(f"{y} | {len(g)} | {100 * (g['net'] > 0).mean():.1f} | {g['net'].sum():+.0f} | "
                 f"{2 * g['net'].sum():+.0f} | {2 * maker_net(g).sum():+.0f}")
    with open(os.path.join(out, "run01.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for a in ("--selftest", "--noise"):
        ap.add_argument(a, action="store_true")
    for a in ("--datacheck", "--signals", "--real"):
        ap.add_argument(a)
    ap.add_argument("--sets", type=int, default=200)
    ap.add_argument("--out", default="results_run01")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if a.noise:
        sys.exit(0 if noise(a.sets) else 1)
    if a.datacheck:
        datacheck(a.datacheck)
    if a.signals:
        signals(a.signals, a.out)
    if a.real:
        real(a.real, a.out)
