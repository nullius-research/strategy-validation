# Hypothesis: Cutler RSI(3) below 10 on QQQ (test U)

Date: 3 December 2026 · Source: Substack post by a strategy research website, 12 Nov 2026 · Status: **version 1.0, choices K1 to K6 made by the daily task (recommended option), approved in advance on 22 Nov 2026. No price data opened for this test yet.** The Dutch version is binding; this is a translation.

Legend: **[verified]** = checked or computed myself · **[assumption]** = not checked myself, or a choice in the measurement

Rule of the game: everything below is fixed before the first run. After the first real run nothing changes; a new version gets a new date.

## 1. The claim

[verified, source read 3 Dec 2026] Rules, verbatim:
- "Calculate the three-day Cutler RSI on daily closes. When it falls below 10, buy QQQ at the next session's open."
- "After entry, watch for the first daily close above the previous session's close. Sell at the following open."
- "Cutler RSI uses simple moving averages of price gains and losses."

Result: "The backtest recorded 454 trades and a 2.1 profit factor after 0.06% round-trip commissions." The period is not stated in the text. Strategy 1 in the same post (already tested as test T) runs from March 1999 to September 2026. The post: "Cutler RSI offers a simpler daily reversal."

No win rate, no drawdown, no stop, no target given.

## 2. Testable claims

| # | Claim | Testable as |
|---|---|---|
| C1 | Profit factor 2.1 after costs | Net profit factor, with 95% interval (bootstrap per trade) |
| C2 | 454 trades | Descriptive: number of trades in P0 (reproduction); the source's period is unknown |
| C3 | The rule picks better entry days than chance (implicit: "a simpler daily reversal") | Mean net return per trade against Null A: random entry days, same exit rule |

## 3. Weak points, named in advance

1. [verified] The source does not state its period. Probably the whole QQQ history up to about September 2026, like strategy 1 [assumption]. Then there is no period the source could not see, except October and November 2026 (too short). Reproduction therefore proves little; C3 (against the control group) decides.
2. [verified] The QQQ price file in `data/` was already opened for test T (28 Nov). There, Cutler RSI(3) was measured only as a sensitivity with a different threshold (22) and a different exit (RSI above 55). The rule of this test was never run in the repository. The file is opened for this test only after this document is committed.
3. [verified, log] Fifth long-only mean-reversion test on a US index, after Buy the Dip, E (RSI(2) pullback), I (Triple RSI) and T (RSI(3) + filters). Those four ranked high against random entry dates (percentile 99.9 to 100). The outcomes are not independent; in advance I expect a high percentile rather than a low one [assumption].
4. [assumption, reasoned] No stop. The risk sits in the daily lows during a trade and in the overnight gap to the open at which the position is sold.
5. [verified] The source charges 0.06% commission per round trip. Our fixed costs are 2 basis points (K4). With our costs the measurement is milder for the claim; I report the PF at 6 bp next to it.
6. [assumption, reasoned] The exit rule ("first higher close") is short: a few days on average. Even with a random entry on a rising index such an exit often wins. A high win rate therefore says little; that is why we test against Null A with the same exit.

## 4. Mechanical translation (fixed)

All points below are **[assumption]**: choices to turn the text into rules.

**4.1 Market and data.** QQQ daily prices (open, high, low, close) from `data/QQQ_yahoo_D1_19990310_20261127.csv.xz` (Yahoo v8 chart, downloaded 28 Nov 2026, SHA-256 of the original 5e0d59de... per `data/README.md`). Splits are handled in the Yahoo series. Price series per K6.

**4.2 Cutler RSI(3).** Change d(t) = close(t) - close(t-1). Gain = max(d, 0), loss = max(-d, 0). Average gain and average loss = simple mean over the last 3 days up to and including t. RSI = 100 - 100 / (1 + average gain / average loss). Average loss 0: RSI = 100. First value on the fourth trading day.

**4.3 Signal on day t.** Per K1.

**4.4 Entry.** At the open of day t+1 (the entry day).

**4.5 Exit.** First check day k (per K2) with close(k) > close(k-1), strictly greater. Sell at the open of day k+1. No stop, no target, no time limit. If k+1 lies beyond the end of the period: close at the last close and report separately.

**4.6 One position at a time.** A signal during an open trade is dropped. A signal on day k itself (the day of the exit signal) counts: entry at the open of k+1, the same open as the exit (costs twice).

**4.7 Return per trade.** open(exit) / open(entry) - 1 - costs. For a trade still open at the end: close(last day) / open(entry) - 1 - costs.

## 5. The three fixed rules

**Costs.** Per K4, subtracted from each return as a round trip. Sensitivity: 0, 2, 6 and 10 bp.

**Order.** Entry and exit at the open. The rule has no stop or target within the day, so the intraday path decides nothing [verified, rules]. Measured per trade anyway: the lowest daily low against the entry price, because without a stop that is where the risk is.

