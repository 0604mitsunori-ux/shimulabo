# -*- coding: utf-8 -*-
"""たたかいゲーム（2026-12-18・リクエスト「戦いゲームをつくって」）
   sims/tatakai-game/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_tatakai_game.py
   自分で組み立てたロボットどうしが、土俵の上で押し合い・ぶつかり合う対戦ゲーム（血や暴力の表現なし）。
   ぶつかったときの動きは、運動量（重さ×速さ）の保存と はねかえり係数、まさつ（F＝μN）、重心とたおれる角度で計算する。
   パーツの強さ・土俵の大きさ・はねかえり係数・制限時間などは、このページで決めた設定（めやす）＝定数 K。
   出どころのある数字（重力加速度 9.8、土俵 4.55m）と式は REFS。数字は K から計算して、本文と JS の両方に入れる。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "tatakai-game"
NAME = "たたかいゲーム"
CAT = "あそぶ・実験"
TITLE = "たたかいゲーム｜ロボットを組み立てて土俵でおし合い。運動量・まさつ・重心がわかる対戦ゲーム｜シミュラボ"
DESC = ("自分で組み立てたロボットで、土俵の上でおし合い・ぶつかり合いをする無料の対戦ゲーム。"
        "重さ・モーター・足（まさつ）・重心の高さをえらび、コンピューターの相手（3段階）と対戦。土俵の外に出すか、たおしたら勝ち。"
        "勝ちぬき戦と、1つの画面で2人で対戦するモードつき。血や暴力の表現はありません。"
        "ぶつかったときの動きは、運動量（重さ×速さ）と まさつ で計算。重心が低いとたおれにくい理由も、図と出典つきでやさしく解説します。")
OG_T = "たたかいゲーム\nロボットで土俵おし合い"
OG_D = "ロボットを組み立てて、土俵の上でおし合い・ぶつかり合い。外に出すか、たおしたら勝ち。運動量・まさつ・重心が体でわかる。2人対戦もできます。"
H1 = "たたかいゲーム<br>ロボットで土俵おし合い"
LEAD = ("自分で組み立てたロボットで、土俵の上でおし合い・ぶつかり合いをする対戦ゲームです。あいてを土俵の外に出すか、たおしたら勝ち。"
        "重いロボットはおされにくいけれど、動き出しがおそい。速いロボットは当たりが強いけれど、軽いとはじかれます。")
REQ = "戦いゲームをつくって"
NOTE = (f"💌 リクエストから生まれました：「{REQ}」。"
        "だれもけがをしない「ロボットのおし合い」にしました。血や暴力の表現はありません。"
        "ぶつかったときの動きは、運動量（重さ×速さ）と まさつ の式で計算しています。"
        "パーツの強さや土俵の大きさなどは、このページで決めた設定（めやす）です（くわしくは下の解説と参考資料）。")

# ---------- 定数（すべて、このページで決めた設定＝めやす。G だけは出どころのある数字を丸めたもの） ----------
K = dict(
    G=9.8,            # 重力加速度（m/s²）。標準重力加速度 9.80665 を丸めた値
    R=0.5,            # 土俵の半分のはば（m）。土俵のはば＝100cm
    START=0.22,       # はじめの位置（まんなかから m）
    HALF=0.1,         # ロボットの足もとの半分のはば（m）。ロボットのはば＝20cm
    E=0.5,            # はねかえり係数
    EMIN=0.15,        # これよりゆっくりの接触は、はねかえらない（おし合い）としてあつかう（m/s）
    LIFT=0.1,         # これより大きくかたむくと、タイヤがういて進めない（ラジアン）
    HZ=240,           # 計算のこまかさ（1秒を何回に分けるか）
    TLIMIT=30,        # 制限時間（秒）
    JUDGE=0.02,       # 時間切れのとき、2台のまんなかがこれ以上ずれていたら判定勝ち（m）
    BUDGET=6,         # パーツポイントの上限
    JBIG=1.0,         # これより大きい当たりは、スローモーション（kg·m/s）
    WEIGHT=[dict(n="かるい", kg=2.0, c=1), dict(n="ふつう", kg=3.5, c=2), dict(n="おもい", kg=5.0, c=3)],
    MOTOR=[dict(n="パワーがた", f=18.0, v=0.6), dict(n="バランスがた", f=12.0, v=0.9), dict(n="スピードがた", f=8.0, v=1.3)],
    FOOT=[dict(n="つるつるローラー", mu=0.2, c=1), dict(n="ゴムタイヤ", mu=0.35, c=2), dict(n="ギザギザタイヤ", mu=0.5, c=3)],
    COG=[dict(n="たかい", h=0.12, c=1), dict(n="ふつう", h=0.08, c=2), dict(n="ひくい", h=0.05, c=3)],
    CPU=[dict(n="ぽてまる", lv="よわい", b=[0, 1, 0, 1], pol="cpu1", col="#16a34a"),
         dict(n="どっしりん", lv="ふつう", b=[2, 0, 0, 1], pol="cpu2", col="#9333ea"),
         dict(n="ふんばりおう", lv="つよい", b=[1, 0, 2, 0], pol="cpu3", col="#0891b2")],
)
SRC = dict(G_STD="9.80665", G_YEAR=1901, DOHYO_M="4.55", DOHYO_SHAKU=15)


# ---------- JS と同じ計算（本文の表に使う） ----------
def collide(m1, v1, m2, v2, e=None):
    e = K["E"] if e is None else e
    j = (1 + e) * (v1 - v2) * m1 * m2 / (m1 + m2)
    return v1 - j / m1, v2 + j / m2, j


def grip(mu, kg): return mu * kg * K["G"]
def tip_deg(h): return math.degrees(math.atan(K["HALF"] / h))
def cost(b): return K["WEIGHT"][b[0]]["c"] + K["FOOT"][b[2]]["c"] + K["COG"][b[3]]["c"]
def f1(x): return f"{x:.1f}"
def f2(x): return f"{x:.2f}"


def parts_table():
    rows = ""
    for w in K["WEIGHT"]:
        rows += f"<tr><td>ボディ（重さ）</td><td>{w['n']}</td><td>{w['kg']:g}kg</td><td>{w['c']}</td></tr>"
    for m in K["MOTOR"]:
        rows += f"<tr><td>モーター</td><td>{m['n']}</td><td>おす力 {m['f']:g}N・最高の速さ 秒速{m['v']:g}m</td><td>0</td></tr>"
    for f in K["FOOT"]:
        rows += f"<tr><td>足（まさつ）</td><td>{f['n']}</td><td>まさつ係数 {f['mu']:g}</td><td>{f['c']}</td></tr>"
    for c in K["COG"]:
        rows += f"<tr><td>重心の高さ</td><td>{c['n']}</td><td>地面から{c['h'] * 100:g}cm（{f1(tip_deg(c['h']))}度でたおれはじめる）</td><td>{c['c']}</td></tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>パーツ</th><th>種類</th><th>強さ（設定・めやす）</th><th>ポイント</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def grip_table():
    head = "".join(f"<th>{f['n']}<br>（μ＝{f['mu']:g}）</th>" for f in K["FOOT"])
    rows = "".join(f"<tr><td>{w['n']}（{w['kg']:g}kg）</td>" + "".join(f"<td>{f1(grip(f['mu'], w['kg']))}N</td>" for f in K["FOOT"]) + "</tr>" for w in K["WEIGHT"])
    return f'<div class="tbl-scroll"><table><thead><tr><th>重さ ＼ 足</th>{head}</tr></thead><tbody>{rows}</tbody></table></div>'


EX = [("同じ重さどうし", 3.5, 1.0, 3.5, 0.0), ("重いほうが、軽いほうに当たる", 5.0, 0.6, 2.0, 0.0), ("軽いほうが、重いほうに当たる", 2.0, 1.3, 5.0, 0.0)]


def collide_table():
    rows = ""
    for t, m1, v1, m2, v2 in EX:
        a, b, j = collide(m1, v1, m2, v2)
        back = "（はねかえる）" if a < 0 else ""
        rows += (f"<tr><td>{t}</td><td>{m1:g}kg・秒速{v1:g}m<br>運動量 {f2(m1 * v1)}</td><td>{m2:g}kg・止まっている</td>"
                 f"<td>秒速{f2(a)}m{back}</td><td>秒速{f2(b)}m</td><td>{f2(m1 * a)}＋{f2(m2 * b)}＝{f2(m1 * a + m2 * b)}</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>場面</th><th>ぶつかるほう（前）</th><th>ぶつかられるほう（前）</th>'
            '<th>ぶつかるほう（後）</th><th>ぶつかられるほう（後）</th><th>後の運動量の合計</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def fig_wrap(svg, cap):
    return (f'<figure style="margin:14px 0">{svg}<figcaption style="font-size:12.5px;color:var(--ink-2);text-align:center;margin-top:6px">{cap}</figcaption></figure>')


SVG_ST = 'style="width:100%;max-width:520px;height:auto;display:block;margin:0 auto;background:#f6f8fb;border-radius:12px"'


def fig_momentum():
    t, m1, v1, m2, v2 = EX[2]
    a, b, j = collide(m1, v1, m2, v2)
    def box(x, y, w, h, c, lab):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{c}"/>'
                f'<text x="{x + w / 2}" y="{y + h / 2 + 4}" font-size="12" text-anchor="middle" fill="#fff" font-weight="700">{lab}</text>')
    def arrow(x1, x2, y, c):
        d = 1 if x2 > x1 else -1
        return (f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{c}" stroke-width="4"/>'
                f'<polygon points="{x2 + 9 * d},{y} {x2},{y - 6} {x2},{y + 6}" fill="{c}"/>')
    s = (f'<svg viewBox="0 0 360 190" role="img" aria-label="運動量の図。軽いロボットが重いロボットに当たると、軽いほうがはねかえり、重いほうがゆっくり動き出す。運動量の合計は前と後で同じ" {SVG_ST}>'
         '<text x="14" y="22" font-size="12" font-weight="700" fill="#5b6470">ぶつかる前</text>'
         + box(40, 34, 44, 36, "#e5484d", f"{m1:g}kg") + arrow(90, 150, 52, "#e5484d")
         + f'<text x="96" y="44" font-size="11" fill="#14181d">秒速{v1:g}m</text>'
         + box(228, 22, 76, 48, "#2f6fed", f"{m2:g}kg") + '<text x="266" y="84" font-size="11" text-anchor="middle" fill="#14181d">止まっている</text>'
         + f'<text x="14" y="84" font-size="11" fill="#14181d">運動量 {f2(m1 * v1)}</text>'
         '<line x1="14" y1="96" x2="346" y2="96" stroke="#d5dbe5" stroke-width="1.5"/>'
         '<text x="14" y="116" font-size="12" font-weight="700" fill="#5b6470">ぶつかった後</text>'
         + box(126, 128, 44, 36, "#e5484d", f"{m1:g}kg") + arrow(120, 106, 146, "#e5484d")
         + f'<text x="14" y="150" font-size="11" fill="#14181d">秒速{f2(abs(a))}mで</text><text x="14" y="164" font-size="11" fill="#14181d">はねかえる</text>'
         + box(190, 116, 76, 48, "#2f6fed", f"{m2:g}kg") + arrow(272, 300, 140, "#2f6fed")
         + f'<text x="272" y="130" font-size="11" fill="#14181d">秒速{f2(b)}m</text>'
         + f'<text x="180" y="182" font-size="11" text-anchor="middle" fill="#14181d">運動量 {f2(m1 * a)}＋{f2(m2 * b)}＝{f2(m1 * a + m2 * b)}（前と同じ）</text>'
         '</svg>')
    return fig_wrap(s, f"図1：運動量は、ぶつかる前と後で合計が同じ（はねかえり係数{K['E']:g}の設定で計算）。単位は kg·m/s。")


def fig_friction():
    s = (f'<svg viewBox="0 0 360 170" role="img" aria-label="まさつの図。箱が地面をおす力が大きいほど、まさつ力も大きい。まさつ力＝まさつ係数×地面からおし返される力" {SVG_ST}>'
         '<line x1="20" y1="120" x2="340" y2="120" stroke="#5b6470" stroke-width="3"/>'
         '<rect x="140" y="60" width="80" height="60" rx="6" fill="#d97706"/>'
         '<text x="180" y="95" font-size="13" text-anchor="middle" fill="#fff" font-weight="700">重さ m</text>'
         '<line x1="180" y1="120" x2="180" y2="158" stroke="#14181d" stroke-width="3"/><polygon points="180,166 174,156 186,156" fill="#14181d"/>'
         '<text x="190" y="158" font-size="11" fill="#14181d">重力 m×g</text>'
         '<line x1="180" y1="60" x2="180" y2="26" stroke="#16a34a" stroke-width="3"/><polygon points="180,18 174,28 186,28" fill="#16a34a"/>'
         '<text x="190" y="28" font-size="11" fill="#16a34a">地面がおし返す力 N</text>'
         '<line x1="60" y1="90" x2="128" y2="90" stroke="#2f6fed" stroke-width="4"/><polygon points="138,90 128,84 128,96" fill="#2f6fed"/>'
         '<text x="40" y="78" font-size="11" fill="#2f6fed">おされる力</text>'
         '<line x1="300" y1="112" x2="232" y2="112" stroke="#e5484d" stroke-width="4"/><polygon points="222,112 232,106 232,118" fill="#e5484d"/>'
         '<text x="236" y="100" font-size="11" fill="#e5484d">まさつ力 F＝μ×N</text>'
         '</svg>')
    return fig_wrap(s, "図2：まさつ力は、地面がおし返す力（N）に比例します。平らな土俵では N＝m×g なので、重いほど、ふんばる力が大きくなります。")


def fig_cog():
    sc = 300.0
    b = K["HALF"] * sc
    out = ""
    xs = [56, 166, 276]
    gy = 150
    for x0, c in zip(xs, K["COG"]):
        hh = 2 * c["h"] * sc
        th = tip_deg(c["h"])
        px = x0 + b  # 右下の角（ささえの点）
        out += (f'<g transform="rotate({th:.2f} {px} {gy})"><rect x="{x0 - b}" y="{gy - hh}" width="{2 * b}" height="{hh}" rx="5" fill="#2f6fed" opacity=".85"/>'
                f'<circle cx="{x0}" cy="{gy - hh / 2}" r="6" fill="#fde047" stroke="#14181d" stroke-width="2"/></g>'
                f'<line x1="{px}" y1="{gy - 124}" x2="{px}" y2="{gy}" stroke="#e5484d" stroke-width="1.5" stroke-dasharray="4 3"/>'
                f'<circle cx="{px}" cy="{gy}" r="3.5" fill="#e5484d"/>'
                f'<text x="{x0}" y="{gy + 18}" font-size="11.5" text-anchor="middle" fill="#14181d" font-weight="700">{c["n"]}（{c["h"] * 100:g}cm）</text>'
                f'<text x="{x0}" y="{gy + 33}" font-size="11.5" text-anchor="middle" fill="#e5484d">{f1(th)}度</text>')
    s = (f'<svg viewBox="0 0 360 192" role="img" aria-label="重心の図。重心が高い箱は少しかたむいただけで重心がささえの点の真上に来る。重心が低い箱は大きくかたむかないとたおれない" {SVG_ST}>'
         f'<line x1="14" y1="{gy}" x2="346" y2="{gy}" stroke="#5b6470" stroke-width="3"/>{out}</svg>')
    return fig_wrap(s, "図3：黄色い丸が重心（たかい・ふつう・ひくいの3種類）。重心が「ささえの点（赤）」の真上まで来た角度が、たおれるかどうかの分かれ目です。重心が低いほど、大きくかたむいても元にもどれます。")


def cpu_rows():
    rows = ""
    for c in K["CPU"]:
        b = c["b"]
        rows += (f"<tr><td>{c['lv']}</td><td>{c['n']}</td><td>{K['WEIGHT'][b[0]]['n']}・{K['MOTOR'][b[1]]['n']}・{K['FOOT'][b[2]]['n']}・重心{K['COG'][b[3]]['n']}</td>"
                 f"<td>{cost(b)}</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>強さ</th><th>名前</th><th>パーツ</th><th>ポイント</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


TIP = [tip_deg(c["h"]) for c in K["COG"]]
GMAX = grip(K["FOOT"][2]["mu"], K["WEIGHT"][2]["kg"])
GMIN = grip(K["FOOT"][0]["mu"], K["WEIGHT"][0]["kg"])
EXC = [collide(m1, v1, m2, v2) for _, m1, v1, m2, v2 in EX]
SLIDE_MU = K["HALF"] / K["COG"][0]["h"]  # いちばん高いところをおされたとき、これより まさつ係数が大きいと、すべる前にたおれはじめる
assert SLIDE_MU > K["FOOT"][2]["mu"]  # 本文の「ゆっくりおされただけではたおれない」の前提

FAQ = [
    ("どうすれば勝ちですか？",
     f"あいてのロボットを土俵の外に出すか、たおしたら勝ちです。{K['TLIMIT']}秒たっても決まらないときは、あいての陣地までおしこんでいたほうの判定勝ちになります。"
     "差がほとんどないときは、引き分けです。"),
    ("重いロボットと軽いロボット、どちらが強いですか？",
     "場面によります。重いロボットは、ぶつかられても動きにくく、ふんばる力（まさつ力）も大きくなります。そのかわり、同じモーターだと動き出しがおそくなります。"
     "軽いロボットはすぐに速くなれますが、重いあいてにぶつかると、自分のほうがはじかれます。"),
    ("運動量って、なんですか？",
     "「重さ（質量）×速さ」で表す、動いているもののいきおいです。2つのものがぶつかるとき、ぶつかる前と後で、運動量の合計は変わりません（運動量保存の法則）。"
     "このゲームのぶつかりは、この法則と、はねかえり係数で計算しています。"),
    ("まさつ（摩擦）は、ゲームのどこで使われていますか？",
     f"タイヤが地面をけって進むときと、おされてふんばるときです。まさつ力は「まさつ係数×地面がおし返す力」より大きくなれません。"
     f"このページでは、いちばん軽くてつるつるの組み合わせで{f1(GMIN)}N、いちばん重くてギザギザの組み合わせで{f1(GMAX)}Nです（設定から計算）。"
     "モーターが強くても、まさつが小さいとタイヤがからまわりします。"),
    ("重心が低いと、なぜたおれにくいのですか？",
     "かたむいたとき、重心が「ささえの点」の真上をこえるまでは、重さが元にもどす向きにはたらくからです。"
     f"このページのロボット（はば{K['HALF'] * 200:g}cm）では、重心が{K['COG'][0]['h'] * 100:g}cmだと{f1(TIP[0])}度、{K['COG'][2]['h'] * 100:g}cmだと{f1(TIP[2])}度までかたむいても、元にもどれます。"),
    ("パーツの数字は、本物のロボットの数字ですか？",
     "いいえ。重さ・モーターの力・まさつ係数・重心の高さ・土俵の大きさ・はねかえり係数は、ゲーム用にこのページで決めた設定（めやす）です。"
     "式（運動量保存・まさつ力・たおれる条件）と、重力加速度は、教科書や資料にあるものを使っています。"),
    ("2人で対戦できますか？",
     "できます。「2人で対戦」をえらぶと、1つの画面で対戦できます。スマホやタブレットは画面の左右のボタン、パソコンは A・D キーと ←・→ キーで動かします。"
     "通信でほかの人とつながるゲームではありません。"),
    ("けがをしたり、こわい表現はありますか？",
     "ありません。たたかうのはロボットで、土俵の外に出るか、ころんとたおれるだけです。血や暴力の表現は入れていません。"),
]
REL = [("curling-game", "🥌", "カーリングゲーム シミュレーター"), ("masatsu-zero", "🧊", "もしも摩擦がなかったら？シミュレーター"),
       ("houbutsu-undou", "🏀", "放物運動のシミュレーター"), ("minna-de-game", "🎮", "みんなでゲーム"),
       ("reaction-test", "⚡", "反応速度テスト"), ("click-cps", "🖱️", "クリック連打速度テスト（CPS）")]

QUIZ = [
    ("問1　運動量は、何と何をかけたもの？", "<b>重さ（質量）×速さ</b>。重いほど、速いほど、大きくなります。"),
    (f"問2　{EX[2][1]:g}kgのロボットが秒速{EX[2][2]:g}mで、止まっている{EX[2][3]:g}kgのロボットにぶつかりました。ぶつかる前の運動量の合計は？",
     f"<b>{f2(EX[2][1] * EX[2][2])} kg·m/s</b>（{EX[2][1]:g}×{EX[2][2]:g}＋{EX[2][3]:g}×0）。ぶつかった後の合計も、同じ{f2(EX[2][1] * EX[2][2])}です。"),
    ("問3　同じ足（まさつ係数が同じ）なら、重いロボットと軽いロボット、ふんばる力が大きいのは？",
     "<b>重いロボット</b>。まさつ力は「まさつ係数×地面がおし返す力」で、重いほど地面がおし返す力が大きいからです。"),
    ("問4　重心が高いロボットと低いロボット、たおれにくいのは？",
     f"<b>重心が低いロボット</b>。このページでは、たおれはじめる角度が、高い（{K['COG'][0]['h'] * 100:g}cm）と{f1(TIP[0])}度、低い（{K['COG'][2]['h'] * 100:g}cm）と{f1(TIP[2])}度です。"),
    ("問5　モーターが強いのに、ロボットが前に進まない。考えられる理由は？",
     "<b>まさつが小さくて、タイヤがからまわりしている</b>。足をかえるか、ボディを重くすると、地面をけれる力が大きくなります。"),
]

ARTICLE = f"""
<h2>このページのしくみ・あそび方</h2>
<p><b>ロボットを組み立てて、あいてを土俵の外に出すか、たおしたら勝ちです。</b>たたかうのはロボットだけ。血や暴力の表現はありません。</p>
<ol>
<li><b>ロボットを組み立てる</b>：ボディ（重さ）・モーター・足（まさつ）・重心の高さを、1つずつえらびます。強いパーツほどポイントを使い、合計{K['BUDGET']}ポイントまでです。</li>
<li><b>あそび方をえらぶ</b>：コンピューターと1回ずつ対戦する「れんしゅう」、3台に続けて勝つ「勝ちぬき戦」、1つの画面で「2人で対戦」の3つです。</li>
<li><b>「スタート」をおす</b>：「すすむ」をおしている間、あいてに向かって進みます。「さがる」で後ろに下がります。何もおさないと、ブレーキをかけてふんばります。</li>
<li><b>結果を見る</b>：勝ち負けのあとに、おす力・ふんばる力・いちばん強い当たりの数字が出ます。パーツをかえて、もう一度ためしてみましょう。</li>
</ol>
<p>パソコンでは、キーボードでも動かせます。1人のときは ←・→ キー（または A・D キー）。2人のときは、左の人が A・D キー、右の人が ←・→ キーです。</p>

