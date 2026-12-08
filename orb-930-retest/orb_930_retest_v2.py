"""Test R2 version 2: 9:30 candle opening range with a retest after price has left the line (hypothesis v2.0, 8 Dec 2026).
Direction = first close outside the range; at least one whole bar beyond the line (K1 A, or AWAY_FRAC x range);
retest = first bar that touches the line and closes outside (K2 A); target = day extreme if >= 2R else 2R (K3 A);
US500 2017 to the last day decisive (K4 A).

Based on v1:

Follows hypothesis v1.1 (hypothese-orb-930-retest.md, 8 Dec 2026; v1.1 = slippage per market), choices K1 A, K2 A, K3 A, K4 B, K5 A, K6 A:
- range = high/low of the minute bars 9:30-9:34 New York
- breakout = first minute bar from 9:35 that closes beyond the range
- signal (K1 A) = a later bar that touches the broken level and closes beyond it in the breakout direction
  (long: low <= RH, close > RH, close > open); a bar that closes back inside cancels that side (K5 A)
- entry at the open of the next minute, stop beyond the signal bar +-0.01 (K2 A), target 2R (K3 A)
- signal bar at the latest 10:29, open trade closed at the close of the 10:59 bar (K4 B), one trade per day
Costs: spread on the entry minute + slippage per side (0.25 pt US500, 1 pt USTEC). Path minute by minute; entry bar stop only; stop wins ties.
Deterministic, no LLM on price data.

Usage:
    python orb_930_retest.py --selftest
    python orb_930_retest.py --noise [--sets 24] [--seed 7] [--n 2000]
    python orb_930_retest.py <M1.csv> --datacheck
    python orb_930_retest.py <M1.csv> --run --market US500 [--n 10000] [--out dir]

Input: MT5 export <DATE> <TIME> <OPEN> <HIGH> <LOW> <CLOSE> <TICKVOL> <VOL> <SPREAD>, server time = New York + 7.
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd
from numba import njit

SERVER_MINUS_NY = 7 * 60
RTH0 = 9 * 60 + 30
NMIN = 390
VALID_SHARE = 0.90
RANGE_BARS = 5            # 9:30-9:34 (5.2)
LAST_SIGNAL = 59          # bar 10:29 (5.7)
EXIT_COL = 89             # close of bar 10:59 = 11:00 (5.7)
NULLB_FIRST = 7           # 9:37 earliest possible real entry (6)
NULLB_LAST = 60           # 10:30 latest possible real entry (6)
TICK = 0.01               # 5.5
TGT_R = 2.0               # minimum target in R (K3 A)
AWAY = 'bar'              # K1 A: one whole bar beyond the line; or a float = fraction of the range (K1 B 0.5, K1 C 1.0)
SLIP_BY_MARKET = {"US500": 0.25, "USTEC": 1.0}   # points per side (6, v1.1)
SLIP = 0.25               # default (US500, also the noise check)
POINT = 0.01              # SPREAD column unit
SEED_A = 31
SEED_B = 32
N_NULL = 10000
MIN_TRADES = 100
CLAIM_WR = 773 / 1306
CLAIM_PF = 4.15
PERIODS = {"PV2": ("2017-01-01", "2100-01-01"),
           "P1": ("2020-01-02", "2024-12-13"),
           "P0": ("2024-12-16", "2025-12-15"),
           "P2": ("2025-12-16", "2100-01-01"),
           "P3": ("2017-01-01", "2019-12-31")}


# ------------------------------------------------------------ reading
def load_mt5(path):
    with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
        head = f.readline()
    sep = "\t" if "\t" in head else (";" if ";" in head else ",")
    df = pd.read_csv(path, sep=sep, usecols=lambda c: c.strip().strip("<>").lower() in
                     ("date", "time", "open", "high", "low", "close", "spread"))
    df.columns = [c.strip().strip("<>").lower() for c in df.columns]
    raw = df["date"].astype(str) + " " + df["time"].astype(str)
    ts = pd.to_datetime(raw, format="%Y.%m.%d %H:%M:%S", errors="coerce")
    if ts.isna().mean() > 0.5:
        ts = pd.to_datetime(raw, format="%Y.%m.%d %H:%M", errors="coerce")
    keep = ~ts.isna()
    df, ts = df[keep.values], ts[keep]
    tmin = ts.values.astype("datetime64[m]").astype(np.int64)
    order = np.argsort(tmin, kind="stable")
    tmin = tmin[order]
    u = np.r_[True, tmin[1:] != tmin[:-1]]
    g = lambda k: df[k].astype(float).values[order][u]
    return {"t": tmin[u], "o": g("open"), "h": g("high"), "l": g("low"), "c": g("close"), "sp": g("spread") * POINT}


def prepare(m1):
    """Grid of valid days x 390 RTH minutes (NaN where a bar is missing). Valid = weekday with >= 90% of 390 bars
    (this also drops short days that close at 13:00)."""
    ny = m1["t"] - SERVER_MINUS_NY
    day = ny // 1440
    tod = ny % 1440
    rth = (tod >= RTH0) & (tod < RTH0 + NMIN)
    day, col = day[rth], (tod[rth] - RTH0)
    days = np.unique(day)
    r = np.searchsorted(days, day)
    nd = len(days)
    G = {}
    for k in ("o", "h", "l", "c", "sp"):
        a = np.full((nd, NMIN), np.nan)
        a[r, col] = m1[k][rth]
        G[k] = a
    cnt = np.isfinite(G["o"]).sum(1)
    wd = (days + 3) % 7
    valid = (cnt >= VALID_SHARE * NMIN) & (wd < 5)
    keep = np.flatnonzero(valid)
    for k in G:
        G[k] = G[k][keep]
    days = days[keep]
    yr = pd.to_datetime(days * 86400, unit="s").year.values
    med = {}
    for y in np.unique(yr):
        s = G["sp"][yr == y]
        s = s[np.isfinite(s) & (s > 0)]
        med[y] = float(np.median(s)) if len(s) else np.nan
    ys = sorted(med)
    for i, y in enumerate(ys):   # a year without spread: median of the next year with spread (hypothesis v2, 3)
        if not np.isfinite(med[y]):
            nxt = [med[z] for z in ys[i + 1:] if np.isfinite(med[z])]
            med[y] = nxt[0] if nxt else 0.0
    return {"G": G, "days": days, "date": pd.to_datetime(days * 86400, unit="s"), "yr": yr, "medsp": med,
            "n_weekdays": int(((np.unique(day) + 3) % 7 < 5).sum())}


def spread_at(P, k, j):
    s = P["G"]["sp"][k, j]
    if not np.isfinite(s) or s <= 0:
        s = P["medsp"][P["yr"][k]]
    return s


# ------------------------------------------------------------ path (6, order)
@njit(cache=True)
def _walk_nb(o, h, l, c, j0, side, stop, target, last):
    for j in range(j0, last + 1):
        if not np.isfinite(o[j]):
            continue
        if side > 0:
            if l[j] <= stop:
                return (min(stop, o[j]) if j > j0 else stop), j, 0
            if j > j0 and h[j] >= target:
                return target, j, 1
        else:
            if h[j] >= stop:
                return (max(stop, o[j]) if j > j0 else stop), j, 0
            if j > j0 and l[j] <= target:
                return target, j, 1
    jl = j0
    for j in range(j0, last + 1):
        if np.isfinite(c[j]):
            jl = j
    return c[jl], jl, 2


WHY = ("stop", "target", "time")


def walk(o, h, l, c, j0, side, entry, stop, target, last=EXIT_COL):
    """From entry bar j0 (entered at its open). Entry bar: stop only. Later bars: stop first, then target.
    Gap beyond the stop: exit at the open. Else close of the last finite bar <= last."""
    ex, j, w = _walk_nb(o, h, l, c, int(j0), float(side), float(stop), float(target), int(last))
    return ex, j, WHY[w]


def net_r(side, entry, exitp, risk, cost):
    return (side * (exitp - entry) - cost) / risk


# ------------------------------------------------------------ the rule (5)
def day_rule(o, h, l, c, away=None):
    """v2. Returns (status, info). status: 'norange', 'nobreak', 'noaway', 'noretest', 'gap', 'trade'."""
    away = AWAY if away is None else away
    if not np.all(np.isfinite(h[:RANGE_BARS])) or not np.all(np.isfinite(l[:RANGE_BARS])):
        return "norange", None
    rh, rl = h[:RANGE_BARS].max(), l[:RANGE_BARS].min()
    if rh <= rl:
        return "norange", None
    rng = rh - rl
    side, free, brk = 0, False, -1

    def left(j, lvl):
        if away == 'bar':
            return (l[j] > lvl) if side > 0 else (h[j] < lvl)
        return ((h[j] - lvl) if side > 0 else (lvl - l[j])) >= away * rng

    for j in range(RANGE_BARS, LAST_SIGNAL + 1):
        if not np.isfinite(c[j]):
            continue
        if side == 0:
            if c[j] > rh:
                side, lvl = 1, rh
            elif c[j] < rl:
                side, lvl = -1, rl
            else:
                continue
            brk = j
            free = left(j, lvl)
            continue
        if not free:
            if side * (c[j] - lvl) < 0:
                return "noaway", None
            free = left(j, lvl)
            continue
        touch = (l[j] <= lvl) if side > 0 else (h[j] >= lvl)
        if touch and side * (c[j] - lvl) > 0:
            je = j + 1
            while je <= NULLB_LAST and not np.isfinite(o[je]):
                je += 1
            if je > NULLB_LAST:
                return "noretest", None
            entry = o[je]
            stop = (l[j] - TICK) if side > 0 else (h[j] + TICK)
            risk = side * (entry - stop)
            if risk <= 0:
                return "gap", {"side": side, "sig": j}
            ext = np.nanmax(h[:j + 1]) if side > 0 else np.nanmin(l[:j + 1])
            dist = max(side * (ext - entry), TGT_R * risk)
            return "trade", {"side": side, "brk": brk, "sig": j, "je": je, "entry": entry, "stop": stop, "risk": risk,
                             "target": entry + side * dist, "tgtR": dist / risk, "lod": bool(side * (ext - entry) >= TGT_R * risk),
                             "rh": rh, "rl": rl}
        if side * (c[j] - lvl) < 0:
            return "noretest", None
    if side == 0:
        return "nobreak", None
    return ("noretest" if free else "noaway"), None


def find_trades(P, slip=SLIP):
    G = P["G"]
    rows, funnel = [], {"days": len(P["days"]), "norange": 0, "nobreak": 0, "noaway": 0, "noretest": 0, "gap": 0, "trade": 0}
    for k in range(len(P["days"])):
        o, h, l, c = G["o"][k], G["h"][k], G["l"][k], G["c"][k]
        st, d = day_rule(o, h, l, c)
        funnel[st] += 1
        if st != "trade":
            continue
        sp = spread_at(P, k, d["je"])
        ex, jx, why = walk(o, h, l, c, d["je"], d["side"], d["entry"], d["stop"], d["target"])
        cost = sp + 2 * slip
        rows.append({"k": k, "date": P["date"][k], "yr": P["yr"][k], "side": d["side"], "sig": d["sig"], "je": d["je"],
                     "entry": d["entry"], "stop": d["stop"], "target": d["target"], "risk": d["risk"], "spread": sp,
                     "exit": ex, "jx": jx, "why": why,
                     "gross_r": d["side"] * (ex - d["entry"]) / d["risk"],
                     "net_r": net_r(d["side"], d["entry"], ex, d["risk"], cost),
                     "rh": d["rh"], "rl": d["rl"], "brk": d["brk"], "tgtR": d["tgtR"], "lod": d["lod"]})
    return pd.DataFrame(rows), funnel


# ------------------------------------------------------------ control groups (6)
def null_tables(P, T, slip=SLIP):
    """A: for each trade the net R long and short from the same entry, same distances.
    B: for each trade and each entry column 7..60 the net R long and short with the trade's risk, target 2R."""
    G = P["G"]
    n = len(T)
    A = np.zeros((n, 2))
    cols = np.arange(NULLB_FIRST, NULLB_LAST + 1)
    B = np.full((n, len(cols), 2), np.nan)
    for i, t in enumerate(T.itertuples()):
        k = t.k
        o, h, l, c = G["o"][k], G["h"][k], G["l"][k], G["c"][k]
        for s_i, side in enumerate((1, -1)):
            stop = t.entry - side * t.risk
            tgt = t.entry + side * t.tgtR * t.risk
            ex, _, _ = walk(o, h, l, c, t.je, side, t.entry, stop, tgt)
            A[i, s_i] = net_r(side, t.entry, ex, t.risk, t.spread + 2 * slip)
        _fill_b(o, h, l, c, P["G"]["sp"][k], P["medsp"][P["yr"][k]], float(t.risk), float(t.tgtR), slip, B[i])
    return A, B


