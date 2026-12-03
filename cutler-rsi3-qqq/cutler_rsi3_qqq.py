#!/usr/bin/env python3
"""
Nullius Research, test U: three-day Cutler RSI below 10 on QQQ (daily), against a control group.
Hypothesis: hypothese-cutler-rsi3-qqq.md v1.0 (3 Dec 2026, K1-K6 option A). Nothing in here may change after the first real run.

Rule (long only, daily bars):
  RSI       Cutler RSI(3): simple mean of gains and of losses over the last 3 close-to-close changes; loss 0 -> 100
  signal    on the close of day t: RSI(t) < 10 (K1 A, a level); --signal cross: RSI(t) < 10 and RSI(t-1) >= 10
  entry     open of day t+1 (entry day e)
  exit      first check day k with close(k) > close(k-1); first check day = e (K2 A) or e+1 (--first-check 1);
            sell at the open of day k+1. No stop, no target, no time limit.
            If k+1 lies beyond the period: close on the last close of the period and flag the trade as open.
  one position at a time; a signal during an open trade is dropped; a signal on day k itself counts (entry at open k+1)
Return per trade: open(exit) / open(entry) - 1 - costs (round trip, basis points).

Controls (10,000 runs, seed 38):
  Null A (decisive for C3): a sequential process like the rule. Every trading day in the period becomes a fake signal
          with probability p, then the rule's own handling and exit. p is set so the mean number of trades equals the
          rule's (bisection, 18 steps of 40 runs).
  Null B (supplementary): random signal days from all trading days, greedy, one position at a time, each fake trade
          gets the duration of a real trade (real durations, shuffled).

Usage:
  python cutler_rsi3_qqq.py prices.csv [--start 1999-03-10] [--end 2026-11-27] [--col close|adjclose]
         [--signal level|cross] [--first-check 0|1] [--cost-bps 2] [--runs 10000] [--seed 38] [--trades out.csv]
  python cutler_rsi3_qqq.py --selftest
  python cutler_rsi3_qqq.py --synthetic 24          (random walks, before real data; seed 7, 2,000 runs per set)
CSV columns: date,open,high,low,close[,adjclose],volume (date as YYYY-MM-DD).
"""
import argparse, csv
import numpy as np

N_RSI, RSI_IN = 3, 10.0
WARMUP = N_RSI          # first RSI value at index 3 (the fourth trading day)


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


def rsi_cutler(c, n=N_RSI):
    delta = np.diff(c, prepend=np.nan)
    up = np.where(delta > 0, delta, 0.0); dn = np.where(delta < 0, -delta, 0.0)
    r = np.full(len(c), np.nan)
    for i in range(n, len(c)):
        au = up[i - n + 1:i + 1].mean(); ad = dn[i - n + 1:i + 1].mean()
        r[i] = 100.0 if ad == 0 else 100 - 100 / (1 + au / ad)
    return r


def signals(rsi, kind="level"):
    ok = ~np.isnan(rsi)
    low = np.zeros(len(rsi), bool); low[ok] = rsi[ok] < RSI_IN
    if kind == "level":
        return low
    prev = np.zeros(len(rsi), bool); prev[1:] = ok[:-1] & (np.nan_to_num(rsi[:-1], nan=0.0) >= RSI_IN)
    return low & prev


def next_up(c):
    """nu[i] = smallest k >= i with close(k) > close(k-1); len(c) if none."""
    n = len(c); nu = np.full(n + 2, n, dtype=np.int64)
    up = np.zeros(n, bool); up[1:] = c[1:] > c[:-1]
    for i in range(n - 1, -1, -1):
        nu[i] = i if up[i] else nu[i + 1]
    return nu


def trade_from(s, nu, hi, first_check):
    """Signal on day s -> (entry e, exit day x, exit-signal day k, open_at_end). Exit at open x = k + 1."""
    e = s + 1
    k = nu[e + first_check]
    if k + 1 <= hi:
        return e, k + 1, k, False
    return e, hi, hi, True


def run_rule(sig, nu, lo, hi, first_check):
    tr, dropped, i = [], 0, max(lo, WARMUP)
    while i <= hi - 1:
        if sig[i]:
            e, x, k, op = trade_from(i, nu, hi, first_check)
            tr.append((e, x, op))
            dropped += int(sig[i + 1:k].sum())     # signals strictly inside the trade; day k itself counts
            if op:
                break
            i = k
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


