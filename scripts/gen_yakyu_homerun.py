# -*- coding: utf-8 -*-
"""ホームランのしくみ 打撃シミュレーター（2026-12-15・リクエスト「リアルな野球のホームランゲーム」「野球ゲーム作って」ほか）
   sims/yakyu-homerun/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_yakyu_homerun.py
   ピッチャーの球をタップで打つ。タイミング（早い→引っぱり／おそい→流し）と、ボールのどこをたたくか（下→打ち上げ／上→ゴロ）で
   打球速度・打球角度・左右の向き・回転が決まり、重力＋空気の抵抗＋回転の揚力で飛ぶ。上から見た図・横から見た図・実験モード・バレルゾーン図。
   数字はこのファイルの定数 K（出どころは REFS）から計算して、本文と JS の両方に入れる。実在の選手・球団・球場は出さない。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "yakyu-homerun"
NAME = "ホームランのしくみ 打撃シミュレーター"
CAT = "あそぶ・実験"
TITLE = "ホームランのしくみ 打撃シミュレーター｜当てる角度とタイミングで打球はどこへ飛ぶ？野球ゲームでたしかめる｜シミュラボ"
DESC = ("ピッチャーの球をタップで打つ、無料の野球ゲーム型シミュレーター。ふるタイミングとボールのどこをたたくかで、"
        "打球速度・打球角度・飛ぶ方向が決まります。重力・空気の抵抗・回転の力を計算して、飛距離と滞空時間、"
        "いちばん飛ぶ角度、バレルゾーンまで図でたしかめられます。")
OG_T = "ホームランのしくみ\n打撃シミュレーター"
OG_D = "早くふると引っぱり、おそいと流し打ち。ボールの下をたたくと打ち上げ。何度がいちばん飛ぶ？ 10球勝負のホームラン競争つき。"
H1 = "ホームランのしくみ<br>打撃シミュレーター"
LEAD = ("ピッチャーが投げた球を、タップで打ちます。ふるタイミングが早いか、おそいか。ボールの下をたたくか、上をたたくか。"
        "それだけで、打球の飛ぶ方向と高さは大きく変わります。打ちながら、ホームランになるしくみをたしかめましょう。")
REQ1 = "リアルな野球のホームランゲーム"
REQ1_WHY = "どういう角度で当てたらどこに飛ぶとかタイミングがこうだとこっちに飛ぶかなどをわかりやすく知りたいから"
NOTE = (f"💌 このシミュレーターは、リクエスト「{REQ1}」（理由：「{REQ1_WHY}」）にこたえて作りました。"
        "「野球ゲーム作って」「本物の野球選手の名前打ち方まで似せた野球ゲーム作って」というリクエストにも、このページでこたえています。"
        "実在の選手の名前や打ち方はまねできないので、オリジナルの選手で作りました。"
        "球場の広さ・ボールの大きさは野球の規則、空気から受ける力は野球ボールの研究の数字を使っています。"
        "守備の動きや選手のタイプなどは、このページで決めた「設定（めやす）」です（くわしくは下の解説と参考資料）。")

# ---------- 定数（出どころは REFS。本文の数字と JS の数字は、ここから計算して入れる） ----------
OZ, IN, FT, MPH = 0.028349523125, 0.0254, 0.3048, 0.44704
K = dict(
    M=round(5.125 * OZ, 5),                    # ボールの重さ kg（規則 5〜5¼オンスのまん中）
    R=round(9.125 * IN / (2 * math.pi), 5),    # ボールの半径 m（規則 周囲9〜9¼インチのまん中から）
    RBAT=round(2.61 * IN / 2, 5),              # バットのいちばん太い所の半径 m（規則 直径2.61インチ以下）
    BASE=round(90 * FT, 3),                    # 塁間 90フィート
    PD=round(60.5 * FT, 4),                    # 投手板〜本塁 60フィート6インチ
    FL=round(320 * FT, 3),                     # 両翼 320フィート（のぞましい広さ）
    FC=round(400 * FT, 2),                     # 中堅 400フィート（同）
    SKIN=round(95 * FT, 3),                    # 内野の土の外がわ（投手板から95フィート）
    CD=0.326,                                  # 抗力係数（Kagan & Nathan 2017 がホームランの実測に合わせた値）
    EA=0.214,                                  # バットとボールの衝突効率（Nathan ほか 2011：加工していない木のバットの実測）
    CY=round(2 * FT, 4),                       # 打つ点：本塁の後ろの角から2フィート前（Kagan & Nathan 2017 のおき方）
    H0=round(3.5 * FT, 4),                     # 実験モードで打つ高さ 3.5フィート（同）
    RHO=1.2,                                   # 空気の密度 kg/m³（気温20℃くらいの標準的な値）
    G=9.80665,                                 # 標準重力加速度 m/s²
    # ↓ ここから下は、このページの設定（めやす）。実測の数字ではない
    SMAX=0.5,                                  # 揚力係数の式を使う上限（Nathan 2008：S が0.5より上では、実験の値は式より小さい）
    RSW=round(28 * IN, 4),                     # バットが回る中心から、しん（先から6インチ）までの長さ。34インチのバットがグリップのはしを中心に回るとした
    FH=3.0, STD=26.0, STSL=0.5,                # フェンスの高さ、スタンドのおく行き・かたむき
    PEXT=1.8, PREL=1.8,                        # ボールをはなす位置（投手板より1.8m前・高さ1.8m）
    BMAX=50,                                   # バットの向きがこれより大きくずれたら空振り
    FARM=1.0, FSPD=7.0, FREACT=0.5,            # 守る人：手のとどく長さ・走る速さ・動き出すまでの時間（フライ）
    GARM=0.8, GSPD=4.5, GREACT=0.5, GROLL=0.7, FJUMP=2.6,   # 同（ゴロ）・転がる速さの割合・とびついてとどく高さ
    SLOW=[8, 5, 3, 1], WIND=1.0, SWT=0.2,      # 見え方（何倍ゆっくり）・投げるまでの時間・ふり始めから当たるまで（画面の時間）
)
G = K["G"]
AREA = math.pi * K["R"] ** 2
KA = K["RHO"] * AREA / (2 * K["M"])
RPM = 2 * math.pi / 60
LIM = K["R"] + K["RBAT"]

# このページだけのオリジナル選手（名前・すがた・数字はすべて創作。実在の選手とは関係ありません）
CHARS = [
    dict(k="sorata", n="ドカン・ソラタ", t="フライを上げるタイプ", hand=1, mph=74, att=14, aim=2.2, late=0, col="#ef4444", d="バットを下から上へふり上げる。当たれば大きい。"),
    dict(k="raina", n="ビシット・ライナ", t="ライナーのタイプ", hand=1, mph=70, att=7, aim=1.2, late=0, col="#3b82f6", d="バットを水平に近くふる。低くて速い打球が多い。"),
    dict(k="osomi", n="ユルリ・オソミ", t="ふり遅れ気味のタイプ（左打ち）", hand=-1, mph=67, att=10, aim=1.8, late=4, col="#22c55e", d="バットが出てくるのが少しおそい。流し打ちになりやすい。"),
    dict(k="korosuke", n="コツン・コロスケ", t="ゴロを転がすタイプ", hand=1, mph=63, att=-3, aim=-0.4, late=0, col="#f59e0b", d="上からたたく。内野の間をぬくゴロをねらう。"),
]
# 球種（速さと回転は、このページの設定）
PITCH = [
    dict(k="fast", n="ストレート", kmh=145, spin=2200),
    dict(k="change", n="おそい球", kmh=122, spin=1500),
    dict(k="curve", n="カーブ", kmh=112, spin=-2300),
    dict(k="lob", n="山なりの球", kmh=85, spin=0),
]
# 守る人の位置（向き°・本塁からのきょりm。このページの設定）
_FP = [("一塁手", 33, 27), ("二塁手", 13, 41), ("遊撃手", -13, 41), ("三塁手", -33, 27), ("左翼手", -26, 84), ("中堅手", 0, 94), ("右翼手", 26, 84)]
FIELD = [dict(n=n, x=round(r * math.sin(math.radians(a)), 2), y=round(r * math.cos(math.radians(a)), 2)) for n, a, r in _FP]
# バレルの定義（MLB Statcast）：打球速度 mph → 角度の下限・上限。98・99・100・116 が公式に書かれている数字
BARREL = [[98, 26, 30], [99, 25, 31], [100, 24, 33], [116, 8, 50]]


def cl(S):
    S = min(S, K["SMAX"])   # S が大きい所は、研究でも式より小さくなるので頭打ちにする（このページの近似）
    return 1.5 * S if S < 0.1 else 0.09 + 0.6 * S


def fence_r(phi): return K["FL"] + (K["FC"] - K["FL"]) * math.cos(2 * min(abs(phi), math.pi / 4))


def _acc(v, w, air, lift):
    if not air: return (0.0, 0.0, -G)
    s = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2)
    if s < 1e-9: return (0.0, 0.0, -G)
    kd = KA * K["CD"] * s
    ax, ay, az = -kd * v[0], -kd * v[1], -G - kd * v[2]
    if lift:
        cx, cy, cz = w[1] * v[2] - w[2] * v[1], w[2] * v[0] - w[0] * v[2], w[0] * v[1] - w[1] * v[0]
        cm = math.sqrt(cx * cx + cy * cy + cz * cz)
        if cm > 1e-9:
            kl = KA * cl(K["R"] * math.sqrt(w[0] ** 2 + w[1] ** 2 + w[2] ** 2) / s) * s * s / cm
            ax += kl * cx; ay += kl * cy; az += kl * cz
    return (ax, ay, az)


def _rk4(p, v, w, air, lift, h):
    a1 = _acc(v, w, air, lift)
    a2 = _acc([v[i] + a1[i] * h / 2 for i in range(3)], w, air, lift)
    a3 = _acc([v[i] + a2[i] * h / 2 for i in range(3)], w, air, lift)
    a4 = _acc([v[i] + a3[i] * h for i in range(3)], w, air, lift)
    for i in range(3):
        nv = v[i] + (a1[i] + 2 * a2[i] + 2 * a3[i] + a4[i]) * h / 6
        p[i] += (v[i] + nv) / 2 * h; v[i] = nv


def fly(v, ang, dir=0.0, spin=1800.0, w=None, h0=None, y0=0.0, air=True, lift=True, open=False):
    """JS の flight と同じ計算（RK4・1/500秒きざみ）。v は秒速m、spin は毎分のバックスピン"""
    e, d = math.radians(ang), math.radians(dir)
    p = [0.0, y0, K["H0"] if h0 is None else h0]
    vel = [v * math.cos(e) * math.sin(d), v * math.cos(e) * math.cos(d), v * math.sin(e)]
    if w is None: w = [spin * RPM * math.cos(d), -spin * RPM * math.sin(d), 0.0]
    lift = air and lift
    h, t, apex, fence, wall = 0.002, 0.0, p[2], None, False
    r0 = math.hypot(p[0], p[1])
    while True:
        q = p[:]
        _rk4(p, vel, w, air, lift, h); t += h
        r1 = math.hypot(p[0], p[1])
        if fence is None and p[1] > 0:
            ph = math.atan2(p[0], p[1]); rf = fence_r(ph)
            if r1 >= rf:
                f = max(0.0, min(1.0, (rf - r0) / ((r1 - r0) or 1)))
                fence = dict(t=t - h + h * f, z=q[2] + (p[2] - q[2]) * f, phi=ph, fair=abs(ph) <= math.pi / 4)
                if not open and fence["fair"] and 0 < fence["z"] <= K["FH"]:   # open＝フェンスに当たっても止めない（表・グラフ用）
                    p = [q[i] + (p[i] - q[i]) * f for i in range(3)]; t = fence["t"]; wall = True; break
        apex = max(apex, p[2])
        if p[2] <= 0 and vel[2] < 0:
            f = q[2] / ((q[2] - p[2]) or 1)
            p = [q[i] + (p[i] - q[i]) * f for i in range(3)]; t -= h * (1 - f); break
        if t > 15: break
        r0 = r1
    res = "in"
    if fence: res = ("fence" if wall else "hr") if fence["fair"] else "foul"
    elif p[1] <= 0 or abs(math.atan2(p[0], p[1])) > math.pi / 4: res = "foul"
    return dict(dist=math.hypot(p[0], p[1]), T=t, apex=apex, x=p[0], y=p[1], fence=fence, res=res,
                vEnd=math.sqrt(vel[0] ** 2 + vel[1] ** 2 + vel[2] ** 2))


def pitch(pt, zt=0.9):
    """球を、打つ点（本塁の前 CY）で高さ zt を通るように投げる。着くまでの時間・着いたときの速さ・落ちてくる角度"""
    v0 = pt["kmh"] / 3.6; w = [-pt["spin"] * RPM, 0.0, 0.0]; y0 = K["PD"] - K["PEXT"]

    def run(a):
        p = [0.0, y0, K["PREL"]]; v = [0.0, -v0 * math.cos(a), v0 * math.sin(a)]; t = 0.0
        while p[1] > K["CY"] and t < 3:
            q1, q2 = p[1], p[2]
            _rk4(p, v, w, True, True, 0.002); t += 0.002
            if p[1] <= K["CY"]:
                f = (q1 - K["CY"]) / (q1 - p[1]); p[2] = q2 + (p[2] - q2) * f; p[1] = K["CY"]; t -= 0.002 * (1 - f)
            if p[2] < 0: break
        return dict(T=t, z=p[2], vp=math.hypot(v[1], v[2]), desc=math.degrees(math.atan2(-v[2], -v[1])))
    lo, hi = math.radians(-12), math.radians(20)
    for _ in range(40):
        mid = (lo + hi) / 2
        if run(mid)["z"] < zt: lo = mid
        else: hi = mid
    r = run(hi); r["v0"] = v0; return r


def contact(vp, desc, mph, att, E, beta, hand=1):
    """バットとボールの衝突。E：ボールの中心より何m下をたたくか（＋で下）。beta：バットの向きのずれ°（＋で早い）"""
    if abs(E) >= LIM * 0.98 or abs(beta) > K["BMAX"]: return None
    b, psi, al, de, vb = math.radians(beta), math.asin(E / LIM), math.radians(att), math.radians(desc), mph * MPH
    nh = (-math.sin(b), math.cos(b))
    n = (math.cos(psi) * nh[0], math.cos(psi) * nh[1], math.sin(psi))
    vbat = (vb * math.cos(al) * nh[0], vb * math.cos(al) * nh[1], vb * math.sin(al))
    vball = (0.0, -vp * math.cos(de), -vp * math.sin(de))
    dot = lambda a, c: sum(i * j for i, j in zip(a, c))
    pn, bn = -dot(vball, n), dot(vbat, n)
    on = K["EA"] * pn + (1 + K["EA"]) * bn
    if pn + bn <= 0 or on <= 0: return None
    u = [vball[i] - vbat[i] for i in range(3)]; un = dot(u, n); ut = [u[i] - un * n[i] for i in range(3)]
    vo = [on * n[i] + vball[i] + pn * n[i] - (2 / 7) * ut[i] for i in range(3)]
    c = 5 / (7 * K["R"])
    w = [c * (n[1] * ut[2] - n[2] * ut[1]), c * (n[2] * ut[0] - n[0] * ut[2]), c * (n[0] * ut[1] - n[1] * ut[0])]
    if hand < 0: vo[0] = -vo[0]; w[1] = -w[1]; w[2] = -w[2]
    v = math.sqrt(dot(vo, vo))
    return dict(v=v, ang=math.degrees(math.asin(vo[2] / v)), dir=math.degrees(math.atan2(vo[0], vo[1])), w=w, rpm=math.sqrt(dot(w, w)) / RPM)


def swing(timing_ms=0.0, height_cm=None, ch=None, pt=None, zt=0.9):
    ch = ch or CHARS[1]; pt = pt or PITCH[0]
    if height_cm is None: height_cm = ch["aim"]
    P = pitch(pt, zt)
    beta = -math.degrees(ch["mph"] * MPH / K["RSW"] * timing_ms / 1000)
    c = contact(P["vp"], P["desc"], ch["mph"], ch["att"], height_cm / 100, beta, ch["hand"])
    if c is None: return None
    c["beta"] = beta; c["F"] = fly(c["v"], c["ang"], c["dir"], w=c["w"], h0=zt, y0=K["CY"]); return c


def kmh(v): return v * 3.6
def barrel(mph):
    if mph < BARREL[0][0]: return None
    if mph >= BARREL[-1][0]: return BARREL[-1][1], BARREL[-1][2]
    for a, b in zip(BARREL, BARREL[1:]):
        if a[0] <= mph <= b[0]:
            f = (mph - a[0]) / (b[0] - a[0]); return a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f


def best_angle(v, spin=1800.0, air=True, lift=True, h0=None):
    b = max(((fly(v, a / 2, spin=spin, air=air, lift=lift, h0=h0, open=True)["dist"], a / 2) for a in range(10, 121)))
    return b[1], b[0]


# ---------- 本文に入れる数字 ----------
V100 = 100 * MPH                       # 時速100マイル
B_AIR = best_angle(V100)               # 空気あり・毎分1800回転
B_NOSPIN = best_angle(V100, spin=0)    # 空気あり・回転なし
B_VAC = best_angle(V100, air=False)    # 空気なし
R_VAC45 = fly(V100, 45, air=False, h0=0)
R_ROD = fly(107.3 * MPH, 26.1, spin=1860, h0=3.5 * FT, y0=2 * FT)          # Kagan & Nathan 2017 の例（実測 470.5フィート）
R_ROD_VAC = fly(107.3 * MPH, 26.1, air=False, h0=3.5 * FT, y0=2 * FT)
BBS = (K["EA"] * 90 + (1 + K["EA"]) * 70)                                   # 投球90マイル・バット70マイルの打球速度（マイル）
P_FAST = pitch(PITCH[0])
OMEGA = CHARS[1]["mph"] * MPH / K["RSW"]                                    # バットの回る速さ rad/s
DEG_BAT_MS = math.degrees(OMEGA) / 1000                                     # 1ミリ秒でバットが回る角度
S0, S1 = swing(0, ch=CHARS[1]), swing(-1, ch=CHARS[1])
DEG_DIR_MS = abs(S1["dir"] - S0["dir"])                                     # 1ミリ秒で打球の向きが変わる角度
FAIR_MS = 45 / DEG_DIR_MS
E_KIN = 0.5 * K["M"] * V100 ** 2
F_W = K["M"] * G
F_DRAG = 0.5 * K["RHO"] * AREA * K["CD"] * V100 ** 2
S1800 = K["R"] * 1800 * RPM / V100
F_LIFT = 0.5 * K["RHO"] * AREA * cl(S1800) * V100 ** 2


def angle_table():
    rows = ""
    for a in (10, 15, 20, 25, 30, 35, 40, 45, 50, 60):
        r1, r2, r3 = fly(V100, a, open=True), fly(V100, a, spin=0, open=True), fly(V100, a, air=False, open=True)
        rows += (f"<tr><td><b>{a}°</b></td><td><b>{r1['dist']:.1f}m</b></td><td>{r1['T']:.1f}秒</td><td>{r1['apex']:.1f}m</td>"
                 f"<td>{r2['dist']:.1f}m</td><td>{r3['dist']:.1f}m</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>打球角度</th><th>飛距離<br>（空気あり・回転あり）</th><th>滞空時間</th><th>最高の高さ</th>'
            '<th>飛距離<br>（空気あり・回転なし）</th><th>飛距離<br>（空気なし）</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def speed_table():
    rows = ""
    for kv in (130, 140, 150, 160, 170, 180, 190):
        r = fly(kv / 3.6, 28, open=True)
        c = "こえる" if r["dist"] > K["FC"] + 3 else "とどかない"
        l = "こえる" if r["dist"] > K["FL"] + 3 else "とどかない"
        rows += f"<tr><td><b>時速{kv}km</b></td><td><b>{r['dist']:.1f}m</b></td><td>{r['T']:.1f}秒</td><td>{r['apex']:.1f}m</td><td>{l}</td><td>{c}</td></tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>打球速度</th><th>飛距離</th><th>滞空時間</th><th>最高の高さ</th>'
            f'<th>両翼（{K["FL"]:.1f}m）</th><th>中堅（{K["FC"]:.1f}m）</th></tr></thead><tbody>{rows}</tbody></table></div>')


def timing_table():
    rows = ""
    for ms in (-12, -8, -4, -2, 0, 2, 4, 8, 12):
        s = swing(ms, ch=CHARS[1])
        lab = "ぴったり" if ms == 0 else (f"{abs(ms) / 1000:.3f}秒 早い" if ms < 0 else f"{ms / 1000:.3f}秒 おそい")
        if s is None: rows += f"<tr><td><b>{lab}</b></td><td colspan='3'>空振り</td></tr>"; continue
        side = "まっすぐ（センター方向）" if abs(s["dir"]) < 0.5 else (f"レフト方向へ {abs(s['dir']):.0f}°" if s["dir"] < 0 else f"ライト方向へ {abs(s['dir']):.0f}°")
        fair = "フェア" if abs(s["dir"]) <= 45 else "ファウル"
        rows += f"<tr><td><b>{lab}</b></td><td>{abs(s['beta']):.0f}°</td><td><b>{side}</b></td><td>{fair}</td></tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>タイミングのずれ<br>（本当の時間）</th><th>バットの向きのずれ</th><th>打球の向き（右打ち）</th><th>フェア／ファウル</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def height_table():
    rows = ""
    for cm in (-2, -1, 0, 1, 2, 3, 4, 5):
        s = swing(0, cm, ch=CHARS[1])
        lab = "ボールの中心" if cm == 0 else (f"中心より{cm}cm下" if cm > 0 else f"中心より{-cm}cm上")
        if s is None: rows += f"<tr><td><b>{lab}</b></td><td colspan='4'>空振り</td></tr>"; continue
        kind = "ゴロ" if s["ang"] < 10 else "ライナー" if s["ang"] <= 25 else "フライ" if s["ang"] <= 50 else "ポップフライ"
        rows += (f"<tr><td><b>{lab}</b></td><td><b>{s['ang']:.0f}°</b></td><td>時速{kmh(s['v']):.0f}km</td><td>{kind}</td>"
                 f"<td>{s['F']['dist']:.0f}m</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>バットのしんが当たる高さ</th><th>打球角度</th><th>打球速度</th><th>打球の種類</th><th>飛距離</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def barrel_table():
    rows = ""
    for m in (98, 99, 100, 104, 108, 112, 116):
        lo, hi = barrel(m); src = "公式の数字" if m in (98, 99, 100, 116) else "間を直線でつないだめやす"
        rows += f"<tr><td><b>時速{m}マイル（約{m * MPH * 3.6:.0f}km）</b></td><td><b>{lo:.0f}°〜{hi:.0f}°</b></td><td>{src}</td></tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>打球速度</th><th>バレルになる打球角度</th><th>数字の出どころ</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def pitch_table():
    rows = ""
    for pt in PITCH:
        p = pitch(pt)
        rows += (f"<tr><td><b>{pt['n']}</b></td><td>時速{pt['kmh']}km</td><td>時速{kmh(p['vp']):.0f}km</td><td><b>{p['T']:.2f}秒</b></td>"
                 f"<td>{p['desc']:.0f}°</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>球種</th><th>投げた直後の速さ</th><th>打つ点での速さ</th><th>とどくまでの時間</th><th>落ちてくる角度</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def char_table():
    rows = ""
    for c in CHARS:
        s = swing(c["late"], ch=c)
        side = "センター方向" if abs(s["dir"]) < 3 else (f"レフト方向へ{abs(s['dir']):.0f}°" if s["dir"] < 0 else f"ライト方向へ{abs(s['dir']):.0f}°")
        rows += (f"<tr><td><b>{c['n']}</b><br>{c['t']}</td><td>時速{c['mph'] * MPH * 3.6:.0f}km</td><td>{c['att']:+d}°</td>"
                 f"<td>{'中心より%.1fcm下' % c['aim'] if c['aim'] >= 0 else '中心より%.1fcm上' % -c['aim']}</td>"
                 f"<td>時速{kmh(s['v']):.0f}km・{s['ang']:.0f}°・{side}</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>選手（オリジナル）</th><th>バットの速さ</th><th>バットをふる角度<br>（＋はふり上げ）</th><th>ねらう高さ</th>'
            '<th>輪のとおりにふったときの打球<br>（ストレート）</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def const_table():
    rows = [
        ("ボールの重さ", f"{K['M'] * 1000:.1f}g", "規則の5〜5¼オンス（約141.7〜148.8g）のまん中"),
        ("ボールの直径", f"{K['R'] * 200:.2f}cm（周囲 約{2 * math.pi * K['R'] * 100:.1f}cm）", "規則の周囲9〜9¼インチ（約22.9〜23.5cm）のまん中"),
        ("バットの太さ", f"直径{K['RBAT'] * 200:.2f}cm", "規則の上限（2.61インチ）"),
        ("投手板から本塁まで", f"{K['PD']:.2f}m", "規則（60フィート6インチ）"),
        ("塁と塁のあいだ", f"{K['BASE']:.2f}m", "規則（90フィート）"),
        ("両翼（ファウルラインぞい）", f"{K['FL']:.2f}m", "規則でのぞましいとされる広さ（320フィート以上）"),
        ("中堅（センター）", f"{K['FC']:.2f}m", "同（400フィート以上）"),
        ("抗力係数 Cd", f"{K['CD']}", "研究者がホームランの実測に合わせて決めた値"),
        ("揚力係数 CL", "1.5×S（S＜0.1）、0.09＋0.6×S（S＞0.1）", "研究の式。S＝ボールの表面が回る速さ÷進む速さ。S が0.5より上は、0.5の時の値で頭打ちにした（このページの近似）"),
        ("バットとボールの衝突効率", f"{K['EA']}", "加工していない木のバットの実測"),
        ("空気の密度", f"{K['RHO']}kg/m³", "気温20℃くらいの標準的な値"),
        ("重力加速度", f"{K['G']}m/s²", "標準の値"),
        ("フェンスの高さ", f"{K['FH']:.0f}m", "このページの設定（めやす）"),
    ]
    body = "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return ('<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>使った数字</th><th>出どころ</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>')


FAQ = [
    ("ホームランは、何度の角度で打つといちばん飛びますか？",
     f"空気がなければ45°がいちばん飛びます。でも本当は空気の抵抗があるので、もっと低い角度がいちばん飛びます。"
     f"このシミュレーターで、時速{kmh(V100):.0f}km（100マイル）・毎分1800回転のバックスピンの打球を計算すると、いちばん飛ぶのは約{B_AIR[0]:.0f}°（{B_AIR[1]:.0f}m）でした。"
     f"回転がないと約{B_NOSPIN[0]:.0f}°、空気がないと{B_VAC[0]:.0f}°です。"),
    ("早くふると、打球はどちらに飛びますか？",
     "ふるのが早いと、バットが回りすぎた向きで当たるので、打球は「引っぱり方向」（右打ちならレフト、左打ちならライト）に飛びます。"
     "ふるのがおそいと、バットがまだ回りきっていないので「流し方向」（右打ちならライト）に飛びます。"
     f"このシミュレーターの計算では、タイミングが1000分の1秒ずれるだけで、打球の向きは約{DEG_DIR_MS:.0f}°変わります。"),
    ("ボールのどこをたたくと、打球は上がりますか？",
     "ボールの中心より少し下をたたくと、打球は上に飛び出し、バックスピン（下から上への回転）がかかります。中心より上をたたくと、ゴロになります。"
     f"このシミュレーターでは、中心より2cm下で約{swing(0, 2, ch=CHARS[1])['ang']:.0f}°、3cm下で約{swing(0, 3, ch=CHARS[1])['ang']:.0f}°の打球になります（ライナーのタイプの選手・ストレートの場合）。"),
    ("バレルゾーンとは何ですか？",
     "大リーグの計測システム Statcast（スタットキャスト）で使われている言葉で、長打になりやすい「打球速度と打球角度の組み合わせ」のことです。"
     "打球速度が時速98マイル（約158km）以上で、そのとき角度が26〜30°ならバレルです。打球が速くなるほど角度のはんいは広がり、時速116マイル（約187km）では8〜50°になります。"),
    ("球場の広さは決まっているのですか？",
     f"野球の規則では、本塁からフェンスまで250フィート（約76m）以上が必要で、両翼は320フィート（約{K['FL']:.1f}m）以上、中堅は400フィート（約{K['FC']:.1f}m）以上がのぞましいとされています。"
     "このシミュレーターの球場は、この「のぞましい広さ」ちょうどで作った架空の球場です。実在の球場ではありません。"),
    ("実在の選手は出てきますか？",
     "出てきません。実在の選手の名前・顔・打ち方・球団の名前やユニフォームは使えないので、このページだけのオリジナルの選手を4人用意しました。"
     "フライを上げるタイプ、ライナーのタイプ、ふり遅れ気味のタイプ、ゴロを転がすタイプがいます。バットの速さなどの数字は、このページで決めた設定です。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "飛んでいる打球は、重力・空気の抵抗・回転の揚力を、野球ボールの研究の数字で計算しています。研究で紹介された実際のホームラン（飛距離470.5フィート＝143.4m）と同じ条件で計算すると"
     f"{R_ROD['dist']:.1f}mで、差は約{abs(R_ROD['dist'] - 470.5 * FT) / (470.5 * FT) * 100:.0f}％でした。"
     "いっぽう、バットとボールの当たり方は、かなり単純にした計算です。風、地面でのバウンド、守る人の動きは、くわしくは計算していません。めやすとして楽しんでください。"),
]
REL = [("yakyu-kyusoku", "⚾", "球速→反応時間シミュレーター"), ("soccer-free-kick", "⚽", "曲がるフリーキック シミュレーター"),
       ("zenkoku-yuushou", "🏆", "全国大会で優勝するには何勝？"), ("houbutsu-undou", "🎯", "放物運動のシミュレーター"),
       ("hansha-shinkei", "⚡", "反射神経テスト"), ("coaster-energy", "🎢", "ジェットコースターで学ぶエネルギー")]

QUIZ = [
    ("問1　右打ちの選手が、ふるのが早すぎた。打球はどちらに飛ぶ？",
     "<b>レフト方向（引っぱり方向）</b>。バットが回りすぎた向きでボールに当たるからです。早すぎるとレフトがわのファウルになります。"),
    ("問2　空気の抵抗があるとき、いちばん遠くまで飛ぶ角度は、45°より高い？低い？",
     f"<b>低い</b>。このシミュレーターでは、時速{kmh(V100):.0f}km・毎分1800回転の打球で約{B_AIR[0]:.0f}°でした。空気の抵抗は、長く飛んでいるほどたくさんはたらくので、低めの角度のほうが遠くまでとどきます。"),
    ("問3　ボールの中心より下をたたくと、ボールにはどんな回転がかかる？",
     "<b>バックスピン</b>（ボールの上がわが、打った人のほうへもどる向きの回転）。バックスピンのボールは空気から上向きの力（揚力）を受けるので、落ちにくくなります。"),
    (f"問4　時速{kmh(V100):.0f}kmの打球の速さを、秒速になおすと約何m？",
     f"<b>約{V100:.0f}m</b>（{kmh(V100):.0f}÷3.6）。1秒で{V100:.0f}m進む速さです。重さ{K['M'] * 1000:.0f}gのボールがこの速さで飛ぶと、運動エネルギーは約{E_KIN:.0f}J（ジュール）になります。"),
    ("問5　打球速度が時速98マイル（約158km）のとき、バレルになる角度は何度から何度？",
     "<b>26°から30°</b>。打球が速くなるほど、このはんいは広がります。"),
]

ARTICLE = f"""
<h2>このシミュレーターのしくみ・あそび方</h2>
<ol>
<li>大きな画面（または「投げてもらう」ボタン）を<b>タップ</b>すると、ピッチャーが投げます。もう一度<b>タップでスイング</b>です。パソコンではスペースキーでも打てます。</li>
<li>打つ場所のまわりの<b>黄色い輪</b>が小さくなって、白い輪と重なった時にタップすると、ちょうどよいタイミングです。早いと引っぱり方向、おそいと流し方向に飛びます。</li>
<li>「ボールのどこをたたく？」のスライダーで、バットのしんを当てる高さを決めます。<b>下をたたくと打ち上げ、上をたたくとゴロ</b>になります。</li>
<li>打ったあと、<b>飛距離・打球速度・打球角度・滞空時間</b>が出ます。上から見た図と横から見た図に、打球の線が残ります。</li>
<li>「🏆 ホームラン競争」は10球勝負。ベスト記録は、この端末に保存されます。</li>
<li>下の「スイング実験」「打球実験」では、タイミングや角度を自分で決めて、何度でもためせます。</li>
</ol>
<p>球はとても速いので、ピッチャーが投げてからとどくまでを、スロー（「ふつう」では本当の{K['SLOW'][1]}倍の時間）で見せています。「本物の速さ」にすると、スローなしになります。打ったあとに出る「タイミングのずれ」は、本当の時間になおした数字です。バットの絵はゆっくり動きますが、打球の計算には本当のバットの速さを使っています。</p>

