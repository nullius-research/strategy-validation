"""Test Y: independent second implementation (no code shared with nasdaq_5min_breakout.py).
Rebuilt from hypothesis v1.0 paragraph 5 with pandas resampling and a plain event loop, then compared trade by trade
with results/trades_<market>.csv of run 01.

Usage: python check_independent.py <M1.csv> <trades_run01.csv> <slippage per side>
"""
import sys
import numpy as np
import pandas as pd


def read(path):
    df = pd.read_csv(path, sep=None, engine="python")
    df.columns = [c.strip("<>").lower() for c in df.columns]
    t = pd.to_datetime(df["date"] + " " + df["time"], format="mixed")
    df.index = t - pd.Timedelta(hours=7)                      # New York clock
    df = df[~df.index.duplicated()].sort_index()
    df["spread"] = df["spread"] * 0.01
    return df[["open", "high", "low", "close", "spread"]]


def main(path, tradefile, slip):
    m = read(path)
    # 5-minute bid bars around the clock
    b = m.resample("5min", label="left", closed="left").agg(
        {"open": "first", "high": "max", "low": "min", "close": "last", "spread": "count"}).dropna(subset=["open"])
    b = b.rename(columns={"spread": "n"})
    b["ema"] = b["close"].ewm(span=16, adjust=False).mean()
    b["ema_3"] = b["ema"].shift(3)
    prevc = b["close"].shift(1)
    tr = pd.concat([b["high"] - b["low"], (b["high"] - prevc).abs(), (b["low"] - prevc).abs()], axis=1).max(axis=1)
    b["atr"] = tr.rolling(14).mean()
    b["hh"] = b["high"].shift(1).rolling(8).max()
    b["ll"] = b["low"].shift(1).rolling(8).min()
    ch = b["close"].diff().abs()
    b["er"] = (b["close"] - b["close"].shift(20)).abs() / ch.rolling(20).sum()
    b["end"] = b.index + pd.Timedelta(minutes=5)
    bars_by_end = b.set_index("end")

    # valid sessions
    rth = m.between_time("09:30", "15:59")
    cnt = rth.groupby(rth.index.normalize()).size()
    days = [d for d, k in cnt.items() if k >= 351 and d.weekday() < 5]
    # yearly median spread for empty spreads
    sp = rth["spread"]
    med = sp[sp > 0].groupby(sp[sp > 0].index.year).median()

    ends = [pd.Timedelta(minutes=575 + 5 * i) for i in range(66)]  # 9:35 .. 15:00
    info = {}
    for d in days:
        r = rth.loc[d: d + pd.Timedelta(hours=23)]
        O = r["open"].iloc[0] if r.index[0] == d + pd.Timedelta(minutes=570) else np.nan
        mv = []
        for E in ends:
            k = d + E - pd.Timedelta(minutes=1)
            mv.append(abs(r["close"].get(k, np.nan) / O - 1))
        info[d] = (O, r["close"].iloc[-1], np.array(mv), r)

    trades = []
    for n, d in enumerate(days):
        if n < 14:
            continue
        O, _, _, r = info[d]
        P = info[days[n - 1]][1]
        hist = np.array([info[days[k]][2] for k in range(n - 14, n)])
        mtab = hist.mean(0)                                      # NaN if any day lacks the value
        armed, flat_from = True, None
        pos = None
        for i, E in enumerate(ends):
            tE = d + E
            if pos is not None:
                if pos["exit_time"] < tE:
                    pos = None; armed = False
                else:
                    continue
            if tE not in bars_by_end.index:
                continue
            bar = bars_by_end.loc[tE]
            if not armed:
                if bar["ll"] <= bar["close"] <= bar["hh"]:
                    armed = True
                continue
            if not (pd.Timedelta(minutes=580) <= E <= pd.Timedelta(minutes=895)):
                continue
            if bar["n"] != 5 or not np.isfinite(mtab[i]):
                continue
            up = max(O, P) * (1 + mtab[i]); dn = min(O, P) * (1 - mtab[i])
            c = bar["close"]
            side = 0
            if c > bar["ema"] and bar["ema"] > bar["ema_3"] and c > bar["hh"] and bar["er"] > 0.40 and c > up:
                side = 1
            elif c < bar["ema"] and bar["ema"] < bar["ema_3"] and c < bar["ll"] and bar["er"] > 0.40 and c < dn:
                side = -1
            if side == 0 or tE not in r.index:
                continue
            # simulate minute by minute
            risk = 2 * bar["atr"]
            seg = r.loc[tE:]
            spd = seg["spread"].where(seg["spread"] > 0, med.get(d.year, np.nan))
            o0 = seg["open"].iloc[0]
            entry_px = o0 + spd.iloc[0] if side > 0 else o0
            stop = entry_px - risk if side > 0 else entry_px + risk
            stop0 = stop
            ext = o0
            res = None
            for k, (t, row) in enumerate(seg.iterrows()):
                tod = t - d
                if k > 0 and (tod - pd.Timedelta(minutes=575)) % pd.Timedelta(minutes=5) == pd.Timedelta(0):
                    prev = bars_by_end.loc[:t]
                    a = prev["atr"].iloc[-1]
                    stop = max(stop, ext - 3.5 * a) if side > 0 else min(stop, ext + 3.5 * a)
                s_ = spd.loc[t]
                if tod >= pd.Timedelta(minutes=955):
                    if side > 0:
                        res = (t, "15:55", row["open"] - o0, spd.iloc[0])
                    else:
                        res = (t, "15:55", o0 - row["open"], s_)
                    break
                if side > 0:
                    if row["low"] <= stop:
                        px = stop if k == 0 else min(stop, row["open"])
                        res = (t, "trail" if stop > stop0 else "stop", px - o0, spd.iloc[0]); break
                    ext = max(ext, row["high"])
                else:
                    if row["high"] + s_ >= stop:
                        px = stop if k == 0 else max(stop, row["open"] + s_)
                        res = (t, "trail" if stop < stop0 else "stop", o0 - (px - s_), s_); break
                    ext = min(ext, row["low"])
            if res is None:
                continue
            netr = (res[2] - res[3] - 2 * slip) / risk
            trades.append({"date": d.date(), "entry_ny": f"{tE:%H:%M}", "side": "long" if side > 0 else "short",
                           "net_r_check": netr, "exit_check": res[1]})
            pos = {"exit_time": res[0]}
    chk = pd.DataFrame(trades)
    run = pd.read_csv(tradefile)
    run["date"] = pd.to_datetime(run["date"]).dt.date
    mrg = run.merge(chk, on=["date", "entry_ny", "side"], how="outer", indicator=True)
    both = mrg[mrg["_merge"] == "both"]
    print(f"run01 trades {len(run)}, check trades {len(chk)}, same date/time/side {len(both)}, "
          f"only run01 {int((mrg['_merge'] == 'left_only').sum())}, only check {int((mrg['_merge'] == 'right_only').sum())}")
    dif = (both["net_r"] - both["net_r_check"]).abs()
    print(f"net R difference on matched trades: max {dif.max():.2e}, trades with diff > 1e-6: {(dif > 1e-6).sum()}")
    print(f"same exit type: {(both['exit'] == both['exit_check']).mean():.4f}")
    for p in ("P1", "P2"):
        q = run[run["period"] == p]
        qc = chk[(pd.to_datetime(chk["date"]) >= pd.Timestamp("2020-01-02")) == (p == "P2")]
        print(f"{p}: run01 {len(q)} trades sum {q['net_r'].sum():+.2f} R | check {len(qc)} trades sum "
              f"{qc['net_r_check'].sum():+.2f} R")
    bad = mrg[mrg["_merge"] != "both"].head(15)
    if len(bad):
        print(bad[["date", "entry_ny", "side", "_merge"]].to_string())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]))
