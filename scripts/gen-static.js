// 静的なイベント一覧ページ public/all-events.html を data/events.json から生成する。
// 検索エンジンがJavaScriptなしでも公演名・会場名を読めるようにするためのページ。
// collect.js の最後からも呼ばれる。単体実行も可: node scripts/gen-static.js
const fs = require("node:fs"), path = require("node:path");

const esc = s => String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const WD = ["日", "月", "火", "水", "木", "金", "土"];
const SITE = "https://chishin1220.github.io/Fukuoka-event-calendar/";

function jstParts(d) {
  const p = new Intl.DateTimeFormat("en-US", { timeZone: "Asia/Tokyo", year: "numeric", month: "numeric", day: "numeric" }).formatToParts(d);
  const o = {};
  for (const x of p) o[x.type] = +x.value;
  return o;
}
function startOfTodayJST() {
  const { year, month, day } = jstParts(new Date());
  return new Date(Date.UTC(year, month - 1, day) - 9 * 3600 * 1000);
}
function fmtDay(iso) {
  const d = new Date(iso);
  if (isNaN(d)) return "";
  const p = new Intl.DateTimeFormat("en-US", { timeZone: "Asia/Tokyo", month: "numeric", day: "numeric", weekday: "short" }).formatToParts(d);
  const o = {};
  for (const x of p) o[x.type] = x.value;
  const wd = { Sun: "日", Mon: "月", Tue: "火", Wed: "水", Thu: "木", Fri: "金", Sat: "土" }[o.weekday] || "";
  return `${o.month}/${o.day}(${wd})`;
}
function fmtTime(iso) {
  const d = new Date(iso);
  if (isNaN(d)) return "";
  const p = new Intl.DateTimeFormat("en-US", { timeZone: "Asia/Tokyo", hour: "2-digit", minute: "2-digit", hour12: false }).format(d);
  return p === "00:00" ? "" : p;
}
function monthKey(iso) {
  const d = new Date(iso);
  const p = jstParts(d);
  return `${p.year}-${String(p.month).padStart(2, "0")}`;
}
function monthLabel(key) {
  const [y, m] = key.split("-");
  return `${y}年${+m}月`;
}

function generate(rootDir) {
  const data = JSON.parse(fs.readFileSync(path.join(rootDir, "data/events.json"), "utf8"));
  const since = startOfTodayJST();
  const events = (data.events || []).filter(e => e && e.name && e.startDate && new Date(e.endDate || e.startDate) >= since)
    .sort((a, b) => String(a.startDate).localeCompare(String(b.startDate)));

  const groups = new Map();
  for (const e of events) {
    const k = monthKey(e.startDate);
    if (!groups.has(k)) groups.set(k, []);
    groups.get(k).push(e);
  }

  let body = "";
  for (const [k, list] of groups) {
    body += `<h2>${monthLabel(k)}</h2>\n<ul>\n`;
    for (const e of list) {
      const sd = fmtDay(e.startDate), st = fmtTime(e.startDate);
      const ed = fmtDay(e.endDate || e.startDate);
      let when = sd + (st ? ` ${st}` : "");
      if (ed && ed !== sd) when += ` 〜 ${ed}`;
      body += `<li>${esc(when)} <a href="${esc(e.url || SITE)}">${esc(e.name)}</a>（${esc(e.venue)}／${esc(e.category)}）</li>\n`;
    }
    body += `</ul>\n`;
  }

  const ld = {
    "@context": "https://schema.org",
    "@type": "ItemList",
    "name": "福岡のイベント一覧",
    "numberOfItems": events.length,
    "itemListElement": events.map((e, i) => ({
      "@type": "ListItem",
      "position": i + 1,
      "item": {
        "@type": "Event",
        "name": e.name,
        "startDate": e.startDate,
        "endDate": e.endDate || e.startDate,
        "location": { "@type": "Place", "name": e.venue, "address": { "@type": "PostalAddress", "addressRegion": "福岡県" } },
        "url": e.url || SITE
      }
    }))
  };

  const updated = new Intl.DateTimeFormat("ja-JP", { timeZone: "Asia/Tokyo", year: "numeric", month: "numeric", day: "numeric" }).format(new Date());
  const html = `<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>福岡のイベント一覧｜福岡イベントカレンダー</title>
<meta name="description" content="福岡県内で開催されるライブ・コンサート、スポーツ、舞台、お祭りなどのイベント一覧（${events.length}件）。会場やジャンルで絞り込める福岡イベントカレンダーのテキスト版です。">
<link rel="canonical" href="${SITE}all-events.html">
<style>body{font-family:sans-serif;max-width:820px;margin:0 auto;padding:16px;line-height:1.7;color:#222}h1{font-size:20px}h2{font-size:17px;margin-top:28px;border-bottom:2px solid #b5122e;padding-bottom:4px}ul{padding-left:20px}li{margin:4px 0}a{color:#0b57d0}.note{color:#555;font-size:13px}</style>
<script type="application/ld+json">${JSON.stringify(ld)}</script>
</head>
<body>
<h1>福岡のイベント一覧</h1>
<p class="note">福岡県内のライブ・コンサート、スポーツ、舞台、お祭りなどの開催予定一覧です（${updated}更新・全${events.length}件）。日付・会場・ジャンルで絞り込んで探せる版は<a href="${SITE}">福岡イベントカレンダー</a>をご覧ください。</p>
${body}
<p class="note"><a href="${SITE}">福岡イベントカレンダー トップへ</a></p>
</body>
</html>
`;
  fs.writeFileSync(path.join(rootDir, "public/all-events.html"), html);
  return events.length;
}

if (require.main === module) {
  const n = generate(path.join(__dirname, ".."));
  console.log("all-events.html generated:", n, "events");
}
module.exports = { generate };
