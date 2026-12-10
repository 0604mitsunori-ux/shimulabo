# -*- coding: utf-8 -*-
"""津波の強さシミュレーター（2026-12-10・リクエスト「津波の強さ」受付番号 c3359dc05c）
   sims/tsunami-tsuyosa/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_tsunami_tsuyosa.py
   ① 陸に上がった津波：浸水の深さと流れの速さで、人・車・木造の家・鉄筋の建物はどうなる？（抗力 F=1/2 ρ Cd A v²）
   ② ふつうの波と津波（波長・周期） ③ 高い所へ逃げる（間に合う？） ④ 警報・注意報と津波フラッグ
   ※ sims/tsunami-kishi（沖から岸で高くなるわけ）とは主役を分けている。こちらは「陸に上がったあとの力」"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "tsunami-tsuyosa"
NAME = "津波の強さシミュレーター"
CAT = "ふしぎ・現象"
TITLE = "津波の強さシミュレーター｜深さ30cm・50cm・1m・2mで人・車・家はどうなる？流れの力を計算・逃げる時間もたしかめる｜シミュラボ"
DESC = ("陸に上がった津波の「強さ」をたしかめるシミュレーター。浸水の深さと流れの速さを変えると、人が立っていられなくなる・車が流される・木造の家がこわれる、が順に起きるようすをアニメーションで見られます。"
        "水が押す力を抗力の式で計算し、ふつうの波とのちがい、高い所へ逃げる時間、津波警報・津波フラッグまで、気象庁・内閣府・国土交通省の資料をもとに学べます。")
OG_T = "津波の強さシミュレーター｜深さ50cmでも、なぜ人や車が流される？"
OG_D = "浸水の深さと流れの速さを変えて、町に津波を流してみよう。人・車・木造の家・鉄筋の建物はどうなる？ 水が押す力の計算と、高い所へ逃げる時間もたしかめられます。"
H1 = "津波の強さシミュレーター<br>同じ深さでも、なぜ人や家を押し流す？"
LEAD = ("津波は、ひざ下ほどの深さでも人を流し、2mになると木造の家を全面的にこわします。浸水の深さと流れの速さを変えて、町に津波を流してみましょう。"
        "水が押す力の計算、ふつうの波とのちがい、高い所へ逃げる時間もたしかめられます。")
NOTE = ("💌 このシミュレーターは、「津波の強さ」というリクエストにこたえて作りました。"
        "深さと被害のめやすは気象庁・内閣府・国土交通省の資料、水が押す力は抗力の式をもとにしています。"
        "人の体の大きさなど、このページで決めた値は「設定（めやす）」です。学習用のモデルで、実際の津波の予測ではありません。")

# ---------- 定数（JS と同じ値。本文の数字はここで計算して入れる） ----------
G0 = 9.80665
RHO = 1025.0     # 海水の密度 kg/m3（一般的な海水の値・設定）
CD = 1.2         # 人の体の抗力係数（円柱に近い形の値・設定）
BW = 0.35        # 体のはば m（設定）
HT = 1.6         # 身長 m（設定）
MASS = 50.0      # 体重 kg（設定）
MU = 0.5         # くつと地面のまさつ係数（設定）
FD = 0.15        # ふんばる足の長さ（たおれにくさ）m（設定）
CAR_H = 0.5      # 車が流されるほどの力になる深さ m（内閣府 広報誌「ぼうさい」）
H1_ = 1.0        # 木造家屋 部分的破壊（気象庁「津波波高と被害程度」）
H2_ = 2.0        # 木造家屋 全面破壊（同上）
P_JS = {"rho": RHO, "cd": CD, "bw": BW, "ht": HT, "m": MASS, "mu": MU, "fd": FD, "carH": CAR_H, "h1": H1_, "h2": H2_}
DV = ([round(i * 0.05, 2) for i in range(0, 21)] + [round(1 + i * 0.1, 1) for i in range(1, 21)] + [3 + i * 0.5 for i in range(1, 19)])  # 深さスライダーの値 0〜12m


def person(h, v):
    """人にかかる力（N）と、ふんばれる限界に対する割合。JS の calc と同じ式"""
    hs = min(h, HT)
    F = 0.5 * RHO * CD * BW * hs * v * v
    B = RHO * G0 * (MASS / 1000.0) * min(h / HT, 1.0)
    N = max(MASS * G0 - B, 0.0)
    if h <= 0: return 0.0, 0.0
    if N <= 0: return F, float("inf")
    return F, max(F / (MU * N), F * hs / 2 / (N * FD))


def vlong(h): return math.sqrt(G0 * h)


def solve(target):
    lo, hi = 0.0, 1.5
    for _ in range(60):
        mid = (lo + hi) / 2
        if person(mid, vlong(mid))[1] >= target: hi = mid
        else: lo = mid
    return hi


H_HALF, H_FULL = solve(0.5), solve(1.0)


def kg(F): return F / G0
def n0(v): return f"{v:,.0f}"


def force_table():
    rows = ""
    for h in (0.2, 0.3, 0.5, 1.0, 2.0):
        v = vlong(h); F, r = person(h, v)
        st = "立っていられない" if r >= 1 else ("ふんばらないと立っていられない" if r >= 0.5 else "立っていられる（安全という意味ではありません）")
        rows += (f"<tr><td><b>{h:g}m</b></td><td>秒速{v:.1f}m（時速{v * 3.6:.0f}km）</td><td>約{n0(F)}N</td><td>約{n0(kg(F))}kg</td><td>{st}</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>浸水の深さ</th><th>流れの速さ √(g×深さ)</th><th>人にかかる力（計算値）</th><th>何kgの物に押されるのと同じか</th><th>このページのモデルでは</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def speed_table():
    rows = "".join(f"<tr><td><b>{d:,}m</b></td><td>時速{math.sqrt(G0 * d) * 3.6:,.0f}km</td><td>時速{j}km</td></tr>"
                   for d, j in ((5000, "800"), (500, "250"), (100, "110"), (10, "36")))
    return ('<div class="tbl-scroll"><table><thead><tr><th>海の深さ</th><th>√(g×深さ) の計算値</th><th>気象庁の資料の値</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


DMG = [
    ("0.2〜0.3m", "人は速い流れに巻きこまれるおそれがあり、たいへん危険。0.2m以上が予想されると津波注意報が出る。", "気象庁「津波について」（津波の高さ）"),
    ("0.3m以上", "被害の想定では、津波に巻きこまれた人に亡くなる人が出はじめる、と仮定している。", "内閣府「南海トラフ巨大地震の被害想定項目及び手法の概要」（浸水深）"),
    ("0.5m", "車が流されるほどの力がある。船や木材などの漂流物がぶつかって被害が出ることがある。", "内閣府 広報誌「ぼうさい」／気象庁「津波について」"),
    ("0.5mをこえる", "建物の「半壊」が増えはじめる（東日本大震災の調査）。", "内閣府 同上（国土交通省の調査をもとにした記述）"),
    ("1m", "木造の家が部分的にこわれはじめる。被害の想定では、津波に巻きこまれた人のすべてが亡くなる、と仮定している。", "気象庁「津波波高と被害程度」／内閣府 同上"),
    ("2m", "木造の家が全面的にこわれる。東日本大震災の調査でも、2m前後をさかいに「全壊」の割合が大きく変わった。", "気象庁 同上／国土交通省「東日本大震災による被災現況調査結果について（第1次報告）」"),
    ("4m〜8mのあいだ", "鉄筋コンクリートのビルが「持ちこたえる」と書かれているのは、表のめもりで4mと8mのあいだまで。石造の家は8mの少し手前から全面破壊。", "気象庁「津波波高と被害程度」"),
    ("16m〜32mのあいだ", "鉄筋コンクリートのビルも全面破壊と書かれている。", "気象庁 同上"),
]


def dmg_table():
    rows = "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in DMG)
    return ('<div class="tbl-scroll"><table><thead><tr><th>深さ（高さ）</th><th>起きること</th><th>もとにした資料</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


WARN = [
    ("大津波警報", "#7e22ce", "#fff", "3mをこえる", "5m・10m・10m超", "巨大",
     "木造の家が全壊・流失し、人は津波の流れに巻きこまれる。沿岸部や川ぞいにいる人は、ただちに高台や避難ビルなど安全な場所へ避難する。"),
    ("津波警報", "#dc2626", "#fff", "1mをこえ、3m以下", "3m", "高い",
     "標高の低い所では津波がおそい、浸水の被害が出る。人は津波の流れに巻きこまれる。沿岸部や川ぞいにいる人は、ただちに高台や避難ビルなど安全な場所へ避難する。"),
    ("津波注意報", "#facc15", "#422006", "0.2m以上、1m以下", "1m", "（表記しない）",
     "海の中では、人は速い流れに巻きこまれる。養殖いかだが流され、小さな船がひっくり返る。海の中にいる人は、ただちに海から上がって、海岸からはなれる。"),
]


def warn_table():
    rows = "".join(f'<tr><td><b style="display:inline-block;border-radius:8px;padding:3px 8px;background:{bg};color:{fg};white-space:nowrap">{n}</b></td>'
                   f"<td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>" for n, bg, fg, a, b, c, d in WARN)
    return ('<div class="tbl-scroll"><table><thead><tr><th>種類</th><th>予想される津波の高さ（高い所で）</th><th>数字での発表</th><th>巨大地震のときの発表</th><th>想定される被害と、とるべき行動</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


WALK = [("健常者・平らな道", 0.76, "2.72"), ("健常者・全体の平均", 0.68, "2.43"), ("健常者・坂道", 0.48, "1.73"),
        ("支えが必要な人といっしょ・平らな道", 0.53, "1.89"), ("支えが必要な人といっしょ・坂道", 0.33, "1.20")]


def walk_table():
    rows = "".join(f"<tr><td><b>{n}</b></td><td>秒速{v}m</td><td>時速{k}km</td><td>約{v * 60 * 10:,.0f}m</td></tr>" for n, v, k in WALK)
    return ('<div class="tbl-scroll"><table><thead><tr><th>避難する人</th><th colspan="2">避難の速さ（内閣府の想定）</th><th>10分で進める道のり（計算値）</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


F05, R05 = person(0.5, vlong(0.5))
F03, R03 = person(0.3, vlong(0.3))
WALL1 = RHO * 1.0 * vlong(1.0) ** 2   # はば1mのかべ・深さ1m・√(gh)
WALL2 = RHO * 2.0 * vlong(2.0) ** 2

FAQ = [
    ("同じ高さでも、ふつうの波より津波のほうが強いのはなぜですか？",
     "波の長さ（波長）と、1回の波が続く時間（周期）がまったくちがうからです。気象庁によると、ふつうの波（波浪）の波長は数m〜数百mほど、津波の波長は数km〜数百kmです。"
     "ふつうの波は数秒おしてすぐ引きますが、津波は海の底から水面までの水全体が動き、何分ものあいだ水のかたまりがおし寄せ続けます。だから、陸のおくまで流れこみ、人や車や家をおし流します。"),
    ("津波は、何cmから危険ですか？",
     "気象庁は「高さ0.2〜0.3mほどの津波でも、人は速い流れに巻きこまれてしまうおそれがあり、たいへん危険」と説明していて、0.2m以上が予想されると津波注意報を出します。"
     "内閣府の広報誌には「地面からの高さ50cmの津波でも、車が流されるほどの力を持っている」と書かれています。「50cmなら大丈夫」ではありません。"),
    ("深さ1m、2mの津波で、家はどうなりますか？",
     "気象庁の「津波波高と被害程度」の表では、木造の家は浸水1mほどから部分的にこわれはじめ、2mで全面的にこわれます。"
     "国土交通省が東日本大震災の浸水区域を調べた結果でも、浸水の深さ2m前後をさかいに、建物が全壊となる割合が大きく変わりました。"),
    ("水が押す力は、どうやって計算しているのですか？",
     "流れの中の物にかかる力（抗力）の式 F ＝ 1/2 × ρ × Cd × A × v² を使っています。ρは海水の密度、Cdは形で決まる係数、Aは流れを受ける面積（体のはば×水につかった高さ）、vは流れの速さです。"
     f"このページの設定（体のはば{BW}m、Cd＝{CD}、海水の密度{RHO:,.0f}kg/m³）では、深さ0.5m・秒速{vlong(0.5):.1f}mの流れで約{n0(F05)}N、約{n0(kg(F05))}kgの物に押されるのと同じ力になります。"
     "力は速さの2乗に比例するので、速さが2倍になると力は4倍です。"),
    ("津波の前には、かならず海の水が引きますか？",
     "いいえ。気象庁は「津波は引き波で始まるとは限らない」と説明しています。海の水が引かずに、いきなり大きな波がおし寄せることもあります。"
     "「水が引いてから逃げればよい」と考えるのは危険です。強いゆれや、弱くても長いゆれを感じたら、すぐに避難を始めます。"),
    ("最初の波がいちばん大きいのですか？",
     "そうとは限りません。気象庁は「最初の波が一番大きいとは限らず、後で来る津波のほうが高くなることもある」と説明しています。"
     "津波は長い時間くり返しおそってくるので、津波警報・注意報が解除されるまで、安全な場所からはなれてはいけません。"),
    ("津波フラッグとは何ですか？",
     "大津波警報・津波警報・津波注意報が出たことを知らせる、赤と白の格子もようの旗です。長方形を4つに分けたデザインで、令和2年（2020年）6月から海水浴場などで使われています。"
     "波の音や風で音が聞こえにくい人、耳の不自由な人にも、目で見て伝えられます。海で見かけたら、すぐに海から上がって避難します。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "学習用のかんたんなモデルで、実際の津波の予測ではありません。車と建物のようすは、気象庁などの資料に書かれた「深さのめやす」だけで決めています。"
     "人については、このページで決めた体の大きさ・まさつ（設定）を使って力のつり合いを計算しています。本当の津波では、地形、建物のならび、漂流物などで結果は大きく変わります。"
     "実際の避難は、住んでいる市区町村のハザードマップと、気象庁の情報にしたがってください。"),
]
REL = [("tsunami-kishi", "🌊", "津波はなぜ岸で高くなる？シミュレーター"), ("jishin-yure-shindo", "🏠", "地震のゆれシミュレーター（震度0〜7）"),
       ("kaibatsu-check", "⛰️", "うちの海抜チェッカー"), ("hinan-crowd", "🚪", "群衆避難シミュレーター"),
       ("jishin-live", "📡", "今日の地震・最新の地震情報ライブ"), ("plate-ugoki", "🗾", "プレートの動きと地震・火山のシミュレーター"),
       ("jishin-ha", "〰️", "P波・S波と初期微動のシミュレーター"), ("taifuu-shikumi", "🌀", "台風のしくみシミュレーター")]

QUIZ = [
    ("問1　木造の家が「全面破壊」になると気象庁の表に書かれているのは、浸水の深さが何mのとき？",
     "<b>2m</b>。1mほどから部分的にこわれはじめ、2mで全面破壊にいたります。①で深さを1m、2mにしてたしかめてみましょう。"),
    ("問2　流れの速さが2倍になると、水が押す力は何倍になる？",
     "<b>4倍</b>。抗力の式 F ＝ 1/2 ρ Cd A v² では、力は速さの2乗に比例します。3倍なら9倍です。"),
    ("問3　ふつうの波と津波で、大きくちがうのは「高さ」？ それとも「波の長さと続く時間」？",
     "<b>波の長さ（波長）と続く時間（周期）</b>。ふつうの波の波長は数m〜数百m、津波は数km〜数百km。津波は何分ものあいだ、水のかたまりがおし寄せ続けます。"),
    ("問4　海の近くで強いゆれを感じた。津波警報はまだ出ていない。どうする？",
     "<b>すぐに高い所へ避難する</b>。震源が陸に近いと、警報が津波に間に合わないことがあります（気象庁）。「遠く」よりも「高く」です。"),
    ("問5　津波の第1波が小さかった。もう家にもどってよい？",
     "<b>もどってはいけない</b>。後から来る波のほうが高くなることがあります。津波警報・注意報が解除されるまで、避難を続けます。"),
]

ARTICLE = f"""
<h2>このシミュレーターのしくみ</h2>
<p>「<a href="../tsunami-kishi/">津波はなぜ岸で高くなる？シミュレーター</a>」は、沖から岸までの「高さの変化」を見るものでした。このページの主役は、<b>陸に上がったあとの津波の強さ</b>です。</p>
<ul>
<li><b>①</b>：浸水の深さ（0〜12m）と流れの速さを変えて、町の断面に津波を流します。車と建物のようすは、下の表の「深さのめやす」（気象庁・内閣府）で決めています。人は、水が押す力とふんばる力のつり合い（設定）で判定します。</li>
<li><b>②</b>：同じ高さ1mの「ふつうの波」と「津波」を、同じ時間の流れでならべて動かします。</li>
<li><b>③</b>：高台や津波避難ビルまでの道のり、歩く速さ、出発までの時間を入れて、津波がとどく前に着けるかをたしかめます。</li>
<li><b>④</b>：津波警報・注意報のちがいと、津波フラッグをまとめています。</li>
</ul>

