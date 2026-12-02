import os
import sys, re, html, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetchlib import *
def clean(s): return re.sub(r'[ \t]+',' ',html.unescape(re.sub(r'<br\s*/?>','\n',s))).strip()
out=[]
for m in range(1,13):
    h=fetch(f"https://www.jaaf.or.jp/competition/list/?year=2026&month={m}", S+"/raw/misc/jaaf", key=f"list_2026_{m:02d}")
    ul=re.search(r'<ul class="newsList compeList">(.*?)</ul>',h,re.S)
    if not ul: continue
    for li in re.findall(r'<li>(.*?)</li>',ul.group(1),re.S):
        a=re.search(r'href="(/competition/detail/(\d+)/)"',li); d=re.search(r'<span class="compeDate">(.*?)</span>',li,re.S); p=re.search(r'<p>(.*?)</p>',li,re.S)
        out.append(dict(id=a.group(2) if a else None,url="https://www.jaaf.or.jp"+a.group(1) if a else None,date=clean(re.sub(r'<[^>]+>','',d.group(1))) if d else '',name=re.sub(r'<[^>]+>','',clean(p.group(1))) if p else ''))
seen=set(); L=[]
for o in out:
    if o['id'] in seen: continue
    seen.add(o['id']); L.append(o)
json.dump(L,open(S+"/raw/misc/jaaf/list26.json","w"),ensure_ascii=False,indent=1)
L27=json.load(open(S+"/raw/misc/jaaf/list.json"))
tbd=[x for x in L27 if '調整中' in x['date']]
print(len(L),len(tbd))
for x in tbd: print('TBD',x['name'].split('\n')[0],'|',x['url'])
for o in L:
    if re.search(r'駅伝|マラソン|ハーフ|10000m|ディスタンス',o['name']): print('26',o['date'],'|',o['name'].split('\n')[0])
