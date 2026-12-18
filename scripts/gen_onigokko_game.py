# -*- coding: utf-8 -*-
"""おにごっこゲーム（2026-12-18・リクエスト「たのしいおにごっこ」「おにご」「たのしいおにごっこ」）
   sims/onigokko-game/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_onigokko_game.py
   上から見た公園で、にげる役／おに役になって遊ぶ。あそび方は こおりおに・ふえおに・色おに の3つ。
   通信なし・保存なし。公園の広さ・おにの速さ・時間などは、このページで決めた設定（めやす）＝定数 K。
   出どころのある数字は SRC（スポーツ庁の50m走）だけ。ダッシュの速さは SRC から計算する。
   実験モード（まっすぐ追う／先回り）の時間は、このスクリプトとページの JS が同じ式で計算する。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "onigokko-game"
NAME = "おにごっこゲーム"
CAT = "あそぶ・実験"
TITLE = "おにごっこゲーム｜こおりおに・ふえおに・色おにを公園であそぶ＋追いかけ方の実験｜シミュラボ"
DESC = ("上から見た公園で、おにからにげる（または、おにになってつかまえる）無料のおにごっこゲーム。"
        "こおりおに・ふえおに・色おにの3つのあそび方と、3つのむずかしさをえらべます。指でなぞるだけで動かせて、キーボードでも遊べます。"
        "木やすべり台にかくれる、ダッシュのスタミナ、時間までにげきったらクリア。"
        "「まっすぐ追う」と「先回りする」をくらべる実験モードと、小学5年生の50m走の全国平均（スポーツ庁）から計算した走る速さのめやすつき。")
OG_T = "おにごっこゲーム\nこおりおに・ふえおに・色おに"
OG_D = "上から見た公園で、おにからにげきろう。こおりおに・ふえおに・色おにの3つ。おに役でも遊べる。追いかけ方の実験モードつき。"
H1 = "おにごっこゲーム<br>こおりおに・ふえおに・色おに"
LEAD = ("上から見た公園で、おにからにげるゲームです。画面を指でなぞると、なぞった向きに走ります。時間までにげきったらクリアです。"
        "こおりおに・ふえおに・色おにの3つから選べて、おに役でも遊べます。下の実験モードでは、「まっすぐ追う」と「先回りする」のどちらが早くつかまえられるかを、図でくらべられます。")
REQS = ["たのしいおにごっこ", "おにご", "たのしいおにごっこ"]
REQ_WHY = "たのしそう"
NOTE = ("💌 リクエストから生まれました：" + "".join(f"「{r}」" for r in REQS) + f"（理由「{REQ_WHY}」）。"
        "3つのリクエストをまとめて、1つのゲームにしました。"
        "公園の広さ・おにの速さ・時間などは、このページで決めた設定（めやす）です。ダッシュの速さだけは、スポーツ庁の調査の数字から計算しています（くわしくは下の解説と参考資料）。")

# ---------- 出どころのある数字（REFS を参照） ----------
SRC = dict(T50_M=9.50, T50_F=9.76, N50_M=500206, N50_F=481659,   # 小学5年生の50m走 全国平均（秒）と児童数：スポーツ庁 令和6年度
           T50_M_H20=9.39, T50_F_H20=9.64,                          # 同 平成20年度
           BOUGUER=1732)                                            # 追跡曲線：ブーゲが一般的に考えた年
V_M, V_F = 50 / SRC["T50_M"], 50 / SRC["T50_F"]                     # 50mを走る平均の速さ m/s（このページが計算）

# ---------- 定数（V_DASH・V_M・V_F 以外は、すべてこのページで決めた設定＝めやす） ----------
K = dict(
    WL=20, WS=15,          # 公園の広さ（m）：長い辺・短い辺
    BODY=0.36,             # 体の半径（m）
    CATCH=0.78,            # タッチになる、体の中心どうしのきょり（m）
    THAW=0.85,             # こおりおに：なかまをとかすきょり（m）
    V_JOG=3.2,             # あなたの、ふつうに走る速さ（m/s）
    V_DASH=round(V_M, 2),  # あなたのダッシュの速さ（m/s）＝小5男子の50m走の平均の速さ
    ST_USE=3.0,            # スタミナが満タンから0になるまでの、ダッシュの秒数
    ST_REC=6.0,            # スタミナが0から満タンにもどる秒数
    ST_BACK=0.35,          # 使い切ったあと、ここまでもどるとまたダッシュできる（0〜1）
    ACC=9,                 # 速さの変わりやすさ
    N_RUN=5,               # にげる人の数（あなたをふくむ）
    N_ONI=dict(kori=2, fue=1, iro=1),
    T_RUN=dict(kori=45, fue=40, iro=42),   # にげる役の制限時間（秒）
    T_ONI=dict(kori=60, fue=50, iro=49),   # おに役の制限時間（秒）
    CALL_T=7,              # 色おに：色が変わる間かく（秒）
    IRO_GOAL=3,            # 色おに・おに役：つかまえる人数
    SAFE_M=0.7,            # 色おに：その色のものから、このきょり（m）までならセーフ
    IMM=1.5,               # こおりおに：とけた直後、つかまらない時間（秒）
    REST=1.2,              # おにがタッチしたあと、ひとやすみする時間（秒）
    NEW_REST=1.5,          # ふえおに：新しくおにになった人が動き出すまで（秒）
    CD=3,                  # はじめのカウントダウン（秒）
    SENSE=6, NEAR=2.2, RESCUE_SAFE=4.5, AI_BURST=1.3,
    DIFF=dict(
        easy=dict(nm="やさしい", oniV=2.5, runV=2.3, lead=0, see=7),
        normal=dict(nm="ふつう", oniV=3.3, runV=2.8, lead=0.5, see=9),
        hard=dict(nm="むずかしい", oniV=4.1, runV=3.3, lead=1, see=12),
    ),
    STICK=44, STICK_DASH=1.35,
    COLS=["r", "b", "y", "g"],
    CN=dict(r="あか", b="あお", y="きいろ", g="みどり"),
    CH=dict(r="#e5484d", b="#2f6fed", y="#f5b800", g="#16a34a"),
    # 公園にあるもの（長い辺を横にしたときの位置 m）。solid＝通れない／hide＝おにの目をさえぎる
    OBS=[
        dict(t="tree", x=4.4, y=3.6, r=0.95, col="g", solid=1, hide=1, nm="木"),
        dict(t="tree", x=15.6, y=11.2, r=1.0, col="g", solid=1, hide=1, nm="木"),
        dict(t="tree", x=16.0, y=3.0, r=0.8, col="g", solid=1, hide=1, nm="木"),
        dict(t="slide", x=10.0, y=7.5, w=3.0, h=1.3, col="r", solid=1, hide=1, nm="すべりだい"),
        dict(t="tunnel", x=2.2, y=7.5, r=0.8, col="r", solid=1, hide=1, nm="トンネル"),
        dict(t="bench", x=4.2, y=11.4, w=2.0, h=0.7, col="b", solid=1, hide=0, nm="ベンチ"),
        dict(t="fount", x=17.9, y=7.2, r=0.5, col="b", solid=1, hide=0, nm="みずのみば"),
        dict(t="sand", x=10.4, y=2.6, w=3.0, h=2.0, col="y", solid=0, hide=0, nm="すなば"),
        dict(t="flower", x=12.4, y=13.4, w=2.6, h=1.0, col="y", solid=0, hide=0, nm="はなばたけ"),
    ],
    SP_RUN=[[9.4, 13.4], [2.0, 2.0], [18.0, 13.2], [1.8, 13.2], [18.4, 1.6]],
    SP_ONI=[[10.0, 5.4], [12.2, 9.6]],
    # 実験モード
    LAB_D=10, LAB_HZ=400, LAB_MAX=60, LAB_U=4.2,
    V_M=V_M, V_F=V_F,
)


# ---------- 実験モードの計算（JS と同じ式） ----------
def intercept(d, v, u, deg):
    """先回り：にげる人がまっすぐ進むとして、ぶつかる点へまっすぐ走るときの時間。追いつけないときは None"""
    c = math.cos(math.radians(deg))
    A, B, C = u * u - v * v, 2 * d * u * c, d * d
    if abs(A) < 1e-12:
        return (-C / B) if B < -1e-12 else None
    disc = B * B - 4 * A * C
    if disc < 0:
        return None
    r = sorted(((-B - math.sqrt(disc)) / (2 * A), (-B + math.sqrt(disc)) / (2 * A)))
    for t in r:
        if t > 1e-9:
            return t
    return None


def pursuit(d, v, u, deg, pts=None):
    """まっすぐ追う：いつも相手のいる方へ走るときの時間（数値計算）。LAB_MAX 秒で追いつけないときは None"""
    th = math.radians(deg); c, s = math.cos(th), math.sin(th)
    dt = 1 / K["LAB_HZ"]; ox = oy = t = 0.0; n = 0
    while t < K["LAB_MAX"]:
        rx, ry = d + u * c * t, u * s * t
        L0 = math.hypot(rx - ox, ry - oy)
        if L0 <= v * dt:                      # もうすぐタッチ：のこりは「近づく速さ」で割る
            close = v - (u * c * (rx - ox) + u * s * (ry - oy)) / (L0 or 1)
            te = t + (L0 / close if close > 1e-9 else 0)
            if pts is not None: pts.append((d + u * c * te, u * s * te))
            return te
        mx, my = d + u * c * (t + dt / 2), u * s * (t + dt / 2)      # きざみのまん中での相手の場所をねらう（ずれを小さくする）
        dx, dy = mx - ox, my - oy; L = math.hypot(dx, dy)
        ox += dx / L * v * dt; oy += dy / L * v * dt; t += dt; n += 1
        if pts is not None and n % 8 == 0: pts.append((ox, oy))
    return None


LAB_ROWS = []
for _u, _lab in ((K["V_JOG"], f"秒速{K['V_JOG']}m（このゲームの、ふつうに走る速さ）"), (K["LAB_U"], f"秒速{K['LAB_U']}m（実験モードのはじめの値）"),
                 (V_F, f"秒速{V_F:.2f}m（小5女子の50m走の平均の速さ）")):
    tp, ti = pursuit(K["LAB_D"], V_M, _u, 90), intercept(K["LAB_D"], V_M, _u, 90)
    closed = K["LAB_D"] * V_M / (V_M * V_M - _u * _u)     # よこににげる場合の、古くから知られている式
    assert abs(tp - closed) < 0.05, (tp, closed)
    LAB_ROWS.append((_lab, tp, ti))
assert pursuit(10, 5, 5, 90) is None and intercept(10, 5, 5, 90) is None


def lab_table():
    rows = "".join(f"<tr><td>{lab}</td><td>{tp:.1f}秒（{tp * V_M:.0f}m走る）</td><td>{ti:.1f}秒（{ti * V_M:.0f}m走る）</td><td>{tp - ti:.1f}秒</td></tr>" for lab, tp, ti in LAB_ROWS)
    return ('<div class="tbl-scroll"><table><thead><tr><th>にげる人の速さ</th><th>まっすぐ追う</th><th>先回りする</th><th>ちがい</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def lab_svg():
    d, v, u = K["LAB_D"], V_M, K["LAB_U"]
    pts = [(0.0, 0.0)]; tp = pursuit(d, v, u, 90, pts); ti = intercept(d, v, u, 90)
    ymax = u * tp
    sc = 250 / max(d, ymax); X = lambda x: 50 + x * sc; Y = lambda y: 300 - y * sc
    path = " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in pts)
    los = "".join(f'<line x1="{X(v * t * math.sqrt(1 - (u / v) ** 2)):.1f}" y1="{Y(u * t):.1f}" x2="{X(d):.1f}" y2="{Y(u * t):.1f}" stroke="#2f6fed" stroke-width="1" stroke-dasharray="3 4" opacity=".55"/>'
                  for t in [ti * k / 4 for k in range(1, 4)])
    return ('<figure style="margin:14px 0"><svg viewBox="0 0 360 330" role="img" '
            f'aria-label="おにの追いかけ方の図。まっすぐ追うと曲がった道になり{tp:.1f}秒、先回りするとまっすぐな道になり{ti:.1f}秒でつかまえる" '
            'style="width:100%;max-width:460px;height:auto;display:block;margin:0 auto;background:#f6f8fb;border-radius:12px">'
            f'<line x1="{X(d):.1f}" y1="{Y(0):.1f}" x2="{X(d):.1f}" y2="{Y(ymax):.1f}" stroke="#16a34a" stroke-width="3" stroke-linecap="round"/>'
            f'{los}'
            f'<polyline points="{path}" fill="none" stroke="#d97706" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<line x1="{X(0):.1f}" y1="{Y(0):.1f}" x2="{X(d):.1f}" y2="{Y(u * ti):.1f}" stroke="#2f6fed" stroke-width="3" stroke-linecap="round"/>'
            f'<circle cx="{X(0):.1f}" cy="{Y(0):.1f}" r="7" fill="#d7263d"/><text x="{X(0) - 4:.1f}" y="{Y(0) + 22:.1f}" font-size="12" fill="#14181d" text-anchor="middle">おに</text>'
            f'<circle cx="{X(d):.1f}" cy="{Y(0):.1f}" r="7" fill="#16a34a"/><text x="{X(d):.1f}" y="{Y(0) + 22:.1f}" font-size="12" fill="#14181d" text-anchor="middle">にげる人</text>'
            f'<circle cx="{X(d):.1f}" cy="{Y(u * ti):.1f}" r="5" fill="#2f6fed"/><text x="{X(d) - 10:.1f}" y="{Y(u * ti) + 4:.1f}" font-size="12" fill="#1d4fc4" text-anchor="end" font-weight="700">先回り {ti:.1f}秒</text>'
            f'<circle cx="{X(d):.1f}" cy="{Y(ymax):.1f}" r="5" fill="#d97706"/><text x="{X(d) - 10:.1f}" y="{Y(ymax) + 14:.1f}" font-size="12" fill="#b45309" text-anchor="end" font-weight="700">まっすぐ追う {tp:.1f}秒</text>'
            '</svg><figcaption style="font-size:12.5px;color:var(--ink-2);text-align:center;margin-top:6px">'
            f'図：{d}mはなれた人が、よこ（図の上）へ秒速{u}mでにげるとき。おには秒速{v:.2f}m。オレンジ＝いつも相手のいる方へ走る／青＝ぶつかる点へまっすぐ走る。'
            '青い点線は「相手が見える向き」で、先回りのあいだは向きが変わりません（このページの計算）。</figcaption></figure>')


def speed_table():
    def row(lab, t, n): return f"<tr><td>{lab}</td><td>{t:.2f}秒</td><td>{n}</td><td>秒速{50 / t:.2f}m</td><td>時速{50 / t * 3.6:.1f}km</td></tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>小学5年生</th><th>50m走の全国平均</th><th>人数</th><th>平均の速さ（計算）</th><th>時速になおすと</th></tr></thead><tbody>'
            + row("男子（令和6年度）", SRC["T50_M"], f'{SRC["N50_M"]:,}人') + row("女子（令和6年度）", SRC["T50_F"], f'{SRC["N50_F"]:,}人')
            + row("男子（平成20年度）", SRC["T50_M_H20"], "—") + row("女子（平成20年度）", SRC["T50_F_H20"], "—")
            + '</tbody></table></div>')


def set_table():
    D = K["DIFF"]
    rows = [
        ("公園の広さ", f"{K['WL']}m×{K['WS']}m", "設定"),
        ("あなたの、ふつうに走る速さ", f"秒速{K['V_JOG']}m", "設定"),
        ("あなたのダッシュの速さ", f"秒速{K['V_DASH']}m（時速{K['V_DASH'] * 3.6:.1f}km）", f"小5男子の50m走の全国平均{SRC['T50_M']:.2f}秒から計算"),
        ("ダッシュのスタミナ", f"満タンから{K['ST_USE']:g}秒で空になり、{K['ST_REC']:g}秒で満タンにもどる", "設定"),
        ("おにの速さ（コンピューター）", "・".join(f"{D[k]['nm']} 秒速{D[k]['oniV']}m" for k in ("easy", "normal", "hard")), "設定"),
        ("にげる人の速さ（コンピューター）", "・".join(f"{D[k]['nm']} 秒速{D[k]['runV']}m" for k in ("easy", "normal", "hard")) + f"。おにが近いと、少しの間{K['AI_BURST']}倍", "設定"),
        ("タッチになるきょり", f"体の中心どうしが{K['CATCH']}mより近い", "設定"),
        ("おにのひとやすみ", f"タッチしたあと{K['REST']}秒は動かない", "設定"),
        ("にげる人の数", f"{K['N_RUN']}人（にげる役のときは、あなた＋なかま{K['N_RUN'] - 1}人）", "設定"),
    ]
    return ('<div class="tbl-scroll"><table><thead><tr><th>もの</th><th>このゲームの値</th><th>出どころ</th></tr></thead><tbody>'
            + "".join(f"<tr><td>{a_}</td><td>{b}</td><td>{c}</td></tr>" for a_, b, c in rows) + '</tbody></table></div>')


def rule_table():
    N, TR, TO = K["N_ONI"], K["T_RUN"], K["T_ONI"]
    return ('<div class="tbl-scroll"><table><thead><tr><th>あそび方</th><th>ルール</th><th>にげる役のクリア</th><th>おに役のクリア</th></tr></thead><tbody>'
            f'<tr><td>🧊 こおりおに</td><td>おには{N["kori"]}人。タッチされると、こおって動けない。なかまがタッチすると、とける。</td>'
            f'<td>{TR["kori"]}秒たったとき、1人でもこおっていなければクリア</td><td>{TO["kori"]}秒のうちに、{K["N_RUN"]}人ぜんいんを同時にこおらせる</td></tr>'
            f'<tr><td>👹 ふえおに</td><td>おには1人からスタート。タッチされた人は、おにになる。おにがどんどんふえる。</td>'
            f'<td>{TR["fue"]}秒、あなたがつかまらなければクリア</td><td>{TO["fue"]}秒のうちに、{K["N_RUN"]}人ぜんいんをつかまえる</td></tr>'
            f'<tr><td>🎨 色おに</td><td>{K["CALL_T"]}秒ごとに色が変わる。その色のものにさわっている間は、つかまらない。</td>'
            f'<td>{TR["iro"]}秒、あなたがつかまらなければクリア</td><td>{TO["iro"]}秒のうちに、{K["IRO_GOAL"]}人つかまえる</td></tr>'
            '</tbody></table></div>')


def color_table():
    rows = ""
    for c in K["COLS"]:
        names = []
        for o in K["OBS"]:
            if o["col"] == c and o["nm"] not in names: names.append(o["nm"])
        rows += f'<tr><td><span style="display:inline-block;width:12px;height:12px;border-radius:50%;background:{K["CH"][c]};margin-right:6px"></span>{K["CN"][c]}</td><td>{"・".join(names)}</td></tr>'
    return f'<div class="tbl-scroll"><table><thead><tr><th>色</th><th>公園にあるもの</th></tr></thead><tbody>{rows}</tbody></table></div>'


_tp0, _ti0 = LAB_ROWS[1][1], LAB_ROWS[1][2]
_tpF, _tiF = LAB_ROWS[2][1], LAB_ROWS[2][2]
D_ = K["DIFF"]

FAQ = [
    ("どうやって動かしますか？",
     "スマホやタブレットでは、公園の絵の上に指をおいて、行きたい向きへなぞります。指をおいた場所がスティックのまん中になります。"
     "大きくなぞる（外がわの輪をこえる）とダッシュになります。パソコンでは、矢印キーかW・A・S・Dキーで動き、シフトキーかスペースキーでダッシュです。マウスでなぞっても動かせます。"),
    ("小さい子でも遊べますか？",
     f"むずかしさを「やさしい」にすると、おには秒速{D_['easy']['oniV']}mで、あなたのふつうの速さ（秒速{K['V_JOG']}m）よりおそくなります。"
     "ダッシュを使わなくても、おにからはなれるように走るだけでにげきれます。あそび方は、ルールがいちばんかんたんな「ふえおに」からがおすすめです。"),
    ("おに役でも遊べますか？",
     "遊べます。「① やくを えらぶ」で「おに」をえらぶと、あなたがおにになって、にげる人をつかまえます。"
     "にげる人は、あなたが近づくとはなれるように走ります。かべのすみに追いこんだり、にげる先へ先回りしたりすると、つかまえやすくなります。"),
    ("まっすぐ追うのと、先回りするのは、どちらが早くつかまえられますか？",
     f"先回りです。{K['LAB_D']}mはなれた人が、よこへ秒速{K['LAB_U']}mでにげるとき、おに（秒速{V_M:.2f}m）がいつも相手のいる方へ走ると{_tp0:.1f}秒、"
     f"ぶつかる点へまっすぐ走ると{_ti0:.1f}秒でした（このページの計算）。相手がまっすぐにげ続けるなら、先回りのほうがいつも早いか、同じです。"),
    ("木のうしろにかくれると、見つからないのですか？",
     "このゲームのおに（コンピューター）は、木・すべりだい・トンネルの向こうがわにいる人が見えません。見えなくなると、さいごに見た場所まで行って、それから公園を歩いてさがします。"
     f"ただし、{K['NEAR']}mより近いと、かくれていても見つかります（設定）。ベンチとみずのみばは低いので、かくれられません。"),
    ("ダッシュの速さは、どうやって決めましたか？",
     f"スポーツ庁の「令和6年度 全国体力・運動能力、運動習慣等調査」で、小学5年生の男子の50m走の全国平均は{SRC['T50_M']:.2f}秒でした。"
     f"50m÷{SRC['T50_M']:.2f}秒＝秒速{V_M:.2f}mなので、これをダッシュの速さにしました。スタートの加速もふくめた、50mぜんたいの平均の速さです。"),
    ("記録や名前は、どこかに送られますか？",
     "送られません。このゲームは通信をしないので、名前を入れるところもありません。結果も保存していないので、ページを閉じると消えます。"),
    ("ほんとうの公園のおにごっこと、どこがちがいますか？",
     "ゲームでは、走る速さがずっと同じで、つかれるのはダッシュのスタミナだけです。ころんだり、すべったりもしません。"
     "ほんとうのおにごっこでは、まわりの人やものにぶつからないように、よく見て走りましょう。"),
]
REL = [("soccer-dribble", "⚽", "サッカー ドリブルゲーム"), ("minna-de-game", "🎮", "みんなでゲーム"),
       ("sakana-mure", "🐟", "魚の群れシミュレーター"), ("reaction-test", "⚡", "反応速度テスト"),
       ("boids", "🐦", "鳥の群れシミュレーター（ボイド）"), ("maze-ai", "🧩", "迷路をAIが解く 探索アルゴリズム対決")]

QUIZ = [
    ("問1　よこへにげる人を追うとき、早くつかまえられるのは「まっすぐ追う」と「先回りする」のどちら？",
     f"<b>先回りする</b>。上の図の条件では、まっすぐ追うと{_tp0:.1f}秒、先回りだと{_ti0:.1f}秒でした。"),
    ("問2　先回りがうまくいっているとき、相手が見える向きはどうなる？",
     "<b>変わらない</b>。相手が見える向きが同じまま、きょりだけがちぢんでいくと、やがてぶつかります。"),
    (f"問3　小学5年生の男子の50m走の全国平均は{SRC['T50_M']:.2f}秒。平均の速さは、秒速およそ何m？",
     f"<b>秒速およそ{V_M:.1f}m</b>。50÷{SRC['T50_M']:.2f}＝{V_M:.2f}です。時速になおすと、およそ{V_M * 3.6:.0f}kmです。"),
    ("問4　おにと同じ速さでよこへにげると、おにがまっすぐ追うだけで追いつける？",
     f"<b>追いつけない</b>。このページの計算では、{K['LAB_MAX']}秒たっても追いつきませんでした。同じ速さなら、かべやすみに追いこむ必要があります。"),
    ("問5　色おにで、つかまらないのはどんなとき？",
     f"<b>言われた色のものに、さわっているとき</b>。このゲームでは、その色のものから{K['SAFE_M']}mまでならセーフです（設定）。"),
]

ARTICLE = f"""
<h2>あそび方：指でなぞって、時間までにげきる</h2>
<p><b>公園の絵を指でなぞると、なぞった向きに走ります。時間までおににつかまらなければクリアです。</b></p>
<ol>
<li><b>やくをえらぶ</b>：「にげる」か「おに」をえらびます。</li>
<li><b>あそび方をえらぶ</b>：こおりおに・ふえおに・色おにの3つです。</li>
<li><b>むずかしさをえらぶ</b>：やさしい・ふつう・むずかしいの3つです。はじめは「やさしい」がおすすめです。</li>
<li><b>「スタート」をおす</b>：{K['CD']}秒のカウントダウンのあと、はじまります。</li>
</ol>
<ul>
<li><b>スマホ・タブレット</b>：絵の上に指をおいて、行きたい向きへなぞります。大きくなぞるとダッシュです。「💨 ダッシュ」ボタンをおしている間もダッシュします。</li>
<li><b>パソコン</b>：矢印キーか W・A・S・D キーで動きます。シフトキーかスペースキーでダッシュです。</li>
<li><b>ダッシュ</b>：スタミナを使います。満タンから{K['ST_USE']:g}秒で空になり、空になると少し休むまでダッシュできません。</li>
<li><b>かくれる</b>：木・すべりだい・トンネルのうしろにいると、おに（コンピューター）から見えなくなります。</li>
</ul>

