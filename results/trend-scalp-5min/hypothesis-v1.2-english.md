# Hypothesis: 5-minute trend scalp, AUD/USD, London session (test Z)

English translation of `hypothesis-v1.2-dutch.md`. The Dutch version is binding.

Date: 14 December 2026 · Source: a scalping video from a trading channel on YouTube (2021) and an open-source TradingView indicator by the same creator for the signal candles (source notes private) · Status: **version 1.2, 14 December 2026 (after the data check, before the run; v1.1 kept as `hypothesis-v1.1-dutch.md`, SHA-256 924080eb...). Change in 1.2: K7 A gets the broker's commission added (Nullius's choice on 14 Dec, option B), because the spread column is almost always 0 from 2018. Version 1.1 (after the noise check, before the real data; v1.0 kept as `hypothesis-v1.0-dutch.md`, SHA-256 06a8cb50...). Change only in section 7, Null B: how the random candle is drawn; no choice changed. Version 1.0: approved by Nullius on 14 Dec: all proposals (K1 A to K10 A). Based on draft 0.91. Contents of the price data not opened for this test.**

Legend: **[verified]** = checked or computed myself · **[assumption]** = not checked myself, or a choice in the measurement

Rule of play: everything below is fixed before the first run. After the first real run nothing changes; a new version gets a new date.

## 1. The claim [verified, transcript with manual captions, 14 Dec 2026]

- Title: "HIGHEST WIN RATE". In the video: "so that you can have the highest success rate". Description: "Finally a 5 Minute scalping strategy that works!" **No win rate is given.**
- Arithmetic (9:47): "So if every day you're gaining 2% and you trade 3 days a week, you're getting 6% of your account balance per week, that's 24% gain on your account each month over time." Risk 1% per trade, target 2%.
- The arithmetic only counts winning trades. At 1% risk and a 2R target, 24% a month is the result of 12 trades that all twelve win [verified, arithmetic: 12 x 2% = 24%].
- Market and time frame: AUD/USD, 5 minutes, London session.

## 2. Known beforehand: a measurement by another channel [verified, script page]

Another testing channel published this rule on 10 Dec 2026, with open code:
- AUD/USD 5 min, 2 Jan 2024 to 13 Nov 2026: 537 trades, 34% won before costs (break-even 33.3%); coin flip 200 runs, about 4 in 10 better; no month reached 24%, best 10%.
- TradingView Deep Backtest 1 May 2017 to 10 Dec 2026: 1,826 trades, 33.24%, PF 0.944 before costs.

