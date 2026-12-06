"""Zelftest test X (hypothese v1.0, sectie 8). Alleen nepdata en handgemaakte reeksen."""
import math
import sys
import numpy as np
import rsi_kde as fk

ok_all = True


def check(name, cond, detail=""):
    global ok_all
    ok_all &= bool(cond)
    print(f"[{'OK ' if cond else 'FOUT'}] {name} {detail}")


# 1. RSI(2) met de hand: 100, 50, 25, 75
c = np.array([1.0, 2.0, 3.0, 2.0, 1.0, 3.0])
r = fk.rsi_pine(c, 2)
check("RSI(2) handreeks", np.allclose(r[2:], [100, 50, 25, 75]), str(np.round(r, 3)))

# 2. RSI(14) en ATR(14) tegen een tweede, onafhankelijke implementatie (lus in gewoon Python)
rng = np.random.default_rng(5)
cl = 100 + np.cumsum(rng.normal(0, 1, 500))
hi = cl + rng.uniform(0, 1, 500)
lo = cl - rng.uniform(0, 1, 500)


def rsi_ref(x, n):
    g = [max(x[i] - x[i - 1], 0) for i in range(1, len(x))]
    d = [max(x[i - 1] - x[i], 0) for i in range(1, len(x))]
    out = [float('nan')] * len(x)
    ag = sum(g[:n]) / n
    ad = sum(d[:n]) / n
    out[n] = 100 - 100 / (1 + ag / ad) if ad else 100.0
    for i in range(n, len(g)):
        ag = (ag * (n - 1) + g[i]) / n
        ad = (ad * (n - 1) + d[i]) / n
        out[i + 1] = 100 - 100 / (1 + ag / ad) if ad else 100.0
    return np.array(out)


def atr_ref(h, l, cc, n):
    tr = [h[0] - l[0]] + [max(h[i] - l[i], abs(h[i] - cc[i - 1]), abs(l[i] - cc[i - 1])) for i in range(1, len(cc))]
    out = [float('nan')] * len(cc)
    a = sum(tr[:n]) / n
    out[n - 1] = a
    for i in range(n, len(cc)):
        a = (a * (n - 1) + tr[i]) / n
        out[i] = a
    return np.array(out)


r1 = fk.rsi_pine(cl, 14)
r2 = rsi_ref(cl, 14)
check("RSI(14) tweede implementatie", np.allclose(r1, r2, equal_nan=True), f"max verschil {np.nanmax(abs(r1 - r2)):.2e}")
a1 = fk.atr_pine(hi, lo, cl, 14)
a2 = atr_ref(hi, lo, cl, 14)
check("ATR(14) tweede implementatie", np.allclose(a1, a2, equal_nan=True), f"max verschil {np.nanmax(abs(a1 - a2)):.2e}")

# 3. KDE tegen een directe berekening in gewoon Python
arr = rng.uniform(10, 45, 120)
X = np.empty(200)
C = np.empty(200)
fk._kde(arr, arr.size, X, C)
mn, mx = arr.min(), arr.max()
step = (mx - mn) / 100
b = 1 / 2.71828
Xr = [mn + i * step for i in range(200)]
Yr = [sum(1 / math.sqrt(2 * math.pi) * math.exp(-0.5 * ((x - e) / b) ** 2) for e in arr) / arr.size for x in Xr]
check("KDE dichtheid", np.allclose(X, Xr) and np.allclose(C, np.cumsum(Yr)), f"totale dichtheid {C[-1]:.4f}")

# 4. Pivot pas zichtbaar na 21 bars, en geen toekomstige bars in KDE of signaal (afkappen)
def fake(n, seed, vol=0.003, sub=60):
    g = np.random.default_rng(seed)
    steps = g.normal(0, vol / math.sqrt(sub), (n, sub))
    path = 100 * np.exp(np.cumsum(steps.ravel())).reshape(n, sub)
    o = np.r_[100.0, path[:-1, -1]]
    h = np.maximum(path.max(1), o)
    l = np.minimum(path.min(1), o)
    cc = path[:, -1]
    return o, h, l, cc


