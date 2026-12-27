"""/seisaku/（シミュレーター・診断ツールの制作のご相談）を作る（2026-10-18）。何度実行しても同じ結果。
本数（公開中・理科の授業向け）は index.html と units.json から数える。頭の部分（favicon・GA・広告タグ）は contact/index.html をそのまま使う。
あわせて、トップ・お問い合わせ・/rika/ のフッターや本文に /seisaku/ へのリンクを入れる（入っていれば何もしない）。
2026-12-27：「料金のめやす」・業種ごとの使い方・予算と時期の選択を追加。
値段は下の PLANS だけを直す（検索エンジン向けのデータ・よくある質問・フォームも同じ値から作る）。
/kyouiku/（学校・教材会社向け）と同じ意味の値段（1本5万円〜・3Dと複数場面30万円〜・使用許諾 年3万円〜）が食い違ったら、作らずに止まる。
見本のリンク先が無い・転送されている・検索に出さない設定のときも、作らずに止まる。
使い方: python scripts/build_seisaku.py
"""
import html as H
import io, json, os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
rd = lambda p: io.open(os.path.join(ROOT, p), encoding="utf-8").read()
def wr(p, s): io.open(os.path.join(ROOT, p), "w", encoding="utf-8", newline="").write(s)

idx = rd("index.html")
total = int(re.search(r"<b>(\d+)</b>本 公開中", idx).group(1))
U = json.load(io.open(os.path.join(ROOT, "scripts", "rika", "units.json"), encoding="utf-8"))
rika = len({it["id"] for s in U["sections"] for g in s["groups"] for it in g["items"]})

def h1(slug):
    m = re.search(r"<h1>(.*?)</h1>", rd(f"sims/{slug}/index.html"), re.S)
    return re.sub(r"<[^>]+>", "", m.group(1)).strip()

_red = {r["source"].strip("/").split("/")[1] for r in json.loads(rd("vercel.json"))["redirects"] if r["source"].startswith("/sims/")}
def check(slug):
    """見本として出してよいページか（公開中・転送なし・検索に出す設定）"""
    assert os.path.exists(os.path.join(ROOT, "sims", slug, "index.html")), f"見本のページが無い: {slug}"
    assert slug not in _red, f"見本のページが転送されている: {slug}"
    assert not re.search(r'name="robots"[^>]*noindex', rd(f"sims/{slug}/index.html")), f"検索に出さない設定のページ: {slug}"
    return slug

def ex(*slugs):
    slugs = [check(s) for s in slugs]
    return "".join(f'<a class="related-card" href="../sims/{s}/"><span class="e">↗</span><span>{H.escape(h1(s))}</span></a>' for s in slugs)

# ---- 料金のめやす（税別）。(アイコン, 名前, 最低額, 見せ方, 単位, 説明) ----
PLANS = [
    ("🧮", "計算・見積もりツール", 50000, "5万円〜", "／1本",
     ["数字を入れると、答えと内訳が出る道具", "入れる項目が少なく、1つの画面で終わるもの", "例：費用の概算、ローンの返済、必要な量の計算"]),
    ("🔮", "診断・クイズ", 80000, "8万円〜", "／1本",
     ["質問に答えると、タイプや点数が出る道具", "結果ごとに、案内する商品やサービスを変えられる", "質問と結果の文は、いただいた資料をもとに整理"]),
    ("🧊", "3D・複数の場面", 300000, "30万円〜", "／1本",
     ["立体で動かすもの、場面がいくつもあるもの", "例：製品や施設のしくみ、お店の経営ゲーム", "先に1場面だけ試作し、動きを確かめてから進行"]),
    ("🔧", "公開後の手直し", 5000, "月5,000円〜", "",
     ["料金・税率・文章などの入れ替え", "表示がくずれた、動かないときの確認と直し", "項目や機能を足すときは、別にお見積り"]),
]
INCLUDED = ["ご相談とお見積り（無料）", "計算式や質問の整理", "触れる試作", "計算の答え合わせ", "スマホ・タブレット・パソコンでの表示の確認",
            "1つのHTMLファイルでの納品（3Dは必要な部品もまとめた一式）", "設置のお手伝い", "納品後1か月の修正"]
