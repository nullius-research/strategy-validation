#!/usr/bin/env python3
"""
orb30.py · Nullius Research
Measurement script for test AC (30-minute opening range breakout, Nasdaq 100, long only).
Hypothesis: hypothese-orb-30min-nq.md, version 1.1, 22 Dec 2026 (K1 to K10 option A; v1.1: Null B dropped,
supplementary period 2017-2020 dropped, in-sample repeat from 26 Jul 2021).

Usage:
    python orb30.py --selftest
    python orb30.py --noise [--sets 24] [--seed 7] [--n 2000]
    python orb30.py --datacheck <USTEC_M1.csv>
    python orb30.py --real <USTEC_M1.csv> [--n 10000] [--out dir]

Input: MT5 M1 export, <DATE> <TIME> <OPEN> <HIGH> <LOW> <CLOSE> <TICKVOL> <VOL> <SPREAD>,
bid prices, server time = New York + 7 hours (hypothesis 5.1).
All fixed choices are constants below. Nothing here changes after the first run on real data.
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd
from numba import njit

# ------------------------------------------------------------ fixed choices (hypothesis 4 to 8)
POINT = 0.01                 # USTEC point size in the SPREAD column [as tests N, O, R]
S0 = 16 * 60 + 30            # 9:30 New York in server time (NY + 7)
NMIN = 421                   # minutes 9:30 ... 16:30 New York; index 420 = 16:30 (exit minute)
RANGE_END = 30               # K1: range = minutes 0..29 (9:30:00-9:59)
FIRST_BAR = 30               # 5-minute bars from 10:00
LAST_SIGNAL_K = 76           # K4 A: signal bar closes 10:05 ... 16:25 (bar k closes at index 34+5k)
TP_MULT = 0.75               # K5 A
EXIT_T = 420                 # K5 A: 16:30 New York
TP_MULT_B, EXIT_T_B = 1.0, 390   # K5 B: 1R, 16:00 New York
SLIP = 1.0                   # K6 A: points per side
K6B_COST = 0.5               # K6 B: points per trade, no spread, no slippage
CLAIM_WR, CLAIM_PF, CLAIM_AVG = 58.43, 1.22, 10.35   # C1, C2, C3 (points: $207 / $20)
PREC_WR, PREC_AVG = 10.0, 10.0                         # K10: max 95% interval width (pp, points)
MIN_TRADES = 100
N_NULL = 10000
SEED_A, SEED_B, SEED_BOOT = 41, 42, 43
NULL_B_MODE = 1               # v1.0 Null B (same day, random minute): failed the noise check, dropped in v1.1
DEC_FROM = "2025-01-01"      # K7 A: decisive period, to end of data
SUPP = [("2021-07-26", "2024-12-31")]   # v1.1: 16:30 exists in the data only from 26 Jul 2021
NOISE_DAYS, NOISE_SPREAD, NOISE_START, NOISE_VOL = 1500, 1.0, 15000.0, 0.20


# ------------------------------------------------------------ reading
def load_mt5(path):
    with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
        head = f.readline()
    sep = "\t" if "\t" in head else (";" if ";" in head else ",")
    df = pd.read_csv(path, sep=sep)
    df.columns = [c.strip().strip("<>").lower() for c in df.columns]
    raw = df["date"].astype(str) + " " + df["time"].astype(str)
    ts = pd.to_datetime(raw, format="%Y.%m.%d %H:%M:%S", errors="coerce")
    if ts.isna().mean() > 0.5:
        ts = pd.to_datetime(raw, format="%Y.%m.%d %H:%M", errors="coerce")
    out = pd.DataFrame({k: df[k].astype(float).values for k in ("open", "high", "low", "close", "spread")},
                       index=pd.DatetimeIndex(ts, name="ts"))
    out = out[~out.index.isna()]
    return out[~out.index.duplicated(keep="first")].sort_index()


def build_days(m1):
    """Arrays (ndays, 421) of o, h, l, c, spread in points, for days with every minute 9:30-16:30 NY (5.1)."""
    minute = (m1.index.hour * 60 + m1.index.minute).values
    sel = (minute >= S0) & (minute < S0 + NMIN)
    m = m1[sel]
    pos = minute[sel] - S0
    day = m.index.normalize()
    cnt = pd.Series(1, index=day).groupby(level=0).sum()
    full_days = cnt.index[cnt.values == NMIN]
    keep = day.isin(full_days)
    m, pos, day = m[keep], pos[keep], day[keep]
    days = pd.DatetimeIndex(full_days)
    di = days.get_indexer(day)
    arr = {}
    for k, col in (("o", "open"), ("h", "high"), ("l", "low"), ("c", "close")):
        a = np.full((len(days), NMIN), np.nan)
        a[di, pos] = m[col].values
        arr[k] = a
    sp = np.full((len(days), NMIN), np.nan)
    sp[di, pos] = m["spread"].values * POINT
    arr["sp"] = sp
    arr["days"] = days
    arr["all_days"] = pd.DatetimeIndex(sorted(set(m1.index.normalize()[m1.index.dayofweek < 5])))
    return arr


# ------------------------------------------------------------ core path (5.3)
@njit(cache=True)
def walk(o, h, l, t0, E, stop, tp, exit_t, direction):
    """Bid path minute by minute from minute t0 (entry minute). Returns exit price (bid)."""
    for t in range(t0, exit_t):
        if direction == 1:
            if o[t] <= stop:
                return o[t]
            if l[t] <= stop:
                return stop
            if h[t] >= tp:
                return tp
        else:
            if o[t] >= stop:
                return o[t]
            if h[t] >= stop:
                return stop
            if l[t] <= tp:
                return tp
    return o[exit_t]


@njit(cache=True)
def rule_day(o, h, l, c, sp, tp_mult, exit_t, both):
    """One day. Returns (dir, entry minute, E, D, exit) or dir 0 for no trade.
    Long: first 5-min bar (closes 10:05..16:25) with close above range high; entry at next minute open on ask.
    both=True (K2 B): the first bar closing above the high or below the low decides; short mirrored."""
    H = -1e18
    L = 1e18
    for t in range(RANGE_END):
        if h[t] > H:
            H = h[t]
        if l[t] < L:
            L = l[t]
    for k in range(LAST_SIGNAL_K + 1):
        tc = FIRST_BAR + 5 * k + 4
        te = tc + 1
        if te >= exit_t:
            break
        if c[tc] > H:
            E = o[te] + sp[te]
            D = E - L
            if D <= 0:
                return 0, 0, 0.0, 0.0, 0.0
            x = walk(o, h, l, te, E, L, E + tp_mult * D, exit_t, 1)
            return 1, te, E, D, x
        if both and c[tc] < L:
            E = o[te]                       # short at bid
            D = H - E
            if D <= 0:
                return 0, 0, 0.0, 0.0, 0.0
            # short exits on ask: shift bid path by the entry-minute spread [implementation choice]
            s = sp[te]
            x = walk(o + s, h + s, l + s, te, E, H, E - tp_mult * D, exit_t, -1)
            return -1, te, E, D, x
    return 0, 0, 0.0, 0.0, 0.0


def run_rule(A, tp_mult=TP_MULT, exit_t=EXIT_T, both=False):
    rows = []
    for i in range(len(A["days"])):
        d, te, E, D, x = rule_day(A["o"][i], A["h"][i], A["l"][i], A["c"][i], A["sp"][i], tp_mult, exit_t, both)
        if d != 0:
            gross = (x - E) * d
            rows.append((A["days"][i], i, d, te, E, D, x, gross, A["sp"][i][te]))
    return pd.DataFrame(rows, columns=["day", "i", "dir", "te", "entry", "D", "exit", "gross", "spread"])


def net_of(T, slip=SLIP, mode="A"):
    """Net points per trade. Gross already contains the entry spread (entry on ask).
    mode A: minus slippage per side; B: add the spread back, minus 0.5 point; C: no costs at all."""
    if mode == "A":
        return T["gross"].values - 2 * slip
    if mode == "B":
        return T["gross"].values + T["spread"].values - K6B_COST
    return T["gross"].values + T["spread"].values


# ------------------------------------------------------------ control groups (6)
@njit(cache=True)
def _null(O, H, L, SP, cand_start, cand_len, cand, te_real, D_real, tp_mult, exit_t, slip, nruns, seed, mode_b,
          day_real):
    np.random.seed(seed)
    n = len(te_real)
    out = np.empty(nruns)
    for r in range(nruns):
        s = 0.0
        for j in range(n):
            if mode_b == 1:                                # v1.0 Null B: same day, random minute
                i = day_real[j]
                te = 35 + np.random.randint(0, 381)        # minutes 10:05 ... 16:25
            elif mode_b == 2:                              # candidate v1.1 Null B: random day same month, random minute
                i = cand[cand_start[j] + np.random.randint(0, cand_len[j])]
                te = 35 + np.random.randint(0, 381)
            else:
                i = cand[cand_start[j] + np.random.randint(0, cand_len[j])]
                te = te_real[j]
            E = O[i, te] + SP[i, te]
            D = D_real[j]
            x = walk(O[i], H[i], L[i], te, E, E - D, E + tp_mult * D, exit_t, 1)
            s += x - E - 2 * slip
        out[r] = s / n
    return out


def month_candidates(A, T):
    """Null A: for each real trade, all valid days of the same calendar month (with or without breakout)."""
    ym = A["days"].year * 100 + A["days"].month
    groups = {k: np.flatnonzero(ym == k) for k in np.unique(ym)}
    starts, lens, cand = [], [], []
    for d in T["day"]:
        g = groups[d.year * 100 + d.month]
        starts.append(len(cand))
        lens.append(len(g))
        cand.extend(g)
    return np.array(starts), np.array(lens), np.array(cand, dtype=np.int64)


def nulls(A, T, slip=SLIP, nruns=N_NULL, tp_mult=TP_MULT, exit_t=EXIT_T, with_b=False):
    st, ln, cd = month_candidates(A, T)
    args = (A["o"], A["h"], A["l"], A["sp"], st, ln, cd, T["te"].values.astype(np.int64),
            T["D"].values.astype(np.float64), tp_mult, exit_t, slip, nruns)
    na = _null(*args, SEED_A, 0, T["i"].values.astype(np.int64))
    if not with_b:
        return na, None
    nb = _null(*args, SEED_B, NULL_B_MODE, T["i"].values.astype(np.int64))
    return na, nb


def pct(real, null):
    return 100.0 * np.mean(null < real)


# ------------------------------------------------------------ statistics
def wilson(k, n, z=1.959964):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    hw = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (100 * (c - hw), 100 * (c + hw))


def pf(x):
    g, ls = x[x > 0].sum(), -x[x < 0].sum()
    return g / ls if ls > 0 else np.inf


def boot(x, nruns=N_NULL, seed=SEED_BOOT):
    """Bootstrap per day (one trade per day, so per trade)."""
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(x), (nruns, len(x)))
    xs = x[idx]
    means = xs.mean(1)
    g = np.where(xs > 0, xs, 0).sum(1)
    ls = -np.where(xs < 0, xs, 0).sum(1)
    pfs = np.where(ls > 0, g / np.where(ls > 0, ls, 1), np.inf)
    return np.percentile(means, [2.5, 97.5]), np.percentile(pfs, [2.5, 97.5])


def summary(T, net, label):
    n = len(net)
    if n == 0:
        return {"label": label, "n": 0}
    wins = int((net > 0).sum())
    wr = 100 * wins / n
    ci_m, ci_pf = boot(net)
    return {"label": label, "n": n, "wr": wr, "wr_ci": wilson(wins, n), "pf": pf(net), "pf_ci": ci_pf,
            "avg": net.mean(), "avg_ci": ci_m, "avg_r": (net / T["D"].values).mean(),
            "usd": net.mean() * 20, "at_exit": float(np.mean(~((T["exit"].values == (T["entry"].values - T["D"].values))
                                                              | np.isclose(T["exit"].values,
                                                                           T["entry"].values + TP_MULT * T["D"].values))))}


def fmt(s):
    if s["n"] == 0:
        return f"{s['label']}: 0 trades"
    return (f"{s['label']}: {s['n']} trades | winrate {s['wr']:.2f}% ({s['wr_ci'][0]:.2f}-{s['wr_ci'][1]:.2f}) | "
            f"PF {s['pf']:.3f} ({s['pf_ci'][0]:.3f}-{s['pf_ci'][1]:.3f}) | avg {s['avg']:+.2f} pt "
            f"({s['avg_ci'][0]:+.2f} to {s['avg_ci'][1]:+.2f}) = ${s['usd']:+.0f} per NQ | avg {s['avg_r']:+.3f} R")


def verdicts(s, pa):
    out = []
    n_ok = s["n"] >= MIN_TRADES
    wr_w = s["wr_ci"][1] - s["wr_ci"][0]
    av_w = s["avg_ci"][1] - s["avg_ci"][0]
    if not n_ok or wr_w > PREC_WR:
        out.append(f"C1: onvoldoende precisie (n {s['n']}, breedte {wr_w:.1f} pp)")
    else:
        out.append("C1: " + ("gefalsifieerd" if s["wr_ci"][1] < CLAIM_WR else "niet gefalsifieerd")
                   + f" (bovengrens {s['wr_ci'][1]:.2f}% tegen {CLAIM_WR}%, breedte {wr_w:.1f} pp)")
    out.append("C2: " + ("gefalsifieerd" if s["pf_ci"][1] < CLAIM_PF else "niet gefalsifieerd")
               + f" (bovengrens {s['pf_ci'][1]:.3f} tegen {CLAIM_PF}; geen breedtegrens in v1.0)")
    if not n_ok or av_w > PREC_AVG:
        out.append(f"C3: onvoldoende precisie (n {s['n']}, breedte {av_w:.2f} pt)")
    else:
        out.append("C3: " + ("gefalsifieerd" if s["avg_ci"][1] < CLAIM_AVG else "niet gefalsifieerd")
                   + f" (bovengrens {s['avg_ci'][1]:+.2f} pt tegen {CLAIM_AVG}, breedte {av_w:.2f} pt)")
    out.append("C4: " + ("gefalsifieerd" if pa <= 95 else "niet gefalsifieerd") + f" (percentiel Null A {pa:.1f})")
    return out


# ------------------------------------------------------------ self test (7)
def handmade():
    """Hand-built days with known answers. Each day: flat 100 in the range with high 101 / low 99."""
    def base():
        o = np.full(NMIN, 100.0)
        h, l, c = o + 0.2, o - 0.2, o.copy()
        h[5], l[7] = 101.0, 99.0
        sp = np.full(NMIN, 0.5)
        return o, h, l, c, sp
    cases = []
    # 1: bar k=0 (minutes 30-34) closes at 102 > 101; entry open minute 35 = 102 + 0.5 spread -> E 102.5, D 3.5,
    #    TP 105.125 hit at minute 50
    o, h, l, c, sp = base(); c[34] = 102.0; o[35:] = 102.0; c[35:] = 102.0; h[35:], l[35:] = 102.2, 101.8
    h[50] = 105.2
    cases.append(("tp", (o, h, l, c, sp), (1, 35, 102.5, 3.5, 102.5 + 0.75 * 3.5)))
    # 2: stop and target in the same minute -> stop
    o, h, l, c, sp = base(); c[34] = 102.0; o[35:] = 102.0; c[35:] = 102.0; h[35:], l[35:] = 102.2, 101.8
    h[60], l[60] = 106.0, 98.0
    cases.append(("same minute = stop", (o, h, l, c, sp), (1, 35, 102.5, 3.5, 99.0)))
    # 3: no hit -> exit at the open of 16:30 (index 420)
    o, h, l, c, sp = base(); c[34] = 102.0; o[35:] = 102.0; c[35:] = 102.0; h[35:], l[35:] = 102.2, 101.8
    o[420] = 103.3
    cases.append(("exit 16:30", (o, h, l, c, sp), (1, 35, 102.5, 3.5, 103.3)))
    # 4: no breakout -> no trade
    o, h, l, c, sp = base()
    cases.append(("no breakout", (o, h, l, c, sp), (0, 0, 0.0, 0.0, 0.0)))
    # 5: close above only inside a bar but not on its close -> later bar k=3 (close at minute 49) triggers, entry 50
    o, h, l, c, sp = base(); c[32] = 101.5; c[49] = 101.4; o[50:] = 101.4; c[50:] = 101.4
    h[50:], l[50:] = 101.6, 101.2
    cases.append(("signal only on bar close", (o, h, l, c, sp), (1, 50, 101.9, 2.9, 101.4)))  # exit at o[420]
    # 6: gap below the stop -> exit at that open
    o, h, l, c, sp = base(); c[34] = 102.0; o[35:] = 102.0; c[35:] = 102.0; h[35:], l[35:] = 102.2, 101.8
    o[80], h[80], l[80] = 97.0, 97.5, 96.5
    cases.append(("gap through stop", (o, h, l, c, sp), (1, 35, 102.5, 3.5, 97.0)))
    # 7: signal bar closing at 16:25 (k=76, close index 414) still valid; k beyond not
    o, h, l, c, sp = base(); c[414] = 101.5; o[415:] = 101.5; c[415:] = 101.5; h[415:], l[415:] = 101.6, 101.4
    o[420] = 101.7
    cases.append(("last signal bar 16:25", (o, h, l, c, sp), (1, 415, 102.0, 3.0, 101.7)))
    # 8: range minute 29 counts, minute 30 does not
    o, h, l, c, sp = base(); h[29] = 103.0; c[34] = 102.0
    cases.append(("range includes 9:59", (o, h, l, c, sp), (0, 0, 0.0, 0.0, 0.0)))
    return cases


def selftest():
    ok = True
    for name, (o, h, l, c, sp), exp in handmade():
        got = rule_day(o, h, l, c, sp, TP_MULT, EXIT_T, False)
        good = got[0] == exp[0] and (exp[0] == 0 or (got[1] == exp[1] and np.allclose(got[2:], exp[2:])))
        ok &= good
        print(f"{'OK  ' if good else 'FOUT'} {name}: got {tuple(np.round(got, 4))} expected {exp}")
    # one trade per day is structural (rule_day returns at most one trade)
    print("selftest:", "geslaagd" if ok else "MISLUKT")
    return ok


# ------------------------------------------------------------ noise check (7)
def fake_market(rng, ndays):
    """Random walk minute bars, no trend, no momentum; 60 sub-steps per minute; level ~ Nasdaq 100."""
    sd_day = NOISE_START * NOISE_VOL / np.sqrt(252)
    sd_step = sd_day / np.sqrt(NMIN * 60 * 3.4)   # [implementation choice] whole-day sd spread over ~23 h
    steps = rng.normal(0, sd_step, (ndays, NMIN, 60))
    path = np.cumsum(steps.reshape(ndays, -1), axis=1).reshape(ndays, NMIN, 60)
    start = NOISE_START + rng.normal(0, sd_day, ndays).cumsum() * 0.0   # independent days, same level
    path = path + start[:, None, None]
    o = path[:, :, 0]
    h = path.max(2)
    l = path.min(2)
    c = path[:, :, -1]
    sp = np.full((ndays, NMIN), NOISE_SPREAD)
    days = pd.bdate_range("2010-01-04", periods=ndays)
    return {"o": o, "h": h, "l": l, "c": c, "sp": sp, "days": days}


def noise(sets, seed, n):
    rng = np.random.default_rng(seed)
    pa_l, pb_l = [], []
    for s in range(sets):
        A = fake_market(rng, NOISE_DAYS)
        T = run_rule(A)
        net = net_of(T)
        na, _ = nulls(A, T, nruns=n)
        pa = pct(net.mean(), na)
        pa_l.append(pa)
        print(f"set {s + 1:2d}: {len(T)} trades, avg {net.mean():+.2f} pt, pct Null A {pa:5.1f}")
    pa_l = np.array(pa_l)
    ok = (35 <= pa_l.mean() <= 65) and (pa_l > 95).sum() <= 2
    print(f"mean pct Null A {pa_l.mean():.1f} (>95: {(pa_l > 95).sum()}, <5: {(pa_l < 5).sum()})")
    print("ruiscontrole:", "geslaagd" if ok else "MISLUKT")
    return ok


# ------------------------------------------------------------ data check (metadata only) and real run
def datacheck(path):
    m1 = load_mt5(path)
    A = build_days(m1)
    print(f"file {os.path.basename(path)}: {len(m1)} rows, {m1.index[0]} to {m1.index[-1]}")
    yrs = pd.Series(A["all_days"].year).value_counts().sort_index()
    ok = pd.Series(A["days"].year).value_counts().sort_index()
    print("year | weekdays with data | valid days (all minutes 9:30-16:30 NY) | median spread pt (valid days)")
    for y in yrs.index:
        sel = A["days"].year == y
        med = np.nanmedian(A["sp"][sel]) if sel.any() else np.nan
        print(f"{y} | {yrs[y]} | {ok.get(y, 0)} | {med:.2f}")


def sel(T, a, b):
    return T[(T["day"] >= pd.Timestamp(a)) & (T["day"] <= pd.Timestamp(b))]


def real(path, n, out):
    os.makedirs(out, exist_ok=True)
    A = build_days(load_mt5(path))
    lines = []
    emit = lambda s: (print(s), lines.append(s))
    T = run_rule(A)
    T.to_csv(os.path.join(out, "trades_k5a.csv"), index=False)
    end = A["days"][-1].strftime("%Y-%m-%d")
    emit(f"test AC, hypothese v1.0, data tot {end}, geldige dagen {len(A['days'])}")
    # control group first (6)
    P = sel(T, DEC_FROM, end)
    netP = net_of(P)
    iP = P.index.values
    na, _ = nulls(A, P, nruns=n)
    pa = pct(netP.mean(), na)
    emit(f"CONTROLE beslissend {DEC_FROM} tot {end}: Null A mean {na.mean():+.2f} pt (p95 {np.percentile(na, 95):+.2f})")
    s = summary(P, netP, f"BESLISSEND K5A K6A {DEC_FROM} tot {end}")
    emit(fmt(s) + f" | pct Null A {pa:.1f} | uit op 16:30: {100 * s['at_exit']:.1f}%")
    for v in verdicts(s, pa):
        emit("  " + v)
    emit("AANVULLEND (niet beslissend)")
    for a, b in SUPP:
        Q = sel(T, a, b)
        if len(Q):
            nq = net_of(Q)
            qa, _ = nulls(A, Q, nruns=n)
            emit(fmt(summary(Q, nq, f"K5A K6A {a} tot {b}")) + f" | pct Null A {pct(nq.mean(), qa):.1f}")
    for slip in (0.0, 2.0):
        emit(fmt(summary(P, net_of(P, slip=slip), f"beslissend, slippage {slip:g}")))
    emit(fmt(summary(P, net_of(P, mode="B"), "beslissend, K6 B (0,5 pt per trade)")))
    emit(fmt(summary(P, net_of(P, mode="C"), "beslissend, K6 C (zonder kosten)")))
    TB = run_rule(A, TP_MULT_B, EXIT_T_B)
    PB = sel(TB, DEC_FROM, end)
    emit(fmt(summary(PB, net_of(PB), "beslissend, K5 B (1R, uit 16:00)")))
    TL = run_rule(A, both=True)
    PL = sel(TL, DEC_FROM, end)
    emit(fmt(summary(PL, net_of(PL), "beslissend, K2 B (long en short)")))
    emit("PER JAAR (K5A K6A)")
    for y, g in T.groupby(T["day"].dt.year):
        emit(fmt(summary(g, net_of(g), str(y))))
    with open(os.path.join(out, "run01.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--noise", action="store_true")
    ap.add_argument("--datacheck")
    ap.add_argument("--real")
    ap.add_argument("--sets", type=int, default=24)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--n", type=int, default=None)
    ap.add_argument("--out", default="results")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if a.noise:
        sys.exit(0 if noise(a.sets, a.seed, a.n or 2000) else 1)
    if a.datacheck:
        datacheck(a.datacheck)
    if a.real:
        real(a.real, a.n or N_NULL, a.out)


if __name__ == "__main__":
    main()
