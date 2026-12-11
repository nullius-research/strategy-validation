"""Test Y: Nasdaq 5-minute breakout with a noise band (hypothesis v1.0, 9 Dec 2026, SHA-256 070cc00b...).
Choices: K1 A (viewer's rules), K2 A (rearm after a close inside the 8-bar channel), K3 A (entries 9:40-14:55),
K4 A (trail on; off supplementary), K5 B, K6 C (P1 2017-2019 and P2 2020-2026 both decisive), K7 A (spread + slippage
per side), K8 A (Null B: random day and moment), K9 B (USTEC decisive, US500 supplementary).

Rule (5.1-5.5), on completed 5-minute bid candles built from M1, around the clock (overnight history):
  long when: close > EMA16 and EMA16 > EMA16 three bars earlier; close > highest high of the 8 bars before;
  ER20 > 0.40; close > max(O, P) * (1 + m), m = mean over the previous 14 valid sessions of
  |close at the same clock time / 9:30 open - 1|; entry at the open of the minute after the signal bar, 9:40-14:55.
  Short mirrored (close < min(O, P) * (1 - m)).
  Initial stop 2 x ATR14 (simple average of true range) of the signal bar; trail 3.5 x ATR14 of the last completed bar
  behind the extreme since entry, updated on 5-minute boundaries, only tighter; flat at the open of 15:55.
  Long stops on bid, short stops on ask (bid + spread of that minute). One position at a time; after an exit a new
  entry needs a 5-minute close inside the 8-bar channel while flat, or a new day.
Costs (6): long pays the spread of the entry minute, short the spread of the exit minute (ask path, 5.4), plus
slippage per side (1 pt USTEC, 0.25 pt US500). Deterministic, no LLM on price data.

Usage:
    python nasdaq_5min_breakout.py --selftest
    python nasdaq_5min_breakout.py --noise [--sets 24] [--seed 7] [--n 2000]
    python nasdaq_5min_breakout.py <M1.csv> --datacheck
    python nasdaq_5min_breakout.py <M1.csv> --run --market USTEC [--n 10000] [--out dir]

Input: MT5 export <DATE> <TIME> <OPEN> <HIGH> <LOW> <CLOSE> <TICKVOL> <VOL> <SPREAD>, server time = New York + 7.
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd
from numba import njit

SERVER_MINUS_NY = 7 * 60
RTH0 = 9 * 60 + 30          # 570
NMIN = 390
VALID_SHARE = 0.90
POINT = 0.01                # SPREAD column unit
EMA_LEN, EMA_BACK = 16, 3
BRK = 8
ER_LEN, ER_MIN = 20, 0.40
ATR_LEN = 14
BAND_DAYS = 14
STOP_M, TRAIL_M = 2.0, 3.5
EXIT_COL = 385              # 15:55
NB = 77                     # boundaries 9:35 + 5i, i = 0..76 (9:35 .. 15:55)
WIN_A = (1, 64)             # K3 A: entries 9:40 .. 14:55 (i inclusive)
WIN_B = (2, 65)             # K3 B / third-party rebuild: entries 9:45 .. 15:00
SLIP_BY_MARKET = {"USTEC": 1.0, "US500": 0.25}
SEED_A, SEED_B = 41, 42
N_NULL = 10000
MIN_TRADES = 100
CLAIM_PF = 1.40
CLAIM_R = 197 / 1020
PERIODS = {"P1": ("2017-01-01", "2019-12-31"), "P2": ("2020-01-02", "2026-11-27"),
           "P2a": ("2020-01-02", "2025-12-31"), "P2b": ("2026-01-02", "2026-11-27")}
DECISIVE = ("P1", "P2")


def bnd(i):
    """Minute of day (NY) of boundary i."""
    return 575 + 5 * i


# ------------------------------------------------------------ reading (as test R2)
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


# ------------------------------------------------------------ indicators (5.2)
@njit(cache=True)
def ema_nb(c, n):
    out = np.empty(len(c)); a = 2.0 / (n + 1)
    out[0] = c[0]
    for i in range(1, len(c)):
        out[i] = a * c[i] + (1 - a) * out[i - 1]
    return out


@njit(cache=True)
def sma_nb(x, n):
    out = np.full(len(x), np.nan); s = 0.0
    for i in range(len(x)):
        s += x[i]
        if i >= n:
            s -= x[i - n]
        if i >= n - 1:
            out[i] = s / n
    return out


@njit(cache=True)
def tr_nb(h, l, c):
    tr = np.empty(len(c)); tr[0] = h[0] - l[0]
    for i in range(1, len(c)):
        tr[i] = max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1]))
    return tr


@njit(cache=True)
def rma_nb(x, n):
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


@njit(cache=True)
def er_nb(c, n):
    out = np.full(len(c), np.nan)
    for i in range(n, len(c)):
        p = 0.0
        for k in range(i - n + 1, i + 1):
            p += abs(c[k] - c[k - 1])
        out[i] = 0.0 if p == 0 else abs(c[i] - c[i - n]) / p
    return out


@njit(cache=True)
def chan_nb(h, l, n):
    hh = np.full(len(h), np.nan); ll = np.full(len(h), np.nan)
    for i in range(n, len(h)):
        a = -1e300; b = 1e300
        for k in range(i - n, i):
            a = max(a, h[k]); b = min(b, l[k])
        hh[i] = a; ll[i] = b
    return hh, ll


def make_bars(m1):
    ny = m1["t"] - SERVER_MINUS_NY
    b5 = ny // 5
    st = np.flatnonzero(np.r_[True, b5[1:] != b5[:-1]])
    en = np.r_[st[1:], len(b5)]
    B = {"start": b5[st] * 5, "o": m1["o"][st], "h": np.maximum.reduceat(m1["h"], st),
         "l": np.minimum.reduceat(m1["l"], st), "c": m1["c"][en - 1], "n": en - st}
    c, h, l = B["c"], B["h"], B["l"]
    B["ema"] = ema_nb(c, EMA_LEN)
    B["sma"] = sma_nb(c, EMA_LEN)
    tr = tr_nb(h, l, c)
    B["atr"] = sma_nb(tr, ATR_LEN)       # simple average (K1 A)
    B["atrw"] = rma_nb(tr, ATR_LEN)      # Wilder (K1 B, third-party rebuild)
    B["er"] = er_nb(c, ER_LEN)
    B["hh"], B["ll"] = chan_nb(h, l, BRK)
    return B


# ------------------------------------------------------------ days (5.1)
def prepare(m1):
    ny = m1["t"] - SERVER_MINUS_NY
    day = ny // 1440
    tod = ny % 1440
    rth = (tod >= RTH0) & (tod < RTH0 + NMIN)
    dd, col = day[rth], (tod[rth] - RTH0)
    days = np.unique(dd)
    r = np.searchsorted(days, dd)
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
    for i, y in enumerate(ys):
        if not np.isfinite(med[y]):
            nxt = [med[z] for z in ys[i + 1:] if np.isfinite(med[z])]
            med[y] = nxt[0] if nxt else 0.0
    sp = G["sp"].copy()
    bad = ~np.isfinite(sp) | (sp <= 0)
    fill = np.array([med[y] for y in yr])[:, None] * np.ones((1, NMIN))
    sp[bad] = fill[bad]
    G["spf"] = sp
    return {"G": G, "days": days, "date": pd.to_datetime(days * 86400, unit="s"), "yr": yr, "medsp": med,
            "nzero": int(bad[np.isfinite(G["o"])].sum())}


def day_features(P, B):
    """Per valid day and boundary i: signal-bar values, ATR for the trail, both noise bands."""
    days = P["days"]; nd = len(days); G = P["G"]
    starts = B["start"]
    F = {k: np.full((nd, NB), np.nan) for k in
         ("c", "ema", "ema3", "sma", "sma1", "hh", "ll", "er", "atr", "atrw", "atrT", "atrwT")}
    F["full"] = np.zeros((nd, NB), bool)
    for d in range(nd):
        base = days[d] * 1440
        for i in range(NB):
            E = base + bnd(i)
            p = np.searchsorted(starts, E - 5)
            if p < len(starts) and starts[p] == E - 5:
                F["full"][d, i] = B["n"][p] == 5
                F["c"][d, i] = B["c"][p]
                F["ema"][d, i] = B["ema"][p]
                F["ema3"][d, i] = B["ema"][p - EMA_BACK] if p >= EMA_BACK else np.nan
                F["sma"][d, i] = B["sma"][p]
                F["sma1"][d, i] = B["sma"][p - 1] if p >= 1 else np.nan
                F["hh"][d, i] = B["hh"][p]; F["ll"][d, i] = B["ll"][p]
                F["er"][d, i] = B["er"][p]
                F["atr"][d, i] = B["atr"][p]; F["atrw"][d, i] = B["atrw"][p]
            q = np.searchsorted(starts, E - 5, side="right") - 1      # last completed bar (trail, "current ATR")
            if q >= 0:
                F["atrT"][d, i] = B["atr"][q]; F["atrwT"][d, i] = B["atrw"][q]
    # noise bands
    O = G["o"][:, 0]
    P_prev = np.full(nd, np.nan)
    for d in range(1, nd):
        row = G["c"][d - 1]
        f = np.flatnonzero(np.isfinite(row))
        if len(f):
            P_prev[d] = row[f[-1]]
    cl = np.full((nd, NB), np.nan)
    for i in range(NB):
        cl[:, i] = G["c"][:, bnd(i) - RTH0 - 1]
    mv = np.abs(cl / O[:, None] - 1)          # K1 A, percent
    mvp = np.abs(cl - O[:, None])             # K1 B, points (third-party rebuild)
    m = np.full((nd, NB), np.nan); mp = np.full((nd, NB), np.nan)
    for d in range(BAND_DAYS, nd):
        w = mv[d - BAND_DAYS:d]; wp = mvp[d - BAND_DAYS:d]
        ok = np.isfinite(w).all(0)
        m[d, ok] = w[:, ok].mean(0)
        okp = np.isfinite(wp).all(0)
        mp[d, okp] = wp[:, okp].mean(0)
    hi = np.maximum(O, P_prev)[:, None]; lo = np.minimum(O, P_prev)[:, None]
    F["up"] = hi * (1 + m); F["dn"] = lo * (1 - m)
    F["upP"] = O[:, None] + mp; F["dnP"] = O[:, None] - mp
    F["band_ok"] = np.isfinite(F["up"]).any(1)
    return F


def signals(F, variant):
    """Long/short signal flags per (day, boundary) and the 'inside' flag used for rearming."""
    c = F["c"]
    with np.errstate(invalid="ignore"):
        if variant == "alt":
            trendL = (c > F["sma"]) & (F["sma"] > F["sma1"]); trendS = (c < F["sma"]) & (F["sma"] < F["sma1"])
            bandL = c > F["upP"]; bandS = c < F["dnP"]
        else:
            trendL = (c > F["ema"]) & (F["ema"] > F["ema3"]); trendS = (c < F["ema"]) & (F["ema"] < F["ema3"])
            bandL = c > F["up"]; bandS = c < F["dn"]
            if variant in ("noband", "noband_noer"):
                ok = np.isfinite(F["up"])
                bandL = ok.copy(); bandS = ok.copy()
        brkL = c > F["hh"]; brkS = c < F["ll"]
        erok = F["er"] > ER_MIN
        if variant == "noband_noer":
            erok = np.isfinite(F["er"])
        L = trendL & brkL & erok & bandL & F["full"]
        S = trendS & brkS & erok & bandS & F["full"]
        inside = (c >= F["ll"]) & (c <= F["hh"])
        insideBand = (c >= F["dn"]) & (c <= F["up"])
    return L, S, inside, insideBand


# ------------------------------------------------------------ path (5.4, 6)
@njit(cache=True)
def walk_nb(o, h, l, sp, atrT, e, side, risk, trail):
    """One trade from entry column e. Returns exit col, reason (0 stop, 1 trail, 2 time), gross points on bid basis,
    spread paid, entry price. Long: entry ask, stops/exit on bid. Short: entry bid, stops/exit on ask."""
    if side > 0:
        entry = o[e] + sp[e]
        stop0 = entry - risk
    else:
        entry = o[e]
        stop0 = entry + risk
    stop = stop0
    ext = o[e]                     # bid extreme since entry
    for j in range(e, NMIN):
        m = RTH0 + j
        if trail and j > e and (m - 575) % 5 == 0:
            i = (m - 575) // 5
            if i < atrT.shape[0] and np.isfinite(atrT[i]):
                if side > 0:
                    stop = max(stop, ext - TRAIL_M * atrT[i])
                else:
                    stop = min(stop, ext + TRAIL_M * atrT[i])
        if not np.isfinite(o[j]):
            continue
        if j >= EXIT_COL:
            if side > 0:
                return j, 2, o[j] - o[e], sp[e], entry
            return j, 2, o[e] - o[j], sp[j], entry
        if side > 0:
            if l[j] <= stop:
                px = stop if j == e else min(stop, o[j])
                return j, 1 if stop > stop0 else 0, px - o[e], sp[e], entry
            ext = max(ext, h[j])
        else:
            ah = h[j] + sp[j]
            if ah >= stop:
                px = stop if j == e else max(stop, o[j] + sp[j])
                return j, 1 if stop < stop0 else 0, o[e] - (px - sp[j]), sp[j], entry
            ext = min(ext, l[j])
    return -1, -1, np.nan, np.nan, np.nan


@njit(cache=True)
def table_nb(o, h, l, sp, atrS, atrT, trail, out_x, out_r, out_g, out_s, out_risk):
    nd = o.shape[0]
    for d in range(nd):
        for i in range(1, 66):
            e = 575 + 5 * i - RTH0
            if not np.isfinite(o[d, e]) or not np.isfinite(atrS[d, i]) or atrS[d, i] <= 0:
                continue
            risk = STOP_M * atrS[d, i]
            for s in range(2):
                side = 1 if s == 0 else -1
                x, r, g, spc, en = walk_nb(o[d], h[d], l[d], sp[d], atrT[d], e, side, risk, trail)
                out_x[d, i, s] = x; out_r[d, i, s] = r; out_g[d, i, s] = g; out_s[d, i, s] = spc
                out_risk[d, i, s] = risk


def outcome_table(P, F, atr_kind="atr", trail=True):
    G = P["G"]; nd = len(P["days"])
    shp = (nd, NB, 2)
    T = {"x": np.full(shp, -1, np.int64), "r": np.full(shp, -1, np.int64), "g": np.full(shp, np.nan),
         "s": np.full(shp, np.nan), "risk": np.full(shp, np.nan)}
    atrS = F[atr_kind]; atrT = F[atr_kind + "T"]
    table_nb(G["o"], G["h"], G["l"], G["spf"], atrS, atrT, trail, T["x"], T["r"], T["g"], T["s"], T["risk"])
    return T


def net_r(T, slip, spread=1.0):
    return (T["g"] - spread * T["s"] - 2 * slip) / T["risk"]


# ------------------------------------------------------------ sequencing (5.3, K2)
def sequence(F, T, L, S, inside, win, rearm=True, day_mask=None):
    """Walk each valid day bar by bar. Returns list of (day, i, side_index)."""
    nd = L.shape[0]
    a, b = win
    trades = []
    for d in range(nd):
        if day_mask is not None and not day_mask[d]:
            continue
        armed = True; inpos = False; xcol = -1
        for i in range(0, 66):
            E = 575 + 5 * i
            col = E - RTH0                    # column of the minute right after the bar
            if inpos and xcol <= col - 1:
                inpos = False; armed = not rearm
            if inpos:
                continue
            if not armed:
                if inside[d, i]:
                    armed = True
                continue
            if a <= i <= b:
                side = 0 if L[d, i] else (1 if S[d, i] else -1)
                if side >= 0 and T["x"][d, i, side] >= 0:
                    trades.append((d, i, side))
                    inpos = True; xcol = T["x"][d, i, side]
    return np.array(trades, dtype=np.int64).reshape(-1, 3)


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


def boot_days(r, dayid, nruns, seed):
    """95% intervals of mean R and PF, resampling days with trades."""
    u, inv = np.unique(dayid, return_inverse=True)
    n = len(u)
    s = np.bincount(inv, r, n); cnt = np.bincount(inv, minlength=n).astype(float)
    pos = np.bincount(inv, np.where(r > 0, r, 0), n); neg = np.bincount(inv, np.where(r < 0, -r, 0), n)
    rng = np.random.default_rng(seed)
    means = np.empty(nruns); pfs = np.empty(nruns)
    for k in range(nruns):
        idx = rng.integers(0, n, n)
        means[k] = s[idx].sum() / cnt[idx].sum()
        ng = neg[idx].sum()
        pfs[k] = pos[idx].sum() / ng if ng > 0 else np.inf
    return np.percentile(means, [2.5, 97.5]), np.percentile(pfs, [2.5, 97.5])


def null_a(RA, nruns, seed):
    """RA: (n, 2) net R of each real trade's moment long and short."""
    rng = np.random.default_rng(seed)
    n = len(RA)
    out = np.empty(nruns)
    for k in range(nruns):
        out[k] = RA[np.arange(n), rng.integers(0, 2, n)].mean()
    return out


