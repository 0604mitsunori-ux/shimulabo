# -*- coding: utf-8 -*-
"""サッカー ドリブルから神シュート（2026-12-17・リクエスト「サッカーのドリブルからの神シュートを決める的なやつ作って」ほか）
   sims/soccer-dribble-shoot/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_soccer_dribble_shoot.py
   上から見たピッチで指を追ってドリブル → ディフェンダーをかわす → ゴール前の画面でスワイプしてシュート（強さ・高さ・カーブ）
   → キーパーが反応して飛ぶ → ゴール判定。＋ 実験モード（どこをねらうと入りやすいか／回転でなぜ曲がるか）。
   数字はこのファイルの定数 K（出どころは REFS）から計算して、本文と JS の両方に入れる。
   ボールの飛び方とキーパーの計算は、下の Python（shot など）と JS（shot など）で同じ式。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "soccer-dribble-shoot"
NAME = "サッカー ドリブルから神シュート"
CAT = "あそぶ・実験"
TITLE = "サッカー ドリブルから神シュート｜かわして、スワイプでゴールのすみへ。どこをねらうと入るかをキーパーの反応時間でたしかめる｜シミュラボ"
DESC = ("指でなぞってドリブルし、ディフェンダーをかわして、スワイプでシュートを決める無料のサッカーゲーム。"
        "強さ・高さ・カーブをスワイプで決めると、キーパーが反応して飛びます。実験モードでは、きょり・ボールの速さ・キーパーの反応時間を変えて"
        "「ゴールのどこが入りやすいか」を色で見られ、回転でボールが曲がるしくみ（マグヌス効果）も図でたしかめられます。")
OG_T = "ドリブルから\n神シュート"
OG_D = "かわして、スワイプで、ゴールのすみへ。入るかどうかは「ボールがとどく時間」と「キーパーが動ける時間」のくらべっこ。"
H1 = "サッカー<br>ドリブルから神シュート"
LEAD = ("指をおいた場所へ、選手がドリブルで走ります。ディフェンダーをかわしたら「シュート」をおして、ボールからゴールへ指をすばやくすべらせましょう。"
        "すべらせた先がねらう場所、速さが強さ、弧（こ）のえがき方がカーブになります。下の実験モードでは、どこをねらうと入りやすいかを図でたしかめられます。")
NOTE = ("💌 このシミュレーターは、「サッカーのドリブルからの神シュートを決める的なやつ作って」「サッカーのドリブルからの神シュート」"
        "（理由：「みんなが無料でブロックされずにサッカーできるから」）「サッカー」というリクエストにこたえて作りました。"
        "ゴールやピッチの線の大きさはサッカー競技規則、ボールの飛び方（空気の抵抗・回転で曲がる力）とボールの速さ・キーパーが飛びつくのにかかる時間は研究の数字を使っています。"
        "キーパーやディフェンダーの動き方、ねらいのずれ、得点は、ゲーム用に決めた設定（めやす）です（くわしくは下の解説と参考資料）。")

# ---------- 出どころのある数字 ----------
T50_M = 9.50                        # 小学5年生男子の50m走 全国平均（秒）：スポーツ庁 令和6年度調査
V_M = 50 / T50_M
RT_A, RT_B = 0.231, 0.213           # 光への単純反応時間（秒）：Woods ほか 2015
DIVE_HI, DIVE_LO = 1.050, 0.972     # キーパーが合図からボールにさわるまで（秒）高い球190cm・低い球30cm：Ibrahim ほか 2019（エリートGK 10人）
LEAVE_M, LEAVE_SD, LEAVE_N, LEAVE_G = 0.22, 0.11, 330, 34   # PKでキーパーが動き出すのは、ければる前 平均0.22秒：Hunter ほか 2018
V13, V13SD, N13 = 20.9479, 2.45784, 13   # 13歳の選手のインステップキックのボールの速さ m/s：Kapidžić ほか 2014
V_CURVE, S_CURVE = 26.0, 8.0        # カーブキック：秒速26m・毎秒8回転（Asai ほか 2007）
V_TOP, S_TOP = 30.0, 10.0           # 代表的な初速 秒速30m（Dupeux ほか 2010）・回転 毎秒8〜10回（Asai ほか 1998）
CIRC_LO, CIRC_HI, W_LO, W_HI = 68, 70, 410, 450

K = dict(
    # 競技規則 第1条
    GW=7.32, GH=2.44, POST=0.12, PAD=16.5, GAD=5.5, PM=11.0, CR=9.15,
    # ボールと空気（Goff & Carré 2012 ほか。フリーキックのページと同じ）
    M=0.424, DIA=0.218, RHO=1.2, G=9.80665, CD0=0.17, CDS=0.11, CLMAX=0.35, SP0=0.15,
    VDASH=round(V_M, 3), RTH=RT_A, VMAX=V_TOP, SPINMAX=S_TOP,
    # ↓ ここから下はゲーム用の設定（実測の数字ではない）
    FW=32.0, L=34.0, START=4.0, PMIN=0.4, EMAX=40.0, ITER=6,
    PACC=11.0, BOFF=0.55, BFOL=14.0,
    STEAL=0.7, DA=6.0, AWARE=13.0, LUNGE=3.0, KEEP=1.5, CHASE=0.85, GIVEUP=2.5, PASSY=1.2,
    KOFF=0.9, KR=0.4, KA=20.0, KV=3.6, KH0=1.3, KB0=0.5, KLEN=1.0, KOUT=4.0,
    ERR0=1.0, ERR1=2.5, NOSPIN=1.0, WOB=0.06, WOBF=1.6, BNC=0.6, BFR=0.8, ROLL=2.5,
    BLOCKR=0.45, BLOCKH=1.8, NETD=2.0, NETT=0.9,
    SC_GOAL=500, SC_BEAT=150, B_TOP=300, B_SIDE=150, B_CURVE=200, B_NOSPIN=200, B_LONG=200, B_FAST=100, GOD=400,
    TOPX=1.0, TOPZ=0.9, SIDEX=0.8, CURVE_M=0.5, NOSPIN_V=22.0, LONG_M=20.0, FAST_V=27.0,
    NX=30, NZ=10,
)
BR = K["DIA"] / 2
KF = 0.5 * K["RHO"] * math.pi * BR * BR / K["M"]
TAU = 2 * math.pi

STAGES = [
    dict(n="キーパーと1対1", krt=0.35, defs=[]),
    dict(n="1人かわしてシュート", krt=0.30, defs=[dict(x=0.5, y=17.0, v=4.4, re=0.40)]),
    dict(n="2人かわして神シュート", krt=0.25, defs=[dict(x=-3.0, y=14.0, v=4.6, re=0.36), dict(x=3.5, y=21.5, v=4.8, re=0.32)]),
]
EX = dict(dist=16.5, speed=25.0, react=0.30, spin=0.0, ax=2.9, az=1.9)   # 実験モードのはじめの値


# ---------- ボールの飛び方とキーパー（JS と同じ式） ----------
def clamp(v, a, b): return max(a, min(b, v))


def coef(sp):
    f = 1 - math.exp(-sp / K["SP0"])
    return K["CD0"] + K["CDS"] * f, K["CLMAX"] * f


def acc(vx, vy, vz, w):
    sp = math.sqrt(vx * vx + vy * vy + vz * vz) or 1e-9
    cd, cl = coef(BR * abs(w) / sp)
    kd = KF * cd * sp
    ax, ay, az = -kd * vx, -kd * vy, -kd * vz - K["G"]
    if w:
        vh = math.hypot(vx, vy) or 1e-9
        m = KF * cl * sp * sp * (1 if w > 0 else -1) / vh
        ax += -m * vy; ay += m * vx
    return ax, ay, az


def fly_to(x0, y0, a, e, v, spin, y_end, dt):
    """地面なしで y_end まで飛ばす → (x, z, t, ok)。spin は毎秒の回転数（＋で右へ曲がる）"""
    x, y, z, t = x0, y0, BR, 0.0
    vx, vy, vz = v * math.cos(e) * math.sin(a), v * math.cos(e) * math.cos(a), v * math.sin(e)
    w = -TAU * spin
    while t < 4:
        px, py, pz = x, y, z
        ax, ay, az = acc(vx, vy, vz, w)
        vx += ax * dt; vy += ay * dt; vz += az * dt
        x += vx * dt; y += vy * dt; z += vz * dt; t += dt
        if y >= y_end:
            f = (y_end - py) / (y - py)
            return px + (x - px) * f, pz + (z - pz) * f, t - dt + f * dt, True
        if vy < 0.2: break
    return x, z, t, False


def solve(x0, y0, v, spin, ax, az, dt):
    """ねらった場所（ゴールの面の ax, az）にとどく向き（左右 a・上下 e）をさがす"""
    L = K["L"]; D = math.hypot(ax - x0, L - y0); emax = math.radians(K["EMAX"])
    a = math.atan2(ax - x0, L - y0)
    e = clamp(math.atan2(az - BR, D) + K["G"] * D / (2 * v * v), 0, emax)
    for _ in range(K["ITER"]):
        rx, rz, _t, ok = fly_to(x0, y0, a, e, v, spin, L, dt)
        if not ok:
            e = min(e + 0.06, emax); continue
        a -= (rx - ax) / D
        e = clamp(e - (rz - az) / D, 0, emax)
    return a, e


def seg_dist(px, pz, ax, az, bx, bz):
    dx, dz = bx - ax, bz - az
    l2 = dx * dx + dz * dz
    f = clamp(((px - ax) * dx + (pz - az) * dz) / l2, 0, 1) if l2 > 1e-12 else 0
    return math.hypot(px - ax - dx * f, pz - az - dz * f)


def predict(sx, sz, svx, svz, rem):
    """キーパーの予想：重力とバウンドだけを考えて、rem 秒ぶん先（いまの前向きの速さで キーパーの前に着くとき）の横の位置と高さ"""
    x, z, vz, sc = sx, sz, svz, 1.0
    for _ in range(4):
        up = math.sqrt(max(0.0, vz * vz + 2 * K["G"] * (z - BR))); tg = (vz + up) / K["G"]
        if rem <= tg: return x + svx * sc * rem, z + vz * rem - 0.5 * K["G"] * rem * rem
        x += svx * sc * tg; vz = up * K["BNC"]; z = BR; rem = (rem - tg) / K["BFR"]; sc *= K["BFR"]
        if vz < 0.6: break
    return x + svx * sc * rem, BR


def shot(dist, speed, spin, aimx, aimz, react, dt=1 / 120, keeper=True):
    """ゴールの正面 dist m から、ねらいのずれなしでうつ（実験モードと同じ計算）"""
    L = K["L"]; bx, by = 0.0, L - dist; v = speed
    a, e = solve(bx, by, v, spin, aimx, aimz, dt)
    kp, kx = L - K["KOFF"], 0.0
    w = -TAU * spin; lag = round(react / dt)
    x, y, z, t = bx, by, BR, 0.0
    vx, vy, vz = v * math.cos(e) * math.sin(a), v * math.cos(e) * math.cos(a), v * math.sin(e)
    hx, hz, hvx, hvz = kx, K["KH0"], 0.0, 0.0
    hist = []; res = None; tK = gap = tG = gx = gz = vG = None
    for i in range(round(4.5 / dt)):
        hist.append((x, y, z, vx, vy, vz))
        j = i - lag
        if tK is None and j >= 0:
            sx, sy, sz, svx, svy, svz = hist[j]
            if svy > 0.5:
                px, pz = predict(sx, sz, svx, svz, max(0.0, (kp - sy) / svy))
                px = clamp(px, -K["GW"] / 2 - 0.6, K["GW"] / 2 + 0.6); pz = clamp(pz, 0.2, K["GH"] + 0.2)
                dx, dz = px - hx, pz - hz; d = math.hypot(dx, dz)
                if d > 1e-6:
                    ux, uz = dx / d * K["KV"] - hvx, dz / d * K["KV"] - hvz
                    ul, um = math.hypot(ux, uz), K["KA"] * dt
                    if ul > um: ux *= um / ul; uz *= um / ul
                    hvx += ux; hvz += uz
                    if math.hypot(hvx, hvz) * dt >= d: hx, hz = px, pz
                    else: hx += hvx * dt; hz += hvz * dt
        px0, py0, pz0 = x, y, z
        ax, ay, az = acc(vx, vy, vz, w)
        vx += ax * dt; vy += ay * dt; vz += az * dt
        x += vx * dt; y += vy * dt; z += vz * dt; t += dt
        if z < BR:
            z = BR
            if vz < 0:
                vz = -vz * K["BNC"]
                if vz < 0.6: vz = 0.0
                vx *= K["BFR"]; vy *= K["BFR"]
        if z <= BR + 1e-9 and vz == 0:
            sh = math.hypot(vx, vy)
            if sh > 0:
                ns = max(0.0, sh - K["ROLL"] * dt); vx *= ns / sh; vy *= ns / sh
        if tK is None and py0 < kp <= y:
            f = (kp - py0) / (y - py0); cx, cz = px0 + (x - px0) * f, pz0 + (z - pz0) * f
            tK = t - dt + f * dt
            c0 = hx - clamp(hx - kx, -K["KLEN"], K["KLEN"])
            gap = seg_dist(cx, cz, c0, K["KB0"], hx, hz) - K["KR"]
            if gap < 0 and keeper: res = "save"; break
        if py0 < L <= y:
            f = (L - py0) / (y - py0); gx, gz = px0 + (x - px0) * f, pz0 + (z - pz0) * f
            tG = t - dt + f * dt; vG = math.sqrt(vx * vx + vy * vy + vz * vz)
            if abs(gx) <= K["GW"] / 2 - BR and gz <= K["GH"] - BR: res = "goal"
            elif abs(gx) <= K["GW"] / 2 + K["POST"] + BR and gz <= K["GH"] + K["POST"] + BR: res = "post"
            else: res = "miss"
            break
        if t > 4 or (math.hypot(vx, vy) < 0.4 and z <= BR + 0.01):
            res = "short"; break
    return dict(result=res or "short", tG=tG, tK=tK, gap=gap, x=gx, z=gz, vG=vG, a=a, e=e)


def cells():
    nx, nz = K["NX"], K["NZ"]
    xs = [-K["GW"] / 2 + BR + (K["GW"] - 2 * BR) * (i + 0.5) / nx for i in range(nx)]
    zs = [BR + (K["GH"] - 2 * BR) * (j + 0.5) / nz for j in range(nz)]
    return xs, zs


def open_pct(dist, speed, react, spin=0.0):
    """ゴールの面（30×10ます）のうち、ねらうと入る場所の割合 %。回転なし・キーパーはまん中なので、右半分だけ計算して2倍"""
    xs, zs = cells(); n = 0
    half = xs[len(xs) // 2:] if spin == 0 else xs
    for ax in half:
        for az in zs:
            if shot(dist, speed, spin, ax, az, react)["result"] == "goal": n += 1
    return 100.0 * n / (len(half) * len(zs))


def bend_at(dist, speed, spin, dt=1 / 240):
    """まっすぐ前（上向き10°）にけったボールが、dist m 先で横に何mずれるか（＋は右）"""
    return fly_to(0.0, 0.0, 0.0, math.radians(10), speed, spin, dist, dt)[0]


def keeper_time(dx, dz):
    """止まったところから、手が (dx, dz) だけはなれた場所にとどくまでの時間（反応時間をのぞく）"""
    d = max(0.0, math.hypot(dx, dz) - K["KR"]); ta = K["KV"] / K["KA"]; da = 0.5 * K["KA"] * ta * ta
    return math.sqrt(2 * d / K["KA"]) if d < da else ta + (d - da) / K["KV"]


def kmh(v): return v * 3.6


T_DISTS = [K["PM"], K["PAD"], 22.0, 27.5]
T_SPEEDS = [15.0, round(V13, 1), V_CURVE, V_TOP]
O_DISTS = [K["PM"], K["PAD"], 22.0]
print("計算中…（ゴールの面の地図）", flush=True)
R_EX = shot(EX["dist"], EX["speed"], EX["spin"], EX["ax"], EX["az"], EX["react"])
OPEN_EX = open_pct(EX["dist"], EX["speed"], EX["react"])
TIME_TBL = {(d, v): shot(d, v, 0.0, 0.0, 1.0, 9.0, keeper=False) for d in T_DISTS for v in T_SPEEDS}   # キーパーなしで、とどくまでの時間だけを見る
OPEN_TBL = {(d, v): open_pct(d, v, EX["react"]) for d in O_DISTS for v in T_SPEEDS}
REACT_VALS = [0.15, 0.20, RT_A, 0.30, 0.40, 0.50]
OPEN_RE = {r: open_pct(EX["dist"], EX["speed"], r) for r in REACT_VALS}
SPINS = [0, 2, 4, 6, 8, 10]
BEND_TBL = {(v, s): bend_at(20.0, v, float(s)) for v in (round(V13, 1), V_CURVE) for s in SPINS}
KT_REF = keeper_time(3.0, 1.9 - K["KH0"])
F_CURVE = KF * coef(BR * TAU * S_CURVE / V_CURVE)[1] * V_CURVE ** 2 * K["M"]   # 曲げる力 N


def spd(v): return f"秒速{v:g}m（時速{kmh(v):.0f}km）"


def time_table():
    head = "".join(f"<th>{spd(v)}</th>" for v in T_SPEEDS)
    rows = ""
    for d in T_DISTS:
        rows += f"<tr><td><b>{d:g}m</b></td>" + "".join(
            (f"<td>{TIME_TBL[(d, v)]['tG']:.2f}秒</td>" if TIME_TBL[(d, v)]["tG"] else "<td>—</td>") for v in T_SPEEDS) + "</tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>ゴールまでのきょり</th>' + head + '</tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def open_table():
    head = "".join(f"<th>{spd(v)}</th>" for v in T_SPEEDS)
    rows = ""
    for d in O_DISTS:
        rows += f"<tr><td><b>{d:g}m</b></td>" + "".join(f"<td>{OPEN_TBL[(d, v)]:.0f}%</td>" for v in T_SPEEDS) + "</tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>ゴールまでのきょり</th>' + head + '</tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def react_table():
    rows = "".join(f"<tr><td><b>{r:g}秒</b></td><td>{EX['speed'] * r:.1f}m</td><td>{OPEN_RE[r]:.0f}%</td></tr>" for r in REACT_VALS)
    return ('<div class="tbl-scroll"><table><thead><tr><th>キーパーの反応時間</th><th>反応するまでにボールが進むきょり（速さ×時間）</th>'
            f'<th>ねらうと入る場所の割合</th></tr></thead><tbody>{rows}</tbody></table></div>')


def bend_table():
    vs = (round(V13, 1), V_CURVE)
    head = "".join(f"<th>{spd(v)}</th>" for v in vs)
    rows = "".join(f"<tr><td><b>毎秒{s}回転</b></td>" + "".join(f"<td>{abs(BEND_TBL[(v, s)]):.2f}m</td>" for v in vs) + "</tr>" for s in SPINS)
    return ('<div class="tbl-scroll"><table><thead><tr><th>横回転</th>' + head + '</tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def bonus_table():
    rows = [
        ("ゴール", f"{K['SC_GOAL']}点", "ボールがゴールのわくの中に入る"),
        ("かわした人数", f"1人 {K['SC_BEAT']}点", "ディフェンダーの横をぬけた人数"),
        ("🎯 上のすみ", f"+{K['B_TOP']}点", f"ポストから{K['TOPX']:g}m以内で、バーから{K['TOPZ']:g}m以内"),
        ("🥅 サイドネット", f"+{K['B_SIDE']}点", f"ポストから{K['SIDEX']:g}m以内（上のすみでないとき）"),
        ("🌀 カーブ", f"+{K['B_CURVE']}点", f"けった場所とゴールをむすぶまっすぐな線から、とちゅうで{K['CURVE_M']:g}m以上ふくらんだ"),
        ("〰 無回転", f"+{K['B_NOSPIN']}点", f"回転が毎秒{K['NOSPIN']:g}回より少なく、秒速{K['NOSPIN_V']:g}m以上"),
        ("🚀 ロングシュート", f"+{K['B_LONG']}点", f"ゴールから{K['LONG_M']:g}m以上"),
        ("💥 弾丸（だんがん）", f"+{K['B_FAST']}点", f"秒速{K['FAST_V']:g}m以上"),
    ]
    body = "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return ('<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>点（設定）</th><th>条件（設定）</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>')


def const_table():
    rows = [
        ("ゴールの大きさ", f"はば{K['GW']}m × 高さ{K['GH']}m", "競技規則 第1条（ポストの内側どうし、バーの下まで）"),
        ("ペナルティーエリア・マーク", f"ゴールラインから{K['PAD']}m・{K['PM']:g}m", "競技規則 第1条"),
        ("ボール", f"重さ{K['M'] * 1000:.0f}g・直径{K['DIA'] * 100:.1f}cm", f"研究で使われたボール（競技規則では{W_LO}〜{W_HI}g・周囲{CIRC_LO}〜{CIRC_HI}cm）"),
        ("空気の抵抗・曲がる力", f"抗力係数{K['CD0']}〜{K['CD0'] + K['CDS']:.2f}・揚力係数0〜{K['CLMAX']}", "研究の実測に合わせた近似（フリーキックのページと同じ式）"),
        ("いちばん強いシュート", spd(K["VMAX"]), "研究で代表的な初速とされた値"),
        ("いちばん強い回転", f"毎秒{K['SPINMAX']:g}回転", "研究の毎秒8〜10回転から"),
        ("ダッシュの速さ", f"秒速{V_M:.2f}m", f"小5男子の50m走の全国平均{T50_M:.2f}秒から計算"),
        ("キーパーの反応時間", "・".join(f"{s['krt']:.2f}秒" for s in STAGES) + "（ステージ1・2・3）", "設定（めやす）"),
        ("キーパーの手の動き", f"毎秒{K['KA']:g}mずつ速くなり、最高 秒速{K['KV']}m。{K['KR']}m以内でさわれる", "設定（めやす）"),
        ("ねらいのずれ", f"弱いシュートで約{K['ERR0'] + K['ERR1'] * K['PMIN'] ** 2:.1f}°、いちばん強いシュートで約{K['ERR0'] + K['ERR1']:.1f}°", "設定（めやす）"),
        ("ディフェンダー", "反応" + "・".join(f"{d['re']:.2f}秒" for s in STAGES for d in s["defs"]) + f"、ボールまで{K['STEAL']}mで取る", "設定（めやす）"),
        ("ゲームの面", f"はば{K['FW']:g}m・スタートはゴールから{K['L'] - K['START']:g}m", "設定（めやす）"),
    ]
    body = "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return ('<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>使った数字</th><th>出どころ</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>')


T_PK = TIME_TBL[(K["PM"], V_CURVE)]["tG"]
T_PA = TIME_TBL[(K["PAD"], V_CURVE)]["tG"]
FAQ = [
    ("どうやって操作しますか？",
     "上から見た画面で、指（またはマウス）をおいた場所へ選手がドリブルで走ります。右下の「シュート」をおすと、ゴール前の画面に切りかわり、時間が止まります。"
     "ボールからゴールへ指をすべらせると、シュートします。指をはなした場所がねらう場所、すべらせる速さが強さ、弧のえがき方がカーブです。"
     "スワイプがむずかしいときは、ゲームの下の「数字でうつ」も使えます。"),
    ("ゴールのどこをねらうと、入りやすいですか？",
     "キーパーから遠い、ゴールのすみです。キーパーは、ボールを見てから反応するまでに時間がかかり、そのあと手をのばしても、動けるきょりにかぎりがあります。"
     f"このページの計算では、ゴールから{EX['dist']}mの正面から{spd(EX['speed'])}でうつと、ねらうと入る場所はゴールの面の約{OPEN_EX:.0f}%です（キーパーの反応{EX['react']:.2f}秒の設定）。"
     "ただし、すみをねらうほど、わくの外にはずれやすくなります。"),
    ("ボールは、何秒でゴールにとどきますか？",
     f"空気の抵抗を入れたこのページの計算では、ペナルティーマーク（{K['PM']:g}m）から{spd(V_CURVE)}でけると約{T_PK:.2f}秒、"
     f"ペナルティーエリアの線（{K['PAD']}m）からだと約{T_PA:.2f}秒です。人が光を見てからボタンをおすまでの反応時間の平均が{RT_A}秒なので、キーパーが動ける時間はとても短いことがわかります。"),
    ("カーブをかけると、なぜ曲がるのですか？",
     "回転しているボールは、まわりの空気を片がわに多く引きずります。空気はボールの後ろでななめに流され、その反対向きにボールがおされます。これをマグヌス効果といいます。"
     f"このページの計算では、{spd(V_CURVE)}・毎秒{S_CURVE:g}回転のボールは、20m進むあいだに約{abs(BEND_TBL[(V_CURVE, 8)]):.1f}m横にずれます。"),
    ("「神シュート」は、どうすれば出ますか？",
     f"ゴールを決めて、ボーナスが合計{K['GOD']}点以上になると「神シュート」です。上のすみ、サイドネット、カーブ、無回転、ロングシュート、弾丸の6つのボーナスがあります。"
     "たとえば、カーブをかけて上のすみに決めると、神シュートになります。点と条件は、このページで決めた設定です。"),
    ("ドリブルだけ、フリーキックだけで遊びたいときは？",
     "ドリブルの切り返しをくわしく遊べる「サッカー ドリブルゲーム」と、かべをこえて曲げる「曲がるフリーキック シミュレーター」があります。このページの下の「関連するシミュレーター」から開けます。"),
    ("実在の選手やチームは出てきますか？",
     "出てきません。選手はみんな、このページ用にかいた絵です。実在の選手・チーム・大会・メーカーの名前やマークは使っていません。"),
    ("このゲームは、どこまで正確ですか？",
     "ゴールや線の大きさ、ボールの飛び方の式、ボールの速さのめやすは、出どころのある数字です。キーパーの反応時間や手の動く速さ、ディフェンダーの動き方、ねらいのずれ、無回転のゆれ方、得点は、ゲーム用に決めた設定です。"
     "本当の試合では、キーパーの立つ場所や読み、ける人の体の向きなど、もっとたくさんのことが関係します。めやすとして楽しんでください。"),
]
REL = [("soccer-dribble", "⚽", "サッカー ドリブルゲーム"), ("soccer-free-kick", "🌀", "曲がるフリーキック シミュレーター"),
       ("reaction-test", "⏱️", "反応速度テスト"), ("hansha-shinkei", "⚡", "反射神経テスト"),
       ("yakyu-kyusoku", "⚾", "球速→反応時間シミュレーター"), ("houbutsu-undou", "🎯", "放物運動シミュレーター")]

QUIZ = [
    ("問1　秒速25mのボールは、0.3秒のあいだに何m進む？",
     "<b>7.5m</b>。道のり＝速さ×時間なので、25×0.3＝7.5（m）です。キーパーが反応するまでの0.3秒で、ボールはもう7.5mも近づいています。"),
    ("問2　同じ速さのシュート。ゴールの近くからうつのと、遠くからうつのでは、キーパーが止めやすいのはどちら？",
     "<b>遠くからのシュート</b>。ボールがとどくまでの時間が長いので、キーパーが動ける時間も長くなります。だから、ドリブルで近づくと入りやすくなります。"),
    ("問3　キーパーがゴールのまん中に立っているとき、いちばん遠いのはゴールのどこ？",
     f"<b>上のすみ</b>。ゴールは、はば{K['GW']}m・高さ{K['GH']}mです。手の高さ（このページでは{K['KH0']}m）から、ポストとバーの角までは、まっすぐはかって約{math.hypot(K['GW'] / 2, K['GH'] - K['KH0']):.1f}mあります。"),
    ("問4　ボールを上から見て時計回りに回転させてけると、ボールはどちらに曲がる？",
     "<b>ける人から見て右</b>。回転するボールは空気を片がわに引きずり、空気が流された向きと反対におされます（マグヌス効果）。反時計回りなら左に曲がります。"),
    ("問5　時速90kmは、秒速何m？",
     "<b>秒速25m</b>。時速を秒速になおすには、3.6でわります。90÷3.6＝25。反対に、秒速25m×3.6＝時速90kmです。"),
]

ARTICLE = f"""
<h2>このゲームのあそび方</h2>
<ol>
<li><b>ドリブル</b>：上から見たピッチに指をおくと、その場所へ選手がボールを運びます。指をはなすと止まります。走る速さは、最高で秒速{V_M:.2f}m（小学5年生の男子の50m走の平均の速さ）です。</li>
<li><b>かわす</b>：赤いディフェンダーは、ボールを少しおくれて見ています（反応時間）。ボールまで{K['STEAL']}mに近づかれると、取られます。大きく回りこむか、向きを急に変えてかわしましょう。</li>
<li><b>シュート</b>：右下の「⚽ シュート」をおすと、ゴール前の画面になって時間が止まります。<b>ボールからゴールへ、指をすばやくすべらせます。</b>
<ul><li>指をはなした場所 ＝ <b>ねらう場所</b>（左右と高さ）</li><li>すべらせる速さ ＝ <b>強さ</b>（いちばん強くて{spd(K['VMAX'])}）</li><li>弧（こ）をえがく ＝ <b>カーブ</b>。弧の形のとおりに曲がります。まっすぐなら無回転です。</li></ul></li>
<li>キーパーは、ボールを見てから反応時間がすぎると、ボールが来そうな場所へ手をのばして飛びます。手や体がとどけばセーブ、とどかなければゴールです。</li>
<li>強くけるほど、ねらった場所からずれやすくなります（設定）。近づいてからうつと、ずれが小さく、キーパーが動ける時間も短くなります。ただし、キーパーに{K['KOUT']:g}mまで近づくと、ボールを取られます。</li>
</ol>
<h3>「神シュート」のボーナス</h3>
<p>ゴールを決めて、ボーナスが合計{K['GOD']}点以上なら「神シュート」です。</p>
{bonus_table()}
<p>このページは「ドリブルからシュートまで」が主役です。切り返しのしくみをくわしく遊ぶなら <a href="../soccer-dribble/">サッカー ドリブルゲーム</a>、止まったボールをかべの上から曲げて決めるなら <a href="../soccer-free-kick/">曲がるフリーキック シミュレーター</a> もどうぞ。</p>

