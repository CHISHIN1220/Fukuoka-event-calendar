# 福岡武道館公式 https://fukuokabudokan.jp/event から収集（2026-12-15）
# 前日準備2件（12/17・2/19）は公開イベントではないため除外
import json
from datetime import datetime, timezone, timedelta

RAW = [
    ("2026-12-18", "Tリーグ2026-2027レギュラーシーズン日本生命レッドエルフホームゲーム（公式戦）第1日目", "https://fukuokabudokan.jp/events/event/event-507"),
    ("2026-12-19", "日本生命レッドエルフ（公式戦）第2日目・九州カリーナ（公式戦）第1日目", "https://fukuokabudokan.jp/events/event/event-508"),
    ("2026-12-20", "九州カリーナ（公式戦）第２日目", "https://fukuokabudokan.jp/events/event/event-510"),
    ("2026-12-26", "2026-27　大同生命SV.LEAGUE GROWTH WOMEN", "https://fukuokabudokan.jp/events/event/event-626"),
    ("2026-12-28", "U14ハイレイズカップ　バスケットボール", "https://fukuokabudokan.jp/events/event/event-605"),
    ("2027-01-04", "U12ハイレイズカップ　バスケットボール", "https://fukuokabudokan.jp/events/event/event-574"),
    ("2027-01-06", "下関地区冬季錬成大会", "https://fukuokabudokan.jp/events/event/event-632"),
    ("2027-01-09", "福岡柔道クラブ強化練習会", "https://fukuokabudokan.jp/events/event/event-576"),
    ("2027-01-10", "令和8年度第33回中部ブロック新春弓道大会", "https://fukuokabudokan.jp/events/event/event-578"),
    ("2027-01-10", "居合道初稽古会・級審査会", "https://fukuokabudokan.jp/events/event/event-577"),
    ("2027-01-16", "福岡地区高校柔道選手権大会", "https://fukuokabudokan.jp/events/event/event-581"),
    ("2027-01-16", "長寿祝射会", "https://fukuokabudokan.jp/events/event/event-631"),
    ("2027-01-17", "レク＆スポーツバレーボール大会", "https://fukuokabudokan.jp/events/event/event-610"),
    ("2027-01-23", "BUDO FES FUKUOKA2027", "https://fukuokabudokan.jp/events/event/budo-fes-fukuoka2027"),
    ("2027-01-30", "福岡県高校柔道選手権大会", "https://fukuokabudokan.jp/events/event/event-590"),
    ("2027-01-31", "せかいのあそびをたいけんしよう！アフリカ・マダガスカル", "https://fukuokabudokan.jp/events/event/event-593"),
    ("2027-01-31", "ハイレイズ　バスケカップ戦", "https://fukuokabudokan.jp/events/event/event-606"),
    ("2027-02-06", "フルコンタクト空手大会", "https://fukuokabudokan.jp/events/event/event-655"),
    ("2027-02-06", "九州柔道選手権大会福岡県予選会", "https://fukuokabudokan.jp/events/event/event-635"),
    ("2027-02-07", "ブロック研修会　弓道", "https://fukuokabudokan.jp/events/event/event-636"),
    ("2027-02-07", "審査会高校3段～5段　剣道", "https://fukuokabudokan.jp/events/event/event-644"),
    ("2027-02-10", "世界選手権強化合宿　剣道", "https://fukuokabudokan.jp/events/event/event-639"),
    ("2027-02-14", "杖道高段者稽古会/級審査会", "https://fukuokabudokan.jp/events/event/event-648"),
    ("2027-02-14", "第25回とび梅バレーボール大会", "https://fukuokabudokan.jp/events/event/event-654"),
    ("2027-02-20", "2026-2027シーズン　ノジマTリーグ", "https://fukuokabudokan.jp/events/event/event-651"),
    ("2027-02-22", "第4回九州地区百射会・記録会　弓道", "https://fukuokabudokan.jp/events/event/event-637"),
    ("2027-02-27", "1on1 PRIDE", "https://fukuokabudokan.jp/events/event/1on1-pride"),
    ("2027-02-27", "福岡柔道クラブ選手権大会", "https://fukuokabudokan.jp/events/event/event-652"),
    ("2027-02-28", "福岡地区昇級・昇段審査（4回目）", "https://fukuokabudokan.jp/events/event/event-653"),
]

data = json.load(open("public/data/events.json", encoding="utf-8"))
ev = data["events"]
before = len(ev)

def norm_venue(v):
    return v.replace(" ", "").replace("　", "").replace("大ホール", "").replace("中ホール", "")

def key(date, venue, name):
    return (date, norm_venue(venue), name.split()[0] if name.split() else name)

existing = {key(e["startDate"][:10], e["venue"], e["name"]) for e in ev}
# 同日・同名の別会場重複チェック（Tリーグ等がスポカレ由来で入っていないか）
existing_names = {(e["startDate"][:10], e["name"]) for e in ev}

added, skipped = [], []
for date, name, url in RAW:
    if key(date, "福岡武道館", name) in existing or (date, name) in existing_names:
        skipped.append((date, name))
        continue
    ev.append({
        "name": name,
        "startDate": f"{date}T00:00:00+09:00",
        "endDate": f"{date}T23:59:59+09:00",
        "venue": "福岡武道館",
        "area": "福岡",
        "category": "スポーツ",
        "url": url,
        "source": "福岡武道館公式",
        "description": "",
    })
    added.append((date, name))

ev.sort(key=lambda e: e["startDate"])
data["events"] = ev
data["updatedAt"] = datetime.now(timezone(timedelta(hours=9))).isoformat()
js = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
for p in ["data/events.json", "public/data/events.json"]:
    open(p, "w", encoding="utf-8").write(js)

print(f"before={before} added={len(added)} skipped={len(skipped)} after={len(ev)}")
for d, n in skipped:
    print("skipped:", d, n)
