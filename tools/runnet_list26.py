import os
import sys, re, json, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetchlib import *
base="https://runnet.jp/entry/runtes/user/pc/RaceSearchZZSDetailAction.do"
def clean(s): return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',s))).strip()
out={}
# month windows keep result sets small and stable
import calendar
for mo in range(4,13):
    last=calendar.monthrange(2026,mo)[1]
    q=f"command=search&eventDateYearFrom=2026&eventDateMonthFrom={mo}&eventDateDayFrom=1&eventDateYearTo=2026&eventDateMonthTo={mo}&eventDateDayTo={last}&pageRowNum=60"
    page=1
    while True:
        h=fetch(base+"?"+q+f"&pageIndex={page}", S+"/raw/runnet/list26", key=f"m{mo:02d}_{page:03d}", delay=0.15)
        m=re.search(r'該当大会 <span>(\d+)</span>',h); total=int(m.group(1)) if m else 0
        n=0
        for it in re.split(r'<li class="item">',h)[1:]:
            a=re.search(r'competitionDetailAction\.do\?raceId=(\d+)[^"]*">([^<]+)</a>',it)
            if not a:
                if 'moshicomDetailAction' in it: n+=1
                continue
            rid=a.group(1)
            d=re.search(r'<p class="date">(.*?)</p>',it,re.S); pl=re.search(r'<p class="place">(.*?)</p>',it,re.S)
            ev=re.search(r'<th><span>種目</span></th>\s*<td>(.*?)</td>',it,re.S); desc=re.search(r'<p class="tourDetail">(.*?)</p>',it,re.S)
            icons=re.findall(r'<span class="(title_[a-z_0-9]+)"',it)
            labels=[clean(x) for x in re.findall(r'<span class="label-[a-z]+">(.*?)</span>',it,re.S)]
            out[rid]=dict(id=rid,name=clean(a.group(2)),date=clean(d.group(1)) if d else '',place=clean(pl.group(1)) if pl else '',
                events=[x.strip() for x in clean(ev.group(1)).split(' , ')] if ev else [],desc=clean(desc.group(1)) if desc else '',icons=icons,labels=labels)
            n+=1
        if page==1 or page*60>=total: print(mo,page,total,len(out),flush=True)
        if page*60>=total or n==0: break
        page+=1
json.dump(list(out.values()),open(S+"/raw/runnet/list26.json","w"),ensure_ascii=False,indent=1)
print("done",len(out))
