# -*- coding: utf-8 -*-
"""自分だけの太陽系を作ろう（2026-12-09・リクエスト「太陽系を作れる」）
   sims/taiyoukei-tsukuru/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_taiyoukei_tsukuru.py
   中心の星（5種類）をえらぶ → 惑星の種類と大きさをえらぶ → キャンバスをタップ／ドラッグして置く → 重力で計算して回す。
   水が液体でいられる帯（ハビタブルゾーン）・軌道の跡・衝突（合体／破片）・星に落ちる・飛び去る・彗星の尾・100年後の結果。
   数字はこのファイルの定数（出どころは REFS）から計算して、本文と JS の両方に入れる。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "taiyoukei-tsukuru"
NAME = "自分だけの太陽系を作ろう"
CAT = "あそぶ・実験"
TITLE = "自分だけの太陽系を作ろう｜星の重さと惑星をえらんで重力で回すシミュレーター（ハビタブルゾーンつき）｜シミュラボ"
DESC = ("中心の星の重さをえらび、岩石の星・ガスの巨大な星・氷の星・彗星をドラッグで置いて、自分だけの太陽系を作るシミュレーター。"
        "重力を計算して回すので、惑星どうしが引き合い、ぶつかって合体したり、星に落ちたり、遠くへ飛び去ったりします。"
        "水が液体でいられる帯（ハビタブルゾーン）と、100年後に残った惑星の数もわかります。")
OG_T = "自分だけの太陽系を\n作ろう"
OG_D = "星の重さをえらんで、惑星をドラッグで置こう。重力で回る？ぶつかる？飛んでいく？ 100年後に何個のこるかな。本物の太陽系も置けます。"
H1 = "自分だけの<br>太陽系を作ろう"
LEAD = ("まんなかの星をえらび、惑星を指やマウスで置いて、自分だけの太陽系を作りましょう。"
        "置いた惑星は、重力で引っぱられて回りはじめます。うまく回るでしょうか。それとも、ぶつかったり、飛んでいったりするでしょうか。")
NOTE = ("💌 このシミュレーターは、リクエスト「太陽系を作れる」から作りました。"
        "星と惑星の重さ・きょり・1周の時間は、NASAなどの公開されている数字を使い、重力は式で計算しています。"
        "見やすくするために、星や惑星の絵の大きさと「ぶつかる大きさ」は本物よりずっと大きくしています（くわしくは下の解説と参考資料）。")

# ---------- 定数（出どころは REFS。本文の数字と JS の数字は、ここから計算して入れる） ----------
AU_KM = 149.6e6          # 太陽〜地球のきょり km（NASA Planetary Fact Sheet: Earth, Distance from Sun 149.6×10^6 km）
YR_S = 365.25 * 86400    # 1年（ユリウス年）秒
GM_SUN_KM = 132712e6     # 太陽の GM km³/s²（NASA Sun Fact Sheet）
M_SUN = 1988400.0        # 太陽の質量 10^24 kg（NASA Sun Fact Sheet）
R_SUN_KM = 695700.0      # 太陽の半径 km（NASA Sun Fact Sheet: Volumetric mean radius）
T_SUN = 5772.0           # 太陽の表面温度（有効温度）K（NASA Sun Fact Sheet）
M_EARTH = 5.97           # 地球の質量 10^24 kg（NASA Planetary Fact Sheet）
D_EARTH = 12756.0        # 地球の直径 km（NASA Planetary Fact Sheet）
VENUS_C = 464            # 金星の平均温度 ℃（NASA Planetary Fact Sheet）
GM = GM_SUN_KM * YR_S ** 2 / AU_KM ** 3    # 太陽の重さ1つぶんの GM（au³/年²）
KMS = AU_KM / YR_S                         # 1 au/年 は 何 km/s

# 惑星: 名前, 種類, 質量(10^24kg), 太陽からのきょり(10^6km), 公転周期(日), 脱出速度(km/s), 色（NASA Planetary Fact Sheet）
REAL = [
    ("水星", "rock", 0.330, 57.9, 88.0, 4.3, "#b9a89a"),
    ("金星", "rock", 4.87, 108.2, 224.7, 10.4, "#e8c987"),
    ("地球", "rock", 5.97, 149.6, 365.2, 11.2, "#4f9dff"),
    ("火星", "rock", 0.642, 228.0, 687.0, 5.0, "#e0673c"),
    ("木星", "gas", 1898.0, 778.5, 4331.0, 59.5, "#d9a877"),
    ("土星", "gas", 568.0, 1432.0, 10747.0, 35.5, "#e6cf94"),
    ("天王星", "ice", 86.8, 2867.0, 30589.0, 21.3, "#9fe3e6"),
    ("海王星", "ice", 102.0, 4515.0, 59800.0, 23.5, "#6f8dff"),
]
RD = {r[0]: r for r in REAL}

# 中心の星: key, 名前, 型, 重さ(太陽=1), 表面温度K, log(明るさ/太陽), 半径(太陽=1), 色
#   太陽は NASA Sun Fact Sheet、ほかは Pecaut & Mamajek (2013) の主系列星の表（E. Mamajek 公開版 Version 2022.04.16）
STARS_SRC = [
    ("m4", "赤い小さな星", "M4型", 0.23, 3210.0, -2.14, 0.274, "#ff7448"),
    ("k5", "オレンジの星", "K5型", 0.70, 4440.0, -0.76, 0.701, "#ffb267"),
    ("g2", "太陽とおなじ星", "G2型", 1.0, T_SUN, 0.0, 1.0, "#fff0c2"),
    ("f5", "白い星", "F5型", 1.33, 6550.0, 0.56, 1.473, "#f4f6ff"),
    ("a5", "青白い大きな星", "A5型", 1.88, 8100.0, 1.09, 1.785, "#b9d0ff"),
]

# ハビタブルゾーンの式の係数（Kopparapu et al. 2013, ApJ 765:131 の Table 3）
#   S_eff = S_eff☉ + a·T + b·T² + c·T³ + d·T⁴ （T = 星の表面温度 − 5780K、2600K〜7200K で使える）
#   きょり d = √( (星の明るさ/太陽の明るさ) ÷ S_eff ) au
HZC = {
    "rv": [1.7753, 1.4316e-4, 2.9875e-9, -7.5702e-12, -1.1635e-15],   # 最近の金星（広めに見た内がわ）
    "mg": [1.0140, 8.1774e-5, 1.7063e-9, -4.3241e-12, -6.6462e-16],   # 湿潤温室（内がわのはし）
    "xg": [0.3438, 5.8942e-5, 1.6558e-9, -3.0045e-12, -5.2983e-16],   # 最大温室（外がわのはし）
    "em": [0.3179, 5.4513e-5, 1.5313e-9, -2.7786e-12, -4.8997e-16],   # 初期の火星（広めに見た外がわ）
}
HZ_TMIN, HZ_TMAX, HZ_T0 = 2600.0, 7200.0, 5780.0


def hz_d(key, teff, lum):
    t = max(HZ_TMIN, min(HZ_TMAX, teff)) - HZ_T0
    c = HZC[key]
    s = c[0] + c[1] * t + c[2] * t ** 2 + c[3] * t ** 3 + c[4] * t ** 4
    return math.sqrt(lum / s)


STARS = []
for k, n, sp, m, t, logl, r, col in STARS_SRC:
    L = 10 ** logl
    STARS.append({"k": k, "n": n, "sp": sp, "m": m, "T": t, "L": L, "R": r, "col": col, "clamp": t > HZ_TMAX,
                  "hz": {q: hz_d(q, t, L) for q in HZC}})
SD = {s["k"]: s for s in STARS}
SUNS = SD["g2"]

# 置ける星の種類と大きさ（重さは地球=1。本物の惑星の重さを NASA の表から。「◯倍」はこのページで決めた設定）
ME = lambda name: RD[name][2] / M_EARTH
TYPES = {
    "rock": {"n": "岩石の星", "e": "🪨", "sizes": [{"n": "火星の重さ", "me": ME("火星")}, {"n": "地球の重さ", "me": 1.0}, {"n": "地球の5倍", "me": 5.0}]},
    "gas": {"n": "ガスの巨大な星", "e": "🪐", "sizes": [{"n": "土星の重さ", "me": ME("土星")}, {"n": "木星の重さ", "me": ME("木星")}, {"n": "木星の3倍", "me": 3 * ME("木星")}]},
    "ice": {"n": "氷の星", "e": "🧊", "sizes": [{"n": "天王星の重さ", "me": ME("天王星")}, {"n": "海王星の重さ", "me": ME("海王星")}, {"n": "海王星の2倍", "me": 2 * ME("海王星")}]},
    "comet": {"n": "彗星（すいせい）", "e": "☄️", "sizes": []},
}
# 脱出速度のめやす: 種類ごとに本物の星 [脱出速度 km/s, 重さ(地球=1)] を基準にして、重さの3乗根でのばす
VESC = {"rock": [RD["地球"][5], 1.0], "gas": [RD["木星"][5], ME("木星")], "ice": [RD["海王星"][5], ME("海王星")]}
BREAK_K = 2.0      # ぶつかる速さが「大きいほうの星の脱出速度」のこの倍より速いと破片になる（このページで決めたルール）
BOTH_K = 0.5       # 小さいほうの重さが大きいほうのこの倍より大きいと、両方こわれる（このページで決めたルール）
RC_EARTH = 0.008   # 地球の重さの星の「ぶつかる大きさ」au（太陽のとき。このページで決めた設定）
STAR_X = 6.0       # 星に落ちたとみなす半径 = 本物の星の半径 × この倍（このページで決めた設定）
MARK = 100         # 結果を出す年数

DATA = {
    "GM": GM, "KMS": KMS, "ME_MS": M_EARTH / M_SUN, "RSUN_AU": R_SUN_KM / AU_KM, "stars": STARS, "types": TYPES, "vesc": VESC,
    "BREAK_K": BREAK_K, "BOTH_K": BOTH_K, "RC_EARTH": RC_EARTH, "STAR_X": STAR_X, "MARK": MARK,
    "real": [{"n": n, "type": t, "me": m / M_EARTH, "a": d / (AU_KM / 1e6), "P": p * 86400 / YR_S, "col": col, "ring": n == "土星"}
             for n, t, m, d, p, _v, col in REAL],
}

KEP_MAX = max(abs((d / (AU_KM / 1e6)) ** 1.5 / (p * 86400 / YR_S) - 1) for _n, _t, _m, d, p, _v, _c in REAL) * 100   # ケプラーの法則で出した周期と本物の周期のちがい %
V_E = 2 * math.pi * 1.0 / (RD["地球"][4] * 86400 / YR_S) * KMS    # 地球の速さ（きょりと周期から）km/s
V_C1 = math.sqrt(GM) * KMS                                          # 太陽から1auの「まるい軌道の速さ」km/s
V_X1 = V_C1 * math.sqrt(2)                                          # 同・飛び去る速さ km/s


def f2(v): return f"{v:.2f}"


def fau(v): return f"{v:.3f}" if v < 0.1 else f"{v:.2f}" if v < 10 else f"{v:.1f}"


def fbai(v):
    if v < 0.01: return f"{v:.4f}"
    if v < 0.1: return f"{v:.3f}"
    if v < 10: return f"{v:.2f}"
    return f"{v:.1f}"


def star_table():
    rows = ""
    for s in STARS:
        hz = s["hz"]
        rows += (f"<tr><td><b>{s['n']}</b><br>（{s['sp']}）</td><td>{f2(s['m'])}倍</td><td>{s['T']:,.0f}K</td><td>{fbai(s['L'])}倍</td>"
                 f"<td><b>{fau(hz['mg'])}〜{fau(hz['xg'])}au</b>{'（めやす）' if s['clamp'] else ''}</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>中心の星</th><th>重さ<br>（太陽とくらべて）</th><th>表面の温度</th>'
            '<th>明るさ<br>（太陽とくらべて）</th><th>水が液体でいられる帯<br>（星からのきょり）</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def planet_table():
    rows = ""
    tn = {"rock": "岩石の星", "gas": "ガスの巨大な星", "ice": "氷の星"}
    for n, t, m, d, p, _v, _c in REAL:
        a = d / (AU_KM / 1e6); py = p * 86400 / YR_S; me = m / M_EARTH
        rows += (f"<tr><td><b>{n}</b></td><td>{tn[t]}</td><td>{fau(a)}au<br>（{d:,.1f}×100万km）</td>"
                 f"<td>{py:.2f}年<br>（{p:,.0f}日）</td><td>{a ** 1.5:.2f}年</td><td>{fbai(me)}倍</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>惑星</th><th>種類</th><th>太陽からのきょり</th><th>1周の時間<br>（本物）</th>'
            '<th>きょりから計算した<br>1周の時間</th><th>重さ<br>（地球とくらべて）</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


HS = SUNS["hz"]; HM = SD["m4"]["hz"]; HA = SD["a5"]["hz"]
A_VENUS = RD["金星"][3] / (AU_KM / 1e6); A_MARS = RD["火星"][3] / (AU_KM / 1e6)
A_NEP = RD["海王星"][3] / (AU_KM / 1e6); P_NEP = RD["海王星"][4] * 86400 / YR_S; P_MER = RD["水星"][4] * 86400 / YR_S

FAQ = [
    ("ハビタブルゾーンとは何ですか？",
     "星のまわりで、岩石の惑星の表面に「液体の水」がありつづけられると考えられる、きょりのはんいのことです。"
     "星に近すぎると水は蒸発してしまい、遠すぎるとこおってしまいます。このシミュレーターでは、緑色の帯で表しています。"
     "帯の場所は、星の明るさと表面の温度から、コッパラプさんたちの研究（2013年）の式で計算しています。"),
    ("太陽系のハビタブルゾーンは、どこからどこまでですか？",
     f"このページの計算では、太陽から{fau(HS['mg'])}au〜{fau(HS['xg'])}auです（1auは太陽と地球のきょり、約1億4960万km）。"
     f"地球（1.00au）と火星（{fau(A_MARS)}au）が帯の中、金星（{fau(A_VENUS)}au）は帯の内がわです。"
     f"もとの研究では0.99〜1.70auとされています（太陽の温度を5780Kとして計算）。このページではNASAの数字（{T_SUN:,.0f}K）を使ったので、外がわが少しだけちがいます。"),
    ("火星は帯の中なのに、なぜ海がないのですか？",
     "帯の中にあることは、「海を持てるかもしれないきょり」にあるという意味で、海があるという意味ではありません。"
     f"火星は重さが地球の{fbai(ME('火星'))}倍しかなく、空気がとてもうすいので、今の表面に液体の水はほとんどありません。"
     "惑星の重さや空気も大切だということが、火星からわかります。"),
    ("赤い小さな星のまわりにも、水の帯はありますか？",
     f"あります。ただし星が暗いので、帯はずっと星の近くになります。このページの「赤い小さな星」（重さは太陽の{f2(SD['m4']['m'])}倍）では、"
     f"星から{fau(HM['mg'])}〜{fau(HM['xg'])}auです。反対に「青白い大きな星」では、{fau(HA['mg'])}〜{fau(HA['xg'])}au（めやす）と遠くなります。"),
    ("惑星は、なぜ星に落ちないで回りつづけるのですか？",
     "惑星は、いつも星に向かって落ちつづけています。でも横向きの速さがあるので、落ちるあいだに横へ進み、星のまわりをぐるぐる回ることになります。"
     f"太陽から1auの場所では、秒速約{V_C1:.1f}kmでちょうどまるい軌道になります。おそすぎると星に近づき、"
     f"秒速約{V_X1:.1f}km（まるい軌道の約1.41倍）より速いと、遠くへ飛び去ってしまいます。"),
    ("置いた惑星が、すぐに飛んでいったり落ちたりします。コツはありますか？",
     "いちばんかんたんなのは、ドラッグしないでタップ（クリック）することです。その場所でちょうどまるく回る速さで置かれます。"
     "ドラッグするときは、星と反対向きではなく「横向き」に、星までのきょりと同じくらいの長さを引くと、まるい軌道に近くなります。"
     "点線が、これから進む道すじの予想です。"),
    ("本物の太陽系を置いて100年たつと、どうなりますか？",
     f"8個とも残ります。100年のあいだに、水星は約{100 / P_MER:.0f}周、地球は約100周しますが、"
     f"海王星は1周に約{P_NEP:.0f}年かかるので、まだ1周もしません。本物の太陽系は、とても長いあいだ安定していると考えられています。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "星と惑星の重さ・きょり・1周の時間は公開されている数字を使い、重力はニュートンの万有引力の式で、惑星どうしの引き合いもふくめて計算しています。"
     "ただし、平らな面（2次元）で動かしていること、まんなかの星は動かないとしていること、ぶつかる大きさを本物よりずっと大きくしていること、"
     "ぶつかったあとのルールをかんたんにしていることなど、単純にした点があります（下の「単純にしていること」を見てください）。"),
]
REL = [("solar-system", "🪐", "太陽系シミュレーター"), ("gravity", "🌌", "重力シミュレーター"),
       ("chikyu-10bai", "🌍", "地球が10倍の大きさになったらシミュレーター"), ("taiyou-made-iku", "☀️", "太陽まで行ってみるシミュレーター"),
       ("hoshi-isshou", "⭐", "HR図と恒星の進化シミュレーター"), ("tsuki-kyori-3d", "🌕", "地球と月の本当の距離 3D")]

QUIZ = [
    ("問1　中心の星を「赤い小さな星」にかえると、水が液体でいられる帯は、星に近づく？ 遠ざかる？",
     f"<b>近づく</b>。星が暗いので、星のすぐ近く（{fau(HM['mg'])}〜{fau(HM['xg'])}au）でないと、水がこおってしまいます。"),
    ("問2　太陽系の惑星で、太陽から遠い惑星ほど、1周にかかる時間は長い？ 短い？",
     f"<b>長い</b>。水星は約{P_MER:.2f}年（{RD['水星'][4]:.0f}日）、海王星は約{P_NEP:.0f}年です。遠いほど道のりが長く、進む速さもおそくなります。"),
    ("問3　惑星を、まるい軌道の速さの2倍の速さで置くと、どうなる？",
     "<b>遠くへ飛び去る</b>。まるい軌道の速さの約1.41倍（√2倍）より速いと、星の重力では引きとめられません。"),
    ("問4　太陽系で、水が液体でいられる帯の中にある惑星は？（このページの計算で）",
     f"<b>地球と火星</b>。帯は{fau(HS['mg'])}〜{fau(HS['xg'])}au。金星（{fau(A_VENUS)}au）は内がわで、平均の温度は約{VENUS_C}℃もあります。"),
]

ARTICLE = f"""
<h2>あそび方</h2>
<ol>
<li><b>置く星をえらぶ</b>：岩石の星・ガスの巨大な星・氷の星・彗星（すいせい）から1つえらび、大きさ（重さ）もえらびます。</li>
<li><b>宇宙に置く</b>：黒い画面を<b>タップ（クリック）</b>すると、その場所でまるく回る速さで置かれます。<b>ドラッグ</b>すると、引いた向きと長さが最初の速さになります。点線は、これから進む道すじの予想です。</li>
<li><b>時間を進める</b>：「早送り」や「{MARK}年後まで進める」で、時間をどんどん進められます。{MARK}年たつと、残った惑星の数が出ます。</li>
<li><b>中心の星を変える</b>：赤い小さな星から、太陽とおなじ星、青白い大きな星まで5種類。星の色・明るさ・重さと、緑色の「水が液体でいられる帯」の場所が変わります。</li>
</ol>
<p>「🌍 本物の太陽系を置く」をおすと、水星から海王星までの8個が、本物と同じきょりの比でならびます。1周の時間は、重力の計算から自然に決まり、本物とのちがいは{KEP_MAX:.1f}%以内です。「＋」「−」で拡大・縮小ができます（スマホは2本指でも）。右上の「帯のあたり」「全体」で、見るはんいを切りかえられます。</p>

