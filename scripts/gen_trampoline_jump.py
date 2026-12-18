# -*- coding: utf-8 -*-
"""トランポリン シミュレーター（2026-12-18・リクエスト「トランポリン」）
   sims/trampoline-jump/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_trampoline_jump.py
   横から見たトランポリンで、オリジナルのキャラクターがはねる Canvas アニメ。
   ①ゲーム：着地のタイミングで「ふみこむ」と高くとべる。空中で技（かいきゃく・ひねり・ちゅうがえり）。高さと技の点数。
   ②実験：体重 m・ばねの強さ k・しずみこみ x・重力 g（地球・火星・月）から、高さ h = k x^2 / (2 m g) - x と、空中にいる時間 t = 2√(2h/g) を計算。
   運動・弾性（ばね）・位置の3つのエネルギーを、棒グラフで同時に出す。
   点数・判定のはば・ロスの割合・スライダーのはじめの値などは、すべてこのページで決めた設定（めやす）＝定数 K。
   出どころのある数字（重力・競技用トランポリンの寸法など）は SRC（REFS で確かめたもの）。
   sims/vertical-jump（垂直跳びの記録の評価）・sims/bane-nobi（フックの法則）・sims/coaster-energy（コースターのエネルギー）とは別のページ。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "trampoline-jump"
NAME = "トランポリン シミュレーター"
CAT = "あそぶ・実験"
REQ = "トランポリン"   # 読者のリクエスト（原文のまま）
TITLE = "トランポリン シミュレーター｜タイミングよくふみこんで高くとぶゲーム＆体重・ばね・重力（地球・月・火星）で高さを計算｜シミュラボ"
DESC = ("着地のタイミングで「ふみこむ」をおすと、キャラクターが高くとび上がる無料のトランポリンゲーム。空中で、ちゅうがえりなどの技も出せます。"
        "実験モードでは、体重・ばねの強さ・重力（地球・火星・月）を変えて、とべる高さと空中にいる時間を計算。"
        "運動・ばね（弾性）・位置の3つのエネルギーが入れかわるようすを、棒グラフで同時に見られます。競技用トランポリンの大きさや、安全にあそぶやくそくも、出典つきで解説。")
OG_T = "トランポリン\nシミュレーター"
OG_D = "着地のタイミングでふみこむと、どんどん高くとべる。月や火星なら、どこまでとべる？ エネルギーの入れかわりも、棒グラフで見えます。"
H1 = "トランポリン<br>シミュレーター"
LEAD = ("トランポリンで高くとべるのは、しずんだベッド（とぶ所のあみ）の「ばねのエネルギー」が、体を上へおし上げるからです。"
        "下のゲームで、着地のタイミングに合わせて「ふみこむ」をおしてみましょう。実験モードでは、体重・ばねの強さ・重力を変えて、高さと空中にいる時間を計算できます。")
NOTE = (f"このシミュレーターは、「{REQ}」というリクエストにこたえて作りました。"
        "重力の大きさと、競技用トランポリンの大きさは、NASA と国際体操連盟の資料で確かめた数字です。"
        "ゲームの点数・判定のはば・ばねの強さのはじめの値などは、このページで決めた設定（めやす）です。"
        "空気のていこうと、ベッドでなくなるエネルギーは、かんたんにして計算しています（くわしくは下の解説）。"
        "ちゅうがえりは、画面の中だけの技です。本物のトランポリンで、まねをしないでください。")

# ---------- 定数（すべて、このページで決めた設定。出どころのある数字は SRC のほう） ----------
K = dict(
    # ゲーム
    GM=30, GK=5000,          # 設定：ゲームのキャラクターの体重（kg）・ベッドのばねの強さ（N/m）
    H0=0.6, HMIN=0.35,       # 設定：はじめの高さ・いちばん低いときの高さ（m）
    ETA=0.9,                 # 設定：1回はねるたびに、前の高さの何倍がのこるか（ベッドでのロスを、まとめてこの数字にしている）
    FAILK=0.5,               # 設定：技のとちゅうで着地（しりもち）したとき、高さが何倍になるか
    PUSH=[0.95, 0.55, 0.2],  # 設定：ふみこみで足される高さ（m）。ぴったり／いいね／おしい
    CB=0.06, CMAX=8,         # 設定：「ぴったり」がつづくと、1回につき足される高さ（m）と、その上限の回数
    W=[60, 130, 230],        # 設定：判定のはば（ミリ秒）。着地のしゅんかんとのずれ。ぴったり／いいね／おしい
    TP=0.09,                 # 設定：いちばん下で、ふみこむ動きにかける時間（秒）
    NJ=20,                   # 設定：1回のゲームでとぶ回数
    HP=10,                   # 設定：高さの点数（1mにつき何点か）
    TPTS=[20, 10, 3, 0, 0],  # 設定：タイミングの点数。ぴったり／いいね／おしい／おさなかった／しりもち
    TD=[0.45, 0.6, 0.8],     # 設定：技にかかる時間（秒）。かいきゃく／ひねり／ちゅうがえり
    TR=[30, 50, 80],         # 設定：技の点数
    CUE=0.7,                 # 設定：着地の何秒前から、合図の輪を出すか
    # 実験
    M0=30, MMIN=15, MMAX=90,                 # 設定：体重（kg）のはじめの値・下限・上限
    K0=5000, KMIN=2000, KMAX=9000, KSTEP=100,   # 設定：ばねの強さ（N/m）
    X0=0.5, XMIN=0.2, XMAX=0.9,              # 設定：しずみこみ（m）
    FF=4,                    # 設定：早送りの倍率
    # 絵
    CH=1.3,                  # 設定：キャラクターの背の高さ（m）
    TREE=5,                  # 設定：絵の木の高さ（m）
    VT0=5.5,                 # 設定：はじめに画面に入る高さ（m）
)
# 出どころのある数字（REFS を見て確かめたもの）
SRC = dict(
    G_EARTH=9.80, G_MOON=1.62,   # NASA Moon Fact Sheet：Surface gravity（m/s2） Moon 1.62・Earth 9.80
    G_MARS=3.73,                 # NASA Mars Fact Sheet：Surface gravity (mean)（m/s2） 3.73
    G_MARS_EQ=3.71,              # NASA JPL Planetary Physical Parameters：Equatorial Gravity 3.71（地球は 9.80）
    BED_L=428, BED_W=214,        # FIG Apparatus Norms 2026 TRA 1：ベッドの長さ・はば（cm）
    BED_H=115.5,                 # 同：ゆかからベッドまでの高さ（cm）
    FRAME_L=505, FRAME_W=291,    # 同：わくの内がわの長さ・はば（cm）
    ZONE_L=215, ZONE_W=108, CROSS=70,   # 同：まん中の赤いわく（cm）・まん中の赤い十字（cm）
    FIG_HIGH=10,                 # FIG のしょうかいページ：「10メートルをこえることもある高さ。3階だてのビルの高さ」
    SKILLS=10,                   # FIG Apparatus Norms 2026 TRA 15：1回の演技は 10 種目
    OLY=2000,                    # FIG のしょうかいページ：2000年からオリンピックの競技
    NORMS_Y=2026, CAA_Y=2022,
)


def height(m, k, x, g):
    """しずみこみ x（m）のばねのエネルギーが、ぜんぶ位置エネルギーになるとしたときの、ベッドからの高さ（m）"""
    return k * x * x / (2 * m * g) - x


def air_time(h, g):
    return 2 * math.sqrt(2 * h / g) if h > 0 else 0.0


def speed(h, g):
    return math.sqrt(2 * g * h) if h > 0 else 0.0


WORLDS = [("地球", SRC["G_EARTH"]), ("火星", SRC["G_MARS"]), ("月", SRC["G_MOON"])]
H_E = height(K["M0"], K["K0"], K["X0"], SRC["G_EARTH"])
T_E = air_time(H_E, SRC["G_EARTH"])
E0 = 0.5 * K["K0"] * K["X0"] ** 2
H_HEAVY = height(K["M0"] * 2, K["K0"], K["X0"], SRC["G_EARTH"])
GAME_TOP = (K["PUSH"][0] + K["CMAX"] * K["CB"]) / (1 - K["ETA"])   # ずっと「ぴったり」のときに近づいていく高さ


def energy_svg():
    t = '<text x="{x}" y="{y}" font-size="{fs}" text-anchor="middle" fill="#123a52" font-weight="{w}">{s}</text>'
    bar = '<rect x="{x}" y="{y}" width="16" height="{h}" rx="3" fill="{c}"/>'
    def bars(x0, a, b, c):
        out = ""
        for i, (v, col) in enumerate(((a, "#f08c00"), (b, "#2f9e44"), (c, "#1c7ed6"))):
            out += bar.format(x=x0 + i * 22, y=150 - v, h=max(v, 2), c=col)
        return out + f'<path d="M{x0 - 4} 150 H{x0 + 64}" stroke="#123a52" stroke-width="1.2"/>'
    def chara(x, y):
        return (f'<ellipse cx="{x}" cy="{y}" rx="9" ry="10.5" fill="#35c9a5" stroke="#168a72" stroke-width="1.5"/>'
                f'<circle cx="{x - 3}" cy="{y - 3}" r="1.4" fill="#123a52"/><circle cx="{x + 3}" cy="{y - 3}" r="1.4" fill="#123a52"/>'
                f'<circle cx="{x}" cy="{y - 15}" r="2.4" fill="#ffd43b"/><path d="M{x} {y - 10} V{y - 13}" stroke="#168a72" stroke-width="1.5"/>')
    def tramp(x, sag):
        return (f'<path d="M{x - 40} 96 Q{x} {96 + sag * 2} {x + 40} 96" stroke="#e8590c" stroke-width="3" fill="none"/>'
                f'<path d="M{x - 46} 96 H{x - 40} M{x + 40} 96 H{x + 46} M{x - 44} 96 V112 M{x + 44} 96 V112" stroke="#495057" stroke-width="3" stroke-linecap="round"/>')
    return (
        '<figure style="margin:14px 0"><svg viewBox="0 0 360 206" role="img" aria-label="エネルギーの入れかわりの図。いちばん下ではばねのエネルギー、ベッドからはなれるときは運動エネルギー、いちばん上では位置エネルギーが大きい" '
        'style="width:100%;max-width:560px;height:auto;display:block;margin:0 auto;background:#eef8ff;border-radius:12px">'
        + tramp(60, 14) + chara(60, 99) + tramp(180, 0) + chara(180, 84) + tramp(300, 0) + chara(300, 30)
        + '<path d="M180 70 V56" stroke="#e8590c" stroke-width="2.2" marker-end="url(#tjAr)"/>'
        '<defs><marker id="tjAr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 L10 5 L0 10 Z" fill="#e8590c"/></marker></defs>'
        + bars(30, 2, 34, 2) + bars(150, 26, 2, 10) + bars(270, 2, 2, 34)
        + t.format(x=60, y=168, fs=12.5, w=800, s="① いちばん下") + t.format(x=60, y=183, fs=10.5, w=600, s="ばねのエネルギーが最大")
        + t.format(x=180, y=168, fs=12.5, w=800, s="② はなれるとき") + t.format(x=180, y=183, fs=10.5, w=600, s="運動エネルギーが最大")
        + t.format(x=300, y=168, fs=12.5, w=800, s="③ いちばん上") + t.format(x=300, y=183, fs=10.5, w=600, s="位置エネルギーが最大")
        + t.format(x=180, y=200, fs=10.5, w=600, s="オレンジ＝運動　緑＝ばね（弾性）　青＝位置")
        + '</svg><figcaption style="font-size:12.5px;color:var(--ink-2);text-align:center;margin-top:6px">図1：トランポリンでのエネルギーの入れかわり（棒の長さは、ちがいがわかるようにした絵です）。</figcaption></figure>')


def world_table():
    body = ""
    for nm, g in WORLDS:
        h = height(K["M0"], K["K0"], K["X0"], g)
        body += f"<tr><td>{nm}</td><td>{g:.2f} m/s²</td><td>{h:.2f} m</td><td>{air_time(h, g):.2f} 秒</td><td>{speed(h, g):.2f} m/秒</td></tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>場所</th><th>重力の大きさ</th><th>とべる高さ</th><th>空中にいる時間</th><th>とび出す速さ</th></tr></thead>'
            f"<tbody>{body}</tbody></table></div>")


def fig_table():
    rows = [
        ("ベッド（とぶ所のあみ）の長さ", f"{SRC['BED_L']} cm（±6 cm）"),
        ("ベッドのはば", f"{SRC['BED_W']} cm（±5 cm）"),
        ("ゆかからベッドまでの高さ", f"{SRC['BED_H']} cm（±0.5 cm）"),
        ("わくの内がわの長さ・はば", f"{SRC['FRAME_L']} cm（±6 cm）・{SRC['FRAME_W']} cm（±5 cm）"),
        ("まん中の赤いわく", f"{SRC['ZONE_L']} cm × {SRC['ZONE_W']} cm（どちらも ±4 cm）"),
        ("まん中の赤い十字のしるし", f"{SRC['CROSS']} cm（±3 cm）"),
    ]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in rows)
    return f'<div class="tbl-scroll"><table style="min-width:320px"><thead><tr><th>項目</th><th>きまりの数字</th></tr></thead><tbody>{body}</tbody></table></div>'


def const_table():
    rows = [
        ("地球の重力の大きさ", f"{SRC['G_EARTH']:.2f} m/s²", "NASA"),
        ("火星の重力の大きさ", f"{SRC['G_MARS']:.2f} m/s²（平均。赤道では {SRC['G_MARS_EQ']:.2f} とする表もある）", "NASA"),
        ("月の重力の大きさ", f"{SRC['G_MOON']:.2f} m/s²", "NASA"),
        ("絵のトランポリンの大きさ", f"ベッドの長さ {SRC['BED_L']} cm・高さ {SRC['BED_H']} cm・わく {SRC['FRAME_L']} cm", "国際体操連盟"),
        ("絵のビルの高さ", f"{SRC['FIG_HIGH']} m（「3階だてのビルの高さ」というたとえ）", "国際体操連盟"),
        ("実験のはじめの値", f"体重 {K['M0']} kg・ばねの強さ {K['K0']} N/m・しずみこみ {K['X0']} m", "設定（めやす）"),
        ("実験で変えられるはんい", f"体重 {K['MMIN']}〜{K['MMAX']} kg・ばねの強さ {K['KMIN']}〜{K['KMAX']} N/m・しずみこみ {K['XMIN']}〜{K['XMAX']} m", "設定（めやす）"),
        ("ゲームのキャラクター", f"体重 {K['GM']} kg・背の高さ {K['CH']} m・ばねの強さ {K['GK']} N/m・重力は地球", "設定（めやす）"),
        ("ゲームのはじめの高さ", f"{K['H0']} m（いちばん低いときは {K['HMIN']} m）", "設定（めやす）"),
        ("はねるたびにのこる高さ", f"前の高さの {K['ETA']} 倍（しりもちのときは {K['FAILK']} 倍）", "設定（めやす）"),
        ("ふみこみで足される高さ", f"ぴったり {K['PUSH'][0]} m・いいね {K['PUSH'][1]} m・おしい {K['PUSH'][2]} m。「ぴったり」がつづくと1回につき {K['CB']} m ずつふえる（{K['CMAX']} 回ぶんまで）", "設定（めやす）"),
        ("タイミングの判定", f"着地とのずれが {K['W'][0]} ミリ秒まで＝ぴったり／{K['W'][1]} ミリ秒まで＝いいね／{K['W'][2]} ミリ秒まで＝おしい", "設定（めやす）"),
        ("点数", f"高さ 1 m につき {K['HP']} 点。タイミング {K['TPTS'][0]}・{K['TPTS'][1]}・{K['TPTS'][2]} 点。技は かいきゃく {K['TR'][0]}・ひねり {K['TR'][1]}・ちゅうがえり {K['TR'][2]} 点", "設定（めやす）"),
        ("技にかかる時間", f"かいきゃく {K['TD'][0]} 秒・ひねり {K['TD'][1]} 秒・ちゅうがえり {K['TD'][2]} 秒", "設定（めやす）"),
        ("1回のゲーム", f"{K['NJ']} 回とぶ", "設定（めやす）"),
        ("絵の木の高さ", f"{K['TREE']} m", "設定（めやす）"),
    ]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return f'<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>数字</th><th>出どころ</th></tr></thead><tbody>{body}</tbody></table></div>'


FAQ = [
    ("トランポリンは、どうして高くとべるのですか？",
     "着地すると、ベッド（とぶ所のあみ）とばねがのびて、エネルギーをたくわえます。それがもとにもどるときに、体を上へおし上げるからです。"
     "このページでは、「ばねのエネルギー → 運動エネルギー → 位置エネルギー」と入れかわるようすを、棒グラフで見られます。"),
    ("月でトランポリンをすると、どのくらい高くとべますか？",
     f"このページの計算では、体重 {K['M0']} kg・ばねの強さ {K['K0']} N/m・しずみこみ {K['X0']} m（どれも設定）のとき、"
     f"地球では {H_E:.2f} m、月では {height(K['M0'], K['K0'], K['X0'], SRC['G_MOON']):.2f} m になります。"
     f"月の重力は {SRC['G_MOON']:.2f} m/s² で、地球（{SRC['G_EARTH']:.2f} m/s²）のおよそ6分の1だからです。"
     "ただし、同じ深さまでベッドをしずませられた、としたときの計算です。月でトランポリンをした記録を、たしかめたわけではありません。"),
    ("体重が重いと、高くとべないのですか？",
     f"同じばね・同じしずみこみなら、重い人ほど低くなります。上の設定で体重だけを {K['M0'] * 2} kg にすると、高さは {H_HEAVY:.2f} m です。"
     "ばねがたくわえるエネルギーは同じなのに、持ち上げる重さが2倍になるからです。本物では、重い人のほうがベッドが深くしずむので、このとおりにはなりません。"),
    ("空中にいる時間は、どうやって計算していますか？",
     "ベッドからはなれて、同じ高さにもどるまでの時間です。高さを h、重力の大きさを g とすると、「2 × √(2 × h ÷ g)」で計算できます。"
     f"たとえば、高さ {H_E:.2f} m・地球なら、{T_E:.2f} 秒です。空気のていこうは、考えていません。"),
    ("競技のトランポリンは、どのくらいの大きさですか？",
     f"国際体操連盟の器具のきまり（{SRC['NORMS_Y']}年版）では、ベッドの長さは {SRC['BED_L']} cm、はばは {SRC['BED_W']} cm、ゆかからの高さは {SRC['BED_H']} cm です。"
     f"国際体操連盟のしょうかいページには、選手は {SRC['FIG_HIGH']} メートルをこえる高さまでとぶことがある、と書かれています。"),
    ("ゲームで、うまくタイミングを合わせるコツは？",
     "キャラクターが落ちてくると、ベッドの上に輪が出ます。輪が小さくなって、足がベッドにつくしゅんかんに「ふみこむ」をおします。"
     f"「ぴったり」がつづくと、足される高さがふえます。技は、高くとんで、空中の時間が長いときに出しましょう（ちゅうがえりは {K['TD'][2]} 秒かかる設定です）。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "重力の大きさと、競技用トランポリンの大きさは、参考資料で確かめた数字です。いっぽう、ばねの強さ・しずみこみ・ゲームの点数や判定は、このページの設定（めやす）です。"
     "空気のていこう・ベッドでなくなるエネルギー・足でける力のくわしい動きは、かんたんにしています。本物でとべる高さを、言い当てるものではありません。"),
]
REL = [("vertical-jump", "🦘", "垂直跳び 評価シミュレーター"), ("bane-nobi", "🪀", "ばねののびと力のシミュレーター（フックの法則）"),
       ("coaster-energy", "🎢", "ジェットコースターとエネルギー"), ("houbutsu-undou", "🎯", "放物運動のシミュレーター"),
       ("furiko-jikken", "⏱️", "振り子の実験シミュレーター"), ("dance-rhythm-game", "💃", "リズムでおどろう！ダンスゲーム")]

QUIZ = [
    ("問1　ベッドがいちばん深くしずんだとき、いちばん大きいエネルギーは？",
     "<b>ばね（弾性）のエネルギー</b>。このとき、体は一しゅん止まっているので、運動エネルギーはほぼ0です。"),
    ("問2　いちばん高い所にいるとき、いちばん大きいエネルギーは？",
     "<b>位置エネルギー</b>。ここでも体は一しゅん止まるので、運動エネルギーは0です。"),
    ("問3　同じばね・同じしずみこみで、体重が2倍になると、とべる高さは？",
     f"<b>低くなる</b>。このページのはじめの設定では、{H_E:.2f} m が {H_HEAVY:.2f} m になります。"),
    ("問4　月の重力の大きさは、地球のおよそ何分の1？",
     f"<b>およそ6分の1</b>。月は {SRC['G_MOON']:.2f} m/s²、地球は {SRC['G_EARTH']:.2f} m/s² です（NASA の資料）。"),
    ("問5　本物のトランポリンであそぶとき、1つのトランポリンは何人で使う？",
     "<b>1人ずつ</b>。消費者庁が、よびかけています。"),
]

ARTICLE = f"""
<h2>答え：高さは「ばねのエネルギー」と「体重 × 重力」で決まる</h2>
<p>トランポリンでとべる高さは、次の2つで決まります。</p>
<ul>
<li><b>ばねがたくわえたエネルギー</b>が大きいほど、高くとべます（ばねが強い・深くしずむ）。</li>
<li><b>体重と重力</b>が小さいほど、高くとべます（軽い・月や火星にいる）。</li>
</ul>
<p>このページのはじめの設定（体重 {K['M0']} kg・ばねの強さ {K['K0']} N/m・しずみこみ {K['X0']} m）で計算すると、地球・火星・月では、次のようになります。</p>
{world_table()}
<p>同じばねを、同じ深さまでしずませたとして計算しています。月では、地球のおよそ{height(K['M0'], K['K0'], K['X0'], SRC['G_MOON']) / H_E:.1f}倍の高さになり、空中にいる時間は{air_time(height(K['M0'], K['K0'], K['X0'], SRC['G_MOON']), SRC['G_MOON']) / T_E:.1f}倍になります。体重・ばねの強さ・しずみこみは、このページの設定（めやす）です。</p>

