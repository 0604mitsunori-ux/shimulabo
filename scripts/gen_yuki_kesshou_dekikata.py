# -*- coding: utf-8 -*-
"""雪の結晶はどうやってできる？（2026-12-09・リクエスト「雪の結晶はどうやってできる？」）
   sims/yuki-kesshou-dekikata/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_yuki_kesshou_dekikata.py
   ① 雲の中の旅（ちり→水蒸気がつく→六角形の粒→枝がのびる→落ちる→地上。通った層の気温で形が変わる）
   ② 自分で作る（気温×水蒸気の2つのスライダー・中谷ダイヤグラム上の現在地・コレクション）
   ③ どうして六角形？（水の分子がハチの巣のようにならぶアニメ）
   ※ sims/snowflake/（ボタンでランダムな結晶が育つ）とは別物。こちらは「でき方」と「気温×水蒸気で形が決まるしくみ」が主役。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "yuki-kesshou-dekikata"
NAME = "雪の結晶はどうやってできる？"
CAT = "ふしぎ・現象"
TITLE = "雪の結晶はどうやってできる？｜気温と水蒸気で形が変わる・中谷ダイヤグラムのシミュレーター｜シミュラボ"
DESC = ("雪の結晶が雲の中でできるようすを、ちり→六角形の氷の粒→枝がのびる→地上へ、の順にアニメーションで追えるシミュレーター。"
        "気温（0〜−25℃）と水蒸気の量を変えると、角板・角柱・針・扇形・樹枝状などの形に育ち、中谷ダイヤグラムの上で今の場所がわかります。六角形になるわけも分子の絵で見られます。")
OG_T = "雪の結晶はどうやってできる？"
OG_D = "雲の中の小さなちりから、六角形の結晶が育つまで。気温と水蒸気の量を変えて、自分だけの雪の結晶を作ってみよう。"
H1 = "雪の結晶は<br>どうやってできる？"
LEAD = ("雪の結晶は、雲の中の小さなちりに水蒸気がくっついて生まれ、落ちながら育ちます。"
        "どんな形になるかは、通ってきた空の気温と水蒸気の量で決まります。雲の中の旅を追いかけて、自分でも結晶を作ってみましょう。")
NOTE = ("💌 このシミュレーターは、リクエスト「雪の結晶はどうやってできる？」から作りました。"
        "形が変わる気温の境目は、中谷宇吉郎博士の実験から生まれた図（中谷ダイヤグラム・小林ダイヤグラム）の数字を使っています（くわしくは下の解説と参考資料）。")

# ---------- 定数（JS と同じ値。本文の数字はここで計算して入れる） ----------
B1, B2, B3 = -4.0, -10.0, -22.0   # 板⇔柱が入れかわる気温 ℃（小林ダイヤグラム：0〜−4 角板／−4〜−10 角柱・針／−10〜−22 板・扇形・樹枝状／−22以下 角柱・さや）
D_HI, D_LO = -12.0, -15.0         # 樹枝状が発達する気温 ℃（−12〜−15℃付近の高湿度。小倉『一般気象学』）
T_MIN = -25.0                     # スライダーの下限 ℃
V_MAX = 0.30                      # 水蒸気スライダーの上限 g/m³（氷にとって余分な水蒸気）
RV = 461.5                        # 水蒸気の気体定数 J/(kg·K)
LAPSE = 6.5                       # 気温が下がる割合 ℃/km（国際標準大気）
T_G = -1.0                        # 「雲の中の旅」の地上の気温 ℃（場面の設定）
R_HI, R_LO = 1.15, 0.6            # 「雲の中の旅」の雲の水蒸気（水飽和の何倍か。場面の設定）
CLOUDS = [("−15℃くらいの雲", -16.0, -11.0), ("−7℃くらいの低い雲", -8.0, -4.5),
          ("−20℃くらいの雲", -21.0, -16.5), ("背の高い雲", -24.0, -11.0)]   # 名前, 雲のてっぺんの気温, 雲の底の気温（場面の設定）
NAMES = {"kakuban": "角板", "atsu": "厚角板", "gaiatsu": "骸晶厚角板", "ougi": "扇形", "jushi": "樹枝状",
         "kakuchu": "角柱", "gaichu": "骸晶角柱", "hari": "針", "saya": "さや"}


def e_ice(tc):
    """氷の飽和水蒸気圧 Pa（Murphy & Koop 2005 式7）"""
    T = tc + 273.15
    return math.exp(9.550426 - 5723.265 / T + 3.53068 * math.log(T) - 0.00728332 * T)


def e_wat(tc):
    """過冷却の水の飽和水蒸気圧 Pa（Murphy & Koop 2005 式10）"""
    T = tc + 273.15
    return math.exp(54.842763 - 6763.22 / T - 4.210 * math.log(T) + 0.000367 * T
                    + math.tanh(0.0415 * (T - 218.8)) * (53.878 - 1331.22 / T - 9.44523 * math.log(T) + 0.014025 * T))


def dw(tc):
    """水飽和のとき、氷にとって余分な水蒸気の量 g/m³"""
    return (e_wat(tc) - e_ice(tc)) / (RV * (tc + 273.15)) * 1000


def classify(tc, v):
    """気温 ℃ と余分な水蒸気 g/m³ → 形のキー（JS の classify と同じ）"""
    tc = round(max(T_MIN, min(0.0, tc)), 2)
    d = dw(tc)
    r = v / d if d > 1e-4 else (99 if v > 0 else 0)
    above = r >= 1
    if tc > B1: return "kakuban"
    if tc > B2: return "hari" if above else "gaichu" if r >= .5 else "kakuchu"
    if tc > B3:
        if above: return "jushi" if D_LO <= tc <= D_HI else "ougi"
        return "kakuban" if r >= 2 / 3 else "gaiatsu" if r >= 1 / 3 else "atsu"
    return "saya" if above else "gaichu" if r >= .5 else "kakuchu"


def alt(tc): return (T_G - tc) / LAPSE * 1000   # その気温になる高さ m（旅の場面）


V_HI, V_MID, V_LO = 0.25, 0.12, 0.05   # 対応表にのせる水蒸気の量 g/m³（多め・中くらい・少なめ）
DW_PEAK_T = max((t / 10 for t in range(-250, 0)), key=dw)
DW_PEAK = dw(DW_PEAK_T)


def cond_table():
    rows = ""
    for t in (-2, -5, -8, -11, -15, -18, -24):
        rows += (f"<tr><td><b>{t}℃</b></td><td>{dw(t):.2f}g/m³</td>"
                 + "".join(f"<td>{NAMES[classify(t, v)]}</td>" for v in (V_HI, V_MID, V_LO)) + "</tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>気温</th><th>水飽和の線<br>（雲つぶがある雲の水蒸気）</th>'
            f'<th>水蒸気 多め<br>（{V_HI}g/m³）</th><th>中くらい<br>（{V_MID}g/m³）</th><th>少なめ<br>（{V_LO}g/m³）</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def zone_table():
    rows = [("0〜−4℃", "―（このページでは角板）", "角板"), ("−4〜−10℃", "角柱 → 骸晶角柱", "針・さや"),
            ("−10〜−22℃", "厚角板 → 骸晶厚角板 → 角板", "扇形・樹枝状（樹枝状は−12〜−15℃あたり）"), ("−22℃より低い", "角柱 → 骸晶角柱", "さや")]
    return ('<div class="tbl-scroll"><table><thead><tr><th>気温</th><th>水蒸気が少ない（水飽和より下）<br>少ない順</th><th>水蒸気が多い（水飽和より上）</th></tr></thead><tbody>'
            + "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows) + "</tbody></table></div>")


def cloud_table():
    rows = ""
    for n, top, base in CLOUDS:
        rows += f"<tr><td><b>{n}</b></td><td>{top:g}℃（高さ 約{alt(top):,.0f}m）</td><td>{base:g}℃（高さ 約{alt(base):,.0f}m）</td></tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>雲の種類（場面）</th><th>雲のてっぺん</th><th>雲の底</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


FAQ = [
    ("雪の結晶は、どうやってできるのですか？",
     "雲の中の小さなちり（氷晶核）に水蒸気がくっついてこおり、六角形の小さな氷の粒（氷晶）ができます。"
     "そこへまわりの水蒸気が次つぎにくっついて、落ちながら大きく育ち、雪の結晶になります。水のつぶがこおるのではなく、気体の水蒸気が直接、氷になるのがポイントです。"),
    ("雪の結晶は、なぜ六角形なのですか？",
     "氷の中では、水の分子がとなりの4つの分子と決まった角度で手をつなぎ、上から見るとハチの巣のような六角形の輪がならびます。"
     "分子のならび方が六角形なので、その積み重ねでできる結晶も六角形になります。五角形や七角形の雪の結晶はありません。"),
    ("雪の結晶の形は、何で決まるのですか？",
     "気温と水蒸気の量で決まります。気温は「板になるか、柱になるか」を決め、水蒸気の量は「形がどれだけ複雑になるか」を決めます。"
     f"たとえば、0〜−4℃では板（角板）、−4〜−10℃では柱や針、−10〜−22℃ではまた板になり、−12〜−15℃あたりで水蒸気が多いと、枝がたくさんのびた樹枝状（じゅしじょう）になります。"),
    ("中谷ダイヤグラムとは何ですか？",
     "物理学者の中谷宇吉郎（なかや うきちろう）博士が、世界ではじめて人工の雪を作り、気温と水蒸気の量を変えるとどんな形の結晶ができるかを1枚の図にまとめたものです。"
     "のちに小林禎作（こばやし ていさく）博士が改良した図は、小林ダイヤグラムとよばれます。このページの図は、その境目の気温を使っています。"),
    ("よく絵で見る、枝がたくさんある雪の結晶は、どんなときにできますか？",
     "気温が−15℃前後で、水蒸気が多いときにできます（気象庁 福岡管区気象台）。六角形の角は、ほかの場所より水蒸気を受け取りやすいので、角がどんどんのびて枝になります。"),
    ("「雪は天から送られた手紙である」とは、どういう意味ですか？",
     "中谷宇吉郎博士の言葉です。雪の結晶の形は、通ってきた空の気温と水蒸気の量で決まるので、降ってきた結晶の形を見れば、上空のようすがわかります。"
     "だから雪の結晶は、空のようすを知らせてくれる手紙のようなものだ、という意味です。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "形が変わる気温の境目（−4℃・−10℃・−22℃、樹枝状は−12〜−15℃）と、水蒸気が多いほど複雑な形になるという順番は、参考資料の数字を使っています。"
     "「水飽和の線」は、氷と水の飽和水蒸気圧の式（Murphy & Koop 2005）で計算しています。"
     "ただし、水飽和より下で形が入れかわる水蒸気の量は、資料では順番しかわからないので、等しく分けためやすです。結晶の絵や育つ速さも、ふんいきを伝えるための表現です。"),
]
REL = [("snowflake", "❄️", "雪の結晶ジェネレーター（世界に一つの結晶を作る）"), ("kumo-dekikata", "☁️", "雲のでき方シミュレーター"),
       ("joutai-henka", "🧊", "状態変化のシミュレーター"), ("bunshi-katachi-3d", "⚛️", "分子の形 3Dビューア"),
       ("zensen-tenki", "🌦️", "寒冷前線・温暖前線のシミュレーター"), ("tenki-kion", "🌡️", "天気と1日の気温のシミュレーター")]

QUIZ = [
    ("問1　雪の結晶のいちばんはじめの「たね」になるものは？",
     "<b>雲の中の小さなちり（氷晶核）</b>。ちりに水蒸気がくっついてこおり、六角形の小さな氷の粒になります。"),
    ("問2　気温−15℃で水蒸気が多いと、どんな形になる？",
     f"<b>{NAMES[classify(-15, V_HI)]}</b>。6つの角から木の枝のような枝がのびます。同じ−15℃でも水蒸気が少ないと「{NAMES[classify(-15, V_LO)]}」になります。"),
    ("問3　気温−5℃で水蒸気が多いと、どんな形になる？",
     f"<b>{NAMES[classify(-5, V_HI)]}</b>。−4〜−10℃は、板ではなく柱の形に育つ気温です。水蒸気が少ないと「{NAMES[classify(-5, V_LO)]}」になります。"),
    ("問4　雪の結晶が六角形になるのは、なぜ？",
     "<b>氷の中で、水の分子がハチの巣のような六角形にならぶから</b>。分子のならび方が、そのまま結晶の形にあらわれます。"),
]

ARTICLE = f"""
<h2>このシミュレーターのしくみ</h2>
<ul>
<li><b>① 雲の中の旅</b>：雲のてっぺんで生まれた結晶が、地上に届くまでを追いかけます。高さによって気温が変わり、通った層の気温に合わせて、結晶の育ち方が変わります。</li>
<li><b>② 自分で作る</b>：気温（0〜{T_MIN:g}℃）と水蒸気の量（0〜{V_MAX}g/m³）の2つのスライダーで、結晶の形が変わります。下の図（中谷ダイヤグラム）の上に、今の場所が点で出ます。できた結晶はコレクションにならべられます。</li>
<li><b>③ コレクション</b>：②で育てた結晶を、12こまでならべておけます。</li>
<li><b>④ どうして六角形？</b>：水の分子がくっついて、ハチの巣のようにならぶようすを見られます。</li>
</ul>

