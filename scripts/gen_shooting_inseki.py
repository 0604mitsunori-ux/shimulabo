# -*- coding: utf-8 -*-
"""いん石シューティング（2026-12-17・リクエスト「シューティングゲームを作って」）
   sims/shooting-inseki/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_shooting_inseki.py
   まもり船を左右に動かして、地球に近づく小惑星・流星のかけらを光のたまでうち落とす、オリジナルのシューティングゲーム。
   大きい岩は割れて小さくなる。はやい岩・かたい岩、5ウェーブ、スコア、地球のシールド（ライフ）。
   実験モード：動く的に当てるには「的の動く先」をうつ（見こし射撃）。sinθ＝的の速さ×sin(向き)÷たまの速さ を図でたしかめる。
   本物の小惑星の数字（大きさ・速さ・見つかった数・DART の結果など）は F（出どころは REFS）から本文に入れる。
   ゲームの数字は K（すべて設定・めやす）から、本文と JS の両方に入れる。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "shooting-inseki"
NAME = "いん石シューティング"
CAT = "あそぶ・実験"
TITLE = "いん石シューティング｜小惑星のかけらをうち落として地球をまもるゲーム（見こし射撃の実験つき）｜シミュラボ"
DESC = ("まもり船を指で左右に動かして、地球に近づく小惑星や流星のかけらをうち落とす、無料のシューティングゲーム。"
        "大きい岩は割れて小さくなり、はやい岩・かたい岩も出てきます。全5ウェーブ。"
        "動く的に当てるコツ「見こし射撃」を図でたしかめる実験と、本物の小惑星の大きさ・速さ・見つけ方・そらし方の解説つき。")
OG_T = "いん石シューティング\n地球をまもれ"
OG_D = "指で左右に動かして、地球に近づく岩をうち落とそう。動く的に当てるコツ「見こし射撃」の実験と、本物の小惑星の話つき。"
H1 = "いん石シューティング<br>地球をまもれ"
LEAD = ("まもり船を指で左右に動かして、地球に近づいてくる小惑星や流星のかけらを、光のたまでうち落とします。"
        "大きい岩は、当てると割れて小さくなります。はやい岩、かたい岩もまじります。5つのウェーブを最後までまもりきりましょう。")
NOTE = ("💌 このシミュレーターは、「シューティングゲームを作って」というリクエストにこたえて作りました。"
        "岩の大きさ・速さ・点数・ウェーブの数など、ゲームの数字はすべて、遊びやすいように決めた設定（めやす）です。"
        "下の解説に出てくる本物の小惑星の数字（見つかった数、速さ、探査機をぶつけて軌道を変えた実験の結果など）は、"
        "NASA・ESA・JAXA の公式の資料で確かめたものです（くわしくは「参考にした資料」）。")

# ---------- ゲームの定数（すべて設定・めやす。本文の数字と JS の数字は、ここから入れる） ----------
K = dict(
    W=360, H=540,          # 画面の中の広さ（めもり）。たて長
    SHIP_Y=428,            # まもり船の高さ
    ATM=468,               # 大気の線（岩の中心がここをこえると「地球にとどいた」）
    ER=420, ECY=898,       # 地球の絵の半径と中心
    SHIP_V=520,            # 指を追いかける速さ（めもり/秒）
    KEY_V=300,             # 矢印キーで動く速さ
    BV=430,                # たまの速さ
    FIRE=0.2,              # たまが出る間かく（秒）
    LIFE=5,                # 地球のシールド（ライフ）
    BONUS=50,              # ウェーブをまもりきったとき：残りのシールド1つにつき
    WSPD=0.07,             # ウェーブが1つ進むごとに、岩が速くなる割合
    TYPES=dict(
        L=dict(r=30, hp=3, vy=36, pt=30, name="大きい岩"),
        M=dict(r=19, hp=2, vy=44, pt=20, name="中くらいの岩"),
        S=dict(r=11, hp=1, vy=54, pt=10, name="小さいかけら"),
        F=dict(r=13, hp=1, vy=118, pt=40, name="はやい岩"),
        Hd=dict(r=23, hp=6, vy=30, pt=60, name="かたい岩"),
    ),
    WAVES=[
        dict(L=0, M=6, S=4, F=0, Hd=0, gap=1.5),
        dict(L=3, M=5, S=0, F=2, Hd=0, gap=1.3),
        dict(L=4, M=4, S=0, F=5, Hd=1, gap=1.15),
        dict(L=5, M=5, S=0, F=6, Hd=3, gap=0.9),
        dict(L=6, M=6, S=0, F=8, Hd=4, gap=0.75),
    ],
    LAB=dict(bulletV=300, targetV=120, dist=400, angle=90),   # 実験モードのはじめの数字
    LAB_R=15,              # 実験モードの的の半径（m）
)

# ---------- 本物の数字（出どころは REFS） ----------
F = dict(
    CNEOS_DATE="2026年12月15日", NEA=43468, NEA140=11743, NEAKM=883, PHA=2537,      # CNEOS Discovery Statistics（累計の表）
    INF_DATE="2025年12月3日", INF140=11343, INF140_LEFT=14000, INFKM=873, INFKM_LEFT=50,   # NASA の図
    VESTA=530, BELT_LO=110, BELT_HI=190,          # NASA Asteroid Facts（km、万個）
    MET_KG=44000,                                 # NASA Meteors & Meteorites Facts（1日に地球に落ちる量 kg）
    CH_V=18, CH_ALT_MI=14, CH_TNT=440000,         # チェリャビンスク（秒速km以上、高さマイル、TNT換算トン）
    D_V=6.1, D_KMH=22530, D_MASS=580,             # DART：ぶつかった速さ km/s・時速km（NASA）・重さ kg（ESA）
    D_P0=(11, 55), D_P1=(11, 23), D_FIRST=32, D_FIRST_E=2,   # NASA 2022年10月の発表
    D_DP=33.0, D_DP_E=1.0, D_MIN_S=73, D_EXP=7,   # Thomas ほか 2023（Nature）：−33.0±1.0分、ただおしただけなら約7分
    DIM=160, DIM_ESA=151, DID=780, DID_ESA=730,   # ディモルフォス・ディディモスの直径 m
    HERA_NEAR=(30, 25),                           # ESA 2026年11月11日：ふたごの小惑星から30〜25km
    H2_DIST=744, H2_V=5.3, H2_SIZE=540, H2_E0=49.5, H2_E1=0.78,   # JAXA 2026年7月30日：はやぶさ2のトリフネフライバイ
    NEO_MILES=30e6,                               # 地球の軌道から3000万マイル以内＝地球近傍天体
)
F["NEO_KM"] = F["NEO_MILES"] * 1.609344
F["CH_ALT_KM"] = F["CH_ALT_MI"] * 1.609344
F["D_P0_MIN"] = F["D_P0"][0] * 60 + F["D_P0"][1]
F["D_PCT"] = F["D_DP"] / F["D_P0_MIN"] * 100
F["D_TIMES"] = F["D_DP"] * 60 / F["D_MIN_S"]
F["INF140_PCT"] = F["INF140"] / (F["INF140"] + F["INF140_LEFT"]) * 100


def lead(bulletV, targetV, dist, angle=90.0):
    """見こし射撃（JS の leadCalc と同じ計算）。うつ人は原点、的はまっすぐ前の dist の場所。
       angle＝的の進む向き（90＝真横、90より小さい＝近づきながら、大きい＝遠ざかりながら）。返り値：角度(度)・時間・当たる場所"""
    a = math.radians(angle); vx, vy = targetV * math.sin(a), -targetV * math.cos(a)
    A, B, C = targetV ** 2 - bulletV ** 2, 2 * dist * vy, dist * dist
    t = None
    if abs(A) < 1e-12:
        if B < 0: t = -C / B
    else:
        q = B * B - 4 * A * C
        if q >= 0:
            s = math.sqrt(q); c = sorted(x for x in ((-B - s) / (2 * A), (-B + s) / (2 * A)) if x > 1e-9)
            if c: t = c[0]
    if t is None: return None
    hx, hy = vx * t, dist + vy * t
    return dict(deg=math.degrees(math.atan2(hx, hy)), time=t, hitX=hx, hitY=hy, leadDist=targetV * t, bulletDist=bulletV * t)


LB = K["LAB"]
L_DEF = lead(**LB)
L_FAR = lead(LB["bulletV"], LB["targetV"], LB["dist"] * 2, LB["angle"])
T = K["TYPES"]
# ゲームの中での見こし：たまは真上に BV、岩は下へ vy・横へ vx。たまが岩の高さにとどくまでの時間＝高さの差÷(BV＋vy)
G_DY = 300
G_T = G_DY / (K["BV"] + T["M"]["vy"])
G_VX = 20
G_DX = G_VX * G_T
N_ROCK = [sum(w[k] for k in ("L", "M", "S", "F", "Hd")) for w in K["WAVES"]]


def n(v): return f"{v:,}"


def lead_table():
    rows = []
    for ratio in (0.1, 0.25, 0.4, 0.5, 0.75, 0.9):
        r = lead(LB["bulletV"], LB["bulletV"] * ratio, LB["dist"], 90)
        rows.append(f"<tr><td>{ratio:g}倍</td><td>{r['deg']:.1f}°</td><td>{r['time']:.2f}秒</td><td>{r['leadDist']:.0f}m</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>的の速さ（たまの速さの何倍か）</th><th>見こし角</th><th>当たるまでの時間</th><th>その間に的が進むきょり</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>'
            f'<p style="font-size:13px">※ たまの速さ 秒速{LB["bulletV"]}m、きょり{LB["dist"]}m、的は真横に動く場合の計算（実験モードの設定）です。</p>')


def type_table():
    rows = [
        ("L", "当てると2つの「中くらいの岩」に割れる", "石の多い岩のイメージ"),
        ("M", "当てると2つの「小さいかけら」に割れる", "—"),
        ("S", "割れない。地球にとどいても、大気で燃えて「流れ星」になる（シールドはへらない）", "本物でも、砂つぶ〜小石くらいのものは大気で光って消える"),
        ("F", "小さめで、とても速い。動く先をねらわないと当たらない", "尾を引く流星のかけらのイメージ"),
        ("Hd", "なかなか割れない。こわすと2つの「小さいかけら」になる", "鉄やニッケルの多い小惑星（M型）のイメージ"),
    ]
    body = "".join(f"<tr><td>{T[k]['name']}</td><td>{T[k]['r']}</td><td>{T[k]['hp']}回</td><td>{T[k]['vy']}</td><td>{T[k]['pt']}点</td><td>{a}</td><td>{b}</td></tr>" for k, a, b in rows)
    return ('<div class="tbl-scroll"><table><thead><tr><th>岩のしゅるい</th><th>半径（めもり）</th><th>こわすのに当てる数</th><th>落ちる速さ（めもり/秒）</th><th>点数</th><th>とくちょう</th><th>絵のもとにしたもの</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>'
            f'<p style="font-size:13px">※ この表の数字はすべて、ゲーム用に決めた<b>設定（めやす）</b>です。「めもり」は画面の中の長さ（画面のよこ幅が{K["W"]}めもり）で、本物の大きさ・速さではありません。'
            f'たまの速さは{K["BV"]}めもり/秒、たまが出る間かくは{K["FIRE"]}秒、地球のシールドは{K["LIFE"]}こ。ウェーブが1つ進むごとに、岩は{K["WSPD"] * 100:.0f}%ずつ速くなります。</p>')


def wave_table():
    body = "".join(f"<tr><td>ウェーブ{i + 1}</td><td>{w['L']}</td><td>{w['M']}</td><td>{w['S']}</td><td>{w['F']}</td><td>{w['Hd']}</td><td>{N_ROCK[i]}</td><td>約{w['gap']}秒</td></tr>" for i, w in enumerate(K["WAVES"]))
    return ('<div class="tbl-scroll"><table><thead><tr><th>ウェーブ</th><th>大きい岩</th><th>中くらい</th><th>小さい</th><th>はやい岩</th><th>かたい岩</th><th>出てくる数</th><th>出てくる間かく</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>'
            '<p style="font-size:13px">※ 設定（めやす）。割れてできた岩は、この数に入っていません。</p>')


def fact_table():
    rows = [
        ("見つかっている地球近傍小惑星（ぜんぶ）", f"{n(F['NEA'])}こ", f"NASA/JPL CNEOS の累計の表（{F['CNEOS_DATE']}の行）"),
        ("そのうち、大きさ約140m以上", f"{n(F['NEA140'])}こ", "同じ"),
        ("そのうち、大きさ約1km以上", f"{n(F['NEAKM'])}こ", "同じ"),
        ("「潜在的に危険な小惑星（PHA）」に分類されているもの", f"{n(F['PHA'])}こ", "同じ。地球の軌道の近くを通る、大きめの小惑星の分類で、「ぶつかる」という意味ではありません"),
        ("140m以上で、まだ見つかっていないと考えられている数", f"約{n(F['INF140_LEFT'])}こ", f"NASA の図（{F['INF_DATE']}時点。見つかった数は{n(F['INF140'])}こ）"),
        ("1km以上で、まだ見つかっていないと考えられている数", f"約{F['INFKM_LEFT']}こ", f"NASA の図（{F['INF_DATE']}時点。見つかった数は{F['INFKM']}こ）"),
        ("いちばん大きい小惑星ベスタの直径", f"約{F['VESTA']}km", "NASA Asteroid Facts"),
        ("火星と木星の間（小惑星帯）にある、1kmより大きい小惑星", f"{F['BELT_LO']}万〜{F['BELT_HI']}万こ（推定）", "NASA Asteroid Facts"),
        ("1日に地球に落ちてくる、流星のもとになる物質", f"約{n(F['MET_KG'])}kg（推定）", "NASA Meteors &amp; Meteorites Facts"),
    ]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return ('<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>数字</th><th>出どころ</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>')


def speed_table():
    rows = [
        ("チェリャビンスクの火球（2013年2月15日、ロシア）", f"秒速{F['CH_V']}km以上", f"家くらいの大きさの小惑星が大気に入り、地上から約{F['CH_ALT_KM']:.0f}kmの高さでばらばらになった", "NASA"),
        ("探査機 DART が小惑星ディモルフォスにぶつかった速さ（2022年9月26日）", f"秒速約{F['D_V']}km", f"時速にすると約{n(F['D_KMH'])}km", "NASA・ESA"),
        ("「はやぶさ2」が小惑星トリフネのすぐ横を通りすぎた速さ（2026年7月5日）", f"秒速約{F['H2_V']}km", f"トリフネの中心から約{F['H2_DIST']}mの場所を通った", "JAXA"),
    ]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>" for a, b, c, d in rows)
    return ('<div class="tbl-scroll"><table><thead><tr><th>できごと</th><th>速さ</th><th>メモ</th><th>出どころ</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>')


FAQ = [
    ("このゲームは、どうやって遊びますか？",
     "「スタート」をおして、画面を指で左右になぞると、まもり船が指を追いかけて動きます。たまは自動で出ます（設定で、タップしたときだけ出すようにもできます）。"
     "パソコンでは、矢印キーの左右で動かし、スペースキーでたまを出せます。岩が地球の大気の線をこえると、地球のシールドが1つへります。"
     f"シールドは{K['LIFE']}こ。5つのウェーブをまもりきるとクリアです。"),
    ("動いている岩に、なかなか当たりません。コツはありますか？",
     "たまがとどくまでの間に、岩は先へ動いています。だから、岩が「今いる場所」の真下ではなく、岩が「これから来る場所」の真下でうつのがコツです。これを「見こし射撃」といいます。"
     "「見こしガイド」をオンにすると、いちばん地球に近い岩について、どこでうてば当たるかが▼の印で出ます。下の実験モードでは、角度を自分で決めてたしかめられます。"),
    ("見こし角は、どうやって計算しますか？",
     "的が真横に動くとき、sin（見こし角）＝的の速さ÷たまの速さ です。的の進む向きがななめのときは、sin（見こし角）＝的の速さ×sin（的の進む向き）÷たまの速さ になります。"
     f"たとえば、たまが秒速{LB['bulletV']}m、的が秒速{LB['targetV']}mで真横に動くなら、見こし角は約{L_DEF['deg']:.1f}°です。"
     "おもしろいことに、この角度は、的までのきょりには関係しません。"),
    ("本物の小惑星も、うち落として地球をまもるのですか？",
     "いいえ。今ためされているのは、こわすのではなく、何年も前に見つけて、進む道（軌道）をほんの少しだけずらす方法です。"
     f"NASA の探査機 DART は、2022年9月26日に、直径約{F['DIM']}mの小惑星ディモルフォスに秒速約{F['D_V']}kmでぶつかり、"
     f"ディモルフォスが相手の小惑星のまわりを1周する時間を約{F['D_DP']:.0f}分短くしました。うち落とすのは、このゲームの中だけの設定です。"),
    ("地球にぶつかりそうな小惑星は、今あるのですか？",
     "NASA は、「大きさ140m以上の小惑星で、これから100年のあいだに地球にぶつかる可能性が大きいものは、知られていない」と説明しています。"
     f"ただし、140m以上の小惑星は、まだ半分より少ない数（NASA の図の数字で計算すると約{F['INF140_PCT']:.0f}%）しか見つかっていないと考えられています。だから、今も毎晩、望遠鏡でさがしつづけています。"),
    ("小さいかけらが「流れ星」になるのは、本当ですか？",
     "本当です。宇宙から来た小さな岩やちりが、地球の大気に速いスピードで入ると、光って燃えつきます。これが流星（流れ星）です。"
     f"NASA によると、流星のもとになる物質は、1日に約{n(F['MET_KG'])}kgも地球に落ちてきていると見つもられています。燃えつきずに地面まで落ちてきたものを「いん石」とよびます。"),
    ("このゲームは、どこまで本物に近いですか？",
     "見こし射撃の計算（実験モード）は、たまと的がまっすぐ同じ速さで進むときの、正しい式を使っています。"
     "いっぽう、ゲームの岩の大きさ・速さ・割れ方・点数は、遊びやすいように決めた設定（めやす）で、本物の小惑星の数字ではありません。"
     "本物の宇宙では、たまも岩も重力で曲がって進み、小惑星はたまで割れるようなものでもありません。くわしくは、解説の「ゲームと本物のちがい」を見てください。"),
]
REL = [("gravity", "🪐", "重力シミュレーター"), ("taiyoukei-tsukuru", "☀️", "自分だけの太陽系を作ろう"),
       ("rocket-uchiage", "🚀", "次のロケット打ち上げカウントダウン"), ("houbutsu-undou", "🎯", "放物運動のシミュレーター"),
       ("curling-game", "🥌", "カーリングゲーム シミュレーター"), ("soccer-dribble", "⚽", "サッカー ドリブルゲーム")]

QUIZ = [
    ("問1　右へ動いている岩に当てたい。たまは、岩の「今いる場所」と「これから来る場所」の、どちらに向けてうつ？",
     "<b>これから来る場所</b>。たまがとどくまでの間に、岩は先へ進んでいます。動く先をねらうことを「見こし射撃」といいます。"),
    (f"問2　たまの速さが秒速{LB['bulletV']}m、的が秒速{LB['targetV']}mで真横に動いています。きょりを{LB['dist']}mから{LB['dist'] * 2}mにすると、見こし角はどうなる？",
     f"<b>変わらない（約{L_DEF['deg']:.1f}°のまま）</b>。角度は「的の速さ÷たまの速さ」だけで決まります。変わるのは、当たるまでの時間（{L_DEF['time']:.2f}秒→{L_FAR['time']:.2f}秒）と、"
     f"その間に的が進むきょり（{L_DEF['leadDist']:.0f}m→{L_FAR['leadDist']:.0f}m）です。"),
    ("問3　宇宙から来た小さな岩が、大気で光って燃えつきるものを何という？　地面まで落ちてきたものは？",
     "光って見えるものが<b>流星（流れ星）</b>、地面まで落ちてきたものが<b>いん石</b>です。宇宙をただよっている間は「流星体」とよびます。"),
    ("問4　探査機 DART は、小惑星ディモルフォスをどうした？",
     f"<b>ぶつかって、進む道を少しだけ変えた</b>。こわしたのではありません。相手の小惑星のまわりを1周する時間が、{F['D_P0'][0]}時間{F['D_P0'][1]}分から約{F['D_DP']:.0f}分短くなりました。"),
    ("問5　小惑星から地球をまもるために、いちばん大事なことは？",
     "<b>早く見つけること</b>。何年も前に見つかれば、ほんの少し軌道をずらすだけで、地球のそばを通りすぎるようにできます。だから、世界中の望遠鏡で毎晩さがしています。"),
]

ARTICLE = f"""
<h2>このゲームのしくみ・あそび方</h2>
<ol>
<li><b>スタートする</b>：「スタート」をおす（または画面をタップする）と、ウェーブ1がはじまります。</li>
<li><b>まもり船を動かす</b>：画面を指で左右になぞると、まもり船が指を追いかけます。パソコンは矢印キーの左右（または A・D キー）でも動かせます。</li>
<li><b>岩をうち落とす</b>：たまは自動で出ます。「たまを自動で出す」をオフにすると、タップ（スペースキー）したときだけ出ます。</li>
<li><b>地球をまもる</b>：岩が大気の線をこえると、地球のシールドが1つへります。{K['LIFE']}こ全部なくなると、ゲームオーバーです。</li>
<li><b>5つのウェーブ</b>：岩を全部かたづけると、次のウェーブへ。まもりきるたびに、残りのシールド1つにつき{K['BONUS']}点のボーナスが入ります。</li>
</ol>
<p>「🤖 お手本を見る」をおすと、コンピューターが見こし射撃で遊ぶようすを見られます。画面をさわると、自分の操作にもどります。</p>

