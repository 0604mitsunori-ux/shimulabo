# -*- coding: utf-8 -*-
"""てつぼう シミュレーター（2026-12-22・リクエスト「てつぼう」）
   sims/tetsubou-game/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_tetsubou_game.py
   関節のある人形（前うで・上うで・胴・頭・もも2本・すね2本）を、つながった剛体の運動方程式（自由度10）で 1/1200 秒ごとに計算する。
   ボタンは「まげる／のばす」と「ける・とぶ」だけ。決まった映像は使わず、関節の目標の角度を切りかえるだけで、あとは力学の計算で動く。
   PC = 定数（体の寸法・きん肉の強さ・棒のかたさ・点数などは、このページの設定。体の重さの割合・質量中心・回転半径だけ、阿江ほか1992の表2）。
   JS は PHYS（物理）→ GAME（進行）→ DRAW・SCENE（絵）→ MAIN・REST（画面・くらべる・図かん・実験）の順。
   sims/trampoline-jump（ばね）・sims/furiko-jikken（ふりこ）・sims/kaiten（回転率）とは別のページ。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "tetsubou-game"
NAME = "てつぼう シミュレーター"
CAT = "あそぶ・実験"
REQ = "てつぼう"   # 読者のリクエスト（原文のまま）
TITLE = "てつぼう シミュレーター｜さかあがりのコツが動きで分かる！大ぶりジャンプ・前回り・足かけ回りの無料ゲーム｜シミュラボ"
DESC = ("さかあがりは、いつ足をふり上げて、いつ体をちぢめるといい？ 「まげる・のばす」のタイミングだけで、関節のある人形が本物の力学で動く無料の鉄棒ゲーム。"
        "できなかったときは、おてほんとコマ送りで重ねて、どこがちがうか見られます。大ぶりジャンプ・前回り・足かけ回り、できた技がたまる図かん、体をちぢめると速く回る実験つき。")
OG_T = "てつぼう\nシミュレーター"
OG_D = "「まげる・のばす」のタイミングだけで、さかあがり・大ぶりジャンプ・前回り。体の動きは、ぜんぶ力学の計算です。"
H1 = "てつぼう<br>シミュレーター"
LEAD = ("足をふり上げたら、すぐに体をちぢめて、おなかを棒からはなさない。それが、さかあがりのコツです。"
        "ボタン2つのタイミングで、本当に回れるかためしてみよう。")

# ---------- 定数（JS にそのまま渡す） ----------
PC = {
    'M': 28,
    'G': 9.80665,
    'L': {
        'fore': 0.24,
        'upper': 0.22,
        'trunk': 0.39,
        'thigh': 0.3,
        'shank': 0.3,
        'headc': 0.16,
        'headr': 0.105,
        'rt': 0.075,
        'rh': 0.055,
        'ank': 0.06,
    },
    'Q': {
        'head': 0.069,
        'trunk': 0.489,
        'upper': 0.027,
        'fore': 0.016,
        'hand': 0.006,
        'thigh': 0.11,
        'shank': 0.051,
        'foot': 0.011,
    },
    'C': {
        'trunk': 0.493,
        'upper': 0.529,
        'fore': 0.415,
        'thigh': 0.475,
        'shank': 0.406,
    },
    'R': {
        'trunk': 0.346,
        'upper': 0.262,
        'fore': 0.279,
        'thigh': 0.278,
        'shank': 0.274,
    },
    'T': {
        'el': [60, 220, 1.2],
        'sh': [85, 300, 2],
        'hiA': [70, 260, 1.6],
        'knA': [50, 160, 1],
        'hiB': [70, 260, 1.6],
        'knB': [50, 160, 1],
        'ne': [10, 60, 0.8],
    },
    'KB': 26000,
    'DB': 40,
    'MBAR': 2.2,
    'KH': 60000,
    'DH': 300,
    'KC': 26000,
    'DC': 160,
    'KG': 26000,
    'DG': 500,
    'KJ': 1500,
    'DJ': 6,
    'FR': 0.4,
    'MU': 0.15,
    'MUG': 0.9,
    'RB': 0.014,
    'FLEX': 2.5,
    'HB1': 0.95,
    'HB2': 1.78,
    'AMP0': 24,
    'SWAY': 1.3,
    'CATCH': 0.09,
    'SUP': 45,
    'STEP': 0.6,
    'LIM': 20,
    'LIMS': 75,
    'STANDF': 420,
    'POSE': {
        'saka': {'e0': 85.2, 't0': -10.8, 'hb0': 1, 'kb0': 19.3, 'ha': 96.3, 'kb': 2.1, 'sk': 137.7, 'ek': 35.4, 'hp': 124.1, 'kp': 97.4, 'sp': 168.1, 'ep': 30, 'hx': 40, 'sx': 177.8},
        'swing': {'off': {'el': 4, 'sh': -8, 'hiA': -10, 'hiB': -10, 'knA': 6, 'knB': 6, 'ne': -5}, 'on': {'el': 8, 'sh': 28, 'hiA': 85, 'hiB': 85, 'knA': 25, 'knB': 25, 'ne': 12}, 'pt': 0.24, 'push': {'el': 4, 'sh': 26, 'hiA': 9, 'hiB': 6, 'knA': 46, 'knB': 46, 'ne': 0}, 'air': {'el': 10, 'sh': 49, 'hiA': 50, 'hiB': 42, 'knA': 19, 'knB': 19, 'ne': 5}, 'tuck': {'hiA': 120, 'hiB': 120, 'knA': 125, 'knB': 125, 'sh': 120, 'el': 60, 'ne': 30}},
        'mae': {'t0': 352, 'push': 40, 'start': {'el': 5, 'sh': 178, 'hiA': 8, 'hiB': 12, 'knA': 3, 'knB': 3, 'ne': -8}, 'off': {'el': 10, 'sh': 172, 'hiA': 108, 'hiB': 112, 'knA': 4, 'knB': 4, 'ne': -10}, 'on': {'el': 70, 'sh': 200, 'hiA': 85, 'hiB': 85, 'knA': 130, 'knB': 130, 'ne': 35}},
        'ashi': {'t0': 368, 'push': 40, 'start': {'el': 5, 'sh': 140, 'hiA': 84, 'hiB': -5, 'knA': 100, 'knB': 5, 'ne': 0}, 'off': {'el': 2, 'sh': 125, 'hiA': 78, 'hiB': -15, 'knA': 110, 'knB': 3, 'ne': -15}, 'on': {'el': 60, 'sh': 175, 'hiA': 122, 'hiB': 75, 'knA': 125, 'knB': 75, 'ne': 30}},
    },
    'LV': {
        'e': {'sp': 0.5, 'str': 1.03, 'as': 45, 'fr': 0.22, 'fm': 0.08, 'wait': 0.15, 'slow': 0.3},
        'n': {'sp': 0.7, 'str': 1, 'as': 0, 'fr': 0.32, 'fm': 0.12},
        'h': {'sp': 1, 'str': 0.97, 'as': 0, 'fr': 0.4, 'fm': 0.17},
    },
    'X1': {
        'a': {'el': 4, 'sh': 4, 'hiA': 4, 'hiB': -2, 'knA': 3, 'knB': 3, 'ne': 0},
        'b': {'el': 60, 'sh': 120, 'hiA': 120, 'hiB': 118, 'knA': 125, 'knB': 125, 'ne': 30},
        'w0': 4,
        'T2': 16,
        'EM': 500,
    },
    'PLN': [
        ['まげない', '#cfd6e6', 'never'],
        ['前へふれて、真下をすぎたら まげる', '#ffd36b', 'low'],
        ['うしろへ もどるときに まげる', '#ff9d7a', 'back'],
        ['真下にくる前だけ まげる', '#8fd0ff', 'pre'],
    ],
    'HOW': {
        'saka': '<b>①「ける！」</b>をおして足をふり上げる → <b>②</b>すぐに<b>「まげる」</b>を長おしして、おなかを棒へ → <b>③</b>足が棒をこえて体が起きてきたら、<b>はなして のばす</b>。',
        'swing': '前へふれて真下をすぎたら<b>「まげる」</b>、もどるときは<b>はなす</b>。くり返すと、どんどん高くなります。前へふれているとちゅうで<b>「とぶ！」</b>。早くはなすと遠くへ、おそいと体が起きて立ちやすくなります。',
        'mae': '<b>「スタート」</b>で前へたおれます。下へおりるときは<b>のばす</b>、真下をすぎて上がるときは<b>「まげる」</b>。20秒で何回まわれる？ とちゅうで「おりる」と着地できます。',
        'ashi': '片ひざを棒にかけて、うしろへ。はじめは回りきれないので、行ったり来たりしながら<b>真下をすぎたら「まげる」</b>。いきおいがたまると、くるっと1回転します。',
    },
    'SK': [
        ['saka', 'さかあがり', '棒の上まで回れた', 'ける→まげる→のばす', [200, [60, 195, 118, 110, 60, 40]]],
        ['sakaB', 'ひじをまげて さかあがり', 'ひじの角度145度より小さい', 'ける→すぐに まげる', [160, [70, 200, 95, 60, 10, 60]]],
        ['futon', 'ふとんほし', 'おなかで ぶらさがって一休み', 'さかあがりで、まげたまま待つ', [190, [20, 150, 128, 124, 8, 14]]],
        ['ori', '前回りおり', '前に回って、足で着地', '前回りで、下に来たら おりる', [60, [4, 40, 60, 50, 20, 30]]],
        ['mawa1', '前回り 1回転', 'ぐるっと1周', '真下をすぎたら まげる', [290, [60, 205, 95, 90, 110, 110]]],
        ['mawa3', 'れんぞく前回り 3回', '止まらずに3周', '上がるとき まげる・おりるとき のばす', [120, [20, 185, 112, 104, 4, 8]]],
        ['mawa10', '前回り 10回', '20秒いないに10周', 'リズムよく', [30, [60, 205, 95, 90, 120, 120]]],
        ['ashi1', '足かけ回り 1回転', '片ひざをかけて1周', '行ったり来たりで、いきおいをためる', [330, [8, 150, 84, -5, 100, 5]]],
        ['ashi3', 'れんぞく足かけ回り 3回', '止まらずに3周', 'のびて、ちぢむ', [250, [30, 160, 100, 20, 115, 10]]],
        ['ashi10', '足かけ回り 10回', '20秒いないに10周', 'さいしょの1回を早く', [150, [60, 175, 122, 75, 125, 75]]],
        ['furi', '大ぶり 45度', 'ふれはばが45度をこえた', '大ぶりで、くり返しまげる', [45, [4, 10, 70, 60, 20, 30]]],
        ['yoko', 'まよこの大ぶり', 'ふれはばが80度をこえた', 'もっと こぐ', [84, [4, -4, -8, -4, 5, 5]]],
        ['tobi', 'とびおり着地', '立って着地できた', '前のふりで とぶ', [-8, [14, 95, 75, 68, 90, 84], 1]],
        ['tobi2', '1.5m ジャンプ', '1.5mより遠くに着地', '50度くらいまで こいで とぶ', [20, [8, 60, 70, 50, 40, 30], 1]],
        ['tobi3', '2m ジャンプ', '2mより遠くに着地', '早めに手をはなす', [35, [6, 20, 40, 20, 20, 10], 1]],
        ['pita', 'ぴたっ着地', '重心が足の真上', '着地まで のびたまま', [0, [8, 172, 4, 2, 4, 3], 1]],
        ['dai', '大車輪（画面の中だけ）', '体が棒を1周', 'こぎつづける', [180, [3, 2, 0, -3, 2, 2]]],
        ['chu', '宙返りおり（画面の中だけ）', '空中で300度いじょう回った', 'とんでから「まげる」', [160, [60, 125, 120, 116, 125, 120], 1]],
    ],
}

Q, C, R, L, X1 = PC["Q"], PC["C"], PC["R"], PC["L"], PC["X1"]
LV = PC["LV"]
NOTE = (f"このシミュレーターは、「{REQ}」というリクエストにこたえて作りました。練習のコツと安全は、文部科学省・スポーツ庁の資料で確かめた内容です。"
        "体の各部の重さの割合は、日本の大学生選手をはかった論文の数字で、子どもの体の数字ではありません。背の高さ・力の強さ・点数などは、このページで決めた設定（めやす）です。"
        "本物の鉄棒では、大人といっしょに、むりをしないで練習してください。")

# ---------- 記事に出す数字（JS と同じ式で計算。simcheck で window.__t の値と一致を確認する） ----------
G9 = PC["G"]
SEG = [("fore", 2 * Q["fore"]), ("upper", 2 * Q["upper"]), ("trunk", Q["trunk"])]


def body(T, q, px=0.0, py=0.0):
    """角度（度）から、重心と、重心まわりの慣性モーメントを出す"""
    d = math.pi / 180
    t2 = T * d; t1 = t2 - q["sh"] * d; t0 = t1 + q["el"] * d
    t3 = t2 + q["hiA"] * d; t4 = t3 - q["knA"] * d; t5 = t2 + q["hiB"] * d; t6 = t5 - q["knB"] * d; t7 = t2 - q["ne"] * d
    u = lambda t: (math.sin(t), -math.cos(t))
    add = lambda p, t, l: (p[0] + u(t)[0] * l, p[1] + u(t)[1] * l)
    h = (px, py); e = add(h, t0, L["fore"]); s = add(e, t1, L["upper"]); hip = add(s, t2, L["trunk"])
    kA = add(hip, t3, L["thigh"]); aA = add(kA, t4, L["shank"]); kB = add(hip, t5, L["thigh"]); aB = add(kB, t6, L["shank"])
    P = [(2 * Q["hand"], h, 0), (2 * Q["fore"], add(h, t0, L["fore"] * (1 - C["fore"])), 2 * Q["fore"] * (R["fore"] * L["fore"]) ** 2),
         (2 * Q["upper"], add(e, t1, L["upper"] * (1 - C["upper"])), 2 * Q["upper"] * (R["upper"] * L["upper"]) ** 2),
         (Q["trunk"], add(s, t2, L["trunk"] * C["trunk"]), Q["trunk"] * (R["trunk"] * L["trunk"]) ** 2), (Q["head"], add(s, t7, -L["headc"]), Q["head"] * L["headr"] ** 2 * .5)]
    for k, a_, tk, ts in ((kA, aA, t3, t4), (kB, aB, t5, t6)):
        P += [(Q["thigh"], add(hip, tk, L["thigh"] * C["thigh"]), Q["thigh"] * (R["thigh"] * L["thigh"]) ** 2),
              (Q["shank"], add(k, ts, L["shank"] * C["shank"]), Q["shank"] * (R["shank"] * L["shank"]) ** 2 + Q["foot"] * .05 ** 2), (Q["foot"], add(k, ts, L["shank"] + .02), 0)]
    M = sum(p[0] for p in P); x = sum(p[0] * p[1][0] for p in P) / M; y = sum(p[0] * p[1][1] for p in P) / M
    I = PC["M"] * sum(p[0] * ((p[1][0] - x) ** 2 + (p[1][1] - y) ** 2) + p[2] for p in P)
    return M, x, y, I


_, _, _, I_A = body(0, X1["a"]); _, _, _, I_B = body(0, X1["b"])
W_A, W_B = X1["w0"] / (2 * math.pi), X1["w0"] * I_A / I_B / (2 * math.pi)


def seg_table():
    rows = [("頭", Q["head"], ""), ("胴", Q["trunk"], ""), ("上うで", Q["upper"], "2本で "), ("前うで", Q["fore"], "2本で "), ("手", Q["hand"], "2つで "), ("もも", Q["thigh"], "2本で "), ("すね", Q["shank"], "2本で "), ("足", Q["foot"], "2つで ")]
    b = "".join(f"<tr><td>{n}</td><td>{v * 100:.1f}%</td><td>{t + format(v * 200, '.1f') + '%' if t else '—'}</td><td>{PC['M'] * v * (2 if t else 1):.1f} kg</td></tr>" for n, v, t in rows)
    return f'<div class="tbl-scroll"><table><thead><tr><th>体の部分</th><th>体重に対する割合（1つ分）</th><th>左右あわせて</th><th>体重 {PC["M"]} kg の人形では</th></tr></thead><tbody>{b}</tbody></table></div>'


def const_table():
    S = "設定（めやす）"
    rows = [("体の各部の重さの割合・質量中心の位置・回転半径の割合", "上の表と、論文の表2（男子）", "阿江ほか（1992）"),
            ("重力の大きさ", f"{G9:.5f} m/s²", "標準重力加速度"),
            ("人形の体重", f"{PC['M']} kg", S), ("人形の長さ", f"前うで（にぎる所まで）{L['fore']*100:.0f}・上うで {L['upper']*100:.0f}・胴 {L['trunk']*100:.0f}・もも {L['thigh']*100:.0f}・すね {L['shank']*100:.0f} cm", S),
            ("鉄棒の高さ", f"さかあがり・前回り・足かけ回り {PC['HB1']*100:.0f} cm、大ぶり {PC['HB2']*100:.0f} cm", S),
            ("棒のしなり", f"まん中を {PC['KB']/1000:.0f} N でおすと 1 mm たわむかたさ。絵では {PC['FLEX']} 倍に大きくかいています", S),
            ("関節の力の上限", f"肩 {PC['T']['sh'][0]}・ひじ {PC['T']['el'][0]}（両うで合わせて）、こし {PC['T']['hiA'][0]}・ひざ {PC['T']['knA'][0]}（片足）N·m", S),
            ("時間の速さ", f"やさしい {LV['e']['sp']} 倍・ふつう {LV['n']['sp']} 倍・むずかしい {LV['h']['sp']} 倍（本物と同じ速さ）。やさしいでは、「いま！」の所だけ、さらにゆっくりにします", S),
            ("まげるの待ち時間", f"やさしいの さかあがりだけ、早くおしても、けってから {LV['e']['wait']} 秒まではまげるのを待ちます", S),
            ("おてつだいの手", f"やさしいの さかあがりだけ、こしを下から {LV['e']['as']} N（およそ {LV['e']['as']/G9:.1f} kg の物を持ち上げる力）でささえる", S),
            ("さかあがりの点", "おなかと棒のすきま40点・ひじの角度30点・まわる時間30点", S), ("大ぶりジャンプの点", "きょり 1 cm で1点＋着地のしせい（100点まで）", S)]
    b = "".join(f"<tr><td>{x}</td><td>{y}</td><td>{z}</td></tr>" for x, y, z in rows)
    return f'<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>数字</th><th>出どころ</th></tr></thead><tbody>{b}</tbody></table></div>'


FAQ = [
    ("さかあがりができるコツは何ですか？", "足をふり上げたら、うでをまげて、おなかを棒に近づけたまま回ることです。スポーツ庁の資料でも、さかあがりが苦手な子には「体を上昇させながら鉄棒に引き付け回転する動き」が身につくようにする、と書かれています。このゲームでは「ける！」のすぐあとに「まげる」です。"),
    ("さかあがりで、うでは曲げたほうがいいのですか？", "大学生10人が、はじめて成功したときと、その直前の失敗をくらべた研究では、例として示された人のひじの角度は、頭がいちばん低くなるころ、成功では約140度、失敗では160度以上（ほとんどのびている）でした。うでがのびると、体が棒からはなれやすくなります。"),
    ("体をちぢめると、どうして速く回るのですか？", f"重さが回る中心に近づいて、回りにくさ（慣性モーメント）が小さくなるからです。このページの人形では、空中で体をのばしたときの {I_A:.2f} kg·m² が、ちぢめると {I_B:.2f} kg·m² になり、同じいきおいのまま、回る速さが {I_A/I_B:.1f} 倍になります。"),
    ("大ぶりは、いつ体をまげると高くなりますか？", "前へふれて、真下をすぎたころです。速くふれているときに重心を持ち上げると、きん肉のした仕事の分だけエネルギーがふえます。実験②で、まげる場所を変えて、エネルギーのグラフをくらべられます。"),
    ("前にとんで、しりもちをつくのはなぜですか？", "前へふれている体は、うしろ向きに回るいきおいを持っているからです。手をはなすのが早いと、そのいきおいのまま、うしろへたおれます。少しあとではなすと、きょりはのびませんが、体が起きて着地しやすくなります。"),
    ("このゲームができれば、本物のさかあがりもできますか？", "それは約束できません。このゲームは、動きのじゅんばんと理由を知るためのものです。本物では、にぎる力、こわさへの慣れ、鉄棒の高さなども関係します。すぐにできなくても大丈夫です。前回りおり や ふとんほし など、やさしい動きから進めてください。"),
    ("人形の動きは、録画した映像ですか？", "いいえ。関節でつながった8つの部分の運動方程式を、1200分の1秒ごとにといています。ボタンは、関節がめざす角度を変えるだけです。おてほんも、同じ計算に、よいタイミングでボタンをおしたものです。"),
]
REL = [("trampoline-jump", "🤸", "トランポリン シミュレーター"), ("furiko-jikken", "⏱️", "振り子の実験シミュレーター"), ("vertical-jump", "🦘", "垂直跳び 評価シミュレーター"),
       ("double-pendulum", "🌀", "二重振り子シミュレーター"), ("coaster-energy", "🎢", "ジェットコースターとエネルギー"), ("teko-tsuriai", "⚖️", "てこのつり合いシミュレーター")]
QUIZ = [("問1　さかあがりで「まげる」をおすのは、いつ？", "<b>足をふり上げた、すぐあと</b>。おそいと、おなかが棒からはなれてしまいます。"),
        ("問2　体をちぢめると、回る速さはどうなる？", f"<b>速くなる</b>。このページの人形では {I_A/I_B:.1f} 倍です。"),
        ("問3　体をちぢめると「回りにくさ × 速さ」（いきおい）はどうなる？", "<b>変わらない</b>。空中では、外から回す力がはたらかないからです。"),
        ("問4　前回りを何回もつづけるには？", "<b>おりる前半はのばして、上がる後半はちぢめる</b>。文部科学省の手引にも、同じことが書かれています。")]

ARTICLE = f"""
<h2>答え：さかあがりは「ける → すぐちぢむ → 起きてからのばす」</h2>
<p>さかあがりができるかどうかは、<b>足をふり上げたあと、おなかを棒からはなさずにいられるか</b>で大きく変わります。このページのゲームでも、動きはこの3つです。</p>
<ol>
<li><b>ける</b>：ふみこんだ足で地面をおし、もう片方の足をふり上げます。体が回りはじめます。</li>
<li><b>まげる</b>：うでと足をちぢめて、おなかを棒に近づけます。おなかが棒につくと、そこを中心にくるっと回れます。</li>
<li><b>のばす</b>：足が棒をこえて、体が起きてきたらのばします。頭が下のうちにのばすと、もどってしまいます。</li>
</ol>
<p>ゲームで失敗したときは、いちばんおしかった形で止まって、おなかと棒が何 cm はなれていたかが、赤い矢印で見えます。「くらべる」では、おてほんの動きと自分の動きを重ねて、1コマずつ見られます。</p>

