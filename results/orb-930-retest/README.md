# 9:30 candle opening range with a retest (S&P 500, 1 minute): results

A trading video says one candle does it: the first five minutes after the New York open. The first 1-minute close outside that candle sets the direction; wait for price to come back to the line, enter on the retest with "weak or strong price action", stop beyond the retest candle, target the low or high of the day or at least 2R. Its backtest: 1,306 trades, 773 winners, about 59%, profit factor 4.15.

The question tested here: **does a fixed version of this rule win 59% with a profit factor of 4.15, and does it pick direction and moment better than chance?**

There are two measurements, each with its hypothesis fixed before its data:
- **v2.0 (main):** the retest as the video draws it, after price has left the line. `hypothesis-v2.0-dutch.md` (binding), English translation.
- **v1.1 (first, looser reading):** any touch of the line after the breakout. `hypothesis-v1.1-dutch.md` (binding; v1.0 also here, the only change is the slippage per market), English translation. Files of v1 start with `v1_`.

v2 was written after v1 was run, because in 48.9% of the v1 trades the "retest" came one minute after the breakout without price leaving the line (`v1_retest_shape.txt`). Before v2 was fixed, only counts were made, without prices after any entry (`v2_counts_before_run.txt`).

## Rule v2

| | |
|---|---|
| Script | `orb-930-retest/` in the repository root: `orb_930_retest_v2.py` (rule, paths, controls, self-test, noise check, data check, run; `--away bar`, `0.5` or `1.0`), `check_independent_v2.py` (a second, separately written implementation), `make_data31_v2.py` (numbers for the video), `orb_930_retest.py` and `check_independent.py` (v1). Needs numpy, pandas and numba |
| Market and data | S&P 500 CFD (US500), 1-minute bars, regular session 9:30 to 16:00 New York, one broker, MT5 export to 27 Nov 2026. Nasdaq 100 CFD (USTEC) as an extra |
| Range | High and low of the 1-minute bars 9:30 to 9:34 |
| Direction | First 1-minute bar from 9:35 that closes outside the range; the other side no longer counts that day |
| Leaving the line | At least one whole 1-minute bar entirely beyond the line |
| Retest | The first bar after that which touches the line and closes outside the range again; a close back inside before that ends the day |
| Entry, stop, target | Open of the next minute; stop one tick (0.01) beyond the wick of the retest bar; target the day's extreme so far if at least 2R away, else 2R |
| Window | Signal bar at the latest 10:29, exit at 11:00. One trade per day |
| Costs | Spread from the data on the entry minute plus slippage per side: 0.25 point US500, 1 point USTEC. A year without spread (US500 2017) uses the next year's median (0.40). Sensitivity 0x and 2x, and no costs |
| Order | Minute by minute; in the entry bar only the stop; stop wins when a bar holds both |
| Decisive period | US500, January 2017 to 25 November 2026 |

The prices are not in this repository (broker data). Any MT5 M1 export with the same columns works.

## Self-test and noise check first

Self-test v2 (`selftest_v2.txt`): 20 of 20 passed. Noise check v2 (`noise_24sets_v2.0.txt`, 24 fake markets, 2,000 runs per set): Null A 48.9 (0 of 24 above 95), Null B 52.1 (1 of 24): **passed**.

## Control first (10,000 runs each), v2

| US500, 2017 to Nov 2026 | Mean net R per trade |
|---|---|
| Null A (same entry, stop and target, coin-flip direction), mean | -3.53 |
| Null B (random minute 9:37 to 10:30, coin-flip direction), mean | -3.93 |
| **The rule** | **-3.32** |
| Percentile against Null A | **68.8** (3,118 of 10,000 runs as good or better) |
| Percentile against Null B | **83.0** |

## Result v2 (decisive)

| | Measured | Claimed |
|---|---|---|
| Trades | 600 | 1,306 |
| Win rate | **20.00%** (95%: 16.99 to 23.39) | 59.2% |
| Profit factor | **0.33** (0.09 to 0.82) | 4.15 |
| Mean net per trade | -3.32 R (-5.38 to -0.68) | positive |

Exits: stop 79.3%, target 20.5%. The day's extreme was the target in 62.3% of trades; median target 2.95 R. Median stop 1.21 points; median costs 0.69 R per trade. The stops are small, so the mean in R swings hard; the profit factor is the steadier number.

Without costs: profit factor 2.78. Descriptive, after the run: the same entries, stops and targets with a coin-flip direction and no costs give a median profit factor of 2.59 (5% to 95%: 1.09 to 4.13); the rule is at percentile 62.3 (`make_data31_v2.py`).

From 2 January 2020 to 13 December 2024 (real spread in every minute): 332 trades, 21.39%, profit factor 0.25, percentile 32.6 and 23.4. Per year, only 2018 has a profit factor above 1.00.

## Verdict v2, by the criteria set in advance

| Claim | Result |
|---|---|
| C1 win rate 59.2% | **Falsified**: upper bound 23.4% |
| C2 profit factor 4.15 | **Falsified**: upper bound 0.82 |
| C3 better than chance | **Falsified**: percentile 68.8 (Null A) and 83.0 (Null B) |

## Extras v2

- Nasdaq 100: 542 trades, 23.4%, profit factor 0.49 (0.35 to 0.67), percentile 24.1 and 85.5 (`run01_v2_USTEC.txt`).
- Leaving the line by 0.5x the range: 429 trades, 18.9%, profit factor 0.505, percentile 65.3 and 90.4. By 1x the range: 171 trades, 18.7%, profit factor 0.64 (without costs 4.15), percentile 86.9 and 91.6.
- Independent check (`independent_check_v2_US500.txt`): a second program with no shared code finds the same 600 trades: same day, direction, entry, exit and reason. Differences only in R in 2017 and 2018, where the raw spread is empty.

## v1.1 (first reading), in short

2 Jan 2020 to 13 Dec 2024, US500: 462 trades, 29.22% (25.26 to 33.53), profit factor 0.45 (0.37 to 0.56), -0.550 R, percentile 1.7 (Null A) and 7.8 (Null B). C1-C3 falsified. Nasdaq 100: 459 trades, 32.9%, profit factor 0.62. Self-test 18/18, noise check passed, independent check: all trades equal (`v1_*`).

## Read this before you draw a conclusion

The video's entry is a judgment of "price action". These rules are one fixed reading of it; a trader who reads the candles differently may get other trades. The claim's 1,306 trades in about a year suggest several instruments; the video does not name them. The claim is in dollars with varying size, these results are in R. Another testing channel tested this strategy before, on single stocks.

This is a measurement of one rule in one period, not a recommendation. Test it yourself and make your own judgment and decision.

Research only. Not financial advice.
