# -*- coding: utf-8 -*-
"""レーシングカー ドリフト シミュレーター（2026-12-17・リクエスト「レーシングカーうまくドリフトしようシミュレーション」）
   sims/drift-racing/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_drift_racing.py
   上から見たオリジナルのサーキットでレーシングカーを走らせ、コーナーでうしろのタイヤをすべらせてドリフトする。
   車の動きは「自転車モデル」（前のタイヤ1つ・うしろのタイヤ1つにまとめた形）で、横すべり角 → タイヤの横の力 → まさつ円でしぼる、の順に計算する。
   実験モードは、遠心力 mv²/r と まさつの限界 μmg のつり合い（v=√(μgr)）を図で確かめる。
   数字はこのファイルの定数 K（出どころは REFS）から計算して、本文と JS の両方に入れる。"""
import html as H, io, json, math, os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "drift-racing"
NAME = "レーシングカー ドリフト シミュレーター"
CAT = "クルマ・乗り物"
REQ = "レーシングカーうまくドリフトしようシミュレーション"
TITLE = "レーシングカー ドリフト シミュレーター｜うしろのタイヤをすべらせて曲がる。まさつ円と遠心力でたしかめる｜シミュラボ"
DESC = ("上から見たサーキットでレーシングカーを走らせ、コーナーでうしろのタイヤをすべらせてドリフトする無料シミュレーター。"
        "ドリフトの角度・長さ・ラインで採点。タイヤのけむりとタイヤあとも出ます。"
        "実験モードでは、カーブの半径と路面（かわいた路面・ぬれた路面・雪）をかえて、すべらずに曲がれる速さ（v=√(μgr)）を図で確かめられます。")
OG_T = "レーシングカー\nドリフト シミュレーター"
OG_D = "うしろのタイヤをすべらせて、コーナーをぬけよう。角度・長さ・ラインで採点。路面をかえて「曲がれる速さの限界」もたしかめられます。"
H1 = "レーシングカー<br>ドリフト シミュレーター"
LEAD = ("上から見たサーキットで、レーシングカーを走らせます。コーナーでアクセルをふむと、うしろのタイヤがすべりだして、車がななめを向いたまま曲がる「ドリフト」になります。"
        "ドリフトの角度・長さ・ラインで点数がつきます。下の実験モードでは、「この半径のカーブは時速何kmまですべらずに曲がれるか」を、路面をかえて確かめられます。")
NOTE = (f"💌 このシミュレーターは、「{REQ}」というリクエストにこたえて作りました。"
        "路面ごとのまさつ係数は、大学の物理の教科書と、自動車の団体が行ったブレーキのテストの数字を使っています。"
        "車の重さ・エンジンの力・点数のつけ方・コースの形は、ゲーム用に決めた設定（めやす）です（くわしくは下の解説と参考資料）。")
SAFE = ("⚠️ ドリフトは、サーキットなど、しめきられた安全な場所で、練習をつんだ人がする走り方です。"
        "ふつうの道路（公道）では、ぜったいにまねをしないでください。人や物にぶつかる大きな事故になりますし、法律（道路交通法）にも違反します。"
        "ここは、すべる理由を画面の上で安全にたしかめるためのページです。")

# ---------- 定数（出どころは REFS。本文の数字と JS の数字は、ここから計算して入れる） ----------
G = 9.80665                      # 重力加速度 m/s²（標準の値）
JAF_V = 40.0                     # JAFユーザーテスト：時速40kmから急ブレーキ（圧雪路・ABSあり・3回の平均）
JAF_STUDLESS, JAF_NORMAL = 17.3, 29.9   # 止まるまでのきょり m（冬用タイヤ／ふつうのタイヤ）


def mu_from_brake(v_kmh, d): return (v_kmh / 3.6) ** 2 / (2 * G * d)


MU_SNOW = round(mu_from_brake(JAF_V, JAF_STUDLESS), 2)   # 冬用タイヤ・圧雪
MU_SNOW_LO = round(mu_from_brake(JAF_V, JAF_NORMAL), 2)  # ふつうのタイヤ・圧雪
SK = 0.7 / 1.0                    # すべっている間／すべり出す前 の比（かわいたコンクリートの 0.7÷1.0）。雪はこの比を使う＝設定

SURF = [
    dict(k="dry", name="かわいた路面", e="☀️", mut="1.0", mu=1.0, muk=0.7, lo=1.0, hi=1.0, col="#f97316"),      # OpenStax 表6.1：ゴムとかわいたコンクリート 静止1.0・動0.7
    dict(k="wet", name="ぬれた路面", e="🌧️", mut="0.6", mu=0.6, muk=0.4, lo=0.5, hi=0.7, col="#0ea5e9"),        # 同：ぬれたコンクリート 静止0.5〜0.7・動0.3〜0.5 → まん中
    dict(k="snow", name="雪（ふみかためた雪）", e="❄️", mut=f"{MU_SNOW}", mu=MU_SNOW, muk=round(MU_SNOW * SK, 2), lo=MU_SNOW_LO, hi=MU_SNOW, col="#6366f1"),  # JAFのテストから計算
]
K = dict(
    G=G,
    SURF=SURF,
    # ---- ここから下は、ゲーム用の設定（めやす）----
    M=1180.0,       # 車の重さ kg
    L=2.6,          # 前のタイヤとうしろのタイヤのあいだ（ホイールベース）m
    A=1.25,         # 重心 → 前のタイヤ m
    APK=8.0,        # タイヤの横の力がいちばん大きくなる横すべり角（度）
    DRV=0.75,       # アクセル全開の力＝うしろのタイヤの限界（かわいた路面）の DRV 倍
    FXCAP=0.92,     # 前後の力は、まさつの限界の FXCAP 倍まで（空回り・ロックのとき）
    BRKF=0.8,       # ブレーキの力＝タイヤの限界の BRKF 倍
    CRR=0.015,      # ころがる抵抗（車の重さに対する割合）
    CRRG=0.06,      # しばふ・すなの上のころがる抵抗
    GRASS=0.55,     # しばふ・すなの上では、まさつ係数が GRASS 倍
    CDA=0.9,        # 空気の抵抗（抵抗係数×正面の面積）m²
    RHO=1.2,        # 空気の密度 kg/m³
    DMAX=1.2,       # 前のタイヤを切れる角度の上限 rad（カウンターをふくむ）
    DMARG=0.12,     # ボタンで切れる角度＝その速さで限界のカーブを曲がる角度＋DMARG rad
    KA=1.0,         # カウンターおたすけ：車のすべり角の KA 倍だけ、前のタイヤを進む向きへもどす
    AS_S0=20.0, AS_SW=25.0,          # おたすけ：ドリフト角が AS_S0°をこえると、角度をふやす向きのハンドルを弱め、AS_S0+AS_SW°で0にする
    AS_T0=30.0, AS_TW=25.0, AS_TLO=0.15,   # おたすけ：ドリフト角が AS_T0°をこえると、アクセルを自動でゆるめる（AS_T0+AS_TW°で AS_TLO 倍）
    W=12.0,         # コースの幅 m
    VS=1.6,         # 車の絵は、見やすいように VS 倍に大きくかく
    # コース：S=直線（長さm）／A=コーナー（半径m・角度°・+1左 −1右）。オリジナルの形
    SEG=[["S", 60], ["A", 30, 90, 1], ["S", 123], ["A", 16, 180, 1], ["S", 40], ["A", 22, 90, -1],
         ["S", 77], ["A", 45, 90, 1], ["S", 20], ["A", 26, 90, 1], ["S", 60]],
    # 採点
    D_ON=12.0, D_OFF=8.0,   # ドリフトとみなす角度（始まり／終わり）度
    D_FULL=35.0,            # 角度の点が満点になる角度（度）
    D_OVER=65.0,            # これより大きいと点がへる
    D_SPIN=110.0,           # スピンとみなす角度
    D_VMIN=7.0,             # ドリフトとみなす最低の速さ m/s
    PTS=3.0,                # 満点の角度・まん中のラインで 1m 進むごとの点
    LINE=0.6,               # コースのはしでは、点が (1−LINE) 倍
    # お手本（自動運転）の設定：kg/kd＝コーナーに入る速さ（限界に対する割合）、bt＝ねらうドリフト角（度）、inn＝内がわへよせる m
    PILOT=dict(kg=0.88, kd=0.8, bt=24.0, kb=0.5, kt=4.0, t0=0.35, inn=4.0, lo=0.05, exit=8, vhi=1.3, vcut=1.1,
               ov=[dict(), dict(kd=0.75, t0=0.5, inn=2.0, vcut=0.95), dict(kd=0.65, kt=2.0, t0=0.5, inn=2.0, vcut=0.95)]),   # ov＝路面ごとの上書き（ぬれた路面・雪）
)
K["B"] = K["L"] - K["A"]
K["IZ"] = round(K["M"] * K["A"] * K["B"], 1)                 # 回りにくさ（慣性モーメント）kg·m² ＝ m×a×b（設定）
K["FZR"] = K["M"] * G * K["A"] / K["L"]                      # うしろのタイヤにかかる重さ N
K["FZF"] = K["M"] * G * K["B"] / K["L"]
K["FMAX"] = round(K["DRV"] * SURF[0]["mu"] * K["FZR"], 1)   # アクセル全開の力 N
M = K["M"]


def vmax(mu, r): return math.sqrt(mu * G * r)
def kmh(v): return v * 3.6


def track():
    """コースをたどって、閉じているかを確かめる。返り値：長さ m, 終わりの点と向きのずれ, コーナーの一覧"""
    x = y = h = 0.0; s = 0.0; cs = []
    for sg in K["SEG"]:
        if sg[0] == "S":
            x += math.cos(h) * sg[1]; y += math.sin(h) * sg[1]; s += sg[1]
        else:
            r, ang, d = sg[1], math.radians(sg[2]), sg[3]
            cx, cy = x - d * r * math.sin(h), y + d * r * math.cos(h)
            h2 = h + d * ang
            x, y = cx + d * r * math.sin(h2), cy - d * r * math.cos(h2); h = h2; s += r * ang
            cs.append(dict(no=len(cs) + 1, r=r, deg=sg[2], dir=d))
    return s, math.hypot(x, y), abs(h - 2 * math.pi), cs


T_LEN, T_ERR, T_HERR, CORNERS = track()
assert T_ERR < 1e-6 and T_HERR < 1e-9, ("コースが閉じていません", T_ERR, T_HERR)
K["LEN"] = round(T_LEN, 1)

DRY, WET, SNOW = SURF


def f1(v): return f"{v:.1f}"
def n0(v): return f"{v:,.0f}"


def vmax_table():
    rows = []
    for r in (16, 22, 26, 30, 45, 60, 100):
        tds = "".join(f"<td>時速{kmh(vmax(s['mu'], r)):.0f}km</td>" for s in SURF)
        rows.append(f"<tr><td>{r}m</td>{tds}</tr>")
    ths = "".join(f"<th>{s['e']} {s['name']}（μ＝{s['mu']}）</th>" for s in SURF)
    return ('<div class="tbl-scroll"><table><thead><tr><th>カーブの半径</th>' + ths + '</tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>')


def corner_table():
    rows = []
    for c in CORNERS:
        kind = "左" if c["dir"] > 0 else "右"
        tds = "".join(f"<td>時速{kmh(vmax(s['mu'], c['r'])):.0f}km</td>" for s in SURF)
        rows.append(f"<tr><td>{c['no']}コーナー</td><td>{kind}・{c['deg']}°</td><td>{c['r']}m</td>{tds}</tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>場所</th><th>向き・角度</th><th>半径（まん中の線）</th><th>☀️ かわいた路面</th><th>🌧️ ぬれた路面</th><th>❄️ 雪</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>')


def const_table():
    rows = [
        ("重力加速度 g", f"{G} m/s²", "標準の値"),
        ("かわいた路面のまさつ係数 μ", f"すべり出す前 {DRY['mu']}／すべっている間 {DRY['muk']}", "OpenStax『University Physics Volume 1』表6.1（ゴムとかわいたコンクリート）"),
        ("ぬれた路面のまさつ係数 μ", f"すべり出す前 {WET['mu']}／すべっている間 {WET['muk']}", f"同じ表（ゴムとぬれたコンクリート：{WET['lo']}〜{WET['hi']}／0.3〜0.5）のまん中の値"),
        ("雪のまさつ係数 μ", f"すべり出す前 {SNOW['mu']}（ふつうのタイヤなら {SNOW['lo']}）", f"JAFのテスト（時速{JAF_V:.0f}kmから止まるまで：冬用タイヤ{JAF_STUDLESS}m・ふつうのタイヤ{JAF_NORMAL}m）から、μ＝v²÷(2gd) で計算"),
        ("雪：すべっている間のμ", f"{SNOW['muk']}", "設定（めやす）。かわいた路面と同じ比（0.7倍）にした"),
        ("車の重さ", f"{M:.0f}kg", "設定（めやす）"),
        ("前後のタイヤのあいだ／重心から前のタイヤ", f"{K['L']}m／{K['A']}m", "設定（めやす）"),
        ("回りにくさ（慣性モーメント）", f"{K['IZ']:.0f} kg·m²", "設定（めやす）"),
        ("横の力が最大になる横すべり角", f"{K['APK']:.0f}°", "設定（めやす）"),
        ("アクセル全開の力", f"{K['FMAX']:.0f}N（うしろのタイヤの限界の{K['DRV']}倍）", "設定（めやす）"),
        ("ブレーキの力", f"タイヤの限界の{K['BRKF']}倍", "設定（めやす）"),
        ("しばふ・すなの上", f"まさつ係数が{K['GRASS']}倍、ころがる抵抗{K['CRRG']}", "設定（めやす）"),
        ("コース", f"1周 {T_LEN:.1f}m・幅{K['W']:.0f}m・コーナー{len(CORNERS)}つ", "設定（オリジナルの形）"),
    ]
    return ('<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>このシミュレーターの数字</th><th>出どころ</th></tr></thead><tbody>'
            + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows) + "</tbody></table></div>")


