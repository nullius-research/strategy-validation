"""RSI with a KDE filter on 30-minute bars (Nullius Research, test X).

Licence note: this file is an independent Python implementation, under the MIT licence of this repository,
of a published open-source indicator algorithm (RSI values at confirmed pivots, kernel density estimate,
sum of the density beyond the current RSI). No source code was copied.

Original notes (Dutch): Volgt de hypothese v1.0 (results/rsi-kde-filter/hypothesis-v1.0-dutch.md) (SHA-256 fee4c8d3...).

Kern (deterministisch, geen LLM op koersdata):
- RSI(14) en ATR(14) zoals Pine ta.rsi / ta.atr (rma met SMA-start).
- Pivots 21/21, KDE volgens de gepubliceerde logica van de open-source indicator (Gaussisch, bandbreedte 2.71828, 100 stappen, lijst max 300+1).
- Klassiek signaal K1-A: kruising terug boven 30 (long), onder 70 (short).
- Filter K2-A: KDE-waarde in de richting van de trade boven 0.50 op de signaalbar.
- Instap op de open van de volgende bar; stop 2x ATR; K3-A meelopend 2x ATR(k) vanaf het beste slot (alleen gunstig),
  bijgewerkt na elke afgesloten bar. K3-B (gevoeligheid): meelopen pas na 2x ATR winst op het slot.
- Eén positie per markt; resultaat in R netto.
- Null B (beslissend, C1): elk klassiek signaal wordt met kans p een nep-signaal, opeenvolgend proces, zelfde verwerking.
- Null A (aanvullend, C5): elke bar met kans p een signaal, munt op de richting.
"""
import math
import numpy as np
from numba import njit

RSI_LEN = 14
ATR_LEN = 14
PIV_LEN = 21
KDE_LIMIT = 300
KDE_BW = 2.71828
KDE_STEPS = 100
WARMUP_PIVOTS = 300
KDE_THRESHOLD = 0.50
STOP_ATR = 2.0
TRAIL_ATR = 2.0


# ---------------------------------------------------------------- indicatoren
@njit(cache=True)
def rma(x, n):
    out = np.full(x.size, np.nan)
    s = 0.0
    cnt = 0
    started = False
    prev = np.nan
    for i in range(x.size):
        v = x[i]
        if np.isnan(v):
            continue
        if not started:
            s += v
            cnt += 1
            if cnt == n:
                prev = s / n
                out[i] = prev
                started = True
        else:
            prev = (v + (n - 1) * prev) / n
            out[i] = prev
    return out


@njit(cache=True)
def rsi_pine(c, n):
    up = np.full(c.size, np.nan)
    dn = np.full(c.size, np.nan)
    for i in range(1, c.size):
        ch = c[i] - c[i - 1]
        up[i] = ch if ch > 0 else 0.0
        dn[i] = -ch if ch < 0 else 0.0
    ru = rma(up, n)
    rd = rma(dn, n)
    out = np.full(c.size, np.nan)
    for i in range(c.size):
        if np.isnan(ru[i]) or np.isnan(rd[i]):
            continue
        if rd[i] == 0.0:
            out[i] = 100.0
        elif ru[i] == 0.0:
            out[i] = 0.0
        else:
            out[i] = 100.0 - 100.0 / (1.0 + ru[i] / rd[i])
    return out


@njit(cache=True)
def atr_pine(h, l, c, n):
    tr = np.empty(c.size)
    tr[0] = h[0] - l[0]
    for i in range(1, c.size):
        tr[i] = max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1]))
    return rma(tr, n)


# ---------------------------------------------------------------- KDE (gepubliceerde logica)
@njit(cache=True)
def _gauss(d, b):
    return 1.0 / math.sqrt(2.0 * math.pi) * math.exp(-0.5 * (d / b) ** 2)


@njit(cache=True)
def _kde(arr, n, X, Ycum):
    """arr[0:n] -> X (200 punten) en cumulatieve som van Y."""
    mn = arr[0]
    mx = arr[0]
    for j in range(n):
        if arr[j] < mn:
            mn = arr[j]
        if arr[j] > mx:
            mx = arr[j]
    step = (mx - mn) / KDE_STEPS
    b = 1.0 / KDE_BW
    acc = 0.0
    for i in range(2 * KDE_STEPS):
        x = mn + i * step
        t = 0.0
        for j in range(n):
            t += _gauss(x - arr[j], b)
        X[i] = x
        acc += 1.0 / n * t
        Ycum[i] = acc


