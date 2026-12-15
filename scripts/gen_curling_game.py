# -*- coding: utf-8 -*-
"""カーリングゲーム シミュレーター（2026-12-15・リクエスト「カーリングのゲーム作って」）
   sims/curling-game/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_curling_game.py
   上から見たシートで、強さ・ねらう場所・回転を決めてストーンを投げ、スイープ（こする）でのばす。CPUと交互に投げる対戦。
   ストーンは一定の摩擦でおそくなり（v²=2μgd）、回転の向きに少しずつ曲がり、ストーン同士は衝突ではじく（運動量の保存）。
   数字はこのファイルの定数 K（出どころは REFS）から計算して、本文と JS の両方に入れる。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "curling-game"
NAME = "カーリングゲーム シミュレーター"
CAT = "あそぶ・実験"
TITLE = "カーリングゲーム シミュレーター｜投げて・こすって・ぶつけて学ぶ 摩擦と衝突（CPUと対戦）｜シミュラボ"
DESC = ("ストーンを投げる強さ・ねらう場所・回転を決めて、ハウスの真ん中をねらう無料のカーリングゲーム。"
        "すべっている間に画面を連打・長押しするとスイープ（ブラシでこする）で、ストーンがのびて曲がりがへります。"
        "CPUとの対戦、止まるきょりの実験（v²=2μgd）、衝突の実験（運動量の保存）もできます。")
OG_T = "カーリングゲーム\nシミュレーター"
OG_D = "投げて、こすって、ぶつけて。ストーンをハウスの真ん中に近づけよう。CPUとの対戦と、摩擦・衝突の実験つき。"
H1 = "カーリングゲーム<br>シミュレーター"
LEAD = ("投げる強さ・ねらう場所・回転を決めて、ストーンを氷の上にすべらせます。すべっている間に画面を連打（または長押し）すると、ブラシでこする「スイープ」。"
        "ストーンは少し遠くまでのびて、曲がりがへります。ハウスの真ん中にいちばん近づけたチームが点をもらえます。")
NOTE = ("💌 このシミュレーターは、「カーリングのゲーム作って」というリクエストにこたえて作りました。"
        "シートやハウスの大きさ、ストーンの大きさ・重さ、点数のつけ方は世界カーリング連盟（World Curling）の競技規則の数字、"
        "氷とストーンの摩擦係数は研究で測られた数字を使っています。スイープのききめ・曲がる量・CPUの強さは、ゲーム用に決めた設定（めやす）です（くわしくは下の解説と参考資料）。")

# ---------- 定数（出どころは REFS。本文の数字と JS の数字は、ここから計算して入れる） ----------
K = dict(
    G=9.80665,      # 重力加速度 m/s²（標準の値）
    LEN=45.720,     # シートの長さ（うしろのかべの内がわどうし・最小）m  World Curling R1(a)
    W=4.750,        # シートの幅（最大）m  R1(a)
    TT=34.747,      # ティーラインどうし m（World Curling「Ice Sheet Dimensions」の図。114フィート）
    HH=21.946,      # ホッグラインどうし m（同じ図。72フィート）
    HOGT=6.401,     # ホッグライン（内がわのふち）→ティーライン m  R1(b)III
    BACKT=1.829,    # ティーライン→バックライン（外がわのふち）m  R1(b)II
    HACKT=3.658,    # ティーライン→ハックライン m  R1(b)IV
    R12=1.829, R8=1.219, R4=0.610, RB=0.152,   # ハウスの円の半径 m  R1(d)
    CIRC=0.914,     # ストーンの円周（上限）m  R2(a)
    HMIN=0.114,     # ストーンの高さ（下限）m  R2(a)
    M=19.96,        # ストーンの重さ（上限）kg  R2(a)
    MMIN=17.24,     # ストーンの重さ（下限）kg  R2(a)
    MU=0.010,       # 氷とストーンの動摩擦係数（Nyberg ほか 2013：秒速2mで0.01。Li ほか 2022 の 0.006〜0.016 のはんい内）
    MULO=0.006, MUHI=0.016,   # Li ほか 2022 が測ったはんい
    SWF=0.92,       # 設定：スイープしている間の摩擦係数は MU×SWF（実測の数字ではない）
    CURL=0.078,     # 設定：曲げる力＝CURL×摩擦力（「ふつう1mより少し多く曲がる」Nyberg 2013 に合うように決めた）
    SWC=0.7,        # 設定：スイープしている間は曲げる力が SWC 倍
    E=1.0,          # 設定：はねかえり係数（1＝衝突でエネルギーがへらない）
    W0=1.3,         # 設定：ストーンが回る速さ rad/s（絵の動きだけに使う）
    ERR=[-0.03, 0.01],   # 設定：手もとのぶれ（投げた速さが −3%〜＋1% ずれる）
    CPU=[dict(sv=0.035, sa=0.30), dict(sv=0.018, sa=0.14), dict(sv=0.007, sa=0.05)],   # 設定：CPU の速さ・ねらいのぶれ（標準偏差）
)
K["R"] = K["CIRC"] / (2 * math.pi)          # ストーンの半径 m
K["TEE"] = K["HH"] + K["HOGT"]              # 手をはなす場所（手前のホッグライン）→ハウスの中心 m
K["HOGF"] = K["HH"]                         # 手をはなす場所→むこうのホッグライン（内がわのふち）m
K["BACK"] = K["TEE"] + K["BACKT"]           # 手をはなす場所→バックライン m
G, MU, R, TEE = K["G"], K["MU"], K["R"], K["TEE"]
DT = 1 / 60


def stop_dist(v, mu=MU): return v * v / (2 * mu * G)
def stop_time(v, mu=MU): return v / (mu * G)
def v_for(d, mu=MU): return math.sqrt(2 * mu * G * d)


def free(v, aim=0.0, spin=1, sweep=False, mu=MU):
    """ほかの石がないときの動き（JS の stepWorld と同じ計算）。返り値：x, y, 道のり, 時間"""
    th = math.atan2(aim, TEE); x = y = path = t = 0.0; ph = th
    m = mu * (K["SWF"] if sweep else 1); c = K["CURL"] * (K["SWC"] if sweep else 1)
    while True:
        dv = m * G * DT
        if v <= dv:
            d = v * v / (2 * m * G); x += math.sin(ph) * d; y += math.cos(ph) * d; path += d; t += v / (m * G); break
        v2 = v - dv; d = (v + v2) / 2 * DT; dph = spin * c * math.log(v / v2) if spin else 0
        x += math.sin(ph + dph / 2) * d; y += math.cos(ph + dph / 2) * d; ph += dph; v = v2; path += d; t += DT
    return dict(x=x, y=y, path=path, T=t)


V_TEE = v_for(TEE)                       # ハウスの中心でちょうど止まる速さ（まっすぐ）
T_TEE = stop_time(V_TEE)
V_DEF = round(V_TEE, 2)
F_DRAW = free(V_DEF, 0, 1)               # 時計回りで、中心線にそって投げたとき
CURL_X = F_DRAW["x"]                     # 曲がった幅
AIM_DEF = -round(CURL_X, 2)
F_DEF = free(V_DEF, AIM_DEF, 1)
F_SW = free(V_DEF, 0, 1, sweep=True)
SW_GAIN = stop_dist(V_DEF, MU * K["SWF"]) - stop_dist(V_DEF)
V_HOG = v_for(K["HOGF"] + R)             # むこうのホッグラインをこえる速さ
V_BACK = v_for(K["BACK"] + R)            # バックラインをこえてしまう速さ
F_FRIC = MU * K["M"] * G                 # 摩擦力 N
K["VTEE"] = round(V_TEE, 4); K["VDEF"] = V_DEF; K["AIMDEF"] = AIM_DEF


def f1(v): return f"{v:.1f}"
def f2(v): return f"{v:.2f}"


def dist_table():
    rows = []
    for v in (1.5, 2.0, V_DEF, 3.0, 4.0):
        d, ds = stop_dist(v), stop_dist(v, MU * K["SWF"])
        rows.append(f"<tr><td>秒速{v:.2f}m</td><td>{d:.1f}m</td><td>{stop_time(v):.1f}秒</td><td>{ds:.1f}m（＋{ds - d:.1f}m）</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>投げた速さ</th><th>止まるまでの道のり</th><th>止まるまでの時間</th><th>ずっとスイープした場合（設定）</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>')


def rule_table():
    rows = [
        ("シートの長さ", f"{K['LEN']:.3f}m以上（150フィート。うしろのかべの内がわどうし）", "World Curling 競技規則 R1(a)"),
        ("シートの幅", f"最大{K['W']:.3f}m（15フィート7インチ）", "R1(a)"),
        ("ティーラインどうしのきょり", f"{K['TT']:.3f}m（114フィート）", "World Curling のシートの図"),
        ("ホッグラインどうしのきょり", f"{K['HH']:.3f}m（72フィート）", "World Curling のシートの図"),
        ("ホッグライン → ティーライン", f"{K['HOGT']:.3f}m（21フィート）", "R1(b)"),
        ("ティーライン → バックライン", f"{K['BACKT']:.3f}m（6フィート）", "R1(b)"),
        ("ハウスの円（半径）", f"外がわから {K['R12']:.3f}m・{K['R8']:.3f}m・{K['R4'] * 1000:.0f}mm、いちばん内がわは{K['RB'] * 1000:.0f}mm以上。いちばん外の円の直径は{K['R12'] * 2:.3f}m（12フィート）", "R1(d)"),
        ("ストーンの大きさ", f"円周{K['CIRC'] * 1000:.0f}mm以下（直径にすると約{K['R'] * 200:.1f}cm）、高さ{K['HMIN'] * 1000:.0f}mm以上", "R2(a)"),
        ("ストーンの重さ", f"{K['MMIN']}kg以上、{K['M']}kg以下（ハンドルとボルトをふくむ）", "R2(a)"),
        ("投げる数", "1チーム4人、1人2投ずつ。1エンドに1チーム8投（2チームで16投）", "R2(b)・R3(a)"),
        ("エンドの数", "10エンドの大会と、8エンドの大会がある", "C5"),
    ]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return ('<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>規則の数字</th><th>出どころ</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>')


def const_table():
    rows = [
        ("手をはなす場所 → ハウスの中心", f"{TEE:.3f}m", f"ホッグラインどうし{K['HH']}m＋ホッグライン→ティーライン{K['HOGT']}m。手前のホッグラインの上で手をはなすとした（設定）"),
        ("ストーンの半径", f"{R * 100:.2f}cm", f"円周の上限{K['CIRC'] * 1000:.0f}mm ÷（2×円周率）"),
        ("ストーンの重さ", f"{K['M']}kg", "規則の上限。重さは、止まるきょりには関係しない（下の解説）"),
        ("氷とストーンの摩擦係数 μ", f"{MU:.3f}", f"Nyberg ほか（2013）の実験：秒速2mで0.01。Li ほか（2022）の実測は{K['MULO']}〜{K['MUHI']}"),
        ("重力加速度 g", f"{G}m/s²", "標準の値"),
        ("スイープ中の摩擦係数", f"μ×{K['SWF']}＝{MU * K['SWF']:.4f}", "設定（めやす）。実測の数字ではありません"),
        ("曲げる力", f"摩擦力の{K['CURL']}倍（スイープ中はその{K['SWC']}倍）", f"設定（めやす）。中心まで投げたとき約{CURL_X:.2f}m曲がるように決めた"),
        ("はねかえり係数", f"{K['E']:.0f}", "設定。衝突でエネルギーがへらないとした"),
        ("手もとのぶれ", f"速さが{K['ERR'][0] * 100:.0f}%〜＋{K['ERR'][1] * 100:.0f}%", "設定。オフにできる"),
    ]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return ('<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>使った数字</th><th>出どころ</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>')


def score_svg():
    """点数のつけ方の図（ハウスを上から見た絵）。ストーンは本物と同じ比率。"""
    sc = 62.0; cx, cy = 190.0, 150.0
    def circ(r, fill, extra=""): return f'<circle cx="{cx}" cy="{cy}" r="{r * sc:.1f}" fill="{fill}" {extra}/>'
    stones = [("r", 0.18, -0.22, "①"), ("r", -0.55, 0.42, "②"), ("y", 0.78, 0.62, "×"), ("r", -1.25, -0.95, "×"), ("y", 1.55, -0.6, "×")]
    out = [f'<svg viewBox="0 0 380 300" role="img" aria-label="点数のつけ方の図。ハウスの中心にいちばん近い赤のストーン2つが得点になる例" style="display:block;width:100%;max-width:440px;margin:10px auto;background:#eef6fb;border-radius:14px">',
           circ(K["R12"], "#2563eb"), circ(K["R8"], "#f8fafc"), circ(K["R4"], "#dc2626"), circ(K["RB"], "#f8fafc"),
           f'<line x1="{cx}" y1="14" x2="{cx}" y2="286" stroke="#334155" stroke-width="1"/><line x1="40" y1="{cy}" x2="340" y2="{cy}" stroke="#334155" stroke-width="1"/>']
    for team, x, y, lab in stones:
        px, py = cx + x * sc, cy + y * sc; col = "#ef4444" if team == "r" else "#facc15"
        dash = "" if lab != "×" else ' stroke-dasharray="4 3"'
        out.append(f'<line x1="{cx}" y1="{cy}" x2="{px:.1f}" y2="{py:.1f}" stroke="#0f172a" stroke-width="1.2"{dash}/>')
        out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{R * sc:.1f}" fill="#94a3b8" stroke="#334155" stroke-width="1"/><circle cx="{px:.1f}" cy="{py:.1f}" r="{R * sc * 0.62:.1f}" fill="{col}"/>')
        out.append(f'<text x="{px + 13:.1f}" y="{py - 9:.1f}" font-size="14" font-weight="800" fill="#0f172a">{lab}</text>')
    out.append('<text x="12" y="292" font-size="12" font-weight="700" fill="#334155">赤①②は、いちばん近い黄色より内がわ → 赤に2点</text></svg>')
    return "".join(out)


FAQ = [
    ("カーリングの点数は、どうやって決まりますか？",
     "1つのエンド（回）で、両チームがすべてのストーンを投げ終わったときに数えます。ハウス（円）の中にある、または円にふれているストーンのうち、"
     "中心（ティー）にいちばん近いストーンを持っているチームだけが点をもらえます。相手のいちばん近いストーンよりも内がわにある自分のストーン1つにつき1点です。"
     "もう一方のチームは、そのエンドは0点になります。"),
    ("スイープ（ブラシでこする）と、なぜストーンはのびるのですか？",
     "ブラシで氷をこすると、まさつの熱で氷の表面が少しあたたまり、ストーンと氷のあいだの摩擦が小さくなると考えられています。"
     "摩擦が小さいと、ストーンはおそくなりにくいので、遠くまですべります。曲がり方も小さくなります。"
     f"このシミュレーターでは、スイープ中は摩擦係数を{K['SWF']}倍にしています。これはゲーム用の設定で、実測の数字ではありません。"),
    ("ストーンは、なぜ曲がるのですか？",
     "じつは、はっきりした答えは今も研究中です。上から見て時計回りに回したストーンは右へ、反時計回りなら左へ曲がることは、たしかです。"
     "しかし「なぜそうなるか」は、ストーンの前と後ろで摩擦がちがうという説、ストーンが氷につけた細かいきずに後ろがわが引っかかるという説、"
     "氷のつぶにひっかかって向きが変わるという説などがあり、研究者のあいだでも意見が分かれています。"),
    ("ストーンの重さや大きさは、どのくらいですか？",
     f"世界カーリング連盟の競技規則では、円周{K['CIRC'] * 1000:.0f}mm以下（直径にすると約{R * 200:.0f}cm）、高さ{K['HMIN'] * 1000:.0f}mm以上、"
     f"重さはハンドルとボルトをふくめて{K['MMIN']}kg以上{K['M']}kg以下と決まっています。"),
    ("どのくらいの速さで投げると、ハウスの中心に止まりますか？",
     f"このシミュレーターの設定（摩擦係数{MU:.3f}・手をはなしてから中心まで{TEE:.2f}m）では、秒速約{V_TEE:.2f}m（時速約{V_TEE * 3.6:.1f}km）です。"
     f"人が歩く速さの2倍くらいで、止まるまでに約{T_TEE:.0f}秒かかります。本物の氷は場所や時間で摩擦が変わるので、これはめやすです。"),
    ("正式なカーリングと、どこがちがいますか？",
     "正式な試合は、1エンドに1チーム8投ずつ、10エンド（または8エンド）です。このゲームは短く遊べるように、エンドの数と投げる数を少なくえらべる設定にしています。"
     "フリーガードゾーンなどの細かいルール、同点のときの延長エンドは入れていません。スイープできるのは、自分が投げたストーンだけです。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "シートやストーンの大きさは競技規則の数字、摩擦係数は研究で測られた数字を使い、止まるきょりは式（v²＝2μgd）のとおりに計算しています。"
     "ただし、本物の氷では摩擦係数は速さによって変わります。スイープのききめ、曲がる量、衝突のはねかえり方は、ゲーム用に単純にした設定です。めやすとして楽しんでください。"),
]
REL = [("soccer-free-kick", "⚽", "曲がるフリーキック シミュレーター"), ("mizukiri-ishi", "🪨", "水切りシミュレーター"),
       ("masatsu-zero", "🧊", "もしも摩擦がなかったら？シミュレーター"), ("newtons-cradle", "🎱", "ニュートンのゆりかごシミュレーター"),
       ("coaster-energy", "🎢", "ジェットコースターで学ぶエネルギー"), ("houbutsu-undou", "🎯", "放物運動のシミュレーター")]

QUIZ = [
    ("問1　投げる速さを2倍にすると、止まるまでの道のりは何倍になる？（摩擦は同じ）",
     f"<b>4倍</b>。止まるまでの道のりは「速さ×速さ」に比例します（d＝v²÷(2μg)）。秒速2mなら{stop_dist(2):.1f}m、秒速4mなら{stop_dist(4):.1f}mです。"),
    ("問2　ハウスの中心に近い順に「赤・赤・黄・赤」とならんでいます。どちらに何点入る？",
     "<b>赤に2点</b>。いちばん近い黄色よりも内がわにある赤は2つです。4番目の赤は、黄色より外がわなので数えません。黄色は0点です。"),
    ("問3　スイープすると、氷とストーンのあいだの摩擦はどうなる？",
     "<b>小さくなる</b>。そのため、ストーンはおそくなりにくく、遠くまですべります。曲がり方も小さくなります。"),
    ("問4　止まっているストーンに、同じ重さのストーンが真正面からぶつかると、どうなる？",
     "<b>ぶつけたストーンがほぼ止まり、ぶつけられたストーンが、ほぼ同じ速さで動きだす</b>。2つの運動量（重さ×速さ）の合計は、ぶつかる前と後で変わりません（運動量の保存）。"),
    ("問5　上から見て時計回りに回したストーンは、どちらへ曲がる？",
     "<b>右</b>。反時計回りなら左へ曲がります。ただし「なぜその向きに曲がるのか」は、今も研究がつづいています。"),
]

ARTICLE = f"""
<h2>このシミュレーターのしくみ・あそび方</h2>
<ol>
<li><b>強さ・ねらう場所・回転を決める</b>：「投げる強さ」は、手をはなすときの速さです。「ねらう場所」は、ハウスの中心の横の線（ティーライン）の上で、ブラシを立てる場所です。画面のハウスをさわっても動かせます。</li>
<li><b>投げる</b>：「投げる」をおすと、ストーンが手前のホッグラインからすべりだします。</li>
<li><b>スイープする</b>：すべっている間、画面を連打するか、長押しします（「スイープ」ボタンやスペースキーでもできます）。こすっている間だけ、摩擦が小さくなります。</li>
<li><b>CPUと対戦する</b>：「CPUと対戦する」をおすと、CPUと交互に投げます。全部投げ終わったら、点数を数えます。</li>
</ol>
<p>はじめは「れんしゅう」です。何回でも投げられます。「お手本」のボタンで、ガード・ドロー・テイクアウトの3つの投げ方を見られます。</p>

