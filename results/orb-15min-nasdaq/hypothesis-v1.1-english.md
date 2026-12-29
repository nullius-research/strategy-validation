# Hypothesis: 15-minute opening range breakout with a noise band, Nasdaq 100 (test AE)

Translation of `hypothesis-v1.1-dutch.md`. The Dutch version is binding.

Date: 29 December 2026 · Source: a video of a trading channel on YouTube (27 Dec 2026), its open source code and its results page · Status: **version 1.1, 29 December 2026 (after the noise check and the data check, before the real run; v1.0 kept as `hypothesis-v1.0-dutch.md`). Change, chosen by Nullius: the drawdown test C6 scales Null B to equal trade size, because the unscaled test failed the noise check (section 7). Nothing else changed. Choices: K1 C, K2 A, K3 A, K4 A. Contents of the price data not opened for this test.**

Legend: **[verified]** = checked or computed ourselves · **[assumption]** = not checked ourselves, or a choice in the measurement

Everything below is fixed before the first run. After the first real run nothing changes; a new version gets a new date.

## 1. The claim [verified, 29 Dec 2026]

- Description: "had a 54% win rate over seven years".
- MNQ (micro Nasdaq 100 future), one contract, 30 May 2019 to 11 Dec 2026, after commission ($0.94 per side) and one tick of slippage.
- With the band: 1,150 trades, 54.1% winners, profit factor 1.24, +$24,111.50, biggest drawdown $3,074.
- Without the band (same rule): 2,437 trades, 49.7%, +$29,959, biggest drawdown $8,279.
- The maker's explanation: "the band is what kept the drawdown small".
- MNQ is $2 per point, so $24,111.50 / 1,150 = $20.97 = **10.48 points per trade** [verified, arithmetic].

## 2. Testable claims

| # | Claim | Tested as |
|---|---|---|
| C1 | 54.1% winners | Net win rate, 95% interval (Wilson) |
| C2 | Profit factor 1.24 | Net profit factor, 95% interval (bootstrap per day) |
| C3 | 10.48 points per trade | Mean net points, 95% interval (bootstrap per day) |
| C4 | The breakout is better than chance | Mean net points against Null A |
| C5 | The band picks better breakouts | Mean net points against Null B |
| C6 | The band keeps the drawdown small | Biggest drawdown against Null B, scaled to equal trade size (v1.1) |
| - | Prop firm pass rate | Not tested: the maker's own simulation |

C6 needs its own control: dropping half of the trades blindly usually makes the biggest drawdown smaller too [assumption, to be measured].

## 3. Weak points, named in advance

1. Selection: the maker tried 13 versions and reports that the rule missed one of his four luck checks, the one about that choice. The years from May 2019 have been used already.
2. We measure on a CFD (USTEC), not on MNQ.
3. Our costs (spread plus 1 point slippage per side) are higher than the maker's. C1 to C3 can fall because of that; C4 to C6 cannot, since the controls pay the same.
4. Our data ends on 27 Nov 2026, the maker's on 11 Dec. Shortened days are left out here. The first day of a new contract is skipped by the maker, not by us: a CFD has no contract change.
5. The noise band also appeared in two earlier tests that held up. Not independent evidence.
6. One contract means later years, with a higher index, weigh more. R and yearly numbers are reported too.

## 4. Choices (chosen by Nullius, 29 Dec 2026)

- **K1 C**: both periods decisive, reported separately. P1: 4 Apr 2017 to 29 May 2019 (not shown by the maker). P2: 30 May 2019 to 27 Nov 2026 (the period of the claim).
- **K2 A**: costs = spread from the data plus 1 point slippage per side. The maker's costs (0.94 point per trade plus 0.25 point per market or stop fill, no spread) and no costs are supplementary.
- **K3 A**: the band is tested against Null B.
- **K4 A**: before the run, only dates, entry times and directions are compared with the maker's trade list, result columns removed. After the run also the results.

