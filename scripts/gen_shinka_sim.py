# -*- coding: utf-8 -*-
"""進化シミュレーター（2026-08 公開 → 2026-12-10 同じURLのまま作り直し）
   sims/shinka-sim/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_shinka_sim.py
   ① 箱庭（生き物が食べて・分裂して・突然変異する。速さ＝ひれ、大きさ＝体、視野＝目、家系＝色が見た目に出る）
   ② 環境を変える（エサの量・かたより・寒さ・天敵・突然変異・氷河期・プリセット6つ）
   ③ グラフ（個体数と家系の広がり／形質の平均／形質の分布）
   ④ 実験カード（予想→実行→くらべる世界と比べる。5枚）
   ※ 前のページ（2026-08）の機能＝エサの豊富さ・突然変異の大きさ・氷河期・一時停止・最初から・個体数と速さのグラフ・
      個体数/世代/平均の速さ/平均の大きさ・絶滅の表示・シェア は全部残している。
   ※ MEAS（プリセットごとの結果の表）は、このページのモデルを20回ずつ動かして測った値。モデルの定数 K を変えたら測り直す
      （ブラウザのコンソールで __t.trial({food:8}, 14000, 20) など）。"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "shinka-sim"
NAME = "進化シミュレーター"
CAT = "ふしぎ・現象"
TITLE = "進化シミュレーター｜食べて、増えて、突然変異。生き物が勝手に進化する箱（自然選択を環境とグラフで体験）｜シミュラボ"
DESC = ("自然選択をブラウザで再現する無料シミュレーター。生き物たちが食べて増えて突然変異するうち、「速さ」「大きさ」「感知力（視野）」が勝手に進化していきます。"
        "エサを減らすと進化はどう変わる？ 天敵や寒さを入れると、どの形質が残る？ 個体数・形質の平均・分布のグラフと実験カードで、ダーウィンの自然選択をゲーム感覚で体感。"
        "中3理科「生物の種類の多様性と進化」の学習にも。")
OG_T = "進化シミュレーター｜生き物が勝手に進化する箱"
OG_D = "食べて、増えて、突然変異。エサ・天敵・寒さを変えると、残る「速さ」「大きさ」「視野」が変わっていく様子を観察。"
H1 = "進化シミュレーター"
LEAD = ("この箱の中の生き物は、エサを食べ、エネルギーがたまると分裂し、子はときどき親と少しだけちがう。それだけの決まりで生きています。"
        "だれも命令していないのに、群れの「速さ」「大きさ」「視野」が世代を重ねるごとに変わっていきます。これが進化です。"
        "エサを減らしたり、天敵を入れたり、寒くしたりして、どの形質が残るかをたしかめましょう。")
NOTE = ("💌 このページは2026年8月に公開した「進化シミュレーター」を、「進化」のリクエストにこたえて作り直したものです。"
        "環境を変える操作、世代とともに動くグラフ、予想してからたしかめる実験カードを足しました。"
        "生き物の動き方やエネルギーの数字は、このページで決めた設定（めやす）です。くわしくは下の解説に書いています。")

# ---------- モデルの定数（JS にそのまま渡す。全部このページで決めた設定＝めやす） ----------
K = {
    "V0": 1.15,          # 速さ×1 の生き物が1コマに進む長さ
    "EAT": 13,           # エサ1つのエネルギー
    "SPLIT": 60, "SPLIT_COST": 32, "CHILD_E": 30, "START_E": 34,   # 分裂するエネルギー／親がへる分／子のはじめ／最初の生き物
    "BASE": 0.03,        # じっとしていても使うエネルギー（1コマ）
    "MOVE": 0.032,       # 大きい体を保つ（×大きさ³）
    "FIN": 0.09,         # ひれを動かす（×速さ²）
    "EYE": 0.010,        # 目を使う（×視野÷はじめの視野）
    "COLD": 0.12,        # 寒さで熱がにげる（×寒さ÷大きさ）
    "FOOD_K": 3.5, "FOOD_MAX": 600, "ICE": 0.32,   # エサが出る数＝豊富さ÷20×FOOD_K こ／コマ、氷河期はその ICE 倍
    "LIFE": 520,         # 寿命（コマ。1ぴきごとに ±20%）
    "N0": 48, "F0": 100, "SENSE0": 42, "POP_MAX": 600,
    "FAM": 8,            # はじめの家系（色）の数
    "PATCH": 3, "PATCH_SD": 34, "PATCH_MOVE": 900,   # エサ場の数／広がり／場所が変わるまでのコマ
    "PRED_V": 1.8, "PRED_SEE": 80, "PRED_CATCH": 9, "PRED_REST": 8, "PRED_CHASE": 240,   # 天敵の速さ／見える距離／つかまえる距離／食後の休み／あきらめるまで
    "CELL": 48,
    "S_MIN": 0.35, "S_MAX": 3.0, "Z_MIN": 0.35, "Z_MAX": 2.4, "E_MIN": 14, "E_MAX": 170,   # 速さ・大きさ・視野の下限と上限
}
EXP_T = 14000            # 実験カード1回の長さ（コマ）
MEAS_T, MEAS_N = 14000, 20

# ---------- 測った結果（このページのモデルを MEAS_N 回ずつ、MEAS_T コマ動かした平均。up = ふつうの世界（同じ乱数の種）より5%より大きく上がった回数） ----------
# name, env, 個体数, 世代, 速さ, 大きさ, 視野(×), [速さ up/down], [大きさ up/down], [視野 up/down]
MEAS = [
    {"key": "base", "name": "🌿 ふつうの世界", "cond": "エサ17・天敵なし・あたたかい", "pop": 119.0, "gen": 58.9, "spd": 1.571, "size": 0.823, "sense": 0.966, "memo": "（くらべるもとの世界）"},
    {"key": "scarce", "name": "🍂 エサが少ない世界", "cond": "エサ8", "pop": 57.0, "gen": 57.1, "spd": 1.612, "size": 0.805, "sense": 1.117, "memo": "視野が上がった：20回中19回"},
    {"key": "rich", "name": "🍀 エサが豊富な世界", "cond": "エサ28", "pop": 206.9, "gen": 58.9, "spd": 1.487, "size": 0.846, "sense": 0.817, "memo": "視野が下がった：20回中19回"},
    {"key": "clump", "name": "🪸 エサがかたまった世界", "cond": "かたより90%", "pop": 120.8, "gen": 78.7, "spd": 1.543, "size": 1.120, "sense": 1.004, "memo": "大きさが上がった：20回中18回"},
    {"key": "pred", "name": "🦈 天敵がいる世界", "cond": "天敵6ぴき", "pop": 79.2, "gen": 77.8, "spd": 2.086, "size": 0.860, "sense": 1.213, "memo": "速さが上がった：20回中19回／視野が上がった：20回中16回"},
    {"key": "cold", "name": "❄ 寒い世界", "cond": "寒さ1（とても寒い）", "pop": 57.3, "gen": 74.9, "spd": 2.248, "size": 1.200, "sense": 1.271, "memo": "大きさが上がった：20回中20回／速さが上がった：20回中20回"},
    {"key": "ice", "name": "🧊 氷河期", "cond": "エサ17×0.32", "pop": 38.5, "gen": 57.1, "spd": 1.538, "size": 0.853, "sense": 1.199, "memo": "視野が上がった：20回中19回"},
]
DRIFT = {"mean": 2.15, "max": 4}   # ふつうの世界で MEAS_T コマあとに残った家系の数（20回の平均と最大。はじめは8）

FAQ = [
    ("これは本当の進化と同じ？",
     "原理は同じです。変異（子が親と少しちがう）・遺伝（そのちがいが子に受けつがれる）・選択（子を残しやすさに差がある）という、自然選択の3つの要素をそのまま決まりにしています。"
     "生物学の授業で使われるモデルと同じ考え方です。ただし、実際の生物はもっと多くの遺伝子と環境のえいきょうを受けます。"),
    ("だれかが進化の方向を決めているの？",
     "いいえ。プログラムは、どの形質が「良い」かを知りません。生き残って子を残した生き物の形質が、次の世代で自然と増える。それだけで向きが生まれるのが自然選択です。"
     "進化は、目的に向かって進むのではありません。"),
    ("環境を変えると、どうして残る形質が変わるの？",
     "どの形質が子を残しやすいかは、環境で決まるからです。このシミュレーターでは、エサが少ないと視野の広い生き物が、天敵がいると速い生き物が、寒いと大きい生き物が残りやすくなります。"
     "同じ形質でも、ある環境では有利、別の環境では不利になります。"),
    ("生き物は、一生のうちに進化するの？",
     "いいえ。1ぴきの生き物の速さ・大きさ・視野は、生まれてから死ぬまで変わりません。変わるのは、世代を重ねたときの群れ全体の平均です。進化するのは個体ではなく、集団です。"),
    ("突然変異って何？",
     "親から子へ形質を伝える設計図（遺伝子）が、コピーされるときにたまたま変わることです。このシミュレーターでは、子が生まれるときに決まった確率で、速さ・大きさ・視野が少しだけずれます。"
     "ずれる向きはでたらめで、役に立つ向きにだけ起こるわけではありません。"),
    ("遺伝的浮動（いでんてきふどう）って何？",
     "有利・不利に関係なく、ぐうぜんで集団の中の割合が変わることです。このシミュレーターの家系の色は、生き残りにまったく関係しません。"
     "それでも、たまたま子を多く残した家系が広がり、ほかの家系は消えていきます。実験カード4でたしかめられます。"),
    ("色の違いは何？",
     "はじめは、8つの家系（同じ先祖の子孫）を色で分けています。家系の色は生き残りに関係しません。「色の意味」のボタンで、速さ・大きさ・視野の色分けにも切りかえられます。"
     "そのときは、青緑＝低い、赤＝高い、です。群れ全体の色が変わっていけば、それが進化です。"),
    ("絶滅してしまったら？",
     "それも自然選択の結果のひとつです。「↺ 最初から」で新しい群れをまき直せます。エサを増やすか、寒さや天敵を弱めてから、もう一度ためしてみましょう。"),
    ("中学校の理科とは、どうつながるの？",
     "中学3年の「生物の種類の多様性と進化」では、今いる多様な生物は、過去の生物が長い時間をかけて変化して生じたものだと学びます。"
     "このシミュレーターは、その「世代を重ねて変化する」しくみ（自然選択）を体験するものです。しくみそのものは、高校の生物でくわしく学びます。"),
    ("データは送信されますか？",
     "いいえ。シミュレーションはすべてブラウザの中で動きます。"),
]
REL = [("jiko-fukusei", "🤖", "自己複製シミュレーター"), ("shokumotsu-rensa", "🌿", "食物連鎖ピラミッドのシミュレーター"),
       ("mendel-iden", "🌱", "遺伝の規則性シミュレーター（メンデルの交配実験）"), ("iden-fudou", "🎲", "遺伝的浮動とハーディー・ワインベルグの法則のシミュレーター"),
       ("lotka-volterra", "🦊", "キツネとウサギ 増減シミュレーター"), ("rika-ichimon-ittou", "📝", "中学理科 一問一答"),
       ("jibun-seimei", "🧫", "自分だけの生きものを作る"), ("life", "🦠", "ライフゲーム"),
       ("forest-fire", "🔥", "森林火災シミュレーター"), ("jutai", "🚗", "渋滞は勝手に生まれる")]

QUIZ = [
    ("問1　自然選択の3つの要素は？",
     "<b>変異・遺伝・選択</b>。子が親と少しちがい（変異）、そのちがいが子に受けつがれ（遺伝）、子を残しやすさに差がある（選択）と、集団の形質は世代ごとに変わっていきます。"),
    ("問2　このシミュレーターで天敵を入れると、どの形質が上がりやすい？",
     "<b>速さ</b>。おそい生き物から先に食べられるので、速い生き物の子孫が増えます。"),
    ("問3　1ぴきの生き物が、一生のうちに速くなることはある？",
     "<b>ない</b>。1ぴきの形質は生まれてから変わりません。変わるのは、世代を重ねたときの群れの平均です。進化するのは集団です。"),
    ("問4　有利・不利に関係なく、ぐうぜんで集団の中の割合が変わることを何という？",
     "<b>遺伝的浮動（いでんてきふどう）</b>。家系の色は生き残りに関係しないのに、たまたま子を多く残した家系が広がります。"),
    ("問5　突然変異は、生き物が「必要だ」と思った向きに起こる？",
     "<b>起こらない</b>。突然変異の向きはでたらめです。たまたま環境に合った変異をもつ生き物が、子を多く残します。"),
]


def fmt(v, d=2): return f"{v:.{d}f}"


def meas_table():
    rows = ""
    for m in MEAS:
        rows += (f"<tr><td><b>{m['name']}</b><br><small>{m['cond']}</small></td><td>{m['pop']:.0f}ひき</td>"
                 f"<td>×{fmt(m['spd'])}</td><td>×{fmt(m['size'])}</td><td>×{fmt(m['sense'])}</td><td>{m['memo']}</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>世界</th><th>個体数</th><th>平均の速さ</th><th>平均の大きさ</th><th>平均の視野</th>'
            '<th>ふつうの世界とくらべて</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def rule_table():
    rows = [
        ("箱庭の広さ", "横640×たて480（かべではね返る）"),
        ("はじめの生き物", f"{K['N0']}ひき（{K['FAM']}つの家系×{K['N0'] // K['FAM']}ひき）。速さ×1、大きさ×1、視野{K['SENSE0']}"),
        ("動き方", f"視野の中でいちばん近いエサへまっすぐ進む。エサが見えなければ、ふらふら進む。速さ×1で1コマに{K['V0']}進む"),
        ("食べる", f"体がエサにふれると食べる（大きい体ほど、ふれやすい）。エサ1つでエネルギー＋{K['EAT']}"),
        ("分裂", f"エネルギーが{K['SPLIT']}をこえると分裂。親は−{K['SPLIT_COST']}、子は{K['CHILD_E']}から始まる"),
        ("1コマで使うエネルギー", f"{K['BASE']}＋{K['MOVE']}×大きさ³＋{K['FIN']}×速さ²＋{K['EYE']}×（視野÷{K['SENSE0']}）＋{K['COLD']}×寒さ÷大きさ"),
        ("死ぬとき", f"エネルギーが0になる／寿命（{K['LIFE']}コマ。1ぴきごとに±20%）がくる／天敵に食べられる"),
        ("突然変異", "子が生まれるとき、「起こりやすさ」の確率で起こる。起こると、速さ・大きさ・視野がそれぞれ ±「大きさ」% の中ででたらめにずれる"),
        ("形質のはんい", f"速さ ×{K['S_MIN']}〜×{K['S_MAX']:g}、大きさ ×{K['Z_MIN']}〜×{K['Z_MAX']}、視野 {K['E_MIN']}〜{K['E_MAX']}"),
        ("エサ", f"1コマに（豊富さ÷20）×{K['FOOD_K']}こ出る。箱の中に最大{K['FOOD_MAX']}こ。氷河期のあいだは{K['ICE']}倍"),
        ("エサのかたより", f"かたよりの%だけ、{K['PATCH']}か所のエサ場のまわりに出る。エサ場は{K['PATCH_MOVE']}コマごとに場所が変わる"),
        ("寒さ", "0（あたたかい）〜1（とても寒い）。小さい体ほど熱がにげやすく、エネルギーを多く使う"),
        ("天敵", f"速さ×{K['PRED_V']}。{K['PRED_SEE']}より近い生き物を追い、{K['PRED_CHASE']}コマでつかまらなければあきらめる。生き物は、視野の中に天敵が入るとにげる"),
        ("世代", "はじめの生き物を第1世代、その子を第2世代…と数え、今いる生き物の平均を出す"),
    ]
    return ('<div class="tbl-scroll"><table><thead><tr><th>決まりごと</th><th>このページの設定（めやす）</th></tr></thead><tbody>'
            + "".join(f"<tr><td><b>{a}</b></td><td>{b}</td></tr>" for a, b in rows) + "</tbody></table></div>")


def article():
    m = {x["key"]: x for x in MEAS}
    return f"""
