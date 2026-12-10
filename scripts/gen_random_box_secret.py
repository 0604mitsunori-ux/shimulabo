# -*- coding: utf-8 -*-
"""ランダムボックスのシークレット確率シミュレーター（2026-12-10・リクエスト「ランダムボックスでシークレットが出る確率」）
   sims/random-box-secret/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_random_box_secret.py
   ① たなの箱を1個ずつ開ける（箱がゆれて開く→フィギュアが出る→図鑑がうまる。シークレットは特別な演出）
   ② n個開けてシークレットが少なくとも1つ出る確率 1−(1−p)^n の曲線（50%・90%・99%の個数）
   ③ 1,000人が同時に挑戦したら何個目で出たか（幾何分布・点が落ちてくるヒストグラム）
   ④ 全種類コンプリートまでの個数（クーポンコレクター問題）・ばら買いとボックス買い・友だちと交換
   フィギュアの絵はこのページ独自のもの。確率・値段・個数はすべて「設定（めやす）」。"""
import html as H, io, json, math, os, random, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "random-box-secret"
NAME = "ランダムボックスのシークレット確率シミュレーター"
CAT = "あそぶ・実験"
TITLE = "ランダムボックスのシークレット確率シミュレーター｜何個開ければ出る？全種類コンプリートは何個？｜シミュラボ"
DESC = ("中身が見えない箱（ランダムボックス・ブラインドボックス）を1個ずつ開けて、シークレットが出る確率をたしかめるシミュレーター。"
        "1/144のシークレットは144個開けても約63%。何個で50%・90%・99%になるか、全種類コンプリートまで平均何個か、"
        "ばら買いとボックス買いのちがい、友だちと交換したときの変化まで、アニメーションとグラフでわかります。")
OG_T = "ランダムボックスの\nシークレットは何個で出る？"
OG_D = "1/144のシークレットは、144個開けても約63%。箱を1個ずつ開けて、出る確率とコンプリートまでの個数をたしかめよう。"
H1 = "ランダムボックスでシークレットが出る確率"
LEAD = ("中身が見えない箱を、1個ずつ開けてみましょう。シークレットは何個目で出るでしょうか。"
        "開けた数・使ったお金・だぶりの数を数えながら、確率のグラフと見くらべられます。")
NOTE = ("💌 このシミュレーターは、「ランダムボックスでシークレットが出る確率」というリクエストにこたえて作りました。"
        "出てくるフィギュアは、このページだけのオリジナルの絵です。確率・値段・1ボックスの個数は、商品ごとにちがいます。"
        "ここでは自分で変えられる「設定（めやす）」として計算しています。")

# ---------- フィギュアの定義（このページ独自の絵。JS と同じ表） ----------
KINDS = [
    dict(n="ねこ", c="#fbbf24", ear="cat", whisk=1),
    dict(n="うさぎ", c="#fbcfe8", ear="rabbit"),
    dict(n="くま", c="#b45309", ear="round", belly="#fde68a", nose=1),
    dict(n="かえる", c="#4ade80", ear="eyes", wide=1),
    dict(n="ひよこ", c="#fde047", beak=1, top="tuft"),
    dict(n="りんご", c="#ef4444", top="leaf"),
    dict(n="パンダ", c="#f8fafc", ear="round", earC="#1f2937", patch=1, nose=1),
    dict(n="おにぎり", c="#f8fafc", shape="tri", nori=1, fy=-2),
    dict(n="いぬ", c="#e7c9a0", ear="flop", earC="#92400e", spot=1, nose=1),
    dict(n="ペンギン", c="#334155", belly="#f8fafc", bellyBig=1, beak=1),
    dict(n="プリン", c="#fcd34d", shape="pud", fy=10),
    dict(n="きのこ", c="#fef3c7", shape="mush", fy=16),
    dict(n="いちご", c="#fb7185", top="calyx", seeds=1),
    dict(n="とら", c="#fb923c", ear="cat", stripes=1, whisk=1),
    dict(n="ぶた", c="#f9a8d4", ear="cat", earC="#ec4899", snout=1),
    dict(n="くり", c="#92400e", shape="kuri", band="#d6a36c", fy=6),
]
SECRET_NAME = "にじいろスター"
MAXK = len(KINDS)

PRESETS = [  # id, ボタン名, 種類, 分母, ボックス個数, アソート, 入れかわり
    ("a", "12種・1/144・ばら買い", 12, 144, 12, False, True),
    ("b", "6種・1/72・ばら買い", 6, 72, 6, False, True),
    ("c", "8種・1/96・ばら買い", 8, 96, 8, False, True),
    ("d", "12種・12個入りアソート・1/144", 12, 144, 12, True, True),
    ("e", "6種・8個入りアソート・1/96", 6, 96, 8, True, False),
]
PRICE0 = 990  # 1個の値段の初期値（設定。実際の商品の値段ではない）


# ---------- 計算（JS と同じ式。ここで検算する） ----------
def p_none(p, n, B=None):
    """最初の n 個にシークレットが1つもない確率。B を入れるとアソート（1ボックスB個に、B×p の確率で1個だけ入る）。"""
    if B is None: return (1 - p) ** n
    q = min(1.0, B * p); b, r = divmod(n, B)
    return (1 - q) ** b * (1 - q * r / B)


def p_at_least(p, n, B=None): return 1 - p_none(p, n, B)


def n_for(p, target, B=None):
    n = 0
    while p_at_least(p, n, B) < target: n += 1
    return n


def harmonic(K): return sum(1 / i for i in range(1, K + 1))


def loose_expect(K, p):
    """ばら買い（毎回独立）。戻り値＝(ノーマルだけの世界 K×H_K, ノーマル全種まで（シークレットが出た分も数える）, シークレットもふくめて全部)"""
    r = (1 - p) / K
    E = [[0.0, 0.0] for _ in range(K + 1)]
    for m in range(K, -1, -1):
        for s in (1, 0):
            if m == K and s == 1: continue
            q = (K - m) * r + (0 if s else p)
            v = 1 / q
            if m < K: v += (K - m) * r / q * E[m + 1][s]
            if not s: v += p / q * E[m][1]
            E[m][s] = v
    return K * harmonic(K), K * harmonic(K) / (1 - p), E[0][0]


def loose_all_integral(K, p):
    """検算用：不等確率のクーポンコレクター問題の積分の式 E = ∫(1 − Π(1 − e^(−p_i t)))dt（シンプソン則）"""
    r = (1 - p) / K
    f = lambda t: 1 - (1 - math.exp(-r * t)) ** K * (1 - math.exp(-p * t))
    T, n = 70 / p, 200000
    h = T / n
    s = f(0) + f(T) + sum((4 if i % 2 else 2) * f(i * h) for i in range(1, n))
    return s * h / 3


def dixie(K, N):
    """K種を等確率で引いて、N人ぶん（どの種類もN個以上）そろうまでの合計個数の平均。E = K∫(1 − (1 − S_N(t)e^(−t))^K)dt"""
    def f(t):
        s, term = 0.0, 1.0
        for k in range(N):
            s += term; term *= t / (k + 1)
        return 1 - (1 - s * math.exp(-t)) ** K
    T, n = 90.0, 18000
    h = T / n
    s = f(0) + f(T) + sum((4 if i % 2 else 2) * f(i * h) for i in range(1, n))
    return K * s * h / 3


def make_box(rnd, K, B, p, assort, replace):
    if not assort: return [K if rnd.random() < p else rnd.randrange(K) for _ in range(B)]
    al = list(range(K)); rnd.shuffle(al)
    base = min(K, B)
    items = al[:base] + [rnd.randrange(K) for _ in range(B - base)]
    if rnd.random() < min(1.0, B * p):
        idx = rnd.randrange(B) if (replace or B <= K) else base + rnd.randrange(B - base)
        items[idx] = K
    rnd.shuffle(items)
    return items


