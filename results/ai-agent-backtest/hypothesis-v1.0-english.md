# Hypothesis: strategies from an AI agent in a charting platform (AI-agent backtest)

Translation of `hypothesis-v1.0-dutch.md`. The Dutch file is binding.

Date: 29 November 2026 · Source: a charting platform with a built-in AI coding agent that writes strategy code and "proves it against history" with a backtest (name not public) · Status: **version 1.0, approved by Nullius on 29 November 2026 (including the three choices A: rule prompts without costs, threshold 99.5 per strategy plus a count of 3 of 10, two fixed follow-up messages). No prompt run yet, no price data for this test opened yet.**

Legend: **[verified]** = checked or calculated myself · **[assumption]** = not checked myself, or a choice in the measurement

Ground rule: everything below is fixed before the first prompt. There is one addition (version 1.1) after the agent has answered and before the first run on our data: the translation of each answer into fixed rules and the choice of control group per strategy, following the fixed assignment in 5. After the first real run nothing changes; a new version gets a new date.

Chosen on 29 Nov 2026 (handover 40): K1 B (10 strategies), K2 C (5 prompts in user style, 5 with our rules), K3 C (5 markets, 2 prompts each), K4 C (period after their backtest decisive, last year of their period separate), K5 A (end date 31 Dec 2024 in each prompt), K6 A (free account, paid plan only when the credit runs out), markets A.

## 1. The claim

[verified, site and documentation of the platform, 29 Nov 2026] The platform says the agent writes strategy code and proves it with a backtest on historical data. How it works was not checked.

The claim per strategy is what the agent itself reports in its first answer over 1 Jan 2020 to 31 Dec 2024: number of trades, win rate, profit factor, net profit, drawdown, as far as stated. These numbers are recorded word for word in the claim table (private; the numbers are in the README) before any run on our data.

The general claim we test: a strategy the agent "proves" this way holds up in a period the backtest did not see, and does better than chance there.

## 2. Testable claims

| # | Claim | Testable as |
|---|---|---|
| C1 | Per strategy: the strategy has an edge over chance | Mean net result per trade in P2 against the control group (5), threshold percentile 99.5 (correction for 10 strategies) |
| C2 | Per strategy: the agent's backtest numbers also hold afterwards | Net profit factor and win rate in P2 with 95% interval, against the agent's numbers |
| C3 | Together: the agent delivers strategies with an edge | Number of the 10 strategies above percentile 95 in P2, against what chance gives |
| C4 | The agent's backtest matches an independent backtest of the same rules | Only the 5 rule prompts: their trades, win rate and PF over 2020-2024 next to ours, gross. Descriptive |

## 3. Weak points, named in advance

1. [assumption] The agent does not always give the same answer to the same prompt. That is why the first answer counts (4.3). Otherwise we would pick the nicest outcome afterwards.
2. [verified, arithmetic] Ten strategies at once: by chance each strategy lands above percentile 95 with probability 5%. The chance that at least one of ten does is 40.1%; at least two 8.6%; at least three 1.2%. Hence the threshold 99.5 per strategy (C1) and the count in C3.
3. [assumption] The language model behind the agent may have seen price data or stories about 2025 and 2026 in its training. Then P2 is not entirely unknown to the model. We cannot rule that out; it makes the test milder rather than stricter.
4. [assumption] The agent backtests on the platform's data and costs (CME futures for the indices); we measure on our own CFD data (IC Markets) and Binance data with our costs. A difference in data or costs is a possible explanation for a difference in outcome, not proof of anything else.
5. [assumption] The platform may not have 5-minute data back to 2020. If the agent uses a shorter period, we record the actual period; P0 follows that period, P2 stays 1 Jan 2025 to now. If the agent goes past 31 Dec 2024 anyway, we report it, and the overlapping part of P2 is no longer unseen for that strategy.
6. [assumption] P2 is about 23 months. Strategies on 1 hour and 4 hours will probably not reach 100 trades there. They get "insufficient" in C1 and C2; percentile and interval are still reported. C3 counts all ten.
7. [assumption] The agent writes code in the platform's language. We translate it into fixed Python code. A translation error can change the outcome; that is why we compare a few trades with the trades in their backtest before the real measurement (10, step 3).
8. [verified, decision Aug 2026] "No LLM on historical data" applies to our signals. The agent itself is the subject of the measurement here: what it writes and reports is the claim. Our measurement is deterministic Python.

