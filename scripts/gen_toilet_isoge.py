# -*- coding: utf-8 -*-
"""トイレへいそげ！（2026-12-18・リクエスト「トイレへ急げ」）
   sims/toilet-isoge/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_toilet_isoge.py
   学校のろうか（上から見たマス目の地図）で、休み時間のうちにトイレまで行くゲーム。
   速さは3つ（あるく・はやあるき・はしる）。先生の前を走ると止められ、ぬれた床を急ぐとすべる。全5ステージ。
   実験モード：トイレから「あと何マス」の数字が広がるアニメ（幅優先探索）と、マスが少ない道／時間が短い道のくらべ。
   速さ・とまる秒数・休み時間の長さ・星の分かれ目は、すべてこのページで決めた設定（めやす）＝定数 K。
   体の数字は SRC（REFS の出どころで確かめたもの）。もらす表現は出さない。医療の助言はしない。"""
import heapq, html as H, io, json, math, os, sys
from collections import deque

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "toilet-isoge"
NAME = "トイレへいそげ！"
CAT = "あそぶ・実験"
REQ = "トイレへ急げ"   # 読者のリクエスト（原文のまま）
TITLE = "トイレへいそげ！｜学校のろうか迷路ゲームで、最短の道の見つけ方（幅優先探索）がわかる｜シミュラボ"
DESC = ("休み時間のうちに、学校のろうかを通ってトイレまで行く、無料の迷路ゲーム。走ると速いけれど、先生の前を走ると止められ、ぬれた床を急ぐとすべります。"
        "全5ステージ。実験モードでは、トイレから「あと何マス」の数字が広がるアニメで、最短の道の見つけ方（幅優先探索）がわかります。"
        "おしっこができるしくみ（じん臓・ぼうこう）も、出典つきでやさしく解説します。")
OG_T = "トイレへいそげ！\nろうか迷路ゲーム"
OG_D = "休み時間のうちに、トイレまで行けるかな。走るだけでは、まにあわない。最短の道は「あと何マス」の数字で見つけよう。"
H1 = "トイレへ<br>いそげ！"
LEAD = ("休み時間のうちに、ろうかを通ってトイレまで行くゲームです。走るといちばん速いけれど、先生の前を走ると止められます。ぬれた床を急ぐと、すべります。"
        "だから、「はやあるき」や「あるく」がいちばんよい場面があります。いちばん近い道は、「実験」の数字で見つけられます。")
NOTE = (f"このゲームは、「{REQ}」というリクエストにこたえて作りました。"
        "歩く速さ・先生に止められる時間・休み時間の長さ・星の数の分かれ目は、ゲームのために決めた設定（めやす）で、本物の学校や人を測った数字ではありません。"
        "体のしくみの数字は、学会などのページで確かめたものだけを、出典つきで書いています。本物のろうかは、走らずに歩きましょう。")

# ---------- 地図（# かべ・. ろうか・S スタート・T トイレ・! 先生が見ている所・P 先生・~ ぬれた床・F 友だちの列） ----------
MAPS = [
    ["#########",
     "#S..#..T#",
     "#.#.#.#.#",
     "#.#...#.#",
     "#.#.###.#",
     "#...#...#",
     "#########"],
    ["###########",
     "#S.!!!!!.T#",
     "#.###P###.#",
     "#.#.....#.#",
     "#.#.###.#.#",
     "#.#.#...#.#",
     "#...#.###.#",
     "#.#.......#",
     "###########"],
    ["#############",
     "#S....#....T#",
     "#.###.#.###.#",
     "#.#...~...#.#",
     "#.#.#####.#.#",
     "#.#.......#.#",
     "#.#########.#",
     "#...........#",
     "#############"],
    ["###############",
     "#S...F....#.#T#",
     "#.##.####.#.#.#",
     "#.#..#....#.#.#",
     "#.#.##.####.#.#",
     "#...#..!!!..#.#",
     "#.###.##P##.#.#",
     "#.#...#...#.~.#",
     "#.#.###.#.###.#",
     "#.......#.....#",
     "###############"],
    ["#################",
     "#S............#.#",
     "#.###########.#.#",
     "#.#.........#.#.#",
     "#.#.#######...#.#",
     "#.#.#.....#.###.#",
     "#.!!!!~~....#...#",
     "####P######.#.#.#",
     "#...........#~#.#",
     "#.#####F#####.#.#",
     "#.......#.....#.#",
     "#######...#####T#",
     "#################"],
]
NAMES = ["はじめてのろうか", "先生がいるろうか", "そうじの時間", "休み時間のろうか", "いちばん遠いトイレ"]

# ---------- 定数（すべて、このページで決めた設定。出どころのある数字は SRC のほう） ----------
K = dict(
    T=[0.5, 0.32, 0.2],     # 設定：1マス進むのにかかる秒数（あるく・はやあるき・はしる）
    PEN_T=3.0,              # 設定：先生の前を走って止められたときに、とまる秒数
    PEN_W=2.0,              # 設定：ぬれた床を急いで（はやあるき・はしる）すべったときに、とまる秒数
    LA=0.35, LB=4,          # 設定：休み時間の長さ＝いちばん少ないマス数×LA＋LB 秒（小数は切り上げ）
    S3=0.6, S2=0.85,        # 設定：星の分かれ目（トイレに着いたときのがまんメーター。60%以下＝★3、85%以下＝★2、それより上＝★1）
    CMAX=56,                # 設定：1マスの大きさの上限（画面の点）
    CROP=0.62,              # 設定：地図のまわりのかべを、何マスぶん切って見せるか（画面を広く使うため）
    LABDT=0.42,             # 設定：実験で、数字が1つ広がるまでの秒数
    DRAG_MIN=14, DRAG_MAX=46,   # 設定：なぞって動かすときの、指の動きの下限と、中心がついてくる距離（画面の点）
)
# 出どころのある数字（REFS を見て確かめたもの）
SRC = dict(
    KIDNEYS=2,              # じん臓の数（MSDマニュアル家庭版）
    GLOM=100,               # 1つのじん臓にある糸球体：約100万個（日本腎臓学会）
    GEN=150, URINE=1.5, REABS=99,   # 原尿 1日およそ150L・尿 1.5L程度・99%は再吸収（日本腎臓学会）
    EBC_ADD=2, EBC_MUL=25,  # 日本人小児の年齢別期待膀胱容量＝（年齢＋2）×25mL（日本小児泌尿器科学会の手引き）
    VOID_LO=5, VOID_HI=7,   # 排尿自立後の小児の1日の排尿回数は5〜7回が最頻値（同）
    NB=20, TOD_LO=6, TOD_HI=8,   # 新生児は1日約20回、2〜3歳で6〜8回程度（日本小児泌尿器科学会の一般向けページ）
    Y_DIJ=1959,             # ダイクストラの論文の年
)
DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def solid(c): return c in "#FP"
def cost(c): return K["T"][0] if c == "~" else K["T"][1] if c == "!" else K["T"][2]   # その場所を、止められずに通れるいちばん速い速さ


def analyze(g):
    """地図を調べる：いちばん少ないマス数・その道のいちばん短い時間・時間がいちばん短い道（マス数と秒）"""
    assert len(set(map(len, g))) == 1, "地図の横の長さがそろっていない"
    h, w = len(g), len(g[0])
    flat = "".join(g)
    assert flat.count("S") == 1 and flat.count("T") == 1
    s = next((x, y) for y in range(h) for x in range(w) if g[y][x] == "S")
    t = next((x, y) for y in range(h) for x in range(w) if g[y][x] == "T")
    d = {t: 0}; q = deque([t])
    while q:
        x, y = q.popleft()
        for dx, dy in DIRS:
            n = (x + dx, y + dy)
            if not solid(g[n[1]][n[0]]) and n not in d:
                d[n] = d[(x, y)] + 1; q.append(n)
    assert s in d, "トイレに行けない地図"
    floor = sum(not solid(c) for c in flat)
    assert floor == len(d), "入れない場所がある"

    def dij(lex):
        D = {s: (0, 0.0)}; pq = [((0, 0.0) if lex else (0.0, 0), s)]
        while pq:
            key, p = heapq.heappop(pq)
            if p == t: return key
            if key > ((D[p][0], D[p][1]) if lex else (D[p][1], D[p][0])): continue
            for dx, dy in DIRS:
                n = (p[0] + dx, p[1] + dy)
                if solid(g[n[1]][n[0]]): continue
                st, tm = D[p][0] + 1, D[p][1] + cost(g[n[1]][n[0]])
                k2 = (st, tm) if lex else (tm, st)
                old = D.get(n)
                if old is None or k2 < ((old[0], old[1]) if lex else (old[1], old[0])) :
                    D[n] = (st, tm); heapq.heappush(pq, (k2, n))
    few = dij(True); fast = dij(False)
    return dict(w=w, h=h, few=d[s], few_t=round(few[1], 2), fast_t=round(fast[0], 2), fast_n=fast[1], floor=floor)


INFO = [analyze(g) for g in MAPS]
LIMIT = [math.ceil(i["few"] * K["LA"] + K["LB"]) for i in INFO]
K.update(MAPS=MAPS, NAMES=NAMES, LIMIT=LIMIT, CHK=[dict(few=i["few"], few_t=i["few_t"], fast_t=i["fast_t"], fast_n=i["fast_n"]) for i in INFO])
for i, lim in zip(INFO, LIMIT):
    assert i["fast_t"] / lim <= K["S3"], "いちばんはやい道でも★3にならない"
    assert i["few"] * K["T"][0] + 1 < lim + 6, "あるくだけだと、きびしすぎる"
NS = len(MAPS)


def ebc(age): return (age + SRC["EBC_ADD"]) * SRC["EBC_MUL"]


# ---------- 図 ----------
def bfs_svg():
    g = ["S..#T", ".#...", "...#."]
    h, w = len(g), len(g[0]); c = 46
    t = next((x, y) for y in range(h) for x in range(w) if g[y][x] == "T")
    s = next((x, y) for y in range(h) for x in range(w) if g[y][x] == "S")
    d = {t: 0}; q = deque([t])
    while q:
        x, y = q.popleft()
        for dx, dy in DIRS:
            n = (x + dx, y + dy)
            if 0 <= n[0] < w and 0 <= n[1] < h and g[n[1]][n[0]] != "#" and n not in d:
                d[n] = d[(x, y)] + 1; q.append(n)
    path = [s]
    while path[-1] != t:
        x, y = path[-1]
        path.append(min(((x + dx, y + dy) for dx, dy in DIRS if (x + dx, y + dy) in d), key=lambda n: d[n]))
    mx = max(d.values()); ox, oy = 12, 10; out = []; txt = []
    for y in range(h):
        for x in range(w):
            X, Y = ox + x * c, oy + y * c
            if g[y][x] == "#":
                out.append(f'<rect x="{X}" y="{Y}" width="{c}" height="{c}" fill="#6fa79b" stroke="#fff" stroke-width="2"/>')
                continue
            k = d[(x, y)]; hue = 200 - 160 * k / mx
            out.append(f'<rect x="{X}" y="{Y}" width="{c}" height="{c}" fill="hsl({hue:.0f} 80% 86%)" stroke="#fff" stroke-width="2"/>')
            txt.append(f'<text x="{X + c / 2}" y="{Y + c / 2 + 9}" font-size="20" font-weight="800" text-anchor="middle" fill="#143a52">{k}</text>')
            lab = "トイレ" if (x, y) == t else "スタート" if (x, y) == s else ""
            if lab: txt.append(f'<text x="{X + c / 2}" y="{Y + 11}" font-size="8.5" font-weight="800" text-anchor="middle" fill="#143a52">{lab}</text>')
    pts = " ".join(f"{ox + x * c + c / 2},{oy + y * c + c / 2 + 3}" for x, y in path)
    out.append(f'<polyline points="{pts}" fill="none" stroke="#ff922b" stroke-opacity=".6" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/>')
    out += txt
    W, Hh = ox * 2 + w * c, oy * 2 + h * c
    return ('<figure style="margin:14px 0"><svg viewBox="0 0 %d %d" role="img" aria-label="マス目の地図に、トイレからあと何マスかの数字を書いた図。数字が1ずつへるほうへ進むと、いちばん少ないマスで着く" '
            'style="width:100%%;max-width:420px;height:auto;display:block;margin:0 auto">%s</svg>'
            '<figcaption style="font-size:12.5px;color:var(--ink-2);text-align:center;margin-top:6px">図1：トイレを0として、となりのマスへ1ずつ大きい数字を書いていく（こい緑はかべ）。スタートは「%d」。数字が1ずつへるほうへ進む、オレンジの道が、いちばん少ないマス（%dマス）の道です。</figcaption></figure>'
            % (W, Hh, "".join(out), d[s], d[s]))


