import json,urllib.request,time,datetime
ok=json.load(open('sane.json'))
tok={}
for m in ok: c=m['collateralAsset']; tok.setdefault('ethereum:'+c['address'].lower(),c['symbol'])
tok['coingecko:bitcoin']='BTC'; tok['coingecko:ethereum']='ETH'; tok['coingecko:usd-coin']='USDC'
start0=int(datetime.datetime(2021,1,1).timestamp()); now=int(time.time())
out={}
for key,sym in tok.items():
    pts={}
    s=start0
    while s<now:
        url=f"https://coins.llama.fi/chart/{key}?start={s}&span=365&period=1d&searchWidth=600"
        try:
            d=json.load(urllib.request.urlopen(url,timeout=40))
            for p in (list(d['coins'].values())[0]['prices'] if d['coins'] else []):
                day=datetime.datetime.utcfromtimestamp(p['timestamp']).strftime('%Y-%m-%d'); pts[day]=p['price']
        except Exception as e: pass
        s+=365*86400; time.sleep(0.25)
    out[key]=dict(symbol=sym,prices=pts)
    ds=sorted(pts); print(f"{sym:24s} {len(ds):5d} days", (ds[0],ds[-1]) if ds else '')
json.dump(out,open('prices.json','w'))
