import os
# Filter -> classify -> de-duplicate -> events.json
import sys, json, re, unicodedata, datetime as dt, hashlib
from collections import Counter, defaultdict
from difflib import SequenceMatcher
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import load
from load import S, PREF_EN, PREF_REGION, find_pref, one
YEAR=2027
SRC_PRI=["runnet","sportsentry","moshicom","ltike","trailrunner","jtb","jaaf","rundida","aims"]
SRC_LABEL={"runnet":"RUNNET","sportsentry":"Sports Entry","moshicom":"e-moshicom","ltike":"LAWSON DO! SPORTS","trailrunner":"TrailRunner.jp","jtb":"JTB Sports Station","jaaf":"JAAF","rundida":"RunDida","aims":"AIMS"}
AIMS_ALIAS={'Gifu Half':'ぎふ清流ハーフマラソン','KIX Senshu':'泉州国際マラソン','Kitakyushu':'北九州マラソン','Kyoto Marathon':'京都マラソン','Lake Saroma':'サロマ湖100kmウルトラマラソン','Nagano Marathon':'長野マラソン','Nagoya Women':'名古屋ウィメンズマラソン','Ohme':'青梅マラソン','Osaka Half':'大阪ハーフマラソン','Osaka Marathon':'大阪マラソン','Osaka Women':'大阪国際女子マラソン','Tokushima':'とくしまマラソン','Beppu':'別府大分毎日マラソン','Ehime':'愛媛マラソン','Kagawa Marugame':'香川丸亀国際ハーフマラソン','Tokyo Marathon':'東京マラソン','Kobe':'神戸マラソン','Hokkaido':'北海道マラソン','Kanazawa':'金沢マラソン','Okayama':'おかやまマラソン','Shizuoka':'静岡マラソン','Saitama':'さいたまマラソン','Sendai':'仙台国際ハーフマラソン','Yokohama':'横浜マラソン','Fukuoka':'福岡国際マラソン','Hofu':'防府読売マラソン'}
AIMS_PREF={'ぎふ清流ハーフマラソン':'岐阜県','泉州国際マラソン':'大阪府','北九州マラソン':'福岡県','京都マラソン':'京都府','サロマ湖100kmウルトラマラソン':'北海道','長野マラソン':'長野県','名古屋ウィメンズマラソン':'愛知県','青梅マラソン':'東京都','大阪ハーフマラソン':'大阪府','大阪マラソン':'大阪府','大阪国際女子マラソン':'大阪府','とくしまマラソン':'徳島県'}
CITY_PREF={'Ibusuki':'鹿児島県','Ishigaki':'沖縄県','Hitachinaka':'茨城県','Matsuyama':'愛媛県','Oita':'大分県','Saitama':'埼玉県','Kyoto':'京都府','Kitakyushu':'福岡県','Kochi':'高知県','Kumamoto':'熊本県','Osaka':'大阪府','Kagoshima':'鹿児島県','Tokyo':'東京都','Tamba-Sasayama':'兵庫県','Shizuoka':'静岡県','Tokushima':'徳島県','Otsu':'滋賀県','Tottori':'鳥取県','Nagoya':'愛知県','Saga':'佐賀県','Takamatsu':'香川県','Fukui':'福井県','Tsuchiura':'茨城県','Nagano':'長野県','Sapporo':'北海道','Kobe':'兵庫県','Yokohama':'神奈川県','Kanazawa':'石川県','Okayama':'岡山県','Fukuoka':'福岡県','Toyama':'富山県','Niigata':'新潟県','Sendai':'宮城県','Naha':'沖縄県','Nara':'奈良県','Hofu':'山口県','Miyazaki':'宮崎県','Hakodate':'北海道','Mito':'茨城県','Matsumoto':'長野県','Gifu':'岐阜県','Himeji':'兵庫県','Shimonoseki':'山口県','Oiso':'神奈川県','Fujikawaguchiko':'山梨県','Kanazawa':'石川県','Chiba':'千葉県','Kisarazu':'千葉県','Morioka':'岩手県','Yamagata':'山形県','Akita':'秋田県','Aomori':'青森県','Hiroshima':'広島県','Matsue':'島根県','Ichinoseki':'岩手県'}

