# Hypothesis: RSI with a KDE filter on five markets, 30 minutes (test X), v1.0

English translation. The Dutch file `hypothesis-v1.0-dutch.md` is binding; it was written and fixed (SHA-256 fee4c8d3...) on 6 December 2026, before any price data for this test was opened. The published Dutch file differs from the internal one only in removed references to private files.

Source: a video by a trading channel about a free RSI indicator with a KDE filter, and the open source code of that indicator. Choices K1 to K5: all A.

Legend: [verified] = checked or computed myself · [assumption] = not checked myself, or a choice in the measurement.

Rule of play: everything below is fixed before the first run. After the run nothing changes. If a choice turns out to be untenable, a new version with a new date follows, and this result stays.

## 0. Not blind

1. [verified] The gold, US500 and BTC files were used in earlier tests in this repository. I know the rough course of those markets. I never computed an RSI with KDE on this data.
2. [verified] Short-term mean reversion on US indices on daily bars passed our test five times (Buy the Dip, RSI(2) pullback, Triple RSI, RSI(3) with filters, Cutler RSI(3)). This is 30 minutes, long and short, five markets, with a stop: a different rule. I still expect beforehand that longs on the S&P 500 do better than shorts [assumption].
3. [verified] I know the claim and the per-market tables before our measurement.
4. [verified, code] The indicator uses no future bars in its signal. It does compute only on the last 5,000 bars of the chart; we compute it on the whole series (see 3.3).

## 1. What the source promises

[verified, transcript and tables] Classic RSI against the same RSI with a KDE filter above 50%, five markets (BTCUSD, EURGBP, gold, S&P 500, Netflix), 30 minutes, stop 2x ATR, trailing exit 2x ATR, 2% risk per trade, first trades in December 2024.

| | Classic RSI | KDE above 50% |
|---|---|---|
| Trades | 1,234 | 280 |
| Win rate | 48.78% | 55.71% |
| Net | -26.85% | +96.35% |
| Profit factor | 0.96 | 1.72 |
| Max drawdown | -83.37% | -11.37% |

Key sentence: "Every asset that was losing money with a classic RSI turned profitable with a filter applied." The source's own caveat: "one time frame, one threshold, and one selection of assets".

| # | Claim | Testable as |
|---|---|---|
| C1 | The KDE filter makes the RSI signals better | Mean net R per trade of the filter against the same number of randomly chosen RSI signals (Null B, decisive) |
| C2 | With the filter the strategy is profitable after costs | Mean net R per trade, 95% interval; falsified if the upper bound is below 0 |
| C3 | Win rate 55.71% with the filter | Win rate with 95% interval; falsified if the upper bound is below 55.71% |
| C4 | Profit factor 1.72 with the filter | PF with 95% interval (bootstrap per trade); falsified if the upper bound is below 1.72 |
| C5 | The filtered strategy picks better moments than chance | Mean net R against Null A (random bar, coin flip for direction, same stop and exit), supplementary |
| C6 | Classic RSI loses; every losing market becomes profitable with the filter | Descriptive, per market |

## 2. Weak spots, named beforehand

1. [verified] The claim covers about 1.6 years with 32 to 70 filtered trades per market, below our limit of 100 per subgroup. A longer period decides (K4).
2. [verified, code] The KDE percentage is a sum of densities, not divided by the total. Whether "50%" means the same everywhere depends on the spread of the pivot RSIs [assumption]. We take the code's computation literally; the self-test checks the range.
3. [assumption] Any filter that drops signals also changes the number of trades, time in the market and the cost share. A comparison with the classic RSI says nothing about the filter itself; only the comparison with the same number of randomly dropped signals (Null B) does.
4. [verified] The source does not state the exact classic RSI entry or how the trailing exit works (K1, K3).
5. [assumption] Our data comes from a CFD broker (gold, S&P 500, EURGBP) and Binance (BTC). The source used other feeds.
6. [verified] We had no 30-minute EURGBP data and no Netflix data at the time of writing (K4).
7. [assumption] Netflix is a single stock with earnings gaps; a 2x ATR stop can be gapped through. The bar-by-bar path handles that.

## 3. Mechanical translation

**3.1 Bars.** 30 minutes. US500 and Netflix: regular session only (9:30 to 16:00 New York), because the source used the index and the stock [assumption]. Gold, EURGBP, BTC: all bars. US500 bars built from minute data.

**3.2 RSI.** RSI(14) on the close, Wilder method as in the indicator [verified, code: default length 14].

