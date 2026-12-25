# Hypothesis: RSI(2) above 90, short a China ETF from the close to the next open (test AD)

Translation of `hypothesis-v1.1-dutch.md`, which is binding. Date: 24 December 2026. Source: a carousel post by a research account on Instagram (22 Dec 2026). Status: **version 1.1, 24 December 2026 (after the noise check, before the real data; v1.0 kept as `hypothesis-v1.0-dutch.md`). Change in 1.1 (chosen by Nullius on 24 Dec): Null B becomes K6 B (nights with RSI(2) above 50) instead of K6 A (same calendar month), and the noise check uses 200 fake markets instead of 24; see section 7. Also: RSI is 50 when nothing moved in the window (5.2). Version 1.0: approved by Nullius on 24 Dec 2026, all proposals (K1 A to K7 A). The price data was not opened for this test.**

Legend: **[verified]** = checked or computed myself · **[assumption]** = not checked myself, or a choice in the measurement

Rule of play: everything below is fixed before the first run. After the first real run nothing changes; a new version gets a new date.

## 1. The claim [verified, caption and slides 3 and 4 of the post, read 24 Dec 2026]

- Rule (caption): "Short when RSI(2) exceeds 90 and cover at the next open." Slide 3: "RSI(2) above 90", "Short at the close", "Cover at the next open".
- Market: FXI (China large-cap ETF), daily data.
- Numbers (slide 4): "Trades: 765", "Profit factor: 1.2", ending equity 177,139. Slide 3: equity curve from about 100,000 in 2005 to 177,139 in 2026, "Equity fell before it recovered".
- Not stated: starting capital (the axis starts near 100,000 [assumption]), costs, position size, RSI method, exact start and end date, win rate.
- Arithmetic [assumption]: from 100,000 to 177,139 in 765 trades at full size is about 0.075% per trade on average (ln 1.77139 / 765), before or after costs unknown.

## 2. Testable claims

| # | Claim | Tested as |
|---|---|---|
| C1 | The rule makes money (equity rises, PF above 1) | Mean net return per trade in percent, 95% interval (bootstrap per trade) |
| C2 | "Profit factor: 1.2" | Net profit factor, 95% interval (bootstrap per trade) |
| C3 | The rule picks better nights than chance | Mean net return per trade against Null A (Null B supplementary) |

Descriptive, not decisive: number of trades against 765 (replication check), win rate, ending equity against 177,139, deepest drawdown.

## 3. Weak spots, named in advance

1. **Not unseen.** The claim covers about the same years as our data (2005 to 2026). There is no out-of-sample period; this is a repeat on the same history, with costs and a control group added.
2. **Thin margin.** About 0.075% per trade (section 1). Costs of a few basis points per trade take a large part of that [assumption]. The cost sensitivity matters.
3. **Dividends.** A short over an ex-dividend date pays the dividend. The price opens lower by the dividend on that day, which gives a short an unearned gain in an unadjusted series. See 5.3.
4. **Precision.** Overnight moves of a China ETF are large compared with 0.075% [assumption]. With about 765 trades the interval of the mean may be too wide for a verdict on C1 (section 8).
5. **Family.** Our tests rsi2-pullback, qqq-rsi2-below-200 and cutler-rsi3-qqq are long on US indexes, held for days [verified, README]. This is short, one night, another country. Same indicator family.
6. **Borrowing cost.** Shorting costs a borrow fee; usually low for a large ETF, but unknown per year [assumption]. Covered by the cost sensitivity.
7. **RSI method** not stated. Wilder (standard in most packages) and the simple average (Cutler) give clearly different values at length 2 (K1).

## 4. Choices (Nullius chooses; proposal included)

| Choice | A | B | C | Proposal |
|---|---|---|---|---|
| **K1 RSI(2)** | Wilder (RMA, alpha 1/2), on closes | Cutler (simple 2-day average) | | **A** decisive, **B** supplementary |
| **K2 entry** | Short at the close of the signal day, as claimed | Short at the next open, cover at that day's close | | **A**; B not done, that is another rule |
| **K3 costs per round trip** | 4 basis points (spread and slippage in closing and opening auction plus borrowing) | 2 bp | 8 bp | **A** decisive; sensitivity 0, 2, 4, 8 and 12 bp |
| **K4 precision limit, mean** | Interval at most 0.15 percentage points wide | At most 0.10 | | **A** |
| **K5 precision limit, profit factor** | Interval at most 0.40 wide | At most 0.30 | | **A** |
| **K6 Null B (supplementary)** | Random nights from the same calendar month as each real trade | Random nights on which RSI(2) closes above 50 | No Null B | v1.0: **A**; v1.1: **B** (section 7) |
| **K7 decisive period** | From the first day after 250 warm-up days to the last full day of the data | 2006 to end of 2025 | | **A** |

**Chosen by Nullius (24 Dec 2026): all proposals. Revised in v1.1 (24 Dec, before the real data): K6 becomes B.**

