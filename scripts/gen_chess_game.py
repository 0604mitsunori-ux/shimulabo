# -*- coding: utf-8 -*-
"""チェス シミュレーター（2026-12-22・リクエスト「チェスみたいな作って」「チェス作って」）
   sims/chess-game/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_chess_game.py
   ①コンピューターと対戦（5段階） ②1台で2人 ③うごきかた道場（10課） ④チェックメイト問題（1手・2手 10問） ⑤頭の中（ミニマックスとアルファベータの実験）。
   ・ルールは全部入り（キャスリング・アンパッサン・昇格・ステイルメイト・同じ形3回・50手・駒不足）。合法手の数は perft で確かめる（PERFT の表。ページの __t.perft でも試せる）。
   ・問題の答えがただ1つかは、ENGINE の mates() で全部の手を読んで確かめたもの。
   ・駒の絵は render_pieces() が式から描く（外部の素材なし）。はじめの1回だけ1〜2分かかり、できた絵は一時フォルダーにおいて使い回す。
   ・計算は Blob の Web Worker。段の強さ・点数のつけ方などは、このページで決めた設定（めやす）。"""
import base64, hashlib, html as H, io, json, math, os, pickle, sys, tempfile

if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "chess-game"
NAME = "チェス シミュレーター"
CAT = "あそぶ・実験"
REQ = ["チェスみたいな作って", "チェス作って"]   # 読者のリクエスト（原文のまま）
TITLE = "チェス シミュレーター｜ルールを覚えながら遊べる無料チェス（5段階・2人対戦・詰め問題）＆コンピューターの読みが見える｜シミュラボ"
DESC = ("はじめてでも、光る駒をタップするだけで遊べる無料のチェス。コンピューターとの対戦は5段階、1台で2人対戦もできます。"
        "駒ごとの「うごきかた道場」、1手・2手のチェックメイト問題、理由つきのヒント、待ったもあり。"
        "コンピューターが何手先まで・何通り読んだかを枝分かれの絵で見せ、ミニマックスとアルファベータで読む数がどれだけ減るかを、実際の数でくらべられます。")
OG_T = "チェス\nシミュレーター"
OG_D = "光る駒をタップして、はじめてのチェス。5段階のコンピューターと勝負！ 相手が何手先まで読んでいるか、頭の中も見えます。"
H1 = "チェス<br>シミュレーター"
LEAD = ("チェスは、相手のキングを「どこへもにげられない形」（チェックメイト）にしたら勝ちのゲームです。"
        "光っている駒をタップすると、動ける所が出ます。ルールは、指しながら覚えられます。")
NOTE = ("このシミュレーターは、2件のリクエストにこたえて作りました。ルールは、国際チェス連盟（FIDE）の「Laws of Chess」で確かめています。"
        "コンピューターの強さの段と、点数のつけ方は、このページで決めた設定（めやす）です。")

K = dict(ELEV=56, PELEV=41, SPX=118, SW=118, SH=200, SB=160, MS5=1300,
         PT=[0, 1, 3, 3, 5, 9, 0],          # 駒の点数のめやす。Shannon (1950) に「およそ 9, 5, 3, 3, 1」とある
         LVS=["", "はじめて", "やさしい", "ふつう", "つよい", "とても強い"],
         HOW=["", "前に1つ（さいしょだけ2つ）。取るのは、ななめ前。", "L字にジャンプ。ほかの駒をとびこせます。", "ななめに、どこまでも。", "たて・よこに、どこまでも。", "たて・よこ・ななめに、どこまでも。", "まわり8マスに1つずつ。取られる所には行けません。"])
LABP = dict(start="rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
            mid="r4rk1/1pp1qppp/p1np1n2/2b1p1B1/2B1P1b1/P1NP1N2/1PP1QPPP/R4RK1 w - - 0 10",
            end="8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1")
# 答え合わせ：手数ごとの局面の数（Chess Programming Wiki「Perft Results」。このページのエンジンで数えて、すべて同じになった）
PERFT = [("はじめの形", [20, 400, 8902, 197281]), ("有名なテスト用の形（Kiwipete）", [48, 2039, 97862, 4085603]),
         ("まん中の戦い（このページの実験の形）", [46, 2079, 89890, 3894594]), ("のこり少ない形（このページの実験の形）", [14, 191, 2812, 43238])]
# 実験の結果（このページのエンジンで数えた数。とちゅうの形もふくむ）：(ぜんぶ, アルファベータ, アルファベータ＋よい順)
LABN = {"start": {2: (421, 144, 80), 3: (9323, 1388, 1021), 4: (206604, 12914, 2629)},
        "mid": {2: (2126, 1302, 182), 3: (92016, 18874, 4358), 4: (3986610, 269602, 18756)}}

DOJO = [
    dict(id="r", n="ルーク", i="wR", f="8/8/8/8/8/8/8/R7 w - - 0 1", st=["a6", "f6", "f2"], t="ルークで、星を3つ集めよう。", h="ルークは、たてと横に、どこまでも進めます。"),
    dict(id="b", n="ビショップ", i="wB", f="8/8/8/8/8/8/8/2B5 w - - 0 1", st=["g5", "e7", "b4"], t="ビショップで、星を3つ集めよう。", h="ななめに、どこまでも進めます。ずっと同じ色のマスだけを通ります。"),
    dict(id="q", n="クイーン", i="wQ", f="8/8/8/8/8/8/8/3Q4 w - - 0 1", st=["d6", "g3", "a3", "a8"], t="クイーンで、星を4つ集めよう。", h="ルークとビショップを合わせた動き。いちばん強い駒です。"),
    dict(id="n", n="ナイト", i="wN", f="8/8/8/8/8/8/8/6N1 w - - 0 1", st=["f3", "e5", "c4", "d6"], t="ナイトで、星を4つ集めよう。", h="「2つ進んで、横に1つ」のL字にとびます。"),
    dict(id="k", n="キング", i="wK", f="8/8/8/8/7r/8/8/4K3 w - - 0 1", st=["g3", "h4", "g5"], t="キングで、黒のルークを取って進もう。", h="キングは1マスずつ。黒のルークのとどく列（よこ4段目・たてh）には、入れません。"),
    dict(id="p", n="ポーン", i="wP", f="8/8/3n4/2p5/8/8/1P6/8 w - - 0 1", st=["c5", "d6"], pro=1, t="ポーンで2つ取って、一番奥まで進もう。", h="前に1つ（さいしょだけ2つ）。取るときだけ、ななめ前です。"),
    dict(id="ck", n="チェック", i="bR", f="4r1k1/8/8/1B6/8/8/3N4/4K3 w - - 0 1", k="check", t="チェックされた！ 3つの守り方を見つけよう。", h="ルークがキングをねらっています。にげる・間に入れる・取る。"),
    dict(id="cs", n="キャスリング", i="wK", f="4k3/8/8/8/8/8/PPP2PPP/R3K2R w KQ - 0 1", k="castle", t="キャスリングをしてみよう。", h="キングを、右か左へ2マス。ルークもいっしょに動く、特別な手です。"),
    dict(id="ep", n="アンパッサン", i="wP", f="4k3/3p4/8/4P3/8/8/8/4K3 b - - 0 1", k="ep", pre="d7d5", t="アンパッサンで取ってみよう。", h="黒のポーンが、いま2マス進んで横に来ました。すぐ次の手だけ、取れます。"),
    dict(id="sm", n="メイトの形", i="wQ", f="7k/8/6K1/8/8/8/8/5Q2 w - - 0 1", k="mate", t="1手でチェックメイトにしよう。", h="チェックしないで動けなくすると「ステイルメイト」＝引き分け。気をつけて！"),
]
# 答えのはじめの手が、ただ1つであることを、全部の手を読んで確かめた（2手の問題は、相手のどのにげ方にも、とどめが1つだけ）
PUZ = [
    dict(id="a1", n=1, f="6k1/5ppp/8/8/8/8/5PPP/3R2K1 w - - 0 1", h="キングの前を、自分のポーンがふさいでいます。", a="一番奥の段でしとめる、とてもよく出る形です。"),
    dict(id="a2", n=1, f="7k/8/5K2/8/8/8/6Q1/8 w - - 0 1", h="キングとクイーンで力を合わせます。", a="クイーンのうしろにキングがいるので、取られません。"),
    dict(id="a3", n=1, f="6rk/6pp/8/6N1/8/8/8/6K1 w - - 0 1", h="黒のキングのまわりは、味方の駒でいっぱいです。", a="とびこせるナイトだから、できる形です。"),
    dict(id="a4", n=1, f="8/8/p1K5/k7/p7/1PPq4/1R6/8 w - - 0 1", h="クイーンをとられそう…でも、いちばん小さい駒が決め手。", a="ポーン1つでチェックメイト。"),
    dict(id="a5", n=1, f="8/pP6/k7/p7/1Rr5/2b2N2/8/7K w - - 0 1", h="変身するなら、いつもクイーン？", a="ナイトに変身したから、チェックメイトになりました。クイーンだと、にげられます。"),
    dict(id="b1", n=2, f="3k4/8/1p3p2/R7/6R1/8/8/1K6 w - - 0 1", h="ルーク2つで、はしごのように。まず、にげ道の段をふさぎます。", a="1つが道をふさぎ、もう1つがしとめます。"),
    dict(id="b2", n=2, f="1k6/2p5/3N4/8/6K1/8/5Q2/8 w - - 0 1", h="ナイトが見はっているマスを、クイーンのたどり着く所に。", a="ナイトに守られたクイーンは、キングでは取れません。"),
    dict(id="b3", n=2, f="7k/5p1p/8/6K1/8/R7/8/7R w - - 0 1", h="チェックをいそがない。しずかな1手から。", a="キングも、はたらく駒です。"),
    dict(id="b4", n=2, f="4n2k/8/5p1p/3Q4/8/8/8/3BK3 w - - 0 1", h="クイーンの後ろに、ななめの味方をならべると？", a="うしろのビショップが、クイーンを守っています。"),
    dict(id="b5", n=2, f="7k/2R5/6pp/7N/8/8/8/K7 w - - 0 1", h="ナイトは、キングのにげ道と、ルークのとなりを同時に守れます。", a="ナイトがルークを守り、にげ道もふさぎました。"),
]

# ---------- 駒の絵：立体を式（距離の関数）で作り、光をあてて描く（レイマーチング）。外部の素材は使っていない ----------
ELEV = 41.0                 # 設定：駒を見下ろす角度（度）。盤（52度）より少しねかせて、形を見分けやすくしている
SPX = 118                   # 1マスの横はばにあたる絵の点の数
SW, SH, SBASE = 118, 200, 160   # 絵の大きさ（点）と、駒の足もとの中心の高さ
LIGHT = (-0.60, 0.36, 1.05)     # 光の向き（左・少し手前・上）


def _profile(pts, n=6):
    """(半径, 高さ) の点を、なめらかな曲線でつなぐ。None の前後は角にする"""
    import numpy as np
    out, seg = [], []
    def flush(s):
        if len(s) < 3: out.extend(s); return
        P = np.array([s[0]] + s + [s[-1]], float)
        for i in range(1, len(P) - 2):
            for k in range(n):
                t = k / n; a, b, c, d = P[i - 1], P[i], P[i + 1], P[i + 2]
                out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
        out.append(tuple(P[-2]))
    for p in pts:
        if p is None: flush(seg); seg = [seg[-1]]
        else: seg.append(p)
    flush(seg)
    return [(max(0.0, r), z) for r, z in out]


def _poly_sdf(poly, xs, ys):
    """多角形までの距離（中がマイナス）を、方眼の上で計算しておく"""
    import numpy as np
    X, Y = np.meshgrid(xs, ys); d = np.full(X.shape, 1e9); ins = np.zeros(X.shape, bool); n = len(poly)
    for i in range(n):
        (ax, ay), (bx, by) = poly[i], poly[(i + 1) % n]; ex, ey = bx - ax, by - ay; L = ex * ex + ey * ey
        if L < 1e-14: continue
        t = np.clip(((X - ax) * ex + (Y - ay) * ey) / L, 0, 1); d = np.minimum(d, (X - ax - t * ex) ** 2 + (Y - ay - t * ey) ** 2)
        c = (ay > Y) != (by > Y)
        with np.errstate(divide="ignore", invalid="ignore"): ins ^= c & (X < (bx - ax) * (Y - ay) / (by - ay + 1e-300) + ax)
    return np.where(ins, -1, 1) * np.sqrt(d)


class _Grid:
    def __init__(s, poly, x0, x1, y0, y1, n=420):
        import numpy as np
        s.b = (x0, x1, y0, y1); s.nx = n; s.ny = int(n * (y1 - y0) / (x1 - x0)); s.g = _poly_sdf(poly, np.linspace(x0, x1, s.nx), np.linspace(y0, y1, s.ny))
    def __call__(s, x, y):
        import numpy as np
        x0, x1, y0, y1 = s.b; cx, cy = np.clip(x, x0, x1), np.clip(y, y0, y1); u = (cx - x0) / (x1 - x0) * (s.nx - 1.001); v = (cy - y0) / (y1 - y0) * (s.ny - 1.001)
        i, j = u.astype(int), v.astype(int); fu, fv = u - i, v - j; g = s.g
        return (g[j, i] * (1 - fu) + g[j, i + 1] * fu) * (1 - fv) + (g[j + 1, i] * (1 - fu) + g[j + 1, i + 1] * fu) * fv + np.hypot(x - cx, y - cy)


BASE_P = [(0, 0), (.355, 0), None, (.375, .02), (.38, .06), (.355, .105), None, (.315, .115), None, (.325, .15), (.30, .19), None, (.265, .20)]
PROFILES = {
    "P": BASE_P + [None, (.20, .27), (.145, .38), (.125, .50), None, (.205, .525), (.215, .55), (.195, .575), None, (.11, .59), None, (.165, .635), (.192, .71), (.165, .79), (.10, .845), (0, .868)],
    "R": BASE_P + [None, (.225, .28), (.20, .42), (.19, .60), (.20, .70), None, (.265, .74), (.275, .765), (.265, .785), None, (.262, .80), (.27, .98), None, (.185, .98), None, (.18, .87), None, (0, .86)],
    "B": BASE_P + [None, (.20, .29), (.145, .44), (.12, .64), (.115, .74), None, (.215, .765), (.225, .79), (.20, .815), None, (.125, .835), (.13, .86), None, (.175, .92), (.195, .99), (.17, 1.08), (.11, 1.17), (.05, 1.225), None, (.055, 1.235), (.066, 1.27), (.045, 1.31), (0, 1.325)],
    "Q": BASE_P + [None, (.215, .29), (.155, .46), (.125, .70), (.12, .86), None, (.225, .89), (.235, .915), (.215, .94), None, (.135, .96), (.14, .99), None, (.17, 1.08), (.235, 1.25), (.25, 1.27), None, (.20, 1.27), None, (.17, 1.25), (.10, 1.30), (.06, 1.325), None, (.07, 1.34), (.075, 1.375), (.05, 1.42), (0, 1.435)],
    "K": BASE_P + [None, (.225, .30), (.165, .48), (.135, .72), (.13, .90), None, (.235, .93), (.245, .955), (.225, .98), None, (.145, 1.0), (.15, 1.03), None, (.18, 1.12), (.225, 1.27), None, (.235, 1.285), (.225, 1.31), None, (.17, 1.335), (.07, 1.365), (.06, 1.38), (0, 1.385)],
    "N": BASE_P + [None, (.25, .235), (.21, .27), None, (0, .28)],
}
# 馬の頭の横顔（x は前がプラス）
HORSE = [(-.21, .22), (-.245, .40), (-.255, .60), (-.225, .80), (-.165, .96), (-.085, 1.07), (-.02, 1.09), (.04, 1.085), (.085, 1.05), (.15, .985), (.22, .87), (.285, .775), (.325, .72), (.335, .665), (.30, .61), (.25, .60), (.225, .625), None, (.19, .615), (.12, .645), (.055, .655), (.03, .62), (.075, .54), (.14, .44), (.185, .33), (.21, .22)]


HORSE = [q and (q[0] * 1.13 + .01, .22 + (min(q[1], 1.075) - .22) * 1.10) for q in HORSE]


def _shape(kind):
    import numpy as np
    prof = _profile(PROFILES[kind]); poly = prof + [(-r, z) for r, z in reversed(prof)]; G = _Grid(poly, -.45, .45, -.05, 1.5)
    smin = lambda a, b, k: np.minimum(a, b) - np.maximum(k - np.abs(a - b), 0) ** 2 / (4 * k)
    smax = lambda a, b, k: -smin(-a, -b, k)
    box = lambda x, y, z, a, b, c, r: np.sqrt(np.maximum(np.abs(x) - a + r, 0) ** 2 + np.maximum(np.abs(y) - b + r, 0) ** 2 + np.maximum(np.abs(z) - c + r, 0) ** 2) + np.minimum(np.maximum(np.maximum(np.abs(x) - a, np.abs(y) - b), np.abs(z) - c) + r, 0) - r
    if kind == "N":
        hp = _profile(HORSE, 7); H2 = _Grid(hp, -.6, .6, .1, 1.4)
        def f(x, y, z):
            d = G(np.hypot(x, y), z); q = H2(x, z)
            hw = np.interp(z, [.2, .45, .75, .95, 1.1, 1.3], [.235, .20, .175, .15, .13, .11]) - np.clip(x - .05, 0, .3) * .22   # 首は太く、鼻先は細く
            k = .10; ay = np.abs(y); h = np.sqrt(np.maximum(q + k, 0) ** 2 + np.maximum(ay - hw + k, 0) ** 2) + np.minimum(np.maximum(q + k, ay - hw + k), 0) - k
            x0, z0 = (x - .01) / 1.13, .22 + (z - .22) / 1.10
            w = np.clip((-.02 - x0) / .10, 0, 1) * np.clip((z0 - .3) / .15, 0, 1); h = h + w * .013 * np.cos((z0 + x0 * .55) * 62)      # たてがみのみぞ
            ex, ez = x0 + .015, z0 - 1.10; ear = np.sqrt((ex / .046) ** 2 + ((ay - .062 + ez * .12) / .034) ** 2 + (ez / .105) ** 2); ear = (ear - 1) * .032; h = smin(h, ear, .02)
            ch = np.sqrt((x0 - .09) ** 2 + ((z0 - .80) / 1.15) ** 2 + (ay - .055) ** 2) - .118; h = smin(h, ch, .05)                     # ほお
            eye = np.sqrt((x0 - .125) ** 2 + (z0 - .93) ** 2 + (ay - .125) ** 2); h = smax(h, -(eye - .040), .02); h = np.minimum(h, np.sqrt((x0 - .12) ** 2 + (z0 - .93) ** 2 + (ay - .108) ** 2) - .029)
            nos = np.sqrt((x0 - .285) ** 2 + (z0 - .705) ** 2 + (ay - .10) ** 2) - .026; h = smax(h, -nos, .015)
            mo = np.maximum(np.abs((z0 - .655) - (x0 - .25) * .25) - .008, np.maximum(.19 - x0, .045 - ay)); h = np.maximum(h, -mo)
            return smin(d, h, .035) * .72
        return f
    def f(x, y, z):
        r = np.hypot(x, y); d = G(r, z); a = np.arctan2(y, x)
        if kind == "R":
            for k in range(3):
                t = np.pi / 3 * k + .26; u = np.abs(x * np.sin(t) - y * np.cos(t)); d = smax(d, -np.maximum(u - .048, .885 - z), .012)
        if kind == "Q":
            n = 9; w = np.abs(((a / (2 * np.pi) * n) % 1) - .5) * 2; d = smax(d, np.where(r > .155, z - (1.205 + w * .085), -1), .012)
        if kind == "B":
            q = np.maximum(np.abs((x * .80 - (z - 1.09) * .60)) - .016, .02 - x * .6 - (z - 1.09) * .8); d = smax(d, -q, .008)
        if kind == "K":
            c = np.minimum(box(x, y, z - 1.49, .046, .04, .13, .014), box(x, y, z - 1.505, .115, .04, .044, .014)); d = smin(d, c, .015)
        return d * (.8 if kind in "RQB" else .95)
    return f


