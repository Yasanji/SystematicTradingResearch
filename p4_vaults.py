import json,time,os
from concurrent.futures import ThreadPoolExecutor
from api import post
o='(options:{startTimestamp:1672531200,endTimestamp:1798600000,interval:DAY})'
q='''query($s:Int!){ vaults(first:200, skip:$s){ pageInfo{countTotal} items{ address name symbol chain{id} asset{symbol decimals} creationTimestamp listed
 state{ totalAssetsUsd fee curator allocation{ supplyAssetsUsd supplyCap market{ marketId } } } } } }'''
V=[];s=0
while True:
    r=post(q,{"s":s})
    if 'errors' in r: print(r['errors'][0]['message'][:200]); break
    it=r['data']['vaults']['items']; V+=it
    if len(it)<200: break
    s+=200
json.dump(V,open('raw/vaults/vaults_all.json','w')); print('vaults',len(V))
qh='''query($a:String!,$c:Int!){ vaultByAddress(address:$a, chainId:$c){ historicalState{ totalAssetsUsd%s{x y} totalAssets%s{x y} apy%s{x y} netApy%s{x y} allocation{ market{marketId} supplyAssetsUsd%s{x y} } } } }'''%(o,o,o,o,o)
big=[v for v in V if (v['state'] or {}).get('totalAssetsUsd') and v['state']['totalAssetsUsd']>1e5 and v['state']['totalAssetsUsd']<5e9]
print('vaults over $100k',len(big))
t0=time.time()
def go(v):
    fn=f"raw/vaults/{v['address']}_{v['chain']['id']}.json"
    if os.path.exists(fn) or time.time()-t0>500: return 'skip'
    r=post(qh,{"a":v['address'],"c":v['chain']['id']})
    if 'errors' in r: return 'err '+r['errors'][0]['message'][:120]
    json.dump(r['data']['vaultByAddress'],open(fn,'w')); return 'ok'
with ThreadPoolExecutor(5) as ex: res=list(ex.map(go,big))
from collections import Counter; print(Counter(x[:60] for x in res))