EXTRA = ["問い合わせフォーム・予約・表計算などとの連携", "結果をPDFやメールで渡すしくみ", "写真・イラスト・長い文章を新しく用意すること", "外国語版",
         "専門家に内容を見てもらう費用（監修）", "サーバー・独自ドメインなどの実費", "試作で決めた後の、大きな変更"]
PERIOD = "1本あたり3〜5週間がめやす"   # /kyouiku/ と同じ

# /kyouiku/ と値段・期間が食い違っていないか
_ky = rd("scripts/build_kyouiku.py")
for w in ('"5万円〜", "／1本"', "3D・複数場面のものは 30万円〜", '"年3万円〜", "／1本"', "納品後1か月の修正を含む", PERIOD, "<i>約1週間</i>", "<i>2〜3週間</i>"):
    assert w in _ky, f"/kyouiku/ と料金・期間が食い違う: {w}"

TITLE = "シミュレーター・診断ツールの制作と料金｜計算ツール5万円〜・診断8万円〜｜シミュラボ"
DESC = (f"計算・見積もりツールは5万円〜、診断・クイズは8万円〜、3D・複数の場面は30万円〜（税別のめやす）。企画から制作・設置まで承ります。"
        f"シミュラボで公開中の{total}本と同じ作り方で、貴社サイトに置ける形で納品します。")

KINDS = [
    ("🧮", "計算・見積もりツール", "住宅ローン・引っ越し費用・電気代など、数字を入れると答えと内訳が出るツール。商品やサービスの「自分の場合はいくら？」に答えて、問い合わせにつなげます。",
     ex("jutaku-loan", "hikkoshi-hiyou", "denkidai-keisan")),
    ("🔮", "診断・クイズ", "質問に答えるとタイプや点数が出る診断コンテンツ。シェアされやすく、結果ごとにおすすめの商品・サービスへ案内できます。",
     ex("doubutsu-type", "stress-check", "ticket-tousen")),
    ("🔬", "学習・教材シミュレーション", f"授業や研修で、見えないものを動かして見せる教材。理科の授業向けは小学校〜高校の単元別に{rika}本を公開し、学校のタブレットで実際に使われています。<a href=\"../kyouiku/\">学校・教材会社の方へ →</a>",
     ex("tsuki-michikake", "kiroku-timer", "chuwa-ion")),
    ("🗾", "ライブデータ・防災", "気象庁・国土地理院などの公開データを読み込み、その日・その場所の値を表示するツール。自治体や防災・不動産の情報発信に。",
     ex("kaibatsu-check", "jishin-live", "shio-live")),
]

# ---- 業種ごとの見本（リンク先は公開中のページ。実績ではなく「こう使える」の例）----
GYOSHU = [
    ("🏠", "工務店・リフォーム", "箇所ごとの金額を御社の価格に替えて、現地調査を申し込む前の概算に。", ("reform-hiyou", "heya-hiatari-3d")),
    ("🔑", "不動産", "物件のページに置いて、初期費用や無理のない家賃をその場で確かめてもらう。", ("chintai-shoki", "yachin-tekisei", "chintai-mochiie")),
    ("💇", "美容・サロン", "メニューと通う回数を選ぶと、1年分の費用やコースの総額が出る案内に。", ("biyou-iji", "datsumo-sougaku")),
    ("📚", "塾・習い事", "講習や教材もふくめた年間の費用を先に見せて、体験授業の申し込みへ。", ("juku-nenkan", "kid-naraigoto", "hitsuyo-hensachi")),
    ("⚖️", "士業（社労士・税理士など）", "一般的な計算を自分でしてもらい、個別の相談は先生へつなぐ入口に。", ("shakaihoken-ryou", "roudou-bunpai", "loan-koujo")),
    ("🏛️", "自治体・防災", "住所や条件を入れて、まちの数字や災害への備えを自分のこととして見てもらう。", ("kaibatsu-check", "shinsui-fukasa-3d", "jinko-pyramid")),
    ("🍜", "飲食・店舗の支援", "席数や客単価を動かして、開業の相談や研修で売上のしくみを体験してもらう。", ("kaiten", "neage", "inshoku-keiei")),
    ("🚗", "車の販売・整備", "車検や維持費の内訳を見せて、見積もりや来店の予約へ。", ("shaken-hiyou", "kuruma-iji", "kuruma-yosan")),
]
BUDGETS = ["まだ決まっていない", "5万円くらい", "5万〜10万円", "10万〜30万円", "30万円以上"]
WHENS = ["決まっていない・相談したい", "できるだけ早く", "1〜2か月以内", "3か月以内", "それより後"]