<h2>中心の星で、何が変わる？</h2>
<p>星は、重いほど明るく、表面の温度が高くなり、色は赤→オレンジ→黄色っぽい白→白→青白と変わっていきます。明るい星ほど、水が液体でいられる帯は星から遠くなります。</p>
{star_table()}
<p>1au（天文単位）は、太陽と地球のきょりで、約1億4960万kmです。星の重さ・温度・明るさは、太陽はNASAの数字、ほかの4つは、ふつうの星（主系列星）を型ごとにまとめた表（Pecaut &amp; Mamajek 2013）の数字です。</p>

<h2>水が液体でいられる帯（ハビタブルゾーン）</h2>
<p>生きものにとって、液体の水はとても大切です。星に近すぎる惑星では水が蒸発してしまい、遠すぎる惑星ではこおってしまいます。そのあいだの、ちょうどよいきょりのはんいを<b>ハビタブルゾーン</b>といいます。</p>
<p>このページでは、コッパラプさんたちの研究（2013年）の式で、帯の内がわのはし（水がどんどん蒸発して失われはじめるきょり）と、外がわのはし（二酸化炭素の温室効果でも、こおるのをふせげなくなるきょり）を計算しています。うすい緑の部分は、「むかしの金星や火星には水があったかもしれない」という考えから、広めに見たはんいです。</p>
<p class="tk-formula">計算のしかた：きょり（au）＝ √（星の明るさ ÷ S）。星の明るさは太陽を1とした値。Sは、星の表面の温度から決まる数で、太陽の場合、内がわのはしで約1.01、外がわのはしで約0.34です（地球が今うけている太陽の光を1としたときの光の強さ）。</p>
<p>太陽の場合、帯は<b>{fau(HS['mg'])}〜{fau(HS['xg'])}au</b>で、地球（1.00au）と火星（{fau(A_MARS)}au）が入ります。金星（{fau(A_VENUS)}au）は内がわで、平均の温度は約{VENUS_C}℃です（NASA）。ただし、帯の中にあっても、海があるとはかぎりません。火星は小さくて空気がうすく、今の表面に液体の水はほとんどありません。このシミュレーターでは、帯の中にある岩石の星を、青い海の星の絵にしています。「海を持てるかもしれない」という意味です。</p>

<h2>惑星は、なぜ回りつづける？</h2>
<p>星と惑星は、重力でたがいに引き合っています（万有引力）。惑星は星に向かって落ちつづけていますが、横向きの速さがあるので、星にはぶつからずに、まわりを回りつづけます。</p>
<ul>
<li><b>ちょうどよい速さ</b>：まるい軌道になります。太陽から1auでは、秒速約{V_C1:.1f}kmです（地球の本物の速さは、きょりと1周の時間から計算すると秒速約{V_E:.1f}km）。</li>
<li><b>おそい</b>：星に近づく、細長い軌道になります。おそすぎると星に落ちます。</li>
<li><b>速い</b>：遠くまで行く、細長い軌道になります。まるい軌道の約1.41倍（√2倍、1auで秒速約{V_X1:.1f}km）より速いと、もどってこないで飛び去ります。</li>
</ul>
<p>星が重いほど、同じきょりでも速く回らないと落ちてしまいます。惑星を置いたあとで中心の星を変えると、軌道が大きく変わるのをたしかめられます。</p>

