# Hypothesis: 30-minute opening range breakout, Nasdaq 100, long only (test AC)

Translation of `hypothesis-v1.1-dutch.md`. The Dutch version is binding.

Date: 22 December 2026 · Source: an interview on a trading channel on YouTube, 20 Dec 2026, in which a guest builds and tests the strategy with an AI chatbot · Status: **version 1.1, 22 December 2026 (after the noise check and the data check, before the real run; v1.0 kept as `hypothesis-v1.0-dutch.md`). Changes in 1.1, chosen by Nullius on 22 Dec: (1) Null B (K8 B) is dropped because it failed the noise check; (2) the supplementary period 2017-2020 is dropped because the 16:30 New York exit only exists in the data from 26 July 2021; the in-sample repeat runs from 26 July 2021 to the end of 2024. No decisive choice changed. Version 1.0: K1 to K10 option A (22 Dec). Price data not opened for this test.**

Legend: **[verified]** = checked or computed ourselves · **[assumption]** = not checked ourselves, or a choice in the measurement

Rule of play: everything below is fixed before the first run. After the first real run nothing changes; a new version gets a new date.

## 1. The claim [verified, transcript (automatic captions) and description, 22 Dec 2026]

- Description: "How a strategy with a 58% win rate achieve a 28% simulated prop firm pass rate".
- Market and data: NQ (Nasdaq 100 future), 5 minutes, data from a futures data feed, Chicago time (5:14-7:08).
- Base rule (6:02-10:30): opening range = the first 30 minutes, 9:30-10:00 New York. If a 5-minute bar then closes above the range high, go long. Stop at the range low, target at a reward-to-risk of 1, otherwise exit at 15:00 New York. One contract, one trade a day.
- Development in the video, on 2021 to 2024 only ("in sample"): first hold 5 to 100 bars (28:52), then stop and target, then an exit time. Exit time optimised from 11:00 to 15:30 Chicago in 30-minute steps: "the longer we hold like the better" (55:45). Reward-to-risk optimised from 0.25 to 2: **0.75** chosen for prop firms (60:43).
- Final setting (61:17): 1 contract, reward-to-risk 0.75, daily exit 15:30 Chicago = 16:30 New York, long only (a short side is built at the end but not reported).
- Numbers, **without costs** ("these numbers is not including commissions and slippage", 58:46):
  - In sample 2021-2024: average trade $150, profit factor 1.23, 61.19% winners (61:57).
  - Out of sample 1 Jan 2025 to Dec 2026: average trade $207, profit factor 1.22, **58.43% winners** (64:22).
- Costs according to the guest: about $5 commission plus $5 slippage per round trip on 1 NQ (58:59).
- Prop simulation: "can pass a prop firm challenge 28% of the times" (71:10), with a simulator of their own; firm, account size and rules not named.
- Conversion [verified, arithmetic]: NQ is $20 per point, so $207 = 10.35 points and $150 = 7.5 points per trade; $10 costs = 0.5 point.

## 2. Testable claims

| # | Claim | Tested as |
|---|---|---|
| C1 | "58% win rate" (out of sample 58.43%) | Win rate with 95% interval (Wilson), net of costs |
| C2 | Profit factor 1.22 | Net profit factor with 95% interval (bootstrap per day) |
| C3 | Average trade $207 = 10.35 points | Mean net points per trade with 95% interval (bootstrap per day) |
| C4 | The rule is better than chance | Mean net points against the control group (section 6) |
| - | "28% simulated prop firm pass rate" | **Not testable**: simulator, firm and rules not public. Descriptive only, see K9 |

## 3. Weak points, named in advance

