#!/usr/bin/env python3
"""
aab_real.py · Nullius Research
Real-data part of the AI-agent backtest (hypothesis v1.1, v1.2, v1.3, approved 29 Nov 2026).
Imports the rules, path simulators and control groups from aab.py unchanged (selftest 15/15, noise check v1.3 passed).

Usage (folder with the MT5 exports and BTCUSDT_30m_binance.csv; --check also needs the agent's two trade lists,
which are kept privately and not published):
    python aab_real.py --check          translation check in PH for strategies 2 and 4 (v1.2 section 5.2)
    python aab_real.py --run [--n 10000] run 01: PV (decisive) and PH, control group first (v1.2 section 5.3)

Fixed implementation choices (documented, not changed after run 01):
- MT5 server time = New York + 7; RTH 16:30-23:00 server time; a session counts with >= 90% of its 390 minutes;
  a missing minute gets o=h=l=c=previous close, volume 0 (as test R). Index price point 0.01 (spread column x 0.01).
- Indices loaded from 2018-07-02 (indicator warm-up before PV start 2 Jan 2019; indicators over RTH bars only, K3 A).
- Gold: signals on the H1 file, path on the M30 file (H1 = H1 from M30 since May 2017, datacontrole).
- BTCUSDT: 4-hour bars built from 30-minute Binance bars (UTC buckets 00, 04, ... 20), path on 30 minutes.
- Warm-up: no trade before 1000 coarse bars from the start of the data (5x the longest period, 200), relevant for BTC only.
- One run over PV start to PH end per strategy; trades split by entry day. Positions before the start do not exist.
- Mean net per trade: 95% interval by day bootstrap (as tests M, N, R). Profit factor: 95% interval by trade
  bootstrap (as test T). Win rate: Wilson. 10,000 resamples, seed 40.
- Units: indices index points, EURUSD pips, gold USD per ounce, BTC percent of the entry price.
"""
import argparse
import re
import sys
import time

import numpy as np
import pandas as pd

import aab

POINT_INDEX = 0.01
LOAD_FROM_INDEX = "2018-07-02"
WARM_BARS = 1000
MIN_TRADES = 100

FILES = {
    "US500": "US500_M1_201208060000_202611272014.csv",
    "USTEC": "USTEC_M1_201208060000_202611272014.csv",
    "EURUSD": "EURUSD_H1_199001020000_202611272300.csv",
    "XAUUSD_H1": "XAUUSD_H1_199804220000_202611272100.csv",
    "XAUUSD_M30": "XAUUSD_M30_199804220000_202611272130.csv",
    "BTCUSDT": "BTCUSDT_30m_binance.csv",
}

# v1.2 section 2: (PV from, PV to, PH from, PH to); PH of the indices ends on 25 Nov (26/27 Nov incomplete, datacontrole)
PERIODS = {
    1: ("2019-01-02", "2026-08-27", "2026-08-28", "2026-11-27"),
    2: ("2019-01-02", "2026-08-26", "2026-08-27", "2026-11-27"),
    3: ("2019-01-02", "2026-08-27", "2026-08-28", "2026-11-27"),
    4: ("2019-01-02", "2026-08-27", "2026-08-28", "2026-11-27"),
    6: ("2015-01-02", "2026-02-25", "2026-02-26", "2026-11-25"),
    7: ("2017-06-01", "2026-02-23", "2026-02-24", "2026-11-24"),
    8: ("2017-06-01", "2026-03-01", "2026-03-02", "2026-11-25"),
    9: ("2019-01-01", "2024-09-30", "2024-10-01", "2026-11-27"),
    10: ("2019-01-01", "2024-09-30", "2024-10-01", "2026-11-27"),
}

# claims of the agent (its own report, see the README): trades, win rate %, profit factor (None = not defined)
CLAIMS = {1: (47, 53.19, 1.383), 2: (213, 35.21, 1.282), 3: (5, 40.0, 0.349), 4: (58, 29.31, 0.796),
          6: (45, 26.67, 0.590), 7: (87, 28.74, 0.673), 8: (43, 37.21, 1.586), 9: (93, 40.86, 0.983),
          10: (1, 100.0, None)}

