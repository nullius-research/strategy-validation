# Hypothesis: 9:30 candle opening range with a retest (test R2), version 1.1 (English translation)

> Translation of `hypothesis-v1.1-dutch.md`, which is binding. Public version: names replaced as described there. No rule, number or choice differs.

Date: 8 December 2026 · Source: two videos of a trading channel on a video platform, 16 Dec 2025 and 3 Nov 2026 (`claim-bron.md`, private) · Status: **version 1.1, 8 December 2026. Replaces v1.0 (SHA-256 6f44a71e..., approved on 8 Dec, choices K1 A, K2 A, K3 A, K4 B, K5 A, K6 A). Only change: slippage per market according to the fixed method (0.25 point US500, 1 point USTEC) instead of 1 point for both; an error in v1.0, found before the real data. Noise check repeated with 0.25 point. No price data opened for this test.**

Legend: **[verified]** = checked or computed · **[assumption]** = not checked, or a choice in the measurement

Rule of play: everything below is fixed before the first run. After the first real run nothing changes; a new version gets a new date.

## 1. The claim

[verified, transcripts 8 Dec 2026] A backtest of "1,000 times", "over a 1year back test": 1,306 trades, 773 winners, 533 losers, "about 59%", profit factor 4.15. Biggest loss 11,554 dollars, biggest win 23,674 dollars. Instrument, period, costs and position size of the backtest are not given. The same numbers appear in both videos [assumption: the same results page; the captions of video 2 say 1,308 and 553].

Already tested by another testing channel (a script on a charting platform, single stocks, 1 minute, no spread) [verified]. We measure differently: on index data with costs, the path per minute and a control group.

## 2. Testable claims

| # | Claim | Testable as |
|---|---|---|
| C1 | 59.2% of trades win (773 of 1,306) | Win rate with 95% interval (Wilson) |
| C2 | Profit factor 4.15 | Net profit factor with 95% interval (bootstrap per day); mean net R with interval |
| C3 | Breakout plus retest picks the right direction and the right moment (implied: "highest probability entry model") | Mean net R against the control group (section 6) |

## 3. Weak points, named in advance

1. [verified, source] The entry ("weak/strong price action") is not defined. We choose a fixed candle rule (K1). The maker may say his judgment is better; that judgment cannot be measured.
2. [verified, arithmetic] With a 2R target, 33.3% winners before costs is enough to break even. 59% at 2R is a strong claim.
3. [verified, arithmetic] PF 4.15 at 59.2% winners means an average win of 2.86 times the average loss (4.15 x 533 / 773). Biggest win divided by biggest loss is 2.05. The numbers are in dollars with varying size in the examples (290 to 2,970 dollars risk), so not in R [assumption: PF in R can differ].
4. [assumption] 1,306 trades in about a year is about 5 per trading day; we trade one market with at most one trade per day (K5). Our count per year is much lower. The count is descriptive, not a claim.
5. [verified, source] The stop sits beyond one minute candle: often a few points. Spread and slippage therefore weigh heavily in R. That is part of the rule as given; we also report without costs.
6. [verified, log] Overlap with test H (5-minute ORB, entry on the breakout, stop at the other side, target 0.5 range: falsified). R2 differs: a close outside the range as confirmation, entry only on the retest, stop beyond one candle, target 2R.

## 4. Choices (chosen 8 Dec 2026: K1 A, K2 A, K3 A, K4 B, K5 A, K6 A)

| Choice | A | B | C | Chosen |
|---|---|---|---|---|
| **K1 entry on the retest** | After the breakout close: the first minute bar that touches the broken level (long: low ≤ level) and closes in the breakout direction (long: close > open and close > level). Entry at the open of the next minute | Limit order at the level itself, no confirmation | As A, plus a wick at least the length of the body on the level side | **A** |
| **K2 stop** | Beyond the signal bar (long: low of the signal bar minus 1 tick) | Beyond the breakout bar | Other side of the 5-minute range | **A** |
| **K3 target** | Fixed 2R | Day extreme so far if ≥ 2R, else 2R | 3R | **A** |
| **K4 window** | Signals 9:36 to 11:00, open trade runs to stop, target or 16:00 | Signals until 10:30, open trade closed at 11:00 | Signals until 11:00, open trade closed at 11:30 | **B**; A and C as extras |
| **K5 trades per day** | At most one trade per day. A minute bar that closes back inside the range before the entry cancels that side; the other side can still trade | At most one per direction per day | Every valid retest, one position at a time | **A** |
| **K6 market** | US500 decisive (video 1 trades "SPY or ES"), USTEC extra | USTEC decisive | Both together decisive | **A** |