def nfkc(s): return unicodedata.normalize('NFKC',s or '')
ADMIN_BR=r'メディカル|ペーサー|開催|計測|チップ|Tシャツ|記念品|グッズ|支払|エントリー|枠|募集|受付|早割|割引|限定|先行|追加|申込|公認|ペア|団体|個人|一般|抽選|先着|優先|クーポン|特典|プラン|キャンセル|登録者|リピーター|期|次|納税|チャリティ|寄付|協賛|招待|ツアー|宿泊|市民|町民|県民|村民|区民|会員|メンバー|学生|無料|当日|事前|直前|レイト|再|New|NEW|新|PR|注目|初開催|開催決定|募集中|残り|〆切|締切|延長|満員|定員'
def display_name(n):
    s=nfkc(n)
    def _br(m):
        if not re.search(ADMIN_BR,m.group(0)): return m.group(0)
        keep=[t for t in re.split(r'[\s　]+',m.group(1)) if t and not re.search(ADMIN_BR,t) and re.search(r'[0-9A-Za-zぁ-んァ-ヶ一-龥]',t)]
        return '【'+' '.join(keep)+'】' if keep else ''
    s=re.sub(r'【([^】]*)】',_br,s)
    s=re.sub(r'[\[［][^\]］]*[\]］]',lambda m: '' if re.search(ADMIN_BR,m.group(0)) else m.group(0),s)
    s=re.sub(r'[（(][^（）()]*(?:エントリー|枠|早割|割引|早期|ふるさと納税|受付|募集)[^（）()]*[）)]','',s)
    s=re.sub(r'(?:レイト|直前|二次|三次|2次|3次|追加|早割|一次|1次|先行|一般|通常|早期)\s*エントリー','',s)
    s=re.sub(r'^\s*(?:早割|早期割引)[・･\s]*','',s)
    s=re.sub(r'^\s*※\S+\s+','',s)
    s=re.sub(r'^\s*【[^】0-9]{1,5}】\s*','',s)                                   # leading 【東京】 style place marker
    s=re.sub(r'\s*[|｜]\s*[^|｜]*(?:マラソン大会|公認|のマラソン)[^|｜]*$','',s)      # marketing tagline after a pipe
    s=re.sub(r'\s+[-–]\s+[^-–]*\d\s*km.*$','',s,flags=re.I)                         # trailing "- 31.6km/21km -"
    s=re.sub(r'【[^0-9A-Za-zぁ-んァ-ヶ一-龥】]*】','',s); s=re.sub(r'^[★☆◆■●◎▼▲]+\s*','',s); s=re.sub(r'\s*※.*$','',s)
    s=re.sub(r'^\d{1,2}月\d{1,2}日\s+','',s)
    s=re.sub(r'\d{1,2}/\d{1,2}\s*[(（][月火水木金土日祝・]+[)）]\s*','',s)
    s=re.sub(r'(?:20\d\d年)?\d{1,2}月\d{1,2}日\s*[(（][^)）]{1,4}[)）]','',s)
    s=re.sub(r'\\?ランナー募集[!！]*|参加者募集中?[!！]*','',s)
    s=re.sub(r'【[^0-9A-Za-zぁ-んァ-ヶ一-龥】]*】','',s)
    s=re.sub(r'[\s　]+',' ',s).strip(' -・･/|｜~〜@＠')
    s=re.sub(r'\s*[-–~〜]\s*$','',s)
    return s or nfkc(n)
