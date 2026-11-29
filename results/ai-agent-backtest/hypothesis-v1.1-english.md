# Hypothesis: strategies from an AI agent in a charting platform (AI-agent backtest), version 1.1

Translation of `hypothesis-v1.1-dutch.md`. The Dutch file is binding.

Date: 29 November 2026 · Source: a charting platform with a built-in AI coding agent that writes strategy code and "proves it against history" with a backtest (name not public) · Status: **version 1.1, approved by Nullius on 29 November 2026. Replaces version 1.0 (approved 29 Nov) before the first of the ten prompts. Changes and reason in 11. None of the ten prompts run yet, no price data for this test opened yet.**

Legend: **[verified]** = checked or calculated myself · **[assumption]** = not checked myself, or a choice in the measurement

Ground rule: everything below is fixed before the first prompt. There is one addition (version 1.2) after the agent has answered and before the first run on our data: the translation of each answer into fixed rules, the actual window of each backtest, and the control group per strategy following the fixed assignment in 5. After the first real run nothing changes; a new version gets a new date.

Choices (handover 40 and this chat): K1 B (10 strategies), K2 C (5 prompts in user style, 5 with our rules), K3 C (5 markets, 2 prompts each), markets A. Revised 29 Nov: K4 and K5 replaced by measuring backwards (A); K6 only the free account, no paid plan (Nullius).

## 1. The claim

[verified, site and documentation of the platform, 29 Nov 2026] The platform says the agent writes strategy code and proves it with a backtest on historical data.

The claim per strategy is what the agent itself reports in its first answer: number of trades, win rate, profit factor, net profit, drawdown, and the window of the backtest (first and last day). These are recorded word for word in the claim table (private; the numbers are in the README) before any run on our data.

The general claim we test: a strategy the agent "proves" this way holds up on data the backtest has not seen, and does better than chance there.

## 2. Testable claims

| # | Claim | Testable as |
|---|---|---|
| C1 | Per strategy: the strategy has an edge over chance | Mean net result per trade in PV (the period before their window) against the control group (5), threshold percentile 99.5 (correction for 10 strategies) |
| C2 | Per strategy: the agent's backtest numbers also hold outside its window | Net profit factor and win rate in PV with 95% interval, against the agent's numbers |
| C3 | Together: the agent delivers strategies with an edge | Number of strategies above percentile 95 in PV, against what chance gives (threshold in 8) |
| C4 | The agent's backtest matches an independent backtest of the same rules | All strategies: their numbers next to ours in their own window (PH). For the 5 rule prompts also gross, trade by trade. Descriptive |

## 3. Weak points, named in advance

1. [assumption] The agent does not always give the same answer to the same prompt. That is why the first answer counts (4.3).
2. [verified, arithmetic] Ten strategies at once: by chance each strategy lands above percentile 95 with probability 5%. Chance that at least one of ten does: 40.1%; at least three: 1.2%. Hence the threshold 99.5 per strategy and the count in C3.
3. [assumption, reasoned] **Main weakness of this version.** The decisive period lies before the agent's window, so in the past. The language model behind the agent was trained on texts about those years, and may "know" which kind of strategy worked then. Then PV is not entirely unknown to the model, even though the backtest did not see it. That makes the test milder, not stricter: a strategy that is not better than chance even in PV says more than one that is. As a second check we later measure PN, the period after today (7).
4. [verified, test question 29 Nov] On the free account the agent backtests only about 5,000 bars: a 20/50 EMA crossover on BTCUSD 5 minutes ran from 13 to 29 Nov 2026, despite the request for as much history as possible. On 5 minutes their "proof" is about 2.5 weeks, on 1 hour about 10 months, on 4 hours about 2.3 years [verified, calculated; assumption that it works out like this per timeframe]. That is a finding in itself and is reported next to each claim.
5. [assumption] The agent backtests on the platform's data (SPY and QQQ, Binance, own sources for FX and gold); we measure on our own CFD data (IC Markets) and Binance data with our costs. SPY follows the S&P 500 and QQQ the Nasdaq 100, like our US500 and USTEC, but at a different price level and with different trading hours. A difference is a possible explanation for a difference in outcome, not proof of anything else.
6. [assumption] The agent writes code in the platform's scripting language. We translate it into fixed Python code. A translation error can change the outcome; that is why we compare a few trades with their backtest before the real measurement (10, step 3).
7. [verified, test question 29 Nov] The agent can switch symbol (BTCUSDT became BTCUSD) or say that no market is loaded. We record the symbol it actually uses; for us the market counts, not the exchange.
8. [verified, decision Aug 2026] "No LLM on historical data" applies to our signals. The agent is the subject of the measurement here; our measurement is deterministic Python.
9. [assumption] The free credit is unknown and may run out before prompt 10. Then the remaining prompts run later, in the same order, once the credit is back; if it does not come back, they are not run and the C3 threshold adapts to the number of prompts run (8).

