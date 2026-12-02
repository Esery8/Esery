import os
import sys, re, html, json, os, glob
S=(os.environ.get("JR27_WORK") or os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","work"))
def clean(s):
    s=re.sub(r'<br\s*/?>','\n',s); s=re.sub(r'<[^>]+>',' ',s); s=html.unescape(s)
    s=re.sub(r'[ \t\r　]+',' ',s); s=re.sub(r' *\n *','\n',s); return re.sub(r'\n+','\n',s).strip()
def parse(path):
    h=open(path,encoding='utf-8').read()
    raw=h
    h=re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>|<!--.*?-->','',h,flags=re.S)
    d={}
    t=re.search(r'<title>(.*?)</title>',h,re.S)
    d['name']=clean(t.group(1)).replace(' | e-moshicom（イー・モシコム）','') if t else ''
    og=re.search(r'<meta property="og:description" content="([^"]*)"',h)
    d['og']=html.unescape(og.group(1)) if og else ''
    pairs={}
    for m in re.finditer(r'<dt[^>]*>(.*?)</dt>\s*<dd[^>]*>(.*?)</dd>',h,re.S):
        k=clean(m.group(1)); v=clean(m.group(2))
        if k and k not in pairs: pairs[k]=v
    d['kv']={k:v for k,v in pairs.items() if k in ('開催日','申込受付期間','申込者/定員','会場','開催場所','URL','スポーツ','イベント種別','規模','レベル','計測','年齢制限','当日申込','その他の特徴','イベントID','主催者連絡先','集合場所','定員')}
    m=re.search(r'<dt[^>]*>URL</dt>\s*<dd[^>]*>.*?<a href="([^"]+)"',h,re.S)
    d['official']=html.unescape(m.group(1)) if m else ''
    # tickets
    tk=[]
    m=re.search(r'<dt[^>]*>参加費</dt>\s*<dd[^>]*>(.*?)</dd>\s*</dl>',h,re.S) or re.search(r'<dt[^>]*>参加費</dt>\s*<dd[^>]*>(.*?)</dd>',h,re.S)
    if m:
        txt=clean(m.group(1)); d['fee_raw']=txt[:1500]
    # organizer
    m=re.search(r'イベント主催者\s*</[^>]+>\s*(?:<[^>]+>\s*)*([^<]+)<',h)
    d['organizer']=clean(m.group(1)) if m else ''
    # schedule block
    m=re.search(r'タイムスケジュール\s*</h\d>(.*?)(?:<h\d|イベント主催者)',h,re.S)
    d['schedule']=clean(m.group(1))[:1200] if m else ''
    # status badge
    d['closed']='受付終了' in h[:h.find('基本情報')] if '基本情報' in h else False
    # lat/lng
    m=re.search(r'maps[^"\']*[?&]q=(-?\d+\.\d+),(-?\d+\.\d+)',raw) or re.search(r'"lat(?:itude)?"\s*:\s*"?(-?\d+\.\d+)"?\s*,\s*"l(?:ng|on|ongitude)"\s*:\s*"?(-?\d+\.\d+)',raw)
    if m: d['geo']=[float(m.group(1)),float(m.group(2))]
    return d
if __name__=="__main__":
    ids=json.load(open(S+"/raw/moshi/ids.json"))
    out={}; miss=0
    for i,sp in ids.items():
        p=S+f"/raw/moshi/detail/{i}.html"
        if not os.path.exists(p): miss+=1; continue
        try:
            d=parse(p); d['id']=i; d['sports']=sp; out[i]=d
        except Exception as e: print("ERR",i,e)
    json.dump(out,open(S+"/raw/moshi/parsed.json","w"),ensure_ascii=False,indent=0)
    print(len(out),"missing",miss)
    from collections import Counter
    c=Counter(); c2=Counter(); c3=Counter()
    for d in out.values():
        for x in re.split(r'[、,]',d['kv'].get('イベント種別','')): c[x.strip()]+=1
        c2[re.sub(r'\(.*','',d['kv'].get('スポーツ',''))]+=1
        c3[bool(d['kv'].get('開催日'))]+=1
    print(c.most_common(30)); print(c2.most_common(15)); print(c3)
    for d in list(out.values())[:3]: print(json.dumps(d,ensure_ascii=False)[:1500])
