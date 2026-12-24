# RSI(2) below 20 with QQQ below its 200-day average: results

A strategy research website posted this rule on Instagram (14 December 2026): "Buy at the next open when RSI(2) is below 20 and QQQ is below MA200; exit at the next open when RSI(2) is above 50." It reports "539 trades, 70% win rate, +1.16% average trade, and a 2.50 profit factor", "a -19.3% worst trade and a -27.5% maximum drawdown", with no stop. The period and the costs are not stated.

The rule is unusual: the classic RSI(2) pullback only buys **above** the 200-day average. This one only buys **below** it, in a falling market.

The hypothesis was written and fixed before the QQQ price file was opened for this test: `hypothesis-v1.0-dutch.md` (binding; the reference to a private source file is removed, nothing else changed) and `hypothesis-v1.0-english.md` (translation). No changes followed; the decisive noise check passed on the first version.

Three results matter more than any single number:

- With one position at a time, the rule made **213 trades**, not 539. Win rate **63.4%** (95%: 56.7% to 69.6%), mean **+0.587%** per trade (+0.151% to +1.005%), profit factor **1.65** (1.13 to 2.52). The claimed 70% and +1.16% lie outside their intervals.
- It still beat random entry days: **percentile 99.5** against 10,000 control runs (Null A; 50 runs equal or higher).
- Found after the run, not set in advance: the rule gives **539 signal days**. Counting every signal day as its own trade, also when a position is already open, gives 539 trades, 69.9%, +1.139% and a profit factor of 2.46. That is close to every number in the claim. The post does not say how it counted; this is one possible explanation.

## Rule

| | |
|---|---|
| Script | `qqq-rsi2-below-200/qqq_rsi2_below_200.py` in the repository root. Needs numpy |
| Market | QQQ daily bars (open, high, low, close) without dividend adjustment, Yahoo Finance. Sensitivity: dividend-adjusted prices |
| RSI(2) | Wilder RSI with period 2 on the close: seed = simple mean of the first 2 changes, then smoothing 1/2. Sensitivity: Cutler RSI (simple mean over 2 changes) |
| MA200 | Simple mean of the last 200 closes. Sensitivity: EMA 200 |
| Signal, on the close of day t | RSI(2) below 20 **and** close below MA200 (both as a level) |
| Entry | Open of day t+1 |
| Exit | The first close with RSI(2) above 50, counting from the close of the entry day; sell at the next open. No stop, no target, no time limit. Sensitivity: counting only from the day after the entry day |
| Positions | One at a time; a signal during an open trade is dropped |
| Costs | 2 basis points round trip, our fixed assumption (as in our earlier index tests). The source does not state costs. Sensitivity 0, 6 and 10 bp |
| Run | Run 1 of 1, 20 December 2026 (`run01.sh`, committed before the run) |

The prices are not in this repository. Series used: QQQ from Yahoo Finance, 10 March 1999 to 27 November 2026, 6,974 days; SPY from Yahoo Finance, 29 January 1993 to 27 November 2026, 8,516 days. `data_check.py` checks the series without printing prices (`data_check.txt`: no missing values, no duplicate dates, open and close inside the high-low range, gaps only at known market closures in 2001, 2007 and 2012).

## Self-test and noise check first

Self-test (`selftest.txt`, 20 of 20 passed): Wilder RSI(2) on a hand-computed series, RSI 0 and 100, Cutler RSI and its window, SMA200 and EMA200 with warm-up, the signal with both conditions (RSI exactly 20 and a close exactly at the average do not count), the exit day for both readings, RSI exactly 50 does not exit, a trade still open at the end, a signal inside a trade is dropped, returns open to open with costs, the lowest low during a trade, the compounded drawdown, and the control groups on hand cases.

24 fake markets (6,950 days each, random walk with drift 0.04% and volatility 1.8% a day), 2,000 control runs per set, 2 bp costs. Threshold: mean percentile between 35 and 65, at most 2 of 24 above 95 (`noise_24sets.txt`).