def circle_svg():
    return ('<svg viewBox="0 0 560 250" role="img" aria-label="まさつ円の図。円の中なら、タイヤはすべらない。前後の力を大きくすると、横に使える力がへる" style="width:100%;height:auto;max-width:560px;display:block;margin:6px auto">'
            '<rect width="560" height="250" rx="12" fill="#fff7ed"/>'
            '<g font-family="sans-serif" font-size="13" fill="#0f172a">'
            # 左：曲がるだけ
            '<circle cx="140" cy="128" r="84" fill="#fff" stroke="#ea580c" stroke-width="3"/>'
            '<line x1="40" y1="128" x2="240" y2="128" stroke="#cbd5e1"/><line x1="140" y1="28" x2="140" y2="228" stroke="#cbd5e1"/>'
            '<line x1="140" y1="128" x2="216" y2="128" stroke="#16a34a" stroke-width="5"/><circle cx="216" cy="128" r="7" fill="#16a34a"/>'
            '<text x="140" y="20" text-anchor="middle" font-weight="700">① 曲がるだけ</text>'
            '<text x="182" y="120" text-anchor="middle" fill="#166534" font-weight="700">横の力</text>'
            '<text x="140" y="244" text-anchor="middle" fill="#9a3412">円のふち＝まさつの限界（μ×重さ）</text>'
            # 右：アクセル＋曲がる
            '<circle cx="420" cy="128" r="84" fill="#fff" stroke="#ea580c" stroke-width="3"/>'
            '<line x1="320" y1="128" x2="520" y2="128" stroke="#cbd5e1"/><line x1="420" y1="28" x2="420" y2="228" stroke="#cbd5e1"/>'
            '<line x1="420" y1="128" x2="420" y2="65" stroke="#2563eb" stroke-width="5"/>'
            '<line x1="420" y1="65" x2="475.6" y2="65" stroke="#16a34a" stroke-width="5"/>'
            '<line x1="420" y1="128" x2="475.6" y2="65" stroke="#dc2626" stroke-width="3" stroke-dasharray="6 4"/><circle cx="475.6" cy="65" r="7" fill="#dc2626"/>'
            '<text x="420" y="20" text-anchor="middle" font-weight="700">② アクセルをふみながら曲がる</text>'
            '<text x="412" y="100" text-anchor="end" fill="#1d4ed8" font-weight="700">前へ進む力</text>'
            '<text x="448" y="58" text-anchor="middle" fill="#166534" font-weight="700">横の力</text>'
            '<text x="420" y="244" text-anchor="middle" fill="#991b1b">合わせた力が円のふちに来た → すべり出す</text>'
            '</g></svg>')


V30 = [kmh(vmax(s["mu"], 30)) for s in SURF]
F_LIM = DRY["mu"] * M * G
V16 = kmh(vmax(DRY["mu"], 16))
LAT_FULL = math.sqrt(1 - K["DRV"] ** 2)

FAQ = [
    ("ドリフトとは、何ですか？",
     "うしろのタイヤを横にすべらせて、車がななめを向いたままコーナーを曲がる走り方です。車の向きと、じっさいに進んでいる向きがずれます。"
     "このずれの角度を、このページでは「ドリフト角」とよんでいます。サーキットなどの安全な場所で、練習をつんだ人がする走り方です。"),
    ("公道（ふつうの道路）でドリフトをしてもいいですか？",
     "ぜったいにしてはいけません。タイヤがすべっている車は、ねらった所に止まれず、歩いている人やほかの車にぶつかる大きな事故になります。"
     "道路交通法 第70条は、ハンドルやブレーキを確実にあつかい、ほかの人に危害をおよぼさない速さと方法で運転しなければならない、と決めています。"
     "ドリフトは、しめきられたサーキットの中の話です。"),
    ("カーブを、すべらずに曲がれる速さは、どうやって決まりますか？",
     "曲がるためには、カーブの内がわへ車を引っぱる力（mv²÷r）がいります。この力を出しているのは、タイヤと路面のまさつで、その限界は μmg です。"
     "2つをつり合わせると、v＝√(μgr)。速さの限界は、まさつ係数μとカーブの半径rだけで決まり、車の重さmは式から消えます。"
     f"半径30mのカーブなら、かわいた路面で時速約{V30[0]:.0f}km、ぬれた路面で時速約{V30[1]:.0f}km、雪で時速約{V30[2]:.0f}kmです。"),
    ("まさつ円とは、何ですか？",
     "タイヤが路面から受けとれる力には上限があります。前へ進む力（アクセル）・止まる力（ブレーキ）・曲がる力（横の力）は、"
     "ぜんぶ合わせて、この上限の中でしか使えません。この上限を円でかいたものが「まさつ円」です。"
     f"アクセルを大きくふむと、横に使える分がへります。このシミュレーターでは、アクセル全開のとき、うしろのタイヤが横に使える力は限界の約{LAT_FULL * 100:.0f}%になります（設定）。"),
    ("なぜ、アクセルをふむと、うしろがすべるのですか？",
     "このシミュレーターの車は、うしろのタイヤで地面をけって進みます（後輪駆動）。アクセルをふむと、うしろのタイヤはまさつの多くを「前へ進む力」に使うので、"
     "「横にふんばる力」が足りなくなります。コーナーの中で足りなくなると、うしろが外へすべり出します。アクセルをゆるめると、横にふんばる力がもどります。"),
    ("ぬれた路面や雪では、どのくらい変わりますか？",
     f"まさつ係数が小さくなるので、曲がれる速さの限界が下がります。限界の速さは √μ に比例します。"
     f"かわいた路面（μ＝{DRY['mu']}）にくらべて、ぬれた路面（μ＝{WET['mu']}）は約{math.sqrt(WET['mu'] / DRY['mu']) * 100:.0f}%、雪（μ＝{SNOW['mu']}）は約{math.sqrt(SNOW['mu'] / DRY['mu']) * 100:.0f}%の速さまでしか出せません。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "「曲がれる速さの限界」は、式（v＝√(μgr)）のとおりに計算しています。ゲームの車は、前後のタイヤの横すべり角と、まさつ円を使った、かんたんなモデルで動かしています。"
     "ただし、車の重さやエンジンの力は設定です。ブレーキやアクセルで前後のタイヤにかかる重さが変わること、車体で地面におしつける力（ダウンフォース）、"
     "タイヤの温度やへり方は入れていません。本物のレーシングカーの動きとはちがいます。めやすとして楽しんでください。"),
]
REL = [("kuruma-tomarenai", "🚗", "「車は急に止まれない」停止距離シミュレーター"), ("masatsu-zero", "🧊", "もしも摩擦がなかったら？シミュレーター"),
       ("curling-game", "🥌", "カーリングゲーム シミュレーター"), ("coaster-energy", "🎢", "ジェットコースターで学ぶエネルギー"),
       ("engine-4stroke", "⚙️", "4ストロークエンジンのしくみ"), ("soccer-dribble", "⚽", "サッカー ドリブルゲーム")]

QUIZ = [
    ("問1　同じカーブを、2倍の速さで曲がるには、内がわへ引っぱる力は何倍いる？",
     "<b>4倍</b>。曲がるのにいる力は mv²÷r で、「速さ×速さ」に比例します。速さを少し上げただけで、いる力は大きくふえます。"),
    ("問2　カーブの半径が4倍になると、すべらずに曲がれる速さの限界は何倍になる？",
     f"<b>2倍</b>。v＝√(μgr) なので、限界の速さは √r に比例します。かわいた路面で、半径25mなら時速約{kmh(vmax(1.0, 25)):.0f}km、半径100mなら時速約{kmh(vmax(1.0, 100)):.0f}kmです。"),
    ("問3　車を重くすると、すべらずに曲がれる速さの限界は変わる？（まさつ係数は同じ）",
     "<b>変わらない</b>。重くなると、曲がるのにいる力（mv²÷r）もふえますが、まさつの限界（μmg）も同じ割合でふえます。式から m が消えるので、限界の速さは同じです。実験モードの「車の重さ」で確かめられます。"),
    ("問4　コーナーのとちゅうでアクセルを全開にしたら、うしろがすべった。なぜ？",
     "うしろのタイヤが、まさつを「前へ進む力」に多く使ったので、「横にふんばる力」が足りなくなったからです（まさつ円）。アクセルをゆるめると、横の力がもどります。"),
    ("問5　ぬれた路面で、かわいた路面と同じ速さでコーナーに入ると、どうなる？",
     f"まさつの限界が小さいので、曲がるのにいる力が足りず、外へふくらみます。半径30mなら、限界は時速約{V30[0]:.0f}kmから時速約{V30[1]:.0f}kmに下がります。雨の日は、手前で速さを落とすことが大切です。"),
]

ARTICLE = f"""
<h2>このシミュレーターのしくみ・あそび方</h2>
<ol>
<li>「▶ スタート」をおします。<b>アクセル</b>で進み、<b>◀ ▶</b> で曲がります（画面の左半分・右半分をおしても曲がれます。キーボードは矢印キー、スペースキーがブレーキ）。</li>
<li>コーナーに入ったら、ハンドルを切ったまま<b>アクセルをふむ</b>と、うしろのタイヤがすべりだします。車がななめを向いたら、ハンドルをもどしたり、アクセルをゆるめたりして、向きをたもちます。</li>
<li>ドリフト角が{K['D_ON']:.0f}°以上になると採点が始まります。<b>角度</b>（{K['D_FULL']:.0f}°〜{K['D_OVER']:.0f}°で満点）・<b>長さ</b>（すべらせたまま進んだ道のり）・<b>ライン</b>（コースのまん中の点線に近いほど高い）のかけ算で点がふえます。</li>
<li>スピンしたり、コースから出たりすると、そのドリフトの点は0点になります。まっすぐにもどすと、点が入ります。</li>
<li>画面の左下の2つの円は「まさつ円」です。点が円のふちに来ると、そのタイヤは限界で、すべり始めます。</li>
<li>はじめは「カウンターおたすけ」が入っています。すべった向きへ前のタイヤを自動でもどし（カウンターステア）、すべりすぎるとアクセルも自動でゆるめてくれます。なれたら外してみましょう（とてもむずかしくなります）。</li>
<li>速すぎると、外へふくらんでコースから出ます。コーナーの手前でブレーキ。コーナーの中では、アクセルをふんだり、はなしたりして、速さと角度を合わせます。ぬれた路面・雪では、アクセルを小きざみにふむのがコツです。</li>
</ol>
<p class="dr-safe">{SAFE}</p>

<h2>ドリフトって、何が起きている？</h2>
<p>ふつうに曲がるとき、タイヤは路面をしっかりつかんでいて、車は向いている方へ進みます。ドリフトは、<b>うしろのタイヤだけが横にすべっている</b>状態です。車の鼻先はコーナーの内がわを向いているのに、車ぜんたいは、ななめ外へ進んでいます。この「車の向き」と「進む向き」のずれが、ドリフト角です。</p>
<p>すべっているうしろのタイヤからは白いけむりが出て、路面には黒いタイヤあとが残ります。すべっているタイヤは、まさつ係数が小さくなります（かわいた路面で、すべり出す前 {DRY['mu']} → すべっている間 {DRY['muk']}）。だから、いちどすべり出すと、もとにもどすには、アクセルをゆるめる・ハンドルを反対へ切る（カウンターステア）、といった操作がいります。</p>

<h2>すべらずに曲がれる速さには、限界がある（遠心力とまさつ）</h2>
<p>車がカーブを曲がるには、カーブの中心へ向かって車を引っぱる力がいります。重さ m の車が、速さ v で、半径 r のカーブを曲がるとき、その大きさは <b>mv²÷r</b> です（車に乗っている人は、同じ大きさで外へおされるように感じます。これが遠心力です）。</p>
<p>この力を出しているのは、タイヤと路面のまさつ（摩擦）です。まさつの力の限界は <b>μmg</b>（μ：まさつ係数、g：重力加速度）。いる力が限界をこえると、タイヤはすべります。ちょうど限界のとき、</p>
<p style="text-align:center;font-weight:800">mv²÷r ＝ μmg　→　v ＝ √(μ × g × r)</p>
<p>両がわの m が消えるので、<b>限界の速さは、車の重さに関係しません</b>。決めるのは、まさつ係数μと半径rだけです。たとえば半径30mのカーブ・かわいた路面（μ＝{DRY['mu']}）なら、√({DRY['mu']}×{G}×30)＝秒速{vmax(DRY['mu'], 30):.2f}m＝時速{V30[0]:.1f}km です。</p>
{vmax_table()}
<p>道路をつくるときにも、同じ考え方が使われています。日本の道路の決まり（道路構造令）の解説では、カーブの半径 R を、速さ V（時速km）・横すべりのまさつ係数 f・道のかたむき i から R≧V²÷(127×(i＋f)) で決めています。かたむき i を0にして、時速を秒速に直すと、上の式と同じ形になります（127 は 3.6×3.6×9.81 です）。ただし、ふつうの道路では、乗っている人が気持ちよく安全に曲がれるように、f は限界よりずっと小さい数字を使います。</p>

<h2>まさつ円：進む力と曲がる力は、分け合っている</h2>
{circle_svg()}
<p>タイヤが路面から受けとれる力の上限は、どの向きにも同じ（μ×タイヤにかかる重さ）と考えます。上から見ると、上限は円になります。これが<b>まさつ円</b>です。</p>
<p>曲がるだけなら、円をぜんぶ「横の力」に使えます（図の①）。アクセルをふむと、うしろのタイヤは円の一部を「前へ進む力」に使うので、横に使える分がへります（図の②）。このシミュレーターでは、アクセル全開の力を、うしろのタイヤの限界の{K['DRV']}倍に決めています（設定）。このとき横に使える力は √(1−{K['DRV']}²)＝約{LAT_FULL * 100:.0f}% です。コーナーの限界に近い速さでアクセルをふむと、うしろだけ先に限界をこえて、すべり出します。</p>

<h2>横すべり角：タイヤは、少しななめを向いて力を出す</h2>
<p>タイヤが向いている向きと、タイヤがじっさいに進む向きの間の角度を<b>横すべり角</b>といいます。横すべり角が0なら、横の力は出ません。角度が大きくなるほど横の力は大きくなり、ある角度（このシミュレーターでは{K['APK']:.0f}°に設定）でいちばん大きくなります。それより大きいと、タイヤはすべっていて、力は少し小さくなります。</p>
<p>ハンドルを切ると、前のタイヤに横すべり角がつき、車の鼻先が内へ入ります。すると、うしろのタイヤにも横すべり角がつき、前後の横の力で車が曲がっていきます。うしろのタイヤの横すべり角が{K['APK']:.0f}°をこえて大きくなった状態が、ドリフトです。</p>

<h2>このコースの5つのコーナーと、限界の速さ</h2>
<p>コースは、このページのために作ったオリジナルの形です（1周 {T_LEN:.1f}m・幅{K['W']:.0f}m）。走っているとき、画面の左上に「次のコーナーの半径と、すべらない限界の速さ」が出ます。</p>
{corner_table()}
<p>いちばんきついのは2コーナーのヘアピン（半径16m）で、かわいた路面でも時速約{V16:.0f}kmが限界です。限界は、コースのまん中の線を走ったときの数字です。外から入って内をかすめるように走ると、走る線の半径が大きくなるので、もう少し速く曲がれます。</p>

<h2>中学・高校の理科とのつながり</h2>
<ul>
<li><b>まさつ力</b>（中学3年・高校物理基礎）：まさつ力の限界は「まさつ係数 × おしつける力」。すべり出す前（静止まさつ）のほうが、すべっている間（動まさつ）より大きい。</li>
<li><b>等速円運動</b>（高校物理）：円をえがいて動くものには、中心へ向かう力（向心力）mv²÷r がはたらいている。</li>
<li><b>力のつり合い・合成</b>：前後の力と横の力を合わせた力（矢印の合成）が、まさつ円の中におさまるかどうかで、すべるかどうかが決まる。</li>
</ul>

<h2>使った数字</h2>
{const_table()}

<h2>たしかめクイズ</h2>
<div class="dr-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること（めやす）</h2>
<ul>
<li>車は、前のタイヤ2本を1本、うしろのタイヤ2本を1本にまとめた「自転車モデル」で計算しています。左右のタイヤのちがい、車体のかたむきは入れていません。</li>
<li>前後のタイヤにかかる重さは、いつも同じとしています。本物の車は、ブレーキで前へ、アクセルでうしろへ重さがうつります。</li>
<li>まさつ係数は、教科書にある「ゴムとコンクリート」の数字です。本物のレース用のタイヤや路面の数字ではありません。雪の数字は、ブレーキのテストの止まるきょりから計算しためやすです。</li>
<li>タイヤの横の力は、横すべり角{K['APK']:.0f}°でいちばん大きくなり、大きくすべると「すべっている間のまさつ係数」に近づいていく、なめらかな曲線にしています（設定）。</li>
<li>車体で地面におしつける力（ダウンフォース）、タイヤの温度・へり方、ギア、エンジンの回転数は入れていません。アクセル全開の力は、速さに関係なく{K['FMAX']:.0f}Nで一定です（設定）。</li>
<li>ブレーキは、タイヤの限界の{K['BRKF']}倍の力でかかります（設定）。バックはできません。</li>
<li>「カウンターおたすけ」は、①前のタイヤを、車のすべり角の{K['KA']:.0f}倍だけ進む向きへもどす、②ドリフト角が{K['AS_S0']:.0f}°をこえると、角度をふやす向きのハンドルを弱める、③{K['AS_T0']:.0f}°をこえると、アクセルを自動でゆるめる、という設定です。本物の車の安全そうちとはちがいます。</li>
<li>車の絵は、見やすいように{K['VS']}倍に大きくかいています。当たりはんていは、車のまん中の点で見ています。</li>
<li>点数のつけ方（角度・長さ・ライン）は、このページのゲーム用の設定です。本物の競技の採点とはちがいます。</li>
</ul>

<h2>まとめ：タイヤの「限界」を知ると、すべる理由が分かる</h2>
<p>タイヤが出せる力には、まさつで決まる限界があります。速すぎると、曲がるのにいる力（mv²÷r）が限界（μmg）をこえて、外へすべります。アクセルをふみすぎると、うしろのタイヤの横の力が足りなくなって、うしろがすべります。ドリフトは、この限界の上で車をあやつる、むずかしい技です。そして、ぬれた路面や雪では、限界はぐっと下がります。本物の車に乗るときは、限界に近づかないこと。カーブの手前で速さを落とすことが、いちばん大切です。</p>
<p class="dr-safe">{SAFE}</p>
"""

