# Hypothesis: 9:30 candle opening range with a retest (test R2), version 2.0 (English translation)

> Translation of `hypothesis-v2.0-dutch.md`, which is binding. No rule, number or choice differs.

Date: 8 December 2026 (evening) · Source: the same two videos as v1 · Status: **version 2.0, approved on 8 December 2026 (K1 A, K2 A, K3 A, K4 A). Results of v2 not yet looked at: before this document only counts were made (`tel_v2.py`, `tel_v2b.py`), without prices after the entry.**

## 0. Why a second version

v1 (1.1, measured 8 Dec) is falsified on C1-C3 and stays. After the run, a look at the video showed that the retest comes only after price has first moved away from the line. v1 did not require that: in 48.9% of the v1 trades the "retest" came on the minute right after the breakout [verified, `v1_retest_shape.txt`]. Also, in v1 the other side stayed open after one side was cancelled, while the video lets the first close outside the range set the direction. v2 measures the rule as the video draws it. This is a new measurement with a new date, not a repair: v1 is published with v2.

## 1. Claim and testable claims

As in v1: 1,306 trades, 773 winners (59.2%), profit factor 4.15. C1 win rate 59.2% (Wilson interval); C2 profit factor 4.15 (net, bootstrap interval); C3 breakout plus retest picks direction and moment better than chance (mean net R against Null A and Null B).

## 2. The rule (fixed)

1. **Range:** high and low of the 1-minute bars 9:30 to 9:34 New York time. Day valid with at least 90% of 390 bars.
2. **Direction:** the first minute bar from 9:35 that closes above the range high (long) or below the range low (short). The other side no longer counts that day.
3. **Leaving the line (K1 A):** then at least one whole minute bar must lie entirely beyond the line (long: low > range high; short: high < range low). The breakout bar counts if it already lies entirely beyond the line.
4. **Retest (K2 A):** the first bar after that which touches the line (long: low ≤ range high) and closes outside the range again (long: close > range high). No colour rule.
5. **End of day without a trade:** a bar that closes back inside the range before the retest. Signal bar after 10:29: no trade.
6. **Entry:** open of the next minute (at the latest 10:30).
7. **Stop:** 0.01 beyond the wick of the retest bar. Entry at or beyond the stop: no trade (reported).
8. **Target (K3 A):** the day's extreme up to and including the retest bar if that is at least 2R from the entry, otherwise 2R.
9. **Exit:** stop, target, or the close of the 10:59 bar (11:00).
10. **R:** distance from entry to stop before costs; result net in R.

## 3. Fixed rules

**Costs.** Spread on the entry minute plus slippage per side: 0.25 point US500, 1 point USTEC. Spread 0 or empty: median spread of that year; a year without any spread (US500 2017) takes the median of the next year with spread. Sensitivity 0x and 2x slippage, and no costs.

**Order.** Minute by minute; in the entry bar only the stop; stop and target in one bar: stop.

**Control groups (look first).** Null A: same day, entry minute, stop and target distance and costs; direction by coin flip; 10,000 runs, seed 31. Null B: same day, random entry minute 9:37 to 10:30, coin-flip direction, stop and target distance of the real trade, exit 11:00, costs with the spread of that minute; 10,000 runs, seed 32.

## 4. Noise check before the real data

As v1: 24 fake markets of 1,500 days, 60 steps per minute, spread 1 point, slippage 0.25, seed 7, 2,000 runs per set. Required: mean percentile against Null A and Null B between 35 and 65, at most 2 of 24 above 95.

## 5. Data and periods (K4 A)

US500 M1 and USTEC M1, the same files as v1 (export to 27 Nov 2026). **Decisive: US500, 1 Jan 2017 to the last day.** Reported apart: 2 Jan 2020 to 13 Dec 2024 (next to v1), 2017-2019, the claim year, after. Extras: USTEC; leaving the line by 0.5x and 1x the range (K1 B, K1 C). Expected count (counted without results): 598 trades, 330 in 2020-2024.

## 6. When is the idea dead (in advance)

C1: upper bound of the win rate interval below 59.2%. C2: upper bound of the net profit factor interval below 4.15. C3: mean net R not above percentile 95 of Null A, or not above percentile 95 of Null B. Below 100 trades: insufficient. After the run nothing changes.