<h2>岩のしゅるいとウェーブ（ゲームの設定）</h2>
{type_table()}
{wave_table()}

<h2>動く的に当てるコツ：見こし射撃</h2>
<p>たまは、うった瞬間に的にとどくわけではありません。とどくまでに時間がかかります。その間に、的は先へ動いてしまいます。
だから、的が「今いる場所」をねらうと、たまは的の<b>うしろ</b>を通りすぎます。当てるには、的が「これから来る場所」をねらいます。これが<b>見こし射撃</b>です。</p>
<p>たまと的が同じ時間だけ進んで、同じ場所で出会えばよいので、三角形を考えると次の式になります。</p>
<p style="text-align:center;font-weight:800">sin（見こし角）＝ 的の速さ × sin（的の進む向き） ÷ たまの速さ</p>
<p>的が真横（90°）に動くときは、sin（見こし角）＝的の速さ÷たまの速さ です。
実験モードのはじめの設定（たま 秒速{LB['bulletV']}m、的 秒速{LB['targetV']}m、きょり{LB['dist']}m）では、見こし角は約{L_DEF['deg']:.1f}°。
うってから{L_DEF['time']:.2f}秒後に、的がはじめの場所から{L_DEF['leadDist']:.0f}m進んだところで当たります。</p>
{lead_table()}
<h3>きょりを変えても、角度は同じ</h3>
<p>式の中に「きょり」は出てきません。きょりを2倍の{LB['dist'] * 2}mにしても、見こし角は約{L_FAR['deg']:.1f}°のままです。
変わるのは、当たるまでの時間（{L_FAR['time']:.2f}秒）と、その間に的が進むきょり（{L_FAR['leadDist']:.0f}m）です。どちらも、ちょうど2倍になります。</p>
<h3>的のほうが速いと、当てられないこともある</h3>
<p>的の速さ×sin（的の進む向き）が、たまの速さより大きいと、sin が1をこえてしまい、答えがありません。どの向きにうっても、たまは的に追いつけません。実験モードで、的をたまより速くして、たしかめてみましょう。</p>
<h3>ゲームの中の見こし</h3>
<p>このゲームでは、たまは真上にしか飛びません。そこで、角度のかわりに「どこでうつか」を見こします。
たまは上へ{K['BV']}めもり/秒、岩は下へ動くので、高さの差が{G_DY}めもりあるとき、たまが中くらいの岩（下へ{T['M']['vy']}めもり/秒）にとどくまで約{G_T:.2f}秒かかります。
その間に、岩が横へ{G_VX}めもり/秒で動いていれば、約{G_DX:.0f}めもりずれます。だから、岩の真下から、進む向きに約{G_DX:.0f}めもり先でうつと当たります。「見こしガイド」の▼の印は、この計算で出しています。</p>

<h2>本物の小惑星は、どのくらいの大きさ？ いくつ見つかっている？</h2>
<p>小惑星は、太陽のまわりを回る、岩や金属でできた小さな天体です。多くは、火星と木星の間の「小惑星帯」にあります。
いちばん大きいベスタは直径約{F['VESTA']}km。小さいものは10mより小さいものまであります。全部の小惑星を合わせても、重さは月より軽いと考えられています。</p>
<p>小惑星のうち、地球の軌道から約4,800万km（3000万マイル）以内に近づく軌道を回るものを、すい星と合わせて「地球近傍天体（NEO）」とよびます。NASA の研究所（JPL）が、見つかった数を毎日まとめています。</p>
{fact_table()}
<p>大きい小惑星ほど、ぶつかったときの害が大きいので、先にさがされてきました。1km以上のものは、ほとんど見つかっていると考えられています。
いっぽう、140m以上のものは、NASA の図（{F['INF_DATE']}時点）の数字で計算すると、まだ約{F['INF140_PCT']:.0f}%しか見つかっていません。</p>
<p>NASA は「大きさ140m以上の小惑星で、これから100年のあいだに地球にぶつかる可能性が大きいものは、知られていない」と説明しています。こわがるための数字ではなく、「まだ見つかっていないものを、早く見つけよう」という数字です。</p>

