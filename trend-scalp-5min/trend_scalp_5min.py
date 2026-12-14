"""Test Z: 5-minute trend scalp, AUD/USD, London session (hypothesis v1.2, 14 Dec 2026, SHA-256 7997bdd7...).
Choices (all proposals): K1 A, K2 A, K3 A, K4 A, K5 A, K6 A, K7 A, K8 A, K9 A, K10 A.

Rule (6.1-6.6), on completed 5-minute bid candles built from M1 (server time = New York + 7):
  trend long: SMMA21 > SMMA50 > SMMA200 (SMMA = RMA seeded with an SMA, as in the source indicator) and close above all three.
  signal long: engulfing (open <= prev close and open < prev open and close > prev open) or three-line strike
  (three falling candles, then close > open of the candle before). RSI(14, Wilder) > 50 and higher than one candle before.
  Signal candle opens 7:00 to 12:00 London time (inclusive), Monday to Friday. Short mirrored.
  Entry at the open of the first minute after the signal candle: long at ask (bid + spread), short at bid.
  D = 2 x (high - low) of the signal candle. Stop = entry -/+ D, target = entry +/- 2D. Long exits on bid, short on ask.
  Path minute by minute; stop before target in the same minute; gap through the stop exits at that open.
  Friday 21:00 London: exit at the open of that minute. One position at a time, one trade per London day.
Costs K7 A (v1.2): spread in the prices plus 0.1 pip slippage on entry, stop and Friday exit (target is a limit order)
plus 0.7 pip commission per trade (round turn), also in both controls.
Deterministic code, no LLM on price data.

Usage:
    python trend_scalp_5min.py --selftest
    python trend_scalp_5min.py --noise [--sets 24] [--seed 7] [--n 2000]
    python trend_scalp_5min.py <M1.csv> --datacheck
    python trend_scalp_5min.py <M1.csv> --run [--n 10000] [--out results]
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd
from numba import njit

SERVER_MINUS_NY = 7 * 60
POINT = 0.00001             # SPREAD column unit for AUDUSD (checked in --datacheck)
PIP = 0.0001
SLIP = 0.1 * PIP            # K7 A
COMM = 0.7 * PIP            # K7 A (v1.2): $3.50 per lot per side = 0.7 pip round turn on AUD/USD
WIN0, WIN1 = 7 * 60, 12 * 60   # K5 A, London, signal candle open time, inclusive
WIN0_B = 8 * 60 + 30           # K5 B
CUT_LON = 21 * 60              # Friday 21:00 London (K6 A)
WARMUP = 2000
SEED_A, SEED_B = 41, 42
N_NULL = 10000
MIN_TRADES = 100
CLAIM_MONTH = 0.24
PERIODS = {"P": ("2017-01-02", "2026-12-11"), "Pa": ("2017-01-02", "2023-12-31"),
           "Pb": ("2024-01-02", "2026-11-13")}
DECISIVE = ("P",)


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
    return {"t": tmin[u], "o": g("open"), "h": g("high"), "l": g("low"), "c": g("close"),
            "sp": g("spread") * POINT, "sp_raw": g("spread")}


def server_to_london(tmin):
    """Server minutes (epoch) -> London wall-clock minutes (epoch), via New York wall clock."""
    ny = pd.to_datetime(tmin - SERVER_MINUS_NY, unit="m")
    loc = ny.tz_localize("America/New_York", ambiguous=np.ones(len(ny), bool), nonexistent="shift_forward")
    lon = loc.tz_convert("Europe/London").tz_localize(None)
    return lon.values.astype("datetime64[m]").astype(np.int64)


# ------------------------------------------------------------ indicators
@njit(cache=True)
def rma_nb(x, n):
    """Pine-style SMMA/RMA: first value = SMA of the first n, then (prev*(n-1)+x)/n."""
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    s = 0.0
    for i in range(n):
        s += x[i]
    out[n - 1] = s / n
    for i in range(n, len(x)):
        out[i] = (out[i - 1] * (n - 1) + x[i]) / n
    return out


def rsi(c, n=14):
    d = np.diff(c, prepend=np.nan)
    up = np.where(d > 0, d, 0.0); dn = np.where(d < 0, -d, 0.0)
    up[0] = dn[0] = 0.0
    au = rma_nb(up[1:], n); ad = rma_nb(dn[1:], n)
    au = np.r_[np.nan, au]; ad = np.r_[np.nan, ad]
    with np.errstate(divide="ignore", invalid="ignore"):
        r = np.where(ad == 0, 100.0, np.where(au == 0, 0.0, 100 - 100 / (1 + au / ad)))
    r[np.isnan(au) | np.isnan(ad)] = np.nan
    return r


def patterns(o, c, textbook=False):
    """Signal candles as in the source indicator (K2 A); textbook engulfing for K2 B."""
    o1, c1 = np.r_[np.nan, o[:-1]], np.r_[np.nan, c[:-1]]
    o2, c2 = np.r_[np.nan, np.nan, o[:-2]], np.r_[np.nan, np.nan, c[:-2]]
    o3, c3 = np.r_[[np.nan] * 3, o[:-3]], np.r_[[np.nan] * 3, c[:-3]]
    if textbook:
        bull_e = (c1 < o1) & (c > o) & (o <= c1) & (c >= o1) & ~((o == c1) & (c == o1))
        bear_e = (c1 > o1) & (c < o) & (o >= c1) & (c <= o1) & ~((o == c1) & (c == o1))
    else:
        bull_e = (o <= c1) & (o < o1) & (c > o1)
        bear_e = (o >= c1) & (o > o1) & (c < o1)
    bull_3 = (c3 < o3) & (c2 < o2) & (c1 < o1) & (c > o1)
    bear_3 = (c3 > o3) & (c2 > o2) & (c1 > o1) & (c < o1)
    return bull_e, bear_e, bull_3, bear_3


# ------------------------------------------------------------ bars
def make_bars(m1):
    t = m1["t"]
    b = (t // 5) * 5
    starts = np.r_[0, np.nonzero(b[1:] != b[:-1])[0] + 1]
    ends = np.r_[starts[1:], len(t)]
    B = {"t": b[starts], "i0": starts, "i1": ends, "n": ends - starts,
         "o": m1["o"][starts], "c": m1["c"][ends - 1],
         "h": np.maximum.reduceat(m1["h"], starts), "l": np.minimum.reduceat(m1["l"], starts)}
    return B


def prepare(m1):
    B = make_bars(m1)
    o, h, l, c = B["o"], B["h"], B["l"], B["c"]
    s21, s50, s200 = rma_nb(c, 21), rma_nb(c, 50), rma_nb(c, 200)
    r = rsi(c, 14)
    lon = server_to_london(B["t"])
    lmod = lon % 1440
    lday = lon // 1440
    wd = (lday + 3) % 7                         # 0 = Monday (epoch day 0 = Thursday)
    win_a = (wd < 5) & (lmod >= WIN0) & (lmod <= WIN1)
    win_b = (wd < 5) & (lmod >= WIN0_B) & (lmod <= WIN1)
    nb = len(c)
    j = np.arange(nb)
    # entry minute: first M1 minute at or after the end of the candle, at most 5 minutes later
    k0 = B["i1"].copy()
    ok_entry = k0 < len(m1["t"])
    k0c = np.minimum(k0, len(m1["t"]) - 1)
    ok_entry &= (m1["t"][k0c] >= B["t"] + 5) & (m1["t"][k0c] < B["t"] + 10)
    base = (j >= WARMUP) & (B["n"] == 5) & ok_entry & (h > l)
    up_rise = (s21 > np.r_[np.nan, s21[:-1]]) & (s50 > np.r_[np.nan, s50[:-1]]) & (s200 > np.r_[np.nan, s200[:-1]])
    dn_fall = (s21 < np.r_[np.nan, s21[:-1]]) & (s50 < np.r_[np.nan, s50[:-1]]) & (s200 < np.r_[np.nan, s200[:-1]])
    tr_up = (s21 > s50) & (s50 > s200) & (c > s21) & (c > s50) & (c > s200)
    tr_dn = (s21 < s50) & (s50 < s200) & (c < s21) & (c < s50) & (c < s200)
    F = {"B": B, "k0": k0c, "D": 2 * (h - l), "lday": lday, "lmon": pd.to_datetime(lday, unit="D").to_period("M")
         .astype(str).values, "win_a": win_a, "win_b": win_b, "base": base,
         "tr_up": tr_up, "tr_dn": tr_dn, "tr_up_b": tr_up & up_rise, "tr_dn_b": tr_dn & dn_fall,
         "rsi_up": (r > 50) & (r > np.r_[np.nan, r[:-1]]), "rsi_dn": (r < 50) & (r < np.r_[np.nan, r[:-1]]),
         "rsi_up_b": r > 50, "rsi_dn_b": r < 50}
    F["pat_a"] = patterns(o, c, False)
    F["pat_b"] = patterns(o, c, True)
    # minute cut flags: Friday >= 21:00 London, or weekend London
    lm = server_to_london(m1["t"])
    lmd = lm % 1440; lwd = ((lm // 1440) + 3) % 7
    F["cut"] = ((lwd == 4) & (lmd >= CUT_LON)) | (lwd >= 5)
    return F


def signals(F, var):
    """Boolean long/short signal per candle for a variant dict."""
    bull_e, bear_e, bull_3, bear_3 = F["pat_b"] if var.get("K2") == "B" else F["pat_a"]
    win = F["win_b"] if var.get("K5") == "B" else F["win_a"]
    tu, td = (F["tr_up_b"], F["tr_dn_b"]) if var.get("K1") == "B" else (F["tr_up"], F["tr_dn"])
    ru, rd = (F["rsi_up_b"], F["rsi_dn_b"]) if var.get("K9") == "B" else (F["rsi_up"], F["rsi_dn"])
    use_tr = var.get("trend", True); use_rsi = var.get("rsi", True)
    L = F["base"] & win & (bull_e | bull_3)
    S = F["base"] & win & (bear_e | bear_3)
    if use_tr:
        L = L & tu; S = S & td
    if use_rsi:
        L = L & ru; S = S & rd
    both = L & S
    return L & ~both, S & ~both


# ------------------------------------------------------------ path
@njit(cache=True)
def walk(o, h, l, sp, cut, k0, side, D, slip, use_spread, comm=0.0):
    """Returns exit minute index, R, code (1 stop, 2 target, 3 Friday cut, 4 end of data). comm = round-turn
    commission in price units, charged on every trade (K7 A, v1.2)."""
    x, r, code = walk_raw(o, h, l, sp, cut, k0, side, D, slip, use_spread)
    return x, r - comm / D, code


@njit(cache=True)
def walk_raw(o, h, l, sp, cut, k0, side, D, slip, use_spread):
    n = len(o)
    s0 = sp[k0] if use_spread else 0.0
    if side == 1:
        E = o[k0] + s0 + slip
        stop = E - D; tgt = E + 2 * D
    else:
        E = o[k0] - slip
        stop = E + D; tgt = E - 2 * D
    for k in range(k0, n):
        s = sp[k] if use_spread else 0.0
        if k > k0 and cut[k]:
            X = o[k] - slip if side == 1 else o[k] + s + slip
            return k, side * (X - E) / D, 3
        if side == 1:
            if k > k0 and o[k] <= stop:
                return k, (o[k] - slip - E) / D, 1
            if l[k] <= stop:
                return k, (stop - slip - E) / D, 1
            if h[k] >= tgt:
                return k, (tgt - E) / D, 2
        else:
            ao = o[k] + s; ah = h[k] + s; al = l[k] + s
            if k > k0 and ao >= stop:
                return k, (E - ao - slip) / D, 1
            if ah >= stop:
                return k, (E - stop - slip) / D, 1
            if al <= tgt:
                return k, (E - tgt) / D, 2
    X = o[n - 1] if side == 1 else o[n - 1] + (sp[n - 1] if use_spread else 0.0)
    return n - 1, side * (X - E) / D, 4


@njit(cache=True)
def sequence_nb(cand_j, cand_side, k0, D, lday, o, h, l, sp, cut, slip, use_spread, one_per_day, comm):
    """Real trades in time order: one position at a time, optionally one trade per London day."""
    m = len(cand_j)
    out_j = np.empty(m, np.int64); out_side = np.empty(m, np.int64); out_x = np.empty(m, np.int64)
    out_r = np.empty(m); out_code = np.empty(m, np.int64)
    cnt = 0; busy_until = -1; last_day = -10 ** 9
    for q in range(m):
        j = cand_j[q]
        if k0[j] <= busy_until:
            continue
        if one_per_day and lday[j] == last_day:
            continue
        x, r, code = walk(o, h, l, sp, cut, k0[j], cand_side[q], D[j], slip, use_spread, comm)
        out_j[cnt] = j; out_side[cnt] = cand_side[q]; out_x[cnt] = x; out_r[cnt] = r; out_code[cnt] = code
        cnt += 1; busy_until = x; last_day = lday[j]
    return out_j[:cnt], out_side[:cnt], out_x[:cnt], out_r[:cnt], out_code[:cnt]


def run_rule(m1, F, var, slip=SLIP, use_spread=True, sel=None, comm=COMM):
    L, S = signals(F, var)
    if sel is not None:
        L = L & sel; S = S & sel
    j = np.nonzero(L | S)[0]
    side = np.where(L[j], 1, -1)
    one = var.get("K4", "A") == "A"
    return sequence_nb(j, side, F["k0"], F["D"], F["lday"], m1["o"], m1["h"], m1["l"], m1["sp"], F["cut"],
                       slip, use_spread, one, comm)


# ------------------------------------------------------------ controls
@njit(cache=True)
def null_a_nb(RL, RS, nruns, seed):
    np.random.seed(seed)
    n = len(RL); out = np.empty(nruns)
    for r in range(nruns):
        s = 0.0
        for i in range(n):
            s += RL[i] if np.random.random() < 0.5 else RS[i]
        out[r] = s / n
    return out


@njit(cache=True)
def null_b_nb(trade_D, trade_month, m_day0, m_day1, day_c0, day_c1, cand_j, cand_side, cand_slot, n_slots, k0,
              o, h, l, sp, cut, slip, use_spread, nruns, seed, n_month, comm):
    """Null B (K8 A): per real trade a random trend candle from the same calendar month, in the window, direction
    of the trend, the D of that real trade, target 2D. Per month: days in random order; per day a random moment in the
    window and the first trend candle at or after it (causal, like the first signal of the real rule); as many days as
    real trades; then walked in time order with one position at a time. Choosing a random candle among all trend
    candles of a day would use the future (the set depends on later candles) and is avoided."""
    np.random.seed(seed)
    out = np.empty(nruns); filled = np.empty(nruns, np.int64)
    ntr = len(trade_D)
    for r in range(nruns):
        tot = 0.0; cnt = 0; busy = -1
        t = 0
        for mi in range(n_month):
            t0 = t
            while t < ntr and trade_month[t] == mi:
                t += 1
            need = t - t0
            if need == 0:
                continue
            nd = m_day1[mi] - m_day0[mi]
            if nd == 0:
                continue
            perm = np.random.permutation(nd)
            pq = np.empty(need, np.int64); pu = np.empty(need, np.int64)
            got = 0
            for pi in range(nd):
                if got == need:
                    break
                d = m_day0[mi] + perm[pi]
                slot = np.random.randint(n_slots)          # random moment in the window, independent of the data
                for q in range(day_c0[d], day_c1[d]):      # first trend candle at or after that moment
                    if cand_slot[q] >= slot:
                        pq[got] = q; got += 1
                        break
            pq = np.sort(pq[:got])
            for u in range(got):
                q = pq[u]
                j = cand_j[q]
                if k0[j] <= busy:
                    continue
                x, rr, code = walk(o, h, l, sp, cut, k0[j], cand_side[q], trade_D[t0 + u], slip, use_spread, comm)
                busy = x; tot += rr; cnt += 1
        out[r] = tot / cnt if cnt > 0 else np.nan
        filled[r] = cnt
    return out, filled


def pct(real, null):
    null = null[~np.isnan(null)]
    return 100.0 * (np.mean(null < real) + 0.5 * np.mean(null == real))


def wilson(k, n, z=1.96):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; w = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - w, c + w)


def pf(x):
    g = x[x > 0].sum(); ls = -x[x < 0].sum()
    return g / ls if ls > 0 else np.inf


def boot_days(r, dayid, nboot, seed):
    rng = np.random.default_rng(seed)
    ud, inv = np.unique(dayid, return_inverse=True)
    sums = np.bincount(inv, r); cnts = np.bincount(inv)
    pos = np.where(r > 0, r, 0.0); neg = np.where(r < 0, -r, 0.0)
    ps = np.bincount(inv, pos); ns = np.bincount(inv, neg)
    m = np.empty(nboot); f = np.empty(nboot)
    nd = len(ud)
    for b in range(nboot):
        idx = rng.integers(0, nd, nd)
        m[b] = sums[idx].sum() / cnts[idx].sum()
        f[b] = ps[idx].sum() / max(ns[idx].sum(), 1e-12)
    return np.percentile(m, [2.5, 97.5]), np.percentile(f, [2.5, 97.5])


def monthly(r, lday_tr, start, end):
    months = pd.period_range(pd.Timestamp(start), pd.Timestamp(end), freq="M")
    tm = pd.to_datetime(lday_tr, unit="D").to_period("M")
    s = pd.Series(r * 0.01, index=tm).groupby(level=0).sum().reindex(months, fill_value=0.0)
    return s


def boot_mean(x, nboot, seed):
    rng = np.random.default_rng(seed)
    n = len(x)
    m = np.array([x[rng.integers(0, n, n)].mean() for _ in range(nboot)])
    return np.percentile(m, [2.5, 97.5])


# ------------------------------------------------------------ evaluation
def period_mask(F, a, b):
    d0 = (pd.Timestamp(a) - pd.Timestamp("1970-01-01")).days
    d1 = (pd.Timestamp(b) - pd.Timestamp("1970-01-01")).days
    return (F["lday"] >= d0) & (F["lday"] <= d1)


def null_inputs(m1, F, tj, sel, var):
    """Null B candidates (window, trend, complete candle, in the period), chronological, grouped by month and day."""
    tu, td = F["tr_up"], F["tr_dn"]
    cm = F["base"] & F["win_a"] & (tu | td) & sel
    cj = np.nonzero(cm)[0]                      # chronological
    cside = np.where(tu[cj], 1, -1)
    mon = F["lmon"]
    months = np.unique(np.r_[mon[cj], mon[tj]])
    midx = {m: i for i, m in enumerate(months)}
    cday = F["lday"][cj]
    dstart = np.r_[0, np.nonzero(cday[1:] != cday[:-1])[0] + 1]
    dend = np.r_[dstart[1:], len(cj)]
    dmon = np.array([midx[m] for m in mon[cj[dstart]]]) if len(dstart) else np.empty(0, int)
    m_day0 = np.searchsorted(dmon, np.arange(len(months)), "left")
    m_day1 = np.searchsorted(dmon, np.arange(len(months)), "right")
    tmi = np.array([midx[m] for m in mon[tj]])
    lm = server_to_london(F["B"]["t"][cj]) % 1440
    cslot = (lm - WIN0) // 5
    return cj, cside, cslot, m_day0, m_day1, dstart, dend, tmi, len(months)


def evaluate(m1, F, var, sel, n_null, emit, nboot=10000, label="", controls=True, slip=SLIP, use_spread=True, comm=COMM):
    tj, ts, tx, tr, tc = run_rule(m1, F, var, slip, use_spread, sel, comm)
    n = len(tr)
    res = {"label": label, "n": n}
    if n == 0:
        return res
    wins = (tr > 0).sum()
    aw = tr[tr > 0].mean() if wins else np.nan
    al = tr[tr <= 0].mean() if wins < n else np.nan
    res.update(mean=float(tr.mean()), pf=float(pf(tr)), win=float(wins / n), win_ci=wilson(wins, n),
               avg_win=float(aw), avg_loss=float(al), be_win=float(-al / (aw - al)) if wins and wins < n else np.nan,
               share_stop=float(np.mean(tc == 1)), share_tgt=float(np.mean(tc == 2)), share_cut=float(np.mean(tc == 3)),
               med_D_pips=float(np.median(F["D"][tj]) / PIP), n_long=int((ts == 1).sum()), n_short=int((ts == -1).sum()),
               mean_long=float(tr[ts == 1].mean()) if (ts == 1).any() else np.nan,
               mean_short=float(tr[ts == -1].mean()) if (ts == -1).any() else np.nan)
    if nboot:
        mci, fci = boot_days(tr, F["lday"][tj], nboot, 7)
        res.update(mean_ci=tuple(map(float, mci)), pf_ci=tuple(map(float, fci)))
    res["_trades"] = (tj, ts, tx, tr, tc)
    if controls:
        # Null A: same entry minute and D, random direction
        RL = np.empty(n); RS = np.empty(n)
        for i, j in enumerate(tj):
            RL[i] = walk(m1["o"], m1["h"], m1["l"], m1["sp"], F["cut"], F["k0"][j], 1, F["D"][j], slip, use_spread, comm)[1]
            RS[i] = walk(m1["o"], m1["h"], m1["l"], m1["sp"], F["cut"], F["k0"][j], -1, F["D"][j], slip, use_spread, comm)[1]
        na = null_a_nb(RL, RS, n_null, SEED_A)
        cj, cside, cslot, md0, md1, dc0, dc1, tmi, nm = null_inputs(m1, F, tj, sel, var)
        nb, filled = null_b_nb(F["D"][tj], tmi, md0, md1, dc0, dc1, cj, cside, cslot, (WIN1 - WIN0) // 5 + 1, F["k0"],
                               m1["o"], m1["h"], m1["l"], m1["sp"], F["cut"], slip, use_spread, n_null, SEED_B, nm, comm)
        res.update(pA=pct(tr.mean(), na), pB=pct(tr.mean(), nb), nullA_med=float(np.median(na)),
                   nullA_p95=float(np.percentile(na, 95)), nullB_med=float(np.nanmedian(nb)),
                   nullB_p95=float(np.nanpercentile(nb, 95)), nullB_fill=float(np.mean(filled) / n))
    return res


# ------------------------------------------------------------ synthetic market and noise check
def fake_market(ndays, seed, start=0.70, daily_sd_frac=0.006, spread_pips=0.6):
    """Weekdays, 24 h of minutes from 60 Gaussian steps each; no trend, no momentum; fixed spread."""
    rng = np.random.default_rng(seed)
    per = 1440
    n = ndays * per
    step = start * daily_sd_frac / np.sqrt(per * 60)
    o = np.empty(n); h = np.empty(n); l = np.empty(n); c = np.empty(n)
    p = start
    for a in range(0, n, per):
        st = rng.normal(0.0, step, (per, 60))
        path = p + np.cumsum(st.ravel()).reshape(per, 60)
        prev = np.r_[p, path[:-1, -1]]
        o[a:a + per] = prev
        h[a:a + per] = np.maximum(prev, path.max(1))
        l[a:a + per] = np.minimum(prev, path.min(1))
        c[a:a + per] = path[:, -1]
        p = path[-1, -1]
    tds = []
    d = 17000
    while len(tds) < ndays:
        if (d + 3) % 7 < 5:
            tds.append(d)
        d += 1
    tds = np.array(tds)
    t = (tds[:, None] * 1440 + np.arange(per)[None, :]).ravel()   # server-time days
    return {"t": t, "o": o, "h": h, "l": l, "c": c, "sp": np.full(n, spread_pips * PIP)}


def noise_check(sets, seed, n_null, ndays=1500):
    pa, pb, ns = [], [], []
    for k in range(sets):
        m1 = fake_market(ndays, seed * 1000 + k)
        F = prepare(m1)
        sel = np.ones(len(F["D"]), bool)
        e = evaluate(m1, F, {}, sel, n_null, None, nboot=0, label=f"set{k}")
        pa.append(e["pA"]); pb.append(e["pB"]); ns.append(e["n"])
        print(f"set {k:2d}: trades {e['n']}, mean {e['mean']:+.4f} R, win {e['win']:.3f}, pct Null A {e['pA']:.1f}, "
              f"Null B {e['pB']:.1f} (fill {e['nullB_fill']:.2f})", flush=True)
    pa, pb = np.array(pa), np.array(pb)
    ok = (35 <= pa.mean() <= 65) and (35 <= pb.mean() <= 65) and (pa > 95).sum() <= 2 and (pb > 95).sum() <= 2
    print(f"mean percentile Null A {pa.mean():.1f} (above 95: {(pa > 95).sum()}), Null B {pb.mean():.1f} "
          f"(above 95: {(pb > 95).sum()}); median trades {np.median(ns):.0f} -> {'PASS' if ok else 'FAIL'}")
    return ok


# ------------------------------------------------------------ selftest
def selftest():
    ok = True

    def check(name, cond):
        nonlocal ok
        print(("OK   " if cond else "FAIL ") + name)
        ok &= bool(cond)

    # 1 time conversion (server = NY + 7)
    def sm(s):
        return np.array([pd.Timestamp(s).value // 60_000_000_000])
    def lon(s):
        x = server_to_london(sm(s))[0]
        return str(pd.Timestamp(x * 60, unit="s"))
    check("summer: server 16:00 -> London 14:00", lon("2024-07-01 16:00") == "2024-07-01 14:00:00")
    check("winter: server 16:00 -> London 14:00", lon("2024-01-15 16:00") == "2024-01-15 14:00:00")
    check("US DST, UK not yet (20 Mar 2024): server 16:00 -> London 13:00", lon("2024-03-20 16:00") == "2024-03-20 13:00:00")
    check("server 09:00 -> London 07:00 (window start)", lon("2024-07-01 09:00") == "2024-07-01 07:00:00")
    # 2 SMMA = Pine formula
    x = np.arange(1, 31, dtype=float)
    r = rma_nb(x, 21)
    man = np.mean(x[:21]); man = (man * 20 + x[21]) / 21
    check("SMMA seeded with SMA, then RMA", abs(r[20] - np.mean(x[:21])) < 1e-12 and abs(r[21] - man) < 1e-12)
    # 3 RSI
    rr = rsi(np.arange(1, 40, dtype=float))
    check("RSI of a rising series = 100", abs(rr[-1] - 100) < 1e-9)
    alt = np.r_[[1.0, 2.0] * 20]
    check("RSI of an alternating series about 50", 40 < rsi(alt)[-1] < 60)
    # 4 patterns, source definitions
    o = np.array([1.00, 1.10, 1.03]); c = np.array([1.10, 1.04, 1.12])
    be, bre, b3, br3 = patterns(o, c)
    check("engulfing long: open<=prev close, open<prev open, close>prev open", be[2] and not bre[2])
    o = np.array([1.00, 1.03, 1.05]); c = np.array([1.04, 1.06, 1.08])
    be, *_ = patterns(o, c)
    check("no engulfing when open above prev open", not be[2])
    o = np.array([1.10, 1.08, 1.06, 1.03]); c = np.array([1.08, 1.06, 1.04, 1.07])
    be, bre, b3, br3 = patterns(o, c)
    check("three-line strike long after three falling candles", b3[3] and not br3[3])
    o = np.array([1.00, 1.02, 1.04, 1.07]); c = np.array([1.02, 1.04, 1.06, 1.03])
    *_, br3 = patterns(o, c)
    check("three-line strike short after three rising candles", br3[3])
    # textbook engulfing needs opposite colours
    o = np.array([1.00, 1.02, 1.01]); c = np.array([1.01, 1.03, 1.05])
    be_a, *_ = patterns(o, c); be_b, *_ = patterns(o, c, True)
    check("K2 B excludes a green previous candle, K2 A does not", be_a[2] and not be_b[2])
    # 5 walk: stop and target in the same minute -> stop
    o = np.array([1.0000, 1.0000]); h = np.array([1.0001, 1.0100]); l = np.array([0.9999, 0.9900])
    sp = np.zeros(2); cut = np.zeros(2, bool)
    k, rr_, code = walk(o, h, l, sp, cut, 0, 1, 0.0010, 0.0, False)
    check("long: stop and target in one minute counts as stop (-1 R)", code == 1 and k == 1 and abs(rr_ + 1) < 1e-9)
    # target
    h = np.array([1.0001, 1.0025]); l = np.array([0.9999, 0.9995])
    k, rr_, code = walk(o, h, l, sp, cut, 0, 1, 0.0010, 0.0, False)
    check("long: target = +2 R", code == 2 and abs(rr_ - 2) < 1e-9)
    # gap through stop
    o = np.array([1.0000, 0.9980]); h = np.array([1.0001, 0.9985]); l = np.array([0.9999, 0.9975])
    k, rr_, code = walk(o, h, l, sp, cut, 0, 1, 0.0010, 0.0, False)
    check("long: open below the stop exits at that open (-2 R)", code == 1 and abs(rr_ + 2) < 1e-9)
    # costs: spread on entry for long, ask path for short
    o = np.array([1.0000, 1.0000]); h = np.array([1.0001, 1.0001]); l = np.array([0.9999, 0.9999])
    sp = np.array([0.0001, 0.0001]); cut = np.array([False, True])
    k, rr_, code = walk(o, h, l, sp, cut, 0, 1, 0.0010, SLIP, True)
    check("long Friday cut: pays spread and 2x slippage (-0.12 R)", code == 3 and abs(rr_ + 0.12) < 1e-9)
    k, rr_, code = walk(o, h, l, sp, cut, 0, -1, 0.0010, SLIP, True)
    check("short Friday cut: pays spread at exit and 2x slippage (-0.12 R)", code == 3 and abs(rr_ + 0.12) < 1e-9)
    k, rr_, code = walk(o, h, l, sp, cut, 0, 1, 0.0010, SLIP, True, COMM)
    check("commission 0.7 pip on D = 10 pips adds -0.07 R (-0.19 R)", abs(rr_ + 0.19) < 1e-9)
    # short target on ask
    o = np.array([1.0000, 1.0000]); h = np.array([1.0001, 1.0001]); l = np.array([0.9999, 0.9975])
    sp = np.array([0.0001, 0.0001]); cut = np.zeros(2, bool)
    k, rr_, code = walk(o, h, l, sp, cut, 0, -1, 0.0010, 0.0, True)
    check("short target needs ask <= target (low 0.9975 + 0.0001 <= 0.9980)", code == 2 and abs(rr_ - 2) < 1e-9)
    # 6 sequence: one per day and one position
    o = np.full(50, 1.0); h = np.full(50, 1.00005); l = np.full(50, 0.99995); sp = np.zeros(50); cut = np.zeros(50, bool)
    h[30] = 1.01   # first trade hits target at minute 30
    k0 = np.array([0, 5, 31, 40]); D = np.full(4, 0.001); lday = np.array([1, 1, 1, 2])
    cj = np.array([0, 1, 2, 3]); cs = np.array([1, 1, 1, 1])
    tj, tsd, tx, trr, tc = sequence_nb(cj, cs, k0, D, lday, o, h, l, sp, cut, 0.0, False, True, 0.0)
    check("one position at a time and one trade per day", list(tj) == [0, 3])
    tj, *_ = sequence_nb(cj, cs, k0, D, lday, o, h, l, sp, cut, 0.0, False, False, 0.0)
    check("K4 B: every signal, one position at a time", list(tj) == [0, 2])
    # 7 window and cut flags on a synthetic week
    m1 = fake_market(15, 3)
    F = prepare(m1)
    lonb = server_to_london(F["B"]["t"]) % 1440
    wa = F["win_a"]
    check("window A: first candle 7:00, last 12:00 London", lonb[wa].min() == 420 and lonb[wa].max() == 720)
    check("window A: 61 candles per weekday", np.bincount(F["lday"][wa]).max() == 61)
    lm = server_to_london(m1["t"])
    fri = (((lm // 1440) + 3) % 7 == 4) & (lm % 1440 == CUT_LON)
    check("cut flag set at Friday 21:00 London", F["cut"][fri].all() and fri.any())
    print("SELFTEST", "PASS" if ok else "FAIL")
    return ok


# ------------------------------------------------------------ data check (metadata only)
def datacheck(path):
    m1 = load_mt5(path)
    t = m1["t"]
    lon = server_to_london(t)
    yr = pd.to_datetime(lon // 1440, unit="D").year.values
    lmd = lon % 1440; lwd = ((lon // 1440) + 3) % 7
    inwin = (lwd < 5) & (lmd >= WIN0) & (lmd < WIN1 + 5)
    first = pd.Timestamp(t[0] * 60, unit="s"); last = pd.Timestamp(t[-1] * 60, unit="s")
    print(f"file {os.path.basename(path)}: {len(t)} minute bars, server time {first} to {last}")
    print("year | weekdays with window minutes | median window minutes per day | zero spread share (window) | "
          "median raw SPREAD (window) | median spread pips | median price")
    for y in np.unique(yr):
        m = (yr == y) & inwin
        if not m.any():
            continue
        days = lon[m] // 1440
        ud, cnt = np.unique(days, return_counts=True)
        sr = m1["sp_raw"][m]
        print(f"{y} | {len(ud)} | {np.median(cnt):.0f} of 305 | {np.mean(sr == 0):.3f} | {np.median(sr):.0f} | "
              f"{np.median(sr) * POINT / PIP:.2f} | {np.median(m1['c'][m]):.5f}")


# ------------------------------------------------------------ real run
def fmt(e):
    if e.get("n", 0) == 0:
        return f"{e['label']}: 0 trades"
    s = (f"{e['label']}: {e['n']} trades, win {e['win'] * 100:.1f}% (95% {e['win_ci'][0] * 100:.1f}-{e['win_ci'][1] * 100:.1f}),"
         f" break-even {e['be_win'] * 100:.1f}%, mean {e['mean']:+.4f} R")
    if "mean_ci" in e:
        s += f" (95% {e['mean_ci'][0]:+.4f} to {e['mean_ci'][1]:+.4f}), PF {e['pf']:.3f} ({e['pf_ci'][0]:.3f}-{e['pf_ci'][1]:.3f})"
    else:
        s += f", PF {e['pf']:.3f}"
    if "pA" in e:
        s += (f", pct Null A {e['pA']:.1f} (median {e['nullA_med']:+.4f}, p95 {e['nullA_p95']:+.4f}),"
              f" Null B {e['pB']:.1f} (median {e['nullB_med']:+.4f}, p95 {e['nullB_p95']:+.4f}, fill {e['nullB_fill']:.2f})")
    if e["n"] < MIN_TRADES:
        s += "  [fewer than 100 trades: insufficient]"
    return s


def real_run(a):
    m1 = load_mt5(a.csv)
    F = prepare(m1)
    os.makedirs(a.out, exist_ok=True)
    n_null = a.n or N_NULL
    lines = []
    def emit(s):
        print(s, flush=True); lines.append(s)
    out = {}
    for name, (p0, p1) in PERIODS.items():
        sel = period_mask(F, p0, p1)
        e = evaluate(m1, F, {}, sel, n_null, emit, label=name, controls=(name in DECISIVE))
        emit(fmt(e)); out[name] = e
    # decisive verdicts, P
    e = out["P"]
    tj, ts, tx, tr, tc = e["_trades"]
    ms = monthly(tr, F["lday"][tj], *PERIODS["P"])
    mci = boot_mean(ms.values, 10000, 11)
    emit(f"P months: {len(ms)}, mean {ms.mean() * 100:+.2f}% (95% {mci[0] * 100:+.2f} to {mci[1] * 100:+.2f}), "
         f"median {ms.median() * 100:+.2f}%, best {ms.max() * 100:+.2f}%, worst {ms.min() * 100:+.2f}%, "
         f"above 0: {(ms > 0).mean() * 100:.1f}%, at least 24%: {(ms >= CLAIM_MONTH).sum()}")
    c1 = e["mean_ci"][1] < 0
    c2 = mci[1] < CLAIM_MONTH
    c3 = not (e["pA"] > 95 and e["pB"] > 95)
    emit(f"VERDICT P: C1 {'falsified' if c1 else 'not falsified'}; C2 {'falsified' if c2 else 'not falsified'}; "
         f"C3 {'falsified' if c3 else 'not falsified'}")
    # funnel (P)
    selP = period_mask(F, *PERIODS["P"])
    for lab, var in [("funnel signal only", {"trend": False, "rsi": False}),
                     ("funnel signal + trend", {"rsi": False}), ("funnel signal + trend + RSI (rule)", {})]:
        emit(fmt(evaluate(m1, F, var, selP, 0, emit, nboot=0, label=lab, controls=False)))
    # supplementary variants (P)
    for lab, var in [("K1 B (averages rising)", {"K1": "B"}), ("K2 B (textbook engulfing)", {"K2": "B"}),
                     ("K4 B (every signal)", {"K4": "B"}), ("K5 B (8:30-12:00)", {"K5": "B"}),
                     ("K9 B (RSI only above 50)", {"K9": "B"})]:
        emit(fmt(evaluate(m1, F, var, selP, 0, emit, nboot=0, label=lab, controls=False)))
    for lab, sl, us, cm in [("v1.1 costs (spread + 0.1 pip slippage, no commission)", SLIP, True, 0.0),
                            ("K7 B (spread only)", 0.0, True, 0.0), ("K7 C (no costs)", 0.0, False, 0.0),
                            ("slippage 0 pip", 0.0, True, COMM), ("slippage 0.2 pip", 0.2 * PIP, True, COMM)]:
        emit(fmt(evaluate(m1, F, {}, selP, 0, emit, nboot=0, label=lab, controls=False, slip=sl, use_spread=us,
                          comm=cm)))
    m1c = dict(m1); m1c["sp"] = np.full(len(m1["sp"]), 0.8 * PIP)
    emit(fmt(evaluate(m1c, F, {}, selP, 0, emit, nboot=0, label="option C (fixed 0.8 pip spread + 0.1 pip slippage)",
                      controls=False, comm=0.0)))
    # year table, long/short, pattern types
    yrs = pd.to_datetime(F["lday"][tj], unit="D").year.values
    for y in np.unique(yrs):
        m = yrs == y
        emit(f"year {y}: {m.sum()} trades, win {np.mean(tr[m] > 0) * 100:.1f}%, mean {tr[m].mean():+.4f} R, "
             f"sum {tr[m].sum():+.1f} R" + ("  [insufficient]" if m.sum() < MIN_TRADES else ""))
    be, bre, b3, br3 = F["pat_a"]
    is_e = np.where(ts == 1, be[tj], bre[tj])
    for lab, m in [("long", ts == 1), ("short", ts == -1), ("engulfing", is_e), ("three-line strike only", ~is_e)]:
        emit(f"{lab}: {m.sum()} trades, win {np.mean(tr[m] > 0) * 100:.1f}%, mean {tr[m].mean():+.4f} R")
    # trades file
    B = F["B"]
    td = pd.DataFrame({"signal_server": pd.to_datetime(B["t"][tj] * 60, unit="s"),
                       "entry_server": pd.to_datetime(m1["t"][F["k0"][tj]] * 60, unit="s"),
                       "exit_server": pd.to_datetime(m1["t"][tx] * 60, unit="s"),
                       "side": ts, "D": F["D"][tj], "exit_code": tc, "r_net": tr})
    td.to_csv(os.path.join(a.out, "trades_P.csv"), index=False)
    with open(os.path.join(a.out, "run_summary.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="?")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--noise", action="store_true")
    ap.add_argument("--datacheck", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--sets", type=int, default=24)
    ap.add_argument("--first", type=int, default=0)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--n", type=int, default=None)
    ap.add_argument("--out", default="results")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if a.noise:
        sys.exit(0 if noise_check(a.sets, a.seed, a.n or 2000) else 1)
    if a.datacheck:
        datacheck(a.csv); return
    if a.run:
        real_run(a); return
    ap.print_help()


if __name__ == "__main__":
    main()
