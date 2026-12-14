# 5-minute trend scalp on AUD/USD, London session: results

A scalping video from 2021 (millions of views) teaches a 5-minute trend strategy on AUD/USD in the London session: three smoothed moving averages stacked in trend order, an engulfing candle or a three-line strike in the trend's direction, RSI above 50 and rising, a stop twice the signal candle's length and a target at twice the risk, one trade a day. The video gives no win rate. Its one number is arithmetic: "if every day you're gaining 2% and you trade 3 days a week ... that's 24% gain on your account each month". At 1% risk and a 2R target that means 12 trades a month that all win.

The question tested here: **does the rule make money after costs, does it reach 24% a month, and does the signal candle do better than chance?**

Another testing channel published a gross measurement of the same rule on 10 December 2026 (1,826 trades from May 2017, 33.24% won, profit factor 0.944 before costs). This test adds three things fixed in advance: a second control group that keeps the trend and replaces only the signal candle, the path minute by minute with spread and commission in every trade, and the 24% as a testable claim.

The hypothesis was written and fixed before any real data was opened: `hypothesis-v1.0-dutch.md`, changed twice before the run, both times with the reason written down (`hypothesis-v1.1-dutch.md`: how Null B draws its candle, after the noise check failed; `hypothesis-v1.2-dutch.md`: commission added, after the data check). Version 1.2 is binding; English translation in `hypothesis-v1.2-english.md`.

## Rule