UNIT = {"US500": ("pt", 1.0), "USTEC": ("pt", 1.0), "EURUSD": ("pip", 1e4), "XAUUSD": ("USD", 1.0),
        "BTCUSDT": ("%", 1.0)}


# ------------------------------------------------------------ reading
def load_mt5(path):
    """As test N and R."""
    with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
        head = f.readline()
    sep = "\t" if "\t" in head else (";" if ";" in head else ",")
    df = pd.read_csv(path, sep=sep)
    df.columns = [c.strip().strip("<>").lower() for c in df.columns]
    raw = df["date"].astype(str) + " " + df["time"].astype(str)
    ts = pd.to_datetime(raw, format="%Y.%m.%d %H:%M:%S", errors="coerce")
    out = pd.DataFrame({"open": df["open"].astype(float).values, "high": df["high"].astype(float).values,
                        "low": df["low"].astype(float).values, "close": df["close"].astype(float).values,
                        "vol": df["tickvol"].astype(float).values, "spread": df["spread"].astype(float).values},
                       index=pd.DatetimeIndex(ts, name="ts"))
    out = out[~out.index.isna()]
    return out[~out.index.duplicated(keep="first")].sort_index()


def load_intraday(name):
    m1 = load_mt5(FILES[name])
    m1 = m1[m1.index >= LOAD_FROM_INDEX]
    minute = (m1.index.hour * 60 + m1.index.minute).values
    date = m1.index.normalize()
    o, h, l, c = (m1[k].values for k in ("open", "high", "low", "close"))
    v, sp = m1["vol"].values, m1["spread"].values * POINT_INDEX
    bounds = np.flatnonzero(np.r_[True, date[1:] != date[:-1], True])
    rows, days, dropped = [], [], []
    S, L = aab.RTH_START_SERVER, aab.RTH_LEN
    for a, b in zip(bounds[:-1], bounds[1:]):
        day = date[a]
        if day.dayofweek >= 5:
            continue
        m = minute[a:b]
        sel = (m >= S) & (m < S + L)
        if sel.sum() == 0:
            continue
        if sel.sum() < aab.MIN_SESSION_FRAC * L:
            dropped.append((day.date(), int(sel.sum())))
            continue
        idx = a + np.flatnonzero(sel)
        pos = minute[idx] - S
        arr = np.full((6, L), np.nan)
        for j, src in enumerate((o, h, l, c, v, sp)):
            arr[j, pos] = src[idx]
        if np.isnan(arr[0, 0]):
            arr[0:4, 0] = o[idx[0]]
            arr[4, 0] = 0.0
            arr[5, 0] = sp[idx[0]]
        for t in range(1, L):
            if np.isnan(arr[3, t]):
                arr[0:4, t] = arr[3, t - 1]
                arr[4, t] = 0.0
                arr[5, t] = arr[5, t - 1]
        rows.append(arr)
        days.append(day)
    A = np.stack(rows)
    mk = aab.Intraday(A[:, 0], A[:, 1], A[:, 2], A[:, 3], A[:, 4], A[:, 5], days, name)
    return mk, dropped


def load_bars(name):
    if name == "EURUSD":
        d = load_mt5(FILES["EURUSD"])
        o, h, l, c = (d[k].values for k in ("open", "high", "low", "close"))
        return aab.Bars(o, h, l, c, d.index, o, h, l, c, np.arange(len(o)), "EURUSD")
    if name == "XAUUSD":
        H = load_mt5(FILES["XAUUSD_H1"])
        F = load_mt5(FILES["XAUUSD_M30"])
        fs = np.searchsorted(F.index.values, H.index.values)
        return aab.Bars(H["open"].values, H["high"].values, H["low"].values, H["close"].values, H.index,
                        F["open"].values, F["high"].values, F["low"].values, F["close"].values, fs, "XAUUSD")
    b = pd.read_csv(FILES["BTCUSDT"])
    t = pd.to_datetime(b["open_time_ms"], unit="ms")
    b.index = t
    b = b[~b.index.duplicated(keep="first")].sort_index()
    bucket = b.index.floor("4h")
    g = b.groupby(bucket)
    H = pd.DataFrame({"open": g["open"].first(), "high": g["high"].max(), "low": g["low"].min(),
                      "close": g["close"].last()})
    fs = np.searchsorted(b.index.values, H.index.values)
    return aab.Bars(H["open"].values, H["high"].values, H["low"].values, H["close"].values, H.index,
                    b["open"].values, b["high"].values, b["low"].values, b["close"].values, fs, "BTCUSDT")