<h2>3つのあそび方のルール</h2>
{rule_table()}
<p>色おにで使う色と、公園にあるものは、次のとおりです。色が言われると、その色のものが光ります。</p>
{color_table()}

<h2>にげるコツ・おにのコツ</h2>
<ul>
<li><b>にげる役</b>：おにと自分の間に、木やすべりだいをはさみましょう。おにが回りこんできたら、反対がわへ回ります。</li>
<li><b>にげる役</b>：ダッシュは、おにがすぐ近くに来たときまでとっておきます。使い切ると、しばらくふつうの速さでしか走れません。</li>
<li><b>にげる役</b>：公園のすみは、にげ道が少なくなります。まん中のほうが、どの向きにもにげられます。</li>
<li><b>おに役</b>：相手のいる場所ではなく、相手が<b>これから行く場所</b>へ走りましょう。下で説明する「先回り」です。</li>
<li><b>おに役</b>：かべやすみに追いこむと、相手のにげ道がへります。</li>
</ul>

<h2>追いかけ方の考え方：まっすぐ追うより、先回りが早い</h2>
<p><b>相手がまっすぐにげているなら、相手のいる方へ走るより、ぶつかる点へまっすぐ走るほうが、早くつかまえられます。</b></p>
{lab_svg()}
<ul>
<li><b>まっすぐ追う</b>：いつも「いま相手がいる方」へ走ります。相手が動くので、自分の道は曲がります。この曲がった道は「追跡曲線」とよばれ、フランスの科学者ブーゲが{SRC['BOUGUER']}年に、船が船を追う問題として考えました。</li>
<li><b>先回りする</b>：相手の速さと向きを見て、「ここでぶつかる」という点へまっすぐ走ります。道はまっすぐなので、走るきょりが短くなります。</li>
</ul>
<p>{K['LAB_D']}mはなれた人が、よこへにげるときの時間を、このページで計算しました。おにの速さは、秒速{V_M:.2f}m（小5男子の50m走の平均の速さ）です。</p>
{lab_table()}
<p>にげる人が速くなるほど、ちがいは大きくなります。速さがほとんど同じ（秒速{V_M:.2f}mと{V_F:.2f}m）だと、まっすぐ追うやり方では{_tpF:.0f}秒もかかりますが、先回りなら{_tiF:.1f}秒です。同じ速さでよこへにげられると、どちらのやり方でも追いつけません。</p>
<h3>先回りの見分け方：「見える向き」が変わらない</h3>
<p>先回りがうまくいっているとき、おにから見て、相手のいる向きはずっと同じです（図の青い点線が、どれも同じ向きになっています）。船の世界では、「相手の船が見える向きが変わらないまま近づいてくるときは、ぶつかる」と考えて、ぶつからないように向きを変えます。おにごっこでは、その反対に、わざと「見える向きが変わらない」ように走れば、つかまえられるわけです。</p>
<p>このゲームのおに（コンピューター）は、「やさしい」ではまっすぐ追い、「ふつう」では半分だけ先回りし、「むずかしい」ではしっかり先回りします（設定）。むずかしいおにから にげるときは、まっすぐ走り続けないで、向きをこまめに変えましょう。先回りは「相手がそのまま進む」と考えて走るので、向きを変えられると外れます。</p>

<h2>子どもの走る速さのめやす（スポーツ庁の調査）</h2>
<p><b>小学5年生の50m走の全国平均は、男子{SRC['T50_M']:.2f}秒、女子{SRC['T50_F']:.2f}秒です（令和6年度）。</b>50mをこの時間で走るので、平均の速さは秒速5mあまり、時速になおすと18〜19kmほどです。</p>
{speed_table()}
<ul>
<li>「平均の速さ」は、50m÷タイムで、このページが計算した値です。スタートで速さを上げていく時間もふくむので、いちばん速いしゅんかんは、これより速くなります。</li>
<li>平成20年度とくらべると、令和6年度の平均は、男子で{SRC['T50_M'] - SRC['T50_M_H20']:.2f}秒、女子で{SRC['T50_F'] - SRC['T50_F_H20']:.2f}秒おそくなっています。</li>
<li>このゲームのダッシュ（秒速{K['V_DASH']}m）は、小5男子の平均の速さです。{K['WL']}mの公園のはしからはしまで、{K['WL'] / K['V_DASH']:.1f}秒で走れます。</li>
</ul>

<h2>このゲームの設定（めやす）</h2>
<p>ダッシュの速さのほかは、遊びやすいように、このページで決めた値です。調査や決まりにもとづく数字ではありません。</p>
{set_table()}

<h2>たしかめクイズ</h2>
<div class="og-quiz">{"".join(f"<details><summary>{q}</summary><p>{a_}</p></details>" for q, a_ in QUIZ)}</div>