FAQS = [
    ("自社のサイトに置けますか？", "はい。1つのHTMLファイル（外部のライブラリなし。3Dのものは必要な部品もまとめた一式）で納品するので、WordPress・Wix・自社CMSなどに設置できます。iframeで埋め込む形や、単独のページとしての納品もできます。"),
    ("スマホやタブレットで動きますか？", "はい。シミュラボの全ページと同じく、スマホ・タブレット（iPad・Chromebook）・パソコンのブラウザで動き、指でも操作できるように作ります。"),
    ("入力した個人情報はどうなりますか？", "計算は利用者の端末の中だけで行い、サーバーには送りません。入力内容を問い合わせフォームに引き継ぐなどの連携が必要な場合は、ご相談のうえで設計します。"),
    ("料金や期間はどれくらいですか？", f"計算・見積もりツールは{PLANS[0][3]}、診断・クイズは{PLANS[1][3]}、3Dや複数の場面があるものは{PLANS[2][3]}（いずれも1本・税別のめやす）です。期間は{PERIOD}で、最初の約1週間で触れる試作をお見せし、その後2〜3週間で仕上げます。内容をうかがってからお見積りを出し、ご了承をいただいてから作り始めます。"),
    ("できあがった後の修正はできますか？", f"はい。納品後1か月の修正は料金に入っています。その後の数値や文言の入れ替えは、{PLANS[3][3]}（税別のめやす）で承ります。項目や機能を足すときは、別にお見積りします。"),
    ("料金に入っていないものはありますか？", "・".join(EXTRA[:4]) + "などは、別にお見積りします。必要なものは、作り始める前のお見積りに書き出します。"),
    ("いま公開されているシミュレーターを、そのまま使えますか？", "はい。理科のシミュレーションは、使用許諾（埋め込み・ファイル提供）を1本あたり年3万円〜（税別のめやす）でご案内しています。それ以外の道具も、御社の数字や色に合わせて作り直す形でご相談いただけます。"),
]

# ---- 頭（contact と同じ部品を使い、ページ固有のところだけ差し替える）----
c = rd("contact/index.html")
head = c[:c.index("</head>")]
head = re.sub(r"<title>.*?</title>", f"<title>{TITLE}</title>", head, flags=re.S)
head = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{DESC}">', head)
head = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="シミュレーター・診断ツールの制作｜シミュラボ">', head)
head = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="計算ツール・診断コンテンツ・学習用シミュレーションを、企画から制作・設置まで承ります。">', head)
head = head.replace(f"{BASE}/contact/", f"{BASE}/seisaku/").replace("/ogp/contact.png", "/ogp/seisaku.png")
head = head.replace('"name": "広告掲載・タイアップ"', '"name": "シミュレーター・診断ツールの制作"')
ld_service = {"@context": "https://schema.org", "@type": "Service", "name": "シミュレーター・診断ツールの制作",
              "serviceType": "Webシミュレーター・計算ツール・診断コンテンツ・教材シミュレーションの企画制作",
              "provider": {"@type": "Organization", "name": "シミュラボ", "url": BASE + "/"},
              "areaServed": "JP", "url": BASE + "/seisaku/", "description": DESC,
              "hasOfferCatalog": {"@type": "OfferCatalog", "name": "料金のめやす（税別）", "itemListElement": [
                  {"@type": "Offer", "itemOffered": {"@type": "Service", "name": t + ("の制作" if u else "")},
                   "priceSpecification": {"@type": "UnitPriceSpecification", "minPrice": n, "priceCurrency": "JPY",
                                          "valueAddedTaxIncluded": False, "unitText": "1本" if u else "1か月"}}
                  for _, t, n, _, u, _ in PLANS]}}