1. **Parameters chosen on the past.** Exit time and reward-to-risk were optimised by the guest on 2021-2024 [verified, 55:45 and 58:01]. 2021-2024 is therefore no test, only a repeat.
2. **The out-of-sample period has also been seen.** The 2025-2026 numbers are in the video. For us no period after 2020 is unseen; only 2017-2020 was not shown in the video [verified, transcript: data "from beginning of 21 to end of 24" plus 2025-2026].
3. **Beta.** Long only on an index that rose strongly in these years. The guest says so himself: "we're taking advantage of the positive beta of the market" (43:52). The exit time "the later the better" points the same way. So the control group must also be long (section 6).
4. **Different market.** We measure on a CFD on the Nasdaq 100 (USTEC, IC Markets), not on the NQ future. Price and hours run almost the same; costs and the future's close do not [assumption].
5. **Entry moment not stated.** "As the first five minutes bar closes above the range" (17:46). Whether the code buys on the close or on the next bar's open is not shown (K3).
6. **Signal window not stated.** Until when a breakout still counts is not in the video (K4).
7. **Bars or minutes.** The backtesting platform in the video works on 5-minute bars; we walk the path minute by minute. Stop and target in the same minute count as the stop. That may lower the win rate slightly against the video [assumption].
8. **Overlap with earlier tests.** orb-5min (S&P 500, 5-minute range), orb-930-retest and noise-area-momentum (same paper as source) [verified, README strategy-validation]. This test differs in range length (30 min), long only, target 0.75R and exit 16:30.

## 4. Choices (all option A chosen, 22 Dec 2026)