<h2>研究と、国の資料が言っていること</h2>
<ul>
<li>スポーツ庁の資料（小学校高学年の鉄棒運動の授業例）では、さかあがりが苦手な人には「<b>体を上昇させながら鉄棒に引き付け回転する動き</b>」が身につくようにする、としています。</li>
<li>文部科学省の「器械運動指導の手引」では、うしろへ回ることに慣れていないと、<b>回りはじめたあとに、うでがのびる・こしが前に出る・体をそらす</b>、といったつまずきが見られる、と説明しています。</li>
<li>四天王寺大学の研究（2016年）は、さかあがりにはじめて成功した大学生10人の動きを、その直前の失敗とくらべました。例として示された人のひじの角度は、首がいちばん低くなるころ、<b>成功で約140度、失敗では160度以上</b>でした。</li>
</ul>
<p>研究の相手は大学生なので、子どもでも同じ角度になるとはかぎりません。「うでをのばしきらない」という目安として見てください。</p>

<h2>あそび方</h2>
<ul>
<li><b>さかあがり</b>：「ける！」→「まげる」を長おし → はなす。できたら、すきま・ひじ・時間で100点満点の点が出ます。</li>
<li><b>大ぶりジャンプ</b>：真下をすぎたら「まげる」、もどるときははなす。大きくふれたら「とぶ！」。きょりと着地のしせいで点が出ます。</li>
<li><b>前回り・足かけ回り</b>：20秒で何回まわれるか。下りるときにのばし、上がるときにちぢめます。</li>
<li><b>わざ図かん</b>：できた技がたまります。全部で{len(PC["SK"])}こ。</li>
</ul>
<p>むずかしさは3つです。「やさしい」はゆっくりで、さかあがりにはおてつだいの手がつきます。「むずかしい」は本物と同じ速さで、ヒントが出ません。パソコンでは、スペースキーが「まげる」、エンターキーが左のボタンです。</p>

<h2>なぜ、ちぢむと速く回るの？（実験①）</h2>
<p>回っている物には「回るいきおい」（角運動量）があり、外から回す力がはたらかなければ、ずっと変わりません。</p>
<p><b>回るいきおい ＝ 回りにくさ（慣性モーメント I）× 回る速さ（ω）</b></p>
<p>体をのばすと、重い部分が中心から遠くなり、回りにくさは大きくなります。ちぢめると小さくなります。このページの人形では、のばすと {I_A:.2f} kg·m²、ちぢめると {I_B:.2f} kg·m² です。いきおいが同じなら、回る速さは 1秒に {W_A:.2f} 回から {W_B:.2f} 回へ、<b>{I_A/I_B:.1f} 倍</b>になります（はじめの速さは設定）。</p>
<p>大ぶりジャンプで手をはなしたあとも、同じことが起きています。空中で「まげる」をおすと、本当にくるくる速く回りはじめます。</p>

<h2>どこでまげると、高くふれるの？（実験②）</h2>
<p>ぶら下がった体は、ふりこです。何もしないと、にぎっている所のまさつなどで、だんだん小さくなります。<b>前へふれて真下をすぎるときに、こしをまげて重心を持ち上げる</b>と、きん肉が仕事をして、エネルギーがふえます。速くふれているときほど、重心を持ち上げるのに力がいるので、足されるエネルギーも大きくなります。もどるときにのばしておけば、次にまた持ち上げられます。</p>
<p>反対に、うしろへもどるときにまげると、ふれはばのふえ方は、ずっと小さくなります。実験②で、同じ人形にちがうタイミングでまげさせて、グラフをくらべてみてください。</p>

<h2>重心が棒に近いと、らくに回れる（実験③）</h2>
<p>体の重さは、まとめて<b>重心</b>という1点にかかっていると考えられます。重心が棒の真横にあるとき、体を支えるのに必要な「回す力」は、<b>体の重さ × 棒から重心までのきょり</b>です。きょりが半分になれば、力も半分ですみます。うでをまげて、おなかを棒に近づけるのは、このきょりを短くするためです。</p>
<p>前回りも同じです。文部科学省の手引には、支持回転技は、<b>前半は回転半径を大きくしたり足をふったりしていきおいをつけ、後半はひざやひじを曲げて回転半径を短くすることなどで回転を加速できる</b>、とあります。このゲームでも、そのとおりにボタンをおすと何回も回れて、おしっぱなしや、はなしっぱなしでは、続けて回れません。</p>

<h2>人形の体の重さ</h2>
<p>体の各部の重さは、日本の大学生選手（男子215人・女子80人）の写真をもとに計算した論文の、男子の平均を使いました。</p>
{seg_table()}
<p>この数字は、18〜23歳の選手のものです。子どもは、体のわりに頭が大きいなど、割合がちがいます。人形の動きは「どの子の体」とも同じではありません。</p>

<h2>練習の進め方と、安全</h2>
<p>さかあがりは、いきなりできなくてあたりまえの技です。手引では、<b>いきなり技の練習に入らず、にた動きのやさしい運動を経験する段階をつくる</b>ことが大切だとしています。たとえば、次のような動きです。</p>
<ul>
<li>マット運動の「ゆりかご」や後転で、うしろへ回る感じに慣れる。</li>
<li>鉄棒の足ぬき回りや、おへその下を棒にかけてぶら下がる「ふとんほし」で、さかさになる感じに慣れる。</li>
<li>補助具や、友だち・先生のおてつだいを使って、回るところを先に味わう。</li>
</ul>
<p>安全については、スポーツ庁の授業例に、次のことがあげられています。</p>
<ul>
<li>はじめる前に、<b>友だちとの間</b>や、<b>マットの位置</b>、器具の安全を確かめる。</li>
<li>たがいの<b>服装や髪形</b>に気をつけ、まわりの<b>あぶない物を取りのぞく</b>。</li>
<li>落ちてもいたくないようにマットをしく、補助具をつけるなど、場をくふうする。</li>
</ul>
<p>このゲームの<b>大車輪・宙返りおり・遠くへのジャンプは、画面の中だけの技</b>です。本物の鉄棒では、まねをしないでください。</p>

<h2>使った数字</h2>
{const_table()}

<h2>たしかめクイズ</h2>
<div class="tb-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで、かんたんにしていること</h2>
<ul>
<li>体は、前うで・上うで・胴・頭・もも・すねの、まがらない棒をつないだ形です。左右のうでは1本にまとめ、背中のまるまりや、横へのずれは計算していません。</li>
<li>足（くつ）はすねと一体の重さとして計算し、足首の動きは絵だけです。髪・服のゆれも、体の動きには影響しません。</li>
<li>さかあがりでは、「まげる」をおしていて、おなかと棒が {PC['CATCH']*100:.0f} cm より近づくと、うでとおなかで棒をはさんだとして、棒につながります。棒の上で体を止める力、前回り・足かけ回りで棒につかまる力も、かんたんなばねの力にしています。</li>
<li>着地のあとにふらつきを止めて立つ動きは、一歩ふみ出してこらえる分などをまとめて、足がついている間だけはたらく力にしています。</li>
<li>空中では、「まげる」をおしていない間、着地で体が起きるように、人形が自分で少しのびちぢみします。まわるいきおいは変えられません。</li>
<li>空気のていこう、手のすべり、つかれは入れていません。きん肉の強さは、うまく動く範囲で決めた設定です。</li>
</ul>

<h2>まとめ</h2>
<p>さかあがりは、力まかせの技ではなく、じゅんばんとタイミングの技です。けったいきおいがあるうちにちぢんで、おなかを棒からはなさない。体が起きてからのばす。ゲームでうまくいかないときは、「くらべる」で、おなかと棒のすきまを見てみましょう。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "文部科学省「学校体育実技指導資料第10集 器械運動指導の手引」第3章 技の指導の要点（鉄棒運動は冊子の132〜140ページあたり） " + a("https://www.mext.go.jp/component/a_menu/sports/detail/__icsFiles/afieldfile/2016/01/27/1356131_6.pdf") + " （後方への回転に慣れていないときのつまずき、やさしい運動の段階、ふとんほし、支持回転技の前半と後半の回転半径のこと）",
    "スポーツ庁 小学校中学年「鉄棒運動」の指導と評価の計画の例 " + a("https://www.mext.go.jp/sports/content/20230602-spt_sseisaku02-000022053_22.pdf") + " （友だちとの間隔・マットの位置を確かめる、マットをしく・補助具をつける、前回り下りは体を丸めて鉄棒からはなさない動き、など）",
    "スポーツ庁 小学校高学年「鉄棒運動」の指導と評価の計画の例 " + a("https://www.mext.go.jp/sports/content/20230602-spt_sseisaku02-000022053_32.pdf") + " （逆上がりが苦手な児童への配慮、服装や髪形・危険物・器械の安全に気を配ること）",
    "奥野暢通・堂元一希（2016）大学生の逆上がりの動作についての研究、四天王寺大学紀要 第61号 " + a("https://www.shitennoji.ac.jp/assets/images/research/library/repo/kiyo61/kiyou61-6.pdf") + " （はじめての成功と直前の失敗の比較。被験者Aのひじの角度は、成功で約140度、失敗で160度以上）",
    "阿江通良・湯海鵬・横井孝志（1992）「日本人アスリートの身体部分慣性特性の推定」バイオメカニズム 11 " + a("https://www.jstage.jst.go.jp/article/biomechanisms/11/0/11_KJ00004275252/_article/-char/ja") + " （表2：身体部分の質量比・質量中心比・回転半径比。男子215人・女子80人、18〜23歳）",
    "人形の体重・長さ・きん肉の強さ・鉄棒の高さとかたさ・点数・時間の速さ・20秒の時間制限は、このページで決めた設定（めやす）です。動きの計算は、つながった剛体の運動方程式と、角運動量・エネルギーの式を使っています。",
]

