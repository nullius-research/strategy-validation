# The Market Profile "80% rule" on the Nasdaq 100: results

The 80% rule is a public teaching rule from Market Profile: if the market opens outside the previous session's value area and then trades back inside it for two consecutive 30-minute periods, there is "an 80% chance of the market filling the value area", in other words of reaching the other side of it.

**Not blind.** Another public test (5 December 2026) reported, on 7 years of CME Nasdaq futures with a value area from real exchange volume, 631 setups and 44.4% reaching the other side (48.2% in a stricter version), with -$8,245 on one micro contract. I knew that before my run. It is named in the hypothesis, and every choice follows the fixed method of my earlier Nasdaq tests, not that result.

The hypothesis was written and fixed before any real data was opened: `hypothesis-v1.0-dutch.md` (binding), with an English translation. The published Dutch file differs from the internal one only in two removed references to a private source file.

## Rule

| | |
|---|---|
| Script | `value-area-80/value_area_80.py` in the repository root (rules, controls, self-test, noise check, data check, run). Needs pandas, numpy and numba |
| Data | Nasdaq 100 CFD (USTEC), 1-minute bars, one broker, MT5 export, server time = New York + 7 hours. The same file as the earlier Nasdaq tests in this repository |
| Session | 9:30 to 16:00 New York, fixed opening. A day is valid with at least 90% of its 390 minute bars |
| Value area (decisive) | From time (TPO), as in classic Market Profile: 13 periods of 30 minutes, rows of 1 index point, every period counts once on every row it touched. Start at the row with the most counts (POC), add the busier neighbouring row above or below until 70% of all counts are inside |
| Value area (supplement) | The same construction from tick volume, spread evenly over each minute's range |
| Setup | The 9:30 open lies outside yesterday's value area. Then two consecutive 30-minute periods touch the value area (choice K1-A; the stricter "close inside" is a supplement). The second period must end by 15:30. One setup per day. If the other side is touched before the entry, no setup |
| Entry | The open of the next minute after the second period, toward the other side |
| The claim, measured (C1) | Does the price touch the other side before 16:00? No stop |
| The trade (C3) | Target: the other side. Stop: the day's high (for a short) or low (for a long) before the entry, plus 1 point (choice K2-A). Otherwise out at 16:00 |
| Costs | Spread from the data at the entry minute plus 1 point slippage per side. Sensitivity 0 and 2 points |
| Path | Minute bar by minute bar. In the entry bar only the stop counts. A bar that touches stop and target counts as stop. A bar that opens beyond stop or target exits at its open |
| Decisive period | P1: 2 January 2020 to 5 November 2026 |
| Supplement | P0: 2017 to 2019. Per year. The non-chosen variants |
| Run | Run 1 of 1 |

The prices are not in this repository (broker data). Any MT5 M1 export in the format described in the main README works.

## Self-test and noise check first

Self-test (`selftest.txt`, 19 of 19 passed): a hand-made profile gives the hand-computed value area; the value area equals a second, separate implementation on 3,000 random profiles (0 differences); a hand-made volume profile; and day scenarios: a short setup with entry at 11:00, target and stop where they should be, the strict variant correctly rejecting a day the loose one accepts, an open inside (no setup), the other side touched before entry (no trade), a setup completing after 15:30 (no trade), stop and target in one bar (stop), a gap through the stop, and a target inside the entry bar that does not count.

24 fake markets (1,500 days of minute bars, random walk, 60 steps per minute, no trend, no effect), 2,000 control runs per set. Threshold: mean percentile between 35 and 65, at most 2 of 24 above 95. Result (`noise_24sets_v1.0.txt`): mean percentile 56.5, 2 of 24 above 95: **passed**, no repair needed (exactly at the limit of 2). On pure noise the rule reached the other side 35.6% of the time.

## Data check

`datacheck.txt` (metadata only, before the run): the file hash equals the hypothesis; real minute data from mid-2017; valid sessions 2017: 186, 2018: 246, 2019: 248, 2020 to 2025: 247 to 250 per year, 2026 to 5 November: 211; a few valid days without a 9:30 bar (6 in P1) count as "no open".

## Control first (10,000 runs, seed 41)

Null A (decisive): for every real setup, a twin on a random other day of P1, at the same time of day, with a coin flip for the direction, and target and stop at the same distance as the real setup, measured in multiples of that day's 14-day average daily range. Same exit at 16:00, same costs. This asks whether the setup produces more crossings than volatility and distance alone.

