# -*- coding: utf-8 -*-
"""サッカー ドリブルゲーム（2026-12-15・リクエスト「サッカードリブルゲーム作って」）
   sims/soccer-dribble/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_soccer_dribble.py
   上から見たピッチで、ドリブルでディフェンダーをかわしてゴール前まで運ぶゲーム（4ステージ）＋
   「反応時間×速さ＝その間に進む距離」で、ぬける／取られるの境目を見る実験モード。
   数字はこのファイルの定数 K（出どころは REFS）から計算して、本文と JS の両方に入れる。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "soccer-dribble"
NAME = "サッカー ドリブルゲーム"
CAT = "あそぶ・実験"
TITLE = "サッカー ドリブルゲーム｜ディフェンダーをかわしてゴール前へ。なぜぬけるのかを反応時間と速さでたしかめる｜シミュラボ"
DESC = ("指でなぞって選手を動かし、ドリブルでディフェンダーをかわしてゴール前まで運ぶ、無料のサッカーゲーム。"
        "コーンのジグザグから3人ぬきまでの4ステージ。実験モードでは、切り返しの角度・速さ・相手の反応時間・間合いを変えて、"
        "ぬける／取られるの境目を図で見られます。")
OG_T = "サッカー\nドリブルゲーム"
OG_D = "フェイントとダッシュで3人ぬき。なぜぬけるの？ 相手が反応するまでのあいだに、何m進めるかで決まります。"
H1 = "サッカー<br>ドリブルゲーム"
LEAD = ("ゲームの面に指をおいて、進みたい向きにすべらせると、選手がドリブルで進みます。"
        "フェイントとダッシュを使って、ディフェンダーをかわしてゴール前まで運びましょう。下の実験モードでは、なぜぬけるのかを図でたしかめられます。")
NOTE = ("💌 このシミュレーターは、「サッカードリブルゲーム作って」というリクエストにこたえて作りました。"
        "ゴールやピッチの線・ボールの大きさはサッカー競技規則の数字、ダッシュの速さは小学5年生の50m走の全国平均、"
        "人の反応時間は研究で測られた数字を使っています。ディフェンダーの動き方や得点は、ゲーム用に決めた設定です（くわしくは下の解説と参考資料）。")

# ---------- 出どころのある数字 ----------
T50_M, T50_F = 9.50, 9.76          # 小学5年生の50m走 全国平均（秒）：スポーツ庁 令和6年度 全国体力・運動能力、運動習慣等調査（男子・女子）
N50_M, N50_F = 500206, 481659      # 同 児童数
V_M, V_F = 50 / T50_M, 50 / T50_F  # 50mを走る平均の速さ m/s
T40_Y = 5.94                       # ユース年代のサッカー選手の40m走（秒）：Olsen ほか 2023
V_Y = 40 / T40_Y
RT_A, RT_B = 0.231, 0.213          # 光への単純反応時間の平均（秒）と、機器のおくれを引いた値：Woods ほか 2015（18〜65歳 1,469人）
RT_FS = 0.1                        # 陸上の短距離：これより早い反応はフライングあつかい
RT_SP1, RT_SP2 = 0.129, 0.156      # 世界大会の短距離選手の反応時間の中央値（2022年の大会／1999〜2014年）：Fiore ほか 2025
CIRC_LO, CIRC_HI, W_LO, W_HI = 68, 70, 410, 450   # ボール（5号）：周囲 cm・重さ g（競技規則 第2条）

K = dict(
    # 競技規則 第1条（11人制）
    GW=7.32, PAD=16.5, GAD=5.5, PM=11.0, CR=9.15,
    BALLR=round((CIRC_LO + CIRC_HI) / 2 / 100 / (2 * math.pi), 4),   # 周囲69cmのボールの半径 m
    VDASH=round(V_M, 3),   # ダッシュの速さ＝小5男子の50m走の平均の速さ
    RTH=RT_A,
    # ↓ ここから下はゲーム用の設定（実測の数字ではない）
    FW=20.0, VIEWH=24.0, VRUN=4.0, PACC=11.0, BDEC=5.0, RT=0.75,
    TEXT=[1.6, 2.6, 3.8], TSPD=[0.8, 0.9, 1.0],
    REACH=0.9, STEAL0=0.45, DA=6.0,
    AWARE=10.0, LUNGE=3.2, KEEP=1.8, JOCK=0.8, ADV=1.2, CHASE=0.85, GIVEUP=2.0, PASSY=1.0,
    CUT=55, FCD=1.2, FLOCK=0.45, STAM_USE=2.4, STAM_REC=4.0,
    CONE_PEN=1.0, MISS_PEN=2.0, ZONE=2.0,
    SC_CLEAR=500, SC_BEAT=300, SC_T=40, SC_LOST=100,
)
K["DV"] = K["VDASH"]   # 実験モードのディフェンダーの最高の速さ（自分のダッシュと同じ）

STAGES = [
    dict(n="コーンのジグザグ", L=30.0, par=16.0, goal=False, defs=[],
         cones=[[0.0, 5.0 + 4.0 * i, (1 if i % 2 == 0 else -1)] for i in range(6)]),
    dict(n="1対1", L=28.0, par=12.0, goal=False, cones=[], defs=[dict(x=0.0, y=14.0, v=4.3, re=0.40)]),
    dict(n="2人ぬき", L=34.0, par=15.0, goal=False, cones=[],
         defs=[dict(x=-2.0, y=13.0, v=4.5, re=0.36), dict(x=3.0, y=23.0, v=4.7, re=0.34)]),
    dict(n="3人ぬいてゴール前へ", L=46.0, par=20.0, goal=True, cones=[],
         defs=[dict(x=0.5, y=13.0, v=4.6, re=0.34), dict(x=-3.5, y=21.0, v=4.8, re=0.30), dict(x=3.5, y=28.5, v=5.0, re=0.28)]),
]


def def_moved(u):
    """動き出してから u 秒でディフェンダーが動けるきょり（加速 DA、最高 DV）"""
    if u <= 0: return 0.0
    ta = K["DV"] / K["DA"]
    return 0.5 * K["DA"] * u * u if u < ta else 0.5 * K["DA"] * ta * ta + K["DV"] * (u - ta)


def duel(speed, cut, react, gap, n=None):
    """JS の duel と同じ計算。自分は (0,0) から角度 cut で切り返して速さ speed で進む。相手は (0,gap) で react 秒後に動き出す。
       相手の横をぬけるまで（y=gap に着くまで）、相手のとどくはんいの外にいれば「ぬけた」。margin＝いちばん近づいたときのよゆう(m)"""
    th = math.radians(cut); s, c = math.sin(th), math.cos(th)
    T = gap / (speed * c)
    n = n or max(1, math.ceil(T * 400))
    margin, tm = float("inf"), 0.0
    for i in range(n + 1):
        t = T * i / n
        m = math.hypot(speed * t * s, speed * t * c - gap) - K["REACH"] - def_moved(t - react)
        if m < margin: margin, tm = m, t
    return dict(ok=margin > 0, margin=margin, T=T, tmin=tm, lateral=gap * math.tan(th), rd=speed * react)


EX = dict(speed=round(V_M, 1), cut=40, react=0.23, gap=5.5)   # 実験モードのはじめの値


def okng(r): return ("<b>ぬける</b>" if r["ok"] else "取られる") + "（%+.2fm）" % r["margin"]


def react_dist_table():
    cols = [("小5女子の50m走", V_F), ("小5男子の50m走", V_M), ("ユース選手の40m走", V_Y)]
    rows = ""
    for lab, t in (("0.1秒（陸上のフライングの境目）", RT_FS), (f"{RT_SP1}秒（短距離選手のスタート）", RT_SP1),
                   (f"{RT_B}秒（光への反応・機器のおくれを引いた値）", RT_B), (f"{RT_A}秒（光への反応の平均）", RT_A),
                   ("0.3秒", 0.3), ("0.4秒", 0.4)):
        rows += f"<tr><td><b>{lab}</b></td>" + "".join(f"<td>{v * t:.2f}m</td>" for _, v in cols) + "</tr>"
    head = "".join(f"<th>{n}<br>秒速{v:.2f}m</th>" for n, v in cols)
    return ('<div class="tbl-scroll"><table><thead><tr><th>相手の反応時間</th>' + head + '</tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def one_table(key, vals, head, fmt):
    rows = ""
    for v in vals:
        p = dict(EX); p[key] = v
        r = duel(p["speed"], p["cut"], p["react"], p["gap"])
        rows += (f"<tr><td><b>{fmt(v)}</b></td><td>{r['rd']:.2f}m</td><td>{r['lateral']:.2f}m</td>"
                 f"<td>{r['T']:.2f}秒</td><td>{okng(r)}</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>' + head + '</th><th>相手が反応するまでに進むきょり</th>'
            '<th>相手の横に着いたときの横のずれ</th><th>相手の横に着くまでの時間</th><th>結果（よゆう）</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


REACT_VALS = [0.10, 0.15, 0.20, 0.231, 0.30, 0.40, 0.50]
GAP_VALS = [1, 2, 3, 4, 5, 6, 7, 8]
CUT_VALS = [10, 20, 30, 40, 50, 60, 70]
SPEED_VALS = [3.0, 4.0, round(V_F, 2), round(V_M, 2), 6.0, round(V_Y, 2)]
R_EX = duel(**EX)
GAP_OK = [g for g in GAP_VALS if duel(EX["speed"], EX["cut"], EX["react"], g)["ok"]]
CUT_OK = [c for c in CUT_VALS if duel(EX["speed"], c, EX["react"], EX["gap"])["ok"]]


def react_border():
    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if duel(EX["speed"], EX["cut"], mid, EX["gap"])["ok"]: hi = mid
        else: lo = mid
    return hi


RE_BORDER = react_border()


def const_table():
    rows = [
        ("ゴールのはば", f"{K['GW']}m", "競技規則 第1条（ポストの内側どうし）"),
        ("ペナルティーエリア", f"ゴールラインから{K['PAD']}m", "競技規則 第1条"),
        ("ペナルティーマーク", f"ゴールから{K['PM']:.0f}m", "競技規則 第1条（ステージ4のゴール地点）"),
        ("ボール（5号）", f"周囲{CIRC_LO}〜{CIRC_HI}cm・重さ{W_LO}〜{W_HI}g", "競技規則 第2条（絵は見やすいよう大きくかいています）"),
        ("ダッシュの速さ", f"秒速{V_M:.2f}m（時速{V_M * 3.6:.1f}km）", f"小5男子の50m走の全国平均{T50_M:.2f}秒から計算"),
        ("光への反応時間", f"{RT_A}秒", "研究で測られた平均（実験モードのめやす線）"),
        ("ふつうのドリブルの速さ", f"秒速{K['VRUN']}m", "設定（めやす）"),
        ("足がとどくはんい", f"{K['REACH']}m", "設定（めやす）"),
        ("ディフェンダーの加速", f"毎秒{K['DA']}mずつ速くなる", "設定（めやす）"),
        ("ゲームの面のはば", f"{K['FW']:.0f}m", "設定（めやす）"),
    ]
    body = "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return ('<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>使った数字</th><th>出どころ</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>')


def stage_table():
    rows = ""
    for i, s in enumerate(STAGES):
        d = "・".join(f"反応{x['re']:.2f}秒／秒速{x['v']}m" for x in s["defs"]) or "なし（コーン6本）"
        rows += f"<tr><td><b>ステージ{i + 1}　{s['n']}</b></td><td>{s['L']:.0f}m</td><td>{d}</td><td>{s['par']:.0f}秒</td></tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>ステージ</th><th>長さ</th><th>ディフェンダー（設定）</th><th>目標タイム（設定）</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


FAQ = [
    ("ドリブルで相手をぬけるのは、なぜですか？",
     "人は、相手の動きを見てから自分が動き出すまでに、少し時間がかかります。これを反応時間といいます。"
     f"あなたが切り返したあと、相手が反応するまでのあいだにも、あなたは進んでいます。たとえば秒速{V_M:.2f}mで走っていて、相手の反応時間が{RT_A}秒なら、"
     f"そのあいだに約{V_M * RT_A:.1f}m進みます。この「先に進んだ分」が、相手の足がとどくはんいより大きければ、ぬけます。"),
    ("どうやって操作しますか？",
     "ゲームの面に指（またはマウス）をおいて、進みたい向きにすべらせます。長くすべらせるほど速く進みます。"
     "右下の「フェイント」で切り返し、「ダッシュ」をおしているあいだは速く走れます。パソコンでは、ゲームの面を一度クリックしてから、矢印キーで動き、スペースキーでフェイント、Shiftキーでダッシュです。"),
    ("タッチが大きいと、なぜ取られやすいのですか？",
     "ボールを強く前におし出すと、ボールは足もとから遠くはなれます。そのあいだは、向きを変えることも、ボールを守ることもできません。"
     "ディフェンダーがあなたより先にボールにとどくと、取られます。相手が近いときは小さいタッチ、前があいているときは大きいタッチ、と使い分けます。"),
    ("人の反応時間は、どのくらいですか？",
     f"18〜65歳の1,469人で、画面に出た光を見てボタンをおすまでの時間を測った研究では、平均{RT_A * 1000:.0f}ミリ秒（機器のおくれを引くと{RT_B * 1000:.0f}ミリ秒）でした。"
     f"陸上の短距離では、スタートの合図から{RT_FS}秒より早く動くと、フライングとされます。"
     "サッカーの1対1では、右か左かを見分けてから動くので、これより長くかかると考えられます。"),
    ("間合いは、近いほうがよいですか？ 遠いほうがよいですか？",
     "どちらでもありません。近すぎると、切り返しても相手の足がとどいてしまいます。遠すぎると、相手に動く時間をたっぷりあたえてしまいます。"
     f"このページの実験モードのはじめの条件（秒速{EX['speed']}m・切り返し{EX['cut']}°・反応{EX['react']}秒）では、"
     f"{GAP_OK[0]}m〜{GAP_OK[-1]}mの間合いで切り返すとぬけます。条件を変えると、このはんいも変わります。"),
    ("実在の選手やチームは出てきますか？",
     "出てきません。選手はみんな、このページ用にかいた絵です。実在の選手・チーム・大会の名前やマークは使っていません。"),
    ("このゲームは、どこまで正確ですか？",
     "ゴールや線の大きさ、ダッシュの速さ、反応時間のめやすは、出どころのある数字です。ただし、ディフェンダーの動き方、足がとどくはんい、ボールの止まりやすさ、得点のつけ方は、ゲーム用に決めた設定です。"
     "本当の試合では、体の向き、足の出し方、味方の動きなど、もっとたくさんのことが関係します。めやすとして楽しんでください。"),
]
REL = [("soccer-free-kick", "⚽", "曲がるフリーキック シミュレーター"), ("zenkoku-yuushou", "🏆", "全国大会で優勝するには何勝？"),
       ("reaction-test", "⏱️", "反応速度テスト"), ("kuruma-tomarenai", "🚗", "車は急に止まれない（停止距離）"),
       ("yakyu-kyusoku", "⚾", "球速→反応時間シミュレーター"), ("hansha-shinkei", "⚡", "反射神経テスト")]

QUIZ = [
    ("問1　秒速5mで走っている人は、0.2秒のあいだに何m進む？",
     "<b>1m</b>。道のり＝速さ×時間なので、5×0.2＝1（m）です。相手の反応が0.2秒おくれると、それだけで1m先に行けます。"),
    ("問2　反応時間が0.2秒のディフェンダーと、0.4秒のディフェンダー。ぬきやすいのはどちら？",
     f"<b>0.4秒のほう</b>。反応するまでのあいだに進めるきょりが2倍になります。秒速{V_M:.2f}mなら、0.2秒で{V_M * 0.2:.2f}m、0.4秒で{V_M * 0.4:.2f}mです。"),
    ("問3　相手のすぐ目の前（1mくらい）で切り返すと、取られやすいのはなぜ？",
     f"<b>相手の足がとどくから</b>。このページでは、足がとどくはんいを{K['REACH']}m（設定）としています。近すぎると、横にずれる前に足が出てきます。"),
    ("問4　ボールを大きくけり出すと速く進めるのに、相手が近いときは小さくさわるのはなぜ？",
     "<b>ボールが足もとからはなれると、向きを変えられず、相手が先にとどくから</b>。大きいタッチは、前があいているときに使います。"),
    ("問5　大人の試合で使うサッカーボール（5号）の周囲は、何cmくらい？",
     f"<b>{CIRC_LO}〜{CIRC_HI}cm</b>。重さは{W_LO}〜{W_HI}gです（サッカー競技規則 第2条）。小学生の8人制サッカーでは、ひと回り小さい4号球が基本です。"),
]

ARTICLE = f"""
<h2>このゲームのあそび方</h2>
<ol>
<li><b>ゲームの面に指をおいて、進みたい向きにすべらせます。</b>長くすべらせるほど速く進みます。指をはなすと、ボールを止めます。</li>
<li>ボールは足もとから少しはなれて転がり、追いつくたびに前へおし出します。<b>タッチの大きさ（小・中・大）</b>をえらべます。大きいほど速く進めますが、ボールが足もとからはなれるので取られやすくなります。</li>
<li><b>↩ フェイント</b>をおすと、いま進んでいる向きと反対へ、ななめ{K['CUT']}°に切り返します（{K['FCD']}秒に1回）。<b>💨 ダッシュ</b>は、おしているあいだ速く走れます（スタミナがへります）。</li>
<li>ディフェンダーより先に、ゴールの線（ステージ4はキーパーの前の円）までボールを運ぶとクリアです。ディフェンダーにボールをさわられるか、横の線から出るとやり直しです。</li>
<li>タイム・ぬいた人数・スコアが出ます。自己ベストは、この端末に保存されます。「🤖 お手本プレー」をおすと、自動で動くお手本を見られます。</li>
</ol>
{stage_table()}

