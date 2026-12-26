"""シミュラボ側の入口ページ（sims/ma-simulation/index.html）を作る。文章は 自社サイト/uru-mae-ma/ma_game/publish_game.py と共通。
  python -X utf8 scripts/ma_sim/site.py        … index.html を作り直す
  python -X utf8 scripts/ma_sim/site.py list   … 一覧・llms・sitemap・share.js に1回だけ足す"""
import io, json, os, re, sys
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); sys.path.insert(0, os.path.join(R, "..", "uru-mae-ma", "ma_game"))
import publish_game as G
U = "https://shimulabo.com/sims/ma-simulation/"; OG = "https://shimulabo.com/ogp/ma-simulation.jpg"; H1 = "M&Aで1兆円をめざす、無料の経営シミュレーションゲーム"
T = "買った会社、全員辞めました。M&Aで1兆円をめざす経営シミュレーションゲーム（無料）｜シミュラボ"
D = "社員9人の会社が、会社を買いながら時価総額1兆円をめざす経営シミュレーションゲーム。仲介選び、値段の交渉、調査、買ったあとの大量退職。1兆円まで何日かかるかを競います。無料・登録なし、スマホでも遊べます。"
rd = lambda p: io.open(os.path.join(R, p), encoding="utf-8", newline="").read()
def wr(p, s): io.open(os.path.join(R, p), "w", encoding="utf-8", newline="").write(s)
def page():
    b, s = G.body(True); a = lambda x: G.amp(x); g = rd("sims/ma-simulation/play.src.html"); ga = "\n".join(re.findall(r'<script[^>]*googletagmanager[^>]*></script>\s*<script>.*?</script>', g, re.S)); ad = "".join(re.findall(r'<script[^>]*adsbygoogle[^>]*></script>', rd("sims/shika-keiei/index.html"))[:1])
    L = G.ld(U); L["@graph"][0]["@type"] = ["WebApplication", "VideoGame"]; L["@graph"][0]["description"] = D; L["@graph"][1]["mainEntity"] = L["@graph"][1]["mainEntity"][:5]
    L["@graph"].append({"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "ホーム", "item": "https://shimulabo.com/"}, {"@type": "ListItem", "position": 2, "name": "M&A経営シミュレーションゲーム", "item": U}]})
    css = G.css("body.magp", "#main")
    x = f'''<!DOCTYPE html>
<html lang="ja"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{a(T)}</title><meta name="description" content="{a(D)}"><link rel="canonical" href="{U}"><meta name="robots" content="index,follow,max-image-preview:large">
<link rel="icon" type="image/svg+xml" href="../../favicon.svg"><link rel="icon" type="image/png" sizes="32x32" href="../../favicon-32x32.png"><link rel="apple-touch-icon" href="../../apple-touch-icon.png">
<meta property="og:site_name" content="シミュラボ"><meta property="og:type" content="website"><meta property="og:locale" content="ja_JP"><meta property="og:url" content="{U}"><meta property="og:title" content="買った会社、全員辞めました。｜M&amp;Aシミュレーションゲーム"><meta property="og:description" content="社員9人、手元に1億円。会社を買って、買って、時価総額1兆円へ。何日でたどりつけますか。"><meta property="og:image" content="{OG}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{OG}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>{G.FONT.replace("&#038;", "&amp;")}
<link rel="stylesheet" href="../../assets/style.css?v=4"><style>{css}.magp{{margin:0}}.magp .mag-top .mag-box{{margin-top:0}}</style>
{ga}{ad}
<script type="application/ld+json">{json.dumps(L, ensure_ascii=False)}</script></head>
<body class="magp"><header class="site-header"><div class="inner"><a class="logo" href="../../">シミュラボ</a></div></header>
<div id="main"><h1 class="entry-title">{a(H1)}</h1>{a(b)}
<section class="mag" style="padding-bottom:70px"><h2>ほかの経営ゲームで遊ぶ</h2><ul class="mag-rel"><li><a class="rl" href="../shika-keiei/">この歯医者、あと3ヶ月でつぶれます。歯科クリニックの経営ゲーム</a></li><li><a class="rl" href="../maltipoo-kurasu/">マルプーと、暮らしたら。犬を飼うシミュレーションゲーム</a></li><li><a class="rl" href="../../">シミュラボのトップで、ほかのシミュレーターを見る</a></li></ul></section></div>
<footer class="site-footer"><div class="inner"><p><a href="../../">← シミュラボ トップへ戻る</a></p><p style="margin-top:8px;font-size:.85em"><a href="../../about/">運営者情報</a>　<a href="../../privacy/">プライバシーポリシー</a>　<a href="../../terms/">利用規約</a>　<a href="../../contact/">お問い合わせ</a></p><p style="margin-top:10px;opacity:.7">© 2026 シミュラボ</p></div></footer>
{s.replace("https://shimulabo.com/", "../../")}</body></html>
'''.replace("https://shimulabo.com/assets/ma-top/", "../../assets/ma-top/").replace("https://shimulabo.com/sims/ma-simulation/img/", "img/")
    wr("sims/ma-simulation/index.html", x); print("index.html", len(x), "GA" if ga else "★GAなし", "AD" if ad else "広告なし")
def lst():
    N = "買った会社、全員辞めました。M&Aで1兆円をめざす経営シミュレーションゲーム"; X = "社員9人の会社が、会社を買って買って時価総額1兆円へ。仲介を選び、社長に会い、調べて買う。急ぎすぎると、月曜の朝、だれも来ません。1兆円まで何日？"
    up = lambda s, rx: re.sub(rx, lambda m: m[1] + str(int(m[2]) + 1) + m[3], s, count=1)
    def one(p, f):
        s = rd(p); nl = "\r\n" if "\r\n" in s else "\n"
        if "ma-simulation" in s: print(p, "済み"); return
        t = f(s.replace("\r\n", "\n")); assert "ma-simulation" in t, p; wr(p, t.replace("\n", nl)); print(p, "足した")
    def idx(s):
        s = up(s, r'(<span><b>)(\d+)(</b>本 公開中)'); k = '    <a class="sim-card" data-cat="play" href="sims/shika-keiei/">'; assert s.count(k) == 1
        s = s.replace(k, f'    <a class="sim-card" data-cat="play" href="sims/ma-simulation/">\n      <div class="thumb" style="background:linear-gradient(135deg,#22356e,#0a1430)"><span class="emoji">🏙️</span></div>\n      <div class="body"><div class="cat">あそぶ・実験</div><h3>{G.amp(N)}</h3><p>{X}</p><span class="go">触ってみる →</span></div>\n    </a>\n' + k)
        k = "    { href: 'sims/shika-keiei/'"; assert s.count(k) == 1; return s.replace(k, f"    {{ href: 'sims/ma-simulation/', emoji: '🏙️', title: '{N}', cat: 'あそぶ・実験', score: 82 }},\n" + k)
    one("index.html", idx)
    def ll(s):
        s = up(up(s, r'(掲載しているシミュ: )(\d+)(本)'), r'(### あそぶ・実験（)(\d+)(本）)'); k = "- [この歯医者、あと3ヶ月でつぶれます。"; assert s.count(k) == 1; return s.replace(k, f"- [{N}]({U}): {X}\n" + k)
    one("llms.txt", ll)
    k1 = "  <url><loc>https://shimulabo.com/sims/shika-keiei/</loc>"; one("sitemap.xml", lambda s: s.replace(k1, f"  <url><loc>{U}</loc><lastmod>2026-12-26</lastmod><changefreq>weekly</changefreq><priority>0.9</priority></url>\n" + k1))
    one("api/share.js", lambda s: s.replace("  'shika-keiei',", "  'ma-simulation',\n  'shika-keiei',"))
page()
if "list" in sys.argv: lst()
