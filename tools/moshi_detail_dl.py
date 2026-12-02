import os
import sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetchlib import *
from concurrent.futures import ThreadPoolExecutor
ids=list(json.load(open(S+"/raw/moshi/ids.json")).keys())
bad=[]
def one(i):
    try:
        fetch(f"https://moshicom.com/{i}", S+"/raw/moshi/detail", key=i, delay=0.2); return None
    except Exception as e:
        return (i,str(e))
with ThreadPoolExecutor(4) as ex:
    for n,r in enumerate(ex.map(one,ids)):
        if r: bad.append(r); print("BAD",r,flush=True)
        if n%100==0: print(n,len(ids),flush=True)
print("done",len(ids),len(bad))
json.dump(bad,open(S+"/raw/moshi/bad.json","w"))
