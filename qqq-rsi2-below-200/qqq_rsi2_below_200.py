#!/usr/bin/env python3
"""
Nullius Research, test AB: RSI(2) below 20 while QQQ is below its 200-day average (daily), against control groups.
Hypothesis: hypothese-qqq-rsi2-below-200.md v1.0 (20 Dec 2026, K1-K7 option A). Nothing in here may change after the
first real run. Based on the script of test U (cutler_rsi3_qqq.py).

Rule (long only, daily bars):
  RSI       Wilder RSI(2) on the close (K1 A); seed = simple mean of the first 2 changes, then smoothing 1/2.
            --rsi cutler: simple mean of gains and losses over the last 2 changes (sensitivity)
  MA200     simple mean of the last 200 closes (K2 A); --ma ema: exponential, alpha 2/201, seeded with the SMA (sensitivity)
  signal    on the close of day t: RSI(t) < 20 and close(t) < MA200(t)  (--regime below, the rule)
            --regime above: close(t) > MA200(t) (classic mirror, sensitivity); --regime none: no MA filter (sensitivity)
  entry     open of day t+1 (entry day e)
  exit      first check day k with RSI(k) > 50; first check day = e (K3 A) or e+1 (--first-check 1);
            sell at the open of day k+1. No stop, no target, no time limit.
            If k+1 lies beyond the period: close on the last close of the period and flag the trade as open.
  one position at a time; a signal during an open trade is dropped
Return per trade: open(exit) / open(entry) - 1 - costs (round trip, basis points).

Controls (10,000 runs, seed 38):
  Null A (decisive for C4): random signal days from all trading days with an MA200, same number of trades, one
          position at a time, each fake trade gets the holding time of a real closed trade (shuffled).
  Null B (supplementary): a sequential process with the rule's own exit (RSI > 50). Every trading day becomes a fake
          signal with probability p; p is set so the mean number of trades equals the rule's (bisection, 18 x 40 runs).
  Null C (supplementary): like Null A, but signal days only from days with close < MA200.

Usage:
  python qqq_rsi2_below_200.py prices.csv [--start 1999-03-10] [--end 2026-11-27] [--col close|adjclose]
         [--rsi wilder|cutler] [--ma sma|ema] [--regime below|above|none] [--first-check 0|1] [--cost-bps 2]
         [--runs 10000] [--seed 38] [--trades out.csv] [--no-nulls] [--save-nulls f.npz]
  python qqq_rsi2_below_200.py --selftest
  python qqq_rsi2_below_200.py --synthetic 24          (random walks, before real data; seed 7, 2,000 runs per set)
CSV columns: date,open,high,low,close[,adjclose],volume (date as YYYY-MM-DD).
"""
import argparse, csv
import numpy as np

N_RSI, RSI_IN, RSI_OUT, N_MA = 2, 20.0, 50.0, 200
WARMUP = N_MA - 1          # first MA200 value at index 199 (the 200th trading day)


def load(path, col="close"):
    rows = []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            if any(row.get(k) in (None, "", "null", "None") for k in ("open", "high", "low", "close", col)):
                continue
            rows.append(row)
    d = np.array([r["date"][:10] for r in rows])
    o, h, l, c = (np.array([float(r[k]) for r in rows]) for k in ("open", "high", "low", "close"))
    if col != "close":
        f = np.array([float(r[col]) for r in rows]) / c
        o, h, l, c = o * f, h * f, l * f, c * f
    return d, o, h, l, c


def rsi_wilder(c, n=N_RSI):
    delta = np.diff(c, prepend=np.nan)
    up = np.where(delta > 0, delta, 0.0); dn = np.where(delta < 0, -delta, 0.0)
    r = np.full(len(c), np.nan)
    if len(c) <= n:
        return r
    au = up[1:n + 1].mean(); ad = dn[1:n + 1].mean()
    for i in range(n, len(c)):
        if i > n:
            au = (au * (n - 1) + up[i]) / n; ad = (ad * (n - 1) + dn[i]) / n
        r[i] = 100.0 if ad == 0 else 100 - 100 / (1 + au / ad)
    return r


