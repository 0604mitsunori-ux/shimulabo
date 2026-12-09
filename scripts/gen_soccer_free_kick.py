# -*- coding: utf-8 -*-
"""曲がるフリーキック シミュレーター（2026-12-09・リクエスト「サッカーゲーム作って」）
   sims/soccer-free-kick/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_soccer_free_kick.py
   ゴールまでのきょり・蹴る速さ・角度・向き・回転（横／たて）を決めてフリーキックを蹴る。
   重力＋空気の抵抗＋回転で曲がる力（マグヌス効果）で3次元の軌道を計算。かべ・キーパー・ポスト／バー・的あてチャレンジ。
   数字はこのファイルの定数 K（出どころは REFS）から計算して、本文と JS の両方に入れる。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "soccer-free-kick"
NAME = "曲がるフリーキック シミュレーター"
CAT = "あそぶ・実験"
TITLE = "曲がるフリーキック シミュレーター｜回転でボールが曲がるしくみ（マグヌス効果）を蹴ってたしかめるサッカーゲーム｜シミュラボ"
DESC = ("きょり・速さ・角度・ボールの回転を決めてフリーキックを蹴る、無料のサッカーゲーム型シミュレーター。"
        "重力・空気の抵抗・回転で曲がる力（マグヌス効果）を計算して、かべをこえて曲がる軌道を3Dアニメーションで見られます。"
        "曲がった幅・最高の高さ・ゴールまでの時間もわかります。")
OG_T = "曲がるフリーキック\nシミュレーター"
OG_D = "ボールのどこを蹴る？ 回転をかけると、かべをよけてぐいっと曲がる。曲がった幅は何m？ 的をねらって5本勝負。"
H1 = "曲がるフリーキック<br>シミュレーター"
LEAD = ("ボールのどこを蹴るかをえらび、画面を引っぱってはなすと、フリーキックが飛んでいきます。"
        "回転をかけると、ボールはかべをよけて曲がります。なぜ曲がるのでしょう。蹴りながら、しくみをたしかめましょう。")
NOTE = ("💌 このシミュレーターは、リクエスト「サッカーゲーム作って」から作りました。"
        "ボールやゴールの大きさ・かべまでのきょりはサッカー競技規則の数字、空気から受ける力はサッカーボールを調べた研究の数字を使って、軌道を式で計算しています。"
        "かべの人やキーパーの動きは、ゲーム用に決めた設定です（くわしくは下の解説と参考資料）。")

# ---------- 定数（出どころは REFS。本文の数字と JS の数字は、ここから計算して入れる） ----------
K = dict(
    M=0.424,       # ボールの重さ kg（Goff & Carré 2012 が実験で使ったボール。競技規則の 410〜450g のはんい内）
    DIA=0.218,     # ボールの直径 m（同。周囲にすると約68.5cm＝競技規則の 68〜70cm のはんい内）
    RHO=1.2,       # 空気の密度 kg/m³（同）
    NU=1.54e-5,    # 空気の動粘性係数 m²/s（同。レイノルズ数の計算用）
    G=9.80665,     # 標準重力加速度 m/s²
    CD0=0.17,      # 回転なしの抗力係数（Goff & Carré 2012：15.6〜19.3 m/s の回転なしのボール）
    CDS=0.11,      # 回転で増える分。Sp=0.21 で Cd≈0.25、上限 0.28（Bray & Kerwin 2003 の 0.25〜0.30 に合わせた、このページの近似）
    CLMAX=0.35,    # 揚力係数の頭打ちの値（Goff & Carré 2012：Sp≈0.5 で CL≈0.35、それより上はほぼ横ばい）
    SP0=0.15,      # CL = CLMAX×(1−exp(−Sp/SP0))。Sp=0.21 で CL≈0.26（Bray & Kerwin 2003 の 0.23〜0.29）になるよう決めた、このページの近似
    GW=7.32, GH=2.44, POST=0.12,   # ゴール：ポストの内側どうし 7.32m、バーの下まで 2.44m、ポスト・バーの太さ 12cm以下（競技規則 第1条）
    PA=16.5, GA=5.5, PM=11.0,      # ペナルティーエリア 16.5m、ゴールエリア 5.5m、ペナルティーマーク 11m（同）
    WALLD=9.15,    # フリーキックで相手がはなれるきょり m（競技規則 第13条）
    # ↓ ここから下はゲーム用の設定（実測の数字ではない）
    WALLH=1.8, WALLW=0.5, WALL_AIM=2.2,
    KOFF=0.9, KARM=1.0, KCHEST=1.2, KREACT=[0.45, 0.35, 0.25], KSPD=[2.4, 3.0, 3.6],
    TR=0.5, TIN=0.6,
)
RB = K["DIA"] / 2
AREA = math.pi * RB * RB
KA = K["RHO"] * AREA / (2 * K["M"])
HG = K["GW"] / 2
V_ASAI, S_ASAI = 26.0, 8.0     # カーブキックの実測例：秒速26m・毎秒8回転（Asai, Seo, Kobayashi 2007）
V_ASAI2, S_ASAI2 = 27.0, 7.0   # 同：秒速27m・毎秒7回転


def coef(sp):
    f = 1 - math.exp(-sp / K["SP0"])
    return K["CD0"] + K["CDS"] * f, K["CLMAX"] * f


def wall_n(dist, pos):
    return 3 if abs(pos) > 6 else (5 if dist < 20 else 4)


def geom(dist, pos):
    side = -1 if pos < -0.5 else 1
    wx = side * K["WALL_AIM"]; wl = math.hypot(wx - pos, dist)
    ux, uy = (wx - pos) / wl, dist / wl
    n = wall_n(dist, pos)
    return dict(bx=pos, D=dist, side=side, base=math.atan2(-pos, dist), ux=ux, uy=uy, nx=uy, ny=-ux,
                wcx=pos + ux * K["WALLD"], wcy=uy * K["WALLD"], wn=n, whalf=n * K["WALLW"] / 2, kx0=-side * K["KOFF"])


def simulate(dist=22, pos=0, speed=26, elev=16, dir=0, spin=0, topspin=0, air=True, wall=True, keeper=True, level=1, tmax=None):
    """JS の simulate と同じ計算（RK4・1/1000秒きざみ）"""
    g = geom(dist, pos); G = K["G"]
    e = math.radians(elev); d = g["base"] + math.radians(dir)
    x, y, z = pos, 0.0, RB
    vx, vy, vz = speed * math.cos(e) * math.sin(d), speed * math.cos(e) * math.cos(d), speed * math.sin(e)
    hx, hy = math.cos(d), -math.sin(d)
    wS, wT = -2 * math.pi * spin, -2 * math.pi * topspin
    wx, wy, wz = wT * hx, wT * hy, wS

    def acc(vx, vy, vz):
        if not air: return 0.0, 0.0, -G
        v = math.sqrt(vx * vx + vy * vy + vz * vz)
        if v < 1e-9: return 0.0, 0.0, -G
        cx, cy, cz = wy * vz - wz * vy, wz * vx - wx * vz, wx * vy - wy * vx
        cm = math.sqrt(cx * cx + cy * cy + cz * cz)
        sp = RB * cm / (v * v) if cm > 1e-9 else 0.0
        cd, cl = coef(sp)
        kd = KA * cd * v; kl = KA * cl * v * v / cm if cm > 1e-9 else 0.0
        return -kd * vx + kl * cx, -kd * vy + kl * cy, -G - kd * vz + kl * cz

    h = 0.001; t = 0.0; apex = z; passed = False; res = None; clear = None
    while True:
        x0, y0, z0, t0 = x, y, z, t
        a1 = acc(vx, vy, vz)
        a2 = acc(vx + a1[0] * h / 2, vy + a1[1] * h / 2, vz + a1[2] * h / 2)
        a3 = acc(vx + a2[0] * h / 2, vy + a2[1] * h / 2, vz + a2[2] * h / 2)
        a4 = acc(vx + a3[0] * h, vy + a3[1] * h, vz + a3[2] * h)
        nvx = vx + (a1[0] + 2 * a2[0] + 2 * a3[0] + a4[0]) * h / 6
        nvy = vy + (a1[1] + 2 * a2[1] + 2 * a3[1] + a4[1]) * h / 6
        nvz = vz + (a1[2] + 2 * a2[2] + 2 * a3[2] + a4[2]) * h / 6
        x += (vx + nvx) / 2 * h
        y += (vy + nvy) / 2 * h; z += (vz + nvz) / 2 * h
        vx, vy, vz = nvx, nvy, nvz; t += h

        def at(fr): return x0 + (x - x0) * fr, y0 + (y - y0) * fr, z0 + (z - z0) * fr, t0 + h * fr
        if not passed:
            s0 = (x0 - pos) * g["ux"] + y0 * g["uy"]; s1 = (x - pos) * g["ux"] + y * g["uy"]
            if s1 >= K["WALLD"]:
                passed = True
                xi, yi, zi, ti = at((K["WALLD"] - s0) / (s1 - s0))
                lat = (xi - g["wcx"]) * g["nx"] + (yi - g["wcy"]) * g["ny"]
                if abs(lat) <= g["whalf"] + RB:
                    clear = zi - RB - K["WALLH"]
                    if wall and zi <= K["WALLH"] + RB: res = "wall"; x, y, z, t = xi, yi, zi, ti
        if res is None and y >= dist:
            x, y, z, t = at((dist - y0) / (y - y0))
            ax = abs(x)
            if ax < HG - RB and z < K["GH"] - RB:
                res = "goal"
                if keeper:
                    reach = K["KARM"] + K["KSPD"][level] * max(0.0, t - K["KREACT"][level])
                    if math.hypot(x - g["kx0"], max(0.0, z - K["KCHEST"])) <= reach: res = "save"
            elif ax <= HG + K["POST"] + RB and z <= K["GH"] + K["POST"] + RB:
                res = "bar" if ax < HG - RB else "post"
            else:
                res = "over" if (z > K["GH"] and ax < HG + K["POST"]) else "wide"
        if res is None and z <= RB and vz < 0:
            x, y, z, t = at((z0 - RB) / (z0 - z) if z0 != z else 1.0); res = "short"
        apex = max(apex, z)
        if res is None and t > 8: res = "short"
        if res is None and tmax and t >= tmax: res = "time"
        if res: break
    return dict(res=res, T=t, x=x, y=y, z=z, vEnd=math.sqrt(vx * vx + vy * vy + vz * vz), apex=apex,
                curve=(x - pos) * hx + y * hy, clear=clear, g=g)


def elev_for(dist, speed, spin, ztarget=2.0, air=True):
    """ゴールラインをボールの中心の高さ ztarget で通る、低いほうの打ち上げ角度（二分法）"""
    lo, hi = 2.0, 40.0
    def zg(e):
        r = simulate(dist=dist, speed=speed, elev=e, spin=spin, air=air, wall=False, keeper=False)
        return r["z"] if r["y"] >= dist - 1e-6 else -1.0
    if zg(hi) < ztarget: return None
    for _ in range(40):
        mid = (lo + hi) / 2
        if zg(mid) < ztarget: lo = mid
        else: hi = mid
    return hi


def kmh(v): return v * 3.6
def f1(v): return f"{v:.1f}"
def f2(v): return f"{v:.2f}"


SP_ASAI = RB * 2 * math.pi * S_ASAI / V_ASAI
CD_ASAI, CL_ASAI = coef(SP_ASAI)
F_MAG = 0.5 * K["RHO"] * AREA * CL_ASAI * V_ASAI ** 2
F_DRAG = 0.5 * K["RHO"] * AREA * CD_ASAI * V_ASAI ** 2
F_W = K["M"] * K["G"]
RE_ASAI = V_ASAI * K["DIA"] / K["NU"]
CIRC = math.pi * K["DIA"] * 100
BASE_KICK = dict(dist=25, pos=0, speed=V_ASAI, elev=16, dir=0)
R_S8 = simulate(**BASE_KICK, spin=S_ASAI, wall=False, keeper=False)
R_S0 = simulate(**BASE_KICK, spin=0, wall=False, keeper=False)
R_VAC = simulate(**BASE_KICK, spin=S_ASAI, air=False, wall=False, keeper=False)
R_PW = simulate(dist=30, pos=0, speed=27.5, elev=17, dir=0, spin=9, wall=False, keeper=False)
R_PW1 = simulate(dist=60, pos=0, speed=27.5, elev=17, dir=0, spin=9, wall=False, keeper=False, tmax=1.0)   # 蹴ってから1秒後   # Physics World の見つもり（25〜30m/s・8〜10回転・30m）とくらべる用


def spin_table():
    rows = ""
    for s in (0, 2, 4, 6, 8, 10, 12):
        r = simulate(**BASE_KICK, spin=s, wall=False, keeper=False)
        sp = RB * 2 * math.pi * s / V_ASAI
        rows += (f"<tr><td><b>{s}回転</b></td><td>{sp:.2f}</td><td>{coef(sp)[1]:.2f}</td>"
                 f"<td><b>{abs(r['curve']):.2f}m</b></td><td>{r['T']:.2f}秒</td><td>時速{kmh(r['vEnd']):.0f}km</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>横回転<br>（1秒あたり）</th><th>回転の強さ Sp</th><th>揚力係数 CL</th>'
            '<th>曲がった幅<br>（25m先で）</th><th>ゴールまでの時間</th><th>ゴールでの速さ</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def air_table():
    def row(n, r):
        return (f"<tr><td><b>{n}</b></td><td>{r['T']:.2f}秒</td><td>時速{kmh(r['vEnd']):.0f}km</td><td>{r['apex']:.2f}m</td>"
                f"<td>{r['z']:.2f}m</td><td>{abs(r['curve']):.2f}m</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>条件</th><th>ゴールまでの時間</th><th>ゴールでの速さ</th><th>最高の高さ</th>'
            '<th>ゴールラインでの高さ</th><th>曲がった幅</th></tr></thead><tbody>'
            + row("空気あり・毎秒8回転", R_S8) + row("空気あり・回転なし", R_S0) + row("空気なし（真空）", R_VAC) + '</tbody></table></div>')


DIST_ROWS = []
for _d in (16.5, 20, 25, 30):
    _e = elev_for(_d, V_ASAI, S_ASAI)
    _r = simulate(dist=_d, speed=V_ASAI, elev=_e, spin=S_ASAI, wall=False, keeper=False) if _e else None
    DIST_ROWS.append((_d, _e, _r))


def dist_table():
    rows = ""
    for d, e, r in DIST_ROWS:
        if r is None: rows += f"<tr><td><b>{d:g}m</b></td><td colspan='4'>この速さではとどかない</td></tr>"; continue
        cl = r["clear"]
        wall_txt = ("こえる" if cl is None or cl > 0 else "こえない") + ("" if cl is None else "（%+.2fm）" % cl)
        rows += (f"<tr><td><b>{d:g}m</b></td><td>約{e:.1f}°</td><td><b>{r['T']:.2f}秒</b></td><td>時速{kmh(r['vEnd']):.0f}km</td>"
                 f"<td>{wall_txt}</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>ゴールまでのきょり</th><th>打ち上げる角度</th><th>ゴールまでの時間</th>'
            '<th>ゴールでの速さ</th><th>正面の高さ1.8mのかべを</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def const_table():
    rows = [
        ("ボールの重さ", f"{K['M'] * 1000:.0f}g", "研究で使われたボールの重さ（競技規則では410〜450g）"),
        ("ボールの直径", f"{K['DIA'] * 100:.1f}cm（周囲 約{CIRC:.1f}cm）", "同じ研究のボール（競技規則では周囲68〜70cm）"),
        ("ゴールの大きさ", f"はば{K['GW']}m × 高さ{K['GH']}m", "競技規則（ポストの内側どうし、バーの下まで）"),
        ("ポスト・バーの太さ", f"{K['POST'] * 100:.0f}cm", "競技規則（12cm以下）"),
        ("かべまでのきょり", f"{K['WALLD']}m", "競技規則（相手はボールから9.15m以上はなれる）"),
        ("空気の密度", f"{K['RHO']}kg/m³", "研究で使われた値"),
        ("重力加速度", f"{K['G']}m/s²", "標準の値"),
        ("抗力係数 Cd", f"{K['CD0']}（回転なし）〜{K['CD0'] + K['CDS']:.2f}", "回転なしは研究の実測。回転ありは研究の0.25〜0.30に合わせた近似"),
        ("揚力係数 CL", f"0〜{K['CLMAX']}", f"研究の実測（Sp≈0.5で約0.35、それより上は横ばい）に合わせた近似"),
    ]
    body = "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return ('<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>使った数字</th><th>出どころ</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>')


FAQ = [
    ("フリーキックのボールは、なぜ曲がるのですか？",
     "ボールが回転しながら飛ぶと、ボールのまわりの空気の流れが左右でちがってきます。空気はボールの後ろで片方にかたよって流れ、その反対向きにボールがおされます。"
     "これを「マグヌス効果」といいます。上から見て時計回りに回るボールは右へ、反時計回りに回るボールは左へ曲がります。"),
    ("ボールのどこを蹴ると、どちらに曲がりますか？",
     "ボールの中心より右がわを蹴ると、ボールは上から見て反時計回りに回り、左へ曲がります。左がわを蹴ると右へ曲がります。"
     "中心より下を蹴るとバックスピン（下から上への回転）がかかって落ちにくくなり、上を蹴るとたて回転（ドライブ回転）がかかって早く落ちます。"),
    ("フリーキックは、どのくらい曲がりますか？",
     f"このシミュレーターで、25m先のゴールへ秒速{V_ASAI:.0f}m（時速{kmh(V_ASAI):.0f}km）・毎秒{S_ASAI:.0f}回転の横回転で蹴ると、まっすぐの線から約{abs(R_S8['curve']):.1f}m曲がります。"
     "研究者の見つもりでも、秒速25〜30m・毎秒8〜10回転のボールは、約1秒飛ぶあいだに最大で約4m曲がるとされています（Physics World 1998）。"),
    ("かべは、なぜ9.15mはなれて立つのですか？",
     "サッカー競技規則で、フリーキックのとき相手の選手は、ボールから9.15m（10ヤード）以上はなれなければならないと決まっているからです。"
     "10ヤードをメートルになおすと9.144mで、これを9.15mとしています。"),
    ("空気がなかったら、ボールは曲がりますか？",
     "曲がりません。回転で曲がる力（マグヌス効果）は、空気がボールをおす力だからです。空気がなければ、ボールは回転していても、重力だけを受けて「放物線」というきれいな山なりの線をえがきます。"
     f"空気の抵抗もなくなるので、上の例ではゴールに着くときの速さは時速{kmh(R_VAC['vEnd']):.0f}km（空気ありでは時速{kmh(R_S8['vEnd']):.0f}km）になります。"),
    ("無回転シュート（ぶれ球）は、蹴れますか？",
     "回転を0にして蹴ることはできますが、このシミュレーターでは「ぶれ」は計算していません。回転なしのボールは、まっすぐ（横には曲がらずに）飛びます。"
     "本当の無回転のボールは、ボールの後ろにできる空気のうず（渦）が不規則に変わるため、ゆらゆらと予想しにくい動きをすることがあります。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "重力・空気の抵抗・回転で曲がる力の3つを、サッカーボールの研究で測られた係数を使って計算しています。ただし、係数は研究の数字に合わせた近似の式で、飛んでいるあいだ回転は弱まらないとしています。"
     "風、ボールのぬい目、無回転のぶれ、地面でのバウンドは計算していません。かべの人の大きさやキーパーの反応は、ゲーム用に決めた設定です。めやすとして楽しんでください。"),
]
REL = [("yakyu-kyusoku", "⚾", "球速→反応時間シミュレーター"), ("houbutsu-undou", "🎯", "放物運動のシミュレーター"),
       ("kami-hikouki", "✈️", "紙飛行機を飛ばすシミュレーター"), ("hansha-shinkei", "⚡", "反射神経テスト"),
       ("vertical-jump", "🦘", "垂直跳び 評価シミュレーター"), ("taiyoukei-tsukuru", "🪐", "自分だけの太陽系を作ろう")]

QUIZ = [
    ("問1　ボールの右がわを蹴ると、ボールはどちらに曲がる？",
     "<b>左</b>。右がわを蹴ると、ボールは上から見て反時計回りに回ります。回転しているボールは、進む向きに対して、前の面が動いていく方向へ曲がります。"),
    ("問2　フリーキックのかべは、ボールから何mはなれる？",
     f"<b>{K['WALLD']}m</b>（10ヤード）。サッカー競技規則で決まっています。"),
    (f"問3　25m先のゴールへ、秒速{V_ASAI:.0f}mで蹴ったボールは、何秒くらいでとどく？",
     f"<b>約{R_S8['T']:.1f}秒</b>（このシミュレーターの計算で{R_S8['T']:.2f}秒）。キーパーは、ボールが飛んでいる短い時間で、反応して動かなければなりません。"),
    ("問4　空気がない月の上でフリーキックを蹴ると、回転でボールは曲がる？",
     "<b>曲がらない</b>。曲がる力は、空気がボールをおす力です。空気がないと、ボールはどんなに回転していても曲がりません。"),
]

ARTICLE = f"""
<h2>このシミュレーターのしくみ・あそび方</h2>
<ol>
<li><b>ボールのどこを蹴るか</b>を、ボールの絵をタップしてえらびます。中心からずれた所を蹴ると、ボールに回転がかかります。</li>
<li>大きな画面を<b>下に引っぱって、はなす</b>と蹴ります。長く引くほど速く、左右にずらすと蹴る向きが変わります（パチンコのゴムと同じで、引いた向きの反対に飛びます）。</li>
<li>スライダーを使うと、きょり・速さ・打ち上げる角度・向き・回転を細かく決められます。「⚽ このまま蹴る」ボタンでも蹴れます。</li>
<li>蹴ったあと、<b>曲がった幅・最高の高さ・ゴールまでの時間・ゴールでの速さ</b>が出ます。下の図で「回転なしならこう飛ぶ」点線とくらべられます。</li>
<li>「🎯 的あてチャレンジ」は5本勝負。光っている的（ゴールの四すみ）をねらいます。ベスト記録は、この端末に保存されます。</li>
</ol>

