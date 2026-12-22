# 30-minute opening range breakout, Nasdaq 100, long only: results

A trading channel on YouTube posted an interview (20 December 2026) in which a guest builds this rule with an AI chatbot and tests it on Nasdaq 100 futures (NQ, 5-minute bars). The video description says: "How a strategy with a 58% win rate achieve a 28% simulated prop firm pass rate". The guest chose the exit time and the target on 2021-2024 and then showed 2025-2026 as out of sample: **58.43% winners, profit factor 1.22, average trade $207**, all **before costs**.

The hypothesis was written and fixed before the price file was opened for this test: `hypothesis-v1.0-dutch.md`, `hypothesis-v1.1-dutch.md` (binding) and `hypothesis-v1.1-english.md` (translation). In the public copies the first name of the researcher is replaced by "Nullius", the names of the tools used in the video are replaced by general terms, and a reference to a private source file is removed; nothing else changed. Version 1.1 was made after the noise check and the data check, before the real run (see below).

Three results matter more than any single number:

- Without costs our numbers come close to the claim: **57.65% winners, profit factor 1.16, 8.21 points ($164 per NQ contract)** per trade, against 58.43%, 1.22 and $207.
- After costs the rule made 307 trades in 2025-2026 with **57.33%** winners and **+5.32 points** per trade, but the intervals are wide. Under our pre-set precision rule the win rate and the average trade get **no verdict**: insufficient precision.
- Against random long entries at the same clock time on random days of the same month, the rule ranks at **percentile 93.7** (10,000 control runs). The random runs lost 6.17 points per trade on average, but 633 runs did as well as the rule or better. The bar was 95. **Better than chance: falsified.**

## Rule

| | |
|---|---|
| Script | `orb-30min-nasdaq/orb30.py` in the repository root. Needs numpy, pandas, numba |
| Market | USTEC (CFD on the Nasdaq 100), IC Markets, MT5 minute bars (bid) with a spread column. Server time = New York + 7 hours |
| Range | High and low of the minutes 9:30 to 9:59 New York |
| Signal | The first 5-minute bar (bars on whole 5 minutes from 10:00) that closes above the range high, with a close between 10:05 and 16:25 New York. One trade a day |
| Entry | Open of the next minute, at the ask (bid plus spread) |
| Stop, target, exit | Stop at the range low; D = entry minus stop; target = entry + 0.75 D; otherwise exit at the open of the 16:30 New York minute. Path minute by minute; stop and target in the same minute count as the stop. The stop is never moved |
| Costs | Spread from the data at the entry minute plus 1 point slippage per side (our fixed method on USTEC). Sensitivity: slippage 0 and 2, the guest's cost level (0.5 point per trade), no costs |
| Days | Only days with every minute from 9:30 to 16:30 New York |
| Run | Run 1 of 1, 22 December 2026 |

The prices are not in this repository. `data_check.txt` (output of `orb30.py --datacheck`, no prices printed) gives the number of valid days per year. Until 26 July 2021 the CFD paused every day from 16:15 to 16:30 New York, so the 16:30 exit does not exist in the data before that date; 2017-2020 has no valid days. Valid days: 2025: 246, 2026: 223 (data to 27 November 2026; last trade day 25 November).

The prop firm claim (28%) is not tested: the simulator, the firm and its rules are not public.

## Self-test and noise check first

Self-test (`selftest.txt`, 8 of 8 passed): take profit, stop and target in one minute, exit at 16:30, no breakout, signal only on a bar close, gap through the stop, last signal bar at 16:25, range includes 9:59.

24 fake markets (1,500 days each, random-walk minute bars with 60 sub-steps per minute, no trend, no momentum, Nasdaq-like level and volatility), 2,000 control runs per set, spread 1 point and slippage 1 point. Threshold: mean percentile between 35 and 65, at most 2 of 24 above 95.

| | Mean percentile | Above 95 | |
|---|---|---|---|
| Against Null A (decisive), version 1.1 | 43.6 | 0 of 24 | passed (`noise_v1.1.txt`) |
| Against Null B (same day, random minute), version 1.0 | 0.0 | 0 of 24 | **failed** (`noise_v1.0_nullb.txt`): dropped in version 1.1 |

