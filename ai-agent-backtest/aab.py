#!/usr/bin/env python3
"""
aab.py · Nullius Research
Measurement script for the AI-agent backtest test (ten prompts to an AI coding agent in a charting platform).
Hypothesis: hypothese-ai-agent-backtest-v1.1.md plus v1.2 (rules per strategy) and v1.3 (strategy 4 fill,
noise check on 100 sets), approved 29 Nov 2026. Choices K1 A (intent), K2 A (prior-day bar allowed as
"previous bar" in strategy 2), K3 A (RTH bars only), 4 A, 7 A.

Usage:
    python aab.py --selftest                         hand-made cases for the path simulator and the rules
    python aab.py --noise [--sets 100] [--n 10000]   noise check (v1.3), seed 7
    (real runs: added after the data update, v1.2 section 5.2 and 5.3)

Signals are deterministic code. No language model touches price data.
All fixed choices are constants below and come from the hypothesis. Nothing changes after run 01.
"""
import argparse
import sys
import time

import numpy as np
import pandas as pd

# ------------------------------------------------------------ fixed choices
SEED_NULL = 40          # v1.1 section 5
N_NULL = 10000
SEED_NOISE = 7          # v1.1 section 6
NOISE_SETS = 100        # v1.3 (was 24 in v1.1 section 6)
MAX_OVER = {24: 3, 100: 10}   # most sets allowed above percentile 95 (v1.1: 3 of 24; v1.3: 10 of 100)
RTH_LEN = 390           # 09:30-16:00 New York, minutes
BARS5 = 78              # 5-minute bars per session
RTH_START_SERVER = 16 * 60 + 30   # 09:30 New York = 16:30 server time (NY + 7), as test R
MIN_SESSION_FRAC = 0.9  # as test R

# costs (v1.1 section 5)
SLIP = {"US500": 0.25, "USTEC": 1.0}          # points per side, plus spread at the entry minute
COST_EURUSD = 0.00012                          # 1.2 pip round trip
COST_XAU = 0.40                                # USD per ounce round trip
COST_BTC_PCT = 0.12                            # percent round trip

# noise markets [implementation choice: fixed round volatility per market, as in earlier tests;
# no real price file is read for the noise check]
NOISE = {
    "index": dict(start=4000.0, vol=0.20, spread=1.0, night=0.3, tickvol=100.0),
    "EURUSD": dict(start=1.15, vol=0.08, bars_per_year=6240),
    "XAUUSD": dict(start=1800.0, vol=0.15, bars_per_year=5900),
    "BTCUSDT": dict(start=30000.0, vol=0.60, bars_per_year=2190),
}
# PV length in bars per market (v1.2 section 2) [geverifieerd, berekend; trading days / bars, rounded]
NOISE_LEN = {"index_days": 1925, "EURUSD": 69600, "XAUUSD": 51000, "BTCUSDT": 12600}


# ------------------------------------------------------------ indicators (as the platform defines them)
def _ewm(x, alpha, n):
    """Recursive average seeded with the simple mean of the first n values (the platform definition of EMA and RMA)."""
    x = np.asarray(x, float)
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    seed = x[:n].mean()
    s = pd.Series(np.r_[seed, x[n:]]).ewm(alpha=alpha, adjust=False).mean().values
    out[n - 1:] = s
    return out


def ema(x, n):
    return _ewm(x, 2.0 / (n + 1), n)


def rma(x, n):
    return _ewm(x, 1.0 / n, n)


def sma(x, n):
    return pd.Series(x).rolling(n).mean().values


def stdev_pop(x, n):
    return pd.Series(x).rolling(n).std(ddof=0).values


def true_range(h, l, c):
    pc = np.r_[np.nan, c[:-1]]
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    tr[0] = h[0] - l[0]
    return tr


def atr(h, l, c, n=14):
    return rma(true_range(h, l, c), n)


def rsi(c, n):
    d = np.diff(c, prepend=np.nan)
    d[0] = 0.0
    up = rma(np.maximum(d, 0.0), n)
    dn = rma(np.maximum(-d, 0.0), n)
    with np.errstate(divide="ignore", invalid="ignore"):
        r = 100.0 - 100.0 / (1.0 + up / dn)
    r = np.where(dn == 0, 100.0, r)
    r = np.where((up == 0) & (dn > 0), 0.0, r)
    r[np.isnan(up) | np.isnan(dn)] = np.nan
    return r


