# Hypothesis: RSI(2) below 20 with QQQ below its 200-day average (test AB)

Date: 20 December 2026 · Source: Instagram post by a strategy research website, 14 Dec 2026 (named in the private project files) · Status: **version 1.0, choices K1 to K7 by the daily task (recommended option), approved in advance on 22 Nov 2026. No price data opened for this test yet.** The Dutch version is binding; this is a translation.

Legend: **[verified]** = checked or computed myself · **[assumption]** = not checked myself, or a choice in the measurement

Ground rule: everything below is fixed before the first run. After the first real run nothing changes; a new version gets a new date.

## 1. The claim

[verified, caption read 20 Dec 2026] Rules, verbatim:
- "Buy at the next open when RSI(2) is below 20 and QQQ is below MA200; exit at the next open when RSI(2) is above 50."

Result, verbatim:
- "539 trades, 70% win rate, +1.16% average trade, and a 2.50 profit factor"
- "Operates with no stop-loss, recording a -19.3% worst trade and a -27.5% maximum drawdown."
- Presented as "a promising mean-reversion edge".

Not stated: period, costs, type of RSI, type of moving average.

## 2. Testable claims

| # | Claim | Testable as |
|---|---|---|
| C1 | Profit factor 2.50 | Net profit factor, with a 95% interval (bootstrap over trades) |
| C2 | Win rate 70% | Share of trades with a net return above zero, 95% interval (Wilson) |
| C3 | Average trade +1.16% | Mean net return per trade, 95% interval (bootstrap) |
| C4 | An edge: the rule picks better entry days than chance | Mean net return per trade against Null A (random entry days, same ticker, direction and holding times) |
| C5 | 539 trades, worst trade -19.3%, maximum drawdown -27.5% | Descriptive: the source period is unknown; shown next to the claim |

## 3. Weak points, named in advance

1. [verified] The source does not state its period. The QQQ series in `data/` starts on 10 Mar 1999. Whether 539 trades are possible on that series I do not know and may not check before the commit; a much smaller count would point to a longer series or other data at the source [assumption].
2. [verified] The QQQ price file was already opened for test T (28 Nov) and test U (3 Dec). This rule (RSI(2) below 20 with price BELOW the 200-day average) has never been run in the repository [verified, grep over the scripts and runs of T and U]. The file is opened for this test only after this document is committed.
3. [verified, log] Sixth long-only mean-reversion test on a US index (after Buy the Dip, E, I, T, U). Those scored high against random entry days. Difference: this rule only buys in a falling market, the opposite of the usual "above the 200-day" filter. In advance I expect a high percentile against Null A, but with wide spread, because the trades fall in few periods (2000-2003, 2008, 2022) [assumption].
4. [assumption, reasoned] Possibly few trades. If P1 has fewer than about 100 trades, C1 to C4 are reported as insufficient and no conclusion is drawn.
5. [assumption, reasoned] No stop. The risk sits in daily lows during a trade and in gaps up to the open at which the position is sold. Trades in the same bear market are not independent; the per-trade bootstrap interval is therefore too narrow [assumption].
6. [assumption, reasoned] On a rising index a short trade often wins, also by chance. The comparison with Null A decides, not the win rate.
7. [verified] Source costs unknown. Our fixed cost is 2 basis points per round trip (K5); 6 and 10 bp as sensitivity.

## 4. Mechanical translation (fixed)

All points below are **[assumption]**: choices to turn the text into rules.

**4.1 Market and data.** QQQ daily prices (open, high, low, close) from `data/QQQ_yahoo_D1_19990310_20261127.csv.xz` (Yahoo v8 chart, retrieved 28 Nov 2026, SHA-256 of the original 5e0d59de... per `data/README.md`). Splits are adjusted in the Yahoo series. Price series per K7.

**4.2 RSI(2).** Per K1. Wilder: change d(t) = close(t) - close(t-1), gain = max(d, 0), loss = max(-d, 0); seed = simple mean of the first 2 changes (day 2); then average(t) = average(t-1) × 1/2 + value(t) × 1/2. RSI = 100 - 100 / (1 + avg gain / avg loss); avg loss 0 gives 100.

**4.3 MA200.** Per K2: simple mean of the last 200 closes up to and including day t. First value on the 200th trading day; no signal before that.

**4.4 Signal on day t.** RSI(2)(t) < 20 and close(t) < MA200(t), both on the close of day t (a level, not a cross).

**4.5 Entry.** At the open of day t+1 (entry day e).

**4.6 Exit.** First check day k (per K3) with RSI(2)(k) > 50, strictly greater. Sell at the open of day k+1. No stop, no target, no time limit. If k+1 lies beyond the end of the period: close at the last close and flag it.

**4.7 One position at a time.** A signal during an open trade is dropped. A signal on day k itself is impossible (RSI above 50 and below 20 at once) [verified, definition].

**4.8 Return per trade.** open(exit) / open(entry) - 1 - costs. For a trade open at the end: close(last day) / open(entry) - 1 - costs.

**4.9 Drawdown as in the source (C5).** Descriptive: 100% of equity per trade, returns compounded, marked to the close daily during a trade (entry at the open, exit at the open). Largest fall from peak to trough. Also the drawdown at $100,000 per trade (not compounded), as in earlier tests.

## 5. The three fixed rules

**Costs.** Per K5, subtracted as a round trip from every return. Sensitivity: 0, 2, 6 and 10 bp.

**Order.** Entry and exit at the open. The rule has no intraday stop or target, so the intraday path decides nothing [verified, rules]. Measured per trade anyway: the lowest daily low against the entry price.

