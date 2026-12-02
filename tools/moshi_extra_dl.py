import os
import sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetchlib import *
from concurrent.futures import ThreadPoolExecutor
ids=json.load(open(S+"/raw/moshi/ids.json"))
L=json.load(open(S+"/raw/runnet/list.json"))
rm=[re.search(r'raceId=(\d+)',x['id']).group(1) for x in L if x['id'].startswith('X')]
extra=[i for i in rm if i not in ids]
def one(i):
    try: fetch(f"https://moshicom.com/{i}", S+"/raw/moshi/detail", key=i, delay=0.2); return None
    except Exception as e: return (i,str(e))
with ThreadPoolExecutor(4) as ex:
    bad=[r for r in ex.map(one,extra) if r]
for i in extra: ids[i]=[0]
json.dump(ids,open(S+"/raw/moshi/ids.json","w"))
print("done",len(extra),bad)