<h2>本物の小惑星は、どのくらい速い？</h2>
<p>宇宙の岩は、ゲームの岩よりずっと速く動いています。1秒で何kmも進む速さです。</p>
{speed_table()}
<p>2013年のチェリャビンスクの火球では、小惑星は地面にとどく前に空中でばらばらになりましたが、そのときのしょうげきで、たくさんの建物のまどガラスが割れました。
放たれたエネルギーは、TNT火薬 約{F['CH_TNT'] // 10000}万トン分と見つもられています。家くらいの大きさでも、とても速いので、大きなエネルギーを持っているのです。</p>
<p>もっと小さい、砂つぶや小石くらいのものは、大気で光って燃えつきます。これが流れ星です。NASA によると、流星のもとになる物質は、1日に約{n(F['MET_KG'])}kgも地球に落ちてきていると見つもられています。ゲームで「小さいかけら」が流れ星になるのは、これをまねた設定です。</p>

<h2>どうやって見つける？</h2>
<ul>
<li><b>夜空をくり返し写真にとる</b>：地上の望遠鏡で、同じ空を時間をあけて何回もとります。遠くの星は動きませんが、小惑星は少しずつ動きます。動いた点をさがすのです。NASA は、ハワイのパンスターズ（Pan-STARRS）などの望遠鏡の観測をささえています。</li>
<li><b>軌道を計算する</b>：何日も追いかけて位置を測ると、太陽のまわりをどう回っているか（軌道）が計算できます。これで、何十年も先にどこを通るかが分かります。</li>
<li><b>宇宙からさがす</b>：小惑星には、黒っぽくて光をあまりはね返さないものもあります。でも、太陽にあたためられて赤外線を出しています。NASA は、赤外線で小惑星をさがす宇宙望遠鏡「NEO サーベイヤー」を、2027年9月より後に打ち上げる予定です。</li>
</ul>

<h2>どうやってそらす？ 探査機をぶつけた実験「DART」</h2>
<p>地球にぶつかりそうな小惑星が見つかったら、どうするのでしょうか。今ためされているのは、こわすのではなく、<b>進む道を少しだけずらす</b>方法です。何年も前に少しずらせば、そのずれは時間とともに大きくなって、地球のそばを通りすぎるようになります。</p>
<p>これを本当にためしたのが、NASA の探査機 <b>DART（ダート）</b>です。まとは、小惑星ディディモス（直径約{F['DID']}m）のまわりを回る、小さな小惑星ディモルフォス（直径約{F['DIM']}m）。どちらも、地球にぶつかる心配のない小惑星です。</p>
<ul>
<li>2021年11月24日に打ち上げ。2022年9月26日（日本時間では27日の朝）、重さ約{F['D_MASS']}kgの探査機が、秒速約{F['D_V']}kmでディモルフォスにぶつかりました。</li>
<li>ぶつかる前、ディモルフォスは{F['D_P0'][0]}時間{F['D_P0'][1]}分でディディモスを1周していました。ぶつかったあとは{F['D_P1'][0]}時間{F['D_P1'][1]}分になりました（NASA の2022年10月の発表：{F['D_FIRST']}分±{F['D_FIRST_E']}分短くなった）。</li>
<li>その後のくわしい観測をまとめた論文では、短くなった時間は{F['D_DP']}分±{F['D_DP_E']}分です。もとの1周の時間の約{F['D_PCT']:.1f}%にあたります。</li>
<li>NASA が「成功」と決めていた目標は{F['D_MIN_S']}秒以上。結果は、その約{F['D_TIMES']:.0f}倍でした。</li>
<li>探査機がただおしただけなら、変化は約{F['D_EXP']}分と計算されていました。じっさいにはその何倍も変わったのは、ぶつかったときに飛び出した岩やちりが、ロケットのふん射のように小惑星をおし返したからだと考えられています。</li>
</ul>
<p>DART も、見こし射撃をしています。秒速{F['D_V']}kmで飛びながら、動いている直径約{F['DIM']}mの的に当てるには、的が「これから来る場所」に向かって飛ばなければなりません。</p>
<h3>そのあとを調べる探査機たち</h3>
<ul>
<li><b>Hera（ヘラ）</b>：ヨーロッパ宇宙機関（ESA）の探査機です。DART がぶつかったあとのディモルフォスを調べるために、2024年10月に打ち上げられました。ESA の2026年11月11日の発表では、ふたごの小惑星に着いて、{F['HERA_NEAR'][0]}〜{F['HERA_NEAR'][1]}kmのきょりから調べはじめています。ESA の資料では、ディモルフォスの直径は約{F['DIM_ESA']}m、ディディモスは約{F['DID_ESA']}mとされています。</li>
<li><b>はやぶさ2</b>：日本（JAXA）の探査機です。小惑星リュウグウのかけらを2020年12月に地球にとどけたあとも、旅をつづけています。2026年7月5日には、小惑星トリフネ（平均の直径 約{F['H2_SIZE']}m）の中心から約{F['H2_DIST']}mの場所を、秒速約{F['H2_V']}kmで通りすぎました。JAXA は、この成功を「探査機を小惑星にぶつけて軌道を変える方法の技術を手に入れたことになる」と説明しています。このときの観測で、トリフネの位置の分かり方も、{F['H2_E0']}kmの幅から{F['H2_E1']}kmの幅まで、ずっと正確になりました。</li>
</ul>

<h2>ゲームと本物のちがい（設定・めやす）</h2>
<ul>
<li>ゲームの岩の大きさ・速さ・割れ方・点数・シールドの数・ウェーブは、すべて遊びやすいように決めた<b>設定（めやす）</b>です。本物の小惑星の数字ではありません。</li>
<li>本物の計画では、小惑星を「うち落とす」ことはしません。早く見つけて、進む道を少しずらします。</li>
<li>ゲームでは、たまも岩もまっすぐ同じ速さで進みます。本物の宇宙では、太陽や地球の重力で、進む道が曲がります。</li>
<li>ゲームでは、小さいかけらだけが流れ星になります。本物では、どのくらいの大きさまで燃えつきるかは、岩の材料・速さ・入ってくる角度で変わります。</li>
<li>まもり船は、岩に当たってもこわれない設定です。地球の絵の大きさも、岩や船とくらべて正しい大きさではありません。</li>
<li>実験モードの「m」「秒速」は、計算のための数字です。式（sin の関係）は、単位が何でも同じように成り立ちます。</li>
</ul>

<h2>たしかめクイズ</h2>
<div class="si-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>まとめ：動く先をねらう。そして、早く見つける</h2>
<p>動く的に当てるには、的が「これから来る場所」をねらいます。見こす角度は、的の速さとたまの速さの比で決まります。
本物の小惑星では、うち落とすのではなく、早く見つけて、少しだけ道をずらします。DART は、それが本当にできることを、{F['D_DP']:.0f}分という数字でしめしました。
上のゲームで、岩の動く先を読む感覚をつかんだら、実験モードで角度をたしかめてみましょう。</p>
"""

REFS = [
    f"NASA/JPL CNEOS（地球近傍天体研究センター）“Discovery Statistics – Cumulative Totals” https://cneos.jpl.nasa.gov/stats/totals.html "
    f"（{F['CNEOS_DATE']}の行：地球近傍小惑星 {n(F['NEA'])}、約140m以上 {n(F['NEA140'])}、約1km以上 {n(F['NEAKM'])}、PHA {n(F['PHA'])}。数は毎日ふえます）",
    f"NASA Science “Near-Earth Asteroids” https://science.nasa.gov/planetary-defense/near-earth-asteroids/ "
    f"（{F['INF_DATE']}時点の図：140m以上は {n(F['INF140'])}こ見つかり、あと約{n(F['INF140_LEFT'])}こ。1km以上は {F['INFKM']}こ見つかり、あと約{F['INFKM_LEFT']}こ。「見つかった割合」はこの2つの数から計算しました）",
    "NASA Science “Planetary Defense Overview” https://science.nasa.gov/planetary-defense-overview/ "
    "（地球近傍天体＝地球の軌道から3000万マイル（NASA の Asteroid Facts では4800万km）以内に近づく小惑星・すい星。140mより大きい小惑星で、これから100年のあいだに地球にぶつかる可能性が大きいものは知られていない。Pan-STARRS などの望遠鏡による観測）",
    f"NASA Science “Asteroid Facts” https://science.nasa.gov/solar-system/asteroids/facts/ "
    f"（いちばん大きいベスタは直径約{F['VESTA']}km、小さいものは10m未満。小惑星帯に1kmより大きいものが{F['BELT_LO']}万〜{F['BELT_HI']}万こ。全部合わせた重さは月より軽い。C型・S型・M型）",
    f"NASA Science “Meteors &amp; Meteorites Facts” https://science.nasa.gov/solar-system/meteors-meteorites/facts/ "
    f"（流星体・流星・いん石のちがい。1日に約48.5トン（{n(F['MET_KG'])}kg）の物質が地球に落ちる。チェリャビンスクの火球：秒速{F['CH_V']}km以上、TNT 約{n(F['CH_TNT'])}トン分）",
    "NASA Science “Five Years After the Chelyabinsk Meteor, NASA Leads Efforts in Planetary Defense” https://science.nasa.gov/solar-system/five-years-after-the-chelyabinsk-meteor-nasa-leads-efforts-in-planetary-defense/ "
    f"（家くらいの大きさの小惑星が、地上{F['CH_ALT_MI']}マイル（約{F['CH_ALT_KM']:.0f}km）の高さでばらばらになった。140m以上の小惑星を90%以上見つけることが目標）",
    "NASA（2022年10月11日）“NASA Confirms DART Mission Impact Changed Asteroid’s Motion in Space” https://www.nasa.gov/news-release/nasa-confirms-dart-mission-impact-changed-asteroids-motion-in-space/ "
    f"（1周 {F['D_P0'][0]}時間{F['D_P0'][1]}分→{F['D_P1'][0]}時間{F['D_P1'][1]}分、{F['D_FIRST']}分±{F['D_FIRST_E']}分。成功の目標は{F['D_MIN_S']}秒以上。時速約{n(F['D_KMH'])}kmでぶつかった。どちらの小惑星も地球に害はない）",
    f"NASA Science “DART” https://science.nasa.gov/mission/dart/ （2021年11月24日打ち上げ、2022年9月26日にぶつかった。ディモルフォスの直径 約{F['DIM']}m、ディディモス 約{F['DID']}m）",
    "Thomas, C. A. ほか (2023) “Orbital period change of Dimorphos due to the DART kinetic impact”, Nature 616: 448–451 https://pmc.ncbi.nlm.nih.gov/articles/PMC10115635/ "
    f"（1周の時間の変化 −{F['D_DP']}±{F['D_DP_E']}分。探査機の運動量だけなら約{F['D_EXP']}分。2022年9月26日 23時14分（世界時）にぶつかった）",
    "ESA（2026年11月11日）“Hera spacecraft in ‘rectangular orbit’ around target asteroids” https://www.esa.int/articles/about-us/directorates/operations/space-safety/hera/hera-spacecraft-in-rectangular-orbit-around-target-asteroids "
    f"（Hera が小惑星に着き、{F['HERA_NEAR'][0]}〜{F['HERA_NEAR'][1]}kmから観測。ディディモス 約{F['DID_ESA']}m、ディモルフォス 約{F['DIM_ESA']}m。DART は{F['D_MASS']}kg・秒速{F['D_V']}km、1周の時間は約33分短くなった）。"
    "打ち上げ：ESA “Planetary defence mission Hera heading for deflected asteroid” https://www.esa.int/Newsroom/Press_Releases/Planetary_defence_mission_Hera_heading_for_deflected_asteroid",
    "JAXA はやぶさ2拡張ミッションチーム（2026年7月30日）「小惑星探査機『はやぶさ2』による小惑星『トリフネ』フライバイに関する記者説明会資料」 https://www.hayabusa2.jaxa.jp/enjoy/material/press/Hayabusa2_Press_20260730.pdf "
    f"（2026年7月5日、トリフネの中心から約{F['H2_DIST']}m、相対速度 約{F['H2_V']}km/s。平均直径 約{F['H2_SIZE']}m。軌道の推定のはば {F['H2_E0']}km→{F['H2_E1']}km。地球防衛についての所見）",
    "NASA Science “NEO Surveyor” https://science.nasa.gov/mission/neo-surveyor/ （赤外線で地球近傍天体をさがす宇宙望遠鏡。打ち上げは2027年9月より後の予定）",
    f"ゲームの数字（岩の半径・こわすのに当てる数・速さ・点数、たまの速さ{K['BV']}めもり/秒、たまの間かく{K['FIRE']}秒、シールド{K['LIFE']}こ、ウェーブの中身、ボーナス）と、"
    f"実験モードのはじめの数字（たま 秒速{LB['bulletV']}m・的 秒速{LB['targetV']}m・きょり{LB['dist']}m・的の半径{K['LAB_R']}m）は、このページで決めた設定（めやす）です。見こし角の式は、三角形の正弦定理から出したものです。",
]

STAGE = r"""
<style>
.panel h2.si-h{margin:24px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.si-h:first-child{margin-top:0}
#siWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #0f172a;background:#050816;max-width:440px;margin:0 auto}
#siMain{display:block;width:100%;aspect-ratio:2/3;touch-action:pan-y;cursor:pointer;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;outline:none}
#siMain.play{touch-action:none;cursor:grab}
.si-hud{position:absolute;left:8px;top:8px;font-size:12.5px;font-weight:800;color:#e2e8f0;background:rgba(15,23,42,.72);border-radius:10px;padding:6px 10px;line-height:1.55;pointer-events:none;box-shadow:0 0 0 1px rgba(148,163,184,.3) inset;overflow-wrap:anywhere;white-space:pre-line;width:fit-content;max-width:calc(100% - 116px);font-variant-numeric:tabular-nums}
.si-ov{position:absolute;right:8px;top:8px;display:flex;gap:6px}
.si-ov button{border:0;border-radius:999px;background:rgba(15,23,42,.8);color:#fff;font:inherit;font-weight:800;font-size:15px;width:44px;height:40px;padding:0;cursor:pointer;box-shadow:0 0 0 1px rgba(148,163,184,.35) inset}
.si-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.si-stat{font-size:13.5px;font-weight:800;color:#1e1b4b;background:#e0e7ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.7;overflow-wrap:anywhere}
.si-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.si-ctrl .btn{width:auto;padding:11px 16px;min-height:46px}
.si-ctrl .btn:disabled{opacity:.45;cursor:default}
.si-sl{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px 18px;margin-top:10px}
.si-sl div{min-width:0}
.si-sl label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:13px}
.si-sl label b{font-size:13.5px;color:#4338ca;font-variant-numeric:tabular-nums;text-align:right;overflow-wrap:anywhere}
.si-sl input[type=range]{width:100%;height:32px;accent-color:#4f46e5}
.si-sl small{display:block;font-size:12px;color:var(--ink-2);line-height:1.5;min-height:1.5em}
.si-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.si-chips button,.si-chips label{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px;display:inline-flex;align-items:center;gap:6px}
.si-chips button.on{background:#e0e7ff;border-color:#4f46e5;color:#312e81}
.si-chips label input{accent-color:#4f46e5;width:16px;height:16px;margin:0}
.si-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;align-self:center}
.si-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:4px}
.si-sum div{background:#e0e7ff;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.si-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.si-sum b{display:block;font-size:19px;color:#312e81;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.si-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.si-note{font-size:13.5px;color:var(--ink);background:#e0e7ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7;overflow-wrap:anywhere}
#siLab{display:block;width:100%;aspect-ratio:16/10;border-radius:14px;background:#0b1026;touch-action:pan-y}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:560px}
.si-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.si-quiz summary{cursor:pointer;font-weight:700}
.si-quiz p{margin:8px 0 2px}
@media (max-width:760px){.si-sum{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#siLab{aspect-ratio:1/1}.si-sl{grid-template-columns:1fr}.si-ctrl .btn{padding:11px 13px}.si-sum b{font-size:17px}.si-hud{font-size:11.5px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="si-h">① 地球をまもる（シューティング）</h2>
    <div id="siWrap">
      <canvas id="siMain" tabindex="0" aria-label="宇宙の絵。下に地球、その上にまもり船。上から小惑星のかけらが落ちてきます"></canvas>
      <div class="si-hud" id="siHud"></div>
      <div class="si-ov"><button type="button" id="siSnd" aria-pressed="false" aria-label="音：オフ" title="音">🔇</button><button type="button" id="siPause" aria-label="一時停止" title="一時停止">⏸</button></div>
    </div>
    <p class="si-hint">👆 画面を<b>左右になぞる</b>と、まもり船が指を追いかけます（遊んでいる間、画面の上ではページは動きません）。⌨️ パソコンは <b>← →</b> キー、スペースキーでたま、P キーで一時停止。</p>
    <p class="si-stat" id="siStat" aria-live="polite"></p>
    <div class="si-ctrl">
      <button class="btn btn-primary" id="siStart" type="button">▶ スタート</button>
      <button class="btn btn-ghost" id="siAuto" type="button">🤖 お手本を見る</button>
    </div>
    <div class="si-chips">
      <span class="si-lab">設定</span>
      <label><input type="checkbox" id="oFire" checked>たまを自動で出す</label>
      <label><input type="checkbox" id="oGuide" checked>見こしガイド（▼の印）</label>
    </div>
    <p class="si-hint">※ 岩の大きさ・速さ・点数・ウェーブの数は、ゲーム用に決めた<b>設定（めやす）</b>です。小さいかけらは、地球にとどいても大気で燃えて流れ星になります（シールドはへりません）。</p>

    <h2 class="si-h">② 今回の結果</h2>
    <div class="si-sum">
      <div><span>スコア</span><b id="rScore">—</b><small id="rScoreS">これまでの最高 —</small></div>
      <div><span>こわした岩</span><b id="rKill">—</b><small id="rKillS">割れてできた岩もふくむ</small></div>
      <div><span>命中率</span><b id="rAcc">—</b><small id="rAccS">当たった数÷うった数</small></div>
      <div><span>地球にとどいた岩</span><b id="rHit">—</b><small id="rHitS">流れ星になった数 —</small></div>
    </div>
    <p class="si-note" id="siNote">まだ遊んでいません。「スタート」をおしてみましょう。</p>

    <h2 class="si-h">③ 実験モード：動く的に当てる「見こし射撃」</h2>
    <canvas id="siLab" aria-label="下にうつ人、上に動く的。ねらう線、的の進む線、当たる場所が図で出ます"></canvas>
    <div class="si-sl">
      <div><label for="lAim"><span>🎯 ねらう角度（自分で決める）</span><b id="lAimT"></b></label><input type="range" id="lAim" min="-20" max="80" step="0.1" value="0"><small>0°＝的が今いる場所をまっすぐねらう。＋は右（的の進む先）へ</small></div>
      <div><label for="lVb"><span>たまの速さ</span><b id="lVbT"></b></label><input type="range" id="lVb" min="60" max="600" step="5" value="300"></div>
      <div><label for="lVt"><span>的の速さ</span><b id="lVtT"></b></label><input type="range" id="lVt" min="0" max="400" step="5" value="120"></div>
      <div><label for="lD"><span>的までのきょり</span><b id="lDT"></b></label><input type="range" id="lD" min="100" max="800" step="10" value="400"></div>
      <div><label for="lA"><span>的の進む向き</span><b id="lAT"></b></label><input type="range" id="lA" min="30" max="150" step="1" value="90"><small>90°＝真横。小さいと近づきながら、大きいと遠ざかりながら</small></div>
    </div>
    <div class="si-ctrl">
      <button class="btn btn-primary" id="lGo" type="button">▶ うつ</button>
      <button class="btn btn-ghost" id="lAns" type="button">💡 答えの角度にする</button>
    </div>
    <div class="si-chips" id="lPre"><span class="si-lab">くらべる例</span><button type="button" data-k="base">はじめの設定</button><button type="button" data-k="far">きょりを2倍に</button><button type="button" data-k="fast">的を2倍速く</button><button type="button" data-k="come">ななめに近づく的</button><button type="button" data-k="over">たまより速い的</button></div>
    <p class="si-note" id="lNote"></p>
    <p class="si-hint">※ 実験モードの「m」「秒速」は、計算のための設定です。たまも的も、まっすぐ同じ速さで進むとしています。</p>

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
  const rad = d => d * Math.PI / 180, deg = r => r * 180 / Math.PI;
  const r3 = v => Math.round(v * 1000) / 1000;
  const W = K.W, H = K.H, TY = K.TYPES, NW = K.WAVES.length, TAU = Math.PI * 2;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  const calm = () => !!(MQ && MQ.matches);
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  const vr = (a, b) => a + (b - a) * Math.random();   // 絵だけに使う乱数

  // ゲームの動きに使う乱数（たねを決めると、同じ出方になる）
  let seed = (Date.now() ^ 0x9e3779b9) >>> 0;
  function rnd() { seed = (seed + 0x6D2B79F5) >>> 0; let t = seed; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }
  const rr = (a, b) => a + (b - a) * rnd();

  // ---------- 見こし射撃の計算 ----------
  // うつ人は原点、的はまっすぐ前の dist。angle＝的の進む向き（90＝真横、小さい＝近づく、大きい＝遠ざかる）
  function tv(o) { const a = rad(o.angle == null ? 90 : +o.angle), v = +o.targetV; return [v * Math.sin(a), -v * Math.cos(a)]; }
  function leadCalc(o) {
    const vb = +o.bulletV, vt = +o.targetV, D = +o.dist, V = tv(o);
    if (!(vb > 0) || !(D > 0) || !(vt >= 0)) return { ok: false };
    const A = vt * vt - vb * vb, B = 2 * D * V[1], C = D * D; let t = null;
    if (Math.abs(A) < 1e-12) { if (B < 0) t = -C / B; }
    else { const q = B * B - 4 * A * C; if (q >= 0) { const s = Math.sqrt(q), c = [(-B - s) / (2 * A), (-B + s) / (2 * A)].filter(x => x > 1e-9).sort((x, y) => x - y); if (c.length) t = c[0]; } }
    if (t == null) return { ok: false };
    const hx = V[0] * t, hy = D + V[1] * t;
    return { ok: true, deg: deg(Math.atan2(hx, hy)), time: t, hitX: hx, hitY: hy, leadDist: vt * t, bulletDist: vb * t };
  }
  // aim（度）の向きにうったとき、たまと的がいちばん近づく時こく・きょり・たまが的の前を通ったか
  function shotCalc(o) {
    const vb = +o.bulletV, D = +o.dist, V = tv(o), ph = rad(+o.aim || 0), ux = vb * Math.sin(ph), uy = vb * Math.cos(ph);
    const rx = V[0] - ux, ry = V[1] - uy, r2 = rx * rx + ry * ry, tca = r2 > 1e-12 ? Math.max(0, -(D * ry) / r2) : 0;
    const dx = rx * tca, dy = D + ry * tca, miss = Math.hypot(dx, dy), vt = Math.hypot(V[0], V[1]) || 1;
    return { miss, tca, ahead: (-dx * V[0] - dy * V[1]) / vt > 0, hit: miss <= K.LAB_R };
  }

  // ---------- ゲームの状態 ----------
  const g = { mode: 'ready', t: 0, score: 0, life: K.LIFE, wave: 0, queue: [], spawnT: 0, gap: 0, rocks: [], bullets: [], cool: 0,
    ship: { x: W / 2, tx: W / 2, vx: 0, kick: 0 }, shots: 0, hits: 0, kills: 0, burned: 0, reached: 0, flash: 0, shake: 0, banner: null,
    auto: false, autofire: true, guide: true, sound: false, fireOnce: false, rot: 0, best: 0, last: null, burnMsg: 0, dirty: true };
  const PT = [], TX = [], RING = [];
  const inp = { id: null, keys: {} };
  const LSK = 'shimulabo_shooting_inseki_v1';
  try { const b = JSON.parse(localStorage.getItem(LSK) || 'null'); if (b && typeof b === 'object') g.best = +b.best || 0; } catch (_) {}
  const saveBest = () => { try { localStorage.setItem(LSK, JSON.stringify({ best: g.best })); } catch (_) {} };

  // ---------- 音（はじめはオフ） ----------
  let AC = null;
  function beep(f, d, type, vol, f2) {
    if (!g.sound) return;
    try {
      AC = AC || new (window.AudioContext || window.webkitAudioContext)();
      const o = AC.createOscillator(), a = AC.createGain(), t = AC.currentTime;
      o.type = type || 'sine'; o.frequency.setValueAtTime(f, t); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + d);
      a.gain.setValueAtTime(vol || .04, t); a.gain.exponentialRampToValueAtTime(.0001, t + d);
      o.connect(a); a.connect(AC.destination); o.start(t); o.stop(t + d);
    } catch (_) {}
  }

  // ---------- 岩 ----------
  let RID = 0;
  function mkRock(type, x, y, vx, vy) {
    const T = TY[type], nv = 10 + ((Math.random() * 4) | 0), vs = [], cr = [], ck = [];
    for (let i = 0; i < nv; i++) vs.push(vr(.78, 1.12));
    const nc = type === 'S' || type === 'F' ? 1 : 2 + ((Math.random() * 2) | 0);
    for (let i = 0; i < nc; i++) cr.push({ a: vr(0, TAU), d: vr(.1, .55), r: vr(.14, .26) });
    for (let i = 0; i < 5; i++) ck.push({ a: vr(0, TAU), k: vr(-.5, .5), l: vr(.55, .95) });
    return { id: ++RID, type, x, y, vx, vy, r: T.r, hp: T.hp, max: T.hp, ang: vr(0, TAU), spin: (Math.random() < .5 ? -1 : 1) * vr(.3, 1.3) * (type === 'F' ? 2.2 : 1), vs, cr, ck, flash: 0 };
  }
  function spawn(type) {
    const T = TY[type], sp = 1 + K.WSPD * g.wave, vy = T.vy * rr(.9, 1.12) * sp, x = rr(26, W - 26), tx = rr(26, W - 26);
    const time = (K.ATM + T.r + 4) / vy, vx = clamp((tx - x) / time, -vy * .6, vy * .6);
    g.rocks.push(mkRock(type, x, -T.r - 4, vx, vy));
  }
  function startWave(i) {
    g.wave = i; const w = K.WAVES[i], q = [];
    for (const k of ['L', 'M', 'S', 'F', 'Hd']) for (let j = 0; j < w[k]; j++) q.push(k);
    for (let j = q.length - 1; j > 0; j--) { const m = (rnd() * (j + 1)) | 0, t = q[j]; q[j] = q[m]; q[m] = t; }
    g.queue = q; g.spawnT = 1.1; g.gap = 0;
    g.banner = { text: 'ウェーブ ' + (i + 1), sub: i === 0 ? '岩の動く先をねらおう' : (w.Hd && !K.WAVES[i - 1].Hd ? 'かたい岩が出てくる' : (w.F && !K.WAVES[i - 1].F ? 'はやい岩が出てくる' : '岩が速くなる')), t: 0, dur: 2 };
    beep(520, .12, 'triangle', .04, 780); g.dirty = true;
  }
  function start(sd) {
    if (sd != null) seed = sd >>> 0;
    Object.assign(g, { mode: 'play', t: 0, score: 0, life: K.LIFE, rocks: [], bullets: [], cool: 0, shots: 0, hits: 0, kills: 0, burned: 0, reached: 0, flash: 0, shake: 0, fireOnce: false, burnMsg: 0, last: null });
    g.ship.x = g.ship.tx = W / 2; g.ship.vx = 0; PT.length = 0; TX.length = 0; RING.length = 0;
    startWave(0); ui();
  }
  function endGame(clear) {
    g.mode = clear ? 'clear' : 'over'; g.auto = false; inp.id = null;
    const acc = g.shots ? g.hits / g.shots : 0;
    g.last = { clear, score: g.score, wave: g.wave + 1, kills: g.kills, shots: g.shots, hits: g.hits, acc, reached: g.reached, burned: g.burned, life: g.life };
    if (g.score > g.best) { g.best = g.score; g.last.newBest = true; saveBest(); }
    g.banner = { text: clear ? '地球をまもりきった！' : 'ゲームオーバー', sub: 'スコア ' + g.score + (g.last.newBest ? '（新記録）' : ''), t: 0, dur: 1e9 };
    if (clear) { beep(523, .14, 'triangle', .05); setTimeout(() => beep(659, .14, 'triangle', .05), 140); setTimeout(() => beep(784, .3, 'triangle', .05), 280); if (!calm()) for (let i = 0; i < 46; i++) PT.push({ x: vr(20, W - 20), y: vr(60, 260), vx: vr(-40, 40), vy: vr(-70, 20), life: vr(.8, 1.8), max: 1.8, size: vr(1.5, 3.2), col: ['#fde68a', '#a5b4fc', '#6ee7b7', '#f9a8d4'][i % 4], g: 60 }); }
    else beep(220, .5, 'sawtooth', .04, 70);
    ui();
  }

  function sparks(x, y, n, col, sp, life) {
    if (calm()) n = Math.ceil(n / 3);
    for (let i = 0; i < n && PT.length < 260; i++) { const a = vr(0, TAU), v = vr(.25, 1) * sp; PT.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, life: vr(.5, 1) * life, max: life, size: vr(1, 2.8), col, g: 0 }); }
  }
  const DUST = { L: '#d6b98c', M: '#d6b98c', S: '#e7d3b0', F: '#bae6fd', Hd: '#cbd5e1' };
  function destroy(o, idx) {
    const T = TY[o.type]; g.rocks.splice(idx, 1); g.score += T.pt; g.kills++; g.dirty = true;
    sparks(o.x, o.y, 8 + o.r * .7, DUST[o.type], 60 + o.r * 3, .7); sparks(o.x, o.y, 6, '#fde68a', 90, .45);
    RING.push({ x: o.x, y: o.y, r: o.r * .6, max: o.r * 2.4, t: 0, dur: .42, col: '253,230,138' });
    TX.push({ x: o.x, y: o.y, text: '+' + T.pt, t: 0, col: '#fde68a' });
    beep(o.type === 'Hd' ? 110 : 170, .22, 'triangle', .05, 55);
    const kid = o.type === 'L' ? 'M' : (o.type === 'M' || o.type === 'Hd' ? 'S' : null);
    if (kid) for (const s of [-1, 1]) {
      const c = mkRock(kid, o.x + s * o.r * .35, o.y, o.vx + s * rr(18, 36), TY[kid].vy * rr(.95, 1.1) * (1 + K.WSPD * g.wave));
      g.rocks.push(c);
    }
  }
  function reach(o, idx) {
    g.rocks.splice(idx, 1); g.dirty = true;
    if (o.type === 'S') {   // 小さいかけら：大気で燃えて流れ星になる
      g.burned++;
      const d = o.vx >= 0 ? 1 : -1;
      PT.push({ x: o.x, y: o.y, vx: d * 150, vy: 46, life: .7, max: .7, size: 2.4, col: '#fef9c3', g: 0, streak: 30 });
      if (g.burnMsg < 3) { g.burnMsg++; TX.push({ x: clamp(o.x, 50, W - 50), y: o.y - 14, text: '流れ星になった', t: 0, col: '#fef9c3' }); }
      beep(1200, .18, 'sine', .02, 500);
      return;
    }
    g.reached++; g.life--; g.flash = 1; if (!calm()) g.shake = .35;
    RING.push({ x: o.x, y: K.ATM + 6, r: 6, max: 58, t: 0, dur: .6, col: '252,165,165' });
    sparks(o.x, K.ATM + 2, 14, '#fca5a5', 110, .7);
    TX.push({ x: clamp(o.x, 40, W - 40), y: K.ATM - 16, text: 'シールド −1', t: 0, col: '#fecaca' });
    beep(140, .35, 'sawtooth', .05, 60);
    if (g.life <= 0) endGame(false);
  }

  // お手本（自動プレイ）：いちばん先に地球にとどく岩の「これから来る場所」の真下へ行く
  function interceptX(o, fromX) {
    const y0 = K.SHIP_Y - 16; let t = (y0 - o.y) / (K.BV + o.vy); if (t < 0) return null;
    let x = o.x + o.vx * t;
    if (fromX != null) { const tm = Math.max(0, Math.abs(x - fromX) - 4) / K.SHIP_V; x = o.x + o.vx * (t + tm * (K.BV / (K.BV + o.vy))); }
    if (x < o.r) x = 2 * o.r - x; if (x > W - o.r) x = 2 * (W - o.r) - x;
    return clamp(x, 14, W - 14);
  }
  function mostUrgent(all) {
    let best = null, bt = 1e9;
    for (const o of g.rocks) { if (!all && o.type === 'S') continue; if (o.y > K.SHIP_Y - 22) continue; const t = (K.ATM - o.y) / o.vy; if (t < bt) { bt = t; best = o; } }
    return best;
  }
  function autoTarget() { const o = mostUrgent(false) || mostUrgent(true); if (!o) return W / 2; const x = interceptX(o, g.ship.x); return x == null ? g.ship.x : x; }

  // ---------- 1コマ進める ----------
  function sim(dt) {
    g.t += dt; const s = g.ship, k = inp.keys;
    const kd = (k.ArrowRight || k.d ? 1 : 0) - (k.ArrowLeft || k.a ? 1 : 0), x0 = s.x;
    if (g.auto) s.tx = autoTarget();
    if (kd && !g.auto) { s.x = clamp(s.x + kd * K.KEY_V * dt, 14, W - 14); s.tx = s.x; }
    else { const d = s.tx - s.x, m = K.SHIP_V * dt; s.x = clamp(Math.abs(d) <= m ? s.tx : s.x + Math.sign(d) * m, 14, W - 14); }
    s.vx = (s.x - x0) / dt;
    g.cool -= dt;
    if ((g.autofire || g.auto || g.fireOnce || k[' ']) && g.cool <= 0 && g.gap <= 0) {
      g.bullets.push({ x: s.x, y: K.SHIP_Y - 16 }); g.cool = K.FIRE; g.shots++; s.kick = 1; beep(880, .05, 'square', .012, 660);
    }
    g.fireOnce = false;
    for (let i = g.bullets.length - 1; i >= 0; i--) { const b = g.bullets[i]; b.y -= K.BV * dt; if (b.y < -12) g.bullets.splice(i, 1); }
    if (g.queue.length) { g.spawnT -= dt; if (g.spawnT <= 0) { spawn(g.queue.shift()); g.spawnT = K.WAVES[g.wave].gap * rr(.75, 1.25); } }
    for (let i = g.rocks.length - 1; i >= 0; i--) {
      const o = g.rocks[i]; o.x += o.vx * dt; o.y += o.vy * dt; o.ang += o.spin * dt; if (o.flash > 0) o.flash -= dt;
      if (o.x < o.r) { o.x = o.r; o.vx = Math.abs(o.vx); } else if (o.x > W - o.r) { o.x = W - o.r; o.vx = -Math.abs(o.vx); }
      if (o.y > K.ATM) { reach(o, i); if (g.mode !== 'play') return; }
    }
    for (let i = g.bullets.length - 1; i >= 0; i--) {
      const b = g.bullets[i];
      for (let j = g.rocks.length - 1; j >= 0; j--) {
        const o = g.rocks[j], dx = b.x - o.x, dy = b.y - o.y, R = o.r + 3;
        if (dx * dx + dy * dy <= R * R) {
          g.bullets.splice(i, 1); g.hits++; o.hp--; o.flash = .09; sparks(b.x, b.y, 4, '#a5f3fc', 70, .3);
          if (o.hp <= 0) destroy(o, j); else beep(o.type === 'Hd' ? 1500 : 420, .05, o.type === 'Hd' ? 'square' : 'triangle', .025);
          break;
        }
      }
    }
    if (g.gap > 0) { g.gap -= dt; if (g.gap <= 0) startWave(g.wave + 1); }
    else if (!g.queue.length && !g.rocks.length) {
      const bonus = g.life * K.BONUS; g.score += bonus; g.dirty = true;
      if (g.wave + 1 >= NW) { endGame(true); return; }
      g.gap = 2.2; g.banner = { text: 'ウェーブ ' + (g.wave + 1) + ' クリア', sub: 'ボーナス +' + bonus, t: 0, dur: 2 }; beep(660, .12, 'triangle', .04, 990);
    }
  }
  const STARS = [];
  for (let L = 0; L < 3; L++) for (let i = 0; i < [46, 26, 12][L]; i++) STARS.push({ x: Math.random() * W, y: Math.random() * H, L, s: [.7, 1.1, 1.7][L] * vr(.7, 1.2), tw: vr(0, TAU), c: Math.random() < .15 ? '#fde68a' : (Math.random() < .2 ? '#bfdbfe' : '#ffffff') });
  function ambient(dt) {
    const c = calm(), sp = (g.mode === 'play' ? 1 : .45) * (c ? .2 : 1);
    for (const s of STARS) { s.y += [7, 16, 30][s.L] * sp * dt; s.tw += dt * 2; if (s.y > H) { s.y -= H; s.x = Math.random() * W; } }
    g.rot += dt * .012 * (c ? .3 : 1);
    for (let i = PT.length - 1; i >= 0; i--) { const p = PT[i]; p.life -= dt; if (p.life <= 0) { PT.splice(i, 1); continue; } p.vy += (p.g || 0) * dt; p.x += p.vx * dt; p.y += p.vy * dt; }
    for (let i = TX.length - 1; i >= 0; i--) { TX[i].t += dt; if (TX[i].t > 1.1) TX.splice(i, 1); }
    for (let i = RING.length - 1; i >= 0; i--) { RING[i].t += dt; if (RING[i].t > RING[i].dur) RING.splice(i, 1); }
    if (g.flash > 0) g.flash = Math.max(0, g.flash - dt * 2); if (g.shake > 0) g.shake = Math.max(0, g.shake - dt);
    if (g.ship.kick > 0) g.ship.kick = Math.max(0, g.ship.kick - dt * 9);
    if (g.banner) { g.banner.t += dt; if (g.banner.t > g.banner.dur) g.banner = null; }
  }
  function tick(dt) {
    ambient(dt);
    if (g.mode === 'play') { const n = Math.max(1, Math.ceil(dt * 120)); for (let i = 0; i < n && g.mode === 'play'; i++) sim(dt / n); }
    if (g.dirty) { g.dirty = false; hud(); }
  }

  // ---------- 絵 ----------
  const cv = $('siMain'); let ctx = null, SC = 1, BG = null;
  function fit(c) {
    const w = c.clientWidth || 360, h = c.clientHeight || 540, d = Math.min(2, window.devicePixelRatio || 1);
    if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); c._new = true; }
    const x = c.getContext('2d'); x.setTransform(d, 0, 0, d, 0, 0); return { ctx: x, w, h, d };
  }
  function mkBg(pw, ph) {
    const c = document.createElement('canvas'); c.width = pw; c.height = ph; const x = c.getContext('2d'); x.scale(pw / W, ph / H);
    const gr = x.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#04050f'); gr.addColorStop(.55, '#0a0f2c'); gr.addColorStop(1, '#141a47'); x.fillStyle = gr; x.fillRect(0, 0, W, H);
    for (const [bx, by, br, col] of [[70, 120, 150, '124,58,237'], [300, 250, 170, '14,116,144'], [150, 380, 140, '190,24,93'], [330, 60, 110, '37,99,235']]) {
      const n = x.createRadialGradient(bx, by, 0, bx, by, br); n.addColorStop(0, 'rgba(' + col + ',.20)'); n.addColorStop(1, 'rgba(' + col + ',0)'); x.fillStyle = n; x.fillRect(0, 0, W, H);
    }
    for (let i = 0; i < 120; i++) { x.fillStyle = 'rgba(255,255,255,' + vr(.08, .3).toFixed(2) + ')'; x.fillRect(Math.random() * W, Math.random() * H, .7, .7); }
    return c;
  }
  const LAND = [], CLOUD = [];
  for (let i = 0; i < 30; i++) LAND.push({ a: i / 30 * TAU + vr(-.06, .06), d: vr(8, 58), w: vr(16, 44), h: vr(6, 15), c: Math.random() < .3 ? '#65a30d' : (Math.random() < .5 ? '#16a34a' : '#22c55e') });
  for (let i = 0; i < 36; i++) CLOUD.push({ a: i / 36 * TAU + vr(-.05, .05), d: vr(4, 56), w: vr(14, 40), h: vr(3, 7) });
  function drawEarth() {
    const cx = W / 2, cy = K.ECY, R = K.ER;
    for (let i = 0; i < 6; i++) { ctx.strokeStyle = 'rgba(125,211,252,' + (.16 - .025 * i).toFixed(3) + ')'; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(cx, cy, R + 2 + i * 3.6, 0, TAU); ctx.stroke(); }
    ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, R, 0, TAU); ctx.clip();
    const gr = ctx.createLinearGradient(0, cy - R, 0, H); gr.addColorStop(0, '#38bdf8'); gr.addColorStop(.35, '#2563eb'); gr.addColorStop(1, '#1e3a8a'); ctx.fillStyle = gr; ctx.fillRect(0, cy - R, W, H - (cy - R));
    const blob = (b, rot, col, al) => {
      let th = (b.a + rot) % TAU; if (th < 0) th += TAU; const d = th - Math.PI * 1.5; if (Math.abs(d) > .62) return;
      const px = cx + Math.cos(th) * (R - b.d), py = cy + Math.sin(th) * (R - b.d);
      ctx.globalAlpha = al; ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(px, py, b.w, b.h, th + Math.PI / 2, 0, TAU); ctx.fill();
    };
    for (const b of LAND) blob(b, g.rot, b.c, .92);
    for (const b of CLOUD) blob(b, g.rot * 1.9 + 1, '#ffffff', .5);
    ctx.globalAlpha = 1;
    const sh = ctx.createLinearGradient(0, 0, W, 0); sh.addColorStop(0, 'rgba(255,255,255,.10)'); sh.addColorStop(.5, 'rgba(0,0,0,0)'); sh.addColorStop(1, 'rgba(2,6,23,.42)'); ctx.fillStyle = sh; ctx.fillRect(0, cy - R, W, H);
    ctx.restore();
    ctx.strokeStyle = 'rgba(186,230,253,.75)'; ctx.lineWidth = 1.4; ctx.beginPath(); ctx.arc(cx, cy, R, 0, TAU); ctx.stroke();
    // 大気の線（ここをこえると「とどいた」）
    ctx.save(); ctx.setLineDash([3, 6]); ctx.strokeStyle = 'rgba(186,230,253,.28)'; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(0, K.ATM); ctx.lineTo(W, K.ATM); ctx.stroke(); ctx.restore();
  }
  const PAL = { L: ['#c8ab84', '#8b6f4e', '#4a3a2a', '#2c2118'], M: ['#bfa27c', '#84694a', '#463726', '#2c2118'], S: ['#d9c3a0', '#977b58', '#52412e', '#2c2118'], F: ['#f0f9ff', '#93c5fd', '#3b5b8a', '#1e3a5f'], Hd: ['#e2e8f0', '#8693a6', '#3b4658', '#1f2937'] };
  function rockPath(o) {
    const p = new Path2D(), nv = o.vs.length;
    for (let i = 0; i < nv; i++) { const a = o.ang + i / nv * TAU, q = o.r * o.vs[i]; if (i) p.lineTo(Math.cos(a) * q, Math.sin(a) * q); else p.moveTo(Math.cos(a) * q, Math.sin(a) * q); }
    p.closePath(); return p;
  }
  function drawRock(o) {
    const r = o.r, pal = PAL[o.type]; ctx.save(); ctx.translate(o.x, o.y);
    if (o.type === 'F') {
      const sp = Math.hypot(o.vx, o.vy) || 1, ux = -o.vx / sp, uy = -o.vy / sp, tl = r * 5.2;
      const tg = ctx.createLinearGradient(0, 0, ux * tl, uy * tl); tg.addColorStop(0, 'rgba(186,230,253,.6)'); tg.addColorStop(1, 'rgba(186,230,253,0)');
      ctx.strokeStyle = tg; ctx.lineWidth = r * 1.5; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(ux * tl, uy * tl); ctx.stroke();
      ctx.lineWidth = r * .5; ctx.strokeStyle = 'rgba(255,255,255,.35)'; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(ux * tl * .6, uy * tl * .6); ctx.stroke();
    }
    const p = rockPath(o), gr = ctx.createRadialGradient(-r * .35, -r * .42, r * .1, 0, 0, r * 1.2);
    gr.addColorStop(0, pal[0]); gr.addColorStop(.55, pal[1]); gr.addColorStop(1, pal[2]); ctx.fillStyle = gr; ctx.fill(p);
    ctx.save(); ctx.clip(p);
    for (const c of o.cr) {
      const a = o.ang + c.a, px = Math.cos(a) * c.d * r, py = Math.sin(a) * c.d * r, q = c.r * r;
      ctx.fillStyle = 'rgba(0,0,0,.26)'; ctx.beginPath(); ctx.arc(px, py, q, 0, TAU); ctx.fill();
      ctx.strokeStyle = 'rgba(255,255,255,.22)'; ctx.lineWidth = 1; ctx.beginPath(); ctx.arc(px, py, q, .2, 1.9); ctx.stroke();
    }
    if (o.type === 'Hd') { ctx.fillStyle = 'rgba(255,255,255,.22)'; ctx.beginPath(); ctx.ellipse(-r * .3, -r * .38, r * .42, r * .13, -.6, 0, TAU); ctx.fill(); }
    if (o.hp < o.max) {
      const nck = Math.ceil((1 - o.hp / o.max) * o.ck.length); ctx.strokeStyle = 'rgba(15,10,5,.6)'; ctx.lineWidth = 1.2; ctx.lineJoin = 'round';
      for (let i = 0; i < nck; i++) { const c = o.ck[i], a = o.ang + c.a; ctx.beginPath(); ctx.moveTo(Math.cos(a) * r * .1, Math.sin(a) * r * .1); ctx.lineTo(Math.cos(a + c.k) * r * .5, Math.sin(a + c.k) * r * .5); ctx.lineTo(Math.cos(a - c.k * .6) * r * c.l * 1.2, Math.sin(a - c.k * .6) * r * c.l * 1.2); ctx.stroke(); }
    }
    ctx.fillStyle = 'rgba(2,6,23,.22)'; ctx.beginPath(); ctx.arc(r * .5, r * .55, r * .95, 0, TAU); ctx.fill();
    ctx.restore();
    ctx.strokeStyle = pal[3]; ctx.lineWidth = 1.2; ctx.stroke(p);
    if (o.flash > 0) { ctx.fillStyle = 'rgba(255,255,255,' + (.42 * o.flash / .09).toFixed(2) + ')'; ctx.fill(p); }
    if (o.max >= 3 && o.hp < o.max) {
      const bw = r * 1.4; ctx.fillStyle = 'rgba(15,23,42,.7)'; ctx.fillRect(-bw / 2, -r - 9, bw, 3.5);
      ctx.fillStyle = o.type === 'Hd' ? '#cbd5e1' : '#fbbf24'; ctx.fillRect(-bw / 2, -r - 9, bw * o.hp / o.max, 3.5);
    }
    ctx.restore();
  }
  function rrect(x, y, w, h, r) { ctx.beginPath(); ctx.moveTo(x + r, y); ctx.lineTo(x + w - r, y); ctx.quadraticCurveTo(x + w, y, x + w, y + r); ctx.lineTo(x + w, y + h - r); ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h); ctx.lineTo(x + r, y + h); ctx.quadraticCurveTo(x, y + h, x, y + h - r); ctx.lineTo(x, y + r); ctx.quadraticCurveTo(x, y, x + r, y); ctx.closePath(); }
  // まもり船：太陽電池のはねを持つ、探査機のような船
  function drawShip() {
    const s = g.ship, tilt = clamp(s.vx / K.SHIP_V, -1, 1) * .22, fl = calm() ? .8 : .65 + Math.random() * .35;
    ctx.save(); ctx.translate(s.x, K.SHIP_Y + s.kick * 1.5); ctx.rotate(tilt);
    const fg = ctx.createLinearGradient(0, 11, 0, 11 + 15 * fl); fg.addColorStop(0, 'rgba(125,211,252,.95)'); fg.addColorStop(1, 'rgba(125,211,252,0)');
    ctx.fillStyle = fg; ctx.beginPath(); ctx.moveTo(-4, 11); ctx.lineTo(0, 11 + 15 * fl); ctx.lineTo(4, 11); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = '#94a3b8'; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(-9, 1); ctx.lineTo(9, 1); ctx.stroke();
    for (const d of [-1, 1]) {
      const px = d === 1 ? 9 : -25; const pg = ctx.createLinearGradient(px, -5, px + 16, 7); pg.addColorStop(0, '#60a5fa'); pg.addColorStop(1, '#1d4ed8');
      ctx.fillStyle = pg; rrect(px, -5, 16, 12, 2); ctx.fill(); ctx.strokeStyle = 'rgba(219,234,254,.8)'; ctx.lineWidth = .8; ctx.stroke();
      ctx.beginPath(); ctx.moveTo(px + 5.3, -5); ctx.lineTo(px + 5.3, 7); ctx.moveTo(px + 10.6, -5); ctx.lineTo(px + 10.6, 7); ctx.moveTo(px, 1); ctx.lineTo(px + 16, 1); ctx.stroke();
    }
    const bg = ctx.createLinearGradient(-8, 0, 8, 0); bg.addColorStop(0, '#f8fafc'); bg.addColorStop(.6, '#cbd5e1'); bg.addColorStop(1, '#64748b');
    ctx.fillStyle = bg; ctx.beginPath(); ctx.moveTo(0, -17); ctx.quadraticCurveTo(8, -9, 7.5, 4); ctx.lineTo(6, 11); ctx.lineTo(-6, 11); ctx.lineTo(-7.5, 4); ctx.quadraticCurveTo(-8, -9, 0, -17); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = '#334155'; ctx.lineWidth = 1; ctx.stroke();
    ctx.fillStyle = '#f59e0b'; ctx.fillRect(-7, 5, 14, 2.4);
    ctx.fillStyle = '#0ea5e9'; ctx.beginPath(); ctx.arc(0, -4, 3.4, 0, TAU); ctx.fill(); ctx.fillStyle = 'rgba(255,255,255,.75)'; ctx.beginPath(); ctx.arc(-1, -5, 1.2, 0, TAU); ctx.fill();
    if (s.kick > 0) { ctx.fillStyle = 'rgba(165,243,252,' + (.7 * s.kick).toFixed(2) + ')'; ctx.beginPath(); ctx.arc(0, -18, 4 + 3 * s.kick, 0, TAU); ctx.fill(); }
    ctx.restore();
  }
  function drawGuide() {
    if (!g.guide || g.mode !== 'play') return;
    const o = mostUrgent(false) || mostUrgent(true); if (!o) return; const x = interceptX(o, null); if (x == null) return;
    const y0 = K.SHIP_Y - 16, t = (y0 - o.y) / (K.BV + o.vy), hy = o.y + o.vy * t;
    ctx.save(); ctx.setLineDash([4, 5]); ctx.lineWidth = 1.2;
    ctx.strokeStyle = 'rgba(253,224,71,.55)'; ctx.beginPath(); ctx.moveTo(o.x, o.y); ctx.lineTo(x, hy); ctx.stroke();
    ctx.strokeStyle = 'rgba(165,243,252,.45)'; ctx.beginPath(); ctx.moveTo(x, y0); ctx.lineTo(x, hy); ctx.stroke(); ctx.setLineDash([]);
    ctx.strokeStyle = 'rgba(253,224,71,.8)'; ctx.beginPath(); ctx.arc(x, hy, 5, 0, TAU); ctx.stroke();
    ctx.fillStyle = 'rgba(253,224,71,.9)'; ctx.beginPath(); ctx.moveTo(x - 6, K.SHIP_Y - 36); ctx.lineTo(x + 6, K.SHIP_Y - 36); ctx.lineTo(x, K.SHIP_Y - 27); ctx.closePath(); ctx.fill();
    ctx.restore();
  }
  function label(t, x, y, size, col, al, bold) { ctx.font = (bold === false ? '700 ' : '800 ') + size + 'px ' + FONT; ctx.textAlign = al || 'center'; ctx.lineWidth = 3; ctx.strokeStyle = 'rgba(2,6,23,.7)'; ctx.strokeText(t, x, y); ctx.fillStyle = col || '#fff'; ctx.fillText(t, x, y); }
  function draw() {
    const f = fit(cv); ctx = f.ctx; SC = f.w / W;
    if (!BG || cv._new) { BG = mkBg(cv.width, cv.height); cv._new = false; }
    ctx.save(); ctx.scale(SC, f.h / H);
    ctx.drawImage(BG, 0, 0, W, H);
    if (g.shake > 0) ctx.translate(vr(-1, 1) * g.shake * 7, vr(-1, 1) * g.shake * 7);
    for (const s of STARS) { ctx.globalAlpha = .45 + .4 * Math.sin(s.tw); ctx.fillStyle = s.c; ctx.fillRect(s.x, s.y, s.s, s.s * (s.L === 2 && g.mode === 'play' && !calm() ? 2.2 : 1)); }
    ctx.globalAlpha = 1;
    drawEarth(); drawGuide();
    for (const o of g.rocks) drawRock(o);
    ctx.lineCap = 'round';
    for (const b of g.bullets) {
      ctx.strokeStyle = 'rgba(103,232,249,.28)'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(b.x, b.y); ctx.lineTo(b.x, b.y + 12); ctx.stroke();
      ctx.strokeStyle = '#ecfeff'; ctx.lineWidth = 2.4; ctx.beginPath(); ctx.moveTo(b.x, b.y); ctx.lineTo(b.x, b.y + 8); ctx.stroke();
    }
    drawShip();
    ctx.globalCompositeOperation = 'lighter';
    for (const r of RING) { const q = r.t / r.dur; ctx.strokeStyle = 'rgba(' + r.col + ',' + (.7 * (1 - q)).toFixed(2) + ')'; ctx.lineWidth = 2.5 * (1 - q) + .5; ctx.beginPath(); ctx.arc(r.x, r.y, r.r + (r.max - r.r) * q, 0, TAU); ctx.stroke(); }
    for (const p of PT) {
      const a = clamp(p.life / p.max, 0, 1); ctx.globalAlpha = a;
      if (p.streak) { const sp = Math.hypot(p.vx, p.vy) || 1; ctx.strokeStyle = p.col; ctx.lineWidth = p.size; ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(p.x - p.vx / sp * p.streak, p.y - p.vy / sp * p.streak); ctx.stroke(); }
      else { ctx.fillStyle = p.col; ctx.fillRect(p.x - p.size / 2, p.y - p.size / 2, p.size, p.size); }
    }
    ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
    for (const t of TX) { ctx.globalAlpha = clamp(1.25 - t.t / .9, 0, 1); label(t.text, t.x, t.y - t.t * 26, 12, t.col); }
    ctx.globalAlpha = 1;
    if (g.flash > 0) { const v = ctx.createLinearGradient(0, H * .55, 0, H); v.addColorStop(0, 'rgba(248,113,113,0)'); v.addColorStop(1, 'rgba(248,113,113,' + ((calm() ? .14 : .26) * g.flash).toFixed(3) + ')'); ctx.fillStyle = v; ctx.fillRect(0, 0, W, H); }
    if (g.mode === 'ready' || g.mode === 'pause') {
      ctx.fillStyle = 'rgba(2,6,23,.5)'; ctx.fillRect(0, 0, W, H);
      label(g.mode === 'pause' ? '一時停止中' : 'いん石シューティング', W / 2, 206, 24, '#fff');
      label(g.mode === 'pause' ? 'タップでつづける' : '▶ タップでスタート', W / 2, 246, 17, '#fde68a');
      if (g.mode === 'ready') { label('左右になぞると、まもり船が動きます', W / 2, 284, 12.5, '#e0e7ff', 'center', false); label('岩の「動く先」の下でうつのがコツ', W / 2, 304, 12.5, '#e0e7ff', 'center', false); }
    } else if (g.banner) {
      const b = g.banner, a = b.dur > 100 ? Math.min(1, b.t * 3) : clamp(Math.min(b.t * 4, (b.dur - b.t) * 3), 0, 1);
      ctx.globalAlpha = a;
      if (b.dur > 100) { ctx.fillStyle = 'rgba(2,6,23,.5)'; ctx.fillRect(0, 0, W, H); }
      label(b.text, W / 2, 214, b.dur > 100 ? 24 : 22, '#fff'); if (b.sub) label(b.sub, W / 2, 244, 14, '#fde68a');
      if (b.dur > 100 && b.t > .8) label('「もういちど」でやり直せます', W / 2, 274, 12.5, '#e0e7ff', 'center', false);
      ctx.globalAlpha = 1;
    }
    ctx.restore();
  }

  // ---------- 画面の文字 ----------
  const pct = v => (v * 100).toFixed(1) + '%';
  function hud() {
    $('siHud').textContent = 'スコア ' + g.score + '　ウェーブ ' + (g.wave + 1) + '/' + NW + '\nシールド ' + '●'.repeat(Math.max(0, g.life)) + '○'.repeat(Math.max(0, K.LIFE - g.life));
  }
  function ui() {
    hud(); cv.classList.toggle('play', g.mode === 'play');
    $('siStart').textContent = g.mode === 'ready' ? '▶ スタート' : (g.mode === 'pause' ? '▶ つづける' : '↻ もういちど');
    $('siAuto').textContent = g.auto && g.mode === 'play' ? '✋ お手本をやめる' : '🤖 お手本を見る';
    $('siPause').textContent = g.mode === 'pause' ? '▶' : '⏸'; $('siPause').setAttribute('aria-label', g.mode === 'pause' ? 'つづける' : '一時停止');
    $('siSnd').textContent = g.sound ? '🔊' : '🔇'; $('siSnd').setAttribute('aria-pressed', g.sound ? 'true' : 'false'); $('siSnd').setAttribute('aria-label', g.sound ? '音：オン' : '音：オフ');
    const st = $('siStat');
    if (g.mode === 'ready') st.textContent = '「スタート」をおすと、ウェーブ1がはじまります。全部で' + NW + 'ウェーブ。地球のシールドは' + K.LIFE + 'こです。';
    else if (g.mode === 'play') st.textContent = g.auto ? '🤖 お手本：コンピューターが、岩の「動く先」の下へ先回りしてうっています。画面をさわると、自分の操作にもどります。' : '遊んでいます。岩が大気の線（点線）をこえる前に、うち落としましょう。';
    else if (g.mode === 'pause') st.textContent = '一時停止中です。「つづける」か、画面をタップでもどります。';
    else st.textContent = (g.mode === 'clear' ? '🎉 5つのウェーブをまもりきりました！ ' : 'シールドがなくなりました。ウェーブ' + g.last.wave + 'まで進みました。') + 'スコア ' + g.last.score + '、命中率 ' + pct(g.last.acc) + '。';
    const L = g.last;
    $('rScoreS').textContent = 'これまでの最高 ' + (g.best || '—');
    if (L) {
      $('rScore').textContent = L.score + '点'; $('rKill').textContent = L.kills + 'こ'; $('rAcc').textContent = L.shots ? pct(L.acc) : '—';
      $('rAccS').textContent = L.hits + '発÷' + L.shots + '発'; $('rHit').textContent = L.reached + 'こ'; $('rHitS').textContent = '流れ星になった数 ' + L.burned + 'こ';
      let m = L.clear ? '地球をまもりきりました（残りのシールド ' + L.life + 'こ）。' : 'ウェーブ' + L.wave + 'でシールドがなくなりました。';
      m += L.acc >= .6 ? '命中率が高いです。岩の動く先を、よく読めています。' : (L.acc >= .35 ? '命中率はまずまず。岩の真下ではなく、岩の「これから来る場所」の下でうつと、もっと当たります。' : 'たまの多くが、岩のうしろを通りすぎています。「見こしガイド」の▼の下でうってみましょう。');
      $('siNote').textContent = m;
    }
  }
  function shareText() {
    const L = g.last; if (!L) return 'いん石シューティング：小惑星のかけらをうち落として地球をまもるゲーム。動く的に当てる「見こし射撃」の実験つき。';
    return 'いん石シューティングで' + (L.clear ? '地球をまもりきった！' : 'ウェーブ' + L.wave + 'まで進んだ。') + 'スコア ' + L.score + '点・命中率 ' + pct(L.acc) + '・こわした岩 ' + L.kills + 'こ';
  }

  // ---------- 入力 ----------
  function pos(e) { const r = cv.getBoundingClientRect(); return [(e.clientX - r.left) / r.width * W, (e.clientY - r.top) / r.height * H]; }
  function togglePause(force) {
    if (g.mode === 'play' && force !== false) { g.mode = 'pause'; inp.id = null; } else if (g.mode === 'pause' && force !== true) g.mode = 'play'; ui();
  }
  cv.addEventListener('pointerdown', e => {
    if (g.mode === 'ready') { start(); e.preventDefault(); return; }
    if (g.mode === 'pause') { togglePause(false); e.preventDefault(); return; }
    if (g.mode !== 'play') return;
    if (g.auto) { g.auto = false; ui(); }
    inp.id = e.pointerId; try { cv.setPointerCapture(e.pointerId); } catch (_) {}
    g.ship.tx = clamp(pos(e)[0], 14, W - 14); if (!g.autofire) g.fireOnce = true; e.preventDefault();
  });
  cv.addEventListener('pointermove', e => { if (g.mode !== 'play' || g.auto) return; if (e.pointerType === 'mouse' ? (e.buttons || inp.id === null) : inp.id === e.pointerId) g.ship.tx = clamp(pos(e)[0], 14, W - 14); });
  const up = e => { if (inp.id === e.pointerId) inp.id = null; };
  cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
  cv.addEventListener('contextmenu', e => e.preventDefault());
  const typing = () => { const a = document.activeElement; return !!a && /^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName) && a.type !== 'checkbox'; };
  window.addEventListener('keydown', e => {
    if (typing()) return; const k = e.key.length === 1 ? e.key.toLowerCase() : e.key;
    if (k === 'p') { togglePause(); return; }
    if (g.mode !== 'play') return;
    if (k === 'ArrowLeft' || k === 'ArrowRight' || k === 'a' || k === 'd' || k === ' ') {
      if (g.auto) { g.auto = false; ui(); }
      if (k === ' ' && !inp.keys[' ']) g.fireOnce = true;
      inp.keys[k] = true; e.preventDefault();
    }
  });
  window.addEventListener('keyup', e => { const k = e.key.length === 1 ? e.key.toLowerCase() : e.key; inp.keys[k] = false; });
  window.addEventListener('blur', () => { inp.keys = {}; });
  document.addEventListener('visibilitychange', () => { if (document.hidden) togglePause(true); });
  $('siStart').addEventListener('click', () => { if (g.mode === 'pause') togglePause(false); else start(); });
  $('siAuto').addEventListener('click', () => { if (g.auto) g.auto = false; else { if (g.mode !== 'play') { if (g.mode === 'pause') g.mode = 'play'; else start(); } g.auto = true; } ui(); });
  $('siPause').addEventListener('click', () => togglePause());
  $('siSnd').addEventListener('click', () => { g.sound = !g.sound; ui(); if (g.sound) beep(660, .1, 'triangle', .04); });
  $('oFire').addEventListener('change', e => { g.autofire = e.target.checked; });
  $('oGuide').addEventListener('change', e => { g.guide = e.target.checked; });

  // ---------- 実験モード（見こし射撃） ----------
  const lab = Object.assign({ aim: 0, t: -1, run: false, done: false, show: false, res: null }, K.LAB);
  const LSTAR = []; for (let i = 0; i < 40; i++) LSTAR.push([Math.random(), Math.random(), vr(.6, 1.5)]);
  const lo = () => ({ bulletV: lab.bulletV, targetV: lab.targetV, dist: lab.dist, angle: lab.angle, aim: lab.aim });
  function labLabels() {
    $('lAimT').textContent = (lab.aim > 0 ? '＋' : '') + lab.aim.toFixed(1) + '°'; $('lVbT').textContent = '秒速' + lab.bulletV + 'm'; $('lVtT').textContent = '秒速' + lab.targetV + 'm';
    $('lDT').textContent = lab.dist + 'm'; $('lAT').textContent = lab.angle + '°';
    $('lAim').value = lab.aim; $('lVb').value = lab.bulletV; $('lVt').value = lab.targetV; $('lD').value = lab.dist; $('lA').value = lab.angle;
    const L = leadCalc(lab), n = $('lNote'); let m;
    if (lab.done && lab.res) {
      const r = lab.res;
      if (r.hit) m = '🎯 命中！ ねらう角度 ' + lab.aim.toFixed(1) + '° で、' + r.tca.toFixed(2) + '秒後に当たりました。的は、はじめの場所から ' + (lab.targetV * r.tca).toFixed(0) + 'm 進んでいました。';
      else m = 'はずれ。たまは、的の ' + r.miss.toFixed(0) + 'm ' + (r.ahead ? '前' : 'うしろ') + 'を通りました。' + (r.ahead ? 'ねらいが先すぎます。角度を小さくしてみましょう。' : '的が進む先を、もっと大きくねらってみましょう。');
      if (L.ok) m += '（計算の答え：見こし角 ' + L.deg.toFixed(1) + '°）';
    } else if (!L.ok) m = '的が速すぎて、どの向きにうっても、たまは追いつけません（的の速さ×sin(向き) が、たまの速さより大きい）。たまを速くするか、的をおそくしてみましょう。';
    else if (lab.show) m = '💡 答え：見こし角は ' + L.deg.toFixed(1) + '°。sin(見こし角)＝' + lab.targetV + '×sin(' + lab.angle + '°)÷' + lab.bulletV + '。うってから ' + L.time.toFixed(2) + '秒後に、的が ' + L.leadDist.toFixed(0) + 'm 進んだところで当たります。きょりを変えても、この角度は同じです。';
    else m = 'ねらう角度を自分で決めて「うつ」をおしてみましょう。0°（的が今いる場所）をねらうと、どうなるでしょうか。';
    n.textContent = m;
  }
  function labDraw() {
    const c = $('siLab'), f = fit(c), x = f.ctx, cw = f.w, ch = f.h; c._new = false;
    const gr = x.createLinearGradient(0, 0, 0, ch); gr.addColorStop(0, '#060818'); gr.addColorStop(1, '#131a44'); x.fillStyle = gr; x.fillRect(0, 0, cw, ch);
    for (const s of LSTAR) { x.fillStyle = 'rgba(255,255,255,.5)'; x.fillRect(s[0] * cw, s[1] * ch, s[2], s[2]); }
    const L = leadCalc(lab), V = tv(lab), D = lab.dist, tS = L.ok ? L.time * 1.3 : D / lab.bulletV * 1.5;
    const xr = Math.max(D * .45, Math.abs(V[0]) * tS * 1.08, L.ok ? Math.abs(L.hitX) * 1.15 : 0), yT = Math.max(D, D + V[1] * tS, L.ok ? L.hitY : 0) * 1.1, yB = Math.min(0, D + V[1] * tS);
    const xl = Math.max(D * .3, xr * .35), sc = Math.min((cw - 20) / (xl + xr), (ch - 62) / (yT - yB)), ox = 10 + xl * sc + ((cw - 20) - (xl + xr) * sc) / 2, oy = ch - 34;
    const X = v => ox + v * sc, Y = v => oy - (v - yB) * sc;
    const txt = (s, px, py, col, al, size) => { x.font = '800 ' + (size || 11.5) + 'px ' + FONT; const w = x.measureText(s).width; al = al || 'left'; let qx = px; if (al === 'left') qx = clamp(px, 4, cw - w - 4); else if (al === 'right') qx = clamp(px, w + 4, cw - 4); else qx = clamp(px, w / 2 + 4, cw - w / 2 - 4); x.textAlign = al; x.lineWidth = 3; x.strokeStyle = 'rgba(2,6,23,.8)'; x.strokeText(s, qx, py); x.fillStyle = col; x.fillText(s, qx, py); };
    const ph = rad(lab.aim), ux = Math.sin(ph), uy = Math.cos(ph), far = (yT - yB) * 1.5;
    // まっすぐ的をねらう線
    x.setLineDash([3, 5]); x.strokeStyle = 'rgba(148,163,184,.6)'; x.lineWidth = 1; x.beginPath(); x.moveTo(X(0), Y(0)); x.lineTo(X(0), Y(D)); x.stroke();
    // 的の進む線
    x.strokeStyle = 'rgba(252,211,77,.7)'; x.beginPath(); x.moveTo(X(0), Y(D)); x.lineTo(X(V[0] * tS), Y(D + V[1] * tS)); x.stroke(); x.setLineDash([]);
    if (lab.targetV > 0) { const ex = X(V[0] * tS), ey = Y(D + V[1] * tS), a = Math.atan2(-V[1], V[0]); x.fillStyle = 'rgba(252,211,77,.9)'; x.beginPath(); x.moveTo(ex, ey); x.lineTo(ex - 9 * Math.cos(a - .4), ey + 9 * Math.sin(a - .4) * -1); x.lineTo(ex - 9 * Math.cos(a + .4), ey + 9 * Math.sin(a + .4) * -1); x.closePath(); x.fill(); }
    // 答え（当たる場所）
    if (L.ok && (lab.show || lab.done)) {
      x.setLineDash([5, 4]); x.strokeStyle = 'rgba(110,231,183,.8)'; x.lineWidth = 1.4; x.beginPath(); x.moveTo(X(0), Y(0)); x.lineTo(X(L.hitX), Y(L.hitY)); x.stroke(); x.setLineDash([]);
      x.strokeStyle = '#6ee7b7'; x.lineWidth = 2; x.beginPath(); x.arc(X(L.hitX), Y(L.hitY), 8, 0, TAU); x.stroke();
      if (!(lab.done && lab.res && lab.res.hit)) txt('当たる場所（答え ' + L.deg.toFixed(1) + '°）', X(L.hitX), Y(L.hitY) - 13, '#6ee7b7', 'center');
    }
    // ねらう線
    x.strokeStyle = 'rgba(103,232,249,.85)'; x.lineWidth = 1.6; x.beginPath(); x.moveTo(X(0), Y(0)); x.lineTo(X(ux * far), Y(uy * far)); x.stroke();
    // 角度の弧
    if (Math.abs(lab.aim) > .3) { const r0 = Math.min(46, D * sc * .3); x.strokeStyle = '#67e8f9'; x.lineWidth = 2; x.beginPath(); x.arc(X(0), Y(0), r0, -Math.PI / 2, -Math.PI / 2 + ph, ph < 0); x.stroke(); txt(lab.aim.toFixed(1) + '°', X(0) + Math.sin(ph / 2) * (r0 + 16), Y(0) - Math.cos(ph / 2) * (r0 + 10), '#67e8f9', 'center', 12.5); }
    // 今の時こく
    const tt = lab.t < 0 ? 0 : lab.t, tx0 = V[0] * tt, ty0 = D + V[1] * tt, rT = Math.max(7, K.LAB_R * sc);
    if (tt > 0) {
      x.strokeStyle = 'rgba(252,211,77,.9)'; x.lineWidth = 3; x.beginPath(); x.moveTo(X(0), Y(D)); x.lineTo(X(tx0), Y(ty0)); x.stroke();
      x.strokeStyle = '#ecfeff'; x.lineWidth = 3; x.beginPath(); x.moveTo(X(0), Y(0)); x.lineTo(X(ux * lab.bulletV * tt), Y(uy * lab.bulletV * tt)); x.stroke();
      x.fillStyle = 'rgba(100,116,139,.55)'; x.beginPath(); x.arc(X(0), Y(D), rT * .8, 0, TAU); x.fill();
    }
    // 的（岩）
    x.save(); x.translate(X(tx0), Y(ty0)); x.rotate(tt * 1.4); const rg = x.createRadialGradient(-rT * .3, -rT * .4, 1, 0, 0, rT * 1.2); rg.addColorStop(0, '#c8ab84'); rg.addColorStop(1, '#4a3a2a'); x.fillStyle = rg;
    x.beginPath(); for (let i = 0; i < 9; i++) { const a = i / 9 * TAU, q = rT * [1, .86, 1.08, .9, 1.04, .82, 1.1, .93, .88][i]; if (i) x.lineTo(Math.cos(a) * q, Math.sin(a) * q); else x.moveTo(Math.cos(a) * q, Math.sin(a) * q); } x.closePath(); x.fill(); x.strokeStyle = '#2c2118'; x.lineWidth = 1; x.stroke(); x.restore();
    if (tt === 0) txt('的（秒速' + lab.targetV + 'm）', X(0) - rT - 6, Y(D) + 4, '#fcd34d', 'right');
    // たま
    if (tt > 0) { x.fillStyle = '#ecfeff'; x.beginPath(); x.arc(X(ux * lab.bulletV * tt), Y(uy * lab.bulletV * tt), 4, 0, TAU); x.fill(); x.fillStyle = 'rgba(103,232,249,.35)'; x.beginPath(); x.arc(X(ux * lab.bulletV * tt), Y(uy * lab.bulletV * tt), 8, 0, TAU); x.fill(); }
    if (lab.done && lab.res) { const r = lab.res; if (r.hit) { x.strokeStyle = '#fde68a'; x.lineWidth = 2; for (let i = 0; i < 8; i++) { const a = i / 8 * TAU; x.beginPath(); x.moveTo(X(tx0) + Math.cos(a) * (rT + 3), Y(ty0) + Math.sin(a) * (rT + 3)); x.lineTo(X(tx0) + Math.cos(a) * (rT + 11), Y(ty0) + Math.sin(a) * (rT + 11)); x.stroke(); } txt('命中！', X(tx0), Y(ty0) + rT + 24, '#fde68a', 'center', 13); } else txt('はずれ（' + r.miss.toFixed(0) + 'm ' + (r.ahead ? '前' : 'うしろ') + '）', X(tx0), Y(ty0) + rT + 18, '#fca5a5', 'center', 12.5); }
    // うつ人（まもり船）
    x.fillStyle = '#e2e8f0'; x.beginPath(); x.moveTo(X(0), Y(0) - 11); x.lineTo(X(0) + 8, Y(0) + 8); x.lineTo(X(0) - 8, Y(0) + 8); x.closePath(); x.fill(); x.fillStyle = '#3b82f6'; x.fillRect(X(0) - 20, Y(0) + 1, 10, 5); x.fillRect(X(0) + 10, Y(0) + 1, 10, 5);
    txt('たま（秒速' + lab.bulletV + 'm）', X(0) + 26, Y(0) + 10, '#a5f3fc', 'left');
    txt('きょり ' + D + 'm', X(0) - 6, Y(D / 2), '#cbd5e1', 'right', 11);
    txt('水色＝ねらう線　黄色＝的の進む線' + (L.ok && (lab.show || lab.done) ? '　緑＝答え' : ''), 8, 16, '#e2e8f0', 'left', 11);
  }
  function labStop() { lab.run = false; lab.t = -1; lab.done = false; lab.res = null; }
  function labFire() {
    lab.res = shotCalc(lo()); const L = leadCalc(lab), tS = L.ok ? L.time * 1.3 : lab.dist / lab.bulletV * 1.5;
    lab.tEnd = lab.res.hit ? lab.res.tca : Math.min(Math.max(lab.res.tca, lab.dist / lab.bulletV * .6), tS); lab.done = false;
    if (calm()) { lab.t = lab.tEnd; lab.run = false; lab.done = true; } else { lab.t = 0; lab.run = true; }
    labLabels(); labDraw(); return lab.res;
  }
  for (const [id, key] of [['lAim', 'aim'], ['lVb', 'bulletV'], ['lVt', 'targetV'], ['lD', 'dist'], ['lA', 'angle']])
    $(id).addEventListener('input', e => { lab[key] = +e.target.value; labStop(); if (key !== 'aim') lab.show = false; labLabels(); labDraw(); });
  $('lGo').addEventListener('click', () => labFire());
  $('lAns').addEventListener('click', () => { const L = leadCalc(lab); labStop(); lab.show = true; if (L.ok) lab.aim = clamp(Math.round(L.deg * 10) / 10, -20, 80); labLabels(); labDraw(); });
  $('lPre').addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return; const B = K.LAB, k = b.dataset.k;
    Object.assign(lab, B, { aim: 0 }); if (k === 'far') lab.dist = B.dist * 2; else if (k === 'fast') lab.targetV = B.targetV * 2; else if (k === 'come') lab.angle = 50; else if (k === 'over') { lab.targetV = 350; lab.angle = 100; }
    labStop(); lab.show = k !== 'base'; if (lab.show) { const L = leadCalc(lab); if (L.ok) lab.aim = clamp(Math.round(L.deg * 10) / 10, -20, 80); }
    for (const q of $('lPre').querySelectorAll('button')) q.classList.toggle('on', q === b);
    labLabels(); labDraw();
  });

  // ---------- シェア ----------
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- はじめる ----------
  let lastT = 0;
  function loop(ts) {
    const dt = Math.min(0.05, lastT ? (ts - lastT) / 1000 : 0); lastT = ts;
    tick(dt); draw();
    if (lab.run) { lab.t += dt * lab.tEnd / 1.6; if (lab.t >= lab.tEnd) { lab.t = lab.tEnd; lab.run = false; lab.done = true; labLabels(); } labDraw(); }
    requestAnimationFrame(loop);
  }
  ui(); labLabels(); draw(); labDraw();
  window.addEventListener('resize', () => { labDraw(); });
  requestAnimationFrame(loop);

  const pubRock = o => ({ type: o.type, x: r3(o.x), y: r3(o.y), vx: r3(o.vx), vy: r3(o.vy), hp: o.hp, r: o.r });
  const summary = () => ({ mode: g.mode, time: r3(g.t), score: g.score, wave: g.wave + 1, life: g.life, shots: g.shots, hits: g.hits, acc: g.shots ? r3(g.hits / g.shots) : 0, kills: g.kills, reached: g.reached, burned: g.burned, rocks: g.rocks.length });
  window.__t = {
    K,
    // 見こし角（度）を返す。当てられないときは null。o: {bulletV, targetV, dist, angle}（angle は的の進む向き。なければ 90＝真横）
    lead(o) { const L = leadCalc(o || K.LAB); return L.ok ? Math.round(L.deg * 1e4) / 1e4 : null; },
    leadInfo(o) { return leadCalc(o || K.LAB); },
    // aim（度）でうったときの、いちばん近づいたきょり。o: {bulletV, targetV, dist, angle, aim}
    shot(o) { return shotCalc(Object.assign({}, K.LAB, o || {})); },
    start(sd) { start(sd); return summary(); },
    pause(on) { togglePause(on); return g.mode; },
    // その場で sec 秒ぶん進める（画面の時間は待たない）
    step(sec) { const n = Math.max(1, Math.round((sec || 1) * 120)); for (let i = 0; i < n && g.mode === 'play'; i++) { sim(1 / 120); ambient(1 / 120); } hud(); draw(); return summary(); },
    // 自動プレイで sec 秒ぶん進める。遊んでいなければ新しくはじめる。seed を入れると同じ出方になる
    auto(sec, sd) { if (g.mode !== 'play' || sd != null) start(sd); g.auto = true; const n = Math.max(1, Math.round((sec || 10) * 120)); for (let i = 0; i < n && g.mode === 'play'; i++) { sim(1 / 120); ambient(1 / 120); } g.auto = false; ui(); draw(); return summary(); },
    set(o) { o = o || {}; if (o.x != null) g.ship.tx = clamp(+o.x, 14, W - 14); if (o.autofire != null) { g.autofire = !!o.autofire; $('oFire').checked = g.autofire; } if (o.guide != null) { g.guide = !!o.guide; $('oGuide').checked = g.guide; } if (o.auto != null) g.auto = !!o.auto && g.mode === 'play'; if (o.life != null) g.life = +o.life; if (o.sound != null) g.sound = !!o.sound; ui(); },
    fire() { g.fireOnce = true; },
    lab(o) { if (o) Object.assign(lab, o); labStop(); labLabels(); labDraw(); return leadCalc(lab); },
    // instant＝true で、動きを待たずに結果の絵にする
    labFire(o, instant) { if (o) Object.assign(lab, o); const r = labFire(); if (instant) { lab.t = lab.tEnd; lab.run = false; lab.done = true; labLabels(); labDraw(); } return r; },
    draw() { draw(); labDraw(); },
    get s() { return Object.assign(summary(), { ship: { x: r3(g.ship.x), tx: r3(g.ship.tx) }, queue: g.queue.length, bullets: g.bullets.length, particles: PT.length, auto: g.auto, autofire: g.autofire, guide: g.guide, sound: g.sound, best: g.best, last: g.last ? Object.assign({}, g.last) : null, banner: g.banner ? g.banner.text : null, reducedMotion: calm(), rockList: g.rocks.map(pubRock), lab: Object.assign({}, lab), share: shareText(), hud: $('siHud').textContent, stat: $('siStat').textContent }); },
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


def build():
    url = f"{BASE}/sims/{SLUG}/"
    og_t = OG_T.replace("\n", " ")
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
    js = JS.replace("__CONST__", json.dumps(K, ensure_ascii=False))
    body = (BODY.replace('id="lVb" min="60" max="600" step="5" value="300"', f'id="lVb" min="60" max="600" step="5" value="{LB["bulletV"]}"')
            .replace('id="lVt" min="0" max="400" step="5" value="120"', f'id="lVt" min="0" max="400" step="5" value="{LB["targetV"]}"')
            .replace('id="lD" min="100" max="800" step="10" value="400"', f'id="lD" min="100" max="800" step="10" value="{LB["dist"]}"')
            .replace('id="lA" min="30" max="150" step="1" value="90"', f'id="lA" min="30" max="150" step="1" value="{LB["angle"]}"'))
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
    <p class="si-note" style="font-weight:400">{esc(NOTE)}</p>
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
    print(f"  見こし角（たま{LB['bulletV']}・的{LB['targetV']}・きょり{LB['dist']}・真横）: {L_DEF['deg']:.4f}°  {L_DEF['time']:.4f}秒  的が進む {L_DEF['leadDist']:.2f}m")
    print(f"  きょり2倍: {L_FAR['deg']:.4f}°  {L_FAR['time']:.4f}秒  {L_FAR['leadDist']:.2f}m")
    print(f"  ゲーム内の例: 高さの差{G_DY} → {G_T:.3f}秒、横へ{G_VX}/秒なら {G_DX:.1f}めもり")
    print(f"  岩の数（ウェーブごと）: {N_ROCK}  合計 {sum(N_ROCK)}")
    print(f"  DART: {F['D_DP']}分は1周{F['D_P0_MIN']}分の{F['D_PCT']:.2f}%、目標{F['D_MIN_S']}秒の{F['D_TIMES']:.1f}倍  140m以上の発見率 {F['INF140_PCT']:.1f}%")
    print(f"  NEO の定義 {F['NEO_KM'] / 1e4:,.0f}万km  チェリャビンスクの高さ {F['CH_ALT_KM']:.1f}km")