def norm(n):
    s=display_name(n).lower()
    s=re.sub(r'【[^】]*】|\[[^\]]*\]|<[^>]*>|〈[^〉]*〉|《[^》]*》','',s)
    s=re.sub(r'[（(][^（）()]*[）)]','',s)
    s=re.sub(r'兼\s.*$','',s)
    s=re.sub(r'第\s*\d+\s*回|\d+\s*(?:st|nd|rd|th)\b|20\d\d年?度?|令和\s*\d+\s*年度?|r\d+年度?|vol\.?\s*\d+|#\d+','',s)
    s=re.sub(r'第\s*\d+\s*戦|grand\s*prix|グランプリ','gp' ,s) if False else re.sub(r'grand\s*prix|グランプリ','gp',re.sub(r'第\s*\d+\s*戦|シーズン|season','',s))
    s=re.sub(r'presents|記念|大会|エントリー|レース|ランニング|\bin\b','',s)
    s=re.sub(r'マラソン','ﾏ',s)
    s=re.sub(r'[^0-9a-zぁ-んァ-ヶｦ-ﾟ一-龥々ー]','',s)
    return s
def sim(a,b):
    if not a or not b: return 0.0
    if a==b: return 1.0
    sh,lg=(a,b) if len(a)<=len(b) else (b,a)
    if sh in lg and ((len(sh)>=5 and len(sh)/len(lg)>=0.5) or (len(sh)>=8 and len(sh)/len(lg)>=0.33)): return 0.95
    return SequenceMatcher(None,a,b).ratio()

# ---------- keyword sets ----------
DROP_KW=r'ライド|グラベル|ペースランナー公募|ペーサー募集|ペーサー大募集|公募|ボランティア|駐車|荷物預|シャワー利用|宿泊プラン|宿泊予約|応援ツアー|ツアー参加|Tシャツ|グッズ|会員募集|入会|年会費|回数券|オンライン|バーチャル|ONLINE|Online|VIRTUAL|Virtual|リモート|説明会|スキーマラソン|スキー(?!場)|スノーシュー|ノルディックウォーク|サイクリング|ロングライド|スイム|アクアスロン|トライアスロン|デュアスロン|ヨガ|ピラティス|競歩|パス購入|サウナ|協賛|出店者|スタッフ募集|審判|応援バス|バスツアー|パック旅行|旅行|前夜祭のみ|レンタル|写真|フォト'
WALK_KW=r'ウォーク|ウオーク|ウォーキング|ウオーキング|ハイキング|登山(?!競走|マラソン)|トレッキング|散策|さんぽ|散歩'
RUN_KW=r'マラソン|ラン|RUN|Run|run|駅伝|レース|走|ジョグ|マラニック|トレイル'
PRACTICE_KW=r'集団走|初詣ラン|走り初め|目標宣言|と行く|と走ろう|各駅巡り|パンRUN|Morning RUN|モーニングラン|シューズトライアル|試し履き|練習会|試走|講習|クリニック|教室|レッスン|セミナー|合宿|ペース走|ビルドアップ|LSD|インターバル|朝練|夜練|昼練|練習|トレーニング|塾|講座|体験会|体験ラン|ワークショップ|Workshop|パーソナル|キャンプ|スクール|アカデミー|レクチャー|ランニングクラブ|定期ラン|グループラン|ゆるラン|ツアー|走り込み|距離走|変化走|峠走|坂道|ドリル|フォーム|測定|ボディチェック|会員|メンバー|プロジェクト|Program|プログラム|通期|単発|月会費|チケット|勉強会|座談会|交流会|懇親会|忘年会|新年会|打ち上げ|お花見ラン|観光ラン|街ラン|マラニック部|ラン部|RC\b|巡走|名所巡り|巡りラン|七福神|初詣ラン|ご来光|山手線1周|ゲートブリッジ|スカイツリーラン|レインボーブリッジ|初日の出ラン'
TRAIL_KW=r'修行走|トレイル|トレラン|[Tt][Rr][Aa][Ii][Ll]|スカイラン|スカイレース|[Ss][Kk][Yy]\s?[Rr]|登山競走|登山マラソン|山岳|バーティカル|VERTICAL|Vertical|\bVK\b|マウンテン|[Mm]ountain|クロスマウンテン|ロゲイニング|ロゲ|[Rr]ogain|OMM|オリエンテーリング|フォトロゲ|山頂|アルプス|峠マラソン?(?!走)|STEEP|ヒルクライムラン|階段|ステアクライミング|垂直|カニクロス|原始林|森林(?!公園)|古道'
EKIDEN_KW=r'駅伝|[Ee][Kk][Ii][Dd][Ee][Nn]|リレーマラソン|リレマラ|リレーラン|たすき|タスキ|RELAY|Relay|時間リレー|耐久リレー|リレーカーニバル'
TRACK_KW=r'記録会|タイムトライアル|\bTT\b|トラックレース|トラック|[1-9]0{3,4}\s?m\b|[13]500\s?m|競技会|ディスタンス|中長距離|ゴールデンゲームズ|チャレンジレーザーラン|スプリント'
XC_KW=r'クロスカントリー|クロカン|[Cc]ross\s?[Cc]ountry'
ULTRA_KW=r'ウルトラ|うるとら|[Uu][Ll][Tt][Rr][Aa]|100\s?(?:km|キロ|K\b|マイル|mile)|24時間|12時間走|6時間走|時間走|ジャーニーラン|百キロ'
JAAF_KEEP=r'駅伝|マラソン|ハーフ|クロスカントリー|ロードレース|中長距離|ゴールデンゲームズ|ディスタンス|MGC|10000m'
JAAF_ABROAD=r'揚州|北京|アモイ|クラーク|チャンディガール|木浦|重慶'