<h2>どこをねらうと入りやすい？　時間のくらべっこ</h2>
<p>シュートが入るかどうかは、2つの時間のくらべっこで決まります。</p>
<ul>
<li><b>ボールがゴールにとどくまでの時間</b>（きょり÷速さ。空気の抵抗で少しずつおそくなります）</li>
<li><b>キーパーがその場所に手をとどかせるまでの時間</b>（反応時間＋手を動かす時間）</li>
</ul>
<p>ボールのほうが早ければ、ゴールです。キーパーから遠い場所ほど、手を動かす時間が長くなるので、<b>ゴールのすみ</b>が入りやすくなります。</p>

<h3>ボールがゴールにとどくまでの時間</h3>
<p>ゴールの正面から、ゴールのまん中（高さ1m）へけったときの計算です。重力と空気の抵抗を入れています。おそいボールは、とちゅうでバウンドする時間もふくみます。</p>
{time_table()}
<p>秒速{T_SPEEDS[1]:g}mは13歳の選手のキックの平均、秒速{V_CURVE:g}mは研究で測られたカーブキック、秒速{V_TOP:g}mは強いシュートの代表的な速さです（下の「ボールの速さのめやす」）。</p>

<h3>ねらうと入る場所の割合</h3>
<p>ゴールの面を、横{K['NX']}×たて{K['NZ']}のますに分けて、1ますずつねらってうったとき、ゴールになるますの割合です。キーパーはゴールのまん中に立ち、反応時間は{EX['react']:.2f}秒（設定）。ねらいのずれは入れていません。</p>
{open_table()}
<p>遠くからのおそいシュートは、ほとんど止められます。近くからの速いシュートは、キーパーの正面のほかは入ります。「ドリブルで近づいてからうつ」と入りやすくなるのは、このためです。</p>

<h3>キーパーの反応時間を変えると</h3>
<p>ゴールから{EX['dist']}m・{spd(EX['speed'])}のシュートで、キーパーの反応時間だけを変えた計算です。</p>
{react_table()}
<p>反応が0.1秒おそくなるだけで、そのあいだにボールは{EX['speed'] * 0.1:.1f}mも進みます。キーパーにとって、反応の速さがどれだけ大切かがわかります。</p>

<h2>キーパーは、どのくらいの時間で飛びつける？</h2>
<ul>
<li>エリートのキーパー10人が、ランプの合図を見てから、横につるしたボールに飛びついてさわるまでの時間を測った研究では、いちばん速いかまえで、<b>高いボール（190cm）に{DIVE_HI:.3f}秒、低いボール（30cm）に{DIVE_LO:.3f}秒</b>かかりました。</li>
<li>ペナルティーキックでは、ボールは0.5秒前後でゴールにとどくので、見てから飛んだのでは間に合いません。プロのPK戦{LEAVE_G}試合・{LEAVE_N}本を調べた研究では、キーパーは、ける人がボールにさわる<b>平均{LEAVE_M:.2f}秒前</b>に動き出していました（先に読んで動く）。</li>
<li>画面の光を見てすぐボタンをおす単純な反応時間は、18〜65歳の1,469人の平均で{RT_A}秒でした。</li>
</ul>
<p>このゲームのキーパーは、ボールがけられてから反応時間（{STAGES[0]['krt']:.2f}・{STAGES[1]['krt']:.2f}・{STAGES[2]['krt']:.2f}秒）がすぎたあとに動き出します。手は毎秒{K['KA']:g}mずつ速くなり、最高で秒速{K['KV']}mです。この動き方は<b>設定（めやす）</b>です。反応0.25秒で、まん中から横に3m・高さ1.9mの場所にとどくまで、合計約{0.25 + KT_REF:.2f}秒になるように決めました（上の研究の約1秒に近い数字。ただし、研究ではボールまでの横のきょりは書かれていないので、ぴったり合わせたものではありません）。先に読んで動くことは、していません。</p>

<h2>ボールの速さのめやす</h2>
<ul>
<li>13歳の選手{N13}人のインステップキックを高速カメラで測った研究では、ボールの速さは平均<b>秒速{V13:.1f}m</b>（時速{kmh(V13):.0f}km）でした。</li>
<li>カーブキックを測った研究では、秒速{V_CURVE:g}m・毎秒{S_CURVE:g}回転、秒速27m・毎秒7回転という数字が報告されています。</li>
<li>サッカーの強いシュートの代表的な初速は、秒速{V_TOP:g}m（時速{kmh(V_TOP):.0f}km）とされています。このゲームのいちばん強いシュートは、この速さです。</li>
</ul>

<h2>回転すると、なぜ曲がる？（マグヌス効果）</h2>
<p>ボールが回転しながら進むと、ボールの表面にくっついた空気も、いっしょに引きずられます。回転が空気の流れと同じ向きになるがわでは、空気がボールの後ろまで回りこみます。反対がわでは、空気が早くはがれます。すると、ボールの後ろの空気の流れが、片方にななめに曲げられます。</p>
<p>空気を片方におすと、ボールは反対がわにおし返されます（作用・反作用）。これが<b>マグヌス効果</b>です。上から見て時計回りに回るボールは右へ、反時計回りなら左へ曲がります。</p>
<p>まっすぐ前にけったボールが、20m進むあいだに横にどれだけずれるかの計算です。</p>
{bend_table()}
<p>回転が多いほど、よく曲がります。{spd(V_CURVE)}・毎秒{S_CURVE:g}回転のとき、ボールを横におす力は約{F_CURVE:.1f}N（ニュートン）。ボールの重さ（約{K['M'] * K['G']:.1f}N）と同じくらいの力が、横向きにはたらいています。同じ回転なら、おそいボールのほうが、とどくまでの時間が長いので大きく曲がります。</p>
<p>ゲームでは、キーパーは「少し前に見たボールが、そのまま来たらどこに来るか」を、重力とバウンドだけを考えて予想して動きます（空気の抵抗とカーブは、予想に入れない設定）。キーパーからにげていく向きのカーブは、予想が外がわへずれていくので、止めにくくなります。</p>
<h3>無回転のボールは、なぜゆれる？</h3>
<p>回転がほとんどないボールは、ボールの後ろにできる空気のうずの形が不安定になり、横や上下にふらふらと動くことがあります。研究では、このうずの形の変化が調べられています。ゲームの無回転シュートのゆれ方（大きさ・速さ）は、<b>設定（めやす）</b>です。</p>

<h2>学校の勉強とのつながり</h2>
<ul>
<li><b>小学5年の算数「速さ」</b>：時間＝道のり÷速さ。ボールがとどくまでの時間も、反応するまでにボールが進むきょり（速さ×時間）も、この式です。時速と秒速のなおし方（秒速×3.6＝時速）も使っています。</li>
<li><b>中学理科「力と運動」</b>：ボールには、重力・空気の抵抗・回転で曲がる力がはたらきます。空気をおすとおし返される「作用・反作用」が、カーブのもとです。</li>
<li><b>中学数学「三平方の定理」</b>：キーパーの手からゴールのすみまでのきょりは、横のきょりと高さのちがいから計算できます。</li>
</ul>

<h2>使った数字</h2>
{const_table()}