@njit(cache=True)
def _fill_b(o, h, l, c, sp, medsp, risk, tgtr, slip, out):
    for ci in range(NULLB_LAST - NULLB_FIRST + 1):
        j = NULLB_FIRST + ci
        if not np.isfinite(o[j]):
            continue
        s = sp[j]
        if not np.isfinite(s) or s <= 0:
            s = medsp
        e = o[j]
        for si in range(2):
            side = 1.0 if si == 0 else -1.0
            ex, _, _ = _walk_nb(o, h, l, c, j, side, e - side * risk, e + side * tgtr * risk, EXIT_COL)
            out[ci, si] = (side * (ex - e) - (s + 2 * slip)) / risk


def null_a_runs(A, nruns, seed):
    rng = np.random.default_rng(seed)
    out = np.empty(nruns)
    n = len(A)
    for r in range(nruns):
        pick = rng.integers(0, 2, n)
        out[r] = A[np.arange(n), pick].mean()
    return out


def null_b_runs(B, nruns, seed):
    rng = np.random.default_rng(seed)
    n, m, _ = B.shape
    valid = np.isfinite(B[:, :, 0])
    out = np.empty(nruns)
    for r in range(nruns):
        u = rng.random((n, m)) * valid
        col = u.argmax(1)                    # uniform among valid columns
        side = rng.integers(0, 2, n)
        out[r] = B[np.arange(n), col, side].mean()
    return out


