import json, numpy as np, pandas as pd
from scipy import stats
px=pd.read_pickle('px.pkl'); P=json.load(open('prices.json')); R=json.load(open('rates.json')); S=json.load(open('sample.json'))
sym2key={v['symbol']:k for k,v in P.items()}; cal=px.index
def raw(sym):
    s=pd.Series(P[sym2key[sym]]['prices']); s.index=pd.to_datetime(s.index); return s.sort_index().reindex(cal).ffill()
BTC,ETH=raw('BTC'),raw('ETH')
chan={'cbBTC':'BTC','WBTC':'BTC','LBTC':'BTC','WETH':'ETH','wstETH':'ETH','weETH':'ETH','rETH':'ETH','OETH':'ETH','mF-ONE':'Yield','reUSD':'Yield','savUSD':'Yield','siUSD':'Yield','wsrUSD':'Yield'}
mk=list(chan)
px2=pd.DataFrame({c:(BTC if chan[c]=='BTC' else ETH if chan[c]=='ETH' else px[c]) for c in mk})
lltv=np.array([S[c][2] for c in mk])
pre0,pre1=pd.Timestamp('2021-01-02'),pd.Timestamp('2025-08-25'); win0,win1=pd.Timestamp('2025-08-26'),pd.Timestamp('2026-12-24')
def hist(c,f):
    h=R[S[c][0]]['historicalState'][f]; return pd.Series({pd.Timestamp(x['x'],unit='s').normalize():x['y'] for x in h}).sort_index()
apy=np.array([hist(c,'borrowApy').loc[win0:win1].mean()*100 for c in mk]); util=np.array([hist(c,'utilization').loc[win0:win1].mean() for c in mk])
w=np.array([hist(c,'borrowAssetsUsd').loc[win0:win1].mean()/1e6 for c in mk]); ndays=np.array([len(hist(c,'borrowApy').loc[win0:win1]) for c in mk])
print('days in window',dict(zip(mk,ndays)))
def shortfalls(a,b,h):
    p=px2.loc[a-pd.Timedelta(days=h):b]; Rr=(p/p.shift(h)).loc[a:b]
    Sh=np.maximum(0,1-Rr.values/lltv)/h; Sh=np.nan_to_num(Sh,nan=0.0)  # missing pre-history -> no loss observed
    return Sh
def bucket(s):
    for lo,a in [(0.45,0.5),(0.30,0.25),(0.15,0.10)]:
        if s>=lo: return a
    return 0.0
def charges(Sh,kappa=0.10,nyears=20000,block=10,seed=1):
    T=Sh.shape[0]; rng=np.random.default_rng(seed); nb=int(np.ceil(365/block))
    idx=((rng.integers(0,T,(nyears,nb))[:,:,None]+np.arange(block))%T).reshape(nyears,-1)[:,:365]
    ann=np.stack([Sh[idx,j].sum(1) for j in range(len(mk))],1)
    L=(ann*w).sum(1); m=int(nyears*0.01); tail=np.argsort(-L)[:m]
    C=L[tail].mean(); eul=(ann[tail]*w).mean(0); EL=ann.mean(0); score=eul/C if C>0 else np.zeros(len(mk))
    sur=np.array([bucket(s) for s in score])
    return dict(EL=EL*100,cap=kappa*eul/w*100,sur=kappa*sur*eul/w*100,spread=(EL+kappa*eul/w*(1+sur))*100,score=score*100)
out={}
for h in (1,3):
    exa=charges(shortfalls(pre0,pre1,h)); ins=charges(shortfalls(win0,win1,h))
    realised=shortfalls(win0,win1,h).mean(0)*365*100
    out[h]=dict(exa=exa,ins=ins,realised=realised)
for kap in (0.06,0.14): out[f'k{kap}']=charges(shortfalls(pre0,pre1,1),kappa=kap)
e=out[1]['exa']; ins=out[1]['ins']; rz=out[1]['realised']
df=pd.DataFrame({'chan':[chan[c] for c in mk],'lltv':lltv,'borrow':w,'ndays':ndays,'apy':apy,'util':util,'EL':e['EL'],'cap':e['cap'],'sur':e['sur'],'spread':e['spread'],'score':e['score'],'realised':rz,'spread_ins':ins['spread']},index=mk)
pd.set_option('display.width',220); print(df.round(2))
def c(a,b): return stats.spearmanr(a,b)[0], stats.pearsonr(a,b)[0]
print('apy vs ex-ante spread (spearman,pearson)',np.round(c(df.apy,df.spread),2))
print('ex-ante spread vs realised shortfall',np.round(c(df.spread,df.realised),2))
print('apy vs realised shortfall',np.round(c(df.apy,df.realised),2))
print('apy vs util',np.round(c(df.apy,df.util),2))
# channel-level
g=df.assign(rev=df.borrow*df.apy/100,loss=df.borrow*df.realised/100).groupby('chan').agg(borrow=('borrow','sum'),rev=('rev','sum'),loss=('loss','sum'),score=('score','sum'),apy=('apy','mean'),spread=('spread','mean'))
g['borrow_sh']=g.borrow/g.borrow.sum()*100; g['rev_sh']=g.rev/g.rev.sum()*100; g['loss_sh']=g.loss/g.loss.sum()*100
print(g.round(2))
# budget-neutral cross-subsidy with ex-ante spreads
rev=(w*apy).sum(); base=(rev-(w*df.spread).sum())/w.sum(); df['fair_bn']=df.spread+base; df['transfer']=w*(df.apy-df.fair_bn)/100
print('base',round(base,2)); print(df[['apy','fair_bn','transfer']].round(2)); 
print('channel transfers',df.groupby('chan').transfer.sum().round(2).to_dict())
# implied depeg probability for yield markets: premium over BTC-market avg apy
btc_apy=df.loc[df.chan=='BTC','apy'].mean(); yl=df[df.chan=='Yield']
for d in (0.10,0.15,0.20,0.30):
    loss=np.maximum(0,1-(1-d)/yl.lltv)
    prem=(yl.apy-btc_apy)/100
    p=(prem/loss).where(loss>0)
    print('depeg',d,'loss/unit',loss.round(3).tolist(),'implied annual prob',p.round(2).tolist())
print('h=3 ex-ante spreads',np.round(out[3]['exa']['spread'],2).tolist(),'realised',np.round(out[3]['realised'],2).tolist())
print('kappa 6/14 spreads',np.round(out['k0.06']['spread'],2).tolist(),np.round(out['k0.14']['spread'],2).tolist())
print('in-sample scores',np.round(ins['score'],1).tolist())
pickle_out={'df':df,'g':g,'out':out,'btc_apy':btc_apy}
pd.to_pickle(pickle_out,'res2.pkl')