def distances(r):
    """km values + hour values gathered from event names, ticket names and the race name."""
    en=lambda t: re.sub(r'^\s*\d{1,2}\s*(?:[)）]|[.．](?!\d))\s*','',nfkc(re.sub('[\u2460-\u2473\u3251-\u325f]',' ',t or '')))
    src=[en(e) for e in r['events']]+[en(t) for t in r['extra'].get('tickets',[])]+[en(r['name'])]
    if r['src'] in ('jaaf','aims','rundida') and (('マラソン' in r['name'] and not re.search(r'ハーフ|クロス|駅伝',r['name'])) or r['name'].strip()=='MGC'): src.append('フルマラソン')
    if r['src']=='jaaf' and '山陽女子ロードレース' in r['name']: src.append('ハーフマラソン 10km')
    if r['src']=='trailrunner': src.append(nfkc(r['extra'].get('dist_note','')))
    km=[];hrs=[]
    for i,t in enumerate(src):
        loose=(r['src']=='moshicom' and i<len(r['events']))   # moshicom's ticked 種目 boxes are unreliable
        if re.search(r'フルマラソン|フル\b|フル(?=[^ー]|$)|42\.195|full',t,re.I) and not loose: km.append(42.195)
        if re.search(r'ハーフ|half|21\.0975',t,re.I) and not loose: km.append(21.0975)
        for m in re.finditer(r'(\d+(?:\.\d+)?)\s*(?:km|キロ|k(?![a-z])|K(?![a-zA-Z]))',t,re.I):
            v=float(m.group(1))
            if 0.3<=v<=600: km.append(v)
        for m in re.finditer(r'(\d+(?:\.\d+)?)\s*(?:マイル|mile|mi(?![a-z]))',t,re.I):
            v=float(m.group(1))*1.609
            if 0.3<=v<=600: km.append(round(v,1))
        for m in re.finditer(r'(\d+)\s*時間',t):
            if '制限' not in t and int(m.group(1))<=72: hrs.append(int(m.group(1)))
    loose_ev=set(r['events']) if r['src']=='moshicom' else set()
    return km,hrs,loose_ev

