# -*- coding: utf-8 -*-
"""「飲食店経営シミュレーター」（リクエスト 3029012da6）のページを書き出す。
   python -X utf8 scripts/gen_inshoku_keiei.py  →  python -X utf8 scripts/_patch_fig3d.py inshoku-keiei
   主役の3D = sims/inshoku-keiei/view3d.js、解説の図 = sims/inshoku-keiei/figs.js。お金と1日の計算はこのページの window.KE だけが持つ"""
import html as H, io, json, os, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "inshoku-keiei"
NAME = "飲食店経営シミュレーター"
CAT = "お金・時間"
REQ = "飲食店経営シミュレーター"   # 読者のリクエスト（原文のまま）
TITLE = "飲食店経営シミュレーター 3D｜この店はもうかる？赤字？1日あと何人で黒字かが分かる｜シミュラボ"
DESC = ("席の数・客単価・家賃・人件費・材料費を決めると、ミニチュアの店の1日が3Dで動く無料の飲食店経営シミュレーター。"
        "昼と夜のこみ具合、満席で帰る人、1か月に残るお金、黒字と赤字の境目（損益分岐点）が「1日あと何人」で分かります。公的な調査の平均ともくらべられます。")
OG_T = "飲食店経営シミュレーター\n黒字まで、1日あと何人？"
OG_D = "席・客単価・家賃・スタッフを決めると、ミニチュアの店の1日が動きだす。1か月に残るお金が立体で見える。"
LEAD = "小さな店の1日を見ながら、<b>「この条件だと、もうかる？赤字？」</b>をたしかめる計算機です。席の数を変えると、店の広さも席も本当に変わります。"
NOTE = ("費用の割合・最低賃金・料理の値段は公的な資料をもとにしています。お客さんが来る時間、食べる時間、料理にかかる時間は「設定（めやす）」です。店や人の大きさは模式図です。"
        "結果はしくみを知るための計算で、実際の店のもうけを約束するものではありません。")


def a(url, t=None): return f'<a href="{url}" target="_blank" rel="noopener">{t or url}</a>'


U = dict(
    jfc="https://www.jfc.go.jp/n/findings/pdf/sme_findings2_08b.pdf",
    jfci="https://www.jfc.go.jp/n/findings/shihyou_kekka_m_index.html",
    jfch="https://www.jfc.go.jp/n/findings/pdf/sme_findings2_01.pdf",
    teb="https://www.jfc.go.jp/n/finance/sougyou/pdf/sougyou_tebiki_insyoku2308.pdf",
    chu="https://www.e-stat.go.jp/stat-search/files?page=1&toukei=00553010&tstat=000001019842",
    mw="https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/koyou_roudou/roudoukijun/minimumichiran/index.html",
    mwp="https://www.mhlw.go.jp/stf/newpage_75950.html",
    kou="https://www.stat.go.jp/data/kouri/doukou/3.htm",
    jnet="https://j-net21.smrj.go.jp/startup/guide/restaurant/food08.html",
)

# 店の種類。cost=売上原価の割合・lab=人件費の割合・exp=諸経費の割合（公庫 2025年度調査の平均値・%）。
# price=客単価（税ぬき）は 小売物価統計調査 2026年11月の値段の組み合わせ ÷1.1 を10円単位にしたもの
# seats/guests/staff/open/close/stay/w1/w2/add/pt/prof は「設定（めやす）」
TYPES = {
    "ramen": dict(n="ラーメン", e="🍜", jn="中華料理店", jc=109, cost=35.0, lab=33.6, exp=29.7, op=-1.0, bep=102.6, price=780, seats=14, guests=95, staff=2,
                  open=660, close=1260, stay=20, w1=5, w2=2, add=[], pt=[1, 1, 1, 2], prof=[12, 22, 13, 5, 3, 4, 9, 14, 12, 6], pr="ラーメン763円＋4人に1人がぎょうざ392円"),
    "cafe": dict(n="カフェ", e="☕", jn="喫茶店", jc=35, cost=28.1, lab=29.8, exp=34.1, op=-2.2, bep=104.6, price=830, seats=18, guests=88, staff=2,
                 open=540, close=1140, stay=50, w1=4, w2=2, add=[], pt=[1, 2, 1, 2, 1, 2], prof=[5, 6, 8, 13, 12, 14, 16, 13, 8, 5], pr="コーヒー513円＋2人に1人がサンドイッチ800円"),
    "teisyoku": dict(n="定食", e="🍚", jn="一般食堂", jc=35, cost=36.0, lab=31.5, exp=33.4, op=-4.2, bep=108.0, price=1010, seats=20, guests=86, staff=2,
                     open=660, close=1260, stay=30, w1=6, w2=2, add=[], pt=[1, 1, 2, 1], prof=[14, 25, 14, 4, 2, 3, 8, 13, 11, 6], pr="しょうが焼き定食1,113円"),
    "izakaya": dict(n="居酒屋", e="🏮", jn="酒場・ビヤホール", jc=212, cost=32.2, lab=32.2, exp=32.9, op=-1.8, bep=103.8, price=2530, seats=30, guests=35, staff=3,
                    open=1020, close=1380, stay=100, w1=4, w2=3, add=[[0.25, 4], [0.55, 4]], pt=[2, 3, 2, 4, 2], prof=[12, 24, 28, 20, 12, 4], pr="ビール693円×2＋やきとり202円×5＋ぎょうざ392円"),
}
RENT = 5.7   # 売上に対する地代家賃の割合（中小企業実態基本調査 令和6年度・飲食店・法人）
for t_ in TYPES.values():
    t_["oth"] = round(t_["exp"] - RENT, 1)          # 光熱費など ＝ 諸経費 − 家賃
    t_["othS"] = round(t_["oth"] / 100 * t_["guests"] * t_["price"] * 25 / t_["seats"], 2)   # 1席あたり・1か月


def model(k, **o):
    """記事の数字を、ページのJSと同じ式で作る（はじめの設定では満席で帰る人は0人）"""
    t = TYPES[k]; g = o.get("guests", t["guests"]); days = 25
    sales = g * t["price"] * days; mat = sales * t["cost"] / 100; lab = t["staff"] * 1177 * ((t["close"] - t["open"]) / 60 + 2) * days
    rent = 8000 * t["seats"]; oth = t["othS"] * t["seats"]; m = t["price"] * (1 - t["cost"] / 100); fix = lab + rent + oth
    return dict(g=g, sales=sales, mat=mat, lab=lab, rent=rent, oth=oth, m=m, fix=fix, left=sales - mat - fix, be=fix / m / days)


R_ = model("ramen")
man = lambda x: f"{x / 1e4:,.1f}万円"
import math
BE = math.ceil(R_["be"])

FAQ = [
    ("飲食店の損益分岐点（黒字と赤字の境目）は、どう計算しますか？", "「毎月決まって出るお金（人件費・家賃・光熱費など）」を「1人のもうけ（客単価−材料費）」で割ると、1か月に必要なお客さんの数が出ます。営業日数で割れば1日の人数です。このページの3Dでは、店の前に立つ「すけた人」がその足りない人数です。"),
    ("飲食店はもうかりますか？", "店によって大きくちがいます。日本政策金融公庫の2025年度の調査では、一般飲食店464社の売上高営業利益率の平均はマイナス2.2%でした。黒字で、しかも借金より財産が多い会社は464社のうち166社（約36%）です。"),
    ("材料費（原価率）は、売上の何%くらいですか？", "日本政策金融公庫の2025年度の調査の平均では、喫茶店が約28%、中華料理店が約35%、一般食堂が約36%、酒場・ビヤホールが約32%です（100%から売上高総利益率を引いた値）。"),
    ("家賃は売上の何%くらいですか？", "中小企業庁の調査（令和6年度の決算）では、飲食店の会社の地代家賃は売上の約5.7%でした。自分の建物で営業していて家賃がない店もふくむ平均なので、借りている店はこれより高くなりやすいです。"),
    ("席をふやせば、もうかりますか？", "満席で帰る人がいるときは、売上がふえることがあります。でも、席が空いているなら売上は変わらず、家賃や光熱費だけがふえます。上の「④くらべる」で試せます。"),
    ("1日の回転数とは何ですか？", "1つの席に、1日で何人のお客さんがすわったかです。20席の店に80人来たら4回転です。1日の売上は「客単価×席の数×回転数」で計算できます。"),
    ("計算の「残り」は、そのまま店主のもうけですか？", "ちがいます。このページでは店主が働く分も時給で人件費に入れています。残りから、税金、借りたお金の返済、こわれた道具の買いかえなどを出します。"),
]

