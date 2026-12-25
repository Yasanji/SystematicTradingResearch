import json,urllib.request,time
S=json.load(open('sample.json'))
def post(q,v):
    req=urllib.request.Request('https://blue-api.morpho.org/graphql',data=json.dumps({"query":q,"variables":v}).encode(),headers={'Content-Type':'application/json'})
    try: return json.load(urllib.request.urlopen(req,timeout=120))
    except urllib.error.HTTPError as e: return json.loads(e.read())
q='query($id:String!,$skip:Int!){ marketPositions(first:1000, skip:$skip, orderBy:BorrowShares, orderDirection:Desc, where:{marketUniqueKey_in:[$id], chainId_in:[1]}){ pageInfo{countTotal} items{ user{address} state{ borrowAssetsUsd collateralUsd } healthFactor } } }'
out={}
for c,(mid,_,lltv,_) in S.items():
    if c not in ['cbBTC','WBTC','LBTC','WETH','wstETH','weETH','rETH','OETH','mF-ONE','reUSD','savUSD','siUSD','wsrUSD']: continue
    items=[]; skip=0
    while True:
        d=post(q,{"id":mid,"skip":skip})
        if 'errors' in d: print(c,d['errors'][0]['message'][:100]); break
        its=d['data']['marketPositions']['items']; items+=its
        if len(its)<1000 or (its and (its[-1]['state']['borrowAssetsUsd'] or 0)<1): break
        skip+=1000; time.sleep(0.3)
    pos=[(i['state']['borrowAssetsUsd'] or 0,i['state']['collateralUsd'] or 0,i['healthFactor']) for i in items if (i['state']['borrowAssetsUsd'] or 0)>100]
    out[c]=dict(lltv=lltv,pos=pos)
    tot=sum(p[0] for p in pos); print(f"{c:8s} positions {len(pos):5d} debt {tot/1e6:7.1f}m")
json.dump(out,open('positions.json','w'))
