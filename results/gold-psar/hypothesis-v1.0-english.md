# Hypothesis: Parabolic SAR on gold 4 hour, with a prop firm challenge (test V), version 1.0

Date: 4 December 2026 · Source: short social media video of 1 November 2026 · Status: **version 1.0, approved on 4 December 2026 with choices K1-B, K2-A, K3-A and K4-A. Rules of the firm checked on 4 Dec on the firm's own site (chapter 6). No price data looked at for this test yet.**

This is a translation. The Dutch version (`hypothesis-v1.0-dutch.md`) is binding.

Legend: **[verified]** = checked or calculated myself · **[assumption]** = not checked myself, or a choice in the measurement

Rule of the game: everything below is fixed before the first run. Nothing is changed after the run. If a choice turns out to be untenable, a new version with a new date follows, and this result stays as it is.

## 0. Not blind

1. [verified, log] The same gold export (XAUUSD M30) was used in test F (dead), test P (C2 falsified) and test Q (C2 and C4 falsified, same source account). I know the rough path of gold in this period, including the strong rise in 2025. A trend-following system like this one probably benefits from that [assumption].
2. [verified, caption 4 Dec] **Another testing channel has already measured this rule** (24 Nov 2026): in the two years of the claim 251 trades, profit factor 1.63, 98% of 394 challenges passed; since 2011 PF 1.22, 45% of challenges passed, better than 299 of 300 twins with a random direction. So I know their result before our measurement. Every choice below follows the fixed method of earlier tests, not their result. This is stated in every publication.
3. New for us: the Parabolic SAR, the 4 hour time frame, the trailing stop and the 3R target. I have not seen those numbers yet.

## 1. What the source promises

[verified, caption read on 4 Dec 2026] Rules in words:
- gold (XAUUSD), 4 hour;
- "When the price breaks above the dots, the strategy opens a buy trade." Below the dots: sell;
- "The dots are the stop, and they follow the price.";
- "The target is 3× the risk, but the dots close most trades before the target.";
- 1% risk per trade, "$1,000 on a $100K account".

[verified, caption] Numbers of the source: "two years of real gold prices, with the spread charged": 256 trades, 45% won, worst day -4%, maximum drawdown 4.1%, 17 of 24 months positive, +$61,176 on $100,000. "1,000 simulated [firm A] 2-Step challenges. 92% passed, 2.4% failed, and 5.8% hadn't finished after a year. None broke the daily limit." Median 164 days to pass both phases. "only 28 of the 256 trades reached the target". Average win two times the average loss.

[verified] Not stated: the SAR settings, whether the entry happens on the close of the bar or during the bar, the cost level, what happens after the target, how the 1,000 challenges were drawn.

Testable claims:

| # | Claim | Testable as |
|---|---|---|
| C1 | The rule makes money after costs | Mean net R per trade with a 95% interval |
| C2 | The flip of the dots picks better moments and directions than chance | Real result against the decisive control group (K2) |
| C3 | 256 trades, 45% won, max drawdown 4.1%, 28 targets, +$61,176, 17 of 24 months | Descriptive only, next to our measurement (reconstruction, see 2.1) |
| C4 | 92% of the challenges passed | Pass rate in our simulation (chapter 6), with a 95% interval |
| C5 | That pass rate comes from the rule, not from the challenge itself | Descriptive only: the same simulation with the trades of the control group (as in tests O and Q) |

## 2. Weak points, named in advance

1. [verified] We test a public, pre-fixed translation of the caption, not the source's EA (available only through a comment and a direct message; deliberately not requested, as in test Q). A result other than 256 trades or 45% can come from our translation. That is why C3 is descriptive only, and every publication says it is a reconstruction.
2. [verified, calculation] The source's numbers hang together: +$61,176 over 256 trades is +$239 per trade, so +0.239R. With 45% winners and average win = 2 × average loss, the average loss is about 0.68R and the profit factor about 1.64. The trailing stop makes losses smaller than the full risk on average. The other testing channel measured PF 1.63 in the same two years.
3. [verified, calculation] 28 of 256 trades (10.9%) reached the target. So about 34% of the trades won without the target, closed by the dots. The result depends strongly on exactly how the stop trails (K1 and the SAR calculation, 3.3).
4. [assumption] A worst day of -4% at 1% risk per trade needs several full losses on one day or a gap over the stop. With a maximum drawdown of 4.1%, the largest drop then almost coincides with that one day. No verdict in advance; we report both.
5. [assumption] Two years is short for a trend-following system, and gold rose strongly in those two years. Hence P0 and the supplementary overview per year (chapter 5).
6. [assumption] Broker time is probably GMT+2 or GMT+3. H4 bars and trading days are in broker time. The firm's daily limit applies in CE(S)T; I ignore the difference of 1 to 2 hours, as in test Q.

## 3. Mechanical translation

All points below are **[assumption]**: choices to translate the text into rules.

