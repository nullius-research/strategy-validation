# Cutler RSI(3) below 10 on QQQ: results

A strategy research website published this rule in a newsletter post (12 November 2026), next to the RSI(3) + EMA + rolling VWAP rule we tested earlier (`results/qqq-rsi3-vwap`). The post: "Calculate the three-day Cutler RSI on daily closes. When it falls below 10, buy QQQ at the next session's open. After entry, watch for the first daily close above the previous session's close. Sell at the following open." It reports "454 trades and a 2.1 profit factor after 0.06% round-trip commissions". The period is not stated.

The hypothesis was written and fixed before the QQQ price file was opened for this test: `hypothesis-v1.0-dutch.md` (binding; the reference to a private source file is removed, nothing else changed) and `hypothesis-v1.0-english.md` (translation). No changes followed; the noise check passed on the first version.

Two results matter more than any single number:

- The rule beat **every one** of 10,000 control runs with random entry days and the same exit (Null A, percentile 100.0).
- Its profit factor after costs, **1.85**, is lower than the claimed 2.1, but the claim lies inside the 95% interval (1.45 to 2.40). We count **573** trades over the whole QQQ history, not 454.

## Rule

| | |
|---|---|
| Script | `cutler-rsi3-qqq/cutler_rsi3_qqq.py` in the repository root. Needs numpy |
| Market | QQQ daily bars (open, high, low, close) without dividend adjustment, Yahoo Finance. Sensitivity: dividend-adjusted prices |
| Cutler RSI(3) | Simple mean of the gains and of the losses over the last 3 close-to-close changes; RSI = 100 − 100 / (1 + mean gain / mean loss); mean loss 0 gives 100 |
| Signal, on the close of day t | RSI(3) below 10 (a level). Sensitivity: a cross from 10 or higher to below 10 ("falls below") |
| Entry | Open of day t+1 |
| Exit | The first close above the previous close, counting from the close of the entry day ("After entry"); sell at the next open. No stop, no target, no time limit. Sensitivity: counting only from the day after the entry day |
| Positions | One at a time; a signal during an open trade is dropped; a signal on the day of the exit signal counts (re-entry at the same open, costs twice) |
| Costs | 2 basis points round trip, our fixed assumption (as in our earlier index tests). The source uses 0.06% (6 bp): reported next to it, and as sensitivity 0, 6 and 10 bp |
| Run | Run 1 of 1, 3 December 2026 |

The prices are not in this repository. Series used: QQQ from Yahoo Finance, 10 March 1999 to 27 November 2026, 6,974 days; SPY from Yahoo Finance, 29 January 1993 to 27 November 2026, 8,516 days. `data_check.py` checks the series without printing prices (`data_check.txt`: no missing values, no duplicate dates, open and close inside the high-low range, gaps only at known market closures in 2001, 2007 and 2012).

## Self-test and noise check first

Self-test (`selftest.txt`, 17 of 17 passed): Cutler RSI on hand-computed series (50, 0, 100, a mixed case, the 3-day window), signal as level and as cross, the exit day for both readings, an equal close does not exit, a trade still open at the end, a signal inside a trade is dropped and a signal on the exit-signal day counts, returns open to open with costs, the lowest low during a trade, and both control groups on hand cases.

24 fake markets (6,950 days each, random walk with drift 0.04% and volatility 1.8% a day), 2,000 control runs per set, 2 bp costs. Threshold: mean percentile between 35 and 65, at most 2 of 24 above 95 (`noise_24sets.txt`).

| | Mean percentile | Above 95 | |
|---|---|---|---|
| Against Null A (decisive) | 52.8 | 1 of 24 | passed |
| Against Null B (supplementary) | 51.7 | 1 of 24 | passed |

## Control first (10,000 runs, seed 38)

Null A (decisive): a sequential process like the rule itself. Every trading day becomes a fake signal with probability p, then the rule's own entry, exit and one-position handling; p is set so the mean number of trades equals the rule's (573.2 per run).
Null B (supplementary): random signal days, as many trades as the rule, one at a time, each with the duration of a real trade (shuffled).

| | Mean net return per trade, 5 / 50 / 95 | Rule's percentile |
|---|---|---|
| The rule | +0.471% | |
| Null A | +0.020% / +0.150% / +0.275% | **100.0** (0 of 10,000 runs equal or higher) |
| Null B | −0.075% / +0.067% / +0.203% | **100.0** |

## Result, QQQ, 10 March 1999 to 27 November 2026 (decisive)

| | Measured | Claimed |
|---|---|---|
| Trades | 573 (569 up to 30 September 2026) | 454, period not stated |
| Profit factor after costs | **1.85** at 2 bp (95% bootstrap: 1.45 to 2.40); 1.76 at 6 bp (1.38 to 2.27); before costs 1.90 | 2.1 after 0.06% |
| Win rate | 64.2% (95% Wilson: 60.2% to 68.0%) | not stated |
| Mean net return per trade | +0.471% (95%: +0.289% to +0.660%) | |
| Drawdown at $100,000 per trade | $22,042 | |
| Worst trade | −9.20% (entry 19 December 2000) | |
| Lowest daily low during a trade | −19.73% below the entry price | |
| Mean duration | 1.76 days; 14.5% of days in the market | |
| Funnel | 6,971 days, 975 with RSI(3) < 10, 402 dropped during a trade, 573 trades | |
| Buy and hold, same period | +1,173.3% (price only, first open to last close) | |

