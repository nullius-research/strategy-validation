# 15-minute opening range breakout with a noise band, Nasdaq 100: results

A trading channel on YouTube (27 December 2026) says this rule "had a 54% win rate over seven years" on micro Nasdaq futures. Its results page: 1,150 trades, **54.1% winners, profit factor 1.24, $24,112 on one micro contract, biggest drawdown $3,074**, after costs, May 2019 to December 2026.

The hypothesis was fixed before the price data was opened for this test: `hypothesis-v1.0-dutch.md`, `hypothesis-v1.1-dutch.md` (binding) and `hypothesis-v1.1-english.md` (translation). In the public copies a reference to a private source file is removed; nothing else changed. Version 1.1 was made after the noise check, before the real run.

## Result

| | 4 Apr 2017 to 29 May 2019 | 30 May 2019 to 27 Nov 2026 (claimed years) | Claim |
|---|---|---|---|
| Trades | 306 | 1,140 | 1,150 |
| C1 win rate | 49.67% (44.11 to 55.24), **insufficient precision** | 53.33% (50.43 to 56.21), **not falsified** | 54.1% |
| C2 profit factor | 1.132 (0.837 to 1.526), **insufficient precision** | 1.183 (1.015 to 1.379), **not falsified** | 1.24 |
| C3 points per trade | +2.40 (−3.33 to +8.27), **falsified** | +8.24 (+0.72 to +15.95), **insufficient precision** | +10.48 |
| C4 against a coin flip for the direction | percentile 94.79, **falsified** | percentile 99.93, **not falsified** | |
| C5 band against random picks, mean | percentile 99.42, **not falsified** | percentile 91.92, **falsified** | |
| C6 band against random picks, drawdown | percentile 99.45, **not falsified** | percentile 98.20, **not falsified** | |
| Biggest drawdown, one micro contract | $859 | $3,399 | $3,074 |

The bar for C4 to C6 is percentile 95, set in advance. 94.79 is a narrow miss and is reported as a miss. Without the best 5% of the trades the total is negative in both periods. All numbers, sensitivities and years: `run01.txt`.

## Checks before the run

- **Self-test** (`selftest.txt`): passed.
- **Noise check**, 200 fake markets without a pattern. Version 1.0 failed on the drawdown test (mean percentile 39.5, `noise_v1.0_unscaled.txt`): trades with the band have wider stops and swing more. Version 1.1 scales the random picks to equal trade size and passed (47.0, 46.8 and 48.9, `noise_v1.1.txt`). With a second seed the scaled drawdown test exceeded 95 in 10.5% of the markets, so it may be slightly generous to the claim.
- **Signal check**: dates, entry times and directions were compared with the maker's published trade list before the run, without its results. Of 1,131 comparable trades, 1,118 (98.9%) matched on day and direction, 1,053 (93.1%) also on entry time. The maker's list is not in this repository.
- **Data check** (`data_check.txt`): valid days per year, no prices.

## Files

| File | What |
|---|---|
| `orb-15min-nasdaq/orb15_band.py` (repository root) | Script. Needs numpy, pandas, numba. Data: MT5 minute bars of a Nasdaq 100 CFD (USTEC), server time New York + 7 hours, not included |
| `run01.txt` | Run 1 of 1, 29 December 2026 |
| `trades_band.csv`, `trades_no_band.csv` | Every trade: day, day index, direction (1 long), entry minute (0 = 9:30), entry, D, exit, exit minute, kind (1 stop, 2 target, 3 time), spread, gross (after spread), net points |

The Dutch hypothesis uses private file names: `ruis_v1.0_ongeschaald.txt` = `noise_v1.0_unscaled.txt`; the `diagnose_v1.1` folder is not published, its numbers are in section 7.

## Limits

One rule, one market, two periods. A CFD is not the future. The maker tried 13 versions on the claimed years. The same band idea was used in two earlier tests here, so this is not independent evidence. The prop firm pass rate is not tested.

This is a measurement, not a recommendation. Test it yourself and make your own judgment and decision.
