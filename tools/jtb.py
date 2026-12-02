import os
import sys, re, html, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetchlib import *
def clean(s): return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',s))).strip()
out={}
page=1
while True:
    url=f"https://jtbsports.jp/list.php?genre%5B%5D=1&genre%5B%5D=6&accepting=0&orderby=3&pageno={page}"
    h=fetch(url,S+"/raw/misc/jtb",key=f"l_p{page}")
    m=re.search(r'ヒット件数：\s*(\d+)\s*件\(表示(\d+)－(\d+)\)',re.sub(r'<[^>]+>',' ',h))
    tot,upto=(int(m.group(1)),int(m.group(3))) if m else (0,0)
    ul=re.search(r'<ul class="c-eventlist">(.*)</ul>\s*</div>',h,re.S)
    n=0
    for li in re.split(r'<li>\s*<a href="/detail/',h)[1:]:
        i=re.match(r'(\w+)">(.*?)</a>',li,re.S)
        d=re.search(r'<div class="c-eventlist__contents__date">(.*?)</div>',li,re.S)
        ty=re.findall(r'<span class="name">(.*?)</span>',li.split('c-eventlist__image')[0])
        if not i: continue
        out[i.group(1)]=dict(id=i.group(1),name=clean(i.group(2)),info=clean(d.group(1)) if d else '',types=ty,url="https://jtbsports.jp/detail/"+i.group(1))
        n+=1
    print(page,tot,upto,n,len(out))
    if upto>=tot or n==0: break
    page+=1
for k,v in out.items():
    if '2027年' in v['info']:
        try: fetch(v['url'],S+"/raw/misc/jtb",key="d_"+k)
        except Exception as e: print("ERR",k,e)
json.dump(list(out.values()),open(S+"/raw/misc/jtb/list.json","w"),ensure_ascii=False,indent=1)
for v in out.values(): print(v['info'][:70],'|',v['name'][:50],'|',v['types'])
