# -*- coding: utf-8 -*-
"""「車は急に止まれない」停止距離シミュレーター（2026-12-04・リクエスト「事故る瞬間を再現して」）
   sims/kuruma-tomarenai/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_kuruma_tomarenai.py
   ショッキングな事故の描写はしない。ぶつかる相手は物（ボール・段ボール箱・パイロン）だけ。"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "kuruma-tomarenai"
NAME = "「車は急に止まれない」停止距離シミュレーター"
CAT = "クルマ・乗り物"
TITLE = "車は急に止まれない｜停止距離シミュレーター｜空走距離・制動距離・ぬれた道・雪道・スマホ運転をくらべる｜シミュラボ"
DESC = ("道に物が飛び出したとき、車は止まれる？ぶつかる？速さ・路面（かわいた道・ぬれた道・雪道・こおった道）・気づくまでの時間・物までの距離を決めて、"
        "空走距離と制動距離をスローモーションで再現するシミュレーター。速さ2倍で制動距離が4倍になること、ぶつかる速さを「ビル何階から落ちるのと同じか」に直す計算もできます。")
OG_T = "「車は急に止まれない」停止距離シミュレーター"
OG_D = "物が飛び出してから、気づく・ブレーキ・止まるまで。止まれるか、ぶつかるかの分かれ目をスローで再現。"
H1 = "「車は急に止まれない」<br>停止距離シミュレーター"
LEAD = ("道にボールや箱が飛び出したとき、車はすぐには止まれません。気づいてブレーキをふむまでに進む距離（空走距離）と、ブレーキがきいてから止まるまでの距離（制動距離）を、"
        "色分けした帯とスローモーションで見てみましょう。速さ・路面・気づくまでの時間を変えると、「止まれる」と「ぶつかる」の分かれ目が分かります。")
NOTE = "💌 このシミュレーターは、リクエスト「事故る瞬間を再現して」から作りました。"

# ---------- 数値（JS と同じ値。表の数字はここで計算して本文に入れる） ----------
G = 9.8                     # 重力加速度 m/s²（国交省の制動停止視距の式と同じ値）
MU_DRY = 0.7                # かわいた道：新潟県警察「速度管理指針」の制動距離の計算に使う摩擦係数
# ぬれた道：国交省「道路構造令の各規定の解説 5 視距」の表（湿潤状態の路面）。走行速度 km/h → 縦すべり摩擦係数 f
WET = [(20, 0.44), (30, 0.44), (36, 0.38), (45, 0.35), (54, 0.33), (68, 0.31), (85, 0.30), (102, 0.29)]
JAF_V = 40                  # JAFユーザーテスト（2017年2月）：時速40kmから急ブレーキ（ABS作動）
SNOW_W = 17.3               # 圧雪路・スタッドレスタイヤの制動距離 m（JAF ニュースリリース 2024-12-23）
SNOW_S = 29.9               # 圧雪路・ノーマル（夏）タイヤの制動距離 m（同上）
ICE_W = 78.5                # 氷盤路・スタッドレスタイヤの制動距離 m（報道記事によるJAFテストの紹介・めやす）
FLOOR = 3.0                 # ビル1階ぶんの高さのめやす m
ROADS = [("dry", "かわいた道", "☀️"), ("wet", "ぬれた道（雨）", "🌧️"), ("snow", "雪道（冬用タイヤ）", "❄️"),
         ("snowS", "雪道（夏タイヤ）", "⚠️"), ("ice", "こおった道（冬用タイヤ）", "🧊")]
REACTS = [("normal", 0.75, "ふつう"), ("old", 1.07, "お年よりの平均"), ("design", 2.5, "道路づくりで見こむ時間"),
          ("phone", 2.75, "スマホを2秒見ていた")]


def mu_of(road, kmh):
    if road == "dry": return MU_DRY
    if road == "wet":
        if kmh <= WET[0][0]: return WET[0][1]
        for (v0, f0), (v1, f1) in zip(WET, WET[1:]):
            if kmh <= v1: return f0 + (f1 - f0) * (kmh - v0) / (v1 - v0)
        return WET[-1][1]
    vt = JAF_V / 3.6
    d = {"snow": SNOW_W, "snowS": SNOW_S, "ice": ICE_W}[road]
    return vt * vt / (2 * G * d)


def calc(kmh, road, react):
    v = kmh / 3.6
    rd = v * react
    bd = v * v / (2 * mu_of(road, kmh) * G)
    return rd, bd, rd + bd


def f1(x): return f"{x:.1f}"


def stop_table():
    th = "<th>速さ</th><th>空走距離<br>（0.75秒）</th><th>制動距離<br>かわいた道</th><th>停止距離<br>かわいた道</th><th>停止距離<br>ぬれた道</th><th>停止距離<br>雪道（冬用）</th><th>停止距離<br>こおった道（冬用）</th>"
    rows = []
    for kmh in range(20, 121, 10):
        rd, bd, sd = calc(kmh, "dry", 0.75)
        rows.append(f"<tr><td><b>時速{kmh}km</b></td><td>{f1(rd)}m</td><td>{f1(bd)}m</td><td><b>{f1(sd)}m</b></td>"
                    f"<td>{f1(calc(kmh, 'wet', 0.75)[2])}m</td><td>{f1(calc(kmh, 'snow', 0.75)[2])}m</td><td>{f1(calc(kmh, 'ice', 0.75)[2])}m</td></tr>")
    return f'<div class="tbl-scroll"><table><thead><tr>{th}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'


def height_table():
    rows = []
    for kmh in (20, 30, 40, 50, 60, 80, 100, 120):
        v = kmh / 3.6
        h = v * v / (2 * G)
        rows.append(f"<tr><td><b>時速{kmh}km</b></td><td>{f1(h)}m</td><td>約{h / FLOOR:.1f}階ぶん</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>ぶつかる速さ</th><th>同じ速さになる高さ</th><th>ビルにすると（1階＝3mのめやす）</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>')


def react_table():
    rows = []
    for k, t, name in REACTS:
        rd, bd, sd = calc(60, "dry", t)
        rows.append(f"<tr><td><b>{name}</b></td><td>{t:g}秒</td><td>{f1(rd)}m</td><td>{f1(sd)}m</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>気づくまで</th><th>時間</th><th>空走距離</th><th>停止距離</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>')


# 本文で使う数字
R60 = calc(60, "dry", 0.75)
R30 = calc(30, "dry", 0.75)
R40 = calc(40, "dry", 0.75)
R50 = calc(50, "dry", 0.75)
R60P = calc(60, "dry", 2.75)
MU_SNOW, MU_SNOWS, MU_ICE = mu_of("snow", 40), mu_of("snowS", 40), mu_of("ice", 40)
ICE_X = MU_DRY / MU_ICE
WET60 = calc(60, "wet", 0.75)
H60 = (60 / 3.6) ** 2 / (2 * G)
V33 = 60 / 3.6 * 2
# 初期条件（時速60km・かわいた道・0.75秒・物まで30m）でぶつかる速さ
_v = 60 / 3.6
IMP0 = (max(0.0, _v * _v - 2 * MU_DRY * G * (30 - R60[0]))) ** .5 * 3.6

FAQ = [
    ("「空走距離」と「制動距離」はどうちがうのですか？",
     "空走距離は、運転する人が危ないと気づいてから、ブレーキがきき始めるまでに車が進む距離です。このあいだ、車はスピードを落とさずに走りつづけます。"
     "制動距離は、ブレーキがきき始めてから車が止まるまでの距離です。2つを足したものを停止距離といいます。"),
    ("速さが2倍になると、止まるまでの距離は何倍になりますか？",
     "空走距離は速さに比例するので2倍、制動距離は速さの2乗に比例するので4倍になります。"
     f"かわいた道で時速30kmなら停止距離は約{f1(R30[2])}m、時速60kmなら約{f1(R60[2])}mです（気づくまで0.75秒、摩擦係数0.7で計算）。"),
    ("雨や雪の日は、どれくらい止まりにくくなりますか？",
     f"このシミュレーターのめやすでは、時速60kmの停止距離は、かわいた道で約{f1(R60[2])}m、ぬれた道で約{f1(WET60[2])}mです。"
     f"雪道（冬用タイヤ）ではタイヤと道の摩擦係数が約{MU_SNOW:.2f}、こおった道（冬用タイヤ）では約{MU_ICE:.2f}まで下がり、制動距離はかわいた道の約{ICE_X:.0f}倍になります。"),
    ("運転中にスマホを見ると、どうして危ないのですか？",
     f"見ているあいだも車は進みつづけるからです。警察庁によると、時速60kmの車は2秒間に約33.3m進みます。"
     f"このシミュレーターで「スマホを2秒見ていた」（気づくまで2.75秒）をえらぶと、時速60kmの停止距離は約{f1(R60P[2])}mになり、ふつう（0.75秒）より約{f1(R60P[2] - R60[2])}m長くなります。"),
    ("歩いている人や自転車の人は、何に気をつければいいですか？",
     "車はすぐには止まれないので、道路にとび出さないこと、止まっている車のかげから出ないこと、ボールを追いかけて道に出ないことが大切です。"
     "雨や雪の日は、車はもっと止まりにくくなります。運転する人から見えにくい夜は、明るい色の服や反射材も役に立ちます。"),
]
REL = [("masatsu-zero", "🧊", "「もしも摩擦がなかったら？」シミュレーター"), ("coaster-energy", "🎢", "ジェットコースターで学ぶエネルギー"),
       ("mizukiri-ishi", "💧", "水切りシミュレーター")]

QUIZ = [
    ("速さを2倍にすると、制動距離（ブレーキがきいてから止まるまで）はおよそ何倍になる？",
     ["2倍", "4倍", "変わらない"], 1,
     "制動距離は「速さの2乗」に比例します。2×2＝4倍です。空走距離のほうは2倍です。"),
    ("時速40km・かわいた道で、物が出てから止まるまで（気づくまで0.75秒）の停止距離は？",
     ["約5m", f"約{R40[2]:.0f}m", "約50m"], 1,
     f"空走距離 約{f1(R40[0])}m＋制動距離 約{f1(R40[1])}m＝約{f1(R40[2])}m です。"),
    ("時速60kmで走りながら、2秒間スマホを見ていたら、そのあいだに何m進む？",
     ["約3m", "約10m", "約33m"], 2,
     "警察庁によると約33.3mです。2秒のあいだ、前を見ないまま、25mプールより長い距離を進みます。"),
    ("このシミュレーターのめやすで、こおった道（冬用タイヤ）の制動距離は、かわいた道の約何倍？",
     ["約2倍", f"約{ICE_X:.0f}倍", "同じ"], 1,
     f"摩擦係数が 0.7 から約{MU_ICE:.2f}に下がるので、制動距離は約{ICE_X:.0f}倍にのびます。"),
    ("歩く人ができる、いちばん大切なことは？",
     ["止まっている車のかげから道に出ない", "車はすぐ止まれるので気にしない", "走ってわたれば大丈夫"], 0,
     "運転する人から見えないところから出ると、気づくのがおくれ、空走距離のぶんだけ車は進んでしまいます。"),
]


def quiz_html():
    out = []
    for i, (q, opts, ans, ex) in enumerate(QUIZ):
        bt = "".join(f'<button type="button" class="opt" data-q="{i}" data-i="{j}">{H.escape(o)}</button>' for j, o in enumerate(opts))
        out.append(f'<div class="q" data-ans="{ans}"><p class="qt"><b>Q{i + 1}</b>{H.escape(q)}</p><div class="opts">{bt}</div>'
                   f'<p class="ktm-qa" hidden><b class="ktm-qr"></b>{H.escape(ex)}</p></div>')
    return '<div class="quiz ktm-quiz" id="ktmQuiz">' + "".join(out) + "</div>"


ARTICLE = f"""
<h2>止まるまでの距離＝空走距離＋制動距離</h2>
<p>道に物が飛び出してから車が止まるまでには、2つの段階があります。</p>
<ul>
<li><b>空走距離（くうそうきょり）</b>：運転する人が「あっ」と気づいて、足をブレーキにふみかえ、ブレーキがきき始めるまでに進む距離。このあいだ、車は<b>同じ速さのまま</b>走りつづけます。シミュレーターでは<b style="color:#b45309">黄色の帯</b>です。</li>
<li><b>制動距離（せいどうきょり）</b>：ブレーキがきき始めてから、車が止まるまでの距離。タイヤと道の摩擦（まさつ）で、少しずつスピードが落ちます。シミュレーターでは<b style="color:#b91c1c">赤の帯</b>です。</li>
</ul>
<p>2つを足したものを<b>停止距離</b>といいます。このシミュレーターでは、次の式で計算しています（速さは「1秒に何m進むか」で表します。時速60kmなら秒速 約16.7m）。</p>
<p style="text-align:center;font-weight:800;font-size:16.5px;line-height:2">空走距離 ＝ 速さ × 気づくまでの時間<br>制動距離 ＝ 速さ × 速さ ÷（2 × 摩擦係数 × 9.8）</p>
<p>9.8 は重力加速度（m/s²）、摩擦係数はタイヤと道のすべりにくさを表す数で、大きいほど早く止まれます。物までの距離より停止距離が長いと、止まりきれずにぶつかります。そのときの速さは「速さ²−2×摩擦係数×9.8×（ブレーキをかけていた距離）」の平方根で求めています。</p>

