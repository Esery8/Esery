import os
import sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetchlib import *
L=json.load(open(S+"/raw/runnet/list.json"))
ids=[x['id'] for x in L if not x['id'].startswith('X')]
ok=0;bad=[]
for i,rid in enumerate(ids):
    try:
        fetch(f"https://runnet.jp/entry/runtes/user/pc/competitionDetailAction.do?raceId={rid}&div=1", S+"/raw/runnet/detail", key=rid, delay=0.25); ok+=1
    except Exception as e:
        bad.append(rid); print("BAD",rid,e,flush=True)
    if i%50==0: print(i,len(ids),flush=True)
print("done",ok,len(bad),bad)