Why Null B failed: it put a random entry on the same day as each real trade. A day with an upward breakout is a day on which the price rose after 10:00, so a random entry on that day uses knowledge of later that day. On fake markets it averaged about +1 point net where costs alone give about -3.

## Control first (10,000 runs, seed 41)

Null A: for each real trade, a random valid trading day from the same calendar month (also days without a breakout), long at the same clock time as the real entry, with the same D, target 0.75 D, exit 16:30 and the same costs.

| 1 Jan 2025 to 25 Nov 2026 | Mean net points per trade | |
|---|---|---|
| The rule | **+5.32** | |
| Null A | mean −6.17, percentile 95 at +6.23 | rule at **percentile 93.7** |

## Result, 1 January 2025 to 25 November 2026 (decisive)

| | Measured (after costs) | Claimed (before costs) | Verdict |
|---|---|---|---|
| Trades | 307 on 469 valid days | not stated | |
| C1 win rate | **57.33%** (95% Wilson: 51.74% to 62.74%) | 58.43% | **insufficient precision** (interval 11.0 points wide, limit 10) |
| C2 profit factor | **1.104** (95% bootstrap: 0.844 to 1.480) | 1.22 | not falsified |
| C3 average trade | **+5.32 points** (−9.30 to +20.25) = $106 per NQ | 10.35 points = $207 | **insufficient precision** (interval 29.6 points wide, limit 10) |
| C4 better than chance | percentile 93.7 against Null A | | **falsified** |
| Mean R per trade | +0.043 R | | |
| Closed at 16:30 | 40.7% | | |

## Supplementary (not decisive)

| | Trades | Win rate | Profit factor | Points per trade | Null A |
|---|---|---|---|---|---|
| 26 Jul 2021 to 2024 (the guest's in sample, repeat) | 552 | 59.96% (55.82-63.97) | 1.124 | +4.36 (−3.02 to +11.56) | percentile 93.6 |
| 2025-2026, slippage 0 | 307 | 57.65% | 1.146 | +7.32 | |
| 2025-2026, slippage 2 | 307 | 56.68% | 1.064 | +3.32 | |
| 2025-2026, guest's costs (0.5 point) | 307 | 57.65% | 1.154 | +7.71 | |
| 2025-2026, no costs | 307 | 57.65% | 1.164 | +8.21 | |
| 2025-2026, target 1R and exit 16:00 (base rule) | 306 | 56.21% | 1.041 | +2.20 | |
| 2025-2026, long and short | 461 | 55.31% | 1.036 | +2.12 | |

Per year (decisive settings): 2021 (from 26 Jul) 66 trades, +11.35 points; 2022 153, +6.41; 2023 164, +2.94; 2024 169, +1.14; 2025 165, +6.31; 2026 142, +4.18. Every year positive; every yearly interval includes zero (`run01.txt`).

## Files

| File | What |
|---|---|
| `hypothesis-v1.0-dutch.md`, `hypothesis-v1.1-dutch.md`, `hypothesis-v1.1-english.md` | The hypothesis, fixed before the run |
| `selftest.txt`, `noise_v1.0_nullb.txt`, `noise_v1.1.txt` | Self-test and noise checks |
| `data_check.txt` | Valid days per year, no prices |
| `run01.txt` | Run 1. Its first line says "hypothese v1.0": a fixed text in the script that was not updated. What ran is version 1.1 (no Null B, supplementary period from 26 Jul 2021); the text does not change any number. The script was not touched after the run |
| `trades_2021-2026.csv` | Every trade of the decisive settings, 26 Jul 2021 to 25 Nov 2026: day, day index, direction (1 = long), entry minute (0 = 9:30 New York), entry price, D, exit price, gross points (after the entry spread), spread |

The Dutch hypothesis uses the private file names: `ruis_v1.0_nullb.txt` = `noise_v1.0_nullb.txt`, `ruis_v1.1.txt` = `noise_v1.1.txt`, `selftest_v1.1.txt` = `selftest.txt`, `datacontrole_orb30.txt` = `data_check.txt`.

## Limits

One rule, one market, one period. The CFD is not the NQ future; costs and hours differ slightly. The decisive period was already shown in the video, and the guest optimised the exit time and the target on 2021-2024. 307 trades are too few for the precision we set in advance on the win rate and the average trade.

This is a measurement, not a recommendation. Test it yourself and make your own judgment and decision.