<h2>このページで単純にしていること（めやす）</h2>
<ul>
<li>人は丸い形で、止まった状態からすぐに速く走れます。ほんとうは、速さを上げるのにも、向きを変えるのにも時間がかかります。</li>
<li>つかれは、ダッシュのスタミナだけで表しています。コンピューターのおには、つかれません。</li>
<li>コンピューターのおには、見えている中でいちばん近い人をねらいます。おにどうしで作戦を立てることはありません。</li>
<li>実験モードは、にげる人が同じ速さでまっすぐ進み、おにも同じ速さで走り続ける場合の計算です。じっさいの人は、向きも速さも変えます。</li>
<li>50m走の平均は、小学5年生の全国の数字です。学年や人によって、速さは大きくちがいます。</li>
<li>こおりおに・ふえおに・色おにのルールは、地域や学校でちがいます。このページのルールは、その1つの例です。</li>
</ul>

<h2>まとめ：にげるなら向きを変える、追うなら先回り</h2>
<p>おにごっこは、速く走るだけのあそびではありません。追う人は「相手がこれから行く場所」へ走ると早くつかまえられ、にげる人は向きをこまめに変えたり、ものをはさんだりすると、つかまりにくくなります。ゲームで遊んだあと、実験モードで速さを変えて、まっすぐ追う道と先回りの道をくらべてみてください。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "スポーツ庁「令和6年度 全国体力・運動能力、運動習慣等調査 報告書」第2章 基礎集計（小学校） "
    + a("https://www.mext.go.jp/sports/content/20241217-spt_sseisaku02-000039139_07.pdf") +
    f" （小学5年生の50m走 全国集計：男子{SRC['T50_M']:.2f}秒・{SRC['N50_M']:,}人、女子{SRC['T50_F']:.2f}秒・{SRC['N50_F']:,}人。"
    f"平成20年度は男子{SRC['T50_M_H20']:.2f}秒・女子{SRC['T50_F_H20']:.2f}秒。秒速・時速は、50m÷タイムでこのページが計算）",
    "Weisstein, Eric W. &quot;Pursuit Curve&quot; MathWorld—A Wolfram Web Resource " + a("https://mathworld.wolfram.com/PursuitCurve.html") +
    f" （追跡曲線＝いつも相手のいる方へ進む点がえがく道。ブーゲが{SRC['BOUGUER']}年に一般的に考えた）",
    "Wikipedia（英語版）「Pursuit curve」 " + a("https://en.wikipedia.org/wiki/Pursuit_curve") +
    f" （ブーゲは{SRC['BOUGUER']}年、船が船を追う問題としてこの曲線を定義した。相手が直線の上を同じ速さで進む場合の曲線には名前がついている）",
    "Wikipedia（英語版）「Proportional navigation」 " + a("https://en.wikipedia.org/wiki/Proportional_navigation") +
    " （2つのものは、たがいの見える向きが変わらないまま近づくとき、ぶつかる道すじにある。船では、ぶつからないための考え方として使われる）",
    f"実験モードと解説の時間（まっすぐ追う・先回りする）は、にげる人が同じ速さでまっすぐ進むとして、このページが計算した値です。"
    f"まっすぐ追うほうは、1秒を{K['LAB_HZ']}に分けて少しずつ進める計算で、{K['LAB_MAX']}秒で追いつけないときは「追いつけない」と出します。",
    f"公園の広さ（{K['WL']}m×{K['WS']}m）・ふつうに走る速さ（秒速{K['V_JOG']}m）・コンピューターの速さ・スタミナ（{K['ST_USE']:g}秒で空、{K['ST_REC']:g}秒で満タン）・"
    f"タッチのきょり（{K['CATCH']}m）・制限時間・色が変わる間かく（{K['CALL_T']}秒）・色おにのセーフのきょり（{K['SAFE_M']}m）・人数は、"
    "このページでゲーム用に決めた設定（めやす）です。こおりおに・ふえおに・色おにのルールも、このページで決めた1つの例です。",
]