<h2>速さ別の停止距離（計算値）</h2>
<p>気づくまで0.75秒として計算した、停止距離のめやすです。かわいた道の摩擦係数0.7と0.75秒は、新潟県警察が「走行速度と停止距離」の計算に使っている値と同じです。</p>
{stop_table()}
<p>たとえば時速60km・かわいた道では、空走距離 約{f1(R60[0])}m＋制動距離 約{f1(R60[1])}m＝<b>約{f1(R60[2])}m</b>。教習所の教本や自動車会社の安全運転資料には、気づくまでを約1秒、摩擦係数を少し小さめに見て「時速60kmで44m」とするものもあります。どの数字も「条件をこう決めたら」という計算で、本当の停止距離は車やタイヤ、運転する人によって変わります。</p>

<h2>速さが2倍になると、制動距離は4倍</h2>
<p>空走距離は速さに比例するので、速さが2倍なら2倍です。ところが制動距離は<b>速さの2乗</b>に比例するので、速さが2倍なら4倍、3倍なら9倍になります。かわいた道で時速30kmの制動距離は約{f1(R30[1])}m、時速60kmでは約{f1(R60[1])}m です。</p>
<p>動いている車がもつエネルギー（運動エネルギー）は速さの2乗に比例し、ブレーキはそれを摩擦で熱に変えて止まります。だから、少しスピードを上げただけで、止まるまでの距離は大きくのびます。「くらべる」の「速さを変える」で、帯の長さをくらべてみましょう。</p>

<h2>ぬれた道・雪道・こおった道</h2>
<p>路面がすべりやすいと摩擦係数が小さくなり、制動距離がのびます。このシミュレーターでは、次の値を使っています。</p>
<ul>
<li><b>かわいた道</b>：0.7（新潟県警察「速度管理指針」の計算と同じ値）</li>
<li><b>ぬれた道</b>：0.29〜0.44（速さによって変わる）。国土交通省が道路の見通しの長さを決めるときに使う「湿潤状態の路面」の値です。速いほど小さくなります。時速60kmの停止距離は約{f1(WET60[2])}mです。</li>
<li><b>雪道（冬用タイヤ）</b>：約{MU_SNOW:.2f}。JAFのテストで、圧雪路を時速40kmからスタッドレスタイヤで急ブレーキしたときの制動距離 17.3m から逆算した値です。</li>
<li><b>雪道（夏タイヤ）</b>：約{MU_SNOWS:.2f}。同じテストで、ノーマルタイヤは 29.9m かかりました（スタッドレスの約1.7倍）。雪の日に夏タイヤで走るのは、とても危険です。</li>
<li><b>こおった道（冬用タイヤ）</b>：約{MU_ICE:.2f}。同じテストの氷盤路でスタッドレスタイヤが 78.5m かかったという報道の数字から逆算した<b>めやす</b>です。かわいた道の約{ICE_X:.0f}倍の制動距離になります。</li>
</ul>
<p>雪道・こおった道の値は「時速40kmで1回ずつ測った結果」から出しているので、ほかの速さでも同じ摩擦係数だとして計算しています。</p>

<h2>気づくのがおくれると（わき見・スマホ）</h2>
<p>空走距離は「速さ × 気づくまでの時間」です。気づくのが1秒おくれれば、時速60kmでは約16.7mも長く進みます。</p>
{react_table()}
<ul>
<li><b>ふつう（0.75秒）</b>：停止距離の計算でよく使われる値です。警察庁が委託した調査では、平均の反応時間は若い人で0.70秒、65歳以上の人で1.07秒でした。</li>
<li><b>道路づくりで見こむ時間（2.5秒）</b>：国土交通省は、道路の見通しを決めるとき、判断に1.5秒、ブレーキをふむまでに1.0秒、合わせて2.5秒を見こんでいます。ぼんやりしていたり、つかれていたりすると、気づくまでの時間はのびます。</li>
<li><b>スマホを2秒見ていた（2.75秒）</b>：警察庁は「画面を2秒以上見ると危険を感じる」ことが研究で一致しているとし、時速60kmでは2秒間に約{V33:.1f}m進むと説明しています。このシミュレーターでは、2秒見ていたあとに、ふつうの0.75秒で気づくとして2.75秒にしました。</li>
</ul>

<h2>ぶつかる速さは「高いところから落ちる」のと同じ</h2>
<p>ぶつかるときの速さ v は、高さ h から物を落としたときに地面につく速さと同じだと考えると、h ＝ v² ÷（2 × 9.8）で比べられます。時速60kmは、約{f1(H60)}m（ビルの約{H60 / FLOOR:.0f}階）から落ちたときの速さと同じです。</p>
{height_table()}
<p>ぶつかる速さが半分になると、この高さは4分の1になります。ブレーキが少しでも早くきけば、ぶつかる速さはぐっと小さくなります。</p>

<h2>どうすれば止まれる？（運転する人）</h2>
<ul>
<li><b>スピードを出しすぎない</b>：止まるまでの距離は速さの2乗でのびます。制限速度は、その道で止まれる速さのめやすでもあります。</li>
<li><b>車間距離をとる</b>：前の車が急に止まっても、自分の停止距離のぶんだけ間があれば、止まれます。</li>
<li><b>雨・雪・氷の日はもっとゆっくり</b>：同じ速さでも、止まるまでの距離は何倍にものびます。冬用タイヤやチェーンも大切です。</li>
<li><b>運転中はスマホを見ない</b>：見ているあいだ、車は前を見ないまま進みつづけます。</li>
<li><b>シートベルトをしめる</b>：ぶつかったとき、車が止まっても体は同じ速さで前に進もうとします（慣性）。シートベルトは体を座席にとめておくためのものです。後ろの席でも同じです。</li>
</ul>

<h2>歩く人・自転車の人から見ると</h2>
<p>車は、運転する人が気づいてからも、空走距離と制動距離のぶんだけ進みます。時速40kmの車でも約{f1(R40[2])}m、雨の日はもっと長くかかります。</p>
<ul>
<li><b>道路にとび出さない</b>：ボールが道に転がっても、追いかけて出ないで、車が来ていないかをたしかめましょう。</li>
<li><b>止まっている車のかげから出ない</b>：運転する人から見えないので、気づくのがおくれます。道路交通法でも、車のすぐ前やすぐ後ろを横切ることは禁止されています（横断歩道や信号に従う場合をのぞく）。</li>
<li><b>「車が止まってくれるだろう」と思わない</b>：運転する人が気づいていないこともあります。車が止まったのを見てからわたりましょう。</li>
<li><b>暗いときは明るい服や反射材を</b>：見つけてもらうのが早いほど、車は早くブレーキをかけられます。</li>
</ul>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>ブレーキがきき始めた瞬間から、いつも同じ強さでスピードが落ちるとしています（本当はききはじめに少し時間がかかります）。</li>
<li>ABS（タイヤがロックしないようにするしくみ）、タイヤのすりへり、車の重さ、坂道、空気の抵抗、自動ブレーキは入れていません。</li>
<li>ぬれた道の摩擦係数は道路をつくるときの安全側の値、雪道・こおった道は1回のテスト結果からの逆算で、どれも<b>めやす</b>です。</li>
<li>物にぶつかったあとも、車はそのままブレーキで止まるとしています。物がはじかれる動きは見やすくするための表現で、計算ではありません。ボールや箱、パイロンは見やすいように大きくかいています。</li>
</ul>

