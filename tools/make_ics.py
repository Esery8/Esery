import os
# events.json -> RFC 5545 feeds (hero, per category, per region, forecast, training)
import sys, json, re, datetime as dt, os, csv
from collections import Counter, OrderedDict
S=(os.environ.get("JR27_WORK") or os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","work"))
OUT=S+"/out"
STAMP="20261202T060000Z"; CHECKED="2 Dec 2026"; TODAY=dt.date(2026,12,2)
FEEDS=OrderedDict([
 ('marathon',dict(label='Marathon',jp='フルマラソン',blurb='Every race with a full 42.195 km',color='#D4483B')),
 ('half',    dict(label='Half Marathon',jp='ハーフマラソン',blurb='Races topping out at 21.0975 km',color='#E8833A')),
 ('road',    dict(label='10K, 5K & Fun Runs',jp='10km・5km・ファンラン',blurb='Shorter road races, 30 km and charity runs',color='#D9A520')),
 ('ultra',   dict(label='Ultramarathon',jp='ウルトラマラソン',blurb='50 km and beyond, plus timed road ultras',color='#7A5AC8')),
 ('trail',   dict(label='Trail & Mountain',jp='トレイル・山岳',blurb='Trail, sky, vertical and rogaining',color='#3E9B5C')),
 ('ekiden',  dict(label='Ekiden & Relay',jp='駅伝・リレーマラソン',blurb='Open ekiden and relay marathons',color='#2F8FB3')),
 ('track',   dict(label='Track, XC & Time Trials',jp='記録会・クロスカントリー',blurb='Distance meets, cross country, time trials',color='#4A6FD0')),
 ('elite',   dict(label='Elite & Championships',jp='エリート・選手権',blurb='Hakone, national ekiden, MGC and JAAF road',color='#B8456F')),
])
REGIONS=OrderedDict([('Hokkaido & Tohoku','region-hokkaido-tohoku'),('Kanto','region-kanto'),('Chubu','region-chubu'),('Kansai','region-kansai'),('Chugoku & Shikoku','region-chugoku-shikoku'),('Kyushu & Okinawa','region-kyushu-okinawa')])
SRC_ROLE={'runnet':'Entry (RUNNET)','sportsentry':'Entry (Sports Entry)','moshicom':'Entry (e-moshicom)','ltike':'Entry (LAWSON DO! SPORTS)','jtb':'Entry (JTB Sports Station)',
          'trailrunner':'Guide (TrailRunner.jp)','jaaf':'JAAF','rundida':'Guide (RunDida)','aims':'AIMS','official':'Official'}
SRC_NAME={'runnet':'RUNNET','sportsentry':'Sports Entry','moshicom':'e-moshicom','ltike':'LAWSON DO! SPORTS','jtb':'JTB Sports Station','trailrunner':'TrailRunner.jp','jaaf':'JAAF','rundida':'RunDida','aims':'AIMS','official':'Organiser'}
WD=['Mon','Tue','Wed','Thu','Fri','Sat','Sun']; MO=['','Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
def d(x): return dt.date.fromisoformat(x) if isinstance(x,str) else x
def fdate(a,year=True): return f"{WD[a.weekday()]} {a.day} {MO[a.month]}"+(f" {a.year}" if year else "")
def frange(a,b):
    if a==b: return fdate(a)
    if a.year==b.year and a.month==b.month: return f"{WD[a.weekday()]} {a.day} – {WD[b.weekday()]} {b.day} {MO[b.month]} {b.year}"
    return f"{fdate(a,a.year!=b.year)} – {fdate(b)}"
def short(a): return f"{a.day} {MO[a.month]} {a.year}"
def cut(s,n):
    s=re.sub(r'\s+',' ',s or '').strip()
    return s if len(s)<=n else s[:n-1].rstrip(' 、,・/（(')+'…'
def kmfmt(kms):
    out=[]
    for k in sorted(kms,reverse=True):
        std=42.195 if abs(k-42.195)<0.3 else 21.0975 if abs(k-21.0975)<0.15 else k
        if any(abs(std-o)<0.26 for o in out): continue
        out.append(std)
    f=lambda v: '42.195' if v==42.195 else '21.0975' if v==21.0975 else (str(int(v)) if abs(v-round(v))<0.05 else f"{v:.1f}")
    return " · ".join(f(v)+" km" for v in out[:6])
def clean_events(evs):
    out=[]
    for e in evs:
        e=re.sub(r'\s*[（(]公認コース[)）]','',e); e=re.sub(r'^【\d{1,2}/\d{1,2}】\s*','',e); e=re.sub(r'\s+',' ',e).strip()
        if e and e not in out and e not in('その他',): out.append(e)
    return out
def start_times(s):
    if not s: return ''
    pairs=re.findall(r'(\d{1,2}:\d{2})\s*[（(]([^）)]*(?:[（(][^）)]*[）)][^）)]*)*)[）)]',s)
    if s.startswith('受付開始'): return 'check-in from '+s.replace('受付開始','').strip()
    if not pairs: return cut(s,60)
    times=list(dict.fromkeys(t for t,_ in pairs))
    if len(times)==1: return times[0].zfill(5)
    seen=[];out=[]
    for t,n in pairs:
        n=re.sub(r'^【\d{1,2}/\d{1,2}】\s*','',n).strip()
        if (t,n) in seen: continue
        seen.append((t,n)); out.append(f"{t.zfill(5)} {cut(n,22)}")
    return " · ".join(out[:5])+(" …" if len(out)>5 else "")
def entry_line(e):
    a,b=e.get('entry_from'),e.get('entry_to'); st=e.get('entry_status','')
    if not a and not b and not st: return ''
    a=d(a) if a else None; b=d(b) if b else None
    if b and b<TODAY: st='closed'
    elif a and a>TODAY: st='opens '+short(a)
    elif st=='upcoming': st='opening soon'
    win=(f"{short(a)} – {short(b)}" if a and b else f"from {short(a)}" if a else f"until {short(b)}" if b else '')
    if a and b and a.year==b.year: win=f"{a.day} {MO[a.month]} – {short(b)}"
    return (win+(" · " if win and st else "")+st).strip()
def place_line(e):
    if e.get('sites'): return f"Nationwide · {len(e['sites'])} host sites"
    jp=(e['pref']+(e.get('city') or '')) if e['pref'] else ''
    if len(e.get('prefs',[]))>1: jp="・".join(e['prefs'])
    return " · ".join(x for x in [e.get('pref_en') or '',jp] if x)
def location(e):
    if e.get('sites'): return e['venue']
    v=cut(e.get('venue') or '',60); area=(e['pref']+(e.get('city') or '')) if e['pref'] else ''
    if e.get('address') and e['pref'] and e['address'].startswith(e['pref']) and len(e['address'])<70 and not v: return e['address']
    if v and area and (e['pref'] in v): return v
    return ", ".join(x for x in [v,area] if x) or 'Japan'
def summary(e):
    tag=e['tag'] if e['kind']!='practice' else 'TRAINING'
    pre="≈ " if e['kind']=='forecast' else ""
    return f"{pre}{tag} · {cut(e['name'],70)}"+(f" · {e['pref_en']}" if e.get('pref_en') else "")
def describe(e,level='full'):
    a,b=d(e['start']),d(e['end']); L=[]
    kind=e['kind']
    if kind=='forecast':
        f=FEEDS.get(e['cat'],FEEDS['road'])
        L.append(f"FORECAST · {f['label']} · 2027 date not announced yet")
        L.append(f"{frange(a,b)} (expected) · {place_line(e)}".rstrip(' ·'))
        L.append("")
        p=d(e['prev'])
        L.append(f"Projection: {e['rule']}")
        L.append(f"Last held: {fdate(p)}")
        km=kmfmt(e['km'])
        if km: L.append(f"Distances in 2026: {km}")
        evs=clean_events(e['events'])
        if evs and not km: L.append("Events in 2026: "+cut(" · ".join(evs[:6]),90))
        if e['flags']: L.append("Notes: "+" · ".join(e['flags']))
        if e['desc'] and level=='full': L.append("About: "+cut(e['desc'],64))
        L.append("")
        for l in e['links'][:2]: L.append(f"{'2026 page (RUNNET)' if l['src']=='runnet' else 'JAAF'}: {l['url']}")
        L.append("")
        L.append(f"Unconfirmed: projected on {CHECKED}. Check the organiser before booking.")
        return "\n".join(L)
    f=FEEDS[e['feed']] if kind=='race' else dict(label='Training session',jp='練習会・講習会')
    L.append(f"{f['label'].upper()} · {f['jp']}")
    L.append(f"{frange(a,b)} · {place_line(e)}".rstrip(' ·'))
    L.append("")
    km=kmfmt(e['km']) if kind=='race' else ''
    if km: L.append("Distances: "+km)
    elif e['hours']: L.append("Format: "+" · ".join(f"{h} h" for h in e['hours']))
    evs=clean_events(e['events'])
    if evs and level=='full': L.append("Events: "+cut(" · ".join(evs[:10]),170))
    st=start_times(e.get('start_time',''))
    if st: L.append("Start: "+st)
    if e.get('race_day') and d(e['race_day'])!=a: L.append("Main race day: "+fdate(d(e['race_day'])))
    if e.get('venue') and not e.get('sites'): L.append("Venue: "+cut(e['venue'],70))
    en=entry_line(e)
    if en: L.append("Entry: "+en)
    if level=='full':
        if e.get('fee'): L.append("Fee: "+cut(e['fee'],150))
        if e.get('capacity'): L.append("Capacity: "+cut(e['capacity'],110))
        if e.get('limits'): L.append("Time limits: "+cut(" · ".join(e['limits'][:5]),150))
        if e.get('organizer'): L.append("Organiser: "+cut(e['organizer'],70))
        if e.get('prev_field'): L.append("Last edition: "+cut(e['prev_field'],50))
        for sub in e.get('subtitle',[])[:3]:
            sub=sub.strip('～~ ')
            L.append(("Doubles as: " if sub.startswith('兼') else "Series: ")+cut(re.sub(r'^兼\s*','',sub),90))
    notes=list(e['flags'])
    if e.get('tentative'): notes.append('Date listed as 予定 (provisional) by JAAF')
    if e.get('en_name'): L.append("English name: "+e['en_name'])
    if notes: L.append("Notes: "+" · ".join(notes))
    if e.get('sites'):
        byp=OrderedDict()
        for s in e['sites']: byp.setdefault(s['pref_en'] or 'Other',[]).append(re.sub(r'^(?:北海道|東京|大阪|京都|.{2,3}?[県])','',s['site']) or s['site'])
        L.append("Host sites: "+" · ".join(f"{p} ({', '.join(v)})" for p,v in byp.items()))
    if e.get('desc') and level=='full': L.append("About: "+cut(e['desc'],120))
    L.append("")
    if e.get('official'): L.append("Official: "+e['official'])
    seen=set(); per=Counter(l['src'] for l in e['links'])
    for l in e['links'][: (5 if level=='full' else 1)]:
        if l['url'] in seen or l['url']==e.get('official'): continue
        seen.add(l['url']); role=SRC_ROLE.get(l['src'],l['label'])
        if per[l['src']]>1 and level=='full':
            m=re.search(r'【([^】]+)】',l['name']); var=cut(m.group(1),18) if m else cut(l['name'].replace(e['name'],'').strip(' -・･/|｜~〜'),18)
            if var: role=role[:-1]+f" · {var})" if role.endswith(')') else f"{role} · {var}"
        L.append(f"{role}: {l['url']}")
    if level=='full':
        L.append("")
        L.append("Sources: "+" · ".join(SRC_NAME.get(s,s) for s in e['sources'])+f" · checked {CHECKED}")
    while L and L[-1]=="": L.pop()
    return "\n".join(L)
def esc(t): return t.replace('\\','\\\\').replace(';','\\;').replace(',','\\,').replace('\r','').replace('\n','\\n')
def plain(t): return re.sub(r'\s*[,;]\s*',' · ',t).replace('\\','')   # calendar-level text: no characters that need escaping
def fold(line):
    b=line.encode('utf-8')
    if len(b)<=75: return [line]
    out=[];cur=b'';limit=75
    for ch in line:
        cb=ch.encode('utf-8')
        if len(cur)+len(cb)>limit:
            out.append(cur.decode('utf-8')); cur=b' '+cb; limit=75
        else: cur+=cb
    if cur: out.append(cur.decode('utf-8'))
    return out
def vevent(e,level):
    a,b=d(e['start']),d(e['end'])
    f=FEEDS.get(e['feed']) or FEEDS.get(e.get('cat')) or {}
    cats=[x for x in [(f.get('label') if e['kind']=='race' else 'Forecast' if e['kind']=='forecast' else 'Training'),e.get('region'),e.get('pref_en')] if x]
    url=e.get('official') or (e['links'][0]['url'] if e['links'] else '')
    L=["BEGIN:VEVENT",f"UID:jr27-{e['id']}@japan-running-2027",f"DTSTAMP:{STAMP}",f"DTSTART;VALUE=DATE:{a:%Y%m%d}",f"DTEND;VALUE=DATE:{b+dt.timedelta(days=1):%Y%m%d}",
       "SUMMARY:"+esc(summary(e)),"LOCATION:"+esc(location(e)),"DESCRIPTION:"+esc(describe(e,level))]
    if url and re.match(r'https?://[^\s]+$',url): L.append("URL:"+url)
    L+=["CATEGORIES:"+",".join(esc(c) for c in cats),"STATUS:"+("TENTATIVE" if e['kind']=='forecast' or e.get('tentative') else "CONFIRMED"),"TRANSP:TRANSPARENT","SEQUENCE:0",
        f"LAST-MODIFIED:{STAMP}","X-MICROSOFT-CDO-ALLDAYEVENT:TRUE","X-MICROSOFT-CDO-BUSYSTATUS:FREE","END:VEVENT"]
    return L
def write_feed(path,name,desc,events,level='full',color='#D4483B'):
    L=["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//Japan Running 2027//Race Calendar 1.0//EN","CALSCALE:GREGORIAN","METHOD:PUBLISH",
       "X-WR-CALNAME:"+plain(name),"NAME:"+plain(name),"X-WR-CALDESC:"+plain(desc),"DESCRIPTION:"+plain(desc),"X-WR-TIMEZONE:Asia/Tokyo",
       "REFRESH-INTERVAL;VALUE=DURATION:P1D","X-PUBLISHED-TTL:P1D",f"COLOR:{color}",f"X-APPLE-CALENDAR-COLOR:{color}"]
    for e in events: L+=vevent(e,level)
    L.append("END:VCALENDAR")
    out=[]
    for l in L: out+=fold(l)
    data=("\r\n".join(out)+"\r\n").encode('utf-8')
    os.makedirs(os.path.dirname(path),exist_ok=True)
    open(path,'wb').write(data)
    return len(data)
def main():
    J=json.load(open(S+"/events.json")); E=J['events']
    R=[e for e in E if e['kind']=='race']; F=[e for e in E if e['kind']=='forecast']; P=[e for e in E if e['kind']=='practice']
    rep=[]
    base="Running events in Japan during 2027 compiled from RUNNET · Sports Entry · e-moshicom · LAWSON DO! SPORTS · TrailRunner.jp · JAAF · AIMS. Checked "+CHECKED+"."
    n=write_feed(OUT+"/japan-running-2027.ics","Japan Running 2027","Every confirmed race. "+base,R,'compact','#D4483B'); rep.append(('japan-running-2027.ics',len(R),n))
    n=write_feed(OUT+"/feeds/all-detailed.ics","Japan Running 2027 · Detailed","Every confirmed race with full detail. "+base,R,'full','#D4483B'); rep.append(('feeds/all-detailed.ics',len(R),n))
    for k,f in FEEDS.items():
        ev=[e for e in R if e['feed']==k]
        n=write_feed(OUT+f"/feeds/{k}.ics",f"JR27 · {f['label']}",f"{f['blurb']}. "+base,ev,'full',f['color']); rep.append((f'feeds/{k}.ics',len(ev),n))
    for r,fn in REGIONS.items():
        ev=[e for e in R if e['region']==r or (not e['region'] and False)]
        n=write_feed(OUT+f"/feeds/{fn}.ics",f"JR27 · {r}",f"All confirmed races in {r}. "+base,ev,'full','#4A6FD0'); rep.append((f'feeds/{fn}.ics',len(ev),n))
    n=write_feed(OUT+"/feeds/forecast.ics","JR27 · Forecast (unconfirmed)","Races with no announced 2027 date yet, placed on the day their 2026 pattern predicts. Tentative by design.",F,'full','#8A8F98'); rep.append(('feeds/forecast.ics',len(F),n))
    n=write_feed(OUT+"/feeds/training.ics","JR27 · Training sessions","Group practice runs, course previews and clinics listed on e-moshicom and Sports Entry. "+base,P,'compact','#6B7A8F'); rep.append(('feeds/training.ics',len(P),n))
    # data exports
    json.dump(J,open(OUT+"/data/events.json","w"),ensure_ascii=False,separators=(',',':'))
    with open(OUT+"/data/events.csv","w",newline='',encoding='utf-8-sig') as fh:
        w=csv.writer(fh); w.writerow(['id','kind','category','tag','name','start','end','prefecture','prefecture_en','region','city','venue','distances_km','events','start_time','entry_from','entry_to','entry_status','fee','capacity','organizer','official_url','listing_urls','sources','notes'])
        for e in E:
            w.writerow([e['id'],e['kind'],e['feed'] if e['kind']=='race' else e.get('cat',''),e['tag'],e['name'],e['start'],e['end'],e['pref'],e.get('pref_en',''),e.get('region',''),e.get('city',''),e.get('venue',''),
                ";".join(str(k) for k in e['km'])," / ".join(clean_events(e['events'])),e.get('start_time',''),e.get('entry_from') or '',e.get('entry_to') or '',e.get('entry_status',''),e.get('fee',''),e.get('capacity',''),e.get('organizer',''),e.get('official',''),
                " ".join(l['url'] for l in e['links'])," / ".join(e['sources'])," / ".join(e['flags'])])
    for r in rep: print(f"{r[0]:42s} {r[1]:5d} events {r[2]/1024:8.1f} KB")
    json.dump([dict(file=a,events=b,bytes=c) for a,b,c in rep],open(S+"/feeds_report.json","w"))
if __name__=="__main__": main()
