# RSI(2) above 90, short a China large-cap ETF from the close to the next open: results

A quantitative research account posted a carousel on Instagram (22 December 2026) with three overnight rules. One of them: "Short when RSI(2) exceeds 90 and cover at the next open", on FXI (a China large-cap ETF). The claimed backtest: **765 trades, profit factor 1.2, ending equity 177,139**, from about 100,000 in 2005 to 2026. Costs, position size and exact dates were not stated.

The hypothesis was written and fixed before the price file was opened for this test: `hypothesis-v1.0-dutch.md`, `hypothesis-v1.1-dutch.md` (binding) and `hypothesis-v1.1-english.md` (translation). In the public copies the first name of the researcher is replaced by "Nullius" and a reference to a private source file is removed; nothing else changed. Version 1.1 was made after the noise check, before the real data (see below).

Three results matter more than any single number:

- Without costs our numbers match the claim closely: **753 trades, profit factor 1.21, ending equity 180,330**, against 765, 1.2 and 177,139.
- After 4 basis points of costs per trade: **+0.047% per trade** (95%: −0.046% to +0.137%) and **profit factor 1.11** (0.90 to 1.36). Under our pre-set precision rule both get **no verdict**: insufficient precision.
- Against shorting random nights the rule ranks at **percentile 96.9** (10,000 control runs; bar 95): **better than chance: not falsified**. Against shorting after any up day (supplementary) it ranks at **percentile 85.1**.

## Rule

| | |
|---|---|
| Script | `fxi-overnight-short/fxi_overnight.py` in the repository root. Needs numpy (pandas only for `independent_check`) |
| Market | FXI daily bars from Yahoo Finance, 8 Oct 2004 to 24 Dec 2026: open, high, low, close adjusted for the 3:1 split of 24 Jul 2008, not for dividends; 41 dividends (split-adjusted) |
| Signal | RSI(2), Wilder method, on closes, strictly above 90. First 250 trading days are warm-up |
| Trade | Short at the close of the signal day, cover at the open of the next trading day. No stop, no target, every signal day is a trade |
| Dividends | If the next day is an ex-dividend date, the short pays the dividend: gross = (close − next open − dividend) / close |
| Costs | 4 basis points per round trip (spread, slippage and borrowing). Sensitivity 0, 2, 8 and 12 bp |
| Run | Run 1 of 1, 24 December 2026 |

The prices are not in this repository. They can be downloaded from Yahoo Finance (symbol FXI, daily, with dividends); the script reads a CSV with the columns `date,open,high,low,close,dividend`. `data_check.txt` gives the number of days per year, days with the open equal to the previous close (1.61%), and 0 opens outside the day's range. Our file: SHA-256 `730c06c8...` (5,589 days).

## Self-test and noise check first

Self-test (`selftest.txt`, 16 of 16 passed): Wilder and Cutler RSI against hand-computed values, signal strictly above 90, short return, costs, dividend on the ex-date, last day without a next open, warm-up, profit factor, percentile, Null B pool.

Fake markets: daily bars split into a night and a day part with independent random steps, no drift, 30% of the variance at night, 5,400 days each, 2,000 control runs per set.

| | Mean percentile | Above 95 | |
|---|---|---|---|
| Version 1.0, 24 sets: Null A | 60.9 | 4 of 24 | **failed** (limit 2 of 24) (`noise_v1.0.txt`) |
| Version 1.0, 24 sets: Null B, same calendar month | 92.7 | 19 of 24 | **failed**: replaced in version 1.1 |
| Diagnosis, 200 sets, other seed (`noise_diagnosis_v1.0.txt`) | Null A 52.6, month 93.7, RSI above 50: 51.7 | 7.0%, 68.0%, 6.5% | |
| Version 1.1, 200 sets: Null A (decisive) | 50.0 | 5.5% | passed (`noise_v1.1.txt`) |
| Version 1.1, 200 sets: Null B, RSI(2) above 50 | 50.3 | 2.0% | passed |

Why the month group failed: months with many signals are months in which the price rose, partly overnight, so random shorts from those months lose by construction. Null A was clean over 200 markets; with 24 sets a clean script still fails the "at most 2 of 24" rule in about 12% of cases. Version 1.1 uses 200 sets with the same proportion (at most 8% above 95).

## Control first (10,000 runs)

Null A (seed 44): 753 random nights from the period, without replacement, short at the close, cover at the next open, same dividend rule and costs. Null B (seed 45, supplementary): the same, only from nights after a close with RSI(2) above 50.