**3.1 Data.** `XAUUSD_M30_199804220000_202611052200.csv`, the same MT5 export as tests F, P and Q, SHA-256 c7d40c32a3d53f7ccfcc199b51d910daccaeafc2e6f996a0a9e1925aa684d7d2 [verified 4 Dec, only the file, not the prices]. H4 bars are built from the M30 bars per block of 4 broker hours (0, 4, 8, 12, 16, 20), as MT5 does. The path of every trade is walked on M30.

**3.2 Usable data.** Same check as tests F, P and Q: start 1 May 2017 [verified, data check test Q]. Warm-up: the first 100 H4 bars after that start do not count (the SAR forgets its start quickly).

**3.3 Parabolic SAR.** Wilder standard with the default settings of MT5 and TradingView: acceleration starts at 0.02, rises by 0.02 with every new extreme, maximum 0.20. The dot of bar t is computed from the bars up to and including t−1 and is therefore fixed at the open of bar t. For a long the dot never lies above the lows of the two previous bars (short mirrored). On a reversal the new dot becomes the extreme of the previous trend and the acceleration starts again at 0.02. The script is checked against a second, separate implementation. MT5 may differ in details [assumption]; that is part of the reconstruction.

**3.4 Entry and exit (K1).** See the table under 3.9.

**3.5 Stop.** The stop is the dot of the running H4 bar and moves per H4 bar (within an H4 bar it stays put). Start risk = distance from the actual entry to the dot at the moment of entry. Minimum start distance 1.00 USD, as in tests F, P and Q; smaller: no trade.

**3.6 Target.** Fixed at entry ± 3 × start risk. Does not move.

**3.7 After the target (K3).** See the table under 3.9.

**3.8 One position at a time.** A flip during an open trade in the same direction does not exist; a flip to the other side closes the trade through the stop.

**3.9 Further details.**
- R = net result in USD per ounce divided by the start risk. Win rate = share of trades with net R > 0.
- In the M30 bar of the entry only the stop counts; the target counts from the next M30 bar (as in test Q).
- If a trade runs over a weekend or holiday, the first open after it applies.
- ATR(14) after Wilder on H4, value of the closed bar; used only for the stop distance of the control group.
- Maximum drawdown in % (C3): over P1 with a fixed risk of $1,000 on $100,000 without reinvesting, on closed balance. Worst day and positive months the same way.

### Choices made (4 Dec 2026): K1-B, K2-A, K3-A, K4-A

Chosen = decisive. The non-chosen variant is only reported as a supplement (K1-A, K2-B) or not used (K3-B, K4-B as decisive; the long period remains P0).

| | A | B | Chosen and why |
|---|---|---|---|
| **K1 entry and exit** | During the bar: as soon as the price touches the dot, out at the dot and immediately reversed in at the same level (the classic "stop and reverse") | Out during the bar at the dot (the stop), new trade at the open of the next H4 bar, if the dots are on the other side on that bar | **B (chosen).** An MT5 EA usually reads an indicator on the closed bar and acts on the new bar [assumption]. Also, filling exactly at a level gives a gift on noise (noise check of test Q); with B the entry is at an open. A is reported as a supplement |
| **K2 decisive control group** | Null A: random sequential process as in tests F, P and Q. Waiting time from the rule's waiting times, direction coin flip, start distance from the rule's start distances (20 quantiles, as a multiple of the ATR), then the same trailing SAR from the entry and the same 3R target | Null B: twins at exactly the same entry moments as the rule, with a random direction and the same start distance, then the same trailing SAR and 3R. Flips during an open twin trade are skipped | **A (chosen).** Fixed method: coin flip in a sequential process, as for gold in F, P and Q. A tests timing and direction together, B only the direction. B is the method of the other testing channel and is always reported as a supplement, so both stand side by side |
| **K3 after the target** | Wait for the next flip (so a trade in the other direction) | At the next H4 open enter again in the same direction as long as the dots stay on the same side, with the dot as the new stop | **A (chosen).** The caption names only the flip as an entry. B turns one trend into several trades, which the source does not describe |
| **K4 decisive period** | P1: the two years of the claim (see 5); P0 as a supplement | The whole usable period (May 2017 to Oct 2026) decisive; P1 only next to the claim | **A (chosen).** Fixed method: the period of the claim decides (test Q: 5 years, tests T and U: their own period). Note: choosing B now because the other testing channel found a weaker result over a long period means choosing with knowledge of a result. I do not want that. P0 shows the long picture anyway |

Not put forward as a choice, but fixed: SAR settings 0.02 / 0.02 / 0.20 (3.3). Another setting would be a guess; the default is the same in both large platforms [assumption: not rechecked in both platforms]. What is not chosen at K1 to K4 is only reported as a supplement and never used as a repair after the run.

## 4. The three fixed rules

**Costs.** 0.40 USD per ounce round trip (spread plus slippage), equal to tests F, P and Q [assumption]. Sensitivity: 0, 0.40 and 0.80 USD. Swap not counted (trades sometimes run for days) [assumption: limitation, stated in the publication].