<h2>タイミングで、飛ぶ方向が決まる</h2>
<p>バットは、打つ人の体を中心に、円をえがくように回ります。ボールがとどく時に、バットがピッチャーに対してまっすぐ（正面）を向いていれば、打球はセンター方向に飛びます。</p>
<ul>
<li><b>ふるのが早い</b>：バットが回りすぎている → 打球は<b>引っぱり方向</b>（右打ちならレフト、左打ちならライト）</li>
<li><b>ふるのがおそい</b>：バットがまだ回りきっていない → 打球は<b>流し方向</b>（右打ちならライト、左打ちならレフト）</li>
</ul>
<p>では、どのくらいずれると、どのくらい向きが変わるのでしょう。次の前提で計算しました。</p>
<ul>
<li>バットのしんの速さは時速{CHARS[1]['mph'] * MPH * 3.6:.0f}km（時速{CHARS[1]['mph']}マイル）。研究でも「ふつうのバットの速さ」として使われている数字です。</li>
<li>バットは、中心からしんまで{K['RSW'] * 100:.0f}cmの円をえがいて回る（このページの設定）。すると、バットは1000分の1秒で約{DEG_BAT_MS:.1f}°回ります。</li>
<li>球はストレート（投げた直後 時速{PITCH[0]['kmh']}km、打つ点で時速{kmh(P_FAST['vp']):.0f}km）。</li>
</ul>
{timing_table()}
<p>この計算では、タイミングが<b>1000分の1秒ずれると、打球の向きは約{DEG_DIR_MS:.0f}°</b>変わります。フェア（ファウルラインの内がわ。左右45°まで）に飛ばせるのは、ぴったりの時から前後 約{FAIR_MS / 1000:.3f}秒のあいだだけです。まばたきは0.1秒くらいかかると言われますから、その10分の1ほどしかありません。</p>
<p>打球の向きが、バットの向きのずれより大きくなるのは、ななめになったバットに当たったボールが、バットの面にそって横にもすべるように進むためです。</p>

<h2>たたく高さで、打球の角度が決まる</h2>
<p>ボールもバットも、切り口は丸い形です。丸と丸がぶつかるので、バットがボールの中心より少し下に当たると、ボールは上向きにはじかれます。同時に、ボールにはバックスピンがかかります。</p>
<p>ライナーのタイプの選手（バットを{CHARS[1]['att']}°ふり上げる）が、ストレートをぴったりのタイミングで打った時の計算です。</p>
{height_table()}
<p>たった1cmちがうだけで、打球の角度は10°以上変わります。ボールの直径は約{K['R'] * 200:.1f}cm、バットの太さは約{K['RBAT'] * 200:.1f}cmなので、ホームランになる当たり方ができる高さのはばは、ほんの2cmほどです。</p>
<p>大リーグの計測では、打球を角度で4つに分けています。10°より下が<b>ゴロ</b>、10〜25°が<b>ライナー</b>、25〜50°が<b>フライ</b>、50°より上が<b>ポップフライ</b>です。このシミュレーターも、同じ分け方を使っています。</p>

<h2>打球の速さは、何で決まる？</h2>
<p>バットのしんに当たった時の打球速度は、次の式であらわせます（研究で使われている式）。</p>
<p><b>打球速度 ＝ {K['EA']} × 球の速さ ＋ {1 + K['EA']:.3f} × バットの速さ</b></p>
<p>{K['EA']}は「衝突効率」という数字で、加工していない木のバットを実験で測った値です。たとえば、球が時速90マイル（約145km）、バットが時速70マイル（約113km）なら、打球速度は時速{BBS:.1f}マイル（約{BBS * MPH * 3.6:.0f}km）になります。</p>
<p>式を見ると、球の速さよりも、<b>バットの速さのほうが約{(1 + K['EA']) / K['EA']:.0f}倍も大きくきいてくる</b>ことが分かります。遠くへ飛ばすには、速くふることが大切です。</p>

<h2>何度がいちばん飛ぶ？（空気があると45°より低い）</h2>
<p>高校の物理で習う「放物運動」では、空気がないとき、飛距離は <b>v²×sin(2θ)÷g</b>（v：速さ、θ：角度、g：重力加速度）になり、45°でいちばん遠くまで飛びます。時速{kmh(V100):.0f}km（秒速{V100:.1f}m）なら、{V100:.1f}²÷{K['G']:.2f}＝<b>{R_VAC45['dist']:.1f}m</b>です。</p>
<p>でも、本当の打球はそんなに飛びません。空気の抵抗があるからです。時速{kmh(V100):.0f}km・毎分1800回転のバックスピンで、高さ{K['H0']:.2f}mから打った時の計算です。</p>
{angle_table()}
<p>空気があるとき、いちばん飛ぶ角度は<b>約{B_AIR[0]:.0f}°（{B_AIR[1]:.0f}m）</b>で、45°よりずっと低くなります。回転がない場合は約{B_NOSPIN[0]:.0f}°（{B_NOSPIN[1]:.0f}m）、空気がない場合は{B_VAC[0]:.0f}°（{B_VAC[1]:.0f}m。高さ{K['H0']:.2f}mから打つので、45°より少しだけ低くなります）です。</p>
<p>空気の抵抗は、飛んでいる時間が長いほど、たくさんはたらきます。高く上げすぎると、空気の中を長く飛ぶことになり、損をします。バックスピンがあると、上向きの力（揚力）でボールが落ちにくくなるので、さらに低い角度でも遠くまでとどきます。</p>

<h2>打球速度と飛距離</h2>
<p>打球角度28°・毎分1800回転で、打球速度だけを変えた時の計算です。</p>
{speed_table()}
<p>打球が速いほど、遠くまで飛びます。ただし、空気の抵抗は速さの2乗に比例して大きくなるので、速さを2倍にしても飛距離は2倍にはなりません。</p>

<h2>バレルゾーン：長打になりやすい速度と角度</h2>
<p>大リーグでは、すべての打球の速度と角度を、Statcast（スタットキャスト）というしくみで測っています。その中で、長打になりやすい「打球速度と打球角度の組み合わせ」を<b>バレル</b>とよびます。打率5割・長打率1.500以上になるような組み合わせ、という決め方です。</p>
{barrel_table()}
<p>バレルになるには、まず打球速度が時速98マイル（約158km）以上必要です。その時の角度は26〜30°。打球が速くなるほど角度のはんいは広がり、時速116マイル（約187km）では8〜50°になります。上のシミュレーターの図では、98・99・100・116マイルの数字を直線でつないで、色をぬっています（間の数字は、このページのめやすです）。</p>
<p>このページの計算で「いちばん飛ぶ角度」が約{B_AIR[0]:.0f}°だったことと、バレルのまん中が26〜30°あたりにあることは、よく合っています。</p>

<h2>ボールにはたらく3つの力</h2>
<p>飛んでいる打球には、3つの力がはたらきます。このシミュレーターは、この3つを500分の1秒ごとに計算して、ボールの位置を少しずつ進めています。</p>
<ul>
<li><b>重力</b>：地球がボールを下に引く力。重さ{K['M'] * 1000:.0f}gのボールでは約{F_W:.2f}N（ニュートン）。</li>
<li><b>空気の抵抗（抗力）</b>：進む向きと反対向きの力。½×Cd×空気の密度×ボールの断面積×速さ²。時速{kmh(V100):.0f}kmでは約{F_DRAG:.2f}Nで、重力とほぼ同じ大きさです。</li>
<li><b>回転の揚力（マグヌス効果）</b>：回転の軸と進む向きの両方に直角な向きの力。½×CL×空気の密度×ボールの断面積×速さ²。時速{kmh(V100):.0f}km・毎分1800回転では約{F_LIFT:.2f}Nです。</li>
</ul>
<p>研究で紹介されている実際のホームラン（打球速度 時速107.3マイル、角度26.1°、飛距離470.5フィート＝{470.5 * FT:.1f}m）を、同じ条件（毎分1860回転）で計算すると、このシミュレーターでは{R_ROD['dist']:.1f}mになりました。空気がないとして計算すると{R_ROD_VAC['dist']:.1f}mで、実際よりずっと遠くまで飛んでしまいます。</p>

<h2>中学・高校の理科とのつながり</h2>
<ul>
<li><b>中学3年「運動とエネルギー」</b>：速さ＝きょり÷時間。打球の速さが時速{kmh(V100):.0f}kmなら、秒速{V100:.1f}mです。動いている物体がもつ「運動エネルギー」は ½×質量×速さ² で、時速{kmh(V100):.0f}kmの打球なら約{E_KIN:.0f}J。速さが2倍になると、運動エネルギーは4倍になります。空気の抵抗がなければ、運動エネルギーと位置エネルギーの合計（力学的エネルギー）は変わりません。空気があると、その分だけへっていきます。</li>
<li><b>中学3年「力のはたらき」</b>：打球は、手をはなれたあとも重力を受け続けるので、上がる速さがだんだんへり、やがて落ちてきます。</li>
<li><b>高校物理「放物運動」</b>：横は速さ v×cosθ のまま進み、たては v×sinθ で上がって重力で落ちる、と分けて考えます。空気がなければ、飛距離は v²sin2θ÷g、滞空時間は 2v×sinθ÷g です。上の「打球実験」で「空気あり」のチェックを外すと、この式と同じ数字になることをたしかめられます。</li>
<li><b>高校物理「運動量と反発係数」</b>：バットとボールの衝突は、はねかえりの問題です。打球速度の式は、運動量の保存と反発係数から出てきます。</li>
</ul>

<h2>ピッチャーの球について</h2>
<p>球種は4つ。速さと回転は、このページで決めた設定です。球が空気の中を進む計算は、打球と同じ式を使っています。</p>
{pitch_table()}
<p>ストレートは、投げてから打つ点まで約{P_FAST['T']:.2f}秒でとどきます。空気の抵抗で、とどくまでに時速{PITCH[0]['kmh'] - kmh(P_FAST['vp']):.0f}kmほどおそくなります。おそい球ほど、上から落ちてくる角度が大きくなります。</p>

<h2>オリジナルの選手たち</h2>
<p>実在の選手の名前や打ち方はまねできないので、打ち方のタイプがちがう4人を、このページだけの選手として作りました。名前も数字も創作です。</p>
{char_table()}
<p>「ふり遅れ気味のタイプ」の選手は、同じタイミングでタップしても、バットが出てくるのが本当の時間で{CHARS[2]['late'] / 1000:.3f}秒おそい設定です。そのため、輪のとおりにタップすると流し方向に飛びます。少し早めにタップすると、センター方向に飛ばせます。</p>

<h2>使った数字</h2>
{const_table()}

