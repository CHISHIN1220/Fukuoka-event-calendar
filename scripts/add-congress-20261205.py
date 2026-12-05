# -*- coding: utf-8 -*-
"""福岡国際会議場公式イベント一覧（2026-12-05収集・34件）を events.json に追加する。
重複判定: 開始日＋会場名（空白除去・ホール接尾辞除去）＋公演名の先頭トークン（AGENTS.mdの規約）。
さらに同日＋先頭トークン一致（会場不問）も候補として表示する。"""
import json, re, sys, unicodedata
from datetime import date

VENUE = "福岡国際会議場"
AREA = "福岡県福岡市"
SOURCE = "福岡国際会議場公式"
DESC = "福岡国際会議場 公式イベント情報より"

# (name, start, end, startTime or None, category, url, note or None)
RAW = [
 ("14th Asia Pro Bono Conference & Access to Justice Exchange","2026-12-04","2026-12-07",None,"展示会・学会","https://www.probonoconference.org/",None),
 ("第79回 日本獣医画像診断学会","2026-12-05","2026-12-06",None,"展示会・学会","https://jvdi2026.com/",None),
 ("鳥フェス博多2026","2026-12-05","2026-12-06","12:30","祭り・地域イベント","https://www.kotoricafe.jp/kotorifes2026_hakata/","12/5 12:30〜17:00、12/6 10:00〜15:00"),
 ("第3回 日本NP学会 九州地方会 学術集会・総会","2026-12-06","2026-12-06","09:00","展示会・学会","https://www.congre.co.jp/np-kyushu3/","9:00〜16:30"),
 ("日本抗体学会・若手研究者の会 第3回集会 〜産官学でつながる抗体研究の未来〜","2026-12-08","2026-12-08","13:00","展示会・学会","https://docs.google.com/forms/d/e/1FAIpQLScyY0q4Zt4YkCjQnU7wYHzfS6N5kB3QmT2mM8qQ4RlZk4xLmw/viewform","13:00〜17:30"),
 ("劇場版 好井まさおの怪談を浴びる会2026～福岡ゾッと～","2026-12-08","2026-12-08","17:30","舞台・演劇","https://www.yoshimoto.co.jp/fandango/performance/260126_kaidan/",None),
 ("第５回日本抗体学会学術大会","2026-12-09","2026-12-11","12:40","展示会・学会","https://antibodysociety.jp/","12/9 12:40〜18:30、12/10 9:00〜18:55、12/11 9:00〜16:55"),
 ("第58回九州人工透析研究会総会","2026-12-13","2026-12-13",None,"展示会・学会","https://www.congre.co.jp/toseki58/",None),
 ("KURE 5-56 Presents Rockon Social Club Tour 2026 WARRIORS","2026-12-18","2026-12-18","18:00","ライブ・コンサート","https://www.kyodo-west.co.jp/artist_page.php?a_id=1615",None),
 ("高中正義 SUPER TAKANAKA LIVE 2026-2027","2026-12-19","2026-12-20","17:00","ライブ・コンサート","https://www.kyodo-west.co.jp/artist_page.php?a_id=1409","12/19 17:00〜、12/20 16:00〜"),
 ("第12回全国ユース環境活動発表大会 九州・沖縄大会","2026-12-20","2026-12-20",None,"展示会・学会","https://www.erca.go.jp/jfge/youth/youth2026/index.html",None),
 ("MEGA LOVE FESー恋が動き出す出会いの祭典ー","2026-12-26","2026-12-26",None,"祭り・地域イベント","https://machicon.jp/events/4r3BZH/?lp_id=mega-lovefes",None),
 ("DOBERMAN INFINITY LIVE TOUR 2026 “PRESENT” – Once Again –","2026-12-27","2026-12-27","17:00","ライブ・コンサート","https://www.kyodo-west.co.jp/artist_page.php?a_id=1690",None),
 ("wacci Hall Tour 2026-2027","2027-01-10","2027-01-10","17:30","ライブ・コンサート","https://www.kyodo-west.co.jp/artist_page.php?a_id=1408",None),
 ("ワハハ本舗特別公演　最後のショービジネス","2027-01-16","2027-01-17","17:00","舞台・演劇","https://www.kyodo-west.co.jp/artist_page.php?a_id=38","1/16 17:00〜、1/17 13:00〜"),
 ("第48回日本エンドメトリオーシス学会学術講演会","2027-01-23","2027-01-24",None,"展示会・学会","https://www.kwcs.jp/endo48/index.html",None),
 ("IEEE BigComp 2027","2027-01-25","2027-01-28",None,"展示会・学会","https://bigcomp2027-website.pages.dev/",None),
 ("第45回日本脳神経血管内治療学会九州支部会　学術集会","2027-01-30","2027-01-30","13:30","展示会・学会","http://qsnet.kenkyuukai.jp/event/event_detail.asp?id=81366","13:30〜18:30"),
 ("LAWSON presents 麻倉もも 10th Anniversary Live Tour 2027 “relier”","2027-01-30","2027-01-30","17:00","ライブ・コンサート","https://bea-net.com/liveinformation/artist/2701asakuramomo.html",None),
 ("MEGA LOVE FESー恋が動き出す出会いの祭典ー","2027-01-30","2027-01-30","18:00","祭り・地域イベント","https://machicon.jp/events/uSdlEL/?lp_id=mega-lovefes","18:00〜20:00"),
 ("第22回日本PCIフェローコース","2027-01-30","2027-01-31",None,"展示会・学会","https://www.mtoyou.jp/pci/",None),
 ("打首獄門同好会 ライブハウス＆ホール ワンマンツアー 2026-2027","2027-01-31","2027-01-31","17:00","ライブ・コンサート","https://bea-net.com/liveinformation/artist/2404uchikubi.html",None),
 ("シニアのためのしごと・ボランティア合同説明会","2027-02-03","2027-02-03","11:20","その他","https://www.pref.fukuoka.lg.jp/contents/jigyou-boshu-0210-1.html","1回目11:20〜13:00、2回目13:50〜15:30"),
 ("KAZ LIVE TOUR 2027 \"TRIP INTO THE BLUE\"","2027-02-03","2027-02-03","18:30","ライブ・コンサート","https://www.kyodo-west.co.jp/artist_page.php?a_id=1908",None),
 ("第38回日本臨床微生物学会総会・学術集会","2027-02-05","2027-02-07",None,"展示会・学会","https://www.c-linkage.co.jp/jscm38/",None),
 ("第36回日本乳癌画像研究会","2027-02-13","2027-02-14",None,"展示会・学会","https://www.nksnet.co.jp/jsbci36/",None),
 ("SUPER★DRAGON LIVE TOUR 2027「house」","2027-02-14","2027-02-14","14:00","ライブ・コンサート","https://www.kyodo-west.co.jp/artist_page.php?a_id=1530","1部14:00〜、2部18:00〜"),
 ("第57回日本人工関節学会","2027-02-18","2027-02-19",None,"展示会・学会","https://jsra2027.jp/",None),
 ("福証IR EXPO 『福岡の金融の祭典』","2027-02-26","2027-02-27","10:00","展示会・学会","https://www.fse.or.jp/ir_expo/","両日10:00〜17:00"),
 ("Hello! Project 2027 Winter 「Crossroads」","2027-02-27","2027-02-27","14:30","ライブ・コンサート","https://bea-net.com/liveinformation/artist/2401helloproject.html",None),
 ("阿部真央LIVE -たすきがけツアー2027-","2027-03-28","2027-03-28","17:00","ライブ・コンサート","https://bea-net.com/liveinformation/artist/2423abemao.html",None),
 ("CLAN QUEEN HALL TOUR 2027","2027-04-11","2027-04-11","18:00","ライブ・コンサート","https://www.kyodo-west.co.jp/artist_page.php?a_id=1947",None),
 ("w-inds. LIVE TOUR 2027 “Re:1st message”","2027-06-04","2027-06-05","18:30","ライブ・コンサート","https://bea-net.com/liveinformation/artist/2206winds.html","6/4 18:30〜、6/5 16:00〜"),
 ("flumpool SPECIAL PROJECT「47／47」〜会いたいにも、ほどがある。〜","2027-10-22","2027-10-22","18:30","ライブ・コンサート","https://bea-net.com/liveinformation/artist/2504flumpool.html",None),
]

