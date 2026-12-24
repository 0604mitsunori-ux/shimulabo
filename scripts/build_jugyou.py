# -*- coding: utf-8 -*-
"""理科以外の授業向け3D教材の入口ページ /jugyou/ を作る（2026-12-12）
   使い方: python scripts/build_jugyou.py
   作る物: ① jugyou/index.html ② トップの棚 jugyouShelf（rikaShelf の直後）③ sitemap.xml に /jugyou/ ④ ogp/jugyou.png
   中身は pages_3d_jugyou.py（50本。12/12の10本＋12/19の20本＋12/19の中学生向け20本）と、下の UNIT（学年・単元）・EXTRA（前からあるページ）。
   ひよっこ教員向上委員会の紹介記事ができたら PIYO にURLを入れて作り直す。
"""
import html, io, json, os, re, sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding="utf-8")
import pages_3d_jugyou as P  # noqa: E402

BASE = "https://shimulabo.com"
TODAY = date.today().isoformat()
PIYO = "https://piyopiyo-teacher.com/jugyou-3d-kyozai/"  # 例: https://piyopiyo-teacher.com/xxxx/


def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="\n").write(s)
def esc(s): return html.escape(s, quote=True)


SUBJ = [("math", "📐", "算数・数学", "体積・空間図形・位置の表し方など、黒板の図だけでは伝わりにくい単元です。回して・切って・積んで・水をそそいで確かめられます。"),
        ("shakai", "🌏", "社会（地理・歴史）", "地球儀・地形・古墳や大仏の大きさ・国会の議席・領海など、教科書の図を立体で見せられます。"),
        ("katei", "🏠", "家庭科", "季節や窓の向きによる日ざしのちがいを、部屋の模型で確かめられます。"),
        ("bijutsu", "🎨", "美術・図画工作", "透視図法の消失点や、色の三属性を、立体で回して確かめられます。"),
        ("taiiku", "🏃", "体育・保健体育", "トラックのスタート位置やコートの大きさを、場づくりの前に確かめられます。"),
        ("eigo", "🔤", "外国語・英語", "場所を表す前置詞や道案内、時制、比較を、絵と音声・動きでくり返し練習できます。"),
        ("gijutsu", "⚙️", "技術", "回転を往復に変える機構や、2進数のしくみを、動かしながら確かめられます。"),
        ("ongaku", "🎹", "音楽", "音階と和音のしくみを、けんばんの光と音で確かめられます。")]
