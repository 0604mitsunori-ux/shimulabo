# -*- coding: utf-8 -*-
"""もしも火事が無くなったら？シミュレーター（2026-12-17・リクエスト「火事が無くなったらどうなる？」）
   sims/kaji-nakunattara/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_kaji_nakunattara.py
   町の Canvas で「いまの1年」と「火事が無い1年」を早送りでくらべる。出火の点・消防車・救急車。
   火災の数字＝消防庁「令和7年（1〜12月）における火災の状況（確定値）」、出動の数字＝令和7年版 消防白書（令和6年中）。
   町の人口・早送りの速さ・点の単位・絵は、このページで決めた設定（めやす）。
   数字はこのファイルの SRC / K から計算して、本文と JS の両方に入れる。既存の sims/kaji-moehirogari（家の中の火と煙・にげ方）とは中身を分けている。"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "kaji-nakunattara"
NAME = "もしも火事が無くなったら？シミュレーター"
CAT = "ふしぎ・現象"
REQ = "火事が無くなったらどうなる？"
TITLE = "もしも火事が無くなったら？シミュレーター｜1年で助かる命・消防の仕事・保険・自然の火を数字で見る｜シミュラボ"
DESC = ("もしも日本から火事が無くなったら、1年で何が変わる？ 町のアニメで「いまの1年」と「火事が無い1年」を早送りでくらべます。"
        "助かる命・けが・焼けずにすむ建物と損害額、消防の出動のうち火災と救急の割合、火災保険や防火の決まり、自然の中の火の役目まで、"
        "消防庁の統計と消防白書などの出典つきで、やさしく解説します。")
OG_T = "もしも火事が\n無くなったら？"
OG_D = "町の1年を早送りして、「いま」と「火事が無い1年」をくらべる。助かる命、消防の仕事、保険、自然の火。消防庁の数字で見てみよう。"
H1 = "もしも火事が<br>無くなったら？"
LEAD = ("答えから言うと、日本では1年に40,887件の火事が無くなり、1,436人の命と、1,152億5,287万円ぶんの家や物が守られます（令和7年の数字）。"
        "でも、消防署はひまになりません。出動のほとんどは、もともと救急だからです。下の町で、1年を早送りしてくらべてみましょう。")
NOTE = ("火事の数字は、総務省消防庁の「令和7年（1〜12月）における火災の状況（確定値）」、出動の数字は「令和7年版 消防白書」（令和6年中）のものです。"
        "町の人口・早送りの速さ・絵は、このページで決めた設定（めやす）です。本当の町は、場所や年によって変わります（くわしくは下の解説と参考資料）。")

# ---------- 出どころのある数字（REFS を見て確かめたもの） ----------
SRC = dict(
    # 消防庁「令和7年（1〜12月）における火災の状況（確定値）」令和8年12月8日
    FIRE=40887, F_BLD=22407, F_FOREST=1053, F_CAR=3712, F_SHIP=78, F_AIR=5, F_OTHER=13632, F_HOUSE=12436,
    DEAD=1436, DEAD_SUI=184, DEAD_EX=1252, INJ=6047,
    BLD=31659, HH=19957, FLOOR=1019708, FOREST_A=543219, DMG_MAN=11525287,   # 損害額は万円
    PER_DAY=112, PER_MIN=13, DEAD_DAY=3.9, INJ_DAY=16.6, BLD_DAY=86.7, DMG_DAY_MAN=31576.1, DMG_PER_MAN=281.9,
    FIRE_PREV=37141, FOREST_PREV_A=107346,
    POP=124330690, RATE=3.29, DRATE=1.15,          # 住民基本台帳（令和7年1月1日）・人口1万人あたりの出火件数・人口10万人あたりの死者数
    MONTH=[4088, 4617, 4314, 3396, 2676, 2658, 3577, 3523, 2648, 2795, 2969, 3626],
    CAUSE=[("たばこ", 3499, 8.6), ("たき火", 3312, 8.1), ("電気機器", 3276, 8.0), ("こんろ", 2871, 7.0), ("放火", 2422, 5.9),
           ("火入れ", 2160, 5.3), ("電灯・電話などの配線", 1830, 4.5), ("配線器具（コンセントなど）", 1806, 4.4), ("放火の疑い", 1666, 4.1), ("ストーブ", 1049, 2.6)],
    PLAY=496,                                       # 火あそびが原因の火災
    FOREST_CAUSE=[("たき火", 346, 32.9), ("火入れ", 181, 17.2)],
    # 令和7年版 消防白書 第2-3-1表 消防職団員の出動及び出向状況（令和6年中）［名前, 回数, 延べ人数, 火事そのものの仕事か］
    ACT=[("救急", 7710697, 23656036, 0), ("その他", 1024525, 4577583, 0), ("演習・訓練", 679951, 5372398, 0), ("予防査察（建物の点検）", 676154, 1677335, 0),
         ("警防調査（道や水利の下調べ）", 459318, 1568957, 0), ("広報・指導", 403559, 1781545, 0), ("特別警戒", 145836, 1447332, 0), ("救助", 121826, 1681233, 0),
         ("火災", 73709, 1535252, 1), ("誤報など", 64792, 672481, 0), ("火災の原因調査", 40446, 174924, 1), ("風水害などの災害", 8987, 117003, 0), ("捜索", 3776, 67408, 0)],
    ACT_N=11413576, ACT_P=44329487,
    AMB=7718380, AMB_SEC=4.1, AMB_DAY=21088, AMB_KYUBYO=67.3,     # 救急自動車による救急出動（令和6年中）
    RESCUE=72017, RESCUE_FIRE=3783, RESCUE_FIRE_PCT=5.3, RESCUE_BLD_PCT=51.6, RESCUE_CAR_PCT=18.3,
    PINE_C=45, PINE_F=113, PINE_SHARE=80,           # アメリカ国立公園局（イエローストーン）
    ASO_W1=6, ASO_W2=10,                            # 阿蘇の輪地切りの幅 m（環境省）
)
# ---------- このページで決めた設定（めやす） ----------
K = dict(
    POPS=[10000, 100000, 1000000],   # 設定：町の人口のえらび方
    POP0="100000",                   # 設定：はじめの町
    YEARSEC=[30, 60, 120],           # 設定：1年を何秒で早送りするか
    YEARSEC0=60,
    DOT_UNIT=100,                    # 設定：「日本ぜんたい」のとき、点1つが表す件数
    GLOW_SEC=1.7,                    # 設定：出火の点が灯っている長さ（秒）
    SCORCH_DAYS=75,                  # 設定：焼けたあとの印が消えるまでの日数（絵）
    AMB_SHOW=[1, 3, 6, 6],           # 設定：絵の中を走らせる救急車の台数（1万・10万・100万・日本ぜんたい）
    COLS=7, ROWS=4,                  # 設定：町のます目（絵）
)
MLEN = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]   # 令和7年（2025年）はうるう年ではない

assert sum(SRC["MONTH"]) == SRC["FIRE"]
assert SRC["F_BLD"] + SRC["F_FOREST"] + SRC["F_CAR"] + SRC["F_SHIP"] + SRC["F_AIR"] + SRC["F_OTHER"] == SRC["FIRE"]
assert sum(a[1] for a in SRC["ACT"]) == SRC["ACT_N"] and sum(a[2] for a in SRC["ACT"]) == SRC["ACT_P"]
assert SRC["DEAD"] - SRC["DEAD_SUI"] == SRC["DEAD_EX"]


def c(n): return f"{n:,}"
def man(v):
    """万円 → 「1,152億5,287万円」"""
    v = int(round(v)); o, m = divmod(v, 10000)
    return (f"{o:,}億" if o else "") + (f"{m:,}万円" if m or not o else "円")


def town(pop):
    f = pop / SRC["POP"]
    return dict(fire=SRC["FIRE"] * f, dead=SRC["DEAD"] * f, inj=SRC["INJ"] * f, bld=SRC["BLD"] * f, dmg=SRC["DMG_MAN"] * f, amb=SRC["AMB"] * f)


ACT_FIRE_N = sum(a[1] for a in SRC["ACT"] if a[3])
ACT_FIRE_P = sum(a[2] for a in SRC["ACT"] if a[3])
PCT = lambda a, b: f"{a / b * 100:.1f}"
T10 = town(100000)
FOREST_HA = SRC["FOREST_A"] / 100
FOREST_X = SRC["FOREST_A"] / SRC["FOREST_PREV_A"]
WINTER_SPRING = sum(SRC["MONTH"][i] for i in (11, 0, 1, 2, 3)) / SRC["FIRE"] * 100
YEARS_1MAN = 1 / town(10000)["dead"]


def town_table():
    rows = ""
    for p, nm in ((10000, "1万人の町"), (100000, "10万人の町"), (1000000, "100万人の町")):
        t = town(p)
        rows += (f"<tr><td>{nm}</td><td>約{t['fire']:.1f}件</td><td>約{t['dead']:.2f}人</td><td>約{t['inj']:.1f}人</td>"
                 f"<td>約{t['bld']:.1f}棟</td><td>約{man(t['dmg'])}</td><td>約{c(round(t['amb']))}回</td></tr>")
    rows += (f"<tr><td>日本ぜんたい</td><td>{c(SRC['FIRE'])}件</td><td>{c(SRC['DEAD'])}人</td><td>{c(SRC['INJ'])}人</td>"
             f"<td>{c(SRC['BLD'])}棟</td><td>{man(SRC['DMG_MAN'])}</td><td>{c(SRC['AMB'])}回</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>町の大きさ</th><th>出火</th><th>火事で亡くなる人</th><th>けがをする人</th><th>焼ける建物</th><th>損害額</th><th>救急車の出動（火事が無くても同じ）</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def bars(items, total, color):
    mx = max(v for _, v, _ in items)
    out = ""
    for i, (nm, v, p) in enumerate(items):
        out += (f'<div class="kn-bar"><span class="n">{i + 1}</span><span class="l">{nm}</span>'
                f'<span class="b"><i style="width:{v / mx * 100:.1f}%;background:{color}"></i></span><span class="v">{c(v)}件<small>{p}%</small></span></div>')
    return f'<div class="kn-bars">{out}</div>'


def act_table():
    rows = ""
    for nm, n, p, fr in SRC["ACT"]:
        rows += f"<tr><td>{nm}{'（火事そのものの仕事）' if fr else ''}</td><td>{c(n)}回</td><td>{PCT(n, SRC['ACT_N'])}%</td><td>{c(p)}人</td><td>{PCT(p, SRC['ACT_P'])}%</td></tr>"
    rows += f"<tr><td><b>合計</b></td><td><b>{c(SRC['ACT_N'])}回</b></td><td>100%</td><td><b>{c(SRC['ACT_P'])}人</b></td><td>100%</td></tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>仕事</th><th>回数</th><th>割合</th><th>のべ人数</th><th>割合</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def const_table():
    rows = [
        ("1年の出火件数", f"{c(SRC['FIRE'])}件（建物 {c(SRC['F_BLD'])}・林野 {c(SRC['F_FOREST'])}・車両 {c(SRC['F_CAR'])}・船 {SRC['F_SHIP']}・航空機 {SRC['F_AIR']}・その他 {c(SRC['F_OTHER'])}）", "消防庁 令和7年の確定値"),
        ("火事で亡くなった人・けがをした人", f"{c(SRC['DEAD'])}人（うち放火自殺者等 {SRC['DEAD_SUI']}人）・{c(SRC['INJ'])}人", "同上"),
        ("焼けた建物・り災した世帯", f"{c(SRC['BLD'])}棟・{c(SRC['HH'])}世帯", "同上"),
        ("建物の焼けた床面積・林野の焼けた面積", f"{c(SRC['FLOOR'])}m²・{c(SRC['FOREST_A'])}アール", "同上"),
        ("損害額", man(SRC["DMG_MAN"]), "同上"),
        ("月ごとの出火件数（1月〜12月）", "・".join(c(m) for m in SRC["MONTH"]), "同上"),
        ("人口", f"{c(SRC['POP'])}人（住民基本台帳・令和7年1月1日）", "同上（第2表）"),
        ("消防職員・消防団員の出動と出向", f"合計 {c(SRC['ACT_N'])}回・のべ {c(SRC['ACT_P'])}人", "令和7年版 消防白書（令和6年中）"),
        ("救急車の出動", f"{c(SRC['AMB'])}件（約{SRC['AMB_SEC']}秒に1回）", "同上"),
        ("救助活動", f"{c(SRC['RESCUE'])}件（うち火災 {c(SRC['RESCUE_FIRE'])}件）", "同上"),
        ("町の人口のえらび方", "1万人・10万人・100万人", "設定（めやす）"),
        ("町の数字の出し方", "全国の数字 × 町の人口 ÷ 全国の人口", "設定（めやす）"),
        ("1年の早送り", "・".join(str(s) for s in K["YEARSEC"]) + "秒", "設定（めやす）"),
        ("「日本ぜんたい」の点の単位", f"点1つ＝{K['DOT_UNIT']}件", "設定（めやす）"),
        ("出火の点が灯る長さ・焼けたあとの印", f"{K['GLOW_SEC']}秒・{K['SCORCH_DAYS']}日で消える", "設定（絵）"),
        ("絵の中の救急車の台数", "1〜6台（本当の回数は多すぎるので、一部だけ）", "設定（絵）"),
    ]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{d}</td></tr>" for a, b, d in rows)
    return f'<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>数字</th><th>出どころ</th></tr></thead><tbody>{body}</tbody></table></div>'


FAQ = [
    ("火事が無くなったら、1年で何人の命が助かりますか？",
     f"消防庁のまとめでは、令和7年の1年間に火事で亡くなった人は{c(SRC['DEAD'])}人、けがをした人は{c(SRC['INJ'])}人でした。火事が無ければ、この数は0になります。"
     f"なお{c(SRC['DEAD'])}人のうち{SRC['DEAD_SUI']}人は、自分で火をつけた場合など（放火自殺者等）で、消防庁は分けて数えています。それをのぞくと{c(SRC['DEAD_EX'])}人です。"),
    ("火事が無くなったら、消防署はいらなくなりますか？",
     f"いいえ。令和7年版の消防白書によると、消防職員と消防団員の出動・出向（令和6年中、合計{c(SRC['ACT_N'])}回）のうち、火災は{PCT(SRC['ACT'][8][1], SRC['ACT_N'])}%で、救急が{PCT(SRC['ACT'][0][1], SRC['ACT_N'])}%です。"
     "火事が無くなっても、救急、交通事故や水の事故からの救助、台風や地震のときの活動は残ります。"),
    ("火事が無くなったら、火災保険はいらなくなりますか？",
     "そうとは言えません。日本損害保険協会の説明では、火災保険は火災のほか、落雷、風・ひょう・雪の災害、水災、水ぬれ、盗難なども補償します（タイプによります）。"
     "火事が無くなっても、台風や大雨へのそなえは残ります。保険料がいくら変わるかは、確かめられる数字がないので、このページでは計算していません。"),
    ("「火」が無くなるのと、「火事」が無くなるのは、ちがうのですか？",
     "ちがいます。このページの「火事」は、人がのぞんでいないのに燃え広がる火（放火もふくみます）のことです。"
     "料理のこんろ、ストーブ、たき火、花火のように、人が見守りながら使う火は、そのまま残ると考えています。火そのものが無くなると、料理もできず、くらしが大きく変わってしまいます。"),
    ("山火事は、自然にとって必要なのですか？",
     f"場所によります。アメリカのイエローストーン国立公園では、ロッジポールマツという木の松かさの一部は、{SRC['PINE_C']}℃以上の熱でやにがとけないと種を出さない、と国立公園局が説明しています。"
     "いっぽう日本では、林野火災の原因は、たき火や火入れなど、人によるものが大半です（消防白書）。「山火事は必要」と一言では言えません。"),
    ("町の数字は、どうやって計算していますか？",
     f"全国の数字を、人口の割合で町に当てはめています。全国の人口は{c(SRC['POP'])}人（消防庁の資料の数字）なので、10万人の町なら、全国の数字に 100,000÷{c(SRC['POP'])} をかけます。"
     "本当の町は、場所や年で大きく変わるので、めやすとして見てください。"),
    ("火事をへらすために、今日できることは何ですか？",
     "消防庁の「住宅防火 いのちを守る10のポイント」には、4つの習慣があります。寝たばこをしない・させない、ストーブのまわりに燃えやすい物を置かない、こんろを使うときは火のそばをはなれない、コンセントのほこりをそうじして使わないプラグはぬく、の4つです。"
     "住宅用火災警報器が動くかどうかを、おうちの人といっしょに確かめるのも、今日できることです。"),
]
REL = [("kaji-moehirogari", "🚒", "家の火事シミュレーター（火と煙の広がり・にげ方）"), ("forest-fire", "🌲", "森林火災シミュレーター"),
       ("takibi-honoo", "🔥", "たき火と燃える3つの条件"), ("nenshou", "🕯️", "ものの燃え方と空気"),
       ("masatsu-zero", "🧊", "もしも摩擦がなかったら？"), ("chikyu-10bai", "🌏", "地球が10倍の大きさになったら")]

QUIZ = [
    ("問1　令和7年の1年間に、日本で起きた火事は、およそ何件？",
     f"<b>{c(SRC['FIRE'])}件</b>。1日に約{SRC['PER_DAY']}件、約{SRC['PER_MIN']}分に1件のわりあいです（消防庁）。"),
    ("問2　消防職員と消防団員の出動・出向のうち、いちばん多い仕事は？",
     f"<b>救急</b>。回数の{PCT(SRC['ACT'][0][1], SRC['ACT_N'])}%をしめます。火災は{PCT(SRC['ACT'][8][1], SRC['ACT_N'])}%です（令和7年版 消防白書・令和6年中）。"),
    ("問3　出火の原因で、いちばん多いものは？",
     f"<b>たばこ</b>（{c(SRC['CAUSE'][0][1])}件・{SRC['CAUSE'][0][2]}%）。次が、たき火（{c(SRC['CAUSE'][1][1])}件）、電気機器（{c(SRC['CAUSE'][2][1])}件）です。"),
    ("問4　火災保険が補償するのは、火事だけ？",
     "<b>火事だけではない</b>。落雷、風・ひょう・雪の災害、水災、水ぬれ、盗難なども補償するタイプがあります（日本損害保険協会）。"),
    ("問5　阿蘇の草原で、毎年春に行われる「野焼き」は、火事？",
     "<b>火事ではない</b>。人が、まわりに燃え移らないようにじゅんびして、のぞんで行う火です。草原がやぶや林になるのをふせぐ役目があります（環境省）。"),
]

ARTICLE = f"""
<h2>結論：無くなるもの、残るもの</h2>
<ul>
<li><b>無くなるもの</b>：1年に{c(SRC['FIRE'])}件の火事、火事で亡くなる{c(SRC['DEAD'])}人、けがをする{c(SRC['INJ'])}人、焼ける建物{c(SRC['BLD'])}棟、{man(SRC['DMG_MAN'])}の損害（消防庁・令和7年）。</li>
<li><b>残るもの</b>：消防の仕事のほとんど。出動・出向の回数のうち、火災は{PCT(SRC['ACT'][8][1], SRC['ACT_N'])}%で、救急が{PCT(SRC['ACT'][0][1], SRC['ACT_N'])}%です（消防白書・令和6年中）。火災保険も、台風や大雨などへのそなえとして残ります。</li>
<li><b>気をつけたいこと</b>：「火」そのものは無くなりません。また、自然の中には、火が役に立っている場所もあります。</li>
</ul>