def supertrend(h, l, c, factor=3.0, n=10):
    """Supertrend as the platform defines it: direction -1 = bullish, +1 = bearish."""
    a = atr(h, l, c, n)
    src = (h + l) / 2.0
    N = len(c)
    up = src + factor * a
    lo = src - factor * a
    st = np.full(N, np.nan)
    dr = np.full(N, np.nan)
    pu = pl = np.nan
    pst = np.nan
    for i in range(N):
        if np.isnan(a[i]):
            continue
        u, lw = up[i], lo[i]
        if not np.isnan(pl):
            lw = lw if (lw > pl or c[i - 1] < pl) else pl
            u = u if (u < pu or c[i - 1] > pu) else pu
        if i == 0 or np.isnan(a[i - 1]):
            d = 1.0
        elif pst == pu:
            d = -1.0 if c[i] > u else 1.0
        else:
            d = 1.0 if c[i] < lw else -1.0
        s = lw if d == -1.0 else u
        st[i], dr[i] = s, d
        pu, pl, pst = u, lw, s
    return st, dr


def macd(c, f=12, s=26, sig=9):
    m = ema(c, f) - ema(c, s)
    out = np.full(len(c), np.nan)
    ok = ~np.isnan(m)
    if ok.sum() >= sig:
        out[ok] = ema(m[ok], sig)
    return m, out


def cross_over(a, b):
    a1, b1 = np.r_[np.nan, a[:-1]], np.r_[np.nan, b[:-1]]
    return (a > b) & (a1 <= b1)


def cross_under(a, b):
    a1, b1 = np.r_[np.nan, a[:-1]], np.r_[np.nan, b[:-1]]
    return (a < b) & (a1 >= b1)


def rolling_max(x, n):
    return pd.Series(x).rolling(n).max().values


def rolling_min(x, n):
    return pd.Series(x).rolling(n).min().values


# ------------------------------------------------------------ intraday market (indices)
class Intraday:
    """Sessions of 390 minute bars, 09:30-16:00 New York. Arrays shape (D, 390); 5-minute bars (D, 78)."""

    def __init__(self, o, h, l, c, v, sp, days, name):
        self.o, self.h, self.l, self.c, self.v, self.sp = o, h, l, c, v, sp
        self.days = pd.DatetimeIndex(days)
        self.name = name
        D = o.shape[0]
        r = lambda a: a.reshape(D, BARS5, 5)
        self.o5 = r(o)[:, :, 0]
        self.h5 = r(h).max(axis=2)
        self.l5 = r(l).min(axis=2)
        self.c5 = r(c)[:, :, 4]
        self.v5 = r(v).sum(axis=2)
        # price points for signal exits: P[d, m] = open of minute m, P[d, 390] = close of minute 389
        self.P = np.concatenate([o, c[:, -1:]], axis=1)
        # flat 5-minute series over RTH bars only (K3 A)
        self.fo, self.fh, self.fl, self.fc = (a.ravel() for a in (self.o5, self.h5, self.l5, self.c5))
        hlc3 = (self.h5 + self.l5 + self.c5) / 3.0
        cv = np.cumsum(self.v5, axis=1)
        with np.errstate(divide="ignore", invalid="ignore"):
            vw = np.cumsum(hlc3 * self.v5, axis=1) / cv
        vw[cv == 0] = np.nan
        self.vwap = vw.ravel()           # session VWAP, resets on the 09:30 bar


def sim_intraday(mk, d, m0, px, dr, stop, tgt, stop_only_first):
    """Path minute by minute from minute m0 to 389 of day d. Stop and target in one minute: stop.
    stop_only_first: in minute m0 only the stop counts (v1.2 section 1.4). Gap through a level: fill at the open.
    Returns (exit minute, exit price, reason)."""
    o, h, l = mk.o[d, m0:], mk.h[d, m0:], mk.l[d, m0:]
    if dr > 0:
        hs, ht = l <= stop, h >= tgt
    else:
        hs, ht = h >= stop, l <= tgt
    if stop_only_first and len(ht):
        ht = ht.copy()
        ht[0] = False
    hit = hs | ht
    if not hit.any():
        return RTH_LEN - 1, mk.c[d, -1], "eod"
    k = int(np.argmax(hit))
    if hs[k]:
        p = min(o[k], stop) if dr > 0 else max(o[k], stop)
        if stop_only_first and k == 0:
            p = stop          # entry inside minute m0, the open is before the entry
        return m0 + k, p, "stop"
    p = max(o[k], tgt) if dr > 0 else min(o[k], tgt)
    return m0 + k, p, "target"


def _bracket_pair(mk, d, m0, px, dr, sd, td, stop_only_first):
    """Real trade and its mirror (same entry, same distances, other direction) for the coin-flip control."""
    res = {}
    for s in (1, -1):
        st, tg = px - s * sd, px + s * td
        em, ep, why = sim_intraday(mk, d, m0, px, s, st, tg, stop_only_first)
        res[s] = (em, ep, why, s * (ep - px))
    return res


def index_cost(mk, d, m):
    return mk.sp[d, m] + 2 * SLIP_FOR[mk.name]


S4_FILL = "minute_close"   # v1.3 (choice 4 A, 29 Nov 2026); "level" = v1.2
SLIP_FOR = dict(SLIP)
SLIP_FOR["NOISE"] = 0.25