<h2>なぜ、ぬけるの？　反応時間 × 速さ ＝ そのあいだに進むきょり</h2>
<p>人は、目で見てから体が動き出すまでに、少し時間がかかります。この時間を<b>反応時間</b>といいます。あなたが切り返したとき、ディフェンダーはすぐには動けません。反応時間のあいだは、前の動きを続けてしまいます。</p>
<p>そのあいだに、あなたが進むきょりは、算数の「速さ」の式で計算できます。</p>
<p style="text-align:center;font-weight:800;font-size:17px">進むきょり ＝ 速さ × 反応時間</p>
<p>たとえば、秒速{V_M:.2f}m（小学5年生の男子の50m走の平均の速さ）で走っていて、相手の反応時間が{RT_A}秒なら、{V_M:.2f}×{RT_A}＝約{V_M * RT_A:.2f}m。相手が動き出したときには、もう{V_M * RT_A:.1f}mほど先にいます。</p>
{react_dist_table()}
<p>速く走るほど、また、相手の反応がおそいほど、先に進めるきょりは長くなります。ゲームの中で、ディフェンダーの近くに出る白い点線の丸は、「ディフェンダーが見ているボールの位置（反応時間だけ前の位置）」です。切り返した直後は、丸が本当のボールからはなれるのが見えます。</p>

<h2>人の反応時間は、どのくらい？</h2>
<ul>
<li>18〜65歳の1,469人が、画面に出た光を見てすぐボタンをおす実験では、反応時間の平均は<b>{RT_A * 1000:.0f}ミリ秒</b>（{RT_A}秒）でした。パソコンなどの機器のおくれを引くと{RT_B * 1000:.0f}ミリ秒です。</li>
<li>陸上の短距離では、スタートの合図から<b>{RT_FS}秒</b>より早く動いた選手は、フライングとされます。世界大会の短距離選手の反応時間の中央値は、{RT_SP1}秒（2022年の大会）や{RT_SP2}秒（1999〜2014年の大会）と報告されています。</li>
<li>上の2つは、「光った（鳴った）らすぐ動く」という単純な反応です。サッカーの1対1では、相手が右に行くか左に行くかを見分けてから動くので、もっと長くかかると考えられます。このゲームのディフェンダーの反応時間（{STAGES[3]['defs'][2]['re']:.2f}〜{STAGES[1]['defs'][0]['re']:.2f}秒）は、ゲーム用の設定（めやす）です。</li>
</ul>

<h2>速さのめやす</h2>
<ul>
<li>小学5年生の50m走の全国平均は、男子<b>{T50_M:.2f}秒</b>（{N50_M:,}人）、女子<b>{T50_F:.2f}秒</b>（{N50_F:,}人）です。50mをこの時間で走る平均の速さは、男子で秒速{V_M:.2f}m（時速{V_M * 3.6:.1f}km）、女子で秒速{V_F:.2f}m（時速{V_F * 3.6:.1f}km）です。</li>
<li>ユース年代のサッカー選手の40m走を測った研究では、平均{T40_Y}秒でした。平均の速さは秒速{V_Y:.2f}m（時速{V_Y * 3.6:.1f}km）です。</li>
<li>このゲームの「ダッシュ」は秒速{V_M:.2f}m（小5男子の50m走の平均の速さ）、ふつうのドリブルは秒速{K['VRUN']}m（設定）です。ボールを運びながら走ると、何も持たずに走るよりおそくなるので、本当のドリブルはこれよりおそいことが多いです。</li>
</ul>

<h2>実験モードの計算のしかた</h2>
<p>実験モードでは、次のように単純にして計算しています。</p>
<ul>
<li>あなたは、ディフェンダーの正面から、決めた速さでまっすぐ向かってきます。ディフェンダーまでのきょりが<b>間合い</b>になったところで、決めた<b>角度</b>で切り返し、同じ速さで進みます。</li>
<li>ディフェンダーは、<b>反応時間</b>がすぎてから動き出します。止まったところから、毎秒{K['DA']}mずつ速くなり、最高で秒速{K['DV']:.2f}mになります（設定）。足は{K['REACH']}m先までとどきます（設定）。</li>
<li>あなたがディフェンダーの真横の線に着くまで、ずっと「足がとどくはんい」の外にいられたら、<b>ぬけた</b>とします。いちばん近づいたときの、はんいの外がわまでのきょりを「よゆう」としています。</li>
</ul>

<h3>反応時間を変えると</h3>
<p>速さ 秒速{EX['speed']}m・切り返し{EX['cut']}°・間合い{EX['gap']}mで、ディフェンダーの反応時間だけを変えた計算です。</p>
{one_table("react", REACT_VALS, "反応時間", lambda v: f"{v:g}秒")}
<p>この条件では、反応時間が約{RE_BORDER:.2f}秒より長いと、ぬけます。反応時間が長いほど、よゆうは大きくなります。</p>

<h3>間合い（切り返すときのきょり）を変えると</h3>
<p>速さ 秒速{EX['speed']}m・切り返し{EX['cut']}°・反応時間{EX['react']}秒で、間合いだけを変えた計算です。</p>
{one_table("gap", GAP_VALS, "間合い", lambda v: f"{v}m")}
<p>近すぎると足がとどき、遠すぎると相手に動く時間をあたえます。この条件では、{GAP_OK[0]}m〜{GAP_OK[-1]}mがちょうどよい間合いです。</p>

<h3>切り返しの角度を変えると</h3>
<p>速さ 秒速{EX['speed']}m・間合い{EX['gap']}m・反応時間{EX['react']}秒で、切り返しの角度だけを変えた計算です。角度は、まっすぐ前を0°として、どれだけ横に向きを変えるかです。</p>
{one_table("cut", CUT_VALS, "切り返しの角度", lambda v: f"{v}°")}
<p>角度が小さいと、横へのずれが足りずに取られます。角度を大きくすると横に大きくはずれますが、遠回りになるので、相手の横に着くまでの時間は長くなります（表の右から2番目）。ゴールへ早く行きたいなら、ぬける中でいちばん小さい角度がよい、ということです。この条件では{"・".join(str(c) + "°" for c in CUT_OK) if CUT_OK else "どの角度でも取られ"}{"でぬけます" if CUT_OK else "ます"}。</p>

<h3>自分の速さを変えると（緩急）</h3>
<p>切り返し{EX['cut']}°・間合い{EX['gap']}m・反応時間{EX['react']}秒で、切り返したあとの速さだけを変えた計算です。</p>
{one_table("speed", SPEED_VALS, "自分の速さ", lambda v: f"秒速{v:g}m")}
<p>切り返したあとに速いほど、ぬけやすくなります。ゆっくり近づいて、切り返したしゅんかんに一気に速くする。これが<b>緩急</b>（かんきゅう）です。ゲームでは、フェイントのすぐあとにダッシュをおすと、同じことができます。</p>

<h2>ドリブルのコツ 3つ</h2>
<ul>
<li><b>間合い</b>：近すぎず、遠すぎず。相手の足がとどくはんいの少し外で、しかけます。</li>
<li><b>緩急</b>：ずっと同じ速さでは、相手は合わせやすくなります。ゆっくりから、急に速く。</li>
<li><b>逆をとる</b>：右に行くと見せて、左へ。相手が動き出してから切り返すと、相手は反応時間のあいだ、反対がわに動き続けます。動いている体は急には止まれないので、もどるのにも時間がかかります。</li>
</ul>

<h2>学校の勉強とのつながり</h2>
<ul>
<li><b>小学5年の算数「速さ」</b>：道のり＝速さ×時間。「反応時間のあいだに進むきょり」は、この式そのものです。時速と秒速のなおし方（秒速×3.6＝時速）も使っています。</li>
<li><b>中学理科「運動」</b>：同じ速さでまっすぐ進む運動を、等速直線運動といいます。切り返したあとのあなたの動きは、これにあたります。動いている物がそのまま動き続けようとする性質を<b>慣性</b>（かんせい）といい、ディフェンダーが急に向きを変えられないのは、このためです。</li>
<li><b>中学理科・技術「速さが変わる運動」</b>：ディフェンダーは、止まったところから少しずつ速くなります。動き出してすぐは、あまり進めません。ここをつくのが、切り返しです。</li>
</ul>

<h2>ピッチとボールの大きさ</h2>
<p>大人の11人制サッカーのピッチは、たて（タッチライン）90〜120m、横（ゴールライン）45〜90mです。国際試合では、たて100〜110m、横64〜75mと決まっています。ゴールは、はば{K['GW']}m・高さ2.44m。ペナルティーエリアはゴールラインから{K['PAD']}m、ペナルティーマークはゴールから{K['PM']:.0f}m、センターサークルの半径は{K['CR']}mです。ステージ4のゴール前の線は、この数字でかいています。</p>
<p>ボール（5号）は、周囲{CIRC_LO}〜{CIRC_HI}cm、重さ{W_LO}〜{W_HI}gです。周囲69cmのボールの半径は約{K['BALLR'] * 100:.0f}cm。画面では、見やすいように、選手とボールを本当より大きくかいています。</p>
<p>小学生の8人制サッカーでは、ピッチは68m×50m、ゴールは5m×2.15mがすすめられていて、ボールは4号球が基本です。</p>

<h2>使った数字</h2>
{const_table()}

