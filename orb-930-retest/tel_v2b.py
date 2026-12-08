"""Telt ALLEEN aantallen (geen koersen na de instap). v2-schets volgens Nullius 8 dec:
richting = eerste 1-min-close buiten de range (andere kant genegeerd); dan moet de koers eerst 'loskomen'
(A: minstens één hele bar voorbij de lijn; B: 0,5x range; C: 1x range); daarna de eerste bar die de lijn raakt en
erbuiten sluit = retest (met of zonder kleureis). Slot terug in de range = dag voorbij. Signaal uiterlijk 10:29."""
import sys, numpy as np, pandas as pd, orb_930_retest as R
def sig(o, h, l, c, away, color, last=59):
    if not (np.isfinite(h[:5]).all() and np.isfinite(l[:5]).all()): return None
    rh, rl = h[:5].max(), l[:5].min(); rng = rh - rl
    if rng <= 0: return None
    s = None; free = False
    for j in range(5, last + 1):
        if not np.isfinite(c[j]): continue
        if s is None:
            if c[j] > rh: s, lvl = 1, rh
            elif c[j] < rl: s, lvl = -1, rl
            else: continue
            beyond = (h[j] - lvl) if s > 0 else (lvl - l[j])
            if away != 'bar' and beyond >= away * rng: free = True
            continue
        if not free:
            if away == 'bar': free = (l[j] > lvl) if s > 0 else (h[j] < lvl)
            else: free = ((h[j] - lvl) if s > 0 else (lvl - l[j])) >= away * rng
            if s * (c[j] - lvl) < 0: return None
            continue
        touch = (l[j] <= lvl) if s > 0 else (h[j] >= lvl)
        if touch and s * (c[j] - lvl) > 0 and (not color or s * (c[j] - o[j]) > 0):
            je = j + 1
            stop = (l[j] - 0.01) if s > 0 else (h[j] + 0.01)
            return s if (je <= 60 and np.isfinite(o[je]) and s * (o[je] - stop) > 0) else None
        if s * (c[j] - lvl) < 0: return None
    return None
per = {"2017-2019": ("2017-01-01", "2019-12-31"), "2020-13dec2024": ("2020-01-02", "2024-12-13"), "16dec2024-nov2026": ("2024-12-16", "2026-12-31")}
for path, name in ((sys.argv[1], "US500"), (sys.argv[2], "USTEC")):
    P = R.prepare(R.load_mt5(path)); G = P["G"]
    for away in ('bar', 0.5, 1.0):
        for color in (True, False):
            cnt = {pn: sum(sig(G["o"][k], G["h"][k], G["l"][k], G["c"][k], away, color) is not None
                           for k in np.flatnonzero((P["date"] >= pd.Timestamp(a)) & (P["date"] <= pd.Timestamp(b)))) for pn, (a, b) in per.items()}
            print(f"{name} los={away} kleureis={'ja' if color else 'nee'}: " + ", ".join(f"{k} {v}" for k, v in cnt.items()) + f", totaal {sum(cnt.values())}", flush=True)