# ------------------------------------------------------------ statistics
def pct(real, null):
    return (null < real).mean() * 100 + 0.5 * (null == real).mean() * 100


def wilson(k, n, z=1.96):
    if n == 0:
        return np.nan, np.nan
    p = k / n
    den = 1 + z * z / n
    cen = (p + z * z / (2 * n)) / den
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return cen - half, cen + half


def pf(x):
    g = x[x > 0].sum(); lo = -x[x < 0].sum()
    return g / lo if lo > 0 else np.inf


def boot(x, fn, nruns, seed):
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(x), (nruns, len(x)))
    vals = np.array([fn(x[i]) for i in idx])
    return np.percentile(vals, [2.5, 97.5])


def streak(x):
    best = cur = 0
    for v in x:
        cur = cur + 1 if v < 0 else 0
        best = max(best, cur)
    return best


# ------------------------------------------------------------ fake market (7)
def fake_market(ndays, seed, start=4000.0, daily_sd_frac=0.012):
    """Weekdays, 24 h of minutes built from 60 Gaussian steps each, no trend, no opening effect, spread 1 point."""
    rng = np.random.default_rng(seed)
    n = ndays * 1440
    step = start * daily_sd_frac / np.sqrt(1440 * 60)
    o = np.empty(n); h = np.empty(n); l = np.empty(n); c = np.empty(n)
    p = start
    chunk = 1440
    for a in range(0, n, chunk):
        st = rng.normal(0.0, step, (chunk, 60))
        path = p + np.cumsum(st.ravel()).reshape(chunk, 60)
        prev = np.r_[p, path[:-1, -1]]
        o[a:a + chunk] = prev
        h[a:a + chunk] = np.maximum(prev, path.max(1))
        l[a:a + chunk] = np.minimum(prev, path.min(1))
        c[a:a + chunk] = path[:, -1]
        p = path[-1, -1]
    tds = []
    d = 11323
    while len(tds) < ndays:
        if (d + 3) % 7 < 5:
            tds.append(d)
        d += 1
    tds = np.array(tds)
    base = (tds - 1) * 1440 + 20 * 60 + SERVER_MINUS_NY
    t = (base[:, None] + np.arange(1440)[None, :]).ravel()
    return {"t": t, "o": o, "h": h, "l": l, "c": c, "sp": np.full(n, 1.0)}