No parameters chosen by us: all values come from the source code.

## 5. Mechanical translation

- **Time and days.** Open 9:30 New York = 16:30 server time. A valid day has at least 90% of the 390 session minutes and a close for each of the 26 quarter hours. 9, 12 and 16 March 2020 are skipped, as in the source (trading halts). A missing minute takes the last close; a missing spread takes the median of the year.
- **Range.** High and low of 9:30 to 9:45 (bid).
- **Noise band.** Per quarter hour k: the mean over the previous 14 valid sessions of |close of quarter k / 9:30 open - 1|. O = today's 9:30 open, P = last close of the previous session, also if shortened. Upper = max(O, P) x (1 + mean), lower = min(O, P) x (1 - mean).
- **Signal.** At every 15-minute close from 10:00 to 15:00, only when flat. Long: close above the range high and the upper band. Short: close below the range low and the lower band. At most one long and one short a day. Skipped if 1.75 x the distance from close to stop is under 10 points.
- **Entry and exit.** Entry at the open of the next minute (long at ask, short at bid). Stop on the other side of the range. D = distance entry to stop, target 1.75 D. Path minute by minute; a minute that opens beyond the stop exits at that open. Longs exit on bid, shorts on ask. Otherwise out at the open of 15:55.
- **Result.** Net points per trade (decisive), also R and dollars per MNQ. Biggest drawdown on closed trades.

## 6. The three fixed rules

- **Costs** in every trade, also in the controls. Sensitivity: slippage 0, 1 and 2. Overnight financing does not apply.
- **Order**: minute by minute; stop and target in one minute counts as the stop.
- **Controls, looked at first**, 10,000 runs each per period:
  - **Null A** (C4, seed 41): same entry moments, same D, target, exit and costs, direction by a fair coin.
  - **Null B** (C5 and C6, seed 42): from all trades of the same rule without the band, as many trades per calendar year as the real rule, at random without replacement, in time order.
  - **Scaling for C6 (v1.1):** the result before costs of each drawn trade times k, with k = standard deviation of the real trades divided by that of all trades without the band (per period, before costs). Then the normal costs are subtracted. The unscaled drawdown is reported as supplementary. C5 stays unscaled.

## 7. Noise check before the real data

Self-test on handmade days, then 200 fake markets of 1,500 days without trend or pattern, spread 1, slippage 1, seed 7, 2,000 runs per control. Required for Null A, Null B mean and Null B drawdown: mean percentile between 45 and 55 and at most 10% of the markets above 95.

**Outcome v1.0** [verified, `noise_v1.0_unscaled.txt`]: Null A 47.0, Null B mean 46.8, Null B drawdown **39.5: failed**. Cause: trades with the band have wider stops (95 against 57 points on fake data) and swing more. Scaling the net result gave 57.0 and 56.8 (rejected: fixed costs scale along); scaling before costs gave 48.9 and 49.3 (chosen). Share above 95: 3.0% with seed 7 and 10.5% with a second seed, 6.8% together. The test may therefore be slightly generous to the claim.

## 8. Minimum precision

A verdict on C1 to C3 needs at least 100 trades and a 95% interval of at most 10 percentage points (C1), 0.40 (C2) and 15 points (C3). Otherwise "insufficient precision".

## 9. When is the idea dead (per period)

- C1, C2, C3 falsified: upper bound of the interval below 54.1%, 1.24, 10.48 points.
- C4, C5 falsified: mean not above percentile 95 of Null A, Null B.
- C6 falsified: biggest drawdown not smaller than in 95% of the Null B runs.
- After a null result: no variants, no repair.

## 10. Reported whatever the outcome

Per period: trades, win rate, profit factor, mean in points, R and dollars, biggest drawdown, all percentiles, per year, long and short, without the band, without the best 5% of the trades, cost sensitivity, exit shares, the noise check, and the match with the maker's trade list.
