# -*- coding: utf-8 -*-
"""ラーメンのスープ飲み干し 塩分＆翌日むくみ シミュレーター（2026-12-22・リクエスト「ラーメンのスープ飲み干し・塩分＆翌日むくみ予測」）
   sims/ramen-enbun/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_ramen_enbun.py
   ①どんぶり：内がわを「球の一部」とみなし、かたむけた角度から流れ出るスープの量を計算（Canvas 2D・正射影）。飲んだ量に合わせて食塩がふえる。
   ②ぴったりチャレンジ：ねらった塩の量ぶんだけ飲んで止める。
   ③実験：とった塩に見合う水の量（ナトリウム 140 mmol/L）と、半減期21時間で出ていく計算で、体の水とこさのグラフをかく。
   出どころのある数字は SRC / KINDS / REFS。このページで決めた値は「設定（めやす）」。
   とんこつ・つけめんのスープは、公的な測定が見つからなかったので「仮の値」と画面に出す。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "ramen-enbun"
NAME = "ラーメンのスープ飲み干し 塩分＆翌日むくみ シミュレーター"
CAT = "体・健康"
REQ = "ラーメンのスープ飲み干し・塩分＆翌日むくみ予測"   # 読者のリクエスト（原文のまま）
TITLE = "ラーメンのスープを飲み干すと塩分は何g？｜翌日のむくみ（体の水分）の見通しも計算するシミュレーター｜シミュラボ"
DESC = ("どんぶりを指でかたむけてスープを飲むと、食塩の量がなめらかにふえる無料シミュレーター。しょうゆ・みそ・しお・とんこつ・つけめんを、めん・スープ・具に分けて計算。"
        "1日の目標（男性7.5g・女性6.5g未満）とくらべて、今日あと何gかもわかります。翌日に体へとどまる水の量は、幅のあるグラフで。半分のこす・水を飲む・翌日うす味の効き目も実験できます。")
OG_T = "スープ飲み干し\n塩分＆翌日むくみ"
OG_D = "どんぶりをかたむけて飲むほど、塩がふえて、底の絵が見えてくる。翌日の体の水は、どうなる？ 半分のこすと、どれだけ変わる？"
H1 = "ラーメンのスープ飲み干し<br>塩分＆翌日むくみ"


# ---------- 定数 ----------
K = dict(
    # 出どころのある数字
    MOL=58.5,        # 食事摂取基準（2025年版）多量ミネラル：食塩 NaCl のモル質量
    HALF=21,         # Bie 2018（抄録）：ナトリウムのつり合いがうつる半減期 21 時間
    TBW=0.6,         # 食事摂取基準（2025年版）参考「水」：水は体重のおよそ60%
    AVG=9.8,         # 令和5年 国民健康・栄養調査：食塩摂取量の平均 9.8 g／日（農林水産省のページで確認）
    SPOON=30,        # 茨城県：汁ひとくち＝レンゲ大1杯（30 g）
    EDEMA=2.5,       # MSDマニュアル：細胞外液が ふつう 2.5 L をこえて たまると浮腫が発生
    GOALS=[["おとなの男性", 7.5], ["おとなの女性", 6.5], ["10〜11さい", 6.0], ["8〜9さい", 5.0]],   # 食事摂取基準（2025年版）目標量（未満）
    NA=140,          # 設定：血液のナトリウムのこさ（mmol/L）。MSDマニュアルの 136 未満＝低い・145 をこえる＝高い、のあいだの値
    # 設定（めやす）
    TA=1.0, TW0=3.0, TW1=0.3, TEND=72,       # 吸収の速さ（時間）・のどがかわいてから飲む速さ・食事といっしょに飲む速さ・グラフの長さ
    H=0.66, GAP=0.13,                        # どんぶりの深さ（ふちの半径を1とする）・ふちから水面まで
    FLOW=1.05, TSP=0.62,                      # 流れ出る速さ・ボタンでかたむく速さ（ラジアン／秒）
    NB=5, SZ=[0.75, 1, 1.3], WIN=180,        # めんの口数・量の倍率・せいこうの点
)
# スープ s(g)・こさ c(%)・めん n(g)・具 t(g)・めんがスープを持ち上げる量 cl(g)
KINDS = [
    dict(id="shoyu", name="しょうゆラーメン", s=425, c=1.4, n=0.4, t=1.6, cl=55, tp="base", nori=1, oil=46, rgb="134,58,10", edge="78,28,2", oilc="255,196,84", k=2.7, ok=1,
         note="青森県が258品をはかった結果の、まん中の値です。"),
    dict(id="miso", name="みそラーメン", s=445, c=1.4, n=0.4, t=1.6, cl=55, tp="miso", nori=0, oil=38, rgb="190,116,44", edge="120,62,14", oilc="255,170,60", k=11, ok=1,
         note="青森県が205品をはかった結果の、まん中の値です。"),
    dict(id="shio", name="しおラーメン", s=350, c=round(6.8 / 350 * 100, 2), n=1.2, t=1.1, cl=55, tp="shio", nori=0, oil=40, rgb="214,168,74", edge="150,104,24", oilc="255,236,150", k=1.15, ok=1,
         note="京都市の計算例（スープ350mLで食塩6.8g）です。"),
    dict(id="ton", name="とんこつラーメン", s=300, c=1.4, n=0.4, t=1.6, cl=55, tp="ton", nori=1, oil=34, rgb="233,208,170", edge="176,138,92", oilc="255,246,214", k=17, ok=0,
         note="<b>仮の値</b>：とんこつのスープをはかった公的な数字が見つからなかったので、青森県の参考値の量（300g）と、しょうゆ・みそのこさを当てはめています。"),
    dict(id="tsuke", name="つけめん", s=200, c=3.0, n=0.4, t=1.6, cl=40, tp="tsuke", nori=0, oil=40, rgb="112,58,24", edge="66,28,6", oilc="255,186,84", k=14, ok=0,
         note="<b>仮の値</b>：つけめんのつけ汁の公的な数字が見つからなかったので、大学の実験の「つけそば」のつゆ（3.00％）のこさを借りています。量200gは設定です。"),
]
LV = [dict(name="やさしい", tol=0.50, f=0.4, kinds=[0, 1], sizes=[1]), dict(name="ふつう", tol=0.50, f=0.7, kinds=[0, 1, 2], sizes=[1]), dict(name="むずかしい", tol=0.35, f=0.9, kinds=[0, 1, 2, 3, 4], sizes=[0, 1, 2])]

MM = 1000 / K["MOL"]
LPG = MM / K["NA"]                     # 食塩1gに見合う水（L）
KH = math.log(2) / K["HALF"]


def meal(k, frac=1.0):
    q = KINDS[k]; c = q["c"] / 100
    return q["n"] + q["t"] + q["cl"] * c + min(q["s"] - q["cl"], q["s"] * frac) * c


def soup_salt(k): return KINDS[k]["s"] * KINDS[k]["c"] / 100


def model(salt, water=False, light=False, kg=60, goal=7.5):
    dt = 0.05; n = w = gut = 0.0; usual = K["AVG"] / 3; nx = goal / 3 if light else usual; W = []; C = []
    ev = {0: salt - usual, 240: nx - usual, 340: nx - usual, 480: nx - usual}
    tw = K["TW1"] if water else K["TW0"]
    for i in range(int(K["TEND"] / dt) + 1):
        gut += ev.get(i, 0) * MM; ab = gut * dt / K["TA"]; out = n * KH * dt; gut -= ab; n += ab - out
        w += (n / K["NA"] - w) * min(1, dt / tw); W.append(w); C.append((n - K["NA"] * w) / (K["TBW"] * kg))
    return W, C


F0 = meal(0); F_HALF = meal(0, .5); F_ZERO = meal(0, 0)
W0, C0 = model(F0); WH, _ = model(F_HALF); WW, CW = model(F0, water=True); WL, _ = model(F0, light=True)
at = lambda a, t: a[int(round(t / 0.05))]
CHK = 6 * MM / (K["TBW"] * 60)         # 6gの塩を水なしで とかしたときの こさの上がり（体重60kg）


def kind_table():
    b = ""
    for i, q in enumerate(KINDS):
        b += (f"<tr><td>{q['name']}{'' if q['ok'] else '（仮の値）'}</td><td>{q['s']} g</td><td>{q['c']:.2f} ％</td><td>{soup_salt(i):.1f} g</td><td>{q['n']} g</td><td>{q['t']} g</td><td><b>{meal(i):.1f} g</b></td><td>{meal(i, 0):.1f} g</td></tr>")
    return ('<div class="tbl-scroll"><table style="min-width:640px"><thead><tr><th>種類</th><th>スープの量</th><th>スープのこさ</th><th>スープの塩</th><th>めん</th><th>具</th><th>全部飲む</th><th>スープを飲まない</th></tr></thead>'
            f"<tbody>{b}</tbody></table></div>")


def city_table():
    rows = [("神戸市（しょうゆラーメン）", "7.8 g", "汁をすべて残すと 1.8 g"), ("大阪市（ラーメン）", "7.1 g", "汁を半分で 4.6 g"), ("京都市（しょうゆラーメン）", "8.6 g", "—"), ("京都市（塩ラーメン）", "9.1 g", "スープを半分残すと 約2 g へる"),
            ("岐阜県（ラーメン）", "6.0〜7.0 g", "半分飲むと 4.0〜5.0 g"), ("千葉県（しょうゆラーメンのスープだけ）", "4.8 g", "半分残せば 2.4 g")]
    return '<div class="tbl-scroll"><table style="min-width:420px"><thead><tr><th>公的な資料</th><th>全部飲む</th><th>残したとき</th></tr></thead><tbody>' + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows) + "</tbody></table></div>"


def const_table():
    rows = [
        ("食塩1gのナトリウム", f"1000 ÷ {K['MOL']} ＝ {MM:.1f} mmol", "食事摂取基準（2025年版）のモル質量から計算"),
        ("血液のナトリウムのこさ", f"{K['NA']} mmol/L", "設定。MSDマニュアルの「136未満は低い・145をこえると高い」のあいだの値"),
        ("余分なナトリウムが半分になる時間", f"{K['HALF']} 時間", "学術論文（Bie 2018）"),
        ("体の水の割合", "体重のおよそ60％", "食事摂取基準（2025年版）「水」"),
        ("いつもの1食の食塩", f"{K['AVG']} ÷ 3 ＝ {K['AVG'] / 3:.2f} g", "令和5年の平均 9.8 g を3等分（3等分は設定）"),
        ("むくみが出はじめるめやす", "細胞外の水が 2.5 L をこえてふえたとき", "MSDマニュアル"),
        ("めんがスープを持ち上げる量", "ラーメン 55 g・つけめん 40 g", "大学の実験（男性の平均46.7g・女性60.9g）をもとに設定"),
        ("れんげ1ぱい", "30 g", "茨城県の資料"),
        ("塩が血に入る速さ・水を飲む速さ", "約1時間・約3時間（いっしょに飲むと約0.3時間）", "設定（めやす）"),
        ("食べた時刻と、翌日の食事", "夜7時に食べ、翌日は7時・12時・19時に食事", "設定（めやす）"),
        ("量の倍率", "少なめ 0.75・ふつう 1・大もり 1.3（めんとスープ）", "設定（めやす）"),
        ("どんぶりの形", f"内がわを球の一部とし、深さはふちの半径の {K['H']} 倍", "設定（めやす）"),
        ("チャレンジの判定", "「ぴったり」は ±" + "・".join(f"{l['tol']:.2f}" for l in LV) + f" g（やさしい・ふつう・むずかしい）。300点中 {K['WIN']}点でせいこう", "設定（めやす）"),
    ]
    return '<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>数字</th><th>出どころ</th></tr></thead><tbody>' + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows) + "</tbody></table></div>"


LEAD = (f"しょうゆラーメンを、スープまで飲みほすと、食塩は約{F0:.0f}g。スープを飲まなければ、約{F_ZERO:.0f}gです（めんについてくる分をふくむ計算）。"
        "どんぶりを指でかたむけて、塩がふえるようすと、翌日の体の水の見通しを見てみましょう。")
NOTE = "「翌日のむくみ」は、予測ではなく、計算上のめやすです。むくみの出方は、人によって大きくちがいます。治療中の人は、医師の指示にしたがってください。"

FAQ = [
    ("ラーメンのスープを飲みほすと、塩分は何グラムですか？",
     f"このページの計算では、しょうゆラーメンで約{F0:.2f} g（スープ{soup_salt(0):.2f} g・めん0.4 g・具1.6 g）です。神戸市の資料では7.8 g、大阪市では7.1 g、京都市では8.6 gとなっていて、店や量でかなり変わります。"),
    ("スープを半分のこすと、どれだけへりますか？",
     f"しょうゆラーメンの計算では、{F0:.2f} g が {F_HALF:.2f} g になり、約{F0 - F_HALF:.2f} g へります。半分飲んだときの数字には、めんがスープを持ち上げる分も入れています。"),
    ("スープを1口も飲まなければ、スープの塩は0ですか？",
     "0にはなりません。めんにスープがついてくるからです。大学の実験では、「汁を飲まないで」とお願いしても、ラーメン1ぱいで男性は平均46.7 g、女性は平均60.9 gの汁をとっていました。"),
    ("翌日、体の水はどのくらいふえますか？",
     f"しょうゆラーメンを飲みほした場合、翌朝で 0〜{at(W0, 12):.2f} L という計算です。とった塩が全部のこり、同じ濃さになるまで水がたまる、といういちばん大きい見積もりでは {F0 * LPG:.2f} L です。本当の量は人によって大きくちがい、水がほとんどふえなかったという研究もあります。"),
    ("むくみは、いつ、もとにもどりますか？",
     f"学術論文では、体のナトリウムのつり合いは、およそ{K['HALF']}時間で半分ずつ、新しい量に近づくとされています。この数字で計算すると、余分な塩は約2日で5分の1くらいになります。腎臓や心臓の病気があるときは、このとおりにはなりません。長く続くむくみは、受診してください。"),
    ("水をたくさん飲めば、むくみは早くとれますか？",
     "「早くとれる」と言える資料は、このページでは確かめられませんでした。水を飲むと、血の塩のこさが上がるのをおさえられた、という実験はあります。でも、このページの計算では、たまる水の量は塩の量で決まるので、水を飲んでもへりません。"),
    ("先に野菜を食べると、塩分のえいきょうはへりますか？",
     "食べる順番で、翌日の体の水がどう変わるかを調べた資料は、確かめられませんでした。だからこのページでは「はっきりしない」とし、グラフを動かしていません。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "スープの塩は、県の測定や市の計算例にもとづいています。ただし、とんこつとつけめんは仮の値です。体の水は、かんたんな式で計算しためやすで、汗・運動・体質・薬・病気などは入っていません。"),
]
REL = [("suibun", "💧", "1日の水分必要量シミュレーター"), ("ketsuatsu-check", "🩺", "血圧の判定チェッカー"), ("hito-karada", "🫀", "血液の循環シミュレーション"),
       ("shokuji-shouhi", "🏃", "この食事のエネルギーは運動何分ぶん？"), ("caffeine", "☕", "カフェイン残量シミュレーター"), ("ryouri-kumiawase", "🍳", "料理の組み合わせシミュレーター")]

ARTICLE = f"""
<h2>答え：飲みほすと約{F0:.0f}g。その4分の3は、スープの塩</h2>
<p>しょうゆラーメン1ぱいの食塩は、このページの計算で約{F0:.2f} g。そのうち<b>{soup_salt(0):.2f} g がスープ</b>です。めんは0.4 g、具は1.6 gほどです。だから、ラーメンの塩は「スープをどこまで飲むか」で大きく変わります。</p>
<ul>
<li>全部飲む：約{F0:.2f} g</li>
<li>半分のこす：約{F_HALF:.2f} g</li>
<li>スープを飲まない：約{F_ZERO:.2f} g（めんについてくる分が入るので、0にはなりません）</li>
</ul>
<p>1日の目標は、おとなの男性で7.5 g未満、女性で6.5 g未満（日本人の食事摂取基準 2025年版）です。1ぱいで目標に近い量になりますが、この目標は「ふだんの食べ方」についての数字です。好きな1ぱいを楽しむ日があって、ほかの食事をうす味にする。そんな合わせ方も、下の実験でためせます。</p>

<h2>種類べつの食塩の量</h2>
{kind_table()}
<p>しょうゆとみそは、<b>青森県が県内304店のスープを実際にはかった結果</b>（しょうゆ258品・みそ205品）のグラフから、まん中の品が入る値を使っています。しおは、京都市の計算例です。</p>
<p><b>とんこつとつけめんは、仮の値です。</b>スープの塩をはかった公的な数字が見つからなかったので、ほかの数字を当てはめています。「とんこつは少ない」「つけめんは多い」と言える根拠ではありません。</p>
<p>青森県の結果では、スープのこさは0.8％以下から2.0％以上まで、店によって大きくちがいました。「スープのこさ」のスライダーで、そのちがいもためせます。</p>
<h3>ほかの公的な資料とくらべる</h3>
{city_table()}

<h2>どんぶりを かたむけると、どうして底が見える？</h2>
<p>このページのどんぶりは、内がわを「球の一部」として計算しています。かたむけると、いちばん低いふちより上にあるスープだけが流れ出ます。球のうつわなら、どちらにかたむけても、水面はいつもまん丸です。ふちの角度が約{math.degrees(math.atan2(1, (1 + K['H'] ** 2) / (2 * K['H']) - K['H'])):.0f}度になると、全部流れます。</p>
<p>どんぶりは底がせまいので、<b>水面の高さが半分になると、のこりのスープは半分より ずっと少なく</b>なります。「まだ半分ある」と思っても、もうたくさん飲んでいる、というわけです。ぴったりチャレンジのコツも、ここにあります。</p>
<p>油の輪がくっつくのは、小さな輪がたくさんあるより、大きな1つになるほうが、水と油のさかいめが短くなって落ち着くからです。画面では、くっつく前とあとで、輪の面積の合計が同じになるように計算しています。</p>

<h2>塩をとると、体の水がふえるしくみ</h2>
<ol>
<li><b>塩が血に入る</b>：塩（ナトリウム）は、おもに小腸で体に入り、血がほんの少しこくなります。</li>
<li><b>のどがかわく</b>：脳が、こくなったことに気づいて、水を飲みたくなります。</li>
<li><b>こさがもどる</b>：水を飲むと、こさはもとにもどります。そのかわり、体の水は少しふえています。</li>
<li><b>尿で出る</b>：腎臓が、余分な塩と水を、時間をかけて外へ出します。体から出るナトリウムの90％以上は、尿からです。</li>
</ol>
<p>食塩6 gを入れたスープと、入れないスープをくらべた実験（10人）では、血のナトリウムは 3.13 mmol/L 高くなりました。このページの式で、体重60 kgの人が、水を飲まずに6 gの塩をとったとして計算すると {CHK:.2f} mmol/L。近い数字になります。</p>

<h2>「ふえる水」の計算のしかた</h2>
<ol>
<li>食塩1 gには、ナトリウムが {MM:.1f} mmol 入っています（1000 ÷ {K['MOL']}）。</li>
<li>血のナトリウムのこさを {K['NA']} mmol/L とすると、同じこさになるのに必要な水は、{MM:.1f} ÷ {K['NA']} ＝ <b>{LPG * 1000:.0f} mL</b> です。</li>
<li>だから、{F0:.2f} g の塩が全部のこったとすると、{F0:.2f} × {LPG:.3f} ＝ <b>{F0 * LPG:.2f} L</b>。これが<b>いちばん大きい見積もり</b>です（スープやめんにふくまれる水も、この中に入ります）。</li>
<li>でも、腎臓は、いつもの食事の分の塩は、いつもどおり出しています。そこで「いつもの1食（{K['AVG'] / 3:.2f} g）より多い分」だけを余分と考え、{K['HALF']}時間で半分ずつ出ていくとすると、翌朝で {at(W0, 12):.2f} L です。</li>
<li>いっぽう、塩を多くとっても、体の細胞の外の水はふえなかった、という実験もあります。だから<b>実際に近い幅は「0〜{at(W0, 12):.2f} L」</b>としています。</li>
</ol>
<p>MSDマニュアルでは、むくみが出るのは、ふつう、細胞の外の水が<b>2.5 Lをこえて</b>たまったとき、とされています。ラーメン1ぱいの計算は、いちばん大きい見積もりでも、それより少ない量です。翌朝に「顔が重い」と感じる人もいれば、何も感じない人もいます。その感じ方までは、このページでは計算できません。</p>

<h2>4つの くふうは、効く？ 効かない？</h2>
<ul>
<li><b>スープを半分のこす ＝ 効く。</b>とる塩が約{F0 - F_HALF:.2f} g へり、翌朝の水の計算も {at(W0, 12):.2f} L から {at(WH, 12):.2f} L に下がります。</li>
<li><b>水を飲む ＝ こさには効く。たまる水はへらない。</b>塩3 g入りのスープを飲む実験（10人）では、水をいっしょに飲むと、血のこさの上がりがおさえられました。でも、体にとどまる水の量は、のこった塩の量で決まる計算なので、へりません。</li>
<li><b>翌日うす味 ＝ 少しずつ効く。</b>翌朝は変わりません。翌日の夜には、計算で {(at(W0, 23.9) - at(WL, 23.9)) * 1000:.0f} mL ほどのちがいになります（翌日の食事を目標の7.5 gに合わせた場合）。</li>
<li><b>先に野菜 ＝ はっきりしない。</b>食べる順番で、翌日の体の水が変わるかどうかは、資料で確かめられませんでした。だから、グラフは動かしていません。野菜を食べること自体を、やめる理由ではありません。</li>
</ul>

