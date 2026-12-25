import json, numpy as np, pandas as pd
P=json.load(open('prices.json')); R=json.load(open('rates.json')); ok=json.load(open('sane.json'))
sym2key={v['symbol']:k for k,v in P.items()}
def series(sym):
    s=pd.Series(P[sym2key[sym]]['prices']); s.index=pd.to_datetime(s.index); return s.sort_index()
cal=pd.date_range('2021-01-02','2026-12-24',freq='D')
def ff(s): return s.reindex(cal).ffill()
BTC,ETH=ff(series('BTC')),ff(series('ETH'))
crypto={'cbBTC':'BTC','WBTC':'BTC','LBTC':'BTC','WETH':'ETH','wstETH':'ETH','weETH':'ETH','rETH':'ETH','OETH':'ETH'}
yieldt=['mF-ONE','reUSD','savUSD','siUSD','wsrUSD']
prices={}
for sym,u in crypto.items():
    own=ff(series(sym)); und=BTC if u=='BTC' else ETH
    # splice: before own history, use underlying scaled
    first=series(sym).index.min()
    sp=own.copy(); scale=own.loc[first]/und.loc[first]
    sp.loc[cal<first]=und.loc[cal<first]*scale
    prices[sym]=sp
for sym in yieldt: prices[sym]=ff(series(sym))
px=pd.DataFrame(prices)
# choose market per collateral: largest borrow with longest history
mk={}
for m in ok:
    c=m['collateralAsset']['symbol']
    if c in px.columns:
        h=R.get(m['marketId'])
        if not h: continue
        n=len(h['historicalState']['borrowApy'])
        if c not in mk or n>mk[c][1]: mk[c]=(m['marketId'],n,int(m['lltv'])/1e18,m['state']['borrowAssetsUsd'])
win0=pd.Timestamp('2025-08-26')
for c,(mid,n,l,b) in mk.items():
    s=px[c].loc[win0:]
    r1=s.pct_change().dropna(); r3=(s/s.shift(3)-1).dropna()
    print(f"{c:8s} lltv {l:.3f} cushion {1-l:.3f} borrow {b/1e6:6.1f}m  min1d {r1.min()*100:6.1f}% min3d {r3.min()*100:6.1f}%  total {(s.iloc[-1]/s.iloc[0]-1)*100:6.1f}%")
px.to_pickle('px.pkl'); json.dump({c:list(v) for c,v in mk.items()},open('sample.json','w'))