# ------------------------------------------------------------ trades per strategy, one run, split by entry day
def trades(s, mk):
    pv0, pv1, ph0, ph1 = (pd.Timestamp(x) for x in PERIODS[s])
    market, fn = aab.STRATS[s]
    if market in ("US500", "USTEC"):
        tr = fn(mk, pv0, ph1)
        tr["date"] = mk.days[tr["day"].values]
    else:
        t_from = max(pv0, mk.t[min(WARM_BARS, len(mk.t) - 1)])
        tr = fn(mk, t_from, ph1 + pd.Timedelta(hours=23, minutes=59))
        tr["date"] = pd.DatetimeIndex(tr["t"]).normalize()
    pv = tr[(tr["date"] >= pv0) & (tr["date"] <= pv1)].reset_index(drop=True)
    ph = tr[(tr["date"] >= ph0) & (tr["date"] <= ph1)].reset_index(drop=True)
    pv.attrs.update(tr.attrs)
    return pv, ph


# ------------------------------------------------------------ statistics (v1.1 section 9)
def wilson(k, n, z=1.96):
    if n == 0:
        return np.nan, np.nan
    p = k / n
    d = 1 + z * z / n
    m = (p + z * z / (2 * n)) / d
    hw = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return m - hw, m + hw


def pf(x):
    g, l_ = x[x > 0].sum(), -x[x < 0].sum()
    return np.inf if l_ == 0 else g / l_


def boot_pf(x, rng, B=aab.N_NULL):
    out = np.empty(B)
    n = len(x)
    for a in range(0, B, 500):
        b = min(B, a + 500)
        s = x[rng.integers(0, n, (b - a, n))]
        pos = np.where(s > 0, s, 0).sum(1)
        neg = -np.where(s < 0, s, 0).sum(1)
        out[a:b] = np.where(neg > 0, pos / np.where(neg > 0, neg, 1), np.inf)
    return np.percentile(out, [2.5, 97.5])


def boot_day_mean(x, dates, rng, B=aab.N_NULL):
    g = pd.Series(x).groupby(np.asarray(dates)).agg(["sum", "count"])
    s, c = g["sum"].values, g["count"].values
    D = len(s)
    out = np.empty(B)
    for a in range(0, B, 500):
        b = min(B, a + 500)
        idx = rng.integers(0, D, (b - a, D))
        out[a:b] = s[idx].sum(1) / c[idx].sum(1)
    return np.percentile(out, [2.5, 97.5])


def longest_loss_run(x):
    best = cur = 0
    for v in x:
        cur = cur + 1 if v <= 0 else 0
        best = max(best, cur)
    return best


