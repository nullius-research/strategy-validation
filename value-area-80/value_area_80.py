"""Test W: the Market Profile "80% rule" on the Nasdaq 100 (USTEC M1, regular session 9:30-16:00 New York).

Follows hypothesis v1.0 (hypothese-value-area-80.md, 5 Dec 2026): TPO value area decisive (volume value area from tick
volume as an extra), K1-A (a bracket is inside if its range touches the value area), K2-A (stop at the session extreme
before entry plus 1 point), K3-A (Null A: twin on a random other day, same time of day, same distances in ATR, coin flip).
Deterministic, no LLM on price data.

Usage:
    python value_area_80.py --selftest
    python value_area_80.py --noise [--sets 24] [--seed 7] [--n 2000]
    python value_area_80.py <M1.csv> --datacheck
    python value_area_80.py <M1.csv> --run [--n 10000] [--out dir]

Input: MT5 export with <DATE> <TIME> <OPEN> <HIGH> <LOW> <CLOSE> <TICKVOL> <VOL> <SPREAD>, server time = New York + 7.
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd
from numba import njit

SERVER_MINUS_NY = 7 * 60      # section 3.2
RTH0 = 9 * 60 + 30            # 9:30 New York
NMIN = 390                    # minutes 9:30-16:00
NBR = 13                      # 30-minute brackets
VALID_SHARE = 0.90
VA_SHARE = 0.70
ROW = 1.0                     # row height in index points (3.4)
LAST_SECOND_BRACKET = 11      # bracket 15:00-15:30 is the last that may complete a setup (3.7)
STOP_PAD = 1.0                # K2-A
SLIP = 1.0                    # points per side (section 4)
POINT = 0.01                  # spread column unit (as test R and S)
ATR_LEN = 14
SEED_NULL = 41
N_NULL = 10000
P1 = ("2020-01-02", "2026-11-05")
P0 = ("2017-01-01", "2019-12-31")
VOL_CUT = "2026-04-01"        # volume version also without April-November 2026 (section 2.2)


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
    keep = ~ts.isna()
    df, ts = df[keep.values], ts[keep]
    tmin = ts.values.astype("datetime64[m]").astype(np.int64)
    order = np.argsort(tmin, kind="stable")
    tmin = tmin[order]
    u = np.r_[True, tmin[1:] != tmin[:-1]]
    g = lambda k: df[k].astype(float).values[order][u]
    return {"t": tmin[u], "o": g("open"), "h": g("high"), "l": g("low"), "c": g("close"),
            "tv": g("tickvol"), "sp": g("spread") * POINT}


# ------------------------------------------------------------ preparation (3.2, 3.3)
def prepare(m1):
    ny = m1["t"] - SERVER_MINUS_NY
    day = ny // 1440
    tod = ny % 1440
    rth = (tod >= RTH0) & (tod < RTH0 + NMIN)
    day, col = day[rth], (tod[rth] - RTH0)
    days = np.unique(day)
    r = np.searchsorted(days, day)
    nd = len(days)
    G = {}
    for k in ("o", "h", "l", "c", "tv", "sp"):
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
    nd = len(days)
    # brackets
    with np.errstate(all="ignore"):
        H3 = G["h"].reshape(nd, NBR, 30); L3 = G["l"].reshape(nd, NBR, 30); C3 = G["c"].reshape(nd, NBR, 30)
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            bh = np.nanmax(H3, 2); bl = np.nanmin(L3, 2)
            dh = np.nanmax(G["h"], 1); dl = np.nanmin(G["l"], 1)
    bc = np.full((nd, NBR), np.nan)
    for j in range(NBR):
        blk = C3[:, j, :]
        fin = np.isfinite(blk)
        lastidx = np.where(fin.any(1), 29 - np.argmax(fin[:, ::-1], 1), -1)
        ok = lastidx >= 0
        bc[ok, j] = blk[np.flatnonzero(ok), lastidx[ok]]
    fin = np.isfinite(G["c"])
    lastc = 389 - np.argmax(fin[:, ::-1], 1)
    dc = G["c"][np.arange(nd), lastc]
    # Wilder ATR(14) on daily RTH bars of valid days; value known before the open of day k = ATR through k-1
    tr = np.empty(nd)
    tr[0] = dh[0] - dl[0]
    pc = dc[:-1]
    tr[1:] = np.maximum(dh[1:] - dl[1:], np.maximum(np.abs(dh[1:] - pc), np.abs(dl[1:] - pc)))
    atr = np.full(nd, np.nan)
    if nd >= ATR_LEN:
        atr[ATR_LEN - 1] = tr[:ATR_LEN].mean()
        for k in range(ATR_LEN, nd):
            atr[k] = (atr[k - 1] * (ATR_LEN - 1) + tr[k]) / ATR_LEN
    atr_prev = np.r_[np.nan, atr[:-1]]
    yr = pd.to_datetime(days * 86400, unit="s").year.values
    med = {}
    for y in np.unique(yr):
        s = G["sp"][yr == y]
        s = s[np.isfinite(s) & (s > 0)]
        med[y] = float(np.median(s)) if len(s) else 0.0
    date = pd.to_datetime(days * 86400, unit="s")
    return {"G": G, "days": days, "date": date, "yr": yr, "bh": bh, "bl": bl, "bc": bc, "dh": dh, "dl": dl,
            "dc": dc, "atr_prev": atr_prev, "medsp": med}


# ------------------------------------------------------------ value area (3.4, 3.5)
def _expand(cnt, poc):
    total = cnt.sum()
    lo = hi = poc
    acc = cnt[poc]
    n = len(cnt)
    while acc < VA_SHARE * total - 1e-9:
        up = cnt[hi + 1] if hi + 1 < n else -1.0
        dn = cnt[lo - 1] if lo - 1 >= 0 else -1.0
        if up > dn:
            hi += 1; acc += up
        elif dn > up:
            lo -= 1; acc += dn
        else:
            hi += 1; lo -= 1; acc += up + dn
    return lo, hi


def _poc(cnt, base, dlo, dhi):
    m = cnt.max()
    cand = np.flatnonzero(cnt >= m - 1e-12)
    mid = (dlo + dhi) / 2.0
    centers = base + (cand + 0.5) * ROW
    d = np.abs(centers - mid)
    best = cand[d <= d.min() + 1e-12]
    return int(best.min())


def va_tpo(bl, bh):
    ok = np.isfinite(bl) & np.isfinite(bh)
    bl, bh = bl[ok], bh[ok]
    base = np.floor(bl.min() / ROW) * ROW
    top = np.floor(bh.max() / ROW) * ROW
    n = int(round((top - base) / ROW)) + 1
    cnt = np.zeros(n)
    for a, b in zip(bl, bh):
        i0 = int(round((np.floor(a / ROW) * ROW - base) / ROW))
        i1 = int(round((np.floor(b / ROW) * ROW - base) / ROW))
        cnt[i0:i1 + 1] += 1.0
    poc = _poc(cnt, base, bl.min(), bh.max())
    lo, hi = _expand(cnt, poc)
    return base + lo * ROW, base + (hi + 1) * ROW


def va_vol(l, h, tv):
    ok = np.isfinite(l) & np.isfinite(h) & np.isfinite(tv)
    l, h, tv = l[ok], h[ok], tv[ok]
    base = np.floor(l.min() / ROW) * ROW
    top = np.floor(h.max() / ROW) * ROW
    n = int(round((top - base) / ROW)) + 1
    cnt = np.zeros(n)
    i0 = np.round((np.floor(l / ROW) * ROW - base) / ROW).astype(int)
    i1 = np.round((np.floor(h / ROW) * ROW - base) / ROW).astype(int)
    w = tv / (i1 - i0 + 1)
    diff = np.zeros(n + 1)
    np.add.at(diff, i0, w)
    np.add.at(diff, i1 + 1, -w)
    cnt = np.cumsum(diff)[:n]
    if cnt.sum() <= 0:
        return np.nan, np.nan
    poc = _poc(cnt, base, l.min(), h.max())
    lo, hi = _expand(cnt, poc)
    return base + lo * ROW, base + (hi + 1) * ROW


def all_va(P, kind):
    nd = len(P["days"])
    VAL = np.full(nd, np.nan); VAH = np.full(nd, np.nan)
    for k in range(nd):
        if kind == "tpo":
            VAL[k], VAH[k] = va_tpo(P["bl"][k], P["bh"][k])
        else:
            G = P["G"]
            VAL[k], VAH[k] = va_vol(G["l"][k], G["h"][k], G["tv"][k])
    return VAL, VAH


# ------------------------------------------------------------ paths (3.10, 3.11, section 4)
@njit(cache=True)
def first_col(o, start):
    for m in range(start, o.shape[0]):
        if not np.isnan(o[m]):
            return m
    return -1


@njit(cache=True)
def hit_target(h, l, start, d, target):
    for m in range(start, h.shape[0]):
        if np.isnan(h[m]):
            continue
        if d > 0 and h[m] >= target:
            return 1
        if d < 0 and l[m] <= target:
            return 1
    return 0


@njit(cache=True)
def trade_exit(o, h, l, c, start, d, target, stop, use_stop):
    """Exit price and code (1 target, 2 stop, 3 close at 16:00). Entry at o[start]."""
    last = -1
    for m in range(start, o.shape[0]):
        if np.isnan(o[m]):
            continue
        last = m
        if m > start:
            if use_stop and ((d < 0 and o[m] >= stop) or (d > 0 and o[m] <= stop)):
                return o[m], 2
            if (d < 0 and o[m] <= target) or (d > 0 and o[m] >= target):
                return o[m], 1
        sh = use_stop and ((d < 0 and h[m] >= stop) or (d > 0 and l[m] <= stop))
        if sh:
            return stop, 2
        if m > start and ((d < 0 and l[m] <= target) or (d > 0 and h[m] >= target)):
            return target, 1
    return c[last], 3


def spread_of(P, k, m):
    s = P["G"]["sp"][k, m]
    if not np.isfinite(s) or s <= 0:
        s = P["medsp"][P["yr"][k]]
    return s


# ------------------------------------------------------------ setups (3.6 to 3.12)
def find_setups(P, VAL, VAH, k1="A", day_mask=None):
    G = P["G"]
    rows = []
    cnt = {"days": 0, "open_out": 0, "no_open_bar": 0, "no_accept": 0, "already": 0, "setups": 0, "no_prev_va": 0}
    nd = len(P["days"])
    for k in range(1, nd):
        if day_mask is not None and not day_mask[k]:
            continue
        cnt["days"] += 1
        val, vah = VAL[k - 1], VAH[k - 1]
        if not np.isfinite(val):
            cnt["no_prev_va"] += 1; continue
        O = G["o"][k, 0]
        if not np.isfinite(O):
            cnt["no_open_bar"] += 1; continue
        if val <= O <= vah:
            continue
        cnt["open_out"] += 1
        d = -1 if O > vah else 1
        target = val if d < 0 else vah
        bl, bh, bc = P["bl"][k], P["bh"][k], P["bc"][k]
        if k1 == "A":
            ins = np.isfinite(bl) & (bl <= vah) & (bh >= val)
        else:
            ins = np.isfinite(bc) & (bc >= val) & (bc <= vah)
        j2 = -1
        for j in range(1, LAST_SECOND_BRACKET + 1):
            if ins[j - 1] and ins[j]:
                j2 = j; break
        if j2 < 0:
            cnt["no_accept"] += 1; continue
        ecol = 30 * (j2 + 1)
        pre_h = np.nanmax(G["h"][k, :ecol]); pre_l = np.nanmin(G["l"][k, :ecol])
        if (d < 0 and pre_l <= target) or (d > 0 and pre_h >= target):
            cnt["already"] += 1; continue
        m = first_col(G["o"][k], ecol)
        if m < 0:
            cnt["no_accept"] += 1; continue
        entry = G["o"][k, m]
        stop = pre_h + STOP_PAD if d < 0 else pre_l - STOP_PAD
        hit = hit_target(G["h"][k], G["l"][k], m, d, target)
        xa, ca = trade_exit(G["o"][k], G["h"][k], G["l"][k], G["c"][k], m, d, target, stop, True)
        xb, cb = trade_exit(G["o"][k], G["h"][k], G["l"][k], G["c"][k], m, d, target, stop, False)
        sp = spread_of(P, k, m)
        rows.append({"k": k, "date": P["date"][k].strftime("%Y-%m-%d"), "year": int(P["yr"][k]), "dir": d,
                     "val": val, "vah": vah, "open": O, "entry_min": m, "entry_ny": f"{(RTH0 + m)//60:02d}:{(RTH0 + m)%60:02d}",
                     "entry": entry, "target": target, "stop": stop, "hit": hit,
                     "exitA": xa, "codeA": ca, "exitB": xb, "codeB": cb, "spread": sp,
                     "dist_target": abs(target - entry), "dist_stop": abs(entry - stop), "atr_prev": P["atr_prev"][k],
                     "va_width": vah - val})
        cnt["setups"] += 1
    T = pd.DataFrame(rows)
    if len(T):
        T = add_results(T)
    return T, cnt


def add_results(T, slip=SLIP):
    for v in ("A", "B"):
        gross = (T["exit" + v] - T["entry"]) * T["dir"]
        T["gross" + v] = gross
        T["net" + v] = gross - T["spread"] - 2 * slip
        T["bps" + v] = T["net" + v] / T["entry"] * 1e4
    T["R_A"] = T["netA"] / T["dist_stop"]
    return T


# ------------------------------------------------------------ Null A (K3-A) and Null B
@njit(cache=True)
def _null_a_table(o, h, l, c, sp, medsp_day, atr, pool, ecol, dA, sA, setup_day):
    ns = len(ecol); npool = len(pool)
    HIT = np.full((ns, npool, 2), -1, np.int8)
    BPS = np.zeros((ns, npool, 2), np.float32)
    for i in range(ns):
        for jj in range(npool):
            k = pool[jj]
            if k == setup_day[i] or np.isnan(atr[k]):
                continue
            m = first_col(o[k], ecol[i])
            if m < 0:
                continue
            e = o[k, m]
            s = sp[k, m]
            if np.isnan(s) or s <= 0:
                s = medsp_day[k]
            for di in range(2):
                d = 1 if di == 0 else -1
                tg = e + d * dA[i] * atr[k]
                st = e - d * sA[i] * atr[k]
                HIT[i, jj, di] = hit_target(h[k], l[k], m, d, tg)
                x, code = trade_exit(o[k], h[k], l[k], c[k], m, d, tg, st, True)
                BPS[i, jj, di] = ((x - e) * d - s - 2.0) / e * 1e4
    return HIT, BPS


@njit(cache=True)
def _null_a_runs(HIT, BPS, nruns, seed):
    np.random.seed(seed)
    ns, npool = HIT.shape[0], HIT.shape[1]
    mh = np.empty(nruns); mb = np.empty(nruns)
    for r in range(nruns):
        sh = 0.0; sb = 0.0; n = 0
        for i in range(ns):
            for _ in range(10000):
                jj = np.random.randint(0, npool)
                di = np.random.randint(0, 2)
                if HIT[i, jj, di] >= 0:
                    sh += HIT[i, jj, di]; sb += BPS[i, jj, di]; n += 1
                    break
        mh[r] = sh / max(n, 1); mb[r] = sb / max(n, 1)
    return mh, mb


def null_a(P, T, pool_mask, nruns, seed):
    G = P["G"]
    pool = np.flatnonzero(pool_mask & np.isfinite(P["atr_prev"])).astype(np.int64)
    use = np.isfinite(T["atr_prev"].values)
    Tu = T[use]
    medsp_day = np.array([P["medsp"][y] for y in P["yr"]])
    HIT, BPS = _null_a_table(G["o"], G["h"], G["l"], G["c"], G["sp"], medsp_day, P["atr_prev"], pool,
                             Tu["entry_min"].values.astype(np.int64),
                             (Tu["dist_target"] / Tu["atr_prev"]).values, (Tu["dist_stop"] / Tu["atr_prev"]).values,
                             Tu["k"].values.astype(np.int64))
    mh, mb = _null_a_runs(HIT, BPS, nruns, seed)
    return mh, mb, int(use.sum())


def null_b(P, T, nruns, seed):
    """Same day, random bracket close 10:00-15:30 inside the value area, same direction and far side (aanvullend)."""
    G = P["G"]
    cands = []
    for _, t in T.iterrows():
        k, d, val, vah, target = int(t["k"]), int(t["dir"]), t["val"], t["vah"], t["target"]
        hits, bps = [], []
        for j in range(0, LAST_SECOND_BRACKET + 1):
            bcj = P["bc"][k, j]
            if not (np.isfinite(bcj) and val <= bcj <= vah):
                continue
            ecol = 30 * (j + 1)
            pre_h = np.nanmax(G["h"][k, :ecol]); pre_l = np.nanmin(G["l"][k, :ecol])
            if (d < 0 and pre_l <= target) or (d > 0 and pre_h >= target):
                continue
            m = first_col(G["o"][k], ecol)
            if m < 0:
                continue
            e = G["o"][k, m]
            stop = pre_h + STOP_PAD if d < 0 else pre_l - STOP_PAD
            hits.append(hit_target(G["h"][k], G["l"][k], m, d, target))
            x, _ = trade_exit(G["o"][k], G["h"][k], G["l"][k], G["c"][k], m, d, target, stop, True)
            bps.append(((x - e) * d - spread_of(P, k, m) - 2 * SLIP) / e * 1e4)
        cands.append((np.array(hits, float), np.array(bps, float)))
    rng = np.random.default_rng(seed)
    mh = np.empty(nruns); mb = np.empty(nruns)
    have = [c for c in cands if len(c[0])]
    for r in range(nruns):
        sh = sb = 0.0
        for hh, bb in have:
            j = rng.integers(0, len(hh)); sh += hh[j]; sb += bb[j]
        mh[r] = sh / max(len(have), 1); mb[r] = sb / max(len(have), 1)
    return mh, mb, len(have)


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
    g = x[x > 0].sum(); l = -x[x < 0].sum()
    return g / l if l > 0 else np.inf


def boot_mean(x, nruns, seed):
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(x), (nruns, len(x)))
    return np.percentile(x[idx].mean(1), [2.5, 97.5])


def streak(x):
    best = cur = 0
    for v in x:
        cur = cur + 1 if v < 0 else 0
        best = max(best, cur)
    return best


def max_dd(x):
    cum = np.cumsum(x)
    return float((cum - np.maximum.accumulate(np.r_[0, cum])[1:]).min()) if len(x) else 0.0


# ------------------------------------------------------------ noise check (section 8)
@njit(cache=True)
def _fake(n_min, start, step_sd, seed, o, h, l, c):
    np.random.seed(seed)
    p = start
    for i in range(n_min):
        o[i] = p; hi = p; lo = p
        for s in range(60):
            p += np.random.normal() * step_sd
            if p > hi: hi = p
            if p < lo: lo = p
        h[i] = hi; l[i] = lo; c[i] = p


def fake_market(ndays, seed, start=15000.0, daily_sd_frac=0.012):
    """Same generator as test S: weekdays, 24 h of minutes, no trend, no effect, spread 1 point, random tick volume."""
    n = ndays * 1440
    o = np.empty(n); h = np.empty(n); l = np.empty(n); c = np.empty(n)
    step = start * daily_sd_frac / np.sqrt(1440 * 60)
    _fake(n, start, step, seed, o, h, l, c)
    tds = []
    d = 11323
    while len(tds) < ndays:
        if (d + 3) % 7 < 5:
            tds.append(d)
        d += 1
    tds = np.array(tds)
    base = (tds - 1) * 1440 + 20 * 60 + SERVER_MINUS_NY
    t = (base[:, None] + np.arange(1440)[None, :]).ravel()
    tv = np.random.default_rng(seed + 1).poisson(50, n).astype(float) + 1
    return {"t": t, "o": o, "h": h, "l": l, "c": c, "tv": tv, "sp": np.full(n, 1.0)}


def noise_check(sets, seed, n, ndays=1500):
    res = []
    for s in range(sets):
        P = prepare(fake_market(ndays, seed * 1000 + s))
        VAL, VAH = all_va(P, "tpo")
        T, cnt = find_setups(P, VAL, VAH, "A")
        mask = np.ones(len(P["days"]), bool)
        mh, mb, _ = null_a(P, T, mask, n, SEED_NULL + s)
        bh_, bb_, _ = null_b(P, T, n, SEED_NULL + s)
        hr = T["hit"].mean()
        r = (len(T), hr, pct(hr, mh), mh.mean(), pct(T["bpsA"].mean(), mb), pct(hr, bh_), bh_.mean())
        res.append(r)
        print(f"set {s:2d}: setups {r[0]:4d}  hit {r[1]*100:5.1f}%  Null A mean {r[3]*100:5.1f}%  pct C2 {r[2]:5.1f}  "
              f"pct bps vs Null A {r[4]:5.1f}  | Null B mean {r[6]*100:5.1f}% pct {r[5]:5.1f}", flush=True)
    a = np.array(res)
    mean = a[:, 2].mean(); hi = int((a[:, 2] > 95).sum())
    ok = 35 <= mean <= 65 and hi <= 2
    print(f"C2 vs Null A (decisive): mean percentile {mean:.1f}, above 95: {hi} of {sets} -> {'PASS' if ok else 'FAIL'}")
    print(f"(aanvullend) bps vs Null A: mean percentile {a[:,4].mean():.1f}, above 95: {int((a[:,4]>95).sum())}")
    print(f"(aanvullend) C2 vs Null B: mean percentile {a[:,5].mean():.1f}, above 95: {int((a[:,5]>95).sum())}")
    print(f"mean setups per set {a[:,0].mean():.1f}; share reaching the far side on noise {a[:,1].mean()*100:.1f}%")
    print("NOISE CHECK " + ("PASSED" if ok else "FAILED"))
    return ok


# ------------------------------------------------------------ self-test (section 8)
def ref_va_tpo(brackets):
    """Second implementation: dictionary of rows, explicit loops."""
    rows = {}
    for a, b in brackets:
        r = int(np.floor(a)); top = int(np.floor(b))
        while r <= top:
            rows[r] = rows.get(r, 0) + 1; r += 1
    keys = sorted(rows)
    lo_p = min(a for a, _ in brackets); hi_p = max(b for _, b in brackets)
    mid = (lo_p + hi_p) / 2
    m = max(rows.values())
    best = None
    for r in keys:
        if rows[r] == m:
            dd = abs(r + 0.5 - mid)
            if best is None or dd < best[0] - 1e-12:
                best = (dd, r)
    inside = {best[1]}
    total = sum(rows.values()); acc = rows[best[1]]
    while acc < 0.7 * total - 1e-9:
        up = max(inside) + 1; dn = min(inside) - 1
        cu = rows.get(up, -1) if up <= keys[-1] else -1
        cd = rows.get(dn, -1) if dn >= keys[0] else -1
        if cu > cd:
            inside.add(up); acc += cu
        elif cd > cu:
            inside.add(dn); acc += cd
        else:
            inside.add(up); inside.add(dn); acc += cu + cd
    return float(min(inside)), float(max(inside) + 1)


def build_days(spec_days):
    """spec_days: list of 390-long lists of (o, h, l, c). Consecutive weekdays from Monday 4 Jan 2021."""
    t, o, h, l, c = [], [], [], [], []
    d = 18631  # 2021-01-04, Monday
    for spec in spec_days:
        while (d + 3) % 7 >= 5:
            d += 1
        for m, (a, b, e, f) in enumerate(spec):
            t.append(d * 1440 + RTH0 + m + SERVER_MINUS_NY)
            o.append(a); h.append(b); l.append(e); c.append(f)
        d += 1
    n = len(t)
    return {"t": np.array(t, np.int64), "o": np.array(o), "h": np.array(h), "l": np.array(l), "c": np.array(c),
            "tv": np.full(n, 10.0), "sp": np.full(n, 0.5)}


def flat_day(lo, hi):
    """Every 30-minute bracket spans lo..hi: minute 0 of each bracket touches lo, minute 1 touches hi."""
    out = []
    mid = (lo + hi) / 2
    for m in range(NMIN):
        if m % 30 == 0:
            out.append((mid, mid, lo, mid))
        elif m % 30 == 1:
            out.append((mid, hi, mid, mid))
        else:
            out.append((mid, mid, mid, mid))
    return out


def path_day(points):
    """points: list of (minute, price); linear path, each minute o=prev close, h/l = range of o and c."""
    pts = dict(points)
    keys = sorted(pts)
    out = []
    prev = pts[keys[0]]
    for m in range(NMIN):
        lo_k = max([k for k in keys if k <= m])
        hi_ks = [k for k in keys if k > m]
        if hi_ks:
            k2 = hi_ks[0]
            p = pts[lo_k] + (pts[k2] - pts[lo_k]) * (m - lo_k) / (k2 - lo_k)
        else:
            p = pts[lo_k]
        o_ = prev if m > 0 else p
        out.append((o_, max(o_, p), min(o_, p), p))
        prev = p
    return out


def selftest():
    ok = True

    def check(name, cond):
        nonlocal ok
        print(("PASS " if cond else "FAIL ") + name)
        ok &= bool(cond)

    # 1 hand example (section 8): rows 100:1 101:2 102:4 103:3 104:1 -> VAL 101, VAH 104
    br = [(100, 104.5), (102, 103.5), (102, 102.5), (101, 103.9)]
    v = va_tpo(np.array([a for a, _ in br]), np.array([b for _, b in br]))
    check(f"hand TPO profile -> VAL 101 VAH 104 (got {v})", v == (101.0, 104.0))
    # 2 flat profile 100..109.99, all rows 13: POC 104, VA rows 101..107 -> VAL 101, VAH 108
    v = va_tpo(np.full(13, 100.0), np.full(13, 109.99))
    check(f"flat TPO profile -> VAL 101 VAH 108 (got {v})", v == (101.0, 108.0))
    # 3 second implementation on 3000 random profiles
    rng = np.random.default_rng(5)
    bad = 0
    for _ in range(3000):
        c0 = rng.uniform(1000, 1100)
        lows = c0 + rng.normal(0, 8, 13).cumsum() * 0.3
        highs = lows + rng.uniform(0.2, 15, 13)
        a = va_tpo(lows, highs)
        b = ref_va_tpo(list(zip(lows, highs)))
        bad += a != b
    check(f"TPO value area equals second implementation on 3000 random profiles (mismatches {bad})", bad == 0)
    # 4 volume profile by hand: two minutes, 100-101.5 tv 2 (rows 100,101 get 1 each), 101-101.2 tv 6 -> row 101: 7
    v = va_vol(np.array([100.0, 101.0]), np.array([101.5, 101.2]), np.array([2.0, 6.0]))
    check(f"hand volume profile -> VAL 101 VAH 102 (got {v})", v == (101.0, 102.0))

    # day scenarios. Previous day flat 100..109.99 -> VAL 101, VAH 108
    prev = flat_day(100.0, 109.99)
    # A: open 112, bracket 0 stays 109..112 (outside), bracket 1 and 2 dip to 107 / 106 -> setup at 11:00, short
    #    then falls to 100 at 13:00 -> target 101 hit
    dayA = path_day([(0, 112), (15, 109.5), (29, 110), (40, 107), (59, 109), (75, 106), (89, 107.5),
                     (120, 106), (210, 100), (389, 100)])
    P = prepare(build_days([prev, dayA]))
    VAL, VAH = all_va(P, "tpo")
    T, cnt = find_setups(P, VAL, VAH, "A")
    check("scenario A: one short setup", len(T) == 1 and T["dir"].iloc[0] == -1)
    if len(T):
        t = T.iloc[0]
        check(f"scenario A: entry 11:00 (got {t['entry_ny']})", t["entry_ny"] == "11:00")
        check(f"scenario A: target 101, stop 113 (got {t['target']}, {t['stop']})", t["target"] == 101 and t["stop"] == 113)
        check("scenario A: far side reached and K2-A exits at target", t["hit"] == 1 and t["codeA"] == 1 and t["exitA"] == 101)
        check(f"scenario A: net = entry-101-0.5-2 (got {t['netA']:.4f})", abs(t["netA"] - (t["entry"] - 101 - 2.5)) < 1e-9)
    # A2 strict (K1-B): bracket closes at 109, 109 (outside 108) -> no setup when closes stay above 108
    dayA2 = path_day([(0, 112), (29, 110), (40, 107), (59, 109), (75, 106), (89, 109), (389, 109)])
    P2 = prepare(build_days([prev, dayA2]))
    V2 = all_va(P2, "tpo")
    TA, _ = find_setups(P2, V2[0], V2[1], "A")
    TB, _ = find_setups(P2, V2[0], V2[1], "B")
    check("scenario A2: K1-A finds a setup, K1-B (close inside) does not", len(TA) == 1 and len(TB) == 0)
    # B: open inside -> no setup
    dayB = path_day([(0, 105), (389, 104)])
    PB = prepare(build_days([prev, dayB])); VB = all_va(PB, "tpo")
    TBb, cB = find_setups(PB, VB[0], VB[1], "A")
    check("scenario B: open inside -> no setup", len(TBb) == 0 and cB["open_out"] == 0)
    # C: open below 98, comes back in, but reaches 108 (far side) before the second bracket ends -> 'already'
    dayC = path_day([(0, 98), (20, 102), (45, 108.5), (60, 104), (389, 104)])
    PC = prepare(build_days([prev, dayC])); VC = all_va(PC, "tpo")
    TC, cC = find_setups(PC, VC[0], VC[1], "A")
    check("scenario C: far side touched before entry -> no trade, counted", len(TC) == 0 and cC["already"] == 1)
    # D: open 112, stays outside until 15:05, then inside 15:05-16:00 -> second inside bracket is 15:30-16:00 -> no setup
    dayD = path_day([(0, 112), (334, 110), (340, 107), (389, 107.5)])
    PD = prepare(build_days([prev, dayD])); VD = all_va(PD, "tpo")
    TD, cD = find_setups(PD, VD[0], VD[1], "A")
    check("scenario D: setup completing after 15:30 -> no trade", len(TD) == 0 and cD["no_accept"] == 1)
    # E: long setup, stop and target in one bar -> stop
    dayE = path_day([(0, 98), (29, 99), (40, 102), (59, 101), (75, 102), (89, 101.5), (100, 101.5)])
    spec = [list(x) for x in dayE]
    spec[95] = (101.5, 108.5, 90.0, 101.5)                  # one bar spans target 108 and the stop below the low
    PE = prepare(build_days([prev, [tuple(x) for x in spec]])); VE = all_va(PE, "tpo")
    TE, _ = find_setups(PE, VE[0], VE[1], "A")
    check("scenario E: long setup", len(TE) == 1 and TE["dir"].iloc[0] == 1)
    if len(TE):
        t = TE.iloc[0]
        check(f"scenario E: stop and target in one bar -> stop (code {t['codeA']}, exit {t['exitA']}, stop {t['stop']})",
              t["codeA"] == 2 and t["exitA"] == t["stop"])
        check("scenario E: C1 (no stop) counts the far side as reached", t["hit"] == 1)
        check("scenario E: K2-B (no stop) exits at the target", t["codeB"] == 1 and t["exitB"] == 108)
    # F: open beyond the stop on a later bar -> exit at that open
    o_ = np.array([100.0, 100, 95]); h_ = np.array([100.5, 100.5, 96]); l_ = np.array([99.5, 99.5, 94]); c_ = o_.copy()
    x, code = trade_exit(o_, h_, l_, c_, 0, 1, 110.0, 97.0, True)
    check(f"gap through the stop exits at the open (got {x}, code {code})", x == 95 and code == 2)
    # G: in the entry bar only the stop counts
    x, code = trade_exit(np.array([100.0, 100]), np.array([111.0, 100.2]), np.array([99.9, 99.8]),
                         np.array([100.0, 100.1]), 0, 1, 110.0, 97.0, True)
    check(f"target inside the entry bar does not count (got code {code})", code == 3)
    print("SELFTEST " + ("PASSED" if ok else "FAILED"))
    return ok


# ------------------------------------------------------------ data check (metadata only)
def datacheck(path):
    m1 = load_mt5(path)
    ny = m1["t"] - SERVER_MINUS_NY
    day = ny // 1440; tod = ny % 1440
    rth = (tod >= RTH0) & (tod < RTH0 + NMIN)
    print(f"file {os.path.basename(path)}: {len(m1['t'])} minute bars, server time "
          f"{pd.to_datetime(m1['t'][0]*60, unit='s')} to {pd.to_datetime(m1['t'][-1]*60, unit='s')}")
    d = pd.DataFrame({"day": day[rth], "tod": tod[rth], "sp": m1["sp"][rth], "tv": m1["tv"][rth]})
    g = d.groupby("day")
    per = pd.DataFrame({"n": g.size(), "has930": g["tod"].min() == RTH0})
    per["wd"] = (per.index.values + 3) % 7
    per["yr"] = pd.to_datetime(per.index.values * 86400, unit="s").year
    per["valid"] = (per["n"] >= VALID_SHARE * NMIN) & (per["wd"] < 5)
    d["yr"] = pd.to_datetime(d["day"].values * 86400, unit="s").year
    print("year | weekdays with RTH bars | valid (>=90% of 390) | valid with a 9:30 bar | median RTH bars | zero-spread share | median spread (pt) | zero-tickvol share | median tickvol")
    for y, q in per[per["wd"] < 5].groupby("yr"):
        dd = d[d["yr"] == y]
        sp = dd["sp"].values
        print(f"{y} | {len(q)} | {int(q['valid'].sum())} | {int((q['valid'] & q['has930']).sum())} | {q['n'].median():.0f} | "
              f"{(sp <= 0).mean():.3f} | {np.median(sp[sp > 0]) if (sp > 0).any() else float('nan'):.2f} | "
              f"{(dd['tv'].values <= 0).mean():.3f} | {np.median(dd['tv'].values):.0f}")


# ------------------------------------------------------------ run 01
def summarize(T, label, emit, nboot=10000):
    n = len(T)
    if n == 0:
        emit(f"{label}: 0 setups"); return
    k = int(T["hit"].sum())
    lo, hi = wilson(k, n)
    emit(f"{label}: setups {n} (long {int((T['dir']>0).sum())}, short {int((T['dir']<0).sum())}){'  INSUFFICIENT (<100)' if n < 100 else ''}")
    emit(f"  C1 far side reached (no stop): {k}/{n} = {k/n*100:.1f}%  (95% Wilson {lo*100:.1f} to {hi*100:.1f})")
    for nm, dd in (("long", T[T["dir"] > 0]), ("short", T[T["dir"] < 0])):
        if len(dd):
            a, b = wilson(int(dd["hit"].sum()), len(dd))
            emit(f"     {nm}: {int(dd['hit'].sum())}/{len(dd)} = {dd['hit'].mean()*100:.1f}% ({a*100:.1f} to {b*100:.1f}){'  insufficient' if len(dd) < 100 else ''}")
    x = T["bpsA"].values
    ci = boot_mean(x, nboot, 7)
    emit(f"  C3 K2-A: mean net {T['netA'].mean():+.2f} pt = {x.mean():+.2f} bps (95% boot {ci[0]:+.2f} to {ci[1]:+.2f}), "
         f"win {(T['netA']>0).mean()*100:.1f}%, PF {pf(T['netA'].values):.2f}, avg win {T.loc[T['netA']>0,'netA'].mean():+.2f} pt, "
         f"avg loss {T.loc[T['netA']<=0,'netA'].mean():+.2f} pt, mean R {T['R_A'].mean():+.3f}")
    emit(f"     exits: target {int((T['codeA']==1).sum())}, stop {int((T['codeA']==2).sum())}, 16:00 {int((T['codeA']==3).sum())}; "
         f"longest losing streak {streak(T['netA'].values)}, max drawdown {max_dd(T['netA'].values):.1f} pt, sum {T['netA'].sum():+.1f} pt")
    for s in (0.0, 1.0, 2.0):
        net = T["grossA"] - T["spread"] - 2 * s
        emit(f"     slippage {s:.0f} pt/side: mean {net.mean():+.2f} pt, PF {pf(net.values):.2f}")
    g = T["grossA"]
    emit(f"     no costs: mean {g.mean():+.2f} pt, PF {pf(g.values):.2f}")
    xb = T["bpsB"].values; cib = boot_mean(xb, nboot, 8)
    emit(f"  K2-B (no stop, aanvullend): mean net {T['netB'].mean():+.2f} pt = {xb.mean():+.2f} bps (95% boot {cib[0]:+.2f} to {cib[1]:+.2f}), "
         f"win {(T['netB']>0).mean()*100:.1f}%, PF {pf(T['netB'].values):.2f}")
    emit(f"  median VA width {T['va_width'].median():.1f} pt, median distance to target {T['dist_target'].median():.1f} pt, "
         f"median stop distance {T['dist_stop'].median():.1f} pt, median spread {T['spread'].median():.2f} pt")


def per_year(T, emit):
    for y, q in T.groupby("year"):
        emit(f"     {y}: setups {len(q)}, far side {q['hit'].mean()*100:.1f}%, mean net K2-A {q['netA'].mean():+.2f} pt, PF {pf(q['netA'].values):.2f}")


def real_run(a):
    out = a.out
    os.makedirs(out, exist_ok=True)
    lines = []

    def emit(s=""):
        print(s, flush=True); lines.append(s)

    m1 = load_mt5(a.csv)
    P = prepare(m1)
    date = P["date"]
    in_p1 = (date >= P1[0]) & (date <= P1[1])
    in_p0 = (date >= P0[0]) & (date <= P0[1])
    emit(f"Test W run 01 · hypothesis v1.0 · data {os.path.basename(a.csv)} · null runs {a.n} · seed {SEED_NULL}")
    emit(f"valid sessions: total {len(P['days'])}, P1 {int(in_p1.sum())}, P0 {int(in_p0.sum())}")
    VA = {"tpo": all_va(P, "tpo"), "vol": all_va(P, "vol")}
    allT = []
    for kind in ("tpo", "vol"):
        for k1 in ("A", "B"):
            for pname, mask in (("P1", np.asarray(in_p1)), ("P0", np.asarray(in_p0))):
                T, cnt = find_setups(P, VA[kind][0], VA[kind][1], k1, mask)
                tag = f"{kind.upper()} K1-{k1} {pname}"
                decisive = kind == "tpo" and k1 == "A" and pname == "P1"
                emit("")
                emit(("=== DECISIVE: " if decisive else "=== aanvullend: ") + tag)
                emit(f"  counts: {cnt}")
                if len(T) == 0:
                    continue
                if decisive or (kind == "tpo" and k1 == "A") or pname == "P1":
                    # look at the control first (section 4)
                    mh, mb, nu = null_a(P, T, mask, a.n, SEED_NULL)
                    emit(f"  Null A (K3-A{' decisive' if decisive else ''}): {nu} twins per run, mean far-side share {mh.mean()*100:.1f}% "
                         f"(p5 {np.percentile(mh,5)*100:.1f}, p95 {np.percentile(mh,95)*100:.1f}), mean net {mb.mean():+.2f} bps")
                    hb, bb, nb = null_b(P, T, a.n, SEED_NULL)
                    emit(f"  Null B (same day, aanvullend): {nb} setups with a candidate, mean far-side share {hb.mean()*100:.1f}% "
                         f"(p5 {np.percentile(hb,5)*100:.1f}, p95 {np.percentile(hb,95)*100:.1f}), mean net {bb.mean():+.2f} bps")
                    hr = T["hit"].mean()
                    emit(f"  C2 percentile of the real far-side share vs Null A: {pct(hr, mh):.1f}; vs Null B: {pct(hr, hb):.1f}")
                    emit(f"  (aanvullend) percentile of mean net bps K2-A vs Null A: {pct(T['bpsA'].mean(), mb):.1f}; vs Null B: {pct(T['bpsA'].mean(), bb):.1f}")
                summarize(T, "  " + tag, emit)
                if decisive:
                    emit("  per year:")
                    per_year(T, emit)
                    T.to_csv(os.path.join(out, "trades_p1.csv"), index=False)
                if kind == "vol" and k1 == "A" and pname == "P1":
                    Tc = T[pd.to_datetime(T["date"]) < VOL_CUT]
                    summarize(Tc, "  VOL K1-A P1 without Apr-Nov 2026", emit)
                T = T.assign(variant=tag)
                allT.append(T)
    pd.concat(allT).to_csv(os.path.join(out, "trades_all_variants.csv"), index=False)
    with open(os.path.join(out, "run01.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="?")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--noise", action="store_true")
    ap.add_argument("--datacheck", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--sets", type=int, default=24)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--n", type=int, default=N_NULL)
    ap.add_argument("--out", default=".")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if a.noise:
        sys.exit(0 if noise_check(a.sets, a.seed, a.n) else 1)
    if a.datacheck:
        datacheck(a.csv); return
    if a.run:
        real_run(a); return
    ap.print_help()


if __name__ == "__main__":
    main()
