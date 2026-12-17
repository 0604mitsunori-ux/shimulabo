# -*- coding: utf-8 -*-
"""ホットケーキを焼くゲーム（2026-12-17・リクエスト「ホットケーキを作るゲーム」「ホットケーキ」）
   sims/hotcake-yaku/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_hotcake_yaku.py
   ① 焼く（まぜる→フライパンの温度→生地を流す→ひっくり返す→お皿へ。上から見た絵＋断面図）  ② 採点（焼き色・ふくらみ・中の火の通り）
   ③ 実験モード（ふくらむ＝二酸化炭素／茶色くなる＝メイラード反応・カラメル化／まぜすぎ＝グルテン／表面の泡が合図）
   数字は定数 K（出どころは REFS）。熱の伝わり方・色のつく速さなど、出典にない値は「設定（めやす）」としてページに書く。
   本文の表の数字は、このファイルの simulate()（JS と同じ計算）で出したもの。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "hotcake-yaku"
NAME = "ホットケーキを焼くゲーム"
CAT = "あそぶ・実験"
TITLE = "ホットケーキを焼くゲーム｜まぜる・温度・ひっくり返すタイミングで採点。ふくらむ理由と焼き色の科学｜シミュラボ"
DESC = ("材料をまぜて、フライパンの温度を決めて、生地を流し、表面の泡を見てひっくり返す無料のホットケーキゲーム。"
        "焼き色・ふくらみ・中の火の通りで100点満点の採点。断面図のアニメで、ベーキングパウダーの二酸化炭素でふくらむわけ、"
        "メイラード反応とカラメル化で茶色くなるわけ、まぜすぎるとグルテンでかたくなるわけを実験できます。")
OG_T = "ホットケーキを\n焼くゲーム"
OG_D = "まぜすぎ注意。泡がプツプツ出たら、ひっくり返す合図。焼き色・ふくらみ・中の火の通りで採点する、科学つきのホットケーキゲーム。"
H1 = "ホットケーキを<br>焼くゲーム"
LEAD = ("材料をまぜる → フライパンの温度を決める → 生地を流す → 泡を見てひっくり返す → お皿にのせる。"
        "焼き色・ふくらみ・中の火の通りの3つで採点します。下の断面図で、生地の中で何が起きているかも見えます。")
NOTE = ("💌 このページは、「ホットケーキを作るゲーム」（理由：「なんとなく」）と「ホットケーキ」（2件）というリクエストにこたえて作りました。"
        "材料の量、まぜる回数、焼く時間、ホットプレートの温度は製菓メーカーの公式ページの数字、まぜる回数と厚さの関係は自由研究用の資料の数字、"
        "メイラード反応が速く進む温度は事典の数字を使っています。熱の伝わり方、色のつく速さ、泡の出方、点数のつけ方は、ゲーム用に決めた設定（めやす）です（くわしくは下の解説と参考資料）。")

# ---------- 定数（出どころは REFS。本文の数字と JS の数字は、ここから入れる） ----------
K = dict(
    # --- 出典のある数字 ---
    MIXG=150, MILK=100, EGG=1, MAI=3,      # ミックス150g・牛乳100ml・卵1個で3枚分（メーカー公式）
    MIXSTD=30,                             # まぜる回数：右に15回＋左に15回（メーカー公式）
    SEC1=180, SEC2=120,                    # 弱火で約3分→うら返して約2分（メーカー公式）
    TSTD=160,                              # ホットプレートなら約160℃（メーカー公式FAQ）
    POURH=30,                              # 約30cm上から流す（メーカー公式FAQ）
    MIXH=[[30, 2.5], [60, 2.1], [90, 1.3]],  # まぜた回数→焼いた厚さcm（学研キッズネットの自由研究資料の例）
    HMAX=2.5,
    TM=140, TM2=165,                       # メイラード反応が速く進む温度（Wikipedia 英語版 Maillard reaction）
    TC=170,                                # ショ糖（砂糖）のカラメル化の温度（Wikipedia 英語版 Caramelization の表）
    BOIL=100,                              # 水の沸点（1気圧）
    TDONE=75, HOLD=60,                     # 加熱のめやす：中心部分75℃で1分間以上（厚生労働省）
    # --- 設定（めやす）：出典にない値。ゲーム用に決めた ---
    ROOM=20,          # 生地と部屋の温度 ℃
    H0=1.0,           # 流したときの生地の厚さ cm
    N=12, DT=0.25,    # 生地を12の層に分けて、0.25秒きざみで計算
    ALPHA=0.0045,     # 生地の中の熱の伝わりやすさ cm²/秒（標準の焼き方で中まで火が通るように決めた）
    BI=3.0, BA=0.02,  # フライパンとの熱のやりとり・空気との熱のやりとり
    G0=40, G1=85,     # この温度のあいだで、二酸化炭素がふえて生地がふくらむ
    U0=0.45, U1=0.75, # ふくらみがこの割合になると、表面に泡が出はじめる／出すぎる
    SIG=[0.4, 0.8],   # 泡がこのあいだのとき「ひっくり返す合図」
    ESC=120, LOSS=0.3,   # 泡が出すぎてから120秒で、ふくらみが最大3割へる
    EARLY=0.75,       # 底がかたまる前にひっくり返すと、ふくらみが0.75倍（形がくずれる）
    PRE=0.02, PREMAX=0.9, DRY=2700, CR=0.75, TAU=8,   # 表面がかわく速さ・かわいた表面の温度（100℃＋0.75×(フライパン−100℃)）
    KB=0.0062, SC=16, KC=0.0006,   # 色のつく速さ（表面140℃で1秒に0.0062、16℃上がるごとに2倍。170℃をこえるとカラメル化のぶんを足す）
    BOK=[0.7, 1.3],  # 「きつね色」とする色のはんい
    MIXLOW=20, LOWA=0.6, LOWB=0.02,   # 20回より少ないと、まざりきらず、ふくらみがへる
    HFLOOR=1.1, OVER=0.01,            # 90回より多いとき：1回につき0.01cmへる（下限1.1cm）
    REST=60,          # お皿にのせてから60秒の余熱も計算に入れる
    PT=[20, 15, 30, 35],  # 配点：おもての色20・うらの色15・ふくらみ30・中の火の通り35
    BURN=1.9, PEN=10, RANK=[90, 78, 55],   # まっ黒こげの面は1面につき10点引く。S・A・Bの点数
    TMIN=120, TMAX=240, MIXMAX=120, SECMAX=600,
)


def clamp(v, a, b): return max(a, min(b, v))


def pot(mix):
    p = K["MIXH"]
    if mix <= p[0][0]: return p[0][1]
    for a, b in zip(p, p[1:]):
        if mix <= b[0]: return a[1] + (b[1] - a[1]) * (mix - a[0]) / (b[0] - a[0])
    return max(K["HFLOOR"], p[-1][1] - (mix - p[-1][0]) * K["OVER"])


def simulate(temp, sec1, sec2, mix):
    """JS の step()/flip()/finish() と同じ計算。"""
    C = K; N = C["N"]; dt = C["DT"]
    S = dict(P=pot(mix), mixF=(C["LOWA"] + C["LOWB"] * mix) if mix < C["MIXLOW"] else 1.0, T=[float(C["ROOM"])] * N, Tm=[float(C["ROOM"])] * N,
             hold=[0.0] * N, h=C["H0"], esc=0.0, bub=0.0, rise=0.0, phase=1, early=False, sig=[None, None],
             c=[dict(T=float(C["ROOM"]), d=0.0, B=0.0, first=True), dict(T=float(C["ROOM"]), d=0.0, B=0.0, first=False)], t=0.0)

    def step(Tp):
        T = S["T"]; dx = S["h"] / N; k = C["ALPHA"] * dt / (dx * dx)
        Tb = (T[0] + C["BA"] * C["ROOM"]) / (1 + C["BA"]) if Tp is None else min(C["BOIL"], (T[0] + C["BI"] * Tp) / (1 + C["BI"]))
        Ta = (T[N - 1] + C["BA"] * C["ROOM"]) / (1 + C["BA"])
        n = [0.0] * N; g = 0.0
        for i in range(N):
            lo = 2 * (Tb - T[0]) if i == 0 else T[i - 1] - T[i]
            hi = 2 * (Ta - T[i]) if i == N - 1 else T[i + 1] - T[i]
            n[i] = min(C["BOIL"], T[i] + k * (lo + hi))
        for i in range(N):
            if n[i] > S["Tm"][i]: S["Tm"][i] = n[i]
            if n[i] >= C["TDONE"]: S["hold"][i] += dt
            g += clamp((S["Tm"][i] - C["G0"]) / (C["G1"] - C["G0"]), 0, 1)
        S["T"] = n; S["rise"] = g / N
        if S["phase"] == 1:
            S["bub"] = clamp((S["rise"] - C["U0"]) / (C["U1"] - C["U0"]), 0, 1)
            if S["bub"] >= 1: S["esc"] = min(1, S["esc"] + dt / C["ESC"])
            S["c"][1]["d"] = min(C["PREMAX"], S["c"][1]["d"] + dt * C["PRE"] * clamp((n[N - 1] - 30) / 40, 0, 1))
            for j in (0, 1):
                if S["sig"][j] is None and S["bub"] >= C["SIG"][j]: S["sig"][j] = S["t"]
        S["h"] = C["H0"] + (S["P"] - C["H0"]) * S["mixF"] * (C["EARLY"] if S["early"] else 1) * S["rise"] * (1 - C["LOSS"] * S["esc"])
        for j in (0, 1):
            cc = S["c"][j]
            if j == 0 and Tp is not None:
                if cc["d"] < 1:
                    tg = min(Tp, C["BOIL"]); cc["d"] += dt * max(0, Tp - C["BOIL"]) / C["DRY"] * (0.2 + 0.8 * clamp((n[0] - 20) / 60, 0, 1))
                else:
                    tg = C["BOIL"] + C["CR"] * (Tp - C["BOIL"])
            else:
                tg = Ta if j == 1 else Tb
            cc["T"] += (tg - cc["T"]) * min(1, dt / C["TAU"])
            if cc["T"] > C["BOIL"]: cc["B"] += dt * C["KB"] * 2 ** ((cc["T"] - C["TM"]) / C["SC"])
            if cc["T"] > C["TC"]: cc["B"] += dt * C["KC"] * (cc["T"] - C["TC"])
        S["t"] += dt

    for _ in range(round(sec1 / dt)): step(temp)
    S["early"] = S["c"][0]["d"] < 1; S["bubFlip"] = S["bub"]; S["hFlip"] = S["h"]; S["crustT"] = S["c"][0]["T"]
    S["T"].reverse(); S["Tm"].reverse(); S["hold"].reverse(); S["c"].reverse(); S["phase"] = 2
    for _ in range(round(sec2 / dt)): step(temp)
    S["phase"] = 3
    for _ in range(round(C["REST"] / dt)): step(None)
    return result(S, mix)


def col_score(B):
    lo, hi = K["BOK"]
    if B < lo: return (B / lo) ** 1.2
    if B <= hi: return 1.0
    return max(0.0, 1 - (B - hi) / 1.2)


def col_name(B):
    return "白っぽい" if B < 0.25 else "うすい色" if B < K["BOK"][0] else "きつね色" if B <= K["BOK"][1] else "こげ茶色" if B <= K["BURN"] else "まっ黒こげ"


def result(S, mix):
    N = K["N"]
    done = sum(1 for x in S["hold"] if x >= K["HOLD"]) / N
    b1 = [c for c in S["c"] if c["first"]][0]["B"]; b2 = [c for c in S["c"] if not c["first"]][0]["B"]
    pt = K["PT"]
    color = pt[0] * col_score(b1) + pt[1] * col_score(b2)
    rise = pt[2] * clamp((S["h"] - K["H0"]) / (K["HMAX"] - K["H0"]), 0, 1)
    inside = pt[3] * done ** 3
    pen = K["PEN"] * sum(1 for b in (b1, b2) if b > K["BURN"])
    total = max(0, round(color + rise + inside - pen))
    rk = K["RANK"]
    return dict(total=total, pen=pen, rank="S" if total >= rk[0] else "A" if total >= rk[1] else "B" if total >= rk[2] else "C", color=color, rise=rise, inside=inside,
                h=S["h"], B1=b1, B2=b2, done=done, tmin=min(S["Tm"]), early=S["early"], esc=S["esc"], sig=S["sig"], crustT=S.get("crustT"),
                bubFlip=S.get("bubFlip"), name1=col_name(b1), name2=col_name(b2))


STD = simulate(K["TSTD"], K["SEC1"], K["SEC2"], K["MIXSTD"])
SIGRUN = simulate(K["TSTD"], 420, 0, K["MIXSTD"])        # 合図の時間を知るための計算（おもてだけ長く焼く）
SIG0, SIG1 = SIGRUN["sig"]
CRUST_STD = K["BOIL"] + K["CR"] * (K["TSTD"] - K["BOIL"])   # かわいた表面の温度（設定の式）
EX = [
    ("お手本（メーカー公式の時間）", 160, 180, 120, 30),
    ("時間が短い", 160, 120, 90, 30),
    ("強火で同じ時間", 200, 180, 120, 30),
    ("強火で短く", 200, 90, 60, 30),
    ("弱すぎる火", 130, 180, 120, 30),
    ("弱い火でじっくり", 130, 360, 300, 30),
    ("まぜすぎ（90回）", 160, 180, 120, 90),
    ("ひっくり返すのがおそい", 160, 420, 120, 30),
]
EXR = [(n, t, a, b, m, simulate(t, a, b, m)) for n, t, a, b, m in EX]


def ms(sec): return f"{int(sec // 60)}分{int(sec % 60):02d}秒" if sec % 60 else f"{int(sec // 60)}分"


def ex_table():
    rows = "".join(
        f"<tr><td>{n}</td><td>{t}℃</td><td>{ms(a)}／{ms(b)}</td><td>{m}回</td><td>{r['name1']}／{r['name2']}</td><td>{r['h']:.1f}cm</td>"
        f"<td>{r['done'] * 100:.0f}%</td><td><b>{r['total']}点（{r['rank']}）</b></td></tr>" for n, t, a, b, m, r in EXR)
    return ('<div class="tbl-scroll"><table><thead><tr><th>焼き方</th><th>フライパン</th><th>おもて／うら</th><th>まぜる</th><th>色（おもて／うら）</th><th>厚さ</th>'
            f'<th>中まで火が通った割合</th><th>点数</th></tr></thead><tbody>{rows}</tbody></table></div>')


def recipe_table():
    rows = [
        ("材料（3枚分）", f"ホットケーキミックス{K['MIXG']}g、卵{K['EGG']}個（Mサイズ）、牛乳{K['MILK']}ml", "先に卵と牛乳をまぜてから、ミックスを入れる"),
        ("まぜる", f"大きくさっくり、右に15回・左に15回（合わせて{K['MIXSTD']}回）", "少しダマ（粉のかたまり）がのこるくらいでよい。まぜすぎると、ふくらみが悪くなる"),
        ("フライパン", "中火であたためてから、ぬれぶきんの上で少し冷ます。そのあと弱火にする", f"ホットプレートなら約{K['TSTD']}℃"),
        ("生地を流す", f"1枚分（3分の1）を、約{K['POURH']}cm上から一気に流す", "高いところから流すと、まるく広がりやすい"),
        ("おもてを焼く", f"弱火で約{K['SEC1'] // 60}分", "小さな泡がプツプツ出たら、ひっくり返す合図。泡が出すぎると、ふくらみが悪くなる"),
        ("うらを焼く", f"弱火で約{K['SEC2'] // 60}分", "火が通ったら、できあがり"),
    ]
    return ('<div class="tbl-scroll"><table><thead><tr><th>手順</th><th>メーカー公式ページの数字</th><th>ポイント</th></tr></thead><tbody>'
            + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows) + "</tbody></table></div>")


def mix_table():
    rows = [("30回", "2.5cm", "ふわふわ", "焼く前の生地はドロッとしている。断面の泡（気泡）は大きいものが多い"),
            ("60回", "2.1cm", "少しふわふわ", "30回よりも、断面の泡が少し小さい"),
            ("90回", "1.3cm", "少しかたい", "焼く前の生地はサラサラ。泡が小さく、さわった感じもやわらかくない")]
    return ('<div class="tbl-scroll"><table><thead><tr><th>まぜた回数</th><th>焼けた厚さ</th><th>食べた感じ</th><th>気づいたこと</th></tr></thead><tbody>'
            + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>" for a, b, c, d in rows) + "</tbody></table></div>")


def const_table():
    rows = [
        ("材料の量・まぜる回数・焼く時間", f"ミックス{K['MIXG']}g・卵{K['EGG']}個・牛乳{K['MILK']}mlで{K['MAI']}枚分。{K['MIXSTD']}回まぜる。弱火で約3分→約2分", "製菓メーカーの公式レシピ"),
        ("ホットプレートの温度", f"約{K['TSTD']}℃", "製菓メーカーの公式FAQ"),
        ("まぜた回数と厚さ", "30回→2.5cm、60回→2.1cm、90回→1.3cm", "自由研究用の資料（学研キッズネット）の例"),
        ("メイラード反応が速く進む温度", f"およそ{K['TM']}〜{K['TM2']}℃", "Wikipedia 英語版「Maillard reaction」"),
        ("砂糖（ショ糖）のカラメル化", f"{K['TC']}℃", "Wikipedia 英語版「Caramelization」の表"),
        ("火が通っためやす", f"中心部分が{K['TDONE']}℃で1分間以上", "厚生労働省（家庭での食中毒予防）。もとは肉などの加熱のめやす。このゲームでは、これをかりて使う"),
        ("小麦粉のたんぱく質", "およそ6〜14%。その約80%がグルテニンとグリアジン", "一般財団法人 製粉振興会"),
        ("生地と部屋の温度", f"{K['ROOM']}℃", "設定（めやす）"),
        ("流したときの生地の厚さ", f"{K['H0']:.1f}cm", "設定（めやす）"),
        ("生地の中の熱の伝わりやすさ", f"{K['ALPHA']}cm²/秒。生地を{K['N']}の層に分けて計算", "設定（めやす）。お手本の焼き方で中まで火が通るように決めた"),
        ("ふくらむ温度", f"{K['G0']}℃から{K['G1']}℃のあいだで、だんだんふくらむ", "設定（めやす）"),
        ("かわいた表面の温度", f"100℃＋{K['CR']}×（フライパンの温度−100℃）。{K['TSTD']}℃なら約{CRUST_STD:.0f}℃", "設定（めやす）"),
        ("色のつく速さ", f"表面が{K['TM']}℃のとき1秒に{K['KB']}。{K['SC']}℃上がるごとに2倍。色の数字が{K['BOK'][0]}〜{K['BOK'][1]}で「きつね色」", "設定（めやす）"),
        ("泡の合図", f"生地のふくらみが、さいごまでふくらんだときの{K['U0'] * 100:.0f}%をこえると泡が出はじめ、{K['U1'] * 100:.0f}%で出すぎになる", "設定（めやす）"),
        ("配点", f"おもての色{K['PT'][0]}点・うらの色{K['PT'][1]}点・ふくらみ{K['PT'][2]}点・中の火の通り{K['PT'][3]}点。まっ黒こげの面は1面につき{K['PEN']}点引く。S＝{K['RANK'][0]}点以上、A＝{K['RANK'][1]}点以上、B＝{K['RANK'][2]}点以上", "設定（めやす）"),
    ]
    return ('<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>数字</th><th>出どころ</th></tr></thead><tbody>'
            + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows) + "</tbody></table></div>")


FAQ = [
    ("ホットケーキは、なぜふくらむのですか？",
     "ホットケーキミックスに入っているベーキングパウダー（ふくらし粉）から、二酸化炭素という気体が出るからです。"
     "ベーキングパウダーの主な成分は炭酸水素ナトリウム（重そう）で、水分にふれたときから二酸化炭素が出はじめ、熱を加えるとさらに出ます。"
     "この気体の泡が生地を中から持ち上げるので、ふっくらします。"),
    ("ホットケーキは、なぜ茶色くなるのですか？",
     "生地にふくまれるアミノ酸（たんぱく質のもと）と糖が、熱で反応して茶色い物質と、こうばしい香りのもとができるからです。これを「メイラード反応」といいます。"
     f"およそ{K['TM']}〜{K['TM2']}℃で速く進みます。もっと温度が高くなると、砂糖だけが変化して色がつく「カラメル化」も起こり、さらに熱するとこげます。"),
    ("まぜすぎると、なぜふくらまなくなるのですか？",
     "理由は2つあります。1つ目は、まぜているあいだに、ベーキングパウダーから出た二酸化炭素がぬけてしまうこと。"
     "2つ目は、小麦粉のたんぱく質が水とまざって「グルテン」というねばりと弾力のある網目ができ、生地がかたくなることです。"
     "自由研究用の資料の例では、30回まぜたときの厚さは2.5cm、90回では1.3cmでした。"),
    ("ひっくり返すタイミングは、どうやって分かりますか？",
     f"表面に小さな泡がプツプツ出てきたら、合図です。メーカーの公式ページでは「弱火で約{K['SEC1'] // 60}分」がめやすです。"
     "泡は、下からあたたまった生地の中でできた二酸化炭素が、上までのぼってきたものです。泡が出すぎるまで待つと、ガスがにげて、ふくらみが悪くなります。"),
    ("強火にすれば、早く焼けますか？",
     "外がわだけが早くこげて、中は生のままになりやすいです。生地には水分が多く、水は100℃でふっとうするので、生地の中は100℃より高くなりにくいからです。"
     "中まで火が通る時間は、火を強くしてもあまり短くなりません。いっぽう、かわいた表面は温度が上がるので、色だけがどんどん進みます。"),
    ("ぬれぶきんでフライパンを冷ますのは、なぜですか？",
     "あたためたフライパンは、場所によって温度がちがったり、熱くなりすぎたりしています。ぬれぶきんの上に置くと、温度が少し下がって、全体がそろいます。"
     "こうすると、焼き色がむらになりにくくなります。このゲームでは、フライパンの温度はどこも同じとしています。"),
    ("このゲームは、どこまで正確ですか？",
     f"材料の量・まぜる回数・焼く時間・ホットプレートの温度（約{K['TSTD']}℃）はメーカー公式の数字、メイラード反応の温度は事典の数字です。"
     "いっぽう、熱の伝わり方、色のつく速さ、泡の出方、点数のつけ方は、ゲーム用に決めた設定（めやす）です。"
     "本物のホットケーキは、フライパンの種類、火かげん、生地の量で変わります。じっさいに焼くときは、ミックスのふくろに書いてある作り方を見てください。"),
]
REL = [("joutai-henka", "🧊", "状態変化のシミュレーター"), ("kagaku-shitsuryou", "⚖️", "質量保存の法則・化学変化と質量のシミュレーター"),
       ("denryoku-netsuryou", "🔥", "電力・熱量・電力量のシミュレーター"), ("tamago-size", "🥚", "卵のサイズと重さ"),
       ("shokubutsu-mizuyari", "🪴", "いろいろな植物の水やりシミュレーター"), ("curling-game", "🥌", "カーリングゲーム シミュレーター")]

QUIZ = [
    ("問1　ホットケーキをふくらませる気体は何？",
     "<b>二酸化炭素</b>。ベーキングパウダーにふくまれる炭酸水素ナトリウムから出ます。炭酸水素ナトリウムを加熱すると、炭酸ナトリウム・水・二酸化炭素に分かれます（中学2年の理科で学ぶ「分解」）。"),
    ("問2　表面に小さな泡がプツプツ出てきた。どうする？",
     "<b>ひっくり返す</b>。泡は、ひっくり返す合図です。泡が出すぎるまで待つと、ガスがにげて、ふくらみが悪くなります。"),
    ("問3　生地を100回まぜた。30回まぜたときとくらべて、どうなる？",
     "<b>うすく、かたくなる</b>。まぜているあいだにガスがぬけ、グルテンのねばりも強くなるからです。自由研究用の資料の例では、30回で2.5cm、90回で1.3cmでした。"),
    (f"問4　メイラード反応が速く進むのは、およそ何℃？",
     f"<b>およそ{K['TM']}〜{K['TM2']}℃</b>。アミノ酸と糖が反応して、茶色い色と、こうばしい香りができます。"),
    ("問5　強火で焼くと、「外はこげているのに中は生」になりやすいのは、なぜ？",
     "<b>生地の中は、水分があるので100℃より高くなりにくいから</b>。中まで火が通る時間はあまり変わらないのに、かわいた表面だけが高い温度になって、色が先に進みます。"),
]

ARTICLE = f"""
<h2>このゲームのあそび方</h2>
<ol>
<li><b>まぜる</b>：ボウルの絵をタップすると、1回まぜます（「1回まぜる」「＋5回」のボタンでもできます）。メーカー公式のめやすは{K['MIXSTD']}回です。まぜおわったら「まぜおわった」をおします。</li>
<li><b>フライパンの温度を決める</b>：スライダーで{K['TMIN']}〜{K['TMAX']}℃からえらびます。はじめは{K['TSTD']}℃（ホットプレートのめやす）です。</li>
<li><b>生地を流す</b>：「生地を流す」をおすと、焼きはじめます。時間は早送り（はじめは6倍速）で進みます。</li>
<li><b>ひっくり返す</b>：表面の泡を見て、画面をタップ（または「ひっくり返す」ボタン）。</li>
<li><b>お皿にのせる</b>：うらも焼けたと思ったら「お皿にのせる」。焼き色・ふくらみ・中の火の通りで採点します。</li>
</ol>
<p>画面の下半分（横長の画面では右がわ）は、生地を切ったところを横から見た<b>断面図</b>です。下からあたたまるようす、泡がふえて厚くなるようす、表面に色がつくようすが見えます。「温度の色で見る」にチェックを入れると、青（冷たい）から赤（熱い）の色で温度が分かります。</p>

