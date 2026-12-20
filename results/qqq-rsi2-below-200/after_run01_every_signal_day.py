#!/usr/bin/env python3
"""Test AB, AFTER run 01, not fixed in advance, descriptive only. Does not change run 01 or any verdict.
Question: the source reports 539 trades; run 01 found 539 signal days but 213 trades (one position at a time).
What do the statistics look like if every signal day counts as its own trade (overlapping positions allowed)?
Uses the unchanged functions of qqq_rsi2_below_200.py v1.0."""
import sys, numpy as np
sys.path.insert(0, "../../qqq-rsi2-below-200")  # run from this folder
import qqq_rsi2_below_200 as T
d, o, h, l, c = T.load(sys.argv[1])
rsi = T.rsi_wilder(c); ma = T.moving_avg(c); sig = T.signals(rsi, c, ma, "below"); nx = T.next_exit(rsi)
lo, hi = 0, len(d) - 1
days = [s for s in range(T.WARMUP, hi) if sig[s]]
tr = [T.trade_from(s, nx, hi, 0)[0:2] + (T.trade_from(s, nx, hi, 0)[3],) for s in days]
for bp in (2, 6):
    r = T.rets(o, c, tr, bp / 1e4)
    print(f"every signal day a trade, {bp} bp: trades {len(r)}  win rate {100*(r>0).mean():.1f}%  mean {100*r.mean():+.3f}%  "
          f"PF {T.pf(r):.2f}  worst {100*r.min():+.2f}%  open at end {sum(t[2] for t in tr)}")
