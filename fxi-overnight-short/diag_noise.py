# Diagnose (geen officiele ruiscontrole): 200 nepmarkten, oorzaak van het falen zoeken.
import numpy as np, fxi_overnight as f
rng=np.random.default_rng(99); seeds=rng.integers(0,2**31-1,200)
pa=[];pb=[];pc=[];diffB=[]
for s in seeds:
    d=f.synth(int(s)); idx,rsi=f.signals(d); rall=f.overnight_short(d); cost=4e-4
    el=np.arange(f.WARMUP,len(d['close'])-1); x=rall[idx]-cost; m=x.mean()
    A=f.null_a(rall,el,len(idx),cost,runs=1000,seed=1)
    B=f.null_b(rall,el,[q[:7] for q in d['date']],idx,cost,runs=1000,seed=2)
    el50=np.array([t for t in el if rsi[t]>50])
    C=f.null_a(rall,el50,len(idx),cost,runs=1000,seed=3)
    pa.append(f.percentile_of(m,A));pb.append(f.percentile_of(m,B));pc.append(f.percentile_of(m,C))
for name,v in (("Null A",pa),("Null B maand",pb),("Null B rsi>50",pc)):
    v=np.array(v); print(f"{name}: gem pct {v.mean():.1f}, boven 95 {100*(v>95).mean():.1f}%, onder 5 {100*(v<5).mean():.1f}%")
