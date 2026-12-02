import os
# Builds the subscribe page (artifact fragment + standalone copy for site/).
import sys, json, os, urllib.parse, html
S=(os.environ.get("JR27_WORK") or os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","work"))
sys.path.insert(0,S+"/code")
import make_ics as M
PM=json.load(open(S+"/page_meta.json")); BASE=PM['base']; FE=PM['feeds']; meta=PM['meta']
def https(f): return f"https://{BASE}/{f}"
def webcal(f): return f"webcal://{BASE}/{f}"
def google(f): return "https://calendar.google.com/calendar/r?cid="+urllib.parse.quote(webcal(f),safe='')
esc=html.escape
def actions(f,cls=""):
    return (f'<div class="acts {cls}"><a class="btn" href="{esc(google(f))}" target="_blank" rel="noopener">Google</a>'
            f'<a class="btn" href="{esc(webcal(f))}">Apple</a>'
            f'<button class="btn" type="button" data-copy="{esc(https(f))}">Copy link</button></div>')
def kb(f): return f"{FE[f]['bytes']/1024:.0f} KB"
CAT_BLURB={k:v['blurb'] for k,v in M.FEEDS.items()}
bibs=[]
for k,f in M.FEEDS.items():
    fn=f"feeds/{k}.ics"
    bibs.append(f'''<article class="bib" style="--band:var(--c-{k})">
  <header class="bib-band"><span>{esc(f['label'])}</span></header>
  <div class="bib-body">
    <p class="bib-num">{FE[fn]['events']}</p>
    <p class="bib-jp" lang="ja">{esc(f['jp'])}</p>
    <p class="bib-note">{esc(f['blurb'])}</p>
  </div>
  {actions(fn)}
</article>''')
regs=[]
REG_NOTE={'Hokkaido & Tohoku':'北海道・東北','Kanto':'関東','Chubu':'中部・北陸・東海','Kansai':'関西','Chugoku & Shikoku':'中国・四国','Kyushu & Okinawa':'九州・沖縄'}
for r,fn in M.REGIONS.items():
    f=f"feeds/{fn}.ics"
    regs.append(f'''<article class="bib bib-plain">
  <header class="bib-band"><span>{esc(r)}</span></header>
  <div class="bib-body">
    <p class="bib-num">{FE[f]['events']}</p>
    <p class="bib-jp" lang="ja">{REG_NOTE[r]}</p>
  </div>
  {actions(f)}
</article>''')
mc={int(k):v for k,v in PM['months_confirmed'].items()}; mf={int(k):v for k,v in PM['months_forecast'].items()}
mx=max(mc.get(m,0)+mf.get(m,0) for m in range(1,13))
cols=[]
for m in range(1,13):
    c=mc.get(m,0); f=mf.get(m,0)
    cols.append(f'''<div class="mcol"><div class="mval"><b>{c}</b>{f'<i>+{f}</i>' if f else ''}</div><div class="mbar">{f'<span class="mf" style="height:{f/mx*100:.2f}%"></span>' if f else ''}<span class="mc" style="height:{c/mx*100:.2f}%"></span></div><div class="mlab">{M.MO[m]}</div></div>''')
n_conf=meta['counts']['race']; n_fc=meta['counts']['forecast']; n_tr=meta['counts']['practice']
hero="japan-running-2027.ics"
catopts="".join(f'<option value="{k}">{esc(v["label"])}</option>' for k,v in M.FEEDS.items())
PAGE=f'''<title>Japan Running 2027</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700&family=Barlow:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&family=Noto+Sans+JP:wght@400;500;700&display=swap">
<style>
/* Layout: one centred column on race-bib white. Calendars are pinned-on bibs in even grids; a single blue course line runs under the masthead. */
:root {{
  --paper:#F3F5F8; --surface:#FFFFFF; --ink:#121A26; --ink-2:#485466; --ink-3:#7A8697; --line:#D3D9E2; --line-2:#E6EAF0;
  --course:#1763D1; --course-ink:#FFFFFF; --hatch:#9DB9E6; --ok:#1F7A4D; --shut:#8A93A1; --band-ink:#FFFFFF; --pin:#C9D0DA;
  --c-marathon:#C8372D; --c-half:#C2611A; --c-road:#967608; --c-ultra:#6B4BB8; --c-trail:#2E7D4F; --c-ekiden:#1B7A99; --c-track:#3A5BBF; --c-elite:#A63A62; --c-forecast:#6B7584;
  --display:"Barlow Condensed","Arial Narrow","Noto Sans JP",sans-serif; --body:"Barlow","Noto Sans JP","Hiragino Sans","Yu Gothic",system-ui,sans-serif; --mono:"IBM Plex Mono",ui-monospace,Menlo,monospace;
}}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{
  --paper:#0E131A; --surface:#161D27; --ink:#EEF2F7; --ink-2:#B3BDCB; --ink-3:#8290A3; --line:#2B3645; --line-2:#212A36;
  --course:#5B9BF2; --course-ink:#08111F; --hatch:#35527F; --ok:#5CC08D; --shut:#7A8697; --band-ink:#FFFFFF; --pin:#3A4656;
  --c-marathon:#C8372D; --c-half:#C2611A; --c-road:#967608; --c-ultra:#6B4BB8; --c-trail:#2E7D4F; --c-ekiden:#1B7A99; --c-track:#3A5BBF; --c-elite:#A63A62; --c-forecast:#5A6575; color-scheme:dark }} }}
:root[data-theme="dark"] {{
  --paper:#0E131A; --surface:#161D27; --ink:#EEF2F7; --ink-2:#B3BDCB; --ink-3:#8290A3; --line:#2B3645; --line-2:#212A36;
  --course:#5B9BF2; --course-ink:#08111F; --hatch:#35527F; --ok:#5CC08D; --shut:#7A8697; --band-ink:#FFFFFF; --pin:#3A4656;
  --c-marathon:#C8372D; --c-half:#C2611A; --c-road:#967608; --c-ultra:#6B4BB8; --c-trail:#2E7D4F; --c-ekiden:#1B7A99; --c-track:#3A5BBF; --c-elite:#A63A62; --c-forecast:#5A6575; color-scheme:dark }}
*,*::before,*::after {{ box-sizing:border-box }}
body {{ background:var(--paper); color:var(--ink); font-family:var(--body); font-size:16px; line-height:1.5; -webkit-font-smoothing:antialiased }}
.wrap {{ max-width:1120px; margin-inline:auto; padding-left:max(16px,env(safe-area-inset-left,0px)); padding-right:max(16px,env(safe-area-inset-right,0px)); padding-block:40px 72px; display:flex; flex-direction:column; gap:56px }}
a {{ color:inherit }}
p {{ margin:0 }}
h1,h2,h3 {{ margin:0; font-family:var(--display); font-weight:700; letter-spacing:.01em; text-wrap:balance; line-height:1.02 }}
.eyebrow {{ font-family:var(--display); font-weight:600; font-size:15px; letter-spacing:.14em; text-transform:uppercase; color:var(--ink-2) }}
/* masthead */
.mast {{ display:flex; flex-direction:column; align-items:center; text-align:center; gap:14px }}
.mast h1 {{ font-size:clamp(52px,11vw,112px); text-transform:uppercase; letter-spacing:.005em }}
.mast h1 b {{ color:var(--course); font-weight:700 }}
.mast .lede {{ max-width:60ch; color:var(--ink-2); font-size:18px }}
.courseline {{ width:100%; height:6px; background:var(--course); border-radius:3px; margin-top:6px }}
.stats {{ display:grid; grid-template-columns:repeat(4,1fr); gap:0; width:100%; border-bottom:1px solid var(--line) }}
.stat {{ padding:14px 8px 16px; display:flex; flex-direction:column; align-items:center; gap:2px; border-left:1px solid var(--line) }}
.stat:first-child {{ border-left:0 }}
.stat b {{ font-family:var(--display); font-weight:700; font-size:clamp(30px,5vw,44px); line-height:1; font-variant-numeric:tabular-nums }}
.stat span {{ font-size:13px; color:var(--ink-2); text-align:center }}
/* hero subscribe */
.hero {{ background:var(--surface); border:1px solid var(--line); border-radius:6px; padding:clamp(20px,4vw,36px); display:flex; flex-direction:column; align-items:center; gap:18px; text-align:center }}
.hero h2 {{ font-size:clamp(30px,5vw,44px); text-transform:uppercase }}
.hero p.sub {{ color:var(--ink-2); max-width:62ch }}
.cta {{ display:grid; grid-template-columns:1fr 1fr; gap:12px; width:100%; max-width:560px }}
.cta a {{ display:flex; align-items:center; justify-content:center; min-height:54px; padding:10px 16px; border-radius:4px; font-family:var(--display); font-weight:600; font-size:21px; letter-spacing:.04em; text-transform:uppercase; text-decoration:none; background:var(--course); color:var(--course-ink); border:2px solid var(--course) }}
.cta a.alt {{ background:transparent; color:var(--ink); border-color:var(--ink) }}
.cta a:hover {{ filter:brightness(1.08) }}
.urlrow {{ display:flex; gap:8px; width:100%; max-width:760px; align-items:stretch }}
.urlrow code {{ flex:1; min-width:0; font-family:var(--mono); font-size:13px; padding:11px 12px; background:var(--paper); border:1px solid var(--line); border-radius:4px; overflow-x:auto; white-space:nowrap; text-align:left; user-select:all }}
.howto {{ display:grid; grid-template-columns:1fr 1fr; gap:12px 28px; width:100%; max-width:760px; text-align:left; font-size:14px; color:var(--ink-2) }}
.howto b {{ color:var(--ink); font-weight:600 }}
/* buttons */
.btn {{ font:inherit; font-size:14px; font-weight:500; display:flex; align-items:center; justify-content:center; min-height:36px; padding:6px 8px; border-radius:4px; border:1px solid var(--line); background:var(--surface); color:var(--ink); text-decoration:none; cursor:pointer; white-space:nowrap }}
.btn:hover {{ border-color:var(--ink) }}
.btn.done {{ border-color:var(--ok); color:var(--ok) }}
a:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible {{ outline:2px solid var(--course); outline-offset:2px }}
/* section heads */
.sec {{ display:flex; flex-direction:column; gap:20px }}
.sec-head {{ display:flex; flex-direction:column; gap:6px; align-items:center; text-align:center }}
.sec-head h2 {{ font-size:clamp(28px,4.4vw,40px); text-transform:uppercase }}
.sec-head p {{ color:var(--ink-2); max-width:66ch }}
/* month chart */
.months {{ display:grid; grid-template-columns:repeat(12,minmax(0,1fr)); gap:clamp(3px,1vw,10px); align-items:end; background:var(--surface); border:1px solid var(--line); border-radius:6px; padding:18px clamp(8px,2vw,22px) 14px }}
.mcol {{ display:flex; flex-direction:column; align-items:center; gap:6px; min-width:0 }}
.mval {{ display:flex; flex-direction:column; align-items:center; font-variant-numeric:tabular-nums; line-height:1.1; min-height:34px; justify-content:flex-end }}
.mval b {{ font-family:var(--display); font-size:clamp(14px,2.2vw,20px); font-weight:700 }}
.mval i {{ font-style:normal; font-size:clamp(10px,1.5vw,12px); color:var(--ink-3) }}
.mbar {{ width:100%; height:150px; display:flex; flex-direction:column; justify-content:flex-end; gap:2px }}
.mbar span {{ display:block; width:100%; border-radius:2px 2px 0 0; min-height:0 }}
.mbar .mc {{ background:var(--ink); border-radius:0 }}
.mbar .mf {{ background:repeating-linear-gradient(135deg,var(--hatch) 0 3px,transparent 3px 6px); border:1px solid var(--hatch) }}
.mlab {{ font-family:var(--display); font-weight:600; font-size:clamp(11px,1.8vw,15px); letter-spacing:.08em; text-transform:uppercase; color:var(--ink-2) }}
.legend {{ display:flex; gap:22px; justify-content:center; flex-wrap:wrap; font-size:13px; color:var(--ink-2) }}
.legend span {{ display:inline-flex; align-items:center; gap:8px }}
.legend i {{ width:16px; height:12px; display:inline-block; background:var(--ink) }}
.legend i.h {{ background:repeating-linear-gradient(135deg,var(--hatch) 0 3px,transparent 3px 6px); border:1px solid var(--hatch) }}
/* bibs */
.grid {{ display:grid; gap:16px }}
.g4 {{ grid-template-columns:repeat(4,minmax(0,1fr)) }}
.g3 {{ grid-template-columns:repeat(3,minmax(0,1fr)) }}
.bib {{ position:relative; background:var(--surface); border:1px solid var(--line); border-radius:4px; display:flex; flex-direction:column; min-width:0; overflow:hidden }}
.bib-band {{ background:var(--band); color:var(--band-ink); padding:9px 14px 8px; text-align:center }}
.bib-band span {{ font-family:var(--display); font-weight:600; font-size:17px; letter-spacing:.09em; text-transform:uppercase; line-height:1.15; display:block }}
.bib-plain {{ --band:var(--ink) }}
.bib-plain .bib-band {{ color:var(--paper) }}
.bib-body {{ position:relative; flex:1; padding:16px 14px 14px; display:flex; flex-direction:column; align-items:center; text-align:center; gap:2px }}
.bib-body::before,.bib-body::after {{ content:""; position:absolute; top:10px; width:7px; height:7px; border-radius:50%; background:var(--paper); box-shadow:inset 0 0 0 1px var(--pin) }}
.bib-body::before {{ left:10px }} .bib-body::after {{ right:10px }}
.bib-num {{ font-family:var(--display); font-weight:700; font-size:68px; line-height:.95; font-variant-numeric:tabular-nums; letter-spacing:.01em }}
.bib-jp {{ font-size:13px; color:var(--ink-2); font-weight:500 }}
.bib-note {{ font-size:13px; color:var(--ink-3); margin-top:6px; min-height:2.9em }}
.acts {{ display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:6px; padding:0 10px 10px }}
.extra {{ background:var(--surface); border:1px solid var(--line); border-radius:4px; padding:18px 16px 12px; display:flex; flex-direction:column; gap:8px; min-width:0 }}
.extra h3 {{ font-size:24px; text-transform:uppercase }}
.extra p {{ font-size:14px; color:var(--ink-2); flex:1 }}
.extra .meta {{ font-family:var(--mono); font-size:12px; color:var(--ink-3); flex:none }}
.extra .acts {{ padding:6px 0 0 }}
/* browser */
.filters {{ display:grid; grid-template-columns:2fr 1fr 1fr 1fr; gap:10px }}
.filters input,.filters select {{ font:inherit; font-size:15px; min-height:42px; padding:8px 10px; border:1px solid var(--line); border-radius:4px; background:var(--surface); color:var(--ink); min-width:0; width:100% }}
.toggles {{ display:flex; gap:18px; flex-wrap:wrap; justify-content:space-between; align-items:center; font-size:14px; color:var(--ink-2) }}
.toggles label {{ display:inline-flex; gap:8px; align-items:center; cursor:pointer }}
.rows {{ display:flex; flex-direction:column; background:var(--surface); border:1px solid var(--line); border-radius:6px; overflow:hidden }}
.row {{ display:grid; grid-template-columns:104px 74px minmax(0,1fr) 150px; gap:12px; align-items:center; padding:10px 14px; border-top:1px solid var(--line-2); text-decoration:none }}
.row:first-child {{ border-top:0 }}
.row:hover {{ background:var(--paper) }}
.row .dt {{ font-family:var(--display); font-weight:600; font-size:18px; letter-spacing:.03em; font-variant-numeric:tabular-nums; white-space:nowrap }}
.row .dt small {{ font-family:var(--body); font-weight:400; font-size:12px; color:var(--ink-3); margin-left:6px; letter-spacing:0 }}
.chip {{ font-family:var(--display); font-weight:600; font-size:14px; letter-spacing:.08em; text-align:center; padding:3px 4px 2px; border-radius:3px; background:var(--band); color:var(--band-ink); white-space:nowrap }}
.row .nm {{ min-width:0 }}
.row .nm b {{ font-weight:500; display:block; overflow-wrap:anywhere }}
.row .nm small {{ font-size:12.5px; color:var(--ink-3); display:block }}
.row .pf {{ font-size:14px; color:var(--ink-2); text-align:right; min-width:0 }}
.row .pf small {{ display:block; font-size:12px; color:var(--ink-3) }}
.row.fc .nm b::before {{ content:"≈ "; color:var(--ink-3) }}
.st-open {{ color:var(--ok) }}
.empty {{ padding:28px 16px; text-align:center; color:var(--ink-2) }}
.more {{ align-self:center; min-width:220px; min-height:44px; font-size:15px }}
/* notes */
.notes {{ display:grid; grid-template-columns:1fr 1fr; gap:28px 40px }}
.notes h3 {{ font-size:22px; text-transform:uppercase; margin-bottom:8px }}
.notes p,.notes li {{ color:var(--ink-2); font-size:15px; max-width:62ch }}
.notes ul {{ margin:0; padding-left:18px; display:flex; flex-direction:column; gap:6px }}
.foot {{ text-align:center; font-size:13px; color:var(--ink-3) }}
@media (max-width:900px) {{ .g4 {{ grid-template-columns:repeat(2,minmax(0,1fr)) }} .g3 {{ grid-template-columns:repeat(2,minmax(0,1fr)) }} .filters {{ grid-template-columns:1fr 1fr }} .filters input {{ grid-column:1/-1 }} }}
@media (max-width:640px) {{
  .wrap {{ gap:44px; padding-block:28px 56px }}
  .stats {{ grid-template-columns:1fr 1fr }} .stat:nth-child(3) {{ border-left:0 }} .stat:nth-child(n+3) {{ border-top:1px solid var(--line) }}
  .cta,.howto,.notes {{ grid-template-columns:1fr }}
  .g3,.g4 {{ grid-template-columns:1fr 1fr; gap:10px }}
  .bib-num {{ font-size:52px }} .bib-note {{ display:none }} .acts {{ grid-template-columns:1fr; }}
  .extras {{ grid-template-columns:1fr !important }} .extra .acts {{ grid-template-columns:repeat(3,minmax(0,1fr)) }}
  .mbar {{ height:110px }}
  .row {{ grid-template-columns:auto 1fr; gap:4px 10px }} .row .nm {{ grid-column:1/-1 }} .row .pf {{ grid-column:1/-1; text-align:left }} .row .chip {{ justify-self:start; min-width:64px }}
  .urlrow {{ flex-direction:column }}
}}
@media (prefers-reduced-motion:no-preference) {{ .btn,.row,.cta a {{ transition:background-color .12s,border-color .12s,filter .12s }} }}
</style>

<div class="wrap">
  <header class="mast">
    <p class="eyebrow" lang="ja">日本のランニング大会カレンダー</p>
    <h1>Japan Running <b>2027</b></h1>
    <p class="lede">Marathons, halves, trail, ultra and ekiden from Hokkaido to Okinawa, as calendars you can subscribe to in Google Calendar or Apple Calendar.</p>
    <div class="courseline" role="presentation"></div>
    <div class="stats">
      <div class="stat"><b>{n_conf}</b><span>confirmed races</span></div>
      <div class="stat"><b>{n_fc}</b><span>forecast, date not announced</span></div>
      <div class="stat"><b>{PM['prefs_all']}</b><span>prefectures, forecast included</span></div>
      <div class="stat"><b>{meta['raw_listings']:,}</b><span>listings read from 9 sources</span></div>
    </div>
  </header>

  <section class="hero" aria-labelledby="h-all">
    <p class="eyebrow">The one link</p>
    <h2 id="h-all">Every confirmed race in one calendar</h2>
    <p class="sub">{n_conf} races from 1 January to 31 December 2027. Each entry carries distances, start time, venue, entry window and links to the official site. All-day events, so nothing blocks your schedule.</p>
    <div class="cta">
      <a href="{esc(google(hero))}" target="_blank" rel="noopener">Add to Google Calendar</a>
      <a class="alt" href="{esc(webcal(hero))}">Add to Apple Calendar</a>
    </div>
    <div class="urlrow">
      <code id="hero-url">{esc(https(hero))}</code>
      <button class="btn" type="button" data-copy="{esc(https(hero))}" style="min-width:110px">Copy link</button>
    </div>
    <div class="howto">
      <p><b>Google.</b> The button opens Google Calendar on the web and asks to add the calendar. If it does not, go to Other calendars → + → From URL and paste the link. It then shows up in the phone app as well.</p>
      <p><b>Apple.</b> If the button does nothing here, copy the link. On a Mac: Calendar → File → New Calendar Subscription. On iPhone: Settings → Apps → Calendar → Calendar Accounts → Add Account → Other → Add Subscribed Calendar.</p>
    </div>
  </section>

  <section class="sec" aria-labelledby="h-months">
    <div class="sec-head">
      <p class="eyebrow">Checked {M.CHECKED}</p>
      <h2 id="h-months">The year at a glance</h2>
      <p>Spring races have published their dates and entries are open. Most autumn races have not, so they sit in a separate forecast calendar until they do.</p>
    </div>
    <div class="months" role="img" aria-label="Races per month: confirmed and forecast">{''.join(cols)}</div>
    <div class="legend"><span><i></i>Confirmed date</span><span><i class="h"></i>Forecast from the 2026 edition</span></div>
  </section>

  <section class="sec" aria-labelledby="h-disc">
    <div class="sec-head">
      <p class="eyebrow">Pick your distance</p>
      <h2 id="h-disc">Eight calendars by discipline</h2>
      <p>Each race sits in exactly one of these, filed under its longest distance. Subscribe to any mix without duplicates and give each its own colour.</p>
    </div>
    <div class="grid g4">{''.join(bibs)}</div>
  </section>

  <section class="sec" aria-labelledby="h-reg">
    <div class="sec-head">
      <p class="eyebrow">Pick your region</p>
      <h2 id="h-reg">Six calendars by region</h2>
      <p>The same confirmed races, split by where they are run.</p>
    </div>
    <div class="grid g3">{''.join(regs)}</div>
  </section>

  <section class="sec" aria-labelledby="h-extra">
    <div class="sec-head">
      <p class="eyebrow">Optional</p>
      <h2 id="h-extra">Three more calendars</h2>
    </div>
    <div class="grid g3 extras">
      <article class="extra"><h3>Forecast</h3><p>{n_fc} races held in 2026 with no 2027 date yet, placed on the day their usual pattern predicts. Titles start with ≈ and every entry is marked tentative. The rule was right for {PM['hit']}% of races that have already announced.</p><p class="meta">{FE['feeds/forecast.ics']['events']} entries · {kb('feeds/forecast.ics')}</p>{actions('feeds/forecast.ics')}</article>
      <article class="extra"><h3>Training sessions</h3><p>{n_tr} group practice runs, course previews and clinics listed on e-moshicom and Sports Entry. Mostly Tokyo and Osaka. Kept apart so the race calendars stay clean.</p><p class="meta">{FE['feeds/training.ics']['events']} entries · {kb('feeds/training.ics')}</p>{actions('feeds/training.ics')}</article>
      <article class="extra"><h3>Everything, full detail</h3><p>All {n_conf} confirmed races with fees, capacity, time limits and organiser on every entry. At {FE['feeds/all-detailed.ics']['bytes']/1048576:.1f} MB it suits Apple Calendar; Google may refuse a feed this large.</p><p class="meta">{FE['feeds/all-detailed.ics']['events']} entries · {kb('feeds/all-detailed.ics')}</p>{actions('feeds/all-detailed.ics')}</article>
    </div>
  </section>

  <section class="sec" aria-labelledby="h-browse">
    <div class="sec-head">
      <p class="eyebrow">Look before you subscribe</p>
      <h2 id="h-browse">Find a race</h2>
      <p>Search by name in Japanese, or by prefecture in English. Each row opens the official site or the entry page.</p>
    </div>
    <div class="filters">
      <input id="q" type="search" placeholder="Search: 東京, Kyoto, トレイル, 100km …" autocomplete="off" aria-label="Search races">
      <select id="f-month" aria-label="Month"><option value="">All months</option>{''.join(f'<option value="{m:02d}">{M.MO[m]} 2027</option>' for m in range(1,13))}</select>
      <select id="f-cat" aria-label="Discipline"><option value="">All disciplines</option>{catopts}</select>
      <select id="f-pref" aria-label="Prefecture"><option value="">All prefectures</option></select>
    </div>
    <div class="toggles">
      <span id="count" aria-live="polite">Loading the race list…</span>
      <label><input id="f-fc" type="checkbox"> Include forecast entries</label>
    </div>
    <div class="rows" id="rows"><p class="empty">Loading {n_conf + n_fc:,} entries…</p></div>
    <button class="btn more" id="more" type="button" hidden>Show 60 more</button>
  </section>

  <section class="sec" aria-labelledby="h-notes">
    <div class="sec-head"><h2 id="h-notes">How this was put together</h2></div>
    <div class="notes">
      <div><h3>Sources</h3><ul>
        <li>Entry sites: RUNNET, Sports Entry, e-moshicom, LAWSON DO! SPORTS, JTB Sports Station.</li>
        <li>Calendars: the JAAF competition calendar, AIMS, TrailRunner.jp and RunDida. Hakone Ekiden comes from its organiser.</li>
        <li>The same race is often listed on three or four sites and once per entry category. {meta['raw_listings']:,} listings merged into {n_conf} races.</li>
      </ul></div>
      <div><h3>What is not here</h3><ul>
        <li>Walking events, virtual runs, triathlon, general track and field meets and races outside Japan.</li>
        <li>Races announced only on a town or club website. No list like this is complete.</li>
        <li>Dates, fees and entry windows change. Check the official site before you pay or book travel.</li>
      </ul></div>
    </div>
  </section>
  <p class="foot">Race names are shown as the organiser writes them. Data read on {M.CHECKED}.</p>
</div>

<script>
(function(){{
  var CAT={json.dumps({k:v['label'] for k,v in M.FEEDS.items()})};
  var WD=['Sun','Mon','Tue','Wed','Thu','Fri','Sat'], MO=['','Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
  var data=[], shown=60, STEP=60;
  var $=function(id){{return document.getElementById(id)}};
  document.addEventListener('click',function(ev){{
    var b=ev.target.closest('[data-copy]'); if(!b) return;
    var text=b.getAttribute('data-copy'), old=b.textContent;
    var done=function(){{ b.textContent='Copied'; b.classList.add('done'); setTimeout(function(){{b.textContent=old;b.classList.remove('done')}},1600) }};
    var fallback=function(){{ var code=$('hero-url'); var r=document.createRange(); var t=document.createElement('span'); t.textContent=text; t.style.cssText='position:fixed;left:-9999px'; document.body.appendChild(t); r.selectNodeContents(t); var s=getSelection(); s.removeAllRanges(); s.addRange(r); try{{document.execCommand('copy'); done()}}catch(e){{b.textContent='Select and copy'}} s.removeAllRanges(); t.remove() }};
    if(navigator.clipboard&&navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(done,fallback); else fallback();
  }});
  function esc(s){{return String(s).replace(/[&<>"]/g,function(c){{return {{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]}})}}
  function fmt(s,e){{ var a=new Date(s+'T00:00:00'); var t=a.getDate()+' '+MO[a.getMonth()+1]; if(e&&e!==s){{var b=new Date(e+'T00:00:00'); t+='–'+b.getDate()+(b.getMonth()!==a.getMonth()?' '+MO[b.getMonth()+1]:'')}} return t+'<small>'+WD[a.getDay()]+'</small>' }}
  function match(){{
    var q=$('q').value.trim().toLowerCase(), m=$('f-month').value, c=$('f-cat').value, p=$('f-pref').value, fc=$('f-fc').checked;
    return data.filter(function(r){{
      if(r.k==='f'&&!fc) return false;
      if(m&&r.s.slice(5,7)!==m) return false;
      if(c&&r.c!==c) return false;
      if(p&&r.p!==p) return false;
      if(q&&r._h.indexOf(q)<0) return false;
      return true }});
  }}
  function render(){{
    var list=match(), out=[], n=Math.min(shown,list.length);
    for(var i=0;i<n;i++){{ var r=list[i];
      var st=r.o==='open'?'<span class="st-open">entry open</span>':r.o==='closed'?'entry closed':r.o==='upcoming'?'entry opens soon':(r.k==='f'?'forecast':'');
      var meta=[r.d,st].filter(Boolean).join(' · ');
      out.push('<a class="row'+(r.k==='f'?' fc':'')+'" href="'+esc(r.u||'#')+'" target="_blank" rel="noopener"><span class="dt">'+fmt(r.s,r.e)+'</span><span class="chip" style="--band:var(--c-'+(r.k==='f'?'forecast':r.c)+')">'+esc(r.t)+'</span><span class="nm"><b lang="ja">'+esc(r.n)+'</b>'+(meta?'<small>'+meta+'</small>':'')+'</span><span class="pf">'+esc(r.p||'Japan')+(r.j?'<small lang="ja">'+esc(r.j)+'</small>':'')+'</span></a>') }}
    $('rows').innerHTML=out.join('')||'<p class="empty">No races match. Try a shorter search or clear a filter.</p>';
    $('count').textContent=list.length?('Showing '+n+' of '+list.length.toLocaleString()+' races'):'0 races';
    $('more').hidden=n>=list.length;
  }}
  ['q','f-month','f-cat','f-pref','f-fc'].forEach(function(id){{ $(id).addEventListener(id==='q'?'input':'change',function(){{shown=STEP;render()}}) }});
  $('more').addEventListener('click',function(){{shown+=STEP;render()}});
  fetch('events.min.json').then(function(r){{ if(!r.ok) throw new Error(r.status); return r.json() }}).then(function(rows){{
    data=rows; var prefs={{}};
    rows.forEach(function(r){{ r._h=(r.n+' '+r.p+' '+r.j+' '+r.t+' '+(CAT[r.c]||'')+' '+r.d).toLowerCase(); if(r.p&&r.k==='r') prefs[r.p]=(prefs[r.p]||0)+1 }});
    var sel=$('f-pref'); Object.keys(prefs).sort().forEach(function(p){{ var o=document.createElement('option'); o.value=p; o.textContent=p+' ('+prefs[p]+')'; sel.appendChild(o) }});
    render();
  }}).catch(function(){{ $('rows').innerHTML='<p class="empty">The race list could not be loaded here. The calendar links above still work.</p>'; $('count').textContent='' }});
}})();
</script>
'''
open(S+"/artifact/japan-running-2027.html","w",encoding='utf-8').write(PAGE)
import shutil; shutil.copy(S+"/out/site/events.min.json",S+"/artifact/events.min.json")
standalone='<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n<style>body{margin:0}[hidden]{display:none!important}img{max-width:100%}</style>\n'+PAGE.replace('<meta name="claude:viewport-fit-sides" content="cover">\n','').replace('</style>\n\n<div class="wrap">','</style>\n</head>\n<body>\n<div class="wrap">',1)+'</body>\n</html>\n'
open(S+"/out/site/index.html","w",encoding='utf-8').write(standalone)
print(len(PAGE),len(standalone))