<h2>たしかめクイズ</h2>
<div class="ss-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このゲームで単純にしていること（めやす）</h2>
<ul>
<li>キーパーは、ゴールラインの{K['KOFF']}m前で、ボールとゴールのまん中をむすぶ線の上に立ちます。前に出て角度をせばめたり、先に読んで飛んだりはしません。</li>
<li>キーパーの「手」を1つの点として計算しています。手は、ボールまで{K['KR']}m以内ならさわれるとし、手から体のほうへ{K['KLEN']:g}mの線の上も止められるとしています（設定）。</li>
<li>ねらいのずれは、強さで決まる大きさのばらつきを、けるたびにランダムに入れています（設定）。実験モードと下の表には、ずれを入れていません。</li>
<li>無回転のゆれ、ボールのはね返り（はねるたびに速さが{K['BNC']}倍）と転がるときのおそくなり方は、設定です。たて回転（ドライブ）は入れていません。</li>
<li>ポストやバーに当たったボールは、すべてはね返るとしています（当たって入ることはありません）。ボール全体がわくの内がわを通ったときだけゴールです。</li>
<li>ドリブルでは、ボールはいつも足もとにあります。ディフェンダーは「反応時間だけ前に見たボール」を追い、シュートのあいだは動きません（体に当たるとブロック）。</li>
<li>シュートの画面で時間が止まること、ゲームの面のはば、得点とボーナスは、このページで決めた設定です。オフサイドなどの反則はありません。</li>
</ul>