@njit(cache=True)
def _nearest(X, v):
    """Pine: binary_search_leftmost / rightmost, dichtstbijzijnde index."""
    m = X.size
    # leftmost: index van v als gevonden, anders het element links ervan (-1 als geen)
    lo = np.searchsorted(X, v, side='left')
    if lo < m and X[lo] == v:
        L = lo
    else:
        L = lo - 1
    hi = np.searchsorted(X, v, side='right')
    if hi > 0 and X[hi - 1] == v:
        R = hi - 1
    else:
        R = hi
    if R > m - 1:
        R = m - 1
    if L < 0:
        # Pine get(-1) = laatste element; dat ligt altijd verder weg dan R
        return R
    if abs(v - X[L]) < abs(v - X[R]):
        return L
    return R


@njit(cache=True)
def kde_probs(h, l, rsi):
    """Per bar: lowProb (bullish), highProb (bearish), aantal pivots per kant tot en met die bar."""
    n = rsi.size
    lowP = np.full(n, np.nan)
    highP = np.full(n, np.nan)
    nLow = np.zeros(n, np.int64)
    nHigh = np.zeros(n, np.int64)
    hArr = np.empty(KDE_LIMIT + 2)
    lArr = np.empty(KDE_LIMIT + 2)
    hn = 0
    ln = 0
    hX = np.empty(2 * KDE_STEPS)
    hC = np.empty(2 * KDE_STEPS)
    lX = np.empty(2 * KDE_STEPS)
    lC = np.empty(2 * KDE_STEPS)
    haveH = False
    haveL = False
    cntH = 0
    cntL = 0
    P = PIV_LEN
    for t in range(n):
        c = t - P
        if c - P >= 0:
            # pivot hoog: strikt hoger dan de 21 bars links en rechts [aanname: gelijken tellen niet]
            ok = True
            for k in range(c - P, c + P + 1):
                if k != c and h[k] >= h[c]:
                    ok = False
                    break
            if ok and not np.isnan(rsi[c]):
                if hn > KDE_LIMIT:
                    for k in range(hn - 1):
                        hArr[k] = hArr[k + 1]
                    hn -= 1
                hArr[hn] = rsi[c]
                hn += 1
                cntH += 1
                _kde(hArr, hn, hX, hC)
                haveH = True
            ok = True
            for k in range(c - P, c + P + 1):
                if k != c and l[k] <= l[c]:
                    ok = False
                    break
            if ok and not np.isnan(rsi[c]):
                if ln > KDE_LIMIT:
                    for k in range(ln - 1):
                        lArr[k] = lArr[k + 1]
                    ln -= 1
                lArr[ln] = rsi[c]
                ln += 1
                cntL += 1
                _kde(lArr, ln, lX, lC)
                haveL = True
        nHigh[t] = cntH
        nLow[t] = cntL
        v = rsi[t]
        if np.isnan(v):
            continue
        if haveH:
            idx = _nearest(hX, v)
            highP[t] = hC[idx]
        if haveL:
            idx = _nearest(lX, v)
            lowP[t] = lC[lX.size - 1] - (lC[idx - 1] if idx > 0 else 0.0)
    return lowP, highP, nLow, nHigh


# ---------------------------------------------------------------- signalen
def signals(o, h, l, c, warmup=WARMUP_PIVOTS):
    rsi = rsi_pine(c, RSI_LEN)
    atr = atr_pine(h, l, c, ATR_LEN)
    lowP, highP, nLow, nHigh = kde_probs(h, l, rsi)
    n = c.size
    prev = np.r_[np.nan, rsi[:-1]]
    longX = (rsi > 30.0) & (prev <= 30.0)
    shortX = (rsi < 70.0) & (prev >= 70.0)
    ready = (nLow >= warmup) & (nHigh >= warmup) & ~np.isnan(atr)
    ready[n - 1] = False  # geen volgende bar voor de instap
    idx_all = np.where(ready & (longX | shortX))[0]
    dir_all = np.where(longX[idx_all], 1, -1).astype(np.int64)
    filt = np.where(dir_all == 1, lowP[idx_all] > KDE_THRESHOLD, highP[idx_all] > KDE_THRESHOLD)
    return dict(rsi=rsi, atr=atr, lowP=lowP, highP=highP, nLow=nLow, nHigh=nHigh,
                ready=ready, idx_all=idx_all, dir_all=dir_all, filt=filt)


