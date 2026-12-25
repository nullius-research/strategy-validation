"""Test AD: RSI(2) boven 90, short van slot tot volgende opening (China-ETF, dagdata).

Hypothese: hypothese-fxi-overnight-short.md (versie 1.1, 24 dec 2026).
Deterministisch, geen LLM op koersdata.

Gebruik:
  python fxi_overnight.py selftest
  python fxi_overnight.py noise
  python fxi_overnight.py datacheck FXI_yahoo_D1.csv
  python fxi_overnight.py run FXI_yahoo_D1.csv [uitmap]

CSV-kolommen: date,open,high,low,close,dividend
(prijzen split-gecorrigeerd, niet dividend-gecorrigeerd; dividend per aandeel
op de ex-datum, split-gecorrigeerd, anders 0).
"""
import csv
import math
import sys
import os
import numpy as np

THRESHOLD = 90.0
WARMUP = 250
COST_BP = 4.0          # K3 A, heen en terug
COSTS_SENS = [0, 2, 4, 8, 12]
N_RUNS = 10_000
SEED_A = 44
SEED_B = 45
SEED_BOOT = 46
PREC_MEAN_PP = 0.15    # K4 A, breedte 95%-interval gemiddelde, procentpunt
PREC_PF = 0.40         # K5 A
N_SETS = 200           # v1.1
CLAIM_PF = 1.2
CLAIM_TRADES = 765
CLAIM_EQUITY = 177_139.0


# ---------------------------------------------------------------- indicatoren
def rsi_wilder(close, n=2):
    """Wilder-RSI: RMA met alfa 1/n, gestart met het eenvoudige gemiddelde van de eerste n veranderingen."""
    c = np.asarray(close, float)
    out = np.full(len(c), np.nan)
    d = np.diff(c)
    up = np.where(d > 0, d, 0.0)
    dn = np.where(d < 0, -d, 0.0)
    if len(d) < n:
        return out
    au = up[:n].mean()
    ad = dn[:n].mean()
    out[n] = _rsi(au, ad)
    for i in range(n, len(d)):
        au = (au * (n - 1) + up[i]) / n
        ad = (ad * (n - 1) + dn[i]) / n
        out[i + 1] = _rsi(au, ad)
    return out


def _rsi(au, ad):
    """Geen beweging in het venster (beide 0): 50. Alleen stijging: 100."""
    if au == 0 and ad == 0:
        return 50.0
    return 100.0 if ad == 0 else 100.0 - 100.0 / (1.0 + au / ad)


def rsi_cutler(close, n=2):
    """Cutler-RSI: eenvoudig gemiddelde van de laatste n winsten en verliezen."""
    c = np.asarray(close, float)
    out = np.full(len(c), np.nan)
    d = np.diff(c)
    up = np.where(d > 0, d, 0.0)
    dn = np.where(d < 0, -d, 0.0)
    for i in range(n - 1, len(d)):
        au = up[i - n + 1:i + 1].mean()
        ad = dn[i - n + 1:i + 1].mean()
        out[i + 1] = _rsi(au, ad)
    return out