<h2>カーリングのきほん：シートとストーンの数字</h2>
<p>カーリングは、氷の上で重いストーンをすべらせて、遠くにある円（ハウス）の中心をねらうスポーツです。世界カーリング連盟（World Curling）の競技規則で、シートやストーンの大きさが決まっています。</p>
{rule_table()}
<p>手をはなす場所（手前のホッグライン）からハウスの中心までは、{K['HH']}m＋{K['HOGT']}m＝<b>{TEE:.2f}m</b>。25mプールより長いきょりを、ストーンはすべっていきます。むこうのホッグラインをこえなかったストーン、サイドラインにふれたストーン、バックラインを完全にこえたストーンは、取りのぞかれます。</p>

<h2>点数のつけ方（図）</h2>
<p>全部のストーンを投げ終わったら、ハウスの中心（ティー）からのきょりをくらべます。<b>中心にいちばん近いストーンを持っているチームだけ</b>が点をもらえます。相手のいちばん近いストーンよりも内がわにある自分のストーンの数が、そのまま点数です。ハウスの円に少しでもふれていれば、数えます。</p>
{score_svg()}
<p>図では、中心に近い順に 赤①・赤②・黄・赤・黄 です。赤①②は、いちばん近い黄色よりも内がわなので、赤に2点。3つ目の赤は黄色より外がわなので、数えません。黄色は0点です。点を取ったチームは、次のエンドで先に投げます（後から投げるほうが有利です）。</p>

<h2>ストーンは、なぜ遠くまですべる？（摩擦と止まるきょり）</h2>
<p>動いている物には、動きをじゃまする向きに「摩擦力」がはたらきます。摩擦力の大きさは、<b>摩擦係数 μ（ミュー）× 物の重さ（重力）</b>です。氷とストーンの摩擦係数は、研究で約{MU:.2f}と測られています。重さ{K['M']}kgのストーンにはたらく摩擦力は、約{F_FRIC:.1f}N（ニュートン）。200gくらいの物を持ち上げる力と同じくらいしかありません。だから、ストーンはなかなか止まりません。</p>
<p>はじめの速さを v、止まるまでの道のりを d とすると、次の式がなりたちます。</p>
<p style="text-align:center;font-weight:800;font-size:18px">v² ＝ 2 × μ × g × d　→　d ＝ v² ÷（2 × μ × g）</p>
<p>g は重力加速度（{G}m/s²）です。ストーンが持っていた「運動エネルギー（½×重さ×v²）」が、摩擦力がした仕事（摩擦力×道のり）で、すべて使われて止まる、という意味の式です。式の両方に重さがあるので、打ち消しあいます。つまり、<b>止まるまでの道のりは、ストーンの重さに関係しません</b>。</p>
{dist_table()}
<p>速さが2倍になると、道のりは4倍になります。ハウスの中心（{TEE:.2f}m先）でちょうど止めるには、秒速約{V_TEE:.2f}mで投げます。止まるまでの時間は約{T_TEE:.0f}秒です。むこうのホッグラインをこえるには秒速約{V_HOG:.2f}m以上、バックラインをこえないためには秒速約{V_BACK:.2f}m以下。その差は秒速{V_BACK - V_HOG:.2f}mしかありません。ほんの少しの速さのちがいで、止まる場所が大きく変わります。</p>

<h2>スイープすると、なぜのびる？</h2>
<p>ブラシで氷を強くこすると、まさつの熱で氷の表面の温度が少し上がり、ストーンと氷のあいだの摩擦が小さくなると考えられています。摩擦が小さくなると、上の式の μ が小さくなるので、d（道のり）が長くなります。</p>
<p>このシミュレーターでは、スイープしている間の摩擦係数を μ×{K['SWF']}＝{MU * K['SWF']:.4f} にしています。秒速{V_DEF:.2f}mで投げて最後までずっとスイープすると、道のりは約{SW_GAIN:.1f}mのびます。この「{K['SWF']}倍」は、ゲーム用に決めた設定（めやす）です。スイープでどれだけのびるかは、氷の状態や、こする強さ・速さで変わります。</p>
<p>投げる人は、少し弱めに投げます。弱すぎたらスイープでのばせますが、強すぎたストーンを止めることはできないからです。このゲームでも「手もとのぶれ」をオンにすると、投げた速さが少しだけずれます。足りないときは、スイープで助けましょう。</p>

<h2>ストーンは、なぜ曲がる？（今も研究中です）</h2>
<p>ストーンをゆっくり回しながら投げると、すべりながら少しずつ横に曲がります。これを「カール」といい、カーリングの名前のもとになりました。上から見て時計回りに回すと右へ、反時計回りに回すと左へ曲がります。右ききの人の投げ方では、時計回りを「インターン」、反時計回りを「アウトターン」とよびます。</p>
<p>研究によると、ストーンは手をはなしてから中心までの約28mのあいだに1〜3回転し、横に「ふつう1mより少し多く」曲がります。回転を速くしても、曲がる量はあまり変わりません。</p>
<p>ところが、<b>なぜ曲がるのかは、今もはっきり分かっていません</b>。コップを回しながらテーブルの上をすべらせると、カーリングとは反対の向きに曲がります。ストーンだけが「ふしぎな向き」に曲がるのです。ストーンの前と後ろで摩擦がちがうという説、ストーンの前がわが氷につけた細かいきずに後ろがわが引っかかるという説、氷のつぶに引っかかって向きが変わるという説などがあり、研究者のあいだで100年ほど議論がつづいています。</p>
<p>そこでこのシミュレーターでは、しくみを式にせず、「進む向きに対して横向きに、摩擦力の{K['CURL']}倍の力がはたらく」という単純な設定にしました。中心まで投げたときに約{CURL_X:.2f}m曲がります。スイープ中は、この力を{K['SWC']}倍にしています。どちらも、めやすです。</p>

<h2>ぶつかると、速さが受けわたされる（運動量の保存）</h2>
<p>「重さ×速さ」を<b>運動量</b>といいます。2つの物がぶつかるとき、ぶつかる前の運動量の合計と、ぶつかった後の運動量の合計は同じです（運動量の保存）。</p>
<p>カーリングのストーンは、どれも同じ重さです。止まっているストーンに真正面からぶつかると、ぶつけたストーンはほぼ止まり、ぶつけられたストーンが、ほぼ同じ速さで動きだします。速さが、そっくり受けわたされるのです。ななめに当たると、2つのストーンは別々の向きに分かれて進みます。このときも、運動量を矢印（向きと大きさ）で足し合わせると、ぶつかる前と同じになります。</p>
<p>上の「実験④」で、当てる場所をずらして、たしかめてみましょう。このシミュレーターは、衝突でエネルギーがへらない（はねかえり係数1）という設定です。本物のストーンは、ぶつかったときに音や熱でエネルギーが少しへります。</p>

<h2>3つの投げ方：ガード・ドロー・テイクアウト</h2>
<ul>
<li><b>ドロー</b>：ハウスの中に止める投げ方。点を取るための基本です。</li>
<li><b>ガード</b>：ハウスの手前に止める投げ方。あとから投げる自分のストーンを、相手にはじき出されないように守ります。</li>
<li><b>テイクアウト</b>：強く投げて、相手のストーンをはじき出す投げ方。速いので、あまり曲がりません。</li>
</ul>

<h2>中学3年の理科とのつながり</h2>
<ul>
<li><b>慣性（かんせい）の法則</b>：物は、力がはたらかなければ、同じ速さでまっすぐ進みつづけます。氷の上は摩擦がとても小さいので、ストーンは長いあいだすべりつづけます。</li>
<li><b>力と運動</b>：進む向きと反対向きに力（摩擦力）がはたらくと、速さは一定の割合でへっていきます。</li>
<li><b>仕事とエネルギー</b>：ストーンの運動エネルギーは、摩擦力がする仕事で熱に変わります。全部使われたところで、ストーンは止まります。</li>
<li><b>作用・反作用</b>：ストーンAがBをおすと、BもAを同じ大きさの力でおし返します。だから、Aがおそくなった分だけ、Bが速くなります。</li>
</ul>
<p>式 v²＝2μgd と運動量の保存は、高校の物理でくわしく習います。考え方のもとは、中学3年の「運動とエネルギー」です。</p>

<h2>使った数字</h2>
{const_table()}

<h2>たしかめクイズ</h2>
<div class="cg-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること（めやす）</h2>
<ul>
<li>摩擦係数は、速さに関係なく{MU:.3f}で一定としています。本物の氷では、ストーンがおそくなるほど摩擦係数が大きくなることが測られています（秒速2mで0.01、止まる直前は0.02以上という実験もあります）。</li>
<li>スイープのききめ（摩擦係数×{K['SWF']}・曲げる力×{K['SWC']}）と、曲げる力（摩擦力の{K['CURL']}倍）は、ゲーム用の設定です。研究で測られた数字ではありません。</li>
<li>回転の速さは、曲がる量に関係しないとしています。ストーンが回る絵の動き（毎秒{K['W0']}ラジアン）は見た目だけです。</li>
<li>手をはなす場所は、手前のホッグラインの上としています（規則では、ホッグラインにとどく前に手をはなします）。</li>
<li>衝突は、はねかえり係数{K['E']:.0f}（エネルギーがへらない）で、ストーンどうしの摩擦はないとしています。ぶつけられたストーンは、回転せず、まっすぐ進むとしています。</li>
<li>スイープできるのは、自分が投げたストーンだけです。相手のストーンや、はじかれたストーンは、こすれません。</li>
<li>1エンド目はCPUが先に投げる設定です（本当はコイントスなどで決めます）。フリーガードゾーン、ノーティックのルール、延長エンドは入れていません。</li>
<li>「手もとのぶれ」（速さが{K['ERR'][0] * 100:.0f}%〜＋{K['ERR'][1] * 100:.0f}%ずれる）と、CPUのねらいのぶれは、ゲーム用の設定です。</li>
<li>氷の温度、氷のつぶ（ペブル）のへり方、ストーンごとのちがいは計算していません。</li>
</ul>