<h2>はじめに：「火」と「火事」を分ける</h2>
<p>このページで無くすのは、<b>火事</b>だけです。火そのものは残します。</p>
<ul>
<li><b>火（のぞんで使う火）</b>：料理のこんろ、ストーブ、たき火、花火、草原の野焼きなど。人が見守りながら使います。</li>
<li><b>火事（のぞまない火）</b>：人がのぞんでいないのに燃え広がる火。わざと火をつける放火もふくみます。</li>
</ul>
<p>この2つは、つながっています。消防庁の統計では、出火の原因の上位に「たき火」や「こんろ」が入っています。のぞんで使っていた火が、人の手をはなれたときに、火事になるのです。なお、ここでの分け方は、このページで話を進めるための決まりです。</p>

<h2>① 1年間に守られるもの（消防庁の数字）</h2>
<p>消防庁が令和8年12月8日に発表した「令和7年（1〜12月）における火災の状況（確定値）」によると、令和7年の1年間に全国で起きた火事は<b>{c(SRC['FIRE'])}件</b>でした。1日に約{SRC['PER_DAY']}件、約{SRC['PER_MIN']}分に1件です。火事が無くなると、次のものが守られます。</p>
<ul>
<li><b>命</b>：火事で亡くなった人は<b>{c(SRC['DEAD'])}人</b>（1日に{SRC['DEAD_DAY']}人）。このうち{SRC['DEAD_SUI']}人は、自分で火をつけた場合など（放火自殺者等）で、消防庁は分けて数えています。それをのぞくと{c(SRC['DEAD_EX'])}人です。</li>
<li><b>けが</b>：けがをした人は<b>{c(SRC['INJ'])}人</b>（1日に{SRC['INJ_DAY']}人）。</li>
<li><b>建物</b>：焼けた建物は<b>{c(SRC['BLD'])}棟</b>（1日に{SRC['BLD_DAY']}棟）。り災した世帯は{c(SRC['HH'])}世帯。建物の焼けた床の広さは{c(SRC['FLOOR'])}m²です。</li>
<li><b>お金</b>：損害額は<b>{man(SRC['DMG_MAN'])}</b>。1日に約{man(SRC['DMG_DAY_MAN'])}、火事1件あたり約{SRC['DMG_PER_MAN']}万円です。</li>
<li><b>森や山</b>：林野火災は{c(SRC['F_FOREST'])}件、焼けた面積は{c(SRC['FOREST_A'])}アール（{FOREST_HA:,.0f}ヘクタール）。令和7年は大きな林野火災があり、前の年の約{FOREST_X:.1f}倍でした。</li>
</ul>
<p>人口の割合で町に当てはめると、下の表になります（全国の数字 × 町の人口 ÷ 全国の人口 {c(SRC['POP'])}人）。10万人の町では、火事は1年に約{T10['fire']:.0f}件。いっぽう、救急車の出動は約{c(round(T10['amb']))}回です。1万人の町では、火事で亡くなる人は平均で約{YEARS_1MAN:.1f}年に1人の計算になります。</p>
{town_table()}
<p>表の町の数字は、このページで計算しためやすです。救急車の出動だけは令和6年の数字で、年がちがいます。</p>