<h2>パーツと強さ（このページの設定・めやす）</h2>
<p>パーツの数字は、ゲーム用にこのページで決めたものです。本物のロボットや、研究にもとづく数字ではありません。</p>
{parts_table()}
<p>モーターは、力が強いものほど最高の速さがおそく、速いものほど力が弱くなるようにしました（ポイントは使いません）。コンピューターの3台は、次の組み合わせです。</p>
{cpu_rows()}

<h2>ぶつかると何がおきる？ 運動量のはなし</h2>
<p><b>ぶつかる前と後で、「重さ×速さ」の合計は変わりません。</b>この「重さ（質量）×速さ」を運動量といい、合計が変わらないことを「運動量保存の法則」といいます。式で書くと、次のとおりです。</p>
<p style="text-align:center;font-weight:700">運動量 p ＝ m × v　／　m₁v₁ ＋ m₂v₂ ＝ m₁v₁′ ＋ m₂v₂′</p>
{fig_momentum()}
<p>このゲームの設定で計算した、3つの場面です（運動量の単位は kg·m/s）。</p>
{collide_table()}
<ul>
<li><b>重いほうが当たると</b>：あいてをはじきとばし、自分もそのまま前に進みます。</li>
<li><b>軽いほうが当たると</b>：あいては少ししか動かず、自分のほうがはねかえります。速さがあっても、軽いとはじかれるのはこのためです。</li>
<li><b>はねかえり係数</b>：ぶつかった後にはなれる速さが、ぶつかる前に近づく速さの何倍かを表す数です。0から1の間の数で、1だとよくはずみ、0だとくっついたままになります。このページでは{K['E']:g}に決めました（設定）。</li>
</ul>

