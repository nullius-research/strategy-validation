# Strategies "proven" by an AI agent: results

A charting platform offers a built-in AI coding agent that writes strategy code and, in the platform's words, proves it against history with a backtest. We gave the agent ten prompts on a free account (29 November 2026): five markets, two prompts each. Odd prompts ask in ordinary user style ("a day trading strategy ... that is actually profitable"); even prompts give our own fixed rules from earlier tests. The first answer counted. Nine prompts produced a backtest; one (EURUSD, user style) did not.

On the free account each backtest covered roughly the last 5,000 bars: about 3 months on 5 minutes, 9 months on 1 hour and 26 months on 4 hours. We then ran the same nine strategies on the years **before** each window, which the backtest did not see (PV, decisive), against a control group, with costs.

The hypothesis was written and fixed before the first prompt and before any price data was opened: `hypothesis-v1.0-dutch.md`, then v1.1 (before the first prompt), v1.2 (rules per strategy, after the prompts, before any price data) and v1.3 (after the noise check, before any price data). The Dutch files are binding; the `-english` files are translations. In the public Dutch files, references that would identify the platform were replaced (its name, plan names, default workspace content, its scripting language and function names); nothing else changed.

**Result in one line:** none of the nine strategies beat chance in PV. 0 of 10 prompts above percentile 95 (at least 3 needed), mean percentile 52.8.

## The claims of the agent (its own window, its own report)

| # | Market | Prompt | Agent's window | Trades | Win rate | Profit factor | Costs in its backtest |
|---|---|---|---|---|---|---|---|
| 1 | SPY 5m | user style | 28 Aug - 27 Nov 2026 | 47 | 53.19% | 1.383 | commission and slippage |
| 2 | SPY 5m | rules (VWAP + EMA 9) | 27 Aug - 27 Nov 2026 | 213 | 35.21% | 1.282 | none, as asked |
| 3 | QQQ 5m | user style ("high win rate") | trades 16 Sep - 24 Nov 2026 | 5 | 40% | 0.349 | commission and slippage |
| 4 | QQQ 5m | rules (5-minute opening range) | 28 Aug - 27 Nov 2026 | 58 | 29.31% | 0.796 | none, as asked |
| 5 | EURUSD 1h | user style | - | - | - | - | no backtest (failed) |
| 6 | EURUSD 1h | rules (Supertrend + EMA 200) | 26 Feb - 25 Nov 2026 | 45 | 26.67% | 0.590 | none, as asked |
| 7 | XAUUSD 1h | user style ("good risk to reward") | 24 Feb - 24 Nov 2026 | 87 | 28.74% | 0.673 | commission and slippage |
| 8 | XAUUSD 1h | rules (EMA 9/21 + EMA 200, 2R) | 2 Mar - 25 Nov 2026 | 43 | 37.21% | 1.586 | none, as asked |
| 9 | BTCUSDT 4h | user style ("best swing strategy") | 1 Oct 2024 - 27 Nov 2026 | 93 | 40.86% | 0.983 | commission and slippage |
| 10 | BTCUSDT 4h | rules (MACD + EMA 200) | 11 Oct 2024 (only trade) | 1 | 100% | not defined | none, as asked |

Four of the nine backtests were profitable by the agent's own numbers (1, 2, 8 and the single trade of 10). In several answers the agent itself said the result was weak evidence (prompt 1: no separate test period; prompt 3: 5 trades prove nothing) or that its engine could not guarantee "stop first" when stop and target fall in one bar (prompts 4, 6, 8, 10).

The prompts are in the hypothesis (v1.1 section 4.5), word for word. The agent's answers and code are kept privately and are not published.

## Rules, data and costs