UNIT = {
    "rippoutai-setsudan-3d": "中1 数学「空間図形」の発展・中学入試の算数",
    "kaitentai-3d": "中1 数学「空間図形（回転体）」",
    "toueizu-3d": "中1 数学「投影図」／中学 技術「製図」",
    "taiseki-kurabe-3d": "中1 数学「立体の体積と表面積」",
    "toukousen-3d": "中学 地理「地域調査の手法（地形図の読図）」",
    "jisa-chikyugi-3d": "中学 地理「世界各地との時差」",
    "chizu-zuhou-3d": "中学 地理「世界と日本の地域構成」／高校 地理総合",
    "kofun-ookisa-3d": "小6 社会・中学 歴史「古墳と大和政権」",
    "heya-hiatari-3d": "小5・6 家庭「快適な住まい方」／中学 家庭分野",
    "eigo-zenchishi-3d": "小5・6 外国語／中1 英語「場所を表す前置詞」",
    # ---- 2026-12-19 追加の20本 ----
    "chokuhoutai-taiseki-3d": "小5 算数「直方体や立方体の体積」",
    "kakuchu-enchu-3d": "小5 算数「角柱と円柱」／中1 数学「空間図形」",
    "seitamentai-3d": "中1 数学「空間図形（正多面体）」",
    "nejire-ichi-3d": "中1 数学「直線や平面の位置関係」",
    "sanheihou-kukan-3d": "中3 数学「三平方の定理（空間図形）」",
    "souji-taiseki-3d": "中3 数学「相似比と面積比・体積比」",
    "ensui-kyokusen-3d": "高校 数学C「二次曲線」／中学の発展",
    "kuukan-zahyou-3d": "小4 算数「位置の表し方」／高校 数学C「空間座標」",
    "mizu-kasa-3d": "小2 算数「かさ（L・dL・mL）」",
    "keido-ido-3d": "小5 社会／中学 地理「緯度と経度」",
    "daibutsu-ookisa-3d": "小6 社会・中学 歴史「大仏造営と聖武天皇」",
    "kokkai-giseki-3d": "小6 社会／中学 公民「国会」",
    "kisetsufu-yuki-3d": "小5 社会／中学 地理「日本の気候」",
    "chikei-shurui-3d": "小5 社会／中学 地理「日本の地形」",
    "kaiiki-eez-3d": "小5 社会／中学 地理・公民「日本の領域」",
    "toushi-zuhou-3d": "中学 美術「遠近感の表現（透視図法）」",
    "shikisou-rittai-3d": "中学 美術「色彩（色の三属性）」",
    "track-start-3d": "小・中 体育「陸上運動・陸上競技」／算数「円周」",
    "court-ookisa-3d": "小・中 体育「ボール運動・球技」／算数「面積」",
    "eigo-michi-annai-3d": "小5・6 外国語／中学 英語「道案内」",
    # ---- 2026-12-19 追加の中学生向け20本（動きを豊かにしたもの） ----
    "zukei-idou-3d": "中1 数学「平面図形（図形の移動）」",
    "ensui-tenkai-3d": "中1 数学「空間図形（おうぎ形・円すいの表面積）」",
    "gaikaku-wa-3d": "中2 数学「多角形の角」",
    "douten-mondai-3d": "中2 数学「一次関数の利用」",
    "hakohige-3d": "中2 数学「データの分布（箱ひげ図）」",
    "saikoro-2ko-3d": "中2 数学「確率」",
    "nijikansu-3d": "中3 数学「関数 y＝ax²」",
    "enshukaku-3d": "中3 数学「円周角と中心角」",
    "sanheihou-shoumei-3d": "中3 数学「三平方の定理」",
    "hyouhon-chousa-3d": "中3 数学「標本調査」",
    "nenpyou-3d": "小6 社会／中学 歴史「年代の表し方と時代区分」",
    "daikoukai-3d": "中学 歴史「ヨーロッパ人との出会い」",
    "sanken-bunritsu-3d": "小6 社会／中学 公民「三権分立」",
    "donto-shiki-3d": "中学 公民「選挙のしくみ（比例代表制）」",
    "juyou-kyoukyuu-3d": "中学 公民「市場経済と価格」",
    "eigo-jisei-3d": "中学 英語「時制（現在・過去・未来・現在完了）」",
    "eigo-hikaku-3d": "中学 英語「比較（比較級・最上級）」",
    "kikou-link-3d": "中学 技術「エネルギー変換の技術（機構）」",
    "nishinsu-3d": "中学 技術「情報の技術」／高校 情報Ⅰ",
    "waon-kenban-3d": "小5・6 音楽／中学 音楽「音階・調・和音」",
}
assert set(UNIT) == {p["slug"] for p in P.PAGES}
# 前からあるページで、理科以外の授業でも使える物（slug, 絵文字, 題名, 学年・単元, ひとこと）
EXTRA = [("tenkaizu-3d", "📦", "立体の展開図 3D", "小4〜6 算数・中1 数学", "展開図を組み立てて、どの辺とどの辺が重なるかを確かめる。"),
         ("taiseki-keisan", "🧮", "体積の計算", "小5・6 算数・中1 数学", "直方体・円柱・円すい・球の体積を、式つきで計算する。"),
         ("bunsuu-keisan", "➗", "分数の計算", "小5・6 算数", "通分・約分のとちゅうの式も見られる。"),
         ("sekai-jisa", "🕐", "世界の時差・いま何時？", "中学 地理", "世界の都市のいまの時刻を一覧で見る。"),
         ("chikyu-hiruyoru-3d", "🌍", "昼と夜の地球 3D", "中学 地理・理科", "いま昼の国・夜の国を地球儀で見る。"),
         ("jinko-pyramid", "📊", "日本の人口ピラミッド", "中学 地理・公民", "年ごとの人口ピラミッドの形の変化を見る。"),
         ("rekishi-ichimon-ittou", "📜", "中学歴史 一問一答", "中学 歴史", "時代ごとの一問一答で復習する。"),
         ("takasa-kurabe-3d", "🗼", "高さ比べ 3D", "学級活動・総合", "世界の建物や山の高さをならべてくらべる。")]
for e in EXTRA:
    assert os.path.isdir(os.path.join(ROOT, "sims", e[0])), e[0]
