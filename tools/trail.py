import os
import sys, re, html, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetchlib import *
def clean(s): return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',s))).strip()
h=open(S+"/raw/misc/trail/taikai.html",encoding='utf-8').read()
# domestic section only: cut at overseas heading if present
parts=re.split(r'<h2 id="race-(\d{4})-(\d{2})">',h)
out=[]
for k in range(1,len(parts),3):
    y,mo,body=parts[k],parts[k+1],parts[k+2]
    body=body.split('<h2 ')[0]
    for tr in re.findall(r'<tr>(.*?)</tr>',body,re.S):
        tds=re.findall(r'<td[^>]*>(.*?)</td>',tr,re.S)
        if len(tds)<2: continue
        dt=clean(tds[0]); nm=re.search(r'<strong>(.*?)</strong>',tds[1],re.S)
        rest=clean(tds[1])
        pref=re.search(r'</strong>\s*[\(（]([^)）]*)[\)）]',tds[1])
        dist=re.search(r'【(.*)】',rest)
        link=re.search(r'<a href="([^"]+)"[^>]*>詳細',tds[1])
        out.append(dict(y=int(y),m=int(mo),date=dt,name=clean(nm.group(1)) if nm else rest,pref=pref.group(1) if pref else '',dist=dist.group(1) if dist else '',detail=link.group(1) if link else '',raw=rest))
print(len(out))
from collections import Counter
print(sorted(Counter((o['y'],o['m']) for o in out).items()))
o27=[o for o in out if o['y']==2027]
print(len(o27))
for o in o27[:5]+o27[-12:]: print(o['date'],'|',o['name'],'|',o['pref'],'|',o['dist'],'|',o['detail'][-50:])
json.dump(out,open(S+"/raw/misc/trail/list.json","w"),ensure_ascii=False,indent=1)
# odd dates
for o in o27:
    if not re.match(r'^\d+月\d+日\([^)]+\)( \d+月\d+日\([^)]+\))?$',o['date']): print('ODD',repr(o['date']),o['name'])