<h2>きほんの作り方（メーカー公式の数字）</h2>
<p>ホットケーキミックスを作っている会社の公式ページには、次のように書かれています。このゲームの「お手本」は、この数字を使っています。</p>
{recipe_table()}
<p>フライパンの「中火」「弱火」が何℃なのかは、公式ページには書かれていません。そこでこのゲームでは、同じ会社のFAQにある「ホットプレートなら約{K['TSTD']}℃」を、フライパンの表面の温度のめやすとして使っています。</p>

<h2>なぜふくらむ？（ベーキングパウダーと二酸化炭素）</h2>
<p>ホットケーキミックスには、<b>ベーキングパウダー（ふくらし粉）</b>が入っています。主な成分は、<b>炭酸水素ナトリウム（重そう）</b>です。炭酸水素ナトリウムを加熱すると、3つの物質に分かれます。</p>
<p style="text-align:center;font-weight:800;font-size:16px">炭酸水素ナトリウム → 炭酸ナトリウム ＋ 水 ＋ 二酸化炭素<br><span style="font-size:14px">2NaHCO₃ → Na₂CO₃ ＋ H₂O ＋ CO₂</span></p>
<p>このように、1種類の物質が2種類以上の物質に分かれる変化を「分解」、加熱で起こる分解を「熱分解」といいます（中学2年の理科）。出てきた<b>二酸化炭素</b>の泡が、生地を中から持ち上げます。焼けたホットケーキを切ると、小さな穴がたくさんあいているのは、この泡のあとです。</p>
<p>ベーキングパウダーには、炭酸水素ナトリウムのほかに「酸性のもと」もまぜてあり、牛乳などの水分にふれたときから、二酸化炭素が出はじめます。だから、生地を作ったら、あまり時間をおかずに焼きます。実験モードの「① ふくらむ」で、温度を上げると泡が大きくなるようすを見られます（泡がふえる温度は、このページの設定です）。</p>

<h2>なぜ茶色くなる？（メイラード反応とカラメル化）</h2>
<p>焼けたホットケーキの茶色と、こうばしい香りのもとは、<b>メイラード反応</b>です。生地の中の<b>アミノ酸</b>（卵や牛乳、小麦粉のたんぱく質のもと）と<b>糖</b>が、熱で反応して、茶色い物質と香りのもとができます。1912年に、フランスの化学者ルイ＝カミーユ・マヤール（メイラード）がはじめて報告しました。パンやクッキーの焼き色、トーストの色も、同じ反応です。</p>
<ul>
<li><b>メイラード反応</b>：アミノ酸と糖の反応。およそ{K['TM']}〜{K['TM2']}℃で速く進む。</li>
<li><b>カラメル化</b>：糖だけが熱で変化して色がつく、別の反応。砂糖（ショ糖）は{K['TC']}℃くらいから。プリンのカラメルソースが、この色です。</li>
<li><b>こげ</b>：さらに温度が高いと、物質がこわれて黒くなり、にがくなります。</li>
</ul>
<p>ここで大事なのは、<b>水は100℃でふっとうする</b>ことです。生地には水分が多いので、水がのこっているあいだは、100℃より高くなりにくいのです。フライパンにふれている表面は、水分がとんでかわくと、はじめて100℃より高くなり、色がつきはじめます。焼きはじめてすぐには色がつかないのは、このためです。</p>
<p>このゲームでは、かわいた表面の温度を「100℃＋{K['CR']}×（フライパンの温度−100℃）」としています（設定）。フライパンが{K['TSTD']}℃なら、表面は約{CRUST_STD:.0f}℃。メイラード反応が速く進む温度の中に、ちょうど入ります。</p>

<h2>まぜすぎると、なぜかたくなる？（グルテン）</h2>
<p>小麦粉には、たんぱく質がおよそ6〜14%ふくまれています。その約80%は、<b>グルテニン</b>と<b>グリアジン</b>という2種類のたんぱく質です。小麦粉に水を加えてこねると、この2つがからみ合って、<b>グルテン</b>という網目ができます。グルテニンは弾力が強くてのびにくく、グリアジンはねばりが強くてのびやすい性質があります。</p>
<p>パンやうどんは、よくこねてグルテンをしっかり作ります。でも、ホットケーキでまぜすぎると、グルテンの網目が強くなりすぎて、生地がふくらみにくく、かたくなります。まぜているあいだに、二酸化炭素もぬけてしまいます。自由研究用の資料には、まぜる回数を変えて焼いた、次のような例がのっています。</p>
{mix_table()}
<p>このゲームでは、この3つの数字を使い、あいだの回数は直線でつないでいます（つないだところは設定です）。{K['MIXLOW']}回より少ないときは「まざりきらない」として、ふくらみを少しへらしています（設定）。メーカー公式のめやすは、合わせて{K['MIXSTD']}回。<b>少しダマがのこるくらい</b>が、ちょうどよいのです。</p>