<h2>ボールにはたらく3つの力</h2>
<p>飛んでいるボールには、3つの力がはたらきます。このシミュレーターは、この3つを1000分の1秒ごとに計算して、ボールの位置を少しずつ進めています。</p>
<ul>
<li><b>重力</b>：地球がボールを下に引く力。重さ{K['M'] * 1000:.0f}gのボールでは約{F_W:.1f}N（ニュートン）です。</li>
<li><b>空気の抵抗（抗力）</b>：進む向きと反対向きにはたらく力。速いほど大きくなります（速さの2乗に比例）。</li>
<li><b>回転で曲がる力（マグヌス効果・揚力）</b>：回転の軸と進む向きの両方に直角な向きにはたらく力。横回転なら左右に、たて回転なら上下にはたらきます。</li>
</ul>
<p>式で書くと、抗力は ½×Cd×空気の密度×ボールの断面積×速さ²、曲がる力は ½×CL×空気の密度×ボールの断面積×速さ² です。Cd（抗力係数）とCL（揚力係数）は、ボールの形や回転で決まる数字で、実験で測られています。</p>
<p>たとえば、秒速{V_ASAI:.0f}m（時速{kmh(V_ASAI):.0f}km）・毎秒{S_ASAI:.0f}回転のカーブキックでは、曲がる力は約{F_MAG:.1f}N、空気の抵抗は約{F_DRAG:.1f}Nと計算されます。重力（約{F_W:.1f}N）とほぼ同じ大きさの力で、横におされ続けることになります。</p>

<h2>回転すると、なぜ曲がる？（マグヌス効果）</h2>
<p>ボールが回転しながら進むと、ボールの表面にくっついた空気も、いっしょに引きずられます。すると、ボールの片がわでは空気が後ろまで回りこみ、もう片がわでは早くはがれます。空気の流れがボールの後ろで片方にかたよるので、その反対向きにボールがおされます。これが<b>マグヌス効果</b>です。</p>
<p>回転の強さは、<b>スピンパラメータ Sp</b>（ボールの表面が回る速さ ÷ ボールが進む速さ）であらわします。秒速{V_ASAI:.0f}m・毎秒{S_ASAI:.0f}回転なら、Sp は約{SP_ASAI:.2f}です。Sp が大きいほど曲がる力は強くなりますが、Sp が0.3をこえるあたりから、あまりふえなくなります（頭打ち）。</p>

<h2>回転の数と、曲がる幅</h2>
<p>ゴール正面・25mのきょりから、秒速{V_ASAI:.0f}m・打ち上げ16°で、横回転だけを変えて蹴ったときの計算です（かべ・キーパーなし）。「曲がった幅」は、蹴り出した向きのまっすぐな線から、横にどれだけずれたかです。</p>
{spin_table()}
<p>回転なしでは曲がった幅は0mです。回転をふやすと曲がる幅は大きくなりますが、ふえ方はだんだん小さくなります。また、回転が多いほど空気の抵抗も少し大きくなるので、ゴールに着くのが少しおそくなります。</p>
<p>大学の研究で、カーブキックのボールは秒速{V_ASAI:.0f}m・毎秒{S_ASAI:.0f}回転、秒速{V_ASAI2:.0f}m・毎秒{S_ASAI2:.0f}回転と測られた例があります。研究者の見つもりでは、秒速25〜30m・毎秒8〜10回転のボールは、30m飛ぶあいだ（約1秒）に最大で約4m曲がるとされています。このシミュレーターで、秒速27.5m・毎秒9回転で蹴ると、蹴ってから1秒後の横へのずれは約{abs(R_PW1['curve']):.1f}mで、見つもりとほぼ同じです。ただし、空気の抵抗でボールがおそくなるので、1秒で進むのは約{R_PW1['y']:.0f}mです。30m先にとどくのは{R_PW['T']:.2f}秒後で、そのときには約{abs(R_PW['curve']):.1f}m曲がっています（回転が弱まらないとした場合。本当のボールは回転が少しずつ弱まるので、これより小さくなります）。</p>

<h2>空気がなかったら？</h2>
<p>同じ蹴り方（25m・秒速{V_ASAI:.0f}m・打ち上げ16°）で、空気がある時と、ない時（真空）をくらべます。</p>
{air_table()}
<p>空気がないと、ボールは曲がらず、速さもほとんど落ちません（上がって下りた分だけ変わります）。ゴールラインでの高さは{R_VAC['z']:.2f}mで、空気があるとき（回転なし）より{R_VAC['z'] - R_S0['z']:.2f}m高くなり、バーすれすれです。フリーキックがゴールのわくに入りやすいのは、空気の抵抗でボールがおそくなり、早く落ちてくるおかげでもあるのです。下の図の「空気なしもくらべる」を入れると、真空での軌道が水色の点線で出ます。</p>

<h2>かべとキーパー：どのくらいの時間でとどく？</h2>
<p>フリーキックでは、相手の選手はボールから<b>{K['WALLD']}m</b>以上はなれて、かべを作ります（サッカー競技規則 第13条）。蹴る人は、かべの上をこえるか、かべの横を曲げて通すかを考えます。</p>
<p>秒速{V_ASAI:.0f}m・毎秒{S_ASAI:.0f}回転で、ゴールラインを高さ2mで通るように蹴ったとき、ゴールまでの時間は次のようになります。</p>
{dist_table()}
<p>近いほど、キーパーが使える時間は短くなります。そのかわり、近いとボールを急に上げて急に落とさなければならず、かべをこえるのがむずかしくなります。たて回転（ドライブ回転）をかけると、ボールが早く落ちるので、かべをこえてからゴールのわくに入れやすくなります。</p>

<h2>無回転シュート（ぶれ球）について</h2>
<p>ほとんど回転しないボールは、ゆらゆらと予想しにくい動きをすることがあります。回転しないボールの後ろでは、空気のうず（渦）のでき方が不規則に変わり、ボールをおす向きがふらふら変わるためと考えられています。野球のナックルボールと同じしくみです。</p>
<p><b>このシミュレーターでは、ぶれは計算していません。</b>回転を0にすると、ボールは横に曲がらず、まっすぐ飛びます。</p>

<h2>使った数字</h2>
{const_table()}
<p>サッカーボールは、速さが秒速14mくらいより上だと、空気の抵抗が急に小さくなることが知られています（ドラッグクライシス。レイノルズ数でいうと約22万〜30万が境目）。秒速{V_ASAI:.0f}mのボールのレイノルズ数は約{RE_ASAI / 1e4:.0f}万で、境目より上です。このシミュレーターは、速いボール用の小さい抗力係数を、飛んでいるあいだずっと使っています。</p>

<h2>たしかめクイズ</h2>
<div class="fk-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること（めやす）</h2>
<ul>
<li>抗力係数 Cd と揚力係数 CL は、研究で測られた数字に合うように作った近似の式で計算しています（Cd＝{K['CD0']}＋{K['CDS']}×f、CL＝{K['CLMAX']}×f、f＝1−exp(−Sp÷{K['SP0']})）。この式そのものは、このページで作っためやすです。</li>
<li>飛んでいるあいだ、回転は弱まらないとしています。ボールがおそくなって空気の抵抗が大きくなること（ドラッグクライシス）は入れていません。</li>
<li>風、気温や標高による空気のちがい、ボールのぬい目やパネルの形、無回転のぶれは計算していません。</li>
<li>地面でのバウンドは計算していません。ゴールより前で地面に落ちたら「とどかなかった」としています（落ちたあとの絵の動きは、見た目だけです）。</li>
<li>ポストやバーに当たったボールは、ゴールに入らないとしています（本当は、当たって入ることもあります）。</li>
<li>かべの人は、高さ{K['WALLH']}m・はば{K['WALLW']}mで、ジャンプしないとしています。人数はきょりと位置で3〜5人にしています。これはゲーム用の設定です。</li>
<li>キーパーは、反応するまでの時間（やさしい{K['KREACT'][0]}秒・ふつう{K['KREACT'][1]}秒・つよい{K['KREACT'][2]}秒）がすぎてから、決まった速さ（毎秒{K['KSPD'][0]}m・{K['KSPD'][1]}m・{K['KSPD'][2]}m）でボールへ向かい、うでの長さ{K['KARM']}mまでとどくとしています。これもゲーム用の設定で、本物の選手を測った数字ではありません。</li>
<li>「最高の高さ」「ゴールラインでの高さ」は、ボールの中心の高さです。「ゴールまでの時間」は、蹴ってからゴールライン（または、かべ・地面）に着くまでの時間です。</li>
</ul>