def describe(s, tr, label, mk=None, with_null=True, nruns=aab.N_NULL):
    market = aab.STRATS[s][0]
    u, f = UNIT[market]
    L = [f"-- {label}"]
    n = len(tr)
    if n == 0:
        return L + ["   no trades"], None
    rng = np.random.default_rng(aab.SEED_NULL)
    net = tr["net"].values
    res = dict(n=n)
    # control group first (v1.1 section 5)
    if with_null:
        null = aab.null_hold(mk, tr, nruns) if s == 2 else aab.null_coin(tr, nruns)
        p = aab.pct(net.mean(), null)
        res["pct"] = p
        L.append(f"   CONTROL ({'random direction, shuffled holding time' if s == 2 else 'coin flip, mirrored stop and target'}, "
                 f"{nruns} runs, seed {aab.SEED_NULL}): mean net {null.mean() * f:+.4f} {u}, "
                 f"5th-95th pct {np.percentile(null, 5) * f:+.4f} to {np.percentile(null, 95) * f:+.4f}")
        L.append(f"   RULE percentile against control: {p:.1f}  ({int((null >= net.mean()).sum())} of {nruns} runs at or above)")
    k = int((net > 0).sum())
    wlo, whi = wilson(k, n)
    mlo, mhi = boot_day_mean(net, tr["date"].values, rng)
    pfv = pf(net)
    plo, phi = boot_pf(net, rng)
    res.update(wr=100 * k / n, wr_hi=100 * whi, pf=pfv, pf_hi=phi, mean=net.mean())
    L.append(f"   trades {n}{'  INSUFFICIENT (< 100)' if n < MIN_TRADES else ''}; days with trades {tr['date'].nunique()}")
    L.append(f"   win rate net {100 * k / n:.1f}% (95% {100 * wlo:.1f}-{100 * whi:.1f})")
    L.append(f"   mean net per trade {net.mean() * f:+.4f} {u} (95% day bootstrap {mlo * f:+.4f} to {mhi * f:+.4f}); "
             f"gross {tr['gross'].mean() * f:+.4f} {u}; mean cost {tr['cost'].mean() * f:.4f} {u}")
    L.append(f"   profit factor net {pfv:.3f} (95% {plo:.3f}-{phi:.3f}); gross {pf(tr['gross'].values):.3f}")
    if "sd" in tr:
        r = net / tr["sd"].values
        L.append(f"   mean net {r.mean():+.4f} R; sum {r.sum():+.1f} R")
    L.append(f"   longest run of losing trades {longest_loss_run(net)}; sum net {net.sum() * f:+.1f} {u}")
    for m_, nm in ((0, "0x"), (2, "2x")):
        x = tr["gross"].values - m_ * tr["cost"].values
        L.append(f"   costs {nm}: mean {x.mean() * f:+.4f} {u}, win {100 * (x > 0).mean():.1f}%, PF {pf(x):.3f}")
    for sd_, nm in ((1, "long"), (-1, "short")):
        sel = tr["dir"].values == sd_
        if sel.any():
            L.append(f"   {nm}: {sel.sum()} ({100 * sel.mean():.1f}%), mean net {net[sel].mean() * f:+.4f} {u}, "
                     f"win {100 * (net[sel] > 0).mean():.1f}%")
    if "why" in tr:
        L.append("   exits: " + ", ".join(f"{k_} {v}" for k_, v in tr["why"].value_counts().items()))
    if "both_sides" in tr.attrs:
        L.append(f"   strategy 4: days on which one minute touched both sides: {tr.attrs['both_sides']} (whole run)")
    yr = pd.Series(net).groupby(pd.DatetimeIndex(tr["date"]).year)
    for y, g in yr:
        L.append(f"   {y}: {len(g)} trades, sum {g.sum() * f:+.1f} {u}, mean {g.mean() * f:+.4f}, "
                 f"win {100 * (g > 0).mean():.1f}%")
    return L, res


def write_csv(s, tr, mk, path):
    """One row per trade. Indices: New York times of entry and exit; bar markets: entry bar time (server time,
    UTC for BTC). Net in the units of UNIT (points, pips, USD, percent)."""
    market = aab.STRATS[s][0]
    u, f = UNIT[market]
    out = pd.DataFrame({"date": pd.DatetimeIndex(tr["date"]).strftime("%Y-%m-%d"), "dir": tr["dir"].values})
    if market in ("US500", "USTEC"):
        hm = lambda m: [f"{(570 + int(x)) // 60:02d}:{(570 + int(x)) % 60:02d}" for x in m]
        out["entry_time_ny"] = hm(tr["m0"].values)
        out["exit_time_ny"] = hm(np.minimum(tr["xm"].values + (0 if s == 2 else 1), 390))
    else:
        out["entry_bar"] = pd.DatetimeIndex(tr["t"]).strftime("%Y-%m-%d %H:%M")
    out["entry"] = tr["px"].values
    out["exit"] = tr["xp"].values
    if "sd" in tr:
        out["stop_dist"] = tr["sd"].values * (f if market != "BTCUSDT" else 1.0)
    out["why"] = tr["why"].values
    out[f"gross_{u}"] = tr["gross"].values * f
    out[f"cost_{u}"] = tr["cost"].values * f
    out[f"net_{u}"] = tr["net"].values * f
    out.round(6).to_csv(path, index=False)


