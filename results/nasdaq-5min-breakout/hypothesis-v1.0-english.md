# Hypothesis: Nasdaq 5-minute breakout with a noise band (test Y)

English translation of `hypothesis-v1.0-dutch.md`. The Dutch version is binding; if the two differ, the Dutch one counts.

Date: 9 December 2026 · Source: a video of a trading channel (6 Dec 2026) about a viewer's strategy, the viewer's own summary of the rules (on screen in that video, 0:47 to 0:54) and a public script rebuild by a third party (`claim-bron.md`, private) · Status: **version 1.0, 9 December 2026. Approved by Nullius on 9 Dec: K1 A, K2 A, K3 A, K4 A, K5 B, K6 C, K7 A, K8 A, K9 B. Based on draft 0.91 (rules as in the viewer's summary). No price data opened for this test.**

Legend: **[verified]** = checked or calculated ourselves · **[assumption]** = not checked ourselves, or a choice in the measurement

Rule of the game: everything below is fixed before the first run. After the first real run nothing changes; a new version gets a new date.

## 1. The claim

**Testing channel** [verified, video description and transcript, 9 Dec 2026]: CME Nasdaq futures, 1-minute bars, January 2020 to 27 November 2026, one tick of slippage per fill plus commission, R = the initial risk: "1,020 trades, +197R, profit factor 1.40, every year positive". 2020-2025: +156R. Random direction, 100 runs: median +60R, best +131R. The channel itself says nobody has tested the years before 2020 and calls that "the real out of sample test".

**Viewer** [verified, own summary on screen, frames 02 to 08]: Python simulation on bid/ask minute prices of a CFD broker, M5 signals, historical spread, 0.25 point slippage per fill, no commission, 1 R = 200 dollars initial risk.
- 2020-2023 (selection): 642 trades, +108.80R, PF 1.345. 2024-2025 (validation): 298 trades, +45.48R, PF 1.298. Together 940 trades, +154.28R, PF 1.329, largest drawdown 16.30R.
- 2026 to 25 Nov ("OOS"): 131 trades, +32.96R, PF 1.567.
- All six development years positive (2025 only +5.73R); win rate 39.0%, average win 1.70R, average loss 0.82R.
- 200 random directions: median +37.92R, one reached +154.28R. Bootstrap: expectancy +0.075 to +0.251R per trade.
- Named as a caveat by the viewer: "These checks support further investigation rather than proving an edge." The first MT5 version lost money; an EA is being tested over 2016-2025, result not yet known. The 2026 result of an earlier base version had already been seen.
- Alternatives according to the viewer: without the noise filter +196.53R (PF 1.215, drawdown 35.72R); without ER +210.46R; without EMA +153.27R; without the trailing stop +222.44R (PF 1.412); without noise filter and ER +118.72R (PF 1.055).

## 2. Testable claims (decisive: the testing channel's numbers, the title claim)

| # | Claim | Testable as |
|---|---|---|
| C1 | Profit factor 1.40 | Net profit factor in R with a 95% interval (bootstrap per day) |
| C2 | +197R over 1,020 trades, so on average +0.193R per trade [verified, arithmetic] | Mean net R per trade with a 95% interval |
| C3 | Not luck: better than the same entry moments with a random direction (implicitly also: the filters pick better moments than chance) | Mean net R against Null A and Null B (section 6) |
| C4 | Every year positive | Net R per calendar year |

The viewer's numbers (PF 1.329, 0.164R per trade, 39.0%) appear next to ours in every table, as a comparison, not decisive.

## 3. Weak points, named in advance

1. **Selection effect** [verified, viewer's summary]: 3,750 configurations on 2020-2023 (EMA, breakout, ER threshold, initial stop, trail, noise filter on or off), chosen on the Sharpe of the neighbours. 2024-2025 was validation, but the neighbours are related and 47 configurations lost in 2024-2025. The testing channel ran 80 settings on the same years. Hence a decisive period before 2020 (K6).
2. **The exits already make money in a rising market** [verified]: random direction gave a median of +60R (testing channel) and +37.92R (viewer). Null A therefore uses exactly the same exits.
3. **Three versions of the rules** [verified, frames and source code]: the third-party script rebuild differs from the viewer's summary on five points: SMA16 instead of EMA16; rise over 1 bar instead of 3; noise band in points from the open instead of in percent from max(open, yesterday's close); Wilder ATR instead of a simple average; no rearm after an exit. Draft 0.9 followed that rebuild; that was the wrong source. We now follow the viewer (K1). We do not know the testing channel's code; it says it rebuilt the viewer's rules [verified, transcript].
4. **Costs** [verified, test R K5]: our fixed costs on USTEC (spread plus 1 point slippage per side) are higher than the viewer's (spread plus 0.25) and the testing channel's (one tick plus commission, no spread). The viewer reports PF 1.219 at 1 point slippage per fill. C1, C2 and C4 can therefore fall on costs alone. C3 cannot: the control groups pay the same costs. We report all three cost levels.
5. **Different data** [verified, data check R2]: USTEC CFD of one broker, bid minute bars with a spread column [assumption: the MT5 export is bid]. The viewer also used bid candles of a CFD broker; the testing channel futures. Valid days from 2017 (186, 246, 248). In 2017, 13.7% of the minutes have no spread. The two earlier data checks give a different median spread for 2018 (2.00 against 1.00 point); we check the unit again (section 8).
6. **Overlap with test R** [verified]: the noise band (with the adjustment for yesterday's close) comes from the same paper as test R. According to the viewer, the noise band adds no R to this rule (+196.53R without it), only a smaller drawdown. A positive outcome is therefore not an independent second piece of evidence for the band.
7. **The profit sits in few days** [verified, video]: without the best 5% of trades -48R (testing channel).
8. **Summary, not the full pdf** [verified]: we read the rules from a post that is on screen for three seconds, not the 32 pages. "Rearm after an inside-channel close" and "absolute percentage movement ... to the signal's clock time" each leave one interpretation open (K2, 5.2).

## 4. Choices (Nullius chooses; the proposal is listed)

| Choice | A | B | C | Proposal |
|---|---|---|---|---|
| **K1 leading source** | The viewer's summary (frames): EMA16 above its value 3 bars earlier, noise band in percent with max/min(open, yesterday's close), ATR as a simple average, rearm | The script rebuild (SMA16, 1 bar, band in points, Wilder ATR, no rearm) | | **A** leading; B additional, because many readers will use that rebuild |
| **K2 rearm ("rearm after an inside-channel close while flat, or a new New York date")** | After an exit, a new entry only after a 5-minute close inside the breakout channel (not above the high and not below the low of the previous 8 bars), or on a new day | As A, but "channel" = the noise band (close between lower and upper edge) | | **A**: the breakout over 8 candles is called the channel in the rule [assumption] |
| **K3 window ("09:40 inclusive to 15:00 exclusive")** | Entry (open after the signal) from 9:40 up to and including 14:55; signal bars 9:35 up to and including 14:50 | As the rebuild: signal bars 9:40 up to and including 14:55, entry 9:45 up to and including 15:00 | | **A**: "Entries between 9:40 and 15:00" (testing channel) and "Entry: market order after the completed signal" (viewer) |
| **K4 trailing stop on or off** | On (3.5 x ATR), decisive | Off: initial stop plus 15:55, additional | | **A** decisive, **B** additional (viewer +222.44R, testing channel +270R) |
| **K5 additional variants from the source** | Only K1 B and K4 B | Also "without noise filter" and "without noise filter and ER", as the viewer reports them | | **B**: fixed in advance, not decisive, only for comparison with his own numbers |
| **K6 decisive period** | **P1 = first valid day 2017 (after warm-up) up to and including 31 Dec 2019, decisive.** 2020 to 27 Nov 2026 = follow-up of the claim, not decisive | 2020 to 27 Nov 2026 decisive, 2017-2019 additional | Both decisive | **A**: 2020-2026 was used to choose the rule or already seen; 2017-2019 published by nobody. About 400 trades expected in P1 [assumption: 0.59 per day x about 680 valid days] |
| **K7 costs** | Our fixed method: spread on the entry minute plus 1 point slippage per side | The viewer's level: spread plus 0.25 point per side | The testing channel's level: 0.25 point plus 0.125 point commission per side, no spread | **A** decisive, **B**, **C** and no costs additional |
| **K8 Null B** | Random valid day and entry moment in the window, direction by coin, the same stop, trail and exit rules (ATR of that moment), as many trades. Tests the filters together | The same day as the real trade, random moment | | **A** decisive, **B** additional |
| **K9 markets** | USTEC only | USTEC decisive, US500 additional (slippage 0.25 point) | | **B** |

**Chosen by Nullius (9 Dec 2026): K1 A, K2 A, K3 A, K4 A, K5 B, K6 C (both periods decisive), K7 A, K8 A, K9 B.** For K6 the choice differs from the proposal (A): P1 and P2 both decide, see sections 9 and 10.

No parameters chosen: all numbers (16, 3, 8, 20, 0.40, 14, 14, 2, 3.5, 9:40-15:00, 15:55) come from the source. No variants after the run.

## 5. Mechanical translation (fixed, after the choices; follows K1 A)

**5.1 Time and bars.** Open 9:30 New York time = 16:30 server time, fixed as after the opening-detection audit (21 Nov). 5-minute bars (bid) from the minute bars, aligned to 9:30, around the clock ("including overnight indicator history"). A day counts with at least 90% of the 390 exchange minutes. Weekends, holidays and short days do not count, also not as a session for the noise band. A signal bar with missing minutes: no signal.

**5.2 Indicators (on the 5-minute close).**
- EMA16 of the close (standard EMA, alpha 2/17). Long: close > EMA16 and EMA16 > EMA16 three bars earlier. Short mirrored.
- Breakout long: close > highest high of the 8 bars before the signal bar. Short: close < lowest low of those 8 bars.
- ER20 = |close - close 20 bars earlier| / sum of |close - previous close| over 20 bars; strictly above 0.40.
- ATR14 = simple average of the true range over 14 bars ("simple-average true range").
- Noise band: k = the clock time of the end of the signal bar. Per earlier session d: move(d, k) = |close of the 5-minute bar ending at k / open of 9:30 - 1|. m = mean over the previous 14 complete sessions. O = open of 9:30 today, P = yesterday's close at 16:00 (last minute of the previous valid session). Upper edge = max(O, P) x (1 + m), lower edge = min(O, P) x (1 - m). Fewer than 14 earlier sessions: no signal [assumption: "movement to the signal's clock time" = close at that time].

**5.3 Signal.** Long if all five: close > EMA16 and EMA16 higher than 3 bars earlier; breakout long; ER20 > 0.40; close > upper edge; entry falls in the window (K3). Short mirrored. No signal with an open position, and after an exit only again after a rearm (K2) or on a new day.

**5.4 Entry, stops and exit.** Entry at the open of the first minute after the signal bar. Initial stop = entry minus (long) 2 x ATR14 of the signal bar. Trailing: extreme since entry (bid) minus 3.5 x the ATR14 of the last closed 5-minute bar, updated on every 5-minute close, only tighter. Path minute by minute: if a minute touches the stop, out at the stop; if a minute opens beyond the stop, out at that open. Long stops on bid, short stops on ask (bid plus that minute's spread). Flat at the open of the 15:55 minute.

**5.5 R.** 1 R = 2 x ATR14 of the signal bar, before costs. Result per trade in R, net after costs, and in points.

## 6. The three fixed rules

**Costs.** K7 A decisive. Sensitivity: slippage 0, 1 and 2 times, K7 B, K7 C, and no costs.

**Order.** The path minute by minute (5.4). There is no fixed target; a stop always comes before a better price in the same minute.

**Control group (look at it first).**
- **Null A (decisive for C3):** per real trade one random trade at the same entry moment, with the same stop, trail and 15:55 rules and the same costs, direction by a fair coin. The same test as the testing channel (100 runs) and the viewer (200 runs), here 10,000 runs. Seed 41.
- **Null B (decisive for C3, K8 A):** as many trades, each on a random valid day and a random entry minute in the window (one position at a time), direction by coin, the same exit rules with the ATR of that moment, the same costs. 10,000 runs, seed 42.
- C3 is falsified if the real mean net R is not above the 95th percentile of Null A, or not above the 95th percentile of Null B.

## 7. Noise check before the real data (fixed)

24 fake markets of 1,500 trading days with minute bars around the clock (23 hours, like the data), built from 60 small steps per minute, without trend, without opening effect and without momentum, fixed spread 1 point, slippage 1 point per side, seed 7, 2,000 runs per control group. Required: mean percentile against Null A and against Null B between 35 and 65, at most 2 of 24 above 95. First a self-test on hand-made days (signal, rearm, stop, trail, 15:55). If the script fails the noise check: first the cause, then a new version of this document, before the real data.

## 8. Data (fixed)

USTEC M1 and US500 M1 of one CFD broker, MT5 export to 27 Nov 2026 (`USTEC_M1_201208060000_202611272014.csv` and `US500_M1_...`, not in this repository) [verified, files present, 223 MB and 202 MB; contents not opened for this test]. Data check before the run, metadata only: first valid day 2017, valid sessions per year, share of empty spread per year, unit of the spread column (weak point 5), number of 5-minute bars per day.

## 9. Periods (fixed, K6 C)

| Run | Period | Role |
|---|---|---|
| P1 | First valid day 2017 plus 14 sessions up to and including 31 Dec 2019 | **Decisive**: published by nobody, outside the search |
| P2 | 2 Jan 2020 up to and including 27 Nov 2026 | **Decisive**: the period of the title claim (1,020 trades, +197R, PF 1.40); follow-up on our data and costs |
| P2a | 2 Jan 2020 up to and including 31 Dec 2025 | Part of P2, comparison with +154.28R (viewer) and +156R (testing channel). Not separately decisive |
| P2b | 2 Jan 2026 up to and including 27 Nov 2026 | Part of P2, comparison with +32.96R and +41R. Under 100 trades: insufficient |

[assumption] Two decisive periods mean two chances to falsify; a claim that stands in both stands stronger. P2 is the period in which the rule was searched and chosen: if a claim stands only in P2, we report that explicitly as a result within the search period.

## 10. When is the idea dead (in advance)

A claim is falsified if it meets the rule below in P1 **or** in P2. We report per period separately.

| Claim | Falsified in a period if |
|---|---|
| C1 | The upper bound of the 95% interval of the net profit factor is below 1.40 |
| C2 | The upper bound of the 95% interval of the mean net R is below +0.193R |
| C3 | The mean net R is not above the 95th percentile of Null A, or not above the 95th percentile of Null B (control groups per period) |
| C4 | A calendar year in that period has net R ≤ 0 (years with fewer than 100 trades: insufficient for that year) |

In addition, descriptive and not decisive: is the net result above 0? Under 100 trades in a period: "insufficient" for that period. Under 100 in a subgroup: that subgroup insufficient. If a claim stands: "not falsified in this measurement", not "works".

## 11. What I report, whatever the outcome

The funnel per filter. Per period and per market: trades, win rate (95%), mean net R (95%), profit factor (95%), median trade, average win and loss (next to 1.70R and 0.82R), share of initial stop, trailing stop and 15:55, median stop in points and costs as a share of 1 R. Percentiles against Null A and Null B (also median and maximum of Null A, next to +60R/+131R and +37.92R). Cost sensitivity. Year table. Without the best 5% of trades, longest losing streak, longest period without a new high. Long and short separately. K1 B, K2 B, K3 B, K4 B, K5 B, K8 B. Noise check.

## 12. Next step

1. Choices made (9 Dec). SHA-256 of this version in the measurement log.
2. Script `nasdaq_5min_breakout.py` based on test R and R2; self-test, then the noise check from 7.
3. Data check from 8, then the run. Look at the control group first.
4. Code and data on GitHub before publication.
