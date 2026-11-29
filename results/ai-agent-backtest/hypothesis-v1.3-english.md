# Hypothesis: strategies from an AI agent in a charting platform (AI-agent backtest), version 1.3

Translation of `hypothesis-v1.3-dutch.md`. The Dutch file is binding.

Date: 29 November 2026 · Status: **approved by Nullius on 29 November 2026 (choices 4 A and 7 A).** Change to version 1.2 after the noise check, **before any run on our price data**. Only the metadata of the updated files was looked at (`datacontrole_aab.txt`); no signal, no return [verified, this chat].

Legend: **[verified]** = checked or calculated myself · **[assumption]** = not checked myself, or a choice in the measurement

Everything in 1.1 and 1.2 still applies, except what is below. After the first real run nothing changes; a new version gets a new date.

## 1. Reason [verified, measurement log (private), `ruis_v1.2.txt`]

Noise check following 1.2 (24 fake markets, seed 7): seven strategies passed, two failed.

- **Strategy 4** mean percentile 74.0. Cause found: filling exactly at the level of a buy stop gives a gift that the mirrored control does not get (the price jumps over the level; after the touch, the entry minute closed on average 0.15 to 0.31 point in the direction of the trade on three fake markets). Related: skipping a minute that touches both sides removes certain losses.
- **Strategy 7** mean percentile 46.9 but 4 of 24 above 95 (threshold 3). No error found: probability 3.0% per strategy, 23.8% that at least one of nine fails this way; spread of the z value on 100 other fake markets 0.98 (pure 1.00).

## 2. Changes

**2.1 Strategy 4 (choice 4 A), replaces the entry rule in 1.2 section 3.**
- Fill at the **close of the minute** in which the buy stop (range high) or sell stop (range low) is touched. The path starts at the minute after; there the usual rule applies (stop and target in one minute counts as stop).
- Stop: the other side of the range. Target: 2 x the range height from the fill.
- If one minute touches both sides: the side closest to the open of that minute counts as touched first; fill at that level, and the trade is stopped in that same minute on the other side (a loss of one range height plus costs). Replaces "then no trade that day" from 1.2.
- Control group unchanged: coin flip with the same fill and the same distances.
- Effect [assumption]: slightly stricter for the strategy than the literal prompt (if the price runs on after the touch it misses a small part). For C4 (their numbers next to ours) this is a possible explanation for a difference.
- Noise check with this rule (24 fake markets): mean percentile 54.2, 0 of 24 above 95 [verified, `ruis_s4_vulA.txt`].

**2.2 Noise check (choice 7 A), replaces the threshold in 1.1 section 6, for all strategies.**
- 100 fake markets per strategy instead of 24, seed 7, otherwise as 1.2 section 5.1.
- Threshold: mean percentile between 35 and 65, and at most 10 of 100 above percentile 95. Probability for a pure control of failing the second part: 1.1% per strategy [verified, binomial].
- If a strategy still fails, fix the script first; if Claude finds no error, Nullius decides before the real data.

## 3. Data check (metadata) [verified, `datacontrole_aab.txt`]

| File | Range (server time) | Finding |
|---|---|---|
| US500 M1 | 6 Aug 2012 - 27 Nov 2026 20:14 | No duplicate times, no empty values, OHLC consistent. Complete RTH sessions (90%) per year 2019-2026: 248, 250, 250, 250, 247, 249, 247, 226. Spread column in RTH from 2019 almost everywhere filled (zero in 0.01%). Jump in tick volume at 16:30 (median per year 2.5 to 4.6): time zone NY + 7 is correct |
| USTEC M1 | 6 Aug 2012 - 27 Nov 2026 20:14 | Same; spread zero in 0.09% (2026: 0.56%). Jump at 16:30 decreases to 1.26 in 2026, fits open item 58 (flatter tick volume since April 2026) |
| EURUSD H1 | 2 Jan 1990 - 27 Nov 2026 23:00 | About 6,200 bars per year; 21 gaps on weekdays from June 2014 (holidays, a few single hours) |
| XAUUSD H1 and M30 | 22 Apr 1998 - 27 Nov 2026 | M30 really per 30 minutes only from April 2017; from May 2017 H1 matches H1 built from M30 completely (open, high, low, close 100% equal; 50 hours with one M30 bar). PV gold starts 1 Jun 2017: fine |
| BTCUSDT 30 min | 1 Jan 2019 - 28 Nov 2026 23:30 UTC | Via data.binance.vision (monthly and daily files, each checked with Binance's checksum), `fetch_binance_vision.py`, 138,542 bars, 21 gaps (130 bars), no duplicates, OHLC consistent, 10 bars with volume 0. Equal to the API file of test J on 99.998% of the 137,887 shared bars (a few bars differ in the last digits). SHA-256 4733b380...b545 |

Consequences for PH [verified]: 26 Nov (Thanksgiving) and 27 Nov 2026 (short day) are incomplete sessions and drop out for the indices (90% rule from 1.2). The agent's window ends on 27 Nov; our PH for 1 to 4 therefore ends on 25 Nov. 7 Sep 2026 (Labor Day) also drops out. That affects PH (descriptive), not PV.

## 4. Outcome of the noise check following 2.2 [verified, `ruis_v1.3.txt`]

100 fake markets per strategy, seed 7, 10,000 runs per control group. **All nine passed.**

| # | Trades per set | Mean percentile | Above 95 (threshold 10) |
|---|---|---|---|
| 1 | 1,627 | 51.8 | 5 |
| 2 | 8,409 | 47.8 | 7 |
| 3 | 76 | 49.2 | 5 |
| 4 | 1,925 | 48.8 | 1 |
| 6 | 720 | 49.8 | 9 |
| 7 | 1,691 | 46.4 | **10** (exactly at the threshold) |
| 8 | 564 | 46.5 | 4 |
| 9 | 262 | 46.4 | 9 |
| 10 | 114 | 41.4 | 0 |

Together 50 of 900 above 95 (expected 45). The first 24 fake markets per strategy are the same as in the check of 1.2.

## 5. Next step

1. Script part for real data (reading, PV and PH, report following 1.1 section 9).
2. Translation check in PH (1.2 section 5.2), then run 01 on PV and PH.
