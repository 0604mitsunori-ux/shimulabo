# -*- coding: utf-8 -*-
"""太陽まで行ってみるシミュレーター（2026-12-04・リクエスト「太陽まで行ってみるシミュレーター」）
   sims/taiyou-made-iku/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_taiyou_made_iku.py
   ① 乗り物をえらんで太陽まで出発（通過点カードつき） ② 近づくと見え方・光・熱がどう変わるか ③ 着いたらどうなるか。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "taiyou-made-iku"
NAME = "太陽まで行ってみるシミュレーター"
CAT = "ふしぎ・現象"
TITLE = "太陽まで行ってみるシミュレーター｜歩くと何年？新幹線・光なら？近づくとどうなる？｜シミュラボ"
DESC = ("歩く・自転車・車・新幹線・旅客機・探査機・光で、地球から太陽まで行くと何日・何年かかるかをアニメーションで確かめるシミュレーター。"
        "ISS・月・金星・水星の通り道を通りすぎ、近づくと太陽の大きさや光と熱の強さがどう変わるか、着いたらどうなるかも見られます。")
OG_T = "太陽まで行ってみるシミュレーター"
OG_D = "歩いたら何年？新幹線なら？光なら？ 乗り物をえらんで太陽まで出発。近づくと太陽はどれだけ大きく、熱くなる？"
H1 = "太陽まで行ってみる<br>シミュレーター"
LEAD = ("乗り物をえらんで、地球から太陽まで出発しましょう。とちゅうで宇宙ステーションや月、金星と水星の通り道を通りすぎます。"
        "近づくと太陽がどれだけ大きく見えて、どれだけ熱くなるのか、着いたらどうなるのかも、たしかめられます。")
NOTE = ("💌 このシミュレーターは、リクエスト「太陽まで行ってみるシミュレーター」から作りました。"
        "乗り物はずっと同じ速さで、太陽に向かってまっすぐ進むものとして計算しています（本当の宇宙旅行は、もっとくふうが要ります。下の解説を見てください）。")

# ---------- 定数（JS と同じ値。本文の数字はここで計算して入れる） ----------
AU = 149597870.7           # 天文単位 km（IAU 2012 Resolution B2）
R_SUN = 695700.0           # 太陽の半径 km（IAU 2015 Resolution B3 の公称値）
T_EFF = 5772.0             # 太陽の有効温度 K（IAU 2015 B3 の公称値）
S0 = 1361.0                # 太陽定数（地球の位置での光と熱の強さ）W/m²（IAU 2015 B3 の公称値）
SIG = 5.670374419e-8       # シュテファン＝ボルツマン定数 W m⁻² K⁻⁴（CODATA 2018）
G_SUN = 274.0              # 太陽の表面の重力 m/s²（NASA Sun Fact Sheet）
G0 = 9.80665               # 標準重力加速度 m/s²
R_EARTH = 6378.1           # 地球の赤道半径 km（IAU 2015 B3）
C_KMS = 299792.458         # 光の速さ km/s（定義値）
MILE = 1.609344            # 1マイル km
ISS_KM = 400.0             # ISSの高さ（JAXA「運用高度約400km」）
MOON_KM = 384400.0         # 月までの平均距離 km（NASA Moon Fact Sheet の軌道長半径 0.3844×10⁶km）
VENUS_KM = 108.2e6         # 金星の太陽からの平均距離 km（NASA Planetary Fact Sheet）
MERCURY_KM = 57.9e6        # 水星の太陽からの平均距離 km（NASA Planetary Fact Sheet）
PK_SURF_MI = 3.8e6         # パーカー・ソーラー・プローブ最接近：太陽の表面から約380万マイル（NASA, 2024-12-24）
PK_MPH = 430000.0          # 同・最高速度 約43万マイル/時（NASA）
PK_KMH = PK_MPH * MILE
PK_D = R_SUN + PK_SURF_MI * MILE   # 最接近の場所の、太陽の中心からの距離 km
TRIP = AU - R_SUN          # 地球から太陽の表面（光球）までの距離 km（地球の半径は無視）

VEH = [  # key, 絵文字, 名前, 時速 km/h, 速さの説明
    ("walk", "🚶", "歩く", 4.8, "時速4.8km（1分で80m）"),
    ("bike", "🚲", "自転車", 15.0, "時速15km（めやす）"),
    ("car", "🚗", "車", 100.0, "時速100km（高速道路）"),
    ("shin", "🚄", "新幹線", 320.0, "時速320km（はやぶさ）"),
    ("plane", "✈️", "旅客機", 916.0, "時速916km（ボーイング787）"),
    ("probe", "🛰️", "探査機", PK_KMH, "時速約69万km（パーカー・ソーラー・プローブの最高速度）"),
    ("light", "✨", "光", C_KMS * 3600, "秒速29万9792km"),
]


def fmt_h(h):
    """時間（時間単位）→ 日本語"""
    s = h * 3600
    if s <= 0: return "0秒"
    if s < 0.1: return f"{s * 1000:.1f}ミリ秒"
    if s < 60: return f"{s:.1f}秒" if s < 10 else f"{round(s)}秒"
    if h < 1: return f"{int(s // 60)}分{int(round(s % 60))}秒"
    if h < 48: return f"{int(h)}時間{int(round(h % 1 * 60))}分"
    d = h / 24
    if d < 365.25: return f"{d:.1f}日" if d < 10 else f"{round(d)}日"
    y = d / 365.25
    return f"{y:.1f}年" if y < 100 else f"{round(y):,}年"


def plate_c(d):
    """太陽の中心から d km の場所の、黒い板の温度（℃）。T = (S ÷ σ)^(1/4)"""
    return (S0 * (AU / d) ** 2 / SIG) ** 0.25 - 273.15


def ang_ratio(d): return math.asin(R_SUN / d) / math.asin(R_SUN / AU)


def table_html():
    rows = ""
    for k, e, n, v, sp in VEH:
        rows += (f"<tr><td><b>{e} {n}</b></td><td>{sp}</td><td>{fmt_h(ISS_KM / v)}</td>"
                 f"<td>{fmt_h(MOON_KM / v)}</td><td><b>{fmt_h(TRIP / v)}</b></td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>乗り物</th><th>速さ</th><th>ISSの高さ（約400km）まで</th>'
            f'<th>月まで</th><th>太陽の表面まで</th></tr></thead><tbody>{rows}</tbody></table></div>')


def near_table():
    pts = [("地球の通り道", AU), ("金星の通り道", VENUS_KM), ("水星の通り道", MERCURY_KM),
           ("パーカー・ソーラー・プローブがいちばん近づいた所", PK_D), ("太陽の表面の、半径1つぶん上", 2 * R_SUN)]
    rows = ""
    for n, d in pts:
        rows += (f"<tr><td><b>{n}</b></td><td>約{d / 1e4:,.0f}万km</td><td>約{ang_ratio(d):.1f}倍</td>"
                 f"<td>約{(AU / d) ** 2:,.1f}倍</td><td>約{plate_c(d):,.0f}℃</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>場所</th><th>太陽の中心から</th><th>太陽の見かけの大きさ<br>（地球から見たときの何倍）</th>'
            f'<th>光と熱の強さ<br>（地球の何倍）</th><th>黒い板の温度<br>（めやす）</th></tr></thead><tbody>{rows}</tbody></table></div>')


WALK_Y = fmt_h(TRIP / 4.8)
SHIN_Y = fmt_h(TRIP / 320)
PLANE_Y = fmt_h(TRIP / 916)
PROBE_D = fmt_h(TRIP / PK_KMH)
LIGHT_SURF = TRIP / C_KMS
LIGHT_CENTER = AU / C_KMS
G_RATIO = G_SUN / G0
EARTHS = 2 * R_SUN / (2 * R_EARTH)


def ms(s): return f"{int(s // 60)}分{int(round(s % 60))}秒"


FAQ = [
    ("太陽まで歩いて行くと、何年かかりますか？",
     f"地球から太陽の表面までは約1億4890万km（{TRIP:,.0f}km）です。休まずに時速4.8km（1分で80m）で歩きつづけると、約{WALK_Y}かかります。"
     f"新幹線（時速320km）でも約{SHIN_Y}、旅客機（時速916km）でも約{PLANE_Y}かかります。"),
    ("光なら、太陽まで何分ですか？",
     f"光は1秒に約30万km進むので、太陽の表面まで約{ms(LIGHT_SURF)}です。よく聞く「約8分19秒」は、太陽の中心までの時間（{LIGHT_CENTER:.1f}秒）です。"
     "いま見えている太陽の光は、約8分前に太陽を出た光です。"),
    ("いちばん太陽に近づいた探査機は何ですか？",
     "NASAのパーカー・ソーラー・プローブです。2024年12月24日に、太陽の表面から約380万マイル（約610万km）まで近づき、"
     "そのとき時速約43万マイル（時速約69万km）という、人がつくった物でいちばん速い速さで飛びました。"),
    ("太陽に地面はありますか？",
     "ありません。太陽は、とても熱いガス（プラズマ）のかたまりで、立つことのできる地面はありません。"
     "わたしたちが「表面」とよんでいるのは、光が宇宙へ出てくる層（光球）のことです。"),
    ("太陽の表面と、まわりのコロナは、どちらが熱いですか？",
     "コロナのほうが熱いです。表面（光球）は約5500℃ですが、そのまわりのコロナは最高で約200万℃にもなります（NASA）。"
     "なぜ外がわのほうが熱いのかは、まだ完全には分かっていない、太陽の大きななぞの一つです。パーカー・ソーラー・プローブは、このなぞを調べるために飛んでいます。"),
    ("太陽に近づくと、なぜそんなに熱くなるのですか？",
     "太陽から出た光と熱は、四方八方に広がっていきます。距離が2倍になると、同じ光が4倍の広さに広がるので、1か所に当たる強さは4分の1になります（距離の2乗に反比例）。"
     "反対に、距離が半分になると強さは4倍、10分の1になると100倍になります。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "距離・速さ・かかる時間・見かけの大きさ・光と熱の強さは、下の「参考にした資料」の数字で計算しています。"
     "ただし、乗り物はずっと同じ速さで、太陽に向かってまっすぐ進むことにしています。本当は、地球も乗り物も太陽のまわりを回っているので、まっすぐには進めません。"
     "黒い板の温度は、空気のない宇宙で、裏から熱がにげない板を太陽に向けたときの計算で、めやすです。"),
]
REL = [("solar-system", "🪐", "太陽系シミュレーター"), ("tsuki-kyori-3d", "🌕", "地球と月の本当の距離 3D"),
       ("iss-doko", "🛰️", "ISSはいまどこ？"), ("hoshi-isshou", "⭐", "星の一生シミュレーター"),
       ("black-hole-ochiru", "🕳️", "ブラックホールに近づいたら・落ちたらシミュレーター")]

QUIZ = [
    ("問1　地球から太陽の表面まで、新幹線（時速320km）で行くと、だいたいどれくらい？",
     f"<b>約{SHIN_Y}</b>。1日24時間、休まず走りつづけた場合です。小学生が出発すると、着くころには60さいをこえています。"),
    ("問2　太陽までの距離が半分になると、光と熱の強さは何倍？",
     "<b>4倍</b>。強さは距離の2乗に反比例するので、2×2＝4倍です。距離が10分の1なら100倍になります。"),
    ("問3　太陽の直径は、地球が何個ならぶくらい？",
     f"<b>約109個</b>（{2 * R_SUN:,.0f}km ÷ {2 * R_EARTH:,.1f}km ＝ 約{EARTHS:.1f}）。中に入れるなら、地球が約130万個入ります（NASA）。"),
    ("問4　太陽の表面とコロナ、熱いのはどっち？",
     "<b>コロナ</b>。表面は約5500℃、コロナは最高で約200万℃です。外がわのほうが熱いのは、太陽の大きななぞです。"),
]

ARTICLE = f"""
<h2>このシミュレーターのしくみ</h2>
<p>地球から太陽の表面（光球）までの距離は、1天文単位（{AU:,.1f}km）から太陽の半径（{R_SUN:,.0f}km）を引いた<b>約{TRIP:,.0f}km</b>です。えらんだ乗り物が、この道のりを同じ速さでまっすぐ進むとして、かかる時間を「距離 ÷ 速さ」で計算しています。</p>
<ul>
<li><b>おまかせ早送り</b>：どの乗り物でも、約30秒で太陽に着くように早送りします（通過点では、カードを読めるように少し止まります）。近いところ（ISSや月）をゆっくり、遠いところを速く進めるので、画面の右上に「1秒で〇〇」と、いまの早送りの速さを出しています。</li>
<li><b>1秒で1時間／1日／1年／100年</b>：画面の1秒を、乗り物の中の1時間・1日・1年・100年として進めます。</li>
<li>下の道のりのめもりは、近いところを広げてかいています（等間隔ではありません）。指でなぞると、好きな場所に動かせます。</li>
</ul>