| P1 | Share that reached the other side (no stop) |
|---|---|
| The rule | 33.0% |
| Null A, mean / 5% / 95% of the runs | 33.7% / 30.6% / 36.8% |
| Rule's percentile | **36.5** (6,564 of 10,000 runs did as well or better) |

## Result, Nasdaq 100, 2 January 2020 to 5 November 2026 (decisive)

1,704 valid sessions, 1,133 opened outside yesterday's value area, 547 of those did not come back inside for two periods by 15:30, 135 touched the other side before the entry, 6 had no 9:30 bar: **451 setups** (198 long, 253 short).

| | Measured | Claimed |
|---|---|---|
| Reached the other side before 16:00 | **33.0%** (149 of 451; 95%: 28.9 to 37.5) | 80% |
| Long / short | 32.8% / 33.2% | |
| Traded with the K2-A stop, mean net per trade | -2.72 points = **-0.56 basis points** (95% bootstrap: -6.20 to +5.33) | |
| Profit factor after costs | 0.92 | |
| Win rate after costs | 47.2% | |
| Exits | target 139, stop 134, 16:00 178 | |
| Sum of net points | -1,228.9 | |
| Without costs | +0.20 points per trade, profit factor 1.01 | |
| Median value-area width / distance to the other side / stop distance | 107.0 / 95.3 / 108.7 points | |

| Year | Setups | Reached the other side |
|---|---|---|
| 2020 | 70 | 34.3% |
| 2021 | 69 | 34.8% |
| 2022 | 66 | 37.9% |
| 2023 | 71 | 35.2% |
| 2024 | 56 | 25.0% |
| 2025 | 72 | 41.7% |
| 2026 (to 5 Nov) | 47 | 14.9% |

## Verdict by the pre-set criteria

| Claim | Criterion | Result |
|---|---|---|
| C1: 80% reach the other side | upper end of the 95% interval below 80% | 37.5%: **falsified** |
| C2: the setup beats chance | not above percentile 95 of Null A | 36.5: **falsified** |
| C3: trading it makes money after costs | upper end of the 95% interval below 0 | +5.33 bp: not falsified (the interval includes 0; no profit shown, mean negative) |
| C4: the other test's 631, 44.4%, 48.2%, -$8,245 | descriptive only | see below |

## Read this before you draw a conclusion

- **The stricter version gets close to the other test, and so does chance.** "Inside" as a 30-minute close inside the value area (K1-B): 277 setups, 42.2% (36.6 to 48.1) reached the other side. Null A for those setups: 40.3%, percentile 77.0. With the tick-volume value area and the strict version: 270 setups, 45.2%, Null A 43.8%, percentile 69.7. The median distance to the other side is shorter in the strict version (76.7 against 95.3 points). A closer target is reached more often, by the rule and by chance.
- **Tick-volume value area (K1-A).** 436 setups, 36.9% (32.5 to 41.6), percentile 52.2; without April to November 2026: 403 setups, 37.7%.
- **Before P1.** 2017 to 2019 (P0): 194 setups, 30.4% (24.4 to 37.2), percentile 27.6, profit factor 0.69.
- **The trade with the strict version.** K1-B with the K2-A stop: profit factor 1.15, +4.08 bp per trade (95%: -3.72 to +11.84). Listed in advance as a supplement, not a second chance.
- **No stop (K2-B).** -2.65 points per trade, profit factor 0.94, win rate 53.7%.
- **Null B is not a usable comparison for C1 and C2.** On one day, "reaches the other side before 16:00" is the same for every entry moment before the first touch, and moments after the touch are excluded. Null B therefore always scores at least as high as the rule, with zero spread between runs (percentile 0.0 on noise and on real data). I found this after the run; the script was not changed, and Null B was a supplement only.
- **R per trade** is large for a few setups with a very small stop distance. Points and basis points are the measure.
- **The other public test.** It used real exchange volume, 7 years of futures, and an unstated definition of "previous session" and of its strict version; I used one broker's CFD and a time-based value area. My numbers are not a check of theirs one for one.

All variants are in `run01.txt`; every decisive setup with date, direction, value area, entry, target, stop and exits is in `trades_P1_decisive.csv`, all variants in `trades_all_variants.csv`.

## Limits

One broker's CFD data, not the exchange. A value area from time, not from exchange volume. Rows of 1 index point. One period. No commissions beyond spread and slippage. A different market or period may give a different result.

This is a measurement of one rule in one period, not a recommendation. Test it yourself and make your own judgement and decision.