def rsi_cutler(c, n=N_RSI):
    delta = np.diff(c, prepend=np.nan)
    up = np.where(delta > 0, delta, 0.0); dn = np.where(delta < 0, -delta, 0.0)
    r = np.full(len(c), np.nan)
    for i in range(n, len(c)):
        au = up[i - n + 1:i + 1].mean(); ad = dn[i - n + 1:i + 1].mean()
        r[i] = 100.0 if ad == 0 else 100 - 100 / (1 + au / ad)
    return r


def moving_avg(c, kind="sma", n=N_MA):
    m = np.full(len(c), np.nan)
    if len(c) < n:
        return m
    cs = np.concatenate([[0.0], np.cumsum(c)])
    if kind == "sma":
        m[n - 1:] = (cs[n:] - cs[:-n]) / n
        return m
    a = 2.0 / (n + 1); m[n - 1] = c[:n].mean()
    for i in range(n, len(c)):
        m[i] = m[i - 1] + a * (c[i] - m[i - 1])
    return m


def signals(rsi, c, ma, regime="below"):
    ok = ~np.isnan(rsi) & ~np.isnan(ma)
    s = np.zeros(len(c), bool)
    low = np.zeros(len(c), bool); low[ok] = rsi[ok] < RSI_IN
    if regime == "below":
        s[ok] = low[ok] & (c[ok] < ma[ok])
    elif regime == "above":
        s[ok] = low[ok] & (c[ok] > ma[ok])
    else:
        s[ok] = low[ok]
    return s


def next_exit(rsi):
    """nx[i] = smallest k >= i with RSI(k) > 50; len(rsi) if none."""
    n = len(rsi); nx = np.full(n + 2, n, dtype=np.int64)
    hit = np.zeros(n, bool); ok = ~np.isnan(rsi); hit[ok] = rsi[ok] > RSI_OUT
    for i in range(n - 1, -1, -1):
        nx[i] = i if hit[i] else nx[i + 1]
    return nx


def trade_from(s, nx, hi, first_check):
    """Signal on day s -> (entry e, exit day x, exit-signal day k, open_at_end). Exit at open x = k + 1."""
    e = int(s) + 1
    k = int(nx[e + first_check])
    if k + 1 <= hi:
        return e, k + 1, k, False
    return e, hi, hi, True


def run_rule(sig, nx, lo, hi, first_check):
    tr, dropped, i = [], 0, max(lo, WARMUP)
    while i <= hi - 1:
        if sig[i]:
            e, x, k, op = trade_from(i, nx, hi, first_check)
            tr.append((e, x, op))
            dropped += int(sig[i + 1:k + 1].sum())   # signals inside the trade (day k itself cannot carry one)
            if op:
                break
            i = k + 1
        else:
            i += 1
    return tr, dropped


def rets(o, c, tr, cost):
    return np.array([(c[x] if op else o[x]) / o[e] - 1 - cost for e, x, op in tr])


def low_excursion(o, l, tr):
    out = []
    for e, x, op in tr:
        last = x if op else x - 1          # days held: e .. x-1 (sold at the open of x)
        lows = [l[e:last + 1].min()] + ([] if op else [o[x]])
        out.append(min(0.0, min(lows) / o[e] - 1))
    return np.array(out)


def dd_100k(r):
    eq = np.concatenate([[0.0], np.cumsum(r * 100000)])
    return float(np.max(np.maximum.accumulate(eq) - eq))


def dd_compound(o, c, tr, cost):
    """100% of equity per trade, compounded, marked to the close daily while in a trade. Returns max drawdown (<= 0)."""
    eq, peak, worst = 1.0, 1.0, 0.0
    for e, x, op in tr:
        last = x if op else x - 1
        for dday in range(e, last + 1):
            v = eq * c[dday] / o[e]
            peak = max(peak, v); worst = min(worst, v / peak - 1)
        eq = eq * ((c[x] if op else o[x]) / o[e] - cost)
        peak = max(peak, eq); worst = min(worst, eq / peak - 1)
    return worst