<h2>たしかめクイズ</h2>
<div class="yh-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること（めやす）</h2>
<ul>
<li>バットとボールの当たり方は、「丸いバットと丸いボールがぶつかる」として計算しています。バットに垂直な向きは上の打球速度の式で、バットの面にそう向きは「ボールがバットの上をすべらずに転がる」として計算しています。本当は、バットのどこに当たるか（しん・先・根元）、バットのしなり、ボールのつぶれ方で変わります。このページでは、いつもバットのしんに当たるとしています。</li>
<li>ボールの回転も、この「すべらずに転がる」計算から出しているので、本当より多めに出ることがあります。飛んでいるあいだ、回転は弱まらないとしています。</li>
<li>揚力係数の式は、S（ボールの表面が回る速さ÷進む速さ）が0.3より小さいはんいで実験とよく合うとされています。0.5より上では実験の値のほうが小さくなるので、このページでは S＝0.5 の値で頭打ちにしています。</li>
<li>抗力係数は、1本のホームランの実測に合わせた値（{K['CD']}）を、どの速さでも同じとして使っています。風、気温、標高、ボールのぬい目の向きは計算していません。</li>
<li>球場は、規則の「のぞましい広さ」（両翼{K['FL']:.1f}m・中堅{K['FC']:.1f}m）ちょうどの架空の球場です。その間のフェンスの形と、フェンスの高さ{K['FH']:.0f}mは、このページの設定です。</li>
<li>「飛距離」は、本塁から、打球が最初に地面に落ちる所までのきょりです。ホームランは、スタンドがなければ地面のどこに落ちたかで出しています（フェンス直撃は、フェンスまでのきょり）。地面でのバウンドは計算していません。ゴロが転がる絵は、見た目だけです。</li>
<li>守る人は、決まった位置に立ち、打球が落ちる所へ走ります。動き出すまで{K['FREACT']}秒、走る速さ毎秒{K['FSPD']:.0f}m、手のとどく長さ{K['FARM']:.0f}mで、まにあえばアウトにしています。ゴロは、内野手のとどくはんいを通ればアウトにしています。どれもゲーム用の設定で、本物の選手の動きを表したものではありません。</li>
<li>投げる球は、いつもホームベースのまん中を通ります（内角・外角はありません）。高さは少しずつ変わりますが、バットの高さは自動で合わせ、「中心からどれだけ上下をたたくか」だけを自分で決めます。</li>
<li>選手のバットの速さ・ふり上げる角度・ふり遅れ、球の速さと回転、スローの倍率、ホームラン競争の点数は、このページの設定です。</li>
</ul>

