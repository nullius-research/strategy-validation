import pandas as pd, numpy as np
d=pd.read_csv('BTCUSDT_30m_binance.csv'); tr=pd.read_csv('trades_P1.csv')
c,h,l,o=d.close,d.high,d.low,d.open
# independent formulas (pandas only)
w=np.exp(-((np.arange(50)-0.85*49)**2)/(2*(50/6)**2)); w/=w.sum()
alma=c.rolling(50).apply(lambda x:(x*w).sum(),raw=True)
sd=c.rolling(20).std(ddof=0); b=c.rolling(20).mean()
trr=pd.concat([h-l,(h-c.shift()).abs(),(l-c.shift()).abs()],axis=1).max(axis=1); trr.iloc[0]=h.iloc[0]-l.iloc[0]
kc=trr.rolling(20).mean()*1.5
on=(b-1.5*sd>b-kc)&(b+1.5*sd<b+kc); off=(b-1.5*sd<b-kc)&(b+1.5*sd>b+kc)
x=c-((h.rolling(20).max()+l.rolling(20).min())/2+b)/2
val=x.rolling(20).apply(lambda y:np.polyval(np.polyfit(np.arange(20),y,1),19),raw=True)
ma2=c.rolling(100).mean()-0.5*c.rolling(100).std(ddof=0)
st=((c>ma2).astype(float).rolling(60).sum()*100/60).ewm(span=2,adjust=False).mean()
atr=trr.copy()*np.nan; a=trr.iloc[:14].mean(); vals=[np.nan]*13+[a]
for v in trr.iloc[14:]: a=a+(v-a)/14; vals.append(a)
atr=pd.Series(vals)
rng=np.random.default_rng(5); pick=sorted(rng.choice(len(tr),5,replace=False))
for i in pick:
    t=int(tr.signal_bar[i]); dd=int(tr.dir[i])
    ok=off[t] and on[t-1] and np.sign(val[t])==dd and np.sign(c[t]-alma[t])==dd and st[t]>25
    e=o[t+1]; stop=c[t]-dd*2.5*atr[t]; R=(e-stop)*dd; tgt=e+dd*2*R
    j=t+1
    while True:
        if dd==1:
            if l[j]<=stop: px=min(o[j],stop) if j>t+1 else stop;break
            if h[j]>=tgt: px=max(o[j],tgt) if j>t+1 else tgt;break
        else:
            if h[j]>=stop: px=max(o[j],stop) if j>t+1 else stop;break
            if l[j]<=tgt: px=min(o[j],tgt) if j>t+1 else tgt;break
        j+=1
    netR=dd*(px-e)/R-0.0012*e/R
    print(tr.signal_time[i],'dir',dd,'signal ok',ok,'exit bar',j,'vs',tr.exit_bar[i],'netR %.4f vs %.4f'%(netR,tr.net_R[i]))