def seq_trades(nx, lo, hi, prob, rng, first_check):
    """Null B: each day in [max(lo,WARMUP), hi-1] is a fake signal with probability prob; the rule's own handling."""
    start = max(lo, WARMUP)
    cand = start + np.flatnonzero(rng.random(hi - start) < prob)
    tr, nxt = [], start
    for s in cand:
        if s < nxt:
            continue
        e, x, k, op = trade_from(s, nx, hi, first_check)
        tr.append((e, x, op))
        if op:
            break
        nxt = k + 1
    return tr


def calibrate(nx, lo, hi, n, rng, first_check):
    a, b = 0.0, 1.0
    for _ in range(18):
        m = (a + b) / 2
        k = np.mean([len(seq_trades(nx, lo, hi, m, rng, first_check)) for _ in range(40)])
        a, b = (m, b) if k < n else (a, m)
    return (a + b) / 2


def greedy_dur(cand_days, hi, durs, rng):
    """Null A / C: random signal days from cand_days, each fake trade gets a real (shuffled) duration; no overlap."""
    dq = list(rng.permutation(durs)); taken = []; busy = np.zeros(hi + 2, bool)
    for s in rng.permutation(cand_days):
        if not dq:
            break
        e = s + 1; x = e + dq[0]
        if x > hi or busy[e:x + 1].any():
            continue
        busy[e:x + 1] = True; taken.append((e, x, False)); dq.pop(0)
    return taken


def pct(x, dist):
    dist = dist[~np.isnan(dist)]
    return 100.0 * (np.sum(dist < x) + 0.5 * np.sum(dist == x)) / len(dist)


def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; m = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return m - h, m + h


def pf(r):
    return r[r > 0].sum() / -r[r < 0].sum() if (r < 0).any() else np.inf


def boot(r, rng, B=10000):
    idx = rng.integers(0, len(r), (B, len(r)))
    s = r[idx]
    m = s.mean(1)
    pos = np.where(s > 0, s, 0).sum(1); neg = -np.where(s < 0, s, 0).sum(1)
    p = np.where(neg > 0, pos / np.where(neg > 0, neg, 1), np.inf)
    return (np.percentile(m, 2.5), np.percentile(m, 97.5)), (np.percentile(p, 2.5), np.percentile(p, 97.5))


def evaluate(o, l, c, lo, hi, cost, runs, rng, rsi_kind="wilder", ma_kind="sma", regime="below", first_check=0,
             with_nulls=True):
    rsi = rsi_wilder(c) if rsi_kind == "wilder" else rsi_cutler(c)
    ma = moving_avg(c, ma_kind)
    sig = signals(rsi, c, ma, regime); nx = next_exit(rsi)
    tr, dropped = run_rule(sig, nx, lo, hi, first_check)
    n = len(tr)
    if n == 0:
        return None
    start = max(lo, WARMUP)
    r = rets(o, c, tr, cost); g = rets(o, c, tr, 0.0)
    durs = np.array([x - e for e, x, _ in tr])
    closed = np.array([not t[2] for t in tr])
    days = hi - start + 1
    below = np.zeros(len(c), bool); okm = ~np.isnan(ma); below[okm] = c[okm] < ma[okm]
    res = dict(n=n, dropped=dropped, win=int((r > 0).sum()), wr=(r > 0).mean(), wr_gross=(g > 0).mean(),
               mean=r.mean(), pf=pf(r), pf_gross=pf(g), dd=dd_100k(r), ddc=dd_compound(o, c, tr, cost), trades=tr,
               r=r, durs=durs, rsi=rsi, ma=ma, days=days, below_days=int(below[start:hi + 1].sum()),
               sigs=int(sig[start:hi].sum()), open_end=int((~closed).sum()))
    res["wr_ci"] = wilson(res["win"], n)
    res["mean_ci"], res["pf_ci"] = boot(r, rng)
    if with_nulls:
        dc = durs[closed]; nc = len(dc)
        all_days = np.arange(start, hi)
        reg_days = all_days[below[start:hi]]
        mA = np.empty(runs); shortA = 0
        for k in range(runs):
            t = greedy_dur(all_days, hi, dc, rng); shortA += len(t) < nc
            mA[k] = rets(o, c, t, cost).mean() if t else np.nan
        p = calibrate(nx, lo, hi, n, rng, first_check)
        mB = np.empty(runs); cntB = np.empty(runs)
        for k in range(runs):
            t = seq_trades(nx, lo, hi, p, rng, first_check); cntB[k] = len(t)
            mB[k] = rets(o, c, t, cost).mean() if t else np.nan
        mC = np.empty(runs); shortC = 0
        for k in range(runs):
            t = greedy_dur(reg_days, hi, dc, rng); shortC += len(t) < nc
            mC[k] = rets(o, c, t, cost).mean() if t else np.nan
        res.update(pctA=pct(r.mean(), mA), nullA=np.nanpercentile(mA, [5, 50, 95]), geA=int(np.sum(mA >= r.mean())),
                   shortA=shortA, p=p, pctB=pct(r.mean(), mB), nullB=np.nanpercentile(mB, [5, 50, 95]),
                   cntB=float(cntB.mean()), geB=int(np.sum(mB >= r.mean())), pctC=pct(r.mean(), mC),
                   nullC=np.nanpercentile(mC, [5, 50, 95]), geC=int(np.sum(mC >= r.mean())), shortC=shortC,
                   mA=mA, mB=mB, mC=mC)
    return res


