# RSI with a KDE filter on BTC, gold, S&P 500 and EUR/GBP (30 minutes): results

A trading video compared a classic RSI strategy with the same RSI filtered by a free open-source indicator that scores every bar with a kernel density estimate (KDE) of the RSI values at past pivots. Its claim, on five markets on 30-minute charts from December 2024: the classic RSI lost money (1,234 trades, 48.78% win rate, -26.85%), while only taking signals with "KDE above 50%" gave 280 trades, 55.71% win rate, profit factor 1.72 and +96.35% on $100,000 ("every asset that was losing money with a classic RSI turned profitable with a filter applied").

The question tested here: **does the filter pick better RSI signals than the same number of RSI signals picked at random?**

The hypothesis was written and fixed before any real data was opened: `hypothesis-v1.0-dutch.md` (binding), with an English translation.

## Rule

| | |
|---|---|
| Script | `rsi-kde-filter/` in the repository root: `rsi_kde.py` (RSI, ATR, pivots, KDE, signals, paths, controls), `selftest.py`, `noise_check.py`, `datacheck.py`, `run01.py`, `dump_trades.py`, `data_load.py`. Needs numpy, pandas and numba |
| Markets and data | BTCUSDT 30-minute bars (Binance), from January 2019. Gold (XAUUSD) M30, from May 2017. S&P 500 CFD (US500) built from 1-minute bars, regular session 9:30 to 16:00 New York only, from April 2017. EUR/GBP M30, from January 1999. CFD data from one broker, MT5 export. End: last closed bar before the run (27 to 28 November 2026; EUR/GBP 4 December 2026) |
| Not tested | Netflix, the fifth market of the claim: the only export available had about one year of bars and was a 24/5 CFD, not the exchange-traded stock. One year is less than the KDE warm-up |
| RSI and ATR | RSI(14) and ATR(14) on the close, Wilder smoothing |
| KDE | Pivot highs and lows with 21 bars on each side; a pivot enters the list 21 bars later, with the RSI of the pivot bar, at most 300 per side. Gaussian kernel (bandwidth setting 2.71828), 100 steps, 200 density points. Bullish value: the density summed from the current RSI upward over the low-pivot RSIs; bearish: from the bottom up to the current RSI over the high-pivot RSIs. Computed on every bar (the indicator itself only computes on the last 5,000 bars of a chart). Signals only after 300 pivots per side (warm-up) |
| Classic signal (K1-A) | Long when RSI crosses back above 30, short when it crosses back below 70 |
| Filter (K2-A) | Only signals with a KDE value above 0.50 in the trade's direction on the signal bar |
| Entry | Open of the next bar |
| Exit (K3-A) | Stop at 2x ATR. After each closed bar the stop trails at 2x ATR from the best close since entry, only in the favourable direction. A bar that opens beyond the stop exits at its open. 1R = the initial stop distance |
| Position | One per market at a time. A signal during an open trade lapses |
| Costs | Gold 0.40 USD per ounce, BTC 0.12%, EUR/GBP 1.2 pip, US500 spread from the data plus 0.25 point slippage per side (all per round trip). Sensitivity 0x and 2x. No swap or funding |
| Decisive period | P1: the whole available history per market, all four markets together |
| Supplement | P0: the claim's period, 19 December 2024 to 22 July 2026. Per market. Long and short. K3-B (trail starts only after a 2x ATR move). Classic RSI without filter |
| Run | Run 1 of 1 |

The prices are not in this repository (broker data). Put the four files in a folder and set `DATA_DIR`; any MT5 M30 or M1 export in the same format works.

## Self-test and noise check first

Self-test (`selftest.txt`, all passed): RSI(2) on a hand-made series gives 100, 50, 25, 75; RSI(14), ATR(14) and the KDE equal a second, separate implementation; cutting the series at four points leaves every RSI, ATR, KDE value and signal before the cut unchanged (no future bars); a pivot on bar 50 is counted on bar 71; hand-made paths for the trailing stop, a gap through the stop, a stop inside a bar, the K3-B activation and a short as mirror of a long.

24 fake markets (60,000 bars of 30 minutes, random walk, 60 steps per bar, no effect), 2,000 control runs per set. Threshold: mean percentile between 35 and 65, at most 3 of 24 above 95. Result (`noise_24sets_v1.0.txt`): Null B 45.2 (0 of 24 above 95), Null A 41.9 (1 of 24): **passed**. On noise the filter let 77% of the signals through; on the real data 10 to 21%.

## Data check

`datacheck.txt` (metadata only, before the run): no duplicate times, no impossible bars; BTC complete; gold has real 30-minute data from spring 2017; US500 has 13 regular-session bars a day from April 2017, some minutes missing inside bars in 2017 and early 2018, and an empty spread column before 2019 (so only slippage as cost there); EUR/GBP complete from 1999.