REL = [("kaiten", "🔄", "回転率シミュレーター"), ("kyakutanka-keisan", "🧾", "客単価計算機"), ("neage", "🏷️", "値上げ客数シミュレーター"),
       ("shutten", "📍", "出店集客シミュレーター"), ("infure", "💴", "物価2倍シミュレーター"), ("if-company", "🏢", "もしあなたが会社だったら")]


def row(k):
    t = TYPES[k]
    return f"<tr><td>{t['jn']}<br><small>{t['jc']}社</small></td><td>{t['cost']}%</td><td>{t['lab']}%</td><td>{t['exp']}%</td><td>{t['op']}%</td></tr>".replace(">-", ">−")


ARTICLE = f"""
    <h2>この店は、もうかる？　答えの出し方（結論）</h2>
    <p>黒字か赤字かは、<b>「お客さん1人のもうけ × 人数」が、「毎月決まって出るお金」をこえるか</b>で決まります。1人のもうけとは、客単価（1人が払う金額）から材料費を引いた残りです。</p>
    <p class="ke-eq">1日に必要な人数 ＝ 毎月決まって出るお金 ÷ 営業日数 ÷（客単価 − 材料費）</p>
    <p>はじめに出てくるラーメン店で計算してみます。客単価は{TYPES['ramen']['price']}円、材料費は35%なので、1人のもうけは<b>{R_['m']:.0f}円</b>。人件費・家賃・光熱費などは1か月に{man(R_['fix'])}で、25日で割ると1日<b>{R_['fix'] / 25:,.0f}円</b>です。{R_['fix'] / 25:,.0f} ÷ {R_['m']:.0f} ≒ {R_['be']:.1f}。つまり<b>1日{BE}人</b>でやっと「トントン（損益分岐点）」です。{R_['g']}人だと、1か月で約{man(-R_['left'])}足りません。</p>
    <p id="keA1">{BE}人目までのもうけは、ぜんぶ家賃や人件費に消えます。<b>残りがふえはじめるのは、{BE + 1}人目から</b>です。</p>

    <h2>公的な調査では、飲食店の平均は「赤字ぎりぎり」</h2>
    <p>日本政策金融公庫が、小さな会社の決算を集めた2025年度の調査（2026年8月に掲載）があります。平均は次のとおりです。</p>
    <div class="tbl-scroll"><table class="seo-table"><thead><tr><th>店の種類</th><th>材料費など</th><th>人件費</th><th>諸経費（家賃・光熱費など）</th><th>営業利益</th></tr></thead><tbody>
      {row('cafe')}{row('ramen')}{row('teisyoku')}{row('izakaya')}
    </tbody></table></div>
    <p class="note">{a(U['jfc'], '日本政策金融公庫「小企業の経営指標調査」業種別経営指標（飲食店，宿泊業）')}の平均値。売上を100%としたときの割合。「材料費など」は100%から売上高総利益率を引いた値です。それぞれ別の平均なので、足しても100%にはなりません。ラーメン店だけの表はないため、このページのラーメン店は「中華料理店」の値を使いました。</p>
    <p>一般飲食店464社の営業利益率は、平均で−2.2%。黒字で、しかも借金より財産が多い会社は166社（約36%）でした。どの種類も、平均は赤字です。黒字の店もたくさんありますが、<b>かんたんに残るわけではない</b>ことが分かります。</p>

    <h2>1,000円の売上のうち、残るのは約20円</h2>
    <p>中小企業庁の調査（令和6年度の決算、飲食店の会社 約7万3千社の推計）で、売上の合計を1,000円にちぢめると、次のように出ていきます。</p>
    <ul>
      <li>材料・仕入れ：<b>約322円</b></li>
      <li>人件費：<b>約296円</b></li>
      <li>家賃（地代家賃）：<b>約57円</b></li>
      <li>光熱費・道具・広告など、そのほか：<b>約304円</b></li>
      <li>残り（営業利益）：<b>約20円</b></li>
    </ul>
    <p id="keA2">材料費と人件費だけで、6割をこえます。この2つを合わせた割合は、店のようすを見る大事な目じるしです。</p>
    <p class="note">{a(U['chu'], '中小企業庁「令和7年中小企業実態基本調査」')}（2026年6月公開）の「売上高及び営業費用・産業中分類別表・法人企業」の飲食店から計算。人件費は、販売費及び一般管理費の人件費と売上原価の労務費の合計です。1円未満を四捨五入しているため、足しても1,000円ちょうどにはなりません。大きめの会社の売上が多くふくまれるので、公庫の「会社ごとの平均」とは少しちがいます。</p>

    <h2>席をふやす？　回転をあげる？</h2>
    <p>1日の売上は「<b>客単価 × 席の数 × 回転数</b>」で計算できます（{a(U['teb'], '日本政策金融公庫の創業の手引き')}）。20席で4回転でも、40席で2回転でも、来るお客さんは同じ80人です。</p>
    <p id="keA3">でも、出ていくお金はちがいます。席をふやすと店が広くなり、<b>家賃や光熱費が毎日かかります</b>。回転をあげると、広さはそのままですが、<b>料理をはやく出す人手と、待たせない工夫</b>がいります。</p>
    <p>どちらの場合も、大事なのは「満席で帰る人がいるか」です。席が空いている時間に席をふやしても、売上はふえません。こむのは昼と夜の短い時間だけなので、1日の平均だけを見ると見落とします。3Dの「②1日を見る」で、こみ具合の山を見てみましょう。</p>

    <h2>スタッフを1人へらすと、何が起きる？</h2>
    <p>人件費は大きな費用なので、1人へらすと残りがふえて見えます。でも、こむ時間には料理が間に合わず、席が空くのもおそくなり、満席で帰る人が出ます。このページでは、料理や会計にかかる時間を1人ずつ計算しているので、「へらしすぎると待たせる」ようすも分かります。</p>
    <p>時給のはじめの値は、最低賃金の全国平均<b>1,177円</b>です（令和8年度。都道府県ごとに1,085〜1,280円。{a(U['mw'], '厚生労働省')}）。前の年度より56円上がりました。実際の時給は、地域や仕事の内容でこれより高いことが多いです。</p>

    <h2>「残り」は、そのまま もうけではない</h2>
    <p>このページでは、店主が働く分も時給で人件費に入れています。残りからは、税金、借りたお金の返済、こわれた道具の買いかえなどを出します。店を始めるときの工事や道具のお金も、計算に入っていません。</p>
    <p>独立行政法人 中小企業基盤整備機構の開業ガイドも、数字は出店の状況でちがうので、専門家にも相談するようすすめています（{a(U['jnet'], 'J-Net21')}）。<b>実際にお店を開くことを考えるときは、商工会議所・商工会や、税理士などの専門家に相談してください。</b>このページは開業や投資をすすめるものではありません。</p>

    <h2>このページの計算のしかた（設定）</h2>
    <ul>
      <li><b>売上</b>＝客単価（税ぬき）× 食べた人の数 × 営業日数。毎日同じ人数が来るとして計算します。</li>
      <li><b>客単価</b>のはじめの値：総務省の{a(U['kou'], '小売物価統計調査')}（2026年11月）の、調べた市の真ん中の値段を組み合わせ、消費税10%をのぞいて10円単位にしました。{'／'.join(t['n'] + '＝' + t['pr'] for t in TYPES.values())}。組み合わせ方は設定です。</li>
      <li><b>材料費</b>＝売上 × 材料費の割合。はじめの値は公庫の平均です。</li>
      <li><b>人件費</b>＝人数 × 時給 ×（開いている時間＋準備と片づけ2時間）× 営業日数。社会保険料、交通費、夜10時からの割増賃金は入れていません。</li>
      <li><b>家賃</b>のはじめの値：1席あたり月8,000円。公庫の手引きの例（25席で月20万円）から決めました。</li>
      <li><b>光熱費など</b>：公庫の諸経費の割合から家賃の5.7%を引き、はじめの設定の売上にかけた金額。人数が変わっても同じ金額とし、席をふやすと広さに合わせてふえます。</li>
      <li><b>店の1日</b>：食べる時間は、ラーメン20分・カフェ50分・定食30分・居酒屋100分。満席なら、店の前で6人まで、10分まで待ち、それをこえると帰ります。料理の注文が30分ぶんをこえてたまったときも、新しいお客さんを店に入れません。1人のスタッフは、一度に1つの仕事をします。来る時間の山もふくめて、すべて設定です。</li>
      <li>はじめの人数は、トントンに少しだけ足りない人数にしました。</li>
    </ul>
"""