<h2>たしかめクイズ</h2>
<div class="sd-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このゲームで単純にしていること（めやす）</h2>
<ul>
<li>ディフェンダーは、「反応時間だけ前に見たボールの位置と速さ」から、ボールが行きそうな場所を予想して動きます。体の向きや足の出し方は計算していません。</li>
<li>ディフェンダーの反応時間・速さ・加速・足がとどくはんい（{K['REACH']}m）は、ゲーム用の設定です。本物の選手を測った数字ではありません。</li>
<li>ボールは、けり出したあと、毎秒{K['BDEC']}mずつおそくなるとしています（設定）。芝の長さやぬれ方によるちがい、ボールのはね方は計算していません。</li>
<li>フェイントは、ななめ{K['CUT']}°への切り返しだけです。またぎ・引き技などの細かい足技は入れていません。</li>
<li>ゲームの面のはば（{K['FW']:.0f}m）、コーンのならべ方、ステージの長さ、目標タイム、得点のつけ方は、このページで決めた設定です。</li>
<li>実験モードは、ゲームより単純な計算です（あなたは同じ速さでまっすぐ、ディフェンダーは止まったところから最短で向かう）。ゲームのディフェンダーは近づいてくるので、ゲームのほうがむずかしくなります。</li>
<li>ステージ4の最後のシュートは、クリアのごほうびの絵です。キーパーとの勝負は計算していません。</li>
</ul>