# ------------------------------------------------------------ translation check (v1.2 section 5.2)
MON = {m: i for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}


def parse_agent(path, utc):
    rows = []
    for line in open(path, encoding="utf-8"):
        line = line.strip().lstrip(">").strip()
        if not line.startswith("|") or "Date" in line or "---" in line:
            continue
        c = [x.strip() for x in line.strip("|").split("|")]
        mo, dd = c[0].split()
        date = pd.Timestamp(2026, MON[mo], int(dd))
        side = 1 if c[1].lower().startswith("long") else -1
        if utc:
            t_in = re.findall(r"(\d\d):(\d\d)", c[2])[0]
            t_out = re.findall(r"(\d\d):(\d\d)", c[3])[0]
        else:
            t_in, t_out = re.findall(r"(\d\d):(\d\d)", c[2])[:2]
        to_min = lambda t: int(t[0]) * 60 + int(t[1])
        a, b = to_min(t_in), to_min(t_out)
        if utc:   # 2026: New York on UTC-4 until 31 Oct, UTC-5 from 1 Nov
            off = 240 if date < pd.Timestamp("2026-11-01") else 300
            a, b = a - off, b - off
        rows.append((date, side, a, b))
    return pd.DataFrame(rows, columns=["date", "dir", "in", "out"])


def hhmm(m):
    return f"{int(m) // 60:02d}:{int(m) % 60:02d}"