def null_b(RB, n, nruns, seed):
    """RB: (days, slots, 2) net R table for eligible days and window slots (NaN = no entry). n draws per run:
    days without replacement while n <= days (one position at a time), slot uniform among valid ones, side coin."""
    rng = np.random.default_rng(seed)
    nd, ns, _ = RB.shape
    valid = np.isfinite(RB[:, :, 0])
    vd = np.flatnonzero(valid.any(1))
    out = np.empty(nruns)
    for k in range(nruns):
        if n <= len(vd):
            dsel = rng.permutation(vd)[:n]
        else:
            dsel = rng.choice(vd, n)
        u = rng.random((n, ns)) * valid[dsel]
        col = u.argmax(1)
        side = rng.integers(0, 2, n)
        out[k] = RB[dsel, col, side].mean()
    return out


def streak(x):
    best = cur = 0
    for v in x:
        cur = cur + 1 if v < 0 else 0
        best = max(best, cur)
    return best


def no_new_high_days(r, dates):
    eq = np.cumsum(r); peak = -np.inf; last = dates[0] if len(dates) else None; best = 0
    for v, t in zip(eq, dates):
        if v > peak:
            peak = v; last = t
        else:
            best = max(best, (t - last).days)
    return best


# ------------------------------------------------------------ one market, all variants
def build(m1):
    P = prepare(m1)
    B = make_bars(m1)
    F = day_features(P, B)
    return P, B, F