# ------------------------------------------------------------ strategies 1-4 (indices, 5 minutes)
def _keep(mk, d, day_from, day_to):
    if day_from is None:
        return True
    t = mk.days[d]
    return (t >= day_from) and (t <= day_to)


def strat1(mk, day_from=None, day_to=None):
    """Opening range 30 min + VWAP + EMA 20/50, stop 1.25 ATR, target 1.5R, out at the 15:55 close."""
    e20, e50 = ema(mk.fc, 20), ema(mk.fc, 50)
    a14 = atr(mk.fh, mk.fl, mk.fc, 14)
    D = mk.o.shape[0]
    out = []
    for d in range(D):
        if not _keep(mk, d, day_from, day_to):
            continue
        orh, orl = mk.h5[d, :6].max(), mk.l5[d, :6].min()
        for k in range(6, 72):                  # bars opening 10:00 ... 15:25
            g = d * BARS5 + k
            c, c1 = mk.fc[g], mk.fc[g - 1]
            if np.isnan(a14[g]) or np.isnan(e50[g]) or np.isnan(mk.vwap[g]):
                continue
            lng = c > orh and c1 <= orh and c > mk.vwap[g] and e20[g] > e50[g]
            sht = c < orl and c1 >= orl and c < mk.vwap[g] and e20[g] < e50[g]
            if lng or sht:
                dr = 1 if lng else -1
                m0 = (k + 1) * 5
                px = mk.o[d, m0]
                sd = 1.25 * a14[g]
                pair = _bracket_pair(mk, d, m0, px, dr, sd, 1.5 * sd, True)
                out.append(_row(mk, d, m0, px, dr, sd, pair, index_cost(mk, d, m0)))
                break                            # at most one trade per day
    return pd.DataFrame(out)


def strat2(mk, day_from=None, day_to=None):
    """VWAP + EMA 9 (prompt 2, rules of test N on 5 minutes). Exit on a close through EMA 9, at the next open;
    always out at the close of the 15:55 bar. Previous bar may be yesterday's last bar (K2 A)."""
    e9 = ema(mk.fc, 9)
    c, vw = mk.fc, mk.vwap
    N = len(c)
    out = []
    pos, ent = 0, None
    for g in range(1, N):
        d, k = divmod(g, BARS5)
        if pos != 0:
            exit_m = None
            if k == BARS5 - 1:
                exit_m = RTH_LEN                 # close of the 15:55 bar
            elif (pos > 0 and c[g] < e9[g]) or (pos < 0 and c[g] > e9[g]):
                exit_m = (k + 1) * 5             # open of the next bar
            if exit_m is not None:
                dd, m0, px, dr = ent
                xp = mk.P[dd, exit_m]
                if _keep(mk, dd, day_from, day_to):
                    out.append(dict(day=dd, m0=m0, px=px, dir=dr, xm=exit_m, xp=xp,
                                    gross=dr * (xp - px), cost=index_cost(mk, dd, m0), hold=exit_m - m0,
                                    why="eod" if exit_m == RTH_LEN else "ema"))
                pos = 0
            continue                             # no entry on a bar where a position was open at the close
        if k == BARS5 - 1 or np.isnan(e9[g]) or np.isnan(vw[g]) or np.isnan(vw[g - 1]):
            continue
        lng = c[g] > vw[g] and c[g] > e9[g] and c[g - 1] < vw[g - 1]
        sht = c[g] < vw[g] and c[g] < e9[g] and c[g - 1] > vw[g - 1]
        if lng or sht:
            pos = 1 if lng else -1
            m0 = (k + 1) * 5
            ent = (d, m0, mk.o[d, m0], pos)
    df = pd.DataFrame(out)
    if len(df):
        df["net"] = df["gross"] - df["cost"]
    return df


def strat3(mk, day_from=None, day_to=None):
    """Bollinger re-entry + RSI(2), EMA 50 and VWAP filter, entry on the close of the signal bar,
    target 0.75 ATR, stop 1.5 ATR, out at the 15:55 close."""
    c = mk.fc
    basis, sd = sma(c, 20), stdev_pop(c, 20) * 2.0
    ub, lb = basis + sd, basis - sd
    e50 = ema(c, 50)
    r2 = rsi(c, 2)
    a14 = atr(mk.fh, mk.fl, c, 14)
    xo_l = cross_over(c, lb)
    xu_u = cross_under(c, ub)
    D = mk.o.shape[0]
    out = []
    for d in range(D):
        keep = _keep(mk, d, day_from, day_to)
        free_from = -1                          # minute from which a new entry is allowed
        if not keep:
            continue
        for k in range(3, 75):                  # bars opening 09:45 ... 15:40
            g = d * BARS5 + k
            m_close = k * 5 + 4
            if m_close < free_from:
                continue
            if np.isnan(a14[g]) or np.isnan(e50[g]) or np.isnan(mk.vwap[g]) or np.isnan(r2[g]) or np.isnan(lb[g]):
                continue
            lng = c[g] > e50[g] and c[g] < mk.vwap[g] and xo_l[g] and r2[g] < 40
            sht = c[g] < e50[g] and c[g] > mk.vwap[g] and xu_u[g] and r2[g] > 60
            if not (lng or sht):
                continue
            dr = 1 if lng else -1
            px = c[g]
            sdist, tdist = 1.5 * a14[g], 0.75 * a14[g]
            m0 = m_close + 1
            pair = _bracket_pair(mk, d, m0, px, dr, sdist, tdist, False)
            out.append(_row(mk, d, m0, px, dr, sdist, pair, index_cost(mk, d, m_close)))
            free_from = pair[dr][0]             # flat again at the close of the exit minute
    return pd.DataFrame(out)


