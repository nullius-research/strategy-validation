"""Test J: Squeeze Momentum on BTCUSDT 30 min against a control group.

Implements hypothesis v1.0 (15 Nov 2026), Dutch original binding.
Signals are deterministic code. No price data is used for any choice.

Usage:
  python squeeze_control.py noise                 # noise check (section 6)
  python squeeze_control.py selftest              # indicator check on a small series
  python squeeze_control.py run data.csv          # real run, all periods (section 7)

CSV columns: open_time_ms,open,high,low,close,volume (UTC, 30-minute bars).
"""
import sys
import math
import numpy as np
import pandas as pd
from numba import njit

WARMUP = 300
ATR_LEN = 14
ATR_MULT = 2.5
RR = 2.0
MAX_STOP = 0.03       # stop more than 3% from entry: no trade
MIN_TARGET = 0.01     # target less than 1% from entry: no trade
COST_RT = 0.0012      # 0.12% per round trip
STIFF_THR = 25.0
N_NULL = 10000
SEED_NULL = 37
SEED_NOISE = 7

# ---------------------------------------------------------------- indicators

def sma(x, n):
    return pd.Series(x).rolling(n).mean().to_numpy()

def stdev_pop(x, n):
    # Pine ta.stdev is the population standard deviation (biased)
    return pd.Series(x).rolling(n).std(ddof=0).to_numpy()

def true_range(h, l, c):
    pc = np.r_[np.nan, c[:-1]]
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    tr[0] = h[0] - l[0]
    return tr

def rma(x, n):
    # Wilder smoothing as Pine ta.rma: starts with the SMA of the first n values
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    out[n - 1] = np.mean(x[:n])
    a = 1.0 / n
    for i in range(n, len(x)):
        out[i] = a * x[i] + (1 - a) * out[i - 1]
    return out

def alma(x, n=50, offset=0.85, sigma=6.0):
    m = offset * (n - 1)
    s = n / sigma
    i = np.arange(n)
    w = np.exp(-((i - m) ** 2) / (2 * s * s))   # i = 0 is the oldest bar
    w = w / w.sum()
    out = np.full(len(x), np.nan)
    v = np.lib.stride_tricks.sliding_window_view(x, n)
    out[n - 1:] = v @ w
    return out

def linreg_last(x, n):
    # Pine ta.linreg(src, n, 0): least-squares line over the last n values, value at the newest bar
    out = np.full(len(x), np.nan)
    t = np.arange(n, dtype=float)
    tm = t.mean()
    den = ((t - tm) ** 2).sum()
    v = np.lib.stride_tricks.sliding_window_view(x, n)
    ym = v.mean(axis=1)
    slope = ((v - ym[:, None]) * (t - tm)).sum(axis=1) / den
    intercept = ym - slope * tm
    out[n - 1:] = intercept + slope * (n - 1)
    return out

def squeeze(o, h, l, c, length=20, mult=2.0, length_kc=20, mult_kc=1.5):
    # Exactly the public Squeeze Momentum code: dev uses multKC (1.5), not mult
    basis = sma(c, length)
    dev = mult_kc * stdev_pop(c, length)
    upper_bb, lower_bb = basis + dev, basis - dev
    ma = sma(c, length_kc)
    rangema = sma(true_range(h, l, c), length_kc)
    upper_kc, lower_kc = ma + rangema * mult_kc, ma - rangema * mult_kc
    sqz_on = (lower_bb > lower_kc) & (upper_bb < upper_kc)
    sqz_off = (lower_bb < lower_kc) & (upper_bb > upper_kc)
    hh = pd.Series(h).rolling(length_kc).max().to_numpy()
    ll = pd.Series(l).rolling(length_kc).min().to_numpy()
    x = c - ((hh + ll) / 2 + sma(c, length_kc)) / 2
    val = linreg_last(np.nan_to_num(x, nan=0.0), length_kc)
    val[: 2 * length_kc - 2] = np.nan
    return sqz_on, sqz_off, val