def evaluate(P, F, slip, n_null, emit, periods=PERIODS, nboot=10000, keep=None):
    date = P["date"]
    TA = outcome_table(P, F, "atr", True)
    TN = outcome_table(P, F, "atr", False)
    TW = outcome_table(P, F, "atrw", True)
    L, S, inside, insideBand = signals(F, "full")
    variants = {
        "main": (TA, L, S, inside, WIN_A, True),
        "K4B_no_trail": (TN, L, S, inside, WIN_A, True),
        "K2B_rearm_band": (TA, L, S, insideBand, WIN_A, True),
        "K3B_window_alt": (TA, L, S, inside, WIN_B, True),
    }
    Lb, Sb, ib, _ = signals(F, "noband")
    variants["K5B_no_band"] = (TA, Lb, Sb, ib, WIN_A, True)
    Lc, Sc, ic, _ = signals(F, "noband_noer")
    variants["K5B_no_band_no_er"] = (TA, Lc, Sc, ic, WIN_A, True)
    Lp, Sp, ip, _ = signals(F, "alt")
    variants["K1B_alt"] = (TW, Lp, Sp, ip, WIN_B, False)
    res = {}
    for pname, (a, b) in periods.items():
        mask = np.asarray((date >= pd.Timestamp(a)) & (date <= pd.Timestamp(b))) & F["band_ok"]
        for vname, (T, Lv, Sv, iv, win, rearm) in variants.items():
            tr = sequence(F, T, Lv, Sv, iv, win, rearm, mask)
            R = net_r(T, slip)
            res[(pname, vname)] = (tr, T, R)
        # report
        emit(f"\n=== {pname} {a} .. {b}: valid days with band {int(mask.sum())} ===")
        tr, T, R = res[(pname, "main")]
        n = len(tr)
        if n == 0:
            emit("no trades"); continue
        d, i, s = tr[:, 0], tr[:, 1], tr[:, 2]
        r = R[d, i, s]
        # controls first (6)
        RA = np.stack([R[d, i, 0], R[d, i, 1]], 1)
        nA = null_a(RA, n_null, SEED_A)
        win_sl = slice(WIN_A[0], WIN_A[1] + 1)
        RB = R[mask][:, win_sl, :]
        nB = null_b(RB, n, n_null, SEED_B)
        pA, pB = pct(r.mean(), nA), pct(r.mean(), nB)
        emit(f"CONTROLS: Null A mean {nA.mean():+.4f} R (p95 {np.percentile(nA, 95):+.4f}), "
             f"sum median {np.median(nA) * n:+.1f} R, max {nA.max() * n:+.1f} R | "
             f"Null B mean {nB.mean():+.4f} R (p95 {np.percentile(nB, 95):+.4f})")
        emit(f"RULE: trades {n}, mean net R {r.mean():+.4f}, sum {r.sum():+.1f} R | percentile Null A {pA:.1f}, "
             f"Null B {pB:.1f}")
        ci_m, ci_pf = boot_days(r, d, nboot, 7)
        k = int((r > 0).sum()); wl, wh = wilson(k, n)
        emit(f"  winrate {k / n:.3f} ({wl:.3f}-{wh:.3f}); mean R CI {ci_m[0]:+.4f} .. {ci_m[1]:+.4f}; "
             f"PF {pf(r):.3f} CI {ci_pf[0]:.3f} .. {ci_pf[1]:.3f}")
        emit(f"  median trade {np.median(r):+.3f} R; avg win {r[r > 0].mean():.3f} R; avg loss {r[r < 0].mean():.3f} R")
        rs = T["r"][d, i, s]
        emit(f"  exits: initial stop {np.mean(rs == 0):.3f}, trail {np.mean(rs == 1):.3f}, 15:55 {np.mean(rs == 2):.3f}")
        stop_pts = T["risk"][d, i, s]
        cost = (T["s"][d, i, s] + 2 * slip) / stop_pts
        emit(f"  median stop {np.median(stop_pts):.2f} pt (= 1 R); costs median {np.median(cost):.3f} R per trade")
        g0 = T["g"][d, i, s] / stop_pts
        emit(f"  cost levels: none {g0.mean():+.4f}; slip 0x {((T['g'] - T['s']) / T['risk'])[d, i, s].mean():+.4f}; "
             f"2x {((T['g'] - T['s'] - 4 * slip) / T['risk'])[d, i, s].mean():+.4f}; "
             f"K7 B (spread + 0.25) {((T['g'] - T['s'] - 0.5) / T['risk'])[d, i, s].mean():+.4f}; "
             f"K7 C (0.375 per side, no spread) {((T['g'] - 0.75) / T['risk'])[d, i, s].mean():+.4f}")
        dts = date[d]
        order = np.argsort(dts.values, kind="stable")
        ro = r[order]; do = dts[order]
        top = np.sort(r)[::-1][:int(np.ceil(0.05 * n))].sum()
        emit(f"  without best 5%: {r.sum() - top:+.1f} R; longest losing streak {streak(ro)}; "
             f"longest without new high {no_new_high_days(ro, list(do))} days")
        for sd, nm in ((0, "long"), (1, "short")):
            q = r[s == sd]
            if len(q):
                emit(f"  {nm}: {len(q)} trades, mean {q.mean():+.4f} R, sum {q.sum():+.1f} R, PF {pf(q):.3f}"
                     + ("" if len(q) >= MIN_TRADES else "  (under 100: insufficient)"))
        yrs = dts.year.values
        emit("  year | trades | sum R | mean R | PF")
        for y in np.unique(yrs):
            q = r[yrs == y]
            emit(f"  {y} | {len(q)} | {q.sum():+.1f} | {q.mean():+.4f} | {pf(q):.3f}"
                 + ("" if len(q) >= MIN_TRADES else " | under 100: insufficient"))
        emit("  variants (not decisive): trades | mean R | sum R | PF")
        for vname in variants:
            if vname == "main":
                continue
            tv, Tv, Rv = res[(pname, vname)]
            if len(tv) == 0:
                emit(f"  {vname}: 0"); continue
            rv = Rv[tv[:, 0], tv[:, 1], tv[:, 2]]
            emit(f"  {vname}: {len(rv)} | {rv.mean():+.4f} | {rv.sum():+.1f} | {pf(rv):.3f}")
        if keep is not None:
            keep[pname] = dict(n=n, mean=r.mean(), sum=r.sum(), pf=pf(r), pA=pA, pB=pB, ci_m=ci_m, ci_pf=ci_pf,
                               wr=k / n, years={int(y): float(r[yrs == y].sum()) for y in np.unique(yrs)},
                               ny={int(y): int((yrs == y).sum()) for y in np.unique(yrs)})
    return res