def body_svg():
    lab = '<text x="{x}" y="{y}" font-size="13" text-anchor="{a}" fill="#143a52" font-weight="800">{s}</text>'
    sub = '<text x="{x}" y="{y}" font-size="10.5" text-anchor="{a}" fill="#3d5a6c" font-weight="600">{s}</text>'
    return (
        '<figure style="margin:14px 0"><svg viewBox="0 0 360 250" role="img" aria-label="おしっこの通り道の図。左右のじん臓から、尿管を通って、ぼうこうにたまり、尿道から外へ出る" '
        'style="width:100%;max-width:520px;height:auto;display:block;margin:0 auto;background:#f1f8fc;border-radius:12px">'
        '<path d="M150 62 C128 40 104 62 112 92 C118 114 140 116 150 100 C142 92 142 74 150 62 Z" fill="#c9705f"/>'
        '<path d="M210 62 C232 40 256 62 248 92 C242 114 220 116 210 100 C218 92 218 74 210 62 Z" fill="#c9705f"/>'
        '<path d="M148 88 C160 120 168 150 172 178" stroke="#e0a43a" stroke-width="5" fill="none" stroke-linecap="round"/>'
        '<path d="M212 88 C200 120 192 150 188 178" stroke="#e0a43a" stroke-width="5" fill="none" stroke-linecap="round"/>'
        '<path d="M180 166 C212 166 224 186 214 206 C206 220 154 220 146 206 C136 186 148 166 180 166 Z" fill="#ffe08a" stroke="#d99a1c" stroke-width="2.5"/>'
        '<path d="M180 217 L180 238" stroke="#d99a1c" stroke-width="5" stroke-linecap="round"/>'
        + lab.format(x=180, y=22, a="middle", s=f"じん臓（{SRC['KIDNEYS']}つ）") + sub.format(x=180, y=37, a="middle", s="血液から、おしっこを作る")
        + lab.format(x=236, y=136, a="start", s="尿管（にょうかん）") + sub.format(x=236, y=151, a="start", s="ぼうこうへ運ぶ管")
        + '<path d="M232 132 L206 132" stroke="#143a52" stroke-width="1.2"/><circle cx="204" cy="132" r="2.2" fill="#143a52"/>'
        + lab.format(x=134, y=190, a="end", s="ぼうこう") + sub.format(x=134, y=205, a="end", s="のびるふくろ。ためておく")
        + lab.format(x=196, y=240, a="start", s="尿道（にょうどう）")
        + '</svg><figcaption style="font-size:12.5px;color:var(--ink-2);text-align:center;margin-top:6px">図2：おしっこの通り道（場所がわかるようにした、かんたんな絵です。形や大きさは正確ではありません）。</figcaption></figure>')