<h2>このシミュレーターのしくみ</h2>
<ul>
<li><b>① 箱庭</b>：生き物がエサを食べ、分裂し、死んでいくようすを見られます。<b>ひれが長いほど速く、体が大きいほど大きく、目が大きいほど視野が広い</b>生き物です。色は、はじめの8つの家系を表します。生き物をタップ（クリック）すると、その1ぴきの形質が見られます。</li>
<li><b>② 環境を変える</b>：エサの量、エサのかたより、寒さ、天敵の数、突然変異の大きさと起こりやすさを変えられます。6つの「世界」のボタンで、まとめて切りかえることもできます。</li>
<li><b>③ グラフ</b>：個体数と家系の広がり、形質の平均、形質の分布（ヒストグラム）が、世代とともに動きます。</li>
<li><b>④ 実験カード</b>：先に予想をえらんでから実験します。同じはじまり方の「ふつうの世界」をうらで同時に動かして、結果をくらべます。</li>
</ul>

<h2>進化に「意思」はいらない</h2>
<p>このシミュレーターのプログラムは、どの形質が「良い」かをいっさい知りません。決まりにしているのは、ダーウィンが『種の起源』（1859年）で説明した自然選択の、3つの要素だけです。</p>
<div class="note"><strong>自然選択の3要素（このシミュレーターの中心になる決まり）</strong><br>①<b>変異</b>：子の形質（速さ・大きさ・視野）は、親からほんの少し、でたらめにずれることがある<br>②<b>遺伝</b>：そのずれは、子に受けつがれる<br>③<b>選択</b>：エサを見つけられない生き物や、天敵からにげられない生き物は、子を残す前に死ぬ</div>
<p>たったこれだけで、環境に合った形質が世代を追うごとに「勝手に」増えていきます。グラフの線が動いていくなら、それは、だれも設計していない進化が、今あなたのブラウザの中で起きているということです。</p>

<h2>環境を変えると、残る形質が変わる</h2>
<p>6つの世界と氷河期を、それぞれ{MEAS_N}回ずつ、{MEAS_T:,}コマ（およそ{m['base']['gen']:.0f}世代）動かして、最後の平均を出しました。数字は、はじめを×1としたときの倍率です。</p>
{meas_table()}
<p>表の「{MEAS_N}回中◯回」は、同じはじまり方のふつうの世界とくらべて、5%より大きく上がった（下がった）回数です。ぐうぜんも入るので、毎回同じにはなりません。回数が多いものほど、その向きになりやすいということです。</p>
<ul>
<li><b>エサが少ない世界</b>：遠くのエサを見つけられる、<b>視野の広い（目の大きい）</b>生き物が残りやすくなります。エサが豊富な世界では逆に、目にエネルギーを使わない生き物が残り、視野はせまくなります。</li>
<li><b>天敵がいる世界</b>：おそい生き物から食べられるので、<b>速い</b>生き物が残ります。天敵に早く気づける、視野の広い生き物も残ることが多くなります。</li>
<li><b>寒い世界</b>：小さい体は熱がにげやすいので、<b>大きい</b>生き物が残ります。エネルギーをたくさん使うので、エサを急いで集められる、速くて視野の広い生き物も残りやすくなります。</li>
<li><b>エサがかたまった世界</b>：エサ場の中にはエサがぎっしりあります。大きい体はエサにふれやすいので、<b>大きめ</b>の生き物が残ることが多くなります。速さと視野は、回によって上がったり下がったりします。</li>
</ul>
<p>同じ形質でも、ある環境では有利、別の環境では不利になります。「進化＝強く、大きく、速くなること」ではありません。</p>

<h2>観察実験のすすめ</h2>
<ul>
<li><b>🧊 氷河期ボタン</b>……エサが{K['ICE']}倍にへります。個体数がぐっとへり、遠くのエサを見つけられる視野の広い生き物が残りやすくなります（{m['ice']['memo']}）。エサをもどすと、今度は目の小さい生き物が盛り返すこともあります。</li>
<li><b>大きさはどうなる？</b>……天敵も寒さもない世界では、大きい体はエネルギーを多く使います。放っておくと、群れは少しずつ小さくなっていきます（ふつうの世界で ×{fmt(m['base']['size'])}）。寒さを上げると、向きが逆になります（寒い世界で ×{fmt(m['cold']['size'])}）。「進化＝強く大きくなること」ではない、の好例です。</li>
<li><b>突然変異を最大に</b>……変異が大きいと、環境が変わったときに早く形質が変わりますが、うまくいかない子も増えます。「起こりやすさ」を0%にすると、形質はまったく変わらなくなります（実験カード5）。</li>
<li><b>とちゅうで環境を変える</b>……しばらく進めてから世界を切りかえると、グラフの線の向きが変わるのが見られます。グラフのたての点線が、環境を変えたところです。</li>
<li><b>家系の色をつけ直す</b>……しばらくすると、1つか2つの家系だけが残ります。「🎨 家系の色をつけ直す」をおすと、今いる生き物を8つの家系に分け直して、もう一度広がり方を見られます。</li>
</ul>

<h2>進化の4つのことば</h2>
<ul>
<li><b>突然変異</b>：親から子へ伝わる設計図（遺伝子）が、たまたま変わること。向きはでたらめです。</li>
<li><b>自然選択</b>：その環境で子を残しやすい形質が、世代ごとに増えていくこと。</li>
<li><b>適応</b>：自然選択の結果、集団が環境に合った形質をもつようになること。</li>
<li><b>遺伝的浮動（いでんてきふどう）</b>：有利・不利に関係なく、ぐうぜんで集団の中の割合が変わること。小さい集団ほど、えいきょうが大きくなりますが、大きい集団でも起こります。</li>
</ul>

<h2>よくある誤解</h2>
<ul>
<li><b>「進化は、目的に向かって進む」→ ちがいます。</b>生き物が「速くなろう」と努力して速くなるのではありません。たまたま速く生まれた生き物が子を多く残した結果、群れが速くなります。</li>
<li><b>「1ぴきの生き物が、一生のうちに進化する」→ ちがいます。</b>進化するのは集団です。箱庭の生き物をタップして追いかけても、その1ぴきの形質は死ぬまで変わりません。</li>
<li><b>「進化すると、だんだん良くなる」→ そうとはかぎりません。</b>ふつうの世界では体が小さくなり、エサが豊富な世界では視野がせまくなります。環境が変われば、有利だった形質が不利になります。</li>
<li><b>「進化は、ぜんぶぐうぜん」→ 半分だけ正しい。</b>突然変異の向きはぐうぜんですが、どれが残るかは環境で決まります（自然選択）。そこに遺伝的浮動のぐうぜんも重なります。</li>
<li><b>「いちばん強い生き物が残る」→ ちがいます。</b>残るのは、その環境で子を多く残した生き物の形質です。</li>
</ul>

<h2>本物の進化も、これと同じ</h2>
<p>進化は大昔だけの出来事ではありません。人が観察できる速さで起きた例が、くわしく調べられています。</p>
<h3>ガラパゴスのフィンチのくちばし</h3>
<p>グラント夫妻（ピーター・グラント、ローズマリー・グラント）は、1973年からガラパゴス諸島のダフネ・マジョール島で、フィンチという鳥を調べ続けました。1977年はひどい日照りで、雨の季節に雨が24mmしか降りませんでした。小さくてやわらかい種がなくなり、大きくてかたい種だけが残りました。多くのフィンチが死に、そのあとの集団のくちばしは、前より大きくなっていました。かたい種を割れる、大きなくちばしの鳥が生き残り、子を残したからです。</p>
<p>2004年の日照りでは、逆のことが起きました。大きな種をめぐって、体の大きい別の種類のフィンチ（オオガラパゴスフィンチ）と取り合いになり、ガラパゴスフィンチは、くちばしの小さい鳥のほうが生き残りました（Grant &amp; Grant 2006）。環境が変わると、残る形質の向きも変わるのです。</p>
<h3>オオシモフリエダシャクの工業暗化</h3>
<p>イギリスのガの一種、オオシモフリエダシャクには、白っぽい型と黒い型があります。生きた黒い型がはじめてつかまったのは、1848年のマンチェスターです。工場のけむりで木の幹が黒くなった地域で黒い型が増え、1895年までに、マンチェスターでは98%が黒い型になりました。その後、空気がきれいになるにつれて、黒い型は1962年ごろからへり続けています。</p>
<p>マジェラスは2001年から2007年にケンブリッジで、4,864ひきのガを使った実験をしました。その結果は2012年に発表され、鳥に食べられやすさのちがい（見つかりにくい色のガが生き残る）が、黒い型の増減の原因であることを支える、いちばん直接的な証拠とされています（Cook ほか 2012）。</p>
<h3>寒い地域の動物は体が大きい（ベルクマンの法則）</h3>
<p>このシミュレーターの「寒いと大きい体が有利」という決まりは、ベルクマンの法則をもとにしています。ドイツの生物学者ベルクマンが1847年にまとめたもので、近いなかまの動物では、寒い地域にすむものほど体が大きいことが多い、という決まりです。大きい動物は、体の体積にくらべて表面積が小さいので、熱がにげにくいと説明されます。ほ乳類や鳥類の多くで当てはまりますが、例外もあり、この法則には反対の意見もあります。</p>
<h3>薬が効かない細菌</h3>
<p>世界保健機関（WHO）は、抗菌薬の使いすぎやまちがった使い方が、薬の効かない病原体を生み、広げる大きな原因になっていると説明しています。薬を使う環境では、薬にたえられる細菌が生き残って増えます。これも、環境によって残るものが変わる例です。</p>

<h2>中学3年の理科とのつながり</h2>
<p>中学校学習指導要領（平成29年告示）の理科 第2分野「生物の種類の多様性と進化」には、次のように書かれています。</p>
<div class="note">現存の生物及び化石の比較などを通して，現存の多様な生物は過去の生物が長い時間の経過の中で変化して生じてきたものであることを体のつくりと関連付けて理解すること。</div>
<p>教科書では、セキツイ動物が魚類→両生類→ハチュウ類→鳥類・ホニュウ類の順に現れたこと、相同器官（そうどうきかん：形やはたらきがちがっても、もとは同じつくりの器官）、始祖鳥（しそちょう）などを学びます。このシミュレーターは、その「長い時間の中で変化する」ことが、どんなしくみで起こるのかを体験するものです。自然選択や遺伝的浮動のくわしいしくみは、高校の生物で学びます。</p>

<h2>このシミュレーターの決まりごと（設定）</h2>
<p>下の数字は、動きが見やすくなるように、このページで決めた設定（めやす）です。本物の生き物をはかった数字ではありません。</p>
{rule_table()}
<p>使うエネルギーの式の「大きさ³」は、大きい（重い）体ほど、体を保つのにたくさんのエネルギーがいることを表しています。「速さ²」は、速く動くほどエネルギーを使うことを表しています。「寒さ÷大きさ」は、小さい体ほど、体積のわりに表面積が大きく、熱がにげやすいことを表しています。</p>

<h2>たしかめクイズ</h2>
<div class="ev-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>生き物は1ぴきで分裂して増えます（オスとメスはありません）。本物の多くの動物は、両親の遺伝子が組み合わさって子ができます。</li>
<li>形質は「速さ・大きさ・視野」の3つだけで、数字がそのまま子に伝わります。本物の形質は、たくさんの遺伝子と育つ環境で決まります。</li>
<li>突然変異は、形質が数%ずれるだけです。本物の突然変異の多くは、形質にほとんどえいきょうしないか、害になります。</li>
<li>1世代は数秒で、数十世代で形質が大きく変わります。本物の進化は、ふつうもっと長い時間がかかります。</li>
<li>天敵は進化せず、数も変わりません。本物では、食べる側も食べられる側も、いっしょに変わっていきます。</li>
<li>家系の色は、生き残りにまったく関係しない目印です。</li>
<li>使うエネルギーの式や数字は、このページの設定です。数字を変えると、結果も変わります。「環境によって残る形質が変わる」というしくみを見るためのモデルです。</li>
</ul>

