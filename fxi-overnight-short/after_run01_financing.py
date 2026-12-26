"""Test AD, na run 01, aanvullend (niet beslissend): financiering over nacht volgens de sjabloonregel van 24 dec 2026.
Twee lezingen voor een short, omdat de regel voor long is geschreven:
  A (CFD-gewoonte): de short betaalt opslag - Fed-funds per jaar (ontvangt rente als Fed-funds boven de opslag ligt)
  B (letterlijk, strengst): de short betaalt Fed-funds + opslag per jaar
Opslag 2,5% (beslissend in het sjabloon) en 5,7% (gevoeligheid). Kosten = kalendernachten x tarief / 365.
Null A met dezelfde financiering, zelfde seed (44) en zelfde trekking als run 01."""
import datetime as dt, numpy as np, fxi_overnight as m
from fedfunds import FF
d = m.load_csv('data/FXI_yahoo_D1_20041008_20261224.csv')
idx, rsi = m.signals(d); rall = m.overnight_short(d); cost = m.COST_BP / 1e4
D = [dt.date.fromisoformat(s) for s in d['date']]
N = len(D); el = np.arange(m.WARMUP, N - 1)
nights = np.array([(D[t + 1] - D[t]).days for t in range(N - 1)], float)
ff = np.array([FF.get(d['date'][t][:7], FF['2026-11']) for t in range(N - 1)])
print(f"run 01 zonder financiering: {len(idx)} trades, gem {100*(rall[idx]-cost).mean():+.4f}%, nachten per trade {nights[idx].mean():.2f} (alle nachten {nights[el].mean():.2f})")
for name, sign in (("A opslag - FF", -1), ("B FF + opslag", 1)):
    for mg in (2.5, 5.7):
        fin = nights * (sign * ff + mg) / 36500
        x = rall[idx] - cost - fin[idx]
        rng = np.random.default_rng(44); means = np.empty(m.N_RUNS)
        for i in range(m.N_RUNS):
            pick = rng.choice(el, size=len(idx), replace=False); means[i] = (rall[pick] - cost - fin[pick]).mean()
        lo, hi = m.boot_ci(x, np.mean)
        print(f"{name}, opslag {mg}%: gem {100*x.mean():+.4f}% (95%: {100*lo:+.4f} tot {100*hi:+.4f}), PF {m.pf(x):.3f}, "
              f"Null A gem {100*means.mean():+.4f}%, percentiel {m.percentile_of(x.mean(), means):.1f}")