REFS = [
    f"日本政策金融公庫 総合研究所「小企業の経営指標調査」2025年度（2026年8月掲載）飲食店，宿泊業 業種別（喫茶店35社・中華料理店109社・一般食堂35社・酒場，ビヤホール212社・一般飲食店464社）{a(U['jfc'])}",
    f"同 利用の手引き（損益分岐点比率・諸経費の計算式）{a(U['jfch'])}",
    f"日本政策金融公庫「創業の手引＋ 飲食業編」（売上＝客単価×席数×回転数、25席・家賃20万円の例、25日営業の例）{a(U['teb'])}",
    f"中小企業庁「令和7年中小企業実態基本調査（令和6年度決算実績）」３．売上高及び営業費用 (2)産業中分類別表（飲食店）{a(U['chu'])}",
    f"厚生労働省「令和8年度 地域別最低賃金の全国一覧」（全国加重平均1,177円）{a(U['mw'])}",
    f"厚生労働省「全ての都道府県で地域別最低賃金の改定額が答申されました」（2026年9月3日・56円の引上げ）{a(U['mwp'])}",
    f"総務省統計局「小売物価統計調査（動向編）」主要品目の都市別小売価格 2026年11月（中華そば763円・ぎょうざ392円・コーヒー513円・サンドイッチ800円・しょうが焼き定食1,113円・ビール693円・やきとり202円。調べた市の中央値をこのページで計算）{a(U['kou'])}",
    f"中小企業基盤整備機構 J-Net21「業種別開業ガイド ラーメン店」（専門家への相談のすすめ）{a(U['jnet'])}",
]

STYLE = r"""
<style>
.ke-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#fdf3e6;border:1.5px solid #ecc48f;border-radius:12px;padding:9px 13px;margin:12px 0 14px;font-size:13.5px;line-height:1.6}
.ke-req b{color:#8a3d0c;font-size:12.5px;white-space:nowrap}.ke-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px}
.ke-lead b{color:#8a3d0c;background:linear-gradient(transparent 62%,#ffe1b0 62%)}
.ke-note{font-size:12.5px;line-height:1.7;color:var(--ink-2);margin:6px 0 12px}
.panel.ke{padding-top:14px}
.ke-tabs{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-bottom:10px}.ke-tabs button{border:1.5px solid var(--line);background:#fff;border-radius:12px;font:inherit;font-weight:800;font-size:14px;line-height:1.35;min-height:54px;padding:5px 3px;cursor:pointer;color:var(--ink)}.ke-tabs button i{display:block;font-style:normal;font-size:17px}.ke-tabs button.on{background:#1f3a5f;border-color:#1f3a5f;color:#fff;box-shadow:inset 0 -4px 0 #f08a3c}
#view3d.ke-st{aspect-ratio:16/9.4;border:0;border-radius:18px;background:linear-gradient(#cfe6ef,#f3e3cb);box-shadow:0 14px 34px rgba(60,40,20,.22)}
#view3d.ke-st .load{color:#4a3524;font-weight:700;flex-direction:column;gap:14px;z-index:2}#view3d.ke-st .load::before{content:"";width:120px;height:58px;border-radius:4px;background:repeating-linear-gradient(90deg,#1f3a5f 0 28px,#33557f 28px 30px);box-shadow:0 -8px 0 #8a5a34}
#view3d .lbl{z-index:2;background:rgba(255,253,248,.94);color:#2a2018;border-color:rgba(80,50,20,.25);border-radius:8px}#view3d .lbl.acc{background:#c9480f;border-color:#fff;color:#fff}
#view3d .lbl.gd{background:#1d7a45;border-color:#fff;color:#fff}
#keFlash{position:absolute;inset:0;z-index:3;opacity:0;pointer-events:none;background:#f6ead9}
#keHud{position:absolute;left:10px;top:10px;z-index:4;color:#fff;pointer-events:none;max-width:74%;background:rgba(38,26,16,.72);border-radius:12px;padding:7px 12px 8px}
#keBig{font-size:25px;font-weight:900;line-height:1.2;font-variant-numeric:tabular-nums}#keBig small{font-size:14px;margin:0 3px}#keBig em{font-style:normal;color:#ffb09a}#keBig u{text-decoration:none;color:#9cf0b8}
#keSub{font-size:13px;font-weight:700;margin-top:2px;line-height:1.5;font-variant-numeric:tabular-nums}
.ke-go{position:absolute;left:50%;bottom:12px;transform:translateX(-50%);z-index:4;border:0;border-radius:999px;background:linear-gradient(#ffb35c,#ef7a22);color:#3a1800;font:inherit;font-weight:900;font-size:16px;padding:11px 22px;min-height:50px;box-shadow:0 5px 0 #a24a0c,0 12px 22px rgba(60,30,0,.3);cursor:pointer;white-space:nowrap}.ke-go:active{transform:translate(-50%,4px);box-shadow:0 1px 0 #a24a0c}#view3d button{-webkit-tap-highlight-color:transparent}
.ke-res{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:12px}.ke-res div{background:#fff;border:1.5px solid var(--line);border-radius:12px;padding:8px 11px;min-width:0}.ke-res span{display:block;font-size:12px;font-weight:700;color:var(--ink-2);line-height:1.4}.ke-res b{display:block;font-size:20px;line-height:1.35;font-variant-numeric:tabular-nums;white-space:nowrap}.ke-res .ng{background:#fdece6;border-color:#e2836a}.ke-res .ng b{color:#b22f10}.ke-res .ok{background:#e8f6ec;border-color:#7fc497}.ke-res .ok b{color:#14693a}
.ke-be{position:relative;height:34px;border-radius:10px;background:#efe6da;margin-top:9px}.ke-be i{position:absolute;left:0;top:0;bottom:0;border-radius:10px 4px 4px 10px;background:repeating-linear-gradient(90deg,#5b86b5 0 6px,#6b95c2 6px 8px);transition:width .35s}.ke-be u{position:absolute;top:-4px;bottom:-4px;width:3px;margin-left:-1px;background:#c9480f;transition:left .35s}.ke-be em{position:absolute;inset:0;display:flex;align-items:center;justify-content:space-between;gap:8px;padding:0 10px;font-style:normal;font-size:12.5px;font-weight:800;color:#2a2018;white-space:nowrap}.ke-be em b{background:#fffdf8;border-radius:6px;padding:0 6px}
.ke-msg{margin:10px 0 0;background:#fdf6ec;border-left:5px solid #ef7a22;border-radius:10px;padding:10px 13px;font-size:14.5px;line-height:1.75;min-height:62px;font-weight:600}.ke-msg b{color:#a13a08}
.ke-ty{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-top:12px}.ke-ty button{border:1.5px solid var(--line);background:#fff;border-radius:12px;font:inherit;font-weight:800;font-size:14px;min-height:54px;padding:4px 2px;cursor:pointer;color:var(--ink);line-height:1.3}.ke-ty button i{display:block;font-style:normal;font-size:19px}.ke-ty button.on{background:#a13a08;border-color:#a13a08;color:#fff}
.ke-r{margin-top:11px}.ke-r .h{display:flex;align-items:baseline;justify-content:space-between;gap:10px;font-weight:800;font-size:14.5px}.ke-r .h b{font-size:18px;color:#a13a08;font-variant-numeric:tabular-nums;white-space:nowrap}.ke-r .h small{font-size:12px;color:var(--ink-2);font-weight:700}
.ke-s{display:grid;grid-template-columns:40px 1fr 40px;gap:8px;align-items:center}.ke-s input,.ke-tl input{width:100%;height:36px;margin:0;accent-color:#ef7a22;touch-action:pan-y}.ke-s button{height:38px;border:1.5px solid #d9b48c;background:#fff;border-radius:10px;font:inherit;font-size:20px;font-weight:800;color:#a13a08;cursor:pointer;padding:0}
.ke-d{margin-top:12px;border:1.5px solid var(--line);border-radius:14px;padding:0 13px}.ke-d summary{font-weight:800;font-size:14.5px;padding:12px 0;cursor:pointer}.ke-d>div{padding-bottom:12px}.ke-g{display:grid;grid-template-columns:1fr 1fr;gap:0 22px}
.ke-cap{font-size:12px;font-weight:700;color:var(--ink-2);margin:12px 0 0}.ke-bars{display:flex;align-items:flex-end;gap:2px;height:74px;margin-top:10px;border-bottom:2px solid #b89a78;padding:0 1px}.ke-bars i{flex:1;background:#e6c9a3;border-radius:3px 3px 0 0;position:relative;min-height:2px;transition:height .3s}.ke-bars i.on{background:#ef7a22}.ke-bars i.x::after{content:"";position:absolute;left:50%;top:-9px;width:7px;height:7px;margin-left:-3.5px;border-radius:50%;background:#c21f3a}
.ke-tl{margin-top:2px}.ke-tl .t{display:flex;justify-content:space-between;font-size:11.5px;font-weight:700;color:var(--ink-2);margin-top:-5px}
.ke-sp{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-top:8px}.ke-sp button{border:1.5px solid var(--line);background:#fff;border-radius:10px;font:inherit;font-weight:800;font-size:13.5px;min-height:44px;cursor:pointer;color:var(--ink)}.ke-sp button.on{background:#1f3a5f;border-color:#1f3a5f;color:#fff}
.ke-c4{display:grid;grid-template-columns:repeat(4,1fr);gap:7px;margin-top:10px}.ke-c4 div{background:#fff;border:1.5px solid var(--line);border-radius:12px;padding:8px 10px}.ke-c4 span{display:block;font-size:12px;font-weight:700;color:var(--ink-2);line-height:1.4}.ke-c4 b{font-size:19px;color:#1f3a5f;font-variant-numeric:tabular-nums}.ke-c4 small{font-size:12px;font-weight:700;color:var(--ink-2)}
.ke-tb{width:100%;border-collapse:collapse;margin-top:12px;font-size:14px}.ke-tb th{white-space:nowrap;font-size:12px;color:var(--ink-2);text-align:right;padding:4px 6px;font-weight:700}.ke-tb th:first-child,.ke-tb td:first-child{text-align:left}.ke-tb td{border-top:1px solid var(--line);padding:8px 6px;text-align:right;font-weight:800;font-variant-numeric:tabular-nums;white-space:nowrap}.ke-tb td:first-child::before{content:"";display:inline-block;width:12px;height:12px;border-radius:3px;background:var(--c);margin-right:7px;vertical-align:-1px}.ke-tb td:last-child{color:var(--ink-2);font-weight:700}
.ke-cp{display:grid;grid-template-columns:repeat(4,1fr);gap:7px;margin-top:12px}.ke-cp button{border:1.5px solid var(--line);background:#fff;border-radius:12px;font:inherit;font-weight:800;font-size:13.5px;line-height:1.4;min-height:58px;padding:5px 4px;cursor:pointer;color:var(--ink)}.ke-cp button small{display:block;font-size:12.5px;font-variant-numeric:tabular-nums}.ke-cp button small.p{color:#14693a}.ke-cp button small.m{color:#b22f10}.ke-cp button.on{background:#1f3a5f;border-color:#1f3a5f;color:#fff}.ke-cp button.on small{color:#ffd9ad}.ke-cp button:disabled{opacity:.45}
.ke-eq{background:#fbf0df;border-radius:10px;padding:10px 14px;font-weight:700;text-align:center;line-height:1.9}.article .seo-refs li{overflow-wrap:anywhere}
[hidden]{display:none!important}
@media (max-width:640px){#view3d.ke-st{aspect-ratio:1/1.22}#keHud{max-width:96%;padding:6px 10px 7px}#keBig{font-size:20px}#keSub{font-size:12px}.ke-go{left:calc(50% - 21px);font-size:15px;padding:10px 18px}.ke-tabs button{font-size:12.5px;letter-spacing:-.05em;padding:4px 0}.ke-res{gap:6px}.ke-res div{padding:7px 8px}.ke-res b{font-size:16px}.ke-res span{font-size:11.5px}.ke-g{grid-template-columns:1fr}.ke-c4{grid-template-columns:1fr 1fr}.ke-cp{grid-template-columns:1fr 1fr}.ke-be em{font-size:11.5px;padding:0 7px}.ke-tb{font-size:13px}.ke-tb td{padding:8px 3px}}
</style>
"""