**Control groups.** 10,000 runs, seed 38. Look at the control first, then at the rule.
- **Null A, decisive for C3:** a sequential process, like the rule itself. Every trading day in the period (after the warm-up days) becomes a fake signal with probability p; then exactly the rule's handling: entry at the next open, the same exit rule (4.5), one position at a time, a signal during an open trade is dropped. p is set so that the mean number of trades equals the rule's (bisection, 18 steps of 40 runs). Tests whether RSI(3) below 10 picks better entry days than a random day, with the same ticker, direction and exit. This is the fixed null for long-only stocks (random entry dates).
- **Null B, supplementary:** random signal days from all trading days, as many trades as the rule, one position at a time; each fake trade gets the duration of a real trade (the real durations, shuffled). Tests the same with the same time in the market. Not decisive.

## 6. Noise check before the real data (fixed)

24 fake markets of 6,950 trading days (about 27.6 years), random walk with memoryless daily returns, drift 0.04% and volatility 1.8% per day [assumption: roughly QQQ], as in test T. Open = previous close × (1 + N(0; 0.4%)); high and low = highest and lowest of open and close, × (1 ± |N(0; 0.6%)|). Seed 7, 2,000 runs per set, costs 2 bp.

Threshold: percentile against Null A on average between 35 and 65, at most 2 of 24 above 95. If the check fails, first repair the script or the control group (new version, reason in the measurement log), before the real data; at most two repair rounds. Null B is measured as well; if Null B falls outside the same threshold, Null B is not reported in run 01 (fixed in advance).

Self-test before the noise check: Cutler RSI on a hand-computed series, signal (K1), exit day (K2), sale at the next open, signal dropped during a trade, signal on the exit-signal day, trade open at the end, costs.

## 7. Periods (fixed)

| Run | Period | Role |
|---|---|---|
| P1 | 10 Mar 1999 to 27 Nov 2026 inclusive (all data, per K3) | **Decisive** for C1 and C3 |
| P0 | 10 Mar 1999 to 30 Sep 2026 inclusive, costs 6 bp as in the source | Reproduction: 454 trades, PF 2.1? Not decisive |
| P2 | 1999-2008, 2009-2019, 2020 to 27 Nov 2026 inclusive | Distribution. Fewer than 100 trades per part: insufficient. 2020-2026 is also the daily task's default period (alternative of K3) |
| P3 | SPY, 29 Jan 1993 to 27 Nov 2026 inclusive (per K5) | Other market, same rules. Supplementary, not decisive |

Sensitivity next to P1: costs 0, 6 and 10 bp; the other variant of K1 and of K2; adjclose (K6).

## 8. When is the idea dead (in advance)

| Claim | Falsified in P1 if |
|---|---|
| C1 | The upper bound of the 95% interval of the net PF (2 bp) is below 2.1. Also reported at 6 bp |
| C2 | Not falsifiable (source period unknown); only set next to the claim |
| C3 | The mean net return per trade is not above percentile 95 of Null A |

After the run: no other RSI periods, thresholds, exits, filters or periods. If a claim survives, it is "not falsified in this measurement", not "works".

## 9. Choices (daily task 3 Dec 2026, recommended option A, approved in advance on 22 Nov 2026)

| Choice | A (chosen) | B |
|---|---|---|
| K1 Signal | Level: RSI(3) < 10 at the close of day t, like the threshold rules in the same post ("RSI(3) is below 22") | Cross: RSI(3) < 10 on day t and ≥ 10 on day t-1 ("falls below") |
| K2 First exit check day | The close of the entry day itself, compared with the close of the signal day (literally "After entry": entry is at the open, the close comes after it) | Only from the close of the day after the entry day |
| K3 Decisive period P1 | All QQQ data, 10 Mar 1999 to 27 Nov 2026: the claim covers 454 trades, which points to a long period; as in test T | 2020 to 27 Nov 2026 (daily task default); included as part of P2 in the run |
| K4 Decisive costs | 2 bp round trip, our fixed costs (as Buy the Dip, E, I, T) | 6 bp as in the source; included in P0 and as a sensitivity |
| K5 SPY as extra market (P3) | Yes, supplementary; SPY daily is in `data/` | No |
| K6 Price series | Close and open without dividend adjustment (close), as E, I and T; adjclose as a sensitivity | Adjclose decisive |

## 10. What I report, whatever the outcome

The funnel: trading days, days with RSI(3) < 10, signals dropped during an open trade, trades. Per period: trades, win rate (95%, Wilson), mean net return (95%), PF (95%), worst trade, lowest daily low, mean duration, time in the market, drawdown at $100,000 per trade, and buy and hold over the same period. Percentiles against Null A and Null B. Cost sensitivity, adjclose, the variants of K1 and K2. The noise check and the self-test.

## 11. Next step

1. Commit this document before any real data (SHA in the measurement log).
2. Script `cutler_rsi3_qqq.py` based on test T, self-test, noise check from 6.
3. Data check (metadata only), then run 01, once.
4. Code and data on GitHub before publication (after approval).