<h2>気をつけたいこと・受診のめやす</h2>
<ul>
<li>高血圧・慢性腎臓病の人には、重くなるのをふせぐために、1日6 g未満という別の目標があります。<b>高血圧・腎臓・心臓の病気がある人、治療中の人は、塩も水も、医師の指示にしたがってください。</b></li>
<li>むくみが<b>続くとき</b>は、受診しましょう。<b>急にむくんだ・片足だけ・強いいたみ・息切れ・せきと血</b>などがあるときは、すぐに医師の診察を受けてください（MSDマニュアルの「警戒すべき徴候」）。心臓・肺・腎臓の病気をしたことがある人や、妊娠中の人のむくみも、すぐ受診とされています。</li>
</ul>

<h2>使った数字</h2>
{const_table()}

<h2>このシミュレーターで単純にしていること（めやす）</h2>
<ul>
<li>体の水の計算は、塩と水だけのかんたんな式です。汗・運動・気温・お酒・月経・薬・体質・ホルモンの1つ1つは入れていません。</li>
<li>塩を多くとっても、水がふえない研究・のどがかわきにくくなる研究もあり、しくみは今も調べられています。だから、1つの数字ではなく幅で見せています。</li>
<li>めんが持ち上げるスープは、量だけを当てはめています。大学の実験では、めんが塩をよく吸うので、塩はもう少し多くなりました（ラーメンで1.34〜1.47 g）。</li>
<li>1日の目標とくらべる数字は「未満」のめやすです。1日こえたから病気になる、という線ではありません。</li>
<li>体の絵の内臓・血管は、しくみがわかるように、形と場所をかんたんにしています。塩のつぶ・水のしずくの数は、計算した量に合わせています。</li>
<li>どんぶりの底の絵は、このページで作ったものです。実在のお店や商品とは、関係ありません。</li>
</ul>