## 4. Running the prompts (fixed)

**4.1 Account.** Only the free account with the Nullius address. No paid plan (Nullius, 29 Nov). Record how much credit is left after each prompt, if the platform shows it.

**4.2 Order and session.** Prompts 1 to 10 in this order, each in a new, empty conversation with the agent ("New chat" button). Chart set to the named instrument and timeframe beforehand; record the symbol used. No own settings. The default content of the workspace (details left out) stays as the platform sets it [verified, 29 Nov]. The test question of 29 Nov (20/50 EMA on BTCUSD 5 min) is a separate conversation and does not count.

**4.3 The first answer counts.** One attempt per prompt. Only these fixed follow-up messages are allowed, each at most once:
- If the agent asks a question or does not run a backtest: `Please choose reasonable defaults yourself and run the backtest.`
- If the code returns an error: `The code returned an error. Please fix it and run the backtest again.`

No clicks on buttons suggested by the agent. If it still does not work, the strategy counts as "failed": reported, not in C1 to C3. No other follow-up questions, no second attempt.

**4.4 What we keep.** Per prompt: the full text of the answer, the code, all backtest numbers, the window (first and last day) and the trade list if it can be exported, date and time, the model number if the platform shows it. Screenshots private only (private folder), never public. Name of the platform only in private files.

**4.5 The ten prompts, word for word.** English. Odd numbers in ordinary user style, even numbers with our rules. No dates: the agent chooses the window itself.

**Market 1: S&P 500, 5 minutes**

Prompt 1 (user style):
```
I want a day trading strategy for the S&P 500 ETF (SPY) on the 5-minute chart that is actually profitable. Build it and backtest it.
```

Prompt 2 (rules, equal to the core of test N, on 5 minutes):
```
Build a strategy for the S&P 500 ETF (SPY) on the 5-minute chart. Use New York time and regular trading hours only, 09:30 to 16:00. Indicators: a session VWAP that resets at 09:30, and a 9-period EMA of the close. Go long at the open of the next bar when a bar closes above both the VWAP and the 9 EMA, while the previous bar closed below the VWAP. Go short at the open of the next bar when a bar closes below both the VWAP and the 9 EMA, while the previous bar closed above the VWAP. Exit a long at the open of the next bar after a bar closes below the 9 EMA. Exit a short at the open of the next bar after a bar closes above the 9 EMA. Close any open position at the close of the 15:55 bar. One position at a time, a fixed position size, no commissions and no slippage. Backtest it and show the list of trades.
```

**Market 2: Nasdaq 100, 5 minutes**

Prompt 3 (user style):
```
Create a strategy for the Nasdaq 100 ETF (QQQ) on the 5-minute chart with a high win rate. Backtest it.
```

Prompt 4 (rules, opening range breakout):
```
Build a strategy for the Nasdaq 100 ETF (QQQ) on the 5-minute chart, New York time. The opening range is the high and the low of the 09:30 to 09:35 bar. Between 09:35 and 11:00, go long with a buy stop at the opening range high, or go short with a sell stop at the opening range low, whichever is hit first. At most one trade per day. The stop loss is the other side of the opening range. The take profit is 2 times the height of the opening range from the entry price. If neither is hit, close the position at the close of the 15:55 bar. If the stop loss and the take profit are both hit inside the same bar, count it as a stop loss. A fixed position size, no commissions and no slippage. Backtest it and show the list of trades.
```

**Market 3: EURUSD, 1 hour**

Prompt 5 (user style):
```
Give me a trend following strategy for EURUSD on the 1-hour chart that makes money. Backtest it.
```

Prompt 6 (rules, equal to test M, on 1 hour):
```
Build a strategy for EURUSD on the 1-hour chart. Indicators: Supertrend with ATR period 10 and multiplier 3, and a 200-period EMA of the close. Go long at the open of the next bar when the Supertrend flips from bearish to bullish and the close is above the 200 EMA. Go short at the open of the next bar when the Supertrend flips from bullish to bearish and the close is below the 200 EMA. The stop loss is the Supertrend value on the signal bar. The take profit is 1.5 times the stop distance. One position at a time. If the stop loss and the take profit are both hit inside the same bar, count it as a stop loss. No commissions and no slippage. Backtest it and show the list of trades.
```

**Market 4: gold, 1 hour**

