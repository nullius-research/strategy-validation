# Hypothesis: the Market Profile "80% rule" on the Nasdaq 100 (test W), version 1.0

English translation. The Dutch version (`hypothesis-v1.0-dutch.md`) is binding. Date: 5 December 2026. Status: version 1.0, approved on 5 December 2026 with choice B (time-based value area decisive, tick-volume value area as a supplement), K1-A, K2-A, K3-A. No price data had been opened for this test, not even the header or the dates.

Legend: **[verified]** = checked or computed myself · **[assumption]** = not checked myself, or a choice in the measurement

Rule of play: everything below is fixed before the first run. Nothing is changed after the run. If a choice turns out to be untenable, a new version with a new date follows, and this result stays as it is.

## 0. Not blind

1. [verified] The same USTEC export was used in tests G, H, K, N, O, R and S. I know the rough path of the Nasdaq 100 in this period. I had never computed value areas on this data.
2. [verified] **Another testing channel has already measured this rule**: 7 years of CME Nasdaq futures, 631 setups, 44.4% reached the other side (stricter version 48.2%), -$8,245 on 1 micro contract. I knew their result before my measurement. Every choice below follows the fixed method of earlier tests, not their result. This is stated in every publication.
3. New for me: value area, TPO, the two-period rule.

## 1. What the source promises

[verified] The rule in words: take the value area of the previous session (the area around the most traded price where about 70% of the trading took place); the market opens outside it; then the price trades inside the value area for two consecutive 30-minute periods; then the price reaches the other side of the value area in 80% of cases.

[verified] Not stated by the source: a stop, an exit if the other side is not reached, whether the value area comes from time (TPO) or from volume, what "inside" means exactly (touch or close), how much time the price has.

| # | Claim | Testable as |
|---|---|---|
| C1 | After the setup the price reaches the other side in 80% of cases | Share of setups that touch the other side before the session close, with a 95% interval |
| C2 | The setup predicts that crossing better than chance | That share against the decisive control group (K3) |
| C3 | Trading the rule makes money after costs | Mean net result per trade in basis points, with a 95% interval (K2) |
| C4 | The other channel's measurement (631, 44.4%, 48.2%, -$8,245) | Descriptive only, next to my measurement; different data, different value area |

## 2. Weak points, named in advance

1. [verified] **No real exchange volume.** I have USTEC minute data of a CFD broker with tick volume. The other channel used real CME volume. Therefore the classic time-based value area (TPO), which needs only prices, is decisive. The tick-volume value area is a supplement.
2. [verified] USTEC tick volume is much flatter from April 2026 on. The supplementary volume version is less reliable there; I also report it without April to November 2026.
3. [assumption] A CFD on the Nasdaq 100 follows the future and the index, but not tick for tick. Small differences in highs and lows can decide whether the other side is just reached or not.
4. [assumption] A price that starts at the edge of the value area has the full width to travel. A random point inside the value area is on average closer to an edge. A fair control group therefore needs the same distance and the same remaining time (see K3).
5. [assumption] The source names no stop. C1 (the probability) is therefore measured without a stop; C3 (the money) needs one (K2). A stop can end a trade that would later have reached the other side.

## 3. Mechanical translation

All points are **[assumption]**: choices to turn the text into rules, unless stated otherwise.

**3.1 Data.** USTEC M1, one CFD broker, MT5 export, SHA-256 714b4cc02d61cd547d835239711075f8bd382ac98eb2e3989c4abfaf0ccdad7c [verified, file name and hash only].

**3.2 Time and session.** Server time = New York time + 7 hours all year [verified, earlier tests]. Regular session 9:30 to 16:00 New York, fixed opening (no detection from tick volume). A day is valid with at least 90% of the 390 minute bars. A minute bar is named after its start time.

**3.3 Brackets.** 13 periods of 30 minutes per session (9:30-10:00 to 15:30-16:00). High, low and close per bracket from the minute bars.

**3.4 Time-based value area (TPO), decisive.** From the previous valid session. Price rows of 1 index point. Every bracket counts once on every row between its low and high (one TPO). The row with the most TPOs is the POC; on a tie the row closest to the middle of the day's range. From the POC, the row directly above or directly below the current value area with the most TPOs is added; on a tie both. Stop as soon as the value area holds at least 70% of all TPOs. VAH = top of the highest row, VAL = bottom of the lowest row.

**3.5 Tick-volume value area, supplement.** Same rows and same construction, but every minute bar spreads its tick volume evenly over the rows between its low and high.

**3.6 Open outside.** The open of the 9:30 minute bar lies above the VAH or below the VAL of the previous valid session. Open above: the rule looks for a short toward the VAL. Open below: a long toward the VAH.

**3.7 Back inside (K1).** Two consecutive brackets of the same session meet the definition of "inside" from K1. The first counting bracket may be the opening bracket. The setup is complete at the close of the second bracket, which must close no later than 15:30 (so at least 30 minutes remain). One setup per day, the first.

**3.8 Other side already touched.** If the price touches the other side before the entry, no trade that day. Reported separately.

**3.9 Entry.** At the open of the first minute bar after the close of the second bracket, toward the other side.

**3.10 Other side reached (C1).** The high (long) or low (short) of a minute bar from the entry bar on reaches the other side, at the latest in the 15:59 minute bar. Without a stop. This is the probability in the claim.

