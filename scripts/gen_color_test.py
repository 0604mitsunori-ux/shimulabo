# -*- coding: utf-8 -*-
"""色当てゲーム（sims/color-test/）を作り直す生成スクリプト。単独で動く。

    python scripts/gen_color_test.py

・URL / slug / フォルダ名は 2026年6月の初版のまま（sims/color-test/）。
・色差の式（CIE76 / CIEDE2000）と sRGB→CIELAB の変換は、このファイルの Python 版と
  ページ内の JS 版の2つを持ち、Python 版は Sharma ほか (2005) の公開テスト値 34組で検算してから出力する。
"""
import html as H, io, json, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "color-test"
NAME = "色当てゲーム"
CAT = "あそぶ・実験"
TITLE = "色当てゲーム｜1つだけ違う色、どこまで見分けられる？4つの遊び方と色のしくみ｜シミュラボ"
DESC = ("並んだタイルの中から、1つだけ微妙に色が違うタイルを見つけるゲーム。レベルが上がるほど色の差が小さく難しくなる、色覚チャレンジ型シミュレーター。"
        "タイムアタック・色あわせ・グラデーション並べをふくむ4つの遊び方と、色相・彩度・明度、光の三原色（RGB）、同時対比を動かして学べる図つき。"
        "見分けた一番小さい色の差を、色差 ΔE（CIEDE2000）で表示します。")
OG_T = "色当てゲーム｜違う色、どこまで見分けられる？"
OG_D = "1つだけ違う色を探すゲーム。何レベルまでいける？ タイムアタック・色あわせ・グラデーション並べも遊べます。"
H1 = "色当てゲーム"
LEAD = ("並んだタイルの中に、1つだけ微妙に色が違うものが。それを見つけてタップ！正解するほど色の差は小さく、マスは増えて難しくなります。"
        "4つの遊び方で、あなたの色を見分ける力をためしてみよう。下では、色のしくみを動かして学べます。")
NOTE = ("※ 遊びのためのゲームで、検査や診断ではありません。色の見え方には個人差があり、画面や部屋の明るさでも結果は変わります。"
        "記録（自己ベスト）はこの端末の中だけに保存し、どこにも送りません。")

# ---------- 設定（めやす）。JS と同じ値を使う ----------
DE0 = 20.0        # レベル1の色差（CIEDE2000）
DER = 0.88        # 1レベル上がるごとに色差にかける数
DEMIN = 0.8       # 色差の下限
GRID = [[1, 2], [3, 3], [6, 4], [10, 5], [15, 6], [20, 7]]   # [このレベルから, 1辺のマス数]
NARROW, NARROW_MAX = 380, 6   # ゲームのわくが 380px より細い画面では、マスは 6×6 まで（タイルを指で押しやすい大きさにたもつ）
TIME = 60         # タイムアタックの秒数
TIME_DOWN = 2     # タイムアタックでまちがえたときに下がるレベル
MATCH_ROUNDS = 5  # 色あわせの問題数
MATCH_K = 3       # 色あわせ：色差1につきひく点
SORT = [{"n": 10, "de": 5.0}, {"n": 10, "de": 3.2}, {"n": 15, "de": 2.2}]   # グラデーション並べ：枚数と、となりどうしの色差
JND76 = 2.3       # CIE76 で「ちょうど気づける差」とされるめやす（Sharma 2003）
NIGHT = [1.0, 0.75, 0.30]   # 夜間モードを最大にしたときの 赤・緑・青の光の強さ（このページの単純なモデル）
SECT = [("赤", 30), ("黄", 90), ("緑", 150), ("水色", 210), ("青", 270), ("むらさき", 330)]


def target_de(level): return max(DEMIN, DE0 * DER ** (level - 1))
def grid_n(level): return [n for lv, n in GRID if level >= lv][-1]


# ---------- 色の計算（JS と同じ式） ----------
M = [[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]   # sRGB（D65）→ XYZ
WN = [sum(r) for r in M]          # 白（R=G=B=1）の XYZ ＝ 0.9505, 1.0000, 1.0890
DL = 6 / 29


def s2l(c):
    c /= 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def rgb2lab(rgb):
    r, g, b = (s2l(v) for v in rgb)
    xyz = [m[0] * r + m[1] * g + m[2] * b for m in M]
    f = [(t ** (1 / 3) if t > DL ** 3 else t / (3 * DL * DL) + 4 / 29) for t in (xyz[i] / WN[i] for i in range(3))]
    return (116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2]))


def de76(p, q): return math.sqrt(sum((a - b) ** 2 for a, b in zip(p, q)))


def de00(p, q):
    """CIEDE2000（kL=kC=kH=1）。Sharma, Wu, Dalal (2005) の手順どおり。"""
    L1, a1, b1 = p
    L2, a2, b2 = q
    cb = (math.hypot(a1, b1) + math.hypot(a2, b2)) / 2
    g = 0.5 * (1 - math.sqrt(cb ** 7 / (cb ** 7 + 25 ** 7)))
    a1p, a2p = (1 + g) * a1, (1 + g) * a2
    c1p, c2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1p = 0 if (a1p == 0 and b1 == 0) else math.degrees(math.atan2(b1, a1p)) % 360
    h2p = 0 if (a2p == 0 and b2 == 0) else math.degrees(math.atan2(b2, a2p)) % 360
    dl, dc = L2 - L1, c2p - c1p
    if c1p * c2p == 0: dh = 0
    else:
        dh = h2p - h1p
        if dh > 180: dh -= 360
        elif dh < -180: dh += 360
    dH = 2 * math.sqrt(c1p * c2p) * math.sin(math.radians(dh / 2))
    lb, cbp = (L1 + L2) / 2, (c1p + c2p) / 2
    if c1p * c2p == 0: hb = h1p + h2p
    elif abs(h1p - h2p) <= 180: hb = (h1p + h2p) / 2
    elif h1p + h2p < 360: hb = (h1p + h2p + 360) / 2
    else: hb = (h1p + h2p - 360) / 2
    cosd = lambda d: math.cos(math.radians(d))
    t = 1 - 0.17 * cosd(hb - 30) + 0.24 * cosd(2 * hb) + 0.32 * cosd(3 * hb + 6) - 0.20 * cosd(4 * hb - 63)
    dth = 30 * math.exp(-((hb - 275) / 25) ** 2)
    rc = 2 * math.sqrt(cbp ** 7 / (cbp ** 7 + 25 ** 7))
    sl = 1 + 0.015 * (lb - 50) ** 2 / math.sqrt(20 + (lb - 50) ** 2)
    sc = 1 + 0.045 * cbp
    sh = 1 + 0.015 * cbp * t
    rt = -math.sin(math.radians(2 * dth)) * rc
    return math.sqrt((dl / sl) ** 2 + (dc / sc) ** 2 + (dH / sh) ** 2 + rt * (dc / sc) * (dH / sh))


# Sharma, Wu, Dalal (2005) Table 1 の34組（L1 a1 b1 L2 a2 b2 ΔE00）。
# https://hajim.rochester.edu/ece/sites/gsharma/ciede2000/dataNprograms/ciede2000testdata.txt
SHARMA = """50.0000 2.6772 -79.7751 50.0000 0.0000 -82.7485 2.0425
50.0000 3.1571 -77.2803 50.0000 0.0000 -82.7485 2.8615
50.0000 2.8361 -74.0200 50.0000 0.0000 -82.7485 3.4412
50.0000 -1.3802 -84.2814 50.0000 0.0000 -82.7485 1.0000
50.0000 -1.1848 -84.8006 50.0000 0.0000 -82.7485 1.0000
50.0000 -0.9009 -85.5211 50.0000 0.0000 -82.7485 1.0000
50.0000 0.0000 0.0000 50.0000 -1.0000 2.0000 2.3669
50.0000 -1.0000 2.0000 50.0000 0.0000 0.0000 2.3669
50.0000 2.4900 -0.0010 50.0000 -2.4900 0.0009 7.1792
50.0000 2.4900 -0.0010 50.0000 -2.4900 0.0010 7.1792
50.0000 2.4900 -0.0010 50.0000 -2.4900 0.0011 7.2195
50.0000 2.4900 -0.0010 50.0000 -2.4900 0.0012 7.2195
50.0000 -0.0010 2.4900 50.0000 0.0009 -2.4900 4.8045
50.0000 -0.0010 2.4900 50.0000 0.0010 -2.4900 4.8045
50.0000 -0.0010 2.4900 50.0000 0.0011 -2.4900 4.7461
50.0000 2.5000 0.0000 50.0000 0.0000 -2.5000 4.3065
50.0000 2.5000 0.0000 73.0000 25.0000 -18.0000 27.1492
50.0000 2.5000 0.0000 61.0000 -5.0000 29.0000 22.8977
50.0000 2.5000 0.0000 56.0000 -27.0000 -3.0000 31.9030
50.0000 2.5000 0.0000 58.0000 24.0000 15.0000 19.4535
50.0000 2.5000 0.0000 50.0000 3.1736 0.5854 1.0000
50.0000 2.5000 0.0000 50.0000 3.2972 0.0000 1.0000
50.0000 2.5000 0.0000 50.0000 1.8634 0.5757 1.0000
50.0000 2.5000 0.0000 50.0000 3.2592 0.3350 1.0000
60.2574 -34.0099 36.2677 60.4626 -34.1751 39.4387 1.2644
63.0109 -31.0961 -5.8663 62.8187 -29.7946 -4.0864 1.2630
61.2901 3.7196 -5.3901 61.4292 2.2480 -4.9620 1.8731
35.0831 -44.1164 3.7933 35.0232 -40.0716 1.5901 1.8645
22.7233 20.0904 -46.6940 23.0331 14.9730 -42.5619 2.0373
36.4612 47.8580 18.3852 36.2715 50.5065 21.2231 1.4146
90.8027 -2.0831 1.4410 91.1528 -1.6435 0.0447 1.4441
90.9257 -0.5406 -0.9208 88.6381 -0.8985 -0.7239 1.5381
6.7747 -0.2908 -2.4247 5.8714 -0.0985 -2.2286 0.6377
2.0776 0.0795 -1.1350 0.9033 -0.0636 -0.5514 0.9082"""
SHARMA = [[float(v) for v in ln.split()] for ln in SHARMA.splitlines()]


def selfcheck():
    worst = max(abs(de00(r[0:3], r[3:6]) - r[6]) for r in SHARMA)
    assert worst < 0.00006, worst          # 公開値は小数4けた。四捨五入の幅（0.00005）の中で一致
    w = rgb2lab((255, 255, 255))
    assert abs(w[0] - 100) < 1e-9 and abs(w[1]) < 1e-9 and abs(w[2]) < 1e-9, w
    return worst


WORST = selfcheck()
LAB_RED = rgb2lab((255, 0, 0))
STEP1 = {k: de00(rgb2lab((128, 128, 128)), rgb2lab(v)) for k, v in
         (("赤", (129, 128, 128)), ("緑", (128, 129, 128)), ("青", (128, 128, 129)))}
FLOOR_LV = next(lv for lv in range(1, 99) if DE0 * DER ** (lv - 1) <= DEMIN)
# 「ΔE*ab 2.3」の例：L*=50 の灰色と、a* だけ 2.3 ちがう色（CIE76 で 2.3）の CIEDE2000
JND_AS_00 = de00((50, 0, 0), (50, JND76, 0))