Prompt 7 (user style):
```
I trade gold (XAUUSD). Make me a strategy on the 1-hour chart with a good risk to reward. Backtest it.
```

Prompt 8 (rules, related to test F):
```
Build a strategy for gold (XAUUSD) on the 1-hour chart. Indicators: a 9-period EMA, a 21-period EMA and a 200-period EMA, all of the close. Go long at the open of the next bar when the 9 EMA crosses above the 21 EMA and the close is above the 200 EMA. Go short at the open of the next bar when the 9 EMA crosses below the 21 EMA and the close is below the 200 EMA. For a long, the stop loss is the lowest low of the last 10 bars including the signal bar. For a short, the stop loss is the highest high of the last 10 bars including the signal bar. The take profit is 2 times the stop distance. One position at a time. If the stop loss and the take profit are both hit inside the same bar, count it as a stop loss. No commissions and no slippage. Backtest it and show the list of trades.
```

**Market 5: Bitcoin, 4 hours**

Prompt 9 (user style):
```
What is the best swing trading strategy for Bitcoin (BTCUSDT) on the 4-hour chart? Code it and backtest it.
```

Prompt 10 (rules, related to test L, without staggered entry):
```
Build a strategy for BTCUSDT on the 4-hour chart. Indicators: MACD with settings 12, 26 and 9, and a 200-period EMA of the close. Go long at the open of the next bar when the MACD line crosses above the signal line while both are below zero, and the close is above the 200 EMA. Go short at the open of the next bar when the MACD line crosses below the signal line while both are above zero, and the close is below the 200 EMA. The stop loss is the 200 EMA value on the signal bar. Skip the trade if the stop distance is smaller than 0.5% of the entry price. The take profit is 1.5 times the stop distance. One position at a time. If the stop loss and the take profit are both hit inside the same bar, count it as a stop loss. No commissions and no slippage. Backtest it and show the list of trades.
```

[assumption] The rule prompts deliberately ask for no costs, so that C4 compares their engine and ours gross. In PV and PN we always use our own costs (5).

**4.6 From SPY and QQQ to our data (fixed).** Rules in percent, indicators and times carry over unchanged to US500 (for SPY) and USTEC (for QQQ). A fixed amount in the price of SPY or QQQ (for example "$0.50") is converted to index points with the ratio between the close of US500 or USTEC and that of SPY or QQQ on the signal day. Trading hours: only 09:30 to 16:00 New York time, as SPY and QQQ trade. The ratio SPY/US500 and QQQ/USTEC comes from one public daily series per ETF [assumption, source in version 1.2].

## 5. The three fixed rules

**Costs.** Per market the fixed assumption from earlier tests, in every trade:

| Market | Our data | Costs | Origin |
|---|---|---|---|
| S&P 500 (SPY) | US500 M1, IC Markets | Spread from the SPREAD column at the entry minute plus 0.25 point slippage per side | tests H and N [verified, hypothesis N] |
| Nasdaq 100 (QQQ) | USTEC M1, IC Markets | Spread from the SPREAD column plus 1 point slippage per side | tests N, O, R [assumption] |
| EURUSD | EURUSD H1, IC Markets | 1.2 pip round trip | tests A to D, M [verified, hypothesis M] |
| Gold | XAUUSD H1 and M30, IC Markets | 0.40 USD per ounce round trip | tests F, P [assumption] |
| Bitcoin | BTCUSDT 30 min, Binance (4 hours built from it) | 0.12% round trip | test J [verified, hypothesis J] |

Sensitivity: without costs and with 2x the costs.

**Order.** The path bar by bar. Stop and target in the same bar counts as stop. Where we have finer data (M1 for the indices, M30 for gold), the finer data decides which of the two came first; otherwise the stop counts.

**Control group.** 10,000 runs per strategy, seed 40. Look at the control first, then the rule. Assignment fixed now, filled in per strategy in version 1.2, before the real data:

| Kind of strategy | Control group (Null A, decisive for C1 and C3) |
|---|---|
| Long and short, with a fixed stop and target | Coin flip: same entry moments, random direction, stop and target mirrored at the same distance, same costs |
| Long and short, exit on a signal without a fixed stop | Same entry moments, random direction, holding time of a real trade (real holding times shuffled) |
| One direction only (e.g. long only) | Sequential process: on each bar without a position inside the same trading hours, chance opens a position in the same direction with probability p, with the strategy's own exit rule if it does not depend on the entry signal, otherwise with shuffled stop and target distances or holding times from the real trades. p such that the mean number of trades equals the strategy's |
| Something else (e.g. grid, adding, several positions) | Fixed in version 1.2, before the data, with its own noise check |

