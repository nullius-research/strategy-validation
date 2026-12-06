"""Na run 01, beschrijvend: alle trades van de regel en van de klassieke RSI naar CSV.
Zelfde code, instellingen en begindata als run01.py (kosten 1x, K3-A). Geen nieuwe toets."""
import numpy as np, pandas as pd, data_load as dfx, rsi_kde as fk
START = {"BTCUSDT": "2019-01-01", "XAUUSD": "2017-05-01", "US500": "2017-04-01", "EURGBP": "1999-01-01"}

def cost_fn_for(name, spread):
    if name == "XAUUSD": return lambda en, xp, ei, xi: np.full(en.size, 0.40)
    if name == "BTCUSDT": return lambda en, xp, ei, xi: 0.0006 * (en + xp)
    if name == "EURGBP": return lambda en, xp, ei, xi: np.full(en.size, 0.00012)
    return lambda en, xp, ei, xi: (spread[ei] + spread[xi]) / 2 * 0.01 + 2 * 0.25

rows = []
for name in ("BTCUSDT", "XAUUSD", "US500", "EURGBP"):
    d = dfx.load(name); d = d[d.time >= START[name]].reset_index(drop=True)
    o, h, l, c = (d[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    S = fk.signals(o, h, l, c); idx, dirs, filt = S["idx_all"], S["dir_all"], S["filt"]
    ex, en, xp, rk = fk.outcomes(o, h, l, c, S["atr"], idx, dirs, 0, 2.0)
    valid = ex >= 0; exs = np.where(valid, ex, 0)
    R = fk.r_values(dirs, en, xp, np.where(rk > 0, rk, 1), cost_fn_for(name, d["spread"].to_numpy(float)), 1.0, idx, exs)
    for lab, mask in (("kde", valid & filt), ("klassiek", valid)):
        tk = fk.take_sequential(idx, ex, mask)
        t = d.time.to_numpy()
        rows.append(pd.DataFrame({"variant": lab, "markt": name, "instap": t[idx[tk] + 1], "uitstap": t[ex[tk]],
                                  "richting": np.where(dirs[tk] == 1, "long", "short"), "instapprijs": en[tk],
                                  "uitstapprijs": xp[tk], "risico": rk[tk], "R_netto": R[tk],
                                  "kde": np.where(dirs[tk] == 1, S["lowP"][idx[tk]], S["highP"][idx[tk]])}))
df = pd.concat(rows).sort_values(["variant", "uitstap", "instap"])
df.to_csv("trades_p1.csv", index=False, float_format="%.6f")
print(df.groupby(["variant", "markt"]).size())
