# Independent recomputation from raw JSON (no reuse of analyse2.py)
import json, numpy as np, pandas as pd
from scipy.stats import spearmanr, pearsonr
P=json.load(open('prices.json')); R=json.load(open('rates.json')); S=json.load(open('sample.json'))
def price(sym):
    k=[k for k,v in P.items() if v['symbol']==sym][0]
    s=pd.Series(P[k]['prices'],dtype=float); s.index=pd.to_datetime(s.index); return s.sort_index()
cal=pd.date_range('2021-01-02','2026-12-24'); BTC=price('BTC').reindex(cal).ffill(); ETH=price('ETH').reindex(cal).ffill()
grp={'cbBTC':'BTC','WBTC':'BTC','LBTC':'BTC','WETH':'ETH','wstETH':'ETH','weETH':'ETH','rETH':'ETH','OETH':'ETH','mF-ONE':'Yield','reUSD':'Yield','savUSD':'Yield','siUSD':'Yield','wsrUSD':'Yield'}
W0,W1=pd.Timestamp('2025-08-26'),pd.Timestamp('2026-12-24'); PRE1=pd.Timestamp('2025-08-25')
rows=[]
for c,g in grp.items():
    mid,_,lltv,_=S[c]; hs=R[mid]['historicalState']
    def ser(f): return pd.Series({pd.to_datetime(d['x'],unit='s').normalize():d['y'] for d in hs[f]}).sort_index().loc[W0:W1]
    apy=ser('borrowApy'); b=ser('borrowAssetsUsd'); u=ser('utilization')
    p=BTC if g=='BTC' else ETH if g=='ETH' else price(c).reindex(cal).ffill()
    r1=p/p.shift(1)
    loss=np.maximum(0,1-r1/lltv)
    rows.append(dict(c=c,g=g,lltv=lltv,days=len(apy),apy=apy.mean()*100,borrow=b.mean()/1e6,util=u.mean(),
        EL_pre=loss.loc[:PRE1].fillna(0).mean()*365*100, gap_win=loss.loc[W0:W1].fillna(0).mean()*365*100,
        nbig_pre=int((r1.loc[:PRE1]<0.86).sum()), nbig_win=int((r1.loc[W0:W1]<0.86).sum())))
d=pd.DataFrame(rows).set_index('c'); pd.set_option('display.width',200)
print(d.round(3))
paper=pd.read_csv('defi_market_results.csv',index_col=0)
print('max |apy diff|',(d.apy-paper.apy).abs().max(),' max |borrow diff|',(d.borrow-paper.borrow).abs().max(),' max |EL diff|',(d.EL_pre-paper.EL).abs().max(),' max |gap diff|',(d.gap_win-paper.realised).abs().max())
sp=paper.spread
print('spearman spread~gap',round(spearmanr(sp,d.gap_win)[0],3),'pearson',round(pearsonr(sp,d.gap_win)[0],3))
print('spearman apy~spread',round(spearmanr(d.apy,sp)[0],3),'apy~gap',round(spearmanr(d.apy,d.gap_win)[0],3),'apy~util',round(spearmanr(d.apy,d.util)[0],3))
# group-level
G=d.assign(rev=d.borrow*d.apy,lossw=d.borrow*d.gap_win).groupby('g').agg(borrow=('borrow','sum'),rev=('rev','sum'),loss=('lossw','sum'))
print((G/G.sum()*100).round(1)); print('mean apy by group',d.groupby('g').apy.mean().round(2).to_dict(),'util range',d.util.min().round(2),d.util.max().round(2))
# transfers budget-neutral
base=((d.borrow*d.apy).sum()-(d.borrow*sp).sum())/d.borrow.sum(); tr=d.borrow*(d.apy-(sp+base))/100
print('transfers by group ($m)',tr.groupby(d.g).sum().round(2).to_dict())
# implied depeg probabilities
btc=d[d.g=='BTC'].apy.mean(); y=d[d.g=='Yield']
for dd in (0.15,0.30):
    L=1-(1-dd)/y.lltv; print(dd,'premiums',(y.apy-btc).round(2).to_dict(),'prob',((y.apy-btc)/100/L).round(3).to_dict())
print('big-fall days pre/win BTC',d.loc['WBTC',['nbig_pre','nbig_win']].tolist(),'ETH',d.loc['WETH',['nbig_pre','nbig_win']].tolist())
