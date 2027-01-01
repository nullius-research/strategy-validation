# strategy-validation
Control-group testing for trading strategy ideas. Python.

Send me a strategy to test: see [REQUESTS.md](REQUESTS.md) for what I need and the public list.


Four Python scripts that answer one question: **does this signal beat a null version of itself?**

Not "is it profitable". A strategy can be profitable in a sample and still contain no information. The relevant test is whether it outperforms a control taken at the same moments, with the same stop, the same target and the same costs. If it does not, any profit in the sample is a fortunate draw.

These were written to test three specific ideas. All three failed. The scripts are published because the method generalises even though the results did not.

## Why bother

Three things go wrong in most retail backtests, and each of them is enough on its own to produce a system that looks profitable and is not.

**No costs.** Spread and commission are a fixed tax on every trade. A strategy with a 20 pip stop and a 1.2 pip round-trip cost gives up 6% of every position before it starts.

**Extremes instead of order.** Maximum favourable and adverse excursion tell you how far price moved in each direction, not which came first. A trade that reached 2.0R of profit and 1.2R of loss is a winner or a loser depending entirely on sequence. Every script here walks the bars forward and records the first touch. Where a single bar spans both stop and target, it is scored as a stop. That bias is deliberate and works against the strategy.

**No control.** This is the big one. There are thousands of possible rules and millions of moments to apply them to, so some rule always looks good in hindsight. Without a null comparison you cannot tell a signal from a lucky sample.

## The scripts

| File | What it tests | Control used |
|---|---|---|
| `asian_range_study.py` | Overnight range breakout. Reports MFE and MAE distributions split by range compression. | None. Superseded by v2, kept because the MFE/MAE split is still a useful first look. |
| `asian_range_study2.py` | Same idea, with first-touch path simulation and costs. | Direction assigned by coin flip at the same moment, resampled 2,000 times. |
| `bb_reversion_study.py` | Bollinger band mean reversion on one instrument. Signals on H1, paths walked on M15. | The momentum version. Same moment, same stop, same target distance, opposite direction. |
| `bb_reversion_multi.py` | Same, pooled across a basket of pairs. | Same, plus a cluster bootstrap that resamples whole trading days. |

### On the cluster bootstrap

FX majors share a common dollar factor. Three pairs breaking their bands on the same day is one bet, not three. Resampling individual trades would produce a narrow and dishonest confidence interval, so `bb_reversion_multi.py` resamples entire trading days with every symbol kept together. This is why it reports the number of distinct trading days alongside the number of trades. The day count is the one that tells you how much you actually know.

## Long-only equities: `volume-breakout/`

A separate pipeline for daily US stock data, with its own scripts in `volume-breakout/validation/`. It adds the control that long-only stock strategies need: **random entry dates** with the same ticker, direction and stop distance. A coin flip is the wrong null there, because it is half short in a market that drifts upward. On the same 2,097 trades the coin flip put the rule at percentile 100 and random dates put it at percentile 27. Details and the full trade list in [`results/volume-breakout`](results/volume-breakout/).

Needs `yfinance` for the download step.

## Requirements

```
pip install pandas numpy
```

Python 3.10 or later. Nothing else, and no network access at runtime.

## Data

MT5 M15 exports. In MetaTrader 5: `View > Symbols (Ctrl+U) > select symbol > Bars tab > set timeframe and range > Request > Export`.

The expected format is tab separated with an MT5-style header:

```
<DATE> <TIME> <OPEN> <HIGH> <LOW> <CLOSE> <TICKVOL> <VOL> <SPREAD>
```

For the multi-symbol script, put one CSV per pair in a single folder. The symbol is read from the start of the filename, and JPY crosses are detected automatically for pip sizing.

## Usage

```
python asian_range_study2.py --file EURUSD_M15.csv --broker-offset 2
python bb_reversion_multi.py --dir ./data --cost-pips 1.2
```

`--broker-offset` is your server's **winter** offset from UTC in hours. Most EU brokers run EET, so that is 2. The scripts apply the US daylight saving schedule on top, which is the convention FX brokers follow.

**Check the hourly volatility profile that `asian_range_study.py` prints before trusting anything else.** It shows mean bar range per UTC hour. For EURUSD you should see a dip during the Asian afternoon around 03:00 to 04:00, a step up at the London open around 07:00, and the largest values during the New York overlap at 13:00 to 15:00. If your profile does not look like that, the offset is wrong and every number below it is meaningless.

Getting session boundaries wrong by an hour for eight months of the year is the quietest way to destroy a session-based study, which is why the check is printed first.

## Reading the output

Look at the control before anything else. If the real result sits inside the control band, stop reading. The table above it does not matter.

Then check the sample size. Below roughly 100 observations per subgroup, differences between subgroups are not interpretable regardless of how large they look.

Then check the cost column against the median stop distance in pips. A filter that steers you toward tighter stops is also steering you toward worse cost ratios, and that trade-off is easy to miss.

## Limitations