# 先生の道具（scripts/3d_lists/04_sensei.json の順。使う場面はここに書く）2026-12-24
SENSEI = json.load(io.open(os.path.join(HERE, "3d_lists", "04_sensei.json"), encoding="utf-8"))
SCENE = {"kyoushitsu-3d": "板書・机間指導・席がえ", "class-gae-3d": "クラス替え・編成の会議", "kotoba-ai-3d": "生成AIの授業・校内研修", "koe-3d": "学級開き・話の聞かせ方・録音", "taikei-3d": "運動会のダンス・表現・人文字"}
assert set(SCENE) == {x["slug"] for x in SENSEI}, "SCENE に使う場面を足してください"
GRAD = "background:linear-gradient(135deg,#eef2ff,#e0e7ff)"
TIPS = ["大型モニター・電子黒板に映して、予想 → 動かして確かめる → 言葉でまとめる、の流れで使えます。",
        "1人1台の端末（Chromebook・iPad・Windows）のブラウザでそのまま開けます。ログインもインストールもいりません。",
        "各ページの下に、学年・単元と授業の流れの例、よくある質問をのせています。",
        "立体は指やマウスで回せます。「真上から」などのボタンで、決まった向きにすぐ切りかえられます。"]
FAQ = [("授業で使うのに料金や申しこみは必要ですか？", "いりません。すべて無料で、ログインも不要です。授業・学級通信・研修でそのままお使いください。"),
       ("学校のタブレットでも動きますか？", "Chromebook・iPad・Windows のブラウザで動きます。古い端末では、3Dの動きがゆっくりになることがあります。"),
       ("どの学年・単元で使えますか？", "このページの各カードに、目安の学年と単元を書いています。教科書によってあつかう学年がちがう内容もあるので、お使いの教科書に合わせてください。"),
       ("理科の教材はありますか？", "あります。理科は学年・単元別の一覧ページに、小学校から高校までのシミュレーションをまとめています。"),
       ("ほしい教材をリクエストできますか？", "できます。リクエストのページから、教科と単元、見せたい場面を送ってください。")]


def card(slug, emoji, title, unit, use):
    return (f'<a class="sim-card" href="../sims/{slug}/"><div class="thumb" style="{GRAD}"><span class="emoji">{emoji}</span></div>'
            f'<div class="body"><div class="cat">{esc(unit)}</div><h3>{esc(title)}</h3><p>{esc(use)}</p><span class="go">授業で使う →</span></div></a>')


toc = "".join(f'<a class="rika-toc-item" href="#{k}">{ic} {esc(t)}</a>' for k, ic, t, _ in SUBJ) + '<a class="rika-toc-item" href="#sensei">🏫 先生の道具</a><a class="rika-toc-item" href="#extra">📚 ほかにも使えるページ</a>'
body = ""; part_ld = []
for k, ic, t, note in SUBJ:
    ps = [p for p in P.PAGES if p["subj"] == k]
    body += f'\n  <h2 class="lab-h2" id="{k}">{ic} {esc(t)}</h2>\n  <p class="rika-note">{esc(note)}</p>\n  <div class="lab-grid">' + "".join(card(p["slug"], p["emoji"], p["name"], UNIT[p["slug"]], p["card"]) for p in ps) + "</div>"
    part_ld += [{"@type": "WebApplication", "name": p["name"], "url": f'{BASE}/sims/{p["slug"]}/'} for p in ps]
body += '\n  <h2 class="lab-h2" id="sensei">🏫 先生の道具（学級づくり・校内研修）</h2>\n  <p class="rika-note">授業の教材ではなく、先生の仕事のための3Dです。後ろの席からの板書の見え方、クラス替えの分け方、声のとどき方、運動会の隊形移動などを、3Dで確かめられます。</p>\n  <div class="lab-grid">' + "".join(card(x["slug"], x["emoji"], x["title"], SCENE[x["slug"]], x["desc"]).replace("授業で使う →", "ためす →") for x in SENSEI) + "</div>"
part_ld += [{"@type": "WebApplication", "name": x["title"], "url": f'{BASE}/sims/{x["slug"]}/'} for x in SENSEI]
body += '\n  <h2 class="lab-h2" id="extra">📚 ほかにも授業で使えるページ</h2>\n  <p class="rika-note">3Dではないページもふくみます。</p>\n  <div class="lab-grid">' + "".join(card(*e) for e in EXTRA) + "</div>"

