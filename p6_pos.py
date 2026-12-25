import json,os,time,pandas as pd
from concurrent.futures import ThreadPoolExecutor
from api import post
P=pd.read_pickle('borrower_pairs.pkl')
o='(options:{startTimestamp:1704067200, endTimestamp:1798600000, interval:DAY})'
Q='query($id:String!,$c:Int!,$u:[String!]){ marketPositions(first:25, where:{marketUniqueKey_in:[$id],chainId_in:[$c],userAddress_in:$u}){ items{ user{address} historicalState{ borrowAssets%s{x y} collateral%s{x y} } } } }'%(o,o)
jobs=[]
for k,g in P.groupby('k'):
    us=g.user.tolist(); m,c=g.market.iloc[0],int(g.chain.iloc[0])
    for i in range(0,len(us),25): jobs.append((f'{k}_{i//25:05d}',m,c,us[i:i+25]))
todo=[j for j in jobs if not os.path.exists(f'raw/pos/{j[0]}.json')]
print('batches',len(jobs),'to do',len(todo),flush=True)
t0=time.time()
def go(j):
    if time.time()-t0>530: return 'skip'
    fn,m,c,us=j
    r=post(Q,{"id":m,"c":c,"u":us})
    if 'errors' in r: return 'err '+r['errors'][0]['message'][:60]
    out={}
    for it in r['data']['marketPositions']['items']:
        h=it['historicalState']; b={p['x']:p['y'] for p in h['borrowAssets'] or [] if p['y'] not in (None,'0',0)}
        cl={p['x']:p['y'] for p in h['collateral'] or [] if p['y'] not in (None,'0',0)}
        days=sorted(set(b)|set(cl)); out[it['user']['address']]=[[d,str(b.get(d,0)),str(cl.get(d,0))] for d in days]
    json.dump(out,open(f'raw/pos/{fn}.json','w')); return 'ok'
with ThreadPoolExecutor(8) as ex: res=list(ex.map(go,todo))
from collections import Counter; print(Counter(x[:40] for x in res), round(time.time()-t0),'s', len(os.listdir('raw/pos')),'of',len(jobs))