<h2>雪の結晶ができるまで</h2>
<ol>
<li><b>ちり（氷晶核）</b>：雲の中には、目に見えないほど小さなちりがただよっています。</li>
<li><b>水蒸気がくっつく</b>：気温が0℃より低い雲の中で、ちりに水蒸気がくっついてこおります。水のつぶがこおるのではなく、気体の水蒸気が直接、氷になります。</li>
<li><b>六角形の氷の粒</b>：はじめは、六角形の柱のような小さな氷の粒（氷晶）です。</li>
<li><b>角から枝がのびる</b>：六角形の角は、ほかの場所より水蒸気を受け取りやすいので、先に育ちます。水蒸気が多いと、角がどんどんのびて枝になります。</li>
<li><b>落ちながら育つ</b>：重くなった結晶は、落ちながら、まわりの水蒸気を集めてさらに育ちます。通る層の気温によって、育つ形が変わります。</li>
<li><b>地上に届く</b>：とちゅうでとけなければ、雪として地上に届きます。</li>
</ol>

<h2>形は「気温」と「水蒸気の量」で決まる</h2>
<p>中谷宇吉郎博士は、世界ではじめて人工の雪を作り、雪の結晶の形を決めるのは<b>気温</b>と<b>水蒸気の量</b>であることを見つけました。気温は「板になるか、柱になるか」を決め、水蒸気の量は「形がどれだけ複雑になるか」を決めます。この関係をまとめた図が、中谷ダイヤグラム（改良した図は小林ダイヤグラム）です。</p>
{zone_table()}
<p>気温が下がるにつれて、<b>板→柱→板→柱</b>と入れかわるのが、雪の結晶のふしぎなところです。なぜ入れかわるのかは、今も研究が続いています。</p>
<p>「骸晶（がいしょう）」は、ふちや角が先に育って、まん中がくぼんだ形のことです。「さや」は、中が空いた細長い柱のことです。</p>

<h2>このページの形の早見表</h2>
<p>②のスライダーを次の数字に合わせると、同じ形になります。</p>
{cond_table()}
<p>「水飽和の線」は、0℃より低くてもこおっていない水のつぶ（雲つぶ）がある雲の中の、水蒸気の量です。氷にとっては水蒸気が余っているので、結晶はよく育ちます。この余りは、−{abs(DW_PEAK_T):g}℃あたりでいちばん大きくなります（約{DW_PEAK:.2f}g/m³）。</p>

<h2>どうして六角形になるの？</h2>
<p>水の分子は、酸素1つと水素2つでできています。氷の中では、1つの水の分子が、となりの4つの分子と決まった角度（約109.5°）で手をつなぎます。こうしてできるならび方を上から見ると、ハチの巣のような六角形の輪がならんでいます。</p>
<p>結晶は、このならび方をくり返して大きくなるので、六角形の板や六角形の柱になります。雪の結晶の枝が6本なのも、このためです。</p>

<h2>雲の中の旅の場面</h2>
<p>①では、4つの雲の場面を用意しました。地上の気温は{T_G:g}℃、高さが1km上がるごとに気温が{LAPSE}℃下がる（国際標準大気と同じ割合）として、高さを計算しています。</p>
{cloud_table()}
<p>「背の高い雲」では、はじめに柱の形で育ち、そのあと板が育つ気温の層を通るので、柱の両はしに板がついた「つづみ形」になります。通った層がちがうと、形もちがってくるのです。</p>

<h2>たしかめクイズ</h2>
<div class="yk-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>形の境目は、線でくっきり分けています。本当の境目はもっとなだらかで、資料によっても少しちがいます（たとえば、板から柱に変わる気温は−3〜−4℃、とても低い気温で柱にもどるのは−22℃とする資料と−30℃とする資料があります）。</li>
<li>水飽和より下の形（厚角板・骸晶厚角板・角板、角柱・骸晶角柱）は、資料では「水蒸気が少ない順」しかわからないので、水飽和までを等しく分けて区切っています（めやす）。</li>
<li>0〜−4℃は、水蒸気の量に関係なく「角板」としています。</li>
<li>結晶の絵、枝の本数、育つ速さは、ふんいきを伝えるための表現です。「水蒸気が多いほど速く育つ」という向きだけ、合わせています。</li>
<li>①の雲の高さ・気温・水蒸気の量（多い＝水飽和の{R_HI}倍、少ない＝{R_LO}倍）は、場面の設定です。雲の底より下では、結晶は育たないとしています。本当は、落ちるとちゅうで少しとけたり、雲つぶがくっついたり、結晶どうしがくっついたりします。</li>
<li>④の分子の絵は、氷を真上から見たようすを平らにかいたものです。本当は、分子は少しでこぼこにならんでいて、水素の向きも分子ごとにばらばらです。</li>
</ul>