H1 = "授業で使える3D教材（算数・数学・社会・英語・技術・音楽・美術・体育・家庭科）"
title = "授業で使える3D教材50本｜小学校・中学校の算数・数学・社会・英語・技術・音楽ほか単元別【無料】｜シミュラボ"
desc = "直方体の体積、立方体の切断、ねじれの位置、三平方の定理、等高線、緯度と経度、時差、地形、大仏や古墳の大きさ、国会の議席、透視図法、色立体、トラックやコートの大きさ、英語の道案内。中学生向けには、図形の移動、円周角、三平方の定理の証明、箱ひげ図、三権分立、需要と供給、英語の時制と比較、リンク機構、2進数、音階と和音も。理科以外の授業で使える無料の3D教材50本を、教科・単元別にまとめました。ログイン不要で、学校のタブレットや電子黒板でそのまま使えます。"
lead = "黒板の図では伝わりにくい内容を、回して・切って・ならべて確かめられる3D教材です。算数・数学、社会、英語、技術、音楽、美術、体育、家庭科の授業で、電子黒板にも1人1台の端末にも使えます。中学生向けの20本は、ボタン1つで動きが始まります。"
J = lambda o: json.dumps(o, ensure_ascii=False)
ld1 = {"@context": "https://schema.org", "@type": "CollectionPage", "name": H1, "url": f"{BASE}/jugyou/", "description": desc, "inLanguage": "ja",
       "educationalLevel": "小学校・中学校・高等学校", "audience": {"@type": "EducationalAudience", "educationalRole": "teacher"}, "hasPart": part_ld}
ld2 = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
    {"@type": "ListItem", "position": 1, "name": "シミュラボ", "item": f"{BASE}/"}, {"@type": "ListItem", "position": 2, "name": H1, "item": f"{BASE}/jugyou/"}]}
ld3 = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
piyo = (f'\n  <div class="rika-tips"><strong>🐣 先生向け：教科ごとの授業での使い方</strong><br>どの単元で、どんな流れで使えるかを、教員向けブログ「ひよっこ教員向上委員会」にまとめています。 <a href="{PIYO}" target="_blank" rel="noopener" style="font-weight:800;">授業での使い方を見る →</a></div>' if PIYO else "")

# 枠（head・ヘッダー・フッター・CSS）は理科入口と同じ物を使う
rika = rd(os.path.join(ROOT, "rika", "index.html"))
style = re.search(r"<style>.*?</style>", rika, re.S).group(0)
header = re.search(r'<header class="site-header">.*?</header>', rika, re.S).group(0)
footer = re.search(r'<footer class="site-footer">.*?</html>', rika, re.S).group(0)
page = f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
    <link rel="icon" type="image/svg+xml" href="../favicon.svg">
    <link rel="icon" type="image/png" sizes="32x32" href="../favicon-32x32.png">
    <link rel="icon" type="image/png" sizes="16x16" href="../favicon-16x16.png">
    <link rel="apple-touch-icon" href="../apple-touch-icon.png">
    <meta property="og:site_name" content="シミュラボ">
    <meta property="og:url" content="{BASE}/jugyou/">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(H1)}">
<meta property="og:description" content="立方体を切る、地球儀を地図にひらく、大仏と小学生をならべる。理科以外の授業で使える無料の3D教材50本。">
<meta property="og:type" content="website">
    <meta property="og:image" content="{BASE}/ogp/jugyou.png">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:image" content="{BASE}/ogp/jugyou.png">
<link rel="stylesheet" href="../assets/style.css?v=4">
    <link rel="canonical" href="{BASE}/jugyou/">
    <meta property="og:locale" content="ja_JP">
    <meta name="robots" content="index,follow">
    <script type="application/ld+json">{J(ld1)}</script>
    <script type="application/ld+json">{J(ld2)}</script>
    <script type="application/ld+json">{J(ld3)}</script>
    <!-- ga4 -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-R72MT9H7PT"></script>
    <script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag("js",new Date());gtag("config","G-R72MT9H7PT");</script>
{style}
</head>
<body>
{header}
<main class="wrap">
  <nav class="breadcrumb" aria-label="breadcrumb"><a href="../">ホーム</a><span>›</span><span class="cur">{esc(H1)}</span></nav>
  <div class="sim-head">
    <span class="lab-badge">🏫 算数・数学／社会／美術／体育／家庭科／英語の授業向け</span>
    <h1>{esc(H1)}</h1>
    <p class="lead">{esc(lead)}</p>
  </div>
  <div class="rika-toc">{toc}</div>
  <div class="rika-tips"><strong>授業で使うときのヒント</strong><ul>{"".join(f"<li>{esc(t)}</li>" for t in TIPS)}</ul></div>
  <div class="rika-tips"><strong>🔬 理科の授業で使うなら</strong><br>理科は、小学校から高校までの単元別の一覧があります。 <a href="../rika/" style="font-weight:800;">理科のシミュレーション一覧を見る →</a></div>{piyo}
{body}

  <h2 class="lab-h2" id="faq">よくある質問</h2>
  {"".join(f"<h3>{esc(q)}</h3><p>{esc(a)}</p>" for q, a in FAQ)}
  <div class="rika-tips"><strong>🏫 学校・教材会社の方へ</strong><br>授業での利用は無料です。教材・学習アプリへの組み込みや、単元に合わせた新しい教材の制作も承ります。 <a href="../kyouiku/" style="font-weight:800;">くわしく見る →</a></div>
  <div class="rika-tips"><strong>授業で使いたい教材はありますか？</strong><br>教科と単元、見せたい場面を教えてください。 <a href="../request/" style="font-weight:800;">教材のリクエスト →</a></div>
