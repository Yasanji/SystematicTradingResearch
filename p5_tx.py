import json,os,sys,time
from concurrent.futures import ThreadPoolExecutor
from api import post
import pandas as pd
T=sys.argv[1]
Q='''query($a:Int!,$b:Int!){ marketTransactions(first:1000, orderBy:Timestamp, orderDirection:Asc, where:{type_in:[%s], timestamp_gte:$a, timestamp_lte:$b}){ pageInfo{countTotal} items{
 txHash logIndex timestamp chain{id} user{address} market{marketId} data{ ... on MarketTransactionTransferData { assets shares } ... on MarketTransactionCollateralTransferData { assets } } } } }'''%T
t0=time.time()
def grab(a,b):
    r=post(Q,{"a":a,"b":b})
    if 'errors' in r: raise RuntimeError(r['errors'][0]['message'][:150])
    n=r['data']['marketTransactions']['pageInfo']['countTotal']; it=r['data']['marketTransactions']['items']
    if n<=1000: return it
    m=(a+b)//2; return grab(a,m)+grab(m+1,b)
days=list(pd.date_range('2024-01-01','2026-12-22',freq='2D'))+[pd.Timestamp('2027-01-01')]
os.makedirs(f'raw/tx/{T}',exist_ok=True)
def wk(i):
    fn=f'raw/tx/{T}/{days[i]:%Y%m%d}.json'
    if os.path.exists(fn) or time.time()-t0>540: return 0
    a,b=int(days[i].timestamp()),int(days[i+1].timestamp())-1
    try: it=grab(a,b)
    except Exception as e: print(fn,e,flush=True); return 0
    rows=[[x['txHash'],x['logIndex'],x['timestamp'],x['chain']['id'],x['user']['address'],x['market']['marketId'],str(x['data'].get('assets')),str(x['data'].get('shares'))] for x in it]
    json.dump(rows,open(fn,'w')); return len(rows)
with ThreadPoolExecutor(6) as ex: n=sum(ex.map(wk,range(len(days)-1)))
print(T,'fetched',n,'files',len(os.listdir(f'raw/tx/{T}')),'of',len(days)-1, round(time.time()-t0),'s')