<h2>まとめ：雪の結晶は、空からの手紙</h2>
<p>雪の結晶は、雲の中の小さなちりから生まれ、通ってきた空の気温と水蒸気の量によって形を変えながら育ちます。だから、降ってきた結晶の形を見ると、上空のようすがわかります。中谷宇吉郎博士は、これを「雪は天から送られた手紙である」という言葉で表しました。雪がふったら、黒い布や手ぶくろの上で、そっと形を見てみましょう。</p>
"""

REFS = [
    "ウィキペディア日本語版「雪」形状の節 https://ja.wikipedia.org/wiki/雪 （Kobayashi 1961 にもとづく説明：0〜−4℃ 角板／−4〜−10℃ 湿度の低い順に角柱・骸晶角柱・針やさや／−10〜−22℃ 厚角板・骸晶厚角板・角板・扇形／−22℃以下 角柱・骸晶角柱・さや。−12〜−15℃付近の高湿度で樹枝状＝小倉義光『一般気象学』第2版補訂版 pp.96–97）",
    "ウィキペディア日本語版「雪片」の表「温度と水蒸気飽和度の関数としての結晶形」 https://ja.wikipedia.org/wiki/雪片 （水飽和より下／上で形を分けた小林ダイヤグラムのまとめ。表の出典：対馬勝年「気象談話室 中谷ダイアグラムと拡散式人工雪作成法の問題」『天気』51巻、2004年10月 https://www.metsoc.jp/tenki/pdf/2004/2004_10_0753.pdf ）",
    "Kobayashi, T. (1961) “The growth of snow crystals at low supersaturations”, Philosophical Magazine 6: 1363–1370 （小林ダイヤグラムのもとの論文。このページでは上の2つの資料に書かれた内容を使いました）",
    "Kenneth G. Libbrecht（カリフォルニア工科大学）“The Snow Crystal Morphology Diagram” https://www.snowcrystals.com/morphology/morphology.html （−2℃近くでうすい板、−6℃近くで細長い柱、−15℃近くで大きなうすい板。湿度が高いほど複雑で枝分かれした形になり、速く育つ）",
    "Libbrecht, K. G. (2012) “Toward a Comprehensive Model of Snow Crystal Growth Dynamics: 1. Overarching Features and Physical Origins” arXiv:1211.5555 https://arxiv.org/abs/1211.5555 （−2℃近く 板、−5℃近く 柱と針、−7℃近く 中空の柱、−15℃近く うすい板、−30℃より下 柱。水飽和の線の説明）",
    "英語版ウィキペディア “Snowflake” の表 https://en.wikipedia.org/wiki/Snowflake （境目を −3.5℃・−10℃・−22℃ とする表。出典：Encyclopedia of Snow, Ice and Glaciers, Springer 2011, p.1253）",
    "気象庁 福岡管区気象台「はれるんマガジン」第45号（2023年12月15日） https://www.data.jma.go.jp/fukuoka/chosa/files/harerun0108.pdf （水蒸気が直接氷になる、六角形になるわけ、角が育ちやすい、樹枝状は−15℃前後で水蒸気が多いとき、中谷ダイヤグラム・小林ダイヤグラム、「雪は天からの手紙」）",
    "北海道大学 CoSTEP「いいね！Hokudai」雪の結晶（2023年2月22日） https://costep.open-ed.hokudai.ac.jp/like_hokudai/article/28401 （中谷宇吉郎博士の人工雪、気温で角板か角柱かが決まり、水蒸気の量が形の複雑さを決める）",
    "Honda Kids「ふしぎ」を見に行こう 雪 https://www.honda.co.jp/kids/explore/snow/ （雲の中で六角柱の氷の結晶ができる、−10〜−20℃くらいで板の形、小林ダイヤグラム）",
    "Murphy, D. M. & Koop, T. (2005) “Review of the vapour pressures of ice and supercooled water for atmospheric applications”, Quarterly Journal of the Royal Meteorological Society 131: 1539–1565 https://doi.org/10.1256/qj.04.94 （氷と過冷却の水の飽和水蒸気圧の式。水飽和の線の計算に使用）",
    "英語版ウィキペディア “Ice Ih” https://en.wikipedia.org/wiki/Ice_Ih （ふつうの氷の結晶のつくり：酸素1つにとなりが4つ、角度は約109.5°、六角形の輪がならぶ）",
    "ウィキペディア日本語版「国際標準大気」 https://ja.wikipedia.org/wiki/国際標準大気 （対流圏では1kmにつき6.5℃ 気温が下がる）",
    f"水蒸気スライダーの上限（{V_MAX}g/m³）、①の雲の気温・高さ・水蒸気の量、水飽和より下を等しく分けた区切りは、このページで決めためやす・設定です。",
]

STAGE = r"""
<style>
.panel h2.yk-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.yk-h:first-child{margin-top:0}
.yk-cv{display:block;width:100%;border-radius:14px;border:1px solid #1e3a5f;background:#0b1b3a;touch-action:pan-y}
#ykTrip{aspect-ratio:16/10}
#ykLab{aspect-ratio:16/10}
#ykDia{aspect-ratio:16/8;cursor:crosshair;margin-top:10px}
#ykMol{aspect-ratio:16/9}
.yk-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.yk-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.yk-ctrl .btn{width:auto;padding:11px 18px;min-height:44px}
.yk-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.yk-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px}
.yk-chips button.on{background:#e0f2fe;border-color:#0284c7;color:#075985}
.yk-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;align-self:center}
.yk-slider{margin-top:10px}
.yk-slider label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:14px;margin-bottom:4px}
.yk-slider label b{font-size:20px;color:#0369a1;font-variant-numeric:tabular-nums;text-align:right}
.yk-slider input[type=range]{width:100%;height:34px;accent-color:#0284c7}
.yk-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:12px}
.yk-sum div{background:#e0f2fe;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.yk-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.yk-sum b{display:block;font-size:16px;color:#075985;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.yk-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.yk-note{font-size:13.5px;color:var(--ink);background:#e0f2fe;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700}
.yk-steps{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:5px;margin-top:10px}
.yk-steps span{font-size:11.5px;font-weight:800;text-align:center;padding:7px 3px;border-radius:10px;background:#f1f5f9;color:#64748b;line-height:1.35;min-width:0;overflow-wrap:anywhere}
.yk-steps span.on{background:#0284c7;color:#fff}
.yk-steps span.done{background:#bae6fd;color:#075985}
.yk-col{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:8px;margin-top:10px}
.yk-col figure{margin:0;background:#0b1b3a;border-radius:12px;padding:6px 4px 7px;text-align:center;min-width:0}
.yk-col canvas{display:block;width:100%;aspect-ratio:1/1}
.yk-col figcaption{font-size:11px;color:#e0f2fe;font-weight:700;line-height:1.4;overflow-wrap:anywhere}
.yk-col figcaption small{display:block;font-weight:400;color:#93c5fd;font-size:10.5px}
.yk-empty{grid-column:1/-1;font-size:13px;color:var(--ink-2);background:#f8fafc;border:1px dashed var(--line);border-radius:12px;padding:14px;text-align:center}
.yk-cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:10px}
.yk-cards div{background:#f8fafc;border:1px solid var(--line);border-radius:12px;padding:10px 12px;font-size:13px;line-height:1.65;min-width:0}
.yk-cards b{display:block;color:#075985;font-size:14px}
.yk-end{background:linear-gradient(135deg,#e0f2fe,#ecfeff);border:1px solid #bae6fd;border-radius:14px;padding:14px 16px;margin-top:12px;font-size:14px;line-height:1.8}
.yk-end b{color:#0369a1}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:560px}
.yk-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.yk-quiz summary{cursor:pointer;font-weight:700}
.yk-quiz p{margin:8px 0 2px}
@media (max-width:760px){.yk-sum{grid-template-columns:repeat(2,minmax(0,1fr))}.yk-col{grid-template-columns:repeat(4,minmax(0,1fr))}}
@media (max-width:640px){#ykTrip{aspect-ratio:4/5}#ykLab{aspect-ratio:1/1}#ykDia{aspect-ratio:1/1}#ykMol{aspect-ratio:1/1}.yk-cards{grid-template-columns:1fr}.yk-steps{grid-template-columns:repeat(3,minmax(0,1fr))}.yk-col{grid-template-columns:repeat(3,minmax(0,1fr))}.yk-sum b{font-size:15px}.yk-ctrl .btn{padding:11px 14px}.yk-slider label b{font-size:17px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="yk-h">① 雲の中の旅を追いかける</h2>
    <canvas class="yk-cv" id="ykTrip" aria-label="雲の中で雪の結晶が生まれ、気温のちがう層を通って育ちながら地上に落ちるようす"></canvas>
    <div class="yk-steps" id="ykSteps"></div>
    <p class="yk-note" id="ykTripNote"></p>
    <div class="yk-slider">
      <label for="ykP"><span>⬇ 旅の進みぐあい</span><b id="ykPV"></b></label>
      <input type="range" id="ykP" min="0" max="1000" step="1" value="0" aria-label="旅の進みぐあい">
    </div>
    <div class="yk-chips" id="ykCloud"></div>
    <div class="yk-chips" id="ykTV"><span class="yk-lab">雲の水蒸気</span><button type="button" data-v="hi">多い</button><button type="button" data-v="lo">少ない</button></div>
    <div class="yk-ctrl">
      <button class="btn btn-primary" id="ykPlay" type="button">▶ 旅をはじめる</button>
      <button class="btn btn-ghost" id="ykRe" type="button">↩ はじめから</button>
    </div>
    <div class="yk-sum">
      <div><span>いまの高さ</span><b id="tH"></b><small>地上からの高さ</small></div>
      <div><span>そこの気温</span><b id="tT"></b><small id="tTs"></small></div>
      <div><span>いま育っている形</span><b id="tK"></b><small id="tKs"></small></div>
      <div><span>できてきた結晶</span><b id="tN"></b><small id="tNs"></small></div>
    </div>

    <h2 class="yk-h">② 気温と水蒸気で、自分の結晶を作る</h2>
    <canvas class="yk-cv" id="ykLab" aria-label="気温と水蒸気の量に合わせて育つ雪の結晶"></canvas>
    <div class="yk-slider">
      <label for="ykT"><span>🌡 気温</span><b id="ykTVal"></b></label>
      <input type="range" id="ykT" min="0" max="250" step="1" value="150" aria-label="気温（0〜−25℃）">
    </div>
    <div class="yk-slider">
      <label for="ykV"><span>💧 水蒸気の量</span><b id="ykVVal"></b></label>
      <input type="range" id="ykV" min="1" max="60" step="1" value="50" aria-label="水蒸気の量">
    </div>
    <div class="yk-chips" id="ykPre"></div>
    <div class="yk-chips" id="ykMode"><span class="yk-lab">育て方</span><button type="button" data-m="pure">同じ空気で育てる</button><button type="button" data-m="mix">とちゅうで空気を変える</button></div>
    <div class="yk-ctrl">
      <button class="btn btn-primary" id="ykNew" type="button">❄ 新しいちりから育てる</button>
      <button class="btn btn-ghost" id="ykKeep" type="button">📥 コレクションに入れる</button>
    </div>
    <div class="yk-sum">
      <div><span>気温</span><b id="sT"></b><small id="sTs"></small></div>
      <div><span>水蒸気の量</span><b id="sV"></b><small id="sVs"></small></div>
      <div><span>いまの形</span><b id="sK"></b><small id="sKs"></small></div>
      <div><span>育ちぐあい</span><b id="sG"></b><small id="sGs"></small></div>
    </div>
    <p class="yk-note" id="ykNote"></p>

    <canvas class="yk-cv" id="ykDia" aria-label="中谷ダイヤグラム。横が気温、たてが水蒸気の量。いまの場所が点で出ます"></canvas>
    <p class="yk-hint">中谷ダイヤグラム（小林ダイヤグラムの境目を使用）。横が気温、たてが水蒸気の量です。光っている点が、いまの場所。図をタップ（クリック）しても、気温と水蒸気を変えられます。白い点線は「水飽和の線」で、これより上は水蒸気がとても多い所です。</p>

    <h2 class="yk-h">③ できた結晶のコレクション</h2>
    <div class="yk-col" id="ykCol"></div>
    <div class="yk-ctrl"><button class="btn btn-ghost" id="ykClear" type="button">🗑 コレクションを空にする</button></div>

    <h2 class="yk-h">④ どうして六角形になるの？</h2>
    <canvas class="yk-cv" id="ykMol" aria-label="水の分子がくっついて、ハチの巣のような六角形にならぶようす"></canvas>
    <div class="yk-slider">
      <label for="ykM"><span>🔬 くっついた分子</span><b id="ykMV"></b></label>
      <input type="range" id="ykM" min="0" max="1000" step="1" value="0" aria-label="くっついた分子の数">
    </div>
    <div class="yk-ctrl"><button class="btn btn-primary" id="ykMPlay" type="button">▶ 分子をくっつける</button></div>
    <div class="yk-cards">
      <div><b>🔴 水の分子</b>赤い玉が酸素、白い小さな玉が水素。酸素1つに水素が2つついています（赤い玉のまん中に白い点がある分子は、水素の1つが手前を向いています）。</div>
      <div><b>🤝 4つの手</b>氷の中では、1つの分子が、となりの4つの分子と手をつなぎます（この絵では、同じ面にある3つが見えています）。</div>
      <div><b>⬡ ハチの巣のならび</b>手をつなぐ角度が決まっているので、上から見ると六角形の輪がならびます。だから結晶も六角形です。</div>
    </div>

    <div class="yk-end" id="ykEnd"></div>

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
  const lerp = (a, b, t) => a + (b - a) * t;
  const sm = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const R0 = rng(20261209);
  const TAU = Math.PI * 2;

  // ---------- 定数（出どころは記事の「参考にした資料」） ----------
  const B1 = -4, B2 = -10, B3 = -22, D_HI = -12, D_LO = -15, T_MIN = -25, V_MAX = 0.30, RV = 461.5, LAPSE = 6.5, T_G = -1, R_HI = 1.15, R_LO = 0.6;
  const eIce = tc => { const T = tc + 273.15; return Math.exp(9.550426 - 5723.265 / T + 3.53068 * Math.log(T) - 0.00728332 * T); };
  const eWat = tc => { const T = tc + 273.15; return Math.exp(54.842763 - 6763.22 / T - 4.210 * Math.log(T) + 0.000367 * T + Math.tanh(0.0415 * (T - 218.8)) * (53.878 - 1331.22 / T - 9.44523 * Math.log(T) + 0.014025 * T)); };
  const dw = tc => (eWat(tc) - eIce(tc)) / (RV * (tc + 273.15)) * 1000;   // 水飽和のとき、氷にとって余分な水蒸気 g/m³
  const INFO = {
    kakuban: { n: '角板', y: 'かくばん', fam: 'plate', d: '六角形のうすい板。' },
    atsu: { n: '厚角板', y: 'あつかくばん', fam: 'plate', d: '小さくて厚い六角形の板。水蒸気が少なく、ゆっくり育ちます。' },
    gaiatsu: { n: '骸晶厚角板', y: 'がいしょう あつかくばん', fam: 'plate', d: 'ふちが先に育って、まん中がくぼんだ厚い板。' },
    ougi: { n: '扇形', y: 'おうぎがた', fam: 'plate', d: '6つの角から、おうぎのような広い枝がのびます。' },
    jushi: { n: '樹枝状', y: 'じゅしじょう', fam: 'plate', d: '6つの角から木の枝のような枝がのび、さらに小枝が出ます。' },
    kakuchu: { n: '角柱', y: 'かくちゅう', fam: 'col', d: 'えんぴつのような六角形の柱。' },
    gaichu: { n: '骸晶角柱', y: 'がいしょう かくちゅう', fam: 'col', d: '両はしがくぼんで、中が空いた六角形の柱。' },
    hari: { n: '針', y: 'はり', fam: 'col', d: '細長い針のような形。' },
    saya: { n: 'さや', y: '中が空いた細長い柱', fam: 'col', d: '中が空いた細長い柱。' },
  };
  const COL = { kakuban: '#7dd3fc', atsu: '#3b82f6', gaiatsu: '#60a5fa', ougi: '#a5b4fc', jushi: '#f0abfc', kakuchu: '#fdba74', gaichu: '#fb923c', hari: '#fde047', saya: '#facc15' };
  function classify(T, v) {
    T = Math.round(clamp(+T, T_MIN, 0) * 100) / 100; v = Math.max(0, +v);
    const d = dw(T), r = d > 1e-4 ? v / d : (v > 0 ? 99 : 0), above = r >= 1;
    let key, zone;
    if (T > B1) { zone = 'A'; key = 'kakuban'; }
    else if (T > B2) { zone = 'B'; key = above ? 'hari' : r >= .5 ? 'gaichu' : 'kakuchu'; }
    else if (T > B3) { zone = 'C'; key = above ? (T <= D_HI && T >= D_LO ? 'jushi' : 'ougi') : r >= 2 / 3 ? 'kakuban' : r >= 1 / 3 ? 'gaiatsu' : 'atsu'; }
    else { zone = 'D'; key = above ? 'saya' : r >= .5 ? 'gaichu' : 'kakuchu'; }
    return { key, name: INFO[key].n, fam: INFO[key].fam, zone, T, v, waterSat: d, ratio: r, above };
  }
  const vWord = v => v < .08 ? '少ない' : v < .16 ? '中くらい' : v < .23 ? '多い' : 'とても多い';
  const tTxt = T => (Math.abs(T) < .05 ? '0' : '−' + Math.abs(T).toFixed(1)) + '℃';

  // ---------- 結晶のデータ（育ったぶんの記録）と絵 ----------
  let SEED = 1;
  const newCr = () => ({ seed: (SEED++ * 7919 + 13) >>> 0, segs: [], view: null });
  const total = cr => cr.segs.reduce((a, s) => a + s.a, 0);
  function addGrowth(cr, k, da) {
    if (da <= 0) return;
    if (!cr.segs.length) cr.view = INFO[k].fam;
    const L = cr.segs[cr.segs.length - 1];
    if (L && L.k === k) L.a += da; else cr.segs.push({ k, a: da });
  }
  function crName(cr) {
    const big = cr.segs.filter(s => s.a >= .1);
    if (!big.length) return cr.segs.length ? INFO[cr.segs[0].k].n : '氷の粒';
    const ks = []; big.forEach(s => { if (ks[ks.length - 1] !== s.k) ks.push(s.k); });
    if (cr.view === 'col' && ks.some(k => INFO[k].fam === 'plate')) return 'つづみ形（柱＋板）';
    if (ks.length === 1) return INFO[ks[0]].n;
    return ks.slice(0, 3).map(k => INFO[k].n).join('→');
  }
  const GAIN = { jushi: 1, ougi: .82, kakuban: .62, gaiatsu: .42, atsu: .32, kakuchu: .1, gaichu: .1, hari: .1, saya: .1 };
  const ICE = 'rgba(236,248,255,.96)', ICE_F = 'rgba(186,225,255,.26)', ICE_D = 'rgba(120,170,230,.34)';
  function hexPath(c, r, cx, cy) { c.beginPath(); for (let i = 0; i < 6; i++) { const a = i * TAU / 6, x = (cx || 0) + Math.cos(a) * r, y = (cy || 0) + Math.sin(a) * r; i ? c.lineTo(x, y) : c.moveTo(x, y); } c.closePath(); }
  // 板のなかま（真上から見た絵）。もどり値＝先たんまでの半径
  function drawPlate(c, cr, R) {
    const lw = Math.max(1, R * .022), U = R * .93;
    let r0 = R * .07, armed = false;
    c.lineJoin = 'round'; c.lineCap = 'round';
    cr.segs.forEach((s, i) => {
      const len = s.a * GAIN[s.k] * U, r1 = r0 + len, rnd = rng(cr.seed + i * 101);
      if (INFO[s.k].fam === 'col') { r0 += len * .5; return; }
      if (s.k === 'kakuban' || s.k === 'atsu' || s.k === 'gaiatsu') {
        const thick = s.k !== 'kakuban';
        const one = (cx, cy, rr) => {
          if (thick) { hexPath(c, rr, cx + rr * .1, cy + rr * .13); c.fillStyle = ICE_D; c.fill(); c.lineWidth = lw * .8; c.strokeStyle = 'rgba(200,225,255,.6)'; c.stroke(); }
          hexPath(c, rr, cx, cy); c.fillStyle = thick ? 'rgba(186,225,255,.42)' : ICE_F; c.fill(); c.lineWidth = lw; c.strokeStyle = ICE; c.stroke();
          c.lineWidth = lw * .55; c.strokeStyle = 'rgba(236,248,255,.5)';
          if (s.k === 'gaiatsu') { [.75, .5, .27].forEach(f => { hexPath(c, rr * f, cx, cy); c.stroke(); }); }
          else { hexPath(c, rr * .52, cx, cy); c.stroke(); }
          if (rr > R * .12) { c.beginPath(); for (let k = 0; k < 6; k++) { const a = k * TAU / 6; c.moveTo(cx + Math.cos(a) * rr * (s.k === 'gaiatsu' ? .27 : .52), cy + Math.sin(a) * rr * (s.k === 'gaiatsu' ? .27 : .52)); c.lineTo(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr); } c.stroke(); }
        };
        if (!armed) { one(0, 0, r1); r0 = r1; }
        else { const rr = Math.max(1, len * .8); for (let k = 0; k < 6; k++) { const a = k * TAU / 6; one(Math.cos(a) * r0, Math.sin(a) * r0, rr); } r0 += len * .55; }
        return;
      }
      // 枝（扇形・樹枝状）
      const nodes = [];
      if (s.k === 'jushi') { const step = R * .078; for (let x = r0 + step * .9; x < r1 - step * .25; x += step) nodes.push({ x, f: .55 + .45 * rnd(), sub: rnd() }); }
      for (let k = 0; k < 6; k++) {
        c.save(); c.rotate(k * TAU / 6);
        if (s.k === 'ougi') {
          const L = r1 - r0, w = L * .4 + R * .02;
          c.beginPath(); c.moveTo(r0 - R * .01, 0); c.lineTo(r0 + L * .5, -w); c.lineTo(r0 + L * .84, -w * .78); c.lineTo(r1, 0); c.lineTo(r0 + L * .84, w * .78); c.lineTo(r0 + L * .5, w); c.closePath();
          c.fillStyle = ICE_F; c.fill(); c.lineWidth = lw; c.strokeStyle = ICE; c.stroke();
          c.lineWidth = lw * .55; c.strokeStyle = 'rgba(236,248,255,.55)'; c.beginPath(); c.moveTo(r0, 0); c.lineTo(r1, 0); c.moveTo(r0 + L * .2, 0); c.lineTo(r0 + L * .5, -w); c.moveTo(r0 + L * .2, 0); c.lineTo(r0 + L * .5, w);
          c.moveTo(r0 + L * .5, 0); c.lineTo(r0 + L * .84, -w * .78); c.moveTo(r0 + L * .5, 0); c.lineTo(r0 + L * .84, w * .78); c.stroke();
        } else {
          c.strokeStyle = ICE; c.lineWidth = lw * 1.5; c.beginPath(); c.moveTo(r0 - R * .01, 0); c.lineTo(r1, 0); c.stroke();
          c.lineWidth = lw * 1.05; c.beginPath();
          nodes.forEach(n => {
            const bl = Math.max(0, Math.min((r1 - n.x) * .66, (n.x - r0) * .9 + R * .06, R * .3)) * n.f;
            if (bl < 1) return;
            for (const sg of [-1, 1]) {
              const ex = n.x + Math.cos(TAU / 6) * bl, ey = sg * Math.sin(TAU / 6) * bl;
              c.moveTo(n.x, 0); c.lineTo(ex, ey);
              if (bl > R * .12) { const mx = lerp(n.x, ex, .55), my = lerp(0, ey, .55), sl = bl * (.25 + .2 * n.sub); c.moveTo(mx, my); c.lineTo(mx + sl, my); c.moveTo(mx, my); c.lineTo(mx + Math.cos(TAU / 3) * sl, my + sg * Math.sin(TAU / 3) * sl); }
            }
          });
          c.stroke();
          c.fillStyle = ICE; c.beginPath(); c.moveTo(r1 + lw * 2.2, 0); c.lineTo(r1 - lw * 2, -lw * 1.6); c.lineTo(r1 - lw * 2, lw * 1.6); c.closePath(); c.fill();
        }
        c.restore();
      }
      armed = true; r0 = r1;
    });
    // まん中の小さな六角形（はじめの氷の粒）
    hexPath(c, R * .07); c.fillStyle = 'rgba(236,248,255,.7)'; c.fill();
    return r0;
  }
  // 柱のなかま（横から見た絵）。もどり値＝先たんまでの半分の長さ
  function drawCol(c, cr, R) {
    let L = R * .2, W = R * .13, cap = 0, hollow = false; const amt = {};
    cr.segs.forEach(s => {
      amt[s.k] = (amt[s.k] || 0) + s.a;
      if (s.k === 'kakuchu') { L += s.a * R * .95; W += s.a * R * .34; }
      else if (s.k === 'gaichu') { L += s.a * R * 1.15; W += s.a * R * .32; hollow = true; }
      else if (s.k === 'hari') { L += s.a * R * 1.75; W += s.a * R * .035; }
      else if (s.k === 'saya') { L += s.a * R * 1.6; W += s.a * R * .1; hollow = true; }
      else cap += s.a * GAIN[s.k] * R * .5;
    });
    L = Math.min(L, R * 1.86); const hl = L / 2, hw = W / 2, lw = Math.max(1, R * .022);
    const needle = (amt.hari || 0) > Math.max(amt.kakuchu || 0, amt.gaichu || 0, amt.saya || 0);
    c.save(); c.rotate(-.32); c.lineJoin = 'round';
    const body = (ox, oy, hl2, hw2, tip) => {
      const g = c.createLinearGradient(0, oy - hw2, 0, oy + hw2); g.addColorStop(0, 'rgba(236,248,255,.6)'); g.addColorStop(.35, 'rgba(186,225,255,.3)'); g.addColorStop(.7, 'rgba(150,200,250,.22)'); g.addColorStop(1, 'rgba(120,170,230,.42)');
      c.beginPath();
      if (tip) { c.moveTo(ox - hl2, oy); c.lineTo(ox - hl2 * .8, oy - hw2); c.lineTo(ox + hl2 * .8, oy - hw2); c.lineTo(ox + hl2, oy); c.lineTo(ox + hl2 * .8, oy + hw2); c.lineTo(ox - hl2 * .8, oy + hw2); }
      else { const e = hw2 * .42; c.moveTo(ox - hl2, oy - hw2 * .5); c.lineTo(ox - hl2 + e, oy - hw2); c.lineTo(ox + hl2 - e, oy - hw2); c.lineTo(ox + hl2, oy - hw2 * .5); c.lineTo(ox + hl2, oy + hw2 * .5); c.lineTo(ox + hl2 - e, oy + hw2); c.lineTo(ox - hl2 + e, oy + hw2); c.lineTo(ox - hl2, oy + hw2 * .5); }
      c.closePath(); c.fillStyle = g; c.fill(); c.lineWidth = lw; c.strokeStyle = ICE; c.stroke();
      if (hw2 > 2.2) { c.lineWidth = lw * .55; c.strokeStyle = 'rgba(236,248,255,.5)'; c.beginPath(); c.moveTo(ox - hl2 * (tip ? .8 : .97), oy - hw2 * .36); c.lineTo(ox + hl2 * (tip ? .8 : .97), oy - hw2 * .36); c.moveTo(ox - hl2 * (tip ? .8 : .97), oy + hw2 * .36); c.lineTo(ox + hl2 * (tip ? .8 : .97), oy + hw2 * .36); c.stroke(); }
    };
    if (needle && (amt.hari || 0) > .25) { const k = sm(((amt.hari || 0) - .25) / .5); body(-hl * .12, -hw * 2.6 - R * .03, hl * .7 * k + 2, hw * .8, true); body(hl * .16, hw * 2.6 + R * .035, hl * .58 * k + 2, hw * .75, true); }
    body(0, 0, hl, hw, needle);
    if (hollow && hw > 2) { const dpt = Math.min(hl * .62, hl - 2); c.fillStyle = 'rgba(12,30,66,.5)'; c.strokeStyle = 'rgba(236,248,255,.55)'; c.lineWidth = lw * .55; for (const sg of [-1, 1]) { c.beginPath(); c.moveTo(sg * hl, -hw * .46); c.lineTo(sg * (hl - dpt), 0); c.lineTo(sg * hl, hw * .46); c.closePath(); c.fill(); c.stroke(); } }
    if (cap > 1) { const th = Math.max(2, R * .035), ch = hw + cap; for (const sg of [-1, 1]) { c.beginPath(); const x = sg * hl; c.moveTo(x - th, -ch * .86); c.lineTo(x, -ch); c.lineTo(x + th, -ch * .86); c.lineTo(x + th, ch * .86); c.lineTo(x, ch); c.lineTo(x - th, ch * .86); c.closePath(); c.fillStyle = 'rgba(186,225,255,.5)'; c.fill(); c.lineWidth = lw; c.strokeStyle = ICE; c.stroke(); } }
    c.restore();
    return Math.max(hl, cap * .9);
  }
  // 結晶をかく。o: {rot, glow, t(きらめきの時間), spark}
  function drawCrystal(c, cr, cx, cy, R, o) {
    o = o || {}; c.save(); c.translate(cx, cy);
    if (o.glow) { c.shadowColor = 'rgba(125,200,255,.85)'; c.shadowBlur = o.glow; }
    let ext, tips = [];
    if (!cr.segs.length) { hexPath(c, R * .07); c.fillStyle = 'rgba(236,248,255,.8)'; c.fill(); ext = R * .07; }
    else if (cr.view === 'col') { ext = drawCol(c, cr, R); tips = [[Math.cos(-.32) * ext, Math.sin(-.32) * ext], [-Math.cos(-.32) * ext, -Math.sin(-.32) * ext], [0, 0]]; }
    else { const rot = o.rot || 0; c.rotate(rot); ext = drawPlate(c, cr, R); c.rotate(-rot); for (let k = 0; k < 6; k++) tips.push([Math.cos(rot + k * TAU / 6) * ext, Math.sin(rot + k * TAU / 6) * ext]); tips.push([0, 0]); }
    c.shadowBlur = 0;
    if (o.spark && o.t != null) tips.forEach((p, i) => { const a = Math.pow(Math.max(0, Math.sin(o.t * 2.3 + i * 1.9 + cr.seed % 7)), 6); if (a > .02) star(c, p[0], p[1], R * (.05 + .12 * a) * o.spark, a); });
    c.restore(); return ext;
  }
  function star(c, x, y, r, a) {
    c.save(); c.translate(x, y); c.globalAlpha = clamp(a, 0, 1); c.fillStyle = '#fff';
    c.beginPath(); for (let i = 0; i < 8; i++) { const rr = i % 2 ? r * .18 : r, an = i * TAU / 8; c.lineTo(Math.cos(an) * rr, Math.sin(an) * rr); } c.closePath(); c.fill();
    const g = c.createRadialGradient(0, 0, 0, 0, 0, r * 1.2); g.addColorStop(0, 'rgba(190,230,255,.6)'); g.addColorStop(1, 'rgba(190,230,255,0)'); c.fillStyle = g; c.beginPath(); c.arc(0, 0, r * 1.2, 0, TAU); c.fill();
    c.restore();
  }
  // 六角形の柱（はじめの氷の粒）
  function drawPrism(c, cx, cy, r) {
    c.save(); c.translate(cx, cy); const hh = r * .55; c.lineJoin = 'round'; c.lineWidth = Math.max(1, r * .06); c.strokeStyle = ICE;
    const pt = (i, y) => [Math.cos(i * TAU / 6) * r, Math.sin(i * TAU / 6) * r * .42 + y];
    c.fillStyle = 'rgba(150,200,250,.35)'; c.beginPath(); [0, 1, 2, 3].forEach((i, j) => { const p = pt(i, hh); j ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]); }); [3, 2, 1, 0].forEach(i => { const p = pt(i, -hh); c.lineTo(p[0], p[1]); }); c.closePath(); c.fill(); c.stroke();
    c.beginPath(); for (let i = 0; i < 6; i++) { const p = pt(i, -hh); i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]); } c.closePath(); c.fillStyle = 'rgba(220,240,255,.55)'; c.fill(); c.stroke();
    c.beginPath(); [1, 2].forEach(i => { const a = pt(i, -hh), b = pt(i, hh); c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1]); }); c.stroke();
    c.restore();
  }

  // ---------- キャンバスの共通 ----------
  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1);
    const pw = Math.round(w * d), ph = Math.round(h * d);
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    const x = c.getContext('2d'); x.setTransform(d, 0, 0, d, 0, 0); return [w, h, x];
  }
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  function pill(c, W, Hh, text, x, y, align, col, size, bg) {
    size = size || 12; c.font = `700 ${size}px ${FONT}`; c.textBaseline = 'middle';
    const tw = c.measureText(text).width, w = tw + 14, hh = size + 10;
    const x0 = clamp(align === 'c' ? x - w / 2 : align === 'r' ? x - w : x, 3, Math.max(3, W - w - 3)), y0 = clamp(y - hh / 2, 3, Hh - hh - 3);
    c.fillStyle = bg || 'rgba(8,20,48,.72)'; c.beginPath(); c.roundRect ? c.roundRect(x0, y0, w, hh, hh / 2) : c.rect(x0, y0, w, hh); c.fill();
    c.fillStyle = col || '#f8fafc'; c.textAlign = 'left'; c.fillText(text, x0 + 7, y0 + hh / 2 + .5);
    return { x: x0, y: y0, w, h: hh };
  }
  const PUFF = document.createElement('canvas'); PUFF.width = PUFF.height = 64;
  { const p = PUFF.getContext('2d'), g = p.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.5, 'rgba(255,255,255,.5)'); g.addColorStop(1, 'rgba(255,255,255,0)'); p.fillStyle = g; p.fillRect(0, 0, 64, 64); }
  // 舞い落ちる雪（0〜1 の座標で持つ）
  function mkSnow(n) { const a = []; for (let i = 0; i < n; i++) a.push({ x: R0(), y: R0(), z: .3 + R0() * .7, ph: R0() * TAU, rot: R0() * TAU, sp: .6 + R0() * .8 }); return a; }
  function stepSnow(a, dt, speed) { a.forEach(p => { p.y += dt * (.035 + .075 * p.z) * p.sp * speed; p.ph += dt * (1 + p.z); p.rot += dt * (.4 + p.z) * (p.sp > 1 ? 1 : -1); if (p.y > 1.04) { p.y = -.04; p.x = R0(); } }); }
  function drawSnow(c, a, x0, y0, w, h, sz, alpha, kind) {
    c.save(); c.lineCap = 'round';
    a.forEach(p => {
      const x = x0 + ((p.x + Math.sin(p.ph) * .018 * (1 + p.z)) % 1 + 1) % 1 * w, y = y0 + p.y * h, s = sz * p.z;
      c.globalAlpha = alpha * (.35 + .65 * p.z);
      if (s < 2.2) { c.fillStyle = '#fff'; c.beginPath(); c.arc(x, y, Math.max(.7, s * .6), 0, TAU); c.fill(); return; }
      c.strokeStyle = '#fff'; c.lineWidth = Math.max(.8, s * .16); c.beginPath();
      if (kind === 'col') { c.moveTo(x - Math.cos(p.rot) * s, y - Math.sin(p.rot) * s); c.lineTo(x + Math.cos(p.rot) * s, y + Math.sin(p.rot) * s); }
      else for (let k = 0; k < 3; k++) { const an = p.rot + k * TAU / 6; c.moveTo(x - Math.cos(an) * s, y - Math.sin(an) * s); c.lineTo(x + Math.cos(an) * s, y + Math.sin(an) * s); }
      c.stroke();
    });
    c.restore();
  }
  const STARS = []; for (let i = 0; i < 46; i++) STARS.push({ x: R0(), y: R0(), r: .5 + R0() * 1.2, ph: R0() * TAU, sp: .6 + R0() * 1.8 });
  let TT = 0;
  const vis = {};
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => es.forEach(e => { vis[e.target.id] = e.isIntersecting; }), { rootMargin: '120px' }); ['ykTrip', 'ykLab', 'ykDia', 'ykMol'].forEach(id => io.observe($(id))); }
  const seen = id => vis[id] !== false;

  // ---------- ① 雲の中の旅 ----------
  const CLOUDS = [{ n: '−15℃くらいの雲', top: -16, base: -11 }, { n: '−7℃くらいの低い雲', top: -8, base: -4.5 }, { n: '−20℃くらいの雲', top: -21, base: -16.5 }, { n: '背の高い雲', top: -24, base: -11 }];
  const altOf = T => (T_G - T) / LAPSE * 1000, tempAt = h => T_G - h / 1000 * LAPSE;
  const trip = { ci: 0, vap: 'hi', p: 0, play: false, snow: mkSnow(70), cache: null, ckey: '' };
  const P_FALL = .24, P_LAND = .97;
  const STEPS = ['① ちり', '② 水蒸気がつく', '③ 六角形の氷の粒', '④ 角から育つ', '⑤ 落ちながら育つ', '⑥ 地上に届く'];
  function tripState(p) {
    p = clamp(p, 0, 1); const C = CLOUDS[trip.ci], hTop = altOf(C.top), hBase = altOf(C.base), rr = trip.vap === 'hi' ? R_HI : R_LO;
    const f = clamp((p - P_FALL) / (P_LAND - P_FALL), 0, 1), h = hTop * (1 - f), T = tempAt(h), inCloud = h >= hBase - 1e-6;
    const cr = { seed: 4242 + trip.ci * 17, segs: [], view: null }; let kNow = null;
    if (p > P_FALL) {
      const N = 160, hEnd = Math.max(h, hBase);
      for (let i = 0; i < N; i++) { const hh = hTop - (hTop - hEnd) * (i + .5) / N, t = tempAt(hh); addGrowth(cr, classify(t, rr * dw(t)).key, (hTop - hEnd) / N / (hTop - hBase) * (trip.vap === 'hi' ? 1 : .6)); }
    }
    if (inCloud) kNow = classify(T, rr * dw(T)).key;
    const grown = total(cr);
    const stage = p < .08 ? 0 : p < .16 ? 1 : p < P_FALL ? 2 : !inCloud ? (p >= P_LAND ? 5 : 4) : grown < .3 ? 3 : 4;
    return { p, C, hTop, hBase, h, T, inCloud, cr, kNow, stage, f, rr, grown };
  }
  function tripNote(S) {
    const kn = S.kNow ? INFO[S.kNow] : null;
    return [
      '雲のてっぺん（' + tTxt(S.C.top) + '）に、目に見えないほど小さなちりがただよっています。これが結晶の「たね」（氷晶核）です。',
      'ちりに水蒸気がくっついて、こおりはじめました。水のつぶがこおるのではなく、気体の水蒸気が直接、氷になります。',
      '六角形の柱のような、小さな氷の粒（氷晶）ができました。ここから、まわりの水蒸気を集めて育ちます。',
      'いまの気温は' + tTxt(S.T) + '。' + (kn ? '「' + kn.n + '」の形に育つ層です。' + kn.d : ''),
      S.inCloud ? '落ちながら育っています。いまの気温は' + tTxt(S.T) + '。' + (kn ? 'この層では「' + kn.n + '」の形に育ちます。' : '') : '雲の底をぬけました。ここから下は水蒸気が少ないので、形はほとんど変わらずに落ちていきます。',
      '地上に届きました！ できた結晶は「' + crName(S.cr) + '」。通ってきた層の気温と水蒸気が、形に記録されています。',
    ][S.stage];
  }
  function drawTrip(dt) {
    const cv = $('ykTrip'), [W, Hh, c] = fit(cv), S = tripState(trip.p), small = W < 520;
    const AX = small ? 46 : 58, gh = Hh * .09, y0 = 8, yG = Hh - gh, hMax = S.hTop * 1.1, yOf = h => yG - (h / hMax) * (yG - y0);
    // 空
    const g = c.createLinearGradient(0, 0, 0, Hh); g.addColorStop(0, '#0a1838'); g.addColorStop(.6, '#1d3f73'); g.addColorStop(1, '#3b6aa5'); c.fillStyle = g; c.fillRect(0, 0, W, Hh);
    // 気温の層（板の層＝青、柱の層＝オレンジ）
    const bands = [[0, B1, 'rgba(125,211,252,.16)', '板'], [B1, B2, 'rgba(253,186,116,.17)', '柱・針'], [B2, B3, 'rgba(165,180,252,.2)', '板・枝'], [B3, -60, 'rgba(250,204,21,.14)', '柱']];
    bands.forEach(b => { const ya = yOf(clamp(altOf(b[0]), 0, hMax)), yb = yOf(clamp(altOf(b[1]), 0, hMax)); if (ya - yb < 1) return; c.fillStyle = b[2]; c.fillRect(AX, yb, W - AX, ya - yb); });
    // 雲
    const yT = yOf(S.hTop), yB = yOf(S.hBase), rv = rng(77 + trip.ci);
    c.save(); c.globalAlpha = trip.vap === 'hi' ? .5 : .28;
    for (let i = 0; i < 46; i++) { const u = rv(), v = rv(), s = (.16 + rv() * .2) * Math.min(W, (yB - yT) * 2.4 + 60), x = AX + ((u + TT * .004 * (.5 + v)) % 1) * (W - AX + s) - s * .5, y = lerp(yT, yB, v); c.drawImage(PUFF, x - s / 2, y - s * .3, s, s * .6); }
    c.restore();
    // 層の境目の線と目もり
    c.font = `700 ${small ? 10.5 : 11.5}px ${FONT}`; c.textBaseline = 'middle';
    c.fillStyle = 'rgba(8,20,48,.55)'; c.fillRect(0, 0, AX, Hh);
    const ticks = [B1, B2, B3, S.C.top, S.C.base].filter((t, i, a) => altOf(t) <= hMax && altOf(t) > 0 && a.indexOf(t) === i);
    ticks.sort((a, b) => b - a); let lastY = 1e9;
    ticks.forEach(t => {
      const y = yOf(altOf(t)), isB = t === B1 || t === B2 || t === B3;
      c.strokeStyle = isB ? 'rgba(255,255,255,.55)' : 'rgba(255,255,255,.28)'; c.setLineDash(isB ? [5, 4] : [2, 5]); c.lineWidth = 1; c.beginPath(); c.moveTo(AX, y); c.lineTo(W, y); c.stroke(); c.setLineDash([]);
      if (lastY - y < 13) return; lastY = y;
      c.textAlign = 'right'; c.fillStyle = isB ? '#fff' : '#bae6fd'; c.fillText(tTxt(t).replace('.0', ''), AX - 5, y);
    });
    c.textAlign = 'left'; c.fillStyle = '#93c5fd'; c.font = `700 ${small ? 9.5 : 10.5}px ${FONT}`; c.fillText('気温', 4, y0 + 6);
    // 層の名前（右はし）
    c.font = `700 ${small ? 10 : 11.5}px ${FONT}`; c.textAlign = 'right';
    bands.forEach(b => { const ha = clamp(altOf(b[0]), 0, hMax), hb = clamp(altOf(b[1]), 0, hMax); if (yOf(ha) - yOf(hb) < 16) return; c.fillStyle = 'rgba(255,255,255,.75)'; c.fillText(b[3] + 'の層', W - 6, (yOf(ha) + yOf(hb)) / 2); });
    pill(c, W, Hh, '雲のてっぺん', AX + 6, yT - 2, 'l', '#e0f2fe', small ? 10 : 11, 'rgba(8,20,48,.5)');
    pill(c, W, Hh, '雲の底', AX + 6, yB + 2, 'l', '#e0f2fe', small ? 10 : 11, 'rgba(8,20,48,.5)');
    // まわりの雪
    stepSnow(trip.snow, dt, 1);
    c.save(); c.beginPath(); c.rect(AX, yT, W - AX, yG - yT); c.clip(); drawSnow(c, trip.snow, AX, yT, W - AX, yG - yT, small ? 3.4 : 4.2, .55, S.cr.view === 'col' ? 'col' : 'plate'); c.restore();
    // 地面
    c.fillStyle = '#e8f3ff'; c.beginPath(); c.moveTo(0, Hh); c.lineTo(0, yG + 4); for (let x = 0; x <= W; x += 12) c.lineTo(x, yG + 3 + Math.sin(x * .03) * 3); c.lineTo(W, Hh); c.closePath(); c.fill();
    c.fillStyle = '#14532d'; for (let i = 0; i < 5; i++) { const x = AX + (W - AX) * (.12 + i * .19), s = gh * (.55 + (i % 2) * .2); c.beginPath(); c.moveTo(x, yG - s); c.lineTo(x - s * .38, yG + 3); c.lineTo(x + s * .38, yG + 3); c.closePath(); c.fill(); c.fillStyle = '#f8fafc'; c.beginPath(); c.moveTo(x, yG - s); c.lineTo(x - s * .16, yG - s * .55); c.lineTo(x + s * .16, yG - s * .55); c.closePath(); c.fill(); c.fillStyle = '#14532d'; }
    c.fillStyle = '#1e3a5f'; c.font = `700 ${small ? 10 : 11}px ${FONT}`; c.textAlign = 'left'; c.fillText('地上 ' + tTxt(T_G).replace('.0', ''), 4, Hh - gh * .35);
    // 主役の結晶（空の中の位置）
    const mr = small ? Math.min(W * .25, Hh * .2) : Math.min(W * .17, Hh * .3), mx = W - mr - 10, my = small ? y0 + mr + 22 : Hh * .42;
    const hxA = AX + (mx - mr - AX) * .5 + Math.sin(TT * .9) * 10 * (S.p > P_FALL && S.p < P_LAND ? 1 : .25), hy = S.p >= P_LAND ? yG + 1 : yOf(S.h);
    const hx = clamp(hxA, AX + 14, W - 14);
    c.strokeStyle = 'rgba(255,255,255,.35)'; c.lineWidth = 1; c.setLineDash([3, 4]); c.beginPath(); c.moveTo(hx, hy); c.lineTo(mx - mr * .7, my + mr * .7); c.stroke(); c.setLineDash([]);
    const gg = c.createRadialGradient(hx, hy, 0, hx, hy, 20); gg.addColorStop(0, 'rgba(255,255,255,.9)'); gg.addColorStop(.35, 'rgba(160,215,255,.45)'); gg.addColorStop(1, 'rgba(160,215,255,0)'); c.fillStyle = gg; c.beginPath(); c.arc(hx, hy, 20, 0, TAU); c.fill();
    if (S.stage >= 3) drawCrystal(c, S.cr, hx, hy, small ? 9 : 11, { rot: TT * .5 }); else { c.fillStyle = S.stage ? '#fff' : '#d6b88a'; c.beginPath(); c.arc(hx, hy, 2.2, 0, TAU); c.fill(); }
    star(c, hx, hy, 9 + 3 * Math.sin(TT * 3), .5 + .4 * Math.sin(TT * 2.2));
    // 虫めがね（拡大図）
    c.save(); c.beginPath(); c.arc(mx, my, mr, 0, TAU); c.fillStyle = 'rgba(6,16,40,.9)'; c.fill(); c.lineWidth = 3; c.strokeStyle = '#e0f2fe'; c.stroke(); c.clip();
    const bg = c.createRadialGradient(mx, my, 0, mx, my, mr); bg.addColorStop(0, 'rgba(56,120,200,.55)'); bg.addColorStop(1, 'rgba(6,16,40,0)'); c.fillStyle = bg; c.fillRect(mx - mr, my - mr, mr * 2, mr * 2);
    // 水蒸気の粒（拡大図の中）
    const nv = S.inCloud ? (trip.vap === 'hi' ? 34 : 16) : 4, rw = rng(909);
    for (let i = 0; i < 34; i++) { const a0 = rw() * TAU, sp = .25 + rw() * .5, ph = rw(); if (i >= nv) continue; const u = 1 - ((TT * sp * .35 + ph) % 1), rad = mr * (.12 + u * .95), a = a0 + u * 1.4; c.globalAlpha = .25 + .6 * (1 - u); c.fillStyle = '#7dd3fc'; c.beginPath(); c.arc(mx + Math.cos(a) * rad, my + Math.sin(a) * rad, 1.6, 0, TAU); c.fill(); }
    c.globalAlpha = 1;
    if (S.stage === 0) { const k = sm(S.p / .08); c.fillStyle = '#c9a777'; c.beginPath(); for (let i = 0; i < 9; i++) { const a = i * TAU / 9, rr = mr * .1 * (.75 + .35 * Math.sin(i * 2.7)) * (.6 + .4 * k); c.lineTo(mx + Math.cos(a) * rr, my + Math.sin(a) * rr); } c.closePath(); c.fill(); }
    else if (S.stage === 1) { const k = sm((S.p - .08) / .08); c.fillStyle = '#c9a777'; c.beginPath(); c.arc(mx, my, mr * .08, 0, TAU); c.fill(); c.fillStyle = 'rgba(220,240,255,' + (.35 + .5 * k) + ')'; c.beginPath(); for (let i = 0; i < 12; i++) { const a = i * TAU / 12, rr = mr * (.1 + .12 * k) * (.85 + .2 * Math.sin(i * 3.1 + TT * 2)); c.lineTo(mx + Math.cos(a) * rr, my + Math.sin(a) * rr); } c.closePath(); c.fill(); }
    else if (S.stage === 2) { const k = sm((S.p - .16) / .08); drawPrism(c, mx, my, mr * (.2 + .16 * k)); }
    else drawCrystal(c, S.cr, mx, my, mr * .9, { rot: TT * .12, glow: 6, t: TT, spark: 1 });
    c.restore();
    pill(c, W, Hh, '🔍 大きくして見ると', mx, my - mr - 11, 'c', '#e0f2fe', small ? 10.5 : 11.5);
    if (S.stage >= 3) pill(c, W, Hh, crName(S.cr), mx, my + mr + 12, 'c', '#fff', small ? 11 : 12.5, 'rgba(2,132,199,.9)');
    return S;
  }
  let tripKey = '';
  function tripDom(S) {
    const key = [trip.ci, trip.vap, Math.round(S.p * 1000), trip.play].join('|'); if (key === tripKey) return; tripKey = key;
    $('ykSteps').innerHTML = STEPS.map((s, i) => `<span class="${i === S.stage ? 'on' : i < S.stage ? 'done' : ''}">${s}</span>`).join('');
    $('ykTripNote').textContent = tripNote(S);
    $('ykPV').textContent = Math.round(S.p * 100) + '%';
    $('tH').textContent = '約' + (Math.round(S.h / 10) * 10).toLocaleString('ja-JP') + 'm';
    $('tT').textContent = tTxt(S.T); $('tTs').textContent = S.inCloud ? '雲の中' : S.p >= P_LAND ? '地上' : '雲の下';
    $('tK').textContent = S.stage < 3 ? '―' : S.kNow ? INFO[S.kNow].n : '育たない'; $('tKs').textContent = S.stage < 3 ? 'まだ氷の粒になる前' : S.kNow ? INFO[S.kNow].y : '雲の下は水蒸気が少ない';
    $('tN').textContent = S.stage < 2 ? '―' : S.stage === 2 ? '氷の粒' : crName(S.cr); $('tNs').textContent = '育ちぐあい ' + Math.round(clamp(S.grown, 0, 1) * 100) + '%';
    $('ykPlay').textContent = trip.play ? '⏸ 止める' : S.p >= 1 ? '▶ もう一度' : S.p > 0 ? '▶ つづける' : '▶ 旅をはじめる';
    [...$('ykCloud').querySelectorAll('button')].forEach((b, i) => b.classList.toggle('on', i === trip.ci));
    [...$('ykTV').querySelectorAll('button')].forEach(b => b.classList.toggle('on', b.dataset.v === trip.vap));
  }

  // ---------- ② 自分で作る ----------
  const lab = { T: -15, v: .25, cr: newCr(), mode: 'pure', done: false, burst: 0, snow: mkSnow(60), vap: [] };
  for (let i = 0; i < 80; i++) lab.vap.push({ a: R0() * TAU, u: R0(), sp: .3 + R0() * .6, w: (R0() - .5) * 1.6 });
  const growRate = v => v <= 0 ? 0 : .035 + .2 * v / V_MAX;   // 1秒あたりの育ち（めやす。水蒸気が多いほど速い）
  function simLab(dt) {
    if (lab.done) { lab.burst = Math.max(0, lab.burst - dt * .7); return; }
    addGrowth(lab.cr, classify(lab.T, lab.v).key, growRate(lab.v) * dt);
    if (total(lab.cr) >= 1) { lab.done = true; lab.burst = 1; }
  }
  function labSet(T, v, keep) {
    lab.T = Math.round(clamp(+T, T_MIN, 0) * 10) / 10; lab.v = Math.round(clamp(+v, .005, V_MAX) * 1000) / 1000;
    $('ykT').value = Math.round(-lab.T * 10); $('ykV').value = Math.round(lab.v / .005);
    if (lab.mode === 'pure' && !keep) { const k = classify(lab.T, lab.v).key, a = Math.min(total(lab.cr), 1); lab.cr.segs = a > 0 ? [{ k, a }] : []; lab.cr.view = a > 0 ? INFO[k].fam : null; }
    labKey = '';
  }
  function labNew() { lab.cr = newCr(); lab.done = false; lab.burst = 0; labKey = ''; }
  function drawLab(dt) {
    const cv = $('ykLab'), [W, Hh, c] = fit(cv), small = W < 520, K = classify(lab.T, lab.v);
    const g = c.createLinearGradient(0, 0, 0, Hh); g.addColorStop(0, '#071330'); g.addColorStop(.55, '#12305e'); g.addColorStop(1, '#234b82'); c.fillStyle = g; c.fillRect(0, 0, W, Hh);
    STARS.forEach(s => { c.globalAlpha = .25 + .55 * Math.pow(.5 + .5 * Math.sin(TT * s.sp + s.ph), 2); c.fillStyle = '#fff'; c.beginPath(); c.arc(s.x * W, s.y * Hh * .8, s.r, 0, TAU); c.fill(); }); c.globalAlpha = 1;
    stepSnow(lab.snow, dt, .8 + lab.v / V_MAX);
    drawSnow(c, lab.snow, 0, 0, W, Hh, small ? 4 : 5.5, .5, K.fam);
    const cx = W / 2, cy = Hh * .5, R = Math.min(W * .4, Hh * .37);
    const halo = c.createRadialGradient(cx, cy, 0, cx, cy, R * 1.5); halo.addColorStop(0, 'rgba(96,165,250,' + (.3 + .08 * Math.sin(TT * 1.4)) + ')'); halo.addColorStop(1, 'rgba(96,165,250,0)'); c.fillStyle = halo; c.beginPath(); c.arc(cx, cy, R * 1.5, 0, TAU); c.fill();
    const ext = drawCrystal(c, lab.cr, cx, cy, R, { rot: TT * .1, glow: 10, t: TT, spark: 1 + lab.burst });
    // 水蒸気の粒が集まってくる
    const nv = Math.round(8 + 72 * lab.v / V_MAX);
    lab.vap.forEach((p, i) => { if (i >= nv) return; if (!lab.done) p.u -= dt * p.sp * (.25 + .9 * lab.v / V_MAX); if (p.u <= 0) { p.u = 1; p.a = R0() * TAU; } const rad = ext * .9 + p.u * (Math.max(W, Hh) * .6 - ext * .9), a = p.a + p.u * p.w; c.globalAlpha = .2 + .7 * (1 - p.u); c.fillStyle = '#7dd3fc'; c.beginPath(); c.arc(cx + Math.cos(a) * rad, cy + Math.sin(a) * rad, small ? 1.5 : 2, 0, TAU); c.fill(); });
    c.globalAlpha = 1;
    if (lab.burst > 0) { const k = 1 - lab.burst; for (let i = 0; i < 14; i++) { const a = i * TAU / 14 + .3, rr = ext * (.6 + 1.1 * k); star(c, cx + Math.cos(a) * rr, cy + Math.sin(a) * rr, R * .12 * lab.burst, lab.burst); } }
    pill(c, W, Hh, '🌡 ' + tTxt(lab.T) + '　💧 ' + vWord(lab.v), 8, 16, 'l', '#e0f2fe', small ? 11 : 12.5);
    pill(c, W, Hh, lab.done ? '✨ できあがり！' : '育っています…', W - 8, 16, 'r', lab.done ? '#fef08a' : '#bae6fd', small ? 11 : 12.5);
    const nm = lab.mode === 'mix' ? crName(lab.cr) : K.name;
    pill(c, W, Hh, nm + (lab.mode === 'mix' ? '' : '（' + INFO[K.key].y + '）'), cx, Hh - 18, 'c', '#fff', small ? 12.5 : 14.5, 'rgba(2,132,199,.92)');
  }
  let labKey = '';
  function labDom() {
    const K = classify(lab.T, lab.v), gp = Math.round(Math.min(1, total(lab.cr)) * 100), key = [lab.T, lab.v, gp, lab.mode, lab.done, lab.cr.segs.length].join('|'); if (key === labKey) return; labKey = key;
    $('ykTVal').textContent = tTxt(lab.T); $('ykVVal').textContent = vWord(lab.v) + '（' + lab.v.toFixed(3) + 'g/m³）';
    $('sT').textContent = tTxt(lab.T); $('sTs').textContent = K.fam === 'plate' ? '板に育つ気温' : '柱に育つ気温';
    $('sV').textContent = lab.v.toFixed(3) + 'g/m³'; $('sVs').textContent = lab.T > -.05 ? '0℃では水飽和と同じ' : '水飽和の' + Math.round(K.ratio * 100) + '%（' + (K.above ? '線より上' : '線より下') + '）';
    $('sK').textContent = K.name; $('sKs').textContent = INFO[K.key].y;
    $('sG').textContent = gp + '%'; $('sGs').textContent = lab.done ? 'できあがり' : '100%まで 約' + Math.max(1, Math.round((1 - total(lab.cr)) / growRate(lab.v))) + '秒';
    $('ykNote').textContent = tTxt(lab.T) + '・水蒸気「' + vWord(lab.v) + '」では「' + K.name + '」。' + INFO[K.key].d + (lab.mode === 'mix' ? '（とちゅうで空気を変えると、形がつぎ足されていきます）' : '');
    [...$('ykMode').querySelectorAll('button')].forEach(b => b.classList.toggle('on', b.dataset.m === lab.mode));
    [...$('ykPre').querySelectorAll('button')].forEach(b => b.classList.toggle('on', +b.dataset.t === lab.T && +b.dataset.v === lab.v));
    $('ykEnd').innerHTML = '<b>❄ まとめ</b>　いまの空気（' + tTxt(lab.T) + '・水蒸気 ' + vWord(lab.v) + '）で育つのは「<b>' + K.name + '</b>」。気温は「板か柱か」を、水蒸気の量は「形の複雑さ」を決めます。雪の結晶の形は、通ってきた空のようすを教えてくれる手紙です。';
  }

  // ---------- 中谷ダイヤグラム ----------
  function diaGeom(W, Hh) { const L = W < 520 ? 40 : 52, Rr = 10, T0 = 12, B = W < 520 ? 40 : 44; return { L, Rr, T0, B, x: T => L + (-T / -T_MIN) * (W - L - Rr), y: v => Hh - B - (v / V_MAX) * (Hh - T0 - B), Ti: x => -clamp((x - L) / (W - L - Rr), 0, 1) * -T_MIN, vi: y => clamp((Hh - B - y) / (Hh - T0 - B), 0, 1) * V_MAX }; }
  const DIA_BG = document.createElement('canvas'); let diaBgKey = '';
  function drawDiaBg(W, Hh, d) {
    DIA_BG.width = Math.round(W * d); DIA_BG.height = Math.round(Hh * d); const c = DIA_BG.getContext('2d'); c.setTransform(d, 0, 0, d, 0, 0);
    const G = diaGeom(W, Hh), small = W < 520; c.fillStyle = '#0b1b3a'; c.fillRect(0, 0, W, Hh);
    const x0 = G.x(0), x1 = G.x(T_MIN), yb = G.y(0), yt = G.y(V_MAX);
    for (let x = x0; x < x1; x += 1) { const T = G.Ti(x + .5); let last = null, ys = yb; for (let y = yb; y >= yt - 1; y -= 1) { const k = y < yt ? null : classify(T, G.vi(y - .5)).key; if (k !== last) { if (last) { c.fillStyle = COL[last]; c.globalAlpha = .82; c.fillRect(x, y, 1.2, ys - y); } last = k; ys = y; } } }
    c.globalAlpha = 1;
    // 境目
    c.strokeStyle = 'rgba(8,20,48,.75)'; c.lineWidth = 1.5; [B1, B2, B3].forEach(t => { c.beginPath(); c.moveTo(G.x(t), yb); c.lineTo(G.x(t), yt); c.stroke(); });
    // 水飽和の線
    c.strokeStyle = '#fff'; c.lineWidth = 2; c.setLineDash([6, 4]); c.beginPath(); for (let x = x0; x <= x1; x += 2) { const y = G.y(Math.min(V_MAX, dw(G.Ti(x)))); x === x0 ? c.moveTo(x, y) : c.lineTo(x, y); } c.stroke(); c.setLineDash([]);
    // 形の名前
    const lab2 = (t, f, txt, max) => { let sz = small ? 11 : 13; c.font = `800 ${sz}px ${FONT}`; while (sz > 8 && c.measureText(txt).width > max) { sz -= .5; c.font = `800 ${sz}px ${FONT}`; } c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#0b1b3a'; c.fillText(txt, G.x(t), G.y(f)); };
    const zw = (a, b) => Math.abs(G.x(b) - G.x(a)) - 6, dm = t => Math.min(V_MAX, dw(t));
    lab2(-2, .2, '角板', zw(0, B1));
    lab2(-7, (dm(-7) + V_MAX) / 2, '針・さや', zw(B1, B2)); lab2(-7, dm(-7) * .75, '骸晶角柱', zw(B1, B2)); lab2(-7, dm(-7) * .25, '角柱', zw(B1, B2));
    lab2(-13.5, (dm(-13.5) + V_MAX) / 2, '樹枝状', zw(D_HI, D_LO)); lab2(-11, (dm(-11) + V_MAX) / 2, '扇形', zw(B2, D_HI)); lab2(-18.5, (dm(-18.5) + V_MAX) / 2, '扇形', zw(D_LO, B3));
    lab2(-16, dm(-16) * 5 / 6, '角板', zw(B2, B3)); lab2(-16, dm(-16) * .5, '骸晶厚角板', zw(B2, B3)); lab2(-16, dm(-16) / 6, '厚角板', zw(B2, B3));
    lab2(-23.5, (dm(-23.5) + V_MAX) / 2, 'さや', zw(B3, T_MIN)); lab2(-23.5, dm(-23.5) * .75, '骸晶角柱', zw(B3, T_MIN)); lab2(-23.5, dm(-23.5) * .25, '角柱', zw(B3, T_MIN));
    // 軸
    c.font = `700 ${small ? 10 : 11.5}px ${FONT}`; c.fillStyle = '#e0f2fe'; c.textAlign = 'center'; c.textBaseline = 'top';
    [0, B1, B2, D_HI, D_LO, B3, T_MIN].forEach(t => { c.fillText(t === 0 ? '0℃' : '−' + Math.abs(t), G.x(t), yb + 5); c.strokeStyle = '#e0f2fe'; c.lineWidth = 1; c.beginPath(); c.moveTo(G.x(t), yb); c.lineTo(G.x(t), yb + 4); c.stroke(); });
    c.fillText('← あたたかい　　気温（℃）　　つめたい →', (x0 + x1) / 2, yb + (small ? 21 : 23));
    c.textAlign = 'right'; c.textBaseline = 'middle'; [0, .1, .2, .3].forEach(v => c.fillText(v.toFixed(1), G.L - 5, G.y(v)));
    c.save(); c.translate(small ? 9 : 12, (yb + yt) / 2); c.rotate(-Math.PI / 2); c.textAlign = 'center'; c.fillText('水蒸気の量（g/m³）　多い →', 0, 0); c.restore();
    const tx = G.x(-20.5), ty = G.y(dm(-20.5)) - 10; c.font = `700 ${small ? 9.5 : 11}px ${FONT}`; c.textAlign = 'center'; c.fillStyle = '#fff'; c.strokeStyle = 'rgba(8,20,48,.8)'; c.lineWidth = 3; c.strokeText('水飽和の線', tx, ty); c.fillText('水飽和の線', tx, ty);
  }
  function drawDia() {
    const cv = $('ykDia'), [W, Hh, c] = fit(cv), d = Math.min(2, window.devicePixelRatio || 1), key = W + 'x' + Hh + 'x' + d;
    if (key !== diaBgKey) { drawDiaBg(W, Hh, d); diaBgKey = key; }
    c.drawImage(DIA_BG, 0, 0, W, Hh);
    const G = diaGeom(W, Hh), x = G.x(lab.T), y = G.y(lab.v), pu = .5 + .5 * Math.sin(TT * 4);
    c.strokeStyle = 'rgba(255,255,255,.5)'; c.lineWidth = 1; c.setLineDash([3, 3]); c.beginPath(); c.moveTo(x, G.y(0)); c.lineTo(x, y); c.moveTo(G.x(0), y); c.lineTo(x, y); c.stroke(); c.setLineDash([]);
    c.strokeStyle = 'rgba(255,255,255,' + (.9 - .7 * pu) + ')'; c.lineWidth = 2; c.beginPath(); c.arc(x, y, 8 + 9 * pu, 0, TAU); c.stroke();
    c.fillStyle = '#e11d48'; c.strokeStyle = '#fff'; c.lineWidth = 2.5; c.beginPath(); c.arc(x, y, 6.5, 0, TAU); c.fill(); c.stroke();
    const K = classify(lab.T, lab.v); pill(c, W, Hh, 'いまここ：' + K.name, x, y - 22 < G.T0 + 8 ? y + 22 : y - 22, 'c', '#fff', W < 520 ? 11 : 12, 'rgba(225,29,72,.92)');
  }

  // ---------- ③ コレクション ----------
  let col = [];
  try { const s = JSON.parse(localStorage.getItem('yk-collection') || '[]'); if (Array.isArray(s)) col = s.filter(x => x && Array.isArray(x.segs) && x.segs.every(g => INFO[g.k] && isFinite(g.a))).slice(-12); } catch (e) { col = []; }
  function saveCol() { try { localStorage.setItem('yk-collection', JSON.stringify(col)); } catch (e) { /* 保存できなくても動かす */ } }
  function renderCol() {
    const el = $('ykCol');
    if (!col.length) { el.innerHTML = '<p class="yk-empty">まだ空っぽです。②で結晶を育てて「📥 コレクションに入れる」をおすと、ここにならびます（12こまで）。</p>'; return; }
    el.innerHTML = col.map((x, i) => `<figure><canvas data-i="${i}" aria-label="${x.name}"></canvas><figcaption>${x.name}<small>${x.label}</small></figcaption></figure>`).join('');
    el.querySelectorAll('canvas').forEach(cv => { const x = col[+cv.dataset.i], [w, h, c] = fit(cv); c.clearRect(0, 0, w, h); drawCrystal(c, { seed: x.seed, segs: x.segs, view: x.view }, w / 2, h / 2, Math.min(w, h) * .46, { rot: .26, glow: 4 }); });
  }
  function keep() {
    if (total(lab.cr) < .05) return false;
    col.push({ seed: lab.cr.seed, segs: lab.cr.segs.map(s => ({ k: s.k, a: +s.a.toFixed(4) })), view: lab.cr.view, name: crName(lab.cr), label: tTxt(lab.T) + '・' + vWord(lab.v) });
    if (col.length > 12) col = col.slice(-12);
    saveCol(); renderCol(); return true;
  }

  // ---------- ④ どうして六角形？（分子） ----------
  const mol = { m: 0, play: false, sites: [], free: [] };
  (function () {
    const N = 2, map = new Map(), S3 = Math.sqrt(3);
    for (let q = -N; q <= N; q++) for (let r = -N; r <= N; r++) { if (Math.abs(q + r) > N) continue; const cx = S3 * (q + r / 2), cy = 1.5 * r; for (let i = 0; i < 6; i++) { const a = (i * 60 + 30) * Math.PI / 180, x = cx + Math.cos(a), y = cy + Math.sin(a), k = Math.round(x * 100) + ',' + Math.round(y * 100); if (!map.has(k)) map.set(k, { x, y, sub: i % 2 }); } }
    mol.sites = [...map.values()].sort((a, b) => (a.x * a.x + a.y * a.y) - (b.x * b.x + b.y * b.y) || Math.atan2(a.y, a.x) - Math.atan2(b.y, b.x));
    mol.sites.forEach((s, i) => { s.from = R0() * TAU; s.spin = R0() * TAU; s.nb = []; });
    mol.sites.forEach((s, i) => mol.sites.forEach((t, j) => { if (j > i && Math.hypot(s.x - t.x, s.y - t.y) < 1.05) { s.nb.push(j); t.nb.push(i); } }));
    for (let i = 0; i < 16; i++) mol.free.push({ x: R0(), y: R0(), vx: (R0() - .5) * .08, vy: (R0() - .5) * .08, rot: R0() * TAU, vr: (R0() - .5) * 2 });
  })();
  // kind 0＝飛んでいる分子／1＝水素2つが面の中の手にのる／2＝水素1つは面の中、もう1つは手前向き（まん中の白い点）
  function drawMolecule(c, x, y, b, rot, alpha, kind) {
    c.globalAlpha = alpha; const hr = b * .15, or = b * .25, hd = b * .34;
    for (const a of (kind === 2 ? [rot] : kind === 1 ? [rot - Math.PI / 3, rot + Math.PI / 3] : [rot - .92, rot + .92])) { c.fillStyle = '#f8fafc'; c.strokeStyle = '#94a3b8'; c.lineWidth = 1; c.beginPath(); c.arc(x + Math.cos(a) * hd, y + Math.sin(a) * hd, hr, 0, TAU); c.fill(); c.stroke(); }
    const g = c.createRadialGradient(x - or * .3, y - or * .3, or * .1, x, y, or); g.addColorStop(0, '#fca5a5'); g.addColorStop(1, '#dc2626'); c.fillStyle = g; c.beginPath(); c.arc(x, y, or, 0, TAU); c.fill();
    if (kind === 2) { c.fillStyle = '#f8fafc'; c.strokeStyle = '#94a3b8'; c.lineWidth = 1; c.beginPath(); c.arc(x, y, hr * .8, 0, TAU); c.fill(); c.stroke(); }
    c.globalAlpha = 1;
  }
  function drawMol(dt) {
    const cv = $('ykMol'), [W, Hh, c] = fit(cv), small = W < 520;
    const g = c.createLinearGradient(0, 0, 0, Hh); g.addColorStop(0, '#071330'); g.addColorStop(1, '#16335f'); c.fillStyle = g; c.fillRect(0, 0, W, Hh);
    const cx = W / 2, cy = Hh * .52, b = Math.min(W, Hh * 1.1) / 11.5, n = mol.sites.length, nf = mol.m * n, done = mol.m >= .999;
    // ただよう水蒸気の分子
    mol.free.forEach(f => { f.x = (f.x + f.vx * dt + 1) % 1; f.y = (f.y + f.vy * dt + 1) % 1; f.rot += f.vr * dt; const dx = f.x * W - cx, dy = f.y * Hh - cy, far = clamp((Math.hypot(dx, dy) - b * 3.2) / (b * 1.5), 0, 1); drawMolecule(c, f.x * W, f.y * Hh, b * .8, f.rot, .55 * far, 0); });
    // 手（水素結合）
    c.lineWidth = Math.max(1.2, b * .07); c.setLineDash([b * .14, b * .12]);
    mol.sites.forEach((s, i) => { const ki = clamp(nf - i, 0, 1); if (ki < 1) return; s.nb.forEach(j => { if (j < i) return; const kj = clamp(nf - j, 0, 1); if (kj < 1) return; const t = mol.sites[j]; c.strokeStyle = done ? 'rgba(125,211,252,.95)' : 'rgba(125,211,252,.6)'; c.beginPath(); c.moveTo(cx + s.x * b, cy + s.y * b); c.lineTo(cx + t.x * b, cy + t.y * b); c.stroke(); }); });
    c.setLineDash([]);
    // 分子
    mol.sites.forEach((s, i) => {
      const k = clamp(nf - i + 1.6, 0, 1.6) / 1.6; if (k <= 0) return; const e = sm(k), far = Math.max(W, Hh) * .62;
      const tx = cx + s.x * b, ty = cy + s.y * b, x = lerp(cx + Math.cos(s.from) * far, tx, e), y = lerp(cy + Math.sin(s.from) * far, ty, e);
      const rot = Math.PI / 2 + (1 - e) * (s.spin + 4);
      drawMolecule(c, x, y, b, rot, .35 + .65 * e, s.sub ? 2 : 1);
      if (k > .9 && k < 1) star(c, tx, ty, b * .5, (1 - k) * 8);
    });
    if (done) { const pu = .5 + .5 * Math.sin(TT * 2.5), rr = b * (2 * Math.sqrt(3) + 1) + b * .45; c.save(); c.translate(cx, cy); c.shadowColor = 'rgba(125,200,255,.9)'; c.shadowBlur = 10 + 8 * pu; c.strokeStyle = 'rgba(255,255,255,' + (.7 + .3 * pu) + ')'; c.lineWidth = 2.5; hexPath(c, rr); c.stroke(); c.restore(); }
    pill(c, W, Hh, '氷を真上から見た図（平らにかいたモデル）', 8, 16, 'l', '#e0f2fe', small ? 10.5 : 12);
    pill(c, W, Hh, done ? '⬡ 六角形の輪がならんだ！ 全体も六角形' : nf < 1 ? '水蒸気の中の水の分子は、ばらばらに飛んでいます' : '水の分子が、決まった角度で手をつないでいきます', cx, Hh - 16, 'c', done ? '#fef08a' : '#fff', small ? 10.5 : 12.5, 'rgba(2,132,199,.9)');
  }
  let molKey = '';
  function molDom() { const n = Math.min(mol.sites.length, Math.floor(mol.m * mol.sites.length + 1e-6)), key = n + '|' + mol.play; if (key === molKey) return; molKey = key; $('ykMV').textContent = n + '／' + mol.sites.length + 'こ'; $('ykMPlay').textContent = mol.play ? '⏸ 止める' : mol.m >= 1 ? '▶ もう一度' : '▶ 分子をくっつける'; }

  // ---------- ループ ----------
  function sim(dt) {
    TT += dt;
    if (trip.play) { trip.p = Math.min(1, trip.p + dt / 24); $('ykP').value = Math.round(trip.p * 1000); if (trip.p >= 1) trip.play = false; }
    simLab(dt);
    if (mol.play) { mol.m = Math.min(1, mol.m + dt / 14); $('ykM').value = Math.round(mol.m * 1000); if (mol.m >= 1) mol.play = false; }
  }
  function drawAll(dt, force) {
    if (force || seen('ykTrip')) tripDom(drawTrip(dt)); else tripDom(tripState(trip.p));
    if (force || seen('ykLab')) drawLab(dt);
    labDom();
    if (force || seen('ykDia')) drawDia();
    if (force || seen('ykMol')) drawMol(dt);
    molDom();
  }
  let lastT = 0;
  function loop(ts) { const dt = Math.min(.05, lastT ? (ts - lastT) / 1000 : .016); lastT = ts; sim(dt); drawAll(dt); requestAnimationFrame(loop); }

  // ---------- 操作 ----------
  $('ykCloud').innerHTML = '<span class="yk-lab">雲の種類</span>' + CLOUDS.map((C, i) => `<button type="button" data-i="${i}">${C.n}</button>`).join('');
  $('ykCloud').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { trip.ci = +b.dataset.i; tripKey = ''; } });
  $('ykTV').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { trip.vap = b.dataset.v; tripKey = ''; } });
  $('ykP').addEventListener('input', e => { trip.play = false; trip.p = +e.target.value / 1000; });
  $('ykPlay').addEventListener('click', () => { if (trip.play) { trip.play = false; return; } if (trip.p >= 1) trip.p = 0; trip.play = true; });
  $('ykRe').addEventListener('click', () => { trip.play = false; trip.p = 0; $('ykP').value = 0; });
  const PRE = [['−2℃ 角板', -2, .25], ['−5℃ 針', -5, .25], ['−5℃ 少なめ 角柱', -5, .05], ['−15℃ 樹枝状', -15, .25], ['−15℃ 少なめ 厚角板', -15, .05], ['−18℃ 扇形', -18, .25], ['−24℃ さや', -24, .25]];
  $('ykPre').innerHTML = '<span class="yk-lab">ためす</span>' + PRE.map(p => `<button type="button" data-t="${p[1]}" data-v="${p[2]}">${p[0]}</button>`).join('');
  $('ykPre').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { if (lab.done && lab.mode === 'pure') { /* できあがった結晶も、その場で形を変える */ } labSet(+b.dataset.t, +b.dataset.v); } });
  $('ykT').addEventListener('input', e => labSet(-e.target.value / 10, lab.v));
  $('ykV').addEventListener('input', e => labSet(lab.T, +e.target.value * .005));
  $('ykMode').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { lab.mode = b.dataset.m; labNew(); } });
  $('ykNew').addEventListener('click', labNew);
  $('ykKeep').addEventListener('click', () => { const b = $('ykKeep'), o = '📥 コレクションに入れる'; b.textContent = keep() ? '✓ 入れました' : 'まだ小さすぎます'; setTimeout(() => b.textContent = o, 1400); });
  $('ykClear').addEventListener('click', () => { col = []; saveCol(); renderCol(); });
  const dia = $('ykDia');
  function diaPick(e) { const r = dia.getBoundingClientRect(), G = diaGeom(r.width, r.height); labSet(G.Ti(e.clientX - r.left), Math.max(.005, G.vi(e.clientY - r.top))); }
  dia.addEventListener('pointerdown', diaPick);
  dia.addEventListener('pointermove', e => { if (e.pointerType === 'mouse' && e.buttons === 1) diaPick(e); });
  $('ykM').addEventListener('input', e => { mol.play = false; mol.m = +e.target.value / 1000; });
  $('ykMPlay').addEventListener('click', () => { if (mol.play) { mol.play = false; return; } if (mol.m >= 1) mol.m = 0; mol.play = true; });
  window.addEventListener('resize', () => { renderCol(); });

  // ---------- シェア ----------
  function shareText() {
    const K = classify(lab.T, lab.v);
    return `❄ 雪の結晶は、気温と水蒸気の量で形が決まる！ ${tTxt(lab.T)}・水蒸気「${vWord(lab.v)}」だと「${K.name}」になりました。雲の中の小さなちりから結晶が育つまでを、シミュレーターで見てみよう。`;
  }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- はじめる ----------
  labSet(-15, .25); renderCol(); drawAll(.016, true);
  requestAnimationFrame(loop);
  window.__t = {
    classify, dw,
    // set(気温℃, 水蒸気 g/m³) または set({T, v, mode, cloud, tripVapor, p, m})
    set(a, b) {
      const o = (a && typeof a === 'object') ? a : { T: a, v: b };
      if (o.mode === 'pure' || o.mode === 'mix') { lab.mode = o.mode; labNew(); }
      if (o.T != null || o.v != null) labSet(o.T != null ? +o.T : lab.T, o.v != null ? +o.v : lab.v);
      if (o.cloud != null) trip.ci = clamp(Math.round(+o.cloud), 0, CLOUDS.length - 1);
      if (o.tripVapor === 'hi' || o.tripVapor === 'lo') trip.vap = o.tripVapor;
      if (o.p != null) { trip.play = false; trip.p = clamp(+o.p, 0, 1); $('ykP').value = Math.round(trip.p * 1000); }
      if (o.m != null) { mol.play = false; mol.m = clamp(+o.m, 0, 1); $('ykM').value = Math.round(mol.m * 1000); }
      tripKey = labKey = molKey = ''; drawAll(.016, true); return this.s;
    },
    shape() { return classify(lab.T, lab.v).name; },
    // grow(秒)：そのぶん結晶を育てる（画面の時間も進む）
    grow(sec) { sec = Math.max(0, +sec || 0); const n = Math.max(1, Math.round(sec * 30)); for (let i = 0; i < n; i++) sim(sec / n); drawAll(sec / n, true); return this.s; },
    reset() { labNew(); drawAll(.016, true); return this.s; },
    keep() { return keep(); },
    trip(p) { return tripState(p == null ? trip.p : p); },
    get s() {
      const K = classify(lab.T, lab.v), S = tripState(trip.p);
      return { T: lab.T, v: lab.v, shape: K.name, key: K.key, fam: K.fam, zone: K.zone, waterSat: +K.waterSat.toFixed(4), ratio: +K.ratio.toFixed(3), above: K.above, mode: lab.mode,
        growth: +Math.min(1, total(lab.cr)).toFixed(3), done: lab.done, crystal: crName(lab.cr), segs: lab.cr.segs.map(s => ({ k: s.k, a: +s.a.toFixed(3) })), view: lab.cr.view, collection: col.length,
        trip: { cloud: S.C.n, vapor: trip.vap, p: +S.p.toFixed(3), h: Math.round(S.h), T: +S.T.toFixed(2), stage: S.stage, now: S.kNow ? INFO[S.kNow].n : null, crystal: crName(S.cr), growth: +S.grown.toFixed(3), play: trip.play },
        mol: { m: mol.m, sites: mol.sites.length, play: mol.play }, time: TT, visible: { ...vis }, share: shareText() };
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
    <p class="yk-note" style="font-weight:400">{esc(NOTE)}</p>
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
    print(f"  水飽和の余り: 最大 {DW_PEAK:.4f}g/m³（{DW_PEAK_T:g}℃）  −5℃ {dw(-5):.4f}  −15℃ {dw(-15):.4f}")
    for t in (-2, -5, -15, -18, -24):
        print(f"  {t}℃  多め({V_HI}) {NAMES[classify(t, V_HI)]} ／ 少なめ({V_LO}) {NAMES[classify(t, V_LO)]}")
