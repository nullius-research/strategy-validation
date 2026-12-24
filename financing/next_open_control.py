"""RSI(2) pullback, next-open version, against random entries that pay the same financing.
Usage: python financing/next_open_control.py <folder of rsi2_next_open.py> <prices.csv with date,open,close>"""
import sys,numpy as np; sys.path.insert(0,sys.argv[1]); import rsi2_next_open as R; from fedfunds import FF
d,o,c=R.load(sys.argv[2]); lo=int(np.searchsorted(d,'2007-01-01')); hi=int(np.searchsorted(d,'2026-10-30',side='right'))-1
D=d.astype('datetime64[D]').astype(int); ff=np.array([FF.get(x[:7],3.88) for x in d])
base=R.rets
for n,f in (('no financing',None),('Fed funds + 2.50%',lambda i:ff[i+1]+2.5),('Fed funds + 5.72%',lambda i:ff[i+1]+5.72),('fixed 9.60%',lambda i:9.6)):
    def rets(o,c,tr,cost,f=f):
        r=base(o,c,tr,cost)
        if f is None: return r
        return r-np.array([(D[min(j+1,len(D)-1)]-D[i+1])*f(i)/36500 for i,j,_ in tr])
    R.rets=rets; x=R.evaluate(d,o,c,lo,hi,.0002,10000,np.random.default_rng(23))
    print(n,x['n'],f"mean {100*x['mean']:+.3f} Null A median {100*x['nullA'][1]:+.3f} percentile {x['pctA']:.1f}")
