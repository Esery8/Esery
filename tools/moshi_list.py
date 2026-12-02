import os
import sys, re, html, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetchlib import *
allids={}
def total(h):
    t=re.sub(r'<!--.*?-->','',h,flags=re.S); t=re.sub(r'<[^>]+>',' ',t); t=re.sub(r'\s+',' ',t)
    m=re.search(r'([\d,]+)\s*件中\s*([\d,]+)\s*～\s*([\d,]+)\s*件',t)
    return (int(m.group(1).replace(',','')),int(m.group(3).replace(',',''))) if m else (0,0)
for sp in (1,25,26,27):
    page=1
    while True:
        url=f"https://moshicom.com/search?sports_id%5B0%5D={sp}&event_start_date=2027-01-01&event_end_date=2027-12-31&entry_status=no&l=100&page={page}"
        h=fetch(url,S+"/raw/moshi/list",key=f"sp{sp}_p{page:03d}")
        tot,upto=total(h)
        ids=[]
        for i in re.findall(r'href="https://moshicom.com/(\d+)/?"',h):
            if i not in ids: ids.append(i)
        new=[i for i in ids if i not in allids]
        for i in ids: allids.setdefault(i,set()).add(sp)
        print(sp,page,tot,upto,len(ids),len(new),len(allids),flush=True)
        if tot==0 or upto>=tot: break
        page+=1
json.dump({k:sorted(v) for k,v in allids.items()},open(S+"/raw/moshi/ids.json","w"))
print(len(allids))