def seq_trades(nu, lo, hi, prob, rng, first_check):
    """Null A: each day in [max(lo,WARMUP), hi-1] is a fake signal with probability prob; the rule's own handling."""
    start = max(lo, WARMUP)
    cand = start + np.flatnonzero(rng.random(hi - start) < prob)
    tr, nxt = [], start
    for s in cand:
        if s < nxt:
            continue
        e, x, k, op = trade_from(s, nu, hi, first_check)
        tr.append((e, x, op))
        if op:
            break
        nxt = k
    return tr


def calibrate(nu, lo, hi, n, rng, first_check):
    a, b = 0.0, 1.0
    for _ in range(18):
        m = (a + b) / 2
        k = np.mean([len(seq_trades(nu, lo, hi, m, rng, first_check)) for _ in range(40)])
        a, b = (m, b) if k < n else (a, m)
    return (a + b) / 2


def greedy_dur(lo, hi, durs, rng):
    """Null B: random signal days, each fake trade gets a real (shuffled) duration; no overlap; closed trades only."""
    start = max(lo, WARMUP)
    dq = list(rng.permutation(durs)); taken = []; busy = np.zeros(hi + 2, bool)
    for s in start + rng.permutation(hi - start):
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


def evaluate(o, l, c, lo, hi, cost, runs, rng, signal="level", first_check=0, with_nulls=True):
    rsi = rsi_cutler(c); sig = signals(rsi, signal); nu = next_up(c)
    tr, dropped = run_rule(sig, nu, lo, hi, first_check)
    n = len(tr)
    if n == 0:
        return None
    r = rets(o, c, tr, cost); g = rets(o, c, tr, 0.0)
    durs = np.array([x - e for e, x, _ in tr])
    days = hi - max(lo, WARMUP) + 1
    res = dict(n=n, dropped=dropped, win=int((r > 0).sum()), wr=(r > 0).mean(), wr_gross=(g > 0).mean(),
               mean=r.mean(), pf=pf(r), pf_gross=pf(g), dd=dd_100k(r), trades=tr, r=r, durs=durs, rsi=rsi,
               days=days, rsi_low=int(signals(rsi, "level")[max(lo, WARMUP):hi].sum()), sigs=int(sig[max(lo, WARMUP):hi].sum()),
               open_end=sum(1 for t in tr if t[2]))
    res["wr_ci"] = wilson(res["win"], n)
    res["mean_ci"], res["pf_ci"] = boot(r, rng)
    if with_nulls:
        p = calibrate(nu, lo, hi, n, rng, first_check)
        mA = np.empty(runs); cntA = np.empty(runs)
        for k in range(runs):
            t = seq_trades(nu, lo, hi, p, rng, first_check); cntA[k] = len(t)
            mA[k] = rets(o, c, t, cost).mean() if t else np.nan
        mB = np.empty(runs); shortB = 0
        for k in range(runs):
            t = greedy_dur(lo, hi, durs[[not t_[2] for t_ in tr]] if res["open_end"] else durs, rng)
            shortB += len(t) < n - res["open_end"]
            mB[k] = rets(o, c, t, cost).mean() if t else np.nan
        res.update(p=p, pctA=pct(r.mean(), mA), nullA=np.nanpercentile(mA, [5, 50, 95]), cntA=float(cntA.mean()),
                   geA=int(np.sum(mA >= r.mean())), pctB=pct(r.mean(), mB), nullB=np.nanpercentile(mB, [5, 50, 95]),
                   shortB=shortB, mA=mA, mB=mB)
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
    pa, pb, wr, nn = [], [], [], []
    for k in range(nsets):
        o, h, l, c = fake_market(rng, ndays)
        res = evaluate(o, l, c, 0, ndays - 1, 0.0002, runs, rng)
        pa.append(res["pctA"]); pb.append(res["pctB"]); wr.append(res["wr"]); nn.append(res["n"])
        print(f"set {k+1:2d}: trades {res['n']:4d}  win {100*res['wr']:5.1f}%  PF {res['pf']:5.2f}  mean {100*res['mean']:+.3f}%  "
              f"NullA med {100*res['nullA'][1]:+.3f}% (trades {res['cntA']:.0f})  pctA {res['pctA']:5.1f}  "
              f"NullB med {100*res['nullB'][1]:+.3f}%  pctB {res['pctB']:5.1f}")
    pa, pb = np.array(pa), np.array(pb)
    print(f"\nmean trades {np.mean(nn):.0f}  mean win rate {100*np.mean(wr):.1f}% (range {100*min(wr):.1f}-{100*max(wr):.1f})")
    print(f"pctA mean {pa.mean():.1f}  above 95: {np.sum(pa > 95)} of {nsets}   (threshold: mean 35-65, at most 2 above 95; decisive)")
    print(f"pctB mean {pb.mean():.1f}  above 95: {np.sum(pb > 95)} of {nsets}   (same threshold; supplementary, dropped from run 01 if outside)")
    okA = 35 <= pa.mean() <= 65 and np.sum(pa > 95) <= 2
    okB = 35 <= pb.mean() <= 65 and np.sum(pb > 95) <= 2
    print("NOISE CHECK Null A", "PASSED" if okA else "FAILED", "| Null B", "PASSED" if okB else "FAILED")