def noise_check(sets, seed, n, ndays=1500):
    res = []
    for s in range(sets):
        P = prepare(fake_market(ndays, seed * 1000 + s))
        T, f = find_trades(P)
        A, B = null_tables(P, T)
        real = T["net_r"].mean()
        na = null_a_runs(A, n, SEED_A + s)
        nb = null_b_runs(B, n, SEED_B + s)
        r = (len(T), (T["net_r"] > 0).mean(), real, pct(real, na), na.mean(), pct(real, nb), nb.mean(),
             T["gross_r"].mean())
        res.append(r)
        print(f"set {s:2d}: trades {r[0]:4d} win {r[1]*100:5.1f}% netR {r[2]:+.3f} grossR {r[7]:+.3f} | "
              f"NullA mean {r[4]:+.3f} pct {r[3]:5.1f} | NullB mean {r[6]:+.3f} pct {r[5]:5.1f}", flush=True)
    a = np.array(res)
    ok = True
    for name, col in (("Null A", 3), ("Null B", 5)):
        m = a[:, col].mean(); hi = int((a[:, col] > 95).sum())
        good = 35 <= m <= 65 and hi <= 2
        ok &= good
        print(f"{name}: mean percentile {m:.1f}, above 95: {hi} of {sets} -> {'PASS' if good else 'FAIL'}")
    print(f"mean trades per set {a[:,0].mean():.0f}; mean gross R on noise {a[:,7].mean():+.3f}; net R {a[:,2].mean():+.3f}")
    print("NOISE CHECK " + ("PASSED" if ok else "FAILED"))
    return ok