<h2>本物の太陽系の数字</h2>
<p>「本物の太陽系を置く」で使っている数字です（NASA Planetary Fact Sheet）。きょりは、地球のきょり（149.6×100万km）を1auとしています。</p>
{planet_table()}
<p>右から2番目の列は、「きょり（au）を3回かけた数」と「1周の時間（年）を2回かけた数」が同じになる、というケプラーの第3法則で計算した時間です。本物の時間と、ほとんど同じになっています（ちがいは最大で{KEP_MAX:.1f}%）。このシミュレーターの惑星は、この列の時間で回ります。太陽から遠い惑星ほど、1周に長い時間がかかります。</p>

<h2>ぶつかる・落ちる・飛び去る のルール</h2>
<ul>
<li><b>惑星どうしがぶつかる</b>：ぶつかる速さが、大きいほうの星の脱出速度（その星の重力をふり切るのに必要な速さ）の{BREAK_K:.0f}倍までなら、<b>合体</b>して1つの重い星になります。それより速いと、小さいほうが<b>破片</b>になって飛び散ります。重さが近い2つ（小さいほうが大きいほうの半分より重い）なら、両方ともこわれます。</li>
<li><b>星に落ちる</b>：中心の星に近づきすぎると、のみこまれます。</li>
<li><b>飛び去る</b>：遠くまではなれて、もうもどってこない速さの惑星は、「飛び去った」と数えます。</li>
<li><b>彗星</b>：氷とちりでできた小さな天体です。星に近づくと、氷がとけてガスやちりがふき出し、星と反対向きに尾がのびます。このページでは、彗星と破片の重さは0としています（ほかの星から引かれるだけ）。</li>
</ul>
<p>脱出速度は、地球が秒速{RD['地球'][5]}km、木星が{RD['木星'][5]}km、海王星が{RD['海王星'][5]}kmです（NASA）。ほかの重さの星は、同じ種類の星をもとに、重さから計算しためやすです。</p>

<h2>たしかめクイズ</h2>
<div class="tk-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること（めやす）</h2>
<ul>
<li>平らな面（2次元）の上で動かしています。本物の太陽系の軌道は、少しずつかたむいています。</li>
<li>まんなかの星は動かないとしています。本物の太陽は、木星などに引かれて少しだけゆれています。</li>
<li>「本物の太陽系を置く」では、すべての惑星を、同じ面の上に、そのきょりでちょうどまるく回る速さで置いています。本物の軌道は少しつぶれただ円です。最初にならべる向きは、このページで決めたものです。月・準惑星・小惑星は入れていません。</li>
<li>星と惑星の絵の大きさは、本物の比ではありません。本物の比でかくと、惑星は小さすぎて見えません。</li>
<li>「ぶつかる大きさ」は、本物よりずっと大きくしています（地球の重さの星で{RC_EARTH}au。本物の地球の半径の約{RC_EARTH * AU_KM / (D_EARTH / 2):.0f}倍。中心の星を変えると、帯の場所に合わせてのびちぢみします）。「星に落ちた」とみなす半径は、本物の星の半径の{STAR_X:.0f}倍です。</li>
<li>合体と破片を分ける「脱出速度の{BREAK_K:.0f}倍」「重さが半分より重い」は、このページで決めたルールです。本物の衝突は、当たる角度などでもっと複雑です。破片になった星の重さは、消えるものとしています。</li>
<li>置ける星の「地球の5倍」「木星の3倍」「海王星の2倍」は、このページで決めた設定です。重さだけを変えていて、中身や大きさのくわしい計算はしていません。</li>
<li>「青白い大きな星」は表面の温度が{SD['a5']['T']:,.0f}Kで、ハビタブルゾーンの式が使えるはんい（{HZ_TMIN:,.0f}〜{HZ_TMAX:,.0f}K）をこえています。そのため、温度を{HZ_TMAX:,.0f}Kとして計算しためやすです。</li>
<li>ハビタブルゾーンは、地球と同じくらいの重さで、水と二酸化炭素を持つ惑星について計算されたものです。雲のはたらきなどで、研究によってはんいは少し変わります。</li>
<li>星は年をとると明るさが変わりますが、ここでは変わらないとしています。</li>
</ul>