<h2>ふんばる力＝まさつのはなし</h2>
<p><b>まさつ力は、「まさつ係数（μ）×地面がおし返す力（N）」より大きくなれません。</b>平らな土俵では、地面がおし返す力は「重さ×重力加速度（約{K['G']:g}m/s²）」です。だから、重いほど、また足がすべりにくいほど、ふんばる力が大きくなります。</p>
{fig_friction()}
<p>このページのパーツで計算した、ふんばる力の上限です（まさつ係数×重さ×{K['G']:g}）。</p>
{grip_table()}
<p>タイヤが地面をけって進む力も、この数字より大きくはなれません。たとえば、パワーがたのモーター（{K['MOTOR'][0]['f']:g}N）を、かるいボディとつるつるローラー（{f1(GMIN)}N）にのせると、力のほとんどがからまわりになります。画面では、からまわりしているタイヤから砂けむりが出ます。</p>
<p>なお、まさつ力は、ふれている面の広さには関係しない、という法則も知られています（アモントン＝クーロンの法則）。</p>

<h2>重心が低いと、なぜたおれにくい？</h2>
<p><b>かたむいても、重心が「ささえの点」の真上をこえるまでは、元にもどれるからです。</b>重心は、ものの重さがそこに集まっていると考えてよい点です。ロボットが後ろにかたむくと、後ろの足の角が「ささえの点」になります。重心がその真上より内がわにある間は、重さがロボットを元にもどします。真上をこえると、こんどは重さがたおす向きにはたらきます。</p>
{fig_cog()}
<p>はば{K['HALF'] * 200:g}cmのロボットで、この分かれ目の角度を計算すると、重心が高い（{K['COG'][0]['h'] * 100:g}cm）と{f1(TIP[0])}度、ふつう（{K['COG'][1]['h'] * 100:g}cm）は{f1(TIP[1])}度、低い（{K['COG'][2]['h'] * 100:g}cm）と{f1(TIP[2])}度です。足もとのはばが広いほど、重心が低いほど、たおれにくくなります。</p>
<p>ゲームの画面では、ロボットがかたむくと、重心からまっすぐ下に線が出ます。線がささえの点の内がわにあれば緑、外に出ると赤になり、たおれます。</p>

<h2>おされたとき、「すべる」か「たおれる」か</h2>
<p><b>高いところをおされるほど、たおれやすくなります。</b>おす力がロボットを回そうとするはたらきは、「力×ささえの点からの高さ」で決まるからです。このページでは、ロボットは自分の重心の高さであいてをおす、と決めました（設定）。重心が高いロボットは、自分もたおれやすいかわりに、あいての高いところをおせます。</p>
<p>ゆっくりおされたときに、すべるか、たおれるかは、まさつ係数と「足もとの半分のはば÷おされる高さ」のどちらが大きいかで決まります（このページのモデルでの計算）。いちばん高い{K['COG'][0]['h'] * 100:g}cmのところをおされたとき、この数は{f2(SLIDE_MU)}です。このページの足は、まさつ係数がどれも{K['FOOT'][2]['mu']:g}以下なので、ゆっくりおされただけではたおれず、すべります。たおれるのは、いきおいよくぶつかられて、分かれ目の角度までかたむいたときです。</p>

<h2>ほんものの土俵とくらべると</h2>
<p>大相撲の土俵は、直径{SRC['DOHYO_M']}m（{SRC['DOHYO_SHAKU']}尺）の円です。土俵の外に出るか、足のうら以外が土につくと負け、というのが基本の決まりです。このゲームの「外に出たら負け・たおれたら負け」は、これにならいました。ゲームの土俵は、ロボットに合わせて、はば{K['R'] * 200:g}cmの小さなものにしています（設定）。</p>

<h2>勝つためのヒント</h2>
<ul>
<li><b>おし合いで勝ちたい</b>：「おす力」は、モーターの力と、ふんばる力（まさつ）の小さいほうで決まります。組み立ての画面に出る数字を見くらべましょう。</li>
<li><b>当たりで勝ちたい</b>：いったん「さがる」で間をあけてから「すすむ」と、速さがついて運動量が大きくなります。ただし、下がりすぎると自分が土俵から落ちます。</li>
<li><b>たおしたい</b>：重心が高いあいては、強く当たるとたおれることがあります。自分の重心が高いほど、あいての高いところをおせます。</li>
<li><b>たおされたくない</b>：重心を低くします。ポイントをたくさん使うので、ほかのパーツとのバランスを考えましょう。</li>
</ul>

<h2>たしかめクイズ</h2>
<div class="tg-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このページで単純にしていること（めやす）</h2>
<ul>
<li>ロボットは、土俵の上を左右にだけ動きます（横から見た図）。よけたり、回りこんだりはできません。</li>
<li>パーツの数字・ポイント・土俵の大きさ・はねかえり係数（{K['E']:g}）・制限時間（{K['TLIMIT']}秒）は、ゲーム用に決めた設定です。</li>
<li>まさつ係数は、止まっているときも、すべっているときも、同じ数字にしています。じっさいは、止まっているときのほうが大きいことが多いと言われています。</li>
<li>モーターの力は、速くなるほど弱くなり、最高の速さで0になる、という単純な形にしています。</li>
<li>ロボットは四角い箱として、かたむきを計算しています。自分の重心の高さであいてをおす（あいての頭より上はおせない）と決めています。</li>
<li>秒速{K['EMIN']:g}mよりゆっくりふれたときは、はねかえらない「おし合い」としてあつかいます。{K['LIFT']:g}ラジアン（約{f1(math.degrees(K['LIFT']))}度）より大きくかたむいている間は、タイヤがういて進めません。</li>
<li>空気のていこうや、タイヤのへこみ、ロボットのこわれは考えていません。</li>
</ul>

