# Nasdaq 5-minute breakout with a noise band: results

A trading channel tested a viewer's day-trading rule for the Nasdaq 100 on 5-minute candles: price above a rising average, a close above the last 8 candles, an efficient path, and a close outside the noise band (the usual move for that time of day). Its claim, on futures from January 2020 to November 2026: **1,020 trades, +197R, profit factor 1.40, every year positive**. The rule was chosen from 3,750 settings on 2020-2023, and the channel itself says nobody had tested the years before 2020.

The questions tested here: **does a fixed version of this rule reach a profit factor of 1.40 and +0.193R per trade, is it better than chance, and is every year positive? In the claim's own years, and in 2017 to 2019, which nobody had published?**

Hypothesis fixed before any price data: `hypothesis-v1.0-dutch.md` (binding), English translation `hypothesis-v1.0-english.md`. Both periods decide (choice K6 C): a claim falls if it fails in either one.

## Rule

| | |
|---|---|
| Script | `nasdaq-5min-breakout/` in the repository root: `nasdaq_5min_breakout.py` (rule, paths, controls, self-test, noise check, data check, run), `check_independent.py` (a second, separately written implementation), `make_data32.py` (numbers for the video and article), `tradingview_backtest.pine` (the same rule as a TradingView strategy, backtest only, see below). Needs numpy, pandas and numba |
| Market and data | Nasdaq 100 CFD (USTEC), 1-minute bid bars with a spread column, one broker, MT5 export to 27 Nov 2026. S&P 500 CFD (US500) as an extra |
| Signal (5-minute close, long; short mirrored) | Close > EMA16 and EMA16 > EMA16 three bars earlier; close > highest high of the previous 8 bars; efficiency ratio over 20 bars > 0.40; close > max(9:30 open, previous 16:00 close) x (1 + m), m = mean over the previous 14 sessions of the move from the 9:30 open to the same clock time |
| Entry | Open of the next minute, 9:40 to 14:55 New York. After an exit, a new entry needs a 5-minute close inside the 8-bar channel, or a new day |
| Stops and exit | Initial stop 2 x ATR14 (simple average of the true range) of the signal bar = 1 R. Trailing stop 3.5 x ATR14 behind the bid extreme, updated at each 5-minute close, only tighter. Flat at the 15:55 open |
| Costs | Spread from the data on the entry minute (long) or on the exit path (short, stops on ask) plus 1 point slippage per side on USTEC, 0.25 on US500. Sensitivity: the claim's cost level and no costs |
| Order | Minute by minute; a stop always comes before a better price in the same minute |
| Periods | P1: 25 Apr 2017 (first day with 14 sessions of band history) to 31 Dec 2019. P2: 2 Jan 2020 to 27 Nov 2026 (the claim's years) |

The prices are not in this repository (broker data). Any MT5 M1 export with the same columns works.

## Self-test and noise check first

Self-test (`selftest.txt`): all checks passed. Noise check (`noise_v1.0.txt`, 24 fake markets without trend or momentum, 2,000 runs per set): Null A 52.6 (1 of 24 above 95), Null B 56.2 (2 of 24): **passed**. Data check: `datacheck_USTEC.txt`, `datacheck_US500.txt`.

## Control first (10,000 runs each, per period)

| USTEC, mean net R per trade | P1 (2017-2019) | P2 (2020-Nov 2026) |
|---|---|---|
| Null A (same entry moments, stops and exits, coin-flip direction), mean | -0.148 | +0.011 |
| Null B (random valid day and moment in the window, coin-flip direction), mean | -0.231 | -0.041 |
| **The rule** | **+0.065** | **+0.142** |
| Runs of Null A as good or better | 2 of 10,000 | 2 of 10,000 |
| Runs of Null B as good or better | 0 of 10,000 | 0 of 10,000 |

## Result (decisive, USTEC)

| | P1 (Apr 2017 to 2019) | P2 (2020 to Nov 2026) | Claimed (2020 to Nov 2026) |
|---|---|---|---|
| Trades | 402 | 1,064 | 1,020 |
| Profit factor | **1.11** (95%: 0.85 to 1.45) | **1.28** (1.10 to 1.48) | 1.40 |
| Mean net R per trade | **+0.065** (-0.094 to +0.242) | **+0.142** (+0.052 to +0.238) | +0.193 |
| Sum of R | +26.1 | +150.7 | +197 |
| Years positive | 2 of 3 (2017: -0.7 R) | 7 of 7 | every year |

Win rate 36.6% (P1) and 38.7% (P2). Median stop 15.4 points (P1) and 50.4 points (P2), so costs weigh more before 2020: median costs 0.195 R against 0.058 R per trade. Without the best 5% of trades: -78.0 R (P1) and -106.2 R (P2).

At the claim's cost level (0.25 point plus 0.125 commission per side, no spread, fixed in advance as K7 C), the same trades give +203.3 R, profit factor 1.39 in P2, and +94.3 R, profit factor 1.49 in P1. Most of the gap with the claim in 2020-2026 is the cost of trading.

## Verdict, by the criteria set in advance

| Claim | P1 | P2 |
|---|---|---|
| C1 profit factor 1.40 | Not falsified: upper bound 1.45 | Not falsified: upper bound 1.48 |
| C2 +0.193 R per trade | Not falsified: upper bound +0.242 | Not falsified: upper bound +0.238 |
| C3 better than chance | Not falsified: 2 and 0 of 10,000 | Not falsified: 2 and 0 of 10,000 |
| C4 every year positive | **Falsified**: 2017 -0.7 R | Not falsified |

"Not falsified" means the claim survived this measurement, not that the rule works. Before 2020 the 95% interval of the mean trade includes zero.

## Extras

- S&P 500 (US500): P1 356 trades, profit factor 0.78; P2 1,045 trades, profit factor 1.21 (`run01_US500.txt`).
- Variants fixed in advance (K1 B third-party rebuild, K2 B rearm on the band, K3 B later window, K4 B no trail, K5 B no band, and no band and no ER) are in `run01_USTEC.txt`; none decides.
- Independent check (`independent_check_USTEC.txt`): a second program with no shared code finds the same 1,466 trades, same day, time, direction and exit type; largest difference in R 8.9e-16.
- MetaTrader 5 check: an EA written from the same hypothesis, run in the MT5 Strategy Tester on 2018 to 2025 (`mt5_trades_2018_2025.csv`): 1,217 trades, +143.4 R, profit factor 1.222, against 1,216 trades, +142.6 R, 1.221 in Python on the same years; 1,214 trades match. `mt5_trades_2025-03_2025-12.csv`: a first check, 117 of 117 identical. The tester hung on any start date in 2017, also with other EAs, so this check starts in 2018.
- Real ticks (`mt5_trades_2024_2025_realticks.csv`): the same EA in the MT5 Strategy Tester on 2024 to 2025 with "every tick based on real ticks": 296 trades, all identical to the 1-minute OHLC run (day, entry, direction, exit type, exit time); R per trade on average 0.0015 lower, never higher; +52.6 R against +53.1 R. Columns as in the other MT5 files; `r_after_slip` adds 1 point of slippage per side after the run.
- All trades: `trades_USTEC.csv`, `trades_US500.csv` (period, date, entry time New York, side, risk in points, gross points, spread, exit time, exit type, net R).

## TradingView version (backtest only)

`nasdaq-5min-breakout/tradingview_backtest.pine` is the same rule as a TradingView strategy, for checking this measurement on your own data. It places no orders on realtime bars and has no alerts: it is a research tool, not a trading system. It will not match these trades one for one: it uses your chart's 5-minute bars and TradingView's intrabar assumptions instead of a minute-by-minute bid path with the real spread. Slippage is 4 ticks per side by default (1 point on Nasdaq 100 futures); the table on the chart shows net R after slippage and a spread input.

Read this before using it: 2017 to 2019 did not hold up (profit factor 1.11, 95% interval 0.85 to 1.45, 2017 itself negative), and the profit depends on the best 5% of trades (without them -78.0 R before 2020 and -106.2 R after). The realtime block in the script is a courtesy, not a lock: it can be removed by anyone, and the numbers stay the same.

## MetaTrader 5 version (backtest only)

`nasdaq-5min-breakout/mt5_backtest/NT32_Nasdaq5min_Breakout_backtest.ex5` (v1.06, SHA-256 5745751c4ca3d5e77bbaf9bcaba7ca08f78103e318a4e3e99b9a894403033125) is the EA behind the MT5 checks above, compiled. It runs only in the Strategy Tester: on a live or demo chart it stops at start ("initializing ... failed with code 1"). Copy it to `MQL5\Experts`, choose a Nasdaq 100 CFD, M1 or M5, model "1 minute OHLC" or "every tick based on real ticks". Your broker's prices, spread and trading hours differ from ours, so your trades will differ too. It is a research tool to check this measurement, not a trading system.

## Read this before you draw a conclusion

The rules come from a summary that was on screen for a few seconds, not from the full document behind it; two points needed an interpretation (rearm, noise band clock time), fixed in advance. Our data is a CFD with spread, the claim used futures. P2 is the period in which the rule was chosen; P1 is the only part outside that search, and there the result is small and its interval includes zero.

This is a measurement of one rule in one period, not a recommendation. Test it yourself and make your own judgment and decision.

Research only. Not financial advice.
