# -*- coding: utf-8 -*-
"""銀河を作ろう（2026-12-15・リクエスト「銀河を作る」）
   sims/ginga-tsukuru/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_ginga_tsukuru.py
   ① 銀河を育てる（星の数・回転・バルジ・ガス・うで・棒・ダークマター・むら → ガスの雲→ちぢむ→円盤→うで を早送り。ドラッグでかたむける。ハッブル分類・名前をつけて画像保存）
   ② うでのひみつ（巻きつき問題と密度波。星を1つ追いかける）
   ③ 回転曲線とダークマター（グラフ。ダークマターのスライダーと連動）
   ④ 天の川銀河とくらべる
   ※ sims/galaxy-collision/（2つの銀河の衝突）・sims/solar-system/（太陽系）とは別物。こちらは「材料と条件を決めて、1つの銀河を育てる」のが主役。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "ginga-tsukuru"
NAME = "銀河を作ろう"
CAT = "ふしぎ・現象"
TITLE = "銀河を作ろう｜回転・ガス・ダークマターを決めて渦巻銀河や楕円銀河を育てるシミュレーター（ハッブル分類・回転曲線）｜シミュラボ"
DESC = ("星の数・回転の強さ・バルジ・ガスの量・うでの本数・棒・ダークマターの量を決めると、ガスの雲がちぢんで円盤になり、うずまきのうでができるまでを早送りで見られる無料シミュレーター。"
        "回転が弱いと楕円銀河、強いと渦巻銀河になり、ハッブル分類（E0〜E7・S0・Sa〜Sc・SBa〜SBc・Irr）のどれに近いかがわかります。密度波と回転曲線（ダークマターの証拠）も学べます。")
OG_T = "銀河を作ろう｜材料と回転で、形が変わる"
OG_D = "ガスの雲から、自分だけの銀河を育てよう。回転が弱いと楕円銀河、強いと渦巻銀河。かたむけて横からも見られます。"
H1 = "銀河を作ろう<br>材料と回転で、形が変わる"
LEAD = ("銀河は、ガスの大きな雲がちぢんで、回りながら平らになってできたと考えられています。"
        "星の数、回転の強さ、ガスの量、ダークマターの量などを自分で決めて、1つの銀河を育ててみましょう。できた銀河は、ドラッグでかたむけて横からも見られます。")
NOTE = ("💌 このシミュレーターは、「銀河を作る」というリクエストにこたえて作りました。"
        "天の川銀河の数字は、国立天文台・NASA・ESAの資料で確かめたものを使っています。銀河の育ち方は、本物の重力の計算をかんたんにしたモデルです（くわしくは下の解説と参考資料）。")

# ---------- 定数（JS と同じ値。本文の数字はここで計算して入れる） ----------
G = 43009.1            # 万有引力定数。単位は kpc·(km/s)²／(太陽の重さの100億倍)（＝4.30091e-6 kpc·(km/s)²/太陽質量）
KPC_LY = 3261.56       # 1キロパーセク＝3261.56光年
T_UNIT = 9.7779        # 1 kpc ÷ 1 km/s ＝ 9.7779億年
SUN_R_LY = 25800       # 太陽から天の川銀河の中心までの距離 光年（国立天文台 VERA 2020）
SUN_V = 227            # 太陽の位置での銀河の回転の速さ km/s（国立天文台 VERA 2020）
SUN_R = SUN_R_LY / KPC_LY
MW_D_LY = 100000       # 天の川銀河の円盤の直径 光年（NASA「10万光年以上」・NASA Imagine「約10万光年」）
R_MW = MW_D_LY / 2 / KPC_LY        # 天の川ふうの銀河の半径 kpc
S_LIST = [20, 30, 50, 80, 100, 150, 200, 300, 500, 800, 1000, 1500, 2000, 3000, 4000]   # 星の数スライダーの目もり 億個
S_MW = 2000            # 「天の川ふう」の星の数 億個（ESA Gaia「20億個が約1%」＝約2000億個）
M_MW = 5.7             # 「天の川ふう」の星ぜんぶの重さ（太陽の100億倍の何倍か）※設定（めやす）
GAS_F = 0.35           # ガスのスライダーが100のとき、ガスの重さ＝星の重さの0.35倍 ※設定
MW_P = dict(si=S_LIST.index(S_MW), spin=70, bulge=18, gas=40, arms=4, bar=True, dm=100, lumpy=20)   # 「天の川ふう」の初期値 ※設定
E_SPIN = 35            # 回転の強さがこれより小さいと楕円銀河 ※設定
S0_GAS = 15            # ガスがこれより少ない円盤は、うでができない（レンズ状銀河）※設定
B_A, B_B = 45, 20      # バルジが45%以上＝a型、20%以上＝b型、それより小さい＝c型 ※設定
IRR_L, IRR_S = 60, 300  # むらが60以上で、星の数が300億個以下＝不規則銀河 ※設定
RC0 = 5.0              # ダークマターの広がりの大きさ kpc（天の川ふうのとき）※設定
T_CLOUD, T_COL, T_DONE = 2.0, 7.0, 13.0   # 早送りの場面わけ 億年（雲のまま／ちぢみ終わり／できあがり）※設定
C0 = 3.0               # はじめの雲は、できあがりの3倍の大きさ ※設定


def classify(p):
    if p["lumpy"] >= IRR_L and S_LIST[p["si"]] <= IRR_S: return "Irr"
    if p["spin"] < E_SPIN: return "E%d" % max(0, min(7, round(7 * p["spin"] / E_SPIN)))
    if p["gas"] < S0_GAS: return "SB0" if p["bar"] else "S0"
    return ("SB" if p["bar"] else "S") + ("a" if p["bulge"] >= B_A else "b" if p["bulge"] >= B_B else "c")


def model(p, v0sq):
    S = S_LIST[p["si"]]; t = classify(p); ell = t[0] == "E"; irr = t == "Irr"
    q = (S / S_MW) ** (1 / 3); fs = 0.6 + 0.4 * p["spin"] / MW_P["spin"]
    rout = R_MW * q * fs
    mstar = M_MW * S / S_MW; mgas = GAS_F * p["gas"] / 100 * mstar
    if ell: mb, md, ab, ad = mstar + mgas, 0.0, rout / 5, 1.0
    else:
        mb = p["bulge"] / 100 * mstar; md = mstar - mb + mgas
        ab = 0.5 * q * (1 + p["bulge"] / 100); ad = rout / (2.0 if irr else 4.38)
    return dict(S=S, type=t, rout=rout, mb=mb, md=md, ab=ab, ad=ad, rc=RC0 * q, v0sq=p["dm"] / 100 * v0sq * q * q)


def vparts(m, r):
    r2 = r * r
    vis = G * m["mb"] * r2 / (r2 + m["ab"] ** 2) ** 1.5 + G * m["md"] * r2 / (r2 + m["ad"] ** 2) ** 1.5
    dark = m["v0sq"] * r2 / (r2 + m["rc"] ** 2)
    return math.sqrt(vis), math.sqrt(dark), math.sqrt(vis + dark)


# ダークマターの強さは、「天の川ふう」のとき、太陽の位置（2万5800光年）で秒速227kmになるように決める
_m0 = model(MW_P, 0.0)
V0SQ = (SUN_V ** 2 - vparts(_m0, SUN_R)[0] ** 2) / (SUN_R ** 2 / (SUN_R ** 2 + RC0 ** 2))
MW_M = model(MW_P, V0SQ)
MW_NODM = model(dict(MW_P, dm=0), V0SQ)
SUN_T = 2 * math.pi * SUN_R / SUN_V * T_UNIT          # 2つの数字から計算した、太陽が1周する時間 億年
MW_EDGE = vparts(MW_M, MW_M["rout"]); MW_SUN = vparts(MW_M, SUN_R)
MW_DARK_FRAC = MW_EDGE[1] ** 2 / MW_EDGE[2] ** 2      # ふちより内側の重さのうち、ダークマターの割合（このモデル）

CONST = dict(G=G, KPC_LY=KPC_LY, T_UNIT=T_UNIT, SUN_R=SUN_R, SUN_R_LY=SUN_R_LY, SUN_V=SUN_V, R_MW=R_MW, S_LIST=S_LIST, S_MW=S_MW, M_MW=M_MW,
             GAS_F=GAS_F, MW_P=MW_P, E_SPIN=E_SPIN, S0_GAS=S0_GAS, B_A=B_A, B_B=B_B, IRR_L=IRR_L, IRR_S=IRR_S, RC0=RC0, V0SQ=V0SQ,
             T_CLOUD=T_CLOUD, T_COL=T_COL, T_DONE=T_DONE, C0=C0, SEED=20261215)


def ly(r): return r * KPC_LY


def man(x):
    """光年 → 「○.○万光年」"""
    return f"{x / 10000:.1f}万光年"


def curve_table():
    rows = ""
    for rl in (5000, 10000, SUN_R_LY, 40000, 50000):
        r = rl / KPC_LY; a = vparts(MW_M, r)
        rows += (f"<tr><td><b>{man(rl) if rl != SUN_R_LY else '2.58万光年（太陽の位置）'}</b></td><td>秒速{a[0]:.0f}km</td>"
                 f"<td>秒速{a[2]:.0f}km</td><td>{a[1] ** 2 / a[2] ** 2 * 100:.0f}%</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>中心からの距離</th><th>見える物質だけ<br>（ダークマター0）</th><th>ダークマターあり<br>（天の川ふう 1.0倍）</th>'
            '<th>内側の重さのうち<br>ダークマターの割合</th></tr></thead>' f'<tbody>{rows}</tbody></table></div>')


def rule_table():
    rows = [("不規則銀河（Irr）", f"「材料のむら」が{IRR_L}以上で、星の数が{IRR_S}億個以下", "小さくて、形がそろわない。あちこちで星が生まれる"),
            ("楕円銀河（E0〜E7）", f"「回転の強さ」が{E_SPIN}より小さい。数字は 7×回転÷{E_SPIN} を四捨五入", "回転が弱いので、円盤にならずまるいまま。回転が0でE0（まんまる）"),
            ("レンズ状銀河（S0・SB0）", f"回転が{E_SPIN}以上で、「ガスの量」が{S0_GAS}より少ない", "円盤はできるが、ガスが少なくて うでができない"),
            ("渦巻銀河 Sa・Sb・Sc", f"回転が{E_SPIN}以上、ガスが{S0_GAS}以上。バルジが{B_A}%以上でa、{B_B}%以上でb、それより小さいとc", "バルジが大きいほど、うでがきつく巻く"),
            ("棒渦巻銀河 SBa・SBb・SBc", "上と同じで、「棒」をありにする", "中心を横切る棒の両はしから、うでが出る")]
    return ('<div class="tbl-scroll"><table><thead><tr><th>できる銀河</th><th>このページの条件（設定・めやす）</th><th>形の特ちょう</th></tr></thead><tbody>'
            + "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows) + "</tbody></table></div>")


def hubble_table():
    rows = [("E0〜E7", "楕円銀河", "まるい形〜つぶれただ円の形。うでも円盤もない。数字は 10×（1−短い方の長さ÷長い方の長さ）で、E0がまんまる、E7がいちばんつぶれた形。古い星が多く、ガスやちりは少ない"),
            ("S0", "レンズ状銀河", "まん中のふくらみ（バルジ）と円盤はあるが、うでがない。渦巻銀河と楕円銀河の中間のような形"),
            ("Sa・Sb・Sc", "渦巻銀河", "円盤にうずまきのうでがある。Saはバルジが大きく、うでがきつく巻く。Scはバルジが小さく、うでがゆるく開く。Sbはその中間"),
            ("SBa・SBb・SBc", "棒渦巻銀河", "中心を横切る棒のような形があり、その両はしからうでが出る。a・b・cの意味は渦巻銀河と同じ"),
            ("Irr", "不規則銀河", "はっきりした円盤もだ円の形もない、形のそろわない銀河")]
    return ('<div class="tbl-scroll"><table><thead><tr><th>記号</th><th>種類</th><th>形の特ちょう</th></tr></thead><tbody>'
            + "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows) + "</tbody></table></div>")


def mw_table():
    rows = [("円盤の直径", "約10万光年", "NASA（10万光年以上）、NASA Imagine（約10万光年）"),
            ("星の数", "約1000億〜2000億個", "NASA Imagine（約1000億個）、ESA Gaia（20億個が約1%＝約2000億個）。数え方によって、はばがあります"),
            ("銀河の種類", "棒渦巻銀河", "NASA（天の川銀河もアンドロメダ銀河も棒渦巻銀河）。ハッブル分類では Sc または SBc とされることが多い（ウィキペディア英語版 Hubble sequence）"),
            ("太陽の場所", f"中心から約2万5800光年", "国立天文台 VERA（2020年）。NASAは「うでの上、中心からおよそ半分の所」と説明"),
            ("太陽の場所での回転の速さ", f"秒速約{SUN_V}km", "国立天文台 VERA（2020年）"),
            ("太陽が銀河を1周する時間", f"約{SUN_T:.1f}億年〜2.5億年",
             f"上の2つの数字から計算すると約{SUN_T:.1f}億年（円周 2×3.14×2万5800光年 ÷ 秒速{SUN_V}km）。NASAは約2.4億年、NASA Imagineは2.5億年")]
    return ('<div class="tbl-scroll"><table><thead><tr><th>天の川銀河</th><th>数字</th><th>出どころ</th></tr></thead><tbody>'
            + "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows) + "</tbody></table></div>")


_e3 = classify(dict(MW_P, spin=15)); _sp = classify(MW_P)
FAQ = [
    ("銀河は、どうやってできるのですか？",
     "宇宙のはじめのころにあった、ガスの大きな雲が、自分の重力でちぢんでできたと考えられています。雲がゆっくり回っていると、ちぢむにつれて回転が速くなり、"
     "回っている向きには広がったまま、上下にはつぶれて、平らな円盤になります。その中でガスから星が生まれ、うずまきのうでができます。"
     "本当の銀河は、小さな銀河がいくつも合体しながら、長い時間をかけて大きくなったと考えられています。このページは、そのうちの「1つの雲がちぢむ」ところだけを、かんたんにして見せています。"),
    ("渦巻銀河と楕円銀河は、何がちがうのですか？",
     "渦巻銀河は、平らな円盤が回っていて、うずまきのうでがあります。うでにはガスが多く、若い星が生まれています。"
     "楕円銀河は、まるい形やだ円の形で、うでも円盤もありません。星は年をとったものが多く、ガスやちりは少ししかありません（NASA）。"
     "このページでは、回転が弱いと楕円銀河、強いと渦巻銀河になります。本当の楕円銀河は、渦巻銀河どうしの衝突や合体でできたと考えられています（NASA）。"),
    ("ハッブル分類とは何ですか？",
     "天文学者のハッブルが考えた、銀河を見た目の形で分ける方法です。楕円銀河（E0〜E7）、レンズ状銀河（S0）、渦巻銀河（Sa・Sb・Sc）、棒渦巻銀河（SBa・SBb・SBc）、不規則銀河（Irr）に分けます。"
     "楽器の音叉（おんさ）のような形の図にならべるので、「ハッブルの音叉図」ともよばれます。形の分け方であって、銀河が育つ順番を表すものではありません。"),
    ("うずまきのうでは、同じ星がずっとならんでいるのですか？",
     "いいえ。銀河は、内側ほど短い時間で1周します。もし、うでが同じ星のならびだったら、数回転するうちに、ぐるぐるに巻きついてしまいます（巻きつき問題）。"
     "そこで、うでは「星やガスが混んでいる場所の波」（密度波）だと考えられています。道路の渋滞に似ていて、車（星）は入れかわっていくのに、渋滞（うで）の場所は残ります。"),
    ("ダークマター（暗黒物質）は、どうしてあるとわかるのですか？",
     "銀河の回る速さを、中心からの距離ごとにグラフにしたものを「回転曲線」といいます。見えている星やガスの重さだけなら、外側ほどおそく回るはずです。"
     "ところが本当の渦巻銀河は、外側でも速さがほとんど変わりません。1970年代に天文学者ヴェラ・ルービンが、渦巻銀河の外側の星を調べて、このことをはっきりさせました（NASA）。"
     "外側の星を引きとめておくには、見えない重さがたくさん必要です。これがダークマターです。正体は、まだわかっていません。"),
    ("天の川銀河は、どんな銀河ですか？",
     f"直径が約10万光年の棒渦巻銀河です。星の数は約1000億〜2000億個といわれます。太陽は中心から約2万5800光年の所にあり、秒速約{SUN_V}kmで回っています（国立天文台）。"
     f"1周するのに、約{SUN_T:.1f}億年〜2.5億年かかります。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "回る速さ（回転曲線）は、バルジ・円盤・ダークマターの重さから、重力の式で計算しています。「天の川ふう」のとき、太陽の位置で秒速227kmになるように、ダークマターの強さを決めました。"
     "ただし、星と星の間の重力を1つずつ計算しているわけではありません。星は、計算した速さで回るように動かしていて、うでは「混んでいる場所の波」の形を先に決めてかいています。"
     "どの条件でどの種類の銀河になるかの境目、育つまでの時間、星の重さなどは、このページで決めた設定（めやす）です。"),
]
REL = [("galaxy-collision", "🌌", "銀河衝突シミュレーター（2つの銀河がぶつかると？）"), ("solar-system", "🪐", "太陽系シミュレーター（惑星の公転）"),
       ("hoshi-ugoki", "✨", "星の1日・1年の動きシミュレーター"), ("hoshi-isshou", "⭐", "星の一生（HR図と恒星の進化）"),
       ("taiyoukei-tsukuru", "☀️", "自分だけの太陽系を作ろう"), ("black-hole", "🕳️", "ブラックホール 光の曲がり")]

QUIZ = [
    ("問1　ゆっくり回るガスの雲がちぢむと、回転はどうなる？",
     "<b>速くなる</b>。フィギュアスケートの選手が、うでをちぢめると速く回るのと同じです。①で「🌱 はじめから育てる」をおすと、ちぢむにつれて速く回るのが見られます。"),
    (f"問2　ほかの条件は「天の川ふう」のまま、回転の強さを15に下げると、どんな銀河になる？",
     f"<b>楕円銀河（{_e3}）</b>。回転が弱いと、平らな円盤になれず、まるい形のままになります。「天の川ふう」（回転70）のときは {_sp}（棒渦巻銀河）です。"),
    ("問3　うずまきのうでの正体は？",
     "<b>星やガスが混んでいる場所の波（密度波）</b>。同じ星がずっとうでにいるのではなく、星はうでに入っては出ていきます。②で星を1つ追いかけると、わかります。"),
    ("問4　ダークマターを0にすると、回転曲線の外側はどうなる？",
     f"<b>外側ほど下がる</b>。「天の川ふう」の場合、ふち（中心から5万光年）での速さは、ダークマターありで秒速{MW_EDGE[2]:.0f}km、なしで秒速{vparts(MW_NODM, MW_NODM['rout'])[2]:.0f}kmです（このモデルの計算）。本当の銀河は外側でも速さが変わらないので、ダークマターがあると考えられています。"),
    ("問5　太陽は、天の川銀河の中心から、どれくらいはなれている？",
     f"<b>約2万5800光年</b>（国立天文台）。秒速約{SUN_V}kmで回っていて、1周に約{SUN_T:.1f}億年〜2.5億年かかります。"),
]

ARTICLE = f"""
<h2>このシミュレーターでできること</h2>
<ul>
<li><b>① 銀河を育てる</b>：星の数、回転の強さ、中心のふくらみ（バルジ）、ガスの量、うでの本数、棒、ダークマターの量、材料のむら、を決めると、その場で銀河の形が変わります。「🌱 はじめから育てる」をおすと、ガスの雲がちぢむ→速く回って円盤になる→うずまきのうでができる、を早送りで見られます。画面をドラッグすると、かたむけて横からも見られます。</li>
<li><b>② うでのひみつ</b>：うでが「同じ星のならび」だった場合と、「混んでいる場所の波」の場合を、ならべてくらべます。星を1つ追いかけられます。</li>
<li><b>③ 回転曲線とダークマター</b>：中心からの距離ごとの回る速さを、グラフで見ます。ダークマターを0にすると、外側が下がります。</li>
<li><b>④ 天の川銀河とくらべる</b>：自分の銀河の大きさ・星の数・1周の時間を、天の川銀河とくらべます。</li>
</ul>

