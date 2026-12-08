"""Beschrijvend, na run 01 (8 dec 2026): hoe ver ging de koers voorbij de lijn tussen uitbraak en retest?
Geen uitkomsten per subgroep (geen variant op de regel)."""
import sys, numpy as np, pandas as pd, orb_930_retest as R
P = R.prepare(R.load_mt5(sys.argv[1])); T, _ = R.find_trades(P, 0.25)
T = T[(T.date >= "2020-01-02") & (T.date <= "2024-12-13")]
G = P["G"]; rows = []
for t in T.itertuples():
    k = t.k; c, h, l = G["c"][k], G["h"][k], G["l"][k]; lvl = t.rh if t.side > 0 else t.rl
    brk = next(j for j in range(5, t.sig) if t.side * (c[j] - lvl) > 0)
    seg = range(brk, t.sig)
    exc = max((h[j] - lvl) if t.side > 0 else (lvl - l[j]) for j in seg)
    rows.append((t.sig - brk, exc, exc / (t.rh - t.rl)))
a = np.array(rows)
print(f"trades P1: {len(a)}")
print(f"retest op de bar direct na de uitbraak: {(a[:,0]==1).sum()} ({(a[:,0]==1).mean()*100:.1f}%)")
print(f"bars tussen uitbraak en retest: mediaan {np.median(a[:,0]):.0f}")
print(f"verste koers voorbij de lijn vóór de retest: mediaan {np.median(a[:,1]):.2f} pt; mediaan {np.median(a[:,2]):.2f} x de range")
for f in (0.25, 0.5, 1.0):
    print(f"  minstens {f} x de range voorbij de lijn: {(a[:,2]>=f).sum()} trades ({(a[:,2]>=f).mean()*100:.1f}%)")
print(f"mediane range 9:30: {np.median((T.rh-T.rl).values):.2f} pt")
