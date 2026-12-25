import json,os,sys,time,pandas as pd
from concurrent.futures import ThreadPoolExecutor
from api import post
d=pd.read_pickle('markets.pkl'); M={m['marketId']+'_'+str(m['chain']['id']):m for m in json.load(open('raw/markets_all.json'))}
keep=d[(d.supply>0)|(d.borrow>0)|(d.bd>0)|d.listed].id.tolist()
o='(options:{startTimestamp:1672531200, endTimestamp:1798600000, interval:DAY})'
F=['borrowApy','supplyApy','utilization','borrowAssetsUsd','supplyAssetsUsd','collateralAssetsUsd','borrowAssets','supplyAssets','collateralAssets']
q='query($id:String!,$c:Int!){ marketById(marketId:$id, chainId:$c){ historicalState{ %s } } }'%' '.join(f'{f}{o}{{x y}}' for f in F)
jobs=[(k,m) for k,m in M.items() if m['marketId'] in set(keep) and not os.path.exists(f'raw/market_hist/{k}.json')]
print('to do',len(jobs),flush=True)
t0=time.time()
def go(km):
    k,m=km
    if time.time()-t0>540: return 'skip'
    r=post(q,{"id":m['marketId'],"c":m['chain']['id']})
    if 'errors' in r: return 'err '+r['errors'][0]['message'][:80]
    json.dump(r['data']['marketById']['historicalState'],open(f'raw/market_hist/{k}.json','w')); return 'ok'
with ThreadPoolExecutor(6) as ex: res=list(ex.map(go,jobs))
from collections import Counter; print(Counter(r[:20] for r in res), round(time.time()-t0),'s')
