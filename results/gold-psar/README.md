# Parabolic SAR on gold 4 hour, with a prop firm challenge: results

The idea comes from a short social media video (1 November 2026). It describes the Parabolic SAR on gold, 4 hour: "When the price breaks above the dots, the strategy opens a buy trade." Below the dots: sell. "The dots are the stop, and they follow the price." "The target is 3× the risk, but the dots close most trades before the target." Risk 1% per trade. The video reports, for "two years of real gold prices, with the spread charged": 256 trades, 45% won, worst day -4%, maximum drawdown 4.1%, +$61,176 on a $100,000 account, and "1,000 simulated [firm A] 2-Step challenges. 92% passed" (a two-phase prop firm evaluation), with a median of 164 days to pass both phases.

**This is a reconstruction.** I tested a public translation of the words in the video, fixed in advance, not the source's own code (sent only after a comment and a direct message, which I chose not to request). A different result can come from my translation. That is why the source's 256 trades, 45%, 4.1% and +$61,176 are only shown next to mine, without a verdict.

**Not blind.** Another public test of this rule (24 November 2026) reported, for the same two years, 251 trades, profit factor 1.63 and 98% of 394 challenges passed. I knew that before my run. It is named in the hypothesis, and every choice follows the fixed method of my earlier gold tests, not that result.

The hypothesis was written and fixed before any real data was opened: `hypothesis-v1.0-dutch.md` (binding), with an English translation. The published files differ from the internal ones (SHA-256 b6baff2a...) only in a removed private file reference, the removed name of the firm and a removed local path.

## Rule

| | |
|---|---|
| Script | `gold-psar/gold_psar.py` in the repository root (rules, controls, challenge, self-test, noise check, data check, run). Needs pandas, numpy and numba; TA-Lib only for the self-test comparison |
| Data | XAUUSD (gold) CFD, M30, one broker, MT5 export, broker time. Same file as the gold tests `ma-9-21-gold`, `sr-breakout` and `morning-star-gold`. H4 bars are built from M30 per block of 4 broker hours; every trade path is walked on M30 |
| Usable data | From May 2017 (every trading day at least 40 M30 bars). The first 100 H4 bars are warm-up |
| Parabolic SAR | Wilder, acceleration 0.02, step 0.02, maximum 0.20 (the default in MT5 and TradingView). The dot of a bar is computed from the bars before it. For a long it never lies above the lows of the two previous bars (short mirrored). On a reversal the new dot is the extreme of the previous trend |
| Entry | When the price touches the dot during an H4 bar, the dots switch side. New trade in the new direction at the open of the next H4 bar (choice K1-B) |
| Stop | The dot of the running H4 bar; it moves once per H4 bar. Start risk = entry minus the dot at entry. No trade if the start risk is below 1.00 USD |
| Target | Entry + 3 × the start risk, fixed. After a target, wait for the next flip (choice K3-A). One position at a time |
| Costs | 0.40 USD per ounce round trip. Sensitivity 0 and 0.80. No swap |
| Path | M30 bar by bar. In the entry bar only the stop counts. A bar that touches stop and target counts as stop. A bar that opens beyond the stop or the target exits at its open |
| Decisive period | P1: 1 November 2024 to 31 October 2026 (the "two years" up to the video; choice K4-A) |
| Supplement | P0: May 2017 to 31 October 2024. Per year. The non-chosen entry K1-A |
| Run | Run 1 of 1 |

The prices are not in this repository (broker data). Any MT5 M30 export in the format described in the main README works.

## Prop firm challenge (fixed in advance)

Two phases on a $100,000 account, rules as published by the firm and checked on 4 December 2026: phase 1 target 10%, phase 2 target 5% (on closed balance), at least 4 trading days with an entry per phase, maximum daily loss $5,000 below the balance at the start of the day (on equity including open loss), maximum loss: equity below $90,000. Risk $1,000 per trade on the start risk, as in the video, costs included. 1,000 challenges, each starting on a random trading day of P1 (not in the last year); still running after 365 days = not finished, as in the video. "Passed" means both phases. The same simulation code as `morning-star-gold`.

## Self-test and noise check first

Self-test (`selftest.txt`): H4 bars equal the M30 aggregates; the SAR equals a second, separate implementation (all dots and all 294 reversals) and the TA-Lib library (3,093 bars, largest difference 1e-13); the stop never lies inside the two previous bars; a flip is exactly a touch of the stop; target, stop, stop and target in one bar, and a gap beyond the dot behave as the rule says; every closed stop exit of the rule falls in a flip bar; the control path with a fresh SAR reaches the target in a steady rise and stops out in the opposite direction; a hand-made challenge passes, fails on the daily loss and fails on the maximum loss where it should.

24 fake markets (10 years of M30 bars, random walk, 15% volatility a year, drift 0 and 8%, 600 price steps per M30 bar), 1,000 control runs per set. Threshold: mean percentile between 35 and 65, at most 3 of 24 above 95. Result (`noise_24sets_v1.0_600steps.txt`): mean percentile 44.7, 0 of 24 above 95: **passed**, no repair needed.

## Data check

`datacheck.txt` (metadata only, before the run): file SHA-256 equals the hypothesis; 125,452 M30 bars, 22 April 1998 to 5 November 2026; usable from May 2017; 14,732 H4 bars; P1 3,087 H4 bars, P0 11,521 after warm-up.