def sl(k, label, mn, mx, st, note=""):
    return (f'<div class="ke-r"><div class="h"><label for="k_{k}">{label}{" <small>" + note + "</small>" if note else ""}</label><b id="v_{k}"></b></div>'
            f'<div class="ke-s"><button type="button" data-k="{k}" data-d="-1" aria-label="{label}をへらす">−</button><input type="range" id="k_{k}" min="{mn}" max="{mx}" step="{st}"><button type="button" data-k="{k}" data-d="1" aria-label="{label}をふやす">＋</button></div></div>')


BODY = r"""
  <section class="panel ke">
    <div class="ke-tabs" id="keTabs" role="group" aria-label="見る場面">
      <button type="button" data-i="0"><i>🏪</i>①決める</button><button type="button" data-i="1"><i>🕛</i>②1日を見る</button><button type="button" data-i="2"><i>💰</i>③お金の山</button><button type="button" data-i="3"><i>⚖️</i>④くらべる</button>
    </div>
    <div id="view3d" class="view3d ke-st" role="img" aria-label="屋根がひらいて中が見える、ミニチュアの飲食店の3D。お客さんが来て、すわって、食べて、お金を払って帰る。場面を切りかえると、1か月の売上のコインが材料費・人件費・家賃・光熱費・残りに分かれるようすを見られる">
      <div class="load">お店のしたくをしています…</div>
      <div id="keFlash"></div>
      <div id="keHud"><div id="keBig"></div><div id="keSub"></div></div>
      <button type="button" class="ke-go" id="keGo">▶ 1日を見る</button>
    </div>

    <div class="ke-res" id="keRes"><div><span>1か月の売上</span><b></b></div><div><span>出ていくお金</span><b></b></div><div><span>残り</span><b></b></div></div>
    <div class="ke-be" id="keBe"><i></i><u></u><em><b></b><b></b></em></div>
    <p class="ke-msg" id="keMsg" aria-live="polite"></p>

    <div id="keP1" hidden>
      <p class="ke-cap">席のうまり具合（赤い点＝入れずに帰った人がいた時間）</p><div class="ke-bars" id="keBars" aria-hidden="true"></div>
      <div class="ke-tl"><input type="range" id="keT" min="0" max="1000" step="1" value="0" aria-label="時間を動かす"><div class="t"><span id="keT0"></span><span id="keT1"></span></div></div>
      <div class="ke-sp" id="keSp" role="group" aria-label="はやさ"><button type="button" data-s="2.5">ゆっくり</button><button type="button" data-s="8">ふつう</button><button type="button" data-s="26">はやい</button></div>
      <div class="ke-c4" id="keC4"><div><span>食べた人</span><b></b> <small></small></div><div><span>入れずに帰った人</span><b></b> <small></small></div><div><span>スタッフの手があいていた時間</span><b></b> <small></small></div><div><span>料理が出るまで</span><b></b> <small></small></div></div>
    </div>

    <table class="ke-tb" id="keP2" hidden><thead><tr><th>出ていくお金</th><th>1か月</th><th>割合</th><th>調査平均</th></tr></thead><tbody id="keTb"></tbody></table>

    <div id="keP3" hidden><div class="ke-cp" id="keCp"></div></div>

    <div id="keP0">
      <div class="ke-ty" id="keTy" role="group" aria-label="店の種類">__TYPES__</div>
      __S_MAIN__
      <details class="ke-d" id="keDt"><summary>家賃・スタッフ・材料費なども決める</summary><div class="ke-g">__S_SUB__</div></details>
    </div>

    <div style="text-align:center;margin-top:18px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 でシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
const $ = id => document.getElementById(id), T = __TYPES_J__, RENT0 = 8000, WAGE0 = 1177;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const KE = window.KE = { tab: 0, T, play: true, sp: 8, t: 0, cmp: 'price', ready: false, busy: false, reduce: matchMedia('(prefers-reduced-motion:reduce)').matches };
const subs = []; KE.on = f => subs.push(f); KE.emit = e => subs.forEach(f => f(e));
KE.def = k => { const t = T[k]; return { k, seats: t.seats, price: t.price, guests: t.guests, cost: t.cost, staff: t.staff, wage: WAGE0, days: 25, rentS: RENT0, othS: t.othS }; };
// ---- 店の1日：お客さんの組ごとに、来た・すわった・料理が出た・食べ終わった・帰った 時刻を計算する（単位＝分） ----
KE.day = (S, log) => {
  const t = T[S.k], N = S.guests, seats = S.seats, staff = S.staff, P = t.prof, tot = P.reduce((a, b) => a + b, 0), hr = (t.close - t.open) / P.length, last = t.close - Math.min(25, t.stay * .6);
  const at = u => { let c = u * tot; for (let i = 0; i < P.length; i++) { if (c <= P[i]) return t.open + (i + c / P[i]) * hr; c -= P[i]; } return t.close; };
  const ps = []; let s = 0, i = 0; while (s < N) { const n = Math.min(t.pt[i % t.pt.length], N - s, seats), j = ((i * .618034) % 1 - .5) * 14; ps.push({ id: i, n, t0: clamp(at((s + n / 2) / N) + j, t.open, last) }); s += n; i++; }
  ps.sort((a, b) => a.t0 - b.t0);
  const free = new Array(seats).fill(1), st = new Array(staff).fill(0), work = [], q = [], live = [], out = []; let nf = seats, ai = 0, busy = 0, end = t.close, qn = 0; const jobs = log ? [] : null;
  for (let m = t.open; m < t.close + 900; m += .5) {
    while (ai < ps.length && ps[ai].t0 <= m) { const p = ps[ai++]; if (qn + p.n > 6 && (nf < p.n || q.length)) p.lost = m; else { q.push(p); qn += p.n; } }
    while (q.length) { const p = q[0]; if (nf >= p.n && work.reduce((a, w) => a + w.d, 0) / staff <= 30) { p.ts = m; p.seats = []; for (let j = 0; j < seats && p.seats.length < p.n; j++) if (free[j]) { free[j] = 0; p.seats.push(j); } nf -= p.n; work.push({ p, k: 0, d: t.w1 * p.n * (p.n > 1 ? .85 : 1) }); live.push(p); q.shift(); qn -= p.n; } else break; }
    for (let j = 0; j < q.length; j++) if (m - q[j].t0 > 10) { q[j].lost = m; qn -= q[j].n; q.splice(j--, 1); }
    for (let j = live.length - 1; j >= 0; j--) { const p = live[j]; if (p.tl != null && m >= p.tl) { p.seats.forEach(x => free[x] = 1); nf += p.n; end = Math.max(end, p.tl); live.splice(j, 1); continue; } if (p.tf == null || m < p.tf) continue; for (let a = p.ad || 0; a < t.add.length; a++) if (m >= p.tf + t.add[a][0] * t.stay) { p.ad = a + 1; work.push({ p, k: 2, d: t.add[a][1] * p.n * .85 }); } if (p.te == null && m >= p.tf + t.stay) { p.te = m; work.push({ p, k: 1, d: t.w2 * p.n * (p.n > 1 ? .7 : 1) }); } }
    for (let j = 0; j < staff && work.length; j++) if (st[j] <= m) { const w = work.shift(); st[j] = m + w.d; busy += w.d; if (w.k === 0) w.p.tf = m + w.d; else if (w.k === 1) { w.p.tp = m; w.p.tl = m + w.d; } if (jobs) jobs.push({ j, s: m, e: m + w.d, k: w.k, p: w.p }); }
    if (m > last && ai >= ps.length && !q.length && !live.length) break;
  }
  let served = 0, lost = 0, fw = 0; for (const p of ps) { if (p.lost != null) lost += p.n; else { served += p.n; fw += (p.tf - p.ts) * p.n; } }
  return { ps, jobs, served, lost, fw: served ? fw / served : 0, idle: clamp(1 - busy / (staff * (end - t.open))), end };
};
KE.calc = (S, log) => {
  const t = T[S.k], d = KE.day(S, log), sales = d.served * S.price * S.days, mat = sales * S.cost / 100, lab = S.staff * S.wage * ((t.close - t.open) / 60 + 2) * S.days, rent = S.rentS * S.seats, oth = S.othS * S.seats;
  const fix = lab + rent + oth, m = S.price * (1 - S.cost / 100), be = fix / (m * S.days), cap = KE.day({ ...S, guests: 320 }).served;
  return { d, served: d.served, lost: d.lost, sales, mat, lab, rent, oth, fix, m, be, beN: Math.ceil(be - 1e-9), left: sales - mat - fix, cap, rot: d.served / S.seats };
};
// ---- 1つだけ変える ----
const yen = x => Math.round(x).toLocaleString('en-US'), man = (x, s) => (x < -499 ? '−' : s && x > 499 ? '+' : '') + (Math.abs(x) >= 9.995e6 ? Math.round(Math.abs(x) / 1e4).toLocaleString('en-US') : (Math.abs(x) / 1e4).toFixed(1)) + '万円'; KE.man = man; KE.yen = yen;
const fwT = x => '約' + Math.round(x) + '分';
const CP = [
  ['price', '客単価 +100円', S => ({ price: S.price + 100 }), (A, B, S) => { const x = Math.ceil((A.left + A.fix) / (B.m * S.days)); return `1人のもうけが <b>${yen(A.m)}円 → ${yen(B.m)}円</b>。値上げで来る人がへっても、1日<b>${x}人</b>までなら、いまと同じだけ残ります（いまは${A.served}人）。`; }],
  ['cost', '材料費 +3ポイント', S => ({ cost: Math.min(70, S.cost + 3) }), (A, B) => `材料が高くなると、1人のもうけが <b>${yen(A.m)}円 → ${yen(B.m)}円</b>。トントンに必要な人数も、1日${A.beN}人から<b>${B.beN}人</b>にふえます。`],
  ['rent', '家賃が2割高い', S => ({ rentS: S.rentS * 1.2 }), (A, B) => `家賃は、お客さんが0人の日も出ていくお金です。1か月で<b>${man(B.rent - A.rent)}</b>ふえ、トントンの人数は1日${A.be.toFixed(1)}人から<b>${B.be.toFixed(1)}人</b>になります。`],
  ['seat', '席を1つふやす', S => ({ seats: S.seats + 1 }), (A, B) => A.lost > 0 ? `入れずに帰る人が <b>${A.lost}人 → ${B.lost}人</b>。食べられる人は${A.served}人から${B.served}人に。広くなる分、家賃と光熱費などは${man(B.rent + B.oth - A.rent - A.oth)}ふえます。` : `いまは入れずに帰る人がいないので、席をふやしても<b>売上は同じ</b>です。広くなる分の家賃と光熱費など${man(B.rent + B.oth - A.rent - A.oth)}だけがふえます。`],
  ['less', 'スタッフ1人へらす', S => S.staff > 1 ? { staff: S.staff - 1 } : null, (A, B) => `人件費は${man(A.lab - B.lab)}へります。でも、料理が出るまで平均<b>${fwT(A.d.fw)} → ${fwT(B.d.fw)}</b>、入れずに帰る人は<b>${A.lost}人 → ${B.lost}人</b>。${B.d.fw > A.d.fw * 1.8 && B.d.fw > 15 ? 'お客さんを待たせすぎると、次から来てもらえなくなるかもしれません（その分は計算に入れていません）。' : B.d.fw > A.d.fw * 1.3 || B.lost > A.lost ? '計算の残りはふえますが、待ち時間がのび、1人の仕事もふえます。休みや病気の日にも店を開けられるか、考えてみましょう。' : 'この人数なら、待ち時間はあまり変わりません。休みの人が出た日にこまらないかも、考えてみましょう。'}`],
  ['more', 'スタッフ1人ふやす', S => S.staff < 8 ? { staff: S.staff + 1 } : null, (A, B) => `人件費が${man(B.lab - A.lab)}ふえます。料理が出るまで平均${fwT(A.d.fw)} → ${fwT(B.d.fw)}、入れずに帰る人は${A.lost}人 → ${B.lost}人。${B.served > A.served ? '<b>食べられる人が' + (B.served - A.served) + '人ふえました。</b>' : '食べた人の数は同じなので、<b>人件費の分だけ残りがへります。</b>'}`],
  ['wage', '時給 +56円', S => ({ wage: S.wage + 56 }), (A, B) => `56円は、令和8年度に上がった最低賃金の全国平均の金額です。人件費は1か月で<b>${man(B.lab - A.lab)}</b>ふえます。`],
  ['guest', '来る人が1割ふえる', S => ({ guests: Math.round(S.guests * 1.1) }), (A, B) => `食べた人が${A.served}人 → ${B.served}人。${B.lost > A.lost ? '入れずに帰る人も' + B.lost + '人に。' : ''}毎月決まって出るお金は同じなので、ふえた人の「1人のもうけ ${yen(A.m)}円」が<b>そのまま残り</b>に足されます。`],
];
KE.recalc = () => { KE.S.guests = clamp(KE.S.guests, 5, 250); KE.R = KE.calc(KE.S, true); const t = T[KE.S.k]; KE.t0 = t.open - 8; KE.t1 = Math.max(t.close, KE.R.d.end) + 14; KE.t = clamp(KE.t, KE.t0, KE.t1); KE.cps = null; if (KE.tab === 3) KE.compare(); };
KE.compare = () => { KE.cps = CP.map(([k, b, f, h]) => { const p = f(KE.S); if (!p) return { k, b, no: true }; const S = { ...KE.S, ...p }, B = KE.calc(S); return { k, b, S, B, d: B.left - KE.R.left, h: h(KE.R, B, S) }; }); if ((KE.cps.find(c => c.k === KE.cmp) || {}).no) KE.cmp = 'price'; };
KE.cur = () => KE.cps && KE.cps.find(c => c.k === KE.cmp);
// ---- 時刻Tのようす（合計） ----
KE.now = tt => { let came = 0, paid = 0, lost = 0, inn = 0, q = 0; for (const p of KE.R.d.ps) { if (p.t0 > tt) break; came += p.n; if (p.lost != null) { if (p.lost <= tt) lost += p.n; else q += p.n; } else if (p.ts > tt) q += p.n; else if (p.tl <= tt) paid += p.n; else inn += p.n; } return { came, paid, lost, inn, q }; };
// ---- 操作する数字 ----
const V = {
  seats: { g: S => S.seats, s: v => ({ seats: v }), f: v => v + '席' }, price: { g: S => S.price, s: v => ({ price: v }), f: v => yen(v) + '円' }, guests: { g: S => S.guests, s: v => ({ guests: v }), f: v => v + '人' },
  rent: { g: S => S.rentS * S.seats / 1e4, s: v => ({ rentS: v * 1e4 / KE.S.seats }), f: v => (+v).toFixed(1) + '万円' }, staff: { g: S => S.staff, s: v => ({ staff: v }), f: v => v + '人' }, wage: { g: S => S.wage, s: v => ({ wage: v }), f: v => yen(v) + '円' },
  cost: { g: S => S.cost, s: v => ({ cost: v }), f: v => (+v).toFixed(1) + '%' }, oth: { g: S => S.othS * S.seats / 1e4, s: v => ({ othS: v * 1e4 / KE.S.seats }), f: v => (+v).toFixed(1) + '万円' }, days: { g: S => S.days, s: v => ({ days: v }), f: v => v + '日' },
};
KE.set = (k, v) => { Object.assign(KE.S, V[k].s(v)); KE.recalc(); KE.emit(k === 'seats' || k === 'staff' ? 'layout' : 'set'); };
KE.setType = k => { KE.S = KE.def(k); KE.t = T[k].open + 60; KE.recalc(); KE.emit('type'); };
KE.S = KE.def('ramen'); KE.t = 700; KE.recalc();
for (const k in V) { const i = $('k_' + k); i.addEventListener('input', () => KE.set(k, +i.value)); }
document.querySelectorAll('.ke-s button').forEach(b => b.addEventListener('click', () => { const i = $('k_' + b.dataset.k), st = +i.step, v = clamp(Math.round((V[b.dataset.k].g(KE.S) + b.dataset.d * st) / st) * st, +i.min, +i.max); KE.set(b.dataset.k, +v.toFixed(2)); }));
// ---- 表示 ----
const last = {}, put = (id, t) => { if (last[id] !== t) { last[id] = t; $(id).innerHTML = t; } };
const hm = m => Math.floor(m / 60) + ':' + String(Math.floor(m % 60)).padStart(2, '0');
KE.state = R => Math.abs(R.left) < R.m * KE.S.days * .5 ? 'even' : R.left > 0 ? 'ok' : 'ng';
KE.need = R => R.beN - R.served;
const COLS = [['mat', '材料費', '#d9682b'], ['lab', '人件費', '#2f74b5'], ['rent', '家賃', '#8a62b3'], ['oth', '光熱費など', '#3f9c95']]; KE.COLS = COLS;
function result() {
  const S = KE.S, R = KE.R, t = T[S.k], st = KE.state(R), c = $('keRes').children, need = KE.need(R);
  c[0].children[1].textContent = man(R.sales); c[1].children[1].textContent = man(R.mat + R.fix); c[2].children[1].textContent = man(R.left, 1); c[2].className = st === 'ng' ? 'ng' : 'ok'; c[2].children[0].textContent = st === 'ng' ? '残り（赤字）' : st === 'ok' ? '残り（黒字）' : '残り（トントン）';
  const mx = Math.max(R.served, R.be) * 1.12, b = $('keBe').children; b[0].style.width = R.served / mx * 100 + '%'; b[1].style.left = R.be / mx * 100 + '%'; const e = b[2].children; e[0].textContent = `食べた人 1日${R.served}人`; e[1].textContent = `トントンの線 ${R.beN}人`;
  for (const k in V) { const v = V[k].g(S), i = $('k_' + k); if (document.activeElement !== i || Math.abs(+i.value - v) > +i.step) i.value = v; $('v_' + k).textContent = V[k].f(v); }
  document.querySelectorAll('#keTy button').forEach(x => { const on = x.dataset.k === S.k; x.classList.toggle('on', on); x.setAttribute('aria-pressed', on); });
  // ②
  const bars = $('keBars'), nb = Math.ceil((t.close - t.open) / 30); let h = ''; for (let i = 0; i < nb; i++) { const a = t.open + i * 30, z = a + 30; let o = 0, l = 0; for (const p of R.d.ps) { if (p.lost != null) { if (p.lost >= a && p.lost < z) l += p.n; } else o += Math.max(0, Math.min(z, p.tl) - Math.max(a, p.ts)) * p.n; } h += `<i${l ? ' class="x"' : ''} style="height:${Math.max(3, o / 30 / S.seats * 82)}%"></i>`; } if (last.bars !== h) { last.bars = h; bars.innerHTML = h; }
  put('keT0', hm(t.open)); put('keT1', hm(t.close)); const q = $('keC4').children, w = (i, x, y) => { q[i].children[1].textContent = x; q[i].children[2].textContent = y; }; w(0, R.served + '人', R.rot.toFixed(1) + '回転'); w(1, R.lost + '人', '来た人 ' + S.guests + '人'); w(2, Math.round(R.d.idle * 100) + '%', S.staff + '人の平均'); w(3, Math.round(R.d.fw) + '分', '平均');
  // ③
  const ref = { mat: t.cost, lab: t.lab, rent: 5.7, oth: t.oth }; put('keTb', COLS.map(([k, n, col]) => `<tr style="--c:${col}"><td>${n}</td><td>${man(R[k])}</td><td>${R.sales ? (R[k] / R.sales * 100).toFixed(0) + '%' : '−'}</td><td>${ref[k].toFixed(0)}%</td></tr>`).join('') + `<tr style="--c:${st === 'ng' ? '#d0342c' : '#2f9a56'}"><td>${st === 'ng' ? '足りないお金' : '残り'}</td><td>${man(R.left, 1)}</td><td>${R.sales ? (R.left / R.sales * 100).toFixed(1).replace('-', '−') + '%' : '−'}</td><td></td></tr>`);
}
function msg() {
  const S = KE.S, R = KE.R, t = T[S.k], st = KE.state(R), need = KE.need(R); let m;
  if (KE.tab === 0) {
    const f = `1人のもうけは <b>${yen(R.m)}円</b>（客単価−材料費）。毎月決まって出るお金を1日にすると <b>${yen(R.fix / S.days)}円</b>。`;
    m = R.be > R.cap ? f + `トントンには1日<b>${R.beN}人</b>が必要ですが、この席の数と人手では <b>${R.cap}人</b>くらいまでしか入れません。値段・家賃・人数などを見直さないと、黒字になりません。` : f + (st === 'ok' ? `1日${R.beN}人でトントンなので、いまは<b>${R.served - R.beN}人ぶん 黒字</b>です。` : st === 'even' ? 'ちょうど<b>トントン</b>です。' : `トントンは1日<b>${R.beN}人</b>。いまは${R.served}人なので、<b>あと${need}人</b>足りません。`);
    if (R.lost > 0) m += ` 入れずに帰る人が1日<b>${R.lost}人</b>います。`;
  } else if (KE.tab === 1) m = R.lost > 0 ? (R.d.fw > 18 ? `料理が間に合わず（出るまで平均${Math.round(R.d.fw)}分）、<b>${R.lost}人</b>が入れずに帰りました。席よりも、人手が足りていません。` : `こむ時間に席がうまって、<b>${R.lost}人</b>が帰ってしまいました。1日の平均ではなく「山の時間」に入りきるかが大事です。`) : R.d.fw > 20 ? `席は足りていますが、料理が出るまで平均<b>${Math.round(R.d.fw)}分</b>。スタッフの手が足りていません。` : `入れずに帰る人はいません。手があいているスタッフの足もとは<b>緑</b>、仕事中は<b>オレンジ</b>の輪です。すいている時間も、家賃と人件費はかかっています。`;
  else if (KE.tab === 2) { const big = COLS.map(([k, n]) => [n, R[k]]).sort((a, b) => b[1] - a[1]); m = `いちばん大きいのは<b>${big[0][0]}</b>（${man(big[0][1])}）、次が<b>${big[1][0]}</b>（${man(big[1][1])}）。` + (st === 'ng' ? `コインが<b>${man(-R.left)}</b>ぶん足りません。` : `すべて払って、<b>${man(R.left)}</b>残りました。ここから税金や、借りたお金の返済をします。`) + ` 手前の人形は1日のお客さん。旗が「トントンの線」です。`; }
  else { const c = KE.cur(); m = c ? c.h : ''; }
  put('keMsg', m);
}
function draw() {
  const i = KE.tab, S = KE.S, R = KE.R, st = KE.state(R), need = KE.need(R), t = T[S.k];
  document.querySelectorAll('#keTabs button').forEach((b, j) => { b.classList.toggle('on', j === i); b.setAttribute('aria-pressed', j === i); }); $('keP0').hidden = i === 1 || i === 3; $('keP1').hidden = i !== 1; $('keP2').hidden = i !== 2; $('keP3').hidden = i !== 3;
  result(); msg(); hud();
  document.querySelectorAll('#keSp button').forEach(b => { const on = +b.dataset.s === KE.sp; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); });
  if (i === 3) put('keCp', KE.cps.map(c => `<button type="button" data-k="${c.k}"${c.no ? ' disabled' : ''} class="${c.k === KE.cmp ? 'on' : ''}" aria-pressed="${c.k === KE.cmp}">${c.b}<small class="${c.no ? '' : c.d < 0 ? 'm' : 'p'}">${c.no ? '−' : '残り ' + man(c.d, 1)}</small></button>`).join(''));
}
const col = (R, s) => { const st = KE.state(R); return (st === 'ng' ? '<em>' : '<u>') + s + (st === 'ng' ? '</em>' : '</u>'); };
function hud() {
  const i = KE.tab, S = KE.S, R = KE.R, st = KE.state(R), need = KE.need(R);
  if (i === 0) { put('keBig', '<small style="margin-left:0">1か月の残り</small>' + col(R, man(R.left, 1))); put('keSub', st === 'ng' ? (R.be > R.cap ? 'この席と人手では、トントンにとどきません' : `<b>赤字</b>・トントンまで 1日あと${need}人`) : st === 'even' ? 'ちょうどトントン' : `<b>黒字</b>・トントンより 1日${R.served - R.beN}人多い`); go('🕛 1日を見る ▶'); }
  else if (i === 1) { const n = KE.now(KE.t), e = KE.t >= KE.t1 - .01; put('keBig', e ? '閉店<small>今日の売上</small>' + yen(n.paid * S.price) + '<small>円</small>' : hm(KE.t) + '<small>売上</small>' + yen(n.paid * S.price) + '<small>円</small>'); put('keSub', e ? `食べた人 ${n.paid}人・入れずに帰った人 ${n.lost}人` : `席 ${n.inn}/${S.seats}・待っている ${n.q}人・帰った ${n.lost}人`); go(e ? '💰 お金の山で見る ▶' : KE.play ? '❚❚ とめる' : '▶ うごかす'); if (!dragT) $('keT').value = (KE.t - T[S.k].open) / (T[S.k].close - T[S.k].open) * 1000; const b = $('keBars').children, k = Math.floor((KE.t - T[S.k].open) / 30); if (last.bi !== k + last.bars) { last.bi = k + last.bars; [...b].forEach((x, j) => x.classList.toggle('on', j === k)); } }
  else if (i === 2) { put('keBig', '<small style="margin-left:0">1か月の残り</small>' + col(R, man(R.left, 1))); put('keSub', `売上 ${man(R.sales)}を分けると…`); go('↻ もう一度 分ける'); }
  else { const c = KE.cur(); put('keBig', `<small style="margin-left:0">残りが</small>${c.d < 0 ? '<em>' : '<u>'}${man(Math.abs(c.d))}${c.d < 0 ? '</em><small>へる</small>' : '</u><small>ふえる</small>'}`); put('keSub', `${c.b}：${man(KE.R.left, 1)} → ${man(c.B.left, 1)}`); go('この条件で店を見る ▶'); }
}
const go = t => put('keGo', t);
let dragT = false;
KE.setTab = i => { if (i === KE.tab) return; KE.tab = i; if (i === 1) { KE.t = KE.t0; KE.play = true; } if (i === 0) { KE.play = true; if (KE.t >= KE.t1 - 1) KE.t = T[KE.S.k].open + 60; } if (i === 3) KE.compare(); KE.emit('tab'); };
KE.tick = dt => { if (KE.busy) return; if (KE.tab === 0) { KE.t += dt * 8; if (KE.t > KE.t1) KE.t = KE.t0; } else if (KE.tab === 1 && KE.play && !dragT) { KE.t = Math.min(KE.t1, KE.t + dt * KE.sp); hud(); if (KE.t >= KE.t1) { KE.play = false; KE.emit('end'); } } };
KE.on(() => draw());
$('keTabs').addEventListener('click', e => { const b = e.target.closest('button'); if (b) KE.setTab(+b.dataset.i); });
$('keTy').addEventListener('click', e => { const b = e.target.closest('button'); if (b) KE.setType(b.dataset.k); });
$('keSp').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; KE.sp = +b.dataset.s; if (KE.t >= KE.t1) KE.t = KE.t0; KE.play = true; KE.emit('sp'); });
$('keCp').addEventListener('click', e => { const b = e.target.closest('button'); if (b && !b.disabled) { KE.cmp = b.dataset.k; KE.emit('cmp'); } });
$('keT').addEventListener('input', e => { dragT = true; KE.play = false; const t = T[KE.S.k]; KE.t = t.open + e.target.value / 1000 * (t.close - t.open); KE.emit('T'); }); $('keT').addEventListener('change', () => { dragT = false; });
$('keGo').addEventListener('click', () => {
  if (KE.tab === 0) KE.setTab(1);
  else if (KE.tab === 1) { if (KE.t >= KE.t1 - .01) KE.setTab(2); else { KE.play = !KE.play; KE.emit('play'); } }
  else if (KE.tab === 2) KE.emit('split');
  else { const c = KE.cur(); KE.S = { ...c.S }; KE.recalc(); KE.tab = 0; KE.play = true; KE.emit('tab'); KE.emit('layout'); }
});
const shareText = () => { const S = KE.S, R = KE.R, st = KE.state(R); return `【飲食店経営シミュレーター】${T[S.k].n}の店・${S.seats}席・客単価${yen(S.price)}円・1日${R.served}人 → 1か月の残りは${man(R.left, 1)}。${st === 'ng' ? 'トントンまで1日あと' + KE.need(R) + '人。' : 'トントンは1日' + R.beN + '人。'}`; };
$('shareBtn').addEventListener('click', () => window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n#シミュラボ\n') + '&url=' + encodeURIComponent('https://shimulabo.com/sims/inshoku-keiei/'), '_blank', 'noopener'));
$('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + ' https://shimulabo.com/sims/inshoku-keiei/'); $('copyBtn').textContent = 'コピーしました'; setTimeout(() => $('copyBtn').textContent = '結果をコピー', 1600); } catch (e) {} });
window.__t = Object.assign(window.__t || {}, { KE, calc: KE.calc, def: KE.def });
draw();
"""


