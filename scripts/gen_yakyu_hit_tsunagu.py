# -*- coding: utf-8 -*-
"""ヒットでつなげ！ミート野球シミュレーター（2026-12-17・リクエスト「安打製造機シミュレータ」「ヒットで繋げリアル野球盤シミュレーター」
   「自分でミートを当てる野球ゲームを作ってください」）
   sims/yakyu-hit-tsunagu/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_yakyu_hit_tsunagu.py
   上から見た球場。投球に合わせてミートカーソル（バットのしん）を動かして当てる → 上下のずれ・左右のずれ・タイミングで
   打球の角度・速さ・向きが決まる → 守備の間に落ちればヒット → ランナーが進む（3アウト制・1/3/5回）。
   実験1：打率とつながり（乱数で1万回）。実験2：打球の角度・速さとヒットになりやすさ（本物の統計とくらべる）。
   数字はこのファイルの定数 K・SV・NPB（出どころは REFS）から計算して、本文と JS の両方に入れる。実在の選手・球団は出さない。
   遠くへ飛ばすしくみ（空気・回転・バレル）は sims/yakyu-homerun/ にあるので、ここではあつかわない。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "yakyu-hit-tsunagu"
NAME = "ヒットでつなげ！ミート野球シミュレーター"
CAT = "あそぶ・実験"
TITLE = "ヒットでつなげ！ミート野球シミュレーター｜自分でミートを当てて、ヒットをつないで点を取る野球ゲーム｜シミュラボ"
DESC = ("投球に合わせてミートカーソル（バットのしん）を自分で動かして当てる、無料の野球ゲーム型シミュレーター。"
        "当たりどころとタイミングで打球の向き・速さ・角度が決まり、守備の間に落ちればヒット。ランナーを進めて点を取ります。"
        "打率とつながりやすさ、打球の角度・速さとヒットになりやすさも、図でたしかめられます。")
OG_T = "ヒットでつなげ！\nミート野球シミュレーター"
OG_D = "ミートカーソルを自分で動かして当てる野球ゲーム。3割バッターが続くと1回に何点入る？ ヒットになりやすい角度は？ 実験つき。"
H1 = "ヒットでつなげ！<br>ミート野球シミュレーター"
LEAD = ("上から見た球場で、ピッチャーの球に合わせて「ミートカーソル」（バットのしん）を自分で動かして当てます。"
        "当たりどころとタイミングで、打球の向き・速さ・角度が決まります。守る人の間に落ちればヒット。ヒットをつないで、点を取りましょう。")
REQS = ["安打製造機シミュレータ", "ヒットで繋げリアル野球盤シミュレーター", "自分でミートを当てる野球ゲームを作ってください"]
NOTE = ("💌 このシミュレーターは、リクエスト「" + "」「".join(REQS) + "」にこたえて作りました。"
        "ホームランをねらうのではなく、ヒットをつないで点を取るゲームです。選手はこのページだけのオリジナルで、実在の選手・チーム・商品とは関係ありません。"
        "塁と塁のあいだなどは野球の規則、ヒットになりやすさや平均の打率は公開されている統計の数字を使っています。"
        "守る人の動きやランナーの走り方などは、このページで決めた「設定（めやす）」です（くわしくは下の解説と参考資料）。")

# ---------- 定数（出どころは REFS。本文の数字と JS の数字は、ここから計算して入れる） ----------
OZ, IN, FT, MPH = 0.028349523125, 0.0254, 0.3048, 0.44704
K = dict(
    M=round(5.125 * OZ, 5),                    # ボールの重さ kg（規則 5〜5¼オンスのまん中）
    R=round(9.125 * IN / (2 * math.pi), 5),    # ボールの半径 m（規則 周囲9〜9¼インチのまん中から）
    BASE=round(90 * FT, 3),                    # 塁間 90フィート（規則）
    PD=round(60.5 * FT, 4),                    # 投手板〜本塁 60フィート6インチ（規則）
    PLW=round(17 * IN / 2, 4),                 # 本塁のはばの半分（規則 17インチ）
    FL=round(320 * FT, 3), FC=round(400 * FT, 2),   # 両翼320フィート・中堅400フィート（規則でのぞましいとされる広さ）
    SKIN=round(95 * FT, 3),                    # 内野の土の外がわ（投手板から95フィート）
    CD=0.326,                                  # 抗力係数（Kagan & Nathan 2017）
    EA=0.214,                                  # バットのしんでの衝突効率（Nathan ほか 2011：加工していない木のバットの実測）
    RHO=1.2, G=9.80665,                        # 空気の密度（20℃くらいの標準的な値）・標準重力加速度
    # ↓ ここから下は、このページの設定（めやす）。実測の数字ではない
    RBAT=round(2.61 * IN / 2, 5),              # バットの太い所の半径（「ホームランのしくみ」のページと同じ値）
    RSW=round(28 * IN, 4),                     # バットが回る中心からしんまでの長さ（同）
    CY=round(2 * FT, 4),                       # 打つ点（本塁の後ろの角から2フィート前。同）
    EAK=0.0026, DXMAX=18.0, BMAX=50.0, LATEMS=20.0,   # しんから1cmはずれるごとの衝突効率のへり方（×cm²）・とどくはば cm・空振りになる向き°・ふり遅れの限界 ms
    ZLO=0.5, ZHI=1.05, ZMID=0.78, PIN=0.68,    # ストライクゾーンの高さ m・ストライクが来る割合
    PEXT=1.8, PREL=1.8, WIND=0.9,              # ボールをはなす位置（投手板より1.8m前・高さ1.8m）・投げるまでの時間
    FH=3.0, FARM=1.0, FSPD=7.0, FREACT=0.5, GARM=0.8, GSPD=5.2, FJUMP=2.6, GANG=10,   # 守る人（ゴロへ動く速さのほかは「ホームランのしくみ」と同じ値）
    GB0=0.85, GB1=0.45, GDEC=5.5,              # 地面に落ちたあと残る速さの割合・地面でおそくなる割合 m/s²
    RDELAY=0.9, RLEAD_T=0.3, LEAD=3.0, TURN=0.25, XFER=1.1, THROW=33.0, MARGIN=0.3,   # 走り出すまで・リード・塁を回るロス・投げるまで・送球の速さ・よゆう
    PS=1.25,                                   # 打ったあとの絵を進める速さ（本当の何倍か）
    ASX=4.0, ASY=1.1, AST=5.0, AAIM=-1.5,      # おてほん（自動）のずれの大きさ：左右cm・上下cm・タイミングms・ねらう高さcm
    PXW=0.52, PZ0=0.2, PZ1=1.36,               # ミートまどに見せるはんい m
)
G = K["G"]
KD = K["RHO"] * math.pi * K["R"] ** 2 * K["CD"] / (2 * K["M"])
LIM = K["R"] + K["RBAT"]
FPS_AVG, FPS_FAST, FPS_SLOW = 27, 30, 23     # 走る速さ（フィート毎秒）：大リーグの計測の平均・とても速い・おそい
K["RSPD"] = round(FPS_AVG * FT, 4)

# むずかしさ（スローの倍率・ミートまどの拡大率・コースの予告。このページの設定）
LV = [dict(k="easy", n="やさしい", slow=6, mag=3.5, mark=1), dict(k="normal", n="ふつう", slow=4, mag=2.5, mark=1),
      dict(k="hard", n="むずかしい", slow=2.5, mag=1.8, mark=0)]
# 球種（速さ・曲がって見える大きさ・出る割合は、このページの設定）
PITCH = [dict(k="fast", n="ストレート", kmh=140, bx=0.0, bz=0.0, w=0.55), dict(k="slow", n="おそい球", kmh=118, bx=0.0, bz=0.12, w=0.25),
         dict(k="curve", n="カーブ", kmh=108, bx=0.22, bz=0.34, w=0.20)]
# このページだけのオリジナル選手（名前・すがた・数字はすべて創作。はじめの4人は「ホームランのしくみ」と同じ選手）
CHARS = [
    dict(n="コツン・コロスケ", t="ゴロを転がす", hand=1, mph=63, att=-3, late=0, fps=FPS_AVG, col="#f59e0b"),
    dict(n="スルリ・ハヤテ", t="足がとても速い（左打ち）", hand=-1, mph=64, att=4, late=0, fps=FPS_FAST, col="#06b6d4"),
    dict(n="ビシット・ライナ", t="ライナーを打つ", hand=1, mph=70, att=7, late=0, fps=FPS_AVG, col="#3b82f6"),
    dict(n="ドカン・ソラタ", t="フライを上げる", hand=1, mph=74, att=14, late=0, fps=FPS_AVG, col="#ef4444"),
    dict(n="ユルリ・オソミ", t="ふり遅れ気味（左打ち）", hand=-1, mph=67, att=10, late=4, fps=FPS_AVG, col="#22c55e"),
    dict(n="ドッシリ・ガンタ", t="力はあるが足がおそい", hand=1, mph=72, att=12, late=0, fps=FPS_SLOW, col="#a855f7"),
    dict(n="ピタリ・アテル", t="低いライナーを打つ", hand=1, mph=66, att=6, late=0, fps=FPS_AVG, col="#ec4899"),
    dict(n="ポツリ・シズク", t="小がらでコツコツ（左打ち）", hand=-1, mph=61, att=5, late=0, fps=FPS_AVG, col="#14b8a6"),
    dict(n="ニコリ・ハレ", t="バランスがよい", hand=1, mph=65, att=8, late=0, fps=FPS_AVG, col="#f97316"),
]
# 守る人の位置（向き°・本塁からのきょりm。内野・外野の7人は「ホームランのしくみ」と同じ。このページの設定）
_FP = [("投", 0, K["PD"] - 0.9, 0), ("捕", 180, 1.3, 0), ("一", 33, 27, 0), ("二", 13, 41, 0), ("遊", -13, 41, 0), ("三", -33, 27, 0),
       ("左", -26, 84, 1), ("中", 0, 94, 1), ("右", 26, 84, 1)]
FIELD = [dict(n=n, x=round(r * math.sin(math.radians(a)), 2), y=round(r * math.cos(math.radians(a)), 2), of=o) for n, a, r, o in _FP]

# ---------- 本物の統計 ----------
# Baseball Savant「Statcast Hit Probability」2025年（2026-12-17に画面の表を読んで合計した。フェアの打球125,535本・ヒット40,464本）
# 打球角度5°ごと：[下の角度, ヒット, 打球の数]
SV_LA = [[-30, 144, 2311], [-25, 221, 3333], [-20, 475, 4390], [-15, 809, 5333], [-10, 1273, 6518], [-5, 2079, 7504], [0, 3432, 8395],
         [5, 4973, 9177], [10, 7194, 9383], [15, 5998, 9437], [20, 4721, 9166], [25, 3829, 8685], [30, 2337, 7421], [35, 1085, 5940],
         [40, 391, 4463], [45, 148, 3496], [50, 97, 2989], [55, 48, 2533]]
# 打球速度5マイルごと：[下の速度mph, ヒット, 打球の数]
SV_EV = [[40, 63, 378], [45, 86, 647], [50, 164, 1141], [55, 268, 1769], [60, 490, 2950], [65, 1148, 4868], [70, 1834, 7145], [75, 2069, 9125],
         [80, 2315, 11465], [85, 2819, 14313], [90, 3946, 17560], [95, 6241, 19831], [100, 9469, 19489], [105, 7375, 11578], [110, 1952, 2677],
         [115, 139, 184]]
SV_CLS = dict(g=[14562, 54560], l=[17913, 27986], f=[7811, 30679], p=[178, 12310])   # ゴロ(<10°)・ライナー(10〜24°)・フライ(25〜50°)・ポップ(51°〜)
SV_HARD, SV_SOFT, SV_TOT = [25179, 53764], [15285, 71771], [40464, 125535]             # 95マイル以上・95マイル未満・ぜんぶ
SV = dict(la=SV_LA, ev=SV_EV, cls=SV_CLS, tot=SV_TOT)
# 日本のプロ野球 2025年 公式記録のチーム打撃成績を、リーグごとに合計（打数・安打・二塁打・三塁打・本塁打・得点。6チーム×143試合）
NPB = dict(c=dict(ab=28612, h=6929, d=1221, t=117, hr=543, r=2756), p=dict(ab=28920, h=7124, d=1094, t=146, hr=553, r=2898))
N_AB = NPB["c"]["ab"] + NPB["p"]["ab"]; N_H = NPB["c"]["h"] + NPB["p"]["h"]
N_D = NPB["c"]["d"] + NPB["p"]["d"]; N_T = NPB["c"]["t"] + NPB["p"]["t"]; N_HR = NPB["c"]["hr"] + NPB["p"]["hr"]
N_S = N_H - N_D - N_T - N_HR; N_R = NPB["c"]["r"] + NPB["p"]["r"]; N_G = 12 * 143
AVG = round(N_H / N_AB, 4)                    # 12チームを合わせた打率
MIX = [round(N_S / N_H, 4), round(N_D / N_H, 4), round(N_T / N_H, 4)]; MIX.append(round(1 - sum(MIX), 4))   # 単打・二塁打・三塁打・本塁打の割合
RPG = N_R / N_G                               # 1チーム1試合あたりの得点
K["AVG"] = AVG


def pitch_info(pt, zt=None):
    """投げた球が打つ点にとどくまで（空気の抵抗でおそくなる分を式で計算）"""
    zt = K["ZMID"] if zt is None else zt
    v0 = pt["kmh"] / 3.6; D = K["PD"] - K["PEXT"] - K["CY"]
    T = (math.exp(KD * D) - 1) / (KD * v0); vp = v0 * math.exp(-KD * D)
    vz = (zt - K["PREL"] + G * T * T / 2) / T - G * T
    return dict(T=T, vp=vp, desc=math.degrees(math.atan2(-vz, vp)), D=D)


def contact(dx=0.0, dy=0.0, timing=0.0, ch=None, pt=None, zt=None):
    """JS の contactCalc と同じ計算。dx：しんが左右に何cmずれたか。dy：しんがボールの中心より何cm上か（−で下）。timing：ms（−で早い）"""
    ch = ch or CHARS[2]; pt = pt or PITCH[0]; P = pitch_info(pt, zt)
    tm = timing + ch["late"]; beta = -math.degrees(ch["mph"] * MPH / K["RSW"] * tm / 1000); E = -dy / 100
    if abs(E) >= LIM * 0.98 or abs(dx) > K["DXMAX"] or abs(beta) > K["BMAX"]: return None
    ea = K["EA"] - K["EAK"] * dx * dx
    b, psi, al, de, vb = math.radians(beta), math.asin(E / LIM), math.radians(ch["att"]), math.radians(P["desc"]), ch["mph"] * MPH
    nh = (-math.sin(b), math.cos(b)); n = (math.cos(psi) * nh[0], math.cos(psi) * nh[1], math.sin(psi))
    vbat = (vb * math.cos(al) * nh[0], vb * math.cos(al) * nh[1], vb * math.sin(al))
    vball = (0.0, -P["vp"] * math.cos(de), -P["vp"] * math.sin(de))
    dot = lambda a, c: sum(i * j for i, j in zip(a, c))
    pn, bn = -dot(vball, n), dot(vbat, n); on = ea * pn + (1 + ea) * bn
    if pn + bn <= 0 or on <= 0: return None
    u = [vball[i] - vbat[i] for i in range(3)]; un = dot(u, n); ut = [u[i] - un * n[i] for i in range(3)]
    vo = [on * n[i] + vball[i] + pn * n[i] - (2 / 7) * ut[i] for i in range(3)]
    if ch["hand"] < 0: vo[0] = -vo[0]
    v = math.sqrt(dot(vo, vo))
    return dict(v=v, ang=math.degrees(math.asin(vo[2] / v)), dir=math.degrees(math.atan2(vo[0], vo[1])), beta=beta, ea=ea)


def _adv(b, k, go2):
    if k == 1 and go2: return ((b & 1) << 1) | 1, bin(b >> 1).count("1")
    nb = (b << k) | (1 << (k - 1)); return nb & 7, bin(nb >> 3).count("1")


def exact_inning(p, mix=False, go2=True):
    """JS の exactInning と同じ。打率 p の打者が続く時の、1イニングの平均得点と0点で終わる確率（くり返し計算でほぼ正確な値）"""
    w = MIX if mix else [1, 0, 0, 0]
    E = [0.0] * 32; Z = [0.0] * 32
    for o in (2, 1, 0):
        for _ in range(400):
            for b in range(8):
                e = (1 - p) * (E[(o + 1) * 8 + b] if o < 2 else 0.0); z = (1 - p) * (Z[(o + 1) * 8 + b] if o < 2 else 1.0)
                for k in (1, 2, 3, 4):
                    if not w[k - 1]: continue
                    nb, r = _adv(b, k, go2); e += p * w[k - 1] * (r + E[o * 8 + nb])
                    if r == 0: z += p * w[k - 1] * Z[o * 8 + nb]
                E[o * 8 + b] = e; Z[o * 8 + b] = z
    return E[0], Z[0]


def kmh(v): return v * 3.6
def kind(a): return "ゴロ" if a < 10 else "ライナー" if a < 25 else "フライ" if a <= 50 else "ポップフライ"
def pct(a): return f"{a[0] / a[1] * 100:.1f}％"
def avg3(x): return f"{x:.3f}".replace("0.", ".", 1)


# ---------- 本文に入れる数字 ----------
LINER = CHARS[2]
P_FAST = pitch_info(PITCH[0])
C0 = contact()
DEG_BAT_MS = math.degrees(LINER["mph"] * MPH / K["RSW"]) / 1000
DEG_DIR_MS = abs(contact(timing=-1)["dir"] - C0["dir"])
FAIR_MS = 45 / DEG_DIR_MS
T_FIRST = K["RDELAY"] + K["BASE"] / K["RSPD"]
E_REAL = exact_inning(AVG, mix=True)
E_S1, E_S2 = exact_inning(AVG, go2=False), exact_inning(AVG)
E_300 = exact_inning(0.3)
LA_PEAK = max(SV_LA, key=lambda r: r[1] / r[2])


def height_table():
    rows = ""
    for dy in (3, 2, 1, 0, -0.5, -1, -1.5, -2, -3, -4):
        c = contact(dy=dy)
        lab = "ボールの中心" if dy == 0 else (f"中心より{dy:g}cm上" if dy > 0 else f"中心より{-dy:g}cm下")
        if c is None: rows += f"<tr><td><b>{lab}</b></td><td colspan='3'>空振り</td></tr>"; continue
        rows += f"<tr><td><b>{lab}</b></td><td><b>{c['ang']:.0f}°</b></td><td>時速{kmh(c['v']):.0f}km</td><td>{kind(c['ang'])}</td></tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>バットのしんが当たる高さ</th><th>打球角度</th><th>打球速度</th><th>打球の種類</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def dx_table():
    rows = ""
    for dx in (0, 2, 4, 6, 8, 10, 12):
        c = contact(dx=dx, dy=-1)
        rows += (f"<tr><td><b>{'しん（ずれなし）' if dx == 0 else 'しんから%dcm' % dx}</b></td><td>{c['ea']:.3f}</td>"
                 f"<td><b>時速{kmh(c['v']):.0f}km</b></td></tr>") if c else f"<tr><td><b>しんから{dx}cm</b></td><td colspan='2'>ほとんど飛ばない</td></tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>左右のずれ</th><th>衝突効率（設定）</th><th>打球速度</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def timing_table():
    rows = ""
    for ms in (-12, -8, -4, -2, 0, 2, 4, 8, 12):
        c = contact(dy=-1, timing=ms)
        lab = "ぴったり" if ms == 0 else (f"{abs(ms) / 1000:.3f}秒 早い" if ms < 0 else f"{ms / 1000:.3f}秒 おそい")
        if c is None: rows += f"<tr><td><b>{lab}</b></td><td colspan='2'>空振り</td></tr>"; continue
        side = "センター方向" if abs(c["dir"]) < 0.5 else (f"レフト方向へ {abs(c['dir']):.0f}°" if c["dir"] < 0 else f"ライト方向へ {abs(c['dir']):.0f}°")
        rows += f"<tr><td><b>{lab}</b></td><td><b>{side}</b></td><td>{'フェア' if abs(c['dir']) <= 45 else 'ファウル'}</td></tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>タイミングのずれ（本当の時間）</th><th>打球の向き（右打ち）</th><th>フェア／ファウル</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def la_table():
    rows = "".join(f"<tr><td><b>{lo}°〜{lo + 4}°</b></td><td>{kind(lo)}</td><td>{n:,}本</td><td>{h:,}本</td><td><b>{h / n * 100:.1f}％</b></td></tr>"
                   for lo, h, n in SV_LA if lo >= -20)
    return ('<div class="tbl-scroll"><table><thead><tr><th>打球角度</th><th>種類</th><th>打球の数</th><th>ヒット</th><th>ヒットになった割合</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def ev_table():
    rows = "".join(f"<tr><td><b>時速{lo}〜{lo + 4}マイル</b></td><td>約{lo * MPH * 3.6:.0f}〜{(lo + 5) * MPH * 3.6:.0f}km</td><td>{n:,}本</td><td><b>{h / n * 100:.1f}％</b></td></tr>"
                   for lo, h, n in SV_EV if lo >= 60)
    return ('<div class="tbl-scroll"><table><thead><tr><th>打球速度</th><th>時速kmになおすと</th><th>打球の数</th><th>ヒットになった割合</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def inning_table():
    rows = ""
    for p in (0.2, AVG, 0.275, 0.3, 0.333, 0.4):
        a, b, c = exact_inning(p, go2=False), exact_inning(p), exact_inning(p, mix=True)
        lab = f"{avg3(p)}" + ("（日本のプロ野球2025年の平均）" if p == AVG else "")
        rows += (f"<tr><td><b>{lab}</b></td><td>{p ** 3 * 100:.1f}％</td><td>{a[0]:.3f}点</td><td><b>{b[0]:.3f}点</b></td><td>{(1 - b[1]) * 100:.1f}％</td>"
                 f"<td>{c[0]:.3f}点</td><td>{c[0] * 9:.2f}点</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>打率</th><th>3人続けて<br>ヒットの確率</th><th>1回の平均得点<br>（全部シングル・1つずつ進む）</th>'
            '<th>1回の平均得点<br>（全部シングル・二塁から帰る）</th><th>その時、1回に<br>1点以上入る確率</th><th>1回の平均得点<br>（長打もまじる）</th><th>9回分</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def char_table():
    rows = ""
    for i, c in enumerate(CHARS):
        s = contact(dy=-1, timing=-c["late"], ch=c)
        rows += (f"<tr><td><b>{i + 1}番 {c['n']}</b><br>{c['t']}</td><td>{'右' if c['hand'] > 0 else '左'}</td><td>時速{c['mph'] * MPH * 3.6:.0f}km</td>"
                 f"<td>{c['att']:+d}°</td><td>秒速{c['fps'] * FT:.1f}m</td><td>{s['ang']:.0f}°・時速{kmh(s['v']):.0f}km</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>選手（オリジナル）</th><th>打ち方</th><th>バットの速さ</th><th>ふり上げる角度</th><th>走る速さ</th>'
            '<th>しんで、中心より1cm下を<br>たたいた時の打球（ストレート）</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def const_table():
    rows = [
        ("塁と塁のあいだ", f"{K['BASE']:.3f}m", "規則（90フィート）"),
        ("投手板から本塁まで", f"{K['PD']:.2f}m", "規則（60フィート6インチ）"),
        ("本塁のはば", f"{K['PLW'] * 200:.1f}cm", "規則（17インチ）"),
        ("ボール", f"重さ{K['M'] * 1000:.1f}g・直径{K['R'] * 200:.2f}cm", "規則の5〜5¼オンス・周囲9〜9¼インチのまん中"),
        ("両翼・中堅", f"{K['FL']:.1f}m・{K['FC']:.1f}m", "規則でのぞましいとされる広さ（320フィート・400フィート）"),
        ("空気の抵抗（抗力係数）", f"{K['CD']}", "研究者がホームランの実測に合わせた値"),
        ("しんでの衝突効率", f"{K['EA']}", "加工していない木のバットの実測"),
        ("走る速さ（ふつう）", f"秒速{K['RSPD']:.2f}m", f"大リーグの計測の平均（{FPS_AVG}フィート毎秒）"),
        ("走る速さ（速い・おそい）", f"秒速{FPS_FAST * FT:.2f}m・{FPS_SLOW * FT:.2f}m", f"同じ計測で「とても速い」{FPS_FAST}・「おそい」{FPS_SLOW}フィート毎秒とされる値"),
        ("平均の打率（実験のはじめの値）", avg3(AVG), f"日本のプロ野球2025年の公式記録（12チームの安打{N_H:,}÷打数{N_AB:,}）"),
        ("ヒットの種類の割合", f"単打{MIX[0] * 100:.1f}％・二塁打{MIX[1] * 100:.1f}％・三塁打{MIX[2] * 100:.1f}％・本塁打{MIX[3] * 100:.1f}％", "同じ記録から計算"),
        ("バットの太さ・回る半径", f"直径{K['RBAT'] * 200:.2f}cm・{K['RSW'] * 100:.0f}cm", "設定（めやす）。「ホームランのしくみ」と同じ"),
        ("しんからずれた時のへり方", f"1cmずれるごとに 衝突効率 −{K['EAK']}×(ずれcm)²", "設定（めやす）"),
        ("守る人", f"動き出すまで{K['FREACT']}秒・フライを追う速さ毎秒{K['FSPD']:.0f}m・ゴロへ動く内野手 毎秒{K['GSPD']}m・手のとどく長さ{K['FARM']:.0f}m（ゴロは{K['GARM']}m）", "設定（めやす）"),
        ("送球", f"とってから投げるまで{K['XFER']}秒・速さ毎秒{K['THROW']:.0f}m", "設定（めやす）"),
        ("走り出すまで", f"打った人{K['RDELAY']}秒・塁にいる人{K['RLEAD_T']}秒（リード{K['LEAD']:.0f}m）", "設定（めやす）"),
        ("地面でのボール", f"落ちた時に残る速さ {K['GB0']}−{K['GB1']}×sin(落ちる角度)・毎秒{K['GDEC']}m/s²ずつおそくなる", "設定（めやす）"),
        ("球の速さ", "・".join(f"{p['n']} 時速{p['kmh']}km" for p in PITCH), "設定（めやす）"),
    ]
    body = "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return ('<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>使った数字</th><th>出どころ</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>')


FAQ = [
    ("ミートカーソルは、どうやって動かしますか？",
     "下の「ミートまど」を指でさわったまま動かすと、ミートカーソル（バットのしん）が動きます。球が来たら、指をはなすとスイングです。"
     "パソコンでは、マウスを動かしてカーソルを合わせ、クリックでスイングします。矢印キーとスペースキーでもあそべます。"),
    ("どこに当てると、ヒットになりやすいですか？",
     f"ボールの中心より少し下（1〜2cmくらい）を、バットのしんでたたくと、10〜20°くらいの低いライナーになり、ヒットになりやすくなります。"
     f"アメリカのプロ野球の2025年の計測では、角度{LA_PEAK[0]}〜{LA_PEAK[0] + 4}°の打球の{LA_PEAK[1] / LA_PEAK[2] * 100:.0f}％がヒットになっていました。"
     f"ゴロ（10°より下）は{pct(SV_CLS['g'])}、高いフライ（25〜50°）は{pct(SV_CLS['f'])}でした。"),
    ("打率3割の打者が続くと、1回に何点入りますか？",
     f"このページの計算（ヒットは全部シングル、二塁ランナーはシングルで帰る、という決まり）では、1回の平均は約{E_300[0]:.2f}点、1点以上入る確率は約{(1 - E_300[1]) * 100:.0f}％です。"
     f"3人続けてヒットを打つ確率は 0.3×0.3×0.3＝2.7％しかありません。点は、ヒットが同じ回に集まった時にだけ入ります。"),
    ("打率とは何ですか？ ふつうは何割くらいですか？",
     f"打率は「ヒットの数÷打数」です。10回打って3回ヒットなら3割（.300）です。"
     f"日本のプロ野球の2025年の公式記録を12チーム合わせると、安打{N_H:,}本÷打数{N_AB:,}＝{avg3(AVG)}（約{AVG * 10:.1f}割）でした。プロでも、4回に1回くらいしかヒットになりません。"),
    ("塁と塁のあいだは何メートルですか？",
     f"野球の規則では90フィート（{K['BASE']:.3f}m）です。ピッチャーの板から本塁までは60フィート6インチ（{K['PD']:.2f}m）です。"
     f"このページでは、ふつうの速さの選手（秒速{K['RSPD']:.2f}m）が、打ってから一塁に着くまでを{T_FIRST:.2f}秒としています（走り出すまでの{K['RDELAY']}秒は設定）。"),
    ("「ホームランのしくみ 打撃シミュレーター」とは、何がちがいますか？",
     "「ホームランのしくみ」は、1本の打球が空気の中をどう飛ぶか（いちばん飛ぶ角度、回転、バレルゾーン）を調べるページです。"
     "このページは、ミートカーソルを自分で合わせて打ち、守備の間をぬいてランナーを進め、点を取る試合のページです。飛距離よりも「ヒットになるか」「つながるか」を見ます。"),
    ("実在の選手やチームは出てきますか？",
     "出てきません。選手は、このページだけのオリジナルの9人です（はじめの4人は「ホームランのしくみ」と同じ選手）。名前も数字も創作です。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "塁間などの大きさは規則どおり、打球は重力と空気の抵抗で計算しています。いっぽう、守る人の動き、送球、ランナーの走り方は、このページで決めた単純な決まりです。"
     "ダブルプレー、エラー、盗塁、バントはありません。本物の試合の点の入り方とは同じになりません。めやすとして楽しんでください。"),
]
REL = [("yakyu-homerun", "⚾", "ホームランのしくみ 打撃シミュレーター"), ("yakyu-kyusoku", "⚾", "球速→反応時間シミュレーター"),
       ("hansha-shinkei", "⚡", "反射神経テスト"), ("kakuritsu-keisan", "🎲", "確率の計算シミュレーター"),
       ("zenkoku-yuushou", "🏆", "全国大会で優勝するには何勝？"), ("curling-game", "🥌", "カーリング ゲーム")]

QUIZ = [
    ("問1　打率3割（.300）の打者が3人続けてヒットを打つ確率は、何％？",
     "<b>2.7％</b>。0.3×0.3×0.3＝0.027 です。3割バッターでも、3人続くことはめったにありません。"),
    ("問2　ライナー、ゴロ、高いフライ。いちばんヒットになりやすいのは？",
     f"<b>ライナー</b>。アメリカのプロ野球の2025年の計測では、ライナー（10°以上25°未満）は{pct(SV_CLS['l'])}、ゴロは{pct(SV_CLS['g'])}、フライ（25〜50°）は{pct(SV_CLS['f'])}がヒットでした。"),
    ("問3　右打ちの選手が、ふるのが早すぎた。打球はどちらに飛ぶ？",
     "<b>レフト方向</b>（引っぱり方向）。バットが回りすぎた向きで当たるからです。"),
    ("問4　1試合で9本のヒットを打った。「毎回1本ずつ」と「3つの回に3本ずつ」、点が入りやすいのは？",
     "<b>3つの回に3本ずつ</b>。シングルヒットだけなら、1回に1本ずつでは1点も入りません。同じ回に3本集まると、点が入ります。これが「つながり」です。"),
    (f"問5　塁と塁のあいだ{K['BASE']:.2f}mを、秒速{K['RSPD']:.2f}mで走ると何秒？",
     f"<b>約{K['BASE'] / K['RSPD']:.2f}秒</b>（{K['BASE']:.2f}÷{K['RSPD']:.2f}）。このページでは、走り出すまでの{K['RDELAY']}秒を足して、一塁まで{T_FIRST:.2f}秒としています。"),
]

ARTICLE = f"""
<h2>このシミュレーターのしくみ・あそび方</h2>
<ol>
<li>「⚾ プレイボール」をおすと、試合が始まります。ピッチャーが投げた球は、下の<b>ミートまど</b>（キャッチャーの後ろから見た図）で、だんだん大きくなって近づいてきます。</li>
<li>ミートまどを<b>指でさわったまま動かす</b>と、ミートカーソル（バットのしん）が動きます。球が来る所にカーソルを合わせ、<b>黄色い輪がボールと重なった時に指をはなす</b>とスイングです（パソコンはマウスを動かしてクリック。矢印キーとスペースキーでもOK）。</li>
<li>バットのしんが、ボールの中心より<b>少し下</b>ならライナーやフライ、<b>上</b>ならゴロになります。左右にずれると、当たりが弱くなります。早くふると引っぱり方向、おそいと流し方向に飛びます。</li>
<li>打球が守る人の間に落ちれば<b>ヒット</b>。ランナーが進みます。3アウトでチェンジ。決めた回数（1回・3回・5回）で、何点取れるかをためします。</li>
<li>白い点線のわく（ストライクゾーン）の外に来た球は、ふらなければ「ボール」です。ボール4つで一塁に進めます。</li>
<li>「🤖 おてほん」にチェックを入れると、コンピューターが自動で打ちます。まず見てみたい時に使ってください。</li>
</ol>
<p>球はとても速いので、ミートまどではスロー（「やさしい」は本当の{LV[0]['slow']}倍の時間）で見せています。また、ボールとバットを本物より大きくかいています（「やさしい」は{LV[0]['mag']}倍）。カーソルのずれは、この倍率で割って、本当のセンチメートルになおしてから計算しています。打ったあとに出る「ずれ」の数字は、本当の長さ・本当の時間です。</p>
<p>動きをへらす設定にしている端末では、打ったあとの動きをはぶいて、打球の線と結果だけを出します。</p>

