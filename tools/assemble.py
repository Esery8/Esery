import os
# One command: scraped sources -> data/events.json (confirmed races, practice sessions, forecast)
import sys, json, re, datetime as dt
from collections import Counter, defaultdict
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import load, build, forecast
from load import S, PREF_EN, PREF_REGION
RETRIEVED=dt.date(2026,12,2)
def collapse_sites(ev):
    """A charity run held at dozens of host sites on one weekend becomes one entry per day."""
    groups=defaultdict(list); rest=[]
    for e in ev:
        m=re.match(r'^(.{6,}?)\s+(\S*拠点.*)$',e['name']) if e['kind']=='race' else None
        if m: groups[(m.group(1),e['start'])].append((m.group(2),e))
        else: rest.append(e)
    for (base,day),items in groups.items():
        if len(items)<4:
            rest+=[e for _,e in items]; continue
        items.sort(key=lambda t:(list(PREF_EN).index(t[1]['pref']) if t[1]['pref'] in PREF_EN else 99,t[0]))
        first=items[0][1]; prefs=list(dict.fromkeys(e['pref'] for _,e in items if e['pref']))
        e=dict(first); e.update(name=f"{base}（全国{len(items)}拠点）",pref='',prefs=prefs,pref_en='Nationwide',region='',city='',venue=f"全国{len(items)}拠点（{len(prefs)}都道府県）",address='',
            sites=[{'site':re.sub(r'拠点.*$','',s).strip(),'pref_en':x['pref_en'],'url':x['links'][0]['url']} for s,x in items],
            links=[first['links'][0]],desc='',fee=first['fee'],capacity='',start_time='',
            entry_from=min((x['entry_from'] for _,x in items if x['entry_from']),default=None),entry_to=max((x['entry_to'] for _,x in items if x['entry_to']),default=None),
            entry_status='open' if any(x['entry_status']=='open' for _,x in items) else first['entry_status'])
        rest.append(e)
    return rest
HAKONE=dict(kind='race',name='第103回東京箱根間往復大学駅伝競走（箱根駅伝）',start=dt.date(2027,1,2),end=dt.date(2027,1,3),feed='elite',cat='ekiden',tag='EKIDEN',km=[217.1,109.6,107.5],hours=[],
    pref='東京都',prefs=['東京都','神奈川県'],pref_en='Tokyo',region='Kanto',city='千代田区',venue='読売新聞東京本社前（大手町）⇄ 箱根・芦ノ湖',address='',
    events=['往路 1/2 107.5km（5区間）','復路 1/3 109.6km（5区間）'],start_time='08:00',fee='',capacity='',organizer='関東学生陸上競技連盟',entry_from=None,entry_to=None,entry_status='',
    official='https://www.hakone-ekiden.jp/',desc='関東の大学20校と関東学生連合チームが東京・大手町〜箱根・芦ノ湖を2日間・10区間でつなぐ大学駅伝。',flags=['University ekiden · spectator event'],
    links=[{'src':'official','label':'Official site','url':'https://www.hakone-ekiden.jp/','name':'箱根駅伝公式サイト'}],sources=['official'],limits=[],subtitle=[],tentative=False,prev_field='',en_name='Hakone Ekiden',multi=2)
def main():
    ev,stats,dropped=build.build()
    ev=collapse_sites(ev)
    ev.append(HAKONE)
    fc,val,misses=forecast.build_forecast([dict(e,start=e['start'],end=e['end']) for e in ev])
    allv=ev+fc
    for e in allv:
        e['id']=build.hashlib.sha1((e['kind']+'|'+build.norm(e['name'])+'|'+str(e['start'])+'|'+e.get('pref','')).encode()).hexdigest()[:12]
    ids=Counter(e['id'] for e in allv)
    for e in allv:
        if ids[e['id']]>1: e['id']=build.hashlib.sha1((e['id']+e['links'][0]['url']).encode()).hexdigest()[:12]
    assert len({e['id'] for e in allv})==len(allv)
    allv.sort(key=lambda e:(e['start'],{'race':0,'forecast':1,'practice':2}[e['kind']],e['feed'],e['name']))
    def ser(o):
        if isinstance(o,dt.date): return o.isoformat()
        raise TypeError(type(o))
    meta=dict(retrieved=RETRIEVED.isoformat(),counts=dict(Counter(e['kind'] for e in allv)),by_feed=dict(Counter(e['feed'] for e in allv if e['kind']=='race')),
        forecast_validation=dict(val),raw_listings=sum(v for (s,k),v in stats.items()),listings_by_source={s:sum(v for (a,k),v in stats.items() if a==s) for s in load.__dict__ and build.SRC_PRI})
    json.dump(dict(meta=meta,events=allv),open(S+"/events.json","w"),ensure_ascii=False,default=ser,indent=0)
    print(json.dumps(meta,ensure_ascii=False))
    R=[e for e in allv if e['kind']=='race']
    print(sorted(Counter(e['start'].month for e in R).items()))
    print([ (e['start'].isoformat(),e['name'],len(e.get('sites',[]))) for e in R if e.get('sites')])
if __name__=="__main__": main()