<h2>深さと被害のめやす（公的な資料から）</h2>
<p>気象庁・内閣府・国土交通省の資料に書かれている数字だけをならべました。気象庁の表の「津波波高」は、家など陸の上にあるものについては「地面からはかった浸水の深さ」です。</p>
{dmg_table()}
<p>気象庁は、この表について「津波の高さと被害の関係の、いちおうのめやす」と説明しています。同じ深さでも、流れの速さや漂流物、建物のつくりで被害は変わります。内閣府の「亡くなる人」の数字は、被害の大きさを見つもるために決めた<b>仮定</b>で、「浸水30cm以上で亡くなる人が出はじめ、1mでは巻きこまれた人のすべてが亡くなる」としています。</p>

<h2>なぜ、ふつうの波とちがうのか（波長と周期）</h2>
<p>風で起きるふつうの波（波浪）は、海面の近くの水だけが動きます。津波は、地震などで海の底が上下に動き、<b>海の底から水面までの水全体</b>が動いて起きます（気象庁）。</p>
<ul>
<li><b>波長</b>（波の山から次の山までの長さ）：ふつうの波は数m〜数百mほど。津波は数km〜数百km（気象庁）。</li>
<li><b>周期</b>（山が来てから次の山が来るまでの時間）：ふつうの波は長いものでも数十秒ほど。津波は数十分にもなる（石垣島地方気象台の資料）。</li>
</ul>
<p>周期が長いと、「おし」が長い時間続きます。そのため津波は陸のおくまで入りこみ、川を数kmもさかのぼることがあります。引くときも長い時間続くので、さらわれると沖まで流されます（同資料）。ふつうの波は「打ちつけて、すぐ引く」、津波は「水のかたまりが、流れになっておし寄せ続ける」と考えるとわかりやすいでしょう。</p>

<h2>水が押す力を計算する（抗力の式）</h2>
<p>流れの中に立つ物には、流れの向きに<b>抗力</b>という力がかかります。</p>
<p style="text-align:center;font-weight:800;font-size:1.1em">F ＝ 1/2 × ρ × Cd × A × v²</p>
<ul>
<li>ρ（ロー）：水の密度。海水は約{RHO:,.0f}kg/m³（設定。1m³で約1トン）。水は空気よりずっと重いので、同じ速さでも風よりはるかに大きな力になります。</li>
<li>Cd：形で決まる係数（抗力係数）。人の体は円柱に近い形として {CD}（設定）。</li>
<li>A：流れを受ける面積。体のはば{BW}m（設定）× 水につかっている高さ。</li>
<li>v：流れの速さ。<b>力は速さの2乗に比例</b>します。</li>
</ul>
<p>たとえば深さ0.5m、流れが秒速{vlong(0.5):.2f}mのとき、F ＝ 0.5 × {RHO:,.0f} × {CD} ×（{BW} × 0.5）× {vlong(0.5):.2f}² ＝ 約{n0(F05)}N。地球の重力（1kgあたり約9.8N）でわると、<b>約{n0(kg(F05))}kgの物に横から押され続けるのと同じ</b>です。</p>
{force_table()}
<p>流れの速さは、<b>√(g × 深さ)</b>（gは重力の加速度 9.8m/秒²）をめやすにしました。これは、波長がとても長い波（長波）が進む速さの式です。陸に上がった津波の本当の速さは、地形や建物で変わるので、①では速さを自分で変えることもできます。</p>
<p><b>人が立っていられるかの判定（このページの設定）</b>：身長{HT}m・体重{MASS:.0f}kgの人が、流れに向かって立っているとします。水につかると浮力で体が軽くなり、足のふんばり（まさつ係数{MU}）が弱くなります。水が押す力が、ふんばれる力の半分をこえたら「ふんばらないと立っていられない」、ふんばれる力をこえたら「立っていられない」としました。流れの速さを√(g×深さ)にすると、深さ約{H_HALF:.2f}mで「ふんばらないと立っていられない」、約{H_FULL:.2f}mで「立っていられない」になります。気象庁の「0.2〜0.3mでも危険」という説明と近い結果です。ただし、これは平らでかたい地面に、何もぶつかってこない場合の計算です。本当の津波では、足もとが見えず、漂流物が流れてくるので、もっと浅くても危険です。</p>
<p><b>かべが受ける力</b>：はば1mのかべが流れをすべて受け止めるとすると、1秒間にぶつかる水のいきおいは ρ × 深さ × v² です。深さ1m・秒速{vlong(1):.1f}mで約{n0(WALL1)}N（約{kg(WALL1) / 1000:.1f}トン分）、深さ2m・秒速{vlong(2):.1f}mで約{n0(WALL2)}N（約{kg(WALL2) / 1000:.1f}トン分）になります（計算値・めやす）。深さが2倍になると、速さも上がるので、力は4倍になります。</p>

<h2>津波の速さ</h2>
<p>津波は、海が深いほど速く伝わり、沖ではジェット機なみの速さです（気象庁）。岸に近づくとおそくなりますが、それでも人が走って逃げきれる速さではありません。内閣府の広報誌は「海岸近くでもオリンピックの短距離選手なみの速さでせまってくる」と書いています。</p>
{speed_table()}
<p>津波が見えてから逃げたのでは、間に合いません。</p>

<h2>逃げる：「ゆれたらすぐ高い所へ」「遠くより高く」</h2>
<p>気象庁は「強いゆれや、弱くても長いゆれを感じたときは、すぐに避難を開始しましょう」「震源が陸地に近いと、津波警報・注意報が津波の襲来に間に合わないことがあります」とよびかけています。気象庁が津波警報・注意報を出すのは、地震が起きてから約3分（一部の地震では約2分）が目標です。警報を待たずに動くことが大切です。</p>
<p>内閣府は、被害の想定で、避難する人の速さを次のように決めています（東日本大震災のときの調査がもと）。夜で暗いときは、この8割としています。</p>
{walk_table()}
<p>歩く速さは、思ったよりおそいものです。同じ想定では、避難を始めるまでの時間を「すぐに避難する人は地震の5分後」「用事をすませてから避難する人は15分後」（夜はさらに5分おくれる）としています。③でこの2つをくらべると、<b>出発が早いこと</b>がどれだけ大切かがわかります。</p>
<p>遠くの高台まで間に合わないときは、近くの<b>津波避難ビル</b>や津波避難タワーなど、がんじょうで高い建物の上の階へ上がります。「遠く」より「高く」です。自分の家や学校の近くの避難場所は、市区町村のハザードマップでたしかめておきましょう。土地の高さは「<a href="../kaibatsu-check/">うちの海抜チェッカー</a>」でも調べられます。</p>

<h2>津波注意報・津波警報・大津波警報のちがい</h2>
{warn_table()}
<p>予想される高さは、海岸での値です。場所によっては、これより高くなることがあります。マグニチュード8をこえるような巨大地震では、すぐには正確な大きさがわからないので、最初は「巨大」「高い」という言葉で発表されます。「巨大」と聞いたら、東日本大震災のような津波が来ると考えて、ただちに避難します（気象庁）。</p>
<h3>津波フラッグ</h3>
<p>津波フラッグは、大津波警報・津波警報・津波注意報が出たことを知らせる、<b>赤と白の格子もよう</b>の旗です。長方形を4つに分けたデザインで、船の世界で「あなたの進む先に危険がある」を意味する国際信号旗「U旗」と同じもようです。令和2年6月から、海水浴場などで使われています。たて横の長さに決まりはありませんが、遠くから見えるよう、短い辺を100cm以上にすることがすすめられています（気象庁）。</p>

<h2>よくある誤解</h2>
<ul>
<li><b>「津波の前には、かならず海の水が引く」</b>→ まちがい。津波は引き波で始まるとは限りません。水が引かずに、いきなり大きな波が来ることもあります（気象庁）。</li>
<li><b>「最初の波がいちばん大きい」</b>→ まちがい。後から来る波のほうが高くなることがあります。津波は何回もくり返し来ます（気象庁）。</li>
<li><b>「50cmなら大丈夫」</b>→ まちがい。0.2〜0.3mでも人は流れに巻きこまれるおそれがあり、50cmで車が流されるほどの力があります（気象庁・内閣府）。</li>
<li><b>「警報が出てから逃げればよい」</b>→ 震源が近いと、警報が間に合わないことがあります。ゆれを感じたら、すぐに動きます（気象庁）。</li>
</ul>

<h2>授業とのつながり</h2>
<ul>
<li><b>小学5年 社会「自然災害を防ぐ」</b>：津波から命を守るための、警報・避難場所・防潮堤などのそなえを調べるときに。③と④が使えます。</li>
<li><b>小学6年 理科「土地のつくりと変化」</b>：地震によって土地が変化し、災害が起きることを学ぶときに。</li>
<li><b>中学1年 理科「大地の変化」</b>：地震にともなう津波の災害を学ぶときに。沖から岸までの変化は「<a href="../tsunami-kishi/">津波はなぜ岸で高くなる？</a>」、陸に上がったあとの力はこのページで。</li>
<li><b>中学3年 理科「自然の恵みと災害」</b>：地域の自然災害を調べ、そなえを考えるときに。力の計算（抗力・浮力・まさつ）は、中3「運動とエネルギー」の力の学習ともつながります。</li>
</ul>

