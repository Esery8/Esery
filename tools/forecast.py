import os
# Projects 2026 editions that have no announced 2027 date onto the equivalent 2027 day.
import sys, json, re, datetime as dt, calendar
from collections import Counter, defaultdict
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import load, build
from load import S, R, span, find_pref, one, PREF_EN, PREF_REGION
from build import nfkc, norm, sim, display_name, classify, triage
HOL={(4,29):(4,29),(5,3):(5,3),(5,4):(5,4),(5,5):(5,5),(5,6):(5,5),(7,20):(7,19),(8,11):(8,11),(9,21):(9,20),(9,22):(9,23),(9,23):(9,23),(10,12):(10,11),(11,3):(11,3),(11,23):(11,23)}
ORD=['1st','2nd','3rd','4th','5th']; WD=['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']; MN=calendar.month_name
def project(d):
    """returns (date in 2027, human rule)."""
    if (d.month,d.day) in HOL and (d.weekday()<5 or (d.month,d.day) in ((5,3),(5,4),(5,5),(11,3),(11,23),(4,29),(8,11))):
        m,x=HOL[(d.month,d.day)]; return dt.date(2027,m,x),"same public holiday"
    if d.month==12 and d.day>=28: return dt.date(2027,12,d.day),"same calendar date"
    n=(d.day-1)//7; c=calendar.Calendar().monthdatescalendar(2027,d.month)
    days=[x for w in c for x in w if x.month==d.month and x.weekday()==d.weekday()]
    t=days[n] if n<len(days) else days[-1]
    return t,f"{ORD[min(n,len(days)-1)]} {WD[d.weekday()]} of {MN[d.month]}"
def base_name(n):
    s=display_name(n)
    s=re.sub(r'第\s*\d+\s*回\s*(?:記念)?|\b\d+(?:st|nd|rd|th)\b|20(?:26|25)\s*年?度?|令和\s*[78]\s*年度?|R[78]\b','',s)
    s=re.sub(r'【\s*】|\(\s*\)|（\s*）','',s)
    return re.sub(r'\s+',' ',s).strip(' -・･/|｜~〜')
def candidates():
    out=[]
    for x in json.load(open(S+"/raw/runnet/list26.json")):
        a,b=span(x['date'])
        if not a or a.year!=2026: continue
        place=x['place']; pref=find_pref(place); m=re.search(r'[（(]([^）)]*)[）)]',place); city=m.group(1) if m else ""
        icon=(x['icons'] or ['title_run'])[-1]
        flags=[]
        for l in x['labels']:
            if '全日本マラソン' in l: flags.append('全日本マラソンランキング対象')
        if '陸連公認' in x['name']: flags.append('JAAF-certified course')
        out.append(R(src="runnet",sid=x['id'],url=f"https://runnet.jp/entry/runtes/user/pc/competitionDetailAction.do?raceId={x['id']}&div=1",name=one(x['name']),start=a,end=b or a,
            pref=pref,city='' if '…' in city or find_pref(city) else city,events=x['events'],desc=x['desc'],
            sport={'title_run':'run','title_other':'other','title_walk':'walk','title_triathlon':'triathlon','title_bike':'bike'}.get(icon,'run'),flags=flags,extra={'place':place}))
    # JAAF events whose 2027 date is still 調整中
    j26=json.load(open(S+"/raw/misc/jaaf/list26.json")); j27=json.load(open(S+"/raw/misc/jaaf/list.json"))
    for t in j27:
        if '調整中' not in t['date']: continue
        nm=t['name'].split('\n')[0].strip()
        if not re.search(build.JAAF_KEEP,nm): continue
        best=max(j26,key=lambda o: sim(norm(o['name'].split('\n')[0]),norm(nm)))
        if sim(norm(best['name'].split('\n')[0]),norm(nm))<0.86: continue
        mm=re.match(r'\s*(\d{4})[年/](\d{1,2})[月/](\d{1,2})',best['date'])
        if not mm: continue
        a=dt.date(int(mm.group(1)),int(mm.group(2)),int(mm.group(3)))
        if a.year!=2026: continue
        out.append(R(src="jaaf",sid=t['id'],url=t['url'],name=nm,start=a,end=a,flags=['JAAF calendar · 2027 date 調整中'],extra={'name27':nm,'jaaf_venue':''}))
    return out