def stiffness(c, mab=100, period=60, sm=2, nstd=0.5):
    # Originator's Amibroker code; Amibroker StDev taken as population [assumption]
    ma2 = sma(c, mab) - nstd * stdev_pop(c, mab)
    clma = (c > ma2).astype(float)
    clma[np.isnan(ma2)] = np.nan
    pens = pd.Series(clma).rolling(period).sum().to_numpy()
    stif = pens * 100.0 / period
    return pd.Series(stif).ewm(span=sm, adjust=False, ignore_na=True).mean().to_numpy()

def indicators(df, nstd=0.5):
    o, h, l, c = (df[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    sqz_on, sqz_off, val = squeeze(o, h, l, c)
    ind = {
        "alma": alma(c),
        "sqz_on": sqz_on,
        "sqz_off": sqz_off,
        "val": val,
        "stiff": stiffness(c, nstd=nstd),
        "atr": rma(true_range(h, l, c), ATR_LEN),
    }
    return o, h, l, c, ind

# ---------------------------------------------------------------- trades

@njit(cache=True)
def trade_at(t, d, o, h, l, c, atr, cost_rt):
    """Signal on bar t, direction d (+1/-1). Entry at open[t+1].
    Returns (status, exit_index, net_R, net_pct). status 0 = trade,
    1 = stop filter, 2 = target filter, 3 = stop already beyond entry, 4 = no next bar."""
    n = len(o)
    if t + 1 >= n:
        return 4, -1, 0.0, 0.0
    e = o[t + 1]
    stop = c[t] - d * ATR_MULT * atr[t]
    risk = (e - stop) * d
    if risk <= 0:
        return 3, -1, 0.0, 0.0
    if risk / e > MAX_STOP:
        return 1, -1, 0.0, 0.0
    if RR * risk / e < MIN_TARGET:
        return 2, -1, 0.0, 0.0
    tgt = e + d * RR * risk
    for j in range(t + 1, n):
        if d == 1:
            hit_s = l[j] <= stop
            hit_t = h[j] >= tgt
            if hit_s:  # stop and target in one bar counts as stop
                px = min(o[j], stop) if j > t + 1 else stop
                return 0, j, (px - e) / risk - cost_rt * e / risk, (px - e) / e - cost_rt
            if hit_t:
                px = max(o[j], tgt) if j > t + 1 else tgt
                return 0, j, (px - e) / risk - cost_rt * e / risk, (px - e) / e - cost_rt
        else:
            hit_s = h[j] >= stop
            hit_t = l[j] <= tgt
            if hit_s:
                px = max(o[j], stop) if j > t + 1 else stop
                return 0, j, (e - px) / risk - cost_rt * e / risk, (e - px) / e - cost_rt
            if hit_t:
                px = min(o[j], tgt) if j > t + 1 else tgt
                return 0, j, (e - px) / risk - cost_rt * e / risk, (e - px) / e - cost_rt
    # open at the end of the data: close on the last close
    px = c[n - 1]
    return 0, -(n - 1) - 10, d * (px - e) / risk - cost_rt * e / risk, d * (px - e) / e - cost_rt

def signals(c, ind, lo, hi):
    """Signal bars in [lo, hi) and their direction. Also the funnel counts."""
    idx = np.arange(len(c))
    base = (idx >= max(lo, WARMUP)) & (idx < hi)
    dot = np.zeros(len(c), bool)
    dot[1:] = ind["sqz_off"][1:] & ind["sqz_on"][:-1]
    dirv = np.sign(np.nan_to_num(ind["val"]))
    trend = np.where(c > ind["alma"], 1, np.where(c < ind["alma"], -1, 0))
    agree = dot & (dirv != 0) & (dirv == trend)
    stiff_ok = np.nan_to_num(ind["stiff"], nan=-1) > STIFF_THR
    sig = base & agree & stiff_ok & ~np.isnan(ind["atr"])
    funnel = {
        "bars_after_warmup": int(base.sum()),
        "green_dots": int((base & dot).sum()),
        "direction_equals_trend": int((base & agree).sum()),
        "stiffness_above_25": int((base & agree & stiff_ok).sum()),
        "signals": int(sig.sum()),
    }
    return np.where(sig)[0], dirv.astype(np.int64), funnel

def run_rule(o, h, l, c, ind, lo, hi, cost_rt=COST_RT):
    sig, dirv, funnel = signals(c, ind, lo, hi)
    trades = []
    busy_until = -1
    lapsed = 0
    flt = {1: 0, 2: 0, 3: 0, 4: 0}
    for t in sig:
        if t < busy_until:
            lapsed += 1
            continue
        st, ex, r, p = trade_at(t, int(dirv[t]), o, h, l, c, ind["atr"], cost_rt)
        if st != 0:
            flt[st] += 1
            continue
        open_end = ex < 0
        exi = (-ex - 10) if open_end else ex
        trades.append((t, int(dirv[t]), exi, r, p, open_end))
        busy_until = exi
    funnel.update({"dropped_stop_filter": flt[1], "dropped_target_filter": flt[2],
                   "dropped_stop_beyond_entry": flt[3], "dropped_no_next_bar": flt[4],
                   "lapsed_during_open_trade": lapsed, "trades": len(trades)})
    return trades, funnel

# ---------------------------------------------------------------- control group

@njit(cache=True)
def precompute(o, h, l, c, atr, lo, hi, cost_rt):
    n = hi - lo
    st = np.empty((2, n), np.int64)
    ex = np.empty((2, n), np.int64)
    rr = np.empty((2, n))
    for k in range(n):
        t = lo + k
        for di in range(2):
            d = 1 if di == 0 else -1
            if np.isnan(atr[t]):
                st[di, k] = 9
                ex[di, k] = -1
                rr[di, k] = 0.0
                continue
            s, e, r, p = trade_at(t, d, o, h, l, c, atr, cost_rt)
            st[di, k] = s
            ex[di, k] = e if e >= 0 else (-e - 10)
            rr[di, k] = r
    return st, ex, rr

@njit(cache=True)
def null_runs(st, ex, rr, lo, ntr, nrun, seed, trend_dir, use_trend):
    """v1.1: sequential process through time. From the start (and after each exit)
    wait a random number of bars (geometric, mean = free bars per rule trade), then
    enter on the first bar from there that passes the filters, with a coin-flip
    direction (Null A) or the ALMA trend (Null B). One position at a time; the next
    wait starts at the exit bar. The number of trades per run varies around the
    rule's count; the mean net R per run is used. Returns mean R and trade count."""
    np.random.seed(seed)
    n = st.shape[1]
    out = np.full(nrun, np.nan)
    cnts = np.zeros(nrun, np.int64)
    # free bars per trade in the rule: estimated from the mean holding time of all valid bars
    hold = 0.0
    m = 0
    for k in range(n):
        if st[0, k] == 0:
            hold += ex[0, k] - lo - k
            m += 1
    hold = hold / max(m, 1)
    mean_gap = max(1.0, (n - ntr * hold) / max(ntr, 1))
    p = 1.0 / mean_gap
    for run in range(nrun):
        tot = 0.0
        cnt = 0
        k = 0
        while True:
            k += np.random.geometric(p) - 1
            if k >= n:
                break
            if use_trend:
                d = trend_dir[lo + k]
                di = 0 if d == 1 else 1
                if d == 0:
                    k += 1
                    continue
            else:
                di = 0 if np.random.random() < 0.5 else 1
            while k < n and st[di, k] != 0:
                k += 1
                if use_trend and k < n:
                    d = trend_dir[lo + k]
                    if d != 0:
                        di = 0 if d == 1 else 1
            if k >= n:
                break
            tot += rr[di, k]
            cnt += 1
            k = ex[di, k] - lo
        cnts[run] = cnt
        if cnt > 0:
            out[run] = tot / cnt
    return out, cnts

def null_compare(o, h, l, c, ind, lo, hi, trades, nrun=N_NULL, seed=SEED_NULL, cost_rt=COST_RT):
    lo2 = max(lo, WARMUP)
    st, ex, rr = precompute(o, h, l, c, ind["atr"], lo2, hi, cost_rt)
    trend = np.where(c > ind["alma"], 1, np.where(c < ind["alma"], -1, 0)).astype(np.int64)
    ntr = len(trades)
    real = float(np.mean([t[3] for t in trades])) if ntr else float("nan")
    res = {}
    for name, use_trend, sd in (("A", False, seed), ("B", True, seed + 1)):
        m, cn = null_runs(st, ex, rr, lo2, ntr, nrun, sd, trend, use_trend)
        m = m[~np.isnan(m)]
        pct = 100.0 * ((m < real).sum() + 0.5 * (m == real).sum()) / len(m) if len(m) else float("nan")
        res[name] = {"runs_complete": int(len(m)), "p5": float(np.percentile(m, 5)) if len(m) else float("nan"),
                     "p50": float(np.percentile(m, 50)) if len(m) else float("nan"),
                     "p95": float(np.percentile(m, 95)) if len(m) else float("nan"), "percentile": pct,
                     "mean_trades_per_run": float(cn.mean())}
    return real, res

# ---------------------------------------------------------------- statistics

def wilson(k, n, z=1.96):
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    cc = (p + z * z / (2 * n)) / (1 + z * z / n)
    hw = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return cc - hw, cc + hw

def pf(x):
    g = x[x > 0].sum()
    lsum = -x[x < 0].sum()
    return g / lsum if lsum > 0 else float("inf")

def boot(x, fn, nb=10000, seed=11):
    rng = np.random.default_rng(seed)
    v = np.array([fn(x[rng.integers(0, len(x), len(x))]) for _ in range(nb)])
    v = v[np.isfinite(v)]
    return float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))

