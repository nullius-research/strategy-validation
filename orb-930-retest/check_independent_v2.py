"""Independent re-implementation of test R2 v2.0 (K1 A, K2 A, K3 A) (no code shared with orb_930_retest.py).
Reads the raw MT5 export line by line per day, applies the rule, and compares every trade with trades_<market>.csv.
Usage: python check_r2_onafhankelijk.py <M1.csv> <trades.csv> <slip>
"""
import csv
import sys
from collections import defaultdict
from datetime import datetime, timedelta

src, trades_csv, slip = sys.argv[1], sys.argv[2], float(sys.argv[3])

days = defaultdict(dict)  # NY date -> {minute index 0..389: (o,h,l,c,spread_pts)}
with open(src, encoding="utf-8-sig", errors="replace") as f:
    rd = csv.reader(f, delimiter="\t")
    head = [h.strip("<>").lower() for h in next(rd)]
    ix = {k: head.index(k) for k in ("date", "time", "open", "high", "low", "close", "spread")}
    for row in rd:
        ts = datetime.strptime(row[ix["date"]] + " " + row[ix["time"]][:5], "%Y.%m.%d %H:%M") - timedelta(hours=7)
        m = ts.hour * 60 + ts.minute - (9 * 60 + 30)
        if 0 <= m < 390 and ts.weekday() < 5:
            d = ts.date()
            if m not in days[d]:
                days[d][m] = tuple(float(row[ix[k]]) for k in ("open", "high", "low", "close")) + (float(row[ix["spread"]]) * 0.01,)

mine = {}
for d, bars in days.items():
    if len(bars) < 351 or any(i not in bars for i in range(5)):
        continue
    rh = max(bars[i][1] for i in range(5)); rl = min(bars[i][2] for i in range(5))
    side = 0; loose = False; trade = None
    for j in range(5, 60):
        if j not in bars:
            continue
        o, h, l, c, _ = bars[j]
        if side == 0:
            if c > rh: side, lvl = 1, rh
            elif c < rl: side, lvl = -1, rl
            else: continue
            loose = (l > lvl) if side > 0 else (h < lvl)
            continue
        if not loose:
            if (c < lvl) if side > 0 else (c > lvl): break
            loose = (l > lvl) if side > 0 else (h < lvl)
            continue
        if side > 0 and l <= lvl and c > lvl: trade = (j, l - 0.01); break
        if side < 0 and h >= lvl and c < lvl: trade = (j, h + 0.01); break
        if (c < lvl) if side > 0 else (c > lvl): break
    if not trade:
        continue
    j, stop = trade; sgn = side
    je = next((k for k in range(j + 1, 61) if k in bars), None)
    if je is None:
        continue
    entry = bars[je][0]; risk = sgn * (entry - stop)
    if risk <= 0:
        continue
    ext = max(bars[k][1] for k in range(0, j + 1) if k in bars) if sgn > 0 else min(bars[k][2] for k in range(0, j + 1) if k in bars)
    target = entry + sgn * max(sgn * (ext - entry), 2 * risk)
    exitp = None
    for k in range(je, 90):
        if k not in bars:
            continue
        o, h, l, c, _ = bars[k]; lastc = c
        if (l <= stop) if sgn > 0 else (h >= stop):
            exitp = stop if k == je else (min(stop, o) if sgn > 0 else max(stop, o)); why = "stop"; break
        if k > je and ((h >= target) if sgn > 0 else (l <= target)):
            exitp = target; why = "target"; break
    if exitp is None:
        exitp, why = lastc, "time"
    sp = bars[je][4]
    mine[str(d)] = (sgn, round(entry, 4), round(exitp, 4), why, (sgn * (exitp - entry) - (sp + 2 * slip)) / risk, sp)

theirs = {}
with open(trades_csv) as f:
    for r in csv.DictReader(f):
        theirs[r["date"][:10]] = (int(r["side"]), round(float(r["entry"]), 4), round(float(r["exit"]), 4), r["why"],
                                  float(r["net_r"]), float(r["spread"]))

both = set(mine) & set(theirs)
only_m = sorted(set(mine) - set(theirs)); only_t = sorted(set(theirs) - set(mine))
same = sum(1 for d in both if mine[d][:4] == theirs[d][:4] and abs(mine[d][4] - theirs[d][4]) < 1e-6)
zero_sp = sum(1 for d in both if mine[d][5] <= 0)
print(f"independent trades {len(mine)}, script trades {len(theirs)}, common days {len(both)}, identical {same}")
print(f"only independent: {len(only_m)} {only_m[:10]}")
print(f"only script: {len(only_t)} {only_t[:10]}")
diff = [d for d in both if not (mine[d][:4] == theirs[d][:4] and abs(mine[d][4] - theirs[d][4]) < 1e-6)]
print(f"different: {len(diff)} (of which spread 0 in raw data, script uses yearly median: "
      f"{sum(1 for d in diff if mine[d][5] <= 0)})")
for d in sorted(diff)[:8]:
    print(" ", d, "indep", mine[d], "script", theirs[d])
p1 = sorted(both)
wins = sum(1 for d in p1 if theirs[d][4] > 0)
print(f"PV2 common {len(p1)}, script wins {wins} ({wins/len(p1)*100:.2f}%), "
      f"independent mean net R {sum(mine[d][4] for d in p1)/len(p1):+.4f}, script {sum(theirs[d][4] for d in p1)/len(p1):+.4f}")