# ------------------------------------------------------------ self-test
def _day(bars, base=100.0):
    """bars: list of (o,h,l,c) for cols 0..; rest flat at last close."""
    o = np.full(NMIN, np.nan); h = o.copy(); l = o.copy(); c = o.copy()
    for j, b in enumerate(bars):
        o[j], h[j], l[j], c[j] = b
    last = bars[-1][3]
    for j in range(len(bars), NMIN):
        o[j] = h[j] = l[j] = c[j] = last
    return o, h, l, c


def selftest():
    fails = 0

    def check(name, cond):
        nonlocal fails
        print(("OK   " if cond else "FAIL ") + name)
        fails += 0 if cond else 1

    rng5 = [(100, 101, 99, 100)] * 5               # RH 101, RL 99, range 2
    # 1 long: breakout close col 5 (low 100.4 touches), col 6 fully above (low 101.2 > 101) = left, col 7 retest
    #   (low 100.9 <= 101, close 101.2 > 101, red bar allowed), entry col 8 open 101.3
    d = _day(rng5 + [(100.5, 101.6, 100.4, 101.5), (101.5, 102.6, 101.2, 102.4), (102.4, 102.5, 100.9, 101.2),
                     (101.3, 101.5, 101.2, 101.4), (101.4, 103.0, 101.3, 102.9), (102.9, 103.6, 102.8, 103.5)])
    st, t = day_rule(*d)
    check("long: left the line, then retest (no colour rule)", st == "trade" and t["side"] == 1 and t["sig"] == 7 and t["je"] == 8)
    check("stop under retest wick", abs(t["stop"] - 100.89) < 1e-9 and abs(t["risk"] - 0.41) < 1e-9)
    # day high so far 102.6: 102.6 - 101.3 = 1.3 >= 2R (0.82) -> target = day high
    check("target = day extreme when >= 2R", abs(t["target"] - 102.6) < 1e-9 and t["lod"] and abs(t["tgtR"] - 1.3 / 0.41) < 1e-9)
    ex, jx, why = walk(*d, t["je"], 1, t["entry"], t["stop"], t["target"])
    check("target hit at col 9", why == "target" and jx == 9)
    # 2 no bar fully beyond the line before touching -> touch is not a retest; then close back inside -> no trade
    d = _day(rng5 + [(100.5, 101.6, 100.4, 101.5), (101.5, 101.8, 100.9, 101.3), (101.3, 101.4, 100.5, 100.6)])
    st, _ = day_rule(*d)
    check("touch before leaving is no retest; close inside ends day", st == "noaway")
    # 3 direction fixed by first close: long first, then close back inside, later short breakout ignored
    d = _day(rng5 + [(100.5, 101.6, 100.4, 101.5), (101.5, 101.6, 100.0, 100.2), (100.2, 100.3, 98.0, 98.2),
                     (98.2, 98.4, 97.5, 97.6), (97.6, 99.3, 97.5, 98.5)])
    st, _ = day_rule(*d)
    check("other side ignored after first breakout", st == "noaway")
    # 4 short mirror, target 2R when day low is closer than 2R
    d = _day(rng5 + [(99.2, 99.3, 98.7, 98.8), (98.8, 98.9, 98.5, 98.6), (98.6, 99.2, 98.6, 98.9),
                     (98.9, 99.0, 98.8, 98.85), (98.85, 98.9, 97.0, 97.1)])
    st, t = day_rule(*d)
    check("short: retest col 7, stop above wick", st == "trade" and t["side"] == -1 and t["sig"] == 7 and abs(t["stop"] - 99.21) < 1e-9)
    check("target = 2R when day low closer", (not t["lod"]) and abs(t["tgtR"] - 2.0) < 1e-9 and abs(t["target"] - (98.9 - 2 * 0.31)) < 1e-9)
    # 5 breakout bar itself fully beyond the line counts as having left
    d = _day(rng5 + [(101.3, 102.0, 101.2, 101.9), (101.9, 102.0, 100.8, 101.4), (101.5, 101.6, 101.4, 101.5)])
    st, t = day_rule(*d)
    check("breakout bar fully beyond counts as left", st == "trade" and t["sig"] == 6 and t["brk"] == 5)
    # 6 close back inside after leaving, before retest close -> no trade
    d = _day(rng5 + [(100.5, 101.6, 100.4, 101.5), (101.5, 102.6, 101.2, 102.4), (102.4, 102.5, 100.5, 100.7)])
    st, _ = day_rule(*d)
    check("retest bar closing inside ends day", st == "noretest")
    # 7 signal after 10:29 ignored, at 10:29 taken
    base = rng5 + [(100.5, 101.6, 100.4, 101.5), (101.5, 102.6, 101.2, 102.4)]
    fill = [(102.4, 102.5, 102.3, 102.4)]
    st, _ = day_rule(*_day(base + fill * 53 + [(102.4, 102.5, 100.9, 101.2)]))
    check("retest at 10:30 (col 60) ignored", st == "noretest")
    st, t = day_rule(*_day(base + fill * 52 + [(102.4, 102.5, 100.9, 101.2), (101.3, 101.4, 101.2, 101.3)]))
    check("retest at 10:29 (col 59) taken, entry 10:30", st == "trade" and t["sig"] == 59 and t["je"] == 60)
    # 8 gap through stop
    d = _day(rng5 + [(100.5, 101.6, 100.4, 101.5), (101.5, 102.6, 101.2, 102.4), (102.4, 102.5, 100.9, 101.2), (100.8, 101.0, 100.7, 100.9)])
    st, _ = day_rule(*d)
    check("entry through stop -> gap", st == "gap")
    # 9 K1 C: 1x range away needed
    d = _day(rng5 + [(100.5, 101.6, 100.4, 101.5), (101.5, 102.6, 101.2, 102.4), (102.4, 102.5, 100.9, 101.2), (101.3, 101.4, 101.2, 101.3)])
    st, _ = day_rule(*d, away=1.0)
    check("K1 C: 1.6 above line < 2 (1x range) -> no retest", st == "noaway")
    st, _ = day_rule(*d, away=0.5)
    check("K1 B: 1.6 >= 1 (0.5x range) -> trade", st == "trade")
    # 10 path rules unchanged
    check("net R with cost", abs(net_r(1, 100.0, 102.0, 1.0, 0.5) - 1.5) < 1e-12)
    # 11 spread fallback: a year without spread takes the next year's median
    m = {"t": np.array([0]), "o": np.array([1.0]), "h": np.array([1.0]), "l": np.array([1.0]), "c": np.array([1.0]), "sp": np.array([0.0])}
    # 12 controls on a fake market
    P = prepare(fake_market(80, 123))
    T, f = find_trades(P)
    A, B = null_tables(P, T)
    check("null A: own direction column equals the trade",
          np.allclose(A[np.arange(len(T)), (T["side"].values < 0).astype(int)], T["net_r"].values))
    na = null_a_runs(A, 2000, 1)
    check("null A centred on table mean", abs(na.mean() - A.mean()) < 0.05)
    check("null B finite", np.isfinite(null_b_runs(B, 300, 2)).all())
    check("funnel adds up", sum(v for k, v in f.items() if k != "days") == f["days"])
    print(f"SELFTEST {'PASSED' if fails == 0 else f'FAILED ({fails})'}")
    return fails == 0