<h2>まとめ：好きな1ぱいを、知って楽しむ</h2>
<p>ラーメンの塩の多くは、スープにあります。飲みほすと約{F0:.0f} g、半分のこすと約{F_HALF:.0f} g。翌朝の体の水は 0〜{at(W0, 12):.2f} L という計算で、多くは1〜2日かけて尿で出ていきます。「今日は飲みほす日」「今日は半分の日」。数字を知っていれば、どちらもえらべます。</p>
"""


def a(url, t=None): return f'<a href="{url}" target="_blank" rel="noopener">{t or url}</a>'


REFS = [
    "青森県「県内飲食店の麺類塩分調査の結果が出ました！」 " + a("https://www.pref.aomori.lg.jp/soshiki/kenko/ganseikatsu/menrui_enbun.html") + "・パンフレット " + a("https://www.pref.aomori.lg.jp/soshiki/kenko/ganseikatsu/files/men_kenmin.pdf") +
    " （304店・しょうゆ258品とみそ205品のスープのこさ・量・塩の分布。めん0.4 g・具1.6 g、参考値のスープ300 g・1.5％）",
    "京都市「麺類・汁物の摂取塩分を減らすコツ」 " + a("https://www.city.kyoto.lg.jp/hokenfukushi/cmsfiles/contents/0000194/194990/menruishirumonosessyuenbun.pdf") + " （塩ラーメン：めん1.2 g・スープ350mL 6.8 g・具1.1 g・合計9.1 g）、「食品の塩分含有量」 " + a("https://www.city.kyoto.lg.jp/hokenfukushi/cmsfiles/contents/0000194/194990/syokuhinenbunganyuryo.pdf") + " （しょうゆラーメン8.6 g）",
    "神戸市の食塩量の一覧 " + a("https://www.city.kobe.lg.jp/a15830/kenko/health/promotion/eating/salt.html") + " （しょうゆラーメン7.8 g・汁をすべて残すと1.8 g）",
    "大阪市の食塩のリーフレット " + a("https://www.city.osaka.lg.jp/kenko/cmsfiles/contents/0000506/506499/r6tekien.pdf") + " （ラーメン 汁全量7.1 g・汁半量4.6 g）／岐阜県 " + a("https://www.pref.gifu.lg.jp/uploaded/attachment/505344.pdf") + " （全部飲む6.0〜7.0 g・半分4.0〜5.0 g）／千葉県野田健康福祉センター " + a("https://www.pref.chiba.lg.jp/kf-noda/kyuusyoku/documents/2.pdf") + " （しょうゆラーメンのスープ4.8 g）",
    "茨城県の節塩リーフレット " + a("https://www.pref.ibaraki.jp/hokenfukushi/hiho/kenko/hitathc/kenko/documents/setuen.pdf") + " （ひとくち＝レンゲ大1杯 30 g）",
    "文部科学省「食品成分データベース（日本食品標準成分表（八訂）増補2023年）」中華めん ゆで " + a("https://fooddb.mext.go.jp/details/details.pl?ITEM_NO=1_01048_7") + " （食塩相当量 100 gあたり0.2 g）",
    "近藤今子・小嶋汐美「麺料理摂取時における意識的に汁を飲まない場合の汁および汁からの食塩摂取量」東海公衆衛生雑誌 6(1), 2018 " + a("https://www.jstage.jst.go.jp/article/tpha/6/1/6_70/_pdf") + " （ラーメンで摂取した汁：男性46.7 g・女性60.9 g、塩1.34 g・1.47 g。つけそばのつゆ3.00％）",
    "厚生労働省「日本人の食事摂取基準（2025年版）」策定検討会報告書 " + a("https://www.mhlw.go.jp/stf/newpage_44138.html") + "・多量ミネラル " + a("https://www.mhlw.go.jp/content/10904750/001316468.pdf") + "・水 " + a("https://www.mhlw.go.jp/content/10904750/001316470.pdf") + " （食塩相当量の目標量：18歳以上の男性7.5 g未満・女性6.5 g未満、10〜11歳6.0 g未満、8〜9歳5.0 g未満。ナトリウムの90％以上は尿中へ。水は体重のおよそ60％）",
    "農林水産省 " + a("https://www.maff.go.jp/j/syokuiku/minna_navi/topics/topics5_04.html") + " （令和5年国民健康・栄養調査：1日の食塩摂取量の平均9.8 g。高血圧で治療している人は1日6.0 g未満）",
    "Bie P. Mechanisms of sodium balance. Am J Physiol Regul Integr Comp Physiol. 2018 " + a("https://pubmed.ncbi.nlm.nih.gov/30110176/") + " （つり合いがうつる半減期21時間・抄録で確認）",
    "Suckling RJ ほか. Kidney Int. 2012 " + a("https://pubmed.ncbi.nlm.nih.gov/22048126/") + " （食塩6 g入りのスープで、血しょうナトリウムが3.13 mmol/L 上昇・抄録）",
    "Kanbay M ほか. J Clin Hypertens. 2018 " + a("https://pubmed.ncbi.nlm.nih.gov/30232829/") + " （食塩3 gのスープで2.5 mmol/L 上昇。水500 mL・750 mLをいっしょに飲むと、上昇がおさえられた・抄録）",
    "Heer M ほか. Br J Nutr. 2009 " + a("https://pubmed.ncbi.nlm.nih.gov/19173770/") + " （ふつうの塩の期間には細胞外液が約2 Lふえ、さらに塩をふやした期間には ふえなかった・抄録）／Rakova N ほか. J Clin Invest. 2017 " + a("https://pubmed.ncbi.nlm.nih.gov/28414302/") + " （長い期間の実験では、塩をふやすと飲む水がへった・抄録）／Bankir L ほか. Ann Nutr Metab. 2017 " + a("https://pubmed.ncbi.nlm.nih.gov/28614828/") + " （塩を急にふやした最初の数日は、飲む量がふえ、体重がふえる・抄録）",
    "MSDマニュアル プロフェッショナル版「体液量過剰」 " + a("https://www.msdmanuals.com/ja-jp/professional/10-%E5%86%85%E5%88%86%E6%B3%8C%E7%96%BE%E6%82%A3%E3%81%A8%E4%BB%A3%E8%AC%9D%E6%80%A7%E7%96%BE%E6%82%A3/%E6%B0%B4%E4%BB%A3%E8%AC%9D/%E4%BD%93%E6%B6%B2%E9%87%8F%E9%81%8E%E5%89%B0", "体液量過剰のページ") + " （ふつう2.5 Lをこえると浮腫が発生）・「低ナトリウム血症」「高ナトリウム血症」（136未満・145をこえる）／家庭版「むくみ」 " + a("https://www.msdmanuals.com/ja-jp/home/06-%E5%BF%83%E8%87%93%E3%81%A8%E8%A1%80%E7%AE%A1%E3%81%AE%E7%97%85%E6%B0%97/%E5%BF%83%E8%87%93%E3%81%A8%E8%A1%80%E7%AE%A1%E3%81%AE%E7%97%85%E6%B0%97%E3%81%AE%E7%97%87%E7%8A%B6/%E3%82%80%E3%81%8F%E3%81%BF", "むくみのページ") + " （警戒すべき徴候・受診のめやす）",
]

STAGE = r"""
<style>
.panel h2.rm-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.rm-h:first-child{margin-top:0}
.rm-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#fff4e6;border:1.5px solid #ffc078;border-radius:12px;padding:9px 13px;margin:12px 0 0;font-size:13.5px;line-height:1.6}
.rm-req b{color:#c2410c;font-size:12.5px;white-space:nowrap}
.rm-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px;overflow-wrap:anywhere}
.rm-note{font-size:13px;color:var(--ink);background:#fbf3e6;border-left:4px solid #c4442b;border-radius:6px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.75;overflow-wrap:anywhere}
#rmWrap{position:relative;border-radius:16px;overflow:hidden;background:#4a2413;box-shadow:0 8px 24px rgba(70,30,8,.28)}
#rmCv{display:block;width:100%;aspect-ratio:1/1.06;touch-action:pan-y;cursor:grab;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
.rm-hud{position:absolute;left:8px;top:8px;color:#fff;background:rgba(34,12,4,.74);border:1px solid rgba(255,214,150,.35);border-radius:12px;padding:6px 12px 7px;line-height:1.2;pointer-events:none}
.rm-hud small{display:block;font-size:11px;font-weight:700;color:#ffe2b4}
.rm-hud b{font-size:29px;font-variant-numeric:tabular-nums;letter-spacing:-.01em}
.rm-hud i{font-style:normal;font-size:14px;font-weight:800;margin-left:3px}
.rm-hud em{display:block;font-style:normal;font-size:12px;font-weight:800;color:#ffd58a}
.rm-ov{position:absolute;right:8px;top:8px}
.rm-ov button{border:1px solid rgba(255,214,150,.35);border-radius:999px;background:rgba(34,12,4,.74);color:#fff;font:inherit;font-weight:800;font-size:12px;padding:8px 12px;min-height:40px;cursor:pointer}
#rmRes{position:absolute;left:10px;right:10px;bottom:10px;background:rgba(255,252,244,.96);border-radius:14px;padding:12px 14px;box-shadow:0 6px 20px rgba(40,10,0,.4);color:#2b1a10;font-size:13px;line-height:1.6}
#rmRes .big{display:block;font-size:20px;color:#b8371f;line-height:1.35}
#rmRes span{display:block}#rmRes .tip{color:#5f4a38;font-size:12px;margin-top:4px}
#rmRes hr{border:0;border-top:1px dashed #d8bf98;margin:7px 0}
#rmRes button{margin-top:9px;width:100%;border:0;border-radius:10px;background:#b8371f;color:#fff;font:inherit;font-weight:800;min-height:46px;cursor:pointer}
.rm-msg{min-height:3.2em;font-size:14px;font-weight:700;line-height:1.6;margin:10px 2px 8px;color:var(--ink)}
.rm-act{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.rm-act button{border:0;border-radius:13px;font:inherit;font-weight:800;cursor:pointer;min-height:54px;padding:7px 6px;font-size:14px;color:#4a230c;background:#f6dfb6;box-shadow:0 3px 0 #d3a968;line-height:1.3;touch-action:manipulation;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
.rm-act button small{display:block;font-size:11px;font-weight:700;opacity:.85}
.rm-act button:active,.rm-act button.on{transform:translateY(2px);box-shadow:0 1px 0 #d3a968}
.rm-act button:disabled{opacity:.42;cursor:default}
.rm-act #bTilt{grid-column:1/-1;background:#b8371f;color:#fff;font-size:18px;min-height:64px;box-shadow:0 4px 0 #7c1f0e;touch-action:none}
.rm-act #bTilt.on{background:#d3492c;box-shadow:0 1px 0 #7c1f0e}
.rm-act #bStop{background:#1f4f86;color:#fff;box-shadow:0 3px 0 #12325a;font-size:16px}
.rm-act #bAgain{grid-column:1/-1;background:#fff;box-shadow:none;border:1.5px solid #dcc9a6;min-height:44px;font-size:13px}
.rm-chips{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 9px;align-items:center}
.rm-chips>span{font-size:12px;font-weight:800;color:var(--ink-2);margin-right:2px}
.rm-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 12px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px}
.rm-chips button.on{background:#fbe7c8;border-color:#c26a1e;color:#8a3a08}
.rm-chips button i{font-style:normal;font-size:10px;background:#8a7a66;color:#fff;border-radius:4px;padding:1px 4px;margin-left:4px;vertical-align:1px}
.rm-mode button{font-size:14px;min-height:44px;padding:9px 15px}
.rm-bar{position:relative;height:30px;border-radius:9px;background:#efe6d6;margin:28px 0 8px;overflow:visible;display:flex}
.rm-bar>i{display:block;height:100%;transition:width .12s linear}.rm-bar>i:first-child{border-radius:9px 0 0 9px}
.rm-bar .ln{position:absolute;top:-7px;bottom:-5px;width:3px;background:#2b1a10;border-radius:2px}
.rm-bar .ln b{position:absolute;top:-18px;left:0;font-size:12px;white-space:nowrap;color:#2b1a10}
.rm-leg{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:12.5px;font-weight:700;color:var(--ink)}
.rm-leg span::before{content:"";display:inline-block;width:11px;height:11px;border-radius:3px;background:var(--c);margin-right:5px;vertical-align:-1px}
.rm-leg b{font-variant-numeric:tabular-nums}
.rm-sum{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-top:10px}
.rm-sum.t3{grid-template-columns:repeat(4,minmax(0,1fr))}
.rm-sum div{background:#fbf3e6;border-radius:12px;padding:10px 9px;min-width:0}
.rm-sum span{display:block;font-size:12px;color:#6b4a2e;font-weight:800}
.rm-sum b{display:block;font-size:22px;color:#8a2a12;font-variant-numeric:tabular-nums;line-height:1.35;overflow-wrap:anywhere}
.rm-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.5}
.rm-sum .w b{color:#1c5f8f}.rm-sum .w{background:#eaf4fa}
.rm-sl{margin:10px 0 2px}.rm-sl label{display:flex;justify-content:space-between;gap:8px;font-weight:800;font-size:13px}
.rm-sl label b{color:#8a3a08;font-variant-numeric:tabular-nums;white-space:nowrap}
.rm-sl input{width:100%;height:34px;accent-color:#b8371f;touch-action:pan-y}
.rm-hint{font-size:12.5px;color:var(--ink-2);margin:4px 0 8px;line-height:1.7}
.rm-more{border:1px solid var(--line);border-radius:12px;padding:10px 13px;margin:10px 0}.rm-more summary{cursor:pointer;font-weight:800;font-size:13.5px}
#rmArts{display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:8px}
#rmArts canvas{width:100%;height:auto;display:block}#rmArts small{display:block;text-align:center;font-size:11px;font-weight:700;margin-top:2px;line-height:1.3}
.rm-x{display:grid;grid-template-columns:1fr 1fr;gap:9px;margin:10px 0}
.rm-x button{text-align:left;border:2px solid var(--line);background:#fff;border-radius:13px;padding:11px 12px;font:inherit;cursor:pointer;color:var(--ink);line-height:1.55;font-size:12.5px;min-width:0}
.rm-x button.on{border-color:#1c6ea6;background:#f1f8fc}
.rm-x strong{display:block;font-size:14.5px}.rm-x strong::before{content:"＋ ";color:#8a7a66}.rm-x .on strong::before{content:"✓ ";color:#1c6ea6}
.rm-x em{display:inline-block;font-style:normal;font-weight:800;font-size:11.5px;border-radius:6px;padding:2px 7px;margin:3px 0;background:#dff0e2;color:#1d6b34}
.rm-x em.h{background:#fff0c9;color:#7d5300}.rm-x em.q{background:#ece8e1;color:#5a5148}
.rm-x span{display:block}.rm-x .shake{animation:rmsh .4s}@keyframes rmsh{25%{transform:translateX(-4px)}60%{transform:translateX(4px)}}
#rmGraph,#rmBody{display:block;width:100%;border-radius:14px;border:1px solid var(--line);touch-action:pan-y}
#rmGraph{aspect-ratio:16/9}#rmBody{aspect-ratio:16/8.4;margin-top:10px}
.rm-ph{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin:8px 0 0;padding:0;list-style:none}
.rm-ph li{background:#f4eee4;border-radius:10px;padding:8px 9px;font-size:12px;line-height:1.5;border:2px solid transparent;margin:0}.rm-ph li b{display:block;font-size:13px}.rm-ph li.on{border-color:#c4442b;background:#fff3ea}
.rm-play{display:flex;gap:10px;align-items:center;margin-top:8px}.rm-play button{flex:none;border:0;border-radius:10px;background:#1c5f8f;color:#fff;font:inherit;font-weight:800;font-size:13px;min-height:44px;padding:8px 13px;cursor:pointer}.rm-play input{flex:1;min-width:0;height:36px;accent-color:#1c5f8f;touch-action:pan-y}
.article .seo-refs li{overflow-wrap:anywhere}.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:520px}.article h3{font-size:16px;margin:18px 0 6px}
[hidden]{display:none!important}
@media (min-width:760px){#rmCv{aspect-ratio:16/9.6}.rm-act{grid-template-columns:2fr 1fr 1fr}.rm-act #bTilt,.rm-act #bAgain{grid-column:auto}.rm-act #bAgain{grid-column:1/-1}#rmRes{left:auto;width:360px}.rm-x{grid-template-columns:repeat(4,1fr)}.rm-msg{min-height:1.7em}.rm-hud b{font-size:36px}}
@media (max-width:640px){#rmGraph{aspect-ratio:1/1}#rmBody{aspect-ratio:1/1.02}.rm-sum.t3{grid-template-columns:1fr 1fr}.rm-ph{grid-template-columns:1fr 1fr}#rmArts{grid-template-columns:repeat(4,minmax(0,1fr))}.rm-x button{padding:10px 10px}}
</style>
"""


def body_html():
    kinds = "".join(f'<button type="button" data-kind="{i}" class="{"on" if i == 0 else ""}" aria-pressed="{"true" if i == 0 else "false"}">{q["name"].replace("ラーメン", "")}{"" if q["ok"] else "<i>仮</i>"}</button>' for i, q in enumerate(KINDS))
    goals = "".join(f'<button type="button" data-goal="{i}" class="{"on" if i == 0 else ""}" aria-pressed="{"true" if i == 0 else "false"}">{n}（{v}g未満）</button>' for i, (n, v) in enumerate(K["GOALS"]))
    lvs = "".join(f'<button type="button" data-lv="{i}" class="{"on" if i == 0 else ""}" aria-pressed="{"true" if i == 0 else "false"}">{l["name"]}</button>' for i, l in enumerate(LV))
    return f"""
  <section class="panel" id="resultPanel">
    <div class="rm-chips rm-mode" role="group" aria-label="モードをえらぶ">
      <button type="button" id="mEat" class="on" aria-pressed="true">🍜 食べる</button>
      <button type="button" id="mCh" aria-pressed="false">🎯 ぴったりチャレンジ</button>
    </div>
    <div class="rm-chips" id="boxEat" role="group" aria-label="ラーメンの種類">{kinds}</div>
    <div class="rm-chips" id="boxCh" role="group" aria-label="むずかしさ" hidden>{lvs}</div>
    <div id="rmWrap">
      <canvas id="rmCv" aria-label="湯気の立つラーメンのどんぶり。下へなぞるとかたむいてスープを飲み、タップするとめんを食べます"></canvas>
      <div class="rm-hud"><small id="hL">とった食塩</small><b id="hSalt">0.00</b><i>g</i><em id="hSub"></em></div>
      <div class="rm-ov"><button type="button" id="rmSnd" aria-pressed="false">🔇 音 切</button></div>
      <div id="rmRes" hidden><div id="rmResIn" aria-live="polite"></div><button type="button" id="chNext">つぎの問題 →</button></div>
    </div>
    <p class="rm-msg" id="rmMsg" aria-live="polite">どんぶりを<b>下へなぞる</b>か、赤いボタンをおしつづけると、スープが飲めます。</p>
    <div class="rm-act">
      <button type="button" id="bTilt">🍜 かたむけて飲む<small>おしているあいだ、どんぶりがかたむく</small></button>
      <button type="button" id="bMen">🥢 めんをすする<small id="bMenS">あと 5 口</small></button>
      <button type="button" id="bStop" hidden>✋ ここまで！</button>
      <button type="button" id="bSpoon">🥄 れんげで1口<small>30 g</small></button>
      <button type="button" id="bAgain">🔁 もう1ぱい（はじめから）</button>
    </div>

    <div id="boxG">
      <div class="rm-bar" aria-hidden="true"><i id="gO" style="background:#b9ae9d"></i><i id="gN" style="background:#e3b04b"></i><i id="gT" style="background:#a4623c"></i><i id="gC" style="background:#e9826a"></i><i id="gS" style="background:#c4442b"></i><span class="ln" id="gLine"><b id="gLineT"></b></span></div>
      <div class="rm-leg"><span style="--c:#e3b04b">めん <b id="vN"></b> g</span><span style="--c:#a4623c">具 <b id="vT"></b> g</span><span style="--c:#e9826a">めんについたスープ <b id="vC"></b> g</span><span style="--c:#c4442b">飲んだスープ <b id="vS"></b> g</span></div>
      <div class="rm-sum">
        <div><span>この1ぱいの食塩</span><b id="rTot"></b><small id="rTotS"></small></div>
        <div><span id="rRestL">今日 あと</span><b id="rRest"></b><small id="rRestS"></small></div>
      </div>
      <details class="rm-more"><summary>⚙ 量・こさ・目標・ほかの食事を変える</summary>
        <div class="rm-chips" style="margin-top:12px"><span>量</span><button type="button" data-size="0" aria-pressed="false">少なめ</button><button type="button" data-size="1" class="on" aria-pressed="true">ふつう</button><button type="button" data-size="2" aria-pressed="false">大もり</button></div>
        <div class="rm-sl"><label for="sConc"><span>スープのこさ（店によってちがう）</span><b id="vConc"></b></label><input type="range" id="sConc" min="0.8" max="3" step="0.05" value="1.4"></div>
        <p class="rm-hint" id="kNote"></p>
        <div class="rm-chips"><span>1日の目標</span>{goals}</div>
        <div class="rm-sl"><label for="sOther"><span>今日、ほかの食事でとった食塩</span><b id="vOther">0.0 g</b></label><input type="range" id="sOther" min="0" max="8" step="0.1" value="0"></div>
      </details>
    </div>
    <h2 class="rm-h">🎨 どんぶりの底 図鑑 <span id="rmArtN"></span></h2>
    <p class="rm-hint">スープがなくなると、底の絵が出てきます。絵は8しゅるい。画面の中なら、何ばい飲んでも塩分ゼロです。</p>
    <div id="rmArts"></div>

    <h2 class="rm-h">🔬 実験：翌日の体の水は、どうなる？</h2>
    <p class="rm-note">これは<b>予測ではなく、計算上のめやす</b>です。むくみの出方は、人によって大きくちがいます。</p>
    <p class="rm-hint" id="labNow" style="margin-top:9px"></p>
    <div class="rm-x">
      <button type="button" data-x="half" aria-pressed="false"><strong>スープを半分のこす</strong><em>効く</em><span id="xHalf"></span></button>
      <button type="button" data-x="water" aria-pressed="false"><strong>水を飲む</strong><em class="h">こさにだけ効く</em><span id="xWater"></span></button>
      <button type="button" data-x="light" aria-pressed="false"><strong>翌日うす味</strong><em>少しずつ効く</em><span id="xLight"></span></button>
      <button type="button" data-x="veg" aria-pressed="false"><strong>先に野菜</strong><em class="q">はっきりしない</em><span>食べる順番で翌日の水が変わる、という資料を確かめられませんでした。<b>グラフは動かしません</b></span></button>
    </div>
    <canvas id="rmGraph" aria-label="食べてから3日間の、体にふえた水の量の幅と、血の塩のこさのグラフ"></canvas>
    <p class="rm-hint">青い幅＝<b>実際に近い幅</b>（下の0は「ふえなかった」研究、上の線は計算の値）。赤い点線＝いちばん大きい見積もり。灰色の点線＝くふうの前。うすい灰色のたて帯は、ねている時間です。</p>
    <div class="rm-sum t3">
      <div><span>食塩</span><b id="mSalt"></b><small>この条件で</small></div>
      <div class="w"><span>翌朝、ふえた水</span><b id="mReal"></b><small id="mRealS"></small></div>
      <div class="w"><span>最大の見積もり</span><b id="mMax"></b><small>塩が全部のこったら</small></div>
      <div><span>こさの上がり</span><b id="mConc"></b><small>mmol/L（いちばん高いとき）</small></div>
    </div>
    <div class="rm-sl"><label for="sKg"><span>体重（こさの計算に使います）</span><b id="vKg">60 kg</b></label><input type="range" id="sKg" min="25" max="110" step="1" value="60"></div>

    <h2 class="rm-h">💧 体の中では、何が起きている？</h2>
    <canvas id="rmBody" aria-label="体の中の塩と水の動きの絵。塩のつぶが血管に入り、のどがかわいて水を飲み、腎臓から尿で出ていくようす"></canvas>
    <div class="rm-play"><button type="button" id="bPlay">▶ 3日間を早送り</button><input type="range" id="sT" min="0" max="72" step="0.25" value="12" aria-label="食べてからの時間"></div>
    <ul class="rm-ph"><li data-ph="0"><b>① 塩が血に入る</b>血がほんの少しこくなる</li><li data-ph="1"><b>② のどがかわく</b>脳が気づいて、水を飲みたくなる</li><li data-ph="2"><b>③ こさがもどる</b>そのかわり、体の水が少しふえる</li><li data-ph="3"><b>④ 尿で出る</b>腎臓が、塩と水を少しずつ外へ</li></ul>
    <p class="rm-hint">白い四角1つ＝余分な塩0.25 g、青いしずく1つ＝ふえた水25 mL（幅の上のほうの線で計算）。</p>
    <p class="rm-note">高血圧・腎臓・心臓の病気がある人や、治療中の人は、塩も水も<b>医師の指示</b>にしたがってください。むくみが<b>続くとき</b>や、急に・片足だけ・息切れをともなうときは、受診してください。</p>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""


JS = r"""
(() => {
  const K = __CONST__, KINDS = __KINDS__, LV = __LV__;
  const $ = id => document.getElementById(id), TAU = Math.PI * 2, PI = Math.PI;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t;
  const ease = t => t < 0 ? 0 : t > 1 ? 1 : t * t * (3 - 2 * t);
  const f1 = v => (Math.round(v * 10) / 10).toFixed(1), f2 = v => (Math.round(v * 100) / 100).toFixed(2);
  const RM = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif', SERIF = '"Hiragino Mincho ProN","Yu Mincho","Noto Serif JP",serif';
  function rng(s) { s >>>= 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  let R0 = Math.random;

  // ================= 計算 =================
  // どんぶりの内がわは「球の一部」。ふちの半径 A=1、深さ H から球の半径 R と、球の中心からふちの面までのきょり E が決まる
  const A = 1, H = K.H, R = (A * A + H * H) / (2 * H), E = R - H;
  const D0 = E + K.GAP;                                   // はじめの水面の深さ（球の中心から）
  const capV = d => { const h = clamp(R - d, 0, 2 * R); return PI * h * h * (3 * R - h) / 3; };   // 球の一部の体積
  const V0 = capV(D0), THMAX = Math.atan2(A, E);          // この角度までかたむけると、ちょうど空になる
  function depth(v) { let a = D0 - 0.02, b = R; for (let i = 0; i < 26; i++) { const m = (a + b) / 2; if (capV(m) > v) a = m; else b = m; } return (a + b) / 2; }
  const lip = th => E * Math.cos(th) + A * Math.sin(th);  // いちばん低いふちの、球の中心からの深さ
  const MM = 1000 / K.MOL;                                // 食塩1gに入っているナトリウム（ミリモル）
  const LPG = MM / K.NA;                                  // 食塩1gに見合う水（L）
  const HL = Math.LN2 / K.HALF;                           // 1時間あたりに出ていく割合

  function parts(k, sz, frac, eat, conc, clg) {                // frac＝飲んだスープの割合（めんが持ち上げた分をのぞく）, eat＝めん・具を食べた割合
    const q = KINDS[k], m = K.SZ[sz], c = (conc || q.c) / 100, S = q.s * m, cl = clg === undefined ? q.cl * m * eat : clg;
    const drunk = Math.min(S - cl, S * frac);
    return { noodle: q.n * m * eat, top: q.t * eat, cling: cl * c, soup: drunk * c, S, clG: cl, drunk, total: q.n * m * eat + q.t * eat + cl * c + drunk * c, all: q.n * m + q.t + S * c, c };
  }
  // 塩と水のモデル：salt＝この1食の食塩(g)。いつもの1食より多い分だけ、余分の塩になる
  function model(salt, o) {
    const dt = 0.05, N = Math.round(K.TEND / dt), TBW = K.TBW * o.kg, usual = K.AVG / 3, next = o.light ? o.goal / 3 : usual;
    const pend = [[0, salt - usual], [12, next - usual], [17, next - usual], [24, next - usual]];
    const tw = o.water ? K.TW1 : K.TW0; let n = 0, w = 0, gut = 0; const W = [], C = [], S = [];
    for (let i = 0; i <= N; i++) {
      const t = i * dt; for (const p of pend) if (Math.abs(t - p[0]) < dt / 2) gut += p[1] * MM;
      const ab = gut * dt / K.TA, out = n * HL * dt; gut -= ab; n += ab - out;
      const want = n / K.NA; w += (want - w) * Math.min(1, dt / tw);
      W.push(w); C.push((n - K.NA * w) / TBW); S.push(n / MM);
    }
    const at = (a, t) => { const x = clamp(t / dt, 0, N), i = Math.min(N - 1, x | 0); return lerp(a[i], a[i + 1], x - i); };
    return { W, C, S, dt, w: t => at(W, t), c: t => at(C, t), s: t => at(S, t), wMax: Math.max(...W), cMax: Math.max(...C), max: salt * LPG, morning: at(W, 12), extra: salt - usual };
  }

  // ================= 状態 =================
  const KEY = 'shimulabo-ramen-enbun-v1';
  let sv = { art: [], best: [0, 0, 0] };
  try { const j = JSON.parse(localStorage.getItem(KEY)); if (j && Array.isArray(j.art) && Array.isArray(j.best)) sv = j; } catch (e) { }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(sv)); } catch (e) { } };
  const NB = K.NB;
  const G = { mode: 'eat', k: 0, sz: 1, conc: 0, v: V0, th: 0, thv: 0, tgt: 0, hold: false, drag: null, clingV: 0, bites: 0, art: 0, done: false, flow: 0, slosh: 0, sloshV: 0, slx: 0, slxV: 0, t: 0, acts: [], shown: 0, touched: false, zoom: 1, reveal: 0, heat: 1, artNew: false };
  const L = { half: false, veg: false, water: false, light: false, kg: 60, goal: 0, other: 0, t: 12, play: false };
  const goalV = () => K.GOALS[L.goal][1];
  const kd = () => KINDS[G.k], conc = () => G.conc || kd().c, soupG = () => kd().s * K.SZ[G.sz], eat = () => G.bites / NB;
  const drunkFrac = () => clamp(1 - G.v / V0 - G.clingV / V0, 0, 1);
  const cur = () => parts(G.k, G.sz, drunkFrac(), eat(), conc(), G.clingV / V0 * soupG());
  const started = () => G.bites > 0 || drunkFrac() > 0.004;

  function pickArt() { const rest = ARTS.map((_, i) => i).filter(i => !sv.art.includes(i)); return rest.length && R0() < 0.7 ? rest[(R0() * rest.length) | 0] : (R0() * ARTS.length) | 0; }
  function newBowl(noMen) {
    Object.assign(G, { v: V0, th: 0, thv: 0, tgt: 0, hold: false, drag: null, clingV: 0, bites: 0, art: pickArt(), done: false, flow: 0, acts: [], shown: 0, reveal: 0, heat: 1, artNew: false });
    if (noMen) { G.bites = NB; G.clingV = 0; }
    seedOil(); G.sloshV = 0.5;
  }

  // ================= 油の輪 =================
  let oil = [];
  function seedOil() { const q = kd(), r = rng((R0() * 1e9) | 0); oil = []; for (let i = 0; i < q.oil; i++) { const a = r() * TAU, d = Math.sqrt(r()) * 0.93; oil.push({ x: Math.cos(a) * d, y: Math.sin(a) * d, vx: 0, vy: 0, r: 0.013 + Math.pow(r(), 2.2) * 0.055, w: 0, p: r() * TAU }); } }
  function stepOil(dt, r) {
    const n = oil.length;
    for (let i = 0; i < n; i++) {
      const p = oil[i]; const X = p.x * r, Y = p.y * r;
      p.vx += (-p.y * 0.05 + G.slxV * 0.5 + Math.sin(G.t * 0.7 + p.p) * 0.02) * dt; p.vy += (p.x * 0.05 + G.sloshV * 0.5 + G.flow * 1.6 + Math.cos(G.t * 0.6 + p.p) * 0.02) * dt;
      for (let j = i + 1; j < n; j++) {
        const q = oil[j]; if (q.r <= 0 || p.r <= 0) continue;
        const dx = q.x * r - X, dy = q.y * r - Y, d = Math.hypot(dx, dy) || 1e-6, gap = d - p.r - q.r;
        if (gap < 0.075) { const f = 0.055 * (1 - Math.max(0, gap) / 0.075) * dt / d; p.vx += dx * f * q.r * 8; p.vy += dy * f * q.r * 8; q.vx -= dx * f * p.r * 8; q.vy -= dy * f * p.r * 8; }
        if (gap < -0.35 * Math.min(p.r, q.r) && Math.hypot(p.r, q.r) < 0.19) {       // くっつく：面積を足す
          const a1 = p.r * p.r, a2 = q.r * q.r, s = a1 + a2; p.x = (p.x * a1 + q.x * a2) / s; p.y = (p.y * a1 + q.y * a2) / s; p.vx = (p.vx * a1 + q.vx * a2) / s; p.vy = (p.vy * a1 + q.vy * a2) / s; p.r = Math.sqrt(s); p.w = 0.32; p.wa = Math.atan2(dy, dx); q.r = 0; G.merged = (G.merged || 0) + 1;
        }
      }
    }
    oil = oil.filter(p => p.r > 0);
    for (const p of oil) { const dm = Math.exp(-dt * 1.3); p.vx *= dm; p.vy *= dm; p.x += p.vx * dt / Math.max(0.2, r); p.y += p.vy * dt / Math.max(0.2, r); p.w *= Math.exp(-dt * 1.7); const d = Math.hypot(p.x, p.y), m = Math.max(0.05, 1 - p.r / Math.max(r, 0.1) * 0.8); if (d > m) { p.x *= m / d; p.y *= m / d; p.vx *= 0.4; p.vy *= 0.4; } }
  }

  // ================= どんぶりの底の絵（すべて自作） =================
  const AI = '#1f4f86', AKA = '#c0392b';
  function ln(c, col, w, pts, close) { c.beginPath(); c.moveTo(pts[0], pts[1]); for (let i = 2; i < pts.length; i += 4) c.quadraticCurveTo(pts[i], pts[i + 1], pts[i + 2], pts[i + 3]); if (close) c.closePath(); c.strokeStyle = col; c.lineWidth = w; c.lineCap = c.lineJoin = 'round'; c.stroke(); }
  const dot = (c, col, x, y, r) => { c.fillStyle = col; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); };
  function word(c, a, b, col) { c.fillStyle = col; c.textAlign = 'center'; c.textBaseline = 'middle'; c.save(); c.scale(0.01, 0.01); c.font = '900 50px ' + SERIF; c.fillText(a, 0, -25); c.fillText(b, 0, 29); c.restore(); }
  const ARTS = [
    { n: 'さかな', d(c) { c.fillStyle = AI; c.beginPath(); c.moveTo(-0.62, 0.02); c.quadraticCurveTo(-0.2, -0.48, 0.3, -0.04); c.quadraticCurveTo(0.44, -0.2, 0.66, -0.34); c.quadraticCurveTo(0.55, 0, 0.66, 0.34); c.quadraticCurveTo(0.44, 0.2, 0.3, 0.06); c.quadraticCurveTo(-0.2, 0.46, -0.62, 0.02); c.fill(); dot(c, '#fff', -0.38, -0.05, 0.065); dot(c, AI, -0.39, -0.05, 0.03); for (const x of [-0.12, 0.04, 0.18]) ln(c, '#eaf2fb', 0.035, [x, -0.15, x + 0.09, 0, x, 0.15]); ln(c, AI, 0.04, [-0.6, 0.62, -0.3, 0.5, 0, 0.62, 0.3, 0.74, 0.6, 0.62]); ln(c, AI, 0.03, [-0.4, -0.62, -0.2, -0.72, 0, -0.62, 0.2, -0.52, 0.4, -0.62]); } },
    { n: 'ねむりねこ', d(c) { c.fillStyle = AI; c.beginPath(); c.moveTo(-0.62, 0.36); c.quadraticCurveTo(-0.72, -0.2, -0.1, -0.24); c.quadraticCurveTo(0.6, -0.3, 0.64, 0.2); c.quadraticCurveTo(0.62, 0.46, 0.2, 0.44); c.quadraticCurveTo(-0.3, 0.46, -0.62, 0.36); c.fill(); c.beginPath(); c.moveTo(-0.66, 0.24); c.quadraticCurveTo(-0.76, -0.02, -0.68, -0.26); c.lineTo(-0.5, -0.1); c.lineTo(-0.32, -0.1); c.lineTo(-0.14, -0.26); c.quadraticCurveTo(-0.06, 0, -0.16, 0.24); c.quadraticCurveTo(-0.4, 0.44, -0.66, 0.24); c.fillStyle = '#f7f3ea'; c.fill(); c.strokeStyle = AI; c.lineWidth = 0.045; c.stroke(); ln(c, AI, 0.04, [-0.58, 0.08, -0.52, 0.14, -0.46, 0.08]); ln(c, AI, 0.04, [-0.34, 0.08, -0.28, 0.14, -0.22, 0.08]); dot(c, AKA, -0.4, 0.17, 0.03); ln(c, AI, 0.1, [0.6, 0.26, 0.5, 0.62, 0.1, 0.54]); ln(c, AI, 0.035, [0.1, -0.52, 0.24, -0.54, 0.12, -0.4, 0.18, -0.38, 0.28, -0.4]); } },
    { n: 'お山と日の出', d(c) { dot(c, AKA, 0.3, -0.26, 0.24); c.fillStyle = AI; c.beginPath(); c.moveTo(-0.78, 0.36); c.quadraticCurveTo(-0.36, 0.14, -0.2, -0.36); c.lineTo(0.06, -0.36); c.quadraticCurveTo(0.24, 0.14, 0.76, 0.36); c.closePath(); c.fill(); c.fillStyle = '#f7f3ea'; c.beginPath(); c.moveTo(-0.23, -0.27); c.lineTo(-0.2, -0.36); c.lineTo(0.06, -0.36); c.lineTo(0.1, -0.26); c.lineTo(0.16, -0.08); c.lineTo(0.04, -0.17); c.lineTo(-0.06, -0.03); c.lineTo(-0.17, -0.17); c.lineTo(-0.31, -0.06); c.closePath(); c.fill(); ln(c, AI, 0.04, [-0.6, 0.54, -0.3, 0.44, 0, 0.54, 0.3, 0.64, 0.6, 0.54]); } },
    { n: 'うめの花', d(c) { for (let i = 0; i < 5; i++) { const a = -PI / 2 + i * TAU / 5; dot(c, AKA, Math.cos(a) * 0.34, Math.sin(a) * 0.34, 0.255); } for (let i = 0; i < 5; i++) { const a = -PI / 2 + i * TAU / 5; ln(c, '#fbe4c0', 0.03, [0, 0, Math.cos(a) * 0.14, Math.sin(a) * 0.14, Math.cos(a) * 0.3, Math.sin(a) * 0.3]); dot(c, '#fbe4c0', Math.cos(a) * 0.32, Math.sin(a) * 0.32, 0.035); } dot(c, '#f4c95d', 0, 0, 0.1); ln(c, AI, 0.05, [-0.78, 0.5, -0.5, 0.7, 0.1, 0.72]); } },
    { n: 'かめ', d(c) { c.fillStyle = AI; for (const [x, y] of [[-0.42, 0.3], [0.4, 0.3], [-0.4, -0.34], [0.38, -0.34]]) dot(c, AI, x, y, 0.15); c.beginPath(); c.ellipse(-0.66, -0.02, 0.17, 0.13, 0, 0, TAU); c.fill(); dot(c, '#fff', -0.72, -0.05, 0.03); c.beginPath(); c.ellipse(0, 0, 0.54, 0.43, 0, 0, TAU); c.fillStyle = '#2f7a5b'; c.fill(); c.strokeStyle = AI; c.lineWidth = 0.05; c.stroke(); c.beginPath(); for (let i = 0; i < 6; i++) { const a = i * TAU / 6, x = Math.cos(a) * 0.24, y = Math.sin(a) * 0.2; i ? c.lineTo(x, y) : c.moveTo(x, y); } c.closePath(); for (let i = 0; i < 6; i++) { const a = i * TAU / 6; c.moveTo(Math.cos(a) * 0.24, Math.sin(a) * 0.2); c.lineTo(Math.cos(a) * 0.52, Math.sin(a) * 0.41); } c.strokeStyle = '#f2ead6'; c.lineWidth = 0.035; c.stroke(); } },
    { n: 'くじら', d(c) { c.fillStyle = AI; c.beginPath(); c.moveTo(-0.66, 0.12); c.quadraticCurveTo(-0.66, -0.34, -0.1, -0.3); c.quadraticCurveTo(0.34, -0.24, 0.46, 0.02); c.quadraticCurveTo(0.56, -0.1, 0.5, -0.32); c.quadraticCurveTo(0.68, -0.26, 0.74, -0.12); c.quadraticCurveTo(0.78, 0.3, 0.2, 0.42); c.quadraticCurveTo(-0.5, 0.5, -0.66, 0.12); c.fill(); c.fillStyle = '#f7f3ea'; c.beginPath(); c.moveTo(-0.65, 0.16); c.quadraticCurveTo(-0.2, 0.26, 0.2, 0.41); c.quadraticCurveTo(-0.5, 0.48, -0.65, 0.16); c.fill(); dot(c, '#fff', -0.4, 0.0, 0.045); ln(c, AI, 0.05, [-0.2, -0.36, -0.2, -0.6, -0.4, -0.6]); ln(c, AI, 0.05, [-0.18, -0.36, -0.16, -0.62, 0.04, -0.58]); } },
    { n: '「ありがとう」', d(c) { word(c, 'あり', 'がとう', AKA); } },
    { n: '「まんぷく」', d(c) { word(c, 'まん', 'ぷく', AI); } },
  ];

  // ================= 絵：下じゅんび =================
  const cv = $('rmCv'), cx = cv.getContext('2d'); let W = 0, Hh = 0, DPR = 1, dprMax = 2, bg = null, S = 100, CX = 0, CY = 0;
  const PHI = 52 * PI / 180, CP = Math.cos(PHI), SP = Math.sin(PHI);
  function mkc(w, h) { const c = document.createElement('canvas'); c.width = Math.max(1, Math.round(w)); c.height = Math.max(1, Math.round(h)); return c; }
  const steamSp = [1, 2, 3].map(s => { const c = mkc(128, 128), g = c.getContext('2d'), r = rng(s * 77); for (let i = 0; i < 26; i++) { const a = r() * TAU, d = r() * 34, x = 64 + Math.cos(a) * d, y = 64 + Math.sin(a) * d, q = 12 + r() * 20, gr = g.createRadialGradient(x, y, 0, x, y, q); gr.addColorStop(0, 'rgba(255,250,240,.16)'); gr.addColorStop(1, 'rgba(255,250,240,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); } return c; });
  function makeBg() {
    bg = mkc(W * DPR, Hh * DPR); const g = bg.getContext('2d'); g.scale(DPR, DPR); const hy = Hh * 0.2, r = rng(5);
    let q = g.createLinearGradient(0, 0, 0, hy); q.addColorStop(0, '#1d100b'); q.addColorStop(1, '#4a2413'); g.fillStyle = q; g.fillRect(0, 0, W, hy + 2);
    for (let i = 0; i < 15; i++) { const x = r() * W, y = r() * hy * 0.9, s = 6 + r() * 20, c = r() < 0.6 ? '255,176,84' : r() < 0.5 ? '232,84,48' : '255,220,160'; q = g.createRadialGradient(x, y, 0, x, y, s); q.addColorStop(0, `rgba(${c},.34)`); q.addColorStop(0.75, `rgba(${c},.2)`); q.addColorStop(1, `rgba(${c},0)`); g.fillStyle = q; g.fillRect(x - s, y - s, s * 2, s * 2); }
    // のれん（文字なし）
    g.fillStyle = 'rgba(122,26,18,.75)'; for (let i = 0; i < 6; i++) { const w = W / 6; g.beginPath(); g.moveTo(i * w + 2, 0); g.lineTo(i * w + w - 2, 0); g.lineTo(i * w + w - 3, hy * 0.42); g.quadraticCurveTo(i * w + w / 2, hy * 0.5, i * w + 3, hy * 0.42); g.closePath(); g.fill(); }
    // カウンターの木
    q = g.createLinearGradient(0, hy, 0, Hh); q.addColorStop(0, '#6d3a1a'); q.addColorStop(0.16, '#a9652f'); q.addColorStop(0.6, '#b9763a'); q.addColorStop(1, '#8a4e23'); g.fillStyle = q; g.fillRect(0, hy, W, Hh - hy);
    const pv = [W * 0.45, hy - Hh * 1.1];
    for (let i = -7; i < 14; i++) { const x = W / 2 + (i - 3) * W * 0.24; g.strokeStyle = 'rgba(50,22,8,.5)'; g.lineWidth = 1.4; const k = (hy - pv[1]) / (Hh - pv[1]); g.beginPath(); g.moveTo(pv[0] + (x - pv[0]) * k, hy); g.lineTo(x, Hh); g.stroke(); }
    for (let i = 0; i < 150; i++) { const x = (r() * 1.6 - 0.3) * W, t0 = r(), t1 = Math.min(1, t0 + 0.12 + r() * 0.4), k = t => (hy + (Hh - hy) * t - pv[1]) / (Hh - pv[1]); g.strokeStyle = r() < 0.6 ? `rgba(66,30,10,${0.06 + r() * 0.12})` : `rgba(255,214,150,${0.04 + r() * 0.08})`; g.lineWidth = 0.6 + r() * 1.4; g.beginPath(); g.moveTo(pv[0] + (x - pv[0]) * k(t0), hy + (Hh - hy) * t0); g.quadraticCurveTo(pv[0] + (x + 5 * (r() - 0.5) - pv[0]) * k((t0 + t1) / 2) + 3, hy + (Hh - hy) * (t0 + t1) / 2, pv[0] + (x - pv[0]) * k(t1), hy + (Hh - hy) * t1); g.stroke(); }
    q = g.createLinearGradient(0, hy - 4, 0, hy + 9); q.addColorStop(0, 'rgba(255,210,140,.0)'); q.addColorStop(0.5, 'rgba(255,214,150,.55)'); q.addColorStop(1, 'rgba(255,210,140,0)'); g.fillStyle = q; g.fillRect(0, hy - 4, W, 13);
    // 灯りの当たり（左上から）
    q = g.createRadialGradient(W * 0.3, Hh * 0.34, 10, W * 0.42, Hh * 0.5, Math.max(W, Hh) * 0.75); q.addColorStop(0, 'rgba(255,226,170,.34)'); q.addColorStop(0.5, 'rgba(255,200,130,.06)'); q.addColorStop(1, 'rgba(20,6,0,.5)'); g.fillStyle = q; g.fillRect(0, 0, W, Hh);
    // 水のコップ
    const gx = W * 0.915, gy = hy + Hh * 0.06, gr = Math.min(W, Hh) * 0.052; g.save(); g.fillStyle = 'rgba(30,10,0,.35)'; g.beginPath(); g.ellipse(gx + gr * 0.9, gy + gr * 1.5, gr * 1.5, gr * 0.5, 0.1, 0, TAU); g.fill();
    q = g.createLinearGradient(gx - gr, 0, gx + gr, 0); q.addColorStop(0, 'rgba(255,255,255,.5)'); q.addColorStop(0.3, 'rgba(210,235,245,.22)'); q.addColorStop(1, 'rgba(255,255,255,.36)'); g.fillStyle = q; g.beginPath(); g.moveTo(gx - gr, gy - gr * 1.5); g.lineTo(gx + gr, gy - gr * 1.5); g.lineTo(gx + gr * 0.78, gy + gr * 1.4); g.quadraticCurveTo(gx, gy + gr * 1.75, gx - gr * 0.78, gy + gr * 1.4); g.fill(); g.fillStyle = 'rgba(190,225,240,.5)'; g.beginPath(); g.ellipse(gx, gy - gr * 0.7, gr * 0.93, gr * 0.36, 0, 0, TAU); g.fill(); g.strokeStyle = 'rgba(255,255,255,.75)'; g.lineWidth = 1.4; g.beginPath(); g.ellipse(gx, gy - gr * 1.5, gr, gr * 0.4, 0, 0, TAU); g.stroke(); g.restore();
  }
  function size() {
    const r = cv.getBoundingClientRect(); W = r.width || 340; Hh = r.height || 370; DPR = Math.min(dprMax, window.devicePixelRatio || 1);
    cv.width = Math.round(W * DPR); cv.height = Math.round(Hh * DPR); S = Math.min(W * 0.43, Hh * 0.395); CX = W / 2; CY = Hh * 0.505; makeBg(); baseKey = baseTry = '';
    for (const o of [bodyC, grC]) if (o) o.fit();
  }

  // ================= 絵：具とめん（水面の平面にかく。1＝どんぶりの半径） =================
  function chashu(c, r, sd) {
    const q = rng(sd), P = []; for (let i = 0; i < 14; i++) { const a = i * TAU / 14; P.push([Math.cos(a) * r * (1 + (q() - 0.5) * 0.1), Math.sin(a) * r * (0.94 + (q() - 0.5) * 0.1)]); }
    const path = k => { c.beginPath(); for (let i = 0; i <= 14; i++) { const a = P[i % 14], b = P[(i + 1) % 14], mx = (a[0] + b[0]) / 2 * k, my = (a[1] + b[1]) / 2 * k; i ? c.quadraticCurveTo(a[0] * k, a[1] * k, mx, my) : c.moveTo(mx, my); } };
    for (let i = 5; i > 0; i--) { c.save(); c.translate(0, i * 0.011); path(1); c.fillStyle = i > 3 ? '#4a2312' : '#6e3a20'; c.fill(); c.restore(); }
    path(1); c.fillStyle = '#6b3218'; c.fill(); path(0.95); c.fillStyle = '#e9c9a0'; c.fill(); path(0.86);
    let g = c.createRadialGradient(-r * 0.3, -r * 0.35, r * 0.05, 0, 0, r); g.addColorStop(0, '#dd9f7c'); g.addColorStop(0.6, '#c57f5c'); g.addColorStop(1, '#a6603f'); c.fillStyle = g; c.fill();
    c.save(); path(0.86); c.clip(); c.lineCap = 'round'; c.strokeStyle = 'rgba(250,226,192,.92)'; c.lineWidth = r * 0.12; c.beginPath(); for (let a = 0; a < 9.2; a += 0.25) { const d = r * (0.1 + a * 0.078), x = Math.cos(a + sd) * d, y = Math.sin(a + sd) * d; a ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke();
    c.strokeStyle = 'rgba(120,58,34,.35)'; c.lineWidth = r * 0.02; for (let i = 0; i < 26; i++) { const a = q() * TAU, d = r * q() * 0.85, x = Math.cos(a) * d, y = Math.sin(a) * d; c.beginPath(); c.moveTo(x, y); c.lineTo(x + (q() - 0.5) * r * 0.3, y + (q() - 0.5) * r * 0.2); c.stroke(); }
    c.fillStyle = 'rgba(88,38,16,.32)'; for (let i = -1; i < 2; i++) { c.save(); c.rotate(-0.5); c.fillRect(-r, i * r * 0.5 - r * 0.05, r * 2, r * 0.1); c.restore(); } c.restore();
    c.fillStyle = 'rgba(255,246,226,.42)'; c.beginPath(); c.ellipse(-r * 0.4, -r * 0.5, r * 0.32, r * 0.12, -0.6, 0, TAU); c.fill();
  }
  function egg(c, r) {
    for (let i = 7; i > 0; i--) { c.fillStyle = i > 4 ? '#8a5a30' : '#c99a62'; c.beginPath(); c.ellipse(0, i * 0.012, r * 1.18, r * 0.88, 0, 0, TAU); c.fill(); }
    c.fillStyle = '#d8a869'; c.beginPath(); c.ellipse(0, 0, r * 1.18, r * 0.88, 0, 0, TAU); c.fill(); let g = c.createRadialGradient(-r * 0.3, -r * 0.3, 0, 0, 0, r * 1.1); g.addColorStop(0, '#fffdf6'); g.addColorStop(1, '#f1e2c4'); c.fillStyle = g; c.beginPath(); c.ellipse(0, 0, r * 1.1, r * 0.8, 0, 0, TAU); c.fill();
    c.fillStyle = 'rgba(190,120,40,.4)'; c.beginPath(); c.ellipse(-r * 0.04, r * 0.02, r * 0.68, r * 0.56, 0, 0, TAU); c.fill(); g = c.createRadialGradient(-r * 0.25, -r * 0.2, 0, 0, 0, r * 0.7); g.addColorStop(0, '#ffc24a'); g.addColorStop(0.6, '#f58a1b'); g.addColorStop(1, '#dd6a0c'); c.fillStyle = g; c.beginPath(); c.ellipse(-r * 0.04, 0, r * 0.62, r * 0.5, 0, 0, TAU); c.fill();
    c.fillStyle = 'rgba(255,255,255,.85)'; c.beginPath(); c.ellipse(-r * 0.28, -r * 0.2, r * 0.15, r * 0.07, -0.5, 0, TAU); c.fill();
  }
  function naruto(c, r) {
    const P = k => { c.beginPath(); for (let i = 0; i <= 60; i++) { const a = i * TAU / 60, d = r * k * (1 + 0.055 * Math.cos(a * 12)); i ? c.lineTo(Math.cos(a) * d, Math.sin(a) * d) : c.moveTo(d, 0); } };
    for (let i = 4; i > 0; i--) { c.save(); c.translate(0, i * 0.01); P(1); c.fillStyle = '#c9b79c'; c.fill(); c.restore(); }
    P(1); c.fillStyle = '#fffaf0'; c.fill(); c.strokeStyle = '#e8637f'; c.lineWidth = r * 0.15; c.lineCap = 'round'; c.beginPath(); for (let a = 0; a < 9.6; a += 0.2) { const d = r * (0.05 + a * 0.066); a ? c.lineTo(Math.cos(a) * d, Math.sin(a) * d) : c.moveTo(d, 0); } c.stroke(); c.fillStyle = 'rgba(255,255,255,.5)'; c.beginPath(); c.ellipse(-r * 0.4, -r * 0.5, r * 0.22, r * 0.08, -0.6, 0, TAU); c.fill();
  }
  function menma(c, n) { const q = rng(9); for (let i = 0; i < n; i++) { c.save(); c.translate((i - n / 2) * 0.062, (q() - 0.5) * 0.05); c.rotate((q() - 0.5) * 0.3 + 0.12); c.fillStyle = '#6f4417'; rr(c, -0.026, -0.17, 0.056, 0.37, 0.015); c.fill(); const g = c.createLinearGradient(-0.026, 0, 0.026, 0); g.addColorStop(0, '#dca45a'); g.addColorStop(1, '#b0762f'); c.fillStyle = g; rr(c, -0.027, -0.185, 0.054, 0.35, 0.013); c.fill(); c.strokeStyle = 'rgba(105,62,20,.45)'; c.lineWidth = 0.006; for (const x of [-0.01, 0.008]) { c.beginPath(); c.moveTo(x, -0.16); c.lineTo(x, 0.14); c.stroke(); } c.restore(); } }
  function rr(c, x, y, w, h, r) { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
  function negi(c, r, d) { c.strokeStyle = 'rgba(40,40,10,.35)'; c.lineWidth = r * 0.5; c.beginPath(); c.arc(0.004, 0.012, r, 0, TAU); c.stroke(); c.strokeStyle = d ? '#4f8f3a' : '#8dc063'; c.lineWidth = r * 0.52; c.beginPath(); c.arc(0, 0, r, 0, TAU); c.stroke(); c.strokeStyle = 'rgba(240,255,215,.75)'; c.lineWidth = r * 0.16; c.beginPath(); c.arc(0, 0, r * 1.05, 3.3, 5); c.stroke(); }
  // 具：x,y は水面の平面での場所、b＝何口めで食べるか
  const TOPS = {
    base: [['ch', -0.32, -0.3, 2, 0.29], ['ch', -0.05, -0.43, 4, 0.27], ['egg', 0.42, -0.2, 3, 0.2], ['men', -0.47, 0.17, 4, 5], ['nar', 0.42, 0.24, 1, 0.13]],
    miso: [['ch', -0.32, -0.32, 2, 0.28], ['moy', 0.02, -0.12, 3, 0], ['egg', 0.45, -0.24, 4, 0.19], ['corn', 0.32, 0.27, 1, 0], ['men', -0.5, 0.15, 4, 4]],
    shio: [['ch', -0.3, -0.32, 2, 0.29], ['egg', 0.4, -0.22, 3, 0.2], ['wak', -0.42, 0.2, 4, 0], ['yuz', 0.14, 0.12, 1, 0], ['men', 0.46, 0.2, 4, 4]],
    ton: [['ch', -0.32, -0.3, 2, 0.29], ['ch', 0, -0.44, 3, 0.26], ['kik', 0.42, -0.14, 4, 0], ['ben', 0.4, 0.27, 1, 0]],
    tsuke: [['ch', -0.24, -0.14, 3, 0.2], ['men', 0.28, -0.12, 4, 3], ['nar', 0.1, 0.27, 2, 0.12]]
  };
  const nq = rng(41), NEGI = Array.from({ length: 34 }, () => { const a = nq() * TAU, d = Math.sqrt(nq()) * 0.34; return [Math.cos(a) * d - 0.02, Math.sin(a) * d * 0.8 + 0.2, 0.017 + nq() * 0.017, nq() < 0.5, nq()]; });
  function drawTop(c, t) {
    const [k, , , , r] = t, q = rng(t[1] * 1000 + 7 | 0);
    if (k === 'ch') chashu(c, r, Math.abs(t[1] * 91 + 11) | 0); else if (k === 'egg') { c.rotate(-0.35); egg(c, r); } else if (k === 'nar') naruto(c, r); else if (k === 'men') { c.rotate(0.5); menma(c, r); }
    else if (k === 'corn') for (let i = 0; i < 26; i++) { const a = q() * TAU, d = Math.sqrt(q()) * 0.2, x = Math.cos(a) * d, y = Math.sin(a) * d; dot(c, '#a86f0a', x, y + 0.014, 0.026); dot(c, '#f7c52c', x, y, 0.025); dot(c, '#fff0a8', x - 0.008, y - 0.009, 0.008); }
    else if (k === 'moy') for (let i = 0; i < 26; i++) { const x = (q() - 0.5) * 0.5, y = (q() - 0.5) * 0.36, a = q() * 6; const s = (col, w, o) => { c.strokeStyle = col; c.lineWidth = w; c.lineCap = 'round'; c.beginPath(); c.moveTo(x, y + o); c.quadraticCurveTo(x + Math.cos(a) * 0.09, y + Math.sin(a) * 0.09 + o, x + Math.cos(a + 0.7) * 0.18, y + Math.sin(a + 0.7) * 0.14 + o); c.stroke(); }; s('rgba(110,80,40,.6)', 0.03, 0.012); s('#f6f0dc', 0.025, 0); dot(c, '#e7d37c', x, y, 0.018); }
    else if (k === 'wak') for (let i = 0; i < 9; i++) { const x = (q() - 0.5) * 0.24, y = (q() - 0.5) * 0.24; c.fillStyle = i % 2 ? '#1f5a37' : '#2f7a4a'; c.beginPath(); c.ellipse(x, y, 0.1, 0.045, q() * 3, 0, TAU); c.fill(); c.strokeStyle = 'rgba(180,230,190,.45)'; c.lineWidth = 0.008; c.beginPath(); c.arc(x, y, 0.06, 3.6, 4.8); c.stroke(); }
    else if (k === 'yuz') for (let i = 0; i < 7; i++) { c.strokeStyle = i % 2 ? '#f0b91c' : '#ffd84d'; c.lineWidth = 0.022; c.lineCap = 'round'; const x = (q() - 0.5) * 0.14, y = (q() - 0.5) * 0.1; c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + 0.05, y - 0.05, x + 0.1, y - 0.01); c.stroke(); }
    else if (k === 'kik') for (let i = 0; i < 26; i++) { c.strokeStyle = i % 3 ? '#3a231b' : '#5b3a2c'; c.lineWidth = 0.022; c.lineCap = 'round'; const x = (q() - 0.5) * 0.28, y = (q() - 0.5) * 0.3, a = q() * 6; c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + Math.cos(a) * 0.06, y + Math.sin(a) * 0.06, x + Math.cos(a + 0.6) * 0.13, y + Math.sin(a + 0.6) * 0.13); c.stroke(); }
    else if (k === 'ben') for (let i = 0; i < 24; i++) { c.strokeStyle = ['#d3203a', '#ee4a57', '#b0142c'][i % 3]; c.lineWidth = 0.02; c.lineCap = 'round'; const x = (q() - 0.5) * 0.17, y = (q() - 0.5) * 0.17, a = q() * 6; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(a) * 0.08, y + Math.sin(a) * 0.08); c.stroke(); }
  }
  // めん：折りたたんだ束
  const nr = rng(23), MEN = []; for (let b = 0; b < 5; b++) { const a0 = b * 1.31 + 0.3, ox = Math.cos(b * 2.4) * 0.2, oy = Math.sin(b * 2.4) * 0.2; for (let i = 0; i < 9; i++) MEN.push({ b, a: a0, o: (i - 4) * 0.055, ox, oy, k: 0.55 + nr() * 0.2, p: nr() * 6, c: nr(), l: 0.86 + nr() * 0.2 }); }
  // めんは1枚の絵にためて、1秒に20回ほどだけ描き直す（動きを軽くするため）
  const menCv = document.createElement('canvas'); let menKey = '', menN = 0;
  function menImg(c, rad, left, sway) {
    const px = Math.min(900, Math.max(64, Math.round(S * G.zoom * DPR * 2))), key = px + '|' + Math.round(rad * 60) + '|' + Math.round(left * 40);
    if (key !== menKey || G.t - menN > 0.05 || G.t < menN) { menKey = key; menN = G.t; if (menCv.width !== px) menCv.width = menCv.height = px; const m = menCv.getContext('2d'); m.setTransform(1, 0, 0, 1, 0, 0); m.clearRect(0, 0, px, px); m.setTransform(px / 2, 0, 0, px / 2, px / 2, px / 2); drawMen(m, rad, left, sway); }
    c.drawImage(menCv, -1, -1, 2, 2);
  }
  function drawMen(c, rad, left, sway) {
    const n = Math.round(MEN.length * left); c.lineCap = 'round'; c.lineJoin = 'round';
    for (let i = 0; i < n; i++) {
      const m = MEN[i], ca = Math.cos(m.a), sa = Math.sin(m.a), pts = [];
      for (let j = 0; j <= 7; j++) { const u = j / 7 * 2 - 1, w = Math.sin(u * 4.6 + m.p * 0.12) * 0.13 + Math.sin(G.t * 1.5 + m.p + u * 3) * 0.008 * (1 + sway * 9); let x = u * m.l, y = m.o + w + u * u * 0.18 * (m.b % 2 ? 1 : -1); let X = x * ca - y * sa + m.ox * (1 - u * u), Y = x * sa + y * ca + m.oy * (1 - u * u); const d = Math.hypot(X, Y), tw = 1.25 * d * d * d * (m.b % 2 ? 1 : -1), c2 = Math.cos(tw), s2 = Math.sin(tw), sq = d > 0.7 ? (0.7 + 0.24 * (1 - Math.exp(-(d - 0.7) / 0.24))) / d : 1; [X, Y] = [(X * c2 - Y * s2) * sq, (X * s2 + Y * c2) * sq]; pts.push(X * rad, Y * rad); }
      const pth = (oy) => { c.beginPath(); c.moveTo(pts[0], pts[1] + oy); for (let j = 1; j < 7; j++) c.quadraticCurveTo(pts[j * 2], pts[j * 2 + 1] + oy, (pts[j * 2] + pts[j * 2 + 2]) / 2, (pts[j * 2 + 1] + pts[j * 2 + 3]) / 2 + oy); c.lineTo(pts[14], pts[15] + oy); };
      pth(0.012); c.strokeStyle = 'rgba(92,48,10,.75)'; c.lineWidth = 0.05; c.stroke(); pth(0); c.strokeStyle = m.c < 0.33 ? '#e9bd5c' : m.c < 0.66 ? '#f2cc74' : '#dfae4c'; c.lineWidth = 0.041; c.stroke(); pth(-0.009); c.strokeStyle = 'rgba(255,246,206,.6)'; c.lineWidth = 0.011; c.stroke();
    }
  }

  // ================= 絵：どんぶり =================
  const steam = Array.from({ length: RM ? 7 : 17 }, (_, i) => ({ t: i / 17, x: Math.random() * 2 - 1, s: Math.random(), k: i % 3, p: Math.random() * 6 }));
  const lvl = () => depth(G.v);
  const baseCv = document.createElement('canvas'); let baseKey = '', baseTry = '';
  function drawScene() {
    const c = cx, th = G.th, d = lvl(), f = G.v / V0, r = Math.sqrt(Math.max(0, R * R - d * d)), q = kd(), s = S * G.zoom, An = Math.cos(th + PHI), Qn = Math.sin(th + PHI);
    c.setTransform(DPR, 0, 0, DPR, 0, 0);
    const lift = Math.sin(Math.min(th, 1.2)) * S * 0.1, X = CX, Y = CY + ((E * CP + SP) - (E * An + Qn)) * S * 0.9 - (G.zoom - 1) * S * 0.75;
    // うごかないどんぶりは1枚の絵にためておき、かたむいた時だけ描き直す
    const base = c => {
    c.setTransform(DPR, 0, 0, DPR, 0, 0); c.drawImage(bg, 0, 0, W, Hh);
    // カウンターに落ちるかげ
    c.save(); c.translate(CX + S * 0.13, CY + S * 0.86); c.scale(1, 0.42); let g = c.createRadialGradient(0, 0, S * 0.25, 0, 0, S * 1.12); const sa = 0.62 - Math.min(0.32, lift / S * 3); g.addColorStop(0, `rgba(26,8,0,${sa})`); g.addColorStop(0.55, `rgba(26,8,0,${sa * 0.62})`); g.addColorStop(1, 'rgba(26,8,0,0)'); c.fillStyle = g; c.beginPath(); c.arc(0, 0, S * 1.12, 0, TAU); c.fill(); c.restore();
    c.save(); c.translate(X, Y); c.scale(s, s);
    const el = (t, rad, qq) => { c.beginPath(); c.ellipse(0, t * An, Math.max(0, rad), Math.max(0, rad * (qq || Qn)), 0, 0, TAU); };
    // 高台と外がわ
    const Ro = R + 0.055; for (let i = 0; i < 6; i++) { el(R + 0.1 - i * 0.012, 0.47); c.fillStyle = i ? '#7d1a12' : '#3a0a06'; c.fill(); }
    const eo = E - 0.012, ro = Math.sqrt(Ro * Ro - eo * eo);
    const side = c.createLinearGradient(-1.06, 0, 1.06, 0); side.addColorStop(0, '#8e1c12'); side.addColorStop(0.24, '#e2523b'); side.addColorStop(0.42, '#c22f1e'); side.addColorStop(0.78, '#8a1a10'); side.addColorStop(1, '#4c0b06');
    const NS = th > 0.01 ? 17 : 26; for (let i = 0; i <= NS; i++) { const t = lerp(R + 0.03, eo, i / NS), rad = Math.sqrt(Math.max(0, Ro * Ro - t * t)); el(t, rad); c.fillStyle = side; c.fill(); const dk = 0.6 * Math.pow(1 - i / NS, 1.4); if (dk > 0.01) { c.fillStyle = `rgba(30,4,0,${dk * 0.32})`; c.fill(); } }
    // 外がわの帯もよう（手前だけ見える）
    if (An > 0.05) { c.lineWidth = 0.02; for (const t of [E + 0.1, E + 0.14]) { const rad = Math.sqrt(Ro * Ro - t * t) * 1.002; c.beginPath(); c.ellipse(0, t * An, rad, rad * Qn, 0, 0.12, PI - 0.12); c.strokeStyle = 'rgba(248,214,140,.75)'; c.stroke(); } }
    // ふち
    el(eo, ro); g = c.createLinearGradient(-1, -0.8, 1, 0.8); g.addColorStop(0, '#fff6df'); g.addColorStop(0.5, '#e6cf9e'); g.addColorStop(1, '#a8804a'); c.fillStyle = g; c.fill(); el(E - 0.005, 1.018); c.fillStyle = '#c5a467'; c.fill();
    // 内がわ
    c.save(); el(E, A); c.clip();
    c.save(); c.translate(0, E * An); c.scale(1, Qn); g = c.createRadialGradient(0, (R - E) * An / Qn, 0.05, 0, 0, 1.02); g.addColorStop(0, '#fdf8ec'); g.addColorStop(0.55, '#f6ecd6'); g.addColorStop(1, '#e2cfa8'); c.fillStyle = g; c.fillRect(-1.1, -1.1, 2.2, 2.2); c.restore();
    g = c.createLinearGradient(-0.7, -0.7, 0.75, 0.8); g.addColorStop(0, 'rgba(70,30,0,.34)'); g.addColorStop(0.42, 'rgba(70,30,0,.04)'); g.addColorStop(0.75, 'rgba(255,255,255,.22)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(-1.3, -1.3, 2.6, 2.6);
    // 内がわの角うずもよう（自作）
    const wp = (al, t) => { const rad = Math.sqrt(Math.max(0, R * R - t * t)); return [Math.cos(al) * rad, t * An + Math.sin(al) * rad * Qn]; };
    c.strokeStyle = '#b8382a'; c.lineWidth = 0.013; c.lineJoin = 'miter'; for (const t of [E + 0.035, E + 0.155]) { const rad = Math.sqrt(R * R - t * t); el(t, rad); c.stroke(); }
    c.beginPath(); const NM = 30, sp = [[0.08, 0.86], [0.08, 0.14], [0.84, 0.14], [0.84, 0.76], [0.32, 0.76], [0.32, 0.42], [0.58, 0.42]]; for (let i = 0; i < NM; i++) for (let j = 0; j < sp.length; j++) { const p = wp((i + sp[j][0]) * TAU / NM, E + 0.045 + sp[j][1] * 0.1); j ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]); } c.stroke();
    // スープの あと（はじめの水面の線）
    if (f < 0.985) { el(D0, Math.sqrt(R * R - D0 * D0)); c.strokeStyle = `rgba(${q.rgb},.5)`; c.lineWidth = 0.014; c.stroke(); el(D0 + 0.012, Math.sqrt(R * R - D0 * D0) - 0.008); c.strokeStyle = 'rgba(255,190,70,.3)'; c.lineWidth = 0.008; c.stroke(); }
    // 底の絵
    { const t = R - 0.06; c.save(); c.translate(0, t * An); c.scale(0.45, 0.45 * Qn); c.strokeStyle = '#b8382a'; c.lineWidth = 0.035; c.beginPath(); c.arc(0, 0, 1.02, 0, TAU); c.stroke(); if (G.reveal > 0) { const p = 1 + Math.sin(Math.min(1, G.reveal) * PI) * 0.16; c.scale(p, p); } ARTS[G.art].d(c); c.restore(); }
    c.restore(); c.restore();
    };
    const bk = [th.toFixed(4), G.zoom.toFixed(3), W, Hh, DPR, q.id, f < 0.985, G.art, G.reveal > 0 ? Math.min(1, G.reveal).toFixed(2) : 0].join(); if (bk === baseKey && baseCv.ok) c.drawImage(baseCv, 0, 0, W, Hh); else if (bk === baseTry) { baseCv.width = cv.width; baseCv.height = cv.height; base(baseCv.getContext('2d')); baseCv.ok = true; baseKey = bk; c.drawImage(baseCv, 0, 0, W, Hh); } else { baseTry = bk; base(c); }
    let g; c.save(); c.translate(X, Y); c.scale(s, s);
    const el = (t, rad, qq) => { c.beginPath(); c.ellipse(0, t * An, Math.max(0, rad), Math.max(0, rad * (qq || Qn)), 0, 0, TAU); };
    c.save(); el(E, A); c.clip();
    // --- 水面の平面 ---
    const slide = Math.sin(th) * 0.16, left = 1 - eat(), tsu = q.id === 'tsuke';
    const hm = (R - D0 + 0.02) * Math.pow(left, 0.34), dm = R - hm;       // めんの山の高さ
    const plane = (dep, fn, k) => { c.save(); c.translate(G.slx * 0.06 * (k || 0), dep * CP + (slide + G.slosh * 0.05) * SP * (k || 0)); c.scale(1, SP); fn(); c.restore(); };
    const soup = () => { if (r < 0.02) return; plane(d, () => {
      const g2 = c.createRadialGradient(0, 0, 0, 0, 0, r + 0.02); for (let i = 0; i <= 7; i++) { const u = i / 7, rho = u * r, dep = Math.sqrt(R * R - rho * rho) - d; g2.addColorStop(u, `rgba(${q.rgb},${(1 - Math.exp(-q.k * dep / 0.5)) * 0.985})`); }
      c.beginPath(); const am = 0.004 + Math.min(0.02, G.flow * 0.1 + Math.abs(G.sloshV) * 0.01); for (let i = 0; i <= 60; i++) { const a = i * TAU / 60, rr2 = (r + 0.012) * (1 + am * Math.sin(a * 5 + G.t * 6) + am * Math.sin(a * 3 - G.t * 4.3)); i ? c.lineTo(Math.cos(a) * rr2, Math.sin(a) * rr2) : c.moveTo(Math.cos(a) * rr2, Math.sin(a) * rr2); } c.fillStyle = g2; c.fill(); c.strokeStyle = `rgba(${q.edge},.55)`; c.lineWidth = 0.012; c.stroke();
      // 灯りのうつりこみ
      c.save(); c.clip(); const hx = -0.36 * r + G.slx * 0.12, hy = -0.42 * r + G.slosh * 0.12; let g3 = c.createRadialGradient(hx, hy, 0, hx, hy, r * 0.75); g3.addColorStop(0, 'rgba(255,240,205,.42)'); g3.addColorStop(0.4, 'rgba(255,224,170,.13)'); g3.addColorStop(1, 'rgba(255,220,160,0)'); c.fillStyle = g3; c.fillRect(-1, -1, 2, 2); g3 = c.createRadialGradient(r * 0.1, -r * 0.1, r * 0.55, 0, 0, r * 1.02); g3.addColorStop(0, 'rgba(30,8,0,0)'); g3.addColorStop(1, 'rgba(30,8,0,.34)'); c.fillStyle = g3; c.fillRect(-1, -1, 2, 2);
      // 油の輪
      for (const p of oil) { const x = p.x * r, y = p.y * r, w = 1 + p.w * Math.sin(G.t * 11 + p.p) * 0.6 + p.w * 0.5; c.save(); c.translate(x, y); if (p.w > 0.01) { c.rotate(p.wa || 0); c.scale(w, 1 / w); c.rotate(-(p.wa || 0)); } const g4 = c.createRadialGradient(-p.r * 0.3, -p.r * 0.35, p.r * 0.1, 0, 0, p.r); g4.addColorStop(0, `rgba(${q.oilc},.5)`); g4.addColorStop(0.72, `rgba(${q.oilc},.24)`); g4.addColorStop(1, `rgba(${q.oilc},.66)`); c.fillStyle = g4; c.beginPath(); c.arc(0, 0, p.r, 0, TAU); c.fill(); c.strokeStyle = 'rgba(255,250,215,.9)'; c.lineWidth = Math.min(0.011, p.r * 0.2); c.beginPath(); c.arc(0, 0, p.r * 0.86, 3.35, 4.75); c.stroke(); c.strokeStyle = 'rgba(70,24,0,.3)'; c.beginPath(); c.arc(0, 0, p.r, 0.1, 1.9); c.stroke(); c.restore(); }
      if (G.flow > 0.002) { c.strokeStyle = 'rgba(255,244,215,.5)'; c.lineWidth = 0.011; for (let i = 0; i < 3; i++) { const u = (G.t * 1.1 + i / 3) % 1; c.globalAlpha = (1 - u) * 0.8; c.beginPath(); c.arc(0, r, 0.06 + u * 0.5, PI * 1.08, PI * 1.92); c.stroke(); } c.globalAlpha = 1; }
      c.restore();
    }); };
    const menR = Math.sqrt(Math.max(0, R * R - Math.max(dm, E + 0.1) ** 2)) * 0.97;
    const men = () => { if (left <= 0.01 || tsu) return; plane(Math.max(dm, E + 0.1), () => { c.save(); if (dm < d) { c.fillStyle = 'rgba(90,40,0,.17)'; c.beginPath(); c.ellipse(0.02, 0.05, menR * 0.93, menR * 0.9, 0, 0, TAU); c.fill(); } menImg(c, menR, 0.25 + left * 0.75, clamp(Math.abs(G.sloshV) + G.flow * 4, 0, 1)); c.restore(); }, 1); };
    men(); soup();
    // 水面から出ている めんの山のてっぺん
    if (left > 0.05 && !tsu) { const out = clamp((d - dm) / 0.1, 0, 1); plane(Math.min(d, Math.max(dm, E + 0.1)) - 0.012, () => { c.save(); const rr3 = lerp(0.5, 1, out) * menR * (0.6 + 0.4 * left); c.beginPath(); for (let i = 0; i <= 40; i++) { const a = i * TAU / 40, w = rr3 * (0.9 + 0.1 * Math.sin(a * 5 + 1) + 0.05 * Math.sin(a * 9)); i ? c.lineTo(Math.cos(a) * w, Math.sin(a) * w) : c.moveTo(Math.cos(a) * w, Math.sin(a) * w); } c.clip(); if (dm < d + 0.03) { menImg(c, menR, 0.25 + left * 0.75, clamp(Math.abs(G.sloshV) + G.flow * 4, 0, 1)); const g5 = c.createRadialGradient(-0.2, -0.2, rr3 * 0.3, 0, 0, rr3); g5.addColorStop(0, 'rgba(255,225,150,.05)'); g5.addColorStop(1, `rgba(${q.rgb},${0.75 * (1 - out)})`); c.fillStyle = g5; c.fillRect(-1, -1, 2, 2); } c.restore(); }, 1); }
    // 具
    const dtop = Math.min(d, left > 0.05 && !tsu ? Math.max(dm, E + 0.1) : 9), rt = Math.sqrt(Math.max(0, R * R - Math.min(dtop, R) ** 2)), kk = clamp(rt / 0.93, 0.1, 1);
    if (rt > 0.1) plane(dtop - 0.02, () => {
      const bob = (p) => Math.sin(G.t * 1.7 + p) * 0.004 + G.slosh * 0.02;
      if (q.nori && G.bites < 1) { /* のり：おくのふちに立てかける */ c.save(); c.scale(1, 1 / SP); const by = -0.6 * kk * SP; c.translate(0.36 * kk, by); c.rotate(0.06); c.fillStyle = 'rgba(20,8,0,.35)'; c.fillRect(-0.18, -0.36, 0.42, 0.5); const gn = c.createLinearGradient(-0.2, -0.4, 0.2, 0.1); gn.addColorStop(0, '#2f4a35'); gn.addColorStop(0.5, '#15261b'); gn.addColorStop(1, '#0c150f'); c.fillStyle = gn; c.fillRect(-0.2, -0.4, 0.4, 0.5); c.strokeStyle = 'rgba(150,190,150,.16)'; c.lineWidth = 0.005; for (let i = 1; i < 9; i++) { c.beginPath(); c.moveTo(-0.2 + i * 0.044, -0.4); c.lineTo(-0.2 + i * 0.044, 0.1); c.stroke(); } c.restore(); }
      for (const t of TOPS[q.tp]) if (G.bites < t[3]) { c.save(); c.translate(t[1] * kk, t[2] * kk + bob(t[1] * 9)); c.fillStyle = q.dk || 'rgba(60,24,0,.2)'; if (/corn|kik|ben|wak|moy/.test(t[0])) c.fillStyle = 'rgba(60,24,0,0)'; c.beginPath(); c.ellipse(0.02, 0.045, (typeof t[4] === 'number' && t[4] < 1 && t[4] ? t[4] : 0.17) * 1.12, (t[4] < 1 && t[4] ? t[4] : 0.17) * 1.02, 0, 0, TAU); c.fill(); drawTop(c, t); c.restore(); }
      const nn = Math.round(NEGI.length * (0.25 + 0.75 * left)); if (d < R - 0.03 || left > 0.05) for (let i = 0; i < nn; i++) { const n = NEGI[i]; if (n[4] > 0.35 + f && left < 0.05) continue; c.save(); c.translate(n[0] * kk * (left > 0.05 ? 1 : 1.9), n[1] * kk * (left > 0.05 ? 1 : 1.5) - (left > 0.05 ? 0 : 0.18 * kk) + bob(i)); negi(c, n[2], n[3]); c.restore(); }
    }, 1);
    c.restore();   // 内がわ clip おわり
    // 手前のふちの光
    c.beginPath(); c.ellipse(0, E * An, 1.03, 1.03 * Qn, 0, 0.25, PI * 0.72); c.strokeStyle = 'rgba(255,252,236,.85)'; c.lineWidth = 0.016; c.stroke(); c.beginPath(); c.ellipse(0, E * An, 1.03, 1.03 * Qn, 0, PI * 1.05, PI * 1.45); c.strokeStyle = 'rgba(255,255,255,.95)'; c.lineWidth = 0.02; c.stroke();
    if (An > 0.1) { c.fillStyle = 'rgba(255,220,200,.26)'; c.beginPath(); c.ellipse(-0.62, E * An + 0.62 * Qn + 0.2 * An, 0.2, 0.05, 0.72, 0, TAU); c.fill(); }
    // 口もとへ流れるスープ
    if (G.flow > 0.002) { const w = clamp(0.16 + G.flow * 1.2, 0.16, 0.5), y = E * An + Qn; c.fillStyle = `rgba(${q.rgb},.92)`; c.beginPath(); c.moveTo(-w, y - 0.035); c.quadraticCurveTo(0, y + 0.02, w, y - 0.035); c.quadraticCurveTo(w * 0.7, y + 0.08, w * 0.2, y + 0.11 + Math.sin(G.t * 20) * 0.01); c.quadraticCurveTo(-w * 0.6, y + 0.1, -w, y - 0.035); c.fill(); c.strokeStyle = 'rgba(255,246,215,.7)'; c.lineWidth = 0.012; c.beginPath(); c.moveTo(-w * 0.6, y + 0.0); c.quadraticCurveTo(-w * 0.2, y + 0.045, w * 0.35, y + 0.02); c.stroke(); }
    c.restore();
    for (const a of G.acts) a.draw && a.draw(c, X, Y, s);
    // 湯気
    c.save(); c.globalCompositeOperation = 'screen'; const wet = clamp(0.25 + f * 0.75, 0, 1) * G.heat; for (const p of steam) { const u = p.t, sz = S * (0.5 + u * 0.95 + p.s * 0.25), x = X + p.x * S * 0.52 + Math.sin(u * 4.2 + p.p + G.t * 0.35) * S * 0.17 * (0.3 + u), y = Y + S * 0.22 - u * S * 1.35; c.globalAlpha = Math.sin(u * PI) * 0.4 * wet; c.drawImage(steamSp[p.k], x - sz / 2, y - sz / 2, sz, sz); } c.restore();
    if (G.reveal > 0 && G.reveal < 1.6 && !RM) { c.save(); c.translate(X, Y + R * An * s); c.globalAlpha = clamp(1.6 - G.reveal, 0, 1); c.strokeStyle = '#ffd97a'; c.lineWidth = 3; c.lineCap = 'round'; for (let i = 0; i < 18; i++) { const a = i * TAU / 18, d1 = S * (0.5 + G.reveal * 0.35), d2 = d1 + S * 0.13 * (i % 2 ? 1 : 0.6); c.beginPath(); c.moveTo(Math.cos(a) * d1, Math.sin(a) * d1 * 0.85); c.lineTo(Math.cos(a) * d2, Math.sin(a) * d2 * 0.85); c.stroke(); } c.restore(); }
    if (!G.touched && G.mode === 'eat' && G.t > 3.2 && !G.acts.length) { const u = (G.t * 0.55) % 1, y = CY + S * 0.1 + ease(u * 1.5) * S * 0.5; c.save(); c.globalAlpha = Math.sin(clamp(u, 0, 1) * PI); c.strokeStyle = 'rgba(255,255,255,.85)'; c.lineWidth = 3; c.setLineDash([2, 7]); c.lineCap = 'round'; c.beginPath(); c.moveTo(CX, CY + S * 0.1); c.lineTo(CX, y); c.stroke(); c.setLineDash([]); c.fillStyle = 'rgba(255,255,255,.35)'; c.beginPath(); c.arc(CX, y, 19, 0, TAU); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.arc(CX, y, 10, 0, TAU); c.fill(); c.restore(); }
  }

  // ---------- 箸で めんを持ち上げる ----------
  const HS = Array.from({ length: 17 }, (_, i) => ({ o: (i - 8) / 8, p: Math.random() * 6, l: 0.86 + Math.random() * 0.3, c: Math.random() }));
  function liftAct(real) {
    const q = kd(), tsu = q.id === 'tsuke', T = real ? 1.7 : 2.7; let fired = false;
    return { t: 0, T, real, step() { if (real && !fired && this.t > 0.5) { fired = true; snd('slurp'); } if (this.t > 0.18 && this.t < 0.3) G.sloshV += 0.05; }, end() { if (real) applyBite(); },
      draw(c, X, Y, s) {
        const u = this.t / T, up = tsu ? ease(u / 0.3) : ease((u - 0.08) / 0.34), dn = ease((u - (real ? 0.62 : 0.72)) / 0.34); let topY, ax, al = 1, len;
        if (tsu) { topY = lerp(Y - s * 1.5, Y - s * 0.42, ease(u / 0.35)); topY = lerp(topY, Y - s * 1.0, ease((u - 0.42) / 0.2)); ax = lerp(X + s * 0.75, X + s * 0.05, ease(u / 0.35)); len = s * 0.62; } else { topY = Y + s * 0.3 - up * s * 1.03; ax = X + s * 0.05; len = Math.max(6, (Y + s * 0.36) - topY); }
        if (real) { ax = lerp(ax, X, dn); topY = lerp(topY, Hh + s * 0.35, dn * dn); al = 1 - ease((u - 0.9) / 0.1); if (!tsu) len = lerp(len, s * 0.85, dn); } else if (dn > 0) { topY = lerp(topY, Y + s * 0.3, dn); len = Math.max(6, (Y + s * 0.36) - topY); al = 1 - ease((u - 0.9) / 0.1); }
        c.save(); c.globalAlpha = al; c.lineCap = 'round'; const w = s * 0.155, vel = Math.cos(u * 14) * (1 - u);
        for (const h of HS) { const x0 = ax + h.o * w, L2 = len * (real && dn > 0 || tsu ? h.l : 1), sw = Math.sin(this.t * 5.2 + h.p) * s * 0.02 + vel * s * 0.02, x1 = x0 + h.o * w * 0.35 + sw, y1 = topY + L2; const path = o => { c.beginPath(); c.moveTo(x0 + o, topY - s * 0.07 * (1 - h.o * h.o)); c.bezierCurveTo(x0 + o + h.o * w * 0.5, topY + L2 * 0.3, x1 + o + sw * 1.6, topY + L2 * 0.66, x1 + o, y1); }; path(1.2); c.strokeStyle = 'rgba(98,52,12,.8)'; c.lineWidth = s * 0.041; c.stroke(); path(0); c.strokeStyle = h.c < 0.5 ? '#f0c768' : '#e4b352'; c.lineWidth = s * 0.034; c.stroke(); path(-s * 0.008); c.strokeStyle = 'rgba(255,250,220,.75)'; c.lineWidth = s * 0.009; c.stroke(); }
        // 箸
        for (const k of [0, 1]) { const y = topY - s * 0.07 + k * s * 0.062, x0 = ax - w * 1.55, x1 = ax + s * 3.3, y1 = y - s * (1.08 - k * 0.27); const g = c.createLinearGradient(0, y - 4, 0, y + 6); g.addColorStop(0, '#d98a4a'); g.addColorStop(1, '#7a3a14'); if (k) c.globalAlpha = al; c.strokeStyle = 'rgba(40,14,0,.35)'; c.lineWidth = s * 0.05; c.beginPath(); c.moveTo(x0, y + s * 0.02); c.lineTo(x1, y1 + s * 0.02); c.stroke(); c.fillStyle = k ? '#b5662c' : '#9a5221'; c.beginPath(); const nx = 0.31, ny = 0.95; c.moveTo(x0, y - s * 0.012); c.lineTo(x1, y1 - s * 0.062); c.lineTo(x1, y1 + s * 0.062); c.lineTo(x0, y + s * 0.014); c.closePath(); c.fill(); c.strokeStyle = 'rgba(255,214,160,.7)'; c.lineWidth = s * 0.012; c.beginPath(); c.moveTo(x0, y - s * 0.006); c.lineTo(x1, y1 - s * 0.045); c.stroke(); }
        if (u > 0.25 && u < 0.7) { c.fillStyle = `rgba(${q.rgb},.9)`; for (let i = 0; i < 4; i++) { const k = (this.t * 1.6 + i * 0.27) % 1; c.beginPath(); c.ellipse(ax + (i - 1.5) * w * 0.55, topY + len * (0.75 + k * k * 0.4), s * 0.012, s * 0.02, 0, 0, TAU); c.fill(); } }
        c.restore();
      } };
  }
  function applyBite() { if (G.bites >= NB) return; const m = kd().cl / kd().s / NB * V0; G.bites++; const t = Math.min(G.v, m); G.v -= t; G.clingV += t; G.sloshV += 0.7; G.slxV += (R0() - 0.5) * 1.2; afterChange(); if (G.bites === NB) say(kd().id === 'tsuke' ? '🥢 めんと具を完食！ つぎは、つけ汁をどうする？' : '🥢 めんと具を完食！ つぎは、スープをどこまで飲む？'); }
  function bite() { if (G.mode !== 'eat' || G.acts.some(a => a.real)) return; touch(); if (G.bites >= NB) { say('めんと具は、もう食べおわりました。'); return; } G.acts = [liftAct(true)]; }
  // ---------- れんげ ----------
  function spoon() {
    if (G.acts.some(a => a.real)) return; touch(); if (G.v / V0 < 0.02) { say('スープは、もう のこっていません。'); return; }
    let got = false; G.acts = [{ t: 0, T: 1.25, real: true, step() { if (!got && this.t > 0.42) { got = true; const m = Math.min(G.v, K.SPOON / soupG() * V0); G.v -= m; G.sloshV += 0.9; G.slxV += 0.8; snd('sip'); afterChange(); } }, end() { finishCheck(); },
      draw(c, X, Y, s) { const u = this.t / this.T, q = kd(), inn = ease(u / 0.34), out = ease((u - 0.5) / 0.5); let x = lerp(X + s * 1.2, X + s * 0.3, inn), y = lerp(Y + s * 0.95, Y + lvl() * CP * s + s * 0.12, inn); y -= ease((u - 0.34) / 0.16) * s * 0.18; x = lerp(x, X + s * 0.1, out); y = lerp(y, Hh + s * 0.4, out * out); const full = u > 0.34, dip = u > 0.24 && u < 0.4; c.save(); c.translate(x, y); c.rotate(0.5); c.scale(s, s); c.fillStyle = 'rgba(30,8,0,.25)'; c.beginPath(); c.ellipse(0.04, 0.09, 0.24, 0.15, 0, 0, TAU); c.fill();
        const g = c.createLinearGradient(0, -0.16, 0, 0.18); g.addColorStop(0, '#ffffff'); g.addColorStop(0.6, '#e9eef2'); g.addColorStop(1, '#aab7c2'); c.fillStyle = g; c.beginPath(); c.moveTo(-0.25, 0); c.bezierCurveTo(-0.27, -0.17, 0.06, -0.19, 0.2, -0.09); c.bezierCurveTo(0.42, -0.07, 0.62, -0.11, 0.86, -0.13); c.quadraticCurveTo(0.94, -0.06, 0.88, 0.02); c.bezierCurveTo(0.62, 0.05, 0.42, 0.05, 0.24, 0.1); c.bezierCurveTo(0.06, 0.2, -0.24, 0.17, -0.25, 0); c.fill(); c.strokeStyle = 'rgba(80,100,120,.5)'; c.lineWidth = 0.008; c.stroke(); c.fillStyle = '#c9d5de'; c.beginPath(); c.ellipse(-0.03, 0, 0.185, 0.115, 0, 0, TAU); c.fill(); if (full) { const g2 = c.createRadialGradient(-0.08, -0.04, 0, -0.03, 0, 0.2); g2.addColorStop(0, `rgba(${q.oilc},.9)`); g2.addColorStop(0.35, `rgba(${q.rgb},.92)`); g2.addColorStop(1, `rgba(${q.rgb},1)`); c.fillStyle = g2; c.beginPath(); c.ellipse(-0.03, 0.006, 0.172, 0.1, 0, 0, TAU); c.fill(); c.strokeStyle = 'rgba(255,250,220,.9)'; c.lineWidth = 0.012; c.beginPath(); c.ellipse(-0.05, -0.02, 0.09, 0.045, 0, 3.4, 5); c.stroke(); } if (dip) { c.fillStyle = `rgba(${q.rgb},.55)`; c.beginPath(); c.ellipse(-0.05, 0.05, 0.22, 0.13, 0, 0, TAU); c.fill(); } c.strokeStyle = 'rgba(192,57,43,.8)'; c.lineWidth = 0.013; c.beginPath(); c.moveTo(0.48, -0.03); c.quadraticCurveTo(0.6, -0.09, 0.7, -0.04); c.quadraticCurveTo(0.76, 0, 0.82, -0.06); c.stroke(); c.restore(); } }];
  }

  // ================= 音 =================
  let ac = null, sOn = false, nb = null, gulpT = 0;
  function snd(k) {
    if (!sOn || !ac) return; const t = ac.currentTime, out = ac.createGain(); out.connect(ac.destination);
    const tone = (f0, f1_, d, v, ty, at) => { const o = ac.createOscillator(), g = ac.createGain(); o.type = ty || 'sine'; o.frequency.setValueAtTime(f0, t + (at || 0)); o.frequency.exponentialRampToValueAtTime(f1_, t + (at || 0) + d); g.gain.setValueAtTime(0.0001, t + (at || 0)); g.gain.linearRampToValueAtTime(v, t + (at || 0) + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, t + (at || 0) + d); o.connect(g); g.connect(out); o.start(t + (at || 0)); o.stop(t + (at || 0) + d + 0.03); };
    const noise = (f0, f1_, d, v, tr) => { const s = ac.createBufferSource(); s.buffer = nb; const b = ac.createBiquadFilter(); b.type = 'bandpass'; b.Q.value = 1.6; b.frequency.setValueAtTime(f0, t); b.frequency.exponentialRampToValueAtTime(f1_, t + d); const g = ac.createGain(); g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + d * 0.25); g.gain.exponentialRampToValueAtTime(0.0001, t + d); if (tr) { const l = ac.createOscillator(), lg = ac.createGain(); l.frequency.value = tr; lg.gain.value = v * 0.5; l.connect(lg); lg.connect(g.gain); l.start(t); l.stop(t + d); } s.connect(b); b.connect(g); g.connect(out); s.start(t); s.stop(t + d); };
    if (k === 'slurp') noise(700, 2600, 0.85, 0.3, 17); else if (k === 'sip') noise(1200, 2400, 0.35, 0.2, 24); else if (k === 'gulp') tone(210, 95, 0.13, 0.22); else if (k === 'put') { tone(190, 80, 0.16, 0.25, 'triangle'); tone(1900, 1500, 0.1, 0.04, 'triangle'); } else if (k === 'ok') [660, 880, 1320].forEach((f, i) => tone(f, f, 0.42, 0.12, 'triangle', i * 0.09)); else if (k === 'near') [520, 590].forEach((f, i) => tone(f, f, 0.25, 0.1, 'triangle', i * 0.12)); else if (k === 'miss') tone(260, 150, 0.4, 0.12, 'triangle');
  }
  $('rmSnd').addEventListener('click', () => { sOn = !sOn; if (sOn && !ac) { try { ac = new (window.AudioContext || window.webkitAudioContext)(); nb = ac.createBuffer(1, ac.sampleRate, ac.sampleRate); const d = nb.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; } catch (e) { sOn = false; } } if (ac && sOn) ac.resume(); const b = $('rmSnd'); b.textContent = sOn ? '🔊 音 入' : '🔇 音 切'; b.setAttribute('aria-pressed', sOn); if (sOn) snd('put'); });

  // ================= 進める =================
  function touch() { G.touched = true; }
  function setHold(v) { if (v && CH.on && CH.wait) return; if (v) { touch(); G.acts = G.acts.filter(a => a.real); } G.hold = v; $('bTilt').classList.toggle('on', v); }
  function step(dt) {
    G.t += dt; const locked = G.acts.some(a => a.real);
    if (G.hold) G.tgt = Math.min(THMAX + 0.03, G.tgt + K.TSP * dt * (G.tgt < 0.32 ? 2.2 : 1)); else if (!G.drag) G.tgt = Math.max(0, G.tgt - 3.4 * dt);
    const want = locked ? 0 : G.tgt; const was = G.th; G.thv += ((want - G.th) * 130 - G.thv * 21) * dt; G.th = clamp(G.th + G.thv * dt, 0, THMAX + 0.04); if (was > 0.05 && G.th <= 0.05 && G.thv < 0) snd('put');
    // 流れ出す量：こえた高さの1.5乗に比例（せきをこえる水の式の形）
    const d = lvl(), h = lip(G.th) - d; let qv = h > 0 ? K.FLOW * (G.mode === 'ch' ? LV[CH.lv].f : 1) * Math.pow(h, 1.5) * dt : 0; qv = Math.min(qv, G.v); if (G.v / V0 < 0.02 && G.th > THMAX - 0.09) qv = Math.min(G.v, 0.02 * V0 * dt * 2.5);
    G.v -= qv; const fl = qv / dt; G.flow += (fl - G.flow) * Math.min(1, dt * 12); if (G.flow < 1e-4) G.flow = 0;
    if (fl > 0.004) { gulpT -= dt; if (gulpT <= 0) { gulpT = 0.34; snd('gulp'); G.sloshV += 0.12; } if (qv > 0) afterChange(true); }
    G.sloshV += (-G.slosh * 60 - G.sloshV * 2.4 - (G.thv) * 1.3) * dt; G.slosh += G.sloshV * dt; G.slxV += (-G.slx * 55 - G.slxV * 2.2) * dt; G.slx += G.slxV * dt; G.slosh = clamp(G.slosh, -1, 1); G.slx = clamp(G.slx, -1, 1);
    for (const a of G.acts) { a.t += dt; a.step && a.step(); } const dn = G.acts.filter(a => a.t >= a.T); G.acts = G.acts.filter(a => a.t < a.T); dn.forEach(a => a.end && a.end());
    const f = G.v / V0; G.zoom += ((RM ? 1 : 1 + 0.13 * ease((0.35 - f) / 0.3)) - G.zoom) * Math.min(1, dt * 2.5);
    if (G.done) G.reveal += dt;
    finishCheck();
  }
  function visual(dt) { stepOil(dt, Math.sqrt(Math.max(0, R * R - lvl() ** 2))); for (const p of steam) { p.t += dt * (RM ? 0.06 : 0.17) * (0.8 + p.s * 0.5); if (p.t > 1) { p.t -= 1; p.x = Math.random() * 2 - 1; p.k = (p.k + 1) % 3; } } const tot = G.mode === 'ch' ? cur().soup : cur().total; G.shown += (tot - G.shown) * Math.min(1, dt * 9); if (Math.abs(tot - G.shown) < 0.004) G.shown = tot; }
  function finishCheck() {
    if (G.done || G.v / V0 > 0.0015) return; G.v = 0; G.done = true; G.reveal = 0.001; const nw = !sv.art.includes(G.art); if (nw) { sv.art.push(G.art); save(); } G.artNew = nw; drawArts(); snd('ok'); afterChange();
    if (G.mode === 'eat') say('✨ どんぶりの底から <b>' + ARTS[G.art].n + '</b> が出てきました' + (nw ? '（図鑑に追加！ ' + sv.art.length + '／' + ARTS.length + '）' : '') + (G.bites < NB ? '。めんと具が、まだ のこっています。' : '。'));
  }
  let dirty = true, uiT = 0;
  function afterChange() { dirty = true; }
  function say(h) { $('rmMsg').innerHTML = h; }

  // ================= ぴったりチャレンジ =================
  const CH = { on: false, lv: 0, i: 0, target: 0, pts: [], wait: true, err: [] };
  function chStart(lv) { CH.lv = lv; CH.on = true; CH.i = 0; CH.pts = []; CH.err = []; chRound(); }
  function chRound() { const l = LV[CH.lv]; G.k = l.kinds[(R0() * l.kinds.length) | 0]; G.sz = l.sizes[(R0() * l.sizes.length) | 0]; G.conc = 0; newBowl(true); const s = soupG() * conc() / 100; CH.target = Math.round(s * (0.22 + R0() * 0.5) * 10) / 10; CH.wait = false; $('bStop').disabled = false; document.querySelector('.rm-hud').style.visibility = ''; syncChips(); $('rmRes').hidden = true; dirty = true;
    say('🎯 第' + (CH.i + 1) + '問：<b>' + kd().name + '</b>（スープ' + Math.round(soupG()) + 'g・こさ' + f1(conc()) + '％）。食塩 <b>' + f1(CH.target) + ' g</b> ぶん飲んだら「ここまで！」'); }
  function chStop() {
    if (!CH.on || CH.wait) return; if (drunkFrac() < 0.004) { say('まず、どんぶりをかたむけて、スープを飲みましょう。'); return; }
    CH.wait = true; setHold(false); G.drag = null; G.tgt = 0; const l = LV[CH.lv], got = cur().soup, er = got - CH.target, a = Math.abs(er), p = Math.max(0, Math.round(100 - a / l.tol * 25)); CH.pts.push(p); CH.err.push(er); const k = a <= l.tol ? 0 : a <= l.tol * 2 ? 1 : 2; snd(['ok', 'near', 'miss'][k]);
    if (k === 0) G.sloshV += 1.2;
    const last = CH.pts.length === 3, sum = CH.pts.reduce((x, y) => x + y, 0); let h = '<b class="big">' + ['🎉 ぴったり！', '🙂 おしい！', '🌊 ずれた…'][k] + '</b><span>ねらい ' + f1(CH.target) + ' g → 飲んだ塩 <b>' + f2(got) + ' g</b>（' + (er >= 0 ? '＋' : '−') + f2(a) + ' g）　' + p + '点</span>';
    if (last) { const nb_ = sum > sv.best[CH.lv]; if (nb_) { sv.best[CH.lv] = sum; save(); } const w = sum >= K.WIN; h += '<hr><b class="big">' + (w ? '🏅 せいこう！' : '合計') + ' ' + sum + '点</b><span>300点まんてん・' + K.WIN + '点でせいこう／じこベスト ' + sv.best[CH.lv] + '点' + (nb_ ? '　<b>こうしん！</b>' : '') + '</span><span class="tip">' + tip() + '</span>'; $('chNext').textContent = '🔁 もう1回'; } else { h += '<span class="tip">' + tip() + '</span>'; $('chNext').textContent = 'つぎの問題 →'; }
    $('rmResIn').innerHTML = h; $('rmRes').hidden = false; $('bStop').disabled = true; document.querySelector('.rm-hud').style.visibility = 'hidden'; dirty = true; ui(true); const wr = $('rmWrap').getBoundingClientRect(); if (wr.top < 70) scrollBy({ top: wr.top - 80, behavior: RM ? 'auto' : 'smooth' });
  }
  function tip() { const s = soupG() * conc() / 100, m = CH.err.reduce((a, b) => a + b, 0) / CH.err.length; return (m > 0.15 ? '飲みすぎぎみ。早めに手をはなすと近づきます。' : m < -0.15 ? '少なめぎみ。もう少し、がまんしてみましょう。' : 'いい感かくです。') + '（このスープの塩 ' + f1(s) + ' g のうち、ねらいは ' + Math.round(CH.target / s * 100) + '％）' + (CH.pts.length === 1 ? '<br>コツ：底はせまいので、<b>水面の高さが半分なら、のこりは半分より ずっと少ない</b>。' : ''); }

  // ================= 画面の数字 =================
  function labMeal() { const s = started() && G.mode === 'eat', p = s ? cur() : parts(G.k, G.sz, 1, 1, conc()), cg = s ? G.clingV / V0 * soupG() : undefined; let fr = s ? drunkFrac() : 1, e = s ? eat() : 1; return { live: s, fr, e, p, cg }; }
  function labSalt(half) { const m = labMeal(); return parts(G.k, G.sz, half ? Math.min(m.fr, 0.5) : m.fr, m.e, conc(), m.cg).total; }
  let M = null, M0 = null;
  function calcLab() { const o = { kg: L.kg, water: L.water, light: L.light, goal: goalV() }; M = model(labSalt(L.half), o); M0 = model(labSalt(false), { kg: L.kg, water: false, light: false, goal: goalV() }); }
  const cups = l => f1(Math.max(0, l) / 0.2);
  function ui(force) {
    const c = cur(), hide = CH.on && !CH.wait && CH.lv > 0; const sh = G.mode === 'ch' ? (G.shown) : G.shown;
    $('hSalt').textContent = hide ? '？' : f2(sh); $('hL').textContent = G.mode === 'ch' ? 'スープから とった塩' : 'とった食塩';
    $('hSub').textContent = G.mode === 'ch' ? 'ねらい ' + f1(CH.target) + ' g' : 'スープ ' + Math.round(clamp(G.v / V0, 0, 1) * 100) + '％ のこり';
    if (!dirty && !force) return; dirty = false;
    const g = goalV(), al = Math.max(g * 1.15, parts(G.k, G.sz, 1, 1, conc()).total + L.other) * 1.02, pc = v => (v / al * 100).toFixed(2) + '%';
    $('gO').style.width = pc(L.other); $('gN').style.width = pc(c.noodle); $('gT').style.width = pc(c.top); $('gC').style.width = pc(c.cling); $('gS').style.width = pc(c.soup); $('gLine').style.left = pc(g); $('gLineT').textContent = '1日の目標 ' + f1(g) + ' g';
    $('gLineT').style.transform = g / al > 0.6 ? 'translateX(-100%)' : 'none';
    $('vN').textContent = f2(c.noodle); $('vT').textContent = f2(c.top); $('vC').textContent = f2(c.cling); $('vS').textContent = f2(c.soup);
    const rest = g - L.other - c.total, rl = $('rRest'); rl.textContent = (rest >= 0 ? f1(rest) : '＋' + f1(-rest)) + ' g'; $('rRestL').textContent = rest >= 0 ? '今日 あと' : '目標を こえた分'; $('rRestS').textContent = rest >= 0 ? '目標 ' + f1(g) + ' g まで。1食に ならすと ' + f1(rest / 2) + ' g が2回分' : '目標は「ふだんの食べ方」の話。きょうだけで決まりません';
    $('rTot').textContent = f2(c.total) + ' g'; $('rTotS').textContent = '全部食べて飲むと ' + f1(c.all) + ' g';
    calcLab(); const m = labMeal(); $('labNow').innerHTML = (m.live ? 'いま上で食べた分' : '<b>全部食べて、スープも飲みほした場合</b>（上で食べると、その分に変わります）') + '：' + kd().name + ' <b>' + f2(labSalt(L.half)) + ' g</b>' + (M.extra <= 0.2 ? '（いつもの1食とほぼ同じか少ないので、体の水は ふえない計算です）' : '');
    $('mSalt').textContent = f2(labSalt(L.half)) + ' g'; const lo = 0, hi = Math.max(0, M.morning); $('mReal').textContent = hi < 0.005 ? 'ほぼ 0 L' : '0〜' + f2(hi) + ' L'; $('mRealS').textContent = '200mLコップで 0〜' + cups(hi) + 'はい'; $('mMax').textContent = f2(M.max) + ' L';
    $('mConc').textContent = '＋' + f1(Math.max(0, M.cMax)) ;
    verdicts(); if (bodyC) { grC.draw(); bodyC.dirty = true; }
    const b = $('bMen'); b.disabled = G.mode !== 'eat' || G.bites >= NB; $('bMenS').textContent = 'あと ' + (NB - G.bites) + ' 口'; $('bSpoon').disabled = G.v <= 0 || (CH.on && CH.wait); $('bTilt').disabled = G.v <= 0 || (CH.on && CH.wait);
  }
  function verdicts() {
    const o = (h, w, l) => model(labSalt(h), { kg: L.kg, water: w, light: l, goal: goalV() }), b = M0, h = o(true, false, false), l = o(false, false, true), w = o(false, true, false), dS = labSalt(false) - labSalt(true), ml = x => Math.round(Math.abs(x) * 1000 / 10) * 10;
    $('xHalf').innerHTML = dS > 0.05 ? '塩 <b>−' + f1(dS) + ' g</b>／翌朝の水の上のほう <b>−' + ml(b.morning - h.morning) + ' mL</b>' : 'もう、半分以上 のこしています';
    $('xWater').innerHTML = 'こさの上がり <b>＋' + f1(Math.max(0, b.cMax)) + ' → ＋' + f1(Math.max(0, w.cMax)) + '</b>／たまる水の量は <b>へらない</b>（翌朝の差 ' + (Math.abs(w.morning - b.morning) < 0.005 ? '0' : '＋' + ml(w.morning - b.morning)) + ' mL）';
    $('xLight').innerHTML = '翌朝はまだ同じ。翌日の夜（24時間後）に <b>−' + ml(b.w(23.9) - l.w(23.9)) + ' mL</b>、2日後に <b>−' + ml(b.w(48) - l.w(48)) + ' mL</b>';
  }

  // ================= 体の絵 =================
  function Cv(id, drawFn) { const el = $(id), c = el.getContext('2d'), o = { el, c, w: 0, h: 0, vis: false, dirty: true, fit() { const r = el.getBoundingClientRect(); o.w = r.width; o.h = r.height; el.width = Math.round(r.width * DPR); el.height = Math.round(r.height * DPR); o.dirty = true; if (M) o.draw(); }, draw() { c.setTransform(DPR, 0, 0, DPR, 0, 0); c.clearRect(0, 0, o.w, o.h); if (o.w) drawFn(c, o.w, o.h); } }; return o; }
  const hourTxt = t => { const h = (19 + t) % 24, d = Math.floor((19 + t) / 24); return ['食べた日', '翌日', '2日後', '3日後'][Math.min(3, d)] + ' ' + Math.floor(h) + '時'; };
  function bodyPath(c, x, y, k) { c.beginPath(); const P = (a, b) => [x + a * k, y + b * k]; const m = (a, b) => c.moveTo(...P(a, b)), q = (a, b, d, e, f, g) => c.bezierCurveTo(...P(a, b), ...P(d, e), ...P(f, g)); m(0, -1.36); q(0.24, -1.36, 0.31, -1.14, 0.28, -0.95); q(0.26, -0.8, 0.17, -0.74, 0.13, -0.68); q(0.12, -0.56, 0.2, -0.52, 0.38, -0.46); q(0.62, -0.4, 0.66, -0.2, 0.68, 0.06); q(0.7, 0.34, 0.74, 0.52, 0.72, 0.74); q(0.7, 0.86, 0.58, 0.86, 0.56, 0.74); q(0.53, 0.46, 0.5, 0.26, 0.47, 0.06); q(0.44, 0.36, 0.42, 0.6, 0.48, 1.02); c.lineTo(...P(-0.48, 1.02)); q(-0.42, 0.6, -0.44, 0.36, -0.47, 0.06); q(-0.5, 0.26, -0.53, 0.46, -0.56, 0.74); q(-0.58, 0.86, -0.7, 0.86, -0.72, 0.74); q(-0.74, 0.52, -0.7, 0.34, -0.68, 0.06); q(-0.66, -0.2, -0.62, -0.4, -0.38, -0.46); q(-0.2, -0.52, -0.12, -0.56, -0.13, -0.68); q(-0.17, -0.74, -0.26, -0.8, -0.28, -0.95); q(-0.31, -1.14, -0.24, -1.36, 0, -1.36); c.closePath(); }
  const LOOP = [[0.27, -0.32], [0.12, -0.52], [0.07, -0.74], [0, -0.96], [-0.07, -0.74], [-0.12, -0.52], [-0.27, -0.32], [-0.33, -0.02], [-0.3, 0.26], [-0.2, 0.47], [0, 0.42], [0.2, 0.47], [0.3, 0.26], [0.33, -0.02]];
  function loopAt(u) { const n = LOOP.length, x = ((u % 1) + 1) % 1 * n, i = x | 0, t = x - i, p = k => LOOP[(i + k + n) % n], a = p(-1), b = p(0), d = p(1), e = p(2); return [0, 1].map(j => 0.5 * (2 * b[j] + (d[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * d[j] - e[j]) * t * t + (3 * b[j] - a[j] - 3 * d[j] + e[j]) * t * t * t)); }
  const cube = (c, x, y, r, a) => { c.save(); c.translate(x, y); c.rotate(a); c.fillStyle = '#fff'; c.fillRect(-r, -r, r * 2, r * 2); c.fillStyle = 'rgba(224,122,40,.55)'; c.fillRect(0, -r, r, r * 2); c.strokeStyle = '#b4541a'; c.lineWidth = 1; c.strokeRect(-r, -r, r * 2, r * 2); c.restore(); };
  const drop = (c, x, y, r, col) => { c.fillStyle = col || '#2f8fd0'; c.beginPath(); c.moveTo(x, y - r * 1.5); c.bezierCurveTo(x + r * 1.2, y - r * 0.2, x + r, y + r, x, y + r); c.bezierCurveTo(x - r, y + r, x - r * 1.2, y - r * 0.2, x, y - r * 1.5); c.fill(); c.fillStyle = 'rgba(255,255,255,.7)'; c.beginPath(); c.ellipse(x - r * 0.35, y, r * 0.2, r * 0.38, 0.4, 0, TAU); c.fill(); };
  function phase() { const t = L.t, c = M.c(t), dw = (M.w(t + 0.25) - M.w(Math.max(0, t - 0.25))); if (M.extra <= 0.2) return -1; if (t < 1.2) return 0; if (c > M.cMax * 0.55 && c > 0.12) return 1; if (dw > 0.004) return 2; return 3; }
  function drawBody(c, w, h) {
    const k = Math.min(h / 2.62, w * 0.36), x = w < 520 ? w * 0.31 : w * 0.34, y = h * 0.57, T = G.t, n = Math.max(0, M.s(L.t)), wa = Math.max(0, M.w(L.t)), cc = Math.max(0, M.c(L.t)), ph = phase();
    let g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#fdf6ea'); g.addColorStop(1, '#f3e6d0'); c.fillStyle = g; c.fillRect(0, 0, w, h);
    c.fillStyle = 'rgba(90,50,20,.13)'; c.beginPath(); c.ellipse(x + 8, y + k * 1.04, k * 0.72, k * 0.09, 0, 0, TAU); c.fill();
    c.save(); c.shadowColor = 'rgba(80,50,20,.28)'; c.shadowBlur = 12; c.shadowOffsetX = 5; c.shadowOffsetY = 6; bodyPath(c, x, y, k); c.fillStyle = '#e6f1f5'; c.fill(); c.restore();
    c.save(); bodyPath(c, x, y, k); c.clip(); g = c.createLinearGradient(x - k * 0.7, y - k, x + k * 0.7, y + k); const da = clamp(0.34 + wa * 0.42, 0, 0.85); g.addColorStop(0, `rgba(170,214,232,${da * 0.7})`); g.addColorStop(0.5, `rgba(96,170,208,${da})`); g.addColorStop(1, `rgba(52,120,170,${da})`); c.fillStyle = g; c.fillRect(0, 0, w, h);
    for (let i = 0; i < 5; i++) { c.strokeStyle = 'rgba(255,255,255,.2)'; c.lineWidth = 2; c.beginPath(); for (let j = 0; j <= 20; j++) { const X = x - k * 0.8 + j * k * 0.08, Y = y - k * 0.1 + i * k * 0.24 + Math.sin(j * 0.8 + T * 1.1 + i) * k * 0.014; j ? c.lineTo(X, Y) : c.moveTo(X, Y); } c.stroke(); } c.restore();
    bodyPath(c, x, y, k); c.strokeStyle = 'rgba(48,96,128,.55)'; c.lineWidth = 1.6; c.stroke();
    // 血管の輪（こさで色が変わる）
    const hot = clamp(cc / 3.2, 0, 1); c.lineCap = 'round'; const lp = () => { c.beginPath(); for (let i = 0; i <= 70; i++) { const p = loopAt(i / 70); i ? c.lineTo(x + p[0] * k, y + p[1] * k) : c.moveTo(x + p[0] * k, y + p[1] * k); } c.closePath(); }; lp(); c.strokeStyle = 'rgba(110,30,30,.3)'; c.lineWidth = k * 0.115; c.stroke(); lp(); c.strokeStyle = `rgb(${Math.round(lerp(226, 206, hot))},${Math.round(lerp(120, 62, hot))},${Math.round(lerp(112, 34, hot))})`; c.lineWidth = k * 0.092; c.stroke(); lp(); c.strokeStyle = 'rgba(255,235,225,.4)'; c.lineWidth = k * 0.022; c.stroke();
    // 脳・胃・じん臓・ぼうこう
    const pulse = ph === 1 ? 1 + Math.sin(T * 6) * 0.05 : 1; c.save(); c.translate(x, y - k * 1.1); c.scale(k * pulse, k * pulse); c.fillStyle = ph === 1 ? '#f0a08e' : '#e9bcae'; c.beginPath(); for (let i = 0; i <= 40; i++) { const a = i * TAU / 40, d = 1 + 0.07 * Math.sin(a * 9); c.lineTo(Math.cos(a) * 0.185 * d, Math.sin(a) * 0.135 * d); } c.fill(); c.strokeStyle = 'rgba(150,70,60,.6)'; c.lineWidth = 0.012; for (const s of [-1, 1]) { c.beginPath(); c.moveTo(0.02 * s, -0.1); c.quadraticCurveTo(0.12 * s, -0.07, 0.07 * s, 0); c.quadraticCurveTo(0.03 * s, 0.06, 0.12 * s, 0.07); c.stroke(); } c.restore();
    c.save(); c.translate(x + k * 0.02, y - k * 0.04); c.scale(k, k); g = c.createRadialGradient(-0.05, -0.05, 0, 0, 0, 0.22); g.addColorStop(0, '#f7c9a0'); g.addColorStop(1, '#d98a5a'); c.fillStyle = g; c.beginPath(); c.moveTo(0.04, -0.17); c.bezierCurveTo(0.2, -0.16, 0.2, 0.1, 0.02, 0.14); c.bezierCurveTo(-0.1, 0.17, -0.18, 0.1, -0.16, 0.04); c.bezierCurveTo(-0.08, 0.06, 0, 0, -0.02, -0.16); c.closePath(); c.fill(); c.strokeStyle = 'rgba(140,70,30,.5)'; c.lineWidth = 0.012; c.stroke(); c.restore();
    for (const s of [-1, 1]) { const pu = ph === 3 ? 1 + Math.sin(T * 4 + s) * 0.05 : 1; c.save(); c.translate(x + s * k * 0.2, y + k * 0.44); c.scale(s * k * pu, k * pu); g = c.createRadialGradient(0.02, -0.04, 0, 0, 0, 0.16); g.addColorStop(0, '#d0705c'); g.addColorStop(1, '#8e3528'); c.fillStyle = g; c.beginPath(); c.moveTo(-0.03, -0.13); c.bezierCurveTo(0.11, -0.16, 0.12, 0.16, -0.03, 0.13); c.bezierCurveTo(-0.09, 0.09, -0.01, 0.04, -0.01, 0); c.bezierCurveTo(-0.01, -0.04, -0.09, -0.09, -0.03, -0.13); c.fill(); c.restore(); c.strokeStyle = '#d9a94a'; c.lineWidth = k * 0.024; c.beginPath(); c.moveTo(x + s * k * 0.18, y + k * 0.53); c.quadraticCurveTo(x + s * k * 0.14, y + k * 0.7, x + s * k * 0.05, y + k * 0.8); c.stroke(); }
    c.save(); c.translate(x, y + k * 0.86); c.fillStyle = '#f6e3a4'; c.strokeStyle = '#b98a2c'; c.lineWidth = 1.5; c.beginPath(); c.ellipse(0, 0, k * 0.13, k * 0.095, 0, 0, TAU); c.fill(); c.stroke(); c.save(); c.clip(); c.fillStyle = '#e8bd3a'; const ur = ph === 3 ? 0.35 + 0.3 * (Math.sin(T * 0.9) * 0.5 + 0.5) : 0.25; c.fillRect(-k, k * 0.095 - ur * k * 0.19, k * 2, k); c.restore(); c.restore();
    // 塩のつぶ（1つぶ＝0.25g）・水のしずく（1つ＝25mL）が血管をめぐる
    const ns = Math.round(n / 0.25), nw = Math.round(wa / 0.025); for (let i = 0; i < nw; i++) { const p = loopAt(i * 0.6180339 + T * 0.028); drop(c, x + p[0] * k + Math.sin(i * 7) * k * 0.022, y + p[1] * k + Math.cos(i * 5) * k * 0.022, k * 0.03); } for (let i = 0; i < ns; i++) { const p = loopAt(i * 0.7548776 + 0.13 + T * 0.036); cube(c, x + p[0] * k + Math.cos(i * 3) * k * 0.02, y + p[1] * k + Math.sin(i * 4) * k * 0.02, k * 0.023, i + T * 0.5); }
    if (ph === 0) for (let i = 0; i < 9; i++) { const u = (T * 0.4 + i / 9) % 1; cube(c, x + Math.sin(i * 9) * k * 0.05 * u, y - k * 0.72 + u * k * 0.66, k * 0.024, i + T); }
    if (ph === 2 || ph === 1 && L.t < 4) for (let i = 0; i < 6; i++) { const u = (T * 0.5 + i / 6) % 1; c.globalAlpha = 1 - u * 0.4; drop(c, x + Math.sin(i * 5) * k * 0.03, y - k * 0.78 + u * k * 0.7, k * 0.036); c.globalAlpha = 1; }
    if (ph === 3) for (let i = 0; i < 8; i++) { const u = (T * 0.33 + i / 8) % 1, s = i % 2 ? 1 : -1, X = x + s * k * lerp(0.18, 0.04, u * u), Y = y + k * lerp(0.54, 0.84, u); i % 3 ? drop(c, X, Y, k * 0.022, '#d9a520') : cube(c, X, Y, k * 0.017, i); }
    // 文字
    const fs = w < 420 ? 11 : 12.5, lab = (s, X, Y, on, al) => { c.font = (on ? '900 ' : '700 ') + fs + 'px ' + FONT; c.textAlign = al || 'left'; c.textBaseline = 'middle'; c.lineWidth = 4; c.strokeStyle = 'rgba(253,246,234,.95)'; c.strokeText(s, X, Y); c.fillStyle = on ? '#b8371f' : '#4a3a2c'; c.fillText(s, X, Y); };
    lab('のど・脳', x + k * 0.36, y - k * 1.12, ph === 1); lab('血管', x - k * 0.73, y - k * 0.52, ph === 0 || ph === 2, 'center'); lab('じん臓', x + k * 0.36, y + k * 0.44, ph === 3); lab('尿', x + k * 0.17, y + k * 0.9, ph === 3);
    if (ph === 1) { const bx = x + k * 0.36, by = y - k * 1.31; c.fillStyle = '#fff'; c.strokeStyle = '#d8a48e'; c.lineWidth = 1.5; rr(c, bx, by - 13, fs * 7.4, 25, 12); c.fill(); c.stroke(); c.fillStyle = '#b8371f'; c.font = '800 ' + fs + 'px ' + FONT; c.fillText('のどがかわく', bx + 9, by); }
    // 右：水のコップ・こさのメーター
    const X0 = w < 520 ? w * 0.655 : w * 0.62, cw = w < 520 ? 23 : 30, full = wa / 0.2, y0 = h * 0.2; c.textAlign = 'left'; c.font = '800 ' + (fs + 1) + 'px ' + FONT; c.fillStyle = '#3a2a1c'; c.fillText('ふえた水（上のほう）', X0, y0 - 27);
    c.font = '900 ' + (w < 520 ? 23 : 30) + 'px ' + FONT; c.fillStyle = '#1c6ea6'; c.fillText('＋' + f2(wa) + ' L', X0 - 3, y0); const yc = y0 + 22; for (let i = 0; i < 6; i++) { const a = X0 + (i % (w < 520 ? 3 : 6)) * (cw + 8), b = yc + (w < 520 ? (i / 3 | 0) : 0) * (cw * 1.35 + 7), fl = clamp(full - i, 0, 1), ch = cw * 1.25; c.beginPath(); c.moveTo(a, b); c.lineTo(a + cw, b); c.lineTo(a + cw * 0.86, b + ch); c.lineTo(a + cw * 0.14, b + ch); c.closePath(); c.fillStyle = 'rgba(255,255,255,.6)'; c.fill(); c.save(); c.clip(); g = c.createLinearGradient(a, 0, a + cw, 0); g.addColorStop(0, '#7cc4ea'); g.addColorStop(1, '#2f86c2'); c.fillStyle = g; c.fillRect(a, b + ch * (1 - fl * 0.9) + (fl > 0 ? Math.sin(T * 3 + i) : 0), cw, ch); c.restore(); c.strokeStyle = 'rgba(70,110,140,.75)'; c.lineWidth = 1.4; c.stroke(); }
    const ym = yc + (w < 520 ? cw * 2.7 + 30 : cw * 1.35 + 34); c.font = '700 ' + (fs - 0.5) + 'px ' + FONT; c.fillStyle = '#5b4a3a'; c.fillText('コップ1ぱい＝200mL', X0, ym - 9);
    const yb = ym + 24; c.font = '800 ' + (fs + 1) + 'px ' + FONT; c.fillStyle = '#3a2a1c'; c.fillText('血の塩のこさ', X0, yb); const bw = w - X0 - 14; g = c.createLinearGradient(X0, 0, X0 + bw, 0); g.addColorStop(0, '#f1cdbf'); g.addColorStop(1, '#c23a1c'); c.fillStyle = g; rr(c, X0, yb + 12, bw, 11, 5.5); c.fill(); const px = X0 + clamp(cc / 4, 0, 1) * bw; c.fillStyle = '#fff'; c.strokeStyle = '#7a2412'; c.lineWidth = 2.4; c.beginPath(); c.arc(px, yb + 17.5, 8, 0, TAU); c.fill(); c.stroke(); c.font = '700 ' + (fs - 0.5) + 'px ' + FONT; c.fillStyle = '#5b4a3a'; c.textAlign = 'left'; c.fillText((w < 420 ? 'ふだん＋' : 'ふだんより ＋') + f1(cc) + ' mmol/L', X0, yb + 38);
    c.textAlign = 'left'; c.font = '900 ' + (fs + 2) + 'px ' + FONT; c.fillStyle = '#3a2a1c'; c.fillText(hourTxt(L.t), 12, 18); c.font = '700 ' + fs + 'px ' + FONT; c.fillText('食べてから', 12, 36); c.fillText(Math.round(L.t) + '時間', 12, 51);
    document.querySelectorAll('[data-ph]').forEach(e => e.classList.toggle('on', +e.dataset.ph === ph));
  }
  // ================= グラフ =================
  function drawGraph(c, w, h) {
    const l = 44, r = w - 12, sp = w < 520, t0 = 30, b0 = h * 0.62, t1 = h * 0.735, b1 = h - 26, top = Math.max(1.2, Math.ceil(Math.max(M.max, M0.max) * 1.12 * 5) / 5), lo = Math.min(0, ...M.W, ...M0.W) < -0.02 ? -0.2 : 0, X = t => l + (r - l) * t / K.TEND, Y = v => b0 - (b0 - t0) * (v - lo) / (top - lo), cm = Math.max(3.5, M0.cMax * 1.15), Y2 = v => b1 - (b1 - t1) * (v + 0.3) / (cm + 0.3), fs = sp ? 10.5 : 12;
    c.fillStyle = '#fffdf8'; c.fillRect(0, 0, w, h); for (const [a, b] of [[4, 12], [28, 36], [52, 60]]) { c.fillStyle = 'rgba(52,66,110,.075)'; c.fillRect(X(a), t0 - 6, X(b) - X(a), b1 - t0 + 6); }
    c.font = '700 ' + fs + 'px ' + FONT; c.textBaseline = 'middle'; c.textAlign = 'right'; const stp = top > 2 ? 0.4 : 0.2; for (let v = lo; v <= top + 0.001; v += stp) { c.strokeStyle = Math.abs(v) < 0.01 ? '#8d7c68' : '#eadfce'; c.lineWidth = 1; c.beginPath(); c.moveTo(l, Y(v)); c.lineTo(r, Y(v)); c.stroke(); c.fillStyle = '#6d5d4c'; if (Math.round(v / stp) % 2 === 0) c.fillText(f1(v), l - 6, Y(v)); }
    c.textAlign = 'left'; c.font = '800 ' + (fs + 1) + 'px ' + FONT; c.fillStyle = '#1c5f8f'; c.fillText('体にふえた水（L）', l, 12);
    c.textAlign = 'right'; c.font = '700 ' + (fs - 0.5) + 'px ' + FONT; c.fillStyle = '#7a6a58'; c.fillText(sp ? 'むくみの目安 2.5L超は、ずっと上↑' : 'むくみが はっきり出る 2.5L超 は、ずっと上 ↑', r, 12);
    const line = (a, F) => { c.beginPath(); for (let i = 0; i < a.length; i += 6) { const x = X(i * M.dt), y = F(a[i]); i ? c.lineTo(x, y) : c.moveTo(x, y); } };
    // 幅
    line(M.W, Y); c.lineTo(X(K.TEND), Y(0)); c.lineTo(X(0), Y(0)); c.closePath(); const g = c.createLinearGradient(0, Y(M.wMax), 0, Y(0)); g.addColorStop(0, 'rgba(47,143,208,.5)'); g.addColorStop(1, 'rgba(47,143,208,.12)'); c.fillStyle = g; c.fill();
    const chg = L.half || L.water || L.light; if (chg) { line(M0.W, Y); c.setLineDash([3, 4]); c.strokeStyle = '#8a8f98'; c.lineWidth = 2; c.stroke(); c.setLineDash([]); }
    line(M.W, Y); c.strokeStyle = '#1c6ea6'; c.lineWidth = 3; c.lineJoin = 'round'; c.stroke();
    c.setLineDash([7, 5]); c.strokeStyle = '#c4442b'; c.lineWidth = 2; c.beginPath(); c.moveTo(X(0), Y(M.max)); c.lineTo(r, Y(M.max)); c.stroke(); c.setLineDash([]); c.textAlign = 'right'; c.font = '800 ' + fs + 'px ' + FONT; const tx = (s, x, y, col, al) => { c.textAlign = al || 'left'; c.lineWidth = 4; c.strokeStyle = 'rgba(255,253,248,.95)'; c.strokeText(s, x, y); c.fillStyle = col; c.fillText(s, x, y); };
    tx('いちばん大きい見積もり ' + f2(M.max) + ' L（全部たまったら）', r, Y(M.max) - 9, '#b03a22', 'right');
    const im = M.W.indexOf(M.wMax) * M.dt; tx('実際に近い幅', X(Math.max(im, 9) + 11), Y(Math.max(0.05, M.w(Math.max(im, 9) + 11))) - 13, '#17557f');
    // 下：こさ
    c.font = '800 ' + (fs + 1) + 'px ' + FONT; c.textAlign = 'left'; c.fillStyle = '#a13a1e'; c.fillText('血の塩のこさ（ふだんとの差・mmol/L）', l, t1 - 12); c.strokeStyle = '#8d7c68'; c.lineWidth = 1; c.beginPath(); c.moveTo(l, Y2(0)); c.lineTo(r, Y2(0)); c.stroke(); c.font = '700 ' + fs + 'px ' + FONT; c.textAlign = 'right'; c.fillStyle = '#6d5d4c'; c.fillText('0', l - 6, Y2(0)); c.fillText('+3', l - 6, Y2(3)); c.strokeStyle = '#eadfce'; c.beginPath(); c.moveTo(l, Y2(3)); c.lineTo(r, Y2(3)); c.stroke();
    if (chg) { line(M0.C, Y2); c.setLineDash([3, 4]); c.strokeStyle = '#8a8f98'; c.lineWidth = 2; c.stroke(); c.setLineDash([]); } line(M.C, Y2); c.strokeStyle = '#c4442b'; c.lineWidth = 3; c.stroke();
    c.font = '700 ' + fs + 'px ' + FONT; c.fillStyle = '#5b4a3a'; for (const [t, s] of sp ? [[0, '食べた夜'], [14, '翌朝'], [27, '翌日 夜'], [48, '2日後'], [72, '3日後']] : [[0, '食べた夜 19時'], [12, '翌朝 7時'], [24, '翌日の夜'], [36, '2日後の朝'], [48, '2日後の夜'], [72, '3日後の夜']]) { c.textAlign = t === 0 ? 'left' : t === 72 ? 'right' : 'center'; c.fillText(s, X(t) + (t === 0 ? -14 : 0), h - 10); c.strokeStyle = '#d9ccb8'; c.beginPath(); c.moveTo(X(t), b1); c.lineTo(X(t), b1 + 5); c.stroke(); }
    c.strokeStyle = '#2b2118'; c.lineWidth = 1.6; c.beginPath(); c.moveTo(X(L.t), t0 - 4); c.lineTo(X(L.t), b1); c.stroke(); for (const [y, col] of [[Y(M.w(L.t)), '#1c6ea6'], [Y2(M.c(L.t)), '#c4442b']]) { c.fillStyle = '#fff'; c.strokeStyle = col; c.lineWidth = 3; c.beginPath(); c.arc(X(L.t), y, 5.5, 0, TAU); c.fill(); c.stroke(); }
  }
  let bodyC = null, grC = null;

  // ================= 図鑑 =================
  function drawArts() { const box = $('rmArts'); if (!box.children.length) ARTS.forEach((a, i) => { const d = document.createElement('div'); d.innerHTML = '<canvas width="132" height="132"></canvas><small></small>'; box.appendChild(d); }); ARTS.forEach((a, i) => { const d = box.children[i], cv2 = d.firstChild, c = cv2.getContext('2d'), has = sv.art.includes(i); c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, 132, 132); c.fillStyle = 'rgba(60,30,10,.2)'; c.beginPath(); c.arc(69, 72, 58, 0, TAU); c.fill(); let g = c.createRadialGradient(48, 44, 8, 66, 66, 62); g.addColorStop(0, has ? '#fffdf6' : '#eee4d2'); g.addColorStop(1, has ? '#ecdcb8' : '#d9cbb2'); c.fillStyle = g; c.beginPath(); c.arc(66, 66, 59, 0, TAU); c.fill(); c.strokeStyle = has ? '#b8382a' : '#c3b296'; c.lineWidth = 4; c.beginPath(); c.arc(66, 66, 55, 0, TAU); c.stroke(); c.translate(66, 66); if (has) { c.scale(46, 46); a.d(c); } else { c.fillStyle = '#a8977c'; c.font = '900 46px ' + FONT; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('？', 0, 3); } d.lastChild.textContent = has ? a.n : 'まだ'; }); $('rmArtN').textContent = sv.art.length + '／' + ARTS.length; }

  // ================= 入力 =================
  const bt = $('bTilt'); bt.addEventListener('pointerdown', e => { e.preventDefault(); try { bt.setPointerCapture(e.pointerId); } catch (x) { } setHold(true); }); for (const ev of ['pointerup', 'pointercancel', 'lostpointercapture']) bt.addEventListener(ev, () => setHold(false)); bt.addEventListener('contextmenu', e => e.preventDefault());
  bt.addEventListener('keydown', e => { if ((e.code === 'Space' || e.key === 'Enter') && !e.repeat) { e.preventDefault(); setHold(true); } }); bt.addEventListener('keyup', () => setHold(false));
  $('bMen').addEventListener('click', bite); $('bSpoon').addEventListener('click', spoon);
  const inBowl = (x, y) => Math.hypot((x - CX) / (S * 1.02), (y - (CY + S * 0.3)) / (S * 0.86)) < 1;
  const pos = e => { const r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  cv.addEventListener('touchstart', e => { const r = cv.getBoundingClientRect(), t = e.touches[0]; if (e.touches.length === 1 && inBowl(t.clientX - r.left, t.clientY - r.top)) e.preventDefault(); }, { passive: false });
  cv.addEventListener('pointerdown', e => { const p = pos(e); if (!inBowl(...p) || (CH.on && CH.wait)) return; G.drag = { x: p[0], y: p[1], mv: 0, t: performance.now() }; try { cv.setPointerCapture(e.pointerId); } catch (x) { } });
  cv.addEventListener('pointermove', e => { if (!G.drag) return; const p = pos(e), dy = p[1] - G.drag.y; G.drag.mv = Math.max(G.drag.mv, Math.hypot(p[0] - G.drag.x, dy)); if (G.drag.mv > 7) { touch(); G.acts = G.acts.filter(a => a.real); G.tgt = clamp(dy / (S * 1.0), 0, 1) * (THMAX + 0.03); } });
  const up = () => { const d = G.drag; G.drag = null; if (d && d.mv <= 7 && performance.now() - d.t < 500) { if (G.mode === 'eat' && G.bites < NB && Math.hypot(d.x - CX, (d.y - CY - S * 0.2) * 1.2) < S * 0.6) bite(); else spoon(); } }; cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', () => { G.drag = null; });
  const syncChips = () => { document.querySelectorAll('[data-kind]').forEach(b => { const on = +b.dataset.kind === G.k; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }); document.querySelectorAll('[data-size]').forEach(b => { const on = +b.dataset.size === G.sz; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }); $('sConc').value = conc(); $('vConc').textContent = f2(conc()) + ' ％'; $('kNote').innerHTML = '<b>' + kd().name + '</b>：スープ ' + Math.round(soupG()) + ' g・こさ ' + f2(conc()) + ' ％。' + kd().note; };
  document.querySelectorAll('[data-kind]').forEach(b => b.addEventListener('click', () => { G.k = +b.dataset.kind; G.conc = 0; touch(); newBowl(); syncChips(); say('🍜 ' + kd().name + '、おまちどおさま。'); dirty = true; if (!RM) G.acts = [liftAct(false)]; }));
  document.querySelectorAll('[data-size]').forEach(b => b.addEventListener('click', () => { G.sz = +b.dataset.size; dirty = true; syncChips(); }));
  $('sConc').addEventListener('input', () => { G.conc = +$('sConc').value; dirty = true; syncChips(); });
  $('bAgain').addEventListener('click', () => { touch(); newBowl(); say('🍜 あたらしい1ぱい。画面の中なら、何ばい飲んでも塩分ゼロです。'); dirty = true; });
  function setMode(m) { G.mode = m; document.querySelector('.rm-hud').style.visibility = ''; const e = m === 'eat'; $('mEat').classList.toggle('on', e); $('mCh').classList.toggle('on', !e); $('mEat').setAttribute('aria-pressed', e); $('mCh').setAttribute('aria-pressed', !e); $('boxEat').hidden = !e; $('boxCh').hidden = e; $('bMen').hidden = !e; $('bAgain').hidden = !e; $('bStop').hidden = e; $('boxG').hidden = !e; $('rmRes').hidden = true; touch(); if (e) { CH.on = false; G.k = 0; G.sz = 1; G.conc = 0; newBowl(); syncChips(); say('めんをすすって、スープは好きなところまで。'); } else chStart(CH.lv); dirty = true; }
  $('mEat').addEventListener('click', () => setMode('eat')); $('mCh').addEventListener('click', () => setMode('ch'));
  document.querySelectorAll('[data-lv]').forEach(b => b.addEventListener('click', () => { document.querySelectorAll('[data-lv]').forEach(x => { x.classList.toggle('on', x === b); x.setAttribute('aria-pressed', x === b); }); chStart(+b.dataset.lv); }));
  $('bStop').addEventListener('click', chStop); $('chNext').addEventListener('click', () => { if (CH.pts.length === 3) chStart(CH.lv); else { CH.i++; chRound(); } });
  document.querySelectorAll('[data-goal]').forEach(b => b.addEventListener('click', () => { L.goal = +b.dataset.goal; document.querySelectorAll('[data-goal]').forEach(x => { x.classList.toggle('on', x === b); x.setAttribute('aria-pressed', x === b); }); dirty = true; }));
  $('sOther').addEventListener('input', () => { L.other = +$('sOther').value; $('vOther').textContent = f1(L.other) + ' g'; dirty = true; }); $('sKg').addEventListener('input', () => { L.kg = +$('sKg').value; $('vKg').textContent = L.kg + ' kg'; dirty = true; });
  document.querySelectorAll('[data-x]').forEach(b => b.addEventListener('click', () => { const k = b.dataset.x; L[k] = !L[k]; b.classList.toggle('on', L[k]); b.setAttribute('aria-pressed', L[k]); if (k === 'veg' && L.veg) { b.classList.remove('shake'); void b.offsetWidth; b.classList.add('shake'); } dirty = true; }));
  $('sT').addEventListener('input', () => { L.t = +$('sT').value; L.play = false; plB(); dirty = true; }); const plB = () => { $('bPlay').textContent = L.play ? '⏸ とめる' : '▶ 3日間を早送り'; }; $('bPlay').addEventListener('click', () => { L.play = !L.play; if (L.play && L.t > K.TEND - 1) L.t = 0; plB(); });
  const shareText = () => { if (G.mode === 'ch') return 'ラーメンのスープ「ぴったりチャレンジ」（' + LV[CH.lv].name + '）じこベスト ' + sv.best[CH.lv] + '点／300点'; const c = cur(), n = started() ? c : parts(G.k, G.sz, 1, 1, conc()); return kd().name + '：' + (started() ? 'スープを' + Math.round(drunkFrac() * 100) + '％飲んで' : 'スープまで飲みほすと') + '食塩 ' + f1(n.total) + ' g（計算上のめやす）'; };
  const flash = s => { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); };
  $('shareBtn').addEventListener('click', () => window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '｜スープ飲み干し 塩分＆翌日むくみ シミュレーター\n') + '&url=' + encodeURIComponent(location.origin + location.pathname) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'));
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flash('コピーしました'); } catch (e) { flash('コピーできませんでした'); } });

  // ================= ループ =================
  let vis = true, last = 0, raf = false, seen = false;
  bodyC = Cv('rmBody', drawBody); grC = Cv('rmGraph', drawGraph);
  // 動きが重い機械では、絵のこまかさを少し下げる
  let slowN = 0, frN = 0; function perf(ms) { if (ms > 500) return; frN++; if (ms > 26) slowN++; if (frN >= 60) { if (slowN > 34 && dprMax > 1) { dprMax = Math.max(1, dprMax - 0.5); size(); } frN = slowN = 0; } }
  function loop(ts) { if (document.hidden || !(vis || bodyC.vis || grC.vis)) { raf = false; last = 0; return; } if (last && vis) perf(ts - last); const dt = last ? Math.min(0.05, (ts - last) / 1000) : 1 / 60; last = ts;
    if (vis) { const n = Math.ceil(dt / 0.012); for (let i = 0; i < n; i++) step(dt / n); visual(dt); drawScene(); ui(false); } else G.t += dt;
    if (L.play) { L.t = Math.min(K.TEND, L.t + dt * K.TEND / 14); $('sT').value = L.t; if (L.t >= K.TEND) { L.play = false; plB(); } if (grC.vis) grC.draw(); }
    if (bodyC.vis && (!RM || bodyC.dirty || L.play)) { bodyC.dirty = false; bodyC.draw(); } if (dirty && !vis) ui(true); requestAnimationFrame(loop); }
  function wake() { if (!raf) { raf = true; last = 0; requestAnimationFrame(loop); } }
  if (window.IntersectionObserver) { const io = new IntersectionObserver(es => { es.forEach(e => { if (e.target === cv) { vis = e.isIntersecting; if (!vis) setHold(false); } else if (e.target === bodyC.el) { bodyC.vis = e.isIntersecting; if (e.isIntersecting && !seen && !RM) { seen = true; L.t = 0; L.play = true; plB(); } } else grC.vis = e.isIntersecting; }); wake(); }, { threshold: 0.05 }); [cv, bodyC.el, grC.el].forEach(e => io.observe(e)); } else bodyC.vis = grC.vis = true;
  document.addEventListener('visibilitychange', () => { if (!document.hidden) wake(); else setHold(false); });
  let rz = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { size(); drawScene(); dirty = true; wake(); }, 120); });
  size(); newBowl(); if (!RM) G.acts = [liftAct(false)]; syncChips(); drawArts(); calcLab(); size(); ui(true); drawScene(); wake();

  // ================= テスト用 =================
  window.__t = { bench(n) { const t = performance.now(); for (let i = 0; i < n; i++) { G.t += 1 / 60; drawScene(); } cx.getImageData(0, 0, 1, 1); return (performance.now() - t) / n; }, K, KINDS, parts, model, LPG, depth, capV, V0, THMAX, G, L, CH, setMode, chStop, newBowl,
    seed(s) { R0 = rng(s); }, full: k => +parts(k, 1, 1, 1).total.toFixed(2), left0: k => +parts(k, 1, 0, 1).total.toFixed(2),
    drink(frac) { G.v = V0 * (1 - frac) - G.clingV; if (G.v < 0) G.v = 0; dirty = true; ui(true); return cur().total; },
    // 自動プレイ：人の見つもりのずれ（sd）と手をはなすおくれ（lag 秒）を入れて、本物と同じ計算で飲む
    auto(lv, n, sd, lag, sd0) { const keep = sv.best.slice(), r = rng(sd0 || 7), gs = () => Math.sqrt(-2 * Math.log(r() + 1e-9)) * Math.cos(TAU * r()); R0 = rng((sd0 || 7) + 99); let win = 0; const res = []; for (let g = 0; g < n; g++) { G.mode = 'ch'; chStart(lv); for (let q = 0; q < 3; q++) { const s = soupG() * conc() / 100, aim = CH.target + (lv ? gs() * sd * s : 0); setHold(true); let guard = 0; while (cur().soup < aim && guard++ < 5000) step(1 / 100); for (let t = 0; t < Math.max(0, lag + gs() * 0.05); t += 0.01) step(1 / 100); setHold(false); for (let t = 0; t < 0.6; t += 0.01) step(1 / 100); chStop(); if (q < 2) { CH.i++; chRound(); } } const sum = CH.pts.reduce((a, b) => a + b, 0); res.push(sum); if (sum >= K.WIN) win++; } sv.best = keep; save(); setMode('eat'); return { win: win / n, avg: Math.round(res.reduce((a, b) => a + b, 0) / n), min: Math.min(...res), max: Math.max(...res) }; },
    get s() { const c = cur(); return { mode: G.mode, kind: kd().id, bites: G.bites, left: +(G.v / V0).toFixed(3), th: +(G.th * 180 / PI).toFixed(1), total: +c.total.toFixed(3), soup: +c.soup.toFixed(3), noodle: c.noodle, top: c.top, cling: +c.cling.toFixed(3), done: G.done, art: G.art, arts: sv.art.length, best: sv.best, oil: oil.length, merged: G.merged || 0, morning: +M.morning.toFixed(3), max: +M.max.toFixed(3), cMax: +M.cMax.toFixed(2), t: +L.t.toFixed(1), target: CH.target, pts: CH.pts, msg: $('rmMsg').textContent }; } };
})();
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
    js = (JS.replace("__CONST__", json.dumps(K, ensure_ascii=False)).replace("__KINDS__", json.dumps(KINDS, ensure_ascii=False)).replace("__LV__", json.dumps(LV, ensure_ascii=False)))
    body = body_html()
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
{STAGE}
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
    <h1>{H1}</h1>
    <p class="rm-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead">{esc(LEAD)}</p>
    <p class="rm-note" style="font-weight:400">{esc(NOTE)}</p>
  </div>
{body}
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

<script>{js}</script>
<script src="../../assets/share-counter.js?v=4"></script>
<script>ShareCounter.initSim({{ simId:'{SLUG}', badgeEl:document.getElementById('shareCount'), shareBtnIds:['shareBtn'] }});</script>
<script src="../../assets/lang-toggle.js?v=4"></script>
</body>
</html>
"""


if __name__ == "__main__":
    out = os.path.join(ROOT, "sims", SLUG, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    io.open(out, "w", encoding="utf-8", newline="\n").write(build())
    print("wrote", out)
