import json,time
from api import post
q='''query($skip:Int!){ markets(first:500, skip:$skip){ pageInfo{countTotal} items{
 marketId creationTimestamp creationBlockNumber lltv listed oracle{address type} irmAddress chain{id network}
 loanAsset{symbol address decimals price{usd}} collateralAsset{symbol address decimals price{usd}}
 realizedBadDebt{ usd } badDebt{ usd }
 state{ borrowAssetsUsd supplyAssetsUsd collateralAssetsUsd borrowApy supplyApy utilization timestamp }
 warnings{ type level } } } }'''
out=[];skip=0
while True:
    r=post(q,{"skip":skip})
    if 'errors' in r: print(skip,r['errors'][0]['message'][:300]); break
    it=r['data']['markets']['items']; out+=it; print(skip,len(it),flush=True)
    if len(it)<500: break
    skip+=500; time.sleep(0.3)
json.dump(out,open('raw/markets_all.json','w'))
print('total',len(out))