<h2>まとめ：ぬけるのは、相手が反応するまでに先へ進めるから</h2>
<p>相手が反応するまでのあいだに進むきょりは、速さ×反応時間。これが相手の足がとどくはんいをこえると、ぬけます。間合い・緩急・逆をとる、の3つは、どれもこの「先に進む分」を大きくする工夫です。上の実験モードで境目をさがしてから、ゲームでためしてみましょう。</p>
"""

REFS = [
    "国際サッカー評議会（IFAB）“Laws of the Game 2026/27” Law 1 The Field of Play https://www.theifab.com/laws/latest/the-field-of-play/ （タッチライン90〜120m・ゴールライン45〜90m、国際試合は100〜110m・64〜75m。ゴール：ポストの内側どうし7.32m・バーの下まで2.44m。ペナルティーエリア16.5m、ペナルティーマーク11m、センターサークルの半径9.15m）",
    "IFAB “Laws of the Game 2026/27” Law 2 The Ball https://www.theifab.com/laws/latest/the-ball/ （ボール：周囲68〜70cm、重さ410〜450g）。日本語版は、日本サッカー協会（JFA）「サッカー競技規則」https://www.jfa.jp/laws/",
    "日本サッカー協会「8人制サッカーをしよう！」https://www.jfa.jp/youth_development/players_first/pdf/8system.pdf （ピッチは68×50mを推奨、ゴールは少年用ゴール5m×2.15mを推奨、ボールは4号球を基本）",
    f"スポーツ庁「令和6年度 全国体力・運動能力、運動習慣等調査 報告書」第2章 基礎集計（小学校）https://www.mext.go.jp/sports/content/20241217-spt_sseisaku02-000039139_07.pdf （小学5年生の50m走 全国集計：男子{T50_M:.2f}秒・{N50_M:,}人、女子{T50_F:.2f}秒・{N50_F:,}人。秒速は、50m÷タイムでこのページが計算）",
    "Woods, D. L., Wyma, J. M., Yund, E. W., Herron, T. J. & Reed, B. (2015) “Factors influencing the latency of simple reaction time”, Frontiers in Human Neuroscience 9: 131 https://www.frontiersin.org/journals/human-neuroscience/articles/10.3389/fnhum.2015.00131/full （18〜65歳 1,469人の単純反応時間の平均 231ミリ秒、機器のおくれを引くと213ミリ秒）",
    "Fiore, O., Schifano, E. D. & Yan, J. (2025) “On Devon Allen’s Disqualification at the 2022 World Track and Field Championships”, arXiv:2506.11460 https://arxiv.org/abs/2506.11460 （短距離のスタートで0.1秒より早い反応は失格とするきまり。世界大会の反応時間の中央値：2022年0.129秒、1999〜2014年のデータで0.156秒）",
    "Olsen, J. D., Rognhaug, H. R., Kvamme, D., Støren, Ø. & Støa, E. M. (2023) “MAS and MANS Predicts Repeated Sprint Ability in Youth Soccer Players”, International Journal of Exercise Science 16(6): 846–854 https://pmc.ncbi.nlm.nih.gov/articles/PMC10449321/ （ユース年代のサッカー選手の40m走 5.94±0.28秒。秒速は、40m÷タイムでこのページが計算）",
    "ディフェンダーの反応時間・速さ・加速・足がとどくはんい、ふつうのドリブルの速さ、ボールのおそくなり方、タッチの大きさ、フェイントの角度、スタミナ、ゲームの面のはば、コーンのならべ方、ステージの長さ、目標タイム、得点のつけ方は、このページでゲーム用に決めた設定（めやす）です。「1対1では単純な反応より長くかかる」という説明は、数字の出どころをたしかめたものではなく、考え方のめやすです。",
]

STAGE = r"""
<style>
.panel h2.sd-h{margin:24px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.sd-h:first-child{margin-top:0}
#sdWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #0f172a;background:#0b3d20;margin-top:10px}
#sdMain{display:block;width:100%;aspect-ratio:16/11;touch-action:none;cursor:grab;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;outline:none}
#sdMain:focus-visible{box-shadow:0 0 0 3px #facc15 inset}
.sd-pad{position:absolute;right:10px;bottom:10px;display:flex;gap:10px;align-items:flex-end}
.sd-pad button{width:72px;height:72px;border-radius:50%;border:2px solid rgba(255,255,255,.75);background:rgba(15,23,42,.62);color:#fff;font:inherit;font-size:24px;font-weight:800;line-height:1.1;cursor:pointer;touch-action:none;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:0}
.sd-pad button small{display:block;font-size:10.5px;font-weight:800;letter-spacing:0}
.sd-pad button.on{background:rgba(250,204,21,.9);color:#1f2937;border-color:#fff}
.sd-pad button.cd{opacity:.45}
.sd-top{position:absolute;right:8px;top:8px;display:flex;gap:6px}
.sd-top button{border:0;border-radius:999px;background:rgba(15,23,42,.8);color:#fff;font:inherit;font-weight:800;font-size:12.5px;padding:8px 12px;cursor:pointer;min-height:38px;box-shadow:0 0 0 1px rgba(148,163,184,.35) inset}
.sd-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.sd-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.sd-ctrl .btn{width:auto;padding:11px 16px;min-height:44px}
.sd-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.sd-chips button,.sd-chips label{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px;display:inline-flex;align-items:center;gap:6px}
.sd-chips button.on{background:#ecfdf5;border-color:#16a34a;color:#14532d}
.sd-chips label input{accent-color:#16a34a;width:16px;height:16px;margin:0}
.sd-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;align-self:center}
.sd-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:10px}
.sd-sum div{background:#ecfdf5;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.sd-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.sd-sum b{display:block;font-size:19px;color:#14532d;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.sd-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.sd-note{font-size:13.5px;color:var(--ink);background:#ecfdf5;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7}
.sd-sl{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px 18px;margin-top:8px}
.sd-sl div{min-width:0}
.sd-sl label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:13px}
.sd-sl label b{font-size:13.5px;color:#15803d;font-variant-numeric:tabular-nums;text-align:right;overflow-wrap:anywhere}
.sd-sl input[type=range]{width:100%;height:32px;accent-color:#16a34a}
.sd-ex{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin-top:10px}
.sd-ex figure{margin:0;min-width:0}
.sd-ex figcaption{font-size:12.5px;color:var(--ink-2);margin-top:6px;line-height:1.6}
#sdEx,#sdMap{display:block;width:100%;aspect-ratio:1/1;border-radius:14px;background:#0f3d24;touch-action:pan-y}
#sdMap{background:#0f172a;cursor:crosshair}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:560px}
.sd-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.sd-quiz summary{cursor:pointer;font-weight:700}
.sd-quiz p{margin:8px 0 2px}
@media (max-width:760px){.sd-sum{grid-template-columns:repeat(2,minmax(0,1fr))}.sd-ex{grid-template-columns:1fr}}
@media (max-width:640px){#sdMain{aspect-ratio:4/5}.sd-sl{grid-template-columns:1fr}.sd-ctrl .btn{padding:11px 13px}.sd-sum b{font-size:17px}.sd-pad{position:static;display:grid;grid-template-columns:1fr 1fr;gap:8px;padding:8px}.sd-pad button{width:auto;height:58px;border-radius:14px;flex-direction:row;gap:8px;font-size:22px;background:rgba(15,23,42,.8)}.sd-pad button small{font-size:14px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="sd-h">① ドリブルでぬいて、ゴール前へ</h2>
    <div class="sd-chips" id="sdStage"><span class="sd-lab">ステージ</span></div>
    <div id="sdWrap">
      <canvas id="sdMain" tabindex="0" aria-label="上から見たサッカーのピッチ。青い選手がボールをドリブルし、赤いディフェンダーが追ってきます"></canvas>
      <div class="sd-top"><button type="button" id="sdSound" aria-pressed="false">🔇 音 オフ</button></div>
      <div class="sd-pad">
        <button type="button" id="sdFeint" aria-label="フェイント（切り返し）">↩<small>フェイント</small></button>
        <button type="button" id="sdDash" aria-label="ダッシュ（おしているあいだ）">💨<small>ダッシュ</small></button>
      </div>
    </div>
    <p class="sd-hint">👆 ゲームの面に<b>指をおいて、進みたい向きにすべらせる</b>と動きます（長くすべらせるほど速い）。面の上で指を動かしても、ページは動きません。ページを送るときは、面の外をさわってください。パソコンは、面を一度クリックしてから<b>矢印キー</b>・<b>スペース</b>（フェイント）・<b>Shift</b>（ダッシュ）。</p>
    <div class="sd-sum">
      <div><span>タイム</span><b id="rTime">0.0秒</b><small id="rTimeS">目標 —</small></div>
      <div><span>ぬいた人数</span><b id="rBeat">0人</b><small id="rBeatS">このステージ</small></div>
      <div><span>スコア</span><b id="rScore">0点</b><small id="rScoreS">4ステージの合計</small></div>
      <div><span>自己ベスト</span><b id="rBest">—</b><small id="rBestS">この端末に保存</small></div>
    </div>
    <p class="sd-note" id="sdNote" aria-live="polite"></p>
    <div class="sd-ctrl">
      <button class="btn btn-primary" id="sdNext" type="button">▶ 次のステージへ</button>
      <button class="btn btn-ghost" id="sdRetry" type="button">↺ やりなおす</button>
      <button class="btn btn-ghost" id="sdAuto" type="button">🤖 お手本プレー</button>
    </div>
    <div class="sd-chips" id="sdTouch"><span class="sd-lab">タッチの大きさ</span><button type="button" data-k="0">小（取られにくい）</button><button type="button" data-k="1">中</button><button type="button" data-k="2">大（速い）</button></div>
    <div class="sd-chips">
      <span class="sd-lab">設定</span>
      <label><input type="checkbox" id="oGhost" checked>相手が見ている位置を出す</label>
      <label><input type="checkbox" id="oSlow" checked>ぬいたしゅんかんをスローに</label>
    </div>

    <h2 class="sd-h">② 実験モード：なぜ、ぬけるの？</h2>
    <p class="sd-hint" style="margin-top:0">4つの数字を変えて、<b>ぬける／取られるの境目</b>をさがしましょう。黄色い線は「相手が反応するまでに、あなたが進むきょり（速さ×反応時間）」です。</p>
    <div class="sd-sl">
      <div><label for="xCut"><span>↪ 切り返しの角度</span><b id="vCut"></b></label><input type="range" id="xCut" min="5" max="80" step="1" value="40"></div>
      <div><label for="xSpeed"><span>💨 自分の速さ</span><b id="vSpeed"></b></label><input type="range" id="xSpeed" min="2" max="9" step="0.1" value="5.3"></div>
      <div><label for="xReact"><span>⏱ 相手の反応時間</span><b id="vReact"></b></label><input type="range" id="xReact" min="0.1" max="0.6" step="0.01" value="0.23"></div>
      <div><label for="xGap"><span>📏 間合い（きょり）</span><b id="vGap"></b></label><input type="range" id="xGap" min="1" max="8" step="0.1" value="5.5"></div>
    </div>
    <div class="sd-sum">
      <div><span>結果</span><b id="eRes">—</b><small id="eResS"></small></div>
      <div><span>反応までに進むきょり</span><b id="eRd">—</b><small id="eRdS">速さ×反応時間</small></div>
      <div><span>横にずれるきょり</span><b id="eLat">—</b><small>相手の横に着いたとき</small></div>
      <div><span>相手が動けた時間</span><b id="eMv">—</b><small id="eMvS"></small></div>
    </div>
    <div class="sd-ex">
      <figure><canvas id="sdEx" aria-label="上から見た図。切り返したあとの自分の道すじと、ディフェンダーの足がとどくはんい"></canvas>
        <figcaption>青＝あなた、赤＝ディフェンダー。赤い円は「いま足がとどくはんい」。黄色い線は、相手が反応するまでに進むきょり。<span class="sd-chips" style="display:inline-flex;margin:0"><button type="button" id="xPlay">▶ もう一度動かす</button></span></figcaption></figure>
      <figure><canvas id="sdMap" aria-label="間合いと切り返しの角度ごとの、ぬける・取られるの地図"></canvas>
        <figcaption>横＝間合い、たて＝切り返しの角度。<b style="color:#15803d">緑＝ぬける</b>、<b style="color:#b91c1c">赤＝取られる</b>。白い丸がいまの設定。図をタップすると、その場所に動きます。</figcaption></figure>
    </div>
    <p class="sd-note" id="exNote"></p>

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
  const K = __CONST__, ST = __STAGES__;
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const rad = d => d * Math.PI / 180;
  const r3 = v => Math.round(v * 1000) / 1000;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  const calm = () => !!(MQ && MQ.matches);
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  const HZ = 120, DT = 1 / HZ, HW = K.FW / 2;

  // ---------- 実験モードの計算（反応時間×速さ） ----------
  function defMoved(u) { if (u <= 0) return 0; const ta = K.DV / K.DA; return u < ta ? .5 * K.DA * u * u : .5 * K.DA * ta * ta + K.DV * (u - ta); }
  function duel(o, n) {
    const sp = +o.speed, th = rad(+o.cutAngle), re = +o.react, gap = +o.gap, s = Math.sin(th), c = Math.cos(th), T = gap / (sp * c);
    n = n || Math.max(1, Math.ceil(T * 400));
    let margin = Infinity, tm = 0;
    for (let i = 0; i <= n; i++) { const t = T * i / n, m = Math.hypot(sp * t * s, sp * t * c - gap) - K.REACH - defMoved(t - re); if (m < margin) { margin = m; tm = t; } }
    return { pass: margin > 0, margin: r3(margin), T: r3(T), tMin: r3(tm), lateral: r3(gap * Math.tan(th)), reactDist: r3(sp * re), defTime: r3(Math.max(0, T - re)), defMoved: r3(defMoved(T - re)) };
  }

  // ---------- ゲームの状態 ----------
  const g = { mode: 'ready', stage: 0, t: 0, time: 0, p: null, b: null, defs: [], cones: [], beat: 0, lost: 0, hits: 0, miss: 0, touches: 0,
    touch: 1, dash: false, dashing: false, stam: 1, tired: false, fcd: 0, lock: 0, lx: 0, ly: 1, feintT: -9, hist: [], camY: 0, banner: null, shake: 0, slow: 0,
    auto: false, aSide: 0, aDef: null, aTry: 0, sound: false, ghost: true, optSlow: true, sc: [null, null, null, null], last: null, shot: null, msg: '', why: '',
    best: { score: 0, time: 0, st: [0, 0, 0, 0] }, keeper: { x: 0, dive: 0 }, net: 0, runPh: 0 };
  const PT = [], CF = [], TRAIL = [];
  const inp = { id: null, sx: 0, sy: 0, cx: 0, cy: 0, keys: {}, syn: null };
  const LSK = 'shimulabo_soccer_dribble_v1';
  try { const b = JSON.parse(localStorage.getItem(LSK) || 'null'); if (b && typeof b === 'object') { g.best.score = +b.score || 0; g.best.time = +b.time || 0; if (Array.isArray(b.st)) g.best.st = [0, 1, 2, 3].map(i => +b.st[i] || 0); } } catch (_) {}
  const saveBest = () => { try { localStorage.setItem(LSK, JSON.stringify(g.best)); } catch (_) {} };

  // ---------- 音（はじめはオフ） ----------
  let AC = null;
  function beep(f, d, type, vol) {
    if (!g.sound) return;
    try {
      AC = AC || new (window.AudioContext || window.webkitAudioContext)();
      const o = AC.createOscillator(), a = AC.createGain(), t = AC.currentTime;
      o.type = type || 'sine'; o.frequency.setValueAtTime(f, t); a.gain.setValueAtTime(vol || .05, t); a.gain.exponentialRampToValueAtTime(.0001, t + d);
      o.connect(a); a.connect(AC.destination); o.start(t); o.stop(t + d);
    } catch (_) {}
  }

  function reset(n, keepAuto) {
    const s = ST[n]; g.stage = n; g.mode = 'ready'; g.t = 0; g.time = 0; g.beat = 0; g.hits = 0; g.miss = 0; g.touches = 0;
    g.p = { x: 0, y: 1.5, vx: 0, vy: 0, face: 0 }; g.b = { x: 0, y: 2.05, vx: 0, vy: 0, roll: 0 };
    g.defs = s.defs.map(d => ({ x: d.x, y: d.y, hx: d.x, hy: d.y, vx: 0, vy: 0, v: d.v, re: d.re, st: 'wait', bt: 0, face: Math.PI, alert: 0, ph: Math.random() * 6 }));
    g.cones = s.cones.map(c => ({ x: c[0], y: c[1], side: c[2], done: false, fall: 0, ok: 0 }));
    g.stam = 1; g.tired = false; g.fcd = 0; g.lock = 0; g.fq = 0; g.aCut = false; g.hist.length = 0; g.banner = null; g.shake = 0; g.slow = 0; g.shot = null; g.net = 0; g.keeper.dive = 0;
    g.aSide = 0; g.aDef = null; if (!keepAuto) { g.auto = false; g.aTry = 0; }
    g.camY = 0; PT.length = 0; TRAIL.length = 0; CF.length = 0; g.why = '';
    ui();
  }
  const total = () => g.sc.reduce((a, v) => a + (v || 0), 0);
  const allDone = () => g.sc.every(v => v != null);

  // ---------- 入力 ----------
  function getInput() {
    if (g.auto) return autoInput();
    if (g.lock > 0) return { x: g.lx, y: g.ly, m: 1 };
    if (inp.syn) return inp.syn;
    const k = inp.keys; let kx = (k.ArrowRight || k.d ? 1 : 0) - (k.ArrowLeft || k.a ? 1 : 0), ky = (k.ArrowUp || k.w ? 1 : 0) - (k.ArrowDown || k.s ? 1 : 0);
    if (kx || ky) { const l = Math.hypot(kx, ky); return { x: kx / l, y: ky / l, m: 1 }; }
    if (inp.id !== null) { const dx = inp.cx - inp.sx, dy = inp.cy - inp.sy, l = Math.hypot(dx, dy); if (l > 5) return { x: dx / l, y: -dy / l, m: clamp(l / 36, .25, 1) }; }
    return { x: 0, y: 0, m: 0 };
  }
  function nearestDef(all) { let best = null, bd = 1e9; for (const d of g.defs) { if (!all && (d.st === 'out' || d.st === 'beaten' || d.y < g.b.y - .5)) continue; const q = Math.hypot(d.x - g.b.x, d.y - g.b.y); if (q < bd) { bd = q; best = d; } } return best ? { d: best, dist: bd } : null; }
  const AP = { bait: 55, after: 30, fd: 3.0 };   // お手本プレーの動き方（設定）
  function autoInput() {
    if (g.lock > 0) return { x: g.lx, y: g.ly, m: 1 };
    const s = ST[g.stage], p = g.p; let tx = 0, ty = s.goal ? s.L - K.PM : s.L + 3; g.dash = false;
    const c = g.cones.find(c => !c.done);
    if (c) { tx = c.x + c.side * 1.4; ty = c.y + .3; if ((g.b.x - c.x) * c.side < .5 && c.y - g.b.y < 1.6) ty = p.y; }
    let dx = tx - p.x, dy = ty - p.y;
    const nd = nearestDef(false);
    if (nd && nd.dist < 8) {
      const d = nd.d;
      if (g.aDef !== d) { g.aDef = d; g.aCut = false; g.aSide = d.x > p.x ? -1 : 1; if (g.aTry % 2) g.aSide = -g.aSide; if (p.x * g.aSide > HW - 6) g.aSide = -g.aSide; }
      const fd = AP.fd - .3 * (g.aTry % 3);
      if (!g.aCut && nd.dist < fd && g.fcd <= 0) { p.vx = g.aSide * Math.max(1, Math.abs(p.vx)); feint(); g.aCut = true; g.aSide = -g.aSide; }
      const ang = rad(g.aCut ? AP.after : AP.bait); dx = g.aSide * Math.sin(ang); dy = Math.cos(ang); g.dash = g.aCut;
      if (p.x * g.aSide > HW - 2) dx = 0;
    } else if (!c) { g.dash = g.stam > .5 && !nd; if (Math.abs(p.x) > 5) dx = -p.x * .4; }
    const l = Math.hypot(dx, dy) || 1; return { x: dx / l, y: dy / l, m: 1 };
  }
  function feint() {
    if (g.mode !== 'play' || g.fcd > 0) return false;
    const p = g.p, b = g.b; if (Math.hypot(p.x - b.x, p.y - b.y) > 1.1) { g.fq = .7; return false; }
    g.fq = 0;
    let sx = Math.abs(p.vx) > .5 ? Math.sign(p.vx) : 0;
    if (!sx) { const nd = nearestDef(false); sx = nd ? (nd.d.x >= p.x ? 1 : -1) : 1; }
    const a = rad(K.CUT), nx = -sx * Math.sin(a), ny = Math.cos(a), sp = Math.max(Math.hypot(p.vx, p.vy), K.VRUN * .9);
    p.vx = nx * sp; p.vy = ny * sp; b.x = p.x + nx * .5; b.y = p.y + ny * .5; b.vx = nx * (sp + K.TEXT[0]); b.vy = ny * (sp + K.TEXT[0]);
    g.lock = K.FLOCK; g.lx = nx; g.ly = ny; g.fcd = K.FCD; g.feintT = g.t;
    dust(p.x, p.y, 9, '#e7f7d0'); pop(p.x, p.y + 1, '切り返し！', '#fde047'); beep(520, .09, 'triangle');
    return true;
  }

  // ---------- 1コマ進める ----------
  function tick(dt) {
    g.t += dt; fxStep(dt);
    if (g.banner) g.banner.t += dt;
    if (g.mode === 'shot') { shotStep(dt); return; }
    if (g.mode === 'lost') { g.wait -= dt; for (const d of g.defs) { d.vx *= .9; d.vy *= .9; } if (g.wait <= 0) { reset(g.stage, true); if (g.auto) g.aTry++; } return; }
    if (g.mode === 'clear' || g.mode === 'all') { g.b.vx *= .94; g.b.vy *= .94; return; }
    const s = ST[g.stage], p = g.p, b = g.b, I = getInput();
    if (g.mode === 'ready') { if (I.m > .1) { g.mode = 'play'; g.banner = null; beep(660, .08); ui(); } else return; }
    g.time += dt; g.fcd = Math.max(0, g.fcd - dt); g.lock = Math.max(0, g.lock - dt);
    if (g.fq > 0) { g.fq -= dt; feint(); }
    // スタミナとダッシュ
    const wantDash = g.dash && I.m > .1 && !g.tired;
    g.dashing = wantDash;
    if (wantDash) { g.stam -= dt / K.STAM_USE; if (g.stam <= 0) { g.stam = 0; g.tired = true; } } else { g.stam = Math.min(1, g.stam + dt / K.STAM_REC); if (g.stam > .35) g.tired = false; }
    const tk = g.auto ? (g.cones.length ? 0 : Math.min(g.touch, 1)) : g.touch, vmax = (wantDash ? K.VDASH : K.VRUN) * K.TSPD[tk];
    // 選手：ボールが足もとからはなれていたら、まずボールへ
    let pb = Math.hypot(b.x - p.x, b.y - p.y), wx, wy;
    if (pb > K.RT) { const f = (I.m > .1 ? vmax : K.VRUN * .7) / pb; wx = (b.x - p.x) * f; wy = (b.y - p.y) * f; }
    else { wx = I.x * vmax * I.m; wy = I.y * vmax * I.m; }
    let ax = wx - p.vx, ay = wy - p.vy; const al = Math.hypot(ax, ay), amax = K.PACC * dt;
    if (al > amax) { ax *= amax / al; ay *= amax / al; }
    p.vx += ax; p.vy += ay; p.x += p.vx * dt; p.y += p.vy * dt;
    p.x = clamp(p.x, -HW - 1, HW + 1); p.y = Math.max(-1.5, p.y);
    const ps = Math.hypot(p.vx, p.vy); if (ps > .3) p.face = Math.atan2(p.vx, p.vy); g.runPh += ps * dt * 2.6;
    // タッチ（追いつくたびに前へおし出す）
    pb = Math.hypot(b.x - p.x, b.y - p.y);
    if (pb <= K.RT) {
      if (I.m < .1) { const k = Math.exp(-9 * dt); b.vx *= k; b.vy *= k; }
      else {
        const along = b.vx * I.x + b.vy * I.y;
        if (along < ps * .92 || along < 1) {
          const u = Math.max(ps, 1.6) + K.TEXT[tk] * (wantDash ? 1.2 : 1) * I.m;
          b.vx = I.x * u; b.vy = I.y * u; g.touches++; dust(b.x, b.y, 3, '#d9f99d'); beep(240, .04, 'square', .025);
        }
      }
    }
    const bs = Math.hypot(b.vx, b.vy);
    if (bs > 0) { const ns = Math.max(0, bs - K.BDEC * dt); b.vx *= ns / bs; b.vy *= ns / bs; }
    const by0 = b.y; b.x += b.vx * dt; b.y += b.vy * dt; b.roll += bs * dt; if (b.y < -1.5) { b.y = -1.5; b.vy = 0; }
    g.hist.push([b.x, b.y, b.vx, b.vy]); if (g.hist.length > HZ * 1.5) g.hist.shift();
    if (bs > 1 && (g.hist.length & 3) === 0) { TRAIL.push([b.x, b.y, 0]); if (TRAIL.length > 26) TRAIL.shift(); }
    if (wantDash && !calm() && Math.random() < .5) PT.push({ x: p.x + (Math.random() - .5) * .8, y: p.y, vx: -p.vx * .4, vy: -p.vy * .4, life: .28, max: .28, type: 'line', col: '#ffffff' });

    // コーン
    for (const c of g.cones) {
      if (!c.fall && (Math.hypot(b.x - c.x, b.y - c.y) < .3 || Math.hypot(p.x - c.x, p.y - c.y) < .36)) { c.fall = .01; g.hits++; g.time += K.CONE_PEN; pop(c.x, c.y + .8, '+' + K.CONE_PEN + '秒', '#fca5a5'); beep(150, .12, 'sawtooth', .04); if (!calm()) g.shake = .18; }
      if (!c.done && by0 < c.y && b.y >= c.y) {
        c.done = true;
        if ((b.x - c.x) * c.side < .15) { g.miss++; g.time += K.MISS_PEN; c.ok = -1; pop(c.x, c.y + .8, '反対がわ！ +' + K.MISS_PEN + '秒', '#fca5a5'); beep(150, .12, 'sawtooth', .04); }
        else { c.ok = 1; pop(c.x + c.side * 1.2, c.y + .4, 'OK', '#bbf7d0'); beep(880, .05); }
      }
    }
    // ディフェンダー
    for (const d of g.defs) defStep(d, dt);
    if (g.mode !== 'play') return;
    // 線から出た
    if (Math.abs(b.x) > HW) { lose('ボールが横の線から出た'); return; }
    // ゴール
    if (s.goal ? Math.hypot(b.x, b.y - (s.L - K.PM)) < K.ZONE : b.y >= s.L) clear();
  }
  function seen(re) { const h = g.hist; return h[Math.max(0, h.length - 1 - Math.round(re * HZ))]; }
  function defStep(d, dt) {
    const b = g.b, p = g.p; d.alert = Math.max(0, d.alert - dt);
    const sp0 = Math.hypot(d.vx, d.vy); d.ph += sp0 * dt * 2.6;
    if (d.st === 'out') { d.vx *= Math.exp(-4 * dt); d.vy *= Math.exp(-4 * dt); d.x += d.vx * dt; d.y += d.vy * dt; return; }
    const sv = seen(d.re); if (!sv) return;
    d.sx = sv[0]; d.sy = sv[1];
    if (d.st === 'wait') { if (sv[1] > d.y - K.AWARE) { d.st = 'jockey'; d.alert = .7; } else return; }
    let tx, ty, sp, jk = false;
    if (d.st === 'beaten') { tx = sv[0]; ty = sv[1]; sp = d.v * K.CHASE; d.bt += dt; if (d.bt > K.GIVEUP) d.st = 'out'; }
    else {
      const d0 = Math.hypot(sv[0] - d.x, sv[1] - d.y), lead = d.re + Math.min(.4, .45 * d0 / d.v);
      const lx = clamp(sv[0] + sv[2] * lead, -HW, HW), ly = sv[1] + sv[3] * lead, dl = Math.hypot(lx - d.x, ly - d.y);
      if (d0 > K.LUNGE) { jk = true; tx = lx; ty = ly + K.KEEP; sp = d.v * K.JOCK; } else { tx = lx; ty = ly; sp = d.v; }
    }
    let dx = tx - d.x, dy = ty - d.y; const L = Math.hypot(dx, dy) || 1, f = Math.min(1, L / .4);
    let wx = dx / L * sp * f, wy = dy / L * sp * f;
    if (jk) { wx = clamp(dx / .5, -1, 1) * sp; wy = clamp(dy / 1.5, -1, 1) * K.ADV; }   // 待つとき：横は合わせる、前後はじりじり
    let ax = wx - d.vx, ay = wy - d.vy; const al = Math.hypot(ax, ay), amax = K.DA * dt;
    if (al > amax) { ax *= amax / al; ay *= amax / al; }
    d.vx += ax; d.vy += ay; d.x += d.vx * dt; d.y += d.vy * dt;
    const fx = b.x - d.x, fy = b.y - d.y; d.face = Math.atan2(fx, fy);
    // 体がぶつかったら少しおし返す
    const pd = Math.hypot(p.x - d.x, p.y - d.y); if (pd < .75 && pd > 1e-6) { const k = (.75 - pd) / pd; p.x += (p.x - d.x) * k * .5; p.y += (p.y - d.y) * k * .5; p.vx *= .9; p.vy *= .9; }
    if (g.mode !== 'play') return;
    // ボールを取る：足がとどくはんいで、選手より先にボールにさわれたとき
    const db = Math.hypot(fx, fy), pb = Math.hypot(b.x - p.x, b.y - p.y);
    if (db < K.STEAL0 || (db < K.REACH && db < pb - .1)) { d.alert = 1; lose('ディフェンダーにボールを取られた', d); return; }
    if (d.st === 'jockey' && b.y > d.y + K.PASSY && p.y > d.y) {
      d.st = 'beaten'; g.beat++; pop(d.x, d.y + 1.2, g.beat + '人ぬいた！', '#fde047', 1.3); beep(990, .12, 'triangle'); beep(1320, .18, 'triangle');
      if (g.optSlow && !calm() && !g.auto) g.slow = .5; ui();
    }
  }
  function lose(why, d) {
    g.mode = 'lost'; g.wait = 1.5; g.lost++; g.why = why; g.banner = { text: '取られた…', sub: why + '。もう一度！', t: 0, col: '#fecaca' };
    if (why.indexOf('線') >= 0) g.banner.text = 'ラインアウト';
    if (d) { g.b.vx = d.vx * 1.2; g.b.vy = -3; }
    if (!calm()) g.shake = .35; beep(130, .25, 'sawtooth', .05); ui();
  }
  function stageScore() { const s = ST[g.stage]; return Math.max(0, K.SC_CLEAR + g.beat * K.SC_BEAT + Math.max(0, Math.round((s.par - g.time) * K.SC_T)) - g.lost * K.SC_LOST); }
  function clear() {
    const s = ST[g.stage];
    if (s.goal && !g.shot) { g.mode = 'shot'; const side = g.keeper.x > 0 ? -1 : 1; g.shot = { t: 0, x0: g.b.x, y0: g.b.y, x1: side * 2.6, y1: s.L + 1.1, side }; g.keeper.dive = -side; beep(300, .1, 'square', .05); return; }
    finishStage();
  }
  function finishStage() {
    const n = g.stage, sc = stageScore(); g.sc[n] = sc; g.last = { stage: n, time: r3(g.time), beat: g.beat, score: sc, lost: g.lost, hits: g.hits, miss: g.miss, touches: g.touches };
    if (!g.best.st[n] || g.time < g.best.st[n]) g.best.st[n] = r3(g.time);
    const fin = n === ST.length - 1 && allDone();
    g.mode = fin ? 'all' : 'clear'; g.lost = 0;
    if (allDone() && total() > g.best.score) { g.best.score = total(); }
    saveBest();
    g.banner = { text: fin ? '全ステージ クリア！' : 'クリア！', sub: g.time.toFixed(1) + '秒・' + g.beat + '人ぬき・' + sc + '点', t: 0, col: '#fef08a' };
    confetti(fin ? 140 : 70); beep(784, .12); setTimeout(() => beep(1047, .2), 120); ui();
  }
  function shotStep(dt) {
    const S = g.shot, s = ST[g.stage]; S.t += dt; const u = clamp(S.t / .55, 0, 1);
    g.b.x = lerp(S.x0, S.x1, u); g.b.y = lerp(S.y0, S.y1, u); g.b.roll += 14 * dt; g.b.vx = 0; g.b.vy = 0;
    if (u >= 1 && !S.in) { S.in = true; g.net = 1; beep(200, .2, 'triangle', .06); if (!calm()) g.shake = .25; }
    if (S.t > 1.0) finishStage();
  }

  // ---------- 演出 ----------
  function dust(x, y, n, col) { if (calm()) n = Math.min(n, 2); for (let i = 0; i < n; i++) { const a = Math.random() * 6.283, v = .6 + Math.random() * 1.6; PT.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, life: .45, max: .45, type: 'dust', col }); } }
  function pop(x, y, txt, col, sz) { PT.push({ x, y, vx: 0, vy: 1.1, life: 1.1, max: 1.1, type: 'txt', txt, col, sz: sz || 1 }); }
  function confetti(n) { if (calm()) return; const cols = ['#fde047', '#38bdf8', '#f472b6', '#4ade80', '#fb923c', '#ffffff']; for (let i = 0; i < n; i++) CF.push({ x: Math.random(), y: -Math.random() * .3, vx: (Math.random() - .5) * .25, vy: .25 + Math.random() * .45, r: Math.random() * 6.283, vr: (Math.random() - .5) * 9, c: cols[i % cols.length], s: 4 + Math.random() * 5, life: 3.2 }); }
  function fxStep(dt) {
    for (let i = PT.length - 1; i >= 0; i--) { const q = PT[i]; q.life -= dt; q.x += q.vx * dt; q.y += q.vy * dt; if (q.life <= 0) PT.splice(i, 1); }
    for (const t of TRAIL) t[2] += dt;
    for (const c of g.cones) if (c.fall > 0 && c.fall < 1) c.fall = Math.min(1, c.fall + dt * 5);
    g.net = Math.max(0, g.net - dt * 1.2);
    g.keeper.x = g.keeper.dive ? lerp(g.keeper.x, g.keeper.dive * 2.4, 1 - Math.exp(-6 * dt)) : Math.sin(g.t * 1.3) * 1.5;
  }

  // ---------- 絵 ----------
  const cv = $('sdMain');
  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 400, d = Math.min(2, window.devicePixelRatio || 1);
    const pw = Math.round(w * d), ph = Math.round(h * d);
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    const x = c.getContext('2d'); x.setTransform(d, 0, 0, d, 0, 0); return [w, h, x];
  }
  function rr(c, x, y, w, h, r) { c.beginPath(); if (c.roundRect) c.roundRect(x, y, w, h, r); else c.rect(x, y, w, h); }
  function pill(c, W, Hh, text, x, y, align, col, size, bg) {
    size = size || 12; c.font = `800 ${size}px ${FONT}`; c.textBaseline = 'middle';
    const tw = c.measureText(text).width, w = tw + 14, hh = size + 10;
    const x0 = clamp(align === 'c' ? x - w / 2 : align === 'r' ? x - w : x, 3, Math.max(3, W - w - 3)), y0 = clamp(y - hh / 2, 3, Hh - hh - 3);
    c.fillStyle = bg || 'rgba(15,23,42,.72)'; rr(c, x0, y0, w, hh, hh / 2); c.fill();
    c.fillStyle = col || '#f8fafc'; c.textAlign = 'left'; c.fillText(text, x0 + 7, y0 + hh / 2 + .5);
  }
  let W = 600, Hh = 400, S = 20, c2 = null, shx = 0, shy = 0;
  const X = x => W / 2 + x * S + shx, Y = y => Hh * .76 - (y - g.camY) * S + shy;
  function man(c, x, y, R, face, col, col2, ph, speed, tired) {
    const sw = speed > .3 ? Math.sin(ph) : 0;
    c.fillStyle = 'rgba(0,0,0,.28)'; c.beginPath(); c.ellipse(x + R * .25, y + R * .3, R * 1.05, R * .8, 0, 0, 6.283); c.fill();
    c.save(); c.translate(x, y); c.rotate(face);
    c.fillStyle = '#1f2937';
    c.beginPath(); c.ellipse(-R * .42, -sw * R * .75, R * .26, R * .42, 0, 0, 6.283); c.fill();
    c.beginPath(); c.ellipse(R * .42, sw * R * .75, R * .26, R * .42, 0, 0, 6.283); c.fill();
    c.fillStyle = col2; c.beginPath(); c.ellipse(-R * .95, sw * R * .35, R * .24, R * .3, 0, 0, 6.283); c.fill(); c.beginPath(); c.ellipse(R * .95, -sw * R * .35, R * .24, R * .3, 0, 0, 6.283); c.fill();
    c.fillStyle = col; c.strokeStyle = 'rgba(0,0,0,.35)'; c.lineWidth = 1; c.beginPath(); c.ellipse(0, 0, R * 1.02, R * .62, 0, 0, 6.283); c.fill(); c.stroke();
    c.fillStyle = 'rgba(255,255,255,.55)'; c.fillRect(-R * .12, -R * .6, R * .24, R * 1.2);
    c.fillStyle = '#f5d0a9'; c.beginPath(); c.arc(0, -R * .08, R * .44, 0, 6.283); c.fill();
    c.fillStyle = '#3f2a14'; c.beginPath(); c.arc(0, R * .02, R * .44, .15, Math.PI - .15); c.fill();
    c.restore();
    if (tired) { c.font = `800 ${Math.round(R * 1.2)}px ${FONT}`; c.textAlign = 'center'; c.fillStyle = '#bae6fd'; c.fillText('💦', x + R * 1.3, y - R); }
  }
  function ball(c, x, y, r, roll) {
    c.fillStyle = 'rgba(0,0,0,.3)'; c.beginPath(); c.ellipse(x + r * .35, y + r * .45, r, r * .8, 0, 0, 6.283); c.fill();
    c.fillStyle = '#fff'; c.strokeStyle = '#111827'; c.lineWidth = 1; c.beginPath(); c.arc(x, y, r, 0, 6.283); c.fill(); c.stroke();
    c.save(); c.beginPath(); c.arc(x, y, r, 0, 6.283); c.clip(); c.fillStyle = '#111827';
    const a = roll / K.BALLR * .35, off = ((roll * 3) % 2 - 1) * r;
    for (let i = 0; i < 5; i++) { const q = a + i * 1.2566; c.beginPath(); c.arc(x + Math.cos(q) * r * .72, y + Math.sin(q) * r * .72, r * .27, 0, 6.283); c.fill(); }
    c.beginPath(); c.arc(x + off * .15, y, r * .3, 0, 6.283); c.fill(); c.restore();
  }
  function draw() {
    const f = fit(cv); W = f[0]; Hh = f[1]; const c = c2 = f[2];
    S = Math.min(W / (K.FW + 3), Hh / K.VIEWH);
    const s = ST[g.stage], p = g.p, b = g.b;
    shx = g.shake > 0 ? (Math.random() - .5) * 10 * g.shake : 0; shy = g.shake > 0 ? (Math.random() - .5) * 10 * g.shake : 0;
    // 芝
    c.fillStyle = '#14532d'; c.fillRect(0, 0, W, Hh);
    const y0 = g.camY - (Hh * .24) / S - 2, y1 = g.camY + (Hh * .76) / S + 2;
    for (let k = Math.floor(y0 / 4); k <= Math.ceil(y1 / 4); k++) { c.fillStyle = k & 1 ? '#1d7a3a' : '#22883f'; c.fillRect(0, Y((k + 1) * 4), W, 4 * S + 1); }
    c.fillStyle = 'rgba(6,40,20,.45)'; c.fillRect(0, 0, X(-HW), Hh); c.fillRect(X(HW), 0, W - X(HW), Hh);
    c.strokeStyle = 'rgba(255,255,255,.9)'; c.lineWidth = 2;
    c.beginPath(); c.moveTo(X(-HW), 0); c.lineTo(X(-HW), Hh); c.moveTo(X(HW), 0); c.lineTo(X(HW), Hh); c.stroke();
    // きょりの目もり
    c.font = `700 10px ${FONT}`; c.textAlign = 'left'; c.textBaseline = 'middle';
    for (let m = 0; m <= s.L; m += 5) { const yy = Y(m); if (yy < -10 || yy > Hh + 10) continue; c.strokeStyle = 'rgba(255,255,255,.35)'; c.lineWidth = 1; c.beginPath(); c.moveTo(X(-HW), yy); c.lineTo(X(-HW) + 8, yy); c.stroke(); if (m > 0) { c.fillStyle = 'rgba(255,255,255,.7)'; c.fillText(m + 'm', X(-HW) + 11, yy); } }
    // スタートの線
    c.strokeStyle = 'rgba(255,255,255,.55)'; c.lineWidth = 2; c.setLineDash([6, 6]); c.beginPath(); c.moveTo(X(-HW), Y(0)); c.lineTo(X(HW), Y(0)); c.stroke(); c.setLineDash([]);
    if (s.goal) {
      const L = s.L, gw = K.GW / 2; c.strokeStyle = 'rgba(255,255,255,.92)'; c.lineWidth = 2;
      c.beginPath(); c.moveTo(0, Y(L)); c.lineTo(W, Y(L)); c.stroke();
      c.strokeRect(X(-gw - K.PAD), Y(L), (K.GW + 2 * K.PAD) * S, K.PAD * S);
      c.strokeRect(X(-gw - K.GAD), Y(L), (K.GW + 2 * K.GAD) * S, K.GAD * S);
      const a0 = Math.acos((K.PAD - K.PM) / K.CR); c.beginPath(); c.arc(X(0), Y(L - K.PM), K.CR * S, Math.PI / 2 - a0, Math.PI / 2 + a0); c.stroke();
      c.fillStyle = '#fff'; c.beginPath(); c.arc(X(0), Y(L - K.PM), 3, 0, 6.283); c.fill();
      // ゴールとネット
      const nx = X(-gw), nw = K.GW * S, ny = Y(L + 2), nh = 2 * S, bulge = g.net * 8;
      c.fillStyle = 'rgba(255,255,255,.12)'; c.fillRect(nx, ny - bulge, nw, nh + bulge);
      c.strokeStyle = 'rgba(255,255,255,.5)'; c.lineWidth = 1; c.beginPath();
      for (let i = 0; i <= 12; i++) { c.moveTo(nx + nw * i / 12, ny - bulge); c.lineTo(nx + nw * i / 12, ny + nh); }
      for (let i = 0; i <= 4; i++) { c.moveTo(nx, ny - bulge + (nh + bulge) * i / 4); c.lineTo(nx + nw, ny - bulge + (nh + bulge) * i / 4); }
      c.stroke(); c.strokeStyle = '#fff'; c.lineWidth = 4; c.beginPath(); c.moveTo(nx, Y(L)); c.lineTo(nx, ny - bulge); c.lineTo(nx + nw, ny - bulge); c.lineTo(nx + nw, Y(L)); c.stroke();
      // ゴールの円（キーパーの前）
      const pul = calm() ? .5 : .5 + .5 * Math.sin(g.t * 4);
      c.fillStyle = `rgba(250,204,21,${.16 + .12 * pul})`; c.strokeStyle = '#fde047'; c.lineWidth = 2; c.setLineDash([7, 5]); c.lineDashOffset = calm() ? 0 : -g.t * 20;
      c.beginPath(); c.arc(X(0), Y(L - K.PM), K.ZONE * S, 0, 6.283); c.fill(); c.stroke(); c.setLineDash([]);
      pill(c, W, Hh, 'ここまで運ぶ', X(0), Y(L - K.PM) + K.ZONE * S + 12, 'c', '#422006', 11, 'rgba(253,224,71,.92)');
      man(c, X(g.keeper.x), Y(L - .7), Math.max(.55 * S, 8), Math.PI, '#facc15', '#f97316', g.t * 6, g.keeper.dive ? 2 : .5, false);
    } else {
      // ゴールの線（市松もよう）
      const yy = Y(s.L), n = 20, cw = K.FW * S / n;
      for (let i = 0; i < n; i++) for (let j = 0; j < 2; j++) { c.fillStyle = (i + j) & 1 ? '#111827' : '#f8fafc'; c.fillRect(X(-HW) + i * cw, yy - (j + 1) * cw * .8, cw + .5, cw * .8 + .5); }
      pill(c, W, Hh, 'ゴール', X(0), yy - cw * 1.6 - 12, 'c', '#422006', 11, 'rgba(253,224,71,.92)');
    }
    // コーン
    for (const k of g.cones) {
      const x = X(k.x), y = Y(k.y), r = Math.max(.3 * S, 5);
      if (!k.done && !k.fall) { c.strokeStyle = 'rgba(253,224,71,.85)'; c.lineWidth = 2; c.setLineDash([4, 4]); c.beginPath(); c.moveTo(x, y); c.lineTo(x + k.side * 1.7 * S, y); c.stroke(); c.setLineDash([]); c.fillStyle = '#fde047'; c.font = `800 12px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(k.side > 0 ? '→' : '←', x + k.side * 2.1 * S, y); }
      c.fillStyle = 'rgba(0,0,0,.28)'; c.beginPath(); c.ellipse(x + 2, y + 3, r * 1.1, r * .8, 0, 0, 6.283); c.fill();
      c.save(); c.translate(x, y); c.rotate(k.fall * 1.4); c.scale(1, 1 - k.fall * .35);
      c.fillStyle = '#f97316'; c.beginPath(); c.arc(0, 0, r, 0, 6.283); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.arc(0, 0, r * .62, 0, 6.283); c.fill(); c.fillStyle = '#ea580c'; c.beginPath(); c.arc(0, 0, r * .34, 0, 6.283); c.fill(); c.restore();
    }
    // ボールのあと
    for (const t of TRAIL) { const a = Math.max(0, .35 - t[2] * .5); if (a <= 0) continue; c.fillStyle = `rgba(255,255,255,${a})`; c.beginPath(); c.arc(X(t[0]), Y(t[1]), Math.max(2, .16 * S), 0, 6.283); c.fill(); }
    // ディフェンダーが見ている位置
    const R = Math.max(.55 * S, 8), BR = Math.max(.27 * S, 4.5);
    if (g.ghost && (g.mode === 'play' || g.mode === 'lost')) for (const d of g.defs) {
      if (d.st !== 'jockey' || d.sx == null) continue;
      c.strokeStyle = 'rgba(255,255,255,.85)'; c.lineWidth = 1.5; c.setLineDash([3, 3]); c.beginPath(); c.arc(X(d.sx), Y(d.sy), BR + 3, 0, 6.283); c.stroke();
      c.strokeStyle = 'rgba(255,255,255,.3)'; c.beginPath(); c.moveTo(X(d.x), Y(d.y)); c.lineTo(X(d.sx), Y(d.sy)); c.stroke(); c.setLineDash([]);
    }
    // ディフェンダー
    for (const d of g.defs) {
      const x = X(d.x), y = Y(d.y);
      if (d.st === 'jockey') { c.fillStyle = 'rgba(239,68,68,.13)'; c.beginPath(); c.arc(x, y, K.REACH * S, 0, 6.283); c.fill(); }
      man(c, x, y, R, d.face, d.st === 'out' || d.st === 'beaten' ? '#b45309' : '#dc2626', '#fecaca', d.ph, Math.hypot(d.vx, d.vy), d.st === 'out');
      if (d.alert > 0) { c.font = `900 ${Math.round(R * 1.6)}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#fde047'; c.strokeStyle = '#7c2d12'; c.lineWidth = 3; c.strokeText('!', x, y - R * 1.9); c.fillText('!', x, y - R * 1.9); }
      else if (d.st === 'jockey' && g.t - g.feintT < d.re && g.t - g.feintT > 0) { c.font = `900 ${Math.round(R * 1.5)}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#fff'; c.strokeStyle = '#1e3a8a'; c.lineWidth = 3; c.strokeText('?', x, y - R * 1.9); c.fillText('?', x, y - R * 1.9); }
    }
    // 自分とボール
    if (g.dashing && !calm()) { c.strokeStyle = 'rgba(125,211,252,.5)'; c.lineWidth = 3; c.beginPath(); c.arc(X(p.x), Y(p.y), R * 1.5, 0, 6.283); c.stroke(); }
    man(c, X(p.x), Y(p.y), R, p.face, '#2563eb', '#bfdbfe', g.runPh, Math.hypot(p.vx, p.vy), g.tired);
    ball(c, X(b.x), Y(b.y), BR, b.roll);
    // つぶ・文字
    for (const q of PT) {
      const a = clamp(q.life / q.max, 0, 1), x = X(q.x), y = Y(q.y);
      if (q.type === 'dust') { c.fillStyle = q.col; c.globalAlpha = a * .7; c.beginPath(); c.arc(x, y, 2 + (1 - a) * 6, 0, 6.283); c.fill(); c.globalAlpha = 1; }
      else if (q.type === 'line') { c.strokeStyle = `rgba(255,255,255,${a * .6})`; c.lineWidth = 2; c.beginPath(); c.moveTo(x, y); c.lineTo(x - q.vx * 6, y + q.vy * 6); c.stroke(); }
      else { c.globalAlpha = Math.min(1, a * 2); const sz = Math.round(15 * q.sz * (calm() ? 1 : 1 + .35 * Math.max(0, a - .8) * 5)); c.font = `900 ${sz}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineWidth = 4; c.strokeStyle = 'rgba(15,23,42,.85)'; const tx = clamp(x, 50, W - 50); c.strokeText(q.txt, tx, y); c.fillStyle = q.col; c.fillText(q.txt, tx, y); c.globalAlpha = 1; }
    }
    // 画面のふち
    const vg = c.createRadialGradient(W / 2, Hh / 2, Math.min(W, Hh) * .45, W / 2, Hh / 2, Math.max(W, Hh) * .75); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,.35)'); c.fillStyle = vg; c.fillRect(0, 0, W, Hh);
    // HUD
    pill(c, W, Hh, 'ステージ' + (g.stage + 1) + '/' + ST.length + '　' + s.n, 8, 18, 'l', '#f8fafc', 12);
    pill(c, W, Hh, '⏱ ' + g.time.toFixed(1) + '秒　👟 ' + g.beat + '人', 8, 44, 'l', '#fef9c3', 12);
    const bw = Math.min(120, W * .3); c.fillStyle = 'rgba(15,23,42,.7)'; rr(c, 8, Hh - 26, bw + 8, 18, 9); c.fill();
    c.fillStyle = g.tired ? '#f87171' : '#38bdf8'; rr(c, 12, Hh - 22, Math.max(0, bw * g.stam), 10, 5); c.fill();
    c.font = `800 10px ${FONT}`; c.fillStyle = '#fff'; c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillText(g.tired ? 'スタミナ切れ' : 'スタミナ', 16, Hh - 16.5);
    // ジョイスティック
    if (inp.id !== null && !g.auto) { c.strokeStyle = 'rgba(255,255,255,.55)'; c.lineWidth = 2; c.beginPath(); c.arc(inp.sx, inp.sy, 36, 0, 6.283); c.stroke(); const dx = inp.cx - inp.sx, dy = inp.cy - inp.sy, l = Math.hypot(dx, dy) || 1, k = Math.min(1, 36 / l); c.fillStyle = 'rgba(255,255,255,.75)'; c.beginPath(); c.arc(inp.sx + dx * k, inp.sy + dy * k, 13, 0, 6.283); c.fill(); }
    if (g.auto) pill(c, W, Hh, '🤖 お手本プレー中（さわると止まります）', W / 2, 70, 'c', '#0f172a', 11, 'rgba(186,230,253,.95)');
    // 紙ふぶき
    for (const q of CF) { c.save(); c.translate(q.x * W, q.y * Hh); c.rotate(q.r); c.fillStyle = q.c; c.globalAlpha = Math.min(1, q.life); c.fillRect(-q.s / 2, -q.s / 4, q.s, q.s / 2); c.restore(); }
    c.globalAlpha = 1;
    // バナー
    let bn = g.banner;
    if (g.mode === 'ready' && !bn) bn = { text: 'ステージ' + (g.stage + 1) + '　' + s.n, sub: g.auto ? 'お手本がはじまります' : '指をおいて、すべらせるとスタート', t: 9, col: '#fff' };
    if (bn) {
      const e = calm() ? 1 : clamp(bn.t / .25, 0, 1), sc = 1 + (1 - e) * (1 - e) * .6;
      c.fillStyle = `rgba(15,23,42,${.55 * e})`; c.fillRect(0, Hh * .36, W, Hh * .24);
      c.save(); c.translate(W / 2, Hh * .45); c.scale(sc, sc); c.textAlign = 'center'; c.textBaseline = 'middle';
      c.font = `900 ${Math.round(clamp(W / 14, 20, 34))}px ${FONT}`; c.fillStyle = bn.col; c.globalAlpha = e; c.fillText(bn.text, 0, 0); c.restore();
      c.font = `700 ${W < 420 ? 12 : 14}px ${FONT}`; c.textAlign = 'center'; c.fillStyle = '#f8fafc'; c.globalAlpha = e; c.fillText(bn.sub, W / 2, Hh * .45 + 32); c.globalAlpha = 1;
    }
  }

  // ---------- 画面の文字 ----------
  function ui() {
    const s = ST[g.stage];
    $('rTimeS').textContent = '目標 ' + s.par + '秒（設定）';
    $('rBeat').textContent = g.beat + '人'; $('rBeatS').textContent = s.defs.length ? 'このステージは' + s.defs.length + '人' : 'コーン ' + g.cones.filter(c => c.ok > 0).length + '/' + g.cones.length + '本';
    $('rScore').textContent = total() + '点'; $('rScoreS').textContent = g.sc.map((v, i) => (i + 1) + ':' + (v == null ? '—' : v)).join('　');
    $('rBest').textContent = g.best.score ? g.best.score + '点' : '—';
    $('rBestS').textContent = g.best.st[g.stage] ? 'ステージ' + (g.stage + 1) + ' 最速 ' + g.best.st[g.stage].toFixed(1) + '秒' : 'この端末に保存';
    document.querySelectorAll('#sdStage button').forEach(b => { const i = +b.dataset.s; b.classList.toggle('on', i === g.stage); b.textContent = (g.sc[i] != null ? '✅ ' : '') + (i + 1) + ' ' + ST[i].n; });
    document.querySelectorAll('#sdTouch button').forEach(b => b.classList.toggle('on', +b.dataset.k === g.touch));
    $('sdNext').style.display = (g.mode === 'clear' && g.stage < ST.length - 1) ? '' : 'none';
    $('sdAuto').textContent = g.auto ? '■ お手本を止める' : '🤖 お手本プレー';
    let m;
    if (g.mode === 'ready') m = 'ステージ' + (g.stage + 1) + '「' + s.n + '」。' + (s.cones.length ? 'コーンを、矢印のがわを通ってジグザグにぬけます。コーンに当たると+' + K.CONE_PEN + '秒、反対がわを通ると+' + K.MISS_PEN + '秒。' : s.goal ? 'ディフェンダー3人をかわして、キーパーの前の黄色い円までボールを運びます。' : 'ディフェンダー' + s.defs.length + '人をかわして、ゴールの線までボールを運びます。');
    else if (g.mode === 'play') m = 'ドリブル中…　相手が近づいたら、↩ フェイント → 💨 ダッシュ。';
    else if (g.mode === 'lost') m = g.why + '。相手より先にボールにさわれる間合いで、切り返してみましょう。';
    else if (g.last) { const L = g.last; m = (g.mode === 'all' ? '全ステージ クリア！ 合計 ' + total() + '点。' : 'ステージ' + (L.stage + 1) + ' クリア！ ') + 'タイム ' + L.time.toFixed(1) + '秒・' + L.beat + '人ぬき・タッチ ' + L.touches + '回・' + L.score + '点（クリア' + K.SC_CLEAR + '＋ぬいた人数×' + K.SC_BEAT + '＋目標より早い1秒ごとに' + K.SC_T + '−取られた回数×' + K.SC_LOST + '）'; }
    $('sdNote').textContent = m || '';
  }
  let lastT = '';
  function hud() { const t = g.time.toFixed(1) + '秒'; if (t !== lastT) { lastT = t; $('rTime').textContent = t; } const f = $('sdFeint'); f.classList.toggle('cd', g.fcd > 0); $('sdDash').classList.toggle('on', g.dashing); }

  // ---------- 操作 ----------
  const stopAuto = () => { if (g.auto) { g.auto = false; g.dash = false; ui(); } };
  function pos(e) { const r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; }
  cv.addEventListener('pointerdown', e => { if (inp.id !== null) return; stopAuto(); inp.id = e.pointerId; try { cv.setPointerCapture(e.pointerId); } catch (_) {} const q = pos(e); inp.sx = inp.cx = q[0]; inp.sy = inp.cy = q[1]; e.preventDefault(); });
  cv.addEventListener('pointermove', e => { if (e.pointerId !== inp.id) return; const q = pos(e); inp.cx = q[0]; inp.cy = q[1]; e.preventDefault(); });
  const up = e => { if (e.pointerId === inp.id) inp.id = null; };
  cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up); cv.addEventListener('lostpointercapture', up);
  cv.addEventListener('contextmenu', e => e.preventDefault());
  const KEYS = ['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'w', 'a', 's', 'd'];
  const inGame = () => { const a = document.activeElement; return !!a && $('sdWrap').contains(a); };
  window.addEventListener('keydown', e => {
    if (!inGame()) return;
    const k = e.key.length === 1 ? e.key.toLowerCase() : e.key;
    if (KEYS.indexOf(k) >= 0) { stopAuto(); inp.keys[k] = true; e.preventDefault(); }
    else if (k === ' ') { if (!e.repeat) feint(); e.preventDefault(); }
    else if (k === 'Shift') g.dash = true;
  });
  window.addEventListener('keyup', e => { const k = e.key.length === 1 ? e.key.toLowerCase() : e.key; if (KEYS.indexOf(k) >= 0) inp.keys[k] = false; else if (k === 'Shift') g.dash = false; });
  window.addEventListener('blur', () => { inp.keys = {}; g.dash = false; inp.id = null; });
  const dashBtn = $('sdDash'), feintBtn = $('sdFeint');
  dashBtn.addEventListener('pointerdown', e => { stopAuto(); g.dash = true; try { dashBtn.setPointerCapture(e.pointerId); } catch (_) {} e.preventDefault(); });
  ['pointerup', 'pointercancel', 'lostpointercapture'].forEach(n => dashBtn.addEventListener(n, () => { if (!g.auto) g.dash = false; }));
  feintBtn.addEventListener('pointerdown', e => { stopAuto(); feint(); e.preventDefault(); });
  [dashBtn, feintBtn].forEach(b => { b.addEventListener('contextmenu', e => e.preventDefault()); b.addEventListener('keydown', e => { if (e.key === 'Enter') { if (b === feintBtn) feint(); e.preventDefault(); } }); });
  ST.forEach((s, i) => { const b = document.createElement('button'); b.type = 'button'; b.dataset.s = i; b.addEventListener('click', () => reset(i)); $('sdStage').appendChild(b); });
  document.querySelectorAll('#sdTouch button').forEach(b => b.addEventListener('click', () => { g.touch = +b.dataset.k; ui(); }));
  $('sdNext').addEventListener('click', () => { if (g.stage < ST.length - 1) reset(g.stage + 1); cv.focus({ preventScroll: true }); });
  $('sdRetry').addEventListener('click', () => { g.lost = 0; reset(g.stage); });
  $('sdAuto').addEventListener('click', () => { if (g.auto) { stopAuto(); return; } g.lost = 0; reset(g.stage); g.auto = true; g.aTry = 0; ui(); });
  $('sdSound').addEventListener('click', () => { g.sound = !g.sound; $('sdSound').textContent = g.sound ? '🔊 音 オン' : '🔇 音 オフ'; $('sdSound').setAttribute('aria-pressed', g.sound ? 'true' : 'false'); beep(660, .08); });
  $('oGhost').addEventListener('change', e => g.ghost = e.target.checked);
  $('oSlow').addEventListener('change', e => g.optSlow = e.target.checked);

  // ---------- 実験モード ----------
  const ex = { speed: 5.3, cutAngle: 40, react: .23, gap: 5.5, t: 0, hold: 0, r: null, map: null, mapKey: '' };
  const cvE = $('sdEx'), cvM = $('sdMap');
  const GX = [1, 8], GY = [5, 80], MC = 56, MR = 50;
  function exRead() { ex.cutAngle = +$('xCut').value; ex.speed = +$('xSpeed').value; ex.react = +$('xReact').value; ex.gap = +$('xGap').value; exCalc(); }
  function exCalc() {
    const r = ex.r = duel(ex); ex.t = 0; ex.hold = 0;
    $('vCut').textContent = ex.cutAngle + '°'; $('vSpeed').textContent = '秒速' + ex.speed.toFixed(1) + 'm（時速' + (ex.speed * 3.6).toFixed(1) + 'km）';
    $('vReact').textContent = ex.react.toFixed(2) + '秒'; $('vGap').textContent = ex.gap.toFixed(1) + 'm';
    $('eRes').textContent = r.pass ? 'ぬける！' : '取られる'; $('eRes').style.color = r.pass ? '#15803d' : '#b91c1c';
    $('eResS').textContent = r.pass ? 'よゆう ' + r.margin.toFixed(2) + 'm' : (ex.gap <= K.REACH ? '近すぎて足がとどく' : 'あと ' + (-r.margin).toFixed(2) + 'm 足りない');
    $('eRd').textContent = r.reactDist.toFixed(2) + 'm'; $('eRdS').textContent = ex.speed.toFixed(1) + '×' + ex.react.toFixed(2);
    $('eLat').textContent = r.lateral.toFixed(2) + 'm'; $('eMv').textContent = r.defTime.toFixed(2) + '秒'; $('eMvS').textContent = 'そのあいだに ' + r.defMoved.toFixed(2) + 'm 動ける';
    $('exNote').textContent = '相手が反応するまでの' + ex.react.toFixed(2) + '秒で、あなたは ' + ex.speed.toFixed(1) + '×' + ex.react.toFixed(2) + '＝' + r.reactDist.toFixed(2) + 'm 進みます。相手の横に着くまで' + r.T.toFixed(2) + '秒。相手が動けるのは、のこりの' + r.defTime.toFixed(2) + '秒だけです。' +
      (r.pass ? 'いちばん近づいたときも、足がとどくはんいの ' + r.margin.toFixed(2) + 'm 外にいるので、ぬけます。' : (ex.gap <= K.REACH ? '間合いが近すぎて、はじめから足がとどいてしまいます。' : '切り返してから' + r.tMin.toFixed(2) + '秒後に、足がとどくはんいに入ってしまいます。反応時間を長くするか、間合い・角度・速さを変えてみましょう。'));
    drawMap(); drawEx();
  }
  function drawEx() {
    const f = fit(cvE), w = f[0], h = f[1], c = f[2], r = ex.r, th = rad(ex.cutAngle), sn = Math.sin(th), cs = Math.cos(th);
    const t = Math.min(ex.t, r.T), px = ex.speed * t * sn, py = ex.speed * t * cs, mv = defMoved(t - ex.react), reach = K.REACH + mv;
    const hw = Math.max(r.lateral + 1.6, K.REACH + r.defMoved + .8, 3.2), top = ex.gap + Math.max(1.6, K.REACH + r.defMoved * .6), bot = -1.8;
    const s = Math.min(w / (2 * hw), h / (top - bot)), ox = w / 2, oy = h - (0 - bot) * s - (h - (top - bot) * s) / 2;
    const Xe = x => ox + x * s, Ye = y => oy - y * s;
    c.fillStyle = '#1d7a3a'; c.fillRect(0, 0, w, h);
    c.strokeStyle = 'rgba(255,255,255,.1)'; c.lineWidth = 1; c.beginPath();
    for (let m = -Math.ceil(hw); m <= Math.ceil(hw); m++) { c.moveTo(Xe(m), 0); c.lineTo(Xe(m), h); }
    for (let m = Math.floor(bot); m <= Math.ceil(top); m++) { c.moveTo(0, Ye(m)); c.lineTo(w, Ye(m)); }
    c.stroke();
    // 1mの目もり
    c.strokeStyle = '#fff'; c.lineWidth = 2; c.beginPath(); c.moveTo(10, h - 12); c.lineTo(10 + s, h - 12); c.moveTo(10, h - 16); c.lineTo(10, h - 8); c.moveTo(10 + s, h - 16); c.lineTo(10 + s, h - 8); c.stroke();
    c.font = `700 11px ${FONT}`; c.fillStyle = '#fff'; c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillText('1m', 14 + s, h - 12);
    // 相手の横の線
    c.strokeStyle = 'rgba(255,255,255,.5)'; c.setLineDash([5, 5]); c.lineWidth = 1.5; c.beginPath(); c.moveTo(0, Ye(ex.gap)); c.lineTo(w, Ye(ex.gap)); c.stroke();
    // まっすぐ行った場合
    c.strokeStyle = 'rgba(255,255,255,.35)'; c.beginPath(); c.moveTo(Xe(0), Ye(bot)); c.lineTo(Xe(0), Ye(ex.gap)); c.stroke(); c.setLineDash([]);
    // 足がとどくはんい
    c.fillStyle = r.pass ? 'rgba(239,68,68,.22)' : 'rgba(239,68,68,.38)'; c.strokeStyle = '#fecaca'; c.lineWidth = 1.5; c.beginPath(); c.arc(Xe(0), Ye(ex.gap), reach * s, 0, 6.283); c.fill(); c.stroke();
    c.strokeStyle = 'rgba(254,202,202,.7)'; c.setLineDash([3, 3]); c.beginPath(); c.arc(Xe(0), Ye(ex.gap), K.REACH * s, 0, 6.283); c.stroke(); c.setLineDash([]);
    // 道すじ
    const ex1 = r.T * ex.speed * sn, ey1 = ex.gap;
    c.strokeStyle = '#93c5fd'; c.lineWidth = 3; c.beginPath(); c.moveTo(Xe(0), Ye(bot)); c.lineTo(Xe(0), Ye(0)); c.lineTo(Xe(ex1), Ye(ey1)); c.stroke();
    const rd = Math.min(r.reactDist, r.T * ex.speed);
    c.strokeStyle = '#fde047'; c.lineWidth = 6; c.lineCap = 'round'; c.beginPath(); c.moveTo(Xe(0), Ye(0)); c.lineTo(Xe(rd * sn), Ye(rd * cs)); c.stroke(); c.lineCap = 'butt';
    // 角度
    c.strokeStyle = '#fff'; c.lineWidth = 1.5; c.beginPath(); c.arc(Xe(0), Ye(0), 22, -Math.PI / 2, -Math.PI / 2 + th); c.stroke();
    // 人
    const dd = Math.hypot(px, py - ex.gap) || 1, k = Math.min(mv, Math.max(0, dd - .4)) / dd, dxp = px * k, dyp = ex.gap + (py - ex.gap) * k;
    const R = clamp(.42 * s, 7, 16);
    man(c, Xe(dxp), Ye(dyp), R, Math.atan2(px - dxp, py - dyp), '#dc2626', '#fecaca', t * 14, mv > 0 ? 2 : 0, false);
    man(c, Xe(px), Ye(py), R, th, '#2563eb', '#bfdbfe', t * 16, 2, false);
    ball(c, Xe(px + sn * .45), Ye(py + cs * .45), Math.max(4, R * .45), t * ex.speed);
    if (t < ex.react) pill(c, w, h, '？ まだ反応できない', Xe(0), Ye(ex.gap) - R * 2.4, 'c', '#1e3a8a', 11, 'rgba(255,255,255,.92)');
    pill(c, w, h, '反応までに ' + r.reactDist.toFixed(2) + 'm', Xe(rd * sn) + 10, Ye(rd * cs * .5), 'l', '#422006', 11, 'rgba(253,224,71,.95)');
    pill(c, w, h, '間合い ' + ex.gap.toFixed(1) + 'm', Xe(0) - 8, Ye(ex.gap / 2), 'r', '#fff', 11);
    pill(c, w, h, t.toFixed(2) + '秒', w - 8, 16, 'r', '#fff', 12);
    const done = ex.t >= r.T || (!r.pass && ex.t >= r.tMin);
    if (done || calm()) pill(c, w, h, r.pass ? '⭕ ぬけた！（よゆう ' + r.margin.toFixed(2) + 'm）' : '✖ 取られた', w / 2, 16, 'c', r.pass ? '#052e16' : '#fff', 13, r.pass ? 'rgba(134,239,172,.95)' : 'rgba(185,28,28,.95)');
  }
  function drawMap() {
    const f = fit(cvM), w = f[0], h = f[1], c = f[2], key = ex.speed + '|' + ex.react;
    if (ex.mapKey !== key) {
      ex.mapKey = key; ex.map = [];
      for (let j = 0; j < MR; j++) for (let i = 0; i < MC; i++) ex.map.push(duel({ speed: ex.speed, react: ex.react, gap: lerp(GX[0], GX[1], (i + .5) / MC), cutAngle: lerp(GY[0], GY[1], (j + .5) / MR) }, 70).margin);
    }
    const L = 38, B = 30, T = 10, Rr = 10, pw = w - L - Rr, ph = h - T - B;
    c.fillStyle = '#0f172a'; c.fillRect(0, 0, w, h);
    for (let j = 0; j < MR; j++) for (let i = 0; i < MC; i++) {
      const m = ex.map[j * MC + i], a = clamp(Math.abs(m) / 1.2, 0, 1);
      c.fillStyle = m > 0 ? `rgb(${Math.round(lerp(187, 22, a))},${Math.round(lerp(247, 163, a))},${Math.round(lerp(208, 74, a))})` : `rgb(${Math.round(lerp(254, 185, a))},${Math.round(lerp(202, 28, a))},${Math.round(lerp(202, 28, a))})`;
      c.fillRect(L + pw * i / MC, T + ph * (1 - (j + 1) / MR), pw / MC + .6, ph / MR + .6);
    }
    c.font = `700 11px ${FONT}`; c.fillStyle = '#e2e8f0'; c.textBaseline = 'middle'; c.textAlign = 'center';
    for (let v = GX[0]; v <= GX[1]; v++) c.fillText(v + 'm', L + pw * (v - GX[0]) / (GX[1] - GX[0]), h - B + 10);
    c.fillText('間合い（切り返すときのきょり）', L + pw / 2, h - 7);
    c.textAlign = 'right'; for (let v = 20; v <= 80; v += 20) c.fillText(v + '°', L - 5, T + ph * (1 - (v - GY[0]) / (GY[1] - GY[0])));
    c.save(); c.translate(10, T + ph / 2); c.rotate(-Math.PI / 2); c.textAlign = 'center'; c.fillText('切り返しの角度', 0, 0); c.restore();
    const mx = L + pw * clamp((ex.gap - GX[0]) / (GX[1] - GX[0]), 0, 1), my = T + ph * (1 - clamp((ex.cutAngle - GY[0]) / (GY[1] - GY[0]), 0, 1));
    c.strokeStyle = 'rgba(15,23,42,.6)'; c.lineWidth = 1; c.beginPath(); c.moveTo(mx, T); c.lineTo(mx, T + ph); c.moveTo(L, my); c.lineTo(L + pw, my); c.stroke();
    c.fillStyle = '#fff'; c.strokeStyle = '#0f172a'; c.lineWidth = 2.5; c.beginPath(); c.arc(mx, my, 7, 0, 6.283); c.fill(); c.stroke();
    ex.box = [L, T, pw, ph];
  }
  ['xCut', 'xSpeed', 'xReact', 'xGap'].forEach(id => $(id).addEventListener('input', exRead));
  $('xPlay').addEventListener('click', () => { ex.t = 0; ex.hold = 0; ex.force = true; });
  cvM.addEventListener('click', e => {
    if (!ex.box) return; const r = cvM.getBoundingClientRect(), u = (e.clientX - r.left - ex.box[0]) / ex.box[2], v = 1 - (e.clientY - r.top - ex.box[1]) / ex.box[3];
    if (u < -.05 || u > 1.05 || v < -.05 || v > 1.05) return;
    $('xGap').value = lerp(GX[0], GX[1], clamp(u, 0, 1)).toFixed(1); $('xCut').value = Math.round(lerp(GY[0], GY[1], clamp(v, 0, 1))); exRead();
  });
  function exStep(dt) {
    const r = ex.r; if (!r) return;
    if (calm() && !ex.force) { if (ex.t !== r.T) { ex.t = r.T; drawEx(); } return; }
    const end = r.pass ? r.T : r.tMin;
    if (ex.t < end) { ex.t = Math.min(end, ex.t + dt * .55); drawEx(); }
    else { ex.hold += dt; if (ex.hold > 1.8) { ex.hold = 0; if (calm()) { ex.force = false; } else ex.t = 0; } }
  }

  // ---------- シェア ----------
  function shareText() {
    if (allDone()) return '⚽ サッカー ドリブルゲームで全' + ST.length + 'ステージ クリア！ 合計 ' + total() + '点。ぬけるかどうかは「速さ×相手の反応時間」で決まる。';
    if (g.last) return '⚽ サッカー ドリブルゲーム ステージ' + (g.last.stage + 1) + '「' + ST[g.last.stage].n + '」を' + g.last.time.toFixed(1) + '秒でクリア（' + g.last.beat + '人ぬき・' + g.last.score + '点）。';
    return '⚽ サッカー ドリブルゲーム。実験モード：秒速' + ex.speed.toFixed(1) + 'm・切り返し' + ex.cutAngle + '°・相手の反応' + ex.react.toFixed(2) + '秒・間合い' + ex.gap.toFixed(1) + 'm → ' + (ex.r && ex.r.pass ? 'ぬける' : '取られる') + '。';
  }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- ループ ----------
  let prev = 0, acc = 0, vis = true;
  if ('IntersectionObserver' in window) new IntersectionObserver(es => { vis = es[0].isIntersecting; }).observe($('sdWrap'));
  function camStep(dt) { const want = Math.max(0, g.p.y - 1.5); g.camY = lerp(g.camY, want, 1 - Math.exp(-6 * dt)); }
  function frame(now) {
    requestAnimationFrame(frame);
    const dtR = Math.min(.05, (now - prev) / 1000 || 0); prev = now;
    if (document.hidden) return;
    const ts = g.slow > 0 ? .35 : 1; g.slow = Math.max(0, g.slow - dtR); g.shake = Math.max(0, g.shake - dtR);
    acc += dtR * ts; let n = 0; while (acc >= DT && n++ < 12) { tick(DT); acc -= DT; }
    for (let i = CF.length - 1; i >= 0; i--) { const q = CF[i]; q.life -= dtR; q.x += q.vx * dtR; q.y += q.vy * dtR; q.r += q.vr * dtR; if (q.life <= 0 || q.y > 1.1) CF.splice(i, 1); }
    camStep(dtR); if (vis) { draw(); hud(); }
    exStep(dtR);
  }
  window.addEventListener('resize', () => { draw(); drawMap(); drawEx(); });

  // ---------- はじめる ----------
  reset(0); exRead(); draw();
  requestAnimationFrame(frame);
  window.__t = {
    K, ST, AP, duel(o) { return duel(o); },
    stage(n) { reset(clamp((n | 0) - 1, 0, ST.length - 1)); return g.stage + 1; },
    step(sec) { const n = Math.max(1, Math.round(sec * HZ)); for (let i = 0; i < n; i++) { tick(DT); camStep(DT); } draw(); hud(); return this.s; },
    input(x, y) { const l = Math.hypot(x, y); inp.syn = l > 0 ? { x: x / l, y: y / l, m: Math.min(1, l) } : null; },
    feint() { return feint(); }, dash(on) { g.dash = !!on; }, touch(k) { g.touch = clamp(k | 0, 0, 2); ui(); },
    auto(on) { g.auto = !!on; g.aTry = 0; if (!on) g.dash = false; ui(); },
    // 自動操作でステージ n をクリアできるか（最大 maxSec 秒ぶん進める）
    run(n, maxSec) { reset(clamp((n | 0) - 1, 0, ST.length - 1)); g.lost = 0; g.auto = true; g.aTry = 0; let i = 0, lim = (maxSec || 120) * HZ; while (g.mode !== 'clear' && g.mode !== 'all' && i++ < lim) tick(DT); const ok = g.mode === 'clear' || g.mode === 'all'; g.auto = false; g.dash = false; draw(); ui(); return { stage: n, clear: ok, tries: g.aTry + 1, simSec: r3(i / HZ), last: g.last }; },
    ex(o) { o = o || {}; if (o.speed != null) $('xSpeed').value = o.speed; if (o.cutAngle != null) $('xCut').value = o.cutAngle; if (o.react != null) $('xReact').value = o.react; if (o.gap != null) $('xGap').value = o.gap; exRead(); return ex.r; },
    get s() { return { mode: g.mode, stage: g.stage + 1, time: r3(g.time), beat: g.beat, lost: g.lost, hits: g.hits, miss: g.miss, touches: g.touches, touch: g.touch, stam: r3(g.stam), auto: g.auto, sound: g.sound, calm: calm(),
      p: { x: r3(g.p.x), y: r3(g.p.y), v: r3(Math.hypot(g.p.vx, g.p.vy)) }, b: { x: r3(g.b.x), y: r3(g.b.y), v: r3(Math.hypot(g.b.vx, g.b.vy)) }, gap: r3(Math.hypot(g.b.x - g.p.x, g.b.y - g.p.y)),
      defs: g.defs.map(d => ({ x: r3(d.x), y: r3(d.y), st: d.st })), scores: g.sc.slice(), total: total(), best: JSON.parse(JSON.stringify(g.best)), last: g.last, why: g.why, particles: PT.length, confetti: CF.length, ex: Object.assign({ speed: ex.speed, cutAngle: ex.cutAngle, react: ex.react, gap: ex.gap }, ex.r), share: shareText() }; },
  };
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
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{a}</dd>" for q, a in FAQ)
    refs = "".join(f"<li>{r}</li>" for r in REFS)
    js = JS.replace("__CONST__", json.dumps(K, ensure_ascii=False)).replace("__STAGES__", json.dumps(STAGES, ensure_ascii=False))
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
    <p class="sd-note" style="font-weight:400">{esc(NOTE)}</p>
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
    print(f"  小5 50m走：男子{T50_M}秒＝秒速{V_M:.3f}m／女子{T50_F}秒＝秒速{V_F:.3f}m　ユース40m {T40_Y}秒＝秒速{V_Y:.3f}m　ボール半径 {K['BALLR']}m")
    print(f"  実験のはじめの値 {EX}: {'ぬける' if R_EX['ok'] else '取られる'}  よゆう {R_EX['margin']:+.3f}m  T {R_EX['T']:.3f}s  反応までに {R_EX['rd']:.3f}m  境目の反応時間 {RE_BORDER:.3f}s")
    for key, vals in (("react", REACT_VALS), ("gap", GAP_VALS), ("cut", CUT_VALS), ("speed", SPEED_VALS)):
        res = []
        for v in vals:
            p = dict(EX); p[key] = v; r = duel(p["speed"], p["cut"], p["react"], p["gap"])
            res.append(f"{v:g}:{'○' if r['ok'] else '×'}{r['margin']:+.2f}")
        print(f"  {key}: " + "  ".join(res))