def classify(r):
    n=nfkc(r['name']); evs=" ".join(nfkc(e) for e in r['events']); tk=" ".join(nfkc(t) for t in r['extra'].get('tickets',[]))
    km,hrs,loose=distances(r)
    mx=max(km) if km else 0
    # discipline
    if r['sport'] in('trail','rogaine') or re.search(TRAIL_KW,n) or 'トレイルラン・山岳' in evs: cat='trail'
    elif re.search(r'駅伝|[Ee][Kk][Ii][Dd][Ee][Nn]',n): cat='ekiden'
    elif re.search(EKIDEN_KW,n) and not re.search(r'フルマラソン|ハーフマラソン',n): cat='ekiden'
    elif re.search(XC_KW,n): cat='track'
    elif (r['sport']=='track' and not re.search(r'ロードレース|マラソン|ラン\b',n)) or re.search(TRACK_KW,n): cat='track'
    elif mx>=45 or re.search(ULTRA_KW,n) or (hrs and max(hrs)>=6 and not km) or 'ウルトラマラソン' in evs: cat='ultra'
    elif any(41<=k<=43.5 for k in km) or (not km and 'フル' in loose and re.search(r'フルマラソン|42',n+tk)): cat='marathon'
    elif any(20<=k<=22.5 for k in km): cat='half'
    else: cat='road'
    if cat=='ekiden' and r['src']!='jaaf' and re.search(r'マラソン',n) and not re.search(EKIDEN_KW,n): cat='road'
    # tag
    if cat=='marathon': tag='FULL'
    elif cat=='half': tag='HALF'
    elif cat=='ultra': tag='ULTRA'
    elif cat=='trail': tag='TRAIL'
    elif cat=='ekiden': tag='EKIDEN' if re.search(r'駅伝|[Ee][Kk][Ii][Dd][Ee][Nn]',n) else 'RELAY'
    elif cat=='track': tag='XC' if re.search(XC_KW,n) else 'TRACK'
    else:
        if mx>=25: tag='30K'
        elif 12<=mx<25: tag=f"{int(round(mx))}K"
        elif 8<=mx<12: tag='10K'
        elif 4<=mx<8: tag='5K'
        else: tag='RUN'
    return cat,tag,sorted(set(round(k,1) for k in km),reverse=True),sorted(set(hrs),reverse=True)

def triage(r):
    """returns 'race' | 'practice' | None(drop) and a reason."""
    n=nfkc(r['name'])
    a,b=r['start'],r['end'] or r['start']
    if not a: return None,'no date'
    if not (a.year==YEAR or (b.year==YEAR and (b-a).days<=3)): return None,'not 2027'
    if (b-a).days>9: return None,'long program'
    if r['sport'] in ('walk','triathlon','bike'): return None,'other sport'
    if r['src']=='jaaf':
        if re.search(JAAF_ABROAD,n+r['extra'].get('jaaf_venue','')) or r['extra'].get('jaaf_venue','').split('・')[0] in ('中国','韓国','インド','フィリピン'): return None,'abroad'
        if '競歩' in n and not re.search(r'マラソン(?!競歩)',n.replace('マラソン競歩','')): return None,'race walk'
        if not re.search(JAAF_KEEP,n): return None,'track & field meet'
        return 'race',''
    if re.search(r'メンバー追加|追加メンバー|メンバー登録|メンバー変更|追加申込|オプション申込|参加案内|駐車券',n): return None,'not a race listing'
    if r['extra'].get('place','').startswith('海外') or (r['pref'] and r['pref'] not in PREF_EN): return None,'abroad'
    if re.search(DROP_KW,n) and re.search(DROP_KW,display_name(n)+' '+(''.join(re.findall(r'ボランティア|駐車|バス|オンライン|バーチャル|ONLINE|Online',n)))): return None,'not a race listing'
    if re.search(WALK_KW,n) and not re.search(RUN_KW,re.sub(WALK_KW,'',n)): return None,'walk'
    kinds=set(r['extra'].get('kinds',[]))
    if r['src']=='moshicom':
        if kinds & {'バーチャル・オンライン','ボランティア募集','商品','グッズ販売','駐車場利用募集'}: return None,'moshicom non-event type'
        prac=bool(kinds & {'練習会','講習会・セミナー','ツアー・合宿'})
        if re.search(PRACTICE_KW,n) and not re.search(r'マラソン大会|駅伝|ロードレース|記録会|選手権|カップ|CUP|Cup|レース(?!ペース)',n): return 'practice','keyword'
        if '大会' in kinds: return 'race',''
        if prac: return 'practice','type'
        if kinds and kinds<={'交流会・打ち上げ','メーカーイベント','その他'} and not re.search(r'マラソン|駅伝|レース|ロードレース|ラン\b|RUN',n): return None,'social'
        return 'race',''
    if re.search(r'練習会|試走会|講習会|クリニック|ランニング教室|セミナー|合宿',n) and not re.search(r'マラソン大会|駅伝|ロードレース|記録会|レース',n): return 'practice','keyword'
    if r['src'] in ('sportsentry','ltike','jtb') and re.search(PRACTICE_KW,n) and not re.search(r'大会|駅伝|ロードレース|記録会|選手権|カップ|CUP|Cup|レース(?!ペース)',n): return 'practice','keyword'
    if 'ランイベント・練習会' in r['events'] and (len(r['events'])==1 or not re.search(r'大会|マラソン|駅伝|レース|カップ|CUP',n)): return 'practice','type'
    if r['src']=='sportsentry' and re.search(r'交流会|絶品|ツアー',n) and not re.search(r'大会|マラソン|駅伝|レース',n): return 'practice','keyword'
    return 'race',''