<h2>まとめ：重さ・速さ・まさつ・重心で、勝ち負けが変わる</h2>
<p>ぶつかる強さは、重さ×速さ（運動量）で決まります。ふんばる力は、まさつ係数×重さで決まります。たおれにくさは、重心の高さと足もとのはばで決まります。どれか1つだけを強くしても勝てないのが、このゲームのおもしろいところです。ポイントの中で、自分だけの組み合わせを見つけてみてください。</p>
"""


def a(url, label=None): return f'<a href="{url}" target="_blank" rel="noopener">{label or url}</a>'


REFS = [
    "Wikipedia（日本語版）「運動量保存の法則」 " + a("https://ja.wikipedia.org/wiki/%E9%81%8B%E5%8B%95%E9%87%8F%E4%BF%9D%E5%AD%98%E3%81%AE%E6%B3%95%E5%89%87") +
    " （運動量は質量×速度。2つの物体がぶつかる前と後で、運動量の合計は同じ：m₁v₁＋m₂v₂＝m₁v₁′＋m₂v₂′）",
    "Wikipedia（日本語版）「反発係数」 " + a("https://ja.wikipedia.org/wiki/%E5%8F%8D%E7%99%BA%E4%BF%82%E6%95%B0") +
    " （はねかえり係数 e は、ぶつかった後にはなれる速さ÷ぶつかる前に近づく速さ。0以上1以下。e＝1が弾性衝突、e＝0が完全非弾性衝突）",
    "Wikipedia（日本語版）「摩擦」 " + a("https://ja.wikipedia.org/wiki/%E6%91%A9%E6%93%A6") +
    " （アモントン＝クーロンの法則：まさつ力は垂直にかかる力に比例し、見かけの接触面積にはよらない。静止まさつは F≦μN。多くの場合、静止まさつ係数は動まさつ係数より大きい）",
    "Wikipedia（日本語版）「標準重力」 " + a("https://ja.wikipedia.org/wiki/%E6%A8%99%E6%BA%96%E9%87%8D%E5%8A%9B") +
    f" （標準重力加速度は{SRC['G_STD']} m/s²。{SRC['G_YEAR']}年の第3回国際度量衡総会で定められた。このページでは{K['G']:g}に丸めて使用）",
    "Urone PP, Hinrichs R (2022) College Physics 2e, 9.3 Stability. OpenStax " + a("https://openstax.org/books/college-physics-2e/pages/9-3-stability") +
    " （重心がささえの面の真上にある間は安定。真上からはずれるところが分かれ目。足を広げてささえの面を広くする、重心を低くすると、安定がます）",
    "Wikipedia（日本語版）「土俵」 " + a("https://ja.wikipedia.org/wiki/%E5%9C%9F%E4%BF%B5") +
    f" （本場所の土俵は直径{SRC['DOHYO_M']}m＝{SRC['DOHYO_SHAKU']}尺。土俵の中で足のうら以外が砂につくと負け、などの決まり）",
    f"ロボットのパーツの数字（重さ{K['WEIGHT'][0]['kg']:g}／{K['WEIGHT'][1]['kg']:g}／{K['WEIGHT'][2]['kg']:g}kg、"
    f"モーターの力{K['MOTOR'][0]['f']:g}／{K['MOTOR'][1]['f']:g}／{K['MOTOR'][2]['f']:g}Nと最高の速さ 秒速{K['MOTOR'][0]['v']:g}／{K['MOTOR'][1]['v']:g}／{K['MOTOR'][2]['v']:g}m、"
    f"まさつ係数{K['FOOT'][0]['mu']:g}／{K['FOOT'][1]['mu']:g}／{K['FOOT'][2]['mu']:g}、"
    f"重心の高さ{K['COG'][0]['h'] * 100:g}／{K['COG'][1]['h'] * 100:g}／{K['COG'][2]['h'] * 100:g}cm、ロボットのはば{K['HALF'] * 200:g}cm）、"
    f"パーツポイント（上限{K['BUDGET']}）、土俵のはば（{K['R'] * 200:g}cm）、はねかえり係数（{K['E']:g}）、制限時間（{K['TLIMIT']}秒）、"
    "コンピューターの3台の組み合わせと動き方は、このページでゲーム用に決めた設定（めやす）です。"
    "たおれはじめる角度と、ふんばる力の表は、上の式と設定から、このページで計算したものです。",
]

STAGE = r"""
<style>
.panel h2.tg-h{margin:24px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.tg-h:first-child{margin-top:0}
.tg-chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0;align-items:center}
.tg-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink);min-height:42px}
.tg-chips button.on{background:#e8f0ff;border-color:#2f6fed;color:#1d4fc4}
.tg-chips button:disabled{opacity:.45;cursor:default}
.tg-chips button small{font-weight:700;color:var(--ink-2);font-size:11px;margin-left:4px}
.tg-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);flex:0 0 100%}
.tg-part{border:1.5px solid var(--line);border-radius:14px;padding:8px 12px;margin:8px 0;background:#fff}
.tg-part .tg-chips{margin:4px 0}
.tg-pt{display:flex;flex-wrap:wrap;align-items:center;gap:8px;font-weight:800;font-size:14px;margin:10px 0}
.tg-pt i{display:inline-block;width:18px;height:18px;border-radius:50%;border:2px solid #d97706;margin-right:3px;vertical-align:-3px}
.tg-pt i.f{background:#f59e0b}
.tg-stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:10px 0}
.tg-stats div{border-radius:12px;background:#f3f6fb;padding:8px 10px;min-width:0}
.tg-stats b{display:block;font-size:17px;font-variant-numeric:tabular-nums}
.tg-stats span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700;line-height:1.5}
#tgWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #1f2937;background:#0f1424;max-width:820px;margin:0 auto}
#tgMain{display:block;width:100%;aspect-ratio:16/10;touch-action:pan-y;-webkit-user-select:none;user-select:none}
.tg-pads{display:grid;grid-template-columns:1fr 1fr;gap:10px;padding:8px;background:#0f1424}
.tg-pad{display:grid;grid-template-columns:1fr 1fr;gap:6px;min-width:0}
.tg-pad button{border:2px solid transparent;border-radius:14px;background:#2b3340;color:#fff;font:inherit;font-weight:800;font-size:15px;min-height:60px;padding:6px 4px;cursor:pointer;touch-action:none;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent;min-width:0;line-height:1.3}
.tg-pad button small{display:block;font-size:10.5px;font-weight:700;opacity:.8}
.tg-pad.p0 button{border-color:#e5484d}.tg-pad.p1 button{border-color:#2f6fed}
.tg-pad button.dn{background:#fff;color:#14181d;transform:translateY(2px)}
.tg-pad button:disabled{opacity:.35;cursor:default}
.tg-pads.solo{grid-template-columns:1fr}.tg-pads.solo .p1{display:none}
.tg-bar{display:flex;flex-wrap:wrap;gap:6px;padding:0 8px 8px;background:#0f1424;align-items:center}
.tg-bar button{border:0;border-radius:999px;background:#2b3340;color:#fff;font:inherit;font-weight:800;font-size:13px;padding:9px 13px;cursor:pointer;min-height:42px}
.tg-bar button.go{background:#2f6fed;font-size:15px;padding:9px 18px;flex:1 1 auto}
.tg-bar button:disabled{opacity:.5;cursor:default}
.tg-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.tg-note{font-size:13.5px;color:var(--ink);background:#eef3fb;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7;overflow-wrap:anywhere}
.tg-rec{font-size:13.5px;font-weight:800;margin:10px 0 0}
.tg-ctrl{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 4px}
.tg-ctrl .btn{width:auto;padding:10px 16px;min-height:44px}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:440px}
.tg-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.tg-quiz summary{cursor:pointer;font-weight:700}
.tg-quiz p{margin:8px 0 2px}
@media (max-width:640px){#tgMain{aspect-ratio:5/4}.tg-stats{grid-template-columns:repeat(2,minmax(0,1fr))}.tg-pad button{font-size:13px}.tg-pads:not(.solo){gap:8px}.tg-pads:not(.solo) .tg-pad button{font-size:12px;padding:6px 1px;white-space:nowrap}.tg-bar button{font-size:12.5px;padding:9px 11px}.tg-chips button{padding:8px 11px;font-size:12.5px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="tg-h">① あそび方をえらぶ</h2>
    <div class="tg-chips" id="tgModes" role="group" aria-label="あそび方">
      <button type="button" data-m="cpu">🤖 れんしゅう（1回ずつ）</button>
      <button type="button" data-m="tour">🏆 勝ちぬき戦（3台に続けて勝つ）</button>
      <button type="button" data-m="2p">👫 2人で対戦</button>
    </div>
    <div class="tg-chips" id="tgLv" role="group" aria-label="あいての強さ"><span class="tg-lab">あいての強さ</span></div>

    <h2 class="tg-h">② ロボットを組み立てる（合計__BUDGET__ポイントまで）</h2>
    <div class="tg-chips" id="tgWho" role="group" aria-label="だれのロボットを組み立てるか">
      <button type="button" data-p="0">🔴 1人目のロボット</button>
      <button type="button" data-p="1">🔵 2人目のロボット</button>
    </div>
    <div id="tgParts"></div>
    <div class="tg-pt" id="tgPt" aria-live="polite"></div>
    <div class="tg-stats" id="tgStats"></div>
    <p class="tg-hint" id="tgTip"></p>

    <h2 class="tg-h">③ たいせん（外に出すか、たおしたら勝ち）</h2>
    <div id="tgWrap">
      <canvas id="tgMain" role="img" aria-label="土俵を横から見た画面。左に赤いロボット、右にあいてのロボットがいて、おし合い・ぶつかり合いをします"></canvas>
      <div class="tg-pads solo" id="tgPads">
        <div class="tg-pad p0">
          <button type="button" data-p="0" data-k="b">◀ さがる<small id="tgK0b"></small></button>
          <button type="button" data-p="0" data-k="f">すすむ ▶<small id="tgK0f"></small></button>
        </div>
        <div class="tg-pad p1">
          <button type="button" data-p="1" data-k="f">◀ すすむ<small>← キー</small></button>
          <button type="button" data-p="1" data-k="b">さがる ▶<small>→ キー</small></button>
        </div>
      </div>
      <div class="tg-bar">
        <button type="button" class="go" id="tgGo">▶ スタート</button>
        <button type="button" id="tgStop" disabled>■ やめる</button>
        <button type="button" id="tgSnd" aria-pressed="false">🔇 音：オフ</button>
      </div>
    </div>
    <p class="tg-hint">👆 「すすむ」を<b>おしている間</b>、あいてに向かって進みます。「さがる」で間をあけてから進むと、速さがつきます。<b>何もおさないと、ブレーキでふんばります</b>。黄色い丸は重心です。</p>
    <p class="tg-note" id="tgStat" aria-live="polite">パーツをえらんで、「スタート」をおしてください。</p>
    <p class="tg-rec" id="tgRec"></p>
    <div class="tg-ctrl"><button class="btn btn-ghost" id="tgReset" type="button">↺ 記録を0にもどす</button></div>
    <p class="tg-hint">※ パーツの強さ・ポイント・土俵の大きさは、このページで決めた<b>設定（めやす）</b>です。式と出典は、下の解説と参考資料にあります。</p>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
(() => {
  'use strict';
  const K = __CONST__;
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const TAU = Math.PI * 2, G = K.G, DT = 1 / K.HZ;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  let RM = !!(MQ && MQ.matches); if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { RM = e.matches; });
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  const COLA = '#e5484d', COLB = '#2f6fed';

  /*CORE*/
  // ---------- パーツ → ロボットの数字（設定・めやす） ----------
  function norm(b) {
    if (Array.isArray(b)) b = { w: b[0], m: b[1], f: b[2], c: b[3] };
    b = b || {}; const q = v => v == null ? 1 : clamp(Math.round(+v) || 0, 0, 2);
    return { w: q(b.w), m: q(b.m), f: q(b.f), c: q(b.c) };
  }
  const costOf = b => { b = norm(b); return K.WEIGHT[b.w].c + K.FOOT[b.f].c + K.COG[b.c].c; };
  function spec(b) {
    b = norm(b);
    const m = K.WEIGHT[b.w].kg, M = K.MOTOR[b.m], mu = K.FOOT[b.f].mu, h = K.COG[b.c].h, hb = K.HALF, grip = mu * m * G;
    return { b, m, mu, h, hb, fm: M.f, vmax: M.v, grip, push: Math.min(M.f, grip), I: 4 / 3 * m * (hb * hb + h * h), tc: Math.atan(hb / h), cost: costOf(b) };
  }
  // ---------- ぶつかり：運動量保存 ＋ はねかえり係数 ----------
  function collide(m1, v1, m2, v2, e) {
    if (e == null) e = K.E;
    const rel = v1 - v2, p0 = m1 * v1 + m2 * v2;
    if (!(rel > 0)) return { v1, v2, J: 0, p0, p1: p0 };
    const J = (1 + e) * rel * m1 * m2 / (m1 + m2), a = v1 - J / m1, b = v2 + J / m2;
    return { v1: a, v2: b, J, p0, p1: m1 * a + m2 * b };
  }
  function newBot(side, sp) { return { side, dir: side ? -1 : 1, sp, x: side ? K.START : -K.START, v: 0, th: 0, om: 0, u: 0, slip: 0, y: 0, vy: 0, rot: 0, spin: 0, hitT: 0 }; }
  function newMatch(spA, spB) { return { a: newBot(0, spA), b: newBot(1, spB), t: 0, over: null, maxJ: 0, hits: 0, ev: [], mem: [{}, {}] }; }
  // 進む・ふんばる：タイヤの力は、モーターの力と まさつ力（μ×m×g）の小さいほう
  function drive(o, dt) {
    const s = o.sp; let u = o.u; if (o.th > K.LIFT) u = 0;
    o.slip = 0;
    if (u) {
      const sd = u * o.dir, vr = o.v * sd; let F = clamp(s.fm * (1 - vr / s.vmax), 0, s.fm);
      if (F >= s.grip) { F = s.grip; o.slip = 1; }
      if (vr < -0.03) o.slip = 1;
      o.v += sd * F / s.m * dt;
    } else {
      const dv = s.mu * G * dt; if (Math.abs(o.v) > 0.05) o.slip = 1;
      o.v = Math.abs(o.v) <= dv ? 0 : o.v - Math.sign(o.v) * dv;
    }
    o.x += o.v * dt;
  }
  // かたむき：後ろの足の角を「ささえの点」にして回る。重さは、重心がささえの点の内がわにある間、元にもどす向きにはたらく
  function tilt(o, dt) {
    const s = o.sp; if (o.th <= 0 && o.om <= 0) { o.th = 0; o.om = 0; return; }
    o.om += -s.m * G * (s.hb * Math.cos(o.th) - s.h * Math.sin(o.th)) / s.I * dt;
    o.th += o.om * dt;
    if (o.th <= 0) { o.th = 0; o.om = 0; }
  }
  function step(M, dt) {
    if (M.over) return;
    const a = M.a, b = M.b; drive(a, dt); drive(b, dt);
    const gap = (b.x - b.sp.hb) - (a.x + a.sp.hb);
    M.touch = gap <= 0.004;
    if (gap <= 0) {
      const ma = a.sp.m, mb = b.sp.m, tot = ma + mb;
      a.x += gap * mb / tot; b.x -= gap * ma / tot;
      const rel = a.v - b.v;
      if (rel > 0) {
        const hard = rel > K.EMIN, c = collide(ma, a.v, mb, b.v, hard ? K.E : 0);
        a.v = c.v1; b.v = c.v2;
        const hB = Math.min(a.sp.h, 2 * b.sp.h), hA = Math.min(b.sp.h, 2 * a.sp.h);   // おされる高さ
        b.om += c.J * hB / b.sp.I; a.om += c.J * hA / a.sp.I;
        if (hard) { M.hits++; if (c.J > M.maxJ) M.maxJ = c.J; M.ev.push({ k: 'hit', J: c.J, x: a.x + a.sp.hb, y: (hA + hB) / 2 }); }
      }
    }
    tilt(a, dt); tilt(b, dt);
    M.t += dt;
    const fa = a.th >= a.sp.tc, fb = b.th >= b.sp.tc, oa = Math.abs(a.x) > K.R, ob = Math.abs(b.x) > K.R;
    const la = fa || oa, lb = fb || ob;
    if (la || lb) M.over = { w: la && lb ? 'draw' : la ? 'b' : 'a', how: (la ? oa : ob) ? 'out' : 'fall', t: M.t };
    else if (M.t >= K.TLIMIT) { const mid = (a.x + b.x) / 2; M.over = { w: mid > K.JUDGE ? 'a' : mid < -K.JUDGE ? 'b' : 'draw', how: 'time', t: M.t }; }
  }
  // ---------- 動かし方（コンピューター・テスト用）。返す数字：1＝すすむ／-1＝さがる／0＝ふんばる ----------
  const POL = {
    push: () => 1,
    brake: () => 0,
    cpu1: (me, op, M, mem, rnd) => { if (mem.t1 == null || M.t >= mem.t1) { mem.on = !mem.on; mem.t1 = M.t + (mem.on ? 0.7 + rnd() * 0.8 : 0.35 + rnd() * 0.5); } return mem.on ? 1 : 0; },
    cpu2: (me) => me.th > 0.04 ? 0 : 1,
    cpu3: (me, op, M, mem, rnd) => {
      const edge = K.R + me.x * me.dir, gap = Math.abs(op.x - me.x) - me.sp.hb - op.sp.hb, vf = me.v * me.dir;
      if (mem.mode === 'back') {
        if (edge < 0.1 || gap > 0.26 || M.t > mem.until) { mem.mode = 'go'; mem.bad = 0; }
        else return -1;
      }
      if (me.th > 0.04) return 0;
      if (gap < 0.012) { mem.bad = (mem.bad || 0) + (vf < 0.03 ? 1 : -1) / K.HZ; if (mem.bad < 0) mem.bad = 0; } else mem.bad = 0;
      if (mem.bad > 0.45 + 0.2 * rnd() && edge > 0.2) { mem.mode = 'back'; mem.until = M.t + 0.55; return -1; }
      return 1;
    },
  };
  function seeded(s) { let x = (s >>> 0) || 1; return () => { x ^= x << 13; x >>>= 0; x ^= x >>> 17; x ^= x << 5; x >>>= 0; return x / 4294967296; }; }
  // 2台を自動で対戦させる（テスト用）。opt.polA / opt.polB：動かし方の名前（省略すると、どちらも「ずっとすすむ」）
  function sim(A, B, opt) {
    opt = opt || {}; const M = newMatch(spec(A), spec(B)), pa = POL[opt.polA] || POL.push, pb = POL[opt.polB] || POL.push, rnd = seeded(opt.seed || 12345);
    while (!M.over) { M.a.u = pa(M.a, M.b, M, M.mem[0], rnd); M.b.u = pb(M.b, M.a, M, M.mem[1], rnd); step(M, DT); M.ev.length = 0; }
    return { winner: M.over.w === 'a' ? 'A' : M.over.w === 'b' ? 'B' : 'draw', how: M.over.how, t: +M.over.t.toFixed(2), maxJ: +M.maxJ.toFixed(3), hits: M.hits, xA: +M.a.x.toFixed(3), xB: +M.b.x.toFixed(3) };
  }
  /*END*/
  if (typeof document === 'undefined') return;

  const cv = $('tgMain'), g = cv.getContext('2d');
  let W = 320, H = 240, S = 240, GX = 160, GY = 180;
  const X = x => GX + x * S, Y = y => GY - y * S;
  const st = { mode: 'cpu', lv: 0, stage: 0, phase: 'idle', builds: [{ w: 1, m: 1, f: 1, c: 1 }, { w: 1, m: 1, f: 1, c: 1 }], edit: 0, snd: false,
    rec: { w: 0, l: 0, d: 0 }, wins2: [0, 0], champ: 0, advance: false, last: null, t0: 0, endT: 0, slow: 0, shake: 0, flash: 0, cdN: 0 };
  const held = [{ f: false, b: false }, { f: false, b: false }];
  let M = null;
  const busy = () => st.phase === 'ready' || st.phase === 'play';
  const cpuIdx = () => st.mode === 'tour' ? st.stage : st.lv;
  const oppSpec = () => st.mode === '2p' ? spec(st.builds[1]) : spec(K.CPU[cpuIdx()].b);
  const nameA = () => st.mode === '2p' ? '1人目' : 'あなた';
  const nameB = () => st.mode === '2p' ? '2人目' : K.CPU[cpuIdx()].n;
  const colB = () => st.mode === '2p' ? COLB : K.CPU[cpuIdx()].col;
  const f1 = v => (Math.round(v * 10) / 10).toFixed(1), f2 = v => (Math.round(v * 100) / 100).toFixed(2);
  function say(s) { $('tgStat').textContent = s; }

  // ---------- 音 ----------
  let AC = null;
  function beep(f, d, type) { if (!st.snd || !AC) return; try { const o = AC.createOscillator(), v = AC.createGain(); o.frequency.value = f; o.type = type || 'triangle'; v.gain.setValueAtTime(0.16, AC.currentTime); v.gain.exponentialRampToValueAtTime(0.001, AC.currentTime + d); o.connect(v); v.connect(AC.destination); o.start(); o.stop(AC.currentTime + d); } catch (e) { } }

  // ---------- えんしゅつ（火花・砂けむり・紙ふぶき・わっか・文字） ----------
  const FX = [], CONF = ['#e5484d', '#2f6fed', '#16a34a', '#f59e0b', '#9333ea', '#0891b2', '#db2777', '#fde047'];
  function add(p) { if (FX.length < 520) FX.push(p); }
  function sparks(x, y, n, pow) {
    if (RM) n = Math.min(n, 6);
    for (let i = 0; i < n; i++) { const a = Math.random() * TAU, v = (60 + Math.random() * 260) * pow; add({ k: 's', x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 60, l: 0.25 + Math.random() * 0.45, m: 0.7, c: Math.random() < 0.5 ? '#fde047' : Math.random() < 0.5 ? '#fff' : '#fb923c' }); }
    add({ k: 'r', x, y, l: 0.35, m: 0.35, r: 10 + 30 * pow });
  }
  function dust(x, y, dir, n) { if (RM) return; for (let i = 0; i < n; i++) add({ k: 'd', x: x + (Math.random() - 0.5) * 8, y: y - Math.random() * 4, vx: dir * (20 + Math.random() * 60), vy: -(10 + Math.random() * 40), l: 0.5 + Math.random() * 0.5, m: 1, r: 3 + Math.random() * 5 }); }
  function confetti(x, y, n) { if (RM) n = Math.min(n, 14); for (let i = 0; i < n; i++) { const a = -Math.PI / 2 + (Math.random() - 0.5) * 2.6, v = 140 + Math.random() * 380; add({ k: 'c', x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, r: Math.random() * TAU, vr: (Math.random() - 0.5) * 12, c: CONF[(Math.random() * CONF.length) | 0], w: 5 + Math.random() * 6, h: 8 + Math.random() * 8, l: 1.8 + Math.random() * 1.4, m: 1 }); } }
  function rain(n) { if (RM) n = Math.min(n, 10); for (let i = 0; i < n; i++) add({ k: 'c', x: Math.random() * W, y: -10 - Math.random() * 60, vx: (Math.random() - 0.5) * 60, vy: 40 + Math.random() * 80, r: Math.random() * TAU, vr: (Math.random() - 0.5) * 10, c: CONF[(Math.random() * CONF.length) | 0], w: 5 + Math.random() * 6, h: 8 + Math.random() * 8, l: 2.6 + Math.random() * 1.6, m: 1 }); }
  function pop(x, y, s, c, big) { add({ k: 't', x, y, vx: 0, vy: -34, l: 1.1, m: 1.1, s, c: c || '#fff', big }); }
  function fxStep(dt) {
    for (let i = FX.length - 1; i >= 0; i--) { const p = FX[i];
      if (p.k === 's') { p.vy += 620 * dt; } else if (p.k === 'c') { p.vy += 300 * dt; p.vx *= 0.99; p.vy = Math.min(p.vy, 260); p.r += p.vr * dt; } else if (p.k === 'd') { p.vx *= 0.94; p.vy *= 0.94; p.r += 14 * dt; }
      if (p.k !== 'r') { p.x += p.vx * dt; p.y += p.vy * dt; }
      p.l -= dt; if (p.l <= 0 || p.y > H + 40) FX.splice(i, 1); }
  }
  function fxDraw() {
    for (const p of FX) { const al = clamp(p.l / p.m, 0, 1);
      if (p.k === 's') { g.strokeStyle = p.c; g.globalAlpha = al; g.lineWidth = 2; g.beginPath(); g.moveTo(p.x, p.y); g.lineTo(p.x - p.vx * 0.03, p.y - p.vy * 0.03); g.stroke(); }
      else if (p.k === 'd') { g.globalAlpha = al * 0.55; g.fillStyle = '#e9d8a6'; g.beginPath(); g.arc(p.x, p.y, p.r, 0, TAU); g.fill(); }
      else if (p.k === 'r') { g.globalAlpha = al; g.strokeStyle = '#fff'; g.lineWidth = 3 * al + 1; g.beginPath(); g.arc(p.x, p.y, p.r * (1.6 - al), 0, TAU); g.stroke(); }
      else if (p.k === 'c') { g.save(); g.translate(p.x, p.y); g.rotate(p.r); g.globalAlpha = Math.min(1, p.l); g.fillStyle = p.c; const k = Math.abs(Math.cos(p.r * 1.7)); g.fillRect(-p.w / 2, -p.h / 2 * k, p.w, p.h * k); g.restore(); }
      else if (p.k === 't') { g.globalAlpha = al; g.font = '900 ' + (p.big ? Math.round(clamp(W * 0.06, 20, 40)) : Math.round(clamp(W * 0.034, 12, 20))) + 'px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineWidth = 4; g.strokeStyle = 'rgba(15,20,36,.85)'; g.strokeText(p.s, clamp(p.x, 60, W - 60), p.y); g.fillStyle = p.c; g.fillText(p.s, clamp(p.x, 60, W - 60), p.y); }
    }
    g.globalAlpha = 1;
  }

  // ---------- 絵 ----------
  function resize() {
    const r = cv.getBoundingClientRect(), d = Math.min(2, window.devicePixelRatio || 1);
    W = Math.max(200, r.width); H = Math.max(150, r.height);
    const cw = Math.round(W * d), ch = Math.round(H * d); if (cv.width !== cw || cv.height !== ch) { cv.width = cw; cv.height = ch; }
    g.setTransform(d, 0, 0, d, 0, 0);
    GX = W / 2; GY = Math.round(H * 0.77); S = Math.min(W / (2 * K.R + 0.24), (GY - 56) / 0.3);
  }
  function rr(x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  function shade(hex, k) { const n = parseInt(hex.slice(1), 16); const f = v => clamp(Math.round(k < 0 ? v * (1 + k) : v + (255 - v) * k), 0, 255); return 'rgb(' + f(n >> 16) + ',' + f((n >> 8) & 255) + ',' + f(n & 255) + ')'; }
  function bg(t) {
    const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#141b36'); gr.addColorStop(0.7, '#2a3766'); gr.addColorStop(1, '#0f1424');
    g.fillStyle = gr; g.fillRect(-20, -20, W + 40, H + 40);
    // スポットライト
    for (let i = 0; i < 3; i++) { const cx = W * (0.2 + 0.3 * i) + Math.sin(t * 0.5 + i * 2) * W * 0.03; const lg = g.createLinearGradient(0, 0, 0, GY); lg.addColorStop(0, 'rgba(255,255,255,.16)'); lg.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = lg; g.beginPath(); g.moveTo(cx - 6, -5); g.lineTo(cx + 6, -5); g.lineTo(cx + W * 0.16, GY); g.lineTo(cx - W * 0.16, GY); g.closePath(); g.fill(); }
    // 観客（丸いかげ）
    const cheer = st.phase === 'end' ? 1 : st.slow > 0 ? 0.7 : 0.25;
    for (let row = 0; row < 2; row++) { const r = clamp(W * 0.022, 7, 16) * (row ? 1.15 : 1), y0 = GY - S * 0.2 + row * r * 1.5; g.fillStyle = row ? '#101736' : '#18214a';
      for (let x = -r + (row ? r : 0); x < W + r; x += r * 2.3) { const bob = RM ? 0 : Math.abs(Math.sin(t * (3 + (x * 7 % 3)) + x)) * r * 0.5 * cheer; g.beginPath(); g.arc(x, y0 - bob, r, 0, TAU); g.fill(); g.fillRect(x - r, y0 - bob + r * 0.6, r * 2, r * 3); } }
    g.fillStyle = '#0f1424'; g.fillRect(-20, GY + S * 0.02, W + 40, H);
  }
  function ring() {
    const x0 = X(-K.R), x1 = X(K.R), th = Math.max(16, S * 0.075);
    g.fillStyle = '#a97c45'; g.beginPath(); g.moveTo(x0, GY); g.lineTo(x1, GY); g.lineTo(x1 + th * 0.35, GY + th * 2.6); g.lineTo(x0 - th * 0.35, GY + th * 2.6); g.closePath(); g.fill();
    g.fillStyle = '#8a6233'; g.fillRect(x0 - th * 0.35, GY + th * 2.2, x1 - x0 + th * 0.7, th * 0.4);
    const sg = g.createLinearGradient(0, GY, 0, GY + th); sg.addColorStop(0, '#f3e3b3'); sg.addColorStop(1, '#d9bf80'); g.fillStyle = sg; rr(x0, GY, x1 - x0, th, 4); g.fill();
    // はしの「あぶないゾーン」
    const dz = S * 0.05; g.fillStyle = '#f97316'; g.fillRect(x0, GY, dz, th * 0.45); g.fillRect(x1 - dz, GY, dz, th * 0.45);
    // はじめの線・目もり（10cmごと）
    g.fillStyle = '#fff'; g.fillRect(X(-K.START) - 1.5, GY, 3, th * 0.55); g.fillRect(X(K.START) - 1.5, GY, 3, th * 0.55);
    g.strokeStyle = 'rgba(90,60,20,.55)'; g.lineWidth = 1; g.beginPath(); for (let i = -Math.round(K.R * 10) + 1; i < Math.round(K.R * 10); i++) { const x = X(i * 0.1); g.moveTo(x, GY + th * 0.62); g.lineTo(x, GY + th * (i === 0 ? 1 : 0.85)); } g.stroke();
    g.fillStyle = 'rgba(255,255,255,.75)'; g.font = '700 ' + Math.round(clamp(W * 0.028, 10, 13)) + 'px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('土俵のはば ' + Math.round(K.R * 200) + 'cm（目もりは10cm）', GX, GY + th * 1.65);
  }
  function wheel(x, r, kind, ang) {
    g.save(); g.translate(x, -r); g.rotate(ang);
    if (kind === 2) { g.fillStyle = '#111827'; for (let i = 0; i < 8; i++) { g.rotate(TAU / 8); g.beginPath(); g.moveTo(-r * 0.3, -r * 0.8); g.lineTo(0, -r * 1.28); g.lineTo(r * 0.3, -r * 0.8); g.closePath(); g.fill(); } }
    g.fillStyle = kind === 0 ? '#cbd5e1' : '#1f2937'; g.beginPath(); g.arc(0, 0, r, 0, TAU); g.fill();
    g.fillStyle = kind === 0 ? '#f8fafc' : '#9ca3af'; g.beginPath(); g.arc(0, 0, r * 0.45, 0, TAU); g.fill();
    g.strokeStyle = kind === 0 ? '#94a3b8' : '#374151'; g.lineWidth = Math.max(1, r * 0.18); g.beginPath(); g.moveTo(-r * 0.45, 0); g.lineTo(r * 0.45, 0); g.stroke();
    g.restore();
  }
  function drawBot(o, col, t, happy) {
    const s = o.sp, hb = s.hb * S, hh = 2 * s.h * S, d = o.dir, r = Math.max(5, S * 0.024), b = s.b;
    if (o.y > -0.02) { g.fillStyle = 'rgba(40,25,5,.28)'; g.beginPath(); g.ellipse(X(o.x), GY + 2, hb * 1.15, Math.max(2, hb * 0.16), 0, 0, TAU); g.fill(); }
    g.save(); g.translate(X(o.x), Y(o.y));
    if (o.rot) { g.translate(0, -hh / 2); g.rotate(o.rot); g.translate(0, hh / 2); }
    if (o.th > 0) { g.translate(-d * hb, 0); g.rotate(-d * o.th); g.translate(d * hb, 0); }
    wheel(-hb * 0.52, r, b.f, o.spin); wheel(hb * 0.52, r, b.f, o.spin);
    const top = -hh, bot = -r * 1.25, bw = hb * 2;
    const bgd = g.createLinearGradient(-hb, 0, hb, 0); bgd.addColorStop(0, shade(col, 0.25)); bgd.addColorStop(1, shade(col, -0.22));
    g.fillStyle = bgd; rr(-hb, top, bw, bot - top, Math.min(9, hb * 0.35)); g.fill();
    g.strokeStyle = shade(col, -0.5); g.lineWidth = 2; g.stroke();
    // 重さ：下にならぶ おもり
    g.fillStyle = shade(col, -0.45); const ph = Math.max(2.5, hh * 0.05); for (let i = 0; i <= b.w; i++) g.fillRect(-hb + 3, bot - 3 - ph - i * (ph + 2), bw - 6, ph);
    // アンテナ
    g.strokeStyle = '#e5e7eb'; g.lineWidth = 2; g.beginPath(); g.moveTo(-d * hb * 0.4, top); g.lineTo(-d * hb * 0.4, top - S * 0.028); g.stroke();
    g.fillStyle = b.m === 0 ? '#f97316' : b.m === 1 ? '#22c55e' : '#fde047'; g.beginPath(); g.arc(-d * hb * 0.4, top - S * 0.028, Math.max(3, S * 0.008), 0, TAU); g.fill();
    // 目
    const ey = top + Math.min(hh * 0.3, hb * 0.75), ex = d * hb * 0.32, er = Math.max(4, Math.min(hb * 0.36, hh * 0.2));
    g.fillStyle = '#fff'; g.beginPath(); g.arc(ex, ey, er, 0, TAU); g.fill();
    g.strokeStyle = '#14181d'; g.lineWidth = Math.max(1.5, er * 0.3); g.fillStyle = '#14181d';
    if (!happy && (o.hitT > 0 || o.th > 0.3)) { g.beginPath(); g.moveTo(ex - er * 0.5, ey - er * 0.5); g.lineTo(ex + er * 0.5, ey + er * 0.5); g.moveTo(ex + er * 0.5, ey - er * 0.5); g.lineTo(ex - er * 0.5, ey + er * 0.5); g.stroke(); }
    else if (happy) { g.beginPath(); g.arc(ex, ey + er * 0.2, er * 0.5, Math.PI, 0); g.stroke(); }
    else { g.beginPath(); g.arc(ex + d * er * 0.3, ey, er * 0.45, 0, TAU); g.fill(); if (o.u > 0) { g.beginPath(); g.moveTo(ex - d * er, ey - er * 1.5); g.lineTo(ex + d * er, ey - er * 1.05); g.stroke(); } }
    // バンパー（おす場所＝重心の高さ）
    const py = -s.h * S, pw = Math.max(4, S * 0.014), phh = Math.max(6, S * 0.03);
    g.fillStyle = '#e5e7eb'; rr(d > 0 ? hb - 1 : -hb - pw + 1, py - phh / 2, pw, phh, 3); g.fill(); g.strokeStyle = '#6b7280'; g.lineWidth = 1; g.stroke();
    // 重心マーク
    const cr = Math.max(4.5, Math.min(hb * 0.3, 9)); g.fillStyle = '#fde047'; g.beginPath(); g.arc(0, py, cr, 0, TAU); g.fill();
    g.fillStyle = '#14181d'; g.beginPath(); g.moveTo(0, py); g.arc(0, py, cr, 0, Math.PI / 2); g.closePath(); g.fill(); g.beginPath(); g.moveTo(0, py); g.arc(0, py, cr, Math.PI, Math.PI * 1.5); g.closePath(); g.fill();
    g.strokeStyle = '#14181d'; g.lineWidth = 1.5; g.beginPath(); g.arc(0, py, cr, 0, TAU); g.stroke();
    g.restore();
  }
  // かたむいたとき：重心からまっすぐ下の線（ささえの点の内がわなら緑、外なら赤）
  function plumb(o) {
    if (!(o.th > 0.03) || o.y < -0.001 || o.rot) return;
    const s = o.sp, d = o.dir, th = Math.min(o.th, Math.PI / 2), off = s.hb * Math.cos(th) - s.h * Math.sin(th), cx = o.x - d * s.hb + d * off, cy = s.hb * Math.sin(th) + s.h * Math.cos(th);
    g.strokeStyle = off > 0 ? '#4ade80' : '#f87171'; g.lineWidth = 2; g.setLineDash([5, 4]); g.beginPath(); g.moveTo(X(cx), Y(cy)); g.lineTo(X(cx), GY); g.stroke(); g.setLineDash([]);
    g.fillStyle = '#f87171'; g.beginPath(); g.arc(X(o.x - d * s.hb), GY, 4, 0, TAU); g.fill();
  }
  function speedLines(o, col) {
    const v = Math.abs(o.v); if (RM || v < 0.45 || o.y < -0.001) return; const sg = Math.sign(o.v), n = 4, hh = 2 * o.sp.h * S;
    g.strokeStyle = 'rgba(255,255,255,.55)'; g.lineWidth = 2; g.beginPath();
    for (let i = 0; i < n; i++) { const y = GY - hh * (0.15 + 0.22 * i), x = X(o.x) - sg * (o.sp.hb * S + 6 + ((i * 37 + (performance.now() / 16 | 0) * 13) % 14)), len = v * S * 0.07; g.moveTo(x, y); g.lineTo(x - sg * len, y); }
    g.stroke();
  }
  function hud() {
    if (!M) return; const narrow = W < 520, fs = Math.round(clamp(W * 0.034, 11.5, 16)), pad = 8, bw = W / 2 - 34 - pad, PM = K.WEIGHT[2].kg * K.MOTOR[2].v;
    g.fillStyle = 'rgba(15,20,36,.72)'; g.fillRect(0, 0, W, fs * 2.9 + 8);
    const side = (o, name, col, left) => {
      const p = o.sp.m * Math.abs(o.v), x = left ? pad : W - pad;
      g.font = '800 ' + fs + 'px ' + FONT; g.textAlign = left ? 'left' : 'right'; g.textBaseline = 'top'; g.fillStyle = '#fff'; g.fillText((left ? '🔴 ' : '') + name + (left ? '' : (st.mode === '2p' ? ' 🔵' : ' 🤖')), x, 5);
      const by = 5 + fs * 1.3, bh = Math.max(7, fs * 0.55), bx = left ? pad : W - pad - bw; g.fillStyle = 'rgba(255,255,255,.16)'; rr(bx, by, bw, bh, bh / 2); g.fill();
      const w = bw * clamp(p / PM, 0, 1); if (w > 1) { g.fillStyle = col; rr(left ? bx : bx + bw - w, by, w, bh, bh / 2); g.fill(); }
      g.font = '700 ' + Math.round(fs * 0.82) + 'px ' + FONT; g.fillStyle = '#dbe4f5';
      g.fillText(narrow ? '運動量 ' + f2(p) : '運動量 ' + f2(p) + '（' + o.sp.m + 'kg×秒速' + f2(Math.abs(o.v)) + 'm）', x, by + bh + 3);
    };
    side(M.a, nameA(), COLA, true); side(M.b, nameB(), colB(), false);
    const rest = Math.max(0, Math.ceil(K.TLIMIT - M.t)); g.font = '900 ' + Math.round(fs * 1.5) + 'px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'top'; g.fillStyle = rest <= 5 && st.phase === 'play' ? '#fca5a5' : '#fff'; g.fillText(String(rest), GX, 6);
    if (st.slow > 0) { g.font = '800 ' + Math.round(fs * 0.85) + 'px ' + FONT; g.fillStyle = '#fde047'; g.fillText('スロー', GX, 8 + fs * 1.6); }
  }
  function bigText(s, sub, col) {
    const fs = Math.round(clamp(W * 0.085, 24, 60)); g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '900 ' + fs + 'px ' + FONT;
    g.lineWidth = Math.max(4, fs * 0.14); g.strokeStyle = 'rgba(15,20,36,.9)'; g.strokeText(s, GX, H * 0.36); g.fillStyle = col || '#fff'; g.fillText(s, GX, H * 0.36);
    if (sub) { const f2s = Math.round(clamp(W * 0.036, 12, 20)); g.font = '800 ' + f2s + 'px ' + FONT; g.lineWidth = 4; g.strokeText(sub, GX, H * 0.36 + fs * 0.85); g.fillStyle = '#fff'; g.fillText(sub, GX, H * 0.36 + fs * 0.85); }
  }
  function draw() {
    resize(); const t = performance.now() / 1000;
    g.save(); if (st.shake > 0.3 && !RM) g.translate((Math.random() - 0.5) * st.shake, (Math.random() - 0.5) * st.shake);
    bg(t); ring();
    if (M) { const w = M.over ? M.over.w : null; speedLines(M.a, COLA); speedLines(M.b, colB()); drawBot(M.b, colB(), t, w === 'b'); drawBot(M.a, COLA, t, w === 'a'); plumb(M.a); plumb(M.b); }
    fxDraw(); g.restore();
    if (st.flash > 0 && !RM) { g.fillStyle = 'rgba(255,255,255,' + (st.flash * 0.5).toFixed(3) + ')'; g.fillRect(0, 0, W, H); }
    hud();
    if (st.phase === 'ready') bigText(st.cdN > 0 ? String(st.cdN) : 'スタート！', st.cdN > 0 ? 'よーい…' : '', '#fde047');
    else if (st.phase === 'end' && st.last) bigText(st.last.big, st.last.sub, st.last.col);
    else if (st.phase === 'idle') { const fs = Math.round(clamp(W * 0.036, 12, 20)); g.font = '800 ' + fs + 'px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineWidth = 4; g.strokeStyle = 'rgba(15,20,36,.9)'; const s = '「スタート」で たいせん開始'; g.strokeText(s, GX, H * 0.3); g.fillStyle = '#fff'; g.fillText(s, GX, H * 0.3); }
  }

  // ---------- 進行 ----------
  function preview() { M = newMatch(spec(st.builds[0]), oppSpec()); st.slow = 0; st.shake = 0; st.flash = 0; }
  function start() {
    if (busy()) return;
    if (costOf(st.builds[0]) > K.BUDGET || (st.mode === '2p' && costOf(st.builds[1]) > K.BUDGET)) { say('パーツポイントが' + K.BUDGET + 'をこえています。パーツをえらび直してください。'); return; }
    if (st.mode === 'tour') { if (st.advance) st.stage = st.stage >= K.CPU.length - 1 ? 0 : st.stage + 1; }
    st.advance = false; st.last = null; FX.length = 0; preview(); st.phase = 'ready'; st.t0 = performance.now(); st.cdN = 3; st.slow = 0; st.shake = 0;
    held.forEach(h => { h.f = h.b = false; }); padUi();
    say(nameA() + ' 対 ' + nameB() + '。よーい…'); beep(440, 0.12); ui();
  }
  function stop() { if (st.phase === 'idle') return; st.phase = 'idle'; st.last = null; st.advance = false; FX.length = 0; preview(); say('やめました。パーツをえらんで、「スタート」をおしてください。'); ui(); }
  const rndLive = () => Math.random();
  function inputs() {
    const u = h => (h.f ? 1 : 0) - (h.b ? 1 : 0);
    M.a.u = u(held[0]);
    M.b.u = st.mode === '2p' ? u(held[1]) : POL[K.CPU[cpuIdx()].pol](M.b, M.a, M, M.mem[1], rndLive);
  }
  function onHit(e) {
    const x = X(e.x), y = Y(e.y), pow = clamp(e.J / 1.6, 0.25, 1.6);
    sparks(x, y, Math.round(8 + e.J * 16), pow); st.shake = Math.max(st.shake, Math.min(12, e.J * 5)); M.a.hitT = M.b.hitT = 0.22;
    dust(X(M.a.x), GY, -1, 4); dust(X(M.b.x), GY, 1, 4);
    if (e.J >= K.JBIG) { st.slow = RM ? 0 : 0.6; st.flash = 0.7; pop(x, y - S * 0.12, 'ガツン！ ' + f2(e.J), '#fde047', true); beep(120, 0.25, 'square'); }
    else if (e.J > 0.3) { pop(x, y - S * 0.1, 'ドン ' + f2(e.J), '#fff'); beep(200, 0.12, 'square'); }
  }
  function finish() {
    const o = M.over, a = M.a.sp, b = M.b.sp; st.phase = 'end'; st.endT = 0; st.slow = RM ? 0 : (o.how === 'time' ? 0 : 0.9);
    const win = o.w === 'a', lose = o.w === 'b', how = o.how === 'out' ? '土俵の外に出しました' : o.how === 'fall' ? 'たおしました' : 'あいての陣地までおしこみました（判定）';
    const who = win ? nameA() : lose ? nameB() : '';
    let big, sub = '', col = '#fde047', msg;
    if (o.w === 'draw') { big = '引き分け'; col = '#fff'; msg = '引き分けです。' + (o.how === 'time' ? K.TLIMIT + '秒たっても、差がつきませんでした。' : '2台が同時にアウトになりました。'); st.rec.d++; }
    else {
      const selfOut = o.how === 'out' && M.hits === 0 && !M.touchEver;
      big = st.mode === '2p' ? who + 'の勝ち！' : win ? 'あなたの勝ち！' : nameB() + 'の勝ち';
      if (!win && st.mode !== '2p') col = '#cbd5e1';
      sub = o.how === 'out' ? (selfOut ? '自分から外へ…' : 'おし出し') : o.how === 'fall' ? 'たおした！' : '判定勝ち';
      msg = who + 'の勝ち。' + (selfOut ? 'あいてが、自分で土俵の外に出てしまいました。' : 'あいてを' + how + '。');
      if (st.mode === '2p') st.wins2[win ? 0 : 1]++; else if (win) st.rec.w++; else st.rec.l++;
    }
    msg += '　おす力：' + nameA() + ' ' + f1(a.push) + 'N／' + nameB() + ' ' + f1(b.push) + 'N。ふんばる力：' + f1(a.grip) + 'N／' + f1(b.grip) + 'N。';
    if (M.maxJ > 0) msg += 'いちばん強い当たりでやりとりした運動量：' + f2(M.maxJ) + ' kg·m/s。';
    if (st.mode === 'tour') {
      if (win && st.stage >= K.CPU.length - 1) { st.champ++; st.advance = true; big = '3台ぬき たっせい！'; sub = 'チャンピオン 🏆'; msg = '🏆 勝ちぬき戦、3台ぬき たっせい！ ' + msg; rain(120); }
      else if (win) { st.advance = true; msg += 'つぎのあいては「' + K.CPU[st.stage + 1].n + '」（' + K.CPU[st.stage + 1].lv + '）です。'; }
      else msg += 'パーツをかえて、もう一度ちょうせんできます。';
    }
    st.last = { big, sub, col, w: o.w, how: o.how, msg };
    if (o.w !== 'draw' && (win || st.mode === '2p')) { const wx = X(win ? M.a.x : M.b.x); confetti(wx, GY - S * 0.2, 70); rain(40); beep(660, 0.15); setTimeout(() => beep(880, 0.25), 160); }
    else beep(180, 0.3);
    say(msg); held.forEach(h => { h.f = h.b = false; }); padUi(); ui();
  }
  // 勝負がついたあとの動き（落ちる・ころがる・よろこぶ）
  function after(dt) {
    const o = M.over; if (!o) return; st.endT += dt;
    for (const [k, bot] of [['a', M.a], ['b', M.b]]) {
      const lost = o.w !== k && o.w !== 'draw' || (o.w === 'draw' && o.how !== 'time');
      if (lost && o.how === 'out' && Math.abs(bot.x) > K.R) {
        const sg = Math.sign(bot.x); if (Math.abs(bot.v) < 0.35) bot.v = sg * 0.35;
        bot.x += bot.v * dt; bot.vy -= G * dt; bot.y += bot.vy * dt; bot.rot += sg * 5 * dt; if (bot.y < -1.2) { bot.y = -1.2; bot.vy = 0; bot.v = 0; }
      } else if (lost && o.how === 'fall' && bot.th >= bot.sp.tc) {
        if (bot.th < Math.PI / 2) { const s = bot.sp; bot.om += -s.m * G * (s.hb * Math.cos(bot.th) - s.h * Math.sin(bot.th)) / s.I * dt; bot.th += bot.om * dt;
          if (bot.th >= Math.PI / 2) { bot.th = Math.PI / 2; bot.om = 0; dust(X(bot.x - bot.dir * (s.hb + s.h)), GY, -bot.dir, 14); st.shake = Math.max(st.shake, 6); beep(90, 0.2, 'square'); } }
        bot.u = 0; bot.v *= 0.9; bot.x += bot.v * dt;
      } else { bot.u = 0; drive(bot, dt); tilt(bot, dt); if (Math.abs(bot.x) > K.R - 0.01) { bot.x = Math.sign(bot.x) * (K.R - 0.01); bot.v = 0; }
        if (!lost && o.w !== 'draw' && bot.th === 0 && !RM) bot.y = Math.abs(Math.sin(st.endT * 7)) * 0.03 * Math.max(0, 1 - st.endT / 2.5); }
    }
  }
  let acc = 0;
  function go() { st.phase = 'play'; st.cdN = 0; acc = 0; M.touchEver = false; say('たいせん中！ 「すすむ」をおして、あいてを土俵の外へ。'); ui(); }
  function update(dtR) {
    if (st.shake > 0) st.shake *= Math.pow(0.002, dtR); if (st.flash > 0) st.flash = Math.max(0, st.flash - dtR * 3);
    if (!M) return;
    let scale = 1; if (st.slow > 0) { st.slow -= dtR; scale = 0.22; }
    for (const o of [M.a, M.b]) { if (o.hitT > 0) o.hitT -= dtR; }
    if (st.phase === 'ready') {
      const el = (performance.now() - st.t0) / 1000, n = 3 - Math.floor(el / 0.6);
      if (n !== st.cdN && n > 0) { st.cdN = n; beep(440, 0.12); }
      if (el >= 1.8 && st.cdN > 0) { st.cdN = 0; beep(880, 0.3); }
      if (el >= 2.2) go();
      return;
    }
    if (st.phase === 'play') {
      acc += dtR * scale; let n = 0;
      while (acc >= DT && n < 40 && !M.over) { inputs(); step(M, DT); acc -= DT; n++; if (M.touch) M.touchEver = true; for (const e of M.ev) onHit(e); M.ev.length = 0; }
      for (const o of [M.a, M.b]) { o.spin += (o.slip && o.u ? o.u * o.dir * 22 : o.v / 0.024) * dtR * scale;
        if (o.slip && Math.random() < 0.5) dust(X(o.x - o.dir * o.sp.hb * 0.5), GY, o.u ? -o.u * o.dir : Math.sign(o.v) || 1, 1); }
      if (M.over) finish();
    } else if (st.phase === 'end') { after(dtR * scale); }
  }

  // ---------- 組み立ての画面 ----------
  const ROWS = [['w', 'WEIGHT', '🧱 ボディ（重さ）', p => p.kg + 'kg'], ['m', 'MOTOR', '⚙️ モーター', p => p.f + 'N・秒速' + p.v + 'm'],
    ['f', 'FOOT', '🛞 足（まさつ）', p => 'μ ' + p.mu], ['c', 'COG', '🎯 重心の高さ', p => Math.round(p.h * 100) + 'cm']];
  function buildParts() {
    const box = $('tgParts'); box.textContent = '';
    for (const [key, list, label, fmt] of ROWS) {
      const wrap = document.createElement('div'); wrap.className = 'tg-part';
      const row = document.createElement('div'); row.className = 'tg-chips'; row.setAttribute('role', 'group'); row.setAttribute('aria-label', label);
      const lab = document.createElement('span'); lab.className = 'tg-lab'; lab.textContent = label; row.appendChild(lab);
      K[list].forEach((p, i) => { const b = document.createElement('button'); b.type = 'button'; b.dataset.k = key; b.dataset.i = i;
        b.textContent = p.n; const sm = document.createElement('small'); sm.textContent = fmt(p) + (p.c ? '｜' + p.c + 'pt' : ''); b.appendChild(sm);
        b.addEventListener('click', () => setPart(key, i)); row.appendChild(b); });
      wrap.appendChild(row); box.appendChild(wrap);
    }
    const lv = $('tgLv'); K.CPU.forEach((c, i) => { const b = document.createElement('button'); b.type = 'button'; b.dataset.i = i; b.textContent = c.lv + '：' + c.n; b.addEventListener('click', () => { if (busy()) return; st.lv = i; reset(); }); lv.appendChild(b); });
  }
  function setPart(key, i) {
    if (busy()) return false; const b = Object.assign({}, st.builds[st.edit]); b[key] = i;
    if (costOf(b) > K.BUDGET) { $('tgTip').textContent = '⚠️ ポイントがたりません（合計' + K.BUDGET + 'まで）。ほかのパーツを、ポイントの小さいものにかえてから、えらんでください。'; return false; }
    st.builds[st.edit] = b; reset(); return true;
  }
  function reset() { if (busy()) return; st.phase = 'idle'; st.last = null; st.advance = false; preview(); ui(); }
  function stats() {
    const b = st.builds[st.edit], s = spec(b), box = $('tgStats'); box.textContent = '';
    const cell = (v, l) => { const d = document.createElement('div'), x = document.createElement('b'), y = document.createElement('span'); x.textContent = v; y.textContent = l; d.appendChild(x); d.appendChild(y); box.appendChild(d); };
    cell(f1(s.push) + ' N', 'おす力（モーター ' + s.fm + 'N と ふんばる力の小さいほう）');
    cell(f1(s.grip) + ' N', 'ふんばる力（まさつ係数' + s.mu + '×' + s.m + 'kg×' + G + '）');
    cell('秒速 ' + s.vmax + ' m', '最高の速さ');
    cell(f2(s.m * s.vmax) + ' kg·m/s', '最高の速さでの運動量（' + s.m + 'kg×秒速' + s.vmax + 'm）');
    cell(f1(s.push / s.m) + ' m/s²', '動き出しの加速（おす力÷重さ）');
    cell(f1(s.tc * 180 / Math.PI) + ' 度', 'たおれはじめる角度（重心' + Math.round(s.h * 100) + 'cm）');
    const pt = $('tgPt'); pt.textContent = ''; const t = document.createElement('span'); t.textContent = 'パーツポイント：' + s.cost + '／' + K.BUDGET + '　'; pt.appendChild(t);
    const dots = document.createElement('span'); for (let i = 0; i < K.BUDGET; i++) { const d = document.createElement('i'); if (i < s.cost) d.className = 'f'; dots.appendChild(d); } pt.appendChild(dots);
    $('tgTip').textContent = s.fm > s.grip ? '💡 モーターの力（' + s.fm + 'N）より、ふんばる力（' + f1(s.grip) + 'N）が小さいので、タイヤがからまわりします。足をかえるか、ボディを重くすると、おす力がふえます。'
      : s.cost < K.BUDGET ? '💡 ポイントが' + (K.BUDGET - s.cost) + 'あまっています。どれかのパーツを強くできます。' : '💡 数字は、えらんだパーツから計算しています（パーツの強さは、このページの設定・めやす）。';
  }
  function ui() {
    const b = busy(), p = st.phase;
    for (const el of $('tgModes').querySelectorAll('button')) { const on = el.dataset.m === st.mode; el.classList.toggle('on', on); el.setAttribute('aria-pressed', on); el.disabled = b; }
    $('tgLv').style.display = st.mode === 'cpu' ? '' : 'none';
    for (const el of $('tgLv').querySelectorAll('button')) { const on = +el.dataset.i === st.lv; el.classList.toggle('on', on); el.setAttribute('aria-pressed', on); el.disabled = b; }
    $('tgWho').style.display = st.mode === '2p' ? '' : 'none';
    for (const el of $('tgWho').querySelectorAll('button')) { const on = +el.dataset.p === st.edit; el.classList.toggle('on', on); el.setAttribute('aria-pressed', on); el.disabled = b; }
    const cur = st.builds[st.edit];
    for (const el of $('tgParts').querySelectorAll('button')) { const on = cur[el.dataset.k] === +el.dataset.i; el.classList.toggle('on', on); el.setAttribute('aria-pressed', on); el.disabled = b; }
    stats();
    $('tgPads').classList.toggle('solo', st.mode !== '2p');
    $('tgK0b').textContent = st.mode === '2p' ? 'A キー' : '← キー'; $('tgK0f').textContent = st.mode === '2p' ? 'D キー' : '→ キー';
    for (const el of $('tgPads').querySelectorAll('button')) el.disabled = p !== 'play';
    const go = $('tgGo'); go.disabled = b;
    go.textContent = b ? 'たいせん中…' : st.mode === 'tour' ? (st.advance && st.stage < K.CPU.length - 1 ? '▶ つぎのあいて「' + K.CPU[st.stage + 1].n + '」（' + (st.stage + 2) + '／' + K.CPU.length + '）'
      : st.advance ? '▶ さいしょから ちょうせん' : p === 'end' ? '▶ もういちど「' + K.CPU[st.stage].n + '」と（' + (st.stage + 1) + '／' + K.CPU.length + '）' : '▶ 勝ちぬき戦 スタート（' + (st.stage + 1) + '／' + K.CPU.length + '「' + K.CPU[st.stage].n + '」）')
      : p === 'end' ? '▶ もういちど' : '▶ スタート';
    $('tgStop').disabled = p === 'idle';
    $('tgSnd').textContent = st.snd ? '🔊 音：オン' : '🔇 音：オフ'; $('tgSnd').setAttribute('aria-pressed', st.snd);
    $('tgRec').textContent = st.mode === '2p' ? '🔴 1人目 ' + st.wins2[0] + '勝　－　🔵 2人目 ' + st.wins2[1] + '勝' : 'コンピューターとの記録：' + st.rec.w + '勝 ' + st.rec.l + '敗 ' + st.rec.d + '引き分け' + (st.champ ? '　🏆 3台ぬき ' + st.champ + '回' : '');
  }
  function setMode(m) { if (busy() || !['cpu', 'tour', '2p'].includes(m)) return; st.mode = m; st.stage = 0; if (m !== '2p') st.edit = 0; reset(); say(m === 'tour' ? '勝ちぬき戦：3台に続けて勝つと、チャンピオンです。負けても、同じあいてにもう一度ちょうせんできます。' : m === '2p' ? '2人で対戦：🔴 1人目と 🔵 2人目、それぞれのロボットを組み立ててから「スタート」。' : 'れんしゅう：あいての強さをえらんで、「スタート」をおしてください。'); }
  for (const el of $('tgModes').querySelectorAll('button')) el.addEventListener('click', () => setMode(el.dataset.m));
  for (const el of $('tgWho').querySelectorAll('button')) el.addEventListener('click', () => { if (busy()) return; st.edit = +el.dataset.p; ui(); });
  $('tgGo').addEventListener('click', start); $('tgStop').addEventListener('click', stop);
  $('tgSnd').addEventListener('click', () => { st.snd = !st.snd; if (st.snd && !AC) { try { AC = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { st.snd = false; } } if (AC && AC.state === 'suspended') AC.resume(); ui(); beep(660, 0.1); });
  $('tgReset').addEventListener('click', () => { if (busy()) return; st.rec = { w: 0, l: 0, d: 0 }; st.wins2 = [0, 0]; st.champ = 0; st.stage = 0; reset(); say('記録を0にもどしました。'); });

  // ---------- そうさ（タッチ・マウス・キーボード） ----------
  function padUi() { for (const el of $('tgPads').querySelectorAll('button')) el.classList.toggle('dn', !!held[+el.dataset.p][el.dataset.k]); }
  for (const el of $('tgPads').querySelectorAll('button')) {
    const p = +el.dataset.p, k = el.dataset.k, set = v => { if (v && st.phase !== 'play') return; held[p][k] = v; padUi(); };
    el.addEventListener('pointerdown', e => { e.preventDefault(); try { el.setPointerCapture(e.pointerId); } catch (x) { } set(true); });
    for (const ev of ['pointerup', 'pointercancel', 'lostpointercapture']) el.addEventListener(ev, () => set(false));
    el.addEventListener('contextmenu', e => e.preventDefault());
  }
  function keyMap(code) {
    if (st.mode === '2p') return code === 'KeyA' ? [0, 'b'] : code === 'KeyD' ? [0, 'f'] : code === 'ArrowLeft' ? [1, 'f'] : code === 'ArrowRight' ? [1, 'b'] : null;
    return (code === 'KeyA' || code === 'ArrowLeft') ? [0, 'b'] : (code === 'KeyD' || code === 'ArrowRight') ? [0, 'f'] : null;
  }
  document.addEventListener('keydown', e => { if (st.phase !== 'play') return; const t = e.target && e.target.tagName; if (t === 'INPUT' || t === 'TEXTAREA') return; const m = keyMap(e.code); if (!m) return; e.preventDefault(); held[m[0]][m[1]] = true; padUi(); });
  document.addEventListener('keyup', e => { const m = keyMap(e.code); if (!m) return; held[m[0]][m[1]] = false; padUi(); });
  window.addEventListener('blur', () => { held.forEach(h => { h.f = h.b = false; }); padUi(); });

  // ---------- シェア ----------
  const shareText = () => (st.mode === '2p' ? '2人で対戦して、' + st.wins2[0] + '勝' + st.wins2[1] + '敗！' : st.champ ? '勝ちぬき戦で3台ぬき たっせい！（' + st.rec.w + '勝' + st.rec.l + '敗）' : (st.rec.w + st.rec.l + st.rec.d) ? 'ロボットのおし合いで ' + st.rec.w + '勝' + st.rec.l + '敗！' : 'ロボットを組み立てて、土俵でおし合い！') + ' 重さ×速さ＝運動量で勝負が決まる｜たたかいゲーム';
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- ループ ----------
  let last = 0, raf = 0;
  function frame(ts) { const dt = Math.min(0.05, (ts - last) / 1000 || 0); last = ts; update(dt); fxStep(dt); draw(); raf = requestAnimationFrame(frame); }
  buildParts(); preview(); ui(); draw(); raf = requestAnimationFrame(frame);

  // ---------- テスト用 ----------
  window.__t = {
    K, spec, costOf, POL,
    // collide(m1, v1, m2, v2, e)：右向きを＋として、ぶつかった後の速さ・やりとりした運動量 J・前後の運動量の合計を返す
    collide(m1, v1, m2, v2, e) { const c = collide(m1, v1, m2, v2, e); const r = v => +v.toFixed(6); return { v1: r(c.v1), v2: r(c.v2), J: r(c.J), p0: r(c.p0), p1: r(c.p1) }; },
    // sim(機体A, 機体B, {polA, polB, seed})：機体は {w,m,f,c}（各0〜2）か [w,m,f,c]。A が左、B が右
    sim,
    tipDeg: b => +(spec(b).tc * 180 / Math.PI).toFixed(2),
    setup(o) { o = o || {}; if (busy()) stop(); if (o.mode) setMode(o.mode); if (o.lv != null) st.lv = clamp(o.lv | 0, 0, 2); if (o.stage != null) st.stage = clamp(o.stage | 0, 0, 2); if (o.A) st.builds[0] = norm(o.A); if (o.B) st.builds[1] = norm(o.B); reset(); return this.s; },
    setPart(k, i, who) { if (who != null) st.edit = who; const ok = setPart(k, i); ui(); return ok; },
    start() { start(); return this.s; }, stop() { stop(); return this.s; },
    skipCountdown() { if (st.phase === 'ready') go(); return this.s; },
    hold(p, k, v) { held[p][k] = !!v; padUi(); return held; },
    // 画面のたいせんを、いまの入力のまま sec 秒ぶん一気に進める
    run(sec) { if (st.phase !== 'play') return this.s; const n = Math.round((sec || 1) * K.HZ); for (let i = 0; i < n && !M.over; i++) { inputs(); step(M, DT); if (M.touch) M.touchEver = true; for (const e of M.ev) onHit(e); M.ev.length = 0; } if (M.over) finish(); draw(); return this.s; },
    get s() { return { mode: st.mode, lv: st.lv, stage: st.stage, phase: st.phase, builds: st.builds.map(norm), edit: st.edit, rec: Object.assign({}, st.rec), wins2: st.wins2.slice(), champ: st.champ, advance: st.advance, last: st.last, go: $('tgGo').textContent, stat: $('tgStat').textContent, tip: $('tgTip').textContent, share: shareText(), fx: FX.length, W: Math.round(W), H: Math.round(H), S: Math.round(S), running: !!raf, reducedMotion: RM,
      m: M ? { t: +M.t.toFixed(2), over: M.over, hits: M.hits, maxJ: +M.maxJ.toFixed(3), a: { x: +M.a.x.toFixed(3), v: +M.a.v.toFixed(3), th: +M.a.th.toFixed(3), u: M.a.u }, b: { x: +M.b.x.toFixed(3), v: +M.b.v.toFixed(3), th: +M.b.th.toFixed(3), u: M.b.u } } : null }; },
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


def build():
    url = f"{BASE}/sims/{SLUG}/"
    og_t = OG_T.replace("\n", "｜")
    ld_app = {"@context": "https://schema.org", "@type": "WebApplication", "name": NAME, "url": url, "description": DESC,
              "applicationCategory": "GameApplication", "operatingSystem": "Any", "inLanguage": "ja", "isAccessibleForFree": True,
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"}}
    ld_bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "ホーム", "item": BASE + "/"}, {"@type": "ListItem", "position": 2, "name": NAME, "item": url}]}
    ld_faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a_}} for q, a_ in FAQ]}
    for s, _, _ in REL:
        assert os.path.isfile(os.path.join(ROOT, "sims", s, "index.html")), f"関連リンク先がありません: {s}"
    for c in K["CPU"]:
        assert cost(c["b"]) <= K["BUDGET"], c
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{a_}</dd>" for q, a_ in FAQ)
    refs = "".join(f"<li>{r}</li>" for r in REFS)
    js = JS.replace("__CONST__", json.dumps(K, ensure_ascii=False))
    body = BODY.replace("__BUDGET__", str(K["BUDGET"]))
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
    <p class="lead">{esc(LEAD)}</p>
    <p class="tg-note" style="font-weight:400">{esc(NOTE)}</p>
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
    for (t, m1, v1, m2, v2), (x, y, j) in zip(EX, EXC):
        print(f"  {t}: {m1:g}kg×{v1:g} → {m2:g}kg  後 {x:.3f} / {y:.3f}  J={j:.3f}")
    print("  たおれはじめる角度:", [round(x, 1) for x in TIP], " ふんばる力:", round(GMIN, 1), "〜", round(GMAX, 1), "N")