Single broker, single data source, and the tests these were built for covered four years, which is one to two regimes rather than a full cycle. Costs are a fixed assumption rather than modelled from historical spread, because MT5 bar exports report minimum spread per bar, which is frequently zero.

The scripts test whether a signal carries information. They do not simulate a portfolio, position sizing, correlation limits, or execution. A signal that passes here still needs all of that before it becomes a system.

## Results

Trade logs and summaries per test, so every number we publish can be checked.

| Test | Folder |
|---|---|
| Bollinger band reversion, 9 FX majors, 790 trades | [`results/bollinger-reversion`](results/bollinger-reversion/) |
| Volume breakout, 60 US large caps, 2,097 trades | [`results/volume-breakout`](results/volume-breakout/) |
| MACD + 200 EMA, EURUSD and EURJPY, 1,050 trades | [`results/macd-200ema`](results/macd-200ema/) |
| Supply-demand levels on a volume profile, US500, 73 trades | [`results/supply-demand-levels`](results/supply-demand-levels/) |
| Buy the dip after 3 red days, S&P 500 and Nasdaq 100, 2000-2026, 695 trades | [`results/buy-the-dip`](results/buy-the-dip/) |
| Stochastic + RSI + MACD, 9 FX pairs, EURUSD decisive, 4,823 trades | [`results/stoch-rsi-macd`](results/stoch-rsi-macd/) |
| MACD zero crosses with an ATR stop and target, 21 FX pairs, daily, 2018-2026 | [`results/macd-atr`](results/macd-atr/) |
| Bollinger Bands + 200 EMA, 10 FX pairs, 15 minutes, EURUSD decisive, 573 trades | [`results/bollinger-200ema`](results/bollinger-200ema/) |
| RSI(2) pullback, S&P 500, 2007-2026 decisive (outside the source's period), 166 trades | [`results/rsi2-pullback`](results/rsi2-pullback/) |
| MA 9/21 crossover + 200 MA, gold, 30 minutes, 2017-2026 outside 2024-2025 decisive, 310 trades | [`results/ma-9-21-gold`](results/ma-9-21-gold/) |
| Box Theory traded blindly (previous day's range, fade the edges), Nasdaq 100 M1, 2019-2026, 1,316 trades | [`results/box-theory`](results/box-theory/) |
| Buying SPY at the open: share of up days after 1 hour, 2 hours and at the close, and the open against a random start time, 2011-2026 | [`results/spy-opening`](results/spy-opening/) |
| 5-minute opening range breakout, S&P 500 M1, 2019-2025 decisive (before the source's six months), 1,250 trades | [`results/orb-5min`](results/orb-5min/) |
| Triple RSI, SPY daily, 1994-2026 decisive (89 trades, below the usual threshold of 100), plus the S&P 500 index 1950-1993 | [`results/triple-rsi`](results/triple-rsi/) |
| UT Bot Alerts with Linear Regression Candles, Nasdaq 100 5 minutes, 2018-2026 decisive, 5,347 trades | [`results/ut-bot`](results/ut-bot/) |
| Structured entry (up to three entries, 0.25R targets) with MACD and a 4-hour colour EMA, Bitcoin 30 minutes, 2019-2026, 448 setups and 211 single trades | [`results/structured-entry`](results/structured-entry/) |
| Supertrend (10, 3) + 200 EMA, EURUSD and EURJPY 30 minutes, 2022-2026, 805 trades; 15 minutes, 1 hour and eight other pairs supplementary | [`results/supertrend-200ema`](results/supertrend-200ema/) |
| 9 EMA + VWAP crossover, S&P 500 3 minutes, 2019-2026 decisive, 5,850 trades; Nasdaq 100 supplementary | [`results/vwap-9ema`](results/vwap-9ema/) |
| 9 EMA + VWAP and a prop firm challenge, Nasdaq 100 5 minutes, 2023-2026 decisive, 799 trades, 95 challenges | [`results/vwap-prop`](results/vwap-prop/) |
| Breakout of support and resistance (H4 and D1 turning points), gold 1 hour with a trailing stop, 2017-2024 decisive, 1,569 trades | [`results/sr-breakout`](results/sr-breakout/) |
| Noise-area intraday momentum (noise band around the open, checks every 30 minutes, VWAP exit), Nasdaq 100 M1, 2020-2026 decisive, 1,537 trades; S&P 500 supplementary | [`results/noise-area-momentum`](results/noise-area-momentum/) |
| Morning star with a trend filter (SMA 14 and 200, 2R target), gold 1 hour, 2021-2026 decisive, 369 trades, plus a two-phase prop firm challenge (1,000 start days); 2017-2021 supplementary | [`results/morning-star-gold`](results/morning-star-gold/) |
| Previous-day sweep with a 1-hour trend filter (London and New York morning windows, hold to 16:00 New York), Nasdaq 100 5 minutes, 2020-2026 decisive, 139 trades; 15 minutes and 2017-2019 supplementary | [`results/prev-day-sweep`](results/prev-day-sweep/) |
| RSI(3) + 100-day EMA + 10-day rolling VWAP pullback, QQQ daily, 1999-2026 decisive, 216 trades; SPY 1993-2026 supplementary | [`results/qqq-rsi3-vwap`](results/qqq-rsi3-vwap/) |
| Nine strategies written and backtested by an AI coding agent in a charting platform (ten prompts, five markets: S&P 500 and Nasdaq 100 5 minutes, EURUSD and gold 1 hour, Bitcoin 4 hours), measured on the years before each backtest window | [`results/ai-agent-backtest`](results/ai-agent-backtest/) |
| Cutler RSI(3) below 10, sell at the open after the first higher close, QQQ daily, 1999-2026 decisive, 573 trades; SPY 1993-2026 supplementary | [`results/cutler-rsi3-qqq`](results/cutler-rsi3-qqq/) |
| Parabolic SAR (0.02, 0.2) with a trailing stop on the dots and a 3R target, gold 4 hours, 2024-2026 decisive, 256 trades, plus a two-phase prop firm challenge (1,000 start days); 2017-2024 supplementary | [`results/gold-psar`](results/gold-psar/) |
| Market Profile "80% rule" (open outside yesterday's value area, two 30-minute periods back inside, does price reach the other side?), Nasdaq 100 M1, 2020-2026 decisive, 451 setups; tick-volume value area, stricter variant and 2017-2019 supplementary | [`results/value-area-80`](results/value-area-80/) |
| RSI(14) crossing back over 30/70, filtered by a kernel density estimate of the RSI at past pivots ("KDE above 50%"), stop and trail 2x ATR, BTC, gold, S&P 500 and EUR/GBP 30 minutes, whole available history decisive, 2,212 trades, against the same number of random RSI signals | [`results/rsi-kde-filter`](results/rsi-kde-filter/) |
| 9:30 candle opening range with a retest (first 1-minute close outside the first 5 minutes sets the direction, price leaves the line, entry on the retest, stop beyond the wick, day extreme or 2R, exit 11:00), S&P 500 M1, 2017-2026 decisive, 600 trades, against coin-flip direction and random minute; a first, looser reading (2020-2024, 462 trades) and the Nasdaq 100 supplementary | [`results/orb-930-retest`](results/orb-930-retest/) |
| Nasdaq 5-minute breakout with a noise band (EMA16 rising, close above the last 8 candles, efficiency ratio above 0.40, close outside the usual move for that time of day, stop 2x ATR, trail 3.5x ATR, flat at 15:55), Nasdaq 100 M1, 2017-2019 and 2020-2026 both decisive, 1,466 trades, against coin-flip direction and random moment; S&P 500 supplementary, MT5 check and a TradingView backtest-only version | [`results/nasdaq-5min-breakout`](results/nasdaq-5min-breakout/) |
| 5-minute trend scalp on AUD/USD in the London session (SMMA 21/50/200 stacked, engulfing or three-line strike in the trend's direction, RSI above 50 and rising, stop twice the candle, target 2R, one trade a day), minute-by-minute path with spread and commission, 2017-2026 decisive, 2,053 trades, against coin-flip direction and a random candle in the same trend | [`results/trend-scalp-5min`](results/trend-scalp-5min/) |
| RSI(2) below 20 with QQQ below its 200-day average, sell at the open after RSI(2) closes above 50, QQQ daily, 1999-2026 decisive, 213 trades; SPY 1993-2026 supplementary | [`results/qqq-rsi2-below-200`](results/qqq-rsi2-below-200/) |
| 30-minute opening range breakout, long only (range 9:30-10:00, first 5-minute close above the high, stop at the range low, target 0.75R, exit 16:30), Nasdaq 100 M1, 2025-2026 decisive, 307 trades; 26 Jul 2021-2024 supplementary | [`results/orb-30min-nasdaq`](results/orb-30min-nasdaq/) |
| RSI(2) above 90, short a China large-cap ETF (FXI) at the close and cover at the next open, dividends paid by the short, FXI daily, 2005-2026 decisive, 753 trades, against random nights and nights after an up day | [`results/fxi-overnight-short`](results/fxi-overnight-short/) |
| 15-minute opening range breakout with a noise band as filter (range 9:30-9:45, 15-minute close outside range and band, stop on the other side, target 1.75R, exit 15:55), Nasdaq 100 M1, long and short, 1,140 trades 2019-2026 and 306 trades 2017-2019, both decisive | [`results/orb-15min-nasdaq`](results/orb-15min-nasdaq/) |
| Squeeze breakout with ALMA 50 trend and strength filter, rebuilt with public indicators (stop 2.5 ATR, target 2R), Bitcoin 30 minutes, long and short, 1,809 trades 2019-2026 decisive | [`results/squeeze-momentum`](results/squeeze-momentum/) |

## Licence

MIT. Use it, change it, no attribution required.

If you find an error in the method, open an issue. Corrections are more useful than stars.

## Not financial advice!

Nothing here is financial advice or a recommendation to trade. These are measurement tools. Most measurements so far were negative; two were not. None of it is a recommendation.