def strat4(mk, day_from=None, day_to=None):
    """Opening range of the 09:30 bar, buy stop at its high / sell stop at its low between 09:35 and 11:00,
    stop the other side, target 2x the range height, out at the 15:55 close."""
    D = mk.o.shape[0]
    out = []
    skipped_both = 0
    for d in range(D):
        if not _keep(mk, d, day_from, day_to):
            continue
        orh, orl = mk.h5[d, 0], mk.l5[d, 0]
        hgt = orh - orl
        if not hgt > 0:
            continue
        hh, ll = mk.h[d, 5:90] >= orh, mk.l[d, 5:90] <= orl
        any_ = hh | ll
        if not any_.any():
            continue
        k = int(np.argmax(any_))
        m0 = 5 + k
        if hh[k] and ll[k]:
            # both sides in one minute (v1.3): the side nearer to the open of that minute came first;
            # the trade is then stopped in that same minute (stop-only rule of the entry minute)
            skipped_both += 1
            up_first = (orh - mk.o[d, m0]) <= (mk.o[d, m0] - orl)
        else:
            up_first = bool(hh[k])
        dr = 1 if up_first else -1
        if S4_FILL == "level" or (hh[k] and ll[k]):
            # fill at the stop level (or the open if beyond); in the entry minute only the stop counts
            px = max(mk.o[d, m0], orh) if dr > 0 else min(mk.o[d, m0], orl)
            sd = px - orl if dr > 0 else orh - px
            pair = _bracket_pair(mk, d, m0, px, dr, sd, 2.0 * hgt, True)
        else:
            # v1.3 proposal A: fill at the close of the minute in which the level was touched,
            # path from the next minute (removes the gift of a fill exactly at the level)
            px = mk.c[d, m0]
            sd = px - orl if dr > 0 else orh - px
            pair = _bracket_pair(mk, d, m0 + 1, px, dr, sd, 2.0 * hgt, False)
        out.append(_row(mk, d, m0, px, dr, sd, pair, index_cost(mk, d, m0)))
    df = pd.DataFrame(out)
    df.attrs["both_sides"] = skipped_both
    return df


def _row(mk, d, m0, px, dr, sd, pair, cost):
    em, ep, why, g = pair[dr]
    return dict(day=d, m0=m0, px=px, dir=dr, sd=sd, xm=em, xp=ep, why=why, gross=g, cost=cost,
                net=g - cost, g_long=pair[1][3], g_short=pair[-1][3])


# ------------------------------------------------------------ bar markets (EURUSD, gold, BTC)
class Bars:
    """Coarse bars (signal timeframe) with a finer path. fs[i] = first fine bar of coarse bar i."""

    def __init__(self, o, h, l, c, t, fo, fh, fl, fc, fs, name):
        self.o, self.h, self.l, self.c = o, h, l, c
        self.t = pd.DatetimeIndex(t)
        self.fo, self.fh, self.fl, self.fc = fo, fh, fl, fc
        self.fs = np.asarray(fs, int)
        self.name = name


def sim_bars(mk, f0, dr, stop, tgt):
    """Fine path from fine bar f0 (entry at its open). Stop and target in one fine bar: stop. Gap: fill at the open.
    End of data: out at the last close."""
    n = len(mk.fc)
    f = f0
    step = 512
    while f < n:
        g = min(n, f + step)
        o, h, l = mk.fo[f:g], mk.fh[f:g], mk.fl[f:g]
        if dr > 0:
            hs, ht = l <= stop, h >= tgt
        else:
            hs, ht = h >= stop, l <= tgt
        hit = hs | ht
        if hit.any():
            k = int(np.argmax(hit))
            if hs[k]:
                p = min(o[k], stop) if dr > 0 else max(o[k], stop)
                return f + k, p, "stop"
            p = max(o[k], tgt) if dr > 0 else min(o[k], tgt)
            return f + k, p, "target"
        f = g
        step *= 2
    return n - 1, mk.fc[-1], "end"