def ours_bar_times(s, tr):
    """Entry and exit as 5-minute bar open times, New York minutes since midnight (as the agent lists them)."""
    base = 9 * 60 + 30
    if s == 2:
        e = base + tr["m0"].values
        x = np.where(tr["xm"].values >= aab.RTH_LEN, base + 385, base + tr["xm"].values)
    else:
        e = base + (tr["m0"].values // 5) * 5
        x = base + (tr["xm"].values // 5) * 5
    return pd.DataFrame({"date": tr["date"].values, "dir": tr["dir"].values, "in": e, "out": x})


def compare(s, ours, theirs):
    L = [f"== strategy {s}: agent's list {len(theirs)} trades ({theirs['date'].min().date()} to "
         f"{theirs['date'].max().date()}), ours in those days"]
    days = sorted(set(theirs["date"]))
    o = ours[ours["date"].isin(days)]
    L.append(f"   our trades on those days: {len(o)}; agent's: {len(theirs)}")
    same_in = same_all = 0
    used = set()
    rows = []
    for _, t in theirs.iterrows():
        cand = o[(o["date"] == t["date"]) & (o["in"] == t["in"])]
        if len(cand):
            j = cand.index[0]
            used.add(j)
            r = cand.iloc[0]
            same_in += 1
            ok = (r["dir"] == t["dir"]) and (r["out"] == t["out"])
            same_all += ok
            rows.append(f"   {t['date'].date()} {'L' if t['dir'] > 0 else 'S'} {hhmm(t['in'])}->{hhmm(t['out'])} | ours "
                        f"{'L' if r['dir'] > 0 else 'S'} {hhmm(r['in'])}->{hhmm(r['out'])} {'same' if ok else 'DIFFERENT'}")
        else:
            rows.append(f"   {t['date'].date()} {'L' if t['dir'] > 0 else 'S'} {hhmm(t['in'])}->{hhmm(t['out'])} | ours: none at this entry")
    extra = o[~o.index.isin(used)]
    L.append(f"   same entry bar: {same_in} of {len(theirs)}; same entry, direction and exit bar: {same_all}")
    L.append(f"   our trades without a match on those days: {len(extra)}")
    L += rows
    for _, r in extra.iterrows():
        L.append(f"   extra ours: {r['date'].date()} {'L' if r['dir'] > 0 else 'S'} {hhmm(r['in'])}->{hhmm(r['out'])}")
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--csv", action="store_true", help="with --run: write trades_sN_PV.csv and trades_sN_PH.csv")
    ap.add_argument("--n", type=int, default=aab.N_NULL)
    ap.add_argument("--strats", default="1,2,3,4,6,7,8,9,10")
    a = ap.parse_args()
    t0 = time.time()
    cache = {}

    def market(name):
        if name not in cache:
            cache[name] = load_intraday(name) if name in ("US500", "USTEC") else (load_bars(name), [])
        return cache[name]

    if a.check:
        for s, path, utc in ((2, "bron/prompt02-antwoord.md", False), (4, "bron/prompt04-antwoord.md", True)):
            mk, dropped = market(aab.STRATS[s][0])
            _, ph = trades(s, mk)
            theirs = parse_agent(path, utc)
            for x in compare(s, ours_bar_times(s, ph), theirs):
                print(x, flush=True)
        print(f"({time.time() - t0:.0f} s)")
        return
    if a.run:
        summary = []
        for s in [int(x) for x in a.strats.split(",")]:
            name = aab.STRATS[s][0]
            mk, dropped = market(name)
            pv, ph = trades(s, mk)
            n_c, wr_c, pf_c = CLAIMS[s]
            print(f"\n==== STRATEGY {s} ({name}) · PV {PERIODS[s][0]} to {PERIODS[s][1]} · PH {PERIODS[s][2]} to {PERIODS[s][3]}")
            print(f"   claim of the agent (own window, own costs): trades {n_c}, win rate {wr_c}%, PF {pf_c}")
            if dropped:
                inw = [d for d in dropped if str(d[0]) >= PERIODS[s][0]]
                print(f"   index sessions dropped (< 90% of minutes) from PV start: {len(inw)}; in PH: "
                      + ", ".join(f"{d} ({m})" for d, m in inw if str(d) >= PERIODS[s][2]))
            if a.csv:
                for lab, tr in (("PV", pv), ("PH", ph)):
                    write_csv(s, tr, mk, f"trades_s{s}_{lab}.csv")
            Lv, rv = describe(s, pv, "PV (decisive)", mk, True, a.n)
            Lh, rh = describe(s, ph, "PH (agent's window, descriptive)", mk, True, a.n)
            for x in Lv + Lh:
                print(x, flush=True)
            if rv is not None:
                insuff = rv["n"] < MIN_TRADES
                c1 = "insufficient" if insuff else ("not falsified" if rv["pct"] > 99.5 else "FALSIFIED")
                c2pf = "not testable" if pf_c is None else ("insufficient" if insuff else
                                                            ("FALSIFIED" if rv["pf_hi"] < pf_c else "not falsified"))
                c2wr = "insufficient" if insuff else ("FALSIFIED" if rv["wr_hi"] < wr_c else "not falsified")
                print(f"   C1 (pct > 99.5): {c1} (pct {rv['pct']:.1f}) | C2 PF: {c2pf} (upper {rv['pf_hi']:.3f} vs {pf_c}) | "
                      f"C2 win rate: {c2wr} (upper {rv['wr_hi']:.1f}% vs {wr_c}%)")
                summary.append((s, rv["n"], rv["pct"], c1, c2pf, c2wr, rh["n"] if rh else 0))
        print("\n==== SUMMARY PV")
        for r in summary:
            print(f"   strategy {r[0]:2d}: trades {r[1]}, percentile {r[2]:.1f}, C1 {r[3]}, C2 PF {r[4]}, C2 win {r[5]} | PH trades {r[6]}")
        over = sum(1 for r in summary if r[2] > 95)
        print(f"   C3: {over} of 10 prompts above percentile 95 (strategy 5 failed, counts as not above); limit 3 -> "
              f"{'not falsified' if over >= 3 else 'FALSIFIED'}; mean percentile of the nine {np.mean([r[2] for r in summary]):.1f}")
        print(f"({time.time() - t0:.0f} s)")
        return
    ap.print_help()


if __name__ == "__main__":
    main()