<h2>たしかめクイズ</h2>
<div class="ts-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このページで使った値と設定（めやす）</h2>
<ul>
<li><b>資料の値</b>：木造の家の部分破壊1m・全面破壊2m（気象庁）、車が流されるほどの力になる深さ50cm（内閣府 広報誌）、津波警報などの区分（気象庁）、避難の速さと避難を始める時間（内閣府の被害想定）。</li>
<li><b>設定（めやす）</b>：海水の密度{RHO:,.0f}kg/m³、人の身長{HT}m・体重{MASS:.0f}kg・体のはば{BW}m、抗力係数{CD}、くつと地面のまさつ係数{MU}、ふんばる足の長さ{FD}m、体の密度は真水と同じ。</li>
<li><b>流れの速さのめやす</b>：√(g×深さ)。「深さに合わせる」を外すと、秒速0.2〜12mの間で自由に変えられます。</li>
<li>②は、ふつうの波・津波とも高さ1m（設定）。ふつうの波の波長は、深い海の波の式 L ＝ gT²÷2π、津波の波長は L ＝ T × √(g×海の深さ)（海の深さ100mの場合）で計算しています。</li>
<li>③の「津波がとどくまでの時間」は、自分で決める値です。本当の時間は、震源の場所で大きく変わります。</li>
</ul>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>町は横から見た断面で、流れは左（海）から右（陸）への1方向だけです。引き波や、建物の間で流れが速くなることは計算していません。</li>
<li>車と建物は、流れの速さに関係なく、資料の「深さのめやす」だけで変わります。鉄筋コンクリートの建物は、このページの深さ（12mまで）ではたおれないことにしています。気象庁の表で「持ちこたえる」と書かれているのは4mと8mのあいだまでで、それより深いときにどうなるかは表からは決められません。</li>
<li>人の絵は、深さをくらべるための目じるしです。流されるようすは、えがいていません。</li>
<li>がれき（漂流物）の動きは表現で、ぶつかる力は計算していません。本当は、漂流物がぶつかることで被害がさらに大きくなります。</li>
<li>防潮堤の高さや、絵の中の建物の大きさは模式的なものです。</li>
<li>③は、道のり÷速さの計算だけです。道がこわれる、人や車でこみ合う、といったことは入っていません。</li>
</ul>