def summary(trades):
    if not trades:
        return {"trades": 0}
    r = np.array([t[3] for t in trades])
    p = np.array([t[4] for t in trades])
    wins = int((r > 0).sum())
    lo, hi = wilson(wins, len(r))
    streak = best = 0
    for x in r:
        streak = streak + 1 if x <= 0 else 0
        best = max(best, streak)
    return {
        "trades": len(r), "winrate": 100 * wins / len(r), "winrate_95": (100 * lo, 100 * hi),
        "mean_R": float(r.mean()), "mean_R_95": boot(r, np.mean),
        "pf_pct": pf(p), "pf_pct_95": boot(p, pf),
        "mean_pct": 100 * float(p.mean()), "longest_losing_streak": best,
        "mean_bars_held": float(np.mean([t[2] - t[0] for t in trades])),
        "long": int(sum(1 for t in trades if t[1] == 1)), "short": int(sum(1 for t in trades if t[1] == -1)),
        "open_at_end": int(sum(1 for t in trades if t[5])),
    }

# ---------------------------------------------------------------- noise check

def fake_market(nbars, rng, vol=0.006, sub=6):
    steps = rng.normal(0.0, vol / math.sqrt(sub), size=(nbars, sub))
    path = np.cumsum(steps.ravel()).reshape(nbars, sub)
    start = np.r_[0.0, path[:-1, -1]]
    full = np.concatenate([start[:, None], path], axis=1)
    price = 30000.0 * np.exp(full)
    df = pd.DataFrame({"open": price[:, 0], "high": price.max(axis=1),
                       "low": price.min(axis=1), "close": price[:, -1]})
    return df