<h2>表面の泡が、ひっくり返す合図</h2>
<p>フライパンにのせた生地は、下からあたたまります。あたたまったところで二酸化炭素の泡がふえ、泡は軽いので上へのぼっていきます。やがて表面まで来て、プツプツとはじけます。これが「ひっくり返す合図」です。下がわが焼けて、生地の中ほどまで熱がとどいたしるしだからです。</p>
<p>このゲームの設定では、フライパン{K['TSTD']}℃・{K['MIXSTD']}回まぜた生地で、焼きはじめてから約{ms(round(SIG0))}で「合図」の泡になり、約{ms(round(SIG1))}をすぎると「泡が出すぎ」になります。メーカー公式の「約{K['SEC1'] // 60}分」は、このあいだに入ります。泡が出すぎるまで待つと、ガスがにげるので、ふくらみがへっていきます。</p>
<p>ぎゃくに、早すぎると、下がわがまだかたまっていないので、ひっくり返すときに形がくずれます（このゲームでは、ふくらみが{K['EARLY']}倍になる設定）。</p>

<h2>焼き方をくらべる（このゲームで計算した例）</h2>
<p>同じ計算で、いろいろな焼き方をくらべた表です。温度と時間を変えると、色・厚さ・中の火の通りが変わります。</p>
{ex_table()}
<p>「強火で同じ時間」は、中まで火が通っても、表面がまっ黒です。「強火で短く」は、色はつくのに、中は生。火を強くしても、生地の中は100℃より高くなりにくいので、中まで火が通る時間は、あまり短くならないのです。「弱すぎる火」は、表面の温度がメイラード反応が速く進む温度にとどかず、色がうすいままです。<b>ちょうどよい温度で、時間をかけて焼く</b>のが、きれいな焼き色のコツです。</p>

<h2>使った数字</h2>
{const_table()}

<h2>たしかめクイズ</h2>
<div class="hc-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このゲームで単純にしていること（めやす）</h2>
<ul>
<li>フライパンの表面の温度は、えらんだ温度のまま、どこも同じとしています。本物は、生地をのせると温度が下がり、場所によるむらもあります。</li>
<li>生地の中の熱は、下から上へだけ伝わるとしています（横には伝わらない）。熱の伝わりやすさ（{K['ALPHA']}cm²/秒）は、お手本の焼き方で中まで火が通るように決めた設定です。</li>
<li>生地の中の温度は、100℃をこえないとしています。表面の温度と、色のつく速さの式は、設定です。</li>
<li>ふくらむ量は、まぜた回数で決まる「いちばんふくらんだときの厚さ」に、あたたまった割合をかけています。ベーキングパウダーの反応そのものは計算していません。</li>
<li>「中まで火が通った」は、12に分けた層のそれぞれが、{K['TDONE']}℃以上を{K['HOLD']}秒以上つづけたかで決めています。お皿にのせてからの余熱{K['REST']}秒も入れています。{K['TDONE']}℃で1分間は、食べ物の加熱のめやす（もとは肉などのめやす）をかりたものです。</li>
<li>時間は早送りできます。じっさいに焼くと、1枚に5分くらいかかります。</li>
<li>ふた、油、生地の量、フライパンの種類のちがいは、入れていません。</li>
</ul>

<h2>じっさいに焼くときの注意</h2>
<ul>
<li>火やホットプレートを使うときは、おうちの人といっしょに。フライパンのふちや湯気で、やけどをしないように気をつけましょう。</li>
<li>生の生地は食べません。中までしっかり火を通しましょう。</li>
<li>作り方は、使うミックスのふくろに書いてあるとおりにします。会社によって、材料の量や時間が少しちがいます。</li>
</ul>

<h2>まとめ：ホットケーキは、台所でできる理科の実験</h2>
<p>ふくらむのは、ベーキングパウダーから出る二酸化炭素。茶色くなるのは、メイラード反応とカラメル化。まぜすぎるとかたくなるのは、グルテンとガスぬけ。泡がプツプツ出たら、中ほどまで熱がとどいた合図。そして、中は100℃より高くなりにくいから、強火ではなく、ちょうどよい温度でじっくり。上のゲームで、S（{K['RANK'][0]}点以上）をめざしてみましょう。</p>
"""

REFS = [
    "森永製菓株式会社「ホットケーキの作り方（レシピ）」 https://www.morinaga.co.jp/recipe/detail/880 "
    "（3枚分：ミックス150g・卵Mサイズ1個・牛乳100ml。右に15回・左に15回まぜる。中火で熱してぬれぶきんの上で少し冷ます。弱火で約3分、小さな泡がプツプツ出たらうら返す合図。うらは弱火で約2分。まぜすぎ・泡の出すぎは、ふくらみが悪くなる）※出典を示すために会社名を書いています",
    "森永製菓株式会社 お客様相談室「よくあるご質問：上手な焼き方」 https://www.morinaga.co.jp/faq/faq_detail.html?id=4418 "
    "（ホットプレートを使うときは約160℃。生地は約30cm上から流す）",
    "学研キッズネット「自由研究 ホットケーキ ワークシート（保護者向けガイドつき）」 https://kids.gakken.co.jp/jiyuu/wp-content/uploads/2025/06/0507_morinaga_hotcake_ws.pdf "
    "（記入例：まぜる回数30回→厚さ2.5cm、60回→2.1cm、90回→1.3cm。ベーキングパウダー〈炭酸水素ナトリウム〉を加熱すると二酸化炭素が出て生地を持ち上げる。水分にふれた時点から出るので、まぜすぎるとガスがぬける）",
    "群馬県教育委員会 オンラインサポート授業 理科「物質の分解」要点資料 https://www.pref.gunma.jp/uploaded/attachment/41447.pdf "
    "（炭酸水素ナトリウム→二酸化炭素＋水＋炭酸ナトリウム。分解・熱分解。ホットケーキの断面をくらべる学習課題）",
    "一般財団法人 製粉振興会「小麦粉の科学」 https://www.seifun.or.jp/pages/120/ "
    "（小麦粉のたんぱく質はおよそ6〜14%、その約80%がグルテニンとグリアジン。水を加えてこねると、からみ合ってグルテンができる。グルテニンは弾力が強くのびにくい、グリアジンは粘着力が強くのびやすい）",
    "Wikipedia（英語版）“Maillard reaction” https://en.wikipedia.org/wiki/Maillard_reaction "
    "（アミノ酸と還元糖の反応。およそ140〜165℃で速く進む。より高い温度ではカラメル化、さらに熱分解〈こげ〉が目立つ。1912年にルイ＝カミーユ・マヤールがはじめて報告）",
    "Wikipedia（英語版）“Caramelization” https://en.wikipedia.org/wiki/Caramelization "
    "（糖ごとのカラメル化の温度の表：果糖105℃、ブドウ糖150℃、ショ糖170℃、麦芽糖180℃）",
    "厚生労働省「家庭でできる食中毒予防の6つのポイント」 https://www.mhlw.go.jp/topics/syokuchu/dl/point0709.pdf "
    "（加熱は十分に。めやすは中心部分の温度が75℃で1分間以上）",
    "株式会社 明治「食育：つくり方で変わる!? ふわふわホットケーキを作ろう!」 https://www.meiji.co.jp/meiji-shokuiku/homework/experiment/hotcake/ "
    "（ふたをして弱火で約4分、表面がふつふつしてきたらうら返し、ふたをして弱火で2〜3分という別の作り方の例。時間は作り方によって変わる）",
    f"生地と部屋の温度（{K['ROOM']}℃）、流したときの厚さ（{K['H0']:.1f}cm）、熱の伝わりやすさ（{K['ALPHA']}cm²/秒）、ふくらむ温度（{K['G0']}〜{K['G1']}℃）、"
    f"かわいた表面の温度の式、色のつく速さ、泡の出方、早すぎ・おそすぎのへり方、まぜる回数のあいだのつなぎ方、配点は、このページでゲーム用に決めた設定（めやす）です。出典の数字ではありません。",
]

STAGE = r"""
<style>
.panel h2.hc-h{margin:24px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.hc-h:first-child{margin-top:0}
.hc-steps{display:flex;flex-wrap:wrap;gap:6px;list-style:none;margin:0 0 10px;padding:0}
.hc-steps li{font-size:12px;font-weight:800;color:var(--ink-2);background:#f8fafc;border:1.5px solid var(--line);border-radius:999px;padding:5px 11px;line-height:1.4}
.hc-steps li.on{background:#fef3c7;border-color:#d97706;color:#78350f}
.hc-steps li.done{background:#ecfccb;border-color:#84cc16;color:#365314}
#hcWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #92400e;background:#fdf3e3}
#hcMain{display:block;width:100%;aspect-ratio:4/3;touch-action:manipulation;cursor:pointer;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
.hc-hud{position:absolute;left:8px;top:8px;font-size:12.5px;font-weight:800;color:#fff7ed;background:rgba(67,32,8,.8);border-radius:10px;padding:6px 10px;line-height:1.55;pointer-events:none;overflow-wrap:anywhere;width:fit-content;max-width:calc(100% - 128px)}
.hc-ov{position:absolute;right:8px;top:8px;display:flex;gap:6px}
.hc-ov button{border:0;border-radius:999px;background:rgba(67,32,8,.82);color:#fff;font:inherit;font-weight:800;font-size:12.5px;padding:8px 12px;cursor:pointer;min-height:38px}
.hc-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.hc-stat{font-size:13.5px;font-weight:800;color:#78350f;background:#fef3c7;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.7;min-height:2.6em;overflow-wrap:anywhere}
.hc-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.hc-ctrl .btn{width:auto;padding:11px 16px;min-height:46px}
.hc-ctrl .btn:disabled{opacity:.45;cursor:default}
.hc-sl{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px 18px;margin-top:10px}
.hc-sl div{min-width:0}
.hc-sl label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:13px}
.hc-sl label b{font-size:13.5px;color:#b45309;font-variant-numeric:tabular-nums;text-align:right;overflow-wrap:anywhere}
.hc-sl input[type=range]{width:100%;height:32px;accent-color:#d97706}
.hc-sl small{display:block;font-size:12px;color:var(--ink-2);line-height:1.5;min-height:1.5em}
.hc-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.hc-chips button,.hc-chips label{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px;display:inline-flex;align-items:center;gap:6px}
.hc-chips button.on{background:#fef3c7;border-color:#d97706;color:#78350f}
.hc-chips button:disabled{opacity:.45;cursor:default}
.hc-chips label input{accent-color:#d97706;width:16px;height:16px;margin:0}
.hc-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;align-self:center}
.hc-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:4px}
.hc-sum div{background:#fef3c7;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.hc-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.hc-sum b{display:block;font-size:19px;color:#78350f;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.hc-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.hc-sum i{display:block;height:6px;border-radius:3px;background:#fde68a;margin:4px 6px 0;overflow:hidden}
.hc-sum i u{display:block;height:100%;background:#d97706;width:0;transition:width .4s}
.hc-note{font-size:13.5px;color:var(--ink);background:#fef3c7;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7;overflow-wrap:anywhere}
#hcLab{display:block;width:100%;aspect-ratio:16/8;border-radius:14px;background:#fffaf0;border:1px solid var(--line);touch-action:pan-y}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:560px}
.hc-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.hc-quiz summary{cursor:pointer;font-weight:700}
.hc-quiz p{margin:8px 0 2px}
@media (prefers-reduced-motion:reduce){.hc-sum i u{transition:none}}
@media (max-width:760px){.hc-sum{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#hcWrap{margin:0 2px}#hcMain{aspect-ratio:3/4}#hcLab{aspect-ratio:1/1}.hc-sl{grid-template-columns:1fr}.hc-ctrl .btn{padding:11px 13px}.hc-sum b{font-size:17px}.hc-hud{font-size:11.5px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="hc-h">① ホットケーキを焼く</h2>
    <ol class="hc-steps" id="hcSteps" aria-label="手順">
      <li>1 まぜる</li><li>2 温度を決める</li><li>3 生地を流す</li><li>4 ひっくり返す</li><li>5 お皿へ</li>
    </ol>
    <div id="hcWrap">
      <canvas id="hcMain" aria-label="ホットケーキを作る絵。ボウル、フライパンを上から見た絵、生地を切った断面図が出ます"></canvas>
      <div class="hc-hud" id="hcHud"></div>
      <div class="hc-ov"><button type="button" id="hcSnd" aria-pressed="false">🔇 音：オフ</button></div>
    </div>
    <p class="hc-stat" id="hcStat" aria-live="polite"></p>
    <div class="hc-ctrl">
      <button class="btn btn-primary" id="hcAct" type="button">✅ まぜおわった</button>
      <button class="btn btn-ghost" id="hcStir" type="button">🥄 1回まぜる</button>
      <button class="btn btn-ghost" id="hcStir5" type="button">＋5回</button>
      <button class="btn btn-ghost" id="hcReset" type="button">↩ さいしょから</button>
    </div>
    <div class="hc-sl">
      <div><label for="cT"><span>🔥 フライパンの温度</span><b id="vT"></b></label><input type="range" id="cT" min="120" max="240" step="1" value="160"><small id="vTs"></small></div>
      <div><label for="cM"><span>🥣 まぜた回数</span><b id="vM"></b></label><input type="range" id="cM" min="0" max="120" step="1" value="0"><small id="vMs"></small></div>
    </div>
    <div class="hc-chips" id="hcSp"><span class="hc-lab">時間の進み方</span><button type="button" data-s="1">じっさいの速さ</button><button type="button" data-s="6">6倍速</button><button type="button" data-s="12">12倍速</button></div>
    <div class="hc-chips">
      <span class="hc-lab">表示</span>
      <label><input type="checkbox" id="oHeat">温度の色で見る</label>
      <label><input type="checkbox" id="oHint" checked>合図のヒントを出す</label>
    </div>
    <div class="hc-chips"><span class="hc-lab">お手本</span><button type="button" id="hcDemo">▶ メーカー公式の時間で焼くところを見る</button></div>
    <p class="hc-hint">👆 まぜるとき：ボウルをタップ（1タップ＝1回）。焼いているとき：画面をタップすると、ひっくり返します。時間は早送りで進みます（じっさいは1枚に5分くらい）。</p>

    <h2 class="hc-h">② 採点（100点満点）</h2>
    <div class="hc-sum">
      <div><span>合計</span><b id="rTot">—</b><small id="rTotS">まだ焼いていません</small></div>
      <div><span>焼き色（35点）</span><b id="rCol">—</b><i><u id="bCol"></u></i><small id="rColS">おもて／うら</small></div>
      <div><span>ふくらみ（30点）</span><b id="rRise">—</b><i><u id="bRise"></u></i><small id="rRiseS">厚さ</small></div>
      <div><span>中の火の通り（35点）</span><b id="rIn">—</b><i><u id="bIn"></u></i><small id="rInS">75℃で1分</small></div>
    </div>
    <p class="hc-note" id="hcNote">まだ焼いていません。まずはボウルをタップして、生地をまぜましょう。</p>

    <h2 class="hc-h">③ 実験モード：生地の中をのぞく</h2>
    <div class="hc-chips" id="lTab"><button type="button" data-k="0">① ふくらむ</button><button type="button" data-k="1">② 茶色くなる</button><button type="button" data-k="2">③ まぜすぎ</button><button type="button" data-k="3">④ 泡が合図</button></div>
    <canvas id="hcLab" aria-label="実験の絵。ふくらむしくみ、茶色くなるしくみ、まぜすぎ、泡の合図を断面図で見ます"></canvas>
    <div class="hc-sl" style="grid-template-columns:1fr">
      <div><label for="lV"><span id="lVn"></span><b id="lVT"></b></label><input type="range" id="lV" min="0" max="100" step="1" value="50"></div>
    </div>
    <div class="hc-ctrl"><button class="btn btn-primary" id="lGo" type="button">▶ 動かす</button></div>
    <p class="hc-note" id="lNote"></p>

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
  const C = __CONST__;
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  let RM = !!(MQ && MQ.matches); if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { RM = e.matches; });
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  const TAU = Math.PI * 2;
  function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const fm = (v, d) => (Math.round(v * Math.pow(10, d == null ? 1 : d)) / Math.pow(10, d == null ? 1 : d)).toFixed(d == null ? 1 : d);
  const mss = s => Math.floor(s / 60) + ':' + String(Math.floor(s % 60)).padStart(2, '0');

  // ---------- 計算（scripts/gen_hotcake_yaku.py の simulate() と同じ） ----------
  function pot(mix) {
    const p = C.MIXH;
    if (mix <= p[0][0]) return p[0][1];
    for (let i = 1; i < p.length; i++) if (mix <= p[i][0]) { const a = p[i - 1], b = p[i]; return a[1] + (b[1] - a[1]) * (mix - a[0]) / (b[0] - a[0]); }
    const l = p[p.length - 1]; return Math.max(C.HFLOOR, l[1] - (mix - l[0]) * C.OVER);
  }
  function newSim(mix) {
    const N = C.N, r = rng(20261217 + mix), sf = lerp(1.25, 0.5, clamp((mix - 30) / 60, 0, 1)), bubs = [];
    for (let i = 0; i < 54; i++) bubs.push({ u: 0.04 + r() * 0.92, v: 0.06 + r() * 0.88, th: r() * 0.85, r: (0.05 + r() * 0.1) * sf });
    return { mix, P: pot(mix), mixF: mix < C.MIXLOW ? C.LOWA + C.LOWB * mix : 1, T: new Array(N).fill(C.ROOM), Tm: new Array(N).fill(C.ROOM), hold: new Array(N).fill(0),
      h: C.H0, esc: 0, bub: 0, rise: 0, t: 0, t1: 0, t2: 0, phase: 1, early: false, bubFlip: 0, bubs,
      c: [{ T: C.ROOM, d: 0, B: 0, first: true }, { T: C.ROOM, d: 0, B: 0, first: false }] };
  }
  function step(S, Tp) {
    const N = C.N, dt = C.DT, T = S.T, dx = S.h / N, k = C.ALPHA * dt / (dx * dx);
    const Tb = Tp == null ? (T[0] + C.BA * C.ROOM) / (1 + C.BA) : Math.min(C.BOIL, (T[0] + C.BI * Tp) / (1 + C.BI));
    const Ta = (T[N - 1] + C.BA * C.ROOM) / (1 + C.BA);
    const n = new Array(N); let g = 0;
    for (let i = 0; i < N; i++) {
      const lo = i === 0 ? 2 * (Tb - T[0]) : T[i - 1] - T[i], hi = i === N - 1 ? 2 * (Ta - T[i]) : T[i + 1] - T[i];
      n[i] = Math.min(C.BOIL, T[i] + k * (lo + hi));
    }
    for (let i = 0; i < N; i++) {
      if (n[i] > S.Tm[i]) S.Tm[i] = n[i];
      if (n[i] >= C.TDONE) S.hold[i] += dt;
      g += clamp((S.Tm[i] - C.G0) / (C.G1 - C.G0), 0, 1);
    }
    S.T = n; S.rise = g / N;
    if (S.phase === 1) {
      S.bub = clamp((S.rise - C.U0) / (C.U1 - C.U0), 0, 1);
      if (S.bub >= 1) S.esc = Math.min(1, S.esc + dt / C.ESC);
      S.c[1].d = Math.min(C.PREMAX, S.c[1].d + dt * C.PRE * clamp((n[N - 1] - 30) / 40, 0, 1));
    }
    S.h = C.H0 + (S.P - C.H0) * S.mixF * (S.early ? C.EARLY : 1) * S.rise * (1 - C.LOSS * S.esc);
    for (let j = 0; j < 2; j++) {
      const cc = S.c[j]; let tg;
      if (j === 0 && Tp != null) {
        if (cc.d < 1) { tg = Math.min(Tp, C.BOIL); cc.d += dt * Math.max(0, Tp - C.BOIL) / C.DRY * (0.2 + 0.8 * clamp((n[0] - 20) / 60, 0, 1)); }
        else tg = C.BOIL + C.CR * (Tp - C.BOIL);
      } else tg = j === 1 ? Ta : Tb;
      cc.T += (tg - cc.T) * Math.min(1, dt / C.TAU);
      if (cc.T > C.BOIL) cc.B += dt * C.KB * Math.pow(2, (cc.T - C.TM) / C.SC);
      if (cc.T > C.TC) cc.B += dt * C.KC * (cc.T - C.TC);
    }
    S.t += dt; if (S.phase === 1) S.t1 += dt; else if (S.phase === 2) S.t2 += dt;
  }
  function flip(S) {
    S.early = S.c[0].d < 1; S.bubFlip = S.bub;
    S.T.reverse(); S.Tm.reverse(); S.hold.reverse(); S.c.reverse(); S.phase = 2;
    for (const b of S.bubs) b.v = 1 - b.v;
  }
  function finish(S) { S.phase = 3; for (let i = 0, n = Math.round(C.REST / C.DT); i < n; i++) step(S, null); }
  const colScore = B => B < C.BOK[0] ? Math.pow(B / C.BOK[0], 1.2) : B <= C.BOK[1] ? 1 : Math.max(0, 1 - (B - C.BOK[1]) / 1.2);
  const colName = B => B < 0.25 ? '白っぽい' : B < C.BOK[0] ? 'うすい色' : B <= C.BOK[1] ? 'きつね色' : B <= C.BURN ? 'こげ茶色' : 'まっ黒こげ';
  function result(S) {
    const N = C.N; let ok = 0; for (const x of S.hold) if (x >= C.HOLD) ok++;
    const done = ok / N, B1 = S.c.find(c => c.first).B, B2 = S.c.find(c => !c.first).B;
    const color = C.PT[0] * colScore(B1) + C.PT[1] * colScore(B2), rise = C.PT[2] * clamp((S.h - C.H0) / (C.HMAX - C.H0), 0, 1), inside = C.PT[3] * Math.pow(done, 3);
    const pen = C.PEN * ((B1 > C.BURN ? 1 : 0) + (B2 > C.BURN ? 1 : 0)), total = Math.max(0, Math.round(color + rise + inside - pen));
    return { total, pen, rank: total >= C.RANK[0] ? 'S' : total >= C.RANK[1] ? 'A' : total >= C.RANK[2] ? 'B' : 'C', color, rise, inside, h: S.h, B1, B2, done, tmin: Math.min.apply(null, S.Tm),
      early: S.early, esc: S.esc, bubFlip: S.bubFlip, name1: colName(B1), name2: colName(B2), mix: S.mix, sec1: S.t1, sec2: S.t2 };
  }
  function bakeCalc(o) {
    const mix = o.mix == null ? C.MIXSTD : o.mix, temp = o.temp == null ? C.TSTD : o.temp, S = newSim(mix);
    for (let i = 0, n = Math.round((o.sec1 == null ? C.SEC1 : o.sec1) / C.DT); i < n; i++) step(S, temp);
    flip(S);
    for (let i = 0, n = Math.round((o.sec2 == null ? C.SEC2 : o.sec2) / C.DT); i < n; i++) step(S, temp);
    finish(S); const r = result(S); r.temp = temp; return r;
  }

  // ---------- 状態 ----------
  const st = { phase: 'mix', mix: 0, temp: C.TSTD, speed: 6, S: null, res: null, snd: false, heat: false, hint: true, demo: false, an: null, now: 0,
    swirl: 0, swirlT: 0, acc: 0, steam: [], panT: C.ROOM, tempUsed: C.TSTD, lumps: [], tb: [], spots: [], fx: [] };
  (() => { const r = rng(77);
    for (let i = 0; i < 48; i++) st.lumps.push({ a: r() * TAU, rr: Math.sqrt(r()) * 0.8, r: 0.035 + r() * 0.05, th: i < 6 ? 46 + r() * 30 : 5 + r() * 27 });
    for (let i = 0; i < 70; i++) st.tb.push({ a: r() * TAU, rr: Math.sqrt(r()) * 0.9, th: r() * 0.95, sz: 0.03 + r() * 0.035 });
    for (let i = 0; i < 30; i++) st.spots.push({ a: r() * TAU, rr: Math.sqrt(r()) * 0.86, sz: 0.06 + r() * 0.13, k: r() });
  })();

  // ---------- 色 ----------
  const BST = [[0, [247, 228, 176]], [0.45, [237, 200, 126]], [1.0, [203, 140, 62]], [1.6, [140, 84, 36]], [2.3, [74, 44, 20]], [3.2, [26, 18, 12]]];
  function bRGB(B) { B = clamp(B, 0, 3.2); for (let i = 1; i < BST.length; i++) if (B <= BST[i][0]) { const a = BST[i - 1], b = BST[i], t = (B - a[0]) / (b[0] - a[0]); return [0, 1, 2].map(j => Math.round(lerp(a[1][j], b[1][j], t))); } return BST[BST.length - 1][1]; }
  const bcol = (B, al) => { const c = bRGB(B); return 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',' + (al == null ? 1 : al) + ')'; };
  function tcol(T) { const t = clamp((T - C.ROOM) / (C.BOIL - C.ROOM), 0, 1), s = [[59, 130, 246], [45, 212, 191], [253, 224, 71], [249, 115, 22], [220, 38, 38]], x = t * 4, i = Math.min(3, Math.floor(x)), f = x - i; return 'rgb(' + [0, 1, 2].map(j => Math.round(lerp(s[i][j], s[i + 1][j], f))).join(',') + ')'; }
  function crumb(Tm) { const k = clamp((Tm - 55) / 25, 0, 1); return 'rgb(' + Math.round(lerp(243, 253, k)) + ',' + Math.round(lerp(220, 240, k)) + ',' + Math.round(lerp(160, 190, k)) + ')'; }

  // ---------- 音（はじめはオフ） ----------
  let AC = null, sz = null, szL = -1;
  function ac() { if (!st.snd) return null; try { AC = AC || new (window.AudioContext || window.webkitAudioContext)(); if (AC.state === 'suspended') AC.resume(); return AC; } catch (_) { return null; } }
  function beep(f, d, v, type) { const a = ac(); if (!a) return; try { const o = a.createOscillator(), g = a.createGain(); o.type = type || 'sine'; o.frequency.value = f; g.gain.setValueAtTime(v || 0.06, a.currentTime); g.gain.exponentialRampToValueAtTime(0.0001, a.currentTime + d); o.connect(g); g.connect(a.destination); o.start(); o.stop(a.currentTime + d); } catch (_) {} }
  function sizzle(lv) {
    lv = Math.round(lv * 50) / 50; if (lv === szL) return; szL = lv;
    if (!st.snd || !lv) { if (sz && AC) { try { sz.gain.setTargetAtTime(0, AC.currentTime, 0.1); } catch (_) {} } return; }
    const a = ac(); if (!a) return;
    try {
      if (!sz) { const b = a.createBuffer(1, a.sampleRate, a.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
        const s = a.createBufferSource(); s.buffer = b; s.loop = true; const f = a.createBiquadFilter(); f.type = 'highpass'; f.frequency.value = 3400; const g = a.createGain(); g.gain.value = 0; s.connect(f); f.connect(g); g.connect(a.destination); s.start(); sz = g; }
      sz.gain.setTargetAtTime(lv, a.currentTime, 0.2);
    } catch (_) {}
  }

  // ---------- 進行 ----------
  function stir(n) {
    if (st.phase !== 'mix') return;
    st.mix = clamp(st.mix + n, 0, C.MIXMAX); st.swirlT += n * (RM ? 0 : TAU * 0.55); if (RM) st.swirl = st.swirlT = st.mix * 1.3;
    beep(300 + (st.mix % 5) * 30, 0.05, 0.03, 'triangle'); ui();
  }
  function act() {
    if (st.an) return;
    if (st.phase === 'mix') { if (st.mix < 1) { flash('まず、ボウルをタップして生地をまぜましょう。'); return; } st.phase = 'heat'; beep(520, 0.1); }
    else if (st.phase === 'heat') { st.S = newSim(st.mix); st.tempUsed = st.temp; st.acc = 0; st.phase = 'side1'; st.an = { type: 'pour', t: 0, dur: RM ? 0.01 : 1.1 }; beep(240, 0.25, 0.05, 'sawtooth'); }
    else if (st.phase === 'side1') doFlip();
    else if (st.phase === 'side2') doPlate();
    else if (st.phase === 'result') { st.phase = 'heat'; st.S = null; st.demo = false; }
    ui();
  }
  function doFlip() { if (st.phase !== 'side1' || st.an) return; st.oldBub = st.S.bub; flip(st.S); st.phase = 'side2'; st.an = { type: 'flip', t: 0, dur: RM ? 0.01 : 0.75 }; beep(660, 0.12, 0.06); ui(); }
  function doPlate() {
    if (st.phase !== 'side2' || st.an) return;
    finish(st.S); st.res = result(st.S); st.res.temp = st.tempUsed; st.phase = 'result'; st.an = { type: 'plate', t: 0, dur: RM ? 0.01 : 0.9 }; st.steam.length = 0;
    if (st.res.total >= 75) { beep(784, 0.14, 0.06); setTimeout(() => beep(1047, 0.25, 0.06), 140); } else beep(330, 0.3, 0.05);
    if (!RM && st.res.total >= 75) { const r = rng(st.res.total * 31 + 5); for (let i = 0; i < 26; i++) st.fx.push({ x: r(), y: 0.2 + r() * 0.3, vx: (r() - 0.5) * 0.5, vy: -0.25 - r() * 0.45, life: 1.2 + r() * 0.8, t: 0, c: ['#f59e0b', '#fde047', '#fb7185', '#34d399'][i % 4] }); }
    showResult(); ui();
  }
  function reset() { st.phase = 'mix'; st.mix = 0; st.S = null; st.an = null; st.demo = false; st.swirl = st.swirlT = 0; st.steam.length = 0; st.fx.length = 0; ui(); }
  function demo() { reset(); st.demo = true; st.mix = C.MIXSTD; st.swirl = st.swirlT = 39; st.temp = C.TSTD; $('cT').value = C.TSTD; st.speed = 12; st.phase = 'heat'; st.demoW = 0.9; ui(); }
  let flashT = 0, flashS = '';
  function flash(s) { flashS = s; flashT = 2.2; }

  function tick(dt) {
    st.now += dt; if (flashT > 0) flashT -= dt;
    st.swirl += (st.swirlT - st.swirl) * Math.min(1, dt * 7);
    const hot = st.phase !== 'mix'; st.panT += ((hot ? st.temp : C.ROOM) - st.panT) * Math.min(1, dt * 5);
    if (st.an) { st.an.t += dt; if (st.an.t >= st.an.dur) st.an = null; }
    if (st.demo && st.phase === 'heat') { st.demoW -= dt; if (st.demoW <= 0) act(); }
    const baking = (st.phase === 'side1' || st.phase === 'side2') && !st.an && st.S;
    if (baking) {
      const S = st.S; st.acc += dt * st.speed; let n = 0;
      while (st.acc >= C.DT && n < 400) { step(S, st.temp); st.acc -= C.DT; n++;
        if (st.demo && st.phase === 'side1' && S.t1 >= C.SEC1) { doFlip(); break; }
        if (st.demo && st.phase === 'side2' && S.t2 >= C.SEC2) { doPlate(); break; }
        if (st.phase === 'side1' && S.t1 >= C.SECMAX) { doFlip(); break; }
        if (st.phase === 'side2' && S.t2 >= C.SECMAX) { doPlate(); break; } }
      st.tempUsed = st.temp;
    }
    sizzle(baking ? 0.02 + 0.04 * clamp((st.temp - 120) / 120, 0, 1) : 0);
    // 湯気
    if (!RM) {
      const S = st.S, lv = st.phase === 'result' ? 0.5 : baking ? clamp((S.c[0].T - 60) / 90, 0, 1.2) : 0;
      if (lv > 0 && Math.random() < dt * 14 * lv) st.steam.push({ x: (Math.random() - 0.5) * 1.1, y: 0, vx: (Math.random() - 0.5) * 0.12, t: 0, life: 1.3 + Math.random() * 1.1, r: 0.07 + Math.random() * 0.08, ph: Math.random() * 6 });
      for (let i = st.steam.length - 1; i >= 0; i--) { const p = st.steam[i]; p.t += dt; p.y -= dt * 0.42; p.x += (p.vx + Math.sin(st.now * 2 + p.ph) * 0.06) * dt; if (p.t > p.life) st.steam.splice(i, 1); }
      for (let i = st.fx.length - 1; i >= 0; i--) { const p = st.fx[i]; p.t += dt; p.x += p.vx * dt; p.y += p.vy * dt; p.vy += dt * 0.9; if (p.t > p.life) st.fx.splice(i, 1); }
    } else { st.steam.length = 0; st.fx.length = 0; }
    hud();
  }

  // ---------- 絵 ----------
  function fit(c) { const w = c.clientWidth || 600, h = c.clientHeight || 450, d = Math.min(2, window.devicePixelRatio || 1); if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); } const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); return { g, w, h }; }
  function rr(g, x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); g.beginPath(); g.moveTo(x + r, y); g.lineTo(x + w - r, y); g.quadraticCurveTo(x + w, y, x + w, y + r); g.lineTo(x + w, y + h - r); g.quadraticCurveTo(x + w, y + h, x + w - r, y + h); g.lineTo(x + r, y + h); g.quadraticCurveTo(x, y + h, x, y + h - r); g.lineTo(x, y + r); g.quadraticCurveTo(x, y, x + r, y); g.closePath(); }
  function text(g, s, x, y, size, col, al, wt) { g.font = (wt || 800) + ' ' + size + 'px ' + FONT; g.fillStyle = col || '#0f172a'; g.textAlign = al || 'left'; g.fillText(s, x, y); }
  function tag(g, s, x, y, size, bg, fg, al) { g.font = '800 ' + size + 'px ' + FONT; const w = g.measureText(s).width + 14, h = size + 9, x0 = al === 'center' ? x - w / 2 : al === 'right' ? x - w : x; g.fillStyle = bg; rr(g, x0, y - h + 4, w, h, h / 2); g.fill(); g.fillStyle = fg; g.textAlign = 'left'; g.fillText(s, x0 + 7, y - 1); return w; }
  function bg(g, w, h) {
    const sp = h * 0.42; g.fillStyle = '#fdf3e3'; g.fillRect(0, 0, w, sp);
    g.strokeStyle = 'rgba(180,140,90,.16)'; g.lineWidth = 1; const ts = Math.max(34, w / 9);
    for (let x = ts * 0.5; x < w; x += ts) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, sp); g.stroke(); }
    for (let y = ts * 0.4; y < sp; y += ts) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
    const gr = g.createLinearGradient(0, sp, 0, h); gr.addColorStop(0, '#e9cda4'); gr.addColorStop(1, '#d2ab7c'); g.fillStyle = gr; g.fillRect(0, sp, w, h - sp);
    g.strokeStyle = 'rgba(120,80,40,.13)'; for (let i = 1; i < 6; i++) { const y = sp + (h - sp) * i / 6; g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(w * 0.3, y + 5, w * 0.6, y - 5, w, y + 2); g.stroke(); }
    g.fillStyle = 'rgba(120,80,40,.25)'; g.fillRect(0, sp - 2, w, 3);
  }
  function drawBowl(g, w, h) {
    const cx = w / 2, cy = h * 0.47, R = Math.min(w * 0.4, h * 0.33), m = st.mix, sw = st.swirl;
    g.fillStyle = 'rgba(80,50,20,.22)'; g.beginPath(); g.ellipse(cx + R * 0.06, cy + R * 0.12, R * 1.04, R * 1.0, 0, 0, TAU); g.fill();
    let gr = g.createRadialGradient(cx - R * 0.3, cy - R * 0.3, R * 0.2, cx, cy, R); gr.addColorStop(0, '#eaf4fb'); gr.addColorStop(1, '#88aecb'); g.fillStyle = gr; g.beginPath(); g.arc(cx, cy, R, 0, TAU); g.fill();
    g.strokeStyle = '#5f87a6'; g.lineWidth = 2; g.stroke();
    const r = R * 0.87; g.save(); g.beginPath(); g.arc(cx, cy, r, 0, TAU); g.clip();
    const k = clamp(m / 30, 0, 1); gr = g.createRadialGradient(cx - r * 0.25, cy - r * 0.3, r * 0.1, cx, cy, r);
    gr.addColorStop(0, 'rgb(' + Math.round(lerp(255, 250, k)) + ',' + Math.round(lerp(250, 236, k)) + ',' + Math.round(lerp(225, 184, k)) + ')'); gr.addColorStop(1, 'rgb(' + Math.round(lerp(250, 240, k)) + ',' + Math.round(lerp(236, 214, k)) + ',' + Math.round(lerp(190, 150, k)) + ')');
    g.fillStyle = gr; g.fillRect(cx - r, cy - r, r * 2, r * 2);
    if (m < 14) { const a = 1 - m / 14; g.globalAlpha = a; g.fillStyle = '#fffdf5'; g.beginPath(); g.ellipse(cx + r * 0.2 * Math.cos(sw), cy - r * 0.15 + r * 0.2 * Math.sin(sw), r * 0.62, r * 0.5, sw * 0.3, 0, TAU); g.fill();
      g.fillStyle = '#f59e0b'; g.beginPath(); g.arc(cx - r * 0.35 * Math.cos(sw * 0.8), cy + r * 0.3 * Math.sin(sw * 0.8 + 1), r * 0.2, 0, TAU); g.fill(); g.fillStyle = 'rgba(255,255,255,.6)'; g.beginPath(); g.arc(cx - r * 0.35 * Math.cos(sw * 0.8) - r * 0.06, cy + r * 0.3 * Math.sin(sw * 0.8 + 1) - r * 0.06, r * 0.05, 0, TAU); g.fill(); g.globalAlpha = 1; }
    g.lineCap = 'round';
    for (let i = 0; i < 4; i++) { g.strokeStyle = 'rgba(255,255,255,' + (0.34 - i * 0.05) + ')'; g.lineWidth = r * (0.07 - i * 0.01); g.beginPath(); for (let j = 0; j <= 40; j++) { const t = j / 40, a = sw * (1 - i * 0.12) + i * 1.7 + t * 3.6, q = r * (0.12 + t * 0.78); const x = cx + q * Math.cos(a), y = cy + q * Math.sin(a); j ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); }
    if (m > 45) { const n = Math.min(9, Math.floor((m - 45) / 7) + 1); for (let i = 0; i < n; i++) { g.strokeStyle = 'rgba(190,140,50,.4)'; g.lineWidth = 1.6; g.beginPath(); const a0 = sw * 0.5 + i * 0.7; g.arc(cx, cy, r * (0.25 + i * 0.075), a0, a0 + 2.3 + (i % 3) * 0.5); g.stroke(); } g.fillStyle = 'rgba(255,255,255,' + Math.min(0.3, (m - 45) / 200) + ')'; g.beginPath(); g.ellipse(cx - r * 0.3, cy - r * 0.4, r * 0.4, r * 0.16, -0.5, 0, TAU); g.fill(); }
    for (const l of st.lumps) { if (l.th <= m) continue; const s = l.r * r * (1 - 0.55 * m / l.th), a = l.a + sw * 0.6, x = cx + l.rr * r * Math.cos(a), y = cy + l.rr * r * Math.sin(a); g.fillStyle = 'rgba(255,253,244,.95)'; g.beginPath(); g.arc(x, y, s, 0, TAU); g.fill(); g.strokeStyle = 'rgba(200,170,110,.5)'; g.lineWidth = 1; g.stroke(); }
    g.restore();
    g.strokeStyle = 'rgba(255,255,255,.75)'; g.lineWidth = 3; g.beginPath(); g.arc(cx, cy, R * 0.94, 3.5, 4.6); g.stroke();
    // あわ立て器
    const wa = sw + 0.6, wx = cx + r * 0.42 * Math.cos(wa), wy = cy + r * 0.42 * Math.sin(wa), hx = cx + R * 1.05, hy = cy - R * 1.12;
    g.strokeStyle = '#94a3b8'; g.lineWidth = 2; for (let i = -1; i <= 1; i++) { g.beginPath(); g.moveTo(lerp(wx, hx, 0.42), lerp(wy, hy, 0.42)); g.quadraticCurveTo(wx + i * r * 0.2 - (hy - wy) * 0.06 * i, wy + i * r * 0.05, wx, wy + r * 0.03); g.stroke(); g.beginPath(); g.moveTo(lerp(wx, hx, 0.42), lerp(wy, hy, 0.42)); g.quadraticCurveTo(wx + i * r * 0.26, wy - r * 0.1, wx + i * r * 0.07, wy + r * 0.05); g.stroke(); }
    g.strokeStyle = '#b45309'; g.lineWidth = Math.max(7, R * 0.07); g.beginPath(); g.moveTo(lerp(wx, hx, 0.42), lerp(wy, hy, 0.42)); g.lineTo(hx, hy); g.stroke();
    // メーター
    const bx = w * 0.08, bw = w * 0.84, by = h - 46, X = v => bx + bw * v / C.MIXMAX;
    g.fillStyle = 'rgba(255,255,255,.9)'; rr(g, bx - 8, by - 34, bw + 16, 72, 12); g.fill();
    text(g, 'まぜた回数：' + m + '回', bx, by - 14, 15, '#78350f'); if (w >= 480) text(g, m < 1 ? 'ボウルをタップ！' : m < C.MIXLOW ? 'まだ粉っぽい' : m <= 40 ? 'ちょうどいい（ダマが少しのこる）' : m < 60 ? 'そろそろ、まぜすぎ' : 'まぜすぎ', bx + bw, by - 14, 12, m >= 60 ? '#b91c1c' : m >= C.MIXLOW && m <= 40 ? '#3f6212' : '#92400e', 'right');
    g.fillStyle = '#e5e7eb'; rr(g, bx, by - 6, bw, 12, 6); g.fill();
    g.fillStyle = '#84cc16'; g.fillRect(X(C.MIXLOW), by - 6, X(40) - X(C.MIXLOW), 12); g.fillStyle = '#fca5a5'; g.fillRect(X(60), by - 6, X(C.MIXMAX) - X(60) - 5, 12);
    g.fillStyle = '#78350f'; g.beginPath(); g.moveTo(X(m), by - 9); g.lineTo(X(m) - 6, by - 19 + 4); g.lineTo(X(m) + 6, by - 19 + 4); g.closePath(); g.fill(); g.fillRect(X(m) - 1.5, by - 9, 3, 18);
    g.strokeStyle = '#0f172a'; g.lineWidth = 2; g.beginPath(); g.moveTo(X(C.MIXSTD), by - 8); g.lineTo(X(C.MIXSTD), by + 8); g.stroke();
    text(g, '↑ めやす' + C.MIXSTD + '回（右15＋左15）', X(C.MIXSTD) - 4, by + 24, 11.5, '#334155');
  }
  // 上から見たホットケーキ
  function drawCake(g, cx, cy, r, S, side, lift, sy) {
    sy = sy == null ? 1 : sy; const hp = Math.max(2, S.h * r * 0.085);
    if (lift < 0.02) { g.fillStyle = bcol(S.c[0].B * 0.8 + 0.1); g.beginPath(); g.ellipse(cx, cy + hp, r, r * sy, 0, 0, TAU); g.fill(); g.fillStyle = '#edd294'; g.fillRect(cx - r, cy, r * 2, hp); }
    g.save(); g.translate(cx, cy - lift); g.scale(1, Math.max(0.04, Math.abs(sy)));
    g.beginPath(); g.arc(0, 0, r, 0, TAU); g.clip();
    if (side === 'raw') {
      const gr = g.createRadialGradient(-r * 0.3, -r * 0.3, r * 0.1, 0, 0, r); gr.addColorStop(0, '#fbeebf'); gr.addColorStop(1, '#f0d898'); g.fillStyle = gr; g.fillRect(-r, -r, 2 * r, 2 * r);
      const ring = clamp(S.rise, 0, 1) * r * 0.34; if (ring > 0.5) { g.strokeStyle = 'rgba(226,192,120,.85)'; g.lineWidth = ring; g.beginPath(); g.arc(0, 0, r - ring / 2, 0, TAU); g.stroke(); }
      const bb = (st.an && st.an.type === 'flip' ? st.oldBub : S.bub) * 1.15;
      for (const b of st.tb) { const v = bb - b.th; if (v <= 0) continue; const x = b.rr * r * Math.cos(b.a), y = b.rr * r * Math.sin(b.a), q = b.sz * r;
        if (v < 0.22) { const pz = RM ? 1 : 0.85 + 0.15 * Math.sin(st.now * 6 + b.a * 9); g.fillStyle = 'rgba(255,252,235,.95)'; g.beginPath(); g.arc(x, y, q * (0.45 + v * 2.4) * pz, 0, TAU); g.fill(); g.strokeStyle = 'rgba(190,150,80,.7)'; g.lineWidth = 1; g.stroke(); g.fillStyle = '#fff'; g.beginPath(); g.arc(x - q * 0.25, y - q * 0.25, q * 0.18, 0, TAU); g.fill(); }
        else { g.fillStyle = 'rgba(198,160,92,.9)'; g.beginPath(); g.arc(x, y, q * 0.8, 0, TAU); g.fill(); g.strokeStyle = 'rgba(250,240,205,.9)'; g.lineWidth = 1.2; g.stroke(); } }
      g.fillStyle = 'rgba(255,255,255,.22)'; g.beginPath(); g.ellipse(-r * 0.3, -r * 0.42, r * 0.36, r * 0.13, -0.5, 0, TAU); g.fill();
    } else {
      const B = side.B, gr = g.createRadialGradient(0, 0, r * 0.1, 0, 0, r); gr.addColorStop(0, bcol(B * 0.96)); gr.addColorStop(0.72, bcol(B * 1.06)); gr.addColorStop(0.9, bcol(B * 0.8)); gr.addColorStop(1, bcol(B * 0.45 + 0.05)); g.fillStyle = gr; g.fillRect(-r, -r, 2 * r, 2 * r);
      for (const s of st.spots) { g.fillStyle = bcol(B * (s.k < 0.5 ? 1.3 : 0.78), 0.16); g.beginPath(); g.arc(s.rr * r * Math.cos(s.a), s.rr * r * Math.sin(s.a), s.sz * r, 0, TAU); g.fill(); }
      for (let i = 0; i < st.tb.length; i += 3) { const b = st.tb[i]; g.fillStyle = bcol(B * 1.25 + 0.1, 0.35); g.beginPath(); g.arc(b.rr * r * Math.cos(b.a + 1), b.rr * r * Math.sin(b.a + 1), b.sz * r * 0.35, 0, TAU); g.fill(); }
      g.fillStyle = 'rgba(255,255,255,.12)'; g.beginPath(); g.ellipse(-r * 0.3, -r * 0.42, r * 0.36, r * 0.13, -0.5, 0, TAU); g.fill();
    }
    g.restore();
    g.strokeStyle = 'rgba(120,80,30,.45)'; g.lineWidth = 1.2; g.beginPath(); g.ellipse(cx, cy - lift, r, r * Math.max(0.04, Math.abs(sy)), 0, 0, TAU); g.stroke();
  }
  function drawSteam(g, cx, cy, r) { for (const p of st.steam) { const a = Math.sin(Math.PI * p.t / p.life) * 0.3; g.fillStyle = 'rgba(255,255,255,' + a + ')'; g.beginPath(); g.arc(cx + p.x * r, cy + p.y * r * 1.5, p.r * r * (1 + p.t), 0, TAU); g.fill(); } }
  function drawPan(g, ax, ay, aw, ah) {
    const R = Math.min(aw * 0.4, ah * 0.43), cx = ax + aw * 0.46, cy = ay + ah * 0.53, S = st.S, hot = clamp((st.panT - 60) / 180, 0, 1);
    g.fillStyle = '#374151'; g.beginPath(); g.arc(cx, cy + R * 0.06, R * 1.1, 0, TAU); g.fill();
    if (hot > 0) { g.strokeStyle = 'rgba(249,115,22,' + (0.25 + 0.6 * hot) + ')'; g.lineWidth = R * 0.05; g.setLineDash([R * 0.12, R * 0.1]); g.lineDashOffset = RM ? 0 : -st.now * 20; g.beginPath(); g.arc(cx, cy + R * 0.06, R * 1.04, 0, TAU); g.stroke(); g.setLineDash([]); }
    g.save(); g.translate(cx, cy); g.rotate(0.62); g.fillStyle = '#7c2d12'; rr(g, R * 0.92, -R * 0.11, R * 0.95, R * 0.22, R * 0.1); g.fill(); g.fillStyle = '#4b5563'; g.fillRect(R * 0.86, -R * 0.07, R * 0.16, R * 0.14); g.restore();
    let gr = g.createRadialGradient(cx - R * 0.3, cy - R * 0.3, R * 0.2, cx, cy, R); gr.addColorStop(0, '#6b7280'); gr.addColorStop(1, '#1f2937'); g.fillStyle = gr; g.beginPath(); g.arc(cx, cy, R, 0, TAU); g.fill();
    gr = g.createRadialGradient(cx, cy, R * 0.1, cx, cy, R * 0.88); gr.addColorStop(0, '#2b303a'); gr.addColorStop(1, '#0f1319'); g.fillStyle = gr; g.beginPath(); g.arc(cx, cy, R * 0.88, 0, TAU); g.fill();
    g.strokeStyle = 'rgba(255,255,255,.16)'; g.lineWidth = 3; g.beginPath(); g.arc(cx, cy, R * 0.8, 3.6, 4.7); g.stroke();
    const cr = R * 0.66;
    if (S) {
      const an = st.an;
      if (an && an.type === 'pour') { const p = an.t / an.dur, e = 1 - Math.pow(1 - p, 3); drawCake(g, cx, cy, cr * (0.15 + 0.85 * e), S, 'raw', 0, 1);
        g.strokeStyle = '#f4e0a8'; g.lineWidth = cr * 0.16 * (1 - p * 0.7); g.lineCap = 'round'; g.beginPath(); g.moveTo(cx + R * 0.5, ay + 6); g.quadraticCurveTo(cx + R * 0.2, cy - R * 0.9, cx, cy); g.stroke();
        g.fillStyle = '#cbd5e1'; g.beginPath(); g.ellipse(cx + R * 0.62, ay + 12, R * 0.26, R * 0.12, -0.3, 0, TAU); g.fill(); g.strokeStyle = '#64748b'; g.lineWidth = 2; g.stroke(); }
      else if (an && an.type === 'flip') { const p = an.t / an.dur, lift = Math.sin(Math.PI * p) * R * 0.55, sy = Math.cos(Math.PI * p);
        g.fillStyle = 'rgba(0,0,0,.35)'; g.beginPath(); g.ellipse(cx, cy + 4, cr * (1 - 0.25 * Math.sin(Math.PI * p)), cr * (1 - 0.25 * Math.sin(Math.PI * p)), 0, 0, TAU); g.fill();
        drawCake(g, cx, cy, cr, S, p < 0.5 ? 'raw' : S.c[1], lift, sy); }
      else drawCake(g, cx, cy, cr, S, st.phase === 'side1' ? 'raw' : S.c[1], 0, 1);
      drawSteam(g, cx, cy - cr * 0.2, cr);
    } else { text(g, 'ここに生地を流します', cx, cy + 4, 12.5, 'rgba(255,255,255,.75)', 'center'); }
    tag(g, '🌡 ' + Math.round(st.panT) + '℃', ax + aw - 8, ay + ah - 10, 13, 'rgba(67,32,8,.82)', '#fff7ed', 'right');
  }
  // 断面図
  function drawSection(g, x, y, w, hh, S, o) {
    o = o || {}; const pc = Math.min((hh - 62) / 2.9, (w - 52) / 7.2), sw = 7 * pc, sx = x + 36 + (w - 42 - sw) / 2, by = y + hh - 30, sh = S.h * pc, top = by - sh, N = C.N, rad = Math.min(sh * 0.48, pc * 0.55);
    // フライパン／お皿
    if (o.pan != null) { const hot = clamp((o.pan - 60) / 180, 0, 1); g.fillStyle = '#1f2937'; rr(g, x + 8, by, w - 16, 12, 5); g.fill();
      const gr = g.createLinearGradient(0, by + 12, 0, by + 26); gr.addColorStop(0, 'rgba(249,115,22,' + (0.3 + 0.6 * hot) + ')'); gr.addColorStop(1, 'rgba(249,115,22,0)'); g.fillStyle = gr; g.fillRect(x + 20, by + 12, w - 40, 14);
      if (!RM) { g.strokeStyle = 'rgba(239,68,68,.75)'; g.lineWidth = 2; for (let i = 0; i < 5; i++) { const ax = sx + sw * (0.12 + i * 0.19), ph = (st.now * 1.2 + i * 0.3) % 1; g.globalAlpha = 1 - ph; g.beginPath(); g.moveTo(ax, by - 2 - ph * 10); g.lineTo(ax, by - 10 - ph * 10); g.moveTo(ax - 3, by - 7 - ph * 10); g.lineTo(ax, by - 11 - ph * 10); g.lineTo(ax + 3, by - 7 - ph * 10); g.stroke(); } g.globalAlpha = 1; }
    } else { g.fillStyle = '#fff'; g.strokeStyle = '#cbd5e1'; g.lineWidth = 1.5; rr(g, x + 14, by, w - 28, 8, 4); g.fill(); g.stroke(); }
    g.save();
    if (o.fl != null) { const mx = sx + sw / 2, cyy = by - sh / 2, q = Math.cos(Math.PI * o.fl); g.translate(mx, cyy - (o.lift || 0)); g.scale(1, (q < 0 ? -1 : 1) * Math.max(0.06, Math.abs(q))); g.translate(-mx, -cyy); }
    rr(g, sx, top, sw, sh, rad); g.save(); g.clip();
    for (let i = 0; i < N; i++) { const y1 = by - sh * (i + 1) / N; g.fillStyle = o.heat ? tcol(S.T[i]) : crumb(S.Tm[i]); g.fillRect(sx, y1 - 0.5, sw, sh / N + 1); }
    if (!o.heat) { for (let i = 0; i < N; i++) { if (S.hold[i] >= C.HOLD || S.phase !== 3) continue; const y1 = by - sh * (i + 1) / N; g.fillStyle = 'rgba(214,150,60,.5)'; g.fillRect(sx + sw * 0.06, y1 - 0.5, sw * 0.88, sh / N + 1); g.fillStyle = 'rgba(255,255,255,.35)'; g.fillRect(sx + sw * 0.2, y1 + 1, sw * 0.5, 1.5); } }
    for (const b of S.bubs) { const li = clamp(Math.floor(b.v * N), 0, N - 1), gq = clamp((S.Tm[li] - C.G0) / (C.G1 - C.G0), 0, 1); if (gq <= b.th * 0.6) continue; const q = b.r * pc * (0.35 + 0.65 * gq) * (S.h / Math.max(S.P, 1.2) + 0.35);
      g.fillStyle = o.heat ? 'rgba(255,255,255,.55)' : 'rgba(255,251,232,.95)'; g.beginPath(); g.ellipse(sx + b.u * sw, by - b.v * sh, q * 1.15, q, 0, 0, TAU); g.fill(); g.strokeStyle = 'rgba(160,115,45,.55)'; g.lineWidth = 1; g.stroke(); }
    if (S.phase === 1 && !RM && S.rise > 0.08) { for (let i = 0; i < 9; i++) { const ph = (st.now * (0.35 + i * 0.03) + i * 0.37) % 1, lim = clamp(S.rise * 1.5, 0, 1); if (ph > lim) continue; g.fillStyle = 'rgba(255,255,255,.8)'; g.beginPath(); g.arc(sx + sw * (0.08 + ((i * 0.37) % 0.84)) + Math.sin(st.now * 3 + i) * 2, by - ph * sh, 1.8 + (i % 3), 0, TAU); g.fill(); } }
    g.restore();
    // 焼けた表面（下・上）
    const c0 = S.c[0], c1 = S.c[1];
    g.lineCap = 'round'; g.lineWidth = Math.max(3, pc * 0.13);
    if (c0.d > 0.05 || c0.B > 0.02) { g.strokeStyle = bcol(Math.max(c0.B, 0.3 * c0.d), clamp(c0.d * 1.2, 0.2, 1)); g.beginPath(); g.moveTo(sx + rad, by - 1.5); g.lineTo(sx + sw - rad, by - 1.5); g.stroke(); }
    if (c1.B > 0.02) { g.strokeStyle = bcol(c1.B); g.beginPath(); g.moveTo(sx + rad, top + 1.5); g.lineTo(sx + sw - rad, top + 1.5); g.stroke(); }
    g.strokeStyle = 'rgba(120,80,30,.55)'; g.lineWidth = 1.2; rr(g, sx, top, sw, sh, rad); g.stroke();
    if (S.phase === 1 && S.bub > 0.02) { const n = Math.round(S.bub * 12); for (let i = 0; i < n; i++) { const u = 0.1 + ((i * 0.618) % 0.8), pz = RM ? 0.6 : (st.now * 1.3 + i * 0.41) % 1; g.fillStyle = 'rgba(255,253,240,.95)'; g.strokeStyle = 'rgba(160,115,45,.7)'; g.lineWidth = 1; g.beginPath(); g.arc(sx + u * sw, top + 1, 2 + pz * 3.2, Math.PI, 0); g.fill(); g.stroke(); } }
    g.restore();
    // ものさし
    const rx = sx - 14; g.strokeStyle = '#475569'; g.lineWidth = 1.2; g.beginPath(); g.moveTo(rx, by); g.lineTo(rx, by - 2.5 * pc); g.stroke();
    for (let i = 0; i <= 5; i++) { const yy = by - i * 0.5 * pc; g.beginPath(); g.moveTo(rx, yy); g.lineTo(rx - (i % 2 ? 4 : 7), yy); g.stroke(); if (i && i % 2 === 0) text(g, (i / 2) + 'cm', rx - 8, yy + 4, 9.5, '#475569', 'right', 700); }
    if (o.fl == null) { g.strokeStyle = '#b45309'; g.setLineDash([4, 3]); g.beginPath(); g.moveTo(rx, top); g.lineTo(sx + sw + 6, top); g.stroke(); g.setLineDash([]); }
    if (o.title) text(g, o.title, x + 10, y + 16, 12.5, '#78350f');
    if (o.l1) text(g, o.l1, x + 10, y + 33, 11.5, '#334155', 'left', 700);
    if (o.l2) text(g, o.l2, x + 10, y + 48, 11.5, '#334155', 'left', 700);
  }
  function secLabels(S, pan) {
    const mid = (S.T[C.N / 2 - 1] + S.T[C.N / 2]) / 2;
    return { l1: '厚さ ' + fm(S.h) + 'cm ／ まん中 ' + Math.round(mid) + '℃', l2: pan != null ? 'フライパンがわの表面 ' + Math.round(S.c[0].T) + '℃ ／ 上の表面 ' + Math.round(S.c[1].T) + '℃' : 'いちばん冷たかったところ：さいこう ' + Math.round(Math.min.apply(null, S.Tm)) + '℃' };
  }
  function panel(g, x, y, w, h) { g.fillStyle = 'rgba(255,253,247,.93)'; rr(g, x, y, w, h, 12); g.fill(); g.strokeStyle = 'rgba(146,64,14,.35)'; g.lineWidth = 1; g.stroke(); }
  function drawPlate(g, ax, ay, aw, ah) {
    const S = st.S, r = st.res, cx = ax + aw * 0.5, cy = ay + ah * 0.6, rx = Math.min(aw * 0.4, ah * 0.62), ry = rx * 0.4, a = st.an && st.an.type === 'plate' ? st.an.t / st.an.dur : 1, e = 1 - Math.pow(1 - a, 3);
    g.fillStyle = 'rgba(80,50,20,.2)'; g.beginPath(); g.ellipse(cx, cy + ry * 0.22, rx * 1.03, ry * 1.03, 0, 0, TAU); g.fill();
    let gr = g.createRadialGradient(cx, cy - ry * 0.3, rx * 0.2, cx, cy, rx); gr.addColorStop(0, '#fff'); gr.addColorStop(0.7, '#f8fafc'); gr.addColorStop(1, '#dbe3ec'); g.fillStyle = gr; g.beginPath(); g.ellipse(cx, cy, rx, ry, 0, 0, TAU); g.fill();
    g.strokeStyle = '#cbd5e1'; g.lineWidth = 1.5; g.stroke(); g.beginPath(); g.ellipse(cx, cy, rx * 0.72, ry * 0.72, 0, 0, TAU); g.stroke();
    const cr = rx * 0.6, cry = ry * 0.6, hp = S.h * rx * 0.085, dy = (1 - e) * -ah * 0.5, topC = S.c.find(c => c.first), botC = S.c.find(c => !c.first), ty = cy - hp + dy;
    g.fillStyle = bcol(botC.B); g.beginPath(); g.ellipse(cx, cy + dy, cr, cry, 0, 0, TAU); g.fill();
    gr = g.createLinearGradient(0, ty, 0, cy + dy); gr.addColorStop(0, bcol(topC.B * 0.8)); gr.addColorStop(0.25, '#f1d894'); gr.addColorStop(0.75, '#efd48e'); gr.addColorStop(1, bcol(botC.B * 0.8)); g.fillStyle = gr; g.fillRect(cx - cr, ty, cr * 2, hp);
    g.save(); g.translate(cx, ty); g.scale(1, cry / cr); g.beginPath(); g.arc(0, 0, cr, 0, TAU); g.clip();
    gr = g.createRadialGradient(0, 0, cr * 0.1, 0, 0, cr); gr.addColorStop(0, bcol(topC.B * 0.96)); gr.addColorStop(0.72, bcol(topC.B * 1.06)); gr.addColorStop(0.9, bcol(topC.B * 0.8)); gr.addColorStop(1, bcol(topC.B * 0.45 + 0.05)); g.fillStyle = gr; g.fillRect(-cr, -cr, cr * 2, cr * 2);
    for (const s of st.spots) { g.fillStyle = bcol(topC.B * (s.k < 0.5 ? 1.3 : 0.78), 0.16); g.beginPath(); g.arc(s.rr * cr * Math.cos(s.a), s.rr * cr * Math.sin(s.a), s.sz * cr, 0, TAU); g.fill(); }
    g.restore();
    g.strokeStyle = 'rgba(120,80,30,.45)'; g.lineWidth = 1.2; g.beginPath(); g.ellipse(cx, ty, cr, cry, 0, 0, TAU); g.stroke();
    if (a >= 1) { // シロップとバター
      g.fillStyle = 'rgba(180,90,10,.62)'; g.beginPath(); g.ellipse(cx + cr * 0.05, ty + cry * 0.05, cr * 0.5, cry * 0.42, 0.2, 0, TAU); g.fill();
      g.beginPath(); g.moveTo(cx + cr * 0.4, ty); g.quadraticCurveTo(cx + cr * 0.82, ty + cry * 0.6, cx + cr * 0.7, ty + cry * 0.75 + hp * 0.9); g.quadraticCurveTo(cx + cr * 0.55, ty + cry * 0.9, cx + cr * 0.5, ty + cry * 0.3); g.fill();
      g.fillStyle = 'rgba(255,255,255,.35)'; g.beginPath(); g.ellipse(cx - cr * 0.1, ty - cry * 0.08, cr * 0.2, cry * 0.1, 0.2, 0, TAU); g.fill();
      const bs = cr * 0.2; g.fillStyle = '#fde68a'; g.beginPath(); g.ellipse(cx, ty + bs * 0.12, bs * 0.95, bs * 0.42, 0, 0, TAU); g.fill();
      g.fillStyle = '#fcd34d'; g.beginPath(); g.moveTo(cx - bs * 0.7, ty - bs * 0.05); g.lineTo(cx, ty + bs * 0.2); g.lineTo(cx + bs * 0.7, ty - bs * 0.05); g.lineTo(cx, ty - bs * 0.3); g.closePath(); g.fill();
      g.fillStyle = '#fef3c7'; g.beginPath(); g.moveTo(cx - bs * 0.7, ty - bs * 0.22); g.lineTo(cx, ty + bs * 0.03); g.lineTo(cx + bs * 0.7, ty - bs * 0.22); g.lineTo(cx, ty - bs * 0.47); g.closePath(); g.fill();
      g.fillStyle = '#fbbf24'; g.beginPath(); g.moveTo(cx - bs * 0.7, ty - bs * 0.22); g.lineTo(cx, ty + bs * 0.03); g.lineTo(cx, ty + bs * 0.2); g.lineTo(cx - bs * 0.7, ty - bs * 0.05); g.closePath(); g.fill();
      drawSteam(g, cx, ty - cry * 0.3, cr);
      const col = r.rank === 'S' ? '#b45309' : r.rank === 'A' ? '#3f6212' : r.rank === 'B' ? '#1d4ed8' : '#6b7280';
      tag(g, r.total + '点　' + r.rank, cx, ay + 34, Math.min(26, aw * 0.07), 'rgba(255,255,255,.95)', col, 'center');
    }
    for (const p of st.fx) { g.fillStyle = p.c; g.globalAlpha = clamp(1 - p.t / p.life, 0, 1); g.save(); g.translate(ax + p.x * aw, ay + p.y * ah); g.rotate(p.t * 5); g.fillRect(-4, -2, 8, 4); g.restore(); } g.globalAlpha = 1;
  }
  function draw() {
    const { g, w, h } = fit($('hcMain')); bg(g, w, h);
    if (st.phase === 'mix') { drawBowl(g, w, h); return; }
    const wide = w > h * 1.15, top = 46, A = wide ? [0, top, w * 0.5, h - top] : [0, top, w, (h - top) * 0.52], B = wide ? [w * 0.5, top + 4, w * 0.5 - 8, h - top - 12] : [8, top + (h - top) * 0.52, w - 16, (h - top) * 0.48 - 8];
    const S = st.S;
    if (st.phase === 'result') drawPlate(g, A[0], A[1], A[2], A[3]); else drawPan(g, A[0], A[1], A[2], A[3]);
    panel(g, B[0], B[1], B[2], B[3]);
    if (S) { const an = st.an, o = Object.assign({ heat: st.heat, pan: st.phase === 'result' ? null : st.panT, title: st.phase === 'result' ? '断面図（切ったところ）できあがり' : '断面図（切ったところを横から）' }, secLabels(S, st.phase === 'result' ? null : st.panT));
      if (an && an.type === 'flip') { const p = an.t / an.dur; o.fl = 1 - p; o.lift = Math.sin(Math.PI * p) * B[3] * 0.16; }
      drawSection(g, B[0], B[1], B[2], B[3], S, o);
      if (st.heat) { const lx = B[0] + B[2] - 96, ly = B[1] + 8; const gr = g.createLinearGradient(lx, 0, lx + 60, 0); for (let i = 0; i <= 4; i++) gr.addColorStop(i / 4, tcol(C.ROOM + (C.BOIL - C.ROOM) * i / 4)); g.fillStyle = gr; g.fillRect(lx, ly, 60, 7); text(g, C.ROOM + '℃', lx - 2, ly + 8, 9.5, '#475569', 'right', 700); text(g, C.BOIL + '℃', lx + 62, ly + 8, 9.5, '#475569', 'left', 700); }
    } else { text(g, '断面図（切ったところを横から）', B[0] + 10, B[1] + 16, 12.5, '#78350f'); text(g, '生地を流すと、ここに断面が出ます。', B[0] + B[2] / 2, B[1] + B[3] / 2 + 4, 12.5, '#64748b', 'center', 700); }
  }

  // ---------- 画面の文字 ----------
  let hudS = '', statS = '';
  function hud() {
    const S = st.S; let s;
    if (st.phase === 'mix') s = '🥣 まぜる：' + st.mix + '回';
    else if (st.phase === 'heat') s = '🔥 フライパン ' + st.temp + '℃';
    else if (st.phase === 'result') s = '🍽 できあがり';
    else s = '⏱ おもて ' + mss(S.t1) + (st.phase === 'side2' ? '　うら ' + mss(S.t2) : '') + '<br>🔥 ' + st.temp + '℃　×' + st.speed;
    if (s !== hudS) { hudS = s; $('hcHud').innerHTML = s; }
    let m;
    if (flashT > 0) m = flashS;
    else if (st.phase === 'mix') m = st.mix < 1 ? 'ボウルをタップして、生地をまぜましょう。めやすは' + C.MIXSTD + '回（右に15回・左に15回）。' : st.mix < C.MIXLOW ? 'まだ粉っぽい。もう少しまぜよう（今 ' + st.mix + '回）。' : st.mix <= 40 ? 'ちょうどいい！ ダマが少しのこるくらいでOK（今 ' + st.mix + '回）。「まぜおわった」をおそう。' : st.mix < 60 ? 'そろそろ、まぜすぎ（今 ' + st.mix + '回）。ふくらみがへってきます。' : 'まぜすぎ！（今 ' + st.mix + '回）グルテンが強くなり、ガスもぬけて、うすく・かたくなります。';
    else if (st.phase === 'heat') m = 'フライパンの温度を決めて、「生地を流す」をおそう。ホットプレートのめやすは約' + C.TSTD + '℃（今 ' + st.temp + '℃）。';
    else if (st.phase === 'side1') { const b = S.bub;
      m = !st.hint ? 'おもてを焼いています。表面の泡を見て、ひっくり返そう。' : S.c[0].d < 1 ? 'まだ底がかたまっていません。今ひっくり返すと、くずれます。' : b < 0.05 ? '下からあたたまっています。まだ泡は出ていません。' : b < C.SIG[0] ? '小さな泡が出はじめた。もう少し。' : b <= C.SIG[1] ? '✨ 泡がプツプツ！ ひっくり返す合図です（画面をタップ）。' : b < 1 ? '泡がふえてきた。いそいで、ひっくり返そう。' : '泡が出すぎ！ ガスがにげて、ふくらみがへっています。';
      if (S.c[0].B > 1.6) m += '　⚠ 下がこげてきた！'; }
    else if (st.phase === 'side2') { const ok = S.hold.filter(x => x >= C.HOLD - C.REST).length / C.N;
      m = !st.hint ? 'うらを焼いています。焼けたと思ったら「お皿にのせる」。' : S.c[0].B > 1.6 ? '⚠ うらがこげてきた！「お皿にのせる」をおそう。' : ok >= 1 && S.c[0].B >= C.BOK[0] ? '✨ 中まで火が通り、色もついた。「お皿にのせる」をおそう。' : ok < 1 ? 'うらを焼いています。まだ、中まで火が通っていません。' : '中まで火が通りました。うらの色は、まだうすめです。'; }
    else m = st.res ? 'できあがり！ ' + st.res.total + '点（' + st.res.rank + '）。下の「② 採点」を見てみよう。' : '';
    if (m !== statS) { statS = m; $('hcStat').textContent = m; }
  }
  function ui() {
    const p = st.phase, a = $('hcAct'), idx = { mix: 0, heat: 1, side1: 3, side2: 4, result: 5 }[p];
    a.textContent = p === 'mix' ? '✅ まぜおわった（フライパンへ）' : p === 'heat' ? '🫗 生地を流す' : p === 'side1' ? '🔄 ひっくり返す' : p === 'side2' ? '🍽 お皿にのせる' : '🥞 もう1まい焼く';
    $('hcStir').disabled = $('hcStir5').disabled = $('cM').disabled = p !== 'mix';
    [].forEach.call($('hcSteps').children, (li, i) => { const on = p === 'side1' && st.an && st.an.type === 'pour' ? i === 2 : i === idx; li.className = on ? 'on' : i < idx ? 'done' : ''; });
    $('vT').textContent = st.temp + '℃'; const ct = C.BOIL + C.CR * (st.temp - C.BOIL);
    $('vTs').textContent = (st.temp < 145 ? '弱い：色がつきにくい' : st.temp <= 175 ? 'ちょうどよい（めやす' + C.TSTD + '℃）' : st.temp <= 200 ? '強い：こげやすい' : 'とても強い：すぐこげる') + '。かわいた表面は約' + Math.round(ct) + '℃（設定）';
    $('cM').value = st.mix; $('vM').textContent = st.mix + '回'; $('vMs').textContent = 'いちばんふくらんだときの厚さ：約' + fm(C.H0 + (pot(st.mix) - C.H0) * (st.mix < C.MIXLOW ? C.LOWA + C.LOWB * st.mix : 1)) + 'cm';
    [].forEach.call($('hcSp').querySelectorAll('button'), b => b.classList.toggle('on', +b.dataset.s === st.speed));
    hud();
  }
  function showResult() {
    const r = st.res; if (!r) return;
    $('rTot').textContent = r.total + '点（' + r.rank + '）'; $('rTotS').textContent = r.temp + '℃・おもて' + mss(r.sec1) + '・うら' + mss(r.sec2) + '・' + r.mix + '回';
    $('rCol').textContent = fm(r.color) + '点'; $('rColS').textContent = 'おもて：' + r.name1 + '／うら：' + r.name2; $('bCol').style.width = (r.color / (C.PT[0] + C.PT[1]) * 100) + '%';
    $('rRise').textContent = fm(r.rise) + '点'; $('rRiseS').textContent = '厚さ ' + fm(r.h) + 'cm（さいこう' + C.HMAX + 'cm）'; $('bRise').style.width = (r.rise / C.PT[2] * 100) + '%';
    $('rIn').textContent = fm(r.inside) + '点'; $('rInS').textContent = '火が通った割合 ' + Math.round(r.done * 100) + '%'; $('bIn').style.width = (r.inside / C.PT[3] * 100) + '%';
    const t = [];
    if (r.rank === 'S') t.push('🎉 おみごと！ きつね色で、ふっくら、中までしっかり。');
    if (r.early) t.push('ひっくり返すのが早すぎて、底がかたまる前だったので、形がくずれました（ふくらみが' + C.EARLY + '倍）。');
    if (r.esc > 0.15) t.push('泡が出すぎるまで待ったので、ガスがにげて、ふくらみがへりました。');
    if (r.done < 1) t.push('中に、' + C.TDONE + '℃で1分にとどかなかったところがあります（生焼け）。時間を長くしてみましょう。火を強くしても、中は早く焼けません。');
    if (r.pen) t.push('こげました（まっ黒こげの面は、1面につき' + C.PEN + '点引きます）。温度が高すぎるか、時間が長すぎます。');
    else if (r.B1 > C.BOK[1] || r.B2 > C.BOK[1]) t.push('少し焼きすぎの色です。温度を下げるか、時間を短くしてみましょう。');
    if (r.B1 < C.BOK[0] || r.B2 < C.BOK[0]) t.push('色がうすい面があります。表面が' + C.TM + '℃くらいにならないと、メイラード反応が進みません。温度を上げるか、時間を長くしてみましょう。');
    if (r.mix >= 60) t.push('まぜすぎで、ふくらみが小さくなりました（グルテンとガスぬけ）。めやすは' + C.MIXSTD + '回です。');
    else if (r.mix < C.MIXLOW) t.push('まぜ方が足りず、ふくらみにむらが出ました。めやすは' + C.MIXSTD + '回です。');
    if (!t.length) t.push('なかなかの出来です。' + C.RANK[0] + '点以上でSです。');
    $('hcNote').textContent = t.join(' ');
  }

  // ---------- 入力 ----------
  $('hcAct').addEventListener('click', act);
  $('hcStir').addEventListener('click', () => stir(1)); $('hcStir5').addEventListener('click', () => stir(5));
  $('hcReset').addEventListener('click', reset); $('hcDemo').addEventListener('click', demo);
  $('cT').addEventListener('input', e => { st.temp = +e.target.value; ui(); });
  $('cM').addEventListener('input', e => { if (st.phase !== 'mix') return; const v = +e.target.value; st.swirlT += (v - st.mix) * (RM ? 0 : 0.5); st.mix = v; ui(); });
  $('hcSp').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; st.speed = +b.dataset.s; ui(); });
  $('oHeat').addEventListener('change', e => { st.heat = e.target.checked; }); $('oHint').addEventListener('change', e => { st.hint = e.target.checked; });
  $('hcSnd').addEventListener('click', () => { st.snd = !st.snd; $('hcSnd').textContent = st.snd ? '🔊 音：オン' : '🔇 音：オフ'; $('hcSnd').setAttribute('aria-pressed', st.snd ? 'true' : 'false'); szL = -1; if (st.snd) beep(660, 0.1); else sizzle(0); });
  let pd = null;
  $('hcMain').addEventListener('pointerdown', e => { pd = { x: e.clientX, y: e.clientY, t: performance.now() }; });
  $('hcMain').addEventListener('pointerup', e => { if (!pd) return; const mv = Math.hypot(e.clientX - pd.x, e.clientY - pd.y); pd = null; if (mv > 14) return;
    if (st.phase === 'mix') stir(1); else if (st.phase === 'side1') doFlip(); else if (st.phase === 'heat') act(); });
  $('hcMain').addEventListener('pointercancel', () => { pd = null; });
  document.addEventListener('keydown', e => { if (e.code !== 'Space' || /INPUT|BUTTON|TEXTAREA|SELECT|SUMMARY|A/.test(e.target.tagName)) return; const r = $('hcMain').getBoundingClientRect(); if (r.bottom < 0 || r.top > innerHeight) return; e.preventDefault(); if (st.phase === 'mix') stir(1); else act(); });

  // ---------- 実験モード ----------
  const lab = { tab: 0, v: [60, 120, 30, 180], play: false, snap: null, acc: 0 };
  const LT = [
    { n: '🌡 生地の温度', min: 20, max: 100, step: 1, u: '℃', sp: 14 },
    { n: '⏱ 焼いた時間', min: 0, max: 300, step: 5, u: '秒', sp: 50 },
    { n: '🥣 まぜた回数', min: 5, max: 120, step: 1, u: '回', sp: 18 },
    { n: '⏱ 焼きはじめてからの時間（' + C.TSTD + '℃・' + C.MIXSTD + '回）', min: 0, max: 360, step: 5, u: '秒', sp: 45 },
  ];
  const LR = rng(4242), LG = [], LNODE = [], LLINK = [];
  for (let i = 0; i < 18; i++) LG.push({ u: 0.06 + LR() * 0.88, v: 0.1 + LR() * 0.8, k: 0.55 + LR() * 0.9, th: LR() * 0.5 });
  for (let i = 0; i < 34; i++) LNODE.push({ u: 0.05 + LR() * 0.9, v: 0.06 + LR() * 0.88 });
  for (let i = 0; i < LNODE.length; i++) for (let j = i + 1; j < LNODE.length; j++) { const d = Math.hypot(LNODE[i].u - LNODE[j].u, LNODE[i].v - LNODE[j].v); if (d < 0.3) LLINK.push({ i, j, d, k: LR() }); }
  LLINK.sort((a, b) => a.k - b.k);
  function snaps() { if (lab.snap) return lab.snap; const S = newSim(C.MIXSTD), out = []; const cp = () => ({ mix: S.mix, P: S.P, T: S.T.slice(), Tm: S.Tm.slice(), hold: S.hold.slice(), h: S.h, bub: S.bub, rise: S.rise, phase: 1, bubs: S.bubs, esc: S.esc, c: S.c.map(c => Object.assign({}, c)) });
    out.push(cp()); for (let t = 5; t <= 360; t += 5) { for (let i = 0; i < 5 / C.DT; i++) step(S, C.TSTD); out.push(cp()); } lab.snap = out; return out; }
  const bAt = (Ts, t) => t * ((Ts > C.BOIL ? C.KB * Math.pow(2, (Ts - C.TM) / C.SC) : 0) + (Ts > C.TC ? C.KC * (Ts - C.TC) : 0));
  function labDraw() {
    const { g, w, h } = fit($('hcLab')), v = lab.v[lab.tab]; g.clearRect(0, 0, w, h); g.fillStyle = '#fffaf0'; g.fillRect(0, 0, w, h);
    const sm = w < 480; let note = '';
    if (lab.tab === 0) {
      const gq = clamp((v - C.G0) / (C.G1 - C.G0), 0, 1), bx = w * 0.08, bw = w * 0.84, by = h - 44, bh0 = h * 0.26, bh = bh0 * (1 + 1.25 * gq);
      text(g, '生地を大きくして見た絵', 12, 20, 13, '#78350f'); text(g, '小さい白いつぶ＝ベーキングパウダー ／ 泡＝二酸化炭素（CO₂）', 12, 38, sm ? 10 : 12, '#334155', 'left', 700);
      g.fillStyle = '#1f2937'; rr(g, bx - 10, by, bw + 20, 12, 5); g.fill(); const gr = g.createLinearGradient(0, by + 12, 0, by + 28); gr.addColorStop(0, 'rgba(249,115,22,' + (0.15 + 0.75 * clamp((v - 20) / 80, 0, 1)) + ')'); gr.addColorStop(1, 'rgba(249,115,22,0)'); g.fillStyle = gr; g.fillRect(bx, by + 12, bw, 16);
      g.fillStyle = o_crumb(v); rr(g, bx, by - bh, bw, bh, 14); g.fill(); g.strokeStyle = 'rgba(120,80,30,.55)'; g.lineWidth = 1.5; g.stroke();
      g.strokeStyle = '#b45309'; g.setLineDash([5, 4]); g.beginPath(); g.moveTo(bx, by - bh0); g.lineTo(bx + bw, by - bh0); g.stroke(); g.setLineDash([]); tag(g, 'はじめの高さ', bx + 6, by - bh0 + 2, 10, 'rgba(255,250,240,.9)', '#b45309');
      for (const p of LG) { const x = bx + p.u * bw, y = by - p.v * bh, a = clamp(0.08 + gq * 1.15 - p.th * 0.5, 0.06, 1), q = (3 + 15 * a * p.k) * (sm ? 0.8 : 1), wob = RM ? 0 : Math.sin(st.now * 2 + p.u * 20) * 1.5 * gq;
        g.fillStyle = 'rgba(255,253,240,.95)'; g.strokeStyle = 'rgba(160,115,45,.65)'; g.lineWidth = 1.2; g.beginPath(); g.arc(x, y + wob, q, 0, TAU); g.fill(); g.stroke();
        if (q > 11) text(g, 'CO₂', x, y + wob + 3.5, 9, '#92400e', 'center');
        const gs = 3.2 * (1 - 0.7 * gq); g.fillStyle = '#fff'; g.strokeStyle = '#94a3b8'; g.beginPath(); g.arc(x - q * 0.2, y + wob + q * 0.55 + gs, gs, 0, TAU); g.fill(); g.stroke(); }
      tag(g, '生地の温度 ' + v + '℃', w - 12, 62, 13, '#78350f', '#fff', 'right');
      note = v < C.G0 ? '水分にふれたときから、二酸化炭素は少しずつ出ています。' + C.G0 + '℃をこえると、泡がふえはじめます（温度は設定）。' : v < C.G1 ? '熱で二酸化炭素がふえて、泡が大きくなり、生地を持ち上げています。今の高さは、はじめの約' + fm(1 + 1.25 * gq) + '倍。' : '泡がいっぱいになり、まわりの生地もかたまって、ふっくらした形がのこります。炭酸水素ナトリウム → 炭酸ナトリウム＋水＋二酸化炭素。';
    } else if (lab.tab === 1) {
      const x0 = w * 0.08, x1 = w * 0.94, y0 = h * 0.27, sh = h * 0.2, X = T => x0 + (x1 - x0) * (T - 100) / 120;
      text(g, '同じ時間だけ焼いたとき、表面の温度で色はどう変わる？', 12, 20, sm ? 11.5 : 13, '#78350f');
      for (let i = 0; i < 120; i++) { const T = 100 + i; g.fillStyle = bcol(bAt(T + 0.5, v)); g.fillRect(X(T), y0, (x1 - x0) / 120 + 1, sh); }
      g.strokeStyle = '#78350f'; g.lineWidth = 1.5; g.strokeRect(x0, y0, x1 - x0, sh);
      for (let T = 100; T <= 220; T += 20) { g.strokeStyle = '#475569'; g.beginPath(); g.moveTo(X(T), y0 + sh); g.lineTo(X(T), y0 + sh + 6); g.stroke(); text(g, T + '℃', X(T), y0 + sh + 19, 10.5, '#475569', 'center', 700); }
      text(g, '表面の温度 →', x0, y0 + sh + 36, 10.5, '#475569', 'left', 700);
      g.fillStyle = 'rgba(132,204,22,.25)'; g.fillRect(X(C.TM), y0 - 16, X(C.TM2) - X(C.TM), 12); g.strokeStyle = '#4d7c0f'; g.strokeRect(X(C.TM), y0 - 16, X(C.TM2) - X(C.TM), 12); text(g, 'みどり＝メイラード反応が速い ' + C.TM + '〜' + C.TM2 + '℃', x0, y0 - 24, sm ? 10 : 11.5, '#3f6212');
      g.strokeStyle = '#b91c1c'; g.setLineDash([4, 3]); g.beginPath(); g.moveTo(X(C.TC), y0 - 18); g.lineTo(X(C.TC), y0 + sh); g.stroke(); g.setLineDash([]); text(g, C.TC + '℃〜 砂糖のカラメル化', X(C.TC) + 4, y0 - 6, sm ? 10 : 11.5, '#b91c1c');
      const ps = [130, 160, 200], cy = h * 0.79, r = Math.min(h * 0.1, w * 0.11);
      ps.forEach((p, i) => { const cx = w * (0.2 + i * 0.3), Ts = C.BOIL + C.CR * (p - C.BOIL), tt = Math.max(0, v - 45), B = bAt(Ts, tt);
        const gr = g.createRadialGradient(cx, cy, r * 0.1, cx, cy, r); gr.addColorStop(0, bcol(B * 0.96)); gr.addColorStop(0.75, bcol(B * 1.06)); gr.addColorStop(1, bcol(B * 0.5 + 0.05)); g.fillStyle = gr; g.beginPath(); g.arc(cx, cy, r, 0, TAU); g.fill(); g.strokeStyle = 'rgba(120,80,30,.5)'; g.lineWidth = 1.2; g.stroke();
        text(g, 'フライパン' + p + '℃', cx, cy - r - 8, sm ? 10.5 : 12, '#334155', 'center'); text(g, '表面 約' + Math.round(Ts) + '℃', cx, cy + r + 14, sm ? 10 : 11, '#475569', 'center', 700); text(g, colName(B), cx, cy + r + 28, sm ? 10.5 : 11.5, '#78350f', 'center'); });
      tag(g, mss(v) + ' 焼いた', x1, y0 + sh + 38, 12, '#78350f', '#fff', 'right');
      note = '上の帯は、表面の温度ごとの色です。下の3つは、フライパンの温度をかえたときのホットケーキ（表面がかわくまでの45秒は色がつかないとした設定）。温度が高いほど、色は速く進みます。色の速さは設定です。';
    } else if (lab.tab === 2) {
      const k = clamp((v - 10) / 90, 0, 1), L = sm ? [w * 0.04, h * 0.1, w * 0.92, h * 0.4] : [w * 0.04, h * 0.14, w * 0.44, h * 0.72], R = sm ? [w * 0.04, h * 0.56, w * 0.92, h * 0.4] : [w * 0.53, h * 0.14, w * 0.43, h * 0.72];
      text(g, 'まぜた回数 ' + v + '回：生地の中（大きくした絵）', 12, sm ? 16 : 22, sm ? 11.5 : 13, '#78350f');
      g.fillStyle = '#f6e3ad'; rr(g, L[0], L[1], L[2], L[3], 12); g.fill(); g.strokeStyle = 'rgba(120,80,30,.5)'; g.lineWidth = 1.2; g.stroke();
      g.save(); rr(g, L[0], L[1], L[2], L[3], 12); g.clip();
      const nl = Math.round(LLINK.length * k); g.strokeStyle = 'rgba(180,83,9,' + (0.3 + 0.5 * k) + ')'; g.lineWidth = 1 + 2 * k;
      for (let i = 0; i < nl; i++) { const a = LNODE[LLINK[i].i], b = LNODE[LLINK[i].j], wv = RM ? 0 : Math.sin(st.now * 1.5 + i) * 2 * (1 - k); g.beginPath(); g.moveTo(L[0] + a.u * L[2], L[1] + a.v * L[3]); g.quadraticCurveTo(L[0] + (a.u + b.u) / 2 * L[2] + wv, L[1] + (a.v + b.v) / 2 * L[3] - wv, L[0] + b.u * L[2], L[1] + b.v * L[3]); g.stroke(); }
      const br = lerp(sm ? 13 : 17, 4.5, clamp((v - 30) / 60, 0, 1)) * (v < 30 ? 1 : 1), nb = Math.round(lerp(9, 16, k));
      for (let i = 0; i < nb; i++) { const p = LG[i]; g.fillStyle = 'rgba(255,253,240,.96)'; g.strokeStyle = 'rgba(160,115,45,.65)'; g.lineWidth = 1.2; g.beginPath(); g.arc(L[0] + p.u * L[2], L[1] + p.v * L[3], br * (0.7 + 0.4 * p.k), 0, TAU); g.fill(); g.stroke(); }
      g.restore(); text(g, '線＝グルテンの網目　○＝泡', L[0] + 6, L[1] + L[3] - 7, 10.5, '#7c2d12', 'left', 700);
      // 厚さのくらべ
      const items = C.MIXH.map(m => ({ n: m[0] + '回', h: m[1], ref: true })).concat([{ n: 'あなた ' + v + '回', h: C.H0 + (pot(v) - C.H0) * (v < C.MIXLOW ? C.LOWA + C.LOWB * v : 1), ref: false }]);
      const colw = R[2] / items.length, base = R[1] + R[3] - 22, pc = (R[3] - 50) / 2.7;
      g.strokeStyle = '#475569'; g.lineWidth = 1.2; g.beginPath(); g.moveTo(R[0], base); g.lineTo(R[0] + R[2], base); g.stroke();
      items.forEach((it, i) => { const cx = R[0] + colw * (i + 0.5), bw = colw * 0.72, bh = it.h * pc; g.fillStyle = it.ref ? '#f3d98f' : '#fbbf24'; rr(g, cx - bw / 2, base - bh, bw, bh, Math.min(10, bh * 0.4)); g.fill(); g.strokeStyle = it.ref ? 'rgba(120,80,30,.6)' : '#b45309'; g.lineWidth = it.ref ? 1.2 : 2.2; g.stroke();
        g.strokeStyle = bcol(1); g.lineWidth = 3; g.beginPath(); g.moveTo(cx - bw / 2 + 6, base - bh + 2); g.lineTo(cx + bw / 2 - 6, base - bh + 2); g.moveTo(cx - bw / 2 + 6, base - 2); g.lineTo(cx + bw / 2 - 6, base - 2); g.stroke();
        text(g, fm(it.h) + 'cm', cx, base - bh - 6, sm ? 11 : 12.5, '#78350f', 'center'); text(g, it.n, cx, base + 15, sm ? 9.5 : 11, it.ref ? '#475569' : '#b45309', 'center'); });
      text(g, '焼けた厚さ（30・60・90回は資料の例）', R[0] + 2, R[1] + 10, sm ? 10 : 11.5, '#334155', 'left', 700);
      note = v < C.MIXLOW ? 'まだまざりきっていません。粉のかたまりが多く、ふくらみにむらが出ます（設定）。' : v <= 40 ? 'グルテンの網目は少なめ。大きな泡がのこり、ふっくら焼けます。少しダマがのこるくらいが、ちょうどよいのです。' : v < 75 ? 'まぜるほど、グルテンの網目がふえて、泡は小さくなっていきます。ガスもぬけはじめます。' : 'グルテンの網目がびっしり。生地はねばって、泡がふくらみにくく、うすくてかたい焼き上がりになります。';
    } else {
      const sn = snaps(), S = sn[clamp(Math.round(v / 5), 0, sn.length - 1)], b = S.bub;
      const hh = Math.min(h - 8, (w - 60) / 7.2 * 2.9 + 110), y0 = 4 + (h - 8 - hh) / 2;
      drawSection(g, 4, y0, w - 8, hh, S, { heat: true, pan: C.TSTD, title: '色＝温度（青：冷たい → 赤：熱い）　' + mss(v), l1: '厚さ ' + fm(S.h) + 'cm ／ いちばん上 ' + Math.round(S.T[C.N - 1]) + '℃ ／ 下の表面 ' + Math.round(S.c[0].T) + '℃' });
      const s = b < 0.05 ? 'まだ泡は出ない' : b < C.SIG[0] ? '小さな泡が出はじめた' : b <= C.SIG[1] ? '✨ いまが合図！' : b < 1 ? '泡がふえてきた' : '泡が出すぎ';
      tag(g, s, w - 12, y0 + 66, sm ? 12 : 14, b >= C.SIG[0] && b <= C.SIG[1] ? '#65a30d' : b > C.SIG[1] ? '#b91c1c' : '#78350f', '#fff', 'right');
      note = 'フライパンにふれている下から、熱がじわじわ上がっていきます。あたたまったところで二酸化炭素の泡がふえ、上へのぼって、表面でプツプツはじけます。泡が出たら、中ほどまで熱がとどいた合図です（泡の出方は設定）。';
    }
    if ($('lNote').textContent !== note) $('lNote').textContent = note;
  }
  function o_crumb(T) { const k = clamp((T - 55) / 30, 0, 1); return 'rgb(' + Math.round(lerp(243, 252, k)) + ',' + Math.round(lerp(222, 238, k)) + ',' + Math.round(lerp(165, 188, k)) + ')'; }
  function labUI() { const t = LT[lab.tab], s = $('lV'); s.min = t.min; s.max = t.max; s.step = t.step; s.value = lab.v[lab.tab]; $('lVn').textContent = t.n; $('lVT').textContent = (t.u === '秒' ? mss(lab.v[lab.tab]) + '（' + lab.v[lab.tab] + '秒）' : lab.v[lab.tab] + t.u);
    [].forEach.call($('lTab').children, b => b.classList.toggle('on', +b.dataset.k === lab.tab)); $('lGo').textContent = lab.play ? '⏸ 止める' : '▶ 動かす'; labDraw(); }
  $('lTab').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; lab.tab = +b.dataset.k; lab.play = false; labUI(); });
  $('lV').addEventListener('input', e => { lab.v[lab.tab] = +e.target.value; lab.play = false; labUI(); });
  $('lGo').addEventListener('click', () => { lab.play = !lab.play; const t = LT[lab.tab]; if (lab.play && lab.v[lab.tab] >= t.max) lab.v[lab.tab] = t.min; lab.acc = 0; labUI(); });
  function labTick(dt) {
    const t = LT[lab.tab];
    if (lab.play) { lab.acc += dt * t.sp; const stp = RM ? (t.max - t.min) / 8 : t.step; if (lab.acc >= stp) { const n = Math.floor(lab.acc / stp); lab.acc -= n * stp; lab.v[lab.tab] = Math.min(t.max, Math.round((lab.v[lab.tab] + n * stp) / t.step) * t.step); if (lab.v[lab.tab] >= t.max) lab.play = false; labUI(); return; } }
    if (!RM && labVis) labDraw();
  }
  let labVis = true, mainVis = true;
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => { for (const e of es) { if (e.target.id === 'hcLab') labVis = e.isIntersecting; else mainVis = e.isIntersecting; } }); io.observe($('hcLab')); io.observe($('hcMain')); }

  // ---------- シェア ----------
  function shareText() { const r = st.res; if (r) return '🥞 ホットケーキを焼くゲームで ' + r.total + '点（' + r.rank + '）！ ' + r.temp + '℃・' + r.mix + '回まぜ・厚さ' + fm(r.h) + 'cm・' + r.name1 + '。泡がプツプツ出たら、ひっくり返す合図。'; return '🥞 まぜて、焼いて、ひっくり返す。焼き色・ふくらみ・中の火の通りで採点するホットケーキゲーム。ふくらむ理由も実験できる。'; }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- はじめる ----------
  let lastT = 0;
  function loop(ts) { const dt = Math.min(0.05, lastT ? (ts - lastT) / 1000 : 0); lastT = ts; tick(dt); if (mainVis) draw(); labTick(dt); requestAnimationFrame(loop); }
  ui(); labUI(); draw();
  window.addEventListener('resize', () => { draw(); labDraw(); });
  requestAnimationFrame(loop);
  const r2 = v => Math.round(v * 100) / 100;
  window.__t = {
    C,
    get s() { return st; },
    // その場で計算して返す（画面は変えない）。o: {temp, sec1, sec2, mix}
    bake(o) { const r = bakeCalc(o || {}); return { total: r.total, rank: r.rank, pen: r.pen, color: r2(r.color), rise: r2(r.rise), inside: r2(r.inside), h: r2(r.h), B1: r2(r.B1), B2: r2(r.B2), done: r2(r.done), tmin: r2(r.tmin), early: r.early, esc: r2(r.esc), name1: r.name1, name2: r.name2 }; },
    pot, stir, act, reset, demo, flip: doFlip, plate: doPlate,
    // 画面のゲームを、きまった秒数だけ進める（テスト用）
    run(sec) { const S = st.S; if (!S || st.an) { st.an = null; } if (!st.S) return null; for (let i = 0, n = Math.round(sec / C.DT); i < n; i++) step(st.S, st.temp); return { t1: st.S.t1, t2: st.S.t2, h: r2(st.S.h), bub: r2(st.S.bub) }; },
    lab(tab, v) { lab.tab = tab; if (v != null) lab.v[tab] = v; lab.play = false; labUI(); return $('lNote').textContent; },
    overflow() { return document.documentElement.scrollWidth - document.documentElement.clientWidth; },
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
    js = JS.replace("__CONST__", json.dumps(K, ensure_ascii=False))
    body = (BODY.replace('id="cT" min="120" max="240" step="1" value="160"', f'id="cT" min="{K["TMIN"]}" max="{K["TMAX"]}" step="1" value="{K["TSTD"]}"')
            .replace('id="cM" min="0" max="120"', f'id="cM" min="0" max="{K["MIXMAX"]}"'))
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
    <p class="hc-note" style="font-weight:400">{esc(NOTE)}</p>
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
    print(f"  お手本（{K['TSTD']}℃・{K['SEC1']}秒・{K['SEC2']}秒・{K['MIXSTD']}回）: {STD['total']}点 {STD['rank']}  色 {STD['color']:.2f}  ふくらみ {STD['rise']:.2f}  中 {STD['inside']:.2f}"
          f"  厚さ {STD['h']:.2f}cm  B1 {STD['B1']:.2f}  B2 {STD['B2']:.2f}  done {STD['done']:.2f}  tmin {STD['tmin']:.2f}")
    print(f"  合図の泡：{SIG0:.1f}秒〜{SIG1:.1f}秒（{K['TSTD']}℃・{K['MIXSTD']}回）  かわいた表面 {CRUST_STD:.1f}℃")
    for n, t, a, b, m, r in EXR:
        print(f"  {n}: {t}℃ {a}/{b}秒 {m}回 → {r['total']}点 {r['rank']}  色 {r['name1']}/{r['name2']}（{r['B1']:.2f}/{r['B2']:.2f}） 厚さ {r['h']:.2f}  done {r['done']:.2f}  early {r['early']}  esc {r['esc']:.2f}")
