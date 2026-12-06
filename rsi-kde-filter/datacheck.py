"""Datacontrole test X: alleen metadata (tijden, aantallen, gaten, spread, OHLC-consistentie). Geen rendementen, geen signalen."""
import numpy as np
import pandas as pd
import data_load as dfx

for name in ("BTCUSDT", "XAUUSD", "US500", "EURGBP"):
    d = dfx.load(name)
    t = d["time"]
    print(f"\n=== {name}: {len(d)} bars van 30 min, {t.iloc[0]} tot {t.iloc[-1]}")
    print(f"dubbele tijden {int(t.duplicated().sum())}, oplopend {bool(t.is_monotonic_increasing)}, "
          f"lege waarden {int(d[['open','high','low','close']].isna().sum().sum())}, "
          f"OHLC fout {int(((d.high < d[['open','close']].max(1)) | (d.low > d[['open','close']].min(1)) | (d.high < d.low)).sum())}, "
          f"niet-positief {int((d[['open','high','low','close']] <= 0).sum().sum())}")
    gap = t.diff().dt.total_seconds() / 3600
    big = gap[gap > 80]
    print(f"gaten langer dan 80 uur: {len(big)}" + (f", grootste {big.max():.0f} uur op {t[big.idxmax()]}" if len(big) else ""))
    y = t.dt.year
    tab = pd.DataFrame({"bars": d.groupby(y).size()})
    if name != "BTCUSDT":
        tab["spread_mediaan"] = d.groupby(y)["spread"].median()
        tab["spread_nul_%"] = (d["spread"] == 0).groupby(y).mean().mul(100).round(1)
    if name == "US500":
        days = d.groupby(d.time.dt.normalize())
        dd = pd.DataFrame({"bars": days.size(), "minuten": days["minutes"].sum()})
        tab["dagen"] = dd.groupby(dd.index.year).size()
        tab["dagen_13_bars"] = (dd["bars"] == 13).groupby(dd.index.year).sum()
        tab["dagen_>=350_min"] = (dd["minuten"] >= 350).groupby(dd.index.year).sum()
    print(tab.to_string())
