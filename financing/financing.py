#!/usr/bin/env python3
"""Nullius Research: overnight financing applied to the published trades of the rules that held up.
Supplementary sensitivity, 24 December 2026. Rules, trades and published costs are unchanged.
Nights = calendar days between entry and exit date. Cost per trade = nights * yearly rate / 365.
Rates: Fed funds of the entry month plus a broker margin of 2.5% or 5.72% (margins are assumptions).
Fed funds before 1999: 5.5% filled in (assumption). Dividends and interest on own cash are not included.
Usage, from the repository root: python financing/financing.py"""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fedfunds import FF

R = "results/"
SETS = [("RSI(2) pullback, close", R + "rsi2-pullback/trades_P1_sp500.csv"),
        ("Cutler RSI(3), QQQ", R + "cutler-rsi3-qqq/trades_P1.csv"),
        ("RSI(3) + EMA + VWAP, QQQ", R + "qqq-rsi3-vwap/trades_P1.csv"),
        ("Triple RSI, SPY", R + "triple-rsi/trades_P1.csv"),
        ("RSI(2) below the 200-day, QQQ", R + "qqq-rsi2-below-200/trades_P1.csv"),
        ("Buy the dip, S&P 500", R + "buy-the-dip/trades.csv"),
        ("Buy the dip, Nasdaq 100", R + "buy-the-dip/trades.csv")]
rng = np.random.default_rng(23)


def line(r):
    m = r[rng.integers(0, len(r), (10000, len(r)))].mean(1) * 100
    lo, hi = np.percentile(m, [2.5, 97.5])
    return f"{100*r.mean():+.3f}% (95% {lo:+.3f} to {hi:+.3f})  PF {r[r>0].sum()/-r[r<0].sum():.2f}"


for name, path in SETS:
    x = pd.read_csv(path)
    if name.startswith("Buy"):
        x = x[x["index"] == ("SP500" if "S&P" in name else "NASDAQ100")]
    r = x["net_return_2bp" if "net_return_2bp" in x else "net_return"].values
    n = (pd.to_datetime(x.exit_date) - pd.to_datetime(x.entry_date)).dt.days.values
    ff = np.array([FF.get(str(d)[:7], 5.5) for d in x.entry_date])
    print(f"\n{name}: {len(r)} trades, {n.mean():.2f} nights per trade, zero at {100*r.mean()/n.mean()*365:.0f}% a year")
    print("  published           ", line(r))
    for m in (2.5, 5.72):
        print(f"  Fed funds + {m:.2f}%   ", line(r - n * (ff + m) / 36500))
