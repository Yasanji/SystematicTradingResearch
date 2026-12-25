import json,urllib.request,time
ok=json.load(open('sane.json'))
def post(q,v):
    req=urllib.request.Request('https://blue-api.morpho.org/graphql',data=json.dumps({"query":q,"variables":v}).encode(),headers={'Content-Type':'application/json'})
    try: return json.load(urllib.request.urlopen(req,timeout=120))
    except urllib.error.HTTPError as e: return json.loads(e.read())
q='''query($id:String!){ marketById(marketId:$id, chainId:1){ creationTimestamp lltv collateralAsset{symbol address}
 realizedBadDebt{ usd }
 historicalState{
  borrowApy(options:{startTimestamp:1704067200, endTimestamp:1798300000, interval:DAY}){ x y }
  utilization(options:{startTimestamp:1704067200, endTimestamp:1798300000, interval:DAY}){ x y }
  borrowAssetsUsd(options:{startTimestamp:1704067200, endTimestamp:1798300000, interval:DAY}){ x y }
  collateralAssetsUsd(options:{startTimestamp:1704067200, endTimestamp:1798300000, interval:DAY}){ x y } } } }'''
out={}
for m in ok:
    d=post(q,{"id":m['marketId']})
    if 'errors' in d: print(m['collateralAsset']['symbol'],d['errors'][0]['message'][:120]); continue
    out[m['marketId']]=d['data']['marketById']
    h=d['data']['marketById']['historicalState']; bd=d['data']['marketById']['realizedBadDebt']
    print(f"{m['collateralAsset']['symbol']:22s} days {len(h['borrowApy']):4d} badDebt {bd}")
    time.sleep(0.3)
json.dump(out,open('rates.json','w'))