def bar_cost(mk, px):
    if mk.name == "EURUSD":
        return COST_EURUSD
    if mk.name == "XAUUSD":
        return COST_XAU
    return COST_BTC_PCT          # percent units for BTC


def _bar_trades(mk, sig, stop_of, tdist_of, t_from=None, t_to=None):
    """Sequential trades: signal on coarse bar i (sig[i] = +1/-1/0), entry at the open of bar i+1.
    A signal counts only if no position is open at the close of bar i."""
    out = []
    free_fine = -1               # fine index from which the position is flat
    n = len(mk.c)
    idx = np.flatnonzero(sig != 0)
    for i in idx:
        if i + 1 >= n:
            break
        f0 = mk.fs[i + 1]
        if f0 <= free_fine:      # exit fine bar must lie inside or before bar i
            continue
        if t_from is not None and not (t_from <= mk.t[i + 1] <= t_to):
            continue
        dr = int(sig[i])
        px = mk.fo[f0]
        st = stop_of(i, dr, px)
        sd = (px - st) * dr
        if not sd > 0:
            continue             # stop on the wrong side of the entry (v1.2 section 1.3)
        td = tdist_of(i, dr, px, sd)
        if td is None:
            continue
        pair = {}
        for s in (1, -1):
            fx, xp, why = sim_bars(mk, f0, s, px - s * sd, px + s * td)
            g = s * (xp - px)
            if mk.name == "BTCUSDT":
                g = g / px * 100.0
            pair[s] = (fx, xp, why, g)
        fx, xp, why, g = pair[dr]
        cost = bar_cost(mk, px)
        sdu = sd / px * 100.0 if mk.name == "BTCUSDT" else sd
        out.append(dict(i=i, t=mk.t[i + 1], f0=f0, px=px, dir=dr, sd=sdu, xf=fx, xp=xp, why=why,
                        gross=g, cost=cost, net=g - cost, g_long=pair[1][3], g_short=pair[-1][3]))
        free_fine = fx           # flat after the exit fine bar (re-entry from the next coarse close)
        # a signal on coarse bar j needs fs[j+1] > fx, i.e. the exit happened inside or before bar j
    return pd.DataFrame(out)


def strat6(mk, t_from=None, t_to=None):
    st, dr = supertrend(mk.h, mk.l, mk.c, 3.0, 10)
    e200 = ema(mk.c, 200)
    d1 = np.r_[np.nan, dr[:-1]]
    sig = np.zeros(len(mk.c), int)
    sig[(dr == -1) & (d1 == 1) & (mk.c > e200)] = 1
    sig[(dr == 1) & (d1 == -1) & (mk.c < e200)] = -1
    return _bar_trades(mk, sig, lambda i, d, px: st[i], lambda i, d, px, sd: 1.5 * sd, t_from, t_to)


def strat7(mk, t_from=None, t_to=None):
    c = mk.c
    e20, e50, e200 = ema(c, 20), ema(c, 50), ema(c, 200)
    r14 = rsi(c, 14)
    a14 = atr(mk.h, mk.l, c, 14)
    sig = np.zeros(len(c), int)
    ok = ~np.isnan(e200) & ~np.isnan(a14) & ~np.isnan(r14)
    sig[ok & (c > e200) & (e50 > e200) & (r14 > 50) & cross_over(c, e20)] = 1
    sig[ok & (c < e200) & (e50 < e200) & (r14 < 50) & cross_under(c, e20)] = -1
    return _bar_trades(mk, sig, lambda i, d, px: px - d * 1.5 * a14[i],
                       lambda i, d, px, sd: 2.0 * sd, t_from, t_to)


def strat8(mk, t_from=None, t_to=None):
    c = mk.c
    e9, e21, e200 = ema(c, 9), ema(c, 21), ema(c, 200)
    lo10, hi10 = rolling_min(mk.l, 10), rolling_max(mk.h, 10)
    sig = np.zeros(len(c), int)
    ok = ~np.isnan(e200)
    sig[ok & cross_over(e9, e21) & (c > e200)] = 1
    sig[ok & cross_under(e9, e21) & (c < e200)] = -1
    return _bar_trades(mk, sig, lambda i, d, px: lo10[i] if d > 0 else hi10[i],
                       lambda i, d, px, sd: 2.0 * sd, t_from, t_to)


def strat9(mk, t_from=None, t_to=None):
    c = mk.c
    e50, e200 = ema(c, 50), ema(c, 200)
    a14 = atr(mk.h, mk.l, c, 14)
    ph = np.r_[np.nan, rolling_max(mk.h, 20)[:-1]]
    pl = np.r_[np.nan, rolling_min(mk.l, 20)[:-1]]
    sig = np.zeros(len(c), int)
    ok = ~np.isnan(e200) & ~np.isnan(a14) & ~np.isnan(ph)
    sig[ok & (e50 > e200) & (c > e50) & cross_over(c, ph)] = 1
    sig[ok & (e50 < e200) & (c < e50) & cross_under(c, pl)] = -1
    return _bar_trades(mk, sig, lambda i, d, px: px - d * 2.5 * a14[i],
                       lambda i, d, px, sd: 4.0 * a14[i], t_from, t_to)