The rule from video 1 day 4 ("two candles closing back above") is an exception for one situation and is not used [assumption].

## 5. Mechanical translation (fixed)

**5.1 Session.** Open 9:30 New York time, fixed at 16:30 server time. A day counts with at least 90% of the 390 minute bars. Short days and holidays (session ends before 16:00) do not count.

**5.2 Range.** Highest high and lowest low of the minute bars 9:30 to 9:34. Range 0: no trade.

**5.3 Breakout.** From the 9:35 bar: the first minute bar that closes above the range high (long) or below the range low (short).

**5.4 Retest and entry (K1 A, K5 A).** After the breakout bar of a side, each following minute bar is read per side:
- Long signal: low ≤ range high, close > range high and close > open. Short signal mirrored: high ≥ range low, close < range low and close < open.
- Cancelled: a bar of that side that closes back inside the range (long: close < range high; short: close > range low) without a signal cancels that side for the day. A close exactly on the level: no signal and not cancelled.
- The breakout bar itself is never the signal bar. The other side stays open and can break out later.
- The first signal of the day gives the trade. Entry at the open of the next minute bar. At most one trade per day.

**5.5 Stop (K2 A).** Long: low of the signal bar minus 0.01. Short: high of the signal bar plus 0.01 [assumption: 0.01 is the smallest price step of US500 and USTEC]. If the entry is at or beyond the stop (gap), no trade (reported).

**5.6 Target (K3 A).** Entry plus (long) or minus (short) 2 times the distance from entry to stop.

**5.7 Window (K4 B).** Signal bar at the latest the 10:29 bar (so entry at the latest 10:30). An open trade closes at the close of the 10:59 bar (11:00).

**5.8 R.** 1 R = distance from entry to stop before costs. Result per trade in R, net of costs.

## 6. The three fixed rules

**Costs.** Spread from the SPREAD column on the entry minute (unit 0.01, in points), plus slippage per side: 0.25 point on US500, 1 point on USTEC. Spread 0 or empty: median spread of that calendar year. Sensitivity: slippage 0, 1 and 2 times, and without costs. C1 is measured with costs.

**Order.** Minute by minute. In the entry bar only the stop counts. If a later bar hits both stop and target, the stop counts.

**Control group (look at it first).**
- Null A (decisive for C3): per real trade one random trade on the same day, same entry minute, same stop and target distance and same costs, direction by a fair coin. Tests the direction. 10,000 runs, seed 31.
- Null B (decisive for C3 next to A): on the same day a random entry minute from 9:37 to 10:30, direction by coin, stop distance of the real trade, target 2R, same exit at 11:00, same costs. Tests direction and moment together. 10,000 runs, seed 32.
- C3 is falsified if the real mean net R is not above percentile 95 of Null A, or not above percentile 95 of Null B.

## 7. Noise check before the real data (fixed)

24 fake markets of 1,500 trading days of minute bars, built from 60 steps per minute, no trend and no opening effect, fixed spread 1 point, slippage 0.25 point per side, start price 4,000, yearly volatility about 19%, seed 7. Control groups with 2,000 runs per set. Required: mean percentile against Null A and against Null B between 35 and 65, at most 2 of 24 above 95.

## 8. Data (fixed)

US500 M1 and USTEC M1 from one broker, export to 27 Nov 2026. Data check before the run, metadata only.

## 9. Periods (fixed)

| Run | Period | Role |
|---|---|---|
| P1 | 2 Jan 2020 to 13 Dec 2024 | **Decisive**: our fixed start for intraday tests, before the year of the claim |
| P0 | 16 Dec 2024 to 15 Dec 2025 | Reconstructed claim period [assumption]. Not decisive |
| P2 | 16 Dec 2025 to the last day | After video 1. Below 100 trades: insufficient |
| P3 | 2017 to 2019 | Extra |

## 10. When is the idea dead (in advance)

| Claim | Falsified in P1 if |
|---|---|
| C1 | The upper bound of the 95% interval of the win rate is below 59.2% |
| C2 | The upper bound of the 95% interval of the net profit factor is below 4.15 |
| C3 | The mean net R is not above percentile 95 of Null A, or not above percentile 95 of Null B |

Below 100 trades in P1: "insufficient" for all claims. After the run: no other entries, stops, targets or windows. If a claim survives: "not falsified in this measurement", not "works".
