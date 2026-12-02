import os
import sys, re, html, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetchlib import *
allids={}
months=[f"2027{m:02d}" for m in range(1,13)]
for mo in months:
    page=1; total=None
    while True:
        url=f"https://www.sportsentry.ne.jp/events/running?month%5B0%5D={mo}&order=opendate&page={page}"
        try:
            h=fetch(url,S+"/raw/se/list",key=f"{mo}_p{page:03d}")
        except Exception as e:
            print("ERR",mo,page,e); break
        c=re.findall(r'<span class="result_count">(\d+)</span>',h)
        total=int(c[0]) if c else 0
        ev=[]
        for e in re.findall(r'href="(?:https://www.sportsentry.ne.jp)?/event/t/(\d+)',h):
            if e not in ev: ev.append(e)
        new=[e for e in ev if e not in allids]
        for e in ev: allids.setdefault(e,set()).add(mo)
        if page==1 or page%5==0: print(mo,page,total,len(ev),len(new),len(allids),flush=True)
        if page*10>=total: break
        page+=1
json.dump({k:sorted(v) for k,v in allids.items()},open(S+"/raw/se/ids.json","w"))
print(len(allids))
