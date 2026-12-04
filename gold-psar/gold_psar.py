"""Test V: Parabolic SAR on gold (XAUUSD H4), trailing stop on the dots, fixed 3R target,
plus a two-phase prop firm challenge simulation.

Hypothesis v1.0 (4 Dec 2026, Dutch original binding), fixed before looking at price data. Choices K1-B, K2-A, K3-A, K4-A.
  data      : MT5 M30 export, broker time. H4 bars built per block of 4 broker hours (0, 4, 8, 12, 16, 20).
              Trade paths walked on M30. Usable start as in tests F, P, Q; first 100 H4 bars are warm-up.
  SAR       : Wilder, start 0.02, step 0.02, max 0.20. The dot in force during bar t is computed from bars up to t-1;
              for a long it never lies above the lows of the two previous bars (short mirrored). On a reversal the
              new dot is the extreme of the previous trend (at least the high/low of bars t and t-1), AF resets.
  entry K1B : the dots switch side during H4 bar t (price touches the dot) -> new trade in the new direction at the
              open of H4 bar t+1. A trade is closed intrabar at its dot (the stop).
  stop      : the dot of the running H4 bar, moves per H4 bar. Start risk = entry minus the dot at entry.
              No trade if the start risk is below 1.00 USD.
  target    : entry + 3 x start risk, fixed.
  K3A       : after a target exit, wait for the next flip (a trade in the other direction).
  path      : in the entry M30 bar only the stop counts; from the next bar: open beyond stop or target exits at the
              open; stop and target in one bar = stop.
  costs     : 0.40 USD per ounce round trip (sensitivity 0 and 0.80). R = net USD per oz / start risk.
Controls (10,000 runs, seed 31), same costs and path rules, same 3R target:
  Null A (decisive, K2A): random sequential process, one position at a time. After each exit (or the start) a wait in
     H4 bars drawn from the rule's own waits; entry at the open of that H4 bar; direction coin flip; start risk = a
     multiple of ATR(14, Wilder, H4, previous closed bar) drawn from the rule's own start risks (20 quantiles);
     then a fresh SAR from the entry (dot = entry -/+ start risk, extreme point = entry, AF 0.02) with the same
     update rules.
  Null B (supplementary): twins at the rule's own entry bars with the same start risk and a random direction,
     same fresh SAR; a flip while the twin is still in a trade is skipped.
Prop firm (firm A, two phases): $100,000; risk $1,000 per trade on the start risk; daily loss $5,000 below the
  balance at the start of the broker day, on equity incl. open loss; max loss: equity below $90,000; target 10% then
  5% on closed balance with at least 4 trading days with an entry per phase; phase 2 starts the next trading day.
  1,000 random start days in the period (excluding its last 365 days); unfinished after 365 calendar days = not finished.
Usage: python gold_psar.py --selftest
       python gold_psar.py --synthetic 24 [sub]      noise check (sub = price steps per M30 bar, default 600)
       python gold_psar.py --datacheck data.csv      metadata only
       python gold_psar.py data.csv                  run 01 on real data
"""
import sys
import hashlib
import numpy as np
import pandas as pd
from numba import njit

COST, COSTS = 0.40, (0.0, 0.40, 0.80)
MIN_STOP, TGT_R, ATR_N = 1.00, 3.0, 14
AF0, AFSTEP, AFMAX = 0.02, 0.02, 0.20
WARMUP = 100
RUNS, SEED, K = 10000, 31, 20
ACC, RISK, DAILY, MAXLOSS, TGT1, TGT2, MINDAYS = 100000.0, 1000.0, 5000.0, 90000.0, 10000.0, 5000.0, 4
NCHAL, NCHAL_NULL, HORIZON = 1000, 2000, 365
P1 = ("2024-11-01", "2026-10-31")          # broker dates, inclusive
DATA_SHA = "c7d40c32a3d53f7ccfcc199b51d910daccaeafc2e6f996a0a9e1925aa684d7d2"


# ---------- data ----------
def load(path):
    d = pd.read_csv(path, sep="\t")
    d.columns = [c.strip("<>").upper() for c in d.columns]
    d["TIME"] = pd.to_datetime(d["DATE"] + " " + d["TIME"], format="%Y.%m.%d %H:%M:%S")
    return d[["TIME", "OPEN", "HIGH", "LOW", "CLOSE", "SPREAD"]].sort_values("TIME").reset_index(drop=True)


def usable_start(d, min_bars=40):
    per_day = d.groupby(d["TIME"].dt.date).size()
    per_day.index = pd.to_datetime(per_day.index)
    ok = per_day.groupby(per_day.index.to_period("M")).min() >= min_bars
    return ok[ok].index[0].to_timestamp()


def bars(d, key):
    g = d.assign(IDX=np.arange(len(d))).groupby(key, sort=False)
    return pd.DataFrame({
        "i0": g["IDX"].first(), "i1": g["IDX"].last(),
        "OPEN": g["OPEN"].first(), "HIGH": g["HIGH"].max(), "LOW": g["LOW"].min(), "CLOSE": g["CLOSE"].last(),
        "START": g["TIME"].first()}).reset_index(drop=True)


def wilder_atr(h, l, c, n=ATR_N):
    tr = np.maximum(h - l, np.maximum(np.abs(h - np.roll(c, 1)), np.abs(l - np.roll(c, 1))))
    tr[0] = h[0] - l[0]
    atr = np.full(len(c), np.nan)
    if len(c) > n:
        atr[n - 1] = tr[:n].mean()
        for i in range(n, len(c)):
            atr[i] = (atr[i - 1] * (n - 1) + tr[i]) / n
    return atr


# ---------- Parabolic SAR ----------
@njit
def psar(h, l, af0, step, amax):
    """Returns stop (dot in force during bar t, for the trend at the open of t), dot (plotted dot of bar t: after a
    reversal the new side), trend at open, trend at close, flip flag."""
    n = len(h)
    stop = np.full(n, np.nan); dot = np.full(n, np.nan)
    tr_open = np.zeros(n, np.int8); tr_close = np.zeros(n, np.int8); flip = np.zeros(n, np.bool_)
    trend = 1; sar = l[0]; ep = h[0]; af = af0
    dot[0] = sar; tr_open[0] = 1; tr_close[0] = 1
    for t in range(1, n):
        s = sar + af * (ep - sar)
        if trend == 1:
            s = min(s, l[t - 1])
            if t >= 2:
                s = min(s, l[t - 2])
        else:
            s = max(s, h[t - 1])
            if t >= 2:
                s = max(s, h[t - 2])
        stop[t] = s; tr_open[t] = trend
        if trend == 1:
            if l[t] <= s:
                flip[t] = True; trend = -1
                sar = max(max(ep, h[t]), h[t - 1]); ep = l[t]; af = af0
            else:
                sar = s
                if h[t] > ep:
                    ep = h[t]; af = min(af + step, amax)
        else:
            if h[t] >= s:
                flip[t] = True; trend = 1
                sar = min(min(ep, l[t]), l[t - 1]); ep = h[t]; af = af0
            else:
                sar = s
                if l[t] < ep:
                    ep = l[t]; af = min(af + step, amax)
        dot[t] = sar; tr_close[t] = trend
    return stop, dot, tr_open, tr_close, flip


