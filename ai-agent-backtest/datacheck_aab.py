#!/usr/bin/env python3
"""
datacheck_aab.py · Nullius Research · AI-agent backtest, data check (metadata only, hypothesis v1.1 section 10 step 4).
Prints counts, ranges, gaps, spread fill, timing of the US open and H1/M30 consistency. No strategy signals,
no returns, no price levels are printed.

Usage (in the folder with the MT5 exports):  python datacheck_aab.py > datacontrole_aab.txt
"""
import glob
import hashlib

import numpy as np
import pandas as pd

RTH_START = 16 * 60 + 30   # 09:30 New York = 16:30 server time (NY + 7), as test R
RTH_LEN = 390


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load(path):
    df = pd.read_csv(path, sep="\t")
    df.columns = [c.strip("<>").lower() for c in df.columns]
    ts = pd.to_datetime(df["date"] + " " + df["time"], format="%Y.%m.%d %H:%M:%S")
    df.index = ts
    return df.drop(columns=["date", "time"])


def basic(name, df, path):
    print(f"\n=== {name}  ({path})")
    print(f"sha256 {sha(path)}")
    print(f"rows {len(df)}, first {df.index[0]}, last {df.index[-1]} (server time)")
    print(f"duplicate times {int(df.index.duplicated().sum())}, out of order {int((np.diff(df.index.values).astype('int64') <= 0).sum())}")
    print(f"empty values {int(df[['open', 'high', 'low', 'close']].isna().sum().sum())}")
    bad = (df["high"] < df[["open", "close"]].max(axis=1)) | (df["low"] > df[["open", "close"]].min(axis=1))
    print(f"OHLC inconsistent rows {int(bad.sum())}")
    print(f"bars with tick volume 0: {int((df['tickvol'] == 0).sum())}")


def index_check(name, path, from_="2017-01-01"):
    df = load(path)
    basic(name, df, path)
    d = df[df.index >= from_]
    minute = d.index.hour * 60 + d.index.minute
    day = d.index.normalize()
    rth = (minute >= RTH_START) & (minute < RTH_START + RTH_LEN)
    cnt = pd.Series(1, index=day[rth]).groupby(level=0).sum()
    wk = cnt.index.dayofweek < 5
    cnt = cnt[wk]
    full = cnt >= 0.9 * RTH_LEN
    print(f"RTH sessions (09:30-16:00 NY) from {from_}: {len(cnt)} days with RTH minutes, {int(full.sum())} with >= 90% of 390 minutes")
    for y, g in cnt.groupby(cnt.index.year):
        f = (g >= 0.9 * RTH_LEN)
        print(f"  {y}: days {len(g)}, complete {int(f.sum())}, incomplete {int((~f).sum())}, median minutes {int(g.median())}")
    inc = cnt[~full]
    print("  incomplete days from 2026-08-01: " + ", ".join(f"{t.date()} ({v})" for t, v in inc[inc.index >= '2026-08-01'].items()))
    sp = d.loc[rth, "spread"]
    print(f"spread column in RTH: zero share {float((sp == 0).mean()):.3f}; first day with spread > 0: {sp[sp > 0].index[0].date()}")
    # timing: tick volume 16:30-16:59 against 16:00-16:29 server time, median per year
    v = d["tickvol"]
    pre = v[(minute >= RTH_START - 30) & (minute < RTH_START)].groupby(day[(minute >= RTH_START - 30) & (minute < RTH_START)]).mean()
    post = v[(minute >= RTH_START) & (minute < RTH_START + 30)].groupby(day[(minute >= RTH_START) & (minute < RTH_START + 30)]).mean()
    ratio = (post / pre).dropna()
    print("open jump (tick volume 16:30-16:59 / 16:00-16:29), median per year: " +
          ", ".join(f"{y} {r.median():.2f}" for y, r in ratio.groupby(ratio.index.year)))


def bars_check(name, path, from_, freq_h):
    df = load(path)
    basic(name, df, path)
    d = df[df.index >= from_]
    gaps = np.diff(d.index.values).astype("timedelta64[m]").astype(int)
    step = int(freq_h * 60)
    wkday_gaps = [(d.index[i], g) for i, g in enumerate(gaps) if g > step and d.index[i].dayofweek < 4]
    print(f"from {from_}: bars {len(d)}, gaps larger than one bar on Mon-Thu: {len(wkday_gaps)}")
    for t, g in wkday_gaps[:8]:
        print(f"  after {t}: {g} minutes")
    print("bars per year: " + ", ".join(f"{y} {n}" for y, n in d.groupby(d.index.year).size().items()))
    return df


def gold_consistency(h1, m30, from_="2017-05-01"):
    a = h1[h1.index >= from_]
    b = m30[m30.index >= from_]
    g = b.groupby(b.index.floor("h"))
    agg = pd.DataFrame({"open": g["open"].first(), "high": g["high"].max(), "low": g["low"].min(),
                        "close": g["close"].last(), "n": g["open"].size()})
    j = a.join(agg, rsuffix="_m30", how="inner")
    print(f"\n=== XAUUSD H1 against H1 built from M30 (from {from_})")
    print(f"H1 bars {len(a)}, hours in M30 {len(agg)}, matched {len(j)}; H1 hours without M30 {len(a) - len(j)}")
    for k in ("open", "high", "low", "close"):
        print(f"  {k} equal: {float(np.isclose(j[k], j[k + '_m30'], atol=1e-6).mean()):.4f}")
    print(f"  hours built from one M30 bar only: {int((agg['n'] == 1).sum())}")


def main():
    f = lambda pat: sorted(glob.glob(pat))[-1]
    index_check("US500 M1", f("US500_M1_*.csv"))
    index_check("USTEC M1", f("USTEC_M1_*.csv"))
    bars_check("EURUSD H1", f("EURUSD_H1_*.csv"), "2014-06-01", 1)
    h1 = bars_check("XAUUSD H1", f("XAUUSD_H1_*.csv"), "2017-01-01", 1)
    m30 = bars_check("XAUUSD M30", f("XAUUSD_M30_*.csv"), "2017-01-01", 0.5)
    gold_consistency(h1, m30)


if __name__ == "__main__":
    main()