def merge_groups(recs):
    """Union-find within each start date."""
    by=defaultdict(list)
    for i,r in enumerate(recs):
        d=r['start']; e=min(r['end'] or d, d+dt.timedelta(days=9))
        while d<=e: by[d].append(i); d+=dt.timedelta(days=1)
    eds=[set(int(v) for v in re.findall(r'第\s*(\d+)\s*回',nfkc(r['name'])))|set(int(v) for v in re.findall(r'\b(\d+)(?:st|nd|rd|th)\b',nfkc(r['name']))) for r in recs]
    rel=[bool(re.search(r'駅伝|リレー|[Ee][Kk][Ii][Dd][Ee][Nn]',display_name(r['name']))) for r in recs]
    raw=[re.sub(r'\s+','',nfkc(r['name'])) for r in recs]; disp=[re.sub(r'\s+','',display_name(r['name'])) for r in recs]
    parent=list(range(len(recs)))
    def find(x):
        while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
        return x
    def host(u):
        m=re.match(r'https?://(?:www\.)?([^/]+)(/[^?#]*)?',u or ''); 
        return (m.group(1).lower(),(m.group(2) or '/').rstrip('/')) if m else None
    for d,idx in by.items():
        for a in range(len(idx)):
            for b in range(a+1,len(idx)):
                i,j=idx[a],idx[b]; x,y=recs[i],recs[j]
                if x['pref'] and y['pref'] and x['pref']!=y['pref']:
                    px=set(x['extra'].get('prefs',[x['pref']])); py=set(y['extra'].get('prefs',[y['pref']]))
                    if not (px&py): continue
                if eds[i] and eds[j] and not (eds[i]&eds[j]): continue   # different edition numbers = different events
                if rel[i]!=rel[j]: continue                              # a relay/ekiden is never the same listing as the solo race
                s=sim(x['_n'],y['_n'])
                if x['src']!=y['src'] and ((len(disp[i])>=10 and disp[i] in raw[j]) or (len(disp[j])>=10 and disp[j] in raw[i])): s=1.0
                if x['start']!=y['start'] and s<0.9: continue       # overlapping but different days: only near-identical names
                if x['src']==y['src'] and s<0.999: continue          # one registry listing two different names = two events
                ok=s>=0.86
                if not ok and s>=0.55:
                    hx,hy=host(x['official']),host(y['official'])
                    if hx and hy and hx==hy and hx[1] not in ('',) and len(hx[1])>1: ok=True      # same official page, similar name
                    elif hx and hy and hx[0]==hy[0] and s>=0.72: ok=True
                if not ok and s>=0.74 and x['venue'] and y['venue'] and sim(nfkc(x['venue']),nfkc(y['venue']))>=0.8: ok=True
                if ok:
                    ri,rj=find(i),find(j)
                    if ri!=rj: parent[rj]=ri
    groups=defaultdict(list)
    for i in range(len(recs)): groups[find(i)].append(recs[i])
    return list(groups.values())