def psar_ref(highs, lows, start=0.02, inc=0.02, cap=0.20):
    """Second, independent implementation (plain Python, written from Wilder's description) for the self-test.
    Returns the plotted dot per bar and the reversal bars."""
    dots, reversals = [], []
    long_pos = True
    level = lows[0]; extreme = highs[0]; accel = start
    dots.append(level)
    for i in range(1, len(highs)):
        nxt = level + accel * (extreme - level)
        prior = [lows[i - 1]] + ([lows[i - 2]] if i >= 2 else []) if long_pos else \
                [highs[i - 1]] + ([highs[i - 2]] if i >= 2 else [])
        nxt = min([nxt] + prior) if long_pos else max([nxt] + prior)
        touched = lows[i] <= nxt if long_pos else highs[i] >= nxt
        if touched:
            reversals.append(i)
            if long_pos:
                level = max(extreme, highs[i], highs[i - 1]); extreme = lows[i]
            else:
                level = min(extreme, lows[i], lows[i - 1]); extreme = highs[i]
            long_pos = not long_pos; accel = start
        else:
            level = nxt
            if long_pos and highs[i] > extreme:
                extreme = highs[i]; accel = min(accel + inc, cap)
            if (not long_pos) and lows[i] < extreme:
                extreme = lows[i]; accel = min(accel + inc, cap)
        dots.append(level)
    return np.array(dots), np.array(reversals, dtype=np.int64)