| | Mean percentile | Above 95 | |
|---|---|---|---|
| Against Null A (decisive) | 47.5 | 0 of 24 | passed |
| Against Null B (supplementary) | 53.2 | 1 of 24 | passed |
| Against Null C (supplementary) | 31.9 | 0 of 24 | **failed**: not reported in run 1, as fixed in advance |

Null C (random days only inside the below-average periods) was meant to test whether the RSI condition adds anything inside the falling market. On fake markets it ranked the rule too low, so it is left out of the run files.

## Control first (10,000 runs, seed 38)

Null A (decisive): random signal days from all trading days with a 200-day average, as many trades as the rule, one at a time, each with the holding time of a real trade (shuffled). Same ticker, direction, number of trades and time in the market.
Null B (supplementary): a sequential process with the rule's own exit. Every trading day becomes a fake signal with probability p, then the rule's own entry, exit and one-position handling; p is set so the mean number of trades equals the rule's (210.0 per run).

| | Mean net return per trade, 5 / 50 / 95 | Rule's percentile |
|---|---|---|
| The rule | +0.587% | |
| Null A | −0.188% / +0.111% / +0.408% | **99.5** (50 of 10,000 runs equal or higher) |
| Null B | −0.027% / +0.212% / +0.442% | **99.7** (26 of 10,000) |

## Result, QQQ, 10 March 1999 to 27 November 2026 (decisive; first signal possible 21 December 1999)

| | Measured | Claimed |
|---|---|---|
| Trades | 213 | 539, period not stated |
| Win rate | **63.4%** (95% Wilson: 56.7% to 69.6%) | 70% |
| Mean net return per trade | **+0.587%** (95%: +0.151% to +1.005%) | +1.16% |
| Profit factor after costs | **1.65** at 2 bp (95% bootstrap: 1.13 to 2.52); before costs 1.68 | 2.50, costs not stated |
| Worst trade | −19.29% (entry 30 August 2001) | −19.3% |
| Maximum drawdown, compounded, all-in per trade | −32.1% | −27.5% |
| Drawdown at $100,000 per trade | $29,370 | |
| Lowest daily low during a trade | −26.09% below the entry price | |
| Mean duration | 3.18 days; 10.0% of days in the market | |
| Funnel | 6,775 days with an average, 1,815 below it, 539 signal days, 326 dropped during a trade, 213 trades | |
| Buy and hold, same period | +664.7% (price only, open of 21 December 1999 to last close) | |

## Checks set in advance

| Claim | Falsified if | Measured | Verdict |
|---|---|---|---|
| C1 profit factor 2.50 | upper bound of the 95% interval below 2.50 | 1.65 (1.13 to 2.52) | Not falsified, by a margin of 0.02; measured value well below the claim |
| C2 win rate 70% | upper bound of the 95% interval below 70% | 63.4% (56.7% to 69.6%) | **Falsified** |
| C3 average trade +1.16% | upper bound of the 95% interval below +1.16% | +0.587% (+0.151% to +1.005%) | **Falsified** |
| C4 an edge: better entry days than chance | not above percentile 95 of Null A | 99.5 | Not falsified |
| C5 539 trades, worst −19.3%, drawdown −27.5% | descriptive (period of the source unknown) | 213 trades, −19.29%, −32.1% | Worst trade matches; trade count and drawdown do not |

## Periods and sensitivity