def first(group,key,test=bool):
    for r in group:
        v=r.get(key)
        if test(v): return v
    return type(group[0].get(key))() if group[0].get(key) is not None else None

def build():
    raw=load.load_all()
    # resolve english-only sources
    for r in raw:
        if r['src']=='aims':
            for k,v in AIMS_ALIAS.items():
                if k in r['name']: r['extra']['en_name']=r['name']; r['name']=v; r['pref']=AIMS_PREF.get(v,''); break
        if r['src']=='rundida' and not r['pref']: r['pref']=CITY_PREF.get(r['extra'].get('city_en',''),'')
        if find_pref(r.get('city','')): r['city']=''
    stats=Counter(); dropped=[]; races=[]; practice=[]
    for r in raw:
        k,why=triage(r)
        stats[(r['src'],k or 'drop:'+why)]+=1
        if k is None:
            if why not in('not 2027','no date'): dropped.append((r['src'],why,r['name'],str(r['start'])))
            continue
        r['_n']=norm(r['name'])
        (races if k=='race' else practice).append(r)
    out=[]
    for bucket,kind in ((races,'race'),(practice,'practice')):
        for g in merge_groups(bucket):
            g.sort(key=lambda r:(SRC_PRI.index(r['src']),-((r['end'] or r['start'])-r['start']).days,-len(r['events']),len(r['name'])))
            p=g[0]
            cats=[classify(r) for r in g]
            # prefer a classification that actually found distances, by source priority
            best=next((c for c in cats if c[2] or c[3]),cats[0])
            order=['trail','ekiden','track','ultra','marathon','half','road']
            catset=[c[0] for c in cats]
            cat=best[0]
            for special in ('ekiden','track'):
                if catset.count(special)*2>len(catset): cat=special
            if 'trail' in catset and (catset.count('trail')*2>len(catset) or any(r['src']=='trailrunner' or r['sport']=='trail' for r in g)): cat='trail'
            if cat not in ('trail','ekiden','track'):
                allkm=sorted({k for c in cats for k in c[2]},reverse=True)
                if any(c[0]=='ultra' for c in cats): cat='ultra'
                elif any(c[0]=='marathon' for c in cats): cat='marathon'
                elif any(c[0]=='half' for c in cats): cat='half'
                else: cat='road'
            tag=next((c[1] for c in cats if c[0]==cat),best[1])
            srcs=[r['src'] for r in g]
            ELITE=r'駅伝|選手権|実業団|国際女子|MGC|山陽女子|クロスカントリー|中長距離|ゴールデンゲームズ|ディスタンス|10000m|U\d\d'
            elite=set(srcs)<={'jaaf','aims'} and bool(re.search(ELITE,p['name']))
            if elite: feed='elite'
            else: feed=cat
            names=[display_name(r['name']) for r in g if r['src'] not in('aims',)] or [display_name(p['name'])]
            # shortest clean name among top-priority source; keeps the official wording
            top=list(dict.fromkeys(display_name(r['name']) for r in g if r['src']==p['src']))
            name=min(top,key=len)
            if len(top)>1:
                base=[re.sub(r'\s+',' ',re.sub(r'【[^】]*】','',t)).strip() for t in top]
                name=min((b for b in base if b),key=len,default=name)
            links=[];seen=set()
            for r in g:
                if r['url'] in seen: continue
                seen.add(r['url']); links.append({'src':r['src'],'label':SRC_LABEL[r['src']],'url':r['url'],'name':one(r['name'])})
            efs=[r['entry_from'] for r in g if r['entry_from']]; ets=[r['entry_to'] for r in g if r['entry_to']]
            sts=[r['entry_status'] for r in g if r['entry_status']]
            status='open' if 'open' in sts else 'upcoming' if 'upcoming' in sts else 'closed' if 'closed' in sts else ''
            evs=first(g,'events')
            if p['src']=='moshicom':
                tk=[t for r in g for t in r['extra'].get('tickets',[])]
                evs=list(dict.fromkeys(tk))[:10] or evs
            flags=list(dict.fromkeys(f for r in g for f in r['flags']))
            jaaf=next((r for r in g if r['src']=='jaaf'),None)
            pref=first(g,'pref')
            prefs=next((r['extra']['prefs'] for r in g if len(r['extra'].get('prefs',[]))>1),[pref] if pref else [])
            e=dict(kind=kind,name=name,start=p['start'],end=max(r['end'] or r['start'] for r in g if (r['end'] or r['start'])-r['start']<=dt.timedelta(days=9)) if kind=='race' else (p['end'] or p['start']),
                feed=feed,cat=cat,tag=tag,km=sorted({k for c in cats for k in c[2]},reverse=True)[:8],hours=sorted({h for c in cats for h in c[3]},reverse=True)[:4],
                pref=pref,prefs=prefs,pref_en=PREF_EN.get(pref,''),region=PREF_REGION.get(pref,''),city=first(g,'city'),venue=first(g,'venue'),address=first(g,'address'),
                events=evs,start_time=first(g,'start_time'),fee=first(g,'fee'),capacity=first(g,'capacity'),organizer=first(g,'organizer'),
                entry_from=min(efs) if efs else None,entry_to=max(ets) if ets else None,entry_status=status,official=first(g,'official'),desc=first(g,'desc'),
                flags=flags,links=links,sources=list(dict.fromkeys(srcs)),limits=next((r['extra']['limits'] for r in g if r['extra'].get('limits')),[]),
                subtitle=(jaaf['extra'].get('subtitle') if jaaf else []),tentative=bool(jaaf and jaaf['extra'].get('tentative') and len(set(srcs))==1),
                prev_field=next((r['extra']['prev_field'] for r in g if r['extra'].get('prev_field')),''),
                en_name=next((r['extra']['en_name'] for r in g if r['extra'].get('en_name')),''))
            if p['src']=='trailrunner' and p['extra'].get('prev_year_distances'): e['flags'].append('Distances from previous edition')
            # the same start/end window must hold for every merged listing
            if e['name'].strip()=='MGC': e['name']='MGC マラソングランドチャンピオンシップ'
            e['start']=min(r['start'] for r in g) if kind=='race' and p['src']!='jaaf' else p['start']
            if any(r['src']=='jaaf' for r in g) and p['src']!='jaaf':
                jr=next(r for r in g if r['src']=='jaaf'); e['race_day']=jr['start']
            e['multi']=(e['end']-e['start']).days+1
            out.append(e)
    out.sort(key=lambda e:(e['start'],e['feed'],e['name']))
    return out,stats,dropped

if __name__=="__main__":
    out,stats,dropped=build()
    def ser(o):
        if isinstance(o,(dt.date,)): return o.isoformat()
        raise TypeError
    json.dump(out,open(S+"/events_all.json","w"),ensure_ascii=False,default=ser,indent=0)
    json.dump(dropped,open(S+"/dropped.json","w"),ensure_ascii=False,indent=0)
    for k,v in sorted(stats.items()): print(k,v)
    R=[e for e in out if e['kind']=='race']; P=[e for e in out if e['kind']=='practice']
    print("RACES",len(R),"PRACTICE",len(P))
    print(Counter(e['feed'] for e in R)); print(Counter(e['tag'] for e in R).most_common(30))
    print(sorted(Counter(e['start'].month for e in R).items()))
    print(Counter(len(e['sources']) for e in R)); print(Counter(tuple(sorted(e['sources'])) for e in R).most_common(14))
    print("no pref",sum(1 for e in R if not e['pref']))