**3.11 Trade for money (C3, K2).** Target = the other side. Stop per K2. Exit at the target, the stop, or the close of the 15:59 minute bar. A minute bar that touches stop and target counts as stop. A bar that opens beyond stop or target exits at that open. In the entry bar only the stop counts.

**3.12 Result.** Per trade in points and in basis points of the entry price, net after costs. Also in R (net points divided by the stop distance), descriptive.

### Choices made (5 Dec 2026): K1-A, K2-A, K3-A

The chosen variant decides. The other is reported as a supplement only and is never used as a repair after the run.

| | A | B | Chosen and why |
|---|---|---|---|
| **K1 what is "inside"** | A bracket counts as inside if its range touches the value area (at least one TPO inside), as in the teaching material: "trade back inside ... for two consecutive 30-minute periods" | A bracket counts as inside if it **closes** inside the value area (stricter) | **A (chosen).** Closest to the source text. B is reported as a supplement; the other channel also had a stricter version (48.2%) |
| **K2 stop for the money (C3)** | Stop at the session extreme before entry, plus 1 point (for a short the day's high so far, for a long the low). If that point is hit again, the breakout succeeded after all and the idea no longer holds | No stop: exit at the other side or at the 16:00 close | **A (chosen).** A rule without a stop is not a rule for most traders, and the day's extreme is a commonly used place where the idea fails [assumption: common explanation, not in the source itself]. B as a supplement; C1 is measured without a stop either way |
| **K3 decisive control group (C2)** | Null A, a twin on a random day: for every real setup in P1 one chance trade on a random other valid day of P1, at the same time of day, direction by a fair coin, target and stop at the same distance as in the real setup, measured in multiples of the 14-day average daily range (ATR 14 on daily bars). Same 16:00 close, same costs | Null B, same day: on the same setup day an entry at a random bracket close (10:00 to 15:30) at which the price is inside the value area, regardless of the two-period rule, same direction and the same other side as target | **A (chosen).** Same distance and same remaining time, so it tests whether the setup gives more crossings than volatility alone (weak point 4). A coin flip is my fixed null for indices. B tests something narrower and has a skewed distance; B is reported as a supplement |

## 4. The three fixed rules

**Costs.** Spread from the SPREAD column at the entry minute (unit 0.01, in points), plus 1 point slippage per side [verified, fixed method of earlier Nasdaq tests]. If the spread is 0 or empty, the median spread of that calendar year. Sensitivity: slippage 0, 1 and 2 times, and no costs. C1 (the probability) has no costs.

**Order.** Path per minute bar from the entry. Stop and target in one bar counts as stop.

**Control group.** 10,000 runs, seed 41. Decisive per K3; the other always as a supplement. For C2 I compare the share that reaches the other side (or, in Null A, the target at the same distance), without a stop, as in C1. In addition, the mean net result with the K2 stop. Order of looking: the control group first, then the rule.

## 5. Periods

| Run | Period | Role |
|---|---|---|
| P1 | 2 January 2020 to 5 November 2026 | About the "7 years" of the other channel and my fixed start for intraday tests. Decisive |
| P0 | 2017 to 2019 | Supplement: the same rule before [assumption: real minute data on USTEC from 2017, to be confirmed in the data check] |
| P3 | per year | Distribution, not decisive |

## 6. When is the idea dead (in advance)

| Claim | Falsified if |
|---|---|
| C1 | The upper end of the 95% interval (Wilson) of the share reaching the other side is below 80% |
| C2 | That share is not above percentile 95 of the decisive control group |
| C3 | The upper end of the 95% interval (bootstrap) of the mean net result in basis points is below 0 |
| C4 | No verdict; side by side only |

Below 100 setups in P1: "insufficient setups" for all claims. Below 100 in a subgroup (long or short): that subgroup "insufficient". If a claim falls: no repair, no other value-area percentages, row sizes, time frames, filters or stops, including the variants not chosen at K1 to K3. If claims stand, I write "not falsified", with the limits, not "works".

## 7. What I report, whatever the outcome

Numbers of valid days, days with an open outside the value area, setups, days with the other side touched before the entry; C1 with interval, long and short, per year, next to 80% and next to 44.4% and 48.2%; C2 percentiles against Null A and Null B with their mean shares; C3 win rate, mean net result in points and basis points with interval, profit factor, mean win and loss, the three slippage levels and no costs, longest losing streak, largest drawdown of the summed points; median value-area width against the costs; the variants not chosen at K1 to K3; everything again with the tick-volume value area, and that version also without April to November 2026; P0 next to P1.

## 8. Self-test and noise check before the real data (fixed)

**Self-test** on hand-made days: a known profile with a hand-computed POC, VAH and VAL (TPO and volume); open above, open below, open inside (no setup); "inside" per K1 A and B; other side touched before entry; target and stop in one bar; a setup completing after 15:30 (no trade).

**Noise check:** 24 fake markets of 1,500 trading days of minute bars, built from 60 steps per minute, no trend and no effect of any kind, fixed spread of 1 point, random tick volume, seed 7. Required: mean percentile of C2 against the decisive control group between 35 and 65, at most 2 of 24 above 95. The share that reaches the other side on noise is reported too: that is what geometry alone gives. If the script fails, find the cause first and write a new version of this document, before the real data.