<h2>まとめ：神シュートは「時間のくらべっこ」に勝つシュート</h2>
<p>ボールがとどく時間より、キーパーがとどく時間のほうが長ければ、ゴール。だから、近づいて・速く・キーパーから遠いすみへ。カーブは、キーパーの予想をずらします。上の実験モードで入りやすい場所を見つけてから、ゲームで神シュートをねらってみましょう。</p>
"""

REFS = [
    "国際サッカー評議会（IFAB）“Laws of the Game” Law 1 The Field of Play https://www.theifab.com/laws/latest/the-field-of-play/ （ゴール：ポストの内側どうし7.32m、バーの下まで2.44m、ポスト・バーは12cm以下。ペナルティーエリア16.5m、ゴールエリア5.5m、ペナルティーマーク11m、ペナルティーアークの半径9.15m）",
    "IFAB “Laws of the Game” Law 2 The Ball https://www.theifab.com/laws/latest/the-ball/ （ボール：周囲68〜70cm、重さ410〜450g）。日本語版は、日本サッカー協会（JFA）「サッカー競技規則」https://www.jfa.jp/laws/",
    f"Ibrahim, R., Kingma, I., de Boode, V., Faber, G. S. & van Dieën, J. H. (2019) “The Effect of Preparatory Posture on Goalkeeper's Diving Save Performance in Football”, Frontiers in Sports and Active Living 1: 15 https://pmc.ncbi.nlm.nih.gov/articles/PMC7739625/ （エリートの男子キーパー10人。ランプの合図からボールにさわるまでの時間は、いちばん速いかまえで高いボール190cmに{DIVE_HI:.3f}秒、低いボール30cmに{DIVE_LO:.3f}秒）",
    f"Hunter, A. H., Murphy, S. C., Angilletta, M. J. Jr. & Wilson, R. S. (2018) “Anticipating the Direction of Soccer Penalty Shots Depends on the Speed and Technique of the Kick”, Sports 6(3): 73 https://pmc.ncbi.nlm.nih.gov/articles/PMC6162804/ （プロのPK戦{LEAVE_G}試合・{LEAVE_N}本で、キーパーが動き出したのは、ける人がボールにさわる平均{LEAVE_M:.2f}秒前、標準偏差{LEAVE_SD:.2f}秒）",
    f"Kapidžić, A., Huremović, T. & Biberovic, A. (2014) “Kinematic Analysis of the Instep Kick in Youth Soccer Players”, Journal of Human Kinetics 42: 81–90 https://pmc.ncbi.nlm.nih.gov/articles/PMC4234773/ （13±0.5歳の男子{N13}人のインステップキック。ボールの速さ 平均{V13:.2f}m/s、標準偏差{V13SD:.2f}m/s。毎秒300コマのカメラ2台で測定）",
    "Woods, D. L., Wyma, J. M., Yund, E. W., Herron, T. J. & Reed, B. (2015) “Factors influencing the latency of simple reaction time”, Frontiers in Human Neuroscience 9: 131 https://www.frontiersin.org/journals/human-neuroscience/articles/10.3389/fnhum.2015.00131/full （18〜65歳 1,469人の単純反応時間の平均 231ミリ秒、機器のおくれを引くと213ミリ秒）",
    "Goff, J. E. & Carré, M. J. (2012) “Investigations into soccer aerodynamics via trajectory analysis and dust experiments”, Procedia Engineering 34: 158–163 https://doi.org/10.1016/j.proeng.2012.04.028 （ボールの直径 約0.218m・重さ 約0.424kg、空気の密度 約1.2kg/m³。回転なしのボールの抗力係数 約0.17。揚力係数は Sp≈0.5 で約0.35）",
    "Bray, K. & Kerwin, D. G. (2003) “Modelling the flight of a soccer ball in a direct free kick”, Journal of Sports Sciences 21(2): 75–85 https://doi.org/10.1080/0264041031000070994 （フリーキックのボールの抗力係数 0.25〜0.30、揚力係数 0.23〜0.29）",
    "Asai, T., Seo, K. & Kobayashi, O. (2007) “A study of soccer ball aerodynamics”, 体育学研究 52(1): 29–38 https://www.jstage.jst.go.jp/article/jjpehss/52/1/52_3/_article/-char/en （カーブキックのボール：秒速26m・毎秒8回転、秒速27m・毎秒7回転）",
    "Asai, T., Akatsuka, T. & Haake, S. (1998) “The physics of football”, Physics World, 1998年6月 https://physicsworld.com/a/the-physics-of-football/ （秒速25〜30m・毎秒8〜10回転のボールにはたらく曲げる力は約3.5N という見つもり）",
    "Dupeux, G., Le Goff, A., Quéré, D. & Clanet, C. (2010) “The spinning ball spiral”, New Journal of Physics 12: 093004 https://doi.org/10.1088/1367-2630/12/9/093004 （サッカーの代表的な値として 初速 秒速30m）",
    "Asai, T. & Kamemoto, K. (2011) “Flow structure of knuckling effect in footballs”, Journal of Fluids and Structures 27(5–6): 727–733 https://doi.org/10.1016/j.jfluidstructs.2011.03.016 （回転のほとんどないボールがゆれる「ナックル効果」の、ボールの後ろのうずの形を調べた研究）",
    f"スポーツ庁「令和6年度 全国体力・運動能力、運動習慣等調査 報告書」第2章 基礎集計（小学校）https://www.mext.go.jp/sports/content/20241217-spt_sseisaku02-000039139_07.pdf （小学5年生男子の50m走 全国平均{T50_M:.2f}秒。秒速は、50m÷タイムでこのページが計算）",
    "キーパーの立つ場所・反応時間・手の動く速さ・とどくはんい、ディフェンダーの反応時間・速さ・ボールを取るきょり、ねらいのずれ、無回転のゆれ、ボールのはね返り、ゲームの面のはば、スタートの場所、シュートのときに時間が止まること、得点とボーナスの条件は、このページでゲーム用に決めた設定（めやす）です。抗力係数・揚力係数をもとめる式は、フリーキックのページと同じ、研究の数字に合わせた近似です。表の時間・割合・曲がるはばは、この式でこのページが計算した数字で、実測ではありません。",
]

STAGE = r"""
<style>
.panel h2.ss-h{margin:24px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.ss-h:first-child{margin-top:0}
#ssWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #0f172a;background:#0b3d20;margin-top:10px}
#ssMain{display:block;width:100%;aspect-ratio:16/11;touch-action:none;cursor:pointer;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;outline:none}
#ssMain:focus-visible{box-shadow:0 0 0 3px #facc15 inset}
.ss-pad{position:absolute;right:10px;bottom:10px;display:flex;gap:10px;align-items:flex-end}
.ss-pad button{min-width:112px;height:60px;border-radius:999px;border:2px solid rgba(255,255,255,.8);background:rgba(220,38,38,.9);color:#fff;font:inherit;font-size:17px;font-weight:900;cursor:pointer;touch-action:manipulation;-webkit-user-select:none;user-select:none;padding:0 16px;box-shadow:0 4px 14px rgba(0,0,0,.35)}
.ss-pad button.back{background:rgba(15,23,42,.8);font-size:14px}
.ss-pad button[hidden]{display:none}
.ss-top{position:absolute;right:8px;top:8px;display:flex;gap:6px}
.ss-top button{border:0;border-radius:999px;background:rgba(15,23,42,.8);color:#fff;font:inherit;font-weight:800;font-size:12.5px;padding:8px 12px;cursor:pointer;min-height:38px;box-shadow:0 0 0 1px rgba(148,163,184,.35) inset}
.ss-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.ss-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.ss-ctrl .btn{width:auto;padding:11px 16px;min-height:44px}
.ss-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.ss-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px;display:inline-flex;align-items:center;gap:6px}
.ss-chips button.on{background:#ecfdf5;border-color:#16a34a;color:#14532d}
.ss-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;align-self:center}
.ss-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:10px}
.ss-sum div{background:#ecfdf5;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.ss-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.ss-sum b{display:block;font-size:19px;color:#14532d;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.ss-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.ss-note{font-size:13.5px;color:var(--ink);background:#ecfdf5;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7;overflow-wrap:anywhere}
.ss-bonus{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.ss-bonus span{background:#fef9c3;border:1.5px solid #facc15;color:#713f12;border-radius:999px;padding:5px 11px;font-size:12.5px;font-weight:800}
.ss-sl{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px 18px;margin-top:8px}
.ss-sl div{min-width:0}
.ss-sl label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:13px}
.ss-sl label b{font-size:13.5px;color:#15803d;font-variant-numeric:tabular-nums;text-align:right;overflow-wrap:anywhere}
.ss-sl input[type=range]{width:100%;height:32px;accent-color:#16a34a}
.ss-manual{border:1px solid var(--line);border-radius:12px;padding:8px 12px;margin-top:12px;background:#fff}
.ss-manual summary{cursor:pointer;font-weight:800;font-size:13.5px}
.ss-fig{margin:10px 0 0;min-width:0}
.ss-fig figcaption{font-size:12.5px;color:var(--ink-2);margin-top:6px;line-height:1.6}
#ssGoal{display:block;width:100%;aspect-ratio:5/2;border-radius:14px;background:#0f172a;touch-action:pan-y;cursor:crosshair}
#ssMag{display:block;width:100%;aspect-ratio:5/2.6;border-radius:14px;background:#0f172a;touch-action:pan-y}
.ss-bar{position:relative;height:30px;border-radius:8px;background:#e2e8f0;overflow:hidden;margin-top:10px;display:flex;font-size:11.5px;font-weight:800;color:#fff;line-height:30px;white-space:nowrap}
.ss-bar i{display:block;font-style:normal;text-align:center;overflow:hidden;min-width:0}
.ss-bar .re{background:#64748b}.ss-bar .mv{background:#ea580c}
.ss-barcap{font-size:12px;color:var(--ink-2);margin:4px 0 0;line-height:1.6}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:520px}
.ss-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.ss-quiz summary{cursor:pointer;font-weight:700}
.ss-quiz p{margin:8px 0 2px}
@media (max-width:760px){.ss-sum{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#ssMain{aspect-ratio:4/5}#ssGoal{aspect-ratio:5/2.4}#ssMag{aspect-ratio:5/3.6}.ss-sl{grid-template-columns:1fr}.ss-ctrl .btn{padding:11px 13px}.ss-sum b{font-size:17px}.ss-pad{position:static;padding:8px;background:#0b3d20}.ss-pad button{width:100%;height:54px;font-size:16px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="ss-h">① ドリブルでかわして、神シュート</h2>
    <div class="ss-chips" id="ssStage"><span class="ss-lab">ステージ</span></div>
    <div id="ssWrap">
      <canvas id="ssMain" tabindex="0" aria-label="サッカーのゲーム画面。上から見たピッチで青い選手がドリブルし、シュートのときはゴール前の画面に切りかわります"></canvas>
      <div class="ss-top"><button type="button" id="ssSound" aria-pressed="false">🔇 音 オフ</button></div>
      <div class="ss-pad"><button type="button" id="ssShoot" aria-label="シュートの画面にする">⚽ シュート</button></div>
    </div>
    <p class="ss-hint" id="ssHint">👆 ピッチに<b>指をおいた場所へ</b>、選手がドリブルで走ります。かわしたら<b>「⚽ シュート」</b>→ ボールからゴールへ<b>すばやくスワイプ</b>（はなした場所＝ねらい、速さ＝強さ、弧＝カーブ）。面の上ではページは動きません。パソコンは、マウスをおしたまま動かす／<b>スペース</b>でシュートの画面。</p>
    <div class="ss-sum">
      <div><span>結果</span><b id="rRes">—</b><small id="rResS">ステージ1</small></div>
      <div><span>シュート</span><b id="rSpd">—</b><small id="rSpdS">強さ・回転</small></div>
      <div><span>ゴールまで</span><b id="rT">—</b><small id="rTS">きょり・時間</small></div>
      <div><span>スコア</span><b id="rScore">0点</b><small id="rBest">自己ベスト —</small></div>
    </div>
    <div class="ss-bonus" id="ssBonus" aria-live="polite"></div>
    <p class="ss-note" id="ssNote" aria-live="polite"></p>
    <div class="ss-ctrl">
      <button class="btn btn-primary" id="ssNext" type="button">▶ 次のステージへ</button>
      <button class="btn btn-ghost" id="ssRetry" type="button">↺ やりなおす</button>
      <button class="btn btn-ghost" id="ssSlow" type="button">🎬 スローで見る</button>
      <button class="btn btn-ghost" id="ssAuto" type="button">🤖 お手本プレー</button>
    </div>
    <details class="ss-manual">
      <summary>🎚 数字でうつ（スワイプのかわりに、スライダーで決める）</summary>
      <div class="ss-sl">
        <div><label for="mPow"><span>💪 強さ</span><b id="vmPow"></b></label><input type="range" id="mPow" min="40" max="100" step="1" value="80"></div>
        <div><label for="mCurve"><span>🌀 カーブ</span><b id="vmCurve"></b></label><input type="range" id="mCurve" min="-100" max="100" step="5" value="0"></div>
        <div><label for="mX"><span>↔ ねらい（左右）</span><b id="vmX"></b></label><input type="range" id="mX" min="-4.5" max="4.5" step="0.1" value="2.8"></div>
        <div><label for="mY"><span>↕ ねらい（高さ）</span><b id="vmY"></b></label><input type="range" id="mY" min="0.2" max="3.2" step="0.1" value="1.8"></div>
      </div>
      <div class="ss-ctrl"><button class="btn btn-primary" id="mFire" type="button">⚽ この数字でうつ</button></div>
    </details>

    <h2 class="ss-h">② 実験モード：どこをねらうと入りやすい？</h2>
    <p class="ss-hint" style="margin-top:0">ゴールを正面から見た図です。<b style="color:#15803d">緑＝ねらうと入る</b>、<b style="color:#b91c1c">赤＝キーパーに止められる</b>。図をタップすると、その場所をねらったときの時間が出ます（ねらいのずれは入れていません）。</p>
    <div class="ss-sl">
      <div><label for="xDist"><span>📏 ゴールまでのきょり</span><b id="vDist"></b></label><input type="range" id="xDist" min="6" max="30" step="0.5" value="16.5"></div>
      <div><label for="xSpeed"><span>💨 ボールの速さ</span><b id="vSpeed"></b></label><input type="range" id="xSpeed" min="10" max="30" step="0.5" value="25"></div>
      <div><label for="xReact"><span>⏱ キーパーの反応時間</span><b id="vReact"></b></label><input type="range" id="xReact" min="0.1" max="0.6" step="0.01" value="0.3"></div>
      <div><label for="xSpin"><span>🌀 横回転（＋は右へ曲がる）</span><b id="vSpin"></b></label><input type="range" id="xSpin" min="-10" max="10" step="1" value="0"></div>
    </div>
    <figure class="ss-fig"><canvas id="ssGoal" aria-label="ゴールを正面から見た図。ねらうと入る場所が緑、キーパーに止められる場所が赤"></canvas>
      <figcaption>白い丸＝いまねらっている場所。キーパーはまん中に立ち、反応時間がすぎてから動きます（動き方は設定）。</figcaption></figure>
    <div class="ss-sum">
      <div><span>ねらった場所</span><b id="eRes">—</b><small id="eResS"></small></div>
      <div><span>ボールがとどくまで</span><b id="eT">—</b><small id="eTS"></small></div>
      <div><span>反応までにボールが進む</span><b id="eRd">—</b><small id="eRdS">速さ×反応時間</small></div>
      <div><span>入る場所の割合</span><b id="eOpen">—</b><small>ゴールの面のうち</small></div>
    </div>
    <div class="ss-bar" aria-hidden="true"><i class="re" id="bRe"></i><i class="mv" id="bMv"></i></div>
    <p class="ss-barcap" id="bCap"></p>
    <p class="ss-note" id="exNote"></p>

    <h2 class="ss-h">③ 実験モード：回転で、なぜ曲がる？（マグヌス効果）</h2>
    <p class="ss-hint" style="margin-top:0">②の「ボールの速さ」「横回転」「きょり」を変えると、下の図も変わります。左は上から見たボールと空気の流れ、右はボールの通り道です。</p>
    <figure class="ss-fig"><canvas id="ssMag" aria-label="上から見た、回転するボールのまわりの空気の流れと、ボールの通り道"></canvas>
      <figcaption>白い点線＝回転なし（まっすぐ）、黄色＝いまの回転。右の図は、曲がり方が見やすいように、横のずれを大きくかいています。</figcaption></figure>
    <p class="ss-note" id="magNote"></p>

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
  const K = __CONST__, ST = __STAGES__, EX0 = __EX__;
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const rad = d => d * Math.PI / 180;
  const r3 = v => v == null ? null : Math.round(v * 1000) / 1000;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  const calm = () => !!(MQ && MQ.matches);
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  const HZ = 120, DT = 1 / HZ, HW = K.FW / 2, TAU = 2 * Math.PI;
  const BR = K.DIA / 2, KF = .5 * K.RHO * Math.PI * BR * BR / K.M, EMAX = rad(K.EMAX);
  const kmh = v => (v * 3.6).toFixed(0);

  // ---------- ボールの飛び方（重力・空気の抵抗・回転で曲がる力） ----------
  const coef = sp => { const f = 1 - Math.exp(-sp / K.SP0); return [K.CD0 + K.CDS * f, K.CLMAX * f]; };
  function acc(vx, vy, vz, w) {
    const sp = Math.sqrt(vx * vx + vy * vy + vz * vz) || 1e-9, c = coef(BR * Math.abs(w) / sp), kd = KF * c[0] * sp;
    let ax = -kd * vx, ay = -kd * vy, az = -kd * vz - K.G;
    if (w) { const vh = Math.hypot(vx, vy) || 1e-9, m = KF * c[1] * sp * sp * (w > 0 ? 1 : -1) / vh; ax += -m * vy; ay += m * vx; }
    return [ax, ay, az];
  }
  function flyTo(x0, y0, a, e, v, spin, yEnd, dt, path) {
    let x = x0, y = y0, z = BR, t = 0, vx = v * Math.cos(e) * Math.sin(a), vy = v * Math.cos(e) * Math.cos(a), vz = v * Math.sin(e);
    const w = -TAU * spin;
    while (t < 4) {
      const px = x, py = y, pz = z, A = acc(vx, vy, vz, w);
      vx += A[0] * dt; vy += A[1] * dt; vz += A[2] * dt; x += vx * dt; y += vy * dt; z += vz * dt; t += dt;
      if (path) path.push(x, y);
      if (y >= yEnd) { const f = (yEnd - py) / (y - py); return [px + (x - px) * f, pz + (z - pz) * f, t - dt + f * dt, true]; }
      if (vy < .2) break;
    }
    return [x, z, t, false];
  }
  function solve(x0, y0, v, spin, ax, az, dt) {
    const D = Math.hypot(ax - x0, K.L - y0); let a = Math.atan2(ax - x0, K.L - y0), e = clamp(Math.atan2(az - BR, D) + K.G * D / (2 * v * v), 0, EMAX);
    for (let i = 0; i < K.ITER; i++) {
      const r = flyTo(x0, y0, a, e, v, spin, K.L, dt);
      if (!r[3]) { e = Math.min(e + .06, EMAX); continue; }
      a -= (r[0] - ax) / D; e = clamp(e - (r[1] - az) / D, 0, EMAX);
    }
    return [a, e];
  }
  function predict(sx, sz, svx, svz, rem) {
    let x = sx, z = sz, vz = svz, sc = 1;
    for (let i = 0; i < 4; i++) {
      const up = Math.sqrt(Math.max(0, vz * vz + 2 * K.G * (z - BR))), tg = (vz + up) / K.G;
      if (rem <= tg) return [x + svx * sc * rem, z + vz * rem - .5 * K.G * rem * rem];
      x += svx * sc * tg; vz = up * K.BNC; z = BR; rem = (rem - tg) / K.BFR; sc *= K.BFR;
      if (vz < .6) break;
    }
    return [x + svx * sc * rem, BR];
  }
  function segDist(px, pz, ax, az, bx, bz) { const dx = bx - ax, dz = bz - az, l2 = dx * dx + dz * dz, f = l2 > 1e-12 ? clamp(((px - ax) * dx + (pz - az) * dz) / l2, 0, 1) : 0; return Math.hypot(px - ax - dx * f, pz - az - dz * f); }
  function rng(seed) { let s = (seed >>> 0) || 1; return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const gauss = r => Math.sqrt(-2 * Math.log(1 - r() * .999999)) * Math.cos(TAU * r());

  // シュート1本ぶんの計算。o: {bx, by, power|speed, curve|spin, aimX, aimY, react, kx, defs, noise, seed, dt, lite}
  function shot(o) {
    const dt = o.dt || 1 / 240, L = K.L, bx = +o.bx || 0, by = o.by == null ? L - K.PAD : +o.by;
    const v = o.speed != null ? +o.speed : K.VMAX * clamp(o.power == null ? .8 : +o.power, K.PMIN, 1);
    const spin = o.spin != null ? +o.spin : K.SPINMAX * clamp(+o.curve || 0, -1, 1);
    const aimX = +o.aimX || 0, aimY = o.aimY == null ? 1 : +o.aimY, krt = o.react == null ? .3 : +o.react, lite = !!o.lite;
    const dist = Math.hypot(bx, L - by);
    let ae = solve(bx, by, v, spin, aimX, aimY, dt), a = ae[0], e = ae[1], wob = null;
    if (o.noise) {
      const r = rng(o.seed == null ? (Math.random() * 1e9) | 0 : o.seed), sg = rad(K.ERR0 + K.ERR1 * (v / K.VMAX) * (v / K.VMAX));
      a += gauss(r) * sg; e = clamp(e + gauss(r) * sg * .6, 0, EMAX);
      if (Math.abs(spin) < K.NOSPIN) wob = [r() * TAU, r() * TAU];
    }
    const kp = L - K.KOFF, kx = o.kx != null ? +o.kx : clamp(bx * K.KOFF / Math.max(1, L - by), -1.2, 1.2);
    const w = -TAU * spin, lag = Math.round(krt / dt), defs = o.defs || [];
    let x = bx, y = by, z = BR, t = 0, vx = v * Math.cos(e) * Math.sin(a), vy = v * Math.cos(e) * Math.cos(a), vz = v * Math.sin(e);
    let hx = kx, hz = K.KH0, hvx = 0, hvz = 0;
    const hist = [], T = [];
    let res = null, tK = null, gap = null, tG = null, gx = null, gz = null, vG = null, tEv = 0, iEv = 0, netHit = null, kHit = null, ex = bx, ey = by;
    const n = Math.round(4.5 / dt);
    for (let i = 0; i < n; i++) {
      hist.push(x, y, z, vx, vy, vz);
      const j = i - lag;
      if (tK === null && j >= 0) {
        const q = j * 6, svy = hist[q + 4];
        if (svy > .5) {
          const pr = predict(hist[q], hist[q + 2], hist[q + 3], hist[q + 5], Math.max(0, (kp - hist[q + 1]) / svy));
          const px = clamp(pr[0], -K.GW / 2 - .6, K.GW / 2 + .6), pz = clamp(pr[1], .2, K.GH + .2);
          const dx = px - hx, dz = pz - hz, d = Math.hypot(dx, dz);
          if (d > 1e-6) {
            let ux = dx / d * K.KV - hvx, uz = dz / d * K.KV - hvz; const ul = Math.hypot(ux, uz), um = K.KA * dt;
            if (ul > um) { ux *= um / ul; uz *= um / ul; }
            hvx += ux; hvz += uz;
            if (Math.hypot(hvx, hvz) * dt >= d) { hx = px; hz = pz; } else { hx += hvx * dt; hz += hvz * dt; }
          }
        }
      } else if (tK !== null) { hvx *= .985; hvz -= 5 * dt; hx += hvx * dt; hz = Math.max(.3, hz + hvz * dt); }
      const px0 = x, py0 = y, pz0 = z, A = acc(vx, vy, vz, w);
      if (wob && !res) { const k = KF * K.WOB * (vx * vx + vy * vy + vz * vz); A[0] += k * Math.sin(TAU * K.WOBF * t + wob[0]); A[2] += .5 * k * Math.sin(TAU * K.WOBF * 1.3 * t + wob[1]); }
      vx += A[0] * dt; vy += A[1] * dt; vz += A[2] * dt; x += vx * dt; y += vy * dt; z += vz * dt; t += dt;
      if (z < BR) { z = BR; if (vz < 0) { vz = -vz * K.BNC; if (vz < .6) vz = 0; vx *= K.BFR; vy *= K.BFR; } }
      if (z <= BR + 1e-9 && vz === 0) { const sh = Math.hypot(vx, vy); if (sh > 0) { const ns = Math.max(0, sh - K.ROLL * dt); vx *= ns / sh; vy *= ns / sh; } }
      if (!res) {
        for (const d of defs) if (z < K.BLOCKH && Math.hypot(x - d.x, y - d.y) < K.BLOCKR + BR) { res = 'block'; vy = -vy * .3; vx = vx * .5 + (x > d.x ? 2 : -2); vz = Math.abs(vz) * .4 + 2; break; }
        if (!res && tK === null && py0 < kp && y >= kp) {
          const f = (kp - py0) / (y - py0), cx = px0 + (x - px0) * f, cz = pz0 + (z - pz0) * f; tK = t - dt + f * dt;
          const c0 = hx - clamp(hx - kx, -K.KLEN, K.KLEN); gap = segDist(cx, cz, c0, K.KB0, hx, hz) - K.KR; kHit = [cx, cz];
          if (gap < 0) { res = 'save'; vy = -Math.abs(vy) * .25; vx = vx * .4 + (cx > hx ? 2 : -2); vz = Math.abs(vz) * .4 + 1.5; }
        }
        if (!res && py0 < L && y >= L) {
          const f = (L - py0) / (y - py0); gx = px0 + (x - px0) * f; gz = pz0 + (z - pz0) * f; tG = t - dt + f * dt; vG = Math.sqrt(vx * vx + vy * vy + vz * vz);
          if (Math.abs(gx) <= K.GW / 2 - BR && gz <= K.GH - BR) res = 'goal';
          else if (Math.abs(gx) <= K.GW / 2 + K.POST + BR && gz <= K.GH + K.POST + BR) { res = 'post'; vy = -Math.abs(vy) * .45; vx *= .6; vz *= .5; }
          else res = 'miss';
        }
        if (!res && (t > 4 || (Math.hypot(vx, vy) < .4 && z <= BR + .01))) res = 'short';
        if (res) { tEv = t; iEv = i; ex = x; ey = y; if (lite) break; }
      } else if (res === 'goal') {
        const dep = lerp(K.NETD, K.NETT, clamp(z / K.GH, 0, 1));
        if (y > L + dep - BR) { y = L + dep - BR; if (!netHit) netHit = [x, z, t, Math.hypot(vx, vy, vz)]; vx *= .2; vy = 0; vz *= .3; }
        if (Math.abs(x) > K.GW / 2 - BR) { x = (x > 0 ? 1 : -1) * (K.GW / 2 - BR); vx = 0; }
        if (z > K.GH - BR) { z = K.GH - BR; if (vz > 0) vz = 0; }
      }
      if (!lite) T.push(x, y, z, hx, hz);
      if (res && t - tEv > 1.2) break;
    }
    if (!res) { res = 'short'; tEv = t; iEv = n - 1; ex = x; ey = y; }
    let bend = 0;
    if (!lite) { const cx = ex - bx, cy = ey - by, cl = Math.hypot(cx, cy) || 1; for (let i = 0; i <= iEv && i * 5 < T.length; i += 2) { const d = ((T[i * 5] - bx) * cy - (T[i * 5 + 1] - by) * cx) / cl; if (Math.abs(d) > Math.abs(bend)) bend = d; } }
    return { result: res, v0: v, spin, dist, a, e, aimX, aimY, react: krt, kx, tGoal: tG, tKeeper: tK, gap, x: gx, z: gz, vGoal: vG, bend, kHit, netHit, T, dt, iEv, tEv, bx, by, wobble: !!wob };
  }
  function bendAt(dist, speed, spin) { return flyTo(0, 0, 0, rad(10), speed, spin, dist, 1 / 240)[0]; }
  function score(r, beat) {
    const bonus = [];
    if (r.result !== 'goal') return { score: 0, bonus, god: false, sum: 0 };
    const ax = Math.abs(r.x), top = ax > K.GW / 2 - K.TOPX && r.z > K.GH - K.TOPZ;
    if (top) bonus.push(['🎯 上のすみ', K.B_TOP]); else if (ax > K.GW / 2 - K.SIDEX) bonus.push(['🥅 サイドネット', K.B_SIDE]);
    if (Math.abs(r.bend) >= K.CURVE_M) bonus.push(['🌀 カーブ', K.B_CURVE]);
    if (Math.abs(r.spin) < K.NOSPIN && r.v0 >= K.NOSPIN_V) bonus.push(['〰 無回転', K.B_NOSPIN]);
    if (r.dist >= K.LONG_M) bonus.push(['🚀 ロング', K.B_LONG]);
    if (r.v0 >= K.FAST_V) bonus.push(['💥 弾丸', K.B_FAST]);
    const sum = bonus.reduce((a, b) => a + b[1], 0);
    return { score: K.SC_GOAL + beat * K.SC_BEAT + sum, bonus, god: sum >= K.GOD, sum };
  }
  const summary = r => ({ result: r.result, v0: r3(r.v0), spin: r3(r.spin), dist: r3(r.dist), tGoal: r3(r.tGoal), tKeeper: r3(r.tKeeper), gap: r3(r.gap), x: r3(r.x), z: r3(r.z), vGoal: r3(r.vGoal), bend: r3(r.bend), elev: r3(r.e * 180 / Math.PI), react: r.react, kx: r3(r.kx) });

  // ---------- ゲームの状態 ----------
  const g = { mode: 'ready', stage: 0, t: 0, time: 0, p: null, b: null, defs: [], beat: 0, lost: 0, hist: [], kx: 0, banner: null, shake: 0,
    auto: false, aTry: 0, sound: false, sc: [null, null, null], best: { score: 0, st: [0, 0, 0] }, last: null, why: '', runPh: 0,
    fl: null, net: null, pt: 0, swipe: null, aimT: 0, crowd: 0 };
  const PT = [], CF = [];
  const inp = { id: null, x: 0, y: 0, down: false, syn: null };
  const LSK = 'shimulabo_soccer_dribble_shoot_v1';
  try { const b = JSON.parse(localStorage.getItem(LSK) || 'null'); if (b && typeof b === 'object') { g.best.score = +b.score || 0; if (Array.isArray(b.st)) g.best.st = [0, 1, 2].map(i => +b.st[i] || 0); } } catch (_) {}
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
    const s = ST[n]; g.stage = n; g.mode = 'ready'; g.t = 0; g.time = 0; g.beat = 0;
    g.p = { x: 0, y: K.START, vx: 0, vy: 0, face: 0 }; g.b = { x: 0, y: K.START + K.BOFF, vx: 0, vy: 0, roll: 0 };
    g.defs = s.defs.map(d => ({ x: d.x, y: d.y, vx: 0, vy: 0, v: d.v, re: d.re, st: 'wait', bt: 0, face: Math.PI, alert: 0, ph: Math.random() * 6, side: 0 }));
    g.hist.length = 0; g.banner = null; g.shake = 0; g.fl = null; g.net = null; g.swipe = null; g.kx = 0; g.why = ''; g.crowd = 0;
    if (!keepAuto) { g.auto = false; g.aTry = 0; g.lost = 0; }
    PT.length = 0; CF.length = 0; inp.syn = null;
    ui();
  }
  const total = () => g.sc.reduce((a, v) => a + (v || 0), 0);
  const goalDist = () => Math.hypot(g.b.x, K.L - g.b.y);

  // ---------- ドリブル ----------
  function getTarget() {
    if (g.auto) return autoTarget();
    if (inp.syn) return inp.syn;
    if (inp.down && viewTop()) return { x: (inp.x - W / 2) / S, y: (OY - inp.y) / S };
    return null;
  }
  function autoTarget() {
    const b = g.b, p = g.p; let tx = b.x * .4, ty = p.y + 7, near = 1e9, press = null;
    for (const d of g.defs) {
      if (d.st === 'out' || d.st === 'beaten') continue;
      const dd = Math.hypot(d.x - b.x, d.y - b.y); if (d.y > b.y - 1 && dd < near) { near = dd; press = d; }
    }
    if (press && near < 10) {
      const d = press;
      if (!d.side) { d.side = d.x >= b.x ? -1 : 1; if (g.aTry % 2) d.side = -d.side; if (b.x * d.side > HW - 8) d.side = -d.side; }
      tx = b.x + d.side * 7; ty = p.y + (near < 5 ? 5.5 : 3);
    }
    const gd = goalDist();
    if (g.mode === 'play' && ((gd < 17 && near > 3.2) || (near < 2.6 && gd < 27) || gd < 9)) {
      const side0 = Math.abs(b.x) < .5 ? (g.aTry % 2 ? -1 : 1) : (b.x > 0 ? -1 : 1);
      for (const side of [side0, -side0]) {
        const ax = side * (K.GW / 2 - .75), lx = ax - b.x, ly = K.L - b.y, ll = Math.hypot(lx, ly); let clear = true;
        for (const d of g.defs) { const u = ((d.x - b.x) * lx + (d.y - b.y) * ly) / ll, off = Math.abs((d.x - b.x) * ly - (d.y - b.y) * lx) / ll; if (u > 0 && u < ll && off < 1.6) clear = false; }
        if (clear || gd < 9) { enterAim(); fire({ power: .86, aimX: ax, aimY: K.GH - .6, curve: -side * .85 }, false); return null; }
      }
    }
    return { x: clamp(tx, -HW + 1.5, HW - 1.5), y: Math.min(ty, K.L - 6) };
  }
  function tick(dt) {
    g.t += dt; fxStep(dt);
    if (g.banner) g.banner.t += dt;
    if (g.mode === 'lost') { g.wait -= dt; if (g.wait <= 0) { if (g.auto) g.aTry++; reset(g.stage, true); } return; }
    if (g.mode !== 'play' && g.mode !== 'ready') return;
    const I = getTarget();
    if (g.mode === 'ready') { if (I) { g.mode = 'play'; g.banner = null; beep(660, .08); ui(); } else return; }
    if (g.mode !== 'play') return;
    g.time += dt;
    const p = g.p, b = g.b; let wx = 0, wy = 0;
    if (I) { const dx = I.x - p.x, dy = I.y - p.y, d = Math.hypot(dx, dy); if (d > .25) { const sp = Math.min(K.VDASH, d * 2.6); wx = dx / d * sp; wy = dy / d * sp; } }
    let ax = wx - p.vx, ay = wy - p.vy; const al = Math.hypot(ax, ay), amax = K.PACC * dt;
    if (al > amax) { ax *= amax / al; ay *= amax / al; }
    p.vx += ax; p.vy += ay; p.x += p.vx * dt; p.y += p.vy * dt;
    p.x = clamp(p.x, -HW - .5, HW + .5); p.y = Math.max(.5, p.y);
    const ps = Math.hypot(p.vx, p.vy);
    if (ps > .4) { let da = Math.atan2(p.vx, p.vy) - p.face; while (da > Math.PI) da -= TAU; while (da < -Math.PI) da += TAU; p.face += da * (1 - Math.exp(-12 * dt)); }
    g.runPh += ps * dt * 2.6;
    const tx = p.x + Math.sin(p.face) * K.BOFF, ty = p.y + Math.cos(p.face) * K.BOFF, kq = 1 - Math.exp(-K.BFOL * dt), ox = b.x, oy = b.y;
    b.x += (tx - b.x) * kq; b.y += (ty - b.y) * kq; b.vx = (b.x - ox) / dt; b.vy = (b.y - oy) / dt; b.roll += Math.hypot(b.x - ox, b.y - oy);
    g.hist.push([b.x, b.y, b.vx, b.vy]); if (g.hist.length > HZ * 1.5) g.hist.shift();
    g.kx = lerp(g.kx, clamp(b.x * K.KOFF / Math.max(1, K.L - b.y), -1.2, 1.2), 1 - Math.exp(-5 * dt));
    for (const d of g.defs) defStep(d, dt);
    if (g.mode !== 'play') return;
    if (Math.abs(b.x) > HW) { lose('ボールが横の線から出た'); return; }
    if (b.y > K.L - .3) { lose('ボールがゴールラインをこえた'); return; }
    if (Math.hypot(b.x - g.kx, b.y - (K.L - K.KOFF)) < K.KOUT) lose('近づきすぎて、キーパーにボールを取られた');
  }
  function defStep(d, dt) {
    const b = g.b, p = g.p; d.alert = Math.max(0, d.alert - dt);
    d.ph += Math.hypot(d.vx, d.vy) * dt * 2.6;
    if (d.st === 'out') { const k = Math.exp(-4 * dt); d.vx *= k; d.vy *= k; d.x += d.vx * dt; d.y += d.vy * dt; return; }
    const sv = g.hist[Math.max(0, g.hist.length - 1 - Math.round(d.re * HZ))]; if (!sv) return;
    const d0 = Math.hypot(sv[0] - d.x, sv[1] - d.y);
    if (d.st === 'wait') { if (d0 < K.AWARE) { d.st = 'press'; d.alert = .7; } else return; }
    const lead = Math.min(.5, .4 * d0 / d.v); let tx = clamp(sv[0] + sv[2] * lead, -HW, HW), ty = sv[1] + sv[3] * lead, sp = d.v;
    if (d.st === 'beaten') { sp = d.v * K.CHASE; d.bt += dt; if (d.bt > K.GIVEUP) d.st = 'out'; }
    else if (d0 > K.LUNGE) ty += K.KEEP;
    const dx = tx - d.x, dy = ty - d.y, L = Math.hypot(dx, dy) || 1, f = Math.min(1, L / .4);
    let ax = dx / L * sp * f - d.vx, ay = dy / L * sp * f - d.vy; const al = Math.hypot(ax, ay), amax = K.DA * dt;
    if (al > amax) { ax *= amax / al; ay *= amax / al; }
    d.vx += ax; d.vy += ay; d.x += d.vx * dt; d.y += d.vy * dt; d.face = Math.atan2(b.x - d.x, b.y - d.y);
    const pd = Math.hypot(p.x - d.x, p.y - d.y); if (pd < .75 && pd > 1e-6) { const k = (.75 - pd) / pd; p.x += (p.x - d.x) * k * .5; p.y += (p.y - d.y) * k * .5; p.vx *= .9; p.vy *= .9; }
    if (g.mode !== 'play') return;
    if (Math.hypot(b.x - d.x, b.y - d.y) < K.STEAL) { d.alert = 1; lose('ディフェンダーにボールを取られた'); return; }
    if (d.st === 'press' && b.y > d.y + K.PASSY) { d.st = 'beaten'; g.beat++; pop(d.x, d.y + 1.4, g.beat + '人かわした！', '#fde047', 1.25); beep(990, .12, 'triangle'); ui(); }
  }
  function lose(why) {
    g.mode = 'lost'; g.wait = 1.6; g.lost++; g.why = why; g.banner = { text: why.indexOf('線') >= 0 || why.indexOf('ライン') >= 0 ? 'ラインアウト' : '取られた…', sub: why + '。もう一度！', t: 0, col: '#fecaca' };
    if (!calm()) g.shake = .35; beep(130, .25, 'sawtooth', .05); ui();
  }

  // ---------- シュート ----------
  const viewTop = () => g.mode === 'ready' || g.mode === 'play' || g.mode === 'lost';
  function enterAim() { if (g.mode !== 'play' && g.mode !== 'ready') return false; g.mode = 'aim'; g.banner = null; g.swipe = null; g.aimT = 0; inp.down = false; inp.id = null; beep(520, .08, 'triangle'); ui(); return true; }
  function cancelAim() { if (g.mode !== 'aim') return; g.mode = 'play'; g.swipe = null; inp.down = false; inp.id = null; ui(); }
  function fire(o, noise, seed) {
    if (g.mode !== 'aim') return null;
    const s = ST[g.stage];
    const r = shot({ bx: g.b.x, by: g.b.y, power: o.power, speed: o.speed, curve: o.curve, spin: o.spin, aimX: o.aimX, aimY: o.aimY, react: s.krt, kx: g.kx,
      defs: g.defs.map(d => ({ x: d.x, y: d.y })), noise: !!noise, seed });
    r.sc = score(r, g.beat); r.beat = g.beat; r.stage = g.stage;
    g.fl = { r, t: 0, rate: 1, done: false, hit: false }; g.mode = 'fly'; g.swipe = null; g.net = null; g.pt = 0; g.last = r;
    beep(180, .12, 'square', .06); ui();
    return r;
  }
  // スワイプ（画面の点のならび [x, y, 秒]）→ シュートの数字
  function swipeToShot(pts) {
    if (!pts || pts.length < 2) return null;
    const a = pts[0], b = pts[pts.length - 1], cx = b[0] - a[0], cy = b[1] - a[1], len = Math.hypot(cx, cy), dur = Math.max(.04, b[2] - a[2]);
    if (len < Math.max(28, Hh * .07) || cy > -8) return null;
    let dev = 0; for (const q of pts) { const d = ((q[0] - a[0]) * -cy + (q[1] - a[1]) * cx) / len; if (Math.abs(d) > Math.abs(dev)) dev = d; }
    const rel = len / Hh / dur, k = dev / len, aim = unproject(b[0], b[1]);
    return { power: clamp(lerp(K.PMIN, 1, (rel - .7) / 2.3), K.PMIN, 1), curve: Math.abs(k) < .03 ? 0 : clamp(-k / .2, -1, 1), aimX: clamp(aim[0], -K.GW / 2 - 2, K.GW / 2 + 2), aimY: clamp(aim[1], .15, K.GH + 1.4) };
  }
  function flightStep(dtR) {
    const F = g.fl, r = F.r; if (!F) return;
    F.t += dtR * F.rate; g.pt = F.t;
    if (!F.hit && F.t >= r.tEv) {
      F.hit = true;
      const res = r.result, god = r.sc.god;
      const txt = { goal: god ? '神シュート！！' : 'ゴール！', save: 'キーパーが止めた！', post: 'ポスト！', miss: 'わくの外…', block: 'ブロックされた', short: 'とどかなかった…' }[res];
      const sub = res === 'goal' ? r.sc.score + '点' + (r.sc.bonus.length ? '　' + r.sc.bonus.map(b => b[0]).join(' ') : '') :
        res === 'save' ? 'キーパーの手がとどいた' : res === 'miss' ? 'ねらいがずれて、ゴールのわくをはずれた' : res === 'post' ? 'あと少し内がわなら…' : res === 'block' ? 'ディフェンダーの体に当たった' : '弱すぎて、ゴールまでとどかない';
      g.banner = { text: txt, sub, t: 0, col: res === 'goal' ? '#fef08a' : '#fecaca' };
      if (res === 'goal') { confetti(god ? 160 : 80); g.crowd = 1; beep(784, .12); setTimeout(() => beep(1047, .2), 120); if (god) setTimeout(() => beep(1319, .3), 260); if (!calm()) g.shake = god ? .4 : .2; }
      else { beep(res === 'save' ? 220 : 150, .2, 'sawtooth', .05); if (!calm() && (res === 'post' || res === 'save')) g.shake = .25; }
    }
    if (r.netHit && !g.net && F.t >= r.netHit[2]) g.net = { x: r.netHit[0], z: r.netHit[1], t: r.netHit[2], a: clamp(r.netHit[3] * .04, .3, 1) };
    if (!F.done && F.t >= r.tEv + 1.15) {
      const first = !F.shown; F.done = true; F.shown = true; g.mode = 'done';
      if (first) {
        if (r.result === 'goal') {
          const n = g.stage, sc = r.sc.score; if (g.sc[n] == null || sc > g.sc[n]) g.sc[n] = sc;
          if (sc > g.best.st[n]) g.best.st[n] = sc; if (total() > g.best.score) g.best.score = total(); saveBest();
        }
        if (g.auto) { g.auto = false; }
      }
      ui();
    }
  }

  // ---------- 演出 ----------
  function pop(x, y, txt, col, sz) { PT.push({ x, y, vx: 0, vy: 1.1, life: 1.1, max: 1.1, txt, col, sz: sz || 1 }); }
  function confetti(n) { if (calm()) return; const cols = ['#fde047', '#38bdf8', '#f472b6', '#4ade80', '#fb923c', '#ffffff']; for (let i = 0; i < n; i++) CF.push({ x: Math.random(), y: -Math.random() * .3, vx: (Math.random() - .5) * .25, vy: .25 + Math.random() * .45, r: Math.random() * 6.283, vr: (Math.random() - .5) * 9, c: cols[i % cols.length], s: 4 + Math.random() * 5, life: 3.2 }); }
  function fxStep(dt) { for (let i = PT.length - 1; i >= 0; i--) { const q = PT[i]; q.life -= dt; q.y += q.vy * dt; if (q.life <= 0) PT.splice(i, 1); } }

  // ---------- 絵の道具 ----------
  const cv = $('ssMain');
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
  let W = 600, Hh = 400, S = 12, OY = 380, shx = 0, shy = 0;
  const X = x => W / 2 + x * S + shx, Y = y => OY - y * S + shy;
  function man(c, x, y, R, face, col, col2, ph, speed) {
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
  }
  function ball(c, x, y, r, roll, shadow) {
    if (shadow !== false) { c.fillStyle = 'rgba(0,0,0,.3)'; c.beginPath(); c.ellipse(x + r * .35, y + r * .45, r, r * .8, 0, 0, 6.283); c.fill(); }
    c.fillStyle = '#fff'; c.strokeStyle = '#111827'; c.lineWidth = 1; c.beginPath(); c.arc(x, y, r, 0, 6.283); c.fill(); c.stroke();
    if (r < 3) return;
    c.save(); c.beginPath(); c.arc(x, y, r, 0, 6.283); c.clip(); c.fillStyle = '#111827';
    for (let i = 0; i < 5; i++) { const q = roll + i * 1.2566; c.beginPath(); c.arc(x + Math.cos(q) * r * .72, y + Math.sin(q) * r * .72, r * .27, 0, 6.283); c.fill(); }
    c.beginPath(); c.arc(x + Math.cos(roll * .5) * r * .12, y + Math.sin(roll * .5) * r * .12, r * .3, 0, 6.283); c.fill(); c.restore();
  }

  // ---------- 上から見た絵（ドリブル） ----------
  function drawTop(c) {
    const VS = K.L + 5.5; S = Math.min(W / (K.FW + 1), Hh / VS); OY = Hh - (Hh - VS * S) / 2 - 2.5 * S;
    const p = g.p, b = g.b, L = K.L, gw = K.GW / 2;
    c.fillStyle = '#14532d'; c.fillRect(0, 0, W, Hh);
    for (let k = -1; k <= 7; k++) { c.fillStyle = k & 1 ? '#1d7a3a' : '#22883f'; c.fillRect(0, Y((k + 1) * 5.5), W, 5.5 * S + 1); }
    c.fillStyle = 'rgba(6,40,20,.5)'; c.fillRect(0, 0, X(-HW), Hh); c.fillRect(X(HW), 0, W - X(HW), Hh); c.fillRect(0, 0, W, Y(L));
    c.strokeStyle = 'rgba(255,255,255,.9)'; c.lineWidth = 2;
    c.beginPath(); c.moveTo(X(-HW), 0); c.lineTo(X(-HW), Hh); c.moveTo(X(HW), 0); c.lineTo(X(HW), Hh); c.moveTo(0, Y(L)); c.lineTo(W, Y(L)); c.stroke();
    c.strokeRect(X(-gw - K.PAD), Y(L), (K.GW + 2 * K.PAD) * S, K.PAD * S);
    c.strokeRect(X(-gw - K.GAD), Y(L), (K.GW + 2 * K.GAD) * S, K.GAD * S);
    const a0 = Math.acos((K.PAD - K.PM) / K.CR); c.beginPath(); c.arc(X(0), Y(L - K.PM), K.CR * S, Math.PI / 2 - a0, Math.PI / 2 + a0); c.stroke();
    c.fillStyle = '#fff'; c.beginPath(); c.arc(X(0), Y(L - K.PM), 2.5, 0, 6.283); c.fill();
    // きょりの目もり（ゴールラインから）
    c.font = `700 10px ${FONT}`; c.textAlign = 'left'; c.textBaseline = 'middle';
    for (let m = 5; m <= 30; m += 5) { const yy = Y(L - m); c.strokeStyle = 'rgba(255,255,255,.35)'; c.lineWidth = 1; c.beginPath(); c.moveTo(X(-HW), yy); c.lineTo(X(-HW) + 8, yy); c.stroke(); c.fillStyle = 'rgba(255,255,255,.7)'; c.fillText(m + 'm', X(-HW) + 11, yy); }
    // ゴールとネット
    const nx = X(-gw), nw = K.GW * S, ny = Y(L + K.NETD), nh = K.NETD * S;
    c.fillStyle = 'rgba(255,255,255,.14)'; c.fillRect(nx, ny, nw, nh);
    c.strokeStyle = 'rgba(255,255,255,.5)'; c.lineWidth = 1; c.beginPath();
    for (let i = 0; i <= 12; i++) { c.moveTo(nx + nw * i / 12, ny); c.lineTo(nx + nw * i / 12, ny + nh); }
    for (let i = 0; i <= 3; i++) { c.moveTo(nx, ny + nh * i / 3); c.lineTo(nx + nw, ny + nh * i / 3); }
    c.stroke(); c.strokeStyle = '#fff'; c.lineWidth = 4; c.beginPath(); c.moveTo(nx, Y(L)); c.lineTo(nx, ny); c.lineTo(nx + nw, ny); c.lineTo(nx + nw, Y(L)); c.stroke();
    // キーパーが出てくるはんい
    c.strokeStyle = 'rgba(250,204,21,.55)'; c.setLineDash([5, 5]); c.lineWidth = 1.5; c.beginPath(); c.arc(X(g.kx), Y(L - K.KOFF), K.KOUT * S, Math.PI, TAU); c.stroke(); c.setLineDash([]);
    const R = Math.max(.55 * S, 8), BRp = Math.max(.27 * S, 4.5);
    man(c, X(g.kx), Y(L - K.KOFF), R, Math.PI, '#facc15', '#f97316', g.t * 5, .5);
    // シュートの線（ゴールの両ポストへ）
    if (g.mode === 'play') { c.strokeStyle = 'rgba(255,255,255,.16)'; c.lineWidth = 1; c.beginPath(); c.moveTo(X(b.x), Y(b.y)); c.lineTo(X(-gw), Y(L)); c.moveTo(X(b.x), Y(b.y)); c.lineTo(X(gw), Y(L)); c.stroke(); }
    for (const d of g.defs) {
      const x = X(d.x), y = Y(d.y);
      if (d.st === 'press') { c.fillStyle = 'rgba(239,68,68,.15)'; c.beginPath(); c.arc(x, y, K.STEAL * S, 0, 6.283); c.fill(); }
      man(c, x, y, R, d.face, d.st === 'out' || d.st === 'beaten' ? '#b45309' : '#dc2626', '#fecaca', d.ph, Math.hypot(d.vx, d.vy));
      if (d.alert > 0) { c.font = `900 ${Math.round(R * 1.6)}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#fde047'; c.strokeStyle = '#7c2d12'; c.lineWidth = 3; c.strokeText('!', x, y - R * 1.9); c.fillText('!', x, y - R * 1.9); }
    }
    man(c, X(p.x), Y(p.y), R, p.face, '#2563eb', '#bfdbfe', g.runPh, Math.hypot(p.vx, p.vy));
    ball(c, X(b.x), Y(b.y), BRp, b.roll / BR * .35);
    if (inp.down && !g.auto && g.mode !== 'lost') { c.strokeStyle = 'rgba(255,255,255,.8)'; c.lineWidth = 2; c.beginPath(); c.arc(inp.x, inp.y, 14, 0, 6.283); c.stroke(); c.setLineDash([3, 4]); c.strokeStyle = 'rgba(255,255,255,.4)'; c.beginPath(); c.moveTo(X(p.x), Y(p.y)); c.lineTo(inp.x, inp.y); c.stroke(); c.setLineDash([]); }
    for (const q of PT) { const a = clamp(q.life / q.max, 0, 1); c.globalAlpha = Math.min(1, a * 2); c.font = `900 ${Math.round(15 * q.sz)}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineWidth = 4; c.strokeStyle = 'rgba(15,23,42,.85)'; const tx = clamp(X(q.x), 60, W - 60); c.strokeText(q.txt, tx, Y(q.y)); c.fillStyle = q.col; c.fillText(q.txt, tx, Y(q.y)); c.globalAlpha = 1; }
    pill(c, W, Hh, 'ステージ' + (g.stage + 1) + '　' + ST[g.stage].n, 8, Hh - 42, 'l', '#f8fafc', 12);
    pill(c, W, Hh, 'ゴールまで ' + goalDist().toFixed(1) + 'm　👟 ' + g.beat + '人', 8, Hh - 16, 'l', '#fef9c3', 12);
    if (g.auto) pill(c, W, Hh, '🤖 お手本プレー中（さわると止まります・ねらいのずれなし）', W / 2, 70, 'c', '#0f172a', 11, 'rgba(186,230,253,.95)');
  }

  // ---------- ゴール前の絵（シュート） ----------
  const cam = { x: 0, y: 0, z: 2.4, f: 600, cy: 160, F: [0, 1, 0], R: [1, 0, 0], U: [0, 0, 1] }, NEAR = .4;
  function setCam(bx, by) {
    const dx = -bx, dy = K.L - by, d = Math.hypot(dx, dy) || 1;
    const k = Math.min(.62, (.78 * W / (K.GW + 2.4)) * 2.4 / (.46 * Hh)), back = Math.max(4, k * d / (1 - k));
    cam.x = bx - dx / d * back; cam.y = by - dy / d * back; cam.z = 2.4; cam.cy = Hh * .4;
    let fx = -cam.x, fy = K.L - cam.y, fz = 1 - cam.z; const l = Math.hypot(fx, fy, fz); fx /= l; fy /= l; fz /= l;
    const rl = Math.hypot(fx, fy); cam.F = [fx, fy, fz]; cam.R = [fy / rl, -fx / rl, 0];
    cam.U = [cam.R[1] * fz, -cam.R[0] * fz, cam.R[0] * fy - cam.R[1] * fx];
    cam.f = .78 * W * (d + back) / (K.GW + 2.4);
  }
  const C3 = (x, y, z) => { const a = x - cam.x, b = y - cam.y, c = z - cam.z; return [a * cam.R[0] + b * cam.R[1], a * cam.U[0] + b * cam.U[1] + c * cam.U[2], a * cam.F[0] + b * cam.F[1] + c * cam.F[2]]; };
  const S2 = q => [W / 2 + cam.f * q[0] / q[2] + shx, cam.cy - cam.f * q[1] / q[2] + shy];
  const PP = (x, y, z) => { const q = C3(x, y, z); if (q[2] < NEAR) return null; const s = S2(q); s.push(cam.f / q[2]); return s; };
  function unproject(sx, sy) {
    const u = (sx - W / 2) / cam.f, v = (cam.cy - sy) / cam.f;
    const dx = cam.F[0] + cam.R[0] * u + cam.U[0] * v, dy = cam.F[1] + cam.R[1] * u + cam.U[1] * v, dz = cam.F[2] + cam.U[2] * v;
    const s = (K.L - cam.y) / Math.max(1e-6, dy); return [cam.x + dx * s, cam.z + dz * s];
  }
  function lineP(c, a, b) {
    let A = C3(a[0], a[1], a[2]), B = C3(b[0], b[1], b[2]); if (A[2] < NEAR && B[2] < NEAR) return;
    if (A[2] < NEAR) { const f = (NEAR - A[2]) / (B[2] - A[2]); A = [A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f, NEAR]; }
    else if (B[2] < NEAR) { const f = (NEAR - B[2]) / (A[2] - B[2]); B = [B[0] + (A[0] - B[0]) * f, B[1] + (A[1] - B[1]) * f, NEAR]; }
    const p = S2(A), q = S2(B); c.moveTo(p[0], p[1]); c.lineTo(q[0], q[1]);
  }
  function polyP(c, pts) {
    const cs = pts.map(p => C3(p[0], p[1], p[2])), out = [];
    for (let i = 0; i < cs.length; i++) { const A = cs[i], B = cs[(i + 1) % cs.length], ai = A[2] >= NEAR, bi = B[2] >= NEAR; if (ai) out.push(A); if (ai !== bi) { const f = (NEAR - A[2]) / (B[2] - A[2]); out.push([A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f, NEAR]); } }
    if (out.length < 3) return false;
    c.beginPath(); out.forEach((q, i) => { const s = S2(q); if (i) c.lineTo(s[0], s[1]); else c.moveTo(s[0], s[1]); }); c.closePath(); return true;
  }
  const CROWD = []; { const r = rng(7), cols = ['#f87171', '#60a5fa', '#fbbf24', '#e2e8f0', '#34d399', '#f472b6', '#94a3b8', '#cbd5e1']; for (let i = 0; i < 300; i++) CROWD.push({ u: (r() * 2 - 1) * 46, v: r(), c: cols[(r() * cols.length) | 0], ph: r() * 6.283 }); }
  function netY(x, z) {
    let b = 0; const n = g.net;
    if (n) { const tau = g.pt - n.t; if (tau >= 0) b = n.a * Math.exp(-((x - n.x) * (x - n.x) + (z - n.z) * (z - n.z)) / 1.1) * Math.exp(-2.6 * tau) * (calm() ? 1 : Math.cos(11 * tau)); }
    return K.L + lerp(K.NETD, K.NETT, clamp(z / K.GH, 0, 1)) + b;
  }
  function figP(c, x, y, col, lean, arm) {
    const base = PP(x, y, 0), top = PP(x, y, 1.75); if (!base || !top) return;
    const h = base[1] - top[1], bx = base[0], by = base[1], lx = (lean || 0) * h;
    c.fillStyle = 'rgba(0,0,0,.28)'; c.beginPath(); c.ellipse(bx, by, h * .2, h * .06, 0, 0, 6.283); c.fill();
    c.lineCap = 'round'; c.strokeStyle = '#1f2937'; c.lineWidth = Math.max(2, h * .09);
    c.beginPath(); c.moveTo(bx - h * .09, by); c.lineTo(bx + lx * .4, by - h * .48); c.moveTo(bx + h * .11, by - (arm ? h * .1 : 0)); c.lineTo(bx + lx * .4, by - h * .48); c.stroke();
    c.strokeStyle = col; c.lineWidth = Math.max(4, h * .2); c.beginPath(); c.moveTo(bx + lx * .4, by - h * .5); c.lineTo(bx + lx, by - h * .78); c.stroke();
    c.lineWidth = Math.max(2, h * .07); c.beginPath(); c.moveTo(bx + lx - h * .12, by - h * .76); c.lineTo(bx + lx - h * .2, by - h * .5); c.moveTo(bx + lx + h * .12, by - h * .76); c.lineTo(bx + lx + h * .2, by - h * (arm ? .82 : .5)); c.stroke();
    c.fillStyle = '#f5d0a9'; c.beginPath(); c.arc(bx + lx * 1.1, by - h * .9, h * .08, 0, 6.283); c.fill();
    c.fillStyle = '#3f2a14'; c.beginPath(); c.arc(bx + lx * 1.1, by - h * .915, h * .08, Math.PI, TAU); c.fill(); c.lineCap = 'butt';
  }
  function keepP(c, hx, hz, kx) {
    const kp = K.L - K.KOFF, P2 = (x, z) => PP(x, kp, Math.max(0, z));
    const bx0 = kx + (hx - kx) * .35, vx = hx - bx0, vz = hz, len = Math.hypot(vx, vz) || 1, up = len < 1.95;
    let feet, hip, sh, head;
    if (up) { feet = [bx0, 0]; hip = [bx0, .9]; sh = [bx0 + vx * .15, 1.42]; head = [bx0 + vx * .18, 1.66]; }
    else { const ux = vx / len, uz = vz / len, f = [hx - ux * 2.25, Math.max(.08, hz - uz * 2.25)]; feet = f; hip = [f[0] + ux * .95, f[1] + uz * .95]; sh = [f[0] + ux * 1.5, f[1] + uz * 1.5]; head = [f[0] + ux * 1.74, f[1] + uz * 1.74]; }
    const pf = P2(feet[0], feet[1]), ph = P2(hip[0], hip[1]), ps = P2(sh[0], sh[1]), pd = P2(head[0], head[1]), pa = P2(hx, hz), pg = PP(hip[0], kp, 0); if (!pf || !ph || !ps || !pd || !pa) return;
    const s = ph[2];
    if (pg) { c.fillStyle = 'rgba(0,0,0,.28)'; c.beginPath(); c.ellipse(pg[0], pg[1], s * .45, s * .13, 0, 0, 6.283); c.fill(); }
    c.lineCap = 'round'; c.strokeStyle = '#1f2937'; c.lineWidth = Math.max(2, s * .16);
    c.beginPath(); c.moveTo(pf[0] - s * .14, pf[1]); c.lineTo(ph[0], ph[1]); c.moveTo(pf[0] + s * .14, pf[1] - (up ? 0 : s * .12)); c.lineTo(ph[0], ph[1]); c.stroke();
    c.strokeStyle = '#facc15'; c.lineWidth = Math.max(4, s * .36); c.beginPath(); c.moveTo(ph[0], ph[1]); c.lineTo(ps[0], ps[1]); c.stroke();
    c.lineWidth = Math.max(2, s * .12); c.beginPath(); c.moveTo(ps[0] - s * .16, ps[1]); c.lineTo(pa[0] - s * .1, pa[1]); c.moveTo(ps[0] + s * .16, ps[1]); c.lineTo(pa[0] + s * .1, pa[1]); c.stroke();
    c.fillStyle = '#f97316'; c.beginPath(); c.arc(pa[0] - s * .1, pa[1], Math.max(2.5, s * .11), 0, 6.283); c.arc(pa[0] + s * .1, pa[1], Math.max(2.5, s * .11), 0, 6.283); c.fill();
    c.fillStyle = '#f5d0a9'; c.beginPath(); c.arc(pd[0], pd[1], Math.max(2.5, s * .13), 0, 6.283); c.fill(); c.lineCap = 'butt';
  }
  function drawPersp(c) {
    const b = g.b, L = K.L, gw = K.GW / 2, F = g.fl, r = F ? F.r : null;
    setCam(b.x, b.y);
    const sky = c.createLinearGradient(0, 0, 0, Hh * .5); sky.addColorStop(0, '#0b1730'); sky.addColorStop(1, '#27477a'); c.fillStyle = sky; c.fillRect(0, 0, W, Hh);
    // スタンドとお客さん（色の点）
    c.fillStyle = '#16213a'; if (polyP(c, [[-52, L + 9, 1.1], [52, L + 9, 1.1], [52, L + 22, 11], [-52, L + 22, 11]])) c.fill();
    const cheer = calm() ? 0 : g.crowd;
    for (const q of CROWD) { const pz = 1.4 + 9.2 * q.v + (cheer ? Math.abs(Math.sin(g.t * 9 + q.ph)) * .5 * cheer : 0), p = PP(q.u, L + 9.4 + 12.2 * q.v, pz); if (!p) continue; const sz = Math.max(1.6, p[2] * .42); c.fillStyle = q.c; c.fillRect(p[0] - sz / 2, p[1] - sz / 2, sz, sz); }
    // 芝
    c.fillStyle = '#1d7a3a'; if (polyP(c, [[-70, -40, 0], [70, -40, 0], [70, L + 9, 0], [-70, L + 9, 0]])) c.fill();
    c.fillStyle = '#22883f'; for (let k = -6; k <= 7; k += 2) if (polyP(c, [[-70, L - (k + 1) * 5.5, 0], [70, L - (k + 1) * 5.5, 0], [70, L - k * 5.5, 0], [-70, L - k * 5.5, 0]])) c.fill();
    // かんばん（色だけ）
    const bc = ['#1e3a8a', '#0f766e', '#7c2d12', '#4c1d95', '#334155'];
    for (let i = -6; i < 6; i++) { c.fillStyle = bc[(i + 6) % bc.length]; if (polyP(c, [[i * 8, L + 8.5, 0], [i * 8 + 7.6, L + 8.5, 0], [i * 8 + 7.6, L + 8.5, 1], [i * 8, L + 8.5, 1]])) c.fill(); }
    // 線
    c.strokeStyle = 'rgba(255,255,255,.85)'; c.lineWidth = 2; c.beginPath();
    lineP(c, [-45, L, 0], [45, L, 0]);
    for (const hw of [gw + K.PAD, gw + K.GAD]) { const d = hw - gw; lineP(c, [-hw, L, 0], [-hw, L - d, 0]); lineP(c, [-hw, L - d, 0], [hw, L - d, 0]); lineP(c, [hw, L - d, 0], [hw, L, 0]); }
    const a0 = Math.acos((K.PAD - K.PM) / K.CR); for (let i = 0; i < 14; i++) { const a1 = -a0 + 2 * a0 * i / 14, a2 = -a0 + 2 * a0 * (i + 1) / 14; lineP(c, [Math.sin(a1) * K.CR, L - K.PM - Math.cos(a1) * K.CR, 0], [Math.sin(a2) * K.CR, L - K.PM - Math.cos(a2) * K.CR, 0]); }
    c.stroke();
    const pm = PP(0, L - K.PM, 0); if (pm) { c.fillStyle = '#fff'; c.beginPath(); c.ellipse(pm[0], pm[1], Math.max(1.5, pm[2] * .12), Math.max(1, pm[2] * .05), 0, 0, 6.283); c.fill(); }
    // ボールの位置（いまのコマ）
    let bx = b.x, by = b.y, bz = BR, hx = g.kx, hz = K.KH0, spinA = 0, idx = -1;
    if (r) { idx = clamp(Math.floor(F.t / r.dt), 0, r.T.length / 5 - 1); const q = idx * 5; bx = r.T[q]; by = r.T[q + 1]; bz = r.T[q + 2]; hx = r.T[q + 3]; hz = r.T[q + 4]; spinA = -TAU * r.spin * Math.min(F.t, r.tEv) + F.t * 2; }
    // 重ねる順（遠い→近い）
    const items = [];
    items.push([C3(0, L + 1.5, 1)[2], () => {
      c.strokeStyle = 'rgba(255,255,255,.5)'; c.lineWidth = 1; c.beginPath();
      for (let i = 0; i <= 12; i++) { const x = -gw + K.GW * i / 12; for (let j = 0; j < 6; j++) lineP(c, [x, netY(x, K.GH * j / 6), K.GH * j / 6], [x, netY(x, K.GH * (j + 1) / 6), K.GH * (j + 1) / 6]); if (i % 2 === 0) lineP(c, [x, L, K.GH], [x, netY(x, K.GH), K.GH]); }
      for (let j = 0; j <= 5; j++) { const z = K.GH * j / 5; for (let i = 0; i < 12; i++) { const x1 = -gw + K.GW * i / 12, x2 = -gw + K.GW * (i + 1) / 12; lineP(c, [x1, netY(x1, z), z], [x2, netY(x2, z), z]); } lineP(c, [-gw, L, z], [-gw, netY(-gw, z), z]); lineP(c, [gw, L, z], [gw, netY(gw, z), z]); }
      c.stroke();
    }]);
    items.push([C3(0, L, 1)[2], () => {
      const p1 = PP(-gw, L, 0), p2 = PP(-gw, L, K.GH), p3 = PP(gw, L, K.GH), p4 = PP(gw, L, 0); if (!p1 || !p2 || !p3 || !p4) return;
      c.strokeStyle = '#fff'; c.lineWidth = Math.max(3, p2[2] * K.POST); c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath(); c.moveTo(p1[0], p1[1]); c.lineTo(p2[0], p2[1]); c.lineTo(p3[0], p3[1]); c.lineTo(p4[0], p4[1]); c.stroke(); c.lineCap = 'butt';
    }]);
    items.push([C3(hx, L - K.KOFF, 1)[2], () => keepP(c, hx, hz, r ? r.kx : g.kx)]);
    for (const d of g.defs) items.push([C3(d.x, d.y, 1)[2], () => figP(c, d.x, d.y, d.st === 'press' || d.st === 'wait' ? '#dc2626' : '#b45309', 0, false)]);
    const ux = -b.x, uy = L - b.y, ul = Math.hypot(ux, uy) || 1, kick = r ? clamp(F.t / .25, 0, 1) : 0;
    items.push([C3(b.x - ux / ul * .75, b.y - uy / ul * .75, 1)[2], () => { c.globalAlpha = .5; figP(c, b.x - ux / ul * (.6 - kick * .3) - uy / ul * .55, b.y - uy / ul * (.6 - kick * .3) + ux / ul * .55, '#2563eb', kick ? .06 : 0, kick > 0); c.globalAlpha = 1; }]);
    items.push([C3(bx, by, bz)[2], () => {
      if (r) { for (let k = 14; k >= 1; k--) { const i2 = idx - k * 3; if (i2 < 0 || i2 > r.iEv + 2) continue; const q = PP(r.T[i2 * 5], r.T[i2 * 5 + 1], r.T[i2 * 5 + 2]); if (!q) continue; c.fillStyle = `rgba(255,255,255,${.3 * (1 - k / 15)})`; c.beginPath(); c.arc(q[0], q[1], Math.max(1.5, q[2] * BR * (1 - k / 20)), 0, 6.283); c.fill(); } }
      const sh = PP(bx, Math.min(by, L + 1.9), 0), p = PP(bx, by, bz); if (!p) return;
      if (sh) { c.fillStyle = 'rgba(0,0,0,.3)'; c.beginPath(); c.ellipse(sh[0], sh[1], Math.max(2, sh[2] * BR * 1.1), Math.max(1, sh[2] * BR * .4), 0, 0, 6.283); c.fill(); }
      ball(c, p[0], p[1], Math.max(3, p[2] * BR), spinA, false);
    }]);
    items.sort((p, q) => q[0] - p[0]); for (const it of items) it[1]();
    // ねらい・スワイプ
    if (F && F.rate < 1) pill(c, W, Hh, '🎬 スロー', W / 2, Hh - 16, 'c', '#0f172a', 11, 'rgba(186,230,253,.95)');
    if (g.mode === 'aim') {
      const sw = g.swipe, bp = PP(b.x, b.y, BR);
      if (sw && sw.pts.length > 1) {
        c.strokeStyle = 'rgba(253,224,71,.95)'; c.lineWidth = 5; c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath(); sw.pts.forEach((q, i) => { if (i) c.lineTo(q[0], q[1]); else c.moveTo(q[0], q[1]); }); c.stroke(); c.lineCap = 'butt';
        const o = swipeToShot(sw.pts), last = sw.pts[sw.pts.length - 1], aim = unproject(last[0], last[1]), ap = PP(clamp(aim[0], -gw - 2, gw + 2), L, clamp(aim[1], .15, K.GH + 1.4));
        if (ap) { c.strokeStyle = '#fff'; c.lineWidth = 2; c.beginPath(); c.arc(ap[0], ap[1], 11, 0, 6.283); c.moveTo(ap[0] - 16, ap[1]); c.lineTo(ap[0] + 16, ap[1]); c.moveTo(ap[0], ap[1] - 16); c.lineTo(ap[0], ap[1] + 16); c.stroke(); }
        if (o) pill(c, W, Hh, '強さ ' + Math.round(o.power * 100) + '%　' + (o.curve === 0 ? '無回転' : (o.curve > 0 ? '右へ' : '左へ') + 'カーブ ' + Math.round(Math.abs(o.curve) * 100) + '%'), W / 2, Hh * .62, 'c', '#422006', 12, 'rgba(253,224,71,.95)');
      } else if (bp) {
        // スワイプのお手本（弧をえがく矢印）
        const u = calm() ? .6 : (g.aimT * .7) % 1, tp = PP(gw - .9, L, K.GH - .5);
        if (tp) { const mx = (bp[0] + tp[0]) / 2 - (tp[1] - bp[1]) * -.18, my = (bp[1] + tp[1]) / 2; c.strokeStyle = 'rgba(255,255,255,.55)'; c.setLineDash([6, 6]); c.lineWidth = 2.5; c.beginPath(); c.moveTo(bp[0], bp[1] - 8); c.quadraticCurveTo(mx, my, tp[0], tp[1]); c.stroke(); c.setLineDash([]);
          const qx = (1 - u) * (1 - u) * bp[0] + 2 * (1 - u) * u * mx + u * u * tp[0], qy = (1 - u) * (1 - u) * (bp[1] - 8) + 2 * (1 - u) * u * my + u * u * tp[1]; c.font = `400 26px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('👆', qx, qy + 12); }
        pill(c, W, Hh, 'ボールからゴールへ、すばやくスワイプ！', W / 2, Hh * .64, 'c', '#422006', 12.5, 'rgba(253,224,71,.95)');
      }
    }
    if (g.banner) return;
    pill(c, W, Hh, 'ステージ' + (g.stage + 1) + '　ゴールまで ' + goalDist().toFixed(1) + 'm', 8, 18, 'l', '#f8fafc', 12);
    pill(c, W, Hh, r ? 'シュート 秒速' + r.v0.toFixed(1) + 'm（時速' + kmh(r.v0) + 'km）' + (Math.abs(r.spin) >= K.NOSPIN ? '・毎秒' + Math.abs(r.spin).toFixed(0) + '回転' : '・無回転') : 'キーパーの反応 ' + ST[g.stage].krt.toFixed(2) + '秒（設定）', 8, 44, 'l', '#fef9c3', 12);
  }
  function draw() {
    const f = fit(cv); W = f[0]; Hh = f[1]; const c = f[2];
    shx = g.shake > 0 ? (Math.random() - .5) * 10 * g.shake : 0; shy = g.shake > 0 ? (Math.random() - .5) * 10 * g.shake : 0;
    if (viewTop()) drawTop(c); else drawPersp(c);
    const vg = c.createRadialGradient(W / 2, Hh / 2, Math.min(W, Hh) * .45, W / 2, Hh / 2, Math.max(W, Hh) * .75); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,.35)'); c.fillStyle = vg; c.fillRect(0, 0, W, Hh);
    for (const q of CF) { c.save(); c.translate(q.x * W, q.y * Hh); c.rotate(q.r); c.fillStyle = q.c; c.globalAlpha = Math.min(1, q.life); c.fillRect(-q.s / 2, -q.s / 4, q.s, q.s / 2); c.restore(); }
    c.globalAlpha = 1;
    let bn = g.banner;
    if (g.mode === 'ready' && !bn) bn = { text: 'ステージ' + (g.stage + 1) + '　' + ST[g.stage].n, sub: g.auto ? 'お手本がはじまります' : '指をおいた場所へ走ります', t: 9, col: '#fff' };
    if (bn) {
      const e = calm() ? 1 : clamp(bn.t / .25, 0, 1), sc = 1 + (1 - e) * (1 - e) * .6, top = viewTop() ? .36 : .06;
      c.fillStyle = `rgba(15,23,42,${.6 * e})`; c.fillRect(0, Hh * top, W, Math.max(74, Hh * .2));
      c.save(); c.translate(W / 2, Hh * top + 28); c.scale(sc, sc); c.textAlign = 'center'; c.textBaseline = 'middle';
      c.font = `900 ${Math.round(clamp(W / 13, 20, 36))}px ${FONT}`; c.fillStyle = bn.col; c.globalAlpha = e; c.fillText(bn.text, 0, 0); c.restore();
      c.font = `700 ${W < 420 ? 11.5 : 14}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#f8fafc'; c.globalAlpha = e; c.fillText(bn.sub, W / 2, Hh * top + 58, W - 16); c.globalAlpha = 1;
    }
  }

  // ---------- 画面の文字 ----------
  const RES = { goal: 'ゴール！', save: 'セーブされた', post: 'ポスト', miss: 'わくの外', block: 'ブロック', short: 'とどかず' };
  function ui() {
    const s = ST[g.stage], r = g.last && (g.mode === 'fly' || g.mode === 'done') ? g.last : null, done = g.mode === 'done';
    document.querySelectorAll('#ssStage button').forEach(b => { const i = +b.dataset.s; b.classList.toggle('on', i === g.stage); b.textContent = (g.sc[i] != null ? '✅ ' : '') + (i + 1) + ' ' + ST[i].n; });
    $('rRes').textContent = done && r ? (r.sc.god ? '神シュート！' : RES[r.result]) : '—'; $('rRes').style.color = done && r && r.result !== 'goal' ? '#b91c1c' : '#14532d';
    $('rResS').textContent = 'ステージ' + (g.stage + 1) + '・かわした ' + g.beat + '人';
    $('rSpd').textContent = r ? '秒速' + r.v0.toFixed(1) + 'm' : '—'; $('rSpdS').textContent = r ? '時速' + kmh(r.v0) + 'km・' + (Math.abs(r.spin) < K.NOSPIN ? '無回転' : '毎秒' + Math.abs(r.spin).toFixed(1) + '回転') : '強さ・回転';
    $('rT').textContent = r ? r.dist.toFixed(1) + 'm' : goalDist().toFixed(1) + 'm'; $('rTS').textContent = r && done ? (r.tGoal != null ? r.tGoal.toFixed(2) + '秒でゴールラインへ' : r.tKeeper != null ? r.tKeeper.toFixed(2) + '秒でキーパーの前へ' : 'ゴールにとどかず') : 'きょり・時間';
    $('rScore').textContent = total() + '点'; $('rBest').textContent = '自己ベスト ' + (g.best.score ? g.best.score + '点' : '—');
    $('ssBonus').innerHTML = done && r && r.result === 'goal' ? ['⚽ ゴール ' + K.SC_GOAL].concat(r.beat ? ['👟 ' + r.beat + '人かわした ' + r.beat * K.SC_BEAT] : [], r.sc.bonus.map(b => b[0] + ' +' + b[1])).map(t => '<span>' + t + '</span>').join('') : '';
    $('ssNext').style.display = done && r && r.result === 'goal' && g.stage < ST.length - 1 ? '' : 'none';
    $('ssSlow').style.display = done ? '' : 'none';
    $('ssAuto').textContent = g.auto ? '■ お手本を止める' : '🤖 お手本プレー';
    const sb = $('ssShoot'); sb.hidden = !(g.mode === 'play' || g.mode === 'ready' || g.mode === 'aim'); sb.textContent = g.mode === 'aim' ? '↩ ドリブルにもどる' : '⚽ シュート'; sb.classList.toggle('back', g.mode === 'aim');
    cv.setAttribute('aria-label', viewTop() ? '上から見たピッチ。青い選手がボールをドリブルし、赤いディフェンダーが追ってきます' : 'ゴール前の画面。ボールからゴールへスワイプするとシュートします');
    let m;
    if (g.mode === 'ready') m = 'ステージ' + (g.stage + 1) + '「' + s.n + '」。' + (s.defs.length ? 'ディフェンダー' + s.defs.length + '人をかわして、シュートを決めましょう。' : 'まずは、キーパーと1対1。好きなところまで運んで、シュートを決めましょう。') + 'キーパーの反応時間は' + s.krt.toFixed(2) + '秒（設定）。';
    else if (g.mode === 'play') m = 'ドリブル中…　ゴールまで ' + goalDist().toFixed(1) + 'm。近づくほど入りやすくなります（黄色い点線の中まで行くと、キーパーに取られます）。';
    else if (g.mode === 'aim') m = '時間が止まりました。ボールからゴールへ、すばやくスワイプ！　すみをねらうとボーナス、強すぎるとずれやすくなります。';
    else if (g.mode === 'lost') m = g.why + '。';
    else if (g.mode === 'fly') m = 'シュート！';
    else if (r) {
      const kt = r.tKeeper != null ? Math.max(0, r.tKeeper - r.react) : null;
      m = (r.result === 'goal' ? (r.sc.god ? '神シュート！ ' : 'ゴール！ ') + r.sc.score + '点。' : RES[r.result] + '。') + 'ゴールから' + r.dist.toFixed(1) + 'm・秒速' + r.v0.toFixed(1) + 'm。' +
        (r.tKeeper != null ? 'ボールは' + r.tKeeper.toFixed(2) + '秒でキーパーの前へ。キーパーは反応' + r.react.toFixed(2) + '秒のあと、' + kt.toFixed(2) + '秒だけ動けて、' + (r.gap < 0 ? '手がとどきました。' : 'ボールまであと' + r.gap.toFixed(2) + 'mとどきませんでした。') : '') +
        (Math.abs(r.bend) >= .3 ? 'ボールは' + (r.bend > 0 ? '右' : '左') + 'へ' + Math.abs(r.bend).toFixed(2) + 'm曲がりました。' : '') +
        (r.result === 'miss' || r.result === 'post' ? '強くけるほど、ねらいはずれやすくなります（設定）。' : '');
    }
    $('ssNote').textContent = m || '';
  }

  // ---------- 操作 ----------
  const stopAuto = () => { if (g.auto) { g.auto = false; ui(); } };
  function pos(e) { const r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; }
  cv.addEventListener('pointerdown', e => {
    if (inp.id !== null) return; if (viewTop()) stopAuto();
    inp.id = e.pointerId; try { cv.setPointerCapture(e.pointerId); } catch (_) {}
    const q = pos(e); inp.x = q[0]; inp.y = q[1]; inp.down = true;
    if (g.mode === 'aim') g.swipe = { pts: [[q[0], q[1], performance.now() / 1000]] };
    e.preventDefault();
  });
  cv.addEventListener('pointermove', e => {
    if (e.pointerId !== inp.id) return; const q = pos(e); inp.x = q[0]; inp.y = q[1];
    if (g.mode === 'aim' && g.swipe) { const P = g.swipe.pts, l = P[P.length - 1]; if (Math.hypot(q[0] - l[0], q[1] - l[1]) > 3) P.push([q[0], q[1], performance.now() / 1000]); }
    e.preventDefault();
  });
  const up = e => {
    if (e.pointerId !== inp.id) return; inp.id = null; inp.down = false;
    if (g.mode === 'aim' && g.swipe) { const P = g.swipe.pts, l = P[P.length - 1]; P.push([l[0], l[1], performance.now() / 1000]); const o = swipeToShot(P); g.swipe = null; if (o && e.type === 'pointerup') fire(o, true); }
  };
  cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up); cv.addEventListener('lostpointercapture', up);
  cv.addEventListener('contextmenu', e => e.preventDefault());
  window.addEventListener('keydown', e => { const a = document.activeElement; if (!a || !$('ssWrap').contains(a)) return; if (e.key === ' ') { if (g.mode === 'aim') cancelAim(); else enterAim(); e.preventDefault(); } });
  window.addEventListener('blur', () => { inp.down = false; inp.id = null; });
  $('ssShoot').addEventListener('click', () => { stopAuto(); if (g.mode === 'aim') cancelAim(); else enterAim(); cv.focus({ preventScroll: true }); });
  ST.forEach((s, i) => { const b = document.createElement('button'); b.type = 'button'; b.dataset.s = i; b.addEventListener('click', () => reset(i)); $('ssStage').appendChild(b); });
  $('ssNext').addEventListener('click', () => { if (g.stage < ST.length - 1) reset(g.stage + 1); cv.focus({ preventScroll: true }); });
  $('ssRetry').addEventListener('click', () => reset(g.stage));
  $('ssSlow').addEventListener('click', () => { if (!g.fl) return; g.fl.t = 0; g.fl.rate = .3; g.fl.done = false; g.fl.hit = false; g.net = null; g.banner = null; g.mode = 'fly'; ui(); });
  $('ssAuto').addEventListener('click', () => { if (g.auto) { stopAuto(); return; } reset(g.stage); g.auto = true; g.aTry = 0; ui(); });
  $('ssSound').addEventListener('click', () => { g.sound = !g.sound; $('ssSound').textContent = g.sound ? '🔊 音 オン' : '🔇 音 オフ'; $('ssSound').setAttribute('aria-pressed', g.sound ? 'true' : 'false'); beep(660, .08); });
  function manRead() {
    const p = +$('mPow').value / 100, cu = +$('mCurve').value / 100, x = +$('mX').value, y = +$('mY').value;
    $('vmPow').textContent = Math.round(p * 100) + '%（秒速' + (K.VMAX * p).toFixed(1) + 'm）'; $('vmCurve').textContent = cu === 0 ? '無回転' : (cu > 0 ? '右へ ' : '左へ ') + '毎秒' + Math.abs(cu * K.SPINMAX).toFixed(1) + '回転';
    $('vmX').textContent = (x === 0 ? 'まん中' : (x > 0 ? '右へ ' : '左へ ') + Math.abs(x).toFixed(1) + 'm') + (Math.abs(x) > K.GW / 2 ? '（わくの外）' : ''); $('vmY').textContent = '高さ ' + y.toFixed(1) + 'm' + (y > K.GH ? '（バーの上）' : '');
    return { power: p, curve: cu, aimX: x, aimY: y };
  }
  ['mPow', 'mCurve', 'mX', 'mY'].forEach(id => $(id).addEventListener('input', manRead));
  $('mFire').addEventListener('click', () => { stopAuto(); if (g.mode === 'done' || g.mode === 'lost') reset(g.stage); if (g.mode !== 'aim') enterAim(); draw(); fire(manRead(), true); cv.scrollIntoView({ block: 'nearest', behavior: calm() ? 'auto' : 'smooth' }); });

  // ---------- 実験モード ----------
  const ex = { dist: EX0.dist, speed: EX0.speed, react: EX0.react, spin: EX0.spin, ax: EX0.ax, az: EX0.az, map: null, key: '', r: null, open: 0, dirty: true, bend: 0 };
  const cvG = $('ssGoal'), cvM = $('ssMag');
  const GV = { x0: -4.7, x1: 4.7, z0: -.4, z1: 3.3 };
  const cellX = i => -K.GW / 2 + BR + (K.GW - 2 * BR) * (i + .5) / K.NX, cellZ = j => BR + (K.GH - 2 * BR) * (j + .5) / K.NZ;
  const exShot = (ax, az, lite) => shot({ bx: 0, by: K.L - ex.dist, speed: ex.speed, spin: ex.spin, aimX: ax, aimY: az, react: ex.react, kx: 0, dt: 1 / 120, lite });
  function exCalc() {
    const key = [ex.dist, ex.speed, ex.react, ex.spin].join('|');
    if (ex.key !== key) {
      ex.key = key; ex.map = []; let n = 0;
      for (let j = 0; j < K.NZ; j++) for (let i = 0; i < K.NX; i++) { const r = exShot(cellX(i), cellZ(j), true); ex.map.push(r.result === 'goal' ? Math.max(.01, r.gap) : r.result === 'save' ? Math.min(-.01, r.gap) : 0); if (r.result === 'goal') n++; }
      ex.open = 100 * n / (K.NX * K.NZ); ex.bend = bendAt(ex.dist, ex.speed, ex.spin);
    }
    const r = ex.r = exShot(ex.ax, ex.az, false);
    $('vDist').textContent = ex.dist.toFixed(1) + 'm'; $('vSpeed').textContent = '秒速' + ex.speed.toFixed(1) + 'm（時速' + kmh(ex.speed) + 'km）';
    $('vReact').textContent = ex.react.toFixed(2) + '秒'; $('vSpin').textContent = ex.spin === 0 ? '回転なし' : '毎秒' + Math.abs(ex.spin) + '回転（' + (ex.spin > 0 ? '右' : '左') + 'へ）';
    const ok = r.result === 'goal';
    $('eRes').textContent = ok ? '入る！' : r.result === 'save' ? '止められる' : RES[r.result]; $('eRes').style.color = ok ? '#15803d' : '#b91c1c';
    $('eResS').textContent = (ex.ax >= 0 ? '右' : '左') + 'へ' + Math.abs(ex.ax).toFixed(1) + 'm・高さ' + ex.az.toFixed(1) + 'm';
    const tk = r.tKeeper;
    $('eT').textContent = tk != null ? tk.toFixed(2) + '秒' : '—'; $('eTS').textContent = tk != null ? 'キーパーの前（ゴールの' + K.KOFF + 'm手前）まで' : 'とどかない';
    $('eRd').textContent = (ex.speed * ex.react).toFixed(1) + 'm'; $('eRdS').textContent = ex.speed.toFixed(1) + '×' + ex.react.toFixed(2);
    $('eOpen').textContent = ex.open.toFixed(0) + '%';
    if (tk != null) {
      const mv = Math.max(0, tk - ex.react), tot = Math.max(tk, ex.react);
      $('bRe').style.width = (100 * Math.min(ex.react, tk) / tot) + '%'; $('bMv').style.width = (100 * mv / tot) + '%';
      $('bRe').textContent = '反応 ' + Math.min(ex.react, tk).toFixed(2) + '秒'; $('bMv').textContent = mv > 0 ? '動ける ' + mv.toFixed(2) + '秒' : '';
      $('bCap').textContent = 'ボールがとどくまでの' + tk.toFixed(2) + '秒のうち、灰色＝キーパーがまだ反応できない時間、オレンジ＝キーパーが動ける時間。';
      $('exNote').textContent = 'ゴールから' + ex.dist.toFixed(1) + 'm・秒速' + ex.speed.toFixed(1) + 'mのシュートは、' + tk.toFixed(2) + '秒でキーパーの前にとどきます。キーパーが反応するまでの' + ex.react.toFixed(2) + '秒で、ボールは約' + (ex.speed * ex.react).toFixed(1) + 'm進みます。' +
        (mv <= 0 ? 'キーパーは動き出す前にボールが通りすぎます。' : 'キーパーが動けるのは、のこりの' + mv.toFixed(2) + '秒。') + (ok ? '手はボールまであと' + r.gap.toFixed(2) + 'mとどかず、ゴールです。' : r.result === 'save' ? '手（体）がとどいて、止められます。' : '') + ' この条件で、ねらうと入る場所はゴールの面の' + ex.open.toFixed(0) + '%です。';
    } else { $('bRe').style.width = '0'; $('bMv').style.width = '0'; $('bCap').textContent = ''; $('exNote').textContent = 'この速さでは、ボールがゴールまでとどきません。速さを上げるか、きょりを近くしてみましょう。'; }
    $('magNote').textContent = ex.spin === 0 ? '回転なし：空気はボールの左右を同じように流れるので、まっすぐ進みます。②の「横回転」を動かしてみましょう。' :
      '毎秒' + Math.abs(ex.spin) + '回転（上から見て' + (ex.spin > 0 ? '時計回り' : '反時計回り') + '）・秒速' + ex.speed.toFixed(1) + 'm：ボールの後ろの空気が' + (ex.spin > 0 ? '左' : '右') + 'へ曲げられ、ボールは反対の' + (ex.spin > 0 ? '右' : '左') + 'へおされます。まっすぐけっても、' + ex.dist.toFixed(1) + 'm先で約' + Math.abs(ex.bend).toFixed(2) + 'm' + (ex.spin > 0 ? '右' : '左') + 'にずれます。';
    drawGoal(); drawMag();
  }
  function exRead() { ex.dist = +$('xDist').value; ex.speed = +$('xSpeed').value; ex.react = +$('xReact').value; ex.spin = +$('xSpin').value; ex.dirty = true; }
  function drawGoal() {
    const f = fit(cvG), w = f[0], h = f[1], c = f[2], sx = w / (GV.x1 - GV.x0), sz = h / (GV.z1 - GV.z0), s = Math.min(sx, sz), ox = w / 2, oz = h - (h - (GV.z1 - GV.z0) * s) / 2 + GV.z0 * s;
    const Xg = x => ox + x * s, Zg = z => oz - z * s; ex.gv = { s, ox, oz };
    c.fillStyle = '#0f172a'; c.fillRect(0, 0, w, h); c.fillStyle = '#14532d'; c.fillRect(0, Zg(0), w, h - Zg(0));
    const cw = (K.GW - 2 * BR) / K.NX * s, ch = (K.GH - 2 * BR) / K.NZ * s;
    if (ex.map) for (let j = 0; j < K.NZ; j++) for (let i = 0; i < K.NX; i++) {
      const m = ex.map[j * K.NX + i], a = clamp(Math.abs(m) / 2.2, 0, 1);
      c.fillStyle = m > 0 ? `rgb(${Math.round(lerp(187, 22, a))},${Math.round(lerp(247, 163, a))},${Math.round(lerp(208, 74, a))})` : m < 0 ? `rgb(${Math.round(lerp(254, 185, Math.min(1, a * 2)))},${Math.round(lerp(202, 28, Math.min(1, a * 2)))},${Math.round(lerp(202, 28, Math.min(1, a * 2)))})` : '#64748b';
      c.fillRect(Xg(cellX(i)) - cw / 2, Zg(cellZ(j)) - ch / 2, cw + .6, ch + .6);
    }
    c.strokeStyle = '#fff'; c.lineWidth = Math.max(3, K.POST * s); c.lineJoin = 'round'; c.beginPath(); c.moveTo(Xg(-K.GW / 2) - c.lineWidth / 2, Zg(0)); c.lineTo(Xg(-K.GW / 2) - c.lineWidth / 2, Zg(K.GH) - c.lineWidth / 2); c.lineTo(Xg(K.GW / 2) + c.lineWidth / 2, Zg(K.GH) - c.lineWidth / 2); c.lineTo(Xg(K.GW / 2) + c.lineWidth / 2, Zg(0)); c.stroke();
    // キーパー（まん中）
    const u = s; c.lineCap = 'round'; c.strokeStyle = '#1f2937'; c.lineWidth = Math.max(2, u * .16); c.beginPath(); c.moveTo(Xg(-.18), Zg(0)); c.lineTo(Xg(0), Zg(.9)); c.moveTo(Xg(.18), Zg(0)); c.lineTo(Xg(0), Zg(.9)); c.stroke();
    c.strokeStyle = '#facc15'; c.lineWidth = Math.max(4, u * .36); c.beginPath(); c.moveTo(Xg(0), Zg(.9)); c.lineTo(Xg(0), Zg(1.42)); c.stroke();
    c.lineWidth = Math.max(2, u * .12); c.beginPath(); c.moveTo(Xg(-.16), Zg(1.4)); c.lineTo(Xg(-.5), Zg(K.KH0)); c.moveTo(Xg(.16), Zg(1.4)); c.lineTo(Xg(.5), Zg(K.KH0)); c.stroke();
    c.fillStyle = '#f5d0a9'; c.beginPath(); c.arc(Xg(0), Zg(1.66), Math.max(3, u * .13), 0, 6.283); c.fill(); c.lineCap = 'butt';
    // ねらい
    const mx = Xg(ex.ax), mz = Zg(ex.az); c.fillStyle = '#fff'; c.strokeStyle = '#0f172a'; c.lineWidth = 2.5; c.beginPath(); c.arc(mx, mz, 7, 0, 6.283); c.fill(); c.stroke();
    c.font = `700 10.5px ${FONT}`; c.fillStyle = '#e2e8f0'; c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText('はば ' + K.GW + 'm', Xg(0), Math.min(h - 8, Zg(0) + 11)); c.save(); c.translate(Math.max(9, Xg(-K.GW / 2) - 16), Zg(K.GH / 2)); c.rotate(-Math.PI / 2); c.fillText('高さ ' + K.GH + 'm', 0, 0); c.restore();
    pill(c, w, h, '入る場所 ' + ex.open.toFixed(0) + '%', w - 6, 14, 'r', '#052e16', 11.5, 'rgba(134,239,172,.95)');
  }
  function magArrow(c, x0, y0, x1, y1, col, lw) { const a = Math.atan2(y1 - y0, x1 - x0); c.strokeStyle = col; c.fillStyle = col; c.lineWidth = lw; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke(); c.beginPath(); c.moveTo(x1, y1); c.lineTo(x1 - Math.cos(a - .45) * lw * 3.2, y1 - Math.sin(a - .45) * lw * 3.2); c.lineTo(x1 - Math.cos(a + .45) * lw * 3.2, y1 - Math.sin(a + .45) * lw * 3.2); c.closePath(); c.fill(); }
  let magT = 0;
  function drawMag() {
    const f = fit(cvM), w = f[0], h = f[1], c = f[2], narrow = w < 480;
    c.fillStyle = '#0f172a'; c.fillRect(0, 0, w, h);
    // 左（せまい画面では上）：ボールと空気の流れ。ボールは右へ進む（空気は右から左へ）
    const aw = narrow ? w : w * .4, ah = narrow ? h * .5 : h, cx = aw / 2, cy = ah / 2 + 4, R = Math.min(aw, ah) * .17, k = clamp(ex.spin / K.SPINMAX, -1, 1);
    c.save(); c.beginPath(); c.rect(0, 0, aw, ah); c.clip();
    c.lineWidth = 1.6; c.setLineDash([7, 6]); c.lineDashOffset = calm() ? 0 : -magT * 40;
    for (let i = -3; i <= 3; i++) {
      if (i === 0) continue; const y0 = cy + i * R * .62, sgn = i > 0 ? 1 : -1, bul = sgn * R * (1.15 - Math.abs(i) * .25) * (Math.abs(i) < 3 ? 1 : .3), yb = Math.abs(i) === 1 ? cy + sgn * R * 1.18 : y0 + bul * .25;
      const tilt = -k * R * 1.7 * (1 - Math.abs(i) * .2);
      c.strokeStyle = 'rgba(147,197,253,.8)'; c.beginPath(); c.moveTo(aw + 4, y0); c.bezierCurveTo(cx + R * 2.2, y0, cx + R * 1.2, yb, cx, yb); c.bezierCurveTo(cx - R * 1.2, yb, cx - R * 2, y0 + tilt * .5, -4, y0 + tilt); c.stroke();
    }
    c.setLineDash([]);
    c.fillStyle = '#fff'; c.strokeStyle = '#111827'; c.lineWidth = 1.5; c.beginPath(); c.arc(cx, cy, R, 0, 6.283); c.fill(); c.stroke();
    const rot = calm() ? .6 : magT * k * 5; c.fillStyle = '#111827'; for (let i = 0; i < 5; i++) { const q = rot + i * 1.2566; c.beginPath(); c.arc(cx + Math.cos(q) * R * .62, cy + Math.sin(q) * R * .62, R * .2, 0, 6.283); c.fill(); }
    if (k !== 0) {
      const dir = k > 0 ? 1 : -1; c.strokeStyle = '#f97316'; c.lineWidth = 3; c.beginPath(); c.arc(cx, cy, R * 1.28, -2.3, -.85, false); c.stroke();
      const ea = dir > 0 ? -.85 : -2.3, ex1 = cx + Math.cos(ea) * R * 1.28, ey1 = cy + Math.sin(ea) * R * 1.28, ta = ea + dir * Math.PI / 2; magArrow(c, ex1 - Math.cos(ta) * 2, ey1 - Math.sin(ta) * 2, ex1 + Math.cos(ta) * 4, ey1 + Math.sin(ta) * 4, '#f97316', 3);
      magArrow(c, cx, cy, cx, cy + dir * R * (1.2 + 1.1 * Math.abs(k)), '#fde047', 4);
      pill(c, aw, ah, '曲がる力', cx + R * 1.5, cy + dir * R * 1.9, 'l', '#422006', 11, 'rgba(253,224,71,.95)');
    }
    magArrow(c, cx - R * .2, 16, cx + R * 1.5, 16, '#e2e8f0', 2); c.font = `700 11px ${FONT}`; c.fillStyle = '#e2e8f0'; c.textAlign = 'right'; c.textBaseline = 'middle'; c.fillText('ボールの進む向き', cx - R * .35, 16);
    c.textAlign = 'left'; c.fillStyle = '#93c5fd'; c.fillText('← 空気の流れ（ボールから見て）', 8, ah - 12);
    c.restore();
    // 右（下）：通り道。右へ進む、下が「ける人から見て右」
    const px = narrow ? 0 : aw, py = narrow ? ah : 0, pw = w - px, ph = h - py, L0 = px + 38, R0 = px + pw - 14, T0 = py + 20, B0 = py + ph - 24, my = (T0 + B0) / 2;
    const path = []; flyTo(0, 0, 0, rad(10), ex.speed, ex.spin, ex.dist, 1 / 120, path);
    const lim = Math.max(1.5, Math.ceil(Math.abs(ex.bend) + .5)), Xp = y => L0 + (R0 - L0) * y / ex.dist, Yp = x => my + (B0 - my) * x / lim;
    c.strokeStyle = 'rgba(255,255,255,.12)'; c.lineWidth = 1; c.font = `700 10px ${FONT}`; c.fillStyle = '#94a3b8'; c.textAlign = 'right'; c.textBaseline = 'middle';
    for (let m = -lim; m <= lim; m++) { c.beginPath(); c.moveTo(L0, Yp(m)); c.lineTo(R0, Yp(m)); c.stroke(); if (m % (lim > 3 ? 2 : 1) === 0) c.fillText(m === 0 ? '0' : (m > 0 ? '右' : '左') + Math.abs(m) + 'm', L0 - 4, Yp(m)); }
    c.textAlign = 'center'; for (let d = 0; d <= ex.dist; d += ex.dist > 16 ? 10 : 5) c.fillText(d + 'm', Xp(d), B0 + 12);
    c.strokeStyle = 'rgba(255,255,255,.7)'; c.setLineDash([5, 5]); c.lineWidth = 1.5; c.beginPath(); c.moveTo(Xp(0), Yp(0)); c.lineTo(Xp(ex.dist), Yp(0)); c.stroke(); c.setLineDash([]);
    c.strokeStyle = '#fde047'; c.lineWidth = 3; c.beginPath(); c.moveTo(Xp(0), Yp(0)); for (let i = 0; i < path.length; i += 2) { if (path[i + 1] > ex.dist) break; c.lineTo(Xp(path[i + 1]), Yp(path[i])); } c.lineTo(Xp(ex.dist), Yp(ex.bend)); c.stroke();
    c.strokeStyle = '#fff'; c.lineWidth = 4; c.beginPath(); c.moveTo(Xp(ex.dist), Yp(-Math.min(lim, K.GW / 2))); c.lineTo(Xp(ex.dist), Yp(Math.min(lim, K.GW / 2))); c.stroke();
    ball(c, Xp(ex.dist) - 2, Yp(ex.bend), 6, magT * 4, false); ball(c, Xp(0), Yp(0), 6, 0, false);
    pill(c, w, h, ex.spin === 0 ? 'まっすぐ' : (ex.bend > 0 ? '右' : '左') + 'へ ' + Math.abs(ex.bend).toFixed(2) + 'm', Xp(ex.dist) - 12, Yp(ex.bend) + (ex.bend >= 0 ? -16 : 16), 'r', '#422006', 11.5, 'rgba(253,224,71,.95)');
  }
  ['xDist', 'xSpeed', 'xReact', 'xSpin'].forEach(id => $(id).addEventListener('input', exRead));
  cvG.addEventListener('click', e => { const v = ex.gv; if (!v) return; const r = cvG.getBoundingClientRect(); ex.ax = clamp((e.clientX - r.left - v.ox) / v.s, -K.GW / 2 + BR + .02, K.GW / 2 - BR - .02); ex.az = clamp((v.oz - (e.clientY - r.top)) / v.s, BR + .02, K.GH - BR - .02); ex.dirty = true; });

  // ---------- シェア ----------
  function shareText() {
    const r = g.last;
    if (r && r.result === 'goal') return '⚽ ドリブルから' + (r.sc.god ? '神シュート' : 'シュート') + 'を決めた！ ゴールから' + r.dist.toFixed(1) + 'm・時速' + kmh(r.v0) + 'km' + (r.sc.bonus.length ? '（' + r.sc.bonus.map(b => b[0].replace(/^\S+\s/, '')).join('・') + '）' : '') + ' ' + r.sc.score + '点。';
    return '⚽ ドリブルから神シュート。ゴールから' + ex.dist.toFixed(1) + 'm・秒速' + ex.speed.toFixed(1) + 'mのシュートは、ねらうと入る場所がゴールの面の' + ex.open.toFixed(0) + '%（キーパーの反応' + ex.react.toFixed(2) + '秒の設定）。';
  }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- ループ ----------
  let prev = 0, accT = 0, vis = true, visM = true, lastD = '';
  if ('IntersectionObserver' in window) { new IntersectionObserver(es => { vis = es[0].isIntersecting; }).observe($('ssWrap')); new IntersectionObserver(es => { visM = es[0].isIntersecting; }).observe(cvM); }
  function frame(now) {
    requestAnimationFrame(frame);
    const dtR = Math.min(.05, (now - prev) / 1000 || 0); prev = now;
    if (document.hidden) return;
    g.shake = Math.max(0, g.shake - dtR); g.crowd = Math.max(0, g.crowd - dtR * .25);
    accT += dtR; let n = 0; while (accT >= DT && n++ < 12) { tick(DT); accT -= DT; }
    if (g.mode === 'aim') { g.aimT += dtR; g.t += dtR; }
    if (g.mode === 'fly' || g.mode === 'done') { g.t += dtR; if (g.banner) g.banner.t += dtR; if (g.fl) { if (g.mode === 'fly') flightStep(dtR); else { g.fl.t += dtR; g.pt = g.fl.t; } } }
    for (let i = CF.length - 1; i >= 0; i--) { const q = CF[i]; q.life -= dtR; q.x += q.vx * dtR; q.y += q.vy * dtR; q.r += q.vr * dtR; if (q.life <= 0 || q.y > 1.1) CF.splice(i, 1); }
    if (vis) { draw(); if (g.mode === 'play') { const d = goalDist().toFixed(1); if (d !== lastD) { lastD = d; $('rT').textContent = d + 'm'; } } }
    if (ex.dirty) { ex.dirty = false; exCalc(); }
    else if (visM && !calm()) { magT += dtR; drawMag(); }
  }
  window.addEventListener('resize', () => { draw(); drawGoal(); drawMag(); });

  // ---------- はじめる ----------
  reset(0); manRead(); exRead(); ex.dirty = false; exCalc(); draw();
  requestAnimationFrame(frame);
  window.__t = {
    K, ST,
    calc(o) { const r = shot(Object.assign({}, o)); const sc = score(r, o.beat || 0); return Object.assign(summary(r), { score: sc.score, bonus: sc.bonus.map(b => b[0]), god: sc.god }); },
    // いまのボールの場所からうつ（ねらいのずれは、noise:true のときだけ）
    shoot(o) { o = o || {}; if (g.mode === 'done' || g.mode === 'lost' || g.mode === 'fly') reset(g.stage); if (o.bx != null) { g.b.x = +o.bx; g.p.x = +o.bx; } if (o.by != null) { g.b.y = +o.by; g.p.y = +o.by - K.BOFF; } g.kx = clamp(g.b.x * K.KOFF / Math.max(1, K.L - g.b.y), -1.2, 1.2); if (g.mode !== 'aim') enterAim(); const r = fire(o, !!o.noise, o.seed); if (!r) return null; if (o.finish !== false) { for (let i = 0; i < 400 && g.mode === 'fly'; i++) flightStep(.02); } draw(); return Object.assign(summary(r), { score: r.sc.score, bonus: r.sc.bonus.map(b => b[0]), god: r.sc.god, mode: g.mode }); },
    swipe(pts) { return swipeToShot(pts); },
    stage(n) { reset(clamp((n | 0) - 1, 0, ST.length - 1)); return g.stage + 1; },
    step(sec) { const n = Math.max(1, Math.round(sec * HZ)); for (let i = 0; i < n; i++) { if (g.mode === 'fly') flightStep(DT); else tick(DT); } draw(); return this.s; },
    input(x, y) { inp.syn = x == null ? null : { x: +x, y: +y }; },
    aim() { return enterAim(); }, back() { cancelAim(); return g.mode; },
    auto(on) { if (on) { reset(g.stage); g.auto = true; } else g.auto = false; ui(); },
    // お手本の動きでステージ n を最後まで（ねらいのずれなし）。最大 maxTry 回
    run(n, maxTry) { reset(clamp((n | 0) - 1, 0, ST.length - 1)); g.auto = true; g.aTry = 0; const _f = fire; let i = 0; const lim = 90 * HZ; while (g.mode !== 'done' && i++ < lim && g.aTry < (maxTry || 6)) { if (g.mode === 'fly') flightStep(DT); else tick(DT); } const ok = g.mode === 'done'; g.auto = false; draw(); ui(); return { stage: n, shot: ok, tries: g.aTry + 1, simSec: r3(i / HZ), beat: g.beat, last: g.last ? Object.assign(summary(g.last), { score: g.last.sc.score, bonus: g.last.sc.bonus.map(b => b[0]), god: g.last.sc.god }) : null }; },
    ex(o) { o = o || {}; if (o.dist != null) $('xDist').value = o.dist; if (o.speed != null) $('xSpeed').value = o.speed; if (o.react != null) $('xReact').value = o.react; if (o.spin != null) $('xSpin').value = o.spin; exRead(); if (o.ax != null) ex.ax = +o.ax; if (o.az != null) ex.az = +o.az; ex.dirty = false; exCalc(); return Object.assign(summary(ex.r), { open: r3(ex.open), bend20: r3(ex.bend) }); },
    bendAt(d, v, s) { return r3(bendAt(d, v, s)); },
    get s() { return { mode: g.mode, view: viewTop() ? 'top' : 'goal', stage: g.stage + 1, time: r3(g.time), beat: g.beat, lost: g.lost, auto: g.auto, sound: g.sound, calm: calm(), goalDist: r3(goalDist()),
      p: { x: r3(g.p.x), y: r3(g.p.y), v: r3(Math.hypot(g.p.vx, g.p.vy)) }, b: { x: r3(g.b.x), y: r3(g.b.y) }, kx: r3(g.kx), defs: g.defs.map(d => ({ x: r3(d.x), y: r3(d.y), st: d.st })),
      scores: g.sc.slice(), total: total(), best: JSON.parse(JSON.stringify(g.best)), last: g.last ? Object.assign(summary(g.last), { score: g.last.sc.score, bonus: g.last.sc.bonus.map(b => b[0]), god: g.last.sc.god }) : null, why: g.why, confetti: CF.length, net: !!g.net, banner: g.banner ? g.banner.text : null,
      ex: { dist: ex.dist, speed: ex.speed, react: ex.react, spin: ex.spin, ax: r3(ex.ax), az: r3(ex.az), open: r3(ex.open), result: ex.r && ex.r.result }, share: shareText() }; },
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
    js = (JS.replace("__CONST__", json.dumps(K, ensure_ascii=False)).replace("__STAGES__", json.dumps(STAGES, ensure_ascii=False))
          .replace("__EX__", json.dumps(EX, ensure_ascii=False)))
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
    <p class="ss-note" style="font-weight:400">{esc(NOTE)}</p>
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
    print(f"  実験のはじめの値 {EX}: {R_EX['result']}  tK {R_EX['tK']:.4f}s  tG {R_EX['tG'] and round(R_EX['tG'], 4)}  gap {R_EX['gap']:+.4f}m  入る場所 {OPEN_EX:.2f}%")
    print("  ゴールまでの時間: " + "  ".join(f"{d:g}m/{v:g}:{(r['tG'] or 0):.3f}s" for (d, v), r in TIME_TBL.items()))
    print("  入る場所の割合: " + "  ".join(f"{d:g}m/{v:g}:{p:.1f}%" for (d, v), p in OPEN_TBL.items()))
    print("  反応時間ごと: " + "  ".join(f"{r:g}s:{p:.1f}%" for r, p in OPEN_RE.items()))
    print("  20m先の曲がり: " + "  ".join(f"{v:g}/{s}:{b:.3f}m" for (v, s), b in BEND_TBL.items()))
    print(f"  キーパー：横3m・高さ1.9mまで 反応0.25+{KT_REF:.3f}={0.25 + KT_REF:.3f}s　曲げる力 {F_CURVE:.2f}N")