<h2>乗り物ごとの、かかる時間</h2>
<p>休まずに、ずっと同じ速さで進んだ場合です（Pythonで計算）。</p>
{table_html()}
<p>探査機の速さは、パーカー・ソーラー・プローブが太陽にいちばん近づいたときの、いちばん速い速さです。じっさいの探査機は、出発してからずっとこの速さで飛ぶわけではありません。パーカー・ソーラー・プローブは2018年8月12日に打ち上げられ、金星のそばを何度も通って少しずつ太陽に近づき、2024年12月24日に、いちばん近い所まで行きました。</p>

<h2>近づくと、どうなる？</h2>
<p>太陽に近づくと、空に見える太陽はどんどん大きくなり、光と熱も強くなります。</p>
<ul>
<li><b>見かけの大きさ</b>：太陽が空にしめる角度（視直径）で計算しています。地球からは約{2 * math.degrees(math.asin(R_SUN / AU)):.2f}度で、距離が半分になると、ほぼ2倍になります。</li>
<li><b>光と熱の強さ</b>：地球の位置での強さ（太陽定数）を{S0:,.0f}W/m²（1平方メートルあたり{S0:,.0f}ワット）として、距離の2乗に反比例させています。式は「強さ ＝ {S0:,.0f} ×（1天文単位 ÷ 太陽の中心からの距離）²」です。</li>
<li><b>黒い板の温度（めやす）</b>：空気のない宇宙で、太陽に向けた黒い板が、受けた熱と同じだけの熱を光（赤外線）として出して落ちつく温度です。式は「温度（K）＝（強さ ÷ σ）の4乗根」、℃にするには273.15を引きます。σ（シュテファン＝ボルツマン定数）は5.670374419×10⁻⁸ W/(m²·K⁴)です。板の裏からは熱がにげないことにしています。</li>
</ul>
{near_table()}
<p>表面のすぐ近くでは、黒い板の温度は太陽の表面の温度（{T_EFF:,.0f}K＝約{T_EFF - 273.15:,.0f}℃）に近づきます。パーカー・ソーラー・プローブは、太陽に向いた側に熱をさえぎる盾（ヒートシールド）をつけ、表面を白くして光をはね返すことで、中の機械を守っています。</p>

<h2>着いたら、どうなる？</h2>
<ul>
<li><b>地面はない</b>：太陽は、とても熱いガス（プラズマ）のかたまりです。立てる地面はありません。「表面」とよぶ光球は、光が宇宙へ出てくる層のことです。</li>
<li><b>表面の温度</b>：{T_EFF:,.0f}K（約{T_EFF - 273.15:,.0f}℃）。いちばん熱い中心（核）は約1500万℃です（NASA）。</li>
<li><b>コロナは表面より熱い</b>：太陽のまわりのうすいガス（コロナ）は、最高で約200万℃にもなります（NASA）。外がわのほうが熱い理由は、まだ研究されています。</li>
<li><b>重力は地球の約{G_RATIO:.1f}倍</b>：太陽の表面の重力は{G_SUN:.1f}m/s²で、地球（{G0}m/s²）の約{G_RATIO:.1f}倍です。体重計にのると、地球の約{G_RATIO:.0f}倍の数字が出ることになります。</li>
<li><b>大きさ</b>：太陽の直径は約{2 * R_SUN:,.0f}kmで、地球（赤道の直径 約{2 * R_EARTH:,.0f}km）が約{EARTHS:.0f}個ならびます。中に入れるなら、地球が約130万個入ります（NASA）。</li>
</ul>

<h2>本当に太陽へ行くのは、むずかしい</h2>
<p>このシミュレーターでは、まっすぐ太陽に向かって進んでいますが、本当の宇宙旅行はそうはいきません。地球は太陽のまわりを回っているので、地球から出発したものは、はじめから太陽のまわりを回る向きの速さを持っています。太陽に近づくには、この速さを打ち消さなければならず、たくさんのエネルギーが要ります。パーカー・ソーラー・プローブが金星のそばを何度も通ったのは、金星の重力を使ってブレーキをかけ、少しずつ太陽に近づくためです。</p>