# ------------------------------------------------------------ data check (8)
def datacheck(path):
    m1 = load_mt5(path)
    ny = m1["t"] - SERVER_MINUS_NY
    day = ny // 1440; tod = ny % 1440
    rth = (tod >= RTH0) & (tod < RTH0 + NMIN)
    print(f"file {os.path.basename(path)}: {len(m1['t'])} minute bars, server time "
          f"{pd.to_datetime(m1['t'][0]*60, unit='s')} to {pd.to_datetime(m1['t'][-1]*60, unit='s')}")
    d = pd.DataFrame({"day": day[rth], "tod": tod[rth], "sp": m1["sp"][rth]})
    g = d.groupby("day")
    per = pd.DataFrame({"n": g.size(), "first5": g["tod"].apply(lambda x: np.isin(np.arange(RTH0, RTH0 + 5), x.values).all())})
    per["wd"] = (per.index.values + 3) % 7
    per["yr"] = pd.to_datetime(per.index.values * 86400, unit="s").year
    per["valid"] = (per["n"] >= VALID_SHARE * NMIN) & (per["wd"] < 5)
    d["yr"] = pd.to_datetime(d["day"].values * 86400, unit="s").year
    print("year | weekdays with RTH bars | valid (>=90%) | valid with all 5 range bars | zero-spread share | median spread (pt)")
    for y, q in per[per["wd"] < 5].groupby("yr"):
        sp = d.loc[d["yr"] == y, "sp"].values
        print(f"{y} | {len(q)} | {int(q['valid'].sum())} | {int((q['valid'] & q['first5']).sum())} | "
              f"{(sp <= 0).mean():.3f} | {np.median(sp[sp > 0]) if (sp > 0).any() else float('nan'):.2f}")