def esc(s): return H.escape(s, quote=True)


def build():
    url = f"{BASE}/sims/{SLUG}/"
    og_t = OG_T.replace("\n", "")
    ld_app = {"@context": "https://schema.org", "@type": "WebApplication", "name": NAME, "url": url, "description": DESC,
              "applicationCategory": "EducationalApplication", "operatingSystem": "Any", "inLanguage": "ja", "isAccessibleForFree": True,
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"}}
    ld_bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "ホーム", "item": BASE + "/"}, {"@type": "ListItem", "position": 2, "name": NAME, "item": url}]}
    ld_faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a_}} for q, a_ in FAQ]}
    for s, _, _ in REL:
        assert os.path.isfile(os.path.join(ROOT, "sims", s, "index.html")), f"関連リンクのページがありません: {s}"
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{a_}</dd>" for q, a_ in FAQ)
    refs = "".join(f"<li>{r}</li>" for r in REFS)
    types = "".join(f'<button type="button" data-k="{k}"><i>{t["e"]}</i>{esc(t["n"])}</button>' for k, t in TYPES.items())
    main = sl("seats", "席の数", 6, 40, 1) + sl("price", "客単価", 300, 5000, 10, "1人が払う金額・税ぬき") + sl("guests", "1日に来るお客さん", 5, 250, 1)
    sub = sl("rent", "家賃", 2, 120, 0.1, "1か月") + sl("staff", "店にいるスタッフ", 1, 8, 1, "店主もふくむ") + sl("wage", "時給", 1085, 1800, 1) + sl("cost", "材料費の割合", 15, 60, 0.1, "売上の") + sl("oth", "光熱費など", 5, 200, 0.1, "1か月") + sl("days", "営業日数", 10, 31, 1, "1か月")
    body = BODY.replace("__TYPES__", types).replace("__S_MAIN__", main).replace("__S_SUB__", sub)
    js = JS.replace("__TYPES_J__", json.dumps(TYPES, ensure_ascii=False))
    ver = hashlib.md5(io.open(os.path.join(ROOT, "sims", SLUG, "view3d.js"), "rb").read()).hexdigest()[:8]
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
    <!-- seo-head -->
    <link rel="icon" type="image/svg+xml" href="../../favicon.svg">
    <link rel="icon" type="image/png" sizes="32x32" href="../../favicon-32x32.png">
    <link rel="icon" type="image/png" sizes="16x16" href="../../favicon-16x16.png">
    <link rel="apple-touch-icon" href="../../apple-touch-icon.png">
    <meta property="og:site_name" content="シミュラボ">
    <meta property="og:url" content="{url}">
    <meta property="og:image" content="{BASE}/ogp/{SLUG}.png">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:image" content="{BASE}/ogp/{SLUG}.png">
