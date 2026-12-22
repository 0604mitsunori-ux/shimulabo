# -*- coding: utf-8 -*-
"""カレーを作るだけのシミュレーター（2026-12-22・リクエスト「カレーを作るだけのゲーム」）
   sims/curry-tsukuru/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_curry_tsukuru.py
   ① 切る（なぞった線で多角形を本当に分割）② 玉ねぎをいためる（水分→褐変）③ 水 ④ 煮る（球の熱伝導＋軟化の一次反応）
   ⑤ 火を止めてルウ（糊化・だま）⑥ もりつけ（ねばりのある流れ）→ 食べた人のひとこと・5本のグラフ・名前・画像保存・レシピ帳（端末内だけ）
   実験：じゃがいもの大きさ 1倍・2倍・3倍 を、断面の温度の色でならべて比べる。
   出どころのある数字は SRC（REFS で確かめたもの）。それ以外の定数 K・具材の寸法・味の点数は、このページで決めた設定（めやす）。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "curry-tsukuru"
NAME = "カレーを作るだけのシミュレーター"
CAT = "あそぶ・実験"
REQ = "カレーを作るだけのゲーム"   # 読者のリクエスト（原文のまま）
TITLE = "カレーを作るだけのゲーム｜切る・いためる・煮る・もりつけ。じゃがいもの大きさで火の通りが変わる｜シミュラボ"
DESC = ("カレーを作るだけの無料ゲーム。指でなぞった線で具が切れて、玉ねぎは火かげんで透明からあめ色、こげへと色が変わります。"
        "水を入れて煮て、あくを取り、火を止めてルウを溶かし、好きな形のごはんにもりつけ。具の大きさや火かげんが、固さ・甘み・とろみに出ます。"
        "できたカレーは名前をつけて画像で保存。じゃがいもの大きさと火の通る時間を断面の色で比べる実験と、安全な温度・保存のしかたも出典つきで解説。")
OG_T = "カレーを作るだけの\nゲーム"
OG_D = "切って、いためて、煮て、もりつけるだけ。でも、切り方と火かげんが、ちゃんと味に出る。きみのカレーに、名前をつけよう。"
H1 = "カレーを作るだけの<br>シミュレーター"
LEAD = ("切って、いためて、煮て、もりつけるだけ。でも、切り方と火かげんが、ちゃんと味に出ます。")
NOTE = ("じゃがいもに火が通る速さは、調理科学の論文の数字と、熱の伝わり方の式で計算しています。安全な温度と保存のしかたは、厚生労働省・農林水産省の資料で確かめました。"
        "味の点数や、いためる速さなどは、このページで決めた設定（めやす）です。"
        "本物の料理で火や包丁を使うときは、かならず大人といっしょに。")

# ---------- 出どころのある数字（REFS で確かめたもの） ----------
SRC = dict(
    ALPHA=0.111,                       # 球形のじゃがいもの熱拡散率 cm2/min（日本食品工業学会誌 28(4) 1981 の式）
    SOFT=dict(potato=[145, 0.300, 0.87], carrot=[98, 0.275, 0.88], pumpkin=[101, 0.606, 0.94]),   # 活性化エネルギー kJ/mol・99.5℃の軟化の速度定数 /min・最適軟化率（日本家政学会誌 70(6) 2019 Table 1）
    THETA_POTATO=6.8,                  # 同 Table 1：小片のじゃがいもの加熱時間（分）
    SAFE_T=75, SAFE_MIN=1,             # 厚生労働省：中心部 75℃で1分間以上
    GEL_T=62,                          # 食品会社の公式ページ：60〜65℃以上で糊化。そのあいだの値を使う
    ROUX_T=90,                         # 食品会社の公式Q&A：火を止めると90℃くらいまで下がる
)
R_GAS = 8.314e-3
K = dict(
    BOIL=99.5, T0=20,                  # 設定：煮る湯のさいこう温度（論文の表の温度にそろえた）・具のはじめの温度
    FRY_M=0.75, SIM_M=0.6,             # 設定：画面の1秒を、なん分として進めるか（いためる・煮る）
    BLOCK=20, WATER_MAX=1200, WPB=140, # 設定：ルウ1かけ（g）・水の上限（mL）・ルウ1かけに合う水（mL）
    EASY_TOL=22, HARD_TOL=11,          # 設定：おねがいの「ちょうどいい」のはば
    PASS=60, S2=75, S3=90,             # 設定：★1・★2・★3 の点数
)
# 具材（寸法・厚み・色は設定）。soft があるものは「固さ」を計算する
ING = {
    "beef": dict(n="牛肉", g="肉", h=2.4, wall="#a8323a", skin="#e9d2bd", cw="#7a4a30", cs="#8a5a3c", cut=1, meat=1),
    "pork": dict(n="ぶた肉", g="肉", h=2.2, wall="#dd8f8c", skin="#f5e6da", cw="#c39a78", cs="#e0c7a6", cut=1, meat=1),
    "chicken": dict(n="とり肉", g="肉", h=2.4, wall="#efb9a6", skin="#f1d49a", cw="#ead2ae", cs="#d9a45a", cut=1, meat=1),
    "shrimp": dict(n="えび", g="海", h=1.2, cut=0, meat=1, num=9, r=1.25),
    "squid": dict(n="いか", g="海", h=1.0, cut=0, meat=1, num=9, r=1.3),
    "chickpea": dict(n="ひよこ豆", g="豆", h=1.0, cut=0, num=24, r=.55),
    "redbean": dict(n="赤い豆", g="豆", h=1.0, cut=0, num=20, r=.65),
    "potato": dict(n="じゃがいも", g="野菜", h=4.0, wall="#ead08a", skin="#ecd08c", cw="#efc963", cs="#dfb04c", cut=1, soft=1),
    "carrot": dict(n="にんじん", g="野菜", h=3.0, wall="#ef8a35", skin="#df6f1c", cw="#ea7a22", cs="#d8661a", cut=1, soft=1),
    "pumpkin": dict(n="かぼちゃ", g="野菜", h=2.6, wall="#f0a92e", skin="#3f6b3a", cw="#e59a20", cs="#3a5a2c", cut=1, soft=1),
    "eggplant": dict(n="なす", g="野菜", h=3.4, wall="#efe6c0", skin="#46285f", cw="#c9ab6a", cs="#3c2340", cut=1),
    "pepper": dict(n="ピーマン", g="野菜", h=.9, wall="#9ccf62", skin="#3f8a35", cw="#8aa848", cs="#4d7a2c", cut=1),
    "tomato": dict(n="トマト", g="野菜", h=3.2, wall="#e8573f", skin="#cf2f22", cw="#d5482c", cs="#b83320", cut=1),
    "mushroom": dict(n="きのこ", g="野菜", h=.8, cut=0, num=12, r=1.05),
    "okra": dict(n="オクラ", g="野菜", h=.8, cut=0, num=14, r=.75),
}
ONION = dict(n="玉ねぎ", g="野菜", h=3.0, wall="#eef0d2", skin="#f4f1dc", cw="#e8dfae", cs="#e8dfae", cut=1)
# 食べる人（このページだけのキャラクター）。t = [固さ, 甘み, とろみ, こげ, 水っぽさ] のこのみ（0〜100）
WHO = [
    dict(id="kaba", n="モフ", k="かばの", say="大きめの具が ほくほくで、とろっと したのが すき！", t=[52, 58, 58, 0, 24]),
    dict(id="fuku", n="ヨル", k="ふくろうの", say="玉ねぎの あまみが たっぷり出た カレーを、おねがい。", t=[55, 88, 48, 0, 28]),
    dict(id="hari", n="チク", k="はりねずみの", say="さらっとしていて、いもは やわらか〜いのが いいな。", t=[70, 52, 26, 0, 56]),
]


def kT(sp, T):
    e, k, _ = SRC["SOFT"][sp]
    return k * math.exp(-e / R_GAS * (1 / (T + 273.15) - 1 / (99.5 + 273.15)))


def cook(L, Tw=99.5, sp="potato", n=24):
    """一辺 L cm の角切りを直径 L の球とみなし、20℃から Tw の湯へ。中心が75℃になる時間と、中心がちょうどよい固さになる時間（分）"""
    r = L / 2; dr = r / n; al = SRC["ALPHA"]; T = [float(K["T0"])] * n + [Tw]; dt = min(dr * dr / (6.5 * al), 0.05)
    t = 0.0; kt = 0.0; opt = -math.log(1 - SRC["SOFT"][sp][2]); t75 = None
    while t < 600:
        N = T[:]
        N[0] += dt * al * 6 * (T[1] - T[0]) / dr ** 2
        for i in range(1, n):
            N[i] += dt * al * ((T[i + 1] - 2 * T[i] + T[i - 1]) + (T[i + 1] - T[i - 1]) / i) / dr ** 2
        T = N; t += dt; kt += kT(sp, T[0]) * dt
        if t75 is None and T[0] >= 75: t75 = t
        if kt >= opt: return t75, t
    return t75, None


TB = {L: cook(L, n=16) for L in (1, 2, 3, 4)}


def size_table():
    body = "".join(f"<tr><td>{L} cm</td><td>{TB[L][0]:.1f} 分</td><td>{TB[L][1]:.1f} 分</td></tr>" for L in (1, 2, 3, 4))
    return ('<div class="tbl-scroll"><table style="min-width:320px"><thead><tr><th>切った大きさ</th><th>中心が75℃になるまで</th><th>中心が、ちょうどよい固さになるまで</th></tr></thead>'
            f"<tbody>{body}</tbody></table></div>")


def const_table():
    p, c, k = SRC["SOFT"]["potato"], SRC["SOFT"]["carrot"], SRC["SOFT"]["pumpkin"]
    rows = [
        ("じゃがいもの中を熱が進む速さ（熱拡散率）", f"{SRC['ALPHA']} cm²/分", "日本食品工業学会誌（1981）"),
        ("じゃがいもの、やわらかくなる速さ", f"99.5℃で 1分あたり {p[1]:.3f}・活性化エネルギー {p[0]} kJ/mol・ちょうどよい軟化率 {p[2]}", "日本家政学会誌（2019）"),
        ("にんじんの、やわらかくなる速さ", f"{c[1]:.3f}・{c[0]} kJ/mol・{c[2]}", "同上"),
        ("かぼちゃの、やわらかくなる速さ", f"{k[1]:.3f}・{k[0]} kJ/mol・{k[2]}", "同上"),
        ("肉・えび・いかを、もりつけてよい条件", f"中心が {SRC['SAFE_T']}℃以上で {SRC['SAFE_MIN']} 分", "厚生労働省"),
        ("とろみがつきはじめる温度", f"{SRC['GEL_T']}℃（資料の「60〜65℃以上」のあいだ）", "食品会社の公式ページ"),
        ("時間の進み方", f"いためる：1秒＝{K['FRY_M']}分／煮る：1秒＝{K['SIM_M']}分", "設定（めやす）"),
        ("ルウ1かけ", f"{K['BLOCK']} g。水 {K['WPB']} mL で、ふつうのこさ", "設定（めやす）"),
        ("おねがいの「ちょうどいい」のはば", f"やさしい ±{K['EASY_TOL']}／むずかしい ±{K['HARD_TOL']}（0〜100のめもり）", "設定（めやす）"),
        ("★の数", f"{K['PASS']}点で★1・{K['S2']}点で★2・{K['S3']}点で★3", "設定（めやす）"),
        ("具の大きさ・厚み、玉ねぎの色の変わる速さ、火の強さ、5つの味の点数", "ゲームとして遊べるように決めた値", "設定（めやす）"),
    ]
    return ('<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>数字</th><th>出どころ</th></tr></thead><tbody>'
            + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c_}</td></tr>" for a, b, c_ in rows) + "</tbody></table></div>")


FAQ = [
    ("カレーのルウは、なぜ火を止めてから入れるのですか？",
     "煮え立ったなべに入れると、ルウの中の小麦粉のでんぷんが、溶けて広がる前に固まって膜になり、「だま」ができやすいからです。"
     f"食品会社の説明では、火を止めると、なべの中はすぐに{SRC['ROUX_T']}℃くらいまで下がり、溶けやすくなります。溶かしたあとは、もう一度火をつけて煮ると、とろみがつきます。"),
    ("じゃがいもは、大きく切ると、どのくらい火が通りにくいですか？",
     f"大きさが2倍になると、中心まで熱がとどく時間は、およそ4倍になります。このページの計算では、中心が75℃になるまで、1 cm の角切りで {TB[1][0]:.1f} 分、2 cm で {TB[2][0]:.1f} 分、4 cm で {TB[4][0]:.1f} 分です（20℃から、99.5℃の湯に入れたとき）。"),
    ("玉ねぎは、いためると、なぜ甘くなるのですか？",
     "糖そのものがふえるから、ではないようです。玉ねぎを調べた論文では、加熱しても糖の量は変わらないか、へる傾向でした。水分が蒸発して糖がこくなること、やわらかくなること、辛み・刺激のもとがへることなどで、甘みを強く感じると考えられています。"),
    ("肉は、どこまで加熱すれば安全ですか？",
     "厚生労働省は、中心部の温度が75℃で1分間以上、をめやすにしています。このゲームでも、肉・えび・いかの中心がこの条件になるまで、もりつけに進めません。なお、ノロウイルスのおそれがある二枚貝などは、中心部を85〜90℃で90秒以上、とされています。"),
    ("残ったカレーを、なべのまま一晩おいてもよいですか？",
     "やめましょう。カレーで食中毒を起こすウェルシュ菌は、熱に強い「芽胞（がほう）」を作り、ふつうに煮ても生き残ります。農林水産省によると、ふえる温度は約12〜50℃です。早めに食べきり、残すときは浅い容器に小分けして、すばやく冷やして、冷蔵か冷凍にします。"),
    ("作ったカレーの画像やレシピは、どこかに送られますか？",
     "送られません。レシピ帳は、使っている端末のブラウザの中だけにのこります。画像も、端末の中で作って、そのまま保存されます。ブラウザのデータを消すと、レシピ帳も消えます。"),
    ("このゲームのとおりに作れば、本物もおいしくできますか？",
     "味の点数や、いためる時間は、遊びやすいように決めた設定（めやす）です。本物を作るときは、ルウの箱などに書いてある分量と作り方を見て、大人といっしょに作ってください。"),
]
REL = [("ryouri-kumiawase", "🍳", "料理の組み合わせシミュレーター"), ("hotcake-yaku", "🥞", "ホットケーキを焼くゲーム"),
       ("nikuryo-ninzu", "🥩", "肉・魚の量 計算（何人前は何グラム？）"), ("kome-mizu", "🍚", "米の水加減 計算"),
       ("obento-lunch", "🍱", "お弁当シミュレーター"), ("yougan-ondo", "🌋", "溶岩は何度？シミュレーター")]

ARTICLE = f"""
<h2>答え：カレーのできは「切る大きさ・火かげん・ルウを入れるとき」で変わる</h2>
<ul>
<li><b>切る大きさ</b>：大きさが2倍になると、中まで熱がとどく時間は、およそ4倍。大小がまざると、小さいのはくずれ、大きいのは固いままになります。</li>
<li><b>玉ねぎの火かげん</b>：弱めの火で、まぜながらいためると、こげずに色がつき、甘みを強く感じるようになります。</li>
<li><b>ルウを入れるとき</b>：火を止めてから入れると、だまになりにくい。そのあともう一度煮ると、とろみがつきます。</li>
</ul>

<h2>あそび方</h2>
<ol>
<li><b>切る</b>：まな板の具を、指でなぞります。なぞった線のとおりに切れます。</li>
<li><b>いためる</b>：なべの中を指でぐるぐる。玉ねぎの色を見て、好きなところでほかの具を入れます。</li>
<li><b>水を入れる</b>：なべを長おし。はなすと止まります。</li>
<li><b>煮る</b>：うかんできた白っぽい「あく」を、おたまでなぞって取ります。具を軽くタップすると、竹ぐしで固さを調べられます。</li>
<li><b>ルウ</b>：火を止めて、ルウをなべへ。まぜて溶かしたら、弱めの火でもう少し煮ます。</li>
<li><b>もりつけ</b>：ごはんの形をえらび、お皿を長おししてカレーをかけます。</li>
</ol>
<p>「じゆうに作る」には、合格も失敗もありません。「おねがい」では、食べる人のこのみに近づけると★がつきます。むずかしいほうでは、めもりが消えるので、色と竹ぐしだけがたよりです。</p>

<h2>じゃがいもの大きさと、火が通る時間</h2>
<p>熱は、外から中へ、少しずつ伝わります。中心までの道のりが2倍になると、かかる時間は 2×2＝4倍。3倍なら 3×3＝9倍です。計算すると、次のようになります。</p>
{size_table()}
<p>「ちょうどよい固さ」までの時間は、きれいな4倍にはなりません。中心が熱くなってから、やわらかくなるまでにも、時間がかかるからです。論文の表では、ごく小さなじゃがいもでも、99.5℃で {SRC['THETA_POTATO']} 分かかるとされています。</p>
<p>野菜がやわらかくなるのは、おもに80℃以上です。細胞どうしをくっつけている「ペクチン」が、熱で分解されて溶け出すからです。上の実験で、お湯を80℃まで下げると、なかなかやわらかくならないことがわかります。</p>

<h2>とろみの正体は、でんぷんの「糊化（こか）」</h2>
<p>とろみは、ルウの小麦粉にふくまれる<b>でんぷん</b>が、水と熱でのりのように変わる「糊化」でつきます。食品会社の説明では、小麦粉のでんぷんは60〜65℃以上で、しばらく加熱されつづけると糊化します。農畜産業振興機構も、でん粉はおおよそ60度をさかいに糊化がはじまる、と説明しています。</p>
<h3>火を止めてからルウを入れるわけ</h3>
<p>煮え立った中に入れると、ルウの外がわのでんぷんが先に糊化して、膜になってしまいます。中が溶けずにのこったものが「だま」です。火を止めて少し温度を下げ、ゆっくり溶かしてから、もう一度あたためます。</p>

<h2>玉ねぎが甘く感じるわけ</h2>
<p>生の玉ねぎには、糖が6%ほどふくまれています。日本家政学会誌の論文では、加熱しても糖はふえませんでした。それでも甘く感じるのは、次のような理由だと考えられています。</p>
<ul>
<li>水分が蒸発して、糖がこくなる。</li>
<li>組織がこわれてやわらかくなり、甘みを感じやすくなる。</li>
<li>辛みや刺激のもとになる成分がへる。</li>
<li>糖が熱で変化して、甘いかおりが生まれる。</li>
</ul>
<p>ただし、べつの研究では、酸といっしょに加熱すると、フルクタンという成分が分解されて果糖がふえた、という報告もあります。いためすぎて黒くこげると、にがくなります。</p>

<h2>あくの正体</h2>
<p>肉を煮ると出るあくは、溶け出したたんぱく質が熱で固まったものに、脂がまざったものです。牛すね肉のスープを調べた研究では、多くの作り方で、あくの約80%が脂でした。加熱中にあくを取りつづけたスープのほうが、好まれたとも書かれています。</p>

<h2>食中毒をふせぐ、たいせつな温度</h2>
<ul>
<li><b>中心部の温度が75℃で1分間以上</b>：加熱して食べる料理のめやすです（厚生労働省）。</li>
<li><b>二枚貝など</b>は、中心部を85〜90℃で90秒以上（ノロウイルスのおそれがある食品。厚生労働省）。このゲームには、二枚貝は出てきません。</li>
<li><b>じゃがいもの芽と、緑色の皮</b>には、天然の毒素が多くふくまれます。芽は根元からとり、緑色の部分はすべて取りのぞきます。ゆでたときの毒素のへり方は、5〜65%とばらつきが大きいので、火を通せば安心とは考えないでください（農林水産省）。</li>
</ul>

<h2>残ったカレーは、なべのままおかない</h2>
<p>「ひとばん寝かせたカレー」を、部屋の温度でおくのは危険です。カレーで食中毒を起こす<b>ウェルシュ菌</b>は、熱に強い芽胞（がほう）を作り、100℃で加熱しても生き残ります。農林水産省は、次のことをよびかけています。</p>
<ol>
<li>食べきれる量を作り、早めに食べきる。</li>
<li>残すときは、<b>底の浅い容器に小分け</b>にして、すばやく冷まし、すぐに冷蔵庫か冷凍庫へ（ふえる温度は約12〜50℃）。</li>
<li>あたため直すときは、<b>なべの底までかきまぜて</b>、中心までしっかり加熱する。厚生労働省のめやすは75℃以上。それでも芽胞は生き残るので、あたため直しても、長くおいたものは食べない。</li>
<li>時間がたちすぎたもの、少しでもあやしいものは、思い切って捨てる。</li>
</ol>

<h2>火や包丁は、大人といっしょに</h2>
<p>画面の中では失敗してもけがをしませんが、本物の包丁となべはちがいます。包丁を使うとき、火をつけるとき、熱いなべを動かすときは、かならず大人といっしょに。料理の前には手をあらい、生の肉をさわったあとも、もう一度あらいましょう。</p>

<h2>使った数字</h2>
{const_table()}

<h2>このシミュレーターで単純にしていること（めやす）</h2>
<ul>
<li>切った具は、体積と表面積のわりあいが同じ「球」とみなして、熱の伝わり方を計算しています。実験では、一辺と同じ直径の球にしています。</li>
<li>50〜80℃で野菜が一度固くなる「硬化」は、計算に入れていません。</li>
<li>熱が進む速さは、どの具もじゃがいもの数字を使っています。肉やなすなどの、やわらかくなる速さは設定です。</li>
<li>玉ねぎの色は「水分がへる→色がつく」の2段階にした、このページの設定です。本物は、もっと時間がかかることがあります。</li>
<li>味の感じ方は、人によってちがいます。5つのグラフは、味を採点するものではなく、作り方のちがいを見るためのものです。</li>
<li>豆は、水煮（下ゆでしたもの）を使う設定です。</li>
</ul>

<h2>まとめ</h2>
<p>同じ材料でも、切る大きさ、火かげん、ルウを入れるときで、ちがうカレーになります。まずはそろえて切り、玉ねぎをゆっくりいため、火を止めてからルウ。なれたら、わざと大きく切ったり、こがす手前までいためたりして、自分のカレーをさがしてください。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "厚生労働省「家庭でできる食中毒予防の6つのポイント」 " + a("https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/kenkou_iryou/shokuhin/syokuchu/01_00006.html") +
    " （中心部の温度が75℃で1分間以上。残った食品は浅い容器に小分け。温め直しは75℃以上がめやす。時間が経ち過ぎたら捨てる）",
    "厚生労働省「ノロウイルスに関するQ&amp;A」 " + a("https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/kenkou_iryou/shokuhin/syokuchu/kanren/yobou/040204-1.html") + " （二枚貝などは中心部が85℃〜90℃で90秒以上）",
    "農林水産省「ウェルシュ菌（細菌）」（令和6年7月16日更新） " + a("https://www.maff.go.jp/j/syouan/seisaku/foodpoisoning/f_encyclopedia/clostridium.perfringens.html") +
    " （芽胞は100℃の加熱でも生き残る。増える温度帯は約12〜50℃。小分けで早く冷ます。再加熱は鍋底までかき混ぜる）",
    "近畿農政局「カレーの保存には注意が必要です！！」 " + a("https://www.maff.go.jp/kinki/syouhi/mn/foodpoisoning/curry.html") + " （食べきれる量を作る。浅い容器に小分け。急速に冷却して冷蔵又は冷凍）",
    "農林水産省「じゃがいもによる食中毒を予防するために」 " + a("https://www.maff.go.jp/j/syouan/seisaku/foodpoisoning/naturaltoxin/potato.html") + " （芽と緑色の部分を取り除く）",
    "農林水産省「じゃがいもの加工調理によるソラニン・チャコニンへの影響」 " + a("https://www.maff.go.jp/j/syouan/seisaku/solanine/kanetsu/process.html") + " （ゆでたときの減り方は5〜65%で、ばらつきが大きい）",
    "香西みどり「食品の調理過程における性状変化の数量的把握と最適調理条件に関する研究」日本家政学会誌 70巻6号（2019） " + a("https://www.jstage.jst.go.jp/article/jhej/70/6/70_328/_pdf") +
    " （軟化は主に80℃以上で起こる。表1の、じゃがいも・にんじん・かぼちゃの活性化エネルギー、99.5℃の速度定数、最適軟化率）",
    "「Study on the Cooking-rate Equation Including the Thermal Property of Spherical Potato」日本食品工業学会誌 28巻4号（1981） " + a("https://www.jstage.jst.go.jp/article/nskkk1962/28/4/28_4_181/_article/-char/en") +
    " （要旨の、球形のじゃがいもの熱伝導の式 0.111 cm²/min。同じ著者の前の論文では 0.097 cm²/min）",
    "「加熱タマネギの甘いフレーバーについて」日本家政学会誌 44巻5号 " + a("https://www.jstage.jst.go.jp/article/jhej1987/44/5/44_5_347/_article/-char/ja/") + " （糖は加熱でふえない。水分の蒸発による糖濃度の上昇、組織の破壊や軟化で甘味を強く感じる）",
    "「たまねぎの加熱による甘味の変化」日本調理科学会大会研究発表要旨集 16 " + a("https://www.jstage.jst.go.jp/article/ajscs/16/0/16_0_29/_article/-char/ja/") + " （酸の存在下では、フルクタンの分解でフルクトースが増加）",
    "丸山悦子「スープストック（牛すね肉）の‘あく’に関する研究」調理科学 10巻2号 " + a("https://www.jstage.jst.go.jp/article/cookeryscience1968/10/2/10_75/_pdf") + " （あくの約80%が粗脂肪。加熱中に取り続けたスープのほうが好まれた）",
    "ハウス食品「なぜいったん火を止めてからルウを入れるのですか。」 " + a("https://housefoods.jp/inquiry/qa/answer_02_01.html") + " （小麦粉が膜を作り溶けにくくなる。火を止めるとすぐに90℃くらいまで下がる）",
    "ハウス食品「カレーにとろみがつかない時の対処法」 " + a("https://housefoods.jp/data/curryhouse/cook/toromi.html") + " （小麦粉のでんぷんは60〜65℃以上で一定時間加熱され続けると糊化。煮くずれたじゃがいものでんぷんでも、とろみが増す）",
    "ハウス食品「シチューがおいしくなる科学」 " + a("https://housefoods.jp/data/stew/learn/science/index.html") + " （ペクチンが溶け出して野菜がやわらかくなる。肉のたんぱく質が変性して浮いたものが、あくの一部になる）",
    "エスビー食品 お客様相談センター「なぜ火をとめるのですか？」 " + a("https://www.sbfoods.co.jp/customer/detail/00428.html") + " （煮汁をやや冷ますことで、ルウを溶けやすくし、ダマになるのを防ぐ）",
    "農畜産業振興機構「でん粉のいろいろ」 " + a("https://www.alic.go.jp/koho/kikaku03_001041.html") + " （おおよそ60度を境に糊化が始まるといわれている）",
]