**Order.** The path runs per M30 bar from the entry. If a bar touches stop and target together, it counts as stop. If a bar opens beyond the stop or the target, exit at that open. At a new H4 bar the stop moves to the new dot; if the open of the first M30 bar is already beyond that new dot, out at that open.

**Control group.** 10,000 runs, seed 31. Decisive according to K2; the other always as a supplement. Compared: the mean net R per trade. Same costs and path rules. Order of looking: first the control group, then the rule.

## 5. Periods

| Run | Period | Role |
|---|---|---|
| P1 | 1 Nov 2024 to 31 Oct 2026 inclusive (broker date) | The "two years" of the source, ending at the video of 1 Nov 2026 [verified: date of the video; assumption: the source ends there]. Decisive under K4-A |
| P0 | Start of usable data (3.2) to 31 Oct 2024 inclusive | Supplement under K4-A: the same rule before the period of the claim |
| P3 | per year | Distribution over the years, not decisive |

The trading days of 2 to 5 Nov 2026 are not used.

## 6. The prop firm simulation (fixed, the same as test Q)

[verified, the firm's own site, 4 Dec 2026] Rules 2-Step, account $100,000: target phase 1 10%, phase 2 5%, reached with all positions closed; maximum daily loss 5% of the initial capital below the balance at 00:00 CE(S)T, on equity; maximum loss fixed at $90,000, on equity; at least 4 trading days per phase (day with at least one opened position); no time limit stated. The same as the check of 21 Nov for test Q.

[assumption, translation into code, the same function as test Q]
- **Position:** risk $1,000 per trade on the start risk. Ounces = 1,000 / start risk. Costs = ounces × 0.40 USD.
- **Daily loss and maximum loss:** on equity including open loss (lowest price per M30 bar for a long, highest for a short), against the balance at the start of the broker day.
- **Target:** phase passed as soon as the closed balance reaches the target and there are at least 4 trading days with an entry in that phase. Phase 2 starts with $100,000 on the next trading day. Passed = both phases, as the source says ("passing both steps").
- **Draw:** 1,000 challenges, start day drawn at random from the trading days of P1, excluding the last year (seed 31). Still running after 365 calendar days or at the end of P1: "not finished", as the source says.
- **Pass rate** with a 95% interval (Wilson, with the note that overlapping draws are not independent, so the interval is too narrow). Also: failed, not finished, median duration, the number of times the daily limit was the cause.
- **C5 (descriptive):** the same simulation with the trades of the decisive control group, 2,000 runs.
- **Supplement:** the same simulation with start days over the whole usable period (May 2017 to Oct 2025), to give the long picture.

## 7. When is the idea dead (in advance)

| Claim | Falsified if |
|---|---|
| C1 | The upper bound of the 95% interval (day bootstrap) of the mean net R per trade in the decisive period is below 0 |
| C2 | The mean net R per trade in the decisive period is not above percentile 95 of the decisive control group |
| C3 | No verdict; only side by side |
| C4 | The upper bound of the 95% interval of the pass rate is below 92% |
| C5 | No verdict; descriptive only |

If C2 falls, the idea is dead: no repair, no optimising, no other SAR settings, targets, filters or time frames. That also applies to the variants not chosen at K1 to K4. Fewer than 100 trades in the decisive period: "insufficient trades".

If C1 and C2 stand, I report "not falsified", with the limitations, and not "works".

## 8. What I report, whatever the outcome

- Number of flips, trades, share long, how many trades drop out through the minimum stop.
- Win rate with interval, mean net R with day bootstrap (95%), profit factor, average win and loss in R.
- Number of trades that reach the target.
- Percentile against Null A and Null B.
- Result per year, the three cost levels, median start distance in USD against the costs.
- Longest run of wins and losses; maximum drawdown in R and in %; worst day; positive months.
- Pass rate, failed, not finished, median duration, next to 92%, 2.4%, 5.8% and 164 days.
- P0 next to P1; C3 next to 256 trades, 45%, 4.1%, 28 targets, +$61,176 and 17 of 24.
- The variant not chosen at K1, as a supplement.

## 9. Noise check before the real data (fixed)

24 synthetic series: random walk with the volatility of gold (15% a year), drift 0 and 8% a year, with 600 steps per M30 bar (as test Q v1.1, because of stops close to the price) [assumption, chosen before seeing the data]. Required: mean percentile against the decisive control group between 35 and 65, at most 3 of 24 above 95. If the script does not achieve that, first find the cause and a new version of this document, before the real data.

## 10. Next step

1. Approved on 4 Dec (K1-B, K2-A, K3-A, K4-A). SHA-256 recorded before the run; the English version is a translation (Dutch is binding).
2. Script `gold_psar.py`: SAR against a second implementation, challenge with the function of test Q, self-test, noise check, data check (metadata only), then run 01.