<h3>火事は、冬から春に多い</h3>
<p>月ごとの出火件数を見ると、いちばん多いのは2月（{c(SRC['MONTH'][1])}件）、少ないのは9月（{c(SRC['MONTH'][8])}件）です。12月から4月までの5か月で、1年の{WINTER_SPRING:.1f}%をしめます。上のアニメでは、この月ごとの割合を使って、出火の点を灯しています。</p>

<h2>② 消防の仕事はどう変わる？ 火事が無くても、救急は残る</h2>
<p>「火事が無くなったら、消防署はいらなくなる」と思うかもしれません。でも、数字を見ると、そうはなりません。</p>
<p>令和7年版の消防白書によると、令和6年中の消防職員と消防団員の出動・出向は、合計<b>{c(SRC['ACT_N'])}回</b>でした。そのうち火災は{c(SRC['ACT'][8][1])}回（<b>{PCT(SRC['ACT'][8][1], SRC['ACT_N'])}%</b>）、救急は{c(SRC['ACT'][0][1])}回（<b>{PCT(SRC['ACT'][0][1], SRC['ACT_N'])}%</b>）です。火災と火災の原因調査を合わせても、回数の{PCT(ACT_FIRE_N, SRC['ACT_N'])}%です。</p>
<p>ただし、火事は1回に多くの人が出動します。出動した人数（のべ人数）でくらべると、火災は{PCT(SRC['ACT'][8][2], SRC['ACT_P'])}%、火災の原因調査と合わせると{PCT(ACT_FIRE_P, SRC['ACT_P'])}%になります。それでも、救急の{PCT(SRC['ACT'][0][2], SRC['ACT_P'])}%のほうが、ずっと多いのです。</p>
{act_table()}
<p>救急車の出動は、令和6年中に{c(SRC['AMB'])}件。1日に約{c(SRC['AMB_DAY'])}件、約{SRC['AMB_SEC']}秒に1回です。運ばれた人の{SRC['AMB_KYUBYO']}%は、急な病気でした。火事が無くなっても、病気やけがは無くならないので、救急車は走り続けます。</p>
<p>人を助け出す「救助活動」も同じです。令和6年中の{c(SRC['RESCUE'])}件のうち、火災は{c(SRC['RESCUE_FIRE'])}件（{SRC['RESCUE_FIRE_PCT']}%）。多いのは、建物にとじこめられたときなどの「建物等による事故」（{SRC['RESCUE_BLD_PCT']}%）と、交通事故（{SRC['RESCUE_CAR_PCT']}%）です。</p>
<p>表の「予防査察」や「演習・訓練」の中には、火事にそなえる仕事も入っています。火事が無くなれば、これらもへるはずですが、どのくらいへるかを分ける数字は、白書にはありません。そこでこのページでは、火災と火災の原因調査だけを「無くなる仕事」として数えました。</p>

<h2>③ 火災保険や、防火の決まりはどうなる？</h2>
<p>ここは、確かめられた事実だけを書きます。「こうなるはず」という予想は、書きません。</p>
<h3>火災保険は、火事だけの保険ではない</h3>
<p>日本損害保険協会の説明では、火災保険は、火災のほかに、落雷、ガス爆発などの破裂・爆発、風・ひょう・雪の災害を補償します。さらに、水災、物が飛んできてぶつかる事故、水ぬれ、盗難なども補償するタイプ（住宅総合保険）があります。</p>
<p>また、金融庁の会議に出された日本損害保険協会の資料（2021年6月）には、「火災保険の保険金支払いは自然災害を中心に増加傾向にある」と書かれています。2018年度と2019年度は、自然災害による支払いが、2年続けて1兆円をこえました。</p>
<p>つまり、火事が無くなっても、台風や大雨などにそなえる役目は残ります。保険料がいくら下がるかは、確かめられる数字がなかったので、このページでは計算していません。</p>
<h3>もらい火の法律</h3>
<p>日本には「失火ノ責任ニ関スル法律」（明治32年）という短い法律があります。うっかり火事を出してしまった人は、重大な過失（とても大きな不注意）がなければ、民法の損害賠償の決まりが当てはまらない、という内容です。となりの家の火事が燃え移っても、弁償してもらえないことがあるので、自分の家は自分の保険で守ることになります。火事が無くなれば、この心配も無くなります。</p>
<h3>防火の決まり</h3>
<p>消防法の第1条には、この法律の目的が書かれています。火災を予防し、警戒し、鎮圧して、国民の生命・身体・財産を火災から守ること。そして、火災や地震などの災害による被害を軽くすること、災害などでけがや病気になった人を運ぶこと、です。消防組織法の第1条にも、消防の任務として、同じように災害や、けが人・病人の搬送が書かれています。目的は火事だけではないので、火事が無くなっても、消防は必要です。</p>
<p>住宅用火災警報器をつけることも、消防法（第9条の2）で決まっています。消防庁によると、警報器がついている家は、ついていない家にくらべて、住宅火災の死者数と損害額が半分、焼けた床の広さは約6割少なくなっていました。防火の決まりは、「火事が無い世界」に少しずつ近づくための道具だと言えます。もし本当に火事が無くなったら、決まりがどう変わるかは、だれにも分かりません。</p>

<h2>④ 自然の中の火：役に立っている場所もある</h2>
<p>町の火事は無いほうがよいですが、自然の中の火は、少し話がちがいます。言いすぎにならないように、公式の説明を3つならべます。</p>
<ul>
<li><b>火で種を出す木</b>：アメリカの国立公園局によると、イエローストーン国立公園の森の約{SRC['PINE_SHARE']}%は、ロッジポールマツという木です。この木の松かさの一部は、やにで固くとじていて、{SRC['PINE_C']}℃（華氏{SRC['PINE_F']}度）以上の熱でやにがとけるまで、種を出しません。火のあとは、地面の落ち葉がへり、日光がよく当たるので、芽が育ちやすくなります。火があることで、森の木の年れいがばらばらになり、病気や火が広い範囲に広がりにくくなる、とも説明されています。</li>
<li><b>人が続けてきた野焼き</b>：環境省によると、熊本県の阿蘇の草原は、人の手が入らないと数年でやぶや林になってしまいます。毎年春に枯れ草を焼く「野焼き」や、放牧、草刈りを続けることで、千年もの間、草原が保たれてきました。野焼きの前には、まわりの草を幅{SRC['ASO_W1']}〜{SRC['ASO_W2']}mかり取って、燃え移らないようにします。これは「のぞんで使う火」です。</li>
<li><b>ふえすぎる火</b>：同じアメリカの国立公園局は、気候があたたかくなって、ロッジポールマツの森の火事が、より多く、より大きくなっているとも書いています。火が役に立つといっても、多ければよいわけではありません。</li>
</ul>
<p>日本ではどうでしょうか。消防白書には、林野火災の原因は、たき火・火入れ・放火など、人によるものが大半だと書かれています。令和7年の林野火災{c(SRC['F_FOREST'])}件のうち、たき火が{SRC['FOREST_CAUSE'][0][1]}件（{SRC['FOREST_CAUSE'][0][2]}%）、火入れが{SRC['FOREST_CAUSE'][1][1]}件（{SRC['FOREST_CAUSE'][1][2]}%）でした。日本の山火事の多くは、自然に起きた火ではなく、人の火がもとになっています。</p>
<p>まとめると、「山火事がすべて無くなると、こまる生き物がいる場所もある。でも、それは場所によるし、日本の山火事の多くは人の不注意から起きている」となります。自然に必要な火がどのくらいかは、このページでは計算していません。</p>