STAGE = r"""
<style>
.panel h2.ct-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.ct-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#fff3df;border:1.5px solid #e9b364;border-radius:12px;padding:9px 13px;margin:12px 0 0;font-size:13.5px;line-height:1.6}
.ct-req+.lead{margin-top:14px}
.ct-req b{color:#a34a0c;font-size:12.5px;white-space:nowrap}
.ct-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px;overflow-wrap:anywhere}
.ct-note{font-size:13.5px;color:var(--ink);background:#fbf3e4;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.7;overflow-wrap:anywhere}
.ct-steps{display:flex;gap:4px;margin:0 0 8px;padding:0;list-style:none}
.ct-steps li{flex:1;text-align:center;font-size:11.5px;font-weight:800;color:#8b7a66;border-top:4px solid #eadcc6;padding-top:5px;white-space:nowrap}
.ct-steps li.on{color:#a34a0c;border-color:#e07b1f}.ct-steps li.done{border-color:#7a9a4a;color:#5a7433}
#ctWrap{position:relative;border-radius:16px;overflow:hidden;background:#3a2a20}
#ctCv{display:block;width:100%;aspect-ratio:3/4;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;outline-offset:-3px}
@media (min-width:700px){#ctCv{aspect-ratio:16/10}}
#ctSnd{position:absolute;right:8px;top:8px;border:0;border-radius:999px;background:rgba(40,24,14,.72);color:#fff;font:inherit;font-weight:800;font-size:12px;padding:0 13px;min-height:38px;cursor:pointer}
#ctGo2{position:absolute;left:50%;top:79%;transform:translate(-50%,-50%);border:3px solid #fff3da;border-radius:999px;background:#c9500f;color:#fff;font:inherit;font-weight:800;font-size:20px;padding:0 28px;min-height:62px;white-space:nowrap;cursor:pointer;box-shadow:0 6px 0 #7e2f07,0 12px 22px rgba(30,10,0,.45)}
@media(min-width:700px){#ctGo2{top:60%}}
#ctGo2:active{transform:translate(-50%,-44%);box-shadow:0 2px 0 #7e2f07}
#ctHud{position:absolute;left:8px;top:8px;max-width:calc(100% - 112px);background:rgba(40,24,14,.76);color:#fff;border-radius:12px;padding:7px 11px;font-size:13px;font-weight:800;line-height:1.45;pointer-events:none}
#ctHud small{display:block;font-size:11.5px;font-weight:700;color:#ffdca6}
#ctHint{font-size:14.5px;font-weight:800;margin:10px 0 8px;line-height:1.6;min-height:3.2em;color:var(--ink)}
.ct-fire{display:flex;align-items:center;gap:10px;margin:4px 0 8px}
.ct-fire label{font-weight:800;font-size:13.5px;white-space:nowrap}
.ct-fire input{flex:1;min-width:0;height:40px;accent-color:#d9480f}
.ct-fire b{font-size:13.5px;width:3.4em;text-align:right;color:#a34a0c}
.ct-btns{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
.ct-btns button{border:0;border-radius:14px;min-height:56px;font:inherit;font-weight:800;font-size:16px;padding:8px 8px;cursor:pointer;background:#f0e2cb;color:#5b3512;line-height:1.35;touch-action:manipulation}
.ct-btns button.main{background:#c9500f;color:#fff;box-shadow:0 4px 0 #86330a}
.ct-btns button.main:active{transform:translateY(3px);box-shadow:0 1px 0 #86330a}
.ct-btns button.wide{grid-column:1/-1}
.ct-btns button:disabled{opacity:.45;cursor:default}
.ct-btns small{display:block;font-size:11.5px;font-weight:700;opacity:.9}
.ct-chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}
.ct-chips button{border:1.5px solid #dcc9ab;background:#fff;border-radius:999px;padding:7px 13px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink);min-height:42px}
.ct-chips button.on{background:#fff0d6;border-color:#d97917;color:#8f3f08}
.ct-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);align-self:center;margin-right:2px}
.ct-tray{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:6px;margin:8px 0}
@media (min-width:700px){.ct-tray{grid-template-columns:repeat(8,minmax(0,1fr))}}
.ct-tray button{border:2px solid #e6d8bf;background:#fffaf0;border-radius:12px;padding:4px 2px 6px;font:inherit;font-size:11.5px;font-weight:800;color:var(--ink);cursor:pointer;min-width:0;line-height:1.25}
.ct-tray button canvas{display:block;width:100%;aspect-ratio:1;max-width:72px;margin:0 auto}
.ct-tray button.on{border-color:#d97917;background:#ffeccb}
.ct-tray button.fix{border-style:dashed}
.ct-gauge{margin:8px 0}
.ct-g{display:grid;grid-template-columns:8.6em 1fr 6.4em;gap:8px;align-items:center;margin:7px 0;font-size:13px;font-weight:800}
.ct-g i{position:relative;display:block;height:16px;border-radius:9px;background:#efe3cf;overflow:hidden}
.ct-g i s{position:absolute;top:0;bottom:0;background:#b9d38b}
.ct-g i u{position:absolute;left:0;top:4px;height:8px;border-radius:0 5px 5px 0;background:#c9641a}
.ct-g span{font-size:12.5px;color:#6b4a2c;text-align:right;line-height:1.25}
@media (max-width:420px){.ct-g{grid-template-columns:8.2em 1fr 5.8em;gap:6px;font-size:12px}}
.ct-res{background:#fff7e8;border:1.5px solid #ecd2a4;border-radius:16px;padding:14px;margin-top:12px}
.ct-say{font-size:15.5px;font-weight:800;line-height:1.75;margin:0 0 8px}
.ct-say b{color:#a34a0c}
.ct-star{font-size:26px;letter-spacing:.08em;color:#d98a10;font-weight:800;line-height:1.3;margin:0 0 6px}
.ct-star small{font-size:14px;color:var(--ink);letter-spacing:0;margin-left:8px}
.ct-name{display:flex;gap:8px;margin:12px 0 8px;flex-wrap:wrap}
#ctSave{width:100%!important;min-height:52px;border-radius:14px;background:#4f7f33;border-color:#4f7f33;box-shadow:0 4px 0 #2f5419;font-size:16px;color:#fff}
#ctSave:disabled{box-shadow:none;opacity:.75}
.ct-name input{flex:1 1 180px;min-width:0;font:inherit;font-size:16px;font-weight:800;padding:10px 12px;border:1.5px solid #dcc09a;border-radius:12px;background:#fff}
.ct-tip{font-size:13px;color:var(--ink-2);line-height:1.7;margin:8px 0}
.ct-book{display:grid;grid-template-columns:repeat(auto-fill,minmax(135px,1fr));gap:10px}
.ct-book div{background:#fffaf0;border:1px solid #e8d8bb;border-radius:12px;overflow:hidden;font-size:12px;line-height:1.5;padding-bottom:8px;position:relative}
.ct-book img{display:block;width:100%;aspect-ratio:4/3;object-fit:cover;margin:0}
.ct-book b{display:block;font-size:13.5px;padding:6px 8px 0;overflow-wrap:anywhere}.ct-book span{display:block;padding:0 8px;color:var(--ink-2)}
.ct-book button{position:absolute;right:4px;top:4px;border:0;border-radius:50%;width:32px;height:32px;background:rgba(40,24,14,.6);color:#fff;font-weight:800;cursor:pointer}
#ctLab{display:block;width:100%;aspect-ratio:3/4;border-radius:14px;background:#fffaf0;border:1px solid #e8d8bb}
@media (min-width:700px){#ctLab{aspect-ratio:16/9}}
.ct-sl{margin:8px 0}.ct-sl label{display:flex;justify-content:space-between;font-weight:800;font-size:13.5px}.ct-sl input{width:100%;height:36px;accent-color:#d9480f}
.ct-tbl{overflow-x:auto}.ct-tbl table{width:100%;border-collapse:collapse;font-size:13px}.ct-tbl th,.ct-tbl td{border:1px solid #e8d8bb;padding:7px 6px;text-align:center}.ct-tbl th{background:#fbf0dc;font-size:12px}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:520px}
.article h3{font-size:16px;margin:18px 0 6px}
[hidden]{display:none!important}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <ol class="ct-steps" id="ctSteps"><li>切る</li><li>いためる</li><li>水</li><li>煮る</li><li>ルウ</li><li>もる</li></ol>
    <div id="ctWrap">
      <canvas id="ctCv" tabindex="0" aria-label="カレー作りの画面。まな板、なべ、お皿の絵が、作る順に出ます。指でなぞって切ったり、まぜたりします"></canvas>
      <div id="ctHud"></div>
      <button type="button" id="ctGo2">▶ 作りはじめる</button>
      <button type="button" id="ctSnd" aria-pressed="false">🔇 音を出す</button>
    </div>
    <p id="ctHint" aria-live="polite"></p>
    <div class="ct-fire" id="ctFire" hidden><label for="ctF">🔥 火かげん</label><input type="range" id="ctF" min="0" max="100" step="1" value="45"><b id="ctFv"></b></div>
    <div class="ct-btns" id="ctBtns"></div>
    <div class="ct-gauge" id="ctGauge"></div>

    <div id="ctPlate" hidden>
      <div class="ct-chips" id="ctRice"><span class="ct-lab">ごはん</span></div>
      <div class="ct-chips" id="ctTop"><span class="ct-lab">トッピング</span></div>
    </div>

    <div id="ctPick">
      <div class="ct-chips" id="ctMode" role="group" aria-label="あそび方">
        <button type="button" data-m="0" class="on">じゆうに作る</button><button type="button" data-m="1">おねがい・やさしい</button><button type="button" data-m="2">おねがい・むずかしい</button>
      </div>
      <p class="ct-note" id="ctOrder" hidden></p>
      <h2 class="ct-h" style="margin-top:14px">具をえらぶ <small id="ctCnt" style="font-size:12.5px;color:var(--ink-2)"></small></h2>
      <div class="ct-tray" id="ctTray"></div>
    </div>

    <div class="ct-res" id="ctRes" hidden>
      <p class="ct-star" id="ctStar"></p>
      <p class="ct-say" id="ctSay"></p>
      <div id="ctBars"></div>
      <p class="ct-tip" id="ctTip"></p>
      <div class="ct-name"><input id="ctName" maxlength="16" placeholder="カレーの名前" aria-label="カレーの名前"><button type="button" class="btn btn-primary" id="ctSave" style="width:auto;padding:11px 18px">レシピ帳に入れる</button></div>
      <div class="ct-btns"><button type="button" id="ctImg">📷 画像で保存</button><button type="button" class="main" id="ctAgain">もう1回作る</button></div>
    </div>

    <h2 class="ct-h" id="ctBookH">📖 わたしのレシピ帳</h2>
    <div class="ct-book" id="ctBook"></div>
    <p class="ct-tip" id="ctBookT"></p>

    <h2 class="ct-h">🔬 実験：じゃがいもの大きさで、火の通りはどう変わる？</h2>
    <p class="ct-tip">大きさが1倍・2倍・3倍のじゃがいもを、同じお湯に同時に入れます。断面の色が、中の温度です。</p>
    <canvas id="ctLab" aria-label="大きさのちがう3つのじゃがいもの断面。温度が青から赤の色で表され、下のグラフに中心の温度が出ます"></canvas>
    <div class="ct-sl"><label for="lS"><span>いちばん小さい切り方</span><b id="lSv"></b></label><input type="range" id="lS" min="0.8" max="2" step="0.1" value="1.5"></div>
    <div class="ct-sl"><label for="lT"><span>お湯の温度</span><b id="lTv"></b></label><input type="range" id="lT" min="70" max="99.5" step="0.5" value="99.5"></div>
    <div class="ct-btns"><button type="button" id="lGo" class="main wide">▶ お湯に入れる</button></div>
    <div class="ct-tbl" style="margin-top:10px"><table><thead><tr><th>大きさ</th><th>中心が75℃に</th><th>1倍とくらべて</th><th>ちょうどよい固さに</th></tr></thead><tbody id="lTb"></tbody></table></div>
    <p class="ct-note" id="lMsg"></p>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
//BEGIN
(() => {
  'use strict';
  const K = __K__, SRC = __SRC__, ING = __ING__, WHO = __WHO__;
  const $ = id => document.getElementById(id), TAU = Math.PI * 2, PI = Math.PI;
  const clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t, sm = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  const RM = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  function mulb(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  let rnd = mulb((Date.now() & 0xffffff) + 7);
  const hex = h => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
  const mixc = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
  const css = (c, a) => a === undefined ? `rgb(${c[0] | 0},${c[1] | 0},${c[2] | 0})` : `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`;
  function ramp(st, t) { for (let i = 1; i < st.length; i++) if (t <= st[i][0]) return mixc(st[i - 1][1], st[i][1], clamp((t - st[i - 1][0]) / (st[i][0] - st[i - 1][0]), 0, 1)); return st[st.length - 1][1]; }
  const mk = (w, h) => { const c = document.createElement('canvas'); c.width = Math.max(1, Math.ceil(w)); c.height = Math.max(1, Math.ceil(h)); return c; };

  // ---------- ノイズ（256×256・くり返し） ----------
  const NZ = 256, noise = new Float32Array(NZ * NZ);
  (() => { const r = mulb(4107); let amp = 1, tot = 0;
    for (let o = 8; o <= 64; o *= 2) { const g = new Float32Array(o * o); for (let i = 0; i < o * o; i++) g[i] = r() * 2 - 1; tot += amp;
      for (let y = 0; y < NZ; y++) for (let x = 0; x < NZ; x++) { const u = x / NZ * o, v = y / NZ * o, i = u | 0, j = v | 0; let a = u - i, b = v - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); const i1 = (i + 1) % o, j1 = (j + 1) % o;
        noise[y * NZ + x] += amp * lerp(lerp(g[j * o + i], g[j * o + i1], a), lerp(g[j1 * o + i], g[j1 * o + i1], a), b); } amp *= .5; }
    for (let i = 0; i < noise.length; i++) noise[i] /= tot; })();
  function nz(u, v) { u = ((u % NZ) + NZ) % NZ; v = ((v % NZ) + NZ) % NZ; const i = u | 0, j = v | 0, a = u - i, b = v - j, i1 = (i + 1) & 255, j1 = ((j + 1) & 255) * NZ, j0 = j * NZ; const p = noise[j0 + i], q = noise[j0 + i1], r = noise[j1 + i], s = noise[j1 + i1]; const t = p + (q - p) * a; return t + (r + (s - r) * a - t) * b; }

  // ---------- やわらかい粒（かげ・湯気） ----------
  function soft(col, a) { const c = mk(64, 64), g = c.getContext('2d'), q = g.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, `rgba(${col},${a})`); q.addColorStop(.5, `rgba(${col},${a * .45})`); q.addColorStop(1, `rgba(${col},0)`); g.fillStyle = q; g.fillRect(0, 0, 64, 64); return c; }
  const SHD = soft('30,14,4', .62), PUFF = (() => { const c = mk(160, 160), g = c.getContext('2d'), s = soft('255,252,246', .5), r = mulb(9); for (let i = 0; i < 16; i++) { const w = 46 + r() * 50, a = r() * TAU, d = r() * 40; g.globalAlpha = .4; g.drawImage(s, 80 + Math.cos(a) * d - w / 2, 80 + Math.sin(a) * d - w / 2, w, w); } return c; })();
  function shadow(g, x, y, rx, ry, a) { g.globalAlpha = a; g.drawImage(SHD, x - rx, y - ry, rx * 2, ry * 2); g.globalAlpha = 1; }

  // ---------- 具の形（cm。どれも凸な多角形） ----------
  function ellPts(rx, ry, n, wob, seed, pw) { const r = mulb(seed), o = [], ph = r() * 6; for (let i = 0; i < n; i++) { const a = i / n * TAU, c = Math.cos(a), s = Math.sin(a), w = 1 + wob * (Math.sin(a * 2 + ph) * .6 + Math.sin(a * 3 + ph * 2) * .4), p = pw || 1; o.push([Math.sign(c) * Math.pow(Math.abs(c), p) * rx * w, Math.sign(s) * Math.pow(Math.abs(s), p) * ry * w]); } return o; }
  function hull(p) { p = p.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]); const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]), l = [], u = []; for (const q of p) { while (l.length > 1 && cr(l[l.length - 2], l[l.length - 1], q) <= 0) l.pop(); l.push(q); } for (const q of p.reverse()) { while (u.length > 1 && cr(u[u.length - 2], u[u.length - 1], q) <= 0) u.pop(); u.push(q); } l.pop(); u.pop(); return l.concat(u); }
  const SHAPE = {
    potato: () => ellPts(4.5, 3.3, 34, .04, 5, .92), onion: () => ellPts(3.9, 3.5, 32, .015, 3, .95),
    carrot: () => { const o = []; for (let i = 0; i <= 10; i++) { const t = i / 10; o.push([-7 + 14 * t, -lerp(2.05, .62, Math.pow(t, 1.15))]); } o.push([7.35, -.3], [7.35, .3]); for (let i = 10; i >= 0; i--) { const t = i / 10; o.push([-7 + 14 * t, lerp(2.05, .62, Math.pow(t, 1.15))]); } o.push([-7.4, 1.3], [-7.4, -1.3]); return o; },
    beef: () => ellPts(5.6, 3.7, 34, .035, 11, .72), pork: () => ellPts(5.4, 3.6, 34, .03, 23, .7), chicken: () => ellPts(5.4, 3.9, 34, .05, 31, .85),
    pumpkin: () => { const o = []; for (let i = 0; i <= 22; i++) { const a = PI * i / 22; o.push([Math.cos(a) * 6, 2.6 - Math.sin(a) * 5.4]); } o.push([-5.4, 3], [5.4, 3]); return o; },
    eggplant: () => { const o = []; for (let i = 0; i < 34; i++) { const a = i / 34 * TAU, x = Math.cos(a); o.push([x * 6.6, Math.sin(a) * lerp(2.7, 1.9, (x + 1) / 2)]); } return o; },
    pepper: () => ellPts(4.3, 3, 32, .03, 41, .8), tomato: () => ellPts(3.7, 3.4, 32, .015, 17, .95),
  };
  const TS = 34;   // 絵の細かさ（1cm あたりのピクセル）
  const TEX = {};
  function texture(id, ck) {
    const key = id + (ck ? 1 : 0); if (TEX[key]) return TEX[key];
    const P = hull(SHAPE[id]()), c = mk(17 * TS, 12 * TS), g = c.getContext('2d'), r = mulb(id.length * 77 + id.charCodeAt(0)); g.translate(c.width / 2, c.height / 2); g.scale(TS, TS); g.lineCap = 'round';
    const all = f => { g.fillStyle = f; g.fillRect(-9, -7, 18, 14); }, rad = (x, y, R, a, b) => { const q = g.createRadialGradient(x, y, 0, x, y, R); q.addColorStop(0, a); q.addColorStop(1, b); return q; };
    const poly = () => { g.beginPath(); P.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath(); };
    const specks = (n, col, a, b, al) => { for (let i = 0; i < n; i++) { g.globalAlpha = al * (.4 + r() * .6); g.fillStyle = col; g.beginPath(); g.ellipse((r() - .5) * 16, (r() - .5) * 9, a + r() * b, a * .7 + r() * b * .6, r() * 3, 0, TAU); g.fill(); } g.globalAlpha = 1; };
    if (id === 'potato') { all(rad(-1.4, -1.2, 6, ck ? '#fde7a0' : '#fbeeb9', ck ? '#e8ba50' : '#e7cd84')); specks(150, '#fffbe2', .04, .1, .5); specks(60, '#c69a48', .03, .05, .35);
      if (!ck) for (let i = 0; i < 9; i++) { g.strokeStyle = 'rgba(255,253,235,.45)'; g.lineWidth = .28; g.beginPath(); const y = -3 + i * .75; g.moveTo(-4, y + r() * .3); g.quadraticCurveTo(0, y - .5 + r(), 4, y + r() * .4); g.stroke(); } }
    else if (id === 'carrot') { const q = g.createLinearGradient(0, -2.2, 0, 2.2); q.addColorStop(0, '#f79a45'); q.addColorStop(.3, '#ffad58'); q.addColorStop(.62, ck ? '#e87b1d' : '#f1852c'); q.addColorStop(1, ck ? '#bf5410' : '#cc6215'); all(q); for (let i = 0; i < 46; i++) { const x = -7 + r() * 14, y = (r() - .5) * 3.4, l = .25 + r() * .8; g.strokeStyle = r() < .5 ? 'rgba(170,70,10,.32)' : 'rgba(255,214,150,.4)'; g.lineWidth = .05 + r() * .05; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + .12, y + l / 2, x, y + l); g.stroke(); } }
    else if (id === 'onion') { all(rad(-1.2, -1.2, 5, '#ffffff', '#e4e6bc')); for (let i = -7; i <= 7; i++) { g.strokeStyle = i % 2 ? 'rgba(150,170,100,.42)' : 'rgba(255,255,255,.9)'; g.lineWidth = .07; g.beginPath(); g.moveTo(-3.9, i * .05); g.bezierCurveTo(-2, i * .5, 2, i * .5, 3.9, i * .05); g.stroke(); } g.fillStyle = 'rgba(200,190,130,.6)'; g.beginPath(); g.arc(-3.7, 0, .4, 0, TAU); g.fill(); }
    else if (id === 'beef' || id === 'pork' || id === 'chicken') {
      const C = { beef: ['#cf4850', '#a22a35', '#f4d7c8', '#8d5838', '#5e3520'], pork: ['#f5b3ad', '#e08e8c', '#fdf1e8', '#dcb68e', '#b48558'], chicken: ['#fbd5c4', '#eeb49f', '#fff2de', '#f7e3bf', '#dcae68'] }[id];
      all(ck ? rad(-1, -1, 7, C[3], C[4]) : rad(-1, -1, 7, C[0], C[1])); g.lineWidth = .06;
      for (let i = 0; i < 90; i++) { const x = (r() - .5) * 12, y = (r() - .5) * 8; g.strokeStyle = ck ? (r() < .5 ? 'rgba(50,25,10,.25)' : 'rgba(255,225,180,.28)') : 'rgba(110,10,20,.13)'; g.beginPath(); g.moveTo(x, y); g.lineTo(x + .7 + r(), y + (r() - .5) * .5); g.stroke(); }
      for (let i = 0; i < (id === 'beef' ? 40 : 9); i++) { let x = (r() - .5) * 10, y = (r() - .5) * 6; g.strokeStyle = C[2]; g.globalAlpha = ck ? .35 : .85; g.lineWidth = .03 + r() * .1; g.beginPath(); g.moveTo(x, y); for (let j = 0; j < 3; j++) { const X = x + .4 + r() * .7, Y = y + (r() - .5) * .55; g.quadraticCurveTo(x + .3, y + (r() - .5) * .5, X, Y); x = X; y = Y; } g.stroke(); } g.globalAlpha = 1;
      poly(); g.strokeStyle = ck ? css(mixc(hex(C[2]), hex(C[4]), .5)) : C[2]; g.lineWidth = id === 'pork' ? 1.1 : .55; g.stroke(); if (ck) specks(40, C[4], .12, .35, .5); }
    else if (id === 'pumpkin') { all(rad(0, 2.4, 6, ck ? '#ffb934' : '#ffd064', ck ? '#e79a1a' : '#f6aa35')); for (let i = 0; i < 60; i++) { const a = PI * r(), d = 1 + r() * 3.5; g.strokeStyle = 'rgba(255,238,160,.35)'; g.lineWidth = .07; g.beginPath(); g.moveTo(Math.cos(a) * d, 2.6 - Math.sin(a) * d); g.lineTo(Math.cos(a) * (d + .9), 2.6 - Math.sin(a) * (d + .9)); g.stroke(); }
      g.lineWidth = .75; g.strokeStyle = '#2f5b31'; g.beginPath(); g.ellipse(0, 2.6, 6, 5.4, 0, PI, TAU); g.stroke(); g.lineWidth = .2; g.strokeStyle = '#a9b650'; g.beginPath(); g.ellipse(0, 2.6, 5.55, 4.95, 0, PI, TAU); g.stroke(); }
    else if (id === 'eggplant') { const q = g.createLinearGradient(0, -2.7, 0, 2.7); q.addColorStop(0, ck ? '#6a4560' : '#5b3a86'); q.addColorStop(.28, ck ? '#8a5f74' : '#8d6cb8'); q.addColorStop(.45, ck ? '#55304a' : '#4b2a72'); q.addColorStop(1, ck ? '#2c1524' : '#25123e'); all(q); if (!ck) { g.fillStyle = '#5b8a3b'; g.beginPath(); g.moveTo(6.8, -2); g.lineTo(4.6, -1.5); g.lineTo(5.3, -.6); g.lineTo(4.2, 0); g.lineTo(5.3, .7); g.lineTo(4.6, 1.5); g.lineTo(6.8, 2); g.fill(); } }
    else if (id === 'pepper') { all(rad(-1.3, -1.2, 5, ck ? '#a5b84e' : '#8ed052', ck ? '#5d8230' : '#2f7f30')); for (const y of [-1.1, .3, 1.5]) { g.strokeStyle = 'rgba(20,70,20,.35)'; g.lineWidth = .3; g.beginPath(); g.moveTo(-4, y * .5); g.quadraticCurveTo(0, y * 1.5, 4, y * .5); g.stroke(); g.strokeStyle = 'rgba(230,255,190,.5)'; g.lineWidth = .16; g.beginPath(); g.moveTo(-3, y * .7 - .45); g.quadraticCurveTo(0, y * 1.5 - .5, 2.6, y * .7 - .4); g.stroke(); } }
    else if (id === 'tomato') { all(rad(-1.2, -1.2, 4.6, ck ? '#ee6a46' : '#ff7a5c', ck ? '#b1301d' : '#d22b1e')); g.fillStyle = 'rgba(255,240,225,.55)'; g.beginPath(); g.ellipse(-1.5, -1.6, .9, .4, -.6, 0, TAU); g.fill(); if (!ck) { g.strokeStyle = '#4f8a35'; g.lineWidth = .3; for (let i = 0; i < 5; i++) { const a = i / 5 * TAU; g.beginPath(); g.moveTo(1.6, 0); g.lineTo(1.6 + Math.cos(a) * 1.1, Math.sin(a) * 1.1); g.stroke(); } } }
    return TEX[key] = c;
  }

  // ---------- 切る（凸多角形を直線で2つに分ける） ----------
  // a・b は包丁の線の2点。切れたら [かたほう, もうかたほう]、かすっただけなら null
  function split(p, a, b) {
    const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy); if (L < .01) return null;
    const n = p.pts.length, d = p.pts.map(q => ((q[0] - a[0]) * dy - (q[1] - a[1]) * dx) / L);
    if (Math.max(...d) < .12 || Math.min(...d) > -.12) return null;
    const A = [], Ae = [], B = [], Be = [];
    for (let i = 0; i < n; i++) { const j = (i + 1) % n, P = p.pts[i], Q = p.pts[j], di = d[i], dj = d[j];
      if (di >= 0) { A.push(P); Ae.push(p.ed[i]); } else { B.push(P); Be.push(p.ed[i]); }
      if ((di >= 0) !== (dj >= 0)) { const t = di / (di - dj), X = [lerp(P[0], Q[0], t), lerp(P[1], Q[1], t)], s = ((X[0] - a[0]) * dx + (X[1] - a[1]) * dy) / L; if (s < -1.1 || s > L + 1.1) return null; A.push(X); B.push(X.slice()); if (di >= 0) { Ae.push(1); Be.push(p.ed[i]); } else { Be.push(1); Ae.push(p.ed[i]); } } }
    const mkp = (pts, ed) => ({ id: p.id, pts, ed, x: p.x, y: p.y, vx: 0, vy: 0, spr: null });
    if (area(A) < .12 || area(B) < .12) return null;
    return [mkp(A, Ae), mkp(B, Be)];
  }
  function area(p) { let s = 0; for (let i = 0; i < p.length; i++) { const q = p[(i + 1) % p.length]; s += p[i][0] * q[1] - q[0] * p[i][1]; } return Math.abs(s / 2); }
  function perim(p) { let s = 0; for (let i = 0; i < p.length; i++) { const q = p[(i + 1) % p.length]; s += Math.hypot(p[i][0] - q[0], p[i][1] - q[1]); } return s; }
  function cen(p) { let x = 0, y = 0, s = 0; for (let i = 0; i < p.length; i++) { const q = p[(i + 1) % p.length], c = p[i][0] * q[1] - q[0] * p[i][1]; s += c; x += (p[i][0] + q[0]) * c; y += (p[i][1] + q[1]) * c; } return [x / (3 * s), y / (3 * s)]; }
  // 体積と表面積のわりあいが同じ球の半径（cm）
  const eqR = p => { const A = area(p.pts), h = ING[p.id].h; return Math.max(.3, 3 * A * h / (2 * A + perim(p.pts) * h)); };

  // ---------- 1切れの絵（上の面＋切り口の側面） ----------
  function pieceSprite(p, S, rot, hp, ck, coat, rd, sq) {
    const I = ING[p.id], c0 = cen(p.pts), cs = Math.cos(rot), sn = Math.sin(rot); sq = sq || .84;
    let pts = p.pts.map(q => { const x = q[0] - c0[0], y = q[1] - c0[1]; return [(x * cs - y * sn) * S, (x * sn + y * cs) * S * sq]; }), ed = p.ed.slice();
    for (let k = 0; k < (rd > .55 ? 2 : 1); k++) { const q = .1 + .16 * clamp(rd * (k ? .8 : 1.6), 0, 1), o = [], e = []; for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; o.push([lerp(a[0], b[0], q), lerp(a[1], b[1], q)], [lerp(a[0], b[0], 1 - q), lerp(a[1], b[1], 1 - q)]); e.push(ed[i], ed[i]); } pts = o; ed = e; }
    let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const q of pts) { x0 = Math.min(x0, q[0]); x1 = Math.max(x1, q[0]); y0 = Math.min(y0, q[1]); y1 = Math.max(y1, q[1]); }
    const D = 2, c = mk((x1 - x0 + 6) * D, (y1 - y0 + hp + 6) * D), g = c.getContext('2d'); g.scale(D, D); g.translate(3 - x0, 3 - y0);
    const w0 = mixc(hex(I.wall), hex(I.cw), ck), s0 = mixc(hex(I.skin), hex(I.cs), ck);
    let sg = 0; for (let i = 0; i < pts.length; i++) { const q = pts[(i + 1) % pts.length]; sg += pts[i][0] * q[1] - q[0] * pts[i][1]; } sg = sg > 0 ? 1 : -1;
    for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length], ex = b[0] - a[0], ey = b[1] - a[1], l = Math.hypot(ex, ey) || 1, nx = ey / l * sg, ny = -ex / l * sg; if (ny <= .001) continue;
      const lum = .84 - nx * .16 - (1 - ny) * .06, col = (ed[i] ? w0 : s0).map(v => v * lum), q = g.createLinearGradient(0, Math.min(a[1], b[1]), 0, Math.max(a[1], b[1]) + hp); q.addColorStop(0, css(col)); q.addColorStop(1, css([col[0] * .8, col[1] * .7, col[2] * .55])); g.fillStyle = q; g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.lineTo(b[0], b[1] + hp); g.lineTo(a[0], a[1] + hp); g.closePath(); g.fill(); g.strokeStyle = q; g.lineWidth = .7; g.stroke(); }
    const path = () => { g.beginPath(); pts.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); };
    g.save(); path(); g.clip(); g.scale(1, sq); g.rotate(rot); g.translate(-c0[0] * S, -c0[1] * S); g.scale(S / TS, S / TS); const t0 = texture(p.id, 0); g.drawImage(t0, -t0.width / 2, -t0.height / 2); if (ck > .02) { const t1 = texture(p.id, 1); g.globalAlpha = ck; g.drawImage(t1, -t1.width / 2, -t1.height / 2); } g.restore();
    g.save(); path(); g.clip(); let q = g.createLinearGradient(x0, y0, x1 * .6, y1); q.addColorStop(0, 'rgba(255,255,255,.34)'); q.addColorStop(.45, 'rgba(255,255,255,0)'); q.addColorStop(1, 'rgba(60,20,0,.22)'); g.fillStyle = q; g.fillRect(x0, y0, x1 - x0, y1 - y0); path(); g.strokeStyle = 'rgba(255,255,255,.5)'; g.lineWidth = 1.6; g.stroke(); g.restore();
    if (coat) { g.save(); g.globalCompositeOperation = 'source-atop'; q = g.createLinearGradient(0, y0, 0, y1 + hp); q.addColorStop(0, css(coat.c, coat.a * .5)); q.addColorStop(.5, css(coat.c, coat.a * .85)); q.addColorStop(1, css(coat.c.map(v => v * .85), Math.min(1, coat.a * 1.5))); g.fillStyle = q; g.fillRect(x0 - 3, y0 - 3, x1 - x0 + 6, y1 - y0 + hp + 6);
      path(); g.clip(); gloss(g, x0, y0, x1 - x0, y1 - y0, coat.g); g.restore(); }
    return { c, ox: 3 - x0, oy: 3 - y0, w: c.width / D, h: c.height / D, rx: (x1 - x0) / 2, ry: (y1 - y0) / 2, hp };
  }
  function gloss(g, x, y, w, h, a) { g.save(); g.globalAlpha = a; g.fillStyle = '#fffbe8'; g.beginPath(); g.ellipse(x + w * .34, y + h * .3, w * .19, h * .085, -.35, 0, TAU); g.fill(); g.globalAlpha = a * .7; g.beginPath(); g.ellipse(x + w * .58, y + h * .2, w * .06, h * .045, -.2, 0, TAU); g.fill(); g.restore(); }

  // ---------- 切らない具の絵 ----------
  function miniSprite(id, r, ck, coat, seed) {
    const D = 2, R = r * 1.5 + 5, c = mk(R * 2 * D, R * 2 * D), g = c.getContext('2d'), q = mulb(seed), A = q() * TAU; g.scale(D, D); g.translate(R, R); g.lineCap = 'round'; g.lineJoin = 'round';
    const M = (a, b) => css(mixc(hex(a), hex(b), ck));
    if (id === 'shrimp') { g.scale(1, .92); g.rotate(A); const a0 = -2.7, a1 = 1.25, W = t => r * (t < .12 ? lerp(.3, .46, t / .12) : lerp(.46, .17, (t - .12) / .88)), P = (t, k) => { const a = lerp(a0, a1, t), d = r * .66 + W(t) * k; return [Math.cos(a) * d, Math.sin(a) * d]; };
      const body = dy => { g.beginPath(); for (let j = 0; j <= 24; j++) { const p = P(j / 24, 1); g.lineTo(p[0], p[1] + dy); } for (let j = 24; j >= 0; j--) { const p = P(j / 24, -1); g.lineTo(p[0], p[1] + dy); } g.closePath(); };
      const tail = (dy, c) => { const p = P(1, 0), b = a1 + PI / 2; g.fillStyle = c; for (const q of [-.55, 0, .55]) { g.beginPath(); g.ellipse(p[0] + Math.cos(b + q) * r * .3, p[1] + Math.sin(b + q) * r * .3 + dy, r * .34, r * .13, b + q, 0, TAU); g.fill(); } };
      tail(2.4, M('#59666b', '#a8371c')); body(3); g.fillStyle = M('#76858a', '#c9683f'); g.fill(); tail(0, M('#8b9a9f', '#ee6a3e')); body(0); g.fillStyle = M('#ccd4d2', '#ffdcc6'); g.fill(); g.save(); body(0); g.clip();
      for (let j = 0; j < 6; j++) { const t = .1 + j * .155, p = P(t, 1.1), m = P(t + .045, 0), q2 = P(t, -1.1); g.strokeStyle = M('#a3b0b3', '#fb8a58'); g.lineWidth = r * lerp(.17, .1, t); g.beginPath(); g.moveTo(p[0], p[1]); g.quadraticCurveTo(m[0], m[1], q2[0], q2[1]); g.stroke(); }
      g.strokeStyle = M('#93a2a6', '#f47a48'); g.lineWidth = r * .16; g.beginPath(); for (let j = 0; j <= 24; j++) { const p = P(j / 24, 1); g.lineTo(p[0], p[1]); } g.stroke(); g.restore();
      g.strokeStyle = 'rgba(255,255,255,.8)'; g.lineWidth = r * .1; g.beginPath(); for (let j = 3; j <= 11; j++) { const p = P(j / 24, .3); g.lineTo(p[0], p[1]); } g.stroke(); }
    else if (id === 'squid') { g.scale(1, .82); for (const k of [0, 1]) { g.strokeStyle = k ? M('#f3ecec', '#fffaf0') : M('#a89aa6', '#c4a58c'); g.lineWidth = r * .36; g.beginPath(); g.ellipse(0, k ? 0 : 3.4, r * .74, r * .68, 0, 0, TAU); g.stroke(); } g.strokeStyle = M('#cdb4c4', '#e8b9a0'); g.lineWidth = 1; g.beginPath(); g.ellipse(0, 0, r * .92, r * .86, 0, 0, TAU); g.stroke(); g.strokeStyle = 'rgba(255,255,255,.95)'; g.lineWidth = 1.5; g.beginPath(); g.ellipse(0, 0, r * .74, r * .68, 0, 3.5, 4.6); g.stroke(); }
    else if (id === 'chickpea' || id === 'redbean') { const red = id === 'redbean'; g.rotate(red ? A : 0); const f = g.createRadialGradient(-r * .3, -r * .35, 0, 0, 0, r * 1.15), a = red ? ['#c8574a', '#6e1d1c'] : ['#fff0c4', '#cf9e52']; f.addColorStop(0, a[0]); f.addColorStop(1, a[1]); g.fillStyle = f; g.beginPath(); red ? g.ellipse(0, 0, r * 1.2, r * .78, 0, 0, TAU) : g.arc(0, 0, r, 0, TAU); g.fill(); if (!red) { g.strokeStyle = 'rgba(150,95,40,.5)'; g.lineWidth = .9; g.beginPath(); g.arc(r * .2, r * .3, r * .5, 3.6, 5.6); g.stroke(); } g.fillStyle = 'rgba(255,255,255,.75)'; g.beginPath(); g.ellipse(-r * .35, -r * .35, r * .22, r * .12, -.6, 0, TAU); g.fill(); }
    else if (id === 'mushroom') { g.rotate((A - PI) * .35); for (const k of [0, 1]) { g.save(); g.translate(0, k ? 0 : 3.2); g.fillStyle = k ? M('#fbf3e4', '#e6cba0') : '#8f6a48'; g.beginPath(); g.moveTo(-r, .1 * r); g.bezierCurveTo(-r, -r * 1.05, r, -r * 1.05, r, .1 * r); g.quadraticCurveTo(r * .7, r * .3, r * .3, r * .1); g.lineTo(r * .34, r * .85); g.quadraticCurveTo(0, r * 1.02, -r * .34, r * .85); g.lineTo(-r * .3, r * .1); g.quadraticCurveTo(-r * .7, r * .3, -r, r * .1); g.fill(); g.restore(); } g.strokeStyle = M('#a98b67', '#7a4c26'); g.lineWidth = 1.6; g.beginPath(); g.moveTo(-r * .95, 0); g.bezierCurveTo(-r, -r * 1, r, -r * 1, r * .95, 0); g.stroke(); g.strokeStyle = 'rgba(120,80,45,.5)'; g.lineWidth = 1.3; g.beginPath(); g.arc(0, -r * .02, r * .5, PI * 1.1, PI * 1.9); g.stroke(); }
    else if (id === 'okra') { g.scale(1, .85); g.rotate(A); for (const k of [0, 1]) { g.fillStyle = k ? M('#7fb74a', '#8a9a3c') : '#3e6420'; g.beginPath(); for (let i = 0; i <= 20; i++) { const a = i / 20 * TAU, d = r * (.84 + .16 * Math.cos(a * 5)); g.lineTo(Math.cos(a) * d + (k ? 0 : Math.sin(A) * 2.6), Math.sin(a) * d + (k ? 0 : Math.cos(A) * 2.6)); } g.fill(); } g.fillStyle = M('#e2f0b8', '#d8d698'); g.beginPath(); for (let i = 0; i <= 20; i++) { const a = i / 20 * TAU, d = r * (.64 + .12 * Math.cos(a * 5)); g.lineTo(Math.cos(a) * d, Math.sin(a) * d); } g.fill(); for (let i = 0; i < 5; i++) { const a = i / 5 * TAU; g.fillStyle = 'rgba(110,150,60,.55)'; g.beginPath(); g.ellipse(Math.cos(a) * r * .4, Math.sin(a) * r * .4, r * .17, r * .11, a, 0, TAU); g.fill(); g.fillStyle = '#fffbe0'; g.beginPath(); g.arc(Math.cos(a) * r * .4, Math.sin(a) * r * .4, r * .08, 0, TAU); g.fill(); } }
    if (coat) { g.setTransform(D, 0, 0, D, 0, 0); g.globalCompositeOperation = 'source-atop'; g.fillStyle = css(coat.c, coat.a * .8); g.fillRect(0, 0, R * 2, R * 2); gloss(g, R - r, R - r, r * 2, r * 2, coat.g * .8); }
    return { c, ox: R, oy: R, w: R * 2, h: R * 2, rx: r, ry: r * .9, hp: 3 };
  }
  const icon = (g, s, sz) => { const k = Math.min(sz * .9 / s.w, sz * .9 / s.h, 1.6); shadow(g, sz / 2, sz / 2 + s.h * k * .34, s.w * k * .52, s.h * k * .26, .7); g.drawImage(s.c, sz / 2 - s.w * k / 2, sz / 2 - s.h * k / 2, s.w * k, s.h * k); };
  // 玉ねぎの色（いろづき b：0 白 → .2 とうめい → .5 きつね色 → .9 あめ色 → 1.3 こげ）
  const ONR = [[0, [252, 251, 236]], [.12, [240, 236, 196]], [.3, [238, 206, 128]], [.5, [216, 156, 66]], [.72, [176, 104, 36]], [.95, [124, 62, 20]], [1.2, [62, 32, 16]], [1.6, [24, 16, 12]]];
  // ================= 計算（絵とは別。テストでもそのまま使う） =================
  const RG = 8.314e-3, ST0 = ['home', 'cut', 'onion', 'fry', 'water', 'simmer', 'roux', 'plate', 'eat'];
  const PR = 10;   // なべの半径（cm・設定）
  let G = null;
  const softP = id => SRC.SOFT[id] || [100, .5, .9];
  const kSoft = (id, T) => { const s = softP(id); return s[1] * Math.exp(-s[0] / RG * (1 / (T + 273.15) - 1 / (K.BOIL + 273.15))); };
  const ktOpt = id => -Math.log(1 - softP(id)[2]);
  // 球の熱伝導（中心から外へ n 等分・外がわの温度 Te・dt 分）
  function heat(o, Te, dt) {
    const n = o.T.length - 1, dr = o.r / n, al = SRC.ALPHA, mx = dr * dr / (6.5 * al), s = Math.min(40, Math.max(1, Math.ceil(dt / mx))), h = Math.min(dt / s, mx), T = o.T, k = al * h / (dr * dr);
    for (let q = 0; q < s; q++) { T[n] = Te; let prev = T[0]; T[0] += 6 * k * (T[1] - T[0]); for (let i = 1; i < n; i++) { const c = T[i]; T[i] += k * ((T[i + 1] - 2 * c + prev) + (T[i + 1] - prev) / i); prev = c; } }
  }
  const newHeat = (r, n) => ({ r, T: new Float64Array((n || 6) + 1).fill(K.T0) });

  function newGame(sel, mode, who) {
    G = { step: 'cut', sel: sel.slice(), mode: mode || 0, who: who || 0, fire: .45, parts: [], on: [], boards: [], bi: 0, water: 0, Tw: K.T0, roux: 0, rouxIn: 0, blocks: [], lump: 0, gel: 0, scorch: 0, panT: 25, tm: 0, simT: 0, aku: [], akuMade: 0, akuTaken: 0, tomato: sel.includes('tomato') ? 1 : 0, dis: 0, stirE: 0, idle: 0, boil: 0, onB: 0, onW: 1, onX: 0, meltOn: 0 };
    ['onion'].concat(sel.filter(i => ING[i].cut)).forEach(id => { const pts = hull(SHAPE[id]()); G.boards.push({ id, ps: [{ id, pts, ed: pts.map(() => 0), x: 0, y: 0, vx: 0, vy: 0, spr: null }], cuts: 0 }); });
    return G;
  }
  // まな板：線 a→b で切る（まな板の cm）。切れた数をかえす
  function cutBoard(bd, a, b) {
    let n = 0; const out = [], dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1;
    for (const p of bd.ps) { const r = bd.ps.length + n < 44 ? split(p, [a[0] - p.x, a[1] - p.y], [b[0] - p.x, b[1] - p.y]) : null; if (!r) { out.push(p); continue; } n++; const f = 1.7; r[0].vx = dy / L * f; r[0].vy = -dx / L * f; r[1].vx = -dy / L * f; r[1].vy = dx / L * f; out.push(r[0], r[1]); }
    bd.ps = out; if (n) bd.cuts++; return n;
  }
  function boardMove(bd, dt) { const f = Math.exp(-dt * 9); for (const p of bd.ps) { p.x += p.vx * dt; p.y += p.vy * dt; p.vx *= f; p.vy *= f; } }
  function gridLines(id, s, s2) { const P = hull(SHAPE[id]()); let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; P.forEach(q => { x0 = Math.min(x0, q[0]); x1 = Math.max(x1, q[0]); y0 = Math.min(y0, q[1]); y1 = Math.max(y1, q[1]); }); const o = [], nx = Math.max(1, Math.round((x1 - x0) / s)), ny = Math.max(1, Math.round((y1 - y0) / (s2 || s))); for (let i = 1; i < nx; i++) { const x = lerp(x0, x1, i / nx); o.push([[x, y0 - 2], [x, y1 + 2]]); } for (let i = 1; i < ny; i++) { const y = lerp(y0, y1, i / ny); o.push([[x0 - 2, y], [x1 + 2, y]]); } return o; }

  function toOnion() {
    G.step = 'onion'; const bd = G.boards[0]; G.on = [];
    for (const p of bd.ps) { const A = area(p.pts), c = cen(p.pts); let D = 0; p.pts.forEach(q => { D = Math.max(D, Math.hypot(q[0] - c[0], q[1] - c[1]) * 2); }); const s = A / D, n = clamp(Math.round(A * 1.05), 1, 46);
      for (let i = 0; i < n; i++) { const a = rnd() * TAU, d = Math.sqrt(rnd()) * PR * .72; G.on.push({ x: Math.cos(a) * d, y: Math.sin(a) * d, vx: 0, vy: 0, a: rnd() * TAU, len: clamp(D * .85, 1.7, 6.5), th: clamp(.5 + s * .16, .5, 1), s: clamp(s, .4, 3.4), bend: .25 + rnd() * .35, w: 1, b: 0, h: 0, q: .82 + rnd() * .36 }); } }
    while (G.on.length > 54) G.on.splice((rnd() * G.on.length) | 0, 1);
  }
  function toFry() {
    G.step = 'fry';
    for (const bd of G.boards.slice(1)) for (const p of bd.ps) { const r = eqR(p), A = area(p.pts), a = rnd() * TAU, d = Math.sqrt(rnd()) * PR * .7; G.parts.push(Object.assign(newHeat(r), { k: 1, id: p.id, pts: p.pts, ed: p.ed, x: Math.cos(a) * d, y: Math.sin(a) * d, vx: 0, vy: 0, R: Math.sqrt(A / PI) * .95, vol: A * ING[p.id].h, rot: (rnd() - .5) * 2.4, kt: 0, ks: 0, safe: 0, sear: 0, z: 1 + rnd() * .8, ph: rnd() * TAU, sink: rnd() })); }
    for (const id of G.sel) if (!ING[id].cut) for (let i = 0; i < ING[id].num; i++) { const a = rnd() * TAU, d = Math.sqrt(rnd()) * PR * .75, r = ING[id].r; G.parts.push(Object.assign(newHeat(Math.max(.3, r * .5)), { k: 2, id, seed: (rnd() * 1e6) | 0, x: Math.cos(a) * d, y: Math.sin(a) * d, vx: 0, vy: 0, R: r * .92, vol: r * r * r * 2, rot: 0, kt: 0, ks: 0, safe: 0, sear: 0, z: 1 + rnd() * .8, ph: rnd() * TAU, sink: rnd() })); }
    G.parts.sort((a, b) => b.R - a.R);
  }
  const pMax = () => 45 + G.fire * 225;
  function panStep(dt) {   // いためる：dt 秒
    const m = dt * K.FRY_M; G.tm += m; G.panT += (pMax() - G.panT) * (1 - Math.exp(-dt * .9)); G.idle += dt; const add = G.step === 'fry';
    let sb = 0, sw = 0, sx = 0;
    for (const o of G.on) { o.h = Math.min(1, o.h + dt / 3.2); const d = Math.hypot(o.x, o.y) / PR, Te = G.panT + 34 * o.h * o.h - 14 * d - (add ? 22 : 0), f = 1 / (.62 + .3 * o.s);
      o.w = Math.max(0, o.w - m * Math.max(0, Te - 88) / 100 * .125 * f * o.q);
      if (o.w < .4) o.b += m * .066 * Math.pow(2, clamp((Te - 170) / 29, -4, 3.6)) * f * o.q * (1 - o.w * 1.6); else o.b = Math.max(o.b, (1 - o.w) * .2);
      sb += o.b; sw += o.w; sx += clamp((o.b - 1.08) / .3, 0, 1); }
    const n = G.on.length || 1; G.onB = sb / n; G.onW = sw / n; G.onX = sx / n;
    if (add) for (const p of G.parts) { p.sear = Math.min(1, p.sear + dt * clamp((G.panT - 95) / 130, 0, 1.2) * .3 * (ING[p.id].meat ? 1.3 : .35)); heat(p, 25 + Math.min(55, G.panT * .3), m); }
  }
  function pour(ml) { if (G.water >= K.WATER_MAX) return 0; ml = Math.min(ml, K.WATER_MAX - G.water); const w0 = G.water; G.water += ml; G.Tw = (G.Tw * (w0 + 120) + K.T0 * ml) / (w0 + 120 + ml); return ml; }
  function toSimmer() { G.step = 'simmer'; G.simT = 0; const has = G.sel.some(i => ING[i].meat); G.akuMax = has ? 16 : 6; }
  function solids() { let v = 0; for (const p of G.parts) v += p.vol; return Math.min(700, v); }
  const conc = () => G.roux / (G.roux + G.water + 1);
  function visc() { return clamp(Math.pow(conc() / .125, 1.7) * 50 * G.gel + G.dis * 60 * Math.min(1, G.gel + .3), 0, 100); }
  function wetStep(dt) {   // 煮る・ルウ：dt 秒
    const m = dt * K.SIM_M; G.tm += m; G.simT += m; G.idle += dt;
    const M = G.water + 220, Q = G.fire * 1.15 * 17200, loss = (G.Tw > 90 || G.fire > .05 ? .068 : .014) * (G.Tw - 25) * M;   // cal/分
    let dT = (Q - loss) / M * m; G.boil = 0;
    if (G.Tw + dT > K.BOIL) { const ex = Math.max(0, Q - loss); G.boil = clamp(ex / 14000, 0, 1); G.water = Math.max(60, G.water - ex / 540 * m); G.Tw = K.BOIL; } else G.Tw += dT;
    const Tw = G.Tw;
    for (const p of G.parts) { heat(p, Tw, m); const c = p.T[0]; p.kt += kSoft(p.id, c) * m; p.ks += kSoft(p.id, Tw) * m; if (c >= SRC.SAFE_T) p.safe += m; p.sear = Math.min(1, Math.max(p.sear, ING[p.id].meat ? clamp((p.T[4] - 48) / 25, 0, 1) : clamp(p.kt / ktOpt(p.id), 0, 1)));
      if (p.id === 'potato' && p.ks > ktOpt('potato') * 2.3) { const q = m * .012 * (p.ks / ktOpt('potato') - 2.3) * (.5 + G.boil + G.stirE * .02); p.R = Math.max(.35, p.R * (1 - q * .3)); G.dis = Math.min(.5, G.dis + q * p.vol / 900); p.sh = (p.sh || 1) * (1 - q * .3); } }
    // あく
    if (G.step === 'simmer' && Tw > 82 && G.akuMade < G.akuMax && rnd() < dt * 1.9) { G.akuMade++; const a = rnd() * TAU, d = PR * (.25 + rnd() * .55); G.aku.push({ x: Math.cos(a) * d, y: Math.sin(a) * d, r: .2, R: .8 + rnd() * .9, a: rnd() * 6 }); }
    // ルウ
    for (const b of G.blocks) { if (b.m <= 0) continue; b.age += dt; if (Tw > 45) { const q = Math.min(b.m, dt * (1.1 + Math.min(9, G.stirE) * 1.5) * (Tw > 95 ? .75 : 1)); b.m -= q; G.roux += q * (1 - b.bad); } if (b.m <= .01) { b.m = 0; G.lump += b.bad * K.BLOCK; } }
    G.blocks = G.blocks.filter(b => b.m > 0);
    if (G.lump > 0) { const q = Math.min(G.lump, dt * Math.min(6, G.stirE) * .22); G.lump -= q; G.roux += q; }
    if (G.roux > 1 && Tw > SRC.GEL_T) G.gel = 1 - (1 - G.gel) * Math.exp(-m * .27 * sm(SRC.GEL_T, 88, Tw));
    // なべ底のこげ
    const v = visc(); if (G.roux > 5 && v > 14 && G.fire > .3) G.scorch = Math.min(1.5, G.scorch + dt * (G.fire - .28) * (v / 60) * sm(1.6, 4.2, G.idle) * .3);
    G.stirE *= Math.exp(-dt * 1.7);
  }
  function addRoux(x, y) { const bad = G.Tw > 96 ? .4 : G.Tw > 93 ? .15 : 0; G.blocks.push({ x, y, vx: 0, vy: 0, m: K.BLOCK, bad, age: 0, a: rnd() * 3 }); G.rouxIn++; }
  const unsafe = () => G.parts.filter(p => ING[p.id].meat && p.safe < SRC.SAFE_MIN);
  // なべの中の動き（cm の円の中。力は指 or 煮え立ち）
  function moveParts(L, dt, wet) {
    const f = Math.exp(-dt * (wet ? 2.2 + visc() * .05 : 7)), n = L.length;
    for (const p of L) { if (wet) { const b = G.boil * 9 + (G.Tw > 90 ? .8 : 0); p.vx += (rnd() - .5) * b * dt * 6; p.vy += (rnd() - .5) * b * dt * 6; } p.x += p.vx * dt; p.y += p.vy * dt; p.vx *= f; p.vy *= f; }
    for (let i = 0; i < n; i++) { const a = L[i], ra = a.len ? a.len * .2 : a.R; for (let j = i + 1; j < n; j++) { const b = L[j], dx = b.x - a.x, dy = b.y - a.y, rb = b.len ? b.len * .2 : b.R, q = (ra + rb) * .9, d2 = dx * dx + dy * dy; if (d2 < q * q && d2 > 1e-6) { const d = Math.sqrt(d2), s = (q - d) / d * .12, wa = rb / (ra + rb); a.x -= dx * s * wa; a.y -= dy * s * wa; b.x += dx * s * (1 - wa); b.y += dy * s * (1 - wa); } } }
    for (const p of L) { const l = PR * .985 - (p.len ? Math.max(.6, p.len * .42) : (p.R || .5) * 1.22), d = Math.hypot(p.x, p.y), o = d / l - .62; if (o > 0) { const k = o * 5 * dt / d; p.x -= p.x * k; p.y -= p.y * k; } if (d > l) { const k = Math.max(.01, l) / d; p.x *= k; p.y *= k; } }
  }
  // 指でまぜる（cm・cm/秒）
  function stirAt(x, y, vx, vy, dt) {
    const sp = Math.hypot(vx, vy); G.stirE = Math.min(14, G.stirE + sp * dt * .32); if (sp > 3) G.idle = 0;
    const act = (L, R, k) => { for (const p of L) { const d = Math.hypot(p.x - x, p.y - y); if (d < R + (p.R || .4)) { const w = 1 - d / (R + (p.R || .4)); p.vx += (vx - p.vx) * w * k; p.vy += (vy - p.vy) * w * k; if (sp > 3) { const z = Math.min(sp, 40) * w * .34; p.vx += (rnd() - .5) * z - p.x * z * .035; p.vy += (rnd() - .5) * z - p.y * z * .035; p.h = Math.max(0, (p.h || 0) - w * 1.4); if (p.a !== undefined) p.a += (rnd() - .5) * w * .5; } } else if (sp > 6 && p.h) p.h = Math.max(0, p.h - dt * .5); } };
    act(G.parts, 2.6, .5); if (G.step === 'onion' || G.step === 'fry') act(G.on, 2.9, .55); act(G.aku, 2.2, .3); act(G.blocks, 2, .5);
  }
  function skim(x, y) { let n = 0; G.aku = G.aku.filter(a => { if (Math.hypot(a.x - x, a.y - y) < a.r + 1.5) { n++; return false; } return true; }); G.akuTaken += n; return n; }

  // 5つの味（0〜100）
  function taste() {
    let L = G.parts.filter(p => p.id === 'potato'), what = 'じゃがいもの固さ'; if (!L.length) { L = G.parts.filter(p => ING[p.id].soft); what = '野菜の固さ'; } if (!L.length) { L = G.parts.filter(p => p.k === 1 && !ING[p.id].meat); what = '具の固さ'; }
    const si = p => { const o = ktOpt(p.id), q = p.kt / o, x = (1 - Math.exp(-p.kt)) / softP(p.id)[2]; return clamp(q < 1 ? 50 * Math.pow(x, 1.4) : 50 + 50 * clamp((q * .6 + p.ks / o * .4 - 1.45) / 2.6, 0, 1), 0, 100); };
    let s = 0, w = 0, mn = 100, mx = 0; for (const p of L) { const v = si(p); s += v * p.vol; w += p.vol; mn = Math.min(mn, v); mx = Math.max(mx, v); }
    const soft = w ? s / w : 50; let sweet = 0; for (const o of G.on) { const pg = clamp((1 - o.w) / .6, 0, 1), cn = 1 - o.w; sweet += 8 + 22 * pg + 18 * cn + 50 * clamp(o.b / .92, 0, 1) - 60 * clamp((o.b - 1.12) / .35, 0, 1); } sweet = clamp(sweet / (G.on.length || 1) + clamp(G.simT / 12, 0, 1) * 10 * G.onW, 0, 100);
    const burn = clamp(G.onX * 85 + G.scorch * 80, 0, 100), per = (G.water + 25) / Math.max(1, (G.roux + G.lump) / K.BLOCK), wat = clamp((per - 95) / 1.7, 0, 100);
    return { soft, sweet, thick: visc(), burn, wat, mn, mx, what, hasSoft: w > 0, lump: G.lump, per, aku: G.akuMade ? G.aku.length / G.akuMade : 0 };
  }
  function judge(t, mode, who) {
    const T = WHO[who].t, tol = mode === 2 ? K.HARD_TOL : K.EASY_TOL, v = [t.hasSoft ? t.soft : T[0], t.sweet, t.thick, t.burn, t.wat], k = mode === 2 ? 1.15 : .8;
    let s = 100; const d = v.map((x, i) => { const e = Math.max(0, Math.abs(x - T[i]) - (i === 3 ? tol * .5 : tol)); s -= e * k; return Math.sign(x - T[i]) * e; }); s -= Math.min(12, t.lump * .5) + t.aku * 6; if (t.hasSoft && t.mx - t.mn > 45) s -= 5;
    s = Math.round(clamp(s, 5, 100)); return { score: s, star: s >= K.S3 ? 3 : s >= K.S2 ? 2 : s >= K.PASS ? 1 : 0, d };
  }

  // ---------- 液の面（なべ）：波の式＋光 ----------
  const N = 150;
  const Liq = { h: new Float32Array(N * N), v: new Float32Array(N * N), c: mk(N, N), sw: 0, swv: 0, t: 0, M: 40, q: new Float32Array(1600), q2: new Float32Array(1600), vx: new Float32Array(1600), vy: new Float32Array(1600), mask: new Float32Array(N * N) };
  Liq.g = Liq.c.getContext('2d'); Liq.im = Liq.g.createImageData(N, N);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const d = Math.hypot((x + .5) / N * 2 - 1, (y + .5) / N * 2 - 1); Liq.mask[y * N + x] = clamp((1 - d) * N / 2 / 1.4, 0, 1); }
  Liq.clear = () => { Liq.h.fill(0); Liq.v.fill(0); Liq.q.fill(0); Liq.vx.fill(0); Liq.vy.fill(0); Liq.sw = Liq.swv = 0; };
  Liq.push = (u, v, r, a) => { const cx = (u + 1) / 2 * N, cy = (v + 1) / 2 * N, R = r * N / 2, x0 = Math.max(1, cx - R | 0), x1 = Math.min(N - 2, cx + R + 1 | 0), y0 = Math.max(1, cy - R | 0), y1 = Math.min(N - 2, cy + R + 1 | 0); for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) { const d = ((x - cx) * (x - cx) + (y - cy) * (y - cy)) / (R * R); if (d < 1) Liq.h[y * N + x] += a * (1 - d) * (1 - d); } };
  Liq.step = (th) => {   // th 0＝水 … 1＝とろとろ
    const h = Liq.h, v = Liq.v, c2 = lerp(.24, .06, th), dm = lerp(.982, .72, th), rl = lerp(0, .05, th);
    for (let y = 1; y < N - 1; y++) { let i = y * N + 1; for (let x = 1; x < N - 1; x++, i++) v[i] = (v[i] + (h[i - 1] + h[i + 1] + h[i - N] + h[i + N] - 4 * h[i]) * c2) * dm; }
    for (let i = N; i < N * N - N; i++) { h[i] = (h[i] + v[i]) * (Liq.mask[i] > 0 ? .9985 - rl * .25 : 0); }
    Liq.sw += Liq.swv; Liq.swv *= lerp(.985, .95, th);
  };
  // ルウの色の広がり
  Liq.dye = (u, v, r, a) => { const M = Liq.M, cx = (u + 1) / 2 * M, cy = (v + 1) / 2 * M, R = r * M / 2; for (let y = Math.max(0, cy - R | 0); y <= Math.min(M - 1, cy + R); y++) for (let x = Math.max(0, cx - R | 0); x <= Math.min(M - 1, cx + R); x++) { const d = Math.hypot(x - cx, y - cy) / R; if (d < 1) Liq.q[y * M + x] += a * (1 - d); } };
  Liq.wind = (u, v, du, dv) => { const M = Liq.M, cx = (u + 1) / 2 * M, cy = (v + 1) / 2 * M, R = 7; for (let y = Math.max(1, cy - R | 0); y <= Math.min(M - 2, cy + R); y++) for (let x = Math.max(1, cx - R | 0); x <= Math.min(M - 2, cx + R); x++) { const d = Math.hypot(x - cx, y - cy) / R; if (d < 1) { const i = y * M + x; Liq.vx[i] = lerp(Liq.vx[i], du, (1 - d) * .6); Liq.vy[i] = lerp(Liq.vy[i], dv, (1 - d) * .6); } } };
  Liq.flow = (dt, avg) => { const M = Liq.M, q = Liq.q, o = Liq.q2, vx = Liq.vx, vy = Liq.vy; let s = 0, n = 0; const bo = G.boil * 2;
    for (let y = 0; y < M; y++) for (let x = 0; x < M; x++) { const i = y * M + x, a = (x + .5) / M * 2 - 1, b = (y + .5) / M * 2 - 1; if (a * a + b * b > 1.04) { o[i] = q[i]; continue; } const fx = clamp(x - (vx[i] - b * Liq.swv * 18) * dt * M / 2 + (rnd() - .5) * bo, 0, M - 1.01), fy = clamp(y - (vy[i] + a * Liq.swv * 18) * dt * M / 2 + (rnd() - .5) * bo, 0, M - 1.01), X = fx | 0, Y = fy | 0, p = fx - X, r = fy - Y, j = Y * M + X; const A = q[j] * (1 - p) + q[j + 1] * p, B = q[j + M] * (1 - p) + q[j + M + 1] * p; let c = A * (1 - r) + B * r; const l = x ? q[i - 1] : c, R = x < M - 1 ? q[i + 1] : c, U = y ? q[i - M] : c, D = y < M - 1 ? q[i + M] : c; c += (l + R + U + D - 4 * q[i]) * .07; o[i] = c; s += c; n++; vx[i] *= .96; vy[i] *= .96; }
    Liq.q = o; Liq.q2 = q; const m = s / n; if (m > 1e-6) { const k = avg / m, z = clamp(dt * (.12 + G.boil * .5 + G.stirE * .08), 0, .5); for (let i = 0; i < o.length; i++) o[i] = lerp(o[i] * k, avg, z); } };
  // 色と光。o={ob 玉ねぎの色, tom, th, clear 透明さ}
  const BR0 = [226, 190, 112], BR1 = [186, 116, 48], CU0 = [196, 116, 38], CU1 = [136, 68, 20], CU2 = [92, 42, 14];
  // 画素ごとに毎コマ同じになる数は、先に表にしておく
  const LQ = (() => { const L = [], M = Liq.M; for (let y = 1; y < N - 1; y++) for (let x = 1; x < N - 1; x++) if (Liq.mask[y * N + x] > 0) L.push(y * N + x); const n = L.length, F = () => new Float32Array(n), o = { n, i: Int32Array.from(L), px: F(), py: F(), d2: F(), w: new Int32Array(n), fa: F(), fb: F() }; L.forEach((i, k) => { const px = (i % N + .5) / N * 2 - 1, py = (((i / N) | 0) + .5) / N * 2 - 1, gx = clamp((px + 1) * .5 * M - .5, 0, M - 1.01), gy = clamp((py + 1) * .5 * M - .5, 0, M - 1.01), a = gx | 0, b = gy | 0; o.px[k] = px; o.py[k] = py; o.d2[k] = px * px + py * py; o.w[k] = b * M + a; o.fa[k] = gx - a; o.fb[k] = gy - b; }); return o; })();
  Liq.paint = (o) => {
    const D = Liq.im.data, h = Liq.h, q = Liq.q, M = Liq.M, th = o.th, br = mixc(BR0, BR1, clamp(o.ob, 0, 1)), cs = Math.cos(Liq.sw), sn = Math.sin(Liq.sw), nk = lerp(3.4, 6.2, th), na = lerp(.02, .34, th), t = Liq.t * 6;
    const c0 = o.tom ? mixc(CU0, [206, 84, 30], .5) : CU0, dk = clamp(o.ob * .5 + o.sc * .5, 0, .7);
    const e2 = lerp(1.2, 2.4, th), mask = Liq.mask, sc_ = clamp((dk - .3) * 1.1, 0, 1), nq = na * 7;
    for (let z_ = 0; z_ < LQ.n; z_++) {
      const i = LQ.i[z_], mk_ = mask[i], j = i * 4, px = LQ.px[z_], py = LQ.py[z_], X = px * cs + py * sn, Y = -px * sn + py * cs, u = X * 62 + 90, v = Y * 62 + 120 + t * .25;
      const iu = Math.floor(u), iv = Math.floor(v), au = u - iu, av = v - iv, I0 = iu & 255, I1 = (iu + 1) & 255, J0 = (iv & 255) << 8, J1 = ((iv + 1) & 255) << 8, w0 = (1 - au) * (1 - av), w1 = au * (1 - av), w2 = (1 - au) * av, w3 = au * av, q0 = J0 + I0, q1 = J0 + I1, q2 = J1 + I0, q3 = J1 + I1, n0 = noise[q0] * w0 + noise[q1] * w1 + noise[q2] * w2 + noise[q3] * w3, nx_ = NGX[q0] * w0 + NGX[q1] * w1 + NGX[q2] * w2 + NGX[q3] * w3, ny_ = NGY[q0] * w0 + NGY[q1] * w1 + NGY[q2] * w2 + NGY[q3] * w3;
      let nx = -(h[i + 1] - h[i - 1]) * nk - (nx_ * cs - ny_ * sn) * nq, ny = -(h[i + N] - h[i - N]) * nk - (nx_ * sn + ny_ * cs) * nq;
      const d2 = LQ.d2[z_], e = d2 > .82 ? (d2 - .82) * e2 : 0; nx -= px * e; ny -= py * e;
      const fa = LQ.fa[z_], fb = LQ.fb[z_], w = LQ.w[z_], qa = q[w] + (q[w + 1] - q[w]) * fa, qb = q[w + M] + (q[w + M + 1] - q[w + M]) * fa, C = qa + (qb - qa) * fb;
      const k = 1 - ex(C * 26), k2 = clamp(C * 5.2 + dk + n0 * .13, 0, 1);
      let R = c0[0] + (CU1[0] - c0[0]) * k2, Gg = c0[1] + (CU1[1] - c0[1]) * k2, B = c0[2] + (CU1[2] - c0[2]) * k2; if (sc_ > 0) { const z = sc_; R += (CU2[0] - R) * z; Gg += (CU2[1] - Gg) * z; B += (CU2[2] - B) * z; }
      R = br[0] + (R - br[0]) * k; Gg = br[1] + (Gg - br[1]) * k; B = br[2] + (B - br[2]) * k;
      const ou = u * 1.7 + 40, ov = v * 1.7 + t, oa = Math.floor(ou), ob_ = Math.floor(ov), oc = ou - oa, od = ov - ob_, p0 = (ob_ & 255) << 8, p1 = ((ob_ + 1) & 255) << 8, a0 = oa & 255, a1 = (oa + 1) & 255; let oil = ((noise[p0 + a0] * (1 - oc) + noise[p0 + a1] * oc) * (1 - od) + (noise[p1 + a0] * (1 - oc) + noise[p1 + a1] * oc) * od - .16) * 5; if (oil > 0) { oil = (oil > 1 ? 1 : oil) * o.oil; R += oil * 44; Gg += oil * 20; B -= oil * 8; }
      let L = .9 - nx * .42 - ny * .5; L = L < .45 ? .45 : L > 1.42 ? 1.42 : L; L *= 1 - d2 * .1;
      const rx = px * .42 + nx * 1.5 + .2, ry = py * .42 + ny * 1.5 + .26, s1 = ex(rx * rx * 90 + ry * ry * 150), s2 = ex((rx + .2) * (rx + .2) * 130 + ry * ry * 150), sp = (s1 + s2 * .8) * o.gl * 190 + Math.max(0, -ny * .5 - nx * .3) * 26 * o.gl;
      D[j] = R * L + sp; D[j + 1] = Gg * L + sp * .94; D[j + 2] = B * L + sp * .8;
      D[j + 3] = 255 * mk_ * Math.min(1, lerp(o.clear, 1, Math.min(1, k * 1.25)) + sp / 255);
    }
    Liq.g.putImageData(Liq.im, 0, 0);
  };

  const NGX = new Float32Array(NZ * NZ), NGY = new Float32Array(NZ * NZ); for (let y = 0; y < NZ; y++) for (let x = 0; x < NZ; x++) { NGX[y * NZ + x] = nz(x + 2.2, y) - noise[y * NZ + x]; NGY[y * NZ + x] = nz(x, y + 2.2) - noise[y * NZ + x]; }
  const EX = new Float32Array(512); for (let i = 0; i < 512; i++) EX[i] = Math.exp(-i / 64);
  const ex = v => v > 7.9 ? 0 : EX[(v * 64) | 0];
  // ---------- お皿の上のカレー：ねばりのある流れ ----------
  const PW = 168, PH = 124;
  const Pl = { rice: new Float32Array(PW * PH), c: new Float32Array(PW * PH), d: new Float32Array(PW * PH), im: null, cv: mk(PW, PH), act: 0, amt: 0, parts: [], tops: [], shape: 0 };
  Pl.g = Pl.cv.getContext('2d'); Pl.im = Pl.g.createImageData(PW, PH);
  const RICE = ['まんまる', '半月', 'ほし', 'ねこ'];
  function riceH(s, u, v) {   // u,v は -1〜1（お皿）
    const cap = (d) => d <= 0 ? 0 : Math.min(1, Math.sqrt(Math.min(1, d * 3.4)));
    if (s === 0) return cap(.52 - Math.hypot(u + .2, (v + .02) * .82)); if (s === 1) return u > -.02 ? 0 : cap(Math.min(.8 - Math.hypot(u, v * .92), (-.02 - u) * 1.2));
    if (s === 2) { const x = u + .14, y = v + .02, a = Math.atan2(x, -y), m = TAU / 5, b = Math.abs(((a % m) + m) % m - m / 2), d = Math.hypot(x, y * .84), R = .62 * Math.cos(PI * .3) / Math.cos(b - PI * .3 + .628) * .92; return cap(lerp(.36, .66, Math.pow(b / (m / 2), 1.6)) - d); }
    const x = u + .16, y = v - .06, d = .46 - Math.hypot(x, y * .86), ear = (q) => { const X = Math.abs(x - q), Y = y + .55; return Y < -.14 || Y > .36 ? -1 : (Y + .14) * .52 - X; }; return cap(Math.max(d, ear(-.3), ear(.3)));
  }
  const inPl = (x, y) => { const u = (x + .5) / PW * 2 - 1, v = (y + .5) / PH * 2 - 1; return u * u + v * v; };
  const pMask = new Float32Array(PW * PH); for (let y = 0; y < PH; y++) for (let x = 0; x < PW; x++) pMask[y * PW + x] = inPl(x, y) < .74 ? 1 : 0;
  Pl.setRice = s => { Pl.shape = s; for (let y = 0; y < PH; y++) for (let x = 0; x < PW; x++) Pl.rice[y * PW + x] = riceH(s, (x + .5) / PW * 2 - 1, (y + .5) / PH * 2 - 1) * 2.7; Pl.rc = null; };
  Pl.clear = () => { Pl.c.fill(0); Pl.amt = 0; Pl.parts = []; Pl.tops = []; Pl.act = 0; };
  Pl.add = (u, v, a) => { const cx = (u + 1) / 2 * PW, cy = (v + 1) / 2 * PH, R = 13; for (let y = Math.max(1, cy - R | 0); y <= Math.min(PH - 2, cy + R); y++) for (let x = Math.max(1, cx - R | 0); x <= Math.min(PW - 2, cx + R); x++) { const d = ((x - cx) ** 2 + (y - cy) ** 2) / R / R; if (d < 1) Pl.c[y * PW + x] += a * (1 - d); } Pl.amt += a; Pl.act = 2.6; };
  Pl.step = th => { const c = Pl.c, r = Pl.rice, d = Pl.d, mob = lerp(.24, .17, th), yl = lerp(.004, .02, th); d.fill(0);
    for (let y = 1; y < PH - 1; y++) for (let x = 1; x < PW - 1; x++) { const i = y * PW + x; for (const j of [i + 1, i + PW]) { if (!pMask[i] || !pMask[j]) continue; const s = c[i] + r[i] * .5 - c[j] - r[j] * .5, w = s > 0 ? c[i] : c[j]; if (w < .015) continue; const a = Math.abs(s) - yl; if (a <= 0) continue; const f = Math.sign(s) * Math.min(a * mob * Math.min(1, w * 1.4), w * .2); d[i] -= f; d[j] += f; } }
    for (let i = 0; i < c.length; i++) c[i] += d[i]; };
  Pl.paint = (o, up) => { up = up || 1; let w0 = PW, h0 = PH, c = Pl.c, r = Pl.rice, im = Pl.im;
    if (up > 1) { w0 = PW * up; h0 = PH * up; const c2 = new Float32Array(w0 * h0), r2 = new Float32Array(w0 * h0); for (let y = 0; y < h0; y++) for (let x = 0; x < w0; x++) { const fx = clamp((x + .5) / up - .5, 0, PW - 1.01), fy = clamp((y + .5) / up - .5, 0, PH - 1.01), a = fx | 0, b = fy | 0, p = sm(0, 1, fx - a) * .5 + (fx - a) * .5, q = sm(0, 1, fy - b) * .5 + (fy - b) * .5, i = b * PW + a, j = y * w0 + x; c2[j] = lerp(lerp(c[i], c[i + 1], p), lerp(c[i + PW], c[i + PW + 1], p), q); r2[j] = lerp(lerp(r[i], r[i + 1], p), lerp(r[i + PW], r[i + PW + 1], p), q); } c = c2; r = r2; }
    if (Pl.cv.width !== w0) { Pl.cv.width = w0; Pl.cv.height = h0; } if (im.width !== w0) im = Pl.im = Pl.g.createImageData(w0, h0); const D = im.data, nn = w0;
    for (let y = 1; y < h0 - 1; y++) for (let x = 1; x < nn - 1; x++) { const i = y * nn + x, j = i * 4, w = c[i]; if (w < .02) { D[j + 3] = 0; continue; }
      const u = x * .62 / up, v = y * .62 / up, n0 = nz(u, v), sx = ((c[i + 1] - c[i - 1]) + (r[i + 1] - r[i - 1]) * .35) * up, sy = ((c[i + nn] - c[i - nn]) + (r[i + nn] - r[i - nn]) * .35) * up, px = x / nn * 2 - 1, py = y / h0 * 2 - 1; let nx = -sx * .95 - (nz(u + 2, v) - n0) * .7, ny = -sy * .95 - (nz(u, v + 2) - n0) * .7;
      const cu = o.tom ? [206, 88, 32] : CU0, k2 = clamp(o.cc * 5.2 + o.dk + n0 * .13 + w * .12, 0, 1); let R = lerp(cu[0], CU1[0], k2), G2 = lerp(cu[1], CU1[1], k2), B = lerp(cu[2], CU1[2], k2); const tn = clamp(1 - w * 2.2, 0, 1); R += tn * 52; G2 += tn * 34; B += tn * 4; const oil = clamp((nz(u * 2.1 + 40, v * 2.1) - .2) * 5, 0, 1); R += oil * 34; G2 += oil * 14;
      const L = clamp(.93 - nx * .4 - ny * .5, .5, 1.4), rx = px * .4 + nx * 1.1 + .2, ry = py * .4 + ny * 1.1 + .3, sp = (Math.exp(-(rx * rx * 60 + ry * ry * 95)) + .8 * Math.exp(-((rx + .24) ** 2 * 90 + ry * ry * 95))) * 95 * (.55 + n0 * .9) + clamp(-ny * .55 - nx * .35, 0, 1.6) * 44;
      D[j] = R * L + sp; D[j + 1] = G2 * L + sp * .94; D[j + 2] = B * L + sp * .8; D[j + 3] = 255 * sm(.02, .2, w) * clamp((.755 - px * px - py * py) * 22, 0, 1) * lerp(.72, 1, clamp(o.cc * 9, 0, 1)); }
    Pl.g.putImageData(im, 0, 0); };
  // ================= 絵 =================
  const cv = $('ctCv'), cx2 = cv.getContext('2d', { alpha: false }); let W = 345, Hh = 460, S = 1, dpr = 1, bg = {}, T = 0, vis = true;
  const ptr = { x: 0, y: 0, sx: 0, sy: 0, down: false, vx: 0, vy: 0, t: 0, mv: 0 };
  let bubs = [], steam = [], pops = [], fx = [], poke = null, chop = null, tray = null, pourA = 0, shake = 0, demo = 0, fallT = 0, ladle = { x: 0, y: 0, a: 0 }, eatT = 0, last = null;
  const rr = (g, x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
  const lg = (g, x0, y0, x1, y1, ...st) => { const q = g.createLinearGradient(x0, y0, x1, y1); st.forEach((s, i) => Array.isArray(s) ? q.addColorStop(s[0], s[1]) : q.addColorStop(i / (st.length - 1), s)); return q; };
  const el = (g, x, y, a, b, r) => { g.beginPath(); g.ellipse(x, y, Math.max(0, a), Math.max(0, b), r || 0, 0, TAU); };
  const F = '"Hiragino Maru Gothic ProN","Yu Gothic UI","Noto Sans JP",sans-serif';
  function txt(g, s, x, y, sz, col, al, st) { g.font = `800 ${sz}px ${F}`; g.textAlign = al || 'center'; g.textBaseline = 'middle'; if (st) { g.strokeStyle = st; g.lineWidth = sz * .26; g.lineJoin = 'round'; g.strokeText(s, x, y); } g.fillStyle = col; g.fillText(s, x, y); }
  function size() { const w = cv.clientWidth || 345, h = cv.clientHeight || 460; dpr = Math.min(2, window.devicePixelRatio || 1); Hh = 460; S = h / Hh; W = w / S; cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); bg = {}; flm = {}; flmN = 0; bbK = ''; G && G.on && G.on.forEach(o => { o.c0 = o.c1 = null; }); G && G.parts && G.parts.forEach(o => { o.fs = null; }); }
  const pre = (key, f) => { if (!bg[key]) { const c = mk(cv.width, cv.height), g = c.getContext('2d', { alpha: false }); g.scale(S * dpr, S * dpr); f(g); g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(c, 0, 0, c.width - 1, c.height - 1, 0, 0, c.width, c.height); bg[key] = c; } const t = cx2.getTransform(); cx2.setTransform(1, 0, 0, 1, 0, 0); cx2.drawImage(bg[key], 0, 0); cx2.setTransform(t); };
  function wood(g, x, y, w, h, a, b, seed, vert) { g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); g.fillStyle = a; g.fillRect(x, y, w, h); const r = mulb(seed); g.strokeStyle = b; for (let i = 0; i < 70; i++) { const p = r(), q = r(); g.globalAlpha = .08 + r() * .22; g.lineWidth = .5 + r() * 2; g.beginPath(); if (vert) { const X = x + p * w; g.moveTo(X, y); g.bezierCurveTo(X + q * 9, y + h * .3, X - q * 9, y + h * .7, X + 3, y + h); } else { const Y = y + p * h; g.moveTo(x, Y); g.bezierCurveTo(x + w * .3, Y + q * 9, x + w * .7, Y - q * 9, x + w, Y + 3); } g.stroke(); } g.restore(); g.globalAlpha = 1; }

  // ---------- こんろ・なべ ----------
  const PX = () => W / 2, PY = 178, RX = 153, RY = 112;
  function kitchen(g) {
    const top = 62; g.fillStyle = lg(g, 0, 0, 0, top, '#d7c7a7', '#b79f79'); g.fillRect(0, 0, W, top);
    for (let y = 0; y < 2; y++) for (let x = -1; x < W / 34 + 1; x++) { const X = x * 34 + (y % 2) * 17, r = nz(x * 31 + 5, y * 77 + 9); g.fillStyle = css([222 + r * 30, 208 + r * 30, 176 + r * 34]); rr(g, X + 1.5, y * 31 - 2, 31, 28, 4); g.fill(); g.strokeStyle = 'rgba(255,255,255,.5)'; g.lineWidth = 1; g.beginPath(); g.moveTo(X + 5, y * 31 + 1); g.lineTo(X + 29, y * 31 + 1); g.stroke(); }
    g.fillStyle = lg(g, 0, top, 0, Hh, '#55504c', '#37322f', '#26211f'); g.fillRect(0, top, W, Hh - top); g.fillStyle = 'rgba(255,255,255,.16)'; g.fillRect(0, top, W, 2.5); shadow(g, W / 2, top + 4, W * .7, 16, .5);
    const x = W / 2, y = 330; for (let i = 0; i < 3; i++) { g.strokeStyle = ['rgba(0,0,0,.5)', '#1c1817', 'rgba(255,255,255,.12)'][i]; g.lineWidth = [15, 9, 1.4][i]; g.lineCap = 'round'; const o = i === 2 ? -3 : i === 0 ? 4 : 0; for (const [a, b, c, d] of [[-168, 6, -70, 18], [168, 6, 70, 18], [-96, 58, -46, 34], [96, 58, 46, 34], [0, 66, 0, 40]]) { g.beginPath(); g.moveTo(x + a, y + b + o); g.lineTo(x + c, y + d + o); g.stroke(); } }
    g.fillStyle = lg(g, 0, 404, 0, Hh, '#8f877d', '#5f5850'); g.fillRect(0, 406, W, Hh - 406); g.fillStyle = 'rgba(255,255,255,.4)'; g.fillRect(0, 406, W, 1.6);
    if (W > 560) { sideProps(g); }
  }
  function sideProps(g) {
    // 広い画面だけ：左に材料の器、右に調味料のびん
    const bowl = (x, y, r, c) => { shadow(g, x + 4, y + r * .55, r * 1.25, r * .7, .8); g.fillStyle = lg(g, x - r, 0, x + r, 0, '#7e4b2c', '#d9a06b', '#8a5230'); g.beginPath(); g.moveTo(x - r, y); g.bezierCurveTo(x - r * .9, y + r * .95, x + r * .9, y + r * .95, x + r, y); g.fill(); g.fillStyle = '#5b3018'; el(g, x, y, r, r * .52); g.fill(); g.fillStyle = c; el(g, x, y + 2, r * .86, r * .42); g.fill(); };
    const L = W / 2 - 280; bowl(L, 150, 42, '#c9441d'); bowl(L - 6, 262, 36, '#dca11c'); bowl(L + 58, 212, 26, '#4b2a16'); const r = mulb(3); for (let i = 0; i < 240; i++) { const a = r() * TAU, d = Math.sqrt(r()); for (const [x, y, q, c] of [[L, 150, 34, '#e8683a'], [L - 6, 262, 29, '#f3c654'], [L + 58, 212, 21, '#7a4a28']]) { g.fillStyle = c; g.globalAlpha = .7; el(g, x + Math.cos(a) * d * q, y + 1 + Math.sin(a) * d * q * .48, 1.2, .9); g.fill(); } } g.globalAlpha = 1;
    const jar = (x, y, h, c) => { shadow(g, x + 6, y + h, 34, 13, .8); g.fillStyle = lg(g, x - 21, 0, x + 21, 0, 'rgba(200,220,220,.65)', 'rgba(255,255,255,.35)', 'rgba(120,140,140,.7)'); rr(g, x - 21, y, 42, h, 9); g.fill(); g.fillStyle = c; rr(g, x - 17, y + h * .36, 34, h * .58, 6); g.fill(); g.fillStyle = 'rgba(255,255,255,.55)'; rr(g, x - 15, y + 8, 5, h - 18, 2.5); g.fill(); g.fillStyle = lg(g, x - 20, 0, x + 20, 0, '#6b4024', '#c08a55', '#6b4024'); rr(g, x - 19, y - 13, 38, 17, 4); g.fill(); };
    const Rr = W / 2 + 236; jar(Rr, 104, 74, '#b5502a'); jar(Rr + 54, 118, 62, '#d2a53c'); jar(Rr + 30, 226, 80, '#54301b');
  }
  // ---------- 描いた絵の使い回し（重い所だけ）----------
  let flm = {}, flmN = 0, bkt = 0;   // bkt：この1コマで作り直してよい数
  const layer = (g, name, key, x, y, w, h, f, hole) => { const k = S * dpr; x = Math.floor(x * k) / k; y = Math.floor(y * k) / k; let q = bg[name]; if (!q || q.key !== key) { const cw = Math.ceil(w * k), ch = Math.ceil(h * k), c = q && q.c.width === cw && q.c.height === ch ? q.c : mk(cw, ch), t = c.getContext('2d'); t.setTransform(1, 0, 0, 1, 0, 0); t.clearRect(0, 0, cw, ch); t.setTransform(k, 0, 0, k, -x * k, -y * k); f(t); q = bg[name] = { key, c, x, y, w: cw / k, h: ch / k }; }
    if (!hole) return g.drawImage(q.c, q.x, q.y, q.w, q.h);   // hole：まん中の見えない四角は、はぶく
    const [a, b, c, d] = hole.map((v, i) => Math.round((v - (i % 2 ? q.y : q.x)) * k)), CW = q.c.width, CH = q.c.height, bit = (sx, sy, sw, sh) => g.drawImage(q.c, sx, sy, sw, sh, q.x + sx / k, q.y + sy / k, sw / k, sh / k); bit(0, 0, CW, b); bit(0, d, CW, CH - d); bit(0, b, a, d - b); bit(c, b, CW - c, d - b); };
  const spr = (R, f, old) => { const k = S * dpr, n = Math.ceil(R * 2 * k), c = old && old.c.width === n ? old.c : mk(n, n), t = c.getContext('2d'); t.setTransform(1, 0, 0, 1, 0, 0); t.clearRect(0, 0, n, n); t.setTransform(k, 0, 0, k, n / 2, n / 2); f(t); return { c, r: n / 2 / k, w: n / k }; };
  const put = (g, q, x, y, a) => { g.globalAlpha = a; g.drawImage(q.c, x - q.r, y - q.r, q.w, q.w); g.globalAlpha = 1; };
  function flamesC(g) {
    if (G.fire < .02) return; const f = Math.max(1, Math.round(G.fire * 14)), fr = RM ? 0 : Math.floor(T * 20) % 12, k = f * 16 + fr, k0 = S * dpr, x = Math.floor((PX() - 150) * k0) / k0, y = Math.floor(276 * k0) / k0; if (!flm[k]) { if (flmN > 36) { flm = {}; flmN = 0; } flmN++; const d = S * dpr, c = mk(300 * d, 112 * d), t = c.getContext('2d', { alpha: false }); t.drawImage(bg.kit, -Math.round(x * d), -Math.round(y * d)); t.setTransform(d, 0, 0, d, -x * d, -y * d); flames(t, f / 14, fr / 12 * TAU); flm[k] = c; }
    g.drawImage(flm[k], x, y, flm[k].width / k0, flm[k].height / k0);
  }
  function petalC(g, slot, o, x, y, k, coat, al) {
    const key = Math.round(o.b * 28) + '_' + Math.round(o.w * 5) + '_' + Math.round(o.a * 9) + '_' + (k * 5 | 0) + '_' + (coat ? coat.q === undefined ? 'c' + (coat.c[0] >> 3) + (coat.c[2] >> 3) : coat.q : ''); let q = o[slot]; if (!q || (q.key !== key && bkt > 0)) { bkt--; q = o[slot] = spr(o.len * k * .5 + 6, t => petal(t, o, 0, 0, k, coat, 1), q); q.key = key; } put(g, q, x, y, al);
  }
  function flames(g, F0, ph) {
    const f = F0, n = 26, bx = PX(), by = 316; g.save(); g.globalCompositeOperation = 'lighter';
    for (let i = 0; i < n; i++) { const a = PI * (i + .5) / n, x = bx + Math.cos(a) * 104, y = by + Math.sin(a) * 34, l = (9 + 27 * f) * (.8 + .26 * Math.sin(ph + i * 2.3) + .14 * Math.sin(ph * 2 + i)), ox = Math.cos(a) * l * .5;
      g.fillStyle = lg(g, x, y, x, y - l, 'rgba(40,110,255,.85)', 'rgba(90,170,255,.55)', f > .72 ? 'rgba(255,150,50,.6)' : 'rgba(120,190,255,0)'); g.beginPath(); g.moveTo(x - 5, y); g.quadraticCurveTo(x - 5 + ox * .2, y - l * .5, x + ox, y - l); g.quadraticCurveTo(x + 6 + ox * .2, y - l * .5, x + 5, y); g.quadraticCurveTo(x, y + 4, x - 5, y); g.fill(); }
    g.globalAlpha = .25 + f * .3; g.drawImage(soft_blue, bx - 150, by - 20, 300, 90); g.restore();
  }
  const soft_blue = soft('70,130,255', .8);
  function potBack(g) {
    const x = PX(), y = PY; shadow(g, x + 6, 342, 178, 44, 1);
    for (const s of [-1, 1]) { g.strokeStyle = '#0d3033'; g.lineWidth = 15; g.lineCap = 'round'; g.beginPath(); g.moveTo(x + s * (RX - 6), y + 26); g.quadraticCurveTo(x + s * (RX + 24), y + 22, x + s * (RX - 2), y + 62); g.stroke(); g.strokeStyle = '#2f7f80'; g.lineWidth = 9; g.stroke(); g.strokeStyle = 'rgba(255,255,255,.35)'; g.lineWidth = 2; g.beginPath(); g.moveTo(x + s * (RX - 4), y + 23); g.quadraticCurveTo(x + s * (RX + 21), y + 20, x + s * (RX + 2), y + 52); g.stroke(); }
    g.beginPath(); g.moveTo(x - RX - 3, y); g.bezierCurveTo(x - RX - 2, y + 90, x - 128, y + 128, x - 104, y + 140); g.quadraticCurveTo(x, y + 180, x + 104, y + 140); g.bezierCurveTo(x + 128, y + 128, x + RX + 2, y + 90, x + RX + 3, y); g.closePath(); g.fillStyle = lg(g, x - RX, 0, x + RX, 0, [0, '#0e3a3d'], [.16, '#2c8182'], [.3, '#58aaa4'], [.42, '#2b7f80'], [.75, '#185356'], [1, '#0a2a2d']); g.fill();
    g.save(); g.clip(); g.fillStyle = lg(g, 0, y + 90, 0, y + 162, 'rgba(0,0,0,0)', 'rgba(5,16,20,.62)'); g.fillRect(x - RX, y, RX * 2, 190); if (G.fire > .02) { g.globalCompositeOperation = 'lighter'; g.globalAlpha = .28 * G.fire; g.drawImage(soft_blue, x - 130, y + 100, 260, 90); } g.restore();
    el(g, x, y, RX + 4, RY + 4); g.fillStyle = lg(g, x - RX, y - RY, x + RX, y + RY, '#fdf8ea', '#b9ac94', '#f7efdc'); g.fill(); g.strokeStyle = 'rgba(20,40,40,.55)'; g.lineWidth = 1; g.stroke();
    el(g, x, y, RX - 2, RY - 2); g.fillStyle = lg(g, 0, y - RY, 0, y + RY, [0, '#a3957c'], [.35, '#d9ccb2'], [1, '#f3ead6']); g.fill();
  }
  function floorE() { return { x: PX(), y: PY + 26, rx: 133, ry: 90 }; }
  function surfE() { const l = clamp((G.water + G.rouxIn * 14) / 1000, 0, 1), k = Math.pow(l, .6); return { x: PX(), y: PY + lerp(26, 5, k), rx: lerp(133, 149, k), ry: lerp(90, 107, k) }; }
  function potFloor(g) {
    const e = floorE(); el(g, e.x, e.y, e.rx, e.ry); g.fillStyle = lg(g, 0, e.y - e.ry, 0, e.y + e.ry, '#d3c5a8', '#efe5ce'); g.fill(); g.save(); g.clip(); shadow(g, e.x, e.y - e.ry, e.rx, 40, .35);
    const st = clamp(G.onB * .9 + G.onX * .6, 0, 1); if (st > .05) { const r = mulb(5); for (let i = 0; i < 26; i++) { const a = r() * TAU, d = Math.sqrt(r()) * .85, w = 26 + r() * 40; g.globalAlpha = st * (.12 + r() * .16); g.drawImage(SHD, e.x + Math.cos(a) * d * e.rx - w / 2, e.y + Math.sin(a) * d * e.ry - w / 3, w, w * .66); } g.globalAlpha = 1; }
    // 油のつや
    g.fillStyle = 'rgba(235,190,70,.24)'; el(g, e.x, e.y + 4, e.rx * .8, e.ry * .78); g.fill(); g.fillStyle = 'rgba(255,255,240,.55)'; el(g, e.x - 58, e.y - 36, 26, 7, -.4); g.fill(); g.restore();
  }
  const curryC = () => { const k = clamp(conc() * 5.2 + clamp(G.onB * .5 + G.scorch * .5, 0, .6), 0, 1); return mixc(G.tomato ? mixc(CU0, [206, 84, 30], .5) : CU0, CU1, k); };
  function coatOf() { const c = conc(); if (c < .008) return null; const q = Math.min(6, Math.round(c * 60)); return { q, c: curryC().map((v, i) => v * [.98, .92, .85][i]), a: .2 + q * .075, g: .34 + q * .045 }; }
  function sprOf(p, ppc, coat, sc) {
    const a = Math.round(p.sear * 7), b = Math.round((p.sh || 1) * 12), rd = p.k === 1 ? Math.round(clamp(p.ks / ktOpt(p.id) / 4.5, 0, 1) * 4) : 0, key = a + '_' + (coat ? coat.q : -1) + '_' + b + '_' + rd + '_' + (sc || 1); if (p.key === key && p.spr) return p.spr; p.key = key;
    return p.spr = p.k === 1 ? pieceSprite(p, ppc * (b / 12) * (sc || 1), p.rot, clamp(ING[p.id].h * 2.6, 4, 9) * (sc || 1), a / 7, coat, rd / 4) : miniSprite(p.id, p.R * 1.08 * ppc * (sc || 1), a / 7, coat, p.seed);
  }
  function petal(g, o, x, y, k, coat, al) {   // 玉ねぎ1枚：三日月の形の、うすい皮
    const c = ramp(ONR, o.b), sh = lerp(1, .8, clamp(o.b, 0, 1)), l = o.len * k * .5 * sh, w = o.th * k * lerp(.8, 1.25, o.w), ca = Math.cos(o.a), sa = Math.sin(o.a) * .82, bn = l * o.bend * 1.5, tr = coat ? .9 : lerp(.74, .97, clamp(Math.abs(o.b - .14) * 3.2, 0, 1)), C = coat ? mixc(c, coat.c, Math.min(.8, coat.a * 1.25)) : c;
    const P = (u, v) => [x + ca * u - Math.sin(o.a) * v, y + sa * u + Math.cos(o.a) * v * .82], A = P(-l, 0), B = P(l, 0), M1 = P(0, bn + w), M2 = P(0, bn - w * .9);
    const sh_ = (dx, dy) => { g.beginPath(); g.moveTo(A[0] + dx, A[1] + dy); g.quadraticCurveTo(M1[0] + dx, M1[1] + dy, B[0] + dx, B[1] + dy); g.quadraticCurveTo(M2[0] + dx, M2[1] + dy, A[0] + dx, A[1] + dy); g.closePath(); };
    g.lineJoin = 'round'; g.lineCap = 'round'; if (!coat) { g.fillStyle = 'rgba(70,35,5,.24)'; sh_(1.5, 3.6); g.fill(); } sh_(0, 1.4); g.fillStyle = css([C[0] * .78, C[1] * .7, C[2] * .56], al * tr); g.fill(); sh_(0, 0); g.fillStyle = css(C, al * tr); g.fill(); g.strokeStyle = css([C[0] * .78, C[1] * .72, C[2] * .6], al * .75); g.lineWidth = .8; g.stroke();
    const li = clamp(1 - o.b * .55, .3, 1); for (const q of [.32, -.2]) { const m = P(0, bn + w * q), a = P(-l * .82, w * q * .16), b = P(l * .82, w * q * .16); g.strokeStyle = q > 0 ? css([C[0] * .82, C[1] * .8, C[2] * .7], al * .5) : `rgba(255,255,238,${.72 * li * al})`; g.lineWidth = q > 0 ? .8 : 1.5; g.beginPath(); g.moveTo(a[0], a[1]); g.quadraticCurveTo(m[0], m[1], b[0], b[1]); g.stroke(); }
  }
  function addSteam(x, y, a, r) { if (steam.length < (RM ? 6 : 26)) steam.push({ x, y, r: r || 26, t: 0, l: 2.2 + rnd() * 1.6, a, s: rnd() * TAU }); }
  function drawSteam(g, dt) { for (const s of steam) { s.t += dt; const k = s.t / s.l; if (k >= 1) { s.d = 1; continue; } s.y -= dt * (26 + k * 18); s.x += Math.sin(s.s + s.t * 1.3) * dt * 11; const r = s.r * (1 + k * 1.7); g.globalAlpha = s.a * Math.sin(Math.min(1, k * 1.15) * PI); g.save(); g.translate(s.x, s.y); g.rotate(s.s + s.t * .25); g.drawImage(PUFF, -r, -r, r * 2, r * 2); g.restore(); } g.globalAlpha = 1; steam = steam.filter(s => !s.d); }

  const holeOf = e => [e.x - e.rx * .74, e.y - e.ry * .64, e.x + e.rx * .74, e.y + e.ry * .64];
  let lite = false, slow = 0, liqN = 0, liqK = '';   // おそい端末だけ、液の面を1コマおきにぬる
  const pace = dt => { slow = lerp(slow, dt, .04); if (slow > 1 / 50) lite = true; else if (slow < 1 / 58) lite = false; };
  function potScene(g, dt) {
    const wet = G.water > 0, x = PX(), pf = Math.round(G.fire * 14), st0 = Math.round(clamp(G.onB * .9 + G.onX * .6, 0, 1) * 14); bkt = 10; g.imageSmoothingQuality = 'low'; pre('kit', kitchen); flamesC(g);
    layer(g, 'pot', pf + '_' + st0, x - RX - 34, PY - RY - 8, RX * 2 + 68, 322, t => { potBack(t); t.save(); el(t, x, PY, RX - 2, RY - 2); t.clip(); potFloor(t); t.restore(); }, wet && conc() > .06 ? holeOf(surfE()) : null); g.save(); if (!wet) { el(g, x, PY, RX - 2, RY - 2); if (fallT > 0) g.clip(); }
    const e = wet ? surfE() : floorE(), f0 = floorE(), kx = e.rx / PR, ky = e.ry / PR, coat = wet ? coatOf() : null, th = visc() / 100, cc = conc(), clear = clamp(1 - cc * 14, 0, 1);
    const at = p => [e.x + p.x * kx, e.y + p.y * ky - (p.y > 0 ? p.y / PR * 9 : 0)], drop = fallT > 0 ? fallT * fallT * 260 : 0;
    const L = G.parts.slice().sort((a, b) => a.y - b.y);
    if (!wet) {
      const all = G.on.concat(G.step === 'fry' ? L : []).sort((a, b) => (a.k ? a.y + 2 : a.y) - (b.k ? b.y + 2 : b.y));
      for (const o of all) { const [X, Y] = at(o); if (!o.k) petalC(g, 'c0', o, X, Y - (o.h ? Math.sin(T * 34 + o.a * 9) * .35 * clamp((G.panT - 100) / 80, 0, 1) : 0), kx, null, .97); else { const s = sprOf(o, kx, null), dy = drop * (.7 + o.sink * .6); if (dy < 200) shadow(g, X + 2, Y + s.hp, s.rx * 1.25, s.ry * 1.2, .75 * (1 - Math.min(1, dy / 200))); g.drawImage(s.c, X - s.ox, Y - s.oy - s.hp * .5 - dy, s.w, s.h); } }
      if (G.panT > 105) { const n = (G.panT - 90) / 40; for (let i = 0; i < n * 2; i++) if (G.on.length) { const o = G.on[(rnd() * G.on.length) | 0], [X, Y] = at(o); g.fillStyle = `rgba(255,${230 - G.onB * 60},150,${.4 + rnd() * .4})`; el(g, X + (rnd() - .5) * 26, Y + 5 + rnd() * 5, 1 + rnd() * 1.9, 1 + rnd() * 1.3); g.fill(); }
        if (!RM && rnd() < dt * n * 5) fx.push({ x: x + (rnd() - .5) * 180, y: e.y + (rnd() - .5) * 90, vx: (rnd() - .5) * 60, vy: -60 - rnd() * 70, t: 0, l: .5, c: '#ffdf8a', r: 1.3 });
        if (rnd() < dt * n * 2.6) addSteam(x + (rnd() - .5) * 170, e.y - 10 + (rnd() - .5) * 70, G.onX > .25 ? .24 : .13, 22); }
    } else {
      // しずんだ具 → 液の面 → うかんだ具
      if (clear > .02) { for (const o of G.on) petalC(g, 'c0', o, e.x + o.x * kx * .95, e.y + o.y * ky * .95 + 7, kx * .95, null, .9); for (const p of L) { const [X, Y] = at(p), s = sprOf(p, kx, coat); g.drawImage(s.c, X - s.ox, Y - s.oy + 5, s.w, s.h); } }
      const lk = [e.rx, e.ry, S, W].join(), skip = lite && lk === liqK && liqN++ % 2 === 0; liqK = lk; if (!skip) Liq.paint({ ob: G.onB * 1.05, tom: G.tomato, th, sc: G.scorch, oil: .3 + cc * 4, gl: .65 + Math.min(.45, cc * 3), clear: lerp(.36, .2, clear) + clamp(G.onB, 0, 1) * .18 });
      if (!lite) g.drawImage(Liq.c, e.x - e.rx, e.y - e.ry, e.rx * 2, e.ry * 2); else { const k = S * dpr, w = Math.ceil(e.rx * 2 * k), h = Math.ceil(e.ry * 2 * k); if (!Liq.up || Liq.up.width !== w || Liq.up.height !== h) { Liq.up = mk(w, h); } if (!skip || !Liq.ok) { const t = Liq.up.getContext('2d'); t.clearRect(0, 0, w, h); t.drawImage(Liq.c, 0, 0, w, h); Liq.ok = 1; } g.drawImage(Liq.up, e.x - e.rx, e.y - e.ry, w / k, h / k); }
      const cl = cc > .008 ? curryC() : mixc(BR0, BR1, clamp(G.onB, 0, 1)), dcl = css(cl.map(v => v * .52), .5);
      g.save(); if (drop > 0) { el(g, e.x, e.y, e.rx - 1, e.ry - 1); g.clip(); }
      G.on.forEach((o, i) => { const v = Math.sin(o.a * 3 + T * .5 + i); if (i % 3 === 0 || v < -.1) return; const [X, Y] = at(o); petalC(g, 'c1', o, X, Y, kx * .92, coat || { c: cl, a: .2 }, .5 + v * .35); });
      for (const p of L) { const v = clamp(p.sink * 1.55 - .42 + Math.sin(p.ph + T * .7) * .13 + (1 - th) * .05, 0, 1); if (v < .08) continue; const [X, Y0] = at(p), s = sprOf(p, kx, coat), bob = Math.sin(p.ph * 3 + T * (2 + G.boil * 5)) * (.6 + G.boil * 1.6) * (1 - th * .6), Y = Y0 - v * 3 + bob, dy = drop; if (!dy) { const vk = Math.round(v * 7), key = p.key + '_' + vk + '_' + (cl[0] >> 3) + '_' + (cl[2] >> 3) + (cc > .008 ? 'c' : ''); let q = p.fs; if (!q || (q.key !== key && bkt > 0)) { bkt -= 3; const R = Math.max(s.rx, s.ry + s.hp, s.w - s.ox, s.ox, s.oy + 3, s.h - s.oy) + 9; q = p.fs = spr(R, t => floatP(t, s, vk / 7, cl, dcl, cc), q); q.key = key; } put(g, q, X, Y, Math.min(1, v * 3.4)); continue; } g.globalAlpha = Math.min(1, v * 3.4);
        el(g, X, Y + s.hp * .7, s.rx + 3.5, s.ry + 3); g.fillStyle = dcl; g.fill(); g.drawImage(s.c, X - s.ox, Y - s.oy - 2 - dy, s.w, s.h);
        const q = g.globalAlpha; g.globalAlpha = q * lerp(.92, .55, v); g.strokeStyle = css(cl, cc > .008 ? 1 : .55); g.lineWidth = 6.5 * (1.15 - v * .5); g.lineCap = 'round'; g.beginPath(); g.ellipse(X, Y + s.hp - 1, s.rx + 1, s.ry + 1, 0, .22, PI - .22); g.stroke(); g.globalAlpha = q * .55; g.strokeStyle = '#ffeec4'; g.lineWidth = 1; g.beginPath(); g.ellipse(X, Y + s.hp + 3, s.rx + 3, s.ry + 2, 0, .5, PI - .9); g.stroke(); g.globalAlpha = 1; }
      for (const a of G.aku) { const r = a.r * kx, key = Math.round(r) + '_' + S; if (!a.fs || a.fs.key !== key) { a.fs = spr(r * 1.6 + 4, t => foam(t, 0, 0, r, a.a), a.fs); a.fs.key = key; } const m = Math.min(1, (PR * .97 - a.r) / Math.max(.1, Math.hypot(a.x, a.y))); put(g, a.fs, e.x + a.x * m * kx, e.y + a.y * m * ky - 2, 1); }
      for (const b of G.blocks) { const k = Math.cbrt(b.m / K.BLOCK), X = e.x + b.x * kx, Y = e.y + b.y * ky - Math.max(0, .28 - b.age) * 240; shadow(g, X, Y + 9, 30 * k, 16 * k, .8); rouxBlock(g, X, Y, 19 * k, b.a, 1 - k); }
      if (G.lump > .5) { const n = Math.min(26, G.lump * .9), r = mulb(77); for (let i = 0; i < n; i++) { const a = r() * TAU + Liq.sw, d = Math.sqrt(r()) * .85, X = e.x + Math.cos(a) * d * e.rx, Y = e.y + Math.sin(a) * d * e.ry, q = 3 + r() * 4; shadow(g, X, Y + 2, q * 1.7, q * 1.2, .8); g.fillStyle = '#7d3d12'; el(g, X, Y, q, q * .75, r() * 3); g.fill(); g.fillStyle = 'rgba(255,220,160,.5)'; el(g, X - q * .3, Y - q * .3, q * .3, q * .15); g.fill(); } }
      if (G.scorch > .12) { const r = mulb(31); for (let i = 0; i < G.scorch * 60; i++) { const a = r() * TAU + Liq.sw, d = Math.sqrt(r()) * .92; g.fillStyle = 'rgba(28,14,8,.8)'; el(g, e.x + Math.cos(a) * d * e.rx, e.y + Math.sin(a) * d * e.ry, 1 + r() * 2.2, .8 + r() * 1.2, r() * 3); g.fill(); } }
      drawBubs(g, e, cl, th); g.restore();
      // 液の外にはみ出した分は、なべの内がわの絵でかくす（切りぬきより軽い）
      layer(g, 'rim', Math.round(e.ry * 3), x - RX, PY - RY, RX * 2, RY * 2, t => { el(t, x, PY, RX - 2, RY - 2); t.fillStyle = lg(t, 0, PY - RY, 0, PY + RY, [0, '#a3957c'], [.35, '#d9ccb2'], [1, '#f3ead6']); t.fill(); t.globalCompositeOperation = 'destination-out'; el(t, e.x, e.y, e.rx - .5, e.ry - .5); t.fill(); t.globalCompositeOperation = 'source-over'; }, holeOf(e));
      const st = clamp((G.Tw - 55) / 45, 0, 1); if (rnd() < dt * st * (3 + G.boil * 6)) addSteam(x + (rnd() - .5) * 210, e.y - 14 + (rnd() - .5) * 80, .1 + st * .1 + G.boil * .05, 30);
    }
    g.restore();
    // ふちの手前のつや
    g.strokeStyle = 'rgba(255,255,255,.85)'; g.lineWidth = 2; g.beginPath(); g.ellipse(x, PY, RX + 2, RY + 2, 0, .5, 1.25); g.stroke(); g.strokeStyle = 'rgba(60,40,20,.28)'; g.lineWidth = 5; g.beginPath(); g.ellipse(x, PY, RX - 4, RY - 4, 0, PI * 1.02, PI * 1.98); g.stroke();
  }
  function floatP(g, s, v, cl, dcl, cc) { el(g, 0, s.hp * .7, s.rx + 3.5, s.ry + 3); g.fillStyle = dcl; g.fill(); g.drawImage(s.c, -s.ox, -s.oy - 2, s.w, s.h); g.globalAlpha = lerp(.92, .55, v); g.strokeStyle = css(cl, cc > .008 ? 1 : .55); g.lineWidth = 6.5 * (1.15 - v * .5); g.lineCap = 'round'; g.beginPath(); g.ellipse(0, s.hp - 1, s.rx + 1, s.ry + 1, 0, .22, PI - .22); g.stroke(); g.globalAlpha = .55; g.strokeStyle = '#ffeec4'; g.lineWidth = 1; g.beginPath(); g.ellipse(0, s.hp + 3, s.rx + 3, s.ry + 2, 0, .5, PI - .9); g.stroke(); g.globalAlpha = 1; }
  function foam(g, x, y, r, s) { const q = mulb(s * 1e4 | 0); g.save(); for (let i = 0; i < 15; i++) { const a = q() * TAU, d = Math.sqrt(q()) * r, w = r * (.24 + q() * .34), X = x + Math.cos(a) * d, Y = y + Math.sin(a) * d * .7; g.fillStyle = q() < .5 ? 'rgba(226,212,184,.92)' : 'rgba(203,184,150,.9)'; el(g, X, Y + 1, w, w * .74); g.fill(); g.strokeStyle = 'rgba(140,115,80,.5)'; g.lineWidth = .7; g.stroke(); g.fillStyle = 'rgba(255,255,250,.75)'; el(g, X - w * .3, Y - w * .2, w * .3, w * .18); g.fill(); } g.restore(); }
  function rouxBlock(g, x, y, s, a, melt) { g.save(); g.translate(x, y); g.rotate(Math.sin(a) * .5); const r = 2 + melt * 8, h = s * .55; g.fillStyle = '#4c210b'; rr(g, -s, -s * .7 + h, s * 2, s * 1.35, Math.min(r, s * .6)); g.fill(); g.fillStyle = lg(g, -s, -s, s, s, '#a35a24', '#7a3c13'); rr(g, -s, -s * .7, s * 2, s * 1.35, Math.min(r, s * .6)); g.fill(); g.fillStyle = lg(g, -s, -s * .6, s * .6, s * .5, 'rgba(255,215,160,.6)', 'rgba(255,215,160,.08)'); rr(g, -s * .8, -s * .54, s * 1.6, s * 1, Math.min(r, s * .4)); g.fill(); g.strokeStyle = 'rgba(60,22,5,.4)'; g.lineWidth = 1; g.stroke(); g.restore(); }
  let bb = [], bbK = '';
  function bub(g, X, Y, r, cl, th) { if (r > 5) shadow(g, X + 1, Y + r * .35, r * 1.5, r * .9, .55); const q = g.createRadialGradient(X - r * .3, Y - r * .55, r * .1, X, Y - r * .1, r * 1.05); q.addColorStop(0, css(cl.map(v => Math.min(255, v * 1.25 + 60)), .72)); q.addColorStop(.6, css(cl.map(v => v * 1.08), .5)); q.addColorStop(1, css(cl.map(v => v * .6), .85)); g.fillStyle = q; g.beginPath(); g.ellipse(X, Y, r, r * .72, 0, 0, PI); g.ellipse(X, Y, r, r * (.72 + .22 * th), 0, PI, TAU); g.fill();
      if (r > 2.4) { g.strokeStyle = 'rgba(255,248,225,.75)'; g.lineWidth = Math.max(.7, r * .09); g.beginPath(); g.ellipse(X, Y, r * .82, r * .66, 0, PI * 1.08, PI * 1.5); g.stroke(); g.fillStyle = 'rgba(255,255,245,.95)'; el(g, X - r * .3, Y - r * .42, r * .16, r * .1, -.5); g.fill(); g.fillStyle = 'rgba(255,235,190,.4)'; el(g, X + r * .35, Y + r * .28, r * .25, r * .09, -.4); g.fill(); } }
  function drawBubs(g, e, cl, th) { const key = cl.map(v => v >> 3).join() + '_' + Math.round(th * 8) + '_' + S; if (key !== bbK) { bbK = key; bb = [3, 6, 13].map(r => spr(r * 1.7 + 2, t => bub(t, 0, 0, r, cl, th))); }
    for (const b of bubs) { const k = b.t / b.l, r = b.r * Math.sin(Math.min(1, k * 1.25) * PI * .5), X = e.x + b.x * e.rx, Y = e.y + b.y * e.ry; if (b.pop) { const q = b.pop; g.strokeStyle = `rgba(255,225,170,${.55 * (1 - q)})`; g.lineWidth = 1.5; el(g, X, Y, b.r * (1 + q * .9), b.r * .7 * (1 + q * .9)); g.stroke(); continue; }
      const i = r < 3.4 ? 0 : r < 8 ? 1 : 2, R0 = [3, 6, 13][i], k2 = r / R0, q = bb[i]; g.drawImage(q.c, X - q.r * k2, Y - q.r * k2, q.w * k2, q.w * k2); }
  }
  function stepBubs(dt) {
    const th = visc() / 100, b = G.boil, w = G.water > 0; if (w && (b > .01 || G.Tw > 93)) { const rate = b > .01 ? lerp(70, 11, Math.min(1, th * 2.2)) * (.2 + b) : 3; let n = rate * dt; while (n > 0) { if (rnd() < n) { const a = rnd() * TAU, d = Math.sqrt(rnd()) * (.35 + b * .55), r = lerp(2 + rnd() * 5.5, 6 + rnd() * 11, Math.min(1, th * 1.9)); if (bubs.length < 80) bubs.push({ x: Math.cos(a) * d, y: Math.sin(a) * d, r, t: 0, l: lerp(.28 + rnd() * .5, .6 + rnd() * .7, th * 1.5), pop: 0 }); } n--; } }
    for (const q of bubs) { if (q.pop) q.pop += dt * 5; else { q.t += dt; if (q.t > q.l) { q.pop = .01; Liq.push(q.x, q.y, .05 + q.r * .008, -.3 - th * .35); if (q.r > 9) { snd('blop', q.r); if (!RM && rnd() < .5) { const e = surfE(); for (let i = 0; i < 3; i++) fx.push({ x: e.x + q.x * e.rx, y: e.y + q.y * e.ry, vx: (rnd() - .5) * 70, vy: -50 - rnd() * 60, t: 0, l: .42, c: css(curryC()), r: 1.8 }); } } } else if (q.t < .1) Liq.push(q.x, q.y, .06 + q.r * .006, .05); } } bubs = bubs.filter(q => q.pop < 1);
  }
  function wood_(g, x0, y0, x1, y1, w) { g.lineCap = 'round'; g.strokeStyle = 'rgba(20,8,0,.3)'; g.lineWidth = w + 3; g.beginPath(); g.moveTo(x0 + 5, y0 + 7); g.lineTo(x1 + 12, y1 + 14); g.stroke(); g.strokeStyle = '#8a5528'; g.lineWidth = w; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke(); g.strokeStyle = '#d39c5e'; g.lineWidth = w * .55; g.beginPath(); g.moveTo(x0 - 1.5, y0 - 1); g.lineTo(x1 - 1.5, y1 - 1); g.stroke(); }
  function spatula(g, x, y) { wood_(g, x + 10, y - 16, x + 84, y - 168, 11); g.save(); g.translate(x, y); g.rotate(.45); shadow(g, 3, 9, 27, 20, .7); g.fillStyle = lg(g, -14, 0, 14, 0, '#a8713a', '#e2b176', '#b47a40'); g.beginPath(); g.moveTo(-15, 14); g.quadraticCurveTo(0, 21, 15, 14); g.lineTo(13, -14); g.quadraticCurveTo(8, -30, 0, -30); g.quadraticCurveTo(-8, -30, -13, -14); g.closePath(); g.fill(); g.strokeStyle = 'rgba(110,60,20,.5)'; g.lineWidth = 1; g.beginPath(); g.moveTo(-6, 14); g.lineTo(-4, -20); g.moveTo(5, 15); g.lineTo(3, -20); g.stroke(); g.restore(); }
  function ladleD(g, x, y, fill, col) {
    g.lineCap = 'round'; g.strokeStyle = 'rgba(20,8,0,.28)'; g.lineWidth = 10; g.beginPath(); g.moveTo(x + 26, y); g.quadraticCurveTo(x + 62, y - 70, x + 102, y - 172); g.stroke(); g.strokeStyle = '#6d7377'; g.lineWidth = 8; g.beginPath(); g.moveTo(x + 18, y - 4); g.quadraticCurveTo(x + 52, y - 76, x + 92, y - 186); g.stroke(); g.strokeStyle = '#eef3f5'; g.lineWidth = 2.6; g.beginPath(); g.moveTo(x + 16, y - 6); g.quadraticCurveTo(x + 50, y - 78, x + 90, y - 186); g.stroke();
    shadow(g, x + 4, y + 13, 34, 20, .6); g.fillStyle = lg(g, x - 25, y - 8, x + 25, y + 20, '#c9d1d5', '#ffffff', '#767d82', '#4c5256'); g.beginPath(); g.moveTo(x - 25, y - 4); g.bezierCurveTo(x - 22, y + 24, x + 22, y + 24, x + 25, y - 4); g.fill(); g.fillStyle = lg(g, x - 25, y, x + 25, y, '#6a7074', '#aab2b6', '#d9dfe2'); el(g, x, y - 4, 25, 13.5); g.fill(); if (fill > 0) { g.fillStyle = col; el(g, x, y - 2, 21 * Math.min(1, .5 + fill * .5), 10 * Math.min(1, .5 + fill * .5)); g.fill(); g.fillStyle = 'rgba(255,245,215,.6)'; el(g, x - 8, y - 5, 6, 2, -.3); g.fill(); } g.strokeStyle = '#f7fafb'; g.lineWidth = 1.6; el(g, x, y - 4, 25, 13.5); g.stroke();
  }
  const PLATE = () => ({ x: W / 2, y: 226, rx: Math.min(166, W / 2 - 6), ry: 123 });
  function table(g) { wood(g, 0, 0, W, Hh, '#8a5a34', '#4b2810', 71, false); g.fillStyle = lg(g, 0, 0, W, Hh, 'rgba(255,220,160,.3)', 'rgba(255,200,140,0)', 'rgba(30,8,0,.45)'); g.fillRect(0, 0, W, Hh); const m = Math.min(W * .94, 520), x = W / 2 - m / 2; g.save(); g.translate(W / 2, 226); g.fillStyle = 'rgba(30,10,0,.3)'; rr(g, -m / 2 + 4, -146, m, 306, 10); g.fill(); g.beginPath(); rr(g, -m / 2, -152, m, 306, 10); g.fillStyle = '#e9dfc9'; g.fill(); g.clip(); g.globalAlpha = .55; for (let i = -m / 2; i < m / 2; i += 26) { g.fillStyle = '#b9563a'; g.fillRect(i, -152, 9, 306); } g.globalAlpha = .4; for (let i = -152; i < 156; i += 26) { g.fillStyle = '#b9563a'; g.fillRect(-m / 2, i, m, 9); } g.globalAlpha = .1; g.strokeStyle = '#5a2a10'; g.lineWidth = .6; for (let i = -m / 2; i < m / 2; i += 2.6) { g.beginPath(); g.moveTo(i, -152); g.lineTo(i, 156); g.stroke(); } g.restore(); }
  function riceImg() {
    if (Pl.rc) return Pl.rc; const k = 2.4, c = mk(PW * k, PH * k), g = c.getContext('2d'), r = Pl.rice, q = mulb(12); g.scale(k, k); const at = (x, y) => r[clamp(y | 0, 0, PH - 1) * PW + clamp(x | 0, 0, PW - 1)];
    const im = mk(PW, PH), h = im.getContext('2d'), d = h.createImageData(PW, PH); for (let y = 1; y < PH - 1; y++) for (let x = 1; x < PW - 1; x++) { const i = y * PW + x, v = r[i], j = i * 4; if (v < .05) continue; const l = clamp(.9 + ((r[i + 1] - r[i - 1]) * .22 + (r[i + PW] - r[i - PW]) * .2), .6, 1.12); d.data[j] = 236 * l; d.data[j + 1] = 230 * l; d.data[j + 2] = 214 * l; d.data[j + 3] = 255 * sm(.05, .7, v); } h.putImageData(d, 0, 0);
    g.save(); g.globalAlpha = .55; g.filter = 'none'; g.translate(1.6, 3.2); g.globalCompositeOperation = 'source-over'; g.drawImage(im, 0, 0); g.globalCompositeOperation = 'source-atop'; g.fillStyle = '#7a5a38'; g.fillRect(0, 0, PW, PH); g.restore(); g.drawImage(im, 0, 0);
    const L = []; for (let i = 0; i < 5200; i++) { const x = q() * PW, y = q() * PH; if (at(x, y) > .2) L.push([x, y]); } L.sort((a, b) => a[1] - b[1]);
    for (const [x, y] of L) { const l = clamp(1 + (at(x + 3, y) - at(x - 3, y)) * .24 + (at(x, y + 3) - at(x, y - 3)) * .24, .6, 1.08), a = q() * PI; g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = css([196 * l, 184 * l, 158 * l]); el(g, .25, .5, 2.05, .92); g.fill(); g.fillStyle = css([Math.min(255, 252 * l), Math.min(255, 249 * l), Math.min(252, 240 * l)]); el(g, 0, 0, 1.95, .82); g.fill(); g.fillStyle = 'rgba(255,255,255,.9)'; el(g, -.5, -.25, .8, .22); g.fill(); g.restore(); }
    return Pl.rc = c;
  }
  function plateC(g, x, y, k) {   // 動いていない間は、1枚の絵にして使い回す
    const R = PLATE(), b = [x - R.rx * k * 1.13, y - R.ry * k * 1.1, R.rx * k * 2.3, R.ry * k * 2.32], q = coatOf(), still = Pl.act <= 0 && Pl.parts.every(p => p.t > .3), key = [x, k, Pl.shape].join('_'); g.imageSmoothingQuality = 'low';
    if (still) return layer(g, 'dish', key + '_' + [Pl.amt.toFixed(1), Pl.parts.length, Pl.tops.length, Pl.cv.width, q ? q.q : 0, Pl.tops.length ? Pl.tops.map(t => t.id + t.u.toFixed(2)).join() : ''].join('_'), ...b, t => plateD(t, x, y, k));
    layer(g, 'dish0', key, ...b, t => plateD(t, x, y, k, 1)); plateD(g, x, y, k, 2); g.imageSmoothingQuality = 'low';
  }
  function plateD(g, x, y, k, only) {
    const R = PLATE(), rx = R.rx, ry = R.ry; g.save(); g.translate(x, y); g.scale(k, k); if (only !== 2) {
    shadow(g, 6, 24, rx * 1.12, ry * 1.12, .9); el(g, 0, 7, rx, ry); g.fillStyle = '#a99c88'; g.fill(); el(g, 0, 0, rx, ry); g.fillStyle = lg(g, -rx, -ry, rx, ry, '#ffffff', '#f4efe4', '#d5cbb9'); g.fill(); g.strokeStyle = '#2f6c78'; g.lineWidth = 5; el(g, 0, 0, rx * .945, ry * .945); g.stroke(); g.strokeStyle = 'rgba(255,255,255,.8)'; g.lineWidth = 1.2; el(g, 0, -1, rx * .965, ry * .965); g.stroke(); g.lineWidth = 1.4; g.strokeStyle = '#2f6c78'; el(g, 0, 0, rx * .895, ry * .895); g.stroke();
    el(g, 0, 1, rx * .855, ry * .855); g.fillStyle = lg(g, -rx * .6, -ry * .8, rx * .5, ry * .8, '#d9cfbd', '#f6f1e7', '#fffdf8'); g.fill();
    g.imageSmoothingQuality = 'high'; g.drawImage(riceImg(), -rx, -ry, rx * 2, ry * 2); } if (only === 1) { g.restore(); return; }
    if (Pl.amt > 0) g.drawImage(Pl.cv, -rx, -ry, rx * 2, ry * 2);
    const cl = curryC(), q = coatOf(); for (const p of Pl.parts.slice().sort((a, b) => a.v - b.v)) { const s = sprOf(p.p, 11.6, q), X = p.u * rx, Y = p.v * ry - Math.max(0, 1 - p.t * 5) * 40; shadow(g, X + 2, Y + s.hp, s.rx * 1.35, s.ry * 1.3, .7); g.drawImage(s.c, X - s.ox, Y - s.oy - 2, s.w, s.h); g.strokeStyle = css(cl.map(v => v * .97), .8); g.lineWidth = 3.4; g.lineCap = 'round'; g.beginPath(); g.ellipse(X, Y + s.hp - 1.5, s.rx * .96, s.ry, 0, .5, PI - .5); g.stroke(); }
    if (G.scorch + G.onX > .15 && Pl.amt > 0) { const r = mulb(8); for (let i = 0; i < 160; i++) { const u = r() * 1.6 - .8, v = r() * 1.6 - .8, w = Pl.c[clamp((v + 1) / 2 * PH | 0, 0, PH - 1) * PW + clamp((u + 1) / 2 * PW | 0, 0, PW - 1)]; if (w > .25 && i < (G.scorch + G.onX) * 110) { g.fillStyle = 'rgba(28,14,8,.8)'; el(g, u * rx, v * ry, 1 + r() * 1.6, .8 + r(), r() * 3); g.fill(); } } }
    for (const t of Pl.tops) topping(g, t.id, t.u * rx, t.v * ry, t.s); g.restore();
  }
  const TOPS = { parsley: 'パセリ', egg: '目玉やき', pickle: '赤いつけもの', cheese: 'チーズ' };
  function topping(g, id, x, y, s) {
    const r = mulb(s); g.save(); g.translate(x, y);
    if (id === 'parsley') for (let i = 0; i < 26; i++) { const a = r() * TAU, d = Math.sqrt(r()) * 34; g.fillStyle = ['#3f8a2f', '#5fae3f', '#2c6a24'][i % 3]; g.beginPath(); const X = Math.cos(a) * d, Y = Math.sin(a) * d * .74; for (let j = 0; j < 6; j++) { const b = j / 6 * TAU + a, w = 1.1 + r() * 2.1; g.lineTo(X + Math.cos(b) * w, Y + Math.sin(b) * w * .8); } g.fill(); }
    else if (id === 'egg') { shadow(g, 2, 8, 46, 33, .7); g.fillStyle = '#dcae62'; g.beginPath(); for (let i = 0; i <= 24; i++) { const a = i / 24 * TAU, d = 34 + 4 * Math.sin(a * 3 + s) + 3 * Math.sin(a * 5); g.lineTo(Math.cos(a) * d, Math.sin(a) * d * .76 + 1); } g.fill(); g.fillStyle = lg(g, -20, -20, 20, 24, '#ffffff', '#f3ece0'); g.beginPath(); for (let i = 0; i <= 24; i++) { const a = i / 24 * TAU, d = 32 + 4 * Math.sin(a * 3 + s) + 3 * Math.sin(a * 5); g.lineTo(Math.cos(a) * d, Math.sin(a) * d * .76 - .6); } g.fill(); shadow(g, 1, 3, 20, 15, .3); const q = g.createRadialGradient(-5, -7, 1, 0, 0, 15); q.addColorStop(0, '#ffd75a'); q.addColorStop(.7, '#f9a61c'); q.addColorStop(1, '#e07f0c'); g.fillStyle = q; el(g, 0, -2, 14, 11.5); g.fill(); g.fillStyle = 'rgba(255,255,255,.9)'; el(g, -5, -7, 4, 1.8, -.4); g.fill(); }
    else if (id === 'pickle') for (let i = 0; i < 20; i++) { const a = r() * TAU, d = Math.sqrt(r()) * 19, X = Math.cos(a) * d, Y = Math.sin(a) * d * .7 - (1 - d / 19) * 6; g.save(); g.translate(X, Y); g.rotate(r() * 3); g.fillStyle = '#7c1717'; rr(g, -4, -1.6, 8.6, 5, 1.8); g.fill(); g.fillStyle = r() < .5 ? '#d8392e' : '#e8604a'; rr(g, -4, -2.6, 8.4, 4.6, 1.8); g.fill(); g.fillStyle = 'rgba(255,235,220,.75)'; rr(g, -2.8, -1.9, 4, 1, .5); g.fill(); g.restore(); }
    else for (let i = 0; i < 24; i++) { const a = r() * TAU, d = Math.sqrt(r()) * 28; g.save(); g.translate(Math.cos(a) * d, Math.sin(a) * d * .74); g.rotate(r() * 3); g.strokeStyle = '#d99a24'; g.lineWidth = 4.4; g.lineCap = 'round'; g.beginPath(); g.moveTo(-6, 1); g.quadraticCurveTo(0, 3 * r(), 6, 1); g.stroke(); g.strokeStyle = '#ffdc74'; g.lineWidth = 3; g.stroke(); g.restore(); } g.restore();
  }

  // ---------- まな板 ----------
  const BD = () => ({ x: W / 2, y: 206, s: Math.min(W * .93, 500) / 17.2, w: Math.min(W * .95, 560), h: 258 });
  function counter(g) { const b = BD(); g.fillStyle = lg(g, 0, 0, W, Hh, '#dfd3bd', '#b9a88a'); g.fillRect(0, 0, W, Hh); const r = mulb(61); for (let i = 0; i < 900; i++) { g.globalAlpha = .1 + r() * .22; g.fillStyle = r() < .5 ? '#8f7a5c' : '#fff8e8'; el(g, r() * W, r() * Hh, .5 + r() * 1.7, .5 + r()); g.fill(); } g.globalAlpha = 1; const x = b.x - b.w / 2, y = b.y - b.h / 2; g.fillStyle = 'rgba(50,25,5,.32)'; rr(g, x + 6, y + 15, b.w, b.h, 18); g.fill(); g.fillStyle = '#8a5428'; rr(g, x, y + 9, b.w, b.h, 16); g.fill(); g.save(); rr(g, x, y, b.w, b.h, 16); g.clip(); wood(g, x, y, b.w, b.h, '#dba76a', '#8a4f1f', 19, false); g.fillStyle = lg(g, x, y, x + b.w, y + b.h, 'rgba(255,240,205,.5)', 'rgba(255,230,180,0)', 'rgba(90,40,5,.28)'); g.fillRect(x, y, b.w, b.h); g.restore(); g.strokeStyle = 'rgba(255,240,210,.7)'; g.lineWidth = 1.5; rr(g, x + 1, y + 1, b.w - 2, b.h - 2, 15); g.stroke(); }
  let scars = [];
  function cutScene(g, dt) {
    pre('cnt', counter); const b = BD(), bd = G.boards[G.bi]; if (!bd) return; g.lineCap = 'round';
    for (const s of scars) { g.strokeStyle = 'rgba(110,60,20,.35)'; g.lineWidth = 1.1; g.beginPath(); g.moveTo(s[0], s[1]); g.lineTo(s[2], s[3]); g.stroke(); }
    const hp = ING[bd.id].h * b.s * .2; const en = 1 - Math.pow(1 - clamp(bd.t || 0, 0, 1), 3), dropY = (1 - en) * -230; bd.t = (bd.t || 0) + dt * 2.2;
    for (const p of bd.ps.slice().sort((a, c) => (cen(a.pts)[1] + a.y) - (cen(c.pts)[1] + c.y))) { if (!p.spr) p.spr = pieceSprite(p, b.s, 0, hp, 0, null, .05, 1); const c = cen(p.pts), X = b.x + (c[0] + p.x) * b.s, Y = b.y + (c[1] + p.y) * b.s; shadow(g, X + 4, Y + hp + 2, p.spr.rx * 1.22 + 3, p.spr.ry * 1.22 + 3, .8 * en); g.drawImage(p.spr.c, X - p.spr.ox, Y - p.spr.oy - hp * .4 + dropY, p.spr.w, p.spr.h); }
    boardMove(bd, dt);
    // 切ったものの器
    const n = G.boards.length, bw = Math.min(66, (W - 16) / n), x0 = W / 2 - bw * n / 2; G.boards.forEach((q, i) => { const X = x0 + bw * (i + .5), Y = 398, r = bw * .42, on = i === G.bi; shadow(g, X + 2, Y + r * .6, r * 1.2, r * .6, .7); g.fillStyle = lg(g, X - r, 0, X + r, 0, '#c9c0b2', '#ffffff', '#b3a896'); g.beginPath(); g.moveTo(X - r, Y); g.bezierCurveTo(X - r * .8, Y + r * .95, X + r * .8, Y + r * .95, X + r, Y); g.fill(); g.fillStyle = '#d8cfbf'; el(g, X, Y, r, r * .46); g.fill(); if (i < G.bi) { q.ps.slice(0, 9).forEach((p, j) => { if (!p.ms) p.ms = pieceSprite(p, 4.6, j, 3, 0, null, .1); const a = j * 2.4, d = j ? r * .5 : 0; g.drawImage(p.ms.c, X + Math.cos(a) * d - p.ms.w / 2, Y - 3 + Math.sin(a) * d * .4 - p.ms.h / 2 - (j < 4 ? 4 : 0), p.ms.w, p.ms.h); }); } if (on) { g.strokeStyle = '#d9640f'; g.lineWidth = 3; el(g, X, Y, r + 3, r * .46 + 3); g.stroke(); } txt(g, ING[q.id].n, X, 441, Math.min(12.5, bw / Math.max(4, ING[q.id].n.length) * .98 + 1), on ? '#a33d05' : '#5e4a32', 'center'); });
    if (ptr.down) { g.setLineDash([6, 6]); g.strokeStyle = 'rgba(255,255,255,.95)'; g.lineWidth = 2.4; g.beginPath(); g.moveTo(ptr.sx, ptr.sy); g.lineTo(ptr.x, ptr.y); g.stroke(); g.setLineDash([]); knife(g, ptr.sx, ptr.sy, ptr.x, ptr.y, 10); }
    if (chop) { chop.t += dt; const k = chop.t / .3; if (k > 1) chop = null; else { knife(g, ...chop.l, 10 * Math.max(0, 1 - k * 4)); g.strokeStyle = `rgba(255,255,255,${1 - k})`; g.lineWidth = 3 * (1 - k); g.beginPath(); g.moveTo(chop.l[0], chop.l[1]); g.lineTo(chop.l[2], chop.l[3]); g.stroke(); } }
    if (G.bi === 0 && !bd.cuts && !ptr.down && !G.auto) { demo += dt; const k = (demo % 2.2) / 1.5; if (k < 1) { const e = sm(0, 1, k), X = b.x - 14, a = b.y - 96, y = lerp(a, a + 192, e); g.setLineDash([6, 6]); g.strokeStyle = 'rgba(205,75,10,.9)'; g.lineWidth = 2.6; g.beginPath(); g.moveTo(X, a); g.lineTo(X, y); g.stroke(); g.setLineDash([]); knife(g, X, a, X, y, 10); hand(g, X, y); } }
  }
  function hand(g, x, y) { g.save(); g.translate(x, y); g.fillStyle = 'rgba(255,255,255,.32)'; el(g, 0, 0, 19, 19); g.fill(); shadow(g, 14, 26, 24, 22, .6); g.fillStyle = '#ffe0c2'; g.strokeStyle = '#9c5a2c'; g.lineWidth = 2; g.lineJoin = 'round'; g.beginPath(); g.moveTo(-6, 0); g.quadraticCurveTo(0, -10, 7, -2); g.lineTo(14, 17); g.quadraticCurveTo(30, 16, 33, 27); g.quadraticCurveTo(36, 42, 26, 48); g.lineTo(11, 47); g.quadraticCurveTo(-2, 36, -4, 29); g.quadraticCurveTo(-1, 24, 4, 27); g.closePath(); g.fill(); g.stroke(); g.restore(); }
  function knife(g, x0, y0, x1, y1, up) {
    const a = Math.atan2(y1 - y0, x1 - x0), L = 176; g.save(); g.translate(x1, y1); g.rotate(a); const f = Math.cos(a) < -.01 || (Math.abs(Math.cos(a)) <= .01 && Math.sin(a) < 0) ? -1 : 1; g.scale(1, f);
    g.fillStyle = 'rgba(40,18,0,.28)'; g.beginPath(); g.moveTo(-L + 6, up + 6); g.lineTo(0, up + 6); g.lineTo(76, up + 2); g.lineTo(76, up - 16); g.lineTo(0, up - 14); g.lineTo(-L * .7, up - 8); g.fill();
    g.translate(0, -up * .5); g.fillStyle = lg(g, 0, -25, 0, 2, '#7d868c', '#c9d2d7', '#f6fafb', '#aeb8bd'); g.beginPath(); g.moveTo(-L, 0); g.quadraticCurveTo(-L * .8, -19, -L * .45, -24); g.lineTo(4, -25); g.lineTo(4, 0); g.closePath(); g.fill(); g.strokeStyle = 'rgba(255,255,255,.95)'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(-L, 0); g.lineTo(4, 0); g.stroke(); g.fillStyle = '#51585c'; g.fillRect(3, -25, 7, 20); g.fillStyle = lg(g, 0, -25, 0, -4, '#5c3722', '#8d5a38', '#3d2010'); rr(g, 9, -25, 72, 19, 7); g.fill(); g.fillStyle = '#e6d6b8'; for (const x of [24, 44, 64]) { el(g, x, -15.5, 2.2, 2.2); g.fill(); } g.restore();
  }

  // ---------- 食べる人（オリジナル） ----------
  function fur(g, x, y, rx, ry, n, col, len, seed) { const r = mulb(seed); g.strokeStyle = col; g.lineWidth = 1.1; g.lineCap = 'round'; for (let i = 0; i < n; i++) { const a = r() * TAU, d = Math.sqrt(r()) * .94, X = x + Math.cos(a) * d * rx, Y = y + Math.sin(a) * d * ry, q = Math.atan2(Y - y, X - x) * .6 + PI * .28; g.beginPath(); g.moveTo(X, Y); g.quadraticCurveTo(X + Math.cos(q) * len * .5, Y + Math.sin(q) * len * .6, X + Math.cos(q) * len * .7, Y + Math.sin(q) * len); g.stroke(); } }
  const ball = (g, x, y, rx, ry, a, b, c) => { const q = g.createRadialGradient(x - rx * .35, y - ry * .5, rx * .05, x, y, Math.max(rx, ry) * 1.15); q.addColorStop(0, a); q.addColorStop(.6, b); q.addColorStop(1, c); g.fillStyle = q; el(g, x, y, rx, ry); g.fill(); };
  function eye(g, x, y, r, bl, happy, iris) { if (happy || bl) { g.strokeStyle = '#2a1712'; g.lineWidth = r * .42; g.lineCap = 'round'; g.beginPath(); happy ? g.arc(x, y + r * .4, r * .9, PI * 1.1, PI * 1.9) : (g.moveTo(x - r, y), g.lineTo(x + r, y)); g.stroke(); return; } if (iris) { ball(g, x, y, r * 1.5, r * 1.5, '#ffe58a', '#f2b21f', '#b36c08'); } ball(g, x, y, r, r * 1.08, '#5a3a2c', '#21110c', '#0e0605'); g.fillStyle = '#fff'; el(g, x - r * .34, y - r * .4, r * .36, r * .36); g.fill(); g.fillStyle = 'rgba(255,255,255,.6)'; el(g, x + r * .3, y + r * .4, r * .17, r * .17); g.fill(); }
  function critter(g, id, x, y, s, t, mood) {   // mood 0 しょんぼり 1 ふつう 2 うれしい
    const cy = (t % 2.6) / 2.6, open = cy > .3 && cy < .44 ? 1 : 0, chew = cy >= .44 && cy < .9 ? Math.sin(t * 15) : 0, bl = (t % 3.7) < .13, hp = mood === 2 && cy > .46, br = 1 + Math.sin(t * 2.2) * .008; g.save(); g.translate(x, y); g.scale(s * (1 + chew * .008), s * br * (1 - chew * .008));
    if (id === 'kaba') {
      ball(g, 0, 58, 88, 66, '#b9a9bd', '#93819b', '#5f5068'); for (const k of [-1, 1]) { ball(g, k * 47, -58, 15, 17, '#a897ae', '#85738d', '#5b4c64'); ball(g, k * 47, -56, 8, 10, '#e9b3b8', '#d1919a', '#a86d7a'); }
      ball(g, 0, -22, 62, 50, '#c8b9cb', '#9c8aa3', '#6a5a74'); ball(g, 0, 10 + chew * 1.5, 78, 42, '#dccfdd', '#b19fb5', '#76657f'); fur(g, 0, 60, 70, 40, 40, 'rgba(255,255,255,.12)', 7, 4);
      for (const k of [-1, 1]) { g.fillStyle = 'rgba(80,60,88,.8)'; el(g, k * 27, -11, 6.5, 4.6, k * .5); g.fill(); g.fillStyle = 'rgba(240,120,120,.32)'; el(g, k * 56, 8, 15, 10); g.fill(); eye(g, k * 25, -39, 6.6, bl, hp); }
      g.fillStyle = '#7a2f3a'; if (open) { g.beginPath(); g.ellipse(0, 24, 36, 21, 0, 0, TAU); g.fill(); g.fillStyle = '#e58a8a'; el(g, 0, 35, 22, 9); g.fill(); g.fillStyle = '#fffbe9'; rr(g, -23, 5, 11, 10, 3); g.fill(); rr(g, 12, 5, 11, 10, 3); g.fill(); } else { g.strokeStyle = '#5b3f55'; g.lineWidth = 3; g.lineCap = 'round'; g.beginPath(); g.moveTo(-40, 22); g.quadraticCurveTo(0, mood ? 38 + chew * 3 : 14, 40, 22); g.stroke(); }
    } else if (id === 'fuku') {
      ball(g, 0, 42, 80, 88, '#b98a5c', '#8c5f38', '#50321c'); ball(g, 0, 70, 52, 58, '#fff4de', '#ecd6ae', '#b98f5e'); g.lineWidth = 2.2; for (let j = 0; j < 5; j++) for (let i = -3; i <= 3; i++) { g.strokeStyle = 'rgba(140,90,45,.6)'; g.beginPath(); g.arc(i * 14 + (j % 2) * 7, 48 + j * 13, 7, .3, PI - .3); g.stroke(); }
      for (const k of [-1, 1]) { g.fillStyle = lg(g, 0, -10, 0, 100, '#94663c', '#5a381f'); g.beginPath(); g.moveTo(k * 58, 6); g.bezierCurveTo(k * 104, 30, k * 96, 96, k * 62, 118); g.bezierCurveTo(k * 70, 70, k * 60, 40, k * 58, 6); g.fill(); g.fillStyle = '#6f4726'; g.beginPath(); g.moveTo(k * 22, -58); g.quadraticCurveTo(k * 54, -70, k * 66, -92); g.quadraticCurveTo(k * 74, -56, k * 60, -30); g.closePath(); g.fill(); }
      ball(g, 0, -18, 72, 56, '#c79868', '#97693f', '#5d3b20'); fur(g, 0, -40, 56, 24, 60, 'rgba(255,225,180,.35)', 8, 9); for (const k of [-1, 1]) { ball(g, k * 27, -16, 34, 34, '#fffaee', '#f3e2c2', '#c39d6b'); g.strokeStyle = 'rgba(150,100,55,.35)'; g.lineWidth = 1.2; for (let i = 0; i < 18; i++) { const a = i / 18 * TAU; g.beginPath(); g.moveTo(k * 27 + Math.cos(a) * 19, -16 + Math.sin(a) * 19); g.lineTo(k * 27 + Math.cos(a) * 30, -16 + Math.sin(a) * 30); g.stroke(); } eye(g, k * 25, -18, 11, bl, hp, 1); }
      g.fillStyle = lg(g, -8, -10, 8, 22, '#ffcf5a', '#d9831a'); g.beginPath(); g.moveTo(-9, -4); g.quadraticCurveTo(0, -14, 9, -4); g.quadraticCurveTo(7, 9, 0, 17 + chew); g.quadraticCurveTo(-7, 9, -9, -4); g.fill(); if (open) { g.fillStyle = '#8a2f2a'; el(g, 0, 18, 7, 8); g.fill(); } g.fillStyle = 'rgba(240,120,90,.3)'; for (const k of [-1, 1]) { el(g, k * 50, 10, 11, 7); g.fill(); }
    } else {
      const r = mulb(21); for (let l = 0; l < 3; l++) for (let i = 0; i < 46; i++) { const a = PI * .86 + (i + r() * .7) / 46 * PI * 1.28, R0 = [66, 56, 44][l], R1 = R0 + 26 + r() * 9, sw = Math.sin(t * 1.6 + i) * .012; g.strokeStyle = [['#3b2417', '#6d4a30'], ['#5a3a25', '#9b7350'], ['#7a5537', '#cda97b']][l][i % 2]; g.lineWidth = 4.4 - l * .5; g.lineCap = 'round'; g.beginPath(); g.moveTo(Math.cos(a) * R0 * .8, 14 + Math.sin(a) * R0 * .85); g.lineTo(Math.cos(a + sw) * R1 * 1.04, 14 + Math.sin(a + sw) * R1); g.stroke(); }
      ball(g, 0, 66, 70, 58, '#f8e6c8', '#e3c398', '#a97f55'); for (const k of [-1, 1]) { ball(g, k * 45, -20, 14, 14, '#c79a72', '#a3744d', '#6d482c'); ball(g, k * 45, -18, 8, 8, '#f2bba9', '#dc9685', '#b06f62'); }
      ball(g, 0, 10, 54, 46, '#fff3dc', '#f0d6ae', '#c19a6c'); g.fillStyle = '#6b472d'; g.beginPath(); g.moveTo(-46, -10); g.quadraticCurveTo(-24, -44, 0, -22); g.quadraticCurveTo(24, -44, 46, -10); g.quadraticCurveTo(24, -58, 0, -44); g.quadraticCurveTo(-24, -58, -46, -10); g.fill(); ball(g, 0, 22, 25, 17, '#fffaf0', '#f8e6c9', '#d8b58a'); ball(g, 0, 12, 9, 7, '#8d6a5c', '#3b231b', '#160a07'); g.fillStyle = 'rgba(255,255,255,.8)'; el(g, -3, 9, 2.6, 1.5); g.fill();
      for (const k of [-1, 1]) { eye(g, k * 24, 2, 7.4, bl, hp); g.fillStyle = 'rgba(245,120,100,.38)'; el(g, k * 38, 20, 10, 6.5); g.fill(); } if (open) { g.fillStyle = '#8a2f2a'; el(g, 0, 30, 11, 10); g.fill(); g.fillStyle = '#ef9a92'; el(g, 0, 36, 7, 4); g.fill(); } else { g.strokeStyle = '#5b3520'; g.lineWidth = 2.4; g.lineCap = 'round'; g.beginPath(); g.moveTo(-11, 27); g.quadraticCurveTo(-5, mood ? 34 + chew : 24, 0, 27); g.quadraticCurveTo(5, mood ? 34 + chew : 24, 11, 27); g.stroke(); }
    }
    // 前かけ
    g.fillStyle = lg(g, 0, 56, 0, 120, '#fffdf4', '#e8dcc4'); g.beginPath(); g.moveTo(-30, 54); g.quadraticCurveTo(0, 70, 30, 54); g.quadraticCurveTo(46, 90, 36, 122); g.lineTo(-36, 122); g.quadraticCurveTo(-46, 90, -30, 54); g.fill(); g.strokeStyle = 'rgba(200,90,50,.8)'; g.lineWidth = 2; g.beginPath(); g.moveTo(-34, 112); g.lineTo(34, 112); g.stroke();
    g.restore(); return cy;
  }
  function eatScene(g, dt) {
    eatT += dt; pre('eat', h => { h.fillStyle = lg(h, 0, 0, 0, 270, '#f3d9a6', '#e2ab69', '#b9733f'); h.fillRect(0, 0, W, Hh); h.globalAlpha = .7; h.drawImage(soft('255,246,214', .9), W * .02, -90, 300, 300); h.globalAlpha = 1; const wx = W / 2 - 150; for (const k of [0, 1]) { h.fillStyle = 'rgba(255,250,228,.55)'; rr(h, wx + k * 208, 26, 92, 118, 8); h.fill(); h.fillStyle = lg(h, 0, 26, 0, 144, '#bfe0dc', '#f8efc8'); rr(h, wx + 6 + k * 208, 32, 80, 106, 5); h.fill(); h.fillStyle = 'rgba(255,255,255,.7)'; h.fillRect(wx + 44 + k * 208, 32, 4, 106); h.fillRect(wx + 6 + k * 208, 82, 80, 4); } wood(h, 0, 262, W, 200, '#9c6636', '#4e2a10', 5, false); h.fillStyle = lg(h, 0, 262, 0, Hh, 'rgba(255,225,170,.45)', 'rgba(255,220,160,0)', 'rgba(40,14,0,.4)'); h.fillRect(0, 262, W, 200); h.fillStyle = 'rgba(255,240,205,.6)'; h.fillRect(0, 262, W, 2); });
    const mood = last ? (last.mood) : 1, w = WHO[G.who], x = W / 2; g.save(); g.beginPath(); g.rect(0, 0, W, 268); g.clip(); shadow(g, x, 262, 120, 26, .7); const cy = critter(g, w.id, x, 160, 1.12, eatT, mood); g.restore(); g.fillStyle = 'rgba(60,25,5,.25)'; g.fillRect(0, 264, W, 5);
    plateC(g, x, 352, .74);
    // スプーン
    const m = { kaba: 182, fuku: 178, hari: 192 }[w.id], k = cy < .3 ? sm(.05, .3, cy) : cy < .42 ? 1 : 1 - sm(.42, .75, cy), sx = lerp(x + 50, x + 2, k), sy = lerp(352, m, k); g.strokeStyle = '#7b8286'; g.lineWidth = 6; g.lineCap = 'round'; g.beginPath(); g.moveTo(sx + 8, sy + 2); g.lineTo(sx + 78, sy + 46); g.stroke(); g.strokeStyle = '#f3f7f8'; g.lineWidth = 2.4; g.stroke(); g.fillStyle = lg(g, sx - 14, sy - 8, sx + 12, sy + 8, '#fff', '#8c9499'); el(g, sx, sy, 15, 9, .4); g.fill(); if (cy < .4) { g.fillStyle = '#fbf7ea'; el(g, sx - 3, sy - 3, 9, 5.5, .3); g.fill(); g.fillStyle = css(curryC()); el(g, sx + 2, sy - 4, 8.5, 5, .3); g.fill(); g.fillStyle = 'rgba(255,245,215,.8)'; el(g, sx, sy - 6, 3, 1.2); g.fill(); }
    if (rnd() < dt * 3) addSteam(x + (rnd() - .5) * 130, 330, .16, 24);
    if (mood === 2 && !RM && rnd() < dt * 5) fx.push({ x: x + (rnd() - .5) * 240, y: 60 + rnd() * 120, vx: 0, vy: -16, t: 0, l: 1.1, c: '#fff3b0', r: 5 + rnd() * 5, star: 1 });
  }
  function drawFx(g, dt) { for (const f of fx) { f.t += dt; const k = f.t / f.l; if (k >= 1) { f.d = 1; continue; } if (!f.star) f.vy += 340 * dt; f.x += f.vx * dt; f.y += f.vy * dt; g.fillStyle = f.c; if (f.star) { g.globalAlpha = Math.sin(k * PI); const r = f.r; g.beginPath(); for (let i = 0; i < 8; i++) { const a = i * PI / 4, q = i % 2 ? r * .28 : r; g.lineTo(f.x + Math.cos(a) * q, f.y + Math.sin(a) * q); } g.fill(); } else { g.globalAlpha = 1 - k; el(g, f.x, f.y, f.r, f.r); g.fill(); } g.globalAlpha = 1; } fx = fx.filter(f => !f.d);
    for (const p of pops) { p.t += dt; const k = p.t / (p.l || 1.2); if (k > 1) { p.d = 1; continue; } g.globalAlpha = Math.min(1, (1 - k) * 3); const s = 1 + .35 * Math.exp(-p.t * 14); txt(g, p.s, clamp(p.x, 70, W - 70), p.y - k * 22, p.z * s, p.c || '#fff', 'center', 'rgba(60,24,4,.85)'); g.globalAlpha = 1; } pops = pops.filter(p => !p.d); }
  const say = (s, x, y, z, c, l) => pops.push({ s, x: x === undefined ? W / 2 : x, y: y || 120, z: z || 20, c, l, t: 0 });
  // 竹ぐし：断面と温度
  const TCOL = [[20, [70, 120, 200]], [45, [90, 190, 205]], [60, [235, 220, 120]], [75, [246, 160, 50]], [90, [226, 78, 34]], [100, [176, 28, 24]]];
  function pokeD(g, dt) { if (!poke) return; poke.t += dt; if (poke.t > 2.6) { poke = null; return; } const p = poke.p, e = surfE(), X = e.x + p.x / PR * e.rx, Y = e.y + p.y / PR * e.ry, k = sm(0, .16, poke.t); g.strokeStyle = 'rgba(50,20,0,.35)'; g.lineWidth = 5; g.lineCap = 'round'; g.beginPath(); g.moveTo(X + 4, Y + 4); g.lineTo(X + 52, Y - 90 + (1 - k) * -40); g.stroke(); g.strokeStyle = '#e7c27c'; g.lineWidth = 3.6; g.beginPath(); g.moveTo(X, Y); g.lineTo(X + 50, Y - 100 + (1 - k) * -40); g.stroke();
    const bw = 178, bx = clamp(X - bw / 2, 8, W - bw - 8), by = Y > 190 ? Y - 128 : Y + 34; g.globalAlpha = Math.min(1, poke.t * 6, (2.6 - poke.t) * 4); g.fillStyle = 'rgba(48,26,12,.93)'; rr(g, bx, by, bw, 74, 14); g.fill(); const c = [bx + 40, by + 37]; if (G.mode < 2) for (let i = 20; i >= 1; i--) { const q = i / 20, f = q * (p.T.length - 1), a = Math.min(p.T.length - 2, f | 0); g.fillStyle = css(ramp(TCOL, lerp(p.T[a], p.T[a + 1], f - a))); el(g, c[0], c[1], 28 * q, 28 * q); g.fill(); } else { ball(g, c[0], c[1], 26, 26, '#fff', ING[p.id].wall || '#eacb8a', '#6a4520'); }
    txt(g, ING[p.id].n, bx + 78, by + 17, 13, '#ffd9a0', 'left'); txt(g, poke.s, bx + 78, by + 38, 14, '#fff', 'left'); if (G.mode < 2) txt(g, '中心 ' + Math.round(p.T[0]) + '℃', bx + 78, by + 58, 12.5, '#ffd9a0', 'left'); g.globalAlpha = 1; }
  // ================= 音（はじめは消音） =================
  let AC = null, son = false, nzS = null, nzB = null;
  function audioOn() { try { AC = AC || new (window.AudioContext || window.webkitAudioContext)(); if (AC.state === 'suspended') AC.resume(); if (!nzS) { const b = AC.createBuffer(1, AC.sampleRate * 2, AC.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; const mkN = (tp, f, q) => { const s = AC.createBufferSource(), l = AC.createBiquadFilter(), a = AC.createGain(); s.buffer = b; s.loop = true; l.type = tp; l.frequency.value = f; l.Q.value = q; a.gain.value = 0; s.connect(l).connect(a).connect(AC.destination); s.start(); return a; }; nzS = mkN('highpass', 3600, .4); nzB = mkN('lowpass', 420, 1.2); } return true; } catch (e) { return false; } }
  function tone(f0, f1, d, v, tp, at) { if (!son || !AC) return; const t = AC.currentTime + (at || 0), o = AC.createOscillator(), a = AC.createGain(); o.type = tp || 'sine'; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + d); a.gain.setValueAtTime(.0001, t); a.gain.exponentialRampToValueAtTime(v, t + .008); a.gain.exponentialRampToValueAtTime(.0001, t + d); o.connect(a).connect(AC.destination); o.start(t); o.stop(t + d + .02); }
  function snd(k, a) { if (!son) return; if (k === 'cut') { tone(190, 70, .1, .3, 'triangle'); tone(900, 300, .035, .1, 'square'); } else if (k === 'blop') tone(lerp(230, 120, clamp(a / 18, 0, 1)), 330, .09, .07); else if (k === 'plop') { tone(320, 110, .16, .22); } else if (k === 'ok') [660, 880, 1100].forEach((f, i) => tone(f, f, .16, .09, 'triangle', i * .08)); else if (k === 'ng') tone(240, 170, .22, .1, 'triangle'); else if (k === 'tick') tone(720, 720, .05, .06, 'triangle'); else if (k === 'fin') [523, 659, 784, 1047].forEach((f, i) => tone(f, f, .3, .1, 'triangle', i * .12)); }
  function audioLoop() { if (!nzS) return; const t = AC.currentTime, s = !vis || !son ? 0 : 1; let z = 0, b = 0; if (G.step === 'onion' || G.step === 'fry') z = clamp((G.panT - 90) / 170, 0, 1) * (.03 + .05 * G.onW); if (G.water > 0 && ['simmer', 'roux', 'home'].includes(G.step)) b = G.boil * .22; if (pourA > 0) b += .2; nzS.gain.setTargetAtTime(z * s, t, .1); nzB.gain.setTargetAtTime(b * s, t, .1); }

  // ================= 進行・操作 =================
  const KEY = 'simulab:curry:v1'; let book = [], bestS = {}, mode = 0, who = 0, sel = ['beef', 'potato', 'carrot'];
  try { const o = JSON.parse(localStorage.getItem(KEY) || 'null'); if (o && Array.isArray(o.b)) { book = o.b.slice(0, 24); bestS = o.s || {}; } } catch (e) { }
  const store = () => { try { localStorage.setItem(KEY, JSON.stringify({ b: book, s: bestS })); return true; } catch (e) { return false; } };
  const names = l => l.map(i => ING[i].n).join('・');
  let hintK = '', btnK = '', gK = '', plQ = [], pourTot = 0, topSel = '', ready = false, accL = 0;
  const steps = [...$('ctSteps').children], SI = { home: -1, cut: 0, onion: 1, fry: 1, water: 2, simmer: 3, roux: 4, plate: 5, eat: 6 };
  function hint(s) { if (s !== hintK) { hintK = s; $('ctHint').innerHTML = s; } }
  function btns(l) { const k = JSON.stringify(l.map(b => [b.t, b.d, b.m, b.s])); if (k === btnK) return; btnK = k; const box = $('ctBtns'); box.innerHTML = ''; l.forEach(b => { const e = document.createElement('button'); e.type = 'button'; e.id = b.id; e.innerHTML = b.t + (b.s ? `<small>${b.s}</small>` : ''); if (b.m) e.className = 'main'; if (b.w || l.length === 1) e.classList.add('wide'); e.disabled = !!b.d; e.addEventListener('click', b.f); box.appendChild(e); }); }
  function gauges(l) { const k = JSON.stringify(l); if (k === gK) return; gK = k; $('ctGauge').innerHTML = l.map(q => `<div class="ct-g"><div>${q[0]}</div><i>${q[3] ? `<s style="left:${q[3][0]}%;width:${q[3][1] - q[3][0]}%"></s>` : ''}<u style="width:${clamp(q[1], 0, 100).toFixed(0)}%${q[4] ? ';background:' + q[4] : ''}"></u></i><span>${q[2]}</span></div>`).join(''); }
  const hz = () => { const z = zone(0) || [42, 66]; return [100 - z[1], 100 - z[0]]; };
  const zone = i => { if (G.mode !== 1) return null; const t = WHO[G.who].t[i]; return [clamp(t - K.EASY_TOL, 0, 100), clamp(t + K.EASY_TOL, 0, 100)]; };
  function setStep(s) { G.step = s; hintK = btnK = gK = ''; cv.style.touchAction = s === 'home' || s === 'eat' ? 'pan-y' : 'none'; $('ctSteps').hidden = s === 'home'; $('ctGo2').hidden = s !== 'home'; steps.forEach((e, i) => { e.className = i === SI[s] ? 'on' : i < SI[s] ? 'done' : ''; }); $('ctFire').hidden = !['onion', 'fry', 'simmer', 'roux'].includes(s); $('ctPick').hidden = s !== 'home'; $('ctPlate').hidden = s !== 'plate'; $('ctRes').hidden = s !== 'eat'; ui(); }
  function setFire(f) { G.fire = clamp(f, 0, 1); $('ctF').value = Math.round(G.fire * 100); fireT(); }
  function fireT() { const f = G.fire; $('ctFv').textContent = f < .02 ? '止' : f < .34 ? '弱火' : f < .68 ? '中火' : '強火'; }

  const DEMO = () => { const r = rnd; rnd = mulb(2026); newGame(['beef', 'potato', 'carrot'], 0, 0); G.boards.forEach((b, i) => { gridLines(b.id, [1, 2.9, 2.4, 2.4][i], i ? 0 : 3.5).forEach(l => cutBoard(b, l[0], l[1])); }); toOnion(); for (let i = 0; i < 1500 && G.onB < .72; i++) { panStep(1 / 30); G.on.forEach(o => o.h = 0); } toFry(); for (let i = 0; i < 60; i++) { panStep(1 / 30); moveParts(G.parts, 1 / 30, 0); } pour(720); toSimmer(); G.fire = .5; for (let i = 0; i < 700; i++) { wetStep(1 / 25); if (i % 4 === 0) moveParts(G.parts, 1 / 25, 1); } G.aku = []; for (let i = 0; i < 5; i++) { addRoux(0, 0); } G.blocks.forEach(b => b.bad = 0); for (let i = 0; i < 400; i++) { G.stirE = 5; G.idle = 0; wetStep(1 / 25); } G.fire = .4; Liq.clear(); Liq.q.fill(conc()); G.parts.forEach(p => { p.sink *= .72; }); rnd = r; };
  function goHome() { DEMO(); pops = []; fx = []; steam = []; bubs = []; poke = null; tray = null; setStep('home'); trayUi(); }
  function start() { newGame(sel, mode, mode ? who : (rnd() * 3) | 0); scars = []; demo = 0; pops = []; fx = []; steam = []; bubs = []; Liq.clear(); last = null; setFire(.45); setStep('cut'); say('トントン 切ろう！', W / 2, 96, 22); snd('ok'); $('ctWrap').scrollIntoView({ block: 'nearest' }); }
  function nextBoard() { G.auto = 0; if (G.bi < G.boards.length - 1) { G.bi++; scars = []; snd('tick'); btnK = ''; ui(); } else { G.bi = G.boards.length; toOnion(); setStep('onion'); say('じゅわ〜', W / 2, 110, 24); snd('plop'); } }
  function autoCut() { if (G.auto) return; const bd = G.boards[G.bi]; G.auto = { l: gridLines(bd.id, bd.id === 'onion' ? 1 : 2.8, bd.id === 'onion' ? 3.5 : 0), t: 0 }; }
  function doCut(x0, y0, x1, y1) { const b = BD(), bd = G.boards[G.bi], q = (x, y) => [(x - b.x) / b.s, (y - b.y) / b.s], n = cutBoard(bd, q(x0, y0), q(x1, y1)); chop = { l: [x0, y0, x1, y1], t: 0 }; if (n) { scars.push([x0, y0, x1, y1]); if (scars.length > 30) scars.shift(); snd('cut'); for (let i = 0; i < 9; i++) { const k = rnd(); fx.push({ x: lerp(x0, x1, k), y: lerp(y0, y1, k), vx: (rnd() - .5) * 130, vy: -50 - rnd() * 80, t: 0, l: .4, c: ING[bd.id].wall, r: 1 + rnd() * 1.6 }); } if (n > 2) say(['サクッ', 'トンッ', 'ザクッ'][(rnd() * 3) | 0], (x0 + x1) / 2, 88, 20); } else say('具に かすらなかった', W / 2, 92, 15, '#ffe9c0', .8); ui(); return n; }

  const dst = (p) => { const e = G.water > 0 ? surfE() : floorE(); return [(p.x - e.x) / e.rx, (p.y - e.y) / e.ry]; };
  function pos(e) { const r = cv.getBoundingClientRect(); return [(e.clientX - r.left) / (r.width / W), (e.clientY - r.top) / (r.height / Hh)]; }
  cv.addEventListener('pointerdown', e => { const [x, y] = pos(e); Object.assign(ptr, { x, y, sx: x, sy: y, vx: 0, vy: 0, down: true, t: performance.now(), mv: 0, lt: performance.now() }); try { cv.setPointerCapture(e.pointerId); } catch (_) { }
    if (G.step === 'home') { const [u, v] = dst(ptr); if (u * u + v * v < 1) { Liq.push(u, v, .2, -1.4); bubs.push({ x: u, y: v, r: 15, t: 0, l: .7, pop: 0 }); snd('plop'); } } if (G.step === 'roux' && y > 392) tray = { x, y }; if (G.step === 'plate' && topSel) placeTop(x, y); });
  cv.addEventListener('pointermove', e => { if (!ptr.down) return; const [x, y] = pos(e), t = performance.now(), d = Math.max(.008, (t - ptr.lt) / 1000); ptr.vx = lerp(ptr.vx, (x - ptr.x) / d, .6); ptr.vy = lerp(ptr.vy, (y - ptr.y) / d, .6); ptr.mv += Math.hypot(x - ptr.x, y - ptr.y); ptr.lt = t; ptr.x = x; ptr.y = y; });
  function up() { if (!ptr.down) return; ptr.down = false; const q = performance.now() - ptr.t;
    if (G.step === 'cut' && !G.auto) { if (Math.hypot(ptr.x - ptr.sx, ptr.y - ptr.sy) > 22) doCut(ptr.sx, ptr.sy, ptr.x, ptr.y); else say('指で なぞってみて', W / 2, 92, 16, '#fff'); }
    if (tray) { const [u, v] = dst(ptr); if (u * u + v * v < 1.05) dropRoux(clamp(u, -.75, .75), clamp(v, -.75, .75)); else if (ptr.mv < 14) dropRoux((rnd() - .5) * .9, (rnd() - .5) * .8); tray = null; }
    else if ((G.step === 'simmer' || G.step === 'roux') && ptr.mv < 9 && q < 450) doPoke(ptr.x, ptr.y); }
  cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', () => { ptr.down = false; tray = null; });
  function dropRoux(u, v) { if (G.rouxIn >= 12) return say('ルウは ここまで！'); const bad = G.Tw > 93; addRoux(u * PR, v * PR); setTimeout(() => { Liq.push(u, v, .2, -1.2); snd('plop'); }, 230); if (bad) { say('あつすぎる！ だまに なりそう', W / 2, 110, 17, '#ffd0a0', 1.7); snd('ng'); } btnK = ''; ui(); }
  function doPoke(x, y) { const e = surfE(); let b = null, bd = 1e9; for (const p of G.parts) { const d = Math.hypot(e.x + p.x / PR * e.rx - x, e.y + p.y / PR * e.ry - y) / (p.R + 1); if (d < bd) { bd = d; b = p; } } if (!b || bd > 26) return; const q = b.kt / ktOpt(b.id), m = ING[b.id].meat; poke = { p: b, t: 0, s: m ? (b.safe >= SRC.SAFE_MIN ? '中まで OK' : 'まだ 生かも') : q < .25 ? 'カチカチ' : q < .75 ? 'まだ かたい' : q < 1.5 ? 'すっと 入った' : q < 3.2 ? 'やわらかい' : 'ほろっ…' }; snd('tick'); }
  function placeTop(x, y) { const p = PLATE(), u = (x - p.x) / p.rx, v = (y - p.y) / p.ry; if (u * u + v * v > .66) return; if (Pl.tops.length > 7) Pl.tops.shift(); Pl.tops.push({ id: topSel, u, v, s: (rnd() * 1e6) | 0 }); snd('plop'); }
  function toPlate() { const u = unsafe(); if (u.length) { say('お肉や えびの 中が まだ！', W / 2, 120, 18, '#ffd0a0', 2); snd('ng'); return false; } G.auto = 0; Pl.clear(); Pl.setRice(Pl.shape); topSel = ''; G.fire = 0;
    const by = {}; G.parts.slice().sort((a, b) => b.R - a.R).forEach(p => (by[p.id] = by[p.id] || []).push(p)); plQ = []; for (let i = 0; plQ.length < 15 && i < 20; i++) for (const k in by) if (by[k][i] && plQ.length < 15) plQ.push(by[k][i]); if (plQ.length > 6) plQ.sort(() => rnd() - .5); pourTot = 0; setStep('plate'); plateUi(); say('もりつけ！', W / 2, 60, 24); snd('ok'); return true; }
  const PMAX = 34;
  function platePour(dt, x, y) { const p = PLATE(), u = clamp((x - p.x) / p.rx, -.82, .82), v = clamp((y - p.y) / p.ry, -.82, .82); if (pourTot >= PMAX || u * u + v * v > .7) return; const a = dt * 8.5; Pl.add(u, v, a); pourTot += a; const want = Math.floor(pourTot / PMAX * plQ.length); while (Pl.parts.length < want) { const q = plQ[Pl.parts.length], an = rnd() * TAU, d = .1 + rnd() * .3; let U = u + Math.cos(an) * d, V = v + Math.sin(an) * d; for (let k = 0; k < 9; k++) for (const o of Pl.parts) { const X = U - o.u, Y = V - o.v, D = Math.hypot(X, Y) || .01, m = (q.R + o.p.R) * .068; if (D < m) { U += X / D * (m - D) * .7; V += Y / D * (m - D) * .7; } } const D = Math.hypot(U, V); if (D > .74) { U *= .74 / D; V *= .74 / D; } Pl.parts.push({ p: q, u: U, v: V, t: 0 }); snd('blop', 8); } }
  const plO = () => ({ cc: conc(), dk: clamp(G.onB * .5 + G.scorch * .5, 0, .6), tom: G.tomato });
  function finish() { const t = taste(), j = judge(t, G.mode, G.who); let mood = 1; const free = G.mode === 0; const f = Math.round(clamp(100 - Math.abs(t.soft - 56) * .5 - t.burn * .7 - Math.max(0, 55 - t.sweet) * .4 - Math.abs(t.thick - 50) * .4 - Math.abs(t.wat - 30) * .35 - t.lump * .4 - t.aku * 5, 10, 100)); const sc = free ? f : j.score; mood = sc >= 72 ? 2 : sc >= 45 ? 1 : 0;
    last = { t, j, sc, mood, free }; eatT = 0; if (!free) { const k = G.mode + ':' + WHO[G.who].id; last.nb = j.score > (bestS[k] || 0); bestS[k] = Math.max(bestS[k] || 0, j.score); store(); } Pl.paint(plO(), 2); setStep('eat'); result(); snd(mood === 2 ? 'fin' : 'ok'); }
  const W5 = [['かたい', 'すこし かため', 'ほくほく', 'やわらかい', 'くずれた'], ['からい・あっさり', 'ほんのり', 'やさしい甘み', 'しっかり', 'とても甘い'], ['さらさら', 'かるい', 'ほどよい', 'とろとろ', 'もったり'], ['なし', 'すこし', '気になる', 'にがい', 'まっくろ'], ['こい味', 'ほどよい', 'うすめ', '水っぽい', 'とても水っぽい']];
  const wd = (i, v) => W5[i][i === 0 ? (v < 28 ? 0 : v < 43 ? 1 : v < 62 ? 2 : v < 80 ? 3 : 4) : i === 3 ? (v < 6 ? 0 : v < 20 ? 1 : v < 42 ? 2 : v < 72 ? 3 : 4) : i === 4 ? (v < 12 ? 0 : v < 45 ? 1 : v < 64 ? 2 : v < 84 ? 3 : 4) : (v < 20 ? 0 : v < 40 ? 1 : v < 62 ? 2 : v < 82 ? 3 : 4)];
  function comment() {
    const { t, j, free } = last, w = WHO[G.who], s = t.what.replace('の固さ', ''), P = [], N = [];
    if (t.hasSoft) { if (t.soft < 35) N.push([70 - t.soft, `${s}が、まだ ガリッと かたい…`]); else if (t.soft > 78) (free || j.d[0] > 0 ? N : P).push([t.soft - 50, `${s}が くずれて、ルウに とけちゃった。`]); else P.push([40, `${s}が ${t.soft > 60 ? 'ふんわり やわらかい' : 'ほくほく'}！`]); if (t.mx - t.mn > 45) N.push([44, '大きいのは かたくて、小さいのは くずれてる。大きさが ばらばらだったかな。']); }
    if (t.burn > 18) N.push([t.burn + 25, 'ちょっと にがいかも。どこかで こげたね。']); if (t.sweet > 66) P.push([t.sweet, '玉ねぎの あまみが すごい！']); else if (t.sweet < 32) N.push([50 - t.sweet, '玉ねぎが まだ さっぱり。もっと いためたら あまくなりそう。']);
    if (t.lump > 6) N.push([45, 'ルウの かたまり（だま）を かじっちゃった。']); if (t.wat > 66) (free || j.d[4] > 0 ? N : P).push([t.wat - 20, 'スープみたいに さらさらだね。']); else if (t.wat < 9) N.push([42, 'こくて しょっぱい！ ごはんが すすみすぎる。']);
    if (t.thick > 40 && t.thick < 82) P.push([45, 'とろみが ごはんに よくからむ。']); else if (t.thick >= 82) (free || j.d[2] > 0 ? N : P).push([30, 'もったり。スプーンが 立ちそう。']); if (t.aku < .25 && G.akuMade > 5) P.push([20, 'あくを 取ったから、すっきりした味。']);
    P.sort((a, b) => b[0] - a[0]); N.sort((a, b) => b[0] - a[0]); const q = []; if (last.mood === 2) { if (P[0]) q.push(P[0][1]); if (P[1]) q.push(P[1][1]); if (N[0] && !free && j.star < 3) q.push(N[0][1]); q.push(['おかわり！', 'また 作ってね。', 'ぺろりと 食べちゃった。'][Math.floor(t.sweet) % 3]); } else { if (N[0]) q.push(N[0][1]); if (N[1]) q.push(N[1][1]); if (P[0]) q.push('でも、' + P[0][1]); }
    if (!q.length) q.push('うん、カレーの あじ。ほっとするね。'); return q.join(' ');
  }
  function tipT() { const { t, j, free } = last, o = []; const D = j.d; const tg = free ? [0, 0, 0, 0, 0] : D; if (t.burn > 18) o.push('こげは「火が強い・まぜない」で出ます。色がつきはじめたら、弱めの火に。'); if ((free ? t.soft < 40 : tg[0] < 0) && t.hasSoft) o.push('固いときは、小さめに切るか、もう少し長く煮ます。大きさが2倍だと、熱が中までとどくのに、およそ4倍かかります。'); if (!free && tg[0] > 0) o.push('くずれすぎたら、大きめに切るか、煮る時間を短くします。'); if (!free && tg[1] < 0) o.push('甘みを出すには、弱めの中火で、あめ色まで。'); if (!free && tg[1] > 0) o.push('今回は、玉ねぎを早めに切り上げたほうが、このみに近づきます。'); if (t.lump > 6) o.push('だまは、火を止めてからルウを入れると、できにくくなります。'); if (!free && tg[2] < 0) o.push('とろみは、ルウをとかしたあと、弱火でまぜながら煮るとつきます。'); if (!free && tg[2] > 0) o.push('とろみが強すぎました。ルウをへらすか、水を多めに。'); if (!free && tg[4] > 0) o.push('水っぽいときは、ルウを1かけふやします。'); if (!free && tg[4] < 0) o.push('こすぎました。水を多めにしてみましょう。'); return o.slice(0, 2).join('<br>') || '切る大きさや火かげんを変えると、ちがう味になります。'; }
  function result() { const { t, j, sc, free } = last, w = WHO[G.who]; $('ctStar').innerHTML = free ? `できあがり！<small>おいしさ ${sc}点</small>` : `${'★'.repeat(j.star)}${'☆'.repeat(3 - j.star)}<small>${w.n}の まんぞく ${sc}点${last.nb ? '（自己ベスト！）' : '（ベスト ' + bestS[G.mode + ':' + w.id] + '点）'}</small>`;
    $('ctSay').innerHTML = `<b>${w.k}${w.n}</b>「${comment()}」`; const v = [t.soft, t.sweet, t.thick, t.burn, t.wat], L = [t.what, '玉ねぎの甘み', 'とろみ', 'こげ', '水っぽさ'], C = ['#d29a22', '#c9641a', '#8a4516', '#33241c', '#4c8ea8'], tol = G.mode === 2 ? K.HARD_TOL : K.EASY_TOL;
    $('ctBars').innerHTML = L.map((n, i) => { if (i === 0 && !t.hasSoft) return ''; const TI = i ? w.t[i] : 100 - w.t[0], z = free ? null : [clamp(TI - (i === 3 ? tol * .5 : tol), 0, 100), clamp(TI + (i === 3 ? tol * .5 : tol), 0, 100)]; return `<div class="ct-g"><div>${n}</div><i>${z ? `<s style="left:${z[0]}%;width:${z[1] - z[0]}%"></s>` : ''}<u style="width:${Math.max(2, i ? v[i] : 100 - v[0])}%;background:${C[i]}"></u></i><span>${wd(i, v[i])}</span></div>`; }).join('') + (free ? '' : `<p class="ct-tip">緑の帯が、${w.n}の「ちょうどいい」です。</p>`);
    $('ctTip').innerHTML = '💡 ' + tipT(); $('ctName').value = autoName(); $('ctSave').disabled = false; $('ctSave').textContent = 'レシピ帳に入れる'; }
  function autoName() { const { t } = last, a = t.burn > 40 ? 'ほろにが' : t.sweet > 70 ? 'あめ色' : t.thick > 65 ? 'とろとろ' : t.wat > 60 ? 'さらさら' : t.soft > 70 ? 'とけるおいもの' : 'ほくほく', m = G.sel[0]; return a + (m ? ING[m].n : '玉ねぎ') + 'カレー'; }
  function advice() {   // 説明の1行
    const s = G.step, ez = G.mode < 2;
    if (s === 'home') return hint('🍛 急がなくて だいじょうぶ。おすと、すぐに はじまります。');
    if (s === 'cut') { const bd = G.boards[G.bi]; if (!bd) return; return hint(bd.cuts && bd.id === 'onion' ? '🔪 <b>玉ねぎ</b>：うすく切るほど、早く 色がついて あまくなります。' : bd.cuts ? `🔪 <b>${ING[bd.id].n}</b>：大きいほど、火が通りにくくなります。すきな大きさに切ってね。` : `🔪 <b>${ING[bd.id].n}</b>を、指で なぞって切ろう。なぞった線で切れます。`); }
    if (s === 'onion' || s === 'fry') { if (G.onX > .1) return hint('🔥 <b>こげはじめた！</b> 火を弱めて、ぐるぐる まぜよう。'); if (s === 'fry') return hint('🥄 お肉の色が変わるまで、かるく まぜよう。よければ、水を入れます。'); const b = G.onB; return hint(b < .13 ? '🧅 なべの中を ぐるぐる。白い玉ねぎが、すきとおってきます。' : b < .3 ? '🧅 すきとおってきた。ここから 色がつきます。' : b < .62 ? '🧅 <b>きつね色</b>。いい かおり。もう少しで あめ色です。' : b < 1 ? '🧅 <b>あめ色</b>！ 甘みたっぷり。こげる前に、ほかの具を入れよう。' : '🧅 こげる 手前。いそいで つぎへ！'); }
    if (s === 'water') return hint('💧 なべを <b>長おし</b>すると、水が出ます。はなすと止まります。ふつうは 600〜800 mL。');
    if (s === 'simmer') { if (G.fire < .02) return hint(unsafe().length ? '🥩 お肉などの中が、まだ 75℃で1分に なっていません。もう少し煮よう。' : '🍲 火を止めました。ルウを入れる 準備 OK！'); if (G.boil < .02 && G.Tw < 97) return hint('🍲 火をつけて、ふっとうを 待とう。具をタップすると、竹ぐしで 固さがわかります。'); return hint(G.aku.length ? '🥄 白っぽい <b>あく</b>が うかんできた。おたまで なぞって 取ろう。' : '🍲 ことこと。具をタップして、竹ぐしが <b>すっと</b> 入ったら OK。'); }
    if (s === 'roux') { const n = (G.water / K.WPB); if (!G.rouxIn) return hint(G.fire > .02 && G.Tw > 93 ? '🔥 ぐつぐつの ままだと、ルウが だまに なりやすい。<b>火を止めてから</b>入れよう。' : `🍫 下のルウを、なべへ。この水の量なら ${Math.max(1, Math.round(n))}かけ くらいが ふつうの こさです。`); if (G.blocks.length || G.lump > 1) return hint('🥄 ぐるぐる まぜて、ルウを とかそう。'); if (G.gel < .55) return hint(G.fire < .1 ? '🔥 とけた！ <b>弱火</b>をつけて、まぜながら煮ると とろみがつきます。' : '🥄 でんぷんが ふくらんで、とろみが ついてきます。底が こげないように まぜて。'); return hint('🍛 とろっと してきた！ このみの とろみで、もりつけよう。'); }
    if (s === 'plate') return hint(topSel ? `👆 お皿をタップして、<b>${TOPS[topSel]}</b>を のせよう。` : pourTot < 8 ? '🍛 お皿を <b>長おし</b>すると、カレーが出ます。すきな所に かけてね。' : '✨ トッピングもできます。できたら「いただきます」！');
    if (s === 'eat') return hint('😋 名前をつけて、レシピ帳に のこそう。');
  }
  function ui() {
    if (!ready) return; advice(); const s = G.step, ez = G.mode < 2;
    if (s === 'home') { btns([{ id: 'ctGo', t: '🔪 この具で 作りはじめる', s: names(sel) ? '玉ねぎ・' + names(sel) : '玉ねぎだけ', m: 1, f: start }]); gauges([]); }
    else if (s === 'cut') { const bd = G.boards[G.bi]; if (!bd) return; const l = G.bi === G.boards.length - 1; btns([{ id: 'ctAuto', t: '✨ おまかせ', f: autoCut, d: !!G.auto }, { id: 'ctNext', t: l ? '🍳 いためる →' : '次の具へ →', s: l ? '' : ING[G.boards[G.bi + 1].id].n, m: 1, f: nextBoard, d: !!G.auto }]); const r = bd.ps.map(eqR), a = Math.max(...r) * 2, b = Math.min(...r) * 2; gauges([['いちばん大きい', a * 16, '約 ' + a.toFixed(1) + ' cm'], ['いちばん小さい', b * 16, '約 ' + b.toFixed(1) + ' cm']]); }
    else if (s === 'onion') { btns([{ id: 'ctNext', t: '🥕 ほかの具を入れる →', m: 1, f: () => { if (G.step !== 'onion') return; toFry(); fallT = 1; setStep('fry'); snd('plop'); } }]); gauges(ez ? [['玉ねぎの甘み', taste().sweet, G.onX > .1 ? 'こげてる！' : G.onB < .13 ? '白い' : G.onB < .3 ? 'とうめい' : G.onB < .62 ? 'きつね色' : 'あめ色', zone(1), css(ramp(ONR, Math.max(.3, G.onB)))]] : []); }
    else if (s === 'fry') { btns([{ id: 'ctNext', t: '💧 水を入れる →', m: 1, f: () => { if (G.step === 'fry') setStep('water'); } }]); gauges(ez ? [['玉ねぎの甘み', taste().sweet, G.onX > .1 ? 'こげてる！' : 'いい感じ', zone(1), css(ramp(ONR, Math.max(.3, G.onB)))]] : []); }
    else if (s === 'water') { btns([{ id: 'ctNext', t: '🔥 煮はじめる →', s: G.water < 300 ? '300 mL から' : '', m: 1, d: G.water < 300, f: () => { if (G.step !== 'water') return; toSimmer(); setFire(.6); setStep('simmer'); } }]); gauges([['水', G.water / 12, Math.round(G.water / 10) * 10 + ' mL', [50, 67], '#4c8ea8']]); }
    else if (s === 'simmer') { btns([{ id: 'ctOff', t: G.fire < .02 ? '🔥 火をつける' : '🛑 火を止める', f: () => { setFire(G.fire < .02 ? .45 : 0); btnK = ''; ui(); } }, { id: 'ctNext', t: '🍫 ルウの段へ', m: 1, f: () => { if (G.step === 'simmer') { G.aku.length && say('あくが ' + G.aku.length + 'こ のこった', W / 2, 110, 15); setStep('roux'); } } }]); const t = taste(), u = unsafe().length; gauges(ez ? [[t.what, 100 - t.soft, wd(0, t.soft), hz(), '#d29a22']].filter(() => t.hasSoft).concat(G.parts.some(p => ING[p.id].meat) ? [['肉・えびなどの中', u ? 40 : 100, u ? 'まだ 生かも' : '75℃で1分 OK', null, u ? '#c0392b' : '#5a9a3c']] : []) : []); }
    else if (s === 'roux') { btns([{ id: 'ctOff', t: G.fire < .02 ? '🔥 弱火をつける' : '🛑 火を止める', f: () => { setFire(G.fire < .02 ? .25 : 0); btnK = ''; ui(); } }, { id: 'ctNext', t: '🍚 もりつける', m: 1, d: G.roux < 10 || G.blocks.length > 0, f: () => { if (G.step === 'roux') toPlate(); } }]); const t = taste(); gauges(ez ? [['とろみ', t.thick, wd(2, t.thick), zone(2) || [36, 64], '#8a4516'], ['ルウ', G.rouxIn * 100 / 12, G.rouxIn + ' かけ', null, '#7a3c13']].concat(t.hasSoft ? [[t.what, 100 - t.soft, wd(0, t.soft), hz(), '#d29a22']] : []) : [['ルウ', G.rouxIn * 100 / 12, G.rouxIn + ' かけ', null, '#7a3c13']]); }
    else if (s === 'plate') { btns([{ id: 'ctNext', t: '🥄 いただきます！', m: 1, d: pourTot < 8, f: () => { if (G.step === 'plate') finish(); } }]); gauges([['カレー', pourTot / PMAX * 100, pourTot >= PMAX ? 'からっぽ' : Math.round(pourTot / PMAX * 100) + '%']]); }
    else { btns([]); gauges([]); }
    const h = $('ctHud'); let q = '';
    if (s === 'home') q = 'カレーを作るだけ'; else if (s === 'cut') q = G.boards[G.bi] ? `${ING[G.boards[G.bi].id].n}<small>${G.boards[G.bi].ps.length > 1 ? G.boards[G.bi].ps.length + 'こに なった' : 'まるごと'}</small>` : ''; else if (s === 'onion' || s === 'fry') q = `いためて ${Math.round(G.tm)}分<small>なべ ${Math.round(G.panT / 5) * 5}℃くらい</small>`; else if (s === 'water') q = `${Math.round(G.water / 10) * 10} mL`; else if (s === 'simmer' || s === 'roux') q = `${s === 'simmer' ? '煮て' : 'ルウを とかす'} ${s === 'simmer' ? Math.round(G.simT) + '分' : ''}<small>湯 ${Math.round(G.Tw)}℃${s === 'simmer' ? '・あく ' + G.akuTaken + 'こ' : ''}</small>`; else if (s === 'plate') q = 'もりつけ'; else q = WHO[G.who].k + WHO[G.who].n;
    if (h.innerHTML !== q) h.innerHTML = q;
  }
  // 具をえらぶ
  function trayUi() { const box = $('ctTray'); if (!box.childElementCount) { ['onion'].concat(Object.keys(ING).filter(i => i !== 'onion')).forEach(id => { const b = document.createElement('button'); b.type = 'button'; b.dataset.i = id; const c = mk(144, 144), g = c.getContext('2d'); g.scale(2, 2); let s; if (ING[id].cut) { const P = hull(SHAPE[id]()); s = pieceSprite({ id, pts: P, ed: P.map(() => 0) }, 5.3, id === 'carrot' || id === 'eggplant' ? -.5 : 0, 5, 0, null, 0, .9); } else s = miniSprite(id, id === 'chickpea' || id === 'redbean' ? 13 : 19, 0, null, 7); icon(g, s, 72); b.appendChild(c); b.appendChild(document.createTextNode(ING[id].n)); if (id === 'onion') { b.className = 'on fix'; b.title = 'いつも入ります'; b.addEventListener('click', () => hint('🧅 玉ねぎは、カレーの土台。いつも入ります。')); } else b.addEventListener('click', () => { const k = sel.indexOf(id); if (k >= 0) sel.splice(k, 1); else { if (sel.length >= 5) sel.shift(); sel.push(id); } snd('tick'); trayUi(); btnK = ''; ui(); }); box.appendChild(b); }); }
    [...box.children].forEach(b => { if (b.dataset.i !== 'onion') { const on = sel.includes(b.dataset.i); b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); } }); $('ctCnt').textContent = `玉ねぎ ＋ すきな具を5つまで（いま ${sel.length}つ）`;
    const o = $('ctOrder'); o.hidden = !mode; if (mode) { const w = WHO[who]; o.innerHTML = `<b>${w.k}${w.n}の おねがい</b>「${w.say}」<br>自己ベスト：${bestS[mode + ':' + w.id] ? bestS[mode + ':' + w.id] + '点' : 'まだ'}${mode === 2 ? '　めもりは 出ません。色と竹ぐしが たよりです。' : ''} <button type="button" id="ctWho" style="border:1.5px solid #dcc9ab;background:#fff;border-radius:999px;padding:7px 12px;font:inherit;font-weight:800;min-height:38px;cursor:pointer">🔁 べつの人にする</button>`; $('ctWho').onclick = () => { who = (who + 1) % 3; trayUi(); }; } }
  [...$('ctMode').children].forEach(b => b.addEventListener('click', () => { mode = +b.dataset.m; [...$('ctMode').children].forEach(q => { q.classList.toggle('on', q === b); q.setAttribute('aria-pressed', q === b); }); snd('tick'); trayUi(); }));
  function plateUi() { const r = $('ctRice'), t = $('ctTop'); if (r.children.length < 2) { RICE.forEach((n, i) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = n; b.addEventListener('click', () => { if (G.step !== 'plate') return; Pl.setRice(i); Pl.act = 2; plateUi(); snd('tick'); }); r.appendChild(b); }); Object.keys(TOPS).forEach(k => { const b = document.createElement('button'); b.type = 'button'; b.dataset.k = k; b.textContent = TOPS[k]; b.addEventListener('click', () => { topSel = topSel === k ? '' : k; plateUi(); ui(); }); t.appendChild(b); }); const b = document.createElement('button'); b.type = 'button'; b.dataset.k = '-'; b.textContent = '↺ のせたものを取る'; b.addEventListener('click', () => { Pl.tops = []; topSel = ''; plateUi(); ui(); }); t.appendChild(b); }
    [...r.children].slice(1).forEach((b, i) => b.classList.toggle('on', i === Pl.shape)); [...t.children].slice(1).forEach(b => b.classList.toggle('on', b.dataset.k === topSel)); }
  $('ctF').addEventListener('input', e => { G.fire = +e.target.value / 100; fireT(); btnK = ''; ui(); });
  $('ctSnd').addEventListener('click', () => { son = !son; if (son && !audioOn()) son = false; $('ctSnd').textContent = son ? '🔊 音あり' : '🔇 音を出す'; $('ctSnd').setAttribute('aria-pressed', son); snd('ok'); });
  $('ctGo2').addEventListener('click', start);
  $('ctAgain').addEventListener('click', () => { goHome(); $('resultPanel').scrollIntoView({ block: 'start' }); });

  // ---------- 画像・レシピ帳 ----------
  function card(w, h, full) { const c = mk(w, h), g = c.getContext('2d'); if (full) { g.scale(w / 345, w / 345); const W0 = W; W = 345; bg = {}; const H = h / (w / 345); g.save(); wood(g, 0, 0, 345, H, '#8a5a34', '#4b2810', 71, false); g.fillStyle = lg(g, 0, 0, 345, H, 'rgba(255,220,160,.35)', 'rgba(255,200,140,0)', 'rgba(30,8,0,.45)'); g.fillRect(0, 0, 345, H); g.restore(); const n = $('ctName').value.trim() || 'わたしのカレー'; g.fillStyle = 'rgba(255,248,232,.96)'; rr(g, 16, 16, 313, 66, 14); g.fill(); txt(g, n, 172.5, 42, Math.min(25, 290 / Math.max(6, [...n].length)), '#7a2f08'); txt(g, '玉ねぎ' + (G.sel.length ? '・' + names(G.sel) : ''), 172.5, 67, Math.min(11.5, 290 / (4 + names(G.sel).length)), '#5b3d22'); plateD(g, 172.5, 218, .97);
        const t = last.t, v = [t.soft, t.sweet, t.thick, t.burn, t.wat], L = [t.what, '玉ねぎの甘み', 'とろみ', 'こげ', '水っぽさ'], C = ['#d29a22', '#c9641a', '#8a4516', '#33241c', '#4c8ea8']; g.fillStyle = 'rgba(255,248,232,.96)'; rr(g, 16, 350, 313, 70, 12); g.fill(); L.forEach((s, i) => { const x = 47 + i * 62.5; g.fillStyle = '#eadcc4'; rr(g, x - 25, 372, 50, 8, 4); g.fill(); g.fillStyle = C[i]; rr(g, x - 25, 372, Math.max(8, (i ? v[i] : 100 - v[0]) * .5), 8, 4); g.fill(); txt(g, s, x, 362, Math.min(9, 58 / s.length), '#5b3d22'); txt(g, i === 0 && !t.hasSoft ? '—' : wd(i, v[i]), x, 394, Math.min(9, 58 / wd(i, v[i]).length), '#7a2f08'); }); txt(g, 'シミュラボ shimulabo.com', 172.5, 411, 8.5, '#8a7358'); W = W0; bg = {}; }
    else { g.fillStyle = '#8a5a34'; g.fillRect(0, 0, w, h); const k = w / 372; g.translate(w / 2, h / 2 - 3); plateD(g, 0, 0, k); } return c; }
  $('ctImg').addEventListener('click', () => { const b = $('ctImg'), o = '📷 画像で保存'; try { card(1080, 1350, true).toBlob(x => { if (!x) { b.textContent = '保存できませんでした'; return; } const a = document.createElement('a'); a.href = URL.createObjectURL(x); a.download = 'curry.png'; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); b.textContent = '保存しました'; setTimeout(() => b.textContent = o, 1800); }, 'image/png'); } catch (e) { b.textContent = '保存できませんでした'; } });
  $('ctSave').addEventListener('click', () => { if (!last) return; const t = last.t; book.unshift({ n: ($('ctName').value.trim() || 'わたしのカレー').slice(0, 16), p: card(320, 240).toDataURL('image/jpeg', .82), i: names(G.sel), w: [wd(0, t.soft), wd(1, t.sweet), wd(2, t.thick)], s: last.sc, m: G.mode, k: WHO[G.who].n }); book = book.slice(0, 24); while (!store() && book.length > 1) book.pop(); $('ctSave').disabled = true; $('ctSave').textContent = '入れました！'; snd('fin'); bookUi(); });
  function bookUi() { const b = $('ctBook'); b.innerHTML = ''; book.forEach((r, i) => { const d = document.createElement('div'), im = document.createElement('img'), n = document.createElement('b'), s = document.createElement('span'), x = document.createElement('button'); im.src = /^data:image\/jpeg/.test(r.p) ? r.p : ''; im.alt = r.n; n.textContent = r.n; s.textContent = `玉ねぎ${r.i ? '・' + r.i : ''}／${(r.w || []).join('・')}／${r.m ? r.k + ' ' : ''}${r.s}点`; x.type = 'button'; x.textContent = '×'; x.setAttribute('aria-label', r.n + 'を消す'); let arm = 0; x.addEventListener('click', () => { if (Date.now() - arm < 3000) { book.splice(i, 1); store(); bookUi(); } else { arm = Date.now(); x.textContent = '消す'; x.style.borderRadius = '10px'; x.style.width = '44px'; setTimeout(() => { x.textContent = '×'; x.style.width = ''; x.style.borderRadius = ''; }, 3000); } }); d.append(im, n, s, x); b.appendChild(d); }); $('ctBookT').textContent = book.length ? `${book.length}まい。この端末のブラウザの中だけに のこります（24まいまで）。` : 'まだ ありません。作ったカレーに名前をつけると、ここに ならびます（この端末の中だけ）。'; }

  // ================= くり返し =================
  function autoStir(dt) { T_ += dt; return [Math.cos(T_ * 1.15) * 5.2, Math.sin(T_ * 1.15) * 5]; } let T_ = 0;
  function update(dt) {
    const s = G.step; pourA = 0; if (fallT > 0) fallT = Math.max(0, fallT - dt * 2.6);
    if (s === 'cut' && G.auto) { G.auto.t -= dt; if (G.auto.t <= 0) { const l = G.auto.l.shift(), b = BD(); if (l) { doCut(b.x + l[0][0] * b.s, b.y + l[0][1] * b.s, b.x + l[1][0] * b.s, b.y + l[1][1] * b.s); G.auto.t = .17; } else { G.auto = 0; btnK = ''; ui(); } } }
    if (s === 'onion' || s === 'fry') { panStep(dt * (G.mode < 2 && G.onB > .85 ? .42 : 1)); if (ptr.down) { const e = floorE(), q = PR; stirAt((ptr.x - e.x) / e.rx * q, (ptr.y - e.y) / e.ry * q, ptr.vx / e.rx * q, ptr.vy / e.ry * q, dt); } moveParts(G.on, dt, 0); if (s === 'fry') moveParts(G.parts, dt, 0); }
    if (s === 'water' && ptr.down) { const n = pour(dt * 230); if (n) { pourA = 1; const [u, v] = [clamp(dst(ptr)[0], -.6, .6), clamp(dst(ptr)[1], -.4, .7)]; Liq.push(u, v, .12, (rnd() - .6) * .9); } }
    const wet = G.water > 0 && ['water', 'simmer', 'roux', 'home'].includes(s);
    if (wet) {
      if (s === 'home') { const [x, y] = autoStir(dt), vx = -Math.sin(T_ * 1.15) * 6, vy = Math.cos(T_ * 1.15) * 6; if (T_ % 9 < 5.5) { ladle.x = x; ladle.y = y; ladle.on = 1; stirAt(x, y, vx, vy, dt); Liq.push(x / PR, y / PR, .13, -.05); Liq.push((x + vx * .12) / PR, (y + vy * .12) / PR, .09, .05); Liq.swv += .00005; } else ladle.on = 0; G.boil = .32; G.Tw = 99; G.stirE = 0; }
      else if (s !== 'water') wetStep(dt);
      if (ptr.down && (s === 'simmer' || s === 'roux') && !tray) { const e = surfE(), x = (ptr.x - e.x) / e.rx * PR, y = (ptr.y - e.y) / e.ry * PR, vx = ptr.vx / e.rx * PR, vy = ptr.vy / e.ry * PR; if (Math.hypot(x, y) < PR * 1.02) { stirAt(x, y, vx, vy, dt); const n = s === 'simmer' ? skim(x, y) : 0; if (n) { snd('blop', 3); say('あく +' + n, ptr.x, ptr.y - 30, 15, '#fff', .7); } const sp = Math.min(1, Math.hypot(vx, vy) / 40); if (sp > .05) { Liq.push(x / PR, y / PR, .12, -.16 * sp); Liq.push((x + vx * .03) / PR, (y + vy * .03) / PR, .09, .14 * sp); Liq.wind(x / PR, y / PR, vx / PR, vy / PR); Liq.swv = clamp(Liq.swv + (x * vy - y * vx) * dt * .000014, -.03, .03); } } }
      for (const b of G.blocks) { b.x += b.vx * dt; b.y += b.vy * dt; b.vx *= .95; b.vy *= .95; const d = Math.hypot(b.x, b.y); if (d > 8.4) { b.x *= 8.4 / d; b.y *= 8.4 / d; } if (b.age > .3) Liq.dye(b.x / PR, b.y / PR, .24, dt * (.02 + G.stirE * .03)); }
      moveParts(G.parts, dt, 1); for (const a of G.aku) { a.r = Math.min(a.R, a.r + dt * .8); a.x += (a.vx || 0) * dt + a.x * dt * .05; a.y += (a.vy || 0) * dt + a.y * dt * .05; if (a.vx) { a.vx *= .9; a.vy *= .9; } const d = Math.hypot(a.x, a.y); if (d > 8.8) { a.x *= 8.8 / d; a.y *= 8.8 / d; } }
      const th = visc() / 100; accL = Math.min(accL + dt, .05); while (accL >= 1 / 60) { Liq.step(th); accL -= 1 / 60; } Liq.t += dt * (.3 + G.boil); Liq.flow(dt, conc()); stepBubs(dt);
    }
    if (s === 'plate') { if (ptr.down && !topSel) { platePour(dt, ptr.x, ptr.y); pourA = pourTot < PMAX ? 1 : 0; } }
    if (s === 'plate' || s === 'eat') { for (const p of Pl.parts) p.t += dt; if (Pl.act > 0) { const th = visc() / 100; for (let i = 0; i < 4; i++) Pl.step(th); Pl.act -= dt; Pl.paint(plO(), Pl.act <= 0 ? 2 : 1); } }
    ptr.vx *= Math.exp(-dt * 9); ptr.vy *= Math.exp(-dt * 9);
  }
  function jug(g, x, y, on) { const tx = clamp(x, 70, W - 60) + 26, ty = Math.min(y, 210) - 96; if (on) { const X = tx - 34, Y = ty + 8; g.lineCap = 'round'; const end = surfE().y + 14; g.strokeStyle = 'rgba(190,226,240,.75)'; g.lineWidth = 11; g.beginPath(); g.moveTo(X, Y); g.quadraticCurveTo(X - 18, Y + 26, X - 18, end); g.stroke(); g.strokeStyle = 'rgba(255,255,255,.9)'; g.lineWidth = 3; g.beginPath(); g.moveTo(X - 1, Y); g.quadraticCurveTo(X - 21, Y + 28, X - 21, end); g.stroke(); } g.save(); g.translate(tx, ty); g.rotate(on ? -.75 : -.15); g.strokeStyle = 'rgba(225,242,248,.9)'; g.lineWidth = 7; g.beginPath(); g.ellipse(35, 4, 15, 22, 0, -1.5, 1.5); g.stroke(); g.fillStyle = lg(g, -30, 0, 34, 0, 'rgba(235,248,252,.75)', 'rgba(170,205,220,.45)', 'rgba(235,248,252,.8)'); g.beginPath(); g.moveTo(-36, -30); g.lineTo(34, -30); g.lineTo(28, 38); g.quadraticCurveTo(0, 46, -26, 38); g.closePath(); g.fill(); g.strokeStyle = 'rgba(255,255,255,.95)'; g.lineWidth = 2; g.stroke(); g.fillStyle = 'rgba(105,180,215,.6)'; g.beginPath(); g.moveTo(-31, -4); g.lineTo(31, -4 + (on ? -12 : 0)); g.lineTo(27, 36); g.quadraticCurveTo(0, 43, -25, 36); g.closePath(); g.fill(); g.fillStyle = 'rgba(255,255,255,.8)'; for (let i = 0; i < 4; i++) g.fillRect(8, 0 + i * 9, i % 2 ? 8 : 14, 1.6); g.restore(); }
  function knob(g) { const x = W / 2, y = 433, a = -2.2 + G.fire * 4.4; shadow(g, x + 2, y + 7, 27, 21, .9); g.fillStyle = lg(g, x - 19, y - 19, x + 19, y + 19, '#f0ece4', '#a29a8e', '#5f584f'); el(g, x, y, 20, 20); g.fill(); g.fillStyle = lg(g, x - 14, y - 14, x + 14, y + 14, '#5a534d', '#2b2724'); el(g, x, y, 15, 15); g.fill(); g.strokeStyle = '#ffd37a'; g.lineWidth = 3.4; g.lineCap = 'round'; g.beginPath(); g.moveTo(x + Math.sin(a) * 5, y - Math.cos(a) * 5); g.lineTo(x + Math.sin(a) * 12.5, y - Math.cos(a) * 12.5); g.stroke(); for (let i = 0; i < 9; i++) { const b = -2.2 + i / 8 * 4.4, on = i / 8 <= G.fire + .02 && G.fire > .02; g.fillStyle = on ? (i > 6 ? '#ff6a2b' : '#ffb04a') : 'rgba(40,30,25,.45)'; el(g, x + Math.sin(b) * 27, y - Math.cos(b) * 25, 2.4, 2.4); g.fill(); } }
  function rouxTray(g) { const x = W / 2, w = Math.min(W - 16, 380); shadow(g, x, 442, w * .62, 30, .8); g.fillStyle = lg(g, 0, 396, 0, 456, '#fffdf6', '#d9cdb8'); rr(g, x - w / 2, 396, w, 58, 13); g.fill(); g.strokeStyle = 'rgba(120,80,40,.35)'; g.lineWidth = 1.5; g.stroke(); const n = 12 - G.rouxIn, c = 6, d = Math.min(38, (w - 104) / c); for (let i = 0; i < n; i++) rouxBlock(g, x - w / 2 + 26 + (i % c) * d, 411 + ((i / c) | 0) * 22, 13, 0, 0); txt(g, 'ルウ', x + w / 2 - 38, 414, 16, '#7a3c13'); txt(g, 'なべへ ↑', x + w / 2 - 40, 436, 12.5, '#a33d05'); }
  function draw(dt) {
    const g = cx2; g.setTransform(S * dpr, 0, 0, S * dpr, 0, 0); T += dt; const s = G.step;
    if (s === 'cut') cutScene(g, dt);
    else if (s === 'plate') { pre('tbl', table); const p = PLATE(); plateC(g, p.x, p.y, 1); if (Pl.amt > 5 && rnd() < dt * 5) addSteam(p.x + (rnd() - .5) * 160, p.y - 10, .13, 28); if (ptr.down && !topSel && pourTot < PMAX) { const cl = css(curryC()); g.strokeStyle = cl; g.lineWidth = 10 + Math.sin(T * 20) * 1.5; g.lineCap = 'round'; g.beginPath(); g.moveTo(ptr.x - 14, ptr.y - 44); g.quadraticCurveTo(ptr.x - 6, ptr.y - 26, ptr.x, ptr.y); g.stroke(); g.strokeStyle = 'rgba(255,235,195,.6)'; g.lineWidth = 2.4; g.beginPath(); g.moveTo(ptr.x - 16, ptr.y - 42); g.quadraticCurveTo(ptr.x - 9, ptr.y - 26, ptr.x - 3, ptr.y - 2); g.stroke(); ladleD(g, ptr.x + 6, ptr.y - 58, 1, cl); } else if (pourTot < 2 && !RM) { const k = (T % 1.8) / 1.8; g.strokeStyle = `rgba(217,100,15,${1 - k})`; g.lineWidth = 3; el(g, p.x + 62, p.y + 6, 10 + k * 26, 8 + k * 20); g.stroke(); hand(g, p.x + 62, p.y + 6); } }
    else if (s === 'eat') eatScene(g, dt);
    else {
      potScene(g, dt); drawSteam(g, dt); const e = G.water > 0 ? surfE() : floorE();
      if (s === 'onion' || s === 'fry') { const on = ptr.down; spatula(g, on ? ptr.x : PX() + 96, on ? ptr.y : 176); if (!on && G.tm < 2 && s === 'onion') { const a = T * 3; g.strokeStyle = 'rgba(255,255,255,.85)'; g.lineWidth = 3; g.setLineDash([7, 7]); el(g, PX(), 206, 62, 40); g.stroke(); g.setLineDash([]); hand(g, PX() + Math.cos(a) * 62, 206 + Math.sin(a) * 40); } }
      if (s === 'home' && ladle.on) ladleD(g, e.x + ladle.x / PR * e.rx, e.y + ladle.y / PR * e.ry, .6, css(curryC()));
      if ((s === 'simmer' || s === 'roux') && ptr.down && !tray && ptr.mv > 6) ladleD(g, ptr.x, ptr.y - 4, clamp(conc() * 9, .3, 1), G.roux > 3 ? css(curryC()) : '#d9b36c');
      if (s === 'water') { const on = ptr.down && G.water < K.WATER_MAX; jug(g, on ? ptr.x + 14 : W / 2 + 40, on ? ptr.y : 170, on); if (!on && G.water < 10) hand(g, PX() - 10, 210); }
      if (s === 'roux') { rouxTray(g); if (tray) { shadow(g, ptr.x + 4, ptr.y + 26, 34, 18, .7); rouxBlock(g, ptr.x, ptr.y - 8, 21, 0, 0); } else if (!G.rouxIn && G.fire < .02 && !RM) { const k = (T % 2) / 1.4; if (k < 1) hand(g, W / 2 - 90, lerp(424, 220, sm(0, 1, k))); } } else layer(g, 'knob', Math.round(G.fire * 40), W / 2 - 32, 402, 64, 58, knob);
      pokeD(g, dt); drawFx(g, dt); return;
    }
    drawSteam(g, dt); drawFx(g, dt);
  }
  let lt = 0, uiT = 0, raf = 0;
  function frame(ts) { raf = 0; if (!vis || document.hidden) return; const dt = lt ? Math.min(.05, (ts - lt) / 1000) : 1 / 60; lt = ts; pace(dt); update(dt); draw(dt); audioLoop(); uiT += dt; if (uiT > .2) { uiT = 0; ui(); } kick(); }
  function kick() { if (!raf) raf = requestAnimationFrame(frame); }
  if ('IntersectionObserver' in window) new IntersectionObserver(l => { vis = l[l.length - 1].isIntersecting; if (vis) { lt = 0; kick(); } else audioLoop(); }).observe(cv);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) { lt = 0; kick(); } });

  // ================= 実験 =================
  const lc = $('ctLab'), lx = lc.getContext('2d'); let LB = null, lrun = false, lraf = 0, llt = 0;
  // 一辺 L の角切りを、直径 L の球とみなす
  function labCalc(s, Tw) { const o = [1, 2, 3].map(m => ({ L: s * m, h: newHeat(s * m / 2, 18), kt: 0, t75: null, ts: null, pts: [], sn: [] })); const dt = .05, END = 60; for (let i = 0; i * dt <= 400; i++) { const t = i * dt; let done = true; o.forEach(p => { const c = p.h.T[0]; if (i % 4 === 0 && t <= END) { p.pts.push(c); p.sn.push(Float32Array.from(p.h.T)); } if (p.t75 === null && c >= 75) p.t75 = t; if (p.ts === null && p.kt >= ktOpt('potato')) p.ts = t; if (p.t75 === null || p.ts === null) done = false; heat(p.h, Tw, dt); p.kt += kSoft('potato', c) * dt; }); if (done && t > END) break; } return { o, Tw, s, t: 0, END }; }
  const mn = v => v === null ? '—' : v.toFixed(1) + '分';
  function labUi() { $('lSv').textContent = (+$('lS').value).toFixed(1) + ' cm'; $('lTv').textContent = (+$('lT').value).toFixed(1) + ' ℃'; const o = LB.o; $('lTb').innerHTML = o.map((p, i) => `<tr><td>${p.L.toFixed(1)} cm<br>（${i + 1}倍）</td><td>${mn(p.t75)}</td><td>${p.t75 && o[0].t75 ? (p.t75 / o[0].t75).toFixed(1) + '倍' : '—'}</td><td>${p.ts === null ? '400分でも まだ' : mn(p.ts)}</td></tr>`).join(''); $('lMsg').innerHTML = LB.Tw < 75 ? '<b>お湯が75℃より低いと、中心は いつまでも75℃になりません。</b>安全のめやす（75℃で1分以上）にも とどきません。' : LB.Tw < 90 ? '<b>お湯がぬるいと、熱は伝わっても、なかなかやわらかくなりません。</b>野菜がやわらかくなるのは、おもに80℃以上だからです。' : '<b>大きさが2倍で、熱がとどく時間は およそ4倍。3倍で およそ9倍。</b>大きさをそろえて切ると、同じころに火が通ります。'; }
  function labDraw() { const w = lc.clientWidth || 343, h = lc.clientHeight || 457, d = Math.min(2, devicePixelRatio || 1); if (lc.width !== Math.round(w * d)) { lc.width = Math.round(w * d); lc.height = Math.round(h * d); } const g = lx; g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, w, h); const wide = w > 600, pw = wide ? w * .5 : w, ph = wide ? h : h * .5, L = LB, k = Math.min(20, pw / (L.s * 6 + 3.4), ph * .56 / (L.s * 3));
    g.fillStyle = lg(g, 0, 0, 0, ph, '#cfe8ee', '#9fcfdc'); g.fillRect(0, 0, pw, ph); if (lrun && L.Tw > 95) { const r = mulb((T_l * 9) | 0); for (let i = 0; i < 26; i++) { g.fillStyle = 'rgba(255,255,255,.55)'; el(g, r() * pw, r() * ph, 1 + r() * 4, 1 + r() * 4); g.fill(); } }
    txt(g, `お湯 ${L.Tw.toFixed(1)}℃`, 12, 17, 13, '#1d5566', 'left'); txt(g, `${L.t.toFixed(1)} 分`, pw - 12, 18, 18, '#8f3f08', 'right'); let x = pw / 2 - (L.s * 6 * k + 28) / 2; const sn = Math.min(L.o[0].sn.length - 1, Math.round(L.t / .2));
    L.o.forEach((p, i) => { const R = p.L / 2 * k, X = x + R, Y = ph * .43; x += R * 2 + 14; shadow(g, X + 3, Y + R * .35 + 5, R * 1.25, R * 1.15, .6); const T0 = p.sn[sn], n = T0.length - 1, q = g.createRadialGradient(X, Y, 0, X, Y, R); for (let j = 0; j <= n; j++) q.addColorStop(j / n, css(ramp(TCOL, T0[j]))); g.fillStyle = '#c9a04e'; el(g, X, Y, R + 2.5, R + 2.5); g.fill(); g.fillStyle = q; el(g, X, Y, R, R); g.fill(); g.fillStyle = 'rgba(255,255,255,.28)'; el(g, X - R * .3, Y - R * .45, R * .35, R * .16, -.5); g.fill(); txt(g, Math.round(T0[0]) + '℃', X, Y, clamp(R * .62, 12, 20), '#fff', 'center', 'rgba(50,20,0,.75)'); txt(g, `${p.L.toFixed(1)}cm`, X, ph * .43 + L.s * 1.5 * k + 22, 13, '#1d4452'); const st = p.ts !== null && L.t >= p.ts ? 'ほくほく！' : p.t75 !== null && L.t >= p.t75 ? '75℃ OK' : ''; if (st) txt(g, st, X, ph * .43 - L.s * 1.5 * k - 13 + (i === 0 ? 0 : 0), 12, '#a33d05'); });
    const lgx = 14, lgy = ph - 15, lw = Math.min(pw - 28, 320), q = g.createLinearGradient(lgx, 0, lgx + lw, 0); TCOL.forEach(c => q.addColorStop((c[0] - 20) / 80, css(c[1]))); g.fillStyle = q; rr(g, lgx, lgy, lw, 7, 3.5); g.fill(); [20, 60, 75, 100].forEach(v => txt(g, v + '℃', clamp(lgx + (v - 20) / 80 * lw, lgx + 11, lgx + lw - 13), lgy - 8, 10.5, '#1d4452'));
    const gx = (wide ? pw : 0) + 38, gy = (wide ? 0 : ph) + 26, gw = w - gx - 14, gh = (wide ? h : h - ph) - 58, tx = v => gx + v / L.END * gw, ty = v => gy + gh * (1 - (v - 15) / 90); g.strokeStyle = '#e6d8bf'; g.lineWidth = 1; for (const v of [20, 40, 60, 80, 100]) { g.beginPath(); g.moveTo(gx, ty(v)); g.lineTo(gx + gw, ty(v)); g.stroke(); txt(g, v, gx - 6, ty(v), 11, '#7a6248', 'right'); } for (let v = 0; v <= 60; v += 15) txt(g, v + '分', tx(v), gy + gh + 13, 11, '#7a6248'); txt(g, '中心の温度（℃）', gx - 28, gy - 14, 12, '#5b3d22', 'left'); g.setLineDash([5, 4]); g.strokeStyle = '#d9480f'; g.beginPath(); g.moveTo(gx, ty(75)); g.lineTo(gx + gw, ty(75)); g.stroke(); g.setLineDash([]); txt(g, '75℃', gx + gw - 2, ty(75) + 9, 11, '#d9480f', 'right');
    const C = ['#2b8a9a', '#c98a14', '#8a3f16']; L.o.forEach((p, i) => { g.strokeStyle = C[i]; g.lineWidth = 3; g.lineJoin = 'round'; g.beginPath(); for (let j = 0; j <= sn; j++) { const X = tx(j * .2), Y = ty(p.pts[j]); j ? g.lineTo(X, Y) : g.moveTo(X, Y); } g.stroke(); g.fillStyle = C[i]; el(g, tx(sn * .2), ty(p.pts[sn]), 4.5, 4.5); g.fill(); txt(g, `● ${p.L.toFixed(1)}cm`, gx + gw - 4 - (2 - i) * 62, gy - 14, 11, C[i], 'right'); }); }
  let T_l = 0; function labLoop(ts) { lraf = 0; if (!lrun) return; const dt = llt ? Math.min(.05, (ts - llt) / 1000) : 0; llt = ts; T_l += dt; LB.t = Math.min(LB.END, LB.t + dt * (LB.t < 12 ? 2.4 : 5)); if (LB.t >= LB.END) { lrun = false; $('lGo').textContent = '▶ もう一度 お湯に入れる'; } labDraw(); if (lrun) lraf = requestAnimationFrame(labLoop); }
  function labNew() { LB = labCalc(+$('lS').value, +$('lT').value); lrun = false; $('lGo').textContent = '▶ お湯に入れる'; labUi(); labDraw(); }
  $('lS').addEventListener('input', labNew); $('lT').addEventListener('input', labNew);
  $('lGo').addEventListener('click', () => { if (lrun) { lrun = false; $('lGo').textContent = '▶ つづける'; return; } if (LB.t >= LB.END) LB.t = 0; lrun = true; llt = 0; $('lGo').textContent = '⏸ 止める'; if (!lraf) lraf = requestAnimationFrame(labLoop); });

  // ---------- シェア ----------
  const shareText = () => last ? `わたしのカレー「${$('ctName').value || 'わたしのカレー'}」${last.free ? 'おいしさ ' + last.sc + '点' : WHO[G.who].n + 'の まんぞく ' + last.sc + '点 ' + '★'.repeat(last.j.star)}（${wd(1, last.t.sweet)}・${wd(2, last.t.thick)}）｜カレーを作るだけのゲーム` : '切って、いためて、煮て、もりつけるだけ。カレーを作るだけのゲーム';
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { const b = $('copyBtn'), o = '結果をコピー'; try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); b.textContent = 'コピーしました'; } catch (e) { b.textContent = 'コピーできませんでした'; } setTimeout(() => b.textContent = o, 1600); });
  let rz = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { size(); labDraw(); kick(); }, 120); });

  // ---------- 自動プレイ（テスト用）：腕前 o で最後まで計算だけ進める ----------
  function autoPlay(o) {
    if (o.blind) return blindPlay(o); const keep = G, r = rnd; rnd = mulb(o.seed || 1); newGame(o.sel || ['beef', 'potato', 'carrot'], o.mode, o.who); const dt = 1 / 30, W0 = WHO[o.who].t, er = () => (rnd() - .5) * 2 * o.err;
    G.boards.forEach(b => gridLines(b.id, (b.id === 'onion' ? 1.3 : o.cut || 2.8) * (1 + er() * .4)).forEach(l => cutBoard(b, [l[0][0] + er() * .6, l[0][1]], [l[1][0] + er() * .6, l[1][1]])));
    toOnion(); G.fire = clamp(.42 + er() * .25, .2, .9); const wantS = W0[1] * (1 + er() * .35); let n = 0; while (n++ < 3000) { panStep(dt); if (rnd() < (o.stir || .85) * dt * 1.6) { G.on.forEach(p => { p.h = 0; }); G.idle = 0; } if (taste().sweet >= wantS || G.onX > .3) break; }
    toFry(); for (let i = 0; i < 70; i++) { panStep(dt); if (i % 20 === 0) G.on.forEach(p => { p.h = 0; }); } const wat = 700 * (1 + er() * .25); pour(wat); toSimmer(); G.fire = .5; n = 0; const wantF = W0[0] * (1 + er() * .3); while (n++ < 5000) { wetStep(dt); if (G.aku.length && rnd() < dt * 2 * (1 - o.err)) { G.aku.pop(); G.akuTaken++; } const t = taste(); if (t.soft >= Math.min(94, wantF - 6) && !unsafe().length) break; }
    if (!o.noStop) G.fire = 0; for (let i = 0; i < 90 && !o.noStop; i++) wetStep(dt); const tp = 95 + W0[4] * 1.7, bl = clamp(Math.round((G.water + 25) / tp * (1 + er() * .3)), 1, 12); for (let i = 0; i < bl; i++) addRoux(0, 0); n = 0; while ((G.blocks.length || G.lump > .5) && n++ < 900) { G.stirE = 6; G.idle = 0; wetStep(dt); } G.fire = .25; const wantT = W0[2]; n = 0; while (n++ < 700) { G.stirE = 2; G.idle = rnd() < .5 ? 0 : 1; wetStep(dt); if (visc() >= wantT * (1 + er() * .3) || G.gel > .97) break; }
    const t = taste(), j = judge(t, o.mode, o.who), out = { score: j.score, star: j.star, v: [t.soft, t.sweet, t.thick, t.burn, t.wat].map(Math.round), d: j.d.map(Math.round), bl, min: Math.round(G.tm), unsafe: unsafe().length }; rnd = r; G = keep; return out;
  }
  function blindPlay(o) { const keep = G, r = rnd; rnd = mulb(o.seed || 1); newGame(['beef', 'potato', 'carrot'], o.mode, o.who); const d = 1 / 30, R = (a, b) => lerp(a, b, rnd()); G.boards.forEach(b => { for (let i = 0, n = R(2, 7) | 0; i < n; i++) { const v = rnd() < .6, p = R(-4, 4); cutBoard(b, v ? [p, -8] : [-9, p * .7], v ? [p + R(-1, 1), 8] : [9, p * .7 + R(-1, 1)]); } }); toOnion(); G.fire = R(.3, .7); for (let i = 0, n = R(10, 40) * 30; i < n; i++) { panStep(d); if (rnd() < d * 1.2) G.on.forEach(p => { p.h = 0; }); } toFry(); for (let i = 0; i < 90; i++) panStep(d); pour(R(450, 1000)); toSimmer(); G.fire = R(.35, .8); for (let i = 0, n = R(12, 45) * 30; i < n || unsafe().length; i++) wetStep(d); if (rnd() < .6) G.fire = 0; for (let i = 0; i < 80; i++) wetStep(d); for (let i = 0, n = R(3, 8) | 0; i < n; i++) addRoux(0, 0); for (let i = 0, n = R(8, 25) * 30; i < n; i++) { G.stirE = 4; G.idle = rnd() * 2; wetStep(d); } const t = taste(), j = judge(t, o.mode, o.who); rnd = r; G = keep; return { score: j.score, star: j.star, v: [t.soft, t.sweet, t.thick, t.burn, t.wat].map(Math.round) }; }
  window.__t = {
    K, SRC, cook: (L, Tw) => { const h = newHeat(L / 2, 24); let t = 0, kt = 0, a = null; const dt = .01; while (t < 600) { if (a === null && h.T[0] >= 75) a = t; if (kt >= ktOpt('potato')) return { t75: +a.toFixed(2), soft: +t.toFixed(2) }; heat(h, Tw || K.BOIL, dt); kt += kSoft('potato', h.T[0]) * dt; t += dt; } return { t75: a, soft: null }; },
    auto: (n, o) => { let w = 0, s = 0, s3 = 0, ex = null; for (let i = 0; i < n; i++) { const r = autoPlay(Object.assign({}, o, { seed: i * 13 + 5, who: o.who === undefined ? i % 3 : o.who })); s += r.score; if (r.star) w++; if (r.star === 3) s3++; ex = ex || r; } return { pass: Math.round(w / n * 100), three: Math.round(s3 / n * 100), avg: Math.round(s / n), ex }; },
    get s() { return { step: G.step, pieces: G.parts.length, onB: +G.onB.toFixed(2), onX: +G.onX.toFixed(2), panT: Math.round(G.panT), Tw: +G.Tw.toFixed(1), water: Math.round(G.water), roux: +G.roux.toFixed(1), lump: +G.lump.toFixed(1), gel: +G.gel.toFixed(2), visc: +visc().toFixed(1), scorch: +G.scorch.toFixed(2), boil: +G.boil.toFixed(2), aku: [G.akuMade, G.akuTaken], unsafe: unsafe().length, taste: G.parts.length ? taste() : null, last: last && last.sc, tm: +G.tm.toFixed(1), book: book.length }; },
    demo: (l, w, o, wh) => { goHome(); sel = l; mode = 0; who = wh || 0; start(); return __t.to(w, o).step; },
    to: (w, o) => { o = o || {}; const S = ST0.indexOf(w); if (G.step === 'home') start(); const d = 1 / 30; while (ST0.indexOf(G.step) < S) { const s = G.step; if (s === 'cut') { G.boards.forEach(b => gridLines(b.id, b.id === 'onion' ? 1 : o.cut || 2.8, b.id === 'onion' ? 3.5 : 0).forEach(l => cutBoard(b, l[0], l[1]))); G.bi = G.boards.length; toOnion(); setStep('onion'); } else if (s === 'onion') { let n = 0; while (G.onB < (o.b === undefined ? .8 : o.b) && n++ < 2500) { panStep(d); if (n % 9 === 0) G.on.forEach(p => { p.h = 0; }); } toFry(); setStep('fry'); } else if (s === 'fry') { for (let i = 0; i < 80; i++) { panStep(d); G.on.forEach(p => { p.h = 0; }); moveParts(G.parts, d, 0); } setStep('water'); } else if (s === 'water') { pour(o.w || 700); toSimmer(); setFire(.55); setStep('simmer'); } else if (s === 'simmer') { let n = 0; while (n++ < 3000 && !(taste().soft > (o.soft || 50) && !unsafe().length)) { wetStep(d); if (n % 3 === 0) moveParts(G.parts, d, 1); } G.aku = []; setFire(0); for (n = 0; n < 90; n++) wetStep(d); setStep('roux'); } else if (s === 'roux') { for (let i = 0; i < (o.r || 5); i++) addRoux((i - 2) * 2, 1); let n = 0; while (n++ < 900 && (G.blocks.length || visc() < (o.t || 45))) { G.stirE = 6; G.idle = 0; if (!G.blocks.length) G.fire = .25; wetStep(d); } G.fire = .2; Liq.q.fill(conc()); if (w === 'roux2') break; if (!toPlate()) break; } else if (s === 'plate') { for (let i = 0; i < 260; i++) platePour(d, PLATE().x + 25 + 62 * Math.sin(i * .06), PLATE().y + 45 * Math.cos(i * .045)); for (let i = 0; i < 400; i++) Pl.step(visc() / 100); Pl.parts.forEach(p => { p.t = 1; }); finish(); } } ui(); draw(1 / 60); return __t.s; },
    adv: t => { for (let i = 0; i < t * 60; i++) update(1 / 60); if (G.step === 'onion') G.on.forEach(o => { o.h *= .6; }); ui(); return 1; },
    prof: () => { const o = {}, m = (k, f) => { const t = performance.now(); for (let i = 0; i < 20; i++) f(); o[k] = +((performance.now() - t) / 20).toFixed(2); }; m('liq', () => Liq.step(.5)); m('flow', () => Liq.flow(1 / 60, .1)); m('paint', () => Liq.paint({ ob: .5, tom: 0, th: .5, sc: 0, oil: .5, gl: 1, clear: .2 })); m('update', () => update(1 / 60)); m('draw', () => draw(1 / 60)); return o; },
    area: () => { const bd = G.boards[G.bi]; return bd ? +bd.ps.reduce((a, p) => a + area(p.pts), 0).toFixed(3) : null; }, go: start, home: goHome, set: o => Object.assign(G, o), mode: (m, w) => { mode = m; who = w || 0; trayUi(); }, sel: l => { sel = l; trayUi(); }, card: () => card(540, 675, true).toDataURL('image/jpeg', .8).length, cost: () => { const t = performance.now(); for (let i = 0; i < 60; i++) { update(1 / 60); draw(1 / 60); } return +((performance.now() - t) / 60).toFixed(2); }, showCard: () => { const c = card(1080, 1350, true); c.id = 'cardX'; c.style.width = '340px'; document.body.prepend(c); return c.width; },
  };
  size(); labNew(); bookUi(); ready = true; goHome(); kick();
})();
//END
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
    ing = dict(ING); ing["onion"] = ONION
    js = JS
    for k, v in (("__K__", K), ("__SRC__", SRC), ("__ING__", ing), ("__WHO__", WHO)):
        js = js.replace(k, json.dumps(v, ensure_ascii=False))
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
    <p class="ct-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead">{esc(LEAD)}</p>
  </div>
{BODY}
  <article class="article">
    <p class="ct-note">{esc(NOTE)}</p>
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
    print("wrote", out, {k: tuple(round(x, 2) for x in v) for k, v in TB.items()})