<h2>まとめ：津波は「高い波」ではなく「おし寄せ続ける流れ」</h2>
<p>津波がこわいのは、高さだけではありません。水のかたまりが、流れになって、長い時間おし寄せ続けるからです。ひざ下の深さでも人は流され、50cmで車が流され、2mで木造の家が全面的にこわれます。だから、津波を見てから逃げるのではなく、<b>ゆれたらすぐ、高い所へ</b>。家の人といっしょに、ハザードマップで避難場所と道をたしかめておきましょう。</p>
<p style="font-size:.92em;color:var(--ink-2)">※ このページは学習用のモデルで、実際の津波の予測ではありません。実際の避難は、住んでいる市区町村のハザードマップと、気象庁の津波警報などの情報にしたがってください。</p>
"""

REFS = [
    "気象庁「津波について（よくある質問）」https://www.jma.go.jp/jma/kishou/know/faq/faq26.html （表「津波波高と被害程度」＝首藤（1993）を改変：木造家屋は1mで部分的破壊・2mで全面破壊、石造家屋・鉄筋コンクリートビルの区分。波浪の波長は数m〜数百m、津波は数km〜数百km。0.2〜0.3mの津波でも危険、0.5mでも漂流物で被害、津波の高さの定義）",
    "気象庁「津波警報・注意報、津波情報、津波予報について」https://www.jma.go.jp/jma/kishou/know/jishin/joho/tsunamiinfo.html （大津波警報・津波警報・津波注意報の基準と数字での発表、「巨大」「高い」、想定される被害ととるべき行動、地震発生から約3分で発表、震源が陸地に近いと間に合わないことがある、強いゆれや弱くても長いゆれを感じたらすぐ避難）",
    "気象庁「津波発生と伝播のしくみ」https://www.jma.go.jp/jma/kishou/know/jishin/tsunami/generation.html （海が深いほど速く伝わる、引き波で始まるとは限らない、最初の波が一番大きいとは限らない、何回もおし寄せる）",
    "気象庁「津波フラッグ」https://www.jma.go.jp/jma/kishou/know/jishin/tsunami_bosai/tsunami_bosai_p2.html （赤と白の格子もよう、令和2年6月から、U旗と同じデザイン、短辺100cm以上を推奨）",
    "石垣島地方気象台（気象庁）津波防災の資料「1 津波の基本知識」https://www.jma-net.go.jp/ishigaki/bosai/tmanual/pdf/m5.pdf （波浪の周期は長いものでも数十秒ほど、津波の周期は数十分。水深5,000mで時速800km・500mで時速250km・100mで時速110km・10mで時速36km）",
    "内閣府「南海トラフ巨大地震の被害想定項目及び手法の概要」（令和7年3月）https://www.bousai.go.jp/jishin/nankai/taisaku_wg_02/pdf/sanko_gaiyo.pdf （3.2 津波による被害：浸水深30cm以上で死者が発生し始め、1mでは巻き込まれた人のすべてが死亡すると仮定した関数。避難速度の表、避難開始は直接避難で発災5分後・用事後避難で15分後・夜間はさらに5分、夜間の速度は昼間の8割。1.3：半壊は浸水深0.5m超から発生度合いが大きくなる）",
    "国土交通省 都市局「東日本大震災による被災現況調査結果について（第1次報告）」（平成23年8月4日）https://www.mlit.go.jp/common/000162533.pdf （浸水深2m前後で被災状況に大きな差があり、2m以下の場合には建物が全壊となる割合は大幅に低下する）",
    "内閣府（防災情報のページ）広報誌「ぼうさい」平成22年度 特集「津波について知ろう」https://www.bousai.go.jp/kohou/kouhoubousai/h22/05/special_01.html （地面からの高さ50cmの津波でも車が流されるほどの力、1mをこえると木造家屋に被害、海岸近くでもオリンピックの短距離選手なみの速さ）",
    "抗力の式 F ＝ 1/2 ρ Cd A v²、長波の速さ √(g h)、深い海の波の波長 L ＝ gT²/2π は、流体力学・波の教科書にある一般的な式です。",
    "海水の密度、人の体の大きさ・抗力係数・まさつ係数、人が「立っていられない」とする判定のしかた、絵の中の建物や防潮堤の大きさは、このページで決めた設定（めやす）です。",
]

STAGE = r"""
<style>
.panel h2.ts-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.ts-h:first-child{margin-top:0}
.ts-cv{display:block;width:100%;border-radius:14px;border:1px solid #cbd5e1;touch-action:pan-y;background:#dbeafe}
#tsTown{aspect-ratio:3/2}#tsCmp{aspect-ratio:16/10}#tsEsc{aspect-ratio:16/8}
.ts-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.ts-ctrl .btn{width:auto;padding:11px 18px;min-height:44px}
.ts-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px;align-items:center}
.ts-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 12px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px;min-width:44px}
.ts-chips button.on{background:#ecfeff;border-color:#0e7490;color:#155e75}
.ts-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px}
.ts-slider{margin-top:10px}
.ts-slider label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:14px;margin-bottom:4px}
.ts-slider label b{font-size:20px;color:#0e7490;font-variant-numeric:tabular-nums;white-space:nowrap}
.ts-slider input[type=range]{width:100%;height:34px;accent-color:#0e7490}
.ts-sw{display:inline-flex;align-items:center;gap:8px;border:1.5px solid var(--line);border-radius:999px;padding:8px 14px;font-size:13.5px;font-weight:800;cursor:pointer;min-height:44px;background:#fff;user-select:none}
.ts-sw input{width:18px;height:18px;accent-color:#0f766e}
.ts-sw:has(input:checked){background:#f0fdfa;border-color:#0f766e;color:#115e59}
.ts-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:12px}
.ts-sum div{background:#f1f5f9;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.ts-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.ts-sum b{display:block;font-size:15.5px;color:#0f172a;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.ts-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.ts-sum div.lv1{background:#fef9c3}.ts-sum div.lv2{background:#ffe4e6}.ts-sum div.lv2 b{color:#be123c}
.ts-sum.ts-sum3{grid-template-columns:repeat(3,minmax(0,1fr))}
.ts-note{font-size:13.5px;color:var(--ink);background:#f1f5f9;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7}
.ts-src{font-size:12px;color:var(--ink-2);margin:6px 0 0;line-height:1.6}
.ts-force{margin-top:12px;border:1px solid var(--line);border-radius:14px;padding:12px 14px;background:#fff}
.ts-force .top{display:flex;justify-content:space-between;align-items:baseline;gap:8px;flex-wrap:wrap;font-weight:800;font-size:14px}
.ts-force .top b{font-size:22px;color:#b91c1c;font-variant-numeric:tabular-nums}
.ts-bar{position:relative;height:18px;border-radius:999px;background:linear-gradient(90deg,#bbf7d0 0%,#fef08a 40%,#fdba74 65%,#f87171 100%);margin:10px 0 4px;overflow:hidden}
.ts-bar i{position:absolute;top:0;bottom:0;right:0;background:#e2e8f0;transition:left .25s}
.ts-bar u{position:absolute;top:-2px;bottom:-2px;width:3px;background:#0f172a;border-radius:2px}
.ts-scale{display:flex;justify-content:space-between;font-size:10.5px;color:var(--ink-2);font-weight:700}
.ts-force p{margin:8px 0 0;font-size:13.5px;line-height:1.7}
.ts-force code{font-size:12.5px;background:#f1f5f9;border-radius:6px;padding:2px 6px;overflow-wrap:anywhere;display:inline-block}
#tsStages{margin:12px 0 0;padding:0;list-style:none;display:grid;gap:6px}
#tsStages li{display:grid;grid-template-columns:auto 1fr;gap:8px;align-items:center;background:#f8fafc;border:1px solid var(--line);border-radius:12px;padding:8px 12px;font-size:13.5px;line-height:1.55;color:var(--ink-2)}
#tsStages li i{font-style:normal;font-weight:900;width:26px;height:26px;border-radius:50%;background:#cbd5e1;color:#fff;display:flex;align-items:center;justify-content:center;font-size:13px}
#tsStages li.on{background:#fff1f2;border-color:#fecdd3;color:#0f172a;font-weight:700}
#tsStages li.on i{background:#e11d48}
#tsStages li small{display:block;font-weight:400;font-size:11.5px;color:var(--ink-2)}
.ts-res{border-radius:14px;padding:12px 14px;margin-top:12px;font-size:14.5px;line-height:1.75;font-weight:700;border:1px solid #a7f3d0;background:#ecfdf5;color:#065f46}
.ts-res.ng{border-color:#fecaca;background:#fef2f2;color:#991b1b}
.ts-res small{display:block;font-weight:400;font-size:12.5px;color:var(--ink);margin-top:2px}
.ts-two{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-top:10px}
.ts-two>div{border:1px solid var(--line);border-radius:12px;padding:10px 12px;background:#fff;min-width:0}
.ts-two h3{margin:0 0 2px;font-size:14px}
.ts-flag{display:grid;grid-template-columns:auto 1fr;gap:14px;align-items:center;margin-top:10px;border:1px solid var(--line);border-radius:14px;padding:12px 14px;background:#fff}
.ts-flag .f{width:96px;height:72px;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;border:1px solid #94a3b8;box-shadow:2px 3px 0 #cbd5e1}
.ts-flag .f i:nth-child(1),.ts-flag .f i:nth-child(4){background:#dc2626}.ts-flag .f i:nth-child(2),.ts-flag .f i:nth-child(3){background:#fff}
.ts-flag p{margin:0;font-size:13.5px;line-height:1.75}
.ts-warn{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:10px}
.ts-warn div{border-radius:12px;padding:10px 12px;font-size:13px;line-height:1.65;min-width:0;border:1px solid var(--line);background:#fff}
.ts-warn b{display:inline-block;border-radius:8px;padding:2px 9px;font-size:13.5px;margin-bottom:4px}
.ts-warn em{display:block;font-style:normal;font-weight:800;font-size:15px;margin-bottom:2px}
.ts-end{background:linear-gradient(135deg,#ecfdf5,#eff6ff);border:1px solid #a7f3d0;border-radius:14px;padding:14px 16px;margin-top:14px;font-size:14px;line-height:1.8}
.ts-end b{color:#047857}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:600px}
.ts-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.ts-quiz summary{cursor:pointer;font-weight:700}
.ts-quiz p{margin:8px 0 2px}
@media (max-width:760px){.ts-sum{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#tsTown{aspect-ratio:1/1}#tsCmp{aspect-ratio:4/5}#tsEsc{aspect-ratio:5/4}.ts-sum.ts-sum3,.ts-two,.ts-warn{grid-template-columns:1fr}.ts-ctrl .btn{padding:11px 14px}.ts-chips button{padding:8px 10px}.ts-slider label b{font-size:17px}.ts-flag .f{width:72px;height:54px}.ts-force .top b{font-size:19px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="ts-h">① 町に津波が上がってきたら：深さと速さで、何が起きる？</h2>
    <canvas class="ts-cv" id="tsTown" aria-label="横から見た町。左から海、防潮堤、人、車、木造の家、鉄筋コンクリートの建物、高台。浸水の深さと流れの速さに合わせて水が流れこみ、車が流され、木造の家がこわれます"></canvas>
    <div class="ts-slider">
      <label for="tsH"><span>🌊 浸水の深さ</span><b id="tsHV"></b></label>
      <input type="range" id="tsH" min="0" max="__DVMAX__" step="1" value="10" aria-label="浸水の深さ">
    </div>
    <div class="ts-chips" id="tsHP"><span class="ts-lab">深さ</span>
      <button type="button" data-h="0.3">0.3m</button><button type="button" data-h="0.5">0.5m</button><button type="button" data-h="1">1m</button><button type="button" data-h="2">2m</button><button type="button" data-h="3">3m</button><button type="button" data-h="5">5m</button><button type="button" data-h="10">10m</button>
    </div>
    <div class="ts-slider">
      <label for="tsV"><span>💨 流れの速さ</span><b id="tsVV"></b></label>
      <input type="range" id="tsV" min="0.2" max="12" step="0.1" value="2.2" aria-label="流れの速さ">
    </div>
    <div class="ts-ctrl">
      <button class="btn btn-primary" id="tsPlay" type="button">▶ もう一度 流す</button>
      <label class="ts-sw"><input type="checkbox" id="tsAuto" checked><span>速さを深さに合わせる（√(g×深さ)）</span></label>
      <label class="ts-sw"><input type="checkbox" id="tsCalm"><span>🫧 動きをへらす</span></label>
    </div>
    <div class="ts-sum">
      <div id="cP"><span>🧍 人（目じるし）</span><b id="rP"></b><small id="rPs"></small></div>
      <div id="cC"><span>🚗 車</span><b id="rC"></b><small id="rCs"></small></div>
      <div id="cH"><span>🏠 木造の家</span><b id="rH"></b><small id="rHs"></small></div>
      <div id="cB"><span>🏢 鉄筋コンクリートの建物</span><b id="rB"></b><small id="rBs"></small></div>
    </div>
    <div class="ts-force">
      <div class="top"><span>➡ 水が人を押す力（抗力）</span><b id="fKg"></b></div>
      <div class="ts-bar" aria-hidden="true"><i id="fBar"></i><u id="fLim"></u></div>
      <div class="ts-scale"><span>1kg</span><span>10kg</span><span>100kg</span><span>1,000kg</span><span>1万kg</span></div>
      <p id="fTxt"></p>
      <p><code id="fEq"></code></p>
    </div>
    <ol id="tsStages" aria-live="polite"></ol>
    <p class="ts-note" id="tsNote"></p>
    <p class="ts-src">車と建物は、気象庁・内閣府の資料にある「深さのめやす」で変わります。人は、このページで決めた体の大きさ（設定）で力のつり合いを計算しています。人の絵は深さをくらべる目じるしで、流されるようすはえがいていません。学習用のモデルで、実際の津波の予測ではありません。</p>

    <h2 class="ts-h">② 「ふつうの波」と「津波」：同じ高さ1mでも、ここがちがう</h2>
    <canvas class="ts-cv" id="tsCmp" aria-label="上はふつうの波、下は津波。どちらも高さ1m。ふつうの波は浜で行ったり来たりするだけですが、津波は海全体がゆっくり高くなり、陸のおくまで流れこみます"></canvas>
    <div class="ts-slider">
      <label for="tsTw"><span>🌬 ふつうの波の周期</span><b id="tsTwV"></b></label>
      <input type="range" id="tsTw" min="4" max="16" step="1" value="8" aria-label="ふつうの波の周期">
    </div>
    <div class="ts-slider">
      <label for="tsTt"><span>🌊 津波の周期</span><b id="tsTtV"></b></label>
      <input type="range" id="tsTt" min="5" max="60" step="1" value="20" aria-label="津波の周期">
    </div>
    <div class="ts-chips" id="tsSp"><span class="ts-lab">時間の進み方</span>
      <button type="button" data-x="1">実際の速さ</button><button type="button" data-x="10">10倍</button><button type="button" data-x="30">30倍</button>
      <button type="button" id="tsCmpRe" style="margin-left:auto">↩ 最初から</button>
    </div>
    <div class="ts-sum ts-sum3">
      <div><span>波長（山から山まで）</span><b id="kL"></b><small id="kLs"></small></div>
      <div><span>岸に向かって押し続ける時間（周期の半分）</span><b id="kP"></b><small id="kPs"></small></div>
      <div><span>これまでに来た波の山</span><b id="kN"></b><small id="kNs"></small></div>
    </div>
    <p class="ts-src">模式図です（たて方向を大きく引きのばしています）。波長は、ふつうの波が L＝gT²÷2π（深い海）、津波が L＝T×√(g×海の深さ)（海の深さ100mの場合）の計算値。ふつうの波の周期は「長いものでも数十秒ほど」、津波は「数十分にもなる」（石垣島地方気象台の資料）。</p>

    <h2 class="ts-h">③ 逃げる：津波がとどく前に、高い所へ着ける？</h2>
    <canvas class="ts-cv" id="tsEsc" aria-label="海の近くの家から、高台または津波避難ビルへ歩いて避難するようす。出発までの時間と歩く速さで、津波がとどく前に着けるかが変わります"></canvas>
    <div class="ts-chips" id="tsDest"><span class="ts-lab">行き先</span>
      <button type="button" data-d="hill">⛰ 高台</button><button type="button" data-d="bldg">🏢 近くの津波避難ビル</button>
      <button type="button" id="tsEscPlay" style="margin-left:auto">▶ ためす</button>
    </div>
    <div class="ts-slider">
      <label for="eD1"><span>⛰ 高台までの道のり</span><b id="eD1V"></b></label>
      <input type="range" id="eD1" min="100" max="2000" step="10" value="900" aria-label="高台までの道のり">
    </div>
    <div class="ts-slider">
      <label for="eD2"><span>🏢 津波避難ビルまでの道のり</span><b id="eD2V"></b></label>
      <input type="range" id="eD2" min="50" max="1000" step="10" value="250" aria-label="津波避難ビルまでの道のり">
    </div>
    <div class="ts-slider">
      <label for="eW"><span>🚶 歩く速さ</span><b id="eWV"></b></label>
      <input type="range" id="eW" min="0.3" max="2" step="0.01" value="0.76" aria-label="歩く速さ">
    </div>
    <div class="ts-chips" id="eWP"><span class="ts-lab">内閣府の想定</span>
      <button type="button" data-w="0.76">平らな道 0.76m/秒</button><button type="button" data-w="0.48">坂道 0.48m/秒</button><button type="button" data-w="0.53">支えが必要な人といっしょ 0.53m/秒</button>
    </div>
    <div class="ts-slider">
      <label for="eDl"><span>⏱ 地震から出発まで</span><b id="eDlV"></b></label>
      <input type="range" id="eDl" min="0" max="30" step="1" value="5" aria-label="地震から出発までの時間">
    </div>
    <div class="ts-chips" id="eDP"><span class="ts-lab">内閣府の想定</span>
      <button type="button" data-m="5">すぐ避難 5分後</button><button type="button" data-m="15">用事をすませてから 15分後</button><button type="button" data-m="20">夜に用事のあと 20分後</button>
    </div>
    <div class="ts-slider">
      <label for="eA"><span>🌊 津波がとどくまで（自分で決める）</span><b id="eAV"></b></label>
      <input type="range" id="eA" min="3" max="60" step="1" value="25" aria-label="地震から津波がとどくまでの時間">
    </div>
    <div class="ts-res" id="eRes" aria-live="polite"></div>
    <div class="ts-two">
      <div><h3>⛰ 高台</h3><span id="eR1"></span></div>
      <div><h3>🏢 津波避難ビル</h3><span id="eR2"></span></div>
    </div>
    <p class="ts-src">着くまでの時間＝出発までの時間＋道のり÷歩く速さ。歩く速さと出発までの時間のめやすは、内閣府「南海トラフ巨大地震の被害想定項目及び手法の概要」（令和7年3月）の設定です。津波がとどくまでの時間は震源の場所で大きく変わり、数分のこともあります。本当の避難場所は、市区町村のハザードマップでたしかめてください。</p>

    <h2 class="ts-h">④ 津波注意報・津波警報・大津波警報と、津波フラッグ</h2>
    <div class="ts-warn">
      <div><b style="background:#facc15;color:#422006">津波注意報</b><em>0.2m以上 1m以下</em>海の中では、人は速い流れに巻きこまれます。海から上がって、海岸からはなれます。</div>
      <div><b style="background:#dc2626;color:#fff">津波警報</b><em>1mをこえ 3m以下</em>標高の低い所で浸水の被害が出ます。ただちに高台や避難ビルへ。</div>
      <div><b style="background:#7e22ce;color:#fff">大津波警報</b><em>3mをこえる</em>木造の家が全壊・流失します。ただちに高台や避難ビルへ。</div>
    </div>
    <div class="ts-flag">
      <div class="f" role="img" aria-label="津波フラッグ。長方形を4つに分けた、赤と白の格子もよう"><i></i><i></i><i></i><i></i></div>
      <p><b>津波フラッグ</b>：大津波警報・津波警報・津波注意報が出たことを知らせる、赤と白の格子もようの旗です。海水浴場などで見かけたら、すぐに海から上がって避難します（気象庁）。</p>
    </div>
    <p class="ts-src">予想される津波の高さは海岸での値です（気象庁「津波警報・注意報、津波情報、津波予報について」）。強いゆれや、弱くても長いゆれを感じたら、警報を待たずにすぐ避難します。</p>

    <div class="ts-end" id="tsEnd"></div>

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
  const G = 9.80665, P = __P__, DV = __DV__;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  const fmt = (v, d) => v.toLocaleString('ja-JP', { maximumFractionDigits: d == null ? 0 : d, minimumFractionDigits: d == null ? 0 : d });
  const hTxt = h => h < 1 ? Math.round(h * 100) + 'cm' : (Math.round(h * 10) / 10) + 'm';
  const kgTxt = k => k >= 1000 ? '約' + fmt(k / 1000, 1) + 'トン' : '約' + fmt(k, k < 10 ? 1 : 0) + 'kg';

  // ---------- 計算（Python 側と同じ式） ----------
  function calc(h, v) {
    const hs = Math.min(h, P.ht), F = 0.5 * P.rho * P.cd * P.bw * hs * v * v;
    const W = P.m * G, B = P.rho * G * (P.m / 1000) * Math.min(h / P.ht, 1), N = Math.max(W - B, 0);
    let r = 0;
    if (h > 0) r = N > 0 ? Math.max(F / (P.mu * N), F * hs / 2 / (N * P.fd)) : Infinity;
    const ps = r >= 1 ? 2 : (r >= 0.5 ? 1 : 0), house = h >= P.h2 ? 2 : (h >= P.h1 ? 1 : 0), car = h >= P.carH;
    return {
      depth: h, speed: v, force: F, kgf: F / G, buoyancy: B, ratio: r, person: ps, personStands: r < 1,
      personState: ['立っていられる', 'ふんばらないと立っていられない', '立っていられない'][ps],
      carFloats: car, house, houseState: h <= 0 ? '浸水なし' : ['浸水', '部分破壊', '全面破壊'][house],
      rcState: h <= 4 ? '持ちこたえる' : '表では4〜8mのあいだまで「持ちこたえる」', wallPerM: P.rho * h * v * v,
      stage: (r >= 0.5) + (r >= 1) + car + (house >= 1) + (house >= 2)
    };
  }
  const vLong = h => Math.sqrt(G * h);
  function escapeCalc(o) {
    const need = o.delay + o.dist / o.walk / 60, margin = o.arrive - need;
    return { needMin: need, walkMin: o.dist / o.walk / 60, marginMin: margin, ok: margin >= 0, reachedM: clamp((o.arrive - o.delay) * 60 * o.walk, 0, o.dist) };
  }

  // ---------- 状態 ----------
  const st = { hi: 10, h: DV[10], v: 2.2, auto: true, calm: !!(MQ && MQ.matches), run: false, t: 0, xf: -9, steadyT: 0,
    cmpX: 10, Tw: 8, Tt: 20, ct: 0, dest: 'hill', d1: 900, d2: 250, walk: 0.76, delay: 5, arrive: 25, et: 0, eRun: false, eDone: true };
  const WORLD = { person: 2.5, car0: 4.5, carL: 4, house: 10, houseW: 7, rc: 20, rcW: 11, rcH: 15, hill: 34 };
  let car, hs, debris, streaks, cam = { w: 20, xl: -2 }, seed = 1;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

  function reset() {
    st.t = 0; st.xf = -6; st.steadyT = 0;
    car = { x: WORLD.car0, y: 0, rot: 0, fl: false };
    hs = { dmg: 0, k1: 0, k2: 0 };
    debris = []; streaks = [];
    for (let i = 0; i < 70; i++) streaks.push({ x: -9 + rnd() * 60, f: 0.08 + rnd() * 0.84, l: 0.5 + rnd() * 1.4, s: 0.7 + rnd() * 0.5 });
  }
  const Lf = () => Math.max(1.2, st.h * 1.8);
  const dep = x => st.h * clamp((st.xf - x) / Lf(), 0, 1);
  const tsc = () => Math.max(1, 2.5 / Math.max(st.v, 0.05));
  function spawn(x, n, big) {
    for (let i = 0; i < n; i++) debris.push({ x: x + rnd() * 5, w: big ? 0.9 + rnd() * 1.6 : 0.5 + rnd() * 0.9, t: 0.08 + rnd() * 0.12, rot: (rnd() - 0.5) * 0.6, vr: (rnd() - 0.5) * 0.8, ph: rnd() * 6.28, s: 0.55 + rnd() * 0.35, col: ['#92400e', '#a16207', '#78350f', '#b45309'][i % 4], stuck: 0, lane: rnd() });
  }
  function step(dt) {
    if (st.h <= 0) { st.xf = -9; return; }
    const k = tsc();
    st.t += dt; st.xf += st.v * k * dt;
    if (st.xf > 60) st.steadyT += dt;
    // 車
    const dc = dep(car.x + 2);
    if (dc >= P.carH) {
      car.fl = true;
      const lim = (hs.dmg < 2 ? WORLD.house : WORLD.rc) - WORLD.carL - 0.15;
      car.x = Math.min(lim, car.x + Math.min(st.v, 4) * 0.45 * k * dt);
      car.y = lerp(car.y, Math.max(0, dc - 0.45), Math.min(1, dt * 3));
      car.rot = Math.sin(st.t * 2.1) * 0.06 + (car.x < lim ? 0.05 : 0.1);
    }
    // 木造の家
    const dh = dep(WORLD.house);
    const tg = dh >= P.h2 ? 2 : (dh >= P.h1 ? 1 : 0);
    if (tg > hs.dmg) { if (hs.dmg < 1) spawn(WORLD.house + 0.5, 5, false); if (tg === 2) spawn(WORLD.house, 12, true); hs.dmg = tg; }
    if (hs.dmg >= 1) hs.k1 = Math.min(1, hs.k1 + dt * 1.4);
    if (hs.dmg >= 2) hs.k2 = Math.min(1, hs.k2 + dt * 0.75);
    // がれき
    if (!st.calm && debris.length < 7 && st.xf > 2 && rnd() < dt * 0.5) { debris.push({ x: cam.xl - 1, w: 0.5 + rnd() * 1, t: 0.08 + rnd() * 0.1, rot: 0, vr: (rnd() - 0.5) * 0.6, ph: rnd() * 6.28, s: 0.6 + rnd() * 0.3, col: '#92400e', stuck: 0, lane: rnd() }); }
    let pile = 0;
    for (const d of debris) {
      if (d.stuck) { pile++; continue; }
      if (dep(d.x) > 0.12) { d.x += st.v * d.s * k * dt; d.rot += d.vr * dt; }
      if (d.lane < 0.45 && d.x + d.w >= WORLD.rc - 0.1 && d.x < WORLD.rc && pile < 7) { d.stuck = 1; d.x = WORLD.rc - d.w - 0.1 - (pile % 3) * 0.25; pile++; }
    }
    debris = debris.filter(d => d.x < 62);
    for (const s of streaks) { s.x += st.v * s.s * k * dt; if (s.x > Math.min(st.xf, cam.xl + cam.w + 2)) s.x = cam.xl - 2 - rnd() * 3; }
  }

  // ---------- 描画の道具 ----------
  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1);
    if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); }
    const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); return [g, w, h];
  }
  function rr(g, x, y, w, h, r) { g.beginPath(); if (g.roundRect) g.roundRect(x, y, w, h, r); else g.rect(x, y, w, h); }
  function tag(g, x, y, txt, bg, fg, fs, W) {
    g.font = `800 ${fs}px system-ui,sans-serif`; const tw = g.measureText(txt).width + 12;
    x = clamp(x - tw / 2, 3, W - tw - 3); rr(g, x, y - fs - 6, tw, fs + 8, 7); g.fillStyle = bg; g.fill();
    g.fillStyle = fg; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.fillText(txt, x + 6, y - 3);
  }
  function pict(g, x, yb, H, col, dash) {   // 記号的な人
    g.save(); g.lineWidth = Math.max(1.5, H * 0.07); g.strokeStyle = col; g.fillStyle = col; if (dash) g.setLineDash([3, 3]);
    const r = H * 0.115;
    g.beginPath(); g.arc(x, yb - H + r, r, 0, 7); dash ? g.stroke() : g.fill();
    rr(g, x - H * 0.11, yb - H + r * 2.3, H * 0.22, H * 0.38, H * 0.06); dash ? g.stroke() : g.fill();
    g.beginPath(); g.moveTo(x - H * 0.06, yb - H * 0.4); g.lineTo(x - H * 0.07, yb); g.moveTo(x + H * 0.06, yb - H * 0.4); g.lineTo(x + H * 0.07, yb); g.stroke();
    g.restore();
  }
  function arrow(g, x, y, len, th, col) {
    g.fillStyle = col; g.strokeStyle = '#fff'; g.lineWidth = 1.5; const hd = Math.min(len * 0.5, th * 1.6);
    g.beginPath(); g.moveTo(x, y - th / 2); g.lineTo(x + len - hd, y - th / 2); g.lineTo(x + len - hd, y - th); g.lineTo(x + len, y); g.lineTo(x + len - hd, y + th); g.lineTo(x + len - hd, y + th / 2); g.lineTo(x, y + th / 2); g.closePath(); g.fill(); g.stroke();
  }

  // ---------- ① 町 ----------
  function drawTown(now) {
    const [g, W, Hc] = fit($('tsTown'));
    const tw = st.h <= 1 ? 20 : Math.min(56, 20 + (st.h - 1) * 9);
    const a = st.calm ? 1 : 0.06;
    cam.w = lerp(cam.w, tw, a); if (Math.abs(cam.w - tw) < 0.02) cam.w = tw;
    cam.xl = -2 - (cam.w - 20) / 36 * 6;
    const s = W / cam.w, gy = Hc * 0.84, X = x => (x - cam.xl) * s, Y = y => gy - y * s;
    const fs = clamp(W / 50, 10.5, 13.5), tt = st.calm ? 0 : now / 1000;
    // 空
    const sky = g.createLinearGradient(0, 0, 0, gy); sky.addColorStop(0, '#bfdbfe'); sky.addColorStop(1, '#eff6ff'); g.fillStyle = sky; g.fillRect(0, 0, W, Hc);
    g.fillStyle = 'rgba(255,255,255,.8)'; for (let i = 0; i < 3; i++) { const cx = ((i * 0.37 + 0.12) * W + tt * 4 * (i + 1)) % (W + 120) - 60, cy = Hc * (0.1 + i * 0.07); g.beginPath(); g.ellipse(cx, cy, 34, 10, 0, 0, 7); g.ellipse(cx + 22, cy - 6, 22, 9, 0, 0, 7); g.fill(); }
    // 高台
    g.fillStyle = '#65a30d'; g.beginPath(); g.moveTo(X(WORLD.hill), Y(0)); g.quadraticCurveTo(X(WORLD.hill + 3), Y(14), X(WORLD.hill + 8), Y(16)); g.lineTo(X(70), Y(16)); g.lineTo(X(70), Y(0)); g.closePath(); g.fill();
    g.fillStyle = '#4d7c0f'; g.fillRect(X(WORLD.hill + 8), Y(16), X(70) - X(WORLD.hill + 8), 3);
    if (X(WORLD.hill + 8) < W) { const px = WORLD.hill + 9.5; pict(g, X(px), Y(16), 1.6 * s, '#0f766e'); pict(g, X(px + 1.3), Y(16), 1.3 * s, '#0f766e'); tag(g, X(px + 0.6), Y(16) - 1.9 * s, '⛰ 高台', '#065f46', '#fff', fs, W); }
    // 地面と海底
    g.fillStyle = '#a8a29e'; g.fillRect(X(0), gy, W - X(0), Hc - gy);
    g.fillStyle = '#57534e'; g.fillRect(X(0), gy, W - X(0), Math.max(3, s * 0.15));
    g.fillStyle = '#d6b98c'; g.beginPath(); g.moveTo(0, Y(-3.2)); g.lineTo(X(-0.4), Y(-1.4)); g.lineTo(X(0), Y(-1.4)); g.lineTo(X(0), Hc); g.lineTo(0, Hc); g.closePath(); g.fill();
    // 鉄筋コンクリートの建物
    const bx = X(WORLD.rc), bw = WORLD.rcW * s, bh = WORLD.rcH * s;
    if (bx < W) {
      g.fillStyle = '#cbd5e1'; g.fillRect(bx, gy - bh, bw, bh); g.fillStyle = '#94a3b8'; g.fillRect(bx, gy - bh, bw, Math.max(2, s * 0.3));
      g.fillStyle = '#64748b'; for (let f = 0; f < 5; f++) for (let c = 0; c < 4; c++) g.fillRect(bx + bw * (0.09 + c * 0.225), gy - bh + bh * (0.07 + f * 0.19), bw * 0.14, bh * 0.1);
      g.strokeStyle = '#475569'; g.lineWidth = 1.5; g.strokeRect(bx, gy - bh, bw, bh);
      pict(g, bx + bw * 0.3, gy - bh, 1.6 * s, '#0f766e'); pict(g, bx + bw * 0.45, gy - bh, 1.3 * s, '#0f766e');
      tag(g, bx + bw / 2, gy - bh - 1.9 * s, '🏢 津波避難ビル（鉄筋コンクリート）', '#0f766e', '#fff', fs, W);
    }
    // 木造の家
    const hx = WORLD.house, hw = WORLD.houseW;
    g.fillStyle = '#78716c'; g.fillRect(X(hx), gy - s * 0.25, hw * s, s * 0.25);   // 基礎
    if (hs.k2 < 1) {
      g.save(); g.translate(X(hx + hw), gy); g.rotate(0.05 * hs.k1 + 0.5 * hs.k2); g.translate(hs.k2 * 2.5 * s, 0); g.globalAlpha = 1 - hs.k2 * 0.9;
      const w = hw * s, wall = 5.2 * s * (1 - hs.k2 * 0.5), rf = 2 * s;
      g.fillStyle = '#fde68a'; g.fillRect(-w, -wall, w, wall); g.strokeStyle = '#92400e'; g.lineWidth = 1.5; g.strokeRect(-w, -wall, w, wall);
      g.fillStyle = '#b45309'; g.beginPath(); g.moveTo(-w - 0.5 * s, -wall); g.lineTo(-w / 2, -wall - rf); g.lineTo(0.5 * s, -wall); g.closePath(); g.fill();
      g.fillStyle = '#7dd3fc'; g.fillRect(-w * 0.82, -wall * 0.86, w * 0.22, wall * 0.2); g.fillRect(-w * 0.4, -wall * 0.86, w * 0.22, wall * 0.2); g.fillRect(-w * 0.82, -wall * 0.42, w * 0.22, wall * 0.22);
      g.fillStyle = '#92400e'; g.fillRect(-w * 0.36, -wall * 0.42, w * 0.2, wall * 0.42);
      if (hs.k1 > 0) { g.fillStyle = `rgba(41,37,36,${0.85 * hs.k1})`; g.beginPath(); g.moveTo(-w, -wall * 0.5); g.lineTo(-w * 0.78, -wall * 0.44); g.lineTo(-w * 0.7, -wall * 0.2); g.lineTo(-w * 0.8, 0); g.lineTo(-w, 0); g.closePath(); g.fill(); g.fillRect(-w * 0.36, -wall * 0.36, w * 0.2, wall * 0.36);
        g.strokeStyle = `rgba(41,37,36,${hs.k1})`; g.lineWidth = 1.2; g.beginPath(); g.moveTo(-w * 0.6, -wall); g.lineTo(-w * 0.52, -wall * 0.7); g.lineTo(-w * 0.6, -wall * 0.55); g.stroke(); }
      g.restore();
    }
    if (hs.k2 > 0) { g.fillStyle = '#78350f'; for (let i = 0; i < 9; i++) { const px = X(hx + 0.4 + i * 0.75), ph = (0.25 + ((i * 37) % 10) / 14) * s * hs.k2; g.save(); g.translate(px, gy - s * 0.25); g.rotate((i % 3 - 1) * 0.5); g.fillRect(0, -ph, s * 0.22, ph); g.restore(); } }
    // 防潮堤
    g.fillStyle = '#9ca3af'; g.beginPath(); g.moveTo(X(-0.9), gy); g.lineTo(X(-0.55), Y(1.2)); g.lineTo(X(-0.1), Y(1.2)); g.lineTo(X(0.1), gy); g.closePath(); g.fill(); g.strokeStyle = '#6b7280'; g.lineWidth = 1; g.stroke();
    // 深さのものさし
    const rx = X(1.1); g.strokeStyle = '#334155'; g.lineWidth = 2; g.beginPath(); g.moveTo(rx, gy); g.lineTo(rx, Y(3)); g.stroke();
    g.font = `700 ${fs - 1.5}px system-ui,sans-serif`; g.fillStyle = '#334155'; g.textAlign = 'right'; g.textBaseline = 'middle';
    for (let m = 0.5; m <= 3; m += 0.5) { const yy = Y(m), big = m % 1 === 0; g.beginPath(); g.moveTo(rx, yy); g.lineTo(rx - (big ? 7 : 4), yy); g.stroke(); if (big && s > 9) g.fillText(m + 'm', rx - 9, yy); }
    // 車
    { const cx = X(car.x), cw = WORLD.carL * s, chh = 1.45 * s; g.save(); g.translate(cx + cw / 2, Y(car.y)); g.rotate(-car.rot);
      g.fillStyle = '#1f2937'; g.beginPath(); g.arc(-cw * 0.3, -chh * 0.2, chh * 0.22, 0, 7); g.arc(cw * 0.3, -chh * 0.2, chh * 0.22, 0, 7); g.fill();
      g.fillStyle = '#ef4444'; rr(g, -cw / 2, -chh * 0.72, cw, chh * 0.5, chh * 0.12); g.fill(); rr(g, -cw * 0.3, -chh, cw * 0.56, chh * 0.42, chh * 0.14); g.fill();
      g.fillStyle = '#e0f2fe'; g.fillRect(-cw * 0.25, -chh * 0.93, cw * 0.2, chh * 0.24); g.fillRect(-cw * 0.01, -chh * 0.93, cw * 0.2, chh * 0.24); g.restore(); }
    // 人（目じるし）
    const dp = dep(WORLD.person), cp = calc(dp, dp > 0 ? st.v : 0), pc = ['#0f766e', '#b45309', '#be123c'][cp.person];
    pict(g, X(WORLD.person), gy, P.ht * s, pc, cp.person === 2);
    // 水
    const xr = Math.min(st.xf, cam.xl + cam.w + 1), amp = st.calm ? 0 : Math.min(0.12, 0.025 + st.h * 0.02);
    const surf = x => { const d = dep(x); const w = d > 0 ? amp * Math.sin(x * 1.7 - tt * (3 + st.v)) * Math.min(1, d / 0.3) : 0; return x < 0 ? Math.max(-0.9 + 0.05 * Math.sin(x * 1.3 + tt * 1.5) * (st.calm ? 0 : 1), d > 0 ? d + w : -9) : d + w; };
    const wg = g.createLinearGradient(0, Y(Math.max(st.h, 1)), 0, gy + 40); wg.addColorStop(0, 'rgba(56,130,160,.80)'); wg.addColorStop(1, 'rgba(71,85,105,.86)');
    g.fillStyle = wg; g.beginPath(); g.moveTo(0, Hc); g.lineTo(0, Y(surf(cam.xl)));
    const x1 = Math.max(0, xr); let lastX = cam.xl;
    for (let x = cam.xl; x <= Math.max(0, x1); x += cam.w / 160) { g.lineTo(X(x), Y(surf(x))); lastX = x; }
    if (st.xf > 0) g.lineTo(X(Math.min(st.xf, cam.xl + cam.w + 1)), gy); else g.lineTo(X(0), Y(surf(-0.001)));
    g.lineTo(X(Math.min(Math.max(0, st.xf), cam.xl + cam.w + 1)), gy); g.lineTo(X(0), gy); g.lineTo(X(0), Hc); g.closePath(); g.fill();
    g.strokeStyle = 'rgba(255,255,255,.85)'; g.lineWidth = 1.6; g.beginPath(); for (let x = cam.xl; x <= lastX; x += cam.w / 160) { const yy = Y(surf(x)); x === cam.xl ? g.moveTo(X(x), yy) : g.lineTo(X(x), yy); } g.stroke();
    if (st.h > 0 && st.xf > cam.xl) {
      // 流れのすじ
      if (!st.calm) { g.strokeStyle = 'rgba(255,255,255,.42)'; g.lineWidth = 1.3; g.beginPath(); for (const p of streaks) { const d = dep(p.x); if (d < 0.08 || p.x < 0.2) continue; const yy = Y(d * p.f), L = p.l * s * clamp(st.v / 3, 0.35, 2.2); g.moveTo(X(p.x), yy); g.lineTo(X(p.x) - L, yy); } g.stroke(); }
      // 先頭のあわ
      if (st.xf < cam.xl + cam.w + 1 && st.xf > 0) { g.fillStyle = 'rgba(255,255,255,.9)'; for (let i = 0; i < 9; i++) { const fx = st.xf - (i * 0.13 + 0.05 * Math.sin(tt * 9 + i)) * Lf(), d = dep(fx); g.beginPath(); g.arc(X(fx), Y(d) - 1, Math.max(2, (0.1 + 0.06 * Math.sin(tt * 7 + i * 2)) * s + 2), 0, 7); g.fill(); } }
      // 建物に当たるしぶき
      if (!st.calm) for (const ox of [hs.dmg < 2 ? WORLD.house : null, WORLD.rc]) { if (ox == null) continue; const d = dep(ox); if (d < 0.2) continue; g.fillStyle = 'rgba(255,255,255,.8)'; for (let i = 0; i < 5; i++) { const ph = (tt * 2.2 + i * 0.2) % 1; g.beginPath(); g.arc(X(ox) - ph * s * 0.9 * (0.4 + i * 0.15), Y(d) - ph * (1 - ph) * s * Math.min(2.2, 0.5 + st.v * 0.25) * 2, 2.2, 0, 7); g.fill(); } }
      // がれき
      for (const d of debris) { const dd = dep(d.x); if (dd <= 0.05 && !d.stuck) continue; const yy = Y(Math.max(0.06, dd - 0.03 - (d.stuck ? ((d.x * 7) % 3) * 0.12 : 0)) + (st.calm ? 0 : 0.04 * Math.sin(tt * 3 + d.ph))); g.save(); g.translate(X(d.x + d.w / 2), yy); g.rotate(d.stuck ? d.rot * 2 : d.rot); g.fillStyle = d.col; g.fillRect(-d.w * s / 2, -d.t * s, d.w * s, Math.max(2.5, d.t * s * 2)); g.restore(); }
      if (hs.k2 > 0) { const rx0 = Math.min(WORLD.rc - 7.8, hx + 0.6 + hs.k2 * 2.4), dd = dep(rx0 + 3); g.save(); g.translate(X(rx0 + 3.7), Y(Math.max(0.3, dd)) + 2); g.rotate(-0.12 + (st.calm ? 0 : 0.03 * Math.sin(tt * 2))); g.globalAlpha = hs.k2; g.fillStyle = '#b45309'; g.beginPath(); g.moveTo(-3.9 * s, 0); g.lineTo(0, -1.5 * s); g.lineTo(3.9 * s, 0); g.closePath(); g.fill(); g.restore(); }
    }
    // 力の矢印
    if (dp > 0.02 && cp.kgf > 0.3) {
      const len = clamp(10 + 7 * Math.sqrt(cp.kgf), 16, W * 0.3), th = clamp(fs * 0.7, 6, 10), ay = Y(Math.min(dp, P.ht) / 2);
      arrow(g, X(WORLD.person) - len - P.ht * s * 0.16, ay, len, th, '#dc2626');
    }
    // ラベル
    if (dp > 0) tag(g, X(WORLD.person + 1.2), gy - P.ht * s - 6, '人：' + ['立っていられる', 'ふんばらないと×', '立っていられない'][cp.person] + (cp.kgf >= 0.5 ? '（' + kgTxt(cp.kgf).replace('約', '') + '分の力）' : ''), pc, '#fff', fs, W);
    else tag(g, X(WORLD.person + 1.2), gy - P.ht * s - 6, '人（目じるし）', '#0f766e', '#fff', fs, W);
    if (car.fl) tag(g, X(car.x + 2), Y(car.y) - 1.45 * s - fs - 14, '車：流される', '#be123c', '#fff', fs, W);
    if (X(hx) < W - 20) { const lb = hs.dmg === 2 ? '木造の家：全面破壊' : hs.dmg === 1 ? '木造の家：部分破壊' : dep(hx) > 0 ? '木造の家：浸水' : '木造の家'; tag(g, X(hx + hw / 2), gy - (hs.dmg === 2 ? 4.4 : 7.6) * s, lb, hs.dmg ? '#be123c' : '#92400e', '#fff', fs, W); }
    // HUD
    g.textAlign = 'left'; g.textBaseline = 'top'; g.font = `800 ${fs + 1}px system-ui,sans-serif`;
    const l1 = st.h > 0 ? `浸水の深さ ${hTxt(st.h)} ・ 流れ 秒速${fmt(st.v, 1)}m（時速${fmt(st.v * 3.6)}km）` : '浸水の深さ 0（津波が来る前）';
    const l2 = st.h <= 0 ? '' : st.xf > 60 ? `水が流れこみ続けています（${fmt(st.steadyT)}秒）…津波はなかなか引きません` : (tsc() > 1.01 ? `早送り ×${fmt(tsc(), 1)}` : '流れは実際の速さで動いています');
    const bwid = Math.min(W - 12, Math.max(g.measureText(l1).width, g.measureText(l2).width) + 16);
    g.fillStyle = 'rgba(15,23,42,.72)'; rr(g, 6, 6, bwid, l2 ? fs * 2.9 + 8 : fs * 1.5 + 8, 8); g.fill();
    g.fillStyle = '#fff'; g.fillText(l1, 14, 11, W - 28); g.font = `600 ${fs - 0.5}px system-ui,sans-serif`; g.fillStyle = '#bae6fd'; if (l2) g.fillText(l2, 14, 12 + fs * 1.45, W - 28);
  }

  // ---------- ② ふつうの波と津波 ----------
  let cmpFlood = 0, cmpLastT = 0;
  function cmpStep(dt) {
    st.ct += dt * st.cmpX;
    const eta = Math.sin(2 * Math.PI * st.ct / (st.Tt * 60));
    const ov = eta - 0.6;
    if (ov > 0) cmpFlood = Math.min(140, cmpFlood + Math.sqrt(G * ov) * dt * st.cmpX);
    else cmpFlood = Math.max(0, cmpFlood - 1.2 * dt * st.cmpX);
  }
  function drawCmp(now) {
    const [g, W, Hc] = fit($('tsCmp')); g.clearRect(0, 0, W, Hc);
    const fs = clamp(W / 50, 10.5, 13.5), tt = st.ct, half = Hc / 2;
    const XR = 300, SH = 180, X = x => x / XR * W;
    const bed = x => x < SH ? -6 + 6 * x / SH : Math.min(0.6, (x - SH) / 30);
    for (let k = 0; k < 2; k++) {
      const y0 = k * half, zs = half * 0.085, zy = y0 + half * 0.66, Y = z => zy - z * zs;
      g.save(); g.beginPath(); g.rect(0, y0, W, half); g.clip();
      const sky = g.createLinearGradient(0, y0, 0, y0 + half); sky.addColorStop(0, k ? '#c7d2fe' : '#bae6fd'); sky.addColorStop(1, '#f8fafc'); g.fillStyle = sky; g.fillRect(0, y0, W, half);
      let eta, wl;
      if (k === 0) {
        const L = G * st.Tw * st.Tw / (2 * Math.PI), ph = 2 * Math.PI * tt / st.Tw;
        eta = x => Math.sin(2 * Math.PI * x / L - ph) * clamp((SH + 6 - x) / 40, 0, 1) * 1.0;
        wl = SH + 9 * Math.sin(-ph + 2 * Math.PI * SH / L);
      } else { const e = Math.sin(2 * Math.PI * tt / (st.Tt * 60)); eta = () => e; wl = e >= 0.6 ? 198 + cmpFlood : SH + e * 30; }
      // 水
      g.fillStyle = k ? 'rgba(56,120,150,.85)' : 'rgba(56,160,210,.85)'; g.beginPath(); g.moveTo(0, y0 + half);
      for (let x = 0; x <= wl; x += 2) g.lineTo(X(x), Y(Math.max(eta(x), bed(x))));
      g.lineTo(X(wl), Y(bed(wl))); g.lineTo(X(wl), y0 + half); g.closePath(); g.fill();
      // 地面
      g.fillStyle = '#d6b98c'; g.beginPath(); g.moveTo(0, y0 + half); for (let x = 0; x <= XR; x += 3) g.lineTo(X(x), Y(bed(x))); g.lineTo(W, y0 + half); g.closePath(); g.fill();
      g.fillStyle = '#84cc16'; g.fillRect(X(198), Y(0.6), W - X(198), 3);
      // 陸の上の水（津波）
      if (k === 1 && cmpFlood > 0) { const e = eta(0), d = Math.max(0.08, e - 0.6); g.fillStyle = 'rgba(56,120,150,.8)'; g.fillRect(X(198), Y(0.6 + d), X(Math.min(XR, 198 + cmpFlood)) - X(198), d * zs); }
      // 家
      for (const hx of [225, 262]) { const bx = X(hx), bw = Math.max(12, W * 0.04), bh = bw * 0.8; g.fillStyle = '#fde68a'; g.fillRect(bx, Y(0.6) - bh, bw, bh); g.fillStyle = '#b45309'; g.beginPath(); g.moveTo(bx - 3, Y(0.6) - bh); g.lineTo(bx + bw / 2, Y(0.6) - bh * 1.6); g.lineTo(bx + bw + 3, Y(0.6) - bh); g.closePath(); g.fill(); }
      if (k === 1 && cmpFlood > 0) { const d = Math.max(0.08, eta(0) - 0.6); g.fillStyle = 'rgba(56,120,150,.55)'; g.fillRect(X(198), Y(0.6 + d), X(Math.min(XR, 198 + cmpFlood)) - X(198), d * zs); }
      // いつもの海面
      g.setLineDash([5, 4]); g.strokeStyle = 'rgba(15,23,42,.45)'; g.lineWidth = 1; g.beginPath(); g.moveTo(0, Y(0)); g.lineTo(X(SH), Y(0)); g.stroke(); g.setLineDash([]);
      g.font = `800 ${fs + 1}px system-ui,sans-serif`; g.textAlign = 'left'; g.textBaseline = 'top'; g.fillStyle = '#0f172a';
      g.fillText(k ? `🌊 津波（周期${st.Tt}分・高さ1m）` : `🌬 ふつうの波（周期${st.Tw}秒・高さ1m）`, 10, y0 + 8, W - 20);
      g.font = `600 ${fs - 0.5}px system-ui,sans-serif`; g.fillStyle = '#334155';
      g.fillText(k ? (cmpFlood > 0 ? '海全体が高くなり、水が陸に流れこみ続ける' : '海全体が、ゆっくり上がったり下がったりする') : '浜で行ったり来たりするだけ。すぐ引く', 10, y0 + 10 + fs * 1.5, W - 20);
      g.restore();
    }
    g.fillStyle = '#0f172a'; g.fillRect(0, half - 1, W, 2);
    const m = Math.floor(tt / 60), sc = Math.floor(tt % 60); g.font = `800 ${fs}px system-ui,sans-serif`; const tx = `⏱ ${m}分${String(sc).padStart(2, '0')}秒`; const twd = g.measureText(tx).width + 14;
    g.fillStyle = 'rgba(15,23,42,.8)'; rr(g, W - twd - 6, half - fs - 5, twd, fs * 2 + 10 - fs, 8); g.fill(); g.fillStyle = '#fff'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(tx, W - twd + 1, half);
  }
  function cmpDom() {
    const Lw = G * st.Tw * st.Tw / (2 * Math.PI), Lt = st.Tt * 60 * Math.sqrt(G * 100) / 1000;
    $('tsTwV').textContent = st.Tw + '秒'; $('tsTtV').textContent = st.Tt + '分';
    $('kL').textContent = `約${fmt(Lw)}m ／ 約${fmt(Lt)}km`; $('kLs').textContent = `ふつうの波 ／ 津波（約${fmt(Lt * 1000 / Lw)}倍）`;
    $('kP').textContent = `${fmt(st.Tw / 2, 1)}秒 ／ ${fmt(st.Tt / 2, 1)}分`; $('kPs').textContent = `ふつうの波 ／ 津波（${fmt(st.Tt * 60 / st.Tw)}倍）`;
    [...$('tsSp').querySelectorAll('button[data-x]')].forEach(b => b.classList.toggle('on', +b.dataset.x === st.cmpX));
  }
  let lastKN = '';
  function cmpCount() { const a = Math.floor(st.ct / st.Tw + 0.75), b = Math.floor(st.ct / (st.Tt * 60) + 0.75), k = a + '/' + b; if (k !== lastKN) { lastKN = k; $('kN').textContent = `${fmt(a)}回 ／ ${fmt(b)}回`; $('kNs').textContent = 'ふつうの波 ／ 津波'; } }

  // ---------- ③ 逃げる ----------
  const escNow = () => { const dist = st.dest === 'hill' ? st.d1 : st.d2; return { dist, walk: st.walk, delay: st.delay, arrive: st.arrive }; };
  function escEnd() { const o = escNow(), r = escapeCalc(o); return Math.max(o.arrive, r.ok ? r.needMin : 0) + 1.5; }
  function drawEsc() {
    const [g, W, Hc] = fit($('tsEsc')); const fs = clamp(W / 50, 10.5, 13.5), o = escNow(), r = escapeCalc(o), t = st.et;
    const gy = Hc * 0.74, maxD = Math.max(st.d1, st.d2) * 1.18, x0 = W * 0.2, X = d => x0 + d / maxD * (W - x0 - 8);
    const sky = g.createLinearGradient(0, 0, 0, gy); sky.addColorStop(0, '#bfdbfe'); sky.addColorStop(1, '#f0f9ff'); g.fillStyle = sky; g.fillRect(0, 0, W, Hc);
    // 高台
    const hxp = X(st.d1), hh = Hc * 0.3; g.fillStyle = '#65a30d'; g.beginPath(); g.moveTo(hxp - W * 0.07, gy); g.quadraticCurveTo(hxp - W * 0.02, gy - hh, hxp + W * 0.02, gy - hh); g.lineTo(W, gy - hh); g.lineTo(W, gy); g.closePath(); g.fill();
    // ビル
    const bxp = X(st.d2), bw = Math.max(18, W * 0.045), bh = Hc * 0.36; g.fillStyle = '#cbd5e1'; g.fillRect(bxp - bw / 2, gy - bh, bw, bh); g.strokeStyle = '#475569'; g.lineWidth = 1.2; g.strokeRect(bxp - bw / 2, gy - bh, bw, bh);
    g.fillStyle = '#64748b'; for (let f = 0; f < 4; f++) for (let c = 0; c < 2; c++) g.fillRect(bxp - bw / 2 + bw * (0.16 + c * 0.42), gy - bh + bh * (0.08 + f * 0.22), bw * 0.26, bh * 0.1);
    // 地面・海
    g.fillStyle = '#a8a29e'; g.fillRect(x0 - W * 0.06, gy, W, Hc - gy); g.fillStyle = '#d6b98c'; g.fillRect(0, gy + 6, x0 - W * 0.06, Hc);
    g.fillStyle = '#38a0d2'; g.fillRect(0, gy + 2, x0 - W * 0.06, Hc);
    // 家（出発点）
    const hw = Math.max(16, W * 0.04); g.fillStyle = '#fde68a'; g.fillRect(x0 - hw / 2, gy - hw * 0.8, hw, hw * 0.8); g.fillStyle = '#b45309'; g.beginPath(); g.moveTo(x0 - hw / 2 - 3, gy - hw * 0.8); g.lineTo(x0, gy - hw * 1.4); g.lineTo(x0 + hw / 2 + 3, gy - hw * 0.8); g.closePath(); g.fill();
    // 津波
    const arrived = t >= o.arrive;
    if (arrived) { const k = clamp((t - o.arrive) / 1.2, 0, 1), wh = Hc * 0.13 * k; g.fillStyle = 'rgba(56,120,150,.78)'; g.fillRect(0, gy - wh, Math.min(hxp - W * 0.05, lerp(x0 - W * 0.06, hxp - W * 0.05, k)), wh + Hc); }
    else { const k = clamp(t / o.arrive, 0, 1), wx = lerp(-W * 0.1, x0 - W * 0.07, k * k); g.fillStyle = 'rgba(30,90,130,.9)'; g.beginPath(); g.moveTo(0, gy + 2); g.lineTo(wx, gy + 2); g.quadraticCurveTo(wx - 6, gy - 12, wx - W * 0.08, gy - 5); g.lineTo(0, gy - 3); g.closePath(); g.fill(); }
    // 人
    const walked = clamp((t - o.delay) * 60 * o.walk, 0, o.dist), done = walked >= o.dist, caught = arrived && !r.ok;
    const dshow = caught ? r.reachedM : walked, px = X(dshow), top = st.dest === 'hill' ? gy - hh : gy - bh, PH = Math.max(22, Hc * 0.11);
    const onTop = (done && !caught) || (r.ok && walked >= o.dist), py = onTop ? top : gy;
    pict(g, onTop && st.dest === 'hill' ? px + W * 0.03 : px, py, PH, caught ? '#be123c' : '#0f766e', caught);
    const msg = caught ? `⚠ あと${fmt(o.dist - r.reachedM)}m とどかない` : onTop ? '✓ 高い所に着いた' : t < o.delay ? `まだ出発していない（あと${fmt(Math.max(0, o.delay - t), 1)}分）` : `移動中 ${fmt(walked)}m`;
    tag(g, px, py - PH - 5, msg, caught ? '#be123c' : onTop ? '#065f46' : '#334155', '#fff', fs, W);
    g.font = `800 ${fs}px system-ui,sans-serif`; g.textAlign = 'center'; g.textBaseline = 'top'; g.fillStyle = '#fff';
    g.fillText(`⛰ ${fmt(st.d1)}m`, clamp(hxp + W * 0.05, 40, W - 40), gy + 6); g.fillStyle = '#0f172a'; g.fillText(`🏢 ${fmt(st.d2)}m`, clamp(bxp, 36, W - 36), gy + 6 + (Math.abs(hxp - bxp) < 70 ? fs * 1.4 : 0));
    // 時計
    g.textAlign = 'left'; g.font = `800 ${fs + 1}px system-ui,sans-serif`; const c1 = `⏱ 地震から ${fmt(Math.min(t, 99), 1)}分`, c2 = arrived ? '🌊 津波がとどいた' : `🌊 津波まで あと${fmt(Math.max(0, o.arrive - t), 1)}分`;
    const bwid = Math.min(W - 12, Math.max(g.measureText(c1).width, g.measureText(c2).width) + 16); g.fillStyle = 'rgba(15,23,42,.75)'; rr(g, 6, 6, bwid, fs * 3 + 10, 8); g.fill();
    g.fillStyle = '#fff'; g.fillText(c1, 14, 11); g.fillStyle = arrived ? '#fca5a5' : '#bae6fd'; g.fillText(c2, 14, 12 + fs * 1.5);
  }
  function escDom() {
    $('eD1V').textContent = fmt(st.d1) + 'm'; $('eD2V').textContent = fmt(st.d2) + 'm'; $('eWV').textContent = `秒速${fmt(st.walk, 2)}m（時速${fmt(st.walk * 3.6, 1)}km）`;
    $('eDlV').textContent = st.delay + '分後'; $('eAV').textContent = st.arrive + '分後';
    const r1 = escapeCalc({ dist: st.d1, walk: st.walk, delay: st.delay, arrive: st.arrive }), r2 = escapeCalc({ dist: st.d2, walk: st.walk, delay: st.delay, arrive: st.arrive });
    const line = r => `歩く時間 ${fmt(r.walkMin, 1)}分 → 地震の${fmt(r.needMin, 1)}分後に着く。<b style="color:${r.ok ? '#047857' : '#be123c'}">${r.ok ? `間に合う（よゆう${fmt(r.marginMin, 1)}分）` : `間に合わない（${fmt(-r.marginMin, 1)}分おそい）`}</b>`;
    $('eR1').innerHTML = line(r1); $('eR2').innerHTML = line(r2);
    const r = st.dest === 'hill' ? r1 : r2, nm = st.dest === 'hill' ? '高台' : '津波避難ビル', el = $('eRes'); el.classList.toggle('ng', !r.ok);
    let tip = '';
    if (!r.ok) { if (st.dest === 'hill' && r2.ok) tip = '近くの津波避難ビルなら間に合います。「遠く」より「高く」。'; else if (st.delay > 0 && escapeCalc({ dist: st.dest === 'hill' ? st.d1 : st.d2, walk: st.walk, delay: 0, arrive: st.arrive }).ok) tip = 'ゆれがおさまってすぐ出発すれば間に合います。「ゆれたらすぐ高い所へ」。'; else tip = 'もっと近くに、高い所や津波避難ビルがないか、ハザードマップでさがしておきましょう。'; }
    else if (r.marginMin < 5) tip = 'よゆうは少しだけ。津波は予想より早く来ることもあります。出発をもっと早く。'; else tip = '間に合っても、津波は何回も来ます。警報・注意報が解除されるまで、もどりません。';
    el.innerHTML = (r.ok ? `✓ ${nm}に、津波がとどく${fmt(r.marginMin, 1)}分前に着けます。` : `⚠ ${nm}まで、あと${fmt(st.dest === 'hill' ? st.d1 - r.reachedM : st.d2 - r.reachedM)}mの所で津波がとどきます。`) + `<small>${tip}</small>`;
    [...$('tsDest').querySelectorAll('button[data-d]')].forEach(b => b.classList.toggle('on', b.dataset.d === st.dest));
    [...$('eWP').querySelectorAll('button')].forEach(b => b.classList.toggle('on', Math.abs(+b.dataset.w - st.walk) < 0.005));
    [...$('eDP').querySelectorAll('button')].forEach(b => b.classList.toggle('on', +b.dataset.m === st.delay));
  }
  function escPlay() { st.et = 0; st.eRun = true; st.eDone = false; if (st.calm) { st.et = escEnd(); st.eRun = false; st.eDone = true; } }
  function escChanged() { escDom(); st.eRun = false; st.et = escEnd(); st.eDone = true; }

  // ---------- ① の表示 ----------
  const STG = [
    ['人：ふんばらないと立っていられない', 'このページのモデル（設定）。気象庁は「0.2〜0.3mでも危険」と説明', c => c.ratio >= 0.5],
    ['人：立っていられない', '水が押す力が、足でふんばれる力をこえる（設定）', c => c.ratio >= 1],
    ['車が流されるほどの力になる', '深さ50cm〜（内閣府 広報誌「ぼうさい」）', c => c.carFloats],
    ['木造の家が部分的にこわれはじめる', '深さ1m〜（気象庁「津波波高と被害程度」）', c => c.house >= 1],
    ['木造の家が全面的にこわれる', '深さ2m〜（気象庁 同上）', c => c.house >= 2],
  ];
  function dom() {
    const c = calc(st.h, st.v);
    $('tsHV').textContent = st.h <= 0 ? '0（津波なし）' : hTxt(st.h) + (st.h < 1 ? `（${fmt(st.h, 2)}m）` : '');
    $('tsVV').textContent = `秒速${fmt(st.v, 1)}m（時速${fmt(st.v * 3.6)}km）`;
    $('tsH').value = st.hi; $('tsV').value = st.v; $('tsAuto').checked = st.auto; $('tsCalm').checked = st.calm;
    [...$('tsHP').querySelectorAll('button')].forEach(b => b.classList.toggle('on', Math.abs(+b.dataset.h - st.h) < 1e-6));
    const set = (id, cls) => { $(id).className = cls; };
    $('rP').textContent = st.h <= 0 ? '―' : c.personState; $('rPs').textContent = st.h <= 0 ? '' : (st.h >= P.ht ? '水の深さが身長をこえる' : `ふんばれる力の${c.ratio > 9.9 ? '10倍以上' : fmt(c.ratio * 100) + '%'}（設定）`); set('cP', c.person === 2 ? 'lv2' : c.person === 1 ? 'lv1' : '');
    $('rC').textContent = st.h <= 0 ? '―' : c.carFloats ? '流される' : '流されるほどではない'; $('rCs').textContent = '50cmで車が流されるほどの力（内閣府）'; set('cC', c.carFloats ? 'lv2' : '');
    $('rH').textContent = st.h <= 0 ? '―' : c.houseState; $('rHs').textContent = '1mで部分破壊・2mで全面破壊（気象庁）'; set('cH', c.house === 2 ? 'lv2' : c.house === 1 ? 'lv1' : '');
    $('rB').textContent = st.h <= 0 ? '―' : (st.h <= 4 ? '持ちこたえる' : '表からは決められない'); $('rBs').textContent = st.h <= 4 ? '気象庁の表のとおり' : '「持ちこたえる」は4〜8mのあいだまで（気象庁の表）。絵ではたおれません'; set('cB', st.h > 4 ? 'lv1' : '');
    // 力
    $('fKg').textContent = st.h <= 0 ? '0' : `${kgTxt(c.kgf)}分（${fmt(c.force)}N）`;
    const pos = k => clamp(Math.log10(Math.max(k, 1)) / 4, 0, 1) * 100;
    $('fBar').style.left = pos(c.kgf) + '%';
    const limKg = c.ratio > 0 && isFinite(c.ratio) ? c.kgf / c.ratio : 0; $('fLim').style.left = `calc(${pos(limKg)}% - 1px)`; $('fLim').style.display = limKg >= 1 ? '' : 'none';
    $('fTxt').innerHTML = st.h <= 0 ? '深さを上げると、水が押す力が出ます。' : `深さ${hTxt(st.h)}・秒速${fmt(st.v, 1)}mの流れは、人の体を<b>${kgTxt(c.kgf)}の物で横から押し続ける</b>のと同じ力です。${limKg >= 0.05 ? `黒い線は、この深さで人がふんばれる力（${kgTxt(limKg)}分・設定）。` : 'この深さでは体が浮いてしまい、足でふんばることができません。'}はば1mのかべが流れを受け止めると、${kgTxt(c.wallPerM / G)}分の力になります（計算値）。`;
    $('fEq').textContent = st.h <= 0 ? 'F = 1/2 × ρ × Cd × A × v²' : `F = 1/2 × ${fmt(P.rho)} × ${P.cd} ×（${P.bw} × ${fmt(Math.min(st.h, P.ht), 2)}）× ${fmt(st.v, 1)}² = ${fmt(c.force)}N ≒ ${fmt(c.kgf, c.kgf < 10 ? 1 : 0)}kg分`;
    $('tsStages').innerHTML = STG.map((s, i) => `<li class="${s[2](c) ? 'on' : ''}"><i>${i + 1}</i><span>${s[0]}<small>${s[1]}</small></span></li>`).join('');
    let n;
    if (st.h <= 0) n = '深さのスライダーを動かすと、津波が流れこみます。';
    else if (c.house === 2) n = `深さ${hTxt(st.h)}：木造の家が全面的にこわれる深さです。${st.h > 3 ? '大津波警報（3mをこえる）で想定される「木造の家が全壊・流失」にあたります。' : ''}がんじょうで高い建物の上か、高台にいなければ助かりません。`;
    else if (c.house === 1) n = `深さ${hTxt(st.h)}：木造の家が部分的にこわれはじめます。内閣府の被害想定は、1mで「津波に巻きこまれた人のすべてが亡くなる」と仮定しています。`;
    else if (c.carFloats) n = `深さ${hTxt(st.h)}：ひざくらいの深さでも、車が流されるほどの力があります。車で逃げていても安全ではありません。`;
    else if (c.person >= 1) n = `深さ${hTxt(st.h)}：ひざ下ほどの深さでも、流れが速いと${c.person === 2 ? '立っていられません' : 'ふんばらないと立っていられません'}。気象庁は「0.2〜0.3mほどの津波でも、たいへん危険」と説明しています。`;
    else n = `深さ${hTxt(st.h)}：このモデルでは立っていられますが、安全という意味ではありません。本当の津波では、足もとが見えず、漂流物も流れてきます。`;
    if (!st.auto) n += '（流れの速さは自分で決めた値です）';
    $('tsNote').textContent = n;
    $('tsEnd').innerHTML = '<b>まとめ</b>：津波は「高い波」ではなく、<b>おし寄せ続ける流れ</b>です。ひざ下の深さでも人は流され、50cmで車が、2mで木造の家が流されます。津波を見てからでは間に合いません。<b>ゆれたらすぐ、遠くより高い所へ</b>。';
  }
  let rsT = 0;
  function changed(now) {
    if (st.auto) st.v = clamp(Math.round(vLong(st.h) * 10) / 10, 0.2, 12);
    dom(); reset();
    if (st.calm) { st.xf = 999; st.run = false; settle(); } else { st.run = true; }
  }
  function settle() { st.xf = 999; for (let i = 0; i < 60; i++) step(0.1); st.xf = 999; }
  function setH(h) { let bi = 0; DV.forEach((d, i) => { if (Math.abs(d - h) < Math.abs(DV[bi] - h)) bi = i; }); st.hi = bi; st.h = DV[bi]; changed(); }

  // ---------- ループ ----------
  const VIS = { tsTown: true, tsCmp: true, tsEsc: true };
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => es.forEach(e => VIS[e.target.id] = e.isIntersecting), { rootMargin: '80px' }); Object.keys(VIS).forEach(id => io.observe($(id))); }
  let last = 0;
  function loop(now) {
    const dt = Math.min(0.05, (now - last) / 1000 || 0); last = now;
    if (VIS.tsTown) { if (st.run && !st.calm) step(dt); drawTown(now); }
    if (VIS.tsCmp) { if (!st.calm || st.cmpPlay) cmpStep(dt); cmpCount(); drawCmp(now); }
    if (VIS.tsEsc) { if (st.eRun) { st.et += dt * escEnd() / 8; if (st.et >= escEnd()) { st.et = escEnd(); st.eRun = false; st.eDone = true; } } drawEsc(); }
    requestAnimationFrame(loop);
  }

  // ---------- 操作 ----------
  $('tsH').addEventListener('input', e => { st.hi = +e.target.value; st.h = DV[st.hi]; changed(); });
  $('tsHP').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setH(+b.dataset.h); });
  $('tsV').addEventListener('input', e => { st.auto = false; st.v = +e.target.value; changed(); });
  $('tsAuto').addEventListener('change', e => { st.auto = e.target.checked; changed(); });
  $('tsCalm').addEventListener('change', e => { st.calm = e.target.checked; changed(); });
  $('tsPlay').addEventListener('click', () => { reset(); if (st.calm) settle(); else st.run = true; });
  $('tsTw').addEventListener('input', e => { st.Tw = +e.target.value; cmpDom(); });
  $('tsTt').addEventListener('input', e => { st.Tt = +e.target.value; cmpDom(); });
  $('tsSp').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if (b.id === 'tsCmpRe') { st.ct = 0; cmpFlood = 0; } else { st.cmpX = +b.dataset.x; st.cmpPlay = true; } cmpDom(); });
  $('tsDest').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if (b.id === 'tsEscPlay') { escPlay(); return; } st.dest = b.dataset.d; escDom(); escPlay(); });
  $('eD1').addEventListener('input', e => { st.d1 = +e.target.value; escChanged(); });
  $('eD2').addEventListener('input', e => { st.d2 = +e.target.value; escChanged(); });
  $('eW').addEventListener('input', e => { st.walk = +e.target.value; escChanged(); });
  $('eDl').addEventListener('input', e => { st.delay = +e.target.value; escChanged(); });
  $('eA').addEventListener('input', e => { st.arrive = +e.target.value; escChanged(); });
  $('eWP').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.walk = +b.dataset.w; $('eW').value = st.walk; escDom(); escPlay(); } });
  $('eDP').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.delay = +b.dataset.m; $('eDl').value = st.delay; escDom(); escPlay(); } });
  if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { if (e.matches) { st.calm = true; changed(); } });

  // ---------- シェア ----------
  function shareText() {
    const c = calc(st.h, st.v);
    if (st.h <= 0) return '🌊 津波は深さ50cmでも、なぜ人や車を流す？ 深さと流れの速さを変えて、町に津波を流してたしかめよう。';
    return `🌊 津波の深さ${hTxt(st.h)}・秒速${fmt(st.v, 1)}mの流れ → 人は「${c.personState}」（${kgTxt(c.kgf)}分の力）、車は${c.carFloats ? '流される' : 'まだ流されない'}、木造の家は${c.houseState}。ゆれたらすぐ、遠くより高い所へ。`;
  }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- はじめる ----------
  if (st.calm) st.cmpX = 1;
  reset(); changed(); cmpDom(); escDom(); st.et = escEnd();
  requestAnimationFrame(loop);
  window.__t = {
    calc, escapeCalc, vLong, DV, P,
    set(o) {
      o = o || {};
      if (o.calm != null) st.calm = !!o.calm;
      if (o.speed != null) { st.auto = false; st.v = clamp(+o.speed, 0.2, 12); } else if (o.auto != null) st.auto = !!o.auto; else if (o.depth != null) st.auto = true;
      if (o.depth != null) { let bi = 0; DV.forEach((d, i) => { if (Math.abs(d - o.depth) < Math.abs(DV[bi] - o.depth)) bi = i; }); st.hi = bi; st.h = DV[bi]; }
      changed(); if (o.settle) { st.run = false; settle(); }
      return calc(st.h, st.v);
    },
    snap(sec, tms) { reset(); const n = Math.round((sec == null ? 30 : +sec) / 0.05); for (let i = 0; i < n; i++) step(0.05); st.run = false; const c0 = st.calm; st.calm = true; drawTown(0); st.calm = c0; drawTown(tms || 1234); drawCmp(0); drawEsc(); return { xf: st.xf, carX: car.x, houseDmg: hs.dmg, camW: cam.w }; },
    run(sec) { reset(); const n = Math.round((sec == null ? 30 : +sec) / 0.05); for (let i = 0; i < n; i++) step(0.05); st.run = false; return { xf: st.xf, carX: car.x, carFloat: car.fl, houseDmg: hs.dmg, debris: debris.length }; },
    escape(o) {
      o = o || {};
      if (o.dest) st.dest = o.dest === 'bldg' ? 'bldg' : 'hill';
      if (o.dist != null) { if (st.dest === 'hill') st.d1 = +o.dist; else st.d2 = +o.dist; }
      if (o.walk != null) st.walk = +o.walk; if (o.delay != null) st.delay = +o.delay; if (o.arrive != null) st.arrive = +o.arrive;
      $('eD1').value = st.d1; $('eD2').value = st.d2; $('eW').value = st.walk; $('eDl').value = st.delay; $('eA').value = st.arrive; escChanged();
      return escapeCalc(escNow());
    },
    cmp(o) { o = o || {}; if (o.Tw) st.Tw = +o.Tw; if (o.Tt) st.Tt = +o.Tt; if (o.x) st.cmpX = +o.x; if (o.t != null) { st.ct = 0; cmpFlood = 0; const n = Math.round(+o.t / 0.5); const keep = st.cmpX; st.cmpX = 1; for (let i = 0; i < n; i++) cmpStep(0.5); st.cmpX = keep; } cmpDom(); return { t: st.ct, flood: cmpFlood, eta: Math.sin(2 * Math.PI * st.ct / (st.Tt * 60)) }; },
    get s() { return { depth: st.h, speed: st.v, auto: st.auto, calm: st.calm, run: st.run, xf: st.xf, car: { ...car }, house: { ...hs }, debris: debris.length, cam: { ...cam }, dest: st.dest, d1: st.d1, d2: st.d2, walk: st.walk, delay: st.delay, arrive: st.arrive, et: st.et, share: shareText(), res: calc(st.h, st.v) }; },
  };
})();
"""
JS = JS.replace("__P__", json.dumps(P_JS)).replace("__DV__", json.dumps(DV))
BODY = BODY.replace("__DVMAX__", str(len(DV) - 1))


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
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL
                  if os.path.isfile(os.path.join(ROOT, "sims", s, "index.html")))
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
    <p class="ts-note" style="font-weight:400">{esc(NOTE)}</p>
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
    print(f"  人が「ふんばらないと×」になる深さ（√gh）: {H_HALF:.3f}m ／「立っていられない」: {H_FULL:.3f}m")
    for h in (0.3, 0.5, 1.0, 2.0):
        F, r = person(h, vlong(h))
        print(f"  h={h}m v={vlong(h):.3f}m/s  F={F:.1f}N = {kg(F):.1f}kgf  ratio={r:.2f}  wall/m={RHO * h * vlong(h) ** 2:.0f}N")