<h2>火事の原因トップ10（消防庁・令和7年）</h2>
<p>火事を無くすには、原因を知ることが近道です。すべての火事{c(SRC['FIRE'])}件の原因を、多い順にならべます。</p>
{bars(SRC['CAUSE'], SRC['FIRE'], '#ea580c')}
<p>上位には、たばこ、たき火、電気機器、こんろなど、ふだんのくらしで使うものがならびます。「火あそび」が原因の火事も{SRC['PLAY']}件ありました。ライターやマッチは、子どもだけでさわらないようにしましょう。</p>

<h2>火事をへらすために、今日できること</h2>
<p>火事を本当に0にすることは、まだできません。でも、へらすことはできます。消防庁の「住宅防火 いのちを守る10のポイント」には、次の<b>4つの習慣</b>があります。</p>
<ol>
<li>寝たばこは、絶対にしない、させない。</li>
<li>ストーブのまわりに、燃えやすい物を置かない。</li>
<li>こんろを使うときは、火のそばをはなれない。</li>
<li>コンセントはほこりをそうじし、使わないプラグはぬく。</li>
</ol>
<p>子どもにできることもあります。</p>
<ul>
<li>ライターやマッチで遊ばない。見つけたら、大人にわたす。</li>
<li>おうちの人といっしょに、住宅用火災警報器のボタン（またはひも）で、音が鳴るかを確かめる。警報器は10年をめやすに取りかえます。</li>
<li>ストーブの近くに、洗たく物やおもちゃが置かれていないかを見る。</li>
</ul>
<p>もし火事になってしまったときの、火と煙の広がり方や、にげ方は、<a href="../kaji-moehirogari/">家の火事シミュレーター</a>でくわしく学べます。</p>

<h2>使った数字</h2>
{const_table()}

<h2>たしかめクイズ</h2>
<div class="kn-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること（めやす）</h2>
<ul>
<li>町の数字は、全国の数字を人口の割合で当てはめただけです。本当は、都道府県や町によって、火事の多さはちがいます。</li>
<li>火事の数字は令和7年、出動と救急の数字は令和6年のものです。年がちがう数字を、同じ画面にならべています。</li>
<li>亡くなる人・けが・建物・損害額は、月ごとの出火件数と同じ割合でふえていく、としています。救急車の出動は、毎日同じ回数としています。</li>
<li>出火の点は、町の建物の上に灯していますが、本当の火事の約半分は、建物ではなく、車・林野・空き地などで起きています。</li>
<li>絵の中の救急車は、本当の回数が多すぎるので、一部だけを走らせています。正しい回数は、数字のほうを見てください。</li>
<li>「日本ぜんたい」では、点1つが{K['DOT_UNIT']}件を表します。</li>
<li>火事が無くなったあとに、保険料・税金・消防署の人数などがどう変わるかは、計算していません。</li>
<li>季節の色や雪は、絵のかざりです。</li>
</ul>

<h2>まとめ：火事が無い1年に、少しずつ近づける</h2>
<p>火事が無くなれば、日本では1年に{c(SRC['DEAD'])}人の命と、{man(SRC['DMG_MAN'])}の家や物が守られます。それでも消防の仕事の多くは残り、火災保険も、自然の中の火も、すぐには無くなりません。そして、火事の原因の多くは、たばこ・たき火・こんろなど、人が使う火です。今日できる4つの習慣で、「火事が無い1年」に少しずつ近づけましょう。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "総務省消防庁「令和7年（1〜12月）における火災の状況（確定値）」令和8年12月8日 " + a("https://www.fdma.go.jp/pressrelease/statistics/items/20261208_boujou_kasai2.pdf") +
    " （出火件数と種類別の内訳、死者・負傷者数、焼損棟数・り災世帯数・焼損面積・損害額、1日あたり・1件あたりの数字、出火原因別・月別の件数、人口と出火率）／一覧ページ " + a("https://www.fdma.go.jp/pressrelease/statistics/"),
    "総務省消防庁「令和7年版 消防白書」第2章 第3節 消防職団員の活動 " + a("https://www.fdma.go.jp/publication/hakusho/r7/items/part2_section3.pdf") +
    " （第2-3-1表 消防職団員の出動及び出向状況・令和6年中：火災・救急・救助などの回数と延べ人数）／白書の一覧 " + a("https://www.fdma.go.jp/publication/hakusho/r7/69377.html"),
    "同 第2章 第5節 救急体制 " + a("https://www.fdma.go.jp/publication/hakusho/r7/items/part2_section5.pdf") +
    " （令和6年中の救急自動車による救急出動771万8,380件、約4.1秒に1回、搬送された人のうち急病が67.3%）",
    "同 第2章 第6節 救助体制 " + a("https://www.fdma.go.jp/publication/hakusho/r7/items/part2_section6.pdf") +
    " （令和6年中の救助活動7万2,017件、事故の種類別の割合）",
    "同 第1章 第4節 林野火災対策 " + a("https://www.fdma.go.jp/publication/hakusho/r7/items/part1_section4.pdf") +
    " （林野火災の出火原因は、たき火・火入れ・放火など人的要因によるものが大半）",
    "総務省消防庁「住宅防火関係 住宅用火災警報器を設置しましょう！」 " + a("https://www.fdma.go.jp/relocation/html/life/juukei.html") +
    " （警報器が設置されている場合は、死者数と損害額は半減、焼損床面積は約6割減。寿命は10年）",
    "総務省消防庁「火災予防啓発映像『住宅防火 いのちを守る10のポイント』の制作・発表」令和4年2月25日 " + a("https://www.soumu.go.jp/main_content/000795012.pdf") + " （4つの習慣・6つの対策）",
    "e-Gov 法令検索「消防法」（昭和23年法律第186号）第1条・第9条の2 " + a("https://laws.e-gov.go.jp/law/323AC1000000186") +
    " ／「消防組織法」（昭和22年法律第226号）第1条 " + a("https://laws.e-gov.go.jp/law/322AC0000000226") +
    " ／「失火ノ責任ニ関スル法律」（明治32年法律第40号） " + a("https://laws.e-gov.go.jp/law/132AC1000000040"),
    "一般社団法人 日本損害保険協会「火災保険」 " + a("https://www.sonpo.or.jp/insurance/kasai/index.html") + " （住宅総合保険・住宅火災保険が補償するもの）",
    "金融庁「火災保険水災料率に関する有識者懇談会」第1回（2021年6月25日）日本損害保険協会 提出資料 " + a("https://www.fsa.go.jp/singi/suisai/siryou/20210625/02.pdf") +
    " （火災保険の保険金支払いは自然災害を中心に増加傾向。2018・2019年度は自然災害による支払いが2年連続で1兆円をこえた）",
    "National Park Service（アメリカ国立公園局）“Ecological Consequences of Fire”（Yellowstone National Park） " + a("https://www.nps.gov/yell/learn/nature/ecological-consequences-of-fire.htm") +
    " （ロッジポールマツは公園の森の約80%。松かさの一部は45℃以上でやにがとけるまで種を出さない。火は森の年れいをばらばらにする）",
    "National Park Service “Wildland Fire in Lodgepole Pine” " + a("https://www.nps.gov/articles/wildland-fire-lodgepole-pine.htm") +
    " （火のあとに芽が育ちやすいこと。気候があたたかくなり、火事がより多く、より大きくなっていること）",
    "環境省 阿蘇くじゅう国立公園 阿蘇山上ビジターセンター「草原と人々のいとなみ」 " + a("https://www.env.go.jp/park/aso/data/mtasovc/coexisting-with-glasslands.html") +
    " （草原は人の手が入らないと数年でやぶや林になる。野焼き・放牧・採草で千年保たれてきた。輪地切りの幅6〜10m）",
    "もっと知りたい人へ（題名だけの紹介です）：J. G. Pausas, J. E. Keeley “A Burning Story: The Role of Fire in the History of Life” BioScience 59巻7号 593–601ページ（2009年） " + a("https://doi.org/10.1525/bio.2009.59.7.10"),
    f"町の人口のえらび方（1万・10万・100万人）、人口の割合で当てはめる計算、1年を早送りする秒数、「日本ぜんたい」の点の単位（{K['DOT_UNIT']}件）、出火の点が灯る長さ、焼けたあとの印、絵の中の救急車の台数、町の形と季節の色は、このページで決めた設定（めやす）です。",
]