# ---------------------------------------------------------------- trades
@njit(cache=True)
def trade_outcome(o, h, l, c, atr, s, d, trail_mode, act_mult):
    """Signaalbar s, richting d (+1/-1). trail_mode 0 = K3-A, 1 = K3-B (activering bij act_mult x ATR winst op het slot).
    Geeft (exit index, entry, exit, risico)."""
    n = c.size
    e = s + 1
    entry = o[e]
    risk = STOP_ATR * atr[s]
    if not (risk > 0.0):
        return -1, entry, entry, 0.0
    stop = entry - d * risk
    best = np.nan
    active = trail_mode == 0
    for k in range(e, n):
        if d == 1:
            if k > e and o[k] <= stop:
                return k, entry, o[k], risk
            if l[k] <= stop:
                return k, entry, stop, risk
            best = c[k] if np.isnan(best) else max(best, c[k])
            if not active and best - entry >= act_mult * atr[k]:
                active = True
            if active:
                ns = best - TRAIL_ATR * atr[k]
                if ns > stop:
                    stop = ns
        else:
            if k > e and o[k] >= stop:
                return k, entry, o[k], risk
            if h[k] >= stop:
                return k, entry, stop, risk
            best = c[k] if np.isnan(best) else min(best, c[k])
            if not active and entry - best >= act_mult * atr[k]:
                active = True
            if active:
                ns = best + TRAIL_ATR * atr[k]
                if ns < stop:
                    stop = ns
    return n - 1, entry, c[n - 1], risk


@njit(cache=True)
def outcomes(o, h, l, c, atr, idx, dirs, trail_mode, act_mult):
    m = idx.size
    ex = np.empty(m, np.int64)
    en = np.empty(m)
    xp = np.empty(m)
    rk = np.empty(m)
    for i in range(m):
        a, b, cc, dd = trade_outcome(o, h, l, c, atr, idx[i], dirs[i], trail_mode, act_mult)
        ex[i] = a
        en[i] = b
        xp[i] = cc
        rk[i] = dd
    return ex, en, xp, rk


def r_values(dirs, en, xp, rk, cost_fn, cost_mult, idx_sig, ex_idx):
    cost = cost_fn(en, xp, idx_sig + 1, ex_idx) * cost_mult
    gross = dirs * (xp - en) / rk
    return gross - cost / rk


@njit(cache=True)
def take_sequential(sig_idx, ex_idx, valid):
    """Alle geldige kandidaten op volgorde, één positie tegelijk. Geeft maskers van genomen trades."""
    taken = np.zeros(sig_idx.size, np.bool_)
    free_from = -1
    for i in range(sig_idx.size):
        if not valid[i]:
            continue
        if sig_idx[i] >= free_from:
            taken[i] = True
            free_from = ex_idx[i]
    return taken


@njit(cache=True)
def sim_null(sig_idx, ex_idx, R, valid, p, runs, seed):
    """Opeenvolgend proces: elke geldige kandidaat met kans p een signaal. Geeft som R en aantal per run."""
    np.random.seed(seed)
    sums = np.empty(runs)
    cnts = np.empty(runs, np.int64)
    for r in range(runs):
        free_from = -1
        s = 0.0
        k = 0
        for i in range(sig_idx.size):
            if not valid[i]:
                continue
            if sig_idx[i] < free_from:
                continue
            if np.random.random() < p:
                s += R[i]
                k += 1
                free_from = ex_idx[i]
        sums[r] = s
        cnts[r] = k
    return sums, cnts


@njit(cache=True)
def sim_null_a(sig_idx, exL, RL, exS, RS, valid, p, runs, seed):
    """Null A: elke bar met kans p een signaal, munt op de richting."""
    np.random.seed(seed)
    sums = np.empty(runs)
    cnts = np.empty(runs, np.int64)
    for r in range(runs):
        free_from = -1
        s = 0.0
        k = 0
        for i in range(sig_idx.size):
            if not valid[i] or sig_idx[i] < free_from:
                continue
            if np.random.random() < p:
                if np.random.random() < 0.5:
                    s += RL[i]
                    free_from = exL[i]
                else:
                    s += RS[i]
                    free_from = exS[i]
                k += 1
        sums[r] = s
        cnts[r] = k
    return sums, cnts


def calibrate_p(simfun, args, target, seed=1, runs=300):
    """Kies p zodat het gemiddelde aantal trades gelijk is aan target (bisectie)."""
    lo, hi = 1e-6, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        _, cnts = simfun(*args, mid, runs, seed)
        if cnts.mean() < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def percentile(rule_value, null_values):
    less = np.sum(null_values < rule_value)
    eq = np.sum(null_values == rule_value)
    return 100.0 * (less + 0.5 * eq) / null_values.size