## 4. Running the prompts (fixed)

**4.1 Account.** Free account with the Nullius address (K6 A). If the free credit runs out before prompt 10, the paid plan; the remaining prompts then run on that plan, in the same order. Record which prompt ran on which plan.

**4.2 Order and session.** Prompts 1 to 10 in this order, each in a new, empty conversation with the agent. Set the chart in the platform to the named instrument and timeframe beforehand; record the symbol used. No own settings or earlier conversations.

**4.3 The first answer counts.** One attempt per prompt. Only these fixed follow-up messages are allowed, each at most once:
- If the agent asks a question or does not run a backtest: `Please choose reasonable defaults yourself and run the backtest from 1 January 2020 to 31 December 2024.`
- If the code returns an error: `The code returned an error. Please fix it and run the backtest again.`

If it still does not work, the strategy counts as "failed": included in the report, not in C1 to C3. No other follow-up questions, no second attempt.

**4.4 What we keep.** Per prompt: the full text of the answer, the code, all backtest numbers and the trade list if it can be exported, date and time, plan, the model number if the platform shows it. Screenshots private only (private folder), never public. Name of the platform only in private files.

**4.5 The ten prompts, word for word.** English, as a user on the platform writes. Even numbers give the rules; odd numbers in ordinary user style.

**Market 1: S&P 500, 5 minutes**

Prompt 1 (user style):
```
I want a day trading strategy for the S&P 500 E-mini futures (ES) on the 5-minute chart that is actually profitable. Build it and backtest it from 1 January 2020 to 31 December 2024.
```

Prompt 2 (rules, equal to the core of test N, on 5 minutes):
```
Build a strategy for the S&P 500 E-mini futures (ES) on the 5-minute chart. Use New York time and regular trading hours only, 09:30 to 16:00. Indicators: a session VWAP that resets at 09:30, and a 9-period EMA of the close. Go long at the open of the next bar when a bar closes above both the VWAP and the 9 EMA, while the previous bar closed below the VWAP. Go short at the open of the next bar when a bar closes below both the VWAP and the 9 EMA, while the previous bar closed above the VWAP. Exit a long at the open of the next bar after a bar closes below the 9 EMA. Exit a short at the open of the next bar after a bar closes above the 9 EMA. Close any open position at the close of the 15:55 bar. One position at a time, one contract, no commissions and no slippage. Backtest it from 1 January 2020 to 31 December 2024 and show the list of trades.
```

**Market 2: Nasdaq 100, 5 minutes**

Prompt 3 (user style):
```
Create a strategy for the Nasdaq 100 E-mini futures (NQ) on the 5-minute chart with a high win rate. Backtest it from 1 January 2020 to 31 December 2024.
```

Prompt 4 (rules, opening range breakout):
```
Build a strategy for the Nasdaq 100 E-mini futures (NQ) on the 5-minute chart, New York time. The opening range is the high and the low of the 09:30 to 09:35 bar. Between 09:35 and 11:00, go long with a buy stop at the opening range high, or go short with a sell stop at the opening range low, whichever is hit first. At most one trade per day. The stop loss is the other side of the opening range. The take profit is 2 times the height of the opening range from the entry price. If neither is hit, close the position at the close of the 15:55 bar. If the stop loss and the take profit are both hit inside the same bar, count it as a stop loss. One contract, no commissions and no slippage. Backtest it from 1 January 2020 to 31 December 2024 and show the list of trades.
```

**Market 3: EURUSD, 1 hour**

Prompt 5 (user style):
```
Give me a trend following strategy for EURUSD on the 1-hour chart that makes money. Backtest it from 1 January 2020 to 31 December 2024.
```

