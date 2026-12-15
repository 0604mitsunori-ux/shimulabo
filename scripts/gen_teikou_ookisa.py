# -*- coding: utf-8 -*-
"""抵抗の大きさシミュレーター（2026-12-15・リクエスト「抵抗の大きさ」）
   sims/teikou-ookisa/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_teikou_ookisa.py
   ① 金属線の拡大図（電子が原子にぶつかりながら進む・長さ/太さ/材質/温度 → R=ρL/A）
   ② オームの法則の実験（電源装置・電流計・電圧計・電圧−電流グラフ・抵抗器a/b・mAとAの換算）
   ③ 直列と並列の合成抵抗（回路図＋道のイメージ） ④ 身のまわり（豆電球・導体/半導体/不導体・感電）
   ⑤ 数値がランダムに変わる計算問題10問
   数値の出典はページ下の「参考にした資料」。このページで決めた値は「設定（めやす）」と書く。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "teikou-ookisa"
NAME = "抵抗の大きさシミュレーター"
CAT = "理科の授業向け"
TITLE = "抵抗の大きさシミュレーター｜電気抵抗は何で決まる？長さ・太さ・材質・温度とオームの法則・合成抵抗の計算問題（中2理科）｜シミュラボ"
DESC = ("電気抵抗の大きさが、金属線の長さ・太さ（断面積）・材質・温度でどう変わるかを、電子が原子にぶつかりながら進む拡大図で確かめる無料シミュレーター。"
        "電源装置と電流計・電圧計でオームの法則のグラフをかく実験、直列・並列の合成抵抗、豆電球のフィラメント、数値が毎回変わる計算問題10問つき。中2理科「電流と電圧・抵抗」のテスト対策に。")
OG_T = "抵抗の大きさシミュレーター｜電気抵抗は何で決まる？"
OG_D = "金属線を長くすると抵抗は大きく、太くすると小さくなる。電子が原子にぶつかるようすを拡大図で見て、オームの法則の実験と合成抵抗、計算問題10問までためせます。"
H1 = "抵抗の大きさシミュレーター<br>電気抵抗は何で決まる？"
LEAD = ("電気の流れにくさを「抵抗」といいます。金属線を長くする・太くする・材質を変える・あたためると、抵抗がどう変わるかを、線の中を進む電子のつぶで見てみましょう。"
        "電流計と電圧計を使うオームの法則の実験、直列と並列の合成抵抗、数値が毎回変わる計算問題もあります。")
NOTE = ("💌 このシミュレーターは、「抵抗の大きさ」というリクエストにこたえて作りました。"
        "金属の抵抗率は、大学の物理教材の表（20℃の値）を使っています。回路の実験と計算問題の数値は、教科書の練習問題と同じように、計算しやすく決めた値です。"
        "このページで決めた値には「設定（めやす）」と書いています（くわしくは下の解説と参考資料）。")

# ---------- 定数（JS と同じ値。本文の数字もここから計算して入れる） ----------
# 材質：key, 名前, 記号, 20℃の抵抗率 Ω·m, 温度係数 /℃, 原子の色, ひとこと
#   値は HyperPhysics（ジョージア州立大学）“Table of Resistivity”（20℃。出典は Giancoli “Physics” 4th ed. ほか）
MAT = [("ag", "銀", "Ag", 1.59e-8, 0.0038, "#e5e7eb", "金属の中でいちばん抵抗が小さい"),
       ("cu", "銅", "Cu", 1.68e-8, 0.00386, "#e0915a", "電線・導線に使われる"),
       ("al", "アルミニウム", "Al", 2.65e-8, 0.00429, "#cbd5e1", "軽いので、鉄塔の送電線に使われる"),
       ("w", "タングステン", "W", 5.6e-8, 0.0045, "#a8b0bd", "電球のフィラメントに使われる"),
       ("fe", "鉄", "Fe", 9.71e-8, 0.00651, "#8b95a5", "銅の約6倍、流れにくい"),
       ("nicr", "ニクロム", "Ni-Cr", 100e-8, 0.0004, "#b9a3e3", "電熱線に使われる合金")]
MAT_D = {m[0]: m for m in MAT}
L_MIN, L_MAX, A_MIN, A_MAX, T_MIN, T_MAX = 0.5, 5.0, 0.1, 2.0, 0, 200
# 豆電球（白熱電球）：DigiKey TechForum の実験。定格 5V・125mA の電球で、抵抗は冷たいとき約13Ω〜白熱時 約41Ω
BULB_V, BULB_RC, BULB_RH = 5.0, 13.0, 41.0
BULB_K = 0.4      # とちゅうの曲がり方は、このページの設定（めやす）
BULB_REF = 40.0   # くらべる抵抗器（同じ実験で使われた 40Ω）


def rho(k, t=20.0): return MAT_D[k][3] * (1 + MAT_D[k][4] * (t - 20))
def wire_r(k, L=1.0, A=1.0, t=20.0): return rho(k, t) * L / (A * 1e-6)
def bulb_r(v): return BULB_RC if v <= 0 else BULB_RC + (BULB_RH - BULB_RC) * (min(v, BULB_V * 1.2) / BULB_V) ** BULB_K
def par(rs): return 1 / sum(1 / r for r in rs)


SUP = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def sci(x):
    e = math.floor(math.log10(x)); return f"{x / 10 ** e:.2f}×10{str(e).translate(SUP)}"


def fr(r):
    return (f"{r:.0f}" if r >= 100 else f"{r:.1f}" if r >= 10 else f"{r:.2f}" if r >= 1 else f"{r:.3f}" if r >= 0.1 else f"{r:.4f}") + " Ω"


R_CU, R_NI, R_AG = wire_r("cu"), wire_r("nicr"), wire_r("ag")
NI_CU = R_NI / R_CU
W_HOT = rho("w", 200) / rho("w", 20)
NI_HOT = rho("nicr", 200) / rho("nicr", 20)
CU_HOT = rho("cu", 100) / rho("cu", 20)
B_HALF = bulb_r(2.5)


def mat_table():
    rows = "".join(f"<tr><td>{n}（{s}）</td><td>{sci(r)}</td><td>{fr(wire_r(k))}</td><td>{wire_r(k) / R_CU:.1f}倍</td><td>{a * 100:.2f}%</td><td>{note}</td></tr>"
                   for k, n, s, r, a, c, note in MAT)
    return ("<div class=\"tbl-scroll\"><table><thead><tr><th>材質</th><th>抵抗率（Ω·m・20℃）</th><th>長さ1m・断面積1mm²の線の抵抗</th><th>銅とくらべて</th><th>1℃上がると</th><th>ひとこと</th></tr></thead>"
            f"<tbody>{rows}</tbody></table></div>")


# 導体・半導体・不導体（HyperPhysics の表のはんい。Ω·m）
KIND = [("導体", "銀・銅・アルミニウム・鉄など", "1.59×10⁻⁸ 〜 9.71×10⁻⁸", -8, -7, "#0e7490"),
        ("導体", "ニクロム", "1.00×10⁻⁶", -6, -6, "#0e7490"),
        ("導体", "炭素（黒鉛）", "3×10⁻⁵ 〜 6×10⁻⁴", -4.5, -3.2, "#0e7490"),
        ("半導体", "ゲルマニウム", "1×10⁻³ 〜 0.5", -3, -0.3, "#b45309"),
        ("半導体", "ケイ素（シリコン）", "0.1 〜 60", -1, 1.8, "#b45309"),
        ("不導体", "ガラス", "1×10⁹ 〜 1×10¹³", 9, 13, "#9f1239"),
        ("不導体", "かたいゴム", "1×10¹³ 〜 1×10¹⁵", 13, 15, "#9f1239")]


def kind_rows():
    out = []
    for kd, n, v, lo, hi, c in KIND:
        a = (lo + 8) / 23 * 100; b = max(1.5, (hi - lo) / 23 * 100)
        out.append(f'<div class="tk-kr"><span class="n"><em style="color:{c}">{kd}</em> {n}</span><span class="t"><i style="left:{a:.1f}%;width:{b:.1f}%;background:{c}"></i></span><b>{v}</b></div>')
    return "".join(out)


# 感電：厚生労働省 職場のあんぜんサイト「感電」の表
SHOCK = [("0.5〜1 mA", "「ピリッと」感じる"), ("5 mA", "相応の痛みを感じる"), ("10〜20 mA", "筋肉が動かせなくなり、にぎった電線をはなせなくなる"),
         ("50 mA", "気絶や、心臓のリズムの異常が起きるおそれ"), ("100 mA", "心臓がけいれんして止まるおそれがあり、きわめて危険")]
SHOCK_ROWS = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in SHOCK)

FAQ = [
    ("電気抵抗の大きさは、何で決まりますか？",
     "金属線の抵抗は、①長さ、②太さ（断面積）、③材質、④温度の4つで決まります。長さに比例し、断面積に反比例します。式で書くと R＝ρ×L÷A で、ρ（ロー）は材質ごとに決まっている「抵抗率」です。"),
    ("電熱線を長くすると、抵抗はどうなりますか？",
     "長さに比例して大きくなります。長さを2倍にすると抵抗も2倍、3倍にすると3倍です。電子が原子にぶつかる回数が、長さの分だけ増えるからです。"),
    ("電熱線を太くすると、抵抗はどうなりますか？",
     "断面積に反比例して小さくなります。断面積を2倍にすると抵抗は半分（2分の1）です。電子が通れる道が広くなるからです。直径を2倍にすると断面積は4倍になるので、抵抗は4分の1になります。"),
    ("なぜ電線は銅で、電熱線はニクロムなのですか？",
     f"銅は抵抗がとても小さく、電気をむだなく運べるからです。ニクロムは、同じ長さ・同じ太さの銅の約{NI_CU:.0f}倍の抵抗があり、短い線でも電流を熱に変えやすいので、電熱線に使われます。"
     f"ニクロムは温度が上がっても抵抗がほとんど変わらない（20℃から200℃で約{(NI_HOT - 1) * 100:.0f}%増えるだけ）という特ちょうもあります。"),
    ("並列につなぐと、なぜ全体の抵抗が小さくなるのですか？",
     "電流の通り道が増えるからです。金属線を太くするのと同じで、道が広くなると電流が流れやすくなります。並列の合成抵抗は、いちばん小さい抵抗よりも必ず小さくなります。"),
    ("豆電球は、オームの法則にしたがわないのですか？",
     f"電圧と電流のグラフが直線になりません。フィラメント（タングステン）は、光るほど熱くなって抵抗が大きくなるからです。ある実験では、定格5V・125mAの電球の抵抗が、冷たいとき約{BULB_RC:.0f}Ω、光っているとき約{BULB_RH:.0f}Ωでした。"
     "温度が変わらなければ、金属線はオームの法則にしたがいます。"),
    ("mA（ミリアンペア）をA（アンペア）に直すには？",
     "1000でわります。1 A＝1000 mA なので、250 mA＝0.25 A、30 mA＝0.03 A です。オームの法則の計算は、電流をAに直してから行います。"),
    ("人の体にも抵抗はありますか？",
     "あります。ただし厚生労働省の資料では、人の体は電気が流れやすく、ひふが水やあせでぬれていると、さらに流れやすくなって危険だと説明されています。"
     "コンセントの電気は、乾電池とちがって命にかかわります。ぬれた手でプラグをさわったり、コンセントに物をさしこんだりしてはいけません。"),
]
REL = [("denki-kairo", "🔌", "オームの法則・直列回路・並列回路"), ("denryoku-netsuryou", "🔥", "電力・熱量・電力量（電熱線の発熱）"),
       ("seidenki-houden", "⚡", "静電気と放電・電流の正体"), ("denki-toorimichi", "🔦", "電気の通り道（電気を通す物・通さない物）"),
       ("kajitsu-denchi", "🍋", "果物電池シミュレーター"), ("denki-riyou", "💡", "電気の利用（発電・コンデンサー・LED）"),
       ("denryu-jikai", "🧲", "電磁誘導・モーターの仕組み"), ("rika-ichimon-ittou", "📝", "中学理科 一問一答")]

QUIZ = [
    ("問1　同じ材質・同じ太さの電熱線を、長さ2倍にしました。抵抗は何倍？",
     "<b>2倍</b>。抵抗は長さに比例します。"),
    ("問2　同じ材質・同じ長さの電熱線を、断面積2倍にしました。抵抗は何倍？",
     "<b>2分の1倍（半分）</b>。抵抗は断面積に反比例します。"),
    ("問3　ある抵抗器に3.0Vの電圧を加えたら、150mAの電流が流れました。抵抗は何Ω？",
     "<b>20Ω</b>。150mA＝0.15A に直してから、3.0÷0.15＝20。"),
    ("問4　10Ωと15Ωの抵抗を、直列につないだときと、並列につないだときの全体の抵抗は？",
     f"<b>直列は25Ω、並列は{par([10, 15]):g}Ω</b>。直列は 10＋15。並列は 1/R＝1/10＋1/15＝5/30 なので R＝6。"),
    ("問5　銅・鉄・ニクロムのうち、同じ長さ・同じ太さでいちばん抵抗が大きいのは？",
     f"<b>ニクロム</b>。銅の約{NI_CU:.0f}倍です。だから電熱線に使われます。"),
]

ARTICLE = f"""
<h2>このシミュレーターのしくみ</h2>
<ul>
<li><b>① 金属線</b>：抵抗を R＝ρ×L÷A の式で計算しています（ρ：抵抗率、L：長さ、A：断面積）。温度が変わったときの抵抗率は、ρ＝ρ₂₀×｛1＋α×（温度−20）｝で計算しています（ρ₂₀：20℃の抵抗率、α：温度係数）。</li>
<li><b>② オームの法則の実験</b>：電流＝電圧÷抵抗 で計算し、電流計と電圧計の針で表しています。</li>
<li><b>③ 合成抵抗</b>：直列は R＝R₁＋R₂、並列は 1/R＝1/R₁＋1/R₂ で計算しています。</li>
<li><b>④ 豆電球</b>：実験で測られた「冷たいときの抵抗」と「光っているときの抵抗」のあいだを、なめらかな曲線でつないでいます（曲線の形は設定）。</li>
</ul>
<p>①の拡大図の電子と原子の動きは、しくみをつかむための絵です。つぶの数や速さは本物とちがいますが、抵抗の数字は式のとおりに計算しています。</p>

<h2>抵抗とは：電子が原子にぶつかって進みにくくなること</h2>
<p>金属の中には、自由に動ける電子（<b>自由電子</b>）がたくさんあります。電圧を加えると、電子は−極がわから＋極がわへ動きます。これが電流の正体です（電流の向きは、電子の動く向きと逆に決められています）。</p>
<p>電子は、まっすぐには進めません。ならんでいる金属の原子にぶつかって、何度も向きを変えられます。この「進みにくさ」が<b>電気抵抗</b>（抵抗）です。単位は<b>Ω（オーム）</b>です。ぶつかったとき、電子のエネルギーは原子のゆれ（熱）に変わります。電熱線が熱くなるのは、このためです。</p>