<h2>「ホームランのしくみ」とのちがい</h2>
<p>シミュラボには、もう1つ野球の打撃のページ <a href="../yakyu-homerun/">ホームランのしくみ 打撃シミュレーター</a> があります。あちらは「1本の打球が、空気の中をどう飛ぶか」を調べるページで、いちばん飛ぶ角度、ボールの回転、バレルゾーンをくわしくあつかっています。</p>
<p>このページの主役は、ホームランではなくヒットです。「どこに当てればヒットになるか」「ヒットが続くと、どのくらい点が入るか」を、試合の形でたしかめます。バットとボールの当たり方の計算は、同じ式を使っています。選手も、はじめの4人は同じです。</p>

<h2>ミートの3つのずれ：上下・左右・タイミング</h2>
<p>バットをボールに当てる時、ずれ方は3つあります。それぞれ、打球の別の所を変えます。</p>
<h3>① 上下のずれ → 打球の角度</h3>
<p>ボールもバットも、切り口は丸い形です。バットのしんがボールの中心より少し下に当たると、ボールは上向きにはじかれます。ライナーのタイプの選手（{LINER['n']}）が、ストライクゾーンのまん中に来たストレートをぴったりのタイミングで打った時の計算です。</p>
{height_table()}
<p>1cmちがうだけで、打球の角度は10°くらい変わります。ヒットになりやすい低いライナー（10〜20°）にするには、この選手の場合、中心より1〜2cmほど下をたたく必要があります。</p>
<h3>② 左右のずれ → 打球の速さ</h3>
<p>バットには、いちばんよくはね返る「しん」があります。しんから先や根元にずれると、はね返りが悪くなって、打球はおそくなります。打球の速さは、次の式であらわせます（研究で使われている式）。</p>
<p><b>打球速度 ＝ 衝突効率 × 球の速さ ＋（1＋衝突効率）× バットの速さ</b></p>
<p>しんでの衝突効率は{K['EA']}（加工していない木のバットを実験で測った値）です。しんからずれた時にどれだけへるかは、このページでは「1cmずれるごとに −{K['EAK']}×(ずれcm)²」という設定（めやす）にしています。</p>
{dx_table()}
<h3>③ タイミングのずれ → 打球の向き</h3>
<p>バットは、打つ人の体を中心に、円をえがくように回ります。早くふると、バットが回りすぎた向きで当たるので引っぱり方向（右打ちならレフト）、おそいと流し方向（右打ちならライト）に飛びます。この選手のバットは、1000分の1秒で約{DEG_BAT_MS:.1f}°回ります。</p>
{timing_table()}
<p>タイミングが1000分の1秒ずれると、打球の向きは約{DEG_DIR_MS:.0f}°変わります。フェア（左右45°まで）に飛ばせるのは、ぴったりの時から前後 約{FAIR_MS / 1000:.3f}秒のあいだだけです。ゲームでは、これをスローにして見せています。</p>