| | |
|---|---|
| Scripts | `ai-agent-backtest/aab.py` (rules, path simulation, control groups, noise check, self-test) and `ai-agent-backtest/aab_real.py` (reading the data, periods, report). Need numpy and pandas |
| Rules per strategy | Hypothesis v1.2 section 3 and v1.3 section 2.1. Rule prompts: the prompt text is the rule. User prompts: the agent's strategy with the parameters from its code and the intent from its description (choice K1 A) |
| Data | US500 and USTEC M1, EURUSD H1, XAUUSD H1 and M30 (IC Markets, MT5 export to 27 Nov 2026); BTCUSDT 30 minutes from data.binance.vision (to 28 Nov 2026, each file checked against Binance's checksum). SPY and QQQ prompts are measured on US500 and USTEC, regular hours 09:30 to 16:00 New York, indicators over regular-hours bars only |
| Order inside a bar | Path bar by bar; the finer series decides (M1 for the indices, M30 for gold, 30 minutes for BTC). Stop and target in one fine bar counts as stop |
| Costs | US500: spread at the entry minute plus 0.25 point slippage per side. USTEC: spread plus 1 point per side. EURUSD 1.2 pip round trip. Gold 0.40 USD per ounce round trip. BTC 0.12% round trip. Sensitivity at 0x and 2x |
| Control group (Null A) | 10,000 runs, seed 40. Strategies with a fixed stop and target: coin flip on the direction at the same entries, stop and target mirrored. Strategy 2 (exit on a signal): random direction, holding times of the real trades shuffled |
| Thresholds | C1 percentile 99.5 per strategy (corrected for 10 strategies). C3 at least 3 of 10 prompts above percentile 95 (probability by chance 1.2%). Below 100 trades: insufficient |
| Intervals | Win rate: Wilson. Mean net per trade: bootstrap over days. Profit factor: bootstrap over trades. 10,000 resamples, seed 40 |
| Run | Run 1 of 1, 29 November 2026 |

The prices are not in this repository. `datacontrole_aab.txt` shows the metadata check (counts, gaps, time zone, no prices); `btc_fetch.txt` the BTC download log.

## Self-test, noise check and translation check first

Self-test (`selftest.txt`, passed, 15 of 15): stop and target in one minute, entry minute, gaps through the stop, end of day, strategy 4 fills, indicators against plain loops.

Noise check v1.2 (`ruis_v1.2.txt`, 24 fake markets per strategy, seed 7): strategy 4 failed (percentile 74.0) because filling exactly at the level of a buy stop gave the rule a gift the mirrored control did not get; strategy 7 failed narrowly on the count (4 of 24 above 95) with no error found. v1.3 changed the fill of strategy 4 to the close of the touching minute (`ruis_s4_vulA.txt`: 54.2) and moved the check to 100 fake markets with a limit of 10 above 95. Noise check v1.3 (`ruis_v1.3.txt`): **all nine passed**, strategy 7 exactly at the limit (10 of 100).

Translation check in the agent's window, before the decisive run (`translation_check_PH.txt`): strategy 4, 48 of the agent's last 50 trades have the same entry bar and direction in our data, 41 also the same exit bar. Strategy 2, 30 of 50 the same entry bar, 28 identical; most others enter one bar earlier with the same exit, which fits a VWAP weighted by tick volume on US500 instead of real volume on SPY (assumption). No translation error found; no code changed.

## Result in PV, the years before each window (decisive)

Control first: the coin flip loses about the costs on average, as expected (for example strategy 1: −0.83 point per trade).

| # | Market | PV | Trades | Win rate net (95%) | Profit factor net (95%) | Mean net per trade (95%) | Percentile vs control |
|---|---|---|---|---|---|---|---|
| 1 | US500 5m | 2 Jan 2019 - 27 Aug 2026 | 1,464 | 40.2% (37.7-42.8) | 0.886 (0.784-0.999) | −0.60 pt (−1.19 to −0.02) | 80.7 |
| 2 | US500 5m | 2 Jan 2019 - 26 Aug 2026 | 6,670 | 31.3% (30.2-32.4) | 0.815 (0.749-0.884) | −0.77 pt (−1.06 to −0.47) | 56.8 |
| 3 | USTEC 5m | 2 Jan 2019 - 27 Aug 2026 | 117 | 66.7% (57.7-74.6) | 0.875 (0.563-1.383) | −1.69 pt (−7.34 to +3.93) | 33.2 |
| 4 | USTEC 5m | 2 Jan 2019 - 27 Aug 2026 | 1,900 | 35.5% (33.4-37.7) | 0.923 (0.826-1.028) | −2.68 pt (−6.23 to +0.97) | 55.8 |
| 6 | EURUSD 1h | 2 Jan 2015 - 25 Feb 2026 | 600 | 40.5% (36.6-44.5) | 0.954 (0.795-1.132) | −1.70 pip (−8.00 to +4.86) | 27.2 |
| 7 | XAUUSD 1h | 1 Jun 2017 - 23 Feb 2026 | 1,525 | 35.2% (32.9-37.6) | 0.989 (0.856-1.134) | −0.06 USD (−0.84 to +0.75) | 38.2 |
| 8 | XAUUSD 1h | 1 Jun 2017 - 1 Mar 2026 | 525 | 35.6% (31.6-39.8) | 1.126 (0.863-1.444) | +1.36 USD (−1.69 to +4.43) | 67.5 |
| 9 | BTCUSDT 4h | 1 Jan 2019 - 30 Sep 2024 | 205 | 42.0% (35.4-48.8) | 0.936 (0.682-1.272) | −0.20% (−1.13 to +0.73) | 52.8 |
| 10 | BTCUSDT 4h | 1 Jan 2019 - 30 Sep 2024 | 79 | 40.5% (30.4-51.5) | 0.862 (0.480-1.534) | −0.50% (−2.46 to +1.44) | 62.7 |

Before costs the profit factor of all nine lies between 0.89 and 1.17. Costs turn 1, 2, 3, 4 and 7 from just above 1 to below 1. BTC warm-up: no trade in the first 1,000 four-hour bars, so the first BTC trades fall in June 2019.

## Checks set in advance

| Claim | Falsified if | Measured | Verdict |
|---|---|---|---|
| C1 per strategy: an edge over chance | not above percentile 99.5 of the control in PV | highest 80.7 (strategy 1) | **Falsified** for 1, 2, 3, 4, 6, 7, 8, 9; strategy 10 insufficient (79 trades) |
| C2 per strategy: the agent's numbers hold outside its window | upper bound of the 95% interval below the agent's PF, or below its win rate | see table above | **Falsified** for 1 (PF and win rate), 2 (PF and win rate) and 8 (PF). Not falsified for 3, 4, 6, 7, 9; strategy 10: PF not defined, win rate insufficient |
| C3 together: the agent delivers strategies with an edge | fewer than 3 of 10 prompts above percentile 95 | 0 of 10 | **Falsified** |
| C4 the agent's backtest matches ours in its window | descriptive | table below | |

Read C2 with care. For 3, 4, 6, 7 and 9 the agent's own profit factor was already below 1. "Not falsified" there only says our number is not below a claim that was already a loss. It does not say these strategies work.

## The agent's window (PH, descriptive, C4)

Same rules, our data and costs, in the agent's own window. The index windows end on 25 November (26 and 27 November are incomplete sessions in our data). Gross = without costs; for the rule prompts the agent also ran without costs.

| # | Agent: trades, win rate, PF | Ours: trades | Win rate net | PF gross | PF net | Percentile |
|---|---|---|---|---|---|---|
| 1 | 47, 53.19%, 1.383 | 46 | 52.2% | 1.423 | 1.275 | 75.9 |
| 2 | 213, 35.21%, 1.282 | 205 | 33.7% | 1.357 | 1.173 | 91.5 |
| 3 | 5, 40%, 0.349 | 5 | 60.0% | 2.167 | 1.864 | 55.8 |
| 4 | 58, 29.31%, 0.796 | 63 | 30.2% | 0.889 | 0.849 | 44.0 |
| 6 | 45, 26.67%, 0.590 | 44 | 25.0% | 0.545 | 0.521 | 40.0 |
| 7 | 87, 28.74%, 0.673 | 135 | 33.3% | 0.937 | 0.919 | 24.9 |
| 8 | 43, 37.21%, 1.586 | 33 | 36.4% | 1.209 | 1.198 | 72.6 |
| 9 | 93, 40.86%, 0.983 | 91 | 41.8% | 1.108 | 1.046 | 73.2 |
| 10 | 1, 100%, not defined | 24 | 37.5% | 0.883 | 0.847 | 57.9 |

All except 2 and 7 are below 100 trades. The largest differences in trade count (7: 135 against 87; 10: 24 against 1) fit what we read in the agent's code (hypothesis v1.2 section 4): in 7 the stop and target are only set after the entry bar; in 10 a pending stop that is never cleared after a refused entry would block all later entries. These are possibilities from reading the code, not tested on the platform.

The windows that looked profitable in the agent's backtest (1, 2, 8) also look profitable in our data in the same window. The years before them do not.

## Files

| File | Content |
|---|---|
| `hypothesis-v1.*-dutch.md`, `hypothesis-v1.*-english.md` | Hypothesis v1.0 to v1.3, Dutch (binding) and English |
| `selftest.txt` | Self-test |
| `ruis_v1.2.txt`, `ruis_s4_beide-kanten.txt`, `ruis_s4_vulA.txt`, `ruis_v1.3.txt` | Noise checks |
| `datacontrole_aab.txt`, `btc_fetch.txt` | Data check (metadata only) and BTC download log |
| `translation_check_PH.txt` | Translation check against the agent's trade lists (counts only; the agent's list is not published) |
| `run01.txt` | Run 01, full output: control first, PV and PH per strategy, per year, cost sensitivity, long and short |
| `trades_sN_PV.csv`, `trades_sN_PH.csv` | Every trade per strategy and period. Index times are New York time; for minute paths the exit time is the end of the exit minute |
| `ai-agent-backtest/datacheck_aab.py`, `ai-agent-backtest/fetch_binance_vision.py` | Data check and BTC download |

## What this does and does not say

- It measures nine strategies from one agent, from ten prompts, on one day, on a free account. Another prompt, another day or a paid plan with a longer window can give other strategies.
- The decisive period lies before the agent's window. The language model behind the agent may know those years from its training. That makes the test milder, not stricter, and the strategies still did not beat chance. A second check on the period after the prompts (PN, to 31 May 2027) follows in June 2027.
- SPY and QQQ prompts are measured on CFD index data, not on the ETFs. Price level, volume and spread differ; the translation check shows the signals mostly match.
- The agent itself was cautious in several answers. This measurement does not test what the agent said, only whether the backtested strategies hold up outside their window.
- A backtest of a few months says little on its own. Here, on the years before the window, none of the nine did better than a coin flip on the direction.

This is a measurement of nine rules in one period each, not a recommendation. Test it yourself and make your own judgment.