def prepare(d):
    t = d["TIME"]
    date = t.dt.normalize()
    h4 = bars(d, [date, t.dt.hour // 4])
    h4["DATE"] = h4["START"].dt.normalize()
    dates = np.sort(h4["DATE"].unique())
    h4["DIDX"] = np.searchsorted(dates, h4["DATE"].to_numpy())
    H, L, C = (h4[k].to_numpy() for k in ("HIGH", "LOW", "CLOSE"))
    h4["ATR"] = wilder_atr(H, L, C)
    stop, dot, tro, trc, flip = psar(H, L, AF0, AFSTEP, AFMAX)
    m30_h4 = np.zeros(len(d), np.int64)
    for k, (a, b_) in enumerate(zip(h4["i0"].to_numpy(), h4["i1"].to_numpy())):
        m30_h4[a:b_ + 1] = k
    return dict(h4=h4, stop=stop, dot=dot, tro=tro, trc=trc, flip=flip, m30_h4=m30_h4,
                stop_m30=stop[m30_h4], mdate=d["TIME"].dt.normalize().to_numpy())


# ---------- paths ----------
@njit
def walk_trail(o, h, l, c, stopk, k0, dirn, tgt):
    """Rule path with the indicator's dot as stop (stopk per M30 bar). Returns (exit bar, price, finished, target)."""
    n = len(c)
    s = stopk[k0]
    if (dirn == 1 and l[k0] <= s) or (dirn == -1 and h[k0] >= s):
        return k0, s, 1, 0
    for k in range(k0 + 1, n):
        s = stopk[k]
        if dirn == 1:
            if o[k] <= s:
                return k, o[k], 1, 0
            if o[k] >= tgt:
                return k, o[k], 1, 1
            if l[k] <= s:
                return k, s, 1, 0
            if h[k] >= tgt:
                return k, tgt, 1, 1
        else:
            if o[k] >= s:
                return k, o[k], 1, 0
            if o[k] <= tgt:
                return k, o[k], 1, 1
            if h[k] >= s:
                return k, s, 1, 0
            if l[k] <= tgt:
                return k, tgt, 1, 1
    return n - 1, c[n - 1], 0, 0


@njit
def walk_fresh(o, h, l, c, i0h, i1h, Hh, Lh, e, dirn, dist):
    """Control path: entry at the open of H4 bar e, fresh SAR from the entry. Returns (exit bar, price, finished, target)."""
    k0 = i0h[e]; entry = o[k0]
    sar = entry - dirn * dist; ep = entry; af = AF0
    tgt = entry + dirn * TGT_R * dist
    nb = len(i0h)
    for b in range(e, nb):
        if b > e:
            s = sar + af * (ep - sar)
            if dirn == 1:
                s = min(s, min(Lh[b - 1], Lh[b - 2]))
            else:
                s = max(s, max(Hh[b - 1], Hh[b - 2]))
            sar = s
        for k in range(i0h[b], i1h[b] + 1):
            if k == k0:
                if (dirn == 1 and l[k] <= sar) or (dirn == -1 and h[k] >= sar):
                    return k, sar, 1, 0
                continue
            if dirn == 1:
                if o[k] <= sar:
                    return k, o[k], 1, 0
                if o[k] >= tgt:
                    return k, o[k], 1, 1
                if l[k] <= sar:
                    return k, sar, 1, 0
                if h[k] >= tgt:
                    return k, tgt, 1, 1
            else:
                if o[k] >= sar:
                    return k, o[k], 1, 0
                if o[k] <= tgt:
                    return k, o[k], 1, 1
                if h[k] >= sar:
                    return k, sar, 1, 0
                if l[k] <= tgt:
                    return k, tgt, 1, 1
        if dirn == 1:
            if Hh[b] > ep:
                ep = Hh[b]; af = min(af + AFSTEP, AFMAX)
        else:
            if Lh[b] < ep:
                ep = Lh[b]; af = min(af + AFSTEP, AFMAX)
    return len(c) - 1, c[len(c) - 1], 0, 0


# ---------- rule ----------
def _frame(rows):
    tr = pd.DataFrame(rows, columns=["FLIP_H4", "ENTRY_M30", "EXIT_M30", "DIR", "ENTRY", "STOP0", "TARGET", "DIST",
                                     "ATR", "EXIT", "GROSS_USD", "FINISHED", "HIT_TARGET"])
    for cst in COSTS:
        tr[f"R_{cst:.2f}"] = (tr["GROSS_USD"] - cst) / tr["DIST"]
    tr["R_NET"] = tr[f"R_{COST:.2f}"]
    return tr


def rule_trades(d, P, mask):
    """K1-B: flip during bar t -> entry at the open of bar t+1."""
    h4 = P["h4"]
    o, hh, ll, cc = (d[k].to_numpy() for k in ("OPEN", "HIGH", "LOW", "CLOSE"))
    i0 = h4["i0"].to_numpy(); atr = h4["ATR"].to_numpy(); n = len(h4)
    stats = dict(flips=int((P["flip"] & mask).sum()), busy=0, dropped=0)
    rows = []; busy_until = -1
    for t in np.where(mask & P["flip"])[0]:
        if t + 1 >= n:
            continue
        k0 = i0[t + 1]
        if busy_until >= k0:
            stats["busy"] += 1
            continue
        dirn = int(P["trc"][t])
        assert P["tro"][t + 1] == dirn
        entry = o[k0]; s0 = P["stop_m30"][k0]
        dist = (entry - s0) * dirn
        if dist < MIN_STOP:
            stats["dropped"] += 1
            continue
        tgt = entry + dirn * TGT_R * dist
        k, px, fin, hit = walk_trail(o, hh, ll, cc, P["stop_m30"], k0, dirn, tgt)
        rows.append((t, k0, k, dirn, entry, s0, tgt, dist, atr[t], px, (px - entry) * dirn, fin, hit))
        busy_until = k
    return _frame(rows), stats


@njit
def walk_A(o, h, l, c, stopk, m30_h4, tbar, s_first, k0, entry, dirn, tgt):
    """K1-A path (supplementary): entry inside the reversal bar; the new dot is the stop for the rest of that bar."""
    n = len(c)
    for k in range(k0, n):
        s = s_first if m30_h4[k] == tbar else stopk[k]
        if k == k0:
            if (dirn == 1 and l[k] <= s) or (dirn == -1 and h[k] >= s):
                return k, s, 1, 0
            continue
        if dirn == 1:
            if o[k] <= s:
                return k, o[k], 1, 0
            if o[k] >= tgt:
                return k, o[k], 1, 1
            if l[k] <= s:
                return k, s, 1, 0
            if h[k] >= tgt:
                return k, tgt, 1, 1
        else:
            if o[k] >= s:
                return k, o[k], 1, 0
            if o[k] <= tgt:
                return k, o[k], 1, 1
            if h[k] >= s:
                return k, s, 1, 0
            if l[k] <= tgt:
                return k, tgt, 1, 1
    return n - 1, c[n - 1], 0, 0


def rule_trades_A(d, P, mask):
    """K1-A (supplementary): stop and reverse inside the bar at the dot."""
    h4 = P["h4"]
    o, hh, ll, cc = (d[k].to_numpy() for k in ("OPEN", "HIGH", "LOW", "CLOSE"))
    i0 = h4["i0"].to_numpy(); i1 = h4["i1"].to_numpy(); atr = h4["ATR"].to_numpy()
    stats = dict(flips=int((P["flip"] & mask).sum()), busy=0, dropped=0)
    rows = []; busy_until = -1
    for t in np.where(mask & P["flip"])[0]:
        old = int(P["tro"][t]); s = P["stop"][t]; dirn = -old
        kf = -1; entry = np.nan
        for k in range(i0[t], i1[t] + 1):
            if old == 1 and (o[k] <= s or ll[k] <= s):
                kf = k; entry = o[k] if o[k] <= s else s; break
            if old == -1 and (o[k] >= s or hh[k] >= s):
                kf = k; entry = o[k] if o[k] >= s else s; break
        if busy_until > kf:
            stats["busy"] += 1
            continue
        s_first = P["dot"][t]
        dist = (entry - s_first) * dirn
        if dist < MIN_STOP:
            stats["dropped"] += 1
            continue
        tgt = entry + dirn * TGT_R * dist
        k, px, fin, hit = walk_A(o, hh, ll, cc, P["stop_m30"], P["m30_h4"], t, s_first, kf, entry, dirn, tgt)
        rows.append((t, kf, k, dirn, entry, s_first, tgt, dist, atr[t], px, (px - entry) * dirn, fin, hit))
        busy_until = k
    return _frame(rows), stats


# ---------- controls ----------
@njit
def null_table(o, h, l, c, i0h, i1h, Hh, Lh, elig, atr_prev, mults, cost, min_stop):
    nq = len(mults); n = len(elig)
    EX = np.full((2, nq, n), -1, np.int64); RN = np.full((2, nq, n), np.nan)
    for e in range(n):
        if not elig[e] or e < 2:
            continue
        for q in range(nq):
            dist = mults[q] * atr_prev[e]
            if dist < min_stop:
                continue
            for di in range(2):
                dirn = 1 if di == 0 else -1
                k, px, fin, hit = walk_fresh(o, h, l, c, i0h, i1h, Hh, Lh, e, dirn, dist)
                EX[di, q, e] = k
                RN[di, q, e] = ((px - o[i0h[e]]) * dirn - cost) / dist
    return EX, RN


@njit
def null_seq(EX, RN, m30_h4, elig_idx, start_ptr, end_h4, waits, out_e, out_q, out_d):
    """One sequential control run (coin flip direction). Returns the number of trades."""
    nq = EX.shape[1]
    ptr = start_ptr; cnt = 0; skipped = False
    while True:
        w = waits[np.random.randint(0, len(waits))]
        if skipped and w < 1:
            w = 1
        skipped = False
        k = np.searchsorted(elig_idx, ptr + w)
        if k >= len(elig_idx):
            break
        e = elig_idx[k]
        if e > end_h4:
            break
        q = np.random.randint(0, nq)
        di = 0 if np.random.random() < 0.5 else 1
        if EX[di, q, e] < 0:
            ptr = e; skipped = True
            continue
        out_e[cnt] = e; out_q[cnt] = q; out_d[cnt] = di; cnt += 1
        ptr = m30_h4[EX[di, q, e]]
    return cnt


@njit
def run_nullA(EX, RN, m30_h4, elig_idx, start_ptr, end_h4, waits, runs, seed):
    np.random.seed(seed)
    means = np.empty(runs); counts = np.empty(runs, np.int64)
    n = len(m30_h4)
    oe = np.empty(n, np.int64); oq = np.empty(n, np.int64); od = np.empty(n, np.int64)
    for t in range(runs):
        cnt = null_seq(EX, RN, m30_h4, elig_idx, start_ptr, end_h4, waits, oe, oq, od)
        s = 0.0
        for j in range(cnt):
            s += RN[od[j], oq[j], oe[j]]
        means[t] = s / cnt if cnt > 0 else np.nan
        counts[t] = cnt
    return means, counts


@njit
def twin_table(o, h, l, c, i0h, i1h, Hh, Lh, ent_h4, dists, cost):
    n = len(ent_h4)
    EX = np.empty((2, n), np.int64); RN = np.empty((2, n))
    for j in range(n):
        for di in range(2):
            dirn = 1 if di == 0 else -1
            k, px, fin, hit = walk_fresh(o, h, l, c, i0h, i1h, Hh, Lh, ent_h4[j], dirn, dists[j])
            EX[di, j] = k; RN[di, j] = ((px - o[i0h[ent_h4[j]]]) * dirn - cost) / dists[j]
    return EX, RN


@njit
def run_nullB(EX, RN, k0s, runs, seed):
    np.random.seed(seed)
    means = np.empty(runs); counts = np.empty(runs, np.int64)
    n = len(k0s)
    for t in range(runs):
        busy = -1; s = 0.0; cnt = 0
        for j in range(n):
            if busy >= k0s[j]:
                continue
            di = 0 if np.random.random() < 0.5 else 1
            s += RN[di, j]; cnt += 1; busy = EX[di, j]
        means[t] = s / cnt if cnt > 0 else np.nan
        counts[t] = cnt
    return means, counts


@njit
def seed_nb(s):
    np.random.seed(s)


# ---------- prop firm (function of test Q, with the cause of a failure) ----------
@njit
def challenge(o, h, l, mday, t_k0, t_k1, t_dir, t_entry, t_dist, t_exit, start_day, horizon_day, cost):
    """Two-phase challenge. Returns (status, end_day, day_of_pass): status 1 passed, -1 failed on the daily
    loss, -2 failed on the max loss, 0 not finished."""
    phase = 1; bal = ACC; daystart = ACC; cur_day = -1; ndays = 0; last_entry_day = -1
    min_phase_day = start_day
    for j in range(len(t_k0)):
        k0 = t_k0[j]; k1 = t_k1[j]
        eday = mday[k0]
        if eday < min_phase_day:
            continue
        if eday > horizon_day:
            return 0, eday, -1
        size = RISK / t_dist[j]; c = size * cost
        for k in range(k0, k1 + 1):
            if mday[k] != cur_day:
                cur_day = mday[k]; daystart = bal
            if k == k0 and eday != last_entry_day:
                ndays += 1; last_entry_day = eday
            if t_dir[j] == 1:
                adv = l[k]
                if k == k1 and t_exit[j] < t_entry[j]:
                    adv = t_exit[j]
            else:
                adv = h[k]
                if k == k1 and t_exit[j] > t_entry[j]:
                    adv = t_exit[j]
            eq = bal + size * (adv - t_entry[j]) * t_dir[j] - c
            if eq <= MAXLOSS:
                return -2, mday[k], -1
            if eq <= daystart - DAILY:
                return -1, mday[k], -1
        bal += size * (t_exit[j] - t_entry[j]) * t_dir[j] - c
        tgt = TGT1 if phase == 1 else TGT2
        if bal >= ACC + tgt and ndays >= MINDAYS:
            if phase == 1:
                phase = 2; bal = ACC; daystart = ACC; ndays = 0; last_entry_day = -1
                min_phase_day = mday[k1] + 1
            else:
                return 1, mday[k1], mday[k1]
    return 0, -1, -1


def prop_sim(d, P, mask, t, null=None, seed=SEED):
    mdate = P["mdate"]
    udays, mday_idx = np.unique(mdate, return_inverse=True)
    mday_idx = mday_idx.astype(np.int64)
    h4 = P["h4"]
    pdays = np.unique(mday_idx[h4["i0"].to_numpy()[mask]])
    cal = pd.to_datetime(udays)
    last_cal = cal[pdays[-1]]
    cand = pdays[np.array([cal[x] <= last_cal - pd.Timedelta(days=HORIZON) for x in pdays])]

    def horizon_idx(sd):
        return int(np.searchsorted(cal, cal[sd] + pd.Timedelta(days=HORIZON), side="right") - 1)

    rng = np.random.default_rng(seed)
    o, h, l = (d[k].to_numpy() for k in ("OPEN", "HIGH", "LOW"))

    def run_one(tdf, sd):
        k0 = tdf["ENTRY_M30"].to_numpy().astype(np.int64)
        j0 = np.searchsorted(mday_idx[k0], sd)
        x = tdf.iloc[j0:]
        return challenge(o, h, l, mday_idx, x["ENTRY_M30"].to_numpy().astype(np.int64),
                         x["EXIT_M30"].to_numpy().astype(np.int64), x["DIR"].to_numpy().astype(np.int64),
                         x["ENTRY"].to_numpy(), x["DIST"].to_numpy(), x["EXIT"].to_numpy(), sd, horizon_idx(sd), COST)
    starts = rng.choice(cand, NCHAL, replace=True)
    res = [run_one(t, sd) for sd in starts]
    stt = np.array([x[0] for x in res])
    dur = np.array([(cal[x[2]] - cal[sd]).days for x, sd in zip(res, starts) if x[0] == 1])
    npass = int((stt == 1).sum())
    out = dict(ch_pass=npass / NCHAL, ch_wil=wilson(npass, NCHAL), ch_fail_daily=float((stt == -1).mean()),
               ch_fail_max=float((stt == -2).mean()), ch_open=float((stt == 0).mean()),
               ch_med_days=float(np.median(dur)) if len(dur) else np.nan, ch_starts=len(cand),
               ch_first=str(cal[cand[0]].date()), ch_last=str(cal[cand[-1]].date()))
    if null is not None:
        EX, RN, m30_h4, eligA, start_ptr, end_h4, waits, mults, atr_prev, i0h = null
        seed_nb(seed + 7)
        n = len(m30_h4); oe = np.empty(n, np.int64); oq = np.empty(n, np.int64); od = np.empty(n, np.int64)
        stn = []
        starts_n = rng.choice(cand, NCHAL_NULL, replace=True)
        for r_ in range(NCHAL_NULL):
            cnt = null_seq(EX, RN, m30_h4, eligA, start_ptr, end_h4, waits, oe, oq, od)
            e = oe[:cnt]; q = oq[:cnt]; di = od[:cnt]
            k0 = i0h[e]; dirn = np.where(di == 0, 1, -1)
            dist = mults[q] * atr_prev[e]
            tdf = pd.DataFrame({"ENTRY_M30": k0, "EXIT_M30": EX[di, q, e], "DIR": dirn, "ENTRY": o[k0], "DIST": dist})
            tdf["EXIT"] = tdf["ENTRY"] + tdf["DIR"] * (RN[di, q, e] * tdf["DIST"] + COST)
            stn.append(run_one(tdf, starts_n[r_])[0])
        stn = np.array(stn)
        out.update(c5_pass=float((stn == 1).mean()), c5_fail=float((stn < 0).mean()), c5_open=float((stn == 0).mean()))
    return out


# ---------- statistics ----------
def pct(x, dist):
    dist = dist[~np.isnan(dist)]
    return 100.0 * (np.sum(dist < x) + 0.5 * np.sum(dist == x)) / len(dist)


def wilson(k, n, z=1.96):
    p = k / n; dd = 1 + z * z / n; mid = (p + z * z / (2 * n)) / dd
    hw = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / dd
    return mid - hw, mid + hw


def day_boot(r, days, rng, B=10000):
    groups = [r[days == u] for u in np.unique(days)]
    k = len(groups); out = np.empty(B)
    for b in range(B):
        out[b] = np.concatenate([groups[j] for j in rng.integers(0, k, k)]).mean()
    return np.percentile(out, [2.5, 97.5])


def streak(r, win):
    s = m = 0
    for x in r:
        hit = x > 0 if win else x <= 0
        s = s + 1 if hit else 0; m = max(m, s)
    return m


def drawdown_pct(r):
    bal = np.concatenate([[ACC], ACC + RISK * np.cumsum(r)])
    peak = np.maximum.accumulate(bal)
    return 100 * ((peak - bal) / peak).max(), ((peak - bal) / RISK).max()


def describe(d, P, t):
    r = t["R_NET"].to_numpy()
    wins = int((r > 0).sum())
    out = dict(n=len(t), win=wins / len(t), wil=wilson(wins, len(t)), mean=r.mean(),
               long_share=float((t["DIR"] == 1).mean()), pf=r[r > 0].sum() / -r[r < 0].sum(),
               avg_win=r[r > 0].mean(), avg_loss=r[r <= 0].mean(), targets=int(t["HIT_TARGET"].sum()),
               cost_means={c: t[f"R_{c:.2f}"].mean() for c in COSTS}, med_dist=float(t["DIST"].median()),
               lstreak=streak(r, False), wstreak=streak(r, True), open_trades=int((t["FINISHED"] == 0).sum()),
               usd=float(r.sum() * RISK))
    out["dd_pct"], out["dd_R"] = drawdown_pct(r)
    exitday = P["mdate"][t["EXIT_M30"].to_numpy()]
    daily = pd.Series(r * RISK).groupby(exitday).sum()
    out["worst_day_pct"] = 100 * daily.min() / ACC
    month = pd.to_datetime(exitday).to_period("M")
    monthly = pd.Series(r * RISK).groupby(month).sum()
    out["months_pos"], out["months"] = int((monthly > 0).sum()), len(monthly)
    return out


def evaluate(d, P, mask, rng, runs=RUNS, label="", verbose=True, seed=SEED, prop=False, twins=True):
    h4 = P["h4"]
    t, st = rule_trades(d, P, mask)
    out = dict(label=label, **st)
    if len(t) < 2:
        out["n"] = len(t)
        if verbose:
            print(f"\n== {label}: {len(t)} trades")
        return out
    out.update(describe(d, P, t))
    r = t["R_NET"].to_numpy()
    days = h4["DIDX"].to_numpy()[t["FLIP_H4"].to_numpy() + 1]
    out["boot"] = day_boot(r, days, rng)
    o, hh, ll, cc = (d[k].to_numpy() for k in ("OPEN", "HIGH", "LOW", "CLOSE"))
    i0h = h4["i0"].to_numpy().astype(np.int64); i1h = h4["i1"].to_numpy().astype(np.int64)
    Hh = h4["HIGH"].to_numpy(); Lh = h4["LOW"].to_numpy(); atr = h4["ATR"].to_numpy()
    atr_prev = np.concatenate([[np.nan], atr[:-1]])
    base = mask & ~np.isnan(atr_prev)
    mults = np.quantile((t["DIST"] / t["ATR"]).to_numpy(), (np.arange(K) + 0.5) / K)
    EX, RN = null_table(o, hh, ll, cc, i0h, i1h, Hh, Lh, base, atr_prev, mults, COST, MIN_STOP)
    m30_h4 = P["m30_h4"]
    entry_h4 = m30_h4[t["ENTRY_M30"].to_numpy()]; exit_h4 = m30_h4[t["EXIT_M30"].to_numpy()]
    start_ptr = int(np.where(mask)[0][0]) - 1; end_h4 = int(np.where(mask)[0][-1])
    prev = np.concatenate([[start_ptr], exit_h4[:-1]])
    waits = (entry_h4 - prev).astype(np.int64)
    eligA = np.where(base)[0].astype(np.int64)
    eligA = eligA[eligA >= 2]
    mA, cA = run_nullA(EX, RN, m30_h4, eligA, start_ptr, end_h4, waits, runs, seed)
    out.update(pctA=pct(r.mean(), mA), nullA=np.nanpercentile(mA, [5, 50, 95]), cntA=float(np.median(cA)))
    if twins:
        TX, TR = twin_table(o, hh, ll, cc, i0h, i1h, Hh, Lh, entry_h4.astype(np.int64), t["DIST"].to_numpy(), COST)
        mB, cB = run_nullB(TX, TR, t["ENTRY_M30"].to_numpy().astype(np.int64), runs, seed + 1)
        out.update(pctB=pct(r.mean(), mB), nullB=np.nanpercentile(mB, [5, 50, 95]), cntB=float(np.median(cB)))
    tt = t.copy()
    tt.insert(0, "ENTRY_TIME", d["TIME"].to_numpy()[t["ENTRY_M30"].to_numpy()])
    tt.insert(1, "EXIT_TIME", d["TIME"].to_numpy()[t["EXIT_M30"].to_numpy()] + np.timedelta64(30, "m"))
    out["trades"] = tt
    if prop:
        out.update(prop_sim(d, P, mask, t, null=(EX, RN, m30_h4, eligA, start_ptr, end_h4, waits, mults, atr_prev, i0h),
                            seed=seed))
    if verbose:
        report(out)
    return out


def report(o):
    print(f"\n== {o['label']}")
    print(f"  CONTROL FIRST. Null A (decisive) 5/50/95 {o['nullA'][0]:+.3f} / {o['nullA'][1]:+.3f} / {o['nullA'][2]:+.3f} "
          f"(null trades median {o['cntA']:.0f})")
    if "nullB" in o:
        print(f"  Null B (twins) 5/50/95 {o['nullB'][0]:+.3f} / {o['nullB'][1]:+.3f} / {o['nullB'][2]:+.3f} (twin trades median {o['cntB']:.0f})")
    print(f"  flips {o['flips']}, during open trade {o['busy']}, start risk under 1.00 USD {o['dropped']}")
    print(f"  trades {o['n']}{'  INSUFFICIENT (<100)' if o['n'] < 100 else ''}, long share {100*o['long_share']:.1f}%, "
          f"still open at end {o['open_trades']}, reached the 3R target {o['targets']}")
    print(f"  win rate (net R > 0) {100*o['win']:.1f}%  (95% {100*o['wil'][0]:.1f} to {100*o['wil'][1]:.1f}); "
          f"avg win {o['avg_win']:+.3f}R, avg loss {o['avg_loss']:+.3f}R")
    print(f"  mean net R {o['mean']:+.3f}  (day bootstrap 95% {o['boot'][0]:+.3f} to {o['boot'][1]:+.3f})   PF {o['pf']:.2f}")
    print("  costs 0 / 0.40 / 0.80 USD: " + " / ".join(f"{v:+.3f}" for v in o["cost_means"].values())
          + f"   median start risk {o['med_dist']:.2f} USD")
    print(f"  at fixed $1,000 risk on $100,000: {o['usd']:+,.0f} USD; max drawdown {o['dd_pct']:.1f}% ({o['dd_R']:.1f}R); "
          f"worst day {o['worst_day_pct']:+.2f}%; months positive {o['months_pos']} of {o['months']}")
    print(f"  longest losing run {o['lstreak']}, longest winning run {o['wstreak']}")
    print(f"  -> percentile vs Null A {o['pctA']:.1f}" + (f"; vs Null B {o['pctB']:.1f}" if "pctB" in o else ""))
    if "ch_pass" in o:
        print(f"  challenge (both phases), {o['ch_starts']} possible start days {o['ch_first']} to {o['ch_last']}: "
              f"passed {100*o['ch_pass']:.1f}% (95% {100*o['ch_wil'][0]:.1f} to {100*o['ch_wil'][1]:.1f}), "
              f"failed on daily loss {100*o['ch_fail_daily']:.1f}%, on max loss {100*o['ch_fail_max']:.1f}%, "
              f"not finished {100*o['ch_open']:.1f}%, median days to pass {o['ch_med_days']:.0f}")
        print(f"  C5 Null A in the same challenge: passed {100*o['c5_pass']:.1f}%, failed {100*o['c5_fail']:.1f}%, "
              f"not finished {100*o['c5_open']:.1f}%")


# ---------- synthetic ----------
def make_synth(rng, drift, sub, years=10):
    days = pd.bdate_range("2014-01-01", periods=260 * years)
    times = (days.values[:, None] + (np.arange(48) * np.timedelta64(30, "m"))[None, :]).ravel()
    nb = len(times)
    sig = 0.15 / np.sqrt(260 * 48 * sub); mu = drift / (260 * 48 * sub)
    Hs = np.empty(nb); Ls = np.empty(nb); Cs = np.empty(nb); Os = np.empty(nb); last = 1000.0
    blk = max(1, 2_000_000 // sub)
    for a in range(0, nb, blk):
        b = min(nb, a + blk)
        steps = rng.normal(mu - sig ** 2 / 2, sig, (b - a) * sub)
        p = (last * np.exp(np.cumsum(steps))).reshape(b - a, sub)
        op = np.concatenate([[last], p[:-1, -1]])
        Os[a:b] = op; Hs[a:b] = np.maximum(p.max(1), op); Ls[a:b] = np.minimum(p.min(1), op); Cs[a:b] = p[:, -1]
        last = p[-1, -1]
    return pd.DataFrame({"TIME": pd.to_datetime(times), "OPEN": Os, "HIGH": Hs, "LOW": Ls, "CLOSE": Cs, "SPREAD": 0})


def synthetic(nsets, seed=7, runs=1000, sub=600):
    rng = np.random.default_rng(seed)
    pcts = []
    for s in range(nsets):
        drift = 0.0 if s % 2 == 0 else 0.08
        d = make_synth(rng, drift, sub)
        P = prepare(d)
        mask = np.zeros(len(P["h4"]), bool); mask[WARMUP:] = True
        o = evaluate(d, P, mask, np.random.default_rng(SEED + s), runs=runs, verbose=False, label=f"set {s}",
                     seed=SEED + s)
        pcts.append(o.get("pctA", np.nan))
        print(f"set {s:2d} drift {drift:.2f}: trades {o['n']:5d} (Null A median {o.get('cntA', 0):.0f})  "
              f"long {100*o.get('long_share', np.nan):5.1f}%  win {100*o.get('win', np.nan):5.1f}%  "
              f"mean {o.get('mean', np.nan):+.3f}R  pct vs Null A {o.get('pctA', np.nan):5.1f}  vs Null B {o.get('pctB', np.nan):5.1f}",
              flush=True)
    pcts = np.array(pcts)
    print(f"\nmean percentile vs Null A {np.nanmean(pcts):.1f}; above 95: {int(np.sum(pcts > 95))} of {nsets}; "
          f"below 5: {int(np.sum(pcts < 5))}")
    ok = 35 <= np.nanmean(pcts) <= 65 and np.sum(pcts > 95) <= 3
    print("NOISE CHECK " + ("PASSED" if ok else "FAILED"))


# ---------- self-test ----------
def selftest():
    rng = np.random.default_rng(1)
    d = make_synth(rng, 0.0, 6, years=2)
    P = prepare(d); h4 = P["h4"]
    H, L = h4["HIGH"].to_numpy(), h4["LOW"].to_numpy()
    # 1. H4 bars equal the M30 aggregates, 8 M30 bars per H4 bar on synthetic data
    ok = all(abs(H[b] - d["HIGH"].iloc[h4.i0[b]:h4.i1[b] + 1].max()) < 1e-12 and
             abs(L[b] - d["LOW"].iloc[h4.i0[b]:h4.i1[b] + 1].min()) < 1e-12 for b in (0, 100, 700))
    print(f"H4 bars equal M30 aggregates: {ok}; M30 per H4 bar {sorted(set((h4.i1 - h4.i0 + 1).tolist()))}")
    # 2. SAR against the second implementation
    dots, revs = psar_ref(list(H), list(L))
    same = np.allclose(dots, P["dot"], atol=1e-9) and np.array_equal(revs, np.where(P["flip"])[0])
    print(f"SAR numba vs plain implementation: dots equal {np.allclose(dots, P['dot'], atol=1e-9)}, "
          f"reversals equal {np.array_equal(revs, np.where(P['flip'])[0])} ({len(revs)} reversals on {len(H)} bars)")
    # 3. SAR against TA-Lib (independent library) after the first common reversal
    try:
        import talib
        ref = talib.SAR(H, L, acceleration=AF0, maximum=AFMAX)
        start = np.where(P["flip"])[0][3]
        diff = np.abs(ref[start:] - P["dot"][start:])
        print(f"SAR vs TA-Lib from bar {start}: max abs diff {np.nanmax(diff):.2e}, bars differing > 1e-6: {int((diff > 1e-6).sum())} of {len(diff)}")
    except ImportError:
        print("TA-Lib not installed: comparison skipped")
    # 4. stop in force: long bars have stop <= low of previous two bars, flips exactly where the bar touches the stop
    tro, st = P["tro"], P["stop"]
    idx = np.arange(2, len(H))
    lim_ok = all((st[i] <= min(L[i - 1], L[i - 2]) + 1e-9) if tro[i] == 1 else (st[i] >= max(H[i - 1], H[i - 2]) - 1e-9) for i in idx)
    fl = np.array([(L[i] <= st[i]) if tro[i] == 1 else (H[i] >= st[i]) for i in idx])
    print(f"stop never inside the two previous bars: {lim_ok}; flip == touch of the stop: {bool((fl == P['flip'][2:]).all())}")
    # 5. hand-made paths
    o = np.array([100., 100.5, 101.5, 104., 100.]); h = np.array([100.5, 101., 103.5, 106.5, 100.]); l = np.array([99.5, 99.8, 100.5, 103., 99.])
    c = o.copy(); stopk = np.array([99., 99., 100., 102., 102.])
    print("walk_trail long entry 100, target 106, dot 99/99/100/102: ", walk_trail(o, h, l, c, stopk, 0, 1, 106.0),
          " expected (3, 106.0, 1, 1): target in bar 3 (high 106.5), dot 102 not touched (low 103)")
    stopk2 = np.array([99., 99., 101., 102., 102.])
    print("walk_trail same, dot 101 in bar 2: ", walk_trail(o, h, l, c, stopk2, 0, 1, 106.0),
          " expected (2, 101.0, 1, 0): low 100.5 touches 101")
    o3 = np.array([100., 100.]); h3 = np.array([100., 106.]); l3 = np.array([100., 98.]); c3 = o3.copy()
    print("walk_trail stop and target in one bar: ", walk_trail(o3, h3, l3, c3, np.array([99., 99.]), 0, 1, 103.0),
          " expected (1, 99.0, 1, 0)")
    o4 = np.array([100., 98.5]); h4_ = np.array([100.2, 99.]); l4 = np.array([99.8, 98.]); c4 = o4.copy()
    print("walk_trail gap below the dot: ", walk_trail(o4, h4_, l4, c4, np.array([99., 99.]), 0, 1, 103.0),
          " expected (1, 98.5, 1, 0): exit at the open")
    # 6. rule trades: entry at the open of the bar after a flip, direction = new trend, start risk = dot
    mask = np.zeros(len(h4), bool); mask[WARMUP:] = True
    t, s = rule_trades(d, P, mask)
    oo = d["OPEN"].to_numpy()
    ok = bool((t["ENTRY_M30"].to_numpy() == h4["i0"].to_numpy()[t["FLIP_H4"].to_numpy() + 1]).all()
              and (t["ENTRY"].to_numpy() == oo[t["ENTRY_M30"].to_numpy()]).all()
              and (t["DIR"].to_numpy() == P["trc"][t["FLIP_H4"].to_numpy()]).all())
    no_overlap = bool((t["ENTRY_M30"].to_numpy()[1:] > t["EXIT_M30"].to_numpy()[:-1]).all())
    print(f"rule: {len(t)} trades, entry at next open in the new direction: {ok}; no overlap: {no_overlap}; "
          f"busy {s['busy']}, dropped {s['dropped']}")
    # every exit by stop happens in a flip bar (the indicator and the trade agree)
    stop_exit = t[(t["HIT_TARGET"] == 0) & (t["FINISHED"] == 1)]
    eb = P["m30_h4"][stop_exit["EXIT_M30"].to_numpy()]
    print(f"finished stop exits that fall in a flip bar: {int(P['flip'][eb].sum())} of {len(stop_exit)} (expected all)")
    # 6b. K1-A (supplementary): entry inside the flip bar at the dot (or at an open beyond it), no overlap
    tA, sA = rule_trades_A(d, P, mask)
    in_bar = bool((P["m30_h4"][tA["ENTRY_M30"].to_numpy()] == tA["FLIP_H4"].to_numpy()).all())
    lvl_ok = bool(all((abs(r.ENTRY - P["stop"][r.FLIP_H4]) < 1e-9) or (abs(r.ENTRY - oo[r.ENTRY_M30]) < 1e-9) for r in tA.itertuples()))
    print(f"K1-A: {len(tA)} trades, entry inside the flip bar: {in_bar}; at the dot or at the open: {lvl_ok}; "
          f"no overlap: {bool((tA['ENTRY_M30'].to_numpy()[1:] >= tA['EXIT_M30'].to_numpy()[:-1]).all())}; busy {sA['busy']}")
    # 7. fresh SAR control path: with a huge start risk and a strong one-way series the trade ends at the target
    nbar = 40; i0h = np.arange(nbar) * 2; i1h = i0h + 1
    up = 100 + np.arange(2 * nbar) * 0.5
    oo2 = up.copy(); hh2 = up + 0.4; ll2 = up - 0.1; cc2 = up + 0.3
    Hh = np.array([hh2[a:b + 1].max() for a, b in zip(i0h, i1h)]); Lh = np.array([ll2[a:b + 1].min() for a, b in zip(i0h, i1h)])
    print("walk_fresh long in a steady rise, risk 2: ", walk_fresh(oo2, hh2, ll2, cc2, i0h, i1h, Hh, Lh, 2, 1, 2.0),
          f" expected target (entry {oo2[4]:.1f} + 6 = {oo2[4] + 6:.1f}) reached, flag 1")
    print("walk_fresh short in the same rise, risk 2: ", walk_fresh(oo2, hh2, ll2, cc2, i0h, i1h, Hh, Lh, 2, -1, 2.0),
          f" expected stop at {oo2[4] + 2:.1f} in M30 bar 8 (bars rise 0.5 per M30 bar), flag 0")
    # 8. challenge by hand (same cases as test Q)
    n = 12
    days = np.repeat(np.arange(n), 2)
    Oa = np.full(2 * n, 100.0); Ha = np.full(2 * n, 102.1); La = np.full(2 * n, 99.5)
    k0 = np.arange(0, 2 * n, 2); k1 = k0 + 1
    st_ = challenge(Oa, Ha, La, days.astype(np.int64), k0, k1, np.ones(n, np.int64), np.full(n, 100.0),
                    np.full(n, 1.0), np.full(n, 102.0), 0, 10 ** 6, 0.0)
    print(f"challenge 12 x +2R: {st_}  expected (1, 8, 8)")
    Ld = np.full(12, 98.9); Hd = np.full(12, 100.0); Od = np.full(12, 100.0)
    k0 = np.arange(0, 12, 2); k1 = k0 + 1
    st_ = challenge(Od, Hd, Ld, np.zeros(12, np.int64), k0, k1, np.ones(6, np.int64), np.full(6, 100.0),
                    np.full(6, 1.0), np.full(6, 99.0), 0, 10 ** 6, 0.0)
    print(f"challenge 6 x -1R same day: {st_}  expected (-1, 0, -1): daily loss")
    Ld = np.full(24, 98.9); Hd = np.full(24, 100.0); Od = np.full(24, 100.0)
    k0 = np.arange(0, 24, 2); k1 = k0 + 1
    st_ = challenge(Od, Hd, Ld, np.repeat(np.arange(12), 2).astype(np.int64), k0, k1, np.ones(12, np.int64),
                    np.full(12, 100.0), np.full(12, 1.0), np.full(12, 99.0), 0, 10 ** 6, 0.0)
    print(f"challenge 12 x -1R on 12 days: {st_}  expected (-2, 9, -1): equity under $90,000 in the 10th loss")


# ---------- real data ----------
def datacheck(path):
    sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    d = load(path)
    us = usable_start(d)
    print(f"file SHA-256 {sha} ({'matches' if sha == DATA_SHA else 'DIFFERS FROM'} the hypothesis)")
    print(f"rows {len(d)}, first {d.TIME.iloc[0]}, last {d.TIME.iloc[-1]}, duplicates {int(d.TIME.duplicated().sum())}, "
          f"non-30-min {int((d.TIME.dt.minute % 30 != 0).sum())}, usable start {us.date()}")
    dd = d[d.TIME >= us].reset_index(drop=True)
    P = prepare(dd); h4 = P["h4"]
    sizes = (h4.i1 - h4.i0 + 1)
    print(f"H4 bars {len(h4)}; M30 per H4 bar: {sizes.value_counts().sort_index().to_dict()}")
    print(f"H4 block start hours: {h4.START.dt.hour.value_counts().sort_index().to_dict()}")
    m1 = (h4.DATE >= P1[0]) & (h4.DATE <= P1[1])
    print(f"warm-up ends {h4.START.iloc[WARMUP].date()}; P0 H4 bars {int(((~m1) & (h4.DATE < P1[0])).sum()) - WARMUP}, "
          f"P1 H4 bars {int(m1.sum())}, after P1 {int((h4.DATE > P1[1]).sum())}")
    return sha == DATA_SHA


def run_real(path):
    assert datacheck(path), "data file differs from the hypothesis"
    d = load(path)
    d = d[d.TIME >= usable_start(d)].reset_index(drop=True)
    P = prepare(d); h4 = P["h4"]
    idx = np.arange(len(h4))
    m1 = ((h4.DATE >= P1[0]) & (h4.DATE <= P1[1])).to_numpy()
    m0 = ((h4.DATE < P1[0]).to_numpy()) & (idx >= WARMUP)
    rng = np.random.default_rng(SEED)
    print("\n######## DECISIVE: P1 (1 Nov 2024 to 31 Oct 2026), K1-B, Null A ########")
    o1 = evaluate(d, P, m1, rng, label="P1 decisive", prop=True)
    o1["trades"].to_csv("trades_p1.csv", index=False)
    print("\n######## SUPPLEMENTARY ########")
    o0 = evaluate(d, P, m0, rng, label="P0 supplementary (usable start to 31 Oct 2024)")
    o0["trades"].to_csv("trades_p0.csv", index=False)
    tA, sA = rule_trades_A(d, P, m1)
    dA = describe(d, P, tA)
    print(f"\n== K1-A (stop and reverse inside the bar), P1, supplementary: trades {dA['n']}, win {100*dA['win']:.1f}%, "
          f"mean net R {dA['mean']:+.3f}, PF {dA['pf']:.2f}, targets {dA['targets']}, {dA['usd']:+,.0f} USD, "
          f"max drawdown {dA['dd_pct']:.1f}%, dropped {sA['dropped']}, busy {sA['busy']}")
    print("\n== P3 per year, by entry year (P0 and P1 trades)")
    allt = pd.concat([o0["trades"], o1["trades"]])
    for y, g in allt.groupby(pd.to_datetime(allt["ENTRY_TIME"]).dt.year):
        r = g["R_NET"].to_numpy()
        pf = r[r > 0].sum() / -r[r < 0].sum() if (r < 0).any() else np.inf
        print(f"  {y}: trades {len(r):4d}, win {100*(r > 0).mean():5.1f}%, mean net R {r.mean():+.3f}, PF {pf:.2f}")
    mall = (idx >= WARMUP) & (h4.DATE <= P1[1]).to_numpy()
    tall, _ = rule_trades(d, P, mall)
    pa = prop_sim(d, P, mall, tall, null=None, seed=SEED)
    print(f"\n== challenge with start days over the whole usable period ({pa['ch_first']} to {pa['ch_last']}), supplementary: "
          f"passed {100*pa['ch_pass']:.1f}%, failed daily {100*pa['ch_fail_daily']:.1f}%, max {100*pa['ch_fail_max']:.1f}%, "
          f"not finished {100*pa['ch_open']:.1f}%, median days {pa['ch_med_days']:.0f}")
    print("\n== Claim next to the measurement (C3, descriptive): 256 trades, 45% won, max drawdown 4.1%, worst day -4%, "
          "28 targets, +$61,176, 17 of 24 months; challenge 92% passed, 2.4% failed, 5.8% not finished, median 164 days")


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "--selftest":
        selftest()
    elif a == "--synthetic":
        synthetic(int(sys.argv[2]), sub=int(sys.argv[3]) if len(sys.argv) > 3 else 600)
    elif a == "--datacheck":
        datacheck(sys.argv[2])
    else:
        run_real(a)
