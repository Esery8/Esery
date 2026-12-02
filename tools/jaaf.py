import os
import sys, re, html, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetchlib import *
def clean(s): return re.sub(r'[ \t]+',' ',html.unescape(re.sub(r'<br\s*/?>','\n',s))).strip()
def text(h):
    b=re.sub(r'<script.*?</script>|<style.*?</style>|<!--.*?-->','',h,flags=re.S)
    t=re.sub(r'<(br|/p|/tr|/li|/div|/h\d|/dd|/dt|/th|/td)[^>]*>','\n',b)
    t=html.unescape(re.sub(r'<[^>]+>','',t)); t=re.sub(r'[ \t\r]+',' ',t); return re.sub(r'\n\s*\n+','\n',t)
out=[]
for m in range(1,13):
    h=fetch(f"https://www.jaaf.or.jp/competition/list/?year=2027&month={m}", S+"/raw/misc/jaaf", key=f"list_2027_{m:02d}")
    ul=re.search(r'<ul class="newsList compeList">(.*?)</ul>',h,re.S)
    if not ul: print(m,"no list"); continue
    for li in re.findall(r'<li>(.*?)</li>',ul.group(1),re.S):
        a=re.search(r'href="(/competition/detail/(\d+)/)"',li)
        d=re.search(r'<span class="compeDate">(.*?)</span>',li,re.S)
        p=re.search(r'<p>(.*?)</p>',li,re.S)
        cat=re.findall(r'<span class="taikaicate[^"]*">(.*?)</span>',li)
        rc=re.findall(r'<img src="([^"]+)"',li)
        name=re.sub(r'<[^>]+>','',clean(p.group(1))) if p else ''
        out.append(dict(id=a.group(2) if a else None,url="https://www.jaaf.or.jp"+a.group(1) if a else None,date=clean(re.sub(r'<[^>]+>','',d.group(1))) if d else '',name=name,cat=cat,icons=rc))
    print(m,len(out))
for o in out:
    if o['id']:
        h=fetch(o['url'],S+"/raw/misc/jaaf",key="d"+o['id'])
json.dump(out,open(S+"/raw/misc/jaaf/list.json","w"),ensure_ascii=False,indent=1)
for o in out: print(o['date'],'|',o['name'].replace('\n',' / ')[:80],'|',o['cat'],o['icons'])