| Run | Trades | Win rate | Mean net | PF net | Null A | Null B |
|---|---|---|---|---|---|---|
| P1 1999 to 27 Nov 2026, 2 bp (`run01_P1.txt`) | 213 | 63.4% | +0.587% | 1.65 | 99.5 | 99.7 |
| P2 1999 to 2008 (`run01_P2a_1999-2008.txt`) | 122 | 64.8% | +0.558% | 1.59 | 98.5 | 93.0 |
| P2 2009 to 2019 (`run01_P2b_2009-2019.txt`) | 52, insufficient | 65.4% | +0.982% | 2.70 | 99.9 | 100.0 |
| P2 2020 to 27 Nov 2026 (`run01_P2c_2020-2026.txt`) | 39, insufficient | 56.4% | +0.151% | 1.13 | **44.2** | 34.4 |
| P3 SPY 1993 to 27 Nov 2026, same rules (`run01_P3_SPY.txt`) | 249 | 67.9% | +0.501% | 1.71 | 100.0 | 100.0 |
| P1, 0 bp (`sens_cost_0bp.txt`) | 213 | 63.8% | +0.607% | 1.68 | | |
| P1, 6 bp (`sens_cost_6bp.txt`) | 213 | 62.9% | +0.547% | 1.60 | | |
| P1, 10 bp (`sens_cost_10bp.txt`) | 213 | 62.4% | +0.507% | 1.55 | | |
| P1, Cutler RSI (`sens_K1B_cutler.txt`) | 298 | 65.1% | +0.547% | 1.57 | | |
| P1, EMA 200 (`sens_K2B_ema200.txt`) | 215 | 64.7% | +0.674% | 1.77 | | |
| P1, exit counted from the day after entry (`sens_K3B_first_check_1.txt`) | 206 | 64.1% | +0.614% | 1.64 | | |
| P1, dividend-adjusted (`sens_K7B_adjclose.txt`) | 209 | 63.6% | +0.594% | 1.66 | | |
| P1, no 200-day filter (`sens_no_ma_filter.txt`) | 585 | 64.8% | +0.369% | 1.57 | | |
| P1, classic mirror: close above MA200 (`sens_mirror_above_ma200.txt`) | 400 | 64.8% | +0.295% | 1.57 | | |

No reading with one position at a time reaches 539 trades, a 70% win rate or +1.16% per trade.

## Read this before you draw a conclusion

- **The edge sits in a few bear markets.** Of the 213 trades, 66 fall in 2000 to 2002, 26 in 2008 and 25 in 2022. From 2020 to November 2026 the rule made 39 trades and ranked at percentile 44.2 against Null A, which is no better than chance; 39 trades is too few to conclude anything either way.
- **Counting changes everything.** After the run we noticed that the 539 claimed trades equal our 539 signal days. Counted as separate, overlapping trades they give 539 trades, 69.9%, +1.139%, a profit factor of 2.46 and a worst trade of −19.29% at 2 bp (`after_run01_every_signal_day.txt`). That counts the same price move more than once when signals follow each other. This analysis was not in the hypothesis and does not change any verdict; it is one possible explanation, not a finding about the source.
- **No stop.** One trade was 26.1% below its entry at the lowest daily low before it closed. The worst closed trade lost 19.3%. Compounded, all-in per trade, the deepest fall was 32.1%.
- **Not independent.** This is the sixth long-only mean-reversion rule on a US index in this project. All ranked high against random entry days. Trades within the same bear market are not independent, so the per-trade intervals are too narrow.
- **Same history.** The QQQ file was already used for two earlier tests (other rules). This rule was not run on it before the hypothesis was fixed.

## What this does and does not say

- It measures one reading of the published rule on one data source, with our cost assumption.
- "Not falsified" means the measurement did not contradict the claim. It does not mean the rule works going forward.

## Overnight financing (added 24 December 2026, supplementary)

This test did not include overnight financing. If you hold the position through a leveraged product such as a CFD, your broker charges you for every night. On average this rule holds for 4.6 nights per trade.

I recalculated the RSI(2) rule on QQQ below its 200-day average with the US interest rate of each month (Fed funds) plus a broker margin. The average trade goes from +0.587% to +0.526% with a margin of 2.5% a year, and to +0.486% with 5.7%. The average reaches zero at a financing rate of about 47% a year.

The margins are my assumption, and dividends are not included. The trades and the original result have not changed.

Calculation: `financing/financing.py`, output in `financing/output.txt`.

This is a measurement of one rule in one period, not a recommendation. Test it yourself and make your own judgment and decision.
