# -*- coding: utf-8 -*-
"""福岡国際センター公式イベント一覧（2026-12-05収集・13件）のうち、
既存の福岡国際会議場分と同一イベント（同日開催）と判断した4件を除く9件を追加する。
除外: 第57回日本人工関節学会(2/18-19)、九州旅行博覧会(2/27-28)、東京スカパラダイスオーケストラ(3/27)、
      令和９年福岡県警察年頭視閲（既存の福岡県警察年頭視閲式 1/8 と同一行事と判断し1日違いのため除外）"""
import json, re, sys
from datetime import datetime, timezone, timedelta

VENUE = "福岡国際センター"
AREA = "福岡県福岡市"
SOURCE = "福岡国際センター公式"
DESC = "福岡国際センター 公式イベント情報より"

# (name, start, end, startTime or None, category, url, note or None)
RAW = [
 ("ふくおかハンドメイド＆雑貨フェスタ2026・冬","2026-12-04","2026-12-06","10:00","祭り・地域イベント","https://www.handmadefesta.com/","12/4・12/5 10:00〜17:00、12/6 10:00〜16:00"),
 ("第42回 読売書法展 九州展","2026-12-11","2026-12-13","10:00","展示会・学会","https://www.yomiuri.co.jp/culture/20251113-OYT1T50128/","12/11・12/12 10:00〜17:00、12/13 10:00〜16:00"),
 ("第48回 読売学生書展","2026-12-11","2026-12-13",None,"展示会・学会","https://www.yomiuri.co.jp/culture/20251016-OYT1T50058/",None),
 ("国際モダンホスピタルショウ2026 in 九州","2026-12-16","2026-12-17",None,"展示会・学会","https://noma-hs.jp/hs/2026/kyushu/",None),
 ("自治体総合フェア2026 in福岡","2026-12-16","2026-12-17",None,"展示会・学会","https://www.noma-lgf.jp/2026/fukuoka/",None),
 ("宮本浩次 TOUR 2026〜2027 I AM HERO","2026-12-25","2026-12-26","18:30","ライブ・コンサート","https://www.kyodo-west.co.jp/artist_page.php?a_id=40","12/25 18:30〜、12/26 17:00〜"),
 ("第27回日本習字全国書き初め大会","2027-01-11","2027-01-11","13:00","その他","https://www.nihon-shuji.or.jp/shuji/taikai/","13:00〜15:20"),
 ("第１０回折り紙ヒコーキ福岡県大会","2027-02-21","2027-02-21",None,"その他","https://www.fukuoka-ikusei.jp/",None),
 ("超特急 BULLET TRAIN FUN CLUB ARENA TOUR 2027","2027-08-28","2027-08-29","18:00","ライブ・コンサート","https://bullettrain.jp/news/detail/110286","8/28 18:00〜、8/29 1部13:30〜／2部17:30〜"),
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
    return {"name": name,
            "startDate": f"{s}T{t or '00:00'}:00+09:00",
            "endDate": f"{e}T23:59:59+09:00",
            "venue": VENUE, "area": AREA, "category": cat, "url": url,
            "source": SOURCE,
            "description": (f"{note}／{DESC}" if note else DESC)}

def main():
    data = json.load(open("public/data/events.json", encoding="utf-8"))
    existing = data["events"]
    keys = {(e["startDate"][:10], norm_v(e.get("venue")), tok(e.get("name"))) for e in existing}
    added, skipped = [], []
    for r in RAW:
        ev = build(r)
        k = (ev["startDate"][:10], norm_v(ev["venue"]), tok(ev["name"]))
        if k in keys: skipped.append(ev); continue
        added.append(ev); keys.add(k)
    print(f"existing={len(existing)} collected-new={len(RAW)} add={len(added)} dupe={len(skipped)}")
    for e in skipped: print("DUPE:", e["startDate"][:10], e["name"])
    for e in added: print("ADD:", e["startDate"], e["name"], "|", e["category"])
    if "--apply" not in sys.argv:
        print("dry-run only"); return
    data["events"] = sorted(existing + added, key=lambda e: e["startDate"])
    data["updatedAt"] = datetime.now(timezone(timedelta(hours=9))).isoformat()
    js = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    for p in ["data/events.json", "public/data/events.json"]:
        open(p, "w", encoding="utf-8").write(js)
    print("written total:", len(data["events"]), "updatedAt:", data["updatedAt"])

if __name__ == "__main__":
    main()