<h2>たしかめクイズ</h2>
{quiz_html()}
"""

REFS = [
    "新潟県警察「新潟県警察 速度管理指針」（走行速度と停止距離：空走距離は反応時間等0.75秒、制動距離は摩擦係数0.7で算出／高齢者の平均反応時間1.07秒・若年者0.70秒＝平成23年度警察庁委託調査研究報告書による）https://www.pref.niigata.lg.jp/uploaded/attachment/325068.pdf",
    "国土交通省「道路構造令の各規定の解説 5 視距」（制動停止視距の式、湿潤状態の路面の縦すべり摩擦係数 0.29〜0.44、反応時間2.5秒＝判断1.5秒＋反動1.0秒、g＝9.8m/s²。出典：道路構造令の解説と運用（令和3年3月・日本道路協会））https://www.mlit.go.jp/road/sign/pdf/kouzourei_3-5.pdf",
    "警察庁「やめよう！運転中のスマートフォン・携帯電話等使用」（時速60kmで2秒間に約33.3m進む・画面を2秒以上見ると危険）https://www.npa.go.jp/bureau/traffic/keitai/info.html",
    "JAF ニュースリリース（2024年12月23日）（雪道の制動距離：ノーマルタイヤ29.9m・スタッドレスタイヤ17.3m）https://jaf.or.jp/common/news/2024/20241223-001 ／JAFユーザーテスト「雪道でのノーマルタイヤ」（2017年2月13日実施・時速40kmから急ブレーキ・ABS作動・3回の平均）https://jaf.or.jp/common/safety-drive/car-learning/user-test/snow/normal",
    "くるまのニュース「停止距離は1.7倍!? 夏タイヤでの雪道走行は絶対NG! 凍結路ではまさかの100m超え!?」（上のJAFテストの氷盤路の結果：スタッドレス78.5m・ノーマル105.4m）https://kuruma-news.jp/post/329040 ※JAFのページでは表が画像のため、こおった道の値はめやす",
    "本田技研工業 安全運転普及本部「SJクイズ」2016年SJ4・5月号（乾いた舗装路面での普通自動車の停止距離の目安：時速60kmで44m など）",
    "道路交通法 第13条第1項（車両等の直前・直後の横断の禁止）",
]

STAGE = r"""
<style>
.ktm-tabs{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-bottom:12px}
.ktm-tabs button{border:1.5px solid var(--line);background:#fff;border-radius:12px;padding:10px 4px;font:inherit;font-size:14px;font-weight:800;cursor:pointer;color:var(--ink);line-height:1.3;min-height:48px}
.ktm-tabs button.on{background:#b45309;border-color:#b45309;color:#fff}
.ktm-ctl{background:#fffbeb;border-radius:14px;padding:12px 14px 10px;margin-bottom:12px}
.ktm-ctl[hidden],.ktm-row[hidden]{display:none}
.ktm-row{margin:0 0 10px}
.ktm-row:last-child{margin-bottom:0}
.ktm-row>label,.ktm-lab{display:block;font-weight:800;font-size:14px;margin-bottom:4px}
.ktm-row>label b,.ktm-lab b{font-size:19px;color:#b45309;font-variant-numeric:tabular-nums}
.ktm-row input[type=range]{width:100%;height:34px;accent-color:#b45309;margin:0}
.ktm-seg{display:flex;flex-wrap:wrap;gap:6px}
.ktm-seg button{flex:1 1 auto;border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:9px 10px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink);min-height:44px;line-height:1.25}
.ktm-seg button small{display:block;font-size:11px;font-weight:700;color:var(--ink-2)}
.ktm-seg button.on{background:#92400e;border-color:#92400e;color:#fff}
.ktm-seg button.on small{color:#fde68a}
.article .seo-refs li{overflow-wrap:anywhere}
#ktmWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid var(--line);background:#dbeafe}
#ktmCv{display:block;width:100%;aspect-ratio:16/10;touch-action:pan-y;cursor:pointer}
.ktm-acts{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
.ktm-acts button{flex:1 1 auto;border:1.5px solid #b45309;background:#fff;color:#b45309;border-radius:999px;padding:11px 12px;font:inherit;font-size:14px;font-weight:800;cursor:pointer;white-space:nowrap;min-height:46px}
.ktm-acts button.p{background:#b45309;color:#fff}
.ktm-acts button.g{border-color:var(--line);color:var(--ink-2)}
.ktm-acts button[hidden]{display:none}
.ktm-sum{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:12px}
.ktm-sum div{background:#fffbeb;border-radius:12px;padding:10px 4px;text-align:center;min-width:0}
.ktm-sum div.y{background:#fef3c7}.ktm-sum div.r{background:#fee2e2}
.ktm-sum b{display:block;font-size:19px;color:#78350f;font-variant-numeric:tabular-nums;line-height:1.3}
.ktm-sum span{font-size:11.5px;color:var(--ink-2);font-weight:700;display:block;line-height:1.35}
.ktm-res{font-size:16px;font-weight:800;border-radius:12px;padding:10px 12px;margin:10px 0 0;line-height:1.5;text-align:center}
.ktm-res.ok{background:#dcfce7;color:#14532d}.ktm-res.ng{background:#ffedd5;color:#7c2d12}.ktm-res.nt{background:#f1f5f9;color:#334155}
.ktm-note{font-size:14px;color:var(--ink);background:#f8fafc;border-radius:10px;padding:10px 12px;margin:10px 0 0;font-weight:700;line-height:1.6;min-height:3.2em}
.ktm-from{font-size:13.5px;color:var(--ink);background:#fffbeb;border-radius:10px;padding:9px 12px;margin:10px 0 0}
.ktm-quiz .opt.ok{background:#15803d;border-color:#15803d;color:#fff}
.ktm-quiz .opt.ng{background:#fee2e2;border-color:#fca5a5;color:#7f1d1d}
.ktm-qa{margin:10px 0 0;font-size:14px;line-height:1.7}
.ktm-qa b{margin-right:6px}
.ktm-quiz .opts{grid-template-columns:repeat(auto-fit,minmax(150px,1fr))}
.panel:fullscreen,.panel:-webkit-full-screen{overflow:auto;padding:20px;background:var(--bg,#faf8f3)}
.panel:fullscreen #ktmCv{aspect-ratio:auto;height:62vh}
@media (max-width:640px){#ktmCv{aspect-ratio:4/3.3}.ktm-tabs button{font-size:12.5px;padding:7px 2px 8px}.ktm-tabs button span{display:block;font-size:17px;line-height:1.25}.ktm-sum b{font-size:15.5px}.ktm-seg button{font-size:12px;padding:8px 7px}.ktm-acts button{padding:10px 10px;font-size:13.5px}.ktm-res{font-size:14.5px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <div class="ktm-tabs" id="ktmTabs" role="tablist" aria-label="場面">
      <button type="button" data-s="replay" class="on"><span>🚗</span> 再現する</button>
      <button type="button" data-s="compare"><span>📏</span> くらべる</button>
      <button type="button" data-s="impact"><span>🏢</span> ぶつかる速さ</button>
    </div>

    <div id="ktmWrap">
      <canvas id="ktmCv" aria-label="車が物に近づき、気づいてブレーキをかけて止まるまでのアニメーション"></canvas>
    </div>

    <div class="ktm-acts" id="ktmActs">
      <button type="button" class="p" id="ktmGo" data-sc="replay">▶ スタート</button>
      <button type="button" id="ktmSlow" data-sc="replay impact">🐢 スロー 1/2</button>
      <button type="button" class="g" id="ktmReset" data-sc="replay">↺ もどす</button>
      <button type="button" class="g" id="ktmFs" data-sc="replay compare impact" hidden>⛶ 全画面</button>
    </div>

    <div class="ktm-sum">
      <div class="y" id="ktmB1"><b id="ktmT1">-</b><span id="ktmL1"></span></div>
      <div class="r" id="ktmB2"><b id="ktmT2">-</b><span id="ktmL2"></span></div>
      <div id="ktmB3"><b id="ktmT3">-</b><span id="ktmL3"></span></div>
    </div>
    <p class="ktm-res nt" id="ktmRes"></p>
    <p class="ktm-note" id="ktmNote"></p>

    <div class="ktm-ctl" id="ktmCtl" style="margin-top:12px">
      <div class="ktm-row" data-sc="replay compare"><label for="ktmSpd">🚗 車の速さ 時速 <b id="ktmSpdV">60</b> km</label><input type="range" id="ktmSpd" min="20" max="120" step="5" value="60" aria-label="車の速さ"></div>
      <div class="ktm-row" data-sc="replay compare"><span class="ktm-lab">🛣️ 路面</span><div class="ktm-seg" id="ktmRoad"></div></div>
      <div class="ktm-row" data-sc="replay compare"><span class="ktm-lab">👀 気づいてブレーキをふむまで <b id="ktmRtV">0.75</b> 秒</span><div class="ktm-seg" id="ktmRt"></div>
        <input type="range" id="ktmRtR" min="0.5" max="4" step="0.05" value="0.75" aria-label="気づくまでの時間" style="margin-top:6px"></div>
      <div class="ktm-row" data-sc="replay compare"><label for="ktmDist">📦 物が飛び出す位置 車の前 <b id="ktmDistV">30</b> m</label><input type="range" id="ktmDist" min="5" max="100" step="1" value="30" aria-label="物が飛び出す位置"></div>
      <div class="ktm-row" data-sc="replay"><span class="ktm-lab">飛び出す物</span><div class="ktm-seg" id="ktmObj">
        <button type="button" data-o="ball">⚽ ボール</button><button type="button" data-o="box" class="on">📦 段ボール箱</button><button type="button" data-o="cone">🔺 パイロン</button></div></div>
      <div class="ktm-row" data-sc="compare" hidden><span class="ktm-lab">何をくらべる？</span><div class="ktm-seg" id="ktmCmp">
        <button type="button" data-c="speed" class="on">速さを変える</button><button type="button" data-c="road">路面を変える</button><button type="button" data-c="react">気づく時間を変える</button></div></div>
      <div class="ktm-row" data-sc="impact" hidden><label for="ktmImp">💥 ぶつかる速さ 時速 <b id="ktmImpV">60</b> km</label><input type="range" id="ktmImp" min="5" max="120" step="1" value="60" aria-label="ぶつかる速さ">
        <div class="ktm-seg" style="margin-top:6px"><button type="button" id="ktmUse">🚗「再現する」の結果を使う</button></div></div>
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
  const C = __CONST__;
  const G = C.G;
  const cv = $('ktmCv'), ctx = cv.getContext('2d');
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const ease = t => 1 - Math.pow(1 - clamp(t, 0, 1), 3);
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  const ROADN = {}; C.ROADS.forEach(r => ROADN[r[0]] = r[1]);
  const RKEY = {}; C.REACTS.forEach(r => RKEY[r[0]] = r);
  let W = 0, H = 0, DPR = 1;
  function fit() {
    const r = cv.getBoundingClientRect(), d = Math.min(2, window.devicePixelRatio || 1);
    if (!r.width || !r.height) return false;
    if (Math.abs(r.width - W) > .5 || Math.abs(r.height - H) > .5 || d !== DPR) { W = r.width; H = r.height; DPR = d; cv.width = Math.round(W * d); cv.height = Math.round(H * d); }
    ctx.setTransform(DPR, 0, 0, DPR, 0, 0); return true;
  }

  // ---------- 計算（scripts/gen_kuruma_tomarenai.py の mu_of / calc と同じ） ----------
  function muOf(road, kmh) {
    if (road === 'dry') return C.MU_DRY;
    if (road === 'wet') {
      const T = C.WET; if (kmh <= T[0][0]) return T[0][1];
      for (let i = 1; i < T.length; i++) if (kmh <= T[i][0]) return T[i - 1][1] + (T[i][1] - T[i - 1][1]) * (kmh - T[i - 1][0]) / (T[i][0] - T[i - 1][0]);
      return T[T.length - 1][1];
    }
    const vt = C.JAF_V / 3.6, d = road === 'snow' ? C.SNOW_W : road === 'snowS' ? C.SNOW_S : C.ICE_W;
    return vt * vt / (2 * G * d);
  }
  function calc(kmh, road, react, dist) {
    const v = kmh / 3.6, mu = muOf(road, kmh), a = mu * G, rd = v * react, bd = v * v / (2 * a), sd = rd + bd;
    const hit = sd > dist + 1e-9; let vi = 0, tHit = null;
    if (hit) { if (dist <= rd) { vi = v; tHit = dist / v; } else { vi = Math.sqrt(Math.max(0, v * v - 2 * a * (dist - rd))); tHit = react + (v - vi) / a; } }
    return { kmh, road, react, dist, v, mu, a, reactD: rd, brakeD: bd, stopD: sd, tStop: react + v / a, hit, impactV: vi, impactKmh: vi * 3.6, tHit, gap: dist - sd, heightM: vi * vi / (2 * G) };
  }
  const f1 = x => (Math.round(x * 10) / 10).toFixed(1);
  const fm = x => x >= 1000 ? Math.round(x).toLocaleString() : f1(x);

  // ---------- 状態 ----------
  const S = { tab: 'replay', kmh: 60, road: 'dry', react: 0.75, rkey: 'normal', dist: 30, obj: 'box', slow: .5, cmp: 'speed', imp: 60, t: 0 };
  const LEAD = 1.0;
  let R, cmpT = 0, fallT = 0;
  function res() { return calc(S.kmh, S.road, S.react, S.dist); }
  function resetRun() { R = { st: 'ready', t: -LEAD, r: res(), o: { x: S.dist, v: 0, y: 0, vy: 0, rot: 0, hit: false, ht: 0 }, pitch: 0, doneT: 0 }; }
  resetRun();
  function carX(t) { const r = R.r; if (t <= r.react) return r.v * t; const tau = Math.min(t - r.react, r.v / r.a); return r.v * r.react + r.v * tau - r.a * tau * tau / 2; }
  function carV(t) { const r = R.r; if (t <= r.react) return r.v; return Math.max(0, r.v - r.a * (t - r.react)); }

  function tickRun(dt) {
    if (R.st !== 'run') return;
    R.t += dt; const r = R.r, o = R.o, x = carX(R.t);
    const braking = R.t > r.react && carV(R.t) > 0;
    R.pitch += ((braking ? .035 : 0) - R.pitch) * Math.min(1, 10 * dt);
    if (!o.hit && r.hit && R.t >= r.tHit) {
      o.hit = true; o.ht = 0; const k = S.obj === 'ball' ? 1.35 : S.obj === 'box' ? 1.12 : 1.05;
      o.v = r.impactV * k + .4; o.vy = S.obj === 'ball' ? Math.min(4.5, .25 * r.impactV + 1.2) : S.obj === 'box' ? Math.min(2.2, .1 * r.impactV + .6) : .5;
    }
    if (o.hit) {
      o.ht += dt; const dec = S.obj === 'ball' ? 1.2 : S.obj === 'box' ? 4.5 : 3.5;
      o.v = Math.max(0, o.v - dec * dt); o.x += o.v * dt; const half = S.obj === 'ball' ? .46 : S.obj === 'box' ? .53 : .31; if (o.x < x + half) o.x = x + half;
      o.vy -= G * dt; o.y += o.vy * dt; if (o.y < 0) { o.y = 0; o.vy = Math.abs(o.vy) > .8 ? -o.vy * .45 : 0; }
      if (S.obj === 'ball') o.rot += o.v / .46 * dt; else if (S.obj === 'box') { if (o.v > 1.5 || o.y > 0) o.rot += o.v * 1.1 * dt; else o.rot += ((Math.round(o.rot / (Math.PI / 2)) * Math.PI / 2) - o.rot) * Math.min(1, 8 * dt); }
      else o.rot = Math.min(Math.PI / 2, o.rot + 7 * dt);
    }
    if (R.t > r.tStop && (!o.hit || (o.v === 0 && o.y === 0))) { R.doneT += dt; if (R.doneT > .9) R.st = 'done'; }
  }

  // ---------- 絵の部品 ----------
  function rr(x, y, w, h, r) { r = Math.max(0, Math.min(r, w / 2, h / 2)); ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }
  function arrow(x1, y1, x2, y2, col, lw) {
    const dx = x2 - x1, dy = y2 - y1, d = Math.hypot(dx, dy); if (d < 4) return;
    const ux = dx / d, uy = dy / d, h = Math.min(lw * 3.4, d * .6);
    ctx.save(); ctx.strokeStyle = col; ctx.fillStyle = col; ctx.lineWidth = lw; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2 - ux * h * .8, y2 - uy * h * .8); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(x2, y2); ctx.lineTo(x2 - ux * h - uy * h * .55, y2 - uy * h + ux * h * .55); ctx.lineTo(x2 - ux * h + uy * h * .55, y2 - uy * h - ux * h * .55); ctx.closePath(); ctx.fill(); ctx.restore();
  }
  function label(txt, x, y, col, size, align, bg, weight) {
    ctx.font = `${weight || 800} ${size}px ${FONT}`; ctx.textAlign = align || 'left'; ctx.textBaseline = 'middle';
    const w = ctx.measureText(txt).width;
    if (bg) { const x0 = align === 'center' ? x - w / 2 : align === 'right' ? x - w : x; ctx.fillStyle = bg; rr(x0 - 6, y - size * .8, w + 12, size * 1.6, size * .6); ctx.fill(); }
    ctx.fillStyle = col; ctx.fillText(txt, x, y); return w;
  }
  const tw = (txt, size) => { ctx.font = `800 ${size}px ${FONT}`; return ctx.measureText(txt).width; };
  const fs = () => clamp(W / 52, 10.5, 14.5);
  function pill(txt, kind, y) { const c = { ok: 'rgba(21,128,61,.93)', ng: 'rgba(194,65,12,.93)', y: 'rgba(180,83,9,.93)', r: 'rgba(185,28,28,.93)', n: 'rgba(51,65,85,.88)' }[kind]; label(txt, W - 14, y, '#fff', fs() + 1, 'right', c); }
  const ROADCOL = { dry: [100, 116, 139], wet: [71, 85, 105], snow: [226, 232, 240], snowS: [226, 232, 240], ice: [191, 219, 254] };

  function wheel(x, y, r, a) {
    ctx.fillStyle = '#1f2937'; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill(); ctx.fillStyle = '#e5e7eb'; ctx.beginPath(); ctx.arc(x, y, r * .58, 0, 7); ctx.fill();
    ctx.strokeStyle = '#475569'; ctx.lineWidth = Math.max(1.3, r * .14); ctx.lineCap = 'round';
    for (let i = 0; i < 5; i++) { const t = a + i * Math.PI * 2 / 5; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.cos(t) * r * .55, y + Math.sin(t) * r * .55); ctx.stroke(); }
  }
  function carBody(cx, gy, u, pitch, brake, wa) {
    const r = .34 * u;
    ctx.fillStyle = 'rgba(15,23,42,.22)'; ctx.beginPath(); ctx.ellipse(cx, gy + 2, 2.05 * u, .09 * u, 0, 0, 7); ctx.fill();
    ctx.save(); ctx.translate(cx, gy - r); ctx.rotate(pitch);
    ctx.fillStyle = '#1d4ed8'; ctx.beginPath(); ctx.moveTo(-1.3 * u, -.55 * u); ctx.lineTo(-.9 * u, -1.16 * u); ctx.lineTo(.5 * u, -1.16 * u); ctx.lineTo(1.12 * u, -.55 * u); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#2563eb'; rr(-2 * u, -.62 * u, 4 * u, .72 * u, .2 * u); ctx.fill();
    ctx.fillStyle = '#e0f2fe'; ctx.beginPath(); ctx.moveTo(-1.08 * u, -.62 * u); ctx.lineTo(-.8 * u, -1.06 * u); ctx.lineTo(-.14 * u, -1.06 * u); ctx.lineTo(-.14 * u, -.62 * u); ctx.closePath(); ctx.fill();
    ctx.beginPath(); ctx.moveTo(-.02 * u, -.62 * u); ctx.lineTo(-.02 * u, -1.06 * u); ctx.lineTo(.46 * u, -1.06 * u); ctx.lineTo(.9 * u, -.62 * u); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#fcd9b6'; ctx.beginPath(); ctx.arc(.25 * u, -.82 * u, .13 * u, 0, 7); ctx.fill();
    ctx.fillStyle = '#fde047'; rr(1.8 * u, -.46 * u, .17 * u, .17 * u, .05 * u); ctx.fill();
    if (brake) { ctx.fillStyle = 'rgba(255,60,60,.35)'; ctx.beginPath(); ctx.arc(-1.95 * u, -.38 * u, .3 * u, 0, 7); ctx.fill(); }
    ctx.fillStyle = brake ? '#ff2d2d' : '#7f1d1d'; rr(-2 * u, -.47 * u, .13 * u, .19 * u, .04 * u); ctx.fill();
    ctx.restore();
    wheel(cx - 1.25 * u, gy - r, r, wa); wheel(cx + 1.25 * u, gy - r, r, wa);
  }
  function drawObj(type, cx, by, u, rot, sc) {
    sc = sc || 1;
    if (type === 'ball') {
      const r = .46 * u * sc; ctx.save(); ctx.translate(cx, by - r); ctx.rotate(rot);
      ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fill(); ctx.strokeStyle = '#1f2937'; ctx.lineWidth = Math.max(1.2, r * .08); ctx.stroke();
      ctx.fillStyle = '#1f2937'; const p = (a, rr2, s) => { ctx.beginPath(); for (let i = 0; i < 5; i++) { const t = a + i * Math.PI * 2 / 5; ctx.lineTo(Math.cos(t) * rr2 + Math.cos(a) * s, Math.sin(t) * rr2 + Math.sin(a) * s); } ctx.closePath(); ctx.fill(); };
      p(-Math.PI / 2, r * .3, 0); for (let i = 0; i < 5; i++) { const a = -Math.PI / 2 + Math.PI / 5 + i * Math.PI * 2 / 5; ctx.save(); ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.clip(); p(a, r * .26, r * .85); ctx.restore(); }
      ctx.restore();
    } else if (type === 'box') {
      const w = 1.05 * u * sc, h = .78 * u * sc; ctx.save(); ctx.translate(cx, by - h / 2); ctx.rotate(rot);
      ctx.fillStyle = '#d4a373'; rr(-w / 2, -h / 2, w, h, w * .05); ctx.fill(); ctx.strokeStyle = '#8d6e4a'; ctx.lineWidth = 1.6; ctx.stroke();
      ctx.fillStyle = '#e9c9a0'; ctx.fillRect(-w * .08, -h / 2, w * .16, h); ctx.restore();
    } else {
      const h = .95 * u * sc, b = .62 * u * sc; ctx.save(); ctx.translate(cx + (rot > 0 ? h * .3 * Math.sin(rot) : 0), by); ctx.rotate(rot);
      ctx.fillStyle = '#1f2937'; ctx.fillRect(-b * .6, -h * .08, b * 1.2, h * .08);
      ctx.fillStyle = '#f97316'; ctx.beginPath(); ctx.moveTo(-b / 2, -h * .08); ctx.lineTo(b / 2, -h * .08); ctx.lineTo(b * .09, -h); ctx.lineTo(-b * .09, -h); ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.moveTo(-b * .37, -h * .34); ctx.lineTo(b * .37, -h * .34); ctx.lineTo(b * .3, -h * .48); ctx.lineTo(-b * .3, -h * .48); ctx.closePath(); ctx.fill();
      ctx.beginPath(); ctx.moveTo(-b * .24, -h * .62); ctx.lineTo(b * .24, -h * .62); ctx.lineTo(b * .18, -h * .74); ctx.lineTo(-b * .18, -h * .74); ctx.closePath(); ctx.fill();
      ctx.restore();
    }
  }

  // ---------- 場面1：再現する ----------
  const BLD = [[0, 60, 110, '#c7d2fe'], [70, 46, 150, '#bae6fd'], [125, 70, 90, '#fde68a'], [205, 50, 130, '#fecaca'], [265, 64, 105, '#bbf7d0'], [340, 44, 160, '#ddd6fe'], [392, 66, 80, '#fed7aa']];
  function town(camPx, by, k) {
    const per = 470 * k, off = ((camPx * .3) % per + per) % per;
    for (let b = -1; b <= Math.ceil(W / per) + 1; b++) for (const [x, w, h, c] of BLD) {
      const X = b * per + x * k - off, hh = h * k * 1.15; if (X > W || X + w * k < 0) continue;
      ctx.fillStyle = c; ctx.fillRect(X, by - hh, w * k, hh + 1); ctx.fillStyle = 'rgba(255,255,255,.7)';
      for (let r = 0; r < Math.floor(h * 1.15 / 24); r++) for (let q = 0; q < Math.floor(w / 20); q++) ctx.fillRect(X + (6 + q * 20) * k, by - hh + (9 + r * 24) * k, 9 * k, 12 * k);
    }
  }
  function minimap(r, x, y0, mh) {
    const f = fs(), x0 = 12, x1 = W - 12, lo = -2, hi = Math.max(r.dist, r.stopD) * 1.06 + 3, sx = m => x0 + (m - lo) / (hi - lo) * (x1 - x0);
    ctx.fillStyle = 'rgba(255,255,255,.93)'; rr(6, y0, W - 12, mh, 10); ctx.fill(); ctx.strokeStyle = 'rgba(15,23,42,.12)'; ctx.lineWidth = 1; ctx.stroke();
    const by = y0 + mh * .52, bh = Math.max(9, mh * .2);
    ctx.fillStyle = '#e2e8f0'; ctx.fillRect(sx(lo), by - bh / 2, sx(hi) - sx(lo), bh);
    const a = sx(0), b = sx(r.reactD), c = sx(r.stopD);
    ctx.fillStyle = '#facc15'; ctx.fillRect(a, by - bh / 2, b - a, bh); ctx.fillStyle = '#ef4444'; ctx.fillRect(b, by - bh / 2, c - b, bh);
    const ty = y0 + mh * .2, fz = f - .5;
    const t1 = `空走 ${fm(r.reactD)}m`, t2 = `制動 ${fm(r.brakeD)}m`;
    if (tw(t1, fz) < b - a + 30) label(t1, Math.max(x0 + tw(t1, fz) / 2, (a + b) / 2), ty, '#92400e', fz, 'center');
    if (tw(t2, fz) < c - b + 10) label(t2, Math.min(x1 - tw(t2, fz) / 2, (b + c) / 2), ty, '#b91c1c', fz, 'center');
    const ox = sx(r.dist); ctx.fillStyle = '#0f172a'; ctx.fillRect(ox - 1.5, by - bh, 3, bh * 2);
    ctx.fillStyle = r.hit ? '#ea580c' : '#15803d'; ctx.beginPath(); ctx.moveTo(ox, by - bh - 1); ctx.lineTo(ox - 6, by - bh - 9); ctx.lineTo(ox + 6, by - bh - 9); ctx.closePath(); ctx.fill();
    const ol = `物 ${S.dist}m`; label(ol, clamp(ox, x0 + tw(ol, fz) / 2, x1 - tw(ol, fz) / 2), y0 + mh * .84, '#0f172a', fz, 'center');
    const cx = sx(clamp(x, lo, hi)); ctx.fillStyle = '#1d4ed8'; rr(cx - 9, by - 4, 9, 8, 2); ctx.fill();
    const sl = `止まる ${fm(r.stopD)}m`; if (Math.abs(c - ox) > tw(ol, fz) / 2 + tw(sl, fz) / 2 + 8) label(sl, clamp(c, x0 + tw(sl, fz) / 2, x1 - tw(sl, fz) / 2), y0 + mh * .84, '#b91c1c', fz, 'center');
  }
  function drawReplay() {
    const r = R.r, f = fs(), mh = clamp(H * .16, 46, 66), top = mh + 14, gy = H * .82, VW = W > 600 ? 30 : 22, ppm = W / VW;
    const x = carX(R.t), v = R.st === 'ready' ? r.v : carV(R.t), ox = R.o.hit ? R.o.x : S.dist, camX = Math.min(x - 4.6, Math.max(x - .3 * VW, ox + 1.6 - VW)), X = m => (m - camX) * ppm;
    const g = ctx.createLinearGradient(0, 0, 0, gy); g.addColorStop(0, S.road === 'snow' || S.road === 'snowS' ? '#cbd5e1' : S.road === 'wet' ? '#94a3b8' : '#bfe3ff'); g.addColorStop(1, '#f1f5f9'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    const hy0 = gy - H * .25, hy1 = gy - H * .12;
    town(camX * ppm, hy1 - H * .02, H / 480);
    // へい・植えこみ（物はこのかげから出てくる）
    ctx.fillStyle = '#e7e5e4'; ctx.fillRect(0, hy1 - H * .02, W, H * .05);
    const per = 2.2; for (let m = Math.floor(camX / per) - 1; m * per < camX + VW + per; m++) { const bx = X(m * per); ctx.fillStyle = m % 2 ? '#15803d' : '#16a34a'; ctx.beginPath(); ctx.arc(bx, hy1 - H * .02, per * ppm * .62, Math.PI, 0); ctx.fill(); }
    if (S.road === 'snow' || S.road === 'snowS') { ctx.fillStyle = 'rgba(255,255,255,.85)'; for (let m = Math.floor(camX / per) - 1; m * per < camX + VW + per; m++) { const bx = X(m * per); ctx.beginPath(); ctx.ellipse(bx, hy1 - H * .02 - per * ppm * .5, per * ppm * .45, per * ppm * .14, 0, 0, 7); ctx.fill(); } }
    ctx.fillStyle = '#d6d3d1'; ctx.fillRect(0, hy1 + H * .03, W, gy - H * .085 - hy1 - H * .03);
    // 道路
    const rc = ROADCOL[S.road]; ctx.fillStyle = `rgb(${rc})`; ctx.fillRect(0, gy - H * .085, W, H - gy + H * .085);
    if (S.road === 'wet') { ctx.fillStyle = 'rgba(148,163,184,.35)'; for (let m = Math.floor(camX / 7) - 1; m * 7 < camX + VW + 7; m++) { ctx.beginPath(); ctx.ellipse(X(m * 7 + 2), gy + (H - gy) * .55, 1.6 * ppm, (H - gy) * .1, 0, 0, 7); ctx.fill(); } }
    if (S.road === 'ice') { ctx.strokeStyle = 'rgba(255,255,255,.8)'; ctx.lineWidth = 2; ctx.beginPath(); for (let m = Math.floor(camX / 4) - 1; m * 4 < camX + VW + 4; m++) { const bx = X(m * 4); ctx.moveTo(bx, gy + (H - gy) * .3); ctx.lineTo(bx + 1.2 * ppm, gy + (H - gy) * .3); } ctx.stroke(); }
    const dark = S.road === 'snow' || S.road === 'snowS' || S.road === 'ice';
    ctx.fillStyle = dark ? 'rgba(148,163,184,.8)' : 'rgba(255,255,255,.85)'; for (let m = Math.floor(camX / 6) - 1; m * 6 < camX + VW + 6; m++) ctx.fillRect(X(m * 6), gy - H * .05, 3 * ppm, Math.max(2, H * .008));
    // ものさし
    const stepL = ppm > 18 ? 5 : 10;
    for (let m = Math.floor(camX / 5) * 5; m < camX + VW + 5; m += 5) { const mx = X(m); ctx.fillStyle = dark ? 'rgba(15,23,42,.45)' : 'rgba(255,255,255,.7)'; ctx.fillRect(mx - 1, gy + 1, 2, m % 10 === 0 ? (H - gy) * .2 : (H - gy) * .1); if (m >= 0 && m % stepL === 0) label(m + 'm', mx, H - (H - gy) * .2, dark ? '#334155' : '#fff', clamp((H - gy) * .22, 9.5, 12), 'center'); }
    // 空走（黄）・制動（赤）の帯
    const by = gy + (H - gy) * .3, bh = Math.max(6, (H - gy) * .18);
    if (R.st !== 'ready') {
      const xa = X(0), xb = X(r.reactD), xc = X(r.stopD), xn = X(Math.max(0, x));
      ctx.globalAlpha = .28; ctx.fillStyle = '#facc15'; ctx.fillRect(xa, by, xb - xa, bh); ctx.fillStyle = '#ef4444'; ctx.fillRect(xb, by, xc - xb, bh); ctx.globalAlpha = 1;
      ctx.fillStyle = '#facc15'; ctx.fillRect(xa, by, Math.max(0, Math.min(xn, xb) - xa), bh);
      if (xn > xb) { ctx.fillStyle = '#ef4444'; ctx.fillRect(xb, by, xn - xb, bh); }
      if (R.t > r.react) { ctx.strokeStyle = 'rgba(15,23,42,.35)'; ctx.lineWidth = Math.max(2, ppm * .12); ctx.beginPath(); const s0 = X(r.reactD - 2 - 1.25), s1 = X(x - 2 - 1.25), s2 = X(r.reactD - 2 + 1.25), s3 = X(x - 2 + 1.25); ctx.moveTo(s0, gy + 1); ctx.lineTo(s1, gy + 1); ctx.moveTo(s2, gy + 1); ctx.lineTo(s3, gy + 1); ctx.stroke(); }
      if (xb > 0 && xa < W) label('0m 物が出た', clamp(xa, 50, W - 50), by - bh * .2 - f * .9, '#0f172a', f - 1, 'center', 'rgba(255,255,255,.85)');
    }
    // 物
    const o = R.o, obX = X(o.x);
    if (R.st !== 'ready' && R.t >= 0) {
      const p = ease(R.t / .45), oy = lerp(hy1 - H * .01, gy, p), sc = lerp(.6, 1, p);
      drawObj(S.obj, obX, oy - o.y * ppm, ppm, o.rot, sc);
      if (o.hit && o.ht < .7) { const q = o.ht / .7; ctx.globalAlpha = 1 - q; ctx.fillStyle = '#fde047'; ctx.beginPath(); for (let i = 0; i < 16; i++) { const a = i * Math.PI / 8, rr2 = (i % 2 ? .35 : .8) * ppm * (1 + q); ctx.lineTo(X(r.dist) + Math.cos(a) * rr2, gy - .6 * ppm + Math.sin(a) * rr2); } ctx.closePath(); ctx.fill(); ctx.globalAlpha = 1; label('ポン！', X(r.dist) + 1.1 * ppm, gy - 2.3 * ppm - q * 10, '#9a3412', f + 2, 'center', 'rgba(255,255,255,.85)'); }
      if (R.t < .6) label('！', obX, oy - 1.3 * ppm, '#dc2626', f + 6, 'center');
    } else { ctx.fillStyle = 'rgba(15,23,42,.18)'; label('？', X(S.dist), hy1 - H * .07, 'rgba(15,23,42,.35)', f + 4, 'center'); }
    // 車
    carBody(X(x - 2), gy, ppm, R.pitch, R.st === 'run' && R.t > r.react && v > 0, x / .34);
    // 運転する人のようす
    if (R.st === 'run' && R.t >= 0 && v > 0) {
      const bx = X(x - 1.7), byy = gy - 1.75 * ppm - f;
      let txt, col;
      if (R.t < r.react) { if (S.rkey === 'phone' && R.t < 2) { txt = 'スマホを見ている'; col = '#7c3aed'; } else { txt = '…気づくまで'; col = '#92400e'; } }
      else { txt = '！ブレーキ'; col = '#b91c1c'; }
      label(txt, bx, byy, '#fff', f, 'center', col);
    }
    if (R.st === 'done' || (R.st === 'run' && v === 0)) {
      if (!r.hit) { const xa = X(x), xb = X(r.dist) - .45 * ppm; if (xb - xa > 14) { arrow(xa + 3, gy - .5 * ppm, xb, gy - .5 * ppm, '#15803d', 3); } label(`あと ${f1(r.gap)}m`, (xa + xb) / 2, gy - 1.05 * ppm, '#14532d', f, 'center', 'rgba(255,255,255,.9)'); }
      else if (X(r.dist) > 0 && X(r.dist) < W) label(`ここでぶつかった（時速${Math.round(r.impactKmh)}km）`, clamp(X(r.dist), 110, W - 110), hy0 + f, '#fff', f - .5, 'center', 'rgba(194,65,12,.92)');
    }
    // 文字
    label(`時速 ${Math.round(v * 3.6)} km`, 12, top + f * .9, '#0f172a', f + 3, 'left', 'rgba(255,255,255,.88)');
    label(`物が出てから ${Math.max(0, R.st === 'ready' ? 0 : R.t).toFixed(2)} 秒`, 12, top + f * 3, '#0f172a', f - .5, 'left', 'rgba(255,255,255,.88)', 700);
    if (S.slow < 1 && R.st === 'run') label(`スロー 1/${Math.round(1 / S.slow)}`, 12, top + f * 4.8, '#fff', f - 1.5, 'left', 'rgba(37,99,235,.85)');
    const py = top + f * .9;
    if (R.st === 'ready') pill('▶ スタート（絵をタップ）', 'n', py);
    else if (R.t < 0) pill('走っている…', 'n', py);
    else if (R.t < r.react) pill('気づくまで＝空走', 'y', py);
    else if (r.hit && R.o.hit && v > 0 && R.o.ht < 1.2) pill(`ぶつかった！ 時速${Math.round(r.impactKmh)}km`, 'ng', py);
    else if (v > 0) pill('ブレーキ中＝制動', 'r', py);
    else pill(r.hit ? `止まりきれなかった（時速${Math.round(r.impactKmh)}kmでぶつかった）` : `止まれた！ 物の${f1(r.gap)}m手前`, r.hit ? 'ng' : 'ok', py);
    minimap(r, x, 6, mh);
  }

  // ---------- 場面2：くらべる ----------
  function rows() {
    if (S.cmp === 'speed') return [30, 60, 90, 120].map(k => ({ name: `時速${k}km`, sub: `${ROADN[S.road]}・${S.react}秒`, r: calc(k, S.road, S.react, S.dist) }));
    if (S.cmp === 'road') return C.ROADS.map(rd => ({ name: rd[2] + ' ' + rd[1], sub: `時速${S.kmh}km・${S.react}秒`, r: calc(S.kmh, rd[0], S.react, S.dist) }));
    return C.REACTS.map(q => ({ name: `${q[2]}（${q[1]}秒）`, sub: `時速${S.kmh}km・${ROADN[S.road]}`, r: calc(S.kmh, S.road, q[1], S.dist) }));
  }
  function drawCompare() {
    const f = fs(), L = rows(), p = ease(cmpT / 1.1);
    ctx.fillStyle = '#fffdf7'; ctx.fillRect(0, 0, W, H);
    const title = S.cmp === 'speed' ? `速さを変えると（${ROADN[S.road]}・気づくまで${S.react}秒）` : S.cmp === 'road' ? `路面を変えると（時速${S.kmh}km・気づくまで${S.react}秒）` : `気づくまでの時間を変えると（時速${S.kmh}km・${ROADN[S.road]}）`;
    label(title, 12, f * 1.3, '#0f172a', f + .5, 'left');
    const nw = tw('000.0m', f) + 10, x0 = 12, x1 = W - 12 - nw, top = f * 2.9, bot = H - f * 3.4, rh = (bot - top) / L.length;
    const mx = Math.max(S.dist, ...L.map(q => q.r.stopD)) * 1.04, sx = m => x0 + m / mx * (x1 - x0);
    const step = mx > 400 ? 100 : mx > 160 ? 50 : mx > 70 ? 20 : 10;
    ctx.strokeStyle = '#e7e5e4'; ctx.lineWidth = 1; ctx.beginPath(); for (let m = 0; m <= mx; m += step) { ctx.moveTo(sx(m), top); ctx.lineTo(sx(m), bot); } ctx.stroke();
    for (let m = 0; m <= mx; m += step) label(m + 'm', sx(m), bot + f * .9, '#64748b', f - 1.5, 'center', null, 700);
    const base = L[0].r;
    L.forEach((q, i) => {
      const y = top + rh * i, bh = clamp(rh * .3, 10, 26), byy = y + rh * .5, r = q.r;
      label(q.name, x0, y + rh * .2, '#0f172a', f, 'left');
      const ratio = S.cmp === 'react' ? r.reactD / base.reactD : r.brakeD / base.brakeD, rt = i ? `（${S.cmp === 'react' ? '空走' : '制動'} ×${ratio.toFixed(1)}）` : '';
      const tagW = label(r.hit ? 'ぶつかる' : '止まれる', W - 12, y + rh * .2, '#fff', f - 1.5, 'right', r.hit ? '#c2410c' : '#15803d');
      if (rt) label(rt, x0 + tw(q.name, f) + 6, y + rh * .2, S.cmp === 'react' ? '#92400e' : '#b91c1c', f - 1.5, 'left', null, 700);
      const a = sx(0), b = sx(r.reactD * p), c = sx(r.stopD * p);
      ctx.fillStyle = '#f1f5f9'; rr(a, byy - bh / 2 + bh * .3, x1 - a, bh * .4, 3); ctx.fill();
      ctx.fillStyle = '#facc15'; ctx.fillRect(a, byy - bh / 2 + bh * .25, b - a, bh * .9); ctx.fillStyle = '#ef4444'; ctx.fillRect(b, byy - bh / 2 + bh * .25, c - b, bh * .9);
      ctx.fillStyle = '#1d4ed8'; rr(c - 2, byy - bh / 2 + bh * .1, 4, bh * 1.2, 2); ctx.fill();
      label(fm(r.stopD * p) + 'm', c + 6, byy + bh * .2, '#0f172a', f, 'left');
    });
    ctx.save(); ctx.setLineDash([6, 5]); ctx.strokeStyle = '#0f172a'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(sx(S.dist), top - 4); ctx.lineTo(sx(S.dist), bot); ctx.stroke(); ctx.restore();
    const dl = `物まで${S.dist}m`; label(dl, clamp(sx(S.dist), x0 + 100 + tw(dl, f - 1) / 2, W - tw(dl, f - 1) / 2 - 12), H - f * .7, '#fff', f - 1, 'center', '#0f172a');
    ctx.fillStyle = '#facc15'; ctx.fillRect(x0, H - f * 1.05, 12, 7); label('空走', x0 + 16, H - f * .7, '#334155', f - 2, 'left', null, 700);
    ctx.fillStyle = '#ef4444'; ctx.fillRect(x0 + 48, H - f * 1.05, 12, 7); label('制動', x0 + 64, H - f * .7, '#334155', f - 2, 'left', null, 700);
  }

  // ---------- 場面3：ぶつかる速さ ----------
  function drawImpact() {
    const f = fs(), v = S.imp / 3.6, h = v * v / (2 * G), gy = H * .9, maxH = Math.max(h * 1.18, 16), sc = (gy - H * .12) / maxH;
    const g = ctx.createLinearGradient(0, 0, 0, gy); g.addColorStop(0, '#bfe3ff'); g.addColorStop(1, '#f1f5f9'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = '#a8a29e'; ctx.fillRect(0, gy, W, H - gy);
    const floors = Math.max(5, Math.ceil(h / C.FLOOR) + 1), bx = W * .1, bw = Math.min(W * .3, 220), bt = gy - floors * C.FLOOR * sc;
    ctx.fillStyle = '#cbd5e1'; ctx.fillRect(bx, bt, bw, gy - bt); ctx.strokeStyle = '#94a3b8'; ctx.lineWidth = 1;
    const fh = C.FLOOR * sc, every = fh < 13 ? 5 : fh < 20 ? 2 : 1;
    for (let i = 0; i < floors; i++) {
      const y = gy - (i + 1) * fh; ctx.beginPath(); ctx.moveTo(bx, y); ctx.lineTo(bx + bw, y); ctx.stroke();
      if (fh > 6) { ctx.fillStyle = 'rgba(255,255,255,.75)'; const nwin = Math.max(2, Math.floor(bw / 26)); for (let j = 0; j < nwin; j++) ctx.fillRect(bx + 8 + j * (bw - 16) / nwin, y + fh * .25, (bw - 16) / nwin * .55, fh * .5); }
      if ((i + 1) % every === 0 || i === 0) label(`${i + 1}階`, bx - 4, y + fh / 2, '#475569', clamp(fh * .55, 9, 12), 'right', null, 700);
    }
    const hy = gy - h * sc, ballX = bx + bw + Math.max(26, W * .07);
    ctx.save(); ctx.setLineDash([6, 5]); ctx.strokeStyle = '#c2410c'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(bx, hy); ctx.lineTo(W - 12, hy); ctx.stroke(); ctx.restore();
    label(`高さ ${f1(h)}m（約${(h / C.FLOOR).toFixed(1)}階ぶん）`, W - 12, hy - f * 1.1, '#fff', f, 'right', '#c2410c');
    const tf = Math.sqrt(2 * h / G), tt = fallT % (tf + 1.1), tc = Math.min(tt, tf), yNow = h - G * tc * tc / 2, vNow = G * tc;
    drawObj('ball', ballX, gy - yNow * sc, Math.max(18, sc * 1.4), tc * 4, 1);
    label(`時速 ${Math.round(vNow * 3.6)}km`, ballX + 22, gy - yNow * sc - 12, '#1d4ed8', f, 'left', 'rgba(255,255,255,.85)');
    if (tt >= tf) label('地面につく速さ＝ぶつかる速さ', ballX + 16, gy - 28, '#fff', f - 1, 'left', '#1d4ed8');
    const u = clamp(W / 26, 12, 30), cx = W - 12 - 2.1 * u;
    carBody(cx, gy, u, 0, false, 0);
    { const ct = `時速${S.imp}kmでぶつかる車`, cw = tw(ct, f - .5); label(ct, Math.min(cx, W - 12 - cw / 2), gy - 1.5 * u - f, '#0f172a', f - .5, 'center', 'rgba(255,255,255,.88)'); }
  }

  function draw() {
    if (!fit()) return;
    ctx.clearRect(0, 0, W, H); ctx.globalAlpha = 1; ctx.setLineDash([]);
    if (S.tab === 'replay') drawReplay(); else if (S.tab === 'compare') drawCompare(); else drawImpact();
  }

  // ---------- 数字と説明 ----------
  let uiT = 0;
  function setT(i, v, l) { const b = $('ktmT' + i), s = $('ktmL' + i); if (b.textContent !== v) b.textContent = v; if (s.textContent !== l) s.textContent = l; }
  function setRes(txt, cls) { const e = $('ktmRes'); if (e.textContent !== txt) e.textContent = txt; const c = 'ktm-res ' + cls; if (e.className !== c) e.className = c; }
  function ui(force) {
    const now = performance.now(); if (!force && now - uiT < 110) return; uiT = now;
    let note = '';
    if (S.tab !== 'impact') { $('ktmB1').className = 'y'; $('ktmB2').className = 'r'; $('ktmB3').className = ''; }
    if (S.tab === 'replay') {
      const r = R.r;
      setT(1, fm(r.reactD) + ' m', `空走距離（${r.react}秒）`); setT(2, fm(r.brakeD) + ' m', `制動距離（摩擦係数 ${r.mu.toFixed(2)}）`); setT(3, fm(r.stopD) + ' m', '停止距離（合計）');
      const show = R.st === 'done' || R.st === 'ready';
      if (r.hit) setRes(`${R.st === 'ready' ? '計算では… ' : ''}止まりきれずにぶつかる（そのときの速さ 時速${Math.round(r.impactKmh)}km）`, show || R.o.hit ? 'ng' : 'nt');
      else setRes(`${R.st === 'ready' ? '計算では… ' : ''}物の ${f1(r.gap)}m 手前で止まれる`, show || carV(R.t) === 0 ? 'ok' : 'nt');
      if (R.st === 'ready') note = '「スタート」をおすと、物が飛び出す瞬間から再現します。絵を左右になぞると、物が飛び出す位置を変えられます。';
      else if (R.st === 'run' && R.t < 0) note = '車が走っています。もうすぐ物が飛び出します…';
      else if (R.st === 'run' && R.t < r.react) note = S.rkey === 'phone' && R.t < 2 ? 'スマホを見ているあいだも、車は同じ速さで進みます。まだ物に気づいていません。' : `物が出ました。でも、気づいて足をブレーキにふみかえるまで（${r.react}秒）は、同じ速さのまま進みます（黄色＝空走距離）。`;
      else if (R.st === 'run' && carV(R.t) > 0) note = `ブレーキがききはじめました。タイヤと道の摩擦で、少しずつスピードが落ちます（赤＝制動距離）。`;
      else if (r.hit) {
        const need = (() => { for (let k = S.kmh - 5; k >= 5; k -= 5) if (!calc(k, S.road, S.react, S.dist).hit) return k; return null; })();
        note = r.dist <= r.reactD ? `気づくまでのあいだに、もう物の位置まで進んでしまいました。ブレーキが間に合いません。` : `止まるには ${fm(r.stopD)}m 必要で、物までの ${S.dist}m より長いのでぶつかりました。`;
        if (need) note += ` 同じ条件なら、時速${need}kmまで落とせば止まれます。`;
      } else note = `停止距離 ${fm(r.stopD)}m は、物までの ${S.dist}m より短いので止まれました。速さを上げたり、路面を「ぬれた道」や「こおった道」にしたりすると…？`;
    } else if (S.tab === 'compare') {
      const L = rows(), mn = L.reduce((a, b) => a.r.stopD < b.r.stopD ? a : b), mxr = L.reduce((a, b) => a.r.stopD > b.r.stopD ? a : b);
      setT(1, fm(mn.r.stopD) + ' m', 'いちばん短い：' + mn.name); setT(2, fm(mxr.r.stopD) + ' m', 'いちばん長い：' + mxr.name); setT(3, '×' + (mxr.r.stopD / mn.r.stopD).toFixed(1), '長さのちがい');
      const nh = L.filter(q => q.r.hit).length; setRes(`物まで ${S.dist}m のとき：${L.length - nh}つは止まれる・${nh}つはぶつかる`, nh ? 'ng' : 'ok');
      note = S.cmp === 'speed' ? '赤い帯（制動距離）は、速さが2倍で約4倍、3倍で約9倍、4倍で約16倍にのびます。黄色い帯（空走距離）は速さに比例してのびます。'
        : S.cmp === 'road' ? '同じ速さでも、すべりやすい道ほど赤い帯（制動距離）がのびます。雪道で夏タイヤだと、冬用タイヤの約1.7倍です。'
        : '気づくのがおそいほど、黄色い帯（空走距離）がのびます。このあいだ車はまったくスピードを落としていません。';
    } else {
      const v = S.imp / 3.6, h = v * v / (2 * G);
      $('ktmB1').className = ''; $('ktmB2').className = 'r'; $('ktmB3').className = '';
      setT(1, `時速 ${S.imp} km`, 'ぶつかる速さ'); setT(2, f1(h) + ' m', '同じ速さになる高さ'); setT(3, '約' + (h / C.FLOOR).toFixed(1) + '階', 'ビルにすると（1階＝3m）');
      setRes(`時速${S.imp}kmでぶつかるのは、約${f1(h)}mの高さから落ちるのと同じ速さ`, 'nt');
      note = `高さは速さの2乗に比例します。ぶつかる速さが半分（時速${Math.round(S.imp / 2)}km）なら、高さは4分の1の約${f1(h / 4)}mです。シートベルトは、車が止まっても前に進もうとする体を座席にとめておきます。`;
    }
    if ($('ktmNote').textContent !== note) $('ktmNote').textContent = note;
  }

  // ---------- 操作 ----------
  function segInit() {
    $('ktmRoad').innerHTML = C.ROADS.map(r => `<button type="button" data-r="${r[0]}">${r[2]} ${r[1]}</button>`).join('');
    $('ktmRt').innerHTML = C.REACTS.map(r => `<button type="button" data-k="${r[0]}">${r[2]}<small>${r[1]}秒</small></button>`).join('');
  }
  function syncCtl() {
    $('ktmSpd').value = S.kmh; $('ktmSpdV').textContent = S.kmh; $('ktmDist').value = S.dist; $('ktmDistV').textContent = S.dist;
    $('ktmRtR').value = S.react; $('ktmRtV').textContent = S.react.toFixed(2); $('ktmImp').value = S.imp; $('ktmImpV').textContent = S.imp;
    document.querySelectorAll('#ktmRoad button').forEach(b => b.classList.toggle('on', b.dataset.r === S.road));
    document.querySelectorAll('#ktmRt button').forEach(b => b.classList.toggle('on', b.dataset.k === S.rkey));
    document.querySelectorAll('#ktmObj button').forEach(b => b.classList.toggle('on', b.dataset.o === S.obj));
    document.querySelectorAll('#ktmCmp button').forEach(b => b.classList.toggle('on', b.dataset.c === S.cmp));
    $('ktmSlow').textContent = S.slow >= 1 ? '🐢 スロー：なし' : `🐢 スロー 1/${Math.round(1 / S.slow)}`;
  }
  function changed() { syncCtl(); resetRun(); ui(true); }
  function setScene(s) {
    if (!['replay', 'compare', 'impact'].includes(s)) return; S.tab = s;
    document.querySelectorAll('#ktmTabs button').forEach(b => b.classList.toggle('on', b.dataset.s === s));
    document.querySelectorAll('#ktmCtl .ktm-row, #ktmActs button').forEach(b => { if (b.id === 'ktmFs' && !fsOk) return; b.hidden = !b.dataset.sc.split(' ').includes(s); });
    if (s === 'compare') cmpT = 0; if (s === 'impact') fallT = 0;
    ui(true);
  }
  function start() { resetRun(); R.st = 'run'; ui(true); }
  function setReact(v, key) { S.react = clamp(Math.round(v * 100) / 100, .5, 4); S.rkey = key || (C.REACTS.find(r => Math.abs(r[1] - S.react) < 1e-9) || [''])[0]; }
  $('ktmTabs').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setScene(b.dataset.s); });
  $('ktmSpd').addEventListener('input', () => { S.kmh = +$('ktmSpd').value; cmpT = Math.min(cmpT, .5); changed(); });
  $('ktmDist').addEventListener('input', () => { S.dist = +$('ktmDist').value; changed(); });
  $('ktmRtR').addEventListener('input', () => { setReact(+$('ktmRtR').value); cmpT = Math.min(cmpT, .5); changed(); });
  $('ktmImp').addEventListener('input', () => { S.imp = +$('ktmImp').value; fallT = 0; syncCtl(); ui(true); });
  $('ktmRoad').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; S.road = b.dataset.r; cmpT = 0; changed(); });
  $('ktmRt').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; setReact(RKEY[b.dataset.k][1], b.dataset.k); cmpT = 0; changed(); });
  $('ktmObj').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; S.obj = b.dataset.o; changed(); });
  $('ktmCmp').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; S.cmp = b.dataset.c; cmpT = 0; syncCtl(); ui(true); });
  $('ktmUse').addEventListener('click', () => { const r = res(); S.imp = clamp(Math.round(r.hit ? r.impactKmh : 0), 5, 120); fallT = 0; syncCtl(); ui(true); if (!r.hit) $('ktmNote').textContent = 'いまの条件では止まれる（ぶつからない）ので、5km/h にしました。「再現する」で速さを上げてみましょう。'; });
  $('ktmGo').addEventListener('click', start);
  $('ktmReset').addEventListener('click', () => { resetRun(); ui(true); });
  $('ktmSlow').addEventListener('click', () => { S.slow = S.slow >= 1 ? .5 : S.slow > .3 ? .25 : 1; syncCtl(); });
  // 指でさわる：再現＝タップでスタート・左右になぞると物の位置／くらべる＝タップで切りかえ／ぶつかる速さ＝左右になぞると速さ
  let pd = null;
  cv.addEventListener('pointerdown', e => { pd = { x: e.clientX, y: e.clientY, moved: false, d0: S.dist, i0: S.imp, id: e.pointerId }; });
  cv.addEventListener('pointermove', e => {
    if (!pd || e.pointerId !== pd.id) return; const dx = e.clientX - pd.x, dy = e.clientY - pd.y;
    if (!pd.moved && Math.abs(dx) > 8 && Math.abs(dx) > Math.abs(dy)) { pd.moved = true; try { cv.setPointerCapture(e.pointerId); } catch (_) {} }
    if (!pd.moved) return;
    if (S.tab === 'replay' && R.st !== 'run') { S.dist = clamp(Math.round(pd.d0 + dx * 60 / Math.max(200, W)), 5, 100); changed(); }
    else if (S.tab === 'impact') { S.imp = clamp(Math.round(pd.i0 + dx * 100 / Math.max(200, W)), 5, 120); fallT = 0; syncCtl(); ui(true); }
  });
  const pend = e => { if (!pd || e.pointerId !== pd.id) return; const moved = pd.moved; pd = null; if (moved) return;
    if (S.tab === 'replay') { if (R.st === 'run') { resetRun(); ui(true); } else start(); }
    else if (S.tab === 'compare') { S.cmp = S.cmp === 'speed' ? 'road' : S.cmp === 'road' ? 'react' : 'speed'; cmpT = 0; syncCtl(); ui(true); }
    else fallT = 0; };
  cv.addEventListener('pointerup', pend); cv.addEventListener('pointercancel', () => { pd = null; });
  // 全画面
  const panel = $('resultPanel'), fsReq = panel.requestFullscreen || panel.webkitRequestFullscreen, fsOk = !!fsReq;
  if (fsOk) { $('ktmFs').hidden = false; $('ktmFs').addEventListener('click', () => { const cur = document.fullscreenElement || document.webkitFullscreenElement; if (cur) (document.exitFullscreen || document.webkitExitFullscreen).call(document); else fsReq.call(panel); }); }
  // クイズ
  const qz = $('ktmQuiz');
  if (qz) qz.addEventListener('click', e => { const b = e.target.closest('.opt'); if (!b) return; const q = b.closest('.q'), ans = +q.dataset.ans, i = +b.dataset.i;
    q.querySelectorAll('.opt').forEach(o => { o.classList.remove('ok', 'ng'); }); b.classList.add(i === ans ? 'ok' : 'ng'); if (i !== ans) q.querySelectorAll('.opt')[ans].classList.add('ok');
    const a = q.querySelector('.ktm-qa'); a.hidden = false; a.querySelector('.ktm-qr').textContent = i === ans ? '⭕ 正解！' : '❌ ざんねん。'; });

  // ---------- シェア ----------
  function shareText() {
    const r = res();
    const out = r.hit ? `止まりきれずに時速${Math.round(r.impactKmh)}kmでぶつかりました` : `物の${f1(r.gap)}m手前で止まれました`;
    return `「車は急に止まれない」シミュレーターで、時速${S.kmh}km・${ROADN[S.road]}・気づくまで${S.react}秒・物まで${S.dist}mを再現したら、${out}（停止距離${fm(r.stopD)}m）。`;
  }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { const b = $('copyBtn'), t = b.textContent; try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); b.textContent = 'コピーしました'; } catch (e) { b.textContent = 'コピーできませんでした'; } setTimeout(() => { b.textContent = t; }, 1600); });

  // ---------- 動かす ----------
  function tick(dt) { S.t += dt; tickRun(dt); cmpT += dt; fallT += dt; }
  let tPrev = performance.now();
  function loop(now) {
    const dt = Math.min(.05, (now - tPrev) / 1000); tPrev = now;
    if (dt > 0) { const sd = dt * (S.tab === 'compare' ? 1 : S.slow), n = Math.max(1, Math.round(sd / (1 / 240))); for (let i = 0; i < n; i++) tick(sd / n); }
    draw(); ui(); requestAnimationFrame(loop);
  }
  segInit(); syncCtl(); setScene('replay');
  requestAnimationFrame(loop);
  window.__t = {
    calc(kmh, road, react, dist) { if (typeof react === 'string') react = RKEY[react][1]; return calc(kmh, road || 'dry', react == null ? .75 : react, dist == null ? 30 : dist); },
    set(o) {
      o = o || {};
      if (o.tab != null) setScene(o.tab);
      if (o.speed != null) S.kmh = clamp(Math.round(o.speed), 20, 120);
      if (o.road != null && ROADN[o.road]) S.road = o.road;
      if (o.react != null) { if (typeof o.react === 'string') setReact(RKEY[o.react][1], o.react); else setReact(o.react); }
      if (o.dist != null) S.dist = clamp(Math.round(o.dist), 5, 100);
      if (o.obj != null) S.obj = o.obj;
      if (o.slow != null) S.slow = o.slow;
      if (o.cmp != null) { S.cmp = o.cmp; cmpT = 0; }
      if (o.impact != null) { S.imp = clamp(Math.round(o.impact), 5, 120); fallT = 0; }
      syncCtl(); resetRun(); if (o.start) R.st = 'run';
      draw(); ui(true); return this.s;
    },
    step(sec) { const n = Math.max(1, Math.round(sec * 240)); for (let i = 0; i < n; i++) tick(sec / n); draw(); ui(true); return this.s; },
    act(a) { if (a === 'start') start(); else if (a === 'reset') { resetRun(); ui(true); } draw(); return this.s; },
    get s() { const r = R.r; return { tab: S.tab, speed: S.kmh, road: S.road, react: S.react, rkey: S.rkey, dist: S.dist, obj: S.obj, slow: S.slow, cmp: S.cmp, impact: S.imp, W, H,
      run: { st: R.st, t: R.t, x: carX(R.t), v: carV(R.t), objHit: R.o.hit, objX: R.o.x }, result: r }; }
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


def js():
    const = {"G": G, "MU_DRY": MU_DRY, "WET": WET, "JAF_V": JAF_V, "SNOW_W": SNOW_W, "SNOW_S": SNOW_S, "ICE_W": ICE_W,
             "FLOOR": FLOOR, "ROADS": ROADS, "REACTS": REACTS}
    return JS.replace("__CONST__", json.dumps(const, ensure_ascii=False))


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
    <p class="ktm-from">{esc(NOTE)}</p>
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

<script>{js()}</script>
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
    for kmh in (30, 40, 60, 100):
        print(kmh, [f1(x) for x in calc(kmh, "dry", 0.75)], "wet", f1(calc(kmh, "wet", 0.75)[2]))
    print("mu snow/snowS/ice", round(MU_SNOW, 3), round(MU_SNOWS, 3), round(MU_ICE, 3), "ice x", round(ICE_X, 2), "IMP0", round(IMP0, 1))
