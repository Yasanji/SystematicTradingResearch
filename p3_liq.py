import json,os,time
from concurrent.futures import ThreadPoolExecutor
from api import post
import pandas as pd
Q='''query($a:Int!,$b:Int!){ marketTransactions(first:1000, orderBy:Timestamp, orderDirection:Asc, where:{type_in:[Liquidation], timestamp_gte:$a, timestamp_lte:$b}){ pageInfo{countTotal} items{
 txHash logIndex blockNumber timestamp chain{id} user{address} market{ marketId lltv loanAsset{symbol decimals} collateralAsset{symbol decimals} }
 data{ ... on MarketTransactionLiquidationData { seizedAssets repaidAssets repaidShares badDebtAssets badDebtShares liquidator } } } } }'''
t0=time.time()
def grab(a,b):
    r=post(Q,{"a":a,"b":b})
    if 'errors' in r: raise RuntimeError(r['errors'][0]['message'][:150])
    n=r['data']['marketTransactions']['pageInfo']['countTotal']; it=r['data']['marketTransactions']['items']
    if n<=1000: return it
    m=(a+b)//2; return grab(a,m)+grab(m+1,b)
days=pd.date_range('2024-01-01','2026-12-26',freq='7D')
def wk(i):
    fn=f'raw/liq/{days[i]:%Y%m%d}.json'
    if os.path.exists(fn) or time.time()-t0>540: return 0
    a,b=int(days[i].timestamp()),int(days[i+1].timestamp())-1
    try: it=grab(a,b)
    except Exception as e: print(fn,e,flush=True); return 0
    json.dump(it,open(fn,'w')); return len(it)
with ThreadPoolExecutor(4) as ex: n=sum(ex.map(wk,range(len(days)-1)))
print('fetched',n,'files',len(os.listdir('raw/liq')),'of',len(days)-1, round(time.time()-t0),'s')