Consequence: our decisive period (2017-2026) is **not unseen**; a gross result over almost the same years is already public. What this test adds, fixed in advance:
1. **Null B** (Nullius's decision, 14 Dec): does the signal candle add anything above the trend state alone?
2. **The path minute by minute with spread in every trade** (Nullius's decision, 14 Dec), on our own broker data, instead of 5-minute candles with a broker emulator.
3. The claim's main number (24% a month) as a testable claim, not only as description (K10).

## 3. Testable claims

| # | Claim | Testable as |
|---|---|---|
| C1 | The strategy works ("a 5 Minute scalping strategy that works") | Mean net R per trade with 95% interval (bootstrap by day) |
| C2 | "24% gain on your account each month" at 1% risk per trade | Mean monthly return at 1% risk per trade (simple, sum of net R x 1%) with 95% interval |
| C3 | The rules beat chance | Mean net R against Null A (coin flip) and Null B (random candle in the same trend) |

Descriptive, not decisive: win rate against the break-even win rate after costs ("highest success rate" has no number).

## 4. Weak points, named in advance

1. **Signal definitions from the source code** [verified, code read 14 Dec]. Engulfing long: open <= previous close and open < previous open and close > previous open; the colour of the previous candle does not matter. Three-line strike long: three **falling** candles in a row (close < open), then a candle with close > open of the candle before it. So the signal goes against the three candles, as the creator says ("three bullish and one engulfing, bearish to the downside"). Short mirrored. Same reading as the other channel.
2. **Session window** [verified, code]: the indicator's default time zone is America/Chicago (label "CME Open") with two boxes: 7:00 to 12:00 inclusive and 8:30 to 12:00 inclusive, on the candle's open time (the 12:00 candle is still inside). The creator says "the London session" and that the time zone can be chosen; which time zone and hours were set in his video, I do not know [assumption]. The other channel read 7:00-12:00 London (K5).
3. **"All going up"**: order plus a close beyond all three is certain [verified, 11:52]; whether the averages must also rise, and over how many candles, the creator does not say (K1).
4. **"Twice the length of the candle which consequently is the swing low"** (8:02): the distance from the entry, or from the candle's low? (K3).
5. **RSI length** not given; the creator uses his own RSI indicator ("not your typical rsi"). The standard 14 is a choice [assumption].
6. **Costs weigh heavily**: the stop is twice one 5-minute candle, often a few pips; 8 pips in the example [verified, 8:30]. A spread of a few tenths of a pip is already a noticeable part of 1 R.
7. **Different data**: one broker's AUDUSD, bid minute bars with a spread column [assumption: the MT5 export is bid]. The other channel used another broker's candles.
8. **Discretionary parts outside the test**: support and resistance on 1 hour, hidden divergence and closing 80% at a zone are named by the creator as extras, not required ("these two confluences are enough") [verified, 7:08]. We do not test them.

## 5. Choices (Nullius chooses; my proposal alongside)

| Choice | A | B | C | Proposal |
|---|---|---|---|---|
| **K1 trend** | 21 > 50 > 200 (SMMA = RMA of the close) and close beyond all three | As A, and each average higher than 1 candle earlier ("all going up") | | **A** decisive (same as the other channel, comparable), **B** supplementary |
| **K2 signal candle** | Engulfing and three-line strike exactly as in the code (weak point 1) | Textbook engulfing (previous candle opposite colour, body covered); three-line strike as A | | **A** decisive; B supplementary |
| **K3 stop** | Entry minus 2 x (high - low) of the signal candle | Low of the signal candle minus 2 x (high - low) | Entry minus 2 x the body | **A**: "Stop lost twice. The length of this entry candle" (12:15); same reading as the other channel |
| **K4 one trade a day** | Yes, the first valid signal | No, every signal, one position at a time | | **A** decisive ("be completely done trading for the day", 9:08), **B** supplementary |
| **K5 window** | Signal candle opens 7:00 to 12:00 London inclusive (box 1 of the code, time zone set to London) | 8:30 to 12:00 London inclusive (box 2) | 7:00 to 12:00 Chicago (the code's default, about 13:00-18:00 London) | **A** decisive: "the London session" and the hours of the first box; differs from the other channel only in the 12:00 candle. **B** supplementary. C does not fit "London" |
| **K6 open trade after the window** | Runs to stop or target; closed Friday 21:00 London | Flat at 12:00 London | | **A**: "let it play out", "hop on the next day and see if your trade played out" (12:28, 13:02) |
| **K7 costs** | Spread on the entry minute plus 0.1 pip slippage on entry and stop; target as a limit order without slippage. **v1.2: plus 0.7 pip commission per trade** | Spread only | No costs | **A** decisive; **B** and **C** supplementary (C comparable with the other channel's gross figures) |
| **K8 Null B, draw** | Per real trade a random candle from **the same calendar month** that meets the trend, in the window, direction of the trend, stop distance of that real trade, target 2R | As A, but from the whole period | | **A**: keeps that month's volatility equal |
| **K9 RSI** | RSI(14) of the close, above 50 and higher than the previous candle (short mirrored) | RSI(14) above 50 only | | **A** ("above the 50. Going up", 6:37) |
| **K10 role of C2 (24% a month)** | Decisive, like C1 and C3 | Descriptive only | | **A**: it is the creator's only number and becomes the title number |

**Chosen by Nullius (14 Dec 2026): all proposals.** Supplementary, fixed in advance, not decisive: K1 B, K2 B, K4 B, K5 B, K7 B, K7 C, K9 B.

## 6. Mechanical translation (fixed, follows the chosen proposals)

**6.1 Time.** MT5 server time of the broker = New York time + 7 hours (fixed since our audit of opening detection, 21 Nov) [assumption: also holds for AUDUSD]. Conversion: server minus 7 hours = New York, then through the time zones to London (daylight saving on both sides). 5-minute candles (bid) built from the minute bars, aligned on whole 5 minutes. A 5-minute candle with missing minutes: no signal. Weekends do not count.

**6.2 Indicators.** SMMA 21, 50, 200 = RMA of the close (alpha 1/n), RSI(14) by Wilder. Warm-up: the first 2,000 5-minute candles of the export give no signal.

**6.3 Long signal.** At the close of a 5-minute candle that opens in the window (K5): trend long (K1), signal candle long (K2), RSI long (K9), no open position, no trade yet today (K4). Short mirrored.

**6.4 Entry, stop, target.** Entry at the open of the first minute after the signal candle: long at ask (bid plus that minute's spread), short at bid. D = 2 x (high - low) of the signal candle (K3 A). Long: stop = entry - D, target = entry + 2D, both settled on bid; short mirrored on ask. Path minute by minute: if a minute touches the stop, exit at the stop (if a minute opens beyond the stop: exit at that open); if a minute touches the target, exit at the target; stop and target in the same minute = stop. The stop is never moved. Friday 21:00 London: exit at the open of that minute (K6 A).

**6.5 R.** 1 R = D. Result per trade in R, net after costs (K7), and in pips.

**6.6 Monthly return (C2).** Per calendar month: sum of net R x 1%. Simple, no compounding (at 1% per trade the difference is small) [assumption].

## 7. The three fixed rules

**Costs.** K7 A decisive. Sensitivity: K7 B, K7 C, slippage 0, 0.1 and 0.2 pip.
- **v1.2, after the data check** [verified, `datacheck.txt`]: from 2018 the spread column is 0 in 89 to 99% of the window minutes (median 0 pip). The broker charges $3.50 per lot per side on its raw-spread MT5 account [verified, broker website 14 Dec], for AUD/USD 0.7 pip per round trip [verified, arithmetic]; that commission is not in the data. **K7 A becomes: spread from the data, plus 0.1 pip slippage on entry, stop and Friday exit, plus 0.7 pip commission per trade** (chosen by Nullius, 14 Dec, option B). Also applies to Null A and Null B. Supplementary: the v1.1 costs (no commission), spread only, no costs, slippage 0 and 0.2 pip, and a fixed spread of 0.8 pip with 0.1 pip slippage (option C). Whether the spread column holds the smallest spread of the minute was not checked [assumption].

**Order.** The path minute by minute (6.4); stop and target in one minute counts as a stop.

**Control group (looked at first).**
- **Null A (coin flip):** per real trade one random trade at the same entry moment with the same D, target 2D and costs, direction by a fair coin. 10,000 runs, seed 41.
- **Null B (Nullius's decision, 14 Dec, K8 A):** per real trade one random 5-minute candle in the same window and the same calendar month on which the trend state (K1) holds, direction of the trend, the same D as that real trade, target 2D, the same entry, exit and cost rules, one position at a time and one a day. 10,000 runs, seed 42. Question: does the signal candle (with RSI) add anything above the trend alone?
  - **Draw (v1.1, fixed):** per month the days with at least one trend candle in random order; per day a random moment in the window (61 candle slots, independent of the data) and then the **first** trend candle from that moment on; as many days as that month has real trades. Then settled in time order; an entry that falls inside a random trade still open lapses (the fill rate is reported).
  - **Why changed** [verified, noise check 14 Dec]: the first implementation picked a random candle from all trend candles of a day, and rejected random trades that overlapped an earlier picked trade. On fake prices without any pattern that gave Null B a mean of about -0.30 R against -0.10 R for all trend candles together, so percentile 100 for the rule in every set. Two causes: (1) rejecting after the outcome kept mostly quick trades, and quick trades are more often stops; (2) the set of trend candles in a day depends on later that day: on a day with few trend candles the trend ended because price moved against it, and an equal chance per day gave those candles too much weight (the last trend candle of a day averaged -0.48 R). The new draw decides per candle only with what is known at that moment, like the real rule ("the first valid signal").
- C3 is falsified if the real mean net R is not above percentile 95 of Null A, or not above percentile 95 of Null B.

## 8. Noise check before the real data (fixed)

24 fake markets of 1,500 trading days with minute bars around the clock (five days a week), built from 60 small steps per minute, without trend and without momentum, price level and minute moves in the order of AUD/USD, fixed spread 0.6 pip, slippage 0.1 pip, seed 7, 2,000 runs per control group. Required: mean percentile against Null A and against Null B between 35 and 65, at most 2 of 24 above 95. First a self-test on hand-made days (engulfing, three-line strike, trend, RSI, stop and target in one minute, Friday close, one a day). If the script fails the noise check: first the cause, then a new version of this document, before the real data.

## 9. Data (fixed)

AUDUSD M1, one broker, MT5 export (14 Dec 2026): `AUDUSD_M1_201601040000_202612142035.csv`, 248,906,788 bytes, server time 4 Jan 2016 00:00 to 14 Dec 2026 20:35 according to the file name [verified, file name and size; contents not opened]. 2016 serves as warm-up year, so P can start on the first weekday of 2017. Data check before the run, metadata only: first and last minute, minutes per weekday in the window per year, share of empty or zero spread per year, unit of the spread column (points of 0.00001 [assumption]), median spread in pips per year, first year with complete data.

## 10. Periods

| Run | Period | Role |
|---|---|---|
| P | First full weekday of 2017 (after warm-up) to the last full week of the export | **Decisive** (Nullius's decision, 14 Dec) |
| Pa | 2017 through 2023 | Part of P, descriptive |
| Pb | 2 Jan 2024 to 13 Nov 2026 | Part of P, comparison with the other channel's 537 trades and 34%; descriptive |

If the export starts after 2017, P starts on the first full weekday after warm-up, and I report that. Expected in P: about 1,800 trades [assumption: like the other channel's 1,826].

## 11. When is the idea dead (in advance)

| Claim | Falsified if |
|---|---|
| C1 | The upper bound of the 95% interval of the mean net R is below 0 |
| C2 | The upper bound of the 95% interval of the mean monthly return is below +24% |
| C3 | The mean net R is not above percentile 95 of Null A, or not above percentile 95 of Null B |

Fewer than 100 trades in a subgroup: "insufficient" for that subgroup. If a claim survives: "not falsified in this measurement", not "works".

## 12. What I report, whatever the outcome

The funnel per filter (signal only, plus trend, plus RSI, plus one a day). Trades, win rate (95%) against the break-even win rate after costs, mean net R (95%), profit factor, share of stop, target and Friday close, median D in pips and costs as a part of 1 R. Monthly return: mean, median, best month, share of months above 0 and above 24%. Percentiles against Null A and Null B. Cost sensitivity. Year table. Long and short separately. Engulfing and three-line strike separately. K1 B, K2 B, K4 B, K9 B. Pb next to the other channel's figures. Noise check.

## 13. Next step

1. Source code of the signal indicator read (14 Dec) and used in weak points 1 and 2, K2 and K5 [verified].
2. Choices made (14 Dec). SHA-256 of this version in the measurement log.
3. Script `trend_scalp_5min.py`; self-test passed (23 of 23), noise check with v1.1 passed: mean percentile Null A 55.8 (2 of 24 above 95), Null B 54.8 (1 of 24), median 1,264 trades per fake market (`noise_v1.1.txt`) [verified].
4. Data check from 9 (metadata only), then the run. Control group looked at first.
5. Code and data on GitHub before publication (without the name of the creator, channel or indicator).