<title>{esc(TITLE)}</title>
<meta name="description" content="{esc(DESC)}">
<meta property="og:title" content="{esc(og_t)}">
<meta property="og:description" content="{esc(OG_D)}">
<meta property="og:type" content="website">
<link rel="stylesheet" href="../../assets/style.css?v=4">
<link rel="stylesheet" href="../../assets/three/sim3d.css?v=1">
<link rel="modulepreload" href="../../assets/three/three.module.js">
    <!-- seo-internal -->
    <link rel="canonical" href="{url}">
    <meta property="og:locale" content="ja_JP">
    <meta name="robots" content="index,follow">
    <script type="application/ld+json">{json.dumps(ld_app, ensure_ascii=False)}</script>
    <script type="application/ld+json">{json.dumps(ld_bc, ensure_ascii=False)}</script>
    <script type="application/ld+json">{json.dumps(ld_faq, ensure_ascii=False)}</script>
    <!-- ga4 -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-R72MT9H7PT"></script>
    <script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag("js",new Date());gtag("config","G-R72MT9H7PT");</script>
    <!-- adsense -->
    <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-4521532459480990"
         crossorigin="anonymous"></script>
{STYLE}
</head>
<body>

<header class="site-header">
  <div class="inner">
    <a class="brand" href="../../">
      <span class="mark">
        <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M9 3h6M10 3v5.2L5.4 16.4A2.4 2.4 0 0 0 7.5 20h9a2.4 2.4 0 0 0 2.1-3.6L14 8.2V3" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M7.7 14.5h8.6" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/>
          <circle cx="10.3" cy="16.7" r="1" fill="#fff"/>
          <circle cx="13.4" cy="17.4" r=".7" fill="#fff"/>
        </svg>
      </span>
      <span class="name">シミュ<b>ラボ</b></span>
    </a>
    <span class="spacer"></span>
    <a class="back" href="../../">← 一覧へ</a>
  </div>
