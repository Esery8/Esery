import os
# Writes README.md and the compact dataset the subscribe page loads.
import sys, json, os, urllib.parse
from collections import Counter
S=(os.environ.get("JR27_WORK") or os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","work"))
sys.path.insert(0,S+"/code")
import make_ics as M
BASE="raw.githubusercontent.com/Esery8/Esery/ccr-e09f6f37-p6pwjy"
def https(f): return f"https://{BASE}/{f}"
def webcal(f): return f"webcal://{BASE}/{f}"
def google(f): return "https://calendar.google.com/calendar/r?cid="+urllib.parse.quote(webcal(f),safe='')
def main():
    J=json.load(open(S+"/events.json")); E=J['events']; meta=J['meta']
    rep={r['file']:r for r in json.load(open(S+"/feeds_report.json"))}
    R=[e for e in E if e['kind']=='race']; F=[e for e in E if e['kind']=='forecast']; P=[e for e in E if e['kind']=='practice']
    kb=lambda f: f"{rep[f]['bytes']/1024:.0f} KB"
    row=lambda label,f,note='': f"| {label} | {rep[f]['events']} | {kb(f)} | [Add to Google]({google(f)}) | `{webcal(f)}` |{(' '+note) if note else ''}"
    val=meta['forecast_validation']; hit=round(100*val['exact']/(val['exact']+val['off']))
    L=[]
    L+=["# Japan Running 2027","",
        f"A subscribable calendar of running events in Japan for the whole of 2027: **{len(R)} confirmed races**, plus **{len(F)} forecast entries** for races whose 2027 date has not been announced yet. Works in Google Calendar, Apple Calendar, Outlook and anything else that reads iCalendar.","",
        f"Data checked on {M.CHECKED}. Every entry links back to its official site and entry page.","",
        "## Subscribe","",
        "**One link, every confirmed race**","",
        f"- Google Calendar: [Add to Google Calendar]({google('japan-running-2027.ics')})",
        f"- Apple Calendar (iPhone, iPad, Mac): `{webcal('japan-running-2027.ics')}`",
        f"- Any other app, or to paste by hand: `{https('japan-running-2027.ics')}`","",
        "Google Calendar only adds calendars by URL on the web (calendar.google.com → Other calendars → + → From URL). Once added there it appears in the phone app too. On Apple devices, open the `webcal://` address in Safari, or use Calendar → File → New Calendar Subscription on a Mac.","",
        "### By discipline","",
        "Each race belongs to exactly one of these eight calendars, so you can subscribe to any mix without duplicates and give each its own colour.","",
        "| Calendar | Races | Size | Google | Apple / other |","|---|---:|---:|---|---|"]
    for k,f in M.FEEDS.items(): L.append(row(f"**{f['label']}** · {f['jp']}",f"feeds/{k}.ics"))
    L+=["","### By region","","The same confirmed races, split by where they are held.","","| Calendar | Races | Size | Google | Apple / other |","|---|---:|---:|---|---|"]
    for r,fn in M.REGIONS.items(): L.append(row(f"**{r}**",f"feeds/{fn}.ics"))
    L+=["","### Extras","","| Calendar | Entries | Size | Google | Apple / other |","|---|---:|---:|---|---|",
        row("**Forecast** · races with no 2027 date yet","feeds/forecast.ics"),
        row("**Training sessions** · practice runs, course previews, clinics","feeds/training.ics"),
        row("**Everything, full detail** · best for Apple Calendar","feeds/all-detailed.ics"),""]
    L+=["## What an entry looks like","","```",
        "FULL · 東京チャレンジマラソン2027 · Tokyo","",
        "MARATHON · フルマラソン","Sun 24 Jan 2027 · Tokyo · 東京都足立区","",
        "Distances: 42.195 km · 21.0975 km","Events: フルマラソン · ハーフマラソン","Start: 10:00","Venue: 虹の広場前（足立区）","Entry: 17 Jul 2026 – 11 Jan 2027 · open",
        "Fee: フルマラソン13,500円 ハーフマラソン8,800円","Capacity: フルマラソン：2,500名 ハーフマラソン：1,000名","Time limits: フルマラソン 4時間30分 · ハーフマラソン 2時間30分",
        "Organiser: 東京チャレンジマラソン実行委員会","Notes: JAAF-certified course · 全日本マラソンランキング対象","",
        "Official: https://tokyo-challenge.jp/","Entry (RUNNET): https://runnet.jp/...","",
        "Sources: RUNNET · e-moshicom · checked 2 Dec 2026","```","",
        "Titles start with a tag you can scan in month view: `FULL`, `HALF`, `30K`, `10K`, `5K`, `RUN`, `ULTRA`, `TRAIL`, `EKIDEN`, `RELAY`, `TRACK`, `XC`. Forecast entries start with `≈`. Race names stay in Japanese exactly as the organiser writes them; labels and prefectures are in English. All entries are all-day events that do not block your time.","",
        "## Coverage","",
        f"- **{meta['raw_listings']:,} listings** read from nine sources, merged into {len(R)} distinct confirmed races (the same race is often listed on three or four entry sites, and once per entry category).",
        "- Sources: RUNNET, Sports Entry, e-moshicom, LAWSON DO! SPORTS, JTB Sports Station, TrailRunner.jp, the JAAF competition calendar, AIMS and RunDida. Hakone Ekiden was added from its organiser.",
        "- Confirmed races by month: "+" · ".join(f"{M.MO[m]} {c}" for m,c in sorted(Counter(int(e['start'][5:7]) for e in R).items()))+".",
        f"- **Why the second half looks thin.** As of {M.CHECKED} most races from July onward have not published a 2027 date. The Forecast calendar fills that gap: it takes {len(F)} races held between April and December 2026 that have no 2027 listing yet and places each on the day its usual pattern predicts (same weekend of the month, or the same public holiday). Tested against {val['exact']+val['off']} races that have already announced, that rule was right {hit}% of the time and otherwise off by a week or so. Forecast entries are marked tentative and say so in the first line.",
        "- Not included: walking-only events, virtual runs, triathlon and cycling, general track and field meets, races held outside Japan, and events whose organisers have not listed them on any of the sources above. No calendar of this kind can be complete; small local races announced only on a town website will be missing.","",
        "## Files","",
        "| Path | What it is |","|---|---|",
        "| `japan-running-2027.ics` | Every confirmed race in one feed, kept under 1 MB for Google Calendar |",
        "| `feeds/` | Discipline, region, forecast, training and full-detail feeds |",
        "| `data/events.json`, `data/events.csv` | The merged dataset behind the feeds |",
        "| `site/` | The subscribe page |",
        "| `tools/` | The scrapers and the build pipeline |","",
        "## Keeping it current","",
        "The feeds are static files. Calendar apps re-read them about once a day, so pushing a rebuilt set of files to this branch updates every subscriber. To rebuild, run the scripts in `tools/` in the order given in `tools/README.md`.","",
        "Dates, fees and entry windows change. Check the official site before you book travel or pay an entry fee."]
    open(S+"/out/README.md","w",encoding='utf-8').write("\n".join(L)+"\n")
    # compact dataset for the page
    rows=[]
    for e in E:
        if e['kind']=='practice': continue
        rows.append(dict(i=e['id'],k='f' if e['kind']=='forecast' else 'r',n=e['name'],s=e['start'],e=e['end'],c=e['feed'] if e['kind']=='race' else e['cat'],t=e['tag'],p=e.get('pref_en',''),
            j=(e['pref']+(e.get('city') or '')) if e['pref'] else '',d=M.kmfmt(e['km']),u=e.get('official') or (e['links'][0]['url'] if e['links'] else ''),o=e.get('entry_status','') if e['kind']=='race' else ''))
    os.makedirs(S+"/out/site",exist_ok=True)
    with open(S+"/out/site/events.min.json","w",encoding='utf-8') as fh:
        fh.write("[\n"+",\n".join(json.dumps(r,ensure_ascii=False,separators=(',',':')) for r in rows)+"\n]\n")
    print(len(rows),os.path.getsize(S+"/out/site/events.min.json"),os.path.getsize(S+"/out/README.md"))
    json.dump(dict(base=BASE,feeds=rep,meta=meta,months_confirmed=dict(sorted(Counter(int(e['start'][5:7]) for e in R).items())),months_forecast=dict(sorted(Counter(int(e['start'][5:7]) for e in F).items())),
        prefs=len({e['pref'] for e in R if e['pref']}),prefs_all=len({e['pref'] for e in R+F if e['pref']}),training=len(P),hit=hit),open(S+"/page_meta.json","w"),ensure_ascii=False)
if __name__=="__main__": main()