def strat10(mk, t_from=None, t_to=None):
    c = mk.c
    m, s = macd(c)
    e200 = ema(c, 200)
    sig = np.zeros(len(c), int)
    ok = ~np.isnan(e200) & ~np.isnan(s)
    sig[ok & cross_over(m, s) & (m < 0) & (s < 0) & (c > e200)] = 1
    sig[ok & cross_under(m, s) & (m > 0) & (s > 0) & (c < e200)] = -1

    def tdist(i, d, px, sd):
        return None if sd < 0.005 * px else 1.5 * sd
    return _bar_trades(mk, sig, lambda i, d, px: e200[i], tdist, t_from, t_to)


STRATS = {1: ("US500", strat1), 2: ("US500", strat2), 3: ("USTEC", strat3), 4: ("USTEC", strat4),
          6: ("EURUSD", strat6), 7: ("XAUUSD", strat7), 8: ("XAUUSD", strat8),
          9: ("BTCUSDT", strat9), 10: ("BTCUSDT", strat10)}


# ------------------------------------------------------------ control groups
def null_coin(tr, nruns=N_NULL, seed=SEED_NULL):
    """Coin flip: same entries, random direction, mirrored stop and target at the same distances, same costs."""
    rng = np.random.default_rng(seed)
    gl, gs, cost = tr["g_long"].values, tr["g_short"].values, tr["cost"].values
    n = len(gl)
    out = np.empty(nruns)
    for a in range(0, nruns, 500):
        b = min(nruns, a + 500)
        bit = rng.random((b - a, n)) < 0.5
        out[a:b] = (np.where(bit, gl, gs) - cost).mean(axis=1)
    return out


def null_hold(mk, tr, nruns=N_NULL, seed=SEED_NULL):
    """Strategy 2: same entries, random direction, holding times of the real trades shuffled, capped at 15:55 close."""
    rng = np.random.default_rng(seed)
    d, m0 = tr["day"].values, tr["m0"].values
    px, cost, hold = tr["px"].values, tr["cost"].values, tr["hold"].values
    n = len(d)
    out = np.empty(nruns)
    for r in range(nruns):
        hsh = rng.permutation(hold)
        xm = np.minimum(m0 + hsh, RTH_LEN)
        s = np.where(rng.random(n) < 0.5, 1.0, -1.0)
        out[r] = (s * (mk.P[d, xm] - px) - cost).mean()
    return out


def pct(real_mean, null):
    lt = (null < real_mean).mean() * 100
    eq = (null == real_mean).mean() * 100
    return lt + 0.5 * eq


# ------------------------------------------------------------ noise markets
def noise_intraday(rng, ndays, substeps_per_bar):
    p = NOISE["index"]
    per_min = substeps_per_bar // 5
    sd_sub = p["vol"] / np.sqrt(252 * RTH_LEN * per_min)
    sd_night = p["vol"] / np.sqrt(252) * p["night"]
    px = p["start"]
    O = np.empty((ndays, RTH_LEN)); H = np.empty_like(O); L = np.empty_like(O); C = np.empty_like(O)
    for d in range(ndays):
        px *= np.exp(rng.normal(0, sd_night))
        path = px * np.exp(np.cumsum(rng.normal(0, sd_sub, RTH_LEN * per_min))).reshape(RTH_LEN, per_min)
        o = np.r_[px, path[:-1, -1]]
        O[d] = o
        H[d] = np.maximum(path.max(axis=1), o)
        L[d] = np.minimum(path.min(axis=1), o)
        C[d] = path[:, -1]
        px = C[d, -1]
    V = np.full_like(O, p["tickvol"])            # fixed tick volume per minute (v1.2 section 5.1)
    SP = np.full_like(O, p["spread"])
    days = pd.bdate_range("2000-01-03", periods=ndays)
    return Intraday(O, H, L, C, V, SP, days, "NOISE")


def noise_bars(rng, name, nbars, fine_per_bar, substeps_per_fine):
    p = NOISE[name]
    sd_sub = p["vol"] / np.sqrt(p["bars_per_year"] * fine_per_bar * substeps_per_fine)
    nf = nbars * fine_per_bar
    path = p["start"] * np.exp(np.cumsum(rng.normal(0, sd_sub, nf * substeps_per_fine))).reshape(nf, substeps_per_fine)
    fo = np.r_[p["start"], path[:-1, -1]]
    fh = np.maximum(path.max(axis=1), fo)
    fl = np.minimum(path.min(axis=1), fo)
    fc = path[:, -1]
    r = lambda a: a.reshape(nbars, fine_per_bar)
    o, h, l, c = r(fo)[:, 0], r(fh).max(axis=1), r(fl).min(axis=1), r(fc)[:, -1]
    t = pd.date_range("2000-01-03", periods=nbars, freq="h")
    return Bars(o, h, l, c, t, fo, fh, fl, fc, np.arange(nbars) * fine_per_bar, name)