ld_faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQS]}
head += ('    <style>\n'
 '#ryokin,#gyoshu,#form{scroll-margin-top:76px}\n'
 '#form .row{margin-bottom:18px}#form .row .field{margin-bottom:0}\n'
 '.sk-cta{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}.sk-cta .btn{width:auto;padding:12px 22px}\n'
 '.sk-menu{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}\n'
 '.sk-plan{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px 15px 14px}\n'
 '.sk-plan.hi{border:2px solid var(--accent)}\n'
 '.sk-plan h3{margin:0 0 6px;font-size:16px;line-height:1.45}\n'
 '.sk-plan .p{font-size:25px;font-weight:800;line-height:1.25;color:var(--teal-d);font-variant-numeric:tabular-nums;white-space:nowrap}.sk-plan.hi .p{color:var(--accent)}\n'
 '.sk-plan .p small{font-size:13px;color:var(--ink-3);font-weight:700}\n'
 '.sk-plan ul,.sk-io ul{margin:10px 0 0;padding-left:1.15em;font-size:13px;line-height:1.75;color:var(--ink)}\n'
 '.sk-io{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:14px}\n'
 '.sk-io>div{background:var(--bg);border:1px solid var(--line);border-radius:14px;padding:15px 16px 14px}\n'
 '.sk-io h3{margin:0;font-size:15px}.sk-io li{padding:1px 0}\n'
 '.sk-note{font-size:12.5px;color:var(--ink-2);margin:12px 0 0;line-height:1.8}\n'
 '.sk-gy{display:grid;grid-template-columns:1fr 1fr;gap:12px}\n'
 '.sk-gy>div{border:1px solid var(--line);border-radius:14px;padding:15px 16px 12px;background:var(--card)}\n'
 '.sk-gy h3{margin:0 0 5px;font-size:15.5px}.sk-gy p{margin:0 0 8px;font-size:13.5px;line-height:1.75;color:var(--ink-2)}\n'
 '.sk-gy a{display:flex;align-items:center;min-height:40px;padding:4px 0;border-top:1px solid var(--line);font-size:13.5px;font-weight:700;line-height:1.5;text-decoration:none;color:var(--teal-d)}.sk-gy a:hover{text-decoration:underline}\n'
 '.sk-steps{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;counter-reset:s}\n'
 '.sk-steps div{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:13px 13px 12px;counter-increment:s}\n'
 '.sk-steps div::before{content:counter(s);display:inline-flex;width:24px;height:24px;border-radius:50%;background:var(--accent);color:#fff;font-weight:800;font-size:13px;align-items:center;justify-content:center;margin-bottom:6px}\n'
 '.sk-steps b{display:block;font-size:15px}.sk-steps i{font-style:normal;font-size:12px;font-weight:800;color:var(--teal-d)}.sk-steps p{margin:4px 0 0;font-size:12.5px;color:var(--ink-2);line-height:1.6}\n'
 '@media(max-width:860px){.sk-menu{grid-template-columns:1fr 1fr}.sk-steps{grid-template-columns:1fr 1fr}}\n'
 '@media(max-width:600px){.sk-menu,.sk-io,.sk-gy{grid-template-columns:1fr}.sk-cta .btn{flex:1 1 auto;padding:12px 12px;font-size:14.5px}}\n'
 '    </style>\n'
 '    <script type="application/ld+json">' + json.dumps(ld_service, ensure_ascii=False) + "</script>\n"
         '    <script type="application/ld+json">' + json.dumps(ld_faq, ensure_ascii=False) + "</script>\n")