def simulate(trials, K, B, p, assort, replace, seed):
    rnd = random.Random(seed); tS, tN, tA = [], [], []
    for _ in range(trials):
        got = [0] * (K + 1); ng = 0; n = 0; s = nn = a = 0; box = []; bi = 0
        while not a:
            if bi >= len(box): box = make_box(rnd, K, B, p, assort, replace); bi = 0
            it = box[bi]; bi += 1; n += 1
            if not got[it]:
                got[it] = 1
                if it == K: s = n
                else:
                    ng += 1
                    if ng == K: nn = n
                if s and ng == K: a = n
        tS.append(s); tN.append(nn); tA.append(a)
    mean = lambda x: sum(x) / len(x)
    med = lambda x: sorted(x)[len(x) // 2]
    return dict(meanS=mean(tS), medS=med(tS), meanN=mean(tN), meanA=mean(tA), medA=med(tA))


# 式の検算（生成のたびに確かめる）
assert abs(harmonic(6) * 6 - 14.7) < 1e-9 and abs(harmonic(12) * 12 - 86021 / 2310) < 1e-9
assert n_for(1 / 144, .5) == 100 and n_for(1 / 144, .9) == 331 and n_for(1 / 144, .99) == 661
assert abs(p_at_least(1 / 144, 144) - 0.63340) < 5e-5
assert abs(p_at_least(1 / 144, 144, 12) - (1 - (11 / 12) ** 12)) < 1e-12
assert abs(dixie(12, 1) - 12 * harmonic(12)) < 1e-6 and abs(dixie(2, 1) - 3) < 1e-6
assert abs(loose_expect(1, .5)[2] - 3) < 1e-9  # 2種が半々なら平均3個


def nf(v): return f"{v:,}"
def f1(x): return f"{x:.1f}"
def pc(x): return f"{x * 100:.1f}"


DENS = (72, 96, 144)
PAIR = ((6, 72), (8, 96), (12, 144))


def tbl(head, rows):
    return ('<div class="tbl-scroll"><table><thead><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table></div>")


def table_p():
    rows = []
    for d in DENS:
        p = 1 / d
        rows.append((f"<b>1/{d}</b>", f"{pc(p_at_least(p, d))}%", f"{n_for(p, .5)}個", f"{n_for(p, .9)}個", f"{n_for(p, .99)}個", f"{d}個"))
    return tbl(("シークレットの確率（設定）", "分母と同じ数だけ開けたとき", "50%をこえる個数", "90%をこえる個数", "99%をこえる個数", "出るまでの平均"), rows)


def table_n():
    p = 1 / 144
    rows = [(f"<b>{n}個</b>", f"{pc(p_at_least(p, n))}%", f"{pc(p_none(p, n))}%") for n in (1, 12, 24, 72, 100, 144, 288, 331, 432, 661)]
    return tbl(("開けた数", "1つでも出る確率", "1つも出ない確率"), rows)


def table_cc():
    rows = []
    for K, d in PAIR:
        a, b, c = loose_expect(K, 1 / d)
        rows.append((f"<b>{K}種</b>", f"約{f1(a)}個", f"{K}個", f"1/{d}", f"約{f1(c)}個"))
    return tbl(("ノーマルの種類", "ノーマル全種まで（平均）", "さいごの1種だけで（平均）", "シークレットの確率（設定）", "シークレットもふくめて全部（平均）"), rows)


def table_friends():
    rows = []
    for N in (1, 2, 3, 4, 6):
        tot = dixie(12, N)
        rows.append((f"<b>{N}人</b>", f"約{f1(tot)}個", f"約{f1(tot / N)}個"))
    return tbl(("人数", "全員ぶんそろうまでの合計", "1人あたり"), rows)


L12 = loose_expect(12, 1 / 144)
L6 = loose_expect(6, 1 / 72)
P144 = pc(p_at_least(1 / 144, 144))
P144B = pc(p_at_least(1 / 144, 144, 12))
D12_3 = dixie(12, 3) / 3

FAQ = [
    ("ランダムボックスでシークレットが出る確率は、どのくらいですか？",
     "商品ごとにちがいます。確率は、商品のページやパッケージに書かれていることがあるので、買う前にたしかめてください。"
     f"このシミュレーターでは、1/72・1/96・1/144 などを「設定（めやす）」として自分でえらべます。たとえば 1/144 の設定で1個だけ開けたとき、シークレットが出る確率は約{1 / 144 * 100:.2f}%です。"),
    ("1/144のシークレットは、144個開ければかならず出ますか？",
     f"かならずではありません。1個ごとにべつべつに決まる（ばら買い）とすると、144個開けて1つでも出る確率は約{P144}%です。"
     f"のこりの約{pc(p_none(1 / 144, 144))}%の人は、144個開けても出ません。50%をこえるのは{n_for(1 / 144, .5)}個、90%は{n_for(1 / 144, .9)}個、99%は{n_for(1 / 144, .99)}個です。"),
    ("ずっと出ていないので、そろそろ出ますか？",
     "ばら買いのように1個ごとにべつべつに決まるときは、前に出なかったことは次の1個に関係しません。100個はずれたあとでも、次の1個で出る確率は同じです。"
     "ただし、1つのボックスの中身があらかじめ決まっていて、その中にシークレットが入っているとわかっているなら、開けるほど残りの箱に入っている確率は上がります。"),
    ("全種類コンプリートするには、何個くらい必要ですか？",
     f"どの種類も同じ確率で出るとき、平均は「種類の数 ×（1 + 1/2 + 1/3 + … + 1/種類の数）」個です。6種なら約{f1(L6[0])}個、12種なら約{f1(L12[0])}個です。"
     f"1/144のシークレットもふくめて全部そろえるには、ばら買いで平均 約{f1(L12[2])}個かかります。"),
    ("ばら買いとボックス買いは、どちらがそろえやすいですか？",
     "「1ボックスにノーマルが重複なしで全種入る」と書かれた商品なら、ボックス買いは1ボックスでノーマルがそろいます（シークレットがノーマル1つと入れかわる方式のときは、そのボックスだけ1種足りなくなります）。"
     f"ばら買いは、12種で平均 約{f1(L12[0])}個かかり、だぶりも出ます。ただしボックス買いは、一度にはらうお金が大きくなります。買う前に上限を決めましょう。"),
    ("だぶりを友だちと交換すると、どのくらい早くそろいますか？",
     f"12種をばら買いするとき、1人だと平均 約{f1(L12[0])}個ですが、3人でだぶりを自由に交換できると、1人あたり 約{f1(D12_3)}個になります。"
     "人数がふえるほど、自分のだぶりがだれかの「ほしい」になるので、1人あたりの個数は少なくなります。"),
    ("「運がいい方から何%」は、どうやって出していますか？",
     "シークレットが初めて出た個数を使います。「その個数までに1つでも出る確率」が、そのまま「同じ個数までに出す人のわりあい」になります。"
     f"たとえば 1/144 の設定で20個目に出たら、そこまでに出す人は約{pc(p_at_least(1 / 144, 20))}%なので、「運がいい方から約{pc(p_at_least(1 / 144, 20))}%」と表示します。"),
]
REL = [("kakuritsu-keisan", "🎲", "確率計算機（1回以上当たる確率）"), ("gacha", "🎰", "ガチャ天井シミュレーター"),
       ("gacha-cost", "💸", "ソシャゲ課金 生涯コスト計算"), ("takarakuji", "🎫", "宝くじ買い続けたらシミュレーター"),
       ("zenkoku-yuushou", "🏆", "全国大会で優勝するには何勝？"), ("montecarlo-pi", "🎯", "モンテカルロ法で円周率")]

QUIZ = [
    ("問1　シークレットが 1/144 のとき、1個開けて「出ない」確率は？",
     f"<b>143/144（約{143 / 144 * 100:.1f}%）</b>。「出る」と「出ない」を足すと1（100%）になります。"),
    ("問2　1/144 を144個開けたとき、1つでも出る確率にいちばん近いのは？　ア 約50%　イ 約63%　ウ 100%",
     f"<b>イ（約{P144}%）</b>。「1つも出ない確率」は 143/144 を144回かけた数で、約{pc(p_none(1 / 144, 144))}%。これを100%から引きます。"),
    ("問3　100個開けて、まだシークレットが出ていません。ばら買いのとき、次の1個で出る確率は？",
     "<b>1/144 のまま</b>。1個ごとにべつべつに決まるので、前の結果は次に関係しません。これを「独立」といいます。"),
    ("問4　ノーマル6種を、ばら買いで全種類そろえるまでの平均は約何個？",
     f"<b>約{f1(L6[0])}個</b>。6 ×（1 + 1/2 + 1/3 + 1/4 + 1/5 + 1/6）＝ 6 × 2.45 ＝ 14.7。さいごの1種だけで、平均6個かかります。"),
    ("問5　1/144 のシークレットを、90%の人が出せるのは何個開けたとき？　ア 144個　イ 約230個　ウ 約330個",
     f"<b>ウ（{n_for(1 / 144, .9)}個）</b>。144個の2倍をこえます。1個{nf(PRICE0)}円の設定なら、{nf(n_for(1 / 144, .9) * PRICE0)}円です。"),
]

ARTICLE = f"""
<h2>このシミュレーターでわかること</h2>
<ul>
<li><b>箱を開ける体験</b>：たなの箱をタップすると、箱がゆれて開き、フィギュアが出ます。図鑑がうまっていき、開けた数・使ったお金・だぶりの数が数えられます。</li>
<li><b>シークレットが出る確率</b>：n個開けたとき、シークレットが1つでも出る確率をグラフで見られます。50%・90%・99%になる個数もわかります。</li>
<li><b>1,000人で挑戦</b>：1,000人が同時に開けはじめたら、それぞれ何個目で出るか。点が落ちてきて、山の形（分布）ができます。</li>
<li><b>コンプリートまでの個数</b>：全種類そろえるまでの平均の個数と、ばら買い・ボックス買い・友だちと交換したときのちがいがわかります。</li>
</ul>
<p>このページの確率・値段・1ボックスの個数は、すべて自分で変えられる「設定（めやす）」です。実際の商品の数字ではありません。フィギュアの絵と名前も、このページだけのものです。</p>

<h2>「1/144」は「144個で必ず出る」ではない</h2>
<p>シークレットの確率が 1/144 のとき、「144個開ければ1つ出る」と思いがちです。でも、そうではありません。</p>
<p>1個開けて出ない確率は 143/144 です。2個とも出ない確率は 143/144 × 143/144。同じように、n個とも出ない確率は 143/144 をn回かけた数です。</p>
<p>だから、<b>n個開けて1つでも出る確率 ＝ 1 −（1 − p）<sup>n</sup></b>（pは1個で出る確率）です。144個なら約{P144}%。のこりの約{pc(p_none(1 / 144, 144))}%の人は、144個開けても出ません。</p>
{table_n()}
<p>分母の数（72・96・144）が大きくなっても、「分母と同じ数だけ開けたとき」の確率は、どれも約63%になります。</p>
{table_p()}

<h2>前に出なかったから、次は出やすい？</h2>
<p>ばら買いのように、1個ごとにべつべつに決まるとき、前の結果は次に関係しません。100個はずれたあとの1個も、さいしょの1個も、出る確率は同じ 1/144 です。これを<b>「独立」</b>といいます。</p>
<p>「これだけ出なかったから、そろそろ出るはず」と考えて買いつづけてしまうことがあります。でも、箱は前の結果をおぼえていません。</p>
<p>ただし、くじ引きの箱のように「中身が決まっていて、引いた分だけへっていく」ときは話がちがいます。1つのボックスにシークレットが入っているとわかっているなら、開けるほど、残りの箱に入っている確率は上がります。このページの「アソート」の設定は、こちらの考え方です。</p>

<h2>シークレットが出るまでの個数の分布</h2>
<p>「何個目で初めて出るか」は、人によって大きくちがいます。1個目で出る人もいれば、500個開けても出ない人もいます。</p>
<p>ばら買いのとき、ちょうどn個目で初めて出る確率は（1 − p）<sup>n−1</sup> × p です。この分布を、数学では「幾何分布」とよびます。</p>
<ul>
<li><b>平均</b>は 1/p 個。1/144 なら144個です。</li>
<li><b>まん中の人（中央値）</b>は、1/144 なら{n_for(1 / 144, .5)}個目。半分の人は、ここまでに出ます。</li>
<li>平均（144個）より中央値（{n_for(1 / 144, .5)}個）のほうが小さいのは、とてもおそい人が少しだけいて、平均を引き上げるからです。</li>
</ul>
<p>「④ 1,000人が同時に挑戦したら」のグラフで、左が高く、右に長くのびる形をたしかめられます。</p>

<h2>全種類コンプリートまでは何個？（クーポンコレクター問題）</h2>
<p>「全種類そろえるまでに、平均で何個必要か」という問題は、数学で「クーポンコレクター問題」とよばれています。</p>
<p>どの種類も同じ確率で出るとき、平均は <b>種類の数 ×（1 + 1/2 + 1/3 + … + 1/種類の数）</b> 個です。</p>
<p>6種で考えてみましょう。1種目は、何が出ても新しいので1個。2種目は、6種のうち5種が新しいので、平均 6/5 個。3種目は 6/4 個…とつづき、さいごの1種は 6/1 ＝ 6個かかります。全部足すと 6/6 + 6/5 + 6/4 + 6/3 + 6/2 + 6/1 ＝ {f1(L6[0])}個です。</p>
{table_cc()}
<p>のこりが少なくなるほど、新しい種類が出にくくなります。「あと1種なのに出ない」のは、運が悪いのではなく、計算どおりです。</p>
<p>シークレットをふくめると、出る確率が種類によってちがうので、上の式は使えません。このページでは「いま何種類持っているか」で場合を分けて、平均を計算しています（ばら買いのとき）。アソートのときは、コンピューターで2万回ためした平均を出しています。</p>

<h2>ばら買いとボックス買いのちがい</h2>
<ul>
<li><b>ばら買い</b>：1個ずつ、べつべつに買います。中身は1個ごとに決まるので、だぶりが出ます。12種なら、全種類そろうまで平均 約{f1(L12[0])}個です。</li>
<li><b>ボックス買い（アソート）</b>：「1ボックスにノーマルが重複なしで全種入る」と書かれた商品なら、1ボックスでノーマルがそろいます。</li>
<li>シークレットが「ノーマル1つと入れかわる」方式だと、シークレット入りのボックスは、ノーマルが1種足りなくなります。</li>
<li>アソートでシークレットが出る確率は、このページでは「1ボックスに入っている確率 ＝ 1ボックスの個数 × p」としています。12個入りで 1/144 なら、12ボックスに1つのわりあいです。144個（12ボックス）開けて1つでも出る確率は約{P144B}%で、ばら買い（約{P144}%）とほぼ同じです。</li>
</ul>
<p>アソートかどうか、シークレットがどう入るかは、商品ごとにちがいます。買う前に、商品のページやパッケージの説明を読みましょう。</p>

<h2>だぶりを友だちと交換すると</h2>
<p>ばら買いで出ただぶりも、友だちにとっては「まだ持っていない1個」かもしれません。</p>
<p>12種をばら買いして、だぶりを自由に交換できるとします。全員が全種類そろうまでの平均は、次のようになります（ノーマルだけで計算）。</p>
{table_friends()}
<p>人数がふえるほど、1人あたりの個数は少なくなります。「⑤」で人数を変えてためせます。</p>

<h2>学校の勉強とのつながり</h2>
<ul>
<li><b>小学6年「場合の数」「データの調べ方」</b>：起こりうる場合を順序よく数えること。平均値・中央値などの代表値や、ドットプロット・柱状グラフ（ヒストグラム）。</li>
<li><b>中学1年「データの活用」</b>：ヒストグラムと相対度数。たくさんためした結果から確率をもとめる考え方。「1,000人で挑戦」は、これをコンピューターでやっています。</li>
<li><b>中学2年「確率」</b>：場合の数をもとにして確率を計算すること。「少なくとも1つ出る確率 ＝ 1 − 1つも出ない確率」は、中学2年でよく使う考え方です。</li>
</ul>

<h2>おこづかいと、じょうずにつきあう</h2>
<p>何が出るかわからないのは、わくわくします。でも「出るまで買う」と決めると、いくらかかるかは、だれにもわかりません。</p>
<ul>
<li>買う前に、<b>使ってよい上限（個数か金額）</b>を決めておきましょう。</li>
<li>上限まで買って出なくても、それは運が悪いのではなく、計算どおりによくあることです。</li>
<li>ほしい種類が決まっているなら、友だちと交換するのもよい方法です。</li>
</ul>

<h2>たしかめクイズ</h2>
<div class="rb-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>シークレットの確率（1/72・1/96・1/144 など）、1個の値段（初期値 {nf(PRICE0)}円）、1ボックスの個数は、すべて「設定（めやす）」です。実際の商品の数字ではありません。本当の確率は商品ごとにちがい、書かれていないこともあります。</li>
<li>ばら買いでは、ノーマルはどの種類も同じ確率で出るとしています。本当は、種類によって出やすさがちがう商品もあります。</li>
<li>アソートでは「1ボックスに、ノーマルが1つずつ入る。シークレットは 1ボックスの個数 × p の確率で、1ボックスに1個だけ入る」としています。本当の入り方は、商品や出荷のまとまりごとにちがいます。</li>
<li>シークレットは1種類だけとしています。シークレットが何種類もある商品は計算していません。</li>
<li>友だちとの交換は、「だれとでも、何個でも、自由に交換できる」「全員がばら買いをする」「ノーマルだけ」として計算しています。</li>
<li>お金は「1個の値段 × 開けた数」です。送料やポイントは入れていません。</li>
<li>乱数（コンピューターのサイコロ）を使っているので、開けるたびに結果は変わります。</li>
</ul>
"""

REFS = [
    "POP MART 公式オンラインストア（アメリカ）「Shopping Policies」の Blind Box の項 https://www.popmart.com/us/help/shopping-policies "
    "（ブラインドボックスは中身をえらべないこと、シークレットは確率で入ること、確率はシリーズごとにちがい商品ページやパッケージに書かれること、シークレットが出ることは約束されないこと。2026年12月10日に確認。"
    "このページの 1/72・1/96・1/144 は、この資料の数字ではなく、自分で変えられる設定です）",
    "POP MART 公式オンラインストア（アメリカ）の商品ページの例 https://www.popmart.com/us/products/739/hirono-the-other-one-series "
    "（「1セットは、重複しない12個のブラインドボックス」「シークレットを引く確率はセットごとにちがう」という説明がある例。2026年12月10日に確認。"
    "「1ボックスにノーマルが重複なしで全種入る（アソート）」という設定の参考にしました）",
    "ウィキペディア日本語版「クーポンコレクター問題」 https://ja.wikipedia.org/wiki/クーポンコレクター問題 "
    f"（全種類そろうまでの平均が n ×（1 + 1/2 + … + 1/n）になること。出る確率が種類でちがうときの積分の式。このページの数字は、この式と自分の計算・シミュレーションが合うことを確かめました。12種で約{f1(L12[0])}個）",
    "文部科学省「小学校学習指導要領（平成29年告示）解説」 https://www.mext.go.jp/a_menu/shotou/new-cs/1387014.htm "
    "（算数編：6年の「起こり得る場合」「データの考察」）",
    "文部科学省「中学校学習指導要領（平成29年告示）解説」 https://www.mext.go.jp/a_menu/shotou/new-cs/1387016.htm "
    "（数学編：1年・2年の「データの活用」。多数回の試行によって得られる確率、場合の数を基にして得られる確率）",
    "「シークレットは 1/72・1/144 などの確率」という書き方は、販売店の商品説明などで見かけますが、メーカーの公式ページでその数字を確認することはできませんでした。"
    "そのため、このページでは実際の商品の数字としてはあつかわず、「設定（めやす）」としています。",
]

STAGE = r"""
<style>
.panel h2.rb-h{margin:28px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.rb-h:first-of-type{margin-top:4px}
#rbStage{position:relative;border-radius:14px;overflow:hidden;background:#1e1b4b;border:1px solid #312e81}
#rbMain{display:block;width:100%;aspect-ratio:16/11;touch-action:manipulation;cursor:pointer}
.rb-toast{position:absolute;left:50%;top:10px;transform:translate(-50%,-8px) scale(.94);opacity:0;transition:opacity .3s,transform .4s cubic-bezier(.2,1.4,.4,1);background:rgba(255,251,235,.97);color:#78350f;font-weight:800;padding:8px 16px;border-radius:999px;pointer-events:none;font-size:14px;max-width:94%;text-align:center;box-shadow:0 8px 24px rgba(0,0,0,.35)}
.rb-toast.show{opacity:1;transform:translate(-50%,0) scale(1)}
.rb-ctrl{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 4px}
.rb-ctrl .btn{width:auto;padding:10px 14px;min-height:44px}
.rb-ctrl .btn[disabled]{opacity:.45;cursor:default}
.rb-cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:12px}
.rb-cards div{background:#eff6ff;border-radius:12px;padding:9px 8px;text-align:center;min-width:0}
.rb-cards span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700;line-height:1.4}
.rb-cards b{display:block;font-size:22px;color:#1e3a8a;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.rb-cards small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.rb-cards div.mo{background:#fff7ed}.rb-cards div.mo b{color:#9a3412}
.rb-cards div.se{background:#faf5ff}.rb-cards div.se b{color:#6b21a8}
.rb-cards div.lu{background:#ecfdf5}.rb-cards div.lu b{color:#065f46;font-size:17px}
.rb-note{font-size:13.5px;color:var(--ink);background:#eff6ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7}
.rb-src{font-size:12.5px;color:var(--ink-2);background:#f8fafc;border-radius:10px;padding:8px 12px;margin:10px 0 0;line-height:1.7}
.rb-chips{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 10px;align-items:center}
.rb-chips .lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;flex:0 0 100%}
.rb-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:7px 12px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:36px}
.rb-chips button.on{background:#faf5ff;border-color:#9333ea;color:#6b21a8}
.rb-chips .num{display:inline-flex;align-items:center;gap:4px;font-size:12.5px;font-weight:700;color:var(--ink-2)}
.rb-chips input[type=number]{width:78px;padding:7px 6px;border:1.5px solid var(--line);border-radius:10px;font:inherit;font-weight:800;font-size:16px;text-align:right;background:#fff;color:var(--ink)}
.rb-form{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4px 16px}
.rb-tg{display:flex;align-items:flex-start;gap:8px;font-weight:700;font-size:13.5px;cursor:pointer;min-height:32px;line-height:1.5;margin:6px 0}
.rb-tg input{width:20px;height:20px;accent-color:#9333ea;flex:0 0 auto;margin:1px 0 0}
.rb-pair{display:flex;gap:8px;align-items:center}
.rb-pair input[type=range]{flex:1;min-width:0}
.rb-pair input[type=number]{flex:0 0 92px;width:92px;padding:9px 8px;border:1.5px solid var(--line);border-radius:10px;font:inherit;font-weight:800;font-size:16px;text-align:right;background:#fff;color:var(--ink)}
.rb-pair .u{flex:0 0 auto;font-size:12.5px;font-weight:700;color:var(--ink-2)}
.rb-cv{display:block;width:100%;border-radius:14px;touch-action:pan-y;margin-top:12px;background:#f8fafc;border:1px solid var(--line)}
#rbCurve{aspect-ratio:16/8.5}#rbHist{aspect-ratio:16/8.5}#rbBars{aspect-ratio:16/8.5;background:#fffbeb;border-color:#fde68a}
.rb-formula{font-size:12.5px;color:var(--ink-2);margin:10px 0 0;line-height:1.7}
.article .seo-refs li{overflow-wrap:anywhere}
.article td,.article th{white-space:nowrap}
.rb-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.rb-quiz summary{cursor:pointer;font-weight:700;min-height:34px;display:flex;align-items:center}
.rb-quiz p{margin:8px 0 2px}
@media (max-width:760px){.rb-form{grid-template-columns:1fr}.rb-cards{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#rbMain{aspect-ratio:1/1.42}#rbCurve{aspect-ratio:1/.95}#rbHist{aspect-ratio:1/.95}#rbBars{aspect-ratio:1/1.12}
 .rb-toast{font-size:12.5px;padding:7px 12px}.rb-ctrl .btn{padding:10px 11px;font-size:13.5px}.rb-cards b{font-size:20px}.rb-cards div.lu b{font-size:15px}}
@media (prefers-reduced-motion:reduce){.rb-toast{transition:none}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="rb-h">① 箱をえらんで開ける</h2>
    <div id="rbStage">
      <canvas id="rbMain" role="img" aria-label="たなに並んだ箱をタップすると、箱がゆれて開いてフィギュアが出るアニメーション。下の図鑑がうまっていく"></canvas>
      <div class="rb-toast" id="rbToast" aria-live="polite"></div>
    </div>
    <div class="rb-ctrl">
      <button class="btn btn-primary" id="rbOne" type="button">📦 1個開ける</button>
      <button class="btn btn-ghost" id="rbBox" type="button">🧺 1ボックスまとめて開ける</button>
      <button class="btn btn-ghost" id="rbSec" type="button">🌟 シークレットが出るまで自動</button>
      <button class="btn btn-ghost" id="rbComp" type="button">📖 コンプリートまで自動</button>
      <button class="btn btn-ghost" id="rbStop" type="button" style="display:none">⏹ とめる</button>
      <button class="btn btn-ghost" id="rbReset" type="button">↺ さいしょから</button>
      <button class="btn btn-ghost" id="rbSnd" type="button" aria-pressed="false">🔇 音：オフ</button>
    </div>
    <div class="rb-cards">
      <div><span>開けた数</span><b id="rbOpened">0個</b><small id="rbOpenedS"></small></div>
      <div class="mo"><span>使ったお金</span><b id="rbSpent">0円</b><small id="rbSpentS"></small></div>
      <div><span>だぶりの数</span><b id="rbDup">0個</b><small id="rbDupS"></small></div>
      <div><span>図鑑</span><b id="rbGot"></b><small id="rbGotS"></small></div>
      <div class="se"><span>シークレット</span><b id="rbSecN">0個</b><small id="rbSecS"></small></div>
      <div class="lu"><span>あなたの運</span><b id="rbLuck">—</b><small id="rbLuckS"></small></div>
    </div>
    <p class="rb-note" id="rbNote"></p>

    <h2 class="rb-h">② 設定をかえる</h2>
    <div class="rb-chips" id="rbPre"><span class="lab">組み合わせをえらぶ（どれも「設定」です。実際の商品の数字ではありません）</span></div>
    <div class="rb-chips" id="rbKinds"><span class="lab">ノーマルの種類</span>
      <span class="num"><input type="number" id="nKinds" min="2" max="16" step="1" value="12" inputmode="numeric" aria-label="ノーマルの種類の数">種（2〜16）</span></div>
    <div class="rb-chips" id="rbDen"><span class="lab">シークレットの確率（設定・めやす）</span>
      <span class="num">1/<input type="number" id="nDen" min="2" max="1000" step="1" value="144" inputmode="numeric" aria-label="シークレットの確率の分母"></span></div>
    <div class="rb-form">
      <div class="field"><label for="nPrice">1個の値段 <span class="hint">（設定。買う商品の値段に直してね）</span></label><div class="rb-pair"><input type="number" id="nPrice" min="1" max="100000" step="1" value="990" inputmode="numeric"><span class="u">円</span></div></div>
      <div class="field"><label for="nBox">1ボックスの個数 <span class="hint">（たなに並ぶ数）</span></label><div class="rb-pair"><input type="number" id="nBox" min="1" max="24" step="1" value="12" inputmode="numeric"><span class="u">個</span></div></div>
    </div>
    <label class="rb-tg"><input type="checkbox" id="cAssort"> 1ボックスに、ノーマルが重複なしで全種入る（アソート）。オフのときは「ばら買い」＝1個ごとにべつべつに決まる</label>
    <label class="rb-tg" id="lRep"><input type="checkbox" id="cRep" checked> シークレットは、ノーマル1つと入れかわる（オフ＝だぶりの枠に入る。アソートのときだけ）</label>
    <label class="rb-tg"><input type="checkbox" id="cCalm"> 動きをへらす（ゆれ・回る光・落ちる点をなくす）</label>
    <p class="rb-src" id="rbSetNote"></p>

    <h2 class="rb-h">③ n個開けて、シークレットが1つでも出る確率</h2>
    <canvas class="rb-cv" id="rbCurve" role="img" aria-label="開けた数と、シークレットが少なくとも1つ出る確率の曲線。50%・90%・99%になる個数に印がある"></canvas>
    <div class="field" style="margin-top:10px"><label for="kN">開ける数 n をえらぶ</label><div class="rb-pair"><input type="range" id="kN" min="1" max="700" step="1" value="144" aria-label="開ける数（スライダー）"><input type="number" id="nN" min="1" max="20000" step="1" value="144" inputmode="numeric"><span class="u">個</span></div></div>
    <p class="rb-note" id="rbCurveNote"></p>

    <h2 class="rb-h">④ 1,000人が同時に挑戦したら</h2>
    <div class="rb-ctrl"><button class="btn btn-primary" id="rbSim" type="button">🎲 1,000人で開けはじめる</button></div>
    <canvas class="rb-cv" id="rbHist" role="img" aria-label="1,000人がそれぞれ何個目でシークレットを初めて出したかの棒グラフ。点が落ちてきて積もる"></canvas>
    <p class="rb-note" id="rbHistNote"></p>

    <h2 class="rb-h">⑤ 全種類コンプリートまで・ばら買いとボックス買い・友だちと交換</h2>
    <div class="field"><label for="kFr">だぶりを交換する人数 <span class="hint">（自分もふくめて）</span></label><div class="rb-pair"><input type="range" id="kFr" min="1" max="8" step="1" value="3" aria-label="交換する人数"><span class="u" id="rbFrV">3人</span></div></div>
    <canvas class="rb-cv" id="rbBars" role="img" aria-label="コンプリートまでの平均の個数を、ばら買い・友だちと交換・ボックス買いでくらべた棒グラフ"></canvas>
    <p class="rb-note" id="rbBarsNote"></p>
    <p class="rb-formula">計算のしかた：n個開けて1つでも出る確率＝1 −（1 − p）<sup>n</sup>。出るまでの平均＝1/p 個。ノーマル全種までの平均＝種類の数 ×（1 + 1/2 + … + 1/種類の数）。シークレットもふくめた平均は、持っている種類の数で場合を分けて計算。アソートの数字は、2万回のシミュレーションの平均です。確率・値段・個数はすべて「設定（めやす）」で、実際の商品の数字ではありません。</p>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 でシェア</button>
      <button class="btn btn-ghost" id="copyBtn">文をコピー</button>
    </div>
  </section>
"""

JS = r"""
(() => {
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t;
  const easeOut = t => 1 - Math.pow(1 - clamp(t, 0, 1), 3);
  const easeBack = t => { t = clamp(t, 0, 1); const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); };
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const VR = rng(20261210);
  const D = __DATA__;
  const MAXK = D.kinds.length;
  const nf = v => Math.round(v).toLocaleString('ja-JP');
  const f1 = v => (Math.round(v * 10) / 10).toFixed(1);
  function pct(x) { const v = x * 100; if (v > 99.9 && v < 100) return '99.9より大きい'; if (v >= 1) return v.toFixed(1); if (v >= 0.01) return v.toFixed(2); if (v > 0) return '0.01より小さい'; return '0'; }
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;

  // ---------- 状態 ----------
  const st = { kinds: 12, den: 144, price: D.price, boxSize: 12, assort: false, replace: true, calm: !!(MQ && MQ.matches), friends: 3, nSel: 144, snd: false, preset: 'a' };
  const P = () => 1 / st.den;
  const replEff = () => st.replace || st.boxSize <= st.kinds;
  const qBox = () => Math.min(1, st.boxSize * P());

  // ---------- 計算 ----------
  function pNone(n, assort) {
    n = Math.max(0, Math.floor(n)); const p = P();
    if (!assort) return Math.pow(1 - p, n);
    const B = st.boxSize, q = qBox(), b = Math.floor(n / B), r = n - b * B;
    return Math.pow(1 - q, b) * (1 - q * r / B);
  }
  const pAtLeast = (n, assort) => 1 - pNone(n, assort == null ? st.assort : assort);
  function nFor(target, assort) { let n = 0; while (pAtLeast(n, assort) < target && n < 300000) n++; return n; }
  const meanSecret = assort => assort ? st.boxSize / qBox() - (st.boxSize - 1) / 2 : st.den;
  function looseExpect(K, p) {
    const r = (1 - p) / K, E = [];
    for (let m = K; m >= 0; m--) {
      E[m] = [0, 0];
      for (let s = 1; s >= 0; s--) {
        if (m === K && s === 1) continue;
        const q = (K - m) * r + (s ? 0 : p); let v = 1 / q;
        if (m < K) v += (K - m) * r / q * E[m + 1][s];
        if (!s) v += p / q * E[m][1];
        E[m][s] = v;
      }
    }
    let Hn = 0; for (let i = 1; i <= K; i++) Hn += 1 / i;
    return { harmonic: Hn, normalOnly: K * Hn, normal: K * Hn / (1 - p), all: E[0][0] };
  }
  function dixie(K, N) {
    const f = t => { let s = 0, term = 1; for (let k = 0; k < N; k++) { s += term; term *= t / (k + 1); } return 1 - Math.pow(1 - s * Math.exp(-t), K); };
    const T = 90, n = 6000, h = T / n; let s = f(0) + f(T);
    for (let i = 1; i < n; i++) s += (i % 2 ? 4 : 2) * f(i * h);
    return K * s * h / 3;
  }
  function shuffle(a, rnd) { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); const t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function makeBox(rnd, assort) {
    const K = st.kinds, B = st.boxSize, p = P(), items = [];
    if (!assort) { for (let i = 0; i < B; i++) items.push(rnd() < p ? K : Math.floor(rnd() * K)); return items; }
    const all = []; for (let i = 0; i < K; i++) all.push(i); shuffle(all, rnd);
    const base = Math.min(K, B);
    for (let i = 0; i < base; i++) items.push(all[i]);
    for (let i = base; i < B; i++) items.push(Math.floor(rnd() * K));
    if (rnd() < qBox()) { const idx = replEff() ? Math.floor(rnd() * B) : base + Math.floor(rnd() * (B - base)); items[idx] = K; }
    return shuffle(items, rnd);
  }
  function simulate(trials, assort, rnd) {
    const K = st.kinds, tS = new Float64Array(trials), tN = new Float64Array(trials), tA = new Float64Array(trials), got = new Uint8Array(K + 1);
    for (let t = 0; t < trials; t++) {
      got.fill(0); let ng = 0, n = 0, s = 0, nn = 0, a = 0, box = null, bi = 0;
      while (!a && n < 2000000) {
        if (!box || bi >= box.length) { box = makeBox(rnd, assort); bi = 0; }
        const it = box[bi++]; n++;
        if (!got[it]) { got[it] = 1; if (it === K) s = n; else { ng++; if (ng === K) nn = n; } if (s && ng === K) a = n; }
      }
      tS[t] = s; tN[t] = nn; tA[t] = a || n;
    }
    const mean = x => { let v = 0; for (let i = 0; i < x.length; i++) v += x[i]; return v / x.length; };
    const sS = Float64Array.from(tS).sort(), sN = Float64Array.from(tN).sort(), sA = Float64Array.from(tA).sort(), mid = Math.floor(trials / 2);
    return { trials, assort, meanS: mean(tS), medS: sS[mid], meanN: mean(tN), medN: sN[mid], meanA: mean(tA), medA: sA[mid], sA, sN };
  }
  const fracLE = (sorted, v) => { let lo = 0, hi = sorted.length; while (lo < hi) { const m = (lo + hi) >> 1; if (sorted[m] <= v) lo = m + 1; else hi = m; } return lo / sorted.length; };

  let TH = null, SIM = { loose: null, assort: null }, simTimer = 0;
  function theory() {
    const K = st.kinds, p = P(), L = looseExpect(K, p);
    TH = { L, n50: nFor(.5), n90: nFor(.9), n99: nFor(.99), l50: nFor(.5, false), atDen: pAtLeast(st.den), atDenLoose: pAtLeast(st.den, false), meanS: meanSecret(st.assort), fr: {} };
  }
  const frPer = N => { if (!TH.fr[N]) TH.fr[N] = dixie(st.kinds, N) / N / (1 - P()); return TH.fr[N]; };
  function runSims() { SIM.loose = simulate(6000, false, rng(7001 + st.kinds * 31 + st.den)); SIM.assort = simulate(20000, true, rng(9001 + st.kinds * 17 + st.den + st.boxSize * 7 + (replEff() ? 1 : 0))); barsProg = 0; dirty = true; }
  const curSim = () => st.assort ? SIM.assort : SIM.loose;

  // ---------- あそびの状態 ----------
  let shelf = [], boxNo = 0, shelfT = 0, got = [], opened = 0, secretN = 0, firstSecret = 0, compN = 0, compA = 0, distinct = 0, dirty = true, T = 0;
  let rv = null; const auto = { mode: '', left: 0, delay: .2, acc: 0 };
  const FLY = [], SP = [], CONF = [], pulse = [];
  function refill(quick) { boxNo++; shelf = makeBox(Math.random, st.assort).map(it => ({ it, open: false, pop: 0 })); shelfT = quick ? 9 : 0; }
  function resetPlay() {
    got = new Array(st.kinds + 1).fill(0); opened = 0; secretN = 0; firstSecret = 0; compN = 0; compA = 0; distinct = 0; boxNo = 0; rv = null; auto.mode = '';
    FLY.length = 0; SP.length = 0; CONF.length = 0; pulse.length = 0; refill(false); dirty = true;
  }
  function commit(it) {
    const K = st.kinds; opened++; got[it]++; const isNew = got[it] === 1;
    if (isNew) distinct++;
    if (it === K) { secretN++; if (!firstSecret) firstSecret = opened; }
    let nrm = 0; for (let i = 0; i < K; i++) if (got[i]) nrm++;
    const ev = { isNew, count: got[it], compN: false, compA: false };
    if (!compN && nrm === K) { compN = opened; ev.compN = true; }
    if (!compA && nrm === K && got[K]) { compA = opened; ev.compA = true; }
    dirty = true; return ev;
  }
  const dupes = () => opened - distinct;
  function summary() { return { opened, secret: secretN, dupes: dupes(), distinct, kinds: st.kinds, complete: !!compA, completeNormal: !!compN, completeAt: compA, completeNormalAt: compN, firstSecretAt: firstSecret, spent: opened * st.price, boxes: boxNo }; }

  // ---------- 音（はじめはオフ） ----------
  let AC = null, lastBeep = 0;
  function beep(f, d, type, vol, when) {
    if (!st.snd) return;
    try {
      AC = AC || new (window.AudioContext || window.webkitAudioContext)();
      const o = AC.createOscillator(), g = AC.createGain(), t0 = AC.currentTime + (when || 0);
      o.type = type || 'sine'; o.frequency.value = f; g.gain.setValueAtTime(0.0001, t0); g.gain.linearRampToValueAtTime(vol || .05, t0 + .012); g.gain.exponentialRampToValueAtTime(.0001, t0 + d);
      o.connect(g); g.connect(AC.destination); o.start(t0); o.stop(t0 + d + .03);
    } catch (e) {}
  }
  function blip(kind) {
    if (!st.snd) return; const now = performance.now(); if (kind !== 'sec' && now - lastBeep < 70) return; lastBeep = now;
    if (kind === 'sec') [523, 659, 784, 1047, 1319].forEach((f, i) => beep(f, .35, 'triangle', .06, i * .11));
    else if (kind === 'new') { beep(784, .12, 'triangle', .05); beep(1047, .16, 'triangle', .05, .08); }
    else if (kind === 'shake') beep(180, .06, 'square', .02);
    else beep(520, .08, 'triangle', .04);
  }

  // ---------- キャンバスの道具 ----------
  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1);
    const pw = Math.round(w * d), ph = Math.round(h * d);
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    return [w, h, d];
  }
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  function rrect(c, x, y, w, h, r) { c.beginPath(); if (c.roundRect) c.roundRect(x, y, w, h, r); else c.rect(x, y, w, h); }
  function ell(c, x, y, rx, ry, rot) { c.beginPath(); c.ellipse(x, y, Math.max(.1, rx), Math.max(.1, ry), rot || 0, 0, 6.2832); }
  function pill(c, W, Hh, text, x, y, align, col, size, bg) {
    size = size || 12; c.font = `700 ${size}px ${FONT}`; c.textBaseline = 'middle';
    const tw = c.measureText(text).width, w = tw + 12, hh = size + 7;
    const x0 = clamp(align === 'c' ? x - w / 2 : align === 'r' ? x - w : x, 2, Math.max(2, W - w - 2)), y0 = clamp(y - hh / 2, 2, Hh - hh - 2);
    c.fillStyle = bg || 'rgba(4,6,16,.74)'; rrect(c, x0, y0, w, hh, hh / 2); c.fill();
    c.fillStyle = col || '#e2e8f0'; c.textAlign = 'left'; c.fillText(text, x0 + 6, y0 + hh / 2 + .5);
  }
  const onScreen = c => { const r = c.getBoundingClientRect(); return r.bottom > -40 && r.top < (window.innerHeight || 800) + 40; };
  function star(c, x, y, r, n, inner, rot) { c.beginPath(); for (let i = 0; i < n * 2; i++) { const a = (rot || 0) - Math.PI / 2 + i * Math.PI / n, rr = i % 2 ? r * inner : r; c.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } c.closePath(); }

  // ---------- フィギュアの絵（このページ独自） ----------
  function bodyPath(c, f, cx, cy, u) {
    c.beginPath();
    const sh = f.shape || 'round';
    if (sh === 'tri') { c.moveTo(cx - 8 * u, cy - 34 * u); c.quadraticCurveTo(cx, cy - 42 * u, cx + 8 * u, cy - 34 * u); c.lineTo(cx + 34 * u, cy + 16 * u); c.quadraticCurveTo(cx + 40 * u, cy + 33 * u, cx + 24 * u, cy + 33 * u); c.lineTo(cx - 24 * u, cy + 33 * u); c.quadraticCurveTo(cx - 40 * u, cy + 33 * u, cx - 34 * u, cy + 16 * u); c.closePath(); }
    else if (sh === 'pud') { c.moveTo(cx - 20 * u, cy - 24 * u); c.quadraticCurveTo(cx, cy - 31 * u, cx + 20 * u, cy - 24 * u); c.lineTo(cx + 34 * u, cy + 26 * u); c.quadraticCurveTo(cx + 34 * u, cy + 34 * u, cx + 24 * u, cy + 34 * u); c.lineTo(cx - 24 * u, cy + 34 * u); c.quadraticCurveTo(cx - 34 * u, cy + 34 * u, cx - 34 * u, cy + 26 * u); c.closePath(); }
    else if (sh === 'mush') { if (c.roundRect) c.roundRect(cx - 19 * u, cy - 8 * u, 38 * u, 42 * u, 12 * u); else c.rect(cx - 19 * u, cy - 8 * u, 38 * u, 42 * u); }
    else if (sh === 'kuri') { c.moveTo(cx, cy - 42 * u); c.bezierCurveTo(cx + 30 * u, cy - 26 * u, cx + 46 * u, cy + 34 * u, cx, cy + 34 * u); c.bezierCurveTo(cx - 46 * u, cy + 34 * u, cx - 30 * u, cy - 26 * u, cx, cy - 42 * u); c.closePath(); }
    else c.ellipse(cx, cy, (f.wide ? 37 : 34) * u, 35 * u, 0, 0, 6.2832);
  }
  function drawFigRaw(c, f, cx, by, h) {
    const u = h / 100, cy = by - 46 * u, line = 'rgba(15,23,42,.6)', ey = cy + (f.fy || 0) * u;
    c.lineJoin = 'round'; c.lineCap = 'round';
    c.fillStyle = 'rgba(15,23,42,.2)'; ell(c, cx, by - 3 * u, 31 * u, 6 * u); c.fill();
    c.fillStyle = f.sec ? '#fbbf24' : '#e2e8f0'; ell(c, cx, by - 8 * u, 27 * u, 7 * u); c.fill(); c.strokeStyle = f.sec ? '#b45309' : '#94a3b8'; c.lineWidth = 1.2 * u; c.stroke();
    c.lineWidth = 2 * u; c.strokeStyle = line;
    // 耳（体のうしろ）
    const ec = f.earC || f.c;
    if (f.ear === 'cat') [-1, 1].forEach(s => { c.fillStyle = ec; c.beginPath(); c.moveTo(cx + s * 12 * u, cy - 30 * u); c.lineTo(cx + s * 27 * u, cy - 51 * u); c.lineTo(cx + s * 32 * u, cy - 20 * u); c.closePath(); c.fill(); c.stroke(); c.fillStyle = 'rgba(244,114,182,.75)'; c.beginPath(); c.moveTo(cx + s * 19 * u, cy - 30 * u); c.lineTo(cx + s * 26 * u, cy - 42 * u); c.lineTo(cx + s * 28 * u, cy - 26 * u); c.closePath(); c.fill(); });
    if (f.ear === 'rabbit') [-1, 1].forEach(s => { c.fillStyle = ec; ell(c, cx + s * 13 * u, cy - 46 * u, 8.5 * u, 21 * u, s * .14); c.fill(); c.stroke(); c.fillStyle = 'rgba(244,114,182,.7)'; ell(c, cx + s * 13 * u, cy - 46 * u, 4 * u, 14 * u, s * .14); c.fill(); });
    if (f.ear === 'round') [-1, 1].forEach(s => { c.fillStyle = ec; ell(c, cx + s * 25 * u, cy - 27 * u, 12 * u, 12 * u); c.fill(); c.stroke(); });
    if (f.ear === 'flop') [-1, 1].forEach(s => { c.fillStyle = ec; ell(c, cx + s * 31 * u, cy - 10 * u, 9 * u, 19 * u, -s * .28); c.fill(); c.stroke(); });
    if (f.ear === 'eyes') [-1, 1].forEach(s => { c.fillStyle = f.c; ell(c, cx + s * 16 * u, cy - 29 * u, 12 * u, 12 * u); c.fill(); c.stroke(); });
    // 体
    let fill = f.c;
    if (f.sec) { const g = c.createLinearGradient(cx - 34 * u, cy - 35 * u, cx + 34 * u, cy + 35 * u); ['#f472b6', '#fb923c', '#fde047', '#4ade80', '#38bdf8', '#a78bfa'].forEach((col, i) => g.addColorStop(i / 5, col)); fill = g; }
    bodyPath(c, f, cx, cy, u); c.fillStyle = fill; c.fill();
    c.save(); bodyPath(c, f, cx, cy, u); c.clip();
    if (f.belly) { c.fillStyle = f.belly; if (f.bellyBig) ell(c, cx, cy + 8 * u, 25 * u, 31 * u); else ell(c, cx, cy + 16 * u, 19 * u, 18 * u); c.fill(); }
    if (f.band) { c.fillStyle = f.band; c.fillRect(cx - 50 * u, cy + 18 * u, 100 * u, 30 * u); }
    if (f.nori) { c.fillStyle = '#1f2937'; rrect(c, cx - 14 * u, cy + 12 * u, 28 * u, 30 * u, 3 * u); c.fill(); }
    if (f.shape === 'pud') { c.fillStyle = '#92400e'; c.beginPath(); c.moveTo(cx - 40 * u, cy - 40 * u); c.lineTo(cx + 40 * u, cy - 40 * u); c.lineTo(cx + 40 * u, cy - 12 * u); c.quadraticCurveTo(cx + 22 * u, cy - 2 * u, cx + 12 * u, cy - 12 * u); c.quadraticCurveTo(cx, cy - 4 * u, cx - 12 * u, cy - 13 * u); c.quadraticCurveTo(cx - 24 * u, cy - 2 * u, cx - 40 * u, cy - 12 * u); c.closePath(); c.fill(); }
    if (f.seeds) { c.fillStyle = '#fef08a'; [[-16, 12], [0, 18], [16, 12], [-8, 26], [8, 26], [-22, -6], [22, -6]].forEach(q => { ell(c, cx + q[0] * u, cy + q[1] * u, 1.6 * u, 2.4 * u); c.fill(); }); }
    if (f.stripes) { c.strokeStyle = '#7c2d12'; c.lineWidth = 3.4 * u; [[0, -36, 0, -24], [-12, -34, -10, -25], [12, -34, 10, -25], [-36, 0, -26, 2], [36, 0, 26, 2], [-34, 12, -25, 12], [34, 12, 25, 12]].forEach(q => { c.beginPath(); c.moveTo(cx + q[0] * u, cy + q[1] * u); c.lineTo(cx + q[2] * u, cy + q[3] * u); c.stroke(); }); }
    if (f.spot) { c.fillStyle = '#92400e'; ell(c, cx + 12 * u, ey - 3 * u, 9 * u, 10 * u); c.fill(); }
    const hl = c.createRadialGradient(cx - 13 * u, cy - 17 * u, 2 * u, cx - 8 * u, cy - 10 * u, 40 * u); hl.addColorStop(0, 'rgba(255,255,255,.5)'); hl.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = hl; c.fillRect(cx - 50 * u, cy - 50 * u, 100 * u, 100 * u);
    c.restore();
    c.strokeStyle = line; c.lineWidth = 2 * u; bodyPath(c, f, cx, cy, u); c.stroke();
    if (f.shape === 'mush') { c.fillStyle = '#ef4444'; c.beginPath(); c.moveTo(cx - 40 * u, cy - 4 * u); c.bezierCurveTo(cx - 40 * u, cy - 52 * u, cx + 40 * u, cy - 52 * u, cx + 40 * u, cy - 4 * u); c.quadraticCurveTo(cx, cy + 4 * u, cx - 40 * u, cy - 4 * u); c.closePath(); c.fill(); c.stroke(); c.fillStyle = '#fff'; [[-20, -18, 6], [4, -28, 7], [24, -14, 5], [-4, -10, 4]].forEach(q => { ell(c, cx + q[0] * u, cy + q[1] * u, q[2] * u, q[2] * u); c.fill(); }); }
    // 顔
    const dark = '#1f2937', exs = f.ear === 'eyes' ? 16 : 11, eyy = f.ear === 'eyes' ? cy - 30 * u : ey - 2 * u;
    if (f.patch) [-1, 1].forEach(s => { c.fillStyle = dark; ell(c, cx + s * 12 * u, eyy + 1 * u, 7.5 * u, 9 * u, s * .4); c.fill(); });
    [-1, 1].forEach(s => { c.fillStyle = f.patch ? '#fff' : dark; ell(c, cx + s * exs * u, eyy, 3.9 * u, 4.3 * u); c.fill(); c.fillStyle = f.patch ? dark : '#fff'; ell(c, cx + s * exs * u - 1.2 * u, eyy - 1.4 * u, f.patch ? 2.2 * u : 1.4 * u, f.patch ? 2.2 * u : 1.4 * u); c.fill(); });
    const my = ey + 6 * u;
    if (f.beak) { c.fillStyle = '#f97316'; c.beginPath(); c.moveTo(cx - 6 * u, my - 1 * u); c.lineTo(cx + 6 * u, my - 1 * u); c.lineTo(cx, my + 6 * u); c.closePath(); c.fill(); c.strokeStyle = '#9a3412'; c.lineWidth = 1.2 * u; c.stroke(); }
    else if (f.snout) { c.fillStyle = '#ec4899'; ell(c, cx, my + 3 * u, 9.5 * u, 7 * u); c.fill(); c.fillStyle = '#831843'; ell(c, cx - 3.4 * u, my + 3 * u, 1.5 * u, 2.2 * u); c.fill(); ell(c, cx + 3.4 * u, my + 3 * u, 1.5 * u, 2.2 * u); c.fill(); }
    else {
      if (f.nose) { c.fillStyle = dark; ell(c, cx, my, 4 * u, 3 * u); c.fill(); }
      c.strokeStyle = f.nori || f.c === '#334155' ? dark : 'rgba(31,41,55,.9)'; c.lineWidth = 1.7 * u; const yy = my + (f.nose ? 3 : 0) * u;
      c.beginPath(); c.arc(cx - 3.2 * u, yy, 3.2 * u, .1 * Math.PI, .9 * Math.PI); c.stroke(); c.beginPath(); c.arc(cx + 3.2 * u, yy, 3.2 * u, .1 * Math.PI, .9 * Math.PI); c.stroke();
    }
    if (f.whisk) { c.strokeStyle = 'rgba(31,41,55,.7)'; c.lineWidth = 1.2 * u; [-1, 1].forEach(s => { [-2, 4].forEach(dy => { c.beginPath(); c.moveTo(cx + s * 20 * u, my + dy * u); c.lineTo(cx + s * 31 * u, my + (dy * 1.8 - 1) * u); c.stroke(); }); }); }
    if (!f.patch) [-1, 1].forEach(s => { c.fillStyle = 'rgba(244,63,94,.38)'; ell(c, cx + s * 21 * u, ey + 6 * u, 5 * u, 3.6 * u); c.fill(); });
    // 頭の上
    c.strokeStyle = line; c.lineWidth = 1.6 * u;
    if (f.top === 'leaf') { c.strokeStyle = '#78350f'; c.lineWidth = 3 * u; c.beginPath(); c.moveTo(cx, cy - 33 * u); c.quadraticCurveTo(cx, cy - 42 * u, cx + 3 * u, cy - 47 * u); c.stroke(); c.fillStyle = '#22c55e'; ell(c, cx + 13 * u, cy - 43 * u, 11 * u, 5.5 * u, -.5); c.fill(); c.strokeStyle = '#166534'; c.lineWidth = 1.4 * u; c.stroke(); }
    if (f.top === 'tuft') { c.strokeStyle = '#ca8a04'; c.lineWidth = 3 * u; [[-6, -44], [0, -48], [6, -44]].forEach(q => { c.beginPath(); c.moveTo(cx, cy - 34 * u); c.quadraticCurveTo(cx + q[0] * .4 * u, cy - 40 * u, cx + q[0] * u, cy + q[1] * u); c.stroke(); }); }
    if (f.top === 'calyx') { c.fillStyle = '#22c55e'; c.strokeStyle = '#166534'; c.lineWidth = 1.3 * u; for (let i = 0; i < 5; i++) { const a = -Math.PI / 2 + (i - 2) * .55; c.beginPath(); c.moveTo(cx - 5 * u, cy - 32 * u); c.lineTo(cx + Math.cos(a) * 20 * u, cy - 30 * u + Math.sin(a) * 14 * u - 2 * u); c.lineTo(cx + 5 * u, cy - 32 * u); c.closePath(); c.fill(); c.stroke(); } }
    if (f.sec) {
      c.fillStyle = '#fde047'; c.strokeStyle = '#b45309'; c.lineWidth = 1.6 * u; star(c, cx, cy - 46 * u, 15 * u, 5, .48, 0); c.fill(); c.stroke();
      c.fillStyle = '#fff'; [[-40, -30, 6], [42, -12, 5], [-38, 20, 4], [38, 26, 5]].forEach(q => { star(c, cx + q[0] * u, cy + q[1] * u, q[2] * u, 4, .3, 0); c.fill(); });
    }
  }
  const SPR = {};
  function sprite(k, sil) {
    const key = k + (sil ? 's' : '');
    if (SPR[key]) return SPR[key];
    const cv = document.createElement('canvas'); cv.width = cv.height = 220; const c = cv.getContext('2d');
    const f = k === 'S' ? { sec: 1, c: '#fde047', n: D.secret } : D.kinds[k];
    drawFigRaw(c, f, 110, 212, 180);
    if (sil) { c.globalCompositeOperation = 'source-in'; c.fillStyle = k === 'S' ? '#6d28d9' : '#64748b'; c.fillRect(0, 0, 220, 220); }
    return (SPR[key] = cv);
  }
  const kindOf = it => it === st.kinds ? 'S' : it;
  const nameOf = it => it === st.kinds ? D.secret : D.kinds[it].n;
  function fig(c, k, x, y, s, sil, alpha) { if (alpha != null) c.globalAlpha = alpha; c.drawImage(sprite(k, sil), x - s / 2, y - s * .964, s, s); if (alpha != null) c.globalAlpha = 1; }
  const BOXC = [['#f472b6', '#be185d', '#fbcfe8'], ['#60a5fa', '#1d4ed8', '#bfdbfe'], ['#34d399', '#047857', '#a7f3d0'], ['#fbbf24', '#b45309', '#fde68a'], ['#a78bfa', '#6d28d9', '#ddd6fe']];
  function drawBox(c, x, y, s, ci, rot, lid, alpha) {
    const w = s * .84, h = s * .88, col = BOXC[ci % BOXC.length];
    c.save(); c.translate(x, y); c.rotate(rot || 0); c.globalAlpha = alpha == null ? 1 : alpha;
    c.fillStyle = 'rgba(0,0,0,.28)'; ell(c, 0, h / 2 + s * .02, w * .52, s * .07); c.fill();
    const g = c.createLinearGradient(-w / 2, 0, w / 2, 0); g.addColorStop(0, col[0]); g.addColorStop(1, col[1]);
    c.fillStyle = g; rrect(c, -w / 2, -h / 2 + h * .2, w, h * .8, s * .07); c.fill();
    c.fillStyle = 'rgba(255,255,255,.16)'; c.fillRect(-w / 2 + w * .08, -h / 2 + h * .2, w * .12, h * .8);
    c.fillStyle = 'rgba(255,255,255,.95)'; c.font = `900 ${s * .44}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('?', 0, h * .16);
    const l = lid || 0;
    c.save(); c.translate(l * s * .28, -h / 2 + h * .13 - l * s * .62); c.rotate(l * .7); c.globalAlpha *= 1 - l * .5;
    c.fillStyle = col[2]; rrect(c, -w / 2 - s * .035, -h * .13, w + s * .07, h * .26, s * .06); c.fill();
    c.fillStyle = col[1]; c.fillRect(-s * .05, -h * .13, s * .1, h * .26);
    c.restore(); c.restore();
  }

  // ---------- ① メインの絵 ----------
  const mcv = $('rbMain'), mctx = mcv.getContext('2d');
  let L = null;
  function bestGrid(n, w, h) { let b = { cols: 1, rows: n, cell: 0 }; for (let cols = 1; cols <= n; cols++) { const rows = Math.ceil(n / cols), cell = Math.min(w / cols, h / rows); if (cell > b.cell + .01) b = { cols, rows, cell }; } return b; }
  function layout(W, H) {
    const pad = 10, head = 30, shelfH = H * .46, colTop = head + shelfH + 8, colH = H - colTop - 8;
    const g = bestGrid(st.boxSize, W - 2 * pad, shelfH - 8), cw = (W - 2 * pad) / g.cols, ch = (shelfH - 8) / g.rows, bs = Math.min(g.cell * .84, 92);
    const n = st.kinds + 1, ix = pad + 6, iy = colTop + 24, iw = W - 2 * pad - 12, ih = colH - 28, g2 = bestGrid(n, iw, ih), sw = iw / g2.cols, shh = ih / g2.rows, ss = Math.min(g2.cell * .9, 80);
    return { W, H, pad, head, shelfH, colTop, colH, g, ch, bs, ss,
      cell: i => ({ x: pad + (i % g.cols + .5) * cw, y: head + (Math.floor(i / g.cols) + .5) * ch + 2, s: bs }),
      slot: i => ({ x: ix + (i % g2.cols + .5) * sw, y: iy + (Math.floor(i / g2.cols) + .5) * shh, s: ss }) };
  }
  function drawMain() {
    const [W, H, d] = fit(mcv), c = mctx; c.setTransform(d, 0, 0, d, 0, 0);
    L = layout(W, H); const small = W < 480, calm = st.calm;
    const bg = c.createLinearGradient(0, 0, 0, H); bg.addColorStop(0, '#312e81'); bg.addColorStop(.55, '#1e1b4b'); bg.addColorStop(1, '#0f172a'); c.fillStyle = bg; c.fillRect(0, 0, W, H);
    for (let i = 0; i < 34; i++) { const r = rng(i * 91 + 3), x = r() * W, y = r() * H, tw = calm ? .4 : .3 + .3 * Math.sin(T * (1 + r() * 1.5) + i); c.fillStyle = `rgba(255,255,255,${tw * .35})`; ell(c, x, y, 1.3, 1.3); c.fill(); }
    // たな
    const left = shelf.filter(x => !x.open).length;
    c.font = `800 ${small ? 12 : 13.5}px ${FONT}`; c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillStyle = '#e0e7ff'; c.fillText(`お店のたな　${boxNo}ボックスめ・のこり${left}個`, 12, 16);
    c.textAlign = 'right'; c.fillStyle = '#fde68a'; c.fillText(`シークレット 1/${st.den}`, W - 12, 16);
    for (let r = 0; r < L.g.rows; r++) { const y = L.head + (r + 1) * L.ch - 3; const pg = c.createLinearGradient(0, y, 0, y + 8); pg.addColorStop(0, '#d97706'); pg.addColorStop(1, '#92400e'); c.fillStyle = pg; rrect(c, L.pad - 2, y, W - 2 * L.pad + 4, 8, 3); c.fill(); }
    shelf.forEach((b, i) => {
      const q = L.cell(i); b._q = q;
      if (rv && rv.i === i) return;
      if (b.open) { if (b.pop > 0) drawBox(c, q.x, q.y - 4, q.s * (1 + (1 - b.pop) * .35), i + boxNo, 0, 1 - b.pop, b.pop); else { c.strokeStyle = 'rgba(255,255,255,.14)'; c.lineWidth = 1.2; c.setLineDash([4, 4]); rrect(c, q.x - q.s * .36, q.y - q.s * .3, q.s * .72, q.s * .68, 6); c.stroke(); c.setLineDash([]); } return; }
      const k = clamp((shelfT - i * .025) / .28, 0, 1), bob = calm ? 0 : Math.sin(T * 2.2 + i * 1.7) * 1.4;
      if (k <= 0) return;
      drawBox(c, q.x, q.y - 4 + bob - (1 - easeOut(k)) * 26, q.s, i + boxNo, calm ? 0 : Math.sin(T * 1.3 + i) * .02, 0, k);
    });
    if (opened === 0 && !rv && !auto.mode && shelf.length) { const q = L.cell(Math.min(shelf.length - 1, Math.floor(L.g.cols / 2))); pill(c, W, H, '👆 箱をタップ', q.x, q.y - q.s * .62 + (calm ? 0 : Math.sin(T * 4) * 3), 'c', '#78350f', 12, 'rgba(254,243,199,.96)'); }
    // 図鑑
    c.fillStyle = 'rgba(255,255,255,.07)'; rrect(c, L.pad, L.colTop, W - 2 * L.pad, L.colH, 12); c.fill(); c.strokeStyle = 'rgba(255,255,255,.14)'; c.lineWidth = 1; c.stroke();
    c.font = `800 ${small ? 12 : 13.5}px ${FONT}`; c.textAlign = 'left'; c.fillStyle = '#e0e7ff'; c.fillText(`図鑑　${distinct} / ${st.kinds + 1} 種`, L.pad + 10, L.colTop + 13);
    if (compA) { c.textAlign = 'right'; c.fillStyle = '#fde68a'; c.fillText(`コンプリート！（${nf(compA)}個め）`, W - L.pad - 10, L.colTop + 13); }
    else if (compN) { c.textAlign = 'right'; c.fillStyle = '#a7f3d0'; c.fillText(`ノーマル全種（${nf(compN)}個め）`, W - L.pad - 10, L.colTop + 13); }
    for (let i = 0; i <= st.kinds; i++) {
      const q = L.slot(i), sec = i === st.kinds, s = q.s, pu = pulse[i] || 0, sc = 1 + pu * .22;
      c.fillStyle = sec ? 'rgba(88,28,135,.55)' : 'rgba(255,255,255,.1)'; rrect(c, q.x - s * .5, q.y - s * .5, s, s, s * .16); c.fill();
      c.strokeStyle = sec ? 'rgba(253,224,71,.7)' : 'rgba(255,255,255,.2)'; c.lineWidth = sec ? 1.6 : 1; c.stroke();
      if (got[i]) {
        fig(c, kindOf(i), q.x, q.y + s * .46 * sc, s * .92 * sc, false);
        if (got[i] > 1) { const t = '×' + got[i]; c.font = `800 ${Math.max(9, s * .2)}px ${FONT}`; const tw = c.measureText(t).width + 8; c.fillStyle = 'rgba(15,23,42,.85)'; rrect(c, q.x + s * .5 - tw, q.y - s * .5, tw, Math.max(13, s * .26), 6); c.fill(); c.fillStyle = '#fde68a'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(t, q.x + s * .5 - tw / 2, q.y - s * .5 + Math.max(13, s * .26) / 2 + .5); }
      } else {
        fig(c, kindOf(i), q.x, q.y + s * .46, s * .92, true, sec ? .55 : .5);
        c.font = `900 ${s * .34}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = sec ? '#fde047' : 'rgba(255,255,255,.85)'; c.fillText('?', q.x, q.y + s * .04);
      }
    }
    // 飛んでいくフィギュア
    FLY.forEach(f => { const e = easeOut(f.t / f.dur), x = lerp(f.x0, f.x1, e), y = lerp(f.y0, f.y1, e) - Math.sin(e * Math.PI) * 36, s = lerp(f.s0, f.s1, e); fig(c, f.k, x, y + s * .46, s, false); });
    // 開ける演出
    if (rv) drawReveal(c, W, H, small);
    SP.forEach(p => { c.globalAlpha = clamp(p.life, 0, 1); c.fillStyle = p.c; if (p.st) { star(c, p.x, p.y, p.r, 4, .35, p.life * 3); c.fill(); } else { ell(c, p.x, p.y, 2.2, 2.2); c.fill(); } }); c.globalAlpha = 1;
    CONF.forEach(p => { c.save(); c.translate(p.x, p.y); c.rotate(p.r); c.globalAlpha = clamp(p.life * 2, 0, 1); c.fillStyle = p.c; c.fillRect(-p.s / 2, -p.s / 4, p.s, p.s / 2); c.restore(); });
  }
  function drawReveal(c, W, H, small) {
    const a = clamp(rv.t / rv.dur, 0, 1), calm = st.calm, q = shelf[rv.i]._q || L.cell(rv.i);
    const cx = W / 2, cy = H * .43, S = Math.min(W * .4, H * .27, 190);
    const fade = clamp(a / .12, 0, 1) * clamp((1 - a) / .06, 0, 1);
    c.fillStyle = `rgba(8,10,30,${.72 * fade})`; c.fillRect(0, 0, W, H);
    const e = easeOut(a / .15), bx = lerp(q.x, cx, e), byy = lerp(q.y, cy + S * .3, e), bs = lerp(q.s, S, e);
    const k = clamp((a - .15) / .35, 0, 1), rot = calm || k <= 0 || k >= 1 ? 0 : Math.sin(rv.t * 34) * .13 * Math.sin(k * Math.PI), jy = calm ? 0 : Math.abs(Math.sin(rv.t * 17)) * -6 * Math.sin(k * Math.PI);
    const lid = clamp((a - .5) / .12, 0, 1), fgl = clamp((a - .56) / .16, 0, 1);
    if (lid > 0) {
      const gl = c.createRadialGradient(cx, cy - S * .1, S * .05, cx, cy - S * .1, S * 1.25);
      gl.addColorStop(0, rv.sec ? `rgba(253,224,71,${.55 * lid * fade})` : `rgba(255,255,255,${.38 * lid * fade})`); gl.addColorStop(1, 'rgba(255,255,255,0)');
      c.fillStyle = gl; c.fillRect(0, 0, W, H);
    }
    if (rv.sec && lid > 0) {
      // ゆっくり回る光のすじ（点滅はしない）
      c.save(); c.translate(cx, cy - S * .2); c.rotate(calm ? 0 : T * .22); c.globalAlpha = .2 * lid * fade; c.fillStyle = '#fde68a';
      for (let i = 0; i < 12; i++) { c.rotate(Math.PI / 6); c.beginPath(); c.moveTo(0, 0); c.lineTo(-S * .13, -S * 1.5); c.lineTo(S * .13, -S * 1.5); c.closePath(); c.fill(); }
      c.restore();
      if (!calm) for (let i = 0; i < 8; i++) { const an = T * .7 + i * Math.PI / 4, rr = S * (.75 + .08 * Math.sin(T * 2 + i)); c.globalAlpha = .9 * fgl * fade; c.fillStyle = i % 2 ? '#fde047' : '#fff'; star(c, cx + Math.cos(an) * rr, cy - S * .2 + Math.sin(an) * rr * .7, S * .045, 4, .32, an); c.fill(); }
      c.globalAlpha = 1;
    }
    if (fgl > 0) { const eb = calm ? fgl : easeBack(fgl), fs = S * (.55 + .5 * eb), fy = lerp(byy + bs * .1, byy - bs * .36, eb); c.globalAlpha = fade; fig(c, kindOf(rv.it), cx, fy, fs, false); c.globalAlpha = 1; rv._fx = cx; rv._fy = fy - fs * .5; rv._fs = fs; }
    drawBox(c, bx, byy + jy, bs, rv.i + boxNo, rot, lid, fade < 1 && a > .5 ? fade : 1);
    if (fgl >= .6 && rv.info) {
      const ty = byy + S * .78;
      if (rv.sec) { c.font = `900 ${small ? 24 : 32}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.globalAlpha = fade; c.shadowColor = '#b45309'; c.shadowBlur = 12; c.fillStyle = '#fde047'; c.fillText('シークレット！', cx, cy - S * 1.02); c.shadowBlur = 0; c.globalAlpha = 1; }
      const txt = rv.sec ? `${D.secret}　${nf(opened)}個めで出た` : nameOf(rv.it) + (rv.info.isNew ? '　★はじめて' : `　${rv.info.count}個め（だぶり）`);
      if (fade > .5) pill(c, W, H, txt, cx, ty, 'c', rv.sec ? '#78350f' : rv.info.isNew ? '#065f46' : '#334155', small ? 13 : 15, rv.sec ? 'rgba(253,230,138,.97)' : rv.info.isNew ? 'rgba(209,250,229,.97)' : 'rgba(241,245,249,.95)');
    }
  }
  function burst(x, y, n, cols, stars) { if (st.calm) return; for (let i = 0; i < n; i++) { const a = Math.random() * 6.283, v = 40 + Math.random() * 130; SP.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 30, life: 1, c: cols[i % cols.length], st: stars && i % 2 === 0, r: 4 + Math.random() * 4 }); } }
  function confetti(n, gold) { if (st.calm) return; const W = mcv.clientWidth || 600, cols = gold ? ['#fde047', '#fbbf24', '#fef3c7', '#f59e0b'] : ['#f472b6', '#fbbf24', '#34d399', '#60a5fa', '#c084fc', '#fb7185', '#fef08a']; for (let i = 0; i < n; i++) CONF.push({ x: Math.random() * W, y: -20 - Math.random() * 240, vx: (Math.random() - .5) * 60, vy: 80 + Math.random() * 130, r: Math.random() * 6.28, vr: (Math.random() - .5) * 8, s: 4 + Math.random() * 5, c: cols[i % cols.length], life: 1 }); }
  function addFly(it, x, y, s) { if (!L) return; const idx = it, q = L.slot(idx); if (st.calm) { pulse[idx] = 1; return; } FLY.push({ k: kindOf(it), idx, x0: x, y0: y, x1: q.x, y1: q.y, s0: s, s1: q.s * .92, t: 0, dur: .42 }); }

  // ---------- 開ける ----------
  const toastEl = $('rbToast'); let toastT = -1;
  function toast(s, sec) { toastEl.textContent = s; toastEl.classList.add('show'); toastT = T + (sec || 2); }
  function nextIdx() { let i = shelf.findIndex(x => !x.open); if (i < 0) { refill(auto.mode && auto.delay < .08 || st.calm); i = 0; } return i; }
  function events(ev) {
    if (ev.compA) { confetti(140, false); blip('sec'); toast(`🎉 コンプリート！ ${nf(opened)}個め・${nf(opened * st.price)}円`, 4); }
    else if (ev.compN) toast(`ノーマル全種そろった！（${nf(opened)}個め）`, 2.6);
  }
  function openAt(i, full) {
    const cell = shelf[i]; if (!cell || cell.open) return false;
    cell.open = true; const it = cell.it, sec = it === st.kinds;
    if (full || sec) { rv = { i, it, sec, t: 0, dur: st.calm ? (sec ? 1.6 : .8) : sec ? (full ? 3.8 : 2.8) : 1.7, info: null, full }; if (!st.calm) blip('shake'); }
    else {
      const ev = commit(it); cell.pop = 1; blip(ev.isNew ? 'new' : 'pop');
      const q = cell._q || (L && L.cell(i)); if (q && (ev.isNew || FLY.length < 30)) addFly(it, q.x, q.y, q.s * .7); else pulse[it] = 1;
      events(ev);
    }
    return true;
  }
  function stopAuto() { auto.mode = ''; dirty = true; }
  function afterCommit(it) {
    if (auto.mode === 'box') { if (--auto.left <= 0) stopAuto(); }
    else if (auto.mode === 'secret') { if (it === st.kinds) stopAuto(); }
    else if (auto.mode === 'complete') { if (compA) stopAuto(); }
    if (auto.mode && opened >= 30000) { stopAuto(); toast('3万個でとめました', 3); }
  }
  function startAuto(mode) {
    if (rv) finishReveal(); auto.mode = mode; auto.acc = 0; auto.left = mode === 'box' ? shelf.filter(x => !x.open).length || st.boxSize : 0; auto.delay = mode === 'box' ? Math.min(.2, 2.4 / st.boxSize) : .2;
    if (mode === 'complete' && compA) { auto.mode = ''; toast('もうコンプリートしています。「さいしょから」をおしてね', 3); }
    dirty = true;
  }
  function finishReveal() {
    if (!rv) return; const r = rv;
    if (!r.info) { r.info = commit(r.it); events(r.info); }
    addFly(r.it, r._fx || (L ? L.W / 2 : 0), r._fy || (L ? L.H * .4 : 0), r._fs || 60); rv = null; afterCommit(r.it);
  }
  function tick(dt) {
    T += dt; shelfT += dt;
    if (rv) {
      rv.t += dt; const a = rv.t / rv.dur;
      if (!rv.info && (a >= .6 || st.calm)) {
        rv.info = commit(rv.it); const cx = (L ? L.W : 600) / 2, cy = (L ? L.H : 400) * .4;
        if (rv.sec) { burst(cx, cy, 50, ['#fde047', '#fff', '#fbbf24'], true); confetti(90, true); blip('sec'); } else { burst(cx, cy, rv.info.isNew ? 22 : 8, rv.info.isNew ? ['#a7f3d0', '#fff', '#fde68a'] : ['#cbd5e1', '#fff'], rv.info.isNew); blip(rv.info.isNew ? 'new' : 'pop'); }
        events(rv.info);
      }
      if (a >= 1) finishReveal();
    } else if (auto.mode) {
      auto.acc += dt; let g = 0; const lim = st.calm ? 40000 : 600;
      while (auto.mode && !rv && (st.calm || auto.acc >= auto.delay) && g++ < lim) {
        auto.acc -= auto.delay; const i = nextIdx(), it = shelf[i].it; openAt(i, false);
        if (!rv) afterCommit(it);
        if (auto.mode !== 'box') auto.delay = Math.max(.003, auto.delay * .955);
      }
      if (auto.acc > 1) auto.acc = 0;
    }
    shelf.forEach(b => { if (b.pop > 0) b.pop = Math.max(0, b.pop - dt * 5); });
    for (let i = FLY.length - 1; i >= 0; i--) { const f = FLY[i]; f.t += dt; if (f.t >= f.dur) { pulse[f.idx] = 1; FLY.splice(i, 1); } }
    for (let i = 0; i < pulse.length; i++) if (pulse[i] > 0) pulse[i] = Math.max(0, pulse[i] - dt * 3.5);
    for (let i = SP.length - 1; i >= 0; i--) { const p = SP[i]; p.x += p.vx * dt; p.y += p.vy * dt; p.vy += 200 * dt; p.life -= dt * 1.4; if (p.life <= 0) SP.splice(i, 1); }
    const Hh = mcv.clientHeight || 500;
    for (let i = CONF.length - 1; i >= 0; i--) { const p = CONF[i]; p.x += (p.vx + Math.sin(T * 3 + i) * 30) * dt; p.y += p.vy * dt; p.r += p.vr * dt; if (p.y > Hh - 30) p.life -= dt * 2; if (p.life <= 0 || p.y > Hh + 20) CONF.splice(i, 1); }
    if (toastT >= 0 && T > toastT) { toastEl.classList.remove('show'); toastT = -1; }
    if (curveProg < 1) curveProg = Math.min(1, curveProg + dt * (st.calm ? 99 : .9));
    if (barsProg < 1) barsProg = Math.min(1, barsProg + dt * (st.calm ? 99 : 1.4));
    tickHist(dt);
  }

  // ---------- ③ 確率の曲線 ----------
  const ccv = $('rbCurve'), cctx = ccv.getContext('2d'); let curveProg = 0;
  function drawCurve() {
    const [W, H, d] = fit(ccv), c = cctx; c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, W, H);
    const small = W < 480, padL = 36, padR = 14, padT = small ? 54 : 38, padB = 34, gw = W - padL - padR, gh = H - padT - padB;
    const nMax = Math.max(Math.ceil(TH.n99 * 1.07), Math.ceil(st.den * 1.3), 10), X = n => padL + n / nMax * gw, Y = p => padT + (1 - p) * gh;
    c.font = `800 13px ${FONT}`; c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillStyle = '#0f172a'; c.fillText(`シークレットが1つでも出る確率（1/${st.den}・${st.assort ? 'アソート' : 'ばら買い'}）`, 10, 14);
    c.font = `700 11px ${FONT}`; c.fillStyle = '#475569';
    [0, .25, .5, .75, 1].forEach(p => { c.strokeStyle = p === 0 ? '#94a3b8' : '#e2e8f0'; c.lineWidth = 1; c.beginPath(); c.moveTo(padL, Y(p)); c.lineTo(W - padR, Y(p)); c.stroke(); c.textAlign = 'right'; c.fillText(p * 100 + '%', padL - 5, Y(p)); });
    const stepN = [10, 20, 50, 100, 200, 500, 1000, 2000, 5000].find(s => nMax / s <= (small ? 5 : 8)) || 10000;
    c.textAlign = 'center'; for (let n = 0; n <= nMax; n += stepN) { c.fillText(nf(n), X(n), H - padB + 11); c.strokeStyle = '#e2e8f0'; c.beginPath(); c.moveTo(X(n), Y(0)); c.lineTo(X(n), Y(0) + 4); c.stroke(); }
    c.fillText('開けた数（個）→', padL + gw / 2, H - 9);
    const nEnd = nMax * curveProg, pts = Math.max(60, Math.floor(gw));
    if (st.assort) { c.strokeStyle = '#94a3b8'; c.lineWidth = 1.4; c.setLineDash([4, 4]); c.beginPath(); for (let i = 0; i <= pts; i++) { const n = nEnd * i / pts; c.lineTo(X(n), Y(1 - Math.pow(1 - P(), n))); } c.stroke(); c.setLineDash([]); }
    const val = n => { if (!st.assort) return 1 - Math.pow(1 - P(), n); const f = Math.floor(n), a = pAtLeast(f), b = pAtLeast(f + 1); return a + (b - a) * (n - f); };
    c.beginPath(); c.moveTo(X(0), Y(0)); for (let i = 0; i <= pts; i++) { const n = nEnd * i / pts; c.lineTo(X(n), Y(val(n))); } c.lineTo(X(nEnd), Y(0)); c.closePath();
    const ag = c.createLinearGradient(0, padT, 0, H - padB); ag.addColorStop(0, 'rgba(147,51,234,.32)'); ag.addColorStop(1, 'rgba(147,51,234,.04)'); c.fillStyle = ag; c.fill();
    c.strokeStyle = '#7e22ce'; c.lineWidth = 3; c.lineJoin = 'round'; c.beginPath(); for (let i = 0; i <= pts; i++) { const n = nEnd * i / pts; c.lineTo(X(n), Y(val(n))); } c.stroke();
    const mark = (n, p, col, txt, al, dy) => {
      if (n > nEnd) return; const x = X(n), y = Y(p);
      c.strokeStyle = col; c.lineWidth = 1.2; c.setLineDash([3, 3]); c.beginPath(); c.moveTo(x, y); c.lineTo(x, Y(0)); c.stroke(); c.setLineDash([]);
      c.fillStyle = '#fff'; ell(c, x, y, 5.5, 5.5); c.fill(); c.fillStyle = col; ell(c, x, y, 3.6, 3.6); c.fill();
      pill(c, W, H, txt, al === 'r' ? x - 7 : x + 7, y + dy, al, '#fff', small ? 10.5 : 11.5, col);
    };
    const nsx = clamp(st.nSel, 1, nMax);
    if (curveProg >= 1) { c.strokeStyle = '#0f172a'; c.lineWidth = 1.4; c.beginPath(); c.moveTo(X(nsx), padT - 6); c.lineTo(X(nsx), Y(0)); c.stroke(); }
    mark(TH.n50, pAtLeast(TH.n50), '#2563eb', `50%…${nf(TH.n50)}個`, 'r', 15);
    mark(TH.n90, pAtLeast(TH.n90), '#0d9488', `90%…${nf(TH.n90)}個`, 'l', 15);
    mark(TH.n99, pAtLeast(TH.n99), '#be123c', `99%…${nf(TH.n99)}個`, 'r', 15);
    mark(st.den, TH.atDen, '#ea580c', `${nf(st.den)}個で ${pct(TH.atDen)}%`, 'l', 15);
    const ns = clamp(st.nSel, 1, nMax);
    if (curveProg >= 1) { const x = X(ns), y = Y(pAtLeast(ns)); c.fillStyle = '#0f172a'; ell(c, x, y, 4.5, 4.5); c.fill(); pill(c, W, H, `${nf(st.nSel)}個 → ${pct(pAtLeast(st.nSel))}%`, x, padT - 14, 'c', '#fff', 11.5, '#0f172a'); }
    const me = firstSecret || opened;
    if (me > 0 && me <= nMax) { const x = X(me); c.fillStyle = firstSecret ? '#f59e0b' : '#16a34a'; c.beginPath(); c.moveTo(x, Y(0) - 1); c.lineTo(x - 6, Y(0) + 9); c.lineTo(x + 6, Y(0) + 9); c.closePath(); c.fill(); pill(c, W, H, firstSecret ? `あなた ${nf(me)}個めで出た` : `いま ${nf(me)}個`, x, Y(0) - 12, 'c', '#fff', 10.5, firstSecret ? '#b45309' : '#15803d'); }
  }

  // ---------- ④ 1,000人 ----------
  const hcv = $('rbHist'), hctx = hcv.getContext('2d');
  const hist = { T: null, n: 0, nb: 0, binW: 1, cnt: [], disp: [], exp: [], drops: [], spawned: 0, landed: 0, acc: 0, done: false, mean: 0, med: 0, max: 0, within: 0 };
  function sampleFirst(rnd, assort) {
    if (!assort) { const u = 1 - rnd(); return Math.max(1, Math.ceil(Math.log(u) / Math.log(1 - P()))); }
    const q = qBox(); let g = 1; if (q < 1) { const u = 1 - rnd(); g = Math.max(1, Math.ceil(Math.log(u) / Math.log(1 - q))); }
    return (g - 1) * st.boxSize + 1 + Math.floor(rnd() * st.boxSize);
  }
  function startHist(n, rnd) {
    const arr = []; for (let i = 0; i < n; i++) arr.push(sampleFirst(rnd, st.assort));
    const nb = (hcv.clientWidth || 600) < 480 ? 15 : 23, binW = Math.max(1, Math.ceil(TH.n99 / (nb - 1)));
    hist.T = arr; hist.n = n; hist.nb = nb; hist.binW = binW; hist.cnt = new Array(nb).fill(0); hist.disp = new Array(nb).fill(0); hist.drops = []; hist.spawned = 0; hist.landed = 0; hist.acc = 0; hist.done = false;
    hist.exp = []; for (let k = 0; k < nb - 1; k++) hist.exp.push(n * (pNone(k * binW, st.assort) - pNone((k + 1) * binW, st.assort))); hist.exp.push(n * pNone((nb - 1) * binW, st.assort));
    const s = arr.slice().sort((a, b) => a - b); hist.mean = arr.reduce((a, b) => a + b, 0) / n; hist.med = (s[Math.floor((n - 1) / 2)] + s[Math.floor(n / 2)]) / 2; hist.max = s[n - 1]; hist.min = s[0]; hist.within = arr.filter(v => v <= st.den).length;
    histNote();
  }
  const binOf = v => Math.min(hist.nb - 1, Math.floor((v - 1) / hist.binW));
  function tickHist(dt) {
    if (!hist.T) return;
    if (hist.spawned < hist.n) {
      hist.acc += hist.n / 3.4 * dt;
      while (hist.acc >= 1 && hist.spawned < hist.n) { hist.acc--; const k = binOf(hist.T[hist.spawned++]); if (st.calm) { hist.cnt[k]++; hist.landed++; } else hist.drops.push({ k, y: 0, v: .9 + VR() * .5, dx: (VR() - .5) * 2 }); }
      if (st.calm) { while (hist.spawned < hist.n) { hist.cnt[binOf(hist.T[hist.spawned++])]++; hist.landed++; } }
    }
    for (let i = hist.drops.length - 1; i >= 0; i--) { const p = hist.drops[i]; p.v += dt * 3; p.y += dt * p.v; if (p.y >= 1) { hist.cnt[p.k]++; hist.landed++; hist.drops.splice(i, 1); } }
    for (let k = 0; k < hist.nb; k++) hist.disp[k] += (hist.cnt[k] - hist.disp[k]) * Math.min(1, dt * 14);
    if (hist.landed >= hist.n && !hist.done) { hist.done = true; histNote(); }
  }
  function drawHist() {
    const [W, H, d] = fit(hcv), c = hctx; c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, W, H); c.textBaseline = 'middle';
    if (!hist.T) { c.font = `700 14px ${FONT}`; c.textAlign = 'center'; c.fillStyle = '#64748b'; c.fillText('ボタンをおすと、1,000人ぶんの点が落ちてきます', W / 2, H / 2 - 16); for (let i = 0; i < 5; i++) fig(c, i, W / 2 + (i - 2) * 44, H / 2 + 50, 40, false); return; }
    const nb = hist.nb, padL = 10, padR = 10, padT = 66, padB = 40, bw = (W - padL - padR) / nb, gh = H - padT - padB;
    const top = Math.max(1, Math.max.apply(null, hist.exp.concat(hist.cnt))) * 1.2;
    c.font = `800 13px ${FONT}`; c.textAlign = 'left'; c.fillStyle = '#0f172a'; c.fillText(`${nf(hist.landed)}人ぶん：何個めで初めて出たか`, 10, 14);
    c.font = `700 11px ${FONT}`; c.fillStyle = '#64748b'; c.fillText('棒＝その個数で出た人数　横線＝計算どおりならこのくらい', 10, 31);
    c.strokeStyle = '#cbd5e1'; c.lineWidth = 1; c.beginPath(); c.moveTo(padL, H - padB); c.lineTo(W - padR, H - padB); c.stroke();
    for (let k = 0; k < nb; k++) {
      const x = padL + k * bw, v = hist.disp[k], h = v / top * gh, last = k === nb - 1;
      const g = c.createLinearGradient(0, H - padB - h, 0, H - padB); if (last) { g.addColorStop(0, '#94a3b8'); g.addColorStop(1, '#64748b'); } else { g.addColorStop(0, '#c084fc'); g.addColorStop(1, '#7e22ce'); }
      c.fillStyle = g; rrect(c, x + bw * .1, H - padB - h, bw * .8, h, Math.min(4, bw * .2)); c.fill();
      const eyy = H - padB - hist.exp[k] / top * gh; c.strokeStyle = '#0f172a'; c.lineWidth = 3; c.beginPath(); c.moveTo(x + bw * .04, eyy); c.lineTo(x + bw * .96, eyy); c.stroke(); c.strokeStyle = '#fff'; c.lineWidth = 1.3; c.beginPath(); c.moveTo(x + bw * .04, eyy); c.lineTo(x + bw * .96, eyy); c.stroke();
      if (bw >= 26 || k === 0 || last) { c.font = `800 ${bw >= 26 ? 11 : 10}px ${FONT}`; c.textAlign = 'center'; c.fillStyle = last ? '#475569' : '#6b21a8'; c.fillText(nf(hist.cnt[k]), x + bw / 2, Math.min(H - padB - h, eyy) - 9); }
      c.font = `700 10px ${FONT}`; c.textAlign = 'center'; c.fillStyle = '#475569';
      const every = bw >= 34 ? 1 : bw >= 20 ? 2 : 3;
      if (last) c.fillText('それ以上', x + bw / 2 - (bw < 30 ? 8 : 0), H - padB + 11); else if (k % every === every - 1 && k < nb - 2) c.fillText(nf((k + 1) * hist.binW), x + bw, H - padB + 11);
    }
    c.font = `700 11px ${FONT}`; c.textAlign = 'center'; c.fillStyle = '#64748b'; c.fillText(`← 早く出た　　${nf(hist.binW)}個きざみ　　おそく出た →`, W / 2, H - 9);
    const xOf = v => padL + Math.min(nb - .5, (v - .5) / hist.binW) * bw;
    if (hist.done) { [[hist.med, '#2563eb', 'まん中の人'], [hist.mean, '#ea580c', '平均']].forEach((m, i) => { const x = xOf(m[0]); c.strokeStyle = m[1]; c.lineWidth = 1.6; c.setLineDash([5, 4]); c.beginPath(); c.moveTo(x, padT - 14); c.lineTo(x, H - padB); c.stroke(); c.setLineDash([]); pill(c, W, H, `${m[2]} ${f1(m[0])}個`, x + 4, padT - 22 + i * 19 - 0, 'l', '#fff', 10.5, m[1]); }); }
    if (firstSecret) { const x = xOf(firstSecret); c.fillStyle = '#f59e0b'; c.beginPath(); c.moveTo(x, H - padB - 2); c.lineTo(x - 6, H - padB - 13); c.lineTo(x + 6, H - padB - 13); c.closePath(); c.fill(); pill(c, W, H, `あなた ${nf(firstSecret)}個め`, x, H - padB - 24, 'c', '#fff', 10.5, '#b45309'); }
    hist.drops.forEach(p => { const x = padL + (p.k + .5) * bw + p.dx * bw * .22; c.fillStyle = p.k === nb - 1 ? '#64748b' : '#a855f7'; ell(c, x, 40 + p.y * (H - padB - 44), 2.6, 2.6); c.fill(); });
  }
  function histNote() {
    const el = $('rbHistNote');
    if (!hist.T) { el.textContent = `1,000人が同時に開けはじめて、それぞれ「何個めで初めてシークレットが出たか」を数えます。計算では、平均 ${f1(TH.meanS)}個、まん中の人は ${nf(TH.n50)}個めです。山の形を予想してから、おしてみましょう。`; return; }
    if (!hist.done) { el.textContent = `${nf(hist.n)}人ぶんを集計しています…`; return; }
    el.textContent = `${nf(hist.n)}人のうち、${nf(st.den)}個までに出た人は ${nf(hist.within)}人（計算では約${nf(hist.n * pAtLeast(st.den))}人）。平均は ${f1(hist.mean)}個め（計算 ${f1(TH.meanS)}個）、まん中の人は ${nf(hist.med)}個め（計算 ${nf(TH.n50)}個）。いちばん早い人は ${nf(hist.min)}個め、いちばんおそい人は ${nf(hist.max)}個め（${nf(hist.max * st.price)}円）でした。` + (firstSecret ? `あなたは ${nf(firstSecret)}個めなので、この1,000人の中では早い方から ${nf(hist.T.filter(v => v <= firstSecret).length)}番めくらいです。` : '') + 'おすたびに結果は少し変わります。';
  }

  // ---------- ⑤ コンプリート ----------
  const bcv = $('rbBars'), bctx = bcv.getContext('2d'); let barsProg = 0;
  function barRows() {
    const K = st.kinds, A = SIM.assort, N = st.friends;
    return [
      { t: `ばら買い・ひとりで（ノーマル${K}種）`, v: TH.L.normal, col: '#2563eb' },
      { t: `ばら買い・${N}人で交換（1人あたり）`, v: frPer(N), col: '#0d9488' },
      { t: `ボックス買い・アソート（ノーマル${K}種）`, v: A ? A.meanN : 0, col: '#f59e0b', sim: 1 },
      { t: 'ばら買い・シークレットもふくめて全部', v: TH.L.all, col: '#7e22ce' },
      { t: 'ボックス買い・シークレットもふくめて全部', v: A ? A.meanA : 0, col: '#be185d', sim: 1 },
    ];
  }
  function drawBars() {
    const [W, H, d] = fit(bcv), c = bctx; c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, W, H); c.textBaseline = 'middle';
    const rows = barRows(), small = W < 480, padT = 30, rh = (H - padT - 6) / rows.length, mx = Math.max.apply(null, rows.map(r => r.v)) || 1, x0 = 12, gw = W - 24;
    c.font = `800 13px ${FONT}`; c.textAlign = 'left'; c.fillStyle = '#78350f'; c.fillText('コンプリートまでの平均の個数（1人あたり）', 10, 14);
    rows.forEach((r, i) => {
      const y = padT + i * rh, bh = Math.min(22, rh * .42), w = Math.max(3, r.v / mx * gw * easeOut(barsProg));
      c.font = `800 ${small ? 11.5 : 12.5}px ${FONT}`; c.textAlign = 'left'; c.fillStyle = '#334155'; c.fillText(r.t, x0, y + rh * .22);
      c.fillStyle = '#fde68a'; rrect(c, x0, y + rh * .44, gw, bh, 6); c.fill();
      c.fillStyle = r.col; rrect(c, x0, y + rh * .44, w, bh, 6); c.fill();
      const txt = r.v ? `約${f1(r.v)}個・約${nf(r.v * st.price)}円` : '計算中…'; c.font = `800 ${small ? 11.5 : 12.5}px ${FONT}`; const tw = c.measureText(txt).width;
      if (w > tw + 14) { c.fillStyle = '#fff'; c.textAlign = 'right'; c.fillText(txt, x0 + w - 7, y + rh * .44 + bh / 2 + .5); } else { c.fillStyle = '#0f172a'; c.textAlign = 'left'; c.fillText(txt, x0 + w + 6, y + rh * .44 + bh / 2 + .5); }
    });
  }
  function barsNote() {
    const K = st.kinds, N = st.friends, A = SIM.assort, one = TH.L.normal, fr = frPer(N);
    let s = `ノーマル${K}種をばら買いでそろえるには、ひとりだと平均 約${f1(one)}個（約${nf(one * st.price)}円）。とちゅうでシークレットが出た分も数えるので、式の 約${f1(TH.L.normalOnly)}個より少し多くなります。`;
    s += N > 1 ? `${N}人でだぶりを交換すると、1人あたり 約${f1(fr)}個（約${nf(fr * st.price)}円）で、約${f1(one - fr)}個少なくなります。` : '人数をふやすと、だぶりを交換できるので、1人あたりの個数が少なくなります。';
    if (A) s += `アソートのボックス買いなら、ノーマルは平均 約${f1(A.meanN)}個（1ボックス${st.boxSize}個）でそろいます。シークレットもふくめて全部そろえるには、ばら買いで平均 約${f1(TH.L.all)}個、ボックス買いで平均 約${f1(A.meanA)}個です。`;
    $('rbBarsNote').textContent = s;
  }

  // ---------- 表示 ----------
  function luck() {
    if (firstSecret) { const x = pAtLeast(firstSecret); return { b: `運がいい方から約${pct(x)}%`, s: `${nf(firstSecret)}個めで出た。1,000人いたら、ここまでに出すのは約${nf(x * 1000)}人` }; }
    if (opened > 0) { const y = pNone(opened, st.assort); return { b: 'まだ出ていません', s: `${nf(opened)}個開けて出ない人は約${pct(y)}%（1,000人中 約${nf(y * 1000)}人）。めずらしくありません` }; }
    return { b: '—', s: 'シークレットが出ると、運がいい方から何%かがわかります' };
  }
  function ui() {
    dirty = false; const K = st.kinds, dp = dupes(), lk = luck();
    $('rbOpened').textContent = nf(opened) + '個'; $('rbOpenedS').textContent = `${nf(boxNo)}ボックスめ（1ボックス${st.boxSize}個）`;
    $('rbSpent').textContent = nf(opened * st.price) + '円'; $('rbSpentS').textContent = `1個 ${nf(st.price)}円 × ${nf(opened)}個`;
    $('rbDup').textContent = nf(dp) + '個'; $('rbDupS').textContent = opened ? `開けた数の${pct(dp / opened)}%（${nf(dp * st.price)}円ぶん）` : '同じ種類の2個めからを数えます';
    $('rbGot').textContent = `${distinct} / ${K + 1}`; $('rbGotS').textContent = compA ? `${nf(compA)}個めでコンプリート` : compN ? `ノーマルは${nf(compN)}個めでそろった` : `ノーマル${K}種＋シークレット1種`;
    $('rbSecN').textContent = nf(secretN) + '個'; $('rbSecS').textContent = firstSecret ? `${nf(firstSecret)}個めで初めて出た` : opened ? `ここまでに1つでも出る確率は${pct(pAtLeast(opened))}%` : `1個で出る確率は${pct(P())}%`;
    $('rbLuck').textContent = lk.b; $('rbLuckS').textContent = lk.s;
    let note;
    if (!opened) note = `まだ開けていません。たなの箱をタップするか、「1個開ける」をおしてみましょう。シークレットは 1/${st.den}（設定）です。`;
    else {
      note = `${nf(opened)}個開けて、${nf(opened * st.price)}円。図鑑は ${distinct}/${K + 1}種で、だぶりは${nf(dp)}個です。`;
      const sm = curSim();
      if (compA && sm) { const fq = fracLE(sm.sA, compA); note += `コンプリートは${nf(compA)}個め。計算上の平均は約${f1(st.assort ? sm.meanA : TH.L.all)}個で、あなたは早い方から約${pct(fq)}%です。`; }
      else if (firstSecret) note += `シークレットは${nf(firstSecret)}個めで出ました（平均は${f1(TH.meanS)}個）。`;
      else note += `シークレットはまだ出ていません。${nf(opened)}個までに1つでも出る確率は${pct(pAtLeast(opened))}%です。`;
    }
    $('rbNote').textContent = note;
    const busy = !!auto.mode;
    ['rbOne', 'rbBox', 'rbSec', 'rbComp'].forEach(id => { $(id).disabled = busy; }); $('rbStop').style.display = busy ? '' : 'none';
    $('rbBox').textContent = `🧺 1ボックス（${shelf.filter(x => !x.open).length || st.boxSize}個）まとめて開ける`;
    $('rbSnd').textContent = st.snd ? '🔊 音：オン' : '🔇 音：オフ'; $('rbSnd').setAttribute('aria-pressed', st.snd ? 'true' : 'false');
  }
  function staticUi() {
    const K = st.kinds, p = P(), B = st.boxSize;
    let s;
    if (!st.assort) s = `<b>ばら買い</b>：1個ごとに、シークレットが 1/${st.den}（約${pct(p)}%）、ノーマルは${K}種のどれも同じ確率（1種あたり約${pct((1 - p) / K)}%）で出ます。前に何が出たかは、次の1個に関係しません。`;
    else {
      s = `<b>アソート</b>：1ボックス（${B}個）に、` + (B >= K ? `ノーマル${K}種が1つずつ` + (B > K ? `と、だぶり${B - K}個` : '') : `ノーマル${K}種のうち、ちがう${B}種`) + `が入ります。シークレットが入っているボックスは、${B} × 1/${st.den} ＝ 約${pct(qBox())}%（${f1(1 / qBox())}ボックスに1つのわりあい）。`;
      s += replEff() ? '入っているときは、ノーマル1つと入れかわります（そのボックスは1種足りなくなることがあります）。' : '入っているときは、だぶりの枠に入ります（ノーマルは全種そろったままです）。';
      if (!st.replace && B <= K) s += '※ 1ボックスの個数が種類の数以下で、だぶりの枠がないので、入れかわる方式で計算しています。';
    }
    s += ' 確率・値段・個数はすべて設定（めやす）で、実際の商品の数字ではありません。';
    $('rbSetNote').innerHTML = s;
    $('rbCurveNote').textContent = `${nf(st.nSel)}個開けて、シークレットが1つでも出る確率は ${pct(pAtLeast(st.nSel))}%（${nf(st.nSel * st.price)}円）。` +
      `1/${st.den} を ${nf(st.den)}個開けても ${pct(TH.atDen)}%で、かならずではありません` + (st.assort ? `（ばら買いなら ${pct(TH.atDenLoose)}%。グラフの点線）。` : '。') +
      `50%をこえるのは ${nf(TH.n50)}個（${nf(TH.n50 * st.price)}円）、90%は ${nf(TH.n90)}個（${nf(TH.n90 * st.price)}円）、99%は ${nf(TH.n99)}個（${nf(TH.n99 * st.price)}円）です。`;
    $('rbFrV').textContent = st.friends + '人';
    barsNote(); histNote();
    document.querySelectorAll('#rbPre button').forEach(b => b.classList.toggle('on', b.dataset.id === st.preset));
    document.querySelectorAll('#rbKinds button').forEach(b => b.classList.toggle('on', +b.dataset.v === st.kinds));
    document.querySelectorAll('#rbDen button').forEach(b => b.classList.toggle('on', +b.dataset.v === st.den));
    $('lRep').style.opacity = st.assort ? 1 : .5; $('cRep').disabled = !st.assort;
  }
  function syncInputs() {
    $('nKinds').value = st.kinds; $('nDen').value = st.den; $('nPrice').value = st.price; $('nBox').value = st.boxSize; $('cAssort').checked = st.assort; $('cRep').checked = st.replace; $('cCalm').checked = st.calm;
    $('kN').max = Math.max(50, Math.ceil(TH.n99 * 1.07)); $('kN').value = clamp(st.nSel, 1, +$('kN').max); $('nN').value = st.nSel; $('kFr').value = st.friends;
  }
  function rebuild(sync) {
    st.kinds = clamp(Math.round(st.kinds) || 2, 2, MAXK); st.den = clamp(Math.round(st.den) || 2, 2, 1000); st.boxSize = clamp(Math.round(st.boxSize) || 1, 1, 24); st.price = clamp(Math.round(st.price) || 1, 1, 100000);
    theory(); resetPlay(); hist.T = null; curveProg = 0; barsProg = 0;
    clearTimeout(simTimer); if (sync) runSims(); else { SIM.assort = null; SIM.loose = null; simTimer = setTimeout(() => { runSims(); staticUi(); }, 60); }
    syncInputs(); staticUi(); ui();
  }
  function setSel(v) { st.nSel = clamp(Math.round(+v) || 1, 1, 20000); $('nN').value = st.nSel; $('kN').value = clamp(st.nSel, 1, +$('kN').max); staticUi(); }

  // ---------- 入力 ----------
  D.presets.forEach(p => { const b = document.createElement('button'); b.type = 'button'; b.dataset.id = p.id; b.textContent = p.label; b.addEventListener('click', () => { st.preset = p.id; st.kinds = p.kinds; st.den = p.den; st.boxSize = p.box; st.assort = p.assort; st.replace = p.replace; st.nSel = p.den; rebuild(); }); $('rbPre').appendChild(b); });
  [6, 8, 12].forEach(v => { const b = document.createElement('button'); b.type = 'button'; b.dataset.v = v; b.textContent = v + '種'; b.addEventListener('click', () => { st.kinds = v; st.preset = ''; rebuild(); }); $('rbKinds').insertBefore(b, $('rbKinds').querySelector('.num')); });
  [72, 96, 144].forEach(v => { const b = document.createElement('button'); b.type = 'button'; b.dataset.v = v; b.textContent = '1/' + v; b.addEventListener('click', () => { st.den = v; st.nSel = v; st.preset = ''; rebuild(); }); $('rbDen').insertBefore(b, $('rbDen').querySelector('.num')); });
  const bindNum = (id, key, after) => $(id).addEventListener('change', e => { st[key] = +e.target.value; st.preset = ''; if (after) after(); rebuild(); });
  bindNum('nKinds', 'kinds'); bindNum('nDen', 'den', () => { st.nSel = clamp(Math.round(st.den) || 2, 2, 1000); }); bindNum('nBox', 'boxSize');
  $('nPrice').addEventListener('change', e => { st.price = clamp(Math.round(+e.target.value) || 1, 1, 100000); e.target.value = st.price; staticUi(); ui(); });
  $('cAssort').addEventListener('change', e => { st.assort = e.target.checked; st.preset = ''; rebuild(); });
  $('cRep').addEventListener('change', e => { st.replace = e.target.checked; st.preset = ''; rebuild(); });
  $('cCalm').addEventListener('change', e => { st.calm = e.target.checked; });
  if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { st.calm = e.matches; $('cCalm').checked = st.calm; });
  $('kN').addEventListener('input', e => setSel(e.target.value)); $('nN').addEventListener('change', e => setSel(e.target.value));
  $('kFr').addEventListener('input', e => { st.friends = clamp(+e.target.value, 1, 8); barsProg = 0; staticUi(); });
  $('rbOne').addEventListener('click', () => { if (auto.mode) return; if (rv) finishReveal(); openAt(nextIdx(), true); $('rbStage').scrollIntoView({ block: 'nearest', behavior: st.calm ? 'auto' : 'smooth' }); });
  $('rbBox').addEventListener('click', () => startAuto('box'));
  $('rbSec').addEventListener('click', () => startAuto('secret'));
  $('rbComp').addEventListener('click', () => startAuto('complete'));
  $('rbStop').addEventListener('click', () => stopAuto());
  $('rbReset').addEventListener('click', () => { resetPlay(); ui(); toast('さいしょからにしました', 1.6); });
  $('rbSnd').addEventListener('click', () => { st.snd = !st.snd; if (st.snd) blip('new'); ui(); });
  $('rbSim').addEventListener('click', () => startHist(1000, Math.random));
  mcv.addEventListener('click', e => {
    if (auto.mode || !L) return;
    if (rv) { if (rv.t / rv.dur > .62) finishReveal(); return; }
    const r = mcv.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
    for (let i = 0; i < shelf.length; i++) { const b = shelf[i]; if (b.open) continue; const q = L.cell(i); if (Math.abs(x - q.x) <= q.s * .52 && Math.abs(y - q.y) <= q.s * .56) { openAt(i, true); return; } }
    if (y < L.colTop && !shelf.some(b => !b.open)) refill(false);
  });

  // ---------- シェア ----------
  function shareText() {
    const base = `1/${st.den}のシークレットは、${nf(st.den)}個開けても出る確率は約${pct(TH.atDen)}%。`;
    if (!opened) return `📦ランダムボックスでシークレットが出る確率は？ ${base}50%をこえるのは${nf(TH.n50)}個、90%は${nf(TH.n90)}個でした。`;
    return `📦ランダムボックスを${nf(opened)}個開けたら、シークレット${nf(secretN)}個・だぶり${nf(dupes())}個・${nf(opened * st.price)}円（シミュレーション）。${base}`;
  }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); toast('コピーしました', 1.6); } catch (e) { toast('コピーできませんでした', 1.6); } });

  // ---------- はじめる ----------
  function drawAll(force) { if (force || onScreen(mcv)) drawMain(); if (force || onScreen(ccv)) drawCurve(); if (force || onScreen(hcv)) drawHist(); if (force || onScreen(bcv)) drawBars(); }
  let lastT = 0;
  function loop(ts) { const dt = Math.min(.05, (ts - lastT) / 1000 || 0); lastT = ts; tick(dt); if (dirty) ui(); drawAll(false); requestAnimationFrame(loop); }
  rebuild(false); drawAll(true);
  requestAnimationFrame(ts => { lastT = ts; requestAnimationFrame(loop); });
  window.addEventListener('resize', () => drawAll(true));
  window.__t = {
    set(o) {
      o = o || {};
      if (o.kinds != null) st.kinds = +o.kinds; if (o.boxSize != null) st.boxSize = +o.boxSize; if (o.price != null) st.price = +o.price;
      if (o.pSecret != null) st.den = Math.round(1 / +o.pSecret); if (o.den != null) st.den = +o.den;
      if (o.assort != null) st.assort = !!o.assort; if (o.replace != null) st.replace = !!o.replace; if (o.calm != null) st.calm = !!o.calm; if (o.friends != null) st.friends = clamp(+o.friends, 1, 8); if (o.n != null) st.nSel = +o.n;
      st.preset = ''; rebuild(true); shelfT = 9; curveProg = 1; barsProg = 1; drawAll(true); return this.s;
    },
    open(n) { if (rv) finishReveal(); auto.mode = ''; n = Math.max(1, Math.floor(n || 1)); for (let i = 0; i < n; i++) { const j = nextIdx(); shelf[j].open = true; commit(shelf[j].it); } shelfT = 9; ui(); drawAll(true); return summary(); },
    reset() { resetPlay(); shelfT = 9; ui(); drawAll(true); return summary(); },
    tap(i) { if (rv) finishReveal(); const j = i == null ? nextIdx() : i; return openAt(j, true); },
    auto(mode) { startAuto(mode); return auto.mode; },
    pAtLeastOne(n, assort) { return pAtLeast(n, assort); },
    nFor(target, assort) { return nFor(target, assort); },
    expectSecret() { return { loose: st.den, assort: meanSecret(true), current: TH.meanS, median: TH.n50 }; },
    expectComplete() {
      if (!SIM.assort) runSims(); const A = SIM.assort;
      return { mode: st.assort ? 'assort' : 'loose', normal: st.assort ? A.meanN : TH.L.normal, all: st.assort ? A.meanA : TH.L.all, harmonic: TH.L.harmonic, coupon: TH.L.normalOnly,
        loose: { normalOnly: TH.L.normalOnly, normal: TH.L.normal, all: TH.L.all }, assort: { normal: A.meanN, all: A.meanA, trials: A.trials }, friendsPerPerson: frPer(st.friends), friends: st.friends };
    },
    dixie(K, N) { return dixie(K, N); },
    box(seed, assort) { return makeBox(seed == null ? Math.random : rng(seed), assort == null ? st.assort : assort); },
    sim(trials, seed, assort) { const r = simulate(trials || 10000, assort == null ? st.assort : assort, seed == null ? Math.random : rng(seed)); return { trials: r.trials, assort: r.assort, meanSecret: r.meanS, medianSecret: r.medS, meanNormal: r.meanN, medianNormal: r.medN, meanAll: r.meanA, medianAll: r.medA, mean: r.meanA, median: r.medA }; },
    hist(seed) { startHist(1000, seed == null ? Math.random : rng(seed)); while (hist.spawned < hist.n) { hist.cnt[binOf(hist.T[hist.spawned++])]++; hist.landed++; } hist.drops = []; hist.disp = hist.cnt.slice(); hist.done = true; histNote(); drawAll(true); return { n: hist.n, binW: hist.binW, cnt: hist.cnt.slice(), exp: hist.exp.map(v => Math.round(v * 10) / 10), mean: hist.mean, median: hist.med, max: hist.max, within: hist.within }; },
    step(s) { const n = Math.max(1, Math.round(s * 60)), dt = s / n; for (let i = 0; i < n; i++) tick(dt); if (dirty) ui(); drawAll(true); return this.s; },
    get s() {
      return Object.assign(summary(), { st: Object.assign({}, st), p: P(), qBox: qBox(), replaceEff: replEff(), got: got.slice(), shelf: shelf.map(b => b.open ? -1 : b.it), reveal: rv ? { i: rv.i, it: rv.it, sec: rv.sec, a: rv.t / rv.dur } : null, auto: auto.mode,
        n50: TH.n50, n90: TH.n90, n99: TH.n99, atDen: TH.atDen, meanSecret: TH.meanS, fly: FLY.length, sparks: SP.length, confetti: CONF.length, toast: toastEl.textContent, luck: luck(), note: $('rbNote').textContent, share: shareText(), simReady: !!SIM.assort,
        hist: hist.T ? { landed: hist.landed, done: hist.done, drops: hist.drops.length } : null });
    },
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


def data_json():
    return json.dumps(dict(kinds=KINDS, secret=SECRET_NAME, price=PRICE0,
                           presets=[dict(id=i, label=l, kinds=k, den=d, box=b, assort=a, replace=r) for i, l, k, d, b, a, r in PRESETS]),
                      ensure_ascii=False, separators=(",", ":"))


def build():
    url = f"{BASE}/sims/{SLUG}/"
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
<meta property="og:title" content="{esc(OG_T.replace(chr(10), ''))}">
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
    <p class="rb-note" style="font-weight:400">{esc(NOTE)}</p>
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

<script>{JS.replace("__DATA__", data_json())}</script>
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
    for d_ in DENS:
        p_ = 1 / d_
        print(f"  1/{d_}: {d_}個で {pc(p_at_least(p_, d_))}%  50%={n_for(p_, .5)}個 90%={n_for(p_, .9)}個 99%={n_for(p_, .99)}個  平均 {d_}個")
    for K_, d_ in PAIR:
        a_, b_, c_ = loose_expect(K_, 1 / d_)
        i_ = loose_all_integral(K_, 1 / d_)
        assert abs(i_ - c_) < 1e-3 * c_, (i_, c_)
        print(f"  {K_}種・1/{d_}: K×H_K={a_:.4f}  ノーマル全種（シークレットの分も数える）={b_:.4f}  全部={c_:.4f}（積分の式 {i_:.4f}）")
    # シミュレーション（2万回）と式の照合
    s_ = simulate(20000, 12, 12, 1 / 144, False, True, 1)
    print(f"  ばら買い 12種・1/144 2万回: シークレット平均 {s_['meanS']:.2f}（式 144） 中央値 {s_['medS']}（式 100） ノーマル全種 {s_['meanN']:.2f}（式 {L12[1]:.2f}） 全部 {s_['meanA']:.2f}（式 {L12[2]:.2f}）")
    assert abs(s_["meanS"] - 144) < 4 and abs(s_["meanN"] - L12[1]) < .5 and abs(s_["meanA"] - L12[2]) < 4
    a_ = simulate(20000, 12, 12, 1 / 144, True, True, 2)
    print(f"  アソート 12個入り・入れかわる 2万回: シークレット平均 {a_['meanS']:.2f}（式 1/p−(B−1)/2 = {144 - 5.5}） ノーマル全種 {a_['meanN']:.2f} 全部 {a_['meanA']:.2f}")
    assert abs(a_["meanS"] - 138.5) < 4
    rnd_ = random.Random(3)
    for _ in range(20000):
        b_ = make_box(rnd_, 6, 8, 1 / 96, True, False)
        assert set(range(6)) <= set(b_) and len(b_) == 8
        b_ = make_box(rnd_, 12, 12, 1 / 144, True, True)
        assert len(b_) == 12 and (set(b_) == set(range(12)) or (12 in b_ and len(set(b_)) == 12))
    print("  アソートの箱 2万個ずつ: 6種8個入り（だぶり枠）はノーマル全種入り／12種12個入りは全種 または シークレット＋11種 を確認")
    for N_ in (1, 2, 3, 4, 6):
        print(f"  友だち{N_}人（12種）: 合計 {dixie(12, N_):.2f} 1人あたり {dixie(12, N_) / N_:.2f}")
    # 友だち交換の式をシミュレーションで照合（12種・3人）
    rnd_ = random.Random(5); tot_ = 0
    for _ in range(20000):
        cnt_ = [0] * 12; n_ = 0; ok_ = 0
        while ok_ < 12:
            k_ = rnd_.randrange(12); cnt_[k_] += 1; n_ += 1
            if cnt_[k_] == 3: ok_ += 1
        tot_ += n_
    print(f"  友だち3人のシミュレーション 2万回: 合計の平均 {tot_ / 20000:.2f}（式 {dixie(12, 3):.2f}）")
    assert abs(tot_ / 20000 - dixie(12, 3)) < .6