<h2>まとめ：曲がるのは、空気がおしているから</h2>
<p>回転するボールは、空気におされて曲がります。回転が多いほど、速いほど、曲げる力は大きくなります。空気がなければ、ボールは曲がりません。上のシミュレーターで、蹴る場所・速さ・角度を変えて、かべをよけてゴールのすみに入る軌道をさがしてみましょう。</p>
"""

REFS = [
    "国際サッカー評議会（IFAB）“Laws of the Game 2026/27” Law 1 The Field of Play https://www.theifab.com/laws/latest/the-field-of-play/ （ゴール：ポストの内側どうし7.32m、バーの下まで2.44m、ポスト・バーは12cm以下。ペナルティーエリア16.5m、ゴールエリア5.5m、ペナルティーマーク11m）",
    "IFAB “Laws of the Game 2026/27” Law 2 The Ball https://www.theifab.com/laws/latest/the-ball/ （ボール：周囲68〜70cm、重さ410〜450g）",
    "IFAB “Laws of the Game 2026/27” Law 13 Free Kicks https://www.theifab.com/laws/latest/free-kicks/ （相手はボールから9.15m以上はなれる）。日本語版は、日本サッカー協会（JFA）「サッカー競技規則」https://www.jfa.jp/laws/",
    "Goff, J. E. & Carré, M. J. (2012) “Investigations into soccer aerodynamics via trajectory analysis and dust experiments”, Procedia Engineering 34: 158–163 https://doi.org/10.1016/j.proeng.2012.04.028 （ボールの直径 約0.218m・重さ 約0.424kg・断面積 約0.0375m²、空気の密度 約1.2kg/m³、動粘性係数 約1.54×10⁻⁵m²/s。回転なしのボールの抗力係数 約0.17。揚力係数は Sp≈0.5 で約0.35、Sp が0.3より上では横ばいに近づく。ドラッグクライシスは秒速14m付近）",
    "Bray, K. & Kerwin, D. G. (2003) “Modelling the flight of a soccer ball in a direct free kick”, Journal of Sports Sciences 21(2): 75–85 https://doi.org/10.1080/0264041031000070994 （フリーキックのボールの抗力係数 0.25〜0.30、揚力係数 0.23〜0.29）",
    "Asai, T., Seo, K., Kobayashi, O. & Sakashita, R. (2007) “Fundamental aerodynamics of the soccer ball”, Sports Engineering 10: 101–109 https://doi.org/10.1007/BF02844207 （サッカーボールの臨界レイノルズ数は2.2×10⁵〜3.0×10⁵。回転なし・回転ありのどちらも、それより上では抗力係数が小さい）",
    "Asai, T., Seo, K. & Kobayashi, O. (2007) “A study of soccer ball aerodynamics”, 体育学研究 52(1): 29–38 https://www.jstage.jst.go.jp/article/jjpehss/52/1/52_3/_article/-char/en （カーブキックのボール：秒速26m・毎秒8回転、秒速27m・毎秒7回転）",
    "Asai, T., Akatsuka, T. & Haake, S. (1998) “The physics of football”, Physics World, 1998年6月 https://physicsworld.com/a/the-physics-of-football/ （秒速25〜30m・毎秒8〜10回転のボールにはたらく曲げる力は約3.5N、30m・約1秒の飛行で最大約4m曲がるという見つもり）",
    "Dupeux, G., Le Goff, A., Quéré, D. & Clanet, C. (2010) “The spinning ball spiral”, New Journal of Physics 12: 093004 https://doi.org/10.1088/1367-2630/12/9/093004 （サッカーの代表的な値として 初速 秒速30m・スピンパラメータ0.21。回転するボールは、おそくなるほど曲がり方が急になる）",
    "NASA Glenn Research Center “Soccer – Beginner’s Guide to Aeronautics” https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/soccer （回転するサッカーボールの抗力係数・揚力係数のめやす 0.25）",
    "かべの人の大きさ・人数、キーパーの反応時間・動く速さ・とどくはんい、的の大きさ、得点のつけ方は、このページでゲーム用に決めた設定です。抗力係数・揚力係数をスピンパラメータからもとめる式も、上の研究の数字に合わせてこのページで作っためやすです。",
]

STAGE = r"""
<style>
.panel h2.fk-h{margin:24px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.fk-h:first-child{margin-top:0}
#fkWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #0f172a;background:#0b1220}
#fkMain{display:block;width:100%;aspect-ratio:16/10;touch-action:none;cursor:grab;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
.fk-ov{position:absolute;right:8px;top:8px;display:flex;gap:6px}
.fk-ov button{border:0;border-radius:999px;background:rgba(15,23,42,.8);color:#fff;font:inherit;font-weight:800;font-size:12.5px;padding:8px 12px;cursor:pointer;min-height:38px;box-shadow:0 0 0 1px rgba(148,163,184,.35) inset}
.fk-ov button:disabled{opacity:.45}
.fk-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.fk-stat{font-size:13.5px;font-weight:800;color:#14532d;background:#ecfdf5;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.7}
.fk-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.fk-ctrl .btn{width:auto;padding:11px 16px;min-height:44px}
.fk-grid{display:grid;grid-template-columns:200px minmax(0,1fr);gap:14px 20px;margin-top:12px;align-items:start}
.fk-padbox{background:#f8fafc;border:1px solid var(--line);border-radius:14px;padding:10px;text-align:center}
.fk-padbox b{display:block;font-size:13.5px;margin-bottom:6px}
#fkPad{display:block;width:150px;height:150px;margin:0 auto;touch-action:none;cursor:crosshair;-webkit-user-select:none;user-select:none}
.fk-padbox p{font-size:12px;color:var(--ink-2);margin:6px 0 0;line-height:1.6;min-height:3.2em}
.fk-sl{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px 18px}
.fk-sl div{min-width:0}
.fk-sl label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:13px}
.fk-sl label b{font-size:13.5px;color:#15803d;font-variant-numeric:tabular-nums;text-align:right;overflow-wrap:anywhere}
.fk-sl input[type=range]{width:100%;height:32px;accent-color:#16a34a}
.fk-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.fk-chips button,.fk-chips label{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px;display:inline-flex;align-items:center;gap:6px}
.fk-chips button.on{background:#ecfdf5;border-color:#16a34a;color:#14532d}
.fk-chips label input{accent-color:#16a34a;width:16px;height:16px;margin:0}
.fk-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;align-self:center}
.fk-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:4px}
.fk-sum div{background:#ecfdf5;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.fk-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.fk-sum b{display:block;font-size:19px;color:#14532d;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.fk-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.fk-note{font-size:13.5px;color:var(--ink);background:#ecfdf5;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7}
#fkMap{display:block;width:100%;aspect-ratio:16/11;border-radius:14px;background:#0f3d24;touch-action:pan-y}
.fk-leg{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:12.5px;color:var(--ink-2);margin:8px 0 0}
.fk-leg i{display:inline-block;width:22px;height:0;border-top:3px solid #facc15;vertical-align:middle;margin-right:5px}
.fk-leg i.ns{border-top:3px dotted #94a3b8}.fk-leg i.vc{border-top:3px dotted #38bdf8}.fk-leg i.gd{border-top:2px dashed #f97316}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:560px}
.fk-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.fk-quiz summary{cursor:pointer;font-weight:700}
.fk-quiz p{margin:8px 0 2px}
@media (max-width:760px){.fk-sum{grid-template-columns:repeat(2,minmax(0,1fr))}.fk-grid{grid-template-columns:1fr}.fk-padbox{display:grid;grid-template-columns:150px minmax(0,1fr);gap:4px 12px;text-align:left;align-items:center}.fk-padbox b{grid-column:1/-1}.fk-padbox p{margin:0}#fkPad{margin:0}}
@media (max-width:640px){#fkWrap{margin:0 10px}#fkMain{aspect-ratio:4/5}#fkMap{aspect-ratio:1/1.25}.fk-sl{grid-template-columns:1fr}.fk-ctrl .btn{padding:11px 13px}.fk-sum b{font-size:17px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="fk-h">① フリーキックを蹴る</h2>
    <div id="fkWrap">
      <canvas id="fkMain" aria-label="キッカーの後ろから見たフリーキックの場面。ボール、かべ、キーパー、ゴールが見えます"></canvas>
      <div class="fk-ov"><button type="button" id="fkReplay" disabled>🎬 スロー再生</button></div>
    </div>
    <p class="fk-hint">👇 大きな画面を<b>下に引っぱって、はなす</b>と蹴ります（長く引くほど速く、左右にずらすと向きが変わります）。画面の上で指を動かしても、ページは動きません。ページを送るときは、画面の外をさわってください。</p>
    <p class="fk-stat" id="fkStat"></p>
    <div class="fk-ctrl">
      <button class="btn btn-primary" id="fkKick" type="button">⚽ このまま蹴る</button>
      <button class="btn btn-ghost" id="fkCh" type="button">🎯 的あてチャレンジ（5本）</button>
    </div>

    <div class="fk-grid">
      <div class="fk-padbox">
        <b>👟 ボールのどこを蹴る？</b>
        <canvas id="fkPad" width="150" height="150" aria-label="ボールを後ろから見た絵。蹴る場所をタップでえらびます"></canvas>
        <p id="fkPadT"></p>
      </div>
      <div>
        <div class="fk-sl">
          <div><label for="fDist"><span>📏 ゴールまでのきょり</span><b id="vDist"></b></label><input type="range" id="fDist" min="16.5" max="35" step="0.5" value="22"></div>
          <div><label for="fPos"><span>↔ 蹴る位置（左右）</span><b id="vPos"></b></label><input type="range" id="fPos" min="-10" max="10" step="0.5" value="0"></div>
          <div><label for="fSpeed"><span>💨 蹴る速さ</span><b id="vSpeed"></b></label><input type="range" id="fSpeed" min="15" max="32" step="0.5" value="26"></div>
          <div><label for="fElev"><span>📐 打ち上げる角度</span><b id="vElev"></b></label><input type="range" id="fElev" min="4" max="32" step="0.5" value="16.5"></div>
          <div><label for="fDir"><span>🧭 左右の向き</span><b id="vDir"></b></label><input type="range" id="fDir" min="-20" max="20" step="0.2" value="-2"></div>
          <div><label for="fSpin"><span>🌀 横回転</span><b id="vSpin"></b></label><input type="range" id="fSpin" min="-12" max="12" step="0.5" value="8"></div>
          <div><label for="fTop"><span>🔃 たて回転</span><b id="vTop"></b></label><input type="range" id="fTop" min="-8" max="8" step="0.5" value="0"></div>
        </div>
        <div class="fk-chips" id="fkPre"><span class="fk-lab">お手本</span></div>
      </div>
    </div>
    <div class="fk-chips">
      <span class="fk-lab">設定</span>
      <label><input type="checkbox" id="oWall" checked>かべ</label>
      <label><input type="checkbox" id="oKeep" checked>キーパー</label>
      <label><input type="checkbox" id="oSlow">スローで見る</label>
      <label><input type="checkbox" id="oGuide">予想の線を出す（れんしゅう用）</label>
    </div>
    <div class="fk-chips" id="fkLv"><span class="fk-lab">キーパー</span><button type="button" data-l="0">やさしい</button><button type="button" data-l="1">ふつう</button><button type="button" data-l="2">つよい</button></div>

    <h2 class="fk-h">② 結果</h2>
    <div class="fk-sum">
      <div><span>曲がった幅</span><b id="rCurve">—</b><small id="rCurveS">まっすぐの線から横に</small></div>
      <div><span>最高の高さ</span><b id="rApex">—</b><small>ボールの中心</small></div>
      <div><span id="rTimeL">ゴールまでの時間</span><b id="rTime">—</b><small id="rTimeS">蹴ってから</small></div>
      <div><span id="rVL">ゴール到達時の速さ</span><b id="rV">—</b><small id="rVS"></small></div>
    </div>
    <p class="fk-note" id="fkNote">まだ蹴っていません。上の画面を下に引っぱって、はなしてみましょう。</p>

    <h2 class="fk-h">③ 上から見た図・横から見た図</h2>
    <canvas id="fkMap" aria-label="上から見た図と横から見た図。ボールの軌道と、回転なしの場合の点線"></canvas>
    <div class="fk-leg"><span><i></i>今回の軌道</span><span><i class="ns"></i>回転なしならこう飛ぶ</span><span><i class="vc"></i>空気なし（真空）</span><span><i class="gd"></i>予想の線</span></div>
    <div class="fk-chips"><label><input type="checkbox" id="oVac">空気なしもくらべる</label></div>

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
  const lerp = (a, b, t) => a + (b - a) * t;
  const rad = d => d * Math.PI / 180, deg = r => r * 180 / Math.PI;
  const sm = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const RB = K.DIA / 2, AREA = Math.PI * RB * RB, KA = K.RHO * AREA / (2 * K.M), HG = K.GW / 2, G = K.G;

  // ---------- 物理（重力＋空気の抵抗＋回転で曲がる力） ----------
  const coef = sp => { const f = 1 - Math.exp(-sp / K.SP0); return [K.CD0 + K.CDS * f, K.CLMAX * f]; };
  const wallN = (dist, pos) => Math.abs(pos) > 6 ? 3 : dist < 20 ? 5 : 4;
  function geom(dist, pos) {
    const side = pos < -0.5 ? -1 : 1, wx = side * K.WALL_AIM, wl = Math.hypot(wx - pos, dist), ux = (wx - pos) / wl, uy = dist / wl, n = wallN(dist, pos);
    return { bx: pos, D: dist, side, base: Math.atan2(-pos, dist), ux, uy, nx: uy, ny: -ux, wcx: pos + ux * K.WALLD, wcy: uy * K.WALLD, wn: n, whalf: n * K.WALLW / 2, kx0: -side * K.KOFF };
  }
  function simulate(p, o) {
    o = Object.assign({ air: true, wall: true, keeper: true, level: 1 }, o || {});
    const g = geom(p.dist, p.pos), e = rad(p.elev), d = g.base + rad(p.dir);
    let x = g.bx, y = 0, z = RB, t = 0;
    let vx = p.speed * Math.cos(e) * Math.sin(d), vy = p.speed * Math.cos(e) * Math.cos(d), vz = p.speed * Math.sin(e);
    const hx = Math.cos(d), hy = -Math.sin(d);
    const wS = -2 * Math.PI * (p.spin || 0), wT = -2 * Math.PI * (p.topspin || 0);
    const wx = wT * hx, wy = wT * hy, wz = wS;
    const acc = (vx, vy, vz) => {
      if (!o.air) return [0, 0, -G];
      const v = Math.sqrt(vx * vx + vy * vy + vz * vz); if (v < 1e-9) return [0, 0, -G];
      const cx = wy * vz - wz * vy, cy = wz * vx - wx * vz, cz = wx * vy - wy * vx, cm = Math.sqrt(cx * cx + cy * cy + cz * cz);
      const sp = cm > 1e-9 ? RB * cm / (v * v) : 0, c = coef(sp), kd = KA * c[0] * v, kl = cm > 1e-9 ? KA * c[1] * v * v / cm : 0;
      return [-kd * vx + kl * cx, -kd * vy + kl * cy, -G - kd * vz + kl * cz];
    };
    const h = 0.001, pts = [[0, x, y, z]];
    let apex = z, apexT = 0, apexY = 0, passed = false, res = null, clear = null, n = 0, tWall = null, save = null;
    while (!res) {
      const x0 = x, y0 = y, z0 = z, t0 = t;
      const a1 = acc(vx, vy, vz), a2 = acc(vx + a1[0] * h / 2, vy + a1[1] * h / 2, vz + a1[2] * h / 2), a3 = acc(vx + a2[0] * h / 2, vy + a2[1] * h / 2, vz + a2[2] * h / 2), a4 = acc(vx + a3[0] * h, vy + a3[1] * h, vz + a3[2] * h);
      const nvx = vx + (a1[0] + 2 * a2[0] + 2 * a3[0] + a4[0]) * h / 6, nvy = vy + (a1[1] + 2 * a2[1] + 2 * a3[1] + a4[1]) * h / 6, nvz = vz + (a1[2] + 2 * a2[2] + 2 * a3[2] + a4[2]) * h / 6;
      x += (vx + nvx) / 2 * h; y += (vy + nvy) / 2 * h; z += (vz + nvz) / 2 * h; vx = nvx; vy = nvy; vz = nvz; t += h;
      const at = fr => { x = x0 + (x - x0) * fr; y = y0 + (y - y0) * fr; z = z0 + (z - z0) * fr; t = t0 + h * fr; };
      if (!passed) {
        const s0 = (x0 - g.bx) * g.ux + y0 * g.uy, s1 = (x - g.bx) * g.ux + y * g.uy;
        if (s1 >= K.WALLD) {
          passed = true; const fr = (K.WALLD - s0) / (s1 - s0), xi = x0 + (x - x0) * fr, yi = y0 + (y - y0) * fr, zi = z0 + (z - z0) * fr;
          const lat = (xi - g.wcx) * g.nx + (yi - g.wcy) * g.ny; tWall = t0 + h * fr;
          if (Math.abs(lat) <= g.whalf + RB) { clear = zi - RB - K.WALLH; if (o.wall && zi <= K.WALLH + RB) { res = 'wall'; at(fr); } }
        }
      }
      if (!res && y >= g.D) {
        at((g.D - y0) / (y - y0)); const ax = Math.abs(x);
        if (ax < HG - RB && z < K.GH - RB) {
          res = 'goal';
          const reach = K.KARM + K.KSPD[o.level] * Math.max(0, t - K.KREACT[o.level]), need = Math.hypot(x - g.kx0, Math.max(0, z - K.KCHEST));
          save = { reach, need }; if (o.keeper && need <= reach) res = 'save';
        } else if (ax <= HG + K.POST + RB && z <= K.GH + K.POST + RB) res = ax < HG - RB ? 'bar' : 'post';
        else res = (z > K.GH && ax < HG + K.POST) ? 'over' : 'wide';
      }
      if (!res && z <= RB && vz < 0) { at(z0 !== z ? (z0 - RB) / (z0 - z) : 1); res = 'short'; }
      if (z > apex) { apex = z; apexT = t; apexY = y; }
      if (!res && t > 8) res = 'short';
      if (++n % 5 === 0 || res) pts.push([t, x, y, z]);
    }
    const tg = (res === 'goal' || res === 'save') ? targetAt(x, z) : -1;
    return { res, pts, T: t, xe: x, ye: y, ze: z, v: [vx, vy, vz], vEnd: Math.hypot(vx, vy, vz), apex, apexT, apexY, curve: (x - g.bx) * hx + y * hy, clear, tWall, g, p: Object.assign({}, p), w: [wx, wy, wz], h: [hx, hy], o, save, target: tg };
  }
  const TGT = [[-(HG - K.TIN), K.GH - K.TIN], [HG - K.TIN, K.GH - K.TIN], [-(HG - K.TIN), K.TIN], [HG - K.TIN, K.TIN]], TGN = ['左上', '右上', '左下', '右下'];
  function targetAt(x, z) { for (let i = 0; i < 4; i++) if (Math.hypot(x - TGT[i][0], z - TGT[i][1]) <= K.TR) return i; return -1; }
  function posAt(S, t) {
    const a = S.pts; if (t <= 0) return a[0]; if (t >= S.T) return a[a.length - 1];
    let lo = 0, hi = a.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (a[m][0] <= t) lo = m; else hi = m; }
    const f = (t - a[lo][0]) / ((a[hi][0] - a[lo][0]) || 1); return [t, lerp(a[lo][1], a[hi][1], f), lerp(a[lo][2], a[hi][2], f), lerp(a[lo][3], a[hi][3], f)];
  }
  const RES = { goal: 'ゴール！', save: 'キーパーが止めた', wall: 'かべに当たった', post: 'ポスト直撃', bar: 'バー直撃', over: 'ゴールの上に外れた', wide: 'ゴールの横に外れた', short: 'とどかなかった' };

  // ---------- 状態 ----------
  const P = { dist: 22, pos: 0, speed: 26, elev: 16.5, dir: -2, spin: 8, topspin: 0 };
  const LIM = { dist: [16.5, 35, .5], pos: [-10, 10, .5], speed: [15, 32, .5], elev: [4, 32, .5], dir: [-20, 20, .2], spin: [-12, 12, .5], topspin: [-8, 8, .5] };
  const SL = { dist: 'fDist', pos: 'fPos', speed: 'fSpeed', elev: 'fElev', dir: 'fDir', spin: 'fSpin', topspin: 'fTop' };
  const st = { mode: 'aim', g: geom(P.dist, P.pos), sim: null, ns: null, vac: null, t: 0, ts: 1, replay: false, follow: 0, wall: true, keeper: true, level: 1, slow: false, guide: false, showVac: false,
    ab: null, at: 0, wait: 0, banner: null, cheer: 0, shake: 0, net: null, ch: null, streak: 0, kicks: 0, goals: 0, best: { score: 0, streak: 0 }, drag: null, kickT: -9, lastPts: null, lastCh: null, pre: null, flash: 0 };
  let TT = 0;
  const LSK = 'shimulabo_soccer_free_kick_v1';
  try { const b = JSON.parse(localStorage.getItem(LSK) || 'null'); if (b && typeof b === 'object') { st.best.score = +b.score || 0; st.best.streak = +b.streak || 0; } } catch (_) {}
  const saveBest = () => { try { localStorage.setItem(LSK, JSON.stringify(st.best)); } catch (_) {} };
  const simOpt = () => ({ wall: st.wall, keeper: st.keeper, level: st.level });
  let Rm = [1, 0, 0, 0, 1, 0, 0, 0, 1], Ri = [1, 0, 0, 0, 1, 0, 0, 0, 1];
  function rotM(M, ax, ay, az, th) {
    const l = Math.hypot(ax, ay, az); if (l < 1e-9 || !th) return M; ax /= l; ay /= l; az /= l;
    const c = Math.cos(th), s = Math.sin(th), q = 1 - c;
    const R = [c + ax * ax * q, ax * ay * q - az * s, ax * az * q + ay * s, ay * ax * q + az * s, c + ay * ay * q, ay * az * q - ax * s, az * ax * q - ay * s, az * ay * q + ax * s, c + az * az * q], o = new Array(9);
    for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) o[i * 3 + j] = R[i * 3] * M[j] + R[i * 3 + 1] * M[3 + j] + R[i * 3 + 2] * M[6 + j];
    return o;
  }
  const spinVec = p => { const d = geom(p.dist, p.pos).base + rad(p.dir), wT = -2 * Math.PI * p.topspin; return [wT * Math.cos(d), -wT * Math.sin(d), -2 * Math.PI * p.spin]; };

  // ---------- キャンバスの道具 ----------
  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1);
    const pw = Math.round(w * d), ph = Math.round(h * d);
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    const x = c.getContext('2d'); x.setTransform(d, 0, 0, d, 0, 0); return [w, h, x];
  }
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  function rr(c, x, y, w, h, r) { c.beginPath(); if (c.roundRect) c.roundRect(x, y, w, h, r); else c.rect(x, y, w, h); }
  function pill(c, W, Hh, text, x, y, align, col, size, bg) {
    size = size || 12; c.font = `700 ${size}px ${FONT}`; c.textBaseline = 'middle';
    const tw = c.measureText(text).width, w = tw + 14, hh = size + 10;
    const x0 = clamp(align === 'c' ? x - w / 2 : align === 'r' ? x - w : x, 3, Math.max(3, W - w - 3)), y0 = clamp(y - hh / 2, 3, Hh - hh - 3);
    c.fillStyle = bg || 'rgba(15,23,42,.72)'; rr(c, x0, y0, w, hh, hh / 2); c.fill();
    c.fillStyle = col || '#f8fafc'; c.textAlign = 'left'; c.fillText(text, x0 + 7, y0 + hh / 2 + .5);
  }

  // ---------- カメラ（キッカーの後ろ） ----------
  const cam = { x: 0, y: 0, z: 2, f: [0, 1, 0], r: [1, 0, 0], u: [0, 0, 1], F: 500, cx: 0, cy: 0 }, NEAR = 0.35;
  function setCam(W, H) {
    const g = st.g, D = g.D, bl = Math.hypot(g.bx, D), fx = -g.bx / bl, fy = D / bl, back = 0.32 * D - st.follow;
    const sh = st.shake > 0 ? st.shake * .12 : 0;
    cam.x = g.bx - fx * back + Math.sin(TT * 71) * sh; cam.y = -fy * back; cam.z = 0.085 * D + 0.6 + st.follow * 0.1 + Math.cos(TT * 63) * sh;
    let tx = -cam.x, ty = D - cam.y, tz = 1.1 - cam.z; const tl = Math.hypot(tx, ty, tz); tx /= tl; ty /= tl; tz /= tl;
    cam.f = [tx, ty, tz]; const rl = Math.hypot(tx, ty); cam.r = [ty / rl, -tx / rl, 0];
    cam.u = [cam.r[1] * tz, -cam.r[0] * tz, cam.r[0] * ty - cam.r[1] * tx];
    cam.F = Math.min(W / 0.72, H * 1.5); cam.cx = W / 2; cam.cy = H * 0.34;
  }
  const toCam = (x, y, z) => { const a = x - cam.x, b = y - cam.y, c = z - cam.z; return [a * cam.r[0] + b * cam.r[1], a * cam.u[0] + b * cam.u[1] + c * cam.u[2], a * cam.f[0] + b * cam.f[1] + c * cam.f[2]]; };
  function proj(x, y, z) { const p = toCam(x, y, z); if (p[2] < NEAR) return null; const s = cam.F / p[2]; return { x: cam.cx + p[0] * s, y: cam.cy - p[1] * s, d: p[2], s }; }
  function poly3(c, pts) {     // 手前でクリップして多角形のパスを作る
    let a = pts.map(p => toCam(p[0], p[1], p[2])), o = [];
    for (let i = 0; i < a.length; i++) {
      const p = a[i], q = a[(i + 1) % a.length], pin = p[2] >= NEAR, qin = q[2] >= NEAR;
      if (pin) o.push(p);
      if (pin !== qin) { const f = (NEAR - p[2]) / (q[2] - p[2]); o.push([p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f, NEAR]); }
    }
    if (o.length < 3) return false;
    c.beginPath(); o.forEach((p, i) => { const s = cam.F / p[2], X = cam.cx + p[0] * s, Y = cam.cy - p[1] * s; i ? c.lineTo(X, Y) : c.moveTo(X, Y); }); c.closePath(); return true;
  }
  function line3(c, a, b, wM) {
    let p = toCam(a[0], a[1], a[2]), q = toCam(b[0], b[1], b[2]); if (p[2] < NEAR && q[2] < NEAR) return;
    if (p[2] < NEAR) { const f = (NEAR - p[2]) / (q[2] - p[2]); p = [p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f, NEAR]; }
    if (q[2] < NEAR) { const f = (NEAR - q[2]) / (p[2] - q[2]); q = [q[0] + (p[0] - q[0]) * f, q[1] + (p[1] - q[1]) * f, NEAR]; }
    const s1 = cam.F / p[2], s2 = cam.F / q[2];
    if (wM) c.lineWidth = clamp(wM * (s1 + s2) / 2, 1, 7);
    c.beginPath(); c.moveTo(cam.cx + p[0] * s1, cam.cy - p[1] * s1); c.lineTo(cam.cx + q[0] * s2, cam.cy - q[1] * s2); c.stroke();
  }

  // ---------- 絵の部品 ----------
  const R0 = rng(20261209);
  const CROWD = Array.from({ length: 1100 }, () => ({ u: R0(), v: R0(), c: ['#f87171', '#60a5fa', '#fbbf24', '#e2e8f0', '#34d399', '#f472b6', '#cbd5e1', '#a78bfa'][Math.floor(R0() * 8)], ph: R0() * 6.3 }));
  const ICO = (() => { const t = (1 + Math.sqrt(5)) / 2, v = []; [[0, 1, t], [0, -1, t], [0, 1, -t], [0, -1, -t]].forEach(a => { v.push(a, [a[1], a[2], a[0]], [a[2], a[0], a[1]]); }); return v.map(a => { const l = Math.hypot(a[0], a[1], a[2]); return [a[0] / l, a[1] / l, a[2] / l]; }); })();
  function drawBall(c, sx, sy, r, M, basis) {
    if (r < 2.6) { c.fillStyle = '#fff'; c.beginPath(); c.arc(sx, sy, Math.max(1.6, r), 0, 6.3); c.fill(); return; }
    const g = c.createRadialGradient(sx - r * .35, sy - r * .4, r * .1, sx, sy, r); g.addColorStop(0, '#ffffff'); g.addColorStop(.7, '#e5e7eb'); g.addColorStop(1, '#9ca3af');
    c.fillStyle = g; c.beginPath(); c.arc(sx, sy, r, 0, 6.3); c.fill();
    c.save(); c.beginPath(); c.arc(sx, sy, r, 0, 6.3); c.clip();
    const B = basis || cam;
    for (let i = 0; i < ICO.length; i++) {
      const v = ICO[i], wx = M[0] * v[0] + M[1] * v[1] + M[2] * v[2], wy = M[3] * v[0] + M[4] * v[1] + M[5] * v[2], wz = M[6] * v[0] + M[7] * v[1] + M[8] * v[2];
      const px = wx * B.r[0] + wy * B.r[1] + wz * B.r[2], py = wx * B.u[0] + wy * B.u[1] + wz * B.u[2], pz = -(wx * B.f[0] + wy * B.f[1] + wz * B.f[2]);
      if (pz < -0.25) continue;
      c.fillStyle = i === 0 ? '#f97316' : i === 5 ? '#2563eb' : '#111827';
      c.beginPath(); c.ellipse(sx + px * r, sy - py * r, Math.max(.4, r * .3 * Math.max(.12, pz + .25)), r * .3, Math.atan2(-py, px), 0, 6.3); c.fill();
    }
    c.restore();
    c.strokeStyle = 'rgba(15,23,42,.55)'; c.lineWidth = Math.max(.8, r * .06); c.beginPath(); c.arc(sx, sy, r, 0, 6.3); c.stroke();
  }
  // 人（メートル単位でかく。o: shirt, shorts, socks, back, arms(0=下,1=横,2=上), rot, kick）
  function person(c, sx, sy, s, o) {
    if (s < 3) { c.fillStyle = o.shirt; c.fillRect(sx - 1.5, sy - s * 1.8, 3, s * 1.8); return; }
    c.save(); c.translate(sx, sy - (o.lift || 0) * s);
    if (o.rot) { c.translate(0, -0.9 * s); c.rotate(o.rot); c.translate(0, 0.9 * s); }
    c.scale(s, -s); c.lineCap = 'round'; c.lineJoin = 'round';
    const skin = o.skin || '#f1c9a5', k = o.kick || 0;
    c.fillStyle = 'rgba(0,0,0,.28)'; c.beginPath(); c.ellipse(0, 0, .34, .07, 0, 0, 6.3); c.fill();
    const leg = (x, lift, sw) => {
      c.strokeStyle = skin; c.lineWidth = .15; c.beginPath(); c.moveTo(x, .86); c.lineTo(x + sw * .5, .45 + lift); c.stroke();
      c.strokeStyle = o.socks || '#f8fafc'; c.beginPath(); c.moveTo(x + sw * .5, .45 + lift); c.lineTo(x + sw, .1 + lift * 1.6); c.stroke();
      c.fillStyle = '#111827'; c.beginPath(); c.ellipse(x + sw, .05 + lift * 1.6, .11, .07, 0, 0, 6.3); c.fill();
    };
    leg(-.11, 0, 0); leg(.11, k * .22, k * .16);
    c.fillStyle = o.shorts || '#f8fafc'; rr(c, -.22, .72, .44, .26, .05); c.fill();
    c.fillStyle = o.shirt; rr(c, -.24, .92, .48, .58, .09); c.fill();
    if (o.stripe) { c.fillStyle = o.stripe; c.fillRect(-.05, .94, .1, .54); }
    const am = o.arms || 0, A = (sg) => {
      const hx2 = am <= 1 ? lerp(sg * .1, sg * .62, am) : lerp(sg * .62, sg * .2, am - 1), hy2 = am <= 1 ? lerp(.86, 1.42, am) : lerp(1.42, 2.22, am - 1);
      c.strokeStyle = o.shirt; c.lineWidth = .12; c.beginPath(); c.moveTo(sg * .25, 1.42); c.lineTo(lerp(sg * .25, hx2, .55), lerp(1.42, hy2, .55)); c.stroke();
      c.strokeStyle = skin; c.lineWidth = .1; c.beginPath(); c.moveTo(lerp(sg * .25, hx2, .55), lerp(1.42, hy2, .55)); c.lineTo(hx2, hy2); c.stroke();
      c.fillStyle = o.glove || skin; c.beginPath(); c.arc(hx2, hy2, o.glove ? .1 : .06, 0, 6.3); c.fill();
    };
    A(-1); A(1);
    c.fillStyle = skin; c.fillRect(-.06, 1.46, .12, .1);
    c.beginPath(); c.arc(0, 1.66, .13, 0, 6.3); c.fill();
    c.fillStyle = o.hair || '#1f2937'; c.beginPath(); if (o.back) c.arc(0, 1.67, .135, 0, 6.3); else c.arc(0, 1.68, .135, 0, Math.PI); c.fill();
    c.restore();
  }
  const CONF = [];
  function confetti(W, H, gx, gy) {
    const cols = ['#f87171', '#fbbf24', '#34d399', '#60a5fa', '#f472b6', '#ffffff', '#a78bfa'];
    for (let i = 0; i < 150; i++) { const top = i < 90; CONF.push({ x: top ? Math.random() * W : gx + (Math.random() - .5) * 40, y: top ? -10 - Math.random() * H * .4 : gy, vx: (Math.random() - .5) * (top ? 60 : 420), vy: top ? 40 + Math.random() * 90 : -120 - Math.random() * 320, r: Math.random() * 6.3, vr: (Math.random() - .5) * 12, w: 5 + Math.random() * 5, c: cols[i % cols.length], life: 2.6 + Math.random() * 1.4 }); }
  }

  // ---------- メインの絵 ----------
  const cv = $('fkMain'), mc = $('fkMap'), pc = $('fkPad');
  let W1 = 600, H1 = 375;
  const netDepth = z => 2.0 - clamp(z / K.GH, 0, 1) * 1.2;
  function netY(x, z) {
    let d = netDepth(z);
    if (st.net) { const tau = TT - st.net.t; if (tau < 4) d += st.net.a * .6 * Math.exp(-((x - st.net.x) ** 2 + (z - st.net.z) ** 2) / 1.8) * Math.exp(-1.6 * tau) * Math.cos(9 * tau); }
    return st.g.D + d;
  }
  function keeperState() {
    const S = st.sim, g = st.g; let x = g.kx0, lift = 0, lean = 0, arms = 1, sway = Math.sin(TT * 2.2) * .12;
    if (S && st.mode !== 'aim' && S.o.keeper && S.ye >= g.D - 1e-6) {
      const t = st.mode === 'fly' ? st.t : S.T + Math.min(.25, st.at), tx = clamp(S.xe, -HG - .6, HG + .6), tz = clamp(S.ze, .2, 2.7);
      const dx = tx - g.kx0, dz = Math.max(0, tz - K.KCHEST), dist = Math.hypot(dx, dz), go = Math.min(dist, Math.max(0, t - K.KREACT[S.o.level]) * K.KSPD[S.o.level]), k = dist > 1e-6 ? go / dist : 0;
      x = g.kx0 + dx * k; lift = dz * k; lean = clamp(dx * k / 1.5, -1, 1) * 1.25; arms = 1 + sm(go / .7); sway = 0;
    }
    return { x: x + sway, lift, lean, arms };
  }
  function drawMain() {
    const [W, H, c] = fit(cv); W1 = W; H1 = H; setCam(W, H);
    const g = st.g, D = g.D, S = st.sim;
    // 空
    const hp = toCam(cam.x + cam.f[0] * 3000, cam.y + cam.f[1] * 3000, 0), hy = cam.cy - hp[1] * cam.F / hp[2];
    let gr = c.createLinearGradient(0, 0, 0, Math.max(10, hy)); gr.addColorStop(0, '#0b1b3a'); gr.addColorStop(.6, '#1e3a6e'); gr.addColorStop(1, '#5b7fb5');
    c.fillStyle = gr; c.fillRect(0, 0, W, H);
    c.fillStyle = '#14532d'; c.fillRect(0, hy, W, H - hy);
    // スタンドと観客
    c.fillStyle = '#1e293b'; if (poly3(c, [[-60, D + 9, 1], [60, D + 9, 1], [60, D + 23, 9], [-60, D + 23, 9]])) c.fill();
    c.fillStyle = '#0f172a'; if (poly3(c, [[-60, D + 23, 9], [60, D + 23, 9], [60, D + 23, 10.6], [-60, D + 23, 10.6]])) c.fill();
    for (let i = 0; i < CROWD.length; i++) {
      const q = CROWD[i], p = proj(-58 + 116 * q.u, D + 9.4 + 13.2 * q.v, 1.45 + 7.5 * q.v + (st.cheer > 0 ? st.cheer * .35 * Math.abs(Math.sin(TT * 9 + q.ph)) : 0)); if (!p) continue;
      const s = clamp(p.s * .3, 1.3, 4); c.fillStyle = q.c; c.fillRect(p.x - s / 2, p.y - s, s, s * 1.25);
    }
    // 照明
    [-30, 30].forEach(x => { const p = proj(x, D + 24, 15); if (!p) return; const r = clamp(p.s * 5, 14, 70), gl = c.createRadialGradient(p.x, p.y, 0, p.x, p.y, r); gl.addColorStop(0, 'rgba(255,255,235,.95)'); gl.addColorStop(.25, 'rgba(255,255,220,.35)'); gl.addColorStop(1, 'rgba(255,255,220,0)'); c.fillStyle = gl; c.fillRect(p.x - r, p.y - r, r * 2, r * 2); });
    // しばふ（しま模様）
    for (let k = -3; k < 14; k++) {
      const yb = D + 7 - (k + 1) * 5.5, yt = D + 7 - k * 5.5; if (yt < cam.y - 2) break;
      c.fillStyle = k % 2 ? '#1f9d4d' : '#22b357'; if (poly3(c, [[-60, yb, 0], [60, yb, 0], [60, yt, 0], [-60, yt, 0]])) c.fill();
    }
    // 広告の板（もようだけ）
    for (let i = -7; i < 7; i++) { c.fillStyle = ['#1d4ed8', '#f8fafc', '#b91c1c', '#f59e0b'][(i + 8) % 4]; if (poly3(c, [[i * 8, D + 7, 0], [i * 8 + 8, D + 7, 0], [i * 8 + 8, D + 7, 1], [i * 8, D + 7, 1]])) c.fill(); }
    // ライン
    c.strokeStyle = 'rgba(255,255,255,.85)';
    const L = (a, b) => line3(c, [a[0], a[1], 0.01], [b[0], b[1], 0.01], .12);
    L([-34, D], [34, D]);
    const px = HG + K.PA, gx = HG + K.GA;
    L([-px, D], [-px, D - K.PA]); L([px, D], [px, D - K.PA]); L([-px, D - K.PA], [px, D - K.PA]);
    L([-gx, D], [-gx, D - K.GA]); L([gx, D], [gx, D - K.GA]); L([-gx, D - K.GA], [gx, D - K.GA]);
    { const a0 = Math.acos((K.PA - K.PM) / K.WALLD); let pv = null; for (let i = 0; i <= 16; i++) { const a = -a0 + 2 * a0 * i / 16, q = [Math.sin(a) * K.WALLD, D - K.PM - Math.cos(a) * K.WALLD]; if (pv) L(pv, q); pv = q; } }
    { const p = proj(0, D - K.PM, 0.01); if (p) { c.fillStyle = 'rgba(255,255,255,.9)'; c.beginPath(); c.ellipse(p.x, p.y, Math.max(1.2, p.s * .12), Math.max(.6, p.s * .05), 0, 0, 6.3); c.fill(); } }
    // 9.15m のめやす
    if (st.wall && st.mode === 'aim') {
      c.strokeStyle = 'rgba(255,255,255,.4)'; c.setLineDash([5, 5]); const a0 = Math.atan2(g.ux, g.uy); let pv = null;
      for (let i = 0; i <= 14; i++) { const a = a0 - .6 + 1.2 * i / 14, q = [g.bx + Math.sin(a) * K.WALLD, Math.cos(a) * K.WALLD]; if (pv) line3(c, [pv[0], pv[1], .01], [q[0], q[1], .01], 0); pv = q; c.lineWidth = 1.2; }
      c.setLineDash([]);
      const p = proj(g.bx + Math.sin(a0 + .66) * K.WALLD, Math.cos(a0 + .66) * K.WALLD, 0); if (p) pill(c, W, H, '9.15m', p.x, p.y, 'c', '#e2e8f0', 10.5, 'rgba(15,23,42,.55)');
    }
    // ネットにボールがある時は先にかく
    const bp = ballPos(), ballS = (bp[0] - g.bx) * g.ux + bp[1] * g.uy, inNet = bp[1] > D + .02;
    if (inNet) drawBallAt(c, bp, W, H, false);
    // ゴール（ネット→わく）
    c.strokeStyle = 'rgba(255,255,255,.5)'; c.lineWidth = 1;
    const NXn = 14, NZn = 5;
    for (let i = 0; i <= NXn; i++) { const x = -HG + K.GW * i / NXn; c.beginPath(); let ok = true; for (let j = 0; j <= NZn; j++) { const z = K.GH * j / NZn, p = proj(x, netY(x, z), z); if (!p) { ok = false; break; } j ? c.lineTo(p.x, p.y) : c.moveTo(p.x, p.y); } if (ok) { const p = proj(x, D, K.GH); if (p) c.lineTo(p.x, p.y); c.stroke(); } }
    for (let j = 0; j <= NZn; j++) { const z = K.GH * j / NZn; c.beginPath(); let ok = true; const p0 = proj(-HG, D, z); if (p0) c.moveTo(p0.x, p0.y); for (let i = 0; i <= NXn; i++) { const x = -HG + K.GW * i / NXn, p = proj(x, netY(x, z), z); if (!p) { ok = false; break; } c.lineTo(p.x, p.y); } const p1 = proj(HG, D, z); if (ok && p1) { c.lineTo(p1.x, p1.y); c.stroke(); } }
    c.strokeStyle = '#f8fafc'; c.lineCap = 'round';
    const pw = K.POST;
    line3(c, [-HG - pw / 2, D, 0], [-HG - pw / 2, D, K.GH + pw / 2], pw); line3(c, [HG + pw / 2, D, 0], [HG + pw / 2, D, K.GH + pw / 2], pw); line3(c, [-HG - pw / 2, D, K.GH + pw / 2], [HG + pw / 2, D, K.GH + pw / 2], pw);
    c.lineCap = 'butt';
    // 的
    for (let i = 0; i < 4; i++) {
      const p = proj(TGT[i][0], D, TGT[i][1]); if (!p) continue; const r = p.s * K.TR, on = st.ch ? st.ch.list[st.ch.i].t === i : false, hit = st.hit && st.hit.i === i ? clamp(1 - (TT - st.hit.t) / 1.2, 0, 1) : 0;
      if (st.ch && !on) continue;
      const pu = on ? .5 + .5 * Math.sin(TT * 6) : 0;
      c.lineWidth = Math.max(1.5, r * .16); c.strokeStyle = on ? `rgba(250,204,21,${.75 + .25 * pu})` : 'rgba(255,255,255,.35)'; c.beginPath(); c.arc(p.x, p.y, r * (1 + hit * .8), 0, 6.3); c.stroke();
      if (on) { c.fillStyle = `rgba(250,204,21,${.18 + .14 * pu})`; c.fill(); c.strokeStyle = 'rgba(239,68,68,.9)'; c.beginPath(); c.arc(p.x, p.y, r * .45, 0, 6.3); c.stroke(); }
    }
    // キーパー
    if (st.keeper) { const ks = keeperState(), p = proj(ks.x, D - .3, 0); if (p) person(c, p.x, p.y, p.s, { shirt: '#facc15', shorts: '#111827', socks: '#facc15', glove: '#f97316', arms: ks.arms, rot: ks.lean, lift: ks.lift }); }
    // ボール（かべより向こう）
    if (!inNet && ballS > K.WALLD) drawBallAt(c, bp, W, H, true);
    // かべ
    if (st.wall) for (let i = 0; i < g.wn; i++) { const o = (i - (g.wn - 1) / 2) * K.WALLW, p = proj(g.wcx + g.nx * o, g.wcy + g.ny * o, 0); if (p) person(c, p.x, p.y, p.s * K.WALLH / 1.8, { shirt: '#2563eb', stripe: '#1e3a8a', shorts: '#1e3a8a', socks: '#2563eb', arms: 0, hair: i % 2 ? '#3f2a1d' : '#111827' }); }
    if (inNet) drawTrail(c);
    if (!inNet && ballS <= K.WALLD) drawBallAt(c, bp, W, H, true);
    // 予想の線
    if (st.guide && !st.ch && st.mode === 'aim' && st.pre) { c.fillStyle = 'rgba(249,115,22,.9)'; for (let t = .04; t < st.pre.T; t += .04) { const q = posAt(st.pre, t), p = proj(q[1], q[2], q[3]); if (p) { c.beginPath(); c.arc(p.x, p.y, clamp(p.s * .05, 1.2, 3), 0, 6.3); c.fill(); } } }
    // キッカー
    { const bl = Math.hypot(g.bx, D), fx = -g.bx / bl, fy = D / bl, kt = clamp((TT - st.kickT) / .32, 0, 1), kk = st.mode === 'aim' ? 0 : Math.sin(kt * Math.PI);
      const p = proj(g.bx - fx * (.55 - kk * .25) - fy * .5, -fy * (.55 - kk * .25) + fx * .5, 0); if (p && p.d > 1.2) person(c, p.x, p.y, p.s, { shirt: '#dc2626', shorts: '#f8fafc', socks: '#dc2626', back: true, arms: .25 + kk * .5, kick: kk, rot: kk * .12 }); }
    // ける向きの矢印
    if (st.mode === 'aim') {
      const e = rad(P.elev), d = g.base + rad(P.dir), len = 2.2 + (P.speed - 15) / 17 * 2.3, a = [g.bx, 0, RB], b = [g.bx + Math.cos(e) * Math.sin(d) * len, Math.cos(e) * Math.cos(d) * len, RB + Math.sin(e) * len];
      c.strokeStyle = 'rgba(15,23,42,.35)'; c.lineWidth = 3; line3(c, [a[0], a[1], .02], [b[0], b[1], .02], 0);
      const pa = proj(a[0], a[1], a[2]), pb = proj(b[0], b[1], b[2]);
      if (pa && pb) {
        c.strokeStyle = '#fde047'; c.fillStyle = '#fde047'; c.lineWidth = 4; c.lineCap = 'round'; c.beginPath(); c.moveTo(pa.x, pa.y); c.lineTo(pb.x, pb.y); c.stroke(); c.lineCap = 'butt';
        const an = Math.atan2(pb.y - pa.y, pb.x - pa.x); c.beginPath(); c.moveTo(pb.x + Math.cos(an) * 9, pb.y + Math.sin(an) * 9); c.lineTo(pb.x + Math.cos(an + 2.4) * 8, pb.y + Math.sin(an + 2.4) * 8); c.lineTo(pb.x + Math.cos(an - 2.4) * 8, pb.y + Math.sin(an - 2.4) * 8); c.closePath(); c.fill();
      }
    }
    // 引っぱりゴム
    if (st.drag && st.drag.len > 6) {
      const p = proj(g.bx, 0, RB), dg = st.drag; if (p) {
        const ex = p.x + dg.px, ey = p.y + dg.py; c.strokeStyle = dg.ok ? 'rgba(253,224,71,.95)' : 'rgba(226,232,240,.7)'; c.lineWidth = 3;
        c.beginPath(); c.moveTo(p.x - 9, p.y); c.lineTo(ex, ey); c.lineTo(p.x + 9, p.y); c.stroke();
        c.fillStyle = 'rgba(255,255,255,.5)'; c.beginPath(); c.arc(ex, ey, 9, 0, 6.3); c.fill();
        pill(c, W, H, dg.ok ? `時速${Math.round(P.speed * 3.6)}km ・ ${dirTxt(P.dir)}` : 'もっと下に引く', ex, ey + 24, 'c', '#fde047', 12);
      }
    }
    // 紙ふぶき
    for (let i = 0; i < CONF.length; i++) { const q = CONF[i]; c.save(); c.translate(q.x, q.y); c.rotate(q.r); c.globalAlpha = clamp(q.life, 0, 1); c.fillStyle = q.c; c.fillRect(-q.w / 2, -q.w * .3 * Math.cos(q.r * 2), q.w, q.w * .6 * Math.cos(q.r * 2) + 1); c.restore(); }
    if (st.flash > 0) { c.fillStyle = `rgba(255,255,255,${st.flash * .35})`; c.fillRect(0, 0, W, H); }
    // 文字
    const fs = W < 420 ? 11 : 12.5;
    pill(c, W, H, `ゴールまで ${P.dist.toFixed(1)}m`, 8, 18, 'l', '#f8fafc', fs);
    if (st.ch) pill(c, W, H, `🎯 ${st.ch.i + 1}/5本目 ・ ${st.ch.score}点`, 8, 18 + fs + 14, 'l', '#fde047', fs);
    else if (st.streak > 1) pill(c, W, H, `🔥 ${st.streak}本つづけてゴール`, 8, 18 + fs + 14, 'l', '#fde047', fs);
    if (st.mode === 'fly' && st.ts < 1) pill(c, W, H, st.replay ? '🎬 スロー再生' : '🐢 スロー', W / 2, 18, 'c', '#bae6fd', fs);
    // 回転の見えるボール（右下）
    { const r = W < 420 ? 22 : 28, x = W - r - 10, y = H - r - 26; c.fillStyle = 'rgba(15,23,42,.55)'; c.beginPath(); c.arc(x, y, r + 6, 0, 6.3); c.fill(); drawBall(c, x, y, r, Ri, { r: [1, 0, 0], u: [0, 0, 1], f: [0, 1, 0] });
      const rps = Math.hypot(P.spin, P.topspin); pill(c, W, H, rps > 0 ? `回転 ${rps.toFixed(1)}回/秒（ゆっくり表示）` : '回転なし', W - 6, H - 12, 'r', '#e2e8f0', 10.5); }
    if (st.mode === 'aim' && !st.drag) pill(c, W, H, '⬇ 下に引っぱって、はなすとキック', W / 2, H - (W < 420 ? 58 : 46), 'c', '#fde047', fs + .5, 'rgba(15,23,42,.6)');
    // 結果の文字
    if (st.banner) {
      const a = TT - st.banner.t; if (a < 2.4) {
        const k = a < .25 ? 1 + (1 - a / .25) * .9 : 1, al = a > 1.9 ? 1 - (a - 1.9) / .5 : 1, big = Math.min(W * .1, 46);
        c.save(); c.globalAlpha = clamp(al, 0, 1); c.translate(W / 2, H * .15); c.scale(k, k); c.textAlign = 'center'; c.textBaseline = 'middle';
        c.font = `900 ${big}px ${FONT}`; c.lineWidth = big * .16; c.strokeStyle = 'rgba(15,23,42,.85)'; c.strokeText(st.banner.text, 0, 0); c.fillStyle = st.banner.col; c.fillText(st.banner.text, 0, 0);
        if (st.banner.sub) { c.font = `800 ${Math.max(12, big * .36)}px ${FONT}`; c.lineWidth = 4; c.strokeText(st.banner.sub, 0, big * .85); c.fillStyle = '#fff'; c.fillText(st.banner.sub, 0, big * .85); }
        c.restore();
      }
    }
  }
  const TRAIL = [];
  function ballPos() {
    if (st.mode === 'fly' && st.sim) { const q = posAt(st.sim, st.t); return [q[1], q[2], q[3]]; }
    if ((st.mode === 'after' || st.mode === 'done') && st.ab) return [st.ab.x, st.ab.y, st.ab.z];
    return [st.g.bx, 0, RB];
  }
  function drawTrail(c) {
    if (TRAIL.length < 2) return;
    c.lineCap = 'round';
    for (let i = 1; i < TRAIL.length; i++) {
      const a = proj(TRAIL[i - 1][0], TRAIL[i - 1][1], TRAIL[i - 1][2]), b = proj(TRAIL[i][0], TRAIL[i][1], TRAIL[i][2]); if (!a || !b) continue;
      const k = i / TRAIL.length, w = clamp(b.s * RB * 1.7 * k, 1, 14);
      c.strokeStyle = `rgba(255,255,255,${.1 + .22 * k})`; c.lineWidth = w; c.beginPath(); c.moveTo(a.x, a.y); c.lineTo(b.x, b.y); c.stroke();
      c.strokeStyle = `rgba(250,204,21,${.25 + .7 * k})`; c.lineWidth = Math.max(1, w * .4); c.beginPath(); c.moveTo(a.x, a.y); c.lineTo(b.x, b.y); c.stroke();
    }
    c.lineCap = 'butt';
  }
  function drawBallAt(c, bp, W, H, trail) {
    const sh = proj(bp[0], bp[1], 0.01);
    if (sh && bp[1] <= st.g.D + .02) { const r = sh.s * RB * 1.15, al = clamp(.42 - (bp[2] - RB) * .07, .1, .42); c.fillStyle = `rgba(0,0,0,${al})`; c.beginPath(); c.ellipse(sh.x, sh.y, Math.max(1.5, r), Math.max(.8, r * .36), 0, 0, 6.3); c.fill(); }
    if (trail) drawTrail(c);
    const p = proj(bp[0], bp[1], bp[2]); if (p) drawBall(c, p.x, p.y, p.s * RB, Rm);
  }

  // ---------- 上から見た図・横から見た図 ----------
  function drawMap() {
    const [W, H, c] = fit(mc), g = st.g, D = g.D, S = st.sim && st.sim.g.D === D && st.sim.g.bx === g.bx ? st.sim : null;
    c.fillStyle = '#0f3d24'; c.fillRect(0, 0, W, H);
    const fs = W < 420 ? 10.5 : 12, topY = 24, topH = H * .6 - topY, sideY = H * .6 + 30, sideH = H - sideY - 22;
    const y0 = -2.5, y1 = D + 3.2, lat = Math.max(7.6, Math.abs(g.bx) + 4.6), s = Math.min((W - 24) / (y1 - y0), topH / (2 * lat)), ox = (W - (y1 - y0) * s) / 2;
    const X = y => ox + (y - y0) * s, Y = x => topY + topH / 2 + x * s;
    // 上から見た図
    c.save(); c.beginPath(); c.rect(X(y0), topY, (y1 - y0) * s, topH); c.clip();
    c.fillStyle = '#1a8a45'; c.fillRect(X(y0), topY, (y1 - y0) * s, topH);
    for (let k = 0; k < 9; k++) { const yt = D - k * 5.5; if (k % 2) { c.fillStyle = 'rgba(255,255,255,.05)'; c.fillRect(X(yt - 5.5), topY, 5.5 * s, topH); } }
    c.strokeStyle = 'rgba(255,255,255,.8)'; c.lineWidth = 1.2;
    const seg = (a, b) => { c.beginPath(); c.moveTo(X(a[1]), Y(a[0])); c.lineTo(X(b[1]), Y(b[0])); c.stroke(); };
    seg([-40, D], [40, D]); const px = HG + K.PA, gx = HG + K.GA;
    seg([-px, D], [-px, D - K.PA]); seg([px, D], [px, D - K.PA]); seg([-px, D - K.PA], [px, D - K.PA]); seg([-gx, D], [-gx, D - K.GA]); seg([gx, D], [gx, D - K.GA]); seg([-gx, D - K.GA], [gx, D - K.GA]);
    c.strokeStyle = 'rgba(255,255,255,.55)'; c.strokeRect(X(D), Y(-HG), 1.6 * s, K.GW * s);
    c.fillStyle = '#f8fafc'; [-HG, HG].forEach(x => { c.beginPath(); c.arc(X(D), Y(x), 3, 0, 6.3); c.fill(); });
    // ける向きのまっすぐな線（回転なしの線）
    const dH = g.base + rad(S ? S.p.dir : P.dir), ns = S ? st.ns : null;
    if (st.showVac && S && st.vac) { c.setLineDash([3, 4]); c.lineWidth = 4; c.strokeStyle = '#38bdf8'; c.beginPath(); st.vac.pts.forEach((q, i) => i ? c.lineTo(X(q[2]), Y(q[1])) : c.moveTo(X(q[2]), Y(q[1]))); c.stroke(); c.setLineDash([]); }
    c.setLineDash([3, 4]); c.strokeStyle = '#e2e8f0'; c.lineWidth = 2; c.beginPath(); c.moveTo(X(0), Y(g.bx));
    if (ns) ns.pts.forEach(q => c.lineTo(X(q[2]), Y(q[1]))); else c.lineTo(X(Math.cos(dH) * (D + 3)), Y(g.bx + Math.sin(dH) * (D + 3)));
    c.stroke(); c.setLineDash([]);
    if (st.guide && !st.ch && st.mode === 'aim' && st.pre) { c.setLineDash([6, 4]); c.strokeStyle = '#f97316'; c.lineWidth = 1.6; c.beginPath(); st.pre.pts.forEach((q, i) => i ? c.lineTo(X(q[2]), Y(q[1])) : c.moveTo(X(q[2]), Y(q[1]))); c.stroke(); c.setLineDash([]); }
    // かべ・キーパー
    if (st.wall) { c.fillStyle = '#60a5fa'; for (let i = 0; i < g.wn; i++) { const o = (i - (g.wn - 1) / 2) * K.WALLW; c.beginPath(); c.arc(X(g.wcy + g.ny * o), Y(g.wcx + g.nx * o), Math.max(2.5, K.WALLW * s * .5), 0, 6.3); c.fill(); } }
    if (st.keeper) { const ks = keeperState(); c.fillStyle = '#facc15'; c.beginPath(); c.arc(X(D - .3), Y(ks.x), Math.max(3, .3 * s), 0, 6.3); c.fill(); }
    // 軌道
    const tNow = st.mode === 'fly' ? st.t : S ? S.T : 0;
    if (S) {
      c.strokeStyle = '#facc15'; c.lineWidth = 3; c.lineJoin = 'round'; c.beginPath(); let last = S.pts[0];
      for (let i = 0; i < S.pts.length; i++) { const q = S.pts[i]; if (q[0] > tNow) break; i ? c.lineTo(X(q[2]), Y(q[1])) : c.moveTo(X(q[2]), Y(q[1])); last = q; }
      const q = posAt(S, tNow); c.lineTo(X(q[2]), Y(q[1])); c.stroke();
      if (st.mode !== 'fly') {   // 曲がった幅
        const fx2 = S.xe - S.h[0] * S.curve, fy2 = S.ye - S.h[1] * S.curve;
        c.strokeStyle = '#fb7185'; c.lineWidth = 2; c.beginPath(); c.moveTo(X(fy2), Y(fx2)); c.lineTo(X(S.ye), Y(S.xe)); c.stroke();
        c.restore(); pill(c, W, H, `曲がった幅 ${Math.abs(S.curve).toFixed(2)}m`, X(S.ye) - 6, Y((S.xe + fx2) / 2) + (S.curve >= 0 ? 16 : -16), 'r', '#fecdd3', fs); c.save();
      }
      c.fillStyle = '#fff'; c.strokeStyle = '#0f172a'; c.lineWidth = 1.2; c.beginPath(); c.arc(X(q[2]), Y(q[1]), 4.5, 0, 6.3); c.fill(); c.stroke();
    } else { c.fillStyle = '#fff'; c.strokeStyle = '#0f172a'; c.lineWidth = 1.2; c.beginPath(); c.arc(X(0), Y(g.bx), 4.5, 0, 6.3); c.fill(); c.stroke(); }
    c.restore();
    pill(c, W, H, '上から見た図（右がゴール）', 6, 12, 'l', '#e2e8f0', fs, 'rgba(15,23,42,.5)');
    c.fillStyle = 'rgba(226,232,240,.85)'; c.font = `700 ${fs - 1}px ${FONT}`; c.textAlign = 'left'; c.textBaseline = 'middle';
    c.fillText('↑ キッカーから見て左', X(y0) + 4, topY + 9); c.fillText('↓ キッカーから見て右', X(y0) + 4, topY + topH - 9);
    // 横から見た図
    const zmax = Math.max(4.2, (S ? Math.max(S.apex, st.showVac && st.vac ? st.vac.apex : 0, st.ns ? st.ns.apex : 0) : 0) + .8), sz = sideH / zmax, Z = z => sideY + sideH - z * sz;
    c.fillStyle = '#0b2a19'; c.fillRect(X(y0), sideY - 4, (y1 - y0) * s, sideH + 4);
    c.strokeStyle = 'rgba(255,255,255,.12)'; c.lineWidth = 1; c.fillStyle = 'rgba(226,232,240,.7)'; c.font = `600 ${fs - 1.5}px ${FONT}`; c.textAlign = 'right';
    for (let z = 1; z < zmax; z += zmax > 7 ? 2 : 1) { c.beginPath(); c.moveTo(X(y0), Z(z)); c.lineTo(X(y1), Z(z)); c.stroke(); c.fillText(z + 'm', X(y1) - 3, Z(z) - 6); }
    c.strokeStyle = '#86efac'; c.lineWidth = 2; c.beginPath(); c.moveTo(X(y0), Z(0)); c.lineTo(X(y1), Z(0)); c.stroke();
    c.save(); c.beginPath(); c.rect(X(y0), sideY - 4, (y1 - y0) * s, sideH + 6); c.clip();
    if (st.wall) { c.fillStyle = '#60a5fa'; c.fillRect(X(g.wcy) - 3, Z(K.WALLH), 6, K.WALLH * sz); }
    c.strokeStyle = '#f8fafc'; c.lineWidth = 3; c.beginPath(); c.moveTo(X(D), Z(0)); c.lineTo(X(D), Z(K.GH)); c.stroke(); c.fillStyle = '#f8fafc'; c.beginPath(); c.arc(X(D), Z(K.GH), 3.5, 0, 6.3); c.fill();
    c.strokeStyle = 'rgba(255,255,255,.4)'; c.lineWidth = 1; c.beginPath(); c.moveTo(X(D), Z(K.GH)); c.lineTo(X(D + .8), Z(K.GH)); c.lineTo(X(D + 2), Z(0)); c.stroke();
    if (S) {
      c.setLineDash([3, 4]); c.lineWidth = 2;
      if (st.ns) { c.strokeStyle = '#cbd5e1'; c.beginPath(); st.ns.pts.forEach((q, i) => i ? c.lineTo(X(q[2]), Z(q[3])) : c.moveTo(X(q[2]), Z(q[3]))); c.stroke(); }
      if (st.showVac && st.vac) { c.strokeStyle = '#38bdf8'; c.beginPath(); st.vac.pts.forEach((q, i) => i ? c.lineTo(X(q[2]), Z(q[3])) : c.moveTo(X(q[2]), Z(q[3]))); c.stroke(); }
      c.setLineDash([]);
      c.strokeStyle = '#facc15'; c.lineWidth = 3; c.beginPath();
      for (let i = 0; i < S.pts.length; i++) { const q = S.pts[i]; if (q[0] > tNow) break; i ? c.lineTo(X(q[2]), Z(q[3])) : c.moveTo(X(q[2]), Z(q[3])); }
      const q = posAt(S, tNow); c.lineTo(X(q[2]), Z(q[3])); c.stroke();
      c.fillStyle = '#fff'; c.strokeStyle = '#0f172a'; c.lineWidth = 1.2; c.beginPath(); c.arc(X(q[2]), Z(q[3]), 4.5, 0, 6.3); c.fill(); c.stroke();
      c.restore();
      if (st.mode !== 'fly') pill(c, W, H, `最高 ${S.apex.toFixed(2)}m`, X(S.apexY), Z(S.apex) - 13, 'c', '#fde68a', fs);
    } else {
      if (st.guide && !st.ch && st.pre) { c.setLineDash([6, 4]); c.strokeStyle = '#f97316'; c.lineWidth = 1.6; c.beginPath(); st.pre.pts.forEach((q, i) => i ? c.lineTo(X(q[2]), Z(q[3])) : c.moveTo(X(q[2]), Z(q[3]))); c.stroke(); c.setLineDash([]); }
      c.fillStyle = '#fff'; c.beginPath(); c.arc(X(0), Z(RB), 4.5, 0, 6.3); c.fill(); c.restore();
    }
    pill(c, W, H, '横から見た図（高さは見やすく拡大）', 6, sideY - 16, 'l', '#e2e8f0', fs, 'rgba(15,23,42,.5)');
    if (st.wall) pill(c, W, H, 'かべ', X(g.wcy), H - 10, 'c', '#bfdbfe', fs - 1, 'rgba(15,23,42,.5)');
    pill(c, W, H, 'ゴール', X(D), H - 10, 'c', '#f8fafc', fs - 1, 'rgba(15,23,42,.5)');
    pill(c, W, H, 'ボール', X(0), H - 10, 'c', '#f8fafc', fs - 1, 'rgba(15,23,42,.5)');
  }

  // ---------- 「どこを蹴る？」の絵 ----------
  const PADR = 58, PADM = 0.82;
  function drawPad() {
    const c = pc.getContext('2d'), d = Math.min(2, window.devicePixelRatio || 1); if (pc.width !== 150 * d) { pc.width = 150 * d; pc.height = 150 * d; }
    c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, 150, 150);
    drawBall(c, 75, 75, PADR, [1, 0, 0, 0, 1, 0, 0, 0, 1], { r: [1, 0, 0], u: [0, 0, 1], f: [.35, 1, .2] });
    c.strokeStyle = 'rgba(15,23,42,.25)'; c.lineWidth = 1; c.setLineDash([3, 3]); c.beginPath(); c.moveTo(75, 75 - PADR); c.lineTo(75, 75 + PADR); c.moveTo(75 - PADR, 75); c.lineTo(75 + PADR, 75); c.stroke(); c.setLineDash([]);
    const u = -P.spin / 12 * PADM, v = P.topspin / 8 * PADM, x = 75 + u * PADR, y = 75 - v * PADR;
    c.fillStyle = 'rgba(220,38,38,.25)'; c.beginPath(); c.arc(x, y, 17, 0, 6.3); c.fill();
    c.fillStyle = '#dc2626'; c.strokeStyle = '#fff'; c.lineWidth = 2; c.beginPath(); c.arc(x, y, 9, 0, 6.3); c.fill(); c.stroke();
    if (Math.abs(P.spin) > .2) { const sg = P.spin > 0 ? 1 : -1; c.strokeStyle = '#16a34a'; c.fillStyle = '#16a34a'; c.lineWidth = 3; c.beginPath(); c.moveTo(75 - sg * 26, 12); c.quadraticCurveTo(75, 4, 75 + sg * 26, 12); c.stroke(); c.beginPath(); c.moveTo(75 + sg * 34, 14); c.lineTo(75 + sg * 22, 5); c.lineTo(75 + sg * 23, 19); c.closePath(); c.fill(); }
  }
  function padSet(e) {
    const r = pc.getBoundingClientRect(), k = 150 / r.width; let u = ((e.clientX - r.left) * k - 75) / PADR, v = -((e.clientY - r.top) * k - 75) / PADR;
    const l = Math.hypot(u, v); if (l > PADM) { u *= PADM / l; v *= PADM / l; }
    if (Math.abs(u) < .07) u = 0; if (Math.abs(v) < .07) v = 0;
    setP({ spin: Math.round(-u / PADM * 12 * 2) / 2, topspin: Math.round(v / PADM * 8 * 2) / 2 });
  }
  let padDown = false;
  pc.addEventListener('pointerdown', e => { padDown = true; try { pc.setPointerCapture(e.pointerId); } catch (_) {} padSet(e); e.preventDefault(); });
  pc.addEventListener('pointermove', e => { if (padDown) padSet(e); });
  pc.addEventListener('pointerup', () => padDown = false); pc.addEventListener('pointercancel', () => padDown = false);

  // ---------- 文字 ----------
  const dirTxt = d => Math.abs(d) < .05 ? 'まっすぐ' : (d > 0 ? '右へ' : '左へ') + Math.abs(d).toFixed(1) + '°';
  function labels() {
    $('vDist').textContent = P.dist.toFixed(1) + 'm';
    $('vPos').textContent = Math.abs(P.pos) < .01 ? 'ゴール正面' : (P.pos > 0 ? '右に' : '左に') + Math.abs(P.pos).toFixed(1) + 'm';
    $('vSpeed').textContent = `秒速${P.speed.toFixed(1)}m（時速${Math.round(P.speed * 3.6)}km）`;
    $('vElev').textContent = P.elev.toFixed(1) + '°';
    $('vDir').textContent = dirTxt(P.dir);
    $('vSpin').textContent = Math.abs(P.spin) < .01 ? 'なし' : (P.spin > 0 ? '右に曲がる ' : '左に曲がる ') + Math.abs(P.spin).toFixed(1) + '回/秒';
    $('vTop').textContent = Math.abs(P.topspin) < .01 ? 'なし' : (P.topspin > 0 ? '落ちる（ドライブ）' : 'うく（バックスピン）') + Math.abs(P.topspin).toFixed(1) + '回/秒';
    const a = []; if (P.spin > 0) a.push('左がわを蹴る → 右に曲がる'); else if (P.spin < 0) a.push('右がわを蹴る → 左に曲がる');
    if (P.topspin > 0) a.push('上を蹴る → 早く落ちる'); else if (P.topspin < 0) a.push('下を蹴る → 落ちにくい');
    $('fkPadT').textContent = a.length ? a.join('／') : 'まん中を蹴る → 回転なし（まっすぐ）。赤い丸を動かして、蹴る場所をえらぼう。';
    for (const k in SL) { const el = $(SL[k]); if (+el.value !== P[k]) el.value = P[k]; }
    $('fDist').disabled = $('fPos').disabled = !!st.ch;
    document.querySelectorAll('#fkLv button').forEach(b => b.classList.toggle('on', +b.dataset.l === st.level));
    $('fkCh').textContent = st.ch ? '✕ チャレンジをやめる' : '🎯 的あてチャレンジ（5本）';
    $('fkKick').disabled = st.mode !== 'aim'; $('fkReplay').disabled = !(st.sim && st.mode === 'aim');
    $('oGuide').disabled = !!st.ch;
    stat();
  }
  function stat() {
    let s;
    if (st.ch) s = `🎯 的あてチャレンジ ${st.ch.i + 1}/5本目　ねらう的：<b>${TGN[st.ch.list[st.ch.i].t]}</b>（光っている丸）　いまの得点 ${st.ch.score}点`;
    else if (st.lastCh) s = `🎯 チャレンジ終了！ 合計 <b>${st.lastCh.score}点</b>（ゴール${st.lastCh.goals}本・的に命中${st.lastCh.hits}本）${st.lastCh.isBest ? '　🏆 ベスト記録を更新！' : ''}　ベスト ${st.best.score}点`;
    else s = `⚽ れんしゅう中　${st.kicks}本蹴って ${st.goals}ゴール　つづけてゴール ${st.streak}本（ベスト ${st.best.streak}本）　チャレンジのベスト ${st.best.score}点`;
    if ($('fkStat').innerHTML !== s) $('fkStat').innerHTML = s;
  }
  function showResult(S) {
    const wallHit = S.res === 'wall', short = S.res === 'short';
    $('rCurve').textContent = Math.abs(S.curve).toFixed(2) + 'm';
    $('rCurveS').textContent = Math.abs(S.curve) < .005 ? '曲がっていない' : (S.curve > 0 ? '右へ' : '左へ') + '（まっすぐの線から）';
    $('rApex').textContent = S.apex.toFixed(2) + 'm';
    $('rTimeL').textContent = wallHit ? 'かべまでの時間' : short ? '地面に落ちるまでの時間' : 'ゴールまでの時間';
    $('rTime').textContent = S.T.toFixed(2) + '秒'; $('rTimeS').textContent = `${Math.hypot(S.xe - S.g.bx, S.ye).toFixed(1)}m先まで`;
    $('rVL').textContent = wallHit ? 'かべに当たる時の速さ' : short ? '地面に落ちる時の速さ' : 'ゴール到達時の速さ';
    $('rV').textContent = `時速${Math.round(S.vEnd * 3.6)}km`; $('rVS').textContent = `秒速${S.vEnd.toFixed(1)}m（蹴った時 時速${Math.round(S.p.speed * 3.6)}km）`;
    let n = `<b>${RES[S.res]}</b>`;
    if (S.res === 'goal' || S.res === 'save') n += `（ゴールの${Math.abs(S.xe) < .5 ? 'まん中' : S.xe > 0 ? '右' : '左'}${Math.abs(S.xe) < .5 ? '' : 'に' + Math.abs(S.xe).toFixed(1) + 'm'}・高さ${S.ze.toFixed(1)}m）`;
    if (S.clear != null && S.res !== 'wall') n += `　かべの上を${S.clear.toFixed(2)}mこえた。`; else if (S.res !== 'wall' && S.o.wall) n += '　かべの横を通った。';
    if (S.res === 'goal' && S.save && S.o.keeper) n += `　キーパーは${S.save.reach.toFixed(1)}mまでしかとどかなかった。`;
    if (S.res === 'save') n += `　ボールがとどくまでの${S.T.toFixed(2)}秒で、キーパーが間に合った。`;
    const ns = st.ns; if (ns && (S.p.spin || S.p.topspin)) n += `<br>🔁 回転なしで同じように蹴ると（かべ・キーパーなしで計算）：<b>${RES[ns.res]}</b>${ns.ye >= S.g.D - 1e-6 ? `（ゴールラインで横に${Math.abs(ns.xe - S.xe).toFixed(2)}m、高さで${Math.abs(ns.ze - S.ze).toFixed(2)}mちがう）` : ''}`;
    if (st.lastPts != null && !st.replay) n += `<br>⭐ 今のキック：${st.lastPts}点`;
    $('fkNote').innerHTML = n;
  }

  // ---------- 蹴る・進める ----------
  function setP(o, keepPre) {
    for (const k in o) if (k in LIM && o[k] != null && isFinite(+o[k])) { if (st.ch && (k === 'dist' || k === 'pos') && !o._force) continue; P[k] = clamp(Math.round(+o[k] / LIM[k][2]) * LIM[k][2], LIM[k][0], LIM[k][1]); P[k] = +P[k].toFixed(2); }
    if (st.mode === 'aim') st.g = geom(P.dist, P.pos);
    st.pre = null; labels();
  }
  function kick(replay) {
    if (st.mode !== 'aim') return false;
    if (replay) { if (!st.sim) return false; st.g = st.sim.g; }
    else { st.g = geom(P.dist, P.pos); st.sim = simulate(P, simOpt()); st.ns = simulate(Object.assign({}, P, { spin: 0, topspin: 0 }), { wall: false, keeper: false }); st.vac = simulate(P, { air: false, wall: false, keeper: false }); st.kicks++; }
    st.replay = !!replay; st.mode = 'fly'; st.t = 0; st.ts = replay ? .25 : st.slow ? .35 : 1; st.kickT = TT; TRAIL.length = 0; st.banner = null; st.net = null; st.ab = null; st.hit = null; st.cheer = 0; CONF.length = 0; st.drag = null;
    Rm = [1, 0, 0, 0, 1, 0, 0, 0, 1]; labels(); return true;
  }
  function endFlight() {
    const S = st.sim, g = S.g, b = { x: S.xe, y: S.ye, z: S.ze, vx: S.v[0], vy: S.v[1], vz: S.v[2] }, r = S.res;
    st.mode = 'after'; st.at = 0;
    let col = '#e2e8f0', sub = '';
    if (r === 'goal') { b.vx *= .3; b.vy *= .35; b.vz *= .3; st.net = { x: S.xe, z: S.ze, t: TT, a: clamp(S.vEnd / 24, .4, 1.3) }; st.cheer = 1; st.flash = 1; col = '#fde047';
      const p = proj(S.xe, g.D, S.ze); confetti(W1, H1, p ? p.x : W1 / 2, p ? p.y : H1 * .3); }
    else if (r === 'post' || r === 'bar') { b.vy *= -.45; if (r === 'post') b.vx *= -.4; else b.vz = Math.abs(b.vz) * .4 + 1.5; st.shake = 1; col = '#fca5a5'; }
    else if (r === 'save') { b.vy *= -.25; b.vx = (S.xe >= g.kx0 ? 1 : -1) * 3.2; b.vz = 2.4; col = '#fdba74'; }
    else if (r === 'wall') { const dn = b.vx * g.ux + b.vy * g.uy; b.vx = (b.vx - 1.45 * dn * g.ux) * .7; b.vy = (b.vy - 1.45 * dn * g.uy) * .7; b.vz = 1.6; col = '#93c5fd'; }
    st.ab = b; st.lastPts = null;
    if (!st.replay) {
      let pts = 0, hit = false;
      if (r === 'goal') {
        st.goals++; st.streak++; pts = 100 + Math.round(Math.abs(S.curve) * 20);
        if (S.target >= 0 && (!st.ch || st.ch.list[st.ch.i].t === S.target)) { hit = true; pts += 200; st.hit = { i: S.target, t: TT }; }
        if (st.streak > st.best.streak) { st.best.streak = st.streak; saveBest(); }
      } else st.streak = 0;
      st.lastPts = pts; if (st.ch) { st.ch.score += pts; st.ch.goals += r === 'goal' ? 1 : 0; st.ch.hits += hit ? 1 : 0; }
      sub = r === 'goal' ? (hit ? `的に命中！ +${pts}点` : `+${pts}点（${Math.abs(S.curve).toFixed(1)}m曲がった）`) : '';
    } else sub = 'スロー再生';
    st.banner = { text: RES[r], sub, col, t: TT };
    showResult(S); labels();
  }
  const SCEN = [{ dist: 18, pos: 0, t: 1 }, { dist: 20, pos: -4, t: 0 }, { dist: 22, pos: 3, t: 3 }, { dist: 24, pos: 0, t: 0 }, { dist: 25, pos: -5, t: 2 }, { dist: 27, pos: 4, t: 1 }, { dist: 30, pos: 0, t: 3 }, { dist: 20.5, pos: 5, t: 0 }, { dist: 23, pos: -2, t: 1 }, { dist: 26, pos: 2, t: 2 }];
  function applyScen() { const s = st.ch.list[st.ch.i]; setP({ dist: s.dist, pos: s.pos, dir: 0, _force: true }); }
  function startCh(list) {
    if (st.mode !== 'aim') return;
    const a = SCEN.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
    st.ch = { i: 0, list: list || a.slice(0, 5), score: 0, goals: 0, hits: 0 }; st.lastCh = null; st.sim = null; st.guide = false; $('oGuide').checked = false; applyScen(); labels();
  }
  function stopCh() { st.ch = null; labels(); }
  function nextAim() {
    st.mode = 'aim'; st.follow = 0; st.ab = null; TRAIL.length = 0;
    if (st.ch && !st.replay) {
      if (st.ch.i >= 4) { const isBest = st.ch.score > st.best.score; if (isBest) { st.best.score = st.ch.score; saveBest(); } st.lastCh = { score: st.ch.score, goals: st.ch.goals, hits: st.ch.hits, isBest }; st.ch = null; }
      else { st.ch.i++; applyScen(); }
    }
    st.replay = false; st.g = geom(P.dist, P.pos); labels();
  }
  function tick(dt) {
    TT += dt;
    const w = spinVec(st.mode === 'aim' || !st.sim ? P : st.sim.p); Ri = rotM(Ri, w[0], w[1], w[2], Math.hypot(w[0], w[1], w[2]) * dt * .12);
    if (st.mode === 'fly') {
      const S = st.sim; st.t += dt * st.ts; Rm = rotM(Rm, S.w[0], S.w[1], S.w[2], Math.hypot(S.w[0], S.w[1], S.w[2]) * dt * st.ts);
      const q = posAt(S, st.t); TRAIL.push([q[1], q[2], q[3]]); if (TRAIL.length > 70) TRAIL.shift();
      const prog = (q[1] - S.g.bx) * Math.sin(S.g.base) + q[2] * Math.cos(S.g.base);
      st.follow += (clamp((prog - 1.5) * .32, 0, Math.min(S.g.D * .28, 6.5)) - st.follow) * (1 - Math.exp(-dt * 6));
      if (st.t >= S.T) endFlight();
    } else if (st.mode === 'after') {
      const b = st.ab, S = st.sim, D = S.g.D; st.at += dt;
      b.vz -= G * dt; b.x += b.vx * dt; b.y += b.vy * dt; b.z += b.vz * dt;
      if (b.z < RB) { b.z = RB; b.vz = Math.abs(b.vz) > 1 ? -b.vz * .5 : 0; const f = Math.pow(.25, dt); b.vx *= f; b.vy *= f; }
      if (S.res === 'goal') { const lim = D + netDepth(b.z) - RB; if (b.y > lim) { b.y = lim; b.vy = 0; b.vx *= .5; } if (Math.abs(b.x) > HG - RB) { b.x = clamp(b.x, -HG + RB, HG - RB); b.vx = 0; } if (b.y < D + RB) { b.y = D + RB; b.vy = 0; } }
      else if (b.y > D + 6.8) { b.y = D + 6.8; b.vy *= -.3; }
      Rm = rotM(Rm, S.w[0], S.w[1], S.w[2], Math.hypot(S.w[0], S.w[1], S.w[2]) * dt * .4);
      TRAIL.shift();
      if (st.at > (S.res === 'goal' ? 2.3 : 1.6)) { st.mode = 'done'; st.wait = .25; }
    } else if (st.mode === 'done') { st.wait -= dt; if (st.wait <= 0) nextAim(); }
    else { st.follow += (0 - st.follow) * (1 - Math.exp(-dt * 5)); if (st.guide && !st.ch && !st.pre) st.pre = simulate(P, simOpt()); }
    if (st.cheer > 0) st.cheer = Math.max(0, st.cheer - dt * .35);
    if (st.shake > 0) st.shake = Math.max(0, st.shake - dt * 2.5);
    if (st.flash > 0) st.flash = Math.max(0, st.flash - dt * 3);
    for (let i = CONF.length - 1; i >= 0; i--) { const q = CONF[i]; q.vy += 260 * dt; q.vx *= Math.pow(.35, dt); q.vy = Math.min(q.vy, 170); q.x += q.vx * dt + Math.sin(TT * 5 + i) * 18 * dt; q.y += q.vy * dt; q.r += q.vr * dt; q.life -= dt; if (q.life <= 0 || q.y > H1 + 20) CONF.splice(i, 1); }
  }
  const VIS = { fkMain: true, fkMap: true };
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => es.forEach(e => VIS[e.target.id] = e.isIntersecting), { rootMargin: '80px' }); io.observe(cv); io.observe(mc); }
  function drawAll(force) { if (force || VIS.fkMain) drawMain(); if (force || VIS.fkMap) drawMap(); drawPad(); }
  let tPrev = performance.now();
  function loop(now) { const dt = Math.min(.05, (now - tPrev) / 1000); tPrev = now; tick(dt); drawAll(false); requestAnimationFrame(loop); }

  // ---------- 操作 ----------
  for (const k in SL) $(SL[k]).addEventListener('input', e => setP({ [k]: +e.target.value }));
  $('fkKick').addEventListener('click', () => kick(false));
  $('fkReplay').addEventListener('click', () => kick(true));
  $('fkCh').addEventListener('click', () => { if (st.ch) stopCh(); else startCh(); });
  $('oWall').addEventListener('change', e => { st.wall = e.target.checked; st.pre = null; });
  $('oKeep').addEventListener('change', e => { st.keeper = e.target.checked; st.pre = null; });
  $('oSlow').addEventListener('change', e => { st.slow = e.target.checked; });
  $('oGuide').addEventListener('change', e => { st.guide = e.target.checked; st.pre = null; });
  $('oVac').addEventListener('change', e => { st.showVac = e.target.checked; });
  $('fkLv').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.level = +b.dataset.l; st.pre = null; labels(); } });
  const PRE = __PRESETS__;
  $('fkPre').insertAdjacentHTML('beforeend', PRE.map((p, i) => `<button type="button" data-i="${i}">${p.n}</button>`).join(''));
  $('fkPre').addEventListener('click', e => { const b = e.target.closest('button'); if (!b || st.mode !== 'aim') return; const p = PRE[+b.dataset.i]; setP(st.ch ? { speed: p.speed, elev: p.elev, dir: p.dir, spin: p.spin, topspin: p.topspin } : p); });
  const pos = e => { const r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  function dragUpd(dg, x, y) {
    const mx = Math.min(H1 * .45, 190); let px = x - dg.x0, py = y - dg.y0, len = Math.hypot(px, py);
    if (len > mx) { px *= mx / len; py *= mx / len; len = mx; }
    dg.px = px; dg.py = py; dg.len = len; dg.ok = py > 12 && len > 34;
    if (dg.ok) setP({ speed: lerp(15, 32, clamp((len - 34) / (mx - 34), 0, 1)), dir: clamp(-deg(Math.atan2(px, py)) * .5, -20, 20) });
  }
  cv.addEventListener('pointerdown', e => {
    if (e.pointerType === 'mouse' && e.button !== 0) return; e.preventDefault();
    if (st.mode !== 'aim') return;
    try { cv.setPointerCapture(e.pointerId); } catch (_) {}
    const [x, y] = pos(e); st.drag = { id: e.pointerId, x0: x, y0: y, px: 0, py: 0, len: 0, ok: false };
  });
  cv.addEventListener('pointermove', e => { if (st.drag && st.drag.id === e.pointerId) { const [x, y] = pos(e); dragUpd(st.drag, x, y); } });
  function up(e, cancel) { const dg = st.drag; if (!dg || dg.id !== e.pointerId) return; st.drag = null; if (!cancel && dg.ok) kick(false); }
  cv.addEventListener('pointerup', e => up(e, false)); cv.addEventListener('pointercancel', e => up(e, true));
  cv.addEventListener('contextmenu', e => e.preventDefault());
  cv.addEventListener('touchmove', e => e.preventDefault(), { passive: false });

  // ---------- シェア ----------
  function shareText() {
    const S = st.sim;
    if (st.lastCh) return `⚽ 曲がるフリーキックの的あてチャレンジで ${st.lastCh.score}点！（ゴール${st.lastCh.goals}本・的に命中${st.lastCh.hits}本） 回転でボールが曲がるしくみを、蹴ってたしかめよう。`;
    if (!S) return '⚽ 回転をかけると、フリーキックはどれだけ曲がる？ ボールのどこを蹴るかをえらんで、かべをよけてゴールをねらおう。';
    return `⚽ ${S.p.dist.toFixed(1)}mのフリーキック → ${RES[S.res]}！ 時速${Math.round(S.p.speed * 3.6)}km・毎秒${Math.hypot(S.p.spin, S.p.topspin).toFixed(1)}回転で、曲がった幅は${Math.abs(S.curve).toFixed(2)}m、${S.T.toFixed(2)}秒でとどいた。`;
  }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- はじめる ----------
  labels(); drawAll(true);
  requestAnimationFrame(loop);
  const r3 = v => Math.round(v * 1000) / 1000;
  window.__t = {
    K, RES,
    // その場で計算して返す（画面は変えない）。o: {dist,pos,speed,elev,dir,spin,topspin, air,wall,keeper,level}
    kick(o) {
      o = o || {}; const p = Object.assign({}, P); for (const k in LIM) if (o[k] != null) p[k] = +o[k];
      const S = simulate(p, { air: o.air !== false, wall: o.wall != null ? !!o.wall : st.wall, keeper: o.keeper != null ? !!o.keeper : st.keeper, level: o.level != null ? +o.level : st.level });
      return { result: S.res, text: RES[S.res], curve: r3(S.curve), apex: r3(S.apex), time: r3(S.T), vEnd: r3(S.vEnd), x: r3(S.xe), y: r3(S.ye), z: r3(S.ze), wallClear: S.clear == null ? null : r3(S.clear), target: S.target, keeperReach: S.save ? r3(S.save.reach) : null, keeperNeed: S.save ? r3(S.save.need) : null, points: S.pts.length };
    },
    set(o) { o = o || {}; setP(o); if (o.wall != null) { st.wall = !!o.wall; $('oWall').checked = st.wall; } if (o.keeper != null) { st.keeper = !!o.keeper; $('oKeep').checked = st.keeper; } if (o.level != null) st.level = +o.level; if (o.slow != null) { st.slow = !!o.slow; $('oSlow').checked = st.slow; } if (o.guide != null) { st.guide = !!o.guide; $('oGuide').checked = st.guide; } if (o.vac != null) { st.showVac = !!o.vac; $('oVac').checked = st.showVac; } st.pre = null; labels(); drawAll(true); },
    shoot(o) { if (o) this.set(o); return kick(false); },
    replay() { return kick(true); },
    challenge(list) { startCh(list); }, stopChallenge() { stopCh(); },
    step(sec) { const n = Math.max(1, Math.round(sec * 60)); for (let i = 0; i < n; i++) tick(sec / n); drawAll(true); },
    finish() { let i = 0; while (st.mode !== 'aim' && i++ < 4000) tick(1 / 60); drawAll(true); },
    get s() { const S = st.sim; return { mode: st.mode, P: Object.assign({}, P), wall: st.wall, keeper: st.keeper, level: st.level, t: st.t, timeScale: st.ts, replay: st.replay, follow: st.follow, kicks: st.kicks, goals: st.goals, streak: st.streak, best: Object.assign({}, st.best), challenge: st.ch ? { i: st.ch.i, score: st.ch.score, target: st.ch.list[st.ch.i].t } : null, lastChallenge: st.lastCh, lastPoints: st.lastPts, confetti: CONF.length, trail: TRAIL.length, net: !!st.net, banner: st.banner ? st.banner.text : null, last: S ? { result: S.res, curve: r3(S.curve), apex: r3(S.apex), time: r3(S.T), vEnd: r3(S.vEnd) } : null, share: shareText() }; },
  };
})();
"""

PRESETS = [
    dict(n="右に曲げる", dist=22, pos=0, speed=26, elev=16.5, dir=-2, spin=8, topspin=0),
    dict(n="左に曲げる", dist=22, pos=-3, speed=26, elev=16.5, dir=2, spin=-8, topspin=0),
    dict(n="かべをこえて落とす", dist=20, pos=0, speed=25, elev=22, dir=5, spin=3, topspin=5),
    dict(n="回転なし", dist=22, pos=0, speed=26, elev=16, dir=8, spin=0, topspin=0),
    dict(n="遠くから強く", dist=30, pos=0, speed=31, elev=15.5, dir=-6, spin=7, topspin=0),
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
    js = JS.replace("__CONST__", json.dumps(K, ensure_ascii=False)).replace("__PRESETS__", json.dumps(PRESETS, ensure_ascii=False))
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
    <p class="fk-note" style="font-weight:400">{esc(NOTE)}</p>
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
    print(f"  秒速{V_ASAI:.0f}m・毎秒{S_ASAI:.0f}回転：Sp {SP_ASAI:.3f}  Cd {CD_ASAI:.3f}  CL {CL_ASAI:.3f}  曲げる力 {F_MAG:.2f}N  抗力 {F_DRAG:.2f}N  重力 {F_W:.2f}N  Re {RE_ASAI:,.0f}")
    for n, r in (("25m 回転8", R_S8), ("25m 回転0", R_S0), ("25m 真空", R_VAC), ("30m 27.5m/s 回転9", R_PW), ("27.5m/s 回転9 の1秒後", R_PW1)):
        print(f"  {n}: {r['res']}  y {r['y']:.1f}m  曲がり {r['curve']:+.2f}m  最高 {r['apex']:.2f}m  時間 {r['T']:.2f}s  終速 {r['vEnd']:.1f}m/s  ゴールでの高さ {r['z']:.2f}m")
    for p in PRESETS:
        q = {k: v for k, v in p.items() if k != "n"}
        for lv in (0, 1, 2):
            r = simulate(**q, level=lv)
            print(f"  お手本「{p['n']}」キーパー{lv}: {r['res']}  x {r['x']:+.2f}  z {r['z']:.2f}  曲がり {r['curve']:+.2f}m  時間 {r['T']:.2f}s  かべ上 {r['clear']}")