</main>

{footer}
'''
os.makedirs(os.path.join(ROOT, "jugyou"), exist_ok=True)
wr(os.path.join(ROOT, "jugyou", "index.html"), page)
print("jugyou/index.html:", len(P.PAGES), "+", len(EXTRA))

# ---- トップの棚（rikaShelf の直後。既にあれば置き換え） ----
ip = os.path.join(ROOT, "index.html"); idx = rd(ip)
cards = "".join(f'<a class="related-card" href="sims/{p["slug"]}/"><span class="e">{p["emoji"]}</span><span>{esc(p["name"])}</span></a>' for p in P.PAGES[:8])
shelf = ('<section class="rank-wrap" id="jugyouShelf">\n    <div class="rank-head">\n      <h2>🏫 算数・社会・英語の授業で使える3D</h2>\n'
         '      <span class="note">教科・単元別</span>\n    </div>\n    <div class="related-grid">' + cards + '</div>\n'
         '    <div style="margin-top:10px;text-align:right;"><a href="jugyou/" style="font-weight:800;font-size:13px;">🏫 教科・単元別に見る →</a></div>\n  </section>')
if 'id="jugyouShelf"' in idx:
    idx = re.sub(r'<section class="rank-wrap" id="jugyouShelf">.*?</section>', lambda m: shelf, idx, count=1, flags=re.S)
else:
    m = re.search(r'<section class="rank-wrap" id="rikaShelf">.*?</section>', idx, re.S)
    assert m, "トップに rikaShelf が見つかりません"
    idx = idx[:m.end()] + "\n  " + shelf + idx[m.end():]
wr(ip, idx)
print("index.html: 棚を更新")

# ---- 理科入口から、こちらへの案内（1回だけ） ----
rp = os.path.join(ROOT, "rika", "index.html")
if "../jugyou/" not in rika:
    mk = '\n  <h2 class="lab-h2" id="faq">'
    assert rika.count(mk) == 1
    rika = rika.replace(mk, '\n  <div class="rika-tips"><strong>🏫 理科以外の授業で使うなら</strong><br>算数・数学、社会、家庭科、英語の授業で使える3D教材をまとめています。 <a href="../jugyou/" style="font-weight:800;">授業で使える3D教材を見る →</a></div>\n' + mk)
    wr(rp, rika); print("rika/index.html: 案内を追加")

# ---- sitemap ----
sp = os.path.join(ROOT, "sitemap.xml"); sm = io.open(sp, encoding="utf-8", newline="").read()
entry = f"<url><loc>{BASE}/jugyou/</loc><lastmod>{TODAY}</lastmod><changefreq>weekly</changefreq><priority>0.9</priority></url>"
if f"<loc>{BASE}/jugyou/</loc>" in sm:
    sm = re.sub(r"<url><loc>" + re.escape(BASE) + r"/jugyou/</loc>.*?</url>", entry, sm, count=1)
else:
    sm = sm.replace("</urlset>", "  " + entry + ("\r\n" if "\r\n" in sm else "\n") + "</urlset>")
for p in P.PAGES:  # 授業向け3Dの日付を今日に（どのページにも載る一覧が変わるため）
    sm = re.sub(r"(<loc>" + re.escape(f"{BASE}/sims/{p['slug']}/") + r"</loc><lastmod>)[^<]+", r"\g<1>" + TODAY, sm)
io.open(sp, "w", encoding="utf-8", newline="").write(sm)
print("sitemap.xml: /jugyou/")

# ---- OGP ----
ogp = os.path.join(ROOT, "ogp", "jugyou.png")
if not os.path.exists(ogp):
    gp = os.path.join(HERE, "gen_images.py"); src = rd(gp)
    ns = {"__file__": gp, "__name__": "gen_images_partial"}
    exec(compile(src[:src.index("\nSIMS = [") if "\nSIMS = [" in src else src.index("\nfor _m in")], gp, "exec"), ns)
    ns["make_ogp"](ogp, "授業で使える3D教材", "算数・数学／社会／英語／技術／音楽ほか 50本")
    print("ogp/jugyou.png を作成")