<h2>あそび方</h2>
<h3>① ゲームモード</h3>
<ol>
<li>「ふみこむ！」のボタン（または、絵の上）をおすと、スタートします。</li>
<li>キャラクターが落ちてくると、ベッドの上に<b>輪</b>が出ます。足がベッドにつくしゅんかんに、もう一度おします。</li>
<li>タイミングが合うほど、次のジャンプが高くなります。「ぴったり」がつづくと、さらに高くなります。</li>
<li>空中にいる間に、技のボタンをおせます。技が終わる前に着地すると「しりもち」になり、高さが下がります。</li>
<li>{K['NJ']}回とんだら、おしまいです。さいこうの高さと、とくてんが出ます。</li>
</ol>
<p>パソコンでは、スペースキーで「ふみこむ」、数字の1・2・3キーで技が出せます。</p>
<h3>② 実験モード</h3>
<ol>
<li>体重・ばねの強さ・しずみこみのスライダーを動かします。</li>
<li>「地球・火星・月」をえらびます。</li>
<li>とべる高さ・空中にいる時間・とび出す速さが、すぐに計算されます。絵のキャラクターも、その高さまでとびます。</li>
<li>下の棒グラフで、3つのエネルギーが入れかわるようすを見ましょう。</li>
</ol>

<h2>エネルギーは「ばね → 運動 → 位置」と入れかわる</h2>
{energy_svg()}
<p>トランポリンでは、3つのエネルギーが、じゅんばんに入れかわっています。</p>
<ul>
<li><b>ばね（弾性）のエネルギー</b>：のびたばねや、しずんだベッドがたくわえているエネルギー。いちばん深くしずんだときに、最大になります。</li>
<li><b>運動エネルギー</b>：動いている物が持つエネルギー。速いほど大きく、ベッドからはなれるころに、最大になります。</li>
<li><b>位置エネルギー</b>：高い所にある物が持つエネルギー。いちばん高い所で、最大になります。</li>
</ul>
<p>実験モードでは、エネルギーがなくならないとして計算しているので、3つを足した「合計」の棒は、ずっと同じ長さです。ゲームモードでは、はねるたびに少しへり（設定では、前の高さの {K['ETA']} 倍になる）、ふみこむと足されます。足のきん肉が、仕事をしてエネルギーを足しているからです。</p>