<h2>たしかめクイズ</h2>
<div class="ty-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>乗り物は、出発から到着まで同じ速さで、休まずに、太陽に向かってまっすぐ進みます。地球や惑星が動くこと、太陽の重力で速くなることは入れていません。</li>
<li>金星・水星の「通り道」は、太陽からの平均の距離の場所です。そのとき金星や水星がそこにいるとはかぎりません。</li>
<li>自転車の時速15kmは、ふつうに走るときのめやすです。車は高速道路の速さ（時速100km）にしています。</li>
<li>黒い板の温度は、空気のない宇宙で、裏から熱がにげない板を太陽に向けたときの計算です（めやす）。地上では空気や風があるので、ここまで熱くなりません。</li>
<li>アニメーションの絵（太陽のつぶつぶ・乗り物の大きさ）は、ふんいきを伝えるための表現です。太陽の大きさだけは、見かけの大きさの計算に合わせています。</li>
</ul>
"""

REFS = [
    "IAU (2012) Resolution B2「天文単位の再定義」（1天文単位＝149,597,870,700m）",
    "Prša, A. et al. (2016) “Nominal values for selected solar and planetary quantities: IAU 2015 Resolution B3” https://arxiv.org/abs/1605.09788 （太陽の半径 6.957×10⁸m、太陽定数 1361W/m²、有効温度 5772K、地球の赤道半径 6.3781×10⁶m）",
    "NASA Goddard “Sun Fact Sheet” https://nssdc.gsfc.nasa.gov/planetary/factsheet/sunfact.html （表面の重力 274.0m/s²、半径 695,700km）",
    "NASA Goddard “Planetary Fact Sheet” https://nssdc.gsfc.nasa.gov/planetary/factsheet/ （太陽からの距離：水星 57.9×10⁶km、金星 108.2×10⁶km）／“Moon Fact Sheet” https://nssdc.gsfc.nasa.gov/planetary/factsheet/moonfact.html （月の軌道長半径 0.3844×10⁶km）",
    "NASA Science “NASA’s Parker Solar Probe Makes History With Closest Pass to Sun” https://science.nasa.gov/science-research/heliophysics/nasas-parker-solar-probe-makes-history-with-closest-pass-to-sun/ （2024年12月24日、表面から約380万マイル、時速約43万マイル、2018年8月12日打ち上げ）",
    "NASA Science “Sun: Facts” https://science.nasa.gov/sun/facts/ （表面 約5500℃、コロナ 最高約200万℃、中心 約1500万℃、地面のないプラズマのかたまり、地球130万個ぶんの体積）",
    "JAXA 有人宇宙技術部門「国際宇宙ステーション（ISS）とは」https://humans-in-space.jaxa.jp/iss/about/ （運用高度 約400km）",
    "NIST “SI Units – Length”（光の速さ 299,792,458m/s・定義値）／CODATA 2018（シュテファン＝ボルツマン定数 5.670374419×10⁻⁸ W m⁻² K⁻⁴）",
    "JR東日本「E5系 はやぶさ」（東京〜盛岡間の最高速度 320km/h）・JAL「ボーイング787-8」機材紹介（巡航速度 916km/h）",
    "不動産の表示に関する公正競争規約施行規則（徒歩の所要時間は道路距離80mにつき1分＝時速4.8km）／道路交通法施行令 第27条（高速自動車国道の最高速度 100km/h）。自転車の時速15kmは、このページで決めためやすです。",
]

STAGE = r"""
<style>
.panel h2.ty-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.ty-h:first-child{margin-top:0}
.ty-seg{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:6px;margin-bottom:12px}
.ty-seg button{border:1.5px solid var(--line);background:#fff;border-radius:14px;padding:8px 2px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink);line-height:1.3;min-height:58px}
.ty-seg button .e{display:block;font-size:22px;line-height:1.2}
.ty-seg button.on{background:#7c2d12;border-color:#7c2d12;color:#fff}
#tyWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #1e293b;background:#05060f}
#tyMain{display:block;width:100%;aspect-ratio:16/10;touch-action:pan-y}
#tyRoute{display:block;width:100%;height:96px;touch-action:pan-y;cursor:pointer;border-top:1px solid #1e293b}
#tyWrap:fullscreen{display:flex;flex-direction:column;border-radius:0;border:0}
#tyWrap:fullscreen #tyMain{flex:1;aspect-ratio:auto;min-height:0}
.ty-ov{position:absolute;right:10px;top:10px;display:flex;gap:6px}
.ty-ov button{border:0;border-radius:999px;background:rgba(30,41,59,.85);color:#fff;font:inherit;font-weight:800;font-size:12.5px;padding:9px 13px;cursor:pointer;min-height:38px}
.ty-card{position:absolute;left:50%;top:70px;transform:translateX(-50%);width:min(440px,88%);background:rgba(255,251,235,.96);color:#431407;border-radius:14px;padding:10px 14px;font-size:13.5px;line-height:1.6;box-shadow:0 8px 24px rgba(0,0,0,.35);pointer-events:none;opacity:0;transition:opacity .35s}
.ty-card.show{opacity:1}
.ty-card b{display:block;font-size:14.5px;color:#9a3412}
.ty-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.ty-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.ty-ctrl .btn{width:auto;padding:12px 20px;min-height:46px}
.ty-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.ty-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:9px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px}
.ty-chips button.on{background:#fff7ed;border-color:#ea580c;color:#9a3412}
.ty-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px}
.ty-sum{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:12px}
.ty-sum div{background:#fff7ed;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.ty-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.ty-sum b{display:block;font-size:16.5px;color:#9a3412;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.ty-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.ty-log{list-style:none;margin:12px 0 0;padding:0;display:grid;gap:4px}
.ty-log li{display:flex;justify-content:space-between;gap:8px;font-size:13px;padding:7px 10px;border-radius:10px;background:#f8fafc;color:var(--ink-2)}
.ty-log li.ok{background:#fef3c7;color:#78350f;font-weight:700}
.ty-log li span:last-child{font-variant-numeric:tabular-nums;white-space:nowrap}
.ty-note{font-size:13.5px;color:var(--ink);background:#fff7ed;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700}
#tySky{display:block;width:100%;aspect-ratio:16/9;border-radius:14px;touch-action:pan-y;cursor:ew-resize;background:#05060f}
#tyBig{display:block;width:100%;aspect-ratio:16/10;border-radius:14px;background:#0b1020}
.ty-facts{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin-top:12px}
.ty-facts div{background:#f8fafc;border:1px solid var(--line);border-radius:12px;padding:10px 12px;font-size:13.5px;line-height:1.65}
.ty-facts b{display:block;color:#9a3412;font-size:14.5px}
.ty-formula{font-size:12.5px;color:var(--ink-2);margin:8px 0 0;line-height:1.7}
.article .seo-refs li{overflow-wrap:anywhere}
#tyD,#tyW{margin:0;display:block}
.ty-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.ty-quiz summary{cursor:pointer;font-weight:700}
.ty-quiz p{margin:8px 0 2px}
@media (max-width:760px){.ty-seg{grid-template-columns:repeat(4,minmax(0,1fr))}}
@media (max-width:640px){#tyMain{aspect-ratio:4/3}.ty-sum{grid-template-columns:repeat(2,minmax(0,1fr))}.ty-facts{grid-template-columns:1fr}.ty-seg button{font-size:12px}.ty-sum b{font-size:15px}#tySky{aspect-ratio:4/3}#tyBig{aspect-ratio:1/1}.ty-card{font-size:12.5px;top:66px}.ty-ctrl .btn{padding:12px 16px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="ty-h">① 乗り物をえらんで出発</h2>
    <div class="ty-seg" id="tyVeh"></div>
    <div id="tyWrap">
      <canvas id="tyMain" aria-label="太陽に向かって進むようす。太陽は近づくほど大きく見えます"></canvas>
      <canvas id="tyRoute" aria-label="地球から太陽までの道のりと、とちゅうの通過点"></canvas>
      <div class="ty-ov"><button type="button" id="tyFs">⛶ 全画面</button></div>
      <div class="ty-card" id="tyCard"></div>
    </div>
    <p class="ty-hint">👆 下の道のりのバーを指でなぞると、好きな場所まで動かせます。</p>
    <div class="ty-ctrl">
      <button class="btn btn-primary" id="tyGo" type="button">🚀 出発！</button>
      <button class="btn btn-ghost" id="tyBack" type="button">↩ 地球にもどる</button>
    </div>
    <div class="ty-chips" id="tyRate"><span class="ty-lab">⏩ 早送り</span>
      <button type="button" data-r="auto">おまかせ（約30秒）</button><button type="button" data-r="hour">1秒で1時間</button><button type="button" data-r="day">1秒で1日</button><button type="button" data-r="year">1秒で1年</button><button type="button" data-r="century">1秒で100年</button>
    </div>
    <div class="ty-sum">
      <div><span>乗り物の速さ</span><b id="tySp"></b><small id="tySpS"></small></div>
      <div><span>出発してから</span><b id="tyEl"></b><small id="tyElS"></small></div>
      <div><span>太陽の表面まで あと</span><b id="tyLeft"></b><small id="tyLeftS"></small></div>
      <div><span>着くまでの時間（全部で）</span><b id="tyTot"></b><small id="tyTotS"></small></div>
      <div><span>空の太陽の大きさ</span><b id="tySz"></b><small>地球から見たときとくらべて</small></div>
      <div><span>早送りの速さ</span><b id="tyRt"></b><small id="tyRtS"></small></div>
    </div>
    <ul class="ty-log" id="tyLog"></ul>
    <p class="ty-note" id="tyNote"></p>

    <h2 class="ty-h">② 近づくとどうなる？</h2>
    <canvas id="tySky" aria-label="その場所から見た太陽の大きさと、黒い板の温度"></canvas>
    <p class="ty-hint">👆 絵を左右になぞるか、スライダーで太陽までの距離を変えられます（右へなぞると近づきます）。</p>
    <div class="field" style="margin-top:6px"><label>☀ 太陽の中心からの距離 <span class="hint">（<b id="tyDV"></b>）</span></label><input type="range" id="tyD" min="0" max="1000" step="1" value="0" aria-label="太陽の中心からの距離"></div>
    <div class="ty-chips" id="tyDP">
      <button type="button" data-d="earth">🌍 地球</button><button type="button" data-d="venus">金星の通り道</button><button type="button" data-d="mercury">水星の通り道</button><button type="button" data-d="parker">🛰 探査機の最接近</button><button type="button" data-d="near">表面のすぐそば</button>
    </div>
    <div class="ty-sum">
      <div><span>空に見える太陽の大きさ</span><b id="tyAng"></b><small id="tyAngS"></small></div>
      <div><span>光と熱の強さ</span><b id="tyFx"></b><small id="tyFxS"></small></div>
      <div><span>日なたの黒い板の温度（めやす）</span><b id="tyPl"></b><small id="tyPlS"></small></div>
    </div>
    <p class="ty-note" id="tySkyNote"></p>
    <p class="ty-formula">計算のしかた：光と熱の強さ ＝ 1361W/m² ×（1天文単位 ÷ 距離）²。黒い板の温度（K）＝（強さ ÷ σ）の4乗根、σ＝5.670374419×10⁻⁸。空気のない宇宙で、裏から熱がにげない板を太陽に向けたときのめやすです。</p>

    <h2 class="ty-h">③ 着いたらどうなる？</h2>
    <canvas id="tyBig" aria-label="太陽の中のつくりと、地球との大きさくらべ"></canvas>
    <div class="ty-facts">
      <div><b>🌫 地面はありません</b>太陽はとても熱いガス（プラズマ）のかたまり。「表面」は、光が宇宙へ出てくる層（光球）のことです。</div>
      <div><b>🌡 表面は 5772K（約5500℃）</b>中心（核）は約1500万℃。まわりのコロナは最高で約200万℃と、表面よりずっと熱いのがなぞです。</div>
      <div><b>⚖ 重力は地球の約27.9倍</b><span id="tyWt"></span><div class="field" style="margin:6px 0 0;padding:0;border:0;background:none"><input type="range" id="tyW" min="15" max="80" step="1" value="30" aria-label="体重"></div></div>
      <div><b>🌍 地球が約109個ならぶ</b>太陽の直径は約139万km。地球（直径 約1万2756km）が約109個ならび、中に入れるなら約130万個入ります。</div>
    </div>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
(() => {
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

  // ---------- 定数（出どころは記事の「参考にした資料」） ----------
  const AU = 149597870.7, RS = 695700, RE = 6378.1, S0 = 1361, SIG = 5.670374419e-8, GSUN = 274.0, G0 = 9.80665, MI = 1.609344;
  const TRIP = AU - RS, PK_KMH = 430000 * MI, PK_D = RS + 3.8e6 * MI, ANG_E = Math.asin(RS / AU);
  const VEH = {
    walk: { e: '🚶', n: '歩く', v: 4.8, flip: true, s: '時速4.8km', ss: '1分で80m歩く速さ' },
    bike: { e: '🚲', n: '自転車', v: 15, flip: true, s: '時速15km', ss: 'ふつうに走るときのめやす' },
    car: { e: '🚗', n: '車', v: 100, flip: true, s: '時速100km', ss: '高速道路の速さ' },
    shin: { e: '🚄', n: '新幹線', v: 320, flip: true, s: '時速320km', ss: '東北新幹線「はやぶさ」の最高速度' },
    plane: { e: '✈️', n: '旅客機', v: 916, flip: false, s: '時速916km', ss: 'ボーイング787の巡航速度' },
    probe: { e: '🛰️', n: '探査機', v: PK_KMH, flip: false, s: '時速約69万km', ss: 'パーカー・ソーラー・プローブの最高速度（秒速約192km）' },
    light: { e: '✨', n: '光', v: 299792.458 * 3600, flip: false, s: '秒速29万9792km', ss: '1秒で約30万km進む、宇宙でいちばん速い速さ' },
  };
  const VK = Object.keys(VEH);
  const WP = [
    { k: 'iss', km: 400, e: '🛰', bar: 'ISS', name: 'ISS（国際宇宙ステーション）の高さ', t: '国際宇宙ステーション（ISS）の高さ、約400kmです。ISSはこの高さで、地球のまわりを回っています。太陽までの道のりの、まだ入り口です。' },
    { k: 'moon', km: 384400, e: '🌙', bar: '月', name: '月のきょり', t: '月と同じきょり（約38万4400km）まで来ました。それでも、太陽までの道のりの約0.26%です。' },
    { k: 'venus', km: AU - 108.2e6, e: '🟡', bar: '金星の通り道', bs: '金星', name: '金星の通り道', t: '金星の通り道（太陽から約1億820万km）です。ここでは、光と熱の強さが地球の約1.9倍になります。' },
    { k: 'mercury', km: AU - 57.9e6, e: '🟤', bar: '水星の通り道', bs: '水星', name: '水星の通り道', t: '水星の通り道（太陽から約5790万km）です。光と熱は地球の約6.7倍。空の太陽は、地球から見るより約2.6倍大きく見えます。' },
    { k: 'parker', km: AU - PK_D, e: '🛰', bar: '探査機の最接近', bs: '最接近', name: '探査機がいちばん近づいた所', t: 'パーカー・ソーラー・プローブが2024年12月24日に通った場所（太陽の表面から約610万km）です。人がつくった物で、いちばん太陽に近づいた所です。' },
    { k: 'sun', km: TRIP, e: '☀️', bar: '太陽', name: '太陽の表面（光球）', t: '太陽の表面（光球）に着きました！ ここには地面はなく、とても熱いガスがうずまいています。③で、着いたらどうなるかを見てみましょう。' },
  ];
  const RATES = { hour: 1, day: 24, year: 365.25 * 24, century: 36525 * 24 };
  const RATE_T = { hour: '1時間', day: '1日', year: '1年', century: '100年' };
  const AUTO_SEC = 24, LMAX = Math.log10(1 + TRIP / 10);
  const DPRE = { earth: AU, venus: 108.2e6, mercury: 57.9e6, parker: PK_D, near: RS * 1.05 };
  const D_MIN = RS * 1.02, D_MAX = AU;

  const st = { v: 'shin', km: 0, run: false, rate: 'auto', hold: 0, passed: {}, log: {}, d: AU, w: 30, rateNow: 0, arrived: false };
  let T = 0, card = { until: -1, html: '' }, dirty = true;

  // ---------- 数字の書き方 ----------
  const loc = v => Math.round(v).toLocaleString('ja-JP');
  function fmtH(h) {
    const s = h * 3600;
    if (s <= 0) return '0秒';
    if (s < .1) return (s * 1000).toFixed(1) + 'ミリ秒';
    if (s < 60) return s < 10 ? s.toFixed(1) + '秒' : Math.round(s) + '秒';
    if (h < 1) return Math.floor(s / 60) + '分' + Math.round(s % 60) + '秒';
    if (h < 48) return Math.floor(h) + '時間' + Math.round(h % 1 * 60) + '分';
    const d = h / 24;
    if (d < 365.25) return d < 10 ? d.toFixed(1) + '日' : Math.round(d) + '日';
    const y = d / 365.25;
    if (y < 100) return y.toFixed(1) + '年';
    return loc(y) + '年';
  }
  function kmJ(km) {
    if (km < 1e4) return loc(km) + 'km';
    const man = Math.round(km / 1e4); if (man < 1e4) return loc(man) + '万km';
    const oku = Math.floor(man / 1e4), r = man % 1e4; return oku + '億' + (r ? r + '万' : '') + 'km';
  }
  const bai = v => v < 10 ? v.toFixed(1) + '倍' : v < 1000 ? Math.round(v) + '倍' : loc(v) + '倍';
  const angR = d => Math.asin(RS / d) / ANG_E;
  const flux = d => S0 * (AU / d) * (AU / d);
  const plateC = d => Math.pow(flux(d) / SIG, .25) - 273.15;
  const X = km => .5 * Math.log10(1 + km / 10) / LMAX + .5 * km / TRIP;      // 道のりのバーの位置（0〜1）
  function invX(p) { if (p <= 0) return 0; if (p >= 1) return TRIP; let lo = 0, hi = TRIP; for (let i = 0; i < 64; i++) { const m = (lo + hi) / 2; if (X(m) < p) lo = m; else hi = m; } return (lo + hi) / 2; }
  const hoursAt = km => km / VEH[st.v].v;

  // ---------- キャンバス ----------
  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1);
    const pw = Math.round(w * d), ph = Math.round(h * d);
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    return [w, h, d];
  }
  const cv = $('tyMain'), ctx = cv.getContext('2d'), rc = $('tyRoute'), rcx = rc.getContext('2d');
  const sk = $('tySky'), skx = sk.getContext('2d'), bg = $('tyBig'), bgx = bg.getContext('2d');
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  const EFONT = '"Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif';
  function pill(c, W, Hh, text, x, y, align, col, size) {
    c.font = `700 ${size || 12}px ${FONT}`; c.textBaseline = 'middle';
    const tw = c.measureText(text).width, w = tw + 14, hh = (size || 12) + 9, x0 = clamp(align === 'c' ? x - w / 2 : align === 'r' ? x - w : x, 3, W - w - 3), y0 = clamp(y - hh / 2, 3, Hh - hh - 3);
    c.fillStyle = 'rgba(4,6,16,.72)'; c.beginPath(); c.roundRect ? c.roundRect(x0, y0, w, hh, hh / 2) : c.rect(x0, y0, w, hh); c.fill();
    c.fillStyle = col || '#e2e8f0'; c.textAlign = 'left'; c.fillText(text, x0 + 7, y0 + hh / 2 + .5);
  }
  // 太陽のつぶつぶ（粒状斑）の位置
  const GRAN = []; { const R = rng(7); for (let i = 0; i < 260; i++) { const a = R() * 6.2832, r = Math.sqrt(R()); GRAN.push({ x: Math.cos(a) * r, y: Math.sin(a) * r, s: .015 + R() * .03, p: R() * 6.28 }); } }
  // 太陽の円をかく（中心 x,y・半径 r）。r が画面より大きいときも、見えるところだけかく
  function drawSun(c, W, Hh, x, y, r, glowK) {
    const big = Math.hypot(W, Hh);
    const gR = r * (glowK || 2.6) + 18, g = c.createRadialGradient(x, y, r * .9, x, y, gR);
    g.addColorStop(0, 'rgba(255,200,90,.55)'); g.addColorStop(.35, 'rgba(255,150,40,.18)'); g.addColorStop(1, 'rgba(255,120,20,0)');
    c.fillStyle = g; c.beginPath(); c.arc(x, y, gR, 0, 6.3); c.fill();
    const d = c.createRadialGradient(x, y, 0, x, y, r);
    d.addColorStop(0, '#fffbe8'); d.addColorStop(.55, '#ffe08a'); d.addColorStop(.85, '#ffb340'); d.addColorStop(1, '#f07a12');
    c.fillStyle = d; c.beginPath(); c.arc(x, y, r, 0, 6.3); c.fill();
    if (r > 50) {
      c.save(); c.beginPath(); c.arc(x, y, r, 0, 6.3); c.clip(); c.globalAlpha = clamp((r - 50) / 120, 0, .5);
      const n = Math.min(GRAN.length, Math.round(r / 2));
      for (let i = 0; i < n; i++) {
        const q = GRAN[i], px = x + q.x * r, py = y + q.y * r, s = Math.max(3, q.s * r * (.8 + .2 * Math.sin(T * 1.3 + q.p)));
        if (px < -s || py < -s || px > W + s || py > Hh + s || s > big) continue;
        c.fillStyle = i % 3 ? 'rgba(255,240,190,.8)' : 'rgba(225,110,20,.7)'; c.beginPath(); c.arc(px, py, s, 0, 6.3); c.fill();
      }
      c.restore();
    }
  }
  // 太陽が画面いっぱいのとき：表面（光球）のつぶつぶ模様を、画面の大きさに合わせてかく
  function drawSurface(c, W, Hh, x, y, r) {
    const g = c.createRadialGradient(x, y, 0, x, y, Math.hypot(W, Hh));
    g.addColorStop(0, '#ffd36b'); g.addColorStop(1, '#f08a1c'); c.fillStyle = g; c.fillRect(0, 0, W, Hh);
    const cs = 26, R = rng(21);
    for (let gy = -1; gy * cs < Hh + cs; gy++) for (let gx = -1; gx * cs < W + cs; gx++) {
      const px = gx * cs + R() * cs, py = gy * cs + R() * cs, s = cs * (.32 + R() * .22) * (1 + .08 * Math.sin(T * 1.7 + gx * 1.3 + gy));
      const gg = c.createRadialGradient(px, py, 0, px, py, s); gg.addColorStop(0, 'rgba(255,246,200,.75)'); gg.addColorStop(.7, 'rgba(255,205,110,.35)'); gg.addColorStop(1, 'rgba(200,90,10,0)');
      c.fillStyle = gg; c.beginPath(); c.arc(px, py, s, 0, 6.3); c.fill();
    }
  }
  function drawEmoji(c, e, x, y, size, flip) {
    c.save(); c.translate(x, y); if (flip) c.scale(-1, 1);
    c.font = `${size}px ${EFONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(e, 0, 0); c.restore();
  }

  // ---------- ① 宇宙を進む絵 ----------
  const STARS = []; { const R = rng(3); for (let i = 0; i < 240; i++) STARS.push({ a: R() * 6.2832, r: R(), s: .6 + R() * 1.4, c: R() < .2 ? '#ffe2b8' : R() < .4 ? '#c7d8ff' : '#fff' }); }
  let W = 600, Hh = 375;
  function drawMain() {
    const [w, h, d] = fit(cv); W = w; Hh = h; const c = ctx; c.setTransform(d, 0, 0, d, 0, 0);
    const dS = AU - st.km, near = 1 - clamp(Math.log10(dS / RS) / Math.log10(AU / RS), 0, 1);
    const b = c.createLinearGradient(0, 0, w, 0); b.addColorStop(0, '#05060f'); b.addColorStop(1, `rgb(${Math.round(8 + 50 * near)},${Math.round(8 + 18 * near)},${Math.round(20 - 8 * near)})`);
    c.fillStyle = b; c.fillRect(0, 0, w, h);
    const sx = w * .64, sy = h * .44, r0 = Math.min(w, h) * .022, r = r0 * angR(dS);
    // 星（進んでいるときは外へ流れる）
    const flow = st.run ? 1 : .05, maxR = Math.hypot(w, h) * .6;
    c.fillStyle = '#fff';
    for (const s of STARS) {
      s.r += flow * .004 * (.3 + s.r) * (s.s); if (s.r > 1) s.r = .02;
      const rr = s.r * maxR, px = sx + Math.cos(s.a) * rr, py = sy + Math.sin(s.a) * rr;
      if (rr < r + 4) continue;
      c.globalAlpha = clamp(s.r * 2, .15, .9) * (1 - near * .6); c.fillStyle = s.c;
      if (st.run && flow > .5) { c.strokeStyle = s.c; c.lineWidth = s.s * .8; c.beginPath(); c.moveTo(px, py); c.lineTo(px - Math.cos(s.a) * 6 * s.r, py - Math.sin(s.a) * 6 * s.r); c.stroke(); }
      else c.fillRect(px - s.s / 2, py - s.s / 2, s.s, s.s);
    }
    c.globalAlpha = 1;
    if (r > Math.hypot(w, h)) drawSurface(c, w, h, sx, sy, r); else drawSun(c, w, h, sx, sy, Math.max(r, 3), r > 200 ? 1.25 : 2.6);
    if (r < 12) { c.strokeStyle = 'rgba(253,230,138,.55)'; c.lineWidth = 1; c.beginPath(); c.arc(sx, sy, r + 9, 0, 6.3); c.stroke(); }
    // うしろの地球（小窓）
    const ex = 46, ey = h - 46, er = 34;
    c.save(); c.beginPath(); c.arc(ex, ey, er, 0, 6.3); c.fillStyle = 'rgba(2,6,23,.92)'; c.fill(); c.strokeStyle = 'rgba(148,163,184,.6)'; c.lineWidth = 1.2; c.stroke(); c.clip();
    const eR = Math.max(1.3, 26 * (RE + 400) / (RE + st.km));
    const eg = c.createRadialGradient(ex - eR * .3, ey - eR * .3, 0, ex, ey, eR); eg.addColorStop(0, '#93c5fd'); eg.addColorStop(.7, '#2563eb'); eg.addColorStop(1, '#1e3a8a');
    c.fillStyle = eg; c.beginPath(); c.arc(ex, ey, eR, 0, 6.3); c.fill();
    if (eR > 8) { c.fillStyle = 'rgba(74,222,128,.75)'; c.beginPath(); c.ellipse(ex - eR * .25, ey - eR * .1, eR * .32, eR * .2, .5, 0, 6.3); c.fill(); c.beginPath(); c.ellipse(ex + eR * .3, ey + eR * .3, eR * .2, eR * .14, -.3, 0, 6.3); c.fill(); }
    c.restore();
    c.font = `700 10.5px ${FONT}`; c.fillStyle = '#cbd5e1'; c.textAlign = 'center'; c.textBaseline = 'bottom'; c.fillText('うしろの地球', ex, ey - er - 3);
    // 乗り物
    const V = VEH[st.v], vx = w * .22, vy = h * .5 + Math.sin(T * 2.2) * (st.run ? 3 : 1.5), es = clamp(w * .07, 30, 52);
    if (st.run) { c.strokeStyle = 'rgba(253,230,138,.5)'; c.lineWidth = 2; for (let i = 0; i < 3; i++) { const yy = vy - 8 + i * 8, L = 18 + 10 * Math.sin(T * 9 + i); c.beginPath(); c.moveTo(vx - es * .6, yy); c.lineTo(vx - es * .6 - L, yy); c.stroke(); } }
    drawEmoji(c, V.e, vx, vy, es, V.flip);
    // 文字
    const nar = w < 520;
    pill(c, w, h, nar ? `☀ あと ${kmJ(TRIP - st.km)}` : `☀ 太陽の表面まで あと ${kmJ(TRIP - st.km)}`, 10, 22, 'l', '#fde68a', 12.5);
    pill(c, w, h, nar ? `⏱ ${fmtH(hoursAt(st.km))}` : `⏱ ${V.n}で出発してから ${fmtH(hoursAt(st.km))}`, 10, 48, 'l', '#e2e8f0', 12.5);
    if (r < h * .6) pill(c, w, h, nar ? `見かけの大きさ ${bai(angR(dS))}` : `太陽の見かけの大きさ：地球から見た ${bai(angR(dS))}`, nar ? Math.max(sx, w - 80) : sx, Math.min(h - 40, sy + r + 26), 'c', '#fed7aa', 11.5);
    if (st.run) pill(c, w, h, '⏩ ' + rateText(), w - 10, h - 18, 'r', '#bae6fd', 11);
  }
  function rateText() { if (st.rate === 'auto' && !st.run) return 'おまかせ'; return st.rate === 'auto' ? '1秒で約' + fmtH(Math.max(st.rateNow, 1 / 3600)) : '1秒で' + RATE_T[st.rate]; }

  // ---------- 道のりのバー ----------
  const PAD = 18;
  function drawRoute() {
    const [w, h, d] = fit(rc), c = rcx; c.setTransform(d, 0, 0, d, 0, 0);
    c.fillStyle = '#0b1020'; c.fillRect(0, 0, w, h);
    const x0 = PAD, x1 = w - PAD, y = h * .5, px = km => x0 + (x1 - x0) * X(km);
    const g = c.createLinearGradient(x0, 0, x1, 0); g.addColorStop(0, '#3b82f6'); g.addColorStop(.7, '#f59e0b'); g.addColorStop(1, '#ef4444');
    c.strokeStyle = 'rgba(148,163,184,.35)'; c.lineWidth = 6; c.lineCap = 'round'; c.beginPath(); c.moveTo(x0, y); c.lineTo(x1, y); c.stroke();
    c.strokeStyle = g; c.beginPath(); c.moveTo(x0, y); c.lineTo(px(st.km), y); c.stroke();
    c.fillStyle = '#60a5fa'; c.beginPath(); c.arc(x0, y, 7, 0, 6.3); c.fill();
    c.font = `700 11px ${FONT}`; c.textBaseline = 'middle';
    const lab = [['地球', 0, 1, 'l']].concat(WP.map((p, i) => [w < 520 && p.bs ? p.bs : p.bar, p.km, i % 2 ? 1 : -1, p.k === 'sun' ? 'r' : p.k === 'parker' ? 'r' : 'c']));
    lab[0][2] = 1;
    for (const [t, km, side, al] of lab) {
      const xx = px(km), ok = km > 0 && st.km >= km;
      if (km > 0) { c.fillStyle = ok ? '#fde68a' : '#94a3b8'; c.beginPath(); c.arc(xx, y, ok ? 4.5 : 3.5, 0, 6.3); c.fill(); }
      c.fillStyle = ok || km === 0 ? '#fde68a' : '#cbd5e1';
      const tw = c.measureText(t).width; let tx = al === 'l' ? xx - 4 : al === 'r' ? xx - tw + 4 : xx - tw / 2; tx = clamp(tx, 3, w - tw - 3);
      c.textAlign = 'left'; c.fillText(t, tx, y + side * 27);
      c.strokeStyle = 'rgba(148,163,184,.4)'; c.lineWidth = 1; c.beginPath(); c.moveTo(xx, y + side * 8); c.lineTo(xx, y + side * 19); c.stroke();
    }
    drawEmoji(c, VEH[st.v].e, clamp(px(st.km), x0 + 6, x1), y - 1, 20, VEH[st.v].flip);
  }

  // ---------- ② 近づくと ----------
  function drawSky() {
    const [w, h, dd] = fit(sk), c = skx; c.setTransform(dd, 0, 0, dd, 0, 0);
    const d = st.d, near = 1 - clamp(Math.log10(d / RS) / Math.log10(AU / RS), 0, 1);
    c.fillStyle = '#05060f'; c.fillRect(0, 0, w, h);
    const R = rng(9); c.fillStyle = '#fff'; for (let i = 0; i < 90; i++) { c.globalAlpha = (.2 + R() * .6) * (1 - near * .8); c.fillRect(R() * w, R() * h, 1.2, 1.2); } c.globalAlpha = 1;
    const cx = w * .56, cy = h * .5, r0 = Math.min(w, h) * .03, r = r0 * angR(d);
    drawSun(c, w, h, cx, cy, Math.max(2.5, r), r > 150 ? 1.3 : 2.6);
    if (r > r0 * 2.2) { c.setLineDash([4, 4]); c.strokeStyle = 'rgba(15,23,42,.85)'; c.lineWidth = 1.5; c.beginPath(); c.arc(cx, cy, r0, 0, 6.3); c.stroke(); c.setLineDash([]); }
    if (r > r0 * 2.2 && r < Math.min(w, h) * .45) pill(c, w, h, '点線＝地球から見た大きさ', cx, cy + r + 18, 'c', '#e2e8f0', 11);
    // 黒い板
    const t = plateC(d), px = 16, py = h - 70, pw = clamp(w * .16, 70, 120), ph = 44;
    const glow = clamp((t - 450) / 1500, 0, 1), white = clamp((t - 2000) / 3500, 0, 1);
    const col = glow <= 0 ? '#111827' : `rgb(${Math.round(40 + 215 * glow)},${Math.round(10 + 120 * glow * glow + 125 * white)},${Math.round(5 + 230 * white)})`;
    c.fillStyle = 'rgba(4,6,16,.75)'; c.fillRect(px - 8, py - 26, pw + 16, ph + 34);
    if (glow > 0) { const gg = c.createRadialGradient(px + pw / 2, py + ph / 2, 0, px + pw / 2, py + ph / 2, pw); gg.addColorStop(0, `rgba(255,140,40,${.5 * glow})`); gg.addColorStop(1, 'rgba(255,140,40,0)'); c.fillStyle = gg; c.fillRect(px - 8, py - 26, pw + 16, ph + 34); }
    c.fillStyle = col; c.strokeStyle = '#64748b'; c.lineWidth = 1; c.fillRect(px, py, pw, ph); c.strokeRect(px, py, pw, ph);
    c.font = `700 11px ${FONT}`; c.fillStyle = '#e2e8f0'; c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillText('黒い板（めやす）', px, py - 13);
    c.font = `800 15px ${FONT}`; c.fillStyle = glow > .5 ? '#111' : '#fde68a'; c.textAlign = 'center'; c.fillText('約' + loc(t) + '℃', px + pw / 2, py + ph / 2 + 1);
    pill(c, w, h, `太陽の中心から ${kmJ(d)}`, w - 10, 20, 'r', '#fde68a', 12);
  }

  // ---------- ③ 着いたら（太陽の中と大きさくらべ） ----------
  function drawBig() {
    const [w, h, dd] = fit(bg), c = bgx; c.setTransform(dd, 0, 0, dd, 0, 0);
    c.fillStyle = '#0b1020'; c.fillRect(0, 0, w, h);
    const R = Math.min(w * .4, h * .62), cx = w / 2, cy = h - 26;
    // コロナ（ゆらゆら）
    for (let i = 0; i < 3; i++) { const cr = R * (1.25 + i * .18 + .02 * Math.sin(T * .8 + i)); const g = c.createRadialGradient(cx, cy, R, cx, cy, cr); g.addColorStop(0, 'rgba(255,214,150,.22)'); g.addColorStop(1, 'rgba(255,214,150,0)'); c.fillStyle = g; c.beginPath(); c.arc(cx, cy, cr, Math.PI, 0); c.fill(); }
    // 外がわ（光球）
    const g = c.createRadialGradient(cx, cy, 0, cx, cy, R); g.addColorStop(0, '#fff3c4'); g.addColorStop(.8, '#ffc04d'); g.addColorStop(1, '#f2811d');
    c.fillStyle = g; c.beginPath(); c.moveTo(cx - R, cy); c.arc(cx, cy, R, Math.PI, 0); c.closePath(); c.fill();
    // 切り口（右上の四分の一）
    const a0 = -Math.PI / 2, a1 = -Math.PI * .08;
    const layer = (rf, col) => { c.fillStyle = col; c.beginPath(); c.moveTo(cx, cy); c.arc(cx, cy, R * rf, a0, a1); c.closePath(); c.fill(); };
    layer(1, '#f59e0b'); layer(.97, '#fbbf24'); layer(.7, '#fcd34d'); layer(.25, '#fff7d6');
    // 対流のうず
    c.strokeStyle = 'rgba(180,83,9,.45)'; c.lineWidth = 1.4;
    for (let i = 0; i < 6; i++) { const a = a0 + (a1 - a0) * (i + .5) / 6, rr = R * .835, x = cx + Math.cos(a) * rr, y = cy + Math.sin(a) * rr; c.beginPath(); c.arc(x, y, R * .085, T * .6 + i, T * .6 + i + 4.5); c.stroke(); }
    // ラベル
    const ld = (t, rf, ang, tx, ty, al) => { const x = cx + Math.cos(ang) * R * rf, y = cy + Math.sin(ang) * R * rf; c.strokeStyle = 'rgba(226,232,240,.7)'; c.lineWidth = 1; c.beginPath(); c.moveTo(x, y); c.lineTo(tx, ty); c.stroke(); c.fillStyle = '#e2e8f0'; c.beginPath(); c.arc(x, y, 2, 0, 6.3); c.fill(); pill(c, w, h, t, tx, ty, al, '#fef3c7', 11.5); };
    const sm = w < 500;
    ld('中心（核）約1500万℃', .12, -1.2, sm ? w - 8 : cx + R * .95, sm ? h * .3 : cy - R * .2, 'r');
    ld('表面（光球）約5500℃', 1, -1.15, sm ? w - 8 : cx + R * 1.0, sm ? h * .16 : cy - R * .9, 'r');
    ld('コロナ 最高 約200万℃', 1.22, -2.2, sm ? 8 : cx - R * 1.05, sm ? h * .1 : cy - R * 1.15, 'l');
    // 地球を109個ならべる（直径にそって・大きさは同じ縮尺）
    const er = R / (RS / RE), n = Math.round(RS / RE);
    c.fillStyle = '#60a5fa';
    for (let i = 0; i < n; i++) { const x = cx - R + er + i * 2 * er; c.beginPath(); c.arc(x, cy + er + 6, Math.max(.8, er), 0, 6.3); c.fill(); }
    c.font = `700 11px ${FONT}`; c.fillStyle = '#bfdbfe'; c.textAlign = 'center'; c.textBaseline = 'top'; c.fillText(`↑ 地球をならべると約${n}個で、太陽の直径と同じ長さ`, cx, cy + 2 * er + 9);
    // 同じ縮尺の地球1つ
    const bx = sm ? w * .2 : cx - R * .8, by = sm ? h * .42 : cy - R * .62;
    c.fillStyle = '#3b82f6'; c.beginPath(); c.arc(bx, by, Math.max(1.5, er), 0, 6.3); c.fill();
    pill(c, w, h, '← 同じ縮尺の地球', bx + 8, by, 'l', '#bfdbfe', 11);
  }

  // ---------- 文字の更新 ----------
  function noteText() {
    if (st.arrived) return `☀ ${VEH[st.v].n}で太陽の表面に着きました。かかった時間は${fmtH(hoursAt(TRIP))}です。`;
    if (st.km === 0) return `👆「出発！」をおすと、${VEH[st.v].n}で太陽に向かいます。ずっと${VEH[st.v].s}で進むと、着くまで${fmtH(hoursAt(TRIP))}かかります。`;
    const last = WP.filter(p => st.km >= p.km).pop();
    return last ? `${last.e} ${last.name}を通りすぎました。` + (st.run ? '' : '（とまっています）') : '🚀 地球を出発しました。';
  }
  function ui() {
    if (!dirty) return; dirty = false;
    const V = VEH[st.v], dS = AU - st.km;
    document.querySelectorAll('#tyVeh button').forEach(b => b.classList.toggle('on', b.dataset.v === st.v));
    document.querySelectorAll('#tyRate button').forEach(b => b.classList.toggle('on', b.dataset.r === st.rate));
    $('tySp').textContent = V.s; $('tySpS').textContent = V.ss;
    $('tyEl').textContent = fmtH(hoursAt(st.km)); $('tyElS').textContent = `${kmJ(st.km)}進みました（${(st.km / TRIP * 100).toFixed(st.km / TRIP < .01 ? 3 : 1)}%）`;
    $('tyLeft').textContent = kmJ(TRIP - st.km); $('tyLeftS').textContent = '太陽の中心までは、これに約70万km（太陽の半径）をたした距離';
    $('tyTot').textContent = fmtH(hoursAt(TRIP)); $('tyTotS').textContent = '休まずに進んだ場合';
    $('tySz').textContent = bai(angR(dS));
    $('tyRt').textContent = rateText(); $('tyRtS').textContent = st.rate === 'auto' ? '近い所はゆっくり、遠い所は速く進めます' : '画面の1秒＝乗り物の中の' + RATE_T[st.rate];
    $('tyGo').textContent = st.arrived ? '🔁 もう一度' : st.run ? '⏸ 一時停止' : st.km > 0 ? '▶ つづける' : '🚀 出発！';
    $('tyLog').innerHTML = WP.map(p => `<li class="${st.km >= p.km ? 'ok' : ''}"><span>${st.km >= p.km ? '✅' : p.e} ${p.name}</span><span>${st.km >= p.km ? '' : 'あと '}${st.km >= p.km ? fmtH(hoursAt(p.km)) + 'で通過' : fmtH(hoursAt(p.km - st.km))}</span></li>`).join('');
    $('tyNote').textContent = noteText();
    // ②
    const d = st.d, ar = angR(d), fx = flux(d), t = plateC(d);
    $('tyDV').textContent = `${kmJ(d)}・表面まで ${kmJ(d - RS)}`;
    $('tyD').value = Math.round(Math.log(d / D_MIN) / Math.log(D_MAX / D_MIN) * 1000);
    $('tyAng').textContent = '地球から見た ' + bai(ar); $('tyAngS').textContent = `空にしめる角度（視直径）は約${(2 * Math.asin(RS / d) * 180 / Math.PI).toFixed(ar < 20 ? 2 : 0)}度（地球からは約0.53度）`;
    $('tyFx').textContent = '地球の ' + bai(fx / S0); $('tyFxS').textContent = `1平方メートルに約${loc(fx)}ワット`;
    $('tyPl').textContent = '約' + loc(t) + '℃'; $('tyPlS').textContent = `${loc(t + 273.15)}K。地球の位置では約${loc(plateC(AU))}℃`;
    $('tySkyNote').textContent = skyNote(d, t);
    document.querySelectorAll('#tyDP button').forEach(b => b.classList.toggle('on', Math.abs(DPRE[b.dataset.d] / d - 1) < .002));
    // ③
    $('tyWt').textContent = `体重${st.w}kgの人が太陽の表面で体重計にのると、約${loc(st.w * GSUN / G0)}kgをさします（地面がないので、本当はのれません）。`;
  }
  function skyNote(d, t) {
    if (d > 1.2e8) return '🌍 地球のあたりです。空の太陽は、手をのばした先の小指のつめで、かくれるくらいの大きさです。';
    if (d > 8e7) return '🟡 金星の通り道のあたり。太陽は地球から見るより少し大きく、光と熱も強くなっています。';
    if (d > 2e7) return '🟤 水星の通り道のあたり。黒い板は300℃をこえます。';
    if (d > 3e6) return '🛰 探査機がいちばん近づいたあたり。太陽が空の大きな部分をしめ、黒い板は1500℃をこえます。';
    return '☀ 表面のすぐそばです。太陽が空いっぱいに広がり、黒い板の温度は、太陽の表面の温度（約5500℃）に近づきます。';
  }

  // ---------- 動かす ----------
  function cardShow(p) {
    const extra = p.k === 'sun' ? `<br>${VEH[st.v].n}で、かかった時間：<b style="display:inline;font-size:inherit">${fmtH(hoursAt(TRIP))}</b>` : `<br>出発から ${fmtH(hoursAt(p.km))}`;
    $('tyCard').innerHTML = `<b>${p.e} ${p.name}</b>${p.t}${extra}`; card.until = T + (p.k === 'sun' ? 6 : 3.4);
  }
  function passCheck(silent) {
    for (const p of WP) {
      if (st.km >= p.km && !st.passed[p.k]) { st.passed[p.k] = true; if (!silent) { cardShow(p); if (st.rate === 'auto' && p.k !== 'sun') st.hold = 1.6; } }
      if (st.km < p.km) st.passed[p.k] = false;
    }
  }
  function sim(dt) {
    T += dt;
    if (st.run) {
      const k0 = st.km;
      if (st.rate === 'auto') { if (st.hold > 0) st.hold -= dt; else st.km = invX(X(st.km) + dt / AUTO_SEC); }
      else st.km += VEH[st.v].v * RATES[st.rate] * dt;
      if (st.km >= TRIP) { st.km = TRIP; st.run = false; st.arrived = true; }
      if (st.hold <= 0 && dt > 0) st.rateNow = (st.km - k0) / VEH[st.v].v / dt;
      passCheck(false); dirty = true;
    }
    if (card.until >= 0 && T > card.until) { card.until = -1; }
  }
  const onScreen = c => { const r = c.getBoundingClientRect(); return r.bottom > -40 && r.top < (window.innerHeight || 800) + 40; };
  function drawAll(force) {
    if (force || onScreen(cv)) { drawMain(); drawRoute(); }
    if (force || onScreen(sk)) drawSky();
    if (force || onScreen(bg)) drawBig();
    $('tyCard').classList.toggle('show', card.until >= 0);
    ui();
  }
  let tPrev = performance.now();
  function loop(now) { const dt = Math.min(.05, (now - tPrev) / 1000); tPrev = now; sim(dt); drawAll(false); requestAnimationFrame(loop); }

  // ---------- 操作 ----------
  function setV(k) { if (!VEH[k]) return; st.v = k; st.km = 0; st.run = false; st.arrived = false; st.hold = 0; passCheck(true); card.until = -1; dirty = true; }
  function go() {
    if (st.arrived || st.km >= TRIP) { st.km = 0; st.arrived = false; passCheck(true); }
    if (st.run) st.run = false; else { st.run = true; st.hold = 0; }
    dirty = true;
  }
  function back() { st.km = 0; st.run = false; st.arrived = false; st.hold = 0; passCheck(true); card.until = -1; dirty = true; }
  function setD(d) { st.d = clamp(d, D_MIN, D_MAX); dirty = true; }
  $('tyVeh').innerHTML = VK.map(k => `<button type="button" data-v="${k}"><span class="e">${VEH[k].e}</span>${VEH[k].n}</button>`).join('');
  $('tyVeh').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setV(b.dataset.v); });
  $('tyRate').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.rate = b.dataset.r; st.hold = 0; dirty = true; } });
  $('tyGo').addEventListener('click', go); $('tyBack').addEventListener('click', back);
  $('tyD').addEventListener('input', e => setD(D_MIN * Math.pow(D_MAX / D_MIN, +e.target.value / 1000)));
  $('tyDP').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setD(DPRE[b.dataset.d]); });
  $('tyW').addEventListener('input', e => { st.w = +e.target.value; dirty = true; });
  $('tyFs').addEventListener('click', () => {
    const el = $('tyWrap');
    if (document.fullscreenElement) document.exitFullscreen && document.exitFullscreen();
    else if (el.requestFullscreen) el.requestFullscreen().catch(() => {});
    else if (el.webkitRequestFullscreen) el.webkitRequestFullscreen();
  });
  document.addEventListener('fullscreenchange', () => { $('tyFs').textContent = document.fullscreenElement ? '✕ もどる' : '⛶ 全画面'; });
  // 道のりのバーをなぞる
  function dragKind(canvas, onMove) {
    let p = null;
    canvas.addEventListener('pointerdown', e => { p = { id: e.pointerId, x: e.clientX, y: e.clientY, drag: e.pointerType === 'mouse', lx: e.clientX }; try { canvas.setPointerCapture(e.pointerId); } catch (er) {} if (p.drag) onMove(e, p, true); });
    canvas.addEventListener('pointermove', e => {
      if (!p || e.pointerId !== p.id) return;
      if (!p.drag && Math.abs(e.clientX - p.x) > 6 && Math.abs(e.clientX - p.x) >= Math.abs(e.clientY - p.y)) p.drag = true;
      if (p.drag) onMove(e, p, false);
    });
    const end = (e, cancel) => { if (!p || e.pointerId !== p.id) return; if (!p.drag && !cancel) onMove(e, p, true); p = null; };
    canvas.addEventListener('pointerup', e => end(e, false)); canvas.addEventListener('pointercancel', e => end(e, true));
  }
  dragKind(rc, e => { const r = rc.getBoundingClientRect(); st.km = invX(clamp((e.clientX - r.left - PAD) / (r.width - 2 * PAD), 0, 1)); st.run = false; st.arrived = st.km >= TRIP; passCheck(true); dirty = true; });
  dragKind(sk, (e, p, first) => { if (first && e.type === 'pointerup') return; const r = sk.getBoundingClientRect(); const dx = e.clientX - p.lx; p.lx = e.clientX; setD(st.d * Math.exp(-dx / r.width * 4.2)); });

  // ---------- シェア ----------
  function shareText() {
    const V = VEH[st.v];
    if (st.arrived) return `${V.e}${V.n}（${V.s}）で太陽まで行ってみたら、着くまで${fmtH(hoursAt(TRIP))}かかりました☀️ 太陽の表面は約5500℃、地面はないガスのかたまり！`;
    return `${V.e}${V.n}（${V.s}）で太陽の表面まで行くと、${fmtH(hoursAt(TRIP))}☀️ 太陽の中心から${kmJ(st.d)}の所では、光と熱が地球の${bai(flux(st.d) / S0)}、黒い板は約${loc(plateC(st.d))}℃に。`;
  }
  function flash(s) { $('tyCard').innerHTML = `<b>${s}</b>`; card.until = T + 2; }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flash('コピーしました'); } catch (e) { flash('コピーできませんでした'); } });

  // ---------- はじめる ----------
  passCheck(true); drawAll(true);
  requestAnimationFrame(loop);
  window.__t = {
    step(sec) { const n = Math.max(1, Math.round(sec * 30)); for (let i = 0; i < n; i++) sim(sec / n); dirty = true; drawAll(true); },
    set(o) {
      if (o.v != null) setV(o.v);
      if (o.rate != null && (o.rate === 'auto' || RATES[o.rate])) { st.rate = o.rate; st.hold = 0; }
      if (o.km != null) { st.km = clamp(+o.km, 0, TRIP); st.arrived = st.km >= TRIP; passCheck(true); }
      if (o.go === true) { st.km = 0; st.arrived = false; passCheck(true); st.run = true; st.hold = 0; }
      if (o.run != null) st.run = !!o.run && !st.arrived;
      if (o.back === true) back();
      if (o.d != null) setD(+o.d);
      if (o.dPreset != null && DPRE[o.dPreset]) setD(DPRE[o.dPreset]);
      if (o.w != null) st.w = clamp(Math.round(+o.w), 15, 80), $('tyW').value = st.w;
      dirty = true; drawAll(true);
    },
    get s() {
      const dS = AU - st.km;
      return { T, v: st.v, speedKmh: VEH[st.v].v, km: st.km, kmLeft: TRIP - st.km, frac: st.km / TRIP, hours: hoursAt(st.km), totalHours: hoursAt(TRIP), totalText: fmtH(hoursAt(TRIP)),
        run: st.run, arrived: st.arrived, rate: st.rate, rateNowH: st.rateNow, passed: Object.keys(st.passed).filter(k => st.passed[k]), sizeRatio: angR(dS), card: card.until >= 0 ? $('tyCard').textContent : '',
        d: st.d, angRatio: angR(st.d), fluxWm2: flux(st.d), fluxRatio: flux(st.d) / S0, plateC: plateC(st.d), w: st.w, scaleKg: st.w * GSUN / G0, share: shareText() };
    },
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


def build():
    url = f"{BASE}/sims/{SLUG}/"
    ld_app = {"@context": "https://schema.org", "@type": "WebApplication", "name": NAME, "url": url, "description": DESC,
              "applicationCategory": "EducationalApplication", "operatingSystem": "Any", "inLanguage": "ja", "isAccessibleForFree": True,
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"}}
    ld_bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "ホーム", "item": BASE + "/"}, {"@type": "ListItem", "position": 2, "name": NAME, "item": url}]}
    ld_faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{a}</dd>" for q, a in FAQ)
    refs = "".join(f"<li>{r}</li>" for r in REFS)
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
<meta property="og:title" content="{esc(OG_T)}">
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
    <p class="lead">{esc(LEAD)}</p>
    <p class="ty-note" style="font-weight:400">{esc(NOTE)}</p>
  </div>
{BODY}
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

<script>{JS}</script>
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
    for k, e, n, v, sp in VEH: print(f"  {n}: {fmt_h(TRIP / v)}")