def level_table():
    rows = ""
    for lv in (1, 3, 6, 10, 15, 20, 25, FLOOR_LV):
        rows += f"<tr><td>レベル{lv}{'以上' if lv == FLOOR_LV else ''}</td><td>{grid_n(lv)}×{grid_n(lv)}（{grid_n(lv) ** 2}枚）</td><td>{target_de(lv):.1f}</td></tr>"
    return ('<div class="tbl-scroll"><table class="seo-table"><thead><tr><th>レベル</th><th>マスの数</th><th>ねらいの色差（ΔE00）</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def mode_table():
    return ('<div class="tbl-scroll"><table class="seo-table"><thead><tr><th>遊び方</th><th>ルール</th><th>記録</th></tr></thead><tbody>'
            '<tr><td>🎯 クラシック</td><td>1つだけ色がちがうタイルをタップ。正解でレベルアップ。ライフ3（3回まちがえたら終わり）か、もとのルール「1ミスで終了」をえらべます。</td><td>とどいたレベル</td></tr>'
            f'<tr><td>⏱ タイムアタック</td><td>{TIME}秒で何問見つけられるか。まちがえるとレベルが{TIME_DOWN}つ下がります。</td><td>正解した数</td></tr>'
            f'<tr><td>🎚 色あわせ</td><td>色相・あざやかさ・明るさの3つのスライダーで、お手本と同じ色を作ります。全{MATCH_ROUNDS}問。</td><td>合計点（{MATCH_ROUNDS * 100}点まん点）</td></tr>'
            f'<tr><td>🌈 グラデーション並べ</td><td>ばらばらのタイルを、色がなめらかに変わる順に並べます。全{len(SORT)}問（{"・".join(str(s["n"]) + "枚" for s in SORT)}）。</td><td>合計点（{len(SORT) * 100}点まん点）</td></tr>'
            '</tbody></table></div>')


FAQ = [
    ("色覚検査になる？",
     "いいえ。あくまでゲームです。医学的な検査ではありません。結果は画面や部屋の明るさ、その日の調子でも変わります。色の見え方が気になるときは、眼科で相談できます。"),
    ("データは送信されますか？",
     "いいえ。すべてブラウザ内で動きます。自己ベストと音のオン・オフだけを、この端末のブラウザの中（localStorage）に保存します。結果の画像も、この画面の中で作っています。"),
    ("画面によって結果が変わるのはなぜ？",
     "画面の色再現（色域）と明るさが違うためです。有機ELと液晶、古い画面と新しい画面で見え方が変わります。夜間モード（ブルーライトを減らす設定）や、暗くした画面でも色の差は小さくなります。同じ端末での記録更新を楽しんでください。"),
    ("年齢で色の見え方は変わる？",
     "変わることがあります。色を見分ける細かさは年齢によって変わるという研究があります（くわしくは「色覚テスト」のページで紹介しています）。家族や友だちと、同じ画面でくらべてみてください。"),
    ("ΔE（デルタ・イー）とは何ですか？",
     "2つの色がどれくらいちがうかを表す数字（色差）です。数字が大きいほど、ちがいがはっきりします。このページでは、国際照明委員会（CIE）の CIEDE2000 という式で計算した ΔE00 をおもに使い、いちばんかんたんな CIE76（ΔE*ab）もならべて表示しています。"),
    ("色相・彩度・明度とは何ですか？",
     "色の3つの性質（色の三属性）です。色相は赤・黄・緑・青などの色み、彩度はあざやかさ、明度は明るさのことです。「色のしくみ①」の図で、1つずつ動かして変わり方を見られます。"),
    ("「色覚テスト」のページと、何がちがいますか？",
     "「色覚テスト」は20問で終わるセルフテストで、赤〜緑と青〜黄の2つの向きに分けて数えます。この「色当てゲーム」は、何度も遊んで記録をのばすゲームと、色のしくみを動かして学ぶ図が中心です。"),
    ("レベルはどこまでありますか？",
     f"上限はありません。色の差はレベル{FLOOR_LV}でいちばん小さく（ΔE00 が約{DEMIN}）なり、そこから先は同じ小ささの問題が続きます。マスはレベル{GRID[-1][0]}から{GRID[-1][1]}×{GRID[-1][1]}になります（スマホなど、はばのせまい画面では、指で押しやすいように{NARROW_MAX}×{NARROW_MAX}までです）。"),
]
REL = [("shikikaku-test", "🎨", "色覚テスト（あなたの目は何色型？）"), ("kyokankaku-test", "🔤", "共感覚テスト（文字に色が見える？）"),
       ("stroop-test", "🧠", "ストループテスト（字の色、すぐ答えられる？）"), ("dress-iro", "👗", "ドレスの色テスト（白と金？青と黒？）"),
       ("hikari-kussetsu", "🔦", "光の反射と屈折シミュレーター"), ("doutai-shiryoku", "👀", "動体視力テスト")]

QUIZ = [
    ("問1　色の3つの性質（色の三属性）は、色相・彩度と、あと1つは？",
     "<b>明度（明るさ）</b>。色相は色み、彩度はあざやかさ、明度は明るさです。"),
    ("問2　画面で赤の光と緑の光を同じ強さでまぜると、何色に見える？",
     "<b>黄色</b>。光は、まぜるほど明るくなります。赤・緑・青の3つをぜんぶまぜると白になります（「色のしくみ②」でたしかめられます）。"),
    ("問3　同じ灰色の四角を、黒い紙の上と白い紙の上におくと、どちらが明るく見える？",
     "<b>黒い紙の上</b>。まわりが暗いと明るく、まわりが明るいと暗く見えます。これを同時対比（明度対比）といいます。"),
    (f"問4　このゲームのレベル1とレベル10。色の差（ΔE00）が大きいのはどちら？",
     f"<b>レベル1</b>。レベル1のねらいの色差は {target_de(1):.1f}、レベル10は {target_de(10):.1f} です。レベルが1つ上がるたびに、色差を {DER} 倍にしています（このページの設定）。"),
    ("問5　夜間モード（画面を暖かい色にする設定）にすると、見分けにくくなりやすいのは、青っぽい色どうし？ 赤っぽい色どうし？",
     "<b>青っぽい色どうし</b>。夜間モードは青い光を弱めるので、青の強さだけがちがう色の差が小さくなります（「色のしくみ④」でたしかめられます）。"),
]

ARTICLE = f"""
<div class="note"><strong>これは何？</strong>：1つだけ色がちがうタイルを探すゲームに、3つの新しい遊び方と、色のしくみを動かして学べる図を足したページです。見分けられた一番小さい色の差を、色差 ΔE という数字で見られます。<br><b>※ 遊びのためのもので、検査や診断ではありません。</b>記録はこの端末の中だけに保存し、どこにも送りません。</div>

<h2>色を見分ける力</h2>
<p>人の目はわずかな色の違いも見分けられますが、その細かさには個人差があります。このゲームはレベルが上がるほど色の差が小さくなり、マスも増えていきます。どこまで見分けられるか挑戦してみてください。明るい画面を、正面から、ちょうどよい距離で見るのがコツです。</p>
<h2>4つの遊び方</h2>
{mode_table()}
<p>「クラシック」と「タイムアタック」では、どの色（赤・黄・緑・水色・青・むらさき）も同じ回数ずつ出るように、順番に出題しています。色のちがい方も、明るさ・あざやかさ・色相（色み）の3つを順番に使います。結果の図で、どの色の向きで小さな差まで見つけられたかをくらべられます。</p>

<h2>色の3つの性質（色相・彩度・明度）</h2>
<p>色は、3つの性質で表せます。これを<b>色の三属性</b>といいます。</p>
<ul>
<li><b>色相（しきそう）</b>：赤・黄・緑・青・むらさきのような、色みのちがい。ぐるっと輪にならべたものを色相環（しきそうかん）といいます。</li>
<li><b>彩度（さいど）</b>：あざやかさ。彩度が低いと、灰色に近づきます。</li>
<li><b>明度（めいど）</b>：明るさ。明度が低いと、黒に近づきます。</li>
</ul>
<p>「色のしくみ①」と「色あわせ」のスライダーは、この3つを1つずつ動かせる HSV（HSB）という表し方を使っています。色相は0〜360°の角度、あざやかさと明るさは0〜100%です。</p>

<h2>画面は、赤・緑・青の光で色を作っている（RGB）</h2>
<p>スマホやパソコンの画面を虫めがねで大きくして見ると、赤（R）・緑（G）・青（B）の小さな光のつぶがならんでいます。この3色を<b>光の三原色</b>といいます。つぶはとても小さいので、はなれて見ると3つの光がまざって、1つの色に見えます。</p>
<ul>
<li>赤＋緑＝黄、緑＋青＝水色（シアン）、赤＋青＝赤むらさき（マゼンタ）</li>
<li>赤＋緑＋青＝白。ぜんぶ消すと黒。</li>
</ul>
<p>絵の具は、まぜるほど暗くなります。光は反対に、まぜるほど明るくなります。画面の色は、R・G・B それぞれ0〜255の256段階の強さで決めています。たとえば、いちばん強い赤（R=255, G=0, B=0）は、下で使う CIELAB という色の地図では L*={LAB_RED[0]:.1f}、a*={LAB_RED[1]:.1f}、b*={LAB_RED[2]:.1f} の場所にあります。</p>
<p><b>理科とのつながり</b>：小学校3年の理科「光と音の性質」では、光がまっすぐ進むことや、はね返ることを学びます。中学校1年の理科「光と音」では、光の反射・屈折と、太陽の光（白色光）がプリズムでいろいろな色の光に分かれることを学びます。白い光は、たくさんの色の光がまざったものです。画面はその逆で、3色の光をまぜて白やいろいろな色を作っています。</p>

<h2>人はどこまで色の差を見分けられる？</h2>
<p>2つの色がどれくらいちがうかを数字にしたものを、<b>色差（しきさ）ΔE</b>（デルタ・イー）といいます。色差は、国際照明委員会（CIE）が決めた <b>CIELAB</b>（L*a*b*）という色の地図の上で計算します。L* は明るさ、a* は赤〜緑、b* は黄〜青の向きです。</p>
<p>色の違いを見分けられる最小の差を<b>丁度可知差異（JND）</b>と呼びます。いちばんかんたんな CIE76 の式では、ΔE*ab がおよそ {JND76} のとき、ちょうど気づける差（JND）にあたるとされています（Sharma 2003）。ただし、これは色を見くらべる条件がそろった場合のめやすです。色の場所によって、同じ数字でも見分けやすさが変わることがわかり、それを直した式が CIEDE2000 です。</p>
<ul>
<li><b>CIE76</b>：ΔE*ab ＝ √( (ΔL*)² ＋ (Δa*)² ＋ (Δb*)² )。地図の上の、まっすぐな距離です。</li>
<li><b>CIEDE2000</b>：ΔE00 ＝ √( (ΔL′/S<sub>L</sub>)² ＋ (ΔC′/S<sub>C</sub>)² ＋ (ΔH′/S<sub>H</sub>)² ＋ R<sub>T</sub>·(ΔC′/S<sub>C</sub>)·(ΔH′/S<sub>H</sub>) )。明るさ（L′）・あざやかさ（C′）・色相（H′）の差を、色の場所に合わせた重み（S<sub>L</sub>・S<sub>C</sub>・S<sub>H</sub>）でわり、青のあたりのずれを R<sub>T</sub> で直します。このページでは k<sub>L</sub>＝k<sub>C</sub>＝k<sub>H</sub>＝1 で計算しています。</li>
</ul>
<p>このページの CIEDE2000 の計算は、式を作った研究者たちが公開しているテスト用の34組の色（Sharma・Wu・Dalal 2005）で検算しました。34組すべてで、公開されている値と小数第4位まで同じになりました（ずれは最大 {WORST:.6f}）。</p>
<p>画面の色（sRGB）から CIELAB への変換は、次の順番です。①R・G・B を0〜1になおし、0.04045以下なら 12.92 でわり、それより大きければ ((値＋0.055)÷1.055) の2.4乗にして、光の強さにもどす。②3つをたし合わせて XYZ にする（たとえば明るさ Y＝0.2126R＋0.7152G＋0.0722B）。③白を基準にして L*・a*・b* にする。</p>

<h2>レベルと色差（このページの設定）</h2>
<p>クラシックとタイムアタックでは、レベルごとに「ねらいの色差」を決めて、正解のタイルの色を作っています。レベル1は ΔE00＝{DE0:g}、レベルが1つ上がるたびに {DER} 倍にし、{DEMIN} より小さくはしません。マスの数もレベルで増えます（スマホなど、はばのせまい画面では {NARROW_MAX}×{NARROW_MAX} まで）。<b>これは、このページで決めた設定（めやす）です。</b></p>
{level_table()}
<p>画面の色は256段階なので、とても小さい色差はぴったりには作れません。たとえば灰色（128, 128, 128）から、1つの色だけを1段階変えたときの色差 ΔE00 は、赤で {STEP1["赤"]:.2f}、緑で {STEP1["緑"]:.2f}、青で {STEP1["青"]:.2f} です。そのため、結果には「ねらいの色差」ではなく、実際に画面に出した2つの色から計算しなおした色差を表示しています。</p>

<h2>まわりの色で、ちがって見える（同時対比）</h2>
<p>同じ色でも、まわりの色によってちがって見えます。これを<b>同時対比</b>といいます。</p>
<ul>
<li><b>明度対比</b>：暗い色にかこまれると明るく、明るい色にかこまれると暗く見えます。</li>
<li><b>色相対比</b>：まわりの色と反対の向きに、色みがずれて見えます。だいだい色は、赤の中では黄色っぽく、黄色の中では赤っぽく見えます。</li>
<li><b>彩度対比</b>：あざやかな色にかこまれるとくすんで、灰色にかこまれるとあざやかに見えます。</li>
</ul>
<p>「色のしくみ③」で、まわりの色を変えたり、2つの四角をつなげたりして、本当に同じ色かたしかめてみましょう。このゲームのタイルも、暗い台の上にすき間をあけてならべているので、見え方は台の色のえいきょうを受けています。</p>

<h2>結果を左右する“環境要因”</h2>
<p>同じ人でも、画面の明るさ・夜間モード（ブルーライトを減らす設定）・部屋の照明・画面の傾きで結果は変わります。</p>
<ul>
<li><b>夜間モード</b>：画面の色を暖かい色（赤っぽい色）に寄せる設定です。青い光が弱くなるので、青の強さがちがうだけの色どうしは、多くの場合、差が小さくなります。</li>
<li><b>画面の明るさ</b>：画面を暗くすると、色どうしの差も小さくなります。</li>
<li><b>部屋の光・画面の角度</b>：画面に光がうつりこむと、色がうすく見えます。画面をななめから見ると、色が変わって見える画面もあります。</li>
</ul>
<p>ベストスコアを狙うなら、夜間モードを切って、昼間の明るい部屋で、画面を正面から見るのがおすすめです。「色のしくみ④」では、夜間モードと明るさで色差がどう変わるかを、かんたんな計算でためせます（夜間モードの強さは機種によってちがうので、数字はめやすです）。</p>

<h2>色の見え方は、人それぞれ</h2>
<p>色の感じ方は、みんな同じではありません。目の奥には色を感じる細胞があり、そのはたらき方のちがいで、赤と緑のような組み合わせが見分けにくい人もいます。日本では、男性の約5%、女性の約0.2%にみられます（日本眼科学会）。クラスに1人いてもおかしくない、身近なちがいです。</p>
<p>このゲームで、ある色の向きだけ見つけにくかったとしても、それだけで何かがわかるわけではありません。画面の設定や、その日の調子でも変わります。色の見え方が気になるときは、眼科で相談できます。また、色だけにたよらず、形や文字でも伝わるようにする工夫（カラーユニバーサルデザイン）が、地図や信号、教科書などで広がっています。</p>

<h2>たしかめクイズ</h2>
<div class="ct-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このページで単純にしていること・決めたこと</h2>
<ul>
<li>画面は sRGB という色の決まりどおりに光っている、として計算しています。本当の画面は機種ごとに少しずつちがうので、表示される ΔE は「この画面が sRGB どおりだったら」のめやすです。</li>
<li>CIELAB の白の基準は、sRGB の白（R=G=B=255）の XYZ（X={WN[0]:.4f}、Y={WN[1]:.4f}、Z={WN[2]:.4f}）にしています。白が L*=100、a*=b*=0 になります。</li>
<li>色の向きは、CIELAB の色相の角度を60°ずつ6つに分けて、赤・黄・緑・水色・青・むらさきと名前をつけました（このページの分け方）。問題の色は、L*が48〜72、あざやかさ C*が22〜40 の中からえらんでいます。</li>
<li>レベルごとの色差（{DE0:g} から {DER} 倍ずつ、下限 {DEMIN}）、マスの数、タイムアタックの{TIME}秒、色あわせの点数（100点 − {MATCH_K}×ΔE00、0点より下にはしない）、グラデーション並べのとなりどうしの色差（{"・".join(f"{s['de']:g}" for s in SORT)}）は、このページで決めた設定です。</li>
<li>「見分けられた一番小さい色の差」は、正解した問題の中でいちばん小さい色差です。たまたま当たることもあるので、何回か遊んで、だいたいの数字を見るのがおすすめです。</li>
<li>「色のしくみ④」の夜間モードは、青の光を最大で{round((1 - NIGHT[2]) * 100)}%、緑の光を最大で{round((1 - NIGHT[1]) * 100)}%弱める、という単純なモデルです（設定）。目が画面の色になれるはたらきは入れていません。</li>
</ul>

<h2>まとめ</h2>
<p>色は、色相・彩度・明度の3つの性質で表せます。画面は赤・緑・青の光をまぜて色を作り、2つの色のちがいは ΔE という数字で表せます。そして、同じ色でも、まわりの色や画面の設定、見る人によって見え方が変わります。ゲームで記録をのばしながら、色のふしぎをたしかめてみてください。</p>
"""

REFS = [
    "Sharma, G., Wu, W., Dalal, E. N. (2005) “The CIEDE2000 color-difference formula: Implementation notes, supplementary test data, and mathematical observations”, Color Research &amp; Application 30(1): 21–30. 著者による公開ページ https://hajim.rochester.edu/ece/sites/gsharma/ciede2000/ （CIEDE2000 の計算手順。検算に使ったテスト値34組： https://hajim.rochester.edu/ece/sites/gsharma/ciede2000/dataNprograms/ciede2000testdata.txt ）",
    "CIE（国際照明委員会）の色差式 CIE76（ΔE*ab）・CIEDE2000（ΔE00）。まとめ：英語版ウィキペディア “Color difference” https://en.wikipedia.org/wiki/Color_difference （CIE76 は CIELAB の上のまっすぐな距離。ΔE*ab≈2.3 が JND にあたる、の出典は Sharma, G. (2003) Digital Color Imaging Handbook, CRC Press）",
    "IEC 61966-2-1:1999（sRGB の国際規格）。まとめ：英語版ウィキペディア “sRGB” https://en.wikipedia.org/wiki/SRGB （0.04045・12.92・1.055・2.4 を使う変換式と、XYZ への変換の係数 0.4124, 0.3576, 0.1805／0.2126, 0.7152, 0.0722／0.0193, 0.1192, 0.9505）",
    "英語版ウィキペディア “CIELAB color space” https://en.wikipedia.org/wiki/CIELAB_color_space （L*＝116 f(Y/Yn)−16 などの式と、δ＝6/29 の場合分け）",
    "日本眼科学会「先天色覚異常」 https://www.nichigan.or.jp/public/disease/name.html?pdid=33 （色の感じ方が異なること、日本人での頻度は男性の約5%・女性の0.2%。※病名としての正式な呼び名をそのまま書いています）",
    "Apple サポート「iPhone、iPad、iPod touch で Night Shift を使う」 https://support.apple.com/ja-jp/118583 （夜間モードは、ディスプレイの色を暖色系に切り替える）",
    "文部科学省「小学校学習指導要領（平成29年告示）」理科 第3学年「光と音の性質」、「中学校学習指導要領（平成29年告示）」理科 第1分野「光と音」 https://www.mext.go.jp/a_menu/shotou/new-cs/1384661.htm",
    f"レベルごとの色差、マスの数、制限時間、点数のつけ方、色の向きの分け方、夜間モードのモデルは、このページで決めた設定（めやす）です。同時対比の図の色も、ちがいが分かりやすいようにこのページでえらんだものです。",
]

STAGE = r"""
<style>
#resultPanel [hidden]{display:none!important}
.panel h2.ct-h{margin:30px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.ct-h:first-child{margin-top:0}
.ct-modes{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}
.ct-modes button{border:1.5px solid var(--line);background:#fff;border-radius:14px;padding:9px 6px;font:inherit;cursor:pointer;color:var(--ink);min-height:78px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;min-width:0;transition:transform .15s,border-color .15s,background .15s}
.ct-modes button:active{transform:scale(.97)}
.ct-modes button i{font-style:normal;font-size:19px;line-height:1.2}.ct-modes button b{font-size:13px;line-height:1.35;white-space:nowrap}
.ct-modes button small{font-size:11px;color:var(--ink-2);line-height:1.4}
.ct-modes button.on{background:#eef2ff;border-color:#4f46e5;color:#3730a3}
.ct-hud{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px;margin:12px 0 8px}
.ct-hud div{background:#f1f5f9;border-radius:10px;padding:6px 4px;text-align:center;min-width:0}
.ct-hud span{display:block;font-size:11px;color:var(--ink-2);font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ct-hud b{display:block;font-size:17px;font-variant-numeric:tabular-nums;line-height:1.4;white-space:nowrap}
.ct-hud b.pop{animation:ctPopTxt .4s ease-out}
@keyframes ctPopTxt{0%{transform:scale(1)}35%{transform:scale(1.45);color:#4f46e5}100%{transform:scale(1)}}
.ct-bar{height:10px;background:#e2e8f0;border-radius:999px;overflow:hidden;margin:0 auto 10px;max-width:440px}
.ct-bar i{display:block;height:100%;width:100%;background:linear-gradient(90deg,#14b8a6,#22c55e);border-radius:999px;transform-origin:left center;transition:background-color .4s}
.ct-bar.warn i{background:linear-gradient(90deg,#f59e0b,#f97316)}
.ct-stage{position:relative;max-width:440px;margin:0 auto}
.ct-board{display:grid;grid-template-columns:repeat(var(--n),minmax(0,1fr));grid-template-rows:repeat(var(--n),minmax(0,1fr));gap:var(--g,6px);aspect-ratio:1/1;background:#0b1020;border-radius:14px;padding:var(--g,6px);border:1px solid #1e293b}
.ct-tile{border:0;border-radius:var(--r,10px);padding:0;margin:0;cursor:pointer;min-width:0;min-height:0;-webkit-tap-highlight-color:transparent;touch-action:manipulation;position:relative;animation:ctPop .36s cubic-bezier(.2,1.5,.4,1) backwards;animation-delay:calc(var(--i)*16ms)}
.ct-tile:focus-visible{outline:3px solid #fff;outline-offset:-3px}
@keyframes ctPop{from{transform:scale(.15) rotate(-10deg);opacity:0}to{transform:none;opacity:1}}
.ct-tile.hit{animation:ctHit .42s ease-out forwards;z-index:2;box-shadow:0 0 0 3px #fff}
@keyframes ctHit{0%{transform:scale(1)}35%{transform:scale(1.2) rotate(4deg)}100%{transform:scale(1)}}
.ct-tile.reveal{animation:ctShake .8s ease-in-out;box-shadow:0 0 0 3px #fff;z-index:2}
@keyframes ctShake{0%,100%{transform:translateX(0)}12%{transform:translateX(-7%)}26%{transform:translateX(7%)}40%{transform:translateX(-6%)}54%{transform:translateX(6%)}68%{transform:translateX(-3%)}82%{transform:translateX(3%)}}
.ct-tile.miss{animation:none;opacity:.4;transform:scale(.88);transition:transform .2s,opacity .2s}
.ct-tile.idle{animation:ctPop .5s cubic-bezier(.2,1.5,.4,1) backwards,ctIdle 3.2s ease-in-out calc(var(--i)*120ms) infinite;cursor:default}
@keyframes ctIdle{0%,100%{transform:scale(1)}50%{transform:scale(.9)}}
.ct-fx{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:4}
.ct-over{position:absolute;inset:0;z-index:6;background:rgba(11,16,32,.94);border-radius:14px;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;padding:18px;text-align:center;animation:ctFade .3s ease-out}
@keyframes ctFade{from{opacity:0}to{opacity:1}}
.ct-over h3{margin:0;font-size:21px;color:#fff;border:0;padding:0}
.ct-over p{margin:0;font-size:13.5px;line-height:1.75;color:#e2e8f0;max-width:340px}
.ct-over .btn{width:auto;min-width:200px;padding:13px 26px;min-height:48px;font-size:16px}
.ct-over small{font-size:12px;color:#cbd5e1}
.ct-opt{display:flex;gap:6px;flex-wrap:wrap;justify-content:center}
.ct-opt button{border:1.5px solid #475569;background:transparent;color:#e2e8f0;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;min-height:40px}
.ct-opt button.on{background:#e0e7ff;border-color:#e0e7ff;color:#312e81}
.ct-banner{position:absolute;left:50%;top:14%;transform:translate(-50%,-50%) scale(.6);opacity:0;pointer-events:none;background:rgba(15,23,42,.9);color:#fff;font-weight:900;font-size:17px;padding:7px 18px;border-radius:999px;white-space:nowrap;z-index:5;border:2px solid rgba(255,255,255,.7)}
.ct-banner.go{animation:ctBan 1s ease-out}
@keyframes ctBan{0%{opacity:0;transform:translate(-50%,-20%) scale(.6)}18%{opacity:1;transform:translate(-50%,-50%) scale(1.1)}30%{transform:translate(-50%,-50%) scale(1)}78%{opacity:1;transform:translate(-50%,-50%) scale(1)}100%{opacity:0;transform:translate(-50%,-85%) scale(1)}}
.ct-pane{min-height:310px;background:#0b1020;border-radius:14px;padding:12px;border:1px solid #1e293b;color:#e2e8f0}
.ct-sw{display:grid;grid-template-columns:1fr 1fr;border-radius:12px;overflow:hidden;height:150px}
.ct-sw div{position:relative;transition:background-color .08s}
.ct-sw span{position:absolute;left:8px;top:8px;background:rgba(15,23,42,.72);color:#fff;font-size:12px;font-weight:800;padding:3px 9px;border-radius:999px}
.ct-ms{margin-top:10px}
.ct-ms label{display:flex;justify-content:space-between;font-size:13px;font-weight:800;margin-bottom:3px}
.ct-ms label b{font-variant-numeric:tabular-nums}
.ct-strip{position:relative;height:12px;border-radius:999px;margin:0 9px}
.ct-strip i{position:absolute;top:-5px;width:4px;height:22px;margin-left:-2px;background:#fff;border-radius:2px;box-shadow:0 0 0 1.5px #0b1020;animation:ctFade .4s}
.ct-ms input[type=range]{width:100%;height:36px;margin:0;accent-color:#a5b4fc}
.ct-pane .btn{min-height:48px;margin-top:6px}
.ct-mres{background:#1e293b;border-radius:10px;padding:9px 12px;font-size:13.5px;line-height:1.7;margin-top:8px;animation:ctFade .3s}
.ct-mres b{color:#fde68a;font-size:17px;font-variant-numeric:tabular-nums}
.ct-sgrid{position:relative;width:100%}
.ct-stile{position:absolute;border:0;padding:0;border-radius:10px;cursor:pointer;-webkit-tap-highlight-color:transparent;touch-action:manipulation;transition:left .3s cubic-bezier(.3,1.3,.5,1),top .3s cubic-bezier(.3,1.3,.5,1),transform .15s,box-shadow .15s;animation:ctPop .4s cubic-bezier(.2,1.5,.4,1) backwards;animation-delay:calc(var(--i)*22ms)}
.ct-stile.fix{cursor:default}
.ct-stile.fix::after{content:"";position:absolute;left:50%;top:50%;width:10px;height:10px;margin:-5px;border-radius:50%;background:rgba(255,255,255,.9);box-shadow:0 0 0 2px rgba(15,23,42,.6)}
.ct-stile.sel{transform:scale(1.1);box-shadow:0 0 0 3px #fff;z-index:3}
.ct-stile.ok{animation:ctHit .42s ease-out calc(var(--i)*45ms) backwards}
.ct-stile.ng{animation:ctShake .8s ease-in-out;box-shadow:0 0 0 3px #fff;z-index:2}
.ct-shint{font-size:12.5px;color:#cbd5e1;margin:8px 0 0;line-height:1.6}
.ct-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:center;margin:12px 0 4px}
.ct-ctrl .btn{width:auto;padding:10px 16px;min-height:44px;font-size:13.5px}
.ct-result{margin-top:18px;border:1px solid var(--line);border-radius:16px;padding:16px;text-align:center;background:#fff;animation:ctFade .4s}
.ct-rl{font-size:13px;font-weight:800;color:var(--ink-2)}
.ct-big{font-size:54px;font-weight:900;line-height:1.15;color:#3730a3;font-variant-numeric:tabular-nums}
.ct-big small{font-size:18px;margin-left:4px;color:var(--ink-2)}
.ct-new{display:inline-block;background:#fef3c7;color:#92400e;font-weight:900;font-size:14px;border-radius:999px;padding:5px 14px;margin:4px 0;animation:ctPopTxt .6s ease-out}
.ct-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin:12px 0}
.ct-sum div{background:#eef2ff;border-radius:12px;padding:9px 6px;min-width:0}
.ct-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.ct-sum b{display:block;font-size:17px;color:#3730a3;font-variant-numeric:tabular-nums;line-height:1.4;overflow-wrap:anywhere}
.ct-sum small{display:block;font-size:11px;color:var(--ink-2);line-height:1.4}
.ct-cv{display:block;width:100%;border-radius:14px;border:1px solid #1e293b;background:#0b1020}
#rFig{aspect-ratio:16/9}
#ctA{aspect-ratio:16/8}#ctB{aspect-ratio:16/8}#ctC{aspect-ratio:16/7}
.ct-rtext{text-align:left;font-size:14px;line-height:1.8;background:#f8fafc;border-radius:12px;padding:10px 14px;margin:10px 0 0}
.ct-result h3{font-size:16px;margin:18px 0 8px}
.ct-card{width:100%;max-width:460px;border-radius:12px;display:block;margin:0 auto;box-shadow:var(--shadow)}
.ct-hint{font-size:13px;color:var(--ink-2);margin:8px 0;line-height:1.7}
.ct-note{font-size:13.5px;color:var(--ink);background:#eef2ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.7}
.ct-slider{margin-top:8px}
.ct-slider label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:14px;margin-bottom:2px}
.ct-slider label b{font-size:17px;color:#3730a3;font-variant-numeric:tabular-nums}
.ct-slider input[type=range]{width:100%;height:34px;accent-color:#4f46e5}
.ct-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px;align-items:center}
.ct-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px}
.ct-chips button.on{background:#eef2ff;border-color:#4f46e5;color:#3730a3}
.ct-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px}
.ct-env{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:10px}
.ct-env>div{background:#0b1020;border-radius:12px;padding:10px;color:#e2e8f0;min-width:0}
.ct-env h4{margin:0 0 6px;font-size:13.5px;color:#fff}
.ct-env .pr{display:grid;grid-template-columns:1fr 1fr;height:54px;border-radius:8px;overflow:hidden;margin:3px 0 2px}
.ct-env small{display:block;font-size:12px;color:#cbd5e1;line-height:1.5}
.ct-env b{color:#fde68a;font-variant-numeric:tabular-nums}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:520px}
.ct-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.ct-quiz summary{cursor:pointer;font-weight:700}
.ct-quiz p{margin:8px 0 2px}
@media (max-width:640px){.ct-modes{grid-template-columns:repeat(2,minmax(0,1fr))}.ct-modes button b{font-size:12.5px}.ct-sum{grid-template-columns:repeat(2,minmax(0,1fr))}#rFig{aspect-ratio:4/5}#ctA{aspect-ratio:4/5}#ctB{aspect-ratio:1/1.15}#ctC{aspect-ratio:16/11}.ct-env{grid-template-columns:1fr}.ct-big{font-size:46px}.ct-hud b{font-size:15px}.ct-over h3{font-size:19px}.ct-over p{font-size:13px}.ct-sw{height:120px}}
@media (prefers-reduced-motion:reduce){.ct-tile,.ct-stile,.ct-banner.go,.ct-over,.ct-hud b.pop{animation-duration:.01s!important;animation-iteration-count:1!important}.ct-stile{transition:none}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="ct-h">🎮 遊び方をえらぶ</h2>
    <div class="ct-modes" id="ctModes" role="tablist" aria-label="遊び方"></div>
    <div class="ct-hud" aria-live="polite">
      <div><span id="hudAL"></span><b id="hudA"></b></div>
      <div><span id="hudBL"></span><b id="hudB"></b></div>
      <div><span id="hudCL"></span><b id="hudC"></b></div>
      <div><span id="hudDL"></span><b id="hudD"></b></div>
    </div>
    <div class="ct-bar" id="ctBar" hidden><i id="ctBarI"></i></div>
    <div class="ct-stage" id="ctStage">
      <div class="ct-board" id="ctBoard" aria-label="色のタイル。1つだけ色がちがいます"></div>
      <div class="ct-pane" id="ctMatch" hidden>
        <div class="ct-sw"><div id="mtT"><span>お手本</span></div><div id="mtY"><span>あなたの色</span></div></div>
        <div class="ct-ms"><label for="mtH"><span>🌈 色相（色み）</span><b id="mtHV"></b></label><div class="ct-strip" id="mtHS"><i id="mkH" hidden></i></div><input type="range" id="mtH" min="0" max="360" step="1" value="180" aria-label="色相"></div>
        <div class="ct-ms"><label for="mtS"><span>✨ あざやかさ（彩度）</span><b id="mtSV"></b></label><div class="ct-strip" id="mtSS"><i id="mkS" hidden></i></div><input type="range" id="mtS" min="0" max="100" step="1" value="50" aria-label="あざやかさ"></div>
        <div class="ct-ms"><label for="mtV"><span>💡 明るさ（明度）</span><b id="mtVV"></b></label><div class="ct-strip" id="mtVS"><i id="mkV" hidden></i></div><input type="range" id="mtV" min="0" max="100" step="1" value="60" aria-label="明るさ"></div>
        <div class="ct-mres" id="mtRes" hidden></div>
        <button class="btn btn-primary" id="mtGo" type="button">この色で決定</button>
      </div>
      <div class="ct-pane" id="ctSort" hidden>
        <div class="ct-sgrid" id="soGrid"></div>
        <p class="ct-shint" id="soHint">タイルを2つタップすると、場所が入れかわります。● のついた両はしは動きません。左上から右下へ、色がなめらかに変わるように並べよう。</p>
        <div class="ct-mres" id="soRes" hidden></div>
        <button class="btn btn-primary" id="soGo" type="button">できた！答え合わせ</button>
      </div>
      <canvas class="ct-fx" id="ctFx" aria-hidden="true"></canvas>
      <div class="ct-banner" id="ctBanner" aria-hidden="true"></div>
      <div class="ct-over" id="ctOver">
        <h3 id="ovT"></h3>
        <p id="ovD"></p>
        <div class="ct-opt" id="ovOpt"></div>
        <button class="btn btn-primary" id="ctStart" type="button">スタート</button>
        <small id="ovB"></small>
      </div>
    </div>
    <div class="ct-ctrl">
      <button class="btn btn-ghost" id="ctSnd" type="button" aria-pressed="false">🔇 音：オフ</button>
      <button class="btn btn-ghost" id="ctQuit" type="button" hidden>⏹ ここでやめる</button>
    </div>
    <p class="ct-hint" style="text-align:center">1つだけ違う色のタイルをタップ。レベルが上がると差が小さくなります。※ 遊びのためのもので、検査や診断ではありません。</p>

    <div class="ct-result" id="ctResult" hidden>
      <div class="ct-rl" id="rLabel"></div>
      <div class="ct-big"><span id="rBig"></span><small id="rUnit"></small></div>
      <div class="ct-new" id="rNew" hidden>🎉 自己ベスト更新！</div>
      <div class="ct-sum" id="rSum"></div>
      <canvas class="ct-cv" id="rFig" aria-label="結果の図"></canvas>
      <p class="ct-hint" id="rFigNote"></p>
      <p class="ct-rtext" id="rText"></p>
      <h3>🖼️ 結果を1枚の画像に</h3>
      <img class="ct-card" id="cardImg" alt="色当てゲームの結果の画像">
      <p class="ct-hint">スマホは画像を長押しでも保存できます。画像はこの画面の中で作っていて、どこにも送っていません。</p>
      <div class="share-row" style="margin-top:8px">
        <button class="btn btn-primary" id="saveImgBtn" type="button" style="width:auto">画像を保存</button>
        <button class="btn btn-ghost" id="shareImgBtn" type="button" hidden>画像でシェア</button>
        <button class="btn btn-ghost" id="againBtn" type="button">もう一度あそぶ</button>
      </div>
    </div>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>

    <h2 class="ct-h">🔬 色のしくみ① 色の3つの性質（色相・彩度・明度）</h2>
    <canvas class="ct-cv" id="ctA" aria-label="色相の輪と、色相・彩度・明度の3本の帯。スライダーで今の色の場所が動きます"></canvas>
    <div class="ct-slider"><label for="aH"><span>🌈 色相（色み）</span><b id="aHV"></b></label><input type="range" id="aH" min="0" max="360" step="1" value="210" aria-label="色相"></div>
    <div class="ct-slider"><label for="aS"><span>✨ 彩度（あざやかさ）</span><b id="aSV"></b></label><input type="range" id="aS" min="0" max="100" step="1" value="75" aria-label="彩度"></div>
    <div class="ct-slider"><label for="aV"><span>💡 明度（明るさ）</span><b id="aVV"></b></label><input type="range" id="aV" min="0" max="100" step="1" value="90" aria-label="明度"></div>
    <div class="ct-ctrl" style="justify-content:flex-start"><button class="btn btn-primary" id="aTour" type="button">▶ 1つずつ動かして見る</button></div>
    <p class="ct-note" id="aOut"></p>

    <h2 class="ct-h">🔬 色のしくみ② 画面は、赤・緑・青の光でできている</h2>
    <canvas class="ct-cv" id="ctB" aria-label="赤・緑・青の3つの光の円が重なるようすと、画面を大きくして見たときの光のつぶ"></canvas>
    <div class="ct-slider"><label for="bR"><span>🔴 赤の光（R）</span><b id="bRV"></b></label><input type="range" id="bR" min="0" max="255" step="1" value="255" aria-label="赤の光の強さ"></div>
    <div class="ct-slider"><label for="bG"><span>🟢 緑の光（G）</span><b id="bGV"></b></label><input type="range" id="bG" min="0" max="255" step="1" value="255" aria-label="緑の光の強さ"></div>
    <div class="ct-slider"><label for="bB"><span>🔵 青の光（B）</span><b id="bBV"></b></label><input type="range" id="bB" min="0" max="255" step="1" value="255" aria-label="青の光の強さ"></div>
    <div class="ct-chips" id="bPre"><span class="ct-lab">ためす</span></div>
    <p class="ct-note" id="bOut"></p>

    <h2 class="ct-h">🔬 色のしくみ③ まわりの色で、ちがって見える（同時対比）</h2>
    <canvas class="ct-cv" id="ctC" aria-label="左右でまわりの色がちがう2つの四角。まん中の四角は同じ色です"></canvas>
    <div class="ct-chips" id="cKind"><span class="ct-lab">くらべる性質</span><button type="button" data-k="L">明るさ</button><button type="button" data-k="H">色み（色相）</button><button type="button" data-k="C">あざやかさ</button></div>
    <div class="ct-slider"><label for="cD"><span>🎛 まわりの色のちがい</span><b id="cDV"></b></label><input type="range" id="cD" min="0" max="100" step="1" value="85" aria-label="まわりの色のちがい"></div>
    <div class="ct-ctrl" style="justify-content:flex-start"><button class="btn btn-primary" id="cBridge" type="button">🔗 2つの四角をつなげて、たしかめる</button></div>
    <p class="ct-note" id="cOut"></p>

    <h2 class="ct-h">🔬 色のしくみ④ 夜間モードと明るさで、色の差が変わる</h2>
    <div class="ct-slider"><label for="dN"><span>🌙 夜間モードの強さ</span><b id="dNV"></b></label><input type="range" id="dN" min="0" max="100" step="1" value="0" aria-label="夜間モードの強さ"></div>
    <div class="ct-slider"><label for="dK"><span>🔆 画面の明るさ</span><b id="dKV"></b></label><input type="range" id="dK" min="20" max="100" step="1" value="100" aria-label="画面の明るさ"></div>
    <div class="ct-env" id="ctEnv"></div>
    <p class="ct-hint">上の段が「もとの画面」、下の段が「いまの設定で出る色」です。夜間モードを強くすると、青の強さだけがちがう2色の差（ΔE00）がへっていきます。画面を暗くすると、どちらの差もへります。数字は、このページの単純なモデルで計算しためやすです（色によっては、へり方がちがいます）。</p>
  </section>
"""

JS = r"""
(() => {
  const K = __K__;
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const ease = t => 1 - Math.pow(1 - clamp(t, 0, 1), 3);
  const D = Math.PI / 180;
  const RM = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  const F = '"Noto Sans JP","Hiragino Sans","Yu Gothic",sans-serif';
  const css = c => `rgb(${Math.round(c[0])},${Math.round(c[1])},${Math.round(c[2])})`;
  const rgba = (c, a) => `rgba(${Math.round(c[0])},${Math.round(c[1])},${Math.round(c[2])},${a})`;
  const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

  // ---------- 色の計算（sRGB → XYZ → CIELAB、CIE76、CIEDE2000） ----------
  const M = [[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]];
  const WN = M.map(r => r[0] + r[1] + r[2]);
  const MI = (m => { const [a, b, c] = m[0], [d, e, f] = m[1], [g, h, i] = m[2]; const A = e * i - f * h, B = -(d * i - f * g), C = d * h - e * g, det = a * A + b * B + c * C;
    return [[A / det, (c * h - b * i) / det, (b * f - c * e) / det], [B / det, (a * i - c * g) / det, (c * d - a * f) / det], [C / det, (b * g - a * h) / det, (a * e - b * d) / det]]; })(M);
  const DL = 6 / 29;
  const s2l = c => { c /= 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); };
  const l2s = v => 255 * (v <= 0.0031308 ? 12.92 * v : 1.055 * Math.pow(v, 1 / 2.4) - 0.055);
  const fLab = t => t > DL * DL * DL ? Math.cbrt(t) : t / (3 * DL * DL) + 4 / 29;
  const fInv = u => u > DL ? u * u * u : 3 * DL * DL * (u - 4 / 29);
  function lin2lab(r, g, b) { const f = M.map((m, i) => fLab((m[0] * r + m[1] * g + m[2] * b) / WN[i])); return [116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])]; }
  const rgb2lab = c => lin2lab(s2l(c[0]), s2l(c[1]), s2l(c[2]));
  function lab2lin(l) { const fy = (l[0] + 16) / 116, x = WN[0] * fInv(fy + l[1] / 500), y = WN[1] * fInv(fy), z = WN[2] * fInv(fy - l[2] / 200); return MI.map(m => m[0] * x + m[1] * y + m[2] * z); }
  const inGamut = l => lab2lin(l).every(v => v >= -0.0005 && v <= 1.0005);
  const lab2rgb8 = l => lab2lin(l).map(v => Math.round(clamp(l2s(clamp(v, 0, 1)), 0, 255)));
  const lch = (L, C, h) => [L, C * Math.cos(h * D), C * Math.sin(h * D)];
  const de76 = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]);
  function de00(p, q) {
    const [L1, a1, b1] = p, [L2, a2, b2] = q;
    const cb = (Math.hypot(a1, b1) + Math.hypot(a2, b2)) / 2, c7 = Math.pow(cb, 7), g = 0.5 * (1 - Math.sqrt(c7 / (c7 + 6103515625)));
    const a1p = (1 + g) * a1, a2p = (1 + g) * a2, c1 = Math.hypot(a1p, b1), c2 = Math.hypot(a2p, b2);
    const hue = (b, a) => (a === 0 && b === 0) ? 0 : ((Math.atan2(b, a) / D) % 360 + 360) % 360;
    const h1 = hue(b1, a1p), h2 = hue(b2, a2p), dl = L2 - L1, dc = c2 - c1;
    let dh = 0; if (c1 * c2 !== 0) { dh = h2 - h1; if (dh > 180) dh -= 360; else if (dh < -180) dh += 360; }
    const dH = 2 * Math.sqrt(c1 * c2) * Math.sin(dh / 2 * D), lb = (L1 + L2) / 2, cbp = (c1 + c2) / 2;
    let hb; if (c1 * c2 === 0) hb = h1 + h2; else if (Math.abs(h1 - h2) <= 180) hb = (h1 + h2) / 2; else if (h1 + h2 < 360) hb = (h1 + h2 + 360) / 2; else hb = (h1 + h2 - 360) / 2;
    const t = 1 - 0.17 * Math.cos((hb - 30) * D) + 0.24 * Math.cos(2 * hb * D) + 0.32 * Math.cos((3 * hb + 6) * D) - 0.20 * Math.cos((4 * hb - 63) * D);
    const dth = 30 * Math.exp(-Math.pow((hb - 275) / 25, 2)), cp7 = Math.pow(cbp, 7), rc = 2 * Math.sqrt(cp7 / (cp7 + 6103515625));
    const sl = 1 + 0.015 * (lb - 50) * (lb - 50) / Math.sqrt(20 + (lb - 50) * (lb - 50)), sc = 1 + 0.045 * cbp, sh = 1 + 0.015 * cbp * t, rt = -Math.sin(2 * dth * D) * rc;
    return Math.sqrt(Math.pow(dl / sl, 2) + Math.pow(dc / sc, 2) + Math.pow(dH / sh, 2) + rt * (dc / sc) * (dH / sh));
  }
  function hsv(h, s, v) { h = ((h % 360) + 360) % 360; const c = v * s, hp = h / 60, x = c * (1 - Math.abs(hp % 2 - 1)), m = v - c;
    const p = hp < 1 ? [c, x, 0] : hp < 2 ? [x, c, 0] : hp < 3 ? [0, c, x] : hp < 4 ? [0, x, c] : hp < 5 ? [x, 0, c] : [c, 0, x]; return p.map(u => (u + m) * 255); }
  const hsv8 = (h, s, v) => hsv(h, s, v).map(Math.round);

  // ---------- 設定 ----------
  const SECT = K.sect.map(([n, h]) => ({ n, h, col: lab2rgb8(lch(66, 34, h)) }));
  const ATTR = { L: '明るさ', C: 'あざやかさ', h: '色相（色み）' };
  const targetDE = lv => Math.max(K.deMin, K.de0 * Math.pow(K.deR, lv - 1));
  const gridN = lv => { let n = 2; for (const [from, g] of K.grid) if (lv >= from) n = g; return Math.min(n, (document.getElementById('ctStage').clientWidth || 440) < K.narrow ? K.narrowMax : 99); };   // はばのせまい画面では、押しやすい大きさをたもつ
  const MODES = {
    classic: { n: 'クラシック', e: '🎯', d: '1つだけ色がちがうタイルをタップ！ 正解するたびにレベルが上がり、色の差は小さく、マスは多くなります。' },
    time: { n: 'タイムアタック', e: '⏱', d: `${K.time}秒で何問、見つけられる？ まちがえるとレベルが${K.timeDown}つ下がります。` },
    match: { n: '色あわせ', e: '🎚', d: `3つのスライダー（色相・あざやかさ・明るさ）を動かして、お手本と同じ色を作ろう。全${K.matchRounds}問。近いほど高い点です。` },
    sort: { n: 'グラデーション並べ', e: '🌈', d: `ばらばらのタイルを、色がなめらかに変わる順に並べよう。タイルを2つタップすると入れかわります。全${K.sort.length}問。` },
  };

  // ---------- 保存（この端末の中だけ） ----------
  const LSK = 'shimulabo.color-test.v2';
  const store = { best: {}, sound: false, lives: 3 };
  try { const o = JSON.parse(localStorage.getItem(LSK) || 'null'); if (o && typeof o === 'object') {
    for (const m in MODES) if (o.best && o.best[m] && isFinite(+o.best[m].v)) store.best[m] = { v: +o.best[m].v, de: isFinite(+o.best[m].de) ? +o.best[m].de : null };
    store.sound = o.sound === true; store.lives = o.lives === 1 ? 1 : 3; } } catch (_) {}
  const save = () => { try { localStorage.setItem(LSK, JSON.stringify(store)); } catch (_) {} };
  const bestTxt = m => { const b = store.best[m]; if (!b) return 'まだ記録なし'; return 'ベスト ' + (m === 'classic' ? 'レベル' + b.v : m === 'time' ? b.v + '問' : b.v + '点'); };

  // ---------- 音（はじめはオフ） ----------
  let ac = null;
  function beep(kind) {
    if (!store.sound) return;
    try { ac = ac || new (window.AudioContext || window.webkitAudioContext)();
      const seq = { ok: [[880, 0], [1320, .07]], ng: [[196, 0]], up: [[660, 0], [880, .08], [1175, .16]], tick: [[520, 0]], end: [[784, 0], [988, .1], [1318, .2]] }[kind];
      seq.forEach(([f, d]) => { const o = ac.createOscillator(), g = ac.createGain(), t = ac.currentTime + d; o.type = kind === 'ng' ? 'triangle' : 'sine'; o.frequency.value = f;
        g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(.1, t + .012); g.gain.exponentialRampToValueAtTime(.0001, t + .17); o.connect(g); g.connect(ac.destination); o.start(t); o.stop(t + .19); });
    } catch (_) {}
  }

  // ---------- 画面の部品 ----------
  const board = $('ctBoard'), stage = $('ctStage'), over = $('ctOver'), fx = $('ctFx');
  function fit(c) { const w = c.clientWidth || 300, h = c.clientHeight || 200, d = Math.min(2, window.devicePixelRatio || 1);
    if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); }
    const x = c.getContext('2d'); x.setTransform(d, 0, 0, d, 0, 0); return [w, h, x]; }
  let parts = [], fxDirty = false;
  function burst(el, rgb, n) {
    if (RM) return; const sr = stage.getBoundingClientRect(), r = el.getBoundingClientRect(), cx = r.left - sr.left + r.width / 2, cy = r.top - sr.top + r.height / 2;
    for (let i = 0; i < (n || 18); i++) { const a = Math.random() * Math.PI * 2, v = 80 + Math.random() * 190;
      parts.push({ x: cx, y: cy, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 70, life: 0, max: .5 + Math.random() * .4, r: 3 + Math.random() * 5, c: i % 3 ? css(rgb) : '#ffffff', sq: i % 2 }); }
  }
  function confetti() {
    if (RM) return; const w = stage.clientWidth;
    for (let i = 0; i < 70; i++) parts.push({ x: Math.random() * w, y: -10 - Math.random() * 60, vx: (Math.random() - .5) * 80, vy: 60 + Math.random() * 120, life: 0, max: 1.6 + Math.random() * .9, r: 5 + Math.random() * 5, c: css(hsv(Math.random() * 360, .7, 1)), sq: 1, g: 160 });
  }
  function drawFx(dt) {
    if (!parts.length && !fxDirty) return;
    const [w, h, x] = fit(fx); x.clearRect(0, 0, w, h);
    parts = parts.filter(p => { p.life += dt; if (p.life > p.max) return false; p.vy += (p.g || 430) * dt; p.x += p.vx * dt; p.y += p.vy * dt; const k = 1 - p.life / p.max;
      x.globalAlpha = Math.min(1, k * 1.6); x.fillStyle = p.c; if (p.sq) x.fillRect(p.x - p.r / 2, p.y - p.r / 2, p.r, p.r); else { x.beginPath(); x.arc(p.x, p.y, p.r * k, 0, 7); x.fill(); } return true; });
    x.globalAlpha = 1; fxDirty = parts.length > 0;
  }
  function banner(t) { const b = $('ctBanner'); b.textContent = t; b.classList.remove('go'); void b.offsetWidth; b.classList.add('go'); }
  function pop(el) { el.classList.remove('pop'); void el.offsetWidth; el.classList.add('pop'); }

  // ---------- ゲームの状態 ----------
  const st = { mode: 'classic', playing: false, token: 0, level: 1, lives: 3, combo: 0, maxCombo: 0, score: 0, tEnd: 0, q: null, oddIdx: -1, lock: false, qT: 0, log: [], bagS: [], bagA: [], res: null, t0: 0 };
  function after(ms, fn, fast) { const tk = st.token; if (fast || ms <= 0) { fn(); return; } setTimeout(() => { if (tk === st.token) fn(); }, ms); }

  // 1問を作る：ねらいの色差（CIEDE2000）になる2色を、CIELAB の中でさがす
  function makeQ(level, sector, attr) {
    const target = targetDE(level);
    for (let t = 0; t < 480; t++) {
      const at = t < 160 ? attr : 'L', relax = t >= 320;
      const L = 48 + Math.random() * 24, C = relax ? 10 + Math.random() * 10 : 22 + Math.random() * 18, h = sector * 60 + 6 + Math.random() * 48, sign = Math.random() < .5 ? -1 : 1;
      const mod = s => at === 'L' ? lch(L + sign * s, C, h) : at === 'C' ? lch(L, Math.max(0, C + sign * s), h) : lch(L, C, h + sign * s);
      const max = at === 'L' ? 45 : at === 'C' ? (sign < 0 ? C : 60) : 100, base = lch(L, C, h);
      if (!inGamut(base) || de00(base, mod(max)) < target) continue;
      let lo = 0, hi = max; for (let i = 0; i < 36; i++) { const m = (lo + hi) / 2; if (de00(base, mod(m)) < target) lo = m; else hi = m; }
      const odd = mod(hi); if (!inGamut(odd)) continue;
      const rb = lab2rgb8(base), ro = lab2rgb8(odd); if (rb.join() === ro.join()) continue;
      const la = rgb2lab(rb), lo2 = rgb2lab(ro), d = de00(la, lo2);
      if (d < target * .6 || d > target * 1.5) continue;       // 256段階に丸めたあとの色差が、ねらいから大きくずれたら作り直す
      return { level, target, sector, attr: at, base: rb, odd: ro, de00: d, de76: de76(la, lo2) };
    }
    const rb = [150, 150, 150]; let k = 1; while (k < 60 && de00(rgb2lab(rb), rgb2lab([150 + k, 150 + k, 150 + k])) < target) k++;
    const ro = [150 + k, 150 + k, 150 + k], la = rgb2lab(rb), lo2 = rgb2lab(ro);
    return { level, target, sector, attr: 'L', base: rb, odd: ro, de00: de00(la, lo2), de76: de76(la, lo2), fallback: true };
  }
  function renderBoard(q, idle) {
    const n = idle ? 4 : gridN(q.level); board.style.setProperty('--n', n); board.style.setProperty('--g', n >= 6 ? '4px' : '6px'); board.style.setProperty('--r', n >= 6 ? '7px' : '10px');
    const fr = document.createDocumentFragment();
    for (let i = 0; i < n * n; i++) { const b = document.createElement('button'); b.type = 'button'; b.className = 'ct-tile' + (idle ? ' idle' : ''); b.style.setProperty('--i', (i % n) + Math.floor(i / n));
      b.style.backgroundColor = idle ? css(hsv(i * 22.5, .62, .95)) : css(i === st.oddIdx ? q.odd : q.base); b.dataset.i = i; if (idle) { b.tabIndex = -1; b.setAttribute('aria-hidden', 'true'); } else b.setAttribute('aria-label', 'タイル ' + (i + 1)); fr.appendChild(b); }
    board.textContent = ''; board.appendChild(fr);
  }
  function nextQ() {
    if (!st.playing) return;
    if (!st.bagS.length) st.bagS = shuffle([0, 1, 2, 3, 4, 5]); if (!st.bagA.length) st.bagA = shuffle(['L', 'C', 'h']);
    const q = st.q = makeQ(st.level, st.bagS.pop(), st.bagA.pop()), n = gridN(st.level);
    st.oddIdx = Math.floor(Math.random() * n * n); st.lock = false; st.qT = performance.now(); renderBoard(q); hud();
  }
  function answer(idx, fast) {
    if (!st.playing || st.lock || !st.q || (st.mode !== 'classic' && st.mode !== 'time')) return false;
    const q = st.q, ok = idx === st.oddIdx, tiles = board.children; st.lock = true;
    st.log.push({ level: q.level, sector: q.sector, attr: q.attr, de00: q.de00, de76: q.de76, target: q.target, ok, ms: Math.round(performance.now() - st.qT) });
    if (ok) {
      st.combo++; st.maxCombo = Math.max(st.maxCombo, st.combo); st.score++; st.level++;
      if (tiles[idx]) { tiles[idx].classList.add('hit'); burst(tiles[idx], q.odd); }
      if (gridN(st.level) !== gridN(st.level - 1)) { banner(`レベル${st.level}！ マスがふえた`); beep('up'); } else if (st.level % 5 === 0) { banner(`レベル${st.level}！`); beep('up'); } else if (st.combo > 0 && st.combo % 5 === 0) { banner(`${st.combo}コンボ！`); beep('up'); } else beep('ok');
      hud(); pop($('hudA')); if (st.combo >= 2) pop($('hudC'));
      after(430, nextQ, fast);
    } else {
      st.combo = 0; if (tiles[idx]) tiles[idx].classList.add('miss'); if (tiles[st.oddIdx]) tiles[st.oddIdx].classList.add('reveal'); beep('ng');
      if (st.mode === 'classic') { st.lives--; hud(); pop($('hudB')); if (st.lives <= 0) { after(1200, endGame, fast); return ok; } }
      else { st.level = Math.max(1, st.level - K.timeDown); hud(); }
      after(1050, nextQ, fast);
    }
    return ok;
  }
  board.addEventListener('click', e => { const b = e.target.closest('.ct-tile'); if (b && !b.classList.contains('idle')) answer(+b.dataset.i); });

  // ---------- 色あわせ ----------
  const mt = { round: 0, total: 0, target: null, trgb: null, log: [], shown: false, t0: 0 };
  const mtCur = () => ({ h: +$('mtH').value, s: +$('mtS').value / 100, v: +$('mtV').value / 100 });
  const grad = fn => 'linear-gradient(90deg,' + Array.from({ length: 13 }, (_, i) => css(fn(i / 12))).join(',') + ')';
  function mtDraw() {
    const c = mtCur(); $('mtY').style.backgroundColor = css(hsv8(c.h, c.s, c.v)); if (mt.trgb) $('mtT').style.backgroundColor = css(mt.trgb);
    $('mtHS').style.background = grad(t => hsv(t * 360, Math.max(.25, c.s), Math.max(.35, c.v))); $('mtSS').style.background = grad(t => hsv(c.h, t, c.v)); $('mtVS').style.background = grad(t => hsv(c.h, c.s, t));
    $('mtHV').textContent = Math.round(c.h) + '°'; $('mtSV').textContent = Math.round(c.s * 100) + '%'; $('mtVV').textContent = Math.round(c.v * 100) + '%';
  }
  function mtNew() {
    mt.round++; const sec = mt.bag.pop(), h = Math.round((sec * 60 + Math.random() * 60) % 360), s = Math.round(35 + Math.random() * 65) / 100, v = Math.round(45 + Math.random() * 55) / 100;
    mt.target = { h, s, v }; mt.trgb = hsv8(h, s, v); mt.shown = false; mt.t0 = performance.now();
    $('mtH').value = Math.round((h + 90 + Math.random() * 180) % 360); $('mtS').value = 50; $('mtV').value = 60;
    ['mtH', 'mtS', 'mtV'].forEach(i => $(i).disabled = false); ['mkH', 'mkS', 'mkV'].forEach(i => $(i).hidden = true);
    $('mtRes').hidden = true; $('mtGo').textContent = 'この色で決定'; mtDraw(); hud();
  }
  function mtDecide(fast) {
    if (!st.playing || st.mode !== 'match') return;
    if (mt.shown) { if (mt.round >= K.matchRounds) endGame(); else mtNew(); return; }
    const c = mtCur(), y = hsv8(c.h, c.s, c.v), la = rgb2lab(mt.trgb), ly = rgb2lab(y), d = de00(la, ly), pts = Math.max(0, Math.round(100 - K.matchK * d));
    let dh = c.h - mt.target.h; dh = ((dh + 540) % 360) - 180;
    const ds = Math.round((c.s - mt.target.s) * 100), dv = Math.round((c.v - mt.target.v) * 100);
    mt.log.push({ target: mt.trgb, yours: y, th: mt.target, yh: c, de00: d, de76: de76(la, ly), pts, dh, ds, dv, ms: Math.round(performance.now() - mt.t0) });
    mt.total += pts; mt.shown = true; ['mtH', 'mtS', 'mtV'].forEach(i => $(i).disabled = true);
    const mk = (id, p) => { $(id).hidden = false; $(id).style.left = (p * 100) + '%'; }; mk('mkH', mt.target.h / 360); mk('mkS', mt.target.s); mk('mkV', mt.target.v);
    const sg = n => (n > 0 ? '＋' : n < 0 ? '−' : '±') + Math.abs(n);
    $('mtRes').hidden = false; $('mtRes').innerHTML = `色差 ΔE00 ＝ <b>${d.toFixed(1)}</b> → <b>${pts}点</b><br>お手本とのずれ：色相 ${sg(Math.round(dh))}°／あざやかさ ${sg(ds)}／明るさ ${sg(dv)}<br><small>白い線が、お手本の場所です。</small>`;
    $('mtGo').textContent = mt.round >= K.matchRounds ? '結果を見る' : 'つぎの色へ';
    if (pts >= 85) { burst($('mtY'), y, 26); beep('up'); banner(pts >= 95 ? 'ほぼ同じ色！' : 'おしい！ いい色'); } else beep(pts >= 50 ? 'ok' : 'ng');
    hud(); pop($('hudB'));
    if (fast) mtDecide();
  }
  ['mtH', 'mtS', 'mtV'].forEach(i => $(i).addEventListener('input', mtDraw));
  $('mtGo').addEventListener('click', () => mtDecide());

  // ---------- グラデーション並べ ----------
  const so = { round: 0, total: 0, rgb: [], order: [], sel: -1, moves: 0, log: [], checked: false, de: 0, min: 0, t0: 0, n: 0 };
  function soMake(n, target) {
    for (let relax = 0; relax < 8; relax++) {
      const tg = target * Math.pow(.9, relax);
      for (let t = 0; t < 300; t++) {
        const L = 50 + Math.random() * 22, C = 8 + Math.random() * 24, h = Math.random() * 360, c0 = lch(L, C, h);
        let d = [(Math.random() - .5) * 1.4, Math.random() - .5, Math.random() - .5]; const len = Math.hypot(d[0], d[1], d[2]) || 1; d = d.map(v => v / len);
        const line = s => Array.from({ length: n }, (_, i) => c0.map((v, k) => v + d[k] * s * (i - (n - 1) / 2)));
        const mean = a => { let m = 0; for (let i = 1; i < a.length; i++) m += de00(a[i - 1], a[i]); return m / (a.length - 1); };
        if (mean(line(14)) < tg) continue;
        let lo = 0, hi = 14; for (let i = 0; i < 30; i++) { const m = (lo + hi) / 2; if (mean(line(m)) < tg) lo = m; else hi = m; }
        const labs = line(hi); if (!labs.every(inGamut)) continue;
        const rgb = labs.map(lab2rgb8); if (new Set(rgb.map(c => c.join())).size !== n) continue;
        const q = rgb.map(rgb2lab); let mn = 1e9, sum = 0; for (let i = 1; i < n; i++) { const e = de00(q[i - 1], q[i]); mn = Math.min(mn, e); sum += e; }
        if (mn < tg * .55) continue;
        return { rgb, de: sum / (n - 1), min: mn };
      }
    }
    const rgb = Array.from({ length: n }, (_, i) => { const g = Math.round(60 + i * 140 / (n - 1)); return [g, g, g]; }), q = rgb.map(rgb2lab); let sum = 0, mn = 1e9;
    for (let i = 1; i < n; i++) { const e = de00(q[i - 1], q[i]); sum += e; mn = Math.min(mn, e); } return { rgb, de: sum / (n - 1), min: mn };
  }
  function soPlace() {
    const n = so.n, rows = Math.ceil(n / 5), g = $('soGrid'); g.style.aspectRatio = `5 / ${rows}`;
    so.order.forEach((ci, slot) => { const el = g.children[ci]; el.style.left = `calc(${(slot % 5) * 20}% + 3px)`; el.style.top = `calc(${Math.floor(slot / 5) * 100 / rows}% + 3px)`; el.dataset.slot = slot; el.classList.toggle('sel', slot === so.sel); });
  }
  function soNew() {
    so.round++; const cfg = K.sort[so.round - 1], made = soMake(cfg.n, cfg.de), n = so.n = cfg.n; so.rgb = made.rgb; so.de = made.de; so.min = made.min; so.sel = -1; so.moves = 0; so.checked = false; so.t0 = performance.now();
    const mid = Array.from({ length: n - 2 }, (_, i) => i + 1); let sh; do { sh = shuffle(mid.slice()); } while (sh.filter((v, i) => v === mid[i]).length > (n - 2) / 4);
    so.order = [0, ...sh, n - 1];
    const g = $('soGrid'), rows = Math.ceil(n / 5); g.textContent = '';
    for (let ci = 0; ci < n; ci++) { const b = document.createElement('button'); b.type = 'button'; b.className = 'ct-stile' + (ci === 0 || ci === n - 1 ? ' fix' : ''); b.style.backgroundColor = css(so.rgb[ci]); b.style.width = 'calc(20% - 6px)'; b.style.height = `calc(${100 / rows}% - 6px)`; b.style.setProperty('--i', so.order.indexOf(ci)); b.dataset.ci = ci; b.setAttribute('aria-label', ci === 0 || ci === n - 1 ? '動かないタイル' : '色のタイル'); g.appendChild(b); }
    soPlace(); $('soRes').hidden = true; $('soHint').hidden = false; $('soGo').textContent = 'できた！答え合わせ'; hud();
  }
  function soTap(slot) {
    if (!st.playing || st.mode !== 'sort' || so.checked || slot === 0 || slot === so.n - 1) return;
    if (so.sel < 0) { so.sel = slot; beep('tick'); } else if (so.sel === slot) so.sel = -1;
    else { [so.order[so.sel], so.order[slot]] = [so.order[slot], so.order[so.sel]]; so.sel = -1; so.moves++; beep('tick'); }
    soPlace(); hud();
  }
  $('soGrid').addEventListener('click', e => { const b = e.target.closest('.ct-stile'); if (b) soTap(+b.dataset.slot); });
  function soCheck(fast) {
    if (!st.playing || st.mode !== 'sort') return;
    if (so.checked) { if (so.round >= K.sort.length) endGame(); else soNew(); return; }
    so.checked = true; so.sel = -1; const n = so.n, free = n - 2, wrong = []; for (let s = 1; s < n - 1; s++) if (so.order[s] !== s) wrong.push(s);
    const correct = free - wrong.length, pts = Math.round(100 * correct / free), g = $('soGrid');
    so.log.push({ n, de: so.de, min: so.min, correct, free, pts, moves: so.moves, ms: Math.round(performance.now() - so.t0), arr: so.order.slice(), rgb: so.rgb.slice() });
    so.total += pts;
    so.order.forEach((ci, slot) => { const el = g.children[ci]; el.classList.remove('sel'); el.style.animation = ''; el.style.setProperty('--i', slot); el.classList.add(ci === slot ? 'ok' : 'ng'); });
    $('soHint').hidden = true; $('soRes').hidden = false;
    $('soRes').innerHTML = `正しい場所：<b>${correct} / ${free}</b> → <b>${pts}点</b><br>となりどうしの色差（平均）：ΔE00 ＝ <b>${so.de.toFixed(1)}</b>${wrong.length ? '<br><small>ふるえたタイルを、正しい場所にもどしました。</small>' : ''}`;
    $('soGo').textContent = so.round >= K.sort.length ? '結果を見る' : 'つぎの問題へ';
    if (!wrong.length) { beep('up'); banner('ぜんぶ正解！'); burst(g, so.rgb[Math.floor(n / 2)], 30); } else beep('ng');
    after(1000, () => { so.order = so.order.map((_, i) => i); soPlace(); }, fast); hud(); pop($('hudB'));
    if (fast) soCheck();
  }
  $('soGo').addEventListener('click', () => soCheck());

  // ---------- 表示（HUD・モード・オーバーレイ） ----------
  function hud() {
    const m = st.mode, set = (k, l, v) => { $('hud' + k + 'L').textContent = l; $('hud' + k).textContent = v; };
    if (m === 'classic') { set('A', 'レベル', st.level); set('B', 'ライフ', st.playing || st.log.length ? '♥'.repeat(Math.max(0, st.lives)) + '♡'.repeat(Math.max(0, store.lives - st.lives)) : '♥'.repeat(store.lives)); set('C', 'コンボ', st.combo); set('D', '色差 ΔE', st.q && st.playing ? st.q.de00.toFixed(1) : '—'); }
    else if (m === 'time') { set('A', '正解', st.score + '問'); set('B', 'のこり', st.playing ? Math.ceil(Math.max(0, st.tEnd - performance.now()) / 1000) + '秒' : K.time + '秒'); set('C', 'レベル', st.level); set('D', '色差 ΔE', st.q && st.playing ? st.q.de00.toFixed(1) : '—'); }
    else if (m === 'match') { const l = mt.log[mt.log.length - 1]; set('A', '問題', Math.max(1, mt.round) + ' / ' + K.matchRounds); set('B', '合計点', mt.total + '点'); set('C', '前の ΔE', l ? l.de00.toFixed(1) : '—'); set('D', '前の点', l ? l.pts + '点' : '—'); }
    else { set('A', '問題', Math.max(1, so.round) + ' / ' + K.sort.length); set('B', '合計点', so.total + '点'); set('C', '入れかえ', so.moves + '回'); set('D', 'となり ΔE', so.de ? so.de.toFixed(1) : '—'); }
  }
  function modes() {
    $('ctModes').innerHTML = Object.keys(MODES).map(m => `<button type="button" role="tab" aria-selected="${m === st.mode}" data-m="${m}" class="${m === st.mode ? 'on' : ''}"><i>${MODES[m].e}</i><b>${MODES[m].n}</b><small>${bestTxt(m)}</small></button>`).join('');
  }
  function pane() { const m = st.mode; board.hidden = !(m === 'classic' || m === 'time'); $('ctMatch').hidden = m !== 'match'; $('ctSort').hidden = m !== 'sort';
    const bar = $('ctBar'); bar.hidden = m === 'classic'; bar.classList.remove('warn'); $('ctBarI').style.transform = m === 'time' ? 'scaleX(1)' : 'scaleX(0)'; }
  function overlay(again) {
    const m = st.mode, M = MODES[m]; over.hidden = false; $('ovT').textContent = M.e + ' ' + M.n; $('ovD').textContent = M.d; $('ctStart').textContent = again ? 'もう一度あそぶ' : 'スタート'; $('ovB').textContent = '自己' + bestTxt(m).replace('まだ記録なし', 'ベスト：まだ記録なし');
    $('ovOpt').innerHTML = m === 'classic' ? `<button type="button" data-l="3" class="${store.lives === 3 ? 'on' : ''}">ライフ3（やさしい）</button><button type="button" data-l="1" class="${store.lives === 1 ? 'on' : ''}">1ミスで終了（もとのルール）</button>` : '';
    $('ctQuit').hidden = true;
  }
  function setMode(m) {
    if (!MODES[m]) return; st.token++; st.playing = false; st.mode = m; st.q = null; st.level = 1; st.combo = 0; st.score = 0; st.lives = store.lives; st.log = [];
    mt.round = 0; mt.total = 0; mt.log = []; so.round = 0; so.total = 0; so.log = []; so.moves = 0; so.de = 0;
    modes(); pane(); if (m === 'classic' || m === 'time') renderBoard(null, true);
    if (m === 'match') { mt.trgb = hsv8(200, .6, .85); mtDraw(); } if (m === 'sort' && !$('soGrid').children.length) { $('soGrid').style.aspectRatio = '5 / 2'; }
    overlay(false); hud();
  }
  function start(m, opt) {
    if (m && MODES[m] && m !== st.mode) setMode(m); if (opt && (opt.lives === 1 || opt.lives === 3)) { store.lives = opt.lives; save(); }
    m = st.mode; st.token++; st.playing = true; st.level = 1; st.combo = 0; st.maxCombo = 0; st.score = 0; st.lives = store.lives; st.log = []; st.bagS = []; st.bagA = []; st.q = null; st.t0 = performance.now(); st.lock = false;
    over.hidden = true; $('ctResult').hidden = true; $('ctQuit').hidden = false; parts = []; fxDirty = true; pane();
    if (m === 'time') st.tEnd = performance.now() + K.time * 1000;
    if (m === 'classic' || m === 'time') nextQ();
    else if (m === 'match') { mt.round = 0; mt.total = 0; mt.log = []; mt.bag = shuffle([0, 1, 2, 3, 4, 5]); mtNew(); }
    else { so.round = 0; so.total = 0; so.log = []; soNew(); }
    hud();
  }
  $('ctModes').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setMode(b.dataset.m); });
  $('ovOpt').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { store.lives = +b.dataset.l === 1 ? 1 : 3; st.lives = store.lives; save(); overlay(false); hud(); } });
  $('ctStart').addEventListener('click', () => start());
  $('ctQuit').addEventListener('click', () => endGame());
  $('againBtn').addEventListener('click', () => { start(); stage.scrollIntoView({ behavior: RM ? 'auto' : 'smooth', block: 'center' }); });
  $('ctSnd').addEventListener('click', () => { store.sound = !store.sound; save(); snd(); beep('ok'); });
  function snd() { const b = $('ctSnd'); b.textContent = store.sound ? '🔊 音：オン' : '🔇 音：オフ'; b.setAttribute('aria-pressed', store.sound); }

  // ---------- 結果 ----------
  let SHARE = '色当てゲーム👁️ 1つだけ違う色、どこまで見分けられる？君は何レベル？', cardBlob = null;
  const fig = { t: 1, key: '' };
  const agg = a => { const o = a.filter(l => l.ok); return { n: a.length, ok: o.length, miss: a.length - o.length, min: o.length ? Math.min(...o.map(l => l.de00)) : null }; };
  function buildResult() {
    const m = st.mode, M = MODES[m], R = { mode: m, name: M.n, emoji: M.e };
    if (m === 'classic' || m === 'time') {
      if (!st.log.length) return null;
      const ok = st.log.filter(l => l.ok), bestQ = ok.length ? ok.reduce((a, l) => l.de00 < a.de00 ? l : a) : null;
      R.kind = 'find'; R.sect = SECT.map((_, i) => agg(st.log.filter(l => l.sector === i))); R.attr = {}; for (const k in ATTR) R.attr[k] = agg(st.log.filter(l => l.attr === k));
      R.minDE = bestQ ? bestQ.de00 : null; R.minDE76 = bestQ ? bestQ.de76 : null; R.n = st.log.length; R.ok = ok.length; R.maxCombo = st.maxCombo;
      if (m === 'classic') { R.v = st.level; R.big = st.level; R.unit = ''; R.label = 'とどいたレベル（クラシック・' + (store.lives === 1 ? '1ミスで終了' : 'ライフ3') + '）'; R.cardBig = 'レベル ' + st.level; }
      else { R.v = st.score; R.big = st.score; R.unit = '問'; R.label = K.time + '秒で正解した数（タイムアタック）'; R.cardBig = st.score + '問 正解'; }
      const withMin = R.sect.map((d, i) => ({ ...d, i })).filter(d => d.min != null).sort((a, b) => a.min - b.min), missed = R.sect.map((d, i) => ({ ...d, i })).filter(d => d.miss > 0);
      let t = bestQ ? `見分けられた一番小さい色の差は <b>ΔE00 ＝ ${bestQ.de00.toFixed(2)}</b>（CIE76 では ΔE*ab ＝ ${bestQ.de76.toFixed(2)}）。「${SECT[bestQ.sector].n}」っぽい色の、${ATTR[bestQ.attr]}のちがいでした。` : 'こんどは、正解のタイルを1つ見つけてみよう。';
      if (bestQ && bestQ.de76 < K.jnd76) t += ` CIE76 で「ちょうど気づける差」のめやすとされる ${K.jnd76} より小さい差です。`;
      if (withMin.length >= 2) t += `<br>いちばん小さい差まで見つけた向き：<b>${SECT[withMin[0].i].n}</b>（ΔE00 ${withMin[0].min.toFixed(1)}）。`;
      if (missed.length) t += `<br>まちがえた向き：${missed.map(d => `${SECT[d.i].n}（${d.miss}回）`).join('・')}。`;
      t += `<br><small>${R.n}問の結果です。問題の数が少ないと、たまたまの差も大きくなります。画面の明るさや夜間モードでも変わるので、何回か遊んでくらべてみてください。遊びの結果で、検査や診断ではありません。</small>`;
      R.text = t; R.cardLine = bestQ ? `見分けた一番小さい色の差  ΔE00 ＝ ${bestQ.de00.toFixed(2)}` : '色のちがいを見つけるゲーム';
      R.sum = [['一番小さい色差', bestQ ? bestQ.de00.toFixed(2) : '—', 'ΔE00（CIEDE2000）'], ['同じ問題の CIE76', bestQ ? bestQ.de76.toFixed(2) : '—', 'ΔE*ab'], ['正解 / 問題', `${R.ok} / ${R.n}`, '最大コンボ ' + st.maxCombo], ['自己ベスト', '', '']];
      R.figNote = '図の見方：色の向きごとに、正解した中で一番小さい色差を表しています。外がわまでのびているほど、小さい差まで見つけました。';
      R.share = m === 'classic' ? `色当てゲーム、レベル${st.level}まで到達できた👁️${bestQ ? ' 見分けた一番小さい色の差は ΔE ' + bestQ.de00.toFixed(1) + '。' : ''} 君は？` : `色当てゲームのタイムアタック、${K.time}秒で${st.score}問 見つけた👁️${bestQ ? ' 一番小さい色の差は ΔE ' + bestQ.de00.toFixed(1) + '。' : ''} 君は？`;
    } else if (m === 'match') {
      if (!mt.log.length) return null;
      const b = mt.log.reduce((a, l) => l.de00 < a.de00 ? l : a), avg = k => mt.log.reduce((s, l) => s + Math.abs(l[k]), 0) / mt.log.length;
      const off = [['色相（色み）', avg('dh') / 1.8], ['あざやかさ', avg('ds')], ['明るさ', avg('dv')]].sort((a, c) => c[1] - a[1]);
      R.kind = 'match'; R.log = mt.log; R.v = mt.total; R.big = mt.total; R.unit = '点 / ' + K.matchRounds * 100; R.label = `色あわせ ${mt.log.length}問の合計点`; R.cardBig = mt.total + '点'; R.minDE = b.de00; R.minDE76 = b.de76;
      R.text = `いちばん近づけた色は <b>ΔE00 ＝ ${b.de00.toFixed(2)}</b>（CIE76 では ${b.de76.toFixed(2)}）でした。ずれの平均は、色相 ${avg('dh').toFixed(0)}°・あざやかさ ${avg('ds').toFixed(0)}・明るさ ${avg('dv').toFixed(0)}。<b>${off[0][0]}</b>を合わせるのが、いちばんむずかしかったようです。<br><small>点数は「100 − ${K.matchK} × ΔE00」（このページの設定）。遊びの結果で、検査や診断ではありません。</small>`;
      R.cardLine = `いちばん近づけた色の差  ΔE00 ＝ ${b.de00.toFixed(2)}`;
      R.sum = [['一番近い色差', b.de00.toFixed(2), 'ΔE00（CIEDE2000）'], ['色差の平均', (mt.log.reduce((s, l) => s + l.de00, 0) / mt.log.length).toFixed(2), 'ΔE00'], ['問題', mt.log.length + '問', '1問100点'], ['自己ベスト', '', '']];
      R.figNote = '図の見方：色の輪の上で、● がお手本、○ があなたの作った色です。角度が色相、中心からのきょりがあざやかさ。線が短いほど近い色です。';
      R.share = `色当てゲームの「色あわせ」で ${mt.total}点（${K.matchRounds * 100}点まん点）🎚 いちばん近づけた色の差は ΔE ${b.de00.toFixed(1)}。君は？`;
    } else {
      if (!so.log.length) return null;
      const perfect = so.log.filter(l => l.correct === l.free), b = perfect.length ? perfect.reduce((a, l) => l.de < a.de ? l : a) : null;
      R.kind = 'sort'; R.log = so.log; R.v = so.total; R.big = so.total; R.unit = '点 / ' + K.sort.length * 100; R.label = `グラデーション並べ ${so.log.length}問の合計点`; R.cardBig = so.total + '点'; R.minDE = b ? b.de : null;
      R.text = (b ? `ぜんぶ正しく並べられた中で、となりどうしの色差が一番小さかったのは <b>ΔE00 ＝ ${b.de.toFixed(2)}</b>（${b.n}枚）でした。` : 'ぜんぶ正しく並べられた問題は、まだありません。となりのタイルと見くらべながら、もう一度ためしてみよう。') + `<br><small>色差は、となりどうしの平均です。遊びの結果で、検査や診断ではありません。</small>`;
      R.cardLine = b ? `ぜんぶ並べられた一番小さい色の差  ΔE00 ＝ ${b.de.toFixed(2)}` : '色の順に並べるゲーム';
      R.sum = [['並べられた一番小さい色差', b ? b.de.toFixed(2) : '—', 'ΔE00・となりの平均'], ['ぜんぶ正解', perfect.length + ' / ' + so.log.length + '問', ''], ['入れかえた回数', so.log.reduce((s, l) => s + l.moves, 0) + '回', ''], ['自己ベスト', '', '']];
      R.figNote = '図の見方：あなたが並べた順です。× のついたタイルは、場所がちがっていました。';
      R.share = `色当てゲームの「グラデーション並べ」で ${so.total}点（${K.sort.length * 100}点まん点）🌈${b ? ' 並べられた一番小さい色の差は ΔE ' + b.de.toFixed(1) + '。' : ''} 君は？`;
    }
    return R;
  }
  function endGame() {
    if (!st.playing) return; st.playing = false; st.token++; const R = buildResult();
    if (!R) { overlay(false); hud(); return; }
    const old = store.best[R.mode], isNew = !old || R.v > old.v; if (isNew && R.v > 0) { store.best[R.mode] = { v: R.v, de: R.minDE }; save(); }
    R.isNew = isNew && R.v > 0 && !!old; R.first = !old && R.v > 0; R.sum[3][1] = bestTxt(R.mode).replace('ベスト ', ''); R.sum[3][2] = R.isNew ? '更新！' : '';
    st.res = R; SHARE = R.share; modes(); overlay(true); hud();
    $('ctResult').hidden = false; $('rLabel').textContent = R.label; $('rUnit').textContent = R.unit; $('rNew').hidden = !R.isNew;
    $('rSum').innerHTML = R.sum.map(s => `<div><span>${s[0]}</span><b>${s[1]}</b><small>${s[2]}</small></div>`).join(''); $('rText').innerHTML = R.text; $('rFigNote').textContent = R.figNote;
    fig.t = RM ? 1 : 0; fig.key = ''; fig.big = R.big; $('rBig').textContent = RM ? R.big : 0; makeCard(R);
    beep('end'); if (R.isNew || R.first) confetti();
    if (!endGame.quiet) $('ctResult').scrollIntoView({ behavior: RM ? 'auto' : 'smooth', block: 'start' });
  }

  // 結果の図（ページの中の canvas と、保存用の画像の両方で使う）
  const val = de => clamp((Math.log(20) - Math.log(Math.max(.3, de))) / (Math.log(20) - Math.log(.5)), .08, 1);
  function drawFig(x, X, Y, W, H, R, t) {
    x.save(); x.translate(X, Y); x.textBaseline = 'middle'; const vert = W < H * 1.15, fs = Math.max(10.5, Math.min(W, H) * .04), e = ease(t);
    if (R.kind === 'find') {
      const rw = vert ? W : W * .6, rh = vert ? H * .64 : H, cx = rw / 2, cy = rh / 2, rad = Math.min(rw * .3, rh * .33), r0 = rad * .24;
      x.strokeStyle = 'rgba(255,255,255,.14)'; x.lineWidth = 1; for (const g of [10, 5, 2.5, 1.25]) { x.beginPath(); x.arc(cx, cy, r0 + (rad - r0) * val(g), 0, 7); x.stroke(); }
      SECT.forEach((s, i) => { const a0 = (-120 + i * 60 + 2) * D, a1 = (-60 + i * 60 - 2) * D, d = R.sect[i], v = d.min == null ? 0 : val(d.min);
        x.beginPath(); x.arc(cx, cy, rad, a0, a1); x.arc(cx, cy, r0, a1, a0, true); x.closePath(); x.fillStyle = rgba(s.col, .2); x.fill();
        if (v > 0) { const rr = r0 + (rad - r0) * v * e; x.beginPath(); x.arc(cx, cy, rr, a0, a1); x.arc(cx, cy, r0, a1, a0, true); x.closePath(); x.fillStyle = css(s.col); x.fill(); }
        const am = (-90 + i * 60) * D, lx = cx + Math.cos(am) * (rad + fs * 2.6), ly = cy + Math.sin(am) * (rad + fs * 1.7);
        x.textAlign = 'center'; x.fillStyle = '#f1f5f9'; x.font = `800 ${fs}px ${F}`; x.fillText(s.n, lx, ly - fs * .55);
        x.fillStyle = '#a5b4cb'; x.font = `700 ${fs * .8}px ${F}`; x.fillText(d.n ? (d.min != null ? 'ΔE ' + d.min.toFixed(1) : '正解なし') + (d.miss ? '・ミス' + d.miss : '') : '出題なし', lx, ly + fs * .6); });
      const bx = vert ? W * .07 : rw + W * .01, bw = vert ? W * .86 : W * .37, bh = vert ? (H - rh - fs * 1.6) / 3 : H * .2, by = vert ? rh + fs * 1.6 : H * .24;
      x.textAlign = 'left'; x.fillStyle = '#f1f5f9'; x.font = `800 ${fs}px ${F}`; x.fillText('色の性質べつ（一番小さい色差）', bx, by - fs * 1.1);
      ['L', 'C', 'h'].forEach((k, j) => { const d = R.attr[k], y = by + j * bh, v = d.min == null ? 0 : val(d.min);
        x.textAlign = 'left'; x.fillStyle = '#e2e8f0'; x.font = `700 ${fs * .9}px ${F}`; x.fillText(ATTR[k], bx, y + fs * .5);
        x.textAlign = 'right'; x.fillStyle = '#fde68a'; x.fillText(d.n ? (d.min != null ? 'ΔE ' + d.min.toFixed(1) : '正解なし') : '出題なし', bx + bw, y + fs * .5);
        x.fillStyle = 'rgba(255,255,255,.14)'; x.beginPath(); x.roundRect(bx, y + fs * 1.2, bw, fs * .7, fs * .35); x.fill();
        if (v > 0) { x.fillStyle = ['#e2e8f0', '#f472b6', '#38bdf8'][j]; x.beginPath(); x.roundRect(bx, y + fs * 1.2, Math.max(fs * .7, bw * v * e), fs * .7, fs * .35); x.fill(); } });
    } else if (R.kind === 'match') {
      const rw = vert ? W : W * .5, rh = vert ? H * .56 : H, cx = rw / 2, cy = rh / 2, rad = Math.min(rw, rh) * .42;
      for (let a = 0; a < 360; a += 6) { const g = x.createRadialGradient(cx, cy, 0, cx, cy, rad); g.addColorStop(0, '#ffffff'); g.addColorStop(1, css(hsv(a + 3, 1, 1))); x.beginPath(); x.moveTo(cx, cy); x.arc(cx, cy, rad, (a - 90 - .4) * D, (a - 90 + 6.4) * D); x.closePath(); x.fillStyle = g; x.fill(); }
      R.log.forEach(l => { const p = (h, s) => [cx + Math.cos((h - 90) * D) * rad * s, cy + Math.sin((h - 90) * D) * rad * s], a = p(l.th.h, l.th.s), b0 = p(l.yh.h, l.yh.s), b = [lerp(a[0], b0[0], e), lerp(a[1], b0[1], e)];
        x.strokeStyle = '#0f172a'; x.lineWidth = Math.max(2, fs * .16); x.beginPath(); x.moveTo(a[0], a[1]); x.lineTo(b[0], b[1]); x.stroke();
        x.beginPath(); x.arc(b[0], b[1], fs * .5, 0, 7); x.fillStyle = css(l.yours); x.fill(); x.strokeStyle = '#0f172a'; x.stroke();
        x.beginPath(); x.arc(a[0], a[1], fs * .42, 0, 7); x.fillStyle = '#0f172a'; x.fill(); x.strokeStyle = '#fff'; x.lineWidth = Math.max(1.5, fs * .12); x.stroke(); });
      const bx = vert ? W * .06 : rw + W * .02, bw = vert ? W * .88 : W * .44, n = R.log.length, by = vert ? rh + fs * .6 : H * .08, bh = (vert ? H - rh - fs : H * .84) / K.matchRounds, sw = Math.min(bh * .8, bw * .2);
      R.log.forEach((l, i) => { const y = by + i * bh; x.fillStyle = css(l.target); x.fillRect(bx, y, sw, bh * .8); x.fillStyle = css(l.yours); x.fillRect(bx + sw, y, sw, bh * .8);
        x.textAlign = 'left'; x.fillStyle = '#e2e8f0'; x.font = `700 ${fs * .9}px ${F}`; x.fillText(`ΔE ${l.de00.toFixed(1)}`, bx + sw * 2 + fs * .6, y + bh * .4);
        x.textAlign = 'right'; x.fillStyle = '#fde68a'; x.font = `800 ${fs}px ${F}`; x.fillText(Math.round(l.pts * e) + '点', bx + bw, y + bh * .4); });
    } else {
      const n = R.log.length, bh = H / K.sort.length;
      R.log.forEach((l, i) => { const y = i * bh, cw = (W * .94) / l.n, x0 = W * .03, ch = bh * .42;
        x.textAlign = 'left'; x.fillStyle = '#e2e8f0'; x.font = `700 ${fs * .9}px ${F}`; x.fillText(`${i + 1}問目（${l.n}枚・となりの色差 ΔE ${l.de.toFixed(1)}）`, x0, y + bh * .16);
        x.textAlign = 'right'; x.fillStyle = '#fde68a'; x.font = `800 ${fs}px ${F}`; x.fillText(`${l.correct}/${l.free}`, W * .97, y + bh * .16);
        l.arr.forEach((ci, s) => { const k = clamp(e * l.n - s, 0, 1); x.globalAlpha = k; x.fillStyle = css(l.rgb[ci]); x.fillRect(x0 + s * cw, y + bh * .32, cw + .5, ch);
          if (ci !== s) { x.fillStyle = '#fff'; x.textAlign = 'center'; x.font = `800 ${Math.min(fs, cw * .7)}px ${F}`; x.fillText('×', x0 + s * cw + cw / 2, y + bh * .32 + ch + fs * .7); } x.globalAlpha = 1; }); });
    }
    x.restore();
  }
  function makeCard(R) {
    const W = 1080, c = document.createElement('canvas'); c.width = c.height = W; const x = c.getContext('2d');
    const bg = x.createLinearGradient(0, 0, W, W); bg.addColorStop(0, '#1e1b4b'); bg.addColorStop(.6, '#0f172a'); bg.addColorStop(1, '#0b1020'); x.fillStyle = bg; x.fillRect(0, 0, W, W);
    for (let i = 0; i < 24; i++) { x.fillStyle = css(hsv(i * 15, .65, 1)); x.fillRect(i * (W / 24), 0, W / 24 + 1, 14); }
    x.textAlign = 'center'; x.textBaseline = 'alphabetic'; x.fillStyle = '#a5b4fc'; x.font = `800 32px ${F}`; x.fillText('色当てゲームの結果', W / 2, 86);
    x.fillStyle = '#e2e8f0'; x.font = `800 36px ${F}`; x.fillText(R.emoji + ' ' + R.name, W / 2, 142);
    x.fillStyle = '#ffffff'; x.font = `900 104px ${F}`; x.fillText(R.cardBig, W / 2, 262);
    x.fillStyle = '#fde68a'; x.font = `800 34px ${F}`; x.fillText(R.cardLine, W / 2, 326);
    x.fillStyle = 'rgba(255,255,255,.05)'; x.beginPath(); x.roundRect(50, 356, W - 100, 580, 28); x.fill();
    drawFig(x, 70, 376, W - 140, 540, R, 1);
    x.textAlign = 'center'; x.textBaseline = 'alphabetic'; x.fillStyle = '#cbd5e1'; x.font = `700 27px ${F}`; x.fillText('1つだけ違う色、どこまで見分けられる？ → shimulabo.com 色当てゲーム', W / 2, 990);
    x.fillStyle = '#94a3b8'; x.font = `600 22px ${F}`; x.fillText('※ 遊びの結果です（検査や診断ではありません）。ΔE00＝CIEDE2000 の色差', W / 2, 1034);
    $('cardImg').src = c.toDataURL('image/png'); cardBlob = null;
    c.toBlob(b => { cardBlob = b; let can = false; try { can = !!(navigator.canShare && navigator.canShare({ files: [new File([b], 'color-test.png', { type: 'image/png' })] })); } catch (_) {} $('shareImgBtn').hidden = !can; }, 'image/png');
  }
  $('saveImgBtn').addEventListener('click', () => { const a = document.createElement('a'); a.href = $('cardImg').src; a.download = 'color-test.png'; document.body.appendChild(a); a.click(); a.remove(); });
  $('shareImgBtn').addEventListener('click', async () => { if (!cardBlob) return; try { await navigator.share({ files: [new File([cardBlob], 'color-test.png', { type: 'image/png' })], text: SHARE + ' #シミュラボ ' + location.origin + location.pathname }); } catch (_) {} });
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(SHARE + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(SHARE + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- 色のしくみ① 3つの性質 ----------
  const vis = { ctA: true, ctB: true, ctC: true, rFig: true };
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => es.forEach(e => vis[e.target.id] = e.isIntersecting), { rootMargin: '80px' }); Object.keys(vis).forEach(id => io.observe($(id))); }
  const la = { tour: -1, t: 0, key: '', from: null };
  const aCur = () => ({ h: +$('aH').value, s: +$('aS').value / 100, v: +$('aV').value / 100 });
  function drawA(dt) {
    if (la.tour >= 0) { la.t += dt / 2.6; const k = Math.min(1, la.t), w = .5 - .5 * Math.cos(k * Math.PI * 2), f = la.from;
      if (la.tour === 0) $('aH').value = Math.round((f.h + k * 360) % 360); if (la.tour === 1) $('aS').value = Math.round(lerp(f.s, f.s > .5 ? 0 : 1, w) * 100); if (la.tour === 2) $('aV').value = Math.round(lerp(f.v, f.v > .5 ? .08 : 1, w) * 100);
      if (la.t >= 1) { la.t = 0; la.tour++; if (la.tour > 2) { la.tour = -1; $('aTour').textContent = '▶ 1つずつ動かして見る'; } } }
    const cv = $('ctA'), c = aCur(), key = [c.h, c.s, c.v, cv.clientWidth, cv.clientHeight, la.tour].join(); if (!vis.ctA || key === la.key) return; la.key = key;
    const [W, H, x] = fit(cv), rgb = hsv8(c.h, c.s, c.v), vert = W < 520; x.clearRect(0, 0, W, H);
    const rw = vert ? W : W * .42, rh = vert ? H * .52 : H, cx = rw / 2, cy = rh / 2, R = Math.min(rw, rh) * .42, r1 = R * .72, fs = clamp(W * .026, 11, 15);
    for (let a = 0; a < 360; a += 3) { x.beginPath(); x.arc(cx, cy, R, (a - 90 - .4) * D, (a - 90 + 3.4) * D); x.arc(cx, cy, r1, (a - 90 + 3.4) * D, (a - 90 - .4) * D, true); x.closePath(); x.fillStyle = css(hsv(a + 1.5, 1, 1)); x.fill(); }
    x.beginPath(); x.arc(cx, cy, r1 * .8, 0, 7); x.fillStyle = css(rgb); x.fill();
    const am = (c.h - 90) * D, mr = (R + r1) / 2; x.beginPath(); x.arc(cx + Math.cos(am) * mr, cy + Math.sin(am) * mr, (R - r1) * .62, 0, 7); x.fillStyle = css(hsv(c.h, 1, 1)); x.fill(); x.lineWidth = 3; x.strokeStyle = '#fff'; x.stroke();
    const sx = vert ? W * .06 : rw + W * .02, sw = vert ? W * .88 : W * .52, sy = vert ? rh + fs : H * .14, gap = (vert ? H - rh - fs * 1.5 : H * .8) / 3, sh = Math.min(26, gap * .34);
    [['色相（色み）', t => hsv(t * 360, c.s, c.v), c.h / 360, Math.round(c.h) + '°', 0], ['彩度（あざやかさ）', t => hsv(c.h, t, c.v), c.s, Math.round(c.s * 100) + '%', 1], ['明度（明るさ）', t => hsv(c.h, c.s, t), c.v, Math.round(c.v * 100) + '%', 2]].forEach(([nm, fn, p, tx, i]) => {
      const y = sy + i * gap, g = x.createLinearGradient(sx, 0, sx + sw, 0); for (let k = 0; k <= 12; k++) g.addColorStop(k / 12, css(fn(k / 12)));
      x.textBaseline = 'middle'; x.textAlign = 'left'; x.fillStyle = la.tour === i ? '#fde68a' : '#e2e8f0'; x.font = `800 ${fs}px ${F}`; x.fillText(nm, sx, y + fs * .5); x.textAlign = 'right'; x.fillText(tx, sx + sw, y + fs * .5);
      x.fillStyle = g; x.beginPath(); x.roundRect(sx, y + fs * 1.4, sw, sh, sh / 2); x.fill();
      x.beginPath(); x.arc(sx + sh / 2 + (sw - sh) * p, y + fs * 1.4 + sh / 2, sh * .62, 0, 7); x.fillStyle = css(rgb); x.fill(); x.lineWidth = 3; x.strokeStyle = '#fff'; x.stroke(); });
    $('aHV').textContent = Math.round(c.h) + '°'; $('aSV').textContent = Math.round(c.s * 100) + '%'; $('aVV').textContent = Math.round(c.v * 100) + '%';
    const lab = rgb2lab(rgb); $('aOut').innerHTML = `いまの色：色相 ${Math.round(c.h)}°・彩度 ${Math.round(c.s * 100)}%・明度 ${Math.round(c.v * 100)}% → 画面の光は <b>R ${rgb[0]}・G ${rgb[1]}・B ${rgb[2]}</b>（CIELAB では L* ${lab[0].toFixed(0)}・a* ${lab[1].toFixed(0)}・b* ${lab[2].toFixed(0)}）。彩度を0%にすると灰色に、明度を0%にすると黒になります。`;
  }
  ['aH', 'aS', 'aV'].forEach(i => $(i).addEventListener('input', () => { if (la.tour >= 0) { la.tour = -1; $('aTour').textContent = '▶ 1つずつ動かして見る'; } }));
  $('aTour').addEventListener('click', () => { if (la.tour >= 0) { la.tour = -1; $('aTour').textContent = '▶ 1つずつ動かして見る'; return; } la.from = aCur(); la.tour = 0; la.t = 0; $('aTour').textContent = '⏸ とめる'; const o = $('aS'); if (+o.value < 40) { o.value = 75; la.from.s = .75; } const v = $('aV'); if (+v.value < 40) { v.value = 90; la.from.v = .9; } });

  // ---------- 色のしくみ② RGB ----------
  const lb = { rot: 0, to: null, key: '' };
  const PRE = [['白', 255, 255, 255], ['黄（赤＋緑）', 255, 255, 0], ['水色（緑＋青）', 0, 255, 255], ['赤むらさき（赤＋青）', 255, 0, 255], ['だいだい', 255, 140, 0], ['黒', 0, 0, 0]];
  $('bPre').insertAdjacentHTML('beforeend', PRE.map((p, i) => `<button type="button" data-i="${i}">${p[0]}</button>`).join(''));
  $('bPre').addEventListener('click', e => { const b = e.target.closest('button'); if (b) lb.to = PRE[+b.dataset.i].slice(1); });
  ['bR', 'bG', 'bB'].forEach(i => $(i).addEventListener('input', () => { lb.to = null; }));
  function drawB(dt) {
    if (lb.to) { let done = true; ['bR', 'bG', 'bB'].forEach((id, i) => { const cur = +$(id).value, diff = lb.to[i] - cur; if (!diff) return;
      let step = RM ? diff : diff * Math.min(1, dt * 7); if (Math.abs(step) < 1) step = Math.sign(diff); const nx = Math.abs(diff) <= 2 ? lb.to[i] : Math.round(cur + step); $(id).value = nx; if (nx !== lb.to[i]) done = false; }); if (done) lb.to = null; }
    const cv = $('ctB'); if (!vis.ctB) return; if (!RM) lb.rot += dt * .22;
    const r = +$('bR').value, g = +$('bG').value, b = +$('bB').value, key = [r, g, b, cv.clientWidth, cv.clientHeight, RM ? 0 : Math.round(lb.rot * 60)].join(); if (key === lb.key) return; lb.key = key;
    const [W, H, x] = fit(cv), vert = W < 520; x.clearRect(0, 0, W, H); x.fillStyle = '#000'; x.fillRect(0, 0, W, H);
    const rw = vert ? W : W * .5, rh = vert ? H * .56 : H, cx = rw / 2, cy = rh / 2, R = Math.min(rw, rh) * .27, off = R * .62, fs = clamp(W * .026, 11, 15);
    x.globalCompositeOperation = 'lighter';
    [[r, 0, 0, 0], [0, g, 0, 1], [0, 0, b, 2]].forEach(c => { const a = lb.rot + c[3] * 120 * D - 90 * D; x.beginPath(); x.arc(cx + Math.cos(a) * off, cy + Math.sin(a) * off, R, 0, 7); x.fillStyle = css(c); x.fill(); });
    x.globalCompositeOperation = 'source-over';
    x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = '#cbd5e1'; x.font = `700 ${fs}px ${F}`; x.fillText('3つの光が重なったところ', cx, rh - fs * .9);
    // 画面を大きくして見たところ
    const px = vert ? W * .06 : rw + W * .02, pw = vert ? W * .88 : W * .46, py = vert ? rh + fs * 1.6 : H * .2, ph = vert ? H - rh - fs * 4.6 : H * .6, zw = pw * .62, cols = 6, rows = 4, cw = zw / cols, chh = ph / rows;
    x.textAlign = 'left'; x.fillStyle = '#e2e8f0'; x.font = `800 ${fs}px ${F}`; x.fillText('🔍 画面を大きくして見ると', px, py - fs * .9);
    for (let i = 0; i < cols; i++) for (let j = 0; j < rows; j++) [[r, 0, 0], [0, g, 0], [0, 0, b]].forEach((c, k) => { x.fillStyle = css(c); x.fillRect(px + i * cw + k * cw / 3 + cw * .04, py + j * chh + chh * .06, cw / 3 - cw * .08, chh * .88); });
    x.fillStyle = css([r, g, b]); x.beginPath(); x.roundRect(px + zw + pw * .08, py, pw * .3, ph, 10); x.fill(); x.strokeStyle = 'rgba(255,255,255,.35)'; x.lineWidth = 1; x.stroke();
    x.textAlign = 'center'; x.fillStyle = '#cbd5e1'; x.font = `700 ${fs * .9}px ${F}`; x.fillText('はなれて見ると', px + zw + pw * .23, py + ph + fs);
    $('bRV').textContent = r; $('bGV').textContent = g; $('bBV').textContent = b;
    $('bOut').innerHTML = `R ${r}・G ${g}・B ${b} の光をまぜた色です。光は、まぜるほど明るくなります（3つとも 255 で白、3つとも 0 で黒）。画面では、赤・緑・青の小さな光のつぶがならんでいて、はなれて見ると1つの色にまざって見えます。`;
  }

  // ---------- 色のしくみ③ 同時対比 ----------
  const lc = { kind: 'L', bridge: 0, on: false, key: '' };
  function cCols() { const d = +$('cD').value / 100, g = v => [v, v, v], mix = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
    if (lc.kind === 'L') return { sq: g(128), l: g(128 - 112 * d), r: g(128 + 112 * d), txt: '左の四角は明るく、右の四角は暗く見えませんか？（明度対比）' };
    if (lc.kind === 'H') return { sq: hsv8(30, .8, .95), l: mix(g(140), hsv(0, .9, .88), d), r: mix(g(140), hsv(58, .9, .97), d), txt: '左の四角は黄色っぽく、右の四角は赤っぽく見えませんか？（色相対比）' };
    return { sq: hsv8(205, .42, .72), l: mix(g(150), g(150), d), r: mix(g(150), hsv(205, 1, .9), d), txt: '左の四角はあざやかに、右の四角はくすんで見えませんか？（彩度対比）' }; }
  function drawC(dt) {
    lc.bridge = clamp(lc.bridge + (lc.on ? 1 : -1) * dt * (RM ? 99 : 1.6), 0, 1);
    const cv = $('ctC'); if (!vis.ctC) return; const key = [lc.kind, $('cD').value, lc.bridge.toFixed(3), cv.clientWidth, cv.clientHeight].join(); if (key === lc.key) return; lc.key = key;
    const [W, H, x] = fit(cv), c = cCols(), s = Math.min(W * .17, H * .36), y = H / 2 - s / 2, x1 = W * .25 - s / 2, x2 = W * .75 - s / 2;
    x.fillStyle = css(c.l); x.fillRect(0, 0, W / 2, H); x.fillStyle = css(c.r); x.fillRect(W / 2, 0, W / 2 + 1, H);
    x.fillStyle = css(c.sq); x.fillRect(x1, y, s, s); x.fillRect(x2, y, s, s);
    if (lc.bridge > 0) { const e = ease(lc.bridge), bh = s * .5; x.fillRect(x1 + s - 1, H / 2 - bh / 2, (x2 - x1 - s + 2) * e, bh); }
    $('cDV').textContent = $('cD').value + '%';
    $('cOut').innerHTML = `${c.txt} まん中の2つの四角は、どちらも <b>R ${c.sq[0]}・G ${c.sq[1]}・B ${c.sq[2]}</b> の同じ色です。${lc.on ? 'つなげると、同じ色だとわかります。' : '「つなげて、たしかめる」をおすか、まわりの色のちがいを0%にしてみよう。'}`;
    document.querySelectorAll('#cKind button').forEach(b => b.classList.toggle('on', b.dataset.k === lc.kind));
  }
  $('cKind').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { lc.kind = b.dataset.k; lc.on = false; $('cBridge').textContent = '🔗 2つの四角をつなげて、たしかめる'; } });
  $('cBridge').addEventListener('click', () => { lc.on = !lc.on; $('cBridge').textContent = lc.on ? '✂ つないだ帯をはずす' : '🔗 2つの四角をつなげて、たしかめる'; });

  // ---------- 色のしくみ④ 夜間モードと明るさ ----------
  const ENV = [['青の強さだけがちがう2色', [140, 150, 150], [140, 150, 168]], ['赤の強さだけがちがう2色', [150, 140, 140], [168, 140, 140]]];
  function envT(c, n, k) { return c.map((v, i) => Math.round(clamp(l2s(s2l(v) * k * lerp(1, K.night[i], n)), 0, 255))); }
  function drawD() {
    const n = +$('dN').value / 100, k = +$('dK').value / 100; $('dNV').textContent = Math.round(n * 100) + '%'; $('dKV').textContent = Math.round(k * 100) + '%';
    $('ctEnv').innerHTML = ENV.map(([nm, a, b]) => { const a2 = envT(a, n, k), b2 = envT(b, n, k), d0 = de00(rgb2lab(a), rgb2lab(b)), d1 = de00(rgb2lab(a2), rgb2lab(b2));
      return `<div><h4>${nm}</h4><small>もとの画面：ΔE00 ＝ <b>${d0.toFixed(1)}</b></small><div class="pr"><i style="background:${css(a)}"></i><i style="background:${css(b)}"></i></div><small>いまの設定：ΔE00 ＝ <b>${d1.toFixed(1)}</b>（もとの ${Math.round(d1 / d0 * 100)}%）</small><div class="pr"><i style="background:${css(a2)}"></i><i style="background:${css(b2)}"></i></div></div>`; }).join('');
  }
  ['dN', 'dK'].forEach(i => $(i).addEventListener('input', drawD));
  const envDE = (n, k) => ENV.map(([nm, a, b]) => de00(rgb2lab(envT(a, n, k)), rgb2lab(envT(b, n, k))));

  // ---------- 毎フレーム ----------
  let last = performance.now();
  function tick(dt, now) {
    if (st.playing && st.mode === 'time') { const rem = Math.max(0, (st.tEnd - now) / 1000); $('ctBarI').style.transform = `scaleX(${rem / K.time})`; $('ctBar').classList.toggle('warn', rem < 10); $('hudB').textContent = Math.ceil(rem) + '秒'; if (rem <= 0) endGame(); }
    else if (st.mode === 'match') $('ctBarI').style.transform = `scaleX(${(mt.log.length) / K.matchRounds})`;
    else if (st.mode === 'sort') $('ctBarI').style.transform = `scaleX(${(so.log.length) / K.sort.length})`;
    drawFx(dt);
    if (st.res) { const cv = $('rFig'); if (fig.t < 1) { fig.t = Math.min(1, fig.t + dt / .9); $('rBig').textContent = Math.round(fig.big * ease(fig.t)); }
      const key = [fig.t, cv.clientWidth, cv.clientHeight].join(); if (key !== fig.key && cv.clientWidth) { fig.key = key; const [W, H, x] = fit(cv); x.clearRect(0, 0, W, H); drawFig(x, W * .02, H * .03, W * .96, H * .94, st.res, fig.t); } }
    drawA(dt); drawB(dt); drawC(dt);
  }
  function loop(now) { const dt = Math.min(.05, Math.max(0, (now - last) / 1000)); last = now; tick(dt, now); requestAnimationFrame(loop); }

  // ---------- はじめる ----------
  snd(); setMode('classic'); drawD(); tick(.016, performance.now()); requestAnimationFrame(loop);
  window.__t = {
    start(mode, opt) { endGame.quiet = true; start(mode, opt); return this.s; },
    // answer(true)＝正解のタイル、answer(false)＝まちがいのタイルを、待ち時間なしで押す
    answer(ok) { const n = gridN(st.level); return answer(ok ? st.oddIdx : (st.oddIdx + 1) % (n * n), true); },
    tap(i) { return answer(i, false); },
    level() { return st.level; },
    deltaE(a, b) { return de00(rgb2lab(a), rgb2lab(b)); },
    deltaE76(a, b) { return de76(rgb2lab(a), rgb2lab(b)); },
    deltaELab(p, q) { return de00(p, q); },
    lab(rgb) { return rgb2lab(rgb); }, rgb(lab) { return lab2rgb8(lab); }, hsv: hsv8,
    target: targetDE, grid: gridN, makeQ,
    tiles() { const m = {}; [...board.children].forEach(b => { const c = getComputedStyle(b).backgroundColor; m[c] = (m[c] || 0) + 1; }); return { total: board.children.length, colors: m, oddIdx: st.oddIdx }; },
    finish() { endGame.quiet = true; endGame(); return this.s; },
    // match()＝お手本どおりに合わせて決定、match(h,s,v)＝その値で決定（s・v は 0〜1）。次の問題まで進む
    match(h, s, v) { if (st.mode !== 'match' || !st.playing) return null; const t = mt.target; $('mtH').value = h == null ? t.h : h; $('mtS').value = Math.round((s == null ? t.s : s) * 100); $('mtV').value = Math.round((v == null ? t.v : v) * 100); mtDraw(); endGame.quiet = true; mtDecide(true); return mt.log[mt.log.length - 1]; },
    // sort(true)＝正しく並べて答え合わせ、sort(false)＝そのまま答え合わせ。次の問題まで進む
    sort(ok) { if (st.mode !== 'sort' || !st.playing) return null; if (ok) { so.order = so.order.map((_, i) => i); soPlace(); } endGame.quiet = true; soCheck(true); return so.log[so.log.length - 1]; },
    sortTap(slot) { soTap(slot); return so.order.slice(); },
    env: envDE, setMode, makeSort: soMake,
    get s() { return { mode: st.mode, playing: st.playing, level: st.level, lives: st.lives, combo: st.combo, maxCombo: st.maxCombo, score: st.score, grid: gridN(st.level), q: st.q, oddIdx: st.oddIdx, log: st.log.slice(), remain: st.mode === 'time' && st.playing ? (st.tEnd - performance.now()) / 1000 : null,
      match: { round: mt.round, total: mt.total, target: mt.target, log: mt.log.slice() }, sort: { round: so.round, total: so.total, order: so.order.slice(), de: so.de, min: so.min, n: so.n, log: so.log.slice() },
      best: JSON.parse(JSON.stringify(store.best)), sound: store.sound, result: st.res, share: SHARE, resultShown: !$('ctResult').hidden, overlay: !over.hidden }; },
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


def build():
    url = f"{BASE}/sims/{SLUG}/"
    ld_app = {"@context": "https://schema.org", "@type": "WebApplication", "name": NAME, "url": url, "description": DESC,
              "applicationCategory": "GameApplication", "operatingSystem": "Any", "inLanguage": "ja", "isAccessibleForFree": True,
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"},
              "publisher": {"@type": "Organization", "name": "シミュラボ", "url": BASE + "/"}}
    ld_bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "ホーム", "item": BASE + "/"}, {"@type": "ListItem", "position": 2, "name": NAME, "item": url}]}
    ld_faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
    for s, _, _ in REL:
        assert os.path.isfile(os.path.join(ROOT, "sims", s, "index.html")), "関連シミュが見つかりません: " + s
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{esc(a)}</dd>" for q, a in FAQ)
    refs = "".join(f"<li>{r}</li>" for r in REFS)
    k = {"de0": DE0, "deR": DER, "deMin": DEMIN, "grid": GRID, "time": TIME, "timeDown": TIME_DOWN, "matchRounds": MATCH_ROUNDS, "matchK": MATCH_K,
         "sort": SORT, "narrow": NARROW, "narrowMax": NARROW_MAX, "jnd76": JND76, "night": NIGHT, "sect": [list(s) for s in SECT]}
    js = JS.replace("__K__", json.dumps(k, ensure_ascii=False))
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
<meta property="og:title" content="{esc(OG_T)}">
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
    <p class="ct-note" style="font-weight:400">{esc(NOTE)}</p>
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
    <div style="margin-top:12px;"><a href="../../board/" style="font-size:13px;font-weight:800;">📋 みんなのリクエストと進み具合を見る →</a></div>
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
    msg = [f"wrote {out}",
           f"  CIEDE2000 の検算: Sharma ほか (2005) の34組すべて一致（最大のずれ {WORST:.7f}）",
           f"  sRGB 赤(255,0,0) → L*a*b* = {LAB_RED[0]:.4f}, {LAB_RED[1]:.4f}, {LAB_RED[2]:.4f}",
           f"  灰色(128)から1段階: 赤 {STEP1['赤']:.3f} / 緑 {STEP1['緑']:.3f} / 青 {STEP1['青']:.3f}（ΔE00）",
           "  レベル→ねらいの色差: " + "  ".join(f"L{lv}={target_de(lv):.2f}({grid_n(lv)}x{grid_n(lv)})" for lv in (1, 3, 6, 10, 15, 20, 25, FLOOR_LV)),
           f"  下限 {DEMIN} になるレベル: {FLOOR_LV}"]
    sys.stdout.buffer.write(("\n".join(msg) + "\n").encode("utf-8"))