STAGE = r"""
<style>
.panel h2.kn-h{margin:24px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.kn-h:first-child{margin-top:0}
.kn-req{border:1.5px solid #fdba74;background:#fff7ed;border-radius:14px;padding:12px 14px;margin:14px 0 0}
.kn-req b{display:block;font-size:12.5px;color:#9a3412;letter-spacing:.04em}
.kn-req blockquote{margin:6px 0 0;padding:0 0 0 12px;border-left:4px solid #fb923c;font-size:17px;font-weight:800;color:#431407;line-height:1.5;overflow-wrap:anywhere}
.kn-note{font-size:13.5px;color:var(--ink);background:#fff7ed;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7;overflow-wrap:anywhere}
.kn-two{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:0 0 4px}
.kn-two div{border-radius:12px;padding:10px 12px;min-width:0;font-size:13px;line-height:1.6;overflow-wrap:anywhere}
.kn-two .a{background:#ecfdf5;border:1.5px solid #6ee7b7}.kn-two .b{background:#fef2f2;border:1.5px solid #fca5a5}
.kn-two b{display:block;font-size:14px}
#knWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid var(--line);background:#e8efe2}
#knTown{display:block;width:100%;aspect-ratio:2/1}
.kn-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.kn-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.kn-ctrl .btn{width:auto;padding:11px 16px;min-height:46px}
.kn-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.kn-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px}
.kn-chips button.on{background:#ffedd5;border-color:#ea580c;color:#7c2d12}
.kn-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;align-self:center}
.kn-sl{margin-top:10px}
.kn-sl label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:13px}
.kn-sl label b{font-size:13.5px;color:#9a3412;font-variant-numeric:tabular-nums;text-align:right}
.kn-sl input[type=range]{width:100%;height:32px;accent-color:#ea580c}
.kn-cmp{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr) minmax(0,1fr);gap:0;border:1px solid var(--line);border-radius:12px;overflow:hidden;margin-top:6px;font-size:13px}
.kn-cmp>div{padding:8px 8px;border-top:1px solid var(--line);min-width:0;overflow-wrap:anywhere;line-height:1.45}
.kn-cmp>div:nth-child(-n+3){border-top:0;font-weight:800;font-size:12.5px}
.kn-cmp .h1{background:#fff1e6;color:#7c2d12}.kn-cmp .h2{background:#e7f8ee;color:#14532d}.kn-cmp .h0{background:#f4f6f8}
.kn-cmp .k{font-weight:700;background:#fafbfc}
.kn-cmp .v{font-weight:800;font-variant-numeric:tabular-nums;text-align:right}
.kn-cmp .v small{display:block;font-weight:700;font-size:11px;color:var(--ink-2)}
.kn-cmp .z{color:#15803d}.kn-cmp .same{color:#1d4ed8}
.kn-abars{display:grid;gap:5px;margin:8px 0 4px}
.kn-abar{display:grid;grid-template-columns:minmax(6.5em,12em) 1fr minmax(4.2em,auto);gap:8px;align-items:center;font-size:13px}
.kn-abar .l{font-weight:700;overflow-wrap:anywhere;line-height:1.35}
.kn-abar .b{height:14px;border-radius:7px;background:#eef2f6;overflow:hidden;min-width:0}
.kn-abar .b i{display:block;height:100%;border-radius:7px;background:#2563eb;transition:width .35s}
.kn-abar.fire .b i{background:#ea580c}
.kn-abar.gone .l{text-decoration:line-through;color:var(--ink-3)}
.kn-abar .v{font-variant-numeric:tabular-nums;font-weight:800;text-align:right;white-space:nowrap}
.kn-sw{display:inline-flex;align-items:center;gap:8px;border:1.5px solid var(--line);border-radius:999px;padding:9px 14px;font-weight:800;font-size:13.5px;cursor:pointer;background:#fff;min-height:44px}
.kn-sw input{width:18px;height:18px;accent-color:#ea580c}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:560px}
.article h3{font-size:15px;margin:18px 0 6px}
.kn-bars{display:grid;gap:5px;margin:8px 0 12px}
.kn-bar{display:grid;grid-template-columns:1.4em minmax(6.5em,12em) 1fr minmax(6.2em,auto);gap:8px;align-items:center;font-size:13.5px}
.kn-bar .n{font-weight:900;color:var(--ink-2);text-align:right}
.kn-bar .l{font-weight:700;overflow-wrap:anywhere;line-height:1.35}
.kn-bar .b{height:14px;border-radius:7px;background:#eef2f6;overflow:hidden;min-width:0}
.kn-bar .b i{display:block;height:100%;border-radius:7px}
.kn-bar .v{font-variant-numeric:tabular-nums;font-weight:800;text-align:right;white-space:nowrap}
.kn-bar .v small{font-weight:700;color:var(--ink-2);margin-left:5px}
.kn-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.kn-quiz summary{cursor:pointer;font-weight:700}
.kn-quiz p{margin:8px 0 2px}
@media (max-width:640px){#knTown{aspect-ratio:5/7}.kn-ctrl .btn{padding:11px 13px}.kn-chips button{padding:8px 11px}.kn-cmp{font-size:12px}.kn-cmp>div{padding:7px 6px}
.kn-abar{grid-template-columns:minmax(5.5em,8em) 1fr auto;gap:6px;font-size:12.5px}.kn-bar{grid-template-columns:1.2em minmax(5em,7.5em) 1fr auto;gap:6px;font-size:12.5px}.kn-bar .v small{display:block;margin:0}.kn-two{grid-template-columns:1fr}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="kn-h">はじめに：無くすのは「火事」だけ</h2>
    <div class="kn-two">
      <div class="a"><b>🍳 火（のぞんで使う火）→ 残る</b>こんろ・ストーブ・たき火・花火・野焼きなど。人が見守りながら使う火です。</div>
      <div class="b"><b>🔥 火事（のぞまない火）→ 無くす</b>人がのぞんでいないのに、燃え広がってしまう火（放火もふくみます）。</div>
    </div>

    <h2 class="kn-h">① 町の1年を早送りして、くらべる</h2>
    <div id="knWrap">
      <canvas id="knTown" role="img" aria-label="同じ町を2つならべた絵。いまの1年の町では、出火の点が灯り、消防車が出動します。火事が無い1年の町では、点は灯りません。救急車はどちらの町でも走ります"></canvas>
    </div>
    <p class="kn-hint">オレンジ色に灯る点が「出火」です。赤い車は消防車、白い車は救急車。<b>救急車は、どちらの町でも同じように走ります。</b></p>
    <div class="kn-ctrl">
      <button class="btn btn-primary" id="knPlay" type="button">▶ 1年を早送りする</button>
      <button class="btn btn-ghost" id="knReset" type="button">↩ 1月1日にもどす</button>
    </div>
    <div class="kn-chips" id="knPop" role="group" aria-label="町の大きさ"><span class="kn-lab">町の大きさ</span>
      <button type="button" data-p="10000">1万人</button><button type="button" data-p="100000">10万人</button><button type="button" data-p="1000000">100万人</button><button type="button" data-p="jp">日本ぜんたい</button>
    </div>
    <div class="kn-chips" id="knSpd" role="group" aria-label="早送りの速さ"><span class="kn-lab">1年の長さ</span>
      <button type="button" data-s="30">30秒</button><button type="button" data-s="60">60秒</button><button type="button" data-s="120">120秒</button>
    </div>
    <div class="kn-sl"><label for="knDay"><span>📅 日づけ（動かせます）</span><b id="knDayT"></b></label><input type="range" id="knDay" min="0" max="365" step="1" value="0" aria-label="1月1日からの日数"></div>

    <div class="kn-cmp" id="knCmp" aria-live="off"></div>
    <p class="kn-note" id="knNote" aria-live="polite"></p>
    <p class="kn-hint">※ 町の数字は、全国の数字を人口の割合で当てはめた<b>めやす</b>です（設定）。火事の数字は令和7年、救急の数字は令和6年のものです。絵の中の救急車は、本当は多すぎるので、一部だけを走らせています。</p>

    <h2 class="kn-h">② 消防の仕事は、どう変わる？</h2>
    <div class="kn-ctrl">
      <label class="kn-sw"><input type="checkbox" id="knNoFire"><span>🧯 火事が無くなったら</span></label>
    </div>
    <div class="kn-chips" id="knActMode" role="group" aria-label="くらべ方"><span class="kn-lab">くらべ方</span>
      <button type="button" data-m="n">出動・出向の回数</button><button type="button" data-m="p">出動した人数（のべ）</button>
    </div>
    <div class="kn-abars" id="knActs"></div>
    <p class="kn-note" id="knActNote" aria-live="polite"></p>
    <p class="kn-hint">出典：令和7年版 消防白書 第2-3-1表「消防職団員の出動及び出向状況」（令和6年中）。消防職員と消防団員の合計です。「火事が無くなったら」では、<b>火災</b>と<b>火災の原因調査</b>だけを0にしています。訓練や建物の点検の中にも火事にそなえる仕事はありますが、分ける数字がないので、そのままにしています。</p>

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
  const D = __DATA__, K = D.K, S = D.S;
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const TAU = Math.PI * 2;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  let RM = !!(MQ && MQ.matches); if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { RM = e.matches; });
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  const MLEN = D.MLEN, MSTART = [0]; for (let i = 0; i < 12; i++) MSTART.push(MSTART[i] + MLEN[i]);
  const CUM = [0]; for (let i = 0; i < 12; i++) CUM.push(CUM[i] + S.MONTH[i] / S.FIRE); CUM[12] = 1;
  const hash = n => { let x = (n * 2654435761) >>> 0; x ^= x >>> 15; x = Math.imul(x, 2246822519) >>> 0; x ^= x >>> 13; return x >>> 0; };

  // ---------- 計算 ----------
  // 1月1日から day 日目までに、1年の出火の何割が起きるか（月ごとの出火件数の割合。月の中は同じ速さ）
  function F(day) { day = clamp(day, 0, 365); let m = 0; while (m < 11 && day >= MSTART[m + 1]) m++; return CUM[m] + (CUM[m + 1] - CUM[m]) * (day - MSTART[m]) / MLEN[m]; }
  function invF(p) { p = clamp(p, 0, 1); let m = 0; while (m < 11 && p >= CUM[m + 1]) m++; return MSTART[m] + (p - CUM[m]) / (CUM[m + 1] - CUM[m]) * MLEN[m]; }
  const factor = key => key === 'jp' ? 1 : (+key) / S.POP;
  function annual(key) { const f = factor(key); return { pop: key === 'jp' ? S.POP : +key, fire: S.FIRE * f, dead: S.DEAD * f, inj: S.INJ * f, bld: S.BLD * f, dmg: S.DMG_MAN * f, amb: S.AMB * f }; }
  function dateOf(day) { const d = clamp(Math.floor(day), 0, 364); let m = 0; while (m < 11 && d >= MSTART[m + 1]) m++; return { m: m + 1, d: d - MSTART[m] + 1 }; }
  function actShare(mode, noFire) {
    const idx = mode === 'p' ? 2 : 1, tot = mode === 'p' ? S.ACT_P : S.ACT_N; let fire = 0;
    const rows = S.ACT.map(a => { if (a[3]) fire += a[idx]; return { name: a[0], v: noFire && a[3] ? 0 : a[idx], raw: a[idx], pct: a[idx] / tot * 100, fire: !!a[3] }; });
    return { rows, total: tot, fire, firePct: fire / tot * 100, left: tot - (noFire ? fire : 0), leftPct: (1 - (noFire ? fire : 0) / tot) * 100 };
  }

  // ---------- 状態 ----------
  const st = { pop: K.POP0, yearSec: K.YEARSEC0, day: 0, playing: false, done: false, anim: 0, actMode: 'n', noFire: false };
  let fires = [], unit = 1, W = 1;
  function rebuild() {
    const a = annual(st.pop); unit = st.pop === 'jp' ? K.DOT_UNIT : 1; W = 365 / st.yearSec * K.GLOW_SEC;
    const n = Math.floor(a.fire / unit + 0.5); fires = []; let lastEng = -1e9;
    for (let k = 1; k <= n; k++) { const day = invF((k - 0.5) * unit / a.fire); const eng = day - lastEng >= W * 0.75; if (eng) lastEng = day; fires.push({ day, b: hash(k * 7 + 3) % town.blds.length, eng, k }); }
  }
  const dotsUntil = day => { let n = 0; while (n < fires.length && fires[n].day <= day) n++; return n; };

  // ---------- 町（0〜1 の座標） ----------
  const town = { blds: [], trees: [], vx: [], hy: [], station: null, hosp: null };
  (function mkTown() {
    let sd = 20261217; const rnd = () => { sd = (sd * 1664525 + 1013904223) >>> 0; return sd / 4294967296; };
    const C = K.COLS, R = K.ROWS, RW = 0.036, bw = (1 - (C + 1) * RW) / C, bh = (1 - (R + 1) * RW) / R;
    for (let i = 0; i <= C; i++) town.vx.push(RW / 2 + i * (bw + RW)); for (let j = 0; j <= R; j++) town.hy.push(RW / 2 + j * (bh + RW));
    town.rw = RW;
    const roofs = ['#c2410c', '#b45309', '#1d4ed8', '#0f766e', '#7c3aed', '#475569', '#be123c', '#4d7c0f', '#0369a1', '#92400e'];
    for (let j = 0; j < R; j++) for (let i = 0; i < C; i++) {
      const bx = RW + i * (bw + RW), by = RW + j * (bh + RW);
      if (i === 0 && j === R - 1) { town.station = { x: bx, y: by, w: bw, h: bh, nx: town.vx[1], ny: town.hy[R - 1] }; continue; }
      if (i === C - 1 && j === 0) { town.hosp = { x: bx, y: by, w: bw, h: bh, nx: town.vx[C - 1], ny: town.hy[1] }; continue; }
      const park = (i === 3 && j === 1) || (i === 5 && j === 3);
      for (let q = 0; q < 4; q++) {
        const cx = q % 2, cy = (q / 2) | 0, lw = bw / 2, lh = bh / 2, lx = bx + cx * lw, ly = by + cy * lh;
        if (park || rnd() > 0.86) { const nt = park ? 2 : 1; for (let t = 0; t < nt; t++) town.trees.push({ x: lx + lw * (0.3 + rnd() * 0.4), y: ly + lh * (0.3 + rnd() * 0.4), r: 0.016 + rnd() * 0.008, k: rnd() }); continue; }
        const pw = lw * (0.62 + rnd() * 0.22), ph = lh * (0.6 + rnd() * 0.24);
        town.blds.push({ x: lx + (lw - pw) / 2, y: ly + (lh - ph) / 2, w: pw, h: ph, col: roofs[(rnd() * roofs.length) | 0], nx: town.vx[i + cx], ny: town.hy[j + cy], k: rnd() });
      }
    }
  })();
  // 道の上の位置：(ax,ay) → 横の道 → たての道 → (bx,by)
  function along(ax, ay, bx, by, s) { const d1 = Math.abs(bx - ax), d2 = Math.abs(by - ay), tot = d1 + d2 || 1e-6, u = clamp(s, 0, 1) * tot; return u <= d1 ? { x: ax + Math.sign(bx - ax) * u, y: ay, hz: true } : { x: bx, y: ay + Math.sign(by - ay) * (u - d1), hz: false }; }

  // ---------- 絵 ----------
  const cv = $('knTown');
  function fit(c) { const w = c.clientWidth || 640, h = c.clientHeight || 320, d = Math.min(2, window.devicePixelRatio || 1); if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); } const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); return [w, h, g]; }
  const hex = h => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
  const lerpC = (a, b, t) => { const p = hex(a), q = hex(b); return 'rgb(' + p.map((v, i) => Math.round(v + (q[i] - v) * t)).join(',') + ')'; };
  const GROUND = ['#eef1f3', '#eceff0', '#dde9c9', '#cfe6b4', '#bfe0a0', '#b2d996', '#a6d389', '#a8d38b', '#c2d894', '#dcd29a', '#e2cfa6', '#ebebe5'];
  const TREE = ['#93a59a', '#93a59a', '#b9cf9a', '#f3b3c6', '#5aa85f', '#4c9a52', '#3f8f4a', '#3f8f4a', '#6f9f4a', '#e08a3c', '#c96a2c', '#9aa79c'];
  function season(arr, day) { const dt = dateOf(day), m = dt.m - 1, t = (dt.d - 1) / MLEN[m]; return lerpC(arr[m], arr[(m + 1) % 12], t); }
  const snowAmt = day => { const dt = dateOf(day), x = dt.m + (dt.d - 1) / MLEN[dt.m - 1]; return x >= 12.3 ? clamp((x - 12.3) / 0.5, 0, 1) : x < 2.9 ? 1 : x < 3.4 ? 1 - (x - 2.9) / 0.5 : 0; };
  function rr(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  function car(g, px, py, hz, L, kind, blink) {
    const w = hz ? L : L * 0.56, h = hz ? L * 0.56 : L;
    g.fillStyle = 'rgba(20,24,29,.22)'; rr(g, px - w / 2 + 1, py - h / 2 + 1.5, w, h, 2); g.fill();
    g.fillStyle = kind === 'fire' ? '#dc2626' : '#ffffff'; rr(g, px - w / 2, py - h / 2, w, h, 2); g.fill();
    g.strokeStyle = kind === 'fire' ? '#7f1d1d' : '#94a3b8'; g.lineWidth = 1; g.stroke();
    g.fillStyle = kind === 'fire' ? '#fef3c7' : '#dc2626'; if (hz) g.fillRect(px - w * 0.3, py - 1, w * 0.6, 2); else g.fillRect(px - 1, py - h * 0.3, 2, h * 0.6);
    if (blink) { g.fillStyle = 'rgba(250,60,60,.95)'; g.beginPath(); g.arc(px, py, Math.max(1.6, L * 0.14), 0, TAU); g.fill(); }
  }
  function panel(g, x0, y0, pw, ph, now, day) {
    const a = annual(st.pop), hud = Math.max(40, Math.min(52, ph * 0.2)), ty = y0 + hud, th = ph - hud - 4, X = u => x0 + u * pw, Y = v => ty + v * th;
    g.save(); rr(g, x0, y0, pw, ph, 10); g.clip();
    g.fillStyle = season(GROUND, day); g.fillRect(x0, y0, pw, ph);
    // 道
    g.fillStyle = '#b9c0c8'; const rwx = town.rw * pw, rwy = town.rw * th;
    for (const v of town.vx) g.fillRect(X(v) - rwx / 2, ty, rwx, th); for (const h of town.hy) g.fillRect(x0, Y(h) - rwy / 2, pw, rwy);
    g.strokeStyle = 'rgba(255,255,255,.7)'; g.lineWidth = 1; g.setLineDash([4, 5]);
    for (let i = 1; i < town.hy.length - 1; i++) { g.beginPath(); g.moveTo(x0, Y(town.hy[i])); g.lineTo(x0 + pw, Y(town.hy[i])); g.stroke(); }
    g.setLineDash([]);
    // 木
    const tc = season(TREE, day), sn = snowAmt(day);
    for (const t of town.trees) { const r = t.r * Math.min(pw, th * 1.6); g.fillStyle = 'rgba(20,24,29,.15)'; g.beginPath(); g.arc(X(t.x) + 1.5, Y(t.y) + 2, r, 0, TAU); g.fill(); g.fillStyle = tc; g.beginPath(); g.arc(X(t.x), Y(t.y), r, 0, TAU); g.fill(); if (sn > 0.05) { g.fillStyle = 'rgba(255,255,255,' + (0.6 * sn).toFixed(2) + ')'; g.beginPath(); g.arc(X(t.x) - r * 0.2, Y(t.y) - r * 0.25, r * 0.6, 0, TAU); g.fill(); } }
    // 焼けたあとの印（いまの1年だけ）
    const sc = {};
    if (now) for (const f of fires) { if (f.day > day) break; const age = day - f.day; if (age < K.SCORCH_DAYS) sc[f.b] = Math.max(sc[f.b] || 0, 1 - age / K.SCORCH_DAYS); }
    // 建物
    for (let i = 0; i < town.blds.length; i++) {
      const b = town.blds[i], bx = X(b.x), by = Y(b.y), bw = b.w * pw, bh = b.h * th;
      g.fillStyle = 'rgba(20,24,29,.2)'; g.fillRect(bx + 2, by + 2.5, bw, bh);
      g.fillStyle = b.col; g.fillRect(bx, by, bw, bh);
      g.fillStyle = 'rgba(255,255,255,.22)'; g.fillRect(bx, by, bw, bh * 0.45);
      if (sn > 0.05) { g.fillStyle = 'rgba(255,255,255,' + (0.55 * sn).toFixed(2) + ')'; g.fillRect(bx, by, bw, bh * 0.7); }
      if (sc[i]) { g.fillStyle = 'rgba(40,36,34,' + (0.72 * sc[i]).toFixed(2) + ')'; g.fillRect(bx, by, bw, bh); }
      g.strokeStyle = 'rgba(20,24,29,.35)'; g.lineWidth = 1; g.strokeRect(bx + 0.5, by + 0.5, bw - 1, bh - 1);
    }
    // 消防署と病院
    const big = (o, col, mark, mc) => { const bx = X(o.x), by = Y(o.y), bw = o.w * pw, bh = o.h * th; g.fillStyle = 'rgba(20,24,29,.2)'; g.fillRect(bx + 2, by + 3, bw, bh); g.fillStyle = col; g.fillRect(bx, by, bw, bh); g.strokeStyle = 'rgba(20,24,29,.45)'; g.lineWidth = 1.2; g.strokeRect(bx + 0.5, by + 0.5, bw - 1, bh - 1);
      g.fillStyle = mc; g.font = '900 ' + Math.max(10, Math.min(bw, bh) * 0.5) + 'px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(mark, bx + bw / 2, by + bh * 0.38); };
    big(town.station, '#fecaca', '消', '#991b1b'); big(town.hosp, '#f8fafc', '＋', '#dc2626');
    const L = clamp(pw * 0.045, 9, 18), sx = town.station.nx, sy = town.station.ny;
    // 出火の点と消防車（いまの1年だけ）
    let out = 0;
    if (now) {
      for (const f of fires) {
        if (f.day > day) break; const ph01 = (day - f.day) / W; if (ph01 > 1.3) continue;
        const b = town.blds[f.b], cx = X(b.x + b.w / 2), cy = Y(b.y + b.h / 2);
        if (ph01 <= 1) {
          const pul = RM ? 1 : 0.85 + 0.15 * Math.sin(st.anim * 14 + f.k), rad = clamp(pw * 0.06, 12, 30) * pul * (ph01 < 0.12 ? ph01 / 0.12 : ph01 > 0.8 ? (1 - ph01) / 0.2 : 1);
          if (rad > 0.5) { const gr = g.createRadialGradient(cx, cy, 0, cx, cy, rad); gr.addColorStop(0, 'rgba(255,236,150,.98)'); gr.addColorStop(0.35, 'rgba(251,146,60,.85)'); gr.addColorStop(1, 'rgba(234,88,12,0)'); g.fillStyle = gr; g.beginPath(); g.arc(cx, cy, rad, 0, TAU); g.fill(); }
          if (!RM) for (let q = 0; q < 3; q++) { const u = (ph01 * 2.2 + q / 3) % 1, r2 = clamp(pw * 0.012, 3, 7) * (0.6 + u); g.fillStyle = 'rgba(90,96,104,' + (0.42 * (1 - u)).toFixed(2) + ')'; g.beginPath(); g.arc(cx + (q - 1) * 3 + u * 5, cy - u * clamp(pw * 0.07, 12, 30), r2, 0, TAU); g.fill(); }
        }
        if (f.eng) { const s = ph01 < 0.4 ? ph01 / 0.4 : ph01 < 0.9 ? 1 : 1 - (ph01 - 0.9) / 0.4, p = along(sx, sy, b.nx, b.ny, s); car(g, X(p.x), Y(p.y), p.hz, L, 'fire', !RM && Math.sin(st.anim * 22) > 0); out++; }
      }
    }
    if (!out) car(g, X(town.station.x + town.station.w / 2), Y(town.station.y + town.station.h * 0.8), true, L * 0.9, 'fire', false);
    // 救急車（どちらの町も同じ）
    const nA = K.AMB_SHOW[st.pop === 'jp' ? 3 : K.POPS.indexOf(+st.pop)] || 1, hx = town.hosp.nx, hy = town.hosp.ny;
    for (let i = 0; i < nA; i++) {
      const per = 3.2 + i * 0.55, tt = st.anim + i * 1.37, lp = Math.floor(tt / per), u = tt / per - lp, b = town.blds[hash(i * 131 + lp * 17 + 5) % town.blds.length];
      const s = u < 0.45 ? u / 0.45 : u < 0.55 ? 1 : 1 - (u - 0.55) / 0.45, p = along(hx, hy, b.nx, b.ny, s);
      car(g, X(p.x), Y(p.y), p.hz, L * 0.92, 'amb', !RM && Math.sin(st.anim * 18 + i) > 0.2);
    }
    // 見出し
    g.fillStyle = now ? 'rgba(124,45,18,.92)' : 'rgba(20,83,45,.92)'; g.fillRect(x0, y0, pw, hud);
    const f1 = clamp(pw * 0.05, 13, 17), f2 = clamp(pw * 0.04, 11.5, 14);
    g.fillStyle = '#fff'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.font = '900 ' + f1 + 'px ' + FONT; g.fillText(now ? '🔥 いまの1年' : '🌱 火事が無い1年', x0 + 10, y0 + hud * 0.3, pw - 20);
    const nf = st.pop === 'jp' ? Math.round(a.fire * F(day)) : dotsUntil(day), na = Math.round(a.amb * day / 365);
    g.font = '800 ' + f2 + 'px ' + FONT; g.fillStyle = now ? '#fed7aa' : '#bbf7d0';
    g.fillText('出火 ' + (now ? nf.toLocaleString('ja-JP') : 0) + '件　救急 ' + na.toLocaleString('ja-JP') + '回', x0 + 10, y0 + hud * 0.72, pw - 20);
    g.restore();
    g.strokeStyle = now ? '#c2410c' : '#15803d'; g.lineWidth = 2; rr(g, x0 + 1, y0 + 1, pw - 2, ph - 2, 10); g.stroke();
  }
  function draw() {
    const [w, h, g] = fit(cv), day = st.day, pad = 8, bar = 30, side = w >= 600, gap = 8;
    g.clearRect(0, 0, w, h); g.fillStyle = '#f4f6f8'; g.fillRect(0, 0, w, h);
    if (side) { const pw = (w - pad * 2 - gap) / 2, ph = h - pad * 2 - bar; panel(g, pad, pad, pw, ph, true, day); panel(g, pad + pw + gap, pad, pw, ph, false, day); }
    else { const pw = w - pad * 2, ph = (h - pad * 2 - bar - gap) / 2; panel(g, pad, pad, pw, ph, true, day); panel(g, pad, pad + ph + gap, pw, ph, false, day); }
    // 1年のものさし
    const bx = pad + 4, bw = w - pad * 2 - 8, by = h - bar + 4;
    g.fillStyle = '#e2e8f0'; rr(g, bx, by, bw, 8, 4); g.fill(); g.fillStyle = '#ea580c'; rr(g, bx, by, Math.max(8, bw * day / 365), 8, 4); g.fill();
    g.font = '700 10.5px ' + FONT; g.textBaseline = 'top'; g.textAlign = 'center'; g.fillStyle = '#5b6672';
    for (let m = 0; m < 12; m++) { const x = bx + bw * (MSTART[m] + MLEN[m] / 2) / 365; g.fillText((m + 1) + (w >= 420 ? '月' : ''), x, by + 11); if (m) { g.fillStyle = '#fff'; g.fillRect(bx + bw * MSTART[m] / 365 - 0.5, by, 1, 8); g.fillStyle = '#5b6672'; } }
    if (unit > 1) { g.textAlign = 'right'; g.textBaseline = 'bottom'; g.font = '800 11px ' + FONT; g.fillStyle = '#7c2d12'; g.fillText('点1つ＝' + unit + '件（設定）', w - pad - 4, by - 3); }
  }

  // ---------- 表示 ----------
  const num = (v, u) => (v >= 100 ? Math.round(v).toLocaleString('ja-JP') : v >= 10 ? v.toFixed(1) : v.toFixed(2)) + u;
  function yen(man) { man = Math.round(man); const o = Math.floor(man / 10000), m = man % 10000; return (o ? o.toLocaleString('ja-JP') + '億' : '') + (m || !o ? m.toLocaleString('ja-JP') + '万円' : '円'); }
  const dayLabel = day => day >= 365 ? '12月31日（1年のおわり）' : (dt => dt.m + '月' + dt.d + '日')(dateOf(day));
  const popName = () => st.pop === 'jp' ? '日本ぜんたい' : '人口' + ({ 10000: '1万', 100000: '10万', 1000000: '100万' })[st.pop] + '人の町';
  let uiKey = '';
  function ui(force) {
    const a = annual(st.pop), f = F(st.day), key = [st.pop, st.yearSec, Math.floor(st.day), st.playing, st.done].join('|');
    if (!force && key === uiKey) return; uiKey = key;
    const jp = st.pop === 'jp', n0 = (v, u) => jp ? Math.round(v).toLocaleString('ja-JP') + u : '約' + num(v, u);
    const rows = [['出火', n0(a.fire * f, '件'), n0(a.fire, '件'), 0], ['火事で亡くなる人', n0(a.dead * f, '人'), n0(a.dead, '人'), 0], ['けがをする人', n0(a.inj * f, '人'), n0(a.inj, '人'), 0],
      ['焼ける建物', n0(a.bld * f, '棟'), n0(a.bld, '棟'), 0], ['損害額', (jp ? '' : '約') + yen(a.dmg * f), (jp ? '' : '約') + yen(a.dmg), 0], ['救急車の出動', n0(a.amb * st.day / 365, '回'), n0(a.amb, '回'), 1]];
    $('knCmp').innerHTML = '<div class="h0">' + dayLabel(st.day) + 'まで</div><div class="h1">🔥 いまの1年</div><div class="h2">🌱 火事が無い1年</div>' +
      rows.map(r => '<div class="k">' + r[0] + '</div><div class="v">' + r[1] + '<small>1年で ' + r[2] + '</small></div><div class="v ' + (r[3] ? 'same' : 'z') + '">' + (r[3] ? r[1] + '<small>同じ</small>' : '0<small>無くなる</small>') + '</div>').join('');
    $('knDay').value = Math.round(st.day); $('knDayT').textContent = dayLabel(st.day);
    $('knPlay').textContent = st.playing ? '⏸ 止める' : st.done ? '▶ もう一度、1年を早送りする' : st.day > 0 ? '▶ つづきから' : '▶ 1年を早送りする';
    for (const b of $('knPop').querySelectorAll('button')) b.classList.toggle('on', b.dataset.p === String(st.pop));
    for (const b of $('knSpd').querySelectorAll('button')) b.classList.toggle('on', +b.dataset.s === st.yearSec);
    let note;
    if (st.done) note = '1年がおわりました。' + popName() + 'では、火事が無いと、出火' + n0(a.fire, '件') + '・焼ける建物' + n0(a.bld, '棟') + '・損害' + (jp ? '' : '約') + yen(a.dmg) + 'が無くなります。でも、救急車の出動' + n0(a.amb, '回') + 'は同じです。';
    else if (st.day <= 0) note = popName() + 'の1年を、' + st.yearSec + '秒で早送りします。「▶ 1年を早送りする」をおしてください。';
    else { const dt = dateOf(st.day); note = dt.m + '月です。' + (dt.m <= 4 || dt.m === 12 ? '空気がかわく冬から春は、火事が多い季節です。' : dt.m <= 6 ? '5月・6月は、火事が少なめの季節です。' : dt.m <= 8 ? '7月・8月は、少し火事がふえます。' : '9月は、1年でいちばん火事が少ない月です。秋から冬にむけて、またふえていきます。') + '右（下）の町では、点は1つも灯りません。'; }
    $('knNote').textContent = note;
  }
  function uiAct() {
    const r = actShare(st.actMode, st.noFire), mx = r.rows[0].raw, u = st.actMode === 'p' ? '人' : '回';
    $('knActs').innerHTML = r.rows.map(x => '<div class="kn-abar' + (x.fire ? ' fire' : '') + (x.fire && st.noFire ? ' gone' : '') + '"><span class="l">' + x.name + '</span><span class="b"><i style="width:' + (x.v / mx * 100).toFixed(2) + '%"></i></span><span class="v">' + (x.fire && st.noFire ? '0%' : x.pct.toFixed(1) + '%') + '</span></div>').join('');
    for (const b of $('knActMode').querySelectorAll('button')) b.classList.toggle('on', b.dataset.m === st.actMode);
    $('knActNote').textContent = st.noFire
      ? '火事が無くなると、' + (st.actMode === 'p' ? '出動した人数' : '回数') + 'の' + r.firePct.toFixed(1) + '%（' + r.fire.toLocaleString('ja-JP') + u + '）が無くなります。のこりの' + r.leftPct.toFixed(1) + '%（' + r.left.toLocaleString('ja-JP') + u + '）は、そのままです。いちばん多いのは救急です。'
      : (st.actMode === 'p' ? '出動した人数（のべ）' : '出動・出向の回数') + 'は、1年で' + r.total.toLocaleString('ja-JP') + u + '。火災と火災の原因調査は、合わせて' + r.firePct.toFixed(1) + '%です。「火事が無くなったら」に✓を入れてみましょう。';
  }

  // ---------- ループ ----------
  let raf = 0, last = 0;
  function frame(ts) { raf = 0; const dt = last ? Math.min(0.05, (ts - last) / 1000) : 1 / 60; last = ts;
    if (st.playing) { st.day += dt * 365 / st.yearSec; st.anim += dt; if (st.day >= 365) { st.day = 365; st.playing = false; st.done = true; } }
    draw(); ui(!st.playing); if (st.playing) raf = requestAnimationFrame(frame); else last = 0; }
  function wake() { if (!raf) raf = requestAnimationFrame(frame); }
  function seek(day) { st.day = clamp(+day || 0, 0, 365); st.done = st.day >= 365; if (st.done) st.playing = false; draw(); ui(true); }
  function play() { if (st.day >= 365) { st.day = 0; st.done = false; } if (RM) { st.playing = false; seek(365); return; } st.playing = true; ui(true); wake(); }
  function pause() { st.playing = false; ui(true); draw(); }
  function reset() { st.playing = false; st.done = false; st.day = 0; st.anim = 0; draw(); ui(true); }
  function setPop(p) { st.pop = String(p); rebuild(); draw(); ui(true); }
  function setSpeed(s) { st.yearSec = +s; rebuild(); draw(); ui(true); }

  $('knPlay').addEventListener('click', () => st.playing ? pause() : play());
  $('knReset').addEventListener('click', reset);
  $('knPop').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setPop(b.dataset.p); });
  $('knSpd').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setSpeed(b.dataset.s); });
  $('knDay').addEventListener('input', e => { st.playing = false; seek(+e.target.value); });
  $('knNoFire').addEventListener('change', e => { st.noFire = e.target.checked; uiAct(); });
  $('knActMode').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.actMode = b.dataset.m; uiAct(); } });
  document.addEventListener('visibilitychange', () => { if (document.hidden && st.playing) pause(); });

  // ---------- シェア ----------
  const shareText = () => { const a = annual(st.pop), jp = st.pop === 'jp', r = actShare('n', true); return 'もしも火事が無くなったら？ ' + popName() + 'では1年で、出火' + (jp ? Math.round(a.fire).toLocaleString('ja-JP') : '約' + num(a.fire, '')) + '件・損害' + (jp ? '' : '約') + yen(a.dmg) + 'が無くなる計算。でも消防の出動の' + r.leftPct.toFixed(1) + '%は残ります（多くは救急）｜' + D.NAME; };
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  let rz = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(draw, 120); });
  rebuild(); draw(); ui(true); uiAct();

  // ---------- テスト用 ----------
  window.__t = {
    D, annual, F, invF, actShare, dateOf, yen,
    seek(day) { seek(day); return this.s; },
    setPop(p) { setPop(p); return this.s; },
    setSpeed(s) { setSpeed(s); return this.s; },
    play() { play(); return this.s; }, pause() { pause(); return this.s; }, reset() { reset(); return this.s; },
    noFire(v, mode) { st.noFire = !!v; if (mode) st.actMode = mode; $('knNoFire').checked = st.noFire; uiAct(); return actShare(st.actMode, st.noFire); },
    frames(n, dt) { for (let i = 0; i < (n || 1); i++) { st.day = Math.min(365, st.day + (dt || 1 / 60) * 365 / st.yearSec); st.anim += dt || 1 / 60; } if (st.day >= 365) { st.done = true; st.playing = false; } draw(); ui(true); return this.s; },
    fires: () => fires.map(f => ({ day: +f.day.toFixed(2), b: f.b, eng: f.eng })),
    get s() { const a = annual(st.pop); return { pop: st.pop, yearSec: st.yearSec, day: +st.day.toFixed(2), date: dayLabel(st.day), playing: st.playing, done: st.done, unit, dots: fires.length, dotsNow: dotsUntil(st.day), fireSoFar: +(a.fire * F(st.day)).toFixed(2), ambSoFar: Math.round(a.amb * st.day / 365), annual: a, buildings: town.blds.length, trees: town.trees.length, reducedMotion: RM, running: !!raf, share: shareText(), note: $('knNote').textContent, actNote: $('knActNote').textContent, cmp: $('knCmp').textContent }; },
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
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a_}} for q, a_ in FAQ]}
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{a_}</dd>" for q, a_ in FAQ)
    refs = "".join(f"<li>{r}</li>" for r in REFS)
    data = dict(NAME=NAME, K=K, MLEN=MLEN, S={k: SRC[k] for k in ("FIRE", "DEAD", "INJ", "BLD", "DMG_MAN", "POP", "MONTH", "AMB", "ACT", "ACT_N", "ACT_P")})
    js = JS.replace("__DATA__", json.dumps(data, ensure_ascii=False))
    body = BODY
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
    <div class="kn-req"><b>💌 リクエストから生まれました</b><blockquote>「{esc(REQ)}」</blockquote></div>
    <h1>{H1}</h1>
    <p class="lead">{esc(LEAD)}</p>
    <p class="kn-note" style="font-weight:400">{esc(NOTE)}</p>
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
    for p in (10000, 100000, 1000000):
        t = town(p)
        print(f"  {p:>8,}人: 出火 {t['fire']:.2f}件 死者 {t['dead']:.3f}人 負傷 {t['inj']:.2f}人 焼損 {t['bld']:.2f}棟 損害 {man(t['dmg'])} 救急 {t['amb']:.0f}回")
    print(f"  火災＋原因調査: 回数 {PCT(ACT_FIRE_N, SRC['ACT_N'])}% / 延べ人数 {PCT(ACT_FIRE_P, SRC['ACT_P'])}%  12〜4月 {WINTER_SPRING:.1f}%  林野 {FOREST_HA:,.0f}ha ×{FOREST_X:.2f}")