# ---------------------------------------------------------------- data
def load_csv(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    return {
        "date": [r["date"] for r in rows],
        "open": np.array([float(r["open"]) for r in rows]),
        "high": np.array([float(r["high"]) for r in rows]),
        "low": np.array([float(r["low"]) for r in rows]),
        "close": np.array([float(r["close"]) for r in rows]),
        "div": np.array([float(r.get("dividend") or 0) for r in rows]),
    }


def overnight_short(d):
    """Bruto short-rendement van slot t naar opening t+1, in fractie, voor t = 0..N-2 (index t)."""
    c, o, dv = d["close"], d["open"], d["div"]
    r = (c[:-1] - o[1:] - dv[1:]) / c[:-1]
    return r


def signals(d, kind="wilder"):
    rsi = rsi_wilder(d["close"]) if kind == "wilder" else rsi_cutler(d["close"])
    n = len(d["close"])
    idx = [t for t in range(WARMUP, n - 1) if not math.isnan(rsi[t]) and rsi[t] > THRESHOLD]
    return np.array(idx, dtype=int), rsi


# ---------------------------------------------------------------- statistiek
def wilson(k, n, z=1.959964):
    if n == 0:
        return (float("nan"),) * 2
    p = k / n
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return mid - half, mid + half


def pf(x):
    g = x[x > 0].sum()
    l = -x[x < 0].sum()
    return float("inf") if l == 0 else g / l


def boot_ci(x, fn, runs=N_RUNS, seed=SEED_BOOT):
    rng = np.random.default_rng(seed)
    n = len(x)
    vals = np.empty(runs)
    for i in range(runs):
        vals[i] = fn(x[rng.integers(0, n, n)])
    return np.percentile(vals, 2.5), np.percentile(vals, 97.5)


def equity_path(x, start=100_000.0):
    eq = start * np.cumprod(1 + x)
    peak = np.maximum.accumulate(np.concatenate([[start], eq]))[1:]
    dd = (eq / peak - 1).min() if len(eq) else 0.0
    return eq, dd


def percentile_of(value, dist):
    dist = np.asarray(dist)
    return 100.0 * (np.sum(dist < value) + 0.5 * np.sum(dist == value)) / len(dist)


def null_a(rall, eligible, n_tr, cost, runs=N_RUNS, seed=SEED_A):
    rng = np.random.default_rng(seed)
    means = np.empty(runs)
    for i in range(runs):
        pick = rng.choice(eligible, size=n_tr, replace=False)
        means[i] = (rall[pick] - cost).mean()
    return means


def null_b(rall, rsi, eligible, n_tr, cost, runs=N_RUNS, seed=SEED_B):
    """v1.1: willekeurige nachten waarop RSI(2) boven 50 sloot, zonder terugleggen, zelfde aantal als de regel."""
    pool = np.array([t for t in eligible if rsi[t] > 50])
    return null_a(rall, pool, n_tr, cost, runs, seed)


# ---------------------------------------------------------------- kern
def evaluate(d, kind="wilder", cost_bp=COST_BP, runs=N_RUNS, do_nulls=True):
    idx, rsi = signals(d, kind)
    rall = overnight_short(d)
    cost = cost_bp / 10_000
    x = rall[idx] - cost
    res = {"n": len(idx), "idx": idx, "x": x}
    if len(idx) == 0:
        return res
    res["mean"] = x.mean()
    res["win"] = int((x > 0).sum())
    res["pf"] = pf(x)
    eq, dd = equity_path(x)
    res["equity"] = eq[-1]
    res["maxdd"] = dd
    if do_nulls:
        eligible = np.arange(WARMUP, len(d["close"]) - 1)
        res["nullA"] = null_a(rall, eligible, len(idx), cost, runs)
        res["nullB"] = null_b(rall, rsi, eligible, len(idx), cost, runs)
        res["pctA"] = percentile_of(res["mean"], res["nullA"])
        res["pctB"] = percentile_of(res["mean"], res["nullB"])
    return res


# ---------------------------------------------------------------- zelftest
def selftest():
    ok = 0
    fails = []

    def check(name, cond):
        nonlocal ok
        if cond:
            ok += 1
        else:
            fails.append(name)

    # 1-3 RSI Wilder met de hand: closes 10, 11, 12, 11, 13
    c = np.array([10, 11, 12, 11, 13], float)
    r = rsi_wilder(c, 2)
    # d = +1,+1,-1,+2 ; seed au=1, ad=0 -> 100 ; i=2: au=0.5, ad=0.5 -> 50 ; i=3: au=1.25, ad=0.25 -> 83.333
    check("rsi seed 100", abs(r[2] - 100) < 1e-9)
    check("rsi stap 50", abs(r[3] - 50) < 1e-9)
    check("rsi stap 83.33", abs(r[4] - 100 * (1 - 1 / (1 + 5))) < 1e-9)
    # 4 Cutler
    rc = rsi_cutler(c, 2)
    check("cutler laatste", abs(rc[4] - 100 * 2 / 3) < 1e-9)  # up 0,2 -> 1 ; dn 1,0 -> .5 -> rs 2 -> 66.67
    # 5-8 signaal en rendement op een handgemaakte reeks
    n = WARMUP + 5
    close = np.full(n, 100.0)
    close[WARMUP + 1] = 101.0  # sterke stijging -> RSI 100 op dag WARMUP+1
    openp = close.copy()
    openp[WARMUP + 2] = 100.0  # opening na signaal 1% lager
    d = {"date": [f"2010-01-{(i % 28) + 1:02d}" for i in range(n)], "open": openp, "high": np.maximum(openp, close),
         "low": np.minimum(openp, close), "close": close, "div": np.zeros(n)}
    idx, rsi = signals(d)
    check("precies een signaal", list(idx) == [WARMUP + 1])
    rall = overnight_short(d)
    check("short rendement", abs(rall[WARMUP + 1] - (101 - 100) / 101) < 1e-12)
    res = evaluate(d, do_nulls=False)
    check("kosten 4 bp", abs(res["x"][0] - ((1 / 101) - 0.0004)) < 1e-12)
    # 8 dividend op de ex-dag wordt betaald door de short
    d2 = dict(d)
    dv = np.zeros(n)
    dv[WARMUP + 2] = 0.5
    d2["div"] = dv
    check("dividend betaald", abs(overnight_short(d2)[WARMUP + 1] - (101 - 100 - 0.5) / 101) < 1e-12)
    # 9 drempel strikt: RSI precies 90 geeft geen signaal
    cc = np.full(WARMUP + 4, 100.0)
    # ontwerp: veranderingen +9, -1 -> au/ad na seed: seed op [+9,-1] -> au 4.5, ad .5 -> rsi 90
    cc[WARMUP] = 100.0
    cc[WARMUP + 1] = 109.0
    cc[WARMUP + 2] = 108.0
    rr = rsi_cutler(cc, 2)
    check("cutler precies 90", abs(rr[WARMUP + 2] - 90) < 1e-9)
    d3 = {"date": ["2010-01-01"] * len(cc), "open": cc, "high": cc, "low": cc, "close": cc, "div": np.zeros(len(cc))}
    idx3, _ = signals(d3, "cutler")
    check("90 telt niet", (WARMUP + 2) not in list(idx3))
    # 10 laatste dag geen trade (geen volgende opening)
    cc2 = np.full(WARMUP + 3, 100.0)
    cc2[-1] = 120.0
    d4 = {"date": ["2010-01-01"] * len(cc2), "open": cc2, "high": cc2, "low": cc2, "close": cc2, "div": np.zeros(len(cc2))}
    idx4, rs4 = signals(d4)
    check("laatste dag rsi hoog", rs4[-1] > 90)
    check("laatste dag geen trade", len(idx4) == 0)
    # 12 opwarmen: geen signaal voor WARMUP
    cc5 = np.full(WARMUP + 3, 100.0)
    cc5[10] = 110.0
    d5 = {"date": ["2010-01-01"] * len(cc5), "open": cc5, "high": cc5, "low": cc5, "close": cc5, "div": np.zeros(len(cc5))}
    idx5, _ = signals(d5)
    check("opwarmen", len(idx5) == 0)
    # 13 profit factor en percentiel
    check("pf", abs(pf(np.array([0.02, -0.01, 0.01, -0.01])) - 1.5) < 1e-12)
    check("percentiel", abs(percentile_of(5, np.arange(10)) - 55.0) < 1e-12)
    # 15 null B trekt alleen nachten met RSI boven 50
    nn = WARMUP + 40
    rall_t = np.zeros(nn - 1)
    rsi_t = np.full(nn, 40.0)
    rsi_t[WARMUP + 20:] = 60.0
    rall_t[WARMUP + 20:] = 1.0
    elig = np.arange(WARMUP, nn - 1)
    mb = null_b(rall_t, rsi_t, elig, 5, 0.0, runs=200)
    check("null B rsi boven 50", np.allclose(mb, 1.0))
    total = ok + len(fails)
    print(f"zelftest: {ok} van {total} geslaagd")
    if fails:
        print("mislukt:", ", ".join(fails))
    return not fails


# ---------------------------------------------------------------- ruiscontrole
def synth(seed, days=5400, vol=0.018, night_share=0.30):
    rng = np.random.default_rng(seed)
    sn = vol * math.sqrt(night_share)
    sd = vol * math.sqrt(1 - night_share)
    night = rng.normal(0, sn, days)
    day = rng.normal(0, sd, days)
    o = np.empty(days)
    c = np.empty(days)
    prev = 50.0
    for i in range(days):
        o[i] = prev * math.exp(night[i])
        c[i] = o[i] * math.exp(day[i])
        prev = c[i]
    hi = np.maximum(o, c) * (1 + np.abs(rng.normal(0, sd / 3, days)))
    lo = np.minimum(o, c) * (1 - np.abs(rng.normal(0, sd / 3, days)))
    dates = []
    y, m, k = 2000, 1, 0
    for i in range(days):
        dates.append(f"{y:04d}-{m:02d}-{(k % 28) + 1:02d}")
        k += 1
        if k == 21:
            k = 0
            m += 1
            if m == 13:
                m, y = 1, y + 1
    return {"date": dates, "open": o, "high": hi, "low": lo, "close": c, "div": np.zeros(days)}


def noise(out=None):
    rng = np.random.default_rng(7)
    seeds = rng.integers(0, 2**31 - 1, N_SETS)
    pa, pb, ns = [], [], []
    lines = [f"Ruiscontrole test AD v1.1 ({N_SETS} nepmarkten, 5.400 dagen, 0% drift, 30% variantie in de nacht, seed 7, 2.000 runs)"]
    for i, s in enumerate(seeds):
        d = synth(int(s))
        r = evaluate(d, runs=2000)
        pa.append(r["pctA"]); pb.append(r["pctB"]); ns.append(r["n"])
        lines.append(f"set {i+1:2d}: trades {r['n']:4d}  gem {100*r['mean']:+.4f}%  pct A {r['pctA']:5.1f}  pct B {r['pctB']:5.1f}")
    pa, pb = np.array(pa), np.array(pb)
    fa, fb = 100 * (pa > 95).mean(), 100 * (pb > 95).mean()
    lines.append(f"gemiddeld percentiel Null A {pa.mean():.1f} (boven 95: {(pa > 95).sum()} van {N_SETS}, {fa:.1f}%), "
                 f"Null B {pb.mean():.1f} (boven 95: {(pb > 95).sum()} van {N_SETS}, {fb:.1f}%), mediaan trades {int(np.median(ns))}")
    lines.append("eis: gemiddeld 35 tot 65, hooguit 8% boven 95")
    okA = 35 <= pa.mean() <= 65 and fa <= 8.0
    okB = 35 <= pb.mean() <= 65 and fb <= 8.0
    lines.append("GESLAAGD" if okA and okB else "NIET GESLAAGD")
    txt = "\n".join(lines)
    print(txt)
    if out:
        open(out, "w", encoding="utf-8").write(txt + "\n")
    return okA and okB


# ---------------------------------------------------------------- datacontrole
def datacheck(path, out=None):
    d = load_csv(path)
    n = len(d["date"])
    o, c, h, l = d["open"], d["close"], d["high"], d["low"]
    eq_prev = int(np.sum(o[1:] == c[:-1]))
    outside = int(np.sum((o > h + 1e-9) | (o < l - 1e-9)))
    zero = int(np.sum((o <= 0) | (c <= 0)))
    ndiv = int(np.sum(d["div"] > 0))
    years = {}
    for i, s in enumerate(d["date"]):
        years.setdefault(s[:4], [0, 0])
        years[s[:4]][0] += 1
        if i > 0 and o[i] == c[i - 1]:
            years[s[:4]][1] += 1
    lines = [f"Datacontrole {os.path.basename(path)}",
             f"dagen {n}, eerste {d['date'][0]}, laatste {d['date'][-1]}",
             f"open gelijk aan vorig slot: {eq_prev} ({100*eq_prev/max(n-1,1):.2f}%)",
             f"open buiten dagrange: {outside}",
             f"prijzen nul of negatief: {zero}",
             f"dividenddagen: {ndiv}",
             "per jaar (dagen, open = vorig slot):"]
    for y in sorted(years):
        lines.append(f"  {y}: {years[y][0]}, {years[y][1]}")
    txt = "\n".join(lines)
    print(txt)
    if out:
        open(out, "w", encoding="utf-8").write(txt + "\n")


# ---------------------------------------------------------------- run
def fmt_pct(v):
    return f"{100*v:+.4f}%"


def run(path, outdir="."):
    d = load_csv(path)
    os.makedirs(outdir, exist_ok=True)
    L = []
    res = evaluate(d)
    x = res["x"]
    n = res["n"]
    first = d["date"][WARMUP]
    last = d["date"][-2]
    L.append(f"Test AD run 01, data {os.path.basename(path)}, P = {first} tot {last} (signaaldagen), kosten {COST_BP} bp")
    L.append("")
    L.append("CONTROLEGROEP EERST")
    L.append(f"Null A (willekeurige nachten, {N_RUNS} runs, seed {SEED_A}): gemiddeld {fmt_pct(res['nullA'].mean())}, "
             f"p5 {fmt_pct(np.percentile(res['nullA'],5))}, p95 {fmt_pct(np.percentile(res['nullA'],95))}")
    L.append(f"Null B (RSI(2) boven 50, {N_RUNS} runs, seed {SEED_B}): gemiddeld {fmt_pct(res['nullB'].mean())}, "
             f"p5 {fmt_pct(np.percentile(res['nullB'],5))}, p95 {fmt_pct(np.percentile(res['nullB'],95))}")
    L.append("")
    L.append("REGEL")
    lo, hi = boot_ci(x, np.mean)
    plo, phi = boot_ci(x, pf)
    wlo, whi = wilson(res["win"], n)
    L.append(f"trades {n} (claim {CLAIM_TRADES})")
    L.append(f"winrate {100*res['win']/n:.2f}% (95%: {100*wlo:.2f} tot {100*whi:.2f})")
    L.append(f"gemiddeld netto per trade {fmt_pct(res['mean'])} (95%: {fmt_pct(lo)} tot {fmt_pct(hi)}, breedte {100*(hi-lo):.3f} pp)")
    L.append(f"profit factor {res['pf']:.3f} (95%: {plo:.3f} tot {phi:.3f}, breedte {phi-plo:.3f}) (claim {CLAIM_PF})")
    L.append(f"eindvermogen {res['equity']:,.0f} (claim {CLAIM_EQUITY:,.0f}), diepste daling {100*res['maxdd']:.1f}%")
    L.append(f"percentiel tegen Null A {res['pctA']:.1f}, tegen Null B {res['pctB']:.1f}")
    L.append("")
    # oordeel
    def verdict_c1():
        if hi - lo > PREC_MEAN_PP / 100:
            return "onvoldoende precisie"
        return "gefalsifieerd" if hi < 0 else "niet gefalsifieerd"
    def verdict_c2():
        if phi - plo > PREC_PF:
            return "onvoldoende precisie"
        return "gefalsifieerd" if phi < CLAIM_PF else "niet gefalsifieerd"
    c3 = "gefalsifieerd" if res["pctA"] <= 95 else "niet gefalsifieerd"
    L.append("OORDEEL")
    L.append(f"C1 (verdient geld): {verdict_c1()}")
    L.append(f"C2 (PF 1,2): {verdict_c2()}")
    L.append(f"C3 (beter dan toeval, Null A): {c3}")
    L.append("")
    L.append("KOSTENGEVOELIGHEID (Wilder)")
    for cb in COSTS_SENS:
        r = evaluate(d, cost_bp=cb, do_nulls=False)
        xx = r["x"]
        a = null_a(overnight_short(d), np.arange(WARMUP, len(d["close"]) - 1), r["n"], cb / 10000)
        L.append(f"  {cb:2d} bp: gem {fmt_pct(r['mean'])}, PF {r['pf']:.3f}, winrate {100*r['win']/r['n']:.1f}%, "
                 f"eindvermogen {r['equity']:,.0f}, pct Null A {percentile_of(r['mean'], a):.1f}")
    L.append("")
    rc = evaluate(d, kind="cutler")
    L.append(f"K1 B (Cutler-RSI, aanvullend): trades {rc['n']}, gem {fmt_pct(rc['mean'])}, PF {rc['pf']:.3f}, "
             f"winrate {100*rc['win']/rc['n']:.1f}%, pct Null A {rc['pctA']:.1f}, pct Null B {rc['pctB']:.1f}")
    L.append("")
    # dividend
    idx = res["idx"]
    divx = [t for t in idx if d["div"][t + 1] > 0]
    L.append(f"trades over een ex-dividenddatum: {len(divx)}; dividend als deel van het totaal: "
             f"{100*sum(d['div'][t+1]/d['close'][t] for t in divx):.3f} procentpunt opgeteld")
    L.append("")
    L.append("PER JAAR")
    years = {}
    for t, v in zip(idx, x):
        years.setdefault(d["date"][t][:4], []).append(v)
    for y in sorted(years):
        v = np.array(years[y])
        L.append(f"  {y}: {len(v):3d} trades, gem {fmt_pct(v.mean())}, winrate {100*(v>0).mean():5.1f}%, som {100*v.sum():+.2f}%")
    L.append("")
    h = n // 2
    for name, part in (("eerste helft", x[:h]), ("tweede helft", x[h:])):
        L.append(f"{name}: {len(part)} trades, gem {fmt_pct(part.mean())}, PF {pf(part):.3f}")
    txt = "\n".join(L)
    print(txt)
    open(os.path.join(outdir, "run01.txt"), "w", encoding="utf-8").write(txt + "\n")
    with open(os.path.join(outdir, "trades_run01.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["signal_date", "entry_close", "exit_date", "exit_open", "dividend", "gross_pct", "net_pct"])
        for t, v in zip(idx, x):
            g = (d["close"][t] - d["open"][t + 1] - d["div"][t + 1]) / d["close"][t]
            w.writerow([d["date"][t], f"{d['close'][t]:.6f}", d["date"][t + 1], f"{d['open'][t+1]:.6f}",
                        f"{d['div'][t+1]:.6f}", f"{100*g:.6f}", f"{100*v:.6f}"])


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "selftest"
    if cmd == "selftest":
        sys.exit(0 if selftest() else 1)
    elif cmd == "noise":
        sys.exit(0 if noise(sys.argv[2] if len(sys.argv) > 2 else None) else 1)
    elif cmd == "datacheck":
        datacheck(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    elif cmd == "run":
        run(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else ".")