<h2>まとめ：小さな摩擦を、読んで、こすって、あやつる</h2>
<p>ストーンが遠くまですべるのは、氷との摩擦がとても小さいからです。止まる場所は、投げた速さの2乗で決まります。スイープで摩擦を少し小さくすれば、のばせます。ぶつかれば、速さが相手に受けわたされます。そして、なぜ曲がるのかは、まだだれにも分かっていません。上のゲームで、ちょうどよい強さと、スイープのタイミングをさがしてみましょう。</p>
"""

REFS = [
    "World Curling（世界カーリング連盟）“The Rules of Curling and Rules of Competition”（2026年9月1日版） https://worldcurling.org/wp-content/uploads/2026/10/Rules-of-Curling-2026.pdf "
    "（R1 シート：長さ45.720m以上・幅 最大4.750m、ホッグライン→ティーライン6.401m、ティーライン→バックライン1.829m、ハウスの円の半径1.829m・1.219m・610mm・152mm以上。"
    "R2 ストーン：円周914mm以下・高さ114mm以上・重さ17.24〜19.96kg、ホッグラインをこえないストーン・バックラインを完全にこえたストーン・サイドラインにふれたストーンは取りのぞく。"
    "R3 1人2投。R12 得点：ハウスの中またはふれているストーンのうち、相手のどのストーンよりもティーに近いストーン1つにつき1点。C5 10エンド・8エンド）。規則の一覧ページ：https://worldcurling.org/competitions/rules/",
    "World Curling “Curling – Sheet of Ice – Dimensions and Terms”（シートの図） https://worldcurling.org/wp-content/uploads/2026/11/Ice-Sheet-Dimensions.pdf （ティーラインどうし34.747m、ホッグラインどうし21.946m）",
    "公益社団法人 日本カーリング協会「競技規則 2026年09月版」（日本語版）https://www.curling.or.jp/committee/competition/",
    "Nyberg, H., Alfredson, S., Hogmark, S. & Jacobson, S. (2013) “The asymmetrical friction mechanism that puts the curl in the curling stone”, Wear 301: 583–589 https://doi.org/10.1016/j.wear.2013.01.051 "
    "（手をはなす線から的の中心まで約28m。そのあいだにストーンは1〜3回転し、横に「ふつう1mより少し多く」曲がる。曲がる量は回転の速さにあまりよらない。摩擦係数は秒速2mで0.01、ふつうのストーンでは止まる直前に0.02以上。スイープは摩擦を少し下げて、すべる道のりをのばす）",
    "Li, J., Li, S., Zhang, W., Wei, B. & Yang, Q. (2022) “Experimental Measurement of Ice-Curling Stone Friction Coefficient Based on Computer Vision Technology”, Lubricants 10(10): 265 https://doi.org/10.3390/lubricants10100265 "
    "（競技用の氷で測った摩擦係数は0.006〜0.016。すべる速さが大きいほど小さい）",
    "Bradley, J. L. (2009) “The Sports Science of Curling: A Practical Review”, Journal of Sports Science and Medicine 8: 495–500 https://www.jssm.org/hf.php?id=jssm-08-495.xml "
    "（ストーンは秒速約2mで投げられ、長いと30秒ほどすべる。スイープは氷の温度を上げて摩擦を下げる）",
    "Murata, J. (2022) “Study of curling mechanism by precision kinematic measurements of curling stone’s motion”, Scientific Reports 12: 15047 https://doi.org/10.1038/s41598-022-19303-4 "
    "（曲がるしくみについて、たがいに合わない説が長く出されてきたことと、精密な測定にもとづく新しい説明）",
    "Keating, S.（UNSW Sydney, 2022年2月15日）“The slippery science of Olympic curling: we still don’t know how it works” https://www.unsw.edu.au/newsroom/news/2022/02/the-slippery-science-of-olympic-curling--we-still-dont-know-how- "
    "（何がストーンを曲げるのか、科学者にもまだはっきり分かっていない、という解説）",
    "University of Birmingham（2026年2月26日）“Ice decides: Tribology and the 2026 Olympic Curling Final” https://www.birmingham.ac.uk/news/2026/the-ice-decides-tribology-and-the-2026-olympic-curling-final "
    "（強いスイープは氷の表面の温度を数度上げ、きょりがのびて横へのずれがへる。曲がるしくみは今も研究がつづいている）",
    "スイープ中の摩擦係数（×0.92）、曲げる力（摩擦力の0.078倍・スイープ中は0.7倍）、はねかえり係数（1）、手もとのぶれ、CPUのぶれ・考え方、エンド数と投げる数の短縮は、このページでゲーム用に決めた設定です。",
]

STAGE = r"""
<style>
.panel h2.cg-h{margin:24px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.cg-h:first-child{margin-top:0}
#cgWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #0f172a;background:#0b1220}
#cgMain{display:block;width:100%;aspect-ratio:4/3;touch-action:pan-y;cursor:pointer;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
.cg-hud{position:absolute;left:8px;top:8px;right:112px;font-size:12.5px;font-weight:800;color:#e2e8f0;background:rgba(15,23,42,.78);border-radius:10px;padding:6px 10px;line-height:1.55;pointer-events:none;box-shadow:0 0 0 1px rgba(148,163,184,.3) inset;overflow-wrap:anywhere;width:fit-content;max-width:calc(100% - 128px)}
.cg-ov{position:absolute;right:8px;top:8px;display:flex;gap:6px}
.cg-ov button{border:0;border-radius:999px;background:rgba(15,23,42,.8);color:#fff;font:inherit;font-weight:800;font-size:12.5px;padding:8px 12px;cursor:pointer;min-height:38px;box-shadow:0 0 0 1px rgba(148,163,184,.35) inset}
.cg-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.cg-stat{font-size:13.5px;font-weight:800;color:#0c4a6e;background:#e0f2fe;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.7}
.cg-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.cg-ctrl .btn{width:auto;padding:11px 16px;min-height:46px}
.cg-ctrl .btn:disabled{opacity:.45;cursor:default}
#cgSweep{touch-action:none;-webkit-user-select:none;user-select:none}
#cgSweep.on{background:#0ea5e9;color:#fff;border-color:#0284c7}
.cg-sl{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px 18px;margin-top:10px}
.cg-sl div{min-width:0}
.cg-sl label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:13px}
.cg-sl label b{font-size:13.5px;color:#0369a1;font-variant-numeric:tabular-nums;text-align:right;overflow-wrap:anywhere}
.cg-sl input[type=range]{width:100%;height:32px;accent-color:#0284c7}
.cg-sl small{display:block;font-size:12px;color:var(--ink-2);line-height:1.5;min-height:1.5em}
.cg-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.cg-chips button,.cg-chips label{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px;display:inline-flex;align-items:center;gap:6px}
.cg-chips button.on{background:#e0f2fe;border-color:#0284c7;color:#0c4a6e}
.cg-chips button:disabled{opacity:.45;cursor:default}
.cg-chips label input{accent-color:#0284c7;width:16px;height:16px;margin:0}
.cg-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;align-self:center}
.cg-board{width:100%;border-collapse:collapse;font-size:13px;margin:10px 0 10px;table-layout:fixed}
.cg-board th,.cg-board td{border:1px solid var(--line);padding:6px 4px;text-align:center;font-variant-numeric:tabular-nums}
.cg-board th:first-child,.cg-board td:first-child{text-align:left;padding-left:8px;width:34%;font-weight:800}
.cg-board td.tot{font-weight:800;font-size:15px;background:#f8fafc}
.cg-board i{display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:5px;vertical-align:-1px}
.cg-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:4px}
.cg-sum div{background:#e0f2fe;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.cg-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.cg-sum b{display:block;font-size:19px;color:#0c4a6e;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.cg-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.cg-note{font-size:13.5px;color:var(--ink);background:#e0f2fe;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7;overflow-wrap:anywhere}
#cgLab,#cgHit{display:block;width:100%;aspect-ratio:16/6;border-radius:14px;background:#dbeafe;touch-action:pan-y}
.cg-two{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px 18px;margin-top:10px}
.cg-two fieldset{border:1.5px solid var(--line);border-radius:12px;padding:8px 12px 10px;margin:0;min-width:0}
.cg-two legend{font-weight:800;font-size:13px;padding:0 6px}
.cg-two .cg-sl{grid-template-columns:1fr;margin-top:0}
.cg-tb{width:100%;border-collapse:collapse;font-size:13px;margin-top:10px}
.cg-tb th,.cg-tb td{border:1px solid var(--line);padding:6px 6px;text-align:right;font-variant-numeric:tabular-nums}
.cg-tb th:first-child,.cg-tb td:first-child{text-align:left;font-weight:800}
.cg-tb thead th{background:#f8fafc;text-align:center}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:560px}
.cg-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.cg-quiz summary{cursor:pointer;font-weight:700}
.cg-quiz p{margin:8px 0 2px}
@media (max-width:760px){.cg-sum{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#cgWrap{margin:0 4px}#cgMain{aspect-ratio:2/3}#cgLab,#cgHit{aspect-ratio:4/3}.cg-sl,.cg-two{grid-template-columns:1fr}.cg-ctrl .btn{padding:11px 13px}.cg-sum b{font-size:17px}.cg-board{font-size:12px}.cg-hud{font-size:11.5px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="cg-h">① カーリングであそぶ</h2>
    <div class="cg-chips">
      <button type="button" id="cgMatch">▶ CPUと対戦する</button>
      <button type="button" id="cgPrac" class="on">れんしゅう</button>
      <span class="cg-lab" id="cgModeT"></span>
    </div>
    <table class="cg-board" id="cgBoard" aria-label="スコアボード"></table>
    <div id="cgWrap">
      <canvas id="cgMain" aria-label="カーリングのシートを上から見た絵。ストーン、ハウス（円）、ブラシが見えます"></canvas>
      <div class="cg-hud" id="cgHud"></div>
      <div class="cg-ov"><button type="button" id="cgSnd" aria-pressed="false">🔇 音：オフ</button></div>
    </div>
    <p class="cg-hint">👆 ねらうとき：ハウスの絵をさわると、ブラシ（ねらう場所）が動きます。🧹 すべっている間：画面を<b>連打</b>するか<b>長押し</b>でスイープ（その間、画面の上ではページは動きません）。</p>
    <p class="cg-stat" id="cgStat" aria-live="polite"></p>
    <div class="cg-ctrl">
      <button class="btn btn-primary" id="cgThrow" type="button">🥌 投げる</button>
      <button class="btn btn-ghost" id="cgSweep" type="button" disabled>🧹 スイープ（おしている間）</button>
    </div>
    <div class="cg-sl">
      <div><label for="cV"><span>💪 投げる強さ（速さ）</span><b id="vV"></b></label><input type="range" id="cV" min="1.8" max="4.2" step="0.01" value="2.36"><small id="vVs"></small></div>
      <div><label for="cAim"><span>🎯 ねらう場所（ブラシ）</span><b id="vAim"></b></label><input type="range" id="cAim" min="-2" max="2" step="0.01" value="0"><small id="vAims"></small></div>
    </div>
    <div class="cg-chips" id="cgSpin"><span class="cg-lab">回転</span><button type="button" data-s="1">↻ 時計回り（右へ曲がる）</button><button type="button" data-s="-1">↺ 反時計回り（左へ曲がる）</button></div>
    <div class="cg-chips" id="cgDemo"><span class="cg-lab">お手本</span><button type="button" data-d="draw">ドロー（中に止める）</button><button type="button" data-d="guard">ガード（手前に止める）</button><button type="button" data-d="take">テイクアウト（はじき出す）</button></div>
    <div class="cg-chips" id="cgTool"><span class="cg-lab">れんしゅう</span><button type="button" id="cgPut">🟡 黄色の石をおく</button><button type="button" id="cgClear">🧽 氷をきれいにする</button></div>
    <div class="cg-chips" id="cgTs"><span class="cg-lab">動きの速さ</span><button type="button" data-t="1">じっさいの速さ</button><button type="button" data-t="2">2倍速</button><button type="button" data-t="4">4倍速</button></div>
    <div class="cg-chips">
      <span class="cg-lab">設定</span>
      <label><input type="checkbox" id="oGuide">予想の線を出す（れんしゅう用）</label>
      <label><input type="checkbox" id="oWob" checked>手もとのぶれ</label>
    </div>
    <div class="cg-chips" id="cgEnds"><span class="cg-lab">対戦：エンドの数</span><button type="button" data-e="1">1</button><button type="button" data-e="2">2</button><button type="button" data-e="4">4</button></div>
    <div class="cg-chips" id="cgPer"><span class="cg-lab">1エンドに投げる数</span><button type="button" data-p="2">2投ずつ</button><button type="button" data-p="4">4投ずつ</button><button type="button" data-p="8">8投ずつ（正式）</button></div>
    <div class="cg-chips" id="cgLv"><span class="cg-lab">CPUの強さ</span><button type="button" data-l="0">やさしい</button><button type="button" data-l="1">ふつう</button><button type="button" data-l="2">つよい</button></div>
    <p class="cg-hint">※ 正式な試合は、1エンドに8投ずつ・10エンド（または8エンド）です。ここでは短く遊べるように、少ない数をえらべる<b>設定</b>にしています。エンドの数・投げる数を変えると、次の対戦から使われます。</p>

    <h2 class="cg-h">② 今のストーンの結果</h2>
    <div class="cg-sum">
      <div><span>止まった場所</span><b id="rPos">—</b><small id="rPosS">ハウスの中心から</small></div>
      <div><span>すべった道のり</span><b id="rPath">—</b><small id="rPathS">手をはなしてから</small></div>
      <div><span>すべった時間</span><b id="rTime">—</b><small id="rTimeS">止まるまで</small></div>
      <div><span>スイープした道のり</span><b id="rSw">—</b><small id="rSwS"></small></div>
    </div>
    <p class="cg-note" id="cgNote">まだ投げていません。「投げる」をおしてみましょう。</p>

    <h2 class="cg-h">③ 実験モード：止まる場所をくらべる（v²＝2μgd）</h2>
    <canvas id="cgLab" aria-label="2つのレーンでストーンをすべらせて、止まる場所をくらべる絵"></canvas>
    <div class="cg-two">
      <fieldset><legend>🔴 レーンA</legend><div class="cg-sl">
        <div><label for="lVa"><span>はじめの速さ</span><b id="lVaT"></b></label><input type="range" id="lVa" min="1" max="4" step="0.01" value="2.36"></div>
        <div><label for="lMa"><span>摩擦係数 μ</span><b id="lMaT"></b></label><input type="range" id="lMa" min="0.006" max="0.02" step="0.0005" value="0.01"></div>
        <div class="cg-chips" style="margin-top:2px"><label><input type="checkbox" id="lSa">スイープする（設定）</label></div>
      </div></fieldset>
      <fieldset><legend>🟡 レーンB</legend><div class="cg-sl">
        <div><label for="lVb"><span>はじめの速さ</span><b id="lVbT"></b></label><input type="range" id="lVb" min="1" max="4" step="0.01" value="2.36"></div>
        <div><label for="lMb"><span>摩擦係数 μ</span><b id="lMbT"></b></label><input type="range" id="lMb" min="0.006" max="0.02" step="0.0005" value="0.01"></div>
        <div class="cg-chips" style="margin-top:2px"><label><input type="checkbox" id="lSb" checked>スイープする（設定）</label></div>
      </div></fieldset>
    </div>
    <div class="cg-ctrl"><button class="btn btn-primary" id="lGo" type="button">▶ 2つ同時にすべらせる</button></div>
    <div class="cg-chips" id="lPre"><span class="cg-lab">くらべる例</span><button type="button" data-k="sweep">スイープなし・あり</button><button type="button" data-k="v2">速さを2倍に</button><button type="button" data-k="mu">摩擦を半分に</button></div>
    <p class="cg-note" id="lNote"></p>

    <h2 class="cg-h">④ 実験モード：ぶつかると、速さが受けわたされる</h2>
    <canvas id="cgHit" aria-label="止まっているストーンに、別のストーンをぶつける絵。速さの矢印が出ます"></canvas>
    <div class="cg-sl">
      <div><label for="hV"><span>ぶつける速さ</span><b id="hVT"></b></label><input type="range" id="hV" min="1" max="4" step="0.05" value="2.5"></div>
      <div><label for="hB"><span>当てる場所のずれ</span><b id="hBT"></b></label><input type="range" id="hB" min="0" max="0.28" step="0.01" value="0"></div>
    </div>
    <div class="cg-ctrl"><button class="btn btn-primary" id="hGo" type="button">▶ ぶつける</button></div>
    <div class="tbl-scroll" style="overflow-x:auto"><table class="cg-tb" id="hTb"></table></div>
    <p class="cg-note" id="hNote"></p>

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
  const G = K.G, R = K.R, W = K.W, HW = W / 2, TEE = K.TEE, BACK = K.BACK, HOGF = K.HOGF, MU = K.MU, DT = 1 / 60;
  const NEARHOUSE = -K.HOGT, YMIN = -K.HOGT - (K.LEN - K.TT) / 2, YMAX = TEE + (K.LEN - K.TT) / 2;
  const TEAM = ['あなた', 'CPU'], COL = ['#ef4444', '#facc15'], COLD = ['#991b1b', '#a16207'], TN = ['赤', '黄'];
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  let RM = !!(MQ && MQ.matches); if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { RM = e.matches; });
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';

  // ---------- 物理（一定の摩擦でおそくなる＋回転の向きに曲がる＋同じ重さの円どうしの衝突） ----------
  const stopDist = (v, mu) => v * v / (2 * (mu || MU) * G);
  let SID = 0;
  const mkStone = (team, x, y) => ({ id: ++SID, team, x, y, vx: 0, vy: 0, spin: 0, ang: Math.random() * 6.28, on: true, mv: false, hit: false, shooter: false, path: 0, swept: 0, T: 0, v0: 0, out: null });
  function launch(stones, team, v, aim, spin) {
    const th = Math.atan2(aim, TEE), s = mkStone(team, 0, 0);
    for (const o of stones) o.shooter = false;
    s.vx = v * Math.sin(th); s.vy = v * Math.cos(th); s.spin = spin; s.mv = true; s.shooter = true; s.v0 = v; s.ang = 0;
    stones.push(s); return s;
  }
  // 1コマ（dt秒）進める。sweep＝投げたストーンをこすっているか。ev に「ぶつかった」「外に出た」を入れる。動いている石があれば true
  function stepWorld(stones, dt, sweep, ev) {
    let moving = false;
    for (const s of stones) {
      if (!s.on || !s.mv) continue;
      const v = Math.hypot(s.vx, s.vy), sw = !!sweep && s.shooter, mu = MU * (sw ? K.SWF : 1), dv = mu * G * dt;
      if (v <= dv) {
        const d = v * v / (2 * mu * G), u = v || 1;
        s.x += s.vx / u * d; s.y += s.vy / u * d; s.path += d; s.T += v / (mu * G); if (sw) s.swept += d;
        s.vx = s.vy = 0; s.mv = false; s.spin = 0;
      } else {
        const v2 = v - dv, d = (v + v2) / 2 * dt; let ph = Math.atan2(s.vx, s.vy);
        const dph = s.spin ? s.spin * K.CURL * (sw ? K.SWC : 1) * Math.log(v / v2) : 0, pm = ph + dph / 2;
        s.x += Math.sin(pm) * d; s.y += Math.cos(pm) * d; ph += dph; s.vx = v2 * Math.sin(ph); s.vy = v2 * Math.cos(ph);
        s.path += d; s.T += dt; if (sw) s.swept += d; s.ang += s.spin * K.W0 * dt; moving = true;
      }
    }
    const n = stones.length;
    for (let i = 0; i < n; i++) {
      const a = stones[i]; if (!a.on) continue;
      for (let j = i + 1; j < n; j++) {
        const b = stones[j]; if (!b.on || (!a.mv && !b.mv)) continue;
        const dx = b.x - a.x, dy = b.y - a.y, d2 = dx * dx + dy * dy; if (d2 >= 4 * R * R) continue;
        const d = Math.sqrt(d2) || 1e-9, nx = dx / d, ny = dy / d, vn = (a.vx - b.vx) * nx + (a.vy - b.vy) * ny;
        if (vn > 0) {
          const jn = (1 + K.E) / 2 * vn;
          a.vx -= jn * nx; a.vy -= jn * ny; b.vx += jn * nx; b.vy += jn * ny;
          a.mv = b.mv = true; a.hit = b.hit = true; moving = true;
          if (ev) ev.push({ type: 'hit', x: a.x + nx * R, y: a.y + ny * R, vn, a, b });
        }
        const ov = (2 * R - d) / 2; a.x -= nx * ov; a.y -= ny * ov; b.x += nx * ov; b.y += ny * ov;
      }
    }
    for (const s of stones) {
      if (!s.on) continue;
      if (Math.abs(s.x) + R >= HW) { s.on = false; s.mv = false; s.out = 'side'; if (ev) ev.push({ type: 'out', s }); }
      else if (s.y - R > BACK) { s.on = false; s.mv = false; s.out = 'back'; if (ev) ev.push({ type: 'out', s }); }
    }
    return moving;
  }
  // 全部止まったあと：ホッグラインをこえなかった（ほかの石に当たっていない）投げた石を取りのぞく
  function settle(stones, ev) {
    for (const s of stones) if (s.on && s.shooter && !s.hit && s.y - R <= HOGF) { s.on = false; s.out = 'hog'; if (ev) ev.push({ type: 'out', s }); }
  }
  const cloneStones = a => a.filter(s => s.on).map(s => Object.assign({}, s, { mv: false, vx: 0, vy: 0, shooter: false }));
  // その場で最後まで計算する（画面は変えない）。shot: {v, aim, spin, sweep(true/false)}
  function simulate(stones0, team, shot, keepPts) {
    const stones = cloneStones(stones0), s = launch(stones, team, shot.v, shot.aim || 0, shot.spin == null ? 1 : shot.spin), ev = [], pts = keepPts ? [[0, 0]] : null;
    let n = 0, firstHit = null;
    while (n++ < 9000) {
      const mv = stepWorld(stones, DT, !!shot.sweep, ev);
      if (pts && s.on && n % 4 === 0) pts.push([s.x, s.y]);
      if (!firstHit) { const h = ev.find(e => e.type === 'hit' && (e.a === s || e.b === s)); if (h) firstHit = { vn: h.vn, other: h.a === s ? h.b : h.a, path: s.path }; }
      if (!mv) break;
    }
    settle(stones, ev); if (pts && s.on) pts.push([s.x, s.y]);
    return { stones, shooter: s, ev, firstHit, pts };
  }
  const distTee = s => Math.hypot(s.x, s.y - TEE);
  // 得点：ハウスの中（または円にふれている）石のうち、中心にいちばん近いチームだけ。相手のいちばん近い石より内がわの数
  function scoreOf(stones) {
    const all = stones.filter(s => s.on).map(s => ({ s, d: distTee(s) })).filter(o => o.d <= K.R12 + R + 1e-9).sort((a, b) => a.d - b.d);
    if (!all.length) return { team: -1, pts: 0, list: [], all };
    const t = all[0].s.team; let n = 0; for (const o of all) { if (o.s.team === t) n++; else break; }
    return { team: t, pts: n, list: all.slice(0, n), all };
  }

  // ---------- ねらいの計算（お手本・CPU用） ----------
  // (tx,ty) に止まる速さとねらう場所をさがす（スイープなし・ほかの石に当たらない場合）
  function solveStop(tx, ty, spin) {
    let v = Math.sqrt(2 * MU * G * Math.hypot(tx, ty)), aim = tx * TEE / ty;
    for (let i = 0; i < 14; i++) {
      const r = simulate([], 0, { v, aim, spin }).shooter, ex = tx - r.x, ey = ty - r.y;
      if (Math.abs(ex) < 0.002 && Math.abs(ey) < 0.002) break;
      aim += ex * TEE / ty; v = Math.sqrt(Math.max(0.5, v * v + 2 * MU * G * ey));
    }
    return { v, aim, spin };
  }
  // 石 target に、できるだけ真正面から当たるねらう場所をさがす
  function solveHit(stones, target, v, spin) {
    let best = null;
    const tryAim = aim => { const r = simulate(stones, 0, { v, aim, spin }); if (r.firstHit && r.firstHit.other.id === target.id) { const q = r.firstHit.vn; if (!best || q > best.q) best = { v, aim, spin, q }; } };
    for (let a = -2; a <= 2.0001; a += 0.04) tryAim(a);
    if (best) { const c = best.aim; for (let a = c - 0.04; a <= c + 0.0401; a += 0.004) tryAim(a); }
    return best;
  }
  function gauss() { let u = 0, v = 0; while (!u) u = Math.random(); v = Math.random(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(6.283185307 * v); }
  function evalFor(team, stones, last) {
    const sc = scoreOf(stones); let val = sc.team < 0 ? 0 : (sc.team === team ? 1 : -1) * sc.pts * 100, own = 9, opp = 9;
    for (const s of stones) { if (!s.on) continue; const d = distTee(s); if (s.team === team) { own = Math.min(own, d); if (!last && s.y < TEE - K.R12 - R && s.y > TEE - 5 && Math.abs(s.x) < 1) val += 4; } else opp = Math.min(opp, d); }
    return val + (Math.min(opp, 4) - Math.min(own, 4)) * 6;
  }
  // CPU：速さ・ねらう場所・回転をたくさんためして、いちばんよい結果になる投げ方をえらぶ（ゲーム用の設定）
  // 少しずつ計算する（画面が止まらないように、1コマにつき数ミリ秒だけ進める）
  function planJob(team, stones, last) {
    const list = [], vs = [];
    for (let v = 2.1; v <= 2.5001; v += 0.025) vs.push(v);
    vs.push(2.9, 3.3, 3.8);
    for (const spin of [1, -1]) for (const v of vs) for (let aim = -1.9; aim <= 1.9001; aim += 0.1) list.push({ v, aim, spin });
    return { team, stones: cloneStones(stones), last, list, i: 0, best: null };
  }
  function planRun(job, ms) {
    const t0 = performance.now();
    while (job.i < job.list.length) {
      const q = job.list[job.i++], r = simulate(job.stones, job.team, q), val = evalFor(job.team, r.stones, job.last) - (q.v > 2.6 ? 1 : 0);
      if (!job.best || val > job.best.val) job.best = { v: q.v, aim: q.aim, spin: q.spin, val, hit: !!r.firstHit, L: r.shooter.path };
      if (ms != null && (job.i & 7) === 0 && performance.now() - t0 > ms) return null;
    }
    return job.best;
  }
  function cpuPlan(team, stones, last) { return planRun(planJob(team, stones, last)); }

  // ---------- 状態 ----------
  const st = {
    mode: 'practice', phase: 'aim', stones: [], turn: 0, per: 4, ends: 2, endNo: 1, first: 1, thrown: [0, 0], scores: [[], []], level: 1, ts: 2,
    guide: false, wobble: true, snd: false, P: { v: K.VDEF, aim: K.AIMDEF, spin: 1 }, hold: false, swUntil: 0, keySw: false, btnSw: false, clock: 0, acc: 0, wait: 0,
    cam: 0, camInit: false, shake: 0, banner: null, last: null, sc: null, scT: 0, trail: [], plan: null, cpuAim: null, shooter: null, sweeping: false,
    result: null, demo: null, drag: false, pred: null, predKey: '', lastThrow: null, vAim: null, matches: 0,
  };
  const FX = [], POP = [], CONF = [];

  // ---------- 音（はじめはオフ） ----------
  let AC = null, slideN = null, slideG = null;
  function ac() { if (!st.snd) return null; try { AC = AC || new (window.AudioContext || window.webkitAudioContext)(); if (AC.state === 'suspended') AC.resume(); return AC; } catch (_) { return null; } }
  function tone(f, dur, vol, type, when) { const a = ac(); if (!a) return; const o = a.createOscillator(), g = a.createGain(), t = a.currentTime + (when || 0); o.type = type || 'sine'; o.frequency.setValueAtTime(f, t); g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); o.connect(g).connect(a.destination); o.start(t); o.stop(t + dur + 0.02); }
  function noise(dur, freq, vol) { const a = ac(); if (!a) return; const n = Math.floor(a.sampleRate * dur), b = a.createBuffer(1, n, a.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / n); const s = a.createBufferSource(), f = a.createBiquadFilter(), g = a.createGain(); s.buffer = b; f.type = 'bandpass'; f.frequency.value = freq; g.gain.value = vol; s.connect(f).connect(g).connect(a.destination); s.start(); }
  const sHit = vn => { tone(170 + Math.min(vn, 4) * 30, 0.18, Math.min(0.5, 0.12 + vn * 0.1), 'triangle'); noise(0.07, 2200, Math.min(0.5, 0.1 + vn * 0.1)); };
  const sScore = n => { for (let i = 0; i < Math.max(1, n); i++) tone(660 + i * 110, 0.22, 0.16, 'sine', i * 0.13); };

  // ---------- 対戦の進行 ----------
  const playerRun = () => st.phase === 'run' && st.shooter && st.shooter.team === 0 && st.shooter.on && st.shooter.mv;
  function setBanner(text, col, dur) { st.banner = { text, col: col || '#fff', t: 0, dur: dur || 1.6 }; }
  function startPractice() { st.job = null; st.plan = null; st.mode = 'practice'; st.phase = 'aim'; st.stones = []; st.turn = 0; st.sc = null; st.trail = []; st.result = null; st.demo = null; st.shooter = null; CONF.length = 0; ui(); }
  function startMatch(o) {
    o = o || {}; if (o.ends) st.ends = +o.ends; if (o.per) st.per = +o.per; if (o.level != null) st.level = +o.level;
    st.mode = 'match'; st.endNo = 1; st.first = o.first != null ? +o.first : 1; st.scores = [[], []]; st.result = null; st.mE = st.ends; st.mP = st.per; CONF.length = 0; beginEnd();
  }
  function beginEnd() { st.stones = []; st.thrown = [0, 0]; st.turn = st.first; st.sc = null; st.trail = []; st.shooter = null; setBanner('第' + st.endNo + 'エンド', '#fff', 1.4); nextTurn(); }
  function nextTurn() {
    if (st.mode === 'match' && st.thrown[0] >= st.mP && st.thrown[1] >= st.mP) { st.phase = 'score'; st.sc = scoreOf(st.stones); st.scT = 0; sScore(st.sc.pts); setBanner(st.sc.team < 0 ? '0点（ブランクエンド）' : TEAM[st.sc.team] + 'に ' + st.sc.pts + '点！', st.sc.team < 0 ? '#fff' : COL[st.sc.team], 2.4); ui(); return; }
    if (st.mode === 'match' && st.turn === 1) { st.phase = 'think'; st.wait = 1.1; st.plan = null; st.job = null; } else st.phase = 'aim';
    ui();
  }
  function cpuThrow() {
    const plan = st.plan || cpuPlan(1, st.stones, st.thrown[0] + st.thrown[1] === st.mP * 2 - 1), L = K.CPU[st.level];
    st.plan = plan; doThrow(1, plan.v * (1 + gauss() * L.sv), plan.aim + gauss() * L.sa, plan.spin);
  }
  function doThrow(team, v, aim, spin) {
    st.trail = [[0, 0, 0]]; st.sc = null;
    st.shooter = launch(st.stones, team, v, aim, spin); st.lastThrow = { team, v, aim, spin };
    if (st.mode === 'match') st.thrown[team]++;
    st.phase = 'run'; st.acc = 0; st.hold = false; st.swUntil = 0; st.sweeping = false; st.result = null;
    noise(0.5, 300, 0.12); ui();
  }
  function playerThrow(noWobble) {
    if (st.phase !== 'aim') return false;
    const e = (st.wobble && !noWobble) ? K.ERR[0] + Math.random() * (K.ERR[1] - K.ERR[0]) : 0;
    st.vAim = st.P.v; doThrow(0, st.P.v * (1 + e), st.P.aim, st.P.spin); return true;
  }
  function whereText(s) {
    if (!s.on) return s.out === 'side' ? 'サイドラインにふれて、アウト' : s.out === 'back' ? 'バックラインをこえて、アウト' : 'ホッグラインをこえず、アウト';
    const d = distTee(s);
    if (d <= K.RB) return 'ど真ん中（ボタンの上）';
    if (d <= K.R12 + R) return 'ハウスの中';
    if (s.y < TEE) return 'ハウスの手前（ガードの場所）';
    return 'ハウスの外';
  }
  function onStop() {
    const ev = []; settle(st.stones, ev); const s = st.shooter;
    st.result = { team: s.team, on: s.on, out: s.out, d: distTee(s), path: s.path, T: s.T, swept: s.swept, v0: s.v0, hit: s.hit, where: whereText(s), x: s.x, y: s.y, calc: stopDist(s.v0) };
    if (s.on && !s.hit) { const d = st.result.d; if (d <= K.RB) setBanner('ど真ん中！', '#fde047', 1.8); else if (d <= K.R4) setBanner('ナイスショット！', '#fff', 1.5); }
    st.phase = 'settle'; st.wait = st.mode === 'match' ? 0.9 : 0.35; st.sweeping = false; ui();
  }
  function afterSettle() {
    st.demo = null;
    if (st.mode === 'match') { st.turn = 1 - st.turn; if (st.thrown[st.turn] >= st.mP) st.turn = 1 - st.turn; nextTurn(); }
    else { st.phase = 'aim'; ui(); }
  }
  function nextEnd() {
    if (st.phase !== 'score') return;
    const sc = st.sc; st.scores[0].push(sc.team === 0 ? sc.pts : 0); st.scores[1].push(sc.team === 1 ? sc.pts : 0);
    if (sc.team >= 0) st.first = sc.team;
    if (st.endNo < st.mE) { st.endNo++; beginEnd(); return; }
    const a = total(0), b = total(1); st.phase = 'over'; st.matches++;
    st.final = { a, b, win: a > b ? 0 : a < b ? 1 : -1 };
    setBanner(a > b ? 'あなたの勝ち！' : a < b ? 'CPUの勝ち' : '引き分け', a > b ? '#fde047' : '#fff', 3);
    if (a > b) { sScore(4); if (!RM) for (let i = 0; i < 120; i++) CONF.push({ x: Math.random(), y: -Math.random() * 0.4, vx: (Math.random() - 0.5) * 0.25, vy: 0.25 + Math.random() * 0.35, r: Math.random() * 6.28, vr: (Math.random() - 0.5) * 8, c: ['#ef4444', '#facc15', '#38bdf8', '#34d399', '#f472b6'][i % 5], s: 4 + Math.random() * 5 }); }
    ui();
  }
  const total = t => st.scores[t].reduce((a, b) => a + b, 0);

  // ---------- お手本 ----------
  function demo(kind) {
    if (st.mode !== 'practice' || st.phase !== 'aim') return false;
    st.stones = []; let p, msg;
    if (kind === 'draw') { p = solveStop(0, TEE, 1); msg = 'お手本「ドロー」：ハウスの中にぴたりと止める投げ方。曲がる分だけ、左をねらって投げています。'; }
    else if (kind === 'guard') { p = solveStop(0, TEE - 3.3, -1); msg = 'お手本「ガード」：ハウスの手前に止めて、あとから投げるストーンを守るかべにします。ドローより少し弱く投げます。'; }
    else { const t = mkStone(1, 0, TEE); st.stones.push(t); p = solveHit(st.stones, t, 3.6, 1) || { v: 3.6, aim: 0, spin: 1 }; msg = 'お手本「テイクアウト」：強く投げて、相手のストーンをはじき出します。速いので、あまり曲がりません。真正面から当たると、投げたストーンはその場に止まります。'; }
    st.P.v = Math.round(p.v * 100) / 100; st.P.aim = Math.round(p.aim * 100) / 100; st.P.spin = p.spin; st.demo = { kind, msg };
    st.vAim = st.P.v; doThrow(0, p.v, p.aim, p.spin); return true;
  }

  // ---------- 1コマ進める ----------
  function simStep() {
    const s = st.shooter; let sw = false;
    if (s && s.on && s.mv) {
      if (s.team === 0 && !st.demo) sw = st.hold || st.keySw || st.btnSw || st.clock < st.swUntil;
      else if (s.team === 1 && st.plan && !st.plan.hit && !s.hit) sw = s.path + stopDist(Math.hypot(s.vx, s.vy)) < st.plan.L - 0.03;
    }
    st.sweeping = sw; const ev = [];
    const mv = stepWorld(st.stones, DT, sw, ev);
    for (const e of ev) {
      if (e.type === 'hit') { sHit(e.vn); if (!RM) { st.shake = Math.min(7, 2 + e.vn * 2.2); for (let i = 0; i < 14; i++) { const a = Math.random() * 6.28, sp = (0.3 + Math.random()) * (0.5 + e.vn * 0.5); FX.push({ k: 'chip', x: e.x, y: e.y, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp, t: 0, d: 0.5 + Math.random() * 0.4 }); } FX.push({ k: 'ring', x: e.x, y: e.y, t: 0, d: 0.45 }); } if (e.vn > 1.2 && e.a.team !== e.b.team) setBanner('ヒット！', '#fff', 0.9); }
      else if (e.type === 'out') { if (!RM) FX.push({ k: 'ring', x: e.s.x, y: e.s.y, t: 0, d: 0.5 }); }
    }
    if (s && s.on) { const t = st.trail, l = t[t.length - 1]; if (!l || Math.hypot(s.x - l[0], s.y - l[1]) > 0.12 || (sw ? 1 : 0) !== l[2]) t.push([s.x, s.y, sw ? 1 : 0]); }
    if (sw && s && !RM && Math.random() < 0.6) { const u = Math.hypot(s.vx, s.vy) || 1; FX.push({ k: 'mist', x: s.x + s.vx / u * (R + 0.25) + (Math.random() - 0.5) * 0.3, y: s.y + s.vy / u * (R + 0.25), vx: (Math.random() - 0.5) * 0.5, vy: s.vy * 0.2, t: 0, d: 0.5 }); }
    if (sw && Math.random() < 0.12) noise(0.09, 3200, 0.07);
    if (!mv) onStop();
  }
  function tick(dt) {
    st.clock += dt;
    if (st.phase === 'think') { st.wait -= dt; if (!st.plan) { st.job = st.job || planJob(1, st.stones, st.thrown[0] + st.thrown[1] === st.mP * 2 - 1); st.plan = planRun(st.job, 7); if (st.plan) st.job = null; } if (st.wait <= 0 && st.plan) cpuThrow(); }
    else if (st.phase === 'run') { st.acc += dt * st.ts; let n = 0; while (st.acc >= DT && n < 30 && st.phase === 'run') { st.acc -= DT; n++; simStep(); } if (n >= 30) st.acc = 0; }
    else if (st.phase === 'settle') { st.wait -= dt; if (st.wait <= 0) afterSettle(); }
    else if (st.phase === 'score') st.scT += dt;
    if (st.banner) { st.banner.t += dt; if (st.banner.t > st.banner.dur) st.banner = null; }
    st.shake *= Math.pow(0.001, dt);
    for (let i = FX.length - 1; i >= 0; i--) { const f = FX[i]; f.t += dt; if (f.vx != null) { f.x += f.vx * dt; f.y += f.vy * dt; } if (f.t > f.d) FX.splice(i, 1); }
    for (let i = CONF.length - 1; i >= 0; i--) { const c = CONF[i]; c.x += c.vx * dt; c.y += c.vy * dt; c.r += c.vr * dt; if (c.y > 1.15) CONF.splice(i, 1); }
    hud();
  }

  // ---------- 絵 ----------
  const cv = $('cgMain'), cx2 = cv.getContext('2d'); let VW = 600, VH = 450, SC = 60, CXp = 300, VIS = 7.5, pebble = null;
  function fit(c) { const w = c.clientWidth || 600, h = c.clientHeight || 400, d = Math.min(2, window.devicePixelRatio || 1); if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); } const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); return [w, h, g]; }
  function mkPebble() { const p = document.createElement('canvas'); p.width = p.height = 180; const g = p.getContext('2d'); for (let i = 0; i < 260; i++) { const x = Math.random() * 180, y = Math.random() * 180, r = 0.5 + Math.random() * 1.3; g.fillStyle = Math.random() < 0.5 ? 'rgba(255,255,255,.55)' : 'rgba(125,170,205,.20)'; g.beginPath(); g.arc(x, y, r, 0, 6.28); g.fill(); } return p; }
  const camHouse = () => BACK + 0.95 - VIS / 2, camMin = () => -1.5 + VIS / 2;
  function camTarget() {
    if (st.phase === 'run' || st.phase === 'settle') { let f = st.shooter && st.shooter.on ? st.shooter : null; if (!f || !f.mv) { let b = null; for (const s of st.stones) if (s.on && s.mv && (!b || Math.hypot(s.vx, s.vy) > Math.hypot(b.vx, b.vy))) b = s; f = b || f; } if (f) return clamp(f.y + VIS * 0.2, camMin(), camHouse()); }
    return camHouse();
  }
  const X = x => CXp + x * SC, Y = y => VH / 2 - (y - st.cam) * SC;
  function rr(c, x, y, w, h, r) { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
  function drawStone(c, px, py, r, team, ang, glow, alpha) {
    c.save(); if (alpha != null) c.globalAlpha = alpha;
    c.fillStyle = 'rgba(15,23,42,.26)'; c.beginPath(); c.ellipse(px + r * 0.16, py + r * 0.24, r * 1.03, r * 1.0, 0, 0, 6.28); c.fill();
    if (glow) { c.strokeStyle = glow; c.lineWidth = Math.max(2, r * 0.3); c.beginPath(); c.arc(px, py, r * 1.28, 0, 6.28); c.stroke(); }
    let g = c.createRadialGradient(px - r * 0.35, py - r * 0.4, r * 0.1, px, py, r); g.addColorStop(0, '#f8fafc'); g.addColorStop(0.55, '#a8b3c2'); g.addColorStop(1, '#4b5768');
    c.fillStyle = g; c.beginPath(); c.arc(px, py, r, 0, 6.28); c.fill();
    c.strokeStyle = 'rgba(30,41,59,.55)'; c.lineWidth = Math.max(1, r * 0.1); c.beginPath(); c.arc(px, py, r * 0.93, 0, 6.28); c.stroke();
    g = c.createRadialGradient(px - r * 0.2, py - r * 0.25, r * 0.05, px, py, r * 0.68); g.addColorStop(0, team ? '#fef08a' : '#fca5a5'); g.addColorStop(0.6, COL[team]); g.addColorStop(1, COLD[team]);
    c.fillStyle = g; c.beginPath(); c.arc(px, py, r * 0.66, 0, 6.28); c.fill();
    c.translate(px, py); c.rotate(ang);
    c.fillStyle = COLD[team]; rr(c, -r * 0.13, -r * 0.6, r * 0.26, r * 0.74, r * 0.12); c.fill();
    c.fillStyle = 'rgba(255,255,255,.35)'; rr(c, -r * 0.05, -r * 0.54, r * 0.08, r * 0.5, r * 0.04); c.fill();
    c.fillStyle = '#0f172a'; c.beginPath(); c.arc(0, r * 0.1, r * 0.12, 0, 6.28); c.fill();
    c.restore();
  }
  function drawHouse(c, ty) {
    const px = X(0), py = Y(ty); if (py < -K.R12 * SC - 20 || py > VH + K.R12 * SC + 20) return;
    const ring = (r, col) => { c.fillStyle = col; c.beginPath(); c.arc(px, py, r * SC, 0, 6.28); c.fill(); };
    ring(K.R12, '#2563eb'); ring(K.R8, '#f1f7fb'); ring(K.R4, '#dc2626'); ring(K.RB, '#f8fafc');
    c.strokeStyle = 'rgba(15,23,42,.35)'; c.lineWidth = 1; for (const r of [K.R12, K.R8, K.R4, K.RB]) { c.beginPath(); c.arc(px, py, r * SC, 0, 6.28); c.stroke(); }
  }
  function drawBrush(c, wx, wy, hx, hy, col, side) {
    const px = X(wx), py = Y(wy), a = Math.atan2(-hy, hx);
    c.save(); c.translate(px, py); c.rotate(a + Math.PI / 2);
    c.strokeStyle = '#475569'; c.lineWidth = Math.max(2, SC * 0.035); c.lineCap = 'round'; c.beginPath(); c.moveTo(0, 0); c.lineTo(side * SC * 0.75, SC * 0.55); c.stroke();
    c.fillStyle = 'rgba(15,23,42,.22)'; rr(c, -SC * 0.15 + 2, -SC * 0.045 + 3, SC * 0.3, SC * 0.09, 3); c.fill();
    c.fillStyle = col; rr(c, -SC * 0.15, -SC * 0.045, SC * 0.3, SC * 0.09, 3); c.fill();
    c.fillStyle = 'rgba(255,255,255,.5)'; c.fillRect(-SC * 0.13, -SC * 0.03, SC * 0.26, SC * 0.02);
    c.restore();
  }
  function prediction() {
    const key = [st.P.v, st.P.aim, st.P.spin, st.stones.length, st.stones.reduce((a, s) => a + s.x + s.y * 3, 0).toFixed(3)].join('|');
    if (key !== st.predKey) { st.predKey = key; st.pred = simulate(st.stones, 0, st.P, true); }
    return st.pred;
  }
  function draw() {
    const f = fit(cv), c = f[2]; VW = f[0]; VH = f[1];
    SC = Math.min(VW / (W + 0.5), VH / 7.4); CXp = VW / 2; VIS = VH / SC;
    const ct = camTarget(); if (!st.camInit || RM) { st.cam = ct; st.camInit = true; } else st.cam += (ct - st.cam) * 0.14;
    c.clearRect(0, 0, VW, VH);
    let g = c.createLinearGradient(0, 0, VW, 0); g.addColorStop(0, '#0b1220'); g.addColorStop(0.5, '#13213a'); g.addColorStop(1, '#0b1220'); c.fillStyle = g; c.fillRect(0, 0, VW, VH);
    c.save(); if (st.shake > 0.2 && !RM) c.translate((Math.random() - 0.5) * st.shake, (Math.random() - 0.5) * st.shake);
    // 氷
    const x0 = X(-HW), x1 = X(HW), yT = Math.max(-10, Y(YMAX)), yB = Math.min(VH + 10, Y(YMIN));
    g = c.createLinearGradient(x0, 0, x1, 0); g.addColorStop(0, '#dcebf5'); g.addColorStop(0.5, '#f4fafd'); g.addColorStop(1, '#dcebf5'); c.fillStyle = g; c.fillRect(x0, yT, x1 - x0, yB - yT);
    c.save(); c.beginPath(); c.rect(x0, yT, x1 - x0, yB - yT); c.clip();
    pebble = pebble || mkPebble(); const off = ((st.cam * SC) % 180 + 180) % 180; c.translate(x0, off - 180); c.fillStyle = c.createPattern(pebble, 'repeat'); c.fillRect(0, 0, x1 - x0, VH + 360); c.translate(-x0, 180 - off);
    drawHouse(c, TEE); drawHouse(c, NEARHOUSE);
    // 線
    c.fillStyle = '#b91c1c'; for (const hy of [HOGF, 0]) { const y = Y(hy), hh = Math.max(3, 0.102 * SC); c.fillRect(x0, y, x1 - x0, hh); }
    c.strokeStyle = '#1e293b'; c.lineWidth = 1.2; c.beginPath();
    for (const ly of [TEE, BACK, NEARHOUSE, NEARHOUSE - K.BACKT]) { c.moveTo(x0, Y(ly)); c.lineTo(x1, Y(ly)); }
    c.moveTo(X(0), Y(TEE + K.HACKT)); c.lineTo(X(0), Y(NEARHOUSE - K.HACKT)); c.stroke();
    c.fillStyle = '#0f172a'; for (const hk of [TEE + K.HACKT, NEARHOUSE - K.HACKT]) for (const sgn of [-1, 1]) { rr(c, X(sgn * 0.15) - 6, Y(hk) - 4, 12, 8, 2); c.fill(); }
    c.font = '800 11px ' + FONT; c.fillStyle = 'rgba(30,41,59,.6)'; c.textAlign = 'left';
    const lab = (t, wy) => { const y = Y(wy); if (y > 12 && y < VH - 4) c.fillText(t, x0 + 5, y - 4); };
    lab('ホッグライン', HOGF); lab('ティーライン', TEE); lab('バックライン', BACK); lab('ここで手をはなす（ホッグライン）', 0);
    // すべったあと
    const tr = st.trail;
    if (tr.length > 1) { c.lineCap = 'round'; for (let i = 1; i < tr.length; i++) { const a = tr[i - 1], b = tr[i]; c.strokeStyle = b[2] ? 'rgba(56,189,248,.55)' : 'rgba(100,116,139,.22)'; c.lineWidth = b[2] ? R * SC * 1.5 : R * SC * 0.7; c.beginPath(); c.moveTo(X(a[0]), Y(a[1])); c.lineTo(X(b[0]), Y(b[1])); c.stroke(); } }
    // ねらい
    const showAim = st.phase === 'aim' || (st.phase === 'think' && st.plan);
    if (showAim) {
      const ax = st.phase === 'aim' ? st.P.aim : st.plan.aim, tm = st.phase === 'aim' ? 0 : 1, by = Y(TEE), bx = X(ax);
      c.setLineDash([6, 6]); c.strokeStyle = tm ? 'rgba(161,98,7,.7)' : 'rgba(185,28,28,.7)'; c.lineWidth = 2; c.beginPath(); c.moveTo(X(0), Y(0)); c.lineTo(bx, by); c.stroke(); c.setLineDash([]);
      if (st.guide && st.phase === 'aim') {
        const p = prediction(); c.strokeStyle = 'rgba(249,115,22,.85)'; c.lineWidth = 2.5; c.setLineDash([3, 5]); c.beginPath(); p.pts.forEach((q, i) => { i ? c.lineTo(X(q[0]), Y(q[1])) : c.moveTo(X(q[0]), Y(q[1])); }); c.stroke(); c.setLineDash([]);
        if (p.shooter.on) drawStone(c, X(p.shooter.x), Y(p.shooter.y), R * SC, 0, 0, null, 0.45);
      }
      const wob = RM ? 0 : Math.sin(st.clock * 3) * 3;
      c.save(); c.translate(bx, by); c.strokeStyle = '#334155'; c.lineWidth = 3; c.lineCap = 'round'; c.beginPath(); c.moveTo(0, 0); c.lineTo(SC * 0.25, -SC * 0.95 + wob); c.stroke();
      c.fillStyle = COL[tm]; rr(c, -SC * 0.17, -SC * 0.05, SC * 0.34, SC * 0.1, 3); c.fill(); c.strokeStyle = '#0f172a'; c.lineWidth = 1; c.stroke();
      c.fillStyle = '#0f172a'; c.font = '800 11px ' + FONT; c.textAlign = 'center'; c.fillText(tm ? 'CPUのねらい' : 'ねらう場所', 0, SC * 0.05 + 16); c.restore();
    }
    // 得点の線
    if (st.phase === 'score' && st.sc) {
      st.sc.all.forEach((o, i) => { const k = clamp(st.scT * 2.2 - i * 0.35, 0, 1); if (k <= 0) return; const cnt = i < st.sc.pts; c.strokeStyle = cnt ? '#16a34a' : 'rgba(71,85,105,.7)'; c.lineWidth = cnt ? 2.5 : 1.5; c.setLineDash(cnt ? [] : [4, 4]); c.beginPath(); c.moveTo(X(0), Y(TEE)); c.lineTo(X(o.s.x * k), Y(TEE + (o.s.y - TEE) * k)); c.stroke(); c.setLineDash([]); });
    }
    // ストーン
    const rpx = R * SC;
    for (const s of st.stones) {
      if (!s.on) continue; const py = Y(s.y); if (py < -30 || py > VH + 30) continue;
      let glow = null;
      if (st.phase === 'score' && st.sc) { const i = st.sc.all.findIndex(o => o.s === s); if (i >= 0 && i < st.sc.pts && st.scT * 2.2 - i * 0.35 > 1) glow = 'rgba(34,197,94,' + (RM ? 0.9 : 0.6 + 0.35 * Math.sin(st.clock * 6)) + ')'; }
      else if (s === st.shooter && s.mv && st.sweeping) glow = 'rgba(56,189,248,.8)';
      if (s.mv && !RM) { const v = Math.hypot(s.vx, s.vy); if (v > 0.6) { c.strokeStyle = 'rgba(255,255,255,.55)'; c.lineWidth = 1.5; for (let k = -1; k <= 1; k++) { const ox = -s.vy / v * k * rpx * 0.55, oy = s.vx / v * k * rpx * 0.55, L = Math.min(1.1, v * 0.3); c.beginPath(); c.moveTo(X(s.x) + ox - s.vx / v * rpx, py + oy * -1 + s.vy / v * rpx); c.lineTo(X(s.x) + ox - s.vx / v * (rpx + L * SC), py - oy + s.vy / v * (rpx + L * SC)); c.stroke(); } } }
      drawStone(c, X(s.x), py, rpx, s.team, s.ang, glow);
    }
    if (st.phase === 'score' && st.sc) st.sc.all.forEach((o, i) => { if (i < st.sc.pts && st.scT * 2.2 - i * 0.35 > 1) { c.font = '900 15px ' + FONT; c.textAlign = 'center'; c.lineWidth = 3; c.strokeStyle = '#fff'; c.strokeText('+1', X(o.s.x), Y(o.s.y) - rpx - 6); c.fillStyle = '#15803d'; c.fillText('+1', X(o.s.x), Y(o.s.y) - rpx - 6); } });
    // ブラシ
    const sh = st.shooter;
    if (sh && sh.on && sh.mv && st.phase === 'run') {
      const v = Math.hypot(sh.vx, sh.vy) || 1, ux = sh.vx / v, uy = sh.vy / v, ph = RM ? 0 : st.clock * 26;
      for (let i = 0; i < 2; i++) {
        const side = i ? 1 : -1, ahead = R + 0.28 + i * 0.26, lat = st.sweeping ? Math.sin(ph + i * 2.1) * 0.17 : side * 0.36;
        drawBrush(c, sh.x + ux * ahead + uy * lat, sh.y + uy * ahead - ux * lat, ux, uy, st.sweeping ? '#0ea5e9' : COLD[sh.team], side);
      }
    }
    // エフェクト
    for (const f of FX) {
      const k = f.t / f.d;
      if (f.k === 'chip') { c.fillStyle = 'rgba(255,255,255,' + (1 - k) + ')'; c.beginPath(); c.arc(X(f.x), Y(f.y), 2.2 * (1 - k) + 0.6, 0, 6.28); c.fill(); }
      else if (f.k === 'ring') { c.strokeStyle = 'rgba(14,165,233,' + (1 - k) * 0.8 + ')'; c.lineWidth = 3 * (1 - k) + 1; c.beginPath(); c.arc(X(f.x), Y(f.y), (R + k * 0.6) * SC, 0, 6.28); c.stroke(); }
      else { c.fillStyle = 'rgba(186,230,253,' + (1 - k) * 0.7 + ')'; c.beginPath(); c.arc(X(f.x), Y(f.y), 3 + k * 7, 0, 6.28); c.fill(); }
    }
    c.restore();
    // かべ
    c.fillStyle = '#1e293b'; c.fillRect(x0 - 5, 0, 5, VH); c.fillRect(x1, 0, 5, VH);
    c.restore();
    // 全体の地図（左）
    const mg = x0 - 5; if (mg >= 12) {
      const mw = clamp(mg - 8, 6, 22), mx = (mg - mw) / 2, my0 = VH - 10, my1 = 44, m = y => my0 + (y - YMIN) / (YMAX - YMIN) * (my1 - my0);
      c.fillStyle = '#e2eef6'; rr(c, mx, my1, mw, my0 - my1, 3); c.fill();
      for (const hy of [TEE, NEARHOUSE]) { c.fillStyle = '#2563eb'; c.beginPath(); c.arc(mx + mw / 2, m(hy), mw * 0.42, 0, 6.28); c.fill(); c.fillStyle = '#dc2626'; c.beginPath(); c.arc(mx + mw / 2, m(hy), mw * 0.17, 0, 6.28); c.fill(); }
      c.fillStyle = '#b91c1c'; c.fillRect(mx, m(0) - 1, mw, 2); c.fillRect(mx, m(HOGF) - 1, mw, 2);
      c.strokeStyle = '#f97316'; c.lineWidth = 1.5; c.strokeRect(mx - 1, m(st.cam + VIS / 2), mw + 2, m(st.cam - VIS / 2) - m(st.cam + VIS / 2));
      for (const s of st.stones) if (s.on) { c.fillStyle = COL[s.team]; c.strokeStyle = '#0f172a'; c.lineWidth = 0.8; c.beginPath(); c.arc(mx + mw / 2 + s.x / HW * mw / 2, m(s.y), Math.max(2, mw * 0.16), 0, 6.28); c.fill(); c.stroke(); }
    }
    // 速さメーター（右・広い画面だけ）
    const rg = VW - x1 - 5; if (rg >= 70 && sh && st.phase === 'run') {
      const v = Math.hypot(sh.vx, sh.vy), gx = x1 + 5 + rg / 2 - 9, gy0 = VH - 40, gy1 = 120, k = clamp(v / 4.2, 0, 1);
      c.fillStyle = 'rgba(226,232,240,.18)'; rr(c, gx, gy1, 18, gy0 - gy1, 9); c.fill();
      c.fillStyle = st.sweeping ? '#38bdf8' : COL[sh.team]; rr(c, gx, gy0 - (gy0 - gy1) * k, 18, Math.max(18, (gy0 - gy1) * k), 9); c.fill();
      c.fillStyle = '#e2e8f0'; c.font = '800 12px ' + FONT; c.textAlign = 'center'; c.fillText('秒速', gx + 9, gy1 - 26); c.font = '900 15px ' + FONT; c.fillText(v.toFixed(2) + 'm', gx + 9, gy1 - 8);
    }
    // スイープの合図
    if (playerRun() && !st.demo) {
      const a = st.sweeping ? 1 : (RM ? 0.85 : 0.6 + 0.3 * Math.sin(st.clock * 5)), t = st.sweeping ? '🧹 スイープ中！' : '🧹 連打・長押しでスイープ';
      c.font = '900 ' + (VW < 420 ? 15 : 18) + 'px ' + FONT; c.textAlign = 'center'; const tw = c.measureText(t).width + 26;
      c.fillStyle = st.sweeping ? 'rgba(14,165,233,' + 0.92 + ')' : 'rgba(15,23,42,' + 0.72 * a + ')'; rr(c, VW / 2 - tw / 2, VH - 50, tw, 34, 17); c.fill(); c.fillStyle = '#fff'; c.fillText(t, VW / 2, VH - 27);
    }
    // 大きな文字
    if (st.banner) {
      const b = st.banner, k = RM ? 1 : Math.min(1, b.t / 0.18), a = clamp((b.dur - b.t) / 0.3, 0, 1), fs = Math.min(40, VW / 9) * (0.7 + 0.3 * k);
      c.globalAlpha = a; c.font = '900 ' + fs + 'px ' + FONT; c.textAlign = 'center'; c.lineWidth = 6; c.strokeStyle = 'rgba(15,23,42,.85)'; c.strokeText(b.text, VW / 2, VH * 0.7); c.fillStyle = b.col; c.fillText(b.text, VW / 2, VH * 0.7); c.globalAlpha = 1;
    }
    for (const p of CONF) { c.save(); c.translate(p.x * VW, p.y * VH); c.rotate(p.r); c.fillStyle = p.c; c.fillRect(-p.s / 2, -p.s / 4, p.s, p.s / 2); c.restore(); }
  }

  // ---------- 画面の文字 ----------
  const fm = (v, n) => v.toFixed(n == null ? 2 : n);
  function hud() {
    let t;
    const sh = st.shooter;
    if (st.phase === 'run' && sh && sh.on && sh.mv) { const v = Math.hypot(sh.vx, sh.vy), rest = stopDist(v); t = (st.mode === 'match' ? TEAM[sh.team] + '｜' : '') + '速さ 秒速' + fm(v) + 'm｜このままだと、あと' + fm(rest, 1) + 'm'; }
    else if (st.mode === 'match') { t = '第' + st.endNo + 'エンド（全' + st.mE + '）｜のこり あなた' + (st.mP - st.thrown[0]) + '・CPU' + (st.mP - st.thrown[1]); if (st.phase === 'think') t += '｜CPUが考え中…'; }
    else t = 'れんしゅう｜何回でも投げられます';
    if ($('cgHud').textContent !== t) $('cgHud').textContent = t;
  }
  function board() {
    const n = st.mode === 'match' ? st.mE : st.ends; let h = '<thead><tr><th>エンド</th>';
    for (let i = 1; i <= n; i++) h += '<th>' + i + '</th>'; h += '<th>合計</th></tr></thead><tbody>';
    for (const t of [0, 1]) { h += '<tr><td><i style="background:' + COL[t] + '"></i>' + TEAM[t] + '（' + TN[t] + '）</td>'; for (let i = 0; i < n; i++) h += '<td>' + (st.mode === 'match' && st.scores[t][i] != null ? st.scores[t][i] : '') + '</td>'; h += '<td class="tot">' + (st.mode === 'match' ? total(t) : '—') + '</td></tr>'; }
    $('cgBoard').innerHTML = h + '</tbody>';
  }
  function labels() {
    const P = st.P; $('cV').value = P.v; $('cAim').value = P.aim;
    $('vV').textContent = '秒速' + fm(P.v) + 'm';
    const d = stopDist(P.v), df = d - TEE;
    $('vVs').textContent = 'スイープなしの道のり ' + fm(d, 1) + 'm → ' + (d < HOGF + R ? 'ホッグラインをこえません（アウト）' : d > BACK + R ? 'ハウスを通りすぎます（テイクアウト向き）' : Math.abs(df) < 0.05 ? 'ハウスの中心あたり' : df < 0 ? '中心の' + fm(-df, 1) + 'm手前' : '中心の' + fm(df, 1) + 'm先');
    $('vAim').textContent = Math.abs(P.aim) < 0.005 ? 'まんなか' : (P.aim < 0 ? '左へ' : '右へ') + fm(Math.abs(P.aim)) + 'm';
    $('vAims').textContent = '曲がる分だけ、反対がわをねらいます（中心まで約' + fm(Math.abs(K.AIMDEF), 1) + 'm曲がる）';
    document.querySelectorAll('#cgSpin button').forEach(b => b.classList.toggle('on', +b.dataset.s === P.spin));
  }
  function ui() {
    const aim = st.phase === 'aim', pr = st.mode === 'practice', tb = $('cgThrow');
    tb.disabled = !(aim || st.phase === 'score' || st.phase === 'over');
    tb.textContent = st.phase === 'score' ? (st.endNo < st.mE ? '▶ 点数を記録して、次のエンドへ' : '▶ 点数を記録して、結果を見る') : st.phase === 'over' ? '🔁 もう一度 対戦する' : aim ? '🥌 投げる' : st.phase === 'think' ? 'CPUの番です…' : 'すべっています…';
    const canSw = st.phase === 'run' && st.shooter && st.shooter.team === 0 && !st.demo; $('cgSweep').disabled = !canSw;
    cv.style.touchAction = canSw ? 'none' : 'pan-y'; cv.style.cursor = canSw ? 'grabbing' : aim ? 'ew-resize' : 'default';
    $('cgMatch').classList.toggle('on', !pr); $('cgPrac').classList.toggle('on', pr);
    $('cgMatch').textContent = pr ? '▶ CPUと対戦する' : '▶ 対戦をやり直す';
    document.querySelectorAll('#cgDemo button').forEach(b => b.disabled = !(pr && aim));
    $('cgPut').disabled = $('cgClear').disabled = !(pr && aim);
    for (const id of ['cV', 'cAim']) $(id).disabled = !aim;
    document.querySelectorAll('#cgSpin button').forEach(b => b.disabled = !aim);
    document.querySelectorAll('#cgTs button').forEach(b => b.classList.toggle('on', +b.dataset.t === st.ts));
    document.querySelectorAll('#cgEnds button').forEach(b => b.classList.toggle('on', +b.dataset.e === st.ends));
    document.querySelectorAll('#cgPer button').forEach(b => b.classList.toggle('on', +b.dataset.p === st.per));
    document.querySelectorAll('#cgLv button').forEach(b => b.classList.toggle('on', +b.dataset.l === st.level));
    $('cgModeT').textContent = pr ? '' : '（' + st.mE + 'エンド・' + st.mP + '投ずつ・CPU ' + ['やさしい', 'ふつう', 'つよい'][st.level] + '）';
    $('cgSnd').textContent = st.snd ? '🔊 音：オン' : '🔇 音：オフ'; $('cgSnd').setAttribute('aria-pressed', st.snd ? 'true' : 'false');
    board(); labels(); stat(); result();
  }
  function stat() {
    let t; const sc = st.sc;
    if (st.demo && st.phase !== 'aim') t = st.demo.msg;
    else if (st.phase === 'score') { t = '第' + st.endNo + 'エンドの結果：' + (sc.team < 0 ? 'ハウスの中にストーンがないので、どちらも0点（ブランクエンド）。' : 'ハウスの中心にいちばん近いのは' + TEAM[sc.team] + '（' + TN[sc.team] + '）。相手のいちばん近いストーンより内がわに' + sc.pts + 'つあるので、' + TEAM[sc.team] + 'に' + sc.pts + '点。' + TEAM[1 - sc.team] + 'は0点です。'); if (sc.team >= 0 && st.endNo < st.mE) t += '次のエンドは、点を取った' + TEAM[sc.team] + 'が先に投げます。'; }
    else if (st.phase === 'over') { const f = st.final; t = '試合終了：あなた ' + f.a + ' － ' + f.b + ' CPU。' + (f.win === 0 ? 'あなたの勝ちです！' : f.win === 1 ? 'CPUの勝ちです。もう一度ちょうせんしてみましょう。' : '引き分けです（正式な試合では、延長エンドをします）。'); }
    else if (st.phase === 'think') t = 'CPUの番です。ブラシを立てた場所をねらって投げてきます。';
    else if (st.phase === 'run' || st.phase === 'settle') t = st.shooter && st.shooter.team === 1 ? 'CPUのストーンがすべっています。' : 'ストーンがすべっています。足りないと思ったら、画面を連打・長押しでスイープ！（のびて、曲がりがへります）';
    else if (st.mode === 'match') t = 'あなたの番です（このエンド ' + (st.thrown[0] + 1) + '投目／' + st.mP + '投）。強さ・ねらう場所・回転を決めて、「投げる」をおしましょう。' + (st.first === 0 ? 'このエンドは、あなたが先に投げます。' : 'このエンドは、あなたが後から投げます（最後に投げられるので有利です）。');
    else t = 'れんしゅう中です。強さ・ねらう場所・回転を決めて「投げる」。なれてきたら「CPUと対戦する」をおしましょう。';
    $('cgStat').textContent = t;
  }
  function result() {
    const r = st.result;
    if (!r) { if (st.phase === 'run') return; $('rPos').textContent = $('rPath').textContent = $('rTime').textContent = $('rSw').textContent = '—'; $('rPosS').textContent = 'ハウスの中心から'; $('rPathS').textContent = '手をはなしてから'; $('rSwS').textContent = ''; return; }
    $('rPos').textContent = r.on ? fm(r.d) + 'm' : 'アウト'; $('rPosS').textContent = r.where;
    $('rPath').textContent = fm(r.path, 1) + 'm'; $('rPathS').textContent = '投げた速さ 秒速' + fm(r.v0) + 'm';
    $('rTime').textContent = fm(r.T, 1) + '秒'; $('rSw').textContent = fm(r.swept, 1) + 'm';
    const gain = r.path - r.calc; $('rSwS').textContent = (!r.hit && r.on && r.swept > 0.05) ? 'スイープで＋' + fm(gain) + 'mのびた' : r.swept > 0.05 ? 'こすった道のり' : 'スイープなし';
    let n = (r.team ? 'CPU' : 'あなた') + 'のストーン：' + r.where + '。';
    if (!r.hit && r.on) n += '式 d＝v²÷(2μg) で計算すると ' + fm(r.v0) + '²÷(2×' + MU + '×' + G + ')＝' + fm(r.calc) + 'm。じっさいにすべった道のりは' + fm(r.path) + 'm' + (r.swept > 0.05 ? '（スイープでのびた分 ＋' + fm(gain) + 'm）。' : '（式とぴったり同じ）。');
    else if (r.hit) n += 'ほかのストーンにぶつかって、速さを受けわたしました。';
    if (r.team === 0 && st.wobble && st.vAim != null && !st.demo && Math.abs(r.v0 - st.vAim) > 0.004) n += '（手もとのぶれ：ねらった秒速' + fm(st.vAim) + 'm → じっさいは秒速' + fm(r.v0) + 'm）';
    $('cgNote').textContent = n;
  }

  // ---------- 操作 ----------
  function setAimPx(e) { const b = cv.getBoundingClientRect(); st.P.aim = Math.round(clamp((e.clientX - b.left - CXp) / SC, -2, 2) * 100) / 100; labels(); }
  cv.addEventListener('pointerdown', e => {
    if (playerRun() && !st.demo) { st.hold = true; st.swUntil = st.clock + 0.4; try { cv.setPointerCapture(e.pointerId); } catch (_) {} e.preventDefault(); }
    else if (st.phase === 'aim') { st.drag = true; setAimPx(e); }
  });
  cv.addEventListener('pointermove', e => { if (st.drag && st.phase === 'aim') setAimPx(e); });
  const up = () => { st.hold = false; st.drag = false; };
  cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up); cv.addEventListener('pointerleave', () => { st.drag = false; });
  cv.addEventListener('contextmenu', e => e.preventDefault());
  const sb = $('cgSweep');
  sb.addEventListener('pointerdown', e => { st.btnSw = true; st.swUntil = st.clock + 0.4; sb.classList.add('on'); e.preventDefault(); });
  for (const k of ['pointerup', 'pointercancel', 'pointerleave']) sb.addEventListener(k, () => { st.btnSw = false; sb.classList.remove('on'); });
  sb.addEventListener('keydown', e => { if (e.key === ' ' || e.key === 'Enter') { st.swUntil = st.clock + 0.4; } });
  window.addEventListener('keydown', e => { if (e.code === 'Space' && playerRun()) { st.keySw = true; st.swUntil = st.clock + 0.4; e.preventDefault(); } });
  window.addEventListener('keyup', e => { if (e.code === 'Space') st.keySw = false; });
  window.addEventListener('blur', () => { st.keySw = st.btnSw = st.hold = false; });
  $('cgThrow').addEventListener('click', () => { if (st.phase === 'aim') playerThrow(); else if (st.phase === 'score') nextEnd(); else if (st.phase === 'over') startMatch(); });
  $('cgMatch').addEventListener('click', () => startMatch());
  $('cgPrac').addEventListener('click', startPractice);
  $('cV').addEventListener('input', e => { st.P.v = +e.target.value; labels(); });
  $('cAim').addEventListener('input', e => { st.P.aim = +e.target.value; labels(); });
  $('cgSpin').addEventListener('click', e => { const b = e.target.closest('button'); if (b && st.phase === 'aim') { st.P.spin = +b.dataset.s; labels(); } });
  $('cgDemo').addEventListener('click', e => { const b = e.target.closest('button'); if (b) demo(b.dataset.d); });
  $('cgPut').addEventListener('click', () => { if (st.mode !== 'practice' || st.phase !== 'aim') return; for (let i = 0; i < 40; i++) { const a = Math.random() * 6.28, r = Math.random() * (K.R8), x = Math.cos(a) * r, y = TEE + Math.sin(a) * r; if (st.stones.every(s => !s.on || Math.hypot(s.x - x, s.y - y) > 2 * R + 0.02)) { st.stones.push(mkStone(1, x, y)); break; } } ui(); });
  $('cgClear').addEventListener('click', () => { if (st.mode === 'practice' && st.phase === 'aim') { st.stones = []; st.trail = []; st.result = null; ui(); } });
  $('cgTs').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.ts = +b.dataset.t; ui(); } });
  $('cgEnds').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.ends = +b.dataset.e; ui(); } });
  $('cgPer').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.per = +b.dataset.p; ui(); } });
  $('cgLv').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.level = +b.dataset.l; ui(); } });
  $('oGuide').addEventListener('change', e => { st.guide = e.target.checked; });
  $('oWob').addEventListener('change', e => { st.wobble = e.target.checked; });
  $('cgSnd').addEventListener('click', () => { st.snd = !st.snd; if (st.snd) tone(660, 0.12, 0.12); ui(); });

  // ---------- 実験③：止まる場所をくらべる ----------
  const lab = { A: { v: K.VDEF, mu: MU, sw: false }, B: { v: K.VDEF, mu: MU, sw: true }, t: -1, run: false };
  const lcv = $('cgLab');
  const lEff = o => o.mu * (o.sw ? K.SWF : 1), lD = o => stopDist(o.v, lEff(o)), lT = o => o.v / (lEff(o) * G);
  const lX = (o, t) => { const T = lT(o); t = Math.min(t, T); return o.v * t - 0.5 * lEff(o) * G * t * t; };
  function labLabels() {
    for (const k of ['A', 'B']) { const o = lab[k], q = k.toLowerCase(); $('lV' + q).value = o.v; $('lM' + q).value = o.mu; $('lS' + q).checked = o.sw; $('lV' + q + 'T').textContent = '秒速' + fm(o.v) + 'm'; $('lM' + q + 'T').textContent = o.mu.toFixed(4) + (o.sw ? ' → こすると' + lEff(o).toFixed(4) : ''); }
    const a = lab.A, b = lab.B, da = lD(a), db = lD(b);
    $('lNote').textContent = 'A：d＝' + fm(a.v) + '²÷(2×' + lEff(a).toFixed(4) + '×' + G + ')＝' + fm(da) + 'm（' + fm(lT(a), 1) + '秒）／B：d＝' + fm(b.v) + '²÷(2×' + lEff(b).toFixed(4) + '×' + G + ')＝' + fm(db) + 'm（' + fm(lT(b), 1) + '秒）。' + (Math.abs(da - db) < 0.005 ? '2つは同じ場所で止まります。' : (db > da ? 'B' : 'A') + 'のほうが' + fm(Math.abs(da - db)) + 'm遠くまで進みます（' + fm(Math.max(da, db) / Math.min(da, db)) + '倍）。') + '手をはなしてからハウスの中心までは' + fm(TEE) + 'mです。';
  }
  function labDraw() {
    const f = fit(lcv), c = f[2], w = f[0], h = f[1], a = lab.A, b = lab.B, mx = Math.max(32, Math.max(lD(a), lD(b)) + 3), pad = 14, sc = (w - pad * 2) / mx, t = lab.t < 0 ? 1e9 : lab.t;
    c.clearRect(0, 0, w, h); let g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#e8f3fa'); g.addColorStop(1, '#d5e7f3'); c.fillStyle = g; c.fillRect(0, 0, w, h);
    const lanes = [h * 0.34, h * 0.72], lh = Math.min(h * 0.3, 70), px = d => pad + d * sc;
    c.font = '800 11px ' + FONT;
    [a, b].forEach((o, i) => {
      const y = lanes[i]; c.fillStyle = '#f5fbfe'; rr(c, pad - 4, y - lh / 2, w - pad * 2 + 8, lh, 8); c.fill(); c.strokeStyle = 'rgba(30,41,59,.25)'; c.lineWidth = 1; c.stroke();
      for (const r of [[K.R12, '#2563eb'], [K.R8, '#f1f7fb'], [K.R4, '#dc2626'], [K.RB, '#fff']]) { c.fillStyle = r[1]; c.beginPath(); c.arc(px(TEE), y, Math.min(r[0] * sc, lh / 2 * r[0] / K.R12), 0, 6.28); c.fill(); }
      const d = lX(o, t), full = lD(o), rpx = clamp(R * sc * 2.2, 7, lh * 0.36);
      c.strokeStyle = o.sw ? 'rgba(56,189,248,.7)' : 'rgba(100,116,139,.35)'; c.lineWidth = rpx * 0.9; c.lineCap = 'round'; c.beginPath(); c.moveTo(px(0), y); c.lineTo(px(d), y); c.stroke();
      c.setLineDash([3, 4]); c.strokeStyle = '#0f172a'; c.lineWidth = 1; c.beginPath(); c.moveTo(px(full), y - lh / 2); c.lineTo(px(full), y + lh / 2); c.stroke(); c.setLineDash([]);
      drawStone(c, px(d), y, rpx, i, RM ? 0 : d * 0.4, null);
      c.fillStyle = '#0f172a'; c.textAlign = px(full) > w - 90 ? 'right' : 'left'; c.fillText((i ? 'B ' : 'A ') + fm(Math.min(d, full), 1) + 'm', px(full) + (px(full) > w - 90 ? -6 : 6), y - lh / 2 + 12);
    });
    c.fillStyle = '#334155'; c.textAlign = 'center'; c.strokeStyle = 'rgba(30,41,59,.5)'; c.lineWidth = 1;
    for (let d = 0; d <= mx; d += (mx > 70 ? 20 : mx > 40 ? 10 : 5)) { c.beginPath(); c.moveTo(px(d), h - 20); c.lineTo(px(d), h - 14); c.stroke(); c.fillText(d + 'm', clamp(px(d), 14, w - 16), h - 3); }
    c.fillStyle = '#1d4ed8'; c.fillText('ハウスの中心 ' + fm(TEE) + 'm', clamp(px(TEE), 70, w - 70), 13);
  }
  function labGo() { lab.t = 0; lab.run = true; }
  for (const k of ['A', 'B']) { const q = k.toLowerCase(), set = () => { lab.t = -1; lab.run = false; labLabels(); labDraw(); };
    $('lV' + q).addEventListener('input', e => { lab[k].v = +e.target.value; set(); }); $('lM' + q).addEventListener('input', e => { lab[k].mu = +e.target.value; set(); }); $('lS' + q).addEventListener('change', e => { lab[k].sw = e.target.checked; set(); }); }
  $('lGo').addEventListener('click', labGo);
  $('lPre').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const k = b.dataset.k;
    if (k === 'sweep') { lab.A = { v: K.VDEF, mu: MU, sw: false }; lab.B = { v: K.VDEF, mu: MU, sw: true }; } else if (k === 'v2') { lab.A = { v: 1.5, mu: MU, sw: false }; lab.B = { v: 3, mu: MU, sw: false }; } else { lab.A = { v: 2, mu: 0.016, sw: false }; lab.B = { v: 2, mu: 0.008, sw: false }; }
    labLabels(); labGo(); });

  // ---------- 実験④：衝突 ----------
  const hit = { v: 2.5, b: 0, t: -1, run: false }, hcv = $('cgHit');
  function collide(v, b) {
    b = clamp(b, 0, 2 * R - 1e-6); const nx = Math.sqrt(4 * R * R - b * b) / (2 * R), ny = b / (2 * R), vn = v * nx, jn = (1 + K.E) / 2 * vn;
    const A = { vx: v - jn * nx, vy: -jn * ny }, B = { vx: jn * nx, vy: jn * ny }, M = K.M;
    return { before: { px: M * v, py: 0, ke: 0.5 * M * v * v }, A: { vx: A.vx, vy: A.vy, v: Math.hypot(A.vx, A.vy) }, B: { vx: B.vx, vy: B.vy, v: Math.hypot(B.vx, B.vy) }, after: { px: M * (A.vx + B.vx), py: M * (A.vy + B.vy), ke: 0.5 * M * (A.vx * A.vx + A.vy * A.vy + B.vx * B.vx + B.vy * B.vy) }, nx, ny };
  }
  function hitLabels() {
    $('hV').value = hit.v; $('hB').value = hit.b; $('hVT').textContent = '秒速' + fm(hit.v) + 'm'; $('hBT').textContent = hit.b < 0.005 ? '0cm（真正面）' : Math.round(hit.b * 100) + 'cm';
    const r = collide(hit.v, hit.b), M = K.M, deg = o => o.v < 1e-6 ? '—' : (Math.atan2(o.vy, o.vx) * 180 / Math.PI).toFixed(0) + '°';
    $('hTb').innerHTML = '<thead><tr><th></th><th>速さ（m/s）</th><th>向き</th><th>運動量 前後の向き（kg·m/s）</th><th>運動量 横の向き（kg·m/s）</th></tr></thead><tbody>'
      + '<tr><td>前：🔴A</td><td>' + fm(hit.v) + '</td><td>0°</td><td>' + fm(M * hit.v) + '</td><td>0.00</td></tr><tr><td>前：🟡B</td><td>0.00</td><td>—</td><td>0.00</td><td>0.00</td></tr>'
      + '<tr><td><b>前の合計</b></td><td></td><td></td><td><b>' + fm(r.before.px) + '</b></td><td><b>0.00</b></td></tr>'
      + '<tr><td>後：🔴A</td><td>' + fm(r.A.v) + '</td><td>' + deg(r.A) + '</td><td>' + fm(M * r.A.vx) + '</td><td>' + fm(M * r.A.vy) + '</td></tr><tr><td>後：🟡B</td><td>' + fm(r.B.v) + '</td><td>' + deg(r.B) + '</td><td>' + fm(M * r.B.vx) + '</td><td>' + fm(M * r.B.vy) + '</td></tr>'
      + '<tr><td><b>後の合計</b></td><td></td><td></td><td><b>' + fm(r.after.px) + '</b></td><td><b>' + fm(Math.abs(r.after.py) < 0.005 ? 0 : r.after.py) + '</b></td></tr></tbody>';
    $('hNote').textContent = (hit.b < 0.005 ? '真正面から当たると、Aは止まり、BがAと同じ速さ（秒速' + fm(r.B.v) + 'm）で動きだします。' : 'ずらして当てると、AとBは別々の向きに分かれます（この設定では、2つの向きの間は90°）。Aに秒速' + fm(r.A.v) + 'm、Bに秒速' + fm(r.B.v) + 'mが分けられました。') + '運動量（重さ' + M + 'kg×速さ）の合計は、前も後も ' + fm(r.before.px) + ' kg·m/s で同じです。※ ここでは摩擦を0として、ぶつかる前後だけを見ています（スローで再生）。';
  }
  function hitDraw() {
    const f = fit(hcv), c = f[2], w = f[0], h = f[1], sc = Math.min(w / 4.4, h / 1.9), ox = w * 0.42, oy = h * 0.5, r = collide(hit.v, hit.b), rpx = R * sc;
    c.clearRect(0, 0, w, h); let g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#eef7fc'); g.addColorStop(1, '#d9eaf5'); c.fillStyle = g; c.fillRect(0, 0, w, h);
    pebble = pebble || mkPebble(); c.fillStyle = c.createPattern(pebble, 'repeat'); c.fillRect(0, 0, w, h);
    const cxA = -Math.sqrt(4 * R * R - hit.b * hit.b), tc = (1.3 + cxA) / hit.v, T = hit.t < 0 ? 0 : hit.t;
    let ax, ay, bx = 0, by = 0, after = T >= tc;
    if (!after) { ax = -1.3 + hit.v * T; ay = -hit.b; } else { const u = T - tc; ax = cxA + r.A.vx * u; ay = -hit.b + r.A.vy * u; bx = r.B.vx * u; by = r.B.vy * u; }
    const PX = x => ox + x * sc, PY = y => oy + y * sc;
    c.setLineDash([4, 5]); c.strokeStyle = 'rgba(30,41,59,.35)'; c.lineWidth = 1; c.beginPath(); c.moveTo(0, PY(-hit.b)); c.lineTo(w, PY(-hit.b)); c.moveTo(0, PY(0)); c.lineTo(w, PY(0)); c.stroke(); c.setLineDash([]);
    const arrow = (x, y, vx, vy, col, t) => { const L = Math.hypot(vx, vy); if (L < 0.02) return; const k = sc * 0.22, ex = PX(x) + vx * k, ey = PY(y) + vy * k, a = Math.atan2(vy, vx); c.strokeStyle = col; c.fillStyle = col; c.lineWidth = 3.5; c.lineCap = 'round'; c.beginPath(); c.moveTo(PX(x), PY(y)); c.lineTo(ex, ey); c.stroke(); c.beginPath(); c.moveTo(ex + Math.cos(a) * 8, ey + Math.sin(a) * 8); c.lineTo(ex + Math.cos(a + 2.5) * 8, ey + Math.sin(a + 2.5) * 8); c.lineTo(ex + Math.cos(a - 2.5) * 8, ey + Math.sin(a - 2.5) * 8); c.closePath(); c.fill(); c.font = '800 12px ' + FONT; c.textAlign = 'center'; c.lineWidth = 3; c.strokeStyle = 'rgba(255,255,255,.9)'; const ty = clamp(ey + (vy >= 0 ? 18 : -10) + (Math.abs(vy) < 0.05 ? -22 : 0), 12, h - 4), tx = clamp(ex, 44, w - 44); c.strokeText(t, tx, ty); c.fillStyle = '#0f172a'; c.fillText(t, tx, ty); };
    drawStone(c, PX(bx), PY(by), rpx, 1, 0, null); drawStone(c, PX(ax), PY(ay), rpx, 0, 0, null);
    if (!after) arrow(ax, ay, hit.v, 0, '#b91c1c', 'A 秒速' + fm(hit.v) + 'm');
    else { arrow(ax, ay, r.A.vx, r.A.vy, '#b91c1c', 'A 秒速' + fm(r.A.v) + 'm'); arrow(bx, by, r.B.vx, r.B.vy, '#a16207', 'B 秒速' + fm(r.B.v) + 'm'); }
    c.font = '800 12px ' + FONT; c.fillStyle = '#334155'; c.textAlign = 'left'; c.fillText(after ? 'ぶつかった後' : 'ぶつかる前', 10, 18);
    hit.tc = tc;
  }
  function hitGo() { hit.t = 0; hit.run = true; }
  $('hV').addEventListener('input', e => { hit.v = +e.target.value; hit.t = -1; hit.run = false; hitLabels(); hitDraw(); });
  $('hB').addEventListener('input', e => { hit.b = +e.target.value; hit.t = -1; hit.run = false; hitLabels(); hitDraw(); });
  $('hGo').addEventListener('click', hitGo);

  // ---------- シェア ----------
  function shareText() {
    if (st.final && st.mode === 'match' && st.phase === 'over') { const f = st.final; return '🥌 カーリングゲームでCPU（' + ['やさしい', 'ふつう', 'つよい'][st.level] + '）と対戦 → ' + f.a + '対' + f.b + 'で' + (f.win === 0 ? '勝ち！' : f.win === 1 ? '負け…' : '引き分け。') + ' 投げて、こすって、ハウスの真ん中をねらおう。'; }
    const r = st.result;
    if (r && r.team === 0 && r.on) return '🥌 秒速' + fm(r.v0) + 'mで投げたストーンが' + fm(r.path, 1) + 'mすべって、ハウスの中心から' + fm(r.d) + 'mに止まった（' + r.where + '）。スイープでのばせるカーリングゲーム。';
    return '🥌 投げて、こすって、ぶつけて。ストーンをハウスの真ん中に近づけるカーリングゲーム。摩擦と衝突の実験もできる。';
  }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- はじめる ----------
  let lastT = 0;
  function loop(ts) {
    const dt = Math.min(0.05, lastT ? (ts - lastT) / 1000 : 0); lastT = ts;
    tick(dt); draw();
    if (lab.run) { lab.t += dt * 4; if (lab.t >= Math.max(lT(lab.A), lT(lab.B))) { lab.run = false; lab.t = -1; } labDraw(); }
    if (hit.run) { hit.t += dt * (RM ? 1 : 0.4); if (hit.t >= (hit.tc || 1) + 0.55) hit.run = false; hitDraw(); }
    requestAnimationFrame(loop);
  }
  ui(); labLabels(); hitLabels(); draw(); labDraw(); hitDraw();
  window.addEventListener('resize', () => { labDraw(); hitDraw(); });
  requestAnimationFrame(loop);
  const r3 = v => Math.round(v * 1000) / 1000;
  const pub = s => ({ team: s.team, x: r3(s.x), y: r3(s.y), on: s.on, out: s.out, distToTee: r3(distTee(s)), moving: s.mv });
  window.__t = {
    K,
    // その場で計算して返す（画面は変えない）。o: {v, aim, spin, sweep, stones:[{team,x,y}]}（stones がなければ、氷の上に何もない状態）
    throw(o) {
      o = o || {}; const base = (o.stones || []).map(q => mkStone(q.team || 0, q.x, q.y));
      const r = simulate(base, o.team || 0, { v: o.v == null ? K.VDEF : +o.v, aim: +o.aim || 0, spin: o.spin == null ? 1 : +o.spin, sweep: !!o.sweep }), s = r.shooter;
      return { x: r3(s.x), y: r3(s.y), distToTee: r3(distTee(s)), stopped: !s.mv, inPlay: s.on, out: s.out, path: s.path, time: s.T, swept: s.swept, hit: s.hit, firstHitVn: r.firstHit ? r.firstHit.vn : null, stones: r.stones.map(pub), score: (q => ({ team: q.team, pts: q.pts }))(scoreOf(r.stones)) };
    },
    stopDist(v, mu) { return stopDist(v, mu); },
    collide(v, b) { return collide(v, b || 0); },
    // 得点。stones:[{team,x,y}] をわたすと、そのならびで計算（y はハウスの中心を 0 とした前後、x は左右）
    score(list) { const q = scoreOf(list ? list.map(o => mkStone(o.team, o.x, TEE + (o.y || 0))) : st.stones); return { team: q.team, pts: q.pts, inHouse: q.all.length, nearest: q.all.length ? r3(q.all[0].d) : null }; },
    solveStop(x, y, spin) { return solveStop(x, y == null ? TEE : y, spin == null ? 1 : spin); },
    set(o) { o = o || {}; if (o.v != null) st.P.v = +o.v; if (o.aim != null) st.P.aim = +o.aim; if (o.spin != null) st.P.spin = +o.spin; if (o.ts != null) st.ts = +o.ts; if (o.wobble != null) { st.wobble = !!o.wobble; $('oWob').checked = st.wobble; } if (o.guide != null) { st.guide = !!o.guide; $('oGuide').checked = st.guide; } if (o.level != null) st.level = +o.level; if (o.ends != null) st.ends = +o.ends; if (o.per != null) st.per = +o.per; ui(); },
    shoot(o) { if (o) this.set(o); return playerThrow(true); },
    sweep(on) { st.keySw = !!on; },
    practice() { startPractice(); }, match(o) { startMatch(o); }, nextEnd() { nextEnd(); }, demo(k) { return demo(k); },
    place(list) { st.stones = (list || []).map(o => mkStone(o.team, o.x, TEE + (o.y || 0))); ui(); },
    step(sec) { const n = Math.max(1, Math.round(sec * 60)); for (let i = 0; i < n; i++) tick(sec / n); draw(); },
    // 今の動きが終わるまで進める（自分の番・得点・試合終了で止まる）
    finish() { let i = 0; while ((st.phase === 'run' || st.phase === 'settle' || st.phase === 'think') && i++ < 60000) tick(1 / 60); ui(); draw(); return st.phase; },
    lab(a, b) { if (a) Object.assign(lab.A, a); if (b) Object.assign(lab.B, b); labLabels(); labDraw(); return { A: { d: lD(lab.A), T: lT(lab.A) }, B: { d: lD(lab.B), T: lT(lab.B) } }; },
    get s() { return { mode: st.mode, phase: st.phase, P: Object.assign({}, st.P), turn: st.turn, endNo: st.endNo, ends: st.mE, per: st.mP, first: st.first, thrown: st.thrown.slice(), scores: [st.scores[0].slice(), st.scores[1].slice()], total: [total(0), total(1)], level: st.level, ts: st.ts, sweeping: st.sweeping, wobble: st.wobble, guide: st.guide, snd: st.snd, stones: st.stones.map(pub), result: st.result ? Object.assign({}, st.result) : null, final: st.final || null, banner: st.banner ? st.banner.text : null, cam: r3(st.cam), fx: FX.length, confetti: CONF.length, trail: st.trail.length, reducedMotion: RM, share: shareText(), hud: $('cgHud').textContent, stat: $('cgStat').textContent }; },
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
    body = BODY.replace('value="2.36"', f'value="{V_DEF}"').replace('id="cAim" min="-2" max="2" step="0.01" value="0"', f'id="cAim" min="-2" max="2" step="0.01" value="{AIM_DEF}"')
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
    <p class="cg-note" style="font-weight:400">{esc(NOTE)}</p>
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
    print(f"  ストーン半径 {R * 100:.2f}cm  中心まで {TEE:.3f}m  バックライン {K['BACK']:.3f}m  摩擦力 {F_FRIC:.2f}N")
    print(f"  中心で止まる速さ {V_TEE:.4f}m/s（{T_TEE:.1f}秒）  ホッグをこえる {V_HOG:.3f}  バックをこえる {V_BACK:.3f}")
    print(f"  秒速{V_DEF}・中心線ねらい・時計回り: x {F_DRAW['x']:+.3f}  y {F_DRAW['y']:.3f}  道のり {F_DRAW['path']:.3f}（式 {stop_dist(V_DEF):.3f}）  {F_DRAW['T']:.1f}秒")
    print(f"  同じ・ねらい{AIM_DEF}: x {F_DEF['x']:+.3f}  y {F_DEF['y']:.3f}  中心から {math.hypot(F_DEF['x'], F_DEF['y'] - TEE):.3f}m")
    print(f"  同じ・ずっとスイープ: x {F_SW['x']:+.3f}  y {F_SW['y']:.3f}  道のり {F_SW['path']:.3f}（＋{SW_GAIN:.3f}m）")