STAGE = r"""
<style>
.panel h2.tb-h{margin:26px 0 8px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.tb-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#fdf1e0;border:1.5px solid #e9b886;border-radius:12px;padding:9px 13px;margin:12px 0 0;font-size:13.5px;line-height:1.6}
.tb-req b{color:#a5432a;font-size:12.5px;white-space:nowrap}
.tb-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px;overflow-wrap:anywhere}
.tb-note{font-size:13px;line-height:1.75;color:var(--ink-2);margin:10px 0 0}
.tb-tabs{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:5px;margin:0 0 8px}
.tb-tabs button,.tb-lv button,.tb-pl button,.tb-lt button{border:1.5px solid var(--line);background:#fff;border-radius:9px;padding:8px 4px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:44px;line-height:1.3;touch-action:manipulation}
.tb-tabs button.on,.tb-lt button.on{background:#33406f;border-color:#33406f;color:#fff}
.tb-stage{position:relative;overflow:hidden;border-radius:12px;background:#8a74a6;-webkit-user-select:none;user-select:none}
#tbMain{display:block;width:100%;height:410px;touch-action:pan-y;cursor:pointer}
.tb-hud{position:absolute;left:8px;top:8px;display:flex;gap:6px;pointer-events:none}
.tb-hud div{background:rgba(38,28,62,.66);color:#fff;border-radius:8px;padding:4px 10px 5px;line-height:1.2;min-width:74px}
.tb-hud small{display:block;font-size:10.5px;font-weight:700;opacity:.9}.tb-hud b{font-size:19px;font-variant-numeric:tabular-nums}
.tb-ov{position:absolute;right:8px;top:8px;display:flex;gap:6px}
.tb-ov button{border:0;width:42px;height:42px;border-radius:50%;background:rgba(38,28,62,.66);color:#fff;font-size:17px;cursor:pointer}
.tb-demo{position:absolute;left:50%;bottom:9px;transform:translateX(-50%);background:rgba(38,28,62,.82);color:#fff;font-size:12.5px;font-weight:800;padding:6px 13px;border-radius:8px;white-space:nowrap;pointer-events:none}
.tb-tip{position:absolute;left:0;right:0;top:62px;text-align:center;font-size:19px;font-weight:900;color:#fff;text-shadow:0 0 5px #3a1e4a,0 2px 3px #3a1e4a,0 0 2px #3a1e4a;pointer-events:none;min-height:1em}
.tb-toast{position:absolute;left:8px;right:8px;bottom:9px;margin:auto;width:fit-content;max-width:calc(100% - 16px);background:#fff6dc;color:#6a3a12;border:2px solid #e0a03c;font-size:12.5px;font-weight:800;padding:5px 11px;border-radius:9px;opacity:0;transform:translateY(12px);transition:.25s;pointer-events:none}
.tb-toast.on{opacity:1;transform:none}
.tb-res{position:absolute;left:8px;right:8px;top:8px;background:#fffbf1;border-left:6px solid #c4442b;border-radius:9px;padding:8px 12px 9px;opacity:0;transform:translateY(-10px);transition:.22s;pointer-events:none;box-shadow:0 5px 16px rgba(50,20,50,.28)}
.tb-res.ok{border-color:#2b8a5f}.tb-res.on{opacity:1;transform:none;pointer-events:auto}
.tb-res h3{margin:0;padding:0;border:0;font-size:15.5px;line-height:1.3;color:var(--ink)}
.tb-res .r{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}.tb-res .r b{font-size:21px;color:#c4442b;line-height:1.2}.tb-res .r i{font-style:normal;font-size:12px;font-weight:800;color:#7a5a20}
.tb-res p{margin:2px 0 0;font-size:12px;line-height:1.5;color:#3b3340}
.tb-res button{border:0;background:none;color:#1f5f95;font:inherit;font-size:12.5px;font-weight:800;text-decoration:underline;padding:9px 4px;margin:-6px 0 -6px auto;cursor:pointer}
.tb-act{display:grid;grid-template-columns:2fr 3fr;gap:9px;margin-top:9px}
.tb-act button{border:0;border-radius:13px;font:inherit;color:#fff;min-height:78px;cursor:pointer;touch-action:none;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent;position:relative;padding:6px 4px}
.tb-act b{display:block;font-size:22px;line-height:1.3;pointer-events:none}.tb-act small{display:block;font-size:11.5px;font-weight:700;opacity:.95;pointer-events:none}
#tbB{background:linear-gradient(#e0694a,#c4442b);box-shadow:0 5px 0 #8c2c1a}#tbA{background:linear-gradient(#4a6cb0,#2f4d8c);box-shadow:0 5px 0 #1c3061}
#tbB:active,#tbB.dm{transform:translateY(4px);box-shadow:0 1px 0 #8c2c1a}#tbA.dn,#tbA.dm{transform:translateY(4px);box-shadow:0 1px 0 #1c3061;background:linear-gradient(#2f4d8c,#27407a)}
.tb-act button.cue{outline:5px solid #ffd34d;outline-offset:1px}.tb-act #tbA.rel{outline:5px dashed #8ce0a8;outline-offset:1px}
.tb-lv{display:flex;gap:6px;align-items:center;margin:15px 0 0}.tb-lv span{font-size:12px;font-weight:800;color:var(--ink-2);white-space:nowrap}.tb-lv button{flex:1}
.tb-lv button.on,.tb-pl button.on{background:#fdf1e0;border-color:#c4442b;color:#9a2f1b}
.tb-how{font-size:13.5px;line-height:1.85;margin:10px 0 0;color:var(--ink)}
.tb-how b{color:#9a2f1b}
#tbCmp{display:block;width:100%;height:270px;border-radius:12px;touch-action:pan-y}
.tb-cv{display:grid;gap:1px;font-size:12.5px;line-height:1.5;margin-top:6px;font-variant-numeric:tabular-nums}
.tb-cp{font-weight:800;font-size:13.5px;margin:6px 0 0;color:#33406f;font-variant-numeric:tabular-nums}
.tb-cc{display:grid;grid-template-columns:44px 1fr 44px auto;gap:7px;align-items:center;margin-top:4px}
.tb-cc input,.tb-sl input{width:100%;height:40px;accent-color:#c4442b;touch-action:pan-y}
.tb-cc button{border:1.5px solid var(--line);background:#fff;border-radius:9px;min-height:44px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;padding:0 8px;color:var(--ink);white-space:nowrap}
.tb-zu{display:grid;grid-template-columns:repeat(auto-fill,minmax(88px,1fr));gap:8px}
.tb-card{border-radius:9px;overflow:hidden;background:#f3efe8;border:1.5px solid #ddd5c8;padding-bottom:7px;min-width:0}
.tb-card.got{background:#fffaf0;border-color:#e0a03c}
.tb-card canvas{display:block;width:100%}.tb-card b,.tb-card small{display:block;padding:0 7px;overflow-wrap:anywhere}.tb-card b{font-size:12.5px;line-height:1.35;margin-top:5px}.tb-card small{font-size:11px;line-height:1.4;color:var(--ink-2);margin-top:2px}
.tb-lt{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:5px;margin-bottom:8px}
.tb-lb canvas{display:block;width:100%;height:250px;border-radius:12px;touch-action:pan-y}
.tb-lb p{font-size:13.5px;line-height:1.8;margin:8px 0 0}.tb-sl label{display:flex;justify-content:space-between;font-size:12.5px;font-weight:800;margin-top:6px}
.tb-pl{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px;margin-top:8px}
#l2o ul{list-style:none;margin:8px 0 0;padding:0;font-size:13px;line-height:1.8}#l2o i{display:inline-block;width:18px;height:5px;margin-right:7px;vertical-align:middle;outline:1px solid rgba(40,30,60,.4)}
.article .seo-refs li{overflow-wrap:anywhere}.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:480px}
.tb-quiz details{border:1px solid var(--line);border-radius:10px;padding:10px 14px;margin:8px 0;background:#fff}.tb-quiz summary{cursor:pointer;font-weight:700}.tb-quiz p{margin:8px 0 2px}
.tb-stage [hidden],.panel [hidden]{display:none!important}
@media (min-width:700px){#tbMain{height:500px}#tbCmp{height:360px}.tb-lb canvas{height:320px}.tb-act button{min-height:84px}.tb-res{right:auto;width:430px}.tb-act b{font-size:25px}.tb-tabs button{font-size:14px}.tb-pl{grid-template-columns:repeat(4,minmax(0,1fr))}.tb-zu{grid-template-columns:repeat(6,minmax(0,1fr))}}
@media (max-width:350px){.tb-act b{font-size:19px}.tb-tabs button{font-size:11.5px}}
@media (prefers-reduced-motion:reduce){.tb-res,.tb-toast{transition:none}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <div class="tb-tabs" role="group" aria-label="わざをえらぶ">
      <button type="button" data-m="saka">さか<br>あがり</button><button type="button" data-m="swing">大ぶり<br>ジャンプ</button><button type="button" data-m="mae">前回り</button><button type="button" data-m="ashi">足かけ<br>回り</button>
    </div>
    <div class="tb-stage">
      <canvas id="tbMain" role="img" aria-label="夕方の校庭の鉄棒。関節のある人形が、ボタンに合わせて体をまげのばしして動きます"></canvas>
      <div class="tb-hud"><div><small id="tbHla"></small><b id="tbHa"></b></div><div><small id="tbHlb"></small><b id="tbHb"></b></div></div>
      <div class="tb-ov"><button type="button" id="tbSnd" aria-label="音を出す" aria-pressed="false">🔇</button><button type="button" id="tbPau" aria-label="とめる・うごかす" aria-pressed="false">⏸</button></div>
      <div class="tb-tip" id="tbTip" aria-hidden="true"></div>
      <div class="tb-toast" id="tbToast" role="status"></div>
      <div class="tb-demo" id="tbDemo">おてほん中｜下のボタンで スタート</div>
      <div class="tb-res" id="tbRes" aria-live="polite"><h3 id="tbResT"></h3><div class="r"><b id="tbResB"></b><i id="tbResN"></i><button type="button" id="tbResX">▼ くわしく</button></div><p id="tbResS"></p></div>
    </div>
    <div class="tb-act"><button type="button" id="tbB"><b></b><small></small></button><button type="button" id="tbA"><b>まげる</b><small>長おし。はなすと のばす</small></button></div>
    <p class="tb-how" id="tbHow"></p>
    <div class="tb-lv" role="group" aria-label="むずかしさ"><span>むずかしさ</span><button type="button" data-lv="e">やさしい</button><button type="button" data-lv="n">ふつう</button><button type="button" data-lv="h">むずかしい</button></div>

    <div id="tbCmpBox">
      <h2 class="tb-h">くらべる：おてほん（青）と あなた</h2>
      <canvas id="tbCmp" role="img" aria-label="おてほんの動きと、さいごに遊んだ自分の動きを、けった時からそろえて重ねた絵"></canvas>
      <p class="tb-cp" id="tbCp"></p>
      <div class="tb-cv"><span id="tbCm"></span><span id="tbCy"></span></div>
      <div class="tb-cc"><button type="button" id="tbC0" aria-label="1コマもどす">◀</button><input type="range" id="tbCr" min="0" value="0" aria-label="コマ"><button type="button" id="tbC1" aria-label="1コマすすめる">▶</button><button type="button" id="tbCk">⏸ とめる</button></div>
    </div>

    <div id="tbZuBox"><h2 class="tb-h">わざ図かん <span id="tbZn"></span></h2><div class="tb-zu" id="tbZu"></div></div>

    <h2 class="tb-h">実験：なぜ、そうなるの？</h2>
    <div id="tbLab">
      <div class="tb-lt" role="group" aria-label="実験をえらぶ"><button type="button" data-lab="0">① ちぢむと<br>速く回る</button><button type="button" data-lab="1">② どこで<br>まげる？</button><button type="button" data-lab="2">③ 棒に近いと<br>らく</button></div>
      <div class="tb-lb" id="lab0"><canvas id="lb1" role="img" aria-label="空中で回る人形と、回りにくさ・速さ・いきおいの棒グラフ"></canvas><div class="tb-sl"><label for="l1s"><span>のばす</span><span>ちぢめる</span></label><input type="range" id="l1s" min="0" max="100" value="0"></div><p id="l1o"></p></div>
      <div class="tb-lb" id="lab1" hidden><canvas id="lb2" role="img" aria-label="ふりこのようにゆれる人形と、エネルギーのグラフ"></canvas><div class="tb-pl"><button type="button" data-pl="0">まげない</button><button type="button" data-pl="1">前へふれて、真下をすぎたら</button><button type="button" data-pl="2">うしろへ もどるとき</button><button type="button" data-pl="3">真下にくる前だけ</button></div><p>同じ人形が、まげる場所だけを変えて16秒こぎます。ボタンをおすと、線が重なっていきます。</p><div id="l2o"></div></div>
      <div class="tb-lb" id="lab2" hidden><canvas id="lb3" role="img" aria-label="重心と棒の横のきょりと、体の重さの矢印"></canvas><div class="tb-sl"><label for="l3s"><span>うでをのばす</span><span>うでをまげて近づく</span></label><input type="range" id="l3s" min="0" max="100" value="10"></div><p id="l3o"></p></div>
    </div>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で記録をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
(() => {
  'use strict';
  const PC = __PC__;
//PHYS
// ---------- 物理（絵とは切りはなしてある）：8つの部分をつないだ人形。関節は式の中でつながっているので、はなれない ----------
const P = (() => {
  const D = Math.PI / 180, NL = 8, N = 10, DT = 1 / 1200;
  const Mb = PC.M, L = PC.L, Q = PC.Q, g = PC.G;
  // 点の重さ（体重に対する割合）と、根もと（手）からの道すじ：[重さ, {部分:長さ}]
  const lf = L.fore, lu = L.upper, lt = L.trunk, lh = L.thigh, ls = L.shank;
  const pts = [
    [Q.hand * 2, {}], [Q.fore * 2, { 0: lf * (1 - PC.C.fore) }], [Q.upper * 2, { 0: lf, 1: lu * (1 - PC.C.upper) }],
    [Q.trunk, { 0: lf, 1: lu, 2: lt * PC.C.trunk }], [Q.head, { 0: lf, 1: lu, 7: -L.headc }],
    [Q.thigh, { 0: lf, 1: lu, 2: lt, 3: lh * PC.C.thigh }], [Q.shank, { 0: lf, 1: lu, 2: lt, 3: lh, 4: ls * PC.C.shank }], [Q.foot, { 0: lf, 1: lu, 2: lt, 3: lh, 4: ls + .02 }],
    [Q.thigh, { 0: lf, 1: lu, 2: lt, 5: lh * PC.C.thigh }], [Q.shank, { 0: lf, 1: lu, 2: lt, 5: lh, 6: ls * PC.C.shank }], [Q.foot, { 0: lf, 1: lu, 2: lt, 5: lh, 6: ls + .02 }],
  ].map(([m, c]) => { const v = new Float64Array(NL); for (const k in c) v[k] = c[k]; return { m: m * Mb, c: v }; });
  const MT = pts.reduce((a, p) => a + p.m, 0);
  const A = [], B = new Float64Array(NL), I0 = new Float64Array(NL);
  for (let j = 0; j < NL; j++) { A.push(new Float64Array(NL)); for (const p of pts) { B[j] += p.m * p.c[j]; for (let k = 0; k < NL; k++) A[j][k] += p.m * p.c[j] * p.c[k]; } }
  const R = PC.R; I0[0] = 2 * Q.fore * Mb * (R.fore * lf) ** 2; I0[1] = 2 * Q.upper * Mb * (R.upper * lu) ** 2; I0[2] = Q.trunk * Mb * (R.trunk * lt) ** 2;
  I0[3] = I0[5] = Q.thigh * Mb * (R.thigh * lh) ** 2; I0[4] = I0[6] = Q.shank * Mb * (R.shank * ls) ** 2 + Q.foot * Mb * .05 ** 2; I0[7] = Q.head * Mb * L.headr ** 2 * .5;
  const C = (o) => { const v = new Float64Array(NL); for (const k in o) v[k] = o[k]; return v; };
  const PT = {
    hand: C({}), elbow: C({ 0: lf }), sho: C({ 0: lf, 1: lu }), hip: C({ 0: lf, 1: lu, 2: lt }), head: C({ 0: lf, 1: lu, 7: -L.headc }), top: C({ 0: lf, 1: lu, 7: -L.headc - L.headr }),
    kneeA: C({ 0: lf, 1: lu, 2: lt, 3: lh }), ankA: C({ 0: lf, 1: lu, 2: lt, 3: lh, 4: ls }), kneeB: C({ 0: lf, 1: lu, 2: lt, 5: lh }), ankB: C({ 0: lf, 1: lu, 2: lt, 5: lh, 6: ls }),
  };
  // 関節：[a, b, しるし, 下限, 上限]  角度 q = しるし*(θb-θa)
  const J = { el: [1, 0, 1, 0, 145], sh: [1, 2, 1, -25, 215], hiA: [2, 3, 1, -25, 135], knA: [3, 4, -1, 0, 140], hiB: [2, 5, 1, -25, 135], knB: [5, 6, -1, 0, 140], ne: [2, 7, -1, -30, 50] };
  const JN = Object.keys(J);
  const mat = new Float64Array(N * N), rhs = new Float64Array(N), Fq = new Float64Array(N), sn = new Float64Array(NL), cs = new Float64Array(NL);

  function make(o) {
    return Object.assign({ px: 0, py: 1, vx: 0, vy: 0, th: new Float64Array(NL), w: new Float64Array(NL), bar: { x: 0, y: 1, ox: 0, oy: 1, vx: 0, vy: 0 }, grip: true, hold: null, t: 0,
      tgt: {}, str: {}, balance: 0, side: [0, 0, 0], foot: { A: null, B: null }, work: 0, fbar: 0, fx: 0, fy: 0, ground: true, load: 0, hitB: 0, assist: 0, fr: PC.FR }, o);
  }
  function setJ(S, th2, q) { const t = S.th; t[2] = th2 * D; t[1] = t[2] - q.sh * D; t[0] = t[1] + q.el * D; t[3] = t[2] + q.hiA * D; t[4] = t[3] - q.knA * D; t[5] = t[2] + q.hiB * D; t[6] = t[5] - q.knB * D; t[7] = t[2] - (q.ne || 0) * D; }
  const jq = (S, n) => { const j = J[n]; return j[2] * (S.th[j[1]] - S.th[j[0]]); };
  function pt(S, c) { let x = S.px, y = S.py; for (let j = 0; j < NL; j++) if (c[j]) { x += c[j] * Math.sin(S.th[j]); y -= c[j] * Math.cos(S.th[j]); } return [x, y]; }
  function vel(S, c) { let x = S.vx, y = S.vy; for (let j = 0; j < NL; j++) if (c[j]) { x += c[j] * Math.cos(S.th[j]) * S.w[j]; y += c[j] * Math.sin(S.th[j]) * S.w[j]; } return [x, y]; }
  function com(S) { let x = 0, y = 0, vx = 0, vy = 0; for (const p of pts) { const a = pt(S, p.c), v = vel(S, p.c); x += p.m * a[0]; y += p.m * a[1]; vx += p.m * v[0]; vy += p.m * v[1]; } return { x: x / MT, y: y / MT, vx: vx / MT, vy: vy / MT }; }
  // 点(ox,oy)のまわりの慣性モーメント I と 角運動量 H
  function spin(S, ox, oy, ovx = 0, ovy = 0) { let I = 0, H = 0; for (const p of pts) { const a = pt(S, p.c), v = vel(S, p.c), x = a[0] - ox, y = a[1] - oy; I += p.m * (x * x + y * y); H += p.m * (x * (v[1] - ovy) - y * (v[0] - ovx)); } for (let j = 0; j < NL; j++) { I += I0[j]; H += I0[j] * S.w[j]; } return { I, H, w: H / I }; }
  function energy(S) { let k = 0, u = 0; for (const p of pts) { const a = pt(S, p.c), v = vel(S, p.c); k += .5 * p.m * (v[0] * v[0] + v[1] * v[1]); u += p.m * g * a[1]; } for (let j = 0; j < NL; j++) k += .5 * I0[j] * S.w[j] * S.w[j]; const b = S.bar; const e = S.grip || S.hold ? .5 * PC.KB * ((b.x - b.ox) ** 2 + (b.y - b.oy) ** 2) : 0; return { k, u, e, all: k + u + e }; }
  function force(c, fx, fy) { Fq[8] += fx; Fq[9] += fy; for (let j = 0; j < NL; j++) if (c[j]) Fq[j] += c[j] * (cs[j] * fx + sn[j] * fy); }
  const tmpc = new Float64Array(NL);
  function segContact(S, i, base, link, len, rad) { // 棒（丸）と、体の部分のおもて側
    const b = S.bar, a = pt(S, base), ux = sn[link], uy = -cs[link], rx = b.x - a[0], ry = b.y - a[1], s = rx * ux + ry * uy, d = rx * cs[link] + ry * sn[link], r = rad + PC.RB;
    if (s < 0 || s > len) { S.side[i] = 0; return 0; }
    if (!S.side[i]) { if (d > r * .5) S.side[i] = 1; else if (d < 0) S.side[i] = -1; else S.side[i] = 1; }
    if (S.side[i] < 0) return 0;
    const pen = r - d; if (pen <= 0) return 0;
    tmpc.set(base); tmpc[link] += s; const v = vel(S, tmpc), vn = (v[0] - b.vx) * cs[link] + (v[1] - b.vy) * sn[link];
    let f = Math.max(0, Math.min(2500, PC.KC * pen + PC.DC * vn));
    const vt = (v[0] - b.vx) * ux + (v[1] - b.vy) * uy, ft = -Math.max(-1, Math.min(1, vt / .1)) * PC.MU * f;
    const fx = -f * cs[link] + ft * ux, fy = -f * sn[link] + ft * uy; force(tmpc, fx, fy); S.bfx -= fx; S.bfy -= fy; return f;
  }
  function groundPt(S, c, rad, key, mu) {
    const a = pt(S, c), pen = rad - a[1]; if (pen <= 0) { if (key) S.foot[key] = null; return 0; }
    const v = vel(S, c); let f = Math.max(0, Math.min(3000, PC.KG * pen - PC.DG * v[1])), fx;
    if (key) { let an = S.foot[key]; if (an === null || an === undefined) an = S.foot[key] = a[0]; fx = -PC.KG * .6 * (a[0] - an) - PC.DG * v[0]; const m = mu * f; if (Math.abs(fx) > m) { fx = Math.sign(fx) * m; S.foot[key] = a[0] + fx / (PC.KG * .6); } }
    else fx = -Math.max(-1, Math.min(1, v[0] / .1)) * mu * f;
    force(c, fx, f); return f;
  }
  function step(S) {
    const th = S.th, w = S.w, b = S.bar;
    for (let j = 0; j < NL; j++) { sn[j] = Math.sin(th[j]); cs[j] = Math.cos(th[j]); }
    Fq.fill(0); S.bfx = 0; S.bfy = 0; mat.fill(0);
    let gx = 0, gy = 0;
    // 重力・遠心力
    for (let j = 0; j < NL; j++) {
      Fq[j] -= B[j] * sn[j] * g;
      for (let k = 0; k < NL; k++) { if (!A[j][k]) continue; const c = cs[j] * cs[k] + sn[j] * sn[k], s = sn[j] * cs[k] - cs[j] * sn[k]; mat[j * N + k] = A[j][k] * c; Fq[j] -= A[j][k] * s * w[k] * w[k]; }
      mat[j * N + j] += I0[j]; mat[j * N + 8] = mat[8 * N + j] = B[j] * cs[j]; mat[j * N + 9] = mat[9 * N + j] = B[j] * sn[j];
      gx += B[j] * sn[j] * w[j] * w[j]; gy -= B[j] * cs[j] * w[j] * w[j];
    }
    Fq[8] += gx; Fq[9] += gy - MT * g; mat[8 * N + 8] = MT; mat[9 * N + 9] = MT;
    // きん肉（めざす角度へ向かう力。強さに上限あり）と、関節のうごくはんい
    let pw = 0;
    for (const n of JN) {
      const j = J[n], a = j[0], c = j[1], sg = j[2], q = sg * (th[c] - th[a]), qd = sg * (w[c] - w[a]), lim = PC.T[n], mx = lim[0] * (S.str[n] === undefined ? 1 : S.str[n]);
      let tq = 0, kd = lim[2] * (S.damp || 1);
      const tg = S.tgt[n]; if (tg !== undefined) tq = Math.max(-mx, Math.min(mx, lim[1] * (tg * D - q))); if (mx < lim[0]) kd *= .25 + .75 * mx / lim[0];
      const lo = j[3] * D, hi = j[4] * D; if (q < lo) { tq += PC.KJ * (lo - q); kd += PC.DJ; } else if (q > hi) { tq += PC.KJ * (hi - q); kd += PC.DJ; }
      pw += (tq - kd * qd) * qd;
      const T = sg * (tq - 0) - kd * (w[c] - w[a]); Fq[c] += T; Fq[a] -= T; const di = kd * DT; mat[c * N + c] += di; mat[a * N + a] += di; mat[a * N + c] -= di; mat[c * N + a] -= di;
    }
    S.work += pw * DT;
    // 手と棒
    S.gx = 0; S.gy = 0;
    if (S.grip) { let fx = PC.KH * (b.x - S.px) + PC.DH * (b.vx - S.vx), fy = PC.KH * (b.y - S.py) + PC.DH * (b.vy - S.vy); Fq[8] += fx; Fq[9] += fy; S.bfx -= fx; S.bfy -= fy; S.gx = fx; S.gy = fy;
      Fq[0] -= S.fr * w[0]; mat[0] += S.fr * DT; }
    // ひざのうら・おなかの下を棒にかけている所
    if (S.hold) { const h = S.hold, l = h.link, a = pt(S, h.c), v = vel(S, h.c), o = h.off; a[0] += o * cs[l]; a[1] += o * sn[l]; v[0] -= o * sn[l] * w[l]; v[1] += o * cs[l] * w[l];
      const kk = PC.KH * h.k, dd = PC.DH * h.k; let fx = kk * (b.x - a[0]) + dd * (b.vx - v[0]), fy = kk * (b.y - a[1]) + dd * (b.vy - v[1]); const m = Math.hypot(fx, fy); if (m > h.max) { fx *= h.max / m; fy *= h.max / m; }
      force(h.c, fx, fy); Fq[l] += o * (-sn[l] * fx + cs[l] * fy); S.bfx -= fx; S.bfy -= fy; S.hx = fx; S.hy = fy; S.hf = m; Fq[l] -= S.fr * w[l]; mat[l * N + l] += S.fr * DT; }
    S.touch = 0;
    if (!S.nobar && (S.grip) && !S.hold) { S.touch += segContact(S, 0, PT.sho, 2, lt + .02, L.rt); S.touch += segContact(S, 1, PT.hip, 3, lh * .8, L.rh); S.touch += segContact(S, 2, PT.hip, 5, lh * .8, L.rh); }
    // 地面
    let fa = 0, fb = 0, hit = 0;
    if (S.ground) { fa = groundPt(S, PT.ankA, L.ank, 'A', PC.MUG); fb = groundPt(S, PT.ankB, L.ank, 'B', PC.MUG); hit += groundPt(S, PT.hip, L.rt, null, .7); hit += groundPt(S, PT.kneeA, .05, null, .7); hit += groundPt(S, PT.kneeB, .05, null, .7); hit += groundPt(S, PT.sho, .07, null, .7); hit += groundPt(S, PT.head, L.headr, null, .5);
      // 着地のあと、ふらつきを止めて立つ力（足がついている間だけ。上限あり）
      if (S.stand && fa + fb > 20) { const c = com(S), ax = (pt(S, PT.ankA)[0] + pt(S, PT.ankB)[0]) / 2, m = PC.STANDF * S.stand, f = Math.max(-m, Math.min(m, 1400 * (ax + .03 - c.x) - 260 * c.vx)); force(PT.sho, f * .5, 0); force(PT.hip, f * .5, 0); S.th2w = 1; const e = ((th[2] - 0) / D % 360 + 540) % 360 - 180, q = Math.max(-150, Math.min(150, -600 * (e - (S.lean0 || 0)) * D)); Fq[2] += (q - 38 * w[2]) * S.stand; }
      if (S.sit && hit > 20) { const e = (th[2] / D % 360 + 540) % 360 - 180; Fq[2] += Math.max(-45, Math.min(45, -160 * (e - 24) * D)) - 9 * w[2]; }
      if (S.handG && !S.grip) hit += groundPt(S, PT.hand, .03, null, .7);
    }
    S.fa = fa; S.fb = fb; S.hitF = hit;
    // おてつだい（こしを下からおす手）
    if (S.assist) { force(PT.hip, S.assist * (b.x - pt(S, PT.hip)[0]) * 1.5, S.assist); }
    if (S.wrist) { const q = Math.max(-S.wrist, Math.min(S.wrist, S.wk * S.we - 1.5 * w[0])); Fq[0] += q; }
    if (S.sup) { const q = Math.max(-PC.SUP, Math.min(PC.SUP, PC.SUP * 3 * (S.sup * D - th[2]))); Fq[2] += q - 9 * w[2]; mat[2 * N + 2] += 9 * DT; } // 手とおなかの2か所で棒をおさえて、体をささえる力
    if (S.ext) force(S.ext.c, S.ext.x, S.ext.y);
    solve();
    for (let j = 0; j < NL; j++) { w[j] += rhs[j] * DT; if (w[j] > 45) w[j] = 45; else if (w[j] < -45) w[j] = -45; th[j] += w[j] * DT; }
    S.vx += rhs[8] * DT; S.vy += rhs[9] * DT; S.px += S.vx * DT; S.py += S.vy * DT;
    // 棒のしなり（棒のまん中を、ばねにつないだ重りとして計算）
    b.vx += (S.bfx - PC.KB * (b.x - b.ox) - PC.DB * b.vx) / PC.MBAR * DT; b.vy += (S.bfy - PC.KB * (b.y - b.oy) - PC.DB * b.vy) / PC.MBAR * DT; b.x += b.vx * DT; b.y += b.vy * DT;
    S.t += DT;
  }
  function solve() { // 対称な行列をとく（コレスキー分解）
    for (let i = 0; i < N; i++) { rhs[i] = Fq[i]; for (let j = 0; j <= i; j++) { let s = mat[i * N + j]; for (let k = 0; k < j; k++) s -= mat[i * N + k] * mat[j * N + k]; mat[i * N + j] = i === j ? Math.sqrt(s > 1e-9 ? s : 1e-9) : s / mat[j * N + j]; } }
    for (let i = 0; i < N; i++) { let s = rhs[i]; for (let k = 0; k < i; k++) s -= mat[i * N + k] * rhs[k]; rhs[i] = s / mat[i * N + i]; }
    for (let i = N - 1; i >= 0; i--) { let s = rhs[i]; for (let k = i + 1; k < N; k++) s -= mat[k * N + i] * rhs[k]; rhs[i] = s / mat[i * N + i]; }
  }
  const holdPt = (S, h) => { const a = pt(S, h.c), t = S.th[h.link]; return [a[0] + h.off * Math.cos(t), a[1] + h.off * Math.sin(t)]; };
  return { holdPt, D, DT, NL, PT, J, JN, MT, pts, make, setJ, jq, pt, vel, com, spin, energy, step, C };
})();
//END

//GAME
// ---------- 遊びの進行（絵とは切りはなしてある）：ボタン→めざす角度を変えるだけ。体の動きは P.step がきめる ----------
const HIP = { c: P.PT.hip, link: 2, off: PC.L.rt + PC.RB, k: .5, max: 1500 }, KNEE = { c: P.PT.kneeA, link: 3, off: -.045, k: .5, max: 2200 };
function Act(mode, o) {
  o = Object.assign({ str: 1, assist: 0, hb: mode === 'swing' ? PC.HB2 : PC.HB1, amp: PC.AMP0, phase: 0 }, o || {});
  const D = P.D, S = P.make({ py: o.hb }), X = PC.POSE[mode], b = S.bar; b.y = b.oy = o.hb; S.wrist = 0; S.sup = 0; S.fr = o.fr || PC.FR;
  const E = { S, mode, o, ph: 'ready', bend: false, t: 0, tr: 0, ev: [], got: new Set(), n: 0, turn: 0, amp: 0, ampMax: 0, best: 0, res: null, rec: [], stand: 0, eMax: 0, still: 0, dMin: 9, elAt: null, kick: null, land: null, tuckHang: 0, hist: [], air: 0, spinAir: 0, still0: 0, lastTurn: 0 };
  const set = q => Object.assign(S.tgt, q), T = () => S.th[2] / D;
  const say = (k, d) => E.ev.push([k, d]), give = k => { if (!E.got.has(k)) { E.got.add(k); say('skill', k); } };
  for (const n of P.JN) S.str[n] = n === 'ne' ? 1 : o.str;
  if (mode === 'saka') {
    const q = { el: X.e0, sh: 0, hiA: -20, knA: 25, hiB: X.hb0, knB: X.kb0, ne: 0 }; let lo = 20, hi = 170;
    for (let i = 0; i < 40; i++) { const m = (lo + hi) / 2; q.sh = m; P.setJ(S, X.t0, q); if (P.pt(S, P.PT.ankB)[1] > PC.L.ank - .002) hi = m; else lo = m; }
    P.setJ(S, X.t0, q); set(q);
  } else if (mode === 'swing') { P.setJ(S, o.amp * -1, X.off); set(X.off); E.ph = 'go'; }
  else { const q = X.start; P.setJ(S, X.t0, q); set(q); S.hold = mode === 'ashi' ? KNEE : HIP; const a = P.holdPt(S, S.hold); /* 手とかける所が同じ棒に来るように、うでの角度をあわせる */ fitArms(q, X.t0); set(q); E.on = fitArms(Object.assign({}, X.on), 200); E.off = fitArms(Object.assign({}, X.off), 200); fitArms(q, X.t0); }
  function fitArms(q, t0) { let bs = 9, bq = null; for (let e = 0; e <= 140; e += 2) for (let s = 60; s <= 215; s += 2) { q.el = e; q.sh = s; S.px = 0; S.py = o.hb; P.setJ(S, t0, q); const a = P.holdPt(S, S.hold), d = Math.hypot(a[0], a[1] - o.hb) + e * .0002; if (d < bs) { bs = d; bq = [e, s]; } } q.el = bq[0]; q.sh = bq[1]; P.setJ(S, t0, q); return q; }
  const T00 = T(); let lastPhi = null, phiSum = 0;

  function act() {
    if (E.res) return;
    if (mode === 'saka') { if (E.ph === 'ready') { E.ph = 'kick'; E.tr = 0; E.kick = P.jq(S, 'hiA') / D; say('kick'); } }
    else if (mode === 'swing') { if (E.ph === 'go') { E.ph = 'push'; E.tr = 0; say('jump'); } }
    else if (E.ph === 'ready') { E.ph = 'go'; E.tr = 0; S.sup = 0; const c = P.com(S), s = mode === 'mae' ? 1 : -1; S.push = { t: .22, f: X.push * s }; say('start'); }
    else if (E.ph === 'go') drop();
  }
  function drop() { S.hold = null; S.sup = 0; S.wrist = 0; E.ph = 'drop'; E.tr = 0; say('drop'); }
  function finish(ok, why) { if (E.res) return; const c = P.com(S); E.res = Object.assign({ ok, why, turns: E.n, amp: E.ampMax, t: E.t }, E.land || {}); say('end', E.res); }

  function control() {
    const t = E.tr, bend = E.bend && !(o.wait && E.ph === 'kick' && t < o.wait);
    if (mode === 'saka' && E.ph !== 'drop' && E.ph !== 'back') {
      const TT = T();
      if (E.ph === 'ready') { const a = Math.sin((E.t + o.phase) * Math.PI * 2 / PC.SWAY); set({ hiA: -13 + 11 * a, knA: 27 - 7 * a }); return; }
      if (E.ph === 'top') { if (t > 1.1) finish(true, 'ok'); set({ hiA: 8, hiB: 14, knA: 4, knB: 4, sh: 178, el: 6, ne: -8 }); return; }
      if (!E.bent && !bend) set({ hiA: X.ha, knA: 5, hiB: X.kb, knB: 0, sh: X.sk, el: X.ek, ne: 20 });
      else if (bend) { E.bent = true; set({ hiA: X.hp, knA: X.kp, hiB: X.hp, knB: X.kp, sh: X.sp, el: X.ep, ne: 30 }); }
      else set({ hiA: X.hx, knA: 0, hiB: X.hx, knB: 0, sh: X.sx, el: 8, ne: -10 });
      const a = P.holdPt(S, HIP), d = Math.hypot(a[0] - b.x, a[1] - b.y); if (TT > 60) { if (d < E.dMin) { E.dMin = d; } E.turn = Math.max(E.turn, TT); }
      if (TT > 90 && E.elAt === null) { E.elAt = 180 - P.jq(S, 'el') / D; }
      if (TT > 150 && E.dInv === undefined) { E.dInv = d; }
      if (bend && !S.hold && TT > 60 && d < PC.CATCH) { S.hold = HIP; E.ph = 'on'; say('on'); }
      if (S.hold && !bend && TT < 200) { S.hold = null; E.slip = true; }
      const c = P.com(S);
      S.sup = 0; if (S.hold && !bend && TT > 262 && c.y > b.y - .02) S.sup = 348;
      if (S.hold && TT > 300 && c.y > b.y + .05 && Math.abs(S.w[2]) < 2.5 && !bend) { E.stand += P.DT; if (E.stand > .3) { E.ph = 'top'; S.sup = 350; E.tr = 0; say('top'); give('saka'); if (E.elAt < 145) give('sakaB'); E.topT = E.t; } } else E.stand = 0;
      if (S.hold && Math.hypot(S.w[2], 0) < 3.5 && TT > 150 && TT < 300) { E.tuckHang += P.DT; if (E.tuckHang > 2) give('futon'); }
      if (!S.hold && t > .75 && TT < 100 || t > 9) { E.ph = 'back'; E.tr = 0; say('miss'); }
      return;
    }
    if (E.ph === 'back') { set({ hiA: 12, knA: 14, hiB: 10, knB: 14, sh: 105, el: 20, ne: 0 }); S.hold = null; S.sup = 0; if (t > 1.1) finish(false, whySaka()); return; }
    if (mode === 'swing' && E.ph === 'go') {
      set(bend ? X.on : X.off); const c = P.com(S), phi = Math.atan2(c.x - b.x, b.y - c.y) / D, dir = c.vx * Math.cos(phi * D) + c.vy * Math.sin(phi * D);
      if (lastPhi !== null) { let dp = phi - lastPhi; if (dp > 180) dp -= 360; if (dp < -180) dp += 360; phiSum += dp; E.rate = (E.rate || 0) * .97 + dp / P.DT * .03; } else phiSum = phi; lastPhi = phi; E.phi = phiSum; E.dir = dir;
      if (E.pd !== undefined && Math.sign(E.pd) !== Math.sign(dir)) { E.amp = Math.abs(phiSum); E.swings = (E.swings || 0) + 1; say('peak', E.amp); if (E.amp >= 45) give('furi'); if (E.amp >= 80) give('yoko'); } E.pd = dir; E.ampMax = Math.max(E.ampMax, Math.abs(phiSum));
      if (Math.abs(phiSum) > 330) give('dai'); if (E.t > PC.LIMS) act(); return;
    }
    if (E.ph === 'push') { set(X.push); if (t >= X.pt) { const c = P.com(S); S.grip = false; E.ph = 'air'; E.tr = 0; E.rel = { x: c.x, y: c.y, vx: c.vx, vy: c.vy }; E.t0air = T(); say('air'); } return; }
    if (mode === 'swing' && E.ph === 'air') {
      if (bend || o.sense === 0) set(bend ? X.tuck : X.air);
      else { // 着地のときに体が起きているように、体をのばす／ちぢめるを選ぶ（まわるいきおいH は変えられない。I だけが変わる）
        const c = P.com(S), tau = (c.vy + Math.sqrt(Math.max(.01, c.vy * c.vy + 2 * PC.G * Math.max(.02, c.y - .5)))) / PC.G;
        if (tau < .13) set(X.air); else { const q = P.spin(S, c.x, c.y, c.vx, c.vy), le = ((T() + 540) % 360 + 360) % 360 - 180; let need = -le + 4; if (q.H > 0 && need < -150) need += 360; const I = q.H / (need * D / tau || 1e-6), u = I <= 0 ? (q.H * need < 0 ? 0 : 1) : Math.max(0, Math.min(1, (3.2 - I) / 2)); E.u = u;
          const mix = (a, b) => a + (b - a) * u; set({ el: mix(4, 60), sh: mix(4, 120), hiA: mix(4, 118), hiB: mix(-2, 116), knA: mix(4, 120), knB: mix(4, 120), ne: mix(0, 30) }); }
      }
      E.spinAir = T() - E.t0air; if (S.fa + S.fb + S.hitF > 60) touch(); if (t > 6) finish(false, 'lost'); return;
    }
    if ((mode === 'mae' || mode === 'ashi') && E.ph === 'ready') return;
    if ((mode === 'mae' || mode === 'ashi') && E.ph === 'go') {
      if (S.push) { S.push.t -= P.DT; if (S.push.t <= 0) { S.push = null; S.ext = null; } else S.ext = { c: P.PT.sho, x: S.push.f, y: 0 }; }
      set(bend ? E.on : E.off); const dir = mode === 'mae' ? -1 : 1, c = P.com(S), phi = Math.atan2(c.x - b.x, b.y - c.y) / D;
      if (lastPhi !== null) { let dp = phi - lastPhi; if (dp > 180) dp -= 360; if (dp < -180) dp += 360; phiSum += dp * dir; E.rate = (E.rate || 0) * .97 + dp * dir / P.DT * .03; } lastPhi = phi; E.phi = phi; E.prog = phiSum;
      if (phiSum > E.best) E.best = phiSum; const n = Math.floor((phiSum + 12) / 360); if (n > E.n) { E.n = n; E.lastTurn = E.t; say('turn', n); const k = mode === 'mae' ? 'mawa' : 'ashi'; give(k + '1'); if (n >= 3) give(k + '3'); if (n >= 10) give(k + '10'); }
      E.dir = (c.vx * Math.cos(phi * D) + c.vy * Math.sin(phi * D)) * dir; E.dph = phi * dir;
      if (phiSum > E.still0 + 5 || Math.abs(phi) > 45) { E.still = 0; E.still0 = Math.max(E.still0, phiSum); } else E.still += P.DT;
      if (E.still > 3.2 || E.t - E.lastTurn > 22) { E.why = 'stop'; drop(); } if (E.t > PC.LIM) { E.why = 'time'; finish(true, 'time'); } return;
    }
    if (E.ph === 'drop') { set({ hiA: 48, hiB: 42, knA: 22, knB: 22, sh: 60, el: 6, ne: 5 }); if (t > .12 && S.fa + S.fb > 40) { S.grip = false; touch(); } if (t > 1.6) { S.grip = false; if (S.hitF + S.fa + S.fb > 30) touch(); } return; }
    if (E.ph === 'land') {
      const L = E.land; L.hit = S.hitF > 40 ? (L.hit || 0) + P.DT : 0; if (L.hit > .06) L.sit = true;
      if (!L.sit && !L.ok) L.sit = true;
      if (L.sit) { S.stand = null; S.sit = true; S.damp = 3; set({ hiA: 88, hiB: 80, knA: 62, knB: 55, sh: 60, el: 14, ne: 10 }); }
      else { S.damp = 7; for (const n of ['hiA', 'hiB', 'knA', 'knB']) S.str[n] = 2.2; const u = Math.min(1, Math.max(0, (t - .35) / .95)), v = u * u * (3 - 2 * u); S.stand = Math.min(1, t / .04); S.lean0 = -22 * (1 - v) - 1; set({ hiA: 72 - 68 * v, hiB: 66 - 62 * v, knA: 88 - 84 * v, knB: 84 - 80 * v, sh: 95 + 78 * v, el: 12, ne: 0 }); }
      if (t > 1.7) { const c = P.com(S), up = !L.sit && c.y > .52; L.up = up; L.dbg = c.y.toFixed(2) + ',' + T().toFixed(0) + 'le' + L.le.toFixed(0); score(); finish(true); }
    }
  }
  function touch() { const c = P.com(S), ax = (P.pt(S, P.PT.ankA)[0] + P.pt(S, P.PT.ankB)[0]) / 2, bal = c.x - ax + c.vx * Math.sqrt(Math.max(.2, c.y) / PC.G); E.ph = 'land'; E.tr = 0; E.land = { dist: ax - b.ox, bal, vy: c.vy, vx: c.vx, lean: T() % 360, sit: false, spin: E.spinAir, feet: S.fa + S.fb > S.hitF }; { const L = E.land, le = ((L.lean + 540) % 360) - 180; L.le = le; L.ok = L.feet && Math.abs(bal) < PC.STEP && le > -75 && le < 62; } say('touch', { x: ax, v: Math.hypot(c.vx, c.vy) }); }
  function score() {
    const L = E.land, d = Math.abs(L.dist), k = L.up ? 1 : .4, off = Math.min(1, Math.abs(L.bal) / PC.STEP);
    if (mode === 'swing') { L.pD = Math.round(d * 100); L.pP = Math.round((L.up ? 100 : 20) * (1 - .6 * off)); L.pts = L.pD + L.pP; if (L.up) { give('tobi'); if (L.dist >= 1.5) give('tobi2'); if (L.dist >= 2) give('tobi3'); if (Math.abs(L.bal) < .12) give('pita'); if (Math.abs(L.spin) > 300) give('chu'); } }
    else { L.pD = E.n * 100; L.pP = Math.round((L.up ? 60 : 15) * (1 - .6 * off)); L.pts = L.pD + L.pP; if (mode === 'mae' && L.up && E.best > 110) give('ori'); }
  }
  function whySaka() { if (!E.bent) return 'nobend'; if (E.slip) return 'early'; if (E.dMin >= PC.CATCH) return E.turn < 95 ? (E.bendT < .1 ? 'soon' : 'late') : 'far'; return 'weak'; }
  // 「いま まげるとよい」時（おてほん・ヒント・自動テストが、同じきまりを使う）
  E.want = (ld = 0) => { // ld 秒だけ先を読む（ヒントを、指が動くまでの時間だけ早く出すため）
    if (mode === 'saka') return E.ph === 'kick' ? E.tr > .17 : E.ph === 'on' ? T() < 248 : false;
    if (E.ph !== 'go') return false; if (mode === 'swing') { const f = E.phi + (E.rate || 0) * ld; return E.dir > 0 && f > -6 && f < 78; }
    const f = E.dph + (E.rate || 0) * ld; return E.dir > 0 && f > (mode === 'ashi' ? 5 : -14) && f < 112;
  };
  E.wantAct = (ld = 0) => mode === 'swing' ? E.ph === 'go' && E.amp >= 45 && E.dir > 0 && E.phi + (E.rate || 0) * ld > (o.jp || 19) && E.phi < 32 : E.ph === 'ready';
  function tick() {
    E.t += P.DT; E.tr += P.DT; if (E.ph === 'kick' && E.bend && E.bendT === undefined && E.tr >= (o.wait || 0)) E.bendT = E.tr;
    control(); if (o.assist && mode === 'saka' && (E.ph === 'kick' || E.ph === 'on') && T() > 25 && T() < 300) S.assist = o.assist; else S.assist = 0;
    if (E.ph !== 'ready' || mode === 'saka' || mode === 'swing') P.step(S);
    if (E.fr === undefined || E.t - E.fr > 1 / 60 - 1e-6) { E.fr = E.t; if (E.rec.length < 60 * 40) E.rec.push({ t: E.t, x: S.px, y: S.py, th: Float32Array.from(S.th), b: E.bend, ph: E.ph, bx: b.x, by: b.y, h: !!S.hold, g: S.grip, d: null }); }
  }
  E.act = act; E.tick = tick; E.setBend = v => { if (v !== E.bend) E.bend = v; }; E.T = T;
  return E;
}
//ENDG

//DRAW
  const D = P.D, TAU = Math.PI * 2, $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t, ease = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const RM = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  function rng(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const SUN = [.80, -.60]; // 光の来る向き（画面の右上のおく）
  const hex = h => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
  const mixc = (a, b, t) => { const p = hex(a), q = hex(b); return '#' + p.map((v, i) => Math.round(lerp(v, q[i], t)).toString(16).padStart(2, '0')).join(''); };

  // 見え方：ななめ横から見た絵。z は おくゆき（右上へずらす）
  function View(w, h) { return { w, h, s: 160, cx: 0, cy: 1, gx: w / 2, gy: h * .5, X(x, z = 0) { return this.gx + (x - this.cx) * this.s + z * this.s * .42; }, Y(y, z = 0) { return this.gy - (y - this.cy) * this.s - z * this.s * .20; } }; }

  // 先の細さがちがう筒（光の当たる側と、かげの側）
  function limb(c, x1, y1, r1, x2, y2, r2, col, o) {
    const dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy) || 1e-3, a = Math.atan2(dy, dx), nx = -dy / L, ny = dx / L;
    c.beginPath(); c.arc(x1, y1, r1, a + Math.PI / 2, a + Math.PI * 1.5); c.arc(x2, y2, r2, a - Math.PI / 2, a + Math.PI / 2); c.closePath();
    if (o && o.flat) { c.fillStyle = col; c.fill(); return; }
    const r = Math.max(r1, r2), mx = (x1 + x2) / 2, my = (y1 + y2) / 2, k = nx * SUN[0] + ny * SUN[1], g = c.createLinearGradient(mx - nx * r, my - ny * r, mx + nx * r, my + ny * r);
    const lit = mixc(col, '#ffd9a0', .42 * Math.abs(k) + .10), dark = mixc(col, '#3b2a5c', .40 * Math.abs(k) + .16), far = o && o.far ? .20 : 0, q = z => far ? mixc(z, '#4a3560', far) : z;
    if (k < 0) { g.addColorStop(0, q(lit)); g.addColorStop(.32, q(col)); g.addColorStop(1, q(dark)); } else { g.addColorStop(0, q(dark)); g.addColorStop(.68, q(col)); g.addColorStop(1, q(lit)); }
    c.fillStyle = g; c.fill();
  }
  const COL = { skin: '#f2b98f', hair: '#3a2a2a', shirt: '#fbfaf5', trim: '#d2453b', shorts: '#27467f', sock: '#f4f4f0', shoe: '#f7f7f7', sole: '#c94b3a' };

  // ゆれるもの（髪・服のすそ）：重りをつないだひもとして計算（ベルレ法）
  function Strand(n, len) { const p = []; for (let i = 0; i < n; i++) p.push([0, 0, 0, 0]); return { p, len, init: false,
    step(ax, ay, dx, dy, stiff, dt, wind) { const q = this.p; if (!this.init || Math.hypot(q[0][0] - ax, q[0][1] - ay) > .8) { for (let i = 0; i < n; i++) { q[i][0] = q[i][2] = ax + dx * len * i; q[i][1] = q[i][3] = ay + dy * len * i; } this.init = true; }
      q[0][0] = ax; q[0][1] = ay; for (let i = 1; i < n; i++) { const a = q[i], vx = (a[0] - a[2]) * .93, vy = (a[1] - a[3]) * .93; a[2] = a[0]; a[3] = a[1]; a[0] += vx + wind * dt * dt; a[1] += vy - 9.8 * dt * dt; const tx = q[i - 1][0] + dx * len, ty = q[i - 1][1] + dy * len; a[0] += (tx - a[0]) * stiff; a[1] += (ty - a[1]) * stiff; }
      for (let k = 0; k < 2; k++) for (let i = 1; i < n; i++) { const a = q[i - 1], b = q[i], ex = b[0] - a[0], ey = b[1] - a[1], d = Math.hypot(ex, ey) || 1e-6; b[0] = a[0] + ex / d * len; b[1] = a[1] + ey / d * len; } } }; }
  const HA = [[-2.75, .3], [-2.35, .34], [-1.95, .4], [-1.5, .5], [-1.05, .62], [-.62, .8]]; // 髪のつけ根の角度（頭のうしろ〜てっぺん〜前がみ）
  const HS = 1.17; // 頭は絵だけ少し大きくかく
  function Cloth() { return { hair: HA.map(() => Strand(4, .034)), tail: Strand(5, .034), hemF: Strand(3, .034), hemB: Strand(3, .036), sl: Strand(3, .026), shF: Strand(2, .05), shB: Strand(2, .05), t: 0 }; }
  function joints(S) { const o = {}; for (const k in P.PT) o[k] = P.pt(S, P.PT[k]); return o; }
  function headFrame(S) { const t = S.th[7]; return { n: [Math.cos(t), Math.sin(t)], u: [-Math.sin(t), Math.cos(t)] }; }
  function stepCloth(C, S, dt) {
    if (dt <= 0) return; dt = Math.min(dt, .03); C.t += dt; const j = joints(S), f = headFrame(S), wind = Math.sin(C.t * 1.7) * .5 - .4, R = PC.L.headr * HS;
    HA.forEach((h, i) => { const a = h[0], px = j.head[0] + (f.n[0] * Math.cos(a + 0) + f.u[0] * -Math.sin(a)) * R * .96, py = j.head[1] + (f.n[1] * Math.cos(a) + f.u[1] * -Math.sin(a)) * R * .96;
      const ox = (px - j.head[0]) / R, oy = (py - j.head[1]) / R, d = [ox * .55 - f.n[0] * .5 - f.u[0] * .55, oy * .55 - f.n[1] * .5 - f.u[1] * .55]; if (i > 3) { d[0] = ox * .5 + f.n[0] * .5 - f.u[0] * .5; d[1] = oy * .5 + f.n[1] * .5 - f.u[1] * .5; } const m = Math.hypot(d[0], d[1]) || 1; C.hair[i].step(px, py, d[0] / m, d[1] / m, .16, dt, wind); });
    C.tail.step(j.head[0] - f.n[0] * R * .80 + f.u[0] * R * .35, j.head[1] - f.n[1] * R * .80 + f.u[1] * R * .35, -f.n[0], -f.n[1], .035, dt, wind);
    const t = S.th[2], n = [Math.cos(t), Math.sin(t)], u = [Math.sin(t), -Math.cos(t)], hx = j.hip[0] - u[0] * .045, hy = j.hip[1] - u[1] * .045;
    C.hemF.step(hx + n[0] * .078, hy + n[1] * .078, u[0] * .97 + n[0] * .24, u[1] * .97 + n[1] * .24, .3, dt, wind); C.hemB.step(hx - n[0] * .076, hy - n[1] * .076, u[0] * .97 - n[0] * .24, u[1] * .97 - n[1] * .24, .3, dt, wind);
    const ua = [j.elbow[0] - j.sho[0], j.elbow[1] - j.sho[1]], um = Math.hypot(ua[0], ua[1]); C.sl.step(lerp(j.sho[0], j.elbow[0], .42), lerp(j.sho[1], j.elbow[1], .42), ua[0] / um, ua[1] / um, .25, dt, wind);
  }
  // 人形をかく。o.flat=色 なら かげ絵、o.C=ゆれるもの、o.face='smile'|'try'|'oops'
  function drawKid(c, V, S, o) {
    o = o || {}; const j = joints(S), s = V.s, fl = o.flat, F = o.flat ? { flat: 1 } : null, FF = fl ? F : { far: 1 }, col = k => fl || COL[k], za = .155, zl = .062;
    const x = (p, z) => V.X(p[0], z), y = (p, z) => V.Y(p[1], z), L = (a, za1, ra, b, zb, rb, k, ff) => limb(c, x(a, za1), y(a, za1), ra * s, x(b, zb), y(b, zb), rb * s, col(k), ff);
    const mid = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t)];
    const foot = (an, th, z, on, ff) => { let a; if (on) a = 0; else a = th - Math.PI / 2 + .95; const dx = Math.cos(a), dy = Math.sin(a), ux = -dy, uy = dx, h = [an[0] - dx * .035 - ux * .022, an[1] - dy * .035 - uy * .022], t = [an[0] + dx * .115 - ux * .026, an[1] + dy * .115 - uy * .026];
      if (!fl) limb(c, x(h, z), y(h, z) + .012 * s, .036 * s, x(t, z), y(t, z) + .010 * s, .024 * s, COL.sole, ff); limb(c, x(h, z), y(h, z), .037 * s, x(t, z), y(t, z), .025 * s, col('shoe'), ff);
      if (!fl) { c.strokeStyle = ff ? '#8f6b8c' : '#d2453b'; c.lineWidth = .011 * s; c.beginPath(); c.moveTo(x([an[0] + dx * .03 + ux * .02, an[1] + dy * .03 + uy * .02], z), y([an[0] + dx * .03 + ux * .02, an[1] + dy * .03 + uy * .02], z)); c.lineTo(x([an[0] + dx * .055 - ux * .02, an[1] + dy * .055 - uy * .02], z), y([an[0] + dx * .055 - ux * .02, an[1] + dy * .055 - uy * .02], z)); c.stroke(); } };
    const arm = (z, ff) => { const e = [j.elbow[0], j.elbow[1]], ze = z * 1.12; L(j.sho, z * .78, .036, e, ze, .029, 'skin', ff); L(e, ze, .029, j.hand, z, .021, 'skin', ff);
      if (!fl && o.C) { const q = o.C.sl.p; L(j.sho, z * .78, .045, [q[1][0], q[1][1]], z * .95, .047, 'shirt', ff); } else L(j.sho, z * .78, .045, mid(j.sho, e, .5), z * .95, .044, 'shirt', ff);
      const hx = x(j.hand, z), hy = y(j.hand, z); c.beginPath(); c.arc(hx, hy, .031 * s, 0, TAU); c.fillStyle = fl || (ff ? mixc(COL.skin, '#4a3560', .25) : COL.skin); c.fill(); if (!fl && !ff) { c.strokeStyle = 'rgba(120,60,40,.55)'; c.lineWidth = Math.max(.7, .006 * s); for (let i = -1; i < 2; i++) { c.beginPath(); c.arc(hx + i * .012 * s, hy - .004 * s, .016 * s, -.4, 1.4); c.stroke(); } } };
    const leg = (k, a, th, z, ff, on) => { L(j.hip, z, .062, k, z, .043, 'skin', ff); L(k, z, .043, mid(k, a, .38), z, .042, 'skin', ff); L(mid(k, a, .38), z, .042, a, z, .027, 'skin', ff); L(mid(k, a, .58), z, .0365, a, z, .029, 'sock', ff); foot(a, th, z, on, ff); L(j.hip, z, .079, mid(j.hip, k, .56), z, .068, 'shorts', ff);
      if (!fl) { const m = mid(j.hip, k, .56), ang = Math.atan2(k[1] - j.hip[1], k[0] - j.hip[0]); c.strokeStyle = ff ? '#b9a9c0' : '#fff'; c.lineWidth = .010 * s; c.beginPath(); c.moveTo(x([m[0] - Math.sin(ang) * .066, m[1] + Math.cos(ang) * .066], z), y([m[0] - Math.sin(ang) * .066, m[1] + Math.cos(ang) * .066], z)); c.lineTo(x([m[0] + Math.sin(ang) * .066, m[1] - Math.cos(ang) * .066], z), y([m[0] + Math.sin(ang) * .066, m[1] - Math.cos(ang) * .066], z)); c.stroke(); } };
    const onA = !!S.fa && S.ground !== false && j.ankA[1] < .085, onB = !!S.fb && S.ground !== false && j.ankB[1] < .085;
    arm(za, FF); leg(j.kneeB, j.ankB, S.th[6], zl, FF, onB);
    // 首・頭
    const f = headFrame(S), hx = x(j.head), hy = y(j.head), R = PC.L.headr * s * HS, N = [f.n[0], -f.n[1]], U = [f.u[0], -f.u[1]];
    limb(c, x(j.sho), y(j.sho), .036 * s, hx, hy, .036 * s, col('skin'), F);
    // 胴
    const t = S.th[2], n = [Math.cos(t), Math.sin(t)], u = [Math.sin(t), -Math.cos(t)], at = (a, b) => [j.sho[0] + u[0] * a + n[0] * b, j.sho[1] + u[1] * a + n[1] * b], T = PC.L.trunk;
    const body = [at(-.035, .01), at(.0, .062), at(.10, .080), at(.22, .074), at(T - .05, .080), at(T + .03, .078), at(T + .055, 0), at(T + .03, -.078), at(T - .06, -.078), at(.22, -.062), at(.10, -.076), at(0, -.058)];
    const path = P2 => { c.beginPath(); for (let i = 0; i < P2.length; i++) { const a = P2[i], b = P2[(i + 1) % P2.length], mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2; if (!i) { const z = P2[P2.length - 1]; c.moveTo(V.X((z[0] + a[0]) / 2), V.Y((z[1] + a[1]) / 2)); } c.quadraticCurveTo(V.X(a[0]), V.Y(a[1]), V.X(mx), V.Y(my)); } c.closePath(); };
    path(body);
    if (fl) { c.fillStyle = fl; c.fill(); } else {
      const nx = n[0], ny = -n[1], k = nx * SUN[0] + ny * SUN[1], m = at(.2, 0), g = c.createLinearGradient(V.X(m[0]) - nx * .08 * s, V.Y(m[1]) - ny * .08 * s, V.X(m[0]) + nx * .08 * s, V.Y(m[1]) + ny * .08 * s), li = mixc(COL.shirt, '#ffcf92', .5 * Math.abs(k)), da = mixc(COL.shirt, '#7a6aa8', .22 + .38 * Math.abs(k));
      if (k > 0) { g.addColorStop(0, da); g.addColorStop(.6, COL.shirt); g.addColorStop(1, li); } else { g.addColorStop(0, li); g.addColorStop(.4, COL.shirt); g.addColorStop(1, da); } c.fillStyle = g; c.fill();
      c.save(); path(body); c.clip(); c.strokeStyle = 'rgba(96,80,130,.30)'; c.lineWidth = .012 * s; const fold = clamp((S.th[3] - t) / 1.8, 0, 1); for (let i = 0; i < 3; i++) { const a = at(T - .11 + i * .035, .085), b = at(T - .15 + i * .045, -.02 - fold * .04); c.beginPath(); c.moveTo(V.X(a[0]), V.Y(a[1])); c.quadraticCurveTo(V.X(at(T - .16 + i * .04, .03)[0]), V.Y(at(T - .16 + i * .04, .03)[1]), V.X(b[0]), V.Y(b[1])); c.stroke(); }
      c.restore(); c.strokeStyle = COL.trim; c.lineWidth = .014 * s; const a = at(-.022, .042), b = at(-.018, -.040), q = at(.022, .004); c.beginPath(); c.moveTo(V.X(a[0]), V.Y(a[1])); c.quadraticCurveTo(V.X(q[0]), V.Y(q[1]), V.X(b[0]), V.Y(b[1])); c.stroke();
      const po = at(.115, .038); c.fillStyle = COL.trim; c.beginPath(); c.arc(V.X(po[0]), V.Y(po[1]), .013 * s, 0, TAU); c.fill();
    }
    if (!fl) { // 髪（うしろ）→ 顔 → 髪（前）
      const C = o.C, hs = (st, w0, w1, colr) => { const q = st.p; for (let i = 1; i < q.length; i++) { c.strokeStyle = colr; c.lineCap = 'round'; c.lineWidth = lerp(w0, w1, i / (q.length - 1)) * s; c.beginPath(); c.moveTo(V.X(q[i - 1][0]), V.Y(q[i - 1][1])); c.lineTo(V.X(q[i][0]), V.Y(q[i][1])); c.stroke(); } };
      if (C) { hs(C.tail, .062, .016, COL.hair); const q = C.tail.p[0]; c.fillStyle = COL.trim; c.beginPath(); c.arc(V.X(q[0]), V.Y(q[1]), .022 * s, 0, TAU); c.fill(); }
      const g = c.createRadialGradient(hx + SUN[0] * R * .5, hy + SUN[1] * R * .5, R * .1, hx, hy, R * 1.15); g.addColorStop(0, '#ffdcb6'); g.addColorStop(.55, COL.skin); g.addColorStop(1, '#c98670'); c.fillStyle = g;
      const loc = (a, b) => [hx + (N[0] * a + U[0] * b) * R, hy + (N[1] * a + U[1] * b) * R], mv = p => c.moveTo(p[0], p[1]), qt = (p, q) => c.quadraticCurveTo(p[0], p[1], q[0], q[1]);
      c.beginPath(); mv(loc(-.9, .1)); qt(loc(-.95, 1), loc(.05, 1)); qt(loc(.92, .98), loc(.92, .22)); qt(loc(.92, .02), loc(1.07, -.17)); qt(loc(1.04, -.26), loc(.92, -.27)); qt(loc(.95, -.72), loc(.55, -.92)); qt(loc(-.05, -.98), loc(-.5, -.55)); qt(loc(-.86, -.4), loc(-.9, .1)); c.fill();
      // 髪のかたまり
      const hg = c.createRadialGradient(hx + SUN[0] * R * .8, hy + SUN[1] * R * .9, R * .05, hx, hy, R * 1.3); hg.addColorStop(0, '#a8683c'); hg.addColorStop(.35, '#54362e'); hg.addColorStop(1, '#2b1f28'); c.fillStyle = hg; c.beginPath(); mv(loc(.88, .52)); qt(loc(.86, 1.16), loc(.05, 1.15)); qt(loc(-1.12, 1.12), loc(-1.08, .05)); qt(loc(-1.02, -.55), loc(-.52, -.66)); qt(loc(-.42, -.3), loc(-.30, .02)); qt(loc(-.02, .28), loc(.16, .52)); qt(loc(.5, .7), loc(.88, .52)); c.fill();
      if (C) C.hair.forEach((h, i) => hs(h, i > 3 ? .040 : .046, .010, i % 2 ? '#4a3230' : COL.hair));
      const e = loc(-.18, -.10); c.fillStyle = '#e8a883'; c.beginPath(); c.ellipse(e[0], e[1], R * .15, R * .2, Math.atan2(U[1], U[0]) - Math.PI / 2, 0, TAU); c.fill();
      const ey = loc(.50, .06), fa = o.face || 'smile', ra = Math.atan2(N[1], N[0]); c.fillStyle = '#2a1b22'; c.strokeStyle = '#2a1b22'; c.lineWidth = Math.max(1, R * .10); c.lineCap = 'round';
      if (fa === 'happy') { c.beginPath(); c.arc(ey[0], ey[1] + 0, R * .14, ra + Math.PI, ra + TAU); c.stroke(); } else { c.beginPath(); c.ellipse(ey[0], ey[1], R * .10, R * (fa === 'try' ? .13 : .175), ra, 0, TAU); c.fill(); c.fillStyle = '#fff'; const g2 = loc(.54, .13); c.beginPath(); c.arc(g2[0], g2[1], R * .042, 0, TAU); c.fill(); }
      c.strokeStyle = '#4a3230'; c.lineWidth = Math.max(1, R * .075); c.beginPath(); mv(loc(.34, fa === 'try' ? .42 : .38)); const br = loc(.70, fa === 'try' ? .27 : .38); c.lineTo(br[0], br[1]); c.stroke();
      const ch = loc(.36, -.30); c.fillStyle = 'rgba(232,92,80,.38)'; c.beginPath(); c.arc(ch[0], ch[1], R * .17, 0, TAU); c.fill();
      c.strokeStyle = '#8c3b34'; c.lineWidth = Math.max(1, R * .08); c.beginPath(); if (fa === 'try') { mv(loc(.55, -.50)); const q = loc(.80, -.48); c.lineTo(q[0], q[1]); c.stroke(); } else if (fa === 'oops') { const q = loc(.66, -.52); c.fillStyle = '#8c3b34'; c.beginPath(); c.ellipse(q[0], q[1], R * .09, R * .12, ra, 0, TAU); c.fill(); } else { mv(loc(.44, -.46)); qt(loc(.62, -.72), loc(.84, -.44)); if (fa === 'happy') { c.closePath(); c.fillStyle = '#a63a38'; c.fill(); } c.stroke(); }
    } else { c.fillStyle = fl; c.beginPath(); c.arc(hx, hy, R * 1.04, 0, TAU); c.fill(); }
    leg(j.kneeA, j.ankA, S.th[4], -zl, F, onA);
    if (!fl && o.C) { const a = o.C.hemF.p, b = o.C.hemB.p, i0 = at(T - .07, .075), i1 = at(T - .07, -.075); c.fillStyle = '#efe9ea'; c.beginPath(); c.moveTo(V.X(i0[0]), V.Y(i0[1])); c.lineTo(V.X(a[1][0]), V.Y(a[1][1])); c.lineTo(V.X(a[2][0]), V.Y(a[2][1])); const m = at(T + .028, 0); c.quadraticCurveTo(V.X(m[0]), V.Y(m[1]), V.X(b[2][0]), V.Y(b[2][1])); c.lineTo(V.X(b[1][0]), V.Y(b[1][1])); c.lineTo(V.X(i1[0]), V.Y(i1[1])); c.closePath(); c.fill(); c.strokeStyle = 'rgba(96,80,130,.35)'; c.lineWidth = .007 * s; c.stroke(); }
    if (!o.noNear) arm(-za, F);
    return j;
  }
  // 夕日でできる、長いかげ
  let shc = null;
  function drawShadow(c, V, S, al) { // べつの紙に濃くかいてから、うすく重ねる（重なった所だけ濃くならないように）
    const j = joints(S), s = V.s, k = .5, y0 = Math.floor(V.Y(0) - s * .75), h0 = Math.ceil(s * 1.1); if (!shc) shc = document.createElement('canvas'); const w = Math.ceil(V.w * k), h = Math.ceil(h0 * k); if (shc.width !== w || shc.height !== h) { shc.width = w; shc.height = h; } const q = shc.getContext('2d'); q.setTransform(1, 0, 0, 1, 0, 0); q.clearRect(0, 0, w, h); q.setTransform(k, 0, 0, k, 0, -y0 * k); q.strokeStyle = '#4b2f4e'; q.lineCap = 'round'; q.lineJoin = 'round';
    const G = p => [V.X(p[0] - p[1] * .95, -p[1] * .32), V.Y(0, -p[1] * .32)], ln = (r, ...ps) => { q.lineWidth = r * s; q.beginPath(); ps.forEach((p, i) => { const g = G(p); i ? q.lineTo(g[0], g[1]) : q.moveTo(g[0], g[1]); }); q.stroke(); };
    ln(.11, j.sho, j.hip); ln(.085, j.hip, j.kneeA, j.ankA); ln(.085, j.hip, j.kneeB, j.ankB); ln(.05, j.hand, j.elbow, j.sho); ln(.15, j.head, [j.head[0], j.head[1] + .05]); c.save(); c.globalAlpha = al; c.drawImage(shc, 0, y0, V.w, h0); c.restore();
  }

//SCENE
  // ---------- 夕方の校庭（1回だけかいて、とっておく） ----------
  let BG = null;
  function makeBG(w, h, dpr) { // 遠い空・町・校舎。横に広くかいて、カメラに合わせて少しだけ動かす
    const W2 = Math.round(w * 1.5), cv = document.createElement('canvas'); cv.width = W2 * dpr; cv.height = h * dpr; const c = cv.getContext('2d'), r = rng(7), hz = h * .74; c.scale(dpr, dpr);
    let g = c.createLinearGradient(0, 0, 0, hz); g.addColorStop(0, '#46548f'); g.addColorStop(.30, '#8a74a6'); g.addColorStop(.58, '#e59a8b'); g.addColorStop(.82, '#ffc27c'); g.addColorStop(1, '#ffe0a0'); c.fillStyle = g; c.fillRect(0, 0, W2, hz + 2);
    const sx = W2 * .74, sy = hz - h * .13; g = c.createRadialGradient(sx, sy, 0, sx, sy, h * .62); g.addColorStop(0, 'rgba(255,250,215,1)'); g.addColorStop(.07, 'rgba(255,240,180,.95)'); g.addColorStop(.16, 'rgba(255,205,120,.55)'); g.addColorStop(1, 'rgba(255,170,100,0)'); c.fillStyle = g; c.fillRect(0, 0, W2, hz + 2);
    // 雲：下から光があたる
    const pf = (x, y, rx, ry, col, al) => { c.save(); c.translate(x, y); c.scale(1, ry / rx); const q = c.createRadialGradient(0, 0, 0, 0, 0, rx); q.addColorStop(0, 'rgba(' + col + ',' + al + ')'); q.addColorStop(.55, 'rgba(' + col + ',' + al * .6 + ')'); q.addColorStop(1, 'rgba(' + col + ',0)'); c.fillStyle = q; c.fillRect(-rx, -rx, rx * 2, rx * 2); c.restore(); };
    for (let i = 0; i < 17; i++) { const x = r() * W2, y = h * (.04 + r() * .44), l = h * (.16 + r() * .34), th = h * (.010 + r() * .020); for (let k = 0; k < 16; k++) { const u = (r() + r()) - 1, px = x + u * l * .6, py = y + (r() - .5) * th * 1.4 + u * u * th, rw = l * (.14 + r() * .16) * (1.15 - Math.abs(u)); pf(px, py, rw, th * 1.5, '88,68,128', .30); pf(px + 2, py + th * .75, rw * .95, th * .85, '255,190,150', .42); } }
    // 遠い山と町
    const ridge = (y0, am, col, k) => { c.fillStyle = col; c.beginPath(); c.moveTo(0, hz); for (let x = 0; x <= W2; x += 6) c.lineTo(x, y0 - am * (.5 + .5 * Math.sin(x * k + y0) * Math.sin(x * k * .43 + 2) + .18 * Math.sin(x * k * 3.1))); c.lineTo(W2, hz); c.fill(); };
    ridge(hz - h * .045, h * .09, '#b9809a', .011); ridge(hz - h * .02, h * .055, '#93688c', .019);
    c.fillStyle = '#7b5a80'; for (let x = 0; x < W2;) { const bw = h * (.02 + r() * .045), bh = h * (.02 + r() * .05); c.fillRect(x, hz - bh, bw + 1, bh); if (r() < .5) { c.fillStyle = 'rgba(255,214,140,.8)'; c.fillRect(x + bw * .3, hz - bh * .7, 1.6, 1.8); c.fillStyle = '#7b5a80'; } x += bw; }
    // 校舎
    const sch = (x, y, w1, h1, fl, n) => { const dx = h1 * .30; c.fillStyle = '#5a4766'; c.beginPath(); c.moveTo(x, y - h1); c.lineTo(x - dx, y - h1 * .93); c.lineTo(x - dx, y); c.lineTo(x, y); c.fill();
      const q = c.createLinearGradient(x, 0, x + w1, 0); q.addColorStop(0, '#8d6f86'); q.addColorStop(1, '#c79a8d'); c.fillStyle = q; c.fillRect(x, y - h1, w1, h1); c.fillStyle = '#6d5570'; c.fillRect(x - 2, y - h1 - h * .010, w1 + 4, h * .012); c.fillStyle = 'rgba(255,218,160,.75)'; c.fillRect(x - 2, y - h1 - h * .012, w1 + 4, 1.4);
      const fh = h1 / fl, ww = w1 / n; for (let f = 0; f < fl; f++) { for (let i = 0; i < n; i++) { const a = r(), wx = x + i * ww + ww * .14, wy = y - h1 + f * fh + fh * .22; const z = c.createLinearGradient(wx, wy, wx + ww * .7, wy + fh * .5); if (a < .30) { z.addColorStop(0, '#fff0b8'); z.addColorStop(1, '#ffc46c'); } else { z.addColorStop(0, '#6a5c86'); z.addColorStop(1, a < .62 ? '#d98f7c' : '#4d4468'); } c.fillStyle = z; c.fillRect(wx, wy, ww * .72, fh * .5); c.fillStyle = 'rgba(70,50,80,.55)'; c.fillRect(wx + ww * .34, wy, 1, fh * .5); } c.fillStyle = 'rgba(70,50,85,.32)'; c.fillRect(x, y - h1 + f * fh + fh * .84, w1, 1.6); } };
    sch(W2 * .10, hz + 2, W2 * .40, h * .215, 3, 13); { // 時計のある まん中
      const x = W2 * .275, y = hz + 2, tw = W2 * .055, th = h * .275; c.fillStyle = '#a98088'; c.fillRect(x, y - th, tw, th); c.fillStyle = 'rgba(255,218,160,.8)'; c.fillRect(x, y - th, tw, 1.6); c.fillStyle = '#fff6df'; c.beginPath(); c.arc(x + tw / 2, y - th * .84, tw * .24, 0, TAU); c.fill(); c.strokeStyle = '#54405f'; c.lineWidth = 1.4; c.beginPath(); c.moveTo(x + tw / 2, y - th * .84 - tw * .15); c.lineTo(x + tw / 2, y - th * .84); c.lineTo(x + tw / 2 - tw * .10, y - th * .84 + tw * .1); c.stroke(); c.fillStyle = '#5b4566'; c.fillRect(x + tw * .22, y - th * .20, tw * .56, th * .2); }
    // 体育館
    c.fillStyle = '#7d6280'; c.beginPath(); c.moveTo(W2 * .885, hz + 2); c.lineTo(W2 * .885, hz - h * .095); c.quadraticCurveTo(W2 * .95, hz - h * .165, W2 * 1.02, hz - h * .095); c.lineTo(W2 * 1.02, hz + 2); c.fill();
    // 木：葉のかたまりを重ねる
    const tree = (x, y, H) => { c.fillStyle = '#4a3440'; c.beginPath(); c.moveTo(x - H * .035, y); c.quadraticCurveTo(x - H * .015, y - H * .3, x - H * .05, y - H * .55); c.lineTo(x + H * .05, y - H * .55); c.quadraticCurveTo(x + H * .02, y - H * .3, x + H * .045, y); c.fill(); for (let k = 0; k < 70; k++) { const a = r() * TAU, q = Math.sqrt(r()), px = x + Math.cos(a) * q * H * .34, py = y - H * .64 + Math.sin(a) * q * H * .33, l = clamp((Math.cos(a) * .7 - Math.sin(a) * .7) * q * .6 + .4, 0, 1); c.fillStyle = mixc(mixc('#3a3a4a', '#6e6440', l), '#f0a050', Math.max(0, l - .62) * 1.1); c.beginPath(); c.arc(px, py, H * (.05 + r() * .06), 0, TAU); c.fill(); } };
    tree(W2 * .055, hz + 6, h * .27); tree(W2 * .565, hz + 5, h * .22); tree(W2 * .63, hz + 5, h * .17); tree(W2 * .845, hz + 7, h * .30);
    // 生けがき
    for (let x = 0; x < W2; x += h * .018) { const q = h * (.016 + r() * .012); c.fillStyle = mixc('#3d3a48', '#77633f', r()); c.beginPath(); c.arc(x, hz + 1, q, Math.PI, TAU); c.fill(); }
    // 地面
    g = c.createLinearGradient(0, hz, 0, h); g.addColorStop(0, '#d99f74'); g.addColorStop(.25, '#cf9068'); g.addColorStop(1, '#a96a55'); c.fillStyle = g; c.fillRect(0, hz, W2, h - hz);
    g = c.createRadialGradient(sx, hz, 0, sx, hz, W2 * .45); g.addColorStop(0, 'rgba(255,226,150,.62)'); g.addColorStop(1, 'rgba(255,200,120,0)'); c.fillStyle = g; c.fillRect(0, hz, W2, h - hz);
    c.strokeStyle = 'rgba(255,244,225,.55)'; c.lineWidth = 2; c.beginPath(); c.ellipse(W2 * .42, hz + h * .035, W2 * .55, h * .020, 0, 0, TAU); c.stroke(); c.lineWidth = 1.2; c.beginPath(); c.ellipse(W2 * .42, hz + h * .035, W2 * .48, h * .013, 0, 0, TAU); c.stroke();
    for (let i = 0; i < 900; i++) { const y = hz + Math.pow(r(), .7) * (h - hz), k = (y - hz) / (h - hz); c.fillStyle = r() < .5 ? 'rgba(110,60,60,' + (.08 + .16 * k) + ')' : 'rgba(255,226,180,' + (.08 + .16 * k) + ')'; c.fillRect(r() * W2, y, .6 + 2.4 * k, .5 + 1 * k); }
    BG = { cv, w: W2, h, hz };
  }
  const BL = .8; // 鉄棒の半分の長さ（m・設定）
  function post(c, V, x, z, top) { const s = V.s, a = V.X(x, z), b = V.Y(0, z), t = V.Y(top + .05, z), w = .042 * s; const g = c.createLinearGradient(a - w, 0, a + w, 0); g.addColorStop(0, '#2c4a6e'); g.addColorStop(.45, '#4f83a8'); g.addColorStop(.8, '#ffd9a6'); g.addColorStop(1, '#a37e7a'); c.fillStyle = 'rgba(70,40,60,.35)'; c.beginPath(); c.ellipse(a, b, w * 2.3, w * .8, 0, 0, TAU); c.fill(); c.fillStyle = g; c.beginPath(); c.moveTo(a - w, b); c.lineTo(a - w, t); c.quadraticCurveTo(a, t - w * 1.2, a + w, t); c.lineTo(a + w, b); c.fill(); }
  // しなった棒：両はしは柱にとまり、まん中が b の分だけ動く（形は両はし支持のはりのたわみに近い曲線）
  function barLine(c, V, b, z0, z1, wide) { const s = V.s, dx = (b.x - b.ox) * PC.FLEX, dy = (b.y - b.oy) * PC.FLEX, f = z => Math.cos(z / BL * Math.PI / 2), pts = []; for (let i = 0; i <= 16; i++) { const z = lerp(z0, z1, i / 16), k = f(z); pts.push([V.X(b.ox + dx * k, z), V.Y(b.oy + dy * k, z)]); }
    const st = (w, col, o) => { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); pts.forEach((p, i) => i ? c.lineTo(p[0], p[1] + o) : c.moveTo(p[0], p[1] + o)); c.stroke(); }; c.lineCap = 'butt'; const w = Math.max(3.2, .036 * s); st(w, '#5b6478', 0); st(w * .62, '#aab3c4', -w * .10); st(w * .22, '#fff0cf', -w * .24); }
  function barShadow(c, V, b) { const h = b.oy, s = V.s; c.save(); c.globalAlpha = .26; c.strokeStyle = '#4b2f4e'; c.lineCap = 'butt'; for (const z of [-BL, BL]) { c.lineWidth = .06 * s; c.beginPath(); c.moveTo(V.X(b.ox, z), V.Y(0, z)); c.lineTo(V.X(b.ox - h * .95, z - h * .32), V.Y(0, z - h * .32)); c.stroke(); } c.lineWidth = .035 * s; c.beginPath(); c.moveTo(V.X(b.ox - h * .95, -BL - h * .32), V.Y(0, -BL - h * .32)); c.lineTo(V.X(b.ox - h * .95, BL - h * .32), V.Y(0, BL - h * .32)); c.stroke(); c.restore(); }
  function arrow(c, x1, y1, x2, y2, col, w) { const a = Math.atan2(y2 - y1, x2 - x1), h = w * 3; c.strokeStyle = c.fillStyle = col; c.lineWidth = w; c.lineCap = 'round'; c.beginPath(); c.moveTo(x1, y1); c.lineTo(x2 - Math.cos(a) * h * .8, y2 - Math.sin(a) * h * .8); c.stroke(); c.beginPath(); c.moveTo(x2, y2); c.lineTo(x2 - Math.cos(a - .45) * h, y2 - Math.sin(a - .45) * h); c.lineTo(x2 - Math.cos(a + .45) * h, y2 - Math.sin(a + .45) * h); c.fill(); }
  function tag(c, x, y, t, col, px, bg) { c.font = '800 ' + px + 'px ' + FONT; const w = c.measureText(t).width + px * .9, h = px * 1.6; x = clamp(x, w / 2 + 3, c.canvas._w - w / 2 - 3); c.fillStyle = bg || 'rgba(255,253,246,.94)'; c.beginPath(); if (c.roundRect) c.roundRect(x - w / 2, y - h / 2, w, h, px * .35); else c.rect(x - w / 2, y - h / 2, w, h); c.fill(); c.fillStyle = col; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(t, x, y + px * .06); }

//MAIN
  // ---------- ほぞん・音 ----------
  const KEY = 'simulab:tetsubou:v1'; let sv = { best: {}, got: {}, run: 0, lv: 'e' }; try { const v = JSON.parse(localStorage.getItem(KEY)); if (v && v.best) sv = Object.assign(sv, v); } catch (e) { }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(sv)); } catch (e) { } };
  let AC = null, snd = false, nbuf = null, wg = null;
  function audio() { if (!AC) { const A = window.AudioContext || window.webkitAudioContext; if (!A) return false; AC = new A(); nbuf = AC.createBuffer(1, AC.sampleRate, AC.sampleRate); const d = nbuf.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; const n = AC.createBufferSource(); n.buffer = nbuf; n.loop = true; const f = AC.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 500; f.Q.value = .8; wg = AC.createGain(); wg.gain.value = 0; wg.f = f; n.connect(f); f.connect(wg); wg.connect(AC.destination); n.start(); } if (AC.state === 'suspended') AC.resume(); return true; }
  function tone(f, t, d, v, ty, f2) { if (!snd || !AC) return; const a = AC.currentTime + t, o = AC.createOscillator(), g = AC.createGain(); o.type = ty || 'triangle'; o.frequency.setValueAtTime(f, a); if (f2) o.frequency.exponentialRampToValueAtTime(f2, a + d); g.gain.setValueAtTime(0, a); g.gain.linearRampToValueAtTime(v, a + .01); g.gain.exponentialRampToValueAtTime(.0005, a + d); o.connect(g); g.connect(AC.destination); o.start(a); o.stop(a + d + .05); }
  function noise(t, d, v, fq, q) { if (!snd || !AC) return; const a = AC.currentTime + t, n = AC.createBufferSource(), f = AC.createBiquadFilter(), g = AC.createGain(); n.buffer = nbuf; f.type = 'bandpass'; f.frequency.value = fq; f.Q.value = q || 1; g.gain.setValueAtTime(v, a); g.gain.exponentialRampToValueAtTime(.0005, a + d); n.connect(f); f.connect(g); g.connect(AC.destination); n.start(a, Math.random() * .5, d + .05); }
  const SFX = { kick: () => { noise(0, .16, .5, 380); tone(160, 0, .12, .25, 'sine', 70); }, on: () => { tone(520, 0, .1, .2); noise(0, .06, .3, 1800, 3); }, ok: () => [523, 659, 784, 1047].forEach((f, i) => tone(f, i * .09, .4, .2)), miss: () => { tone(330, 0, .22, .14, 'sine', 262); }, turn: n => { tone(440 * Math.pow(2, (Math.min(n, 14) % 15) / 12), 0, .2, .2); }, land: v => { noise(0, .35, Math.min(.8, .2 + v * .1), 260, .6); tone(90, 0, .18, .45, 'sine', 45); }, jump: () => noise(0, .3, .3, 1200, .5), creak: v => tone(210 + v * 40, 0, .10, .05, 'sawtooth', 160), skill: () => [784, 988, 1319].forEach((f, i) => tone(f, .1 + i * .07, .35, .13, 'sine')), tap: () => tone(700, 0, .05, .06, 'sine') };

  // ---------- しんこう ----------
  const LV = PC.LV, MODES = ['saka', 'swing', 'mae', 'ashi'];
  const MT_ = { saka: { b: 'ける！', b2: 'もう1回', bs: '足をふり上げる', a: 'まげる', as: '長おし。はなすと のばす', nm: 'さかあがり' }, swing: { b: 'とぶ！', b2: 'もう1回', bs: '手をはなす', a: 'まげる', as: '長おし。はなすと のばす', nm: '大ぶりジャンプ' }, mae: { b: 'スタート', go: 'おりる', b2: 'もう1回', bs: '前へたおれる', a: 'まげる', as: '長おし。はなすと のばす', nm: '前回り' }, ashi: { b: 'スタート', go: 'おりる', b2: 'もう1回', bs: 'うしろへたおれる', a: 'まげる', as: '長おし。はなすと のばす', nm: '足かけ回り' } };
  const SK = PC.SK, skn = {}; SK.forEach(s => skn[s[0]] = s);
  let mode = 'saka', lv = LV[sv.lv] ? sv.lv : 'e', E = null, C = Cloth(), st = 'demo', demoW = false, demoT = 0, hold = false, run = true, vis = true, acc = 0, last = 0, slow = 1, streak = 0, cue = '', lastRun = null, model = null, tries = 0, seedN = (Date.now() & 0xffff) || 1;
  const cv = $('tbMain'), c = cv.getContext('2d'), V = View(300, 300), dust = [], trail = [], pops = []; let W = 0, Hh = 0, DPR = 1, shake = 0, camx = 0, faceS = 'smile', resT = 0, gph = null, flash = 0, wasF = 0;
  function newAct(demo) { const r = rng(seedN++), L = LV[demo ? 'e' : lv]; const e = Act(mode, { str: L.str * (demo ? 1 : .98 + .04 * r()), assist: mode === 'saka' && !demo ? L.as : 0, wait: demo ? 0 : L.wait, fr: mode === 'mae' ? L.fm : L.fr, phase: r() * PC.SWAY, amp: PC.AMP0 }); return e; }
  function toDemo() { st = 'demo'; E = newAct(true); C = Cloth(); demoT = 0; demoW = false; E.setBend(false); hold = false; trail.length = 0; gph = null; resBox(null); ui(); }
  function toPlay(first) { st = 'play'; E = newAct(false); C = Cloth(); hold = false; resT = 0; trail.length = 0; gph = null; faceS = 'smile'; pops.length = 0; resBox(null); tries++; ui(); if (first && mode !== 'swing') press(); }
  function press() { // 左のボタン
    if (st === 'demo') { toPlay(true); return; } if (st === 'res') { if (performance.now() - resT > 450) toPlay(false); return; }
    E.act(); ui();
  }
  function bend(v) { if (v === hold) return; if (v && st === 'demo') toPlay(false); if (st === 'res') v = false; hold = v; if (st === 'play') { E.setBend(v); if (v && snd) SFX.tap(); } $('tbA').classList.toggle('dn', v); $('tbA').querySelector('b').textContent = v ? 'まげている' : 'まげる'; }
  const fmt = (v, d = 0) => v.toFixed(d);
  const WHY = {
    nobend: ['うでをまげて、体をちぢめよう', 'けったあと、「まげる」をおさないと、体が棒からはなれていきます。'],
    late: ['「まげる」を、もう少し早く', 'まげる前に、おなかが棒からはなれてしまいました。'], far: ['おなかが棒からはなれた', '足が上がりはじめたら、すぐに「まげる」。うでとおなかで棒に近づきます。'],
    soon: ['「まげる」が、少し早かった', '足をふり上げるいきおいがつく前に、ちぢんでしまいました。けって、ひと呼吸おいてから。'], early: ['のばすのが、少し早かった', 'まだ頭が下のときに、体をのばしました。足が棒をこえて、体が起きてくるまで「まげる」をおしたまま。'],
    weak: ['まわるいきおいが、あと少し', '足がうしろにあるときに「ける！」と、大きくふり上げられます。'], stop: ['いきおいが止まった', '真下をすぎてから上がるときに「まげる」、おりるときに「のばす」と、いきおいがふえます。'], time: ['時間です！', ''], ok: ['できた！', ''] };
  function onEv(k, d) {
    const j = joints(E.S), pop = (t, col, big) => pops.push({ t, col, big, x: j.head[0], y: j.head[1] + .3, a: 0 });
    if (k === 'kick') { SFX.kick(); puff(P.pt(E.S, P.PT.ankB)[0], 10, .8); } else if (k === 'on') { SFX.on(); pop('おなかが 棒についた', '#1c6e8c'); if (st === 'play') slow = .75; }
    else if (k === 'turn') { SFX.turn(d); pop(d + '回', '#c4442b', 1); flash = 1; } else if (k === 'air') SFX.jump(); else if (k === 'peak' && d > 25 && snd) SFX.creak(d / 45);
    else if (k === 'touch') { SFX.land(d.v); const n = Math.round(clamp(d.v * 11, 12, 60)); puff(d.x, n, d.v * .34); puff(d.x + .1, n >> 1, d.v * .3); if (!RM) shake = clamp(d.v * 1.3, 1, 7); if (E.land.ok === false) faceS = 'oops'; else faceS = 'try'; }
    else if (k === 'skill' && st === 'play') { if (!sv.got[d]) { sv.got[d] = 1; save(); zukan(); toast('📖 図かんに「' + skn[d][1] + '」'); SFX.skill(); } else sv.got[d]++; }
    else if (k === 'top') { SFX.ok(); faceS = 'happy'; pop('くるん！', '#c4442b', 1); } else if (k === 'miss') { SFX.miss(); faceS = 'oops'; }
    else if (k === 'end' && st === 'play') result(d);
  }
  let toastT = 0; function toast(t) { const b = $('tbToast'); b.textContent = t; b.classList.add('on'); clearTimeout(toastT); toastT = setTimeout(() => b.classList.remove('on'), 2600); }
  function result(r) {
    st = 'res'; resT = performance.now(); bend(false); let ti, sub = '', big, val, ok = false; const bk = mode + '_' + lv, old = sv.best[bk] || 0; sv.run++;
    if (mode === 'saka') {
      lastRun = { rec: E.rec, el: E.elAt, d: E.dMin, dInv: E.dInv, ok: r.ok, why: r.why, bt: E.bendT, kt: E.rec.findIndex(q => q.ph !== 'ready') }; ok = r.ok;
      if (r.ok) { streak++; const pE = clamp((165 - E.elAt) / 35, 0, 1) * 30, pD = clamp((.28 - (E.dInv === undefined ? .3 : E.dInv)) / .26, 0, 1) * 40, pT = clamp((2.1 - (E.topT - E.rec[Math.max(0, lastRun.kt)].t)) / 1.0, 0, 1) * 30; val = Math.round(pE + pD + pT); big = val + '点'; ti = streak > 1 ? 'できた！ れんぞく ' + streak + '回' : 'さかあがり、できた！'; sub = '頭が下のとき、おなかと棒は ' + fmt(E.dInv * 100) + 'cm、ひじは ' + fmt(E.elAt) + '度でした。'; if (streak > (sv.best['st_' + lv] || 0)) sv.best['st_' + lv] = streak; }
      else { streak = 0; const w = WHY[r.why] || WHY.weak; ti = 'おしい！ ' + w[0]; sub = w[1]; val = 0; big = E.turn > 60 ? fmt(Math.min(99, clamp((E.turn + 11) / 340, 0, 1) * 100)) + '%まで回れた' : ''; gph = missFrame(); }
      cmpReady();
    } else if (mode === 'swing') { val = r.pts || 0; ok = !!r.up; big = val + '点'; ti = r.up ? (Math.abs(r.bal) < .15 ? 'ぴたっ！ 着地せいこう' : '着地せいこう！') : 'しりもち。でも とんだ！'; sub = 'きょり ' + fmt(r.dist * 100) + 'cm ＋ しせい ' + r.pP + '点（ふれはば ' + fmt(r.amp) + '度）。' + (r.up ? '' : r.le > 25 ? 'うしろにたおれぎみ。もう少しあとで手をはなすと、体が起きます。' : '前のふりの、まん中へんで「とぶ！」がねらい目です。'); }
    else { val = r.turns; ok = r.turns > 0; big = val + '回転'; const w = WHY[r.why] || ['', '']; ti = r.why === 'time' ? '20秒で ' + val + '回転！' : val ? val + '回転！' + (r.up ? ' 着地もOK' : '') : 'あと ' + fmt(Math.max(1, 348 - E.best)) + '度で 1回転！'; sub = val ? '真下をすぎてから「まげる」、てっぺんをこえたら「のばす」。' : WHY.stop[1]; if (mode === 'mae' && !val && r.up) { ti = '前回りおり、できた！'; ok = true; } }
    const isBest = val > old; if (isBest) { sv.best[bk] = val; } save(); if (ok) { faceS = 'happy'; if (mode !== 'saka') SFX.ok(); } resBox({ ti, sub, big, best: isBest && old > 0, first: isBest && !old, ok }); ui();
  }
  function missFrame() { let b = null, m = -1; for (const q of E.rec) { if (q.ph !== 'kick' && q.ph !== 'on') continue; const t = q.th[2] / D; if (t > m) { m = t; b = q; } } if (!b) return null; const a = P.holdPt({ px: b.x, py: b.y, th: b.th }, HIP); return { px: b.x, py: b.y, th: b.th, d: Math.hypot(a[0] - b.bx, a[1] - b.by), a, bx: b.bx, by: b.by }; }
  function resBox(o) { const b = $('tbRes'); if (!o) { b.classList.remove('on'); return; } $('tbResT').textContent = o.ti; $('tbResB').textContent = o.big || ''; $('tbResS').textContent = o.sub; $('tbResN').textContent = o.best ? '🎉 自己ベスト！' : o.first ? '⭐ はじめての記録' : sv.best[mode + '_' + lv] ? 'ベスト ' + sv.best[mode + '_' + lv] + (mode === 'mae' || mode === 'ashi' ? '回転' : '点') : ''; b.classList.toggle('ok', !!o.ok); setTimeout(() => { if (st === 'res') b.classList.add('on'); }, 250); }
  function puff(x, n, v) { for (let i = 0; i < n && dust.length < 190; i++) { const a = Math.random() * Math.PI, q = Math.random(); dust.push({ x: x + (Math.random() - .5) * .25, y: .02, z: (Math.random() - .5) * .4, vx: Math.cos(a) * v * (.5 + q * 1.5), vy: Math.sin(a) * v * (.4 + q * .9), r: .02 + Math.random() * .055, a: 0, l: .5 + Math.random() * .9, g: Math.random() < .3 }); } }

  function size() { const r = cv.getBoundingClientRect(); DPR = Math.min(2, window.devicePixelRatio || 1); W = Math.max(280, r.width); Hh = Math.max(260, r.height); cv.width = Math.round(W * DPR); cv.height = Math.round(Hh * DPR); cv._w = W; makeBG(W, Hh, Math.min(DPR, 1.5)); V.w = W; V.h = Hh; camera(1); }
  function camera(k) { const hi = mode === 'swing', s0 = Hh * .80 / (hi ? 2.95 : 2.08), lim = W / (hi ? 2.85 : 1.86); const s = Math.min(s0, lim), cm = E ? P.com(E.S).x : 0; let tx = hi ? .04 : .02; if (hi && (E.ph === 'air' || E.ph === 'land' || st === 'res')) tx = clamp(cm - .25, .3, 3.2); V.s = k >= 1 ? s : lerp(V.s, s, k); camx = k >= 1 ? tx : lerp(camx, tx, k); V.cx = camx; V.cy = 0; V.gx = W * .47; V.gy = Hh * .895; }
  function hud() {
    let a, b, la, lb; const S = E.S;
    if (mode === 'saka') { const h = P.holdPt(S, HIP), d = Math.hypot(h[0] - S.bar.x, h[1] - S.bar.y); la = 'おなかと棒'; a = fmt(d * 100) + 'cm'; lb = 'ひじの角度'; b = fmt(180 - P.jq(S, 'el') / D) + '°'; }
    else if (mode === 'swing') { la = 'ふれはば'; a = fmt(Math.min(360, E.ph === 'go' ? Math.max(E.amp, Math.abs(E.phi || 0)) : E.ampMax)) + '°'; lb = E.ph === 'air' ? 'まわる速さ' : 'とんだ きょり'; b = E.ph === 'air' ? fmt(Math.abs((() => { const m = P.com(S); return P.spin(S, m.x, m.y, m.vx, m.vy).w; })()) / TAU, 1) + '回/秒' : E.land ? fmt(E.land.dist * 100) + 'cm' : '—'; }
    else { la = 'まわった数'; a = E.n + '回'; lb = 'のこり'; b = fmt(Math.max(0, PC.LIM - E.t)) + '秒'; }
    if (hud.a !== a) $('tbHa').textContent = hud.a = a; if (hud.b !== b) $('tbHb').textContent = hud.b = b; if (hud.la !== la) $('tbHla').textContent = hud.la = la; if (hud.lb !== lb) $('tbHlb').textContent = hud.lb = lb;
  }
  function ui() { const m = MT_[mode], b = $('tbB'); b.querySelector('b').textContent = st === 'res' ? 'もう1回' : (st === 'play' && m.go && E.ph !== 'ready') ? m.go : m.b; b.querySelector('small').textContent = st === 'res' ? 'すぐ はじまる' : (st === 'play' && m.go && E.ph !== 'ready') ? '手をはなして着地' : m.bs; $('tbDemo').hidden = st !== 'demo'; document.querySelectorAll('[data-m]').forEach(q => { const on = q.dataset.m === mode; q.classList.toggle('on', on); q.setAttribute('aria-pressed', on); }); document.querySelectorAll('[data-lv]').forEach(q => { const on = q.dataset.lv === lv; q.classList.toggle('on', on); q.setAttribute('aria-pressed', on); }); $('tbHow').innerHTML = HOW[mode]; }
  const HOW = PC.HOW;

  // ---------- 1コマすすめる ----------
  function demoStep() { // おてほん：E.want() のとおりにボタンをおすだけ。体の動きは、遊ぶときと同じ計算
    if (E.res) { demoT += P.DT; if (demoT > 1.5) toDemo(); return; } if (E.wantAct() && E.t > .75 && E.ph !== 'push' && !(mode === 'swing' && E.amp < 45)) { if (mode === 'swing') E.setBend(false); E.act(); demoB = 1; } if (E.ph !== 'push' && E.ph !== 'air' && E.ph !== 'land') { const w = E.want(); if (w !== demoW) { demoW = w; } E.setBend(w); } if ((mode === 'mae' || mode === 'ashi') && E.t > 13 && E.ph === 'go' && !E.res) toDemo();
  }
  const slowK = (X, l) => !LV[l].slow ? 1 : X.mode === 'saka' && X.ph === 'kick' && X.want() && !X.bend ? LV[l].slow : X.mode === 'swing' && X.wantAct() ? .15 : 1; // やさしい：「いま」の所だけ、時間をゆっくりにする
  let demoB = 0;
  function advance(dt) {
    const sp = LV[st === 'demo' ? 'n' : lv].sp * slow * (st === 'demo' ? .85 : 1); acc += Math.min(dt, .05) * sp; let n = 0; while (acc >= P.DT && n++ < 70) { acc -= P.DT; if (st === 'demo') demoStep(); E.tick(); if (E.ev.length) { const ev = E.ev; E.ev = []; for (const e of ev) onEv(e[0], e[1]); } }
    const tg = st === 'play' ? slowK(E, lv) : 1; slow = lerp(slow, tg, tg < slow ? .35 : .05); stepCloth(C, E.S, dt * sp); camera(.09); demoB *= .93;
    cue = ''; if (st === 'play' && lv !== 'h') { if (E.ph === 'ready') cue = mode === 'saka' && E.S.tgt.hiA > -16 ? '' : 'b'; else if (lv === 'e' || tries < 4) { const ld = .22 * LV[lv].sp, w = E.want(ld); if (w && !hold) cue = 'a'; else if (!w && hold) cue = 'u'; if (mode === 'swing' && E.wantAct(ld)) cue = 'b'; } }
    if (snd && wg) { const m = P.com(E.S), v = Math.hypot(m.vx, m.vy); wg.gain.setTargetAtTime(st === 'res' ? 0 : clamp((v - 1.6) * .035, 0, .14), AC.currentTime, .05); wg.f.frequency.setTargetAtTime(300 + v * 140, AC.currentTime, .05); }
    const f = E.S.fa + E.S.fb; if (f > 1500 && wasF < 1500 && E.ph !== 'land') puff(P.pt(E.S, P.PT.ankA)[0], 5, .5); wasF = f;
    const a = P.pt(E.S, P.PT.ankA); trail.push([a[0], a[1], 0]); for (const t of trail) t[2] += dt * sp; while (trail.length && (trail[0][2] > .34 || trail.length > 60)) trail.shift();
    for (let i = dust.length - 1; i >= 0; i--) { const d = dust[i]; d.a += dt * sp; if (d.a > d.l) { dust.splice(i, 1); continue; } const q = Math.exp(-3.2 * dt * sp); d.vx *= q; d.vy = d.vy * q - (d.g ? 5 : .5) * dt * sp; d.x += (d.vx - .12) * dt * sp; d.y = Math.max(.005, d.y + d.vy * dt * sp); }
    for (let i = pops.length - 1; i >= 0; i--) { pops[i].a += dt; if (pops[i].a > 1.1) pops.splice(i, 1); } shake *= .86; flash *= .92;
  }
  function drawScene() {
    c.setTransform(DPR, 0, 0, DPR, 0, 0); const S = E.S, b = S.bar, sx = shake > .3 ? (Math.random() - .5) * shake : 0, sy = shake > .3 ? (Math.random() - .5) * shake : 0; c.save(); c.translate(sx, sy);
    const bx = clamp((BG.w - W) * .42 + camx * W * .045, 0, BG.w - W); c.drawImage(BG.cv, -bx, 0, BG.w, BG.h);
    // 足もとの砂場と、きょりのめもり
    const s = V.s, sg = c.createLinearGradient(0, V.Y(0, .55), 0, V.Y(0, -.75)); sg.addColorStop(0, 'rgba(255,228,180,.0)'); sg.addColorStop(.35, 'rgba(255,226,176,.45)'); sg.addColorStop(1, 'rgba(255,214,160,.10)'); c.fillStyle = sg; c.beginPath(); c.ellipse(V.X(mode === 'swing' ? 1 : 0), V.Y(0, -.05), s * (mode === 'swing' ? 3.1 : 1.7), s * .19, 0, 0, TAU); c.fill();
    if (mode === 'swing') { c.textAlign = 'center'; c.textBaseline = 'middle'; for (let i = 0; i <= 8; i++) { const x = i * .5, X0 = V.X(x, .32), X1 = V.X(x, -.42), y0 = V.Y(0, .32), y1 = V.Y(0, -.42); c.strokeStyle = 'rgba(255,255,255,' + (i % 2 ? .4 : .8) + ')'; c.lineWidth = i % 2 ? 1.5 : 2.6; c.beginPath(); c.moveTo(X0, y0); c.lineTo(X1, y1); c.stroke(); if (i % 2 === 0 && i) { c.font = '800 ' + Math.max(11, s * .11) + 'px ' + FONT; c.fillStyle = 'rgba(70,35,50,.9)'; c.fillText(i / 2 + 'm', X1 - 2, Math.min(Hh - 7, y1 + 9)); } } }
    // となりの低い鉄棒（おく）
    const nb = { x: 0, y: 0, ox: 0, oy: 0 }, z2 = 2 * BL; nb.ox = nb.x = 0; nb.oy = nb.y = mode === 'swing' ? 1.35 : .78; c.save(); const VV = Object.create(V); VV.X = (x, z = 0) => V.X(x, z + z2); VV.Y = (y, z = 0) => V.Y(y, z + z2); post(c, VV, 0, BL, nb.oy); barLine(c, VV, nb, BL, -BL); c.restore();
    barShadow(c, V, b); drawShadow(c, V, S, .27);
    post(c, V, b.ox, BL, b.oy); barLine(c, V, b, BL, .0);
    ring(S, b);
    if (trail.length > 3 && !RM) { const v = P.vel(S, P.PT.ankA), q = clamp((Math.hypot(v[0], v[1]) - 2.2) / 4, 0, 1); if (q > 0) { const A = [], B = []; trail.forEach((p, i) => { const n = trail[Math.min(i + 1, trail.length - 1)], o = trail[Math.max(i - 1, 0)], dx = n[0] - o[0], dy = n[1] - o[1], l = Math.hypot(dx, dy) || 1, w = .055 * i / trail.length; A.push([V.X(p[0] - dy / l * w), V.Y(p[1] + dx / l * w)]); B.unshift([V.X(p[0] + dy / l * w), V.Y(p[1] - dx / l * w)]); }); const t0 = trail[0], t1 = trail[trail.length - 1], g = c.createLinearGradient(V.X(t0[0]), V.Y(t0[1]), V.X(t1[0]), V.Y(t1[1])); g.addColorStop(0, 'rgba(255,246,214,0)'); g.addColorStop(1, 'rgba(255,246,214,' + .62 * q + ')'); c.fillStyle = g; c.beginPath(); A.concat(B).forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); c.closePath(); c.fill(); } }
    let fa = faceS; if (st !== 'res' && E.ph !== 'top' && E.ph !== 'land') fa = E.ph === 'back' ? 'oops' : (E.bend || E.ph === 'kick') ? 'try' : 'smile';
    const gg = gph && st === 'res' && performance.now() - resT > 350; c.save(); if (gg) c.globalAlpha = .28; drawKid(c, V, S, { C, face: fa }); c.restore();
    barLine(c, V, b, -.0, -BL); { // 手前の手は、棒の上にかさねる
      if (S.grip && !gg) { const h = [V.X(S.px, -.155), V.Y(S.py, -.155)], r = .031 * s; const g = c.createRadialGradient(h[0] + r * .4, h[1] - r * .4, 1, h[0], h[1], r); g.addColorStop(0, '#ffdcb6'); g.addColorStop(1, '#d9966f'); c.fillStyle = g; c.beginPath(); c.arc(h[0], h[1], r, 0, TAU); c.fill(); c.strokeStyle = 'rgba(120,60,40,.6)'; c.lineWidth = Math.max(.8, .006 * s); for (let i = -1; i < 2; i++) { c.beginPath(); c.moveTo(h[0] + i * r * .45, h[1] - r * .5); c.lineTo(h[0] + i * r * .45, h[1] + r * .45); c.stroke(); } } }
    post(c, V, b.ox, -BL, b.oy);
    if (S.assist && st !== 'res') { const h = P.pt(S, P.PT.hip), x = V.X(h[0]), y = V.Y(h[1]) + .10 * s; arrow(c, x, y + .34 * s, x, y + .03 * s, '#2b8a5f', 5); tag(c, x, y + .43 * s, 'おてつだいの手', '#1f6b49', 11); }
    if (gg) { drawKid(c, V, gph, { face: 'try' }); const x1 = V.X(gph.a[0]), y1 = V.Y(gph.a[1]), x2 = V.X(gph.bx), y2 = V.Y(gph.by); if (gph.d > .06) { arrow(c, (x1 + x2) / 2, (y1 + y2) / 2, x1, y1, '#ff3b30', 4); arrow(c, (x1 + x2) / 2, (y1 + y2) / 2, x2, y2, '#ff3b30', 4); tag(c, (x1 + x2) / 2, Math.max(16, Math.min(y1, y2) - 24), 'おなかと棒が ' + fmt(gph.d * 100) + 'cm', '#c4221a', 13); } }
    for (const d of dust) { const u = d.a / d.l, x = V.X(d.x, d.z), y = V.Y(d.y, d.z), r = (d.g ? .008 : d.r * (1 + u * 2.4)) * s; if (d.g) { c.fillStyle = 'rgba(140,86,60,' + (1 - u) + ')'; c.fillRect(x, y, r * 1.6, r * 1.6); } else { const g = c.createRadialGradient(x + r * .3, y - r * .3, 0, x, y, r); g.addColorStop(0, 'rgba(255,232,190,' + .55 * (1 - u) + ')'); g.addColorStop(1, 'rgba(214,160,120,0)'); c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); } }
    for (const p of pops) { const u = p.a / 1.1, k = p.big ? 1 + .5 * Math.exp(-p.a * 9) : 1; c.globalAlpha = 1 - ease((u - .6) / .4); c.font = '900 ' + (p.big ? 30 : 15) * k + 'px ' + FONT; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round'; c.lineWidth = 6; c.strokeStyle = '#fffaf0'; const x = clamp(V.X(p.x), 70, W - 70), y = p.big ? Math.max(mode === 'mae' || mode === 'ashi' ? 112 : 82, V.Y(p.y) - u * 26) : 100 - u * 12; c.strokeText(p.t, x, y); c.fillStyle = p.col; c.fillText(p.t, x, y); c.globalAlpha = 1; }
    c.restore(); const g = c.createRadialGradient(W / 2, Hh * .5, Hh * .45, W / 2, Hh * .5, Math.max(W, Hh) * .8); g.addColorStop(0, 'rgba(50,20,50,0)'); g.addColorStop(1, 'rgba(50,20,50,.30)'); c.fillStyle = g; c.fillRect(0, 0, W, Hh);
  }
  // 重心の通り道と「ここで まげる」の帯
  function ring(S, b) {
    const m = P.com(S), s = V.s, cx = V.X(b.ox), cy = V.Y(b.oy); if (E.ph === 'land' || E.ph === 'drop' || E.ph === 'back') return;
    if (mode !== 'saka' && E.ph !== 'air' && E.ph !== 'push') { const r = (mode === 'swing' ? 1.02 : .42) * s, dr = mode === 'mae' ? -1 : 1, a = q => Math.PI / 2 - q * D * dr; if (lv !== 'h' || st === 'demo') { const on = E.want(st === 'demo' ? 0 : .22 * LV[lv].sp), a0 = a(mode === 'swing' ? -4 : mode === 'ashi' ? 5 : -12), a1 = a(mode === 'swing' ? 76 : 112); c.lineCap = 'butt'; c.strokeStyle = on ? 'rgba(70,200,130,.85)' : 'rgba(255,255,255,.42)'; c.lineWidth = s * (mode === 'swing' ? .10 : .055); c.beginPath(); c.arc(cx, cy, r, a0, a1, dr > 0); c.stroke(); if (mode === 'swing') { c.font = '800 12px ' + FONT; c.fillStyle = '#fff'; c.textAlign = 'center'; c.textBaseline = 'middle'; const am = a(56), tx = cx + Math.cos(am) * (r + .22 * s), ty = cy + Math.sin(am) * (r + .22 * s); c.save(); c.shadowColor = 'rgba(60,20,50,.8)'; c.shadowBlur = 4; c.fillText('ここで まげる', tx, ty); c.restore(); } } }
    const x = V.X(m.x), y = V.Y(m.y); if (st !== 'demo' && lv === 'h') return; ring.m = [x, y];
  }
  function drawCom() { if (!ring.m || (gph && st === 'res') || E.ph === 'land' || lv === 'h' && st !== 'demo') return; const m = P.com(E.S), x = V.X(m.x), y = V.Y(m.y), r = .035 * V.s; c.save(); c.globalAlpha = .9; c.fillStyle = '#fff'; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); c.fillStyle = '#1b1b28'; for (let i = 0; i < 2; i++) { c.beginPath(); c.moveTo(x, y); c.arc(x, y, r, i * Math.PI, i * Math.PI + Math.PI / 2); c.fill(); } c.strokeStyle = '#1b1b28'; c.lineWidth = 1.4; c.beginPath(); c.arc(x, y, r, 0, TAU); c.stroke(); c.restore(); }
  let cu = '';
  function loop(t) {
    requestAnimationFrame(loop); const dt = Math.min(.05, (t - last) / 1000 || 0); last = t; if (!run || !vis || document.hidden) return;
    advance(dt); drawScene(); drawCom(); hud(); const A = $('tbA'), B = $('tbB'); if (st === 'demo') { A.classList.toggle('dm', E.bend); B.classList.toggle('dm', demoB > .3); } else { A.classList.remove('dm'); B.classList.remove('dm'); }
    if (cue !== cu) { cu = cue; A.classList.toggle('cue', cue === 'a'); A.classList.toggle('rel', cue === 'u'); B.classList.toggle('cue', cue === 'b'); $('tbTip').textContent = cue === 'a' ? 'いま、まげる！' : cue === 'u' ? 'はなして、のばす！' : cue === 'b' ? (mode === 'swing' ? 'いま、とぶ！' : mode === 'saka' ? '足がうしろ。いま、ける！' : 'スタートをおす') : ''; }
  }

//REST
  // ---------- くらべる（コマ送り） ----------
  function runModel() { const A = Act('saka', { str: 1, fr: .22, phase: 0 }); let g = 0; while (!A.res && g++ < 1200 * 6) { if (A.ph === 'ready' && A.t > .35 && Math.sin(A.t * TAU / PC.SWAY) < -.85) A.act(); A.setBend(A.want()); A.tick(); } return { rec: A.rec, el: A.elAt, d: A.dMin, dInv: A.dInv, ok: !!(A.res && A.res.ok), kt: A.rec.findIndex(q => q.ph !== 'ready'), bt: A.bendT }; }
  let ci = 0, cplay = false, cacc = 0, cc = null, cx2 = null, CV = null, cT = 0; const N0 = 78; // コマ数（1コマ＝1/60秒）
  function cmpSize() { cc = $('tbCmp'); cx2 = cc.getContext('2d'); const r = cc.getBoundingClientRect(); if (!r.width) return; cc.width = Math.round(r.width * DPR); cc.height = Math.round(r.height * DPR); cc._w = r.width; cc._h = r.height; CV = View(r.width, r.height); }
  const at = (R, i) => R.rec[clamp(R.kt - 6 + i, 0, R.rec.length - 1)], rq = q => ({ px: q.x, py: q.y, th: q.th });
  const gapOf = q => { const a = P.holdPt(rq(q), HIP); return { d: Math.hypot(a[0] - q.bx, a[1] - q.by), a }; };
  function cmpReady() { ci = Math.min(N0 - 1, 34); $('tbCr').value = ci; cplay = true; ci = 0; cacc = 0; cmpDraw(); }
  function cmpDraw() {
    if (!model || !cc || !cc._w) return; const g = cx2, w = cc._w, h = cc._h, s = Math.min(h / 2.15, w / 2.0); g.setTransform(DPR, 0, 0, DPR, 0, 0); g.clearRect(0, 0, w, h); const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, '#fdf1e0'); q.addColorStop(1, '#f3d8be'); g.fillStyle = q; g.fillRect(0, 0, w, h);
    CV.s = s; CV.cx = .02; CV.cy = 0; CV.gx = w * .48; CV.gy = h * .93; g.fillStyle = '#d9a981'; g.fillRect(0, CV.Y(0), w, h); g.fillStyle = 'rgba(90,50,60,.18)'; g.fillRect(0, CV.Y(0), w, 2);
    const me = lastRun, a = at(model, ci), A = rq(a), bx = CV.X(a.bx), by = CV.Y(a.by); g.strokeStyle = '#6b7488'; g.lineWidth = .05 * s; g.beginPath(); g.moveTo(CV.X(0), CV.Y(0)); g.lineTo(bx, by); g.globalAlpha = .28; g.stroke(); g.globalAlpha = 1;
    g.save(); g.globalAlpha = me ? .55 : 1; if (me) drawKid(g, CV, A, { flat: '#2f7fb8' }); else drawKid(g, CV, A, { face: 'try', C: null }); g.restore();
    let gm = null; if (me) { const b = at(me, ci); drawKid(g, CV, rq(b), { face: 'try', C: null }); gm = gapOf(b); }
    g.fillStyle = '#48505f'; g.beginPath(); g.arc(bx, by, .03 * s, 0, TAU); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(bx + .008 * s, by - .010 * s, .010 * s, 0, TAU); g.fill();
    const mo = gapOf(a), ln = (z, col) => { g.strokeStyle = col; g.lineWidth = 3; g.setLineDash([5, 4]); g.beginPath(); g.moveTo(bx, by); g.lineTo(CV.X(z.a[0]), CV.Y(z.a[1])); g.stroke(); g.setLineDash([]); }; ln(mo, '#1f6fa8'); if (gm) ln(gm, '#d2351f');
    const el = q => 180 - P.jq({ th: q.th }, 'el') / D; $('tbCm').innerHTML = '<b style="color:#1f6fa8">おてほん</b> すきま ' + fmt(mo.d * 100) + 'cm・ひじ ' + fmt(el(a)) + '°'; $('tbCy').innerHTML = me ? '<b style="color:#c4351f">あなた</b> すきま ' + fmt(gm.d * 100) + 'cm・ひじ ' + fmt(el(at(me, ci))) + '°' : '<b style="color:#c4351f">あなた</b> さかあがりを1回すると、ここに重なります';
    const T = a.th[2] / D, ph = ci < 6 ? '① かまえ' : T < 40 ? '② ける・足をふり上げる' : T < 165 ? '③ ちぢんで、おなかを棒へ' : T < 285 ? '④ 棒をまわる' : '⑤ のばして、体を起こす'; $('tbCp').textContent = ph + '（けってから ' + fmt(Math.max(0, (ci - 6) / 60), 2) + '秒）';
    $('tbCr').value = ci;
  }
  // ---------- 図かん ----------
  function zukan() {
    const box = $('tbZu'); box.textContent = ''; let n = 0; SK.forEach(k => { const got = !!sv.got[k[0]]; if (got) n++; const d = document.createElement('div'); d.className = 'tb-card' + (got ? ' got' : ''); const q = document.createElement('canvas'); q.width = 176; q.height = 152; q.setAttribute('aria-hidden', 'true'); const b = document.createElement('b'), s = document.createElement('small'); b.textContent = got ? k[1] : '？？？'; s.textContent = got ? k[2] : 'ヒント：' + k[3]; d.append(q, b, s); box.append(d); card(q, k, got); }); $('tbZn').textContent = n + ' / ' + SK.length;
  }
  function card(q, k, got) { const g = q.getContext('2d'), p = k[4], S = P.make({ py: 1 }); q._w = 176; const j = p[1], o = { el: j[0], sh: j[1], hiA: j[2], hiB: j[3], knA: j[4], knB: j[5], ne: 0 }; P.setJ(S, p[0], o); const V2 = View(176, 152), m = P.com(S); V2.s = 82; V2.gx = 88; V2.gy = 78; V2.cx = lerp(m.x, 0, .35); V2.cy = lerp(m.y, 1, .35); const w = g.createLinearGradient(0, 0, 0, 152); if (got) { w.addColorStop(0, '#8a74a6'); w.addColorStop(.7, '#f7b07e'); w.addColorStop(1, '#ffe0a0'); } else { w.addColorStop(0, '#ddd6cf'); w.addColorStop(1, '#ece6dc'); } g.fillStyle = w; g.fillRect(0, 0, 176, 152); const air = p[2]; const X0 = V2.X(0), Y0 = V2.Y(1); if (!air) { g.strokeStyle = got ? '#3f6c92' : '#b5aea6'; g.lineWidth = 5; g.beginPath(); g.moveTo(X0, Y0); g.lineTo(X0, 152); g.stroke(); } drawKid(g, V2, S, got ? { face: 'happy', C: null } : { flat: '#a9a29b' }); if (!air) { g.fillStyle = got ? '#48505f' : '#8d867f'; g.beginPath(); g.arc(X0, Y0, 5, 0, TAU); g.fill(); } }

  // ---------- 実験 ----------
  const X1 = PC.X1; let lab = 0; const LC = [null, null, null], L1 = { u: 0, a: 0, turns: 0 }, L2 = { run: null, lines: {}, w: 0 }, L3 = { v: .1 };
  const mixQ = (a, b, u) => { const o = {}; for (const k in a) o[k] = lerp(a[k], b[k], u); return o; };
  function labI(u) { const S = P.make({ px: 0, py: 0 }); P.setJ(S, 0, mixQ(X1.a, X1.b, u)); const m = P.com(S); return { S, m, I: P.spin(S, m.x, m.y).I }; }
  function labSize() { ['lb1', 'lb2', 'lb3'].forEach((id, i) => { const q = $(id), r = q.getBoundingClientRect(); if (!r.width) return; q.width = Math.round(r.width * DPR); q.height = Math.round(r.height * DPR); q._w = r.width; q._h = r.height; LC[i] = { g: q.getContext('2d'), w: r.width, h: r.height, V: View(r.width, r.height) }; }); }
  const bgL = (o) => { const g = o.g; g.setTransform(DPR, 0, 0, DPR, 0, 0); const q = g.createLinearGradient(0, 0, 0, o.h); q.addColorStop(0, '#33406f'); q.addColorStop(1, '#8a6f9c'); g.fillStyle = q; g.fillRect(0, 0, o.w, o.h); return g; };
  const I0_ = labI(0).I, L0_ = I0_ * X1.w0;
  function lab1(dt) {
    const o = LC[0]; if (!o) return; const r = labI(L1.u), w = L0_ / r.I; L1.a += w * dt; const g = bgL(o), s = o.h / 2.25, cx = o.w * .29, cy = o.h * .5, RR = Math.min(s * .84, cx - 8); const S = P.make({ px: 0, py: 0 }), q = mixQ(X1.a, X1.b, L1.u); P.setJ(S, L1.a / D, q); const m = P.com(S); o.V.s = s; o.V.cx = m.x; o.V.cy = m.y; o.V.gx = cx; o.V.gy = cy;
    g.strokeStyle = 'rgba(255,255,255,.22)'; g.lineWidth = 2; g.beginPath(); g.arc(cx, cy, RR, 0, TAU); g.stroke(); drawKid(g, o.V, S, { face: 'smile', C: null }); g.strokeStyle = '#ffd36b'; g.fillStyle = '#ffd36b'; const len = clamp(w / 14, .1, 1) * 2.6, r2 = RR; g.lineWidth = 6; g.beginPath(); g.arc(cx, cy, r2, -.3 - len * .0, -.3 - len, true); g.stroke(); const a = -.3 - len, ax = cx + Math.cos(a) * r2, ay = cy + Math.sin(a) * r2; g.beginPath(); g.moveTo(ax + Math.sin(a) * 15, ay - Math.cos(a) * 15); g.lineTo(ax + Math.cos(a) * 11, ay + Math.sin(a) * 11); g.lineTo(ax - Math.cos(a) * 11, ay - Math.sin(a) * 11); g.fill();
    const bx = o.w * .60, bw = o.w * .36, bar = (y, t, v, k, col, tx) => { g.font = '800 12px ' + FONT; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.fillStyle = '#fff'; g.fillText(t, bx, y); g.textAlign = 'right'; g.fillText(tx, bx + bw, y + 31); g.fillStyle = 'rgba(255,255,255,.18)'; g.fillRect(bx, y + 6, bw, 10); g.fillStyle = col; g.fillRect(bx, y + 6, bw * clamp(k, 0, 1), 10); };
    bar(o.h * .16, '回りにくさ I', r.I, r.I / I0_, '#8fd0ff', fmt(r.I, 2) + ' kg·m²'); bar(o.h * .44, '回る速さ ω', w, w / (X1.w0 * 4.6), '#ffd36b', fmt(w / TAU, 2) + ' 回/秒'); bar(o.h * .72, 'いきおい L＝I×ω', L0_, .5, '#8ce0a8', fmt(r.I * w, 1) + '（同じ）');
    $('l1o').innerHTML = '体をのばしたときとくらべて、回りにくさは <b>' + fmt(r.I / I0_, 2) + '倍</b>、回る速さは <b>' + fmt(I0_ / r.I, 2) + '倍</b>。かけ算した「いきおい」は、ずっと同じです。';
  }
  const PLN = PC.PLN;
  function l2start(i) { const A = Act('swing', { amp: PC.AMP0, fr: .32 }); L2.run = { i, A, e0: null, raw: [], pts: [], t: 0 }; L2.w = i; document.querySelectorAll('[data-pl]').forEach(b => b.classList.toggle('on', +b.dataset.pl === i)); }
  function lab2(dt) {
    const o = LC[1]; if (!o) return; if (!L2.run) l2start(1); const R = L2.run, A = R.A;
    if (A.t < X1.T2) { let n = Math.min(75, Math.round(Math.min(dt, .04) * 1.6 / P.DT)); while (n-- > 0 && A.t < X1.T2) { const p = PLN[R.i], f = A.dir > 0; A.setBend(p[2] === 'never' ? false : p[2] === 'low' ? f && A.phi > -6 && A.phi < 78 : p[2] === 'back' ? !f && A.phi > -78 && A.phi < 6 : f && A.phi < -2); A.tick(); A.ev.length = 0; if (R.pts.length < A.t / .06) { const e = P.energy(A.S); if (R.e0 === null) { const Z = P.make({ py: PC.HB2 }); Z.bar.y = Z.bar.oy = PC.HB2; P.setJ(Z, 0, PC.POSE.swing.off); R.e0 = P.energy(Z).u; } R.raw.push(e.k + e.u - R.e0); const z = R.raw.slice(-17); R.pts.push([A.t, z.reduce((a, b) => a + b, 0) / z.length]); } } if (A.t >= X1.T2) { L2.lines[R.i] = { pts: R.pts, amp: A.amp }; l2txt(); } }
    const g = bgL(o), s = o.h / 3.35, V2 = o.V; V2.s = s; V2.cx = 0; V2.cy = PC.HB2; V2.gx = Math.min(o.w * .24, s * 1.45); V2.gy = o.h * .52; const x0 = V2.X(0), y0 = V2.Y(PC.HB2); g.strokeStyle = '#a9b6d6'; g.lineWidth = 4; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x0, o.h); g.stroke(); drawKid(g, V2, A.S, { face: A.bend ? 'try' : 'smile', C: null }); g.fillStyle = '#e8ecf5'; g.beginPath(); g.arc(x0, y0, 5, 0, TAU); g.fill();
    const L = o.w * .50, Rr = o.w - 10, T = 26, B = o.h - 24, my = X1.EM; g.strokeStyle = 'rgba(255,255,255,.35)'; g.lineWidth = 1; g.beginPath(); g.moveTo(L, T); g.lineTo(L, B); g.lineTo(Rr, B); g.stroke(); g.font = '700 11px ' + FONT; g.fillStyle = '#fff'; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.fillText('エネルギー J（1秒の平均）', L, T - 10); g.textAlign = 'right'; g.fillText(X1.T2 + '秒', Rr, B + 15); g.textAlign = 'left'; g.fillText('0', L, B + 15);
    for (let v = 100; v <= my; v += 100) { const y = B - (B - T) * v / my; g.strokeStyle = 'rgba(255,255,255,.12)'; g.beginPath(); g.moveTo(L, y); g.lineTo(Rr, y); g.stroke(); g.textAlign = 'right'; g.fillStyle = 'rgba(255,255,255,.75)'; g.fillText(v, L - 4, y + 4); }
    const pl = (p, col, w) => { g.strokeStyle = col; g.lineWidth = w; g.lineJoin = 'round'; g.beginPath(); p.forEach((q, i) => { const x = L + (Rr - L) * q[0] / X1.T2, y = B - (B - T) * clamp(q[1] / my, 0, 1); i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.stroke(); }; for (const k in L2.lines) if (+k !== R.i) { g.globalAlpha = .6; pl(L2.lines[k].pts, PLN[k][1], 2); g.globalAlpha = 1; } pl(R.pts, PLN[R.i][1], 3);
  }
  function l2txt() { const r = PLN.map((p, i) => L2.lines[i] ? '<li><i style="background:' + p[1] + '"></i>' + p[0] + '：' + X1.T2 + '秒後のふれはば <b>' + fmt(L2.lines[i].amp) + '度</b></li>' : '').join(''); $('l2o').innerHTML = r ? '<ul>' + r + '</ul>' : ''; }
  function l3calc(u) { // うでと足のまげぐあいだけを変える。重心が棒の真横に来る向きまで、体ごと回してくらべる（いちばん力がいる向き）
    const S = P.make({ px: 0, py: 1.05 }), q = { el: lerp(6, 64, u), sh: lerp(60, 212, u), hiA: lerp(60, 100, u), hiB: lerp(52, 92, u), knA: lerp(6, 40, u), knB: lerp(10, 46, u), ne: 20 }; P.setJ(S, 90, q); let m = P.com(S); P.setJ(S, 90 + 90 - Math.atan2(m.x, 1.05 - m.y) / D, q); m = P.com(S); return { S, m, d: Math.abs(m.x), tq: PC.M * PC.G * Math.abs(m.x) };
  }
  function lab3() {
    const o = LC[2]; if (!o) return; const r = l3calc(L3.v), g = bgL(o), V2 = o.V, s = Math.min(o.h / 1.55, o.w / 2.0); V2.s = s; V2.cx = 0; V2.cy = 1.05; V2.gx = o.w * .40; V2.gy = o.h * .55; const x0 = V2.X(0), y0 = V2.Y(1.05); g.strokeStyle = '#a9b6d6'; g.lineWidth = 5; g.globalAlpha = .5; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x0, o.h); g.stroke(); g.globalAlpha = 1; drawKid(g, V2, r.S, { face: 'try', C: null }); g.fillStyle = '#fff'; g.beginPath(); g.arc(x0, y0, 6, 0, TAU); g.fill();
    const mx = V2.X(r.m.x), my = V2.Y(r.m.y); g.strokeStyle = '#ffd36b'; g.setLineDash([5, 4]); g.lineWidth = 2; g.beginPath(); g.moveTo(x0, y0 - .42 * s); g.lineTo(x0, y0 + .5 * s); g.moveTo(mx, y0 - .42 * s); g.lineTo(mx, my); g.stroke(); g.setLineDash([]); g.lineWidth = 3; g.beginPath(); g.moveTo(x0, y0 - .36 * s); g.lineTo(mx, y0 - .36 * s); g.stroke(); arrow(g, mx, my, mx, my + .46 * s, '#ff7a5c', 5); g.fillStyle = '#fff'; g.beginPath(); g.arc(mx, my, 6, 0, TAU); g.fill(); g.fillStyle = '#ff7a5c'; g.beginPath(); g.arc(mx, my, 3.4, 0, TAU); g.fill(); tag(g, (x0 + mx) / 2, y0 - .47 * s, '横のきょり ' + fmt(r.d * 100) + 'cm', '#7a4a00', 12); tag(g, mx + 8, Math.min(o.h - 14, my + .56 * s), '重さ ' + fmt(PC.M * PC.G) + ' N', '#b03a20', 12);
    const bx = o.w - 34, H = o.h - 60; g.fillStyle = 'rgba(255,255,255,.2)'; g.fillRect(bx, 34, 18, H); const k = clamp(r.tq / l3calc(0).tq, 0, 1); g.fillStyle = mixc('#8ce0a8', '#ff7a5c', k); g.fillRect(bx, 34 + H * (1 - k), 18, H * k); g.font = '800 11px ' + FONT; g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.fillText('ひつような力', bx - 6, 20);
    $('l3o').innerHTML = '棒のまわりに体を持ち上げておくのに、<b>' + fmt(r.tq) + ' N·m</b> の回す力がいります（重さ ' + fmt(PC.M * PC.G) + ' N × ' + fmt(r.d, 2) + ' m）。うでをのばしたときの <b>' + fmt(r.tq / l3calc(0).tq * 100) + '%</b> です。';
  }
  function setLab(i) { lab = i; [0, 1, 2].forEach(k => { $('lab' + k).hidden = k !== i; }); document.querySelectorAll('[data-lab]').forEach(b => { const on = +b.dataset.lab === i; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }); labSize(); if (i === 2) lab3(); }
  let labVis = false, cmpVis = false, lt = 0;
  function loop2(t) { requestAnimationFrame(loop2); const dt = Math.min(.05, (t - lt) / 1000 || 0); lt = t; if (document.hidden) return; if (cmpVis && cplay) { cacc += dt * 60 * .4; if (cacc >= 1) { ci += Math.floor(cacc); cacc %= 1; if (ci >= N0) { ci = 0; } cmpDraw(); } } if (labVis && !RM || labVis && lab === 1) { if (lab === 0) lab1(dt); else if (lab === 1) lab2(dt); } }

  // ---------- 操作 ----------
  const setMode = m => { mode = m; streak = 0; tries = 0; $('tbCmpBox').hidden = m !== 'saka'; toDemo(); camera(1); if (m === 'saka') { cmpSize(); cmpDraw(); } };
  const setLv = l => { lv = l; sv.lv = l; streak = 0; save(); if (st === 'play') toPlay(false); ui(); };
  const A_ = $('tbA'), B_ = $('tbB'), held = new Set();
  const snc = () => bend(held.size > 0);
  A_.addEventListener('pointerdown', e => { e.preventDefault(); try { A_.setPointerCapture(e.pointerId); } catch (x) { } held.add(e.pointerId); snc(); }); for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) A_.addEventListener(n, e => { held.delete(e.pointerId); snc(); }); window.addEventListener('blur', () => { held.clear(); snc(); });
  B_.addEventListener('pointerdown', e => { e.preventDefault(); press(); }); for (const b of [A_, B_]) b.addEventListener('contextmenu', e => e.preventDefault()); B_.addEventListener('click', e => { if (e.detail === 0) press(); });
  let td = null; cv.addEventListener('pointerdown', e => { td = [e.clientX, e.clientY]; }); cv.addEventListener('pointerup', e => { if (td && Math.hypot(e.clientX - td[0], e.clientY - td[1]) < 12 && (st !== 'play' || E.ph === 'ready')) press(); td = null; });
  document.addEventListener('keydown', e => { const t = e.target.tagName; if (e.ctrlKey || e.metaKey || e.altKey || t === 'INPUT' || t === 'TEXTAREA' || t === 'SELECT' || !vis) return; if (e.code === 'Space') { e.preventDefault(); if (!e.repeat) { held.add('k'); snc(); } } else if (e.key === 'Enter' && t !== 'BUTTON' && t !== 'A' && t !== 'SUMMARY' && !e.repeat) { e.preventDefault(); press(); } }); document.addEventListener('keyup', e => { if (e.code === 'Space') { held.delete('k'); snc(); } });
  document.querySelectorAll('[data-m]').forEach(b => b.addEventListener('click', () => setMode(b.dataset.m))); document.querySelectorAll('[data-lv]').forEach(b => b.addEventListener('click', () => setLv(b.dataset.lv)));
  $('tbSnd').addEventListener('click', () => { snd = !snd && audio() !== false; if (!snd && wg) wg.gain.value = 0; $('tbSnd').textContent = snd ? '🔊' : '🔇'; $('tbSnd').setAttribute('aria-pressed', snd); if (snd) SFX.on(); }); $('tbPau').addEventListener('click', () => { run = !run; $('tbPau').textContent = run ? '⏸' : '▶'; $('tbPau').setAttribute('aria-pressed', !run); });
  $('tbResX').addEventListener('click', () => { const b = $('tbCmpBox'); (mode === 'saka' ? b : $('tbZuBox')).scrollIntoView({ behavior: RM ? 'auto' : 'smooth', block: 'center' }); });
  $('tbCr').max = N0 - 1; $('tbCr').addEventListener('input', () => { cplay = false; $('tbCk').textContent = '▶ うごかす'; ci = +$('tbCr').value; cmpDraw(); }); const stepC = d => { cplay = false; $('tbCk').textContent = '▶ うごかす'; ci = clamp(ci + d, 0, N0 - 1); cmpDraw(); }; $('tbC0').addEventListener('click', () => stepC(-1)); $('tbC1').addEventListener('click', () => stepC(1)); $('tbCk').addEventListener('click', () => { cplay = !cplay; $('tbCk').textContent = cplay ? '⏸ とめる' : '▶ うごかす'; });
  document.querySelectorAll('[data-lab]').forEach(b => b.addEventListener('click', () => setLab(+b.dataset.lab))); $('l1s').addEventListener('input', e => { L1.u = +e.target.value / 100; if (RM) lab1(.02); }); $('l3s').addEventListener('input', e => { L3.v = +e.target.value / 100; lab3(); }); document.querySelectorAll('[data-pl]').forEach(b => b.addEventListener('click', () => l2start(+b.dataset.pl)));
  // シェア
  const shareText = () => { const p = [], u = ['', '回転']; MODES.forEach(m => { const b = Math.max(...Object.keys(LV).map(l => sv.best[m + '_' + l] || 0)); if (b) p.push(MT_[m].nm + ' ' + b + (m === 'mae' || m === 'ashi' ? '回転' : '点')); }); return (p.length ? 'てつぼうの記録：' + p.join('・') + '。' : '') + 'わざ図かん ' + $('tbZn').textContent + '｜てつぼう シミュレーター'; };
  const fl = s => { const b = $('copyBtn'), o = '結果をコピー'; b.textContent = s; setTimeout(() => b.textContent = o, 1600); };
  $('shareBtn').addEventListener('click', () => window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(location.origin + location.pathname) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'));
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); fl('コピーしました'); } catch (e) { fl('コピーできませんでした'); } });

  let rz = 0, lw = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { if (Math.abs(innerWidth - lw) < 2) return; lw = innerWidth; size(); cmpSize(); cmpDraw(); labSize(); if (lab === 2) lab3(); }, 150); }); lw = innerWidth;
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => es.forEach(e => { if (e.target === cv) vis = e.isIntersecting; else if (e.target.id === 'tbCmp') cmpVis = e.isIntersecting; else labVis = e.isIntersecting; })); io.observe(cv); io.observe($('tbCmp')); io.observe($('tbLab')); } else labVis = cmpVis = true;
  E = newAct(true); size(); toDemo(); zukan(); setLab(0); lab1(0); cmpSize(); setTimeout(() => { model = runModel(); if (!lastRun) { ci = 30; cmpDraw(); cplay = !RM; $('tbCk').textContent = cplay ? '⏸ とめる' : '▶ うごかす'; } }, 60);
  if (RM) { run = false; $('tbPau').textContent = '▶'; camera(1); drawScene(); const wk = () => { if (!run) { run = true; $('tbPau').textContent = '⏸'; } }; A_.addEventListener('pointerdown', wk); B_.addEventListener('pointerdown', wk); }
  requestAnimationFrame(loop); requestAnimationFrame(loop2);

  // ---------- テスト用 ----------
  const jitter = (r, ms) => (r() + r() + r() - 1.5) / 1.5 * ms * 2;
  window.__t = {
    PC, P, Act, get E() { return E; }, get s() { return { mode, lv, st, ph: E.ph, T: +E.T().toFixed(1), res: E.res, got: Object.keys(sv.got), best: sv.best, streak, model: model && { ok: model.ok, el: model.el, dInv: model.dInv } }; }, setMode, setLv, press, bend, l3calc, labI,
    // 自動プレイ：ヒントどおりにおす人が、ms ミリ秒くらいずれておすとき（seed で毎回変わる）
    // rt=ヒントを見てから指が動くまでの時間（ミリ秒・本当の時間）、ms=ばらつき
    play(m, l, rt, ms, seed) { const r = rng(seed), L = LV[l], X = Act(m, { str: L.str * (.98 + .04 * r()), assist: m === 'saka' ? L.as : 0, wait: L.wait, phase: r() * PC.SWAY, fr: m === 'mae' ? L.fm : L.fr }), t0 = .3 + r(), q = [], dl = () => Math.max(0, rt + jitter(r, ms)) / 1000; let w = false, js = 0, T = 0; const ld = l === 'h' ? 0 : .22 * L.sp; while (!X.res && X.t < 100) { T += P.DT / (L.sp * slowK(X, l)); if (X.ph === 'ready' && X.t > t0) X.act(); else if (m === 'swing' && !js && X.wantAct(ld)) { js = 1; q.push([T + dl(), 'a']); } const n = X.want(ld); if (n !== w) { w = n; q.push([T + dl(), n]); } while (q.length && q[0][0] <= T) { const z = q.shift(); if (z[1] === 'a') { X.setBend(false); X.act(); } else if (X.ph !== 'push' && X.ph !== 'air') X.setBend(z[1]); } X.tick(); } return { ok: m === 'saka' ? X.res.ok : m === 'swing' ? !!X.res.up : X.n > 0, n: X.n, pts: X.res && X.res.pts, why: X.res && X.res.why, dist: X.res && X.res.dist }; },
    many(m, l, rt, ms, n) { let w = 0, a = []; for (let i = 0; i < n; i++) { const q = this.play(m, l, rt, ms, 91 * i + 3); if (q.ok) w++; a.push(m === 'swing' ? q.pts : m === 'saka' ? q.why : q.n); } return { win: w + '/' + n, a }; },
    // でたらめ操作：関節がはなれない・角度のはんい・数の異常がないか
    fuzz(m, sec, seed) { const r = rng(seed); let X = Act(m, {}), mx = 0, bad = 0, jm = 0, hi = 0, runs = 1, sl = 0; for (let t = 0; t < sec; t += P.DT) { if (r() < .004) X.setBend(r() < .5); if (r() < .0012) X.act(); if (X.res && r() < .001) { X = Act(m, {}); runs++; } X.tick(); const S = X.S; for (let j = 0; j < P.NL; j++) { if (!isFinite(S.th[j]) || !isFinite(S.w[j])) bad++; mx = Math.max(mx, Math.abs(S.w[j])); } for (const n of P.JN) { const q = P.jq(S, n) / D, J = P.J[n]; jm = Math.max(jm, J[3] - q, q - J[4]); } const c = P.com(S); hi = Math.max(hi, c.y); if (c.y < 0 || Math.abs(c.x) > 12) sl++; } return { bad, runs, maxW: +mx.toFixed(1), overLimitDeg: +jm.toFixed(1), topY: +hi.toFixed(2), out: sl }; },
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
    js = JS.replace("__PC__", json.dumps(PC, ensure_ascii=False))
    body = BODY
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
    <p class="tb-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead">{esc(LEAD)}</p>
  </div>
{body}
  <p class="tb-note" style="margin:0 2px 18px">{esc(NOTE)}</p>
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
