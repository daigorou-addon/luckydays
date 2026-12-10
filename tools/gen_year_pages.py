#!/usr/bin/env python3
"""年別の吉日一覧ページ（year/YYYY.html）と sitemap.xml を data.js から生成する。
使い方: python3 tools/gen_year_pages.py   （luckydays フォルダの直下で実行）"""
import json, re, html
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://daigorou-addon.github.io/luckydays/"
YEARS = range(2026, 2061)   # data.js の最終年まで（暦は固定なので更新不要）
RK = ["大安", "赤口", "先勝", "友引", "先負", "仏滅"]
WD = "月火水木金土日"
# (ビット, 名前, 説明)
CATS = [
    (2, "天赦日", "暦の上で最上の吉日とされ、年に5〜6日です。春は戊寅、夏は甲午、秋は戊申、冬は甲子の日にあたります。"),
    (1, "一粒万倍日", "一粒のもみが万倍に実るとされる日で、新しいことを始めるのに良いとされます。借金や借り物には向かないとされます。"),
    (4, "寅の日", "十二支の寅にあたる日で、12日ごとに巡ります。金運や旅立ちに良いとされます。"),
    (8, "己巳の日", "干支の己巳（つちのとみ）にあたる日で、60日に一度巡ります。金運に良いとされます。"),
    (0, "大安", "六曜のひとつで、一日を通して吉とされる日です。結婚式や納車、引っ越しなどで選ばれます。"),
    (16, "不成就日", "何事も成就しないとされる凶日で、旧暦の月日で決まります。結婚・入籍、引っ越し、開業など、何かを始めることは避けるとされます。"),
    (32, "三隣亡", "建築に関する凶日で、地鎮祭・上棟式・引っ越しなどは避けるとされます。"),
]
TAGCLS = {2: "t2", 1: "t1", 4: "t4", 8: "t8", 16: "t16", 32: "t32"}

src = (ROOT / "data.js").read_text(encoding="utf-8")
Y0 = int(re.search(r"LD_Y0=(\d+)", src).group(1))
DATA = json.loads(re.search(r"LD_DATA=(\[.*\]);", src, re.S).group(1))

def day_info(d):
    s = DATA[d.year - Y0]; i = (d - date(d.year, 1, 1)).days
    return int(s[i * 3]), int(s[i * 3 + 1:i * 3 + 3], 16)

def fmt(d): return f"{d.month}月{d.day}日({WD[d.weekday()]})"
def tags(f): return "".join(f'<span class="tag {TAGCLS[b]}">{n}</span>' for b, n, _ in CATS if b and f & b)
def rkh(r): return f'<span class="rk{" d" if r == 0 else ""}">{RK[r]}</span>'