## Control first (10,000 runs, seed 31)

Null A (decisive): a random sequential process, one position at a time, with the rule's own waiting times, a coin flip for the direction, the rule's own start risks (as a multiple of the 4-hour ATR), then a fresh SAR from the entry with the same update rules, target 3R, the same costs and path rules. This asks whether the flips of the dots pick better moments and directions than chance with the same exit.
Null B (supplement): twins at the rule's own entry bars with the same start risk and a random direction, the same fresh SAR and 3R.

| P1 | Mean net result per trade | Rule's percentile |
|---|---|---|
| The rule | +0.087R | |
| Null A, 5 / 50 / 95% of the runs | -0.038 / +0.061 / +0.163R | **66.2** |
| Null B, 5 / 50 / 95% of the runs | -0.009 / +0.106 / +0.221R | 39.9 |

Chance with the same trailing exit already made about +0.06R per trade in this period.

## Result, gold, 1 November 2024 to 31 October 2026 (decisive)

| | Measured | Claimed (descriptive only) |
|---|---|---|
| Trades | 256 (50.0% long) | 256 |
| Win rate after costs | 38.3% (95%: 32.5 to 44.4) | 45% |
| Mean net result per trade | **+0.087R** (95% bootstrap per trading day: -0.043 to +0.226); before costs +0.097R | about +0.24R (from +$61,176 over 256 trades) |
| Profit factor | 1.22 | about 1.64 (from 45% and win = 2 × loss) |
| Average win and loss | +1.25R and -0.63R | about 2 × |
| Trades that reached the 3R target | 17 | 28 |
| Result at $1,000 fixed risk on a $100,000 test account | +$22,292 | +$61,176 |
| Largest drawdown | 10.0% (13.3R) | 4.1% |
| Worst day | -2.34% | -4% |
| Positive months | 16 of 25 | 17 of 24 |
| Longest run of wins and of losses | 3 and 8 | |
| Median start risk | 54.65 USD | |

| Challenge (1,000 random start days) | Measured | Claimed |
|---|---|---|
| Passed both phases | **49.1%** (95%: 46.0 to 52.2) | 92% |
| Failed | 7.0% (all on the maximum loss, none on the daily loss) | 2.4% |
| Not finished within a year | 43.9% | 5.8% |
| Median days to pass | 301 | 164 |
| Same challenge with Null A trades (2,000 runs) | 42.4% passed | |

## Verdict by the pre-set criteria

| Claim | Criterion | Result |
|---|---|---|
| C1: the rule makes money after costs | upper end of the 95% range below 0 | +0.226: not falsified (the range includes 0) |
| C2: the flips pick better moments and directions than chance | not above percentile 95 of Null A | 66.2: **falsified** |
| C3: 256 trades, 45%, 4.1%, 28 targets, +$61,176 | descriptive only | 256 trades, 38.3%, 10.0%, 17 targets, +$22,292 |
| C4: 92% of the challenges passed | upper end of the 95% range below 92% | 52.2%: **falsified** |
| C5: the pass rate comes from the rule | descriptive only | Null A trades pass 42.4% |

By the rule fixed in advance, the idea is dead when C2 falls: the flips of the dots did not beat chance with the same exit.

## Read this before you draw a conclusion

- **The average is positive in the two years.** +0.087R per trade after costs, but the 95% range includes zero, and random entries with the same trailing exit made +0.061R at the median.
- **Before the claim's period it lost.** P0 (May 2017 to 31 October 2024): 969 trades, 35.6% winners, -0.026R per trade (-0.094 to +0.041), profit factor 0.94, Null A percentile 26.9, largest drawdown 35.2%.
- **Per year** (entry year, P0 and P1): profit factor 0.82 (2017, from May), 0.91, 1.08, 0.98, 0.95, 0.82 (2022), 1.06, 1.00, 1.32 (2025), 1.00 (2026 to October).
- **The non-chosen entry (K1-A, stop and reverse inside the bar at the dot).** P1: 256 trades, 42.6% winners, +0.135R, profit factor 1.36, 18 targets, +$34,647, drawdown 8.5%. Listed before the run as a supplement, not as a second chance. It fills exactly at the dot; in the noise check of `morning-star-gold` that kind of fill gave the rule a small gift on fake prices.
- **Challenge over the whole period.** With start days from May 2017 to October 2025: 16.0% passed, 41.7% failed (maximum loss), 42.3% not finished, median 272 days.
- **Costs.** 0 / 0.40 / 0.80 USD: +0.097 / +0.087 / +0.077R per trade.
- **The other public test.** It reported profit factor 1.63 and 98% passed in the same two years; I measure 1.22 and 49.1%. Possible reasons: a different entry moment, details of the SAR in the source's EA, other costs or other broker data, a different way of drawing the challenges. I cannot tell which.

Trades that start in P1 may close after 31 October (the last one on 2 November 2026). All runs are in `run01.txt`; every decisive trade with time, direction, entry, start stop, target and exit is in `trades_P1_decisive.csv`, P0 in `trades_P0_2017_2024.csv`.

## Limits

One broker's CFD data and broker time, not the firm's time zone. A reconstruction of words, not the source's code. No swap. Overlapping challenge start days are not independent, so the interval for the pass rate is too narrow if anything. No fees, no payout rules. A different period may give a different result.

This is a measurement of one rule in one period, not a recommendation. Test it yourself and make your own judgement.