<h2>まとめ：環境が、残る形質を決める</h2>
<p>子は親と少しちがい、そのちがいは受けつがれ、子を残しやすさに差がある。この3つがそろうと、集団の形質は世代ごとに変わっていきます。どの向きに変わるかを決めるのは、生き物の意思ではなく、環境です。エサ、天敵、寒さを変えて、あなたの箱庭でどんな生き物が残るか、たしかめてみてください。</p>
"""


REFS = [
    "ダーウィン『種の起源』（1859年）。自然選択説。ウィキペディア日本語版「種の起源」 https://ja.wikipedia.org/wiki/種の起源",
    "英語版ウィキペディア “Peter and Rosemary Grant” https://en.wikipedia.org/wiki/Peter_and_Rosemary_Grant （1973年にダフネ・マジョール島で調査を始めた。1977年の雨の季節の雨は24mm。小さくてやわらかい種がなくなり、大きくてかたい種だけが残った。その後の集団のくちばしは前より大きかった）",
    "Boag, P. T. &amp; Grant, P. R. (1981) “Intense natural selection in a population of Darwin's finches (Geospizinae) in the Galápagos”, Science 214: 82–85 （1977年の日照りのときの自然選択を報告した論文。このページでは上の資料に書かれた内容を使いました）",
    "Grant, P. R. &amp; Grant, B. R. (2006) “Evolution of character displacement in Darwin's finches”, Science 313: 224–226 ／ 英語版ウィキペディア “Medium ground finch” https://en.wikipedia.org/wiki/Medium_ground_finch （2004年の日照りでは、オオガラパゴスフィンチとの種の取り合いで、くちばしの小さい鳥が残った）",
    "英語版ウィキペディア “Peppered moth evolution” https://en.wikipedia.org/wiki/Peppered_moth_evolution ／ ウィキペディア日本語版「工業暗化」 https://ja.wikipedia.org/wiki/工業暗化 （1848年にマンチェスターで生きた黒い型をはじめて採集、1895年までにマンチェスターで98%、1962年ごろから黒い型がへり続けている、マジェラスの2001〜2007年の実験は4,864ひき）",
    "Cook, L. M., Grant, B. S., Saccheri, I. J. &amp; Mallet, J. (2012) “Selective bird predation on the peppered moth: the last experiment of Michael Majerus”, Biology Letters 8: 609–612 https://doi.org/10.1098/rsbl.2011.1136",
    "英語版ウィキペディア “Bergmann's rule” https://en.wikipedia.org/wiki/Bergmann%27s_rule （1847年にカール・ベルクマンがまとめた。大きい動物は体積にくらべて表面積が小さく、熱を保ちやすい。ほ乳類や鳥類の多くで当てはまるが、例外や反対の意見もある）",
    "世界保健機関（WHO）“Antimicrobial resistance” https://www.who.int/news-room/fact-sheets/detail/antimicrobial-resistance （抗菌薬の誤用・使いすぎが、薬の効かない病原体の発生と広がりの大きな原因）",
    "カリフォルニア大学バークレー校 Understanding Evolution “Misconceptions about evolution” https://evolution.berkeley.edu/misconceptions-about-evolution/ （自然選択に「努力」や「意思」はない／進化するのは個体ではなく集団／進化は進歩とはかぎらない／遺伝的浮動は大きい集団でも起こる、など）",
    "文部科学省「中学校学習指導要領（平成29年告示）」理科 第2分野（5）生命の連続性「生物の種類の多様性と進化」 https://www.mext.go.jp/a_menu/shotou/new-cs/1384661.htm",
    "ウィキブックス「中学校理科 第2分野／生物の進化」 https://ja.wikibooks.org/wiki/中学校理科_第2分野/生物の進化 （セキツイ動物の現れた順、相同器官、始祖鳥）",
    f"生き物の動き方、使うエネルギーの式と数字、寿命、エサの量、天敵の速さなど、モデルの数字はすべてこのページで決めた設定（めやす）です。「環境を変えると、残る形質が変わる」の表は、このモデルを{MEAS_N}回ずつ動かして測った結果です。",
]

RIKA_BOX = """<!-- rika-links:start -->
  <section class="rika-box" aria-label="理科の授業で使うとき" style="margin:28px 0;padding:18px 18px 14px;border:1px solid var(--line,#e3ded3);border-radius:12px;">
    <h2 style="margin-top:0;">🔬 理科の授業で使うとき</h2>
    <ul style="margin:0 0 12px;padding-left:1.2em;line-height:1.7;"><li><b>中3 生物の種類の多様性と進化</b>　食べて増えて少しずつ変わる生き物が、世代を重ねると速さや大きさが変わっていく（自然選択）。</li><li><b>生物 遺伝子の変化と進化の仕組み</b>　突然変異と自然選択で、集団の性質が世代を追って変わる。</li></ul>
    <p style="font-size:13.5px;font-weight:700;margin:0 0 8px;">同じ単元の授業向けシミュ</p><div class="related-grid"><a class="related-card" href="../kougousei/"><span class="e">🔬</span><span>光合成と呼吸のシミュレーター（気体の出入り・BTB溶液・ヨウ素液・蒸散）</span></a><a class="related-card" href="../saibou-bunretsu/"><span class="e">🔬</span><span>細胞分裂シミュレーター（体細胞分裂・減数分裂と受精）</span></a><a class="related-card" href="../chisou/"><span class="e">🔬</span><span>地層のでき方と柱状図シミュレーター（鍵層・化石・断層・しゅう曲）</span></a><a class="related-card" href="../kazan-kaseigan/"><span class="e">🔬</span><span>火山の形と火成岩シミュレーター（マグマのねばりけ・冷え方）</span></a></div>
    <p style="margin:12px 0 0;"><a href="../../rika/#chu">中学校の単元から授業向けシミュを探す（小学校〜高校・103本）→</a></p>
  </section>