# ------------------------------------------------------------ run
def summarize(T, label, emit, A=None, B=None, n=N_NULL, nboot=10000, slip=SLIP):
    x = T["net_r"].values
    nt = len(x)
    if nt == 0:
        emit(f"{label}: 0 trades")
        return {}
    w = int((x > 0).sum())
    lo, hi = wilson(w, nt)
    mlo, mhi = boot(x, np.mean, nboot, 5)
    plo, phi = boot(x, pf, 2000, 6)
    why = T["why"].value_counts(normalize=True)
    emit(f"{label}: trades {nt} (long {int((T.side>0).sum())}, short {int((T.side<0).sum())})"
         f"{'  ONVOLDOENDE (<100)' if nt < MIN_TRADES else ''}")
    emit(f"  winrate {w/nt*100:.2f}% (95% {lo*100:.2f}-{hi*100:.2f}) vs claim {CLAIM_WR*100:.2f}%")
    emit(f"  mean net R {x.mean():+.3f} (95% {mlo:+.3f} to {mhi:+.3f}); gross R {T['gross_r'].mean():+.3f}")
    emit(f"  profit factor net {pf(x):.3f} (95% {plo:.3f}-{phi:.3f}) vs claim {CLAIM_PF}; gross {pf(T['gross_r'].values):.3f}")
    if "lod" in T: emit(f"  target = day extreme (>= 2R): {T['lod'].mean()*100:.1f}% of trades; median target {T['tgtR'].median():.2f} R")
    emit(f"  exits: stop {why.get('stop',0)*100:.1f}%  target {why.get('target',0)*100:.1f}%  time {why.get('time',0)*100:.1f}%")
    cost = (T["spread"] + 2 * slip) / T["risk"]
    emit(f"  median stop distance {T['risk'].median():.2f} pt; median cost {cost.median():.3f} R; longest losing streak {streak(x)}")
    for m in (0, 2):
        xm = ((T["side"] * (T["exit"] - T["entry"]) - (T["spread"] + 2 * slip * m)) / T["risk"]).values
        emit(f"  slippage x{m}: mean net R {xm.mean():+.3f}, winrate {(xm>0).mean()*100:.2f}%, PF {pf(xm):.3f}")
    xz = T["gross_r"].values
    emit(f"  no costs: mean R {xz.mean():+.3f}, winrate {(xz>0).mean()*100:.2f}%, PF {pf(xz):.3f}")
    out = {"n": nt, "wr": w / nt, "wr_hi": hi, "mean": x.mean(), "pf": pf(x), "pf_hi": phi}
    if A is not None:
        na = null_a_runs(A, n, SEED_A); nb = null_b_runs(B, n, SEED_B)
        pa, pb = pct(x.mean(), na), pct(x.mean(), nb)
        emit(f"  Null A: mean {na.mean():+.3f} (2.5-97.5: {np.percentile(na,2.5):+.3f} to {np.percentile(na,97.5):+.3f}), "
             f"percentile real {pa:.1f}")
        emit(f"  Null B: mean {nb.mean():+.3f} (2.5-97.5: {np.percentile(nb,2.5):+.3f} to {np.percentile(nb,97.5):+.3f}), "
             f"percentile real {pb:.1f}")
        out.update(pa=pa, pb=pb, na=na.mean(), nb=nb.mean())
    return out