| | |
|---|---|
| Script | `trend-scalp-5min/trend_scalp_5min.py` in the repository root (self-test, noise check, data check, run). Needs numpy, pandas and numba |
| Data | AUDUSD M1 bid bars with a spread column, one broker, MT5 export, 4 Jan 2016 to 14 Dec 2026. Server time = New York + 7 hours, converted to London time with daylight saving on both sides |
| Candles | 5-minute bid candles built from the minute bars. A candle with a missing minute gives no signal |
| Trend (K1 A) | SMMA 21 > SMMA 50 > SMMA 200 (RMA of the close, seeded with an SMA, as in the source indicator) and close above all three. Short mirrored |
| Signal candle (K2 A) | Exactly as in the open-source indicator: engulfing long = open <= previous close and open < previous open and close > previous open; three-line strike long = three falling candles, then a close above the open of the candle before it. Short mirrored |
| RSI (K9 A) | RSI(14), Wilder, above 50 and higher than one candle before (below 50 and lower for a short) |
| Window (K5 A) | Signal candle opens 7:00 to 12:00 London time inclusive, Monday to Friday |
| Entry | Open of the first minute after the signal candle: long at ask (bid + spread of that minute), short at bid |
| Stop and target (K3 A) | D = 2 x (high - low) of the signal candle. Stop at entry -/+ D, target at entry +/- 2D. Long settled on bid, short on ask. Minute by minute; stop and target in one minute = stop; a minute opening beyond the stop exits at that open. Never moved. 1 R = D |
| Open trades (K6 A) | Run to stop or target; closed at the open of Friday 21:00 London |
| Position (K4 A) | One at a time, one trade per London day (the first valid signal) |
| Costs (K7 A, v1.2) | Spread from the data, plus 0.1 pip slippage on entry, stop and Friday exit (the target is a limit order), plus 0.7 pip commission per round trip ($3.50 per lot per side at the broker). Same costs in both control groups |
| Decisive period | P: 2 Jan 2017 to 11 Dec 2026. Pa (2017-2023) and Pb (2 Jan 2024 to 13 Nov 2026, the other channel's period) descriptive |
| Run | Run 1 of 1 |

The prices are not in this repository (broker data). Any MT5 M1 export in the same format works: `python trend_scalp_5min.py <M1.csv> --run`.

## Self-test, noise check and data check first

Self-test (`selftest.txt`, 24 of 24): time conversion in summer, winter and the weeks when only the US has moved its clocks; SMMA as in the indicator; RSI on a rising and an alternating series; engulfing and three-line strike on hand-made candles; stop and target in one minute counts as a stop; a gap through the stop; spread, slippage and commission per trade; one position and one trade per day.

Noise check: 24 fake markets of 1,500 days of minute bars (random walk, 60 steps per minute, no pattern), 2,000 runs per control group. Threshold: mean percentile between 35 and 65, at most 2 of 24 above 95.
- The first version of Null B failed: the rule came out at percentile 100 against it on every fake market. Null B had picked a random candle among all trend candles of a day, and that set depends on what happens later that day. The draw was changed before any real data was opened (v1.1): per day a random moment in the window, then the first trend candle from that moment on.
- v1.1 (`noise_v1.1.txt`) and v1.2 with commission (`noise_v1.2.txt`): Null A 55.8 (2 of 24 above 95), Null B 54.8 (1 of 24): **passed**.

Data check (`datacheck.txt`, metadata only): every weekday has the full window in every year. From 2018 the spread column is 0 in 89 to 99% of the window minutes, so the data carries almost no cost by itself. That is why the broker's commission was added before the run (v1.2).

## Control first (10,000 runs each)

| P, 2017 to 2026 | Mean net R per trade |
|---|---|
| Null A (same moment, same D, coin-flip direction), median / 95% | -0.124 / -0.080 |
| Null B (random candle in the same trend and month, same D), median / 95% | -0.150 / -0.111 |
| **The rule** | **-0.137** |
| Percentile against Null A | **32.4** |
| Percentile against Null B | **70.6** (fill rate 0.93) |

## Result P (decisive)

| | Measured | Claimed |
|---|---|---|
| Trades | 2,053 | |
| Win rate | **32.6%** (95%: 30.6 to 34.6); break-even after costs 37.1% | "highest win rate", no number |
| Mean net per trade | **-0.137 R** (95%: -0.197 to -0.077) | works |
| Profit factor | **0.818** (0.745 to 0.894) | |
| Mean month at 1% risk | **-2.34%** (95%: -3.41 to -1.30) | +24% |
| Months at 24% or more | **0 of 120** (best +10.28%, worst -18.65%, 35.8% above 0) | every month |

Exits: stop 67.4%, target 32.2%, Friday close 0.4%. Median D 7.8 pips, so 1 pip of cost is about 0.13 R.

| Verdict, criteria fixed in advance | |
|---|---|
| C1, the strategy works (upper bound of mean net R below 0) | **falsified** |
| C2, 24% a month (upper bound of the mean month below +24%) | **falsified** |
| C3, better than chance (above percentile 95 of Null A and of Null B) | **falsified** |

Every year from 2017 to 2026 is negative, from -0.042 R per trade (2025) to -0.248 R (2026). Long -0.123 R (1,056 trades), short -0.151 R (997). Engulfing -0.141 R (1,952 trades), three-line strike only -0.059 R (101 trades).

Pa 2017-2023: 1,453 trades, -0.130 R. Pb 2024 to 13 Nov 2026: 586 trades, 32.9% won, -0.139 R (the other channel: 537 trades, 34% before costs).

## Funnel and sensitivity (not decisive)

| | Trades | Win rate | Mean net R | PF |
|---|---|---|---|---|
| Signal candle only, in the window | 2,571 | 31.8% | -0.158 | 0.792 |
| plus trend | 2,074 | 32.4% | -0.145 | 0.808 |
| plus RSI (the rule) | 2,053 | 32.6% | -0.137 | 0.818 |
| No costs (K7 C) | 2,053 | 33.4% | -0.002 | 0.997 |
| Spread only (K7 B) | 2,053 | 33.1% | -0.011 | 0.983 |
| v1.1 costs (no commission) | 2,053 | 32.6% | -0.036 | 0.948 |
| Fixed 0.8 pip spread + 0.1 pip slippage | 2,056 | 29.2% | -0.137 | 0.810 |
| Slippage 0 / 0.2 pip | 2,053 / 2,054 | | -0.112 / -0.161 | 0.847 / 0.790 |
| Every signal, one position at a time (K4 B) | 3,189 | 32.4% | -0.147 | 0.805 |
| Window 8:30 to 12:00 (K5 B) | 1,805 | 32.9% | -0.138 | 0.816 |
| Textbook engulfing (K2 B) | 2,050 | 32.3% | -0.144 | 0.808 |

K1 B (averages also rising) and K9 B (RSI only above 50) give exactly the same trades as the rule. For K1 B that follows from the formula: a smoothed average always rises when the close is above it, and the rule already requires a close above all three.

Before costs the rule is flat (profit factor 0.997). All of the loss is cost: with a stop of a few pips, a fraction of a pip per trade is a large part of 1 R.

## Files

`run01.txt` (full output), `trades_P.csv` (every trade: signal, entry and exit time in server time, side, D, exit code 1 stop / 2 target / 3 Friday, net R), `selftest.txt`, `noise_v1.1.txt`, `noise_v1.2.txt`, `datacheck.txt`, the hypothesis in three Dutch versions and the English translation of v1.2.

This is a measurement of one rule in one period, not a recommendation. Test it yourself and make your own judgment and decision. Research only. Not financial advice.