header = c[c.index("</head>"):c.index('<main class="wrap">')]

cards = "".join(f'''      <div class="menu-card">
        <div class="ic">{ic}</div>
        <h3>{t}</h3>
        <p>{d}</p>
        <div class="related-grid" style="margin-top:12px;grid-template-columns:1fr;">{links}</div>
      </div>
''' for ic, t, d, links in KINDS)
faq_dl = "".join(f"<dt>{q}</dt><dd>{a}</dd>" for q, a in FAQS)
plans = "".join(f'''<div class="sk-plan{' hi' if i == 0 else ''}"><h3>{ic} {t}</h3><div class="p">{p}<small>{u}</small></div><ul>{''.join(f'<li>{b}</li>' for b in bl)}</ul></div>''' for i, (ic, t, _, p, u, bl) in enumerate(PLANS))
lis = lambda xs: "".join(f"<li>{x}</li>" for x in xs)
gyoshu = "".join(f'''<div><h3>{ic} {t}</h3><p>{d}</p>{"".join(f'<a href="../sims/{check(s)}/">{H.escape(h1(s))} →</a>' for s in sl)}</div>''' for ic, t, d, sl in GYOSHU)
sel = lambda xs: "".join(f'<option value="{x}">{x}</option>' for x in xs)
opts = "".join(f'<option value="{t}">{t}</option>' for _, t, _, _ in KINDS) + '<option value="まだ決まっていない・相談したい">まだ決まっていない・相談したい</option>'