STAGE = r"""
<style>
.panel h2.og-h{margin:22px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.og-h:first-child{margin-top:0}
.og-chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0;align-items:center}
.og-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 14px;font:inherit;font-size:14px;font-weight:800;cursor:pointer;color:var(--ink);min-height:44px;min-width:44px}
.og-chips button.on{background:#e8f0ff;border-color:#2f6fed;color:#1d4fc4}
.og-chips button:disabled{opacity:.45;cursor:default}
.og-modes{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.og-modes button{border:1.5px solid var(--line);background:#fff;border-radius:14px;padding:12px;font:inherit;text-align:left;cursor:pointer;color:var(--ink);min-width:0}
.og-modes button b{display:block;font-size:15px;margin-bottom:4px}
.og-modes button span{display:block;font-size:12.5px;color:var(--ink-2);line-height:1.6}
.og-modes button.on{background:#e8f0ff;border-color:#2f6fed}
.og-modes button:disabled{opacity:.5;cursor:default}
#ogWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #1f2937;background:#14181d;max-width:820px;margin:0 auto}
#ogMain{display:block;width:100%;aspect-ratio:4/3;touch-action:pan-y;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent;outline-offset:-3px;cursor:pointer;background:#3f7d3a}
.og-bar{display:flex;flex-wrap:wrap;gap:6px;padding:8px;background:#14181d;align-items:center}
.og-bar button{border:0;border-radius:999px;background:#2b3340;color:#fff;font:inherit;font-weight:800;font-size:13px;padding:9px 13px;cursor:pointer;min-height:44px;-webkit-user-select:none;user-select:none;touch-action:manipulation}
.og-bar button.go{background:#2f6fed;font-size:15px;padding:9px 18px;flex:1 1 auto}
.og-bar button.dash{background:#d97706;font-size:15px;padding:9px 18px;flex:1 1 auto;touch-action:none}
.og-bar button.dash.on{background:#f59e0b;box-shadow:0 0 0 3px rgba(245,158,11,.35) inset}
.og-bar button:disabled{opacity:.5;cursor:default}
.og-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.og-note{font-size:13.5px;color:var(--ink);background:#eef3fb;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7;overflow-wrap:anywhere}
#ogLab{display:block;width:100%;max-width:820px;margin:0 auto;aspect-ratio:16/10;border-radius:14px;border:1px solid var(--line);background:#f6f8fb}
.og-sl{display:grid;grid-template-columns:minmax(0,1fr);gap:4px;margin:10px 0}
.og-sl label{font-size:13.5px;font-weight:800;color:var(--ink)}
.og-sl input[type=range]{width:100%;min-height:32px}
.og-ctrl{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 4px}
.og-ctrl .btn{width:auto;padding:10px 16px;min-height:44px}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:420px}
.article h3{font-size:16px;margin:18px 0 6px}
.og-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.og-quiz summary{cursor:pointer;font-weight:700}
.og-quiz p{margin:8px 0 2px}
@media (max-width:760px){.og-modes{grid-template-columns:1fr}}
@media (max-width:640px){#ogMain{aspect-ratio:3/4}#ogLab{aspect-ratio:1/1}.og-bar button{font-size:12.5px;padding:9px 11px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="og-h">① やくを えらぶ</h2>
    <div class="og-chips" id="ogRole" role="group" aria-label="やく">
      <button type="button" data-v="run" class="on" aria-pressed="true">🏃 にげる</button>
      <button type="button" data-v="oni" aria-pressed="false">👹 おに</button>
    </div>

    <h2 class="og-h">② あそびかたを えらぶ</h2>
    <div class="og-modes" id="ogMode">
      <button type="button" data-v="kori"><b>🧊 こおりおに</b><span>タッチされると こおる。なかまが タッチすると とける。</span></button>
      <button type="button" data-v="fue" class="on"><b>👹 ふえおに</b><span>つかまった人も おにに なる。おにが どんどん ふえる。</span></button>
      <button type="button" data-v="iro"><b>🎨 いろおに</b><span>いわれた いろの ものに さわると セーフ。いろは __CALL__びょうごとに かわる。</span></button>
    </div>

    <h2 class="og-h">③ むずかしさを えらぶ</h2>
    <div class="og-chips" id="ogDiff" role="group" aria-label="むずかしさ">
      <button type="button" data-v="easy" class="on" aria-pressed="true">🌱 やさしい</button>
      <button type="button" data-v="normal" aria-pressed="false">🌟 ふつう</button>
      <button type="button" data-v="hard" aria-pressed="false">🔥 むずかしい</button>
    </div>

    <h2 class="og-h">④ あそぶ</h2>
    <div id="ogWrap">
      <canvas id="ogMain" tabindex="0" aria-label="上から見た公園。指でなぞると、あなたのキャラクターがその向きに走ります"></canvas>
      <div class="og-bar">
        <button type="button" class="go" id="ogGo">▶ スタート</button>
        <button type="button" class="dash" id="ogDash" disabled>💨 ダッシュ</button>
        <button type="button" id="ogStop" disabled>■ やめる</button>
        <button type="button" id="ogSnd" aria-pressed="false">🔇 おと：オフ</button>
      </div>
    </div>
    <p class="og-hint">👆 えの うえを <b>ゆびで なぞる</b>と、その むきに はしります。<b>おおきく なぞると ダッシュ</b>。パソコンは やじるしキー（または W・A・S・D）で うごき、シフトキーか スペースキーで ダッシュ。</p>
    <p class="og-note" id="ogStat" aria-live="polite">やく・あそびかた・むずかしさを えらんで、「スタート」を おしてね。</p>

    <h2 class="og-h">🔬 じっけんモード：まっすぐ おう と さきまわり を くらべる</h2>
    <p class="og-hint">__LABD__m はなれた人を、2とおりの おいかけ方で おいます。<b style="color:#b45309">オレンジ＝いつも あいての いるほうへ はしる</b>／<b style="color:#1d4fc4">あお＝ぶつかる ばしょへ まっすぐ はしる（さきまわり）</b>。</p>
    <canvas id="ogLab" aria-label="実験の図。おにが、まっすぐ追う道と、先回りする道の2つをえがきます"></canvas>
    <div class="og-sl"><label for="ogV">おにの はやさ：<span id="ogVv"></span></label><input type="range" id="ogV" min="2" max="7" step="0.01"></div>
    <div class="og-sl"><label for="ogU">にげる人の はやさ：<span id="ogUv"></span></label><input type="range" id="ogU" min="1" max="7" step="0.01"></div>
    <div class="og-chips" id="ogAng" role="group" aria-label="にげる向き">
      <span style="font-size:12.5px;font-weight:800;color:var(--ink-2)">にげる むき</span>
      <button type="button" data-v="90" class="on" aria-pressed="true">よこへ</button>
      <button type="button" data-v="45" aria-pressed="false">ななめ おくへ</button>
      <button type="button" data-v="135" aria-pressed="false">ななめ てまえへ</button>
      <button type="button" data-v="0" aria-pressed="false">まっすぐ おくへ</button>
    </div>
    <div class="og-ctrl">
      <button class="btn btn-primary" id="ogLabGo" type="button">▶ じっけん スタート</button>
      <button class="btn btn-ghost" id="ogLabKid" type="button">小5の平均の速さにする</button>
      <button class="btn btn-ghost" id="ogLabLos" type="button" aria-pressed="true">👁 みえる むきの せん：オン</button>
    </div>
    <p class="og-note" id="ogLabOut" aria-live="polite"></p>
    <p class="og-hint">※ にげる人が、同じ速さでまっすぐ進むとしたときの計算です。「小5の平均の速さ」は、スポーツ庁の50m走の全国平均から計算した値（おに＝男子、にげる人＝女子の平均）です。</p>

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
  const TAU = Math.PI * 2, hyp = Math.hypot;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  let RM = !!(MQ && MQ.matches); if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { RM = e.matches; });
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  const MN = { kori: '🧊 こおりおに', fue: '👹 ふえおに', iro: '🎨 いろおに' };
  const RN = { run: 'にげる', oni: 'おに' };
  const RCOL = ['#ff8a3d', '#8e6cf0', '#15b8a6', '#f25ca2', '#64748b'];
  const cv = $('ogMain'), g = cv.getContext('2d');
  let W = 300, H = 300, DPR = 1, S = 10, OX = 0, OY = 0;

  // ---------- らんすう（ゲームの進行用。タネを決めると同じ動きになる） ----------
  let seed = 1;
  function rnd() { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }

  const st = { role: 'run', mode: 'fue', diff: 'easy', phase: 'idle', t: 0, cd: 0, limit: 0, call: null, calls: 0, res: null, snd: false, auto: false,
    dist: 0, caught: 0, myCatch: 0, saved: 0, mySaved: 0, dashT: 0, games: 0, last: null };
  let world = null, ents = [], me = null;
  const diff = () => K.DIFF[st.diff];

  // ---------- 公園 ----------
  function buildWorld(portrait) {
    const tr = p => portrait ? [p[1], p[0]] : [p[0], p[1]];
    const obs = K.OBS.map(o => { const q = Object.assign({}, o); if (portrait) { q.x = o.y; q.y = o.x; if (o.w) { q.w = o.h; q.h = o.w; } } return q; });
    let s = 7; const r = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
    const w = portrait ? K.WS : K.WL, h = portrait ? K.WL : K.WS, deco = [];
    for (let i = 0; i < 90; i++) deco.push({ x: 0.3 + r() * (w - 0.6), y: 0.3 + r() * (h - 0.6), k: r() < 0.3 ? 1 : 0, c: r(), a: r() * TAU });
    world = { w, h, portrait, obs, spR: K.SP_RUN.map(tr), spO: K.SP_ONI.map(tr), deco };
    bgKey = '';
  }
  const dist = (a, b) => hyp(a.x - b.x, a.y - b.y);
  function sdf(o, x, y) { if (o.r) return hyp(x - o.x, y - o.y) - o.r; const dx = Math.abs(x - o.x) - o.w / 2, dy = Math.abs(y - o.y) - o.h / 2; return hyp(Math.max(dx, 0), Math.max(dy, 0)) + Math.min(Math.max(dx, dy), 0); }
  function pushOut(e) {
    const B = K.BODY;
    for (const o of world.obs) {
      if (!o.solid) continue;
      if (o.r) { const dx = e.x - o.x, dy = e.y - o.y, d = hyp(dx, dy), m = o.r + B; if (d < m) { if (d < 1e-6) e.x = o.x + m; else { e.x = o.x + dx / d * m; e.y = o.y + dy / d * m; } } }
      else { const hx = o.w / 2, hy = o.h / 2, cx = clamp(e.x, o.x - hx, o.x + hx), cy = clamp(e.y, o.y - hy, o.y + hy), dx = e.x - cx, dy = e.y - cy, d = hyp(dx, dy);
        if (d < 1e-6) { const px = hx - Math.abs(e.x - o.x), py = hy - Math.abs(e.y - o.y); if (px < py) e.x = o.x + (e.x >= o.x ? 1 : -1) * (hx + B); else e.y = o.y + (e.y >= o.y ? 1 : -1) * (hy + B); }
        else if (d < B) { e.x = cx + dx / d * B; e.y = cy + dy / d * B; } }
    }
    e.x = clamp(e.x, B, world.w - B); e.y = clamp(e.y, B, world.h - B);
  }
  function blocked(x1, y1, x2, y2) {
    const dx = x2 - x1, dy = y2 - y1, L2 = dx * dx + dy * dy || 1e-9;
    for (const o of world.obs) {
      if (!o.hide) continue;
      if (o.r) { const t = clamp(((o.x - x1) * dx + (o.y - y1) * dy) / L2, 0, 1); if (hyp(x1 + dx * t - o.x, y1 + dy * t - o.y) < o.r * 0.92) return true; }
      else { let t0 = 0, t1 = 1, ok = true; for (const [p, q] of [[-dx, x1 - (o.x - o.w / 2)], [dx, o.x + o.w / 2 - x1], [-dy, y1 - (o.y - o.h / 2)], [dy, o.y + o.h / 2 - y1]]) { if (Math.abs(p) < 1e-9) { if (q < 0) { ok = false; break; } } else { const r = q / p; if (p < 0) { if (r > t1) { ok = false; break; } if (r > t0) t0 = r; } else { if (r < t0) { ok = false; break; } if (r < t1) t1 = r; } } } if (ok && t0 <= t1) return true; }
    }
    return false;
  }
  const nearColor = (e, c) => world.obs.some(o => o.col === c && sdf(o, e.x, e.y) <= K.SAFE_M);

  // ---------- 人 ----------
  function mk(role, i, isMe, p) {
    const D = diff();
    return { id: ents.length, role, me: isMe, x: p[0], y: p[1], vx: 0, vy: 0, dir: role === 'oni' ? Math.PI / 2 : -Math.PI / 2, stm: 1, tired: false, state: 'free',
      col: role === 'oni' ? '#d7263d' : RCOL[i % RCOL.length], ph: i * 1.7, spf: 0, wx: 0, wy: 0, wf: 0, wdash: false, dashing: false, imm: 0, rest: 0, safe: false,
      vj: isMe ? K.V_JOG : role === 'oni' ? D.oniV : D.runV, vd: isMe ? K.V_DASH : role === 'oni' ? D.oniV : D.runV * K.AI_BURST,
      tgt: null, seen: null, wp: null, wpT: 0, side: 0, sideO: null, sideT: 0, fpT: 0, dustT: 0, at: 0 };
  }
  function setupEnts() {
    ents = []; me = null;
    for (let i = 0; i < K.N_RUN; i++) { const e = mk('run', i, st.role === 'run' && i === 0, world.spR[i]); ents.push(e); if (e.me) me = e; }
    for (let j = 0; j < K.N_ONI[st.mode]; j++) { const e = mk('oni', j, st.role === 'oni' && j === 0, world.spO[j]); ents.push(e); if (e.me) me = e; }
  }
  const portraitNow = () => { const r = cv.getBoundingClientRect(); return r.height > r.width * 1.05; };

  // ---------- 実験モードの計算 ----------
  // 先回り：にげる人がまっすぐ進むとして、ぶつかる点へまっすぐ走るときの時間（秒）。追いつけないときは null
  function intercept(d, v, u, deg) {
    const c = Math.cos(deg * Math.PI / 180), A = u * u - v * v, B = 2 * d * u * c, C = d * d;
    if (Math.abs(A) < 1e-12) return B < -1e-12 ? -C / B : null;
    const disc = B * B - 4 * A * C; if (disc < 0) return null;
    const r = [(-B - Math.sqrt(disc)) / (2 * A), (-B + Math.sqrt(disc)) / (2 * A)].sort((a, b) => a - b);
    for (const t of r) if (t > 1e-9) return t; return null;
  }
  // まっすぐ追う：いつも相手のいる方へ走るときの時間（秒・数値計算）。pts をわたすと道の点を入れる
  function pursuit(d, v, u, deg, pts) {
    const th = deg * Math.PI / 180, c = Math.cos(th), s = Math.sin(th), dt = 1 / K.LAB_HZ; let ox = 0, oy = 0, t = 0, n = 0;
    while (t < K.LAB_MAX) { const rx = d + u * c * t, ry = u * s * t, L0 = hyp(rx - ox, ry - oy);
      if (L0 <= v * dt) { const close = v - (u * c * (rx - ox) + u * s * (ry - oy)) / (L0 || 1), te = t + (close > 1e-9 ? L0 / close : 0); if (pts) pts.push([d + u * c * te, u * s * te, te]); return te; }
      const dx = d + u * c * (t + dt / 2) - ox, dy = u * s * (t + dt / 2) - oy, L = hyp(dx, dy);
      ox += dx / L * v * dt; oy += dy / L * v * dt; t += dt; n++; if (pts && n % 4 === 0) pts.push([ox, oy, t]); }
    return null;
  }

  // ---------- AI ----------
  function go(e, x, y, f) { const dx = x - e.x, dy = y - e.y, l = hyp(dx, dy); if (l < 0.05) { e.wf = 0; return; } const s = steer(e, dx / l, dy / l); e.wx = s[0]; e.wy = s[1]; e.wf = f; }
  function steer(e, dx, dy) {
    const look = 1.6;
    for (const o of world.obs) {
      if (!o.solid) continue;
      const R = (o.r || hyp(o.w, o.h) / 2 * 0.86) + K.BODY + 0.12, ox = o.x - e.x, oy = o.y - e.y, along = ox * dx + oy * dy;
      if (along < 0 || along > look + R) continue;
      if (Math.abs(ox * dy - oy * dx) > R) continue;
      const l = hyp(ox, oy) || 1; let tx = -oy / l, ty = ox / l, s = (tx * dx + ty * dy) >= 0 ? 1 : -1;
      if (e.sideO === o && st.t < e.sideT) s = e.side; else { e.side = s; e.sideO = o; } e.sideT = st.t + 0.7;
      const w = clamp(1 - (l - R) / look, 0.25, 1); dx = dx * (1 - w) + tx * s * w; dy = dy * (1 - w) + ty * s * w; const n = hyp(dx, dy) || 1; return [dx / n, dy / n];
    }
    return [dx, dy];
  }
  function wander(e, f) {
    if (!e.wp || st.t > e.wpT || hyp(e.wp[0] - e.x, e.wp[1] - e.y) < 0.8) { e.wp = [1.5 + rnd() * (world.w - 3), 1.5 + rnd() * (world.h - 3)]; e.wpT = st.t + 3 + rnd() * 3; }
    go(e, e.wp[0], e.wp[1], f);
  }
  const catchable = r => r.role === 'run' && r.state === 'free' && r.imm <= 0 && !(st.mode === 'iro' && r.safe);
  function aiOni(e) {
    const D = diff(); let best = null, bd = 1e9;
    for (const r of ents) { if (!catchable(r)) continue; const d = dist(e, r); if (!(d < K.NEAR || (d < D.see && !blocked(e.x, e.y, r.x, r.y)))) continue; const dd = r === e.tgt ? d * 0.75 : d; if (dd < bd) { bd = dd; best = r; } }
    e.wdash = false;
    if (best) {
      e.tgt = best; e.seen = [best.x, best.y]; let ax = best.x, ay = best.y;
      if (D.lead > 0) { const rx = best.x - e.x, ry = best.y - e.y, A = best.vx * best.vx + best.vy * best.vy - e.vj * e.vj, B = 2 * (rx * best.vx + ry * best.vy), C = rx * rx + ry * ry; let tl = 0;
        if (Math.abs(A) < 1e-9) tl = B < 0 ? -C / B : 2.5; else { const q = B * B - 4 * A * C; if (q >= 0) { const a1 = (-B - Math.sqrt(q)) / (2 * A), a2 = (-B + Math.sqrt(q)) / (2 * A), m = Math.min(a1 > 0 ? a1 : 9, a2 > 0 ? a2 : 9); tl = m; } else tl = 2.5; }
        tl = clamp(tl, 0, 2.5) * D.lead; ax = clamp(best.x + best.vx * tl, K.BODY, world.w - K.BODY); ay = clamp(best.y + best.vy * tl, K.BODY, world.h - K.BODY); }
      go(e, ax, ay, 1); if (e.me) e.wdash = dist(e, best) < 4.5;
    } else { e.tgt = null; if (e.seen) { if (hyp(e.seen[0] - e.x, e.seen[1] - e.y) < 0.7) e.seen = null; else { go(e, e.seen[0], e.seen[1], 0.9); return; } } wander(e, 0.6); }
  }
  function aiRun(e) {
    let fx = 0, fy = 0, near = 1e9;
    for (const o of ents) { if (o.role !== 'oni') continue; const d = Math.max(0.05, dist(e, o)); if (d < near) near = d; if (d < K.SENSE) { const w = 1 / (d * d); fx += (e.x - o.x) / d * w; fy += (e.y - o.y) / d * w; } }
    const L = hyp(fx, fy); if (L > 0) { fx /= L; fy /= L; }
    const m = 2.0; let wx = 0, wy = 0;
    if (e.x < m) wx += (m - e.x) / m; if (e.x > world.w - m) wx -= (e.x - (world.w - m)) / m; if (e.y < m) wy += (m - e.y) / m; if (e.y > world.h - m) wy -= (e.y - (world.h - m)) / m;
    let dx = 0, dy = 0, f = 1; e.wdash = false;
    if (st.mode === 'iro' && st.call) {
      if (e.safe) { e.wf = 0; return; }
      let bo = null, bs = 1e9; for (const o of world.obs) { if (o.col !== st.call.c) continue; let s = Math.max(0, sdf(o, e.x, e.y)); for (const q of ents) if (q.role === 'oni' && hyp(q.x - o.x, q.y - o.y) < s) s += 3; if (s < bs) { bs = s; bo = o; } }
      const gx = bo.x - e.x, gy = bo.y - e.y, gl = hyp(gx, gy) || 1; dx = gx / gl * 1.3 + (near < 2.6 ? fx * 0.8 : 0); dy = gy / gl * 1.3 + (near < 2.6 ? fy * 0.8 : 0); e.wdash = e.stm > 0.15;
      const n = hyp(dx, dy) || 1; e.wx = dx / n; e.wy = dy / n; e.wf = 1; if (bs > 1.2) { const s2 = steerSoft(e, e.wx, e.wy, bo); e.wx = s2[0]; e.wy = s2[1]; } return;
    }
    let fz = null; if (st.mode === 'kori' && near > K.RESCUE_SAFE) { let b = 1e9; for (const q of ents) if (q.role === 'run' && q.state === 'frozen') { const d = dist(e, q); if (d < b) { b = d; fz = q; } } }
    if (fz) { go(e, fz.x, fz.y, 1); return; }
    if (near < K.SENSE) {
      dx = fx + wx * 1.4; dy = fy + wy * 1.4;
      if (hyp(dx, dy) < 0.45) { const s = e.id % 2 ? 1 : -1; dx += -fy * s; dy += fx * s; }
      e.wdash = near < 2.6 && e.stm > 0.2; const n = hyp(dx, dy) || 1; const s2 = steer(e, dx / n, dy / n); e.wx = s2[0]; e.wy = s2[1]; e.wf = near < 4.5 ? 1 : 0.7; return;
    }
    wander(e, 0.45); void f;
  }
  function steerSoft(e, dx, dy, skip) { const sv = world.obs; world.obs = sv.filter(o => o !== skip); const r = steer(e, dx, dy); world.obs = sv; return r; }

  // ---------- 入力 ----------
  const stick = { id: null, ox: 0, oy: 0, x: 0, y: 0, dx: 0, dy: 0, f: 0, dash: false };
  const keys = { l: 0, r: 0, u: 0, d: 0, dash: 0 }; let btnDash = false, tin = null;
  function playerWant(e) {
    let x = 0, y = 0, f = 0, dash = false;
    if (stick.id !== null) { x = stick.dx; y = stick.dy; f = stick.f; dash = stick.dash; }
    const kx = keys.r - keys.l, ky = keys.d - keys.u; if (kx || ky) { const l = hyp(kx, ky); x = kx / l; y = ky / l; f = 1; }
    if (tin) { const l = hyp(tin.x, tin.y); if (l > 0) { x = tin.x / l; y = tin.y / l; f = Math.min(1, l); } dash = dash || !!tin.dash; }
    e.wx = x; e.wy = y; e.wf = f; e.wdash = dash || !!keys.dash || btnDash;
  }
  function stickSet(px, py) { stick.x = px; stick.y = py; const dx = px - stick.ox, dy = py - stick.oy, l = hyp(dx, dy), R = K.STICK; if (l < R * 0.16) { stick.f = 0; stick.dash = false; return; } stick.dx = dx / l; stick.dy = dy / l; stick.f = clamp(l / R, 0.35, 1); stick.dash = l > R * K.STICK_DASH; }
  const cpos = e => { const r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  cv.addEventListener('pointerdown', e => {
    if (st.phase !== 'play' && st.phase !== 'count') return;
    e.preventDefault(); if (stick.id !== null) return; const p = cpos(e); stick.id = e.pointerId; stick.ox = p[0]; stick.oy = p[1]; stick.f = 0; stick.dash = false; stickSet(p[0], p[1]);
    try { cv.setPointerCapture(e.pointerId); } catch (err) { }
  });
  cv.addEventListener('pointermove', e => { if (e.pointerId === stick.id) { e.preventDefault(); const p = cpos(e); stickSet(p[0], p[1]); } });
  const stickEnd = e => { if (e.pointerId === stick.id) { stick.id = null; stick.f = 0; stick.dash = false; } };
  cv.addEventListener('pointerup', stickEnd); cv.addEventListener('pointercancel', stickEnd); cv.addEventListener('lostpointercapture', stickEnd);
  cv.addEventListener('contextmenu', e => e.preventDefault());
  cv.addEventListener('click', () => { if (st.phase === 'idle' || st.phase === 'end') start(); });
  const KM = { ArrowLeft: 'l', ArrowRight: 'r', ArrowUp: 'u', ArrowDown: 'd', a: 'l', d: 'r', w: 'u', s: 'd', A: 'l', D: 'r', W: 'u', S: 'd', Shift: 'dash', ' ': 'dash' };
  document.addEventListener('keydown', e => { const k = KM[e.key]; if (!k) return; const playing = st.phase === 'play' || st.phase === 'count'; if (!playing) return; const t = e.target && e.target.tagName; if (t === 'INPUT' || t === 'TEXTAREA' || t === 'SELECT') return; keys[k] = 1; if (e.key !== 'Shift') e.preventDefault(); });
  document.addEventListener('keyup', e => { const k = KM[e.key]; if (k) keys[k] = 0; });
  window.addEventListener('blur', () => { keys.l = keys.r = keys.u = keys.d = keys.dash = 0; btnDash = false; stick.id = null; });
  { const b = $('ogDash'); const on = e => { e.preventDefault(); btnDash = true; b.classList.add('on'); }, off = () => { btnDash = false; b.classList.remove('on'); };
    b.addEventListener('pointerdown', on); b.addEventListener('pointerup', off); b.addEventListener('pointercancel', off); b.addEventListener('pointerleave', off); b.addEventListener('contextmenu', e => e.preventDefault()); }

  // ---------- 音 ----------
  let AC = null;
  function beep(f, d) { if (!st.snd || !AC) return; try { const o = AC.createOscillator(), v = AC.createGain(); o.frequency.value = f; o.type = 'triangle'; v.gain.setValueAtTime(0.14, AC.currentTime); v.gain.exponentialRampToValueAtTime(0.001, AC.currentTime + d); o.connect(v); v.connect(AC.destination); o.start(); o.stop(AC.currentTime + d); } catch (e) { } }

  // ---------- えのぐ（足あと・砂けむり・紙ふぶき・ことば） ----------
  const FP = [], DU = [], CF = [], POP = [], ST_ = [];
  function footprint(e, left) { if (FP.length > 240) FP.shift(); const s = left ? 1 : -1, c = Math.cos(e.dir), n = Math.sin(e.dir); FP.push({ x: e.x - n * 0.16 * s - c * 0.1, y: e.y + c * 0.16 * s - n * 0.1, a: e.dir, l: 2.4, oni: e.role === 'oni' }); }
  function dust(x, y, n, v) { if (RM) n = Math.min(n, 1); for (let i = 0; i < n && DU.length < 160; i++) { const a = Math.random() * TAU, sp = (v || 0.5) * (0.3 + Math.random()); DU.push({ x: x + Math.cos(a) * 0.1, y: y + Math.sin(a) * 0.1, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp, r: 0.1 + Math.random() * 0.12, l: 0.55, m: 0.55 }); } }
  function stars(x, y, c) { const n = RM ? 4 : 12; for (let i = 0; i < n; i++) { const a = i / n * TAU + Math.random() * 0.4, v = 1.6 + Math.random() * 1.8; ST_.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, l: 0.6, c }); } }
  function pop(x, y, s, c) { POP.push({ x, y, s, c: c || '#fff', l: 1.3 }); }
  function confetti(n) { if (RM) n = Math.min(n, 14); const cs = ['#e5484d', '#2f6fed', '#16a34a', '#f5b800', '#9333ea', '#db2777', '#0891b2'];
    for (let i = 0; i < n && CF.length < 380; i++) { const fromL = i % 2 === 0, a = (fromL ? -Math.PI * 0.32 : -Math.PI * 0.68) + (Math.random() - 0.5) * 0.9, v = 260 + Math.random() * 380;
      CF.push({ x: fromL ? -6 : W + 6, y: H * (0.5 + Math.random() * 0.35), vx: Math.cos(a) * v, vy: Math.sin(a) * v, r: Math.random() * TAU, vr: (Math.random() - 0.5) * 12, c: cs[(Math.random() * cs.length) | 0], w: 5 + Math.random() * 6, h: 8 + Math.random() * 8, l: 2 + Math.random() * 1.4 }); } }
  function fxStep(dt) {
    for (let i = FP.length - 1; i >= 0; i--) { FP[i].l -= dt; if (FP[i].l <= 0) FP.splice(i, 1); }
    for (let i = DU.length - 1; i >= 0; i--) { const p = DU[i]; p.x += p.vx * dt; p.y += p.vy * dt; p.vx *= 0.94; p.vy *= 0.94; p.r += dt * 0.5; p.l -= dt; if (p.l <= 0) DU.splice(i, 1); }
    for (let i = ST_.length - 1; i >= 0; i--) { const p = ST_[i]; p.x += p.vx * dt; p.y += p.vy * dt; p.l -= dt; if (p.l <= 0) ST_.splice(i, 1); }
    for (let i = POP.length - 1; i >= 0; i--) { POP[i].l -= dt; POP[i].y -= dt * 0.7; if (POP[i].l <= 0) POP.splice(i, 1); }
    for (let i = CF.length - 1; i >= 0; i--) { const p = CF[i]; p.vy += 520 * dt; p.vx *= 0.992; p.x += p.vx * dt; p.y += p.vy * dt; p.r += p.vr * dt; p.l -= dt; if (p.l <= 0 || p.y > H + 30) CF.splice(i, 1); }
  }
  function fxClear() { FP.length = DU.length = CF.length = POP.length = ST_.length = 0; }

  // ---------- 進行 ----------
  function move(e, dt) {
    const still = e.state !== 'free' || e.rest > 0, f = still ? 0 : clamp(e.wf, 0, 1);
    if (e.stm <= 0) e.tired = true; if (e.tired && e.stm >= K.ST_BACK) e.tired = false;
    const dashing = !still && e.wdash && !e.tired && e.stm > 0 && f > 0.05; e.dashing = dashing;
    if (dashing) e.stm = Math.max(0, e.stm - dt / K.ST_USE); else e.stm = Math.min(1, e.stm + dt / K.ST_REC);
    const sp = dashing ? e.vd : e.vj * f, k = 1 - Math.exp(-dt * K.ACC);
    e.vx += (e.wx * sp - e.vx) * k; e.vy += (e.wy * sp - e.vy) * k; if (still) { e.vx *= 1 - k; e.vy *= 1 - k; }
    const x0 = e.x, y0 = e.y; e.x += e.vx * dt; e.y += e.vy * dt; pushOut(e);
    const moved = hyp(e.x - x0, e.y - y0), v = moved / dt; e.spf = clamp(v / K.V_JOG, 0, 1.4);
    if (v > 0.3) { let da = Math.atan2(e.y - y0, e.x - x0) - e.dir; while (da > Math.PI) da -= TAU; while (da < -Math.PI) da += TAU; e.dir += da * Math.min(1, dt * 14); }
    if (e.me) { st.dist += moved; if (dashing) st.dashT += dt; }
    const p0 = e.ph; e.ph += moved * 5.2; if (v > 0.6 && Math.floor(e.ph / Math.PI) !== Math.floor(p0 / Math.PI)) footprint(e, Math.floor(e.ph / Math.PI) % 2 === 0);
    if (dashing) { e.dustT -= dt; if (e.dustT <= 0) { e.dustT = 0.07; dust(e.x - Math.cos(e.dir) * 0.3, e.y - Math.sin(e.dir) * 0.3, 2, 0.6); } }
  }
  function tick(dt) {
    st.t += dt;
    if (st.mode === 'iro' && (!st.call || st.t >= st.call.next)) { const cs = K.COLS.filter(c => !st.call || c !== st.call.c); st.call = { c: cs[(rnd() * cs.length) | 0], at: st.t, next: st.t + K.CALL_T }; st.calls++; beep(740, 0.12); say('いろは… ' + K.CN[st.call.c] + '！ ' + colNames(st.call.c) + ' に さわろう。'); }
    for (const e of ents) { e.imm = Math.max(0, e.imm - dt); e.rest = Math.max(0, e.rest - dt); e.safe = st.mode === 'iro' && !!st.call && e.role === 'run' && e.state === 'free' && nearColor(e, st.call.c); }
    for (const e of ents) { if (e.state !== 'free' || e.rest > 0) { e.wf = 0; e.wdash = false; continue; } if (e.me && !st.auto) playerWant(e); else if (e.role === 'oni') aiOni(e); else aiRun(e); }
    for (const e of ents) move(e, dt);
    // タッチ
    for (const o of ents) { if (o.role !== 'oni' || o.rest > 0) continue; for (const r of ents) { if (!catchable(r) || dist(o, r) >= K.CATCH) continue; caughtEv(o, r); break; } }
    if (st.mode === 'kori') for (const a of ents) { if (a.role !== 'run' || a.state !== 'free') continue; for (const b of ents) { if (b.role !== 'run' || b.state !== 'frozen' || dist(a, b) >= K.THAW) continue; b.state = 'free'; b.imm = K.IMM; st.saved++; if (a.me) st.mySaved++; stars(b.x, b.y, '#bfe9ff'); pop(b.x, b.y - 0.6, 'とけた！', '#bfe9ff'); beep(880, 0.1); if (b.me) say('なかまが たすけてくれた！ また にげよう。'); else if (a.me) say('なかまを たすけた！'); } }
    endCheck();
  }
  function caughtEv(o, r) {
    o.rest = K.REST; o.tgt = null; st.caught++; if (o.me) st.myCatch++; stars(r.x, r.y, '#ffd23f'); dust(r.x, r.y, 6, 1.2); beep(220, 0.18); r.at = st.t;
    if (st.mode === 'kori') { r.state = 'frozen'; r.vx = r.vy = 0; pop(r.x, r.y - 0.6, 'カチーン！', '#bfe9ff'); if (r.me) say('こおっちゃった！ なかまが タッチしてくれるのを まとう。'); }
    else if (st.mode === 'fue') { r.role = 'oni'; r.col = '#d7263d'; r.rest = K.NEW_REST; r.vj = r.vd = diff().oniV; r.tgt = null; r.seen = null; pop(r.x, r.y - 0.6, 'タッチ！', '#ffd23f'); if (!r.me) say(o.me ? 'タッチ！ なかまの おにが ふえた。' : 'おにが ふえた！ きをつけて。'); }
    else { r.state = 'out'; r.vx = r.vy = 0; pop(r.x, r.y - 0.6, 'タッチ！', '#ffd23f'); }
  }
  const freeN = () => ents.filter(e => e.role === 'run' && e.state === 'free').length;
  const oniN = () => ents.filter(e => e.role === 'oni').length;
  const colNames = c => { const a = []; for (const o of world.obs) if (o.col === c && !a.includes(o.nm)) a.push(o.nm); return a.join('・'); };
  function endCheck() {
    const m = st.mode, left = st.limit - st.t, fr = freeN();
    if (st.role === 'run') {
      if (m === 'kori') { if (fr === 0) return finish(false, 'みんな こおっちゃった…'); if (left <= 0) return finish(true, me.state === 'free' ? 'にげきった！' : 'なかまが にげきった！'); }
      else { if (me.role === 'oni' || me.state === 'out') return finish(false, 'つかまっちゃった…'); if (left <= 0) return finish(true, 'にげきった！'); }
    } else {
      if (m === 'kori' && fr === 0) return finish(true, 'ぜんいん こおらせた！');
      if (m === 'fue' && fr === 0) return finish(true, 'ぜんいん つかまえた！');
      if (m === 'iro' && st.caught >= K.IRO_GOAL) return finish(true, K.IRO_GOAL + 'にん つかまえた！');
      if (left <= 0) return finish(false, 'じかんぎれ…');
    }
  }
  function finish(win, title) {
    st.phase = 'end'; st.games++; const lines = [], m = st.mode;
    lines.push('はしった きょり：' + Math.round(st.dist) + 'm');
    if (st.role === 'run') { if (m === 'kori') lines.push('たすけた かず：' + st.mySaved + 'かい'); if (!win && m !== 'kori') lines.push('にげた じかん：' + st.t.toFixed(1) + 'びょう'); if (win && m === 'fue') lines.push('さいごの おにの かず：' + oniN() + 'にん'); }
    else lines.push('つかまえた かず：' + st.myCatch + 'にん' + (win ? '（' + st.t.toFixed(1) + 'びょう）' : ''));
    st.res = { win, title, lines, t: +st.t.toFixed(2), dist: +st.dist.toFixed(1), free: freeN(), oni: oniN(), caught: st.caught, myCatch: st.myCatch, saved: st.saved, mySaved: st.mySaved, calls: st.calls, dash: +st.dashT.toFixed(2) };
    st.last = { role: st.role, mode: st.mode, diff: st.diff, win, dist: Math.round(st.dist), t: st.t };
    stick.id = null; if (win) { confetti(150); beep(990, 0.3); } else beep(160, 0.4);
    say((win ? '🎉 ' : '😢 ') + title + ' ' + lines.join('／') + '。「もういちど」で、また あそべます。'); ui();
  }
  function start(sd) {
    seed = (sd === undefined ? (Date.now() & 0x7fffffff) : sd) | 0; resize(); buildWorld(portraitNow()); setupEnts(); fxClear();
    Object.assign(st, { phase: 'count', t: 0, cd: K.CD, limit: (st.role === 'run' ? K.T_RUN : K.T_ONI)[st.mode], call: null, calls: 0, res: null, dist: 0, caught: 0, myCatch: 0, saved: 0, mySaved: 0, dashT: 0 });
    stick.id = null; say(MN[st.mode] + '・' + RN[st.role] + 'やく・' + diff().nm + '。' + goalText()); ui();
    const r = cv.getBoundingClientRect(), vh = window.innerHeight || 0; if (vh && (r.top < 0 || r.bottom > vh) && cv.scrollIntoView) { try { cv.scrollIntoView({ block: r.height > vh ? 'start' : 'center', behavior: RM ? 'auto' : 'smooth' }); } catch (e) { } }
  }
  function goalText() { const m = st.mode; if (st.role === 'run') return m === 'kori' ? st.limit + 'びょう、ぜんいんが こおらなければ クリア。' : st.limit + 'びょう、つかまらなければ クリア。';
    return m === 'iro' ? st.limit + 'びょうで ' + K.IRO_GOAL + 'にん つかまえよう。' : st.limit + 'びょうで ぜんいん ' + (m === 'kori' ? 'こおらせよう。' : 'つかまえよう。'); }
  function stop() { if (st.phase === 'idle') return; st.phase = 'idle'; st.res = null; stick.id = null; fxClear(); setupEnts(); say('ゲームを やめました。「スタート」で、また あそべます。'); ui(); }
  function setOpt(k, v) { if (st.phase === 'play' || st.phase === 'count') return; if (k === 'role' && !RN[v]) return; if (k === 'mode' && !MN[v]) return; if (k === 'diff' && !K.DIFF[v]) return; st[k] = v; st.phase = 'idle'; st.res = null; if (world) setupEnts(); ui(); }

  // ---------- 絵 ----------
  function resize() { const r = cv.getBoundingClientRect(); DPR = Math.min(2, window.devicePixelRatio || 1); const w = Math.max(1, Math.round(r.width * DPR)), h = Math.max(1, Math.round(r.height * DPR)); if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; bgKey = ''; } W = Math.max(1, r.width); H = Math.max(1, r.height); if (world) { S = Math.min(W / world.w, H / world.h); OX = (W - world.w * S) / 2; OY = (H - world.h * S) / 2; } }
  function tx(c, s, x, y, px, maxW, wt) { c.font = (wt || 800) + ' ' + px + 'px ' + FONT; const w = c.measureText(s).width; if (maxW && w > maxW && w > 0) c.font = (wt || 800) + ' ' + Math.max(8, px * maxW / w) + 'px ' + FONT; c.fillText(s, x, y); }
  function rr(c, x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
  const circ = (c, x, y, r) => { c.beginPath(); c.arc(x, y, r, 0, TAU); };
  const ell = (c, x, y, a, b) => { c.beginPath(); c.ellipse(x, y, a, b, 0, 0, TAU); };
  let bg = null, bgKey = '';
  function makeBg() {
    bg = bg || document.createElement('canvas'); bg.width = cv.width; bg.height = cv.height; const b = bg.getContext('2d');
    b.setTransform(1, 0, 0, 1, 0, 0); b.fillStyle = '#3f7d3a'; b.fillRect(0, 0, bg.width, bg.height);
    b.setTransform(DPR * S, 0, 0, DPR * S, DPR * OX, DPR * OY);
    const w = world.w, h = world.h;
    const gr = b.createLinearGradient(0, 0, w, h); gr.addColorStop(0, '#a5dd77'); gr.addColorStop(1, '#8ccf63'); b.fillStyle = gr; rr(b, 0, 0, w, h, 0.5); b.fill();
    b.save(); rr(b, 0, 0, w, h, 0.5); b.clip();
    b.fillStyle = 'rgba(255,255,255,.08)'; if (world.portrait) { for (let y = 0; y < h; y += 3) b.fillRect(0, y, w, 1.5); } else { for (let x = 0; x < w; x += 3) b.fillRect(x, 0, 1.5, h); }
    // 土の道
    b.strokeStyle = '#e3cb97'; b.lineWidth = 1.5; b.beginPath(); b.ellipse(w / 2, h / 2, w * 0.36, h * 0.35, 0, 0, TAU); b.stroke();
    b.strokeStyle = 'rgba(255,255,255,.28)'; b.lineWidth = 0.08; b.setLineDash([0.4, 0.5]); b.beginPath(); b.ellipse(w / 2, h / 2, w * 0.36, h * 0.35, 0, 0, TAU); b.stroke(); b.setLineDash([]);
    for (const d of world.deco) {
      if (d.k) { const cs = ['#ffffff', '#ffd1e3', '#fff2a8']; b.fillStyle = cs[(d.c * 3) | 0]; for (let i = 0; i < 5; i++) { circ(b, d.x + Math.cos(d.a + i * TAU / 5) * 0.09, d.y + Math.sin(d.a + i * TAU / 5) * 0.09, 0.065); b.fill(); } b.fillStyle = '#f5b800'; circ(b, d.x, d.y, 0.05); b.fill(); }
      else { b.strokeStyle = 'rgba(46,125,50,.5)'; b.lineWidth = 0.05; b.lineCap = 'round'; b.beginPath(); for (let i = -1; i <= 1; i++) { b.moveTo(d.x + i * 0.08, d.y); b.lineTo(d.x + i * 0.15, d.y - 0.2); } b.stroke(); }
    }
    for (const o of world.obs) {
      b.save(); b.translate(o.x, o.y);
      if (o.t === 'tree') { b.fillStyle = 'rgba(0,0,0,.2)'; ell(b, 0.25, 0.3, o.r * 1.1, o.r * 1.0); b.fill(); b.fillStyle = '#7a5230'; circ(b, 0, 0, o.r * 0.32); b.fill(); }
      else if (o.t === 'tunnel') { b.fillStyle = 'rgba(0,0,0,.2)'; ell(b, 0.12, 0.16, o.r, o.r); b.fill(); const q = b.createRadialGradient(-o.r * 0.3, -o.r * 0.3, 0.05, 0, 0, o.r); q.addColorStop(0, '#ff8a8a'); q.addColorStop(1, '#d93a3f'); b.fillStyle = q; circ(b, 0, 0, o.r); b.fill(); b.strokeStyle = '#9c1c22'; b.lineWidth = 0.08; b.stroke(); b.fillStyle = '#5a0f13'; b.beginPath(); b.arc(0, 0, o.r * 0.42, 0, TAU); b.fill(); b.fillStyle = 'rgba(255,255,255,.5)'; circ(b, -o.r * 0.45, -o.r * 0.45, o.r * 0.12); b.fill(); }
      else if (o.t === 'fount') { b.fillStyle = 'rgba(0,0,0,.2)'; ell(b, 0.1, 0.12, o.r, o.r); b.fill(); b.fillStyle = '#9aa5b1'; circ(b, 0, 0, o.r); b.fill(); b.fillStyle = '#2f6fed'; circ(b, 0, 0, o.r * 0.78); b.fill(); b.fillStyle = '#9cc3ff'; circ(b, 0, 0, o.r * 0.45); b.fill(); b.fillStyle = '#fff'; circ(b, 0, 0, o.r * 0.14); b.fill(); }
      else { const rot = o.h > o.w; if (rot) b.rotate(Math.PI / 2); const L = Math.max(o.w, o.h), T = Math.min(o.w, o.h);
        if (o.t === 'slide') { b.fillStyle = 'rgba(0,0,0,.2)'; rr(b, -L / 2 + 0.14, -T / 2 + 0.18, L, T, 0.2); b.fill();
          b.fillStyle = '#8b95a3'; rr(b, -L / 2, -T * 0.3, L * 0.24, T * 0.6, 0.06); b.fill(); b.strokeStyle = '#5b6470'; b.lineWidth = 0.06; for (let i = 1; i <= 3; i++) { b.beginPath(); b.moveTo(-L / 2 + L * 0.06 * i, -T * 0.3); b.lineTo(-L / 2 + L * 0.06 * i, T * 0.3); b.stroke(); }
          b.fillStyle = '#c92a30'; rr(b, -L / 2 + L * 0.22, -T / 2, L * 0.24, T, 0.12); b.fill();
          const q = b.createLinearGradient(-L / 2 + L * 0.44, 0, L / 2, 0); q.addColorStop(0, '#ff6b6b'); q.addColorStop(1, '#ffa3a3'); b.fillStyle = q; rr(b, -L / 2 + L * 0.44, -T * 0.34, L * 0.56, T * 0.68, 0.2); b.fill();
          b.strokeStyle = '#b3242a'; b.lineWidth = 0.09; b.beginPath(); b.moveTo(-L / 2 + L * 0.44, -T * 0.34); b.lineTo(L / 2 - 0.15, -T * 0.34); b.moveTo(-L / 2 + L * 0.44, T * 0.34); b.lineTo(L / 2 - 0.15, T * 0.34); b.stroke();
          b.strokeStyle = 'rgba(255,255,255,.6)'; b.lineWidth = 0.07; b.beginPath(); b.moveTo(-L / 2 + L * 0.5, -T * 0.12); b.lineTo(L / 2 - 0.4, -T * 0.12); b.stroke(); }
        else if (o.t === 'bench') { b.fillStyle = 'rgba(0,0,0,.2)'; rr(b, -L / 2 + 0.08, -T / 2 + 0.12, L, T, 0.08); b.fill(); b.fillStyle = '#1d4fc4'; rr(b, -L / 2, -T / 2, L, T, 0.08); b.fill(); b.fillStyle = '#4f8bff'; for (let i = 0; i < 3; i++) { rr(b, -L / 2 + 0.06, -T / 2 + 0.05 + i * (T - 0.1) / 3, L - 0.12, (T - 0.1) / 3 - 0.05, 0.04); b.fill(); } }
        else if (o.t === 'sand') { b.fillStyle = '#b98a52'; rr(b, -L / 2, -T / 2, L, T, 0.25); b.fill(); b.fillStyle = '#f7dc8f'; rr(b, -L / 2 + 0.14, -T / 2 + 0.14, L - 0.28, T - 0.28, 0.18); b.fill();
          b.fillStyle = 'rgba(200,160,70,.55)'; let s = 11; for (let i = 0; i < 50; i++) { s = (s * 16807) % 2147483647; const px = (s / 2147483647 - 0.5) * (L - 0.5); s = (s * 16807) % 2147483647; const py = (s / 2147483647 - 0.5) * (T - 0.5); circ(b, px, py, 0.035); b.fill(); }
          b.fillStyle = '#f5b800'; circ(b, L * 0.25, -T * 0.12, 0.2); b.fill(); b.fillStyle = '#ffe066'; circ(b, L * 0.25, -T * 0.12, 0.12); b.fill(); b.fillStyle = '#e9c46a'; ell(b, -L * 0.2, T * 0.1, 0.36, 0.28); b.fill(); }
        else if (o.t === 'flower') { b.fillStyle = '#8a5a34'; rr(b, -L / 2, -T / 2, L, T, 0.2); b.fill(); b.fillStyle = '#6b4423'; rr(b, -L / 2 + 0.1, -T / 2 + 0.1, L - 0.2, T - 0.2, 0.14); b.fill();
          let s = 23; for (let i = 0; i < 16; i++) { s = (s * 16807) % 2147483647; const px = (s / 2147483647 - 0.5) * (L - 0.5); s = (s * 16807) % 2147483647; const py = (s / 2147483647 - 0.5) * (T - 0.4); b.fillStyle = '#f5b800'; for (let j = 0; j < 6; j++) { circ(b, px + Math.cos(j * TAU / 6) * 0.1, py + Math.sin(j * TAU / 6) * 0.1, 0.07); b.fill(); } b.fillStyle = '#b45309'; circ(b, px, py, 0.06); b.fill(); } }
      }
      b.restore();
    }
    b.restore();
    b.strokeStyle = '#b98a52'; b.lineWidth = 0.16; rr(b, 0.08, 0.08, w - 0.16, h - 0.16, 0.45); b.stroke();
    bgKey = cv.width + 'x' + cv.height + ':' + world.portrait;
  }
  function drawEnt(e, now) {
    const R = Math.max(K.BODY * S * 1.12, 9) / S, oni = e.role === 'oni', frozen = e.state === 'frozen', out = e.state === 'out';
    g.save(); g.translate(e.x, e.y); if (out) g.globalAlpha = 0.4; if (e.imm > 0 && Math.floor(now * 10) % 2) g.globalAlpha = 0.55;
    if (frozen && !RM) g.translate(Math.sin(now * 30 + e.id) * 0.015, 0);
    g.fillStyle = 'rgba(0,0,0,.22)'; ell(g, 0.07, 0.11, R * 1.05, R * 0.95); g.fill();
    g.rotate(e.dir);
    const sw = Math.sin(e.ph) * R * 0.75 * Math.min(1, e.spf), idle = e.spf < 0.1 && !frozen && !out ? Math.sin(now * 3 + e.id) * R * 0.04 : 0;
    g.fillStyle = oni ? '#3b1d1d' : '#3d4654'; ell(g, sw + R * 0.1, -R * 0.52, R * 0.44, R * 0.27); g.fill(); ell(g, -sw + R * 0.1, R * 0.52, R * 0.44, R * 0.27); g.fill();
    g.fillStyle = e.col; circ(g, 0, 0, R + idle); g.fill(); g.strokeStyle = 'rgba(20,24,29,.55)'; g.lineWidth = R * 0.13; g.stroke();
    if (oni) { g.strokeStyle = '#ffd23f'; g.lineWidth = R * 0.16; g.beginPath(); g.arc(0, 0, R * 0.72, 2.2, 4.08); g.stroke(); }
    g.fillStyle = oni ? '#ffb199' : '#ffd9b3'; circ(g, -sw * 0.5, -R * 0.92, R * 0.24); g.fill(); circ(g, sw * 0.5, R * 0.92, R * 0.24); g.fill();
    circ(g, R * 0.16, 0, R * 0.62); g.fill();
    g.fillStyle = oni ? '#2a1414' : ['#3b2a1a', '#1f2937', '#5b3a1e'][e.id % 3]; g.beginPath(); g.arc(R * 0.16, 0, R * 0.64, Math.PI * 0.42, Math.PI * 1.58); g.closePath(); g.fill();
    if (oni) { g.fillStyle = '#ffd23f'; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(R * 0.3, s * R * 0.2); g.lineTo(R * 0.95, s * R * 0.42); g.lineTo(R * 0.42, s * R * 0.6); g.closePath(); g.fill(); } }
    g.restore();
    if (frozen) { g.save(); g.translate(e.x, e.y); g.fillStyle = 'rgba(170,225,255,.62)'; g.strokeStyle = '#e8f8ff'; g.lineWidth = R * 0.14; g.beginPath(); for (let i = 0; i < 6; i++) { const a = i * TAU / 6 + 0.3; g.lineTo(Math.cos(a) * R * 1.45, Math.sin(a) * R * 1.45); } g.closePath(); g.fill(); g.stroke();
      g.strokeStyle = 'rgba(255,255,255,.9)'; g.lineWidth = R * 0.1; const tw = RM ? 1 : 0.6 + 0.4 * Math.sin(now * 5 + e.id); g.beginPath(); g.moveTo(-R * 0.7, -R * 0.5 - R * 0.3 * tw); g.lineTo(-R * 0.7, -R * 0.5 + R * 0.3 * tw); g.moveTo(-R * 0.7 - R * 0.3 * tw, -R * 0.5); g.lineTo(-R * 0.7 + R * 0.3 * tw, -R * 0.5); g.stroke(); g.restore(); }
    if (e.safe) { g.strokeStyle = K.CH[st.call.c]; g.lineWidth = R * 0.2; circ(g, e.x, e.y, R * 1.55); g.stroke(); }
    if (e.rest > 0 && oni && st.phase === 'play') { g.fillStyle = 'rgba(255,255,255,.85)'; for (let i = 0; i < 3; i++) { circ(g, e.x + (i - 1) * R * 0.5, e.y - R * 1.7 - Math.abs(Math.sin(now * 6 + i)) * R * 0.25, R * 0.14); g.fill(); } }
  }
  function label(x, y, s, bgc, fg) { const px = clamp(S * 0.42, 10, 14); g.font = '800 ' + px + 'px ' + FONT; const w = g.measureText(s).width + px * 0.9, hh = px * 1.5, sx = clamp(OX + x * S, w / 2 + 2, W - w / 2 - 2), sy = Math.max(hh / 2 + 2, OY + y * S); g.fillStyle = bgc; rr(g, sx - w / 2, sy - hh / 2, w, hh, hh / 2); g.fill(); g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, sx, sy + 0.5); }
  function draw(now) {
    resize(); if (!world || (st.phase === 'idle' && world.portrait !== portraitNow())) { buildWorld(portraitNow()); setupEnts(); resize(); }
    const key = cv.width + 'x' + cv.height + ':' + world.portrait; if (key !== bgKey) makeBg();
    g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(bg, 0, 0); g.setTransform(DPR, 0, 0, DPR, 0, 0);
    g.save(); g.translate(OX, OY); g.scale(S, S);
    const playing = st.phase === 'play';
    // いろおに：その色のものを光らせる
    if (st.mode === 'iro' && st.call && (playing || st.phase === 'end')) { const pu = RM ? 0.5 : 0.5 + 0.5 * Math.sin(now * 6); g.strokeStyle = K.CH[st.call.c]; g.lineWidth = 0.12 + pu * 0.1; g.globalAlpha = 0.55 + pu * 0.4;
      for (const o of world.obs) { if (o.col !== st.call.c) continue; const m = K.SAFE_M * 0.6; if (o.r) { circ(g, o.x, o.y, o.r + m); } else rr(g, o.x - o.w / 2 - m, o.y - o.h / 2 - m, o.w + m * 2, o.h + m * 2, 0.5); g.stroke(); } g.globalAlpha = 1; }
    for (const p of FP) { g.save(); g.translate(p.x, p.y); g.rotate(p.a); g.globalAlpha = clamp(p.l / 2.4, 0, 1) * 0.28; g.fillStyle = p.oni ? '#7a1f1f' : '#3d5a2a'; ell(g, 0, 0, 0.13, 0.075); g.fill(); g.restore(); }
    for (const p of DU) { g.globalAlpha = clamp(p.l / p.m, 0, 1) * 0.55; g.fillStyle = '#f3e3bd'; circ(g, p.x, p.y, p.r); g.fill(); } g.globalAlpha = 1;
    const order = ents.slice().sort((a, b) => (a.state === 'out') - (b.state === 'out') || a.y - b.y); for (const e of order) drawEnt(e, now);
    // 木のは（人の上にかぶさる）
    for (const o of world.obs) { if (o.t !== 'tree') continue; const sw = RM ? 0 : Math.sin(now * 1.3 + o.x) * 0.05; g.save(); g.translate(o.x + sw, o.y);
      const q = g.createRadialGradient(-o.r * 0.3, -o.r * 0.35, o.r * 0.1, 0, 0, o.r * 1.15); q.addColorStop(0, '#5fc467'); q.addColorStop(1, '#2f8f3f'); g.fillStyle = q; g.globalAlpha = 0.93;
      g.beginPath(); for (let i = 0; i < 9; i++) { const a = i * TAU / 9, rr2 = o.r * (1.02 + 0.1 * Math.sin(i * 2.4 + o.y)); g.lineTo(Math.cos(a) * rr2, Math.sin(a) * rr2); } g.closePath(); g.fill(); g.globalAlpha = 1;
      g.fillStyle = 'rgba(255,255,255,.18)'; circ(g, -o.r * 0.3, -o.r * 0.32, o.r * 0.32); g.fill(); g.fillStyle = 'rgba(20,80,30,.25)'; circ(g, o.r * 0.3, o.r * 0.3, o.r * 0.3); g.fill(); g.restore(); }
    for (const p of ST_) { g.globalAlpha = clamp(p.l / 0.6, 0, 1); g.fillStyle = p.c; g.save(); g.translate(p.x, p.y); g.rotate(p.l * 8); g.beginPath(); for (let i = 0; i < 8; i++) { const a = i * TAU / 8, r2 = i % 2 ? 0.06 : 0.16; g.lineTo(Math.cos(a) * r2, Math.sin(a) * r2); } g.closePath(); g.fill(); g.restore(); } g.globalAlpha = 1;
    g.restore();
    // ラベル
    for (const e of ents) { if (e.state === 'out') continue; const R = Math.max(K.BODY * S * 1.12, 9) / S;
      if (e.me) { const bob = RM ? 0 : Math.sin(now * 5) * 0.08; label(e.x, e.y - R * 2.5 + bob, 'あなた', '#14181d', '#fff'); const sx = OX + e.x * S, sy = OY + (e.y - R * 1.75 + bob) * S; g.fillStyle = '#14181d'; g.beginPath(); g.moveTo(sx - 5, sy - 3); g.lineTo(sx + 5, sy - 3); g.lineTo(sx, sy + 4); g.closePath(); g.fill(); }
      else if (e.role === 'oni' && st.phase !== 'end') label(e.x, e.y - R * 2.2, 'おに', '#d7263d', '#fff'); }
    for (const p of POP) { g.globalAlpha = clamp(p.l, 0, 1); g.textAlign = 'center'; g.textBaseline = 'middle'; const px = clamp(S * 0.6, 13, 20); g.font = '900 ' + px + 'px ' + FONT; g.lineWidth = 3; g.strokeStyle = 'rgba(20,24,29,.8)'; const sx = clamp(OX + p.x * S, 40, W - 40), sy = OY + p.y * S; g.strokeText(p.s, sx, sy); g.fillStyle = p.c; g.fillText(p.s, sx, sy); } g.globalAlpha = 1;
    hud(now);
    for (const p of CF) { g.save(); g.translate(p.x, p.y); g.rotate(p.r); g.globalAlpha = clamp(p.l, 0, 1); g.fillStyle = p.c; const k = Math.abs(Math.cos(p.r * 1.7)); g.fillRect(-p.w / 2, -p.h / 2 * k, p.w, p.h * k); g.restore(); }
  }
  function hud(now) {
    const hb = clamp(H * 0.075, 30, 42), ph = st.phase; g.textBaseline = 'middle';
    if (ph === 'play' || ph === 'count' || ph === 'end') {
      g.fillStyle = 'rgba(20,24,29,.72)'; g.fillRect(0, 0, W, hb);
      const left = Math.max(0, st.limit - st.t), fz = clamp(hb * 0.4, 11, 15);
      g.fillStyle = '#fff'; g.textAlign = 'left'; tx(g, MN[st.mode], 8, hb / 2 + 1, fz, W * 0.3);
      const m = st.mode, total = K.N_RUN; let rt;
      if (st.role === 'run') rt = m === 'kori' ? 'じゆう ' + freeN() + '/' + total : m === 'fue' ? 'おに ' + oniN() + 'にん' : 'のこり ' + freeN() + '/' + total;
      else rt = m === 'kori' ? 'こおり ' + (total - freeN()) + '/' + total : m === 'fue' ? 'つかまえた ' + (total - freeN()) + '/' + total : 'つかまえた ' + st.caught + '/' + K.IRO_GOAL;
      g.textAlign = 'right'; tx(g, rt, W - 8, hb / 2 + 1, fz, W * 0.3);
      const bw = W * 0.3, bx = (W - bw) / 2; g.fillStyle = 'rgba(255,255,255,.22)'; rr(g, bx, hb * 0.62, bw, hb * 0.2, 3); g.fill(); g.fillStyle = left < 10 ? '#fbbf24' : '#7dd3fc'; rr(g, bx, hb * 0.62, Math.max(2, bw * left / st.limit), hb * 0.2, 3); g.fill();
      g.fillStyle = '#fff'; g.textAlign = 'center'; tx(g, 'のこり ' + Math.ceil(left) + 'びょう', W / 2, hb * 0.33, fz * 0.95, bw + 30);
    }
    if (st.mode === 'iro' && st.call && ph === 'play') {
      const age = st.t - st.call.at, big = age < 1.3, c = st.call.c, s = big ? 'いろは… ' + K.CN[c] + '！' : K.CN[c] + '：' + colNames(c), px = big ? clamp(W * 0.075, 20, 34) * (RM ? 1 : 1 + 0.25 * Math.max(0, 1 - age * 3)) : clamp(W * 0.036, 11.5, 15);
      g.font = '900 ' + px + 'px ' + FONT; const w = Math.min(W - 12, g.measureText(s).width + px * 1.4), hh = px * 1.7, y = big ? H * 0.22 : hb + 6 + hh / 2;
      g.fillStyle = K.CH[c]; rr(g, (W - w) / 2, y - hh / 2, w, hh, hh / 2); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 2; g.stroke(); g.fillStyle = c === 'y' ? '#14181d' : '#fff'; g.textAlign = 'center'; tx(g, s, W / 2, y + 1, px, w - px, 900);
      if (!big) { const k = clamp((st.call.next - st.t) / K.CALL_T, 0, 1); g.fillStyle = 'rgba(20,24,29,.5)'; rr(g, (W - w) / 2 + 8, y + hh / 2 + 3, w - 16, 4, 2); g.fill(); g.fillStyle = '#fff'; rr(g, (W - w) / 2 + 8, y + hh / 2 + 3, Math.max(2, (w - 16) * k), 4, 2); g.fill(); }
    }
    if (ph === 'play' && me) {
      // スタミナ
      const bw = clamp(W * 0.34, 96, 170), bh = 12, x = 8, y = H - bh - 10; g.fillStyle = 'rgba(20,24,29,.6)'; rr(g, x - 4, y - 18, bw + 8, bh + 24, 8); g.fill();
      g.fillStyle = '#fff'; g.textAlign = 'left'; tx(g, me.tired ? '💨 ひとやすみ…' : '💨 ダッシュ', x + 2, y - 8, 11, bw);
      g.fillStyle = 'rgba(255,255,255,.25)'; rr(g, x, y, bw, bh, 6); g.fill(); g.fillStyle = me.tired ? '#f87171' : me.stm > 0.5 ? '#4ade80' : '#fbbf24'; rr(g, x, y, Math.max(3, bw * me.stm), bh, 6); g.fill();
      if (me.state === 'frozen') { g.textAlign = 'center'; g.fillStyle = 'rgba(20,24,29,.7)'; const s = 'こおっている… なかまを まとう'; const px = clamp(W * 0.045, 13, 18); g.font = '800 ' + px + 'px ' + FONT; const w = g.measureText(s).width + 24; rr(g, (W - w) / 2, H * 0.3 - px, w, px * 2, px); g.fill(); g.fillStyle = '#bfe9ff'; g.fillText(s, W / 2, H * 0.3 + 1); }
      else if (st.t < 4 && stick.id === null && !st.auto) { g.textAlign = 'center'; const s = 'ゆびで なぞって うごかそう', px = clamp(W * 0.045, 13, 18); g.font = '800 ' + px + 'px ' + FONT; const w = g.measureText(s).width + 24; g.fillStyle = 'rgba(20,24,29,.7)'; rr(g, (W - w) / 2, H * 0.8 - px, w, px * 2, px); g.fill(); g.fillStyle = '#fff'; g.fillText(s, W / 2, H * 0.8 + 1); }
    }
    if (stick.id !== null && (ph === 'play' || ph === 'count')) {
      const R = K.STICK; g.strokeStyle = 'rgba(255,255,255,.8)'; g.lineWidth = 2; g.fillStyle = 'rgba(20,24,29,.25)'; circ(g, stick.ox, stick.oy, R); g.fill(); g.stroke();
      g.setLineDash([5, 6]); g.strokeStyle = stick.dash ? '#fbbf24' : 'rgba(255,255,255,.5)'; circ(g, stick.ox, stick.oy, R * K.STICK_DASH); g.stroke(); g.setLineDash([]);
      const l = hyp(stick.x - stick.ox, stick.y - stick.oy), m = Math.min(l, R * (K.STICK_DASH + 0.25)), kx = l ? stick.ox + (stick.x - stick.ox) / l * m : stick.ox, ky = l ? stick.oy + (stick.y - stick.oy) / l * m : stick.oy;
      g.fillStyle = stick.dash ? '#fbbf24' : '#fff'; circ(g, kx, ky, 15); g.fill(); g.strokeStyle = 'rgba(20,24,29,.5)'; g.stroke();
    }
    if (ph === 'idle') { g.fillStyle = 'rgba(20,24,29,.45)'; g.fillRect(0, 0, W, H); g.fillStyle = '#fff'; g.textAlign = 'center'; tx(g, MN[st.mode] + '・' + RN[st.role] + 'やく', W / 2, H * 0.4, clamp(W * 0.07, 18, 34), W - 24, 900); tx(g, '「スタート」を おしてね', W / 2, H * 0.4 + clamp(W * 0.09, 26, 46), clamp(W * 0.045, 13, 20), W - 24); tx(g, goalTextIdle(), W / 2, H * 0.4 + clamp(W * 0.16, 48, 84), clamp(W * 0.036, 11.5, 15), W - 24, 700); }
    if (ph === 'count') { g.fillStyle = 'rgba(20,24,29,.4)'; g.fillRect(0, hb, W, H - hb); const n = Math.max(1, Math.ceil(st.cd)), fr = st.cd - Math.floor(st.cd), sc = RM ? 1 : 1 + 0.35 * fr; g.fillStyle = '#fff'; g.textAlign = 'center'; tx(g, String(n), W / 2, H * 0.45, clamp(W * 0.3, 70, 150) * sc, W, 900);
      tx(g, st.role === 'run' ? 'あなたは にげる！' : 'あなたは おに！', W / 2, H * 0.45 + clamp(W * 0.22, 60, 110), clamp(W * 0.06, 16, 28), W - 24, 900); tx(g, goalText(), W / 2, H * 0.45 + clamp(W * 0.3, 84, 150), clamp(W * 0.036, 11.5, 15), W - 24, 700); }
    if (ph === 'end' && st.res) { const R = st.res; g.fillStyle = 'rgba(20,24,29,.55)'; g.fillRect(0, 0, W, H); const cw = Math.min(W - 24, 380), lh = clamp(W * 0.05, 17, 22), ch = lh * (R.lines.length + 1.2) + clamp(W * 0.12, 44, 64) + 30, cx = (W - cw) / 2, cy = (H - ch) / 2;
      g.fillStyle = '#fff'; rr(g, cx, cy, cw, ch, 18); g.fill(); g.strokeStyle = R.win ? '#16a34a' : '#64748b'; g.lineWidth = 4; g.stroke(); g.textAlign = 'center'; g.fillStyle = R.win ? '#15803d' : '#334155';
      let y = cy + clamp(W * 0.1, 36, 50); tx(g, (R.win ? '🎉 ' : '😢 ') + R.title, W / 2, y, clamp(W * 0.065, 19, 28), cw - 24, 900); y += clamp(W * 0.085, 30, 40); g.fillStyle = '#14181d'; for (const s of R.lines) { tx(g, s, W / 2, y, lh * 0.72, cw - 24, 700); y += lh; }
      g.fillStyle = '#5b6470'; tx(g, '「もういちど」で、また あそべます', W / 2, y + 4, lh * 0.62, cw - 24, 700); }
  }
  function goalTextIdle() { const lim = (st.role === 'run' ? K.T_RUN : K.T_ONI)[st.mode], m = st.mode; if (st.role === 'run') return m === 'kori' ? lim + 'びょう、ぜんいんが こおらなければ クリア' : lim + 'びょう、つかまらなければ クリア'; return m === 'iro' ? lim + 'びょうで ' + K.IRO_GOAL + 'にん つかまえよう' : lim + 'びょうで ぜんいん ' + (m === 'kori' ? 'こおらせよう' : 'つかまえよう'); }

  // ---------- 画面のまわり ----------
  function say(s) { $('ogStat').textContent = s; }
  function ui() {
    const busy = st.phase === 'play' || st.phase === 'count';
    for (const [id, k] of [['ogRole', 'role'], ['ogMode', 'mode'], ['ogDiff', 'diff']]) for (const el of $(id).querySelectorAll('button')) { const on = el.dataset.v === st[k]; el.classList.toggle('on', on); el.setAttribute('aria-pressed', on); el.disabled = busy; }
    $('ogGo').disabled = busy; $('ogGo').textContent = busy ? 'プレイちゅう…' : st.phase === 'end' ? '▶ もういちど' : '▶ スタート';
    $('ogStop').disabled = st.phase === 'idle'; $('ogDash').disabled = !busy; if (!busy) { btnDash = false; $('ogDash').classList.remove('on'); }
    cv.style.touchAction = busy ? 'none' : 'pan-y';
    $('ogSnd').textContent = st.snd ? '🔊 おと：オン' : '🔇 おと：オフ'; $('ogSnd').setAttribute('aria-pressed', st.snd);
  }
  for (const [id, k] of [['ogRole', 'role'], ['ogMode', 'mode'], ['ogDiff', 'diff']]) for (const el of $(id).querySelectorAll('button')) el.addEventListener('click', () => { setOpt(k, el.dataset.v); say(MN[st.mode] + '・' + RN[st.role] + 'やく・' + diff().nm + '。「スタート」を おしてね。'); });
  $('ogGo').addEventListener('click', () => start()); $('ogStop').addEventListener('click', stop);
  $('ogSnd').addEventListener('click', () => { st.snd = !st.snd; if (st.snd && !AC) { try { AC = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { st.snd = false; } } if (AC && AC.state === 'suspended') AC.resume(); ui(); beep(660, 0.1); });

  // ---------- 実験モード ----------
  const lc = $('ogLab'), lg = lc.getContext('2d');
  const lab = { v: K.V_M, u: K.LAB_U, deg: 90, los: true, t: 0, run: false, calc: null, LW: 300, LH: 200 };
  function labCalc() {
    const pts = [[0, 0, 0]], d = K.LAB_D, tp = pursuit(d, lab.v, lab.u, lab.deg, pts), ti = intercept(d, lab.v, lab.u, lab.deg);
    const th = lab.deg * Math.PI / 180, c = Math.cos(th), s = Math.sin(th), tEnd = Math.max(tp === null ? Math.min(K.LAB_MAX, 12) : tp, ti === null ? 0 : ti);
    let x0 = 0, x1 = d, y0 = 0, y1 = 0; const inc = (x, y) => { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); };
    inc(d + lab.u * c * tEnd, lab.u * s * tEnd); for (const p of pts) { if (p[2] > tEnd) break; inc(p[0], p[1]); }
    lab.calc = { tp, ti, pts, c, s, d, tEnd, x0, x1, y0, y1 }; lab.t = tEnd; lab.run = false;
    $('ogVv').textContent = 'びょうそく ' + lab.v.toFixed(2) + 'm（じそく ' + (lab.v * 3.6).toFixed(1) + 'km）'; $('ogUv').textContent = 'びょうそく ' + lab.u.toFixed(2) + 'm（じそく ' + (lab.u * 3.6).toFixed(1) + 'km）';
    const f = t => t === null ? null : t.toFixed(2) + 'びょう（' + (t * lab.v).toFixed(1) + 'm はしる）';
    let o = 'まっすぐ おう：' + (f(tp) || K.LAB_MAX + 'びょうでは おいつけない') + '／さきまわり：' + (f(ti) || 'おいつけない') + '。';
    if (tp !== null && ti !== null) o += tp - ti < 0.005 ? ' どちらも おなじ（まっすぐ にげる あいてには、さきまわりも まっすぐ おうのと おなじ みち）。' : ' さきまわりの ほうが ' + (tp - ti).toFixed(2) + 'びょう はやい。';
    else if (tp === null && ti !== null) o += ' さきまわりなら つかまえられる。'; else if (tp === null) o += ' おにが おそいと、おいつけません。おにを はやくして みよう。';
    $('ogLabOut').textContent = o; $('ogLabGo').textContent = '▶ じっけん スタート';
  }
  function labDraw() {
    const r = lc.getBoundingClientRect(), d = Math.min(2, window.devicePixelRatio || 1), w = Math.max(1, Math.round(r.width * d)), h = Math.max(1, Math.round(r.height * d)); if (lc.width !== w || lc.height !== h) { lc.width = w; lc.height = h; }
    const LW = lab.LW = Math.max(1, r.width), LH = lab.LH = Math.max(1, r.height), C = lab.calc; lg.setTransform(d, 0, 0, d, 0, 0); lg.clearRect(0, 0, LW, LH); if (!C) return;
    const pad = 34, sc = Math.min((LW - pad * 2) / Math.max(1e-6, C.x1 - C.x0), (LH - pad * 2) / Math.max(1e-6, C.y1 - C.y0, 2)), cx = (C.x0 + C.x1) / 2, cy = (C.y0 + C.y1) / 2;
    const X = x => LW / 2 + (x - cx) * sc, Y = y => LH / 2 - (y - cy) * sc, t = lab.t;
    // ます目（5mごと）
    lg.strokeStyle = '#e3e8ef'; lg.lineWidth = 1; lg.beginPath(); for (let x = Math.floor((cx - LW / sc) / 5) * 5; X(x) < LW; x += 5) { lg.moveTo(X(x), 0); lg.lineTo(X(x), LH); } for (let y = Math.floor((cy - LH / sc) / 5) * 5; Y(y) > 0; y += 5) { lg.moveTo(0, Y(y)); lg.lineTo(LW, Y(y)); } lg.stroke();
    lg.fillStyle = '#8b95a3'; lg.textAlign = 'left'; lg.textBaseline = 'bottom'; tx(lg, '1ます＝5m', 6, LH - 4, 11, 0, 700);
    const rp = tt => [C.d + lab.u * C.c * tt, lab.u * C.s * tt];
    // にげる人の道
    lg.lineCap = 'round'; lg.lineJoin = 'round'; lg.strokeStyle = '#16a34a'; lg.lineWidth = 3; lg.beginPath(); lg.moveTo(X(C.d), Y(0)); const re = rp(Math.min(t, C.tEnd)); lg.lineTo(X(re[0]), Y(re[1])); lg.stroke();
    // 先回り
    if (C.ti !== null) { const ip = rp(C.ti), k = Math.min(1, t / C.ti), bx = ip[0] * k, by = ip[1] * k;
      if (lab.los) { lg.strokeStyle = 'rgba(47,111,237,.45)'; lg.lineWidth = 1; lg.setLineDash([3, 4]); const n = 5; for (let i = 1; i < n; i++) { const tt = C.ti * i / n; if (tt > t) break; const q = rp(tt); lg.beginPath(); lg.moveTo(X(ip[0] * i / n), Y(ip[1] * i / n)); lg.lineTo(X(q[0]), Y(q[1])); lg.stroke(); } lg.setLineDash([]); }
      lg.strokeStyle = '#2f6fed'; lg.lineWidth = 3; lg.beginPath(); lg.moveTo(X(0), Y(0)); lg.lineTo(X(bx), Y(by)); lg.stroke(); lg.fillStyle = '#2f6fed'; lg.beginPath(); lg.arc(X(bx), Y(by), 6, 0, TAU); lg.fill();
      if (t >= C.ti) { lg.textAlign = 'center'; lg.textBaseline = 'bottom'; lg.fillStyle = '#1d4fc4'; tx(lg, 'さきまわり ' + C.ti.toFixed(2) + 'びょう', clamp(X(ip[0]), 70, LW - 70), clamp(Y(ip[1]) - 9, 14, LH - 4), 12.5, LW - 12, 800); } }
    // まっすぐ追う
    { lg.strokeStyle = '#d97706'; lg.lineWidth = 3; lg.beginPath(); let lx = 0, ly = 0; lg.moveTo(X(0), Y(0)); for (const p of C.pts) { if (p[2] > t) break; lg.lineTo(X(p[0]), Y(p[1])); lx = p[0]; ly = p[1]; } lg.stroke(); lg.fillStyle = '#d97706'; lg.beginPath(); lg.arc(X(lx), Y(ly), 6, 0, TAU); lg.fill();
      if (lab.los && (C.tp === null || t < C.tp)) { const q = rp(t); lg.strokeStyle = 'rgba(217,119,6,.5)'; lg.lineWidth = 1; lg.setLineDash([3, 4]); lg.beginPath(); lg.moveTo(X(lx), Y(ly)); lg.lineTo(X(q[0]), Y(q[1])); lg.stroke(); lg.setLineDash([]); }
      if (C.tp !== null && t >= C.tp) { lg.textAlign = 'center'; lg.textBaseline = 'top'; lg.fillStyle = '#b45309'; tx(lg, 'まっすぐ おう ' + C.tp.toFixed(2) + 'びょう', clamp(X(lx), 80, LW - 80), clamp(Y(ly) + 9, 4, LH - 18), 12.5, LW - 12, 800); } }
    // にげる人・おに
    const q = rp(Math.min(t, C.tEnd)); lg.fillStyle = '#16a34a'; lg.beginPath(); lg.arc(X(q[0]), Y(q[1]), 6, 0, TAU); lg.fill();
    lg.fillStyle = '#d7263d'; lg.beginPath(); lg.arc(X(0), Y(0), 7, 0, TAU); lg.fill(); lg.fillStyle = '#14181d'; lg.textAlign = 'center'; lg.textBaseline = 'top'; tx(lg, 'おに', clamp(X(0), 16, LW - 16), Math.min(LH - 14, Y(0) + 10), 11.5, 0, 800);
    lg.textBaseline = 'top'; tx(lg, 'にげる人', clamp(X(C.d), 28, LW - 28), Math.min(LH - 14, Y(0) + 10), 11.5, 0, 800);
    lg.textAlign = 'right'; lg.fillStyle = '#5b6470'; tx(lg, t.toFixed(1) + 'びょう', LW - 8, 8, 12, 0, 800);
  }
  function labGo() { if (!lab.calc) labCalc(); lab.t = 0; lab.run = true; $('ogLabGo').textContent = '⏵ じっけんちゅう…'; }
  function labSet(o) { if (o.v !== undefined) lab.v = clamp(+o.v, 2, 7); if (o.u !== undefined) lab.u = clamp(+o.u, 1, 7); if (o.deg !== undefined) lab.deg = +o.deg; $('ogV').value = lab.v; $('ogU').value = lab.u; for (const el of $('ogAng').querySelectorAll('button')) { const on = +el.dataset.v === lab.deg; el.classList.toggle('on', on); el.setAttribute('aria-pressed', on); } labCalc(); }
  $('ogV').addEventListener('input', e => labSet({ v: e.target.value })); $('ogU').addEventListener('input', e => labSet({ u: e.target.value }));
  for (const el of $('ogAng').querySelectorAll('button')) el.addEventListener('click', () => labSet({ deg: el.dataset.v }));
  $('ogLabGo').addEventListener('click', labGo); $('ogLabKid').addEventListener('click', () => { labSet({ v: K.V_M, u: K.V_F }); labGo(); });
  $('ogLabLos').addEventListener('click', () => { lab.los = !lab.los; $('ogLabLos').textContent = '👁 みえる むきの せん：' + (lab.los ? 'オン' : 'オフ'); $('ogLabLos').setAttribute('aria-pressed', lab.los); });

  // ---------- シェア ----------
  const shareText = () => { const L = st.last; if (!L) return 'こおりおに・ふえおに・いろおにで あそべる「おにごっこゲーム」。おいかけ方の じっけんモードつき｜シミュラボ';
    return 'おにごっこゲーム（' + MN[L.mode].replace(/^\S+\s/, '') + '・' + RN[L.role] + 'やく・' + K.DIFF[L.diff].nm + '）' + (L.win ? 'を クリア！' : 'に ちょうせん！') + ' はしった きょりは ' + L.dist + 'm｜シミュラボ'; };
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- ループ ----------
  let last = 0, raf = 0, clock = 0;
  function frame(ts) {
    const dt = Math.min(0.05, (ts - last) / 1000 || 0); last = ts; clock += dt;
    if (st.phase === 'count') { st.cd -= dt; if (st.cd <= 0) { st.phase = 'play'; beep(880, 0.15); ui(); } }
    else if (st.phase === 'play') tick(dt);
    fxStep(dt); draw(clock);
    if (lab.run) { lab.t += dt * Math.max(1, lab.calc.tEnd / 7); if (lab.t >= lab.calc.tEnd) { lab.t = lab.calc.tEnd; lab.run = false; $('ogLabGo').textContent = '▶ もういちど じっけん'; } }
    labDraw(); raf = requestAnimationFrame(frame);
  }
  resize(); buildWorld(portraitNow()); setupEnts(); ui(); labSet({}); draw(0); raf = requestAnimationFrame(frame);

  // ---------- テスト用 ----------
  window.__t = {
    K, intercept, pursuit,
    setup(o) { o = o || {}; if (st.phase === 'play' || st.phase === 'count') stop(); for (const k of ['role', 'mode', 'diff']) if (o[k]) setOpt(k, o[k]); return this.s; },
    start(sd) { start(sd); return this.s; }, stop() { stop(); return this.s; },
    skipCountdown() { if (st.phase === 'count') { st.cd = 0; st.phase = 'play'; ui(); } return this.s; },
    // sec 秒ぶん、1/60秒きざみで進める（絵はかかない）
    step(sec) { this.skipCountdown(); const n = Math.round((sec || 0) * 60); for (let i = 0; i < n && st.phase === 'play'; i++) tick(1 / 60); return this.s; },
    input(x, y, dash) { tin = (x || y || dash) ? { x: x || 0, y: y || 0, dash: !!dash } : null; return tin; },
    auto(on) { st.auto = !!on; return st.auto; },
    // 1ゲームを自動で最後まで（あなたの役もコンピューターが動かす）
    run(o) { o = o || {}; this.setup(o); st.auto = true; start(o.seed === undefined ? 12345 : o.seed); this.skipCountdown(); let n = 0; while (st.phase === 'play' && n++ < 60 * 120) tick(1 / 60); st.auto = false; return st.res; },
    place(i, x, y) { const e = ents[i]; if (e) { e.x = x; e.y = y; e.vx = e.vy = 0; pushOut(e); } return this.ents; },
    blocked: (x1, y1, x2, y2) => blocked(x1, y1, x2, y2), nearColor: (x, y, c) => nearColor({ x, y }, c),
    lab(o) { labSet(o || {}); return { v: lab.v, u: lab.u, deg: lab.deg, tp: lab.calc.tp, ti: lab.calc.ti, out: $('ogLabOut').textContent }; }, labGo() { labGo(); return lab.run; },
    get ents() { return ents.map(e => ({ id: e.id, role: e.role, me: e.me, x: +e.x.toFixed(2), y: +e.y.toFixed(2), state: e.state, stm: +e.stm.toFixed(2), safe: e.safe, rest: +e.rest.toFixed(2) })); },
    get s() { return { role: st.role, mode: st.mode, diff: st.diff, phase: st.phase, t: +st.t.toFixed(2), limit: st.limit, free: freeN(), oni: oniN(), caught: st.caught, call: st.call ? st.call.c : null, calls: st.calls, dist: +st.dist.toFixed(2), res: st.res, world: world ? { w: world.w, h: world.h, portrait: world.portrait } : null, W: Math.round(W), H: Math.round(H), fx: FP.length + DU.length + CF.length, go: $('ogGo').textContent, stat: $('ogStat').textContent, share: shareText(), running: !!raf, reducedMotion: RM }; },
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


def build():
    url = f"{BASE}/sims/{SLUG}/"
    og_t = OG_T.replace("\n", "｜")
    ld_app = {"@context": "https://schema.org", "@type": "WebApplication", "name": NAME, "url": url, "description": DESC,
              "applicationCategory": "GameApplication", "operatingSystem": "Any", "inLanguage": "ja", "isAccessibleForFree": True,
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"}}
    ld_bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "ホーム", "item": BASE + "/"}, {"@type": "ListItem", "position": 2, "name": NAME, "item": url}]}
    ld_faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a_}} for q, a_ in FAQ]}
    for s, _, _ in REL:
        assert os.path.isfile(os.path.join(ROOT, "sims", s, "index.html")), f"関連リンク先がない: {s}"
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{a_}</dd>" for q, a_ in FAQ)
    refs = "".join(f"<li>{r}</li>" for r in REFS)
    js = JS.replace("__CONST__", json.dumps(K, ensure_ascii=False))
    body = BODY.replace("__CALL__", str(K["CALL_T"])).replace("__LABD__", str(K["LAB_D"]))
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
    <p class="og-note" style="font-weight:400">{esc(NOTE)}</p>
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
    print(f"  小5 50m走：男子{SRC['T50_M']}秒＝秒速{V_M:.3f}m／女子{SRC['T50_F']}秒＝秒速{V_F:.3f}m　ダッシュ 秒速{K['V_DASH']}m")
    for lab, tp, ti in LAB_ROWS:
        print(f"  {lab}: まっすぐ追う {tp:.2f}秒／先回り {ti:.2f}秒")
