import os
import sys, re, json, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetchlib import *
base="https://runnet.jp/entry/runtes/user/pc/RaceSearchZZSDetailAction.do"
q="command=search&eventDateYearFrom=2027&eventDateMonthFrom=1&eventDateDayFrom=1&eventDateYearTo=2027&eventDateMonthTo=12&eventDateDayTo=31&pageRowNum=60"
def clean(s): return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',s))).strip()
out={}
total=None; page=1
while True:
    h=fetch(base+"?"+q+f"&pageIndex={page}", S+"/raw/runnet/list", key=f"y27_{page:03d}")
    m=re.search(r'該当大会 <span>(\d+)</span>',h); total=int(m.group(1)) if m else total
    its=re.split(r'<li class="item">',h)[1:]
    n=0
    for it in its:
        t=re.search(r'<div class="item-title">(.*?)</div>\s*<div class="item-body">',it,re.S)
        a=re.search(r'competitionDetailAction\.do\?raceId=(\d+)[^"]*">([^<]+)</a>',it)
        if not a:
            # maybe moshicom or external link item
            a2=re.search(r'<div class="item-title">.*?<a href="([^"]+)"[^>]*>([^<]+)</a>',it,re.S)
            if a2: 
                rid="X:"+a2.group(1); name=clean(a2.group(2)); url=a2.group(1)
            else: continue
        else:
            rid=a.group(1); name=clean(a.group(2)); url=f"https://runnet.jp/entry/runtes/user/pc/competitionDetailAction.do?raceId={rid}&div=1"
        d=re.search(r'<p class="date">(.*?)</p>',it,re.S)
        pl=re.search(r'<p class="place">(.*?)</p>',it,re.S)
        ev=re.search(r'<th><span>種目</span></th>\s*<td>(.*?)</td>',it,re.S)
        en=re.search(r'<p class="entrylimit">(.*?)</p>',it,re.S)
        desc=re.search(r'<p class="tourDetail">(.*?)</p>',it,re.S)
        icons=re.findall(r'<span class="(title_[a-z_0-9]+)"',it)
        labels=[clean(x) for x in re.findall(r'<span class="label-[a-z]+">(.*?)</span>',it,re.S)]
        st=re.search(r'class="balentry"',it); stt=re.search(r'alt="([^"]*)" class="balentry"',it)
        alts=re.findall(r'<img src="/common/img/icon_serv\d+\.(?:gif|png)" alt="([^"]*)"',it)
        servs=re.findall(r'icon_serv(\d+)\.',it)
        out[rid]=dict(id=rid,name=name,url=url,date=clean(d.group(1)) if d else '',place=clean(pl.group(1)) if pl else '',
            events=[x.strip() for x in clean(ev.group(1)).split(' , ')] if ev else [], entry=clean(en.group(1)) if en else '',
            desc=clean(desc.group(1)) if desc else '', icons=icons, labels=labels, status=stt.group(1) if stt else '', servs=servs)
        n+=1
    print(page,len(its),n,len(out),total,flush=True)
    if page*60>=total or n==0: break
    page+=1
json.dump(list(out.values()),open(S+"/raw/runnet/list.json","w"),ensure_ascii=False,indent=1)
from collections import Counter
print(Counter(tuple(v['icons']) for v in out.values()).most_common(20))
print(Counter(v['status'] for v in out.values()))
print(Counter(v['date'][:7] for v in out.values()).most_common(15))