def fake_market(rng, ndays, mu=0.0004, sig=0.018):
    c = 100 * np.exp(np.cumsum(rng.normal(mu - sig * sig / 2, sig, ndays)))
    prev = np.concatenate([[100.0], c[:-1]])
    o = prev * (1 + rng.normal(0, 0.004, ndays))
    hi_ = np.maximum(o, c) * (1 + np.abs(rng.normal(0, 0.006, ndays)))
    lo_ = np.minimum(o, c) * (1 - np.abs(rng.normal(0, 0.006, ndays)))
    return o, hi_, lo_, c


def synthetic(nsets, runs, seed):
    rng = np.random.default_rng(seed)
    ndays = 6950
    pa, pb, pc, wr, nn = [], [], [], [], []
    for k in range(nsets):
        o, h, l, c = fake_market(rng, ndays)
        res = evaluate(o, l, c, 0, ndays - 1, 0.0002, runs, rng)
        pa.append(res["pctA"]); pb.append(res["pctB"]); pc.append(res["pctC"]); wr.append(res["wr"]); nn.append(res["n"])
        print(f"set {k+1:2d}: trades {res['n']:4d}  win {100*res['wr']:5.1f}%  PF {res['pf']:5.2f}  mean {100*res['mean']:+.3f}%  "
              f"A med {100*res['nullA'][1]:+.3f}% pct {res['pctA']:5.1f}  B med {100*res['nullB'][1]:+.3f}% pct {res['pctB']:5.1f}  "
              f"C med {100*res['nullC'][1]:+.3f}% pct {res['pctC']:5.1f}")
    pa, pb, pc = np.array(pa), np.array(pb), np.array(pc)
    print(f"\nmean trades {np.mean(nn):.0f} (range {min(nn)}-{max(nn)})  mean win rate {100*np.mean(wr):.1f}% "
          f"(range {100*min(wr):.1f}-{100*max(wr):.1f})")
    out = []
    for name, v, role in (("A", pa, "decisive"), ("B", pb, "supplementary"), ("C", pc, "supplementary")):
        okv = 35 <= v.mean() <= 65 and np.sum(v > 95) <= 2
        out.append(f"Null {name} {'PASSED' if okv else 'FAILED'}")
        print(f"pct{name} mean {v.mean():.1f}  above 95: {np.sum(v > 95)} of {nsets}   (threshold: mean 35-65, at most 2 above 95; {role})")
    print("NOISE CHECK " + " | ".join(out))


