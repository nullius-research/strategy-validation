# Hypothesis: Squeeze Momentum on BTCUSDT 30 min (test J)

Date: 15 November 2026 · Source: video by a trading channel about the most popular indicator on TradingView (source file kept private) · Status: **version 1.1, approved on 15 November 2026, after a failed noise check of version 1.0. Only the control group changes (section 5, see 11). Version 1.0 (SHA-256 of the Dutch original 423cae66...) is kept. No price data opened yet (only a three-bar probe to check that the source is reachable).**

This is the English version, made at the same time as the Dutch original. The Dutch original is binding.

Legend: **[verified]** = checked or calculated myself · **[assumption]** = not checked myself, or a choice in the measurement

Rule of play: everything below is fixed before the first run. After the first real run nothing changes; a new version gets a new date.

## 1. The claim

[verified, transcript read 15 Nov 2026] BTCUSDT on 30 minutes, tested "all the way to 2019" up to the video (17 May 2024). Trend filter ALMA 50, squeeze breakout as entry, Stiffness Index above 25 as confirmation, stop on an ATR band of 2.5, target 2R, no trade when the stop is above 3% or the target below 1%. Long and short. 10x leverage with 10% of the portfolio, compounding.

| Number | In the video |
|---|---|
| Trades | 216 |
| Win rate | 64.35% |
| Profit factor | 2.442 |
| Max drawdown | 21% (with 10x leverage) |
| Net profit | 7,229% compounding; 154% without |

The video description mentions a win rate of 93%. That number does not appear in the video itself [verified]; we test the numbers from the video.

## 2. Testable claims

| # | Claim | Testable as |
|---|---|---|
| C1 | Win rate 64.35% | Win rate with 95% interval (Wilson) |
| C2 | Profit factor 2.442 | Net profit factor per trade in percent, without leverage and without compounding, with 95% interval (bootstrap per trade) |
| C3 | The combination picks better entry moments than chance (implied: "so good it's going to squeeze every last penny out of the market") | Mean net result per trade in R against Null A |

Not tested, but reported: net profit and drawdown. These depend on leverage, sizing and compounding, not only on the rule [assumption, reasoned].

## 3. Weak points, named in advance

1. [verified] The maker's three indicators are not public (only through a sign-up app). We rebuild them with public versions (section 4). If our result differs, the reconstruction can be a cause. Every publication says so.
2. [verified] The public squeeze code computes the Bollinger band with 1.5 instead of the configured 2.0 standard deviations. We follow the code as it is, because the maker says he uses that version.
3. [assumption, reasoned] With a 2R target and a 1R stop, random entry gives a win rate around one third, minus costs. A win rate of 64% at 2R would therefore be exceptional. The control group shows what chance gives here.
4. [assumption, reasoned] The Stiffness Index measures the strength of a rising trend (how often price closed above an average). The video also uses it for shorts. We follow the video literally; shorts will therefore probably often drop out.
5. [verified] The video does not say on which exchange it tested. We use Binance spot. Small price differences between exchanges are possible.
6. [verified, arithmetic] At about 200 trades the 95% interval around 64% runs from about 57.5% to 70.7%. C1 only falls if the measured win rate is below about 57.5%.

## 4. Mechanical translation (fixed)

All points below are **[assumption]**: choices to turn the video into rules.

**4.1 Market and data.** Binance spot BTCUSDT, 30-minute bars (UTC), via the public API in the browser panel. From 1 January 2019 00:00 UTC up to and including the last closed bar before the run. Warm-up: the first 300 bars do not count for signals.