<!-- rika-links:end -->"""

STAGE = r"""
<style>
.panel h2.ev-h{margin:28px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.ev-h:first-child{margin-top:0}
.panel h3.ev-g{margin:16px 0 6px;font-size:14px;font-weight:800;color:var(--ink)}
.ev-cv{display:block;width:100%;aspect-ratio:4/3;border-radius:14px;border:1px solid #0b3440;background:#0a3a44;touch-action:pan-y;cursor:pointer}
.ev-gc{display:block;width:100%;border:1px solid var(--line-2);border-radius:8px;background:#fff}
#graph{height:150px}#evTrait{height:190px}#evHist{height:170px}
.ev-hint{font-size:12.5px;color:var(--ink-2);margin:6px 0 0;line-height:1.7}
.ev-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.ev-ctrl .btn{width:auto;padding:11px 16px;min-height:44px}
.ev-ctrl .btn.is-on{background:#e0f2fe;border-color:#0284c7;color:#075985}
.ev-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px;align-items:center}
.ev-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px}
.ev-chips button.on{background:#e0f2fe;border-color:#0284c7;color:#075985}
.ev-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px}
.ev-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px 18px;margin-top:10px}
.ev-slider label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:13.5px;margin-bottom:2px}
.ev-slider label b{font-size:15px;color:#0369a1;font-variant-numeric:tabular-nums;text-align:right}
.ev-slider input[type=range]{width:100%;height:32px;accent-color:#0284c7}
.ev-sum{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:8px;margin-top:10px}
.ev-sum div{background:#ecfeff;border-radius:12px;padding:9px 6px;text-align:center;min-width:0}
.ev-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.ev-sum b{display:block;font-size:17px;color:#155e75;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.ev-sum b.ev-acc{color:var(--accent)}
.ev-sum small{display:block;font-size:11px;color:var(--ink-2);line-height:1.4}
.ev-note{font-size:13.5px;color:var(--ink);background:#ecfeff;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.75}
.ev-sel{font-size:13px;color:var(--ink);background:#f8fafc;border:1px dashed var(--line);border-radius:10px;padding:8px 12px;margin:10px 0 0;line-height:1.7}
.ev-sel i{display:inline-block;width:11px;height:11px;border-radius:50%;vertical-align:-1px;margin-right:3px}
.ev-msg{font-size:13.5px;background:#fff7ed;border:1px solid #fed7aa;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.75}
.ev-cards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-top:10px}
.ev-card{border:1px solid var(--line);border-radius:14px;padding:12px 14px;background:#fff;min-width:0}
.ev-card.run{border-color:#0284c7;box-shadow:0 0 0 3px rgba(2,132,199,.12)}
.ev-card-n{display:inline-block;font-size:11.5px;font-weight:800;color:#075985;background:#e0f2fe;border-radius:999px;padding:2px 9px;margin-bottom:4px}
.ev-card-q{font-size:14.5px;font-weight:800;line-height:1.6;margin:0}
.ev-card-d{font-size:12.5px;color:var(--ink-2);margin:4px 0 0;line-height:1.7}
.ev-pred{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-top:8px}
.ev-pred span{font-size:12.5px;font-weight:800;color:var(--ink-2)}
.ev-pred button{border:1.5px solid var(--line);background:#fff;border-radius:10px;padding:7px 11px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px}
.ev-pred button.on{background:#fef3c7;border-color:#d97706;color:#92400e}
.ev-card .ev-go{width:auto;padding:10px 16px;min-height:42px;margin-top:10px;font-size:13.5px}
.ev-prog{height:6px;border-radius:3px;background:#e2e8f0;margin-top:10px;overflow:hidden;display:none}
.ev-card.run .ev-prog{display:block}
.ev-prog i{display:block;height:100%;width:0;background:#0284c7}
.ev-res{font-size:13px;line-height:1.75;margin-top:10px;background:#f8fafc;border-radius:10px;padding:9px 12px}
.ev-res b.ok{color:#15803d}.ev-res b.ng{color:#b45309}
.ev-res .ev-bar{display:grid;grid-template-columns:auto 1fr auto;gap:6px;align-items:center;font-size:12px;margin:3px 0}
.ev-res .ev-bar u{display:block;height:10px;border-radius:5px;background:#e2e8f0;overflow:hidden;text-decoration:none}
.ev-res .ev-bar u i{display:block;height:100%;border-radius:5px}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:600px}
.article td small{color:var(--ink-2);font-size:12px}
.ev-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.ev-quiz summary{cursor:pointer;font-weight:700}
.ev-quiz p{margin:8px 0 2px}
@media (max-width:760px){.ev-sum{grid-template-columns:repeat(3,minmax(0,1fr))}.ev-cards{grid-template-columns:1fr}}
@media (max-width:640px){.ev-grid{grid-template-columns:1fr}.ev-sum b{font-size:15px}.ev-ctrl .btn{padding:11px 12px}#evHist{height:360px}.ev-chips button{padding:8px 11px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="ev-h">① 箱庭：生き物を見まもる</h2>
    <canvas class="ev-cv" id="cv" aria-label="箱庭。生き物がエサを食べ、分裂し、突然変異しながら増えたりへったりするようす"></canvas>
    <p class="ev-hint">ひれが長いほど<b>速い</b>、体が大きいほど<b>大きい</b>、目が大きいほど<b>視野が広い</b>生き物です。緑のつぶがエサ。光の輪は分裂、星の光は突然変異、白いあわは死んだところです。</p>
    <div class="ev-msg" id="evMsg" hidden></div>
    <div class="ev-ctrl">
      <button class="btn btn-ghost" id="pauseBtn" type="button">⏸ 一時停止</button>
      <button class="btn btn-ghost" id="resetBtn" type="button">↺ 最初から</button>
    </div>
    <div class="ev-chips" id="evSpeed"><span class="ev-lab">早送り</span><button type="button" data-s="1">×1</button><button type="button" data-s="2">×2</button><button type="button" data-s="5">×5</button><button type="button" data-s="10">×10</button><button type="button" data-s="20">×20</button></div>
    <div class="ev-sum">
      <div><span>個体数</span><b id="stPop">—</b><small id="stPopS">&nbsp;</small></div>
      <div><span>世代</span><b id="stGen">—</b><small>平均</small></div>
      <div><span>平均の速さ</span><b class="ev-acc" id="stSpd">—</b><small>ひれ</small></div>
      <div><span>平均の大きさ</span><b id="stSize">—</b><small>体</small></div>
      <div><span>平均の視野</span><b id="stSense">—</b><small>目</small></div>
      <div><span>残っている家系</span><b id="stFam">—</b><small>はじめは8</small></div>
    </div>
    <p class="ev-sel" id="evSel">👆 生き物をタップ（クリック）すると、その1ぴきの形質が見られます。</p>
    <div class="ev-chips" id="evColor"><span class="ev-lab">色の意味</span><button type="button" data-c="fam">家系</button><button type="button" data-c="spd">速さ</button><button type="button" data-c="size">大きさ</button><button type="button" data-c="sense">視野</button></div>
    <p class="ev-hint" id="evLegend"></p>

    <h2 class="ev-h">② 環境を変える</h2>
    <div class="ev-chips" id="evPre"></div>
    <p class="ev-note" id="evPreNote"></p>
    <div class="ev-grid">
      <div class="ev-slider"><label for="f"><span>🌿 エサの豊富さ</span><b id="fL">ふつう</b></label><input type="range" id="f" min="4" max="30" value="17" step="1" aria-label="エサの豊富さ"></div>
      <div class="ev-slider"><label for="cl"><span>🪸 エサのかたより</span><b id="clL"></b></label><input type="range" id="cl" min="0" max="100" value="0" step="5" aria-label="エサのかたより（まばら〜かたまり）"></div>
      <div class="ev-slider"><label for="co"><span>❄ 寒さ</span><b id="coL"></b></label><input type="range" id="co" min="0" max="100" value="0" step="5" aria-label="寒さ"></div>
      <div class="ev-slider"><label for="pr"><span>🦈 天敵の数</span><b id="prL"></b></label><input type="range" id="pr" min="0" max="8" value="0" step="1" aria-label="天敵の数"></div>
      <div class="ev-slider"><label for="mu"><span>🧬 突然変異の大きさ</span><b id="muL">ふつう</b></label><input type="range" id="mu" min="2" max="20" value="8" step="1" aria-label="突然変異の大きさ"></div>
      <div class="ev-slider"><label for="mr"><span>✨ 突然変異の起こりやすさ</span><b id="mrL"></b></label><input type="range" id="mr" min="0" max="100" value="50" step="5" aria-label="突然変異の起こりやすさ"></div>
    </div>
    <div class="ev-ctrl">
      <button class="btn btn-ghost" id="iceBtn" type="button">🧊 氷河期を起こす</button>
      <button class="btn btn-ghost" id="famBtn" type="button">🎨 家系の色をつけ直す</button>
    </div>

    <h2 class="ev-h">③ グラフ：世代とともに動く</h2>
    <h3 class="ev-g">個体数と、家系（色）の広がり</h3>
    <canvas class="ev-gc" id="graph" aria-label="個体数の推移と、家系ごとの内わけ"></canvas>
    <p class="ev-hint">色の帯の高さが、その家系の数です。全部を合わせた高さ（黒い線）が個体数。たての点線は、環境を変えたところです。</p>
    <h3 class="ev-g">形質の平均（はじめを ×1 として）</h3>
    <canvas class="ev-gc" id="evTrait" aria-label="速さ・大きさ・視野の平均の推移"></canvas>
    <p class="ev-hint">赤＝速さ、青＝大きさ、茶＝視野。線が上がれば、その形質が大きいほうへ進化しています。実験カードの実行中は、くらべる世界（ふつうの世界）が点線で出ます。</p>
    <h3 class="ev-g">形質の分布（今いる生き物のヒストグラム）</h3>
    <canvas class="ev-gc" id="evHist" aria-label="速さ・大きさ・視野の分布"></canvas>
    <p class="ev-hint">山の形が、今いる生き物のばらつきです。▲がはじめの値、たての線が今の平均。山が▲からはなれていくのが進化です。</p>

    <h2 class="ev-h">④ 実験カード：予想してから、たしかめる</h2>
    <p class="ev-hint" style="margin-top:0">先に予想をえらんで「実験する」をおすと、新しい群れで早送り（×20）がはじまります。同じはじまり方の「ふつうの世界」をうらで同時に動かして、最後にくらべます。</p>
    <div class="ev-cards" id="evCards"></div>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 でシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
(() => {
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const TAU = Math.PI * 2;
  /*CORE-START*/
  // ---------- モデル（画面に関係なく動く部分。数字はこのページの設定＝めやす） ----------
  const WW = 640, WH = 480;
  const K = __K__;
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const GX_N = Math.ceil(WW / K.CELL), GY_N = Math.ceil(WH / K.CELL);
  const defEnv = () => ({ food: 17, clump: 0, cold: 0, pred: 0, mutSize: 8, mutRate: 50, ice: false });
  function makeWorld(seed, env, fx) {
    const R = rng(seed);
    const w = { seed, env: Object.assign(defEnv(), env || {}), tick: 0, crea: [], preds: [], nFood: 0, grid: [], patches: [], hist: [], every: 10, fx: fx || null,
      births: 0, deaths: 0, eaten: 0, muts: 0, nextId: 1 };
    for (let i = 0; i < GX_N * GY_N; i++) w.grid.push([]);
    const gauss = () => { let u = 0; for (let i = 0; i < 4; i++) u += R(); return (u - 2) * 1.732; };
    const cellOf = (x, y) => Math.min(GX_N - 1, Math.max(0, (x / K.CELL) | 0)) + Math.min(GY_N - 1, Math.max(0, (y / K.CELL) | 0)) * GX_N;
    function addFood(first) {
      if (w.nFood >= K.FOOD_MAX) return;
      let x, y;
      if (R() * 100 < w.env.clump) { const p = w.patches[(R() * K.PATCH) | 0]; x = p.x + gauss() * K.PATCH_SD; y = p.y + gauss() * K.PATCH_SD; x = Math.min(WW - 3, Math.max(3, x)); y = Math.min(WH - 3, Math.max(3, y)); }
      else { x = 3 + R() * (WW - 6); y = 3 + R() * (WH - 6); }
      w.grid[cellOf(x, y)].push({ x, y, t: first ? -99 : w.tick }); w.nFood++;
    }
    function newC(x, y, spd, size, sense, e, g, fam, mut) { return { id: w.nextId++, x, y, spd, size, sense, e, g, fam, dir: R() * 6.2832, born: w.tick, life: K.LIFE * (.8 + .4 * R()), mut: !!mut, flee: -99, ate: -99, kids: 0 }; }
    for (let i = 0; i < K.PATCH; i++) w.patches.push({ x: 60 + R() * (WW - 120), y: 60 + R() * (WH - 120), next: K.PATCH_MOVE * (i + 1) / K.PATCH });
    for (let i = 0; i < K.N0; i++) w.crea.push(newC(R() * WW, R() * WH, 1, 1, K.SENSE0, K.START_E, 1, i % K.FAM));
    for (const c of w.crea) c.born = -Math.floor(R() * K.LIFE * .5);
    for (let i = 0; i < K.F0; i++) addFood(true);
    function syncPred() {
      const n = Math.max(0, Math.round(w.env.pred));
      while (w.preds.length < n) w.preds.push({ x: R() * WW, y: R() * WH, dir: R() * 6.2832, rest: 40, chase: 0, bite: -99 });
      if (w.preds.length > n) w.preds.length = n;
    }
    w.step = function () {
      const env = w.env, crea = w.crea; w.tick++;
      syncPred();
      for (const p of w.patches) if (w.tick >= p.next) { p.x = 60 + R() * (WW - 120); p.y = 60 + R() * (WH - 120); p.next = w.tick + K.PATCH_MOVE; }
      let acc = env.food / 20 * K.FOOD_K * (env.ice ? K.ICE : 1);
      while (acc >= 1) { addFood(); acc--; }
      if (R() < acc) addFood();
      // 天敵
      for (const p of w.preds) {
        if (p.rest > 0) { p.rest--; p.chase = 0; p.dir += (R() - .5) * .3; const v = K.V0 * .45; p.x += Math.cos(p.dir) * v; p.y += Math.sin(p.dir) * v; }
        else {
          let best = null, bd = K.PRED_SEE * K.PRED_SEE;
          for (let i = 0; i < crea.length; i++) { const c = crea[i], dx = c.x - p.x, dy = c.y - p.y, d2 = dx * dx + dy * dy; if (d2 < bd) { bd = d2; best = c; } }
          if (best) {
            p.dir = Math.atan2(best.y - p.y, best.x - p.x); p.chase++;
            const v = K.V0 * K.PRED_V; p.x += Math.cos(p.dir) * v; p.y += Math.sin(p.dir) * v;
            const dx = best.x - p.x, dy = best.y - p.y;
            if (dx * dx + dy * dy < K.PRED_CATCH * K.PRED_CATCH) { best.e = -1; best.killed = true; p.rest = K.PRED_REST; p.chase = 0; p.bite = w.tick; w.eaten++; }
            else if (p.chase > K.PRED_CHASE) { p.rest = K.PRED_REST * .5; p.chase = 0; }
          } else { p.chase = 0; p.dir += (R() - .5) * .4; const v = K.V0 * .8; p.x += Math.cos(p.dir) * v; p.y += Math.sin(p.dir) * v; }
        }
        if (p.x < 8) { p.x = 8; p.dir = Math.PI - p.dir; } if (p.x > WW - 8) { p.x = WW - 8; p.dir = Math.PI - p.dir; }
        if (p.y < 8) { p.y = 8; p.dir = -p.dir; } if (p.y > WH - 8) { p.y = WH - 8; p.dir = -p.dir; }
      }
      const mut = env.mutSize / 100, mr = env.mutRate / 100, np = w.preds.length;
      for (let i = crea.length - 1; i >= 0; i--) {
        const c = crea[i];
        if (c.e > 0) {
          const s2 = c.sense * c.sense;
          let threat = null, td = s2;
          for (let j = 0; j < np; j++) { const p = w.preds[j], dx = p.x - c.x, dy = p.y - c.y, d2 = dx * dx + dy * dy; if (d2 < td) { td = d2; threat = p; } }
          let bf = null, bc = null, bd = s2;
          if (threat) { c.dir = Math.atan2(c.y - threat.y, c.x - threat.x) + (R() - .5) * .3; c.flee = w.tick; }
          else {
            const cr = Math.ceil(c.sense / K.CELL), cx = (c.x / K.CELL) | 0, cy = (c.y / K.CELL) | 0;
            for (let gy = Math.max(0, cy - cr); gy <= Math.min(GY_N - 1, cy + cr); gy++) for (let gx = Math.max(0, cx - cr); gx <= Math.min(GX_N - 1, cx + cr); gx++) {
              const cell = w.grid[gx + gy * GX_N];
              for (let k = 0; k < cell.length; k++) { const f = cell[k], dx = f.x - c.x, dy = f.y - c.y, d2 = dx * dx + dy * dy; if (d2 < bd) { bd = d2; bf = f; bc = cell; } }
            }
            if (bf) c.dir = Math.atan2(bf.y - c.y, bf.x - c.x); else c.dir += (R() - .5) * .5;
          }
          const v = K.V0 * c.spd;
          c.x += Math.cos(c.dir) * v; c.y += Math.sin(c.dir) * v;
          if (c.x < 0) { c.x = 0; c.dir = Math.PI - c.dir; } if (c.x > WW) { c.x = WW; c.dir = Math.PI - c.dir; }
          if (c.y < 0) { c.y = 0; c.dir = -c.dir; } if (c.y > WH) { c.y = WH; c.dir = -c.dir; }
          if (bf) {
            const rr = 3 + c.size * 2.6 + 2.5 + v * .5, dx = bf.x - c.x, dy = bf.y - c.y;
            if (dx * dx + dy * dy < rr * rr) { bc.splice(bc.indexOf(bf), 1); w.nFood--; c.e += K.EAT; c.ate = w.tick; if (w.fx) w.fx('eat', bf.x, bf.y, c); }
          }
          c.e -= K.BASE + K.MOVE * c.size * c.size * c.size + K.FIN * c.spd * c.spd + K.EYE * (c.sense / K.SENSE0) + K.COLD * env.cold / c.size;
          if (w.tick - c.born > c.life) { c.e = 0; c.old = true; }
          if (c.e > K.SPLIT && crea.length < K.POP_MAX) {
            c.e -= K.SPLIT_COST; c.kids++;
            const isM = R() < mr, m = g => isM ? g * (1 + (R() * 2 - 1) * mut) : g;
            const ch = newC(c.x + (R() - .5) * 8, c.y + (R() - .5) * 8, Math.min(K.S_MAX, Math.max(K.S_MIN, m(c.spd))), Math.min(K.Z_MAX, Math.max(K.Z_MIN, m(c.size))), Math.min(K.E_MAX, Math.max(K.E_MIN, m(c.sense))), K.CHILD_E, c.g + 1, c.fam, isM);
            crea.push(ch); w.births++; if (isM) w.muts++;
            if (w.fx) w.fx(isM ? 'mut' : 'split', c.x, c.y, ch);
          }
        }
        if (c.e <= 0) { c.dead = true; if (w.fx) w.fx(c.killed ? 'bite' : c.old ? 'old' : 'die', c.x, c.y, c); crea[i] = crea[crea.length - 1]; crea.pop(); w.deaths++; }
      }
      if (w.tick % w.every === 0) {
        w.hist.push(w.stats());
        if (w.hist.length >= 360) { w.hist = w.hist.filter((h, i) => i % 2 === 1); w.every *= 2; }
      }
    };
    w.stats = function () {
      const n = w.crea.length, fam = new Array(K.FAM).fill(0); let a = 0, b = 0, c = 0, g = 0;
      for (const q of w.crea) { a += q.spd; b += q.size; c += q.sense; g += q.g; fam[q.fam]++; }
      const d = n || 1;
      return { tick: w.tick, pop: n, gen: n ? g / d : 0, spd: n ? a / d : 0, size: n ? b / d : 0, sense: n ? c / d : 0, fam, fams: fam.filter(v => v > 0).length };
    };
    w.run = function (n) { for (let i = 0; i < n && w.crea.length; i++) w.step(); return w.stats(); };
    w.hist.push(w.stats());
    return w;
  }
  /*CORE-END*/

  // ---------- 見た目の設定 ----------
  const FAMC = ['#f87171', '#fb923c', '#fde047', '#4ade80', '#2dd4bf', '#60a5fa', '#a78bfa', '#f472b6'];
  const FAMN = ['赤', 'オレンジ', '黄', '緑', '青緑', '青', 'むらさき', 'ピンク'];
  const RAMP = []; for (let i = 0; i < 16; i++) RAMP.push('hsl(' + Math.round(200 - i / 15 * 200) + ',72%,58%)');   // 青緑＝低い → 赤＝高い
  const TR = {
    spd: { n: '速さ', part: 'ひれ', c: '#dc2626', lo: .4, hi: 2.8, rlo: .6, rhi: 2.4, base: 1, a: 'おそい', b: 'はやい' },
    size: { n: '大きさ', part: '体', c: '#2563eb', lo: .3, hi: 1.8, rlo: .4, rhi: 1.4, base: 1, a: '小さい', b: '大きい' },
    sense: { n: '視野', part: '目', c: '#b45309', lo: 10, hi: 118, rlo: 20, rhi: 90, base: K.SENSE0, a: 'せまい', b: '広い' },
  };
  const TKEYS = ['spd', 'size', 'sense'];
  const PRE = [
    { k: 'base', n: '🌿 ふつうの世界', e: { food: 17, clump: 0, cold: 0, pred: 0 }, d: 'エサはふつう、天敵なし、あたたかい世界。大きい体はエネルギーを多く使うだけなので、群れは少しずつ小さくなり、エサを先に取れる速い生き物が増えていきます。' },
    { k: 'scarce', n: '🍂 エサが少ない世界', e: { food: 8, clump: 0, cold: 0, pred: 0 }, d: 'エサが半分より少ない世界。遠くのエサを見つけられる、目の大きい（視野の広い）生き物が残りやすくなります。' },
    { k: 'rich', n: '🍀 エサが豊富な世界', e: { food: 28, clump: 0, cold: 0, pred: 0 }, d: 'エサがたくさんある世界。200ぴきくらいまで増えます。近くにいつもエサがあるので、目にエネルギーを使わない、視野のせまい生き物が残りやすくなります。' },
    { k: 'clump', n: '🪸 エサがかたまった世界', e: { food: 17, clump: 90, cold: 0, pred: 0 }, d: 'エサが3か所のエサ場にかたまって出る世界。エサ場はときどき場所が変わります。エサにふれやすい、体が大きめの生き物が残ることが多くなります。' },
    { k: 'pred', n: '🦈 天敵がいる世界', e: { food: 17, clump: 0, cold: 0, pred: 6 }, d: '天敵が6ぴきいる世界。おそい生き物から食べられるので、ひれの長い、速い生き物が残ります。' },
    { k: 'cold', n: '❄ 寒い世界', e: { food: 17, clump: 0, cold: 1, pred: 0 }, d: 'とても寒い世界。小さい体は熱がにげやすいので、体の大きい生き物が残ります。エネルギーをたくさん使うので個体数は少なくなり、エサを急いで集められる速い生き物も残ります。' },
  ];
  const EXP_T = __EXP_T__;
  const UDS = [{ k: 'up', t: '上がる' }, { k: 'same', t: 'ほとんど同じ' }, { k: 'down', t: '下がる' }];
  const EXPS = [
    { id: 'food', q: 'エサを半分より少なくすると、視野（目）はどうなる？', d: 'エサの豊富さを 17 → 8 にします。', env: { food: 8 }, m: 'sense', ch: UDS, bn: 'エサが少ない世界',
      why: 'エサが少ないと、遠くのエサを見つけられる目の大きい生き物が、子を残しやすくなります。エサが多い世界では、目にエネルギーを使わないほうが有利です。' },
    { id: 'pred', q: '天敵を6ぴき入れると、速さ（ひれ）はどうなる？', d: '天敵の数を 0 → 6 にします。', env: { pred: 6 }, m: 'spd', ch: UDS, bn: '天敵がいる世界',
      why: '天敵は、近くのおそい生き物からつかまえます。にげ切れる速い生き物が生き残って子を残すので、群れの速さが上がります。' },
    { id: 'cold', q: '寒くすると、大きさ（体）はどうなる？', d: '寒さを「あたたかい」→「とても寒い」にします。', env: { cold: 1 }, m: 'size', ch: UDS, bn: '寒い世界',
      why: '小さい体は、体積のわりに表面積が大きく、熱がにげやすいので、寒い世界ではエネルギーを多く使います。大きい体の生き物が残りやすくなります。' },
    { id: 'drift', q: '色（家系）は生き残りに関係ない。それでも、家系の数は変わる？', d: '環境はふつうの世界のまま。はじめの家系は8つです。', env: {}, m: 'fams', ch: [{ k: 'down', t: 'へる' }, { k: 'same', t: '8つのまま' }], bn: 'ふつうの世界',
      why: 'ためした20回では、残った家系は平均__DM__つ（多くても__DX__つ）でした。家系の色は有利・不利に関係しません。それでも、たまたま子を多く残した家系が広がり、ほかの家系は消えていきます。これが遺伝的浮動（いでんてきふどう）です。役に立つ突然変異をもった生き物の家系が、いっしょに広がることもあります。' },
    { id: 'mut0', q: '突然変異をゼロにすると、形質の平均は変わる？', d: '突然変異の起こりやすさを 50% → 0% にします。', env: { mutRate: 0 }, m: 'none', ch: [{ k: 'chg', t: '変わる' }, { k: 'same', t: '変わらない' }], bn: '突然変異のない世界',
      why: '突然変異がないと、子は親とまったく同じです。ちがい（変異）がなければ、選ばれるものがないので、形質は変わりません。進化には、変異が必要です。' },
  ];

  // ---------- 状態 ----------
  const env = defEnv();     // 画面の操作と同じもの（st.w.env と同じオブジェクト）
  const st = { w: null, seed: 0, speed: 1, paused: false, color: 'fam', sel: null, exp: null, marks: [], coldVis: 0, frame: 0, lastIce: false };
  const FX = []; let fxOn = true, AT = 0;
  function fxHook(k, x, y, c) { if (!fxOn || FX.length > 260) return; FX.push({ k, x, y, t: AT, col: FAMC[c.fam], r: 3.2 + c.size * 2.8 }); }
  const newSeed = () => (Math.random() * 4294967296) >>> 0;
  function build(seed, keepExp) {
    env.ice = false; st.seed = seed == null ? newSeed() : seed >>> 0;
    st.w = makeWorld(st.seed, env, fxHook); st.w.env = env;
    st.marks = []; st.sel = null; FX.length = 0; if (!keepExp) { st.exp = null; cardsIdle(); }
    if (TX) TX.clearRect(0, 0, trC.width, trC.height);
    for (const k of TKEYS) HB[k].fill(0);
    syncUI();
  }
  function mark(label) { const m = st.marks, t = st.w.tick; if (m.length && t - m[m.length - 1].tick < 90) m[m.length - 1].label = label; else m.push({ tick: t, label }); if (m.length > 40) m.shift(); }

  // ---------- キャンバス ----------
  const cv = $('cv'), CVS = { main: cv, pop: $('graph'), trait: $('evTrait'), hist: $('evHist') }, GS = {};
  let CW = 640, CH = 480, S = 1, bgC = document.createElement('canvas'), bgKey = '', trC = null, TX = null;
  const HB = { spd: new Float32Array(18), size: new Float32Array(18), sense: new Float32Array(18) };
  function fitAll() {
    for (const k in CVS) {
      const c = CVS[k], r = c.getBoundingClientRect(), d = Math.min(window.devicePixelRatio || 1, 2), w = Math.max(10, Math.round(r.width)), h = Math.max(10, Math.round(r.height));
      if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); }
      const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); GS[k] = { g, w, h, d };
    }
    CW = GS.main.w; CH = GS.main.h; S = CW / WW;
    if (!trC || trC.width !== CW || trC.height !== CH) { trC = document.createElement('canvas'); trC.width = CW; trC.height = CH; TX = trC.getContext('2d'); }
  }
  const vis = {};
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => es.forEach(e => { vis[e.target.id] = e.isIntersecting; }), { rootMargin: '120px' }); for (const k in CVS) io.observe(CVS[k]); }
  const seen = id => vis[id] !== false;
  const mix = (a, b, t) => 'rgb(' + Math.round(a[0] + (b[0] - a[0]) * t) + ',' + Math.round(a[1] + (b[1] - a[1]) * t) + ',' + Math.round(a[2] + (b[2] - a[2]) * t) + ')';
  function makeBg() {
    const d = GS.main.d, lvl = Math.round(st.coldVis * 8), key = CW + '|' + CH + '|' + d + '|' + lvl;
    if (key === bgKey) return; bgKey = key;
    bgC.width = Math.round(CW * d); bgC.height = Math.round(CH * d);
    const b = bgC.getContext('2d'), t = lvl / 8, R = rng(77); b.setTransform(d, 0, 0, d, 0, 0);
    const gr = b.createLinearGradient(0, 0, CW * .35, CH);
    gr.addColorStop(0, mix([18, 104, 110], [66, 118, 168], t)); gr.addColorStop(1, mix([6, 42, 54], [14, 40, 84], t));
    b.fillStyle = gr; b.fillRect(0, 0, CW, CH);
    for (let i = 0; i < 46; i++) { b.fillStyle = 'rgba(255,255,255,' + (.012 + R() * .024) + ')'; b.beginPath(); b.ellipse(R() * CW, R() * CH, (12 + R() * 40) * S, (8 + R() * 22) * S, R() * 3, 0, TAU); b.fill(); }
    for (let i = 0; i < 9; i++) {      // 石
      const x = R() * CW, y = R() * CH, rx = (9 + R() * 15) * S, ry = rx * (.55 + R() * .3), a = R() * 3;
      b.fillStyle = 'rgba(0,0,0,.16)'; b.beginPath(); b.ellipse(x + 2 * S, y + 3 * S, rx, ry, a, 0, TAU); b.fill();
      b.fillStyle = mix([40, 92, 96], [84, 112, 150], t); b.beginPath(); b.ellipse(x, y, rx, ry, a, 0, TAU); b.fill();
      b.fillStyle = 'rgba(255,255,255,.10)'; b.beginPath(); b.ellipse(x - rx * .25, y - ry * .3, rx * .45, ry * .3, a, 0, TAU); b.fill();
    }
    b.lineCap = 'round';
    for (let i = 0; i < 12; i++) {     // 水草
      const x = R() * CW, h = (26 + R() * 44) * S, sw = (R() - .5) * 26 * S, y = i < 8 ? CH + 2 : R() * CH;
      b.strokeStyle = 'rgba(' + Math.round(70 + 60 * t) + ',' + Math.round(170 - 30 * t) + ',' + Math.round(110 + 70 * t) + ',' + (.34 - .16 * t) + ')'; b.lineWidth = (2.2 + R() * 2) * S;
      b.beginPath(); b.moveTo(x, y); b.quadraticCurveTo(x + sw, y - h * .5, x + sw * .3, y - h); b.stroke();
    }
    const vg = b.createRadialGradient(CW / 2, CH / 2, CH * .32, CW / 2, CH / 2, CW * .72);
    if (t > 0.05) { vg.addColorStop(0, 'rgba(235,245,255,0)'); vg.addColorStop(1, 'rgba(235,245,255,' + (.42 * t) + ')'); } else { vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,.28)'); }
    b.fillStyle = vg; b.fillRect(0, 0, CW, CH);
    if (t > 0.05) {                    // 霜
      b.strokeStyle = 'rgba(255,255,255,' + (.5 * t) + ')'; b.lineWidth = 1;
      for (let i = 0; i < 60 * t; i++) {
        const e = (R() * 4) | 0, u = R(), dd = R() * 26 * S, x = e === 0 ? dd : e === 1 ? CW - dd : u * CW, y = e === 2 ? dd : e === 3 ? CH - dd : u * CH, r = (2 + R() * 4) * S;
        b.beginPath(); for (let j = 0; j < 3; j++) { const a = j * Math.PI / 3; b.moveTo(x - Math.cos(a) * r, y - Math.sin(a) * r); b.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r); } b.stroke();
      }
    }
  }
  function colOf(c) { if (st.color === 'fam') return FAMC[c.fam]; const t = TR[st.color]; return RAMP[clamp(Math.round((c[st.color] - t.rlo) / (t.rhi - t.rlo) * 15), 0, 15)]; }
  const frac = v => v - Math.floor(v);

  function drawMain() {
    const g = GS.main.g, w = st.w, crea = w.crea, n = crea.length;
    st.coldVis += (clamp(env.cold + (env.ice ? .6 : 0), 0, 1) - st.coldVis) * .06;
    makeBg(); g.drawImage(bgC, 0, 0, CW, CH);
    const cold = st.coldVis;
    // 光のゆらぎ
    for (let i = 0; i < 5; i++) {
      const x = CW * (.5 + .46 * Math.sin(AT * (.05 + i * .013) + i * 2.1)), y = CH * (.5 + .44 * Math.cos(AT * (.04 + i * .011) + i * 1.3)), r = (90 + i * 22) * S;
      const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, 'rgba(200,255,250,.075)'); gr.addColorStop(1, 'rgba(200,255,250,0)');
      g.fillStyle = gr; g.fillRect(x - r, y - r, r * 2, r * 2);
    }
    // エサ場
    if (env.clump > 0) for (const p of w.patches) {
      const x = p.x * S, y = p.y * S, r = K.PATCH_SD * 2.3 * S, gr = g.createRadialGradient(x, y, 0, x, y, r);
      gr.addColorStop(0, 'rgba(150,240,120,' + (.2 * env.clump / 100) + ')'); gr.addColorStop(1, 'rgba(150,240,120,0)'); g.fillStyle = gr; g.fillRect(x - r, y - r, r * 2, r * 2);
    }
    // ただようつぶ（寒いと雪のように落ちる）
    g.fillStyle = cold > .3 ? 'rgba(255,255,255,.5)' : 'rgba(210,255,230,.22)';
    g.beginPath();
    for (let i = 0; i < 30; i++) {
      const a = i * 12.9898, x = frac(frac(Math.sin(a) * 43758.5) + AT * (i % 3 - 1) * .006 + Math.sin(AT * .5 + i) * .004) * CW, y = frac(frac(Math.sin(a * 1.7) * 2375.3) + AT * (cold > .3 ? .02 + (i % 5) * .006 : -.004 - (i % 4) * .002)) * CH, r = (.8 + (i % 3) * .5) * Math.max(.7, S);
      g.moveTo(x + r, y); g.arc(x, y, r, 0, TAU);
    }
    g.fill();
    // 軌跡
    if (!st.paused) {
      TX.globalCompositeOperation = 'destination-out'; TX.fillStyle = 'rgba(0,0,0,.085)'; TX.fillRect(0, 0, CW, CH); TX.globalCompositeOperation = 'source-over';
      for (let i = 0; i < n; i++) { const c = crea[i]; TX.fillStyle = colOf(c); TX.fillRect(c.x * S - 1, c.y * S - 1, 2, 2); }
    }
    g.globalAlpha = .5; g.drawImage(trC, 0, 0, CW, CH); g.globalAlpha = 1;
    // エサ
    const fr = Math.max(1.5, 2.3 * S), halo = w.nFood < 380;
    if (halo) { g.fillStyle = 'rgba(160,240,120,.22)'; g.beginPath(); for (const cell of w.grid) for (const f of cell) { const x = f.x * S, y = f.y * S; g.moveTo(x + fr * 2, y); g.arc(x, y, fr * 2, 0, TAU); } g.fill(); }
    g.fillStyle = '#b6f27a'; g.beginPath();
    for (const cell of w.grid) for (const f of cell) { const x = f.x * S, y = f.y * S, a = w.tick - f.t, r = a < 14 ? fr * (.3 + a / 14 * (1 + .35 * Math.sin(a / 14 * Math.PI))) : fr; g.moveTo(x + r, y); g.arc(x, y, r, 0, TAU); }
    g.fill();
    // 生き物
    const boost = S < .75 ? 1.3 : 1.08, low = n > 340, sel = st.sel;
    g.lineWidth = 1;
    for (let i = 0; i < n; i++) {
      const c = crea[i], x = c.x * S, y = c.y * S, age = w.tick - c.born, grow = age < 36 ? .5 + age / 72 : 1;
      const r = Math.max(2.4, (3.2 + c.size * 2.8) * S * boost) * grow, cs = Math.cos(c.dir), sn = Math.sin(c.dir), col = colOf(c);
      const lifeLeft = (c.life - age) / c.life;
      g.globalAlpha = lifeLeft < .08 ? .45 + lifeLeft * 6 : 1;
      // ひれ（速いほど長く、速くゆれる）
      const wig = Math.sin(AT * (5 + 6 * c.spd) + c.id * 1.7) * .45, tl = r * (.45 + .85 * c.spd), ta = c.dir + Math.PI + wig, bx = x - cs * r * 1.0, by = y - sn * r * 1.0;
      g.fillStyle = col; g.globalAlpha *= .78;
      g.beginPath(); g.moveTo(bx, by); g.lineTo(bx + Math.cos(ta + .5) * tl, by + Math.sin(ta + .5) * tl); g.lineTo(bx + Math.cos(ta) * tl * .55, by + Math.sin(ta) * tl * .55); g.lineTo(bx + Math.cos(ta - .5) * tl, by + Math.sin(ta - .5) * tl); g.closePath(); g.fill();
      if (!low && c.spd > 1.3) {       // 速い生き物は横のひれも出る
        const fl = r * Math.min(1.5, .35 + .5 * (c.spd - 1.3)), fa = 2.3 + wig * .4;
        g.beginPath();
        g.moveTo(x - sn * r * .7, y + cs * r * .7); g.lineTo(x - sn * r * .7 + Math.cos(c.dir + fa) * fl, y + cs * r * .7 + Math.sin(c.dir + fa) * fl); g.lineTo(x - cs * r * .5 - sn * r * .6, y - sn * r * .5 + cs * r * .6);
        g.moveTo(x + sn * r * .7, y - cs * r * .7); g.lineTo(x + sn * r * .7 + Math.cos(c.dir - fa) * fl, y - cs * r * .7 + Math.sin(c.dir - fa) * fl); g.lineTo(x - cs * r * .5 + sn * r * .6, y - sn * r * .5 - cs * r * .6);
        g.fill();
      }
      g.globalAlpha /= .78;
      // 体
      g.beginPath(); g.ellipse(x, y, r * 1.22, r * .9, c.dir, 0, TAU); g.fill();
      if (!low) { g.strokeStyle = 'rgba(0,0,0,.38)'; g.stroke(); }
      if (c.e < 12 && !low) { g.fillStyle = 'rgba(0,0,0,.22)'; g.fill(); }
      // 目（視野が広いほど大きい）
      const er = r * clamp(.14 + .30 * c.sense / K.SENSE0, .2, .92), ex = x + cs * r * .52, ey = y + sn * r * .52;
      g.fillStyle = '#fff'; g.beginPath(); g.arc(ex, ey, er, 0, TAU); g.fill();
      if (!low || er > 2) { g.fillStyle = '#0b1220'; g.beginPath(); g.arc(ex + cs * er * .3, ey + sn * er * .3, er * .55, 0, TAU); g.fill(); }
      // 生まれたての突然変異
      if (c.mut && age < 110) { const a = 1 - age / 110; g.strokeStyle = 'rgba(255,250,190,' + (.9 * a) + ')'; g.lineWidth = 1.6; g.beginPath(); g.arc(x, y, r * (1.7 + .25 * Math.sin(AT * 9 + c.id)), 0, TAU); g.stroke(); g.lineWidth = 1; }
      if (w.tick - c.flee < 4 && !low) { g.strokeStyle = 'rgba(255,255,255,.75)'; g.beginPath(); g.moveTo(x - cs * r * 2.2 - sn * r * .5, y - sn * r * 2.2 + cs * r * .5); g.lineTo(x - cs * r * 3.2 - sn * r * .5, y - sn * r * 3.2 + cs * r * .5); g.moveTo(x - cs * r * 2.2 + sn * r * .5, y - sn * r * 2.2 - cs * r * .5); g.lineTo(x - cs * r * 3.2 + sn * r * .5, y - sn * r * 3.2 - cs * r * .5); g.stroke(); }
    }
    g.globalAlpha = 1;
    if (sel && !sel.dead) {
      const x = sel.x * S, y = sel.y * S;
      g.setLineDash([5, 4]); g.strokeStyle = 'rgba(255,255,255,.8)'; g.lineWidth = 1.2; g.beginPath(); g.arc(x, y, sel.sense * S, 0, TAU); g.stroke(); g.setLineDash([]);
      g.strokeStyle = '#fff'; g.lineWidth = 2; g.beginPath(); g.arc(x, y, Math.max(7, (3.2 + sel.size * 2.8) * S * boost * 1.7), 0, TAU); g.stroke(); g.lineWidth = 1;
    }
    // 天敵
    for (const p of w.preds) {
      const x = p.x * S, y = p.y * S, r = Math.max(6, 11 * S * (S < .75 ? 1.2 : 1)), cs = Math.cos(p.dir), sn = Math.sin(p.dir), hunt = p.chase > 0, wig = Math.sin(AT * (hunt ? 16 : 6) + p.x) * .4, ta = p.dir + Math.PI + wig;
      const bx = x - cs * r * 1.5, by = y - sn * r * 1.5, tl = r * 1.5;
      g.fillStyle = '#3b0a2e'; g.beginPath(); g.moveTo(bx, by); g.lineTo(bx + Math.cos(ta + .6) * tl, by + Math.sin(ta + .6) * tl); g.lineTo(bx + Math.cos(ta) * tl * .5, by + Math.sin(ta) * tl * .5); g.lineTo(bx + Math.cos(ta - .6) * tl, by + Math.sin(ta - .6) * tl); g.closePath(); g.fill();
      g.beginPath(); g.moveTo(x - sn * r * .7, y + cs * r * .7); g.lineTo(x - cs * r * .9 - sn * r * 1.5, y - sn * r * .9 + cs * r * 1.5); g.lineTo(x - cs * r * .9, y - sn * r * .9); g.moveTo(x + sn * r * .7, y - cs * r * .7); g.lineTo(x - cs * r * .9 + sn * r * 1.5, y - sn * r * .9 - cs * r * 1.5); g.lineTo(x - cs * r * .9, y - sn * r * .9); g.fill();
      g.fillStyle = hunt ? '#9f1239' : '#6b213f'; g.beginPath(); g.ellipse(x, y, r * 1.7, r * .85, p.dir, 0, TAU); g.fill(); g.strokeStyle = 'rgba(0,0,0,.5)'; g.stroke();
      if (hunt) { g.fillStyle = '#fff'; g.beginPath(); const mx = x + cs * r * 1.55, my = y + sn * r * 1.55; g.moveTo(mx, my); g.lineTo(x + cs * r * .9 - sn * r * .5, y + sn * r * .9 + cs * r * .5); g.lineTo(x + cs * r * 1.05, y + sn * r * 1.05); g.lineTo(x + cs * r * .9 + sn * r * .5, y + sn * r * .9 - cs * r * .5); g.closePath(); g.fill(); }
      for (const sd of [-1, 1]) { const ex = x + cs * r * .7 + sd * -sn * r * .45, ey = y + sn * r * .7 + sd * cs * r * .45; g.fillStyle = '#fde047'; g.beginPath(); g.arc(ex, ey, r * .2, 0, TAU); g.fill(); g.fillStyle = '#111'; g.beginPath(); g.arc(ex + cs * r * .05, ey + sn * r * .05, r * .09, 0, TAU); g.fill(); }
      if (w.tick - p.bite < 14) { const a = 1 - (w.tick - p.bite) / 14; g.strokeStyle = 'rgba(255,90,90,' + a + ')'; g.lineWidth = 2.5; g.beginPath(); g.arc(x + cs * r, y + sn * r, r * (1 + 1.4 * (1 - a)), 0, TAU); g.stroke(); g.lineWidth = 1; }
    }
    // 演出
    for (let i = FX.length - 1; i >= 0; i--) {
      const f = FX[i], L = f.k === 'mut' ? .8 : f.k === 'eat' ? .28 : f.k === 'split' ? .45 : .6, u = (AT - f.t) / L;
      if (u >= 1 || u < 0) { FX[i] = FX[FX.length - 1]; FX.pop(); continue; }
      const x = f.x * S, y = f.y * S, r = Math.max(2.4, f.r * S), a = 1 - u;
      if (f.k === 'eat') { g.strokeStyle = 'rgba(220,255,170,' + a + ')'; g.lineWidth = 1.3; g.beginPath(); g.arc(x, y, 2 + u * 7, 0, TAU); g.stroke(); }
      else if (f.k === 'split') { g.strokeStyle = f.col; g.globalAlpha = a * .9; g.lineWidth = 2; g.beginPath(); g.arc(x, y, r * (1.2 + u * 2.4), 0, TAU); g.stroke(); g.globalAlpha = 1; }
      else if (f.k === 'mut') {
        g.strokeStyle = 'rgba(255,250,180,' + a + ')'; g.lineWidth = 1.8; g.beginPath();
        for (let j = 0; j < 8; j++) { const an = j * TAU / 8 + u * 1.2, r0 = r * (1.4 + u * 1.5), r1 = r0 + r * (.9 + (j % 2) * .9) * (1 - u * .4); g.moveTo(x + Math.cos(an) * r0, y + Math.sin(an) * r0); g.lineTo(x + Math.cos(an) * r1, y + Math.sin(an) * r1); }
        g.stroke(); g.strokeStyle = 'rgba(255,255,255,' + a * .8 + ')'; g.beginPath(); g.arc(x, y, r * (1.2 + u * 2.2), 0, TAU); g.stroke();
      }
      else if (f.k === 'bite') { g.fillStyle = 'rgba(255,80,80,' + a + ')'; g.beginPath(); for (let j = 0; j < 6; j++) { const an = j * TAU / 6 + .3, d = r * (.8 + u * 2.6); g.moveTo(x + Math.cos(an) * d + 2, y + Math.sin(an) * d); g.arc(x + Math.cos(an) * d, y + Math.sin(an) * d, 2 * a + .6, 0, TAU); } g.fill(); }
      else { g.strokeStyle = 'rgba(255,255,255,' + a * (f.k === 'old' ? .55 : .8) + ')'; g.lineWidth = 1.2; g.beginPath(); g.arc(x, y - u * 12 * S, r * (1 - u * .55), 0, TAU); g.stroke(); if (f.k === 'die') { g.fillStyle = 'rgba(255,255,255,' + a * .18 + ')'; g.fill(); } }
      g.lineWidth = 1;
    }
    // 表示
    g.font = '700 ' + (CW < 420 ? 11 : 12.5) + 'px system-ui,sans-serif'; g.textBaseline = 'middle';
    const tag = (txt, x, y, right, bgc) => { const tw = g.measureText(txt).width + 14, h = CW < 420 ? 20 : 23, x0 = right ? x - tw : x; g.fillStyle = bgc || 'rgba(4,22,30,.62)'; g.beginPath(); g.roundRect ? g.roundRect(x0, y, tw, h, 8) : g.rect(x0, y, tw, h); g.fill(); g.fillStyle = '#fff'; g.fillText(txt, x0 + 7, y + h / 2 + .5); return h; };
    const s = w.stats(); let ty = 8;
    tag('第' + Math.round(s.gen) + '世代・' + s.pop + 'ひき', 8, 8);
    const ex = st.exp;
    if (ex && !ex.done) ty += 4 + tag('🧪 実験中 ' + Math.min(100, Math.round(w.tick / ex.T * 100)) + '%', CW - 8, ty, true, 'rgba(2,132,199,.85)');
    else if (st.speed > 1 && !st.paused) ty += 4 + tag('⏩ ×' + st.speed, CW - 8, ty, true);
    if (env.ice) ty += 4 + tag('🧊 氷河期', CW - 8, ty, true, 'rgba(30,64,120,.8)');
    if (st.paused) tag('⏸ 一時停止中', CW - 8, ty, true);
    if (!n) {
      g.fillStyle = 'rgba(4,18,26,.62)'; g.fillRect(0, 0, CW, CH); g.fillStyle = '#fff'; g.textAlign = 'center';
      g.font = '700 ' + (CW < 420 ? 15 : 20) + 'px system-ui,sans-serif'; g.fillText('絶滅——環境が厳しすぎたようです', CW / 2, CH / 2 - 12);
      g.font = (CW < 420 ? 11.5 : 13) + 'px system-ui,sans-serif'; g.fillText('エサを増やして「↺ 最初から」でやり直せます', CW / 2, CH / 2 + 14); g.textAlign = 'start';
    }
    g.textBaseline = 'alphabetic';
  }

  // ---------- グラフ ----------
  function axes(g, W, H, L, R, T, B) { g.fillStyle = '#fff'; g.fillRect(0, 0, W, H); g.font = '11px system-ui,sans-serif'; g.textBaseline = 'middle'; g.lineWidth = 1; }
  function timeScale(h, L, pw) { const t0 = h[0].tick, t1 = Math.max(h[h.length - 1].tick, t0 + 600); return t => L + (t - t0) / (t1 - t0) * pw; }
  function drawMarks(g, X, L, R, T, B, W, H) {
    g.setLineDash([3, 3]); g.strokeStyle = 'rgba(20,24,29,.45)'; g.fillStyle = '#14181d'; g.textAlign = 'center';
    for (const m of st.marks) { const x = X(m.tick); if (x < L - 1 || x > W - R + 1) continue; g.beginPath(); g.moveTo(x, T); g.lineTo(x, H - B); g.stroke(); g.fillText(m.label, clamp(x, L + 8, W - R - 8), T + 7); }
    g.setLineDash([]); g.textAlign = 'start';
  }
  function drawPop() {
    const { g, w: W, h: H } = GS.pop, h = st.w.hist, n = h.length, L = 36, R = 10, T = 8, B = 18, pw = W - L - R, ph = H - T - B;
    axes(g, W, H);
    let mx = 60; for (const q of h) if (q.pop > mx) mx = q.pop; mx = Math.ceil(mx / 50) * 50;
    const X = timeScale(h, L, pw), Y = v => T + ph - v / mx * ph;
    g.strokeStyle = '#e9e5db'; g.fillStyle = '#59616c'; g.textAlign = 'right';
    for (const v of [0, mx / 2, mx]) { g.beginPath(); g.moveTo(L, Y(v)); g.lineTo(W - R, Y(v)); g.stroke(); g.fillText(String(v), L - 5, Y(v)); }
    g.textAlign = 'start';
    if (n > 1) {
      const cum = new Float32Array(n);
      for (let k = 0; k < K.FAM; k++) {
        g.beginPath();
        for (let i = 0; i < n; i++) g.lineTo(X(h[i].tick), Y(cum[i] + h[i].fam[k]));
        for (let i = n - 1; i >= 0; i--) { g.lineTo(X(h[i].tick), Y(cum[i])); cum[i] += h[i].fam[k]; }
        g.closePath(); g.fillStyle = FAMC[k]; g.fill();
      }
      g.strokeStyle = 'rgba(20,24,29,.85)'; g.lineWidth = 1.5; g.beginPath(); for (let i = 0; i < n; i++) g.lineTo(X(h[i].tick), Y(h[i].pop)); g.stroke(); g.lineWidth = 1;
    }
    drawMarks(g, X, L, R, T, B, W, H);
    g.fillStyle = '#59616c'; g.fillText('はじめ', L, H - 7); g.textAlign = 'right'; g.fillText('いま（第' + Math.round(h[n - 1].gen) + '世代）', W - R, H - 7); g.textAlign = 'start';
  }
  function drawTrait() {
    const { g, w: W, h: H } = GS.trait, h = st.w.hist, n = h.length, L = 36, R = W < 420 ? 86 : 104, T = 8, B = 18, pw = W - L - R, ph = H - T - B, ex = st.exp;
    axes(g, W, H);
    let lo = .7, hi = 1.5;
    for (const q of h) if (q.pop) for (const k of TKEYS) { const v = q[k] / TR[k].base; if (v < lo) lo = v; if (v > hi) hi = v; }
    const A = ex && ex.A && TR[ex.def.m] ? ex.A.hist : null;
    if (A) for (const q of A) if (q.pop) { const v = q[ex.def.m] / TR[ex.def.m].base; if (v < lo) lo = v; if (v > hi) hi = v; }
    lo = Math.floor(lo * 10 - .3) / 10; hi = Math.ceil(hi * 10 + .3) / 10;
    const X = timeScale(h, L, pw), Y = v => T + ph - (v - lo) / (hi - lo) * ph, stp = hi - lo > 1.6 ? .5 : .2;
    g.fillStyle = '#59616c'; g.textAlign = 'right';
    for (let v = Math.ceil(lo / stp - 1e-6) * stp; v <= hi + 1e-6; v += stp) { const one = Math.abs(v - 1) < 1e-6; g.strokeStyle = one ? 'rgba(20,24,29,.55)' : '#e9e5db'; if (one) g.setLineDash([4, 3]); g.beginPath(); g.moveTo(L, Y(v)); g.lineTo(W - R, Y(v)); g.stroke(); g.setLineDash([]); g.fillText('×' + v.toFixed(1), L - 5, Y(v)); }
    g.textAlign = 'start';
    const line = (hh, k, dash, alpha) => { g.strokeStyle = TR[k].c; g.globalAlpha = alpha; g.lineWidth = dash ? 1.6 : 2.2; if (dash) g.setLineDash([5, 4]); g.beginPath(); let on = false; for (const q of hh) { if (!q.pop) continue; const x = X(q.tick), y = Y(q[k] / TR[k].base); on ? g.lineTo(x, y) : g.moveTo(x, y); on = true; } g.stroke(); g.setLineDash([]); g.globalAlpha = 1; g.lineWidth = 1; };
    if (A) line(A, ex.def.m, true, .75);
    for (const k of TKEYS) line(h, k, false, 1);
    drawMarks(g, X, L, R, T, B, W, H);
    // 線の右はしの名前
    const last = h[n - 1], labs = [];
    if (last.pop) for (const k of TKEYS) labs.push({ y: Y(last[k] / TR[k].base), t: TR[k].n + ' ×' + (last[k] / TR[k].base).toFixed(2), c: TR[k].c });
    if (A && A[A.length - 1].pop) labs.push({ y: Y(A[A.length - 1][ex.def.m] / TR[ex.def.m].base), t: 'くらべる世界', c: TR[ex.def.m].c, d: true });
    labs.sort((a, b) => a.y - b.y);
    for (let i = 1; i < labs.length; i++) if (labs[i].y - labs[i - 1].y < 13) labs[i].y = labs[i - 1].y + 13;
    for (let i = labs.length - 1; i >= 0; i--) { if (labs[i].y > H - B - 4) labs[i].y = H - B - 4; if (i < labs.length - 1 && labs[i + 1].y - labs[i].y < 13) labs[i].y = labs[i + 1].y - 13; }
    g.font = '700 11.5px system-ui,sans-serif';
    for (const l of labs) { g.fillStyle = l.c; g.globalAlpha = l.d ? .8 : 1; g.fillText(l.t, W - R + 6, l.y); } g.globalAlpha = 1;
    g.font = '11px system-ui,sans-serif'; g.fillStyle = '#59616c'; g.fillText('はじめ', L, H - 7); g.textAlign = 'right'; g.fillText('いま', W - R, H - 7); g.textAlign = 'start';
  }
  function drawHist() {
    const { g, w: W, h: H } = GS.hist, col = W >= 560, crea = st.w.crea, NB = 18;
    axes(g, W, H);
    TKEYS.forEach((k, j) => {
      const t = TR[k], x0 = col ? j * W / 3 : 0, y0 = col ? 0 : j * H / 3, w = col ? W / 3 : W, hh = col ? H : H / 3, L = 12, R = 12, T = 26, B = 26, pw = w - L - R, ph = hh - T - B;
      const cnt = new Array(NB).fill(0); let sum = 0;
      for (const c of crea) { cnt[clamp(Math.floor((c[k] - t.lo) / (t.hi - t.lo) * NB), 0, NB - 1)]++; sum += c[k]; }
      const mxc = Math.max(1, ...cnt), hb = HB[k], bw = pw / NB;
      for (let i = 0; i < NB; i++) hb[i] += (cnt[i] / mxc - hb[i]) * .22;
      if (j) { g.strokeStyle = '#e9e5db'; g.beginPath(); col ? (g.moveTo(x0, 8), g.lineTo(x0, H - 8)) : (g.moveTo(8, y0), g.lineTo(W - 8, y0)); g.stroke(); }
      g.fillStyle = t.c; for (let i = 0; i < NB; i++) { const bh = hb[i] * ph; if (bh > .3) g.fillRect(x0 + L + i * bw + 1, y0 + T + ph - bh, bw - 2, bh); }
      g.strokeStyle = '#59616c'; g.beginPath(); g.moveTo(x0 + L, y0 + T + ph + .5); g.lineTo(x0 + L + pw, y0 + T + ph + .5); g.stroke();
      const px = v => x0 + L + clamp((v - t.lo) / (t.hi - t.lo), 0, 1) * pw, bx = px(t.base);
      g.fillStyle = '#14181d'; g.beginPath(); g.moveTo(bx, y0 + T + ph + 2); g.lineTo(bx - 4.5, y0 + T + ph + 9); g.lineTo(bx + 4.5, y0 + T + ph + 9); g.closePath(); g.fill();
      g.font = '700 12px system-ui,sans-serif'; g.fillStyle = t.c; g.textAlign = 'start'; g.fillText(t.n + '（' + t.part + '）', x0 + L, y0 + 13);
      if (crea.length) {
        const mean = sum / crea.length, mx = px(mean);
        g.strokeStyle = '#14181d'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(mx, y0 + T - 2); g.lineTo(mx, y0 + T + ph); g.stroke(); g.lineWidth = 1;
        g.textAlign = 'right'; g.fillStyle = '#14181d'; g.fillText('平均 ×' + (mean / t.base).toFixed(2), x0 + w - R, y0 + 13);
      }
      g.font = '11px system-ui,sans-serif'; g.fillStyle = '#59616c'; g.textAlign = 'start'; g.fillText('← ' + t.a, x0 + L, y0 + hh - 8); g.textAlign = 'right'; g.fillText(t.b + ' →', x0 + w - R, y0 + hh - 8);
      g.textAlign = 'center'; g.fillText('▲はじめ', clamp(bx, x0 + L + 62, x0 + w - R - 62), y0 + hh - 8); g.textAlign = 'start';
    });
  }

  // ---------- 文字の表示 ----------
  const X2 = v => '×' + v.toFixed(2);
  function dom() {
    const s = st.w.stats();
    $('stPop').textContent = s.pop + ' ひき'; $('stPopS').textContent = env.pred > 0 ? '天敵 ' + st.w.preds.length + 'ひき' : 'エサ ' + st.w.nFood + 'こ';
    $('stGen').textContent = '第 ' + Math.round(s.gen) + ' 世代';
    $('stSpd').textContent = s.pop ? X2(s.spd) : '—'; $('stSize').textContent = s.pop ? X2(s.size) : '—'; $('stSense').textContent = s.pop ? X2(s.sense / K.SENSE0) : '—';
    $('stFam').textContent = s.fams + ' つ';
    const c = st.sel, el = $('evSel');
    if (!c) el.textContent = '👆 生き物をタップ（クリック）すると、その1ぴきの形質が見られます。';
    else el.innerHTML = '<i style="background:' + FAMC[c.fam] + '"></i>' + (c.dead ? '<b>この生き物は死にました。</b>' : '<b>えらんだ生き物</b>：') + FAMN[c.fam] + 'の家系・第' + c.g + '世代・速さ ' + X2(c.spd) + '・大きさ ' + X2(c.size) + '・視野 ' + X2(c.sense / K.SENSE0) + '・子ども ' + c.kids + 'ひき' + (c.dead ? '' : '・エネルギー ' + Math.max(0, Math.round(c.e))) + (c.mut ? '（突然変異で生まれた）' : '') + '<br><small>1ぴきの形質は、生まれてから死ぬまで変わりません。白い点線の輪が、この生き物の視野です。</small>';
    const ex = st.exp; if (ex && !ex.done) { const p = ex.card.querySelector('.ev-prog i'); if (p) p.style.width = Math.min(100, st.w.tick / ex.T * 100) + '%'; }
  }
  const fWord = v => v <= 8 ? '少ない' : v <= 13 ? 'やや少ない' : v <= 21 ? 'ふつう' : '豊富';
  const muWord = v => (v <= 5 ? '小さい' : v <= 12 ? 'ふつう' : '大きい') + '（±' + v + '%）';
  const clWord = v => v <= 0 ? 'まばら（全体に出る）' : v < 40 ? '少しかたまる' : v < 75 ? 'かたまる' : '強くかたまる';
  const coWord = v => v <= 0 ? 'あたたかい' : v < 35 ? 'すずしい' : v < 70 ? '寒い' : 'とても寒い';
  const LEG = { fam: '色＝家系（はじめの8つの家系の子孫）。色は生き残りに関係しません。', spd: '色＝速さ。青緑＝おそい、赤＝はやい。', size: '色＝大きさ。青緑＝小さい、赤＝大きい。', sense: '色＝視野。青緑＝せまい、赤＝広い。' };
  function curPre() { return PRE.find(p => !env.ice && p.e.food === env.food && p.e.clump === env.clump && p.e.cold === env.cold && p.e.pred === env.pred); }
  function syncUI() {
    $('f').value = env.food; $('fL').textContent = fWord(env.food);
    $('cl').value = env.clump; $('clL').textContent = clWord(env.clump);
    $('co').value = Math.round(env.cold * 100); $('coL').textContent = coWord(env.cold * 100);
    $('pr').value = env.pred; $('prL').textContent = env.pred ? env.pred + 'ひき' : 'いない';
    $('mu').value = env.mutSize; $('muL').textContent = muWord(env.mutSize);
    $('mr').value = env.mutRate; $('mrL').textContent = env.mutRate + '%';
    $('iceBtn').classList.toggle('is-on', env.ice); $('iceBtn').textContent = env.ice ? '🌤 氷河期を終わらせる' : '🧊 氷河期を起こす';
    $('pauseBtn').textContent = st.paused ? '▶ 再生' : '⏸ 一時停止';
    const p = curPre();
    $('evPre').querySelectorAll('button').forEach(b => b.classList.toggle('on', !!p && b.dataset.k === p.k));
    $('evPreNote').textContent = env.ice ? '🧊 氷河期：エサが' + K.ICE + '倍にへっています。個体数がへり、遠くのエサを見つけられる生き物が残りやすくなります。' : p ? p.d : '自分で決めた世界です。しばらく進めて、どの形質が残るか見てみましょう。';
    $('evSpeed').querySelectorAll('button').forEach(b => b.classList.toggle('on', +b.dataset.s === st.speed));
    $('evColor').querySelectorAll('button').forEach(b => b.classList.toggle('on', b.dataset.c === st.color));
    $('evLegend').textContent = LEG[st.color];
  }

  // ---------- 実験カード ----------
  const cardsEl = $('evCards');
  cardsEl.innerHTML = EXPS.map((e, i) => '<div class="ev-card" data-id="' + e.id + '"><span class="ev-card-n">実験' + (i + 1) + '</span><p class="ev-card-q">' + e.q + '</p><p class="ev-card-d">' + e.d + '</p>'
    + '<div class="ev-pred" role="group" aria-label="予想"><span>予想：</span>' + e.ch.map(c => '<button type="button" data-k="' + c.k + '">' + c.t + '</button>').join('') + '</div>'
    + '<button class="btn btn-primary ev-go" type="button">▶ 実験する</button><div class="ev-prog"><i></i></div><div class="ev-res" hidden></div></div>').join('');
  function cardsIdle() { cardsEl.querySelectorAll('.ev-card').forEach(c => { c.classList.remove('run'); c.querySelector('.ev-go').textContent = c.querySelector('.ev-res').hidden ? '▶ 実験する' : '↺ もう一度 実験する'; }); }
  function cancelExp() { if (st.exp && !st.exp.done) { st.exp = null; cardsIdle(); msg('実験を中止しました（とちゅうで環境を変えたため）。'); } }
  function msg(html) { const m = $('evMsg'); if (!html) { m.hidden = true; return; } m.innerHTML = html; m.hidden = false; }
  function startExp(def, pred, seed) {
    const card = cardsEl.querySelector('[data-id="' + def.id + '"]');
    Object.assign(env, defEnv(), def.env);
    const sd = seed == null ? newSeed() : seed >>> 0;
    build(sd, true);
    Object.assign(env, def.env);
    const A = def.m === 'fams' || def.m === 'none' ? null : makeWorld(sd, defEnv());
    st.exp = { def, pred, A, T: EXP_T, done: false, card, s0: st.w.stats() };
    st.paused = false; cardsIdle(); card.classList.add('run'); card.querySelector('.ev-res').hidden = true; card.querySelector('.ev-go').textContent = '実験中…';
    msg('🧪 <b>実験中</b>：' + def.q + '　箱庭とグラフを見ていよう。'); syncUI();
  }
  function judge(ex) {
    const def = ex.def, B = st.w.stats(), A = ex.A ? ex.A.stats() : null, f2 = v => v.toFixed(2);
    if (!B.pop || (A && !A.pop)) return { k: 'ext', html: '<b class="ng">絶滅してしまいました。</b>これも結果のひとつです。もう一度ためしてみましょう。' };
    let k, lines;
    if (def.m === 'fams') { k = B.fams < K.FAM ? 'down' : 'same'; lines = 'はじめ：家系 ' + K.FAM + 'つ → ' + Math.round(B.gen) + '世代あと：<b>' + B.fams + 'つ</b>'; }
    else if (def.m === 'none') { const d = Math.max(...TKEYS.map(t => Math.abs(B[t] / ex.s0[t] - 1))); k = d < .005 ? 'same' : 'chg'; lines = Math.round(B.gen) + '世代あと：速さ ' + X2(B.spd) + '・大きさ ' + X2(B.size) + '・視野 ' + X2(B.sense / K.SENSE0); }
    else {
      const t = TR[def.m], a = A[def.m] / t.base, b = B[def.m] / t.base, r = b / a, mx = Math.max(a, b, 1.2);
      k = r > 1.05 ? 'up' : r < .95 ? 'down' : 'same';
      lines = '<span class="ev-bar"><span>ふつうの世界</span><u><i style="width:' + (a / mx * 100).toFixed(0) + '%;background:#94a3b8"></i></u><b>' + t.n + ' ×' + f2(a) + '</b></span>'
        + '<span class="ev-bar"><span>' + def.bn + '</span><u><i style="width:' + (b / mx * 100).toFixed(0) + '%;background:' + t.c + '"></i></u><b>' + t.n + ' ×' + f2(b) + '</b></span>'
        + 'ふつうの世界の <b>' + f2(r) + '倍</b>（' + Math.round(B.gen) + '世代あと）';
    }
    const word = (def.ch.find(c => c.k === k) || { t: k }).t, hit = k === ex.pred;
    return { k, hit, a: A, b: B, html: (hit ? '<b class="ok">🎯 予想どおり！</b>' : '<b class="ng">🤔 予想とちがいました。</b>') + ' 結果は「<b>' + word + '</b>」。<br>' + lines + '<br>' + def.why + '<br><small>ぐうぜんも入るので、もう一度やると少しちがう結果になります（結果が変わることもあります）。</small>' };
  }
  function finishExp() {
    const ex = st.exp, r = judge(ex); ex.done = true; ex.result = r; st.speed = 1;
    const res = ex.card.querySelector('.ev-res'); res.innerHTML = r.html; res.hidden = false; cardsIdle();
    msg('🧪 <b>実験がおわりました。</b>' + r.html + '<br><a href="#evCards">実験カードにもどる ↓</a>'); syncUI();
  }
  cardsEl.addEventListener('click', e => {
    const card = e.target.closest('.ev-card'); if (!card) return; const def = EXPS.find(x => x.id === card.dataset.id);
    const pb = e.target.closest('.ev-pred button');
    if (pb) { card.querySelectorAll('.ev-pred button').forEach(b => b.classList.toggle('on', b === pb)); return; }
    if (e.target.closest('.ev-go')) {
      if (st.exp && !st.exp.done) return;
      const on = card.querySelector('.ev-pred button.on');
      if (!on) { const go = card.querySelector('.ev-go'), o = go.textContent; go.textContent = '先に予想をえらんでね'; setTimeout(() => { if (go.textContent === '先に予想をえらんでね') go.textContent = o; }, 1500); return; }
      startExp(def, on.dataset.k);
      cv.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
  });

  // ---------- 進める・かく ----------
  function advance(n, budget) {
    const w = st.w, ex = st.exp && !st.exp.done ? st.exp : null, t0 = performance.now();
    for (let i = 0; i < n; i++) {
      fxOn = i >= n - 2;
      if (!w.crea.length && !ex) break;
      w.step(); if (ex && ex.A && ex.A.crea.length) ex.A.step();
      if (ex && (w.tick >= ex.T || !w.crea.length)) { fxOn = true; finishExp(); break; }
      if (budget && (i & 3) === 3 && performance.now() - t0 > budget) break;
    }
    fxOn = true;
  }
  function drawAll(force) {
    if (force || seen('cv')) drawMain();
    if (force || st.frame % 2 === 0) { if (force || seen('graph')) drawPop(); if (force || seen('evTrait')) drawTrait(); }
    if (force || seen('evHist')) drawHist();
    if (force || st.frame % 6 === 0) dom();
  }
  let lastT = 0;
  function loop(ts) {
    const dt = Math.min(.05, lastT ? (ts - lastT) / 1000 : .016); lastT = ts; st.frame++;
    if (st.frame % 40 === 0) fitAll();
    if (!st.paused) { AT += dt; advance(st.exp && !st.exp.done ? 20 : st.speed, 13); }
    drawAll(false);
    requestAnimationFrame(loop);
  }

  // ---------- 操作 ----------
  $('evPre').innerHTML = '<span class="ev-lab">世界をえらぶ</span>' + PRE.map(p => '<button type="button" data-k="' + p.k + '">' + p.n + '</button>').join('');
  function envChanged(label) { cancelExp(); if (!st.w.crea.length) build(); else mark(label); syncUI(); }
  $('evPre').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const p = PRE.find(x => x.k === b.dataset.k); cancelExp(); const dead = !st.w.crea.length; Object.assign(env, p.e); env.ice = false; if (dead) { build(); Object.assign(env, p.e); } else mark(p.n.split(' ')[0]); msg(''); syncUI(); });
  $('f').addEventListener('input', e => { env.food = +e.target.value; envChanged('🌿'); });
  $('cl').addEventListener('input', e => { env.clump = +e.target.value; envChanged('🪸'); });
  $('co').addEventListener('input', e => { env.cold = +e.target.value / 100; envChanged('❄'); });
  $('pr').addEventListener('input', e => { env.pred = +e.target.value; envChanged('🦈'); });
  $('mu').addEventListener('input', e => { env.mutSize = +e.target.value; envChanged('🧬'); });
  $('mr').addEventListener('input', e => { env.mutRate = +e.target.value; envChanged('✨'); });
  let SHARE_ICE = false;
  $('iceBtn').addEventListener('click', () => { cancelExp(); env.ice = !env.ice; if (env.ice) SHARE_ICE = true; mark(env.ice ? '🧊' : '🌤'); syncUI(); });
  $('famBtn').addEventListener('click', () => {
    const cr = st.w.crea.slice().sort((a, b) => a.x - b.x); cr.forEach((c, i) => { c.fam = Math.floor(i / Math.max(1, cr.length) * K.FAM); });
    mark('🎨'); const b = $('famBtn'), o = '🎨 家系の色をつけ直す'; b.textContent = '✓ 8つの家系に分け直しました'; setTimeout(() => b.textContent = o, 1600);
  });
  $('pauseBtn').addEventListener('click', () => { st.paused = !st.paused; syncUI(); });
  $('resetBtn').addEventListener('click', () => { build(); msg(''); });
  $('evSpeed').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.speed = +b.dataset.s; if (st.paused) st.paused = false; syncUI(); } });
  $('evColor').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.color = b.dataset.c; if (TX) TX.clearRect(0, 0, trC.width, trC.height); syncUI(); } });
  cv.addEventListener('pointerdown', e => {
    const r = cv.getBoundingClientRect(), x = (e.clientX - r.left) / S, y = (e.clientY - r.top) / S; let best = null, bd = Math.pow(Math.max(16, 20 / S), 2);
    for (const c of st.w.crea) { const d = (c.x - x) * (c.x - x) + (c.y - y) * (c.y - y); if (d < bd) { bd = d; best = c; } }
    st.sel = best; dom(); if (st.paused) drawAll(true);
  });
  let rt; window.addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(() => { fitAll(); drawAll(true); }, 150); });

  // ---------- シェア ----------
  function shareText() {
    const s = st.w.stats(), p = curPre(), ex = st.exp;
    if (ex && ex.done && ex.result && ex.result.k !== 'ext') return '🧬 進化シミュレーターで実験：「' + ex.def.q + '」→ 結果は「' + (ex.def.ch.find(c => c.k === ex.result.k) || { t: '' }).t + '」でした。食べて、増えて、突然変異。環境を変えると、残る生き物が変わります。';
    if (!s.pop) return '🧬 進化シミュレーターで、環境をきびしくしすぎて絶滅させてしまった…。食べて、増えて、突然変異。自然選択をブラウザで。';
    if (env.ice || (SHARE_ICE && s.gen < 3)) return '進化シミュレーターで氷河期を起こしたら、生き残りをかけて生き物の形質が変わり始めた🧬 第' + Math.round(s.gen) + '世代で 速さ' + X2(s.spd) + '・大きさ' + X2(s.size) + '・視野' + X2(s.sense / K.SENSE0) + '。自然選択をブラウザで';
    return '🧬 進化シミュレーター、' + (p ? '「' + p.n.replace(/^\S+\s/, '') + '」' : '自分で決めた世界') + 'で第' + Math.round(s.gen) + '世代まで進めたら、速さ' + X2(s.spd) + '・大きさ' + X2(s.size) + '・視野' + X2(s.sense / K.SENSE0) + 'に勝手に進化した。自然選択をブラウザで';
  }
  function flashMsg(t) { const b = $('copyBtn'), o = '結果をコピー'; b.textContent = t; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- はじめる ----------
  fitAll(); build();
  if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) { st.paused = true; syncUI(); }
  drawAll(true);
  requestAnimationFrame(loop);

  // ---------- テスト用 ----------
  const pub = () => { const s = st.w.stats(), w = st.w; return { pop: s.pop, gen: +s.gen.toFixed(2), meanSpeed: +s.spd.toFixed(4), meanSize: +s.size.toFixed(4), meanSense: +s.sense.toFixed(2), meanSenseX: +(s.sense / K.SENSE0).toFixed(4), fams: s.fams, fam: s.fam, tick: w.tick, seed: st.seed,
    env: Object.assign({}, env), food: w.nFood, preds: w.preds.length, births: w.births, deaths: w.deaths, eaten: w.eaten, muts: w.muts, speed: st.speed, paused: st.paused, color: st.color, preset: (curPre() || {}).k || null, fx: FX.length, hist: w.hist.length, marks: st.marks.length,
    exp: st.exp ? { id: st.exp.def.id, pred: st.exp.pred, done: st.exp.done, result: st.exp.result ? st.exp.result.k : null, hit: st.exp.result ? !!st.exp.result.hit : null } : null, share: shareText() }; };
  window.__t = {
    K, defEnv, makeWorld,
    // set({food, clump, cold(0〜1), predator(true/false/数), mut(突然変異の大きさ%), mutRate(%), ice, speed, paused, color, preset, seed, reset})
    set(o) {
      o = o || {};
      if (o.preset) { const p = PRE.find(x => x.k === o.preset); if (p) { Object.assign(env, p.e); env.ice = false; } }
      if (o.food != null) env.food = clamp(+o.food, 1, 40);
      if (o.clump != null) env.clump = clamp(+o.clump, 0, 100);
      if (o.cold != null) env.cold = clamp(+o.cold, 0, 1);
      const pd = o.predator != null ? o.predator : o.pred; if (pd != null) env.pred = pd === true ? 6 : pd === false ? 0 : clamp(Math.round(+pd), 0, 12);
      if (o.mut != null) env.mutSize = clamp(+o.mut, 0, 40);
      if (o.mutRate != null) env.mutRate = clamp(+o.mutRate, 0, 100);
      if (o.speed != null) st.speed = clamp(Math.round(+o.speed), 1, 20);
      if (o.paused != null) st.paused = !!o.paused;
      if (o.color) st.color = o.color;
      if (o.seed != null || o.reset) { const keep = Object.assign({}, env); build(o.seed); Object.assign(env, keep); }
      if (o.ice != null) env.ice = !!o.ice;
      syncUI(); drawAll(true); return pub();
    },
    reset(seed) { const keep = Object.assign({}, env); build(seed); Object.assign(env, keep, { ice: false }); syncUI(); drawAll(true); return pub(); },
    // run(n, 'gen'|'sec'|'tick')：すぐに進める。'gen'＝平均の世代が n 進むまで（既定）、'sec'＝×1 で n 秒ぶん（60コマ/秒）、'tick'＝n コマ
    run(n, unit) {
      n = Math.max(0, +n || 0); const w = st.w;
      if (unit === 'tick') advance(Math.round(n));
      else if (unit === 'sec') advance(Math.round(n * 60));
      else { const g0 = w.stats().gen, lim = w.tick + Math.round(n * 1500) + 200; while (w.crea.length && w.stats().gen < g0 + n && w.tick < lim) advance(20); }
      FX.length = 0; drawAll(true); return pub();
    },
    // trial(env, コマ数, 回数, seed0)：画面と別の世界を動かして、最後の平均を返す
    trial(e, ticks, n, seed0) { const out = []; for (let i = 0; i < (n || 1); i++) { const w = makeWorld(((seed0 || 1) + i * 7919) >>> 0, e); const s = w.run(ticks || 14000); out.push({ pop: s.pop, gen: +s.gen.toFixed(1), meanSpeed: +s.spd.toFixed(3), meanSize: +s.size.toFixed(3), meanSense: +s.sense.toFixed(1), fams: s.fams, eaten: w.eaten, deaths: w.deaths }); } return out; },
    // compare(env, コマ数, 回数)：ふつうの世界（同じ種）との比（B÷A）を返す
    compare(e, ticks, n, seed0) { const out = []; for (let i = 0; i < (n || 1); i++) { const sd = ((seed0 || 1) + i * 7919) >>> 0, a = makeWorld(sd, {}).run(ticks || 14000), b = makeWorld(sd, e).run(ticks || 14000); out.push(a.pop && b.pop ? { spd: +(b.spd / a.spd).toFixed(3), size: +(b.size / a.size).toFixed(3), sense: +(b.sense / a.sense).toFixed(3) } : null); } return out; },
    exp(id, pred, seed) { const d = EXPS.find(x => x.id === id); if (!d) return null; startExp(d, pred || d.ch[0].k, seed); return pub(); },
    pick(i) { st.sel = st.w.crea[i || 0] || null; dom(); return st.sel && { fam: st.sel.fam, g: st.sel.g, spd: st.sel.spd, size: st.sel.size, sense: st.sel.sense }; },
    get s() { return pub(); },
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


def build():
    url = f"{BASE}/sims/{SLUG}/"
    ld_app = {"@context": "https://schema.org", "@type": "WebApplication", "name": NAME, "url": url,
              "description": "生き物たちが食べて増えて突然変異するうち、速さ・大きさ・感知力（視野）が勝手に進化していく自然選択シミュレーター。エサ・天敵・寒さを変えると、残る形質が変わるようすをグラフと実験カードでたしかめられます。",
              "applicationCategory": "EducationalApplication", "operatingSystem": "Any", "inLanguage": "ja", "isAccessibleForFree": True,
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"},
              "publisher": {"@type": "Organization", "name": "シミュラボ", "url": BASE + "/"}}
    ld_bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "ホーム", "item": BASE + "/"}, {"@type": "ListItem", "position": 2, "name": NAME, "item": url}]}
    ld_faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{a}</dd>" for q, a in FAQ)
    refs = "".join(f"<li>{r}</li>" for r in REFS)
    js = (JS.replace("__K__", json.dumps(K)).replace("__EXP_T__", str(EXP_T))
          .replace("__DM__", f"{DRIFT['mean']:.1f}").replace("__DX__", str(DRIFT["max"])))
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
    <p class="ev-note" style="font-weight:400">{esc(NOTE)}</p>
  </div>
{BODY}
  <article class="article">
{article()}
    <h2>よくある質問</h2>
    <dl class="faq">{faq}</dl>
    <h2>参考にした資料</h2>
    <ul class="seo-refs">{refs}</ul>
  </article>

{RIKA_BOX}
  <nav class="related" aria-label="related">
    <h2>関連するシミュレーター</h2>
    <div class="related-grid">{rel}</div>
  </nav>

  <section class="req-banner">
    <h2>💡 こんなシミュレーターも見てみたい？</h2>
    <p>あなたの「これシミュレーションしてみたい」を送ってください。面白い案から実際に作って、できたらお知らせします。</p>
    <a class="btn btn-primary" style="width:auto;display:inline-flex;padding:14px 30px;" href="../../request/">リクエストする →</a>
    <div style="margin-top:12px;"><a href="../../board/" style="font-size:13px;font-weight:800;">📋 みんなのリクエストと進み具合を見る →</a></div>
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
    html = build()
    io.open(out, "w", encoding="utf-8", newline="\n").write(html)
    print("wrote", out, f"({len(html.encode('utf-8')):,} bytes)")
    for m in MEAS:
        print(f"  {m['name']}: 個体数 {m['pop']:.0f}  速さ ×{m['spd']:.2f}  大きさ ×{m['size']:.2f}  視野 ×{m['sense']:.2f}  {m['memo']}")
