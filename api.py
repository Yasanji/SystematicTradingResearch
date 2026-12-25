import json,urllib.request,time
URL='https://blue-api.morpho.org/graphql'
def post(q,v=None,retries=4):
    for k in range(retries):
        try:
            req=urllib.request.Request(URL,data=json.dumps({"query":q,"variables":v or {}}).encode(),headers={'Content-Type':'application/json'})
            return json.load(urllib.request.urlopen(req,timeout=180))
        except urllib.error.HTTPError as e:
            try: return json.loads(e.read())
            except Exception: time.sleep(3*(k+1))
        except Exception as e:
            time.sleep(3*(k+1))
    return {"errors":[{"message":"failed after retries"}]}