def stage_table():
    rows = "".join(
        f"<tr><td>{n + 1}　{NAMES[n]}</td><td>{i['w']}×{i['h']}</td><td>{i['few']}マス</td><td>{LIMIT[n]}秒</td>"
        f"<td>{i['fast_n']}マス・{i['fast_t']:.2f}秒</td></tr>" for n, i in enumerate(INFO))
    return ('<div class="tbl-scroll"><table><thead><tr><th>ステージ</th><th>地図の大きさ</th><th>いちばん少ないマス</th><th>休み時間</th><th>時間がいちばん短い道</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def speed_table():
    t = K["T"]
    rows = [("🚶 あるく", f"{t[0]}秒", "どこでも安全。ぬれた床は、これで通る。"),
            ("🚶‍♂️ はやあるき", f"{t[1]}秒", f"先生の前でも止められない。ぬれた床ではすべる（{K['PEN_W']:.0f}秒とまる）。"),
            ("🏃 はしる", f"{t[2]}秒", f"いちばん速い。先生の前では止められる（{K['PEN_T']:.0f}秒とまる）。ぬれた床ではすべる（{K['PEN_W']:.0f}秒とまる）。")]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return f'<div class="tbl-scroll"><table><thead><tr><th>速さ</th><th>1マスにかかる時間</th><th>気をつけること</th></tr></thead><tbody>{body}</tbody></table></div>'


def ebc_table():
    ages = [6, 8, 10, 12]
    body = "".join(f"<tr><td>{a}さい</td><td>（{a}＋{SRC['EBC_ADD']}）×{SRC['EBC_MUL']}</td><td>{ebc(a)}mL</td></tr>" for a in ages)
    return f'<div class="tbl-scroll"><table style="min-width:300px"><thead><tr><th>年れい</th><th>式</th><th>めやすの量</th></tr></thead><tbody>{body}</tbody></table></div>'


def const_table():
    t = K["T"]
    rows = [
        ("1マス進む時間", f"あるく {t[0]}秒・はやあるき {t[1]}秒・はしる {t[2]}秒", "設定（めやす）"),
        ("先生の前を走ったとき", f"{K['PEN_T']:.0f}秒とまる", "設定（めやす）"),
        ("ぬれた床を急いだとき", f"{K['PEN_W']:.0f}秒とまる", "設定（めやす）"),
        ("休み時間の長さ", f"いちばん少ないマス数×{K['LA']}＋{K['LB']}秒（小数は切り上げ）。{'・'.join(str(x) for x in LIMIT)}秒", "設定（めやす）"),
        ("がまんメーター", "動きはじめてからの時間÷休み時間の長さ。時間といっしょに、同じ速さで上がる", "設定（めやす）"),
        ("星の数", f"着いたときのメーターが{K['S3'] * 100:.0f}%以下＝★3、{K['S2'] * 100:.0f}%以下＝★2、それより上＝★1", "設定（めやす）"),
        ("子どもがためられる量のめやす", f"（年れい＋{SRC['EBC_ADD']}）×{SRC['EBC_MUL']}mL", "日本小児泌尿器科学会の手引き"),
        ("子どもの1日のおしっこの回数", f"{SRC['VOID_LO']}〜{SRC['VOID_HI']}回がいちばん多い", "日本小児泌尿器科学会の手引き"),
        ("じん臓でこし出される量と、おしっこの量", f"1日におよそ{SRC['GEN']}L → {SRC['URINE']}L程度（{SRC['REABS']}%は体にもどる）", "日本腎臓学会"),
    ]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return f'<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>数字</th><th>出どころ</th></tr></thead><tbody>{body}</tbody></table></div>'


I5 = INFO[NS - 1]
FAQ = [
    ("走るのが、いちばん速いのではないのですか？",
     f"何もないろうかでは、走るのがいちばん速いです（1マス{K['T'][2]}秒）。でも、先生が見ている所を走ると{K['PEN_T']:.0f}秒止められ、ぬれた床を急ぐとすべって{K['PEN_W']:.0f}秒とまります。"
     "だから、先生の前は「はやあるき」、ぬれた床は「あるく」がいちばん速くなります。これは、このゲームの設定です。本物の学校のろうかは、走らずに歩きましょう。"),
    ("いちばん近い道は、どうやって見つけるのですか？",
     "「実験」で、トイレを0として、となりのマスに1、そのとなりに2…と、数字を書いていきます。スタートに書かれた数字が、トイレまでのいちばん少ないマス数です。"
     "スタートから、数字が1ずつへるほうへ進むと、いちばん少ないマスの道になります。この考え方を「幅優先探索（はばゆうせんたんさく）」といいます。"),
    ("マスがいちばん少ない道が、いちばん速い道ですか？",
     f"いつもそうとはかぎりません。ステージ{NS}では、いちばん少ない道は{I5['few']}マスですが、先生の前とぬれた床を通るので、いちばん速くても{I5['few_t']:.2f}秒かかります。"
     f"{I5['fast_n']}マスの遠回りの道は、ずっと走れるので{I5['fast_t']:.2f}秒です（どちらも、止まらずに進んだときの、このページの設定での計算）。"),
    ("がまんメーターは、本物の体と同じですか？",
     "ちがいます。がまんメーターは、時間といっしょに同じ速さで上がる、ゲームのための設定です。本物のおしっこのたまり方や、行きたくなる感じは、飲んだ量・気温・体調などで変わります。"),
    ("子どもは、どのくらいおしっこをためられますか？",
     f"日本小児泌尿器科学会の手引きには、日本人の子どもの「年齢別期待膀胱容量」として、（年れい＋{SRC['EBC_ADD']}）×{SRC['EBC_MUL']}mLという式が書かれています。"
     f"この式にあてはめると、8さいで{ebc(8)}mLです。これはめやすの式で、ひとりひとりの量を表すものではありません。"),
    ("時間切れになると、どうなりますか？",
     "「まにあわなかった… つぎは がんばろう」と出て、同じステージをやり直せます。こわい絵や、はずかしい絵は出ません。何回でもちょうせんできます。"),
    ("スマホでも遊べますか？",
     "遊べます。地図の上を指でなぞるか、下の方向ボタンをおして動かします。速さは「あるく・はやあるき・はしる」のボタンで変えます。"
     "パソコンでは、矢印キー（またはW・A・S・D）で動かし、1・2・3のキーで速さを変えられます。"),
]
REL = [("maze-ai", "🧩", "迷路をAIが解く 探索アルゴリズム対決"), ("sort-visualizer", "📊", "ソートアルゴリズム可視化"),
       ("unchi-dekikata", "🍙", "うんちはどうやってできる？ 食べものの旅"), ("suibun", "💧", "1日の水分必要量シミュレーター"),
       ("hinan-crowd", "🚪", "群衆避難シミュレーター"), ("minna-de-game", "🎮", "みんなでゲーム（1つの画面で2〜8人）")]

QUIZ = [
    ("問1　トイレのマスを0とすると、そのとなりのマスに書く数字は？",
     "<b>1</b>。となりへ1マス進むごとに、数字が1ずつ大きくなります。"),
    ("問2　スタートのマスに「14」と書かれていたら、トイレまで、いちばん少なくて何マス？",
     "<b>14マス</b>。数字は「トイレまで、あと何マスか」を表しています。"),
    ("問3　このゲームで、先生の前をいちばん速く通れるのは、どの速さ？",
     f"<b>はやあるき</b>。走ると{K['PEN_T']:.0f}秒止められるので、かえっておそくなります（このページの設定）。"),
    ("問4　おしっこを作っている所は？ ためておく所は？",
     "作っているのは<b>じん臓</b>、ためておくのは<b>ぼうこう</b>です。"),
]

ARTICLE = f"""
<h2>答え：走るだけでは、まにあわない。道と速さをえらぼう</h2>
<p>このゲームのこつは、2つです。</p>
<ol>
<li><b>道をえらぶ</b>：行き止まりや、友だちの列でふさがった道に入らない。いちばん近い道は、「実験」で出る<b>「あと何マス」の数字</b>で見つかります。</li>
<li><b>速さをえらぶ</b>：ふつうのろうかは「はしる」がいちばん速い。でも、先生の前は「はやあるき」、ぬれた床は「あるく」がいちばん速くなります。</li>
</ol>
<p>本物のろうかは、走らずに歩きましょう。人とぶつかると、あぶないからです。そして、いちばんのこつは、ゲームでも本物でも同じです。<b>休み時間になったら、早めにトイレに行く</b>ことです。</p>

<h2>あそび方</h2>
<ol>
<li>「▶ スタート」をおします。動きはじめると、<b>がまんメーター</b>が少しずつ上がります。</li>
<li>地図の上を<b>指でなぞる</b>か、<b>方向ボタン</b>（パソコンは矢印キー）で、子どもを動かします。</li>
<li><b>速さのボタン</b>（あるく・はやあるき・はしる）で、速さを変えます。パソコンは1・2・3のキーでも変えられます。</li>
<li>メーターが100%になる前に、トイレのマスに着けばクリアです。早く着くほど、星がふえます。</li>
<li>むずかしいときは、「🔢 実験」にして、数字が広がるようすを見てから、もう一度ちょうせんしましょう。</li>
</ol>
{speed_table()}
<p>地図の印は、次のとおりです。<b>黄色いしまの所</b>は先生が見ている所、<b>水色の水たまり</b>はそうじ中のぬれた床、<b>子どもがならんでいる所</b>は友だちの列で、通れません。</p>

<h2>最短の道の見つけ方：「あと何マス」を数える</h2>
<p>迷路で、いちばん近い道を見つける方法があります。ゴールから順番に、数字を書いていく方法です。</p>
<ol>
<li>トイレのマスに<b>0</b>と書く。</li>
<li>0のとなりの、通れるマスぜんぶに<b>1</b>と書く。</li>
<li>1のとなりで、まだ数字のないマスぜんぶに<b>2</b>と書く。</li>
<li>これを、書けるマスがなくなるまでくり返す。</li>
</ol>
{bfs_svg()}
<p>書きおわると、どのマスの数字も「トイレまで、いちばん少なくて、あと何マスか」を表しています。スタートから、<b>数字が1ずつへるほうへ</b>進めば、かならず、いちばん少ないマスでトイレに着きます。行き止まりのおくは、数字が大きくなるので、入ってはいけないことがすぐにわかります。</p>
<p>近い所から順番に、波が広がるように調べていくこの方法を、<b>幅優先探索（はばゆうせんたんさく）</b>といいます。地図アプリの道さがしや、ゲームのキャラクターの動きを考えるときの、もとになる考え方です。</p>
<p>「実験」では、地図のマスをタップして、つくえをおくことができます。道をふさぐと、数字がどう変わるか、ためしてみましょう。</p>

<h2>マスが少ない道が、いちばん速いとはかぎらない</h2>
<p>「あと何マス」の数字は、マスの数だけを数えています。でも、このゲームでは、場所によって、1マスにかかる時間がちがいます。ふつうのろうかは走って{K['T'][2]}秒、先生の前ははやあるきで{K['T'][1]}秒、ぬれた床は歩いて{K['T'][0]}秒です。</p>
<p>ステージ{NS}で、くらべてみましょう。</p>
<ul>
<li><b>マスがいちばん少ない道</b>：{I5['few']}マス。先生の前とぬれた床を通るので、いちばん速くても<b>{I5['few_t']:.2f}秒</b>。</li>
<li><b>時間がいちばん短い道</b>：{I5['fast_n']}マス。遠回りだけれど、ずっと走れるので<b>{I5['fast_t']:.2f}秒</b>。</li>
</ul>
<p>マスの数ではなく、かかる時間を足していって、いちばん小さくなる道をさがす方法もあります。{SRC['Y_DIJ']}年にダイクストラさんが論文で発表した方法がよく知られていて、「ダイクストラ法」とよばれています。「実験」の「⏱ 時間がいちばん短い道」は、この考え方で計算しています。</p>
{stage_table()}
<p>「時間がいちばん短い道」の秒数は、いちども止まらずに、場所ごとにいちばんよい速さで進んだときの計算です。休み時間の長さや速さは、このページの設定（めやす）です。</p>

<h2>おしっこは、どこでできて、どこにたまる？</h2>
<p>結論から言うと、おしっこは<b>じん臓</b>で作られ、<b>ぼうこう</b>にたまります。</p>
{body_svg()}
<ul>
<li><b>じん臓</b>：ふつう{SRC['KIDNEYS']}つあります。血液の中のいらないものや塩分をこし取って、おしっことして体の外に出すはたらきをしています。1つのじん臓には、「糸球体（しきゅうたい）」という小さなこし器が、約{SRC['GLOM']}万こあります。</li>
<li><b>尿管</b>：じん臓とぼうこうをつなぐ管です。おしっこは、じん臓でたえず作られていて、尿管を通って、ゆっくりぼうこうに流れこみます。</li>
<li><b>ぼうこう</b>：おしっこをためておく、筋肉でできたふくろです。とてものびやすく、たまるにつれて、ふくらみます。</li>
</ul>
<p>日本腎臓学会の説明では、じん臓でこし出される液（原尿）は、健康な人で1日におよそ{SRC['GEN']}Lにもなります。でも、じっさいのおしっこは{SRC['URINE']}L程度です。{SRC['REABS']}%は、体にもどされているのです。じん臓は、体に必要な水分を、しっかりとりもどしています。</p>

<h3>「行きたい」と感じるしくみ</h3>
<p>ぼうこうがふくらむと、ぼうこうのかべが引きのばされます。それを、わたしたちは「トイレに行きたい」という感じ（尿意：にょうい）として受け取ります。行きたいと感じても、すぐに出てしまわないのは、脳が、ぼうこうに「まだちぢまないで」と指令を出しているからです。トイレに入って、じゅんびができると、その指令がとかれて、ぼうこうがちぢみ、おしっこが出ます（日本小児泌尿器科学会の手引きの説明）。</p>

<h3>子どもは、どのくらいためられる？</h3>
<p>日本小児泌尿器科学会の手引きには、日本人の子どもがためられる量のめやす（年齢別期待膀胱容量）として、次の式が書かれています。</p>
<p style="text-align:center;font-weight:800;font-size:17px">（年れい＋{SRC['EBC_ADD']}）×{SRC['EBC_MUL']}mL</p>
{ebc_table()}
<p>表の数字は、式にあてはめて、このページで計算したものです。200mL入るコップなら、1ぱいから2はい弱くらいです。これは、お医者さんが使う「めやすの式」で、ひとりひとりの量を表すものではありません。</p>
<p>同じ手引きには、自分でトイレに行けるようになった子どもの、1日のおしっこの回数は、{SRC['VOID_LO']}〜{SRC['VOID_HI']}回がいちばん多い、とも書かれています。回数は、飲んだ量や気温、その日のすごし方でも変わります。</p>

<h3>がまんしすぎないで、早めに行こう</h3>
<p>授業中にがまんして、休み時間の終わりごろにあわてて走ると、このゲームのように、たいへんです。休み時間になったら、早めにトイレに行きましょう。授業中でも、行きたくなったら、先生に言ってだいじょうぶです。</p>
<p>手引きの保護者向けの説明には、もじもじしながらトイレを先送りする習慣をつづけていると、いざ出そうとしたときに、出しきれずに終わってしまうことがある、という説がしょうかいされています（おしっこのトラブルがある子どもについての説明の中に書かれています）。</p>
<p>このページは、体のしくみをしょうかいするもので、病気の説明や、治し方の助言ではありません。トイレのことで気になることや、こまっていることがあるときは、おうちの人や学校の先生、お医者さんに相談してください。</p>

<h2>使った数字</h2>
{const_table()}

<h2>たしかめクイズ</h2>
<div class="sm-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このゲームで単純にしていること（めやす）</h2>
<ul>
<li>ろうかを、上から見たマス目にしています。動けるのは、上下左右のとなりのマスだけです。</li>
<li>がまんメーターは、時間といっしょに同じ速さで上がります。本物の体の感じ方とは、ちがいます。</li>
<li>先生は、決まった場所（黄色いしまの所）だけを、ずっと見ています。そこを「はしる」で通ると、かならず止められます。</li>
<li>友だちの列は、動きません。ぬれた床は、かわきません。</li>
<li>速さは3つだけで、どの子も同じ速さです。本物の歩く速さ・走る速さは、人によってちがいます。</li>
<li>学校の形・先生・友だちは、このゲームのために作ったもので、じっさいの学校や人ではありません。</li>
</ul>

<h2>まとめ：道は数字で見つかる。トイレは早めに</h2>
<p>迷路のいちばん近い道は、ゴールから「あと何マス」の数字を広げていけば、見つかります。そして、マスが少ない道が、いつもいちばん速いとはかぎりません。場所ごとに、いちばんよい速さをえらぶことが大切です。おしっこは、じん臓で作られて、ぼうこうにたまります。がまんしすぎないで、休み時間になったら、早めにトイレに行きましょう。そうすれば、ろうかを走らなくても、まにあいます。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "日本小児泌尿器科学会「幼小児の昼間尿失禁の診療とケアの手引き」 " + a("https://jspu.jp/download/guideline/tebiki2019-6.pdf") +
    f" （排尿自立後の小児の1日の排尿回数は{SRC['VOID_LO']}～{SRC['VOID_HI']}回が最頻値。日本人小児の年齢別期待膀胱容量は（年齢＋{SRC['EBC_ADD']}）×{SRC['EBC_MUL']}mL。"
    "保護者向けの説明資料に、膀胱はのびやすいふくろで、ふくらむと尿意として感じること、尿意を感じてもがまんできるのは脳からの指令によること、"
    "トイレを先送りする習慣をつづけると排尿が途中で終わってしまうことを原因とする一説があること、が書かれている）",
    "日本小児泌尿器科学会「小児の排尿機能発達・尿失禁症」 " + a("https://jspu.jp/ippan_013.html") +
    f" （排尿回数は、新生児では1日約{SRC['NB']}回、2～3歳になると1日{SRC['TOD_LO']}～{SRC['TOD_HI']}回程度になる。排尿のはたらきの発達には個人差がある）",
    "日本腎臓学会「一般のみなさまへ　1.腎臓の構造と働き」 " + a("https://jsn.or.jp/general/kidneydisease/symptoms01.php") +
    f" （腎臓は、血液中の老廃物や塩分をろ過して、尿として体の外に出す。1つの腎臓に約{SRC['GLOM']}万個の糸球体がある。原尿は健常な方で1日におよそ{SRC['GEN']}L、じっさいの尿は{SRC['URINE']}L程度で、{SRC['REABS']}%は再吸収される）",
    "MSDマニュアル家庭版「尿路の概要」 " + a("https://www.msdmanuals.com/ja-jp/home/05-%E8%85%8E%E8%87%93%E3%81%A8%E5%B0%BF%E8%B7%AF%E3%81%AE%E7%97%85%E6%B0%97/%E8%85%8E%E8%87%93%E3%81%A8%E5%B0%BF%E8%B7%AF%E3%81%AE%E7%94%9F%E7%89%A9%E5%AD%A6/%E5%B0%BF%E8%B7%AF%E3%81%AE%E6%A6%82%E8%A6%81") +
    f" （人体には通常、{SRC['KIDNEYS']}つの腎臓がある。尿は腎臓でたえず作られ、尿管を通ってゆるやかに膀胱に流れこむ。膀胱は、尿をためておくことのできる、筋肉でできた袋状の臓器）",
    "Dijkstra, E. W. (1959). A note on two problems in connexion with graphs. Numerische Mathematik, 1, 269–271. " + a("https://doi.org/10.1007/BF01386390") +
    " （道ごとの長さがちがうときに、いちばん短い道を求める方法を発表した論文）",
    f"1マス進む時間（あるく{K['T'][0]}秒・はやあるき{K['T'][1]}秒・はしる{K['T'][2]}秒）、先生に止められる時間（{K['PEN_T']:.0f}秒）、すべってとまる時間（{K['PEN_W']:.0f}秒）、"
    f"休み時間の長さ（{'・'.join(str(x) for x in LIMIT)}秒）、がまんメーターの上がり方、星の分かれ目（{K['S3'] * 100:.0f}%・{K['S2'] * 100:.0f}%）、地図の形は、このページで決めた設定（めやす）です。"
    "表の「いちばん少ないマス」「時間がいちばん短い道」は、この設定で、このページが計算した数字です。",
]

STAGE = r"""
<style>
.panel h2.sm-h{margin:24px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.sm-h:first-child{margin-top:0}
.sm-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#e6f4fa;border:1.5px solid #9fd0e6;border-radius:12px;padding:9px 13px;margin:12px 0 0;font-size:13.5px;line-height:1.6}
.sm-req b{color:#0b5f85;font-size:12.5px;white-space:nowrap}
.sm-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px;overflow-wrap:anywhere}
.sm-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.sm-note{font-size:13.5px;color:var(--ink);background:#e6f4fa;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7;overflow-wrap:anywhere}
.ti-tabs{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-bottom:8px}
.ti-tabs button,.ti-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 12px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink);min-height:42px}
.ti-tabs button.on,.ti-chips button.on{background:#e6f4fa;border-color:#2f86b5;color:#0b4f70}
.ti-chips{display:grid;grid-template-columns:auto repeat(5,minmax(0,1fr));gap:6px;margin:8px 0;align-items:center}
.ti-chips button{padding:5px 2px;min-width:0;line-height:1.2}
.ti-chips button small{display:block;font-size:10.5px;color:#d98a00;letter-spacing:.05em;min-height:1.2em}
.ti-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px}
.ti-hud{display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px;margin:8px 0;font-weight:800;font-size:13px}
.ti-hud[hidden]{display:none}
.ti-hud span{white-space:nowrap}
.ti-bar{flex:1 1 100%;min-width:40px;height:18px;border-radius:999px;background:#e8eef2;overflow:hidden;border:1px solid var(--line)}
.ti-bar i{display:block;height:100%;width:0;background:#37b24d;border-radius:999px}
.ti-hud #tiPct{font-variant-numeric:tabular-nums;font-size:16px;margin-left:4px}
.ti-time{white-space:nowrap;font-size:12.5px;color:var(--ink-2);margin-left:auto}
.ti-time b{font-size:15px;color:var(--ink);font-variant-numeric:tabular-nums}
#tiWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #4f8479;background:#6fa79b}
#tiMain{display:block;margin:0 auto;touch-action:none;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;outline-offset:-3px}
.ti-ov{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;background:rgba(255,255,255,.9);text-align:center;padding:10px 12px}
.ti-ov[hidden]{display:none}
.ti-ov h3{margin:0;font-size:19px;line-height:1.4;color:var(--ink)}
.ti-ov p{margin:0;font-size:13px;line-height:1.6;color:var(--ink);font-weight:700;max-width:30em;overflow-wrap:anywhere}
.ti-ov div{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin-top:4px}
.ti-ov .btn{width:auto;padding:10px 18px;min-height:44px}
.ti-ov .btn[hidden]{display:none}
.ti-legend{display:flex;flex-wrap:wrap;gap:4px 12px;font-size:12px;color:var(--ink-2);margin:8px 0;font-weight:700}
.ti-legend i{display:inline-block;width:14px;height:14px;border-radius:4px;vertical-align:-2px;margin-right:4px;border:1px solid rgba(0,0,0,.15)}
.ti-pad{display:flex;gap:12px;align-items:center;justify-content:center;margin-top:10px}
.ti-pad[hidden],.ti-labbox[hidden]{display:none}
.ti-dpad{display:grid;grid-template-columns:repeat(3,52px);grid-template-rows:repeat(3,48px);gap:4px;flex:0 0 auto;touch-action:none}
.ti-dpad button{border:1.5px solid #9fb8c6;background:#fff;border-radius:12px;font-size:20px;font-weight:800;cursor:pointer;color:#0b4f70;touch-action:none;-webkit-user-select:none;user-select:none}
.ti-dpad button:active,.ti-dpad button.on{background:#d4ecf7}
.ti-spd{display:flex;flex-direction:column;gap:6px;flex:1 1 auto;min-width:0;max-width:240px}
.ti-spd button{border:1.5px solid var(--line);background:#fff;border-radius:12px;padding:6px 10px;font:inherit;font-size:13.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:44px;text-align:left}
.ti-spd button small{display:block;font-weight:700;color:var(--ink-2);font-size:11px;white-space:nowrap}
.ti-spd button.on{background:#fff3d6;border-color:#f08c00;color:#8a4b00}
.ti-labbox .sm-ctrl{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
.ti-labbox .btn{width:auto;padding:10px 13px;min-height:44px;font-size:13.5px}
.ti-labbox .btn:disabled{opacity:.45;cursor:default}
.ti-rec{overflow-x:auto;margin-top:4px}
.ti-rec table{width:100%;border-collapse:collapse;font-size:13px;min-width:300px}
.ti-rec th,.ti-rec td{border:1px solid var(--line);padding:7px 8px;text-align:left}
.ti-rec th{background:#e6f4fa;font-size:12px}
.ti-rec td.n{font-variant-numeric:tabular-nums;font-weight:800;white-space:nowrap}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:480px}
.article h3{font-size:16px;margin:18px 0 6px}
.sm-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.sm-quiz summary{cursor:pointer;font-weight:700}
.sm-quiz p{margin:8px 0 2px}
@media (max-width:640px){.ti-ov h3{font-size:16.5px}.ti-ov p{font-size:12px;line-height:1.5}.ti-ov .btn{padding:8px 14px;min-height:40px;font-size:13.5px}.ti-hud{font-size:12px;gap:6px}.ti-tabs button{font-size:12.5px;padding:8px 6px}.ti-dpad{grid-template-columns:repeat(3,48px)}#tiWrap{margin-left:-12px;margin-right:-12px}.ti-lab{font-size:11.5px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="sm-h">① トイレへ いそげ！</h2>
    <div class="ti-tabs" role="group" aria-label="モード">
      <button type="button" id="tabGame" class="on" aria-pressed="true">🏃 ゲーム</button>
      <button type="button" id="tabLab" aria-pressed="false">🔢 実験：数字を広げる</button>
    </div>
    <div class="ti-chips" id="tiStages" role="group" aria-label="ステージ"><span class="ti-lab">ステージ</span></div>
    <div class="ti-hud" id="tiHud">
      <span><i id="tiFace" style="font-style:normal">🙂</i> がまんメーター <b id="tiPct">0%</b></span>
      <span class="ti-time">のこり <b id="tiLeft">—</b>秒</span>
      <div class="ti-bar" role="progressbar" aria-label="がまんメーター" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0" id="tiBarBox"><i id="tiBar"></i></div>
    </div>
    <div id="tiWrap">
      <canvas id="tiMain" tabindex="0" aria-label="上から見た学校のろうかの地図。子どもを動かして、トイレまで行きます"></canvas>
      <div class="ti-ov" id="tiOv">
        <h3 id="tiOvT"></h3>
        <p id="tiOvP"></p>
        <div><button type="button" class="btn btn-primary" id="tiGo">▶ スタート</button><button type="button" class="btn btn-ghost" id="tiRetry" hidden>もういちど</button></div>
      </div>
    </div>
    <p class="ti-legend"><span><i style="background:#cfeeff"></i>トイレ</span><span><i style="background:repeating-linear-gradient(45deg,#ffd43b 0 3px,#fff3bf 3px 6px)"></i>先生が見ている（走ると止められる）</span><span><i style="background:#74c0fc"></i>ぬれた床（あるいて通る）</span><span><i style="background:#ffb4a2"></i>友だちの列（通れない）</span></p>
    <div class="ti-pad" id="tiPad">
      <div class="ti-dpad" role="group" aria-label="方向ボタン">
        <span></span><button type="button" data-d="U" aria-label="上へ">▲</button><span></span>
        <button type="button" data-d="L" aria-label="左へ">◀</button><span></span><button type="button" data-d="R" aria-label="右へ">▶</button>
        <span></span><button type="button" data-d="D" aria-label="下へ">▼</button><span></span>
      </div>
      <div class="ti-spd" role="group" aria-label="速さ">
        <button type="button" data-sp="1" aria-pressed="false">🚶 あるく<small>__T1__秒／マス</small></button>
        <button type="button" data-sp="2" class="on" aria-pressed="true">💨 はやあるき<small>__T2__秒／マス</small></button>
        <button type="button" data-sp="3" aria-pressed="false">🏃 はしる<small>__T3__秒／マス</small></button>
      </div>
    </div>
    <div class="ti-labbox" id="tiLab" hidden>
      <div class="sm-ctrl">
        <button class="btn btn-primary" id="lbPlay" type="button">▶ 数字を広げる</button>
        <button class="btn btn-ghost" id="lbStep" type="button">⏭ 1つ進める</button>
        <button class="btn btn-ghost" id="lbFew" type="button">👣 マスがいちばん少ない道</button>
        <button class="btn btn-ghost" id="lbFast" type="button">⏱ 時間がいちばん短い道</button>
        <button class="btn btn-ghost" id="lbReset" type="button">↺ はじめから</button>
      </div>
      <p class="sm-hint">👆 ろうかのマスを<b>タップ</b>すると、つくえをおけます（もう一度タップで、どかす）。道をふさいで、数字がどう変わるか、ためしてみましょう。</p>
    </div>
    <p class="sm-note" id="tiMsg" aria-live="polite">「▶ スタート」をおして、はじめましょう。</p>
    <p class="sm-hint" id="tiHint">👆 地図の上を<b>指でなぞる</b>か、<b>方向ボタン</b>で動きます（地図の上では、ページは動きません）。パソコンは<b>矢印キー</b>と<b>1・2・3</b>のキー。速さ・秒数は、このページの<b>設定（めやす）</b>です。</p>

    <h2 class="sm-h">② きろく</h2>
    <div class="ti-rec"><table><thead><tr><th>ステージ</th><th>星</th><th>かかった時間</th><th>歩いたマス</th><th>注意・すべった</th></tr></thead><tbody id="tiRec"></tbody></table></div>
    <p class="sm-hint">ステージごとに、いちばん速かったきろくを出します。星の数は、トイレに着いたときのがまんメーターで決まります（__S3__%以下＝★3、__S2__%以下＝★2。このページの設定）。ページをとじると、きろくは消えます。</p>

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
  const TAU = Math.PI * 2;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  const RM = !!(MQ && MQ.matches);
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  const DIRS = { U: [0, -1], D: [0, 1], L: [-1, 0], R: [1, 0] }, DK = ['U', 'D', 'L', 'R'];
  const SPN = ['', 'あるく', 'はやあるき', 'はしる'];
  const r2 = v => Math.round(v * 100) / 100;

  // ---------- 地図と計算（絵とは切りはなしてある） ----------
  const ST = K.MAPS.map((g, i) => {
    const h = g.length, w = g[0].length, P = []; let s = null, t = null;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const c = g[y][x]; if (c === 'S') s = { x, y }; else if (c === 'T') t = { x, y }; else if (c === 'P') P.push({ x, y }); }
    return { i, w, h, g, s, t, P, limit: K.LIMIT[i], name: K.NAMES[i] };
  });
  const NS = ST.length;
  const tile = (st, x, y) => (x < 0 || y < 0 || x >= st.w || y >= st.h) ? '#' : st.g[y][x];
  const solid = c => c === '#' || c === 'F' || c === 'P';
  const blocked = (st, x, y, ex) => solid(tile(st, x, y)) || !!(ex && ex.has(x + y * st.w));
  const safeSp = c => c === '~' ? 1 : c === '!' ? 2 : 3;
  const safeCost = c => K.T[safeSp(c) - 1];
  function stepCost(c, sp) {
    const t = K.T[sp - 1];
    if (c === '!' && sp === 3) return { t, pen: K.PEN_T, ev: 'scold' };
    if (c === '~' && sp >= 2) return { t, pen: K.PEN_W, ev: 'slip' };
    return { t, pen: 0, ev: '' };
  }
  // トイレから「あと何マス」を数える（幅優先探索）
  function bfs(st, ex) {
    const d = new Int16Array(st.w * st.h).fill(-1), q = [st.t.x + st.t.y * st.w]; d[q[0]] = 0; let max = 0;
    for (let h = 0; h < q.length; h++) {
      const p = q[h], x = p % st.w, y = (p / st.w) | 0;
      for (const k of DK) { const nx = x + DIRS[k][0], ny = y + DIRS[k][1], n = nx + ny * st.w; if (blocked(st, nx, ny, ex) || d[n] >= 0) continue; d[n] = d[p] + 1; if (d[n] > max) max = d[n]; q.push(n); }
    }
    return { d, max, order: q };
  }
  function mkPath(st, cells) {   // マスのならび → 動かし方の文字（数字＝速さ、UDLR＝向き）
    let s = '', sp = 0, time = 0;
    for (let i = 1; i < cells.length; i++) {
      const a = cells[i - 1], b = cells[i], dx = b % st.w - a % st.w, dy = ((b / st.w) | 0) - ((a / st.w) | 0), c = tile(st, b % st.w, (b / st.w) | 0), need = safeSp(c);
      if (need !== sp) { sp = need; s += sp; } s += dx === 1 ? 'R' : dx === -1 ? 'L' : dy === 1 ? 'D' : 'U'; time += K.T[sp - 1];
    }
    return { steps: cells.length - 1, time: r2(time), path: s, cells };
  }
  // マスがいちばん少ない道（その中で、時間がいちばん短いもの）
  function fewest(st, ex) {
    const B = bfs(st, ex), d = B.d, s = st.s.x + st.s.y * st.w; if (d[s] < 0) return null;
    const bt = new Float64Array(st.w * st.h).fill(1e9), nx = new Int32Array(st.w * st.h).fill(-1); bt[B.order[0]] = 0;
    for (const p of B.order) {
      if (d[p] === 0) continue; const x = p % st.w, y = (p / st.w) | 0;
      for (const k of DK) { const qx = x + DIRS[k][0], qy = y + DIRS[k][1], q = qx + qy * st.w; if (qx < 0 || qy < 0 || qx >= st.w || qy >= st.h || d[q] !== d[p] - 1) continue; const v = bt[q] + safeCost(tile(st, qx, qy)); if (v < bt[p] - 1e-9) { bt[p] = v; nx[p] = q; } }
    }
    const cells = [s]; while (d[cells[cells.length - 1]] > 0) cells.push(nx[cells[cells.length - 1]]);
    return mkPath(st, cells);
  }
  // 時間がいちばん短い道（かかる時間を足していく＝ダイクストラ法）
  function fastest(st, ex) {
    const n = st.w * st.h, D = new Float64Array(n).fill(1e9), N = new Int32Array(n).fill(1e9), prev = new Int32Array(n).fill(-1), done = new Uint8Array(n), s = st.s.x + st.s.y * st.w, t = st.t.x + st.t.y * st.w;
    D[s] = 0; N[s] = 0;
    for (;;) {
      let p = -1; for (let i = 0; i < n; i++) if (!done[i] && D[i] < 1e8 && (p < 0 || D[i] < D[p] - 1e-9 || (Math.abs(D[i] - D[p]) <= 1e-9 && N[i] < N[p]))) p = i;
      if (p < 0) return null; if (p === t) break; done[p] = 1; const x = p % st.w, y = (p / st.w) | 0;
      for (const k of DK) { const qx = x + DIRS[k][0], qy = y + DIRS[k][1], q = qx + qy * st.w; if (blocked(st, qx, qy, ex) || done[q]) continue; const v = D[p] + safeCost(tile(st, qx, qy)); if (v < D[q] - 1e-9 || (Math.abs(v - D[q]) <= 1e-9 && N[p] + 1 < N[q])) { D[q] = v; N[q] = N[p] + 1; prev[q] = p; } }
    }
    const cells = []; for (let p = t; p >= 0; p = prev[p]) cells.unshift(p);
    return mkPath(st, cells);
  }
  const starsOf = m => m <= K.S3 ? 3 : m <= K.S2 ? 2 : 1;
  const starTxt = n => '★★★'.slice(0, n) + '☆☆☆'.slice(0, 3 - n);
  // 動かし方の文字を、計算だけで進める（テスト・こたえ合わせ用）
  function simulate(i, moves) {
    const st = ST[i]; let x = st.s.x, y = st.s.y, sp = 2, t = 0, steps = 0, scold = 0, slip = 0, bump = 0, reached = false;
    const seq = (Array.isArray(moves) ? moves.join('') : String(moves || '')).toUpperCase();
    for (const ch of seq) {
      if (ch >= '1' && ch <= '3') { sp = +ch; continue; } const dv = DIRS[ch]; if (!dv || reached) continue;
      const c = tile(st, x + dv[0], y + dv[1]); if (solid(c)) { bump++; continue; }
      const r = stepCost(c, sp); x += dv[0]; y += dv[1]; t += r.t + r.pen; steps++; if (r.ev === 'scold') scold++; if (r.ev === 'slip') slip++; if (c === 'T') reached = true;
    }
    t = r2(t); const ok = reached && t < st.limit, m = t / st.limit;
    return { stage: i + 1, ok, reached, time: t, limit: st.limit, meter: Math.round(Math.min(m, 1) * 1000) / 10, steps, scold, slip, bump, stars: ok ? starsOf(m) : 0, x, y };
  }

  // ---------- ゲームの状態 ----------
  const G = { i: 0, phase: 'ready', started: false, t: 0, x: 0, y: 0, mv: null, frz: 0, frzKind: '', sp: 2, face: 'D', steps: 0, scold: 0, slip: 0, held: [], once: '', drag: null, clock: 0, walk: 0, endT: 0, last: null, carry: 0, ovAt: -1 };
  const REC = new Array(NS).fill(null);
  let mode = 'game';
  const L = { ex: new Set(), B: null, k: -1, rev: [], run: false, acc: 0, path: null, kind: '', pp: 0, few: null, fast: null };
  const fx = [], bub = [];
  const msg = s => { $('tiMsg').textContent = s; };

  function resetStage(i) {
    const st = ST[i]; G.i = i; G.phase = 'ready'; G.started = false; G.t = 0; G.x = st.s.x; G.y = st.s.y; G.mv = null; G.frz = 0; G.frzKind = ''; G.face = 'D'; G.steps = 0; G.scold = 0; G.slip = 0; G.once = ''; G.drag = null; G.held.length = 0; G.carry = 0; G.ovAt = -1; fx.length = 0; bub.length = 0;
    size(); labReset(); showOv(); hud(true); chips();
  }
  function showOv() {
    const st = ST[G.i], ov = $('tiOv'), go = $('tiGo'), re = $('tiRetry');
    if (mode !== 'game' || G.phase === 'play' || G.ovAt > G.clock) { ov.hidden = true; return; }
    ov.hidden = false;
    if (G.phase === 'ready') {
      $('tiOvT').textContent = 'ステージ' + (G.i + 1) + '：' + st.name;
      $('tiOvP').textContent = '休み時間は ' + st.limit + '秒（設定）。がまんメーターが いっぱいになる前に、トイレへ！';
      go.textContent = '▶ スタート'; go.dataset.a = 'start'; re.hidden = true;
    } else if (G.phase === 'clear') {
      const r = G.last;
      $('tiOvT').textContent = '✨ まにあった！ ' + starTxt(r.stars);
      $('tiOvP').textContent = r.time.toFixed(1) + '秒・メーター' + r.meter.toFixed(0) + '%・' + r.steps + 'マス' + (r.scold ? '・注意' + r.scold + '回' : '') + (r.slip ? '・すべった' + r.slip + '回' : '') + '。' + (r.stars === 3 ? 'すごい！' : 'もっと早く着くと、星がふえます。');
      if (G.i < NS - 1) { go.textContent = 'つぎのステージ →'; go.dataset.a = 'next'; } else { go.textContent = 'ステージ1から'; go.dataset.a = 'first'; }
      re.hidden = false;
    } else {
      $('tiOvT').textContent = 'まにあわなかった… つぎは がんばろう';
      $('tiOvP').textContent = G.scold ? 'ヒント：先生の前（黄色いしま）は、「はやあるき」で通ろう。' : G.slip ? 'ヒント：ぬれた床（水色）は、「あるく」で通ろう。' : 'ヒント：「🔢 実験」で、近い道をさがしてみよう。行き止まりに入らないのがこつ。';
      go.textContent = 'もういちど'; go.dataset.a = 'start'; re.hidden = true;
    }
  }
  function startPlay() {
    const st = ST[G.i]; if (G.phase !== 'ready') { const keep = G.sp; resetStage(G.i); G.sp = keep; }
    G.phase = 'play'; showOv(); msg('がまんメーターは、動きはじめてから上がります。トイレ（水色のマス）へ いそごう！');
    try { cv.focus({ preventScroll: true }); } catch (e) {}
  }
  function finish(ok) {
    const st = ST[G.i], t = r2(G.t), m = t / st.limit;
    G.phase = ok ? 'clear' : 'over'; G.mv = null; G.frz = 0; G.endT = G.clock; G.ovAt = RM ? -1 : G.clock + (ok ? 1.3 : 0.9); G.held.length = 0; G.drag = null; G.once = '';
    G.last = { stage: G.i + 1, ok, time: t, meter: Math.round(Math.min(m, 1) * 1000) / 10, steps: G.steps, scold: G.scold, slip: G.slip, stars: ok ? starsOf(m) : 0 };
    if (ok) {
      if (!REC[G.i] || t < REC[G.i].time) REC[G.i] = G.last;
      const cx = (st.t.x + 0.5) * cs, cy = (st.t.y + 0.5) * cs, n = RM ? 10 : 46;
      for (let k = 0; k < n; k++) { const a = Math.random() * TAU, v = cs * (1.5 + Math.random() * 4); fx.push({ k: k % 3 ? 'star' : 'conf', x: cx, y: cy, vx: Math.cos(a) * v, vy: Math.sin(a) * v - cs * 2, g: cs * 6, life: 0, max: 0.9 + Math.random() * 0.8, col: ['#ffd43b', '#ff8787', '#74c0fc', '#8ce99a', '#fff'][k % 5], rot: Math.random() * TAU, s: 0.6 + Math.random() * 0.8 }); }
      say(st.t.x, st.t.y, 'まにあった！', 2.2);
      msg('ステージ' + (G.i + 1) + ' クリア！ ' + starTxt(G.last.stars) + '（' + t.toFixed(1) + '秒・メーター' + G.last.meter.toFixed(0) + '%）');
    } else { say(G.x, G.y, 'つぎは がんばる…', 2.4); msg('まにあわなかった… つぎは がんばろう。何回でも、ちょうせんできます。'); }
    showOv(); hud(true); chips(); recTable();
  }
  function say(x, y, text, life) { for (let i = bub.length - 1; i >= 0; i--) if (bub[i].x === x && bub[i].y === y) bub.splice(i, 1); bub.push({ x, y, text, life: 0, max: life || 1.6 }); }

  function wanted() {
    const out = [];
    if (G.drag) { const dx = G.drag.dx, dy = G.drag.dy, ax = Math.abs(dx), ay = Math.abs(dy); if (Math.hypot(dx, dy) >= K.DRAG_MIN) { const hx = dx > 0 ? 'R' : 'L', vy = dy > 0 ? 'D' : 'U'; if (ax >= ay) { out.push(hx); if (ay > 8) out.push(vy); } else { out.push(vy); if (ax > 8) out.push(hx); } } }
    for (let i = G.held.length - 1; i >= 0; i--) if (!out.includes(G.held[i])) out.push(G.held[i]);
    if (G.once && !out.includes(G.once)) out.push(G.once);
    return out;
  }
  function tryMove() {
    const st = ST[G.i], w = wanted(); if (!w.length) return false;
    for (const k of w) {
      const dv = DIRS[k], c = tile(st, G.x + dv[0], G.y + dv[1]); G.face = k; if (solid(c)) continue;
      G.mv = { fx: G.x, fy: G.y, tx: G.x + dv[0], ty: G.y + dv[1], p: Math.min(0.9, G.carry / K.T[G.sp - 1]), dur: K.T[G.sp - 1], r: stepCost(c, G.sp), c, sp: G.sp }; G.started = true; G.once = ''; return true;
    }
    G.once = ''; return false;
  }
  function arrive() {
    const st = ST[G.i], m = G.mv; G.x = m.tx; G.y = m.ty; G.carry = Math.max(0, (m.p - 1) * m.dur); G.mv = null; G.steps++;
    if (m.sp === 3 && !RM) fx.push({ k: 'dust', x: (m.fx + 0.5) * cs, y: (m.fy + 0.62) * cs, vx: 0, vy: -cs * 0.3, g: 0, life: 0, max: 0.4, col: '#b9a47a', rot: 0, s: 1 });
    if (m.r.ev === 'scold') {
      G.scold++; G.frz = m.r.pen - G.carry; G.carry = 0; G.frzKind = 'scold';
      let tp = st.P[0]; for (const p of st.P) if (!tp || Math.hypot(p.x - G.x, p.y - G.y) < Math.hypot(tp.x - G.x, tp.y - G.y)) tp = p;
      if (tp) say(tp.x, tp.y, 'ろうかは あるきましょう！', K.PEN_T); say(G.x, G.y, 'ごめんなさい…', K.PEN_T * 0.8);
      msg('先生に注意されました（' + K.PEN_T.toFixed(0) + '秒とまる・設定）。黄色いしまの所は、「はやあるき」で通ろう。');
    } else if (m.r.ev === 'slip') {
      G.slip++; G.frz = m.r.pen - G.carry; G.carry = 0; G.frzKind = 'slip'; say(G.x, G.y, 'つるっ！', K.PEN_W * 0.8);
      for (let k = 0; k < (RM ? 2 : 6); k++) { const a = Math.random() * TAU; fx.push({ k: 'star', x: (G.x + 0.5) * cs, y: (G.y + 0.3) * cs, vx: Math.cos(a) * cs * 1.6, vy: Math.sin(a) * cs * 1.6 - cs, g: cs * 3, life: 0, max: 0.8, col: '#ffd43b', rot: 0, s: 0.6 }); }
      msg('ぬれた床で、すべりました（' + K.PEN_W.toFixed(0) + '秒とまる・設定）。水色の所は、「あるく」で通ろう。');
    }
    if (m.c === 'T') finish(true);
  }
  let sweatAcc = 0;
  function update(dt) {
    G.clock += dt;
    for (let i = fx.length - 1; i >= 0; i--) { const p = fx[i]; p.life += dt; p.vy += p.g * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.rot += dt * 5; if (p.life >= p.max) fx.splice(i, 1); }
    for (let i = bub.length - 1; i >= 0; i--) { bub[i].life += dt; if (bub[i].life >= bub[i].max) bub.splice(i, 1); }
    if (mode === 'lab') { labTick(dt); return; }
    if (G.ovAt > 0 && G.clock >= G.ovAt) { G.ovAt = -1; showOv(); }
    if (G.phase !== 'play') return;
    const st = ST[G.i];
    if (G.started) { G.t += dt; if (G.t >= st.limit) { G.t = st.limit; finish(false); return; } }
    const m = G.t / st.limit;
    if (m > 0.5 && !RM) { sweatAcc += dt * (m - 0.3) * 6; while (sweatAcc > 1) { sweatAcc--; const a = -Math.PI / 2 + (Math.random() - 0.5) * 2.4, pp = ppos(); fx.push({ k: 'sweat', x: pp.x + Math.cos(a) * cs * 0.3, y: pp.y - cs * 0.25, vx: Math.cos(a) * cs * 1.3, vy: Math.sin(a) * cs * 1.3, g: cs * 4, life: 0, max: 0.55, col: '#74c0fc', rot: 0, s: 1 }); } }
    if (G.frz > 0) { G.frz -= dt; if (G.frz > 0) return; G.carry = -G.frz; G.frz = 0; G.frzKind = ''; }
    if (G.mv) { G.mv.p += dt / G.mv.dur; G.walk += dt / G.mv.dur; if (G.mv.p >= 1) arrive(); }
    else G.walk += dt * (1.5 + m * 5);
    if (!G.mv && G.frz <= 0 && G.phase === 'play') { if (!tryMove()) G.carry = 0; }
  }
  const ppos = () => { const m = G.mv; if (!m) return { x: (G.x + 0.5) * cs, y: (G.y + 0.5) * cs }; const p = clamp(m.p, 0, 1); return { x: (m.fx + (m.tx - m.fx) * p + 0.5) * cs, y: (m.fy + (m.ty - m.fy) * p + 0.5) * cs }; };

  // ---------- 実験（数字を広げる） ----------
  function labReset() { L.ex.clear(); L.B = bfs(ST[G.i], L.ex); L.k = -1; L.rev = []; L.run = false; L.acc = 0; L.path = null; L.kind = ''; L.pp = 0; L.few = null; L.fast = null; labUi(); }
  function labRecalc() { L.B = bfs(ST[G.i], L.ex); L.k = -1; L.rev = []; L.run = false; L.path = null; L.kind = ''; labUi(); }
  function labStep() {
    if (L.k >= L.B.max) return false; L.k++; L.rev[L.k] = G.clock;
    const st = ST[G.i], ds = L.B.d[st.s.x + st.s.y * st.w];
    if (L.k >= L.B.max) { L.run = false; msg(ds < 0 ? '数字を書きおわりました。でも、スタートに数字がありません。道がふさがって、トイレに行けません。つくえを1つ、どかしてみよう。' : '数字を書きおわりました。スタートの数字は ' + ds + '。トイレまで、いちばん少なくて ' + ds + 'マスです。数字が1ずつへるほうへ進めば、着きます。'); }
    else msg(L.k === 0 ? 'トイレのマスに 0 と書きました。' : 'トイレから ' + L.k + 'マスの所に、' + L.k + ' と書きました。' + (ds >= 0 && ds <= L.k ? '（スタートは ' + ds + '）' : ''));
    labUi(); return true;
  }
  function labAll() { while (L.k < L.B.max) { L.k++; L.rev[L.k] = G.clock - 1; } L.run = false; }
  function labPath(kind) {
    const st = ST[G.i]; labAll(); L.few = fewest(st, L.ex); L.fast = fastest(st, L.ex);
    if (!L.few) { L.path = null; L.kind = ''; msg('道がふさがって、トイレに行けません。つくえを1つ、どかしてみよう。'); labUi(); return null; }
    L.kind = kind; L.path = (kind === 'few' ? L.few : L.fast).cells; L.pp = RM ? L.path.length : 0;
    const a = L.few, b = L.fast;
    msg((kind === 'few' ? '👣 マスがいちばん少ない道：' + a.steps + 'マス・いちばん速くて ' + a.time.toFixed(2) + '秒。' : '⏱ 時間がいちばん短い道：' + b.steps + 'マス・' + b.time.toFixed(2) + '秒。')
      + (b.time < a.time - 1e-9 ? '（くらべると、少ない道は ' + a.steps + 'マス・' + a.time.toFixed(2) + '秒、短い道は ' + b.steps + 'マス・' + b.time.toFixed(2) + '秒。マスが少ない道が、いちばん速いとはかぎりません）' : '（このステージでは、どちらも同じ時間です）')
      + ' 秒数は、止まらずに進んだときの設定での計算です。');
    labUi(); return kind === 'few' ? a : b;
  }
  function labTick(dt) {
    if (L.run) { L.acc += dt; while (L.acc >= K.LABDT && L.run) { L.acc -= K.LABDT; labStep(); } }
    if (L.path && L.pp < L.path.length) L.pp += dt * 14;
  }
  function labToggle(cx, cy) {
    const st = ST[G.i], c = tile(st, cx, cy); if (c === '#' || c === 'P' || c === 'F' || c === 'S' || c === 'T') { msg(c === 'S' || c === 'T' ? 'スタートとトイレには、つくえをおけません。' : 'そこは、もともと通れない所です。ろうかのマスをタップしてね。'); return false; }
    const k = cx + cy * st.w; if (L.ex.has(k)) L.ex.delete(k); else L.ex.add(k);
    labRecalc(); msg('つくえを' + (L.ex.has(k) ? 'おきました' : 'どかしました') + '。「▶ 数字を広げる」で、数字がどう変わるか見てみよう。'); return true;
  }
  function labUi() { $('lbPlay').textContent = L.run ? '⏸ とめる' : '▶ 数字を広げる'; $('lbStep').disabled = L.k >= L.B.max; }

  // ---------- 絵 ----------
  const cv = $('tiMain'), ctx = cv.getContext('2d');
  let cs = 20, CW = 0, CH = 0, dpr = 1, OX = 0;
  function size() { const st = ST[G.i], ww = $('tiWrap').clientWidth || 320; cs = Math.min(K.CMAX, ww / (st.w - 2 * K.CROP)); OX = K.CROP * cs; CW = cs * (st.w - 2 * K.CROP); CH = cs * (st.h - 2 * K.CROP); dpr = Math.min(window.devicePixelRatio || 1, 2); cv.style.width = CW + 'px'; cv.style.height = CH + 'px'; cv.width = Math.max(1, Math.round(CW * dpr)); cv.height = Math.max(1, Math.round(CH * dpr)); }
  function rr(x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }
  function star4(x, y, r, rot) { ctx.beginPath(); for (let i = 0; i < 8; i++) { const a = rot + i * Math.PI / 4, q = i % 2 ? r * 0.38 : r; ctx.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); } ctx.closePath(); ctx.fill(); }
  const KID = [['#ff8fa3', '#4a2c1a'], ['#74c0fc', '#2b2118'], ['#8ce99a', '#5a3a22'], ['#ffd43b', '#3b2a20'], ['#b197fc', '#2b2118']];
  function kidTop(x, y, r, shirt, hair, face, ph) {   // 上から見た子ども
    const dv = DIRS[face] || DIRS.D, px = -dv[1], py = dv[0], sw = Math.sin(ph * Math.PI) * r * 0.42;
    ctx.fillStyle = 'rgba(0,0,0,.14)'; ctx.beginPath(); ctx.ellipse(x, y + r * 0.55, r * 0.95, r * 0.42, 0, 0, TAU); ctx.fill();
    ctx.fillStyle = '#3b4a5a';
    ctx.beginPath(); ctx.ellipse(x + px * r * 0.42 + dv[0] * sw, y + py * r * 0.42 + dv[1] * sw + r * 0.1, r * 0.3, r * 0.24, 0, 0, TAU); ctx.fill();
    ctx.beginPath(); ctx.ellipse(x - px * r * 0.42 - dv[0] * sw, y - py * r * 0.42 - dv[1] * sw + r * 0.1, r * 0.3, r * 0.24, 0, 0, TAU); ctx.fill();
    ctx.fillStyle = shirt; ctx.beginPath(); ctx.arc(x, y, r * 0.86, 0, TAU); ctx.fill();
    const hx = x + dv[0] * r * 0.14, hy = y + dv[1] * r * 0.14 - r * 0.12;
    ctx.fillStyle = '#ffe0bd'; ctx.beginPath(); ctx.arc(hx, hy, r * 0.66, 0, TAU); ctx.fill();
    const ba = Math.atan2(-dv[1], -dv[0]); ctx.fillStyle = hair; ctx.beginPath(); ctx.arc(hx, hy, r * 0.68, ba - 1.75, ba + 1.75); ctx.closePath(); ctx.fill();
    return { hx, hy, dv, px, py };
  }
  function drawMap(st) {
    const lab = mode === 'lab';
    for (let y = 0; y < st.h; y++) for (let x = 0; x < st.w; x++) {
      const c = st.g[y][x], X = x * cs, Y = y * cs;
      if (c === '#' || c === 'P') {
        ctx.fillStyle = '#7fb5a6'; ctx.fillRect(X, Y, cs + 0.5, cs + 0.5);
        if (!solid(tile(st, x, y + 1)) || tile(st, x, y + 1) === 'F') { ctx.fillStyle = '#4f8479'; ctx.fillRect(X, Y + cs * 0.68, cs + 0.5, cs * 0.32 + 0.5); if ((x * 3 + y) % 2 === 0 && c === '#') { ctx.fillStyle = '#fff6c9'; ctx.fillRect(X + cs * 0.22, Y + cs * 0.76, cs * 0.2, cs * 0.16); ctx.fillRect(X + cs * 0.58, Y + cs * 0.76, cs * 0.2, cs * 0.16); } }
        ctx.fillStyle = 'rgba(255,255,255,.16)'; ctx.fillRect(X, Y, cs + 0.5, Math.max(1, cs * 0.08));
        continue;
      }
      ctx.fillStyle = (x + y) & 1 ? '#f6e7c8' : '#f1dfba'; ctx.fillRect(X, Y, cs + 0.5, cs + 0.5);
      ctx.strokeStyle = 'rgba(160,130,80,.22)'; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(X, Y + cs * 0.5); ctx.lineTo(X + cs, Y + cs * 0.5); ctx.stroke();
      if (solid(tile(st, x, y - 1)) && tile(st, x, y - 1) !== 'F') { const gr = ctx.createLinearGradient(0, Y, 0, Y + cs * 0.28); gr.addColorStop(0, 'rgba(60,40,10,.2)'); gr.addColorStop(1, 'rgba(60,40,10,0)'); ctx.fillStyle = gr; ctx.fillRect(X, Y, cs + 0.5, cs * 0.28); }
      if (c === '!') {
        ctx.save(); ctx.beginPath(); ctx.rect(X, Y, cs, cs); ctx.clip(); ctx.globalAlpha = lab ? 0.3 : 0.5 + 0.18 * Math.sin(G.clock * 3 + x); ctx.fillStyle = '#fff3bf'; ctx.fillRect(X, Y, cs, cs); ctx.strokeStyle = '#fcc419'; ctx.lineWidth = Math.max(2, cs * 0.12);
        for (let k = -1; k < 3; k++) { ctx.beginPath(); ctx.moveTo(X + k * cs * 0.5, Y + cs); ctx.lineTo(X + k * cs * 0.5 + cs, Y); ctx.stroke(); } ctx.restore();
      } else if (c === '~') {
        ctx.save(); ctx.globalAlpha = lab ? 0.5 : 0.85; ctx.fillStyle = '#74c0fc'; ctx.beginPath(); ctx.ellipse(X + cs * 0.5, Y + cs * 0.56, cs * 0.44, cs * 0.34, 0, 0, TAU); ctx.fill();
        ctx.strokeStyle = '#fff'; ctx.lineWidth = Math.max(1.2, cs * 0.06); ctx.lineCap = 'round'; const sh = 0.5 + 0.5 * Math.sin(G.clock * 2.4 + x * 2); ctx.globalAlpha *= 0.5 + 0.5 * sh; ctx.beginPath(); ctx.arc(X + cs * 0.42, Y + cs * 0.52, cs * 0.2, Math.PI * 1.05, Math.PI * 1.55); ctx.stroke(); ctx.restore();
        if (cs >= 22 && !lab) { ctx.fillStyle = '#fcc419'; ctx.beginPath(); ctx.moveTo(X + cs * 0.76, Y + cs * 0.1); ctx.lineTo(X + cs * 0.94, Y + cs * 0.42); ctx.lineTo(X + cs * 0.58, Y + cs * 0.42); ctx.closePath(); ctx.fill(); ctx.fillStyle = '#5c3b00'; ctx.fillRect(X + cs * 0.745, Y + cs * 0.2, cs * 0.035, cs * 0.12); ctx.fillRect(X + cs * 0.745, Y + cs * 0.35, cs * 0.035, cs * 0.035); }
      } else if (c === 'S') {
        ctx.fillStyle = '#c3ecb2'; rr(X + cs * 0.1, Y + cs * 0.1, cs * 0.8, cs * 0.8, cs * 0.16); ctx.fill();
        if (cs >= 34) { ctx.fillStyle = '#2b6a1f'; ctx.font = '800 ' + (cs * 0.2) + 'px ' + FONT; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('スタート', X + cs * 0.5, Y + cs * 0.86); }
      } else if (c === 'T') {
        ctx.fillStyle = '#cfeeff'; ctx.fillRect(X, Y, cs + 0.5, cs + 0.5); ctx.strokeStyle = '#4dabf7'; ctx.lineWidth = Math.max(2, cs * 0.08); rr(X + cs * 0.08, Y + cs * 0.08, cs * 0.84, cs * 0.84, cs * 0.18); ctx.stroke();
        if (!lab) { ctx.font = (cs * 0.56) + 'px ' + FONT; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('🚻', X + cs * 0.5, Y + cs * 0.54);
          for (let k = 0; k < 3; k++) { const a = G.clock * 1.3 + k * TAU / 3, tw = 0.5 + 0.5 * Math.sin(G.clock * 5 + k * 2); ctx.globalAlpha = 0.35 + 0.65 * tw; ctx.fillStyle = '#ffd43b'; star4(X + cs * 0.5 + Math.cos(a) * cs * 0.44, Y + cs * 0.5 + Math.sin(a) * cs * 0.44, cs * (0.1 + 0.07 * tw), G.clock); } ctx.globalAlpha = 1; }
      }
    }
  }
  function drawActors(st) {
    for (let y = 0; y < st.h; y++) for (let x = 0; x < st.w; x++) {
      const c = st.g[y][x], X = x * cs, Y = y * cs;
      if (c === 'F') {
        ctx.fillStyle = '#f6e7c8'; ctx.fillRect(X, Y, cs + 0.5, cs + 0.5);
        for (let k = 0; k < 2; k++) { const kk = KID[(x * 2 + y + k) % KID.length], b = RM ? 0 : Math.sin(G.clock * 3 + k * 1.7 + x) * cs * 0.03; kidTop(X + cs * (0.32 + k * 0.36), Y + cs * (0.42 + k * 0.16) + b, cs * 0.27, kk[0], kk[1], k ? 'L' : 'D', G.clock * 1.2 + k); }
      } else if (c === 'P') {
        const sc = G.frzKind === 'scold' && mode === 'game', cx = X + cs * 0.5, cy = Y + cs * 0.5, r = cs * 0.4, dn = !solid(tile(st, x, y - 1)) ? 'U' : 'D';
        ctx.fillStyle = 'rgba(0,0,0,.16)'; ctx.beginPath(); ctx.ellipse(cx, cy + r * 0.6, r, r * 0.45, 0, 0, TAU); ctx.fill();
        ctx.fillStyle = '#364fc7'; ctx.beginPath(); ctx.arc(cx, cy + r * 0.1, r * 0.95, 0, TAU); ctx.fill();
        const hy = cy - r * 0.1 + (dn === 'U' ? -r * 0.12 : r * 0.12);
        ctx.fillStyle = '#ffe0bd'; ctx.beginPath(); ctx.arc(cx, hy, r * 0.62, 0, TAU); ctx.fill();
        ctx.fillStyle = '#343a40'; ctx.beginPath(); if (dn === 'U') ctx.arc(cx, hy, r * 0.64, 0.15, Math.PI - 0.15); else ctx.arc(cx, hy, r * 0.64, Math.PI + 0.15, -0.15); ctx.closePath(); ctx.fill();
        const ey = hy + (dn === 'U' ? -r * 0.18 : r * 0.18); ctx.strokeStyle = '#212529'; ctx.lineWidth = Math.max(1, cs * 0.04); ctx.beginPath(); ctx.arc(cx - r * 0.24, ey, r * 0.15, 0, TAU); ctx.moveTo(cx + r * 0.39, ey); ctx.arc(cx + r * 0.24, ey, r * 0.15, 0, TAU); ctx.moveTo(cx - r * 0.09, ey); ctx.lineTo(cx + r * 0.09, ey); ctx.stroke();
        if (sc) { ctx.fillStyle = '#e03131'; ctx.font = '900 ' + (cs * 0.5) + 'px ' + FONT; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('!', cx + r * 0.95, cy - r * 0.7 + Math.sin(G.clock * 14) * cs * 0.04); }
      }
    }
  }
  function drawPlayer() {
    const st = ST[G.i], m = clamp(G.t / st.limit, 0, 1), p = ppos(), r = cs * 0.4, over = G.phase === 'over', clear = G.phase === 'clear';
    let x = p.x, y = p.y, rot = 0;
    if (!RM && G.phase === 'play') { x += Math.sin(G.clock * 31) * cs * 0.022 * m; y += Math.sin(G.clock * 27) * cs * 0.014 * m; }
    if (G.frzKind === 'slip') rot = (K.PEN_W - G.frz) * (RM ? 0 : 9) * Math.max(0, (G.frz - K.PEN_W * 0.5) / (K.PEN_W * 0.5));
    if (clear && !RM) y -= Math.abs(Math.sin((G.clock - G.endT) * 7)) * cs * 0.16 * Math.max(0, 1 - (G.clock - G.endT) / 2.5);
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
    const ph = (G.phase === 'play' && G.frz <= 0) ? G.walk : 0, face = over ? 'D' : G.face;
    const o = kidTop(0, 0, r, m > 0.75 && !clear ? '#ff6b6b' : '#ff922b', '#5a3a22', face, ph), dv = o.dv, ex = o.hx + dv[0] * r * 0.22, ey = o.hy + dv[1] * r * 0.22 + (dv[1] === 0 ? r * 0.05 : 0);
    if (face !== 'U') {
      ctx.strokeStyle = '#3b2a20'; ctx.fillStyle = '#3b2a20'; ctx.lineWidth = Math.max(1, r * 0.11); ctx.lineCap = 'round';
      const sx = dv[0] === 0 ? r * 0.24 : r * 0.14, bx = dv[0] * r * 0.12;
      for (const sg of [-1, 1]) { const qx = ex + bx + sg * sx, qy = ey; if (clear) { ctx.beginPath(); ctx.arc(qx, qy + r * 0.04, r * 0.11, Math.PI, TAU); ctx.stroke(); } else if (m > 0.75 || over || G.frzKind) { ctx.beginPath(); ctx.moveTo(qx - r * 0.1, qy - r * 0.08); ctx.lineTo(qx + r * 0.06 * -sg, qy); ctx.lineTo(qx - r * 0.1, qy + r * 0.08); ctx.stroke(); } else { ctx.beginPath(); ctx.arc(qx, qy, r * 0.085, 0, TAU); ctx.fill(); } }
      ctx.fillStyle = 'rgba(255,120,120,' + (0.25 + 0.5 * m) + ')'; for (const sg of [-1, 1]) { ctx.beginPath(); ctx.arc(ex + bx + sg * (sx + r * 0.2), ey + r * 0.2, r * 0.11, 0, TAU); ctx.fill(); }
      ctx.strokeStyle = '#3b2a20'; ctx.beginPath(); if (clear) ctx.arc(ex + bx, ey + r * 0.2, r * 0.14, 0.1, Math.PI - 0.1); else if (m > 0.5 || over) { ctx.moveTo(ex + bx - r * 0.14, ey + r * 0.3); ctx.quadraticCurveTo(ex + bx - r * 0.05, ey + r * 0.2, ex + bx, ey + r * 0.3); ctx.quadraticCurveTo(ex + bx + r * 0.05, ey + r * 0.4, ex + bx + r * 0.14, ey + r * 0.3); } else ctx.arc(ex + bx, ey + r * 0.22, r * 0.1, 0.2, Math.PI - 0.2); ctx.stroke();
    }
    ctx.restore();
  }
  function drawLab(st) {
    const B = L.B, d = B.d, fs = clamp(cs * 0.46, 9, 24); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    for (let y = 0; y < st.h; y++) for (let x = 0; x < st.w; x++) {
      const k = x + y * st.w, X = x * cs, Y = y * cs;
      if (L.ex.has(k)) { ctx.fillStyle = '#a9743c'; rr(X + cs * 0.1, Y + cs * 0.16, cs * 0.8, cs * 0.68, cs * 0.1); ctx.fill(); ctx.fillStyle = '#d9a566'; rr(X + cs * 0.1, Y + cs * 0.16, cs * 0.8, cs * 0.5, cs * 0.1); ctx.fill(); continue; }
      const v = d[k]; if (v < 0 || v > L.k) continue;
      const age = G.clock - (L.rev[v] || 0), sc = RM ? 1 : age < 0.28 ? 0.4 + 0.75 * Math.sin(Math.min(1, age / 0.28) * Math.PI * 0.62) / Math.sin(Math.PI * 0.62) * (age < 0.28 ? 1 : 1) : 1, s2 = Math.min(1.12, sc);
      const hue = 200 - 160 * (B.max ? v / B.max : 0), pad = cs * (0.5 - 0.44 * s2);
      ctx.fillStyle = 'hsla(' + hue + ',82%,84%,.92)'; rr(X + pad, Y + pad, cs - pad * 2, cs - pad * 2, cs * 0.18); ctx.fill();
      if (v === L.k && L.k < B.max) { ctx.strokeStyle = '#e8590c'; ctx.lineWidth = Math.max(1.5, cs * 0.07); ctx.stroke(); }
      ctx.fillStyle = '#143a52'; ctx.font = '800 ' + (fs * s2) + 'px ' + FONT; ctx.fillText(String(v), X + cs * 0.5, Y + cs * 0.54);
    }
    const mk = (p, col, t) => { const X = p.x * cs, Y = p.y * cs; ctx.strokeStyle = col; ctx.lineWidth = Math.max(2, cs * 0.09); rr(X + cs * 0.05, Y + cs * 0.05, cs * 0.9, cs * 0.9, cs * 0.18); ctx.stroke(); if (cs >= 30) { ctx.fillStyle = col; ctx.font = '800 ' + (cs * 0.19) + 'px ' + FONT; ctx.fillText(t, X + cs * 0.5, Y + cs * 0.17); } };
    mk(st.s, '#2b8a3e', 'スタート'); mk(st.t, '#1971c2', 'トイレ');
    if (L.path) {
      const n = Math.min(L.path.length, Math.floor(L.pp) + 1), col = L.kind === 'few' ? '#e8590c' : '#7048e8';
      ctx.strokeStyle = col; ctx.globalAlpha = 0.85; ctx.lineWidth = Math.max(3, cs * 0.16); ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.setLineDash([cs * 0.02, cs * 0.3]); ctx.beginPath();
      for (let i = 0; i < n; i++) { const c = L.path[i], px = (c % st.w + 0.5) * cs, py = (((c / st.w) | 0) + 0.84) * cs; if (i) ctx.lineTo(px, py); else ctx.moveTo(px, py); } ctx.stroke(); ctx.setLineDash([]); ctx.globalAlpha = 1;
      if (n > 0) { const c = L.path[n - 1]; kidTop((c % st.w + 0.5) * cs, (((c / st.w) | 0) + 0.5) * cs, cs * 0.26, '#ff922b', '#5a3a22', 'D', G.clock * 3); }
    }
  }
  function drawFx() {
    for (const p of fx) {
      const a = clamp(1 - p.life / p.max, 0, 1); ctx.globalAlpha = a;
      if (p.k === 'sweat') { ctx.fillStyle = p.col; ctx.beginPath(); ctx.arc(p.x, p.y, cs * 0.055, 0, TAU); ctx.fill(); ctx.beginPath(); ctx.moveTo(p.x - cs * 0.05, p.y); ctx.lineTo(p.x, p.y - cs * 0.13); ctx.lineTo(p.x + cs * 0.05, p.y); ctx.fill(); }
      else if (p.k === 'dust') { ctx.fillStyle = p.col; ctx.beginPath(); ctx.arc(p.x, p.y, cs * (0.08 + 0.16 * (1 - a)), 0, TAU); ctx.fill(); }
      else if (p.k === 'star') { ctx.fillStyle = p.col; star4(p.x, p.y, cs * 0.16 * p.s, p.rot); }
      else { ctx.fillStyle = p.col; ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(p.rot); ctx.fillRect(-cs * 0.08 * p.s, -cs * 0.05 * p.s, cs * 0.16 * p.s, cs * 0.1 * p.s); ctx.restore(); }
    }
    ctx.globalAlpha = 1;
  }
  function drawBubbles() {
    const fs = clamp(cs * 0.3, 11, 15); ctx.font = '800 ' + fs + 'px ' + FONT; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    for (const b of bub) {
      const a = clamp(Math.min(b.life / 0.15, (b.max - b.life) / 0.3), 0, 1), w = ctx.measureText(b.text).width + fs * 1.1, h = fs * 1.9;
      let x = (b.x + 0.5) * cs, y = b.y * cs - h * 0.62; if (y < OX + h / 2 + 2) y = (b.y + 1) * cs + h * 0.62; x = clamp(x, OX + w / 2 + 2, OX + CW - w / 2 - 2); y = clamp(y, OX + h / 2 + 2, OX + CH - h / 2 - 2);
      ctx.globalAlpha = a; ctx.fillStyle = '#fff'; ctx.strokeStyle = '#495057'; ctx.lineWidth = 1.5; rr(x - w / 2, y - h / 2, w, h, h / 2); ctx.fill(); ctx.stroke(); ctx.fillStyle = '#212529'; ctx.fillText(b.text, x, y + 1);
    }
    ctx.globalAlpha = 1;
  }
  function drawStick() {
    const dg = G.drag; if (!dg) return; ctx.globalAlpha = 0.5; ctx.strokeStyle = '#fff'; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(dg.ox, dg.oy, K.DRAG_MAX * 0.7, 0, TAU); ctx.stroke(); ctx.fillStyle = '#0b4f70'; ctx.beginPath(); ctx.arc(dg.ox + dg.dx * 0.7, dg.oy + dg.dy * 0.7, 12, 0, TAU); ctx.fill(); ctx.globalAlpha = 1;
  }
  function draw() {
    const st = ST[G.i]; ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, CW, CH); ctx.translate(-OX, -OX);
    drawMap(st); if (mode === 'lab') drawLab(st); drawActors(st); if (mode === 'game') drawPlayer(); drawFx(); drawBubbles(); ctx.setTransform(dpr, 0, 0, dpr, 0, 0); if (mode === 'game') drawStick();
  }

  // ---------- 画面の文字 ----------
  let hudKey = '';
  function hud(force) {
    const st = ST[G.i], m = clamp(G.t / st.limit, 0, 1), pct = Math.round(m * 100), left = Math.max(0, st.limit - G.t), key = pct + '|' + left.toFixed(1);
    if (!force && key === hudKey) return; hudKey = key;
    $('tiBar').style.width = pct + '%'; $('tiBar').style.background = m <= K.S3 ? '#37b24d' : m <= K.S2 ? '#f59f00' : '#f03e3e';
    $('tiPct').textContent = pct + '%'; $('tiBarBox').setAttribute('aria-valuenow', pct); $('tiLeft').textContent = left.toFixed(1); $('tiFace').textContent = m < 0.4 ? '🙂' : m < 0.75 ? '😣' : '😖';
  }
  function chips() { document.querySelectorAll('#tiStages button').forEach(b => { const i = +b.dataset.st; b.classList.toggle('on', i === G.i); b.setAttribute('aria-pressed', i === G.i ? 'true' : 'false'); b.querySelector('small').textContent = REC[i] ? starTxt(REC[i].stars) : ''; }); }
  function recTable() {
    $('tiRec').innerHTML = ST.map((st, i) => { const r = REC[i]; return '<tr><td>' + (i + 1) + '　' + st.name + '</td>' + (r ? '<td class="n" style="color:#d98a00">' + starTxt(r.stars) + '</td><td class="n">' + r.time.toFixed(1) + '秒（' + r.meter.toFixed(0) + '%）</td><td class="n">' + r.steps + 'マス</td><td class="n">' + r.scold + '回・' + r.slip + '回</td>' : '<td colspan="4" style="color:var(--ink-2)">まだクリアしていません</td>') + '</tr>'; }).join('');
  }
  function setSp(n) { G.sp = clamp(n | 0, 1, 3); document.querySelectorAll('.ti-spd button').forEach(b => { const on = +b.dataset.sp === G.sp; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on ? 'true' : 'false'); }); }
  function setMode(m) {
    mode = m === 'lab' ? 'lab' : 'game'; const lab = mode === 'lab';
    $('tabGame').classList.toggle('on', !lab); $('tabLab').classList.toggle('on', lab); $('tabGame').setAttribute('aria-pressed', lab ? 'false' : 'true'); $('tabLab').setAttribute('aria-pressed', lab ? 'true' : 'false');
    $('tiPad').hidden = lab; $('tiLab').hidden = !lab; $('tiHud').hidden = lab; $('tiHint').hidden = lab; cv.style.cursor = lab ? 'pointer' : '';
    if (lab) { if (G.phase === 'play') { const keep = G.sp; resetStage(G.i); G.sp = keep; } msg('「▶ 数字を広げる」をおすと、トイレ（0）から「あと何マス」の数字が、波のように広がります。'); labUi(); }
    else msg(G.phase === 'ready' ? '「▶ スタート」をおして、はじめましょう。' : $('tiMsg').textContent);
    showOv(); return mode;
  }

  // ---------- そうさ ----------
  const st0 = $('tiStages'); ST.forEach((st, i) => { const b = document.createElement('button'); b.type = 'button'; b.dataset.st = i; b.innerHTML = (i + 1) + '<small></small>'; b.setAttribute('aria-label', 'ステージ' + (i + 1) + ' ' + st.name); b.addEventListener('click', () => { const keep = G.sp; resetStage(i); G.sp = keep; msg(mode === 'lab' ? 'ステージ' + (i + 1) + '「' + st.name + '」の地図です。「▶ 数字を広げる」をおしてみよう。' : 'ステージ' + (i + 1) + '「' + st.name + '」。「▶ スタート」をおして、はじめましょう。'); }); st0.appendChild(b); });
  $('tabGame').addEventListener('click', () => setMode('game')); $('tabLab').addEventListener('click', () => setMode('lab'));
  $('tiGo').addEventListener('click', () => { const a = $('tiGo').dataset.a, keep = G.sp; if (a === 'next') { resetStage(Math.min(NS - 1, G.i + 1)); G.sp = keep; startPlay(); } else if (a === 'first') { resetStage(0); G.sp = keep; } else startPlay(); });
  $('tiRetry').addEventListener('click', () => startPlay());
  document.querySelectorAll('.ti-spd button').forEach(b => b.addEventListener('click', () => setSp(+b.dataset.sp)));
  const hold = (k, on) => { const i = G.held.indexOf(k); if (i >= 0) G.held.splice(i, 1); if (on) G.held.push(k); };
  document.querySelectorAll('.ti-dpad button').forEach(b => {
    const k = b.dataset.d, up = () => { hold(k, false); b.classList.remove('on'); };
    b.addEventListener('pointerdown', e => { e.preventDefault(); if (G.phase === 'ready' && mode === 'game') startPlay(); hold(k, true); b.classList.add('on'); try { b.setPointerCapture(e.pointerId); } catch (er) {} });
    b.addEventListener('pointerup', up); b.addEventListener('pointercancel', up); b.addEventListener('lostpointercapture', up);
    b.addEventListener('click', e => { if (e.detail === 0) { if (G.phase === 'ready' && mode === 'game') startPlay(); G.once = k; } });
    b.addEventListener('contextmenu', e => e.preventDefault());
  });
  const cpos = e => { const r = cv.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; };
  cv.addEventListener('pointerdown', e => {
    const p = cpos(e);
    if (mode === 'lab') { labToggle(Math.floor((p.x + OX) / cs), Math.floor((p.y + OX) / cs)); return; }
    if (G.phase !== 'play') return; e.preventDefault(); G.drag = { ox: p.x, oy: p.y, dx: 0, dy: 0, id: e.pointerId }; try { cv.setPointerCapture(e.pointerId); } catch (er) {}
  });
  cv.addEventListener('pointermove', e => {
    const dg = G.drag; if (!dg || dg.id !== e.pointerId) return; const p = cpos(e); let dx = p.x - dg.ox, dy = p.y - dg.oy; const d = Math.hypot(dx, dy);
    if (d > K.DRAG_MAX) { const f = (d - K.DRAG_MAX) / d; dg.ox += dx * f; dg.oy += dy * f; dx = p.x - dg.ox; dy = p.y - dg.oy; } dg.dx = dx; dg.dy = dy;
  });
  const dragEnd = e => { if (G.drag && (!e || G.drag.id === e.pointerId)) G.drag = null; };
  cv.addEventListener('pointerup', dragEnd); cv.addEventListener('pointercancel', dragEnd); cv.addEventListener('lostpointercapture', dragEnd);
  const KEYS = { ArrowUp: 'U', ArrowDown: 'D', ArrowLeft: 'L', ArrowRight: 'R', w: 'U', s: 'D', a: 'L', d: 'R', W: 'U', S: 'D', A: 'L', D: 'R' };
  window.addEventListener('keydown', e => {
    if (mode !== 'game' || e.ctrlKey || e.metaKey || e.altKey) return; const tg = e.target, tn = tg && tg.tagName; if (tn === 'INPUT' || tn === 'TEXTAREA' || tn === 'SELECT') return;
    const onCv = document.activeElement === cv;
    if (e.key >= '1' && e.key <= '3' && (G.phase === 'play' || onCv)) { setSp(+e.key); return; }
    const k = KEYS[e.key];
    if (k && (G.phase === 'play' || (onCv && G.phase === 'ready'))) { e.preventDefault(); if (G.phase === 'ready') startPlay(); hold(k, true); return; }
    if ((e.key === 'Enter' || e.key === ' ') && onCv && G.phase !== 'play') { e.preventDefault(); $('tiGo').click(); }
  });
  window.addEventListener('keyup', e => { const k = KEYS[e.key]; if (k) hold(k, false); });
  window.addEventListener('blur', () => { G.held.length = 0; G.drag = null; });
  $('lbPlay').addEventListener('click', () => { if (L.run) { L.run = false; } else { if (L.k >= L.B.max) { L.k = -1; L.rev = []; L.path = null; L.kind = ''; } L.run = true; L.acc = K.LABDT; } labUi(); });
  $('lbStep').addEventListener('click', () => { L.run = false; labStep(); });
  $('lbFew').addEventListener('click', () => labPath('few')); $('lbFast').addEventListener('click', () => labPath('fast'));
  $('lbReset').addEventListener('click', () => { labReset(); msg('はじめの地図にもどしました（つくえも、ぜんぶどかしました）。'); });

  // ---------- シェア ----------
  const shareText = () => { const done = REC.filter(Boolean), stars = done.reduce((s, r) => s + r.stars, 0); return done.length ? '「トイレへいそげ！」' + NS + 'ステージ中 ' + done.length + 'ステージ クリア（星 ' + stars + 'こ／' + NS * 3 + 'こ）。走るだけでは、まにあわない！｜トイレへいそげ！' : '休み時間のうちに、ろうかを通ってトイレまで行けるかな？ 走るだけでは、まにあわない！｜トイレへいそげ！'; };
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- ループ ----------
  let last = 0;
  function frame(ts) { const dt = Math.min(0.05, (ts - last) / 1000 || 0); last = ts; update(dt); if (mode === 'game') hud(false); draw(); requestAnimationFrame(frame); }
  let rz = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { size(); draw(); }, 120); });
  resetStage(0); setSp(2); recTable(); draw(); requestAnimationFrame(frame);

  // ---------- テスト用 ----------
  window.__t = {
    K, stages: NS,
    shortest(n) { const st = ST[(n | 0) - 1]; return st ? bfs(st).d[st.s.x + st.s.y * st.w] : null; },
    fewest(n) { const r = fewest(ST[(n | 0) - 1]); return r && { steps: r.steps, time: r.time, path: r.path }; },
    best(n) { const r = fastest(ST[(n | 0) - 1]); return r && { steps: r.steps, time: r.time, path: r.path }; },
    play(n, path) { return simulate((n | 0) - 1, path); },
    clearAll() { return ST.map((st, i) => simulate(i, fastest(st).path)); },
    stage(n) { resetStage(clamp((n | 0) - 1, 0, NS - 1)); return G.i + 1; },
    mode(m) { return setMode(m); }, speed(n) { setSp(n); return G.sp; }, start() { startPlay(); return G.phase; },
    // 本物のゲームを、計算の時間だけ進める（絵・きろくの確認用）。dt は1回に進める秒数
    live(n, path, dt) {
      resetStage(clamp((n | 0) - 1, 0, NS - 1)); if (mode !== 'game') setMode('game'); startPlay(); const seq = String(path || '').toUpperCase(); let i = 0, guard = 0; dt = dt || 0.01;
      while (G.phase === 'play' && guard++ < 200000) {
        if (!G.mv && G.frz <= 0) { while (i < seq.length && seq[i] >= '1' && seq[i] <= '3') setSp(+seq[i++]); if (G.once) { /* 予約ずみ */ } else if (i < seq.length) G.once = seq[i++]; else if (guard > 5) break; }
        else if (G.mv && !G.once && i < seq.length && !(seq[i] >= '1' && seq[i] <= '3')) G.once = seq[i++];
        update(dt);
      }
      G.ovAt = -1; showOv(); hud(true); draw(); return this.s;
    },
    tick(sec, dt) { dt = dt || 0.02; for (let t = 0; t < sec && G.phase === 'play'; t += dt) update(dt); G.ovAt = -1; showOv(); hud(true); draw(); return this.s; },
    lab(n, kind) { if (n) resetStage(clamp((n | 0) - 1, 0, NS - 1)); setMode('lab'); labAll(); const st = ST[G.i], r = kind ? labPath(kind) : null; draw(); return { max: L.B.max, start: L.B.d[st.s.x + st.s.y * st.w], shown: L.k, path: r && { steps: r.steps, time: r.time }, desks: L.ex.size, msg: $('tiMsg').textContent }; },
    labStep(k) { setMode('lab'); for (let i = 0; i < (k || 1); i++) labStep(); draw(); return L.k; },
    desk(x, y) { setMode('lab'); const ok = labToggle(x, y); draw(); return { ok, desks: L.ex.size, start: L.B.d[ST[G.i].s.x + ST[G.i].s.y * ST[G.i].w] }; },
    get s() { const st = ST[G.i]; return { stage: G.i + 1, mode, phase: G.phase, started: G.started, t: r2(G.t), limit: st.limit, meter: Math.round(clamp(G.t / st.limit, 0, 1) * 1000) / 10, x: G.x, y: G.y, sp: G.sp, spName: SPN[G.sp], steps: G.steps, scold: G.scold, slip: G.slip, frz: r2(G.frz), last: G.last, rec: REC.map(r => r && { time: r.time, stars: r.stars, steps: r.steps }), cs: r2(cs), cw: r2(CW), ch: r2(CH), ov: $('tiOv').hidden ? '' : $('tiOvT').textContent, msg: $('tiMsg').textContent, hud: $('tiPct').textContent + ' ' + $('tiLeft').textContent, share: shareText(), fx: fx.length, reducedMotion: RM }; },
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


def build():
    url = f"{BASE}/sims/{SLUG}/"
    og_t = OG_T.replace("\n", "")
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
    body = (BODY.replace("__T1__", str(K["T"][0])).replace("__T2__", str(K["T"][1])).replace("__T3__", str(K["T"][2]))
            .replace("__S3__", f"{K['S3'] * 100:.0f}").replace("__S2__", f"{K['S2'] * 100:.0f}"))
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
    <p class="sm-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead">{esc(LEAD)}</p>
    <p class="sm-note" style="font-weight:400">{esc(NOTE)}</p>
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
    for n, (i, lim) in enumerate(zip(INFO, LIMIT)):
        print(f"stage{n + 1} {i['w']}x{i['h']} few={i['few']}({i['few_t']}s) fast={i['fast_n']}({i['fast_t']}s) limit={lim}s "
              f"best/limit={i['fast_t'] / lim:.2f} walk={i['few'] * K['T'][0]:.1f}s hayaaruki={i['few'] * K['T'][1]:.1f}s")