def build(y):
    days = []; d = date(y, 1, 1)
    while d.year == y:
        r, f = day_info(d); days.append((d, r, f)); d += timedelta(days=1)
    sel = {name: [x for x in days if (x[1] == 0 if b == 0 else x[2] & b)] for b, name, _ in CATS}
    cnt = {n: len(v) for n, v in sel.items()}
    ten = sel["天赦日"]
    short = "・".join(f"{x[0].month}/{x[0].day}" for x in ten)
    title = f"{y}年の吉日一覧｜天赦日・一粒万倍日・寅の日・己巳の日・不成就日 | LuckyDays"
    desc = f"{y}年の天赦日（{short}）、一粒万倍日（{cnt['一粒万倍日']}日）、寅の日、己巳の日、不成就日、三隣亡の日付一覧。大安との重なりもまとめて確認できます。"
    url = f"{BASE}year/{y}.html"
    intro = (f"{y}年の天赦日は{cnt['天赦日']}日（" + "・".join(fmt(x[0]) for x in ten) +
             f"）です。一粒万倍日は{cnt['一粒万倍日']}日、寅の日は{cnt['寅の日']}日、己巳の日は{cnt['己巳の日']}日、"
             f"大安は{cnt['大安']}日あります。避けたい日として、不成就日が{cnt['不成就日']}日、三隣亡が{cnt['三隣亡']}日あります。")
    nav = "".join(f'<a class="chip" href="#c{i}">{n}</a>' for i, (_, n, _) in enumerate(CATS)) + '<a class="chip" href="#over">重なる日</a>'
    secs = ""
    for i, (b, name, expl) in enumerate(CATS):
        secs += f'<h2 id="c{i}">{y}年の{name}（{cnt[name]}日）</h2><p class="lead">{expl}</p>'
        if name == "天赦日":
            for x in sel[name]:
                secs += f'<div class="row"><div class="k w">{y}年{fmt(x[0])}</div><div class="v">{rkh(x[1])} {tags(x[2])}</div></div>'
        else:
            for m in range(1, 13):
                ds = [x for x in sel[name] if x[0].month == m]
                v = "　".join(f"{x[0].day}日({WD[x[0].weekday()]})" for x in ds) or "なし"
                secs += f'<div class="row"><div class="k">{m}月</div><div class="v">{v}</div></div>'
    ov = []
    for d, r, f in days:
        n = (r == 0) + sum(1 for b in (2, 1, 4, 8) if f & b)
        if n >= 2: ov.append((n, d, r, f))
    ov.sort(key=lambda x: (-x[0], x[1]))
    secs += f'<h2 id="over">{y}年に吉日が2つ以上重なる日（{len(ov)}日）</h2><p class="lead">天赦日・一粒万倍日・寅の日・己巳の日・大安のうち、2つ以上が同じ日に重なる日です。</p>'
    for n, d, r, f in ov:
        secs += f'<div class="row"><div class="k w">{y}年{fmt(d)}</div><div class="v">{rkh(r)} {tags(f)}</div></div>'
    prev_ = f'<a class="chip" href="{y-1}.html">← {y-1}年</a>' if y - 1 in YEARS else ""
    next_ = f'<a class="chip" href="{y+1}.html">{y+1}年 →</a>' if y + 1 in YEARS else ""
    allyrs = "".join(f'<a class="chip{" on" if v == y else ""}" href="{v}.html">{v}</a>' for v in YEARS if abs(v - y) <= 5)
    ld = json.dumps({"@context": "https://schema.org", "@type": "WebPage", "name": f"{y}年の吉日一覧", "url": url, "inLanguage": "ja",
                     "isPartOf": {"@type": "WebSite", "name": "LuckyDays", "url": BASE}}, ensure_ascii=False)
    e = html.escape
    return f'''<!DOCTYPE html>
<html lang="ja" data-theme="dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Daigorou-Tools">
<meta property="og:locale" content="ja_JP">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}og-image.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@daigorouwork">
<link rel="icon" type="image/png" href="../favicon.png">
<link rel="icon" type="image/png" sizes="32x32" href="../favicon-32.png">
<link rel="apple-touch-icon" sizes="180x180" href="../apple-touch-icon.png">
<script type="application/ld+json">{ld}</script>
<script>(function(){{try{{var t=localStorage.getItem('daigorou-tools-theme');document.documentElement.setAttribute('data-theme',t==='light'?'light':'dark');}}catch(e){{}}}})();</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;700&family=Zen+Kaku+Gothic+New:wght@400;500;700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../style.css">
</head>
<body class="yp">
<header>
  <div class="brand">
    <span class="mark">local-only</span>
    <a class="brand-name" href="../">吉日・六曜カレンダー</a>
    <span class="brand-sub">LuckyDays</span>
    <a class="back-link" href="https://buymeacoffee.com/daigorou" target="_blank" rel="noopener noreferrer">Support Me</a>
  </div>
  <div class="header-right">
    <a class="back-link" href="https://daigorou-addon.github.io/daigorou-tools/">← Daigorou-Toolsに戻る</a>
    <button id="themeToggleBtn" class="theme-toggle" type="button" title="表示テーマを切り替え（ライト/ダーク）">☾</button>
  </div>
</header>
<main>
  <div class="panel">
    <h1>{y}年の吉日一覧　天赦日・一粒万倍日・寅の日・己巳の日・不成就日</h1>
    <p class="lead">{intro}</p>
    <div class="chip-row">
      <a class="chip on" href="../?y={y}&amp;m=1">{y}年のカレンダーを見る</a>
      <a class="chip" href="../?tab=finder">目的から日を選ぶ</a>
      <a class="chip" href="../?tab=check">日付を調べる</a>
    </div>
    <div class="chip-row">{nav}</div>
    {secs}
    <div class="chip-row yearnav">{prev_}{next_}</div>
    <div class="chip-row">{allyrs}</div>
    <p class="note">日付は日本時間の旧暦と二十四節気の計算にもとづいています。吉凶は暦の言い伝えで、流派や暦によって扱いが異なります。結果を保証するものではありません。</p>
  </div>
</main>
<footer>
  <div>すべての処理はこの端末内で行われます。ファイルはどこにも送信されません。</div>
  <div class="footer-copyright">Copyright (C) daigorou-tools. All rights reserved.</div>
</footer>
<script>(function(){{var b=document.getElementById('themeToggleBtn');function s(){{b.textContent=document.documentElement.getAttribute('data-theme')==='dark'?'☾':'☀';}}b.onclick=function(){{var t=document.documentElement.getAttribute('data-theme')==='dark'?'light':'dark';document.documentElement.setAttribute('data-theme',t);try{{localStorage.setItem('daigorou-tools-theme',t);}}catch(e){{}}s();}};s();}})();</script>
<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "6a339323ff21419cac1e2be581c12be9"}}'></script><!-- End Cloudflare Web Analytics --></body>
</html>
'''

(ROOT / "year").mkdir(exist_ok=True)
for y in YEARS:
    (ROOT / "year" / f"{y}.html").write_text(build(y), encoding="utf-8")
urls = [BASE] + [f"{BASE}year/{y}.html" for y in YEARS]
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
print(f"{len(list(YEARS))} pages + sitemap ({len(urls)} urls)")
