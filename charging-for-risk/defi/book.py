import json, numpy as np, pandas as pd
pos=json.load(open('positions.json')); P=json.load(open('prices.json'))
def price(sym):
    k=[k for k,v in P.items() if v['symbol']==sym][0]; s=pd.Series(P[k]['prices'],dtype=float); s.index=pd.to_datetime(s.index); return s.sort_index()
cal=pd.date_range('2021-01-02','2026-12-24'); BTC=price('BTC').reindex(cal).ffill(); ETH=price('ETH').reindex(cal).ffill()
grp={'cbBTC':'BTC','WBTC':'BTC','LBTC':'BTC','WETH':'ETH','wstETH':'ETH','weETH':'ETH','rETH':'ETH','OETH':'ETH','mF-ONE':'Yield','reUSD':'Yield','savUSD':'Yield','siUSD':'Yield','wsrUSD':'Yield'}
W0,W1=pd.Timestamp('2025-08-26'),pd.Timestamp('2026-12-24'); PRE1=pd.Timestamp('2025-08-25')
rows=[]
for c,g in grp.items():
    d=pos[c]; l=d['lltv']; arr=np.array([(b,hf) for b,_,hf in d['pos'] if hf is not None and hf>0])
    b,hf=arr[:,0],arr[:,1]; w=b/b.sum()
    p=BTC if g=='BTC' else ETH if g=='ETH' else price(c).reindex(cal).ffill(); R=(p/p.shift(1)).values
    def book(sl):
        r=R[sl]; r=r[~np.isnan(r)]
        L=np.maximum(0,1-np.outer(r,hf)/l)   # days x positions
        return (L@w).mean()*365*100
    idx=np.arange(len(cal)); win=(cal>=W0)&(cal<=W1); pre=cal<=PRE1
    order=np.argsort(hf); cw=np.cumsum(w[order]); med=hf[order][np.searchsorted(cw,0.5)]
    rows.append(dict(c=c,g=g,n=len(b),debt=b.sum()/1e6,medHF=med,sh105=w[hf<1.05].sum()*100,sh110=w[hf<1.10].sum()*100,sh125=w[hf<1.25].sum()*100,
                     book_win=book(win),book_pre=book(pre)))
df=pd.DataFrame(rows).set_index('c'); pd.set_option('display.width',200); print(df.round(2))
G=df.assign(dw=lambda x:x.debt).groupby('g').apply(lambda x: pd.Series({'debt':x.debt.sum(),'medHF_w':np.average(x.medHF,weights=x.debt),'sh110':np.average(x.sh110,weights=x.debt),'sh125':np.average(x.sh125,weights=x.debt),'book_win':np.average(x.book_win,weights=x.debt),'book_pre':np.average(x.book_pre,weights=x.debt)}))
print(G.round(3)); df.to_csv('defi_borrower_positions_summary.csv')

# Pooled, debt-weighted medians by collateral type (Table 6)
med={}
for g in ['BTC','ETH','Yield']:
    b=[];h=[]
    for c,gg in grp.items():
        if gg!=g: continue
        a=np.array([(x,hf) for x,_,hf in pos[c]['pos'] if hf is not None and hf>0]); b+=list(a[:,0]); h+=list(a[:,1])
    b=np.array(b);h=np.array(h);o=np.argsort(h);cw=np.cumsum(b[o])/b.sum(); med[g]=round(float(h[o][np.searchsorted(cw,0.5)]),2)
print('pooled debt-weighted median health factor',med)
