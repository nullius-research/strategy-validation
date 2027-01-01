# Squeeze breakout on Bitcoin 30 minutes, public indicators: results

The rule comes from a trading channel's video (May 2024) about the Squeeze Momentum indicator. The video tests a combination on BTCUSDT 30-minute candles from 2019 up to the video and reports 216 trades, a 64.35% win rate and a profit factor of 2.442 (with 10x leverage and compounding: 7,229% net, 21% drawdown). The video description mentions 93%; that number does not appear in the video, so we test the numbers from the video.

**Read this first.** The creator's own versions of the three indicators are only available through a sign-up app. We rebuilt the rule with the public versions of the same indicators. Up to the date of the video our rebuild takes 1,213 trades against 216 in the video, so the creator's tools filter very differently. This is a measurement of the public version of the idea, not of the creator's exact tool. A request for the code was sent by email on 17 November 2026; no answer by 26 November.

The hypothesis was written and fixed before any real data was opened: `hypothesis-v1.0-dutch.md` and `hypothesis-v1.1-dutch.md` (binding), with English versions written at the same time. Version 1.1 changes only the control group, after version 1.0 failed the noise check (see below). The published files differ from the internal ones only in a removed first name and a removed reference to a private source file.

## Rule

| | |
|---|---|
| Script | `squeeze-momentum/squeeze_control.py` in the repository root. Needs `numba` besides pandas and numpy. Data download: `squeeze-momentum/fetch_binance.py` |
| Bars | Binance spot BTCUSDT, 30-minute candles (UTC), 1 Jan 2019 to 15 Nov 2026, 137,887 bars, SHA-256 8ed44f29d711d2525ac2c2c07f8e528d570c9b7d67adae8a2990994abccca820. First 300 bars warm-up |
| Trend | ALMA 50 on the close (offset 0.85, sigma 6). Long if close above, short if below |
| Squeeze | The public Squeeze Momentum code, default settings. Note: the public code computes the Bollinger Band with 1.5 standard deviations instead of the 2.0 in its settings; we follow the code as it is. Signal: first bar where the squeeze is released after a bar with the squeeze on. Direction: sign of the momentum value |
| Strength filter | Stiffness Index (originator's code): share of the last 60 closes above SMA100 minus 0.5 standard deviation, x100, EMA 2. Must be above 25, for long and short |
| Entry | Open of the next bar, when squeeze release, momentum direction and ALMA trend agree and the filter is above 25 |
| Stop and target | Stop 2.5 x ATR(14, Wilder) from the signal close; target 2R from the entry. No trade if the stop is more than 3% away or the target less than 1% |
| Path rule | Bar by bar on 30 minutes from the entry bar. Stop and target in the same bar count as the stop |
| Positions | One at a time; a signal during an open trade lapses |
| Costs | 0.06% per side (0.12% per round trip). Sensitivity 0% and 0.20% |
| Decisive period | P1: 2019 to 15 Nov 2026. P0 (up to the video, 17 May 2024) and P2 (after it) reported separately |

## Noise check first

24 fake markets, random walk, 2,000 control runs per set. Threshold: mean percentile against Null A between 35 and 65, at most 3 of 24 above 95.

| Version | Mean percentile | Above 95 | Outcome |
|---|---|---|---|
| v1.0: random order with fitting without overlap | 86.6 | 10 of 24 | Failed (`noise_24sets_v1.0_failed.txt`): the control picked shorter trades with a lower result |
| v1.1: control as a sequential process through time | 46.9 | 1 of 24 | Passed (`noise_24sets_v1.1.txt`) |

## Result

| | P1, decisive | P0, up to the video | P2, after the video |
|---|---|---|---|
| Trades | 1,809 | 1,213 | 596 |
| Win rate (95% Wilson) | 35.5% (33.4 to 37.8) | 35.8% (33.1 to 38.5) | 35.1% (31.3 to 39.0) |
| Profit factor, net % (95%) | 0.92 (0.83 to 1.02) | 0.93 (0.82 to 1.05) | 0.89 (0.74 to 1.07) |
| Mean net R (95%) | -0.034 (-0.098 to +0.033) | -0.018 | -0.065 |
| Percentile against Null A | 98.1 | 98.1 | 78.5 |
| Percentile against Null B | 94.8 | 97.1 | 55.6 |

Null A: random entry times (sequential process), coin flip for direction, same stop, target, filters and costs, 10,000 runs, seed 37. Null B: as Null A, direction from the ALMA trend (does the squeeze add anything on top of the trend filter?). Control first, then the rule.

Sensitivity P1: costs 0: +0.066 R, profit factor 1.04, percentile 98.3. Costs 0.20%: -0.100 R, 0.85, percentile 98.0. Stiffness with 0.2 standard deviation: 1,675 trades, 35.9%, 0.92, percentile 98.9. Five trades recomputed with independent code (`check5.py`, `check5_trades.txt`): 5 of 5 equal.

## Read this before you draw a conclusion

- The rule beats random entries (percentile 98.1), but the random entries lose more (median -0.105 R against -0.034 R). Better than chance is not the same as making money: after costs the rule is still below break-even.
- Against Null B (direction from the trend) the rule scores 94.8, under the bar of 95: the squeeze and the strength filter add little to the trend filter alone.
- Net profit and drawdown in the video depend on 10x leverage and compounding and were not tested.

## Verdict, by the criteria set in advance

| Claim | Measured | Verdict |
|---|---|---|
| C1: 64.35% win rate | 35.5% (33.4 to 37.8) | Falsified |
| C2: profit factor 2.442 | 0.92 (0.83 to 1.02) | Falsified |
| C3: better than random entries | percentile 98.1 against Null A | Not falsified |
| 216 trades up to the video | 1,213 with public indicators | Not reproduced |

## Files

`run01.txt` (full output), `trades_P1.csv`, `trades_P0.csv`, `trades_P2.csv`, the noise checks, both hypothesis versions (Dutch binding, English), `check5_trades.txt`.

This is a measurement of one rule in one period, not a recommendation. Test it yourself and make your own judgment and decision. Research only. Not financial advice.