def selftest():
    ok = 0
    def check(cond, name):
        nonlocal ok
        assert cond, name
        ok += 1; print(f"  ok  {name}")
    # 1 Cutler RSI by hand: closes 10, 11, 12, 10 -> gains 1,1,0 losses 0,0,2 -> (2/3)/(2/3) = 1 -> 50
    check(abs(rsi_cutler(np.array([10, 11, 12, 10.0]))[-1] - 50) < 1e-12, "Cutler RSI 50")
    # 2 closes 10, 9, 8, 7.9 -> gains 0, losses 1,1,0.1 -> RSI 0; first three values NaN
    r = rsi_cutler(np.array([10, 9, 8, 7.9]))
    check(np.isnan(r[:3]).all() and abs(r[3]) < 1e-12, "Cutler RSI 0 and warm-up")
    # 3 only gains -> 100; 4 closes 10, 11, 10, 10.1: gains 1,0,0.1 losses 0,1,0 -> 1.1/1 -> 100-100/2.1
    check(rsi_cutler(np.array([1, 2, 3, 4.0]))[-1] == 100, "Cutler RSI 100")
    check(abs(rsi_cutler(np.array([10, 11, 10, 10.1]))[-1] - (100 - 100 / 2.1)) < 1e-9, "Cutler RSI mixed")
    # 5 simple mean over exactly 3 changes (a large old move drops out)
    check(abs(rsi_cutler(np.array([100, 10, 11, 12, 10.0]))[-1] - 50) < 1e-12, "Cutler RSI window 3")
    # 6 signal level vs cross
    rr = np.array([np.nan, np.nan, np.nan, 5, 8, 20, 9.99, 10.0])
    check(list(signals(rr, "level")) == [False, False, False, True, True, False, True, False], "signal level (< 10, 10 itself not)")
    check(list(signals(rr, "cross")) == [False, False, False, False, False, False, True, False], "signal cross")
    # 8 exit: entry day close above signal-day close -> exit at open of entry day + 1 (K2 A)
    c = np.array([10, 9, 8, 7, 7.5, 7.2, 7.1, 8, 9, 9.5])
    nu = next_up(c)
    check(trade_from(3, nu, 9, 0) == (4, 5, 4, False), "exit K2 A: up close on entry day")
    check(trade_from(3, nu, 9, 1) == (4, 8, 7, False), "exit K2 B: from the day after entry")
    # 10 equal close is not higher
    c2 = np.array([10, 9, 8, 8, 8, 8.5, 8.4]); nu2 = next_up(c2)
    check(trade_from(2, nu2, 6, 0) == (3, 6, 5, False), "equal close does not exit")
    # 11 open trade at the end
    c3 = np.array([10, 9, 8, 7, 6, 5.0]); nu3 = next_up(c3)
    check(trade_from(2, nu3, 5, 0) == (3, 5, 5, True), "open at end")
    # 12 rule: signal inside trade dropped, signal on exit-signal day counts (re-entry at the exit open)
    c4 = np.array([10, 9, 8, 7, 6, 7, 6.5, 6, 6.5, 7, 7.5, 8.0]); nu4 = next_up(c4)
    sig = np.zeros(12, bool); sig[[3, 4, 5, 7]] = True
    tr, dr = run_rule(sig, nu4, 0, 11, 0)
    # signal 3 -> e4: close4 6 < 7, close5 7 > 6 -> k5, exit open 6; dropped: sig[4] (inside); sig[5] on day k counts -> e6:
    # close6 6.5 < 7, close7 6 < 6.5, close8 6.5 > 6 -> k8, exit 9; sig[7] inside -> dropped
    check(tr == [(4, 6, False), (6, 9, False)] and dr == 2, f"rule trades {tr} dropped {dr}")
    # 13 returns with costs at the open, and open trade at the close
    o = np.arange(1, 13, dtype=float)
    check(np.allclose(rets(o, c4, [(4, 6, False)], 0.0002), [7 / 5 - 1 - 0.0002]), "return open to open minus costs")
    check(np.allclose(rets(o, c4, [(4, 11, True)], 0.0), [8 / 5 - 1]), "open trade closed at last close")
    # 15 low excursion: days e .. x-1 plus the exit open
    l = np.array([9, 9, 9, 9, 4.5, 4.0, 9, 9, 9, 9, 9, 9.0])
    check(np.allclose(low_excursion(o, l, [(4, 6, False)]), [4.0 / 5 - 1]), "lowest low during trade")
    # 16 Null A with prob 1 takes every possible day: equals the rule with sig all True
    rng = np.random.default_rng(0)
    allsig = np.ones(12, bool)
    check(seq_trades(nu4, 0, 11, 1.0, rng, 0) == run_rule(allsig, nu4, 0, 11, 0)[0], "Null A prob 1 = rule on every day")
    # 17 Null B: no overlap, durations from the list
    t = greedy_dur(0, 200, np.array([3, 1, 2, 5]), np.random.default_rng(1))
    spans = sorted((e, x) for e, x, _ in t)
    check(len(t) == 4 and all(a[1] < b[0] for a, b in zip(spans, spans[1:])) and sorted(x - e for e, x in spans) == [1, 2, 3, 5],
          "Null B durations and no overlap")
    print(f"SELFTEST PASSED ({ok} checks)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="?")
    ap.add_argument("--start", default="1999-03-10"); ap.add_argument("--end", default=None)
    ap.add_argument("--col", default="close"); ap.add_argument("--signal", default="level")
    ap.add_argument("--first-check", type=int, default=0)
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
    res = evaluate(o, l, c, lo, hi, a.cost_bps / 1e4, a.runs, rng, a.signal, a.first_check, not a.no_nulls)
    print(f"test U v1.0 | data {d[0]} to {d[-1]} ({len(d)} days, {a.col}); period {d[lo]} to {d[hi]}; signals from {d[max(lo, WARMUP)]}; "
          f"signal {a.signal}; first check entry+{a.first_check}; costs {a.cost_bps} bp; runs {a.runs}; seed {a.seed}")
    if res is None:
        print("no trades"); return
    print(f"funnel: days {res['days']}  RSI3<10 days {res['rsi_low']}  signals {res['sigs']}  dropped in trade {res['dropped']}  "
          f"trades {res['n']}  open at end {res['open_end']}")
    print(f"win rate {100*res['wr']:.1f}% ({100*res['wr_ci'][0]:.1f}-{100*res['wr_ci'][1]:.1f}), gross {100*res['wr_gross']:.1f}%")
    print(f"mean net {100*res['mean']:+.3f}% ({100*res['mean_ci'][0]:+.3f} to {100*res['mean_ci'][1]:+.3f})")
    print(f"PF net {res['pf']:.2f} ({res['pf_ci'][0]:.2f}-{res['pf_ci'][1]:.2f}), gross {res['pf_gross']:.2f}")
    le = low_excursion(o, l, res["trades"])
    print(f"worst trade {100*res['r'].min():+.2f}%  best trade {100*res['r'].max():+.2f}%  lowest daily low {100*le.min():+.2f}%  "
          f"mean duration {res['durs'].mean():.2f} days  time in market {100*res['durs'].sum()/res['days']:.1f}%  drawdown at $100k {res['dd']:,.0f}")
    print(f"buy and hold {d[lo]} to {d[hi]}: {100*(c[hi]/o[lo]-1):+.1f}%  (open of first day to last close)")
    if not a.no_nulls:
        print(f"Null A (sequential, same exit; p {res['p']:.5f}, mean trades {res['cntA']:.1f}) 5/50/95: "
              f"{100*res['nullA'][0]:+.3f} / {100*res['nullA'][1]:+.3f} / {100*res['nullA'][2]:+.3f}%  -> percentile {res['pctA']:.1f}  "
              f"(runs >= rule: {res['geA']} of {a.runs})")
        print(f"Null B (shuffled durations) 5/50/95: {100*res['nullB'][0]:+.3f} / {100*res['nullB'][1]:+.3f} / {100*res['nullB'][2]:+.3f}%  "
              f"-> percentile {res['pctB']:.1f}  (runs with fewer trades: {res['shortB']})")
        if a.save_nulls:
            np.savez(a.save_nulls, mA=res["mA"], mB=res["mB"])
    if a.trades:
        with open(a.trades, "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["signal_date", "rsi3", "entry_date", "entry_open", "exit_date", "exit_price", "exit_at", "days", "net_return", "open_at_end"])
            for (e, x, op), r in zip(res["trades"], res["r"]):
                w.writerow([d[e - 1], f"{res['rsi'][e-1]:.4f}", d[e], f"{o[e]:.4f}", d[x], f"{(c[x] if op else o[x]):.4f}",
                            "close" if op else "open", x - e, f"{r:.6f}", int(op)])


if __name__ == "__main__":
    main()