</header>

<main class="wrap">

  <nav class="breadcrumb" aria-label="breadcrumb"><a href="../../">ホーム</a><span>›</span>{esc(CAT)}<span>›</span><span class="cur">{esc(NAME)}</span></nav>

  <div class="sim-head">
    <div class="cat">{esc(CAT)}</div>
    <h1>{esc(NAME)}</h1>
    <p class="ke-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead ke-lead">{LEAD}</p>
  </div>
{body}
  <p class="ke-note">{NOTE}</p>
  <article class="article">
{ARTICLE}
    <h2>よくある質問</h2>
    <dl class="faq">{faq}</dl>
    <h2>参考にした資料</h2>
    <ul class="seo-refs">{refs}</ul>
  </article>

  <nav class="related" aria-label="related">
    <h2>関連するシミュレーター</h2>
    <div class="related-grid">{rel}</div>
  </nav>

  <section class="req-banner">
    <h2>💡 こんなシミュレーターも見てみたい？</h2>
    <p>あなたの「これシミュレーションしてみたい」を送ってください。面白い案から実際に作って、できたらお知らせします。</p>
    <a class="btn btn-primary" style="width:auto;display:inline-flex;padding:14px 30px;" href="../../request/">リクエストする →</a>
  </section>

</main>

<footer class="site-footer">
  <div class="inner">
    <p><a href="../../">← シミュラボ トップへ戻る</a></p>
    <p style="margin-top:8px;font-size:.85em"><!-- footer-links --><a href="../../about/">運営者情報</a>　<a href="../../privacy/">プライバシーポリシー</a>　<a href="../../terms/">利用規約</a>　<a href="../../contact/">お問い合わせ</a></p>
    <p style="margin-top:10px;opacity:.7">© 2026 シミュラボ</p>
  </div>
</footer>

<script>
(() => {{
"use strict";
{js}
}})();
</script>
<script type="module" src="view3d.js?v={ver}"></script>
<script src="../../assets/share-counter.js?v=4"></script>
<script>ShareCounter.initSim({{ simId:'{SLUG}', badgeEl:document.getElementById('shareCount'), shareBtnIds:['shareBtn'] }});</script>
<script src="../../assets/lang-toggle.js?v=4"></script>
</body>
</html>
"""


if __name__ == "__main__":
    out = os.path.join(ROOT, "sims", SLUG, "index.html")
    io.open(out, "w", encoding="utf-8", newline="\n").write(build())
    print("wrote", out)