## Checks set in advance

| Claim | Falsified if | Measured | Verdict |
|---|---|---|---|
| C1 profit factor 2.1 after costs | upper bound of the 95% interval below 2.1 | 1.85 (1.45 to 2.40) | Not falsified; measured value below the claim |
| C2 454 trades | descriptive (period of the source unknown) | 569 up to September 2026 | 25% more trades |
| C3 better entry days than chance | not above percentile 95 of Null A | 100.0 | Not falsified |

## Periods and sensitivity

| Run | Trades | Win rate | Mean net | PF net | Null A | Null B |
|---|---|---|---|---|---|---|
| P1 1999 to 27 Nov 2026, 2 bp (`run01_P1.txt`) | 573 | 64.2% | +0.471% | 1.85 | 100.0 | 100.0 |
| P0 to 30 Sep 2026, 6 bp as the source (`run01_P0_6bp.txt`) | 569 | 63.3% | +0.436% | 1.77 | 100.0 | 100.0 |
| P0 to 30 Sep 2026, 0 bp (`run01_P0_gross.txt`) | 569 | 64.7% | +0.496% | 1.91 | 100.0 | 100.0 |
| P2 1999 to 2008 (`run01_P2a_1999-2008.txt`) | 222 | 64.4% | +0.682% | 2.00 | 99.9 | 100.0 |
| P2 2009 to 2019 (`run01_P2b_2009-2019.txt`) | 203 | 64.5% | +0.268% | 1.55 | **93.4** | 93.8 |
| P2 2020 to 27 Nov 2026 (`run01_P2c_2020-2026.txt`) | 148 | 63.5% | +0.432% | 1.94 | 95.9 | 98.7 |
| P3 SPY 1993 to 27 Nov 2026, same rules (`run01_P3_spy.txt`) | 701 | 63.3% | +0.239% | 1.58 | 99.8 | 100.0 |
| P1, 0 bp (`sens_P1_cost0.txt`) | 573 | 64.6% | +0.491% | 1.90 | 100.0 | 100.0 |
| P1, 6 bp (`sens_P1_cost6.txt`) | 573 | 63.2% | +0.431% | 1.76 | 100.0 | 100.0 |
| P1, 10 bp (`sens_P1_cost10.txt`) | 573 | 61.4% | +0.391% | 1.67 | 100.0 | 100.0 |
| P1, signal as a cross (`sens_P1_K1B_cross.txt`) | 515 | 64.5% | +0.463% | 1.82 | 100.0 | 100.0 |
| P1, exit counted from the day after entry (`sens_P1_K2B_firstcheck1.txt`) | 511 | 61.4% | +0.494% | 1.66 | 99.8 | 100.0 |
| P1, dividend-adjusted (`sens_P1_adjclose.txt`) | 573 | 64.2% | +0.469% | 1.85 | 100.0 | 100.0 |

No variant brings the profit factor to 2.1. None of the reported readings gives 454 trades; the closest is the exit counted from the day after entry (511).

## Read this before you draw a conclusion

- **2009 to 2019 did not beat chance.** In that 11-year stretch the rule ranked at percentile 93.4 against Null A, below the 95 threshold. The other two parts (1999-2008 and 2020-2026) were above it. The full-period result leans on the years 1999 to 2008, when QQQ itself fell 41.8% and the rule averaged +0.682% per trade.
- **We count more trades than the source.** 569 up to September 2026 against 454. Our reading of the rule may differ from the source's code, or the source used a shorter period; the post does not say. We did not adjust anything to match.
- **No stop.** One trade was 19.7% below its entry at the lowest daily low before it closed. The worst closed trade lost 9.2%.
- **Same history.** If the source used the full QQQ history, as for the other rule in the same post, there is no period it could not see apart from October and November 2026.
- **Not independent.** This is the fifth long-only mean-reversion rule on a US index in this project (after Buy the Dip, RSI(2) pullback, Triple RSI and RSI(3) + EMA + rolling VWAP). All ranked high against random entry days. The QQQ file was already used for the earlier RSI(3) test; this rule was not run on it before the hypothesis was fixed.
- Descriptive, computed from `trades_P1.csv` after the run: compounding every trade gives +1,168% over the period, against +1,173% for buy and hold, with 14.5% of days in the market. This is not a check from the hypothesis.

## What this does and does not say

- It measures one reading of the published rule on one data source, with our cost assumption.
- "Not falsified" means the measurement did not contradict the claim. It does not mean the rule works going forward.

## Overnight financing (added 24 December 2026, supplementary)

This test did not include overnight financing. If you hold the position through a leveraged product such as a CFD, your broker charges you for every night. On average this rule holds for 2.5 nights per trade.

I recalculated the Cutler RSI(3) rule on QQQ with the US interest rate of each month (Fed funds) plus a broker margin. The average trade goes from +0.471% to +0.438% with a margin of 2.5% a year, and to +0.416% with 5.7%. The average reaches zero at a financing rate of about 69% a year.

The margins are my assumption, and dividends are not included. The trades and the original result have not changed.

Calculation: `financing/financing.py`, output in `financing/output.txt`.

This is a measurement of one rule in one period, not a recommendation. Test it yourself and make your own judgment and decision.