<h2>計算のしかた</h2>
<p>体重を m（kg）、ばねの強さを k（N/m）、しずみこみを x（m）、重力の大きさを g（m/s²）とします。</p>
<ol>
<li>いちばん下でのばねのエネルギーは、<b>k × x × x ÷ 2</b> です。はじめの設定では、{K['K0']} × {K['X0']} × {K['X0']} ÷ 2 ＝ {E0:.0f} J（ジュール）。</li>
<li>これが、いちばん上ではぜんぶ位置エネルギー <b>m × g × （高さ ＋ x）</b> になる、と考えます。いちばん下から数えるので、x を足しています。</li>
<li>だから、ベッドからの高さ h は、<b>h ＝ k × x × x ÷ （2 × m × g） − x</b> です。地球では、{E0:.0f} ÷ （{K['M0']} × {SRC['G_EARTH']:.2f}） − {K['X0']} ＝ {H_E:.2f} m。</li>
<li>空中にいる時間 t は、<b>t ＝ 2 × √(2 × h ÷ g)</b> です。地球では、{T_E:.2f} 秒。</li>
</ol>
<p>計算した高さが0より小さいときは、ばねの力が足りなくて、ベッドからはなれられません。画面には「とべません」と出ます。</p>
<p>体重だけを2倍の {K['M0'] * 2} kg にすると、高さは {H_HEAVY:.2f} m になります。同じエネルギーで、2倍の重さを持ち上げるからです。</p>

<h2>地球・火星・月の重力</h2>
<p>重力の大きさは、NASA（アメリカ航空宇宙局）の資料の数字を使っています。</p>
<ul>
<li>地球：{SRC['G_EARTH']:.2f} m/s²</li>
<li>火星：{SRC['G_MARS']:.2f} m/s²（平均の数字。NASA の別の表では、赤道で {SRC['G_MARS_EQ']:.2f} m/s²）</li>
<li>月：{SRC['G_MOON']:.2f} m/s²（地球のおよそ6分の1）</li>
</ul>
<p>重力が小さいと、同じ速さでとび出しても、高く上がり、ゆっくり落ちてきます。だから、空中にいる時間も長くなります。</p>

<h2>競技のトランポリンを知ろう</h2>
<p>トランポリンは、空中での回転やひねりなどの技を組み合わせて、演技をするスポーツです（日本体操協会の説明）。{SRC['OLY']}年から、オリンピックの競技になっています。1回の演技は、{SRC['SKILLS']}種目の技でできています。</p>
<p>国際体操連盟（FIG）のしょうかいページには、選手は<b>{SRC['FIG_HIGH']}メートルをこえる高さ</b>までとぶことがあり、それは3階だてのビルの高さだ、と書かれています。このページの絵のビルは、このたとえに合わせて、{SRC['FIG_HIGH']} m でかいています。</p>
<p>競技で使うトランポリンの大きさは、国際体操連盟の器具のきまり（{SRC['NORMS_Y']}年版）で、次のように決まっています。</p>
{fig_table()}
<p>ベッドのまん中には、赤いわくと赤い十字のしるしがあります。競技では、とんでいる時間を機械ではかる、ともきまりに書かれています。このページの絵のトランポリンは、長いほうの横から見た形で、ベッドの長さと高さを、きまりの数字に合わせています。</p>

<h2>安全にあそぶ やくそく</h2>
<p>消費者庁は、{SRC['CAA_Y']}年に、トランポリンパークでの事故がつづいているとして、次のことをよびかけています。</p>
<ul>
<li>施設の注意やきまりを、よく読んで、正しく使う。</li>
<li>はじめての人は、<b>いきなり高くとばない。ちゅうがえりなどのあぶない技は、しない。</b></li>
<li><b>1つのトランポリンは、1人ずつ</b>使う。</li>
<li>高くとべるトランポリンは、あぶなさを知ったうえで、むりをしないで使う。</li>
<li>見まもる人（監視員）がいて、よく見ている施設をえらぶ。あぶないと感じたら、あそぶのをやめて、施設の人に言う。</li>
</ul>
<p>このページのゲームのちゅうがえりは、画面の中だけの技です。本物のトランポリンで技を練習するときは、教えてくれる人がいる教室などで、きまりを守って行いましょう。</p>

<h2>使った数字</h2>
{const_table()}

<h2>たしかめクイズ</h2>
<div class="tj-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること（めやす）</h2>
<ul>
<li><b>空気のていこうは、計算に入れていません。</b>本物では、空気におされて、少し低くなります。</li>
<li><b>ベッドでなくなるエネルギー</b>は、実験モードでは0にしています。ゲームモードでは、「はねるたびに、前の高さの {K['ETA']} 倍になる」という1つの数字（設定）に、まとめています。</li>
<li>ベッドとばねを、まとめて「1本のばね」と考えています（しずみこみと力が比例する、フックの法則）。本物のベッドは、深くしずむほど、かたくなります。</li>
<li>実験モードでは、体重や重力を変えても、しずみこみは自分で決めた深さのままです。本物では、体重やとび方で、しずむ深さが変わります。</li>
<li>キャラクターを、1つの点として計算しています。ひざをまげる・うでをふる、といった体の動きは、計算に入れていません。</li>
<li>ゲームの「ふみこみ」は、タイミングに合わせて高さを足す、というかんたんなきまりです。本物の足の力を、計算したものではありません。</li>
<li>キャラクターは、まっすぐ上にだけとびます。前後左右にずれることは、ありません。</li>
<li>月や火星には、空気がない・うすい、宇宙服がいる、といったちがいもありますが、変えているのは重力の大きさだけです。</li>
<li>とても高くとんだときは、キャラクターが見えるように、少し大きめにかいています。</li>
</ul>

<h2>まとめ：トランポリンは、エネルギーの入れかわりが見える遊具</h2>
<p>トランポリンでは、ばねのエネルギーが運動エネルギーになり、それが位置エネルギーになって、また落ちてきてばねにもどります。高さは「h ＝ k × x × x ÷ （2 × m × g） − x」、空中にいる時間は「t ＝ 2 × √(2 × h ÷ g)」で計算できます。重力が小さい月では、同じばねでも、ずっと高く、ずっと長くとべる計算になります。本物のトランポリンであそぶときは、1人ずつ、むりな技はしない、というやくそくを守って、楽しんでください。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "NASA（アメリカ航空宇宙局）NSSDCA「Moon Fact Sheet」 " + a("https://nssdc.gsfc.nasa.gov/planetary/factsheet/moonfact.html") +
    f" （Surface gravity：月 {SRC['G_MOON']:.2f} m/s²・地球 {SRC['G_EARTH']:.2f} m/s²。2024年1月11日更新の版で確かめた）",
    "NASA NSSDCA「Mars Fact Sheet」 " + a("https://nssdc.gsfc.nasa.gov/planetary/factsheet/marsfact.html") +
    f" （Surface gravity (mean)：火星 {SRC['G_MARS']:.2f} m/s²。2024年10月3日更新の版で確かめた）",
    "NASA ジェット推進研究所（JPL）「Planetary Physical Parameters」 " + a("https://ssd.jpl.nasa.gov/planets/phys_par.html") +
    f" （Equatorial Gravity：地球 {SRC['G_EARTH']:.2f} m/s²・火星 {SRC['G_MARS_EQ']:.2f} m/s²）",
    "NASA Science「Moon Facts」 " + a("https://science.nasa.gov/moon/facts/") + " （月の表面の重力は、地球の6分の1）",
    f"国際体操連盟（FIG）「FIG Apparatus Norms Edition {SRC['NORMS_Y']}」Part II TRA 1 Trampoline " + a("https://www.gymnastics.sport/publicdir/rules/files/en_Apparatus%20Norms%20I-III.pdf") +
    f" （ベッドの長さ {SRC['BED_L']} cm ±6 cm・はば {SRC['BED_W']} cm ±5 cm、ゆかからの高さ {SRC['BED_H']} cm ±0.5 cm、わくの内がわ {SRC['FRAME_L']} cm × {SRC['FRAME_W']} cm、"
    f"まん中の赤いわく {SRC['ZONE_L']} × {SRC['ZONE_W']} cm と赤い十字 {SRC['CROSS']} cm。TRA 15 に、とんでいる時間をはかる機械のきまりと、{SRC['SKILLS']}種目の演技の計算の例がある）",
    "国際体操連盟（World Gymnastics）「Trampoline &amp; Tumbling - Presentation」 " + a("https://www.gymnastics.sport/site/pages/disciplines/tra-presentation.php") +
    f" （選手は {SRC['FIG_HIGH']} メートルをこえることもある高さまでとび、それは3階だてのビルの高さ、と書かれている。トランポリンは {SRC['OLY']} 年にオリンピックの競技になった）",
    "公益財団法人 日本体操協会「トランポリン競技について」 " + a("https://www.jpn-gym.or.jp/trampoline/") +
    " （トランポリンは、空中での回転やひねりなどの技を組み合わせて演技を行うスポーツ。個人種目とシンクロナイズド種目がある）",
    f"消費者庁「トランポリンパークでの事故が続いています！－施設の注意事項・禁止事項等をよく確認し、安全に遊ぶようにしましょう－」（{SRC['CAA_Y']}年4月26日） " +
    a("https://www.caa.go.jp/policies/policy/consumer_safety/caution/caution_059/") +
    " （はじめての人は、いきなり高くとぶことや、宙返りなどの危険な技はやめる。1つのトランポリンは1人ずつ使う。監視員が十分に監視しているかを確かめる、など）",
    f"消費者庁「トランポリンパークでの事故に関する消費者安全法第38条第1項に基づく注意喚起」（{SRC['CAA_Y']}年9月20日） " + a("https://www.caa.go.jp/notice/entry/030304/") +
    " （施設から注意をされなくても、宙返りなどの危険な行為はやめましょう、というよびかけ）",
    f"実験のはじめの値（体重 {K['M0']} kg・ばねの強さ {K['K0']} N/m・しずみこみ {K['X0']} m）とスライダーのはんい、ゲームのきまり（はじめの高さ {K['H0']} m、はねるたびに {K['ETA']} 倍、"
    f"ふみこみで足される高さ、判定のはば {K['W'][0]}・{K['W'][1]}・{K['W'][2]} ミリ秒、点数、技にかかる時間、{K['NJ']} 回で終わり）、キャラクターの背の高さ（{K['CH']} m）、"
    f"絵の木の高さ（{K['TREE']} m）は、このページで決めた設定（めやす）です。高さと空中の時間の式は、エネルギーがなくならないとしたときの、力学の基本の式です。",
]

