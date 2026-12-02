import os
# Loads every scraped source into one common record shape.
import json, re, html, os, unicodedata, datetime as dt, hashlib, glob
S=(os.environ.get("JR27_WORK") or os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","work"))
PREFS=[("北海道","Hokkaido","Hokkaido & Tohoku"),("青森県","Aomori","Hokkaido & Tohoku"),("岩手県","Iwate","Hokkaido & Tohoku"),("宮城県","Miyagi","Hokkaido & Tohoku"),("秋田県","Akita","Hokkaido & Tohoku"),("山形県","Yamagata","Hokkaido & Tohoku"),("福島県","Fukushima","Hokkaido & Tohoku"),
("茨城県","Ibaraki","Kanto"),("栃木県","Tochigi","Kanto"),("群馬県","Gunma","Kanto"),("埼玉県","Saitama","Kanto"),("千葉県","Chiba","Kanto"),("東京都","Tokyo","Kanto"),("神奈川県","Kanagawa","Kanto"),
("新潟県","Niigata","Chubu"),("富山県","Toyama","Chubu"),("石川県","Ishikawa","Chubu"),("福井県","Fukui","Chubu"),("山梨県","Yamanashi","Chubu"),("長野県","Nagano","Chubu"),("岐阜県","Gifu","Chubu"),("静岡県","Shizuoka","Chubu"),("愛知県","Aichi","Chubu"),
("三重県","Mie","Kansai"),("滋賀県","Shiga","Kansai"),("京都府","Kyoto","Kansai"),("大阪府","Osaka","Kansai"),("兵庫県","Hyogo","Kansai"),("奈良県","Nara","Kansai"),("和歌山県","Wakayama","Kansai"),
("鳥取県","Tottori","Chugoku & Shikoku"),("島根県","Shimane","Chugoku & Shikoku"),("岡山県","Okayama","Chugoku & Shikoku"),("広島県","Hiroshima","Chugoku & Shikoku"),("山口県","Yamaguchi","Chugoku & Shikoku"),("徳島県","Tokushima","Chugoku & Shikoku"),("香川県","Kagawa","Chugoku & Shikoku"),("愛媛県","Ehime","Chugoku & Shikoku"),("高知県","Kochi","Chugoku & Shikoku"),
("福岡県","Fukuoka","Kyushu & Okinawa"),("佐賀県","Saga","Kyushu & Okinawa"),("長崎県","Nagasaki","Kyushu & Okinawa"),("熊本県","Kumamoto","Kyushu & Okinawa"),("大分県","Oita","Kyushu & Okinawa"),("宮崎県","Miyazaki","Kyushu & Okinawa"),("鹿児島県","Kagoshima","Kyushu & Okinawa"),("沖縄県","Okinawa","Kyushu & Okinawa")]
PREF_EN={p:e for p,e,r in PREFS}; PREF_REGION={p:r for p,e,r in PREFS}
EN_PREF={e.lower():p for p,e,r in PREFS}
_full=re.compile("|".join(p for p,_,_ in PREFS))
_short=[(p[:-1] if p!="北海道" else p, p) for p,_,_ in PREFS]
def find_pref(t):
    if not t: return ""
    m=_full.search(t)
    return m.group(0) if m else ""
def find_pref_short(t):
    """Accepts 東京 / 大阪 / 宮崎 style names; returns list of full names in order."""
    out=[]
    if not t: return out
    for part in re.split(r'[･・,、/\s]+',t):
        part=part.strip()
        f=find_pref(part)
        if f: out.append(f); continue
        for s,p in _short:
            if part==s: out.append(p); break
    return out
def clean(s):
    s=re.sub(r'<br\s*/?>','\n',s); s=re.sub(r'<[^>]+>',' ',s); s=html.unescape(s)
    s=re.sub(r'[ \t\r　]+',' ',s); s=re.sub(r' *\n *','\n',s); return re.sub(r'\n+','\n',s).strip()
def text(h):
    b=re.sub(r'<script.*?</script>|<style.*?</style>|<!--.*?-->','',h,flags=re.S)
    t=re.sub(r'<(br|/p|/tr|/li|/div|/h\d|/dd|/dt|/th|/td)[^>]*>','\n',b)
    t=html.unescape(re.sub(r'<[^>]+>','',t)); t=re.sub(r'[ \t\r　]+',' ',t); t=re.sub(r' *\n *','\n',t); return re.sub(r'\n+','\n',t)
def one(s): return re.sub(r'\s+',' ',s or '').strip()
def D(y,m,d):
    try: return dt.date(int(y),int(m),int(d))
    except ValueError: return None
def dates_in(t, default_year=None):
    """All dates found in order. Understands 2027年1月2日, 2027/1/2, and bare 1月2日 (default_year)."""
    out=[]
    for m in re.finditer(r'(?:(\d{4})\s*[年/]\s*)?(\d{1,2})\s*[月/]\s*(\d{1,2})\s*日?',t):
        y=m.group(1) or (out[-1].year if out else default_year)
        if not y: continue
        x=D(y,m.group(2),m.group(3))
        if x: out.append(x)
    return out
def span(t, default_year=None):
    ds=dates_in(t, default_year)
    if not ds: return None,None
    a=ds[0]; b=ds[1] if len(ds)>1 and ds[1]>=a else a
    return a,b
def city_of(addr, pref):
    if not addr or not pref: return ""
    rest=addr.split(pref,1)[1] if pref in addr else addr
    rest=re.sub(r'^[\s(（]+','',rest)
    m=re.match(r'((?:[^\s\d（）()、,]+?郡)?[^\s\d（）()、,]+?[市区町村])',rest)
    return m.group(1) if m else ""
def R(**k):
    base=dict(src="",sid="",url="",name="",start=None,end=None,pref="",city="",venue="",address="",events=[],start_time="",fee="",capacity="",organizer="",entry_from=None,entry_to=None,entry_status="",official="",desc="",kind="race",sport="run",flags=[],extra={})
    base.update(k); return base
def money_range(nums):
    nums=[n for n in nums if n is not None]
    if not nums: return ""
    lo,hi=min(nums),max(nums)
    f=lambda n: "無料" if n==0 else f"¥{n:,}"
    return f(lo) if lo==hi else f"{f(lo)}–{f(hi)}"

def load_runnet():
    L=json.load(open(S+"/raw/runnet/list.json")); P=json.load(open(S+"/raw/runnet/parsed.json")); out=[]
    for x in L:
        if x['id'].startswith('X'): continue
        p=P.get(x['id'],{'kv':{},'events':[],'official':'','feature':''}); kv=p['kv']
        a,b=span(x['date'])
        place=one(kv.get('開催地','').split('\n')[0]) or x['place']
        pref=find_pref(place); m=re.search(r'[（(]([^）)]*)[）)]',place); city=m.group(1) if m else ""
        evs=[one(n) for n,_ in p['events']] or x['events']
        limits=[]
        for n,v in p['events']:
            m=re.search(r'制限時間[：:]\s*([^\n]+)',v)
            if m: limits.append(f"{one(n).replace(' (公認コース)','')} {one(m.group(1))}")
        ef,et=span(kv.get('エントリー期間','') or x['entry'])
        icon=(x['icons'] or ['title_run'])[-1]
        flags=[]
        if any('公認コース' in n for n,_ in p['events']) or '陸連公認' in x['name']: flags.append('JAAF-certified course')
        for l in x['labels']:
            if '全日本マラソン' in l: flags.append('全日本マラソンランキング対象')
            if 'ハーフマラソン' in l: flags.append('ハーフマラソンランキング対象')
        if '06' in x['servs']: flags.append('RUNNET 大会100撰')
        out.append(R(src="runnet",sid=x['id'],url=x['url'],name=one(x['name']),start=a,end=b,pref=pref,city=city,
            venue=one(kv.get('スタート場所','')),address="",events=evs,start_time=one(kv.get('スタート時間','').replace('\n',' / ')),
            fee=one(kv.get('参加料','')),capacity=one(kv.get('定員','')),organizer=one(kv.get('主催','')),entry_from=ef,entry_to=et,
            entry_status={'エントリー可':'open','エントリー不可':'closed','エントリー準備中':'upcoming'}.get(x['status'],''),official=p['official'],
            desc=x['desc'] or p.get('feature',''),sport={'title_run':'run','title_other':'other','title_walk':'walk','title_triathlon':'triathlon','title_bike':'bike'}.get(icon,'run'),
            flags=flags,extra={'place':x['place'],'limits':limits,'finish':one(kv.get('フィニッシュ場所','')),'prev_field':one(kv.get('参加者数',''))}))
    return out

def load_moshi():
    P=json.load(open(S+"/raw/moshi/parsed.json")); out=[]
    for i,d in P.items():
        kv=d['kv']; dd=kv.get('開催日','')
        if not dd: continue
        dd=dd.replace('Googleカレンダーに登録','')
        a,b=span(dd)
        if not a: continue
        tm=re.findall(r'(\d{1,2}:\d{2})',dd)
        st=""
        if tm:
            st=tm[0]+("–"+tm[1] if len(tm)>1 and '受付開始' not in dd else "")
            if '受付開始' in dd: st="受付開始 "+tm[0]
        addr=one(re.sub(r'〒\s*\d{3}-?\d{4}','',kv.get('開催場所','')).replace('大きな地図で見る',''))
        pref=find_pref(addr) or find_pref(kv.get('会場','')) or find_pref(d.get('og',''))
        sp=kv.get('スポーツ',''); m=re.search(r'種目[：:]([^)）]*)',sp); shu=[s.strip() for s in re.split(r'[、,]',m.group(1))] if m else []
        sport={'ランニング':'run','トレイル':'trail','陸上競技':'track','ロゲイニング':'rogaine','トライアスロン':'triathlon','ウォーキング':'walk'}.get(re.sub(r'\(.*','',sp).strip(),'other')
        tickets=[];prices=[]
        for ln in d.get('fee_raw','').split('\n'):
            ln=ln.strip()
            if not ln or ln==':' : continue
            m=re.fullmatch(r'([\d,]+)円',ln)
            if m: prices.append(int(m.group(1).replace(',',''))); continue
            if ln in ('無料','0円'): prices.append(0); continue
            if 'ただいま受付中' in ln or '募集期間外' in ln: continue
            if ln not in tickets: tickets.append(ln)
        kinds=[x.strip() for x in re.split(r'[、,]',kv.get('イベント種別','')) if x.strip() and x.strip()!='-']
        cap=kv.get('申込者/定員','') or kv.get('定員',''); m=re.search(r'/\s*([\d,]+\s*人)',cap.replace('\n',' ')); cap=m.group(1).replace(' ','') if m else ''
        ef,et=span(kv.get('申込受付期間',''))
        out.append(R(src="moshicom",sid=i,url=f"https://moshicom.com/{i}",name=one(d['name']),start=a,end=b,pref=pref,city=city_of(addr,pref),
            venue=one(kv.get('会場','')),address=addr,events=shu,start_time=st,fee=money_range(prices),capacity=cap,organizer=one(d.get('organizer','')),
            entry_from=ef,entry_to=et,entry_status='closed' if d.get('closed') else 'open',official=d.get('official',''),
            desc=one(' / '.join(d.get('og','').split(' / ')[2:]))[:400],sport=sport,
            extra={'kinds':kinds,'tickets':tickets[:14],'scale':kv.get('規模',''),'schedule':d.get('schedule','')}))
    return out

def load_se():
    P=json.load(open(S+"/raw/se/parsed.json")); out=[]
    for i,d in P.items():
        ld=d.get('ld') or {}; kv=d['kv']
        name=one(ld.get('name') or d.get('h1') or re.sub(r'\(.*','',d.get('og_title','')))
        a=b=None
        if ld.get('startDate'):
            a=dt.date.fromisoformat(ld['startDate'][:10]); b=dt.date.fromisoformat((ld.get('endDate') or ld['startDate'])[:10])
            if b<a: b=a
        else: a,b=span(kv.get('開催日',''))
        if not a: continue
        loc=one(kv.get('開催場所','')) or one((ld.get('location') or {}).get('name',''))
        pref=find_pref(loc) or ((ld.get('location') or {}).get('address') or {}).get('addressRegion','')
        if not pref:
            mb=re.match(r'\s*【([^】]{2,8})】',name); ps=find_pref_short(mb.group(1)) if mb else []
            pref=ps[0] if ps else ('兵庫県' if '六甲' in name else '愛知県' if '渥美' in name else '奈良県' if '龍王山' in name else '')
        offers=ld.get('offers') or []
        prices=[]; names=[]
        for o in offers:
            try: prices.append(int(float(o.get('price'))))
            except Exception: pass
            n=one(o.get('name','')); n=re.sub(r'：.*$','',n)
            if n and n not in names: names.append(n)
        ef,et=span(kv.get('申込期間',''))
        stat=''
        if offers: stat='open' if any('InStock' in (o.get('availability') or '') for o in offers) else 'closed'
        org=(ld.get('organizer') or {}).get('name',''); org=one(re.sub(r'〒\s*\d{3}-?\d{4}','',org))
        if find_pref(org) or re.search(r'\d',org.split(' ')[0] if org else ''): org=org.split(' ')[-1]
        raw=open(S+f"/raw/se/detail/{i}.html",encoding='utf-8').read()
        m=re.search(r'<meta name="description" content="[^"]*マラソン大会・ランニング[、,]([^。"]*?)のイベントに参加するなら',raw)
        cats=[c.strip() for c in re.split(r'[、,]',m.group(1)) if c.strip()] if m else []
        flags=[]
        tags=re.findall(r'＃(公認大会|公認コース)',raw)
        if tags: flags.append('JAAF-certified course')
        note=kv.get('開催日','')
        out.append(R(src="sportsentry",sid=i,url=f"https://www.sportsentry.ne.jp/event/t/{i}",name=name,start=a,end=b,pref=pref,city=city_of(loc,pref),
            venue=re.sub(r'^\S+?[都道府県]\s*','',loc) if pref and loc.startswith(pref) else loc,address=loc,events=cats or names[:10],start_time="",
            fee=money_range(prices) or one(kv.get('参加費',''))[:160],capacity=one(kv.get('定員','')),organizer=org,entry_from=ef,entry_to=et,entry_status=stat,
            official=d.get('official') or (ld.get('organizer') or {}).get('url',''),desc=one(re.sub(r'マラソン大会・ランニング、[^。]*?のイベントに参加するなら「スポーツエントリー」$','',one(ld.get('description',''))))[:400],sport='run',flags=flags,
            extra={'tickets':names[:14],'date_note':one(note)}))
    return out

def load_ltike():
    L=json.load(open(S+"/raw/misc/ltike/list.json")); out=[]
    for x in L:
        a,b=span(x['date'])
        if not a: continue
        m=re.search(r'[（(]\s*([^（）()]*?[都道府県])\s*[）)]',x['place']); pref=find_pref(m.group(1)) if m else find_pref(x['place'])
        venue=one(re.sub(r'[（(]\s*[^（）()]*?[都道府県]\s*[）)]','',x['place']))
        evs=[];off="";sched=""
        p=S+f"/raw/misc/ltike/d_{x['id']}.html"
        if os.path.exists(p):
            t=text(open(p,encoding='utf-8').read()); lines=[l.strip() for l in t.split('\n')]
            for k,l in enumerate(lines):
                if l=='種目' and not evs: evs=[e.strip() for e in re.split(r'[・･]',lines[k+1]) if e.strip()]
                if l=='公式サイト' and not off and lines[k+1].startswith('http'): off=lines[k+1]
            m=re.search(r'参加料\n\s*([^\n]*円[^\n]*)',t); fee=one(m.group(1)) if m else ''
        else: fee=''
        out.append(R(src="ltike",sid=x['id'],url=x['url'],name=one(x['name']),start=a,end=b,pref=pref,venue=venue,events=evs,fee=fee.replace('円～','–').replace('円','') and ("¥"+fee.replace('円～','–¥').replace('円','')) ,official=off,
            sport='trail' if 'トレイル' in x['cat'] else 'run'))
    return out

def load_jtb():
    L=json.load(open(S+"/raw/misc/jtb/list.json")); out=[]
    for x in L:
        m=re.search(r'開催日：(.*?)開催場所：(.*)$',x['info'])
        if not m: continue
        a,b=span(m.group(1))
        if not a: continue
        loc=one(m.group(2)); pref=find_pref(loc)
        if not pref and '指宿' in loc: pref='鹿児島県'
        out.append(R(src="jtb",sid=x['id'],url=x['url'],name=one(x['name']),start=a,end=b,pref=pref,city=city_of(loc,pref),venue=loc,
            sport='trail' if 'トレイルランニング' in x['types'] else 'run'))
    return out

def load_jaaf():
    L=json.load(open(S+"/raw/misc/jaaf/list.json")); out=[]; seen=set()
    for x in L:
        if not x['id'] or x['id'] in seen: continue
        seen.add(x['id'])
        ds=x['date']
        if '調整中' in ds or '～6月' in ds: continue
        tentative='予定' in ds
        y=2027
        mm=re.match(r'\s*(?:(\d{4})[年/])?(\d{1,2})[月/](\d{1,2})',ds)
        if not mm: continue
        a=D(mm.group(1) or y,mm.group(2),mm.group(3)); b=a
        r=re.search(r'～\s*(?:(\d{1,2})[月/])?(\d{1,2})',ds)
        if r and '.' not in ds: b=D(a.year,r.group(1) or a.month,r.group(2)) or a
        venue=addr=off=""
        p=S+f"/raw/misc/jaaf/d{x['id']}.html"
        if os.path.exists(p):
            raw=open(p,encoding='utf-8').read(); t=text(raw); lines=[l.strip() for l in t.split('\n')]
            for k,l in enumerate(lines):
                if l=='会場' and not venue: venue=lines[k+1]
                if l=='住所' and not addr: addr=lines[k+1]
            m=re.search(r'<a[^>]*href="([^"]+)"[^>]*>\s*(?:<[^>]+>\s*)*公式HP',raw)
            off=html.unescape(m.group(1)) if m else ''
        nm=[n.strip() for n in x['name'].split('\n') if n.strip()]
        pref=find_pref(addr)
        if not pref:
            ps=find_pref_short(venue.replace('・',' '))
            pref=ps[0] if ps else ''
        out.append(R(src="jaaf",sid=x['id'],url=x['url'],name=nm[0],start=a,end=b,pref=pref,city=city_of(addr,pref),venue=one(re.sub(r'〒.*$','',addr)) or venue,address=one(addr),official=off,
            flags=['JAAF calendar']+(['MGC Series 2026-27'] if any('MGCシリーズ' in n for n in nm) else []),
            extra={'subtitle':nm[1:],'role':[c for c in x['cat'] if c],'tentative':tentative,'jaaf_venue':venue}))
    return out

def load_trail():
    L=json.load(open(S+"/raw/misc/trail/list.json")); out=[]
    for x in L:
        a,b=span(x['date'],x['y'])
        if not a: continue
        prefs=find_pref_short(x['pref'])
        venue=city=org=fee=cap=off=""; ef=et=None
        if x['detail']:
            p=S+"/raw/misc/trail/detail/"+hashlib.sha1(x['detail'].encode()).hexdigest()[:16]+".html"
            if os.path.exists(p):
                raw=open(p,encoding='utf-8').read(); t=text(raw)
                def g(lbl):
                    m=re.search(r'^'+lbl+r'(?![はがをのにやもで・、])(.+)$',t,re.M); return one(m.group(1)) if m else ''
                venue=g('会場'); city=g('開催地'); org=g('主催'); fee=g('参加費'); cap=g('定員')
                ef,et=span(g('申込期間'))
                m=re.search(r'<a[^>]*href="([^"]+)"[^>]*>[^<]*公式サイト',raw)
                off=html.unescape(m.group(1)) if m else ''
        dist=one(x['dist'])
        evs=[e.strip() for e in re.split(r'[･・]',re.sub(r'^※前回実績\s*','',re.sub(r'\[[^\]]*\]\s*','',dist))) if e.strip()]
        pref=prefs[0] if prefs else find_pref(city)
        c=city_of(city,pref) if city else ''
        bad=('未確認','未定','公式','確認')
        cl=lambda v: '' if any(k in v for k in bad) and len(v)<14 else v
        out.append(R(src="trailrunner",sid=hashlib.sha1((x['name']+str(a)).encode()).hexdigest()[:10],url=x['detail'] or "https://trailrunner.jp/taikai.html",name=one(x['name']),start=a,end=b,
            pref=pref,city=c,venue=cl(venue),events=evs,fee=cl(fee)[:200],capacity=cl(cap)[:160],organizer=cl(org),entry_from=ef,entry_to=et,official=off,sport='trail',
            extra={'prefs':prefs,'dist_note':dist,'prev_year_distances':'前回実績' in dist}))
    return out

def load_aims():
    h=open(S+"/raw/misc/aims_jp.html",encoding='utf-8').read(); out=[]
    MON={m:i for i,m in enumerate(['January','February','March','April','May','June','July','August','September','October','November','December'],1)}
    for blk in re.split(r'<div class="rcdi row alpha rule">',h)[1:]:
        n=re.search(r'<h3[^>]*><a href="([^"]+)">(.*?)</a></h3>',blk,re.S)
        d=re.search(r'Next confirmed event:\s*\w+ (\d{1,2}) (\w+) (\d{4})',blk)
        w=re.search(r'<p class="web"><a href="([^"]+)"',blk)
        if not n or not d: continue
        a=D(d.group(3),MON[d.group(2)],d.group(1))
        out.append(R(src="aims",sid=re.search(r'/races/(\d+)',n.group(1)).group(1),url=n.group(1),name=clean(n.group(2)),start=a,end=a,
            official=("https:"+w.group(1)) if w and w.group(1).startswith('//') else (w.group(1) if w else ''),flags=['AIMS member race']))
    return out

def load_rundida():
    h=open(S+"/raw/misc/rundida_jp.html",encoding='utf-8').read(); out=[]
    for blk in re.split(r'<article class="tool-card marathon-agg-card"',h)[1:]:
        d=re.search(r'data-race-date="(\d{4}-\d{2}-\d{2})T(\d{2}:\d{2})',blk); n=re.search(r'<h3 class="tool-card-title">\s*<a href="([^"]+)">(.*?)</a>',blk,re.S)
        c=re.search(r'<span class="badge">(.*?)</span>',blk); f=re.search(r'([\d,]+)\s*人',clean(blk))
        if not d or not n: continue
        a=dt.date.fromisoformat(d.group(1))
        nm=re.sub(r'^\d{4}\s*','',clean(n.group(2)))
        out.append(R(src="rundida",sid=n.group(1).strip('/').split('/')[-1],url="https://rundida.com"+n.group(1),name=nm,start=a,end=a,start_time=d.group(2),
            capacity=(f.group(1)+"人") if f else '',events=['フルマラソン'],extra={'city_en':clean(c.group(1)) if c else ''}))
    return out

LOADERS=[load_runnet,load_moshi,load_se,load_ltike,load_jtb,load_jaaf,load_trail,load_aims,load_rundida]
def load_all():
    out=[]
    for f in LOADERS:
        r=f(); out+=r
    return out
if __name__=="__main__":
    from collections import Counter
    for f in LOADERS:
        r=f(); r27=[x for x in r if x['start'] and (x['start'].year==2027 or (x['end'] and x['end'].year==2027))]
        print(f.__name__,len(r),len(r27),Counter(bool(x['pref']) for x in r27))
        for x in r27[:2]:
            y=dict(x); y['start']=str(y['start']); y['end']=str(y['end']); y['entry_from']=str(y['entry_from']); y['entry_to']=str(y['entry_to'])
            print('   ',json.dumps(y,ensure_ascii=False)[:1100])