REFS = [
    "OpenStax “University Physics Volume 1” 6.2 Friction（表6.1 まさつ係数のめやす） https://openstax.org/books/university-physics-volume-1/pages/6-2-friction "
    "（ゴムとかわいたコンクリート：静止まさつ係数1.0・動まさつ係数0.7。ゴムとぬれたコンクリート：静止0.5〜0.7・動0.3〜0.5。数字は1〜2けたのめやす、と書かれている）",
    "OpenStax “University Physics Volume 1” 6.3 Centripetal Force（例題6.15：平らなカーブを曲がる車） https://openstax.org/books/university-physics-volume-1/pages/6-3-centripetal-force "
    "（まさつだけで曲がるとき μmg＝mv²÷r。質量は式から消える）",
    "国土交通省「道路構造令の各規定の解説 4 線形」 https://www.mlit.go.jp/road/sign/pdf/kouzourei_3-4.pdf "
    "（曲線部を走る車の遠心力 Z＝(G÷g)×(v²÷R)、横すべりを生じさせない条件から R≧V²÷(127(i＋f))。f：横すべりに対する路面とタイヤのまさつ係数、i：片勾配。出典：道路構造令の解説と運用（令和3年3月・日本道路協会））",
    f"JAF ニュースリリース（2024年12月23日） https://jaf.or.jp/common/news/2024/20241223-001 （雪道の制動距離：ノーマルタイヤ{JAF_NORMAL}m・スタッドレスタイヤ{JAF_STUDLESS}m）／"
    "JAFユーザーテスト「雪道でのノーマルタイヤ」 https://jaf.or.jp/common/safety-drive/car-learning/user-test/snow/normal （2017年2月13日・圧雪路と氷盤路・時速40kmから急ブレーキ・ABS作動・3回の平均）"
    f" ※雪のまさつ係数（{SNOW['mu']}／{SNOW['lo']}）は、このきょりから μ＝v²÷(2gd) でこのページが計算した、めやすの値です。",
    "道路交通法（昭和35年法律第105号）第70条（安全運転の義務） https://laws.e-gov.go.jp/law/335AC0000000105",
    "車の重さ・大きさ・慣性モーメント、横すべり角と横の力の曲線の形、アクセル・ブレーキの力、しばふの上のまさつ、カウンターおたすけ・お手本（自動運転）の動かし方、雪の「すべっている間」のまさつ係数、コースの形、点数のつけ方は、このページでゲーム用に決めた設定（めやす）です。",
]