**3.3 KDE, following the published code** [verified, code]: pivot high and low with length 21 on both sides; a pivot is known on bar t when bar t-21 was the pivot, and then the RSI of bar t-21 enters the list, at most 300 per side (oldest out). KDE after each new pivot: Gaussian kernel with 1/2.71828 in the kernel, 100 steps, 200 density points from the list minimum. Bullish value on bar t: the density summed from the point nearest RSI(t) to the end (low pivots); bearish: from the start to that point (high pivots). Unlike the chart, we compute on every bar, not only the last 5,000. The first 300 pivots per side are warm-up; signals only after that [assumption].

**3.6 Entry.** At the open of the bar after the signal bar.

**3.7 Stop and exit.** 1R = the initial stop distance. Path bar by bar; a bar that opens beyond the stop exits at that open.

**3.8 One position per market at a time.** A signal during an open trade lapses. An opposite signal does not close the trade [assumption].

**3.9 Result in R**, net, per trade. The equity curve with 2% risk without compounding is supplementary.

### Choices (K1 to K5), decided 6 December 2026: all A

| Choice | A (chosen) | B (not chosen; K3-B as sensitivity) |
|---|---|---|
| K1 · Classic RSI signal | Long when RSI(14) crosses back above 30, short when it crosses back below 70 (the platform's built-in RSI strategy; the table says "Default") [assumption] | Long when RSI falls below 30, short when it rises above 70 |
| K2 · Filter | An RSI signal from K1 counts only if on the signal bar the KDE value in the trade's direction is above 0.50 ("same setup, only taking trades with KDE above 50%") | Entry on the indicator's own "possible pivot" label when its percentage is above 50% |
| K3 · Exit | Stop at 2x ATR(14) from entry; then the stop trails at 2x ATR(14) from the best close since entry, only in the favourable direction, updated after each closed bar | Stop at 2x ATR; the trail starts only after a 2x ATR move in favour, then at 2x ATR distance |
| K4 · Period and markets | Decisive: as much history as our data allows. BTC January 2019, gold May 2017, US500 2017, EURGBP and Netflix only with an MT5 export. End: last closed bar before the run. The claim period (December 2024 to July 2026) separately as a reproduction | Decisive only the claim period |
| K5 · Control | Null B decisive for C1: per market the same number of randomly chosen classic RSI signals as the filter kept, same entry, stop and exit, one position at a time, as a sequential process. Null A supplementary for C5 | Null A decisive |

## 4. The three fixed rules

**Costs**, per round trip, converted to R per trade; sensitivity 0x and 2x; swap and funding not included [assumption]:

| Market | Cost per round trip | Origin |
|---|---|---|
| Gold | 0.40 USD per ounce | earlier gold tests |
| BTCUSDT | 0.12% (0.05% taker fee plus 0.01% slippage, per side) | earlier BTC tests |
| US500 | Spread from the data on entry and exit bar plus 0.25 point slippage per side | earlier S&P 500 tests |
| EURGBP | 1.2 pip | fixed FX value |
| Netflix | Spread from the export plus 0.01 USD slippage per side | new [assumption] |

**Path.** Bar by bar on 30 minutes; when in doubt within a bar, the stop first.

**Control.** Look at Null B first, then the rule. 10,000 runs, fixed seed.

## 5. Periods

| Period | What | Decisive |
|---|---|---|
| P1 | Whole available history per market up to the last closed bar before the run | Yes, all markets together for C1 to C5 |
| P0 | 19 Dec 2024 to 22 Jul 2026, same markets | No, reproduction of the claim |
| Per market, long and short | P1 | No, descriptive; below 100 trades "insufficient" |

## 6. When the idea is dead (beforehand)

C1 falsified if the filter stays below percentile 95 against Null B. C2 falsified if the upper bound of net R per trade is below 0. C3 and C4 falsified if the upper bound is below 55.71% or 1.72. C5 supplementary, same 95 threshold. After the run: no other thresholds, RSI lengths, pivot lengths, stops or markets as a rescue. Fewer than 100 filtered trades in P1: "insufficient trades".

## 7. Reported regardless of the outcome

Counts per step, per market and together: trades, win rate (95%), net R (95%), PF (95%), longest losing streak, largest drawdown in R, percentiles against Null B and Null A, long and short, P0 next to the claim table, K3-B and costs 0x/2x, result without the 5 best days.

## 8. Self-test and noise check before the real data (fixed)

Self-test: RSI and KDE checked on a small series with known outcome; a pivot visible only after 21 bars; signals unchanged when bars are added (truncation test); hand-made paths for stop, trailing stop and a gap through the stop. Noise check: 24 fake markets of 30-minute bars without memory; Null B and Null A must average between percentile 35 and 65, at most 3 of 24 above 95.