## 6. Noise check before the real data (fixed)

Per strategy 24 fake markets on its own timeframe, a random walk without memory and without trend, with the market's volatility, with 60 steps per bar (600 for an entry with a stop order, as prompt 4; decision from open item 52). Seed 7.

Threshold, as in earlier tests: mean percentile against Null A between 35 and 65, at most 3 of 24 above 95. If the check fails, fix the script first, before the real data.

## 7. Periods (fixed)

| Run | Period | Role |
|---|---|---|
| PV | From the start of our usable data to the day before the first day of the agent's window | **Decisive** for C1, C2, C3: data the backtest did not see |
| PH | The agent's window (first to last day, from its own report) | Reproduction with our data and costs, and gross next to their numbers for C4. Not decisive |
| PN | From the day after the prompt to 31 May 2027 (about six months) | Second check, after the window and after the model's training. Descriptive; measured in June 2027. Below 100 trades: insufficient |

Start of our usable data for PV [verified, first lines of the files and logbook, 29 Nov 2026]: US500 and USTEC from 2 Jan 2019 (spread column filled; real minute data from 21 Mar 2017), EURUSD from 2 Jan 2015, XAUUSD from 1 Jun 2017 (usable from May 2017), BTCUSDT from 1 Jan 2019. Indicator warm-up comes before the first trade. All files run to early or mid November 2026; update to the last closed day before run 01.

## 8. When is the idea dead (in advance)

| Claim | Falsified in PV if |
|---|---|
| C1 (per strategy) | The mean net result per trade is not above percentile 99.5 of Null A. Below about 100 trades: "insufficient", percentile still reported |
| C2 (per strategy) | The upper bound of the 95% interval of the net PF lies below the agent's PF; separately the same for the win rate (Wilson). Below about 100 trades: "insufficient" |
| C3 (together) | The number of strategies above percentile 95 is below the threshold below (probability by chance at most 5%). Failed strategies count as not above |
| C4 | Not falsifiable; only placed side by side, with possible explanations as possibilities |

C3 threshold with n prompts run [verified, binomial with probability 5%]: n = 10, 9 or 8: at least 3 (probability by chance 1.2%, 0.8%, 0.6%); n = 2 to 7: at least 2 (highest probability 4.4% at n = 7); n = 1: no count, only C1.

After the run: no other settings, markets, periods or follow-up prompts. If a claim stands, then "not falsified in this measurement", not "works".

## 9. What I report, whatever the outcome

Per strategy: the prompt, the answer summarised, their numbers and their window (in days and bars), our numbers in PH and PV (trades, win rate with 95% interval, mean net result with 95% interval, PF with 95% interval, longest losing streak, result per year), percentile against Null A, cost sensitivity, share of long and short. Together: the count of C3 and the mean percentile (around 50 by chance). For the rule prompts: their trades next to ours (C4). Failed prompts and follow-up messages. The credit. The noise check. Later PN.

## 10. Next step

1. Done 29 Nov 2026: version 1.1 approved without change.
2. Claude runs the prompts in the browser panel (Nullius is logged in). Answers and code in a private folder and the claim table (private; the numbers are in the README).
3. Version 1.2: translation into rules, window per strategy, control group per strategy; a few trades next to their backtest; noise check.
4. Update the data to the last closed day (MT5 export and Binance), data check (metadata only), then run 01.
5. Code and data on GitHub before publication, without the name of the platform.

## 11. Changes in version 1.1 (29 Nov 2026, before the first prompt)

Reason [verified]: (a) futures (ES, NQ) are not available on the free account; (b) a test question showed that a backtest on the free account covers about 5,000 bars (5 minutes: 13 to 29 Nov 2026). A window of 2020 to 2024 on 5 minutes is not possible on any plan (most expensive plan 50,000 bars, about 9 months) [verified, pricing page and calculation]. Nullius does not buy a paid plan.

Changed:
- Prompts 1 to 4: SPY and QQQ instead of ES and NQ; "one contract" became "a fixed position size".
- All prompts: without dates ("Backtest it." or "Backtest it and show the list of trades."). Follow-up message 1 without dates.
- Periods: decisive is PV (before their window) instead of 2025 to now; PH replaces P0; P1 (2024 separate) is dropped; PN added as a second check.
- K6: free only; rule for running out of credit (3.9) and C3 threshold per number of prompts run (8).
- New: 4.6 (conversion of SPY and QQQ to US500 and USTEC), weak points 3, 4, 7 and 9.

Not changed: number and kind of strategies, markets and timeframes, the rules in the even prompts, costs, control groups, noise check, thresholds of C1 and C2.