<h2>銀河ができるまで</h2>
<ol>
<li><b>ガスの雲</b>：はじめは、水素などのガスが、うすく広がった大きな雲です。場所によって、こい所とうすい所（むら）があります。雲は、ゆっくり回っています。</li>
<li><b>ちぢんで、速く回る</b>：雲は自分の重力でちぢみます。回っているものは、ちぢむと速く回ります（フィギュアスケートのスピンと同じ）。</li>
<li><b>円盤になる</b>：回っている向きには、遠心力がはたらくので、あまりちぢめません。上下の向きには、じゃまするものがないので、つぶれます。こうして、平らな円盤になります。回転が弱いと、円盤にならず、まるい形のままになります。</li>
<li><b>うでができる</b>：円盤の中で、ガスや星が混んでいる場所が、うずまきの形にならびます。混んだ所ではガスがおしちぢめられて、新しい星が生まれます。</li>
</ol>
<p>うでが青白く見えるのは、生まれたばかりの、重くて明るい青い星があるからです。青い星は寿命（じゅみょう）が短いので、うでを出るころにはもう光っていません。うでにそって見える赤やピンクの光は、若い星に照らされたガスの雲（星雲）です。黒っぽいすじは、ちりが後ろの光をかくしている所です。中心のバルジには、年をとった黄色い星が多く集まっています。</p>

<h2>銀河の形と、ハッブル分類</h2>
<p>天文学者のハッブルは、銀河を見た目の形で分けました。これを<b>ハッブル分類</b>といいます。</p>
{hubble_table()}
<p>いまの宇宙にある銀河のうち、渦巻銀河と不規則銀河を合わせると、およそ60%をしめるという調査があります（Loveday 1996。ウィキペディア英語版 Spiral galaxy による）。また、渦巻銀河のおよそ3分の2には、棒があります（NASA）。楕円銀河は、渦巻銀河より数が少ないとされています（NASA）。割合は、調べる銀河の明るさや場所によって変わります。</p>

<h2>このページで、どの条件でどの銀河になるか</h2>
<p>このページでは、次のルールで銀河の種類を決めています。境目の数字は、このページで決めた<b>設定（めやす）</b>です。</p>
{rule_table()}
<p>楕円銀河の記号の数字（E0〜E7）は、本当は「地球から見たときの形」で決めます。同じ銀河でも、見る向きによって、まるく見えたり、つぶれて見えたりします。このページでは、真横から見たときの形で決めています。かたむけて、真上から見るとまるく見えることを、たしかめてみましょう。</p>

<h2>うでは「星のならび」ではなく「混んでいる場所の波」</h2>
<p>銀河は、レコードのように全体が同じ速さで回っているのではありません。内側の星ほど、短い時間で1周します。もし、うでが同じ星のならびだったら、内側がどんどん先に進んで、数回転するうちに、うでは細くぐるぐるに巻きついてしまいます。これを<b>巻きつき問題</b>といいます。しかし本当の銀河には、ゆったりしたうでが残っています。</p>
<p>そこで考えられたのが<b>密度波</b>という考え方です（リンドブラッドが考え、1964年にリンとシューが理論にまとめました）。うでは、星やガスが「混んでいる場所」です。道路の渋滞を思いうかべてください。渋滞している場所はあまり動きませんが、中にいる車は入れかわっています。銀河でも、星はうでに追いついて、中をゆっくり通りぬけ、また出ていきます。②の右の図で、星を1つ追いかけてみましょう。</p>

<h2>回転曲線：外側でも速さが変わらないふしぎ</h2>
<p>太陽系では、太陽から遠い惑星ほど、おそく回ります（海王星は地球の約5分の1の速さ）。重さのほとんどが、まん中の太陽に集まっているからです。銀河も、見えている星やガスは中心に近いほど多いので、外側の星ほどおそく回るはずです。</p>
<p>ところが、1970年代に天文学者ヴェラ・ルービンが渦巻銀河の外側の星を調べると、外側でも速さがほとんど変わらないことがわかりました（NASA）。こんなに速く回っている星が、銀河の外へ飛び出さないためには、見えない重さがたくさん必要です。この見えない重さが<b>ダークマター（暗黒物質）</b>です。宇宙全体では、ふつうの物質が約5%、ダークマターが約27%をしめると見つもられています（NASA）。</p>
<p>下の表は、このページの「天の川ふう」の銀河で計算した、回る速さです。</p>
{curve_table()}
<p>ダークマターがないと、外側へ行くほど速さが下がります。ダークマターがあると、太陽の位置からふちまで、速さがあまり変わりません。このモデルでは、ふち（5万光年）より内側の重さの約{MW_DARK_FRAC * 100:.0f}%がダークマターという計算になります（設定によって変わる、めやすの数字です）。</p>

<h2>天の川銀河の数字</h2>
{mw_table()}
<p>太陽系は、およそ46億年前に生まれました。1周を約{SUN_T:.1f}億年〜2.5億年とすると、太陽は生まれてから、銀河を20周くらいしたことになります。</p>

<h2>学校の理科とのつながり</h2>
<ul>
<li><b>小学4年「月と星」</b>：星には、明るさや色のちがいがあります。このページの銀河でも、青白い星（若くて熱い星）と、黄色や赤っぽい星（年をとった星など）を色分けしています。</li>
<li><b>小学6年「月と太陽」</b>：太陽は、自分で光を出している星です。銀河は、太陽のような星が、数えきれないほど集まったものです。</li>
<li><b>中学3年「地球と宇宙」の「太陽系と恒星」</b>：太陽は恒星の1つで、恒星がたくさん集まった「銀河系」（天の川銀河）の中にあること。夜空の天の川は、円盤の形をした銀河系を、中から見たすがたです。①で銀河を真横から見ると、帯のように見えるのと同じです。</li>
<li><b>高校 地学「宇宙の構造」・物理「万有引力」</b>：銀河の種類、銀河系の構造、回転曲線とダークマター。中心からの距離 r の内側にある重さを M とすると、回る速さは v ＝ √(GM/r) です。</li>
</ul>
<p>銀河どうしがぶつかるとどうなるかは「<a href="../galaxy-collision/">銀河衝突シミュレーター</a>」、太陽のまわりを回る惑星は「<a href="../solar-system/">太陽系シミュレーター</a>」、夜空の星の動きは「<a href="../hoshi-ugoki/">星の1日・1年の動き</a>」で見られます。</p>

<h2>たしかめクイズ</h2>
<div class="gt-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること（正直に）</h2>
<ul>
<li><b>本物の重力計算の、かんたん版です</b>：本物の研究では、何億もの点のあいだにはたらく重力を、スーパーコンピューターで1つずつ計算します。このページでは、銀河全体の重さ（バルジ・円盤・ガス・ダークマター）から、中心からの距離ごとの「回る速さ」を重力の式で計算し、その速さで星を回しています。星と星の間の重力は、1つずつは計算していません。</li>
<li><b>うでと棒は、形を先に決めています</b>：うでは「混んでいる場所の波」として、うずまきの形とその回る速さを先に決め、星がそこを通るときにおそくなるように動かしています。うでの本数は、本当は銀河が自分で決めるもので、自由には選べません。</li>
<li><b>育つ時間は、早送りの設定です</b>：雲がちぢみはじめるのを{T_CLOUD:g}億年、ちぢみ終わりを{T_COL:g}億年、できあがりを{T_DONE:g}億年としています。はじめの雲の大きさは、できあがりの{C0:g}倍です。本当の銀河は、小さな銀河の合体をくり返しながら、もっと長い時間をかけて育ちました。</li>
<li><b>楕円銀河のでき方</b>：このページでは「回転が弱いと楕円銀河」としています。本当の楕円銀河は、渦巻銀河どうしの衝突や合体でできたと考えられています（NASA）。また、楕円銀河のつぶれ方は、回転だけで決まるわけではありません。</li>
<li><b>重さと大きさは、設定（めやす）です</b>：「天の川ふう」（星 {S_MW}億個）の星ぜんぶの重さを太陽の{M_MW * 100:.0f}億倍、ガスが100のときのガスの重さを星の{GAS_F}倍としています。銀河の大きさは、星の数の3乗根と、回転の強さで決めています。ダークマターの強さは、「天の川ふう」で太陽の位置の速さが秒速{SUN_V}kmになるように決めました。</li>
<li><b>点1つは、星1つではありません</b>：画面の点は、1,200〜5,400個です。天の川ふうの銀河では、点1つが、星およそ4,000万個ぶんにあたります。</li>
<li><b>色と明るさ</b>：星の色、星雲、黒いすじ（ちり）は、ふんいきを伝えるための表現です。ダークマターは本当は見えません（「👻 ダークマターを見えるようにする」をおすと、うすい紫でかきます）。</li>
</ul>

