# Hypothesis: strategies from an AI agent in a charting platform (AI-agent backtest), version 1.2

Translation of `hypothesis-v1.2-dutch.md`. The Dutch file is binding.

Date: 29 November 2026 · Status: **approved by Nullius on 29 November 2026 with K1 A, K2 A, K3 A (see 7).** Addition to version 1.1 (approved 29 Nov), written after all ten prompts were run and **before any run on our price data**. No price file has been opened for this test yet [verified, this chat: only file names looked at].

Legend: **[verified]** = checked or calculated myself · **[assumption]** = not checked myself, or a choice in the measurement

Ground rule (from 1.1): version 1.2 fixes (a) the translation of each answer into fixed rules, (b) the window of each backtest, (c) the control group per strategy. Everything in 1.1 still applies unless stated otherwise below. After the first real run nothing changes; a new version gets a new date.

Sources: the claim table (private; the numbers are in the README), answers and code of the agent (private; code SHA equal to the platform) [verified, handover 41].

## 1. Principles of the translation

**1.1 Rule prompts (2, 4, 6, 8, 10): the text of the prompt is the rule.** The claim is: the agent built our rules and proved them. So we measure the rules from the prompt, not the code. Where the agent's code departs from the prompt, that goes in 4 as a possible explanation for C4, not as a rule.

**1.2 User prompts (1, 3, 7, 9): the agent's strategy is the rule**, with parameters and entry timing from its code and the intent from its own description. Choice K1 (see 7) decides what happens where code and description differ. Proposal A: intent. Quirks of the platform's engine (when an order fills inside a bar, state errors in the code) are not part of the strategy; they go in 4.

**1.3 Common to all strategies** [assumption, fixed choices]:
- Indicators as the platform defines them: EMA with a seed value as the platform does it (warm-up well before the first trade, at least 5x the longest period), RSI and ATR with Wilder's average (RMA), Bollinger with the population standard deviation, Supertrend as the platform defines it (ATR with RMA, bands held until a flip).
- "Next open" = open of the next bar in the same series.
- A stop that is already on the wrong side of the entry price at entry (because of a gap): skip the trade, it does not count. Expected to be rare; the number is reported.
- One position at a time. A signal while a position is open does not count.
- Fixed position size; result per trade in points (indices, gold), pips (EURUSD) and percent (BTC), and in R where a stop exists.