STAGE = r"""
<style>
.panel h2.dr-h{margin:24px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.dr-h:first-child{margin-top:0}
#drWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #0f172a;background:#14532d}
#drMain{display:block;width:100%;aspect-ratio:4/3;touch-action:pan-y;cursor:pointer;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
#drMain.run{touch-action:none}
.dr-hud{position:absolute;left:8px;top:8px;font-size:12.5px;font-weight:800;color:#e2e8f0;background:rgba(15,23,42,.78);border-radius:10px;padding:6px 10px;line-height:1.55;pointer-events:none;box-shadow:0 0 0 1px rgba(148,163,184,.3) inset;overflow-wrap:anywhere;max-width:calc(100% - 132px);font-variant-numeric:tabular-nums}
.dr-hud b{color:#fde047}
.dr-ov{position:absolute;right:8px;top:8px;display:flex;flex-direction:column;gap:6px;align-items:flex-end}
.dr-ov button{border:0;border-radius:999px;background:rgba(15,23,42,.8);color:#fff;font:inherit;font-weight:800;font-size:12.5px;padding:8px 12px;cursor:pointer;min-height:38px;box-shadow:0 0 0 1px rgba(148,163,184,.35) inset}
.dr-start{position:absolute;left:50%;top:36%;transform:translate(-50%,-50%);border:0;border-radius:999px;background:#f97316;color:#fff;font:inherit;font-weight:900;font-size:18px;padding:16px 30px;cursor:pointer;box-shadow:0 6px 0 #9a3412,0 10px 24px rgba(0,0,0,.4);white-space:nowrap}
.dr-start[hidden]{display:none}
.dr-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.dr-stat{font-size:13.5px;font-weight:800;color:#7c2d12;background:#ffedd5;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.7;overflow-wrap:anywhere}
.dr-safe{font-size:13.5px;color:#7f1d1d;background:#fee2e2;border-radius:10px;padding:10px 12px;margin:10px 0;line-height:1.75;font-weight:700;overflow-wrap:anywhere}
.dr-note{font-size:13.5px;color:var(--ink);background:#ffedd5;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7;overflow-wrap:anywhere}
.dr-pad{display:grid;grid-template-columns:1fr 1fr 12px 1fr 1.25fr;gap:8px;margin:10px 0 4px}
.dr-pad button{border:2px solid #0f172a;border-radius:16px;background:#fff;color:#0f172a;font:inherit;font-weight:900;font-size:15px;min-height:68px;cursor:pointer;touch-action:none;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;padding:4px 2px;line-height:1.25;min-width:0}
.dr-pad button b{display:block;font-size:24px;line-height:1.1}
.dr-pad button.on{background:#0f172a;color:#fff}
#bA{background:#16a34a;border-color:#14532d;color:#fff}#bA.on{background:#14532d}
#bB{background:#dc2626;border-color:#7f1d1d;color:#fff}#bB.on{background:#7f1d1d}
.dr-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.dr-chips button,.dr-chips label{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px;display:inline-flex;align-items:center;gap:6px}
.dr-chips button.on{background:#ffedd5;border-color:#ea580c;color:#7c2d12}
.dr-chips label input{accent-color:#ea580c;width:16px;height:16px;margin:0}
.dr-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;align-self:center}
.dr-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:4px}
.dr-sum div{background:#ffedd5;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.dr-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.dr-sum b{display:block;font-size:19px;color:#7c2d12;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.dr-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
#drLab{display:block;width:100%;aspect-ratio:16/8;border-radius:14px;background:#f1f5f9;touch-action:pan-y}
.dr-sl{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px 18px;margin-top:10px}
.dr-sl div{min-width:0}
.dr-sl label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:13px}
.dr-sl label b{font-size:13.5px;color:#c2410c;font-variant-numeric:tabular-nums;text-align:right;overflow-wrap:anywhere}
.dr-sl input[type=range]{width:100%;height:32px;accent-color:#ea580c}
.dr-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.dr-ctrl .btn{width:auto;padding:11px 16px;min-height:46px}
.dr-tb{width:100%;min-width:430px;border-collapse:collapse;font-size:13px;margin-top:10px}
.dr-tb td,.dr-tb th{white-space:nowrap}
.dr-tb th,.dr-tb td{border:1px solid var(--line);padding:6px 6px;text-align:right;font-variant-numeric:tabular-nums}
.dr-tb th:first-child,.dr-tb td:first-child{text-align:left;font-weight:800}
.dr-tb thead th{background:#f8fafc;text-align:center}
.dr-tb tr.sel td{background:#ffedd5}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:560px}
.dr-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.dr-quiz summary{cursor:pointer;font-weight:700}
.dr-quiz p{margin:8px 0 2px}
@media (max-width:760px){.dr-sum{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#drWrap{margin:0 4px}#drMain{aspect-ratio:4/5}#drLab{aspect-ratio:3/4.4}.dr-sl{grid-template-columns:1fr}.dr-sum b{font-size:17px}.dr-hud{font-size:11.5px}.dr-pad{gap:6px;grid-template-columns:1fr 1fr 4px 1fr 1.2fr}.dr-pad button{font-size:13px;min-height:72px}.dr-start{font-size:16px;padding:14px 24px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="dr-h">① サーキットでドリフトする</h2>
    <p class="dr-safe" style="margin-top:0">__SAFE__</p>
    <div id="drWrap">
      <canvas id="drMain" aria-label="サーキットを上から見た絵。レーシングカー、タイヤのけむり、タイヤあと、コースのふち石が見えます"></canvas>
      <div class="dr-hud" id="drHud"></div>
      <div class="dr-ov"><button type="button" id="drSnd" aria-pressed="false">🔇 音：オフ</button><button type="button" id="drPause" hidden>⏸ 一時停止</button></div>
      <button type="button" class="dr-start" id="drStart">▶ スタート</button>
    </div>
    <div class="dr-pad" aria-label="車の操作ボタン">
      <button type="button" id="bL" aria-label="左に曲がる"><b>◀</b>左</button>
      <button type="button" id="bR" aria-label="右に曲がる"><b>▶</b>右</button>
      <span></span>
      <button type="button" id="bB" aria-label="ブレーキ"><b>■</b>ブレーキ</button>
      <button type="button" id="bA" aria-label="アクセル"><b>▲</b>アクセル</button>
    </div>
    <p class="dr-hint">👆 ボタンは、おしている間だけききます。走っている間は、絵の<b>左半分・右半分</b>をおしても曲がれます（その間、絵の上ではページは動きません）。⌨️ キーボード：矢印キー（↑アクセル・↓ブレーキ・←→ハンドル）、スペース＝ブレーキ。</p>
    <p class="dr-stat" id="drStat" aria-live="polite">「▶ スタート」をおして、アクセルで走り出しましょう。</p>
    <div class="dr-chips" id="drSurf"><span class="dr-lab">路面</span></div>
    <div class="dr-chips">
      <span class="dr-lab">おたすけ</span>
      <label><input type="checkbox" id="oAssist" checked>カウンターおたすけ（やさしい）</label>
      <label><input type="checkbox" id="oAuto">アクセルおまかせ</label>
    </div>
    <div class="dr-chips" id="drView"><span class="dr-lab">見え方</span><button type="button" data-v="1">進む向きが上</button><button type="button" data-v="0">地図を固定</button></div>
    <div class="dr-chips" id="drDemo"><span class="dr-lab">お手本（自動運転）</span><button type="button" data-d="grip">すべらせずに走る</button><button type="button" data-d="drift">ドリフトで走る</button></div>
    <div class="dr-chips"><span class="dr-lab">そのほか</span><button type="button" id="drReset">🏁 スタート位置にもどす</button><button type="button" id="drBack">↩ コースにもどす</button><button type="button" id="drClear">🧽 タイヤあとを消す</button></div>

    <h2 class="dr-h">② ドリフトの記録</h2>
    <div class="dr-sum">
      <div><span>ベストドリフト</span><b id="rBest">—</b><small id="rBestS">1回のドリフトの点</small></div>
      <div><span>1周の合計（ベスト）</span><b id="rLap">—</b><small id="rLapS">1周のドリフトの点</small></div>
      <div><span>いちばん大きな角度</span><b id="rAng">—</b><small>点が入ったドリフトで</small></div>
      <div><span>ベストラップ</span><b id="rTime">—</b><small id="rTimeS">1周の時間</small></div>
    </div>
    <p class="dr-note" id="drNote">まだ走っていません。コーナーでアクセルをふんで、うしろをすべらせてみましょう。</p>

    <h2 class="dr-h">③ 実験モード：このカーブは、時速何kmまで曲がれる？（v＝√(μgr)）</h2>
    <canvas id="drLab" aria-label="カーブを曲がる車の絵と、半径と限界の速さのグラフ。路面ごとに線の色がちがいます"></canvas>
    <div class="dr-chips" id="lSurf"><span class="dr-lab">路面</span></div>
    <div class="dr-sl">
      <div><label for="lR"><span>📐 カーブの半径</span><b id="lRT"></b></label><input type="range" id="lR" min="10" max="120" step="1" value="30"></div>
      <div><label for="lV"><span>💨 入る速さ</span><b id="lVT"></b></label><input type="range" id="lV" min="10" max="140" step="1" value="50"></div>
      <div><label for="lM"><span>⚖️ 車の重さ</span><b id="lMT"></b></label><input type="range" id="lM" min="600" max="1800" step="10" value="1180"></div>
    </div>
    <div class="dr-ctrl"><button class="btn btn-primary" id="lGo" type="button">▶ この速さでカーブに入る</button><button class="btn btn-ghost" id="lMax" type="button">限界ぴったりの速さにする</button></div>
    <div class="dr-sum">
      <div><span>すべらない限界</span><b id="lLim">—</b><small id="lLimS"></small></div>
      <div><span>曲がるのにいる力</span><b id="lNeed">—</b><small>mv²÷r</small></div>
      <div><span>まさつの限界</span><b id="lFric">—</b><small>μmg</small></div>
      <div><span>結果</span><b id="lRes">—</b><small id="lResS"></small></div>
    </div>
    <div style="overflow-x:auto"><table class="dr-tb" id="lTb"></table></div>
    <p class="dr-note" id="lNote"></p>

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
  const G = K.G, M = K.M, LW = K.L, LA = K.A, LB = K.B, IZ = K.IZ, W = K.W, VS = K.VS, PI = Math.PI;
  const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
  const wrap = a => { while (a > PI) a -= 2 * PI; while (a < -PI) a += 2 * PI; return a; };
  const deg = r => r * 180 / PI, kmh = v => v * 3.6;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  let RM = !!(MQ && MQ.matches);
  // 路面ごとの、横の力の曲線（横すべり角 APK でいちばん大きく、大きくすべると muk/mu 倍まで下がる）
  K.SURF.forEach(s => { s.C = 2 * (PI - Math.asin(s.muk / s.mu)) / PI; s.Bf = Math.tan(PI / (2 * s.C)) / (K.APK * PI / 180); });
  const vmax = (mu, r) => Math.sqrt(mu * G * r);

  // ---------- コース ----------
  const TR = (() => {
    const P = [], corners = []; let x = 0, y = 0, h = 0, s = 0, ci = 0;
    for (const sg of K.SEG) {
      if (sg[0] === 'S') { for (let i = 0; i < sg[1]; i++) { P.push({ x, y, h, k: 0, ci: -1, s }); x += Math.cos(h); y += Math.sin(h); s += 1; } }
      else {
        const R = sg[1], dir = sg[3], len = R * sg[2] * PI / 180, n = Math.round(len), ds = len / n, dh = dir * ds / R, i0 = P.length;
        for (let i = 0; i < n; i++) { P.push({ x, y, h, k: dir / R, ci, s }); x += Math.cos(h + dh / 2) * ds; y += Math.sin(h + dh / 2) * ds; h += dh; s += ds; }
        corners.push({ no: ci + 1, R, dir, deg: sg[2], i0, i1: P.length - 1 }); ci++;
      }
    }
    const n = P.length;
    let X0 = 1e9, X1 = -1e9, Y0 = 1e9, Y1 = -1e9;
    P.forEach(p => { X0 = Math.min(X0, p.x); X1 = Math.max(X1, p.x); Y0 = Math.min(Y0, p.y); Y1 = Math.max(Y1, p.y); });
    return { P, corners, n, len: s, X0: X0 - 30, X1: X1 + 30, Y0: Y0 - 30, Y1: Y1 + 30, cx: (X0 + X1) / 2, cy: (Y0 + Y1) / 2 };
  })();
  const P = TR.P, N = TR.n;
  const off = (p, d) => [p.x - Math.sin(p.h) * d, p.y + Math.cos(p.h) * d];   // d>0 は進む向きの左
  function nearest(x, y, hint) {
    let bi = -1, bd = 1e18;
    const scan = (a, b) => { for (let j = a; j <= b; j++) { const i = ((j % N) + N) % N, p = P[i], d = (p.x - x) * (p.x - x) + (p.y - y) * (p.y - y); if (d < bd) { bd = d; bi = i; } } };
    if (hint == null || hint < 0) scan(0, N - 1); else { scan(hint - 40, hint + 40); if (bd > 900) scan(0, N - 1); }
    const p = P[bi];
    return { i: bi, d: -Math.sin(p.h) * (x - p.x) + Math.cos(p.h) * (y - p.y), dist: Math.sqrt(bd) };
  }
  // 絵のためのパス（絵の座標は y が下向きなので、y に − をつける）
  const PATH = (() => {
    const line = (d, a, b, close) => { const q = new Path2D(); for (let j = a; j <= b; j++) { const p = P[((j % N) + N) % N], o = off(p, d); if (j === a) q.moveTo(o[0], -o[1]); else q.lineTo(o[0], -o[1]); } if (close) q.closePath(); return q; };
    const kerbs = [], gravel = [];
    TR.corners.forEach(c => { kerbs.push(line(W / 2 + 0.55, c.i0 - 5, c.i1 + 5)); kerbs.push(line(-(W / 2 + 0.55), c.i0 - 5, c.i1 + 5)); gravel.push(line(-c.dir * (W / 2 + 6), c.i0 - 12, c.i1 + 18)); });
    return { c: line(0, 0, N - 1, true), l: line(W / 2 - 0.25, 0, N - 1, true), r: line(-(W / 2 - 0.25), 0, N - 1, true), kerbs, gravel };
  })();
  // かざり（木・タイヤのかべ）
  const DECO = (() => {
    let sd = 20261217; const rnd = () => { sd = (sd * 1103515245 + 12345) & 0x7fffffff; return sd / 0x7fffffff; };
    const trees = []; let guard = 0;
    while (trees.length < 90 && guard++ < 4000) {
      const x = TR.X0 - 20 + rnd() * (TR.X1 - TR.X0 + 40), y = TR.Y0 - 20 + rnd() * (TR.Y1 - TR.Y0 + 40);
      if (nearest(x, y).dist < W / 2 + 15) continue;
      if (y < -12 && y > -40 && x > -50 && x < 50) continue;
      if (y > 11 && y < 26 && x > -44 && x < 24) continue;
      trees.push({ x, y, r: 2.2 + rnd() * 2.4, t: rnd() });
    }
    const tires = []; const c = TR.corners[1];
    for (let j = c.i0 + 4; j < c.i1 - 2; j += 2) { const o = off(P[j], -c.dir * (W / 2 + 13.5)); tires.push({ x: o[0], y: o[1], c: (j >> 1) % 3 }); }
    return { trees, tires };
  })();
  // タイヤあとの層
  const QL = 6, LAYW = Math.round((TR.X1 - TR.X0) * QL), LAYH = Math.round((TR.Y1 - TR.Y0) * QL);
  const lay = document.createElement('canvas'); lay.width = LAYW; lay.height = LAYH; const lg = lay.getContext('2d');
  lg.lineCap = 'round';

  // ---------- タイヤと車の計算 ----------
  // 横すべり角 alpha と、前後の力 Fx から、タイヤの力を出す（まさつ円でしぼる）
  function tireF(alpha, Fx, Fz, sf, gf) {
    const Fm = sf.mu * gf * Fz, fx = clamp(Fx, -K.FXCAP * Fm, K.FXCAP * Fm), lm = Math.sqrt(Math.max(0, Fm * Fm - fx * fx));
    const fy = -lm * Math.sin(sf.C * Math.atan(sf.Bf * alpha));
    return { fx, fy, Fm, use: Math.hypot(fx, fy) / Fm };
  }
  const newCar = () => ({ x: 0, y: 0, psi: 0, vx: 0, vy: 0, r: 0, d: 0, af: 0, ar: 0, fu: 0, ru: 0, ffx: 0, ffy: 0, rfx: 0, rfy: 0 });
  // u: {d 前のタイヤの角度 rad, thr 0〜1, brk 0〜1}　sf: 路面　gf: 地面の係数（コースの上＝1）
  function stepCar(c, u, sf, gf, dt) {
    const v = Math.hypot(c.vx, c.vy), vxs = Math.max(c.vx, 2), dl = u.d, cd = Math.cos(dl), sd = Math.sin(dl);
    const af = Math.atan2(c.vy + LA * c.r, vxs) - dl, ar = Math.atan2(c.vy - LB * c.r, vxs);
    const sg = c.vx > 0.05 ? 1 : c.vx < -0.05 ? -1 : 0, mu = sf.mu * gf;
    const Ff = tireF(af, -sg * K.BRKF * mu * K.FZF * u.brk, K.FZF, sf, gf);
    const Fr = tireF(ar, u.thr * K.FMAX - sg * K.BRKF * mu * K.FZR * u.brk, K.FZR, sf, gf);
    let Fdx = 0, Fdy = 0;
    if (v > 0.05) { const Fd = (gf < 1 ? K.CRRG : K.CRR) * M * G + 0.5 * K.RHO * K.CDA * v * v; Fdx = -Fd * c.vx / v; Fdy = -Fd * c.vy / v; }
    const fyB = Ff.fy * cd + Ff.fx * sd;
    const ax = (Ff.fx * cd - Ff.fy * sd + Fr.fx + Fdx) / M + c.vy * c.r, ay = (fyB + Fr.fy + Fdy) / M - c.vx * c.r, rd = (LA * fyB - LB * Fr.fy) / IZ;
    const vx0 = c.vx;
    c.vx += ax * dt; c.vy += ay * dt; c.r += rd * dt;
    if (u.brk > 0 && u.thr === 0 && vx0 * c.vx < 0) c.vx = 0;
    if (u.thr === 0 && Math.hypot(c.vx, c.vy) < 0.35) { c.vx = 0; c.vy = 0; c.r = 0; }
    c.psi += c.r * dt;
    const cs = Math.cos(c.psi), sn = Math.sin(c.psi);
    c.x += (c.vx * cs - c.vy * sn) * dt; c.y += (c.vx * sn + c.vy * cs) * dt;
    c.d = dl; c.af = af; c.ar = ar; c.fu = Ff.use; c.ru = Fr.use; c.ffx = Ff.fx / Ff.Fm; c.ffy = Ff.fy / Ff.Fm; c.rfx = Fr.fx / Fr.Fm; c.rfy = Fr.fy / Fr.Fm;
  }
  const beta = c => (Math.hypot(c.vx, c.vy) > 1.5 ? Math.atan2(c.vy, c.vx) : 0);   // 車の向きと進む向きのずれ
  const dlim = v => Math.min(0.5, Math.atan(LW * G / Math.max(v * v, 1)) + K.DMARG);   // ボタンで切れる角度（速いほど小さい）

  // ---------- 状態 ----------
  const st = {
    c: newCar(), run: false, started: false, surf: 0, view: RM ? 0 : 1, assist: true, autoThr: false, pilot: null, snd: false,
    s: 0, th: 0, time: 0, near: { i: 0, d: 0, dist: 0 }, gf: 1,
    lap: { on: false, n: 0, t: 0, prog: 0, pts: 0, last: null },
    dr: { on: false, tOn: 0, tOff: 0, tOut: 0, dist: 0, pts: 0, max: 0, sum: 0, time: 0, side: 0 },
    best: { drift: 0, lapPts: null, ang: 0, lapT: null, total: 0, n: 0 }, cnt: { off: 0, spin: 0, drifts: 0, reset: 0 },
    cam: { x: 0, y: 0, phi: 0 }, banner: null, last: '', maxBeta: 0, dist: 0,
  };
  const inp = { l: false, r: false, a: false, b: false, cl: 0, cr: 0, ov: null };
  const PT = [];           // けむり
  const wheelPrev = [null, null, null, null];
  const SF = () => K.SURF[st.surf];

  function placeAt(i, keepSpeed) {
    const p = P[((i % N) + N) % N], c = st.c;
    c.x = p.x; c.y = p.y; c.psi = p.h; c.vy = 0; c.r = 0; c.vx = keepSpeed ? Math.min(8, Math.hypot(c.vx, c.vy)) : 0;
    st.near = nearest(c.x, c.y); st.s = 0; st.th = 0; st.cam.x = c.x; st.cam.y = c.y; st.cam.phi = c.psi;
    for (let k = 0; k < 4; k++) wheelPrev[k] = null;
    st.dr.on = false; st.dr.tOn = 0;
  }
  function resetRun() {
    placeAt(N - 8, false);
    st.time = 0; st.lap = { on: false, n: 0, t: 0, prog: 0, pts: 0, last: null }; st.banner = null; PT.length = 0; st.pilot = null; st.maxBeta = 0; st.dist = 0;
    st.last = 'スタート位置にもどしました。'; ui();
  }
  function clearMarks() { lg.clearRect(0, 0, LAYW, LAYH); }

  // ---------- 自動運転（お手本・テスト用）----------
  function plan(c, kk) {
    const v = Math.hypot(c.vx, c.vy), mu = SF().mu, ab = 0.5 * mu * G, i = st.near.i; let vt = 70;
    for (let m = 0; m < 110; m += 2) { const q = P[(i + m) % N]; if (q.k) { const vc = kk * Math.sqrt(mu * G / Math.abs(q.k)); vt = Math.min(vt, Math.sqrt(vc * vc + 2 * ab * m)); } }
    return { v, vt };
  }
  function pilot(c, style) {
    const drift = style === 'drift', T = Object.assign({}, K.PILOT, drift ? K.PILOT.ov[st.surf] : null), pl = plan(c, drift ? T.kd : T.kg), v = pl.v, i = st.near.i, b = beta(c), bA = Math.abs(deg(b));
    const kc = P[i].k || P[(i + 5) % N].k, mr = SF().mu / K.SURF[0].mu, vc = kc ? Math.sqrt(SF().mu * G / Math.abs(kc)) : 99;
    const dOn = drift && kc && st.gf === 1 && bA < 70 && c.vx > 0 && P[(i + T.exit) % N].k;
    // ねらう点（ドリフトのときは、コーナーの内がわへ inn m よせる）。車の向きではなく、進む向きを合わせる
    const Ld = 6 + 0.45 * v, tp = P[(i + Math.round(Ld)) % N]; let tx = tp.x, ty = tp.y;
    if (drift && tp.k) { const o = off(tp, Math.sign(tp.k) * T.inn); tx = o[0]; ty = o[1]; }
    const dx = tx - c.x, dy = ty - c.y, ang = wrap(Math.atan2(dy, dx) - c.psi - b);
    let d = Math.atan(2 * LW * Math.sin(ang) / Math.max(4, Math.hypot(dx, dy)));
    let thr = clamp((pl.vt - v) * 0.6, 0, 1), brk = v > pl.vt + 1 ? clamp((v - pl.vt - 1) * 0.5, 0, 1) : 0;
    if (dOn && v < T.vhi * vc) {
      // ドリフト：ねらう角度（bt）より小さければアクセルを足し、大きければゆるめて、前のタイヤをもどす
      brk = 0; const bt = -Math.sign(kc) * T.bt * PI / 180;
      d += T.kb * (b - bt);
      thr = clamp(T.t0 + T.kt * (T.bt - bA) / T.bt, T.lo, 1) * mr;
      if (v > T.vcut * vc) thr = Math.min(thr, T.lo);
    } else if (kc) thr = Math.min(thr, (drift && bA > 12 ? 0.25 : 0.45) * mr);
    else thr = Math.min(thr, Math.max(0.5, mr * 1.2));
    if (st.gf < 1) thr = clamp(thr, 0.3, 0.6);
    if (brk) thr = 0;
    return { d, thr, brk };
  }
  function controls(dt) {
    const c = st.c, v = Math.hypot(c.vx, c.vy), b = v > 3 && c.vx > 0 ? Math.atan2(c.vy, c.vx) : 0;
    let d, thr, brk, as = st.assist;
    if (st.pilot) { const p = pilot(c, st.pilot); d = p.d; thr = p.thr; brk = p.brk; as = true; }
    else {
      // 人の操作（ボタン・キー・絵の左右）。inp.ov はテスト用（同じ道すじを通る）
      const o = inp.ov, bA = Math.abs(deg(b)), aOn = o ? o.thr > 0 : inp.a, bOn = o ? o.brk > 0 : inp.b;
      const sT = o ? clamp(o.steer, -1, 1) : ((inp.l || inp.cl > 0) ? 1 : 0) - ((inp.r || inp.cr > 0) ? 1 : 0);
      const rate = (sT === 0 || sT * st.s < 0 ? 7 : 4.5) * dt; st.s += clamp(sT - st.s, -rate, rate);
      d = st.s * (st.assist ? dlim(v) : Math.max(dlim(v), 0.45)); brk = bOn ? 1 : 0;
      // おたすけ：すべりすぎたら、角度をふやす向きのハンドルを弱める
      if (st.assist && st.s * b < 0) d *= clamp(1 - (bA - K.AS_S0) / K.AS_SW, 0, 1);
      let tT = aOn ? 1 : 0;
      if (st.autoThr && !bOn) { const pl = plan(c, 1.0); tT = clamp((pl.vt - v) * 0.6, 0, 1); if (v > pl.vt + 1.5) brk = clamp((v - pl.vt - 1.5) * 0.5, 0, 1); if (aOn) tT = 1; }
      const tr = (tT > st.th ? 3 : 9) * dt; st.th += clamp(tT - st.th, -tr, tr); thr = brk ? 0 : st.th;
      // おたすけ：すべりすぎたら、アクセルを自動でゆるめる
      if (st.assist) thr *= clamp(1 - (bA - K.AS_T0) / K.AS_TW, K.AS_TLO, 1);
    }
    if (as) d += K.KA * b;
    return { d: clamp(d, -K.DMAX, K.DMAX), thr, brk };
  }

  // ---------- 音（任意・はじめはオフ）----------
  let AC = null, eng = null, sq = null;
  function sndInit() {
    try {
      AC = AC || new (window.AudioContext || window.webkitAudioContext)();
      if (AC.state === 'suspended') AC.resume();
      if (!eng) {
        const o = AC.createOscillator(), f = AC.createBiquadFilter(), g = AC.createGain(); o.type = 'sawtooth'; f.type = 'lowpass'; f.frequency.value = 700; g.gain.value = 0;
        o.connect(f); f.connect(g); g.connect(AC.destination); o.start(); eng = { o, g };
        const buf = AC.createBuffer(1, AC.sampleRate, AC.sampleRate), ch = buf.getChannelData(0); for (let i = 0; i < ch.length; i++) ch[i] = Math.random() * 2 - 1;
        const s = AC.createBufferSource(), bf = AC.createBiquadFilter(), g2 = AC.createGain(); s.buffer = buf; s.loop = true; bf.type = 'bandpass'; bf.frequency.value = 1500; bf.Q.value = 3; g2.gain.value = 0;
        s.connect(bf); bf.connect(g2); g2.connect(AC.destination); s.start(); sq = { g: g2 };
      }
    } catch (_) { st.snd = false; }
  }
  function sndUpdate(slip) {
    if (!eng || !AC) return;
    const on = st.snd && st.run, t = AC.currentTime, v = Math.hypot(st.c.vx, st.c.vy);
    try {
      eng.o.frequency.setTargetAtTime(55 + v * 5.5 + st.th * 25, t, 0.05);
      eng.g.gain.setTargetAtTime(on ? 0.02 + 0.015 * st.th : 0, t, 0.08);
      sq.g.gain.setTargetAtTime(on && st.surf === 0 ? 0.05 * slip : on ? 0.015 * slip : 0, t, 0.06);
    } catch (_) {}
  }

  // ---------- 1コマ進める ----------
  function setBanner(text, col) { st.banner = { text, col: col || '#fde047', t: 0 }; }
  function endDrift(why) {
    const d = st.dr; if (!d.on) return; d.on = false;
    if (why) { st.last = why + '　このドリフトは0点です（' + Math.round(d.pts) + '点がなくなりました）。'; setBanner(why, '#fca5a5'); if (why.indexOf('スピン') >= 0) st.cnt.spin++; else st.cnt.off++; ui(); return; }
    if (d.dist < 5) return;
    const pts = Math.round(d.pts), avg = d.sum / Math.max(d.time, 0.01);
    st.cnt.drifts++; st.best.total += pts; st.best.n++; st.lap.pts += pts;
    if (pts > st.best.drift) st.best.drift = pts; if (d.max > st.best.ang) st.best.ang = d.max;
    const word = pts >= 150 ? 'すごいドリフト！' : pts >= 80 ? 'ナイスドリフト！' : pts >= 30 ? 'ドリフト成功' : 'ちょっとすべった';
    st.last = word + '　＋' + pts + '点（長さ ' + d.dist.toFixed(0) + 'm・平均の角度 ' + avg.toFixed(0) + '°・最大 ' + d.max.toFixed(0) + '°）';
    setBanner(word + ' ＋' + pts + '点', pts >= 80 ? '#fde047' : '#fff'); ui();
  }
  function tick(dt) {
    if (!st.run) return;
    const c = st.c, sf = SF(), n = Math.max(1, Math.ceil(dt * 240)), h = dt / n;
    for (let k = 0; k < n; k++) { const u = controls(h); stepCar(c, u, sf, st.gf, h); }
    st.time += dt;
    const v = Math.hypot(c.vx, c.vy); st.dist += v * dt;
    const pi = st.near.i; st.near = nearest(c.x, c.y, pi);
    const dAbs = Math.abs(st.near.d), onTrack = dAbs <= W / 2 + 1.1; st.gf = onTrack ? 1 : K.GRASS;
    if (st.near.dist > W / 2 + 28) { endDrift('コースアウト'); st.cnt.reset++; placeAt(st.near.i, false); st.last = 'コースから遠くはなれたので、コースにもどしました。'; ui(); return; }
    // 周回
    let di = (st.near.i - pi + N) % N; if (di > N / 2) di -= N;
    const L = st.lap; L.prog += di; if (L.on) L.t += dt;
    if (di > 0 && st.near.i < pi) {
      if (!L.on) { L.on = true; L.t = 0; L.prog = 0; L.pts = 0; L.n = 1; }
      else if (L.prog > N * 0.9) {
        L.last = { t: L.t, pts: L.pts }; if (st.best.lapT == null || L.t < st.best.lapT) st.best.lapT = L.t; if (st.best.lapPts == null || L.pts > st.best.lapPts) st.best.lapPts = L.pts;
        st.last = L.n + '周目：' + L.t.toFixed(1) + '秒・ドリフト ' + L.pts + '点'; setBanner(L.n + '周目 ' + L.t.toFixed(1) + '秒／' + L.pts + '点', '#bbf7d0');
        L.n++; L.t = 0; L.prog = 0; L.pts = 0; ui();
      } else L.prog = 0;
    }
    // ドリフトの採点
    const bAbs = Math.abs(deg(beta(c))), d = st.dr; if (c.vx > 0 && v > 3) st.maxBeta = Math.max(st.maxBeta, bAbs);
    if (!d.on) {
      if (bAbs >= K.D_ON && bAbs < K.D_SPIN && v > K.D_VMIN && c.vx > 0 && onTrack) { d.tOn += dt; if (d.tOn > 0.15) Object.assign(d, { on: true, tOff: 0, tOut: 0, dist: 0, pts: 0, max: 0, sum: 0, time: 0 }); } else d.tOn = 0;
    } else {
      d.tOut = onTrack ? 0 : d.tOut + dt; d.tOff = bAbs < K.D_OFF ? d.tOff + dt : 0;
      if (bAbs > K.D_SPIN || c.vx <= 0 || v < 3.5) endDrift('スピン！');
      else if (d.tOut > 0.25) endDrift('コースアウト！');
      else if (d.tOff > 0.35) endDrift();
      else {
        const fa = bAbs <= K.D_OVER ? clamp((bAbs - K.D_ON) / (K.D_FULL - K.D_ON), 0, 1) : clamp(1 - 0.7 * (bAbs - K.D_OVER) / (K.D_SPIN - K.D_OVER), 0.3, 1);
        const fl = 1 - K.LINE * Math.min(1, dAbs / (W / 2));
        d.dist += v * dt; d.pts += v * dt * K.PTS * fa * fl; d.max = Math.max(d.max, bAbs); d.sum += bAbs * dt; d.time += dt;
      }
    }
    // けむり・タイヤあと
    const cs = Math.cos(c.psi), sn = Math.sin(c.psi);
    const rs = Math.abs(c.vy - LB * c.r) + (c.ru > 0.985 && Math.abs(c.rfx) > 0.9 ? 3 : 0), fs = Math.abs(Math.sin(c.af)) * v;
    const ri = v > 2 ? clamp((rs - 1.6) / 5, 0, 1) : 0, fi = v > 2 ? clamp((fs - 2.2) / 5, 0, 1) : 0;
    const WH = [[-LB, 0.82, ri], [-LB, -0.82, ri], [LA, 0.8, fi], [LA, -0.8, fi]];
    for (let k = 0; k < 4; k++) {
      const w = WH[k], wx = c.x + (w[0] * cs - w[1] * sn) * VS, wy = c.y + (w[0] * sn + w[1] * cs) * VS, it = w[2], pv = wheelPrev[k];
      if (it > 0.04 && pv && Math.hypot(wx - pv[0], wy - pv[1]) < 6) {
        lg.strokeStyle = !onTrack ? 'rgba(92,64,30,' + (0.25 + 0.3 * it) + ')' : st.surf === 0 ? 'rgba(12,12,16,' + (0.1 + 0.32 * it) + ')' : st.surf === 1 ? 'rgba(226,240,255,' + (0.08 + 0.14 * it) + ')' : 'rgba(100,120,150,' + (0.2 + 0.3 * it) + ')';
        lg.lineWidth = (k < 2 ? 0.44 : 0.36) * VS * QL * 0.85;
        lg.beginPath(); lg.moveTo((pv[0] - TR.X0) * QL, (TR.Y1 - pv[1]) * QL); lg.lineTo((wx - TR.X0) * QL, (TR.Y1 - wy) * QL); lg.stroke();
      }
      wheelPrev[k] = [wx, wy];
      const cap = RM ? 36 : 170;
      if (k < 2 && it > 0.12 && PT.length < cap && Math.random() < (RM ? 0.25 : 0.4 + 0.6 * it)) {
        const gvx = c.vx * cs - c.vy * sn, gvy = c.vx * sn + c.vy * cs;
        PT.push({ x: wx, y: wy, vx: gvx * 0.18 + (Math.random() - 0.5) * 2.4, vy: gvy * 0.18 + (Math.random() - 0.5) * 2.4, t: 0, life: 0.7 + Math.random() * 0.6, r: 0.7 + Math.random() * 0.5, a: 0.22 + 0.3 * it, g: onTrack ? st.surf : 3 });
      }
    }
    for (let k = PT.length - 1; k >= 0; k--) { const p = PT[k]; p.t += dt; if (p.t >= p.life) { PT.splice(k, 1); continue; } p.x += p.vx * dt; p.y += p.vy * dt; p.vx *= 0.96; p.vy *= 0.96; }
    // カメラ
    const tphi = v > 2.5 ? Math.atan2(c.vx * sn + c.vy * cs, c.vx * cs - c.vy * sn) : c.psi, ck = clamp(dt * 3.2, 0, 1);
    st.cam.phi = wrap(st.cam.phi + wrap(tphi - st.cam.phi) * ck);
    const la = st.view ? 0 : Math.min(14, v * 0.5);
    st.cam.x += (c.x + Math.cos(tphi) * la - st.cam.x) * clamp(dt * 6, 0, 1); st.cam.y += (c.y + Math.sin(tphi) * la - st.cam.y) * clamp(dt * 6, 0, 1);
    if (st.banner) { st.banner.t += dt; if (st.banner.t > 2.2) st.banner = null; }
    sndUpdate(ri);
  }

  // ---------- 絵 ----------
  const cv = $('drMain'), g = cv.getContext('2d');
  let CW = 0, CH = 0, DPR = 1;
  function fit(c) { const r = c.getBoundingClientRect(), d = Math.min(window.devicePixelRatio || 1, 2), w = Math.max(1, Math.round(r.width)), h = Math.max(1, Math.round(r.height)); if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); } return [w, h, d]; }
  function rr(q, x, y, w, h, r) { q.beginPath(); q.moveTo(x + r, y); q.lineTo(x + w - r, y); q.quadraticCurveTo(x + w, y, x + w, y + r); q.lineTo(x + w, y + h - r); q.quadraticCurveTo(x + w, y + h, x + w - r, y + h); q.lineTo(x + r, y + h); q.quadraticCurveTo(x, y + h, x, y + h - r); q.lineTo(x, y + r); q.quadraticCurveTo(x, y, x + r, y); q.closePath(); }
  // 車（+x が前。q は車のまん中に合わせ、前が +x になるように回してあること）
  function drawCar(q, sc, dl, col, brake) {
    q.save(); q.scale(sc, sc);
    q.fillStyle = 'rgba(0,0,0,.3)'; rr(q, -2.0, -0.82, 4.3, 1.9, 0.5); q.fill();
    const tire = (x, y, l, w, a) => { q.save(); q.translate(x, y); q.rotate(a); q.fillStyle = '#0b0f17'; rr(q, -l / 2, -w / 2, l, w, 0.1); q.fill(); q.fillStyle = '#3f4856'; q.fillRect(-l / 2 + 0.1, -0.03, l - 0.2, 0.06); q.restore(); };
    q.strokeStyle = '#1f2937'; q.lineWidth = 0.08; q.beginPath(); q.moveTo(LA, -0.8); q.lineTo(LA, 0.8); q.moveTo(-LB, -0.82); q.lineTo(-LB, 0.82); q.moveTo(LA - 0.3, 0); q.lineTo(LA, -0.8); q.moveTo(LA - 0.3, 0); q.lineTo(LA, 0.8); q.stroke();
    tire(-LB, -0.82, 0.76, 0.46, 0); tire(-LB, 0.82, 0.76, 0.46, 0); tire(LA, -0.8, 0.68, 0.38, -dl); tire(LA, 0.8, 0.68, 0.38, -dl);
    q.fillStyle = '#0f172a'; rr(q, -2.12, -0.88, 0.38, 1.76, 0.08); q.fill(); rr(q, 1.9, -0.92, 0.32, 1.84, 0.08); q.fill();
    q.fillStyle = '#e2e8f0'; q.fillRect(-2.12, -0.88, 0.38, 0.14); q.fillRect(-2.12, 0.74, 0.38, 0.14);
    q.fillStyle = col; q.beginPath(); q.moveTo(2.16, -0.13); q.lineTo(2.16, 0.13); q.lineTo(0.92, 0.36); q.lineTo(0.48, 0.74); q.lineTo(-1.12, 0.74); q.lineTo(-1.8, 0.38); q.lineTo(-1.8, -0.38); q.lineTo(-1.12, -0.74); q.lineTo(0.48, -0.74); q.lineTo(0.92, -0.36); q.closePath(); q.fill();
    q.fillStyle = 'rgba(0,0,0,.18)'; q.beginPath(); q.moveTo(0.48, 0.74); q.lineTo(-1.12, 0.74); q.lineTo(-1.5, 0.5); q.lineTo(0.3, 0.5); q.closePath(); q.fill();
    q.fillStyle = '#fff'; q.fillRect(-1.78, -0.09, 3.9, 0.18);
    q.fillStyle = '#0f172a'; q.beginPath(); q.ellipse(-0.05, 0, 0.56, 0.3, 0, 0, 7); q.fill();
    q.fillStyle = '#fde047'; q.beginPath(); q.arc(-0.14, 0, 0.21, 0, 7); q.fill();
    q.fillStyle = '#0f172a'; q.fillRect(-0.02, -0.14, 0.09, 0.28);
    if (brake) { q.fillStyle = '#ef4444'; q.fillRect(-1.86, -0.3, 0.1, 0.6); }
    q.restore();
  }
  const THEME = [
    { grass: '#2f7d32', grass2: '#2a722d', road: '#3a414d', line: '#f8fafc', sand: '#d9c58b', cen: 'rgba(255,255,255,.28)' },
    { grass: '#25642a', grass2: '#215b26', road: '#262c36', line: '#dbe4ee', sand: '#b3a273', cen: 'rgba(255,255,255,.22)' },
    { grass: '#e6edf5', grass2: '#dde6f0', road: '#c3ccd8', line: '#64748b', sand: '#d5dde8', cen: 'rgba(51,65,85,.3)' },
  ];
  const WX = Array.from({ length: 60 }, (_, i) => ({ x: (i * 0.618034) % 1, y: (i * 0.381966 + 0.13) % 1, s: 0.6 + ((i * 7) % 5) / 6 }));
  function draw() {
    const f = fit(cv); CW = f[0]; CH = f[1]; DPR = f[2];
    const c = st.c, th = THEME[st.surf], port = CH > CW, S = st.view ? (port ? CW / 48 : CW / 90) : (port ? CW / 66 : CW / 112);
    const rho = st.view ? st.cam.phi - PI / 2 : 0, ax = CW / 2, ay = st.view ? CH * 0.66 : CH / 2, vr = Math.hypot(CW, CH) / S + 12;
    g.setTransform(DPR, 0, 0, DPR, 0, 0); g.fillStyle = th.grass; g.fillRect(0, 0, CW, CH);
    g.save(); g.translate(ax, ay); g.rotate(rho); g.scale(S, S); g.translate(-st.cam.x, st.cam.y);
    // しばふのしま
    g.fillStyle = th.grass2; const b0 = Math.floor((st.cam.x - vr) / 20) * 20;
    for (let bx = b0; bx < st.cam.x + vr; bx += 20) g.fillRect(bx, -st.cam.y - vr, 10, vr * 2);
    g.lineJoin = 'round'; g.lineCap = 'butt';
    // すなの場所
    g.strokeStyle = th.sand; g.lineWidth = 13; PATH.gravel.forEach(p => g.stroke(p));
    // ふち石（赤と白）
    g.lineWidth = 1.5; g.strokeStyle = '#f8fafc'; PATH.kerbs.forEach(p => g.stroke(p));
    g.strokeStyle = '#dc2626'; g.setLineDash([2.4, 2.4]); PATH.kerbs.forEach(p => g.stroke(p)); g.setLineDash([]);
    // 路面
    g.strokeStyle = th.road; g.lineWidth = W; g.stroke(PATH.c);
    if (st.surf === 1) { g.strokeStyle = 'rgba(148,197,255,.09)'; g.lineWidth = W * 0.55; g.stroke(PATH.c); }
    g.strokeStyle = th.line; g.lineWidth = 0.28; g.stroke(PATH.l); g.stroke(PATH.r);
    g.strokeStyle = th.cen; g.lineWidth = 0.3; g.setLineDash([3, 5]); g.stroke(PATH.c); g.setLineDash([]);
    // スタートの線とグリッド
    g.save(); g.translate(P[0].x, -P[0].y); g.rotate(-P[0].h);
    for (let i = 0; i < 12; i++) for (let j = 0; j < 2; j++) { g.fillStyle = (i + j) % 2 ? '#111827' : '#f8fafc'; g.fillRect(j - 1, -W / 2 + i, 1, 1); }
    g.strokeStyle = 'rgba(255,255,255,.55)'; g.lineWidth = 0.22; for (let k = 0; k < 3; k++) { const gx = -7 - k * 9, gy = k % 2 ? 2.6 : -2.6; g.strokeRect(gx - 2.6, gy - 1.7, 5.2, 3.4); }
    g.restore();
    // タイヤあと
    g.drawImage(lay, TR.X0, -TR.Y1, TR.X1 - TR.X0, TR.Y1 - TR.Y0);
    // 観客席・ピット
    g.fillStyle = '#475569'; g.fillRect(-46, 12.5, 92, 9); g.fillStyle = '#94a3b8'; for (let i = 0; i < 8; i++) g.fillRect(-46 + i * 11.5 + 0.6, 13.2, 10.3, 7.6);
    for (let i = 0; i < 120; i++) { g.fillStyle = ['#f87171', '#60a5fa', '#fbbf24', '#f8fafc', '#34d399'][(i * 7) % 5]; g.beginPath(); g.arc(-45 + (i * 37 % 900) / 10, 14 + (i * 13 % 60) / 10, 0.45, 0, 7); g.fill(); }
    g.fillStyle = '#e2e8f0'; g.fillRect(-40, -22, 60, 7); g.fillStyle = '#1e293b'; for (let i = 0; i < 6; i++) g.fillRect(-39 + i * 10, -16.6, 8, 1.6);
    g.fillStyle = '#f97316'; g.fillRect(-40, -22.8, 60, 0.9);
    // タイヤのかべ
    DECO.tires.forEach(t => { if (Math.abs(t.x - st.cam.x) > vr || Math.abs(t.y - st.cam.y) > vr) return; g.fillStyle = ['#ef4444', '#f8fafc', '#2563eb'][t.c]; g.beginPath(); g.arc(t.x, -t.y, 0.95, 0, 7); g.fill(); g.fillStyle = 'rgba(0,0,0,.45)'; g.beginPath(); g.arc(t.x, -t.y, 0.42, 0, 7); g.fill(); });
    // 木
    DECO.trees.forEach(t => { if (Math.abs(t.x - st.cam.x) > vr || Math.abs(t.y - st.cam.y) > vr) return; g.fillStyle = 'rgba(0,0,0,.18)'; g.beginPath(); g.arc(t.x + 0.8, -t.y + 0.9, t.r, 0, 7); g.fill(); g.fillStyle = st.surf === 2 ? '#f8fafc' : t.t > 0.5 ? '#1b5e20' : '#236b28'; g.beginPath(); g.arc(t.x, -t.y, t.r, 0, 7); g.fill(); g.fillStyle = st.surf === 2 ? '#cbd5e1' : 'rgba(134,239,172,.35)'; g.beginPath(); g.arc(t.x - t.r * 0.25, -t.y - t.r * 0.25, t.r * 0.5, 0, 7); g.fill(); });
    // コーナーの看板
    TR.corners.forEach(cn => {
      const p = P[(cn.i0 + cn.i1) >> 1], o = off(p, cn.dir * (W / 2 + 8)); if (Math.abs(o[0] - st.cam.x) > vr || Math.abs(o[1] - st.cam.y) > vr) return;
      g.save(); g.translate(o[0], -o[1]); g.rotate(-rho); g.scale(1 / S, 1 / S);
      const tx = cn.no + 'コーナー 半径' + cn.R + 'm'; g.font = '800 11px sans-serif'; const tw = g.measureText(tx).width + 12;
      g.fillStyle = 'rgba(15,23,42,.82)'; rr(g, -tw / 2, -10, tw, 20, 6); g.fill(); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(tx, 0, 0.5); g.restore();
    });
    // けむり（車の下）
    const smoke = p => { const u = p.t / p.life, r = p.r + u * 2.6; g.fillStyle = (p.g === 3 ? 'rgba(150,120,80,' : p.g === 1 ? 'rgba(210,230,255,' : 'rgba(245,245,245,') + (p.a * (1 - u)).toFixed(3) + ')'; g.beginPath(); g.arc(p.x, -p.y, r, 0, 7); g.fill(); };
    PT.forEach(p => { if (p.t < 0.12) smoke(p); });
    // 車
    g.save(); g.translate(c.x, -c.y); g.rotate(-c.psi); drawCar(g, VS, c.d, '#ef4444', st.run && !st.pilot && inp.b); g.restore();
    PT.forEach(p => { if (p.t >= 0.12) smoke(p); });
    g.restore();
    // 雨・雪
    if (!RM && st.run && st.surf > 0) {
      const t = st.time;
      if (st.surf === 1) { g.strokeStyle = 'rgba(200,225,255,.35)'; g.lineWidth = 1; g.beginPath(); WX.forEach(w => { const x = w.x * CW, y = ((w.y + t * 1.6 * w.s) % 1) * CH; g.moveTo(x, y); g.lineTo(x - 3, y + 11); }); g.stroke(); }
      else { g.fillStyle = 'rgba(255,255,255,.85)'; WX.forEach(w => { const x = ((w.x + Math.sin(t * 0.7 + w.y * 9) * 0.02) % 1) * CW, y = ((w.y + t * 0.12 * w.s) % 1) * CH; g.beginPath(); g.arc(x, y, 1.3 * w.s, 0, 7); g.fill(); }); }
    }
    // まさつ円のメーター
    const R0 = port ? 24 : 28, gy = CH - R0 - 20;
    const gauge = (cx, name, fx, fy, use) => {
      g.fillStyle = 'rgba(15,23,42,.72)'; g.beginPath(); g.arc(cx, gy, R0 + 5, 0, 7); g.fill();
      g.strokeStyle = use > 0.97 ? '#f87171' : '#fb923c'; g.lineWidth = 2; g.beginPath(); g.arc(cx, gy, R0, 0, 7); g.stroke();
      g.strokeStyle = 'rgba(255,255,255,.25)'; g.lineWidth = 1; g.beginPath(); g.moveTo(cx - R0, gy); g.lineTo(cx + R0, gy); g.moveTo(cx, gy - R0); g.lineTo(cx, gy + R0); g.stroke();
      const px = cx - fy * R0, py = gy - fx * R0;
      g.strokeStyle = '#fff'; g.lineWidth = 2; g.beginPath(); g.moveTo(cx, gy); g.lineTo(px, py); g.stroke();
      g.fillStyle = use > 0.97 ? '#ef4444' : '#4ade80'; g.beginPath(); g.arc(px, py, 4.5, 0, 7); g.fill();
      g.fillStyle = '#fff'; g.font = '800 10.5px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.fillText(name, cx, gy + R0 + 16);
    };
    gauge(R0 + 14, '前タイヤ', c.ffx, c.ffy, c.fu); gauge(R0 * 3 + 30, 'うしろタイヤ', c.rfx, c.rfy, c.ru);
    // 小さな地図
    const mw = port ? 76 : 96, ms = mw / Math.max(TR.X1 - TR.X0, TR.Y1 - TR.Y0), mx = CW - mw - 8, my = CH - mw - 8;
    g.fillStyle = 'rgba(15,23,42,.72)'; rr(g, mx - 2, my - 2, mw + 4, mw + 4, 8); g.fill();
    g.strokeStyle = '#e2e8f0'; g.lineWidth = 2.2; g.beginPath(); for (let i = 0; i <= N; i += 6) { const p = P[i % N], x = mx + (p.x - TR.X0) * ms, y = my + (TR.Y1 - p.y) * ms; if (i) g.lineTo(x, y); else g.moveTo(x, y); } g.closePath(); g.stroke();
    g.fillStyle = '#ef4444'; g.beginPath(); g.arc(mx + (c.x - TR.X0) * ms, my + (TR.Y1 - c.y) * ms, 3.6, 0, 7); g.fill();
    // バナー
    if (st.banner) {
      const b = st.banner, a = clamp(Math.min(b.t / 0.15, (2.2 - b.t) / 0.4), 0, 1), sc = RM ? 1 : 1 + 0.25 * Math.max(0, 1 - b.t / 0.25);
      g.save(); g.globalAlpha = a; g.translate(CW / 2, CH * 0.4); g.scale(sc, sc); g.font = '900 ' + (port ? 19 : 24) + 'px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
      const tw = Math.min(CW - 16, g.measureText(b.text).width + 28); g.fillStyle = 'rgba(15,23,42,.82)'; rr(g, -tw / 2, -20, tw, 40, 12); g.fill(); g.fillStyle = b.col; g.fillText(b.text, 0, 1, CW - 36); g.restore();
    }
    hud();
  }
  function nextCorner() { const i = st.near.i; for (const cn of TR.corners) if (cn.i1 >= i) return cn; return TR.corners[0]; }
  let hudT = '';
  function hud() {
    const c = st.c, v = Math.hypot(c.vx, c.vy), b = Math.abs(deg(beta(c))), cn = nextCorner(), sf = SF(), L = st.lap;
    let t = '時速 <b>' + Math.round(kmh(v)) + '</b>km　ドリフト角 <b>' + Math.round(b) + '</b>°';
    if (st.dr.on) t += '　<b>＋' + Math.round(st.dr.pts) + '点</b>';
    t += '<br>' + (L.on ? L.n + '周目 ' + L.t.toFixed(1) + '秒・' + L.pts + '点' : 'スタートの線をこえると計測開始');
    t += '<br>' + (P[st.near.i].ci === cn.no - 1 ? 'いま' : '次は') + cn.no + 'コーナー：半径' + cn.R + 'm → 限界 時速' + Math.round(kmh(vmax(sf.mu, cn.R))) + 'km';
    if (st.pilot) t += '<br>🤖 お手本（自動運転）';
    if (t !== hudT) { hudT = t; $('drHud').innerHTML = t; }
  }
  function ui() {
    const b = st.best;
    $('rBest').textContent = b.drift ? b.drift + '点' : '—'; $('rBestS').textContent = b.n ? 'これまで' + b.n + '回・合計' + b.total + '点' : '1回のドリフトの点';
    $('rLap').textContent = b.lapPts != null ? b.lapPts + '点' : '—'; $('rAng').textContent = b.ang ? b.ang.toFixed(0) + '°' : '—';
    $('rTime').textContent = b.lapT != null ? b.lapT.toFixed(1) + '秒' : '—'; $('rTimeS').textContent = K.SURF[st.surf].name + '・1周' + K.LEN + 'm';
    if (st.last) { $('drStat').textContent = st.last; $('drNote').textContent = st.last; }
    document.querySelectorAll('#drSurf button').forEach(e => e.classList.toggle('on', +e.dataset.s === st.surf));
    document.querySelectorAll('#drView button').forEach(e => e.classList.toggle('on', +e.dataset.v === st.view));
    document.querySelectorAll('#drDemo button').forEach(e => e.classList.toggle('on', e.dataset.d === st.pilot));
    $('drStart').hidden = st.run; $('drStart').textContent = st.started ? '▶ つづける' : '▶ スタート'; $('drPause').hidden = !st.run; cv.classList.toggle('run', st.run);
    $('drSnd').textContent = st.snd ? '🔊 音：オン' : '🔇 音：オフ'; $('drSnd').setAttribute('aria-pressed', st.snd ? 'true' : 'false');
    $('oAssist').checked = st.assist; $('oAuto').checked = st.autoThr;
  }
  function start() { st.run = true; st.started = true; lastT = 0; if (st.snd) sndInit(); ui(); }
  function pause() { st.run = false; inp.l = inp.r = inp.a = inp.b = false; inp.cl = inp.cr = 0; padSync(); sndUpdate(0); ui(); draw(); }
  function setSurf(i) { st.surf = i; clearMarks(); PT.length = 0; st.best.lapT = null; st.last = K.SURF[i].name + '（まさつ係数 ' + K.SURF[i].mut + '）にしました。限界の速さが変わります。'; ui(); draw(); }

  // ---------- 入力 ----------
  const PAD = { bL: 'l', bR: 'r', bA: 'a', bB: 'b' };
  function padSync() { Object.keys(PAD).forEach(id => $(id).classList.toggle('on', !!inp[PAD[id]])); }
  function userAct() { if (st.pilot) { st.pilot = null; ui(); } if (!st.run) start(); }
  Object.keys(PAD).forEach(id => {
    const el = $(id), k = PAD[id];
    const up = () => { inp[k] = false; padSync(); };
    el.addEventListener('pointerdown', e => { userAct(); inp[k] = true; padSync(); try { el.setPointerCapture(e.pointerId); } catch (_) {} e.preventDefault(); });
    el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up); el.addEventListener('lostpointercapture', up);
    el.addEventListener('contextmenu', e => e.preventDefault());
    el.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { userAct(); inp[k] = true; padSync(); e.preventDefault(); } });
    el.addEventListener('keyup', e => { if (e.key === 'Enter' || e.key === ' ') up(); });
    el.addEventListener('blur', up);
  });
  const cvP = new Map();
  const cvCount = () => { inp.cl = 0; inp.cr = 0; cvP.forEach(s => { if (s < 0) inp.cl++; else inp.cr++; }); };
  cv.addEventListener('pointerdown', e => { if (!st.run) return; if (st.pilot) { st.pilot = null; ui(); } const r = cv.getBoundingClientRect(); cvP.set(e.pointerId, e.clientX - r.left < r.width / 2 ? -1 : 1); cvCount(); try { cv.setPointerCapture(e.pointerId); } catch (_) {} e.preventDefault(); });
  const cvUp = e => { cvP.delete(e.pointerId); cvCount(); };
  cv.addEventListener('pointerup', cvUp); cv.addEventListener('pointercancel', cvUp); cv.addEventListener('lostpointercapture', cvUp);
  cv.addEventListener('contextmenu', e => e.preventDefault());
  const KEY = { ArrowLeft: 'l', ArrowRight: 'r', ArrowUp: 'a', ArrowDown: 'b', a: 'l', d: 'r', w: 'a', s: 'b', ' ': 'b' };
  window.addEventListener('keydown', e => {
    const k = KEY[e.key]; if (!k || !st.run || e.ctrlKey || e.metaKey || e.altKey) return;
    const tg = e.target && e.target.tagName; if (tg === 'INPUT' || tg === 'TEXTAREA' || tg === 'SELECT' || tg === 'BUTTON') return;
    if (st.pilot) { st.pilot = null; ui(); } inp[k] = true; padSync(); e.preventDefault();
  });
  window.addEventListener('keyup', e => { const k = KEY[e.key]; if (k) { inp[k] = false; padSync(); } });
  window.addEventListener('blur', () => { inp.l = inp.r = inp.a = inp.b = false; cvP.clear(); cvCount(); padSync(); });
  document.addEventListener('visibilitychange', () => { if (document.hidden && st.run) pause(); });

  K.SURF.forEach((s, i) => { ['drSurf', 'lSurf'].forEach(id => { const b = document.createElement('button'); b.type = 'button'; b.dataset.s = i; b.textContent = s.e + ' ' + s.name; $(id).appendChild(b); }); });
  $('drSurf').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setSurf(+b.dataset.s); });
  $('drView').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.view = +b.dataset.v; ui(); draw(); } });
  $('drDemo').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; st.pilot = st.pilot === b.dataset.d ? null : b.dataset.d; if (st.pilot) { st.last = 'お手本（自動運転）：' + b.textContent + '。ボタンをおすと、自分の運転にもどります。'; if (!st.run) start(); } ui(); });
  $('oAssist').addEventListener('change', e => { st.assist = e.target.checked; });
  $('oAuto').addEventListener('change', e => { st.autoThr = e.target.checked; st.last = st.autoThr ? 'アクセルおまかせ：速さはコンピューターが決めます。ハンドルだけで走れます（アクセルをおすと全開）。' : 'アクセルを自分でふみます。'; ui(); });
  $('drStart').addEventListener('click', start); $('drPause').addEventListener('click', pause);
  $('drReset').addEventListener('click', () => { resetRun(); draw(); });
  $('drBack').addEventListener('click', () => { endDrift(); st.dr.on = false; placeAt(st.near.i, false); st.last = 'コースのまん中にもどしました。'; ui(); draw(); });
  $('drClear').addEventListener('click', () => { clearMarks(); draw(); });
  $('drSnd').addEventListener('click', () => { st.snd = !st.snd; if (st.snd) sndInit(); sndUpdate(0); ui(); });
  if (MQ) { const f = () => { RM = MQ.matches; }; if (MQ.addEventListener) MQ.addEventListener('change', f); else if (MQ.addListener) MQ.addListener(f); }

  // ---------- 実験モード ----------
  const lc = $('drLab'), lx = lc.getContext('2d');
  const lab = { r: 30, v: 50, m: K.M, surf: 0, t: -1, run: false };
  const labCalc = () => { const sf = K.SURF[lab.surf], v = lab.v / 3.6, vm = vmax(sf.mu, lab.r); return { sf, v, vm, vmKmh: kmh(vm), need: lab.m * v * v / lab.r, fric: sf.mu * lab.m * G, latG: v * v / lab.r / G, ok: v <= vm + 1e-9 }; };
  function labUi() {
    const q = labCalc();
    $('lRT').textContent = lab.r + 'm'; $('lVT').textContent = '時速' + lab.v + 'km'; $('lMT').textContent = lab.m + 'kg';
    $('lLim').textContent = '時速' + q.vmKmh.toFixed(1) + 'km'; $('lLimS').textContent = '√(' + q.sf.mut + '×' + G + '×' + lab.r + ')＝秒速' + q.vm.toFixed(2) + 'm';
    $('lNeed').textContent = Math.round(q.need).toLocaleString() + 'N'; $('lFric').textContent = Math.round(q.fric).toLocaleString() + 'N';
    $('lRes').textContent = q.ok ? '曲がれる' : 'すべる'; $('lRes').style.color = q.ok ? '#166534' : '#b91c1c';
    $('lResS').textContent = 'いる力は限界の' + (q.need / q.fric * 100).toFixed(0) + '%';
    document.querySelectorAll('#lSurf button').forEach(e => e.classList.toggle('on', +e.dataset.s === lab.surf));
    $('lTb').innerHTML = '<thead><tr><th>路面</th><th>まさつ係数 μ</th><th>半径' + lab.r + 'mの限界</th><th>時速' + lab.v + 'kmでは</th></tr></thead><tbody>' + K.SURF.map((s, i) => { const vm = kmh(vmax(s.mu, lab.r)); return '<tr' + (i === lab.surf ? ' class="sel"' : '') + '><td>' + s.e + ' ' + s.name + '</td><td>' + s.mut + (s.lo !== s.hi ? '（' + s.lo + '〜' + s.hi + '）' : '') + '</td><td>時速' + vm.toFixed(1) + 'km</td><td>' + (lab.v <= vm ? '⭕ 曲がれる' : '❌ すべる') + '</td></tr>'; }).join('') + '</tbody>';
    $('lNote').textContent = q.ok
      ? '時速' + lab.v + 'kmは、限界（時速' + q.vmKmh.toFixed(1) + 'km）より小さいので、すべらずに曲がれます。曲がるのにいる力 ' + Math.round(q.need).toLocaleString() + 'N ≦ まさつの限界 ' + Math.round(q.fric).toLocaleString() + 'N。車の重さを変えても、限界の速さは変わりません。'
      : '時速' + lab.v + 'kmは、限界（時速' + q.vmKmh.toFixed(1) + 'km）をこえています。曲がるのにいる力 ' + Math.round(q.need).toLocaleString() + 'N ＞ まさつの限界 ' + Math.round(q.fric).toLocaleString() + 'N。足りないので、車は外へふくらみます（まさつの限界で曲がれる半径は ' + (q.v * q.v / (q.sf.mu * G)).toFixed(0) + 'm）。';
  }
  function labDraw() {
    const f = fit(lc), Wd = f[0], Hd = f[1]; lx.setTransform(f[2], 0, 0, f[2], 0, 0); lx.clearRect(0, 0, Wd, Hd);
    const stack = Hd > Wd * 0.85, q = labCalc();
    const A = stack ? { x: 0, y: 0, w: Wd, h: Hd * 0.46 } : { x: 0, y: 0, w: Wd * 0.44, h: Hd };
    const B = stack ? { x: 0, y: Hd * 0.46, w: Wd, h: Hd * 0.54 } : { x: Wd * 0.44, y: 0, w: Wd * 0.56, h: Hd };
    // --- 左（上）：カーブの絵
    const th = THEME[lab.surf];
    lx.save(); lx.beginPath(); lx.rect(A.x, A.y, A.w, A.h); lx.clip();
    lx.fillStyle = th.grass; lx.fillRect(A.x, A.y, A.w, A.h);
    const hd = 28, ft = 24, ih = A.h - hd - ft, Rp = Math.min(A.w * 0.3, ih * 0.5), wp = clamp(K.W * Rp / lab.r, 9, Rp * 0.5), cx = A.x + A.w * 0.5, cy = A.y + hd + Rp + wp / 2 + 8, ex = cx + Rp, ap = A.h;
    lx.lineCap = 'butt'; lx.lineJoin = 'round';
    const road = () => { lx.beginPath(); lx.moveTo(ex, cy + ap); lx.lineTo(ex, cy); lx.arc(cx, cy, Rp, 0, PI, true); lx.lineTo(cx - Rp, cy + ap); };
    lx.strokeStyle = th.sand; lx.lineWidth = wp + Rp * 0.9; lx.beginPath(); lx.arc(cx, cy, Rp + wp * 0.2, -0.1, PI + 0.1, true); lx.stroke();
    lx.strokeStyle = '#f8fafc'; lx.lineWidth = wp + 5; road(); lx.stroke(); lx.strokeStyle = '#dc2626'; lx.setLineDash([6, 6]); lx.beginPath(); lx.arc(cx, cy, Rp, 0, PI, true); lx.stroke(); lx.setLineDash([]);
    lx.strokeStyle = th.road; lx.lineWidth = wp; road(); lx.stroke();
    lx.strokeStyle = th.cen; lx.lineWidth = 1.2; lx.setLineDash([5, 6]); road(); lx.stroke(); lx.setLineDash([]);
    // 半径の線
    lx.strokeStyle = lab.surf === 2 ? '#334155' : '#fff'; lx.lineWidth = 1.2; lx.setLineDash([3, 3]); lx.beginPath(); lx.moveTo(cx, cy); lx.lineTo(cx - Rp * 0.707, cy - Rp * 0.707); lx.stroke(); lx.setLineDash([]);
    lx.fillStyle = lab.surf === 2 ? '#0f172a' : '#fff'; lx.font = '800 12px sans-serif'; lx.textAlign = 'center'; lx.textBaseline = 'middle'; lx.fillText('半径 ' + lab.r + 'm', cx, cy + 13); lx.beginPath(); lx.arc(cx, cy, 2.5, 0, 7); lx.fill();
    // 車の道すじ
    const ratio = q.ok ? 1 : (q.v * q.v) / (q.vm * q.vm), R2 = Rp * ratio, c2x = ex - R2;
    let thEnd = PI; if (!q.ok) { for (let a = 0; a <= PI; a += 0.01) { const px = c2x + R2 * Math.cos(a), py = cy - R2 * Math.sin(a); if (Math.hypot(px - cx, py - cy) > Rp + wp / 2 + Rp * 0.3 || py < A.y + hd + 18 || px < A.x + 14) { thEnd = a; break; } } }
    const lenS = ap * 0.42, lenA = R2 * thEnd, tot = lenS + lenA + (q.ok ? ap * 0.3 : 0);
    const u = lab.t < 0 ? (q.ok ? 0.55 : 1) : clamp(lab.t, 0, 1), sAt = u * tot;
    const pos = s => { if (s < lenS) return [ex, cy + lenS - s, -PI / 2]; const a = Math.min((s - lenS) / R2, thEnd); if (s <= lenS + lenA) return [c2x + R2 * Math.cos(a), cy - R2 * Math.sin(a), -PI / 2 - a]; return [cx - Rp, cy + (s - lenS - lenA), PI / 2]; };
    if (!q.ok && sAt > lenS) { lx.strokeStyle = lab.surf === 0 ? 'rgba(10,10,14,.6)' : lab.surf === 1 ? 'rgba(226,240,255,.5)' : 'rgba(71,85,105,.6)'; lx.lineWidth = 2; for (const o of [-4, 4]) { lx.beginPath(); lx.arc(c2x, cy, R2 + o, 0, -Math.min((sAt - lenS) / R2, thEnd), true); lx.stroke(); } }
    const p = pos(sAt), slid = !q.ok && sAt > lenS, scp = clamp(Rp * 0.3 / 4.4, 5, 16);
    // 力の矢印（車から中心へ）
    const arrow = (len, col, wd, lbl, side) => { const dx = cx - p[0], dy = cy - p[1], dd = Math.hypot(dx, dy) || 1, ux = dx / dd, uy = dy / dd, ox = -uy * side * 5, oy = ux * side * 5, x1 = p[0] + ox, y1 = p[1] + oy, x2 = x1 + ux * len, y2 = y1 + uy * len; lx.strokeStyle = col; lx.fillStyle = col; lx.lineWidth = wd; lx.beginPath(); lx.moveTo(x1, y1); lx.lineTo(x2, y2); lx.stroke(); lx.beginPath(); lx.moveTo(x2 + ux * 7, y2 + uy * 7); lx.lineTo(x2 - uy * 5, y2 + ux * 5); lx.lineTo(x2 + uy * 5, y2 - ux * 5); lx.closePath(); lx.fill(); };
    const aMax = Rp * 0.62, fr = q.need / q.fric;
    if (sAt >= lenS && sAt <= lenS + lenA + 1) { arrow(aMax / Math.max(1, fr), '#16a34a', 5, '', 1); arrow(aMax * fr / Math.max(1, fr), '#f59e0b', 3, '', -1); }
    lx.save(); lx.translate(p[0], p[1]); lx.rotate(p[2] + (slid ? -0.45 * Math.min(1, (sAt - lenS) / (R2 * 0.6)) : 0)); drawCar(lx, scp, slid ? 0.3 : (sAt > lenS && sAt < lenS + lenA ? 0.12 : 0), '#ef4444', false); lx.restore();
    // ラベル（上の帯：路面・速さ・結果／下の帯：矢印の色）
    lx.fillStyle = 'rgba(15,23,42,.9)'; lx.fillRect(A.x, A.y, A.w, hd); lx.fillRect(A.x, A.y + A.h - ft, A.w, ft);
    lx.textBaseline = 'middle'; lx.font = '800 12.5px sans-serif'; lx.textAlign = 'left';
    const t1 = q.sf.e + ' ' + q.sf.name + '・時速' + lab.v + 'km → ', t2 = q.ok ? '⭕ 曲がれる' : '❌ すべる';
    lx.fillStyle = '#fff'; lx.fillText(t1, A.x + 8, A.y + hd / 2 + 1); lx.fillStyle = q.ok ? '#86efac' : '#fca5a5'; lx.fillText(t2, A.x + 8 + lx.measureText(t1).width, A.y + hd / 2 + 1);
    lx.font = '700 11.5px sans-serif'; const fy = A.y + A.h - ft / 2 + 1;
    lx.fillStyle = '#4ade80'; lx.fillRect(A.x + 8, fy - 3, 16, 5); lx.fillStyle = '#fff'; lx.fillText('まさつの限界', A.x + 28, fy);
    lx.fillStyle = '#fbbf24'; lx.fillRect(A.x + 112, fy - 2, 16, 3); lx.fillStyle = '#fff'; lx.fillText('曲がるのにいる力', A.x + 132, fy);
    lx.restore();
    // --- 右（下）：グラフ
    lx.fillStyle = '#fff'; lx.fillRect(B.x, B.y, B.w, B.h);
    const gx0 = B.x + 44, gy0 = B.y + 30, gw = B.w - 58, gh = B.h - 66, RX = 120, VY = 140, X = r => gx0 + r / RX * gw, Y = v => gy0 + gh - v / VY * gh;
    lx.font = '800 12.5px sans-serif'; lx.fillStyle = '#0f172a'; lx.textAlign = 'left'; lx.textBaseline = 'top'; lx.fillText('すべらずに曲がれる速さの限界（線より上はすべる）', B.x + 8, B.y + 8, B.w - 14);
    lx.strokeStyle = '#e2e8f0'; lx.lineWidth = 1; lx.font = '600 10.5px sans-serif'; lx.fillStyle = '#475569';
    for (let v = 0; v <= VY; v += 20) { lx.beginPath(); lx.moveTo(gx0, Y(v)); lx.lineTo(gx0 + gw, Y(v)); lx.stroke(); lx.textAlign = 'right'; lx.textBaseline = 'middle'; lx.fillText(v, gx0 - 5, Y(v)); }
    for (let r = 0; r <= RX; r += 20) { lx.beginPath(); lx.moveTo(X(r), gy0); lx.lineTo(X(r), gy0 + gh); lx.stroke(); lx.textAlign = 'center'; lx.textBaseline = 'top'; lx.fillText(r, X(r), gy0 + gh + 5); }
    lx.textAlign = 'center'; lx.fillText('カーブの半径（m）', gx0 + gw / 2, gy0 + gh + 20); lx.save(); lx.translate(B.x + 11, gy0 + gh / 2); lx.rotate(-PI / 2); lx.textBaseline = 'middle'; lx.fillText('速さ（時速km）', 0, 0); lx.restore();
    lx.save(); lx.beginPath(); lx.rect(gx0, gy0, gw, gh); lx.clip();
    K.SURF.forEach((s, i) => {
      if (s.lo !== s.hi) { lx.fillStyle = s.col + '22'; lx.beginPath(); for (let r = 0; r <= RX; r += 2) lx.lineTo(X(r), Y(kmh(vmax(s.hi, r)))); for (let r = RX; r >= 0; r -= 2) lx.lineTo(X(r), Y(kmh(vmax(s.lo, r)))); lx.closePath(); lx.fill(); }
      lx.strokeStyle = s.col; lx.lineWidth = i === lab.surf ? 3.5 : 1.8; lx.globalAlpha = i === lab.surf ? 1 : 0.6; lx.beginPath(); for (let r = 0; r <= RX; r += 1) { const y = Y(kmh(vmax(s.mu, r))); if (r) lx.lineTo(X(r), y); else lx.moveTo(X(r), y); } lx.stroke(); lx.globalAlpha = 1;
    });
    lx.restore();
    K.SURF.forEach((s, i) => { lx.fillStyle = s.col; lx.font = (i === lab.surf ? '800' : '700') + ' 11px sans-serif'; lx.textAlign = 'right'; lx.textBaseline = 'bottom'; lx.fillText(s.e + 'μ=' + s.mut, gx0 + gw - 3, Math.max(gy0 + 12, Y(kmh(vmax(s.mu, RX))) - 4)); });
    const px = X(lab.r), py = Y(Math.min(lab.v, VY));
    lx.strokeStyle = '#64748b'; lx.setLineDash([4, 4]); lx.lineWidth = 1; lx.beginPath(); lx.moveTo(px, gy0 + gh); lx.lineTo(px, py); lx.lineTo(gx0, py); lx.stroke(); lx.setLineDash([]);
    lx.fillStyle = q.sf.col; lx.beginPath(); lx.arc(px, Y(q.vmKmh), 4, 0, 7); lx.fill();
    lx.fillStyle = q.ok ? '#16a34a' : '#dc2626'; lx.strokeStyle = '#fff'; lx.lineWidth = 2; lx.beginPath(); lx.arc(px, py, 7, 0, 7); lx.fill(); lx.stroke();
    lx.font = '800 11.5px sans-serif'; lx.textBaseline = 'middle'; const lt = (q.ok ? '⭕ ' : '❌ ') + '時速' + lab.v + 'km', lw = lx.measureText(lt).width, right = px + 12 + lw < gx0 + gw;
    lx.textAlign = right ? 'left' : 'right'; lx.fillStyle = q.ok ? '#166534' : '#991b1b'; lx.fillText(lt, right ? px + 11 : px - 11, clamp(py - 10, gy0 + 8, gy0 + gh - 8));
  }
  function labSet(o) { if (o) { if (o.r != null) lab.r = clamp(Math.round(+o.r), 10, 120); if (o.v != null) lab.v = clamp(Math.round(+o.v), 10, 140); if (o.m != null) lab.m = clamp(Math.round(+o.m / 10) * 10, 600, 1800); if (o.surf != null) lab.surf = clamp(+o.surf | 0, 0, K.SURF.length - 1); } $('lR').value = lab.r; $('lV').value = lab.v; $('lM').value = lab.m; lab.t = -1; lab.run = false; labUi(); labDraw(); }
  $('lR').addEventListener('input', e => labSet({ r: e.target.value })); $('lV').addEventListener('input', e => labSet({ v: e.target.value })); $('lM').addEventListener('input', e => labSet({ m: e.target.value }));
  $('lSurf').addEventListener('click', e => { const b = e.target.closest('button'); if (b) labSet({ surf: +b.dataset.s }); });
  $('lGo').addEventListener('click', () => { if (RM) { lab.t = 1; lab.run = false; labDraw(); } else { lab.t = 0; lab.run = true; } });
  $('lMax').addEventListener('click', () => labSet({ v: Math.floor(labCalc().vmKmh) }));

  // ---------- シェア ----------
  function shareText() {
    const b = st.best;
    return b.drift ? 'レーシングカーのドリフトで、ベスト' + b.drift + '点（最大の角度 ' + b.ang.toFixed(0) + '°）' + (b.lapT != null ? '・ベストラップ ' + b.lapT.toFixed(1) + '秒' : '') + '。うしろのタイヤをすべらせて曲がるシミュレーター（サーキットの話。公道ではまねしないでね）'
      : '半径' + lab.r + 'mのカーブは、' + K.SURF[lab.surf].name + 'なら時速' + labCalc().vmKmh.toFixed(0) + 'kmまですべらずに曲がれる。レーシングカーのドリフトで、まさつと遠心力をたしかめるシミュレーター';
  }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- はじめる ----------
  let lastT = 0;
  function loop(ts) {
    const dt = Math.min(0.05, lastT ? (ts - lastT) / 1000 : 0); lastT = ts;
    if (st.run) { tick(dt); draw(); }
    if (lab.run) { lab.t += dt / 2.6; if (lab.t >= 1) { lab.t = 1; lab.run = false; } labDraw(); }
    requestAnimationFrame(loop);
  }
  resetRun(); st.last = ''; labSet(); draw();
  window.addEventListener('resize', () => { draw(); labDraw(); });
  requestAnimationFrame(loop);

  // ---------- テスト用 ----------
  const r3 = v => Math.round(v * 1000) / 1000;
  // 円の上を一定の速さで走らせて、半径をたもてるかを車のモデルで確かめる（画面は変えない）
  function hold(o) {
    o = o || {}; const R = o.r || 30, sf = Object.assign({}, K.SURF[o.surf || 0]); if (o.mu != null) { sf.muk = sf.muk / sf.mu * o.mu; sf.mu = o.mu; }
    const v0 = o.v != null ? +o.v : 0.95 * vmax(sf.mu, R), sec = o.sec || 10, dt = 1 / 240, c = newCar();
    c.x = R; c.y = 0; c.psi = PI / 2; c.vx = v0; c.r = v0 / R; let maxDev = 0, thr = 0.1, t = 0, maxB = 0;
    for (; t < sec; t += dt) {
      const rho = Math.hypot(c.x, c.y), e = rho - R, tang = Math.atan2(c.y, c.x) + PI / 2, he = wrap(tang - c.psi), v = Math.hypot(c.vx, c.vy);
      const d = clamp(Math.atan(LW / R) + 0.12 * e + 1.2 * he + 0.8 * Math.atan2(c.vy, Math.max(c.vx, 2)), -K.DMAX, K.DMAX);
      thr = clamp(thr + (v0 - v) * 0.02, 0, 1);
      stepCar(c, { d, thr: clamp((v0 - v) * 2 + thr, 0, 1), brk: 0 }, sf, 1, dt);
      if (t > 1) { maxDev = Math.max(maxDev, Math.abs(e)); maxB = Math.max(maxB, Math.abs(deg(beta(c)))); }
      if (Math.abs(e) > 0.5 * R) break;
    }
    return { r: R, mu: sf.mu, v: r3(v0), vmax: r3(vmax(sf.mu, R)), ratio: r3(v0 / vmax(sf.mu, R)), maxDev: r3(maxDev), maxBetaDeg: r3(maxB), time: r3(t), held: maxDev < 1 && t >= sec - 0.01, endSpeed: r3(Math.hypot(c.vx, c.vy)) };
  }
  window.__t = {
    K, TR: { len: TR.len, n: N, corners: TR.corners, pt: i => Object.assign({}, P[((i % N) + N) % N]) },
    // すべらずに曲がれる速さの限界 m/s（＝√(μgr)）。o: {r, mu, g}
    vmax(o) { o = o || {}; return Math.sqrt((o.mu == null ? K.SURF[0].mu : +o.mu) * (o.g == null ? G : +o.g) * (+o.r || 0)); },
    vmaxKmh(o) { return this.vmax(o) * 3.6; },
    need(o) { return o.m * o.v * o.v / o.r; }, fric(o) { return o.mu * o.m * (o.g == null ? G : o.g); },
    tire(alphaDeg, fxRatio, surf) { const sf = K.SURF[surf || 0], q = tireF(alphaDeg * PI / 180, (fxRatio || 0) * sf.mu * K.FZR, K.FZR, sf, 1); return { fx: r3(q.fx / q.Fm), fy: r3(q.fy / q.Fm), use: r3(q.use) }; },
    hold,
    set(o) { o = o || {}; if (o.surf != null) setSurf(+o.surf); if (o.assist != null) st.assist = !!o.assist; if (o.view != null) st.view = +o.view; if (o.autoThr != null) st.autoThr = !!o.autoThr; if (o.pilot !== undefined) st.pilot = o.pilot; ui(); draw(); },
    input(o) { inp.ov = o ? { steer: +o.steer || 0, thr: +o.thr || 0, brk: +o.brk || 0 } : null; },
    start() { start(); }, pause() { pause(); }, reset() { resetRun(); draw(); },
    step(sec) { const was = st.run; st.run = true; const n = Math.max(1, Math.round(sec * 60)); for (let i = 0; i < n; i++) tick(1 / 60); st.run = was; draw(); return this.s; },
    // 自動運転で sec 秒ぶん進めて、結果を返す。o: {style:'grip'|'drift', surf, reset}
    auto(sec, o) {
      o = o || {}; if (o.surf != null) setSurf(+o.surf); if (o.reset !== false) { resetRun(); st.best = { drift: 0, lapPts: null, ang: 0, lapT: null, total: 0, n: 0 }; st.cnt = { off: 0, spin: 0, drifts: 0, reset: 0 }; }
      const was = st.run; st.pilot = o.style || 'grip'; st.run = true; let vm = 0, offT = 0; const n = Math.round((sec || 30) * 60);
      for (let i = 0; i < n; i++) { tick(1 / 60); vm = Math.max(vm, Math.hypot(st.c.vx, st.c.vy)); if (st.gf < 1) offT += 1 / 60; }
      st.run = was; st.pilot = null; ui(); draw();
      return { style: o.style || 'grip', surf: K.SURF[st.surf].k, sec: n / 60, dist: r3(st.dist), laps: st.lap.on ? st.lap.n - 1 : 0, bestLap: st.best.lapT == null ? null : r3(st.best.lapT), lapPtsBest: st.best.lapPts, drifts: st.cnt.drifts, driftTotal: st.best.total, bestDrift: st.best.drift, bestAngle: r3(st.best.ang), maxBetaDeg: r3(st.maxBeta), spins: st.cnt.spin, offs: st.cnt.off, resets: st.cnt.reset, offTrackSec: r3(offT), topKmh: r3(vm * 3.6) };
    },
    lab(o) { labSet(o); const q = labCalc(); return { r: lab.r, v: lab.v, m: lab.m, surf: q.sf.k, mu: q.sf.mu, vmax: q.vm, vmaxKmh: q.vmKmh, need: q.need, fric: q.fric, ok: q.ok }; },
    labGo(t) { lab.t = t == null ? 1 : t; lab.run = false; labDraw(); },
    get s() { const c = st.c; return { run: st.run, surf: K.SURF[st.surf].k, view: st.view, assist: st.assist, autoThr: st.autoThr, pilot: st.pilot, snd: st.snd, x: r3(c.x), y: r3(c.y), psiDeg: r3(deg(c.psi)), kmh: r3(kmh(Math.hypot(c.vx, c.vy))), betaDeg: r3(deg(beta(c))), yawRate: r3(c.r), frontUse: r3(c.fu), rearUse: r3(c.ru), near: { i: st.near.i, d: r3(st.near.d) }, onTrack: st.gf === 1, lap: Object.assign({}, st.lap), drift: Object.assign({}, st.dr), best: Object.assign({}, st.best), cnt: Object.assign({}, st.cnt), smoke: PT.length, reducedMotion: RM, hud: $('drHud').textContent, stat: $('drStat').textContent, share: shareText() }; },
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
    link = lambda r: re.sub(r"https?://[^\s<）]+", lambda m: f'<a href="{m.group(0)}" target="_blank" rel="noopener">{m.group(0)}</a>', r)
    refs = "".join(f"<li>{link(r)}</li>" for r in REFS)
    js = JS.replace("__CONST__", json.dumps(K, ensure_ascii=False))
    body = BODY.replace("__SAFE__", esc(SAFE)).replace('id="lM" min="600" max="1800" step="10" value="1180"', f'id="lM" min="600" max="1800" step="10" value="{M:.0f}"')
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
    <p class="dr-note" style="font-weight:400">{esc(NOTE)}</p>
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
    print(f"  コース {T_LEN:.1f}m（閉じのずれ {T_ERR:.2e}m）  雪μ {MU_SNOW}/{MU_SNOW_LO}  FMAX {K['FMAX']:.0f}N  半径30mの限界 " + " / ".join(f"{v:.1f}" for v in V30) + " km/h")