| Choice | A | B | C | Proposal |
|---|---|---|---|---|
| **K1 range** | High and low of the minutes 9:30:00 to 9:59 New York | | | **A** (only reading) |
| **K2 direction** | Long only (final setting) | Long and short mirrored | | **A** decisive; **B** supplementary (the video builds it but gives no numbers) |
| **K3 entry** | Open of the first minute after the close of the 5-minute bar that closes above the high (5-minute bars on whole 5 minutes from 10:00) | Close of that bar | | **A**: that is how a "next bar at market" order works, and the difference with B is one minute [assumption] |
| **K4 signal window** | Signal bar closes from 10:05 to 16:25 New York | Signal bar closes by 12:00 New York | | **A**: the video names no limit, only the 16:30 exit |
| **K5 stop, target, exit** | Stop = range low; D = entry minus stop; target = entry + 0.75 D; otherwise exit at the open of the 16:30 New York minute | Target 1.0 D, exit 16:00 New York (the base rule before optimisation) | | **A** decisive (final setting); **B** supplementary |
| **K6 costs** | Spread from the data at the entry minute plus 1 point slippage per side (our fixed method on USTEC, tests N, O, R) | The guest's cost level: 0.5 point per trade | No costs | **A** decisive; **B** and **C** supplementary (C is comparable to the numbers in the video) |
| **K7 periods** | Decisive: 1 Jan 2025 to end of data (the claim's out of sample, where the 58% comes from) | Decisive: 2017-2020 (not shown by the guest) | Both decisive | **A**; supplementary 2017-2020 and 2021-2024 (repeat of the in sample). **v1.1:** 2017-2020 dropped (no 16:30 in the data), repeat from 26 Jul 2021 |
| **K8 control group** | Null A: for each real trade a random trading day from the same calendar month (also days without a breakout), long at the same clock time as the real entry, same D, target 0.75 D, exit 16:30, same costs | Null B: same day, random minute between 10:05 and 16:25, otherwise as A | | **A** decisive (measures beta plus choice of day); **B** supplementary (measures only the moment) |
| **K9 prop claim (28%)** | Do not measure; name it as not testable | Own simulation with the public rules of one firm | | **A**: every choice of firm and rules would be ours, not the claim's |
| **K10 minimum precision** | A decisive claim only gets a verdict if its 95% interval is narrow enough: win rate at most 10 percentage points wide, average trade at most 10 points wide; otherwise "insufficient precision", neither falsified nor confirmed | Only the fixed threshold of about 100 trades | | **A**, and the same rule in the hypothesis template |

**Chosen (22 Dec 2026): K1 to K10 option A.** Fixed in advance as supplementary, not decisive: K2 B, K5 B, K6 B, K6 C, K7 period 26 Jul 2021 to 2024 (v1.1; 2017-2020 dropped). K8 B dropped in v1.1. K10 applies to C1 (win rate) and C3 (average trade); for C2 (profit factor) no width limit was chosen in this version, the interval is still reported.

## 5. Mechanical translation (fixed)

**5.1 Time.** MT5 server time of IC Markets = New York time + 7 hours (fixed since our audit of opening detection, 21 Nov) [assumption: also holds for USTEC]. Days without every minute from 9:30 to 16:30 New York (holidays, short days) are left out; their number is reported.

**5.2 Signal.** Range from K1. 5-minute bars (bid) on whole 5 minutes from 10:00. The first bar in the window (K4) that closes above the range high: signal. One trade a day. No signal: no trade.

**5.3 Entry, stop, target.** Entry at the open of the next minute, long at the ask (bid plus spread). D = entry minus range low. If D is 0 or less: no trade (impossible after a close above the high, kept as a check). Target = entry + 0.75 D, stop = range low, both on the bid. Path minute by minute: stop touched = exit at the stop (a minute opening below the stop: exit at that open); target touched = exit at the target; both in one minute = stop. 16:30 New York: exit at the open of that minute. The stop is never moved.

**5.4 Result.** Per trade in net points (K6) and in R (points / D). Win rate, profit factor, average trade, also converted to NQ dollars ($20 per point) for comparison with the video.

## 6. The three fixed rules

**Costs.** K6 A in every trade, also in the control group. Sensitivity: slippage 0, 1 and 2 points, K6 B, K6 C.

**Order.** Path minute by minute; stop and target in one minute count as the stop.

**Control group (look first).** K8 A (Null A), 10,000 runs, seed 41. C4 is falsified if the real mean net points per trade is not above percentile 95 of Null A.

**Null B dropped (v1.1)** [verified, `noise_v1.0_nullb.txt`]. On 24 fake markets without any pattern the rule ranked at percentile 0 to 0.2 against Null B in every set; Null B averaged about +1 point net, where costs alone should give -3 points. Cause: Null B took a random minute on the same day as the real trade. A day with an upward breakout is a day on which the price rose after 10:00, so a random entry on such a day uses knowledge of later that day. A variant with a random day from the same month plus a random minute did pass (mean percentile 38.7), but dropping it was chosen.

## 7. Noise check before the real data (fixed)

24 fake markets of 1,500 trading days with minute bars, without trend or momentum, price level and minute movement of the order of the Nasdaq 100, fixed spread 1 point, slippage 1 point, seed 7, 2,000 runs per control group. Required: mean percentile against Null A between 35 and 65, at most 2 of 24 above 95 (v1.1: Null A only). Result [verified, `noise_v1.1.txt`]: mean percentile 43.6, 0 of 24 above 95: passed. Self-test on 8 hand-built days passed [verified, `selftest.txt`] (range, signal on the close, stop and target in one minute, exit 16:30, one a day, day without breakout). If the script fails the noise check: first the cause, then a new version of this document.

## 8. When is the idea dead (in advance)

- C1 falsified: upper bound of the 95% interval of the win rate below 58.43%.
- C2 falsified: upper bound of the interval of the profit factor below 1.22.
- C3 falsified: upper bound of the interval of the average trade below 10.35 points.
- C4 falsified: see section 6.
- Fewer than about 100 trades in the decisive period, or the interval of C1 wider than 10 percentage points or of C3 wider than 10 points (K10): "insufficient precision" for that claim.
- After a null result: no parameter variants, no repair.

## 9. What is reported, whatever the outcome

Number of trades and days, win rate, profit factor, average trade in points, R and NQ dollars, all with intervals; percentile against Null A; per year; the supplementary periods and variants from section 4; share of trades closed at 16:30. The prop claim as not tested.

## 10. Next step

1. Done: choices K1 to K10 (22 Dec); version 1.0.
2. Done: script `orb30.py`, self-test and noise check (v1.1).
3. Done: data check, metadata only (`data_check.txt`): valid days 2025: 246, 2026: 223 (to 27 Nov); before 26 Jul 2021 no valid days because of the daily pause 16:15-16:30 New York. File: USTEC M1 `USTEC_M1_201208060000_202611272014.csv` (runs to 27 Nov 2026 by its file name [verified, file name]; real minute data from 2017 [assumption, earlier tests]).
4. Then the run. Code and data on GitHub before publication.