def _render_kind(kind):
    """1種類の駒の、白黒と影の絵を作る。 {名前: WebP の bytes}"""
    import numpy as np
    from PIL import Image, ImageFilter
    SS = 2; W, Hh = SW * SS, SH * SS; ppu = SPX * SS; el = math.radians(ELEV); ce, se = math.cos(el), math.sin(el)
    Ld = np.array(LIGHT); Ld = Ld / np.linalg.norm(Ld)   # x 右・y 手前・z 上
    out = {}
    fwd = np.array([0, -ce, -se]); up = np.array([0, -se, ce])   # カメラの向き・画面の上
    X, Y = np.meshgrid(np.arange(W) + .5, np.arange(Hh) + .5); sx = (X - W / 2) / ppu; sy = (SBASE * SS - Y) / ppu
    F0 = _shape(kind)
    for col in ("w", "b"):
        if kind == "N": rot = math.radians(150 if col == "w" else 30)   # 白は左、黒は右を向く（少しこちら向き）
        elif kind == "B": rot = math.radians(50)
        elif kind == "K": rot = math.radians(14)
        else: rot = math.radians(8)
        cr, sr = math.cos(rot), math.sin(rot)
        F = lambda x, y, z: F0(x * cr + y * sr, -x * sr + y * cr, z)
        o = np.stack([sx, sy * up[1], sy * up[2]], -1) - fwd * 3.0; o = o.reshape(-1, 3)
        t = np.full(len(o), 1.0); act = np.arange(len(o)); hit = np.zeros(len(o), bool)
        for _ in range(110):
            p = o[act] + fwd * t[act, None]; d = F(p[:, 0], p[:, 1], p[:, 2]); t[act] += d; h = d < .0009; hit[act[h]] = True; act = act[~h & (t[act] < 5.2)]
            if not len(act): break
        idx = np.where(hit)[0]; P = o[idx] + fwd * t[idx, None]; e = .0022
        N = np.stack([F(P[:, 0] + e, P[:, 1], P[:, 2]) - F(P[:, 0] - e, P[:, 1], P[:, 2]), F(P[:, 0], P[:, 1] + e, P[:, 2]) - F(P[:, 0], P[:, 1] - e, P[:, 2]), F(P[:, 0], P[:, 1], P[:, 2] + e) - F(P[:, 0], P[:, 1], P[:, 2] - e)], -1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
        def shadow(P0, k):
            tt = np.full(len(P0), .02); sh = np.ones(len(P0)); al = np.arange(len(P0))
            for _ in range(46):
                q = P0[al] + Ld * tt[al, None]; d = F(q[:, 0], q[:, 1], q[:, 2]); sh[al] = np.minimum(sh[al], np.clip(k * d / tt[al], 0, 1)); tt[al] += np.maximum(d, .012); al = al[(sh[al] > .01) & (tt[al] < 2)]
                if not len(al): break
            return sh
        sh = shadow(P + N * .022, 8); ao = np.ones(len(P))
        for k_, w_ in ((.03, 6), (.08, 2.6), (.17, 1.2)): q = P + N * k_; ao -= np.clip(k_ - F(q[:, 0], q[:, 1], q[:, 2]), 0, 1) * w_ * .8
        ao *= np.clip(.55 + P[:, 2] * 1.6, 0, 1); ao = np.clip(ao, .16, 1)     # 足もとは盤のかげになる
        V = -fwd; ndl = np.clip(N @ Ld, 0, 1); hv = (Ld + V) / np.linalg.norm(Ld + V); ndh = np.clip(N @ hv, 0, 1); ndv = np.clip(N @ V, 0, 1); R_ = 2 * (N @ V)[:, None] * N - V
        ring = .5 + .5 * np.sin((P[:, 0] * 9 + np.sin(P[:, 2] * 5) * .6 + np.hypot(P[:, 0] - .3, P[:, 1] + .5) * 44)); fine = .5 + .5 * np.sin(P[:, 2] * 21 + P[:, 0] * 60 + np.sin(P[:, 1] * 37) * 2)
        if col == "w": a = np.array([.86, .66, .40]) * (1 - .10 * ring[:, None] - .05 * fine[:, None]); amb = np.array([.21, .24, .33]); sunc = np.array([1.12, 1.0, .82]); spw = .42; shin = 46; env = .13
        else: a = np.array([.034, .016, .012]) * (1 + .5 * ring[:, None]); amb = np.array([.50, .55, .72]); sunc = np.array([2.2, 1.8, 1.45]); spw = .85; shin = 60; env = .15
        wrap = np.clip((N @ Ld + .25) / 1.25, 0, 1) ** 1.4
        c = a * (sunc * ((ndl * .8 + wrap * .2) * (.10 + .90 * sh))[:, None] + amb * (ao * (.55 + .45 * N[:, 2]))[:, None])
        c += np.array([1, .95, .85]) * (spw * ndh ** shin * sh)[:, None]
        win = np.exp(-(((R_[:, 0] + .45) / .22) ** 2 + ((R_[:, 1] - .15) / .5) ** 2)) * (R_[:, 2] > 0); fr = .06 + .94 * (1 - ndv) ** 4
        c += np.array([.85, .92, 1.0]) * ((win * env * .9 + fr * env * np.clip(.35 + .65 * R_[:, 2], 0, 1)) * ao)[:, None]
        bounce = np.clip(-N[:, 2], 0, 1) * .10; c += np.array([.5, .3, .16]) * (bounce * (1 if col == "w" else .18))[:, None]
        c = c * (1 + c * .12) / (1 + c * .55) * 1.25; c = np.clip(c, 0, 1) ** (1 / 2.2); c = c ** 1.18 * np.array([1.03, 1.0, .93]) if col == "w" else c ** 1.5 * np.array([1.05, .98, .98])
        c = np.clip(c, 0, 1)
        im = np.zeros((len(o), 4)); im[idx, :3] = c; im[idx, 3] = 1; im = im.reshape(Hh, W, 4)
        pm = im.copy(); pm[..., :3] *= pm[..., 3:]; pm = pm.reshape(SH, SS, SW, SS, 4).mean((1, 3)); al = pm[..., 3:]; rgb = np.where(al > 0, pm[..., :3] / np.maximum(al, 1e-6), 0)
        I = Image.fromarray((np.concatenate([rgb, al], -1) * 255 + .5).astype("uint8"), "RGBA"); b = io.BytesIO(); I.save(b, "WEBP", quality=90, alpha_quality=95, method=6); out[col + kind] = b.getvalue()
        if col == "b" and kind != "N": continue
        # 盤に落ちる影（同じ光・同じ見下ろす角度で）
        gw, gh, gs = 120, 100, 46; se2 = math.sin(math.radians(52)); gx, gy = np.meshgrid((np.arange(gw) + .5 - 40) / gs, (np.arange(gh) + .5 - 60) / gs / se2); G0 = np.stack([gx, gy, np.zeros_like(gx) + .001], -1).reshape(-1, 3)
        s = shadow(G0, 5); dc = F(G0[:, 0], G0[:, 1], np.full(len(G0), .03)); s = np.minimum(s, np.clip(.25 + dc * 5, 0, 1)); A = ((1 - s).reshape(gh, gw) * 255).astype("uint8"); m = Image.fromarray(A).filter(ImageFilter.GaussianBlur(1.4)); z = Image.merge("RGBA", [Image.new("L", m.size, v) for v in (18, 8, 4)] + [m]); b = io.BytesIO(); z.save(b, "WEBP", quality=70, method=6); out["s" + (col if kind == "N" else "") + kind] = b.getvalue()
    return out


def render_pieces():
    from concurrent.futures import ProcessPoolExecutor
    out = {}
    with ProcessPoolExecutor(6) as ex:
        for d in ex.map(_render_kind, "PNBRQK"): out.update(d)
    return out


def pieces():
    """駒の絵。作るのに1〜2分かかるので、式が同じあいだは一時フォルダーの絵を使い回す"""
    import inspect
    src = "".join(inspect.getsource(f) for f in (_profile, _poly_sdf, _shape, _render_kind)) + repr((ELEV, SPX, SW, SH, SBASE, LIGHT, PROFILES, HORSE))
    p = os.path.join(tempfile.gettempdir(), "simulab_chess_" + hashlib.md5(src.encode()).hexdigest()[:12] + ".pkl")
    if os.path.isfile(p): return pickle.load(open(p, "rb"))
    d = render_pieces(); pickle.dump(d, open(p, "wb")); return d


FAQ = [
    ("チェスのルールを知らなくても遊べますか？", "はい。光っている駒をタップすると、動ける所が緑の丸で出ます。取られそうなマスは赤い「!」で教えます。駒ごとの動きは「うごきかた道場」で練習できます。"),
    ("いちばん弱いコンピューターには、はじめてでも勝てますか？", "勝てるように作っています。レベル1は1手先しか読まず、半分より多くは、わざとでたらめに指します。「ヒント」と「待った」も、何回でも使えます。"),
    ("引き分けになるのは、どんなときですか？", "チェックされていないのに動ける手がない「ステイルメイト」、どちらもチェックメイトにできない駒不足、同じ形が3回、50手ずつ駒もポーンも動きがないとき、の4つです。正式なルールでは、同じ形3回と50手は、選手が申し出て引き分けになります。このページでは、自動で引き分けにしています。"),
    ("アンパッサンとは何ですか？", "相手のポーンが、はじめの所から2マス進んで、自分のポーンの横に来たとき、「1マスだけ進んだ」と考えて、ななめに取れる手です。すぐ次の手でしか、できません。"),
    ("コンピューターは、どうやって手を決めているのですか？", "「自分がこう指す、相手がこう返す」と先の形を枝のように調べ、行き着いた形に点数をつけます。相手はいちばん困る返しをする、と考えて、点数がいちばん高い手をえらびます。この考え方をミニマックスといいます。"),
    ("アルファベータとは何ですか？", f"答えを変えずに、読む数をへらす工夫です。「前に見つけた手より良くならない」とわかった枝は、とちゅうで切ります。はじめの形から4手先まで読むと、全部では{LABN['start'][4][0]:,}通り、よい順にならべたアルファベータなら{LABN['start'][4][2]:,}通りでした（このページで数えた数）。"),
]
REL = [("maze-ai", "🧭", "迷路をAIが解く 探索アルゴリズム対決"), ("ai-gakushu-nn", "🧠", "AIが学習するようすを見る"), ("sort-visualizer", "📊", "ならべかえ（ソート）の見える化"),
       ("simon-game", "🟢", "順番記憶ゲーム"), ("shunkan-kioku", "⚡", "瞬間記憶テスト"), ("machigai-sagashi", "🔍", "間違い探しゲーム")]
QUIZ = [
    ("問1　キングがねらわれていて、にげる・ふせぐ・取るの、どれもできない形を何という？", "<b>チェックメイト</b>。その時点で、ゲームは終わりです。"),
    ("問2　キングはねらわれていないのに、動ける手が1つもない。勝ち？ 負け？", "<b>引き分け</b>（ステイルメイト）。勝っているほうは、とくに注意です。"),
    ("問3　はじめの形で、白がえらべる手は何通り？", "<b>20通り</b>。ポーンが16通り、ナイトが4通りです。"),
    ("問4　アルファベータで枝を切ると、答え（点数）は変わる？", "<b>変わりません</b>。「もう良くならない」とわかった所だけを切るからです。"),
]


def piece_table(P):
    rows = [("wK", "キング", "1つ", "—", "まわり8マスに1つずつ"), ("wQ", "クイーン", "1つ", "9", "たて・よこ・ななめに、どこまでも"), ("wR", "ルーク", "2つ", "5", "たて・よこに、どこまでも"), ("wB", "ビショップ", "2つ", "3", "ななめに、どこまでも"), ("wN", "ナイト", "2つ", "3", "L字にジャンプ。駒をとびこせる"), ("wP", "ポーン", "8つ", "1", "前に1つ（さいしょだけ2つ）。取るときは、ななめ前")]
    b = "".join(f'<tr><td class="pcs"><img alt="" loading="lazy" width="35" height="60" src="{P[i]}"><b>{n}</b></td><td>{c}</td><td>{p}</td><td>{h}</td></tr>' for i, n, c, p, h in rows)
    return f'<div class="tbl-scroll"><table><thead><tr><th>駒</th><th>はじめの数</th><th>点数のめやす</th><th>動き</th></tr></thead><tbody>{b}</tbody></table></div>'


def lab_table():
    b = ""
    for k, nm in (("start", "はじめの形"), ("mid", "まん中の戦い")):
        for d, (a, x, y) in LABN[k].items(): b += f'<tr><td>{nm}・{d}手先</td><td class="n">{a:,}</td><td class="n">{x:,}（{x / a * 100:.1f}%）</td><td class="n">{y:,}（{y / a * 100:.1f}%）</td></tr>'
    return f'<div class="tbl-scroll"><table><thead><tr><th>形と深さ</th><th>ぜんぶ読む</th><th>アルファベータ</th><th>よい順にならべて</th></tr></thead><tbody>{b}</tbody></table></div>'


def perft_table():
    b = "".join("<tr><td>" + n + "</td>" + "".join(f'<td class="n">{x:,}</td>' for x in v) + "</tr>" for n, v in PERFT)
    return f'<div class="tbl-scroll"><table><thead><tr><th>形</th><th>1手</th><th>2手</th><th>3手</th><th>4手</th></tr></thead><tbody>{b}</tbody></table></div>'


def article(P):
    S = LABN["start"][4]; M = LABN["mid"][4]
    return f"""
<h2>答え：キングを「にげられない形」にしたら勝ち</h2>
<p>自分の番に、駒を1つ動かします。相手のキングをねらうことを<b>チェック</b>といいます。チェックされたら、次の手で必ず守らなければいけません。守る方法が1つもないとき、<b>チェックメイト</b>で勝負が決まります。</p>
<ul><li><b>にげる</b>：キングを、ねらわれていないマスへ動かす</li><li><b>ふせぐ</b>：間に、別の駒を入れる（ナイトのチェックは、ふせげません）</li><li><b>取る</b>：ねらってきた駒を取る</li></ul>
<h3>駒の動きと、点数のめやす</h3>
{piece_table(P)}
<p>点数は、取りかえっこが得かどうかを考えるための、めやすです。勝ち負けは点数では決まりません。クロード・シャノンが1950年に書いた、コンピューターにチェスをさせる論文にも、「クイーン・ルーク・ビショップ・ナイト・ポーンは、およそ9・5・3・3・1」とあります。</p>

<h2>あそび方</h2>
<ol>
<li>自分の駒をタップします。駒がうき上がり、動ける所が光ります。</li>
<li>行きたい所をタップします（指やマウスで、そのまま運んでもOK）。</li>
<li>赤い「!」は、そこへ行くと取られて損をしそうなマスです。</li>
<li>こまったら「ヒント」。いい手と、その理由が出ます。失敗したら「待った」で、もどせます。</li>
</ol>
<p>パソコンでは、盤をえらんでから、矢印キーとEnterでも動かせます。</p>

<h2>はじめに知っておきたい、特別なルール</h2>
<h3>キャスリング</h3>
<p>キングが横に2マス動き、その方向のルークが、キングのとびこえたマスに入ります。これで1手です。次のときは、できません。</p>
<ul><li>そのキングか、そのルークが、もう動いたことがある</li><li>間に駒がある</li><li>いまチェックされている。または、キングの通るマスや、着くマスがねらわれている</li></ul>
<h3>アンパッサン</h3>
<p>相手のポーンが2マス進んで、自分のポーンの横に来たら、そのうしろのマスへななめに進んで取れます。すぐ次の手だけです。</p>
<h3>昇格（プロモーション）</h3>
<p>ポーンが一番奥の段に着いたら、クイーン・ルーク・ビショップ・ナイトのどれかに変わります。取られた駒の数とは関係なく、えらべます。</p>
<h3>引き分け</h3>
<p>ステイルメイト（チェックされていないのに、動ける手がない）と、どちらもチェックメイトにできない形は、すぐに引き分けです。同じ形が3回出たときと、50手ずつ「駒を取る手」も「ポーンの手」もなかったときは、正式なルールでは選手が申し出ると引き分けになります。<b>このページでは、自動で引き分けにします</b>。</p>

<h2>コンピューターの頭の中：枝を読んで、点数をつける</h2>
<p>コンピューターは「自分がこう指す → 相手がこう返す → 自分が…」と、先の形を枝分かれのように調べます。決めた深さまで来たら、駒の点数と置き場所で点をつけます。相手はこちらがいちばん困る返しをする、と考えて、点数がいちばん高い手をえらびます。これが<b>ミニマックス</b>です。</p>
<h3>枝は、あっという間にふえる</h3>
<p>はじめの形で白がえらべる手は20通り。1手ずつ指した後の形を数えると400通り、4手先では197,281通りです。シャノンの論文は、1つの場面でえらべる手をおよそ30通り、1局を40手とすると、全部の進み方は10の120乗（1のうしろに0が120こ）になる、と見積もりました。全部を読むことは、とてもできません。</p>
<h3>アルファベータは「もう負けている枝」を読まない</h3>
<p>手Aの点数が「+1」とわかったとします。次に手Bを読みはじめて、相手に「−3」にされる返しが1つ見つかったら、手Bはよくても −3 です。のこりの返しを読まなくても、手Aのほうが良いとわかります。だから、そこで枝を切ります。答えは、全部読んだときと同じです。</p>
<h3>実験の結果：同じ答えで、読む数だけがへる</h3>
{lab_table()}
<p>数は、とちゅうの形もふくめて、このページのプログラムで数えたものです。「まん中の戦い」を4手先まで読むと、全部では{M[0]:,}通り。アルファベータで{M[1]:,}通り、よさそうな手から先に読むと{M[2]:,}通りになり、およそ{M[0] / M[2]:.0f}分の1でした。<b>順番が良いほど、早く切れる</b>のがポイントです。</p>

<h2>5つのレベルは、どこがちがう？</h2>
<div class="tbl-scroll"><table><thead><tr><th>レベル</th><th>読む深さ</th><th>くせ</th></tr></thead><tbody>
<tr><td>1 はじめて</td><td>1手先</td><td>62%は、でたらめに指す。チェックメイトにできる手は、ほかに手があれば指さない</td></tr>
<tr><td>2 やさしい</td><td>1手先</td><td>46%は、でたらめに指す</td></tr>
<tr><td>3 ふつう</td><td>2手先</td><td>25%は、うっかり（でたらめ）に指す</td></tr>
<tr><td>4 つよい</td><td>4手先</td><td>ほとんど、いちばん良い手をえらぶ</td></tr>
<tr><td>5 とても強い</td><td>{K['MS5'] / 1000:.1f}秒で読めるだけ</td><td>いつも、いちばん良い手をえらぶ（はじめの4手だけ、少しばらける）</td></tr>
</tbody></table></div>
<p>決めた深さの先でも、駒の取り合いが終わるまでは、つづけて読みます。割合や深さは、すべてこのページの設定（めやす）です。人の実力（レーティング）とは、くらべていません。</p>

<h2>このチェスのルールは、正しい？ 数えて確かめました</h2>
<p>チェスのプログラムを作る人は、「この形から、何手か先までに、何通りの進み方があるか」を数えて、答え合わせをします（パーフトといいます）。キャスリングやアンパッサンを1つでもまちがえると、数がずれます。このページのプログラムで数えた数は、公開されている次の数と、すべて同じでした。</p>
{perft_table()}
<p>チェックメイト問題は、全部の手を読んで、答えのはじめの1手がただ1つであることを確かめました。</p>

<h2>チェスのクイズ</h2>
<div class="cg-quiz">{"".join(f"<details><summary>{q}</summary><p>{x}</p></details>" for q, x in QUIZ)}</div>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "国際チェス連盟（FIDE）Handbook E/01「Laws of Chess」（2023年1月1日から有効の版） " + a("https://handbook.fide.com/chapter/E012023") + " （駒の動き＝第3条、キャスリング＝3.8.2、アンパッサン＝3.7.3.1、昇格＝3.7.3.3、チェックメイト＝5.1.1、ステイルメイト＝5.2.1、チェックメイトにできない形＝5.2.2、同じ形3回＝9.2、50手＝9.3）",
    "日本チェス連盟「チェスのルール」 " + a("https://japanchess.org/chess_rule/") + " （日本語での用語：チェックメイト・キャスリングなど）",
    "Claude E. Shannon「Programming a Computer for Playing Chess」Philosophical Magazine, Ser.7, Vol.41, No.314（1950年3月） " + a("https://vision.unipv.it/IA1/ProgrammingaComputerforPlayingChess.pdf") + " （駒の点数のめやす 9・5・3・3・1、1つの場面でおよそ30通り、全部の進み方はおよそ10の120乗）",
    "Chess Programming Wiki「Perft Results」 " + a("https://www.chessprogramming.org/Perft_Results") + " （手数ごとの局面の数。答え合わせに使った）",
    "OEIS（オンライン整数列大辞典）A048987 " + a("https://oeis.org/A048987") + " （はじめの形からの数：20、400、8902、197281…）",
    "Chess Programming Wiki「Alpha-Beta」 " + a("https://www.chessprogramming.org/Alpha-Beta") + " （良い手を見のがさずに枝を切れること、順番が良いほどたくさん切れること）",
    "コンピューターの5つの段、置き場所の点数、「有利・不利」のめもり、星の数、読む時間は、このページで決めた設定（めやす）です。駒の絵は、このページのために、立体の式から計算して描いたものです。",
]

STAGE = r"""
<style>
.panel h2.cg-h{margin:26px 0 8px;padding:0;border:0;font-size:17px;letter-spacing:.02em;color:var(--ink);display:block}
.cg-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#f7ecd9;border:1.5px solid #d3ae74;border-radius:12px;padding:9px 13px;margin:12px 0 0;font-size:13.5px;line-height:1.6}
.cg-req b{color:#7d4316;font-size:12.5px;white-space:nowrap}
.cg-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px;overflow-wrap:anywhere}
.cg-note{font-size:13px;color:var(--ink-2);margin:8px 0 0;line-height:1.7}
.cg-tabs{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:4px;margin:0 0 10px;background:#eadcc4;border-radius:12px;padding:4px}
.cg-tabs button{border:0;background:transparent;border-radius:9px;font:inherit;font-weight:800;font-size:12px;line-height:1.3;color:#5b3a20;min-height:50px;padding:5px 1px;cursor:pointer}
.cg-tabs button span{display:block;font-size:17px;line-height:1.25}
.cg-tabs button.on{background:#5b2f1b;color:#fff;box-shadow:0 2px 5px rgba(60,25,8,.35)}
.cg-play{display:grid;gap:14px}
.cg-play>div{min-width:0}
.cg-stage{position:relative;border-radius:14px;overflow:hidden;background:#17332b;box-shadow:0 10px 26px rgba(30,14,5,.28)}
#cgMain{display:block;width:100%;aspect-ratio:1/1.07;touch-action:manipulation;cursor:pointer;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent;outline-offset:-3px}
.cg-lv{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:5px;margin:0 0 8px}
.cg-lv button,.cg-pick button{border:1.5px solid var(--line);background:#fff;border-radius:10px;font:inherit;font-weight:900;font-size:17px;line-height:1.15;min-height:48px;cursor:pointer;color:var(--ink);padding:4px 1px}
.cg-lv button small,.cg-pick button small{display:block;font-size:11px;font-weight:700;color:var(--ink-2);white-space:nowrap;letter-spacing:-.02em}
.cg-lv button.on,.cg-pick button.on{background:#fbeedb;border-color:#a5642f;color:#7d3a12}
.cg-pick{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:5px;margin:0 0 8px}
.cg-pick button{font-size:10.5px;font-weight:800;letter-spacing:-.09em;white-space:nowrap}
.cg-pick button small{color:#a97a24;letter-spacing:0}
.cg-pick img{display:block;margin:0 auto;height:34px;width:auto}
.cg-pick .pn{font-size:18px;letter-spacing:0}
.cg-bar{margin:8px 0 0}
.cg-bar .t{display:flex;justify-content:space-between;font-size:12.5px;font-weight:800;color:var(--ink-2)}
.cg-bar .b{height:12px;border-radius:7px;background:#3a241a;overflow:hidden;border:1px solid #3a241a;margin-top:2px}
.cg-bar .b i{display:block;height:100%;width:50%;background:linear-gradient(#fff6e0,#e6cfa0);transition:width .5s}
#cgMsg{font-size:14px;line-height:1.65;background:#f8f1e4;border-left:4px solid #a5642f;border-radius:0 10px 10px 0;padding:9px 12px;margin:10px 0 0;min-height:66px;overflow-wrap:anywhere}
#cgMsg small{font-size:12px;color:var(--ink-2)}#cgMsg .r{color:#c4442b}#cgMsg .co{display:block;color:#9d3320;font-size:13px}
.cg-act{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px;margin-top:10px}
.cg-act button{border:0;border-radius:12px;font:inherit;font-weight:800;font-size:13.5px;min-height:50px;padding:4px 2px;cursor:pointer;background:#2c6b86;color:#fff;box-shadow:0 3px 0 #1b4a63;touch-action:manipulation}
.cg-act button:active{transform:translateY(2px);box-shadow:0 1px 0 #1b4a63}
.cg-act #bUndo{background:#8a5a2b;box-shadow:0 3px 0 #5b3a1a}.cg-act #bNext{background:#c4442b;box-shadow:0 3px 0 #8d2c19}
.cg-act #bNew,.cg-act #bSnd{background:#fff;color:var(--ink);border:1.5px solid var(--line);box-shadow:none}
.cg-act button:disabled{opacity:.42;cursor:default}
.cg-chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 0;align-items:center}
.cg-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:7px 12px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px}
.cg-chips button.on{background:#fbeedb;border-color:#a5642f;color:#7d3a12}.cg-chips button:disabled{opacity:.4}
.cg-chips>span{font-size:12.5px;font-weight:800;color:var(--ink-2)}
.cg-over{position:absolute;inset:auto 10px 10px 10px;background:rgba(255,251,241,.97);border-radius:14px;padding:12px 14px;box-shadow:0 10px 30px rgba(0,0,0,.5);animation:cgup .35s ease-out}
@keyframes cgup{from{transform:translateY(30px);opacity:0}}
.cg-over h3{margin:0;font-size:20px;color:#8d2c19}.cg-over p{margin:2px 0 6px;font-size:13px;line-height:1.55}
.cg-over canvas{display:block;width:100%;height:58px;border-radius:8px}
.cg-over .row2{display:flex;gap:6px;margin-top:8px}.cg-over button{flex:1;border:0;border-radius:10px;min-height:44px;font:inherit;font-weight:800;font-size:13.5px;background:#5b2f1b;color:#fff;cursor:pointer}
.cg-over #ovNext{background:#c4442b}.cg-over #ovClose{flex:0 0 74px;background:#e9dcc6;color:#5b3a20}
.cg-pro{position:absolute;inset:0;background:rgba(10,5,2,.62);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;color:#fff;font-weight:800}
.cg-pro div{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px;width:min(94%,430px)}
.cg-pro button{border:2px solid #e6c48c;background:linear-gradient(#8f5c37,#5e3520);border-radius:12px;color:#fff;font:inherit;font-weight:800;font-size:11.5px;padding:6px 0 8px;cursor:pointer;letter-spacing:-.03em}
.cg-pro img{display:block;height:84px;width:auto;margin:0 auto}.cg-pro small{display:block;font-size:11px;color:#ffe0a8}
#cgNow{display:block;width:100%;height:170px;background:#fffdf8;border:1px solid var(--line);border-radius:12px}
.cand{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:13px;margin:8px 0 2px;font-weight:700}.cand i{display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:5px}
#nowT p{font-size:13.5px;line-height:1.7;margin:4px 0 0}
.cg-hint{font-size:13px;color:var(--ink-2);margin:4px 0 8px;line-height:1.7}
#cgFan,#cgMini{-webkit-tap-highlight-color:transparent}
#cgFan{display:block;width:100%;height:252px;border-radius:14px;touch-action:manipulation;cursor:pointer}
#cgMini{display:block;width:100%;height:270px;border-radius:12px;border:1px solid var(--line)}
#mtT{font-size:14px;line-height:1.65;min-height:72px;margin:8px 0 0;background:#f8f1e4;border-radius:10px;padding:8px 12px}
#labBars{display:grid;gap:6px;margin:10px 0 0}
#labBars button{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:0 8px;text-align:left;border:1.5px solid var(--line);background:#fff;border-radius:11px;padding:8px 11px;font:inherit;cursor:pointer;color:var(--ink)}
#labBars button.on{border-color:#c98a2e;background:#fdf5e4}
#labBars span{font-size:13px;font-weight:800}#labBars b{font-size:17px;font-variant-numeric:tabular-nums}
#labBars i{grid-column:1/-1;display:block;height:11px;background:#eee6d6;border-radius:6px;overflow:hidden;margin:4px 0 2px}#labBars u{display:block;height:100%;background:#d99a45;border-radius:6px;transition:width .3s}
#labBars small{grid-column:1/-1;font-size:12px;color:var(--ink-2)}
.cg-rec{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}
.cg-rec div{background:#f8f1e4;border-radius:12px;padding:9px 4px;text-align:center;min-width:0}
.cg-rec span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}.cg-rec b{display:block;font-size:17px;color:#7d3a12;line-height:1.4}.cg-rec small{display:block;font-size:11px;color:var(--ink-2)}
#cgLog{font-size:12.5px;line-height:1.9;max-height:170px;overflow:auto}#cgLog span{display:inline-block;margin-right:14px}#cgLog i{font-style:normal;color:var(--ink-3);margin-right:5px}
.cg-det{border:1px solid var(--line);border-radius:12px;padding:9px 13px;margin-top:12px;background:#fff}.cg-det summary{cursor:pointer;font-weight:800;font-size:13.5px}
.article .seo-refs li{overflow-wrap:anywhere}.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:470px}
.article td.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}.article .pcs{white-space:nowrap}.article .pcs img{vertical-align:middle;margin-right:6px;background:#a06a42;border-radius:6px;padding:2px 3px;width:35px;height:auto}
.article h3{font-size:16px;margin:18px 0 6px}
.cg-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}.cg-quiz summary{cursor:pointer;font-weight:700}.cg-quiz p{margin:8px 0 2px}
[hidden]{display:none!important}
@media (max-width:899px){.cg-play.br>div:last-child{order:-1}}
@media (max-width:640px){.article .tbl-scroll table{min-width:0}.article .tbl-scroll th,.article .tbl-scroll td{padding:9px 6px;font-size:13px;line-height:1.55}
#resultPanel{padding-left:10px;padding-right:10px}.cg-stage{margin:0 calc(50% - 50vw);border-radius:0}.cg-rec{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (min-width:900px){.cg-play.br>div:first-child{position:sticky;top:78px;align-self:start}.cg-play{grid-template-columns:minmax(0,1.42fr) minmax(0,1fr)}.cg-play.br{grid-template-columns:minmax(0,1fr) minmax(0,1.15fr)}#cgFan,#cgMini{-webkit-tap-highlight-color:transparent}
#cgFan{height:340px}.cg-tabs button{font-size:13px}#cgMsg{min-height:90px}}
</style>
"""


def body(P):
    tabs = "".join(f'<button type="button" data-mode="{m}" aria-pressed="{"true" if m == "cpu" else "false"}"{" class=on" if m == "cpu" else ""}><span>{e}</span>{t}</button>' for m, e, t in (("cpu", "🤖", "対戦"), ("two", "👫", "2人で"), ("dojo", "🥋", "道場"), ("puzzle", "🧩", "問題"), ("brain", "🧠", "頭の中")))
    lv = "".join(f'<button type="button" data-lv="{i}" aria-label="レベル{i} {K["LVS"][i]}">{i}<small>{K["LVS"][i]}</small></button>' for i in range(1, 6))
    dj = "".join(f'<button type="button" data-dj="{i}"><img alt="" src="{P[c["i"]]}">{c["n"]}<small>☆☆☆</small></button>' for i, c in enumerate(DOJO))
    pz = "".join(f'<button type="button" data-pz="{i}"><span class="pn">{i + 1}</span><small>☆☆☆</small></button>' for i, c in enumerate(PUZ))
    return f"""
  <section class="panel" id="resultPanel">
    <div class="cg-tabs" role="group" aria-label="モードをえらぶ">{tabs}</div>
    <div class="cg-play" id="cgPlay">
      <div>
        <div class="cg-lv" id="rowLv" role="group" aria-label="コンピューターの強さ">{lv}</div>
        <div class="cg-pick" id="rowDojo" role="group" aria-label="練習をえらぶ" hidden>{dj}</div>
        <div class="cg-pick" id="rowPuz" role="group" aria-label="問題をえらぶ（1〜5は1手、6〜10は2手）" hidden>{pz}</div>
        <div class="cg-chips" id="rowTwo" style="margin:0 0 8px" hidden><button type="button" id="bTurn" aria-pressed="false">🔄 番ごとに盤をまわす</button></div>
        <div class="cg-stage">
          <canvas id="cgMain" tabindex="0" role="application" aria-label="チェスの盤。自分の駒をタップすると、動ける所が光ります。矢印キーとEnterでも動かせます"></canvas>
          <div class="cg-pro" id="cgPro" hidden>どれに変身する？<div id="proB"></div></div>
          <div class="cg-over" id="cgOver" hidden><h3 id="ovT"></h3><p id="ovS"></p><canvas id="ovG" aria-label="対局の流れのグラフ。上が黒、下が白"></canvas><p id="ovN" style="font-size:12px;margin:5px 0 0"></p><div class="row2"><button type="button" id="ovAgain">もう1回</button><button type="button" id="ovNext" hidden>次のレベルへ</button><button type="button" id="ovClose">盤を見る</button></div></div>
        </div>
      </div>
      <div>
        <div class="cg-bar" id="cgBar"><div class="t"><span id="barN">1手目</span><span id="barT">ごかく</span></div><div class="b" role="img" aria-label="白と黒、どちらが有利かのめやす"><i id="barI"></i></div></div>
        <p id="cgMsg" aria-live="polite">駒をならべています…</p>
        <div class="cg-act" id="rowAct"><button type="button" id="bUndo">↩ 待った</button><button type="button" id="bHint">💡 ヒント</button><button type="button" id="bNext" hidden>次へ ▶</button><button type="button" id="bNew">はじめから</button><button type="button" id="bSnd" aria-pressed="false">🔇 音なし</button></div>
        <div class="cg-chips" id="rowPlus"><button type="button" id="bDanger" aria-pressed="true">⚠ あぶない印</button><button type="button" id="bSide">⚪ あなたは白（先手）</button></div>
        <div id="boxNow">
          <h2 class="cg-h">相手の頭の中（いまの1手）</h2>
          <canvas id="cgNow" aria-label="候補の手の点数が、読む深さごとにどう変わったかの折れ線グラフ"></canvas>
          <div id="nowT"></div>
          <p class="cg-hint">たて＝コンピューターから見た点数（ポーン1つ＝1点）。深く読むと、点数が変わったり、1位が入れかわったりします。</p>
        </div>
        <div id="boxBrain" hidden>
          <h2 class="cg-h" style="margin-top:14px">先の手は、どれだけ枝分かれする？</h2>
          <canvas id="cgFan" aria-label="読んだ手の枝分かれの絵。オレンジが読んだ枝、うすい青が切った枝。枝をタップすると、くわしく出ます"></canvas>
          <p class="cg-hint">内側＝白の手、外側＝黒の返し（1本ずつ、全部かいています）。水色の短い枝は、読まずに切った所。3手先からは、外の水色が長いほど、その先をたくさん読んだしるし。<b>枝をタップ</b>すると、くわしく見られます。</p>
          <div class="cg-chips"><span>深さ</span><button type="button" data-ld="1">1手先</button><button type="button" data-ld="2">2手先</button><button type="button" data-ld="3">3手先</button><button type="button" data-ld="4">4手先</button><button type="button" id="labAgain">▶ もう一度見る</button></div>
          <div class="cg-chips"><span>形</span><button type="button" data-lp="start">はじめ</button><button type="button" data-lp="mid">まん中の戦い</button><button type="button" data-lp="end">のこり少ない</button><button type="button" data-lp="now" id="lpNow">いまの対局</button></div>
          <div id="labBars"></div>
          <p class="cg-hint">どれかをおすと、その読み方の絵にかわります。4手先を「ぜんぶ読む」は、数十秒かかることがあります。</p>
        </div>
      </div>
    </div>
    <div id="boxMini" hidden>
      <h2 class="cg-h">なぜ、読まずに切れるの？</h2>
      <p class="cg-hint">「まん中の戦い」から、手を3つ・返しを3つずつだけ取り出した、小さな木です。点数は、本物の計算です。</p>
      <canvas id="cgMini" aria-label="手3つと返し3つずつの小さな木。読んだ所と、切った所"></canvas>
      <p id="mtT" aria-live="polite"></p>
      <div class="cg-chips"><button type="button" data-mo="good">👍 よい手から読む</button><button type="button" data-mo="bad">👎 わるい手から読む</button><button type="button" id="mtNext">1つ進む ▶</button><button type="button" id="mtPlay">自動で進める</button></div>
    </div>
    <h2 class="cg-h">あなたのきろく</h2>
    <div class="cg-rec"><div><span>コンピューターに</span><b id="recW">0勝</b><small id="recWS"></small></div><div><span>勝った最高の段</span><b id="recL">—</b><small id="recLS"></small></div><div><span>うごきかた道場</span><b id="recD">★0</b><small>1課につき★3つ</small></div><div><span>チェックメイト問題</span><b id="recP">★0</b><small>1問につき★3つ</small></div></div>
    <details class="cg-det"><summary>📜 これまでの手を見る</summary><div id="cgLog"></div></details>
    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row"><button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button><button class="btn btn-ghost" id="copyBtn">結果をコピー</button></div>
  </section>
"""


ENGINE = r"""
// ===== チェスの頭脳（画面と Web Worker の両方で同じものを使う） =====
function CHESS_ENGINE() {
  // 盤は 16×8 の「0x88」形式。白は正、黒は負。1歩 2ナイト 3ビショップ 4ルーク 5クイーン 6キング
  const VAL = [0, 100, 320, 330, 500, 900, 0];           // 設定（めやす）：読みのときの駒の点数（1/100点）
  const N_D = [-33, -31, -18, -14, 14, 18, 31, 33], B_D = [-17, -15, 15, 17], R_D = [-16, -1, 1, 16], K_D = [-17, -16, -15, -1, 1, 15, 16, 17];
  const SQ = []; for (let i = 0; i < 128; i++) if (!(i & 0x88)) SQ.push(i);
  const EP = 1, CASTLE = 2, DBL = 3;
  const mFrom = m => m & 127, mTo = m => (m >> 7) & 127, mPro = m => (m >> 14) & 7, mFlag = m => (m >> 17) & 3;
  const mk = (f, t, p, fl) => f | (t << 7) | (p << 14) | (fl << 17);
  const START = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1';
  // 置く場所の点数（白から見た行 r=0 が一番奥 8段目）。まん中ほど良い、などの考えを式にしたもの＝設定
  const PSM = [], PSE = [];
  for (let p = 0; p <= 6; p++) {
    PSM[p] = new Int16Array(128); PSE[p] = new Int16Array(128);
    for (const s of SQ) {
      const r = s >> 4, f = s & 7, cf = 3.5 - Math.abs(f - 3.5), cr = 3.5 - Math.abs(r - 3.5), c = cf + cr, adv = 6 - r; let m = 0, e = 0;
      if (p === 1) { m = adv * 3 + (cf >= 3 ? [0, 6, 22, 26, 26, 20, 0][Math.max(0, adv)] || 0 : cf === 2 ? adv * 3 : 0) - (adv === 0 && cf >= 3 ? 12 : 0) + (adv === 1 && cf <= 1 ? 4 : 0); e = [0, 4, 12, 26, 48, 80, 0][Math.max(0, adv)] || 0; }
      if (p === 2) { m = c * 9 - 32 + (r === 7 ? -12 : 0); e = c * 8 - 28; }
      if (p === 3) { m = c * 5 - 14 + (r === 7 ? -12 : 0) + (r === 6 && (f === 1 || f === 6) ? 12 : 0); e = c * 4 - 12; }
      if (p === 4) { m = (r === 1 ? 16 : 0) + (r === 7 ? cf * 4 : 0) - (r !== 7 && r !== 1 ? 3 : 0); e = (r === 1 ? 12 : 0); }
      if (p === 5) { m = c * 2 - 6 - (r < 5 && r > 1 ? 4 : 0); e = c * 6 - 18; }
      if (p === 6) { m = r === 7 ? [22, 34, 12, -8, 0, -6, 38, 24][f] : r === 6 ? -14 - cf * 6 : -40 - c * 6; e = c * 9 - 34; }
      PSM[p][s] = Math.round(m); PSE[p][s] = Math.round(e);
    }
  }
  const PH = [0, 0, 1, 1, 2, 4, 0];
  let seed = 20261222; const rnd = () => { seed = (Math.imul(seed ^ (seed >>> 15), 2246822519) + 3266489917) | 0; let t = seed ^ (seed >>> 13); t = Math.imul(t, 3266489917); return (t ^ (t >>> 16)) >>> 0; };
  const Z1 = [], Z2 = []; for (let p = 0; p < 13; p++) { Z1[p] = new Uint32Array(128); Z2[p] = new Uint32Array(128); for (let i = 0; i < 128; i++) { Z1[p][i] = rnd(); Z2[p][i] = rnd(); } }
  const ZC1 = new Uint32Array(16).map(rnd), ZC2 = new Uint32Array(16).map(rnd), ZE1 = new Uint32Array(128).map(rnd), ZE2 = new Uint32Array(128).map(rnd), ZS1 = rnd(), ZS2 = rnd();
  const CM = new Uint8Array(128).fill(15); CM[0x74] = 15 & ~3; CM[0x77] = 15 & ~1; CM[0x70] = 15 & ~2; CM[0x04] = 15 & ~12; CM[0x07] = 15 & ~4; CM[0x00] = 15 & ~8;

  function Board(fen) {
    const b = new Int8Array(128); let side = 1, cas = 0, ep = -1, half = 0, full = 1, h1 = 0, h2 = 0, mg = 0, eg = 0, ph = 0; const king = [0, -1, -1]; // king[1]=白, king[2]=黒
    let st = []; const O = {};
    const put = (s, p) => { b[s] = p; const a = p > 0 ? p : -p, i = p > 0 ? s : s ^ 0x70, g = p > 0 ? 1 : -1; h1 = (h1 ^ Z1[p + 6][s]) >>> 0; h2 = (h2 ^ Z2[p + 6][s]) >>> 0; mg += g * (VAL[a] + PSM[a][i]); eg += g * (VAL[a] + PSE[a][i]); ph += PH[a]; if (a === 6) king[p > 0 ? 1 : 2] = s; };
    const rem = s => { const p = b[s], a = p > 0 ? p : -p, i = p > 0 ? s : s ^ 0x70, g = p > 0 ? 1 : -1; b[s] = 0; h1 = (h1 ^ Z1[p + 6][s]) >>> 0; h2 = (h2 ^ Z2[p + 6][s]) >>> 0; mg -= g * (VAL[a] + PSM[a][i]); eg -= g * (VAL[a] + PSE[a][i]); ph -= PH[a]; };
    function load(f) {
      b.fill(0); h1 = h2 = mg = eg = ph = 0; king[1] = king[2] = -1; st = [];
      const q = f.trim().split(/\s+/); let s = 0;
      for (const c of q[0]) { if (c === '/') s = (s & 0x70) + 16; else if (c > '0' && c < '9') s += +c; else { const p = 'pnbrqk'.indexOf(c.toLowerCase()) + 1; put(s, c === c.toLowerCase() ? -p : p); s++; } }
      side = q[1] === 'b' ? -1 : 1; cas = 0; const c = q[2] || '-'; if (c.includes('K')) cas |= 1; if (c.includes('Q')) cas |= 2; if (c.includes('k')) cas |= 4; if (c.includes('q')) cas |= 8;
      ep = q[3] && q[3] !== '-' ? sq(q[3]) : -1; half = +(q[4] || 0); full = +(q[5] || 1); return O;
    }
    function fenOut() { let o = ''; for (let r = 0; r < 8; r++) { let n = 0; for (let f = 0; f < 8; f++) { const p = b[r * 16 + f]; if (!p) n++; else { if (n) o += n; n = 0; const c = 'pnbrqk'[Math.abs(p) - 1]; o += p > 0 ? c.toUpperCase() : c; } } if (n) o += n; if (r < 7) o += '/'; }
      return o + (side > 0 ? ' w ' : ' b ') + (((cas & 1 ? 'K' : '') + (cas & 2 ? 'Q' : '') + (cas & 4 ? 'k' : '') + (cas & 8 ? 'q' : '')) || '-') + ' ' + (ep >= 0 ? nm(ep) : '-') + ' ' + half + ' ' + full; }
    function attacked(s, by) { // by の側が s のマスにきいているか
      const a = s + (by > 0 ? 15 : -17), c = s + (by > 0 ? 17 : -15);
      if (!(a & 0x88) && b[a] === by) return true; if (!(c & 0x88) && b[c] === by) return true;
      for (let i = 0; i < 8; i++) { const t = s + N_D[i]; if (!(t & 0x88) && b[t] === 2 * by) return true; }
      for (let i = 0; i < 8; i++) { const t = s + K_D[i]; if (!(t & 0x88) && b[t] === 6 * by) return true; }
      for (let i = 0; i < 4; i++) { const d = B_D[i]; let t = s + d; while (!(t & 0x88)) { const p = b[t]; if (p) { if (p === 3 * by || p === 5 * by) return true; break; } t += d; } }
      for (let i = 0; i < 4; i++) { const d = R_D[i]; let t = s + d; while (!(t & 0x88)) { const p = b[t]; if (p) { if (p === 4 * by || p === 5 * by) return true; break; } t += d; } }
      return false;
    }
    const inCheck = c => { const k = king[(c || side) > 0 ? 1 : 2]; return k >= 0 && attacked(k, -(c || side)); };
    function pseudo(cap) {
      const L = [], me = side;
      for (let i = 0; i < 64; i++) {
        const s = SQ[i], p = b[s] * me; if (p <= 0) continue;
        if (p === 1) {
          const d = me > 0 ? -16 : 16, last = me > 0 ? 0 : 7, home = me > 0 ? 6 : 1, t = s + d;
          if (!(t & 0x88) && !b[t]) { if (t >> 4 === last) { L.push(mk(s, t, 5, 0)); if (!cap) L.push(mk(s, t, 4, 0), mk(s, t, 3, 0), mk(s, t, 2, 0)); } else if (!cap) { L.push(mk(s, t, 0, 0)); if (s >> 4 === home && !b[t + d]) L.push(mk(s, t + d, 0, DBL)); } }
          for (let e = -1; e <= 1; e += 2) { const c = t + e; if (c & 0x88) continue; if (b[c] * me < 0) { if (c >> 4 === last) { L.push(mk(s, c, 5, 0)); if (!cap) L.push(mk(s, c, 4, 0), mk(s, c, 3, 0), mk(s, c, 2, 0)); } else L.push(mk(s, c, 0, 0)); } else if (c === ep && !b[c]) L.push(mk(s, c, 0, EP)); }
        } else if (p === 2 || p === 6) {
          const D = p === 2 ? N_D : K_D; for (let j = 0; j < 8; j++) { const t = s + D[j]; if (t & 0x88) continue; const q = b[t] * me; if (q < 0 || (!q && !cap)) L.push(mk(s, t, 0, 0)); }
          if (p === 6 && !cap && cas) {
            const hs = me > 0 ? 0x74 : 0x04, k = me > 0 ? 1 : 4, q = me > 0 ? 2 : 8;
            if (s === hs && (cas & (k | q)) && !attacked(s, -me)) {
              if ((cas & k) && !b[s + 1] && !b[s + 2] && b[s + 3] === 4 * me && !attacked(s + 1, -me) && !attacked(s + 2, -me)) L.push(mk(s, s + 2, 0, CASTLE));
              if ((cas & q) && !b[s - 1] && !b[s - 2] && !b[s - 3] && b[s - 4] === 4 * me && !attacked(s - 1, -me) && !attacked(s - 2, -me)) L.push(mk(s, s - 2, 0, CASTLE));
            }
          }
        } else {
          if (p !== 4) for (let j = 0; j < 4; j++) { const d = B_D[j]; let t = s + d; while (!(t & 0x88)) { const q = b[t] * me; if (q > 0) break; if (q < 0) { L.push(mk(s, t, 0, 0)); break; } if (!cap) L.push(mk(s, t, 0, 0)); t += d; } }
          if (p !== 3) for (let j = 0; j < 4; j++) { const d = R_D[j]; let t = s + d; while (!(t & 0x88)) { const q = b[t] * me; if (q > 0) break; if (q < 0) { L.push(mk(s, t, 0, 0)); break; } if (!cap) L.push(mk(s, t, 0, 0)); t += d; } }
        }
      }
      return L;
    }
    function make(m) { // 指して、自分のキングが取られる形なら false（その場合も undo が必要）
      const f = m & 127, t = (m >> 7) & 127, pr = (m >> 14) & 7, fl = (m >> 17) & 3, p = b[f]; let cs = t, c = b[t];
      if (fl === EP) { cs = t + (side > 0 ? 16 : -16); c = b[cs]; }
      st.push(m, c, cas, ep, half, h1, h2, mg, eg, ph);
      if (c) rem(cs); rem(f); put(t, pr ? pr * side : p);
      if (fl === CASTLE) { const kf = t > f, rf = kf ? f + 3 : f - 4, rt = kf ? f + 1 : f - 1; const r = b[rf]; rem(rf); put(rt, r); }
      cas &= CM[f] & CM[t]; ep = fl === DBL ? (f + t) >> 1 : -1; half = c || p === side ? 0 : half + 1; if (side < 0) full++;
      side = -side; const k = king[side > 0 ? 2 : 1]; return k < 0 || !attacked(k, side);
    }
    function undo() {
      const _ph = st.pop(), _eg = st.pop(), _mg = st.pop(), _h2 = st.pop(), _h1 = st.pop(), _half = st.pop(), _ep = st.pop(), _cas = st.pop(), c = st.pop(), m = st.pop();
      side = -side; if (side < 0) full--; const f = m & 127, t = (m >> 7) & 127, pr = (m >> 14) & 7, fl = (m >> 17) & 3; const p = pr ? side : b[t];
      b[t] = 0; b[f] = p; if (p === 6 * side) king[side > 0 ? 1 : 2] = f;
      if (fl === CASTLE) { const kf = t > f, rf = kf ? f + 3 : f - 4, rt = kf ? f + 1 : f - 1; b[rf] = b[rt]; b[rt] = 0; }
      if (c) b[fl === EP ? t + (side > 0 ? 16 : -16) : t] = c;
      ph = _ph; eg = _eg; mg = _mg; h2 = _h2; h1 = _h1; half = _half; ep = _ep; cas = _cas; return m;
    }
    function nul() { st.push(0, 0, cas, ep, half, h1, h2, mg, eg, ph); ep = -1; side = -side; half++; }
    function unnul() { ph = st.pop(); eg = st.pop(); mg = st.pop(); h2 = st.pop(); h1 = st.pop(); half = st.pop(); ep = st.pop(); cas = st.pop(); st.pop(); st.pop(); side = -side; }
    const legal = () => pseudo(false).filter(m => { const ok = make(m); undo(); return ok; });
    // 同じ形かどうか（番・駒・キャスリングの権利・本当にできるアンパッサン）
    function epReal() { if (ep < 0) return false; return pseudo(true).some(m => { if (mFlag(m) !== EP) return false; const ok = make(m); undo(); return ok; }); }
    const key = () => fenOut().split(' ').slice(0, 3).join(' ') + (epReal() ? ' ' + nm(ep) : ' -');
    function dead() { // どちらもチェックメイトにできない（駒不足）
      let minor = 0, kn = 0; const col = [0, 0]; for (const s of SQ) { const a = Math.abs(b[s]); if (!a || a === 6) continue; if (a === 1 || a >= 4) return false; minor++; if (a === 2) kn++; else col[((s >> 4) + (s & 7)) & 1]++; }
      return minor <= 1 || (kn === 0 && (!col[0] || !col[1]));
    }
    function evalW() { // 白から見た点数（1/100点）
      let s = (mg * Math.min(24, ph) + eg * (24 - Math.min(24, ph))) / 24;
      let wb = 0, bb = 0; const wp = [0, 0, 0, 0, 0, 0, 0, 0], bp = [0, 0, 0, 0, 0, 0, 0, 0], wr = [8, 8, 8, 8, 8, 8, 8, 8], br = [-1, -1, -1, -1, -1, -1, -1, -1];
      for (let i = 0; i < 64; i++) { const q = SQ[i], p = b[q]; if (p === 3) wb++; else if (p === -3) bb++; else if (p === 1) { const f = q & 7; wp[f]++; if (q >> 4 < 8 && (wr[f] === 8 || q >> 4 > wr[f])) wr[f] = q >> 4; } else if (p === -1) { const f = q & 7; bp[f]++; if (br[f] === -1 || q >> 4 < br[f]) br[f] = q >> 4; } }
      if (wb > 1) s += 25; if (bb > 1) s -= 25;
      for (let i = 0; i < 64; i++) { const q = SQ[i], p = b[q], f = q & 7, r = q >> 4;
        if (p === 1) { if (wp[f] > 1) s -= 7; let pass = true; for (let g = Math.max(0, f - 1); g <= Math.min(7, f + 1); g++) if (br[g] !== -1 && br[g] < r) pass = false; if (pass) s += (6 - r) * (6 - r) * 2.2; }
        else if (p === -1) { if (bp[f] > 1) s += 7; let pass = true; for (let g = Math.max(0, f - 1); g <= Math.min(7, f + 1); g++) if (wr[g] !== 8 && wr[g] > r) pass = false; if (pass) s -= (r - 1) * (r - 1) * 2.2; }
        else if (p === 4) { if (!wp[f]) s += bp[f] ? 9 : 18; } else if (p === -4) { if (!bp[f]) s -= wp[f] ? 9 : 18; } }
      if (ph <= 8 && Math.abs(s) > 250 && king[1] >= 0 && king[2] >= 0) { // 終盤：勝っている側は、相手のキングをはしへ追う
        const g = s > 0 ? 1 : -1, l = king[g > 0 ? 2 : 1], w = king[g > 0 ? 1 : 2]; const ed = Math.max(Math.abs((l & 7) - 3.5), Math.abs((l >> 4) - 3.5)) + Math.min(Math.abs((l & 7) - 3.5), Math.abs((l >> 4) - 3.5)) * .6, ds = Math.max(Math.abs((l & 7) - (w & 7)), Math.abs((l >> 4) - (w >> 4))) + .4 * Math.min(Math.abs((l & 7) - (w & 7)), Math.abs((l >> 4) - (w >> 4))); s += g * (ed * 16 - ds * 9) * (9 - ph * .6) / 9;
      }
      return Math.round(s);
    }
    Object.assign(O, { b, load, fen: fenOut, attacked, inCheck, pseudo, make, undo, nul, unnul, legal, key, dead, evalW, epReal, king: c => king[c > 0 ? 1 : 2], setSide: s => { side = s; ep = -1; return O; } });
    Object.defineProperties(O, { side: { get: () => side }, half: { get: () => half }, full: { get: () => full }, ep: { get: () => ep }, cas: { get: () => cas }, h1: { get: () => h1 }, h2: { get: () => h2 }, ph: { get: () => ph }, ply: { get: () => st.length / 10 } });
    return load(fen || START);
  }
  const nm = s => 'abcdefgh'[s & 7] + (8 - (s >> 4)), sq = n => 'abcdefgh'.indexOf(n[0]) + (8 - +n[1]) * 16;
  const uci = m => nm(mFrom(m)) + nm(mTo(m)) + (mPro(m) ? 'pnbrq'[mPro(m) - 1] : '');
  const find = (B, u) => B.legal().find(m => uci(m) === u) || 0;
  function perft(B, d) { if (d === 0) return 1; let n = 0; for (const m of B.pseudo(false)) { if (B.make(m)) n += d === 1 ? 1 : perft(B, d - 1); B.undo(); } return n; }
  function score(B, m) { const c = B.b[mTo(m)]; let s = 0; if (c) s = 10000 + VAL[Math.abs(c)] * 10 - VAL[Math.abs(B.b[mFrom(m)])]; else if (mFlag(m) === EP) s = 10900; if (mPro(m)) s += 8000 + VAL[mPro(m)]; return s; }
  const MATE = 30000;

  // ---------- 対戦用の読み（反復深化＋アルファベータ） ----------
  const TB = 1 << 18, tK = new Uint32Array(TB), tM = new Int32Array(TB), tS = new Int16Array(TB), tD = new Int8Array(TB), tF = new Uint8Array(TB);
  function Searcher(B, hist) { // hist：対局でこれまでに出た形の h1,h2（くり返しの判定用）
    let nodes = 0, stopAt = Infinity, stop = false; const kil = [], his = new Int32Array(128 * 128); const path = (hist || []).slice(); let sel = 0;
    const rep = () => { const a = B.h1 * 4294967296 % 9007199254740881 + B.h2; for (let i = path.length - 2; i >= 0; i--) if (path[i] === a) return true; return false; };
    const pk = () => B.h1 * 4294967296 % 9007199254740881 + B.h2;
    const ev = () => B.evalW() * B.side;
    function quies(a, b, ply) {
      nodes++; if (ply > sel) sel = ply; if ((nodes & 1023) === 0 && Date.now() > stopAt) stop = true; if (stop) return 0;
      const chk = B.inCheck(); let best = -MATE + ply;
      if (!chk) { best = ev(); if (best >= b || ply > 40) return best; if (best > a) a = best; } else if (ply > 40) return ev();
      const L = B.pseudo(!chk), S = L.map(m => score(B, m)); let any = false;
      for (let i = 0; i < L.length; i++) { let k = i; for (let j = i + 1; j < L.length; j++) if (S[j] > S[k]) k = j; const m = L[k]; L[k] = L[i]; const s0 = S[k]; S[k] = S[i];
        if (!chk && !mPro(m)) { const c = Math.abs(B.b[mTo(m)]) || 1; if (best + VAL[c] + 180 < a) continue; }
        if (!B.make(m)) { B.undo(); continue; } any = true; const v = -quies(-b, -a, ply + 1); B.undo(); if (stop) return 0;
        if (v > best) { best = v; if (v > a) a = v; if (v >= b) break; } }
      return best;
    }
    function ab(d, a, b, ply, nullOk) {
      if (ply && (B.half >= 100 || rep() || B.dead())) { nodes++; return 0; }
      const chk = B.inCheck(); if (chk && ply < 30) d++; if (d <= 0) return quies(a, b, ply);
      nodes++; if ((nodes & 1023) === 0 && Date.now() > stopAt) stop = true; if (stop) return 0;
      const i = B.h1 & (TB - 1), sig = (B.h2 ^ B.cas ^ (B.ep >= 0 ? (B.ep & 7) * 977 + 5 : 0) ^ (B.side > 0 ? 0 : 0x5bd1e995)) >>> 0; let tm = 0; const pv = b - a > 1;
      if (tK[i] === sig) { tm = tM[i]; if (ply && tD[i] >= d && !pv) { let s = tS[i]; if (s > MATE - 500) s -= ply; else if (s < -MATE + 500) s += ply; const f = tF[i]; if (f === 0 || (f === 1 && s >= b) || (f === 2 && s <= a)) return s; } }
      if (nullOk && !chk && !pv && d >= 3 && B.ph > 4 && ev() >= b) { path.push(pk()); B.nul(); const v = -ab(d - 3, -b, -b + 1, ply + 1, false); B.unnul(); path.pop(); if (stop) return 0; if (v >= b) return v > MATE - 500 ? b : v; }
      const L = B.pseudo(false), k = kil[ply] || (kil[ply] = [0, 0]), S = L.map(m => m === tm ? 1e6 : (score(B, m) || (m === k[0] ? 7000 : m === k[1] ? 6900 : Math.min(6000, his[mFrom(m) * 128 + mTo(m)]))));
      let best = -MATE + ply, bm = 0, n = 0; const a0 = a; path.push(pk());
      for (let x = 0; x < L.length; x++) { let q = x; for (let j = x + 1; j < L.length; j++) if (S[j] > S[q]) q = j; const m = L[q], s0 = S[q]; L[q] = L[x]; S[q] = S[x];
        if (!B.make(m)) { B.undo(); continue; } n++; let v;
        if (n === 1) v = -ab(d - 1, -b, -a, ply + 1, true);
        else { let r = d >= 3 && n > 4 && s0 < 6500 && !chk ? (n > 12 ? 2 : 1) : 0; v = -ab(d - 1 - r, -a - 1, -a, ply + 1, true); if (v > a && r) v = -ab(d - 1, -a - 1, -a, ply + 1, true); if (v > a && v < b) v = -ab(d - 1, -b, -a, ply + 1, true); }
        B.undo(); if (stop) { path.pop(); return 0; }
        if (v > best) { best = v; bm = m; if (v > a) a = v; if (v >= b) { if (s0 < 7001) { if (k[0] !== m) { k[1] = k[0]; k[0] = m; } his[mFrom(m) * 128 + mTo(m)] += d * d; } break; } } }
      path.pop(); if (!n) return chk ? -MATE + ply : 0;
      let ts = best; if (ts > MATE - 500) ts += ply; else if (ts < -MATE + 500) ts -= ply;
      tK[i] = sig; tM[i] = bm; tS[i] = ts; tD[i] = Math.min(d, 100); tF[i] = best >= b ? 1 : best <= a0 ? 2 : 0; return best;
    }
    function pvLine(m0, len) { const out = [m0]; let k = 0; B.make(m0); k++; while (out.length < len) { const i = B.h1 & (TB - 1), sig = (B.h2 ^ B.cas ^ (B.ep >= 0 ? (B.ep & 7) * 977 + 5 : 0) ^ (B.side > 0 ? 0 : 0x5bd1e995)) >>> 0; if (tK[i] !== sig || !tM[i]) break; const m = B.legal().find(x => x === tM[i]); if (!m) break; B.make(m); k++; out.push(m); } while (k--) B.undo(); return out; }
    // multi 本の候補に正しい点数をつけながら、深さ 1,2,3… と読む
    function go(o) {
      const L = B.legal(); let list = L.map(m => ({ m, s: 0 })), log = [], done = 0; stopAt = o.ms ? Date.now() + o.ms : Infinity; stop = false; nodes = 0; path.push(pk());
      list.sort((x, y) => score(B, y.m) - score(B, x.m)); const multi = Math.min(o.multi || 1, L.length);
      for (let d = 1; d <= o.depth; d++) { const cur = [], top = []; sel = 0;
        for (const c of list) { B.make(c.m); let v; const a = top.length < multi ? -MATE : top[multi - 1];
          if (B.dead() || rep() || B.half >= 100) { v = 0; nodes++; } else if (top.length < multi) v = -ab(d - 1, -MATE, -a, 1, true); else { v = -ab(d - 1, -a - 1, -a, 1, true); if (v > a && !stop) v = -ab(d - 1, -MATE, -a, 1, true); }
          B.undo(); if (stop) break; const ex = top.length < multi || v > a; cur.push({ m: c.m, s: v, ex }); if (ex) { top.push(v); top.sort((x, y) => y - x); if (top.length > multi) top.length = multi; } }
        if (stop) break; cur.sort((x, y) => (y.s - x.s) || (y.ex - x.ex)); list = cur; done = d;
        const it = { depth: d, sel: Math.max(sel, d), nodes, top: cur.slice(0, multi).map(c => ({ m: c.m, s: c.s, pv: pvLine(c.m, Math.min(d, 5)) })) }; log.push(it); if (o.on) o.on(it);
        if (Math.abs(cur[0].s) > MATE - 60 && d >= MATE - Math.abs(cur[0].s)) break; if (L.length === 1 && d >= 3) break; }
      path.pop(); return { list, log, nodes, depth: done };
    }
    return { go, quies: () => { stop = false; stopAt = Infinity; return quies(-MATE, MATE, 0); }, get nodes() { return nodes; } };
  }

  // ---------- 5つの段（設定） ----------
  // rnd：でたらめに指す割合、T：点数の近い手から、どれくらいばらけて選ぶか（1/100点）、depth：何手先まで、multi：点数をつける候補の数
  const LV = [null, { depth: 1, multi: 99, rnd: .62, T: 170, soft: true }, { depth: 1, multi: 99, rnd: .46, T: 130 }, { depth: 2, multi: 99, rnd: .25, T: 100 }, { depth: 4, multi: 4, rnd: 0, T: 8 }, { depth: 24, ms: 1300, multi: 3, rnd: 0, T: 0 }];
  function think(B, hist, lv, rand, on, ms) {
    const c = LV[lv]; const r = Searcher(B, hist).go({ depth: c.depth, ms: c.ms ? (ms || c.ms) : 0, multi: c.multi, on }); let L = r.list.filter(x => x.ex), best = r.list[0], pick = best, why = 'best';
    if (c.soft) { const nm_ = r.list.filter(x => x.s < MATE - 60); if (nm_.length) L = nm_; }
    const T = c.T || (B.full <= 4 ? 14 : 0);
    if (c.rnd && rand() < c.rnd) { pick = L[Math.floor(rand() * L.length)]; why = 'random'; }
    else if (T && (c.soft || best.s < MATE - 60)) { const top = c.soft ? L[0].s : best.s; const w = L.map(x => Math.exp(-(top - x.s) / T)); let u = rand() * w.reduce((a, b) => a + b, 0); for (let i = 0; i < L.length; i++) { u -= w[i]; if (u <= 0) { pick = L[i]; break; } } if (pick.m !== best.m) why = 'soft'; }
    return { m: pick.m, s: pick.s, best: best.m, bestS: best.s, why, log: r.log, nodes: r.nodes, depth: r.depth };
  }

  // ---------- 実験：ミニマックス と アルファベータ（どちらも同じ深さ・同じ点数のつけ方。ちがうのは読む数だけ） ----------
  // mode 'mm'=ぜんぶ読む / 'ab'=番号順でアルファベータ / 'abo'=よさそうな手から読むアルファベータ / 'abw'=わるそうな手から
  function lab(B, depth, mode, on) {
    let nodes = 0, leaves = 0, cuts = 0; const AB = mode !== 'mm', tr = [], bestR = []; let gi = -1, gj = -1, t0 = Date.now(), last = t0;
    const hint = (L) => { if (mode === 'mm' || mode === 'ab') return L; const S = new Map(); for (const m of L) { let s = score(B, m); if (!s) { const p = Math.abs(B.b[mFrom(m)]), f = mFrom(m), t = mTo(m), x = B.side > 0 ? 0 : 0x70; s = PSM[p][t ^ x] - PSM[p][f ^ x]; } S.set(m, s); } L.sort((a, b) => S.get(b) - S.get(a)); if (mode === 'abw') L.reverse(); return L; };
    function rec(d, a, b, ply) {
      nodes++; if (on && (nodes & 16383) === 0 && Date.now() - last > 120) { last = Date.now(); on(nodes); }
      if (d === 0) { leaves++; return B.evalW() * B.side; }
      let L = B.pseudo(false); L = hint(L); 
      if (mode !== 'mm' && mode !== 'ab' && mode !== 'abw' && ply === 0 && depth > 1) { // 根もとだけは、浅く読んで順番を決める（この分も数に入れる）
        const S = new Map(); for (const m of L) { if (B.make(m)) { nodes++; S.set(m, -B.evalW() * B.side); let w = 1e9; if (depth > 2) { const R = B.pseudo(false); let bst = -1e9; for (const q of R) { if (B.make(q)) { nodes++; bst = Math.max(bst, -B.evalW() * B.side); } B.undo(); } if (bst > -1e9) S.set(m, -bst); } } B.undo(); } L = L.filter(m => S.has(m)).sort((x, y) => S.get(y) - S.get(x)); }
      let best = -MATE + ply, any = false, cut = false, bm = 0;
      for (const m of L) {
        if (!B.make(m)) { B.undo(); continue; }
        if (cut) { if (ply === 1) tr[gi].r.push({ m, n: 0 }); B.undo(); continue; }
        any = true; if (ply === 0) { gi++; gj = -1; tr.push({ m, r: [], s: 0, bound: false }); } else if (ply === 1) { gj++; tr[gi].r.push({ m, n: 0 }); }
        const n0 = nodes, v = -rec(d - 1, -b, AB ? -a : MATE, ply + 1); B.undo();
        if (ply === 0) { tr[gi].s = v; tr[gi].bound = AB && v <= a; tr[gi].n = nodes - n0; } else if (ply === 1) { tr[gi].r[gj].n = nodes - n0; tr[gi].r[gj].s = v; }
        if (v > best) { best = v; bm = m; if (ply === 0) bestR.push(gi); if (AB && v > a) a = v; if (AB && v >= b) { cuts++; if (ply !== 1) break; cut = true; } }
      }
      if (!any) return B.inCheck() ? -MATE + ply : 0;
      if (ply === 0) lab.bm = bm; return best;
    }
    const s = rec(depth, -MATE, MATE, 0); return { mode, depth, nodes, leaves, cuts, score: s, best: lab.bm, tr, ms: Date.now() - t0 };
  }

  // ---------- そのマスで取り合いになったときの損得（相手から見て） ----------
  function seeAt(B, s) { let best = 0; const L = B.pseudo(true).filter(m => mTo(m) === s && mFlag(m) !== EP).sort((x, y) => Math.abs(B.b[mFrom(x)]) - Math.abs(B.b[mFrom(y)])); for (const m of L) { const c = VAL[Math.abs(B.b[s])]; if (!B.make(m)) { B.undo(); continue; } const v = c - seeAt(B, s); B.undo(); if (v > best) best = v; break; } return best; }

  // ---------- 問題が正しいかを、全部の手を読んで確かめる ----------
  const isMate = B => B.inCheck() && !B.legal().length;
  function mates(B, n) { // n手（自分の手の数）以内にかならずメイトになる、はじめの手をぜんぶ返す
    const out = []; for (const m of B.legal()) { B.make(m); let ok; if (isMate(B)) ok = true; else if (n <= 1) ok = false; else { const R = B.legal(); ok = R.length > 0; for (const r of R) { B.make(r); const k = mates1(B, n - 1); B.undo(); if (!k) { ok = false; break; } } } B.undo(); if (ok) out.push(m); } return out;
  }
  const mates1 = (B, n) => { for (const m of B.legal()) { B.make(m); let ok; if (isMate(B)) ok = true; else if (n <= 1) ok = false; else { const R = B.legal(); ok = R.length > 0; for (const r of R) { B.make(r); const k = mates1(B, n - 1); B.undo(); if (!k) { ok = false; break; } } } B.undo(); if (ok) return true; } return false; };
  const pk = B => B.h1 * 4294967296 % 9007199254740881 + B.h2;
  return { Board, START, SQ, VAL, LV, MATE, mFrom, mTo, mPro, mFlag, mk, EP, CASTLE, DBL, nm, sq, uci, find, perft, Searcher, think, lab, seeAt, isMate, mates, pk };
}
"""

UI = r"""
(() => {
  const E = CHESS_ENGINE(), SPR = __SPR__, K = __CONST__, PUZ = __PUZ__, DOJO = __DOJO__, LABP = __LABP__;
  const $ = id => document.getElementById(id), clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t, TAU = Math.PI * 2;
  const RM = matchMedia('(prefers-reduced-motion: reduce)').matches, FONT = '"Hiragino Kaku Gothic ProN","Yu Gothic",Meiryo,sans-serif';
  const PN = ['', 'ポーン', 'ナイト', 'ビショップ', 'ルーク', 'クイーン', 'キング'], PC = ' PNBRQK', f0 = n => Math.round(n).toLocaleString('ja-JP');
  const pt = cp => { const v = cp / 100; return Math.abs(cp) > E.MATE - 200 ? (cp > 0 ? 'メイト' : 'メイトされる') : (v > 0 ? '+' : v < 0 ? '−' : '±') + Math.abs(v).toFixed(1) + '点'; };
  const IMG = {}; const imgs = Object.keys(SPR).map(k => new Promise(r => { const i = new Image(); i.onload = () => { if (k[0] === 's') { r(); return; } const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; const g = c.getContext('2d'); g.shadowColor = 'rgba(22,8,2,.85)'; g.shadowBlur = 5; g.drawImage(i, 0, 0); g.shadowBlur = 0; g.drawImage(i, 0, 0); IMG[k] = c; r(); }; i.onerror = () => r(); i.src = SPR[k]; IMG[k] = i; }));

  // ---------- きろく ----------
  const SKEY = 'chess-game.v1'; let SV = { win: [0, 0, 0, 0, 0, 0], play: [0, 0, 0, 0, 0, 0], best: [0, 0, 0, 0, 0, 0], pz: {}, dj: {}, lv: 1, ok: 0 };
  try { SV = Object.assign(SV, JSON.parse(localStorage.getItem(SKEY) || '{}')); } catch (e) { }
  const save = () => { try { localStorage.setItem(SKEY, JSON.stringify(SV)); } catch (e) { } };

  // ---------- 音（はじめは消音） ----------
  let AC = null, snd = false;
  function tone(f, t, d, v, type, f2) { if (!snd || !AC) return; const o = AC.createOscillator(), g = AC.createGain(), T = AC.currentTime + t; o.type = type || 'sine'; o.frequency.setValueAtTime(f, T); if (f2) o.frequency.exponentialRampToValueAtTime(f2, T + d); g.gain.setValueAtTime(v, T); g.gain.exponentialRampToValueAtTime(.0001, T + d); o.connect(g).connect(AC.destination); o.start(T); o.stop(T + d + .02); }
  let nbuf = null; function noise(t, d, v, fr, q) { if (!snd || !AC) return; if (!nbuf) { nbuf = AC.createBuffer(1, AC.sampleRate * .4, AC.sampleRate); const a = nbuf.getChannelData(0); for (let i = 0; i < a.length; i++) a[i] = Math.random() * 2 - 1; } const s = AC.createBufferSource(), b = AC.createBiquadFilter(), g = AC.createGain(), T = AC.currentTime + t; s.buffer = nbuf; b.type = 'bandpass'; b.frequency.value = fr; b.Q.value = q || 1; g.gain.setValueAtTime(v, T); g.gain.exponentialRampToValueAtTime(.0001, T + d); s.connect(b).connect(g).connect(AC.destination); s.start(T); s.stop(T + d); }
  const SE = { knock(v) { noise(0, .05, .5 * v, 1900, 1.4); tone(520, 0, .07, .28 * v, 'triangle', 300); tone(1180, 0, .035, .12 * v, 'sine'); noise(.075, .03, .16 * v, 1500, 1.5); }, lift() { noise(0, .04, .1, 2600, 1); }, cap() { SE.knock(1.2); noise(.02, .16, .32, 700, .8); tone(210, .02, .16, .25, 'triangle', 90); }, check() { tone(740, 0, .3, .16, 'triangle'); tone(988, .1, .45, .16, 'triangle'); }, win() { [523, 659, 784, 1047, 1319].forEach((f, i) => tone(f, i * .1, .5, .15, 'triangle')); }, lose() { [392, 349, 294].forEach((f, i) => tone(f, i * .18, .5, .13, 'sine')); }, ng() { tone(196, 0, .18, .14, 'triangle', 150); }, star() { tone(1319, 0, .14, .12, 'triangle'); tone(1760, .07, .25, .12, 'triangle'); } };

  // ---------- Web Worker（計算は別のところで。画面は止めない） ----------
  function workerMain() {
    const E = CHESS_ENGINE();
    self.onmessage = e => { const d = e.data, B = E.Board(d.fen), post = (k, x) => self.postMessage({ id: d.id, k, x });
      if (d.k === 'think') { const ev = E.Searcher(E.Board(d.fen), d.hist).go({ depth: 3, multi: 1 }).list[0].s * B.side; const t = Date.now(); const r = E.think(B, d.hist, d.lv, Math.random, it => post('it', it), d.ms); r.ms = Date.now() - t; r.ev = ev; B.make(r.m); const L = B.legal(); r.ev2 = L.length ? E.Searcher(B, []).go({ depth: 3, multi: 1 }).list[0].s * B.side : 0; delete r.list; post('done', r); }
      if (d.k === 'eval') { const r = E.Searcher(B, d.hist).go({ depth: 3, multi: 1 }); post('done', { ev: r.list[0].s * B.side }); }
      if (d.k === 'hint') { const r = E.Searcher(B, d.hist).go({ depth: 12, ms: 700, multi: 3 }); post('done', { m: r.list[0].m, s: r.list[0].s, log: r.log, nodes: r.nodes, depth: r.depth }); }
      if (d.k === 'lab') { for (const m of d.modes) post('part', E.lab(B, d.depth, m, n => post('n', { mode: m, n }))); post('done', 1); } };
  }
  const SRC = 'const CHESS_ENGINE=' + CHESS_ENGINE.toString() + ';(' + workerMain.toString() + ')()';
  function Brain() { let w = null, id = 0; const cb = {}; let url = null;
    const start = () => { url = url || URL.createObjectURL(new Blob([SRC], { type: 'text/javascript' })); w = new Worker(url); w.onmessage = e => { const c = cb[e.data.id]; if (!c) return; if (e.data.k === 'done') delete cb[e.data.id]; c(e.data.k, e.data.x); }; };
    return { ask(k, d, f) { if (!w) start(); const i = ++id; cb[i] = f; w.postMessage(Object.assign({ id: i, k }, d)); return i; }, cancel() { for (const k in cb) delete cb[k]; if (w) { w.terminate(); w = null; } }, drop() { for (const k in cb) delete cb[k]; } }; }
  const wk = Brain(), wkLab = Brain();

  // ---------- 盤の見え方（遠近） ----------
  const cv = $('cgMain'), cx = cv.getContext('2d'); let W = 0, Hh = 0, dpr = 1, F = 1, CX = 0, CY = 0, flip = false, layer = null;
  const EL = K.ELEV * Math.PI / 180, SE_ = Math.sin(EL), CE = Math.cos(EL), CP = Math.cos(K.PELEV * Math.PI / 180), D = 32;
  function pj(u, v, z) { const x = u - 4, y = v - 4, s = F / (D - y * CE); return [CX + x * s, CY + y * SE_ * s - (z || 0) * CP * s, s]; }
  function unpj(px, py) { const a = (py - CY) / (F * SE_), y = a * D / (1 + a * CE), s = F / (D - y * CE); return [(px - CX) / s + 4, y + 4]; }
  const uvOf = s => flip ? [7.5 - (s & 7), 7.5 - (s >> 4)] : [(s & 7) + .5, (s >> 4) + .5];
  const sqOf = (u, v) => { let f = Math.floor(u), r = Math.floor(v); if (f < 0 || r < 0 || f > 7 || r > 7) return -1; if (flip) { f = 7 - f; r = 7 - r; } return r * 16 + f; };
  function hash(x, y) { let h = Math.imul(x, 374761393) + Math.imul(y, 668265263) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }
  function vn(x, y) { const i = Math.floor(x), j = Math.floor(y), a = x - i, b = y - j, u = a * a * (3 - 2 * a), v = b * b * (3 - 2 * b); return lerp(lerp(hash(i, j), hash(i + 1, j), u), lerp(hash(i, j + 1), hash(i + 1, j + 1), u), v); }
  let tex = null; const TQ = 72, TM = .52, TS = Math.round((8 + TM * 2) * TQ);
  function wood() { // 木目：年輪の式＋こまかいすじ。マスごとに板をかえる
    if (tex) return tex; const c = document.createElement('canvas'); c.width = c.height = TS; const g = c.getContext('2d'), im = g.createImageData(TS, TS), d = im.data, M = TM * TQ;
    for (let y = 0; y < TS; y++) for (let x = 0; x < TS; x++) {
      const bx = (x - M) / TQ, by = (y - M) / TQ, inn = bx >= 0 && by >= 0 && bx < 8 && by < 8; let sx, sy, col, fr;
      if (inn) { const i = Math.floor(bx), j = Math.floor(by), h = hash(i + 11, j + 5); sx = x + h * 900; sy = y * .12 + h * 700; const dark = (i + j) & 1; const ring = Math.sin((sx * .085 + vn(sx * .02, sy * .09) * 7.5) + h * 6) * .5 + .5, fine = vn(sx * .8, sy * .35); fr = ring * .55 + fine * .45; const t = .86 + h * .16 + (fr - .5) * (dark ? .34 : .17); col = dark ? [122 * t, 72 * t, 42 * t] : [222 * t, 180 * t, 122 * t]; const ex = Math.min(bx - i, i + 1 - bx, by - j, j + 1 - by) * TQ; if (ex < 1.2) col = col.map(q => q * .72); }
      else { const hor = by < 0 || by >= 8 ? Math.abs(by - 4) > Math.abs(bx - 4) : false; sx = hor ? y : x; sy = hor ? x : y; const ring = Math.sin(sx * .16 + vn(sx * .03, sy * .013) * 9) * .5 + .5, fine = vn(sx * .9, sy * .06); const t = .8 + (ring * .5 + fine * .5) * .42; col = [86 * t, 44 * t, 26 * t]; const e = Math.max(Math.abs(bx - 4), Math.abs(by - 4)); if (e > 4 && e < 4.05) col = [212, 168, 92]; else if (e > 4.05 && e < 4.09) col = [40, 18, 10]; }
      const o = (y * TS + x) * 4; d[o] = col[0]; d[o + 1] = col[1]; d[o + 2] = col[2]; d[o + 3] = 255; }
    g.putImageData(im, 0, 0); return tex = c; }
  function size() {
    const r = cv.getBoundingClientRect(); if (!r.width) return; dirty(); W = r.width; Hh = r.height; dpr = Math.min(2, devicePixelRatio || 1); cv.width = Math.round(W * dpr); cv.height = Math.round(Hh * dpr);
    CX = W / 2; F = Math.min((W - 6) / (8 + TM * 2), (Hh - 76) / 8) * (D - 4.5 * CE); CY = Hh * .5 + F / D * .10;
    const L = document.createElement('canvas'); L.width = cv.width; L.height = cv.height; const g = L.getContext('2d'); g.scale(dpr, dpr);
    // つくえ（布）
    const bg = g.createRadialGradient(W * .32, Hh * .22, 10, W * .5, Hh * .5, Math.max(W, Hh) * .85); bg.addColorStop(0, '#3f6a5c'); bg.addColorStop(.5, '#234338'); bg.addColorStop(1, '#0e1f1b'); g.fillStyle = bg; g.fillRect(0, 0, W, Hh);
    g.globalAlpha = .035; for (let y = 0; y < Hh; y += 2) { g.fillStyle = hash(y, 3) > .5 ? '#fff' : '#000'; g.fillRect(0, y, W, 1); } for (let x = 0; x < W; x += 2) { g.fillStyle = hash(x, 9) > .5 ? '#fff' : '#000'; g.fillRect(x, 0, 1, Hh); } g.globalAlpha = 1;
    const a = -TM, b = 8 + TM, P = [pj(a, a), pj(b, a), pj(b, b), pj(a, b)], th = F / D * .34;
    g.save(); g.shadowColor = 'rgba(0,0,0,.65)'; g.shadowBlur = 26 * dpr; g.shadowOffsetX = 10 * dpr; g.shadowOffsetY = 12 * dpr; g.fillStyle = '#1d0f08'; g.beginPath(); P.forEach((p, i) => g[i ? 'lineTo' : 'moveTo'](p[0], p[1] + th)); g.fill(); g.restore();
    const fg = g.createLinearGradient(0, P[3][1], 0, P[3][1] + th); fg.addColorStop(0, '#6d3a22'); fg.addColorStop(.25, '#4a2414'); fg.addColorStop(1, '#241009'); g.fillStyle = fg; g.beginPath(); g.moveTo(P[3][0], P[3][1]); g.lineTo(P[2][0], P[2][1]); g.lineTo(P[2][0] - 1, P[2][1] + th); g.lineTo(P[3][0] + 1, P[3][1] + th); g.fill();
    const t = wood(), y0 = P[0][1], y1 = P[3][1], st = 1 / dpr; g.imageSmoothingQuality = 'high';
    for (let y = y0; y < y1; y += st) { const [, v] = unpj(CX, y + st / 2), l = pj(a, v)[0], r2 = pj(b, v)[0], sy = clamp((v - a) * TQ, 0, TS - 2), v2 = unpj(CX, y + st * 1.5)[1]; g.drawImage(t, 0, sy, TS, Math.max(1, (v2 - v) * TQ), l, y, r2 - l, st + .35); }
    g.save(); g.beginPath(); P.forEach((p, i) => g[i ? 'lineTo' : 'moveTo'](p[0], p[1])); g.closePath(); g.clip();
    const li = g.createRadialGradient(W * .26, y0 + 10, 5, W * .4, Hh * .45, W * .8); li.addColorStop(0, 'rgba(255,238,200,.30)'); li.addColorStop(.45, 'rgba(255,230,190,.05)'); li.addColorStop(1, 'rgba(20,6,0,.36)'); g.fillStyle = li; g.fillRect(0, 0, W, Hh); g.restore();
    g.strokeStyle = 'rgba(255,214,160,.45)'; g.lineWidth = 1; g.beginPath(); g.moveTo(P[0][0], P[0][1] + .5); g.lineTo(P[1][0], P[1][1] + .5); g.moveTo(P[3][0], P[3][1] - .5); g.lineTo(P[2][0], P[2][1] - .5); g.stroke();
    g.textAlign = 'center'; g.textBaseline = 'middle';
    for (let i = 0; i < 8; i++) { const fl = 'abcdefgh'[flip ? 7 - i : i], rk = flip ? i + 1 : 8 - i, p = pj(i + .5, 8.28), q = pj(-.27, i + .5); g.font = '800 ' + Math.max(10, p[2] * .30) + 'px ' + FONT; for (const [tx, X, Y] of [[fl, p[0], p[1]], [rk, q[0], q[1]]]) { g.fillStyle = 'rgba(0,0,0,.6)'; g.fillText(tx, X, Y + 1); g.fillStyle = '#f0cf95'; g.fillText(tx, X, Y); } }
    layer = L; }

  // ---------- 対局の状態 ----------
  let mode = 'cpu', G = null, lv = clamp(SV.lv | 0, 1, 5) || 1, me = 1, danger = true, turnFlip = false; const GS = {};
  let pcs = [], fly = [], parts = [], pops = [], arrows = [], sel = null, tg = [], T = 0, lastTouch = 0, cam = { k: 1, x: 0, y: 0, tk: 1, tx: 0, ty: 0 }, shake = 0, banner = null, busy = 0, thinkInfo = null, fall = null, spot = 0;
  function newGame(o) { o = o || {}; const g = { B: E.Board(o.fen), start: o.fen || E.START, mv: [], hist: [], keys: {}, ev: [15], taken: [], over: null, tk: ++tok, last: 0, helped: 0 }; g.keys[g.B.key()] = 1; return g; }
  // 画面の時計（T）で予約する。動きがおそい端末でも、順番がずれない
  const sched = []; const later = (f, ms) => { sched.push({ at: T + ms / 1000, f }); wake(); };
  let tok = 0; const human = () => mode !== 'cpu' || G.B.side === me;
  function moveName(B, m) { if (E.mFlag(m) === E.CASTLE) return 'キャスリング（キング ' + E.nm(E.mTo(m)) + '）'; return PN[Math.abs(B.b[E.mFrom(m)])] + ' ' + E.nm(E.mTo(m)) + (E.mPro(m) ? '（' + PN[E.mPro(m)] + 'に変身）' : ''); }
  function setPieces(B, drop) { pcs = []; fly = []; fall = null; spot = 0; sel = null; tg = []; arrows = []; cam.tk = 1; let n = 0; for (const s of E.SQ) if (B.b[s]) { const [u, v] = uvOf(s); pcs.push({ p: B.b[s], s, u, v, z: 0, rot: 0, sq: 0, a: 1, tr: 0, drop: drop && !RM ? { t: -(s & 7) * .012, v: 0, z: .42 } : null }); } }
  const pieceAt = s => pcs.find(p => p.s === s && !p.gone);
  function syncTo(B) { // 待った・もどす：駒をなめらかに元の場所へ
    const left = pcs.slice(), out = []; const need = []; for (const s of E.SQ) if (B.b[s]) { const i = left.findIndex(p => p.s === s && p.p === B.b[s]); if (i >= 0) out.push(left.splice(i, 1)[0]); else need.push(s); }
    for (const s of need) { let i = left.findIndex(p => p.p === B.b[s]); if (i < 0) i = left.findIndex(p => p.p * B.b[s] > 0); const [u, v] = uvOf(s); if (i >= 0) { const p = left.splice(i, 1)[0]; p.p = B.b[s]; p.s = s; p.mv = { t: 0, d: .3, u0: p.u, v0: p.v, u1: u, v1: v, h: .4, q: true }; out.push(p); } else out.push({ p: B.b[s], s, u, v, z: 0, rot: 0, sq: 0, a: 1, tr: 0, drop: { t: 0, v: 0, z: 1.4 } }); } pcs = out; fall = null; spot = 0; cam.tk = 1; }

  // 1手を画面で動かす
  function animMove(m, wasDrag) {
    const B = G.B, f = E.mFrom(m), t = E.mTo(m), fl = E.mFlag(m), p = pieceAt(f), cs = fl === E.EP ? t + (B.side > 0 ? 16 : -16) : t, c = B.b[cs] ? pieceAt(cs) : null; if (!p) return .3; const [u, v] = uvOf(t), ds = Math.hypot(u - p.u, v - p.v);
    const dur = RM ? .16 : wasDrag ? .16 : .30 + ds * .035, kn = Math.abs(p.p) === 2; p.s = t; p.mv = { t: 0, d: dur, u0: p.u, v0: p.v, u1: u, v1: v, z0: p.z, h: wasDrag ? .35 : kn ? 1.15 : c ? .75 : .42, cap: c, pro: E.mPro(m), big: !!c }; p.bob = 0;
    if (c) { c.gone = true; c.hitAt = dur * .78; } if (fl === E.CASTLE) { const kf = t > f, r = pieceAt(kf ? f + 3 : f - 4), rt = kf ? f + 1 : f - 1; if (r) { r.s = rt; const [a, b] = uvOf(rt); r.mv = { t: -dur * .55, d: .4, u0: r.u, v0: r.v, u1: a, v1: b, h: 1.0 }; } return dur + .5; } return dur; }
  function play(m, o) { o = o || {}; const B = G.B, cap = E.mFlag(m) === E.EP ? -B.side : B.b[E.mTo(m)], nmv = moveName(B, m), d = animMove(m, o.drag); if (cap) G.taken.push({ p: cap, at: T + d * .78 + .72 }); sel = null; tg = []; arrows = []; G.hist.push(E.pk(B)); B.make(m); G.mv.push({ m, n: nmv, cap, side: -B.side }); G.last = m; busy = T + d; const k = B.key(); G.keys[k] = (G.keys[k] || 0) + 1; later(() => afterMove(G), d * 1000 + 30); ui(); return d; }
  function result(g) { const B = g.B, L = B.legal(); if (!L.length) return B.inCheck() ? { w: -B.side, t: 'チェックメイト！' } : { w: 0, t: 'ステイルメイト', why: '動ける手がなく、チェックでもないので、引き分けです。' }; if (B.dead()) return { w: 0, t: '引き分け', why: 'のこった駒では、どちらもチェックメイトにできません（駒不足）。' }; if (g.keys[B.key()] >= 3) return { w: 0, t: '引き分け', why: '同じ形が3回出ました。' }; if (B.half >= 100) return { w: 0, t: '引き分け', why: '50手ずつ、駒を取る手もポーンの手もありませんでした。' }; return null; }
  function afterMove(g) {
    if (g !== G) return; const B = G.B; if (mode === 'dojo') return dojoAfter(); if (mode === 'puzzle') return puzAfter(); if (mode === 'brain') return;
    const r = result(G); if (B.inCheck()) checkFx(r); if (r) { finish(r); return; }
    if (mode === 'two') { const n = G.mv.length, gg = G; wk.ask('eval', { fen: B.fen(), hist: G.hist }, (k, x) => { if (k === 'done') { gg.ev[n] = x.ev; ui(); } }); if (turnFlip) later(() => { if (G === gg && !G.over) doFlip(B.side < 0); }, 380); say(tn() + 'の番です。' + (B.inCheck() ? '<b>チェック！</b> キングを守りましょう。' : ''));}
    else if (!human()) cpu(); else { const last = G.mv[G.mv.length - 1]; let s = 'コンピューター：<b>' + last.n + '</b>。'; if (B.inCheck()) s += '<b class="r">チェック！</b> キングをにがす・間に入れる・取る のどれかで守ろう。'; else { const h = hung(B, B.side); s += danger && h.length ? '⚠ ' + PN[Math.abs(B.b[h[0]])] + '（' + E.nm(h[0]) + '）が取られそう。' : 'あなたの番です。'; } say(s); } ui(); }
  const tn = () => G.B.side > 0 ? '白' : '黒';
  function hung(B, side) { const o = B.side, out = []; if (o !== -side) { if (B.inCheck()) return out; B.nul(); } for (const s of E.SQ) { const a = B.b[s] * side; if (a > 0 && a < 6 && E.seeAt(B, s) >= (a === 1 ? 100 : 150)) out.push(s); } if (o !== -side) B.unnul(); return out.sort((x, y) => E.VAL[Math.abs(B.b[y])] - E.VAL[Math.abs(B.b[x])]); }
  function checkFx(r) { const s = G.B.king(G.B.side), [u, v] = uvOf(s), p = pj(u, v, .8); SE.check(); if (!r) { banner = { s: 'チェック！', t: 0, c: '#ff6b4a', d: 1.15 }; if (!RM) shake = .5; ring(u, v, '#ff5a36'); } }
  function cpu() {
    const g = G, k = g.tk, t0 = performance.now(); thinkInfo = { live: null, t: 0 }; say('コンピューターが考えています…'); ui();
    wk.ask('think', { fen: g.B.fen(), hist: g.hist, lv, ms: K.MS5 }, (kk, x) => {
      if (g !== G || g.tk !== k || G.over) return; if (kk === 'it') { thinkInfo.live = x; if (lv >= 3) arrows = x.top.slice(0, 3).map((c, i) => ({ m: c.m, c: i ? '120,190,255' : '255,200,80', a: i ? .35 : .8, w: i ? .10 : .15 })); G.brain = { log: [x], nodes: x.nodes, live: true }; G.brain.log = (G.liveLog = (x.depth === 1 ? [] : G.liveLog || []).concat(x)); drawBrain(); return; }
      const w = Math.max(0, 480 - (performance.now() - t0)); later(() => { if (g !== G || g.tk !== k || G.over) return; const n = G.mv.length; const pre = G.ev[n - 1] === undefined ? 0 : G.ev[n - 1]; G.ev[n] = x.ev; G.ev[n + 1] = x.ev2; const gain = (x.ev - pre) * me; if (n) { const lm = G.mv[n - 1]; if (gain < -220 && lv <= 3) G.coach = 'さっきの手で' + (Math.abs(gain) > 5000 ? 'ピンチに' : 'およそ' + (Math.abs(gain) / 100).toFixed(0) + '点ぶん') + (Math.abs(gain) > 5000 ? 'なりました' : 'そんをしたかも') + '。「待った」で、やりなおせます。'; else G.coach = ''; if (lm.cap && gain > -90) pop(lm.m, 'いい手！', '#ffe08a'); }
        thinkInfo = null; x.names = {}; const nm = m => x.names[m] || (x.names[m] = moveName(g.B, m)); x.log.forEach(l => l.top.forEach(c => nm(c.m))); nm(x.m); nm(x.best); G.brain = x; const co = G.coach; drawBrain(); play(x.m); if (co) later(() => { if (g === G && !G.over && human()) $('cgMsg').innerHTML += ' <span class="co">' + co + '</span>'; }, busy ? 700 : 500); }, w); });
  }
  function finish(r) {
    G.over = r; const n = G.mv.length, B = G.B; let ttl = r.t, sub = r.why || '', win = null, extra = '';
    if (r.w) { const s = B.king(B.side), k = pieceAt(s), [u, v] = uvOf(s), p = pj(u, v, .5); fall = { p: k, th: .03, w: .6, dir: u > 4 ? -1 : 1, n: 0 }; spot = .001; if (!RM) { cam.tk = 1.32; cam.tx = p[0]; cam.ty = p[1]; } banner = { s: 'チェックメイト！', t: 0, c: '#ffd666', d: 2.1 }; }
    if (mode === 'cpu') { win = r.w === me; SV.play[lv]++; if (win) { SV.win[lv]++; const mvs = Math.ceil(n / 2); if (!SV.best[lv] || mvs < SV.best[lv]) { extra = SV.best[lv] ? '🎉 自己ベスト更新！ ' : ''; SV.best[lv] = mvs; } } save(); if (r.w) { ttl = win ? 'あなたの勝ち！' : 'コンピューターの勝ち'; sub = (win ? 'チェックメイトまで ' + Math.ceil(n / 2) + '手。' : 'キングがにげられなくなりました。「待った」で、少し前からやりなおせます。') + extra; } }
    else if (r.w) { ttl = (r.w > 0 ? '白' : '黒') + 'の勝ち！'; sub = 'チェックメイトまで ' + Math.ceil(n / 2) + '手。'; }
    if (r.w && win !== false) { SE.win(); if (!RM) for (let i = 0; i < 70; i++) parts.push({ x: W / 2 + (Math.random() - .5) * W * .7, y: -10 - Math.random() * 60, vx: (Math.random() - .5) * 60, vy: 40 + Math.random() * 120, g: 60, t: 0, d: 2.6 + Math.random(), c: ['#ffd666', '#ff8a5c', '#8fd9c0', '#fff3d6', '#7fb2ff'][i % 5], r: 2 + Math.random() * 3, conf: Math.random() * 6 }); } else SE.lose();
    G.endAt = T + (r.w ? (RM ? .7 : 3) : .7); G.endF = () => { $('ovT').textContent = ttl; $('ovS').textContent = sub; $('ovNext').hidden = !(mode === 'cpu' && win && lv < 5); $('cgOver').hidden = false; drawGraph(); }; say('<b>' + r.t + '</b> ' + sub); ui(); }

  // ---------- ヒント：なぜその手か ----------
  function reason(B0, m, h) {
    const B = E.Board(B0.fen()), side = B.side, f = E.mFrom(m), t = E.mTo(m), a = Math.abs(B.b[f]), cap = E.mFlag(m) === E.EP ? 1 : Math.abs(B.b[t]), out = []; if (h.s > E.MATE - 200) { const n = Math.ceil((E.MATE - h.s) / 2); return n <= 1 ? 'これでチェックメイトです。' : 'ここから ' + n + '手で、かならずチェックメイトにできます。'; }
    const hs = hung(B, side); if (B.inCheck()) out.push('チェックから、キングを守れます'); B.make(m); const back = E.seeAt(B, t), chk = B.inCheck(); const hs2 = []; for (const s of E.SQ) { const q = B.b[s] * side; if (q > 0 && q < 6 && s !== t && E.seeAt(B, s) >= (q === 1 ? 100 : 150)) hs2.push(s); }
    if (E.mPro(m)) out.push('ポーンが' + PN[E.mPro(m)] + 'に変身できます'); if (cap) { const c = K.PT[cap], me_ = K.PT[a]; if (!back) out.push('相手の' + PN[cap] + '（' + c + '点）を、ただで取れます'); else if (c > me_) out.push(PN[a] + '（' + me_ + '点）で、もっと高い' + PN[cap] + '（' + c + '点）を取れます'); else if (c === me_) out.push('同じ点数の駒どうしの、取りかえっこです'); else out.push('取り返されても、そのあとで得をします'); }
    if (hs.includes(f) && !back) out.push('ねらわれていた' + PN[a] + 'が、にげられます'); else if (hs.length && hs2.length < hs.length && !hs.includes(f)) out.push('ねらわれていた' + PN[Math.abs(B.b[hs.find(s => !hs2.includes(s))] || 1)] + 'を守れます');
    B.nul(); const at = B.pseudo(true).filter(x => E.mFrom(x) === t && (Math.abs(B.b[E.mTo(x)]) === 6 || E.VAL[Math.abs(B.b[E.mTo(x)])] > E.VAL[a === 1 ? 1 : a] + 50 || (E.mPro(m) ? 0 : !B.attacked(E.mTo(x), -side) && Math.abs(B.b[E.mTo(x)]) > 1))); const ns = [...new Set(at.map(x => PN[Math.abs(B.b[E.mTo(x)])]))]; const na = new Set(at.map(E.mTo)).size; B.unnul();
    if (na >= 2 && !back) out.push('一度に2つの駒（' + (ns.length > 1 ? ns.slice(0, 2).join('と') : ns[0] + '2つ') + '）をねらえます'); else if (na === 1 && !back && !chk && !cap) out.push('次に、相手の' + ns[0] + 'をねらえます'); if (chk) out.push('チェックなので、相手は守るしかありません');
    if (E.mFlag(m) === E.CASTLE) out.push('キングが安全なすみに入り、ルークも働きはじめます'); const home = side > 0 ? 7 : 0; if (!out.length && (a === 2 || a === 3) && f >> 4 === home) out.push('うしろの' + PN[a] + 'を、働ける所へ出せます'); if (!out.length && a === 1 && [3, 4].includes(t & 7) && [3, 4].includes(t >> 4)) out.push('盤のまん中をおさえると、うしろの駒の通り道が開きます'); if (!out.length && a === 1 && B0.ph <= 8) out.push('ポーンを進めて、変身に近づけます'); if (!out.length && a === 6 && B0.ph <= 8) out.push('駒がへったら、キングも前に出て戦えます');
    if (!out.length) out.push('ほかの手とくらべて、このあとの点数がいちばん高くなります'); return out.slice(0, 2).join('。') + '。'; }
  function hint() { if (busy > T || !G || G.over || !human()) return; if (mode === 'dojo') return dojoHint(); if (mode === 'puzzle') return puzHint(); if (mode === 'brain') return; const g = G, n = G.mv.length; $('bHint').disabled = true; say('いちばん良さそうな手を、さがしています…'); wk.ask('hint', { fen: G.B.fen(), hist: G.hist }, (k, x) => { if (k !== 'done') return; $('bHint').disabled = false; if (g !== G || G.mv.length !== n) return; G.helped++; sel = null; tg = []; arrows = [{ m: x.m, c: '110,230,170', a: .95, w: .17, dash: 1 }]; const p = pieceAt(E.mFrom(x.m)); if (p) p.bob = 2.4; say('💡 <b>' + moveName(G.B, x.m) + '</b>：' + reason(G.B, x.m, x) + '<small>（' + x.depth + '手先まで、' + f0(x.nodes) + '通り読んだ答え）</small>'); }); }
  function undo() { if (busy > T) return; if (mode === 'dojo') return startDojo(dj.i); if (mode === 'puzzle') return startPuz(pz.i); if (mode === 'brain' || !G.mv.length) return; let n = mode === 'cpu' && G.B.side === me ? 2 : 1; if (mode === 'cpu' && G.B.side !== me && !G.over) { wk.drop(); thinkInfo = null; } if (mode === 'cpu' && G.over && G.B.side !== me) n = 1; n = Math.min(n, G.mv.length); if (mode === 'cpu' && me < 0 && G.mv.length - n < 1) return; G.tk = ++tok; for (let i = 0; i < n; i++) { const k = G.B.key(); if (G.keys[k]) G.keys[k]--; const l = G.mv.pop(); if (l.cap) G.taken.pop(); G.hist.pop(); G.B.undo(); } G.ev.length = Math.min(G.ev.length, G.mv.length + 1); G.over = null; G.endF = null; G.last = G.mv.length ? G.mv[G.mv.length - 1].m : 0; $('cgOver').hidden = true; banner = null; arrows = []; sel = null; tg = []; syncTo(G.B); SE.lift(); say('1つ前にもどしました。' + tn() + 'の番です。'); ui(); }

  // ---------- 道場 ----------
  const dj = { i: 0 }; const djSt = (c, B) => c.st.map(E.sq);
  function dojoMin(c) { if (c.min) return c.min; const B = E.Board(c.f), st = djSt(c), full = (1 << st.length) - 1; let q = [{ f: B.fen(), k: 0, pr: 0 }], seen = new Set(), n = 0; while (q.length && n < 14) { const nx = []; for (const o of q) { B.load(o.f); for (const m of B.legal()) { B.make(m); let k = o.k; const i = st.indexOf(E.mTo(m)); if (i >= 0) k |= 1 << i; const pr = o.pr || E.mPro(m) ? 1 : 0; if (k === full && (!c.pro || pr)) return c.min = n + 1; const ff = B.fen().split(' ')[0]; B.undo(); const id = ff + k; if (!seen.has(id)) { seen.add(id); nx.push({ f: ff + ' w - - 0 1', k, pr }); } } } q = nx; n++; } return c.min = n; }
  function startDojo(i) { dj.i = i; const c = DOJO[i]; dj.n = 0; dj.k = 0; dj.ways = dj.ways && dj.wi === i ? dj.ways : {}; dj.wi = i; dj.pr = 0; dj.done = false; GS.dojo = G = newGame({ fen: c.f }); flip = false; size(); setPieces(G.B, true); $('cgOver').hidden = true; banner = null; let s = '<b>' + c.t + '</b> ' + c.h; if (c.st) s += '<small>（いちばん少ない手数：' + dojoMin(c) + '手）</small>'; say(s); if (c.pre) { busy = T + 1.6; const g = G; later(() => { if (g !== G) return; const m = E.find(G.B, c.pre); animMove(m); G.hist.push(E.pk(G.B)); G.B.make(m); G.last = m; busy = T + .5; }, 900); } ui(); }
  function dojoAfter() { const c = DOJO[dj.i], m = G.last, B = G.B; dj.n++;
    if (c.st) { const st = djSt(c), i = st.indexOf(E.mTo(m)); if (i >= 0 && !(dj.k >> i & 1)) { dj.k |= 1 << i; SE.star(); burst(E.mTo(m), '#ffd666', 16); } if (E.mPro(m)) dj.pr = 1; const all = dj.k === (1 << st.length) - 1 && (!c.pro || dj.pr); if (all) { const mn = dojoMin(c), s3 = dj.n <= mn ? 3 : dj.n <= mn + 2 ? 2 : 1; return dojoOk(s3, dj.n + '手でできました。' + (s3 === 3 ? 'いちばん少ない手数です！' : '（' + mn + '手でもできます）')); } const L = E.Board(B.fen()).setSide(1).legal(); if (!L.length) { say('もう動けません。やりなおしてみよう。'); SE.ng(); return; } B.setSide(1); say('いま <b>' + dj.n + '手</b>。のこり ' + (st.length - pop1(dj.k)) + 'こ。' + (c.pro && !dj.pr ? '一番奥まで進むと、変身できます。' : '')); ui(); return; }
    if (c.k === 'check') { const w = G.mv[G.mv.length - 1], kind = Math.abs(B.b[E.mTo(m)]) === 6 ? 'a' : w.cap ? 'c' : 'b'; dj.ways[kind] = 1; const n = Object.keys(dj.ways).length, nm = { a: 'キングがにげた', b: '間に駒を入れて、ふせいだ', c: 'ねらってきた駒を取った' }[kind]; if (n === 3) return dojoOk(3, '3つの守り方を、ぜんぶ見つけました：にげる・ふせぐ・取る。'); SE.star(); pop(m, 'せいかい！', '#ffe08a'); say('✅ <b>' + nm + '</b>。守り方は3つあります。あと ' + (3 - n) + 'つ、見つけてみよう。'); const g = G; later(() => { if (g === G && mode === 'dojo') { const w2 = dj.ways; startDojo(dj.i); dj.ways = w2; say('✅ ' + nm + '。のこりは ' + (3 - n) + 'つ。ほかの守り方は？'); } }, 1500); return; }
    if (c.k === 'castle') return E.mFlag(m) === E.CASTLE ? dojoOk(3, 'キングとルークが、1手で同時に動きました。右にも左にも、できます。') : dojoNg('それも正しい手ですが、いまはキャスリングの練習。キングを横に<b>2マス</b>動かしてみよう。');
    if (c.k === 'ep') return E.mFlag(m) === E.EP ? dojoOk(3, 'ななめに進んだのに、となりのポーンが消えました。これがアンパッサンです。相手が2マス進んだ、すぐ次の手だけ、できます。') : dojoNg('おしい。となりに来た黒のポーンの、<b>うしろのマス</b>へななめに進んでみよう。');
    if (c.k === 'mate') { if (E.isMate(B)) { const s = B.king(-1), k = pieceAt(s); fall = { p: k, th: .03, w: .6, dir: 1, n: 0 }; return dojoOk(3, 'チェックメイト！ キングがねらわれていて、にげる所もありません。'); } if (!B.legal().length) return dojoNg('<b>ステイルメイト！</b> キングはねらわれていないのに、動ける所がありません。これは引き分けです。勝っているときほど注意。'); return dojoNg('まだ、にげられます。クイーンで「チェック」しながら、にげ道もふさごう。'); } }
  const pop1 = k => { let n = 0; while (k) { n += k & 1; k >>= 1; } return n; };
  function dojoOk(st, s) { dj.done = true; const id = DOJO[dj.i].id; if ((SV.dj[id] || 0) < st) SV.dj[id] = st; save(); banner = { s: '★'.repeat(st) + '☆'.repeat(3 - st), t: 0, c: '#ffd666', d: 1.8 }; SE.win(); burst(E.mTo(G.last), '#ffd666', 30); say('🎉 <b>できた！</b> ' + s); $('bNext').hidden = dj.i >= DOJO.length - 1; G.over = { t: '' }; ui(); }
  function dojoNg(s) { SE.ng(); if (!RM) shake = .35; say(s); const g = G; later(() => { if (g !== G) return; if (DOJO[dj.i].pre) startDojo(dj.i); else { G.B.undo(); G.mv.pop(); G.hist.pop(); G.last = 0; syncTo(G.B); ui(); } say(s); }, 1300); busy = T + 1.4; }
  function dojoHint() { const c = DOJO[dj.i], B = G.B; let m = 0; if (c.st) { const st = djSt(c), full = (1 << st.length) - 1; const b = E.Board(B.fen()); let q = [{ f: b.fen(), k: dj.k, pr: dj.pr, r: 0 }], seen = new Set(), n = 0; out: while (q.length && n++ < 14) { const nx = []; for (const o of q) { b.load(o.f); for (const x of b.legal()) { b.make(x); let k = o.k; const i = st.indexOf(E.mTo(x)); if (i >= 0) k |= 1 << i; const pr = o.pr || E.mPro(x) ? 1 : 0, r = o.r || x; if (k === full && (!c.pro || pr)) { m = r; break out; } const ff = b.fen().split(' ')[0]; b.undo(); if (!seen.has(ff + k)) { seen.add(ff + k); nx.push({ f: ff + ' w - - 0 1', k, pr, r }); } } } q = nx; } } else if (c.k === 'castle') m = B.legal().find(x => E.mFlag(x) === E.CASTLE); else if (c.k === 'ep') m = B.legal().find(x => E.mFlag(x) === E.EP); else if (c.k === 'mate') m = E.mates(B, 1)[0]; else if (c.k === 'check') m = B.legal().find(x => { const kd = Math.abs(B.b[E.mFrom(x)]) === 6 ? 'a' : B.b[E.mTo(x)] ? 'c' : 'b'; return !dj.ways[kd]; }); if (m) { arrows = [{ m, c: '110,230,170', a: .95, w: .17, dash: 1 }]; say('💡 矢印のように動かしてみよう：<b>' + moveName(B, m) + '</b>'); } }

  // ---------- チェックメイト問題 ----------
  const pz = { i: 0 };
  function startPuz(i) { pz.i = i; pz.st = 0; pz.miss = 0; pz.keys = null; const c = PUZ[i]; GS.puzzle = G = newGame({ fen: c.f }); flip = false; size(); setPieces(G.B, true); $('cgOver').hidden = true; banner = null; say('<b>問題' + (i + 1) + '　' + c.n + '手でチェックメイト</b>（白の番）。' + c.h); ui(); }
  function puzAfter() { const B = G.B, c = PUZ[pz.i]; if (B.side > 0) { busy = 0; say('相手は <b>' + G.mv[G.mv.length - 1].n + '</b> とにげました。次でチェックメイト！'); ui(); return; } pz.st++;
    if (E.isMate(B)) { const s = B.king(-1), k = pieceAt(s), [u, v] = uvOf(s), p = pj(u, v, .5); fall = { p: k, th: .03, w: .6, dir: u > 4 ? -1 : 1, n: 0 }; const st = pz.miss === 0 ? 3 : pz.miss < 3 ? 2 : 1; if ((SV.pz[c.id] || 0) < st) SV.pz[c.id] = st; save(); banner = { s: 'チェックメイト！', t: 0, c: '#ffd666', d: 2 }; if (!RM) { cam.tk = 1.22; cam.tx = p[0]; cam.ty = p[1]; } SE.win(); burst(s, '#ffd666', 34); G.over = { t: '' }; say('🎉 <b>せいかい！</b> ' + '★'.repeat(st) + ' ' + c.a); $('bNext').hidden = pz.i >= PUZ.length - 1; ui(); later(() => cam.tk = 1, 2200); return; }
    const left = c.n - pz.st; let ok = left > 0 && B.legal().length > 0; const R = B.legal(); let esc = 0; if (ok) for (const r of R) { B.make(r); const k = E.mates(B, left).length; B.undo(); if (!k) { ok = false; esc = r; break; } } else esc = R.length ? R[0] : 0;
    if (ok) { const r = R[(R.length * .5) | 0]; say('いい手！ 相手はどうにげる？'); pop(G.last, 'いい手！', '#ffe08a'); const g = G; busy = T + 1.4; later(() => { if (g === G) play(r); }, 750); return; }
    pz.miss++; SE.ng(); if (!RM) shake = .35; const nm = esc ? moveName(B, esc) : ''; const s = !R.length ? '<b>ステイルメイト</b>です。チェックしていないのに動けなくすると、引き分けになってしまいます。' : 'おしい！ それだと、相手に <b>' + nm + '</b> があります。もう一度。'; say(s); const g = G; busy = T + 1.9; if (esc) arrows = [{ m: esc, c: '255,120,90', a: .9, w: .14, dash: 1 }]; later(() => { if (g !== G) return; B.undo(); G.mv.pop(); G.hist.pop(); if (G.taken.length && G.takenN !== undefined) G.taken.length = G.takenN; G.last = G.mv.length ? G.mv[G.mv.length - 1].m : 0; pz.st--; arrows = []; syncTo(B); busy = T + .3; ui(); }, 1500); }
  function puzHint() { const c = PUZ[pz.i], M = E.mates(G.B, c.n - pz.st); if (!M.length) return; pz.miss++; const p = pieceAt(E.mFrom(M[0])); pz.h = (pz.hk === G.mv.length + ':' + pz.i ? pz.h : 0) + 1; pz.hk = G.mv.length + ':' + pz.i; if (pz.h === 1) { p.bob = 2.6; ring(p.u, p.v, '#6ee6aa'); say('💡 動かすのは <b>' + PN[Math.abs(p.p)] + '（' + E.nm(p.s) + '）</b>です。もう一度おすと、行き先も出ます。'); } else { arrows = [{ m: M[0], c: '110,230,170', a: .95, w: .17, dash: 1 }]; say('💡 <b>' + moveName(G.B, M[0]) + '</b> です。全部の手を調べても、答えはこの1つだけです。'); } }

  // ---------- 効果 ----------
  function ring(u, v, c) { parts.push({ ring: 1, u, v, t: 0, d: .7, c }); }
  function burst(s, c, n) { const [u, v] = uvOf(s), p = pj(u, v, .5); if (RM) n = Math.min(n, 6); for (let i = 0; i < n; i++) { const a = Math.random() * TAU, q = 40 + Math.random() * 130; parts.push({ x: p[0], y: p[1], vx: Math.cos(a) * q, vy: Math.sin(a) * q - 60, g: 260, t: 0, d: .5 + Math.random() * .5, c, r: 1.4 + Math.random() * 2.2 }); } }
  function dust(u, v, n) { const p = pj(u, v, 0); for (let i = 0; i < n; i++) { const a = Math.random() * TAU; parts.push({ x: p[0] + Math.cos(a) * p[2] * .3, y: p[1] + Math.sin(a) * p[2] * .22, vx: Math.cos(a) * 26, vy: Math.sin(a) * 14 - 8, g: 0, t: 0, d: .35 + Math.random() * .2, c: 'rgba(240,214,170,.55)', r: 2 + Math.random() * 3, soft: 1 }); } }
  function pop(m, s, c) { const [u, v] = uvOf(E.mTo(m)); pops.push({ u, v, s, c, t: 0 }); }

  // ---------- うごき ----------
  function step(dt) {
    T += dt; for (let i = 0; i < sched.length; i++) if (sched[i].at <= T) { const f = sched.splice(i--, 1)[0].f; f(); } if (banner && (banner.t += dt) > banner.d) banner = null; shake = Math.max(0, shake - dt * 2.4); const e = 1 - Math.exp(-dt * 5); cam.k += (cam.tk - cam.k) * e; cam.x += (cam.tx - cam.x) * e; cam.y += (cam.ty - cam.y) * e; if (fall && spot < 1) spot = Math.min(1, spot + dt * 1.6); if (!fall) spot = Math.max(0, spot - dt * 3);
    for (const p of pcs) {
      if (p.drop) { const d = p.drop; d.t += dt; if (d.t > 0) { d.v += 26 * dt; d.z -= d.v * dt; if (d.z <= 0) { d.z = 0; if (d.v > 2.4) { if (d.v > 4) { if (!(p.s & 3)) SE.knock(.35); p.w0 = T; p.wa = .05; } d.v = -d.v * .24; } else p.drop = null; } } p.z = d.z; continue; }
      if (p.mv) { const m = p.mv; m.t += dt; const q = clamp(m.t / m.d, 0, 1); if (m.t < 0) continue; const e2 = q < .8 ? (q / .8) : 1, w = e2 * e2 * (3 - 2 * e2); const pu = p.u; p.u = lerp(m.u0, m.u1, w); p.v = lerp(m.v0, m.v1, w); const z0 = m.z0 || 0; p.z = q < .35 ? lerp(z0, m.h, 1 - Math.pow(1 - q / .35, 2)) : q < .7 ? m.h : m.h * (1 - Math.pow((q - .7) / .3, 2)); p.tilt = lerp(p.tilt || 0, clamp((p.u - pu) / Math.max(dt, .001) * .02, -.2, .2), .3); if (m.cap && m.t >= m.d * .72) { hit(m.cap, p, m); m.cap = null; } if (q >= 1) { p.u = m.u1; p.v = m.v1; p.z = 0; p.mv = null; p.w0 = T; p.wa = m.q ? .03 : .085; p.hop = { v: m.h > .6 ? 1.5 : 1.0, z: 0 }; if (!m.q) { SE[m.big ? 'cap' : 'knock'](m.h > .6 ? 1 : .75); dust(p.u, p.v, m.big ? 9 : 5); if (m.big && !RM) shake = Math.max(shake, .22); } if (m.pro) { p.p = m.pro * Math.sign(p.p); burst(p.s, '#fff0b0', 26); SE.star(); } } continue; }
      if (p.drag) { const [tu, tv] = p.drag; const pu = p.u; const k = 1 - Math.exp(-dt * 26); p.u += (tu - p.u) * k; p.v += (tv - p.v) * k; p.z += (.55 - p.z) * k; p.tilt = lerp(p.tilt || 0, clamp((p.u - pu) / Math.max(dt, .001) * .035, -.35, .35), .25); continue; }
      const up = sel === p ? .30 + (RM ? 0 : Math.sin(T * 4) * .03) : 0; if (sel === p || p.z > .001 && !p.hop) p.z += (up - p.z) * (1 - Math.exp(-dt * 16));
      if (sel !== p) { const [u, v] = uvOf(p.s); if (Math.abs(p.u - u) + Math.abs(p.v - v) > .002) { const k = 1 - Math.exp(-dt * 18); p.u += (u - p.u) * k; p.v += (v - p.v) * k; } if (!p.hop && p.z < .004) p.z = 0; }
      if (p.hop) { const h = p.hop; h.v -= 17 * dt; h.z += h.v * dt; if (h.z <= 0) { h.z = 0; if (Math.abs(h.v) > .5) h.v = -h.v * .35; else p.hop = null; } p.z = h.z; }
      if (p.bob > 0) { p.bob -= dt; p.z = Math.max(0, Math.sin(T * 9)) * .22; } p.tilt = (p.tilt || 0) * Math.exp(-dt * 9); }
    for (let i = fly.length - 1; i >= 0; i--) { fly[i].t += dt; if (fly[i].t > fly[i].d) fly.splice(i, 1); }
    if (fall && fall.p && !fall.stop && T > busy) { const f = fall; f.w += 9.5 * Math.sin(f.th) * dt + .35 * dt; f.th += f.w * dt; if (f.th > 1.5) { f.th = 1.5; if (f.w > .5) { SE.knock(.9); if (!f.n && !RM) shake = .4; f.n++; f.w = -f.w * .32; } else f.stop = true; } }
    for (let i = parts.length - 1; i >= 0; i--) { const p = parts[i]; p.t += dt; if (p.t > p.d) { parts.splice(i, 1); continue; } if (!p.ring) { p.vy += (p.g || 0) * dt; p.x += p.vx * dt; p.y += p.vy * dt; } }
    for (let i = pops.length - 1; i >= 0; i--) if ((pops[i].t += dt) > 1.1) pops.splice(i, 1); }
  function hit(c, by, m) { // 取られた駒は、はじかれて盤の外へ
    const i = pcs.indexOf(c); if (i >= 0) pcs.splice(i, 1); const p = pj(c.u, c.v, 0); if (mode !== 'cpu' && mode !== 'two') { fly.push({ p: c.p, x0: p[0], y0: p[1], x1: p[0] + (m.u1 - m.u0) * 40 + 60, y1: -60, s0: p[2], s1: p[2] * .7, t: 0, d: .7 }); burst(m.cap.s, '#e8c890', 10); return; } const [x, y, s] = trayPos(c.p, G.taken.filter(t => t.p * c.p > 0).length - 1); fly.push({ p: c.p, x0: p[0], y0: p[1], x1: x, y1: y, s0: p[2], s1: s, t: 0, d: .72 }); burst(c.s, '#e8c890', 12); }
  const trayPos = (p, i) => { const top = (p > 0) !== flip, s = Math.min(30, W * .07); return [18 + i * s * .72, top ? s * 1.12 : Hh - 5, s * .92]; };

  // ---------- えがく ----------
  function spr(g, p, x, y, s, rot, al, sx, sy) { const k = s / K.SPX * .93, im = IMG[(p > 0 ? 'w' : 'b') + PC[Math.abs(p)]]; if (al < 1) g.globalAlpha = al; if (rot || sx) { g.save(); g.translate(x, y); if (rot) g.rotate(rot); if (sx) g.scale(sx, sy); g.drawImage(im, -K.SW / 2 * k, -K.SB * k, K.SW * k, K.SH * k); g.restore(); } else g.drawImage(im, x - K.SW / 2 * k, y - K.SB * k, K.SW * k, K.SH * k); if (al < 1) g.globalAlpha = 1; }
  const HALO = {}; function halo(g, p, z, al) { const n = (p.p > 0 ? 'w' : 'b') + PC[Math.abs(p.p)]; let c = HALO[n]; const M = 24; if (!c) { c = HALO[n] = document.createElement('canvas'); c.width = K.SW + M * 2; c.height = K.SH + M * 2; const h = c.getContext('2d'); h.shadowColor = 'rgb(110,255,190)'; h.shadowBlur = 20; h.drawImage(IMG[n], M, M, K.SW, K.SH); h.drawImage(IMG[n], M, M, K.SW, K.SH); } const q = pj(p.u, p.v, z), k = q[2] * (1 + z * .05) / K.SPX * .93; g.globalAlpha = al; g.drawImage(c, q[0] - (K.SW / 2 + M) * k, q[1] - (K.SB + M) * k, c.width * k, c.height * k); g.globalAlpha = 1; }
  function shd(g, p, u, v, z, al) { const q = pj(u + z * .57, v - z * .34, 0), k = q[2] / 46 * (1 + z * .12), n = 's' + (Math.abs(p) === 2 ? (p > 0 ? 'w' : 'b') : '') + PC[Math.abs(p)]; g.globalAlpha = al * .62 * (1 - Math.min(.55, z * .35)); g.drawImage(IMG[n], q[0] - 40 * k, q[1] - 60 * k, 120 * k, 100 * k); g.globalAlpha = 1; }
  function quad(g, s, c, inset) { const [u, v] = uvOf(s), i = .5 - (inset || 0), a = pj(u - i, v - i), b = pj(u + i, v - i), d = pj(u + i, v + i), e = pj(u - i, v + i); g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.lineTo(d[0], d[1]); g.lineTo(e[0], e[1]); g.closePath(); if (c) { g.fillStyle = c; g.fill(); } }
  function disc(g, u, v, r) { const p = pj(u, v); g.beginPath(); g.ellipse(p[0], p[1], r * p[2], r * p[2] * SE_, 0, 0, TAU); }
  function arrow(g, a) { const [u0, v0] = uvOf(E.mFrom(a.m)), [u1, v1] = uvOf(E.mTo(a.m)), dx = u1 - u0, dy = v1 - v0, L = Math.hypot(dx, dy), nx = -dy / L, ny = dx / L, w = a.w, h = .42, e = L - h, P = [[0, w * .6], [e, w], [e, w * 2.3], [L, 0], [e, -w * 2.3], [e, -w], [0, -w * .6]].map(([t, n]) => pj(u0 + dx / L * t + nx * n, v0 + dy / L * t + ny * n, .06)); g.beginPath(); P.forEach((p, i) => g[i ? 'lineTo' : 'moveTo'](p[0], p[1])); g.closePath(); const al = a.a * (a.dash ? .72 + .28 * Math.sin(T * 6) : 1); g.fillStyle = 'rgba(' + a.c + ',' + al * .75 + ')'; g.fill(); g.lineWidth = 1.4; g.strokeStyle = 'rgba(20,10,4,' + al * .55 + ')'; g.stroke(); }
  function star(g, x, y, r) { g.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, q = i & 1 ? r * .46 : r; g.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); } g.closePath(); }
  const attract = () => G && !G.over && ((mode === 'cpu' && G.B.side === me) || mode === 'two') && G.mv.length < 1 && !sel && me > 0;
  function draw() {
    const g = cx; if (!layer || !G) return; g.setTransform(1, 0, 0, 1, 0, 0); g.setTransform(dpr, 0, 0, dpr, 0, 0); g.imageSmoothingQuality = 'high'; const sh = RM ? 0 : shake; g.save(); if (sh > 0) g.translate(Math.sin(T * 71) * sh * 6, Math.cos(T * 63) * sh * 5); if (cam.k > 1.002) { g.translate(W / 2, Hh / 2); g.scale(cam.k, cam.k); const m = (1 - 1 / cam.k) / 2; g.translate(-clamp(cam.x, W * (.5 - m), W * (.5 + m)), -clamp(cam.y, Hh * (.5 - m), Hh * (.5 + m))); } g.drawImage(layer, 0, 0, W, Hh);
    const B = G.B; if (G.last && mode !== 'brain') { quad(g, E.mFrom(G.last), 'rgba(255,205,70,.26)'); quad(g, E.mTo(G.last), 'rgba(255,205,70,.40)'); }
    if (!G.over && B.inCheck() && T > busy) { const [u, v] = uvOf(B.king(B.side)), p = pj(u, v), r = p[2] * .85, q = g.createRadialGradient(p[0], p[1], 2, p[0], p[1], r); q.addColorStop(0, 'rgba(255,50,20,' + (.75 + .2 * Math.sin(T * 7)) + ')'); q.addColorStop(1, 'rgba(255,40,10,0)'); g.fillStyle = q; quad(g, B.king(B.side)); g.fill(); g.strokeStyle = 'rgba(255,90,50,.9)'; g.lineWidth = 2; g.stroke(); }
    if (danger && mode === 'cpu' && human() && !G.over && T > busy) { if (G.hk !== G.mv.length) { G.hk = G.mv.length; G.hu = hung(B, me); } for (const s of G.hu) { const [u, v] = uvOf(s); disc(g, u, v, .44); g.strokeStyle = 'rgba(255,96,60,' + (.65 + .3 * Math.sin(T * 5)) + ')'; g.lineWidth = 2.5; g.stroke(); } }
    if (mode === 'dojo' && DOJO[dj.i].st) DOJO[dj.i].st.forEach((n, i) => { if (dj.k >> i & 1) return; const s = E.sq(n); if (B.b[s]) { const [u, v] = uvOf(s); disc(g, u, v, .46); g.strokeStyle = '#ffd666'; g.lineWidth = 2.5; g.stroke(); return; } const [u, v] = uvOf(s), bz = .22 + (RM ? 0 : Math.sin(T * 3 + i) * .06), p = pj(u, v, bz), q = pj(u + .1, v - .05); g.fillStyle = 'rgba(10,4,0,.4)'; g.beginPath(); g.ellipse(q[0], q[1], p[2] * .24, p[2] * .1, 0, 0, TAU); g.fill(); g.save(); g.translate(p[0], p[1]); g.scale(RM ? 1 : .55 + .45 * Math.abs(Math.cos(T * 1.4 + i)), 1); star(g, 1.2, 1.6, p[2] * .3); g.fillStyle = '#a86a10'; g.fill(); star(g, 0, 0, p[2] * .3); const gg = g.createLinearGradient(-8, -10, 8, 10); gg.addColorStop(0, '#fff3b8'); gg.addColorStop(.5, '#ffd042'); gg.addColorStop(1, '#e89a18'); g.fillStyle = gg; g.fill(); g.restore(); });
    if (sel) { quad(g, sel.s, 'rgba(90,220,190,.42)'); for (const t of tg) { const [u, v] = uvOf(t.s), pu = RM ? 0 : Math.sin(T * 5 + u + v) * .015; if (t.cap) { disc(g, u, v, .43 + pu); g.strokeStyle = t.bad ? '#ff8a5c' : '#ffd042'; g.lineWidth = 3.4; g.stroke(); } else { disc(g, u + .02, v + .03, .17 + pu); g.fillStyle = 'rgba(0,0,0,.35)'; g.fill(); disc(g, u, v, .165 + pu); g.fillStyle = t.bad ? 'rgba(255,122,82,.95)' : 'rgba(110,232,180,.95)'; g.fill(); } if (t.bad) { const p = pj(u, v); g.fillStyle = '#5a1000'; g.font = '900 ' + p[2] * .26 + 'px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; if (!t.cap) g.fillText('!', p[0], p[1] + .5); } if (t.s === hov) { quad(g, t.s, 'rgba(255,255,255,.28)'); } } }
    if (attract()) for (const s of [E.sq('e2'), E.sq('g1')]) { const [u, v] = uvOf(s); disc(g, u, v, .46); g.fillStyle = 'rgba(110,232,180,' + (.35 + .25 * Math.sin(T * 5)) + ')'; g.fill(); }
    for (const a of parts) if (a.ring) { const q = a.t / a.d; disc(g, a.u, a.v, .3 + q * 1.1); g.strokeStyle = a.c; g.globalAlpha = 1 - q; g.lineWidth = 4 * (1 - q) + .5; g.stroke(); g.globalAlpha = 1; }
    if (spot > 0) { g.fillStyle = 'rgba(8,4,2,' + .5 * spot + ')'; g.fillRect(-W, -Hh, W * 3, Hh * 3); if (fall && fall.p) { const p = pj(fall.p.u, fall.p.v), r = p[2] * 2.3, q = g.createRadialGradient(p[0], p[1], 2, p[0], p[1], r); q.addColorStop(0, 'rgba(255,226,150,' + .55 * spot + ')'); q.addColorStop(1, 'rgba(255,220,140,0)'); g.fillStyle = q; g.beginPath(); g.arc(p[0], p[1], r, 0, TAU); g.fill(); } }
    for (const a of arrows) if (!a.top) arrow(g, a);
    const at = attract() && !RM; const L = pcs.slice().sort((a, b) => a.v - b.v || a.u - b.u); for (const p of L) shd(g, p.p, p.u, p.v, zz(p, at), p.a);
    const glow = p => at && T > 1.1 && (p.s === 100 || p.s === 118) || p === sel; const lift = []; for (const p of L) { if (p.drag || (p.mv && p.z > .3)) { lift.push(p); continue; } if (glow(p)) halo(g, p, zz(p, at), .75 + .25 * Math.sin(T * 6)); pc(g, p, at); } for (const p of lift) pc(g, p, at); for (const a of arrows) if (a.dash) arrow(g, Object.assign({}, a, { a: a.a * .5 }));
    // 取った駒
    for (const c of [1, -1]) { let i = 0, sum = 0; for (const t of G.taken) if (t.p * c > 0) { const [x, y, s] = trayPos(t.p, i++); if (T < t.at) continue; g.globalAlpha = .4; g.fillStyle = '#000'; g.beginPath(); g.ellipse(x + s * .18, y - 1, s * .42, s * .16, 0, 0, TAU); g.fill(); g.globalAlpha = 1; spr(g, t.p, x, y, s, 0, 1); } }
    for (const f of fly) { const q = f.t / f.d, e = q * q * (3 - 2 * q), x = lerp(f.x0, f.x1, e), y = lerp(f.y0, f.y1, e) - Math.sin(q * Math.PI) * 70; spr(g, f.p, x, y, lerp(f.s0, f.s1, e), q * TAU * (f.x1 > f.x0 ? 1 : -1), 1); }
    for (const a of parts) if (!a.ring) { g.globalAlpha = Math.max(0, 1 - a.t / a.d) * (a.soft ? .7 : 1); g.fillStyle = a.c; if (a.conf !== undefined) { g.save(); g.translate(a.x, a.y); g.rotate(a.conf + a.t * 5); g.fillRect(-a.r, -a.r * .5 * Math.abs(Math.cos(a.t * 7 + a.conf)), a.r * 2, a.r * 1.4); g.restore(); } else { g.beginPath(); g.arc(a.x, a.y, a.r * (a.soft ? 1 + a.t * 3 : 1), 0, TAU); g.fill(); } } g.globalAlpha = 1;
    for (const p of pops) { const [u, v] = [p.u, p.v], q = pj(u, v, 1.3), k = Math.min(1, p.t * 7); txt(g, p.s, q[0], q[1] - p.t * 16, 17 * (k + (1 - k) * 1.6), p.c, Math.min(1, (1.1 - p.t) * 4)); }
    if (at && T > 1.3) { const p = pj(4.5, 6.5, 1.25); txt(g, '光る駒をタップ！', p[0], p[1] - 6 + Math.sin(T * 4) * 2, Math.max(15, W * .042), '#d8ffe9', 1); } else if (sel && G.mv.length < 1 && !SV.ok && (mode === 'cpu' || mode === 'two')) { const p = pj(4, 3.1); txt(g, '緑のマスへ 動かそう', p[0], p[1], Math.max(15, W * .042), '#d8ffe9', 1); }
    if (thinkInfo) { thinkInfo.t += .016; const l = thinkInfo.live, s = l ? l.depth + '手先まで　' + f0(l.nodes) + '通り' : '考え中…'; g.font = '800 12.5px ' + FONT; const w = g.measureText(s).width + 40, y = flip ? Hh - 27 : 5; g.fillStyle = 'rgba(12,18,22,.82)'; rr(g, W - w - 6, y, w, 22, 11); g.fill(); for (let i = 0; i < 3; i++) { g.fillStyle = 'rgba(255,214,102,' + (.35 + .65 * Math.max(0, Math.sin(T * 7 - i * .9))) + ')'; g.beginPath(); g.arc(W - w + 6 + i * 6, y + 11, 2.1, 0, TAU); g.fill(); } g.fillStyle = '#fff'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(s, W - w + 26, y + 11.5); }
    g.restore(); if (banner) { const t = banner.t, k = RM ? 1 : t < .16 ? lerp(2.4, .94, t / .16) : 1 + .06 * Math.exp(-(t - .16) * 9) * Math.sin((t - .16) * 30), a = Math.min(1, t * 9, (banner.d - t) * 4); const fs = Math.min(46, W * .115) * k, kv = fall && fall.p ? fall.p.v : 9, by = Hh * (kv < 4 ? .62 : .30); g.save(); g.globalAlpha = a * .55; const q = g.createLinearGradient(0, 0, W, 0); q.addColorStop(0, 'rgba(0,0,0,0)'); q.addColorStop(.5, 'rgba(12,5,2,.9)'); q.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = q; g.fillRect(0, by - fs * .85, W, fs * 1.7); g.restore(); txt(g, banner.s, W / 2, by, fs, banner.c, a); } }
  const zz = (p, at) => p.z + (at && T > 1.3 && (p.s === 100 || p.s === 118) ? Math.max(0, Math.sin(T * 5 + (p.s === 118 ? 1.6 : 0))) * .26 : 0);
  function pc(g, p, at) { const z = zz(p, at), q = pj(p.u, p.v, z); let r = p.tilt || 0; if (p.w0 !== undefined) { const t = T - p.w0; if (t < .8) r += (RM ? 0 : p.wa) * Math.exp(-t * 7) * Math.sin(t * 34); } if (fall && fall.p === p) { const d = fall.dir, off = .36 * q[2]; g.save(); g.translate(q[0] + d * off, q[1]); g.rotate(d * fall.th); g.translate(-d * off, 0); spr(g, p.p, 0, 0, q[2], 0, 1); g.restore(); return; } const sq = p.w0 !== undefined && T - p.w0 < .12 && !RM ? 1 - .05 * Math.sin((T - p.w0) / .12 * Math.PI) : 1; spr(g, p.p, q[0], q[1], q[2] * (1 + z * .05), r, p.a, sq < 1 ? 2 - sq : 0, sq); }
  function txt(g, s, x, y, fs, c, a) { g.save(); g.globalAlpha = clamp(a, 0, 1); g.font = '900 ' + fs + 'px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; const w = g.measureText(s).width / 2 + 6; x = clamp(x, w, Math.max(w, W - w)); g.lineJoin = 'round'; g.lineWidth = Math.max(3.5, fs * .2); g.strokeStyle = 'rgba(28,10,4,.92)'; g.strokeText(s, x, y); g.fillStyle = c; g.fillText(s, x, y); g.restore(); }
  function rr(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }

  // ---------- 入力 ----------
  let hov = -1, drag = null;
  const canAct = () => G && !G.over && T > busy && human() && mode !== 'brain' && !pcs.some(p => p.drop && p.drop.z > .5) && $('cgPro').hidden && !(mode === 'dojo' && dj.done) && !(mode === 'puzzle' && G.B.side < 0);
  function near(px, py, list, B) { let best = null, bd = 1e9; const [gu, gv] = unpj(px, py), gs = sqOf(gu, gv); for (const s of list) { const [u, v] = uvOf(s), p = pj(u, v), hgt = B.b[s] ? [0, .5, .72, .78, .55, .84, .92][Math.abs(B.b[s])] * p[2] : 0, y = clamp(py, p[1] - hgt, p[1]); let d = Math.hypot((px - p[0]) * 1.0, (py - y) * (B.b[s] ? 1 : 1.1)) / p[2]; if (s === gs) d -= .16; if (d < bd) { bd = d; best = s; } } return bd < .72 ? best : -1; }
  function select(s) { const p = pieceAt(s); if (!p) return; sel = p; arrows = arrows.filter(a => a.dash); SE.lift(); const B = G.B, bd = E.Board(B.fen()), seen = {}; tg = []; for (const m of B.legal()) if (E.mFrom(m) === s && !seen[E.mTo(m)]) { seen[E.mTo(m)] = 1; const cap = E.mFlag(m) === E.EP ? 100 : E.VAL[Math.abs(B.b[E.mTo(m)])]; let bad = false; if (danger && (mode === 'cpu' || mode === 'two') && Math.abs(p.p) !== 6) { bd.make(m); bad = E.seeAt(bd, E.mTo(m)) - cap > 60; bd.undo(); } tg.push({ s: E.mTo(m), cap: !!cap, bad }); } const a = Math.abs(p.p); if (mode === 'cpu' || mode === 'two') { const b = tg.some(t => t.bad); say('<b>' + PN[a] + '</b>（' + (a === 6 ? 'いちばん大事' : K.PT[a] + '点') + '）：' + K.HOW[a] + (tg.length ? (b ? ' <span class="r">赤い「!」は、取られそうなマス。</span>' : '') : ' いまは動ける所がありません。')); } }
  function go(t, dr) { const f = sel.s, L = G.B.legal().filter(m => E.mFrom(m) === f && E.mTo(m) === t); if (!L.length) return false; if (!SV.ok) { SV.ok = 1; save(); } if (E.mPro(L[0])) { askPro(L, dr); return true; } G.takenN = G.taken.length; play(L[0], { drag: dr }); return true; }
  function askPro(L, dr) { const g = G, c = G.B.side > 0 ? 'w' : 'b', box = $('cgPro'); $('proB').innerHTML = ''; [5, 4, 3, 2].forEach(p => { const m = L.find(x => E.mPro(x) === p); if (!m) return; const b = document.createElement('button'); b.type = 'button'; b.dataset.p = p; b.innerHTML = '<img alt="" src="' + SPR[c + PC[p]] + '">' + PN[p] + '<small>' + K.PT[p] + '点</small>'; b.onclick = () => { box.hidden = true; if (g !== G) return; G.takenN = G.taken.length; play(m, { drag: dr }); }; $('proB').appendChild(b); }); box.hidden = false; }
  const xy = e => { const r = cv.getBoundingClientRect(); return [(e.clientX - r.left) * W / r.width, (e.clientY - r.top) * Hh / r.height]; };
  function hitAt(x, y) { const B = G.B, own = pcs.filter(p => p.p * B.side > 0 && !p.gone).map(p => p.s), L = sel ? own.concat(tg.map(t => t.s)) : own; return near(x, y, L, B); }
  cv.addEventListener('pointerdown', e => { if (e.button) return; lastTouch = T; const [x, y] = xy(e); if (mode === 'brain') return; if (!canAct()) { if (G && G.over && mode === 'cpu') { } return; } const s = hitAt(x, y); if (s < 0) { if (sel) { sel = null; tg = []; } else if (sqOf(...unpj(x, y)) >= 0) { const q = sqOf(...unpj(x, y)); if (G.B.b[q] * G.B.side < 0 && mode === 'cpu') say('それは相手の駒（' + PN[Math.abs(G.B.b[q])] + '）です。' + K.HOW[Math.abs(G.B.b[q])]); } return; }
    if (sel && tg.some(t => t.s === s)) { go(s); return; } const again = sel && sel.s === s; if (!again) select(s); drag = { id: e.pointerId, x, y, on: false, p: sel, again }; });
  addEventListener('pointermove', e => { const [x, y] = xy(e); if (!drag || drag.id !== e.pointerId) { if (sel && e.pointerType === 'mouse') { const s = near(x, y, tg.map(t => t.s), G.B); hov = s; } return; } if (!drag.on && Math.hypot(x - drag.x, y - drag.y) > 9) { drag.on = true; } if (drag.on && drag.p === sel && sel) { const [u, v] = unpj(x, y + (e.pointerType === 'mouse' ? 6 : 0)); sel.drag = [clamp(u, -.6, 8.6), clamp(v, -.6, 8.6)]; const s = sqOf(u, v); hov = tg.some(t => t.s === s) ? s : -1; } });
  const endDrag = e => { if (!drag || drag.id !== e.pointerId) return; const d = drag; drag = null; const p = d.p; if (p) p.drag = null; const h = hov; hov = -1; if (d.on && sel === p && p) { let t = h; if (t < 0) { const [x, y] = xy(e); t = near(x, y, tg.map(q => q.s), { b: {} }); } if (e.type === 'pointerup' && t >= 0 && canAct()) { if (go(t, true)) return; } } else if (d.again) { sel = null; tg = []; } };
  addEventListener('pointerup', endDrag); addEventListener('pointercancel', endDrag);
  // 指で駒をさわったときだけ、画面のスクロールを止める（ほかの所はスクロールできる）
  cv.addEventListener('touchstart', e => { if (e.touches.length > 1 || !canAct()) return; const [x, y] = xy(e.touches[0]); if (hitAt(x, y) >= 0) e.preventDefault(); }, { passive: false });
  // キーボード：矢印でマスをえらび、Enter / スペースで決める
  let kc = -1; cv.addEventListener('keydown', e => { const d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key]; if (d) { e.preventDefault(); if (kc < 0) kc = E.sq('e2'); let [u, v] = uvOf(kc); u = clamp(u + d[0], .5, 7.5); v = clamp(v + d[1], .5, 7.5); kc = sqOf(u, v); hov = kc; kshow = T + 4; } else if ((e.key === 'Enter' || e.key === ' ') && kc >= 0) { e.preventDefault(); if (!canAct()) return; if (sel && tg.some(t => t.s === kc)) go(kc); else if (G.B.b[kc] * G.B.side > 0) select(kc); else { sel = null; tg = []; } } else if (e.key === 'Escape') { sel = null; tg = []; } }); let kshow = 0;

  // ---------- 文字・ボタン ----------
  const say = s => { $('cgMsg').innerHTML = s; };
  function ui() { dirty();
    if (!G) return; const B = G.B, n = G.mv.length; document.querySelectorAll('[data-mode]').forEach(b => { const on = b.dataset.mode === mode; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }); document.querySelectorAll('[data-lv]').forEach(b => { const i = +b.dataset.lv; b.classList.toggle('on', i === lv); b.setAttribute('aria-pressed', i === lv); b.querySelector('small').textContent = SV.win[i] ? '🏆' + SV.win[i] + '勝' : K.LVS[i]; });
    $('rowLv').hidden = mode !== 'cpu'; $('rowTwo').hidden = mode !== 'two'; $('rowDojo').hidden = mode !== 'dojo'; $('rowPuz').hidden = mode !== 'puzzle'; $('rowAct').hidden = mode === 'brain'; $('boxBrain').hidden = mode !== 'brain'; $('boxNow').hidden = mode !== 'cpu'; $('boxMini').hidden = mode !== 'brain'; $('cgPlay').classList.toggle('br', mode === 'brain'); $('cgBar').hidden = !(mode === 'cpu' || mode === 'two'); $('rowPlus').hidden = !(mode === 'cpu' || mode === 'two'); $('bNew').hidden = !(mode === 'cpu' || mode === 'two');
    $('bUndo').firstChild.textContent = mode === 'dojo' || mode === 'puzzle' ? 'やりなおす' : '↩ 待った'; $('bUndo').disabled = (mode === 'cpu' || mode === 'two') && !n; if (!(G.over && (mode === 'dojo' || mode === 'puzzle'))) $('bNext').hidden = true; $('bDanger').classList.toggle('on', danger); $('bDanger').setAttribute('aria-pressed', danger); $('bTurn').classList.toggle('on', turnFlip); $('bTurn').setAttribute('aria-pressed', turnFlip); $('bSide').textContent = me > 0 ? '⚪ あなたは白（先手）' : '⚫ あなたは黒（後手）';
    let ev = 0; for (let i = n; i >= 0; i--) if (G.ev[i] !== undefined) { ev = G.ev[i]; break; } const w = G.over && G.over.w !== undefined ? (G.over.w > 0 ? 100 : G.over.w < 0 ? 0 : 50) : 100 / (1 + Math.pow(10, -ev / 400)); $('barI').style.width = clamp(w, 3, 97) + '%'; $('barT').textContent = G.over ? 'おわり' : Math.abs(ev) < 60 ? 'ごかく' : (ev > 0 ? '白' : '黒') + 'が' + (Math.abs(ev) > 5000 ? '勝ちそう' : Math.abs(ev) > 450 ? 'とても有利' : Math.abs(ev) > 180 ? '有利' : '少し有利'); $('barN').textContent = (Math.floor(n / 2) + 1) + '手目・' + (B.side > 0 ? '白' : '黒') + 'の番';
    document.querySelectorAll('[data-dj]').forEach(b => { const i = +b.dataset.dj, s = SV.dj[DOJO[i].id] || 0; b.classList.toggle('on', i === dj.i); b.querySelector('small').textContent = '★'.repeat(s) + '☆'.repeat(3 - s); }); document.querySelectorAll('[data-pz]').forEach(b => { const i = +b.dataset.pz, s = SV.pz[PUZ[i].id] || 0; b.classList.toggle('on', i === pz.i); b.querySelector('small').textContent = '★'.repeat(s) + '☆'.repeat(3 - s); });
    $('recW').textContent = SV.win.reduce((a, b) => a + b, 0) + '勝'; $('recWS').textContent = SV.play.reduce((a, b) => a + b, 0) + '局のうち'; let mx = 0; for (let i = 1; i <= 5; i++) if (SV.win[i]) mx = i; $('recL').textContent = mx ? 'レベル' + mx : '—'; $('recLS').textContent = mx ? '最短 ' + SV.best[mx] + '手で勝ち' : 'まだこれから'; const ds = DOJO.reduce((a, c) => a + (SV.dj[c.id] || 0), 0), ps = PUZ.reduce((a, c) => a + (SV.pz[c.id] || 0), 0); $('recD').textContent = '★' + ds + ' / ' + DOJO.length * 3; $('recP').textContent = '★' + ps + ' / ' + PUZ.length * 3;
    let h = ''; const base = G.start === E.START; G.mv.forEach((m, i) => { if (i % 2 === 0) h += '<span><i>' + (i / 2 + 1) + '</i>'; h += (m.side > 0 ? '白 ' : '黒 ') + m.n + (m.cap ? '×' : '') + (i % 2 ? '</span>' : '　'); }); $('cgLog').innerHTML = h || 'まだ、だれも指していません。'; }
  function doFlip(v) { if (flip === v) return; flip = v; size(); for (const p of pcs) { p.mv = { t: 0, d: RM ? .01 : .5, u0: p.u, v0: p.v, u1: uvOf(p.s)[0], v1: uvOf(p.s)[1], h: .25, q: true }; } busy = T + .52; }
  function setMode(m) { if (m !== mode) { wk.drop(); thinkInfo = null; } if (mode === 'cpu' && G) G.tk = ++tok; mode = m; banner = null; arrows = []; $('cgOver').hidden = true; $('cgPro').hidden = true; $('bHint').disabled = false; cam.tk = 1;
    if (m === 'dojo') return startDojo(dj.i); if (m === 'puzzle') return startPuz(pz.i); if (m === 'brain') return startBrain(); if (!GS[m] || GS[m].over) { startGame(); return; } G = GS[m]; const f = m === 'cpu' ? me < 0 : turnFlip && G.B.side < 0; flip = f; size(); setPieces(G.B, false); G.taken.forEach(t => t.at = 0); say(tn() + 'の番です。'); ui(); if (m === 'cpu' && !human()) cpu(); }
  function startGame() { wk.drop(); thinkInfo = null; GS[mode] = G = newGame(); flip = mode === 'cpu' && me < 0; size(); setPieces(G.B, true); $('cgOver').hidden = true; banner = null; cam.tk = 1; busy = T + (RM ? 0 : .35); say(mode === 'cpu' ? 'あなたは<b>' + (me > 0 ? '白' : '黒') + '</b>。相手の<b>キング</b>（十字の駒）を、にげられなくしたら勝ちです。' : '白の番です。1台を2人で、かわりばんこにさわります。'); ui(); drawBrain(); if (mode === 'cpu' && !human()) { const g = G; const go1 = () => { if (g !== G) return; if (pcs.some(p => p.drop)) later(go1, 80); else cpu(); }; later(go1, 700); } }
  document.querySelectorAll('[data-mode]').forEach(b => b.onclick = () => setMode(b.dataset.mode)); document.querySelectorAll('[data-lv]').forEach(b => b.onclick = () => { lv = +b.dataset.lv; SV.lv = lv; save(); danger = lv <= 3; if (mode === 'cpu') startGame(); }); document.querySelectorAll('[data-dj]').forEach(b => b.onclick = () => { dj.ways = {}; startDojo(+b.dataset.dj); }); document.querySelectorAll('[data-pz]').forEach(b => b.onclick = () => startPuz(+b.dataset.pz));
  $('bSide').onclick = () => { me = -me; startGame(); }; $('bNew').onclick = () => startGame(); $('bUndo').onclick = undo; $('bHint').onclick = hint; $('bDanger').onclick = () => { danger = !danger; sel = null; tg = []; ui(); }; $('bTurn').onclick = () => { turnFlip = !turnFlip; doFlip(turnFlip && G.B.side < 0); ui(); }; $('bNext').onclick = () => { if (mode === 'dojo') { dj.ways = {}; startDojo(dj.i + 1); } else startPuz(pz.i + 1); };
  $('ovAgain').onclick = () => startGame(); $('ovNext').onclick = () => { lv = Math.min(5, lv + 1); SV.lv = lv; save(); danger = lv <= 3; startGame(); }; $('ovClose').onclick = () => { $('cgOver').hidden = true; cam.tk = 1; }; $('bSnd').onclick = () => { snd = !snd; if (snd && !AC) try { AC = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { } if (AC && AC.state === 'suspended') AC.resume(); $('bSnd').textContent = snd ? '🔊 音あり' : '🔇 音なし'; $('bSnd').setAttribute('aria-pressed', snd); SE.knock(.8); };

  // ---------- 対局の「頭の中」：候補の手と、点数の移り変わり ----------
  const CC = ['#c4442b', '#2c6b86', '#a97a24', '#6a5c82'];
  function cset(c) { const r = c.getBoundingClientRect(); if (!r.width) return null; const d = Math.min(2.5, devicePixelRatio || 1); if (c.width !== Math.round(r.width * d) || c.height !== Math.round(r.height * d)) { c.width = Math.round(r.width * d); c.height = Math.round(r.height * d); } const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, r.width, r.height); return [g, r.width, r.height]; }
  function drawBrain() { const q = cset($('cgNow')); if (!q) return; const [g, w, h] = q, b = G && G.brain; g.textBaseline = 'middle'; if (!b || !b.log || !b.log.length) { g.fillStyle = '#59616c'; g.font = '700 13px ' + FONT; g.textAlign = 'center'; g.fillText('コンピューターが1手指すと、ここに出ます', w / 2, h / 2); $('nowT').innerHTML = ''; return; }
    const log = b.log, last = log[log.length - 1], C = last.top.slice(0, 4), nm = m => (b.names && b.names[m]) || (G.B.b[E.mFrom(m)] ? moveName(G.B, m) : E.uci(m)), X0 = 40, X1 = w - 12, Y0 = 16, Y1 = h - 26; const S = {}; let lo = 1e9, hi = -1e9; const cl = s => clamp(s, -1500, 1500);
    C.forEach(c => { S[c.m] = []; log.forEach(l => { const t = l.top.find(x => x.m === c.m); if (t) { S[c.m].push([l.depth, cl(t.s)]); lo = Math.min(lo, cl(t.s)); hi = Math.max(hi, cl(t.s)); } }); }); if (hi - lo < 100) { const m = (hi + lo) / 2; lo = m - 50; hi = m + 50; } const pd = (hi - lo) * .12; lo -= pd; hi += pd; const D1 = Math.max(2, last.depth), X = d => log.length < 2 ? (X0 + X1) / 2 : lerp(X0, X1 - 6, (d - 1) / (D1 - 1)), Y = s => lerp(Y1, Y0, (s - lo) / (hi - lo));
    g.font = '700 11px ' + FONT; g.strokeStyle = '#e2ded4'; g.fillStyle = '#59616c'; g.lineWidth = 1; const stp = [50, 100, 200, 300, 500, 1000].find(s => (hi - lo) / s < 5) || 1000; for (let s = Math.ceil(lo / stp) * stp; s <= hi; s += stp) { g.beginPath(); g.moveTo(X0, Y(s)); g.lineTo(X1, Y(s)); g.stroke(); g.textAlign = 'right'; g.fillText((s > 0 ? '+' : s < 0 ? '−' : '') + Math.abs(s / 100).toFixed(stp < 100 ? 1 : 0), X0 - 5, Y(s)); } g.textAlign = 'center'; log.forEach(l => g.fillText(l.depth + (log.length > 9 ? '' : '手先'), X(l.depth), h - 11));
    C.slice().reverse().forEach((c, j) => { const i = C.length - 1 - j; g.strokeStyle = g.fillStyle = CC[i]; g.lineWidth = i ? 2 : 3.2; g.beginPath(); S[c.m].forEach(([d, s], k) => g[k ? 'lineTo' : 'moveTo'](X(d), Y(s))); g.stroke(); S[c.m].forEach(([d, s]) => { g.beginPath(); g.arc(X(d) + (log.length < 2 ? (i - 1.5) * 34 : 0), Y(s), i ? 3 : 4.6, 0, TAU); g.fill(); }); });
    let t = '<div class="cand">' + C.map((c, i) => '<span><i style="background:' + CC[i] + '"></i>' + (i + 1) + '. ' + nm(c.m) + ' <b>' + pt(c.s) + '</b></span>').join('') + '</div>'; t += '<p><b>' + last.depth + '手先まで・' + f0(b.nodes) + '通り</b>を読みました' + (b.ms !== undefined ? '（' + (b.ms / 1000).toFixed(2) + '秒）' : '…') + '。'; if (b.m) t += b.why === 'soft' && lv === 5 ? ' さいしょの4手だけは、毎回ちがう展開になるように、点数の近い手からえらびます。指した手：<b>' + nm(b.m) + '</b>。' : b.why === 'random' ? ' 指した手は <b>' + nm(b.m) + '</b>。このレベルは、わざと<b>でたらめ</b>に指すことがあります。' : b.why === 'soft' ? ' いちばんは ' + nm(b.best) + ' ですが、このレベルは、わざと2番目や3番目の手もえらびます。指した手：<b>' + nm(b.m) + '</b>。' : ' いちばん点数の高い <b>' + nm(b.m) + '</b> を指しました。'; $('nowT').innerHTML = t + '</p>'; }
  function drawGraph() { const q = cset($('ovG')); if (!q) return; const [g, w, h] = q, ev = G.ev, n = G.mv.length, a = []; for (let i = 0; i <= n; i++) a.push(ev[i] === undefined ? (a.length ? a[a.length - 1] : 0) : clamp(ev[i], -1200, 1200)); if (G.over.w) a[n] = G.over.w * 1200; const Y = s => h / 2 - (1 / (1 + Math.pow(10, -s / 400)) - .5) * (h - 8), X = i => 4 + i / Math.max(1, n) * (w - 8); g.fillStyle = '#4a342a'; g.fillRect(0, 0, w, h); g.fillStyle = '#f3e4c4'; g.beginPath(); g.moveTo(X(0), h); a.forEach((s, i) => g.lineTo(X(i), Y(s))); g.lineTo(X(n), h); g.fill(); g.strokeStyle = 'rgba(196,68,43,.7)'; g.lineWidth = 1; g.beginPath(); g.moveTo(0, h / 2); g.lineTo(w, h / 2); g.stroke(); let bi = 0, bd = 0; for (let i = 1; i < n; i++) { const d = Math.abs(1 / (1 + Math.pow(10, -a[i] / 400)) - 1 / (1 + Math.pow(10, -a[i - 1] / 400))); if (d > bd) { bd = d; bi = i; } } if (bi && bd > .12) { g.fillStyle = '#c4442b'; g.beginPath(); g.arc(X(bi), Y(a[bi]), 5, 0, TAU); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 1.5; g.stroke(); const m = G.mv[bi - 1]; $('ovN').textContent = '● 流れが大きく変わった手：' + Math.ceil(bi / 2) + '手目の' + (m.side > 0 ? '白' : '黒') + '「' + m.n + '」'; } else $('ovN').textContent = 'さいごまで、流れは大きく変わりませんでした。'; }

  // ---------- 🧠 実験：木の枝を読む ----------
  const LB = { pos: 'mid', d: 2, mode: 'abo', R: {}, pick: -1, an: null, live: {}, run: false }, MNM = { mm: 'ぜんぶ読む', ab: 'アルファベータ', abo: 'アルファベータ＋よい順' };
  function startBrain() { GS.brain = G = newGame({ fen: labFen() }); flip = G.B.side < 0; size(); setPieces(G.B, false); ui(); runLab(); miniMake(); }
  const labFen = () => LB.pos === 'now' && GS.cpu && !GS.cpu.over ? GS.cpu.B.fen() : (LABP[LB.pos] || LABP.mid);
  function runLab() { wkLab.cancel(); LB.R = {}; LB.live = {}; LB.an = null; LB.pick = -1; LB.run = true; LB.story = LB.d > 1; LB.mode = LB.d > 1 && LB.d < 4 ? 'mm' : 'abo'; if (LB.d > 3) LB.story = false; arrows = []; labUi(); say('コンピューターが、' + LB.d + '手先までの枝を読んでいます。'); wkLab.ask('lab', { fen: labFen(), depth: LB.d, modes: ['abo', 'ab', 'mm'] }, (k, x) => { if (k === 'n') LB.live[x.mode] = x.n; if (k === 'part') { LB.R[x.mode] = x; if (x.mode === LB.mode) startAnim(); } if (k === 'done') { LB.run = false; const r = LB.R; say('答えはどれも同じ <b>' + moveName(G.B, r.mm.best) + '（' + pt(r.mm.score) + '）</b>。でも、読んだ数は <b>' + f0(r.mm.nodes) + '</b> → <b>' + f0(r.abo.nodes) + '</b>。' + (r.mm.nodes / r.abo.nodes >= 2 ? 'およそ' + (r.mm.nodes / r.abo.nodes).toFixed(r.mm.nodes / r.abo.nodes < 10 ? 1 : 0) + '分の1です。' : '')); } labUi(); }); }
  function startAnim() { const r = LB.R[LB.mode]; if (!r) return; const seq = []; r.tr.forEach((t, i) => { if (!t.r.length) seq.push([i, -1, t.n]); t.r.forEach((q, j) => { if (q.n) seq.push([i, j, q.n]); }); }); let c = 0; const cum = seq.map(s => c += s[2]); LB.an = { seq, cum, tot: c, t: 0, d: RM ? .01 : clamp(2 + seq.length / 500, 2.4, 5), i: 0 }; LB.pick = -1; }
  function labUi() { document.querySelectorAll('[data-lp]').forEach(b => { b.classList.toggle('on', b.dataset.lp === LB.pos); }); $('lpNow').disabled = !(GS.cpu && !GS.cpu.over && GS.cpu.mv.length); document.querySelectorAll('[data-ld]').forEach(b => b.classList.toggle('on', +b.dataset.ld === LB.d)); const r = LB.R, mx = r.mm ? r.mm.nodes : Math.max(1, LB.live.mm || 0, r.ab ? r.ab.nodes : 0, r.abo ? r.abo.nodes : 0); $('labBars').innerHTML = ['mm', 'ab', 'abo'].map(m => { const n = r[m] ? r[m].nodes : LB.live[m] || 0; return '<button type="button" data-lm="' + m + '" class="' + (m === LB.mode ? 'on' : '') + '"><span>' + MNM[m] + '</span><b>' + (n ? f0(n) + (r[m] ? '' : '…') : LB.run ? '計算中…' : '—') + '</b><i><u style="width:' + Math.max(n ? .6 : 0, n / mx * 100) + '%"></u></i><small>' + (r[m] ? (m === 'mm' ? '100%' : (n / (r.mm ? r.mm.nodes : n) * 100).toFixed(1) + '%') + '・' + (r[m].ms < 1000 ? r[m].ms + 'ミリ秒' : (r[m].ms / 1000).toFixed(1) + '秒') : '') + '</small></button>'; }).join(''); document.querySelectorAll('[data-lm]').forEach(b => b.onclick = () => { LB.story = false; LB.mode = b.dataset.lm; startAnim(); labUi(); }); }
  let fanGeo = null, fanDirty = true;
  function drawFan(dt) {
    const r = LB.R[LB.mode], q = cset($('cgFan')); if (!q) return; const [g, w, h] = q, bg = g.createRadialGradient(w / 2, h - 40, 10, w / 2, h - 40, h * 1.1); bg.addColorStop(0, '#2b4c57'); bg.addColorStop(.55, '#14272f'); bg.addColorStop(1, '#0a151b'); g.fillStyle = bg; g.fillRect(0, 0, w, h);
    if (!r || !LB.an) { g.fillStyle = '#cfe3ea'; g.font = '700 14px ' + FONT; g.textAlign = 'center'; g.fillText('枝をのばしています…', w / 2, h / 2); return; }
    const an = LB.an; an.t += dt; const pr = clamp(an.t / an.d, 0, 1), S = an.seq, fr = pr * S.length, n = Math.min(S.length, Math.floor(fr)), ox = w / 2, oy = h - 38, R = Math.min(w / 2 - 10, h - 82), R0 = 13, R1 = R * .42, R2 = LB.d > 2 ? R * .84 : R, a0 = Math.PI * 1.02, a1 = -Math.PI * .02, N = r.tr.length, AW = (a0 - a1) / N, fan = AW * .9, mm = LB.mode === 'mm'; fanGeo = { ox, oy, R, a0, AW, N };
    const pol = (a, d) => [ox + Math.cos(a) * d, oy - Math.sin(a) * d], ang = i => a0 - (i + .5) * AW, lp = (g, a, b, d0, d1) => { const p = pol(a, d0), s = pol(b, d1); g.moveTo(p[0], p[1]); g.lineTo(s[0], s[1]); };
    const lim = {}, si = n ? S[n - 1][0] : -1, nds = n ? an.cum[n - 1] : 0; for (let i = 0; i < n; i++) lim[S[i][0]] = S[i][1]; if (!an.end) { an.end = {}; S.forEach((s, k) => an.end[s[0]] = (k + 1) / S.length * an.d); }
    let cut = 0, bi = -1, bs = -1e9; const mxn = Math.log(1 + Math.max(...r.tr.map(t => Math.max(1, ...t.r.map(x => x.n))))), M0 = r.tr.reduce((a, t) => a + t.r.length, 0) || 1, thin = clamp(R * 3 / M0, .5, 2); g.lineCap = 'butt';
    const A = new Path2D(), B2 = new Path2D(), C = new Path2D(), F1 = new Path2D(), O = new Path2D(), PK = new Path2D(), T1 = new Path2D(), T0 = new Path2D(); const fl = [];
    for (let i = 0; i < N; i++) { const t = r.tr[i], a = ang(i), on = i <= si || pr >= 1, dn = on && (i < si || pr >= 1 || !S.some(s => s[0] === i)), M = t.r.length, pk = LB.pick === i; if (dn && !t.bound && t.s > bs) { bs = t.s; bi = i; } lp(on ? T1 : T0, a, a, R0, R1);
      const age = an.t - (an.end[i] || 0); for (let j = 0; j < M; j++) { const b = a + fan / 2 - (j + .5) / M * fan, x = t.r[j]; if (x.n) { if (!on || (!dn && j > (lim[i] === undefined ? -1 : lim[i]))) { if (!mm) lp(O, a, b, R1, R2); continue; } lp(pk ? PK : !dn && lim[i] - j < 5 ? F1 : A, a, b, R1, R2); if (LB.d > 2) { const L = Math.log(1 + x.n) / mxn * (R - R2); lp(B2, b, b, R2 + 1, R2 + 1 + L); } } else if (dn) { cut++; lp(C, a, b, R1, R1 + (R2 - R1) * .10); if (age < .8 && !RM) fl.push([a, b, age]); } else lp(O, a, b, R1, R2); } }
    g.lineWidth = thin; g.strokeStyle = 'rgba(150,185,200,.16)'; g.stroke(O); g.lineWidth = Math.max(.7, thin); g.strokeStyle = 'rgba(127,208,230,.42)'; g.stroke(C);
    const rg = g.createRadialGradient(ox, oy, R1, ox, oy, R2); rg.addColorStop(0, '#c07a34'); rg.addColorStop(1, '#ffd98c'); g.strokeStyle = rg; g.globalAlpha = mm ? clamp(260 * R / 130 / M0 + .6, .7, .95) : .95; g.lineWidth = mm ? thin : Math.max(1.3, thin); g.stroke(A); g.globalAlpha = 1; g.strokeStyle = 'rgba(110,215,235,.8)'; g.lineWidth = mm ? thin : 1.6; g.stroke(B2); g.strokeStyle = '#fffbe8'; g.lineWidth = 1.6; g.stroke(F1); g.strokeStyle = '#fff'; g.lineWidth = Math.max(1.4, thin); g.stroke(PK);
    // 切られた枝は、折れて落ちる
    if (fl.length) { const by = {}; fl.forEach(f => (by[f[2]] = by[f[2]] || []).push(f)); for (const k in by) { const t = +k, P = new Path2D(); by[k].forEach(([a, b]) => { const p = pol(a, R1 + (R2 - R1) * .12), s = pol(b, R2), y = 160 * t * t + 6 * t, x = Math.cos(a) * 34 * t; P.moveTo(p[0] + x, p[1] + y); P.lineTo(s[0] + x * 1.7, s[1] + y * 1.5); }); g.globalAlpha = 1 - t / .8; g.strokeStyle = '#9fdcec'; g.lineWidth = thin * 1.2; g.stroke(P); } g.globalAlpha = 1; }
    const tg_ = g.createRadialGradient(ox, oy, R0, ox, oy, R1); tg_.addColorStop(0, '#4d2f1a'); tg_.addColorStop(1, '#c07a34'); g.lineWidth = clamp(R1 * AW * .42, .8, 4); g.strokeStyle = 'rgba(150,180,195,.25)'; g.stroke(T0); g.strokeStyle = tg_; g.stroke(T1);
    if (LB.pick >= 0) { const P = new Path2D(); lp(P, ang(LB.pick), ang(LB.pick), R0, R1); g.strokeStyle = '#fff'; g.lineWidth = 4; g.stroke(P); }
    if (bi >= 0) { const a = ang(bi), p = pol(a, R1), s = moveName(G.B, r.tr[bi].m), P = new Path2D(); lp(P, a, a, R0, R1); g.strokeStyle = '#ff6a45'; g.lineWidth = 4.5; g.lineCap = 'round'; g.stroke(P); g.fillStyle = '#ff6a45'; g.beginPath(); g.arc(p[0], p[1], 5, 0, TAU); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 1.5; g.stroke(); g.font = '800 12.5px ' + FONT; const tw = g.measureText(s).width + 98, tx = w - tw - 8; g.fillStyle = 'rgba(110,30,14,.95)'; rr(g, tx, 8, tw, 25, 12); g.fill(); spr(g, G.B.b[E.mFrom(r.tr[bi].m)], tx + 73, 29, 19, 0, 1); g.fillStyle = '#ffc7b4'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText('いちばん', tx + 10, 21); g.fillStyle = '#fff'; g.fillText(s, tx + 88, 21); if (LB.pick < 0) { arrows = [{ m: r.tr[bi].m, c: '255,130,90', a: .85, w: .14 }]; if (pr < 1 && si >= 0) arrows.push({ m: r.tr[si].m, c: '255,225,140', a: .5, w: .09 }); } }
    const gl = g.createRadialGradient(ox, oy, 2, ox, oy, 30); gl.addColorStop(0, 'rgba(255,220,150,.75)'); gl.addColorStop(1, 'rgba(255,200,120,0)'); g.fillStyle = gl; g.beginPath(); g.arc(ox, oy, 30, 0, TAU); g.fill(); g.fillStyle = '#ffe9bd'; g.beginPath(); g.arc(ox, oy, 7, 0, TAU); g.fill();
    g.font = '800 13.5px ' + FONT; g.textBaseline = 'alphabetic'; g.textAlign = 'left'; g.fillStyle = '#ffd98a'; g.fillText('読んだ ' + f0(pr >= 1 ? r.nodes : nds), 12, h - 11); g.textAlign = 'right'; g.fillStyle = '#9fdcec'; g.fillText(mm ? '切った枝 0' : '切った枝 ' + f0(cut) + ' ✂', w - 12, h - 11); g.textAlign = 'left'; g.fillStyle = '#fff'; g.font = '800 12.5px ' + FONT; g.fillText(mm ? 'ぜんぶ読む' : LB.mode === 'ab' ? 'アルファベータ' : 'よい順に', 12, 20); if (LB.mode === 'abo') g.fillText('アルファベータ', 12, 36);
    if (LB.story && an.t > an.d + 1.3) { LB.story = false; if (LB.R.abo) { LB.mode = 'abo'; startAnim(); labUi(); } }
    fanDirty = an.t < an.d + .9 || LB.story; }
  $('cgFan').addEventListener('pointerdown', e => { const r = LB.R[LB.mode]; if (!r || !fanGeo) return; const b = $('cgFan').getBoundingClientRect(), x = e.clientX - b.left, y = e.clientY - b.top, f = fanGeo, a = Math.atan2(f.oy - y, x - f.ox), aa = a < -Math.PI / 2 ? a + TAU : a, i = Math.floor((f.a0 - aa) / f.AW), dd = Math.hypot(x - f.ox, y - f.oy); fanDirty = true; LB.story = false; if (i < 0 || i >= f.N || dd < 14) { LB.pick = -1; return; } LB.an.t = LB.an.d; LB.pick = i; const t = r.tr[i], rd = t.r.filter(q => q.n).length, c = t.r.length - rd; let br = null; t.r.forEach(q => { if (q.n && (!br || q.s > br.s)) br = q; }); arrows = [{ m: t.m, c: '255,225,140', a: .95, w: .15 }]; let s = '<b>' + moveName(G.B, t.m) + '</b>：' + (t.bound ? '点数は ' + pt(t.s) + ' <b>より良くならない</b>とわかりました。' : '点数 <b>' + pt(t.s) + '</b>。'); if (br) { G.B.make(t.m); s += '相手の強い返しは ' + moveName(G.B, br.m) + '（青い矢印）。'; G.B.undo(); arrows.push({ m: br.m, c: '110,190,255', a: .9, w: .12 }); } if (t.r.length) s += '返し' + t.r.length + '通りのうち、読んだのは' + rd + '通り' + (c ? '、のこり' + c + '通りは切りました。' : '。'); say(s); });
  document.querySelectorAll('[data-lp]').forEach(b => b.onclick = () => { LB.pos = b.dataset.lp; startBrain(); }); document.querySelectorAll('[data-ld]').forEach(b => b.onclick = () => { LB.d = +b.dataset.ld; runLab(); }); $('labAgain').onclick = () => { if (!LB.run) startAnim(); };

  // ---------- なぜ切れる？（3×3の小さな木） ----------
  const MT = { ord: 'good', t: 0, st: [], leaf: [] };
  function miniMake() { const B = E.Board(LABP.mid), r = E.lab(B, 2, 'mm'); const top = r.tr.slice().sort((a, b) => b.s - a.s), pickM = [top[0], top[Math.floor(top.length * .35)], top[Math.floor(top.length * .8)]]; MT.D = pickM.map(t => { const R = t.r.slice().sort((a, b) => b.s - a.s), c = [R[0], R[Math.floor(R.length * .4)], R[Math.floor(R.length * .85)]]; const nm = moveName(B, t.m), p = B.b[E.mFrom(t.m)]; B.make(t.m); const o = { m: t.m, nm, p, r: c.map(q => ({ m: q.m, nm: moveName(B, q.m), p: B.b[E.mFrom(q.m)], v: Math.round(-q.s / 10) / 10 })) }; B.undo(); return o; }); miniOrder(); }
  function miniOrder() { const D = MT.D.map(o => ({ ...o, r: o.r.slice() })); if (MT.ord === 'bad') { D.reverse(); D.forEach(o => o.r.reverse()); } MT.d = D; const S = [{ s: '白の番。3つの手を、左から順に読みます。相手は、こちらの点数が<b>いちばん低くなる</b>返しをえらびます。' }]; let al = -99, rd = 0, best = -1; const f = v => (v > 0 ? '+' : v < 0 ? '−' : '±') + Math.abs(v).toFixed(1); D.forEach((o, i) => { let mn = 99; for (let j = 0; j < 3; j++) { rd++; mn = Math.min(mn, o.r[j].v); const c = mn <= al && j < 2; S.push({ i, j, mn, al, rd, s: '手' + (i + 1) + 'の返し' + (j + 1) + '：' + f(o.r[j].v) + '点。手' + (i + 1) + 'は、よくても ' + f(mn) + '点。' + (c ? '前に見つけた ' + f(al) + '点の手に勝てないので、のこりは<b>読まずに切ります ✂</b>' : '') , cut: c }); if (c) break; } if (mn > al) { al = mn; best = i; S.push({ i, j: 9, mn, al, rd, best, s: '手' + (i + 1) + 'は ' + f(mn) + '点。いまのところ、<b>これがいちばん</b>です。' }); } S[S.length - 1].best = best; }); S.push({ i: 9, j: 9, al, rd, best, s: '答えは「' + D[best].nm + '」' + f(al) + '点。9通りのうち、<b>' + rd + '通り</b>だけ読んで決まりました。' + (rd < 9 ? 'よい手から読むほど、たくさん切れます。' : 'わるい手から読むと、切れません。答えは同じです。') }); MT.st = S; MT.k = 0; MT.t = 0; document.querySelectorAll('[data-mo]').forEach(b => b.classList.toggle('on', b.dataset.mo === MT.ord)); $('mtT').innerHTML = S[0].s; miniDraw(); }
  function miniDraw() { const q = cset($('cgMini')); if (!q || !MT.d) return; const [g, w, h] = q, D = MT.d, st = MT.st, k = MT.k, cur = st[k]; g.fillStyle = '#fbf6ea'; g.fillRect(0, 0, w, h); const rx = w / 2, ry = 26, X1 = i => w * (i + .5) / 3, y1 = h * .43, X2 = (i, j) => w * (i * 3 + j + .5) / 9, y2 = h * .80; const seen = {}, cutI = {}; let val = {}, best = -1; for (let s = 1; s <= k; s++) { const c = st[s]; if (c.j < 3) { seen[c.i * 3 + c.j] = 1; val[c.i] = c.mn; if (c.cut) cutI[c.i] = c.j; } if (c.best !== undefined) best = c.best; } const f = v => (v > 0 ? '+' : v < 0 ? '−' : '±') + Math.abs(v).toFixed(1); g.lineCap = 'round';
    D.forEach((o, i) => { g.strokeStyle = best === i ? '#c4442b' : '#b99a6a'; g.lineWidth = best === i ? 5 : 2.5; g.beginPath(); g.moveTo(rx, ry); g.bezierCurveTo(rx, ry + 34, X1(i), y1 - 50, X1(i), y1 - 16); g.stroke(); o.r.forEach((x, j) => { const s = seen[i * 3 + j], c = cutI[i] !== undefined && j > cutI[i], now = cur.i === i && cur.j === j; g.setLineDash(c ? [3, 4] : []); g.strokeStyle = now ? '#e8890c' : s ? '#a97a24' : c ? '#b9c4cc' : '#ddd3bd'; g.lineWidth = now ? 4 : s ? 2.2 : 1.4; g.beginPath(); g.moveTo(X1(i), y1 + 14); g.lineTo(X2(i, j), y2 - 22); g.stroke(); g.setLineDash([]); }); });
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#14181d'; g.beginPath(); g.arc(rx, ry - 2, 15, 0, TAU); g.fill(); g.fillStyle = '#fff'; g.font = '800 11px ' + FONT; g.fillText('いま', rx, ry - 1);
    D.forEach((o, i) => { const x = X1(i), bw = Math.min(92, w / 3 - 8); g.fillStyle = best === i ? '#ffe9df' : '#fff'; g.strokeStyle = best === i ? '#c4442b' : '#cbb98f'; g.lineWidth = best === i ? 2.4 : 1.2; rr(g, x - bw / 2, y1 - 20, bw, 38, 9); g.fill(); g.stroke(); spr(g, o.p, x - bw / 2 + 15, y1 + 12, 23, 0, 1); g.fillStyle = '#14181d'; g.font = '800 11.5px ' + FONT; g.textAlign = 'left'; g.fillText('手' + (i + 1) + ' ' + E.nm(E.mTo(o.m)), x - bw / 2 + 29, y1 - 8); g.font = '900 13px ' + FONT; g.fillStyle = '#c4442b'; g.fillText(val[i] === undefined ? '？' : (cutI[i] !== undefined ? '≦' : '') + f(val[i]), x - bw / 2 + 29, y1 + 8); g.textAlign = 'center'; o.r.forEach((q, j) => { const X = X2(i, j), s = seen[i * 3 + j], c = cutI[i] !== undefined && j > cutI[i], bw2 = Math.min(58, w / 9 - 3), now = cur.i === i && cur.j === j; g.globalAlpha = c ? .38 : 1; g.fillStyle = s ? '#fff' : '#f3ecdb'; g.strokeStyle = now ? '#e8890c' : '#d8c9a6'; g.lineWidth = now ? 2.6 : 1; rr(g, X - bw2 / 2, y2 - 24, bw2, 58, 7); g.fill(); g.stroke(); spr(g, q.p, X, y2 + 1, 19, 0, 1); g.font = '700 10.5px ' + FONT; g.fillStyle = '#59616c'; g.fillText(E.nm(E.mTo(q.m)), X, y2 + 14); g.font = '900 12px ' + FONT; g.fillStyle = '#14181d'; g.fillText(s ? f(q.v) : c ? '✂' : '？', X, y2 + 27); g.globalAlpha = 1; }); });
    g.font = '700 10.5px ' + FONT; g.fillStyle = '#59616c'; g.textAlign = 'left'; g.fillText('白の手', 6, y1 - 30); g.fillText('黒の返し（数字は白から見た点数）', 6, h - 8); }
  function miniStep() { if (MT.k < MT.st.length - 1) { MT.k++; $('mtT').innerHTML = MT.st[MT.k].s; miniDraw(); } }
  document.querySelectorAll('[data-mo]').forEach(b => b.onclick = () => { MT.ord = b.dataset.mo; MT.auto = true; miniOrder(); }); $('mtNext').onclick = () => { MT.auto = false; if (MT.k >= MT.st.length - 1) miniOrder(); else miniStep(); }; $('mtPlay').onclick = () => { MT.auto = true; if (MT.k >= MT.st.length - 1) miniOrder(); };

  // ---------- くり返し ----------
  let vis = true, visF = false, visM = false, lastT = 0, raf = 0; const wake = () => { if (!raf) { lastT = 0; raf = requestAnimationFrame(loop); } };
  let need = 0, drawn = 0, drT = -1e9; const dirty = () => { need = 3; };
  const moving = () => drag || fly.length || parts.length || pops.length || banner || shake > 0 || (fall && !fall.stop) || (fall ? spot < 1 : spot > 0) || Math.abs(cam.tk - cam.k) > .001 || (cam.k > 1.002 && Math.abs(cam.tx - cam.x) + Math.abs(cam.ty - cam.y) > .3) || pcs.some(p => p.drop || p.mv || p.drag || p.hop || p.bob > 0 || Math.abs(p.tilt || 0) > .003 || (p.w0 !== undefined && T - p.w0 < .8) || (p !== sel && p.z > .001) || Math.abs(p.u - uvOf(p.s)[0]) + Math.abs(p.v - uvOf(p.s)[1]) > .002);
  const pulsing = () => (mode === 'brain' && LB.an && LB.an.t < LB.an.d + 2) || !RM && (sel || thinkInfo || attract() || (!G.over && G.B.inCheck()) || (danger && G.hu && G.hu.length && mode === 'cpu') || (mode === 'dojo' && DOJO[dj.i].st) || arrows.some(a => a.dash));
  const paint = ts => { if (need > 0 || moving() || ts - drT > (pulsing() ? 30 : 500)) { need--; drT = ts; drawn++; draw(); } };
  ['pointerdown', 'pointermove', 'pointerup', 'keydown', 'click'].forEach(k => addEventListener(k, dirty, { passive: true }));
  function loop(ts) { raf = 0; const dt = lastT ? Math.min(.05, (ts - lastT) / 1000) : .016; lastT = ts; const br = mode === 'brain'; step(dt); if (G && G.over && G.endF && T >= G.endAt) { const f = G.endF; G.endF = null; f(); } if (vis && G) paint(ts); if (br && LB.run && (LB.lu = (LB.lu || 0) + dt) > .15) { LB.lu = 0; labUi(); } if (br && visF && (fanDirty || !LB.an || LB.an.t < LB.an.d || LB.pick !== LB.pk)) { LB.pk = LB.pick; drawFan(dt); }  if (br && visM && MT.auto && (MT.t += dt) > (RM ? 1 : 1.9)) { MT.t = 0; miniStep(); } if ((vis || (br && (visF || visM)) || pcs.some(p => p.mv) || T < busy || sched.length) && !document.hidden && !raf) raf = requestAnimationFrame(loop); }
  const io = new IntersectionObserver(es => { for (const e of es) { if (e.target === cv) vis = e.isIntersecting; if (e.target.id === 'cgFan') { visF = e.isIntersecting; fanDirty = true; } if (e.target.id === 'cgMini') { visM = e.isIntersecting; if (visM) { miniDraw(); if (MT.auto === undefined) MT.auto = true; } } } wake(); }); io.observe(cv); io.observe($('cgFan')); io.observe($('cgMini')); document.addEventListener('visibilitychange', wake);
  let rz = 0; addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { size(); drawBrain(); fanDirty = true; miniDraw(); if (!$('cgOver').hidden) drawGraph(); wake(); }, 120); });

  // ---------- シェア ----------
  const shareText = () => { const w = SV.win.reduce((a, b) => a + b, 0); let mx = 0; for (let i = 1; i <= 5; i++) if (SV.win[i]) mx = i; if (mode === 'brain' && LB.R.mm && LB.R.abo) return 'チェスの' + LB.d + '手先を読む数は、ぜんぶだと' + f0(LB.R.mm.nodes) + '通り。アルファベータなら' + f0(LB.R.abo.nodes) + '通りで、答えは同じ！｜チェス シミュレーター'; return mx ? 'チェスでレベル' + mx + 'のコンピューターに勝った！（最短' + SV.best[mx] + '手・合計' + w + '勝）｜チェス シミュレーター' : 'チェスのルールを覚えながら、コンピューターと対戦中！｜チェス シミュレーター'; };
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  danger = lv <= 3; size(); Promise.all(imgs).then(() => { startGame(); wake(); });

  // ---------- テスト用 ----------
  window.__t = { get drawn() { return drawn; }, E, K, PUZ, DOJO, SV, LB, MT, perft: (d, f) => E.perft(E.Board(f), d), get G() { return G; }, get mode() { return mode; }, get lv() { return lv; }, setMode, get busy() { return T < busy || !!thinkInfo; }, get T() { return T; },
    at(n) { const [u, v] = uvOf(E.sq(n)), p = pj(u, v, 0), r = cv.getBoundingClientRect(); return [p[0] / W, p[1] / Hh]; }, load(f) { GS[mode] = G = newGame({ fen: f }); setPieces(G.B, false); ui(); if (mode === 'cpu' && !human()) cpu(); }, move(u) { const m = E.find(G.B, u); if (m) play(m); return !!m; }, reason: (f, u) => { const B = E.Board(f); return reason(B, E.find(B, u), { s: 0 }); }, hung: (f, s) => hung(E.Board(f), s).map(E.nm), dojoMin: i => dojoMin(DOJO[i]),
    get s() { return { mode, lv, me, fen: G.B.fen(), n: G.mv.length, over: G.over, ev: G.ev.slice(-3), msg: $('cgMsg').textContent, taken: G.taken.length, pcs: pcs.length, sel: sel && E.nm(sel.s), tg: tg.map(t => E.nm(t.s) + (t.bad ? '!' : '')) }; } };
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
        assert os.path.isfile(os.path.join(ROOT, "sims", s, "index.html")), f"関連リンクのページがありません: {s}"
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{a_}</dd>" for q, a_ in FAQ)
    refs = "".join(f"<li>{r}</li>" for r in REFS)
    P = {k: "data:image/webp;base64," + base64.b64encode(v).decode() for k, v in pieces().items()}
    js = (ENGINE + UI).replace("__SPR__", json.dumps(P)).replace("__CONST__", json.dumps(K, ensure_ascii=False)).replace("__PUZ__", json.dumps(PUZ, ensure_ascii=False)).replace("__DOJO__", json.dumps(DOJO, ensure_ascii=False)).replace("__LABP__", json.dumps(LABP))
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
    <p class="cg-req"><b>💌 リクエストから生まれました</b>{"".join(f"<q>{esc(r)}</q>" for r in REQ)}</p>
    <p class="lead">{esc(LEAD)}</p>
    <p class="cg-note">{esc(NOTE)}</p>
  </div>
{body(P)}
  <article class="article">
{article(P)}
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
    page = build()
    io.open(out, "w", encoding="utf-8", newline="\n").write(page)
    print("wrote", out)