main = f'''<main class="wrap">

  <nav class="breadcrumb" aria-label="breadcrumb"><a href="../">ホーム</a><span>›</span><span class="cur">シミュレーター・診断ツールの制作</span></nav>

  <div class="sim-head">
    <div class="cat">FOR BUSINESS</div>
    <h1>シミュレーター・診断ツールの制作</h1>
    <p class="lead">計算・見積もりツール、診断コンテンツ、授業や研修で使う学習シミュレーション、公開データを使ったライブ表示などを、企画から制作・設置まで承ります。シミュラボで公開している{total}本と同じ作り方で、貴社のサイトに置ける形で納品します。</p>
    <div class="sk-cta">
      <a class="btn btn-primary" href="#ryokin">料金のめやすを見る</a>
      <a class="btn btn-ghost" href="#form">相談する（無料）</a>
    </div>
  </div>

  <section class="panel">
    <div class="statline" style="margin-top:0;">
      <div class="stat"><div class="k">公開中のシミュレーター</div><div class="v">{total}本</div></div>
      <div class="stat"><div class="k">理科の授業向け（小〜高）</div><div class="v">{rika}本</div></div>
      <div class="stat"><div class="k">動く端末</div><div class="v" style="font-size:16px;">スマホ・タブレット・PC</div></div>
    </div>
    <p style="font-size:13.5px;color:var(--ink-2);margin:14px 0 0;line-height:1.8;">すべてブラウザだけで動き、ログインやアプリのインストールは不要です。入力した内容は端末の中で計算し、サーバーには送りません。</p>
  </section>

  <section class="panel" id="ryokin">
    <h2>💰 料金のめやす（税別）</h2>
    <div class="sk-menu">{plans}</div>
    <div class="sk-io">
      <div><h3>⭕ 料金に入っているもの</h3><ul>{lis(INCLUDED)}</ul></div>
      <div><h3>➕ 別にお見積りするもの</h3><ul>{lis(EXTRA)}</ul></div>
    </div>
    <p class="sk-note">※ 金額はすべて税別のめやすです。項目の数や見せ方で変わるため、お見積りを出し、ご了承をいただいてから作り始めます。<br>※ 理科の教材の制作や、いまあるシミュレーションの使用許諾（1本 年3万円〜）は<a href="../kyouiku/">学校・教材会社の方へ</a>をご覧ください。</p>
  </section>

  <section class="panel" id="gyoshu">
    <h2>🏢 御社なら、こう使えます</h2>
    <p style="margin:0 0 14px;font-size:13.5px;line-height:1.8;color:var(--ink-2)">下のリンクは、シミュラボで公開中の道具です。中の数字・文章・色を御社向けに変えた形を思いうかべながら、触ってみてください。</p>
    <div class="sk-gy">{gyoshu}</div>
  </section>

  <section class="panel">
    <h2>🛠️ 作れるもの（下は公開中の作例です）</h2>
    <div class="menu-grid" style="grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));">
{cards}    </div>
  </section>

  <article class="article">
    <h2>こんな目的に使えます</h2>
    <ul>
      <li><b>検索やAIからの集客</b>：「〇〇 計算」「〇〇 シミュレーション」で調べる人に、答えそのものを出すページは見られやすく、AIの回答に引用されることもあります。</li>
      <li><b>問い合わせ・資料請求につなげる</b>：結果のすぐ下に「くわしく相談する」を置き、自分ごとになったタイミングで案内できます。</li>
      <li><b>授業・研修・説明会</b>：電子黒板やタブレットで、条件を変えると結果が変わる様子をその場で見せられます。</li>
      <li><b>展示・イベント</b>：タブレット1台で、来場者が触って遊べるコンテンツとして使えます。</li>
    </ul>
    <h2>納品の形</h2>
    <table>
      <tr><th>形</th><th>内容</th></tr>
      <tr><td>貴社サイトに設置</td><td>1つのHTMLファイル（外部ライブラリなし。3Dは必要な部品もまとめた一式）で納品。WordPressなどに設置、またはiframeで埋め込み。</td></tr>
      <tr><td>単独のページ</td><td>独自ドメインやキャンペーンページとして公開。</td></tr>
      <tr><td>シミュラボで共同公開</td><td>シミュラボ上に貴社提供のシミュレーターとして掲載（タイアップ）。</td></tr>
    </table>
  </article>

  <section class="panel">
    <h2>⏱️ 進め方（{PERIOD}）</h2>
    <div class="sk-steps">
      <div><b>ご相談・お見積り</b><i>無料</i><p>作りたいもの・使う場面・置き場所をうかがい、金額をお出しします。</p></div>
      <div><b>企画と試作</b><i>約1週間</i><p>計算式や質問を整理し、触れる試作を先にお見せします。</p></div>
      <div><b>制作・確認</b><i>2〜3週間</i><p>計算の答え合わせと、スマホ・タブレットでの表示を確認して仕上げます。</p></div>
      <div><b>公開・改良</b><i>公開後</i><p>設置のお手伝いと、使われ方の計測（任意）まで。</p></div>
    </div>
  </section>

  <section class="panel" id="form">
    <h2>✉️ 制作のご相談</h2>
    <div class="field">
      <label>会社名・団体名 <span class="hint">（任意）</span></label>
      <input type="text" id="company" placeholder="例：株式会社○○／○○市">
    </div>
    <div class="row">
      <div class="field">
        <label>ご担当者名 <span class="hint">（必須）</span></label>
        <input type="text" id="person" placeholder="例：山田 太郎">
      </div>
      <div class="field">
        <label>メールアドレス <span class="hint">（必須）</span></label>
        <input type="email" id="email" placeholder="例：you@example.com">
      </div>
    </div>
    <div class="field">
      <label>作りたいもの <span class="hint">（必須）</span></label>
      <select id="type">{opts}</select>
    </div>
    <div class="row">
      <div class="field">
        <label for="budget">ご予算 <span class="hint">（税別・だいたいで大丈夫です）</span></label>
        <select id="budget">{sel(BUDGETS)}</select>
      </div>
      <div class="field">
        <label for="when">公開したい時期</label>
        <select id="when">{sel(WHENS)}</select>
      </div>
    </div>
    <div class="field">
      <label>ご相談内容 <span class="hint">（必須）</span></label>
      <textarea id="message" placeholder="作りたいもの・使う場面・置きたいサイトのアドレスなどをご記入いただけるとスムーズです。"></textarea>
    </div>
    <button class="btn btn-primary" id="sendBtn">この内容で相談する</button>
    <p id="formNote" style="font-size:13px;color:var(--ink-2);margin:14px 0 0;text-align:center;">送信ボタンを押すと、メールソフトが起動します。</p>
    <p style="font-size:13px;color:var(--ink-2);margin:10px 0 0;text-align:center;">広告掲載・記事タイアップのご相談は<a href="../contact/">こちら</a></p>
  </section>

  <article class="article">
    <h2>よくあるご質問</h2>
    <dl class="faq">{faq_dl}</dl>
  </article>

</main>
'''