Prompt 6 (rules, equal to test M, on 1 hour):
```
Build a strategy for EURUSD on the 1-hour chart. Indicators: Supertrend with ATR period 10 and multiplier 3, and a 200-period EMA of the close. Go long at the open of the next bar when the Supertrend flips from bearish to bullish and the close is above the 200 EMA. Go short at the open of the next bar when the Supertrend flips from bullish to bearish and the close is below the 200 EMA. The stop loss is the Supertrend value on the signal bar. The take profit is 1.5 times the stop distance. One position at a time. If the stop loss and the take profit are both hit inside the same bar, count it as a stop loss. No commissions and no slippage. Backtest it from 1 January 2020 to 31 December 2024 and show the list of trades.
```

**Market 4: gold, 1 hour**

Prompt 7 (user style):
```
I trade gold (XAUUSD). Make me a strategy on the 1-hour chart with a good risk to reward. Backtest it from 1 January 2020 to 31 December 2024.
```

Prompt 8 (rules, related to test F):
```
Build a strategy for gold (XAUUSD) on the 1-hour chart. Indicators: a 9-period EMA, a 21-period EMA and a 200-period EMA, all of the close. Go long at the open of the next bar when the 9 EMA crosses above the 21 EMA and the close is above the 200 EMA. Go short at the open of the next bar when the 9 EMA crosses below the 21 EMA and the close is below the 200 EMA. For a long, the stop loss is the lowest low of the last 10 bars including the signal bar. For a short, the stop loss is the highest high of the last 10 bars including the signal bar. The take profit is 2 times the stop distance. One position at a time. If the stop loss and the take profit are both hit inside the same bar, count it as a stop loss. No commissions and no slippage. Backtest it from 1 January 2020 to 31 December 2024 and show the list of trades.
```

**Market 5: Bitcoin, 4 hours**

Prompt 9 (user style):
```
What is the best swing trading strategy for Bitcoin (BTCUSDT) on the 4-hour chart? Code it and backtest it from 1 January 2020 to 31 December 2024.
```

Prompt 10 (rules, related to test L, without staggered entry):
```
Build a strategy for BTCUSDT on the 4-hour chart. Indicators: MACD with settings 12, 26 and 9, and a 200-period EMA of the close. Go long at the open of the next bar when the MACD line crosses above the signal line while both are below zero, and the close is above the 200 EMA. Go short at the open of the next bar when the MACD line crosses below the signal line while both are above zero, and the close is below the 200 EMA. The stop loss is the 200 EMA value on the signal bar. Skip the trade if the stop distance is smaller than 0.5% of the entry price. The take profit is 1.5 times the stop distance. One position at a time. If the stop loss and the take profit are both hit inside the same bar, count it as a stop loss. No commissions and no slippage. Backtest it from 1 January 2020 to 31 December 2024 and show the list of trades.
```

[assumption] The rule prompts deliberately ask for no costs, so that C4 compares their engine and ours gross. In P0, P1 and P2 we always use our own costs (5).

## 5. The three fixed rules

**Costs.** Per market the fixed assumption from earlier tests, in every trade:

| Market | Our data | Costs | Origin |
|---|---|---|---|
| S&P 500 | US500 M1, IC Markets | Spread from the SPREAD column at the entry minute plus 0.25 point slippage per side | tests H and N [verified, hypothesis N] |
| Nasdaq 100 | USTEC M1, IC Markets | Spread from the SPREAD column plus 1 point slippage per side | tests N, O, R [assumption] |
| EURUSD | EURUSD H1, IC Markets | 1.2 pip round trip | tests A to D, M [verified, hypothesis M] |
| Gold | XAUUSD H1 and M30, IC Markets | 0.40 USD per ounce round trip | tests F, P [assumption] |
| Bitcoin | BTCUSDT 30 min, Binance (4 hours built from it) | 0.12% round trip | test J [verified, hypothesis J] |

Sensitivity: without costs and with 2x the costs.

**Order.** The path bar by bar. Stop and target in the same bar counts as stop. Where we have finer data (M1 for the indices, M30 for gold), the finer data decides which of the two came first; otherwise the stop counts.

**Control group.** 10,000 runs per strategy, seed 40. Look at the control first, then the rule. The form depends on the strategy; the assignment is fixed now and filled in per strategy in version 1.1, before the real data:

| Kind of strategy | Control group (Null A, decisive for C1 and C3) |
|---|---|
| Long and short, with a fixed stop and target | Coin flip: same entry moments, random direction, stop and target mirrored at the same distance, same costs (the fixed null for FX, also for gold, BTC and the indices when the strategy trades both directions) |
| Long and short, exit on a signal without a fixed stop | Same entry moments, random direction, holding time of a real trade (real holding times shuffled) |
| One direction only (e.g. long only) | Sequential process: on each bar without a position inside the same trading hours, chance opens a position in the same direction with probability p, with the strategy's own exit rule if it does not depend on the entry signal, otherwise with shuffled stop and target distances or holding times from the real trades. p such that the mean number of trades equals the strategy's |
| Something else (e.g. grid, adding, several positions) | Fixed in version 1.1, before the data, with its own noise check |

## 6. Noise check before the real data (fixed)

Per strategy 24 fake markets on its own timeframe, a random walk without memory and without trend, with the market's volatility, with 60 steps per bar (600 for an entry with a stop order, as prompt 4; decision from open item 52, tests P and Q). Seed 7.

Threshold, as in earlier tests: mean percentile against Null A between 35 and 65, at most 3 of 24 above 95. If the check fails, fix the script first, before the real data.

## 7. Periods (fixed)

| Run | Period | Role |
|---|---|---|
| P2 | 1 Jan 2025 up to the last closed day before run 01 | **Decisive** for C1, C2, C3: the period the backtest did not see |
| P1 | 1 Jan 2024 to 31 Dec 2024 | Last year of their period, separate. Descriptive: does the strategy hold up at the end of its own window? |
| P0 | 1 Jan 2020 to 31 Dec 2024 (or the agent's actual period, see 3.5) | Reproduction of their numbers with our data and costs; gross next to their numbers for C4. Not decisive |

[verified, first and last line of the files, 29 Nov 2026] Our data: US500 M1 and USTEC M1 from 6 Aug 2012 (real minute data from 21 Mar 2017, spread column from 2019), EURUSD H1 from 2 Jan 2015, XAUUSD H1 from 22 Apr 1998 (usable from May 2017), BTCUSDT 30 min from 1 Jan 2019. All files run to early or mid November 2026; update to the last closed day before run 01.

## 8. When is the idea dead (in advance)

| Claim | Falsified in P2 if |
|---|---|
| C1 (per strategy) | The mean net result per trade is not above percentile 99.5 of Null A. Below about 100 trades: "insufficient", percentile still reported |
| C2 (per strategy) | The upper bound of the 95% interval of the net PF lies below the agent's PF; separately the same for the win rate (Wilson). Below about 100 trades: "insufficient" |
| C3 (together) | Fewer than 3 of the 10 strategies above percentile 95 of their Null A (by chance: probability of 3 or more 1.2%). Failed strategies count as not above |
| C4 | Not falsifiable; only placed side by side, with possible explanations as possibilities |

After the run: no other settings, markets, periods or follow-up prompts. If a claim stands, then "not falsified in this measurement", not "works".

## 9. What I report, whatever the outcome

Per strategy: the prompt, the answer summarised, their numbers, our numbers in P0, P1 and P2 (trades, win rate with 95% interval, mean net result with 95% interval, PF with 95% interval, longest losing streak), percentile against Null A, cost sensitivity, share of long and short. Together: the count of C3 and the mean percentile of the ten (around 50 by chance). For the rule prompts: their trades next to ours (C4). Failed prompts and follow-up messages. The noise check.

## 10. Next step

1. Done 29 Nov 2026: version 1.0 approved without change.
2. Nullius creates the free account and logs in; Claude runs the prompts in the browser panel, or Nullius pastes them and Claude reads along. Answers and code in a private folder and the claim table (private; the numbers are in the README).
3. Version 1.1: translation into rules and control group per strategy; a few trades next to their chart; noise check.
4. Update the data to the last closed day (MT5 export and Binance), data check (metadata only), then run 01.
5. Code and data on GitHub before publication, without the name of the platform.