# ------------------------------------------------------------ fake market (7)
def fake_market(ndays, seed, start=10000.0, daily_sd_frac=0.012):
    """Weekdays, 23 h of minutes (18:00-17:00 NY) from 60 Gaussian steps each; no trend, no opening effect,
    no momentum; spread 1 point."""
    rng = np.random.default_rng(seed)
    per = 1380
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
    base = tds * 1440 - 360 + SERVER_MINUS_NY      # 18:00 NY of the previous evening, in server minutes
    t = (base[:, None] + np.arange(per)[None, :]).ravel()
    return {"t": t, "o": o, "h": h, "l": l, "c": c, "sp": np.full(n, 1.0)}


def noise_check(sets, seed, n_null, ndays=1500):
    pa, pb, ns = [], [], []
    for k in range(sets):
        m1 = fake_market(ndays, seed * 1000 + k)
        P, B, F = build(m1)
        keep = {}
        evaluate(P, F, 1.0, n_null, lambda s: None, periods={"ALL": ("1900-01-01", "2100-01-01")}, nboot=200,
                 keep=keep)
        e = keep["ALL"]
        pa.append(e["pA"]); pb.append(e["pB"]); ns.append(e["n"])
        print(f"set {k:2d}: trades {e['n']}, mean {e['mean']:+.4f} R, pct Null A {e['pA']:.1f}, Null B {e['pB']:.1f}",
              flush=True)
    pa, pb = np.array(pa), np.array(pb)
    ok = (35 <= pa.mean() <= 65) and (35 <= pb.mean() <= 65) and (pa > 95).sum() <= 2 and (pb > 95).sum() <= 2
    print(f"mean percentile Null A {pa.mean():.1f} (above 95: {(pa > 95).sum()}), Null B {pb.mean():.1f} "
          f"(above 95: {(pb > 95).sum()}); median trades {np.median(ns):.0f} -> {'PASS' if ok else 'FAIL'}")
    return ok