| 5 Oct 2005 to 23 Dec 2026 (signal days) | Mean net return per trade | |
|---|---|---|
| The rule | **+0.0466%** | |
| Null A, random nights | mean −0.0536%, percentile 95 at +0.0353% | rule at **percentile 96.9** (311 runs as good or better) |
| Null B, nights after an up day | mean −0.0019%, percentile 95 at +0.0743% | rule at **percentile 85.1** (1,489 runs as good or better) |

## Result (decisive)

| | Measured (after costs) | Claimed | Verdict |
|---|---|---|---|
| Trades | 753 | 765 | replication |
| Win rate | 49.93% (95% Wilson: 46.37% to 53.50%) | not stated | descriptive |
| C1 mean net return per trade | **+0.0466%** (95% bootstrap: −0.0463% to +0.1371%) | about 0.075% implied | **insufficient precision** (0.183 pp wide, limit 0.15) |
| C2 profit factor | **1.108** (0.902 to 1.355) | 1.2 | **insufficient precision** (0.453 wide, limit 0.40) |
| C3 better than random nights | percentile 96.9 | | **not falsified** (bar 95) |
| Ending equity (100,000, full size, compounded) | 133,452, deepest drawdown −17.7% | 177,139 | descriptive |

## Supplementary (never decisive)

| | Trades | Mean per trade | PF | Percentile Null A |
|---|---|---|---|---|
| 0 bp | 753 | +0.0866% | 1.211 | 96.9 |
| 2 bp | 753 | +0.0666% | 1.159 | 96.9 |
| 4 bp (decisive) | 753 | +0.0466% | 1.108 | 96.9 |
| 8 bp | 753 | +0.0066% | 1.015 | 96.9 |
| 12 bp | 753 | −0.0334% | 0.929 | 96.9 |
| Cutler RSI(2) instead of Wilder | 1,511 | −0.0114% | 0.977 | 89.3 (Null B 64.0) |

- 6 trades fell on the night before an ex-dividend date; together they paid 5.9 percentage points of dividend.
- 10 of 22 calendar years had a negative mean. First and second half of the trades: PF 1.104 and 1.113.
- Independent check (`independent_check.txt`): a separate implementation with pandas gives the same 753 signal days; 5 random trades equal to 6 decimals.

## Note: overnight financing (added after run 1, 26 December 2026)

Since 24 December 2026 our hypothesis template counts the cost of holding a position overnight in every test that holds positions overnight (calendar nights x yearly rate / 365; decisive Fed funds + 2.5%, sensitivity + 5.7%). This test's hypothesis was fixed without that rule. Recalculated afterwards (`fxi-overnight-short/after_run01_financing.py`, output `after_run01_financing.txt`), with the same random nights for Null A (seed 44), 1.47 calendar nights per trade:

| Reading for a short | Mean per trade | PF | Percentile Null A |
|---|---|---|---|
| None (run 1) | +0.0466% | 1.108 | 96.9 |
| Short pays margin − Fed funds, margin 2.5% (usual CFD convention) | +0.0443% | 1.103 | 96.9 |
| Same, margin 5.7% | +0.0315% | 1.072 | 96.9 |
| Short pays Fed funds + 2.5% (strictest reading of the template) | +0.0287% | 1.065 | 96.8 |
| Same, + 5.7% | +0.0158% | 1.035 | 96.7 |

No verdict changes: the intervals stay too wide for C1 and C2, and C3 stays above percentile 95.

## Files

| File | What |
|---|---|
| `hypothesis-v1.0-dutch.md`, `hypothesis-v1.1-dutch.md`, `hypothesis-v1.1-english.md` | Hypothesis, fixed before the data |
| `selftest.txt`, `noise_v1.0.txt`, `noise_diagnosis_v1.0.txt`, `noise_v1.1.txt` | Self-test and noise checks |
| `data_check.txt` | Data check on prices only |
| `run01.txt`, `trades_run01.csv` | Run 1: all numbers and every trade (signal date, close, exit date, open, dividend, gross and net return) |
| `independent_check.txt` | Separate implementation, same trades |
| `after_run01_financing.txt` | Overnight financing, added after run 1 (see the note) |

Reproduce: `python fxi_overnight.py selftest`, `python fxi_overnight.py noise`, `python fxi_overnight.py datacheck FXI.csv`, `python fxi_overnight.py run FXI.csv out`.

This is a measurement of one rule in one period, not a recommendation. Test it yourself and make your own judgment and decision. Research only. Not financial advice.