footer = c[c.index('<footer class="site-footer">'):c.index("<script>\n(() => {")]
js = c[c.index("<script>\n(() => {"):]
js = js.replace("const subject = `【シミュラボ】広告掲載・タイアップのお問い合わせ（${$('type').value}）`;",
                "const subject = `【シミュラボ】制作のご相談（${$('type').value}）`;")
_type = "`■ご相談の種類：${$('type').value}\\n` +\n"
assert _type in js
js = js.replace(_type, _type + "      `■ご予算（税別）：${$('budget').value}\\n` +\n      `■公開したい時期：${$('when').value}\\n` +\n")
js = js.replace("■ご相談の種類：", "■作りたいもの：").replace("■会社名・媒体名：", "■会社名・団体名：")
assert "制作のご相談" in js
# ほかのページから #ryokin・#form つきで来たとき、その場所から見せる
js = js.replace("<script>\n(() => {", "<script>\naddEventListener('DOMContentLoaded', () => { const t = location.hash && document.getElementById(location.hash.slice(1)); if (t) t.scrollIntoView({ behavior: 'instant' }); });\n(() => {", 1)
os.makedirs(os.path.join(ROOT, "seisaku"), exist_ok=True)
wr("seisaku/index.html", head + header + main + "\n" + footer + js)
print(f"seisaku/index.html（公開中{total}本・理科{rika}本）")

# ---- OGP ----
p = os.path.join(ROOT, "ogp", "seisaku.png")
if not os.path.exists(p):
    gen = os.path.join(ROOT, "scripts", "gen_images.py"); ns = {"__file__": gen}
    exec(compile(rd("scripts/gen_images.py").split("\nSIMS = [")[0], gen, "exec"), ns)
    ns["make_ogp"](p, "シミュレーター・診断ツールの制作", "FOR BUSINESS", underline="制作")
    print("OGP:", p)

# ---- 導線（入っていなければ足す）----
LINK = '<a href="seisaku/">シミュレーター制作のご相談</a>'
t = rd("index.html")
if "seisaku/" not in t:
    t = t.replace('      <a href="contact/">広告掲載・タイアップ</a>\n', '      ' + LINK + '\n      <a href="contact/">広告掲載・タイアップ</a>\n', 1)
    assert "seisaku/" in t; wr("index.html", t); print("トップのフッターにリンク")
t = rd("contact/index.html")
if "../seisaku/" not in t:
    t = t.replace('<h3>オリジナル診断ツール制作</h3>\n        <p>貴社専用のシミュレーター／診断ツールを共同で企画・開発。リード獲得や販促に。</p>',
                  '<h3>オリジナル診断ツール制作</h3>\n        <p>貴社専用のシミュレーター／診断ツールを共同で企画・開発。リード獲得や販促に。<a href="../seisaku/">くわしくはこちら →</a></p>', 1)
    assert "../seisaku/" in t; wr("contact/index.html", t); print("お問い合わせからリンク")