# ------------------------------------------------------------ selftest
def selftest():
    fails = []

    def check(name, cond):
        print(("OK   " if cond else "FAIL ") + name)
        if not cond:
            fails.append(name)

    # 1 indicators against plain Python
    rng = np.random.default_rng(1)
    c = 100 + np.cumsum(rng.normal(0, 1, 300)); h = c + rng.random(300); l = c - rng.random(300)
    e = ema_nb(c, 16); ref = [c[0]]
    for v in c[1:]:
        ref.append(2 / 17 * v + 15 / 17 * ref[-1])
    check("EMA16 standard", np.allclose(e, ref))
    tr = tr_nb(h, l, c); atr = sma_nb(tr, 14)
    check("ATR simple average", np.isclose(atr[50], np.mean([max(h[k] - l[k], abs(h[k] - c[k - 1]), abs(l[k] - c[k - 1]))
                                                              for k in range(37, 51)])))
    er = er_nb(c, 20)
    check("ER20", np.isclose(er[60], abs(c[60] - c[40]) / np.sum(np.abs(np.diff(c[40:61])))))
    hh, ll = chan_nb(h, l, 8)
    check("8-bar channel excludes signal bar", np.isclose(hh[30], h[22:30].max()) and np.isclose(ll[30], l[22:30].min()))

    # 2 path, long: entry 100 (+ spread 1 = 101), risk 10 -> stop 91
    o = np.full(NMIN, 100.0); hh_ = np.full(NMIN, 100.5); ll_ = np.full(NMIN, 99.5); sp = np.full(NMIN, 1.0)
    atrT = np.full(NB, 2.0)
    e = 10                                           # 9:40
    x, r, g, s, en = walk_nb(o, hh_, ll_, sp, atrT, e, 1, 10.0, True)
    check("long without hits exits at 15:55", x == EXIT_COL and r == 2 and np.isclose(g, 0.0) and s == 1.0)
    o2 = o.copy(); h2 = hh_.copy(); l2 = ll_.copy()
    h2[12] = 120.0                                   # extreme 120 in minute 9:42
    o2[13:] = 115.0; h2[13:] = 115.5; l2[13:] = 114.5
    l2[16] = 112.0                                   # 9:46: trail after boundary 9:45 = 120 - 3.5*2 = 113 -> hit
    x, r, g, s, en = walk_nb(o2, h2, l2, sp, atrT, e, 1, 10.0, True)
    check("trail updates on the 5-minute boundary and stops at 113", x == 16 and r == 1 and np.isclose(g, 13.0))
    x, r, g, s, en = walk_nb(o2, h2, l2, sp, atrT, e, 1, 10.0, False)
    check("no trail: same path to 15:55", x == EXIT_COL and r == 2)
    o3 = o.copy(); h3 = hh_.copy(); l3 = ll_.copy()
    o3[20] = 85.0; l3[20] = 84.0; h3[20] = 86.0     # gap below stop 91
    x, r, g, s, en = walk_nb(o3, h3, l3, sp, atrT, e, 1, 10.0, False)
    check("gap through the stop fills at the open", x == 20 and r == 0 and np.isclose(g, -15.0))
    l4 = ll_.copy(); l4[e] = 90.0
    x, r, g, s, en = walk_nb(o, hh_, l4, sp, atrT, e, 1, 10.0, True)
    check("stop inside the entry minute fills at the stop", x == e and r == 0 and np.isclose(g, -9.0))
    # 3 short on ask: entry bid 100, risk 10 -> stop 110 on ask; bid high 109.2 + spread 1 = 110.2 -> hit
    h5 = hh_.copy(); h5[30] = 109.2
    x, r, g, s, en = walk_nb(o, h5, ll_, sp, atrT, e, -1, 10.0, False)
    check("short stop triggers on ask (bid + spread)", x == 30 and r == 0 and np.isclose(g, -9.0) and s == 1.0)
    h6 = hh_.copy(); h6[30] = 108.9
    x, r, g, s, en = walk_nb(o, h6, ll_, sp, atrT, e, -1, 10.0, False)
    check("short not stopped when ask stays below the stop", x == EXIT_COL)

    # 4 sequencing and rearm (K2 A)
    nd = 2
    T = {"x": np.full((nd, NB, 2), -1, np.int64)}
    L = np.zeros((nd, NB), bool); S = np.zeros((nd, NB), bool); inside = np.zeros((nd, NB), bool)
    for i in range(1, 66):
        T["x"][:, i, :] = 575 + 5 * i - RTH0 + 3       # each trade exits 3 minutes after entry
    L[0, 2] = True; L[0, 3] = True; L[0, 4] = True; inside[0, 4] = False; inside[0, 5] = True; L[0, 6] = True
    L[1, 1] = True
    tr = sequence(None, T, L, S, inside, WIN_A, True)
    got = [tuple(t) for t in tr]
    check("rearm: signals right after an exit are skipped until an inside close; new day resets",
          got == [(0, 2, 0), (0, 6, 0), (1, 1, 0)])
    check("rearm: entry after the inside close", (0, 6, 0) in got and (0, 3, 0) not in got and (0, 4, 0) not in got)
    tr2 = sequence(None, T, L, S, inside, WIN_A, False)
    check("no rearm (third-party rebuild): re-entry on the next signal while flat", (0, 3, 0) in [tuple(t) for t in tr2])
    Lw = np.zeros((1, NB), bool); Lw[0, 0] = True; Lw[0, 65] = True
    Tw = {"x": np.full((1, NB, 2), 300, np.int64)}
    check("window K3 A: no entry at 9:35 or 15:00", len(sequence(None, Tw, Lw, np.zeros_like(Lw), np.zeros_like(Lw),
                                                                   WIN_A, True)) == 0)
    check("window K3 B: entry at 15:00", len(sequence(None, Tw, Lw, np.zeros_like(Lw), np.zeros_like(Lw),
                                                      WIN_B, True)) == 1)

    # 5 noise band and features on a synthetic market (full pipeline)
    m1 = fake_market(40, 3)
    P, B, F = build(m1)
    d = 20; i = 10
    G = P["G"]
    O = G["o"][d, 0]; Pp = G["c"][d - 1][np.isfinite(G["c"][d - 1])][-1]
    mv = [abs(G["c"][k, bnd(i) - RTH0 - 1] / G["o"][k, 0] - 1) for k in range(d - 14, d)]
    check("noise band: max(O, P) x (1 + m) over the previous 14 sessions",
          np.isclose(F["up"][d, i], max(O, Pp) * (1 + np.mean(mv))) and np.isclose(F["dn"][d, i], min(O, Pp) * (1 - np.mean(mv))))
    check("noise band needs 14 previous sessions", not F["band_ok"][13] and F["band_ok"][14])
    p = np.searchsorted(B["start"], P["days"][d] * 1440 + bnd(i) - 5)
    check("signal bar = 5-minute bar ending at the boundary", np.isclose(F["c"][d, i], G["c"][d, bnd(i) - RTH0 - 1])
          and B["n"][p] == 5 and np.isclose(F["ema3"][d, i], B["ema"][p - 3]))
    check("EMA runs through the night (bars per day > 78)", np.median(np.bincount((B["start"] // 1440 -
                                                                                   B["start"].min() // 1440))) > 200)
    T = outcome_table(P, F, "atr", True)
    k = (d, 10, 0)
    x, r, g, s, en = walk_nb(G["o"][d], G["h"][d], G["l"][d], G["spf"][d], F["atrT"][d], bnd(10) - RTH0, 1,
                             2 * F["atr"][d, 10], True)
    check("table equals a direct walk", T["x"][k] == x and np.isclose(T["g"][k], g))
    check("R = 2 x ATR of the signal bar", np.isclose(T["risk"][k], 2 * F["atr"][d, 10]))
    print("SELFTEST", "PASS" if not fails else f"FAIL ({len(fails)})")
    return not fails


# ------------------------------------------------------------ data check (8)
def datacheck(path):
    m1 = load_mt5(path)
    P = prepare(m1)
    B = make_bars(m1)
    print(f"file {os.path.basename(path)}: {len(m1['t'])} minute bars, server time "
          f"{pd.to_datetime(m1['t'][0] * 60, unit='s')} to {pd.to_datetime(m1['t'][-1] * 60, unit='s')}")
    yr = P["yr"]; G = P["G"]
    raw_sp = m1["sp"] / POINT
    tyear = pd.to_datetime(m1["t"] * 60, unit="s").year.values
    print("year | valid days | first valid day | RTH minutes with empty/zero spread | median raw SPREAD value | "
          "median spread (pt) | median 5-min bars per valid day")
    bday = B["start"] // 1440
    cnt = np.bincount(bday - bday.min())
    for y in np.unique(yr):
        sel = yr == y
        s = G["sp"][sel]; fin = np.isfinite(G["o"][sel])
        z = (~np.isfinite(s) | (s <= 0))[fin].mean()
        rs = raw_sp[(tyear == y) & (raw_sp > 0)]
        nb = cnt[P["days"][sel] - bday.min()]
        print(f"{y} | {sel.sum()} | {P['date'][sel][0].date()} | {z:.3f} | {np.median(rs) if len(rs) else np.nan:.0f} | "
              f"{P['medsp'][y]:.2f} | {np.median(nb):.0f}")


# ------------------------------------------------------------ main
def real_run(a):
    os.makedirs(a.out, exist_ok=True)
    fn = os.path.join(a.out, f"run01_{a.market}.txt")
    f = open(fn, "w", encoding="utf-8")

    def emit(s):
        print(s, flush=True); f.write(s + "\n")
    slip = SLIP_BY_MARKET[a.market]
    m1 = load_mt5(a.csv)
    P, B, F = build(m1)
    emit(f"Test Y run 01, {a.market}, slippage {slip} pt per side, spread from data, nulls {a.n} runs, seeds 41/42")
    emit(f"valid days {len(P['days'])}, {P['date'][0].date()} .. {P['date'][-1].date()}")
    keep = {}
    res = evaluate(P, F, slip, a.n, emit, keep=keep)
    emit("\n=== VERDICT (decisive periods P1 and P2, K6 C) ===")
    for p in DECISIVE:
        e = keep.get(p)
        if not e:
            emit(f"{p}: no trades"); continue
        if e["n"] < MIN_TRADES:
            emit(f"{p}: {e['n']} trades, insufficient"); continue
        c1 = e["ci_pf"][1] < CLAIM_PF; c2 = e["ci_m"][1] < CLAIM_R
        c3 = not (e["pA"] > 95 and e["pB"] > 95)
        bad_years = [y for y in e["years"] if e["ny"][y] >= MIN_TRADES and e["years"][y] <= 0]
        c4 = len(bad_years) > 0
        emit(f"{p}: C1 PF {e['pf']:.3f} (CI up {e['ci_pf'][1]:.3f} vs 1.40) {'FALSIFIED' if c1 else 'stands'}; "
             f"C2 mean {e['mean']:+.4f} (CI up {e['ci_m'][1]:+.4f} vs +0.193) {'FALSIFIED' if c2 else 'stands'}; "
             f"C3 pct A {e['pA']:.1f} B {e['pB']:.1f} {'FALSIFIED' if c3 else 'stands'}; "
             f"C4 years <= 0: {bad_years} {'FALSIFIED' if c4 else 'stands'}")
    tr, T, R = res[("P1", "main")]
    rows = []
    for p in ("P1", "P2"):
        tr, T, R = res[(p, "main")]
        for d, i, s in tr:
            rows.append({"period": p, "date": P["date"][d].date(), "entry_ny": f"{bnd(i) // 60:02d}:{bnd(i) % 60:02d}",
                         "side": "long" if s == 0 else "short", "risk_pt": T["risk"][d, i, s],
                         "gross_pt": T["g"][d, i, s], "spread_pt": T["s"][d, i, s],
                         "exit_ny": f"{(RTH0 + T['x'][d, i, s]) // 60:02d}:{(RTH0 + T['x'][d, i, s]) % 60:02d}",
                         "exit": ["stop", "trail", "15:55"][T["r"][d, i, s]], "net_r": R[d, i, s]})
    pd.DataFrame(rows).to_csv(os.path.join(a.out, f"trades_{a.market}.csv"), index=False)
    f.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="?")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--noise", action="store_true")
    ap.add_argument("--datacheck", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--market", default="USTEC")
    ap.add_argument("--sets", type=int, default=24)
    ap.add_argument("--first", type=int, default=0)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--n", type=int, default=None)
    ap.add_argument("--out", default="results")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if a.noise:
        ok = noise_check(a.sets, a.seed, a.n or 2000)
        sys.exit(0 if ok else 1)
    if a.datacheck:
        datacheck(a.csv); return
    if a.run:
        a.n = a.n or N_NULL
        real_run(a); return
    ap.print_help()


if __name__ == "__main__":
    main()
