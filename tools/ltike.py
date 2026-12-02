import os
import sys, re, html, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetchlib import *
def clean(s): return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',s))).strip()
out={}
page=1
while True:
    url=f"https://do.l-tike.com/app/dss/racesearch/raceSearchResult?pdate_from=20261202&tig=811%2C812%2C814%2C816%2C817&page={page}&size=60"
    h=fetch(url,S+"/raw/misc/ltike",key=f"list_p{page}")
    m=re.search(r'該当\s*:\s*(\d+)\s*件中',re.sub(r'<[^>]+>',' ',h)); tot=int(m.group(1)) if m else 0
    secs=re.split(r'<section class="mB40">',h)[1:]
    n=0
    for s in secs:
        a=re.search(r'race/detail\?acd=([\w-]+)',s)
        if not a: continue
        nm=re.search(r'<span class="fSize110 ">(.*?)</span>',s,re.S)
        cat=re.search(r'<span class="eventCat[^"]*">(.*?)</span>',s,re.S)
        d=re.search(r'<td class="firstTd date">.*?<span>([^<]*)</span></td>',s,re.S)
        pl=re.search(r'<td class="place">.*?</span><span>(.*?)</span></td>',s,re.S)
        out[a.group(1)]=dict(id=a.group(1),name=clean(nm.group(1)) if nm else '',cat=clean(cat.group(1)) if cat else '',date=clean(d.group(1)) if d else '',place=clean(pl.group(1)) if pl else '',url=f"https://do.l-tike.com/app/dss/race/detail?acd={a.group(1)}")
        n+=1
    print(page,tot,n,len(out))
    if page*60>=tot or n==0: break
    page+=1
for k,v in out.items():
    if '2027' in v['date']:
        try: fetch(v['url'],S+"/raw/misc/ltike",key="d_"+k)
        except Exception as e: print("ERR",k,e)
json.dump(list(out.values()),open(S+"/raw/misc/ltike/list.json","w"),ensure_ascii=False,indent=1)
n27=[v for v in out.values() if '2027' in v['date']]
print(len(n27))
for v in n27[:12]: print(v['date'],'|',v['name'],'|',v['place'][:40],'|',v['cat'])