def norm_v(v):
    v = re.sub(r"\s", "", str(v or ""))
    v = re.sub(r"ホテル&ホール$", "", v)
    v = re.sub(r"(大ホール|中ホール|メインホール)$", "", v)
    return v

def tok(n):
    t = str(n or "").strip().split()[0].upper() if str(n or "").strip() else ""
    if len(t) >= 3: return t
    return re.sub(r"[\s　「」『』“”\"]", "", str(n or ""))[:4].upper()

def build(r):
    name, s, e, t, cat, url, note = r
    ev = {"name": name,
          "startDate": f"{s}T{t or '00:00'}:00+09:00",
          "endDate": f"{e}T23:59:59+09:00",
          "venue": VENUE, "area": AREA, "category": cat, "url": url,
          "source": SOURCE,
          "description": (f"{note}／{DESC}" if note else DESC)}
    return ev

def main():
    path = "public/data/events.json"
    data = json.load(open(path, encoding="utf-8"))
    existing = data["events"]
    keys = {(e["startDate"][:10], norm_v(e.get("venue")), tok(e.get("name"))) for e in existing}
    daytok = {(e["startDate"][:10], tok(e.get("name"))) for e in existing}
    added, skipped, warn = [], [], []
    for r in RAW:
        ev = build(r)
        k = (ev["startDate"][:10], norm_v(ev["venue"]), tok(ev["name"]))
        if k in keys:
            skipped.append(ev); continue
        if (ev["startDate"][:10], tok(ev["name"])) in daytok:
            warn.append(ev)
        added.append(ev); keys.add(k)
    print(f"existing={len(existing)} collected={len(RAW)} add={len(added)} dupe={len(skipped)} warn={len(warn)}")
    for e in skipped: print("DUPE:", e["startDate"][:10], e["name"])
    for e in warn: print("WARN(same day+token, other venue):", e["startDate"][:10], e["name"])
    if "--apply" not in sys.argv:
        for e in added: print("ADD:", e["startDate"], e["name"], "|", e["category"])
        print("dry-run only"); return
    from datetime import datetime, timezone, timedelta
    data["events"] = sorted(existing + added, key=lambda e: e["startDate"])
    data["updatedAt"] = datetime.now(timezone(timedelta(hours=9))).isoformat()
    js = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    for p in ["data/events.json", "public/data/events.json"]:
        open(p, "w", encoding="utf-8").write(js)
    print("written total:", len(data["events"]), "updatedAt:", data["updatedAt"])

if __name__ == "__main__":
    main()