def noise(nsets=24, nbars=95000, nrun=2000):
    rng = np.random.default_rng(SEED_NOISE)
    pcts, rows = [], []
    for s in range(nsets):
        df = fake_market(nbars, rng)
        o, h, l, c, ind = indicators(df)
        trades, fun = run_rule(o, h, l, c, ind, 0, len(c))
        if len(trades) < 10:
            rows.append((s, len(trades), float("nan"), float("nan")))
            continue
        real, res = null_compare(o, h, l, c, ind, 0, len(c), trades, nrun=nrun, seed=SEED_NULL + s)
        pcts.append(res["A"]["percentile"])
        rows.append((s, len(trades), 100 * np.mean([t[3] > 0 for t in trades]), res["A"]["percentile"]))
    for r in rows:
        print("set %2d  trades %4d  winrate %5.1f  percentile Null A %5.1f" % r)
    pcts = np.array(pcts)
    print("mean percentile %.1f, above 95: %d of %d" % (pcts.mean(), (pcts > 95).sum(), len(pcts)))
    ok = 35 <= pcts.mean() <= 65 and (pcts > 95).sum() <= 3
    print("NOISE CHECK", "PASSED" if ok else "FAILED")

# ---------------------------------------------------------------- self test

def selftest():
    rng = np.random.default_rng(3)
    df = fake_market(400, rng)
    o, h, l, c, ind = indicators(df)
    i = 250
    # ALMA by hand at bar i
    n, m, s = 50, 0.85 * 49, 50 / 6
    num = sum(c[i - (n - 1 - k)] * math.exp(-((k - m) ** 2) / (2 * s * s)) for k in range(n))
    den = sum(math.exp(-((k - m) ** 2) / (2 * s * s)) for k in range(n))
    print("ALMA   code %.6f  hand %.6f" % (ind["alma"][i], num / den))
    # linreg by hand
    hh = max(h[i - 19:i + 1]); ll = min(l[i - 19:i + 1]); sm = np.mean(c[i - 19:i + 1])
    xs = []
    for k in range(i - 19, i + 1):
        hk = max(h[k - 19:k + 1]); lk = min(l[k - 19:k + 1]); smk = np.mean(c[k - 19:k + 1])
        xs.append(c[k] - ((hk + lk) / 2 + smk) / 2)
    b, a = np.polyfit(np.arange(20), xs, 1)
    print("val    code %.6f  hand %.6f" % (ind["val"][i], a + b * 19))
    # stiffness raw count by hand
    cnt = 0
    for k in range(i - 59, i + 1):
        w = c[k - 99:k + 1]
        cnt += c[k] > w.mean() - 0.5 * w.std()
    print("stiff raw by hand %.4f (code value is its EMA(2): %.4f)" % (cnt * 100 / 60, ind["stiff"][i]))
    tr = true_range(h, l, c)
    print("ATR    code %.6f  (rma of TR, first %d values averaged)" % (ind["atr"][i], ATR_LEN))
    sd = np.std(c[i - 19:i + 1])
    lb = sm - 1.5 * sd; ub = sm + 1.5 * sd
    kc = np.mean(tr[i - 19:i + 1]) * 1.5
    print("sqzOn  code %s  hand %s" % (ind["sqz_on"][i], (lb > sm - kc) and (ub < sm + kc)))

