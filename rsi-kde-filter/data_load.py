"""Inlezen van de vier markten voor test X (hypothese v1.0, 3.1). Geen signalen of resultaten hier."""
import numpy as np
import pandas as pd

import os
UP = os.environ.get("DATA_DIR", "data")
FILES = {
    "EURGBP": f"{UP}/EURGBP_M30_199305030000_202612042330.csv",
    "XAUUSD": f"{UP}/XAUUSD_M30_199804220000_202611272130.csv",
    "BTCUSDT": f"{UP}/BTCUSDT_30m_binance.csv",
    "US500": f"{UP}/US500_M1_201208060000_202611272014.csv",
}


def read_mt5(path):
    df = pd.read_csv(path, sep="\t")
    df.columns = [c.strip("<>").lower() for c in df.columns]
    df["time"] = pd.to_datetime(df["date"] + " " + df["time"], format="%Y.%m.%d %H:%M:%S")
    return df[["time", "open", "high", "low", "close", "tickvol", "spread"]]


def read_binance(path):
    df = pd.read_csv(path)
    df["time"] = pd.to_datetime(df["open_time_ms"], unit="ms")
    df["tickvol"] = df["volume"]
    df["spread"] = 0
    return df[["time", "open", "high", "low", "close", "tickvol", "spread"]]


def us500_rth_30m(m1):
    """Server = New York + 7 het hele jaar (geverifieerd in test R). RTH 9:30-16:00 NY = 16:30-23:00 server.
    30-minutenbars met start 16:30, 17:00, ..., 22:30. Spread van een bar = spread van de eerste minuut [aanname]."""
    t = m1["time"]
    mins = t.dt.hour * 60 + t.dt.minute
    rth = (mins >= 16 * 60 + 30) & (mins < 23 * 60)
    d = m1.loc[rth].copy()
    mm = d["time"].dt.hour * 60 + d["time"].dt.minute - (16 * 60 + 30)
    d["bar"] = d["time"].dt.normalize() + pd.to_timedelta(16 * 60 + 30 + (mm // 30) * 30, unit="m")
    g = d.groupby("bar", sort=True)
    out = pd.DataFrame({
        "open": g["open"].first(), "high": g["high"].max(), "low": g["low"].min(), "close": g["close"].last(),
        "tickvol": g["tickvol"].sum(), "spread": g["spread"].first(), "minutes": g["open"].size(),
    }).reset_index().rename(columns={"bar": "time"})
    return out


def load(name):
    if name == "BTCUSDT":
        return read_binance(FILES[name])
    df = read_mt5(FILES[name])
    if name == "US500":
        return us500_rth_30m(df)
    return df