<h2>抵抗の大きさを決める4つのこと</h2>
<h3>1. 長さ：長いほど大きい（比例）</h3>
<p>線が2倍長いと、電子が原子にぶつかる回数も2倍になります。だから抵抗は<b>長さに比例</b>します。長さ2倍で抵抗2倍、3倍で3倍です。</p>
<h3>2. 太さ（断面積）：太いほど小さい（反比例）</h3>
<p>線が太いと、同時に通れる電子が増えます。だから抵抗は<b>断面積に反比例</b>します。断面積2倍で抵抗は半分です。直径を2倍にすると断面積は4倍になるので、抵抗は4分の1になります。</p>
<h3>3. 材質：金属の種類でちがう</h3>
<p>同じ長さ・同じ太さでも、材質によって抵抗はちがいます。材質ごとの流れにくさを表す数字が<b>抵抗率</b>（ρ：ロー）です。長さ1m・断面積1m²のときの抵抗にあたります。</p>
{mat_table()}
<p>表の「長さ1m・断面積1mm²の線の抵抗」は、抵抗率からこのページで計算した値です。ニクロムは銅の約{NI_CU:.0f}倍、鉄は銅の約{wire_r("fe") / R_CU:.1f}倍の抵抗があります。</p>
<h3>4. 温度：金属は熱いほど大きい</h3>
<p>温度が上がると、原子がはげしくゆれて、電子がぶつかりやすくなります。だから金属の抵抗は、温度が上がると大きくなります。この式で計算すると、銅線は20℃から100℃で約{CU_HOT:.2f}倍、タングステンは20℃から200℃で約{W_HOT:.2f}倍になります。ニクロムは200℃でも約{NI_HOT:.2f}倍で、ほとんど変わりません。</p>
<p>4つをまとめた式が <b>R＝ρ×L÷A</b> です。たとえばニクロム線（長さ1m・断面積0.5mm²・20℃）は、{sci(rho("nicr"))} × 1 ÷（0.5×10⁻⁶）＝ {fr(wire_r("nicr", 1, 0.5))} になります。この式は高校の物理で習いますが、「長さに比例・太さに反比例」は中学のテストにもよく出ます。</p>

<h2>オームの法則：電圧と電流は比例する</h2>
<p>抵抗器や電熱線に加える電圧を2倍、3倍にすると、流れる電流も2倍、3倍になります。これを<b>オームの法則</b>といいます。</p>
<ul>
<li><b>電圧 V〔V〕＝ 抵抗 R〔Ω〕× 電流 I〔A〕</b></li>
<li>電流 I ＝ V ÷ R　／　抵抗 R ＝ V ÷ I</li>
</ul>
<p>②の実験で、電圧を1Vずつ上げて記録すると、点は原点を通る直線にならびます。グラフのかたむきが大きい（立っている）ほど、電流が流れやすい＝抵抗が小さい抵抗器です。抵抗の値は、直線の上の読みやすい点をえらんで「電圧÷電流」で求めます。</p>
<h3>mA と A の換算</h3>
<p><b>1 A ＝ 1000 mA</b> です。mAをAに直すときは1000でわり、AをmAに直すときは1000をかけます（例：250 mA＝0.25 A、0.03 A＝30 mA）。オームの法則の計算は、かならずAに直してから行います。</p>
<h3>電流計・電圧計のつなぎ方</h3>
<ul>
<li><b>電流計</b>は、はかりたい部分に<b>直列</b>につなぎます。<b>電圧計</b>は、はかりたい部分に<b>並列</b>につなぎます。</li>
<li>−端子は、はじめに<b>いちばん大きい値の端子</b>（電流計なら5A、電圧計なら300V）につなぎます。針のふれが小さければ、小さい値の端子につなぎかえます。小さい端子からつなぐと、針がふりきれて、こわれることがあるからです。</li>
</ul>

<h2>直列と並列の合成抵抗</h2>
<div class="tbl-scroll"><table><thead><tr><th></th><th>直列回路</th><th>並列回路</th></tr></thead><tbody>
<tr><td>全体の抵抗</td><td>R＝R₁＋R₂（どの抵抗よりも大きい）</td><td>1/R＝1/R₁＋1/R₂（どの抵抗よりも小さい）</td></tr>
<tr><td>電流</td><td>どこも同じ</td><td>枝分かれした電流の和が、全体の電流</td></tr>
<tr><td>電圧</td><td>各部分の電圧の和が、電源の電圧</td><td>どの抵抗にも、電源と同じ電圧</td></tr>
<tr><td>道にたとえると</td><td>細い道がつながって、長くなる</td><td>道がならんで、太くなる</td></tr>
</tbody></table></div>
<p>直列は「線を長くする」こと、並列は「線を太くする」ことと同じです。だから直列では全体の抵抗が大きくなり、並列では小さくなります。たとえば10Ωと15Ωなら、直列で25Ω、並列で{par([10, 15]):g}Ωです。回路の中の電流や電圧をもっとくわしく調べたいときは「<a href="../denki-kairo/">オームの法則・直列回路・並列回路のシミュレーター</a>」も使ってください。</p>

<h2>身のまわりの抵抗</h2>
<h3>電線は銅、電熱線はニクロム</h3>
<p>電線は、電気をむだなく運びたいので、抵抗の小さい銅で作ります。銀は銅よりも少しだけ抵抗が小さい（約{(1 - R_AG / R_CU) * 100:.0f}%）のですが、ねだんが高いので、電線にはふつう銅が使われます。鉄塔の送電線には、軽いアルミニウムがよく使われます。</p>
<p>ドライヤーやトースターの電熱線は、電気を熱に変えたいので、抵抗の大きいニクロムで作ります。電熱線が出す熱の量は「<a href="../denryoku-netsuryou/">電力・熱量・電力量のシミュレーター</a>」で調べられます。</p>
<h3>豆電球のグラフは直線にならない</h3>
<p>豆電球のフィラメントは、タングステンの細い線です。光っているときはとても熱くなるので、抵抗が大きくなります。アメリカの電子部品の会社（DigiKey）の実験では、定格5V・125mAの電球の抵抗が、冷たいとき約{BULB_RC:.0f}Ω、光っているとき約{BULB_RH:.0f}Ωでした。約{BULB_RH / BULB_RC:.1f}倍です。だから、電圧を2倍にしても電流は2倍にならず、グラフは上に行くほどねてくる曲線になります。</p>
<h3>導体・不導体・半導体</h3>
<p>金属のように電気をよく通すものを<b>導体</b>、ガラスやゴムのようにほとんど通さないものを<b>不導体</b>（絶縁体）といいます。そのあいだの性質をもつケイ素（シリコン）などを<b>半導体</b>といい、スマホやパソコンの部品に使われています。不導体にも抵抗率があり、ガラスは銅の約10の17乗倍〜10の21乗倍という、とてつもなく大きな値です。</p>
<h3>人の体と感電</h3>
<p>人の体にも電気は流れます。厚生労働省の資料では、体に流れる電流と体への影響は、次のように考えられています。</p>
<div class="tbl-scroll"><table><thead><tr><th>体に流れる電流</th><th>体への影響</th></tr></thead><tbody>{SHOCK_ROWS}</tbody></table></div>
<p>同じ資料に、ひふが水やあせでぬれていると抵抗がさらに小さくなり、危険が大きくなると書かれています。<b>コンセントの電気（100V）で実験をしてはいけません。</b>ぬれた手でプラグをさわらない、コンセントに物をさしこまない、切れた電線に近づかないことを守ってください。</p>

<h2>学校で習うこととのつながり</h2>
<ul>
<li><b>小学3年「電気の通り道」</b>：金属は電気を通し、紙・ガラス・プラスチックは通さない。→ このページの「導体・不導体」</li>
<li><b>小学4年「電流の働き」</b>：かん電池の数やつなぎ方で、電流の大きさが変わる。</li>
<li><b>小学6年「電気の利用」</b>：電気は、光・音・熱・運動に変えて使える。→ 電熱線は、抵抗で電気を熱に変える道具</li>
<li><b>中学2年「電流とその利用」</b>：電圧と電流の関係（オームの法則）、金属線には抵抗があること、物質の種類によって抵抗の値がちがうこと、2つの抵抗をつないだときの合成抵抗。→ このページの中心</li>
<li><b>高校「物理基礎」「物理」</b>：抵抗率（R＝ρL/A）、抵抗率の温度による変化、自由電子の動きから抵抗を考える。</li>
</ul>