STAGE = r"""
<style>
.panel h2.tj-h{margin:24px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.tj-h:first-child{margin-top:0}
.tj-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#fff4e6;border:1.5px solid #ffc078;border-radius:12px;padding:9px 13px;margin:12px 0 0;font-size:13.5px;line-height:1.6}
.tj-req b{color:#c2410c;font-size:12.5px;white-space:nowrap}
.tj-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px;overflow-wrap:anywhere}
#tjWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #7fb6d1;background:#8fd3ff}
#tjMain{display:block;width:100%;aspect-ratio:16/10;touch-action:manipulation;cursor:pointer;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;outline-offset:-3px}
.tj-hud{position:absolute;right:8px;top:8px;font-weight:800;color:#fff;background:rgba(10,40,66,.78);border-radius:12px;padding:6px 12px 7px;line-height:1.25;pointer-events:none;white-space:nowrap;text-align:right}
.tj-hud small{display:block;font-size:11.5px;font-weight:700;opacity:.92}
.tj-hud b{font-size:26px;font-variant-numeric:tabular-nums}
.tj-hud i{display:block;font-style:normal;font-size:12px;color:#ffe8a3;min-height:1.2em}
.tj-ov{position:absolute;right:8px;bottom:8px;display:flex;gap:6px}
.tj-ov button{border:0;border-radius:999px;background:rgba(10,40,66,.78);color:#fff;font:inherit;font-weight:800;font-size:12.5px;padding:8px 12px;cursor:pointer;min-height:38px}
.tj-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.tj-chips{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 10px}
.tj-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px;display:inline-flex;align-items:center;gap:6px}
.tj-chips button.on{background:#fff4e6;border-color:#f08c00;color:#a13f00}
.tj-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;align-self:center}
.tj-act{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:10px}
.tj-act button{border:0;border-radius:14px;font:inherit;font-weight:800;cursor:pointer;min-height:50px;padding:8px 4px;font-size:13px;color:#fff;background:#1c7ed6;line-height:1.3;touch-action:manipulation;overflow-wrap:anywhere}
.tj-act button span{display:block;font-size:17px;line-height:1.2}
.tj-act button small{display:block;font-size:11px;font-weight:700;opacity:.92}
.tj-act button:disabled{opacity:.4;cursor:default}
.tj-act #tjPush{grid-column:1/-1;background:#e8590c;font-size:19px;min-height:62px;box-shadow:0 4px 0 #a13f00}
.tj-act #tjPush:active{transform:translateY(3px);box-shadow:0 1px 0 #a13f00}
.tj-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:4px}
.tj-sum div{background:#eef8ff;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.tj-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.tj-sum b{display:block;font-size:19px;color:#0b4f70;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.tj-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.tj-note{font-size:13.5px;color:var(--ink);background:#eef8ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7;overflow-wrap:anywhere}
#tjBars{display:block;width:100%;aspect-ratio:16/7;border-radius:14px;background:#f8fbff;border:1px solid var(--line);margin-top:6px}
.tj-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4px 18px;margin-top:6px}
.tj-sl label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:13px}
.tj-sl label b{font-size:13.5px;color:#0b5f85;font-variant-numeric:tabular-nums;text-align:right;white-space:nowrap}
.tj-sl input[type=range]{width:100%;height:32px;accent-color:#e8590c}
.tj-tbl{overflow-x:auto;margin-top:10px}
.tj-tbl table{width:100%;border-collapse:collapse;font-size:13px;min-width:310px}
.tj-tbl th,.tj-tbl td{border:1px solid var(--line);padding:7px 8px;text-align:left}
.tj-tbl th{background:#eef8ff;font-size:12px}
.tj-tbl td.n{text-align:right;font-variant-numeric:tabular-nums;font-weight:800;white-space:nowrap}
.tj-tbl tr.on td{background:#fff4e6}
.tj-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.tj-ctrl .btn{width:auto;padding:11px 16px;min-height:46px}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:520px}
.article h3{font-size:16px;margin:18px 0 6px}
.tj-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.tj-quiz summary{cursor:pointer;font-weight:700}
.tj-quiz p{margin:8px 0 2px}
[hidden]{display:none!important}
@media (max-width:760px){.tj-sum{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#tjMain{aspect-ratio:1/1}#tjBars{aspect-ratio:16/10}.tj-grid{grid-template-columns:1fr}.tj-sum b{font-size:17px}.tj-hud b{font-size:22px}.tj-ov button{font-size:12px;padding:8px 10px}.tj-act button{font-size:12px}.tj-act #tjPush{font-size:18px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <div class="tj-chips" role="group" aria-label="モードをえらぶ">
      <span class="tj-lab">モード</span>
      <button type="button" id="mGame" class="on" aria-pressed="true">🎮 ゲーム</button>
      <button type="button" id="mLab" aria-pressed="false">🔬 実験（体重・ばね・重力）</button>
    </div>
    <h2 class="tj-h" id="tjH1">① タイミングよく ふみこんで、高くとぼう</h2>
    <div id="tjWrap">
      <canvas id="tjMain" tabindex="0" aria-label="横から見たトランポリンの絵。キャラクターがはねています。ゲームモードでは、絵をタップすると、ふみこみます"></canvas>
      <div class="tj-hud"><small id="tjHudL">いまの高さ</small><b id="tjHudH">0.00 m</b><i id="tjHudS"></i></div>
      <div class="tj-ov"><button type="button" id="tjPause" aria-pressed="false">⏸ とめる</button></div>
    </div>
    <div class="tj-act" id="tjGameBox">
      <button type="button" id="tjPush">⬇ ふみこむ！<small>着地のしゅんかんに おす（スペースキー）</small></button>
      <button type="button" data-trick="0" disabled><span>🤸</span>かいきゃく<small>__TR0__点</small></button>
      <button type="button" data-trick="1" disabled><span>🌀</span>ひねり<small>__TR1__点</small></button>
      <button type="button" data-trick="2" disabled><span>🔄</span>ちゅうがえり<small>__TR2__点</small></button>
    </div>
    <div id="tjLabBox" hidden>
      <div class="tj-chips" role="group" aria-label="場所をえらぶ" style="margin-top:10px">
        <span class="tj-lab">場所</span>
        <button type="button" data-world="0" class="on">🌏 地球</button>
        <button type="button" data-world="1">🔴 火星</button>
        <button type="button" data-world="2">🌙 月</button>
        <button type="button" id="tjFF" aria-pressed="false">⏩ 早送り</button>
      </div>
      <div class="tj-grid">
        <div class="tj-sl"><label for="sM"><span>⚖️ 体重 m</span><b id="vM"></b></label><input type="range" id="sM" step="1"></div>
        <div class="tj-sl"><label for="sK"><span>🌀 ばねの強さ k</span><b id="vK"></b></label><input type="range" id="sK"></div>
        <div class="tj-sl"><label for="sX"><span>⬇ しずみこみ x</span><b id="vX"></b></label><input type="range" id="sX" step="0.01"></div>
      </div>
      <div class="tj-ctrl"><button class="btn btn-ghost" id="tjLabReset" type="button">↺ はじめの値にもどす</button></div>
    </div>
    <p class="tj-note" id="tjMsg" aria-live="polite">「ふみこむ！」をおすと、スタートします。</p>
    <p class="tj-hint" id="tjHint">👆 キャラクターが落ちてくると、ベッドに<b>輪</b>が出ます。足がつくしゅんかんに「ふみこむ！」（絵をタップしてもOK）。空中では、技のボタンがおせます。技が終わる前に着地すると「しりもち」です。</p>

    <h2 class="tj-h" id="tjH2">② けっか</h2>
    <div class="tj-sum" id="tjSumG">
      <div><span>さいこうの高さ</span><b id="gBest">0.00 m</b><small id="gBestS">ベッドからの高さ</small></div>
      <div><span>とくてん</span><b id="gScore">0点</b><small id="gScoreS">高さ＋タイミング＋技</small></div>
      <div><span>つづけて「ぴったり」</span><b id="gCombo">0回</b><small id="gComboS">さいこう 0回</small></div>
      <div><span>のこりのジャンプ</span><b id="gLeft">__NJ__回</b><small id="gLeftS">技 0回</small></div>
    </div>
    <div class="tj-sum" id="tjSumL" hidden>
      <div><span>とべる高さ h</span><b id="lH">—</b><small>ベッドからの高さ</small></div>
      <div><span>空中にいる時間 t</span><b id="lT">—</b><small>はなれてから、もどるまで</small></div>
      <div><span>とび出す速さ</span><b id="lV">—</b><small>ベッドをはなれるとき</small></div>
      <div><span>ばねのエネルギー</span><b id="lE">—</b><small>いちばん下で（k×x×x÷2）</small></div>
    </div>
    <div id="tjLabOut" hidden>
      <p class="tj-note" id="lF" style="font-weight:400"></p>
      <div class="tj-tbl"><table><thead><tr><th>場所（重力）</th><th>とべる高さ</th><th>空中にいる時間</th></tr></thead><tbody id="lTbl"></tbody></table></div>
      <p class="tj-hint">表は、いまの体重・ばねの強さ・しずみこみのまま、重力だけを変えたときの計算です。空気のていこうと、ベッドでなくなるエネルギーは0としています。</p>
    </div>

    <h2 class="tj-h">③ エネルギーの入れかわり（棒グラフ）</h2>
    <canvas id="tjBars" aria-label="運動エネルギー、ばねのエネルギー、位置エネルギー、合計を表す棒グラフ。キャラクターの動きに合わせて、長さが変わります"></canvas>
    <p class="tj-hint" id="tjBarNote">しずむと「ばね」、はなれるときは「運動」、高い所では「位置」の棒がのびます。位置エネルギーは、いちばん下を0として数えています。ゲームモードの体重（__GM__ kg）とばねの強さ（__GK__ N/m）は<b>設定（めやす）</b>です。</p>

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
  const K = __CONST__, SRC = __SRC__;
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t, sm = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const TAU = Math.PI * 2;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  const RM = !!(MQ && MQ.matches);
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  const f2 = n => n.toFixed(2);
  function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

  // ---------- 計算（絵とは切りはなしてある） ----------
  // しずみこみ x のばねのエネルギー k x^2/2 が、ぜんぶ位置エネルギー m g (h + x) になるとしたときの、ベッドからの高さ h
  const height = o => { const m = +o.m, k = +o.k, x = +o.x, g = +o.g; return k * x * x / (2 * m * g) - x; };
  const airTime = (h, g) => h > 0 ? 2 * Math.sqrt(2 * h / g) : 0;
  const speed = (h, g) => h > 0 ? Math.sqrt(2 * g * h) : 0;
  // 高さ h から落ちてきたとき、ベッドがいちばん深くしずむ深さ（height の逆の計算）
  const depth = o => { const w = o.m * o.g; return (w + Math.sqrt(w * w + 2 * o.k * w * Math.max(0, o.h))) / o.k; };
  const WORLDS = [{ id: 'earth', name: '地球', g: SRC.G_EARTH }, { id: 'mars', name: '火星', g: SRC.G_MARS }, { id: 'moon', name: '月', g: SRC.G_MOON }];
  const BEDH = SRC.BED_H / 100, BL = SRC.BED_L / 200, FL = SRC.FRAME_L / 200;
  const JN = ['ぴったり！', 'いいね！', 'おしい', '', 'しりもち…'], JC = ['#ffd43b', '#8ce99a', '#d0ebff', '#fff', '#ffa8a8'];
  const TN = ['かいきゃく', 'ひねり', 'ちゅうがえり'];

  let mode = 'game', running = true;
  const L = { m: K.M0, k: K.K0, x: K.X0, w: 0, ff: false };
  const S = { ph: 'air', t: 0, h: K.H0, hout: K.H0, m: K.GM, k: K.GK, g: SRC.G_EARTH, v0: 0, Ta: 0, apex: false, tap: null, lock: false, late: false, trick: null, fail: false, ci: null, co: null, tp: 0, o: null, sinceOff: 9, world: 0, lastQ: -1 };
  const G = { on: false, live: false, over: false, j: 0, score: 0, best: 0, combo: 0, maxCombo: 0, tricks: 0, cnt: [0, 0, 0, 0, 0], tc: [0, 0, 0], st: 0 };
  const pops = [], parts = [];
  let emax = 1, lastFrame = 0;

  function conParams(h) { const w = Math.sqrt(S.k / S.m), a = S.m * S.g / S.k, b = speed(h, S.g) / w, R = Math.hypot(a, b), phi = Math.atan2(b, a); return { w, a, R, phi, D: a + R, T: (Math.PI - phi) / w }; }
  function startAir(h) { S.ph = 'air'; S.t = 0; S.h = h; S.hout = h; S.v0 = speed(h, S.g); S.Ta = airTime(h, S.g); S.apex = false; S.tap = null; S.lock = false; S.late = false; S.trick = null; S.fail = false; S.sinceOff = 0; }
  function startCon() { S.ph = 'con'; S.t = 0; S.ci = conParams(S.h); S.co = null; S.tp = 0; }
  function bottom() { let hout = S.h; if (mode === 'game') hout = gameBottom(); S.hout = hout; S.co = conParams(hout); S.tp = Math.abs(S.co.D - S.ci.D) > 1e-4 ? K.TP : 0; }
  function fromBottom(h) { S.h = h; S.hout = h; S.ph = 'con'; S.ci = conParams(h); S.co = S.ci; S.tp = 0; S.t = S.ci.T; S.tap = null; S.lock = false; S.trick = null; S.fail = false; }
  function pos() {
    if (S.ph === 'air') return { y: S.v0 * S.t - 0.5 * S.g * S.t * S.t, v: S.v0 - S.g * S.t };
    if (S.ph === 'osc') { const o = S.o; return { y: -o.a - o.A * Math.cos(o.w * S.t), v: o.A * o.w * Math.sin(o.w * S.t) }; }
    const c = S.ci; if (!S.co || S.t < c.T) return { y: -c.a + c.R * Math.cos(c.w * S.t + c.phi), v: -c.R * c.w * Math.sin(c.w * S.t + c.phi) };
    const o = S.co; if (S.t < c.T + S.tp) return { y: -lerp(c.D, o.D, sm((S.t - c.T) / S.tp)), v: 0 };
    const s = S.t - c.T - S.tp; return { y: -o.a - o.R * Math.cos(o.w * s), v: o.R * o.w * Math.sin(o.w * s) };
  }
  function refDepth() { if (S.ph === 'osc') return S.o.D; if (S.ph === 'air') return depth({ m: S.m, k: S.k, g: S.g, h: S.h }); return Math.max(S.ci.D, S.co ? S.co.D : 0); }
  function energy() { const p = pos(), D = refDepth(), d = Math.max(0, -p.y); const ke = 0.5 * S.m * p.v * p.v, ee = 0.5 * S.k * d * d, pe = S.m * S.g * (p.y + D); return { ke, ee, pe, total: ke + ee + pe }; }
  function advance(dt) {
    let guard = 0;
    while (dt > 1e-9 && guard++ < 400) {
      if (S.ph === 'osc') { S.t += dt; dt = 0; }
      else if (S.ph === 'air') {
        const step = Math.min(dt, S.Ta - S.t); S.t += step; dt -= step; S.sinceOff += step;
        if (!S.apex && S.t >= S.Ta / 2) { S.apex = true; onApex(); }
        if (S.trick && S.t >= S.trick.t0 + S.trick.dur - 1e-9) onTrickDone();
        if (S.t >= S.Ta - 1e-9) { onTouch(); startCon(); }
      } else {
        const c = S.ci;
        if (!S.co) { const step = Math.min(dt, c.T - S.t); S.t += step; dt -= step; if (S.t >= c.T - 1e-9) bottom(); }
        else { const end = c.T + S.tp + S.co.T, step = Math.min(dt, end - S.t); S.t += step; dt -= step; if (S.t >= end - 1e-9) startAir(S.hout); }
      }
    }
  }

  // ---------- ゲーム ----------
  const judge = off => { const a = Math.abs(off); return a <= K.W[0] ? 0 : a <= K.W[1] ? 1 : a <= K.W[2] ? 2 : 3; };
  function pop(txt, col, y) { pops.push({ txt, col: col || '#fff', y: y === undefined ? Math.max(0.4, pos().y) + K.CH + 0.3 : y, t: 0 }); if (pops.length > 6) pops.shift(); }
  function burst(n, col) { const r = Math.random; for (let i = 0; i < n; i++) parts.push({ x: (r() - 0.5) * 1.2, y: BEDH + 0.1, vx: (r() - 0.5) * 5, vy: 2 + r() * 4.5, t: 0, life: 0.6 + r() * 0.5, col, star: col !== '#fff' }); if (parts.length > 160) parts.splice(0, parts.length - 160); }
  function resetGame() {
    S.m = K.GM; S.k = K.GK; S.g = SRC.G_EARTH; S.world = 0; S.lastQ = -1;
    Object.assign(G, { on: false, live: false, over: false, j: 0, score: 0, best: 0, combo: 0, maxCombo: 0, tricks: 0, cnt: [0, 0, 0, 0, 0], tc: [0, 0, 0], st: 0 });
    pops.length = 0; parts.length = 0; emax = 1; startAir(K.H0); view.top = K.VT0;
    $('tjPush').firstChild.nodeValue = '⬇ ふみこむ！'; msg('「ふみこむ！」をおすと、スタートします。'); ui(true);
  }
  function gameBottom() {
    const h = S.h;
    if (!G.on) return G.over ? Math.max(K.HMIN, K.ETA * h) : h;
    if (G.j >= K.NJ) { finish(); return Math.max(K.HMIN, K.ETA * h); }
    const q = S.fail ? 4 : (S.lock || S.tap === null) ? 3 : judge(S.tap);
    G.cnt[q]++; S.lastQ = q;
    if (q === 0) G.combo++; else if (q !== 1) G.combo = 0;
    G.maxCombo = Math.max(G.maxCombo, G.combo);
    let hout = q === 4 ? K.FAILK * h : K.ETA * h + (q < 3 ? K.PUSH[q] : 0) + (q < 2 ? Math.min(G.combo, K.CMAX) * K.CB : 0);
    hout = Math.max(K.HMIN, hout);
    G.score += K.TPTS[q]; G.live = true;
    if (q < 3) { pop(JN[q] + (q === 0 && G.combo > 1 ? ' ×' + G.combo : ''), JC[q], 0.5 + K.CH); burst(q === 0 ? 16 : q === 1 ? 8 : 3, q === 0 ? '#ffd43b' : q === 1 ? '#8ce99a' : '#fff'); }
    else if (q === 4) msg('技のとちゅうで着地して、しりもち。高さが半分になりました。技は、高くとんだときに出そう。');
    return hout;
  }
  function onApex() {
    if (mode !== 'game' || !G.live) return;
    G.j++; G.score += Math.round(S.h * K.HP); if (S.h > G.best) G.best = S.h;
    if (G.st < 1 && S.h + BEDH >= K.TREE) { G.st = 1; pop('木より高い！', '#fff3bf'); msg('木（' + K.TREE + ' m・設定）より高くとびました！'); }
    if (G.st < 2 && S.h >= SRC.FIG_HIGH) { G.st = 2; pop('ビルより高い！', '#fff3bf'); msg('3階だてのビル（' + SRC.FIG_HIGH + ' m）より高くとびました！'); }
    if (G.j === K.NJ) msg('さいごのジャンプです！');
  }
  function onTouch() {
    if (mode === 'game' && S.trick) { S.fail = true; S.trick = null; pop(JN[4], JC[4], 0.5 + K.CH); }
    burst(3, '#fff');
  }
  function onTrickDone() { const i = S.trick.i; S.trick = null; G.score += K.TR[i]; G.tricks++; G.tc[i]++; pop(TN[i] + ' +' + K.TR[i], '#ffec99'); }
  function doTrick(i) {
    if (mode !== 'game' || G.over) return false;
    if (!G.live) { msg('まず「ふみこむ！」でスタートして、高くとんでから、技を出そう。'); return false; }
    if (S.ph !== 'air' || S.trick || S.fail) return false;
    S.trick = { i, t0: S.t, dur: K.TD[i] }; return true;
  }
  function finish() {
    G.on = false; G.live = false; G.over = true; $('tjPush').firstChild.nodeValue = '↺ もういちど あそぶ';
    msg('おしまい！ さいこうの高さ ' + f2(G.best) + ' m、とくてん ' + G.score + '点（ぴったり ' + G.cnt[0] + '回・技 ' + G.tricks + '回）。「もういちど あそぶ」で、また ちょうせんできます。');
    ui(true);
  }
  function onPush() {
    if (mode !== 'game') return;
    if (!running) setRun(true);
    if (G.over) { resetGame(); return; }
    if (!G.on) { G.on = true; msg('スタート！ 足がベッドにつくしゅんかんに、もう一度「ふみこむ！」をおそう。'); }
    const extra = running && lastFrame ? clamp((performance.now() - lastFrame) / 1000, 0, 0.05) : 0;
    if (S.ph === 'air') {
      if (S.tap !== null || S.lock) return;
      const rem = (S.Ta - S.t - extra) * 1000;
      if (rem <= K.W[2]) S.tap = -rem;
      else if (S.t > S.Ta / 2 && G.live) { S.lock = true; pop('はやい！', '#ffa8a8'); }
    } else if (S.ph === 'con') {
      if (!S.co) { if (S.tap === null && !S.lock) S.tap = (S.t + extra) * 1000; }
      else if (!S.late && S.lastQ === 3) { S.late = true; pop('おそい！', '#ffa8a8', 0.5 + K.CH); }
    }
  }

  // ---------- 実験 ----------
  function labApply() {
    S.m = L.m; S.k = L.k; S.g = WORLDS[L.w].g; S.world = L.w;
    const h = height({ m: L.m, k: L.k, x: L.x, g: S.g });
    if (h > 1e-6) fromBottom(h);
    else { const a = S.m * S.g / S.k; S.ph = 'osc'; S.t = 0; S.h = 0; S.hout = 0; S.Ta = 0; S.o = { a, A: Math.max(0, L.x - a), w: Math.sqrt(S.k / S.m), D: Math.max(L.x, a) }; }
    emax = 1; pops.length = 0; parts.length = 0; ui(true);
  }
  function labResult() { const g = WORLDS[L.w].g, h = height({ m: L.m, k: L.k, x: L.x, g }); return { m: L.m, k: L.k, x: L.x, g, h, t: airTime(h, g), v: speed(h, g), e: 0.5 * L.k * L.x * L.x }; }

  // ---------- 絵 ----------
  const cv = $('tjMain'), ctx = cv.getContext('2d'), bc = $('tjBars'), bx = bc.getContext('2d');
  let W = 300, Hh = 200, BW = 300, BH = 130;
  const view = { top: K.VT0 };
  function fit(c) { const r = c.getBoundingClientRect(), d = Math.min(2, window.devicePixelRatio || 1), w = Math.max(10, Math.round(r.width)), h = Math.max(10, Math.round(r.height)); if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); } c.getContext('2d').setTransform(d, 0, 0, d, 0, 0); return { w, h }; }
  function size() { let s = fit(cv); W = s.w; Hh = s.h; s = fit(bc); BW = s.w; BH = s.h; }
  const sr = rng(20261218), CLOUDS = [], STARS = [], ROCKS = [];
  for (let i = 0; i < 26; i++) CLOUDS.push({ x: (sr() - 0.5) * 2, y: 4 + Math.pow(sr(), 1.6) * 150, s: 0.8 + sr() * 1.6, v: 0.01 + sr() * 0.02 });
  for (let i = 0; i < 70; i++) STARS.push({ x: sr(), y: sr(), r: 0.5 + sr() * 1.1 });
  for (let i = 0; i < 14; i++) ROCKS.push({ x: (sr() - 0.5) * 2, s: 0.15 + sr() * 0.5, k: sr() });
  let tNow = 0, ppm = 60, gy = 30;
  const X = xm => W / 2 + xm * ppm, Y = ym => Hh - gy - ym * ppm;
  function camTarget() { const peak = S.ph === 'osc' ? 0 : Math.max(S.h, S.hout || 0); return Math.max(K.VT0, BEDH + peak * 1.14 + K.CH + 1.2); }
  function mix(a, b, t) { const p = s => [parseInt(s.slice(1, 3), 16), parseInt(s.slice(3, 5), 16), parseInt(s.slice(5, 7), 16)], A = p(a), B = p(b); return 'rgb(' + A.map((v, i) => Math.round(lerp(v, B[i], t))).join(',') + ')'; }
  function otext(c, s, x, y, col, al) { c.textAlign = al || 'left'; c.lineWidth = 3; c.strokeStyle = 'rgba(10,30,50,.55)'; c.lineJoin = 'round'; c.strokeText(s, x, y); c.fillStyle = col || '#fff'; c.fillText(s, x, y); }
  function cloud(x, y, s) { ctx.beginPath(); ctx.ellipse(x, y, s * 1.1, s * 0.42, 0, 0, TAU); ctx.ellipse(x - s * 0.5, y - s * 0.22, s * 0.5, s * 0.38, 0, 0, TAU); ctx.ellipse(x + s * 0.35, y - s * 0.3, s * 0.6, s * 0.46, 0, 0, TAU); ctx.fill(); }

  function drawWorld() {
    const wd = S.world, zt = clamp((view.top - K.VT0) / 60, 0, 1);
    const g = ctx.createLinearGradient(0, 0, 0, Hh);
    if (wd === 0) { g.addColorStop(0, mix('#6fc3ff', '#1d5fc4', zt)); g.addColorStop(1, '#e3f6ff'); }
    else if (wd === 1) { g.addColorStop(0, mix('#d99a63', '#8a5a3c', zt)); g.addColorStop(1, '#f4d7aa'); }
    else { g.addColorStop(0, '#04060d'); g.addColorStop(1, '#161c2e'); }
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, Hh);
    const gY = Y(0);
    if (wd === 2 || (wd === 0 && zt > 0.55)) { ctx.fillStyle = wd === 2 ? '#fff' : 'rgba(255,255,255,' + ((zt - 0.55) * 1.6).toFixed(2) + ')'; for (const s of STARS) { if (s.y * Hh < gY - 6) { ctx.beginPath(); ctx.arc(s.x * W, s.y * Hh * 0.8, s.r, 0, TAU); ctx.fill(); } } }
    if (wd === 2) { const ex = W * 0.2, ey = Hh * 0.2, er = Math.min(W, Hh) * 0.07; ctx.fillStyle = '#3b8fe0'; ctx.beginPath(); ctx.arc(ex, ey, er, 0, TAU); ctx.fill(); ctx.fillStyle = '#7ed492'; ctx.beginPath(); ctx.ellipse(ex - er * 0.25, ey - er * 0.1, er * 0.38, er * 0.5, 0.5, 0, TAU); ctx.fill(); ctx.fillStyle = 'rgba(255,255,255,.75)'; ctx.beginPath(); ctx.ellipse(ex + er * 0.2, ey + er * 0.35, er * 0.5, er * 0.14, -0.3, 0, TAU); ctx.fill(); }
    if (wd === 1) { const sx = W * 0.8, sy = Hh * 0.18; ctx.fillStyle = 'rgba(255,244,214,.9)'; ctx.beginPath(); ctx.arc(sx, sy, Math.min(W, Hh) * 0.035, 0, TAU); ctx.fill(); }
    if (wd === 0) {
      const sx = W * 0.14, sy = Hh * 0.16, r0 = Math.min(W, Hh) * 0.06; ctx.fillStyle = 'rgba(255,236,153,.95)'; ctx.beginPath(); ctx.arc(sx, sy, r0, 0, TAU); ctx.fill(); ctx.fillStyle = 'rgba(255,236,153,.3)'; ctx.beginPath(); ctx.arc(sx, sy, r0 * 1.5, 0, TAU); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,.92)';
      for (const c of CLOUDS) { const span = Math.max(14, W / ppm + 8), xm = ((c.x * span + tNow * c.v * 20) % span + span) % span - span / 2, y = Y(c.y + BEDH); if (y > -40 && y < gY - 20) cloud(X(xm), y, clamp(c.s * ppm, 9, 70)); }
      // 鳥
      for (let i = 0; i < 3; i++) { const by = Y(8 + i * 3.1), span = W + 80, bxp = ((tNow * (26 + i * 7) + i * 173) % span) - 40; if (by > 10 && by < gY - 30) { const fl = Math.sin(tNow * 9 + i) * 4; ctx.strokeStyle = '#33506b'; ctx.lineWidth = 1.8; ctx.beginPath(); ctx.moveTo(bxp - 7, by - fl); ctx.quadraticCurveTo(bxp - 3, by - 4, bxp, by); ctx.quadraticCurveTo(bxp + 3, by - 4, bxp + 7, by - fl); ctx.stroke(); } }
      // 遠くの山
      ctx.fillStyle = '#a5d8b0'; ctx.beginPath(); ctx.moveTo(0, gY); for (let i = 0; i <= 12; i++) { const px = i / 12 * W; ctx.lineTo(px, gY - (Math.sin(i * 1.7) * 0.5 + 1) * clamp(ppm * 0.9, 4, 46)); } ctx.lineTo(W, gY); ctx.closePath(); ctx.fill();
    } else {
      ctx.fillStyle = wd === 1 ? '#c98556' : '#3a4050'; ctx.beginPath(); ctx.moveTo(0, gY); for (let i = 0; i <= 12; i++) { const px = i / 12 * W; ctx.lineTo(px, gY - (Math.sin(i * 2.3 + 1) * 0.5 + 0.8) * clamp(ppm * 0.7, 3, 34)); } ctx.lineTo(W, gY); ctx.closePath(); ctx.fill();
    }
    // 地面
    ctx.fillStyle = wd === 0 ? '#6cc36a' : wd === 1 ? '#b5653c' : '#8d929c'; ctx.fillRect(0, gY, W, Hh - gY);
    ctx.fillStyle = wd === 0 ? '#4ea653' : wd === 1 ? '#96502e' : '#6f747f'; ctx.fillRect(0, gY + Math.max(5, (Hh - gY) * 0.4), W, Hh - gY);
    if (wd !== 0) { for (const r of ROCKS) { const span = Math.max(16, W / ppm + 4), xm = r.x * span / 2, rx = clamp(r.s * ppm, 2, 26); if (wd === 2 && r.k > 0.5) { ctx.fillStyle = '#6f747f'; ctx.beginPath(); ctx.ellipse(X(xm), gY + (Hh - gY) * 0.3, rx * 1.4, rx * 0.35, 0, 0, TAU); ctx.fill(); } else { ctx.fillStyle = wd === 1 ? '#7d4023' : '#5b606b'; ctx.beginPath(); ctx.ellipse(X(xm), gY, rx, rx * 0.6, 0, Math.PI, 0); ctx.fill(); } } }
    if (wd === 0) {
      // 木（設定）
      const tx = X(-4.6), th = K.TREE * ppm; ctx.fillStyle = '#8a5a34'; ctx.fillRect(tx - 0.16 * ppm, gY - th * 0.5, 0.32 * ppm, th * 0.5);
      ctx.fillStyle = '#2f9e44'; for (const [dx, dy, r] of [[0, 0.72, 0.3], [-0.2, 0.55, 0.24], [0.2, 0.55, 0.24], [0, 0.88, 0.18]]) { ctx.beginPath(); ctx.arc(tx + dx * th * 0.8, gY - th * dy, th * r * 0.75, 0, TAU); ctx.fill(); }
      // 3階だてのビル（10 m：国際体操連盟のたとえ）
      const bw = 5.2 * ppm, bh = SRC.FIG_HIGH * ppm, bx0 = X(4.2); ctx.fillStyle = '#e9ecef'; ctx.fillRect(bx0, gY - bh, bw, bh); ctx.fillStyle = '#adb5bd'; ctx.fillRect(bx0 - 0.15 * ppm, gY - bh - 0.25 * ppm, bw + 0.3 * ppm, 0.3 * ppm);
      for (let f = 0; f < 3; f++) for (let c = 0; c < 3; c++) { ctx.fillStyle = f === 0 && c === 1 ? '#8a5a34' : '#74c0fc'; ctx.fillRect(bx0 + (0.55 + c * 1.5) * ppm, gY - (f + 1) * bh / 3 + bh * 0.07, 1.1 * ppm, f === 0 && c === 1 ? bh / 3 - bh * 0.07 : bh * 0.17); }
      ctx.font = '700 10.5px ' + FONT;
      if (th > 46 && tx > 20) otext(ctx, '木 ' + K.TREE + 'm（設定）', tx, gY - th - 5, '#fff', 'center');
      if (bx0 < W - 30 && bh > 60) otext(ctx, '3階だてのビル ' + SRC.FIG_HIGH + 'm', Math.min(W - 4, bx0 + bw / 2 + 30), gY - bh - 8, '#fff', 'right');
      // 花
      for (let i = -7; i <= 7; i++) { if (Math.abs(i) < 3) continue; const fx = X(i * 0.9 + 0.3); ctx.fillStyle = i % 2 ? '#ff8787' : '#ffe066'; ctx.beginPath(); ctx.arc(fx, gY - clamp(0.18 * ppm, 2, 9), clamp(0.07 * ppm, 1.2, 4), 0, TAU); ctx.fill(); }
    }
  }
  function drawRuler() {
    const steps = [0.5, 1, 2, 5, 10, 20, 50, 100, 200]; let st = steps[steps.length - 1]; for (const s of steps) { if (s * ppm >= 30) { st = s; break; } }
    ctx.font = '700 10.5px ' + FONT; ctx.textBaseline = 'middle';
    for (let hm = 0; ; hm += st) { const y = Y(BEDH + hm); if (y < 14) break; ctx.strokeStyle = 'rgba(255,255,255,.4)'; ctx.lineWidth = 1; ctx.setLineDash([3, 5]); ctx.beginPath(); ctx.moveTo(30, y); ctx.lineTo(W, y); ctx.stroke(); ctx.setLineDash([]); otext(ctx, (st < 1 ? hm.toFixed(1) : hm) + 'm', 4, y, '#fff'); }
    ctx.textBaseline = 'alphabetic';
    if (mode === 'game' && G.best > 0.01) { const y = Y(BEDH + G.best); if (y > 12) { ctx.strokeStyle = '#ff922b'; ctx.lineWidth = 1.6; ctx.setLineDash([6, 4]); ctx.beginPath(); ctx.moveTo(30, y); ctx.lineTo(W, y); ctx.stroke(); ctx.setLineDash([]); ctx.font = '800 10.5px ' + FONT; otext(ctx, 'さいこう ' + f2(G.best) + 'm', W * 0.36, y - 4, '#ffe8cc', 'center'); } }
  }
  function drawTramp(d) {
    const yb = Y(BEDH), gY = Y(0), dp = d * ppm, fw = 0.2, lw = clamp(ppm * 0.07, 1.5, 6);
    ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    // 足
    ctx.strokeStyle = '#495057'; ctx.lineWidth = lw; ctx.beginPath();
    for (const s of [-1, 1]) { ctx.moveTo(X(s * FL), yb); ctx.lineTo(X(s * FL * 0.86), gY); ctx.moveTo(X(s * FL * 0.5), yb + lw); ctx.lineTo(X(s * FL * 0.86), gY); }
    ctx.moveTo(X(-FL * 0.92), gY); ctx.lineTo(X(FL * 0.92), gY); ctx.stroke();
    // ばね
    ctx.strokeStyle = '#868e96'; ctx.lineWidth = Math.max(1, lw * 0.5); ctx.beginPath();
    for (const s of [-1, 1]) { const x0 = X(s * FL), x1 = X(s * BL), n = 6; ctx.moveTo(x0, yb); for (let i = 1; i <= n; i++) ctx.lineTo(lerp(x0, x1, i / n), yb + (i === n ? 0 : (i % 2 ? -1 : 1) * lw * 0.9)); }
    ctx.stroke();
    // ベッド
    ctx.strokeStyle = '#e8590c'; ctx.lineWidth = lw * 1.1; ctx.beginPath(); ctx.moveTo(X(-BL), yb);
    ctx.bezierCurveTo(X(-BL * 0.4), yb + dp * 0.25, X(-fw - 0.35), yb + dp, X(-fw), yb + dp); ctx.lineTo(X(fw), yb + dp);
    ctx.bezierCurveTo(X(fw + 0.35), yb + dp, X(BL * 0.4), yb + dp * 0.25, X(BL), yb); ctx.stroke();
    // わくのカバー
    ctx.strokeStyle = '#1c7ed6'; ctx.lineWidth = lw * 1.9; ctx.beginPath(); for (const s of [-1, 1]) { ctx.moveTo(X(s * (FL + 0.04)), yb - lw * 0.4); ctx.lineTo(X(s * (BL + 0.02)), yb - lw * 0.4); } ctx.stroke();
  }
  function drawChar(cx, fy, cs, st) {
    const u = cs / 2, body = '#35c9a5', line = '#168a72';
    ctx.save(); ctx.translate(cx, fy); ctx.scale(st.sx, st.sy); ctx.translate(0, -u * 1.02); ctx.rotate(st.rot); ctx.scale(st.tw, 1);
    ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    const lw = Math.max(1.4, u * 0.13);
    // 足
    const sp = st.split, tk = st.tuck, lx = 0.24 + sp * 0.62, ly = 1.0 - sp * 0.42 - tk * 0.26;
    ctx.strokeStyle = line; ctx.lineWidth = lw * 1.5; ctx.beginPath(); for (const s of [-1, 1]) { ctx.moveTo(s * 0.22 * u, 0.5 * u); ctx.lineTo(s * lx * u, ly * u); } ctx.stroke();
    ctx.fillStyle = '#ff922b'; for (const s of [-1, 1]) { ctx.beginPath(); ctx.ellipse(s * (lx + 0.07) * u, ly * u, 0.2 * u, 0.12 * u, s * sp * 0.6, 0, TAU); ctx.fill(); }
    // うで
    const ay = lerp(0.32, -0.68, st.arm) + tk * 0.3 * st.arm, ax = lerp(0.92, 0.84, st.arm) - tk * 0.2;
    ctx.strokeStyle = line; ctx.lineWidth = lw * 1.3; ctx.beginPath(); for (const s of [-1, 1]) { ctx.moveTo(s * 0.52 * u, -0.02 * u); ctx.lineTo(s * ax * u, ay * u); } ctx.stroke();
    ctx.fillStyle = body; for (const s of [-1, 1]) { ctx.beginPath(); ctx.arc(s * ax * u, ay * u, 0.11 * u, 0, TAU); ctx.fill(); }
    // 体
    ctx.fillStyle = body; ctx.strokeStyle = line; ctx.lineWidth = lw; ctx.beginPath(); ctx.ellipse(0, -0.02 * u, 0.62 * u, 0.7 * u, 0, 0, TAU); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#d8fff2'; ctx.beginPath(); ctx.ellipse(0, 0.2 * u, 0.36 * u, 0.36 * u, 0, 0, TAU); ctx.fill();
    // 頭のばね
    const bend = clamp(-st.v * 0.012, -0.25, 0.25); ctx.strokeStyle = '#f08c00'; ctx.lineWidth = lw * 0.8; ctx.beginPath(); ctx.moveTo(0, -0.7 * u); const n = 5, hl = (0.34 + bend) * u; for (let i = 1; i <= n; i++) ctx.lineTo((i % 2 ? 1 : -1) * 0.1 * u * (i < n ? 1 : 0), -0.7 * u - hl * i / n); ctx.stroke();
    ctx.fillStyle = '#ffd43b'; ctx.beginPath(); ctx.arc(0, -0.7 * u - hl - 0.08 * u, 0.13 * u, 0, TAU); ctx.fill();
    // 顔
    if (u > 5) {
      ctx.fillStyle = '#123a52'; const ey = -0.24 * u;
      if (st.face === 2) { ctx.lineWidth = lw * 0.7; ctx.strokeStyle = '#123a52'; for (const s of [-1, 1]) { ctx.beginPath(); ctx.moveTo(s * 0.3 * u, ey - 0.07 * u); ctx.lineTo(s * 0.14 * u, ey); ctx.lineTo(s * 0.3 * u, ey + 0.07 * u); ctx.stroke(); } }
      else for (const s of [-1, 1]) { ctx.beginPath(); ctx.ellipse(s * 0.22 * u, ey, 0.075 * u, 0.1 * u, 0, 0, TAU); ctx.fill(); }
      ctx.fillStyle = 'rgba(255,135,135,.75)'; for (const s of [-1, 1]) { ctx.beginPath(); ctx.ellipse(s * 0.4 * u, -0.08 * u, 0.09 * u, 0.06 * u, 0, 0, TAU); ctx.fill(); }
      ctx.strokeStyle = '#123a52'; ctx.lineWidth = lw * 0.7; ctx.beginPath();
      if (st.face === 1) { ctx.fillStyle = '#c2255c'; ctx.ellipse(0, -0.04 * u, 0.1 * u, 0.12 * u, 0, 0, TAU); ctx.fill(); } else { ctx.arc(0, -0.1 * u, 0.13 * u, 0.15 * Math.PI, 0.85 * Math.PI); ctx.stroke(); }
    }
    ctx.restore();
  }
  function star(x, y, r, col) { ctx.fillStyle = col; ctx.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r * 0.45 : r; ctx.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } ctx.closePath(); ctx.fill(); }

  function draw() {
    gy = Math.max(22, Hh * 0.1); ppm = (Hh - gy) / view.top;
    ctx.clearRect(0, 0, W, Hh); drawWorld(); drawRuler();
    const p = pos(), d = Math.max(0, -p.y);
    // はなれたあとの、ベッドのゆれ
    const wob = S.ph === 'air' ? -0.07 * Math.exp(-S.sinceOff * 7) * Math.sin(S.sinceOff * 34) * Math.min(1, S.h) : 0;
    drawTramp(d > 0 ? d : wob);
    // 合図の輪
    if (mode === 'game' && S.ph === 'air' && S.apex && !G.over) { const rem = S.Ta - S.t; if (rem < K.CUE) { const yb = Y(BEDH), k = rem / K.CUE, rx = (0.45 + k * 1.6) * ppm; ctx.lineWidth = 3; ctx.strokeStyle = 'rgba(255,255,255,.95)'; ctx.beginPath(); ctx.ellipse(X(0), yb, 0.45 * ppm, Math.max(3, 0.12 * ppm), 0, 0, TAU); ctx.stroke(); ctx.strokeStyle = rem * 1000 <= K.W[1] ? '#ffd43b' : 'rgba(255,212,59,.75)'; ctx.beginPath(); ctx.ellipse(X(0), yb, rx, Math.max(3, rx * 0.27), 0, 0, TAU); ctx.stroke(); } }
    // キャラクター
    const cs = Math.max(K.CH * ppm, 20), st = { sx: 1, sy: 1, rot: 0, tw: 1, arm: 0, split: 0, tuck: 0, face: 0, v: p.v };
    if (S.ph !== 'air') { const D = Math.max(refDepth(), 0.05), q = clamp(d / D, 0, 1); st.sy = 1 - 0.2 * q; st.sx = 1 + 0.14 * q; st.arm = 0.15; st.tuck = 0.5 * q; }
    else {
      const up = clamp(p.v / Math.max(S.v0, 0.1), -1, 1); st.sy = 1 + 0.1 * Math.abs(up); st.sx = 1 - 0.06 * Math.abs(up); st.arm = clamp(0.5 + up * 0.6, 0, 1); st.face = up > 0.2 ? 1 : 0;
      if (S.trick) { const q = clamp((S.t - S.trick.t0) / S.trick.dur, 0, 1), bell = Math.sin(q * Math.PI); st.face = 1; if (S.trick.i === 0) { st.split = bell; st.arm = 0.2 + 0.5 * bell; } else if (S.trick.i === 1) { st.tw = Math.cos(q * TAU * 1.5); if (Math.abs(st.tw) < 0.15) st.tw = 0.15 * (st.tw < 0 ? -1 : 1); st.arm = 1; } else { st.rot = -TAU * sm(q); st.tuck = bell; st.arm = 0.3; } }
    }
    if (S.fail) { st.face = 2; st.rot = 0.5; st.arm = 0.9; }
    const fy = Y(BEDH + p.y); drawChar(X(0), fy, cs, st);
    // 粒
    for (const q of parts) { const a = 1 - q.t / q.life, px = X(q.x), py = Y(q.y); ctx.globalAlpha = clamp(a, 0, 1); if (q.star) star(px, py, clamp(0.13 * ppm, 3, 8), q.col); else { ctx.fillStyle = q.col; ctx.beginPath(); ctx.arc(px, py, clamp(0.05 * ppm, 1.5, 4), 0, TAU); ctx.fill(); } }
    ctx.globalAlpha = 1;
    // 文字
    pops.forEach((q, i) => { const a = clamp(1 - q.t / 1.1, 0, 1); ctx.globalAlpha = a; ctx.font = '800 ' + (W < 420 ? 17 : 21) + 'px ' + FONT; const y = clamp(Y(BEDH + q.y) - q.t * 26 - i * 4, 60, Hh - 30); otext(ctx, q.txt, W / 2, y, q.col, 'center'); });
    ctx.globalAlpha = 1;
    if (S.ph === 'osc') { ctx.font = '800 ' + (W < 420 ? 14 : 17) + 'px ' + FONT; otext(ctx, 'ばねの力が足りなくて、とべません', W / 2, Hh * 0.4, '#fff', 'center'); }
    if (mode === 'lab') { ctx.font = '700 11px ' + FONT; otext(ctx, WORLDS[S.world].name + '（重力 ' + f2(S.g) + ' m/s²）', 34, 16, '#fff'); }
    else { ctx.font = '700 11px ' + FONT; otext(ctx, 'ベッドからの高さ', 34, 16, '#fff'); }
  }
  function drawBars() {
    const e = energy(); emax = Math.max(emax, e.total, 1);
    const c = bx; c.clearRect(0, 0, BW, BH);
    const items = [['運動', e.ke, '#f08c00'], ['ばね（弾性）', e.ee, '#2f9e44'], ['位置', e.pe, '#1c7ed6'], ['合計', e.total, '#868e96']];
    const pl = 12, pr = 12, pt = 24, pb = 34, gw = (BW - pl - pr) / items.length, bw = Math.min(64, gw * 0.56), h0 = BH - pb;
    c.strokeStyle = '#ced4da'; c.lineWidth = 1; c.beginPath(); c.moveTo(pl, h0 + 0.5); c.lineTo(BW - pr, h0 + 0.5); c.stroke();
    items.forEach((it, i) => { const cx = pl + gw * (i + 0.5), bh = clamp(it[1] / emax, 0, 1) * (h0 - pt); c.fillStyle = '#e9ecef'; c.fillRect(cx - bw / 2, pt, bw, h0 - pt); c.fillStyle = it[2]; c.fillRect(cx - bw / 2, h0 - bh, bw, bh);
      c.textAlign = 'center'; c.fillStyle = '#123a52'; c.font = '800 ' + (BW < 420 ? 11 : 12.5) + 'px ' + FONT; c.fillText(it[0], cx, h0 + 15); c.font = '700 ' + (BW < 420 ? 10.5 : 12) + 'px ' + FONT; c.fillStyle = '#495057'; c.fillText(Math.round(Math.max(0, it[1])) + ' J', cx, h0 + 29); });
    c.textAlign = 'left'; c.font = '700 11px ' + FONT; c.fillStyle = '#495057'; c.fillText('エネルギー（J＝ジュール）', pl, 14);
  }

  // ---------- 表示 ----------
  function msg(s) { $('tjMsg').textContent = s; }
  let uiT = 0;
  function ui(force) {
    const now = performance.now(); if (!force && now - uiT < 90) return; uiT = now;
    const p = pos();
    $('tjHudH').textContent = f2(Math.max(0, p.y)) + ' m';
    document.querySelectorAll('[data-trick]').forEach(b => { b.disabled = !(mode === 'game' && G.live && S.ph === 'air' && !S.trick && !S.fail); });
    if (mode === 'game') {
      $('tjHudS').textContent = G.over ? 'おしまい' : G.on ? ('のこり ' + Math.max(0, K.NJ - G.j) + '回') : 'じゅんび中';
      $('gBest').textContent = f2(G.best) + ' m'; $('gScore').textContent = G.score + '点';
      $('gCombo').textContent = G.combo + '回'; $('gComboS').textContent = 'さいこう ' + G.maxCombo + '回';
      $('gLeft').textContent = Math.max(0, K.NJ - G.j) + '回'; $('gLeftS').textContent = '技 ' + G.tricks + '回・ぴったり ' + G.cnt[0] + '回';
      $('gBestS').textContent = G.best >= SRC.FIG_HIGH ? '3階だてのビルより高い' : G.best + BEDH >= K.TREE ? '木（設定）より高い' : 'ベッドからの高さ';
    } else {
      $('tjHudS').textContent = S.ph === 'osc' ? 'とべません' : '空中 ' + f2(airTime(S.h, S.g)) + '秒';
    }
  }
  function labUi() {
    const r = labResult(), ok = r.h > 1e-6;
    $('vM').textContent = L.m + ' kg'; $('vK').textContent = L.k + ' N/m'; $('vX').textContent = f2(L.x) + ' m（' + Math.round(L.x * 100) + ' cm）';
    $('lH').textContent = ok ? f2(r.h) + ' m' : 'とべません'; $('lT').textContent = ok ? f2(r.t) + ' 秒' : '—'; $('lV').textContent = ok ? f2(r.v) + ' m/秒' : '—'; $('lE').textContent = Math.round(r.e) + ' J';
    $('lF').innerHTML = ok
      ? '<b>' + WORLDS[L.w].name + '</b>での計算：高さ h ＝ k×x×x ÷（2×m×g）− x ＝ ' + L.k + '×' + f2(L.x) + '×' + f2(L.x) + ' ÷（2×' + L.m + '×' + f2(r.g) + '）− ' + f2(L.x) + ' ＝ <b>' + f2(r.h) + ' m</b>。空中にいる時間 t ＝ 2×√(2×h÷g) ＝ <b>' + f2(r.t) + ' 秒</b>。'
      : '<b>' + WORLDS[L.w].name + '</b>での計算：高さ h ＝ k×x×x ÷（2×m×g）− x が0より小さくなりました。ばねの力が足りなくて、ベッドからはなれられません（この体重だと、のっているだけで ' + f2(L.m * r.g / L.k) + ' m しずみます）。ばねを強くするか、しずみこみを深くするか、体重を軽くしてみましょう。';
    $('lTbl').innerHTML = WORLDS.map((w, i) => { const h = height({ m: L.m, k: L.k, x: L.x, g: w.g }); return '<tr' + (i === L.w ? ' class="on"' : '') + '><td>' + w.name + '（' + f2(w.g) + ' m/s²）</td><td class="n">' + (h > 1e-6 ? f2(h) + ' m' : 'とべません') + '</td><td class="n">' + (h > 1e-6 ? f2(airTime(h, w.g)) + ' 秒' : '—') + '</td></tr>'; }).join('');
    document.querySelectorAll('[data-world]').forEach(b => { const on = +b.dataset.world === L.w; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); });
    msg(ok ? WORLDS[L.w].name + 'では、高さ ' + f2(r.h) + ' m、空中にいる時間は ' + f2(r.t) + ' 秒です（空気のていこう・ベッドでのロスは0として計算）。' : 'ばねの力が足りなくて、とべません。');
  }
  function setMode(m) {
    mode = m === 'lab' ? 'lab' : 'game'; const g = mode === 'game';
    $('mGame').classList.toggle('on', g); $('mGame').setAttribute('aria-pressed', g); $('mLab').classList.toggle('on', !g); $('mLab').setAttribute('aria-pressed', !g);
    $('tjGameBox').hidden = !g; $('tjLabBox').hidden = g; $('tjSumG').hidden = !g; $('tjSumL').hidden = g; $('tjLabOut').hidden = g;
    $('tjH1').textContent = g ? '① タイミングよく ふみこんで、高くとぼう' : '① 体重・ばね・重力を変えて、とばしてみよう';
    $('tjH2').textContent = g ? '② けっか' : '② 計算のけっか';
    $('tjHint').innerHTML = g ? '👆 キャラクターが落ちてくると、ベッドに<b>輪</b>が出ます。足がつくしゅんかんに「ふみこむ！」（絵をタップしてもOK）。空中では、技のボタンがおせます。技が終わる前に着地すると「しりもち」です。'
      : '🔬 スライダーを動かすと、すぐに計算しなおします。いちばん下までしずめた所から手をはなした、と考えた計算です。体重・ばねの強さ・しずみこみのはじめの値とはんいは、<b>設定（めやす）</b>です。';
    $('tjHudL').textContent = 'いまの高さ';
    view.top = K.VT0;
    if (g) resetGame(); else { labApply(); labUi(); }
    draw(); drawBars();
  }
  function setRun(v) { running = !!v; const b = $('tjPause'); b.textContent = running ? '⏸ とめる' : '▶ うごかす'; b.setAttribute('aria-pressed', !running); if (running) { lastFrame = 0; requestAnimationFrame(loop); } }
  let rafOn = false;
  function tick(dt) {
    advance(dt); tNow += dt;
    for (let i = parts.length - 1; i >= 0; i--) { const q = parts[i]; q.t += dt; q.vy -= 9 * dt; q.x += q.vx * dt; q.y += q.vy * dt; if (q.t > q.life) parts.splice(i, 1); }
    for (let i = pops.length - 1; i >= 0; i--) { pops[i].t += dt; if (pops[i].t > 1.1) pops.splice(i, 1); }
    view.top += (camTarget() - view.top) * (1 - Math.exp(-dt * 3.2));
  }
  function loop(ts) {
    if (!running) { rafOn = false; return; }
    rafOn = true;
    const dt = lastFrame ? Math.min(0.05, (ts - lastFrame) / 1000) : 0; lastFrame = ts;
    tick(dt * (mode === 'lab' && L.ff ? K.FF : 1)); draw(); drawBars(); ui(false);
    requestAnimationFrame(loop);
  }

  // ---------- 入力 ----------
  cv.addEventListener('pointerdown', e => { if (mode === 'game') { e.preventDefault(); onPush(); } });
  const pb = $('tjPush');
  pb.addEventListener('pointerdown', e => { e.preventDefault(); onPush(); });
  pb.addEventListener('click', e => { if (e.detail === 0) onPush(); });
  document.querySelectorAll('[data-trick]').forEach(b => { b.addEventListener('pointerdown', e => { e.preventDefault(); doTrick(+b.dataset.trick); ui(true); }); b.addEventListener('click', e => { if (e.detail === 0) { doTrick(+b.dataset.trick); ui(true); } }); });
  document.addEventListener('keydown', e => {
    const t = e.target, tag = t && t.tagName; if (e.repeat || e.ctrlKey || e.metaKey || e.altKey || mode !== 'game') return;
    if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || tag === 'A' || tag === 'SUMMARY') return;
    if (e.code === 'Space' || (e.key === 'Enter' && tag !== 'BUTTON')) { if (tag === 'BUTTON' && t !== pb) return; e.preventDefault(); onPush(); }
    else if (e.key === '1' || e.key === '2' || e.key === '3') { doTrick(+e.key - 1); ui(true); }
  });
  $('mGame').addEventListener('click', () => setMode('game'));
  $('mLab').addEventListener('click', () => setMode('lab'));
  $('tjPause').addEventListener('click', () => setRun(!running));
  const sM = $('sM'), sK = $('sK'), sX = $('sX');
  sM.min = K.MMIN; sM.max = K.MMAX; sK.min = K.KMIN; sK.max = K.KMAX; sK.step = K.KSTEP; sX.min = K.XMIN; sX.max = K.XMAX;
  function slSync() { sM.value = L.m; sK.value = L.k; sX.value = L.x; }
  function onSl() { L.m = +sM.value; L.k = +sK.value; L.x = +sX.value; labApply(); labUi(); if (!running) { draw(); drawBars(); } }
  [sM, sK, sX].forEach(s => s.addEventListener('input', onSl));
  document.querySelectorAll('[data-world]').forEach(b => b.addEventListener('click', () => { L.w = +b.dataset.world; labApply(); labUi(); if (!running) { draw(); drawBars(); } }));
  $('tjFF').addEventListener('click', () => { L.ff = !L.ff; const b = $('tjFF'); b.classList.toggle('on', L.ff); b.setAttribute('aria-pressed', L.ff); b.textContent = L.ff ? '⏩ 早送り中（' + K.FF + '倍）' : '⏩ 早送り'; });
  $('tjLabReset').addEventListener('click', () => { L.m = K.M0; L.k = K.K0; L.x = K.X0; L.w = 0; slSync(); labApply(); labUi(); if (!running) { draw(); drawBars(); } });

  // ---------- シェア ----------
  const shareText = () => {
    if (mode === 'lab') { const r = labResult(); return r.h > 1e-6 ? WORLDS[L.w].name + 'でトランポリン：体重' + L.m + 'kg・ばね' + L.k + 'N/m・しずみこみ' + f2(L.x) + 'mで、高さ' + f2(r.h) + 'm・空中' + f2(r.t) + '秒（計算）｜トランポリン シミュレーター' : 'ばねの力が足りなくて、とべませんでした｜トランポリン シミュレーター'; }
    return 'トランポリンで さいこう ' + f2(G.best) + 'm、' + G.score + '点（ぴったり' + G.cnt[0] + '回・技' + G.tricks + '回）｜トランポリン シミュレーター';
  };
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  let rz = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { size(); draw(); drawBars(); }, 120); });
  size(); slSync(); resetGame(); draw(); drawBars();
  if (RM) { setRun(false); msg('動きをへらす設定になっているので、とめた状態ではじめています。「▶ うごかす」か「ふみこむ！」で動きます。'); } else requestAnimationFrame(loop);

  // ---------- テスト用 ----------
  window.__t = {
    K, SRC, height, airTime, speed, depth,
    energy() { const e = energy(); return { ke: +e.ke.toFixed(3), ee: +e.ee.toFixed(3), pe: +e.pe.toFixed(3), total: +e.total.toFixed(3) }; },
    mode(m) { if (m) setMode(m); return mode; },
    lab(o) { o = o || {}; if (mode !== 'lab') setMode('lab'); if (o.m !== undefined) L.m = clamp(+o.m, K.MMIN, K.MMAX); if (o.k !== undefined) L.k = clamp(+o.k, K.KMIN, K.KMAX); if (o.x !== undefined) L.x = clamp(+o.x, K.XMIN, K.XMAX); if (o.w !== undefined) L.w = clamp(+o.w | 0, 0, 2); slSync(); labApply(); labUi(); draw(); drawBars(); const r = labResult(); return { h: +r.h.toFixed(4), t: +r.t.toFixed(4), v: +r.v.toFixed(4), e: +r.e.toFixed(2) }; },
    run(sec, step) { step = step || 1 / 240; let mn = Infinity, mx = -Infinity; for (let t = 0; t < sec; t += step) { tick(step); const e = energy().total; mn = Math.min(mn, e); mx = Math.max(mx, e); } draw(); drawBars(); ui(true); return { eMin: +mn.toFixed(3), eMax: +mx.toFixed(3), y: +pos().y.toFixed(4) }; },
    push() { onPush(); return this.s; }, trick(i) { return doTrick(i); }, pause(v) { setRun(!v); return running; },
    // n 回ぶん、着地とのずれ off（ミリ秒）でおしたことにして、ゲームを進める（trick を入れると、毎回いちばん上でその技を出す）
    auto(n, off, trick) { if (mode !== 'game') setMode('game'); resetGame(); G.on = true; const step = 1 / 2000; let guard = 0; n = Math.min(n || K.NJ, K.NJ);
      while (!G.over && guard++ < 4e6) { if (S.ph === 'air') { if (off !== null && off !== undefined && S.tap === null && S.Ta - S.t <= step * 1.5 && G.j < n) S.tap = off; if (trick !== undefined && !S.trick && !S.did && G.live && S.Ta > K.TD[trick] + 0.05) { doTrick(trick); S.did = true; } } else S.did = false; tick(step); if (G.j >= n && S.ph === 'air' && S.apex && n < K.NJ) break; }
      draw(); drawBars(); ui(true); return this.s; },
    get s() { const p = pos(); return { mode, running, ph: S.ph, y: +p.y.toFixed(4), h: +S.h.toFixed(4), Ta: +(S.Ta || 0).toFixed(4), rem: S.ph === 'air' ? +(S.Ta - S.t).toFixed(4) : null, g: S.g, m: S.m, k: S.k, world: WORLDS[S.world].id, on: G.on, live: G.live, over: G.over, j: G.j, score: G.score, best: +G.best.toFixed(4), combo: G.combo, maxCombo: G.maxCombo, tricks: G.tricks, cnt: G.cnt.slice(), viewTop: +view.top.toFixed(2), w: W, hh: Hh, reducedMotion: RM, hud: $('tjHudH').textContent + ' ' + $('tjHudS').textContent, msg: $('tjMsg').textContent, share: shareText() }; },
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
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a_}} for q, a_ in FAQ]}
    for s, _, _ in REL:
        assert os.path.isfile(os.path.join(ROOT, "sims", s, "index.html")), f"関連リンクのページがありません: {s}"
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{a_}</dd>" for q, a_ in FAQ)
    refs = "".join(f"<li>{r}</li>" for r in REFS)
    js = JS.replace("__CONST__", json.dumps(K, ensure_ascii=False)).replace("__SRC__", json.dumps(SRC, ensure_ascii=False))
    body = (BODY.replace("__NJ__", str(K["NJ"])).replace("__GM__", str(K["GM"])).replace("__GK__", str(K["GK"]))
            .replace("__TR0__", str(K["TR"][0])).replace("__TR1__", str(K["TR"][1])).replace("__TR2__", str(K["TR"][2])))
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
    <p class="tj-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead">{esc(LEAD)}</p>
    <p class="tj-note" style="font-weight:400">{esc(NOTE)}</p>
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