o, h, l, cc = fake(30000, 11)
full = fk.signals(o, h, l, cc)
same = True
for cut in (16000, 21737, 25001, 29000):
    part = fk.signals(o[:cut], h[:cut], l[:cut], cc[:cut])
    m = cut - 1
    for key in ("rsi", "atr", "lowP", "highP"):
        a_, b_ = full[key][:m], part[key][:m]
        if not np.allclose(a_, b_, equal_nan=True):
            same = False
    fi = full["idx_all"][full["idx_all"] < m - 1]
    pi = part["idx_all"][part["idx_all"] < m - 1]
    if not (np.array_equal(fi, pi) and np.array_equal(full["filt"][:fi.size], part["filt"][:pi.size])):
        same = False
check("Afkappen: RSI, ATR, KDE en signalen gelijk tot het afkappunt", same)

lp, hp = full["lowP"], full["highP"]
print(f"      KDE-waarde bereik: low {np.nanmin(lp):.3f} tot {np.nanmax(lp):.3f}, high {np.nanmin(hp):.3f} tot {np.nanmax(hp):.3f}")
print(f"      klassieke signalen na opwarming {full['idx_all'].size}, door filter {int(full['filt'].sum())}, eerste klare bar {int(np.argmax(full['ready']))}")

# piek handgemaakt: hoogste high op bar 50, bekend vanaf bar 71
hh = np.linspace(1, 2, 120)
hh[50] = 10.0
ll = hh - 0.5
rr = np.linspace(20, 80, 120)
_, _, _, nH = fk.kde_probs(hh, ll, rr)
check("Pivot hoog op bar 50 pas geteld op bar 71", nH[70] == 0 and nH[71] == 1, f"(aantal op 70: {nH[70]}, op 71: {nH[71]})")

# 5. Paden: stop, gat over de stop, meelopende stop, K3-B
atr = np.full(10, 1.0)
# long, instap op open bar 1 = 100, risico 2, stop 98
O = np.array([100, 100, 100.5, 101, 99, 0, 0, 0, 0, 0], float)
H = np.array([100, 101, 101, 103, 99.5, 0, 0, 0, 0, 0], float)
L = np.array([100, 99.5, 100, 100.8, 97.0, 0, 0, 0, 0, 0], float)
C = np.array([100, 100.5, 100.8, 102.5, 98, 0, 0, 0, 0, 0], float)
k, en, xp, rk = fk.trade_outcome(O, H, L, C, atr, 0, 1, 0, 2.0)
# na bar 3 slot 102.5 -> stop 100.5; bar 4 opent 99 < 100.5 -> uit op open 99
check("Meelopende stop + gat: uit op de open", k == 4 and abs(xp - 99) < 1e-9, f"(k={k}, uit {xp})")
L2 = L.copy(); L2[2] = 97.9
k, en, xp, rk = fk.trade_outcome(O, H, L2, C, atr, 0, 1, 0, 2.0)
check("Stop geraakt binnen de bar: uit op de (al meegelopen) stop 98.5", k == 2 and abs(xp - 98.5) < 1e-9, f"(k={k}, uit {xp})")
k, en, xp, rk = fk.trade_outcome(O, H, L, C, atr, 0, 1, 1, 2.0)
# K3-B: winst op slot 102.5 - 100 = 2.5 >= 2 -> actief na bar 3, stop 100.5, zelfde uitkomst
check("K3-B activering na 2x ATR winst", k == 4 and abs(xp - 99) < 1e-9, f"(k={k}, uit {xp})")
C3 = C.copy(); C3[3] = 101.5
k, en, xp, rk = fk.trade_outcome(O, H, L, C3, atr, 0, 1, 1, 2.0)
# K3-B niet actief (1.5 < 2): stop blijft 98, bar 4 low 97 -> uit op 98
check("K3-B zonder activering: vaste stop", k == 4 and abs(xp - 98) < 1e-9, f"(k={k}, uit {xp})")
# short spiegel
k, en, xp, rk = fk.trade_outcome(200 - O, 200 - L, 200 - H, 200 - C, atr, 0, -1, 0, 2.0)
check("Short spiegel van de long", k == 4 and abs(xp - 101) < 1e-9, f"(k={k}, uit {xp})")

print("\nZELFTEST", "GESLAAGD" if ok_all else "GEZAKT")
sys.exit(0 if ok_all else 1)