## Control first (10,000 runs, seed 41)

Null B (decisive for C1): per market, every classic RSI signal becomes a signal with probability p, chosen so the average number of trades equals the filter's; then exactly the same entry, stop, trail, costs and one position at a time. This asks whether the filter picks better signals than the same number of random ones.
Null A (supplementary): every bar is a signal with probability p, coin flip for the direction, same exits.

| P1, all four markets | Mean net R per trade |
|---|---|
| Null B, median / 5% / 95% | -0.138 / -0.173 / -0.103 |
| Null A, median / 5% / 95% | -0.125 / -0.164 / -0.083 |
| **The filter** | **-0.193** |
| Filter's percentile against Null B | **0.5** (9,954 of 10,000 random picks did as well or better) |
| Against Null A | 0.2 |

## Result P1 (decisive)

| | Measured | Claimed |
|---|---|---|
| Trades | 2,212 | 280 |
| Win rate | **28.30%** (95%: 26.5 to 30.2) | 55.71% |
| Mean net per trade | **-0.193 R** (-0.236 to -0.147) | positive |
| Profit factor | **0.61** (0.53 to 0.69) | 1.72 |
| Longest losing streak | 22 | |

| Market | Classic signals | Through the filter | Trades | Net R per trade (95%) | Percentile Null B |
|---|---|---|---|---|---|
| BTCUSDT (2020 to 2026 after warm-up) | 3,280 | 562 (17.1%) | 483 | -0.300 (-0.382 to -0.214) | 0.1 |
| Gold (Dec 2018 to 2026) | 2,892 | 284 (9.8%) | 251 | -0.042 (-0.195 to +0.118) | 80.7 |
| US500 (May 2023 to 2026) | 395 | 56 (14.2%) | 49, insufficient | +0.275 (-0.125 to +0.731) | 95.4 |
| EUR/GBP (Oct 2000 to 2026) | 8,461 | 1,778 (21.0%) | 1,429 | -0.199 (-0.251 to -0.145) | 1.0 |

Long -0.239 R (1,056 trades), short -0.150 R (1,156). Classic RSI without the filter: 11,145 trades, 31.34%, -0.137 R, PF 0.72.

## The claim's period and the claim's money

P0, 19 December 2024 to 22 July 2026, same four markets: the filter 522 trades, 27.39% win rate, -0.253 R, PF 0.50; the classic RSI 1,557 trades, 31.41%, PF 0.67.

In the claim's own terms (a $100,000 account, 2% risk = $2,000 per trade, no compounding), the claim's four tested markets add up to +55.00% = **+$55,000** (BTC 8.23, EUR/GBP 11.82, gold 13.66, S&P 500 21.29; the +96.35% total includes Netflix with 41.35). Measured on the same four markets from 19 December 2024, a $100,000 test account reaches **$0 on 14 October 2025, after 208 trades**. A test account stops at $0. Not real money.

## Sensitivity (not decisive)

Costs 0x: -0.106 R, PF 0.75. Costs 2x: -0.279 R. K3-B (trail starts after a 2x ATR move): 2,141 trades, 39.33% win rate, -0.208 R, PF 0.66. Without the 5 best days: -462.1 R in total, PF 0.57.

## Verdict, by the criteria set in advance

| Claim | Result |
|---|---|
| C1 The filter picks better signals | **Falsified**: percentile 0.5 against the same number of random RSI signals |
| C2 Profitable after costs | **Falsified**: upper bound -0.147 R |
| C3 Win rate 55.71% | **Falsified**: upper bound 30.2% |
| C4 Profit factor 1.72 | **Falsified**: upper bound 0.69 |
| C5 Better than chance (supplementary) | Falsified: percentile 0.2 |
| C6 Classic RSI loses; filter makes losing markets profitable (descriptive) | Classic RSI loses here too. No market became demonstrably profitable with the filter; US500 positive on 49 trades, insufficient |

Possible reasons for the difference with the claim (not tested): a different working of the source's trailing exit (K3-B alone raises the win rate to 39%), other price feeds, a KDE built only on the last 5,000 bars of a chart, and a short period of about 1.6 years.

Five random trades were recomputed independently (path in plain Python, signal and filter read again from the series): 5 of 5 equal (`check5_trades.txt`).

## Files

`run01.txt` (output of the one run), `trades_P1.csv` (every trade of the filter and of the classic RSI in P1, with entry, exit, direction, prices, risk, net R and KDE value), `selftest.txt`, `noise_24sets_v1.0.txt`, `datacheck.txt`, `check5_trades.txt`, the hypothesis in Dutch and English.

Licence: the code is an independent Python implementation, under this repository's MIT licence, of a published open-source indicator algorithm. No source code was copied.

This is a measurement of one rule in one period, not a recommendation. Test it yourself and make your own judgment and decision. Research only. Not financial advice. Text written with AI assistance and checked against the measurement.