def selftest():
    ok = 0
    def check(cond, name):
        nonlocal ok
        assert cond, name
        ok += 1; print(f"  ok  {name}")
    # 1 Wilder RSI(2) by hand: closes 10, 11, 10.5, 10.8 -> changes +1, -0.5, +0.3
    #   day 2 seed: gain (1+0)/2 = 0.5, loss (0+0.5)/2 = 0.25 -> RS 2 -> 66.667
    #   day 3: gain 0.5/2 + 0.3/2 = 0.4, loss 0.25/2 + 0 = 0.125 -> RS 3.2 -> 100 - 100/4.2
    r = rsi_wilder(np.array([10, 11, 10.5, 10.8]))
    check(np.isnan(r[:2]).all() and abs(r[2] - 200 / 3) < 1e-9 and abs(r[3] - (100 - 100 / 4.2)) < 1e-9, "Wilder RSI(2) by hand")
    # 2 only losses -> 0, only gains -> 100
    check(abs(rsi_wilder(np.array([10, 9, 8, 7.0]))[-1]) < 1e-12 and rsi_wilder(np.array([1, 2, 3, 4.0]))[-1] == 100, "Wilder RSI 0 and 100")
    # 3 Cutler RSI(2): closes 10, 11, 10.5 -> (1/2)/(0.5/2) = 2 -> 66.667; window of exactly 2 changes
    check(abs(rsi_cutler(np.array([10, 11, 10.5]))[-1] - 200 / 3) < 1e-9 and
          abs(rsi_cutler(np.array([100, 10, 11, 10.5]))[-1] - 200 / 3) < 1e-9, "Cutler RSI(2) and window")
    # 4 SMA200 on 1..250: value at index 199 = mean(1..200) = 100.5; NaN before
    x = np.arange(1, 251, dtype=float); m = moving_avg(x)
    check(np.isnan(m[198]) and abs(m[199] - 100.5) < 1e-9 and abs(m[249] - 150.5) < 1e-9, "SMA200 and warm-up")
    # 5 EMA200 seeded with SMA, then alpha 2/201
    me = moving_avg(x, "ema")
    check(abs(me[199] - 100.5) < 1e-9 and abs(me[200] - (100.5 + 2 / 201 * (201 - 100.5))) < 1e-9, "EMA200 seed and step")
    # 6 signal: both conditions; RSI exactly 20 not; close exactly at MA not; NaN never
    rr = np.array([np.nan, 10, 10, 20, 10, 19.9]); cc = np.array([5, 5, 6, 5, 5, 5.0]); mm = np.array([6, 6, 6, 6, 5, np.nan])
    check(list(signals(rr, cc, mm, "below")) == [False, True, False, False, False, False], "signal below (edges excluded)")
    check(list(signals(rr, cc, mm, "above")) == [False, False, False, False, False, False] and
          list(signals(rr, cc, mm, "none")) == [False, True, True, False, True, False], "signal above and none")
    # 8 exit K3 A: RSI > 50 on the entry day itself -> sell at the open of entry day + 1; K3 B from the day after
    rs = np.array([np.nan, np.nan, 10, 60, 40, 30, 55, 70, 50, 51])
    nx = next_exit(rs)
    check(trade_from(2, nx, 9, 0) == (3, 4, 3, False), "exit K3 A: RSI above 50 on entry day")
    check(trade_from(2, nx, 9, 1) == (3, 7, 6, False), "exit K3 B: from the day after entry")
    # 10 RSI exactly 50 is not above
    rs2 = np.array([np.nan, np.nan, 10, 50, 50, 50.01, 10]); nx2 = next_exit(rs2)
    check(trade_from(2, nx2, 6, 0) == (3, 6, 5, False), "RSI 50 does not exit")
    # 11 open trade at the end
    rs3 = np.array([np.nan, np.nan, 10, 20, 30, 40.0]); nx3 = next_exit(rs3)
    check(trade_from(2, nx3, 5, 0) == (3, 5, 5, True), "open at end")
    # 12 rule: signal inside trade dropped; next trade from the day after the exit-signal day
    rs4 = np.array([50, 50, 10, 15, 40, 60, 10, 30, 55, 40, 45, 48.0]); nx4 = next_exit(rs4)
    sig = np.zeros(12, bool); sig[[2, 3, 6]] = True
    global WARMUP
    w0 = WARMUP; WARMUP = 0
    tr, dr = run_rule(sig, nx4, 0, 11, 0)
    # signal 2 -> e3: RSI3 15, RSI4 40, RSI5 60 -> k5, exit open 6; sig[3] dropped; sig[6] -> e7: RSI7 30, RSI8 55 -> k8, exit 9
    check(tr == [(3, 6, False), (7, 9, False)] and dr == 1, f"rule trades {tr} dropped {dr}")
    # 13 returns with costs at the open, and open trade at the close
    o = np.arange(1, 13, dtype=float); c4 = np.arange(1, 13, dtype=float) + 0.5
    check(np.allclose(rets(o, c4, [(3, 6, False)], 0.0002), [7 / 4 - 1 - 0.0002]), "return open to open minus costs")
    check(np.allclose(rets(o, c4, [(3, 11, True)], 0.0), [12.5 / 4 - 1]), "open trade closed at last close")
    # 15 low excursion: days e .. x-1 plus the exit open
    l = np.array([9, 9, 9, 2.0, 1.0, 9, 9, 9, 9, 9, 9, 9.0])
    check(np.allclose(low_excursion(o, l, [(3, 6, False)]), [1.0 / 4 - 1]), "lowest low during trade")
    # 16 compounded drawdown: trade 1 entry 100, closes 90, 80, exit open 110 (+10%); trade 2 entry 100, close 50, exit 100
    oo = np.array([100, 100, 100, 110, 100, 100, 100.0]); cc2 = np.array([100, 90, 80, 100, 50, 100, 100.0])
    check(abs(dd_compound(oo, cc2, [(1, 3, False)], 0.0) - (-0.2)) < 1e-12, "compounded drawdown inside a trade")
    check(abs(dd_compound(oo, cc2, [(1, 3, False), (4, 5, False)], 0.0) - (-0.5)) < 1e-12, "compounded drawdown from new peak")
    # 18 Null B with prob 1 takes every possible day: equals the rule with sig all True
    rng = np.random.default_rng(0)
    check(seq_trades(nx4, 0, 11, 1.0, rng, 0) == run_rule(np.ones(12, bool), nx4, 0, 11, 0)[0], "Null B prob 1 = rule on every day")
    WARMUP = w0
    # 19 Null A / C: no overlap, durations from the list, only from the candidate days
    t = greedy_dur(np.arange(0, 200), 200, np.array([3, 1, 2, 5]), np.random.default_rng(1))
    spans = sorted((e, x) for e, x, _ in t)
    check(len(t) == 4 and all(a[1] < b[0] for a, b in zip(spans, spans[1:])) and sorted(x - e for e, x in spans) == [1, 2, 3, 5],
          "Null A durations and no overlap")
    cd = np.array([10, 50, 90, 130]); t = greedy_dur(cd, 200, np.array([2, 2, 2, 2]), np.random.default_rng(2))
    check(sorted(e - 1 for e, _, _ in t) == [10, 50, 90, 130], "Null C only from regime days")
    print(f"SELFTEST PASSED ({ok} checks)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="?")
    ap.add_argument("--start", default="1999-03-10"); ap.add_argument("--end", default=None)
    ap.add_argument("--col", default="close"); ap.add_argument("--rsi", default="wilder"); ap.add_argument("--ma", default="sma")
    ap.add_argument("--regime", default="below"); ap.add_argument("--first-check", type=int, default=0)
    ap.add_argument("--cost-bps", type=float, default=2.0); ap.add_argument("--runs", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=38); ap.add_argument("--synthetic", type=int, default=0)
    ap.add_argument("--selftest", action="store_true"); ap.add_argument("--trades", default=None)
    ap.add_argument("--no-nulls", action="store_true"); ap.add_argument("--save-nulls", default=None)
    a = ap.parse_args()
    if a.selftest:
        selftest(); return
    if a.synthetic:
        synthetic(a.synthetic, min(a.runs, 2000), 7 if a.seed == 38 else a.seed); return
    d, o, h, l, c = load(a.csv, a.col)
    lo = int(np.searchsorted(d, a.start)); hi = len(d) - 1 if a.end is None else int(np.searchsorted(d, a.end, side="right")) - 1
    rng = np.random.default_rng(a.seed)
    res = evaluate(o, l, c, lo, hi, a.cost_bps / 1e4, a.runs, rng, a.rsi, a.ma, a.regime, a.first_check, not a.no_nulls)
    st = max(lo, WARMUP)
    print(f"test AB v1.0 | data {d[0]} to {d[-1]} ({len(d)} days, {a.col}); period {d[lo]} to {d[hi]}; signals from {d[st]}; "
          f"rsi {a.rsi}; ma {a.ma}; regime {a.regime}; first check entry+{a.first_check}; costs {a.cost_bps} bp; runs {a.runs}; seed {a.seed}")
    if res is None:
        print("no trades"); return
    print(f"funnel: days with MA200 {res['days']}  below MA200 {res['below_days']}  signal days {res['sigs']}  "
          f"dropped in trade {res['dropped']}  trades {res['n']}  open at end {res['open_end']}")
    print(f"win rate {100*res['wr']:.1f}% ({100*res['wr_ci'][0]:.1f}-{100*res['wr_ci'][1]:.1f}), gross {100*res['wr_gross']:.1f}%  "
          f"winners {res['win']} of {res['n']}")
    print(f"mean net {100*res['mean']:+.3f}% ({100*res['mean_ci'][0]:+.3f} to {100*res['mean_ci'][1]:+.3f})")
    print(f"PF net {res['pf']:.2f} ({res['pf_ci'][0]:.2f}-{res['pf_ci'][1]:.2f}), gross {res['pf_gross']:.2f}")
    le = low_excursion(o, l, res["trades"])
    iw = int(np.argmin(res["r"]))
    print(f"worst trade {100*res['r'].min():+.2f}% (entry {d[res['trades'][iw][0]]})  best trade {100*res['r'].max():+.2f}%  "
          f"lowest daily low {100*le.min():+.2f}%")
    print(f"mean duration {res['durs'].mean():.2f} days  time in market {100*res['durs'].sum()/res['days']:.1f}%  "
          f"drawdown compounded {100*res['ddc']:.1f}%  drawdown at $100k per trade {res['dd']:,.0f}")
    print(f"buy and hold {d[st]} to {d[hi]}: {100*(c[hi]/o[st]-1):+.1f}%  (open of first signal day to last close)")
    if not a.no_nulls:
        print(f"Null A (random days, shuffled real durations) 5/50/95: {100*res['nullA'][0]:+.3f} / {100*res['nullA'][1]:+.3f} / "
              f"{100*res['nullA'][2]:+.3f}%  -> percentile {res['pctA']:.1f}  (runs >= rule: {res['geA']} of {a.runs}; "
              f"runs with fewer trades: {res['shortA']})")
        print(f"Null B (sequential, same exit; p {res['p']:.5f}, mean trades {res['cntB']:.1f}) 5/50/95: {100*res['nullB'][0]:+.3f} / "
              f"{100*res['nullB'][1]:+.3f} / {100*res['nullB'][2]:+.3f}%  -> percentile {res['pctB']:.1f}  (runs >= rule: {res['geB']})")
        print(f"Null C (random days below MA200, shuffled durations) 5/50/95: {100*res['nullC'][0]:+.3f} / {100*res['nullC'][1]:+.3f} / "
              f"{100*res['nullC'][2]:+.3f}%  -> percentile {res['pctC']:.1f}  (runs >= rule: {res['geC']}; fewer trades: {res['shortC']})")
        if a.save_nulls:
            np.savez(a.save_nulls, mA=res["mA"], mB=res["mB"], mC=res["mC"])
    if a.trades:
        with open(a.trades, "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["signal_date", "rsi2", "close_vs_ma200", "entry_date", "entry_open", "exit_date", "exit_price", "exit_at",
                        "days", "net_return", "low_excursion", "open_at_end"])
            for (e, x, op), r, lx in zip(res["trades"], res["r"], le):
                w.writerow([d[e - 1], f"{res['rsi'][e-1]:.4f}", f"{c[e-1]/res['ma'][e-1]-1:.6f}", d[e], f"{o[e]:.4f}", d[x],
                            f"{(c[x] if op else o[x]):.4f}", "close" if op else "open", x - e, f"{r:.6f}", f"{lx:.6f}", int(op)])


if __name__ == "__main__":
    main()