Fixed in advance as supplementary, never decisive: K1 B, all cost levels of K3, Null B, per year, first half against second half of the period.

## 5. Mechanical translation (fixed)

**5.1 Data.** FXI daily bars from Yahoo Finance (split-adjusted open, high, low, close, plus the list of dividends and splits). No dividend-adjusted prices for trading.

**5.2 Signal.** RSI(2) (K1) on closes. If all changes in the window are 0, RSI is 50 (v1.1; mainly relevant for fake data). If RSI(2) closes above 90 on day t (strictly greater), short at the close of day t, cover at the open of day t+1 (the next trading day). Any day can be a signal; a position always lasts one night, so there is never overlap. Warm-up: the first 250 trading days give no signal.

**5.3 Result per trade.** Gross short return = (close t - open t+1) / close t. If day t+1 is an ex-dividend date, the dividend per share (split-adjusted) is subtracted: gross = (close t - open t+1 - dividend) / close t. Net = gross - costs (K3). Unit: percent per trade.

**5.4 Equity (descriptive).** 100,000 start, full equity per trade, compounded, to set the ending equity next to 177,139.

**5.5 No stop, no target.** The only exit is the open.

## 6. The three fixed rules

**Costs.** In every trade, also in both control groups: K3 A decisive, sensitivity 0, 2, 4, 8 and 12 bp.

**Order.** One bar: close to open. Daily data has no path within the night; the open is the only measuring point. A gap at the open counts in full.

**Control group (look first).**
- **Null A (decisive):** as many trades as the rule in the period, on random trading days from the period (without replacement), short at the close, cover at the next open, same dividend and cost rule. 10,000 runs, seed 44.
- **Null B (supplementary, v1.1: K6 B):** as many random nights as the rule, without replacement, only from trading days in the period on which RSI(2) closed above 50. 10,000 runs, seed 45. Question: does the threshold of 90 add anything over "the price rose"?
  - **Why changed** [verified, noise check 24 Dec]: with K6 A (same calendar month) the rule landed at an average percentile of 93.7 on fake prices without any pattern (200 fake markets, 68% above 95). Cause: months with many signals are months in which the price rose, and that rise is partly in the nights of that month. Random nights from those months lose on a short by construction. The rule itself decides only with what is known at the close; K6 B too, and it gave 51.7.
- C3 is falsified if the mean net return per trade is not above percentile 95 of Null A.

## 7. Noise check before the real data

Self-test on hand-made series: RSI(2) against a hand-computed series, signal strictly above 90, dividend on the ex-date, costs, last day without a next open (no trade).

Fake markets (v1.1: 200 instead of 24): 200 series of 5,400 trading days, each day split into a night part and a day part without any pattern (independent steps), 0% drift, 30% of the variance at night [assumption], seed 7, 2,000 runs per control group. Required: mean percentile against Null A and Null B between 35 and 65, at most 8% above 95 (the same proportion as 2 of 24).

**Why 200 (v1.1)** [verified, noise check 24 Dec]: the first noise check with 24 sets gave Null A a mean of 60.9 with 4 of 24 above 95. Over 200 fake markets (diagnosis, other seed) Null A was clean: mean 52.6, 7% above 95. For a clean script the rule "at most 2 of 24" still fails in about 12% of cases [verified, binomial]. With 200 sets the check is sharper.

## 8. Minimum precision (fixed since 22 Dec 2026)

- At least about 100 trades in the period.
- Mean net return per trade: 95% interval at most **0.15 percentage points** wide (K4 A).
- Profit factor: 95% interval at most **0.40** wide (K5 A).
- Win rate is descriptive; if mentioned, interval at most 10 percentage points.

If an interval is wider, the verdict on that claim is "insufficient precision": not falsified and not confirmed. The control group comparison (C3) does not fall under this.

## 9. When is the idea dead (in advance)

| Claim | Falsified if |
|---|---|
| C1 | The upper bound of the 95% interval of the mean net return per trade is below 0 |
| C2 | The upper bound of the 95% interval of the net profit factor is below 1.2 |
| C3 | The mean net return per trade is not above percentile 95 of Null A |

After a null result: no other thresholds (80, 95), no other markets, no filters. If a claim stands: "not falsified in this measurement", not "works".

## 10. What I report, whatever the outcome

Number of trades (against 765), win rate (95%), mean net return (95%), profit factor (95%), ending equity (against 177,139), deepest drawdown, percentiles against Null A and Null B, cost table, year table, K1 B, the number of trades over an ex-dividend date and their effect, first and second half of the period. Not tested: borrowing cost per year, closing and opening auction prices against the Yahoo prices.

## 11. Next step

1. Choices made (24 Dec 2026, all proposals). SHA-256 of this version in the measurement log.
2. Script `fxi_overnight.py`; self-test and noise check from 7.
3. Fetch data (Yahoo, FXI daily, with dividends), data check on prices only.
4. Run. Look at the control group first.
5. Code and data on GitHub before publication.