def noise_market(rng, s):
    """One fake market for strategy s, with the steps per bar of v1.2 section 3."""
    market = STRATS[s][0]
    if market in ("US500", "USTEC"):
        return noise_intraday(rng, NOISE_LEN["index_days"], 600 if s == 4 else 60)
    if market == "EURUSD":
        return noise_bars(rng, "EURUSD", NOISE_LEN["EURUSD"], 1, 60)
    if market == "XAUUSD":
        return noise_bars(rng, "XAUUSD", NOISE_LEN["XAUUSD"], 2, 30)          # H1 with an M30 path
    # BTC 4h with a 30-minute path: 8 x 8 = 64 steps per bar [implementation choice: 64 >= 60, divisible by 8]
    return noise_bars(rng, "BTCUSDT", NOISE_LEN["BTCUSDT"], 8, 8)


def run_strategy(s, mk):
    tr = STRATS[s][1](mk)
    if s == 2:
        null = null_hold(mk, tr, NRUNS)
    else:
        null = null_coin(tr, NRUNS)
    return tr, null


NRUNS = N_NULL


def noise_check(strats, sets):
    allok = True
    lines = []
    for s in strats:
        rows = []
        t0 = time.time()
        for k in range(sets):
            rng = np.random.default_rng([SEED_NOISE, s, k])
            mk = noise_market(rng, s)
            tr, null = run_strategy(s, mk)
            m = tr["net"].mean()
            g = tr["gross"].mean()
            p = pct(m, null)
            rows.append((len(tr), m, g, p))
        a = np.array(rows)
        mp, over = a[:, 3].mean(), int((a[:, 3] > 95).sum())
        ok = 35 <= mp <= 65 and over <= MAX_OVER[sets]
        allok &= ok
        line = (f"strategy {s:2d} ({STRATS[s][0]}): trades per set {a[:, 0].mean():.0f} "
                f"(min {a[:, 0].min():.0f}), mean gross {a[:, 2].mean():+.5f}, mean net {a[:, 1].mean():+.5f}, "
                f"mean percentile {mp:.1f}, above 95: {over} of {sets}, "
                f"{'PASSED' if ok else 'FAILED'} ({time.time() - t0:.0f} s)")
        print(line, flush=True)
        print("   percentiles: " + " ".join(f"{x:.0f}" for x in a[:, 3]), flush=True)
        lines.append(line)
    print("NOISE CHECK PASSED" if allok else "NOISE CHECK FAILED")
    return allok


# ------------------------------------------------------------ self-test (hand-made cases)
def _flat_day(px=100.0):
    o = np.full((1, RTH_LEN), px)
    return Intraday(o.copy(), o.copy(), o.copy(), o.copy(), np.ones_like(o), np.zeros_like(o),
                    [pd.Timestamp("2026-01-05")], "US500")