<h2>確認クイズ</h2>
<div class="tk-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このページで単純にしていること</h2>
<ul>
<li>抵抗率は、20℃の表の値を使っています。温度による変化は、直線の式（1℃あたり同じ割合で増える）で計算した<b>めやす</b>です。温度が高くなるほど、本物とのずれが大きくなります。</li>
<li>①の拡大図は、しくみを伝えるための絵です。本物の金属では、原子も電子もけたちがいに多く、電子が全体として進む速さは、1秒に1mmより小さいほどゆっくりです。</li>
<li>②③の抵抗器の値（10Ω・20Ωなど）と電圧は、教科書の練習問題と同じように、計算しやすく決めた値です。導線・電流計・電圧計・電源の抵抗は考えていません。本物の実験では、測定の誤差で点が直線から少しずれます。</li>
<li>④の豆電球の曲線は、両はしの値（冷たいとき約{BULB_RC:.0f}Ω・5Vで約{BULB_RH:.0f}Ω）だけが実験の値で、とちゅうの形は設定（めやす）です。この曲線では、2.5Vのときの抵抗は約{B_HALF:.0f}Ωになります。</li>
<li>⑤の計算問題の数値は、練習用にこのページで作った値です。</li>
</ul>
"""

REFS = [
    "HyperPhysics（ジョージア州立大学 物理・天文学科）“Table of Resistivity” http://hyperphysics.phy-astr.gsu.edu/hbase/Tables/rstiv.html "
    "（20℃の抵抗率と温度係数：銀 1.59×10⁻⁸・0.0038、銅 1.68×10⁻⁸・0.00386、アルミニウム 2.65×10⁻⁸・0.00429、タングステン 5.6×10⁻⁸・0.0045、鉄 9.71×10⁻⁸・0.00651、ニクロム 100×10⁻⁸・0.0004〔Ω·m・1℃あたり〕。"
    "炭素（黒鉛）3〜60×10⁻⁵、ゲルマニウム 1〜500×10⁻³、ケイ素 0.1〜60、ガラス 1〜10000×10⁹、かたいゴム 1〜100×10¹³。表のもとは Giancoli “Physics” 第4版（1995）、CRC Handbook of Chemistry and Physics など）",
    "Wikipedia「電気抵抗率の比較」https://ja.wikipedia.org/wiki/電気抵抗率の比較 （上の値の確かめに使用。銅 1.69×10⁻⁸、アルミニウム 2.65×10⁻⁸、タングステン 5.29×10⁻⁸、鉄 1.00×10⁻⁷、ニクロム 1.09×10⁻⁶ Ω·m と、近い値がのっている。R＝ρL/S の式）",
    "厚生労働省 職場のあんぜんサイト 安全衛生キーワード「感電」https://anzeninfo.mhlw.go.jp/yougo/yougo74_1.html （体に流れる電流の大きさと影響の表、ひふが水やあせでぬれていると電気抵抗がさらに小さくなること）",
    "DigiKey TechForum「オームの法則の実践的入門：例と反例」https://forum.digikey.com/t/topic/62789 （定格5V・125mAの白熱電球の抵抗は、冷たいとき約13Ω・白熱しているとき約41Ω。40Ωの抵抗器は電圧と電流が直線の関係、電球は直線にならない）",
    "文部科学省「中学校学習指導要領（平成29年告示）解説 理科編」https://www.mext.go.jp/a_menu/shotou/new-cs/1387016.htm （第2学年「電流とその利用」：電流・電圧と抵抗。物質の種類によって抵抗の値が異なること、二つの抵抗をつなぐ場合の合成抵抗）",
    "文部科学省「小学校学習指導要領（平成29年告示）解説 理科編」https://www.mext.go.jp/a_menu/shotou/new-cs/1387014.htm （第3学年「電気の通り道」、第4学年「電流の働き」、第6学年「電気の利用」）／"
    "「高等学校学習指導要領（平成30年告示）解説 理科編」https://www.mext.go.jp/a_menu/shotou/new-cs/1407074.htm （物理基礎「物質と電気抵抗」）",
    "抵抗率の温度による変化の計算（直線の式）、①の拡大図のつぶの数・速さ・ぶつかりやすさ、②③の抵抗器と電源の値、④の豆電球の曲線のとちゅうの形、⑤の計算問題の数値は、このページで決めた設定（めやす）です。"
    "抵抗率は「理科年表」の値ではなく、上の表の値を使っています（本によって、数%ほどちがう値がのっています）。",
]

STAGE = r"""
<style>
.panel h2.tk-h{margin:28px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.tk-h:first-child{margin-top:0}
.tk-cv{position:relative;border-radius:14px;overflow:hidden;border:1px solid #cbd5e1;background:#f8fafc}
.tk-cv canvas{display:block;width:100%;touch-action:pan-y}
#tkWire{aspect-ratio:16/8;background:#0b1220}
#tkOhm{aspect-ratio:16/9}
#tkComb{aspect-ratio:16/9}
#tkBulb{aspect-ratio:16/7}
.tk-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.tk-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px;align-items:center}
.tk-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 12px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px;min-width:44px}
.tk-chips button.on{background:#ecfeff;border-color:#0e7490;color:#155e75}
.tk-chips button small{font-weight:700;font-size:10.5px;opacity:.75;margin-left:3px}
.tk-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;flex:0 0 100%}
.tk-sl{display:grid;grid-template-columns:minmax(0,9.5em) minmax(0,1fr) minmax(0,5.6em);gap:8px;align-items:center;margin-top:10px;font-size:13.5px;font-weight:800}
.tk-sl input[type=range]{width:100%;min-width:0;height:32px;accent-color:#0e7490}
.tk-sl b{text-align:right;color:#0e7490;font-variant-numeric:tabular-nums;font-size:15px}
.tk-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.tk-ctrl .btn{width:auto;padding:11px 16px;min-height:44px}
.tk-ctrl select,.tk-sel select{font:inherit;font-size:14px;font-weight:800;padding:8px 10px;border:1.5px solid var(--line);border-radius:10px;background:#fff;color:var(--ink);min-height:42px}
.tk-sel{display:flex;flex-wrap:wrap;gap:8px 14px;margin-top:10px;font-size:13.5px;font-weight:800;align-items:center}
.tk-sel label{display:inline-flex;align-items:center;gap:6px}
.tk-sum{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:12px}
.tk-sum.c4{grid-template-columns:repeat(4,minmax(0,1fr))}
.tk-sum div{background:#f1f5f9;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.tk-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.tk-sum b{display:block;font-size:18px;color:#0f172a;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.tk-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.tk-fx{font-size:13.5px;background:#fffbeb;border:1px solid #fde68a;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.8;overflow-wrap:anywhere;font-variant-numeric:tabular-nums}
.tk-fx b{color:#b45309}
.tk-note{font-size:13.5px;color:var(--ink);background:#f1f5f9;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7}
.tk-note.ok{background:#ecfdf5;color:#065f46}.tk-note.weak{background:#fffbeb;color:#92400e}.tk-note.no{background:#fff1f2;color:#9f1239}
.tk-src{font-size:12px;color:var(--ink-2);margin:6px 0 0;line-height:1.6}
.tk-bars{margin-top:12px;display:grid;gap:6px}
.tk-bars h3{margin:6px 0 0;font-size:13px;border:0;padding:0;color:var(--ink-2)}
.tk-bar{display:grid;grid-template-columns:minmax(0,10.5em) minmax(0,1fr) 5.4em;gap:8px;align-items:center;font-size:12.5px;font-weight:700}
.tk-bar .t{background:#eef2f7;border-radius:999px;height:16px;overflow:hidden;min-width:0}
.tk-bar .t i{display:block;height:100%;min-width:2px;border-radius:999px;background:#0e7490;transition:width .35s}
.tk-bars.w .tk-bar{grid-template-columns:minmax(0,10.5em) minmax(0,1fr) 8.6em}
.tk-bar.cur .t i{background:#ea580c}.tk-bar.cur .l{color:#c2410c}
.tk-bar b{text-align:right;font-variant-numeric:tabular-nums;font-size:12.5px;white-space:nowrap}
.tk-tw{overflow-x:auto;margin-top:8px}
.tk-tw table{width:100%;border-collapse:collapse;font-size:13px}
.tk-tw th,.tk-tw td{border-bottom:1px solid var(--line);padding:7px 6px;text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.tk-tw th:first-child,.tk-tw td:first-child{text-align:left}
.tk-drill{display:flex;flex-wrap:wrap;gap:8px;align-items:center;background:#f8fafc;border:1px solid var(--line);border-radius:12px;padding:10px 12px;margin-top:12px;font-size:14px;font-weight:800}
.tk-drill input,.tk-q input{font:inherit;font-size:16px;font-weight:800;width:6.2em;padding:8px 10px;border:1.5px solid var(--line);border-radius:10px;min-height:42px;background:#fff;color:var(--ink)}
.tk-drill button,.tk-q button{border:1.5px solid #0e7490;background:#ecfeff;color:#155e75;border-radius:999px;padding:8px 14px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;min-height:42px}
.tk-drill .res{flex:0 0 100%;font-weight:700;font-size:13px;margin:0}
.tk-key{background:linear-gradient(135deg,#fffbeb,#ecfdf5);border:1px solid #fde68a;border-radius:14px;padding:12px 14px;margin-top:12px;font-size:14px;line-height:1.8}
.tk-key b{color:#b45309}
.tk-cards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-top:10px}
.tk-card{background:#f8fafc;border:1px solid var(--line);border-radius:14px;padding:12px 14px;min-width:0;font-size:13.5px;line-height:1.8}
.tk-card h3{margin:0 0 6px;font-size:14.5px;line-height:1.6;border:0;padding:0}
.tk-card table{width:100%;border-collapse:collapse;font-size:12.5px;margin-top:6px}
.tk-card td{border-bottom:1px solid var(--line);padding:5px 4px;vertical-align:top}
.tk-card td:first-child{white-space:nowrap;font-weight:800;font-variant-numeric:tabular-nums}
.tk-kr{display:grid;grid-template-columns:minmax(0,1fr);gap:2px;margin-top:8px;font-size:12.5px}
.tk-kr .n em{font-style:normal;font-weight:900;margin-right:4px}
.tk-kr .t{position:relative;height:12px;background:#eef2f7;border-radius:999px;overflow:hidden}
.tk-kr .t i{position:absolute;top:0;bottom:0;border-radius:999px}
.tk-kr b{font-size:11.5px;color:var(--ink-2);font-variant-numeric:tabular-nums;font-weight:700}
.tk-qs{display:grid;gap:10px;margin-top:10px}
.tk-q{background:#f8fafc;border:1px solid var(--line);border-radius:14px;padding:12px 14px;min-width:0}
.tk-q.good{background:#ecfdf5;border-color:#6ee7b7}.tk-q.bad{background:#fff1f2;border-color:#fda4af}
.tk-q p{margin:0 0 8px;font-size:14px;line-height:1.75}
.tk-q .in{display:flex;flex-wrap:wrap;gap:8px;align-items:center;font-weight:800}
.tk-q .ans{margin:8px 0 0;font-size:13px}
.tk-q .ans b{color:#0e7490}
.tk-score{font-size:15px;font-weight:800;margin:12px 0 0}
.tk-end{background:linear-gradient(135deg,#ecfdf5,#eff6ff);border:1px solid #a7f3d0;border-radius:14px;padding:14px 16px;margin-top:14px;font-size:14px;line-height:1.8}
.tk-end b{color:#047857}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:560px}
.tk-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.tk-quiz summary{cursor:pointer;font-weight:700}
.tk-quiz p{margin:8px 0 2px}
@media (max-width:760px){.tk-sum.c4{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#tkWire{aspect-ratio:4/3}#tkOhm{aspect-ratio:3/4.4}#tkComb{aspect-ratio:3/3.9}#tkBulb{aspect-ratio:3/3.6}.tk-cards{grid-template-columns:1fr}.tk-sum b{font-size:15.5px}
.tk-sum{grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}.tk-ctrl .btn{padding:11px 13px}.tk-chips button{padding:8px 10px}
.tk-sl{grid-template-columns:minmax(0,7.2em) minmax(0,1fr) minmax(0,4.8em);font-size:12.5px}.tk-bar{grid-template-columns:minmax(0,7.4em) minmax(0,1fr) 4.7em;gap:6px;font-size:11.5px}.tk-bars.w .tk-bar{grid-template-columns:minmax(0,6.6em) minmax(0,1fr) 7.6em}.tk-bar b{font-size:11.5px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="tk-h">① 金属線の中をのぞく：長さ・太さ・材質・温度を変える</h2>
    <div class="tk-cv">
      <canvas id="tkWire" aria-label="金属線の拡大図。水色の電子のつぶが、ならんだ金属の原子にぶつかりながら左から右へ進みます。長さ・太さ・材質・温度を変えると、ぶつかり方と抵抗の大きさが変わります"></canvas>
    </div>
    <p class="tk-hint">水色のつぶが電子、丸いつぶが金属の原子です。電子が原子にぶつかると光ります。ぶつかる回数が多いほど、電気は流れにくくなります。</p>
    <div class="tk-chips" id="tkMat" role="group" aria-label="材質"><span class="tk-lab">🧵 線の材質</span></div>
    <div class="tk-sl"><label for="tkL">📏 長さ</label><input type="range" id="tkL" min="0.5" max="5" step="0.5" value="1"><b id="tkLv"></b></div>
    <div class="tk-sl"><label for="tkA">⭕ 太さ（断面積）</label><input type="range" id="tkA" min="0.1" max="2" step="0.1" value="0.5"><b id="tkAv"></b></div>
    <div class="tk-sl"><label for="tkT">🌡 温度</label><input type="range" id="tkT" min="0" max="200" step="10" value="20"><b id="tkTv"></b></div>
    <div class="tk-ctrl">
      <button class="btn btn-primary" id="tkL2" type="button">📏 長さを2倍にする</button>
      <button class="btn btn-primary" id="tkA2" type="button">⭕ 太さを2倍にする</button>
      <button class="btn btn-ghost" id="tkWReset" type="button">↩ はじめにもどす</button>
    </div>
    <div class="tk-sum">
      <div><span>この線の抵抗</span><b id="wR"></b><small id="wRs"></small></div>
      <div><span>抵抗率 ρ（いまの温度）</span><b id="wRho"></b><small id="wRhos"></small></div>
      <div><span>きじゅんの線の何倍？</span><b id="wRel"></b><small>きじゅん：同じ材質・1m・1mm²・20℃</small></div>
    </div>
    <p class="tk-fx" id="wFx"></p>
    <div class="tk-bars w" id="wBars1" aria-live="polite"></div>
    <div class="tk-bars" id="wBars2"></div>
    <p class="tk-src">抵抗率は、20℃の表の値（参考資料）です。温度による変化は、直線の式で計算しためやすです。拡大図のつぶの数や速さは、しくみを伝えるための絵です。</p>
    <div class="tk-key">💡 <b>抵抗は、長さに比例し、太さ（断面積）に反比例します。</b>長さ2倍で抵抗は2倍、断面積2倍で抵抗は半分。材質と温度でも変わります。まとめると <b>R＝ρ×L÷A</b> です。</div>

    <h2 class="tk-h">② オームの法則の実験：電圧を上げて、電流をはかる</h2>
    <div class="tk-cv">
      <canvas id="tkOhm" aria-label="オームの法則の実験。電源装置の電圧を上げると、電流計と電圧計の針が動き、電圧と電流のグラフに点が打たれます"></canvas>
    </div>
    <div class="tk-chips" id="tkSel" role="group" aria-label="はかる抵抗器"><span class="tk-lab">🔧 はかる抵抗器</span></div>
    <div class="tk-sel">
      <label>抵抗器a <select id="tkRa" aria-label="抵抗器aの抵抗"></select></label>
      <label>抵抗器b <select id="tkRb" aria-label="抵抗器bの抵抗"></select></label>
    </div>
    <div class="tk-sl"><label for="tkV">🔋 電源装置の電圧</label><input type="range" id="tkV" min="0" max="6" step="0.5" value="0"><b id="tkVv"></b></div>
    <div class="tk-chips" id="tkAT" role="group" aria-label="電流計の−端子"><span class="tk-lab">Ⓐ 電流計の−端子</span></div>
    <div class="tk-chips" id="tkVT" role="group" aria-label="電圧計の−端子"><span class="tk-lab">Ⓥ 電圧計の−端子</span></div>
    <div class="tk-ctrl">
      <button class="btn btn-primary" id="tkRec" type="button">📍 いまの値をグラフに記録</button>
      <button class="btn btn-ghost" id="tkAuto" type="button">▶ 0〜6Vを1Vずつ自動ではかる</button>
      <button class="btn btn-ghost" id="tkClr" type="button">記録を消す</button>
    </div>
    <div class="tk-sum c4">
      <div><span>電圧計</span><b id="oV"></b><small id="oVs"></small></div>
      <div><span>電流計</span><b id="oI"></b><small id="oIa"></small></div>
      <div><span>抵抗＝電圧÷電流</span><b id="oR"></b><small id="oRs"></small></div>
      <div><span>記録した点</span><b id="oN"></b><small>a と b の合計</small></div>
    </div>
    <p class="tk-note" id="oNote" aria-live="polite"></p>
    <div class="tk-tw"><table id="oTbl"><thead><tr><th>電圧</th><th>抵抗器a の電流</th><th>抵抗器b の電流</th></tr></thead><tbody></tbody></table></div>
    <div class="tk-drill" id="tkDrill">
      <span>✏️ 単位の練習：</span><span id="dQ"></span>
      <input id="dIn" type="text" inputmode="decimal" autocomplete="off" aria-label="答え"><span id="dU"></span>
      <button type="button" id="dChk">答えあわせ</button><button type="button" id="dNext">次の問題</button>
      <p class="res" id="dRes" aria-live="polite"></p>
    </div>
    <p class="tk-src">抵抗器の値と電圧は、教科書の練習問題と同じように、計算しやすく決めた値です。このページでは測定の誤差がないので、点はぴったり直線の上にならびます。</p>

    <h2 class="tk-h">③ 直列と並列：つなぐと全体の抵抗はどうなる？</h2>
    <div class="tk-cv">
      <canvas id="tkComb" aria-label="抵抗を直列または並列につないだ回路図と、道のイメージ。直列は道が長くなり、並列は道が太くなります"></canvas>
    </div>
    <div class="tk-chips" id="tkMode" role="group" aria-label="つなぎ方"><span class="tk-lab">🔀 つなぎ方と個数</span></div>
    <div class="tk-sel">
      <label>R1 <select id="tkR1" aria-label="R1"></select></label>
      <label>R2 <select id="tkR2" aria-label="R2"></select></label>
      <label id="tkR3w">R3 <select id="tkR3" aria-label="R3"></select></label>
      <label>電源 <select id="tkVs" aria-label="電源の電圧"></select></label>
    </div>
    <div class="tk-sum">
      <div><span>全体の抵抗（合成抵抗）</span><b id="cR"></b><small id="cRs"></small></div>
      <div><span>全体の電流</span><b id="cI"></b><small id="cIs"></small></div>
      <div><span>つなぎ方</span><b id="cM"></b><small id="cMs"></small></div>
    </div>
    <p class="tk-fx" id="cFx"></p>
    <div class="tk-tw"><table id="cTbl"><thead><tr><th></th><th>抵抗</th><th>電圧</th><th>電流</th></tr></thead><tbody></tbody></table></div>
    <div class="tk-bars" id="cBars"></div>
    <p class="tk-note" id="cNote" aria-live="polite"></p>

    <h2 class="tk-h">④ 身のまわりの抵抗</h2>
    <p class="tk-hint">豆電球（白熱電球）に加える電圧を変えてみましょう。抵抗器は直線、電球は曲線になります。</p>
    <div class="tk-cv">
      <canvas id="tkBulb" aria-label="豆電球と抵抗器の、電圧と電流のグラフ。抵抗器は直線、豆電球は上に行くほどねてくる曲線になります"></canvas>
    </div>
    <div class="tk-sl"><label for="tkVb">💡 電球に加える電圧</label><input type="range" id="tkVb" min="0" max="5" step="0.25" value="2.5"><b id="tkVbv"></b></div>
    <p class="tk-note" id="bNote" aria-live="polite"></p>
    <p class="tk-src">電球の抵抗は、定格5V・125mAの電球の実験の値（冷たいとき約13Ω・5Vで約41Ω）です。とちゅうの曲線の形は設定（めやす）です。</p>
    <div class="tk-cards">
      <div class="tk-card"><h3>🔌 電線は銅、電熱線はニクロム</h3><span id="kCu"></span></div>
      <div class="tk-card"><h3>🧱 導体・半導体・不導体</h3>電気の通しにくさ（抵抗率）は、物によって、けたちがいにちがいます。右に行くほど通しにくい物です（1目もり＝10倍）。__KIND__<p class="tk-src">はんいは参考資料の表の値。半導体は、まぜ物の量で大きく変わります。</p></div>
      <div class="tk-card"><h3>⚠️ 人の体と感電</h3>人の体にも電気は流れます。ひふがぬれていると、さらに流れやすくなります。<table><tbody>__SHOCK__</tbody></table><p class="tk-src">厚生労働省 職場のあんぜんサイト「感電」より。コンセントの電気で実験をしてはいけません。</p></div>
      <div class="tk-card"><h3>💡 電球のフィラメント</h3>フィラメントはタングステンの細い線です。光っているときは熱くなり、原子がはげしくゆれるので、抵抗が大きくなります。①で材質を「タングステン」にして、温度を上げてみましょう。<p style="margin:8px 0 0"><button type="button" class="btn btn-ghost" id="kW" style="width:auto;padding:9px 14px;min-height:42px">↑ ①でタングステンを見る</button></p></div>
    </div>

    <h2 class="tk-h">⑤ 問題にチャレンジ（10問・数値は毎回変わります）</h2>
    <p class="tk-hint">答えを数字で入れて「答えあわせ」をおしましょう。わり切れないときは、小数第2位まで入れてください。</p>
    <div class="tk-qs" id="tkQs"></div>
    <p class="tk-score" id="tkScore" aria-live="polite"></p>
    <div class="tk-ctrl">
      <button class="btn btn-primary" id="tkChkAll" type="button">✅ まとめて答えあわせ</button>
      <button class="btn btn-ghost" id="tkNew" type="button">🔄 新しい問題にする</button>
    </div>
    <p class="tk-src">問題の数値は、練習用にこのページで作った値です。</p>

    <div class="tk-end" id="tkEnd"></div>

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
  const MAT = __MAT__, BULB = __BULB__, MK = Object.keys(MAT);
  const FONT = '"Hiragino Kaku Gothic ProN","Hiragino Sans","Yu Gothic",Meiryo,"Noto Sans JP",system-ui,sans-serif';
  const RSET = [5, 10, 15, 20, 30, 40, 50, 60];
  const DEFW = { mat: 'nicr', L: 1, A: 0.5, T: 20 };
  const st = Object.assign({ sel: 'a', Ra: 20, Rb: 40, V: 0, aT: 5, vT: 15, mode: 'series', n: 2, R: [10, 20, 30], Vs: 6, Vb: 2.5 }, DEFW);
  const rec = { a: {}, b: {} };
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  let calm = !!(MQ && MQ.matches);
  if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { calm = e.matches; kick(); });

  // ---------- 計算 ----------
  const rho = (k, T) => MAT[k].r * (1 + MAT[k].a * (T - 20));
  const wireR = (k, L, A, T) => rho(k, T) * L / (A * 1e-6);
  const serR = a => a.reduce((s, x) => s + x, 0);
  const parR = a => 1 / a.reduce((s, x) => s + 1 / x, 0);
  const bulbR = V => V <= 0 ? BULB.rc : BULB.rc + (BULB.rh - BULB.rc) * Math.pow(Math.min(V, BULB.v * 1.2) / BULB.v, BULB.k);
  function comb(s) {
    const R = s.R.slice(0, s.n), Rt = s.mode === 'series' ? serR(R) : parR(R), It = s.Vs / Rt;
    const parts = R.map(r => s.mode === 'series' ? { R: r, V: r * It, I: It } : { R: r, V: s.Vs, I: s.Vs / r });
    return { Rt, It, parts };
  }

  // ---------- 表示のことば ----------
  const supc = n => String(n).replace(/[-0-9]/g, c => '⁻⁰¹²³⁴⁵⁶⁷⁸⁹'['-0123456789'.indexOf(c)]);
  const sci = x => { const e = Math.floor(Math.log10(x)); return (x / Math.pow(10, e)).toFixed(2) + '×10' + supc(e); };
  const fx = (v, d) => String(+(+v).toFixed(d));
  const fR = r => (r >= 100 ? r.toFixed(0) : r >= 10 ? r.toFixed(1) : r >= 1 ? r.toFixed(2) : r >= 0.1 ? r.toFixed(3) : r.toFixed(4)) + ' Ω';
  const fO = r => fx(r, 2) + ' Ω';
  const fA = a => fx(a, 3) + ' A';
  const fmA = a => fx(a * 1000, 1) + ' mA';

  // ---------- キャンバスの共通 ----------
  function fit(cv) {
    const b = cv.getBoundingClientRect(), w = Math.max(200, Math.round(b.width)), h = Math.max(120, Math.round(b.height)), d = Math.min(2, window.devicePixelRatio || 1);
    if (cv.width !== Math.round(w * d) || cv.height !== Math.round(h * d)) { cv.width = Math.round(w * d); cv.height = Math.round(h * d); }
    const g = cv.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); g.lineCap = 'round'; g.lineJoin = 'round'; return { g, w, h };
  }
  function rr(g, x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  function txt(g, s, x, y, size, col, al, wt) { g.font = (wt || 700) + ' ' + size + 'px ' + FONT; g.fillStyle = col; g.textAlign = al || 'left'; g.textBaseline = 'middle'; g.fillText(s, x, y); }
  function line(g, pts, col, lw) { g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.strokeStyle = col; g.lineWidth = lw; g.stroke(); }
  // 折れ線の上を流れるつぶ
  function flow(g, pts, t, speed, gap, r, col) {
    if (!(speed > 0)) return; let tot = 0; const seg = [];
    for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push(d); tot += d; }
    g.fillStyle = col;
    for (let s = ((t * speed) % gap + gap) % gap; s < tot; s += gap) {
      let q = s, i = 0; while (i < seg.length - 1 && q > seg[i]) { q -= seg[i]; i++; }
      const f = seg[i] ? q / seg[i] : 0, x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f;
      g.beginPath(); g.arc(x, y, r, 0, 6.2832); g.fill();
    }
  }
  const spd = I => I > 0 ? 16 + 78 * Math.sqrt(I) : 0;
  const anim = { t: 0, last: 0, nA: 0, nV: 0 };

  // ---------- ① 金属線の拡大図 ----------
  const cvW = $('tkWire');
  const wr = { key: '', atoms: [], el: [], fl: [], G: null, hits: 0, rate: 0, acc: 0, pass: 0 };
  function wireGeo(w, h) {
    const m = w < 520, pad = m ? 14 : 36, maxLen = w - 2 * pad, len = maxLen * (0.34 + 0.66 * (st.L - 0.5) / 4.5);
    const tMin = m ? 26 : 30, tMax = Math.min(h * 0.5, m ? 150 : 170), q = (Math.sqrt(st.A) - Math.sqrt(0.1)) / (Math.sqrt(2) - Math.sqrt(0.1));
    const th = tMin + (tMax - tMin) * q, cy = h * 0.5;
    return { x0: (w - len) / 2, x1: (w + len) / 2, y0: cy - th / 2, y1: cy + th / 2, len, th, cy, m, w, h };
  }
  function wireBuild(G) {
    const s = G.m ? 19 : 23, cols = Math.max(2, Math.floor(G.len / s)), rows = Math.max(1, Math.floor(G.th / s)), sx = G.len / cols, sy = G.th / rows;
    wr.atoms = [];
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) wr.atoms.push({ bx: G.x0 + sx * (c + 0.5) + (rows > 1 ? (r % 2 ? 0.22 : -0.22) * sx : 0), by: G.y0 + sy * (r + 0.5), p1: Math.random() * 6.28, p2: Math.random() * 6.28, x: 0, y: 0, hit: 0 });
    const n = clamp(Math.round(G.len * G.th / (G.m ? 520 : 640)), 6, 170);
    wr.el = []; for (let i = 0; i < n; i++) { const x = G.x0 + Math.random() * G.len, y = G.y0 + 3 + Math.random() * (G.th - 6); wr.el.push({ x, y, px: x, py: y, vx: 40 + Math.random() * 60, vy: (Math.random() - 0.5) * 50, cd: 0 }); }
    wr.fl = []; wr.G = G;
  }
  function wireStep(dt) {
    const G = wr.G; if (!G) return; const M = MAT[st.mat], pS = clamp(M.p * (1 + M.a * (st.T - 20)), 0.03, 0.98);
    const amp = 0.8 + 5.2 * st.T / 200, om = 8 + 16 * st.T / 200, ax = 430 / st.L, ar = G.m ? 4.6 : 5.6, rc2 = (ar + 3) * (ar + 3), t = anim.t;
    for (const a of wr.atoms) { a.x = a.bx + amp * Math.sin(t * om + a.p1); a.y = a.by + amp * Math.cos(t * om * 1.13 + a.p2); if (a.hit > 0) a.hit = Math.max(0, a.hit - dt * 4); }
    for (const e of wr.el) {
      e.px = e.x; e.py = e.y; e.vx = Math.min(430, e.vx + ax * dt); e.vy += (Math.random() - 0.5) * 160 * dt;
      e.x += e.vx * dt; e.y += e.vy * dt;
      if (e.y < G.y0 + 2) { e.y = G.y0 + 2; e.vy = Math.abs(e.vy); } if (e.y > G.y1 - 2) { e.y = G.y1 - 2; e.vy = -Math.abs(e.vy); }
      if (e.x > G.x1) { e.x = G.x0 + 1; e.y = G.y0 + 3 + Math.random() * (G.th - 6); e.px = e.x; e.py = e.y; wr.pass++; }
      if (e.x < G.x0) { e.x = G.x0; e.vx = Math.abs(e.vx); }
      e.cd -= dt;
      if (e.cd <= 0) for (const a of wr.atoms) {
        const dx = e.x - a.x, dy = e.y - a.y;
        if (dx * dx + dy * dy < rc2) {
          e.cd = 0.07;
          if (Math.random() < pS) { const sp = 40 + Math.random() * 70, an = Math.random() * 6.2832; e.vx = Math.cos(an) * sp * 0.8; e.vy = Math.sin(an) * sp; a.hit = 1; wr.acc++; if (wr.fl.length < 90) wr.fl.push({ x: (e.x + a.x) / 2, y: (e.y + a.y) / 2, t: 0 }); }
          break;
        }
      }
    }
    for (const f of wr.fl) f.t += dt; wr.fl = wr.fl.filter(f => f.t < 0.3);
    wr.hits += dt; if (wr.hits >= 0.5) { wr.rate = wr.rate * 0.5 + (wr.acc / wr.hits / Math.max(1, wr.el.length)) * 0.5; wr.acc = 0; wr.hits = 0; }
  }
  function drawWire() {
    const { g, w, h } = fit(cvW), G = wireGeo(w, h), key = [w, h, st.L, st.A].join('|');
    if (key !== wr.key) { wr.key = key; wireBuild(G); if (calm) for (let i = 0; i < 50; i++) { anim.t += 0.03; wireStep(0.03); } }
    const M = MAT[st.mat], m = G.m, fs = m ? 10.5 : 12.5, R = wireR(st.mat, st.L, st.A, st.T);
    const bg = g.createLinearGradient(0, 0, 0, h); bg.addColorStop(0, '#0b1220'); bg.addColorStop(1, '#111c33'); g.fillStyle = bg; g.fillRect(0, 0, w, h);
    // 線の本体
    const heat = clamp(st.T / 200 * 0.75 + wr.rate * 0.02, 0, 1);
    rr(g, G.x0 - 4, G.y0 - 4, G.len + 8, G.th + 8, 10); g.fillStyle = 'rgba(148,163,184,.16)'; g.fill();
    const wg = g.createLinearGradient(0, G.y0, 0, G.y1); wg.addColorStop(0, 'rgba(226,232,240,.20)'); wg.addColorStop(0.5, 'rgba(100,116,139,.10)'); wg.addColorStop(1, 'rgba(226,232,240,.16)');
    rr(g, G.x0, G.y0, G.len, G.th, 6); g.fillStyle = wg; g.fill();
    if (heat > 0.03) { rr(g, G.x0, G.y0, G.len, G.th, 6); g.fillStyle = `rgba(249,115,22,${(heat * 0.34).toFixed(3)})`; g.fill(); }
    g.strokeStyle = 'rgba(226,232,240,.55)'; g.lineWidth = 1.4; rr(g, G.x0, G.y0, G.len, G.th, 6); g.stroke();
    // 原子
    const ar = m ? 4.6 : 5.6;
    for (const a of wr.atoms) {
      const x = a.x || a.bx, y = a.y || a.by;
      if (a.hit > 0) { g.beginPath(); g.arc(x, y, ar + 5 * a.hit, 0, 6.2832); g.fillStyle = `rgba(253,224,71,${(0.45 * a.hit).toFixed(3)})`; g.fill(); }
      g.beginPath(); g.arc(x, y, ar, 0, 6.2832); g.fillStyle = M.c; g.globalAlpha = 0.9; g.fill(); g.globalAlpha = 1;
      g.beginPath(); g.arc(x - ar * 0.3, y - ar * 0.3, ar * 0.38, 0, 6.2832); g.fillStyle = 'rgba(255,255,255,.55)'; g.fill();
    }
    // 電子
    g.lineWidth = 2;
    for (const e of wr.el) {
      const dx = e.x - e.px, dy = e.y - e.py; if (dx > -40 && dx * dx + dy * dy < 900) { g.beginPath(); g.moveTo(e.x - dx * 2.2, e.y - dy * 2.2); g.lineTo(e.x, e.y); g.strokeStyle = 'rgba(125,211,252,.35)'; g.stroke(); }
      g.beginPath(); g.arc(e.x, e.y, 4.6, 0, 6.2832); g.fillStyle = 'rgba(56,189,248,.22)'; g.fill();
      g.beginPath(); g.arc(e.x, e.y, 2.3, 0, 6.2832); g.fillStyle = '#bae6fd'; g.fill();
    }
    // 火花
    for (const f of wr.fl) { const k = f.t / 0.3; g.beginPath(); g.arc(f.x, f.y, 3 + 11 * k, 0, 6.2832); g.strokeStyle = `rgba(254,240,138,${(0.9 * (1 - k)).toFixed(3)})`; g.lineWidth = 1.8; g.stroke(); g.beginPath(); g.arc(f.x, f.y, 2.2 * (1 - k), 0, 6.2832); g.fillStyle = `rgba(255,255,255,${(1 - k).toFixed(3)})`; g.fill(); }
    // 寸法
    const dy0 = G.y0 - (m ? 13 : 17); line(g, [[G.x0, dy0], [G.x1, dy0]], '#94a3b8', 1.2); line(g, [[G.x0, dy0 - 5], [G.x0, dy0 + 5]], '#94a3b8', 1.2); line(g, [[G.x1, dy0 - 5], [G.x1, dy0 + 5]], '#94a3b8', 1.2);
    const lt = '長さ ' + fx(st.L, 1) + ' m'; g.font = '800 ' + fs + 'px ' + FONT; const lw = g.measureText(lt).width + 12; g.fillStyle = '#0d1629'; g.fillRect((w - lw) / 2, dy0 - 8, lw, 16); txt(g, lt, w / 2, dy0, fs, '#e2e8f0', 'center', 800);
    txt(g, '断面積 ' + fx(st.A, 1) + ' mm²（直径 約' + fx(2 * Math.sqrt(st.A / Math.PI), 2) + ' mm）', w / 2, G.y1 + (m ? 14 : 18), fs, '#e2e8f0', 'center', 800);
    // 上の表示
    txt(g, M.n + 'の線', 10, m ? 14 : 18, m ? 12 : 14, '#fde68a', 'left', 900);
    txt(g, '抵抗 ' + fR(R), 10, m ? 31 : 38, m ? 14 : 17, '#ffffff', 'left', 900);
    txt(g, '温度 ' + st.T + '℃', w - 10, m ? 14 : 18, m ? 12 : 14, st.T >= 100 ? '#fdba74' : '#bae6fd', 'right', 900);
    txt(g, 'ぶつかりやすさ ' + '●'.repeat(clamp(Math.round(clamp(M.p * (1 + M.a * (st.T - 20)), 0, 1) * 5), 1, 5)), w - 10, m ? 31 : 38, m ? 10.5 : 12, '#fef08a', 'right', 800);
    // 下の表示
    const by = h - (m ? 13 : 16);
    txt(g, '−極がわ　● 電子は右へ →', 10, by, fs, '#7dd3fc', 'left', 800);
    txt(g, '← 電流の向き　＋極がわ', w - 10, by, fs, '#fdba74', 'right', 800);
  }

  // ---------- ② オームの法則の実験 ----------
  const cvO = $('tkOhm');
  const curR = () => st.sel === 'a' ? st.Ra : st.Rb;
  const COL = { a: '#dc2626', b: '#2563eb' };
  const aLab = t => t >= 1 ? t + 'A' : t * 1000 + 'mA', vLab = t => t + 'V';
  function niceMax(v) { for (const c of [50, 100, 150, 200, 300, 400, 500, 600, 800, 1000, 1200, 1500]) if (v <= c + 1e-9) return c; return 2000; }
  function meter(g, x, y, w, h, kind, frac, top, over, term) {
    rr(g, x, y, w, h, 10); g.fillStyle = '#ffffff'; g.fill(); g.strokeStyle = over ? '#e11d48' : '#94a3b8'; g.lineWidth = over ? 2.4 : 1.4; g.stroke();
    const small = w < 150, r = Math.min(w * 0.46, (h - 30) * 0.78), cx = x + w / 2, cy = y + 24 + r + Math.max(0, (h - 30 - r * 1.22) / 2), a0 = Math.PI * 1.17, a1 = Math.PI * 1.83;
    g.beginPath(); g.arc(cx, cy, r, a0, a1); g.strokeStyle = '#334155'; g.lineWidth = 1.6; g.stroke();
    for (let i = 0; i <= 10; i++) { const a = a0 + (a1 - a0) * i / 10, l = i % 5 === 0 ? 9 : 5; line(g, [[cx + Math.cos(a) * r, cy + Math.sin(a) * r], [cx + Math.cos(a) * (r - l), cy + Math.sin(a) * (r - l)]], '#334155', i % 5 === 0 ? 1.8 : 1); }
    const unit = kind === 'A' ? (top >= 1 ? 1 : 1000) : 1, mx = top * unit;
    [0, 0.5, 1].forEach(f => { const a = a0 + (a1 - a0) * f; txt(g, fx(mx * f, 1), cx + Math.cos(a) * (r - (small ? 17 : 20)), cy + Math.sin(a) * (r - (small ? 17 : 20)), small ? 9.5 : 11, '#334155', 'center', 700); });
    const na = a0 + (a1 - a0) * clamp(frac, -0.03, 1.07);
    line(g, [[cx, cy], [cx + Math.cos(na) * (r - 4), cy + Math.sin(na) * (r - 4)]], over ? '#e11d48' : '#b91c1c', 2.2);
    g.beginPath(); g.arc(cx, cy, 4.5, 0, 6.2832); g.fillStyle = '#1f2937'; g.fill();
    txt(g, kind, cx, cy - r * 0.42, small ? 17 : 21, kind === 'A' ? '#b91c1c' : '#1d4ed8', 'center', 900);
    txt(g, (kind === 'A' ? '電流計' : '電圧計') + '（' + term + '）', cx, y + (small ? 10 : 12), small ? 9.5 : 11, '#475569', 'center', 800);
    if (over) txt(g, 'ふりきれ！', x + w - 8, y + h - 10, small ? 10 : 11.5, '#e11d48', 'right', 900);
  }
  function drawLoop(g, x, y, w, h, I) {
    const X0 = x + Math.min(54, w * 0.16), X1 = x + w - Math.min(74, w * 0.22), Y0 = y + 14, Y1 = y + h - 8, cy = (Y0 + Y1) / 2, bh = Math.min(46, (Y1 - Y0) * 0.62);
    line(g, [[X0, Y0], [X1, Y0], [X1, Y1], [X0, Y1], [X0, Y0]], '#475569', 2);
    const pts = [[X0, cy], [X0, Y0], [X1, Y0], [X1, Y1], [X0, Y1], [X0, cy]];
    flow(g, pts, anim.t, spd(I), 20, 3, '#f59e0b');
    // 電源装置
    rr(g, X0 - 34, cy - bh / 2, 68, bh, 7); g.fillStyle = '#1e293b'; g.fill();
    txt(g, '電源装置', X0, cy - bh / 2 + 10, 9.5, '#cbd5e1', 'center', 800); txt(g, st.V.toFixed(1) + ' V', X0, cy + 6, 14, '#86efac', 'center', 900);
    txt(g, '＋', X0 + 10, cy - bh / 2 - 7, 11, '#b91c1c', 'center', 900); txt(g, '−', X0 + 10, cy + bh / 2 + 7, 11, '#1d4ed8', 'center', 900);
    // 電流計の記号
    const ax = (X0 + X1) / 2; g.beginPath(); g.arc(ax, Y0, 10, 0, 6.2832); g.fillStyle = '#fff'; g.fill(); g.strokeStyle = '#b91c1c'; g.lineWidth = 1.8; g.stroke(); txt(g, 'A', ax, Y0 + 0.5, 11, '#b91c1c', 'center', 900);
    txt(g, '電流の向き →', ax - 16, Y0 + 12, 9.5, '#b45309', 'right', 800);
    // 抵抗器と電圧計の記号
    const c = COL[st.sel], vx = X1 - Math.min(44, w * 0.14);
    line(g, [[X1, cy - bh / 2 - 3], [vx, cy - bh / 2 - 3], [vx, cy + bh / 2 + 3], [X1, cy + bh / 2 + 3]], '#64748b', 1.3);
    g.beginPath(); g.arc(vx, cy, 10, 0, 6.2832); g.fillStyle = '#fff'; g.fill(); g.strokeStyle = '#1d4ed8'; g.lineWidth = 1.8; g.stroke(); txt(g, 'V', vx, cy + 0.5, 11, '#1d4ed8', 'center', 900);
    rr(g, X1 - 11, cy - bh / 2, 22, bh, 5); g.fillStyle = '#fef3c7'; g.fill(); g.strokeStyle = c; g.lineWidth = 2; g.stroke();
    txt(g, st.sel, X1, cy, 13, c, 'center', 900);
    txt(g, '抵抗器' + st.sel, X1 + 16, cy, 10, c, 'left', 800);
  }
  function drawGraph(g, x, y, w, h) {
    rr(g, x, y, w, h, 10); g.fillStyle = '#fff'; g.fill(); g.strokeStyle = '#cbd5e1'; g.lineWidth = 1; g.stroke();
    const l = 42, b = 34, t = 26, r = 14, gx = x + l, gy = y + t, gw = w - l - r, gh = h - t - b, Imax = niceMax(6 / Math.min(st.Ra, st.Rb) * 1000);
    const X = v => gx + gw * v / 6, Y = ma => gy + gh * (1 - ma / Imax);
    for (let v = 0; v <= 6; v++) { line(g, [[X(v), gy], [X(v), gy + gh]], '#e2e8f0', 1); txt(g, String(v), X(v), gy + gh + 10, 10.5, '#475569', 'center', 700); }
    let stp = 10; for (const c of [10, 20, 25, 50, 100, 200, 250, 300, 500]) { stp = c; if (Imax / c <= 6 && Imax % c === 0) break; } for (let ma = 0; ma <= Imax + 1e-9; ma += stp) { line(g, [[gx, Y(ma)], [gx + gw, Y(ma)]], '#e2e8f0', 1); txt(g, fx(ma, 0), gx - 5, Y(ma), 10.5, '#475569', 'right', 700); }
    line(g, [[gx, gy], [gx, gy + gh], [gx + gw, gy + gh]], '#334155', 1.6);
    txt(g, '電圧〔V〕', gx + gw / 2, y + h - 9, 10.5, '#334155', 'center', 800); txt(g, '電流〔mA〕', x + 8, y + 12, 10.5, '#334155', 'left', 800);
    { const lb = '■ 抵抗器b（' + st.Rb + 'Ω）'; txt(g, lb, x + w - 8, y + 12, 10.5, COL.b, 'right', 800); const wb = g.measureText(lb).width; txt(g, '● 抵抗器a（' + st.Ra + 'Ω）', x + w - 16 - wb, y + 12, 10.5, COL.a, 'right', 800); }
    g.save(); g.beginPath(); g.rect(gx - 6, gy - 6, gw + 12, gh + 12); g.clip();
    ['a', 'b'].forEach(k => {
      const R = k === 'a' ? st.Ra : st.Rb, vs = Object.keys(rec[k]).map(Number).sort((p, q) => p - q);
      if (vs.length >= 2) { g.globalAlpha = 0.75; line(g, [[X(0), Y(0)], [X(6), Y(6 / R * 1000)]], COL[k], 1.8); g.globalAlpha = 1; }
      vs.forEach(v => { const px = X(v), py = Y(rec[k][v.toFixed(1)] * 1000); g.fillStyle = COL[k]; if (k === 'a') { g.beginPath(); g.arc(px, py, 4.2, 0, 6.2832); g.fill(); } else g.fillRect(px - 3.8, py - 3.8, 7.6, 7.6); });
    });
    if (st.V > 0) { const px = X(st.V), py = Y(st.V / curR() * 1000); g.setLineDash([4, 4]); line(g, [[px, gy + gh], [px, py], [gx, py]], '#94a3b8', 1.2); g.setLineDash([]); g.beginPath(); g.arc(px, py, 6.5, 0, 6.2832); g.strokeStyle = COL[st.sel]; g.lineWidth = 2.2; g.stroke(); }
    g.restore();
  }
  function drawOhm() {
    const { g, w, h } = fit(cvO), m = w < 600; g.fillStyle = '#eef2f7'; g.fillRect(0, 0, w, h);
    let mx, my, mw, mh, lx, ly, lw, lh, gx, gy, gw, gh;
    if (!m) { mx = 10; my = 10; mw = w * 0.45 - 14; mh = h * 0.42; lx = mx; ly = my + mh + 8; lw = mw; lh = h - ly - 10; gx = w * 0.45 + 4; gy = 10; gw = w - gx - 10; gh = h - 20; }
    else { mx = 8; my = 8; mw = w - 16; mh = h * 0.24; lx = 8; ly = my + mh + 6; lw = w - 16; lh = h * 0.2; gx = 8; gy = ly + lh + 8; gw = w - 16; gh = h - gy - 8; }
    const I = st.V / curR();
    meter(g, mx, my, mw / 2 - 4, mh, 'A', anim.nA, st.aT, I / st.aT > 1.0001, aLab(st.aT) + 'の端子');
    meter(g, mx + mw / 2 + 4, my, mw / 2 - 4, mh, 'V', anim.nV, st.vT, st.V / st.vT > 1.0001, vLab(st.vT) + 'の端子');
    rr(g, lx, ly, lw, lh, 10); g.fillStyle = '#f8fafc'; g.fill(); g.strokeStyle = '#cbd5e1'; g.lineWidth = 1; g.stroke();
    drawLoop(g, lx, ly, lw, lh, I);
    drawGraph(g, gx, gy, gw, gh);
  }

  // ---------- ③ 合成抵抗 ----------
  const cvC = $('tkComb'), RC = ['#f59e0b', '#0ea5e9', '#8b5cf6'];
  function rbox(g, cx, cy, bw, bh, i, R) { rr(g, cx - bw / 2, cy - bh / 2, bw, bh, 5); g.fillStyle = '#fff'; g.fill(); g.strokeStyle = RC[i]; g.lineWidth = 2.2; g.stroke(); txt(g, 'R' + (i + 1) + ' ' + R + 'Ω', cx, cy + 0.5, bw < 60 ? 10 : 11.5, '#0f172a', 'center', 900); }
  function drawComb() {
    const { g, w, h } = fit(cvC), m = w < 560, c = comb(st), n = st.n, t = anim.t; g.fillStyle = '#f8fafc'; g.fillRect(0, 0, w, h);
    const ch = h * (m ? 0.54 : 0.56), sx = m ? 30 : 56, xr = w - (m ? 18 : 40), yT = m ? 34 : 38, yB = ch - (m ? 12 : 14), ym = (yT + yB) / 2, fs = m ? 10 : 11.5;
    txt(g, '回路図（オレンジのつぶ＝電流。＋極から−極へ）', 10, 12, fs, '#475569', 'left', 800);
    const bat = () => { g.fillStyle = '#f8fafc'; g.fillRect(sx - 14, ym - 7, 28, 14); line(g, [[sx - 12, ym - 5], [sx + 12, ym - 5]], '#0f172a', 2); line(g, [[sx - 6, ym + 5], [sx + 6, ym + 5]], '#0f172a', 4.5); txt(g, '＋', sx - 20, ym - 7, 10, '#b91c1c', 'center', 900); txt(g, '電源', sx + 16, ym - 7, fs, '#0f172a', 'left', 800); txt(g, st.Vs + 'V', sx + 16, ym + 7, fs + 1, '#047857', 'left', 900); };
    if (st.mode === 'series') {
      const path = [[sx, ym], [sx, yT], [xr, yT], [xr, yB], [sx, yB], [sx, ym]];
      line(g, [[sx, yT], [xr, yT], [xr, yB], [sx, yB], [sx, yT]], '#475569', 2); flow(g, path, t, spd(c.It), 20, 3.2, '#f59e0b');
      const xa = sx + (m ? 34 : 60), span = xr - 10 - xa, bw = Math.min(m ? 62 : 84, span / n - 8);
      c.parts.forEach((p, i) => { const cx = xa + span * (i + 0.5) / n; rbox(g, cx, yT, bw, 26, i, p.R); txt(g, fx(p.V, 2) + 'V・' + fx(p.I, 3) + 'A', cx, yT + 26, fs, '#334155', 'center', 800); });
      txt(g, '電流はどこも ' + fA(c.It), (sx + xr) / 2, yB - 12, fs, '#b45309', 'center', 800);
    } else {
      const xA = sx + (m ? 58 : 120), xB = xr - (m ? 12 : 50), gap = Math.min(m ? 44 : 64, (yB - 22 - yT) / Math.max(1, n - 1)), ys = c.parts.map((p, i) => yT + gap * i), yl = ys[n - 1];
      line(g, [[sx, yB], [sx, yT], [xA, yT]], '#475569', 2); line(g, [[xA, yT], [xA, yl]], '#475569', 2); line(g, [[xB, yT], [xB, yB], [sx, yB]], '#475569', 2);
      c.parts.forEach((p, i) => { line(g, [[xA, ys[i]], [xB, ys[i]]], '#475569', 2); flow(g, [[sx, ym], [sx, yT], [xA, yT], [xA, ys[i]], [xB, ys[i]], [xB, yB], [sx, yB], [sx, ym]], t + i * 0.37, spd(p.I), 22, 3, '#f59e0b'); });
      const bw = m ? 62 : 84, cx = xA + (xB - xA) * (m ? 0.34 : 0.4);
      c.parts.forEach((p, i) => { rbox(g, cx, ys[i], bw, 24, i, p.R); txt(g, fx(p.V, 2) + 'V・' + fx(p.I, 3) + 'A', cx + bw / 2 + 6, ys[i] - 9, fs, '#334155', 'left', 800); });
      [[xA, yT], [xB, yT], [xA, yl], [xB, yl]].forEach(q => { g.beginPath(); g.arc(q[0], q[1], 3, 0, 6.2832); g.fillStyle = '#0f172a'; g.fill(); });
      txt(g, '全体 ' + fA(c.It), (sx + xA) / 2 + 4, yT - 10, fs, '#b45309', 'center', 800);
    }
    bat();
    // 道のイメージ
    const ry = ch + 4, rh = h - ry - 6; rr(g, 8, ry, w - 16, rh, 10); g.fillStyle = '#ecfdf5'; g.fill(); g.strokeStyle = '#a7f3d0'; g.lineWidth = 1; g.stroke();
    txt(g, st.mode === 'series' ? '道のイメージ：細い道がつながって、長くなる' : '道のイメージ：道がならんで、太くなる', 18, ry + 13, fs, '#065f46', 'left', 900);
    const ax0 = 24, ax1 = w - 24, av = ax1 - ax0, cyR = ry + 22 + (rh - 40) / 2;
    if (st.mode === 'series') {
      const unit = av / Math.max(60, c.Rt), lh2 = Math.min(26, rh - 62); let x = ax0 + (av - unit * c.Rt) / 2; const xs = x;
      c.parts.forEach((p, i) => { const len = unit * p.R; rr(g, x, cyR - lh2 / 2, len - 2, lh2, 6); g.fillStyle = RC[i]; g.globalAlpha = 0.35; g.fill(); g.globalAlpha = 1; g.strokeStyle = RC[i]; g.lineWidth = 1.6; g.stroke(); txt(g, 'R' + (i + 1), x + len / 2, cyR - lh2 / 2 - 9, fs, '#0f172a', 'center', 900); x += len; });
      flow(g, [[xs, cyR], [x, cyR]], t, spd(c.It), 18, 3, '#ea580c');
    } else {
      const ws = c.parts.map(p => clamp(260 / p.R, 5, 46)), tot = ws.reduce((s, v) => s + v, 0) + 4 * (n - 1), sc = Math.min(1, (rh - 50) / tot), len = av * (m ? 0.66 : 0.6), x = ax0 + (av - len) / 2; let y = cyR - tot * sc / 2;
      c.parts.forEach((p, i) => { const lw2 = ws[i] * sc; rr(g, x, y, len, lw2, Math.min(6, lw2 / 2)); g.fillStyle = RC[i]; g.globalAlpha = 0.35; g.fill(); g.globalAlpha = 1; g.strokeStyle = RC[i]; g.lineWidth = 1.4; g.stroke();
        const rows = Math.max(1, Math.round(lw2 / 7)); for (let k = 0; k < rows; k++) flow(g, [[x, y + lw2 * (k + 0.5) / rows], [x + len, y + lw2 * (k + 0.5) / rows]], t + k * 0.21 + i * 0.4, spd(p.I) * 0.9, 18, Math.min(3, Math.max(1.3, lw2 / 2.4)), '#ea580c');
        txt(g, 'R' + (i + 1), x - 6, y + lw2 / 2, fs, '#0f172a', 'right', 900); y += lw2 + 4 * sc; });
    }
    txt(g, (st.mode === 'series' ? '通りにくい → 全体 ' : '通りやすい → 全体 ') + fO(c.Rt), w - 18, ry + rh - 11, fs, '#065f46', 'right', 900);
  }

  // ---------- ④ 豆電球 ----------
  const cvB = $('tkBulb');
  function drawBulb() {
    const { g, w, h } = fit(cvB), m = w < 560; g.fillStyle = '#0f172a'; g.fillRect(0, 0, w, h);
    const V = st.Vb, Rb = bulbR(V), Ib = V > 0 ? V / Rb : 0, lum = Math.pow(clamp((V / BULB.v - 0.12) / 0.88, 0, 1), 1.4);
    let bx, by, br, gx, gy, gw, gh;
    if (!m) { bx = w * 0.17; by = h * 0.44; br = Math.min(w * 0.09, h * 0.26); gx = w * 0.34; gy = 10; gw = w - gx - 10; gh = h - 20; }
    else { br = Math.min(w * 0.12, h * 0.095); bx = w * 0.5; by = br * 1.35 + 6; gx = 8; gy = by + br * 1.42 + 48; gw = w - 16; gh = h - gy - 8; }
    if (lum > 0.01) { const gl = g.createRadialGradient(bx, by, br * 0.2, bx, by, br * 2.6); gl.addColorStop(0, `rgba(253,224,71,${(0.75 * lum).toFixed(3)})`); gl.addColorStop(1, 'rgba(253,224,71,0)'); g.fillStyle = gl; g.fillRect(bx - br * 3, by - br * 3, br * 6, br * 6); }
    g.beginPath(); g.arc(bx, by, br, 0, 6.2832); g.fillStyle = `rgba(254,249,195,${(0.10 + 0.5 * lum).toFixed(3)})`; g.fill(); g.strokeStyle = '#cbd5e1'; g.lineWidth = 1.6; g.stroke();
    g.fillStyle = '#94a3b8'; g.fillRect(bx - br * 0.42, by + br * 0.92, br * 0.84, br * 0.5); g.fillStyle = '#475569'; g.fillRect(bx - br * 0.3, by + br * 1.42, br * 0.6, br * 0.16);
    line(g, [[bx - br * 0.25, by + br * 0.92], [bx - br * 0.36, by + br * 0.1]], '#94a3b8', 1.4); line(g, [[bx + br * 0.25, by + br * 0.92], [bx + br * 0.36, by + br * 0.1]], '#94a3b8', 1.4);
    const fc = lum < 0.5 ? `rgb(${Math.round(120 + 258 * lum)},${Math.round(113 + 4 * lum)},${Math.round(128 - 200 * lum)})` : `rgb(255,${Math.round(115 + 260 * (lum - 0.5))},${Math.round(28 + 330 * (lum - 0.5))})`;
    const zz = []; for (let i = 0; i <= 8; i++) zz.push([bx - br * 0.36 + br * 0.72 * i / 8, by + br * 0.1 + (i % 2 ? -1 : 1) * br * 0.12 * (i === 0 || i === 8 ? 0 : 1)]);
    line(g, zz, fc, 2 + 1.5 * lum);
    const tx = m ? bx : bx, ty = by + br * 1.42 + (m ? 16 : 22);
    txt(g, '電球の抵抗 ' + fx(Rb, 1) + ' Ω', tx, ty, m ? 12 : 13.5, '#fde68a', 'center', 900);
    txt(g, V.toFixed(2) + ' V ÷ ' + fx(Ib, 3) + ' A', tx, ty + (m ? 15 : 18), m ? 10.5 : 11.5, '#cbd5e1', 'center', 700);
    // グラフ
    rr(g, gx, gy, gw, gh, 10); g.fillStyle = '#fff'; g.fill();
    const l = 42, b = 32, t = 26, r = 14, ox = gx + l, oy = gy + t, pw = gw - l - r, ph = gh - t - b, IM = 140, X = v => ox + pw * v / 5, Y = ma => oy + ph * (1 - ma / IM);
    for (let v = 0; v <= 5; v++) { line(g, [[X(v), oy], [X(v), oy + ph]], '#e2e8f0', 1); txt(g, String(v), X(v), oy + ph + 10, 10.5, '#475569', 'center', 700); }
    for (let ma = 0; ma <= IM; ma += 20) { line(g, [[ox, Y(ma)], [ox + pw, Y(ma)]], '#e2e8f0', 1); if (ma % 40 === 0) txt(g, String(ma), ox - 5, Y(ma), 10.5, '#475569', 'right', 700); }
    line(g, [[ox, oy], [ox, oy + ph], [ox + pw, oy + ph]], '#334155', 1.6);
    txt(g, '電圧〔V〕', ox + pw / 2, gy + gh - 9, 10.5, '#334155', 'center', 800); txt(g, '電流〔mA〕', gx + 8, gy + 12, 10.5, '#334155', 'left', 800);
    g.setLineDash([6, 4]); line(g, [[X(0), Y(0)], [X(5), Y(5 / BULB.ref * 1000)]], '#2563eb', 2); g.setLineDash([]);
    const cur = []; for (let v = 0; v <= 5.0001; v += 0.1) cur.push([X(v), Y(v > 0 ? v / bulbR(v) * 1000 : 0)]); line(g, cur, '#dc2626', 2.4);
    txt(g, '━ 豆電球（曲線）', gx + gw - 10, gy + 12, 10.5, '#dc2626', 'right', 800); txt(g, '┅ 抵抗器' + BULB.ref + 'Ω（直線）', gx + gw - 10, gy + 26, 10.5, '#2563eb', 'right', 800);
    if (V > 0) { const px = X(V); g.setLineDash([3, 4]); line(g, [[px, oy], [px, oy + ph]], '#94a3b8', 1); g.setLineDash([]);
      g.beginPath(); g.arc(px, Y(Ib * 1000), 5.5, 0, 6.2832); g.fillStyle = '#dc2626'; g.fill(); g.beginPath(); g.arc(px, Y(V / BULB.ref * 1000), 5, 0, 6.2832); g.fillStyle = '#2563eb'; g.fill(); }
  }

  // ---------- 画面の数字 ----------
  function chips(id, keys, lab, cur, fn) {
    const box = $(id); keys.forEach(k => { const b = document.createElement('button'); b.type = 'button'; b.dataset.k = k; b.innerHTML = lab(k); b.addEventListener('click', () => fn(k)); box.appendChild(b); });
    box._sync = v => box.querySelectorAll('button').forEach(b => { const on = b.dataset.k === String(v); b.classList.toggle('on', on); b.setAttribute('aria-pressed', on ? 'true' : 'false'); }); box._sync(cur);
  }
  function bars(id, title, rows) {
    const mx = Math.max.apply(null, rows.map(r => r[1]));
    $(id).innerHTML = `<h3>${title}</h3>` + rows.map(r => `<div class="tk-bar${r[2] ? ' cur' : ''}"><span class="l">${r[0]}</span><span class="t"><i style="width:${(r[1] / mx * 100).toFixed(2)}%"></i></span><b>${r[3] || fR(r[1])}</b></div>`).join('');
  }
  function updWire() {
    const M = MAT[st.mat], R = wireR(st.mat, st.L, st.A, st.T), R0 = wireR(st.mat, 1, 1, 20), rh = rho(st.mat, st.T);
    $('tkMat')._sync(st.mat); $('tkL').value = st.L; $('tkA').value = st.A; $('tkT').value = st.T;
    $('tkLv').textContent = fx(st.L, 1) + ' m'; $('tkAv').textContent = fx(st.A, 1) + ' mm²'; $('tkTv').textContent = st.T + ' ℃';
    $('wR').textContent = fR(R); $('wRs').textContent = R < 1 ? '＝ ' + fx(R * 1000, 1) + ' mΩ（ミリオーム）' : M.n + '・' + fx(st.L, 1) + 'm・' + fx(st.A, 1) + 'mm²';
    $('wRho').textContent = sci(rh) + ' Ω·m'; $('wRhos').textContent = '20℃では ' + sci(M.r) + '（' + M.note + '）';
    $('wRel').textContent = fx(R / R0, 2) + ' 倍';
    $('wFx').innerHTML = `R ＝ ρ × L ÷ A ＝ ${sci(rh)} × ${fx(st.L, 1)} ÷（${fx(st.A, 1)}×10⁻⁶）＝ <b>${fR(R)}</b>　<small>（1 mm² ＝ 10⁻⁶ m²）</small>`;
    bars('wBars1', '長さ・太さを2倍にすると？', [['いまの線', R, 1], ['長さを2倍（' + fx(st.L * 2, 1) + 'm）', R * 2, 0, fR(R * 2) + '（2倍）'], ['太さを2倍（' + fx(st.A * 2, 1) + 'mm²）', R / 2, 0, fR(R / 2) + '（半分）'], ['長さも太さも2倍', R, 0, fR(R) + '（同じ）']]);
    bars('wBars2', '材質をくらべる（同じ長さ・太さ・温度）', MK.map(k => [MAT[k].n, wireR(k, st.L, st.A, st.T), k === st.mat ? 1 : 0]));
    $('tkL2').disabled = st.L * 2 > 5; $('tkA2').disabled = st.A * 2 > 2;
    const cu = wireR('cu', st.L, st.A, 20), ni = wireR('nicr', st.L, st.A, 20);
    $('kCu').innerHTML = `いまの長さ・太さ（${fx(st.L, 1)}m・${fx(st.A, 1)}mm²・20℃）だと、銅は <b>${fR(cu)}</b>、ニクロムは <b>${fR(ni)}</b>。ニクロムは銅の約${Math.round(ni / cu)}倍、流れにくい材質です。電線は電気をむだなく運びたいので銅、電熱線は電気を熱に変えたいのでニクロムを使います。`;
  }
  function updOhm() {
    const R = curR(), I = st.V / R;
    $('tkSel')._sync(st.sel); $('tkAT')._sync(st.aT); $('tkVT')._sync(st.vT); $('tkV').value = st.V; $('tkRa').value = st.Ra; $('tkRb').value = st.Rb;
    $('tkVv').textContent = st.V.toFixed(1) + ' V';
    $('oV').textContent = st.V.toFixed(1) + ' V'; $('oVs').textContent = vLab(st.vT) + 'の端子';
    $('oI').textContent = fmA(I); $('oIa').textContent = '＝ ' + fx(I, 4) + ' A';
    $('oR').textContent = st.V > 0 ? fO(R) : '—'; $('oRs').textContent = st.V > 0 ? `${st.V.toFixed(1)} V ÷ ${fx(I, 4)} A` : '電圧を上げてみよう';
    const na = Object.keys(rec.a).length, nb = Object.keys(rec.b).length; $('oN').textContent = (na + nb) + ' 個';
    const nt = $('oNote'); let cls = '', s;
    if (I / st.aT > 1.0001) { cls = 'no'; s = `⚠ 電流計の針がふりきれました（${fmA(I)} は ${aLab(st.aT)} の端子ではかれません）。大きい値の端子につなぎかえましょう。本物の電流計は、こわれることがあります。`; }
    else if (st.V / st.vT > 1.0001) { cls = 'no'; s = `⚠ 電圧計の針がふりきれました。大きい値の端子につなぎかえましょう。`; }
    else if (st.V <= 0) s = '電源装置の電圧を上げると、針が動きます。1Vずつ上げて「グラフに記録」をおしましょう。−端子は、はじめにいちばん大きい値（電流計5A・電圧計300V）につなぐのがきまりです。';
    else if (st.aT > 0.05 && I <= 0.05 * 0.999 + 1e-12 && st.aT === 5) { cls = 'weak'; s = `電流計の針のふれが小さくて読みにくいです。${I <= 0.05 ? '50mA' : '500mA'} の端子につなぎかえると、こまかく読めます。`; }
    else if (st.aT === 5 && I <= 0.5) { cls = 'weak'; s = '電流計の針のふれが小さくて読みにくいです。500mA の端子につなぎかえると、こまかく読めます。'; }
    else if (st.vT === 300 || (st.vT === 15 && st.V <= 3)) { cls = 'weak'; s = `電圧計の針のふれが小さいので、${st.V <= 3 ? '3V' : '15V'} の端子につなぎかえると、こまかく読めます。`; }
    else if (na >= 2 && nb >= 2) { cls = 'ok'; const big = st.Ra > st.Rb ? 'a' : st.Ra < st.Rb ? 'b' : ''; s = `どちらも原点を通る直線になりました（電流は電圧に比例）。${big ? `かたむきが小さい（ねている）抵抗器${big} のほうが、電流が流れにくい＝抵抗が大きい抵抗器です。` : '2本は同じ抵抗なので、直線が重なります。'}`; }
    else { cls = 'ok'; s = `抵抗器${st.sel}：${st.V.toFixed(1)} V のとき ${fmA(I)} ＝ ${fx(I, 4)} A。抵抗 ＝ ${st.V.toFixed(1)} ÷ ${fx(I, 4)} ＝ ${fO(R)}。`; }
    nt.className = 'tk-note' + (cls ? ' ' + cls : ''); nt.textContent = s;
    const vs = Array.from(new Set(Object.keys(rec.a).concat(Object.keys(rec.b)))).map(Number).sort((p, q) => p - q);
    $('oTbl').querySelector('tbody').innerHTML = vs.length ? vs.map(v => { const k = v.toFixed(1), c = x => x == null ? '—' : fx(x * 1000, 1) + ' mA（' + fx(x, 4) + ' A）'; return `<tr><td>${k} V</td><td>${c(rec.a[k])}</td><td>${c(rec.b[k])}</td></tr>`; }).join('') : '<tr><td colspan="3" style="text-align:left;color:var(--ink-2)">まだ記録がありません。</td></tr>';
  }
  function updComb() {
    const c = comb(st), R = st.R.slice(0, st.n), ser = st.mode === 'series';
    $('tkMode')._sync(st.mode + st.n); $('tkR1').value = st.R[0]; $('tkR2').value = st.R[1]; $('tkR3').value = st.R[2]; $('tkVs').value = st.Vs; $('tkR3w').style.display = st.n === 3 ? '' : 'none';
    $('cR').textContent = fO(c.Rt); $('cRs').textContent = ser ? 'いちばん大きい ' + Math.max.apply(null, R) + 'Ω より大きい' : 'いちばん小さい ' + Math.min.apply(null, R) + 'Ω より小さい';
    $('cI').textContent = fA(c.It); $('cIs').textContent = `${st.Vs} V ÷ ${fx(c.Rt, 2)} Ω`;
    $('cM').textContent = (ser ? '直列' : '並列') + st.n + '個'; $('cMs').textContent = ser ? '道が長くなる' : '道が太くなる';
    $('cFx').innerHTML = ser ? `直列：R ＝ ${R.join(' ＋ ')} ＝ <b>${fO(c.Rt)}</b>` : `並列：1/R ＝ ${R.map(r => '1/' + r).join(' ＋ ')}　→　R ＝ <b>${fO(c.Rt)}</b>` + (st.n === 2 ? `　<small>（2個のときは 積÷和：${R[0]}×${R[1]} ÷（${R[0]}＋${R[1]}）でも求められます）</small>` : '');
    $('cTbl').querySelector('tbody').innerHTML = c.parts.map((p, i) => `<tr><td>R${i + 1}</td><td>${p.R} Ω</td><td>${fx(p.V, 2)} V</td><td>${fx(p.I, 3)} A</td></tr>`).join('') + `<tr><td><b>全体</b></td><td><b>${fO(c.Rt)}</b></td><td><b>${st.Vs} V</b></td><td><b>${fA(c.It)}</b></td></tr>`;
    bars('cBars', '抵抗の大きさをくらべる', c.parts.map((p, i) => ['R' + (i + 1), p.R, 0, p.R + ' Ω']).concat([['全体（' + (ser ? '直列' : '並列') + '）', c.Rt, 1, fO(c.Rt)]]));
    const nt = $('cNote'); nt.className = 'tk-note ' + (ser ? 'weak' : 'ok');
    nt.textContent = ser ? `直列：電流はどこも同じ ${fA(c.It)}。電圧は ${c.parts.map(p => fx(p.V, 2) + 'V').join(' ＋ ')} ＝ ${st.Vs}V と、抵抗の大きさに合わせて分かれます。線を長くしたのと同じなので、全体の抵抗は大きくなります。`
      : `並列：どの抵抗にも同じ ${st.Vs}V が加わります。電流は ${c.parts.map(p => fx(p.I, 3) + 'A').join(' ＋ ')} ＝ ${fA(c.It)}。通り道が増えて、線を太くしたのと同じなので、全体の抵抗は小さくなります。`;
  }
  function updBulb() {
    const V = st.Vb, Rb = bulbR(V), Ib = V > 0 ? V / Rb : 0; $('tkVb').value = V; $('tkVbv').textContent = V.toFixed(2) + ' V';
    $('bNote').textContent = V <= 0 ? `電圧0Vのとき、フィラメントは冷たく、抵抗は約${BULB.rc}Ωです。電圧を上げてみましょう。`
      : `${V.toFixed(2)}V のとき：電球は ${fmA(Ib)}（抵抗 ${fx(Rb, 1)}Ω）、抵抗器${BULB.ref}Ωは ${fmA(V / BULB.ref)}。電球は光るほどフィラメントが熱くなり、抵抗が大きくなります（冷たいとき約${BULB.rc}Ω → 5Vで約${BULB.rh}Ω）。だからグラフが直線になりません。`;
  }
  function updEnd() {
    const R = wireR(st.mat, st.L, st.A, st.T);
    $('tkEnd').innerHTML = `📝 <b>まとめ</b>　抵抗は「電流の流れにくさ」。金属線では <b>長さに比例・断面積に反比例</b>し、材質と温度でも変わります（R＝ρ×L÷A）。回路では <b>抵抗＝電圧÷電流</b>（オームの法則）。直列にすると全体の抵抗は大きく、並列にすると小さくなります。いまの①の線（${MAT[st.mat].n}・${fx(st.L, 1)}m・${fx(st.A, 1)}mm²・${st.T}℃）は <b>${fR(R)}</b> です。`;
  }
  function update() { updWire(); updOhm(); updComb(); updBulb(); updEnd(); kick(); }
  function set(o) {
    o = o || {};
    if (o.mat != null && MAT[o.mat]) st.mat = o.mat; if (o.material != null && MAT[o.material]) st.mat = o.material;
    if (o.L != null) st.L = clamp(Math.round(o.L * 2) / 2, 0.5, 5); if (o.A != null) st.A = clamp(Math.round(o.A * 10) / 10, 0.1, 2); if (o.T != null) st.T = clamp(Math.round(o.T / 10) * 10, 0, 200);
    if (o.sel === 'a' || o.sel === 'b') st.sel = o.sel;
    if (o.Ra != null && +o.Ra !== st.Ra) { st.Ra = +o.Ra; rec.a = {}; } if (o.Rb != null && +o.Rb !== st.Rb) { st.Rb = +o.Rb; rec.b = {}; }
    if (o.V != null) st.V = clamp(Math.round(o.V * 2) / 2, 0, 6); if (o.aT != null) st.aT = +o.aT; if (o.vT != null) st.vT = +o.vT;
    if (o.mode === 'series' || o.mode === 'parallel') st.mode = o.mode; if (o.n === 2 || o.n === 3) st.n = o.n;
    if (Array.isArray(o.R)) o.R.forEach((r, i) => { if (i < 3 && r > 0) st.R[i] = +r; }); if (o.Vs != null) st.Vs = +o.Vs; if (o.Vb != null) st.Vb = clamp(+o.Vb, 0, 5);
    update();
  }
  function record() { rec[st.sel][st.V.toFixed(1)] = st.V / curR(); updOhm(); kick(); }

  // ---------- アニメーション ----------
  const CVS = [[cvW, drawWire], [cvO, drawOhm], [cvC, drawComb], [cvB, drawBulb]], VIS = {}; let raf = 0;
  CVS.forEach(c => VIS[c[0].id] = true);
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => { es.forEach(e => VIS[e.target.id] = e.isIntersecting); kick(); }, { rootMargin: '80px' }); CVS.forEach(c => io.observe(c[0])); }
  const targets = () => [st.V / curR() / st.aT, st.V / st.vT];
  function advance(dt, all) {
    anim.t += dt; const tg = targets(); anim.nA += (tg[0] - anim.nA) * Math.min(1, dt * 7); anim.nV += (tg[1] - anim.nV) * Math.min(1, dt * 7);
    if (VIS.tkWire || all) wireStep(dt);
    CVS.forEach(c => { if (VIS[c[0].id] || all) c[1](); });
  }
  function frame(now) {
    raf = 0; const dt = Math.min(0.05, anim.last ? (now - anim.last) / 1000 : 0.016); anim.last = now; advance(dt, false);
    if (!document.hidden && CVS.some(c => VIS[c[0].id])) raf = requestAnimationFrame(frame);
  }
  function drawStatic() { const tg = targets(); anim.nA = tg[0]; anim.nV = tg[1]; CVS.forEach(c => c[1]()); }
  function kick() { if (calm) { if (raf) { cancelAnimationFrame(raf); raf = 0; } drawStatic(); return; } if (!raf) { anim.last = 0; raf = requestAnimationFrame(frame); } }
  document.addEventListener('visibilitychange', () => { if (!document.hidden) kick(); });
  window.addEventListener('resize', kick);
  if ('ResizeObserver' in window) { const ro = new ResizeObserver(kick); CVS.forEach(c => ro.observe(c[0])); }

  // ---------- 操作 ----------
  chips('tkMat', MK, k => `${MAT[k].n} <small>${MAT[k].s}</small>`, st.mat, k => set({ mat: k }));
  $('tkL').addEventListener('input', e => set({ L: +e.target.value })); $('tkA').addEventListener('input', e => set({ A: +e.target.value })); $('tkT').addEventListener('input', e => set({ T: +e.target.value }));
  $('tkL2').addEventListener('click', () => set({ L: st.L * 2 })); $('tkA2').addEventListener('click', () => set({ A: st.A * 2 })); $('tkWReset').addEventListener('click', () => set(Object.assign({}, DEFW)));
  chips('tkSel', ['a', 'b'], k => '抵抗器' + k, st.sel, k => set({ sel: k }));
  const opts = (id, arr, u) => { $(id).innerHTML = arr.map(v => `<option value="${v}">${v} ${u}</option>`).join(''); };
  opts('tkRa', [10, 15, 20, 30, 40, 50], 'Ω'); opts('tkRb', [10, 15, 20, 30, 40, 50], 'Ω'); ['tkR1', 'tkR2', 'tkR3'].forEach(id => opts(id, RSET, 'Ω')); opts('tkVs', [1.5, 3, 6, 9, 12], 'V');
  $('tkRa').addEventListener('change', e => set({ Ra: +e.target.value })); $('tkRb').addEventListener('change', e => set({ Rb: +e.target.value }));
  $('tkV').addEventListener('input', e => set({ V: +e.target.value }));
  chips('tkAT', [5, 0.5, 0.05], k => aLab(+k), st.aT, k => set({ aT: +k })); chips('tkVT', [300, 15, 3], k => vLab(+k), st.vT, k => set({ vT: +k }));
  $('tkRec').addEventListener('click', record);
  $('tkClr').addEventListener('click', () => { rec.a = {}; rec.b = {}; update(); });
  let autoTm = 0;
  function auto() {
    clearTimeout(autoTm); if (st.aT < 6 / curR()) st.aT = 6 / curR() <= 0.5 ? 0.5 : 5; if (st.vT < 6) st.vT = 15;
    if (calm) { for (let v = 0; v <= 6; v++) { st.V = v; rec[st.sel][v.toFixed(1)] = v / curR(); } update(); return; }
    let v = 0; const step = () => { st.V = v; rec[st.sel][v.toFixed(1)] = v / curR(); update(); v++; if (v <= 6) autoTm = setTimeout(step, 520); }; step();
  }
  $('tkAuto').addEventListener('click', auto);
  chips('tkMode', ['series2', 'series3', 'parallel2', 'parallel3'], k => (k.indexOf('series') === 0 ? '直列' : '並列') + k.slice(-1) + '個', st.mode + st.n, k => set({ mode: k.slice(0, -1), n: +k.slice(-1) }));
  ['tkR1', 'tkR2', 'tkR3'].forEach((id, i) => $(id).addEventListener('change', e => { st.R[i] = +e.target.value; update(); }));
  $('tkVs').addEventListener('change', e => set({ Vs: +e.target.value }));
  $('tkVb').addEventListener('input', e => set({ Vb: +e.target.value }));
  $('kW').addEventListener('click', () => { set({ mat: 'w', T: 200 }); cvW.scrollIntoView({ behavior: calm ? 'auto' : 'smooth', block: 'center' }); });

  // ---------- 問題 ----------
  const num = s => { s = String(s).replace(/[０-９．－]/g, c => '0123456789.-'['０１２３４５６７８９．－'.indexOf(c)]).replace(/[,\s]/g, ''); return s === '' ? NaN : Number(s); };
  const okAns = (x, ans) => isFinite(x) && Math.abs(x - ans) <= Math.max(0.005, Math.abs(ans) * 0.005) + 1e-9;
  function rng(seed) { let a = seed >>> 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const PAR = []; [5, 6, 10, 12, 15, 20, 30, 40, 60].forEach(a => [5, 6, 10, 12, 15, 20, 30, 40, 60].forEach(b => { if (a <= b && (a * b) % (a + b) === 0) PAR.push([a, b]); }));
  const r4 = v => +(+v).toFixed(4), isInt = v => Math.abs(v - Math.round(v)) < 1e-9;
  function gen(seed) {
    const r = rng(seed), pk = a => a[Math.floor(r() * a.length)], Q = [];
    { const R = pk([5, 10, 15, 20, 30, 40, 50]), I = pk([0.1, 0.2, 0.3, 0.4, 0.5]), V = r4(R * I);
      Q.push({ type: 'r_vi', p: { V, I }, text: `ある電熱線に ${V} V の電圧を加えると、${I} A の電流が流れました。この電熱線の抵抗は何Ω？`, ans: R, unit: 'Ω', exp: `抵抗＝電圧÷電流 ＝ ${V} ÷ ${I} ＝ ${R} Ω` }); }
    { let R, mA, V; do { R = pk([10, 20, 25, 40, 50, 100, 200]); mA = pk([20, 30, 40, 50, 60, 100, 150, 200, 300]); V = R * mA / 1000; } while (V > 12 || V < 0.5); V = r4(V);
      Q.push({ type: 'r_vma', p: { V, mA }, text: `ある抵抗器に ${V} V の電圧を加えると、${mA} mA の電流が流れました。この抵抗器の抵抗は何Ω？`, ans: R, unit: 'Ω', exp: `${mA} mA ＝ ${r4(mA / 1000)} A に直します。抵抗＝${V} ÷ ${r4(mA / 1000)} ＝ ${R} Ω` }); }
    { let V, R, mA; do { V = pk([1.5, 3, 4.5, 6, 9]); R = pk([10, 15, 20, 30, 50, 60, 100]); mA = V * 1000 / R; } while (!isInt(mA)); mA = Math.round(mA);
      Q.push({ type: 'i_ma', p: { V, R }, text: `${R} Ω の抵抗器に ${V} V の電圧を加えました。流れる電流は何mA？`, ans: mA, unit: 'mA', exp: `電流＝電圧÷抵抗 ＝ ${V} ÷ ${R} ＝ ${r4(V / R)} A ＝ ${mA} mA` }); }
    { const R = pk([10, 15, 20, 30, 40, 50]), mA = pk([50, 100, 150, 200, 300, 400]), V = r4(R * mA / 1000);
      Q.push({ type: 'v_ri', p: { R, mA }, text: `${R} Ω の電熱線に ${mA} mA の電流が流れています。電熱線に加わっている電圧は何V？`, ans: V, unit: 'V', exp: `${mA} mA ＝ ${r4(mA / 1000)} A。電圧＝抵抗×電流 ＝ ${R} × ${r4(mA / 1000)} ＝ ${V} V` }); }
    { const n = r() < 0.4 ? 3 : 2, Rs = []; for (let i = 0; i < n; i++) Rs.push(pk([5, 10, 15, 20, 30, 40])); const s = serR(Rs);
      Q.push({ type: 'series', p: { Rs }, text: `${Rs.map(x => x + ' Ω').join(' と ')} の抵抗を直列につなぎました。全体の抵抗（合成抵抗）は何Ω？`, ans: s, unit: 'Ω', exp: `直列は足し算：${Rs.join(' ＋ ')} ＝ ${s} Ω` }); }
    { const ab = pk(PAR), a = ab[0], b = ab[1], R = a * b / (a + b);
      Q.push({ type: 'parallel', p: { Rs: [a, b] }, text: `${a} Ω と ${b} Ω の抵抗を並列につなぎました。全体の抵抗（合成抵抗）は何Ω？`, ans: R, unit: 'Ω', exp: `1/R ＝ 1/${a} ＋ 1/${b} ＝ ${a + b}/${a * b}　→　R ＝ ${a * b} ÷ ${a + b} ＝ ${R} Ω（どちらの抵抗よりも小さい）` }); }
    { const R1 = pk([5, 10, 15, 20, 30]), R2 = pk([10, 20, 30, 40]), I = pk([0.1, 0.2, 0.3]), V = r4((R1 + R2) * I), V1 = r4(R1 * I);
      Q.push({ type: 'series_v', p: { R1, R2, V }, text: `${R1} Ω の抵抗器R1と ${R2} Ω の抵抗器R2を直列につなぎ、全体に ${V} V の電圧を加えました。R1に加わる電圧は何V？`, ans: V1, unit: 'V', exp: `全体の抵抗は ${R1} ＋ ${R2} ＝ ${R1 + R2} Ω。電流は ${V} ÷ ${R1 + R2} ＝ ${I} A。R1の電圧は ${R1} × ${I} ＝ ${V1} V` }); }
    { let a, b, V; do { const ab = pk(PAR); a = ab[0]; b = ab[1]; V = pk([3, 6, 12]); } while (!isInt(V * 100 / a) || !isInt(V * 100 / b)); const It = r4(V / a + V / b);
      Q.push({ type: 'parallel_i', p: { R1: a, R2: b, V }, text: `${a} Ω と ${b} Ω の抵抗を並列につなぎ、${V} V の電源につなぎました。回路全体を流れる電流は何A？`, ans: It, unit: 'A', exp: `どちらにも ${V} V が加わります。${V} ÷ ${a} ＝ ${r4(V / a)} A と ${V} ÷ ${b} ＝ ${r4(V / b)} A。合わせて ${It} A` }); }
    { const R1 = pk([2, 4, 6, 8, 10, 12]), L1 = pk([1, 2, 4]), k = pk([2, 3, 4, 0.5]), L2 = L1 * k, R2 = R1 * k;
      Q.push({ type: 'len', p: { R1, L1, L2 }, text: `長さ ${L1} m で抵抗が ${R1} Ω の電熱線があります。同じ材質・同じ太さで、長さ ${L2} m の電熱線の抵抗は何Ω？`, ans: R2, unit: 'Ω', exp: `抵抗は長さに比例します。長さが ${L2} ÷ ${L1} ＝ ${k} 倍なので、${R1} × ${k} ＝ ${R2} Ω` }); }
    { if (r() < 0.5) { const k = pk([2, 3, 4]), R1 = pk([12, 24, 36, 48]), R2 = R1 / k;
        Q.push({ type: 'area', p: { R1, kL: 1, kA: k }, text: `抵抗が ${R1} Ω の電熱線があります。同じ材質・同じ長さで、断面積が ${k} 倍の電熱線の抵抗は何Ω？`, ans: R2, unit: 'Ω', exp: `抵抗は断面積に反比例します。断面積が ${k} 倍なので、${R1} ÷ ${k} ＝ ${R2} Ω` }); }
      else { const a = pk([2, 3, 4]), b = pk([2, 3, 4].filter(x => x !== a)), R1 = pk([12, 24, 36]), R2 = r4(R1 * a / b);
        Q.push({ type: 'area', p: { R1, kL: a, kA: b }, text: `抵抗が ${R1} Ω の電熱線があります。同じ材質で、長さが ${a} 倍、断面積が ${b} 倍の電熱線の抵抗は何Ω？`, ans: R2, unit: 'Ω', exp: `長さ ${a} 倍で抵抗は ${a} 倍、断面積 ${b} 倍で抵抗は ${b} 分の1。${R1} × ${a} ÷ ${b} ＝ ${R2} Ω` }); } }
    return Q;
  }
  const qz = { seed: 0, Q: [], done: [] };
  function mark(i) {
    const q = qz.Q[i], el = $('tkQs').children[i], x = num(el.querySelector('input').value), a = el.querySelector('.ans');
    if (!isFinite(x)) { a.hidden = false; a.textContent = '数字を入れてください。'; return; }
    const ok = okAns(x, q.ans); qz.done[i] = ok ? 1 : -1; el.classList.toggle('good', ok); el.classList.toggle('bad', !ok); a.hidden = false;
    a.innerHTML = (ok ? '⭕ 正解！ ' : `❌ 正解は <b>${q.ans} ${q.unit}</b>。 `) + q.exp; score();
  }
  function score() { const d = qz.done.filter(v => v).length, ok = qz.done.filter(v => v === 1).length; $('tkScore').textContent = d ? `答えあわせした ${d}問のうち ${ok}問 正解${d === 10 ? (ok === 10 ? '。全問正解です！' : ok >= 7 ? '。あと少し！まちがえた問題の解説を読んで、新しい問題でもう一度。' : '。解説を読んで、新しい問題でもう一度ためしてみましょう。') : ''}` : ''; }
  function newQuiz(seed) {
    qz.seed = seed >>> 0; qz.Q = gen(qz.seed); qz.done = qz.Q.map(() => 0); const box = $('tkQs'); box.innerHTML = '';
    qz.Q.forEach((q, i) => { const el = document.createElement('div'); el.className = 'tk-q';
      el.innerHTML = `<p><b>問${i + 1}</b>　${q.text}</p><div class="in"><input type="text" inputmode="decimal" autocomplete="off" aria-label="問${i + 1}の答え"><span>${q.unit}</span><button type="button">答えあわせ</button></div><p class="ans" hidden></p>`;
      el.querySelector('button').addEventListener('click', () => mark(i)); el.querySelector('input').addEventListener('keydown', e => { if (e.key === 'Enter') mark(i); }); box.appendChild(el); });
    score();
  }
  $('tkChkAll').addEventListener('click', () => qz.Q.forEach((q, i) => { if ($('tkQs').children[i].querySelector('input').value.trim() !== '') mark(i); }));
  $('tkNew').addEventListener('click', () => { newQuiz((Math.random() * 4294967296) >>> 0); $('tkQs').scrollIntoView({ behavior: calm ? 'auto' : 'smooth', block: 'start' }); });
  // 単位の練習
  const dr = { q: null };
  function drill() { const toA = Math.random() < 0.5, mA = [5, 20, 30, 45, 60, 80, 120, 150, 250, 300, 360, 450, 500, 750, 1200, 2500][Math.floor(Math.random() * 16)]; dr.q = toA ? { from: mA + ' mA', ans: mA / 1000, unit: 'A', exp: `${mA} ÷ 1000 ＝ ${mA / 1000}` } : { from: mA / 1000 + ' A', ans: mA, unit: 'mA', exp: `${mA / 1000} × 1000 ＝ ${mA}` }; $('dQ').textContent = dr.q.from + ' ＝'; $('dU').textContent = dr.q.unit; $('dIn').value = ''; $('dRes').textContent = ''; }
  function drillChk() { const x = num($('dIn').value); if (!isFinite(x)) { $('dRes').textContent = '数字を入れてください。'; return; } const ok = Math.abs(x - dr.q.ans) < 1e-9 + Math.abs(dr.q.ans) * 1e-6; $('dRes').textContent = (ok ? '⭕ 正解！ ' : `❌ 正解は ${dr.q.ans} ${dr.q.unit}。 `) + dr.q.exp + '（1 A ＝ 1000 mA）'; return ok; }
  $('dChk').addEventListener('click', drillChk); $('dNext').addEventListener('click', drill); $('dIn').addEventListener('keydown', e => { if (e.key === 'Enter') drillChk(); });

  // ---------- シェア ----------
  function shareText() {
    const R = wireR(st.mat, st.L, st.A, st.T), ok = qz.done.filter(v => v === 1).length, d = qz.done.filter(v => v).length;
    return `【抵抗の大きさシミュレーター】${MAT[st.mat].n}の線（長さ${fx(st.L, 1)}m・断面積${fx(st.A, 1)}mm²・${st.T}℃）の抵抗は ${fR(R)}。長さ2倍で2倍、太さ2倍で半分になります。` + (d ? `計算問題は${d}問中${ok}問正解！` : '');
  }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  newQuiz((Date.now() ^ (Math.random() * 4294967296)) >>> 0); drill(); update();

  // ---------- テスト用 ----------
  window.__t = {
    wire(o) { o = Object.assign({ material: st.mat, L: st.L, A: st.A, T: st.T }, o || {}); const k = o.mat || o.material; return { R: wireR(k, o.L, o.A, o.T), rho: rho(k, o.T) }; },
    ohm(o) { const I = o.V / o.R; return { I, mA: I * 1000 }; },
    series(a) { return { R: serR(a) }; },
    parallel(a) { return { R: parR(a) }; },
    bulb(V) { const R = bulbR(V); return { R, I: V > 0 ? V / R : 0 }; },
    circuit(o) { const c = comb(Object.assign({}, st, o || {})); return { R: c.Rt, I: c.It, parts: c.parts }; },
    set(o) { set(o); return this.s; },
    record() { record(); return JSON.parse(JSON.stringify(rec)); },
    auto() { const c = calm; calm = true; auto(); calm = c; kick(); return JSON.parse(JSON.stringify(rec)); },
    quiz(seed) { return gen(seed >>> 0).map(q => ({ type: q.type, p: q.p, ans: q.ans, unit: q.unit, text: q.text, exp: q.exp })); },
    newQuiz(seed) { newQuiz(seed); return qz.Q.length; },
    answer(i, v) { $('tkQs').children[i].querySelector('input').value = v; mark(i); return qz.done[i]; },
    check(x, ans) { return okAns(num(x), ans); },
    tick(sec) { const n = Math.round((+sec || 1) * 30); for (let i = 0; i < n; i++) advance(1 / 30, true); return { t: anim.t, electrons: wr.el.length, atoms: wr.atoms.length, pass: wr.pass, sparks: wr.fl.length, rate: wr.rate }; },
    draw() { drawStatic(); return CVS.map(c => [c[0].id, c[0].width, c[0].height]); },
    get s() { return Object.assign({}, st, { R: st.R.slice(), calm, rec: JSON.parse(JSON.stringify(rec)), wireR: wireR(st.mat, st.L, st.A, st.T), note: $('oNote').textContent, cNote: $('cNote').textContent, share: shareText(), seed: qz.seed, done: qz.done.slice(), score: $('tkScore').textContent }); },
  };
})();
"""
# ぶつかりやすさ（拡大図の絵のための値。抵抗率の対数から決めた設定）
P_LO, P_HI = math.log10(MAT_D["ag"][3]), math.log10(MAT_D["nicr"][3])
MAT_JS = {k: {"n": n, "s": s, "r": r, "a": a, "c": c, "note": note, "p": round(0.12 + 0.8 * (math.log10(r) - P_LO) / (P_HI - P_LO), 3)} for k, n, s, r, a, c, note in MAT}
BULB_JS = {"v": BULB_V, "rc": BULB_RC, "rh": BULB_RH, "k": BULB_K, "ref": BULB_REF}
JS = JS.replace("__MAT__", json.dumps(MAT_JS, ensure_ascii=False)).replace("__BULB__", json.dumps(BULB_JS))
BODY = BODY.replace("__KIND__", kind_rows()).replace("__SHOCK__", SHOCK_ROWS)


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

<script>{JS}</script>
<script src="../../assets/share-counter.js?v=4"></script>
<script>ShareCounter.initSim({{ simId:'{SLUG}', badgeEl:document.getElementById('shareCount'), shareBtnIds:['shareBtn'] }});</script>
<script src="../../assets/lang-toggle.js?v=4"></script>
</body>
</html>
"""


if __name__ == "__main__":
    for s, e, t in REL:
        assert os.path.isfile(os.path.join(ROOT, "sims", s, "index.html")), s
    out = os.path.join(ROOT, "sims", SLUG, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    io.open(out, "w", encoding="utf-8", newline="\n").write(build())
    print("wrote", out)
    print("  1m・1mm²・20℃: " + " ".join(f"{m[1]}={fr(wire_r(m[0]))}" for m in MAT))
    print(f"  ニクロム1m・0.5mm² {fr(wire_r('nicr', 1, 0.5))}  ニクロム/銅 {NI_CU:.1f}倍  W 200℃ ×{W_HOT:.3f}  NiCr 200℃ ×{NI_HOT:.3f}  Cu 100℃ ×{CU_HOT:.3f}")
    print(f"  電球: 0V {bulb_r(0):.1f}Ω  2.5V {B_HALF:.1f}Ω  5V {bulb_r(5):.1f}Ω  並列10,15={par([10, 15]):g}")
    print("  ぶつかりやすさ: " + " ".join(f"{k}={v['p']}" for k, v in MAT_JS.items()))