<h2>どんな打球がヒットになる？（本物の統計）</h2>
<p>アメリカのプロ野球では、すべての打球の速さと角度を機械で測っていて、その結果が公開されています。2025年のフェアの打球{SV_TOT[1]:,}本のうち、ヒットになったのは{SV_TOT[0]:,}本（{pct(SV_TOT)}）でした。これを、打球の角度ごとに分けたのが次の表です（公開されている1°ごとの数字を、このページで5°ごとに合計しました）。</p>
{la_table()}
<p>いちばんヒットになりやすいのは、{LA_PEAK[0]}〜{LA_PEAK[0] + 4}°の低いライナーで、{LA_PEAK[1] / LA_PEAK[2] * 100:.1f}％がヒットでした。内野手の頭をこえて、外野手の前に落ちる角度です。それより低いとゴロになって内野手にとられやすく、高く上がると外野手が落ちる所まで走ってまにあいます。</p>
<ul>
<li><b>ゴロ</b>（10°より下）：{SV_CLS['g'][1]:,}本のうち{pct(SV_CLS['g'])}がヒット</li>
<li><b>ライナー</b>（10°以上25°未満）：{SV_CLS['l'][1]:,}本のうち{pct(SV_CLS['l'])}がヒット</li>
<li><b>フライ</b>（25°以上50°以下）：{SV_CLS['f'][1]:,}本のうち{pct(SV_CLS['f'])}がヒット（ホームランをふくむ）</li>
<li><b>ポップフライ</b>（51°以上）：{SV_CLS['p'][1]:,}本のうち{pct(SV_CLS['p'])}がヒット</li>
</ul>
<p>次は、打球の速さごとの表です。</p>
{ev_table()}
<p>時速95マイル（約{95 * MPH * 3.6:.0f}km）以上の速い打球は{pct(SV_HARD)}がヒット、それよりおそい打球は{pct(SV_SOFT)}でした。速い打球ほど、守る人が追いつく前にぬけていきます。上の「実験2」の図では、この本物の数字と、このページの守備の決まりで計算した数字を、ならべて見ることができます。</p>

<h2>ヒットを「つなぐ」と点が入る</h2>
<p>野球は、3アウトになるまでにランナーをホームに帰すゲームです。ヒットが1本出ても、次の人が続かなければ点は入りません。</p>
<p>日本のプロ野球の2025年の公式記録を12チーム合わせると、打率は{avg3(AVG)}でした。この打率の打者が3人続けてヒットを打つ確率は、{AVG:.3f}×{AVG:.3f}×{AVG:.3f}＝{AVG ** 3 * 100:.1f}％しかありません。</p>
<p>では、同じ打率の打者がずっと続くと、1回に平均何点入るでしょう。フォアボールやエラーはなし、という単純な決まりで計算したのが次の表です。「1つずつ進む」は、シングルヒットでランナーが1つだけ進む決まり。「二塁から帰る」は、二塁と三塁のランナーがシングルヒットでホームに帰る決まりです。「長打もまじる」は、ヒットの種類を2025年の割合（単打{MIX[0] * 100:.1f}％・二塁打{MIX[1] * 100:.1f}％・三塁打{MIX[2] * 100:.1f}％・本塁打{MIX[3] * 100:.1f}％）にした場合です。</p>
{inning_table()}
<p>打率が{avg3(AVG)}から.300に上がると、打率は約{(0.3 / AVG - 1) * 100:.0f}％ふえただけなのに、1回の平均得点（全部シングル・二塁から帰る）は{E_S2[0]:.3f}点から{E_300[0]:.3f}点へ、約{E_300[0] / E_S2[0]:.1f}倍になります。点は「ヒットが同じ回に集まる確率」で決まるので、打率が少し上がるだけで、大きくふえるのです。</p>
<p>ためしに考えてみましょう。1試合に9本のシングルヒットを打ったとします。毎回1本ずつなら、1点も入りません。3つの回に3本ずつ集まれば、「二塁から帰る」決まりで3点入ります。同じ9本でも、つながり方で点はまったくちがいます。</p>
<p>なお、2025年の本物の記録では、1チームの1試合あたりの得点は{RPG:.2f}点（12チームの得点{N_R:,}÷{N_G:,}試合）でした。表の「長打もまじる・9回分」の{E_REAL[0] * 9:.2f}点とくらべると、本物のほうが多くなっています。本物の試合には、フォアボール、エラー、盗塁、犠牲フライなどがあり、ランナーももっとうまく走るからです。</p>

<h2>守備とランナーの決まり（このページの設定）</h2>
<ul>
<li>守る人は9人。打球が飛んだら、{K['FREACT']}秒後に動き出します。打球が高さ{K['FJUMP']}mより下にある時に、手のとどく所（{K['FARM']:.0f}m）まで走ってまにあえば、とれます。</li>
<li>打球角度が{K['GANG']}°以上の打球を、地面に落ちる前にとれば<b>アウト</b>（ライナー・フライ）。</li>
<li>ゴロや、落ちた打球をひろった時は、一塁に投げます。ボールが打った人より先に一塁に着けば<b>アウト</b>、まにあわなければ<b>ヒット</b>です。</li>
<li>ヒットの時、打った人とランナーは「ボールが塁にとどく{K['MARGIN']}秒前までに着ける」と分かっている時だけ、次の塁をねらいます。ランナーが塁の間でアウトになることはありません。</li>
<li>外野フライで、三塁ランナーが送球より先にホームに着ける時は、<b>犠牲フライ</b>で1点入ります（2アウトの時はのぞく）。</li>
<li>フェンスをこえれば<b>ホームラン</b>。ファウルはストライク（2ストライクの後は数えない）。</li>
</ul>
<p>どれも、ゲームにするための単純な決まりです。本物の選手の動きを表したものではありません。</p>

<h2>学校の学習とのつながり</h2>
<ul>
<li><b>小学5年「割合」・小学6年「場合の数」</b>：打率は「ヒットの数÷打数」。{avg3(AVG)}は、1000回のうち約{AVG * 1000:.0f}回という意味です。</li>
<li><b>中学2年「確率」</b>：3人続けてヒットを打つ確率は、打率を3回かけた数です。1回1回の結果がほかに関係しない時、確率はかけ算で求められます。</li>
<li><b>中学3年「標本調査」・高校数学「期待値」</b>：実験1の「1万回ためす」は、乱数を使った標本調査です。回数をふやすほど、平均は表の計算の値（期待値）に近づきます。ためす回数が少ないと、ばらつきます。</li>
<li><b>中学3年「運動とエネルギー」</b>：速さ＝きょり÷時間。塁間{K['BASE']:.2f}mを秒速{K['RSPD']:.2f}mで走ると約{K['BASE'] / K['RSPD']:.2f}秒です。</li>
</ul>

<h2>オリジナルの選手たち</h2>
<p>打順は1番から9番まで。名前も数字も、このページの創作です。バットの速さ、ふり上げる角度、走る速さがちがいます。</p>
{char_table()}
<p>走る速さは、大リーグの計測で平均とされる{FPS_AVG}フィート毎秒（秒速{FPS_AVG * FT:.2f}m）をふつうの選手に、「とても速い」とされる{FPS_FAST}フィート毎秒を{CHARS[1]['n']}に、「おそい」とされる{FPS_SLOW}フィート毎秒を{CHARS[5]['n']}に使いました。「ふり遅れ気味」の{CHARS[4]['n']}は、同じタイミングでふっても、バットが出てくるのが{CHARS[4]['late'] / 1000:.3f}秒おそい設定です。</p>

<h2>使った数字</h2>
{const_table()}

<h2>たしかめクイズ</h2>
<div class="ht-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること（めやす）</h2>
<ul>
<li>打球は、重力と空気の抵抗だけで計算しています。ボールの回転でうき上がる力や、横に曲がる力は入れていません（くわしくは「ホームランのしくみ」のページ）。風もありません。</li>
<li>地面に落ちた打球は、まっすぐ転がって、だんだんおそくなるとしています。本当のバウンドは計算していません。</li>
<li>バットとボールの当たり方は、「丸いバットと丸いボールがぶつかる」という単純な計算です。しんからずれた時のへり方は、このページの設定です。</li>
<li>守る人は、どこに飛ぶかを前もって読んだり、守る位置を変えたりしません。送球はいつも同じ速さで、それることもありません。</li>
<li>ダブルプレー、エラー、盗塁、バント、デッドボールはありません。相手の攻げきもありません。</li>
<li>ピッチャーの球の速さ・曲がり方・コースは、このページの設定です。カーブなどの「曲がり」は、ミートまどでの見え方だけで、打球の計算には、とどいた場所と速さだけを使っています。</li>
<li>実験2の「このページの守備で計算した割合」は、打球の向きを左右に13通り変えて、何通りがヒットになるかを数えたものです。本物の統計とは、守備の決まりがちがうので、数字は合いません。形（どの角度が高いか）をくらべてください。</li>
<li>実験1は、打率が同じ打者がずっと続くとした計算です。フォアボールなどはありません。</li>
</ul>