def selftest():
    ok = True

    def check(name, cond):
        nonlocal ok
        print(("ok    " if cond else "FAIL  ") + name)
        ok &= bool(cond)

    # 1. stop and target in the same minute: stop
    mk = _flat_day()
    mk.h[0, 10], mk.l[0, 10] = 103.0, 97.0
    check("same minute stop and target -> stop", sim_intraday(mk, 0, 5, 100, 1, 98, 102, False)[2] == "stop")
    # 2. entry minute, stop-only: target in the entry minute does not count
    mk = _flat_day()
    mk.h[0, 5] = 103.0
    r = sim_intraday(mk, 0, 5, 100, 1, 98, 102, True)
    check("entry minute ignores target", r[2] == "eod")
    # 3. gap through the stop fills at the open
    mk = _flat_day()
    mk.o[0, 20], mk.h[0, 20], mk.l[0, 20], mk.c[0, 20] = 96.0, 96.5, 95.5, 96.0
    r = sim_intraday(mk, 0, 5, 100, 1, 98, 102, False)
    check("gap through stop fills at open 96", r[2] == "stop" and r[1] == 96.0)
    # 4. short target
    mk = _flat_day()
    mk.l[0, 30] = 97.0
    r = sim_intraday(mk, 0, 5, 100, -1, 102, 98, False)
    check("short target at 98", r[2] == "target" and r[1] == 98.0)
    # 5. no hit: out at the 15:55 close (last minute close)
    mk = _flat_day()
    mk.c[0, -1] = 100.7
    r = sim_intraday(mk, 0, 5, 100, 1, 98, 102, False)
    check("no hit -> eod at last close", r[2] == "eod" and r[1] == 100.7 and r[0] == 389)
    # 6. strategy 4: breakout up at minute 12, stop at the range low, target 2x height
    mk = _flat_day()
    mk.h[0, :5] = 101.0; mk.l[0, :5] = 99.0
    mk.o[0, 12] = 100.5; mk.h[0, 12] = 101.2; mk.l[0, 12] = 100.4; mk.c[0, 12] = 101.1
    mk.o[0, 13:] = 101.1; mk.c[0, 13:] = 101.1; mk.h[0, 13:] = 101.1; mk.l[0, 13:] = 101.1
    mk.h[0, 40] = 105.1
    mk.__init__(mk.o, mk.h, mk.l, mk.c, mk.v, mk.sp, mk.days, "US500")
    global S4_FILL
    keep_fill = S4_FILL
    S4_FILL = "level"
    t4 = strat4(mk)
    check("strategy 4 (fill at level): one long at 101, target 105 (2 x 2)", len(t4) == 1 and t4.iloc[0]["dir"] == 1
          and t4.iloc[0]["px"] == 101.0 and t4.iloc[0]["why"] == "target" and t4.iloc[0]["xp"] == 105.0)
    check("strategy 4 (fill at level): mirror short at 101 stopped at 103 (-2)",
          abs(t4.iloc[0]["g_short"] - (-2.0)) < 1e-12)
    S4_FILL = "minute_close"
    t4 = strat4(mk)
    check("strategy 4 (fill at minute close): long at 101.1, target 105.1, mirror stopped at 103.2",
          len(t4) == 1 and abs(t4.iloc[0]["px"] - 101.1) < 1e-12 and t4.iloc[0]["why"] == "target"
          and abs(t4.iloc[0]["xp"] - 105.1) < 1e-12 and abs(t4.iloc[0]["g_short"] + 2.1) < 1e-9)
    S4_FILL = keep_fill
    # 7. strategy 4: both sides in the first touching minute -> no trade
    mk = _flat_day()
    mk.h[0, :5] = 101.0; mk.l[0, :5] = 99.0
    mk.h[0, 7] = 101.5; mk.l[0, 7] = 98.5
    mk.__init__(mk.o, mk.h, mk.l, mk.c, mk.v, mk.sp, mk.days, "US500")
    t4 = strat4(mk)
    check("strategy 4: both sides in one minute -> long (open nearer the high), stopped at 99 in that minute",
          len(t4) == 1 and t4.attrs["both_sides"] == 1 and t4.iloc[0]["dir"] == 1 and t4.iloc[0]["why"] == "stop"
          and t4.iloc[0]["xp"] == 99.0 and t4.iloc[0]["xm"] == 7)
    # 8. bar simulator: stop first in one bar; end of data
    o = np.array([100.0, 100, 100, 100]); h = np.array([100.0, 103, 100, 100]); l = np.array([100.0, 97, 100, 100])
    bk = Bars(o, h, l, o.copy(), pd.date_range("2020", periods=4, freq="h"), o, h, l, o.copy(), np.arange(4), "XAUUSD")
    check("bars: same bar stop and target -> stop", sim_bars(bk, 1, 1, 98, 102)[2] == "stop")
    check("bars: no hit -> end of data", sim_bars(bk, 2, 1, 98, 102)[2] == "end")
    # 9. indicators against plain loops
    rng = np.random.default_rng(1)
    x = 100 + np.cumsum(rng.normal(0, 1, 3000))
    e = ema(x, 9)
    ref = np.full(3000, np.nan); ref[8] = x[:9].mean()
    for i in range(9, 3000):
        ref[i] = 2 / 10 * x[i] + (1 - 2 / 10) * ref[i - 1]
    check("ema matches loop", np.nanmax(np.abs(e - ref)) < 1e-9)
    r_ = rsi(x, 2)
    check("rsi within 0..100", np.nanmin(r_) >= 0 and np.nanmax(r_) <= 100)
    h_, l_ = x + 1, x - 1
    st, dr = supertrend(h_, l_, x, 3, 10)
    flips = np.nansum(np.abs(np.diff(dr[~np.isnan(dr)]))) / 2
    check("supertrend gives directions and some flips", set(np.unique(dr[~np.isnan(dr)])) <= {-1.0, 1.0} and flips > 0)
    bull = dr == -1
    check("supertrend line below close when bullish", np.all(st[bull] <= x[bull] + 1e-9))
    print("SELFTEST PASSED" if ok else "SELFTEST FAILED")
    return ok


def main():
    global NRUNS
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--noise", action="store_true")
    ap.add_argument("--sets", type=int, default=NOISE_SETS)
    ap.add_argument("--n", type=int, default=N_NULL)
    ap.add_argument("--strats", default="1,2,3,4,6,7,8,9,10")
    a = ap.parse_args()
    NRUNS = a.n
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if a.noise:
        sys.exit(0 if noise_check([int(x) for x in a.strats.split(",")], a.sets) else 1)
    ap.print_help()


if __name__ == "__main__":
    main()