**Control groups.** 10,000 runs, seed 38. Look at the control first, then the rule.
- **Null A, decisive for C4:** random signal days from all trading days from the first day with an MA200, the same number of trades as the rule, one position at a time; every fake trade gets the holding time of a real trade (the real holding times of the closed trades, shuffled). Same ticker, direction, number of trades and time in the market. This is the fixed null for long-only stocks (random entry dates), with holding time instead of a stop because the rule has no stop.
- **Null B, supplementary:** a sequential process with the rule's own exit (RSI(2) > 50): every trading day becomes a fake signal with probability p, then exactly the rule's handling; p set so the mean number of trades equals the rule's (bisection, 18 steps of 40 runs). Not decisive.
- **Null C, supplementary:** like Null A, but signal days only from days with the close below MA200. Tests whether RSI(2) below 20 adds anything inside the falling market. Not decisive.

## 6. Noise check before the real data (fixed)

24 fake markets of 6,950 trading days (about 27.6 years), random walk with memoryless daily returns, drift 0.04% and volatility 1.8% per day [assumption: roughly QQQ], as in tests T and U. Open = previous close × (1 + N(0; 0.4%)); high and low = highest and lowest of open and close, × (1 ± |N(0; 0.6%)|). Seed 7, 2,000 runs per set, costs 2 bp.

Threshold: percentile against Null A on average between 35 and 65, at most 2 of 24 above 95. If the check fails, fix the script or the control first (new version, reason in the log), before the real data; at most two repair rounds. Null B and Null C are measured too; if either falls outside the same threshold, it is not reported in run 01 (fixed in advance).

Self-test before the noise check: Wilder RSI(2) on a hand-computed series, MA200 on a short series, signal (both conditions, the edge value 20 and the MA itself do not count), exit day (K3), sale at the next open, dropped signal during a trade, open trade at the end, costs, compounded drawdown, control groups without overlap.

## 7. Periods (fixed)

| Run | Period | Role |
|---|---|---|
| P1 | 10 Mar 1999 to 27 Nov 2026 (all data, per K4; signals from the first day with an MA200) | **Decisive** for C1 to C4 |
| P2 | 1999-2008, 2009-2019, 2020 to 27 Nov 2026 | Breakdown. Under 100 trades per part: insufficient. 2020-2026 is also the daily task's standard period (alternative of K4) |
| P3 | SPY, 29 Jan 1993 to 27 Nov 2026 (per K6) | Other market, same rules. Supplementary, not decisive |

Sensitivity next to P1 (descriptive, not decisive): costs 0, 6 and 10 bp; Cutler RSI (K1 B); EMA200 (K2 B); first check day the day after entry (K3 B); adjclose (K7 B); without the MA filter (RSI(2) < 20 on all days); the classic mirror (RSI(2) < 20 with the close ABOVE MA200).

## 8. When is the idea dead (in advance)

| Claim | Falsified in P1 if |
|---|---|
| C1 | The upper bound of the 95% interval of the net PF (2 bp) is below 2.50 |
| C2 | The upper bound of the 95% interval (Wilson) of the win rate is below 70% |
| C3 | The upper bound of the 95% interval of the mean net return is below +1.16% |
| C4 | The mean net return per trade is not above the 95th percentile of Null A |
| C5 | Not falsifiable (source period unknown); only shown next to the claim |

If P1 has fewer than 100 trades: C1 to C4 "insufficient", with the numbers.

After the run: no other RSI periods, thresholds, exits, filters or periods. If a claim stands, it is "not falsified in this measurement", not "works".

## 9. Choices (daily task 20 Dec 2026, recommended option A, approved in advance 22 Nov 2026)

| Choice | A (chosen) | B |
|---|---|---|
| K1 RSI variant | Wilder (smoothing 1/2), the default in Amibroker and most charting software; as in test T | Cutler (simple mean over 2 days); as sensitivity |
| K2 MA200 | Simple moving average (SMA) of 200 closes, close compared with the MA on the same day | Exponential (EMA 200); as sensitivity |
| K3 First exit check day | The close of the entry day itself (entry is at the open, the close comes after), as in test U | From the close of the day after entry, as in test T; as sensitivity |
| K4 Decisive period P1 | All QQQ data, 10 Mar 1999 to 27 Nov 2026: the claim covers 539 trades, which points to a long period; as in tests T and U | 2020 to 27 Nov 2026 (daily task standard); in the run as part of P2 |
| K5 Decisive costs | 2 bp round trip, our fixed cost (as Buy the Dip, E, I, T, U) | 6 bp; as sensitivity |
| K6 SPY as extra market (P3) | Yes, supplementary; SPY daily is in `data/` | No |
| K7 Price series | Close and open without dividend adjustment (close), as E, I, T and U; adjclose as sensitivity | Adjclose decisive |

## 10. What I report, whatever the outcome

The funnel: trading days with an MA200, days below MA200, days with both conditions, signals dropped during an open trade, trades. Per period: trades, win rate (95%, Wilson), mean net return (95%), PF (95%), worst trade, lowest daily low, mean holding time, time in the market, compounded drawdown (4.9), drawdown at $100,000 per trade, and buy and hold over the same period. Percentiles against Null A, B and C. The sensitivities from section 7. The noise check and the self-test.

## 11. Next step

1. Commit this document before any real data (SHA in the log).
2. Script `qqq_rsi2_below_200.py` based on test U, self-test, noise check from section 6.
3. Data check (metadata only), then run 01, once.
4. Code and data on GitHub before publication (after approval).