<h2>まとめ：ホームランは「速さ・角度・タイミング」がそろった時</h2>
<p>ホームランになるのは、速い打球が、ちょうどよい角度（26〜30°あたり）で、フェアの方向に飛んだ時です。打球の速さはバットの速さで、角度はたたく高さで、方向はタイミングで決まります。そのどれもが、1cmや1000分の1秒のちがいで大きく変わります。上のシミュレーターで、いろいろな打ち方をためしてみてください。</p>
"""

REFS = [
    "Major League Baseball “Official Baseball Rules 2024 Edition” https://www.baseball.ca/uploads/files/2024%20Rules/2024%20MLB%20Official%20Rules%20-%20EN.pdf （規則2.01：内野は90フィート四方、本塁からフェンスまで250フィート以上、両翼320フィート以上・中堅400フィート以上がのぞましい。規則2.04：投手板から本塁まで60フィート6インチ。規則3.01：ボールは重さ5〜5¼オンス・周囲9〜9¼インチ。規則3.02：バットは直径2.61インチ以下・長さ42インチ以下）。日本の「公認野球規則」（日本プロフェッショナル野球組織・全日本野球協会 編）は、この規則をもとに作られています。メートルやグラムの数字は、このページで換算しました。",
    "Baseball Rules Academy “2.01 Layout of the Field” https://baseballrulesacademy.com/?p=5209 （規則2.01の本文）",
    "Kagan, D. & Nathan, A. M. (2017) “Statcast and the Baseball Trajectory Calculator”, The Physics Teacher 55: 134–136 https://physics.csuchico.edu/baseball/Pubs/Statcast.pdf （抗力・揚力の式。実際のホームランの例：打球速度107.3マイル・角度26.1°・飛距離470.5フィート・最高の高さ96.0フィート。空気がないとした計算では608.3フィート。実測に合う値として 抗力係数0.326・バックスピン毎分1860回転。長いフライの回転は毎分1500回転くらい。打つ点は本塁の後ろの角から2フィート前・高さ3.5フィート）",
    "Nathan, A. M. (2008) “The effect of spin on the flight of a baseball”, American Journal of Physics 76: 119–124 https://arxiv.org/abs/physics/0605041 （揚力係数の式 CL＝1.5S（S＜0.1）、0.09＋0.6S（S＞0.1）。S が0.3より小さいはんいでは実験とよく合う）",
    "Sawicki, G. S., Hubbard, M. & Stronge, W. J. (2003) “How to hit home runs: Optimum baseball bat swing parameters for maximum range trajectories”, American Journal of Physics 71: 1152–1162 https://doi.org/10.1119/1.1604384 （上の揚力係数の式のもとになった研究。ボールの少し下をたたき、ふり上げると遠くへ飛ぶ）",
    "Nathan, A. M., Smith, L. V., Faber, W. L. & Russell, D. A. (2011) “Corked bats, juiced balls, and humidors: The physics of cheating in baseball”, American Journal of Physics 79: 575–580 https://arxiv.org/abs/1009.2549 （打球速度＝衝突効率×球の速さ＋(1＋衝突効率)×バットの速さ。加工していない木のバットの衝突効率0.214。ふつうの球の速さ90マイル・バットの速さ70マイル）",
    "MLB “Barrel | Glossary” https://www.mlb.com/glossary/statcast/barrel （バレル：打球速度98マイル以上。98マイルでは26〜30°。速くなるほどはんいが広がり、116マイルでは8〜50°。打率.500・長打率1.500以上になる組み合わせ）",
    "MLB “Barreled up: New Statcast metric shows highest-value batted balls” https://www.mlb.com/news/new-statcast-metric-barrels-has-best-hit-balls-c201699298 （99マイルでは25〜31°、100マイルでは24〜33°）",
    "MLB “Launch Angle (LA) | Glossary” https://www.mlb.com/glossary/statcast/launch-angle （ゴロ：10°より下、ライナー：10〜25°、フライ：25〜50°、ポップフライ：50°より上）",
    "Baseball Savant “Statcast Metrics Context” https://baseballsavant.mlb.com/statcast-metrics-context （バットの速さは、バットのしんで測る）",
    "フェンスの形と高さ、守る人の位置と動き、選手のタイプ（バットの速さ・ふり上げる角度・ふり遅れ）、球の速さと回転、バットの回る半径、スローの倍率、点数のつけ方は、このページで決めた設定（めやす）です。選手の名前とすがたは、このページだけの創作で、実在の人物・団体とは関係ありません。",
]

STAGE = r"""
<style>
.panel h2.yh-h{margin:24px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.yh-h:first-child{margin-top:0}
#yhWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #0f172a;background:#070b1f}
#yhMain{display:block;width:100%;aspect-ratio:16/10;touch-action:manipulation;cursor:pointer;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent}
.yh-ov{position:absolute;right:8px;top:8px;display:flex;gap:6px}
.yh-ov button{border:0;border-radius:999px;background:rgba(15,23,42,.8);color:#fff;font:inherit;font-weight:800;font-size:12.5px;padding:8px 12px;cursor:pointer;min-height:38px;box-shadow:0 0 0 1px rgba(148,163,184,.35) inset}
.yh-ov button:disabled{opacity:.45}
.yh-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.yh-stat{font-size:13.5px;font-weight:800;color:#1e3a8a;background:#eff6ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.7}
.yh-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.yh-ctrl .btn{width:auto;padding:11px 16px;min-height:48px;touch-action:manipulation}
.yh-ctrl .btn.big{flex:1 1 220px;font-size:17px;min-height:56px}
.yh-grid{display:grid;grid-template-columns:210px minmax(0,1fr);gap:14px 20px;margin-top:12px;align-items:start}
.yh-padbox{background:#f8fafc;border:1px solid var(--line);border-radius:14px;padding:10px;text-align:center}
.yh-padbox b{display:block;font-size:13.5px;margin-bottom:6px}
#yhPad{display:block;width:150px;height:150px;margin:0 auto}
.yh-padbox p{font-size:12px;color:var(--ink-2);margin:6px 0 0;line-height:1.6;min-height:3.2em}
.yh-padbox input[type=range]{width:100%;height:32px;accent-color:#2563eb}
.yh-sl{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px 18px}
.yh-sl div{min-width:0}
.yh-sl label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:13px}
.yh-sl label b{font-size:13.5px;color:#1d4ed8;font-variant-numeric:tabular-nums;text-align:right;overflow-wrap:anywhere}
.yh-sl input[type=range]{width:100%;height:32px;accent-color:#2563eb}
.yh-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.yh-chips button,.yh-chips label{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px;display:inline-flex;align-items:center;gap:6px;text-align:left}
.yh-chips button.on{background:#eff6ff;border-color:#2563eb;color:#1e3a8a}
.yh-chips label input{accent-color:#2563eb;width:16px;height:16px;margin:0}
.yh-chips button i{display:inline-block;width:12px;height:12px;border-radius:50%;flex:0 0 auto}
.yh-chips button small{font-weight:600;color:var(--ink-2);font-size:11.5px}
.yh-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;align-self:center}
.yh-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:4px}
.yh-sum div{background:#eff6ff;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.yh-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.yh-sum b{display:block;font-size:19px;color:#1e3a8a;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.yh-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.yh-note{font-size:13.5px;color:var(--ink);background:#eff6ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7}
.yh-out{font-size:13.5px;color:var(--ink);background:#f8fafc;border:1px solid var(--line);border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.75}
.yh-out b{color:#1e3a8a}
#yhMap{display:block;width:100%;aspect-ratio:16/14;border-radius:14px;background:#0b1220}
#yhChart,#yhBar{display:block;width:100%;aspect-ratio:16/9;border-radius:14px;background:#0b1220;margin-top:10px}
.yh-leg{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:12.5px;color:var(--ink-2);margin:8px 0 0}
.yh-leg i{display:inline-block;width:22px;height:0;border-top:3px solid #facc15;vertical-align:middle;margin-right:5px}
.yh-leg i.ns{border-top:3px dotted #94a3b8}.yh-leg i.vc{border-top:3px dotted #38bdf8}.yh-leg i.bz{border-top:10px solid rgba(239,68,68,.55)}
.yh-p{font-size:13.5px;color:var(--ink-2);margin:6px 0 0;line-height:1.75}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:560px}
.yh-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.yh-quiz summary{cursor:pointer;font-weight:700}
.yh-quiz p{margin:8px 0 2px}
@media (max-width:760px){.yh-sum{grid-template-columns:repeat(2,minmax(0,1fr))}.yh-grid{grid-template-columns:1fr}.yh-padbox{display:grid;grid-template-columns:150px minmax(0,1fr);gap:4px 12px;text-align:left;align-items:center}.yh-padbox b{grid-column:1/-1}.yh-padbox p{margin:0}#yhPad{margin:0;grid-row:span 2}}
@media (max-width:640px){#yhMain{aspect-ratio:4/5}#yhMap{aspect-ratio:1/1.5}#yhChart,#yhBar{aspect-ratio:4/3.4}.yh-sl{grid-template-columns:1fr}.yh-ctrl .btn{padding:11px 13px}.yh-sum b{font-size:17px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="yh-h">① 打つ</h2>
    <div id="yhWrap">
      <canvas id="yhMain" aria-label="キャッチャーの後ろから見た球場。ピッチャー、バッター、ボールが見えます。タップで投げてもらい、もう一度タップでスイングします"></canvas>
      <div class="yh-ov"><button type="button" id="yhReplay" disabled>🎬 スロー再生</button></div>
    </div>
    <p class="yh-hint">👆 画面か下のボタンを<b>タップ</b>で投げてもらい、もう一度<b>タップでスイング</b>（パソコンはスペースキーでもOK）。<b>黄色い輪が白い輪に重なった時</b>がちょうどよいタイミングです。</p>
    <div class="yh-ctrl">
      <button class="btn btn-primary big" id="yhAct" type="button">⚾ 投げてもらう</button>
      <button class="btn btn-ghost" id="yhDerby" type="button">🏆 ホームラン競争（10球）</button>
    </div>
    <p class="yh-stat" id="yhStat"></p>

    <div class="yh-chips" id="yhChar"><span class="yh-lab">選手</span></div>
    <p class="yh-p" id="yhCharT"></p>
    <div class="yh-grid">
      <div class="yh-padbox">
        <b>🏏 ボールのどこをたたく？</b>
        <canvas id="yhPad" width="150" height="150" aria-label="ボールとバットを横から見た図。バットが当たる高さと、打球が飛び出す向きが分かります"></canvas>
        <input type="range" id="fAim" min="-3" max="5.5" step="0.1" value="1.2" aria-label="ボールの中心より何センチ下をたたくか">
        <p id="yhPadT"></p>
      </div>
      <div>
        <div class="yh-chips" id="yhPt"><span class="yh-lab">球種</span></div>
        <div class="yh-chips" id="yhLv"><span class="yh-lab">球の見え方</span></div>
        <div class="yh-chips">
          <span class="yh-lab">設定</span>
          <label><input type="checkbox" id="oRing" checked>タイミングの輪を出す</label>
          <label><input type="checkbox" id="oSlow">打球をスローで見る</label>
          <label><input type="checkbox" id="oSound">🔈 音を出す</label>
        </div>
      </div>
    </div>

    <h2 class="yh-h">② 結果</h2>
    <div class="yh-sum">
      <div><span>飛距離</span><b id="rDist">—</b><small id="rDistS">本塁から落ちた所まで</small></div>
      <div><span>打球速度</span><b id="rV">—</b><small id="rVS">打った直後</small></div>
      <div><span>打球角度</span><b id="rAng">—</b><small id="rAngS">地面からの角度</small></div>
      <div><span>滞空時間</span><b id="rHang">—</b><small id="rHangS">打ってから落ちるまで</small></div>
    </div>
    <p class="yh-note" id="yhNote">まだ打っていません。画面をタップして、投げてもらいましょう。</p>

    <h2 class="yh-h">③ 上から見た図・横から見た図</h2>
    <canvas id="yhMap" aria-label="球場を上から見た図と、打球を横から見た図。打球の軌道と落ちた場所が残ります"></canvas>
    <div class="yh-leg"><span><i></i>今回の打球</span><span><i class="ns"></i>回転なしならこう飛ぶ</span><span><i class="vc"></i>空気なしならこう飛ぶ</span><span>●ホームラン（赤）／ヒット（緑）／アウト（灰）／ファウル（黄）</span></div>
    <div class="yh-chips"><button type="button" id="yhClear">図の記録を消す</button></div>

    <h2 class="yh-h">④ スイング実験（タイミングと、たたく高さ）</h2>
    <p class="yh-p">タイミングのずれと、たたく高さを自分で決めて、打球がどう変わるかを見ます。選手と球種は、上でえらんだものを使います。</p>
    <div class="yh-sl">
      <div><label for="xT"><span>⏱ タイミングのずれ</span><b id="vT"></b></label><input type="range" id="xT" min="-16" max="16" step="0.5" value="0"></div>
      <div><label for="xE"><span>🏏 たたく高さ</span><b id="vE"></b></label><input type="range" id="xE" min="-3" max="5.5" step="0.1" value="2"></div>
    </div>
    <p class="yh-out" id="yhSwOut"></p>
    <div class="yh-ctrl"><button class="btn btn-ghost" id="yhSwGo" type="button">🏏 この当て方で打つ</button></div>

    <h2 class="yh-h">⑤ 打球実験（速度と角度を自分で決める）</h2>
    <p class="yh-p">打球速度と角度を決めて飛ばします。「空気あり」のチェックを外すと、高校物理の式（v²sin2θ÷g）と同じになります。</p>
    <div class="yh-sl">
      <div><label for="eV"><span>💨 打球速度</span><b id="vV"></b></label><input type="range" id="eV" min="60" max="200" step="1" value="161"></div>
      <div><label for="eA"><span>📐 打球角度</span><b id="vA"></b></label><input type="range" id="eA" min="-10" max="80" step="0.5" value="28"></div>
      <div><label for="eD"><span>🧭 左右の向き</span><b id="vD"></b></label><input type="range" id="eD" min="-50" max="50" step="1" value="0"></div>
      <div><label for="eS"><span>🌀 バックスピン</span><b id="vS"></b></label><input type="range" id="eS" min="0" max="4000" step="100" value="1800"></div>
    </div>
    <div class="yh-chips">
      <label><input type="checkbox" id="eAir" checked>空気あり</label>
      <label><input type="checkbox" id="eGround">地面の高さから打つ（式とくらべる用）</label>
    </div>
    <div class="yh-chips" id="yhEx"><span class="yh-lab">お手本</span></div>
    <p class="yh-out" id="yhExOut"></p>
    <div class="yh-ctrl"><button class="btn btn-ghost" id="yhExGo" type="button">🚀 この打球を飛ばす</button></div>
    <canvas id="yhChart" aria-label="打球角度と飛距離のグラフ。空気あり、回転なし、空気なしの3本の線と、いちばん飛ぶ角度"></canvas>
    <div class="yh-leg"><span><i></i>空気あり・回転あり</span><span><i class="ns"></i>空気あり・回転なし</span><span><i class="vc"></i>空気なし</span></div>
    <p class="yh-hint">※ グラフの飛距離は、フェンスがない広い場所で、地面に落ちた所までの距離です。</p>

    <h2 class="yh-h">⑥ バレルゾーンの図</h2>
    <p class="yh-p">赤い所が「バレル」（長打になりやすい打球速度と角度の組み合わせ。大リーグ Statcast の定義）。自分の打球が、どこに入るかを見てみましょう。</p>
    <canvas id="yhBar" aria-label="横が打球速度、たてが打球角度の図。バレルゾーンが赤くぬられ、自分の打球が点で出ます"></canvas>
    <div class="yh-leg"><span><i class="bz"></i>バレルゾーン</span><span>○ゲームで打った打球　◆打球実験の設定</span></div>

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
  const K = __CONST__, CHS = __CHARS__, PT = __PITCH__, FLD = __FIELD__, BRL = __BARREL__, EXP = __EXP__;
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t;
  const rad = d => d * Math.PI / 180, deg = r => r * 180 / Math.PI;
  const sm = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const MPH = 0.44704, G = K.G, AREA = Math.PI * K.R * K.R, KA = K.RHO * AREA / (2 * K.M), RPM = 2 * Math.PI / 60, LIM = K.R + K.RBAT, Q = Math.PI / 4;
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  let RM = !!(MQ && MQ.matches);
  if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { RM = e.matches; });

  // ---------- 物理（重力＋空気の抵抗＋回転の揚力） ----------
  const cl = S => { S = Math.min(S, K.SMAX); return S < 0.1 ? 1.5 * S : 0.09 + 0.6 * S; };
  const fenceR = phi => K.FL + (K.FC - K.FL) * Math.cos(2 * Math.min(Math.abs(phi), Q));
  function acc(v, w, air, lift) {
    if (!air) return [0, 0, -G];
    const s = Math.hypot(v[0], v[1], v[2]); if (s < 1e-9) return [0, 0, -G];
    const kd = KA * K.CD * s; let ax = -kd * v[0], ay = -kd * v[1], az = -G - kd * v[2];
    if (lift) {
      const cx = w[1] * v[2] - w[2] * v[1], cy = w[2] * v[0] - w[0] * v[2], cz = w[0] * v[1] - w[1] * v[0], cm = Math.hypot(cx, cy, cz);
      if (cm > 1e-9) { const kl = KA * cl(K.R * Math.hypot(w[0], w[1], w[2]) / s) * s * s / cm; ax += kl * cx; ay += kl * cy; az += kl * cz; }
    }
    return [ax, ay, az];
  }
  function rk4(p, v, w, air, lift, h) {
    const a1 = acc(v, w, air, lift), a2 = acc([v[0] + a1[0] * h / 2, v[1] + a1[1] * h / 2, v[2] + a1[2] * h / 2], w, air, lift),
      a3 = acc([v[0] + a2[0] * h / 2, v[1] + a2[1] * h / 2, v[2] + a2[2] * h / 2], w, air, lift), a4 = acc([v[0] + a3[0] * h, v[1] + a3[1] * h, v[2] + a3[2] * h], w, air, lift);
    for (let i = 0; i < 3; i++) { const nv = v[i] + (a1[i] + 2 * a2[i] + 2 * a3[i] + a4[i]) * h / 6; p[i] += (v[i] + nv) / 2 * h; v[i] = nv; }
  }
  // o: {v(秒速m), ang, dir, spin(毎分のバックスピン) または w[3], h0, y0, air, lift}
  function flight(o) {
    const e = rad(o.ang), d = rad(o.dir || 0);
    let p = [0, o.y0 || 0, o.h0 == null ? K.H0 : o.h0];
    const v = [o.v * Math.cos(e) * Math.sin(d), o.v * Math.cos(e) * Math.cos(d), o.v * Math.sin(e)];
    const w = o.w || [(o.spin || 0) * RPM * Math.cos(d), -(o.spin || 0) * RPM * Math.sin(d), 0];
    const air = o.air !== false, lift = air && o.lift !== false, h = 0.002, pts = [[0, p[0], p[1], p[2]]], sx = p[0], sy = p[1];
    let t = 0, apex = p[2], apexT = 0, n = 0, fence = null, Tvis = null, wall = false, r0 = Math.hypot(p[0], p[1]);
    while (true) {
      const q = [p[0], p[1], p[2]]; rk4(p, v, w, air, lift, h); t += h;
      const r1 = Math.hypot(p[0], p[1]);
      if (!fence && p[1] > 0) {
        const ph = Math.atan2(p[0], p[1]), Rf = fenceR(ph);
        if (r1 >= Rf) {
          const f = clamp((Rf - r0) / ((r1 - r0) || 1), 0, 1);
          fence = { t: t - h + h * f, z: q[2] + (p[2] - q[2]) * f, phi: ph, r: Rf, fair: Math.abs(ph) <= Q };
          if (!o.open && fence.fair && fence.z > 0 && fence.z <= K.FH) { p = [q[0] + (p[0] - q[0]) * f, q[1] + (p[1] - q[1]) * f, fence.z]; t = fence.t; wall = true; pts.push([t, p[0], p[1], p[2]]); break; }
        }
      }
      if (fence && Tvis == null && p[1] > 0) { const dr = r1 - fenceR(Math.atan2(p[0], p[1])); if (dr >= 0 && dr <= K.STD && p[2] <= K.FH + dr * K.STSL) Tvis = t; }
      if (p[2] > apex) { apex = p[2]; apexT = t; }
      if (p[2] <= 0 && v[2] < 0) { const f = q[2] / ((q[2] - p[2]) || 1); p = [q[0] + (p[0] - q[0]) * f, q[1] + (p[1] - q[1]) * f, 0]; t -= h * (1 - f); pts.push([t, p[0], p[1], 0]); break; }
      if (++n % 5 === 0) pts.push([t, p[0], p[1], p[2]]);
      if (t > 15) { pts.push([t, p[0], p[1], p[2]]); break; }
      r0 = r1;
    }
    return { o, pts, T: t, Tvis: Tvis == null ? t : Math.min(Tvis, t), sx, sy, xe: p[0], ye: p[1], ze: p[2], dist: Math.hypot(p[0], p[1]), apex, apexT, fence, wall, vEnd: Math.hypot(v[0], v[1], v[2]), vhEnd: Math.hypot(v[0], v[1]), ang: o.ang, dir: o.dir || 0, v0: o.v, w };
  }
  function posAt(F, t) {
    const a = F.pts; if (t <= 0) return a[0]; if (t >= F.T) return a[a.length - 1];
    let lo = 0, hi = a.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (a[m][0] <= t) lo = m; else hi = m; }
    const f = (t - a[lo][0]) / ((a[hi][0] - a[lo][0]) || 1); return [t, lerp(a[lo][1], a[hi][1], f), lerp(a[lo][2], a[hi][2], f), lerp(a[lo][3], a[hi][3], f)];
  }
  const kindOf = a => a < 10 ? 'g' : a <= 25 ? 'l' : a <= 50 ? 'f' : 'p';
  const KIND = { g: 'ゴロ', l: 'ライナー', f: 'フライ', p: 'ポップフライ' };
  // 判定（守る人の動きはゲーム用の設定）
  function judge(F) {
    const type = kindOf(F.ang);
    if (F.fence) return { res: F.fence.fair ? (F.wall ? 'fence' : 'hr') : 'foul', type, by: -1 };
    if (F.ye <= 0 || Math.abs(Math.atan2(F.xe, F.ye)) > Q) return { res: 'foul', type, by: -1 };
    if (type === 'g') {
      const dl = Math.hypot(F.xe - F.sx, F.ye - F.sy), dr = rad(F.dir), ux = dl > 0.01 ? (F.xe - F.sx) / dl : Math.sin(dr), uy = dl > 0.01 ? (F.ye - F.sy) / dl : Math.cos(dr);
      let by = -1, sOut = 1e9;
      for (let i = 0; i < 4; i++) {
        const fx = FLD[i].x - F.sx, fy = FLD[i].y - F.sy, along = fx * ux + fy * uy, perp = Math.abs(fx * uy - fy * ux); if (along <= 0) continue;
        let t, z = 0; if (along <= dl) { t = F.T * along / (dl || 1); z = posAt(F, t)[3]; } else t = F.T + (along - dl) / Math.max(2, K.GROLL * F.vhEnd);
        if (z > K.FJUMP) continue;
        if (perp <= K.GARM + K.GSPD * Math.max(0, t - K.GREACT) && along < sOut) { by = i; sOut = along; }
      }
      return by >= 0 ? { res: 'gout', type, by, sOut, ux, uy, dl } : { res: 'ghit', type, by: -1, ux, uy, dl };
    }
    let by = -1, best = 1e9;
    for (let i = 0; i < FLD.length; i++) { const m = Math.hypot(FLD[i].x - F.xe, FLD[i].y - F.ye) - (K.FARM + K.FSPD * Math.max(0, F.T - K.FREACT)); if (m <= 0 && m < best) { best = m; by = i; } }
    return by >= 0 ? { res: type === 'l' ? 'liner' : type === 'p' ? 'pop' : 'fly', type, by } : { res: 'hit', type, by: -1 };
  }
  const RES = { hr: 'ホームラン！', fence: 'フェンス直撃のヒット', hit: 'ヒット', fly: 'フライ（アウト）', liner: 'ライナー（アウト）', pop: 'ポップフライ（アウト）', gout: 'ゴロ（アウト）', ghit: 'ゴロのヒット', foul: 'ファウル', miss: '空振り', look: '見送り' };
  const RCOL = { hr: '#ef4444', fence: '#22c55e', hit: '#22c55e', ghit: '#22c55e', fly: '#94a3b8', liner: '#94a3b8', pop: '#94a3b8', gout: '#94a3b8', foul: '#facc15' };
  const isHit = r => r === 'hr' || r === 'fence' || r === 'hit' || r === 'ghit';
  // ピッチャーの球：打つ点（本塁の前 K.CY）で高さ zt を通るように投げる
  const PCACHE = {};
  function pitchSim(pt, zt) {
    const key = pt.k + '|' + zt.toFixed(3); if (PCACHE[key]) return PCACHE[key];
    const v0 = pt.kmh / 3.6, w = [-pt.spin * RPM, 0, 0], y0 = K.PD - K.PEXT;
    const run = a => {
      const p = [0, y0, K.PREL], v = [0, -v0 * Math.cos(a), v0 * Math.sin(a)], pts = [[0, p[1], p[2]]]; let t = 0, n = 0;
      while (p[1] > K.CY && t < 3) {
        const q1 = p[1], q2 = p[2]; rk4(p, v, w, true, true, 0.002); t += 0.002;
        if (p[1] <= K.CY) { const f = (q1 - K.CY) / (q1 - p[1]); p[2] = q2 + (p[2] - q2) * f; p[1] = K.CY; t -= 0.002 * (1 - f); }
        if (++n % 5 === 0 || p[1] <= K.CY) pts.push([t, p[1], p[2]]);
        if (p[2] < 0) break;
      }
      return { T: t, z: p[2], pts, vp: Math.hypot(v[1], v[2]), desc: deg(Math.atan2(-v[2], -v[1])), ve: [v[1], v[2]] };
    };
    let lo = rad(-12), hi = rad(20); for (let i = 0; i < 40; i++) { const mid = (lo + hi) / 2; if (run(mid).z < zt) lo = mid; else hi = mid; }
    const r = run(hi); r.pt = pt; r.zt = zt; r.v0 = v0; return (PCACHE[key] = r);
  }
  function pitchPos(P, t) {
    const a = P.pts; if (t <= 0) return [0, a[0][1], a[0][2]];
    if (t >= P.T) { const e = t - P.T; return [0, K.CY + P.ve[0] * e, Math.max(0.05, P.zt + P.ve[1] * e - G * e * e / 2)]; }
    let lo = 0, hi = a.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (a[m][0] <= t) lo = m; else hi = m; }
    const f = (t - a[lo][0]) / ((a[hi][0] - a[lo][0]) || 1); return [0, lerp(a[lo][1], a[hi][1], f), lerp(a[lo][2], a[hi][2], f)];
  }
  // バットとボールの衝突。E：中心より何m下をたたくか。beta：バットの向きのずれ°（＋で早い）
  function contact(o) {
    if (Math.abs(o.E) >= LIM * 0.98 || Math.abs(o.beta) > K.BMAX) return null;
    const b = rad(o.beta), psi = Math.asin(o.E / LIM), al = rad(o.att), de = rad(o.desc), vb = o.mph * MPH;
    const nh = [-Math.sin(b), Math.cos(b)], n = [Math.cos(psi) * nh[0], Math.cos(psi) * nh[1], Math.sin(psi)];
    const vbat = [vb * Math.cos(al) * nh[0], vb * Math.cos(al) * nh[1], vb * Math.sin(al)], vball = [0, -o.vp * Math.cos(de), -o.vp * Math.sin(de)];
    const dot = (a, c) => a[0] * c[0] + a[1] * c[1] + a[2] * c[2];
    const pn = -dot(vball, n), bn = dot(vbat, n), on = K.EA * pn + (1 + K.EA) * bn; if (pn + bn <= 0 || on <= 0) return null;
    const u = [vball[0] - vbat[0], vball[1] - vbat[1], vball[2] - vbat[2]], un = dot(u, n), ut = [u[0] - un * n[0], u[1] - un * n[1], u[2] - un * n[2]];
    const vo = [0, 1, 2].map(i => on * n[i] + vball[i] + pn * n[i] - (2 / 7) * ut[i]), c = 5 / (7 * K.R);
    const w = [c * (n[1] * ut[2] - n[2] * ut[1]), c * (n[2] * ut[0] - n[0] * ut[2]), c * (n[0] * ut[1] - n[1] * ut[0])];
    if (o.hand < 0) { vo[0] = -vo[0]; w[1] = -w[1]; w[2] = -w[2]; }
    const v = Math.hypot(vo[0], vo[1], vo[2]), dir = Math.atan2(vo[0], vo[1]);
    return { v, ang: deg(Math.asin(vo[2] / v)), dir: deg(dir), w, rpm: Math.hypot(w[0], w[1], w[2]) / RPM, back: (w[0] * Math.cos(dir) - w[1] * Math.sin(dir)) / RPM, beta: o.beta };
  }
  const betaOf = (ch, ms) => -deg(ch.mph * MPH / K.RSW * ms / 1000);
  function swingCalc(o) {   // {timingMs, heightCm, ch, pt, zt}
    const ch = o.ch || CHS[st.ch], pt = o.pt || PT[0], zt = o.zt == null ? 0.9 : o.zt, P = pitchSim(pt, zt);
    const c = contact({ vp: P.vp, desc: P.desc, mph: ch.mph, att: ch.att, E: (o.heightCm == null ? ch.aim : o.heightCm) / 100, beta: betaOf(ch, o.timingMs || 0), hand: ch.hand });
    if (!c) return { ok: false, P, ch };
    const F = flight({ v: c.v, ang: c.ang, dir: c.dir, w: c.w, h0: zt, y0: K.CY });
    return { ok: true, c, F, J: judge(F), P, ch };
  }
  function barrelRange(mph) {
    if (mph < BRL[0][0]) return null; const L = BRL[BRL.length - 1]; if (mph >= L[0]) return [L[1], L[2]];
    for (let i = 0; i < BRL.length - 1; i++) { const a = BRL[i], b = BRL[i + 1]; if (mph >= a[0] && mph <= b[0]) { const f = (mph - a[0]) / (b[0] - a[0]); return [lerp(a[1], b[1], f), lerp(a[2], b[2], f)]; } }
    return null;
  }
  const isBarrel = (v, ang) => { const r = barrelRange(v / MPH); return !!r && ang >= r[0] && ang <= r[1]; };
  function bestAngle(v, spin, air, h0) {
    let b = [0, 0]; for (let a = 5; a <= 60; a += 0.5) { const d = flight({ v, ang: a, spin, air, h0, open: true }).dist; if (d > b[1]) b = [a, d]; } return b;
  }

  // ---------- 状態 ----------
  const st = { mode: 'idle', t: 0, ch: 0, ptSel: 'mix', lv: 0, ring: true, slowFly: false, sound: false, E: CHS[0].aim, pitch: null, swingAt: null, sw: null,
    F: null, J: null, hit: null, ts: 1, replay: false, derby: null, lastDerby: null, best: { score: 0, hr: 0, longest: 0 }, n: 0, hr: 0, banner: null, shake: 0, flash: 0, cheer: 0,
    last: null, marks: [], comp: null, msg: null, src: 'game', pc: 0, fp: FLD.map(f => [f.x, f.y]), run: null, rollS: 0, pw: 0, info: '' };
  let TT = 0, R0 = rng(20261215);
  const LSK = 'shimulabo_yakyu_homerun_v1';
  try { const b = JSON.parse(localStorage.getItem(LSK) || 'null'); if (b && typeof b === 'object') { st.best.score = +b.score || 0; st.best.hr = +b.hr || 0; st.best.longest = +b.longest || 0; } } catch (_) {}
  const saveBest = () => { try { localStorage.setItem(LSK, JSON.stringify(st.best)); } catch (_) {} };
  const ch = () => CHS[st.ch];
  const X = { T: 0, E: 2 }, EX = { v: 161, ang: 28, dir: 0, spin: 1800, air: true, ground: false };

  // ---------- 音（はじめはオフ） ----------
  let AC = null;
  function snd(kind) {
    if (!st.sound) return;
    try {
      AC = AC || new (window.AudioContext || window.webkitAudioContext)(); if (AC.state === 'suspended') AC.resume();
      const t0 = AC.currentTime + 0.01, g = AC.createGain(); g.connect(AC.destination);
      const noise = (dur, f0, q, type) => { const n = Math.floor(AC.sampleRate * dur), buf = AC.createBuffer(1, n, AC.sampleRate), d = buf.getChannelData(0); for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1; const s = AC.createBufferSource(); s.buffer = buf; const bq = AC.createBiquadFilter(); bq.type = type || 'bandpass'; bq.frequency.value = f0; bq.Q.value = q; s.connect(bq); bq.connect(g); s.start(t0); s.stop(t0 + dur); };
      if (kind === 'crack') { g.gain.setValueAtTime(0.5, t0); g.gain.exponentialRampToValueAtTime(0.001, t0 + 0.18); noise(0.18, 1900, 1.2); const o = AC.createOscillator(); o.type = 'triangle'; o.frequency.setValueAtTime(1300, t0); o.frequency.exponentialRampToValueAtTime(380, t0 + 0.09); o.connect(g); o.start(t0); o.stop(t0 + 0.12); }
      else if (kind === 'whoosh') { g.gain.setValueAtTime(0.001, t0); g.gain.linearRampToValueAtTime(0.16, t0 + 0.07); g.gain.exponentialRampToValueAtTime(0.001, t0 + 0.26); noise(0.26, 700, 0.8); }
      else if (kind === 'pop') { g.gain.setValueAtTime(0.3, t0); g.gain.exponentialRampToValueAtTime(0.001, t0 + 0.12); noise(0.12, 300, 1.5, 'lowpass'); }
      else if (kind === 'cheer') { g.gain.setValueAtTime(0.001, t0); g.gain.linearRampToValueAtTime(0.2, t0 + 0.4); g.gain.linearRampToValueAtTime(0.14, t0 + 1.4); g.gain.exponentialRampToValueAtTime(0.001, t0 + 2.6); noise(2.6, 1100, 0.5); }
      else if (kind === 'oh') { g.gain.setValueAtTime(0.001, t0); g.gain.linearRampToValueAtTime(0.09, t0 + 0.2); g.gain.exponentialRampToValueAtTime(0.001, t0 + 0.9); noise(0.9, 600, 0.6); }
    } catch (_) {}
  }

  // ---------- カメラと投影 ----------
  const cvM = $('yhMain'), cvP = $('yhMap'), cvC = $('yhChart'), cvB = $('yhBar'), cvPad = $('yhPad');
  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1), pw = Math.round(w * d), ph = Math.round(h * d);
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    const x = c.getContext('2d'); x.setTransform(d, 0, 0, d, 0, 0); return [w, h, x];
  }
  function rr(c, x, y, w, h, r) { c.beginPath(); if (c.roundRect) c.roundRect(x, y, w, h, r); else c.rect(x, y, w, h); }
  function txt(c, s, x, y, size, col, align, bold) { c.font = (bold === false ? '600 ' : '800 ') + size + 'px ' + FONT; c.fillStyle = col; c.textAlign = align || 'left'; c.textBaseline = 'middle'; c.fillText(s, x, y); }
  const cam = { C: [0.5, -5.4, 2.35], T: [0, 16, 0.85], zoom: 1 };
  let VW = 1, VH = 1, VF = 1, cr = [1, 0, 0], cu = [0, 0, 1], cf = [0, 1, 0];
  const NEAR = 0.3;
  function camUp(W, H) {
    const d = [cam.T[0] - cam.C[0], cam.T[1] - cam.C[1], cam.T[2] - cam.C[2]], l = Math.hypot(d[0], d[1], d[2]) || 1; cf = [d[0] / l, d[1] / l, d[2] / l];
    const rl = Math.hypot(cf[0], cf[1]) || 1; cr = [cf[1] / rl, -cf[0] / rl, 0];
    cu = [cr[1] * cf[2] - cr[2] * cf[1], cr[2] * cf[0] - cr[0] * cf[2], cr[0] * cf[1] - cr[1] * cf[0]];
    VW = W; VH = H; VF = cam.zoom * Math.max(W, H * 1.08);
  }
  const toCam = p => { const x = p[0] - cam.C[0], y = p[1] - cam.C[1], z = p[2] - cam.C[2]; return [x * cr[0] + y * cr[1] + z * cr[2], x * cu[0] + y * cu[1] + z * cu[2], x * cf[0] + y * cf[1] + z * cf[2]]; };
  const PR = p => { const c = toCam(p); if (c[2] < NEAR) return null; const s = VF / c[2]; return [VW / 2 + c[0] * s, VH * 0.5 - c[1] * s, s]; };
  function poly3(c, pts, fill, stroke, lw) {
    const o = []; let a = toCam(pts[pts.length - 1]);
    for (let i = 0; i < pts.length; i++) {
      const b = toCam(pts[i]), ai = a[2] >= NEAR, bi = b[2] >= NEAR;
      if (ai !== bi) { const t = (NEAR - a[2]) / (b[2] - a[2]); o.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, NEAR]); }
      if (bi) o.push(b); a = b;
    }
    if (o.length < 3) return;
    c.beginPath(); for (let i = 0; i < o.length; i++) { const s = VF / o[i][2], x = VW / 2 + o[i][0] * s, y = VH * 0.5 - o[i][1] * s; if (i) c.lineTo(x, y); else c.moveTo(x, y); } c.closePath();
    if (fill) { c.fillStyle = fill; c.fill(); } if (stroke) { c.strokeStyle = stroke; c.lineWidth = lw || 1; c.stroke(); }
  }
  function line3(c, p, q, col, lw) {
    let a = toCam(p), b = toCam(q); if (a[2] < NEAR && b[2] < NEAR) return;
    if (a[2] < NEAR) { const t = (NEAR - a[2]) / (b[2] - a[2]); a = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, NEAR]; }
    if (b[2] < NEAR) { const t = (NEAR - b[2]) / (a[2] - b[2]); b = [b[0] + (a[0] - b[0]) * t, b[1] + (a[1] - b[1]) * t, NEAR]; }
    const sa = VF / a[2], sb = VF / b[2]; c.beginPath(); c.moveTo(VW / 2 + a[0] * sa, VH * 0.5 - a[1] * sa); c.lineTo(VW / 2 + b[0] * sb, VH * 0.5 - b[1] * sb); c.strokeStyle = col; c.lineWidth = lw; c.stroke();
  }

  // ---------- 球場の形（はじめに1回だけ作る） ----------
  const pol = (r, a, z) => [r * Math.sin(a), r * Math.cos(a), z || 0];
  const FEN = []; for (let d = -66; d <= 66; d += 4) { const a = rad(d); FEN.push({ a, r: fenceR(a) }); }
  const STRIPES = []; for (let k = 0; k * 9 < K.FC; k++) { const r0 = k * 9, r1 = r0 + 9, o = [], inn = []; for (let d = -45; d <= 45; d += 5) { const a = rad(d), Rf = fenceR(a) - 4.5; o.push(pol(Math.min(r1, Rf), a)); inn.unshift(pol(Math.min(r0, Rf), a)); } STRIPES.push(o.concat(inn)); }
  const TRACK = (() => { const o = [], inn = []; for (let d = -45; d <= 45; d += 3) { const a = rad(d), Rf = fenceR(a); o.push(pol(Rf, a)); inn.unshift(pol(Rf - 4.5, a)); } return o.concat(inn); })();
  const DIRT = (() => { const o = [[0, 0, 0]], s = (() => { const b = K.PD / Math.SQRT2; return b + Math.sqrt(b * b - K.PD * K.PD + K.SKIN * K.SKIN); })(), x1 = s / Math.SQRT2, a1 = Math.atan2(x1, x1 - K.PD); for (let i = 0; i <= 24; i++) { const a = lerp(a1, -a1, i / 24); o.push([K.SKIN * Math.sin(a), K.PD + K.SKIN * Math.cos(a), 0]); } return o; })();
  const B1 = K.BASE / Math.SQRT2, INGRASS = [[0, 2.6, 0], [B1 - 2.6, B1, 0], [0, 2 * B1 - 2.6, 0], [-(B1 - 2.6), B1, 0]];
  const circ = (cx, cy, r, n) => { const o = []; for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2; o.push([cx + r * Math.cos(a), cy + r * Math.sin(a), 0]); } return o; };
  const MOUND = circ(0, K.PD - 0.46, 2.74, 18), HOMEC = circ(0, 0, 3.96, 20);
  const BACKG = circ(0, 0, 24, 20), FOULG = [[0, 0, 0]].concat(FEN.map(f => pol(f.r, f.a)));
  const sq = (x, y, s) => [[x, y - s, 0], [x + s, y, 0], [x, y + s, 0], [x - s, y, 0]];
  const BASES = [sq(B1, B1, 0.32), sq(0, 2 * B1, 0.32), sq(-B1, B1, 0.32)];
  const PLATE = [[0, 0, 0], [0.216, 0.216, 0], [0.216, 0.432, 0], [-0.216, 0.432, 0], [-0.216, 0.216, 0]];
  const CROWD = (() => { const r = rng(77), o = []; for (let i = 0; i < FEN.length - 1; i++) for (let j = 0; j < 9; j++) for (let k = 0; k < 4; k++) { const a = lerp(FEN[i].a, FEN[i + 1].a, r()), dr = 1.6 + j * 2.7 + r() * 0.8, R = fenceR(a) + dr; o.push([R * Math.sin(a), R * Math.cos(a), K.FH + dr * K.STSL + 0.7, Math.floor(r() * 7), r() * 6.28]); } return o; })();
  const CCOL = ['#fca5a5', '#fde68a', '#93c5fd', '#e2e8f0', '#fdba74', '#a7f3d0', '#f5d0fe'];
  const STARS = (() => { const r = rng(5), o = []; for (let i = 0; i < 70; i++) { const a = (r() - 0.5) * 2.6, e = 0.12 + r() * 0.9; o.push([Math.sin(a) * Math.cos(e), Math.cos(a) * Math.cos(e), Math.sin(e), 0.4 + r() * 0.6]); } return o; })();
  const TOWERS = [-56, -22, 22, 56].map(d => { const a = rad(d), R = fenceR(a) + K.STD + 6; return [R * Math.sin(a), R * Math.cos(a)]; });

  // ---------- 絵：球場 ----------
  const PART = [];   // 画面の上の粒（火花・紙ふぶき・花火）
  const TRAIL = [];
  function drawScene(c, W, H) {
    const fl = Math.hypot(cf[0], cf[1]) || 1, hp = PR([cam.C[0] + cf[0] / fl * 4000, cam.C[1] + cf[1] / fl * 4000, 0]), hz = hp ? clamp(hp[1], -50, H + 50) : H * 0.4;
    const sky = c.createLinearGradient(0, 0, 0, Math.max(10, hz)); sky.addColorStop(0, '#060a1c'); sky.addColorStop(0.6, '#15224d'); sky.addColorStop(1, '#31457c');
    c.fillStyle = sky; c.fillRect(-20, -20, W + 40, hz + 22);
    for (const s of STARS) { const z = s[0] * cf[0] + s[1] * cf[1] + s[2] * cf[2]; if (z < 0.2) continue; const k = VF / z, x = W / 2 + (s[0] * cr[0] + s[1] * cr[1]) * k, y = H / 2 - (s[0] * cu[0] + s[1] * cu[1] + s[2] * cu[2]) * k; if (y < hz - 4) { c.globalAlpha = s[3] * (RM ? 0.8 : 0.6 + 0.4 * Math.sin(TT * 1.3 + s[3] * 40)); c.fillStyle = '#fff'; c.fillRect(x, y, 1.6, 1.6); } }
    c.globalAlpha = 1;
    c.fillStyle = '#0a1122'; c.fillRect(-20, hz, W + 40, H - hz + 20);
    // 照明塔
    for (const t of TOWERS) { line3(c, [t[0], t[1], 0], [t[0], t[1], 40], '#334155', 3); const p = PR([t[0], t[1], 41]); if (p) { const r = clamp(p[2] * 9, 10, 90), g = c.createRadialGradient(p[0], p[1], 0, p[0], p[1], r); g.addColorStop(0, 'rgba(255,255,230,.95)'); g.addColorStop(0.25, 'rgba(255,250,200,.35)'); g.addColorStop(1, 'rgba(255,250,200,0)'); c.fillStyle = g; c.fillRect(p[0] - r, p[1] - r, r * 2, r * 2); c.fillStyle = '#fefce8'; const w = clamp(p[2] * 5, 5, 40); c.fillRect(p[0] - w / 2, p[1] - w / 4, w, w / 2); } }
    // スタンドと観客
    for (let i = 0; i < FEN.length - 1; i++) {
      const a = FEN[i], b = FEN[i + 1];
      poly3(c, [pol(a.r + 0.4, a.a, K.FH), pol(b.r + 0.4, b.a, K.FH), pol(b.r + K.STD, b.a, K.FH + K.STD * K.STSL), pol(a.r + K.STD, a.a, K.FH + K.STD * K.STSL)], i % 2 ? '#1c2740' : '#202d49');
      poly3(c, [pol(a.r + K.STD, a.a, K.FH + K.STD * K.STSL), pol(b.r + K.STD, b.a, K.FH + K.STD * K.STSL), pol(b.r + K.STD, b.a, K.FH + K.STD * K.STSL + 4), pol(a.r + K.STD, a.a, K.FH + K.STD * K.STSL + 4)], '#0f172a');
    }
    const jump = RM ? 0 : st.cheer;
    for (const d of CROWD) { const p = PR([d[0], d[1], d[2] + (jump > 0 ? Math.abs(Math.sin(TT * 9 + d[4])) * 0.6 * jump : 0)]); if (!p || p[0] < -4 || p[0] > W + 4) continue; const s = clamp(p[2] * 0.55, 1.3, 6); c.fillStyle = CCOL[d[3]]; c.fillRect(p[0] - s / 2, p[1] - s / 2, s, s * 1.15); }
    // スコアボード
    { const a = PR([0, K.FC + K.STD + 4, K.FH + K.STD * K.STSL + 10]); if (a) { const w = clamp(a[2] * 30, 30, 520), h = w * 0.36; c.fillStyle = '#020617'; rr(c, a[0] - w / 2, a[1] - h / 2, w, h, 3); c.fill(); c.strokeStyle = '#475569'; c.lineWidth = 1; c.stroke(); if (w > 60) { txt(c, st.board || 'SHIMULABO', a[0], a[1] - h * 0.14, Math.max(8, w * 0.13), '#fde047', 'center'); txt(c, st.board2 || 'STADIUM', a[0], a[1] + h * 0.22, Math.max(7, w * 0.085), '#e2e8f0', 'center'); } } }
    // フェンス
    for (let i = 0; i < FEN.length - 1; i++) { const a = FEN[i], b = FEN[i + 1]; poly3(c, [pol(a.r, a.a, 0), pol(b.r, b.a, 0), pol(b.r, b.a, K.FH), pol(a.r, a.a, K.FH)], i % 2 ? '#0b4a2a' : '#0d5430'); line3(c, pol(a.r, a.a, K.FH), pol(b.r, b.a, K.FH), '#facc15', 1.5); }
    // グラウンド
    poly3(c, BACKG, '#12492b'); poly3(c, FOULG, '#12492b');
    for (let i = 0; i < STRIPES.length; i++) poly3(c, STRIPES[i], i % 2 ? '#1f8f3f' : '#25a148');
    poly3(c, TRACK, '#9a6b3f');
    poly3(c, DIRT, '#b07a48'); poly3(c, INGRASS, '#239a45'); poly3(c, MOUND, '#b98452'); poly3(c, HOMEC, '#b07a48');
    line3(c, [0, 0, 0], pol(K.FL, Q), '#f8fafc', 1.6); line3(c, [0, 0, 0], pol(K.FL, -Q), '#f8fafc', 1.6);
    for (const s of [-1, 1]) { line3(c, pol(K.FL, s * Q, 0), pol(K.FL, s * Q, 14), '#fde047', 2.5); const p = PR(pol(K.FL - 0.3, s * Q * 0.93, K.FH * 0.5)); if (p && p[2] > 9) txt(c, K.FL.toFixed(0) + 'm', p[0], p[1], clamp(p[2] * 1.5, 9, 26), '#fef9c3', 'center'); }
    { const p = PR([0, K.FC - 0.3, K.FH * 0.5]); if (p && p[2] > 9) txt(c, K.FC.toFixed(0) + 'm', p[0], p[1], clamp(p[2] * 1.5, 9, 26), '#fef9c3', 'center'); }
    for (const b of BASES) poly3(c, b, '#f8fafc');
    poly3(c, [[-0.3, K.PD, 0.26], [0.3, K.PD, 0.26], [0.3, K.PD + 0.15, 0.26], [-0.3, K.PD + 0.15, 0.26]], '#f8fafc');
    for (const s of [-1, 1]) poly3(c, [[s * 0.37, -0.48, 0], [s * 1.59, -0.48, 0], [s * 1.59, 1.35, 0], [s * 0.37, 1.35, 0]], null, 'rgba(248,250,252,.8)', 1.4);
    poly3(c, PLATE, '#f8fafc');
  }
  function person(c, x, y, z0, col, o) {
    o = o || {}; const a = PR([x, y, z0]), b = PR([x, y, z0 + 1.78]); if (!a || !b) return;
    const h = a[1] - b[1], X0 = a[0], Y0 = a[1] - (o.jump || 0) * a[2]; if (h < 2) return;
    if (h < 9) { c.fillStyle = col; c.fillRect(X0 - h * 0.14, Y0 - h, h * 0.28, h * 0.62); c.fillStyle = '#f1f5f9'; c.fillRect(X0 - h * 0.12, Y0 - h * 0.4, h * 0.24, h * 0.4); c.fillStyle = '#fcd9b6'; c.beginPath(); c.arc(X0, Y0 - h * 0.92, Math.max(1.2, h * 0.1), 0, 6.3); c.fill(); return; }
    const run = o.run ? Math.sin(TT * 14) * h * 0.12 : 0, lw = Math.max(1.5, h * 0.085);
    c.lineCap = 'round'; c.strokeStyle = '#f1f5f9'; c.lineWidth = lw;
    c.beginPath(); c.moveTo(X0 - h * 0.05, Y0 - h * 0.46); c.lineTo(X0 - h * 0.09 - run, Y0); c.moveTo(X0 + h * 0.05, Y0 - h * 0.46); c.lineTo(X0 + h * 0.09 + run + (o.leg || 0) * h, Y0 - (o.legUp || 0) * h); c.stroke();
    c.fillStyle = col; rr(c, X0 - h * 0.13, Y0 - h * 0.82, h * 0.26, h * 0.4, h * 0.05); c.fill();
    c.strokeStyle = col; c.lineWidth = lw * 0.85; const sh = Y0 - h * 0.78;
    const arm = (sx, ang, len) => { c.beginPath(); c.moveTo(X0 + sx * h, sh); c.lineTo(X0 + sx * h + Math.cos(ang) * len * h, sh - Math.sin(ang) * len * h); c.stroke(); return [X0 + sx * h + Math.cos(ang) * len * h, sh - Math.sin(ang) * len * h]; };
    const g = arm(-0.13, o.armL == null ? -1.9 : o.armL, 0.3), r = arm(0.13, o.armR == null ? -1.2 : o.armR, 0.32);
    c.fillStyle = '#7c4a21'; c.beginPath(); c.arc(g[0], g[1], h * 0.055, 0, 6.3); c.fill();
    if (o.ball) { c.fillStyle = '#fff'; c.beginPath(); c.arc(r[0], r[1], Math.max(1.5, h * 0.03), 0, 6.3); c.fill(); }
    c.fillStyle = '#fcd9b6'; c.beginPath(); c.arc(X0, Y0 - h * 0.91, h * 0.085, 0, 6.3); c.fill();
    c.fillStyle = o.cap || '#1e293b'; c.beginPath(); c.arc(X0, Y0 - h * 0.93, h * 0.088, Math.PI, 0); c.fill();
  }
  // バッター（後ろから見たすがた）。sw: {p: -1〜1, beta}
  function batterPose() {
    const C = ch(), m = C.hand, sw = st.sw, p = sw ? sw.p : -1, zb = (st.pitch ? st.pitch.zt : 0.9);
    const e = p < 0 ? sm(1 + p) : 1, f = p > 0 ? sm(p) : 0;
    const beta = sw && sw.hit ? sw.beta : 0;
    const th = rad(p < 0 ? lerp(-215, beta, Math.pow(e, 1.4)) : lerp(beta, 165, f)), el = rad(p < 0 ? lerp(62, -6, e) : lerp(-6, 38, f));
    const hd = p < 0 ? [lerp(-0.86, -0.71, e), lerp(-0.1, K.CY, e), lerp(1.34, zb + 0.07, e)] : [lerp(-0.71, -1.0, f), lerp(K.CY, 0.5, f), lerp(zb + 0.07, 1.5, f)];
    const dir = [Math.cos(el) * Math.cos(th), Math.cos(el) * Math.sin(th), Math.sin(el)], L = 0.86;
    return { m, hd, tip: [hd[0] + dir[0] * L, hd[1] + dir[1] * L, hd[2] + dir[2] * L], mid: [hd[0] + dir[0] * 0.3, hd[1] + dir[1] * 0.3, hd[2] + dir[2] * 0.3], e, f, col: C.col };
  }
  function drawBatter(c) {
    const B = batterPose(), m = B.m, X = p => [p[0] * m, p[1], p[2]], rot = B.e * 0.5 + B.f * 0.5;
    const hip = [-1.02, 0.2 + rot * 0.1, 0.95], shc = [-1.0, 0.18 + rot * 0.12, 1.43], head = [-0.99, 0.24 + rot * 0.1, 1.64];
    const sa = rad(lerp(90, -10, rot)), shA = [shc[0] + Math.cos(sa) * 0.2, shc[1] + Math.sin(sa) * 0.2, shc[2]], shB = [shc[0] - Math.cos(sa) * 0.2, shc[1] - Math.sin(sa) * 0.2, shc[2]];
    const seg = (a, b, col, w) => { const p = PR(X(a)), q = PR(X(b)); if (!p || !q) return; c.strokeStyle = col; c.lineWidth = Math.max(1.5, w * (p[2] + q[2]) / 2); c.lineCap = 'round'; c.beginPath(); c.moveTo(p[0], p[1]); c.lineTo(q[0], q[1]); c.stroke(); };
    const sh = PR(X([hip[0], hip[1], 0])); if (sh) { c.fillStyle = 'rgba(0,0,0,.28)'; c.beginPath(); c.ellipse(sh[0], sh[1], sh[2] * 0.5, sh[2] * 0.14, 0, 0, 6.3); c.fill(); }
    seg([-1.03, -0.3, 0.04], [-1.04, -0.12, 0.5], '#f1f5f9', 0.15); seg([-1.04, -0.12, 0.5], hip, '#f1f5f9', 0.17);
    seg([-1.03, 0.66 + B.e * 0.06, 0.04], [-1.02, 0.5, 0.5], '#f1f5f9', 0.15); seg([-1.02, 0.5, 0.5], hip, '#f1f5f9', 0.17);
    seg(hip, shc, B.col, 0.3); seg(shA, shB, B.col, 0.2);
    seg(shA, B.hd, B.col, 0.1); seg(shB, B.hd, B.col, 0.1);
    const hp = PR(X(head)); if (hp) { c.fillStyle = '#fcd9b6'; c.beginPath(); c.arc(hp[0], hp[1], hp[2] * 0.115, 0, 6.3); c.fill(); c.fillStyle = B.col; c.beginPath(); c.arc(hp[0], hp[1] - hp[2] * 0.02, hp[2] * 0.125, Math.PI * 0.95, Math.PI * 2.05); c.fill(); c.strokeStyle = 'rgba(255,255,255,.35)'; c.lineWidth = 1; c.beginPath(); c.arc(hp[0], hp[1] - hp[2] * 0.02, hp[2] * 0.09, Math.PI * 1.15, Math.PI * 1.5); c.stroke(); }
    seg(B.hd, B.mid, '#8b5a2b', 0.045); seg(B.mid, B.tip, '#c8955a', 0.07);
    const gp = PR(X(B.hd)); if (gp) { c.fillStyle = '#f8fafc'; c.beginPath(); c.arc(gp[0], gp[1], gp[2] * 0.055, 0, 6.3); c.fill(); }
    const tp = PR(X(B.tip)); if (tp && st.sw && st.sw.p > -0.6 && st.sw.p < 0.75 && !RM) { st.sw.tr = st.sw.tr || []; st.sw.tr.push([tp[0], tp[1]]); if (st.sw.tr.length > 9) st.sw.tr.shift(); const a = st.sw.tr; c.lineCap = 'round'; for (let i = 1; i < a.length; i++) { c.strokeStyle = 'rgba(255,255,255,' + (0.05 + 0.3 * i / a.length) + ')'; c.lineWidth = 3 + 7 * i / a.length; c.beginPath(); c.moveTo(a[i - 1][0], a[i - 1][1]); c.lineTo(a[i][0], a[i][1]); c.stroke(); } }
  }
  function ballNow() {
    if (st.mode === 'pitch' || st.mode === 'pass') return pitchPos(st.pitch, st.t / K.SLOW[st.lv]);
    if (st.mode === 'hitstop' && st.F) return [st.F.sx, st.F.sy, st.F.pts[0][3]];
    if ((st.mode === 'fly' || st.mode === 'result') && st.F) {
      const F = st.F, t = Math.min(st.t0f, F.Tvis), q = posAt(F, t);
      if (st.rollS > 0 && st.J) return [F.xe + st.J.ux * st.rollS, F.ye + st.J.uy * st.rollS, K.R];
      return [q[1], q[2], Math.max(q[3], 0.04)];
    }
    return null;
  }
  function drawBall(c, b) {
    const sh = PR([b[0], b[1], 0]); if (sh) { const r = clamp(sh[2] * K.R * 1.3, 1.5, 40); c.fillStyle = 'rgba(0,0,0,' + clamp(0.4 - b[2] * 0.008, 0.12, 0.4) + ')'; c.beginPath(); c.ellipse(sh[0], sh[1], r, r * 0.4, 0, 0, 6.3); c.fill(); }
    if (TRAIL.length > 1 && !RM) { c.lineCap = 'round'; for (let i = 1; i < TRAIL.length; i++) { const p = PR(TRAIL[i - 1]), q = PR(TRAIL[i]); if (!p || !q) continue; c.strokeStyle = 'rgba(254,240,138,' + (0.55 * i / TRAIL.length) + ')'; c.lineWidth = clamp(q[2] * K.R * 1.6, 1.5, 9) * i / TRAIL.length; c.beginPath(); c.moveTo(p[0], p[1]); c.lineTo(q[0], q[1]); c.stroke(); } }
    const p = PR(b); if (!p) return; const r = clamp(p[2] * K.R, 2.4, 60);
    if (r < 5) { const g = c.createRadialGradient(p[0], p[1], 0, p[0], p[1], r * 3.2); g.addColorStop(0, 'rgba(255,255,255,.55)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(p[0] - r * 3.2, p[1] - r * 3.2, r * 6.4, r * 6.4); }
    c.fillStyle = '#fff'; c.beginPath(); c.arc(p[0], p[1], r, 0, 6.3); c.fill();
    if (r > 4.5) { c.strokeStyle = '#dc2626'; c.lineWidth = Math.max(1, r * 0.13); const a = RM ? 0.6 : TT * 14; c.beginPath(); c.arc(p[0] - r * 0.75 * Math.cos(a), p[1] - r * 0.75 * Math.sin(a), r * 0.82, a - 0.75, a + 0.75); c.stroke(); c.beginPath(); c.arc(p[0] + r * 0.75 * Math.cos(a), p[1] + r * 0.75 * Math.sin(a), r * 0.82, a + Math.PI - 0.75, a + Math.PI + 0.75); c.stroke(); }
  }
  function drawMain() {
    const [W, H, c] = fit(cvM); camUp(W, H);
    c.save();
    if (st.shake > 0 && !RM) c.translate(Math.sin(TT * 95) * st.shake * 7, Math.cos(TT * 80) * st.shake * 5);
    drawScene(c, W, H);
    const aim = st.mode === 'idle' || st.mode === 'windup' || st.mode === 'pitch' || st.mode === 'pass' || st.mode === 'hitstop' || st.mode === 'miss';
    // 守る人
    const order = FLD.map((f, i) => i).sort((a, b) => st.fp[b][1] - st.fp[a][1]);
    for (const i of order) { const run = st.run && st.run.by === i && st.mode === 'fly'; person(c, st.fp[i][0], st.fp[i][1], 0, '#e2e8f0', { cap: '#1e3a8a', run, armL: run ? 1.2 : -1.9, armR: -1.3, jump: st.run && st.run.by === i && st.run.caught ? 0.25 * Math.max(0, 1 - (st.t || 0) * 3) : 0 }); }
    // ピッチャー
    { let o = { cap: '#7f1d1d' }; const w = st.mode === 'windup' ? clamp(st.t / st.wind, 0, 1) : st.mode === 'pitch' ? 1 + clamp(st.t / 0.35, 0, 1) : 0;
      if (w > 0 && w <= 1) { o.legUp = Math.sin(Math.min(1, w * 1.4) * Math.PI) * 0.22; o.leg = -o.legUp * 0.3; o.armR = lerp(-1.2, 2.6, sm(w)); o.armL = lerp(-1.9, 0.4, sm(w)); o.ball = true; }
      else if (w > 1) { o.armR = lerp(2.6, -1.9, sm(w - 1)); o.armL = -1.2; o.leg = 0.1; }
      else o.ball = st.mode === 'idle';
      person(c, 0, K.PD, 0.25, '#f1f5f9', o); }
    const b = ballNow(), front = b && aim && b[1] < 0.2;
    if (aim) {
      // ストライクゾーンと、打つ点の輪
      const zt = st.pitch ? st.pitch.zt : 0.9;
      c.globalAlpha = 0.5; for (const s of [[-0.216, 0.5, 0.216, 0.5], [0.216, 0.5, 0.216, 1.12], [0.216, 1.12, -0.216, 1.12], [-0.216, 1.12, -0.216, 0.5]]) line3(c, [s[0], K.CY, s[1]], [s[2], K.CY, s[3]], '#e2e8f0', 1); c.globalAlpha = 1;
      const q = PR([0, K.CY, zt]);
      if (q && st.mode === 'pitch' && st.ring && st.swingAt == null) {
        const s = K.SLOW[st.lv], rest = st.pitch.T * s - K.SWT - st.t, r0 = Math.max(9, q[2] * 0.11);
        c.strokeStyle = 'rgba(255,255,255,.95)'; c.lineWidth = 2.5; c.beginPath(); c.arc(q[0], q[1], r0, 0, 6.3); c.stroke();
        if (rest > -0.08) { const k = clamp(rest / Math.min(1.2, st.pitch.T * s - K.SWT), 0, 1); c.strokeStyle = rest < 0.05 ? '#4ade80' : '#facc15'; c.lineWidth = 3.5; c.beginPath(); c.arc(q[0], q[1], r0 * (1 + 3.2 * k), 0, 6.3); c.stroke(); }
      }
    }
    if (b && !front) drawBall(c, b);
    drawBatter(c);
    if (b && front) drawBall(c, b);
    // 当たった時の光
    if (st.flash > 0 && st.F && !RM) { const p = PR([st.F.sx, st.F.sy, st.F.pts[0][3]]); if (p) { const r = (1 - st.flash) * 130 + 16; c.strokeStyle = 'rgba(255,255,255,' + st.flash + ')'; c.lineWidth = 6 * st.flash; c.beginPath(); c.arc(p[0], p[1], r, 0, 6.3); c.stroke(); const g = c.createRadialGradient(p[0], p[1], 0, p[0], p[1], 70); g.addColorStop(0, 'rgba(255,255,220,' + st.flash * 0.9 + ')'); g.addColorStop(1, 'rgba(255,255,220,0)'); c.fillStyle = g; c.fillRect(p[0] - 70, p[1] - 70, 140, 140); } }
    // 粒
    for (const p of PART) { c.globalAlpha = clamp(p.life / p.max, 0, 1); c.fillStyle = p.col; if (p.rot != null) { c.save(); c.translate(p.x, p.y); c.rotate(p.rot); c.fillRect(-p.s / 2, -p.s / 4, p.s, p.s / 2); c.restore(); } else { c.beginPath(); c.arc(p.x, p.y, p.s, 0, 6.3); c.fill(); } }
    c.globalAlpha = 1;
    c.restore();
    // 文字
    const sc = W < 480 ? 0.82 : 1;
    if (st.pitch && st.mode !== 'idle') { const P = st.pitch, s = P.pt.n + '　時速' + P.pt.kmh + 'km', w = 20 + s.length * 12.5 * sc; c.fillStyle = 'rgba(2,6,23,.72)'; rr(c, 8, 8, w, 28, 8); c.fill(); txt(c, s, 18, 22.5, 13 * sc, '#f8fafc'); }
    if (st.derby) { const D = st.derby, s = (Math.min(D.i + 1, D.n)) + '/' + D.n + '球　🏠' + D.hr + '本　' + D.score + '点'; c.fillStyle = 'rgba(2,6,23,.72)'; rr(c, 8, H - 38, 22 + s.length * 12 * sc, 30, 8); c.fill(); txt(c, s, 18, H - 22.5, 13.5 * sc, '#fde047'); }
    if (st.info && (st.mode === 'hitstop' || st.mode === 'fly' || st.mode === 'miss' || st.mode === 'result')) { c.font = '800 ' + 12.5 * sc + 'px ' + FONT; const w = c.measureText(st.info).width + 20; c.fillStyle = 'rgba(2,6,23,.72)'; rr(c, W / 2 - w / 2, H - (st.derby ? 74 : 38), w, 28, 8); c.fill(); txt(c, st.info, W / 2, H - (st.derby ? 60 : 24), 12.5 * sc, '#bae6fd', 'center'); }
    if (st.mode === 'fly' && st.F && !st.rollS) { const b2 = ballNow(), d = Math.hypot(b2[0], b2[1]); txt(c, d.toFixed(0) + 'm', W - 14, H - 24, 22 * sc, '#fff', 'right'); }
    if (st.mode === 'idle' && !st.banner) { const s = st.derby ? '' : 'タップで投げてもらう'; if (s) { c.fillStyle = 'rgba(2,6,23,.6)'; const hw = Math.min(196, W - 128); rr(c, 8, 8, hw, 30, 15); c.fill(); txt(c, s, 8 + hw / 2, 23.5, hw < 190 ? 12 : 13.5, '#fff', 'center'); } }
    if (st.banner) {
      const B = st.banner, a = clamp((TT - B.t0) / 0.25, 0, 1), k = RM ? 1 : 0.6 + 0.4 * (1 - Math.pow(1 - a, 3)) + (a < 1 ? 0 : 0);
      const fs = Math.min(W * 0.105, 54) * k; c.globalAlpha = a; c.font = '900 ' + fs + 'px ' + FONT; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round';
      c.strokeStyle = 'rgba(2,6,23,.85)'; c.lineWidth = fs * 0.2; c.strokeText(B.text, W / 2, H * 0.36); c.fillStyle = B.col; c.fillText(B.text, W / 2, H * 0.36);
      if (B.sub) { const f2 = Math.min(W * 0.05, 22); c.font = '800 ' + f2 + 'px ' + FONT; c.lineWidth = f2 * 0.25; c.strokeText(B.sub, W / 2, H * 0.36 + fs * 0.85); c.fillStyle = '#fff'; c.fillText(B.sub, W / 2, H * 0.36 + fs * 0.85); }
      c.globalAlpha = 1;
    }
  }

  // ---------- 上から見た図・横から見た図 ----------
  function drawMap() {
    const [W, H, c] = fit(cvP); c.clearRect(0, 0, W, H); c.fillStyle = '#0b1220'; c.fillRect(0, 0, W, H);
    const Ht = H * 0.6, s = Math.min(W / 215, (Ht - 20) / 148), ox = W / 2, oy = Ht - 8, M = (x, y) => [ox + x * s, oy - y * s];
    // 上から
    c.fillStyle = '#12351f'; c.beginPath(); c.moveTo(ox, oy); for (let d = -45; d <= 45; d += 3) { const a = rad(d), p = M(...pol(fenceR(a), a)); c.lineTo(p[0], p[1]); } c.closePath(); c.fill();
    c.strokeStyle = '#facc15'; c.lineWidth = 2; c.beginPath(); for (let d = -45; d <= 45; d += 3) { const a = rad(d), p = M(...pol(fenceR(a), a)); if (d === -45) c.moveTo(p[0], p[1]); else c.lineTo(p[0], p[1]); } c.stroke();
    c.fillStyle = '#7c5a36'; c.beginPath(); DIRT.forEach((p, i) => { const q = M(p[0], p[1]); if (i) c.lineTo(q[0], q[1]); else c.moveTo(q[0], q[1]); }); c.closePath(); c.fill();
    c.fillStyle = '#1a5a30'; c.beginPath(); INGRASS.forEach((p, i) => { const q = M(p[0], p[1]); if (i) c.lineTo(q[0], q[1]); else c.moveTo(q[0], q[1]); }); c.closePath(); c.fill();
    c.strokeStyle = 'rgba(248,250,252,.8)'; c.lineWidth = 1.2; for (const sg of [-1, 1]) { const p = M(...pol(K.FL, sg * Q)); c.beginPath(); c.moveTo(ox, oy); c.lineTo(p[0], p[1]); c.stroke(); }
    c.strokeStyle = 'rgba(148,163,184,.3)'; c.setLineDash([3, 4]); for (const r of [50, 100]) { c.beginPath(); c.arc(ox, oy, r * s, -Math.PI * 0.75, -Math.PI * 0.25); c.stroke(); const p = M(...pol(r, Q)); txt(c, r + 'm', p[0] + 4, p[1], 10.5, '#94a3b8', 'left', false); } c.setLineDash([]);
    c.fillStyle = '#f8fafc'; for (const b of [[B1, B1], [0, 2 * B1], [-B1, B1], [0, 0]]) { const p = M(b[0], b[1]); c.fillRect(p[0] - 2.5, p[1] - 2.5, 5, 5); }
    for (let i = 0; i < FLD.length; i++) { const p = M(st.fp[i][0], st.fp[i][1]); c.fillStyle = '#93c5fd'; c.beginPath(); c.arc(p[0], p[1], 3.2, 0, 6.3); c.fill(); }
    { const p = M(...pol(K.FL, -Q)); txt(c, '両翼 ' + K.FL.toFixed(1) + 'm', clamp(p[0], 44, W - 44), p[1] - 12, 10.5, '#fef9c3', 'center'); const q = M(0, K.FC); txt(c, '中堅 ' + K.FC.toFixed(1) + 'm', q[0], q[1] - 10, 10.5, '#fef9c3', 'center'); }
    txt(c, 'レフト', M(-52, 62)[0], M(-52, 62)[1], 11, 'rgba(226,232,240,.75)', 'center'); txt(c, 'ライト', M(52, 62)[0], M(52, 62)[1], 11, 'rgba(226,232,240,.75)', 'center'); txt(c, 'センター', M(0, 96)[0], M(0, 96)[1], 11, 'rgba(226,232,240,.75)', 'center');
    txt(c, '上から見た図', 10, 14, 12, '#e2e8f0');
    for (const m of st.marks) { const p = M(clamp(m.x, -105, 105), clamp(m.y, -6, 146)); c.globalAlpha = 0.85; c.fillStyle = RCOL[m.res] || '#94a3b8'; c.beginPath(); c.arc(p[0], p[1], 3.6, 0, 6.3); c.fill(); } c.globalAlpha = 1;
    const F = st.F, tNow = F ? (st.mode === 'fly' ? Math.min(st.t0f, F.Tvis) : st.mode === 'hitstop' ? 0 : F.T) : 0;
    const path = (G2, col, dash, tmax, fn) => { c.strokeStyle = col; c.lineWidth = dash ? 1.8 : 2.6; c.setLineDash(dash || []); c.beginPath(); let k = 0; for (const q of G2.pts) { if (q[0] > tmax) break; const p = fn(q); if (k++) c.lineTo(p[0], p[1]); else c.moveTo(p[0], p[1]); } c.stroke(); c.setLineDash([]); };
    if (F) {
      if (st.comp) { path(st.comp.ns, '#94a3b8', [2, 4], 99, q => M(clamp(q[1], -105, 105), clamp(q[2], -6, 146))); path(st.comp.vc, '#38bdf8', [2, 4], 99, q => M(clamp(q[1], -105, 105), clamp(q[2], -6, 146))); }
      path(F, '#facc15', null, tNow, q => M(clamp(q[1], -105, 105), clamp(q[2], -6, 146)));
      const q = posAt(F, tNow), p = M(clamp(q[1], -105, 105), clamp(q[2], -6, 146)); c.fillStyle = '#fff'; c.beginPath(); c.arc(p[0], p[1], 4, 0, 6.3); c.fill();
    }
    // 横から
    const y0 = H - 26, x0 = 38, Hs = H - Ht - 44, allA = F ? Math.max(F.apex, st.comp ? st.comp.vc.apex : 0, st.comp ? st.comp.ns.apex : 0) : 0, allD = F ? Math.max(F.dist, st.comp ? st.comp.vc.dist : 0, st.comp ? st.comp.ns.dist : 0) : 0;
    const Xm = Math.max(140, allD * 1.06, allA * 1.12 * (W - x0 - 12) / Hs), ss = (W - x0 - 12) / Xm, S = (d, z) => [x0 + d * ss, y0 - z * ss];
    c.strokeStyle = '#334155'; c.lineWidth = 1; c.beginPath(); c.moveTo(0, Ht + 6); c.lineTo(W, Ht + 6); c.stroke();
    txt(c, '横から見た図（たて・よこ同じ縮尺）', 10, Ht + 22, 12, '#e2e8f0');
    c.strokeStyle = '#64748b'; c.lineWidth = 1.5; c.beginPath(); c.moveTo(x0, y0); c.lineTo(W - 8, y0); c.stroke();
    const stp = Xm > 260 ? 100 : 50; for (let d = 0; d <= Xm; d += stp) { const p = S(d, 0); c.fillStyle = '#64748b'; c.fillRect(p[0] - 0.5, y0, 1, 5); txt(c, d + 'm', p[0], y0 + 14, 10.5, '#94a3b8', 'center', false); }
    for (let z = 20; z * ss < Hs; z += 20) { const p = S(0, z); c.strokeStyle = 'rgba(148,163,184,.18)'; c.beginPath(); c.moveTo(x0, p[1]); c.lineTo(W - 8, p[1]); c.stroke(); txt(c, z + 'm', x0 - 5, p[1], 10.5, '#94a3b8', 'right', false); }
    if (F) {
      const hd = q => Math.hypot(q[1], q[2]);
      const Rf = fenceR(Math.atan2(F.xe, Math.max(0.01, F.ye))), fp = S(Rf, 0), fair = !(F.fence && !F.fence.fair) && Math.abs(Math.atan2(F.xe, Math.max(0.01, F.ye))) <= Q;
      if (fair) { c.strokeStyle = '#facc15'; c.lineWidth = 3; c.beginPath(); c.moveTo(fp[0], y0); c.lineTo(fp[0], y0 - Math.max(3, K.FH * ss)); c.stroke(); txt(c, 'フェンス ' + Rf.toFixed(0) + 'm', Math.min(fp[0], W - 50), y0 - K.FH * ss - 10, 10.5, '#fef9c3', 'center'); }
      if (st.comp) { path(st.comp.ns, '#94a3b8', [2, 4], 99, q => S(hd(q), q[3])); path(st.comp.vc, '#38bdf8', [2, 4], 99, q => S(hd(q), q[3])); }
      path(F, '#facc15', null, tNow, q => S(hd(q), q[3]));
      const q = posAt(F, tNow), p = S(hd(q), q[3]); c.fillStyle = '#fff'; c.beginPath(); c.arc(p[0], p[1], 4, 0, 6.3); c.fill();
      if (tNow >= F.apexT && F.apex > 3) { const a = posAt(F, F.apexT), ap = S(hd(a), a[3]); txt(c, '最高 ' + F.apex.toFixed(1) + 'm', clamp(ap[0], 50, W - 50), Math.max(Ht + 36, ap[1] - 11), 11, '#fde68a', 'center'); }
    }
  }

  // ---------- グラフ：角度と飛距離 ----------
  let chartData = null, chartKey = '';
  function chartCalc() {
    const h0 = EX.ground ? 0 : K.H0, v = EX.v / 3.6, key = [EX.v, EX.spin, h0].join('|'); if (key === chartKey) return chartData; chartKey = key;
    const A = [], a1 = [], a2 = [], a3 = []; for (let a = 0; a <= 80; a += 2) { A.push(a); a1.push(flight({ v, ang: a, spin: EX.spin, h0, open: true }).dist); a2.push(flight({ v, ang: a, spin: 0, h0, open: true }).dist); a3.push(flight({ v, ang: a, air: false, h0, open: true }).dist); }
    return (chartData = { A, a1, a2, a3, b1: bestAngle(v, EX.spin, true, h0), b2: bestAngle(v, 0, true, h0), b3: bestAngle(v, 0, false, h0) });
  }
  function drawChart() {
    const [W, H, c] = fit(cvC), D = chartCalc(); c.clearRect(0, 0, W, H); c.fillStyle = '#0b1220'; c.fillRect(0, 0, W, H);
    const x0 = 44, x1 = W - 12, y0 = H - 34, y1 = 30, mx = Math.max(...D.a3) * 1.08, X = a => x0 + (x1 - x0) * a / 80, Y = d => y0 - (y0 - y1) * d / mx;
    txt(c, '打球角度と飛距離（打球速度 時速' + EX.v + 'km）', 10, 15, 12, '#e2e8f0');
    const stp = mx > 320 ? 100 : 50; for (let d = 0; d <= mx; d += stp) { c.strokeStyle = 'rgba(148,163,184,.18)'; c.lineWidth = 1; c.beginPath(); c.moveTo(x0, Y(d)); c.lineTo(x1, Y(d)); c.stroke(); txt(c, d + 'm', x0 - 5, Y(d), 10.5, '#94a3b8', 'right', false); }
    for (let a = 0; a <= 80; a += 10) { txt(c, a + '°', X(a), y0 + 13, 10.5, '#94a3b8', 'center', false); } txt(c, '打球角度', (x0 + x1) / 2, H - 8, 10.5, '#94a3b8', 'center', false);
    { const p = Y(K.FC), q = Y(K.FL); c.setLineDash([5, 4]); c.strokeStyle = 'rgba(250,204,21,.45)'; c.beginPath(); c.moveTo(x0, p); c.lineTo(x1, p); c.moveTo(x0, q); c.lineTo(x1, q); c.stroke(); c.setLineDash([]); txt(c, '中堅のフェンス', x1 - 2, p - 8, 10, '#fde68a', 'right', false); txt(c, '両翼のフェンス', x1 - 2, q - 8, 10, '#fde68a', 'right', false); }
    const line = (arr, col, dash, lw) => { c.strokeStyle = col; c.lineWidth = lw; c.setLineDash(dash || []); c.beginPath(); arr.forEach((d, i) => { if (i) c.lineTo(X(D.A[i]), Y(d)); else c.moveTo(X(D.A[i]), Y(d)); }); c.stroke(); c.setLineDash([]); };
    line(D.a3, '#38bdf8', [3, 4], 2); line(D.a2, '#94a3b8', [3, 4], 2); line(D.a1, '#facc15', null, 3);
    const mark = (b, col, lab, dy) => { c.fillStyle = col; c.beginPath(); c.arc(X(b[0]), Y(b[1]), 4.5, 0, 6.3); c.fill(); txt(c, lab + ' ' + b[0].toFixed(1) + '°・' + b[1].toFixed(0) + 'm', clamp(X(b[0]), 70, W - 80), Y(b[1]) + dy, 11, col, 'center'); };
    mark(D.b3, '#7dd3fc', '空気なし', -12); mark(D.b2, '#cbd5e1', '回転なし', 14); mark(D.b1, '#fde047', 'いちばん飛ぶ', -12);
    c.strokeStyle = '#fb923c'; c.lineWidth = 1.5; c.beginPath(); c.moveTo(X(clamp(EX.ang, 0, 80)), y0); c.lineTo(X(clamp(EX.ang, 0, 80)), y1); c.stroke(); txt(c, '今 ' + EX.ang + '°', clamp(X(clamp(EX.ang, 0, 80)), 26, W - 26), y1 - 8, 10.5, '#fdba74', 'center');
    c.strokeStyle = '#64748b'; c.lineWidth = 1.5; c.beginPath(); c.moveTo(x0, y1); c.lineTo(x0, y0); c.lineTo(x1, y0); c.stroke();
  }
  // ---------- バレルゾーンの図 ----------
  function drawBarrel() {
    const [W, H, c] = fit(cvB); c.clearRect(0, 0, W, H); c.fillStyle = '#0b1220'; c.fillRect(0, 0, W, H);
    const x0 = 44, x1 = W - 12, y0 = H - 34, y1 = 28, vmin = 130, vmax = 200, amin = -10, amax = 60, X = v => x0 + (x1 - x0) * (v - vmin) / (vmax - vmin), Y = a => y0 - (y0 - y1) * (a - amin) / (amax - amin);
    txt(c, 'バレルゾーン（打球速度と打球角度）', 10, 14, 12, '#e2e8f0');
    const bands = [[-10, 10, 'ゴロ', 'rgba(148,163,184,.07)'], [10, 25, 'ライナー', 'rgba(56,189,248,.09)'], [25, 50, 'フライ', 'rgba(74,222,128,.08)'], [50, 60, 'ポップフライ', 'rgba(148,163,184,.07)']];
    for (const b of bands) { c.fillStyle = b[3]; c.fillRect(x0, Y(b[1]), x1 - x0, Y(b[0]) - Y(b[1])); txt(c, b[2], x0 + 6, (Y(b[0]) + Y(b[1])) / 2, 10.5, 'rgba(226,232,240,.6)', 'left', false); }
    c.fillStyle = 'rgba(239,68,68,.5)'; c.strokeStyle = '#f87171'; c.lineWidth = 1.5; c.beginPath(); const up = [], lo = [];
    for (let m = 98; m <= vmax / 3.6 / MPH + 0.01; m += 0.5) { const r = barrelRange(m), x = X(Math.min(vmax, m * MPH * 3.6)); up.push([x, Y(r[1])]); lo.unshift([x, Y(r[0])]); }
    up.concat(lo).forEach((p, i) => { if (i) c.lineTo(p[0], p[1]); else c.moveTo(p[0], p[1]); }); c.closePath(); c.fill(); c.stroke();
    txt(c, 'バレル', X(178), Y(28), 14, '#fee2e2', 'center');
    for (let v = 130; v <= 200; v += 10) { c.strokeStyle = 'rgba(148,163,184,.15)'; c.lineWidth = 1; c.beginPath(); c.moveTo(X(v), y0); c.lineTo(X(v), y1); c.stroke(); txt(c, v + '', X(v), y0 + 12, 10.5, '#94a3b8', 'center', false); }
    txt(c, '打球速度（時速km）　※98マイル＝約158km', (x0 + x1) / 2, H - 8, 10.5, '#94a3b8', 'center', false);
    for (let a = -10; a <= 60; a += 10) { txt(c, a + '°', x0 - 5, Y(a), 10.5, '#94a3b8', 'right', false); }
    { const x = X(98 * MPH * 3.6); c.setLineDash([4, 4]); c.strokeStyle = 'rgba(248,113,113,.7)'; c.beginPath(); c.moveTo(x, y0); c.lineTo(x, y1); c.stroke(); c.setLineDash([]); }
    c.strokeStyle = '#64748b'; c.lineWidth = 1.5; c.beginPath(); c.moveTo(x0, y1); c.lineTo(x0, y0); c.lineTo(x1, y0); c.stroke();
    for (const m of st.marks) { if (m.v == null) continue; const x = X(clamp(m.v * 3.6, vmin, vmax)), y = Y(clamp(m.ang, amin, amax)); c.strokeStyle = RCOL[m.res] || '#e2e8f0'; c.lineWidth = 2; c.beginPath(); c.arc(x, y, 4.5, 0, 6.3); c.stroke(); }
    { const x = X(clamp(EX.v, vmin, vmax)), y = Y(clamp(EX.ang, amin, amax)); c.fillStyle = '#fb923c'; c.beginPath(); c.moveTo(x, y - 7); c.lineTo(x + 6, y); c.lineTo(x, y + 7); c.lineTo(x - 6, y); c.closePath(); c.fill(); }
  }
  // ---------- たたく場所の絵 ----------
  function drawPad() {
    const c = cvPad.getContext('2d'), d = Math.min(2, window.devicePixelRatio || 1); if (cvPad.width !== 150 * d) { cvPad.width = 150 * d; cvPad.height = 150 * d; } c.setTransform(d, 0, 0, d, 0, 0);
    c.clearRect(0, 0, 150, 150); const sc = 1000, rb = K.R * sc, rB = K.RBAT * sc, cx = 86, cy = 70, psi = Math.asin(clamp(st.E / 100 / LIM, -0.98, 0.98)), bx = cx - Math.cos(psi) * (rb + rB), by = cy + Math.sin(psi) * (rb + rB);
    c.fillStyle = '#c8955a'; c.beginPath(); c.arc(bx, by, rB, 0, 6.3); c.fill(); c.strokeStyle = '#8b5a2b'; c.lineWidth = 1.5; c.stroke();
    c.fillStyle = '#fff'; c.strokeStyle = '#94a3b8'; c.beginPath(); c.arc(cx, cy, rb, 0, 6.3); c.fill(); c.stroke();
    c.strokeStyle = '#dc2626'; c.lineWidth = 1.5; c.beginPath(); c.arc(cx - rb * 0.9, cy, rb * 0.8, -0.7, 0.7); c.stroke(); c.beginPath(); c.arc(cx + rb * 0.9, cy, rb * 0.8, Math.PI - 0.7, Math.PI + 0.7); c.stroke();
    c.strokeStyle = 'rgba(100,116,139,.6)'; c.setLineDash([3, 3]); c.lineWidth = 1; c.beginPath(); c.moveTo(4, cy); c.lineTo(146, cy); c.stroke(); c.setLineDash([]);
    const S = swingCalc({ timingMs: 0, heightCm: st.E, pt: PT[0] });
    if (S.ok) { const a = rad(S.c.ang), L = 44, ex = cx + Math.cos(a) * L, ey = cy - Math.sin(a) * L; c.strokeStyle = '#2563eb'; c.fillStyle = '#2563eb'; c.lineWidth = 3; c.beginPath(); c.moveTo(cx, cy); c.lineTo(ex, ey); c.stroke(); c.beginPath(); c.moveTo(ex + Math.cos(a) * 8, ey - Math.sin(a) * 8); c.lineTo(ex + Math.cos(a + 2.5) * 7, ey - Math.sin(a + 2.5) * 7); c.lineTo(ex + Math.cos(a - 2.5) * 7, ey - Math.sin(a - 2.5) * 7); c.closePath(); c.fill(); }
    txt(c, '←バット', 4, 142, 10.5, '#64748b', 'left', false); txt(c, '打球→', 146, 142, 10.5, '#2563eb', 'right', false);
    const el = st.E === 0 ? 'ボールの中心' : (st.E > 0 ? '中心より ' + st.E.toFixed(1) + 'cm 下' : '中心より ' + (-st.E).toFixed(1) + 'cm 上');
    $('yhPadT').innerHTML = '<b style="display:inline;color:#1d4ed8">' + el + '</b>をたたく<br>' + (S.ok ? '→ 打球角度 約' + S.c.ang.toFixed(0) + '°（' + KIND[kindOf(S.c.ang)] + '）' : '→ 空振り');
  }

  // ---------- 進行 ----------
  const fmtDir = d => Math.abs(d) < 0.5 ? 'センター方向' : (d < 0 ? 'レフト' : 'ライト') + '方向へ' + Math.abs(d).toFixed(0) + '°';
  const fmtT = ms => Math.abs(ms) < 0.5 ? 'ぴったり' : (Math.abs(ms) / 1000).toFixed(3) + '秒 ' + (ms < 0 ? '早い' : 'おそい');
  function setBanner(text, col, sub) { st.banner = { text, col, sub, t0: TT }; }
  function pickPitch() { if (st.ptSel !== 'mix') return PT.find(p => p.k === st.ptSel) || PT[0]; const r = R0(); return PT[r < 0.4 ? 0 : r < 0.65 ? 1 : r < 0.87 ? 2 : 3]; }
  function startPitch(key, zt) {
    if (st.mode !== 'idle') return false;
    const pt = key ? (PT.find(p => p.k === key) || PT[0]) : pickPitch();
    st.pitch = pitchSim(pt, zt == null ? Math.round((0.72 + R0() * 0.34) * 100) / 100 : zt);
    st.mode = 'windup'; st.t = 0; st.wind = RM ? 0.5 : K.WIND; st.swingAt = null; st.sw = null; st.banner = null; st.F = null; st.J = null; st.comp = null; st.rollS = 0; st.info = ''; st.replay = false; st.src = 'game';
    TRAIL.length = 0; st.fp = FLD.map(f => [f.x, f.y]); st.run = null; st.pc++; ui(); return true;
  }
  function doSwing() {
    if ((st.mode !== 'pitch' && st.mode !== 'pass') || st.swingAt != null) return false;
    st.swingAt = st.t; st.sw = { p: -1, hit: false, beta: 0 }; snd('whoosh'); return true;
  }
  function act() { if (st.mode === 'idle') { if (!st.derby) startPitch(); } else if (st.mode === 'windup') { /* まだ投げていない */ } else doSwing(); }
  function resolve() {   // ボールが打つ点にとどいた
    const s = K.SLOW[st.lv], P = st.pitch, C = ch();
    if (st.swingAt == null) { st.mode = 'pass'; return; }
    const ms = (st.swingAt + K.SWT - P.T * s) / s * 1000 + C.late;
    const c = contact({ vp: P.vp, desc: P.desc, mph: C.mph, att: C.att, E: st.E / 100, beta: betaOf(C, ms), hand: C.hand });
    st.timing = ms;
    if (!c) { whiff(Math.abs(betaOf(C, ms)) > K.BMAX ? 'タイミングが ' + fmtT(ms) + '（バットが当たらない）' : 'バットがボールの' + (st.E > 0 ? '下' : '上') + 'を通った'); return; }
    launch(c, P.zt, ms);
  }
  function whiff(info) { st.mode = 'miss'; st.info = info; st.tm = 0; finish({ res: 'miss' }); snd('pop'); }
  function launch(c, h0, ms, src) {
    const F = flight({ v: c.v, ang: c.ang, dir: c.dir, w: c.w, spin: c.spin, h0, y0: src === 'exp' ? 0 : K.CY, air: c.air });
    st.F = F; st.J = judge(F); st.hit = c; st.src = src || 'game'; st.timing = ms;
    st.comp = (c.air === false) ? null : { ns: flight({ v: c.v, ang: c.ang, dir: c.dir, spin: 0, h0, y0: F.sy }), vc: flight({ v: c.v, ang: c.ang, dir: c.dir, air: false, h0, y0: F.sy }) };
    if (st.sw) { st.sw.hit = true; st.sw.beta = c.beta || 0; st.sw.p = 0; } else st.sw = { p: 0, hit: true, beta: c.beta || 0 };
    st.mode = 'hitstop'; st.t = 0; st.t0f = 0; st.flash = 1; st.shake = clamp((c.v * 3.6 - 90) / 90, 0.15, 1); st.rollS = 0; st.ts = st.slowFly ? 0.35 : 1; TRAIL.length = 0;
    st.info = (ms != null ? 'タイミング ' + fmtT(ms) + '　' : '') + '時速' + (c.v * 3.6).toFixed(0) + 'km・' + c.ang.toFixed(0) + '°';
    const J = st.J; st.run = J.by >= 0 ? { by: J.by, caught: false, from: [FLD[J.by].x, FLD[J.by].y], to: J.res === 'gout' ? [F.sx + J.ux * J.sOut, F.sy + J.uy * J.sOut] : [F.xe, F.ye] } : null;
    snd('crack'); if (!RM) for (let i = 0; i < 14; i++) spark(); $('yhReplay').disabled = true; return F;
  }
  function spark() { const p = PR([st.F.sx, st.F.sy, st.F.pts[0][3]]); if (!p) return; const a = Math.random() * 6.28, v = 80 + Math.random() * 260; PART.push({ x: p[0], y: p[1], vx: Math.cos(a) * v, vy: Math.sin(a) * v - 60, g: 300, life: 0.35 + Math.random() * 0.3, max: 0.65, col: Math.random() < 0.5 ? '#fde047' : '#fff', s: 1.5 + Math.random() * 2.2 }); }
  function firework(x, y) { const col = ['#fde047', '#f87171', '#60a5fa', '#4ade80', '#f472b6', '#fff'][Math.floor(Math.random() * 6)]; for (let i = 0; i < 34; i++) { const a = i / 34 * 6.28, v = 70 + Math.random() * 110; PART.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, g: 60, life: 0.9 + Math.random() * 0.5, max: 1.4, col, s: 2 + Math.random() * 1.4 }); } }
  function confetti() { for (let i = 0; i < 70; i++) PART.push({ x: Math.random() * VW, y: -10 - Math.random() * 80, vx: (Math.random() - 0.5) * 60, vy: 70 + Math.random() * 130, g: 30, life: 2.4 + Math.random(), max: 3.4, col: CCOL[Math.floor(Math.random() * 7)], s: 6 + Math.random() * 5, rot: Math.random() * 6.28, vr: (Math.random() - 0.5) * 9 }); }
  function finish(o) {   // 1球の結果が出た
    const F = st.F, J = st.J, res = o ? o.res : J.res, c = st.hit;
    if (!st.replay) {
      if (st.src === 'game') { st.n++; if (res === 'hr') st.hr++; }
      if (F && res !== 'miss' && res !== 'look') { st.marks.push({ x: F.xe, y: F.ye, res, v: F.v0, ang: F.ang }); if (st.marks.length > 60) st.marks.shift(); }
      let pts = 0; if (st.derby && st.src === 'game') { const D = st.derby; if (res === 'hr') { pts = Math.round(F.dist); D.hr++; D.longest = Math.max(D.longest, F.dist); } else if (isHit(res)) pts = 10; D.score += pts; D.log.push({ res, dist: F && res !== 'miss' && res !== 'look' ? F.dist : 0, pts }); }
      st.last = { res, text: RES[res], pts, dist: F && res !== 'miss' && res !== 'look' ? F.dist : null, v: c && res !== 'miss' && res !== 'look' ? c.v : null, ang: c ? c.ang : null, dir: c ? c.dir : null, hang: F ? F.T : null, apex: F ? F.apex : null, rpm: c ? c.rpm : null, timing: st.timing, barrel: !!(c && F && res !== 'miss' && res !== 'look' && isBarrel(c.v, c.ang)), pitch: st.pitch && st.src === 'game' ? st.pitch.pt.n : null, src: st.src, ch: ch().n };
    }
    if (res === 'hr') { setBanner('ホームラン！', '#fde047', F.dist.toFixed(1) + 'm'); st.cheer = 1; st.board = F.dist.toFixed(1) + 'm'; st.board2 = 'HOME RUN'; snd('cheer'); if (!RM) { confetti(); for (let i = 0; i < 5; i++) setTimeout(() => firework(VW * (0.15 + Math.random() * 0.7), VH * (0.08 + Math.random() * 0.25)), i * 260); } }
    else if (res === 'miss') setBanner('空振り', '#e2e8f0');
    else if (res === 'look') setBanner('見送り', '#e2e8f0');
    else if (res === 'foul') { setBanner('ファウル', '#facc15'); snd('oh'); }
    else if (isHit(res)) { setBanner(res === 'fence' ? 'フェンス直撃！' : KIND[J.type] + 'のヒット！', '#4ade80', F.dist.toFixed(1) + 'm'); st.cheer = 0.5; st.board = F.dist.toFixed(1) + 'm'; st.board2 = 'HIT'; snd('cheer'); }
    else { setBanner(RES[res], '#cbd5e1', FLD[J.by] ? FLD[J.by].n + 'がとった' : ''); if (st.run) st.run.caught = true; snd('pop'); }
    if (res !== 'miss') { st.mode = 'result'; st.t = 0; }
    $('yhReplay').disabled = !(F && res !== 'miss' && res !== 'look');
    showResult(); ui(); drawMap(); drawBarrel();
  }
  function nextAfter() {
    st.banner = null; st.mode = 'idle'; st.t = 0; st.sw = null; st.info = ''; st.cheer = 0; st.rollS = 0;
    if (st.derby) { const D = st.derby; if (st.src === 'game' && !st.replay) D.i++; if (D.i >= D.n) endDerby(); else { st.replay = false; startPitch(); } }
    st.replay = false; ui();
  }
  function startDerby(list) { if (st.derby) return; st.mode = 'idle'; st.banner = null; st.derby = { i: 0, n: 10, score: 0, hr: 0, longest: 0, log: [], list: list || null }; st.lastDerby = null; st.marks = []; R0 = rng(Date.now() & 0xffffff); ui(); startPitch(list ? list[0] : null); }
  function endDerby() {
    const D = st.derby; st.derby = null; st.lastDerby = { score: D.score, hr: D.hr, longest: D.longest, log: D.log };
    const nb = D.score > st.best.score; if (nb) st.best.score = D.score; st.best.hr = Math.max(st.best.hr, D.hr); st.best.longest = Math.max(st.best.longest, D.longest); saveBest();
    setBanner(D.score + '点', '#fde047', 'ホームラン' + D.hr + '本' + (nb ? '・ベスト更新！' : '')); st.cheer = nb ? 1 : 0.4; if (nb && !RM) confetti(); st.bt = 3.2;
    $('yhNote').innerHTML = '🏆 ホームラン競争の結果：<b>' + D.score + '点</b>（ホームラン' + D.hr + '本' + (D.longest ? '・最長' + D.longest.toFixed(1) + 'm' : '') + '）。' + (nb ? 'ベスト記録を更新しました！' : 'ベストは' + st.best.score + '点です。') + '　点数は、ホームランが飛距離（m）と同じ点、ヒットが10点です。';
  }
  function stopDerby() { st.derby = null; ui(); }

  let last = 0;
  function tick(dt) {
    const pm = st.mode; tick0(dt); if (st.mode !== pm) ui();
  }
  function tick0(dt) {
    TT += dt;
    if (st.shake > 0) st.shake = Math.max(0, st.shake - dt * 2.4); if (st.flash > 0) st.flash = Math.max(0, st.flash - dt * 3.2);
    if (st.cheer > 0 && st.mode === 'idle') st.cheer = Math.max(0, st.cheer - dt * 0.5);
    if (st.bt > 0) { st.bt -= dt; if (st.bt <= 0 && st.mode === 'idle') st.banner = null; }
    for (let i = PART.length - 1; i >= 0; i--) { const p = PART[i]; p.life -= dt; if (p.life <= 0) { PART.splice(i, 1); continue; } p.vy += p.g * dt; p.x += p.vx * dt; p.y += p.vy * dt; if (p.rot != null) p.rot += p.vr * dt; }
    if (st.sw && st.mode !== 'hitstop') { const sw = st.sw; if (sw.p < 0 && !sw.hit) sw.p = Math.min(0.0001, sw.p + dt / K.SWT); else sw.p = Math.min(1, sw.p + dt / (st.mode === 'fly' && st.ts < 1 ? 0.6 : 0.26)); }
    const s = K.SLOW[st.lv];
    if (st.mode === 'windup') { st.t += dt; if (st.t >= st.wind) { st.mode = 'pitch'; st.t = 0; } }
    else if (st.mode === 'pitch') { st.t += dt; if (st.t >= st.pitch.T * s) { st.t = st.pitch.T * s; resolve(); if (st.mode === 'pass' || st.mode === 'miss') st.t = st.pitch.T * s; } }
    else if (st.mode === 'pass') { st.t += dt; if (st.swingAt != null) { st.timing = (st.swingAt + K.SWT - st.pitch.T * s) / s * 1000 + ch().late; whiff('ふりおくれ（' + fmtT(st.timing) + '）'); } else if (st.t >= st.pitch.T * s + 0.4) { st.mode = 'miss'; st.tm = 0; st.info = 'ふらなかった'; st.timing = null; st.hit = null; finish({ res: 'look' }); st.mode = 'miss'; snd('pop'); } }
    else if (st.mode === 'miss') { st.t += dt; st.tm += dt; if (st.tm >= 1.5) nextAfter(); }
    else if (st.mode === 'hitstop') { st.t += dt; if (st.t >= (RM ? 0.02 : 0.13)) { st.mode = 'fly'; st.t = 0; st.t0f = 0; } }
    else if (st.mode === 'fly') {
      const F = st.F, J = st.J; st.t += dt; st.t0f += dt * st.ts;
      if (st.t0f < F.Tvis) { const q = posAt(F, st.t0f); TRAIL.push([q[1], q[2], q[3]]); if (TRAIL.length > 22) TRAIL.shift(); }
      if (st.run) { const k = sm(clamp((st.t0f - K.FREACT * 0.5) / Math.max(0.3, (J.res === 'gout' ? F.T + 0.6 : F.T) - K.FREACT * 0.5), 0, 1)); st.fp[st.run.by] = [lerp(st.run.from[0], st.run.to[0], k), lerp(st.run.from[1], st.run.to[1], k)]; }
      if (st.t0f >= F.Tvis) {
        if (J.type === 'g' && (J.res === 'gout' || J.res === 'ghit')) { const tau = 1.3, e = st.t0f - F.T, v0 = Math.max(4, K.GROLL * F.vhEnd), sMax = J.res === 'gout' ? Math.max(0, J.sOut - J.dl) : 1e9; st.rollS = Math.min(sMax, v0 * tau * (1 - Math.exp(-e / tau))); if (st.rollS >= sMax - 0.01 || e > 1.6) finish(); }
        else finish();
      }
    }
    else if (st.mode === 'result') { st.t += dt; if (st.t >= (st.last && st.last.res === 'hr' && !RM ? 2.8 : 1.8)) { if (st.derby || st.src !== 'game' || true) nextAfter(); } }
    // カメラ
    let tc, tt, tz = 1;
    const b = ballNow();
    if ((st.mode === 'fly' || st.mode === 'result') && st.F && b) {
      const F = st.F, d = rad(F.dir), hx = Math.sin(d), hy = Math.cos(d), dist = Math.hypot(b[0], b[1]), back = 22 + Math.min(26, dist * 0.22) - (st.replay ? 9 : 0);
      tc = [b[0] - hx * back, b[1] - hy * back, Math.max(4, b[2] * 0.55 + 7)]; tt = [b[0] + hx * 22, b[1] + hy * 22, Math.max(0.5, b[2] * 0.5)]; tz = 0.95;
    } else { const m = ch().hand; tc = [0.5 * m, -5.4, 2.35]; tt = [0, 16, 0.85]; tz = VW < 480 ? 0.86 : 1; }
    const k = (st.mode === 'fly' || st.mode === 'result') ? 1 - Math.exp(-dt * (RM ? 9 : 3.4)) : 1 - Math.exp(-dt * 9);
    for (let i = 0; i < 3; i++) { cam.C[i] = lerp(cam.C[i], tc[i], k); cam.T[i] = lerp(cam.T[i], tt[i], k); } cam.zoom = lerp(cam.zoom, tz, k);
  }
  function loop(ts) {
    const dt = Math.min(0.05, (ts - last) / 1000 || 0); last = ts;
    if (!document.hidden && !st.paused) { tick(dt); drawMain(); if (st.mode === 'fly' || st.mode === 'hitstop') drawMap(); }
    requestAnimationFrame(loop);
  }

  // ---------- 画面の文字 ----------
  const set = (id, s) => { const e = $(id); if (e) e.textContent = s; };
  function showResult() {
    const L = st.last; if (!L) return;
    if (L.dist == null) { set('rDist', '—'); set('rV', '—'); set('rAng', '—'); set('rHang', '—'); }
    else {
      set('rDist', L.dist.toFixed(1) + 'm'); set('rDistS', L.res === 'fence' ? 'フェンスに当たるまで' : L.src === 'exp' ? '打った所から落ちた所まで' : '本塁から落ちた所まで');
      set('rV', '時速' + (L.v * 3.6).toFixed(0) + 'km'); set('rVS', '秒速' + L.v.toFixed(1) + 'm・' + (L.v / MPH).toFixed(0) + 'マイル');
      set('rAng', L.ang.toFixed(1) + '°'); set('rAngS', KIND[kindOf(L.ang)] + '・' + fmtDir(L.dir));
      set('rHang', L.hang.toFixed(2) + '秒'); set('rHangS', '最高の高さ ' + L.apex.toFixed(1) + 'm');
    }
    let s = '<b>' + L.text + '</b>';
    if (L.res === 'miss' || L.res === 'look') s += '　' + (st.info || '') + '。' + (L.timing != null && L.res === 'miss' ? 'タイミングのずれは、本当の時間で' + fmtT(L.timing) + 'でした。' : '');
    else {
      if (L.timing != null) s += '　タイミング：<b>' + fmtT(L.timing) + '</b>' + (Math.abs(L.timing) >= 0.5 ? '（' + (L.timing < 0 ? '早い→引っぱり方向' : 'おそい→流し方向') + '）' : '') + '。';
      s += '　打球は' + fmtDir(L.dir) + '、角度' + L.ang.toFixed(0) + '°の' + KIND[kindOf(L.ang)] + '。回転は毎分' + (Math.round(L.rpm / 10) * 10) + '回転。';
      if (L.barrel) s += '　🔥 <b>バレル</b>（長打になりやすい速度と角度）です。';
      if (L.res === 'foul') s += '　ファウルラインの外（左右45°より外）に飛びました。';
      if (st.comp && st.F) s += '　同じ打ち方で、回転なしなら' + st.comp.ns.dist.toFixed(0) + 'm、空気なしなら' + st.comp.vc.dist.toFixed(0) + 'm飛びます。';
      if (L.src === 'exp' && st.hit && st.hit.air === false) { const v = L.v, a = rad(L.ang), h0 = st.F.pts[0][3], th = v * Math.cos(a) / G * (v * Math.sin(a) + Math.sqrt(Math.pow(v * Math.sin(a), 2) + 2 * G * h0)); s += '　空気なしの式で計算すると' + th.toFixed(1) + 'm' + (h0 === 0 ? '（v²sin2θ÷g）' : '（高さ' + h0.toFixed(2) + 'mから打つ場合の式）') + 'で、シミュレーターの結果と' + (Math.abs(th - L.dist) < 0.06 ? '同じです ✅' : '少しちがいます') + '。'; }
    }
    $('yhNote').innerHTML = s;
  }
  function ui() {
    const D = st.derby, a = $('yhAct');
    a.textContent = st.mode === 'idle' ? (D ? '⚾ 次の球を待つ…' : '⚾ 投げてもらう') : st.mode === 'windup' ? '⚾ かまえて…' : (st.mode === 'pitch' || st.mode === 'pass') ? '🏏 ふる！' : '…';
    $('yhDerby').textContent = D ? '⏹ ホームラン競争をやめる' : '🏆 ホームラン競争（10球）';
    $('yhStat').textContent = D ? 'ホームラン競争：' + Math.min(D.i + 1, D.n) + '球目／10球　ホームラン ' + D.hr + '本　' + D.score + '点　（ベスト ' + st.best.score + '点）'
      : 'これまで ' + st.n + '球　ホームラン ' + st.hr + '本　／　ホームラン競争のベスト：' + (st.best.score ? st.best.score + '点（1回で最多' + st.best.hr + '本・最長' + st.best.longest.toFixed(1) + 'm）' : 'まだありません');
    document.querySelectorAll('#yhChar button').forEach((b, i) => b.classList.toggle('on', i === st.ch));
    document.querySelectorAll('#yhPt button').forEach(b => b.classList.toggle('on', b.dataset.k === st.ptSel));
    document.querySelectorAll('#yhLv button').forEach(b => b.classList.toggle('on', +b.dataset.l === st.lv));
    const C = ch(); $('yhCharT').innerHTML = '<b>' + C.n + '</b>（' + C.t + '）：' + C.d + '　バットの速さ 時速' + (C.mph * MPH * 3.6).toFixed(0) + 'km。※このページだけのオリジナルの選手です。';
  }
  function labels() {
    set('vT', Math.abs(X.T) < 0.25 ? 'ぴったり' : (Math.abs(X.T) / 1000).toFixed(4).replace(/0$/, '') + '秒 ' + (X.T < 0 ? '早い' : 'おそい'));
    set('vE', X.E === 0 ? 'ボールの中心' : (X.E > 0 ? '中心より' + X.E.toFixed(1) + 'cm下' : '中心より' + (-X.E).toFixed(1) + 'cm上'));
    const pt = st.ptSel === 'mix' ? PT[0] : PT.find(p => p.k === st.ptSel), S = swingCalc({ timingMs: X.T + ch().late * 0, heightCm: X.E, pt });
    $('yhSwOut').innerHTML = (S.ok ? '打球速度 <b>時速' + (S.c.v * 3.6).toFixed(0) + 'km</b>　角度 <b>' + S.c.ang.toFixed(1) + '°</b>（' + KIND[kindOf(S.c.ang)] + '）　向き <b>' + fmtDir(S.c.dir) + '</b>　回転 毎分' + (Math.round(S.c.rpm / 10) * 10) + '回転<br>→ <b>' + RES[S.J.res] + '</b>（飛距離 ' + S.F.dist.toFixed(1) + 'm）' + (isBarrel(S.c.v, S.c.ang) ? '　🔥バレル' : '')
      : '<b>空振り</b>（バットがボールに当たりません）') + '<br><small>' + ch().n + '・' + pt.n + '（打つ点で時速' + (S.P.vp * 3.6).toFixed(0) + 'km）。バットの向きのずれ ' + Math.abs(betaOf(ch(), X.T)).toFixed(0) + '°</small>';
    set('vV', '時速' + EX.v + 'km（' + (EX.v / 3.6 / MPH).toFixed(0) + 'マイル）'); set('vA', EX.ang.toFixed(1) + '°'); set('vD', fmtDir(EX.dir)); set('vS', '毎分' + EX.spin + '回転');
    const h0 = EX.ground ? 0 : K.H0, F = flight({ v: EX.v / 3.6, ang: EX.ang, dir: EX.dir, spin: EX.spin, air: EX.air, h0 }), J = judge(F), D = chartCalc();
    $('yhExOut').innerHTML = '飛距離 <b>' + F.dist.toFixed(1) + 'm</b>　滞空時間 <b>' + F.T.toFixed(2) + '秒</b>　最高の高さ ' + F.apex.toFixed(1) + 'm　→ <b>' + RES[J.res] + '</b>' + (isBarrel(EX.v / 3.6, EX.ang) ? '　🔥バレル' : '') +
      '<br><small>この速さ・回転でいちばん飛ぶ角度：' + (EX.air ? '約' + D.b1[0].toFixed(1) + '°（' + D.b1[1].toFixed(0) + 'm）' : D.b3[0].toFixed(1) + '°（' + D.b3[1].toFixed(0) + 'm）') + '。打つ高さ ' + h0.toFixed(2) + 'm。' + (EX.air ? '' : '空気なしでは回転の力もはたらきません。') + '</small>';
    drawChart(); drawBarrel();
  }

  // ---------- 操作 ----------
  CHS.forEach((C, i) => { const b = document.createElement('button'); b.type = 'button'; b.innerHTML = '<i style="background:' + C.col + '"></i><span>' + C.n + '<br><small>' + C.t + '</small></span>'; b.addEventListener('click', () => { if (st.mode !== 'idle' && st.mode !== 'result') return; st.ch = i; st.E = C.aim; $('fAim').value = C.aim; drawPad(); ui(); labels(); }); $('yhChar').appendChild(b); });
  [{ k: 'mix', n: 'まぜる' }].concat(PT).forEach(p => { const b = document.createElement('button'); b.type = 'button'; b.dataset.k = p.k; b.textContent = p.n + (p.kmh ? '（' + p.kmh + 'km）' : ''); b.addEventListener('click', () => { st.ptSel = p.k; ui(); labels(); }); $('yhPt').appendChild(b); });
  ['やさしい', 'ふつう', 'むずかしい', '本物の速さ'].forEach((n, i) => { const b = document.createElement('button'); b.type = 'button'; b.dataset.l = i; b.textContent = n + (K.SLOW[i] > 1 ? '（' + K.SLOW[i] + '倍スロー）' : '（スローなし）'); b.addEventListener('click', () => { if (st.mode === 'pitch' || st.mode === 'pass') return; st.lv = i; ui(); }); $('yhLv').appendChild(b); });
  EXP.forEach(p => { const b = document.createElement('button'); b.type = 'button'; b.textContent = p.n; b.addEventListener('click', () => { EX.v = p.v; EX.ang = p.ang; EX.dir = p.dir; EX.spin = p.spin; EX.air = p.air; EX.ground = !!p.ground; syncEx(); labels(); }); $('yhEx').appendChild(b); });
  function syncEx() { $('eV').value = EX.v; $('eA').value = EX.ang; $('eD').value = EX.dir; $('eS').value = EX.spin; $('eAir').checked = EX.air; $('eGround').checked = EX.ground; }
  cvM.addEventListener('pointerdown', e => { if (e.button) return; act(); });
  $('yhAct').addEventListener('pointerdown', e => { if (e.button) return; e.preventDefault(); act(); });
  $('yhAct').addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); act(); } });
  document.addEventListener('keydown', e => { if (e.code !== 'Space' || e.repeat) { if (e.code === 'Space') e.preventDefault(); return; } const t = e.target && e.target.tagName; if (t === 'INPUT' || t === 'TEXTAREA' || t === 'SELECT' || t === 'A' || t === 'SUMMARY' || (t === 'BUTTON' && e.target.id !== 'yhAct')) return; const r = cvM.getBoundingClientRect(); if (r.bottom < 0 || r.top > innerHeight) return; e.preventDefault(); act(); });
  $('yhDerby').addEventListener('click', () => { if (st.derby) stopDerby(); else if (st.mode === 'idle' || st.mode === 'result') { st.mode = 'idle'; startDerby(); } });
  $('yhReplay').addEventListener('click', () => replay());
  function replay() { if (!st.F || (st.mode !== 'idle' && st.mode !== 'result')) return false; st.replay = true; st.banner = null; st.mode = 'fly'; st.t = 0; st.t0f = 0; st.ts = 0.3; st.rollS = 0; TRAIL.length = 0; st.sw = { p: 0, hit: true, beta: (st.hit && st.hit.beta) || 0 }; st.fp = FLD.map(f => [f.x, f.y]); if (st.run) st.run.caught = false; return true; }
  $('fAim').addEventListener('input', e => { st.E = +e.target.value; drawPad(); });
  $('oRing').addEventListener('change', e => { st.ring = e.target.checked; }); $('oSlow').addEventListener('change', e => { st.slowFly = e.target.checked; });
  $('oSound').addEventListener('change', e => { st.sound = e.target.checked; if (st.sound) snd('pop'); });
  $('yhClear').addEventListener('click', () => { st.marks = []; drawMap(); drawBarrel(); });
  $('xT').addEventListener('input', e => { X.T = +e.target.value; labels(); }); $('xE').addEventListener('input', e => { X.E = +e.target.value; labels(); });
  for (const [id, k] of [['eV', 'v'], ['eA', 'ang'], ['eD', 'dir'], ['eS', 'spin']]) $(id).addEventListener('input', e => { EX[k] = +e.target.value; labels(); });
  $('eAir').addEventListener('change', e => { EX.air = e.target.checked; labels(); }); $('eGround').addEventListener('change', e => { EX.ground = e.target.checked; labels(); });
  function goView() { const r = $('yhWrap').getBoundingClientRect(); if (r.top < 0 || r.bottom > innerHeight) $('yhWrap').scrollIntoView({ behavior: RM ? 'auto' : 'smooth', block: 'center' }); }
  function hitNow(c, h0, ms, src) { if (st.derby || (st.mode !== 'idle' && st.mode !== 'result')) return null; st.banner = null; st.replay = false; st.pitch = src === 'exp' ? null : st.pitch; st.sw = null; st.fp = FLD.map(f => [f.x, f.y]); return launch(c, h0, ms, src); }
  $('yhSwGo').addEventListener('click', () => { const pt = st.ptSel === 'mix' ? PT[0] : PT.find(p => p.k === st.ptSel), S = swingCalc({ timingMs: X.T, heightCm: X.E, pt }); if (st.derby || (st.mode !== 'idle' && st.mode !== 'result')) return; if (!S.ok) { $('yhSwOut').innerHTML += '<br>空振りなので、打球は飛びません。'; return; } st.pitch = S.P; hitNow(S.c, S.P.zt, X.T, 'swing'); goView(); });
  $('yhExGo').addEventListener('click', () => { if (hitNow({ v: EX.v / 3.6, ang: EX.ang, dir: EX.dir, spin: EX.spin, air: EX.air, rpm: EX.air ? EX.spin : EX.spin, beta: 0 }, EX.ground ? 0 : K.H0, null, 'exp')) goView(); });
  function shareText() {
    if (st.lastDerby) return '⚾ ホームラン競争（10球）で ' + st.lastDerby.score + '点！ ホームラン' + st.lastDerby.hr + '本' + (st.lastDerby.longest ? '・最長' + st.lastDerby.longest.toFixed(1) + 'm' : '') + '。当てる角度とタイミングで、打球はどこへ飛ぶ？';
    const L = st.last; if (!L || L.dist == null) return '⚾ 当てる角度とタイミングで、打球はどこへ飛ぶ？ タップで打って、ホームランのしくみをたしかめよう。';
    return '⚾ ' + L.text + ' 飛距離' + L.dist.toFixed(1) + 'm（打球速度 時速' + (L.v * 3.6).toFixed(0) + 'km・角度' + L.ang.toFixed(0) + '°・滞空' + L.hang.toFixed(1) + '秒）。当てる角度とタイミングで、打球はどこへ飛ぶ？';
  }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });
  let rz = 0; window.addEventListener('resize', () => { cancelAnimationFrame(rz); rz = requestAnimationFrame(() => { drawMap(); drawChart(); drawBarrel(); }); });

  // ---------- はじめる ----------
  $('fAim').value = st.E; X.E = 2; syncEx(); drawPad(); ui(); labels(); drawMap();
  requestAnimationFrame(loop);
  const r3 = v => Math.round(v * 1000) / 1000;
  window.__t = {
    K, RES, CHS, PT,
    // 打球を計算して返す（画面は変えない）。v は時速km。{v, angle, dir, spin, air, lift, h0, y0}
    fly(o) { o = o || {}; const F = flight({ v: (o.v == null ? 161 : o.v) / 3.6, ang: o.angle == null ? 28 : o.angle, dir: o.dir || 0, spin: o.spin == null ? 1800 : o.spin, air: o.air !== false, lift: o.lift !== false, h0: o.h0 == null ? K.H0 : o.h0, y0: o.y0 || 0 }), J = judge(F); return { dist: r3(F.dist), hang: r3(F.T), apex: r3(F.apex), result: J.res, text: RES[J.res], x: r3(F.xe), y: r3(F.ye), fenceZ: F.fence ? r3(F.fence.z) : null, vEnd: r3(F.vEnd), points: F.pts.length }; },
    // スイングを計算して返す。timingMs：−で早い。height：中心より何cm下をたたくか。ch：選手の番号、pitch：球種のキー
    swing(o) { o = o || {}; const S = swingCalc({ timingMs: o.timingMs || 0, heightCm: o.height, ch: o.ch != null ? CHS[o.ch] : undefined, pt: o.pitch ? PT.find(p => p.k === o.pitch) : undefined, zt: o.zt }); if (!S.ok) return { v: null, angle: null, dir: null, result: 'miss', text: RES.miss }; return { v: r3(S.c.v * 3.6), angle: r3(S.c.ang), dir: r3(S.c.dir), spin: Math.round(S.c.rpm), backspin: Math.round(S.c.back), beta: r3(S.c.beta), dist: r3(S.F.dist), hang: r3(S.F.T), result: S.J.res, text: RES[S.J.res], barrel: isBarrel(S.c.v, S.c.ang) }; },
    best(o) { o = o || {}; const b = bestAngle((o.v == null ? EX.v : o.v) / 3.6, o.spin == null ? EX.spin : o.spin, o.air !== false, o.h0 == null ? K.H0 : o.h0); return { angle: b[0], dist: r3(b[1]) }; },
    barrel(v, angle) { return isBarrel(v / 3.6, angle); },
    pitchInfo(k) { const P = pitchSim(PT.find(p => p.k === k) || PT[0], 0.9); return { T: r3(P.T), vp: r3(P.vp * 3.6), desc: r3(P.desc) }; },
    pitch(k, zt) { return startPitch(k, zt); }, tap() { act(); }, swingNow() { return doSwing(); },
    // 投げてから、ずれ ms（本当の時間）でふったことにして、結果が出るまで進める
    play(o) { o = o || {}; if (o.ch != null) { st.ch = o.ch; st.E = CHS[o.ch].aim; } if (o.height != null) st.E = o.height; if (o.lv != null) st.lv = o.lv; st.mode = 'idle'; if (!startPitch(o.pitch, o.zt == null ? 0.9 : o.zt)) return null; const s = K.SLOW[st.lv], tap = st.pitch.T * s - K.SWT + ((o.timingMs || 0) - ch().late) * s / 1000; let g = 0; while (st.mode === 'windup' && g++ < 9999) tick(0.005); while (st.mode === 'pitch' && g++ < 99999) { const d = Math.min(0.002, Math.max(1e-6, tap - st.t)); if (st.swingAt == null && st.t + 1e-9 >= tap && o.noSwing !== true) { st.swingAt = tap; st.sw = { p: -1, hit: false, beta: 0 }; } tick(st.swingAt == null && o.noSwing !== true ? d : 0.002); } if (o.stop === 'contact') { drawMain(); return this.s; } this.finish(); return this.s; },
    hit(o) { o = o || {}; return !!hitNow({ v: (o.v || 161) / 3.6, ang: o.angle == null ? 28 : o.angle, dir: o.dir || 0, spin: o.spin == null ? 1800 : o.spin, air: o.air !== false, rpm: o.spin == null ? 1800 : o.spin, beta: 0 }, o.h0 == null ? K.H0 : o.h0, null, 'exp'); },
    pause(b) { st.paused = b !== false; },
    derby(list) { startDerby(list); }, stopDerby() { stopDerby(); }, replay() { return replay(); },
    set(o) { o = o || {}; if (o.ch != null) { st.ch = o.ch; st.E = CHS[o.ch].aim; $('fAim').value = st.E; } if (o.height != null) { st.E = o.height; $('fAim').value = st.E; } if (o.lv != null) st.lv = o.lv; if (o.pt) st.ptSel = o.pt; if (o.ring != null) { st.ring = !!o.ring; $('oRing').checked = st.ring; } if (o.slow != null) { st.slowFly = !!o.slow; $('oSlow').checked = st.slowFly; } if (o.calm != null) RM = !!o.calm; if (o.ex) { Object.assign(EX, o.ex); syncEx(); } if (o.x) { Object.assign(X, o.x); $('xT').value = X.T; $('xE').value = X.E; } drawPad(); ui(); labels(); },
    step(sec) { const n = Math.max(1, Math.round(sec * 120)); for (let i = 0; i < n; i++) tick(sec / n); drawMain(); drawMap(); },
    finish() { let i = 0; while (st.mode !== 'idle' && i++ < 20000) tick(1 / 120); drawMain(); drawMap(); },
    get s() { return { mode: st.mode, ch: st.ch, E: st.E, lv: st.lv, pt: st.ptSel, pitch: st.pitch ? { k: st.pitch.pt.k, T: r3(st.pitch.T), vp: r3(st.pitch.vp * 3.6), zt: st.pitch.zt } : null, swingAt: st.swingAt, n: st.n, hr: st.hr, best: Object.assign({}, st.best), derby: st.derby ? { i: st.derby.i, score: st.derby.score, hr: st.derby.hr } : null, lastDerby: st.lastDerby, last: st.last ? Object.assign({}, st.last) : null, marks: st.marks.length, particles: PART.length, trail: TRAIL.length, banner: st.banner ? st.banner.text : null, calm: RM, sound: st.sound, cam: cam.C.map(r3), ex: Object.assign({}, EX), share: shareText() }; },
  };
})();
"""

EXPS = [
    dict(n="バレル（時速161km・28°）", v=161, ang=28, dir=0, spin=1800, air=True),
    dict(n="空気なしで45°（式とくらべる）", v=161, ang=45, dir=0, spin=0, air=False, ground=True),
    dict(n="高く上げすぎ（60°）", v=161, ang=60, dir=0, spin=1800, air=True),
    dict(n="低いライナー（12°）", v=170, ang=12, dir=-15, spin=1200, air=True),
    dict(n="ゴロ（−5°）", v=150, ang=-5, dir=8, spin=0, air=True),
]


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
    js = (JS.replace("__CONST__", json.dumps(K, ensure_ascii=False)).replace("__CHARS__", json.dumps(CHARS, ensure_ascii=False))
          .replace("__PITCH__", json.dumps(PITCH, ensure_ascii=False)).replace("__FIELD__", json.dumps(FIELD, ensure_ascii=False))
          .replace("__BARREL__", json.dumps(BARREL)).replace("__EXP__", json.dumps(EXPS, ensure_ascii=False)))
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
    <p class="yh-note" style="font-weight:400">{esc(NOTE)}</p>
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
    print(f"  ボール {K['M'] * 1000:.1f}g 半径{K['R'] * 100:.2f}cm  KA {KA:.5f}  両翼{K['FL']}m 中堅{K['FC']}m 投本間{K['PD']}m")
    print(f"  時速{kmh(V100):.1f}km：いちばん飛ぶ角度 空気あり{B_AIR}  回転なし{B_NOSPIN}  空気なし{B_VAC}  真空45°(h0=0) {R_VAC45['dist']:.2f}m = v²/g {V100 ** 2 / G:.2f}m")
    print(f"  Kagan&Nathan の例：{R_ROD['dist']:.1f}m（実測 {470.5 * FT:.1f}m）最高 {R_ROD['apex']:.1f}m（実測 {96 * FT:.1f}m） 真空 {R_ROD_VAC['dist']:.1f}m（論文 {608.3 * FT:.1f}m）")
    print(f"  バット {DEG_BAT_MS:.2f}°/ms  打球の向き {DEG_DIR_MS:.2f}°/ms  フェアは±{FAIR_MS:.1f}ms  重力{F_W:.2f}N 抗力{F_DRAG:.2f}N 揚力{F_LIFT:.2f}N  運動エネルギー{E_KIN:.0f}J")
    for pt in PITCH:
        p = pitch(pt); print(f"  {pt['n']}: {p['T']:.3f}秒  打つ点で時速{kmh(p['vp']):.1f}km  落ちる角度{p['desc']:.1f}°")
    for c in CHARS:
        for pt in PITCH[:1]:
            s = swing(c["late"], ch=c, pt=pt)
            print(f"  {c['n']}（輪のとおり・{pt['n']}）: 時速{kmh(s['v']):.0f}km {s['ang']:.1f}° 向き{s['dir']:+.1f}° 回転{s['rpm']:.0f}rpm → {s['F']['dist']:.1f}m {s['F']['res']}")