JAAF_PREF={'北海道マラソン':'北海道','東京レガシーハーフ':'東京都','全日本大学女子駅伝':'宮城県','全日本大学駅伝':'愛知県','神戸マラソン':'兵庫県','10000m':'','防府読売':'山口県','福岡国際':'福岡県','全国中学駅伝':'滋賀県','富士山女子駅伝':'静岡県','全国高等学校駅伝':'京都府','ディスタンスチャレンジin大阪':'大阪府'}
def build_forecast(confirmed):
    cand=candidates(); keep=[]; val=Counter(); misses=[]
    conf=[(norm(e['name']),e) for e in confirmed if e['kind']=='race']
    for l_e in confirmed:
        pass
    for r in cand:
        a26,b26=r['start'],r['end']
        p,rule=project(a26)
        if r['src']=='jaaf':
            for k,v in JAAF_PREF.items():
                if k in r['name']: r['pref']=v
        r['extra'].update(prev=a26,rule=rule,dur=(b26-a26).days)
        r['start']=p; r['end']=p+dt.timedelta(days=(b26-a26).days)
        k,why=triage(r)
        if k!='race': continue
        n=norm(r['name']); r['_n']=n
        # already announced for 2027?
        hit=None
        for cn,e in conf:
            if e['pref'] and r['pref'] and e['pref']!=r['pref'] and r['pref'] not in e.get('prefs',[]): continue
            s=sim(cn,n)
            if s>=0.9 or any(sim(norm(l['name']),n)>=0.9 for l in e['links']):
                hit=e; break
        if hit:
            hs=dt.date.fromisoformat(hit['start']) if isinstance(hit['start'],str) else hit['start']
            he=dt.date.fromisoformat(hit['end']) if isinstance(hit['end'],str) else hit['end']
            if abs((hs-p).days)<=45:
                ok=(hs<=p<=he) or hs==p
                val['exact' if ok else 'off']+=1
                if not ok: misses.append((r['name'],str(a26),str(p),str(hs)))
                continue
        if p<dt.date(2027,4,1): continue
        keep.append(r)
    out=[]
    for g in build.merge_groups(keep):
        g.sort(key=lambda r:(0 if r['src']=='jaaf' else 1,len(r['name'])))
        p=g[0]; rn=next((r for r in g if r['src']=='runnet'),p)
        cats=[classify(r) for r in g]
        c=next((c for c in cats if c[2] or c[3]),cats[0])
        cat,tag=c[0],c[1]
        if any(x[0]=='trail' for x in cats): cat,tag='trail','TRAIL'
        elite=all(r['src']=='jaaf' for r in g) and bool(re.search(r'駅伝|選手権|実業団|国際女子|MGC|10000m|ディスタンス',p['name']))
        pref=next((r['pref'] for r in g if r['pref']),'')
        nm=min((base_name(r['name']) for r in g if r['src']==p['src']),key=len)
        out.append(dict(kind='forecast',name=nm,start=p['start'],end=p['end'],feed='forecast',cat='elite' if elite else cat,tag=tag,km=sorted({k for x in cats for k in x[2]},reverse=True)[:8],hours=[],
            pref=pref,prefs=[pref] if pref else [],pref_en=PREF_EN.get(pref,''),region=PREF_REGION.get(pref,''),city=next((r['city'] for r in g if r['city']),''),venue='',address='',
            events=next((r['events'] for r in g if r['events']),[]),start_time='',fee='',capacity='',organizer='',entry_from=None,entry_to=None,entry_status='',official='',
            desc=next((r['desc'] for r in g if r['desc']),''),flags=list(dict.fromkeys(f for r in g for f in r['flags'])),
            links=[{'src':r['src'],'label':('RUNNET · 2026 edition' if r['src']=='runnet' else 'JAAF'),'url':r['url'],'name':one(r['name'])} for r in g][:3],
            sources=list(dict.fromkeys(r['src'] for r in g)),limits=[],subtitle=[],tentative=True,prev_field='',en_name='',multi=(p['end']-p['start']).days+1,
            prev=p['extra']['prev'],rule=p['extra']['rule']))
    out.sort(key=lambda e:(e['start'],e['name']))
    return out,val,misses
if __name__=="__main__":
    conf=json.load(open(S+"/events_all.json"))
    out,val,misses=build_forecast(conf)
    print(len(out),val)
    for m in misses[:30]: print('MISS',m)
    print(sorted(Counter(e['start'].month for e in out).items())); print(Counter(e['cat'] for e in out))
    import random; random.seed(2); xs=list(out); random.shuffle(xs)
    for e in xs[:30]: print(' ',e['prev'],'->',e['start'],e['rule'],'|',e['tag'],e['name'][:40],'|',e['pref_en'])