<h2>まとめ：ちょうどよい場所と、ちょうどよい速さ</h2>
<p>惑星が長いあいだ回りつづけるには、ちょうどよい速さと、ほかの惑星とのちょうどよいきょりが必要です。そして、海を持つには、星からのきょりもちょうどよくなければなりません。地球は、太陽から{fau(HS['mg'])}〜{fau(HS['xg'])}auという帯の中を、ほとんどまるい軌道で回っている惑星です。いろいろな太陽系を作って、地球のような星がどれくらいできやすいか、たしかめてみてください。</p>
"""

REFS = [
    "NASA NSSDCA “Planetary Fact Sheet - Metric” https://nssdc.gsfc.nasa.gov/planetary/factsheet/ （8つの惑星の質量・太陽からのきょり・公転周期・脱出速度、金星の平均温度 464℃）",
    "NASA NSSDCA “Sun Fact Sheet” https://nssdc.gsfc.nasa.gov/planetary/factsheet/sunfact.html （太陽の質量 1,988,400×10^24kg、半径 695,700km、有効温度 5772K、GM 132,712×10^6 km³/s²）",
    "Kopparapu, R. K. et al. (2013) “Habitable Zones around Main-sequence Stars: New Estimates”, The Astrophysical Journal 765:131 https://doi.org/10.1088/0004-637X/765/2/131 （プレプリント https://arxiv.org/abs/1301.6674 ）"
    "（ハビタブルゾーンの式と係数＝Table 3、使える温度 2600〜7200K、太陽では 0.99〜1.70au。このページでは内がわ＝湿潤温室、外がわ＝最大温室、広めのはんい＝最近の金星〜初期の火星）",
    "Pecaut, M. J. &amp; Mamajek, E. E. (2013) “Intrinsic Colors, Temperatures, and Bolometric Corrections of Pre-main-sequence Stars”, The Astrophysical Journal Supplement Series 208:9 の主系列星の表。"
    "E. Mamajek による公開版 “A Modern Mean Dwarf Stellar Color and Effective Temperature Sequence” Version 2022.04.16 https://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt "
    "（M4V・K5V・F5V・A5V の質量・有効温度・明るさ・半径）",
    f"このページで計算した数字：1au/年＝{KMS:.4f}km/s、太陽から1auのまるい軌道の速さ＝√(GM/r)＝{V_C1:.2f}km/s、飛び去る速さ＝その√2倍＝{V_X1:.2f}km/s。重力の計算は、ニュートンの万有引力の式を短い時間きざみでくり返す方法（リープフロッグ法）です。",
    "「ぶつかる大きさ」「星に落ちる半径」「合体と破片を分ける速さ」「◯倍の重さの星」は、このページで決めた設定です（上の「単純にしていること」）。",
]

STAGE = r"""
<style>
.panel h2.tk-h{margin:22px 0 8px;padding:0;border:0;font-size:16px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.tk-h:first-child{margin-top:0}
#tkWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #1e293b;background:#030712}
#tkCv{display:block;width:100%;aspect-ratio:16/11;touch-action:none;cursor:crosshair;-webkit-user-select:none;user-select:none}
.tk-ov{position:absolute;right:8px;top:8px;display:flex;gap:6px}
.tk-ov button{border:0;border-radius:999px;background:rgba(15,23,42,.8);color:#fff;font:inherit;font-weight:800;font-size:14px;padding:6px 12px;cursor:pointer;min-height:38px;min-width:38px;box-shadow:0 0 0 1px rgba(148,163,184,.35) inset}
.tk-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.tk-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:10px 0 4px}
.tk-ctrl .btn{width:auto;padding:11px 16px;min-height:44px}
.tk-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}
.tk-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px;display:inline-flex;align-items:center;gap:6px}
.tk-chips button.on{background:#eef2ff;border-color:#4f46e5;color:#3730a3}
.tk-chips button i{width:14px;height:14px;border-radius:50%;display:inline-block;box-shadow:0 0 6px currentColor,0 0 0 1px rgba(15,23,42,.25)}
.tk-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;align-self:center}
.tk-info{font-size:13px;color:var(--ink);background:#eef2ff;border-radius:10px;padding:8px 12px;margin:8px 0 0;line-height:1.7}
.tk-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:12px}
.tk-sum div{background:#eef2ff;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.tk-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.tk-sum b{display:block;font-size:17px;color:#3730a3;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.tk-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.tk-note{font-size:13px;color:var(--ink);background:#eef2ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;min-height:1.6em}
.tk-res{background:linear-gradient(135deg,#ecfdf5,#eff6ff);border:1px solid #a7f3d0;border-radius:14px;padding:12px 16px;margin-top:10px;font-size:14.5px;line-height:1.8;font-weight:700}
.tk-res b{color:#047857;font-size:18px}
#tkList{list-style:none;margin:10px 0 0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}
#tkList li{display:grid;grid-template-columns:16px 1fr auto;align-items:center;gap:8px;background:#f8fafc;border:1px solid var(--line);border-radius:10px;padding:7px 10px;font-size:12.5px;line-height:1.5;min-width:0}
#tkList li i{width:12px;height:12px;border-radius:50%;display:block}
#tkList li b{display:block;font-size:13px}
#tkList li span{color:var(--ink-2);font-variant-numeric:tabular-nums}
#tkList li em{font-style:normal;font-weight:800;font-size:12px;white-space:nowrap}
.tk-formula{font-size:12.5px;color:var(--ink-2);margin:8px 0 0;line-height:1.7}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:600px}
.tk-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.tk-quiz summary{cursor:pointer;font-weight:700}
.tk-quiz p{margin:8px 0 2px}
@media (max-width:760px){.tk-sum{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#tkCv{aspect-ratio:1/1.08}#tkList{grid-template-columns:1fr}.tk-sum b{font-size:15.5px}.tk-ctrl .btn{padding:11px 13px;font-size:13.5px}.tk-chips button{padding:8px 11px}.tk-chips button small{display:none}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="tk-h">① 宇宙に星を置く</h2>
    <div id="tkWrap">
      <canvas id="tkCv" aria-label="星のまわりの宇宙。タップやドラッグで惑星を置くと、重力で回りはじめます"></canvas>
      <div class="tk-ov"><button type="button" id="tkZin" aria-label="拡大">＋</button><button type="button" id="tkZout" aria-label="縮小">−</button><button type="button" id="tkFit">全体</button></div>
    </div>
    <div class="tk-chips" id="tkType"></div>
    <div class="tk-chips" id="tkSize"></div>
    <p class="tk-note" id="tkNote" aria-live="polite"></p>
    <p class="tk-hint">緑の帯＝水が液体でいられる帯（ハビタブルゾーン）。点線＝これから進む道すじの予想。スマホは2本指で拡大・縮小できます。</p>

    <h2 class="tk-h">② 時間を進める</h2>
    <div class="tk-ctrl">
      <button class="btn btn-primary" id="tkPlay" type="button">⏸ 一時停止</button>
      <button class="btn btn-ghost" id="tkWarp" type="button">⏩ 100年後まで進める</button>
      <button class="btn btn-ghost" id="tkReal" type="button">🌍 本物の太陽系を置く</button>
    </div>
    <div class="tk-chips" id="tkSpd"><span class="tk-lab">時間の速さ</span></div>
    <div class="tk-ctrl">
      <button class="btn btn-ghost" id="tkUndo" type="button">↩ 1つもどす</button>
      <button class="btn btn-ghost" id="tkReset" type="button">🗑 ぜんぶ消す</button>
    </div>
    <div class="tk-res" id="tkRes" hidden></div>

    <h2 class="tk-h">③ 中心の星を変える</h2>
    <div class="tk-chips" id="tkStar"></div>
    <p class="tk-info" id="tkStarInfo"></p>

    <h2 class="tk-h">④ いまの太陽系</h2>
    <div class="tk-sum">
      <div><span>たった時間</span><b id="sT"></b><small id="sTs"></small></div>
      <div><span>残っている惑星</span><b id="sP"></b><small id="sPs"></small></div>
      <div><span>水の帯の中の惑星</span><b id="sH"></b><small id="sHs"></small></div>
      <div><span>できごと</span><b id="sE"></b><small id="sEs"></small></div>
    </div>
    <ul id="tkList"></ul>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
(() => {
  const D = /*DATA*/null;
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const TAU = Math.PI * 2;
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const R0 = rng(20261209);

  // ---------- 定数（出どころは記事の「参考にした資料」。値は生成スクリプトから入る） ----------
  const GM = D.GM, KMS = D.KMS, STARS = D.stars, TYPES = D.types, MARK = D.MARK;
  const SUN = STARS.find(s => s.k === 'g2');
  const isP = b => b.type === 'rock' || b.type === 'gas' || b.type === 'ice';
  const PAL = { gas: ['#d9a877', '#e6cf94', '#c98f6b', '#e2b48c'], ice: ['#9fe3e6', '#7fb2ff', '#b6f0ff', '#8fd0ff'], rock: ['#c2a58c'], comet: ['#e8f6ff'], debris: ['#fbbf24'] };
  const MAX_P = 20, MAX_C = 10, MAX_D = 40;

  // ---------- 状態 ----------
  const st = { star: SUN, t: 0, play: true, speed: 1, warpTo: 0, placed: 0, merged: 0, broken: 0, fell: 0, escaped: 0, res: null, mark: MARK,
    type: 'rock', size: 1, viewR: 3, viewRT: 3, flare: 0, shake: 0, banner: 99, note: '', noteN: 0 };
  let B = [], UID = 0, dirty = true, nextDt = 1e-3, hist = [], FX = [], TT = 0;
  let GMs = GM, SC = 1, RC_K = D.RC_EARTH, R_STAR = .03, ESC_R = 45;
  const nameN = { rock: 0, gas: 0, ice: 0, comet: 0 };
  const defView = () => st.star.hz.xg * 1.75;
  const zone = r => r < st.star.hz.mg ? -1 : r > st.star.hz.xg ? 1 : 0;
  const rcOf = b => b.m ? RC_K * Math.cbrt(Math.max(b.me, .1)) : RC_K * .25;
  const vescOf = b => { const v = D.vesc[b.type]; return v[0] * Math.cbrt(b.me / v[1]); };
  const periodAt = r => TAU * Math.sqrt(r * r * r / GMs);
  const vcirc = r => Math.sqrt(GMs / r);
  function orbitOf(b) { const r = Math.hypot(b.x, b.y), v2 = b.vx * b.vx + b.vy * b.vy, E = v2 / 2 - GMs / r; if (E >= 0) return { r, bound: false, P: Infinity, a: Infinity }; const a = -GMs / (2 * E); return { r, bound: true, a, P: periodAt(a) }; }

  function note(s) { st.note = s; st.noteN++; }
  function setStar(k, keepView) {
    const s = STARS.find(x => x.k === k) || SUN; st.star = s; GMs = GM * s.m; SC = s.hz.mg / SUN.hz.mg; RC_K = D.RC_EARTH * SC; R_STAR = s.R * D.RSUN_AU * D.STAR_X; ESC_R = 45 * SC;
    dirty = true; st.flare = 1; if (!keepView) st.viewRT = B.length ? Math.max(defView(), fitR()) : defView();
    uiStar();
  }
  function add(o) {
    const b = Object.assign({ id: ++UID, name: '', type: 'rock', me: 1, x: 0, y: 0, vx: 0, vy: 0, ax: 0, ay: 0, px: o.x, py: o.y, col: '#aaa', real: false, ring: false, trail: [], tx: o.x, ty: o.y, dead: false, born: st.t, seed: R0() * 1000, life: Infinity }, o);
    b.m = isP(b) ? b.me * D.ME_MS : 0; B.push(b); dirty = true; return b;
  }
  function place(x, y, vx, vy, type, size, quiet) {
    type = TYPES[type] ? type : 'rock';
    const r = Math.hypot(x, y);
    if (r < R_STAR * 1.5) { note('⭐ 星に近すぎて置けません。もう少しはなれた場所に置いてみよう。'); return null; }
    if (type === 'comet') { if (B.filter(b => b.type === 'comet').length >= MAX_C) { note('☄️ 彗星は' + MAX_C + '個まで置けます。'); return null; } }
    else if (B.filter(isP).length >= MAX_P) { note('🪐 惑星は' + MAX_P + '個まで置けます。「1つもどす」か「ぜんぶ消す」で場所をあけよう。'); return null; }
    const T = TYPES[type], sz = T.sizes[clamp(size | 0, 0, Math.max(0, T.sizes.length - 1))];
    const n = ++nameN[type], pal = PAL[type];
    const b = add({ x, y, vx, vy, type, me: sz ? sz.me : 0, name: (type === 'comet' ? '彗星' : type === 'gas' ? 'ガスの星' : T.n) + n, col: pal[(n - 1) % pal.length], ring: type === 'gas' && size === 0 });
    if (isP(b)) st.placed++;
    hist.push(b.id);
    fx('ring', x, y, { col: '#ffffff', dur: .6, r: 26 });
    if (!quiet) { const o = orbitOf(b); note(`${T.e} ${b.name}を置きました（速さ 秒速${(Math.hypot(vx, vy) * KMS).toFixed(1)}km・${o.bound ? '1周 ' + fyr(o.P) : '飛び去るコース'}）。`); }
    return b;
  }
  function placeCirc(r, ang, type, size, quiet, k) { const x = Math.cos(ang) * r, y = Math.sin(ang) * r, v = vcirc(r) * (k == null ? 1 : k); return place(x, y, y / r * v, -x / r * v, type, size, quiet); }
  function clearAll() { B = []; hist = []; FX = []; st.t = 0; st.placed = st.merged = st.broken = st.fell = st.escaped = 0; st.res = null; st.mark = MARK; st.warpTo = 0; st.banner = 99; nameN.rock = nameN.gas = nameN.ice = nameN.comet = 0; dirty = true; }
  function resetAll() { clearAll(); st.viewRT = defView(); st.play = true; note('🗑 ぜんぶ消しました。タップかドラッグで、星を置いてみよう。'); }
  function real() {
    clearAll(); setStar('g2', true);
    D.real.forEach((p, i) => { const ang = i * 2.399963 + .6, v = vcirc(p.a), x = Math.cos(ang) * p.a, y = Math.sin(ang) * p.a; add({ x, y, vx: y / p.a * v, vy: -x / p.a * v, type: p.type, me: p.me, name: p.n, col: p.col, real: true, ring: p.ring }); st.placed++; });
    st.viewRT = fitR(); st.play = true; if (st.speed < 5) setSpeed(5);
    note('🌍 本物の太陽系を置きました（水星〜海王星の8個）。右上の「帯のあたり」で、地球のあたりを拡大できます。');
  }
  function undo() {
    while (hist.length) { const id = hist.pop(), i = B.findIndex(b => b.id === id); if (i >= 0) { const b = B[i]; B.splice(i, 1); if (isP(b)) st.placed--; dirty = true; note('↩ ' + b.name + 'をとりのぞきました。'); return; } }
    note('↩ もどせる星がありません。');
  }
  function fitR() { let m = 0; for (const b of B) if (b.type !== 'debris') m = Math.max(m, Math.hypot(b.x, b.y)); return clamp(m * 1.12, defView() * .5, 60 * SC * 4); }

  // ---------- 重力の計算（リープフロッグ法。きざみは、いちばん短い「1周の時間」の1/240） ----------
  function accel() {
    const n = B.length; let pm = Infinity;
    for (let i = 0; i < n; i++) { const b = B[i], r2 = b.x * b.x + b.y * b.y, r = Math.sqrt(r2), k = -GMs / (r2 * r); b.ax = b.x * k; b.ay = b.y * k; const p = r2 * r / GMs; if (p < pm) pm = p; }
    for (let i = 0; i < n; i++) {
      const a = B[i];
      for (let j = i + 1; j < n; j++) {
        const c = B[j]; if (!a.m && !c.m) continue;
        const dx = c.x - a.x, dy = c.y - a.y, d2 = dx * dx + dy * dy + 1e-18, d = Math.sqrt(d2), inv = GM / (d2 * d);
        a.ax += dx * inv * c.m; a.ay += dy * inv * c.m; c.ax -= dx * inv * a.m; c.ay -= dy * inv * a.m;
        const p = d2 * d / (GM * (a.m + c.m)); if (p < pm) pm = p;
      }
    }
    nextDt = clamp(Math.sqrt(pm) * TAU / 240, 5e-6, .02);
  }
  function segMin(x0, y0, x1, y1) { const dx = x1 - x0, dy = y1 - y0, l2 = dx * dx + dy * dy; let t = l2 ? -(x0 * dx + y0 * dy) / l2 : 0; t = clamp(t, 0, 1); return Math.hypot(x0 + dx * t, y0 + dy * t); }
  function stepOnce(dt) {
    const n = B.length, h = dt / 2;
    for (let i = 0; i < n; i++) { const b = B[i]; b.vx += b.ax * h; b.vy += b.ay * h; b.px = b.x; b.py = b.y; b.x += b.vx * dt; b.y += b.vy * dt; }
    accel();
    for (let i = 0; i < n; i++) { const b = B[i]; b.vx += b.ax * h; b.vy += b.ay * h; }
    st.t += dt;
    let ch = false; const spawn = [];
    for (let i = 0; i < n; i++) {
      const b = B[i];
      if (b.life < st.t) { b.dead = true; ch = true; continue; }
      if (segMin(b.px, b.py, b.x, b.y) < R_STAR) { fall(b); ch = true; continue; }
      const r2 = b.x * b.x + b.y * b.y;
      if (r2 > ESC_R * ESC_R) { const r = Math.sqrt(r2); if ((b.vx * b.vx + b.vy * b.vy) / 2 - GMs / r > 0 || r > ESC_R * 20) { escape(b); ch = true; continue; } }
      const dx = b.x - b.tx, dy = b.y - b.ty; if (dx * dx + dy * dy > r2 * 3.2e-4) { const t = b.trail, mx = b.type === 'debris' ? 60 : b.type === 'comet' ? 520 : 660; t.push(b.x, b.y); if (t.length > mx) t.splice(0, 2); b.tx = b.x; b.ty = b.y; }
    }
    for (let i = 0; i < n; i++) {
      const a = B[i]; if (a.dead) continue;
      for (let j = i + 1; j < n; j++) {
        const c = B[j]; if (c.dead || (!a.m && !c.m)) continue;
        const rs = rcOf(a) + rcOf(c), dx = a.x - c.x, dy = a.y - c.y;
        if (segMin(a.px - c.px, a.py - c.py, dx, dy) < rs) { hit(a, c, spawn); ch = true; if (a.dead) break; }
      }
    }
    if (ch || spawn.length) { B = B.filter(b => !b.dead); for (const s of spawn) add(s); accel(); dirty = false; }
  }
  function fall(b) {
    b.dead = true; if (b.type === 'debris') return;
    st.flare = 1; fx('ring', 0, 0, { col: st.star.col, dur: .9, r: 70 }); fx('flash', 0, 0, { col: '#fff7d6', dur: .5, r: 60 }); sparks(0, 0, 18, st.star.col, 120);
    if (isP(b)) { st.fell++; st.shake = Math.max(st.shake, 5); }
    note(`🔥 ${b.name}が、星に落ちてのみこまれました。`); fx('text', b.px, b.py, { txt: '星に落ちた！', col: '#fdba74', dur: 1.8 });
  }
  function escape(b) {
    b.dead = true; if (b.type === 'debris') return;
    if (isP(b)) st.escaped++;
    note(`💨 ${b.name}が、遠くへ飛び去りました。`); fx('text', b.x, b.y, { txt: b.name + ' 飛び去った', col: '#93c5fd', dur: 2.2 });
  }
  function debris(x, y, vx, vy, rs, vrel, col, spawn) {
    const have = B.filter(b => b.type === 'debris' && !b.dead).length + spawn.length, n = Math.min(10, MAX_D - have), P = periodAt(Math.hypot(x, y));
    for (let i = 0; i < n; i++) { const a = R0() * TAU, k = vrel * (.15 + .35 * R0()); spawn.push({ x: x + Math.cos(a) * rs * 1.5, y: y + Math.sin(a) * rs * 1.5, vx: vx + Math.cos(a) * k, vy: vy + Math.sin(a) * k, type: 'debris', me: 0, name: '破片', col: col, life: st.t + P * (1.5 + R0() * 5) }); }
  }
  function hit(a, c, spawn) {
    if (!a.m || !c.m) { const s = a.m ? c : a, big = a.m ? a : c; s.dead = true; fx('flash', s.x, s.y, { col: '#e0f2fe', dur: .35, r: 16 }); sparks(s.x, s.y, 8, '#bae6fd', 70); if (s.type === 'comet') note(`☄️ ${s.name}が、${big.name}にぶつかりました。`); return; }
    const big = a.m >= c.m ? a : c, sm = big === a ? c : a, M = a.m + c.m;
    const vrelAU = Math.hypot(a.vx - c.vx, a.vy - c.vy), vrel = vrelAU * KMS, ve = vescOf(big);
    const cx = (a.x * a.m + c.x * c.m) / M, cy = (a.y * a.m + c.y * c.m) / M, cvx = (a.vx * a.m + c.vx * c.m) / M, cvy = (a.vy * a.m + c.vy * c.m) / M, rs = rcOf(a) + rcOf(c);
    if (vrel <= D.BREAK_K * ve) {
      big.x = cx; big.y = cy; big.vx = cvx; big.vy = cvy; big.me += sm.me; big.m += sm.m; sm.dead = true; st.merged++;
      fx('flash', cx, cy, { col: '#fff3c4', dur: .55, r: 46 }); fx('ring', cx, cy, { col: '#fde68a', dur: .8, r: 60 }); sparks(cx, cy, 22, '#fde68a', 110); st.shake = Math.max(st.shake, 4);
      note(`💥 ${big.name}と${sm.name}がぶつかって合体！（秒速${vrel.toFixed(1)}km）重さは地球の${fme(big.me)}倍に。`); fx('text', cx, cy, { txt: '合体！', col: '#fde68a', dur: 1.6 });
    } else {
      const both = sm.m / big.m > D.BOTH_K;
      sm.dead = true; st.broken++; debris(cx, cy, cvx, cvy, rs, vrelAU, colOf(sm), spawn);
      if (both) { big.dead = true; st.broken++; debris(cx, cy, cvx, cvy, rs, vrelAU, colOf(big), spawn); }
      fx('flash', cx, cy, { col: '#ffffff', dur: .7, r: 80 }); fx('ring', cx, cy, { col: '#fca5a5', dur: 1.1, r: 110 }); fx('ring', cx, cy, { col: '#fde68a', dur: .7, r: 60 }); sparks(cx, cy, 44, '#fdba74', 190); st.shake = Math.max(st.shake, 9);
      note(both ? `💥 ${big.name}と${sm.name}がはげしくぶつかって、両方とも破片に！（秒速${vrel.toFixed(1)}km）` : `💥 ${sm.name}が${big.name}にはげしくぶつかって、破片に！（秒速${vrel.toFixed(1)}km）`);
      fx('text', cx, cy, { txt: '破片に！', col: '#fca5a5', dur: 1.8 });
    }
  }
  function countHZ() { let n = 0, rk = 0; for (const b of B) if (isP(b) && zone(Math.hypot(b.x, b.y)) === 0) { n++; if (b.type === 'rock') rk++; } return [n, rk]; }
  function advance(yrs, budget) {
    if (!B.length) return 0;
    if (dirty) { accel(); dirty = false; }
    let left = yrs, n = 0; const t0 = performance.now();
    while (left > 1e-12 && B.length) {
      let dt = Math.min(left, nextDt);
      if (st.t < st.mark && st.t + dt >= st.mark) dt = Math.max(st.mark - st.t, 1e-10);
      stepOnce(dt); left -= dt;
      if (st.t >= st.mark - 1e-9) {
        st.t = st.mark; const hz = countHZ(); st.res = { year: st.mark, left: B.filter(isP).length, placed: st.placed, hz: hz[0], hzRock: hz[1], merged: st.merged, broken: st.broken, fell: st.fell, escaped: st.escaped };
        st.mark += MARK; st.banner = 0; for (let i = 0; i < 5; i++) fx('ring', 0, 0, { col: ['#a7f3d0', '#fde68a', '#bfdbfe'][i % 3], dur: .9 + i * .25, r: 90 + i * 50 });
      }
      if (budget && (++n & 15) === 0 && performance.now() - t0 > budget) break;
    }
    return yrs - left;
  }

  // ---------- えふぇくと ----------
  function fx(k, x, y, o) { if (FX.length > 320) FX.splice(0, FX.length - 320); FX.push(Object.assign({ k, x, y, age: 0, dur: 1, vx: 0, vy: 0 }, o)); }
  function sparks(x, y, n, col, sp) { for (let i = 0; i < n; i++) { const a = Math.random() * TAU, v = sp * (.25 + Math.random() * .75); fx('spark', x, y, { vx: Math.cos(a) * v, vy: Math.sin(a) * v, dur: .5 + Math.random() * .9, col, r: 1 + Math.random() * 1.8 }); } }

  // ---------- 描く ----------
  const cv = $('tkCv'), c = cv.getContext('2d');
  let W = 600, Hh = 400, CX = 300, CY = 200, S = 60, ZF = 1, GK = 1;
  function fit() { const w = cv.clientWidth || 600, h = cv.clientHeight || 400, d = Math.min(2, window.devicePixelRatio || 1), pw = Math.round(w * d), ph = Math.round(h * d); if (cv.width !== pw || cv.height !== ph) { cv.width = pw; cv.height = ph; } c.setTransform(d, 0, 0, d, 0, 0); W = w; Hh = h; CX = w / 2; CY = h / 2; S = Math.min(w, h) / 2 * .96 / st.viewR; ZF = clamp(Math.pow(S / 60, .3), .55, 1.25); GK = clamp(Math.min(w, h) / 440, .9, 1.3); }
  const X = x => CX + x * S, Y = y => CY + y * S;
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  const hex = s => [parseInt(s.slice(1, 3), 16), parseInt(s.slice(3, 5), 16), parseInt(s.slice(5, 7), 16)];
  const rgba = (s, a) => { const p = hex(s); return `rgba(${p[0]},${p[1]},${p[2]},${a})`; };
  function mix(a, b, t) { t = clamp(t, 0, 1); const A = hex(a), Bc = hex(b); return `rgb(${Math.round(lerp(A[0], Bc[0], t))},${Math.round(lerp(A[1], Bc[1], t))},${Math.round(lerp(A[2], Bc[2], t))})`; }
  function colOf(b) { if (b.real || b.type !== 'rock') return b.col; const z = zone(Math.hypot(b.x, b.y)); return z < 0 ? '#e2703f' : z > 0 ? '#cfe3f2' : '#3f8cff'; }
  function pill(text, x, y, align, col, size, bg) {
    size = size || 12; c.font = `700 ${size}px ${FONT}`; c.textBaseline = 'middle';
    const tw = c.measureText(text).width, w = tw + 14, hh = size + 10, x0 = clamp(align === 'c' ? x - w / 2 : align === 'r' ? x - w : x, 3, Math.max(3, W - w - 3)), y0 = clamp(y - hh / 2, 3, Hh - hh - 3);
    c.fillStyle = bg || 'rgba(15,23,42,.72)'; c.beginPath(); c.roundRect ? c.roundRect(x0, y0, w, hh, hh / 2) : c.rect(x0, y0, w, hh); c.fill();
    c.fillStyle = col || '#f8fafc'; c.textAlign = 'left'; c.fillText(text, x0 + 7, y0 + hh / 2 + .5);
  }
  const BG = []; for (let i = 0; i < 150; i++) BG.push([R0(), R0(), .4 + R0() * 1.1, R0() * TAU, .6 + R0() * 2.2, R0()]);
  let shoot = null, shootT = 4;
  function drawBg(dt) {
    const g = c.createRadialGradient(CX, CY, 0, CX, CY, Math.max(W, Hh) * .75); g.addColorStop(0, '#0b1230'); g.addColorStop(.6, '#060a1c'); g.addColorStop(1, '#02040c');
    c.fillStyle = g; c.fillRect(-20, -20, W + 40, Hh + 40);
    for (const s of BG) { const a = .35 + .45 * (.5 + .5 * Math.sin(TT * s[4] + s[3])); c.fillStyle = s[5] < .15 ? `rgba(255,214,170,${a})` : s[5] < .3 ? `rgba(170,200,255,${a})` : `rgba(255,255,255,${a})`; c.fillRect(s[0] * W, s[1] * Hh, s[2], s[2]); }
    shootT -= dt; if (shootT < 0 && !shoot) { shoot = { x: Math.random() * W, y: Math.random() * Hh * .5, a: .5 + Math.random() * .6, age: 0 }; shootT = 5 + Math.random() * 7; }
    if (shoot) { shoot.age += dt; const p = shoot.age / .7, x = shoot.x + Math.cos(shoot.a) * p * 170, y = shoot.y + Math.sin(shoot.a) * p * 170, gr = c.createLinearGradient(x, y, x - Math.cos(shoot.a) * 60, y - Math.sin(shoot.a) * 60); gr.addColorStop(0, `rgba(255,255,255,${.9 * (1 - p)})`); gr.addColorStop(1, 'rgba(255,255,255,0)'); c.strokeStyle = gr; c.lineWidth = 1.6; c.beginPath(); c.moveTo(x, y); c.lineTo(x - Math.cos(shoot.a) * 60, y - Math.sin(shoot.a) * 60); c.stroke(); if (p >= 1) shoot = null; }
  }
  function ringFill(r0, r1, style) { c.fillStyle = style; c.beginPath(); c.arc(CX, CY, r1, 0, TAU); c.arc(CX, CY, r0, 0, TAU, true); c.fill('evenodd'); }
  function drawHZ() {
    const h = st.star.hz, rv = h.rv * S, mg = h.mg * S, xg = h.xg * S, em = h.em * S;
    let g = c.createRadialGradient(CX, CY, 0, CX, CY, Math.max(rv, 1)); g.addColorStop(0, 'rgba(255,90,40,.22)'); g.addColorStop(1, 'rgba(255,90,40,0)'); c.fillStyle = g; c.beginPath(); c.arc(CX, CY, rv, 0, TAU); c.fill();
    g = c.createRadialGradient(CX, CY, em, CX, CY, em * 2.4); g.addColorStop(0, 'rgba(96,165,250,.10)'); g.addColorStop(1, 'rgba(96,165,250,0)'); ringFill(em, em * 2.4, g);
    ringFill(rv, em, 'rgba(52,211,153,.13)');
    g = c.createRadialGradient(CX, CY, mg, CX, CY, xg); g.addColorStop(0, 'rgba(52,211,153,.26)'); g.addColorStop(.5, 'rgba(45,212,191,.17)'); g.addColorStop(1, 'rgba(56,189,248,.20)'); ringFill(mg, xg, g);
    c.save(); c.lineWidth = 1.2; c.setLineDash([7, 7]);
    c.strokeStyle = 'rgba(110,231,183,.75)'; c.lineDashOffset = -TT * 9; c.beginPath(); c.arc(CX, CY, mg, 0, TAU); c.stroke();
    c.lineDashOffset = TT * 9; c.beginPath(); c.arc(CX, CY, xg, 0, TAU); c.stroke(); c.restore();
    // 水のきらめき
    if (xg - mg > 6) for (let i = 0; i < 14; i++) { const a = i * 2.399963 + TT * .04 * (i % 2 ? 1 : -1), rr = lerp(mg, xg, (i * .618) % 1), tw = .5 + .5 * Math.sin(TT * 2 + i * 1.7); c.fillStyle = `rgba(165,243,252,${.15 + .4 * tw})`; c.beginPath(); c.arc(CX + Math.cos(a) * rr, CY + Math.sin(a) * rr, 1.3, 0, TAU); c.fill(); }
    const ly = CY - (mg + xg) / 2;
    if (xg > 48 && ly > 20) pill('💧 水が液体でいられる帯', CX, Math.max(34, ly), 'c', '#d1fae5', 11, 'rgba(6,78,59,.72)');
  }
  function drawScale() {
    const cand = [.01, .02, .05, .1, .2, .5, 1, 2, 5, 10, 20, 50, 100]; let u = cand[0]; for (const v of cand) if (v * S <= 110) u = v;
    const x0 = 10, y0 = Hh - 14, w = u * S; c.strokeStyle = 'rgba(226,232,240,.8)'; c.lineWidth = 1.5; c.beginPath(); c.moveTo(x0, y0 - 4); c.lineTo(x0, y0); c.lineTo(x0 + w, y0); c.lineTo(x0 + w, y0 - 4); c.stroke();
    c.font = `700 10.5px ${FONT}`; c.fillStyle = 'rgba(226,232,240,.9)'; c.textAlign = 'left'; c.textBaseline = 'bottom'; c.fillText(u + 'au' + (u === 1 ? '（太陽〜地球のきょり）' : ''), x0 + 2, y0 - 5);
  }
  function drawTrail(b) {
    const t = b.trail, n = t.length / 2; if (n < 1) return; const G = 7;
    c.strokeStyle = colOf(b); c.lineWidth = b.type === 'comet' ? .9 : b.type === 'debris' ? .7 : 1.5; c.lineJoin = 'round';
    for (let g = 0; g < G; g++) {
      const i0 = Math.floor(n * g / G), i1 = Math.min(n - 1, Math.floor(n * (g + 1) / G)); if (i1 < i0) continue;
      c.globalAlpha = (g + 1) / G * (b.type === 'debris' ? .5 : .8); c.beginPath(); c.moveTo(X(t[2 * i0]), Y(t[2 * i0 + 1]));
      for (let i = i0 + 1; i <= i1; i++) c.lineTo(X(t[2 * i]), Y(t[2 * i + 1]));
      if (g === G - 1) c.lineTo(X(b.x), Y(b.y)); c.stroke();
    }
    c.globalAlpha = 1;
  }
  function drawStar() {
    const s = st.star, rs = Math.max((7 + 9 * Math.sqrt(s.R)) * ZF * GK, R_STAR * S), pu = 1 + .04 * Math.sin(TT * 2.3) + st.flare * .6;
    c.save(); c.globalCompositeOperation = 'lighter';
    let g = c.createRadialGradient(CX, CY, rs * .4, CX, CY, rs * 7 * pu); g.addColorStop(0, rgba(s.col, .6)); g.addColorStop(.22, rgba(s.col, .2)); g.addColorStop(1, rgba(s.col, 0)); c.fillStyle = g; c.beginPath(); c.arc(CX, CY, rs * 7 * pu, 0, TAU); c.fill();
    c.translate(CX, CY); c.rotate(TT * .06); c.fillStyle = rgba(s.col, .13);
    for (let i = 0; i < 12; i++) { const a = i / 12 * TAU, L = rs * (2.3 + .7 * Math.sin(TT * 1.6 + i * 2.1)) * pu; c.beginPath(); c.moveTo(Math.cos(a - .12) * rs * .8, Math.sin(a - .12) * rs * .8); c.lineTo(Math.cos(a) * L, Math.sin(a) * L); c.lineTo(Math.cos(a + .12) * rs * .8, Math.sin(a + .12) * rs * .8); c.fill(); }
    c.restore();
    const g2 = c.createRadialGradient(CX - rs * .25, CY - rs * .25, rs * .1, CX, CY, rs); g2.addColorStop(0, '#ffffff'); g2.addColorStop(.55, s.col); g2.addColorStop(1, mix(s.col, '#ff5a1f', .35)); c.fillStyle = g2; c.beginPath(); c.arc(CX, CY, rs * (1 + st.flare * .15), 0, TAU); c.fill();
    return rs;
  }
  const glyphR = b => b.type === 'comet' ? (2.4 * ZF + .6) * GK : b.type === 'debris' ? 1.3 : Math.max((4 + 3 * Math.log10(1 + b.me * 3)) * ZF * GK, rcOf(b) * S);
  function drawComet(b, x, y, r) {
    const d = Math.hypot(b.x, b.y), ux = b.x / d, uy = b.y / d, f = st.star.hz.mg / d, L = clamp(62 * f, 0, 120) * (ZF * .8 + .2);
    if (L > 5) {
      const sp = Math.hypot(b.vx, b.vy) || 1, wx = -b.vx / sp, wy = -b.vy / sp, px = -uy, py = ux;
      // ちりの尾（軌道のうしろへ少し曲がる）
      let g = c.createLinearGradient(x, y, x + (ux * .8 + wx * .5) * L * .8, y + (uy * .8 + wy * .5) * L * .8); g.addColorStop(0, 'rgba(255,236,179,.55)'); g.addColorStop(1, 'rgba(255,236,179,0)');
      c.fillStyle = g; c.beginPath(); c.moveTo(x + px * r * 1.2, y + py * r * 1.2); c.quadraticCurveTo(x + ux * L * .5 + wx * L * .1, y + uy * L * .5 + wy * L * .1, x + (ux * .8 + wx * .55) * L * .85, y + (uy * .8 + wy * .55) * L * .85); c.quadraticCurveTo(x + ux * L * .35, y + uy * L * .35, x - px * r * 1.2, y - py * r * 1.2); c.fill();
      // ガスの尾（星とまっすぐ反対向き）
      g = c.createLinearGradient(x, y, x + ux * L, y + uy * L); g.addColorStop(0, 'rgba(147,197,253,.85)'); g.addColorStop(1, 'rgba(147,197,253,0)');
      c.fillStyle = g; c.beginPath(); c.moveTo(x + px * r * .9, y + py * r * .9); c.lineTo(x + ux * L, y + uy * L); c.lineTo(x - px * r * .9, y - py * r * .9); c.fill();
      if (Math.random() < .5 * Math.min(1, f)) fx('spark', b.x, b.y, { vx: (ux + (Math.random() - .5) * .5) * 40, vy: (uy + (Math.random() - .5) * .5) * 40, dur: .7 + Math.random() * .6, col: Math.random() < .5 ? '#bfdbfe' : '#fef3c7', r: .9 });
    }
    const g2 = c.createRadialGradient(x, y, 0, x, y, r * 3.2); g2.addColorStop(0, 'rgba(255,255,255,1)'); g2.addColorStop(.3, 'rgba(224,242,254,.7)'); g2.addColorStop(1, 'rgba(224,242,254,0)'); c.fillStyle = g2; c.beginPath(); c.arc(x, y, r * 3.2, 0, TAU); c.fill();
  }
  function drawPlanet(b, x, y, r) {
    const col = colOf(b), a = Math.atan2(-b.y, -b.x), hx = x + Math.cos(a) * r * .45, hy = y + Math.sin(a) * r * .45, inZ = zone(Math.hypot(b.x, b.y)) === 0;
    if (inZ) { const pu = .5 + .5 * Math.sin(TT * 3 + b.seed); c.strokeStyle = `rgba(103,232,249,${.4 + .35 * pu})`; c.lineWidth = 1.4; c.beginPath(); c.arc(x, y, r + 2.5 + pu * 2, 0, TAU); c.stroke(); }
    if (b.ring) { c.strokeStyle = 'rgba(240,222,170,.75)'; c.lineWidth = Math.max(1, r * .22); c.beginPath(); c.ellipse(x, y, r * 1.9, r * .6, -.35, Math.PI, TAU); c.stroke(); }
    const g = c.createRadialGradient(hx, hy, r * .05, x, y, r); g.addColorStop(0, mix(col, '#ffffff', .6)); g.addColorStop(.55, col); g.addColorStop(1, mix(col, '#00000f', .75));
    c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill();
    if (r > 3.5 && (b.type === 'gas' || (b.type === 'rock' && !b.real && inZ))) {
      c.save(); c.beginPath(); c.arc(x, y, r, 0, TAU); c.clip();
      if (b.type === 'gas') { c.globalAlpha = .2; c.fillStyle = '#5b3a1e'; for (let i = -2; i <= 2; i++) c.fillRect(x - r, y + i * r * .4 - r * .08, r * 2, r * .17); }
      else { c.globalAlpha = .7; c.fillStyle = '#4ade80'; c.beginPath(); c.ellipse(x - r * .25 + Math.sin(b.seed) * r * .2, y + r * .1, r * .38, r * .28, b.seed, 0, TAU); c.fill(); c.globalAlpha = .55; c.fillStyle = '#ffffff'; c.beginPath(); c.ellipse(x + r * .2, y - r * .35, r * .45, r * .12, .3, 0, TAU); c.fill(); }
      c.restore();
    }
    if (b.ring) { c.strokeStyle = 'rgba(240,222,170,.9)'; c.lineWidth = Math.max(1, r * .22); c.beginPath(); c.ellipse(x, y, r * 1.9, r * .6, -.35, 0, Math.PI); c.stroke(); }
  }
  function drawFX(dt) {
    for (let i = FX.length - 1; i >= 0; i--) {
      const f = FX[i]; f.age += dt; const p = f.age / f.dur; if (p >= 1) { FX.splice(i, 1); continue; }
      const x = X(f.x) + f.vx * f.age * (1 - .45 * p), y = Y(f.y) + f.vy * f.age * (1 - .45 * p);
      if (f.k === 'flash') { c.save(); c.globalCompositeOperation = 'lighter'; const R = f.r * (.4 + .9 * p), g = c.createRadialGradient(x, y, 0, x, y, R); g.addColorStop(0, rgba(f.col, .95 * (1 - p))); g.addColorStop(.4, rgba(f.col, .45 * (1 - p))); g.addColorStop(1, rgba(f.col, 0)); c.fillStyle = g; c.beginPath(); c.arc(x, y, R, 0, TAU); c.fill(); c.restore(); }
      else if (f.k === 'ring') { c.strokeStyle = rgba(f.col, .85 * (1 - p)); c.lineWidth = 2.5 * (1 - p) + .5; c.beginPath(); c.arc(x, y, Math.max(0, f.r * (1 - Math.pow(Math.max(0, 1 - p), 2.2))), 0, TAU); c.stroke(); }
      else if (f.k === 'spark') { c.fillStyle = rgba(f.col, 1 - p); c.beginPath(); c.arc(x, y, f.r * (1 - p * .5), 0, TAU); c.fill(); }
      else if (f.k === 'text') { c.globalAlpha = p < .15 ? p / .15 : 1 - Math.max(0, (p - .6) / .4); pill(f.txt, clamp(x, 50, W - 50), clamp(y - 16 - p * 22, 46, Hh - 30), 'c', f.col, 12, 'rgba(15,23,42,.82)'); c.globalAlpha = 1; }
    }
  }
  // 置く前の道すじの予想（星の重力だけで計算）
  function predict(x, y, vx, vy) {
    const pts = [x, y], o = orbitOf({ x, y, vx, vy }); let t = 0, hit = false; const lim = st.viewR * 6;
    for (let i = 0; i < 900; i++) {
      const r = Math.hypot(x, y); if (r < R_STAR) { hit = true; break; } if (r > lim) break;
      const dt = periodAt(r) / 90, k = -GMs / (r * r * r); vx += x * k * dt; vy += y * k * dt; x += vx * dt; y += vy * dt; t += dt; pts.push(x, y);
      if (o.bound && t > o.P * 1.02) break;
    }
    return { pts, hit, bound: o.bound, P: o.P };
  }
  let drag = null, pinch = null; const PT = new Map();
  function dragVel(d) { const r = Math.hypot(d.x0, d.y0), k = 1 / (.15 * periodAt(r)); return [(d.x1 - d.x0) * k, (d.y1 - d.y0) * k]; }
  function drawDrag() {
    if (!drag) return; const x0 = X(drag.x0), y0 = Y(drag.y0), x1 = X(drag.x1), y1 = Y(drag.y1), far = Math.hypot(x1 - x0, y1 - y0) > 8;
    const T = TYPES[st.type], sz = T.sizes[st.size], gb = { type: st.type, me: sz ? sz.me : 0, m: sz ? 1 : 0, x: drag.x0, y: drag.y0, real: false, col: PAL[st.type][0], seed: 1, ring: false };
    if (drag.pred) { const p = drag.pred.pts; c.save(); c.setLineDash([4, 5]); c.lineWidth = 1.4; c.strokeStyle = drag.pred.hit ? 'rgba(252,165,165,.95)' : drag.pred.bound ? 'rgba(187,247,208,.95)' : 'rgba(253,230,138,.95)'; c.beginPath(); c.moveTo(X(p[0]), Y(p[1])); for (let i = 2; i < p.length; i += 2) c.lineTo(X(p[i]), Y(p[i + 1])); c.stroke(); c.restore(); }
    c.globalAlpha = .9; if (st.type === 'comet') drawComet(Object.assign(gb, { vx: 0, vy: 0 }), x0, y0, 3); else drawPlanet(gb, x0, y0, glyphR(gb)); c.globalAlpha = 1;
    if (far) {
      c.strokeStyle = '#ffffff'; c.fillStyle = '#ffffff'; c.lineWidth = 2; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke();
      const a = Math.atan2(y1 - y0, x1 - x0); c.beginPath(); c.moveTo(x1, y1); c.lineTo(x1 - Math.cos(a - .45) * 10, y1 - Math.sin(a - .45) * 10); c.lineTo(x1 - Math.cos(a + .45) * 10, y1 - Math.sin(a + .45) * 10); c.fill();
      const v = dragVel(drag), sp = Math.hypot(v[0], v[1]), pr = drag.pred;
      pill(`秒速${(sp * KMS).toFixed(1)}km ・ ${pr && pr.hit ? '星に落ちる' : pr && !pr.bound ? '飛び去る' : pr ? '1周 ' + fyr(pr.P) : ''}`, x1, y1 - 24, 'c', pr && pr.hit ? '#fecaca' : pr && !pr.bound ? '#fde68a' : '#bbf7d0', 11.5);
    } else pill('はなすと、まるく回る速さで置く', x0, y0 - 24, 'c', '#bbf7d0', 11.5);
  }
  function drawHud() {
    pill(`⏱ ${st.t < 100 ? st.t.toFixed(1) : Math.floor(st.t).toLocaleString('ja-JP')}年`, 8, 20, 'l', '#f8fafc', 12.5);
    const w = 96, p = clamp(1 - (st.mark - st.t) / MARK, 0, 1); c.fillStyle = 'rgba(148,163,184,.35)'; c.fillRect(10, 36, w, 4); c.fillStyle = '#6ee7b7'; c.fillRect(10, 36, w * p, 4);
    c.font = `700 10px ${FONT}`; c.fillStyle = 'rgba(226,232,240,.85)'; c.textAlign = 'left'; c.textBaseline = 'top'; c.fillText(st.mark + '年まで', 10, 43);
    if (!st.play && !st.warpTo) pill('⏸ 一時停止中', CX, Hh - 22, 'c', '#fde68a', 12);
    else if (st.warpTo) pill('⏩ ' + st.warpTo + '年後まで早送り中…', CX, Hh - 22, 'c', '#bfdbfe', 12);
    if (!B.length && !drag) { const b = .5 + .5 * Math.sin(TT * 3); c.globalAlpha = .7 + .3 * b; pill('👆 タップ＝まるく回る ／ ドラッグ＝向きと速さ', CX, CY + Math.min(Hh * .3, 110), 'c', '#f8fafc', 12.5, 'rgba(67,56,202,.85)'); c.globalAlpha = 1; }
    if (st.banner < 7 && st.res) { const p2 = st.banner, a = p2 < .4 ? p2 / .4 : p2 > 6 ? 7 - p2 : 1; c.globalAlpha = a; pill(`🎉 ${st.res.year}年たった！ 残った惑星 ${st.res.left}／${st.res.placed}個`, CX, 70, 'c', '#052e16', Math.min(16, W / 24), 'rgba(167,243,208,.96)'); c.globalAlpha = 1; }
  }
  function render(dt) {
    st.viewR += (st.viewRT - st.viewR) * (1 - Math.exp(-dt * 6)); if (Math.abs(st.viewRT - st.viewR) < st.viewRT * 1e-4) st.viewR = st.viewRT;
    fit(); st.flare *= Math.exp(-dt * 2.2); st.shake *= Math.exp(-dt * 7); st.banner += dt;
    c.save(); if (st.shake > .2) c.translate((Math.random() - .5) * st.shake, (Math.random() - .5) * st.shake);
    drawBg(dt); drawHZ(); drawScale();
    for (const b of B) drawTrail(b);
    const rs = drawStar();
    const many = B.length > 14;
    for (const b of B) {
      const x = X(b.x), y = Y(b.y); if (x < -60 || y < -60 || x > W + 60 || y > Hh + 60) continue;
      const r = glyphR(b);
      if (b.type === 'debris') { c.fillStyle = rgba(b.col.startsWith('#') ? b.col : '#fbbf24', .9); c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); continue; }
      if (b.type === 'comet') drawComet(b, x, y, r); else drawPlanet(b, x, y, r);
      if (!many && Math.hypot(x - CX, y - CY) > rs + 16) { c.font = `700 10.5px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'top'; c.fillStyle = 'rgba(2,6,23,.7)'; c.fillText(b.name, x + 1, y + r + 4); c.fillStyle = 'rgba(241,245,249,.95)'; c.fillText(b.name, x, y + r + 3); }
    }
    drawFX(dt); drawDrag(); c.restore(); drawHud();
  }

  // ---------- 文字の表示 ----------
  const fyr = p => !isFinite(p) ? '—' : p < 1 ? Math.round(p * 365.25) + '日' : p < 10 ? p.toFixed(2) + '年' : p < 100 ? p.toFixed(1) + '年' : Math.round(p).toLocaleString('ja-JP') + '年';
  const fau = v => (v < .1 ? v.toFixed(3) : v < 10 ? v.toFixed(2) : v.toFixed(1)) + 'au';
  const fme = v => v < .1 ? v.toFixed(3) : v < 10 ? v.toFixed(2) : v < 100 ? v.toFixed(1) : Math.round(v).toLocaleString('ja-JP');
  const fbai = v => v < .01 ? v.toFixed(4) : v < .1 ? v.toFixed(3) : v < 10 ? v.toFixed(2) : v.toFixed(1);
  const setTxt = (id, s) => { const e = $(id); if (e.textContent !== s) e.textContent = s; };
  let lastList = '', lastTxt = 0, lastNoteN = -1;
  function updateText(force) {
    if (!force && TT - lastTxt < .2) return; lastTxt = TT;
    const pl = B.filter(isP), hz = countHZ(), cm = B.filter(b => b.type === 'comet').length;
    setTxt('sT', st.t < 100 ? st.t.toFixed(1) + '年' : Math.floor(st.t).toLocaleString('ja-JP') + '年'); setTxt('sTs', st.t < MARK ? `${MARK}年まで あと${(MARK - st.t).toFixed(0)}年` : `次は${st.mark}年`);
    setTxt('sP', `${pl.length}個`); setTxt('sPs', `置いたのは${st.placed}個` + (cm ? `・彗星${cm}個` : ''));
    setTxt('sH', `${hz[0]}個`); setTxt('sHs', hz[0] ? `うち岩石の星 ${hz[1]}個` : '緑の帯の中に置いてみよう');
    const ev = st.merged + st.broken + st.fell + st.escaped; setTxt('sE', ev ? `${ev}回` : 'なし'); setTxt('sEs', `合体${st.merged}・破片${st.broken}・落下${st.fell}・飛び去り${st.escaped}`);
    if (lastNoteN !== st.noteN) { lastNoteN = st.noteN; $('tkNote').textContent = st.note; }
    const rb = $('tkRes');
    if (st.res) { const r = st.res, msg = !r.placed ? '' : r.left === r.placed && r.placed >= 3 ? 'あんていした太陽系です！' : r.left === 0 ? '惑星はぜんぶなくなってしまいました…' : r.left < r.placed ? 'いくつかの惑星は、いなくなりました。' : '';
      const h = `🎉 <b>${r.year}年後</b>：置いた惑星 ${r.placed}個のうち、<b>${r.left}個</b>が残りました。水の帯の中は <b>${r.hz}個</b>（うち岩石の星 ${r.hzRock}個）。${msg}`; if (rb.hidden || rb.dataset.k !== h) { rb.innerHTML = h; rb.dataset.k = h; rb.hidden = false; } }
    else if (!rb.hidden) rb.hidden = true;
    setTxt('tkFit', st.viewRT > defView() * 1.3 ? '帯のあたり' : '全体'); setTxt('tkWarp', `⏩ ${st.mark}年後まで進める`); setTxt('tkPlay', st.play || st.warpTo ? '⏸ 一時停止' : '▶ 動かす');
    let h = '';
    for (const b of pl) { const o = orbitOf(b), z = zone(o.r); h += `<li><i style="background:${colOf(b)}"></i><div><b>${b.name}</b><span>重さ 地球の${fme(b.me)}倍・星から${fau(o.r)}・${o.bound ? '1周 ' + fyr(o.P) : '飛び去るコース'}</span></div><em style="color:${z < 0 ? '#c2410c' : z > 0 ? '#1d4ed8' : '#047857'}">${z < 0 ? '🔥 熱すぎ' : z > 0 ? '❄️ 寒すぎ' : '💧 帯の中'}</em></li>`; }
    if (!h) h = '<li style="grid-template-columns:1fr"><span>まだ惑星がありません。上の黒い画面をタップして置いてみよう。</span></li>';
    if (h !== lastList) { lastList = h; $('tkList').innerHTML = h; }
  }
  function uiStar() {
    const s = st.star;
    $('tkStar').querySelectorAll('button').forEach(b => b.classList.toggle('on', b.dataset.k === s.k));
    $('tkStarInfo').innerHTML = `<b>${s.n}</b>（${s.sp}）：重さは太陽の${s.m.toFixed(2)}倍、表面の温度は約${Math.round(s.T).toLocaleString('ja-JP')}K、明るさは太陽の${fbai(s.L)}倍。水が液体でいられる帯は、星から <b>${fau(s.hz.mg)}〜${fau(s.hz.xg)}</b>${s.clamp ? '（めやす）' : ''}。`;
  }
  function uiType() {
    $('tkType').querySelectorAll('button').forEach(b => b.classList.toggle('on', b.dataset.k === st.type));
    const T = TYPES[st.type]; st.size = clamp(st.size, 0, Math.max(0, T.sizes.length - 1));
    $('tkSize').innerHTML = T.sizes.length ? '<span class="tk-lab">大きさ</span>' + T.sizes.map((z, i) => `<button type="button" data-i="${i}" class="${i === st.size ? 'on' : ''}">${z.n}<small style="font-weight:600;opacity:.75">（地球の${fme(z.me)}倍）</small></button>`).join('') : '<span class="tk-lab">彗星は、氷とちりでできた小さな天体。星に近づくと尾がのびます。細長い軌道になるように、おそめの速さで置いてみよう。</span>';
  }
  const SPD = [['ゆっくり', .25], ['ふつう', 1], ['早送り', 5], ['超早送り', 25]];
  function setSpeed(v) { st.speed = v; $('tkSpd').querySelectorAll('button').forEach(b => b.classList.toggle('on', +b.dataset.v === v)); }

  // ---------- 操作 ----------
  $('tkStar').innerHTML = '<span class="tk-lab">星</span>' + STARS.map(s => `<button type="button" data-k="${s.k}"><i style="background:${s.col};color:${s.col}"></i>${s.n}</button>`).join('');
  $('tkStar').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { setStar(b.dataset.k); note(`⭐ 中心の星を「${st.star.n}」にしました。水の帯は ${fau(st.star.hz.mg)}〜${fau(st.star.hz.xg)}。`); } });
  $('tkType').innerHTML = '<span class="tk-lab">種類</span>' + Object.keys(TYPES).map(k => `<button type="button" data-k="${k}">${TYPES[k].e} ${TYPES[k].n}</button>`).join('');
  $('tkType').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.type = b.dataset.k; uiType(); } });
  $('tkSize').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.size = +b.dataset.i; uiType(); } });
  $('tkSpd').insertAdjacentHTML('beforeend', SPD.map(([n, v]) => `<button type="button" data-v="${v}">${n}</button>`).join(''));
  $('tkSpd').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { setSpeed(+b.dataset.v); st.play = true; st.warpTo = 0; } });
  $('tkPlay').addEventListener('click', () => { if (st.warpTo) { st.warpTo = 0; st.play = false; } else st.play = !st.play; updateText(true); });
  $('tkWarp').addEventListener('click', () => { if (!B.length) { note('まず、惑星を1つ置いてみよう。'); return; } st.warpTo = st.mark; updateText(true); });
  $('tkReal').addEventListener('click', real);
  $('tkUndo').addEventListener('click', undo);
  $('tkReset').addEventListener('click', resetAll);
  const zoomBy = k => { st.viewRT = clamp(st.viewRT * k, st.star.hz.mg * .25, 60 * SC * 4); };
  $('tkZin').addEventListener('click', () => zoomBy(1 / 1.6)); $('tkZout').addEventListener('click', () => zoomBy(1.6));
  $('tkFit').addEventListener('click', () => { st.viewRT = st.viewRT > defView() * 1.3 || !B.length ? defView() : Math.max(fitR(), st.star.hz.xg * 1.15); updateText(true); });
  const pos = e => { const r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  cv.addEventListener('pointerdown', e => {
    if (e.pointerType === 'mouse' && e.button !== 0) return;
    try { cv.setPointerCapture(e.pointerId); } catch (_) {}
    const [x, y] = pos(e); PT.set(e.pointerId, [x, y]);
    if (PT.size === 1) { const ax = (x - CX) / S, ay = (y - CY) / S; drag = { id: e.pointerId, x0: ax, y0: ay, x1: ax, y1: ay, pred: null }; }
    else { drag = null; const p = [...PT.values()]; pinch = { d0: Math.hypot(p[0][0] - p[1][0], p[0][1] - p[1][1]) || 1, v0: st.viewRT }; }
    e.preventDefault();
  });
  cv.addEventListener('pointermove', e => {
    if (!PT.has(e.pointerId)) return; const [x, y] = pos(e); PT.set(e.pointerId, [x, y]);
    if (pinch && PT.size >= 2) { const p = [...PT.values()], d = Math.hypot(p[0][0] - p[1][0], p[0][1] - p[1][1]) || 1; st.viewRT = clamp(pinch.v0 * pinch.d0 / d, st.star.hz.mg * .25, 60 * SC * 4); }
    else if (drag && drag.id === e.pointerId) { drag.x1 = (x - CX) / S; drag.y1 = (y - CY) / S; if (Math.hypot(X(drag.x1) - X(drag.x0), Y(drag.y1) - Y(drag.y0)) > 8) { const v = dragVel(drag); drag.pred = predict(drag.x0, drag.y0, v[0], v[1]); } else drag.pred = null; }
  });
  function up(e, cancel) {
    if (!PT.has(e.pointerId)) return; PT.delete(e.pointerId); if (PT.size < 2) pinch = null;
    if (drag && drag.id === e.pointerId) {
      const d = drag; drag = null; if (cancel) return;
      if (Math.hypot(X(d.x1) - X(d.x0), Y(d.y1) - Y(d.y0)) > 8) { const v = dragVel(d); place(d.x0, d.y0, v[0], v[1], st.type, st.size); }
      else { const r = Math.hypot(d.x0, d.y0); if (r > 0) { const k = st.type === 'comet' ? .55 : 1, vc = vcirc(r) * k; place(d.x0, d.y0, d.y0 / r * vc, -d.x0 / r * vc, st.type, st.size); } }
      updateText(true);
    }
  }
  cv.addEventListener('pointerup', e => up(e, false)); cv.addEventListener('pointercancel', e => up(e, true));
  cv.addEventListener('contextmenu', e => e.preventDefault());

  // ---------- シェア ----------
  function shareText() {
    const pl = B.filter(isP).length, hz = countHZ()[0];
    if (st.res) return `🪐 自分だけの太陽系を作ったよ！ 中心は「${st.star.n}」。${st.res.year}年後、置いた惑星${st.res.placed}個のうち${st.res.left}個が残った。水が液体でいられる帯の中は${st.res.hz}個！`;
    if (pl) return `🪐 自分だけの太陽系を作っているよ！ 中心は「${st.star.n}」、惑星は${pl}個、水が液体でいられる帯の中は${hz}個。100年後に何個残るかな？`;
    return '🪐 星の重さをえらんで、惑星をドラッグで置くと、重力で回りはじめる！ 自分だけの太陽系を作ってみよう。';
  }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- はじめる ----------
  let vis = true;
  if ('IntersectionObserver' in window) new IntersectionObserver(es => es.forEach(e => vis = e.isIntersecting), { rootMargin: '120px' }).observe(cv);
  let tPrev = performance.now();
  function loop(now) {
    const dt = clamp((now - tPrev) / 1000, 0, .05); tPrev = now; TT += dt;
    if (vis) {
      if (st.warpTo) { if (!B.length) st.warpTo = 0; else { advance(st.warpTo - st.t, 13); if (st.t >= st.warpTo - 1e-9 || st.mark > st.warpTo) { st.warpTo = 0; st.play = false; } } }
      else if (st.play && B.length) advance(dt * st.speed, 11);
      render(dt);
    }
    updateText(false); requestAnimationFrame(loop);
  }
  setStar('g2'); st.viewR = st.viewRT; uiType(); setSpeed(1);
  // はじめの見本：帯の中の岩石の星1つと、彗星1つ
  placeCirc(1.25 * SC, -.6, 'rock', 1, true); placeCirc(2.5 * SC, 2.2, 'comet', 0, true, .5);
  note('👆 黒い画面をタップすると、その場所でまるく回る星が置けます。ドラッグすると、向きと速さを自分で決められます。');
  fit(); render(.016); updateText(true);
  requestAnimationFrame(loop);
  window.__t = {
    real, reset: resetAll, undo, star: k => { setStar(k); render(.016); updateText(true); },
    step(n) { const done = advance(+n, 0); st.viewR = st.viewRT; render(.016); updateText(true); return done; },
    place(o) { o = o || {}; const b = place(+o.x, +o.y, +o.vx || 0, +o.vy || 0, o.type || 'rock', o.size == null ? 1 : +o.size, true); render(.016); updateText(true); return b && b.id; },
    circ(r, deg, type, size, k) { const b = placeCirc(+r, (+deg || 0) * Math.PI / 180, type || 'rock', size == null ? 1 : +size, true, k); render(.016); updateText(true); return b && b.id; },
    set(o) { o = o || {}; if (o.play != null) { st.play = !!o.play; st.warpTo = 0; } if (o.speed != null) setSpeed(+o.speed); if (o.view != null) { st.viewRT = +o.view; st.viewR = st.viewRT; } if (o.type != null) { st.type = o.type; uiType(); } if (o.size != null) { st.size = +o.size; uiType(); } if (o.warp) st.warpTo = st.mark; render(.016); updateText(true); },
    predict, hz: () => st.star.hz,
    get s() {
      const hz = countHZ();
      return { t: st.t, play: st.play, speed: st.speed, mark: st.mark, star: { k: st.star.k, m: st.star.m, T: st.star.T, L: st.star.L, hz: st.star.hz }, GM, KMS, R_STAR, RC_K, ESC_R, dt: nextDt, viewR: st.viewR,
        bodies: B.map(b => { const o = orbitOf(b); return { id: b.id, name: b.name, type: b.type, me: b.me, x: b.x, y: b.y, r: o.r, v_kms: Math.hypot(b.vx, b.vy) * KMS, a: o.a, P: o.P, bound: o.bound, zone: zone(o.r), trail: b.trail.length / 2 }; }),
        planets: B.filter(isP).length, comets: B.filter(b => b.type === 'comet').length, debris: B.filter(b => b.type === 'debris').length, placed: st.placed, inHZ: hz[0], inHZRock: hz[1],
        merged: st.merged, broken: st.broken, fell: st.fell, escaped: st.escaped, res: st.res, fx: FX.length, note: st.note, share: shareText() };
    },
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


def build():
    url = f"{BASE}/sims/{SLUG}/"
    js = JS.replace("/*DATA*/null", json.dumps(DATA, ensure_ascii=False))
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
<meta property="og:title" content="{esc(OG_T.replace(chr(10), ""))}">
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
    <p class="tk-note" style="font-weight:400">{esc(NOTE)}</p>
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
    print(f"  GM={GM:.4f} au³/年²  1au/年={KMS:.4f}km/s  1auのまるい軌道 {V_C1:.2f}km/s  地球の速さ {V_E:.2f}km/s")
    for s in STARS:
        h = s["hz"]
        print(f"  {s['n']}（{s['sp']}） M={s['m']} T={s['T']:.0f} L={s['L']:.4g}  帯 {h['mg']:.3f}〜{h['xg']:.3f}au（広め {h['rv']:.3f}〜{h['em']:.3f}）")