<h2>まとめ：材料と回転で、銀河の形が決まる</h2>
<p>回転が強いと平らな円盤になり、ガスがあると、うでができて若い星が生まれます。回転が弱いと、まるい楕円銀河になります。そして、外側の星が速く回りつづけるには、見えないダークマターが必要です。夜空の天の川は、わたしたちが住む円盤を、中から見たすがたです。自分で作った銀河を真横から見て、天の川とくらべてみましょう。</p>
"""

REFS = [
    "国立天文台「VERAプロジェクト20年の成果がまとまる」（2020年11月26日） https://www.nao.ac.jp/news/science/2020/20201126-mizusawa.html （太陽系から天の川銀河の中心までの距離 2万5800光年、太陽系の位置での銀河回転速度 秒速227km）",
    "NASA Science “Galaxies” https://science.nasa.gov/universe/galaxies/ （天の川銀河は円盤の広がりが10万光年以上の渦巻銀河。地球は、うでの上、中心からおよそ半分の所。太陽系が1周するのに約2億4000万年）",
    "NASA Science “Galaxy Types” https://science.nasa.gov/universe/galaxies/types/ （渦巻・楕円・レンズ状・不規則銀河の特ちょう。若い星はガスの多いうでで生まれる。天の川銀河は棒渦巻銀河で、棒渦巻は渦巻銀河の3分の2。楕円銀河は古い星が多く、ガスやちりが少なく、渦巻銀河の衝突や合体でできたと考えられている）",
    "NASA Imagine the Universe “The Milky Way Galaxy” https://imagine.gsfc.nasa.gov/science/objects/milkyway1.html （星の数 約1000億個、円盤の直径 約10万光年、太陽系は中心から約2万5000光年、1周 2億5000万年、うでは4本）",
    "ESA “Gaia factsheet” https://www.esa.int/Science_Exploration/Space_Science/Gaia/Gaia_factsheet （20億個の星は、天の川銀河の星の約1%）",
    "NASA Science “Dark Matter” https://science.nasa.gov/dark-matter/ （1970年代にヴェラ・ルービンが渦巻銀河の外側の星の速さを観測。ふつうの物質は宇宙の約5%、ダークマターは約27%）",
    "英語版ウィキペディア “Hubble sequence” https://en.wikipedia.org/wiki/Hubble_sequence （ハッブル分類。楕円銀河の数字は、だ円率 1−b/a の10倍。E0〜E7、S0、Sa・Sb・Sc、SBa・SBb・SBc、Irr。天の川銀河は Sc または SBc とされることが多い）",
    "英語版ウィキペディア “Spiral galaxy” https://en.wikipedia.org/wiki/Spiral_galaxy （渦巻銀河と不規則銀河で、いまの宇宙の銀河の約60%＝Loveday 1996。巻きつき問題。密度波＝リンドブラッドの考えと、リンとシューの1964年の理論）",
    "英語版ウィキペディア “Galaxy rotation curve” https://en.wikipedia.org/wiki/Galaxy_rotation_curve （回転曲線。見える物質だけの予想とちがい、外側でも速さが下がらない。ダークマターによる説明）",
    "Loveday, J. (1996) “The APM Bright Galaxy Catalogue”, Monthly Notices of the Royal Astronomical Society 278: 1025–1048 （銀河の種類の割合のもとの論文。このページでは上のウィキペディアに書かれた内容を使いました）",
    f"万有引力定数 G＝4.30091×10⁻⁶ kpc·(km/s)²／太陽質量、1キロパーセク＝{KPC_LY}光年、1 kpc÷1 km/s＝{T_UNIT}億年（単位の換算）。太陽が1周する時間 約{SUN_T:.1f}億年は、国立天文台の2つの数字からこのページで計算しました。",
    "星ぜんぶの重さ・ガスの重さ・銀河の大きさの決め方、ダークマターの広がり、銀河の種類の境目（回転35・ガス15・バルジ20%と45%・むら60）、育つまでの時間、うでの巻きぐあいと回る速さ、棒の長さ、点の数は、このページで決めた設定（めやす）です。",
]

STAGE = r"""
<style>
.panel h2.gt-h{margin:28px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.gt-h:first-child{margin-top:0}
.gt-cv{display:block;width:100%;border-radius:14px;border:1px solid #1e2a55;background:#04060f}
#gtMain{aspect-ratio:16/10;touch-action:none;cursor:grab}
#gtMain:active{cursor:grabbing}
#gtWave{aspect-ratio:2/1;touch-action:pan-y}
#gtCurve{aspect-ratio:16/9;touch-action:pan-y}
.gt-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.gt-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.gt-ctrl .btn{width:auto;padding:11px 18px;min-height:44px}
.gt-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px;align-items:center}
.gt-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px}
.gt-chips button.on{background:#e0e7ff;border-color:#4f46e5;color:#3730a3}
.gt-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px}
.gt-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4px 22px;margin-top:6px}
.gt-slider{margin-top:10px;min-width:0}
.gt-slider label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:14px;margin-bottom:2px}
.gt-slider label b{font-size:16px;color:#4338ca;font-variant-numeric:tabular-nums;text-align:right}
.gt-slider input[type=range]{width:100%;height:34px;accent-color:#4f46e5}
.gt-slider small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.5}
.gt-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:12px}
.gt-sum div{background:#eef2ff;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.gt-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.gt-sum b{display:block;font-size:16px;color:#3730a3;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.gt-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.gt-note{font-size:13.5px;color:var(--ink);background:#eef2ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7}
.gt-steps{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:5px;margin-top:10px}
.gt-steps span{font-size:11.5px;font-weight:800;text-align:center;padding:7px 3px;border-radius:10px;background:#f1f5f9;color:#64748b;line-height:1.35;min-width:0;overflow-wrap:anywhere}
.gt-steps span.on{background:#4f46e5;color:#fff}
.gt-steps span.done{background:#c7d2fe;color:#3730a3}
.gt-fork{margin-top:12px;border:1px solid var(--line);border-radius:14px;padding:10px 12px;background:#fff}
.gt-fork .row{display:flex;flex-wrap:wrap;gap:5px;align-items:center;margin:5px 0}
.gt-fork .row>span{font-size:12px;font-weight:800;color:var(--ink-2);width:6.2em;flex:none}
.gt-fork button{border:1.5px solid var(--line);background:#f8fafc;border-radius:9px;padding:6px 0;width:46px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:36px}
.gt-fork button.on{background:#4f46e5;border-color:#4f46e5;color:#fff;box-shadow:0 0 0 3px #c7d2fe}
.gt-name{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:12px}
.gt-name input[type=text]{flex:1 1 180px;min-width:0;border:1.5px solid var(--line);border-radius:10px;padding:11px 12px;font:inherit;font-size:15px;min-height:44px}
.gt-name .btn{width:auto;padding:11px 18px;min-height:44px}
.gt-legend{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:12.5px;color:var(--ink-2);margin:8px 0 0;font-weight:700}
.gt-legend i{display:inline-block;width:18px;height:4px;border-radius:2px;vertical-align:middle;margin-right:5px}
.gt-legend i.dot{width:9px;height:9px;border-radius:50%}
.gt-cmp{overflow-x:auto;margin-top:10px}
.gt-cmp table{width:100%;border-collapse:collapse;font-size:13.5px;min-width:520px}
.gt-cmp th,.gt-cmp td{border-bottom:1px solid var(--line);padding:9px 10px;text-align:left;line-height:1.55}
.gt-cmp th{font-size:12.5px;color:var(--ink-2)}
.gt-cmp td b{color:#3730a3}
.gt-end{background:linear-gradient(135deg,#eef2ff,#faf5ff);border:1px solid #c7d2fe;border-radius:14px;padding:14px 16px;margin-top:14px;font-size:14px;line-height:1.8}
.gt-end b{color:#4338ca}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:560px}
.gt-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.gt-quiz summary{cursor:pointer;font-weight:700}
.gt-quiz p{margin:8px 0 2px}
@media (max-width:760px){.gt-sum{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#gtMain{aspect-ratio:1/1}#gtWave{aspect-ratio:10/19}#gtCurve{aspect-ratio:1/1}.gt-grid{grid-template-columns:1fr}.gt-steps{grid-template-columns:repeat(3,minmax(0,1fr))}.gt-sum b{font-size:15px}.gt-ctrl .btn{padding:11px 14px}.gt-fork button{width:40px}.gt-fork .row>span{width:100%}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="gt-h">① 材料と条件を決めて、銀河を育てる</h2>
    <canvas class="gt-cv" id="gtMain" aria-label="自分で決めた条件で育つ銀河。ドラッグでかたむけられます"></canvas>
    <div class="gt-steps" id="gtSteps"></div>
    <p class="gt-note" id="gtNote"></p>
    <div class="gt-ctrl">
      <button class="btn btn-primary" id="gtGrow" type="button">🌱 はじめから育てる</button>
      <button class="btn btn-ghost" id="gtPlay" type="button">⏸ 止める</button>
    </div>
    <div class="gt-slider">
      <label for="gtTime"><span>⏩ 育ちぐあい（早送り）</span><b id="gtTimeV"></b></label>
      <input type="range" id="gtTime" min="0" max="1300" step="1" value="0" aria-label="育ちぐあい">
    </div>
    <div class="gt-chips" id="gtSpeed"><span class="gt-lab">速さ</span><button type="button" data-v="0.5">ゆっくり</button><button type="button" data-v="1">ふつう</button><button type="button" data-v="2.5">はやい</button></div>
    <div class="gt-chips" id="gtView"><span class="gt-lab">見る向き</span><button type="button" data-v="0">真上から</button><button type="button" data-v="52">ななめ</button><button type="button" data-v="88">真横から</button><button type="button" id="gtHalo" data-halo="1">👻 ダークマターを見えるようにする</button></div>
    <div class="gt-slider">
      <label for="gtTilt"><span>↕ かたむき</span><b id="gtTiltV"></b></label>
      <input type="range" id="gtTilt" min="0" max="90" step="1" value="52" aria-label="かたむき（0°＝真上から、90°＝真横から）">
    </div>

    <div class="gt-chips" id="gtPre"></div>
    <div class="gt-grid">
      <div class="gt-slider">
        <label for="gtS"><span>⭐ 星の数</span><b id="gtSV"></b></label>
        <input type="range" id="gtS" min="0" max="14" step="1" value="12" aria-label="星の数">
        <small id="gtSS"></small>
      </div>
      <div class="gt-slider">
        <label for="gtSpin"><span>🌀 回転の強さ（角運動量）</span><b id="gtSpinV"></b></label>
        <input type="range" id="gtSpin" min="0" max="100" step="1" value="70" aria-label="回転の強さ">
        <small>弱いと、まるい楕円銀河。強いと、平らな円盤になります。</small>
      </div>
      <div class="gt-slider">
        <label for="gtBulge"><span>🟡 中心のふくらみ（バルジ）</span><b id="gtBulgeV"></b></label>
        <input type="range" id="gtBulge" min="0" max="80" step="1" value="18" aria-label="バルジの大きさ">
        <small>大きいほど、うでがきつく巻きます（Sa）。小さいと、ゆるく開きます（Sc）。</small>
      </div>
      <div class="gt-slider">
        <label for="gtGas"><span>☁ ガスの量</span><b id="gtGasV"></b></label>
        <input type="range" id="gtGas" min="0" max="100" step="1" value="40" aria-label="ガスの量">
        <small>多いほど、うでがはっきりして、青い若い星と赤い星雲がふえます。</small>
      </div>
      <div class="gt-slider">
        <label for="gtArms"><span>🌪 うでの本数</span><b id="gtArmsV"></b></label>
        <input type="range" id="gtArms" min="2" max="6" step="1" value="4" aria-label="うでの本数">
        <small id="gtArmsS"></small>
      </div>
      <div class="gt-slider">
        <label for="gtDm"><span>👻 ダークマター（暗黒物質）の量</span><b id="gtDmV"></b></label>
        <input type="range" id="gtDm" min="0" max="200" step="5" value="100" aria-label="ダークマターの量">
        <small>見えない重さ。多いほど、外側の星が速く回ります（③のグラフ）。</small>
      </div>
      <div class="gt-slider">
        <label for="gtLump"><span>🧩 材料のむら（不ぞろい）</span><b id="gtLumpV"></b></label>
        <input type="range" id="gtLump" min="0" max="100" step="1" value="20" aria-label="材料のむら">
        <small>小さい銀河でむらが大きいと、形のそろわない不規則銀河になります。</small>
      </div>
      <div class="gt-slider">
        <label><span>➖ 棒（バー）</span><b id="gtBarV"></b></label>
        <div class="gt-chips" id="gtBar" style="margin-top:2px"><button type="button" data-v="1">棒あり</button><button type="button" data-v="0">棒なし</button></div>
      </div>
    </div>

    <div class="gt-sum">
      <div><span>いちばん近い種類</span><b id="sType"></b><small id="sTypeS"></small></div>
      <div><span>直径</span><b id="sD"></b><small id="sDS"></small></div>
      <div><span>星の数</span><b id="sN"></b><small id="sNS"></small></div>
      <div><span>ふちの星の速さ</span><b id="sV"></b><small id="sVS"></small></div>
    </div>

    <div class="gt-fork" id="gtFork" aria-label="ハッブル分類の表。いまの銀河に近い種類が光ります"></div>
    <p class="gt-hint">ハッブル分類の表です。いまの銀河にいちばん近い種類が光ります。記号をおすと、その種類になる条件に切りかわります。</p>

    <div class="gt-name">
      <input type="text" id="gtName" maxlength="16" placeholder="銀河に名前をつける（16文字まで）" aria-label="銀河の名前">
      <button class="btn btn-ghost" id="gtSave" type="button">📷 画像で保存</button>
    </div>

    <h2 class="gt-h">② うでのひみつ：同じ星のならび？ それとも、混んでいる場所の波？</h2>
    <canvas class="gt-cv" id="gtWave" aria-label="左：うでが同じ星のならびだった場合、巻きついてしまう。右：うでが混んでいる場所の波の場合、形が残る"></canvas>
    <p class="gt-note" id="gtWaveNote"></p>
    <div class="gt-slider">
      <label for="gtTau"><span>⏱ たった時間</span><b id="gtTauV"></b></label>
      <input type="range" id="gtTau" min="0" max="1000" step="1" value="0" aria-label="たった時間">
    </div>
    <div class="gt-ctrl">
      <button class="btn btn-primary" id="gtWPlay" type="button">▶ 回してみる</button>
      <button class="btn btn-ghost" id="gtWRe" type="button">↩ はじめから</button>
    </div>
    <div class="gt-sum">
      <div><span>内側の星</span><b id="wIn"></b><small>中心の近くを回る星</small></div>
      <div><span>外側の星</span><b id="wOut"></b><small>ふちの近くを回る星</small></div>
      <div><span>左：うでの巻きつき</span><b id="wWind"></b><small>同じ星のならびだった場合</small></div>
      <div><span>右：★の星</span><b id="wPass"></b><small>うでを通りぬけた回数</small></div>
    </div>

    <h2 class="gt-h">③ 回転曲線：ダークマターがないと、外側はおそくなる</h2>
    <canvas class="gt-cv" id="gtCurve" aria-label="回転曲線のグラフ。横が中心からの距離、たてが回る速さ"></canvas>
    <div class="gt-legend">
      <span><i style="background:#7dd3fc"></i>じっさいの速さ（ぜんぶの重さ）</span>
      <span><i style="background:#fdba74"></i>見える物質だけの場合</span>
      <span><i style="background:#c4b5fd"></i>ダークマターのぶん</span>
      <span><i class="dot" style="background:#fde047"></i>①の銀河の星の速さ</span>
      <span><i class="dot" style="background:#f87171"></i>天の川銀河の太陽（国立天文台）</span>
    </div>
    <div class="gt-slider">
      <label for="gtDm2"><span>👻 ダークマターの量（①と同じスライダー）</span><b id="gtDm2V"></b></label>
      <input type="range" id="gtDm2" min="0" max="200" step="5" value="100" aria-label="ダークマターの量">
    </div>
    <div class="gt-sum">
      <div><span>ふちでの速さ</span><b id="cV"></b><small>ぜんぶの重さで計算</small></div>
      <div><span>見える物質だけなら</span><b id="cVis"></b><small>ダークマターが0の場合</small></div>
      <div><span>ダークマターの割合</span><b id="cFrac"></b><small>ふちより内側の重さのうち</small></div>
      <div><span>外側のようす</span><b id="cShape"></b><small id="cShapeS"></small></div>
    </div>
    <p class="gt-note" id="gtCurveNote"></p>

    <h2 class="gt-h">④ 天の川銀河とくらべる</h2>
    <div class="gt-cmp" id="gtCmp"></div>

    <div class="gt-end" id="gtEnd"></div>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
(() => {
  const C = __CONST__;
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const sm = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const TAU = Math.PI * 2, RAD = Math.PI / 180;
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  const G = C.G, TU = C.T_UNIT, LY = C.KPC_LY, SL = C.S_LIST, TD = C.T_DONE;

  // ---------- 銀河のモデル（出どころと設定は記事の「参考にした資料」） ----------
  const P = Object.assign({}, C.MW_P);   // si, spin, bulge, gas, arms, bar, dm, lumpy
  function classify(p) {
    p = p || P;
    if (p.lumpy >= C.IRR_L && SL[p.si] <= C.IRR_S) return 'Irr';
    if (p.spin < C.E_SPIN) return 'E' + clamp(Math.round(7 * p.spin / C.E_SPIN), 0, 7);
    if (p.gas < C.S0_GAS) return p.bar ? 'SB0' : 'S0';
    return (p.bar ? 'SB' : 'S') + (p.bulge >= C.B_A ? 'a' : p.bulge >= C.B_B ? 'b' : 'c');
  }
  const kindOf = t => t === 'Irr' ? '不規則銀河' : t[0] === 'E' ? '楕円銀河' : t.indexOf('0') > 0 ? 'レンズ状銀河' : t.indexOf('SB') === 0 ? '棒渦巻銀河' : '渦巻銀河';
  function model(p) {
    const S = SL[p.si], type = classify(p), ell = type[0] === 'E', irr = type === 'Irr', len = type.indexOf('0') > 0 && !ell;
    const q = Math.cbrt(S / C.S_MW), fs = .6 + .4 * p.spin / C.MW_P.spin, Rout = C.R_MW * q * fs;
    const Mstar = C.M_MW * S / C.S_MW, Mgas = C.GAS_F * p.gas / 100 * Mstar;
    let Mb, Md, ab, ad;
    if (ell) { Mb = Mstar + Mgas; Md = 0; ab = Rout / 5; ad = 1; }
    else { Mb = p.bulge / 100 * Mstar; Md = Mstar - Mb + Mgas; ab = .5 * q * (1 + p.bulge / 100); ad = Rout / (irr ? 2 : 4.38); }
    const M = { S, type, ell, irr, len, q, Rout, Mstar, Mgas, Mb, Md, ab, ad, rc: C.RC0 * q, v0sq: p.dm / 100 * C.V0SQ * q * q };
    const spiral = !ell && !irr && !len;
    M.spiral = spiral; M.m = p.arms; M.bar = !!p.bar && !ell && !irr;
    M.Amax = spiral ? Math.min(.85, .35 + .5 * p.gas / 100) : 0;                    // うでのこさ（設定）
    M.pitch = (26 - 20 * Math.min(1, p.bulge / 60)) * RAD; M.cot = 1 / Math.tan(M.pitch);   // うでの開きぐあい（設定）
    M.Rbar = .26 * Rout; M.Rin = M.bar ? M.Rbar : .14 * Rout; M.Rcr = .62 * Rout;      // 棒の長さ、うでのはじまり、波と星が同じ速さで回る場所（設定）
    M.Op = vparts(M, M.Rcr).tot / M.Rcr / TU;                                          // うずまきの形が回る速さ rad/億年
    const sn = clamp((p.spin - C.E_SPIN) / (100 - C.E_SPIN), 0, 1);
    M.hz = Rout * (irr ? .12 : lerp(.1, .022, sn) * (len ? 1.3 : 1));                  // 円盤の厚み（設定）
    M.eccS = irr ? .12 : lerp(.13, .035, sn);
    M.qflat = ell ? 1 - .1 * (7 * p.spin / C.E_SPIN) : .7;                              // まるい部分のつぶれ方
    M.fy = (spiral || irr) ? .08 + .4 * p.gas / 100 : .02 * p.gas / 100;                // 若い星になれる点の割合（設定）
    M.fh = (spiral || irr) ? .006 + .03 * p.gas / 100 : 0;                             // 星雲になれる点の割合（設定）
    M.N = Math.round((1200 + 300 * p.si) * (st && st.lite ? .7 : 1));
    return M;
  }
  function vparts(M, r) {
    const r2 = r * r, vb = G * M.Mb * r2 / Math.pow(r2 + M.ab * M.ab, 1.5), vd = G * M.Md * r2 / Math.pow(r2 + M.ad * M.ad, 1.5), vh = M.v0sq * r2 / (r2 + M.rc * M.rc);
    return { vis: Math.sqrt(vb + vd), dark: Math.sqrt(vh), tot: Math.sqrt(vb + vd + vh) };
  }

  // ---------- 時間（早送りの場面わけ） ----------
  const cOf = t => 1 + (C.C0 - 1) * (1 - sm((t - C.T_CLOUD) / (C.T_COL - C.T_CLOUD)));   // 雲の大きさ（できあがり＝1）
  const TH = [0]; { const h = .05; for (let k = 1; k <= Math.round(TD / h); k++) { const c = cOf((k - .5) * h); TH.push(TH[k - 1] + h / (c * c)); } }
  // ちぢむと速く回る（角運動量をたもつ）ので、回った角度は ∫ dt / c² に比例する
  function theta(t) { if (t <= 0) return 0; if (t >= TD) return TH[TH.length - 1] + (t - TD); const x = t / .05, k = Math.floor(x); return lerp(TH[k], TH[k + 1], x - k); }
  function glob(t) {
    const c = cOf(t), Th = theta(t);
    return { t, c, Th, F: sm((t - 4.5) / 4), A: M.Amax * sm((t - 8) / 4.5), An: sm((t - 8) / 4.5), B: M.bar ? sm((t - 8.5) / 4) : 0, SF: sm((t - 2.5) / 6), phiP: M.Op * Th };
  }
  const stageOf = t => t < C.T_CLOUD ? 0 : t < 5.5 ? 1 : t < 8.5 ? 2 : t < TD ? 3 : 4;
  function stageNames() {
    if (M.ell) return ['① ガスの雲', '② ちぢんで少し回る', '③ まるくまとまる', '④ 星が年をとる', '⑤ できあがり'];
    if (M.irr) return ['① ガスの雲', '② ちぢんで速く回る', '③ かたまりに分かれる', '④ あちこちで星が生まれる', '⑤ できあがり'];
    if (M.len) return ['① ガスの雲', '② ちぢんで速く回る', '③ 円盤になる', '④ うでができない', '⑤ できあがり'];
    return ['① ガスの雲', '② ちぢんで速く回る', '③ 円盤になる', '④ うでができる', '⑤ できあがり'];
  }

  // ---------- 点（星）を用意する ----------
  const st = { t: 0, play: true, speed: 1, tilt: 52 * RAD, az: .6, halo: false, lite: false, name: '', dragged: false, calm: !!(MQ && MQ.matches) };
  let M = null, N = 0, NB = 0, A = null, clumps = [], puffIdx = [], buckets = [];
  function alloc(n) {
    const f = () => new Float32Array(n);
    A = { n, Rf: f(), ph0: f(), om: f(), ecc: f(), kap: f(), eps: f(), zf: f(), nu: f(), zph: f(), zc: f(), f1: f(), f2: f(), f3: f(), f4: f(), f5: f(), f6: f(), armW: f(), barW: f(), lnR: f(), sz: f(), vt: f(),
      kind: new Uint8Array(n), cls: new Uint8Array(n), bright: new Uint8Array(n), wx: f(), wy: f(), wz: f(), ai: f(), sx: f(), sy: f() };
  }
  function build() {
    M = model(P); N = M.N; if (!A || A.n !== N) alloc(N);
    const r = rng(C.SEED), rc = rng(C.SEED + 7), L = P.lumpy / 100, NC = 7, Rout = M.Rout;
    clumps = []; for (let j = 0; j < NC; j++) { const Rc = Rout * (.12 + .68 * rc()), ph = TAU * rc(), sig = Rout * (.07 + .1 * rc()); clumps.push({ Rc, ph, sig, om: vparts(M, Rc).tot / Rc / TU }); }
    NB = M.ell ? N : Math.round(N * (M.irr ? .04 : Math.max(.03, P.bulge / 100)));
    const u = new Float64Array(16), h = Rout / (M.irr ? 1.8 : 4.2), prog = M.ell ? clamp(P.spin / C.E_SPIN, 0, 1) : .6;
    for (let i = 0; i < N; i++) {
      for (let k = 0; k < 16; k++) u[k] = r();
      const g1 = Math.sqrt(-2 * Math.log(u[8] + 1e-9)) * Math.cos(TAU * u[9]), g2 = Math.sqrt(-2 * Math.log(u[8] + 1e-9)) * Math.sin(TAU * u[9]);
      A.bright[i] = u[14] < .06 ? 1 : 0; A.sz[i] = 1.05 + .75 * u[15]; A.armW[i] = 0; A.barW[i] = 0; A.lnR[i] = 0;
      if (i < NB) {                                   // まるい部分（バルジ・楕円銀河）：かたむいた輪の上を回る
        const rr = Math.max(.02 * Rout, M.ab / Math.sqrt(Math.pow(.004 + .936 * u[0], -2 / 3) - 1));
        let ct = 2 * u[1] - 1, stn = Math.sqrt(1 - ct * ct), pn = TAU * u[2], nx = stn * Math.cos(pn), ny = stn * Math.sin(pn), nz = ct;
        if (nz < 0 && u[3] < prog) { nx = -nx; ny = -ny; nz = -nz; }
        let ax = -ny, ay = nx, az = 0, al = Math.hypot(ax, ay); if (al < 1e-4) { ax = 1; ay = 0; al = 1; } ax /= al; ay /= al;
        const bx = ny * az - nz * ay, by = nz * ax - nx * az, bz = nx * ay - ny * ax;
        A.kind[i] = 2; A.sz[i] = .75 + .45 * u[15]; A.Rf[i] = rr; A.ph0[i] = TAU * u[4]; A.om[i] = vparts(M, rr).tot / rr / TU * .75;
        A.f1[i] = ax; A.f2[i] = ay; A.f3[i] = az; A.f4[i] = bx; A.f5[i] = by; A.f6[i] = bz;
        A.cls[i] = u[5] < .55 ? 0 : u[5] < .9 ? 1 : 2; A.vt[i] = vparts(M, rr).tot * .75 * Math.abs(nz) * (nz >= 0 ? 1 : -1);
        continue;
      }
      let R = -h * Math.log((1 - u[0] * .999) * (1 - u[1] * .999)); if (R > Rout) R = Rout * Math.sqrt(u[6]); R = Math.max(R, .02 * Rout);
      const cl = Math.floor(u[7] * NC) % NC;
      if (M.irr && u[11] < .3 + .6 * L) {             // 不規則銀河：星のかたまり
        const K = clumps[cl]; A.kind[i] = 4; A.Rf[i] = K.Rc; A.ph0[i] = K.ph; A.om[i] = K.om;
        A.f1[i] = g1 * K.sig; A.f2[i] = g2 * K.sig; A.f3[i] = (2 * u[10] - 1) * K.sig * .7; A.zc[i] = (2 * u[10] - 1) * Rout * .8;
        A.cls[i] = u[13] < .5 + .4 * P.gas / 100 ? 4 : 3; A.f4[i] = u[12] < M.fy + .2 ? 1 : 0; A.f5[i] = u[12] > 1 - M.fh * 2 ? 1 : 0; A.vt[i] = K.om * TU * K.Rc;
        continue;
      }
      const vc = vparts(M, R).tot, kd = .94 + .06 * u[3];
      A.kind[i] = 0; A.Rf[i] = R; A.om[i] = vc / R / TU * kd; A.vt[i] = vc * kd;
      A.ph0[i] = u[5] < L * .8 ? clumps[cl].ph + g1 * .38 : TAU * u[2];      // はじめの雲のむら
      A.ecc[i] = Math.min(.3, Math.abs(g1) * M.eccS); A.kap[i] = 1.41 * A.om[i]; A.eps[i] = TAU * u[4];
      A.zf[i] = g2 * M.hz; A.nu[i] = 2.3 * A.om[i]; A.zph[i] = TAU * u[5];
      A.zc[i] = (2 * u[10] - 1) * Math.sqrt(Math.max(.04 * Rout * Rout, 1.1 * Rout * Rout - R * R));
      A.f4[i] = u[11] < M.fy ? 1 : 0;                                         // 若い青い星になれる
      A.f5[i] = (u[12] < M.fh && R > M.Rin && R < .92 * Rout) ? 1 : 0;           // 赤い星雲になれる
      A.cls[i] = u[13] < .5 ? 3 : u[13] < .8 ? 4 : u[13] < .93 ? 1 : 2;
      if (M.spiral) { A.armW[i] = R <= M.Rin ? 0 : sm((R - M.Rin) / (.45 * M.Rin + .04 * Rout)); A.lnR[i] = Math.log(Math.max(R, M.Rin) / M.Rin) * M.cot; }
      if (M.bar) A.barW[i] = 1 - sm((R - .7 * M.Rbar) / (.6 * M.Rbar));
    }
    buckets = [[], [], [], [], []]; for (let i = 0; i < N; i++) buckets[A.cls[i]].push(i);
    puffIdx = []; const stp = Math.max(1, Math.floor((N - NB) / 44)); for (let i = NB; i < N; i += stp) puffIdx.push(i);
    if (!puffIdx.length) { const s2 = Math.max(1, Math.floor(N / 44)); for (let i = 0; i < N; i += s2) puffIdx.push(i); }
    binCache = null; dirty.main = dirty.curve = true; domKey = ''; buildTex(); dwBuild();
  }

  // ---------- 時刻 t の点の場所を計算する ----------
  function place(g) {
    const c = g.c, Th = g.Th, F = g.F, Aa = g.A, B = g.B, m = M.m, phiP = g.phiP, cb = Math.cos(phiP), sb = Math.sin(phiP), qf = lerp(1, M.qflat, F);
    const { Rf, ph0, om, ecc, kap, eps, zf, nu, zph, zc, f1, f2, f3, f4, f5, f6, armW, barW, lnR, kind, wx, wy, wz, ai } = A;
    for (let i = 0; i < N; i++) {
      const k = kind[i];
      if (k === 2) {
        const a = ph0[i] + om[i] * Th, cu = Math.cos(a) * Rf[i] * c, su = Math.sin(a) * Rf[i] * c;
        wx[i] = cu * f1[i] + su * f4[i]; wy[i] = cu * f2[i] + su * f5[i]; wz[i] = (cu * f3[i] + su * f6[i]) * qf; ai[i] = 0; continue;
      }
      if (k === 4) {
        const a = ph0[i] + om[i] * Th, ca = Math.cos(a), sa = Math.sin(a), sp = lerp(2.2, 1, F);
        wx[i] = (Rf[i] * ca + (f1[i] * ca - f2[i] * sa) * sp) * c; wy[i] = (Rf[i] * sa + (f1[i] * sa + f2[i] * ca) * sp) * c;
        wz[i] = c * zc[i] * (1 - F) + f3[i] * F; ai[i] = .5 + .5 * Math.sin(a * 3 + f1[i]); continue;
      }
      const R = Rf[i] * (1 + ecc[i] * Math.cos(kap[i] * Th + eps[i]));
      let ph = ph0[i] + om[i] * Th, ind = 0;
      const w = armW[i];
      if (Aa > 0 && w > 0) {                           // うで（混んでいる場所の波）の近くでは、おそくなる
        const th = ph - (phiP - lnR[i]), d = Aa * w * Math.sin(m * th) / m;
        ph -= d; ind = w * (.5 + .5 * Math.cos(m * (th - d)));
      }
      let x = R * Math.cos(ph), y = R * Math.sin(ph);
      if (B > 0 && barW[i] > 0) { const bw = B * barW[i], xb = (x * cb + y * sb) * (1 + .8 * bw), yb = (-x * sb + y * cb) * (1 - .55 * bw); x = xb * cb - yb * sb; y = xb * sb + yb * cb; }
      wx[i] = x * c; wy[i] = y * c; wz[i] = c * zc[i] * (1 - F) + zf[i] * Math.cos(nu[i] * Th + zph[i]) * F; ai[i] = ind;
    }
  }

  // ---------- 絵の部品 ----------
  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1);
    const pw = Math.round(w * d), ph = Math.round(h * d);
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    const x = c.getContext('2d'); x.setTransform(d, 0, 0, d, 0, 0); return [w, h, x, d];
  }
  function pill(c, W, Hh, text, x, y, align, col, size, bg) {
    size = size || 12; c.font = `700 ${size}px ${FONT}`; c.textBaseline = 'middle';
    const tw = c.measureText(text).width, w = tw + 14, hh = size + 10;
    const x0 = clamp(align === 'c' ? x - w / 2 : align === 'r' ? x - w : x, 3, Math.max(3, W - w - 3)), y0 = clamp(y - hh / 2, 3, Hh - hh - 3);
    c.fillStyle = bg || 'rgba(6,10,30,.72)'; c.beginPath(); c.roundRect ? c.roundRect(x0, y0, w, hh, hh / 2) : c.rect(x0, y0, w, hh); c.fill();
    c.fillStyle = col || '#f8fafc'; c.textAlign = 'left'; c.fillText(text, x0 + 7, y0 + hh / 2 + .5);
  }
  function sprite(r, g, b, soft) {
    const s = document.createElement('canvas'); s.width = s.height = 48; const p = s.getContext('2d'), gr = p.createRadialGradient(24, 24, 0, 24, 24, 24);
    if (soft) { gr.addColorStop(0, `rgba(${r},${g},${b},.55)`); gr.addColorStop(.45, `rgba(${r},${g},${b},.22)`); gr.addColorStop(1, `rgba(${r},${g},${b},0)`); }
    else { gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(.18, `rgba(${r},${g},${b},.85)`); gr.addColorStop(.5, `rgba(${r},${g},${b},.22)`); gr.addColorStop(1, `rgba(${r},${g},${b},0)`); }
    p.fillStyle = gr; p.fillRect(0, 0, 48, 48); return s;
  }
  const SP_GAS1 = sprite(160, 110, 255, true), SP_GAS2 = sprite(255, 110, 150, true);
  const CLS = [[255, 222, 170], [255, 190, 130], [255, 150, 120], [255, 244, 225], [214, 226, 255]], GASC = [176, 124, 255];
  function makeBg(W, Hh, d) {
    const b = document.createElement('canvas'); b.width = Math.round(W * d); b.height = Math.round(Hh * d); const c = b.getContext('2d'); c.setTransform(d, 0, 0, d, 0, 0);
    const g = c.createRadialGradient(W / 2, Hh / 2, 0, W / 2, Hh / 2, Math.max(W, Hh) * .75); g.addColorStop(0, '#0b1030'); g.addColorStop(.55, '#060819'); g.addColorStop(1, '#02030a'); c.fillStyle = g; c.fillRect(0, 0, W, Hh);
    const r = rng(4242), k = Math.min(W, Hh) / 420;
    for (let i = 0; i < 4; i++) { const x = r() * W, y = r() * Hh, rx = (6 + r() * 9) * k, an = r() * Math.PI; c.save(); c.translate(x, y); c.rotate(an); c.scale(1, .3 + r() * .4); const gg = c.createRadialGradient(0, 0, 0, 0, 0, rx); gg.addColorStop(0, 'rgba(200,200,255,.28)'); gg.addColorStop(1, 'rgba(200,200,255,0)'); c.fillStyle = gg; c.beginPath(); c.arc(0, 0, rx, 0, TAU); c.fill(); c.restore(); }
    for (let i = 0; i < 190; i++) { const x = r() * W, y = r() * Hh, s = (.4 + r() * r() * 1.3) * Math.max(.8, k * .8), a = .18 + r() * .6, t = r(); c.fillStyle = t < .2 ? `rgba(170,200,255,${a})` : t < .35 ? `rgba(255,214,170,${a})` : `rgba(255,255,255,${a})`; c.beginPath(); c.arc(x, y, s, 0, TAU); c.fill(); }
    return b;
  }
  let BG = null, bgKey = '';
  function glowE(c, cx, cy, rx, ry, col, a0, a1) {
    if (rx < 1 || a0 <= .003) return; c.save(); c.translate(cx, cy); c.scale(1, Math.max(.04, ry / rx));
    const g = c.createRadialGradient(0, 0, 0, 0, 0, rx); g.addColorStop(0, `rgba(${col},${a0})`); g.addColorStop(.4, `rgba(${col},${a1})`); g.addColorStop(1, `rgba(${col},0)`);
    c.fillStyle = g; c.beginPath(); c.arc(0, 0, rx, 0, TAU); c.fill(); c.restore();
  }

  // ---------- ① 銀河をかく ----------
  // うでの光と暗い帯（ちり）は、真上から見た絵を1まい作っておき、回して・かたむけてはる（毎回かくより軽い）
  const TEX = 384; let armTex = null, dustTex = null;
  function buildTex() {
    armTex = dustTex = null; if (!M.spiral) return;
    const mk = () => { const cv = document.createElement('canvas'); cv.width = cv.height = TEX; return cv; };
    armTex = mk(); dustTex = mk(); const ts = TEX / 2 / M.Rout, m = M.m, R0 = M.Rin, R1 = M.Rout * .97, ns = 60, gasN = P.gas / 100;
    const path = (c, a, f, n) => { c.beginPath(); for (let j = 0; j <= n; j++) { const R = R0 + (R1 - R0) * j / ns, ph = -Math.log(R / R0) * M.cot + a * TAU / m, x = TEX / 2 + R * f * Math.cos(ph) * ts, y = TEX / 2 - R * f * Math.sin(ph) * ts; j ? c.lineTo(x, y) : c.moveTo(x, y); } };
    let c = armTex.getContext('2d'); c.globalCompositeOperation = 'lighter'; c.lineCap = 'round'; c.lineJoin = 'round';
    for (const [wd, al, fr] of [[.24, .03, 1], [.17, .04, .92], [.12, .05, .8], [.08, .07, .65], [.05, .09, .5], [.03, .1, .35]]) { c.strokeStyle = `rgba(125,168,255,${al * (.55 + .45 * gasN)})`; c.lineWidth = TEX / 2 * wd; for (let a = 0; a < m; a++) { path(c, a, 1, Math.round(ns * fr)); c.stroke(); } }
    c = dustTex.getContext('2d'); c.lineCap = 'round'; c.lineJoin = 'round';
    for (const [wd, al] of [[.034, .22], [.018, .4]]) { c.strokeStyle = `rgba(5,7,16,${al * Math.min(1, .4 + gasN)})`; c.lineWidth = TEX / 2 * wd; for (let a = 0; a < m; a++) { path(c, a, .93, ns); c.stroke(); } }
  }
  // 星は、点の色を数字のならびに直接たしていく（何千回も四角をかくより軽い）
  let SLc = null, SLx = null, SLimg = null, SLw = 0, SLh = 0; const KER = new Map();
  function starBuf(pw, ph) {
    if (!SLc || SLw !== pw || SLh !== ph) { SLc = document.createElement('canvas'); SLc.width = SLw = pw; SLc.height = SLh = ph; SLx = SLc.getContext('2d'); SLimg = SLx.createImageData(pw, ph); } else SLimg.data.fill(0);
    return SLimg.data;
  }
  function kernel(n, soft) {
    const key = (soft ? 's' : 'h') + n; let K = KER.get(key); if (K) return K; K = new Float32Array(n * n * 2); const h = (n - 1) / 2;
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const r = Math.min(1, Math.hypot(x - h, y - h) / (h + .5)), w = soft ? Math.pow(1 - r, 1.6) * .55 : Math.pow(1 - r, 2.6); K[(y * n + x) * 2] = w; K[(y * n + x) * 2 + 1] = soft ? 0 : Math.pow(1 - r, 7); }
    if (KER.size > 40) KER.clear(); KER.set(key, K); return K;
  }
  function stamp(D, pw, ph, K, n, fx, fy, r, g, b, a) {
    const x0 = Math.round(fx - n / 2), y0 = Math.round(fy - n / 2); if (x0 + n <= 0 || y0 + n <= 0 || x0 >= pw || y0 >= ph) return;
    for (let y = Math.max(0, -y0); y < n && y0 + y < ph; y++) { let o = ((y0 + y) * pw + x0) * 4, q = y * n * 2; for (let x = 0; x < n; x++, o += 4, q += 2) { if (x0 + x < 0 || x0 + x >= pw) continue; const w = K[q] * a, wc = K[q + 1] * a * 255; if (w <= .004) continue; D[o] += r * w + wc; D[o + 1] += g * w + wc; D[o + 2] += b * w + wc; D[o + 3] = 255; } }
  }
  function drawGalaxy(c, W, Hh, o) {
    o = o || {}; const g = glob(st.t), small = W < 520, k = clamp(Math.min(W, Hh) / 420, .8, 2.7), d = o.d || 1, pf = o.prof; let tp = pf ? performance.now() : 0;
    const lap = n => { if (pf) { const t = performance.now(); pf[n] = (pf[n] || 0) + t - tp; tp = t; } };
    c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1;
    if (o.bg) c.drawImage(o.bg, 0, 0, W, Hh);
    const cx = W / 2, cy = Hh / 2 - (o.shot ? Hh * .04 : 0), viewR = M.Rout * (1.22 + (g.c - 1) * .8), sc = Math.min(W, Hh) / 2 / viewR;
    const ca = Math.cos(st.az), sa = Math.sin(st.az), ci = Math.cos(st.tilt), si = Math.sin(st.tilt);
    place(g);
    const { wx, wy, wz, ai, sx, sy, sz, bright, f4, f5 } = A;
    let bx0 = 1e9, by0 = 1e9, bx1 = -1e9, by1 = -1e9;   // 星がある場所のわく（ここだけ画面にうつす）
    for (let i = 0; i < N; i++) { const x1 = wx[i] * ca - wy[i] * sa, y1 = wx[i] * sa + wy[i] * ca, X = cx + x1 * sc, Y = cy - (y1 * ci + wz[i] * si) * sc; sx[i] = X; sy[i] = Y; if (X < bx0) bx0 = X; if (X > bx1) bx1 = X; if (Y < by0) by0 = Y; if (Y > by1) by1 = Y; }
    lap('place');
    const proj = (x, y) => { const x1 = x * ca - y * sa, y1 = x * sa + y * ca; return [cx + x1 * sc, cy - y1 * ci * sc]; };
    const SF = g.SF, Rpx = M.Rout * sc * g.c, gasN = P.gas / 100;
    const tex = (img, al) => { if (!img || al < .01) return; c.save(); c.globalAlpha = Math.min(1, al); c.translate(cx, cy); c.scale(sc, -Math.max(.03, ci) * sc); c.rotate(g.phiP + st.az); c.scale(1, -1); c.drawImage(img, -M.Rout, -M.Rout, 2 * M.Rout, 2 * M.Rout); c.restore(); };
    c.globalCompositeOperation = 'lighter';
    // ダークマター（本当は見えない。ボタンをおしたときだけ、うすい紫でかく）
    if (st.halo && P.dm > 0) glowE(c, cx, cy, Rpx * 1.75, Rpx * 1.75 * (.82 + .18 * ci), '150,110,255', .05 + .1 * Math.min(1, P.dm / 100), .03 + .05 * Math.min(1, P.dm / 100));
    // ガスの雲
    const ga = (1 - SF) * .55 + SF * gasN * (M.ell ? .02 : .1);
    if (ga > .012) { c.globalAlpha = SF > .95 ? Math.min(1, ga * 2) : ga; const ps = Rpx * (.34 + .1 * (1 - SF)) * (M.irr ? 1.2 : 1), pst = SF > .95 ? 2 : 1; for (let j = 0; j < puffIdx.length; j += pst) { const i = puffIdx[j]; c.drawImage(j % 3 ? SP_GAS1 : SP_GAS2, sx[i] - ps / 2, sy[i] - ps / 2, ps, ps); } c.globalAlpha = 1; }
    lap('gas');
    // 全体のぼんやりした光
    if (M.ell) glowE(c, cx, cy, Rpx * .95, Rpx * .95 * Math.sqrt(ci * ci + M.qflat * M.qflat * si * si * g.F + (1 - g.F) * si * si), '255,210,150', .5 * SF, .12 * SF);
    else {
      const th = M.hz / M.Rout * 2.2;
      glowE(c, cx, cy, Rpx * .95, Rpx * .95 * Math.sqrt(ci * ci + lerp(1, th * th, g.F) * si * si), '170,185,255', .16 * SF, .07 * SF);
      const rb = Math.max(M.ab * 3.2, M.Rout * .05) * sc * g.c, bq = lerp(1, M.qflat, g.F);
      if (!M.irr) glowE(c, cx, cy, rb, rb * Math.sqrt(ci * ci + bq * bq * si * si), '255,214,150', (.35 + .5 * Math.min(1, P.bulge / 40)) * SF, .12 * SF);
    }
    // 棒
    if (g.B > .02) { const a = proj(Math.cos(g.phiP) * M.Rbar * .92, Math.sin(g.phiP) * M.Rbar * .92), b = proj(-Math.cos(g.phiP) * M.Rbar * .92, -Math.sin(g.phiP) * M.Rbar * .92); c.lineCap = 'round'; c.strokeStyle = `rgba(255,220,170,${.2 * g.B * SF})`; c.lineWidth = M.Rbar * sc * .42 * (.35 + .65 * ci) + 2; c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1]); c.stroke(); c.strokeStyle = `rgba(255,236,200,${.16 * g.B * SF})`; c.lineWidth = M.Rbar * sc * .2 * (.35 + .65 * ci) + 1; c.stroke(); }
    // うでのぼんやりした光
    tex(armTex, g.An * SF);
    lap('glow');
    // 星（ガスの色から、星の色へ）
    const pw = Math.round(W * d), ph = Math.round(Hh * d), D = starBuf(pw, ph), kd = k * d;
    for (let b = 0; b < 5; b++) {
      const col = CLS[b], Bk = buckets[b], al = b < 3 ? .62 : .85, cr = lerp(GASC[0], col[0], SF) * al, cg = lerp(GASC[1], col[1], SF) * al, cb2 = lerp(GASC[2], col[2], SF) * al;
      for (let j = 0; j < Bk.length; j++) {
        const i = Bk[j], s = Math.max(1, Math.round(sz[i] * kd)), x0 = Math.round(sx[i] * d - s / 2), y0 = Math.round(sy[i] * d - s / 2);
        if (x0 < 0 || y0 < 0 || x0 + s > pw || y0 + s > ph) continue;
        for (let yy = 0; yy < s; yy++) { let q = ((y0 + yy) * pw + x0) * 4; for (let xx = 0; xx < s; xx++, q += 4) { D[q] += cr; D[q + 1] += cg; D[q + 2] += cb2; D[q + 3] = 255; } }
      }
    }
    lap('stars');
    // 明るい星、うでの中の若い青い星、赤い星雲
    if (SF > .05) {
      const nb = Math.max(3, Math.round(7 * kd)) | 1, Kb = kernel(nb), ab = .7 * SF;
      for (let i = 0; i < N; i++) if (bright[i]) stamp(D, pw, ph, Kb, nb, sx[i] * d, sy[i] * d, 255, 232, 200, ab);
      const yA = M.irr ? SF : g.An * SF;
      if (yA > .03) {
        const n2 = Math.max(3, Math.round(6.5 * kd)) | 1, K2 = kernel(n2), n3 = Math.max(5, Math.round((15 + 9 * gasN) * kd)) | 1, K3 = kernel(n3, true);
        for (let i = NB; i < N; i++) { if (f4[i] && ai[i] > .62) stamp(D, pw, ph, K2, n2, sx[i] * d, sy[i] * d, 130, 180, 255, .85 * yA); if (f5[i] && ai[i] > .5) stamp(D, pw, ph, K3, n3, sx[i] * d, sy[i] * d, 255, 80, 130, .85 * yA); }
      }
    }
    const pad = Math.ceil((15 + 9 * gasN) * kd) + 4, rx0 = Math.max(0, Math.floor(bx0 * d) - pad), ry0 = Math.max(0, Math.floor(by0 * d) - pad), rw = Math.min(pw, Math.ceil(bx1 * d) + pad) - rx0, rh = Math.min(ph, Math.ceil(by1 * d) + pad) - ry0;
    if (rw > 0 && rh > 0) { SLx.putImageData(SLimg, 0, 0, rx0, ry0, rw, rh); c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(SLc, rx0, ry0, rw, rh, rx0, ry0, rw, rh); c.restore(); }
    lap('sprites');
    c.globalAlpha = 1; c.globalCompositeOperation = 'source-over';
    // 暗い帯（ちり）
    if (dustTex && gasN > .05) tex(dustTex, g.An * SF * 1.25);
    if (!M.ell && !M.irr && gasN > .05 && ci < .35) { c.strokeStyle = `rgba(5,7,16,${Math.min(.8, .9 * g.F * SF * (.3 + gasN) * (1 - ci / .35))})`; c.lineWidth = 1.8 * k; c.lineCap = 'round'; c.beginPath(); c.moveTo(cx - Rpx * .8, cy); c.lineTo(cx + Rpx * .8, cy); c.stroke(); }
    lap('dust');
    if (o.hud === false) return g;
    // 画面の上の文字
    const fs = small ? 11 : 12.5, stg = stageOf(st.t);
    pill(c, W, Hh, stageNames()[stg], 8, 16, 'l', '#e0e7ff', fs);
    pill(c, W, Hh, 'はじまりから ' + st.t.toFixed(1) + '億年', W - 8, 16, 'r', '#c7d2fe', fs);
    const ty = classify();
    pill(c, W, Hh, (stg < 4 ? 'このまま育つと ' : '') + ty + '（' + kindOf(ty) + '）', cx, Hh - 17, 'c', '#fff', small ? 12.5 : 14, 'rgba(79,70,229,.92)');
    // ものさし
    const cand = [1000, 2000, 5000, 10000, 20000, 50000, 100000, 200000]; let bl = cand[0]; for (const v of cand) if (v / LY * sc <= (small ? 90 : 130)) bl = v;
    const bw = bl / LY * sc, by = Hh - (small ? 44 : 46); c.strokeStyle = '#e0e7ff'; c.lineWidth = 1.5; c.beginPath(); c.moveTo(10, by - 4); c.lineTo(10, by); c.lineTo(10 + bw, by); c.lineTo(10 + bw, by - 4); c.stroke();
    c.font = `700 ${small ? 10 : 11}px ${FONT}`; c.fillStyle = '#e0e7ff'; c.textAlign = 'left'; c.textBaseline = 'bottom'; c.fillText(bl >= 10000 ? (bl / 10000) + '万光年' : bl.toLocaleString('ja-JP') + '光年', 12, by - 4);
    if (!st.dragged) pill(c, W, Hh, '👆 ドラッグで、かたむけられます', W - 8, Hh - (small ? 44 : 46), 'r', '#fef08a', small ? 10.5 : 11.5);
    lap('hud');
    return g;
  }
  const perf = { ms: 0, n: 0, sum: 0, cnt: 0 };
  function drawMain() {
    const cv = $('gtMain'), [W, Hh, c, d] = fit(cv), key = W + 'x' + Hh + 'x' + d;
    if (key !== bgKey) { BG = makeBg(W, Hh, d); bgKey = key; }
    const t0 = performance.now(); drawGalaxy(c, W, Hh, { bg: BG, d }); const ms = performance.now() - t0;
    perf.ms = perf.ms ? perf.ms * .9 + ms * .1 : ms; perf.sum += ms; perf.cnt++;
    if (!st.lite && perf.cnt === 50 && perf.sum / 50 > 13) { st.lite = true; build(); }   // おそい端末では点をへらす
  }

  // ---------- ② うでのひみつ（巻きつき問題と密度波） ----------
  const DW_MAX = 10, dw = { tau: 0, play: false, Md: null, own: true, a: null, b: null, Rt: 0, omT: 0, ph0T: 0, cot: 1 / Math.tan(24 * RAD) };
  function dwBuild() {
    dw.own = !!(M && M.spiral); const Md = dw.own ? M : model(C.MW_P); dw.Md = Md;
    const r = rng(99), Rout = Md.Rout, Rin = .16 * Rout, nA = 460, nB = 1700;
    const a = { n: nA, R: new Float32Array(nA), ph: new Float32Array(nA), om: new Float32Array(nA) }, b = { n: nB, R: new Float32Array(nB), ph: new Float32Array(nB), om: new Float32Array(nB), y: new Uint8Array(nB) };
    for (let i = 0; i < nA; i++) { const R = Rout * (.16 + .82 * r()), gph = (r() + r() + r() - 1.5) * .16; a.R[i] = R; a.ph[i] = (i % 2) * Math.PI - Math.log(R / Rin) * dw.cot + gph; a.om[i] = vparts(Md, R).tot / R / TU; }
    for (let i = 0; i < nB; i++) { let R = -Rout / 3.4 * Math.log((1 - r() * .999) * (1 - r() * .999)); if (R > Rout || R < .08 * Rout) R = Rout * Math.sqrt(.02 + .98 * r()); b.R[i] = R; b.ph[i] = TAU * r(); b.om[i] = vparts(Md, R).tot / R / TU; b.y[i] = r() < .3 ? 1 : 0; }
    dw.a = a; dw.b = b; dw.Rin = Rin; dw.Rt = .42 * Rout; dw.omT = vparts(Md, dw.Rt).tot / dw.Rt / TU; dw.OmIn = vparts(Md, Rin).tot / Rin / TU; dw.OmOut = vparts(Md, Rout * .98).tot / (Rout * .98) / TU;
    dw.Op = vparts(Md, .62 * Rout).tot / (.62 * Rout) / TU; dirty.wave = true; waveKey = '';
  }
  const dwArm = (R, tau) => dw.Op * tau - Math.log(Math.max(R, dw.Rin) / dw.Rin) * dw.cot;
  function dwStarB(tau) {   // 右の図の★の場所と、うでの中にいるか
    const ph = .9 + dw.omT * tau, th = ph - dwArm(dw.Rt, tau), d = .8 * Math.sin(2 * th) / 2;
    return { ph: ph - d, inArm: Math.cos(2 * (th - d)) > .25 };
  }
  function drawWave() {
    const cv = $('gtWave'), [W, Hh, c] = fit(cv), small = W < 560, tau = dw.tau, Md = dw.Md;
    c.fillStyle = '#05071a'; c.fillRect(0, 0, W, Hh);
    const pw = small ? W : W / 2, ph_ = small ? Hh / 2 : Hh, rad = Math.min(pw, ph_) * .5 - (small ? 30 : 34), sc = rad / Md.Rout, fs = small ? 10.5 : 12;
    const panels = [[pw / 2, ph_ / 2 + 4], small ? [pw / 2, ph_ + ph_ / 2 + 4] : [pw + pw / 2, ph_ / 2 + 4]];
    c.strokeStyle = 'rgba(255,255,255,.14)'; c.lineWidth = 1; c.beginPath(); if (small) { c.moveTo(0, ph_); c.lineTo(W, ph_); } else { c.moveTo(pw, 0); c.lineTo(pw, Hh); } c.stroke();
    panels.forEach(([cx, cy], pi) => {
      c.strokeStyle = 'rgba(255,255,255,.1)'; c.setLineDash([3, 5]); c.beginPath(); c.arc(cx, cy, rad, 0, TAU); c.stroke(); c.setLineDash([]);
      glowE(c, cx, cy, rad * .22, rad * .22, '255,214,150', .8, .25);
      c.globalCompositeOperation = 'lighter';
      if (pi === 0) {
        // 左：うでが「同じ星のならび」だった場合 → 内側が先に進んで、巻きつく
        c.lineJoin = 'round'; c.strokeStyle = 'rgba(120,165,255,.3)'; c.lineWidth = Math.max(1.5, rad * .035);
        for (let a = 0; a < 2; a++) { c.beginPath(); for (let j = 0; j <= 220; j++) { const R = dw.Rin + (Md.Rout * .98 - dw.Rin) * j / 220, ph = a * Math.PI - Math.log(R / dw.Rin) * dw.cot + vparts(Md, R).tot / R / TU * tau, x = cx + R * Math.cos(ph) * sc, y = cy - R * Math.sin(ph) * sc; j ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke(); }
        c.fillStyle = 'rgba(190,215,255,.9)'; const A2 = dw.a;
        for (let i = 0; i < A2.n; i++) { const ph = A2.ph[i] + A2.om[i] * tau; c.fillRect(cx + A2.R[i] * Math.cos(ph) * sc - .9, cy - A2.R[i] * Math.sin(ph) * sc - .9, 1.9, 1.9); }
      } else {
        // 右：うでが「混んでいる場所の波」の場合 → 星は入れかわるが、形は残る
        const B2 = dw.b; c.lineCap = 'round'; c.lineJoin = 'round';
        for (const [wd, al] of [[.2, .1], [.1, .14]]) { c.strokeStyle = `rgba(120,165,255,${al})`; c.lineWidth = rad * wd; for (let a = 0; a < 2; a++) { c.beginPath(); for (let j = 0; j <= 50; j++) { const R = dw.Rin * 1.25 + (Md.Rout * .97 - dw.Rin * 1.25) * j / 50, ph = dwArm(R, tau) + a * Math.PI, x = cx + R * Math.cos(ph) * sc, y = cy - R * Math.sin(ph) * sc; j ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke(); } }
        for (let pass = 0; pass < 2; pass++) {
          c.fillStyle = pass ? 'rgba(160,200,255,.95)' : 'rgba(255,236,210,.8)';
          for (let i = 0; i < B2.n; i++) {
            const R = B2.R[i]; let ph = B2.ph[i] + B2.om[i] * tau, ind = 0;
            if (R > dw.Rin) { const w = sm((R - dw.Rin) / (.5 * dw.Rin)), th = ph - dwArm(R, tau), d = .8 * w * Math.sin(2 * th) / 2; ph -= d; ind = w * (.5 + .5 * Math.cos(2 * (th - d))); }
            const blue = B2.y[i] && ind > .62; if (blue !== !!pass) continue;
            const s = pass ? 2.3 : 1.7; c.fillRect(cx + R * Math.cos(ph) * sc - s / 2, cy - R * Math.sin(ph) * sc - s / 2, s, s);
          }
        }
      }
      c.globalCompositeOperation = 'source-over';
      // ★ 追いかける星
      let sp, inArm = true;
      if (pi === 0) sp = -Math.log(dw.Rt / dw.Rin) * dw.cot + dw.omT * tau;
      else {
        c.lineWidth = 2; c.lineCap = 'round';
        for (let j = 26; j >= 1; j--) { const t1 = tau - j * .012, t0 = tau - (j + 1) * .012; if (t0 < 0) continue; const p0 = dwStarB(t0), p1 = dwStarB(t1); c.strokeStyle = (p1.inArm ? 'rgba(125,211,252,' : 'rgba(253,224,71,') + (.75 * (1 - j / 27)) + ')'; c.beginPath(); c.moveTo(cx + dw.Rt * Math.cos(p0.ph) * sc, cy - dw.Rt * Math.sin(p0.ph) * sc); c.lineTo(cx + dw.Rt * Math.cos(p1.ph) * sc, cy - dw.Rt * Math.sin(p1.ph) * sc); c.stroke(); }
        const q = dwStarB(tau); sp = q.ph; inArm = q.inArm;
      }
      const tx = cx + dw.Rt * Math.cos(sp) * sc, ty = cy - dw.Rt * Math.sin(sp) * sc;
      c.strokeStyle = '#fde047'; c.lineWidth = 2; c.beginPath(); c.arc(tx, ty, 7, 0, TAU); c.stroke(); c.fillStyle = '#fde047'; c.font = `700 ${small ? 12 : 13}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('★', tx, ty + .5);
      const top = cy - ph_ / 2 - 4 + 15, bot = cy + ph_ / 2 - 4 - 15, x0 = cx - pw / 2, lim = x0 + pw;
      c.save(); c.beginPath(); c.rect(x0, top - 15, pw, ph_); c.clip();
      const pl = (txt, y, col, bg) => { c.font = `700 ${fs}px ${FONT}`; let f = fs; while (f > 8.5 && c.measureText(txt).width + 16 > pw - 6) { f -= .5; c.font = `700 ${f}px ${FONT}`; } const w = c.measureText(txt).width + 14; c.fillStyle = bg; c.beginPath(); c.roundRect ? c.roundRect(cx - w / 2, y - (f + 10) / 2, w, f + 10, (f + 10) / 2) : c.rect(cx - w / 2, y - (f + 10) / 2, w, f + 10); c.fill(); c.fillStyle = col; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(txt, cx, y + .5); };
      pl(pi === 0 ? '❌ もしも：うで＝同じ星のならび' : '⭕ 本当は：うで＝混んでいる場所の波', top, '#fff', pi === 0 ? 'rgba(190,60,90,.88)' : 'rgba(30,120,110,.9)');
      pl(pi === 0 ? (tau < .3 ? '★はずっと同じうでの中。でも…' : 'うでが巻きついてしまう（巻きつき問題）') : (inArm ? '★は いま うでの中（混んでいて、ゆっくり）' : '★は うでを出て、次のうでへ向かう'), bot, pi === 0 ? '#fecdd3' : '#a7f3d0', 'rgba(6,10,30,.8)');
      c.restore();
    });
  }
  let waveKey = '';
  function waveDom() {
    const key = Math.round(dw.tau * 100) + '|' + dw.play + '|' + dw.own; if (key === waveKey) return; waveKey = key;
    const tau = dw.tau, turns = om => (om * tau / TAU).toFixed(1) + '周';
    $('gtTauV').textContent = tau.toFixed(1) + '億年'; $('wIn').textContent = turns(dw.OmIn); $('wOut').textContent = turns(dw.OmOut);
    $('wWind').textContent = ((dw.OmIn - dw.OmOut) * tau / TAU).toFixed(1) + '周ぶん';
    $('wPass').textContent = Math.max(0, Math.floor((dw.omT - dw.Op) * tau * 2 / TAU + .25)) + '回';
    $('gtWPlay').textContent = dw.play ? '⏸ 止める' : tau >= DW_MAX ? '▶ もう一度' : tau > 0 ? '▶ つづける' : '▶ 回してみる';
    $('gtWaveNote').textContent = (dw.own ? '①で作った銀河の回る速さを使っています。' : 'いまの銀河には うでがないので、「天の川ふう」の銀河で説明します。') +
      (tau < .2 ? '左も右も、はじめは同じ2本のうでです。「▶ 回してみる」をおして、★の星を追いかけてみましょう。' :
        '内側の星は' + turns(dw.OmIn) + '、外側の星は' + turns(dw.OmOut) + '回りました。内側ほど短い時間で1周するので、左のうでは' + ((dw.OmIn - dw.OmOut) * tau / TAU).toFixed(1) + '周ぶんも巻きつきました。右は、星がうでを通りぬけていくので、うでの形が残ります。');
  }

  // ---------- ③ 回転曲線 ----------
  let binCache = null;
  function bins() {
    if (binCache) return binCache; const nb = 12, s = new Float64Array(nb), n = new Float64Array(nb), Rm = M.Rout;
    for (let i = 0; i < N; i++) { if (A.kind[i] === 2) continue; const b = Math.min(nb - 1, Math.floor(A.Rf[i] / Rm * nb)); s[b] += A.vt[i]; n[b]++; }
    binCache = []; for (let b = 0; b < nb; b++) if (n[b] >= 6) binCache.push({ r: (b + .5) / nb * Rm, v: s[b] / n[b] }); return binCache;
  }
  function rotCurve(n) {
    n = n || 10; const out = [], bs = bins();
    for (let k = 1; k <= n; k++) { const r = M.Rout * 1.2 * k / n, p = vparts(M, r); let near = null; bs.forEach(b => { if (!near || Math.abs(b.r - r) < Math.abs(near.r - r)) near = b; });
      out.push({ ly: Math.round(r * LY), kpc: +r.toFixed(2), v: +p.tot.toFixed(1), visible: +p.vis.toFixed(1), dark: +p.dark.toFixed(1), stars: near && Math.abs(near.r - r) < M.Rout / 10 ? +near.v.toFixed(1) : null }); }
    return out;
  }
  function drawCurve() {
    const cv = $('gtCurve'), [W, Hh, c] = fit(cv), small = W < 520, L = small ? 40 : 52, Rr = 12, T0 = 14, B = small ? 40 : 44;
    c.fillStyle = '#070a1f'; c.fillRect(0, 0, W, Hh);
    const rmax = Math.max(M.Rout * 1.3, C.SUN_R * 1.25), showSun = true; let vm = C.SUN_V * 1.1;
    for (let j = 1; j <= 60; j++) vm = Math.max(vm, vparts(M, rmax * j / 60).tot * 1.08); vm = Math.ceil(vm / 50) * 50;
    const X = r => L + r / rmax * (W - L - Rr), Y = v => Hh - B - v / vm * (Hh - T0 - B);
    c.font = `700 ${small ? 10 : 11.5}px ${FONT}`; c.lineWidth = 1;
    for (let v = 0; v <= vm; v += vm > 400 ? 100 : 50) { c.strokeStyle = 'rgba(255,255,255,.1)'; c.beginPath(); c.moveTo(L, Y(v)); c.lineTo(W - Rr, Y(v)); c.stroke(); c.fillStyle = '#c7d2fe'; c.textAlign = 'right'; c.textBaseline = 'middle'; c.fillText(v, L - 5, Y(v)); }
    const rly = rmax * LY, stepL = [2000, 5000, 10000, 20000, 50000].find(s => rly / s <= (small ? 5 : 8)) || 50000;
    c.textAlign = 'center'; c.textBaseline = 'top';
    for (let l = 0; l <= rly; l += stepL) { const x = X(l / LY); c.strokeStyle = 'rgba(255,255,255,.07)'; c.beginPath(); c.moveTo(x, T0); c.lineTo(x, Hh - B); c.stroke(); c.fillStyle = '#c7d2fe'; c.fillText(l === 0 ? '0' : (l / 10000) + '万', x, Hh - B + 5); }
    c.fillText('中心からの距離（光年）', (L + W - Rr) / 2, Hh - B + (small ? 21 : 23));
    c.save(); c.translate(small ? 9 : 12, (T0 + Hh - B) / 2); c.rotate(-Math.PI / 2); c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('回る速さ（km/秒）', 0, 0); c.restore();
    const n = 90, pts = []; for (let j = 0; j <= n; j++) { const r = rmax * j / n; pts.push([r, j ? vparts(M, r) : { vis: 0, dark: 0, tot: 0 }]); }
    // 見える物質だけの線と、じっさいの線のあいだ＝ダークマターのぶん
    c.fillStyle = 'rgba(167,139,250,.2)'; c.beginPath(); pts.forEach(([r, p], j) => j ? c.lineTo(X(r), Y(p.tot)) : c.moveTo(X(r), Y(p.tot))); for (let j = n; j >= 0; j--) c.lineTo(X(pts[j][0]), Y(pts[j][1].vis)); c.closePath(); c.fill();
    const line = (key, col, w, dash) => { c.strokeStyle = col; c.lineWidth = w; c.setLineDash(dash || []); c.beginPath(); pts.forEach(([r, p], j) => j ? c.lineTo(X(r), Y(p[key])) : c.moveTo(X(r), Y(p[key]))); c.stroke(); c.setLineDash([]); };
    line('dark', '#c4b5fd', 1.5, [3, 4]); line('vis', '#fdba74', 2.2, [7, 5]); line('tot', '#7dd3fc', 3.2);
    // ふち
    const xe = X(M.Rout); c.strokeStyle = 'rgba(255,255,255,.45)'; c.setLineDash([4, 4]); c.lineWidth = 1; c.beginPath(); c.moveTo(xe, T0); c.lineTo(xe, Hh - B); c.stroke(); c.setLineDash([]);
    pill(c, W, Hh, '銀河のふち', xe, T0 + 12, 'c', '#e0e7ff', small ? 10 : 11);
    // ①の星
    c.fillStyle = '#fde047'; bins().forEach(b => { c.beginPath(); c.arc(X(b.r), Y(b.v), small ? 3 : 3.6, 0, TAU); c.fill(); });
    // 天の川銀河の太陽
    if (showSun) { const x = X(C.SUN_R), y = Y(C.SUN_V); c.fillStyle = '#f87171'; c.strokeStyle = '#fff'; c.lineWidth = 2; c.beginPath(); c.arc(x, y, 5.5, 0, TAU); c.fill(); c.stroke(); pill(c, W, Hh, '☀ 太陽 秒速' + C.SUN_V + 'km', x, y - 19, 'c', '#fecaca', small ? 10 : 11); }
    // 差の矢印
    const pe = vparts(M, M.Rout); if (pe.tot - pe.vis > vm * .06) { const x = xe - 12, y1 = Y(pe.vis), y2 = Y(pe.tot); c.strokeStyle = '#ddd6fe'; c.lineWidth = 1.5; c.beginPath(); c.moveTo(x, y1 - 3); c.lineTo(x, y2 + 3); c.moveTo(x - 4, y2 + 8); c.lineTo(x, y2 + 3); c.lineTo(x + 4, y2 + 8); c.moveTo(x - 4, y1 - 8); c.lineTo(x, y1 - 3); c.lineTo(x + 4, y1 - 8); c.stroke(); pill(c, W, Hh, 'この差がダークマター', x - 8, (y1 + y2) / 2, 'r', '#ede9fe', small ? 10 : 11, 'rgba(91,33,182,.85)'); }
  }

  // ---------- 画面の文字 ----------
  const man = l => (l / 10000).toFixed(1) + '万光年';
  const spinWord = v => v < C.E_SPIN ? '弱い' : v < 60 ? '中くらい' : v < 85 ? '強い' : 'とても強い';
  const gasWord = v => v < C.S0_GAS ? 'ほとんどない' : v < 35 ? '少なめ' : v < 65 ? 'ふつう' : '多い';
  const lumpWord = v => v < 30 ? 'なめらか' : v < C.IRR_L ? '少しむら' : 'でこぼこ';
  function reason() {
    const t = M.type;
    if (M.irr) return '星が少ない小さな銀河（' + M.S + '億個）で、材料のむらが大きい（' + P.lumpy + '）ので、形のそろわない「不規則銀河（Irr）」になりました。あちこちのかたまりで、青い若い星が生まれています。';
    if (M.ell) return '回転が弱い（' + P.spin + '）ので、平らな円盤になれず、まるい「楕円銀河（' + t + '）」になりました。うでや棒はできません。回転を' + C.E_SPIN + '以上にすると、円盤ができます。' + (t === 'E0' ? '' : '真上から見るとまるく、真横から見るとつぶれて見えます。');
    if (M.len) return '回転が強い（' + P.spin + '）ので円盤になりましたが、ガスが少ない（' + P.gas + '）ので、うでができません。「レンズ状銀河（' + t + '）」です。ガスを' + C.S0_GAS + '以上にすると、うでができます。';
    return '回転が強い（' + P.spin + '）ので平らな円盤になり、ガスがある（' + P.gas + '）ので、うでができました。バルジが星の' + P.bulge + '%なので ' + t.slice(-1) + '型（' + (t.slice(-1) === 'a' ? 'うでがきつく巻く' : t.slice(-1) === 'b' ? '中くらいの巻き' : 'うでがゆるく開く') + '）。' + (M.bar ? '棒があるので「棒渦巻銀河（' + t + '）」です。' : '棒がないので「渦巻銀河（' + t + '）」です。');
  }
  const FORK = [['楕円銀河', ['E0', 'E1', 'E2', 'E3', 'E4', 'E5', 'E6', 'E7']], ['レンズ状銀河', ['S0', 'SB0']], ['渦巻銀河', ['Sa', 'Sb', 'Sc']], ['棒渦巻銀河', ['SBa', 'SBb', 'SBc']], ['不規則銀河', ['Irr']]];
  function presetFor(t) {
    const p = Object.assign({}, C.MW_P, { lumpy: 20 });
    if (t === 'Irr') return Object.assign(p, { si: 3, spin: 55, bulge: 5, gas: 80, lumpy: 85, bar: false });
    if (t[0] === 'E') return Object.assign(p, { spin: +t[1] * 5, gas: 5, bulge: 40, bar: false });
    p.bar = t.indexOf('SB') === 0; const k = t.slice(-1);
    if (k === '0') return Object.assign(p, { gas: 5, bulge: 40 });
    return Object.assign(p, { bulge: k === 'a' ? 55 : k === 'b' ? 30 : 10, gas: k === 'a' ? 25 : k === 'b' ? 40 : 60, arms: k === 'c' ? 4 : 2 });
  }
  const PRE = [['天の川ふう', C.MW_P], ['まるい楕円銀河', presetFor('E2')], ['レンズ状銀河', presetFor('S0')], ['きつく巻いた渦巻', presetFor('Sa')], ['ゆるく開いた渦巻', presetFor('Sc')], ['棒渦巻', presetFor('SBb')], ['小さな不規則銀河', presetFor('Irr')], ['ダークマターなし', Object.assign({}, C.MW_P, { dm: 0 })]];
  const same = (a, b) => ['si', 'spin', 'bulge', 'gas', 'arms', 'dm', 'lumpy'].every(k => a[k] === b[k]) && !!a.bar === !!b.bar;
  let domKey = '', timeKey = '';
  function dom() {
    const stg = stageOf(st.t), tk = Math.round(Math.min(st.t, TD) * 100) + '|' + stg + '|' + st.play + '|' + (st.t >= TD);
    if (tk !== timeKey) {
      timeKey = tk;
      $('gtSteps').innerHTML = stageNames().map((s, i) => `<span class="${i === stg ? 'on' : i < stg ? 'done' : ''}">${s}</span>`).join('');
      if (document.activeElement !== $('gtTime')) $('gtTime').value = Math.round(Math.min(st.t, TD) * 100);
      $('gtTimeV').textContent = st.t >= TD ? 'できあがり' : st.t.toFixed(1) + '億年';
      $('gtPlay').textContent = st.play ? '⏸ 止める' : '▶ 動かす';
    }
    const key = JSON.stringify(P) + '|' + st.speed + '|' + Math.round(st.tilt / RAD) + '|' + st.halo + '|' + N; if (key === domKey) return; domKey = key;
    const ty = M.type, pe = vparts(M, M.Rout), dly = 2 * M.Rout * LY;
    $('gtS').value = P.si; $('gtSpin').value = P.spin; $('gtBulge').value = P.bulge; $('gtGas').value = P.gas; $('gtArms').value = P.arms; $('gtDm').value = P.dm; $('gtDm2').value = P.dm; $('gtLump').value = P.lumpy; $('gtTilt').value = Math.round(st.tilt / RAD);
    $('gtSV').textContent = M.S.toLocaleString('ja-JP') + '億個'; $('gtSS').textContent = '画面の点は' + N.toLocaleString('ja-JP') + '個。点1つが、星 約' + (+(M.S * 1e8 / N / 1e4).toPrecision(2)).toLocaleString('ja-JP') + '万個ぶんです。';
    $('gtSpinV').textContent = P.spin + '（' + spinWord(P.spin) + '）'; $('gtBulgeV').textContent = '星の' + P.bulge + '%';
    $('gtGasV').textContent = P.gas + '（' + gasWord(P.gas) + '）'; $('gtArmsV').textContent = P.arms + '本';
    $('gtArmsS').textContent = M.spiral ? 'うでの本数です。本当は、銀河が自分で決めます。' : 'いまの銀河（' + kindOf(ty) + '）には、うでができません。';
    $('gtDmV').textContent = $('gtDm2V').textContent = '天の川ふうの' + (P.dm / 100).toFixed(2).replace(/0$/, '') + '倍'; $('gtLumpV').textContent = P.lumpy + '（' + lumpWord(P.lumpy) + '）';
    $('gtBarV').textContent = P.bar ? (M.bar ? 'あり' : 'あり（この種類ではできない）') : 'なし'; $('gtTiltV').textContent = Math.round(st.tilt / RAD) + '°';
    [...$('gtBar').querySelectorAll('button')].forEach(b => b.classList.toggle('on', (b.dataset.v === '1') === !!P.bar));
    [...$('gtSpeed').querySelectorAll('button')].forEach(b => b.classList.toggle('on', +b.dataset.v === st.speed));
    [...$('gtView').querySelectorAll('button[data-v]')].forEach(b => b.classList.toggle('on', +b.dataset.v === Math.round(st.tilt / RAD)));
    $('gtHalo').classList.toggle('on', st.halo);
    [...$('gtPre').querySelectorAll('button')].forEach((b, i) => b.classList.toggle('on', same(P, PRE[i][1])));
    [...$('gtFork').querySelectorAll('button')].forEach(b => b.classList.toggle('on', b.dataset.t === ty));
    $('sType').textContent = ty; $('sTypeS').textContent = kindOf(ty);
    $('sD').textContent = '約' + man(dly); $('sDS').textContent = '天の川銀河の' + (dly / 100000).toFixed(2) + '倍';
    $('sN').textContent = M.S.toLocaleString('ja-JP') + '億個'; $('sNS').textContent = '天の川ふう（' + C.S_MW + '億個）の' + (M.S / C.S_MW).toFixed(2) + '倍';
    $('sV').textContent = '秒速' + Math.round(pe.tot) + 'km'; $('sVS').textContent = '1周 約' + (TAU * M.Rout / pe.tot * TU).toFixed(1) + '億年';
    $('gtNote').textContent = reason();
    // ③
    let pk = 0; for (let j = 1; j <= 60; j++) pk = Math.max(pk, vparts(M, M.Rout * j / 60).tot);
    const ratio = pe.tot / pk, frac = pe.dark * pe.dark / (pe.tot * pe.tot);
    $('cV').textContent = '秒速' + Math.round(pe.tot) + 'km'; $('cVis').textContent = '秒速' + Math.round(pe.vis) + 'km'; $('cFrac').textContent = Math.round(frac * 100) + '%';
    $('cShape').textContent = ratio >= .9 ? 'ほぼ平ら' : ratio >= .75 ? '少し下がる' : '大きく下がる'; $('cShapeS').textContent = 'いちばん速い所の' + Math.round(ratio * 100) + '%';
    $('gtCurveNote').textContent = P.dm === 0 ? 'ダークマターが0だと、外側ほどおそくなります（ふちの速さは、いちばん速い所の' + Math.round(ratio * 100) + '%）。本当の渦巻銀河は外側でも速さが変わらないので、見えない重さ＝ダークマターがあると考えられています。'
      : 'ふちでは、見える物質だけなら秒速' + Math.round(pe.vis) + 'kmのはずが、ダークマターの重さが加わって秒速' + Math.round(pe.tot) + 'kmで回っています。スライダーを0にして、外側が下がるのをたしかめてみましょう。';
    // ④
    const rs = Math.min(C.SUN_R, M.Rout), ps = vparts(M, rs), inside = C.SUN_R <= M.Rout, T = TAU * rs / ps.tot * TU, sunT = TAU * C.SUN_R / C.SUN_V * TU;
    const where = inside ? '中心から2万5800光年の所' : 'ふち（中心から' + man(rs * LY) + '）';
    $('gtCmp').innerHTML = '<table><thead><tr><th></th><th>天の川銀河</th><th>あなたの銀河' + (st.name ? '「' + esc(st.name) + '」' : '') + '</th></tr></thead><tbody>' + [
      ['種類', '棒渦巻銀河（Sc または SBc とされることが多い）', '<b>' + ty + '</b>（' + kindOf(ty) + '）'],
      ['直径', '約10万光年', '<b>約' + man(dly) + '</b>（' + (dly / 100000).toFixed(2) + '倍）'],
      ['星の数', '約1000億〜2000億個', '<b>' + M.S.toLocaleString('ja-JP') + '億個</b>'],
      ['回る速さ', '太陽の場所（中心から2万5800光年）で 秒速約' + C.SUN_V + 'km', where + 'で <b>秒速' + Math.round(ps.tot) + 'km</b>'],
      ['1周の時間', '太陽は 約' + sunT.toFixed(1) + '億年〜2.5億年', where + 'の星は <b>約' + T.toFixed(1) + '億年</b>'],
      ['うで', '4本（NASAの解説。数え方には、いくつかの説があります）', M.spiral ? '<b>' + P.arms + '本</b>' : 'なし'],
      ['棒', 'あり', M.bar ? 'あり' : 'なし'],
    ].map(r => '<tr><th>' + r[0] + '</th><td>' + r[1] + '</td><td>' + r[2] + '</td></tr>').join('') + '</tbody></table>';
    $('gtEnd').innerHTML = '<b>🌌 まとめ</b>　いまの銀河は「<b>' + ty + '（' + kindOf(ty) + '）</b>」。直径は約' + man(dly) + '、星は' + M.S.toLocaleString('ja-JP') + '億個。ふちの星は秒速' + Math.round(pe.tot) + 'kmで、約' + (TAU * M.Rout / pe.tot * TU).toFixed(1) + '億年かけて1周します。回転・ガス・ダークマターを変えて、形と回り方がどう変わるか、ためしてみましょう。';
  }
  const esc = s => String(s).replace(/[&<>"']/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch]));

  // ---------- ループ ----------
  const dirty = { main: true, wave: true, curve: true };
  const vis = {};
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => es.forEach(e => { vis[e.target.id] = e.isIntersecting; if (e.isIntersecting) dirty[{ gtMain: 'main', gtWave: 'wave', gtCurve: 'curve' }[e.target.id]] = true; }), { rootMargin: '120px' }); ['gtMain', 'gtWave', 'gtCurve'].forEach(id => io.observe($(id))); }
  const seen = id => vis[id] !== false;
  const rate = () => (st.t < TD ? .85 : .2) * st.speed;      // 1秒で進む時間（億年）。育つまでは速く、できあがったらゆっくり
  function sim(dt) {
    if (st.play) { st.t += rate() * dt; dirty.main = true; }
    if (dw.play) { dw.tau = Math.min(DW_MAX, dw.tau + dt * .3); if (dw.tau >= DW_MAX) dw.play = false; if (document.activeElement !== $('gtTau')) $('gtTau').value = Math.round(dw.tau * 100); dirty.wave = true; }
  }
  function drawAll(force) {
    if ((dirty.main && seen('gtMain')) || force) { drawMain(); dirty.main = false; }
    if ((dirty.wave && seen('gtWave')) || force) { drawWave(); dirty.wave = false; }
    if ((dirty.curve && seen('gtCurve')) || force) { drawCurve(); dirty.curve = false; }
    dom(); waveDom();
  }
  let lastT = 0;
  function loop(ts) { const dt = Math.min(.05, lastT ? (ts - lastT) / 1000 : .016); lastT = ts; sim(dt); drawAll(); requestAnimationFrame(loop); }

  // ---------- 操作 ----------
  function setP(o, regrow) {
    if (o.stars != null) { let bi = 0; SL.forEach((v, i) => { if (Math.abs(Math.log(v / o.stars)) < Math.abs(Math.log(SL[bi] / o.stars))) bi = i; }); P.si = bi; }
    if (o.si != null) P.si = clamp(Math.round(+o.si), 0, SL.length - 1);
    if (o.spin != null) P.spin = clamp(Math.round(+o.spin), 0, 100);
    if (o.bulge != null) P.bulge = clamp(Math.round(+o.bulge), 0, 80);
    if (o.gas != null) P.gas = clamp(Math.round(+o.gas), 0, 100);
    if (o.arms != null) P.arms = clamp(Math.round(+o.arms), 2, 6);
    if (o.bar != null) P.bar = !!o.bar;
    if (o.dm != null) P.dm = clamp(Math.round(+o.dm / 5) * 5, 0, 200);
    if (o.lumpy != null) P.lumpy = clamp(Math.round(+o.lumpy), 0, 100);
    build(); if (regrow) grow(); dom(); waveDom();
  }
  function grow() { st.t = 0; st.play = true; dirty.main = true; timeKey = ''; }
  $('gtPre').innerHTML = '<span class="gt-lab">ためす</span>' + PRE.map((p, i) => `<button type="button" data-i="${i}">${p[0]}</button>`).join('');
  $('gtPre').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setP(PRE[+b.dataset.i][1]); });
  $('gtFork').innerHTML = FORK.map(r => '<div class="row"><span>' + r[0] + '</span>' + r[1].map(t => `<button type="button" data-t="${t}">${t}</button>`).join('') + '</div>').join('');
  $('gtFork').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setP(presetFor(b.dataset.t)); });
  [['gtS', 'si'], ['gtSpin', 'spin'], ['gtBulge', 'bulge'], ['gtGas', 'gas'], ['gtArms', 'arms'], ['gtDm', 'dm'], ['gtDm2', 'dm'], ['gtLump', 'lumpy']].forEach(([id, k]) => $(id).addEventListener('input', e => setP({ [k]: +e.target.value })));
  $('gtBar').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setP({ bar: b.dataset.v === '1' }); });
  $('gtGrow').addEventListener('click', grow);
  $('gtPlay').addEventListener('click', () => { st.play = !st.play; timeKey = ''; });
  $('gtTime').addEventListener('input', e => { st.play = false; st.t = +e.target.value / 100; dirty.main = true; });
  $('gtSpeed').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.speed = +b.dataset.v; domKey = ''; } });
  $('gtView').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if (b.dataset.halo) st.halo = !st.halo; else st.tilt = +b.dataset.v * RAD; dirty.main = true; domKey = ''; dom(); });
  $('gtTilt').addEventListener('input', e => { st.tilt = +e.target.value * RAD; dirty.main = true; domKey = ''; dom(); });
  $('gtName').addEventListener('input', e => { st.name = e.target.value.slice(0, 16); domKey = ''; dom(); });
  const mc = $('gtMain'); let drag = null;
  mc.addEventListener('pointerdown', e => { drag = { x: e.clientX, y: e.clientY }; try { mc.setPointerCapture(e.pointerId); } catch (er) { /* なくても動く */ } });
  mc.addEventListener('pointermove', e => { if (!drag) return; const dx = e.clientX - drag.x, dy = e.clientY - drag.y; drag.x = e.clientX; drag.y = e.clientY; st.az += dx * .008; st.tilt = clamp(st.tilt + dy * .007, 0, Math.PI / 2); st.dragged = true; dirty.main = true; domKey = ''; dom(); });
  ['pointerup', 'pointercancel', 'pointerleave'].forEach(n => mc.addEventListener(n, () => { drag = null; }));
  $('gtTau').addEventListener('input', e => { dw.play = false; dw.tau = +e.target.value / 100; dirty.wave = true; });
  $('gtWPlay').addEventListener('click', () => { if (dw.play) { dw.play = false; waveKey = ''; return; } if (dw.tau >= DW_MAX) dw.tau = 0; dw.play = true; });
  $('gtWRe').addEventListener('click', () => { dw.play = false; dw.tau = 0; $('gtTau').value = 0; dirty.wave = true; });
  window.addEventListener('resize', () => { dirty.main = dirty.wave = dirty.curve = true; });

  // ---------- 画像で保存 ----------
  function makeShot() {
    const S = 1080, cv = document.createElement('canvas'); cv.width = cv.height = S; const c = cv.getContext('2d');
    drawGalaxy(c, S, S, { bg: makeBg(S, S, 1), hud: false, shot: true, d: 1 });
    const ty = M.type, g = c.createLinearGradient(0, S - 250, 0, S); g.addColorStop(0, 'rgba(2,3,10,0)'); g.addColorStop(.45, 'rgba(2,3,10,.82)'); g.addColorStop(1, 'rgba(2,3,10,.95)'); c.fillStyle = g; c.fillRect(0, S - 250, S, 250);
    c.textAlign = 'left'; c.textBaseline = 'alphabetic'; c.fillStyle = '#fff'; c.font = `800 58px ${FONT}`; let nm = st.name.trim() || '名前のない銀河', f = 58; while (f > 30 && c.measureText(nm).width > S - 96) { f -= 2; c.font = `800 ${f}px ${FONT}`; } c.fillText(nm, 48, S - 128);
    c.font = `700 32px ${FONT}`; c.fillStyle = '#c7d2fe'; c.fillText(ty + '（' + kindOf(ty) + '）　直径 約' + man(2 * M.Rout * LY) + '　星 ' + M.S.toLocaleString('ja-JP') + '億個', 48, S - 78);
    c.font = `600 24px ${FONT}`; c.fillStyle = '#a5b4fc'; c.fillText('回転 ' + P.spin + '／バルジ ' + P.bulge + '%／ガス ' + P.gas + '／ダークマター ' + (P.dm / 100) + '倍' + (M.spiral ? '／うで ' + P.arms + '本' : '') + (M.bar ? '／棒あり' : ''), 48, S - 38);
    c.textAlign = 'right'; c.fillStyle = '#e0e7ff'; c.font = `700 24px ${FONT}`; c.fillText('シミュラボ「銀河を作ろう」 shimulabo.com', S - 40, 50);
    return cv;
  }
  $('gtSave').addEventListener('click', () => {
    const b = $('gtSave'), o = '📷 画像で保存';
    try { makeShot().toBlob(bl => { if (!bl) { b.textContent = '保存できませんでした'; return; } const a = document.createElement('a'), u = URL.createObjectURL(bl); a.href = u; a.download = 'ginga-' + M.type + '.png'; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(u), 5000); b.textContent = '✓ 保存しました'; }, 'image/png'); }
    catch (e) { b.textContent = '保存できませんでした'; }
    setTimeout(() => b.textContent = o, 1800);
  });

  // ---------- シェア ----------
  function shareText() {
    const ty = M.type;
    return `🌌 自分で銀河を育てたら「${ty}（${kindOf(ty)}）」になった！${st.name.trim() ? ' 名前は「' + st.name.trim() + '」。' : ''} 直径 約${man(2 * M.Rout * LY)}・星${M.S.toLocaleString('ja-JP')}億個。回転やダークマターを変えると、形も回り方も変わる。`;
  }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- はじめる ----------
  if (st.calm) { st.t = TD + 1; st.play = false; }     // 動きを減らす設定の端末では、できあがった銀河を止めて見せる
  build(); drawAll(true);
  requestAnimationFrame(loop);
  window.__t = {
    // set({stars(億個), spin, bulge, gas, arms, bar, dm, lumpy, tilt(°), az, t(億年), play, tau, name, halo})
    set(o) {
      o = o || {}; setP(o);
      if (o.tilt != null) st.tilt = clamp(+o.tilt, 0, 90) * RAD;
      if (o.az != null) st.az = +o.az;
      if (o.t != null) st.t = Math.max(0, +o.t);
      if (o.play != null) st.play = !!o.play;
      if (o.halo != null) st.halo = !!o.halo;
      if (o.tau != null) { dw.play = false; dw.tau = clamp(+o.tau, 0, DW_MAX); $('gtTau').value = Math.round(dw.tau * 100); }
      if (o.name != null) { st.name = String(o.name).slice(0, 16); $('gtName').value = st.name; }
      domKey = timeKey = waveKey = ''; drawAll(true); return this.s;
    },
    // run(秒)：そのぶん画面の時間を進める（育つまでは1秒＝0.85億年、できあがったあとは1秒＝0.2億年。速さボタンの倍率もかかる）
    run(sec) { sec = Math.max(0, +sec || 0); const n = Math.max(1, Math.round(sec * 30)), was = st.play; st.play = true; for (let i = 0; i < n; i++) sim(sec / n); st.play = was; drawAll(true); return this.s; },
    grow() { grow(); drawAll(true); return this.s; },
    classify() { return classify(); },
    rotCurve(n) { return rotCurve(n); },
    // bench(回数)：①の絵を何回もかいて、1コマの平均の時間（ミリ秒）を返す
    bench(n) { n = n || 60; const cv = $('gtMain'), [W, Hh, c, d] = fit(cv); const t0 = performance.now(); for (let i = 0; i < n; i++) { st.t += .01; drawGalaxy(c, W, Hh, { bg: BG, d }); } return +((performance.now() - t0) / n).toFixed(2); },
    // prof(回数)：①の絵のどこに時間がかかっているか（ミリ秒／1コマ）
    prof(n) { n = n || 40; const cv = $('gtMain'), [W, Hh, c, d] = fit(cv), pf = {}; for (let i = 0; i < n; i++) { st.t += .01; drawGalaxy(c, W, Hh, { bg: BG, d, prof: pf }); } Object.keys(pf).forEach(k => pf[k] = +(pf[k] / n).toFixed(2)); return pf; },
    shot() { return makeShot().toDataURL('image/png').length; },
    get s() {
      const pe = vparts(M, M.Rout), g = glob(st.t);
      return { stars: M.S, si: P.si, spin: P.spin, bulge: P.bulge, gas: P.gas, arms: P.arms, bar: P.bar, dm: P.dm, lumpy: P.lumpy, type: M.type, kind: kindOf(M.type), dots: N, bulgeDots: NB, lite: st.lite,
        diameterLy: Math.round(2 * M.Rout * LY), edgeV: +pe.tot.toFixed(1), edgeVisible: +pe.vis.toFixed(1), darkFrac: +(pe.dark * pe.dark / (pe.tot * pe.tot)).toFixed(3),
        t: +st.t.toFixed(2), stage: stageOf(st.t), stageName: stageNames()[stageOf(st.t)], cloud: +g.c.toFixed(3), flat: +g.F.toFixed(3), armsAmp: +g.A.toFixed(3), barAmp: +g.B.toFixed(3),
        play: st.play, speed: st.speed, tilt: Math.round(st.tilt / RAD), calm: st.calm, drawMs: +perf.ms.toFixed(2), wave: { tau: dw.tau, play: dw.play, own: dw.own }, name: st.name, visible: Object.assign({}, vis), share: shareText() };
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
    js = JS.replace("__CONST__", json.dumps(CONST, ensure_ascii=False))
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
    <p class="gt-note" style="font-weight:400">{esc(NOTE)}</p>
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
    for s, _, _ in REL:
        assert os.path.exists(os.path.join(ROOT, "sims", s, "index.html")), "関連シミュが見つかりません: " + s
    out = os.path.join(ROOT, "sims", SLUG, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    io.open(out, "w", encoding="utf-8", newline="\n").write(build())
    print("wrote", out)
    print(f"  ダークマターの強さ V0²＝{V0SQ:.1f}（V0＝{math.sqrt(V0SQ):.1f}km/s）  太陽の1周＝{SUN_T:.3f}億年")
    print(f"  天の川ふう {classify(MW_P)}  太陽の位置: 見える物質だけ {MW_SUN[0]:.1f} ／ぜんぶ {MW_SUN[2]:.1f} km/s")
    print(f"  ふち（{ly(MW_M['rout']):,.0f}光年）: 見える物質だけ {MW_EDGE[0]:.1f} ／ぜんぶ {MW_EDGE[2]:.1f} km/s  ダークマターの割合 {MW_DARK_FRAC * 100:.1f}%")
    for sp in (0, 10, 20, 30, 34, 35, 70):
        print(f"  回転 {sp} → {classify(dict(MW_P, spin=sp))}", end="")
    print()