def real_run(a):
    os.makedirs(a.out, exist_ok=True)
    log = open(os.path.join(a.out, f"run01_v2_{a.market}_away{a.away}.txt"), "w", encoding="utf-8")

    def emit(s):
        print(s, flush=True)
        log.write(s + "\n")

    slip = SLIP_BY_MARKET[a.market]
    P = prepare(load_mt5(a.csv))
    T, f = find_trades(P, slip)
    emit(f"Test R2 v2 run 01, market {a.market}, file {os.path.basename(a.csv)}, hypothesis v2.0, away={AWAY}, slippage {slip} pt per side")
    emit(f"valid days {f['days']} (weekdays with RTH bars {P['n_weekdays']})")
    T.to_csv(os.path.join(a.out, f"trades_v2_{a.market}_away{a.away}.csv"), index=False)
    res = {}
    for name, (d0, d1) in PERIODS.items():
        mask = (P["date"] >= pd.Timestamp(d0)) & (P["date"] <= pd.Timestamp(d1))
        ks = np.flatnonzero(mask)
        sub = T[T["k"].isin(ks)].reset_index(drop=True)
        fd = {"days": len(ks)}
        for st in ("norange", "nobreak", "noaway", "noretest", "gap", "trade"):
            fd[st] = 0
        for k in ks:
            st, _ = day_rule(P["G"]["o"][k], P["G"]["h"][k], P["G"]["l"][k], P["G"]["c"][k])
            fd[st] += 1
        emit("")
        emit(f"== {name} {d0} to {min(d1, str(P['date'][-1].date()))}")
        emit(f"  funnel: valid days {fd['days']}, no range {fd['norange']}, no breakout {fd['nobreak']}, "
             f"did not leave the line {fd['noaway']}, left but no retest {fd['noretest']}, gap through stop {fd['gap']}, trades {fd['trade']}")
        if len(sub):
            A, B = null_tables(P, sub, slip)
            res[name] = summarize(sub, name, emit, A, B, a.n, slip=slip)
            for side, lab in ((1, "long"), (-1, "short")):
                s2 = sub[sub.side == side]
                if len(s2):
                    x = s2["net_r"].values
                    emit(f"  {lab}: {len(x)} trades{' (onvoldoende)' if len(x) < MIN_TRADES else ''}, "
                         f"win {(x>0).mean()*100:.1f}%, mean net R {x.mean():+.3f}, PF {pf(x):.3f}")
    if "PV2" in res:
        emit("")
        emit("== per year")
        for y, q in T.groupby("yr"):
            x = q["net_r"].values
            emit(f"  {y}: {len(x)} trades, win {(x>0).mean()*100:.1f}%, mean net R {x.mean():+.3f}, PF {pf(x):.3f}")
        r = res["PV2"]
        emit("")
        emit("== verdict PV2 (hypothesis v2.0, section 6)")
        if r["n"] < MIN_TRADES:
            emit("  ONVOLDOENDE TRADES voor alle claims")
        else:
            emit(f"  C1 winrate: upper {r['wr_hi']*100:.2f}% vs {CLAIM_WR*100:.2f}% -> "
                 f"{'GEFALSIFIEERD' if r['wr_hi'] < CLAIM_WR else 'niet gefalsifieerd'}")
            emit(f"  C2 PF: upper {r['pf_hi']:.3f} vs {CLAIM_PF} -> {'GEFALSIFIEERD' if r['pf_hi'] < CLAIM_PF else 'niet gefalsifieerd'}")
            emit(f"  C3: pct Null A {r['pa']:.1f}, pct Null B {r['pb']:.1f} -> "
                 f"{'GEFALSIFIEERD' if (r['pa'] <= 95 or r['pb'] <= 95) else 'niet gefalsifieerd'}")
    log.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="?")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--noise", action="store_true")
    ap.add_argument("--datacheck", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--market", default="US500")
    ap.add_argument("--away", default="bar")
    ap.add_argument("--sets", type=int, default=24)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--n", type=int, default=None)
    ap.add_argument("--out", default="results")
    a = ap.parse_args()
    global AWAY
    AWAY = a.away if a.away == "bar" else float(a.away)
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if a.noise:
        sys.exit(0 if noise_check(a.sets, a.seed, a.n or 2000) else 1)
    if a.datacheck:
        datacheck(a.csv); return
    if a.run:
        a.n = a.n or N_NULL
        real_run(a); return
    ap.print_help()


if __name__ == "__main__":
    main()
