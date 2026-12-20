"""Test AB data check: metadata only (dates, gaps, missing values, OHLC consistency). No signals, no returns."""
import csv, sys, numpy as np
from datetime import date
for path in sys.argv[1:]:
    rows = list(csv.DictReader(open(path)))
    cols = list(rows[0].keys())
    d = [r["date"][:10] for r in rows]
    bad = [r["date"] for r in rows if any(r.get(k) in ("", "null", "None", None) for k in ("open", "high", "low", "close"))]
    ok = [r for r in rows if r["date"] not in bad]
    o, h, l, c = (np.array([float(r[k]) for r in ok]) for k in ("open", "high", "low", "close"))
    dd = [date.fromisoformat(x) for x in d]
    gaps = [(dd[i-1].isoformat(), dd[i].isoformat(), (dd[i]-dd[i-1]).days) for i in range(1, len(dd)) if (dd[i]-dd[i-1]).days > 4]
    print(f"{path.split('/')[-1]}: columns {cols}")
    print(f"  rows {len(rows)}, first {d[0]}, last {d[-1]}, sorted {d == sorted(d)}, duplicates {len(d)-len(set(d))}")
    print(f"  rows with missing OHLC {len(bad)} {bad[:5]}")
    print(f"  open outside [low, high]: {int(np.sum((o < l*0.9999) | (o > h*1.0001)))}; close outside: {int(np.sum((c < l*0.9999) | (c > h*1.0001)))}; high < low: {int(np.sum(h < l))}")
    print(f"  non-positive prices {int(np.sum(np.minimum.reduce([o,h,l,c]) <= 0))}; zero-range days {int(np.sum(h == l))}")
    print(f"  calendar gaps > 4 days: {len(gaps)} {gaps[:8]}")
    if "volume" in cols:
        v = np.array([float(r['volume'] or 0) for r in ok]); print(f"  zero-volume days {int(np.sum(v == 0))}")