# ---------------------------------------------------------------- real run

PERIODS = {  # UTC, end exclusive
    "P1": ("2019-01-01", None),
    "P0": ("2019-01-01", "2024-05-17"),
    "P2": ("2024-05-17", None),
}

def run(path):
    df = pd.read_csv(path)
    df["time"] = pd.to_datetime(df["open_time_ms"], unit="ms", utc=True)
    out = {}
    for nstd, cost, tag in ((0.5, COST_RT, ""), (0.5, 0.0, " cost0"), (0.5, 0.0020, " cost20"), (0.2, COST_RT, " nstd0.2")):
        o, h, l, c, ind = indicators(df, nstd=nstd)
        for name, (a, b) in PERIODS.items():
            if tag and name != "P1":
                continue
            ms = df["open_time_ms"].to_numpy()
            lo = int(np.searchsorted(ms, int(pd.Timestamp(a, tz="UTC").value // 10**6)))
            hi = len(df) if b is None else int(np.searchsorted(ms, int(pd.Timestamp(b, tz="UTC").value // 10**6)))
            trades, fun = run_rule(o, h, l, c, ind, lo, hi, cost_rt=cost)
            s = summary(trades)
            real, res = null_compare(o, h, l, c, ind, lo, hi, trades, cost_rt=cost) if trades else (float("nan"), {})
            print("\n=== %s%s  %s to %s" % (name, tag, df["time"].iloc[max(lo, WARMUP)], df["time"].iloc[hi - 1]))
            print("funnel", fun)
            print("summary", s)
            print("Null", res)
            out[name + tag] = (trades, s, res)
            if not tag:
                pd.DataFrame(trades, columns=["signal_bar", "dir", "exit_bar", "net_R", "net_pct", "open_at_end"]).assign(
                    signal_time=lambda x: df["time"].iloc[x["signal_bar"]].values,
                    exit_time=lambda x: df["time"].iloc[x["exit_bar"]].values).to_csv("trades_%s.csv" % name, index=False)
    return out

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "selftest"
    if mode == "noise":
        noise()
    elif mode == "selftest":
        selftest()
    elif mode == "run":
        run(sys.argv[2])
