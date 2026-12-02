import os
import sys, re, html, json, os
S=(os.environ.get("JR27_WORK") or os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","work"))
def clean(s):
    s=re.sub(r'<br\s*/?>','\n',s); s=re.sub(r'<[^>]+>',' ',s); s=html.unescape(s)
    s=re.sub(r'[ \t\r　]+',' ',s); s=re.sub(r' *\n *','\n',s); return re.sub(r'\n+','\n',s).strip()
def parse(path):
    raw=open(path,encoding='utf-8').read()
    d={'kv':{},'ld':None}
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>',raw,re.S):
        try:
            j=json.loads(m.group(1))
            if isinstance(j,dict) and j.get('@type')=='Event': d['ld']=j
        except Exception: pass
    h=re.sub(r'<script.*?</script>|<style.*?</style>|<!--.*?-->','',raw,flags=re.S)
    mb=h.find('mainBlock__Detail')
    seg=h[mb:] if mb>0 else h
    for m in re.finditer(r'<dt><span>(.*?)</span></dt>\s*<dd>(.*?)</dd>',seg,re.S):
        k=clean(m.group(1)); v=clean(m.group(2))
        if k and k not in d['kv']: d['kv'][k]=v
    m=re.search(r'<dt><span>公式サイト</span></dt>\s*<dd>\s*<a href="([^"]+)"',seg,re.S)
    d['official']=html.unescape(m.group(1)).strip() if m else ''
    m=re.search(r'<meta property="og:title" content="([^"]*)"',raw); d['og_title']=html.unescape(m.group(1)) if m else ''
    # category / tags near header
    hd=h[max(0,mb-6000):mb] if mb>0 else ''
    d['tags']=[clean(x) for x in re.findall(r'keyword1=%23[^"]*"[^>]*>(.*?)</a>',hd,re.S)]
    m=re.search(r'<h1[^>]*>(.*?)</h1>',h,re.S); d['h1']=clean(m.group(1)) if m else ''
    cats=re.findall(r'<li[^>]*class="[^"]*(?:category|genre)[^"]*"[^>]*>(.*?)</li>',hd,re.S)
    d['cats']=[clean(c) for c in cats][:8]
    return d
if __name__=="__main__":
    ids=json.load(open(S+"/raw/se/ids.json"))
    out={}; miss=[]
    from collections import Counter
    keys=Counter()
    for i in ids:
        p=S+f"/raw/se/detail/{i}.html"
        if not os.path.exists(p): miss.append(i); continue
        d=parse(p); d['id']=i; out[i]=d; keys.update(d['kv'].keys())
    json.dump(out,open(S+"/raw/se/parsed.json","w"),ensure_ascii=False,indent=0)
    print(len(out),"missing",miss)
    print(keys.most_common(30))
    print(Counter(bool(d['ld']) for d in out.values()))
    d=out['106339']; d2=json.loads(json.dumps(d)); 
    if d2['ld']: d2['ld']['offers']=d2['ld'].get('offers',[])[:2]; d2['ld']['description']=d2['ld']['description'][:60]
    print(json.dumps(d2,ensure_ascii=False)[:2200])
