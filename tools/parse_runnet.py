import os
import sys, re, html, json, os
S=(os.environ.get("JR27_WORK") or os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","work"))
def clean(s):
    s=re.sub(r'<br\s*/?>','\n',s); s=re.sub(r'<[^>]+>',' ',s); s=html.unescape(s)
    s=re.sub(r'[ \t\r　]+',' ',s); s=re.sub(r' *\n *','\n',s); return re.sub(r'\n+','\n',s).strip()
def parse(path):
    h=open(path,encoding='utf-8').read()
    h=re.sub(r'<script.*?</script>|<style.*?</style>|<!--.*?-->','',h,flags=re.S)
    d={'kv':{}}
    # events block
    m=re.search(r'<p class="entryT">種目・参加資格</p>\s*<ul>(.*?)</ul>\s*</li>',h,re.S)
    evs=[]
    if m:
        for li in re.findall(r'<li>(.*?)</li>',m.group(1),re.S):
            t=re.search(r'<p class="entryT">(.*?)</p>',li,re.S); v=re.search(r'<p class="entryD">(.*?)</p>',li,re.S)
            if t: evs.append((re.sub(r'\s+',' ',clean(t.group(1))), clean(v.group(1)) if v else ''))
        h=h.replace(m.group(0),'')
    d['events']=evs
    for m in re.finditer(r'<p class="entryT">(.*?)</p>\s*<p class="entryD">(.*?)</p>',h,re.S):
        k=clean(m.group(1)); v=clean(m.group(2))
        if k and k not in d['kv']: d['kv'][k]=v
    m=re.search(r'<p class="entryT">大会公式サイト</p>\s*<p class="entryD">\s*<a href="([^"]+)"',h,re.S)
    d['official']=html.unescape(m.group(1)).strip() if m else ''
    m=re.search(r'<h2 class="h2Main">大会の特徴</h2>\s*<div class="eTabRoute">(.*?)</div>',h,re.S)
    d['feature']=clean(m.group(1)) if m else ''
    return d
if __name__=="__main__":
    L=json.load(open(S+"/raw/runnet/list.json"))
    out={}
    from collections import Counter
    keys=Counter()
    for x in L:
        if x['id'].startswith('X'): continue
        p=S+f"/raw/runnet/detail/{x['id']}.html"
        if not os.path.exists(p): print("missing",x['id']); continue
        d=parse(p); d['id']=x['id']; out[x['id']]=d
        keys.update(d['kv'].keys())
    json.dump(out,open(S+"/raw/runnet/parsed.json","w"),ensure_ascii=False,indent=0)
    print(len(out)); print(keys.most_common(45))
    d=out['390453']; print(json.dumps(d,ensure_ascii=False)[:1800])
    print(Counter(len(d['events']) for d in out.values()).most_common(8))