<h2>まとめ：ヒットは「低いライナー」、点は「つながり」</h2>
<p>ヒットになりやすいのは、10〜20°くらいの低くて速いライナーです。そのためには、バットのしんで、ボールの中心より少し下（1〜2cm）を、ちょうどよいタイミングでたたきます。そして点は、ヒットが同じ回に続いた時に入ります。打率が少し上がるだけで、つながる確率は大きく上がります。上のゲームと実験で、たしかめてみてください。</p>
"""

REFS = [
    "Major League Baseball “Official Baseball Rules 2024 Edition” https://www.baseball.ca/uploads/files/2024%20Rules/2024%20MLB%20Official%20Rules%20-%20EN.pdf （規則2.01：内野は90フィート四方、本塁からフェンスまで250フィート以上、両翼320フィート以上・中堅400フィート以上がのぞましい。規則2.02：本塁のはば17インチ。規則2.04：投手板から本塁まで60フィート6インチ。規則3.01：ボールは重さ5〜5¼オンス・周囲9〜9¼インチ）。日本の「公認野球規則」（日本プロフェッショナル野球組織・全日本野球協会 編）は、この規則をもとに作られています。メートルやグラムの数字は、このページで換算しました。",
    "Baseball Rules Academy “2.01 Layout of the Field” https://baseballrulesacademy.com/?p=5209 （規則2.01の本文：“The infield shall be a 90-foot square.”）",
    "Baseball Savant “Statcast Hit Probability”（2025年・打球角度ごと） https://baseballsavant.mlb.com/statcast_hit_probability?type=la&year=2025 （打球角度1°ごとの打球の数とヒットの数。2026年12月17日に見た数字を、このページで5°ごと・種類ごとに合計しました）",
    "Baseball Savant “Statcast Hit Probability”（2025年・打球速度ごと） https://baseballsavant.mlb.com/statcast_hit_probability?type=ev&year=2025 （打球速度1マイルごとの打球の数とヒットの数。同じ日に見た数字を、5マイルごとに合計しました）",
    "MLB “Launch Angle (LA) | Glossary” https://www.mlb.com/glossary/statcast/launch-angle （ゴロ：10°より下、ライナー：10〜25°、フライ：25〜50°、ポップフライ：50°より上。このページの合計では、25°ちょうどはフライ、50°ちょうどはフライに入れました）",
    "MLB “Sprint Speed (SS) | Glossary” https://www.mlb.com/glossary/statcast/sprint-speed ／ Baseball Savant “Sprint Speed Leaderboard” https://baseballsavant.mlb.com/leaderboard/sprint_speed （走る速さ：大リーグの平均は27フィート毎秒。およそ23フィート毎秒がおそい選手、30フィート毎秒がとても速い選手）",
    "日本野球機構（NPB）「2025年度 セントラル・リーグ チーム打撃成績」 https://npb.jp/bis/2025/stats/tmb_c.html ／「2025年度 パシフィック・リーグ チーム打撃成績」 https://npb.jp/bis/2025/stats/tmb_p.html （各チームの打数・安打・二塁打・三塁打・本塁打・得点。このページで12チーム分を合計して、打率・ヒットの種類の割合・1試合あたりの得点を計算しました。チームごとの数字はページにのせていません）",
    "Kagan, D. & Nathan, A. M. (2017) “Statcast and the Baseball Trajectory Calculator”, The Physics Teacher 55: 134–136 https://physics.csuchico.edu/baseball/Pubs/Statcast.pdf （空気の抵抗の式。実際のホームランに合う値として 抗力係数0.326）",
    "Nathan, A. M., Smith, L. V., Faber, W. L. & Russell, D. A. (2011) “Corked bats, juiced balls, and humidors: The physics of cheating in baseball”, American Journal of Physics 79: 575–580 https://arxiv.org/abs/1009.2549 （打球速度＝衝突効率×球の速さ＋(1＋衝突効率)×バットの速さ。加工していない木のバットの衝突効率0.214。ふつうの球の速さ90マイル・バットの速さ70マイル）",
    "FanGraphs Sabermetrics Library “GB%, LD%, FB%” https://library.fangraphs.com/offense/batted-ball/ （別の年・別の分け方の数字。2014年の打率は ゴロ.239・ライナー.685・フライ.207。ライナーがいちばんヒットになりやすいことは同じです）",
    "守る人の位置と動き、送球、ランナーの走り方、しんからずれた時の当たりの弱まり方、地面での転がり方、球の速さとコース、選手のタイプ、スローの倍率、ミートまどの拡大率は、このページで決めた設定（めやす）です。選手の名前とすがたは、このページだけの創作で、実在の人物・団体・商品とは関係ありません。",
]

STAGE = r"""
<style>
.panel h2.ht-h{margin:24px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.ht-h:first-child{margin-top:0}
#htWrap{border-radius:14px;overflow:hidden;border:1px solid #0f172a;background:#0b1220}
#htMain{display:block;width:100%;aspect-ratio:16/9}
#htPad{display:block;width:100%;aspect-ratio:16/6.6;touch-action:none;cursor:crosshair;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent;border-top:2px solid #334155}
.ht-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.ht-stat{font-size:13.5px;font-weight:800;color:#1e3a8a;background:#eff6ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.7}
.ht-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.ht-ctrl .btn{width:auto;padding:11px 16px;min-height:48px;touch-action:manipulation}
.ht-ctrl .btn.big{flex:1 1 220px;font-size:17px;min-height:56px}
.ht-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.ht-chips button,.ht-chips label{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px;display:inline-flex;align-items:center;gap:6px;text-align:left}
.ht-chips button.on{background:#eff6ff;border-color:#2563eb;color:#1e3a8a}
.ht-chips label input{accent-color:#2563eb;width:16px;height:16px;margin:0}
.ht-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;align-self:center}
.ht-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:4px}
.ht-sum div{background:#eff6ff;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.ht-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.ht-sum b{display:block;font-size:18px;color:#1e3a8a;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.ht-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.ht-note{font-size:13.5px;color:var(--ink);background:#eff6ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7;overflow-wrap:anywhere}
.ht-out{font-size:13.5px;color:var(--ink);background:#f8fafc;border:1px solid var(--line);border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.75;overflow-wrap:anywhere}
.ht-out b{color:#1e3a8a}
.ht-line{display:flex;flex-wrap:wrap;gap:4px;margin:10px 0 0;font-variant-numeric:tabular-nums}
.ht-line span{min-width:38px;text-align:center;border:1px solid var(--line);border-radius:8px;padding:4px 6px;font-size:12px;color:var(--ink-2);background:#fff}
.ht-line span b{display:block;font-size:16px;color:var(--ink)}
.ht-line span.cur{border-color:#2563eb;background:#eff6ff}.ht-line span.tot{background:#1e3a8a;border-color:#1e3a8a;color:#dbeafe}.ht-line span.tot b{color:#fff}
.ht-sl{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px 18px;margin-top:8px}
.ht-sl div{min-width:0}
.ht-sl label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:13px}
.ht-sl label b{font-size:13.5px;color:#1d4ed8;font-variant-numeric:tabular-nums;text-align:right;overflow-wrap:anywhere}
.ht-sl input[type=range]{width:100%;height:32px;accent-color:#2563eb}
.ht-cv{display:block;width:100%;aspect-ratio:16/9;border-radius:14px;background:#0b1220;margin-top:10px}
.ht-two{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.ht-leg{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:12.5px;color:var(--ink-2);margin:8px 0 0}
.ht-leg i{display:inline-block;width:22px;height:0;border-top:3px solid #facc15;vertical-align:middle;margin-right:5px}
.ht-leg i.rl{border-top:10px solid #60a5fa}.ht-leg i.g0{border-top:10px solid #1e293b}.ht-leg i.g1{border-top:10px solid #f97316}
.ht-p{font-size:13.5px;color:var(--ink-2);margin:6px 0 0;line-height:1.75}
.ht-smp{list-style:none;margin:8px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:4px 10px;font-size:13px}
.ht-smp li{display:flex;justify-content:space-between;gap:8px;border-bottom:1px dashed var(--line);padding:3px 2px;min-width:0}
.ht-smp li span{letter-spacing:.08em;overflow-wrap:anywhere;min-width:0}.ht-smp li b{white-space:nowrap;color:#1e3a8a}.ht-smp li b.z{color:var(--ink-3);font-weight:600}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:560px}
.ht-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.ht-quiz summary{cursor:pointer;font-weight:700}
.ht-quiz p{margin:8px 0 2px}
@media (min-width:900px){#htWrap{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr)}#htMain{aspect-ratio:auto;height:440px}#htPad{aspect-ratio:auto;height:440px;border-top:0;border-left:2px solid #334155}}
@media (max-width:760px){.ht-sum{grid-template-columns:repeat(2,minmax(0,1fr))}.ht-two{grid-template-columns:1fr}}
@media (max-width:640px){#htMain{aspect-ratio:6/5}#htPad{aspect-ratio:4/3.3}.ht-cv{aspect-ratio:4/3.3}.ht-sl{grid-template-columns:1fr}.ht-ctrl .btn{padding:11px 13px}.ht-sum b{font-size:16px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="ht-h">① ミートを当てて、ヒットをつなぐ</h2>
    <div id="htWrap">
      <canvas id="htMain" aria-label="上から見た球場。守る人、ランナー、打球、スコアが見えます"></canvas>
      <canvas id="htPad" aria-label="ミートまど。キャッチャーの後ろから見た図です。指でさわったまま動かすとミートカーソルが動き、はなすとスイングします"></canvas>
    </div>
    <p class="ht-hint">👆 下の<b>ミートまど</b>を指でさわったまま動かして、カーソルを球に合わせます。<b>黄色い輪がボールと重なった時に指をはなす</b>とスイング（パソコンはマウスで合わせてクリック。矢印キー＋スペースキーでもOK）。</p>
    <div class="ht-ctrl">
      <button class="btn btn-primary big" id="htAct" type="button">⚾ プレイボール</button>
      <button class="btn btn-ghost" id="htStop" type="button">試合をやめる</button>
    </div>
    <p class="ht-stat" id="htStat"></p>
    <div class="ht-chips" id="htLv"><span class="ht-lab">むずかしさ</span></div>
    <div class="ht-chips" id="htInnSel"><span class="ht-lab">回数</span></div>
    <div class="ht-chips">
      <span class="ht-lab">設定</span>
      <label><input type="checkbox" id="oAuto">🤖 おてほん（自動で打つ）</label>
      <label><input type="checkbox" id="oMark" checked>コースの予告を出す</label>
      <label><input type="checkbox" id="oRing" checked>タイミングの輪を出す</label>
      <label><input type="checkbox" id="oSound">🔈 音を出す</label>
    </div>

    <h2 class="ht-h">② 今の打球</h2>
    <div class="ht-sum">
      <div><span>結果</span><b id="rRes">—</b><small id="rResS">まだ打っていません</small></div>
      <div><span>打球速度</span><b id="rV">—</b><small id="rVS">打った直後</small></div>
      <div><span>打球角度</span><b id="rAng">—</b><small id="rAngS">地面からの角度</small></div>
      <div><span>ミートのずれ</span><b id="rOff">—</b><small id="rOffS">上下・左右・タイミング</small></div>
    </div>

    <h2 class="ht-h">③ 試合の記録</h2>
    <div class="ht-line" id="htLine"></div>
    <div class="ht-sum" style="margin-top:8px">
      <div><span>得点</span><b id="gRuns">0点</b><small id="gBest">ベスト —</small></div>
      <div><span>打率</span><b id="gAvg">—</b><small id="gAvgS">0打数0安打</small></div>
      <div><span>残塁</span><b id="gLob">0人</b><small>帰せなかったランナー</small></div>
      <div><span>つながり</span><b id="gStreak">0本</b><small>続けて打ったヒット（最長）</small></div>
    </div>
    <p class="ht-note" id="htNote">「⚾ プレイボール」をおすと始まります。はじめは「🤖 おてほん」で見てみるのもおすすめです。</p>

    <h2 class="ht-h">④ 実験1：打率とつながりやすさ</h2>
    <p class="ht-p">同じ打率の打者がずっと続くとして、1回（3アウトまで）を乱数で1万回ためします。打率を変えると、1回に入る点はどう変わるでしょう。</p>
    <div class="ht-sl">
      <div><label for="aAvg"><span>🎯 打率</span><b id="vAvg"></b></label><input type="range" id="aAvg" min="150" max="450" step="1" value="244"></div>
    </div>
    <div class="ht-chips" id="htMix"><span class="ht-lab">ヒットの種類</span></div>
    <div class="ht-chips" id="htRun"><span class="ht-lab">ランナー</span></div>
    <div class="ht-ctrl"><button class="btn btn-ghost" id="htSim" type="button">🎲 1万回ためす</button></div>
    <p class="ht-out" id="htSimOut"></p>
    <div class="ht-two">
      <canvas class="ht-cv" id="htBars" aria-label="1回に入った点の分布。0点、1点、2点、3点、4点、5点以上の割合の棒グラフ"></canvas>
      <canvas class="ht-cv" id="htCurve" aria-label="横が打率、たてが1回の平均得点のグラフ"></canvas>
    </div>
    <div class="ht-leg"><span><i></i>計算で出した平均得点</span><span>●乱数でためした結果</span><span>たての点線：日本のプロ野球2025年の平均の打率</span></div>
    <p class="ht-p">はじめの12回分のようす（①シングル ②ツーベース ③スリーベース Ⓗホームラン ×アウト）</p>
    <ul class="ht-smp" id="htSmp"></ul>

    <h2 class="ht-h">⑤ 実験2：打球の角度・速さと、ヒットになりやすさ</h2>
    <p class="ht-p">打球の速さと角度を決めると、このページの守備の決まりで、ヒットになる割合を計算します（向きを左右に13通り変えて数えます）。本物の統計（青い棒）とくらべてみましょう。</p>
    <div class="ht-sl">
      <div><label for="eV"><span>💨 打球速度</span><b id="vV"></b></label><input type="range" id="eV" min="60" max="190" step="1" value="143"></div>
      <div><label for="eA"><span>📐 打球角度</span><b id="vA"></b></label><input type="range" id="eA" min="-20" max="60" step="1" value="14"></div>
      <div><label for="eD"><span>🧭 左右の向き</span><b id="vD"></b></label><input type="range" id="eD" min="-45" max="45" step="1" value="-20"></div>
    </div>
    <p class="ht-out" id="htExOut"></p>
    <div class="ht-ctrl"><button class="btn btn-ghost" id="htExGo" type="button">🚀 この打球を球場に飛ばす</button></div>
    <canvas class="ht-cv" id="htAng" aria-label="横が打球角度、たてがヒットになる割合のグラフ。青い棒が本物の統計、黄色い線がこのページの守備での計算"></canvas>
    <div class="ht-leg"><span><i class="rl"></i>本物の統計（2025年・すべての速さの打球）</span><span><i></i>このページの守備での計算（上で決めた速さ）</span></div>
    <canvas class="ht-cv" id="htHeat" aria-label="横が打球速度、たてが打球角度の図。色がこいオレンジほど、このページの守備でヒットになりやすい"></canvas>
    <div class="ht-leg"><span><i class="g0"></i>ヒットになりにくい</span><span><i class="g1"></i>ヒットになりやすい</span><span>○ゲームで打ったヒット　×アウト　◆上で決めた打球</span></div>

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
  const K = __K__, CHS = __CHS__, PT = __PT__, FLD = __FLD__, SV = __SV__, MIX = __MIX__, LV = __LV__;
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t;
  const rad = d => d * Math.PI / 180, deg = r => r * 180 / Math.PI, sm = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const G = K.G, Q = Math.PI / 4, MPH = 0.44704, FT = 0.3048, LIM = K.R + K.RBAT, B1 = K.BASE / Math.SQRT2;
  const KD = K.RHO * Math.PI * K.R * K.R * K.CD / (2 * K.M);
  const BP = [[0, 0], [B1, B1], [0, 2 * B1], [-B1, B1], [0, 0], [0, K.PD]];   // 0本塁 1〜3塁 4本塁 5投手
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const gauss = r => { let u = 0; for (let i = 0; i < 6; i++) u += r(); return (u - 3) * Math.SQRT2; };
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  let RM = !!(MQ && MQ.matches);
  if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { RM = e.matches; });
  const pc = n => { let c = 0; while (n) { c += n & 1; n >>= 1; } return c; };
  const a3 = x => x.toFixed(3).replace(/^0\./, '.');

  // ---------- 投球・ミート・打球 ----------
  const fenceR = phi => K.FL + (K.FC - K.FL) * Math.cos(2 * Math.min(Math.abs(phi), Q));
  function pitchInfo(pt, zt) { const v0 = pt.kmh / 3.6, D = K.PD - K.PEXT - K.CY, T = (Math.exp(KD * D) - 1) / (KD * v0), vp = v0 * Math.exp(-KD * D), vz = (zt - K.PREL + G * T * T / 2) / T - G * T; return { T, vp, desc: deg(Math.atan2(-vz, vp)) }; }
  // dx：しんが左右に何cmずれたか。dy：しんがボールの中心より何cm上か（−で下）。timing：ms（−で早い）
  function contactCalc(o) {
    const ch = o.ch || CHS[2], pt = o.pt || PT[0], zt = o.zt == null ? K.ZMID : o.zt, P = pitchInfo(pt, zt), dx = o.dx || 0, dy = o.dy || 0, tm = (o.timing || 0) + ch.late;
    const beta = -deg(ch.mph * MPH / K.RSW * tm / 1000), E = -dy / 100;
    if (Math.abs(beta) > K.BMAX) return { ok: false, why: tm < 0 ? 'early' : 'late' };
    if (Math.abs(E) >= LIM * 0.98 || Math.abs(dx) > K.DXMAX) return { ok: false, why: 'off' };
    const ea = K.EA - K.EAK * dx * dx, b = rad(beta), psi = Math.asin(E / LIM), al = rad(ch.att), de = rad(P.desc), vb = ch.mph * MPH;
    const nh = [-Math.sin(b), Math.cos(b)], n = [Math.cos(psi) * nh[0], Math.cos(psi) * nh[1], Math.sin(psi)];
    const vbat = [vb * Math.cos(al) * nh[0], vb * Math.cos(al) * nh[1], vb * Math.sin(al)], vball = [0, -P.vp * Math.cos(de), -P.vp * Math.sin(de)];
    const dot = (a, c) => a[0] * c[0] + a[1] * c[1] + a[2] * c[2];
    const pn = -dot(vball, n), bn = dot(vbat, n), on = ea * pn + (1 + ea) * bn;
    if (pn + bn <= 0 || on <= 0) return { ok: false, why: 'tip' };
    const u = [0, 1, 2].map(i => vball[i] - vbat[i]), un = dot(u, n), ut = u.map((x, i) => x - un * n[i]);
    const vo = [0, 1, 2].map(i => on * n[i] + vball[i] + pn * n[i] - (2 / 7) * ut[i]);
    if (ch.hand < 0) vo[0] = -vo[0];
    const v = Math.hypot(vo[0], vo[1], vo[2]);
    return { ok: true, v, ang: deg(Math.asin(vo[2] / v)), dir: deg(Math.atan2(vo[0], vo[1])), beta, ea, zt };
  }
  // 重力＋空気の抵抗。地面に落ちたあとは、まっすぐ転がっておそくなる（設定）
  function flight(v, ang, dir, h0, dt) {
    dt = dt || 0.004; const e = rad(ang), d = rad(dir);
    let x = 0, y = K.CY, z = h0 == null ? K.ZMID : h0, vx = v * Math.cos(e) * Math.sin(d), vy = v * Math.cos(e) * Math.cos(d), vz = v * Math.sin(e), t = 0, apex = z, hr = false, wall = false, past = false;
    const pts = [[0, x, y, z]];
    while (t < 14) {
      const k = KD * Math.hypot(vx, vy, vz), mx = vx - k * vx * dt / 2, my = vy - k * vy * dt / 2, mz = vz + (-G - k * vz) * dt / 2, k2 = KD * Math.hypot(mx, my, mz);
      const px = x, py = y, pz = z; x += mx * dt; y += my * dt; z += mz * dt; vx -= k2 * mx * dt; vy -= k2 * my * dt; vz += (-G - k2 * mz) * dt; t += dt;
      if (z > apex) apex = z;
      if (!past && y > 0) { const ph = Math.atan2(x, y), r = Math.hypot(x, y), rf = fenceR(ph); if (Math.abs(ph) <= Q && r >= rf) { past = true; const r0 = Math.hypot(px, py), f = clamp((rf - r0) / ((r - r0) || 1), 0, 1), zc = pz + (z - pz) * f; if (zc > K.FH) hr = true; else { x = px + (x - px) * f; y = py + (y - py) * f; t = t - dt + dt * f; pts.push([t, x, y, Math.max(0, zc)]); const td = Math.sqrt(2 * Math.max(0, zc) / G); t += td; pts.push([t, x, y, 0]); wall = true; z = 0; break; } } }
      if (z <= 0 && vz < 0) { const f = pz / ((pz - z) || 1); x = px + (x - px) * f; y = py + (y - py) * f; t = t - dt + dt * f; z = 0; pts.push([t, x, y, 0]); break; }
      pts.push([t, x, y, z]);
    }
    const vh = wall ? 0 : Math.hypot(vx, vy), imp = Math.atan2(-vz, vh || 1e-9), ph = Math.atan2(x, y), fair = hr || (y > 0 && Math.abs(ph) <= Q + 1e-9);
    const ux = Math.sin(d), uy = Math.cos(d), v1 = wall ? 0 : vh * Math.max(0.2, K.GB0 - K.GB1 * Math.sin(Math.max(0, imp)));
    let sMax = v1 * v1 / (2 * K.GDEC);
    if (!hr && !wall && fair) { let s = 0; while (s < sMax) { const X1 = x + ux * (s + 1), Y1 = y + uy * (s + 1); if (Math.hypot(X1, Y1) >= fenceR(Math.atan2(X1, Y1)) - 0.4) break; s += 1; } sMax = Math.min(sMax, s); }
    const tRoll = v1 > 0 ? (v1 - Math.sqrt(Math.max(0, v1 * v1 - 2 * K.GDEC * sMax))) / K.GDEC : 0;
    return { v, ang, dir, pts, T: t, xe: x, ye: y, dist: Math.hypot(x, y), apex, hr, wall, fair, ux, uy, v1, sMax, tRoll, dt };
  }
  function ballAt(F, t) {
    if (t <= F.T) { const p = F.pts; let i = clamp(Math.floor(t / F.dt), 0, p.length - 2); while (i > 0 && p[i][0] > t) i--; while (i < p.length - 2 && p[i + 1][0] < t) i++; const a = p[i], b = p[i + 1], f = clamp((t - a[0]) / ((b[0] - a[0]) || 1), 0, 1); return [a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f, a[3] + (b[3] - a[3]) * f]; }
    const tau = Math.min(t - F.T, F.tRoll), s = Math.min(F.sMax, Math.max(0, F.v1 * tau - K.GDEC * tau * tau / 2)); return [F.xe + F.ux * s, F.ye + F.uy * s, 0];
  }
  const kindOf = a => a < K.GANG ? 'g' : a < 25 ? 'l' : a <= 50 ? 'f' : 'p';
  const KN = { g: 'ゴロ', l: 'ライナー', f: 'フライ', p: 'ポップフライ' };
  function who(x, y, t, ground) { let best = -1, bm = 0; for (let i = 0; i < FLD.length; i++) { const f = FLD[i], m = Math.hypot(f.x - x, f.y - y) - ((ground ? K.GARM : K.FARM) + (ground && !f.of ? K.GSPD : K.FSPD) * Math.max(0, t - K.FREACT)); if (m <= 0 && m < bm) { bm = m; best = i; } } return best; }
  function fieldBall(F) {
    const g = F.ang < K.GANG, n = F.pts.length, si = Math.max(1, Math.round(0.02 / F.dt));
    for (let k = si; k < n; k += si) { const p = F.pts[k]; if (p[3] > K.FJUMP) continue; const r = who(p[1], p[2], p[0], g); if (r >= 0) return { i: r, t: p[0], x: p[1], y: p[2], z: p[3], air: !g }; }
    for (let tau = 0; tau < 40; tau += 0.02) { const t = F.T + tau, b = ballAt(F, t), r = who(b[0], b[1], t, true); if (r >= 0) return { i: r, t, x: b[0], y: b[1], z: 0, air: false }; }
    const b = ballAt(F, F.T + 40); return { i: 7, t: F.T + 40, x: b[0], y: b[1], z: 0, air: false };
  }
  const runT = (spd, nb, lead) => (nb * K.BASE - (lead || 0)) / spd + K.TURN * (nb - 1);
  // 打球の結果を決める（守備・送球・走塁はこのページの設定）。bases：[一塁,二塁,三塁] のランナー
  function resolve(F, bases, outs, bat) {
    bases = bases || [null, null, null]; outs = outs || 0; bat = bat || { spd: K.RSPD, no: 0, col: '#f97316' };
    const R = { F, kind: '', n: 0, runs: 0, outs: 0, moves: [], nb: bases.slice(), fb: null, thr: null, type: kindOf(F.ang), cover: {} };
    const fin = () => { let e = R.fb ? R.fb.t : Math.min(F.T + 0.5, 4); for (const m of R.moves) e = Math.max(e, m.outAt != null ? m.outAt : m.t0 + m.dur); if (R.thr) e = Math.max(e, R.thr.t1); if (R.kind === 'hr') e = Math.max(e, F.T); R.tEnd = e + 0.5; return R; };
    const mv = (r, from, to, t0, lead, bat1) => R.moves.push({ r, from, to, t0, dur: runT(r.spd, to - from, lead), bat: !!bat1 });
    if (F.hr) { R.kind = 'hr'; R.n = 4; R.text = 'ホームラン'; bases.forEach((r, b) => { if (r) { mv(r, b + 1, 4, K.RLEAD_T, K.LEAD); R.runs++; } }); mv(bat, 0, 4, K.RDELAY, 0, true); R.runs++; R.nb = [null, null, null]; return fin(); }
    if (!F.fair) { R.kind = 'foul'; R.text = 'ファウル'; return fin(); }
    const fb = R.fb = fieldBall(F), f = FLD[fb.i];
    R.cover[fb.i === 2 ? 0 : 2] = BP[1]; R.cover[fb.i === 3 ? 4 : 3] = BP[2]; if (fb.i !== 5) R.cover[5] = BP[3];
    if (fb.air) {
      R.kind = 'out'; R.outs = 1; R.text = KN[R.type] + '（アウト）'; R.thr = { to: 5, t0: fb.t + K.XFER, t1: fb.t + K.XFER + Math.hypot(fb.x, fb.y - K.PD) / K.THROW };
      R.moves.push({ r: bat, from: 0, to: 1, t0: K.RDELAY, dur: runT(bat.spd, 1, 0), bat: true, outAt: fb.t });
      if (outs < 2 && bases[2] && f.of) { const tr = K.RLEAD_T + K.BASE / bases[2].spd, tt = K.XFER + Math.hypot(fb.x, fb.y) / K.THROW; if (tr < tt) { R.kind = 'sac'; R.text = '犠牲フライ'; R.runs = 1; R.moves.push({ r: bases[2], from: 3, to: 4, t0: fb.t + K.RLEAD_T, dur: K.BASE / bases[2].spd }); R.nb[2] = null; R.thr = { to: 4, t0: fb.t + K.XFER, t1: fb.t + tt }; } }
      return fin();
    }
    const arr = b => fb.t + K.XFER + Math.hypot(fb.x - BP[b][0], fb.y - BP[b][1]) / K.THROW, tb = n => K.RDELAY + runT(bat.spd, n, 0);
    if (arr(1) < tb(1)) { R.kind = 'out'; R.outs = 1; R.text = (R.type === 'g' ? 'ゴロ' : '一塁') + '（アウト）'; R.thr = { to: 1, t0: fb.t + K.XFER, t1: arr(1) }; R.moves.push({ r: bat, from: 0, to: 1, t0: K.RDELAY, dur: runT(bat.spd, 1, 0), bat: true, outAt: arr(1) }); return fin(); }
    let n = 1; while (n < 3 && tb(n + 1) + K.MARGIN <= arr(n + 1)) n++;
    let ahead = 5; const dest = [0, 0, 0];
    for (let b = 2; b >= 0; b--) { const r = bases[b]; if (!r) continue; const from = b + 1, cap = ahead >= 4 ? 4 : ahead - 1; let d = Math.min(4, from + n); while (d < cap && K.RLEAD_T + runT(r.spd, d + 1 - from, K.LEAD) + K.MARGIN <= arr(d + 1)) d++; d = Math.min(d, cap); dest[b] = d; ahead = d; }
    if (ahead < 4) n = Math.min(n, ahead - 1);
    R.kind = 'hit'; R.n = n; R.nb = [null, null, null];
    bases.forEach((r, b) => { if (!r) return; mv(r, b + 1, dest[b], K.RLEAD_T, K.LEAD); if (dest[b] >= 4) R.runs++; else R.nb[dest[b] - 1] = r; });
    mv(bat, 0, n, K.RDELAY, 0, true); R.nb[n - 1] = bat;
    R.text = n === 1 ? (!f.of && Math.hypot(fb.x, fb.y) < 50 ? '内野安打' : 'ヒット') : n === 2 ? 'ツーベースヒット' : 'スリーベースヒット';
    const to = Math.min(4, n + 1); R.thr = { to, t0: fb.t + K.XFER, t1: arr(to) };
    return fin();
  }
  const isHit = k => k === 'hit' || k === 'hr';
  function hitRate(vk, ang, nd) { nd = nd || 13; let h = 0; for (let i = 0; i < nd; i++) { const d = -42 + 84 * i / (nd - 1), R = resolve(flight(vk / 3.6, ang, d, K.ZMID, 0.01)); if (isHit(R.kind)) h++; } return h / nd; }

  // ---------- 実験1：打率とつながり ----------
  function adv(b, k, go2) { if (k === 1 && go2) return [((b & 1) << 1) | 1, pc(b >> 1)]; const nb = (b << k) | (1 << (k - 1)); return [nb & 7, pc(nb >> 3)]; }
  function exactInning(p, mix, go2) {
    const w = mix ? MIX : [1, 0, 0, 0], E = new Float64Array(32), Z = new Float64Array(32);
    for (let o = 2; o >= 0; o--) for (let it = 0; it < 400; it++) for (let b = 0; b < 8; b++) {
      let e = (1 - p) * (o < 2 ? E[(o + 1) * 8 + b] : 0), z = (1 - p) * (o < 2 ? Z[(o + 1) * 8 + b] : 1);
      for (let k = 1; k <= 4; k++) { if (!w[k - 1]) continue; const a = adv(b, k, go2); e += p * w[k - 1] * (a[1] + E[o * 8 + a[0]]); if (a[1] === 0) z += p * w[k - 1] * Z[o * 8 + a[0]]; }
      E[o * 8 + b] = e; Z[o * 8 + b] = z;
    }
    return { mean: E[0], p0: Z[0] };
  }
  function simInning(o) {
    o = o || {}; const avg = o.avg == null ? K.AVG : o.avg, n = o.n || 10000, mix = !!o.mix, go2 = o.go2 !== false, r = rng(o.seed == null ? (Date.now() & 0xffffff) + SEEDN++ : o.seed);
    const dist = [0, 0, 0, 0, 0, 0], smp = []; let tot = 0, hits = 0, pa = 0;
    for (let i = 0; i < n; i++) {
      let outs = 0, b = 0, runs = 0, seq = '';
      while (outs < 3) { pa++; if (r() < avg) { hits++; let k = 1; if (mix) { const u = r(); k = u < MIX[0] ? 1 : u < MIX[0] + MIX[1] ? 2 : u < MIX[0] + MIX[1] + MIX[2] ? 3 : 4; } const a = adv(b, k, go2); b = a[0]; runs += a[1]; if (i < 12) seq += '①②③Ⓗ'[k - 1]; } else { outs++; if (i < 12) seq += '×'; } }
      tot += runs; dist[Math.min(5, runs)]++; if (i < 12) smp.push([seq, runs]);
    }
    const ex = exactInning(avg, mix, go2);
    return { avg, n, mix, go2, mean: tot / n, p0: dist[0] / n, dist: dist.map(x => x / n), hitRate: hits / pa, samples: smp, exact: ex.mean, exactP0: ex.p0 };
  }
  let SEEDN = 1;

  // ---------- 状態 ----------
  const st = { mode: 'idle', lv: 0, inn: 3, auto: false, mark: true, ring: true, sound: false, inning: 1, outs: 0, balls: 0, strikes: 0, bases: [null, null, null], runs: [0, 0, 0], order: 0,
    stats: { ab: 0, h: 0, bb: 0, k: 0, lob: 0, streak: 0, maxStreak: 0, pitches: 0 }, pitch: null, ts: 0, tm: 0, sw: null, play: null, tp: 0, wait: 0, next: null, banner: null, cur: { x: 0, z: K.ZMID }, last: null, marks: [], demo: false, down: false, best: {} };
  let TT = 0, R0 = rng(20261217), RA = rng(99173);
  const LSK = 'shimulabo_yakyu_hit_tsunagu_v1';
  try { const b = JSON.parse(localStorage.getItem(LSK) || 'null'); if (b && typeof b === 'object') st.best = b; } catch (_) {}
  const EI = { avg: K.AVG, mix: false, go2: true, res: null }, EX = { v: 143, ang: 14, dir: -20 };
  const total = () => st.runs.reduce((a, b) => a + b, 0), batter = () => CHS[st.order % CHS.length];
  const mkRunner = () => { const c = batter(); return { spd: c.fps * FT, no: (st.order % CHS.length) + 1, col: c.col }; };
  const PART = [];

  // ---------- 音（はじめはオフ） ----------
  let AC = null;
  function snd(kind) {
    if (!st.sound) return;
    try { AC = AC || new (window.AudioContext || window.webkitAudioContext)(); if (AC.state === 'suspended') AC.resume();
      const P = { crack: ['triangle', 1200, 300, 0.4, 0.12], whoosh: ['sawtooth', 240, 90, 0.07, 0.16], pop: ['sine', 300, 160, 0.25, 0.1], cheer: ['square', 660, 990, 0.1, 0.4], out: ['sine', 260, 150, 0.2, 0.3] }[kind]; if (!P) return;
      const t0 = AC.currentTime + 0.01, g = AC.createGain(), o = AC.createOscillator(); o.connect(g); g.connect(AC.destination); o.type = P[0]; o.frequency.setValueAtTime(P[1], t0); o.frequency.exponentialRampToValueAtTime(P[2], t0 + P[4]); g.gain.setValueAtTime(P[3], t0); g.gain.exponentialRampToValueAtTime(0.001, t0 + P[4]); o.start(t0); o.stop(t0 + P[4] + 0.02);
    } catch (_) {}
  }

  // ---------- 試合の進行 ----------
  function banner(text, sub, col, dur) { st.banner = { text, sub: sub || '', col: col || '#fff', t0: TT, dur: dur || 1.5 }; }
  function later(sec, fn) { st.mode = 'wait'; st.wait = sec; st.next = fn; }
  function newGame() {
    st.inning = 1; st.outs = st.balls = st.strikes = 0; st.bases = [null, null, null]; st.runs = Array(st.inn).fill(0); st.order = 0; st.play = null; st.sw = null; st.pitch = null; st.demo = false; cam.zt = 0;
    st.stats = { ab: 0, h: 0, bb: 0, k: 0, lob: 0, streak: 0, maxStreak: 0, pitches: 0 }; st.last = null; banner('プレイボール！', '1回の攻げき', '#fde047', 1.2); later(1.0, nextPitch); ui();
  }
  function stopGame() { st.mode = 'idle'; st.pitch = null; st.sw = null; st.play = null; st.next = null; st.banner = null; st.demo = false; cam.zt = 0; ui(); }
  const isStrike = (x, z) => Math.abs(x) <= K.PLW + K.R && z >= K.ZLO - K.R && z <= K.ZHI + K.R;
  function nextPitch(force) {
    const r = R0; let u = r(), pt = PT[PT.length - 1]; for (const p of PT) { if (u < p.w) { pt = p; break; } u -= p.w; }
    let x, z; if (r() < K.PIN) { x = (r() * 2 - 1) * K.PLW; z = lerp(K.ZLO, K.ZHI, r()); } else { const side = Math.floor(r() * 4), off = K.R + 0.09 + r() * 0.13; if (side === 0) { x = K.PLW + off; z = lerp(K.ZLO, K.ZHI, r()); } else if (side === 1) { x = -K.PLW - off; z = lerp(K.ZLO, K.ZHI, r()); } else if (side === 2) { x = (r() * 2 - 1) * K.PLW; z = K.ZHI + off; } else { x = (r() * 2 - 1) * K.PLW; z = K.ZLO - off; } }
    if (force) { if (force.k) pt = PT.find(p => p.k === force.k) || pt; if (force.x != null) x = force.x; if (force.z != null) z = force.z; }
    const P = pitchInfo(pt, z), s = isStrike(x, z); let plan = null;
    if (st.auto) { const a = RA; if (s ? a() > 0.1 : a() > 0.82) plan = { dx: gauss(a) * K.ASX, dy: K.AAIM + gauss(a) * K.ASY, timing: clamp(gauss(a) * K.AST, -18, 18) }; }
    st.pitch = { pt, x, z, T: P.T, vp: P.vp, strike: s, plan }; st.mode = 'windup'; st.tm = 0; st.ts = 0; st.sw = null; st.play = null; st.demo = false; cam.zt = 0; ui();
  }
  function trySwing() { if (st.mode !== 'pitch' || st.sw) return false; const p = st.pitch, lv = LV[st.lv]; return doSwing({ dx: (st.cur.x - p.x) * 100 / lv.mag, dy: (st.cur.z - p.z) * 100 / lv.mag, timing: (st.ts - p.T * lv.slow) / lv.slow * 1000 }); }
  function doSwing(o) { if (st.mode !== 'pitch' || st.sw) return false; const p = st.pitch, c = contactCalc({ dx: o.dx, dy: o.dy, timing: o.timing, ch: batter(), pt: p.pt, zt: p.z }); st.sw = { o, c, at: st.ts, cur: { x: st.cur.x, z: st.cur.z }, launchAt: Math.max(st.ts, p.T * LV[st.lv].slow) }; snd('whoosh'); return true; }
  function strike(kind) {
    const S = st.stats; if (kind !== 'foul') { S.pitches++; st.last = { text: kind === 'look' ? '見のがしストライク' : '空振り', sw: st.sw ? st.sw.o : null, kind: 'strike' }; }
    if (kind !== 'foul' || st.strikes < 2) st.strikes++;
    if (st.strikes >= 3) { st.outs++; S.ab++; S.k++; S.streak = 0; banner('三振', kind === 'look' ? '見のがし' : '空振り', '#cbd5e1'); snd('out'); afterPA(); return; }
    banner(kind === 'look' ? 'ストライク' : kind === 'foul' ? 'ファウル' : '空振り', st.balls + 'ボール ' + st.strikes + 'ストライク', kind === 'foul' ? '#fde047' : '#e2e8f0', 0.9); later(RM ? 1.6 : 1.0, nextPitch); ui();
  }
  function ballCall() {
    st.stats.pitches++; st.balls++; st.last = { text: 'ボール', kind: 'ball' };
    if (st.balls >= 4) { const b = st.bases, bat = mkRunner(); if (b[0]) { if (b[1]) { if (b[2]) addRun(1); b[2] = b[1]; } b[1] = b[0]; } b[0] = bat; st.stats.bb++; banner('フォアボール', '一塁へ', '#93c5fd'); afterPA(); return; }
    banner('ボール', st.balls + 'ボール ' + st.strikes + 'ストライク', '#93c5fd', 0.9); later(RM ? 1.6 : 1.0, nextPitch); ui();
  }
  function addRun(n) { if (n > 0) st.runs[st.inning - 1] += n; }
  function afterPA() { st.order = (st.order + 1) % CHS.length; st.balls = st.strikes = 0; later(RM ? 2.4 : 1.6, st.outs >= 3 ? endHalf : nextPitch); ui(); }
  function endHalf() {
    st.stats.lob += st.bases.filter(Boolean).length; st.bases = [null, null, null]; st.play = null; st.pitch = null; cam.zt = 0;
    if (st.inning >= st.inn) { st.mode = 'over'; const t = total(), key = 'i' + st.inn; if (!(st.best[key] >= t)) { st.best[key] = t; try { localStorage.setItem(LSK, JSON.stringify(st.best)); } catch (_) {} } banner('試合おわり', st.inn + '回で ' + t + '点', '#fde047', 1e9); snd('cheer'); ui(); return; }
    st.inning++; st.outs = 0; banner('チェンジ', st.inning + '回の攻げき', '#fde047', 1.4); later(1.5, nextPitch); ui();
  }
  function startPlay(c, demo) {
    const F = flight(c.v, c.ang, c.dir, c.zt == null ? K.ZMID : c.zt), P = resolve(F, demo ? null : st.bases, demo ? 0 : st.outs, mkRunner());
    st.play = P; st.tp = RM ? P.tEnd : 0; st.mode = 'play'; st.demo = !!demo; if (!demo) st.stats.pitches++;
    st.last = { text: P.text, v: c.v * 3.6, ang: c.ang, dir: c.dir, dist: F.dist, hang: F.T, sw: demo ? null : (st.sw ? st.sw.o : null), kind: P.kind };
    if (F.fair || F.hr) { st.marks.push({ v: c.v * 3.6, ang: c.ang, hit: isHit(P.kind) }); if (st.marks.length > 80) st.marks.shift(); chartDirty = true; }
    if (RM) cam.zt = clamp(Math.max((F.ye + 14 - 61) / 66, (Math.abs(F.xe) + 8 - 42) / 33), 0, 1);
    snd('crack'); ui();
  }
  function endPlay() {
    const P = st.play, S = st.stats;
    if (st.demo) { st.demo = false; st.mode = 'idle'; banner(P.text, '実験の打球', isHit(P.kind) ? '#4ade80' : '#cbd5e1', 2.2); ui(); return; }
    if (P.kind === 'foul') { strike('foul'); return; }
    if (isHit(P.kind)) { S.ab++; S.h++; S.streak++; S.maxStreak = Math.max(S.maxStreak, S.streak); st.bases = P.nb; addRun(P.runs); banner(P.text + '！', P.runs ? P.runs + '点入った！' : S.streak >= 2 ? S.streak + '本つながった！' : 'ナイスバッティング', P.kind === 'hr' ? '#fca5a5' : '#4ade80', 1.6); if (P.runs) snd('cheer'); }
    else { st.outs++; if (P.kind === 'sac') { st.bases = P.nb; addRun(1); } else { S.ab++; S.streak = 0; } banner(P.text, P.kind === 'sac' ? '三塁ランナーが帰って1点' : st.outs + 'アウト', '#cbd5e1', 1.5); snd('out'); }
    afterPA();
  }
  function tick(dt) {
    TT += dt; cam.z += (cam.zt - cam.z) * (RM ? 1 : Math.min(1, dt * 4));
    for (let i = PART.length - 1; i >= 0; i--) { const p = PART[i]; p.life -= dt; p.y -= 26 * dt; if (p.life <= 0) PART.splice(i, 1); }
    if (st.mode === 'wait') { st.wait -= dt; if (st.wait <= 0) { const f = st.next; st.next = null; if (f) f(); } }
    else if (st.mode === 'windup') { st.tm += dt; if (st.tm >= K.WIND) { st.mode = 'pitch'; st.ts = 0; ui(); } }
    else if (st.mode === 'pitch') {
      const p = st.pitch, lv = LV[st.lv], tA = p.T * lv.slow; st.ts += dt;
      if (st.auto && p.plan && !st.sw) { const tx = p.x + p.plan.dx * lv.mag / 100, tz = p.z + p.plan.dy * lv.mag / 100, q = Math.min(1, dt * 6); st.cur.x += (tx - st.cur.x) * q; st.cur.z += (tz - st.cur.z) * q; if (st.ts >= tA + p.plan.timing * lv.slow / 1000) { st.cur.x = tx; st.cur.z = tz; doSwing(p.plan); } }
      if (st.sw) { if (st.ts >= st.sw.launchAt) { if (st.sw.c.ok) startPlay(st.sw.c); else strike('swing'); } }
      else if (st.ts > tA + K.LATEMS * lv.slow / 1000 + 0.05) { if (p.strike) strike('look'); else ballCall(); }
    } else if (st.mode === 'play') {
      const P = st.play; st.tp += dt * K.PS; const b = playBall(P, Math.min(st.tp, P.tEnd));
      cam.zt = clamp(Math.max(cam.zt, (b[1] + 14 - 61) / 66, (Math.abs(b[0]) + 8 - 42) / 33), 0, 1);
      for (const m of P.moves) if (m.to === 4 && m.outAt == null && !m.done && st.tp >= m.t0 + m.dur) { m.done = true; if (!RM) PART.push({ x: 0, y: 0, life: 1.2, text: '+1点' }); }
      if (st.tp >= P.tEnd) endPlay();
    }
  }

  // ---------- 絵：球場（上から見た図） ----------
  const cvF = $('htMain'), cvP = $('htPad'), cvB = $('htBars'), cvC = $('htCurve'), cvA = $('htAng'), cvH = $('htHeat');
  function fit(c) { const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1), pw = Math.round(w * d), ph = Math.round(h * d); if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; } const x = c.getContext('2d'); x.setTransform(d, 0, 0, d, 0, 0); return [w, h, x]; }
  function rr(c, x, y, w, h, r) { c.beginPath(); if (c.roundRect) c.roundRect(x, y, w, h, r); else c.rect(x, y, w, h); }
  function txt(c, s, x, y, size, col, align, bold) { c.font = (bold === false ? '600 ' : '800 ') + size + 'px ' + FONT; c.fillStyle = col; c.textAlign = align || 'left'; c.textBaseline = 'middle'; c.fillText(s, x, y); }
  const cam = { z: 0, zt: 0 };
  let VS = 4, OX = 0, OY = 0;
  const X = x => OX + x * VS, Y = y => OY - y * VS;
  function view(W, H) { const Vw = lerp(84, 150, cam.z), Vh = lerp(70, 136, cam.z); VS = Math.min(W / Vw, H / Vh); OX = W / 2; OY = H - (H - Vh * VS) / 2 - 9 * VS; }
  function poly(c, pts, fill, stroke, lw, open) { c.beginPath(); for (let i = 0; i < pts.length; i++) { if (i) c.lineTo(X(pts[i][0]), Y(pts[i][1])); else c.moveTo(X(pts[i][0]), Y(pts[i][1])); } if (!open) c.closePath(); if (fill) { c.fillStyle = fill; c.fill(); } if (stroke) { c.strokeStyle = stroke; c.lineWidth = lw || 1; c.stroke(); } }
  const pol = (r, d) => [r * Math.sin(rad(d)), r * Math.cos(rad(d))];
  const FEN = []; for (let d = -45; d <= 45; d += 3) FEN.push(pol(fenceR(rad(d)), d));
  const FAIR = [[0, 0]].concat(FEN);
  const STAND = FEN.concat(FEN.slice().reverse().map(p => { const r = Math.hypot(p[0], p[1]); return [p[0] * (r + 9) / r, p[1] * (r + 9) / r]; }));
  const STRIPES = []; for (let k = 0; k * 11 < K.FC; k += 2) { const o = [], inn = []; for (let d = -45; d <= 45; d += 5) { const rf = fenceR(rad(d)); o.push(pol(Math.min((k + 1) * 11, rf), d)); inn.unshift(pol(Math.min(k * 11, rf), d)); } STRIPES.push(o.concat(inn)); }
  const DIRT = (() => { const o = [[0, 0]], b = K.PD / Math.SQRT2, s = b + Math.sqrt(b * b - K.PD * K.PD + K.SKIN * K.SKIN), x1 = s / Math.SQRT2, a1 = Math.atan2(x1, x1 - K.PD); for (let i = 0; i <= 24; i++) { const a = lerp(a1, -a1, i / 24); o.push([K.SKIN * Math.sin(a), K.PD + K.SKIN * Math.cos(a)]); } return o; })();
  const INGRASS = [[0, 2.6], [B1 - 2.6, B1], [0, 2 * B1 - 2.6], [-(B1 - 2.6), B1]];
  const CROWD = (() => { const r = rng(77), o = [], cols = ['#fca5a5', '#fde68a', '#93c5fd', '#e2e8f0', '#fdba74', '#a7f3d0']; for (let i = 0; i < 300; i++) { const d = -45 + 90 * r(), R = fenceR(rad(d)) + 1.6 + r() * 6.6, p = pol(R, d); o.push([p[0], p[1], cols[Math.floor(r() * cols.length)]]); } return o; })();
  function fposAt(P, i, t) {
    const f = FLD[i], fb = P && P.fb; if (!fb) return [f.x, f.y];
    if (i === fb.i) { const t0 = K.FREACT * 0.6, q = fb.t <= t0 ? (t >= fb.t ? 1 : 0) : sm((t - t0) / (fb.t - t0)); return [lerp(f.x, fb.x, q), lerp(f.y, fb.y, q)]; }
    const cv = P.cover[i]; if (cv) { const q = sm((t - 0.4) / 1.6) * 0.94; return [lerp(f.x, cv[0], q), lerp(f.y, cv[1], q)]; }
    const q = sm((t - 0.5) / 2) * (f.of ? 0.22 : 0.08); return [lerp(f.x, fb.x, q), lerp(f.y, fb.y, q)];
  }
  function playBall(P, t) {
    const F = P.F, fb = P.fb; if (!fb) return ballAt(F, t);
    if (t <= fb.t) return ballAt(F, t);
    const th = P.thr; if (!th || t < th.t0) return [fb.x, fb.y, 1.2];
    const q = clamp((t - th.t0) / ((th.t1 - th.t0) || 1), 0, 1), b = BP[th.to]; return [lerp(fb.x, b[0], q), lerp(fb.y, b[1], q), 1.2 + 2.2 * Math.sin(q * Math.PI)];
  }
  function movePos(m, t) { const q = clamp((t - m.t0) / (m.dur || 1), 0, 1), bc = Math.min(3.9999, m.from + (m.to - m.from) * q), i = Math.floor(bc), f = bc - i; return [lerp(BP[i][0], BP[i + 1][0], f), lerp(BP[i][1], BP[i + 1][1], f)]; }
  function peg(c, x, y, r, col, label, ring) { const px = X(x), py = Y(y); c.beginPath(); c.ellipse(px + 1, py + r * 0.55, r * 0.95, r * 0.45, 0, 0, 6.3); c.fillStyle = 'rgba(0,0,0,.28)'; c.fill(); c.beginPath(); c.arc(px, py, r, 0, 6.3); c.fillStyle = col; c.fill(); c.lineWidth = ring ? 2.5 : 1.5; c.strokeStyle = ring || '#fff'; c.stroke(); if (label && r >= 7) txt(c, label, px, py + 0.5, Math.round(r * 1.15), '#fff', 'center'); }
  function drawField() {
    const [W, H0, c] = fit(cvF), HB = 30, H = H0 - HB; view(W, H);
    c.fillStyle = '#7a4a22'; c.fillRect(0, 0, W, H0);
    c.save(); rr(c, 5, 5, W - 10, H - 7, 12); c.fillStyle = '#2a7448'; c.fill(); c.clip();
    poly(c, STAND, '#1e293b'); const cs = Math.max(1.4, VS * 0.55); for (const d of CROWD) { c.fillStyle = d[2]; c.fillRect(X(d[0]) - cs / 2, Y(d[1]) - cs / 2, cs, cs); }
    poly(c, FAIR, '#3b9959'); for (const s of STRIPES) poly(c, s, '#44a563');
    poly(c, FEN, null, '#fde047', Math.max(2.5, VS * 0.9), true);
    poly(c, DIRT, '#c8915b'); poly(c, INGRASS, '#3b9959');
    c.beginPath(); c.arc(X(0), Y(0), 3.96 * VS, 0, 6.3); c.fillStyle = '#c8915b'; c.fill(); c.beginPath(); c.arc(X(0), Y(K.PD - 0.46), 2.74 * VS, 0, 6.3); c.fill();
    c.strokeStyle = '#fff'; c.lineWidth = Math.max(1.2, VS * 0.22); c.beginPath(); c.moveTo(X(FEN[0][0]), Y(FEN[0][1])); c.lineTo(X(0), Y(0)); c.lineTo(X(FEN[FEN.length - 1][0]), Y(FEN[FEN.length - 1][1])); c.stroke();
    c.fillStyle = '#fff'; const bs = Math.max(3, VS * 0.7); for (let i = 1; i <= 3; i++) { c.save(); c.translate(X(BP[i][0]), Y(BP[i][1])); c.rotate(Math.PI / 4); c.fillRect(-bs, -bs, bs * 2, bs * 2); c.restore(); }
    c.fillRect(X(-0.3), Y(K.PD) - 1.5, 0.6 * VS + 1, 3); c.beginPath(); c.moveTo(X(0), Y(-0.1)); c.lineTo(X(0.3), Y(0.2)); c.lineTo(X(0.3), Y(0.5)); c.lineTo(X(-0.3), Y(0.5)); c.lineTo(X(-0.3), Y(0.2)); c.closePath(); c.fill();
    const P = st.mode === 'play' || st.play ? st.play : null, tp = P ? Math.min(st.tp, P.tEnd) : 0, pr = clamp(VS * 1.45, 6, 13);
    // 打球の線
    if (P) { const F = P.F, e = RM ? F.T + F.tRoll : tp; c.setLineDash([5, 5]); c.strokeStyle = 'rgba(255,255,255,.65)'; c.lineWidth = 2; c.beginPath(); const n = 40, te = Math.min(e, P.fb ? P.fb.t : F.T + F.tRoll); for (let i = 0; i <= n; i++) { const b = ballAt(F, te * i / n); if (i) c.lineTo(X(b[0]), Y(b[1])); else c.moveTo(X(b[0]), Y(b[1])); } c.stroke(); c.setLineDash([]); if (e >= F.T && !F.hr) { c.beginPath(); c.arc(X(F.xe), Y(F.ye), 4, 0, 6.3); c.strokeStyle = '#fff'; c.lineWidth = 1.5; c.stroke(); } }
    // 守る人
    for (let i = 0; i < FLD.length; i++) { const p = P ? fposAt(P, i, tp) : [FLD[i].x, FLD[i].y], has = P && P.fb && P.fb.i === i && tp >= P.fb.t && (!P.thr || tp < P.thr.t0); peg(c, p[0], p[1], pr, '#1d4ed8', FLD[i].n, has ? '#fde047' : null); }
    // ランナー
    const drawR = (r, x, y) => peg(c, x, y, pr, r.col || '#f97316', String(r.no || ''), '#111827');
    if (P && st.mode === 'play') { const mov = new Set(P.moves.map(m => m.r)); st.bases.forEach((r, b) => { if (r && !mov.has(r)) drawR(r, BP[b + 1][0], BP[b + 1][1]); }); for (const m of P.moves) { if (m.outAt != null && tp >= m.outAt) continue; if (tp < m.t0 && m.bat) continue; if (m.to === 4 && tp >= m.t0 + m.dur + 0.3) continue; const q = movePos(m, tp); drawR(m.r, q[0], q[1]); } }
    else st.bases.forEach((r, b) => { if (r) drawR(r, BP[b + 1][0], BP[b + 1][1]); });
    // 打つ人
    if (st.mode === 'windup' || st.mode === 'pitch' || st.mode === 'wait' || st.mode === 'idle' || (P && st.mode === 'play' && tp < K.RDELAY)) { const ch = batter(); if (st.mode !== 'idle' || true) peg(c, ch.hand > 0 ? -1.3 : 1.3, 0.4, pr, ch.col, String((st.order % CHS.length) + 1), '#111827'); }
    // ボール
    let bp = null;
    if (st.mode === 'windup') bp = [0, K.PD - 0.5, 1.6]; else if (st.mode === 'pitch') { const f = clamp(st.ts / (st.pitch.T * LV[st.lv].slow), 0, 1.15); bp = [st.pitch.x * f, lerp(K.PD - K.PEXT, K.CY, f), 1.2]; } else if (P && st.mode === 'play') bp = playBall(P, tp);
    if (bp) { const bx = X(bp[0]), by = Y(bp[1]), lift = bp[2] * VS * 0.55, br = clamp(VS * 0.5 + bp[2] * 0.12, 3, 9); c.beginPath(); c.ellipse(bx, by, br, br * 0.6, 0, 0, 6.3); c.fillStyle = 'rgba(0,0,0,.35)'; c.fill(); c.beginPath(); c.arc(bx, by - lift, br, 0, 6.3); c.fillStyle = '#fff'; c.fill(); c.strokeStyle = '#ef4444'; c.lineWidth = 1; c.stroke(); }
    c.restore();
    for (const p of PART) { c.globalAlpha = clamp(p.life, 0, 1); txt(c, p.text, X(0) + 22, Y(0) - 14 + p.y, 16, '#fde047', 'center'); c.globalAlpha = 1; }
    // スコア
    rr(c, 5, H + 1, W - 10, HB - 6, 8); c.fillStyle = '#0b1220'; c.fill();
    const hy = H + HB / 2 - 2, lamp = (lab, n, max, col, x) => { txt(c, lab, x, hy, 11, '#cbd5e1'); for (let i = 0; i < max; i++) { c.beginPath(); c.arc(x + 14 + i * 11, hy, 4.2, 0, 6.3); c.fillStyle = i < n ? col : '#334155'; c.fill(); } };
    txt(c, st.inning + '回', 13, hy, 12.5, '#fde047'); txt(c, total() + '点', 44, hy, 14, '#fff');
    const lx = Math.max(84, W - 204); lamp('B', st.balls, 3, '#4ade80', lx); lamp('S', st.strikes, 2, '#facc15', lx + 52); lamp('O', st.outs, 2, '#f87171', lx + 93);
    for (let b = 0; b < 3; b++) { const q = [[7, 0], [0, -7], [-7, 0]][b]; c.save(); c.translate(W - 26 + q[0], hy + 3 + q[1]); c.rotate(Math.PI / 4); c.fillStyle = st.bases[b] ? '#fde047' : '#334155'; c.fillRect(-3.5, -3.5, 7, 7); c.restore(); }
    if (st.mode !== 'over') { const ch = batter(), s = ((st.order % CHS.length) + 1) + '番 ' + ch.n; c.font = '800 11.5px ' + FONT; const tw = c.measureText(s).width + 14; rr(c, 10, 10, tw, 22, 8); c.fillStyle = 'rgba(2,6,23,.72)'; c.fill(); txt(c, s, 17, 21.5, 11.5, '#fff'); }
    const B = st.banner; if (B && TT - B.t0 < B.dur) { const a = RM ? 1 : clamp((B.dur - (TT - B.t0)) * 3, 0, 1), sc = RM ? 1 : 1 + 0.25 * Math.max(0, 1 - (TT - B.t0) * 5), fs = Math.min(34, W / 9) * sc; c.globalAlpha = a; c.fillStyle = 'rgba(2,6,23,.6)'; rr(c, W / 2 - W * 0.42, H * 0.42 - fs, W * 0.84, fs * 2.5, 12); c.fill(); txt(c, B.text, W / 2, H * 0.42 - fs * 0.05, fs, B.col, 'center'); if (B.sub) txt(c, B.sub, W / 2, H * 0.42 + fs * 0.95, Math.max(12, fs * 0.45), '#fff', 'center'); c.globalAlpha = 1; }
  }

  // ---------- 絵：ミートまど（キャッチャーの後ろから見た図） ----------
  function padG(W, H) { const sc = Math.min(W / (2 * K.PXW), H / (K.PZ1 - K.PZ0)), zm = (K.PZ0 + K.PZ1) / 2; return { sc, x: v => W / 2 + v * sc, y: v => H / 2 + (zm - v) * sc, ix: px => (px - W / 2) / sc, iz: py => zm - (py - H / 2) / sc }; }
  function drawBat(c, g, x, z, M, solid) { const hl = Math.min(0.12 * M * g.sc, cvP.clientWidth * 0.3), th = 2 * K.RBAT * M * g.sc, px = g.x(x), py = g.y(z); rr(c, px - hl, py - th / 2, hl * 2, th, th / 2); c.fillStyle = solid ? 'rgba(217,160,91,.9)' : 'rgba(217,160,91,.5)'; c.fill(); c.strokeStyle = '#fbd9a5'; c.lineWidth = 2; c.stroke(); c.beginPath(); c.moveTo(px - 9, py); c.lineTo(px + 9, py); c.moveTo(px, py - 9); c.lineTo(px, py + 9); c.strokeStyle = '#fff'; c.lineWidth = 2; c.stroke(); c.beginPath(); c.arc(px, py, 3, 0, 6.3); c.fillStyle = '#ef4444'; c.fill(); }
  function drawBall(c, x, y, r, a) { c.globalAlpha = a; c.beginPath(); c.arc(x, y, r, 0, 6.3); c.fillStyle = '#f8fafc'; c.fill(); c.strokeStyle = '#94a3b8'; c.lineWidth = 1; c.stroke(); if (r > 8) { c.strokeStyle = '#ef4444'; c.lineWidth = Math.max(1, r * 0.07); c.beginPath(); c.arc(x - r * 1.1, y, r * 0.9, -0.7, 0.7); c.stroke(); c.beginPath(); c.arc(x + r * 1.1, y, r * 0.9, Math.PI - 0.7, Math.PI + 0.7); c.stroke(); c.beginPath(); c.arc(x, y, 1.6, 0, 6.3); c.fillStyle = '#0f172a'; c.fill(); } c.globalAlpha = 1; }
  function drawPad() {
    const [W, H, c] = fit(cvP), g = padG(W, H), lv = LV[st.lv], M = lv.mag, p = st.pitch, rb = K.R * M * g.sc;
    const bg = c.createLinearGradient(0, 0, 0, H); bg.addColorStop(0, '#0b1533'); bg.addColorStop(0.55, '#16306b'); bg.addColorStop(0.56, '#2f7d4f'); bg.addColorStop(1, '#215c3a'); c.fillStyle = bg; c.fillRect(0, 0, W, H);
    c.fillStyle = '#c8915b'; c.beginPath(); c.ellipse(W / 2, g.y(K.PZ0) + 4, K.PXW * g.sc * 0.9, 26, 0, 0, 6.3); c.fill();
    c.fillStyle = '#fff'; c.fillRect(g.x(-K.PLW), g.y(K.PZ0 + 0.045), 2 * K.PLW * g.sc, 6);
    c.setLineDash([6, 5]); c.strokeStyle = 'rgba(255,255,255,.8)'; c.lineWidth = 1.5; c.strokeRect(g.x(-K.PLW), g.y(K.ZHI), 2 * K.PLW * g.sc, (K.ZHI - K.ZLO) * g.sc); c.setLineDash([]);
    txt(c, 'ミートまど（' + lv.n + '：ボールとバットを' + M + '倍にかいています）', 8, 12, 10.5, 'rgba(255,255,255,.8)', 'left', false);
    if (st.mode === 'windup' || st.mode === 'pitch') { c.beginPath(); c.arc(g.x(0.04), g.y(1.28), 5, 0, 6.3); c.fillStyle = '#93c5fd'; c.fill(); }
    if (p && st.mode === 'pitch') {
      const f = st.ts / (p.T * lv.slow), d0 = 1.6, D = 16, pf = q => d0 / (d0 + D * (1 - Math.min(1, q))), u = 0.45 * Math.min(1, f) + 0.55 * (pf(f) - pf(0)) / (1 - pf(0));
      const bx = lerp(0.04, p.x + p.pt.bx * (1 - u), u), bz = lerp(1.28, p.z + p.pt.bz * (1 - u), u), r = rb * Math.max(0.13, pf(f)) * (f > 1 ? 1 + (f - 1) * 3 : 1);
      if (st.mark && (lv.mark || f > 0.62)) { c.setLineDash([4, 4]); c.beginPath(); c.arc(g.x(p.x), g.y(p.z), rb, 0, 6.3); c.strokeStyle = 'rgba(255,255,255,.55)'; c.lineWidth = 1.5; c.stroke(); c.setLineDash([]); }
      if (st.ring && f <= 1) { c.beginPath(); c.arc(g.x(p.x), g.y(p.z), rb * (1 + 2.4 * (1 - f)), 0, 6.3); c.strokeStyle = '#facc15'; c.lineWidth = 3; c.stroke(); }
      if (!(st.sw && st.sw.c.ok && f >= 1)) drawBall(c, g.x(bx), g.y(bz), r, f > 1 ? clamp(1 - (f - 1) * 6, 0, 1) : 1);
      txt(c, p.pt.n, W - 8, 28, 12, '#fde047', 'right');
    }
    const sw = st.sw;
    if (sw && (st.mode === 'play' || st.mode === 'wait' || st.mode === 'pitch') && p) {
      if (st.mode !== 'pitch') drawBall(c, g.x(p.x), g.y(p.z), rb, 0.9);
      drawBat(c, g, sw.cur.x, sw.cur.z, M, true);
      if (st.mode !== 'pitch') { const o = sw.o, l1 = '上下：しんが ' + Math.abs(o.dy).toFixed(1) + 'cm ' + (o.dy > 0 ? '上' : '下'), l2 = '左右：' + Math.abs(o.dx).toFixed(1) + 'cm', l3 = 'タイミング：' + (Math.abs(o.timing) < 0.5 ? 'ぴったり' : (Math.abs(o.timing) / 1000).toFixed(3) + '秒 ' + (o.timing < 0 ? '早い' : 'おそい')); rr(c, 8, 22, 178, 54, 8); c.fillStyle = 'rgba(2,6,23,.75)'; c.fill(); txt(c, l1, 16, 35, 11.5, '#fff'); txt(c, l2, 16, 50, 11.5, '#fff'); txt(c, l3, 16, 65, 11.5, '#fff'); }
    } else drawBat(c, g, st.cur.x, st.cur.z, M, false);
    if (st.mode === 'idle' || st.mode === 'over') txt(c, st.mode === 'over' ? '「もう一度」で、次の試合' : 'ここを指でさわったまま動かす → はなすとスイング', W / 2, H - 16, 12, '#fff', 'center');
  }

  // ---------- 絵：グラフ ----------
  function axes(c, W, H, m, xl, yl) { c.fillStyle = '#0b1220'; c.fillRect(0, 0, W, H); c.strokeStyle = '#475569'; c.lineWidth = 1; c.beginPath(); c.moveTo(m.l, m.t); c.lineTo(m.l, H - m.b); c.lineTo(W - m.r, H - m.b); c.stroke(); txt(c, xl, (m.l + W - m.r) / 2, H - 9, 11, '#cbd5e1', 'center', false); txt(c, yl, m.l - 2, m.t - 10, 11, '#cbd5e1', 'left', false); }
  function drawBars() {
    const [W, H, c] = fit(cvB), m = { l: 34, r: 10, t: 26, b: 40 }, R = EI.res; axes(c, W, H, m, '1回に入った点', '回数の割合'); if (!R) return;
    const pw = W - m.l - m.r, ph = H - m.t - m.b, bw = pw / 6, mx = Math.max(0.5, Math.ceil(R.dist[0] * 10) / 10);
    for (let g = 0; g <= 2; g++) { const y = H - m.b - ph * g / 2; txt(c, Math.round(mx * 50 * g) + '%', m.l - 4, y, 10, '#94a3b8', 'right', false); c.strokeStyle = 'rgba(148,163,184,.15)'; c.beginPath(); c.moveTo(m.l, y); c.lineTo(W - m.r, y); c.stroke(); }
    R.dist.forEach((v, i) => { const h = ph * v / mx, x = m.l + bw * i + bw * 0.14; c.fillStyle = i === 0 ? '#64748b' : '#facc15'; rr(c, x, H - m.b - h, bw * 0.72, h, 3); c.fill(); txt(c, (v * 100).toFixed(v < 0.1 ? 1 : 0) + '%', x + bw * 0.36, H - m.b - h - 8, 10.5, '#fff', 'center'); txt(c, i === 5 ? '5点〜' : i + '点', x + bw * 0.36, H - m.b + 10, 10.5, '#cbd5e1', 'center', false); });
  }
  let curveKey = '', curvePts = [];
  function drawCurve() {
    const [W, H, c] = fit(cvC), m = { l: 38, r: 12, t: 26, b: 40 }, key = EI.mix + '|' + EI.go2; axes(c, W, H, m, '打率', '1回の平均得点');
    if (key !== curveKey) { curveKey = key; curvePts = []; for (let a = 150; a <= 450; a += 10) curvePts.push([a / 1000, exactInning(a / 1000, EI.mix, EI.go2).mean]); }
    const pw = W - m.l - m.r, ph = H - m.t - m.b, mx = Math.max(1, Math.ceil(curvePts[curvePts.length - 1][1] * 2) / 2), xx = a => m.l + pw * (a - 0.15) / 0.3, yy = v => H - m.b - ph * v / mx;
    for (let g = 0; g <= 2; g++) { const v = mx * g / 2; txt(c, v.toFixed(2), m.l - 4, yy(v), 10, '#94a3b8', 'right', false); c.strokeStyle = 'rgba(148,163,184,.15)'; c.beginPath(); c.moveTo(m.l, yy(v)); c.lineTo(W - m.r, yy(v)); c.stroke(); }
    for (const a of [0.15, 0.25, 0.35, 0.45]) txt(c, a3(a), xx(a), H - m.b + 10, 10, '#cbd5e1', 'center', false);
    c.setLineDash([4, 4]); c.strokeStyle = '#60a5fa'; c.beginPath(); c.moveTo(xx(K.AVG), m.t); c.lineTo(xx(K.AVG), H - m.b); c.stroke(); c.setLineDash([]);
    c.strokeStyle = '#facc15'; c.lineWidth = 2.5; c.beginPath(); curvePts.forEach((p, i) => i ? c.lineTo(xx(p[0]), yy(p[1])) : c.moveTo(xx(p[0]), yy(p[1]))); c.stroke();
    if (EI.res) { c.beginPath(); c.arc(xx(EI.res.avg), yy(Math.min(mx, EI.res.mean)), 5.5, 0, 6.3); c.fillStyle = '#fff'; c.fill(); c.strokeStyle = '#ef4444'; c.lineWidth = 2; c.stroke(); }
  }
  let angKey = -1, angPts = [];
  function drawAng() {
    const [W, H, c] = fit(cvA), m = { l: 36, r: 10, t: 26, b: 40 }; axes(c, W, H, m, '打球角度', 'ヒットになる割合');
    const pw = W - m.l - m.r, ph = H - m.t - m.b, xx = a => m.l + pw * (a + 30) / 90, yy = v => H - m.b - ph * v;
    for (let g = 0; g <= 4; g++) { txt(c, g * 25 + '%', m.l - 4, yy(g / 4), 10, '#94a3b8', 'right', false); c.strokeStyle = 'rgba(148,163,184,.15)'; c.beginPath(); c.moveTo(m.l, yy(g / 4)); c.lineTo(W - m.r, yy(g / 4)); c.stroke(); }
    for (const a of [-30, -10, 10, 25, 50]) txt(c, a + '°', xx(a), H - m.b + 10, 10, '#cbd5e1', 'center', false);
    for (const b of SV.la) { const v = b[1] / b[2]; c.fillStyle = 'rgba(96,165,250,.75)'; c.fillRect(xx(b[0]) + 1, yy(v), pw * 5 / 90 - 2, ph * v); }
    if (angKey !== EX.v) { angKey = EX.v; angPts = []; for (let a = -28; a <= 58; a += 4) angPts.push([a, hitRate(EX.v, a)]); }
    c.strokeStyle = '#facc15'; c.lineWidth = 2.5; c.beginPath(); angPts.forEach((p, i) => i ? c.lineTo(xx(p[0]), yy(p[1])) : c.moveTo(xx(p[0]), yy(p[1]))); c.stroke();
    c.setLineDash([4, 4]); c.strokeStyle = '#fff'; c.lineWidth = 1; c.beginPath(); c.moveTo(xx(EX.ang), m.t); c.lineTo(xx(EX.ang), H - m.b); c.stroke(); c.setLineDash([]);
  }
  const HV = [], HA = []; for (let v = 60; v <= 190; v += 10) HV.push(v); for (let a = -20; a <= 60; a += 4) HA.push(a);
  let HEAT = null, heatCol = 0, chartDirty = true;
  function heatStep() { if (!HEAT) HEAT = HV.map(() => null); if (heatCol >= HV.length) return; HEAT[heatCol] = HA.map(a => hitRate(HV[heatCol], a, 9)); heatCol++; drawHeat(); if (heatCol < HV.length) setTimeout(heatStep, 0); }
  const heatColor = v => { const t = clamp(v, 0, 1), a = [30, 41, 59], b = [249, 115, 22], d = [254, 240, 138], p = t < 0.6 ? t / 0.6 : (t - 0.6) / 0.4, s = t < 0.6 ? a : b, e = t < 0.6 ? b : d; return 'rgb(' + [0, 1, 2].map(i => Math.round(lerp(s[i], e[i], p))).join(',') + ')'; };
  function drawHeat() {
    const [W, H, c] = fit(cvH), m = { l: 36, r: 10, t: 26, b: 40 }; axes(c, W, H, m, '打球速度（時速km）', '打球角度');
    const pw = W - m.l - m.r, ph = H - m.t - m.b, cw = pw / HV.length, chh = ph / HA.length, xx = v => m.l + pw * (v - 55) / 140, yy = a => H - m.b - ph * (a + 22) / 84;
    if (HEAT) HV.forEach((v, i) => { const col = HEAT[i]; if (!col) return; HA.forEach((a, j) => { c.fillStyle = heatColor(col[j]); c.fillRect(m.l + cw * i, H - m.b - chh * (j + 1), cw + 0.5, chh + 0.5); }); });
    for (const v of [60, 100, 140, 180]) txt(c, String(v), xx(v), H - m.b + 10, 10, '#cbd5e1', 'center', false);
    for (const a of [-20, 10, 25, 50]) { txt(c, a + '°', m.l - 4, yy(a), 10, '#94a3b8', 'right', false); if (a > -20) { c.setLineDash([3, 4]); c.strokeStyle = 'rgba(255,255,255,.45)'; c.beginPath(); c.moveTo(m.l, yy(a)); c.lineTo(W - m.r, yy(a)); c.stroke(); c.setLineDash([]); } }
    for (const q of [['ゴロ', -6], ['ライナー', 17.5], ['フライ', 37], ['ポップ', 55]]) { c.font = '800 10.5px ' + FONT; const tw = c.measureText(q[0]).width + 8; rr(c, m.l + 3, yy(q[1]) - 8, tw, 16, 5); c.fillStyle = 'rgba(2,6,23,.7)'; c.fill(); txt(c, q[0], m.l + 7, yy(q[1]), 10.5, '#fff'); }
    for (const k of st.marks) { const x = xx(clamp(k.v, 55, 195)), y = yy(clamp(k.ang, -22, 62)); c.lineWidth = 2; if (k.hit) { c.beginPath(); c.arc(x, y, 5, 0, 6.3); c.strokeStyle = '#fff'; c.stroke(); } else { c.strokeStyle = '#e2e8f0'; c.beginPath(); c.moveTo(x - 4, y - 4); c.lineTo(x + 4, y + 4); c.moveTo(x + 4, y - 4); c.lineTo(x - 4, y + 4); c.stroke(); } }
    const x = xx(EX.v), y = yy(EX.ang); c.save(); c.translate(x, y); c.rotate(Math.PI / 4); c.fillStyle = '#38bdf8'; c.fillRect(-5, -5, 10, 10); c.strokeStyle = '#fff'; c.lineWidth = 1.5; c.strokeRect(-5, -5, 10, 10); c.restore();
  }

  // ---------- 画面の文字 ----------
  function ui() {
    const S = st.stats, a = $('htAct'), busy = st.mode === 'windup' || st.mode === 'wait' || st.mode === 'play';
    a.textContent = st.mode === 'pitch' ? '🏏 スイング' : st.mode === 'over' ? '⚾ もう一度' : st.mode === 'idle' ? '⚾ プレイボール' : st.mode === 'windup' ? '投げます…' : '…'; a.disabled = busy && st.mode !== 'windup';
    $('htStop').style.display = st.mode === 'idle' ? 'none' : '';
    $('htStat').textContent = st.mode === 'idle' ? 'まだ始まっていません。' + st.inn + '回で何点取れるかな？' : st.mode === 'over' ? '試合おわり：' + st.inn + '回で ' + total() + '点（' + S.ab + '打数' + S.h + '安打・残塁' + S.lob + '）' : st.inning + '回　' + st.outs + 'アウト　' + st.balls + 'ボール ' + st.strikes + 'ストライク　ランナー：' + (['一塁', '二塁', '三塁'].filter((_, i) => st.bases[i]).join('・') || 'なし') + '　打つ人：' + batter().n + '（' + batter().t + '）';
    const L = st.last;
    $('rRes').textContent = L ? L.text : '—'; $('rResS').textContent = L && L.dist != null ? '落ちた所まで ' + L.dist.toFixed(1) + 'm・' + L.hang.toFixed(1) + '秒' : L ? '' : 'まだ打っていません';
    $('rV').textContent = L && L.v != null ? '時速' + L.v.toFixed(0) + 'km' : '—'; $('rAng').textContent = L && L.ang != null ? L.ang.toFixed(0) + '°' : '—'; $('rAngS').textContent = L && L.ang != null ? KN[kindOf(L.ang)] + '・' + (Math.abs(L.dir) < 5 ? 'センター方向' : L.dir < 0 ? 'レフト方向' : 'ライト方向') : '地面からの角度';
    const o = L && L.sw; $('rOff').textContent = o ? (o.dy > 0 ? '上' : '下') + 'に' + Math.abs(o.dy).toFixed(1) + 'cm' : '—'; $('rOffS').textContent = o ? '左右' + Math.abs(o.dx).toFixed(1) + 'cm・' + (Math.abs(o.timing) < 0.5 ? 'ぴったり' : (Math.abs(o.timing) / 1000).toFixed(3) + '秒' + (o.timing < 0 ? '早い' : 'おそい')) : '上下・左右・タイミング';
    $('htLine').innerHTML = st.runs.map((r, i) => '<span' + (i === st.inning - 1 && st.mode !== 'idle' && st.mode !== 'over' ? ' class="cur"' : '') + '>' + (i + 1) + '回<b>' + (i < st.inning || st.mode === 'over' ? r : '') + '</b></span>').join('') + '<span class="tot">計<b>' + total() + '</b></span>';
    $('gRuns').textContent = total() + '点'; const be = st.best['i' + st.inn]; $('gBest').textContent = 'ベスト（' + st.inn + '回）' + (be != null ? be + '点' : '—');
    $('gAvg').textContent = S.ab ? a3(S.h / S.ab) : '—'; $('gAvgS').textContent = S.ab + '打数' + S.h + '安打' + (S.bb ? '・四球' + S.bb : '') + (S.k ? '・三振' + S.k : '');
    $('gLob').textContent = S.lob + '人'; $('gStreak').textContent = S.maxStreak + '本';
    if (st.mode === 'over') { const t = total(); $('htNote').textContent = (t >= st.inn * 2 ? 'すごい！ ' : t >= st.inn ? 'ナイスゲーム！ ' : '') + st.inn + '回で' + t + '点でした。ヒット' + S.h + '本のうち、いちばん続いたのは' + S.maxStreak + '本。残塁は' + S.lob + '人。ヒットが同じ回に集まると、点になります。'; }
    else if (st.mode !== 'idle' && L) $('htNote').textContent = L.kind === 'strike' || L.kind === 'ball' ? L.text + '。' + (L.kind === 'ball' ? 'わくの外の球は、ふらなくてOK。' : 'カーソルをボールの中心の少し下に合わせて、輪が重なった時にスイング。') : L.text + '：' + (L.ang != null ? '打球角度' + L.ang.toFixed(0) + '°（' + KN[kindOf(L.ang)] + '）・時速' + L.v.toFixed(0) + 'km。' + (L.ang < 5 ? 'もう少し下をたたくと、ライナーになります。' : L.ang > 30 ? 'もう少し上（中心の近く）をたたくと、ライナーになります。' : 'よい角度です。') : '');
    for (const [id, k] of [['htLv', 'lv'], ['htInnSel', 'inn']]) $(id).querySelectorAll('button').forEach(b => b.classList.toggle('on', +b.dataset.v === st[k]));
  }
  function labels() {
    $('vAvg').textContent = a3(EI.avg) + '（' + (EI.avg * 10).toFixed(2) + '割）';
    $('htMix').querySelectorAll('button').forEach(b => b.classList.toggle('on', (b.dataset.v === '1') === EI.mix)); $('htRun').querySelectorAll('button').forEach(b => b.classList.toggle('on', (b.dataset.v === '1') === EI.go2));
    $('vV').textContent = '時速' + EX.v + 'km'; $('vA').textContent = EX.ang + '°（' + KN[kindOf(EX.ang)] + '）'; $('vD').textContent = EX.dir === 0 ? 'センター' : (EX.dir < 0 ? 'レフトへ ' : 'ライトへ ') + Math.abs(EX.dir) + '°';
    const F = flight(EX.v / 3.6, EX.ang, EX.dir), R = resolve(F), hr = hitRate(EX.v, EX.ang);
    $('htExOut').innerHTML = 'この打球は <b>' + R.text + '</b>（落ちた所まで ' + F.dist.toFixed(1) + 'm・' + F.T.toFixed(2) + '秒' + (R.fb ? '、' + FLD[R.fb.i].n + 'が' + R.fb.t.toFixed(1) + '秒でとる' : '') + '）。<br>同じ速さ・角度で、向きを13通りに変えると、ヒットになるのは <b>' + (hr * 100).toFixed(0) + '％</b>（このページの守備での計算）。';
    drawAng(); drawHeat();
  }
  function runSim(seed) {
    const R = EI.res = simInning({ avg: EI.avg, n: 10000, mix: EI.mix, go2: EI.go2, seed });
    $('htSimOut').innerHTML = '打率 <b>' + a3(R.avg) + '</b> の打者が続くと、1回の平均は <b>' + R.mean.toFixed(3) + '点</b>（計算で出した値は ' + R.exact.toFixed(3) + '点）。9回分なら約 <b>' + (R.mean * 9).toFixed(1) + '点</b>。<br>1点も入らない回が <b>' + (R.p0 * 100).toFixed(1) + '％</b>、1点以上入る回が ' + ((1 - R.p0) * 100).toFixed(1) + '％。3人続けてヒットの確率は ' + (Math.pow(R.avg, 3) * 100).toFixed(1) + '％です。';
    $('htSmp').innerHTML = R.samples.map(s => '<li><span>' + s[0] + '</span><b' + (s[1] ? '' : ' class="z"') + '>' + s[1] + '点</b></li>').join('');
    drawBars(); drawCurve(); return R;
  }

  // ---------- 操作 ----------
  function chips(id, list, cb) { list.forEach(([v, n]) => { const b = document.createElement('button'); b.type = 'button'; b.dataset.v = v; b.textContent = n; b.addEventListener('click', () => cb(v)); $(id).appendChild(b); }); }
  chips('htLv', LV.map((l, i) => [i, l.n]), v => { st.lv = +v; ui(); });
  chips('htInnSel', [[1, '1回'], [3, '3回'], [5, '5回']], v => { if (st.mode !== 'idle' && st.mode !== 'over') return; st.inn = +v; st.runs = Array(st.inn).fill(0); st.mode = 'idle'; st.banner = null; ui(); });
  chips('htMix', [[0, 'ぜんぶシングルヒット'], [1, '長打もまじる（2025年の割合）']], v => { EI.mix = v === 1; labels(); runSim(); });
  chips('htRun', [[1, '二塁から、シングルで帰る'], [0, '1つずつ進む']], v => { EI.go2 = v === 1; labels(); runSim(); });
  function act() { if (st.mode === 'idle' || st.mode === 'over') { newGame(); const r = $('htWrap').getBoundingClientRect(); if (r.top < 0 || r.bottom > innerHeight) $('htWrap').scrollIntoView({ behavior: RM ? 'auto' : 'smooth', block: 'start' }); } else if (st.mode === 'pitch') trySwing(); }
  $('htAct').addEventListener('pointerdown', e => { if (e.button) return; e.preventDefault(); act(); });
  $('htAct').addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); act(); } });
  $('htStop').addEventListener('click', stopGame);
  function setCur(e) { const r = cvP.getBoundingClientRect(), g = padG(r.width, r.height); st.cur.x = clamp(g.ix(e.clientX - r.left), -K.PXW, K.PXW); st.cur.z = clamp(g.iz(e.clientY - r.top), K.PZ0, K.PZ1); }
  cvP.addEventListener('pointerdown', e => { if (e.button) return; e.preventDefault(); if (st.auto) return; try { cvP.setPointerCapture(e.pointerId); } catch (_) {} st.down = true; setCur(e); if (e.pointerType === 'mouse') trySwing(); });
  cvP.addEventListener('pointermove', e => { if (st.auto) return; if (e.pointerType === 'mouse' || st.down) setCur(e); });
  const up = e => { if (!st.down) return; st.down = false; if (st.auto) return; if (e.type === 'pointerup' && e.pointerType !== 'mouse') { setCur(e); trySwing(); } };
  cvP.addEventListener('pointerup', up); cvP.addEventListener('pointercancel', up);
  document.addEventListener('keydown', e => {
    const t = e.target && e.target.tagName; if (t === 'INPUT' || t === 'TEXTAREA' || t === 'SELECT' || t === 'A' || t === 'SUMMARY' || (t === 'BUTTON' && e.target.id !== 'htAct')) return;
    const r = cvP.getBoundingClientRect(); if (r.bottom < 0 || r.top > innerHeight) return;
    if (e.code === 'Space') { e.preventDefault(); if (!e.repeat) act(); return; }
    if (st.mode !== 'pitch' && st.mode !== 'windup') return; const d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] }[e.code]; if (!d) return; e.preventDefault(); const s = e.shiftKey ? 0.008 : 0.03; st.cur.x = clamp(st.cur.x + d[0] * s, -K.PXW, K.PXW); st.cur.z = clamp(st.cur.z + d[1] * s, K.PZ0, K.PZ1);
  });
  $('oAuto').addEventListener('change', e => { st.auto = e.target.checked; }); $('oMark').addEventListener('change', e => { st.mark = e.target.checked; }); $('oRing').addEventListener('change', e => { st.ring = e.target.checked; });
  $('oSound').addEventListener('change', e => { st.sound = e.target.checked; if (st.sound) snd('pop'); });
  $('aAvg').addEventListener('input', e => { EI.avg = +e.target.value / 1000; $('vAvg').textContent = a3(EI.avg) + '（' + (EI.avg * 10).toFixed(2) + '割）'; runSim(); });
  $('htSim').addEventListener('click', () => runSim());
  let lr = 0; for (const [id, k] of [['eV', 'v'], ['eA', 'ang'], ['eD', 'dir']]) $(id).addEventListener('input', e => { EX[k] = +e.target.value; cancelAnimationFrame(lr); lr = requestAnimationFrame(labels); });
  function flyDemo(o) { if (st.mode !== 'idle' && st.mode !== 'over') return false; o = o || EX; st.mode = 'idle'; st.banner = null; st.bases = [null, null, null]; st.sw = null; st.pitch = null; cam.zt = 0; startPlay({ v: o.v / 3.6, ang: o.ang, dir: o.dir, zt: K.ZMID }, true); return true; }
  $('htExGo').addEventListener('click', () => { if (!flyDemo()) { $('htExOut').innerHTML += '<br>試合のとちゅうは飛ばせません。「試合をやめる」をおしてから、ためしてください。'; return; } const r = $('htWrap').getBoundingClientRect(); if (r.top < 0 || r.bottom > innerHeight) $('htWrap').scrollIntoView({ behavior: RM ? 'auto' : 'smooth', block: 'start' }); });
  function shareText() { const S = st.stats; if (st.mode === 'over' || S.ab > 0) return '⚾ ミートを自分で当てる野球ゲームで、' + (st.mode === 'over' ? st.inn + '回 ' : '') + total() + '点！（' + S.ab + '打数' + S.h + '安打・最長' + S.maxStreak + '本つながった）ヒットをつないで点を取ろう。'; return '⚾ ミートカーソルを自分で動かして当てる野球ゲーム。3割バッターが続くと、1回に何点入る？ ヒットをつないで点を取ろう。'; }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });
  let rz = 0; window.addEventListener('resize', () => { cancelAnimationFrame(rz); rz = requestAnimationFrame(() => { drawBars(); drawCurve(); drawAng(); drawHeat(); }); });

  // ---------- はじめる ----------
  let lastT = 0;
  function loop(now) { const dt = Math.min(0.05, (now - lastT) / 1000 || 0); lastT = now; if (!st.paused) tick(dt); drawField(); drawPad(); if (chartDirty) { chartDirty = false; drawHeat(); } requestAnimationFrame(loop); }
  ui(); labels(); runSim(20261217); setTimeout(heatStep, 300);
  requestAnimationFrame(loop);
  const r3 = v => Math.round(v * 1000) / 1000;
  const outOf = (c, R) => ({ result: R.kind, text: R.text, v: r3(c.v * 3.6), angle: r3(c.ang), dir: r3(c.dir), type: R.type, dist: r3(R.F.dist), hang: r3(R.F.T), bases: R.n, runs: R.runs, fielder: R.fb ? FLD[R.fb.i].n : null, fieldedAt: R.fb ? r3(R.fb.t) : null });
  const mkB = b => (b || [0, 0, 0]).map(x => x ? { spd: K.RSPD, no: 9, col: '#f97316' } : null);
  window.__t = {
    K, CHS, PT, FLD, SV, MIX, LV,
    // ミートの計算だけ（画面は変えない）。dx・dy は cm（dy は＋でしんが上）、timing は ms（−で早い）。ch：打順の番号（0〜8）、pitch：球種のキー、bases：[1,0,1] など、outs
    hit(o) { o = o || {}; const c = contactCalc({ dx: o.dx, dy: o.dy, timing: o.timing, ch: o.ch != null ? CHS[o.ch] : undefined, pt: o.pitch ? PT.find(p => p.k === o.pitch) : undefined, zt: o.zt }); if (!c.ok) return { result: 'miss', text: c.why === 'tip' ? 'かすっただけ' : '空振り', why: c.why }; return outOf(c, resolve(flight(c.v, c.ang, c.dir, c.zt), mkB(o.bases), o.outs || 0)); },
    // 打球を直接決める。v は時速km
    ball(o) { o = o || {}; const c = { v: (o.v == null ? 143 : o.v) / 3.6, ang: o.angle == null ? 14 : o.angle, dir: o.dir || 0 }; return outOf(c, resolve(flight(c.v, c.ang, c.dir, K.ZMID), mkB(o.bases), o.outs || 0)); },
    hitRate(o) { o = o || {}; return r3(hitRate(o.v == null ? 143 : o.v, o.angle == null ? 14 : o.angle, o.n)); },
    simInning(o) { const R = simInning(o); return { avg: R.avg, n: R.n, mean: r3(R.mean), exact: r3(R.exact), p0: r3(R.p0), exactP0: r3(R.exactP0), dist: R.dist.map(r3), hitRate: r3(R.hitRate), samples: R.samples }; },
    exact(avg, mix, go2) { const e = exactInning(avg, !!mix, go2 !== false); return { mean: r3(e.mean), p0: r3(e.p0) }; },
    pitchInfo(k) { const P = pitchInfo(PT.find(p => p.k === k) || PT[0], K.ZMID); return { T: r3(P.T), vp: r3(P.vp * 3.6), desc: r3(P.desc) }; },
    start(o) { o = o || {}; if (o.innings) st.inn = o.innings; if (o.level != null) st.lv = o.level; if (o.auto != null) { st.auto = !!o.auto; $('oAuto').checked = st.auto; } if (o.seed != null) { R0 = rng(o.seed); RA = rng(o.seed + 7); } newGame(); },
    stop() { stopGame(); },
    // 次の球を投げさせる（コースを決められる）→ ずれを決めてふる → 結果が出るまで進める
    swing(o) { o = o || {}; if (st.mode === 'idle' || st.mode === 'over') newGame(); let g = 0; while (st.mode === 'wait' && g++ < 5000) tick(0.01); if (st.mode !== 'windup' && st.mode !== 'pitch') return null; if (o.pitch || o.x != null || o.z != null) { const keep = st.auto; st.auto = false; nextPitch({ k: o.pitch, x: o.x, z: o.z }); st.auto = keep; } st.pitch.plan = null; while (st.mode === 'windup' && g++ < 9000) tick(0.01); const p = st.pitch, lv = LV[st.lv], tA = p.T * lv.slow + (o.timing || 0) * lv.slow / 1000; while (st.mode === 'pitch' && st.ts < tA - 0.002 && g++ < 99999) tick(0.002); if (o.take) { while (st.mode === 'pitch' && g++ < 99999) tick(0.01); return { result: st.last && st.last.text }; } st.cur.x = p.x + (o.dx || 0) * lv.mag / 100; st.cur.z = p.z + (o.dy || 0) * lv.mag / 100; doSwing({ dx: o.dx || 0, dy: o.dy || 0, timing: o.timing || 0 }); while ((st.mode === 'pitch' || st.mode === 'play') && g++ < 99999) tick(0.01); return { result: st.last && st.last.kind, text: st.last && st.last.text, v: st.last && st.last.v != null ? r3(st.last.v) : null, angle: st.last && st.last.ang != null ? r3(st.last.ang) : null }; },
    fly(o) { return flyDemo(o ? { v: o.v == null ? EX.v : o.v, ang: o.angle == null ? EX.ang : o.angle, dir: o.dir == null ? EX.dir : o.dir } : null); },
    // おてほん（自動）で、試合が終わるまで早送りする
    autoGame(o) { o = o || {}; this.start({ innings: o.innings || 3, level: o.level || 0, auto: true, seed: o.seed }); let g = 0; while (st.mode !== 'over' && g++ < 400000) tick(0.02); st.auto = false; $('oAuto').checked = false; ui(); return this.s; },
    set(o) { o = o || {}; if (o.calm != null) RM = !!o.calm; if (o.level != null) st.lv = o.level; if (o.avg != null) { EI.avg = o.avg; $('aAvg').value = Math.round(o.avg * 1000); } if (o.mix != null) EI.mix = !!o.mix; if (o.go2 != null) EI.go2 = !!o.go2; if (o.ex) { Object.assign(EX, o.ex); $('eV').value = EX.v; $('eA').value = EX.ang; $('eD').value = EX.dir; } ui(); labels(); if (o.avg != null || o.mix != null || o.go2 != null) runSim(o.seed); },
    pause(b) { st.paused = b !== false; },
    step(sec) { const n = Math.max(1, Math.round(sec * 100)); for (let i = 0; i < n; i++) tick(sec / n); drawField(); drawPad(); },
    heatDone() { return heatCol >= HV.length; },
    get s() { const S = st.stats; return { mode: st.mode, level: st.lv, innings: st.inn, inning: st.inning, outs: st.outs, balls: st.balls, strikes: st.strikes, bases: st.bases.map(b => b ? 1 : 0), runs: st.runs.slice(), total: total(), order: st.order, stats: Object.assign({}, S), avg: S.ab ? r3(S.h / S.ab) : null, last: st.last ? Object.assign({}, st.last) : null, pitch: st.pitch ? { k: st.pitch.pt.k, x: r3(st.pitch.x), z: r3(st.pitch.z), strike: st.pitch.strike, T: r3(st.pitch.T) } : null, cur: { x: r3(st.cur.x), z: r3(st.cur.z) }, marks: st.marks.length, calm: RM, sound: st.sound, auto: st.auto, banner: st.banner ? st.banner.text : null, cam: r3(cam.z), sim: EI.res ? { avg: EI.res.avg, mean: r3(EI.res.mean), exact: r3(EI.res.exact) } : null, ex: Object.assign({}, EX), share: shareText() }; },
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


def build():
    url = f"{BASE}/sims/{SLUG}/"
    og_t = OG_T.replace("\n", "")
    for s, _, _ in REL: assert os.path.isdir(os.path.join(ROOT, "sims", s)), s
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
    js = (JS.replace("__K__", json.dumps(K, ensure_ascii=False)).replace("__CHS__", json.dumps(CHARS, ensure_ascii=False))
          .replace("__PT__", json.dumps(PITCH, ensure_ascii=False)).replace("__FLD__", json.dumps(FIELD, ensure_ascii=False))
          .replace("__SV__", json.dumps(SV)).replace("__MIX__", json.dumps(MIX)).replace("__LV__", json.dumps(LV, ensure_ascii=False)))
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
    <p class="ht-note" style="font-weight:400">{esc(NOTE)}</p>
    <p class="ht-note" style="font-weight:400">⚾ 遠くへ飛ばすしくみ（いちばん飛ぶ角度・回転・バレルゾーン）は、<a href="../yakyu-homerun/">ホームランのしくみ 打撃シミュレーター</a> でたしかめられます。</p>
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
    print(f"  塁間{K['BASE']}m 投本間{K['PD']}m  KD {KD:.6f}  ストレート {P_FAST['T']:.3f}秒 打つ点で時速{kmh(P_FAST['vp']):.1f}km 落ちる角度{P_FAST['desc']:.1f}°")
    print(f"  12チーム合計 打率{AVG}（{N_H}/{N_AB}） 単打・二塁打・三塁打・本塁打 {MIX}  1試合{RPG:.3f}点")
    print(f"  バット {DEG_BAT_MS:.2f}°/ms  打球の向き {DEG_DIR_MS:.2f}°/ms  フェアは±{FAIR_MS:.1f}ms  一塁まで{T_FIRST:.2f}秒")
    for p in (AVG, 0.3):
        print(f"  打率{p}: 1つずつ {exact_inning(p, go2=False)}  二塁から {exact_inning(p)}  長打まじり {exact_inning(p, mix=True)}")
    for dy in (1, 0, -1, -2):
        c = contact(dy=dy); print(f"  dy={dy:+}cm: 時速{kmh(c['v']):.0f}km {c['ang']:.1f}° 向き{c['dir']:+.1f}°")