**1.4 Indices: SPY becomes US500, QQQ becomes USTEC (from 1.1, 4.6).**
- Only regular hours 09:30 to 16:00 New York time. 5-minute bars built from M1 (IC Markets), time conversion server time to New York as in tests N and R [assumption: the same function reused; comparison with the code of test N before run 01].
- Indicators over the RTH bars only (choice K3, proposal A), as a SPY chart with the regular session [assumption: the agent's chart was on regular hours; the trade lists of prompts 2 and 4 contain only times inside 09:30 to 16:00, verified].
- VWAP: (H+L+C)/3 weighted by tick volume, reset on the 09:30 bar. Known: USTEC tick volume has been flatter since April 2026 (open item 58); this also applies here, mostly in PH [verified earlier, effect here unknown].
- Conversion of dollar amounts is **not needed**: none of the four index strategies uses a fixed amount; everything is ATR, range or indicator [verified, code 1 to 4]. The ratio series from 1.1 (4.6) is dropped.
- Order inside a bar: M1 decides. Stop and target in the same minute counts as stop. In the entry minute only the stop counts (for a stop-order entry we do not know the order inside that minute) [assumption, conservative].

**1.5 Other markets.** EURUSD H1 (no finer data: stop and target in one bar = stop). Gold H1, order via M30. BTCUSDT 4 hours built from Binance 30 minutes (UTC, bars at 00, 04, 08, 12, 16, 20 hours as Binance), order via 30 minutes.

## 2. Windows and periods per strategy

Window = first to last day of the agent's backtest, from the backtest panel [verified, claim table], unless stated otherwise. PN for all: 30 Nov 2026 to 31 May 2027 (measured in June 2027).

| # | Market (ours) | Agent's window (= PH) | PV (decisive) | Note |
|---|---|---|---|---|
| 1 | US500 5m RTH | 28 Aug - 27 Nov 2026 | 2 Jan 2019 - 27 Aug 2026 | |
| 2 | US500 5m RTH | 27 Aug - 27 Nov 2026 | 2 Jan 2019 - 26 Aug 2026 | |
| 3 | USTEC 5m RTH | 28 Aug - 27 Nov 2026 | 2 Jan 2019 - 27 Aug 2026 | [assumption] The panel only gave the range of the trades (16 Sep - 24 Nov). Same market, timeframe and day as prompt 4 (4 minutes later), so the same 5,000-bar window taken |
| 4 | USTEC 5m RTH | 28 Aug - 27 Nov 2026 | 2 Jan 2019 - 27 Aug 2026 | |
| 5 | EURUSD 1h | - | - | Failed: no strategy, not measured |
| 6 | EURUSD H1 | 26 Feb - 25 Nov 2026 | 2 Jan 2015 - 25 Feb 2026 | |
| 7 | XAUUSD H1 | 24 Feb - 24 Nov 2026 | 1 Jun 2017 - 23 Feb 2026 | |
| 8 | XAUUSD H1 | 2 Mar - 25 Nov 2026 | 1 Jun 2017 - 1 Mar 2026 | |
| 9 | BTCUSDT 4h | 1 Oct 2024 - 27 Nov 2026 | 1 Jan 2019 - 30 Sep 2024 | |
| 10 | BTCUSDT 4h | 1 Oct 2024 - 27 Nov 2026 | 1 Jan 2019 - 30 Sep 2024 | [assumption] The panel only gave the single trade (11 Oct 2024). Same market and timeframe as prompt 9, so the same window taken |

Indicator warm-up may use the data before the start of PV; the first trade falls on or after the start of PV. PV ends on the day before the window: a trade that opens in PV may close in the window (does not happen intraday; rarely on H1 and 4 hours) [assumption].

Length of the window in bars [verified, calculated, rounded]: 5 minutes RTH about 3 months (about 64 trading days), 1 hour about 9 months, 4 hours about 26 months.

## 3. Rules per strategy

Each card: entry, exit, costs (from 1.1, 5), control group (from 1.1, 5), steps per bar in the noise check (from 1.1, 6).

### Strategy 1 · US500 5m · opening range 30 min + VWAP and EMA filter (user style)

- Opening range: highest high and lowest low of the bars 09:30 to 09:55 inclusive.
- Long signal: a bar opening between 10:00 and 15:25 closes above the range high while the previous bar did not close above it, and close > VWAP, and EMA 20 > EMA 50 (of the close). Short mirrored (below the range low, close < VWAP, EMA 20 < EMA 50).
- At most one trade per day. Entry at the open of the next bar.
- Stop: 1.25 x ATR(14) of the signal bar, measured from the entry price. Target: 1.5 x that distance from the entry price.
- Out at the close of the 15:55 bar if neither stop nor target was hit (choice K1 A, see 4).
- Control group: coin flip (same entry moments and prices, random direction, stop and target mirrored at the same distance, same exit at 15:55, same costs).
- Noise check: 60 steps per bar.

### Strategy 2 · US500 5m · VWAP + EMA 9 (rules, core of test N)

- Rules literally from prompt 2. Long signal: a bar closes above the VWAP and above EMA 9, while the previous bar closed below the VWAP (VWAP of that previous bar). Short mirrored.
- "Previous bar" = previous RTH bar, also yesterday's last bar for a signal on the 09:30 bar (choice K2, proposal A; the agent did the same, trades at "09:35" in its list [verified]).
- Entry at the open of the next bar. No entry on a signal from the 15:55 bar.
- Exit long: at the open of the next bar after a bar closes below EMA 9; short mirrored. Always out at the close of the 15:55 bar (an entry at the 15:55 open also closes there).
- An entry cannot be at the same open as an exit: a new signal only counts on a bar at whose close no position is open any more [assumption, the prompt says "one position at a time", equal to the code].
- Control group: same entry moments, random direction, holding time in bars shuffled from the real trades; if the holding time reaches past 15:55, out at the close of the 15:55 bar. Same costs.
- Noise check: 60 steps per bar.

### Strategy 3 · USTEC 5m · Bollinger re-entry + RSI(2) "high win rate" (user style)

- Indicators: Bollinger 20, 2 (SMA, population sd), EMA 50, VWAP, RSI(2), ATR(14).
- Long signal: a bar opening between 09:45 and 15:40, close > EMA 50, close < VWAP, close crosses above the lower band (previous close at or below the previous lower band), RSI(2) < 40. Short mirrored: close < EMA 50, close > VWAP, close crosses below the upper band, RSI(2) > 60.
- Entry **at the close of the signal bar** (the code fills on the close: setting "orders on close") [verified, code].
- Target 0.75 x ATR(14) of the signal bar from the entry price; stop 1.5 x ATR(14).
- No entry on or after the 15:55 bar; out at the close of the 15:55 bar.
- Control group: coin flip (mirrored, same distances).
- Noise check: 60 steps per bar.

### Strategy 4 · USTEC 5m · opening range 5 min, 2x target (rules)

- Rules literally from prompt 4. Range = high and low of the 09:30 bar. From 09:35 to 11:00 a buy stop at the range high and a sell stop at the range low; the first one hit counts (order via M1; if one minute hits both, no trade that day [assumption, direction unknown; number reported]).
- Entry price: the stop level, or the open of the minute if it is already beyond it.
- Stop: the other side of the range. Target: 2 x the range height from the entry price. Out at the close of the 15:55 bar.
- At most one trade per day. Range of height 0: no trade.
- Control group: coin flip (same entry moment and price, random direction, stop and target at the same distance mirrored).
- Noise check: **600 steps per bar** (entry with a stop order, decision open item 52).

### Strategy 6 · EURUSD H1 · Supertrend 10, 3 + EMA 200 (rules, test M)

- Rules literally from prompt 6. Long: Supertrend flips from bearish to bullish and close > EMA 200; entry at the next open. Short mirrored.
- Stop: Supertrend value on the signal bar. Target: 1.5 x the stop distance from the entry price.
- Control group: coin flip. Noise check: 60 steps per bar.

### Strategy 7 · XAUUSD H1 · trend pullback EMA 20/50/200 + RSI (user style)

- Long: close > EMA 200, EMA 50 > EMA 200, RSI(14) > 50, and close crosses above EMA 20. Short mirrored (RSI < 50, crosses below EMA 20). Entry at the next open.
- Stop: 1.5 x ATR(14) of the signal bar from the entry price. Target: 2 x that distance.
- Stop and target apply from the entry bar (K1 A; in the code only from the bar after, see 4).
- Control group: coin flip. Noise check: 60 steps per bar.

### Strategy 8 · XAUUSD H1 · EMA 9/21 + EMA 200, swing stop, 2R (rules, related to test F)

- Rules literally from prompt 8. Long: EMA 9 crosses above EMA 21 and close > EMA 200; entry at the next open. Short mirrored.
- Stop long: lowest low of the last 10 bars including the signal bar; short: highest high. Target: 2 x the stop distance from the entry price.
- Control group: coin flip. Noise check: 60 steps per bar.

### Strategy 9 · BTCUSDT 4h · breakout 20 bars + EMA 50/200 (user style)

- Long: EMA 50 > EMA 200, close > EMA 50, and close crosses above the highest high of the 20 bars before the current one. Short mirrored (lowest low). Entry at the next open.
- Stop: 2.5 x ATR(14) of the signal bar from the entry price. Target: 4 x ATR(14).
- Stop and target apply from the entry bar (K1 A).
- Control group: coin flip. Noise check: 60 steps per bar.

### Strategy 10 · BTCUSDT 4h · MACD 12/26/9 + EMA 200 (rules, related to test L)

- Rules literally from prompt 10. Long: MACD line crosses above the signal line while both are below zero, and close > EMA 200; entry at the next open. Short mirrored (both above zero, close < EMA 200).
- Stop: EMA 200 on the signal bar. Skip if the stop distance is smaller than 0.5% of the entry price. Target: 1.5 x the stop distance.
- Control group: coin flip. Noise check: 60 steps per bar.

### Summary of control groups [verified, assignment following 1.1, 5]

| Kind | Strategies |
|---|---|
| Long and short, fixed stop and target: coin flip | 1, 3, 4, 6, 7, 8, 9, 10 |
| Long and short, exit on a signal: shuffled holding time | 2 |
| One direction or something else | none |

## 4. Differences between code and rules (for C4, possible explanations)

Read in the code, not tested on the platform. Everything below is **[assumption]**: my reading of how the platform's engine runs this code. It changes nothing in PV, because PV uses the rules from 3.

| # | What the code does | Possible effect in their backtest |
|---|---|---|
| 1 | Exit at 15:55 with a close order without immediate execution, filled at the next open | On a chart with regular hours only, that order fills at the open of the next day: positions then stay open overnight. The agent itself wrote "aims to exit before the close" |
| 1 | Stop and target in the entry bar calculated from the close of the signal bar, afterwards from the entry price | Small shift in the first bar |
| 2 | No substantive difference found | |
| 3 | VWAP via the built-in function (reset on the chart's day change) | On a chart with extended hours the pre-market counts |
| 4 | Order of stop and target inside a bar via the engine's OHLC model | Reported by the agent itself: stop first not guaranteed [verified, answer 4] |
| 6 | A signal only counts if the bar before it was also without a position | A signal right after an exit is lost: fewer trades than the prompt |
| 6, 8, 10 | Stop first inside a bar not guaranteed | Reported by the agent for 6, 8 and 10 [verified, answers] |
| 7, 9 | Stop and target only set after the close of the entry bar | No stop or target in the entry bar itself |
| 8 | Stop and target are only cleared when the position is closed one bar later | If a trade opens and closes in the same bar, the next trade can inherit the old stop and target |
| 10 | After a refused entry (stop too close) the pending stop is not cleared if the position opens and closes in the same bar; new entries require an empty pending stop | After the first refused entry no more trades. Fits one trade in about 26 months |

## 5. Translation check and noise check (before the decisive run)

**5.1 Synthetic first.** Each script first runs on fake data and the noise check from 1.1 (6): 24 fake markets per strategy, seed 7, steps per bar as in 3, length equal to PV in bars, volatility per step from the market, for the indices sessions from 09:30 to 16:00 with a fixed tick volume per step and a fixed median spread [assumption]. Threshold: mean percentile against the control group between 35 and 65, at most 3 of 24 above 95. If a strategy fails, fix the script first.

**5.2 Translation check in PH, after approval of 1.2.** For 2 and 4 (trade lists of 50 trades [verified, answers]) we put our trades in PH next to theirs: date, direction, time of entry and exit. Prices differ (US500 and USTEC against SPY and QQQ). Purpose: find translation errors. Only fixing code that departs from the rules in this document is allowed, every fix logged with its reason. **Changing rules is not allowed.** PV is only run after this check.

**5.3 Then run 01**: PV and PH for the nine valid strategies, control first.

## 6. Other fixed points

- C3: n = 10 prompts run, threshold at least 3 of 10 above percentile 95 (probability by chance 1.2%) [verified, 1.1 table 8]. Strategy 5 counts as not above.
- C2 for strategy 10: the agent gave 1 trade, 100% win, PF without losses (panel showed 0.000). PF is then not defined: C2 for PF "not testable", only the win rate is tested [assumption, choice].
- C2 for strategy 3 (5 trades) and 10 (1 trade): the claim itself rests on very few trades; that is stated next to the outcome.
- Data: before run 01 update to at least 27 Nov 2026 (needed for PH): MT5 export US500 M1, USTEC M1, EURUSD H1, XAUUSD H1 and M30 (Nullius), BTCUSDT 30 minutes from Binance (Claude). Data check on metadata only.

## 7. Choices for Nullius

| | A (proposal) | B |
|---|---|---|
| **K1** User prompts 1, 3, 7, 9: where code and description differ | **Intent**: the described strategy with the parameters and entry timing from the code; quirks of the engine (overnight holding in 1, no stop in the entry bar in 7 and 9) not. Stricter for the idea, fairer to the strategy itself | **Literal**: the code as the engine runs it (by my reading), with overnight holding and without a stop in the entry bar. Closer to their backtest, but depends on assumptions about the engine |
| **K2** Strategy 2: signal on the 09:30 bar with yesterday's last bar as "previous bar" | **Allow**: literally the prompt, and the agent did it this way (trades at 09:35). Keeps the translation check clean | **Do not allow**: only inside the same day. Closer to the spirit of a VWAP that restarts at 09:30 |
| **K3** Indices: indicators over which bars | **RTH bars only**, as a SPY chart on regular hours | **All CFD bars** (almost 24 hours), VWAP from 09:30. Other EMA and ATR values than on SPY |

Both B variants of K1 and K2 can be run additionally in PH for C4 (descriptive), not in PV.

## 8. Next step

1. Done 29 Nov 2026: K1 A, K2 A, K3 A chosen, 1.2 approved.
2. Claude writes the scripts (Python, deterministic), synthetic test and noise check (5.1).
3. Update the data (6), translation check in PH (5.2), run 01 on PV and PH.
4. Code and data on GitHub before publication, without the name of the platform.