**4.2 ALMA.** ALMA on the close, window 50, offset 0.85, sigma 6 (TradingView's defaults besides the window). Trend long if close above ALMA, short if close below ALMA, on the signal bar.

**4.3 Squeeze.** Exactly the public Squeeze Momentum code from TradingView, default settings: length 20 for both bands, BB factor 2.0 (in the code effectively 1.5, see 3.2), KC factor 1.5, KC with true range.
- sqzOn: lower BB above lower KC and upper BB below upper KC.
- sqzOff: lower BB below lower KC and upper BB above upper KC.
- Momentum val: linear regression (length 20, offset 0) of close minus the average of (the average of highest high and lowest low over 20) and SMA20.
- **Green dot:** the first bar with sqzOff after a bar with sqzOn (the squeeze "fires").
- **Direction:** val above 0 is long, val below 0 is short.

**4.4 Stiffness.** The originator's Amibroker code, with his default values: MA2 = SMA100 of the close minus 0.5 times the standard deviation over 100 bars; per bar 1 if close above MA2; sum over 60 bars, times 100, divided by 60; then an EMA with length 2. Confirmation: stiffness above 25 on the signal bar, for long and short.

**4.5 Signal on bar t.** All three at once: green dot on t, direction from val equal to the trend from the ALMA, stiffness above 25.

**4.6 Entry.** At the open of bar t+1.

**4.7 Stop and target.** ATR(14) with Wilder smoothing on bar t. Long stop: close(t) minus 2.5 times ATR; short stop: close(t) plus 2.5 times ATR. R = distance from entry price to stop. Target: 2R from the entry price. Stop and target stay fixed until the exit.

**4.8 Trade filters.** No trade if the stop is more than 3% from the entry price, or if the target is less than 1% away (so R below 0.5%). If the stop is already on the wrong side at entry (open beyond the stop), also no trade.

**4.9 One position at a time.** A signal during an open trade lapses. Open at the end of the data: close on the last close and report separately.

## 5. The three fixed rules

**Costs.** 0.06% per side (0.05% taker fee plus 0.01% slippage), so 0.12% per round trip, charged in R per trade. Sensitivity: 0, 0.12% and 0.20% per round trip. Funding for leverage is not included (we measure without leverage).

**Order.** Bar by bar on the 30-minute bars, from the entry bar itself (the bar after the signal). If a bar touches both stop and target, the stop counts.

**Control group.** 10,000 runs, seed 37.
- **Null A, decisive:** a sequential process through time. From the start, and after each exit, the control group waits a random number of bars (geometric, on average as many free bars per trade as the rule needs for its number of trades), then enters on the first bar from there that passes the filters from 4.8. Direction by coin flip (50/50), the same stop (2.5 ATR), the same target (2R), entry at the open of the next bar, one position at a time. The number of trades per run varies around the rule's count; per run the mean net R counts. Tests whether the combination picks better moments than chance with the same exit.
- **Null B, supplementary:** like Null A, but the direction follows the ALMA trend on that bar. Tests whether squeeze and stiffness add anything on top of the trend filter.

## 6. Noise check before the real data (fixed)

24 fake markets of 95,000 bars of 30 minutes (about 5.4 years, like the claim period), random walk without memory, drift 0, volatility 0.6% per bar [assumption: roughly BTC on 30 minutes], high and low per bar from a random path within the bar. Seed 7.

Threshold, equal to the audit of 10 Nov: percentile against Null A on average between 35 and 65, at most 3 of 24 above 95.

## 7. Periods (fixed)

| Run | Period | Role |
|---|---|---|
| P1 | 1 Jan 2019 up to and including the last bar | **Decisive** for C1 to C3 |
| P0 | 1 Jan 2019 up to and including 16 May 2024 (day before the video) | Reproduction: do we get 216 trades, 64.35%, PF 2.442? Not decisive |
| P2 | 17 May 2024 up to and including the last bar | After the video, unseen by the maker. Supplementary. Under 100 trades: insufficient |
| P3 | Per year and per direction (long, short) within P1 | Distribution. Under 100 trades: insufficient |

## 8. When is the idea dead (in advance)

| Claim | Falsified in P1 if |
|---|---|
| C1 | The upper bound of the 95% interval of the win rate is below 64.35% |
| C2 | The upper bound of the 95% interval of the profit factor is below 2.442 |
| C3 | The mean net result per trade in R is not above percentile 95 of Null A |

After the run: no other lengths, thresholds, filters or exits. If a claim stands, then "not falsified in this measurement", not "works".

Sensitivity, fixed in advance and not decisive: stiffness with 0.2 standard deviations (the value from the originator's text) instead of 0.5, and the costs from 5.

## 9. What I report, whatever the outcome

The funnel: bars after the warm-up, green dots, with direction equal to the trend, with stiffness above 25, signals, dropped by the stop filter, by the target filter, during an open trade, trades. Per period: trades, win rate (95%), mean net R (95%), profit factor (95%), mean net return per trade in percent, longest losing streak, mean holding time, share long and short. Percentiles against Null A and Null B. Cost sensitivity and the stiffness variant. For comparison (not tested): the equity curve with the sizing from the video (10% of the portfolio, 10x leverage, compounding) and buy and hold. The noise check.

## 10. Next step

1. Approval (or adjustment). SHA-256 in the measurement log.
2. Script `squeeze_control.py`: first check the squeeze calculation against a bar recalculated by hand, then the noise check from 6.
3. Fetch the data via the browser panel, data check (metadata only: number of bars, gaps, first and last timestamp), then the run.
4. Code and data on GitHub before publication.

## 11. Change to version 1.1 (before the real data)

[verified] The noise check of version 1.0 failed: mean percentile 86.6, 10 of 24 above 95 (`noise_24sets_v1.0.txt`). Cause measured (`diag2.py`): the version 1.0 control group took random bars in random order and fitted them in without overlap. Short trades fit more easily, so the control group got shorter trades (on average 18.1 bars against 19.8 to 20.0 for all bars) with a lower result (for example -0.192 R against -0.051 R). On markets without a pattern the rule therefore looked better than chance. Same kind of error as in test F, solved the same way: the control group as a sequential process.

Noise check with version 1.1: mean percentile 46.9, 1 of 24 above 95 (`noise_24sets.txt`). Passed. Rule, data, periods, criteria and costs stay the same as in version 1.0.
