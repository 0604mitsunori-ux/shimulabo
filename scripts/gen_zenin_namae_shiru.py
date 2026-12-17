# -*- coding: utf-8 -*-
"""全員が全員の名前を知るには？シミュレーター（2026-12-17・リクエスト「日本全国民が全員の名前を知るには」）
   sims/zenin-namae-shiru/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_zenin_namae_shiru.py
   人の点がふえて線でつながっていく Canvas と、①名前を読む時間 ②自己紹介の組数 n(n-1)/2 ③人が知っている顔の数
   ④名簿のページ・データ量 ⑤生まれる人・亡くなる人がいても追いつけるか、を数字で確かめる。
   出どころのある数字は SRC（REFS を見て確かめたもの）、このページで決めた値は K（設定・めやす）。
   本文の数字は、このファイルの計算（JS と同じ式）から入れる。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "zenin-namae-shiru"
NAME = "全員が全員の名前を知るには？シミュレーター"
CAT = "ふしぎ・現象"
REQ = "日本全国民が全員の名前を知るには"   # 読者のリクエスト（原文のまま）
TITLE = "日本の全員が全員の名前を知るには？｜読むだけで何年・自己紹介は何組・名簿は何GBかを計算｜シミュラボ"
DESC = ("日本の全員が、全員の名前を知るには何が必要かを数字で確かめるシミュレーター。1人が全員の名前を読む時間、全員が全員と自己紹介する組数 n(n−1)÷2 とかかる時間、"
        "人が知っている顔の数の研究、名簿のページ数とデータ量、毎日生まれる人・亡くなる人がいても追いつけるかを計算。"
        "人数をクラス30人・学校・市・日本と変えて、人の点が線でつながっていくアニメで体感できます。出典つき。")
OG_T = "日本の全員が\n全員の名前を知るには？"
OG_D = "名前を読むだけで何年？全員が自己紹介したら何組？クラス30人→学校→市→日本と人数を変えて、点と線のアニメで確かめよう。"
H1 = "日本の全員が<br>全員の名前を知るには？"
LEAD = ("結論：日本の全員ぶんの名前は、1人につき2秒で読むだけでも、1日8時間で20年以上かかります。全員が全員と自己紹介すると、組の数は約7,494兆組です。"
        "人数をクラス30人→学校→市→日本と変えて、点と線がふえていくようすをたしかめましょう。")
NOTE = ("人口は総務省統計局の人口推計、生まれる人・亡くなる人の数は厚生労働省の人口動態統計、人が知っている顔の数は学術論文の数字です。"
        "名前1人ぶんにかける秒数、1日に使う時間、自己紹介1組の秒数、名簿1ページの人数などは、このページで決めた設定（めやす）で、スライダーで変えられます（くわしくは下の解説と参考資料）。")

# ---------- 出どころのある数字（REFS を見て確かめたもの） ----------
SRC = dict(
    POP=122_430_000,       # 総人口 1億2243万人（人口推計 2026年11月1日現在・概算値。2026年11月20日公表）
    POP_K=122_598_000,     # 総人口 1億2259万8千人（同 2026年6月1日現在・確定値）
    BIRTH=671_270,         # 出生数（令和7(2025)年 人口動態統計 確定数）
    DEATH=1_589_533,       # 死亡数（同）
    NAT=-918_263,          # 自然増減数（同）
    SCH_N=18_607,          # 小学校の学校数（令和7年度学校基本統計 確定値・令和7年5月1日現在）
    SCH_P=5_812_375,       # 小学校の在学者数（同）
    CITY=50_000,           # 市になる要件「人口五万以上」（地方自治法 第8条第1項第1号）
    FACE=5000, FACE_LO=1000, FACE_HI=10000,   # 人が知っている顔：平均 約5,000、調べた全員が1,000〜10,000（Jenkins ほか 2018）
    FACE_N=25,             # その研究に参加した人数
    DUNBAR=150,            # 「ダンバー数」としてよく言われる数（約150人）
)
SCH = round(SRC["SCH_P"] / SRC["SCH_N"])   # 小学校1校あたりの児童数（このページでわり算）＝312人
assert SRC["BIRTH"] - SRC["DEATH"] == SRC["NAT"]

# ---------- 設定（すべて、このページで決めためやす） ----------
K = dict(
    CLASS=30,       # 設定：クラスの人数（リクエスト案の「クラス30人」）
    S=2, S_MIN=0.5, S_MAX=10, S_STEP=0.5,     # 設定：名前1人ぶんを読む・聞くのにかける秒数
    HR=8, HR_MIN=1, HR_MAX=24,                # 設定：1日に使う時間
    T=10, T_MIN=2, T_MAX=60,                  # 設定：自己紹介1組にかける秒数（おたがいに名前を言う）
    L=50, L_MIN=20, L_MAX=100, L_STEP=5,      # 設定：名簿1ページにのせる人数
    B=12,           # 設定：名前1人ぶんのデータ量（バイト）。漢字4文字×3バイト（UTF-8）のめやす
    PAPER=0.09,     # 設定：紙1枚の厚さ mm（コピー用紙のめやす）
    YD=365,         # 1年＝365日として計算
    CMAX=100,       # 設定：追いつけるかの計算は、100年で打ち切る
    CAP_L=260, CAP_S=170, RING=60,            # 絵：点の数の上限（広い画面／せまい画面）と、輪にならべる人数の上限
)
PRE = [
    dict(id="class", e="🏫", n="クラス", v=K["CLASS"], src="設定"),
    dict(id="school", e="🎒", n="小学校", v=SCH, src="学校基本統計から計算"),
    dict(id="city", e="🏙", n="市", v=SRC["CITY"], src="地方自治法の要件"),
    dict(id="japan", e="🗾", n="日本", v=SRC["POP"], src="人口推計"),
]
CFG = dict(src=SRC, k=K, pre=PRE, sch=SCH)


# ---------- 計算（JS と同じ式） ----------
def pairs(n): return n * (n - 1) // 2
def rounds(n): return 0 if n < 2 else (n - 1 if n % 2 == 0 else n)
def read_sec(n, s): return max(0, n - 1) * s


def cal_sec(work, hr):
    """1日 hr 時間ずつやったとき、終わるまでの時間（秒）。1日で終わるなら、そのままの時間"""
    return work if work <= hr * 3600 else work * 24 / hr


def catch_up(n, s, hr):
    c = hr * 3600 / s
    sc = n / SRC["POP"]
    b, d = SRC["BIRTH"] / K["YD"] * sc, SRC["DEATH"] / K["YD"] * sc
    P, U, day, mx = float(n), float(n - 1), 0.0, K["CMAX"] * K["YD"]
    while U > 0 and day < mx and P > 1:
        du = b - c - d * (U / P)
        if U + du <= 0:
            day += U / (-du); U = 0; break
        U += du; P += b - d; day += 1
    return dict(ok=U <= 0, days=day, years=day / K["YD"], per_day=c, born=b, died=d, born_min=b * s / 60, left=U)


def jp(n):
    """整数を 京・兆・億・万 で（上から2つの単位まで・四捨五入）"""
    n = int(round(n))
    if n < 10000: return f"{n:,}"
    U = [("京", 10 ** 16), ("兆", 10 ** 12), ("億", 10 ** 8), ("万", 10 ** 4), ("", 1)]
    i = next(k for k, (_, v) in enumerate(U) if n >= v)
    v2 = U[i + 1][1]
    n = int(round(n / v2)) * v2
    i = next(k for k, (_, v) in enumerate(U) if n >= v)
    a, r = divmod(n, U[i][1])
    b = r // U[i + 1][1]
    return f"{a:,}{U[i][0]}" + (f"{b:,}{U[i + 1][0]}" if b else "")


def dur(sec):
    if sec < 60: return (f"{sec:.1f}" if sec < 10 else f"{sec:.0f}") + "秒"
    if sec < 3600: return f"{int(sec // 60)}分{int(sec % 60)}秒"
    if sec < 86400: return f"{int(sec // 3600)}時間{int(sec % 3600 // 60)}分"
    d = sec / 86400
    if d < K["YD"]: return (f"{d:.1f}" if d < 10 else f"{d:.0f}") + "日"
    y = d / K["YD"]
    return f"{y:.1f}年" if y < 100 else jp(y) + "年"


NJ = SRC["POP"]
D = dict(s=K["S"], hr=K["HR"], t=K["T"])
READ_W = read_sec(NJ, D["s"])                       # 1人が日本の全員の名前を読む作業時間（秒）
READ_Y8 = cal_sec(READ_W, D["hr"]) / 86400 / K["YD"]
READ_Y24 = READ_W / 86400 / K["YD"]
PAIRS_J = pairs(NJ)
PAR_W = rounds(NJ) * D["t"]
PAR_Y8 = cal_sec(PAR_W, D["hr"]) / 86400 / K["YD"]
PAR_Y24 = PAR_W / 86400 / K["YD"]
SER_Y24 = PAIRS_J * D["t"] / 86400 / K["YD"]
BORN_D = SRC["BIRTH"] / K["YD"]
DIED_D = SRC["DEATH"] / K["YD"]
CU = catch_up(NJ, D["s"], D["hr"])
PAGES_J = math.ceil(NJ / K["L"])
SHEETS_J = math.ceil(PAGES_J / 2)
HEIGHT_J = SHEETS_J * K["PAPER"] / 1000            # m
GB_J = NJ * K["B"] / 1e9
ALL_GB_J = NJ * NJ * K["B"] / 1e9
PER_DAY = D["hr"] * 3600 / D["s"]


def size_table():
    rows = ""
    for p in PRE:
        n = p["v"]
        rows += (f"<tr><td>{p['e']} {p['n']}（{jp(n)}人）</td><td>{jp(n - 1)}人</td><td>{dur(cal_sec(read_sec(n, D['s']), D['hr']))}</td>"
                 f"<td>{'約' if n > 10000 else ''}{jp(pairs(n))}組</td><td>{dur(cal_sec(rounds(n) * D['t'], D['hr']))}</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>人数</th><th>自分のほかの人数</th><th>1人が全員の名前を読む時間</th><th>自己紹介の組の数</th><th>全員が同時に進めて終わるまで</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def pair_table():
    rows = "".join(f"<tr><td>{n}人</td><td>{n}×{n - 1}÷2</td><td>{pairs(n):,}組</td></tr>" for n in (2, 3, 4, 5, 10, K["CLASS"], 100, SCH))
    return f'<div class="tbl-scroll"><table><thead><tr><th>人数</th><th>式</th><th>組の数</th></tr></thead><tbody>{rows}</tbody></table></div>'


def const_table():
    rows = [
        ("日本の総人口", f"{jp(NJ)}人（2026年11月1日現在・概算値）", "総務省統計局 人口推計"),
        ("1年間に生まれた人", f"{SRC['BIRTH']:,}人（2025年）", "厚生労働省 人口動態統計"),
        ("1年間に亡くなった人", f"{SRC['DEATH']:,}人（2025年）", "厚生労働省 人口動態統計"),
        ("小学校1校あたりの児童数", f"{SCH}人（{SRC['SCH_P']:,}人÷{SRC['SCH_N']:,}校）", "文部科学省 学校基本統計から計算"),
        ("市になる要件", f"人口{jp(SRC['CITY'])}人以上", "地方自治法 第8条"),
        ("人が知っている顔の数", f"平均 約{SRC['FACE']:,}（調べた全員が{SRC['FACE_LO']:,}〜{jp(SRC['FACE_HI'])}）", "Jenkins ほか 2018"),
        ("クラスの人数", f"{K['CLASS']}人", "設定（めやす）"),
        ("名前1人ぶんにかける時間", f"{K['S']}秒（{K['S_MIN']}〜{K['S_MAX']}秒で変えられる）", "設定（めやす）"),
        ("1日に使う時間", f"{K['HR']}時間（{K['HR_MIN']}〜{K['HR_MAX']}時間で変えられる）", "設定（めやす）"),
        ("自己紹介1組の時間", f"{K['T']}秒（{K['T_MIN']}〜{K['T_MAX']}秒で変えられる）", "設定（めやす）"),
        ("名簿1ページの人数", f"{K['L']}人（{K['L_MIN']}〜{K['L_MAX']}人で変えられる）。紙は両面に印刷", "設定（めやす）"),
        ("紙1枚の厚さ", f"{K['PAPER']}mm", "設定（めやす）"),
        ("名前1人ぶんのデータ量", f"{K['B']}バイト（漢字4文字×3バイト）。1GB＝10億バイト", "設定（めやす）"),
        ("1年の長さ", f"{K['YD']}日", "設定（めやす）"),
    ]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return f'<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>値</th><th>出どころ</th></tr></thead><tbody>{body}</tbody></table></div>'


FAQ = [
    ("日本の全員の名前を読むのに、何年かかりますか？",
     f"1人につき{D['s']}秒、1日{D['hr']}時間のペースだと、約{READ_Y8:.1f}年です（自分のほかの{jp(NJ - 1)}人ぶん）。休まず24時間続けても約{READ_Y24:.1f}年かかります。"
     "秒数と1日の時間は、このページで決めた設定（めやす）で、スライダーで変えられます。"),
    ("全員が全員と自己紹介すると、何組になりますか？",
     f"人数を n とすると、組の数は n×(n−1)÷2 です。{K['CLASS']}人のクラスなら{pairs(K['CLASS'])}組、日本の全員（{jp(NJ)}人）なら約{jp(PAIRS_J)}組です。"
     "人数が2倍になると、組の数は約4倍になります。"),
    ("全員が同時に自己紹介を進めたら、早く終わりますか？",
     f"早くはなりますが、それでも長くかかります。2人組をどんどん入れかえても、1人は1回に1人としか話せないので、少なくとも（人数−1）回は相手を変えなければなりません。"
     f"日本の全員だと、1組{D['t']}秒・休みなしで約{PAR_Y24:.1f}年、1日{D['hr']}時間なら約{PAR_Y8:.0f}年です（設定のめやす）。"),
    ("人は、何人の顔や名前を覚えられますか？",
     f"イギリスの研究（2018年）は、人が知っている顔の数を平均で約{SRC['FACE']:,}と見つもりました。調べた{SRC['FACE_N']}人は全員、{SRC['FACE_LO']:,}〜{jp(SRC['FACE_HI'])}の間でした。"
     f"これは「顔」の数で、名前を言える数ではありません。日本の人口は、その約{NJ / SRC['FACE']:,.0f}倍です（このページで計算）。"),
    ("ダンバー数とは何ですか？",
     f"「人が安定した関係を続けられる相手は、だいたい{SRC['DUNBAR']}人まで」という考えで、イギリスの人類学者ダンバーの研究（1992年）がもとになっています。"
     "ただし2021年の論文は、同じ方法で計算し直すと数字のはばがとても広く、1つの数字に決めることはできないと報告しています。"),
    ("名簿にすると、どのくらいの大きさですか？",
     f"1ページに{K['L']}人、紙の両面に印刷すると、約{jp(PAGES_J)}ページ・紙は約{jp(SHEETS_J)}枚で、積むと約{HEIGHT_J:.0f}mの高さです（紙1枚{K['PAPER']}mmの設定）。"
     f"データにすると、名前1人ぶんを{K['B']}バイトとして約{GB_J:.2f}GBで、スマートフォンにも入る大きさです。覚えるのはむずかしくても、記録することはできます。"),
    ("毎日生まれる人がいても、追いつけますか？",
     f"2025年に日本で生まれた人は{SRC['BIRTH']:,}人で、1日あたり約{BORN_D:,.0f}人です（365日でわった数）。1人{D['s']}秒なら、新しく生まれた人の名前を読むだけで1日に約{BORN_D * D['s'] / 60:.0f}分かかります。"
     f"1日{D['hr']}時間読む設定では追いつけて、約{CU['years']:.1f}年で全員ぶんを読み終わります。1日に読める人数が、1日に生まれる人数より少ないと、いつまでも追いつけません。"),
]
REL = [("class-kumiawase", "🏫", "クラス分け組み合わせシミュレーター"), ("uwasa-kakusan", "🗣️", "噂が全員に届くまでシミュレーター"),
       ("same-class", "🎒", "好きな人と同じクラスになる確率"), ("suuji-kioku", "🔢", "数字記憶テスト"),
       ("tomodachi-kaisu", "🤝", "友達とあと何回会えるかシミュレーター"), ("kansen-agent", "🦠", "感染はこう広がる SIRシミュレーター")]
QUIZ = [
    ("問1　4人が、全員と1回ずつ自己紹介をすると、何組？", f"<b>{pairs(4)}組</b>。4×3÷2＝6です。"),
    (f"問2　{K['CLASS']}人のクラスでは、何組？", f"<b>{pairs(K['CLASS'])}組</b>。{K['CLASS']}×{K['CLASS'] - 1}÷2＝{pairs(K['CLASS'])}です。"),
    ("問3　人数が2倍になると、組の数はだいたい何倍？", f"<b>約4倍</b>。たとえば10人は{pairs(10)}組、20人は{pairs(20)}組です。"),
    ("問4　なぜ「×（人数−1）」のあとに「÷2」をするの？", "<b>AさんとBさん、BさんとAさんは同じ1組</b>だからです。全員が（人数−1）人と組むと数えると、どの組も2回ずつ数えてしまうので、2でわります。"),
    (f"問5　日本の全員の名前を、1人{D['s']}秒で休まず読むと、だいたい何年？", f"<b>約{READ_Y24:.1f}年</b>（{jp(NJ - 1)}人×{D['s']}秒。このページの設定のめやす）。"),
]

ARTICLE = f"""
<h2>結論：名前を「記録する」ことはできる。全員が「覚える」のは、時間がまったく足りない</h2>
<p>日本の全員が全員の名前を知るには、何が必要でしょうか。数字で確かめると、次のようになります（秒数などは、このページで決めた設定・めやすです）。</p>
<ul>
<li><b>読むだけで20年以上</b>：1人につき{D['s']}秒、1日{D['hr']}時間で、約{READ_Y8:.1f}年。休まず24時間でも約{READ_Y24:.1f}年。</li>
<li><b>自己紹介は約{jp(PAIRS_J)}組</b>：全員が全員と1回ずつ自己紹介すると、組の数は n×(n−1)÷2。全員が同時に進めても、1組{D['t']}秒・休みなしで約{PAR_Y24:.1f}年。</li>
<li><b>人が知っている顔は平均 約{SRC['FACE']:,}</b>：研究の見つもりです。日本の人口は、その約{NJ / SRC['FACE']:,.0f}倍です。</li>
<li><b>名簿なら作れる</b>：データにすると約{GB_J:.2f}GB。紙だと約{jp(PAGES_J)}ページです。</li>
<li><b>毎日、人は入れかわる</b>：1日に約{BORN_D:,.0f}人が生まれ、約{DIED_D:,.0f}人が亡くなっています（2025年の数を365日でわっためやす）。</li>
</ul>
<p>つまり、名前を名簿に<b>記録する</b>ことはできますが、1人の人が全員ぶんを<b>読んで覚える</b>のは、とてもむずかしいと言えます。</p>

<h2>このシミュレーターの使い方</h2>
<ul>
<li><b>人数をえらぶ</b>：「クラス」「小学校」「市」「日本」のボタンか、スライダーで人数を変えます。</li>
<li><b>点と線の絵を見る</b>：点は人、線は「おたがいの名前を知った」しるしです。はじめに、赤い点（あなた）が全員とつながり、そのあと全員どうしがつながっていきます。名前を多く知った点ほど、金色に光ります。</li>
<li><b>人数が多いとき</b>：全員はかけないので、点1つが何人ぶんかを、絵の右下に表示します。数字は、本当の人数で計算しています。</li>
<li><b>スライダー</b>：名前1人ぶんの秒数、1日に使う時間、自己紹介1組の秒数、名簿1ページの人数を変えられます。</li>
</ul>

<h2>① 名前を読む・聞くだけで何年かかる？</h2>
<p>総務省統計局の人口推計によると、日本の総人口は<b>{jp(NJ)}人</b>です（2026年11月1日現在の概算値）。自分のほかは{jp(NJ - 1)}人です。</p>
<p>1人の名前に{D['s']}秒かけると、{jp(NJ - 1)}人×{D['s']}秒＝{jp(READ_W)}秒。休まず続けて約{READ_Y24:.1f}年、1日{D['hr']}時間ずつなら約{READ_Y8:.1f}年です。1日{D['hr']}時間で読めるのは{PER_DAY:,.0f}人ぶんです。</p>
<p>これは、1回読むだけの時間です。覚えるために何回もくり返すと、その回数ぶん長くなります。</p>

<h2>② 全員が全員と自己紹介したら何組？ n×(n−1)÷2</h2>
<p>n人の中から2人をえらぶ組の数は、<b>n×(n−1)÷2</b> です。1人は、自分のほかの（n−1）人と組みます。それをn人ぶん数えると、同じ組を2回ずつ数えてしまうので、2でわります。</p>
{pair_table()}
<p>人数が2倍になると、組の数は約4倍になります。日本の全員（{jp(NJ)}人）では、<b>約{jp(PAIRS_J)}組</b>（くわしくは{PAIRS_J:,}組）です。1組{D['t']}秒で、1組ずつ順番に進めると、休みなしでも約{jp(SER_Y24)}年かかります。</p>
<h3>全員が同時に進めたら？</h3>
<p>全員が2人組になって、いっせいに自己紹介し、終わったら相手を変える方法を考えます。1人は1回に1人としか話せないので、全員と話すには、少なくとも（人数−1）回、相手を変えます。人数が偶数なら（人数−1）回、奇数なら（人数）回で、全部の組を1回ずつ作れることが分かっています（スポーツの総当たり戦の組み方と同じです）。</p>
<p>日本の全員だと、{jp(rounds(NJ))}回×{D['t']}秒で、休みなしで約{PAR_Y24:.1f}年、1日{D['hr']}時間なら約{PAR_Y8:.0f}年です。じっさいには、相手のいる場所まで動く時間もかかります。</p>

<h2>③ 人が覚えていられる顔や名前の数</h2>
<p>イギリスのヨーク大学などの研究（Jenkins ほか、2018年）は、人が知っている顔の数を調べました。{SRC['FACE_N']}人の参加者に、知っている人の顔を思い出してもらったり、有名人の写真を見て知っているか答えてもらったりして、<b>人が知っている顔は平均で約{SRC['FACE']:,}</b>と見つもりました。参加者は全員、{SRC['FACE_LO']:,}〜{jp(SRC['FACE_HI'])}の間で、人による差が大きいことも分かりました。</p>
<p>この数は「見て、知っている顔だと分かる」数で、名前を言える数ではありません。それでも、日本の人口{jp(NJ)}人は、{SRC['FACE']:,}の約{NJ / SRC['FACE']:,.0f}倍です（このページで計算）。{SRC['FACE']:,}人は、日本の人口の約{SRC['FACE'] / NJ * 100:.3f}%にあたります。</p>
<h3>ダンバー数（約{SRC['DUNBAR']}人）</h3>
<p>「人が安定した関係を続けられる相手は、だいたい{SRC['DUNBAR']}人まで」という考えは、<b>ダンバー数</b>とよばれています。イギリスの人類学者ダンバーが、サルのなかまの脳の大きさと群れの大きさの関係から、人の集団の大きさを見つもった研究（1992年）がもとです。</p>
<p>ただし、2021年に発表された論文（Lindenfors ほか）は、同じ考え方で計算し直すと、数字のはばがとても広くなり（95%信頼区間が2〜520など）、1つの数字に決めることはできない、と報告しています。約{SRC['DUNBAR']}人という数は、決まった上限ではなく、1つの考え方として見るのがよいでしょう。</p>

<h2>④ 名簿にしたら、何ページ・何GB？</h2>
<p>覚えるかわりに、名簿に書いておくことを考えます（下の数字は、このページの設定・めやすで計算しています）。</p>
<ul>
<li><b>紙の名簿</b>：1ページに{K['L']}人なら、{jp(NJ)}人で約{jp(PAGES_J)}ページ。両面に印刷して、紙は約{jp(SHEETS_J)}枚。紙1枚を{K['PAPER']}mmとすると、積んだ高さは約{HEIGHT_J:.0f}mです。</li>
<li><b>データの名簿</b>：名前1人ぶんを{K['B']}バイト（漢字4文字×3バイト）とすると、{jp(NJ)}人で約{GB_J:.2f}GB（1GB＝10億バイト）。スマートフォンにも入る大きさです。</li>
<li><b>全員が1つずつ持つと</b>：{GB_J:.2f}GB×{jp(NJ)}人で、約{jp(ALL_GB_J)}GBになります。</li>
</ul>
<p>名前を記録しておくことは、今の技術でできます。むずかしいのは、人が読んで覚えることのほうです。</p>

<h2>⑤ 毎日、生まれる人・亡くなる人がいる</h2>
<p>厚生労働省の人口動態統計（確定数）によると、2025年に日本で<b>生まれた人は{SRC['BIRTH']:,}人、亡くなった人は{SRC['DEATH']:,}人</b>で、人口は1年で{abs(SRC['NAT']):,}人へりました（自然増減数）。365日でわると、1日あたり約{BORN_D:,.0f}人が生まれ、約{DIED_D:,.0f}人が亡くなっています（わり算はこのページで行いました）。</p>
<ul>
<li>新しく生まれた人の名前を読むだけで、1日に約{BORN_D:,.0f}人×{D['s']}秒＝約{BORN_D * D['s'] / 60:.0f}分かかります。</li>
<li>1日{D['hr']}時間読むと、1日に{PER_DAY:,.0f}人ぶん読めます。生まれる人より多いので、少しずつ追いつけます。このページの計算では、約<b>{CU['years']:.1f}年</b>で全員ぶんを読み終わります（生まれる人・亡くなる人の数が、毎日同じだとしためやす）。人数が変わらないときの約{READ_Y8:.1f}年より少し短いのは、名前を読む前に亡くなる人がいて、読む相手がへるからです。</li>
<li>1日に読める人数が、1日に生まれる人数（約{BORN_D:,.0f}人）より少ないと、いつまでも追いつけません。たとえば1人10秒・1日1時間だと、1日に360人ぶんしか読めません。</li>
</ul>
<p>人口動態統計の数は、日本にいる日本人についての数です。人口推計の総人口には、日本に住む外国人もふくまれます。このページでは、単純にするために、そのまま組み合わせて計算しています。</p>

<h2>人数を変えると、どうなる？</h2>
<p>下の表は、名前1人ぶん{D['s']}秒・自己紹介1組{D['t']}秒・1日{D['hr']}時間（設定）のときの数字です。1日で終わるものは、かかる時間をそのまま書いています。</p>
{size_table()}
<ul>
<li><b>クラス（{K['CLASS']}人）</b>：設定です。全員の名前を読むのは1分もかかりません。自己紹介は{pairs(K['CLASS'])}組です。</li>
<li><b>小学校（{SCH}人）</b>：文部科学省の令和7年度学校基本統計（令和7年5月1日現在）の、小学校の児童数{SRC['SCH_P']:,}人を学校数{SRC['SCH_N']:,}校でわった、1校あたりの人数です（わり算はこのページで行いました）。組の数は{pairs(SCH):,}組になります。</li>
<li><b>市（{jp(SRC['CITY'])}人）</b>：地方自治法 第8条で、市になる要件の1つとして決められている「人口五万以上」の数です。組の数は約{jp(pairs(SRC['CITY']))}組になります。</li>
<li><b>日本（{jp(NJ)}人）</b>：総務省統計局の人口推計（2026年11月1日現在・概算値）です。</li>
</ul>

<h2>計算に使った数字と設定</h2>
{const_table()}
<p>「追いつけるか」の計算は、1日ごとに、まだ名前を知らない人の数 ＝ 前の日の数 ＋ 生まれた人 − 読んだ人 − 亡くなった人のうち、まだ知らなかった人、としてくり返しています。亡くなった人のうち、まだ知らなかった人の数は、そのときの「知らない人の割合」で分けています。人数を小さくしたときは、生まれる人・亡くなる人も、日本全体と同じ割合で小さくしています。{K['CMAX']}年たっても終わらないときは、追いつけないと表示します。</p>

<h2>たしかめクイズ</h2>
<div class="zn-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>名前を1回読む・聞く時間だけを数えています。覚えられるか、わすれるかは、計算に入れていません。</li>
<li>同じ名前の人がいることや、名前の長さのちがいは考えていません。</li>
<li>自己紹介では、相手のいる場所まで動く時間、ねる時間、食事の時間を入れていません（1日に使う時間のスライダーで、めやすを変えられます）。</li>
<li>生まれる人・亡くなる人の数は、2025年の数が毎日同じように続くとしています。じっさいの数は、年や季節で変わります。</li>
<li>絵の点と線は、ふんいきを伝えるための表現です。人数が多いときは、点1つが多くの人を表します。</li>
</ul>

<h2>まとめ：人数がふえると、「組の数」は人数よりずっと速くふえる</h2>
<p>{K['CLASS']}人のクラスなら、全員が全員の名前を知るのはむずかしくありません。でも、組の数は人数×(人数−1)÷2でふえるので、学校、市、日本と大きくなるにつれて、数は一気に大きくなります。日本の全員の名前は、名簿に記録することはできても、1人の人が読んで覚えるには、一生かかっても時間が足りません。だから社会には、名ふだ、名簿、名刺、自己紹介のように、「全員を覚えていなくてもこまらないしくみ」があるのだと考えられます。</p>
"""


def a(url): return f'<a href="{H.escape(url)}" target="_blank" rel="noopener">{H.escape(url)}</a>'


U = dict(
    jinsui="https://www.stat.go.jp/data/jinsui/new.html",
    doutai="https://www.mhlw.go.jp/toukei/saikin/hw/jinkou/kakutei25/index.html",
    gakkou="https://www.mext.go.jp/content/20251226-mxt_chousa01-000044291_01.pdf",
    gakkou_top="https://www.mext.go.jp/b_menu/toukei/chousa01/kihon/1267995.htm",
    jichi="https://laws.e-gov.go.jp/law/322AC0000000067",
    face="https://doi.org/10.1098/rspb.2018.1319",
    dunbar="https://doi.org/10.1016/0047-2484(92)90081-J",
    lind="https://doi.org/10.1098/rsbl.2021.0158",
)
REFS = [
    f"総務省統計局「人口推計（2026年6月確定値、2026年11月概算値）」（2026年11月20日公表） {a(U['jinsui'])} "
    f"（総人口：2026年11月1日現在の概算値 {jp(NJ)}人／2026年6月1日現在の確定値 1億2259万8千人。このページの計算には概算値を使用）",
    f"厚生労働省「令和7(2025)年 人口動態統計（確定数）の概況」（令和8年9月30日公表） {a(U['doutai'])} "
    f"（出生数 {SRC['BIRTH']:,}人／死亡数 {SRC['DEATH']:,}人／自然増減数 △{abs(SRC['NAT']):,}人）",
    f"文部科学省「令和7年度学校基本統計（学校基本調査の結果）確定値」（令和7年12月26日公表・令和7年5月1日現在） {a(U['gakkou'])} "
    f"（表1：小学校の学校数 {SRC['SCH_N']:,}校・在学者数 {SRC['SCH_P']:,}人）／調査のページ {a(U['gakkou_top'])}",
    f"地方自治法（昭和22年法律第67号）第8条第1項第1号「人口五万以上を有すること」 e-Gov 法令検索 {a(U['jichi'])}",
    f"Jenkins R, Dowsett AJ, Burton AM (2018) “How many faces do people know?” Proceedings of the Royal Society B 285(1888): 20181319. {a(U['face'])} "
    f"（人が知っている顔は平均 約{SRC['FACE']:,}。参加者{SRC['FACE_N']}人の全員が{SRC['FACE_LO']:,}〜{jp(SRC['FACE_HI'])}の間）",
    f"Dunbar RIM (1992) “Neocortex size as a constraint on group size in primates” Journal of Human Evolution 22(6): 469–493. {a(U['dunbar'])} （ダンバー数のもとになった研究）",
    f"Lindenfors P, Wartel A, Lind J (2021) “‘Dunbar’s number’ deconstructed” Biology Letters 17(5): 20210158. {a(U['lind'])} "
    f"（ダンバー数は約{SRC['DUNBAR']}人として広く知られているが、計算し直すと95%信頼区間が4〜520、2〜336などとても広く、1つの数字に決めることはできないという報告）",
    f"1日あたりの生まれる人・亡くなる人（約{BORN_D:,.0f}人・約{DIED_D:,.0f}人）、小学校1校あたりの児童数（{SCH}人）、組の数、かかる時間、名簿のページ数・高さ・データ量、追いつくまでの年数は、上の資料の数字と設定から、このページで計算したものです。",
    f"クラスの人数（{K['CLASS']}人）、名前1人ぶんの秒数、1日に使う時間、自己紹介1組の秒数、名簿1ページの人数、紙の厚さ、名前のデータ量、1年＝{K['YD']}日は、このページで決めた設定（めやす）です。",
]

STAGE = r"""
<style>
.panel h2.zn-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.zn-h:first-child{margin-top:0}
.zn-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:linear-gradient(135deg,#eef2ff,#fef9c3);border:1px solid #c7d2fe;border-radius:12px;padding:10px 14px;margin:12px 0 0;font-size:14px;line-height:1.6}
.zn-req b{font-size:12.5px;color:#3730a3;white-space:nowrap}
.zn-req span{font-weight:800;color:#1e1b4b;overflow-wrap:anywhere}
.zn-lead-note{font-size:13.5px;color:var(--ink);background:#eef2ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.7;overflow-wrap:anywhere}
#znWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #1e293b;background:#0b1026}
#znNet{display:block;width:100%;aspect-ratio:16/10}
.zn-hud{position:absolute;left:8px;top:8px;right:8px;color:#fff;pointer-events:none;line-height:1.3;text-shadow:0 1px 3px rgba(0,0,0,.7)}
.zn-hud small{display:block;font-size:12px;font-weight:800;color:#c7d2fe}
.zn-hud b{display:block;font-size:26px;font-weight:800;font-variant-numeric:tabular-nums;color:#fde68a;overflow-wrap:anywhere}
.zn-hud i{display:block;font-style:normal;font-size:12px;font-weight:700;color:#e2e8f0}
.zn-scale{position:absolute;right:8px;bottom:8px;left:8px;text-align:right;font-size:11.5px;font-weight:800;color:#e2e8f0;pointer-events:none;text-shadow:0 1px 3px rgba(0,0,0,.8)}
.zn-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.zn-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.zn-ctrl .btn{width:auto;padding:11px 16px;min-height:44px}
.zn-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.zn-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 12px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px}
.zn-chips button.on{background:#e0e7ff;border-color:#4338ca;color:#312e81}
.zn-chips button small{font-weight:700;color:var(--ink-2);margin-left:4px;font-size:11px}
.zn-sl{margin-top:12px}
.zn-sl label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:13.5px}
.zn-sl label b{font-size:16px;color:#4338ca;font-variant-numeric:tabular-nums;text-align:right;white-space:nowrap}
.zn-sl input[type=range]{width:100%;height:34px;accent-color:#4338ca}
.zn-sl p{font-size:12px;color:var(--ink-2);margin:0}
.zn-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin:12px 0 0}
.zn-sum div{background:#eef2ff;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.zn-sum.zn-warm div{background:#fef9c3}
.zn-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700;line-height:1.45}
.zn-sum b{display:block;font-size:18px;color:#312e81;font-variant-numeric:tabular-nums;line-height:1.35;margin:3px 0;overflow-wrap:anywhere}
.zn-sum.zn-warm b{color:#854d0e}
.zn-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.5;overflow-wrap:anywhere}
.zn-note{font-size:13.5px;color:var(--ink);background:#eef2ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7;overflow-wrap:anywhere}
.zn-cv{display:block;width:100%;border-radius:14px;border:1px solid var(--line);background:#fbfbfe}
#znBar{aspect-ratio:16/8.4}
#znCatch{aspect-ratio:16/7.6}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:540px}
.zn-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.zn-quiz summary{cursor:pointer;font-weight:700}
.zn-quiz p{margin:8px 0 2px}
@media (max-width:760px){.zn-sum{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#znNet{aspect-ratio:1/1.12}#znBar{aspect-ratio:1/1.08}#znCatch{aspect-ratio:4/3.3}.zn-sum b{font-size:16px}.zn-hud b{font-size:21px}.zn-ctrl .btn{padding:11px 13px}.zn-chips button{padding:8px 10px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="zn-h">① 人数をえらんで、点と線がつながるのを見る</h2>
    <div id="znWrap">
      <canvas id="znNet" aria-label="人を表す点がふえて、名前を知ったしるしの線でつながっていく絵。はじめに赤い点（あなた）が全員とつながり、そのあと全員どうしがつながります"></canvas>
      <div class="zn-hud"><small id="hudT"></small><b id="hudN"></b><i id="hudS"></i></div>
      <div class="zn-scale" id="hudScale"></div>
    </div>
    <p class="zn-hint">点＝人、線＝「おたがいの名前を知った」しるしです。<b>赤い点（あなた）</b>が全員とつながったあと、全員どうしがつながっていきます。名前を多く知った点ほど<b>金色</b>に光ります。</p>
    <div class="zn-chips" id="znPre" role="group" aria-label="人数をえらぶ"></div>
    <div class="zn-sl">
      <label for="znN"><span>👥 人数（自由に変える）</span><b id="znNV"></b></label>
      <input type="range" id="znN" min="0" max="1000" step="1" value="0" aria-label="人数">
    </div>
    <div class="zn-ctrl">
      <button class="btn btn-primary" id="znPlay" type="button">↻ もう一度つなぐ</button>
      <button class="btn btn-ghost" id="znPause" type="button" aria-pressed="false">⏸ 止める</button>
    </div>

    <div class="zn-sum">
      <div><span>あなたが全員の名前を読む</span><b id="rRead"></b><small id="rReadS"></small></div>
      <div><span>全員が全員と自己紹介（組の数）</span><b id="rPairs"></b><small id="rPairsS"></small></div>
      <div><span>全員が同時に進めて終わるまで</span><b id="rPar"></b><small id="rParS"></small></div>
      <div><span>1組ずつ順番に進めると</span><b id="rSer"></b><small id="rSerS"></small></div>
    </div>
    <div class="zn-sl">
      <label for="znS"><span>🗣 名前1人ぶんにかける時間（設定）</span><b id="znSV"></b></label>
      <input type="range" id="znS" aria-label="名前1人ぶんにかける秒数">
    </div>
    <div class="zn-sl">
      <label for="znH"><span>⏰ 1日に使う時間（設定）</span><b id="znHV"></b></label>
      <input type="range" id="znH" aria-label="1日に使う時間">
    </div>
    <div class="zn-sl">
      <label for="znT"><span>🤝 自己紹介1組にかける時間（設定）</span><b id="znTV"></b></label>
      <input type="range" id="znT" aria-label="自己紹介1組にかける秒数">
    </div>
    <p class="zn-note" id="znNote" aria-live="polite"></p>

    <h2 class="zn-h">② 人が知っている顔の数と、くらべる</h2>
    <canvas class="zn-cv" id="znBar" aria-label="人が知っている顔の数（平均 約5,000）やダンバー数（約150人）と、クラス・小学校・市・日本の人数をくらべる横ぼうグラフ。目もりは10倍ずつ"></canvas>
    <p class="zn-note" id="znBarNote"></p>
    <p class="zn-hint">※ 目もりは1つ進むと10倍です。「知っている顔」は研究の見つもり（平均 約5,000、参加者は1,000〜1万）で、名前を言える数ではありません。ダンバー数（約150人）は、はばが広く1つの数字に決められないという報告もあります。</p>

    <h2 class="zn-h">③ 名簿にしたら（設定のめやす）</h2>
    <div class="zn-sum zn-warm">
      <div><span>ページ数</span><b id="rPage"></b><small id="rPageS"></small></div>
      <div><span>紙を積んだ高さ</span><b id="rHigh"></b><small id="rHighS"></small></div>
      <div><span>データの大きさ</span><b id="rGB"></b><small id="rGBS"></small></div>
      <div><span>全員が1つずつ持つと</span><b id="rAll"></b><small id="rAllS"></small></div>
    </div>
    <div class="zn-sl">
      <label for="znL"><span>📖 名簿1ページの人数（設定）</span><b id="znLV"></b></label>
      <input type="range" id="znL" aria-label="名簿1ページの人数">
    </div>

    <h2 class="zn-h">④ 毎日生まれる人・亡くなる人がいても、追いつける？</h2>
    <canvas class="zn-cv" id="znCatch" aria-label="まだ名前を知らない人の数が、年がたつにつれてどうへるかの折れ線グラフ。生まれる人・亡くなる人を入れた線と、入れない線をくらべます"></canvas>
    <div class="zn-sum">
      <div><span>全員ぶん読み終わるまで</span><b id="rCu"></b><small id="rCuS"></small></div>
      <div><span>1日に読める人数</span><b id="rPer"></b><small id="rPerS"></small></div>
      <div><span>1日に生まれる人</span><b id="rBorn"></b><small id="rBornS"></small></div>
      <div><span>1日に亡くなる人</span><b id="rDied"></b><small id="rDiedS"></small></div>
    </div>
    <p class="zn-note" id="znCuNote"></p>
    <p class="zn-hint">※ 上の「名前1人ぶんにかける時間」と「1日に使う時間」のスライダーで変わります。生まれる人・亡くなる人は、2025年の日本の数を365日でわり、えらんだ人数に合わせて同じ割合で小さくしています（めやす）。</p>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
(() => {
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const TAU = Math.PI * 2;
  const RM = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);   // 動きを減らす設定
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';

  // ---------- 出どころのある数字（src）と設定（k）。Python 側と同じもの ----------
  const CFG = /*CFG*/;
  const S = CFG.src, K = CFG.k, PRE = CFG.pre, NJ = S.POP;
  const st = { n: NJ, s: K.S, hr: K.HR, t: K.T, L: K.L, pause: false };

  // ---------- 計算 ----------
  function pairs(n) { n = Math.floor(n); return n < 2 ? 0 : (n % 2 === 0 ? (n / 2) * (n - 1) : n * ((n - 1) / 2)); }   // n(n-1)/2
  function rounds(n) { n = Math.floor(n); return n < 2 ? 0 : (n % 2 === 0 ? n - 1 : n); }   // 全員が同時に進めるときの回数
  function readSec(n, s) { return Math.max(0, Math.floor(n) - 1) * s; }
  function calSec(work, hr) { return work <= hr * 3600 ? work : work * 24 / hr; }   // 1日 hr 時間ずつやったとき、終わるまでの時間
  function catchUp(n, s, hr, keep) {
    const c = hr * 3600 / s, sc = n / NJ, b = S.BIRTH / K.YD * sc, d = S.DEATH / K.YD * sc, mx = K.CMAX * K.YD;
    let P = n, U = n - 1, day = 0; const pts = keep ? [[0, U]] : null;
    while (U > 0 && day < mx && P > 1) {
      const du = b - c - d * (U / P);
      if (U + du <= 0) { day += U / (-du); U = 0; break; }
      U += du; P += b - d; day += 1;
      if (pts && day % 30 === 0) pts.push([day, U]);
    }
    if (pts) pts.push([day, U]);
    return { ok: U <= 0, days: day, years: day / K.YD, perDay: c, born: b, died: d, bornMin: b * s / 60, left: U, pts };
  }
  function calc(o) {
    const p = Object.assign({}, st, o || {}), n = Math.floor(p.n);
    const readW = readSec(n, p.s), pr = pairs(n), parW = rounds(n) * p.t, serW = pr * p.t;
    const pages = Math.ceil(n / p.L), sheets = Math.ceil(pages / 2), bytes = n * K.B;
    return { n, others: n - 1, readWork: readW, readCal: calSec(readW, p.hr), read24: readW, pairs: pr, rounds: rounds(n), parWork: parW, parCal: calSec(parW, p.hr), serWork: serW, serCal: calSec(serW, p.hr),
      pages, sheets, heightM: sheets * K.PAPER / 1000, bytes, gb: bytes / 1e9, allGb: bytes * n / 1e9, faceRatio: n / S.FACE, facePct: S.FACE / n * 100, perDay: p.hr * 3600 / p.s };
  }

  // ---------- 数字の書き方 ----------
  const UNIT = [['京', 1e16], ['兆', 1e12], ['億', 1e8], ['万', 1e4], ['', 1]];
  function jp(n) {   // 整数を 京・兆・億・万 で（上から2つの単位まで・四捨五入）
    n = Math.round(n); if (!isFinite(n)) return '—'; if (n < 10000) return n.toLocaleString('ja-JP');
    let i = UNIT.findIndex(u => n >= u[1]); const v2 = UNIT[i + 1][1];
    n = Math.round(n / v2) * v2; i = UNIT.findIndex(u => n >= u[1]);
    const a = Math.floor(n / UNIT[i][1]), b = Math.floor((n - a * UNIT[i][1]) / UNIT[i + 1][1]);
    return a.toLocaleString('ja-JP') + UNIT[i][0] + (b ? b.toLocaleString('ja-JP') + UNIT[i + 1][0] : '');
  }
  function dur(sec) {
    if (!isFinite(sec)) return '—';
    if (sec < 60) return (sec < 10 ? sec.toFixed(1) : sec.toFixed(0)) + '秒';
    if (sec < 3600) return Math.floor(sec / 60) + '分' + Math.floor(sec % 60) + '秒';
    if (sec < 86400) return Math.floor(sec / 3600) + '時間' + Math.floor(sec % 3600 / 60) + '分';
    const d = sec / 86400; if (d < K.YD) return (d < 10 ? d.toFixed(1) : d.toFixed(0)) + '日';
    const y = d / K.YD; return y < 100 ? y.toFixed(1) + '年' : jp(y) + '年';
  }
  const yak = n => (n > 10000 ? '約' : '');
  function lenTxt(m) { return m < 0.01 ? (m * 1000).toFixed(1) + 'mm' : m < 1 ? (m * 100).toFixed(1) + 'cm' : m < 1000 ? m.toFixed(1) + 'm' : (m / 1000).toFixed(1) + 'km'; }
  function byteTxt(b) { return b < 1e3 ? b.toFixed(0) + 'バイト' : b < 1e6 ? (b / 1e3).toFixed(1) + 'KB' : b < 1e9 ? (b / 1e6).toFixed(1) + 'MB' : b < 1e13 ? (b / 1e9).toFixed(2) + 'GB' : '約' + jp(b / 1e9) + 'GB'; }

  // ---------- キャンバスの大きさ ----------
  function fit(c) { const r = c.getBoundingClientRect(), d = Math.min(2, window.devicePixelRatio || 1), w = Math.max(2, Math.round(r.width * d)), h = Math.max(2, Math.round(r.height * d)); if (c.width !== w || c.height !== h) { c.width = w; c.height = h; return true; } return false; }

  // ---------- ① 点と線 ----------
  const cv = $('znNet'), cx = cv.getContext('2d'), lay = document.createElement('canvas'), lx = lay.getContext('2d');
  let net = null, sparks = [], twT = 0;
  function buildNet() {
    const n = Math.floor(st.n), small = cv.clientWidth < 520, cap = small ? K.CAP_S : K.CAP_L;
    const M = Math.min(n, cap), ring = M <= K.RING, L = M * (M - 1) / 2, r = rng(n * 7 + M);
    const px = new Float32Array(M), py = new Float32Array(M);
    for (let i = 0; i < M; i++) {
      if (ring) { const a = -Math.PI / 2 + i / M * TAU; px[i] = Math.cos(a); py[i] = Math.sin(a); }
      else { const rr = Math.sqrt((i + .35) / M), a = i * 2.399963; px[i] = rr * Math.cos(a); py[i] = rr * Math.sin(a); }
    }
    const A = new Uint16Array(L), B = new Uint16Array(L); let k = 0;
    for (let j = 1; j < M; j++) { A[k] = 0; B[k] = j; k++; }
    const k0 = k;
    for (let i = 1; i < M; i++) for (let j = i + 1; j < M; j++) { A[k] = i; B[k] = j; k++; }
    for (let i = L - 1; i > k0; i--) { const j = k0 + Math.floor(r() * (i - k0 + 1)); let t = A[i]; A[i] = A[j]; A[j] = t; t = B[i]; B[i] = B[j]; B[j] = t; }
    const T0 = clamp(M * .012, .5, 1.6), T1 = M > 1 ? clamp((M - 1) * .05, 1.2, 3.2) : 0, T2 = L > M - 1 ? clamp((L - (M - 1)) / 260, 2.5, 11) : 0;
    net = { n, M, ring, L, px, py, A, B, deg: new Uint16Array(M), drawn: 0, t: 0, T0, T1, T2, done: false, per: n / M };
    sparks = []; clearLayer();
    if (RM) { net.t = T0 + T1 + T2 + 1; }
    hudKey = '';
  }
  function geo() { const W = cv.width, H = cv.height, top = H * .17; const R = Math.min(W * .46, (H - top) * .47); return { W, H, cx0: W / 2, cy0: top + (H - top) * .5, R, d: W / Math.max(1, cv.clientWidth) }; }
  function clearLayer() { lay.width = cv.width; lay.height = cv.height; lx.clearRect(0, 0, lay.width, lay.height); }
  function strokeLine(i, g) {
    const a = net.A[i], b = net.B[i], you = a === 0, M = net.M;
    lx.globalCompositeOperation = 'lighter'; lx.lineWidth = (you ? 1.3 : 1) * g.d;
    lx.strokeStyle = you ? `rgba(253,186,116,${clamp(14 / M, .16, .6)})` : `rgba(129,140,248,${clamp(7.5 / M, .022, .34)})`;
    lx.beginPath(); lx.moveTo(g.cx0 + net.px[a] * g.R, g.cy0 + net.py[a] * g.R); lx.lineTo(g.cx0 + net.px[b] * g.R, g.cy0 + net.py[b] * g.R); lx.stroke();
  }
  function relayer() { clearLayer(); const g = geo(); for (let i = 0; i < net.drawn; i++) strokeLine(i, g); }
  const easeOut = t => 1 - Math.pow(1 - t, 2.2), easeIO = t => t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
  let hudKey = '';
  function drawNet(dt) {
    if (fit(cv) || lay.width !== cv.width || lay.height !== cv.height) relayer();
    const g = geo(), N = net, M = N.M;
    if (!st.pause) N.t += dt;
    const first = M - 1, p1 = N.T1 ? clamp((N.t - N.T0) / N.T1, 0, 1) : 1, p2 = N.T2 ? clamp((N.t - N.T0 - N.T1 - .5) / N.T2, 0, 1) : (p1 >= 1 ? 1 : 0);
    const target = Math.min(N.L, Math.floor(easeOut(p1) * first) + Math.floor(easeIO(p2) * (N.L - first)));
    while (N.drawn < target) {
      const i = N.drawn; strokeLine(i, g); N.deg[N.A[i]]++; N.deg[N.B[i]]++;
      if (!RM && (target - i <= 14 || i < first)) sparks.push({ a: N.A[i], b: N.B[i], life: 1, you: i < first });
      N.drawn++;
    }
    N.done = N.drawn >= N.L && p2 >= 1;
    if (N.done && !RM && !st.pause && M > 1) { twT -= dt; if (twT <= 0) { twT = .09; const a = Math.floor(Math.random() * M); let b = Math.floor(Math.random() * M); if (b === a) b = (a + 1) % M; sparks.push({ a, b, life: 1, you: a === 0 || b === 0 }); } }
    if (sparks.length > 90) sparks.splice(0, sparks.length - 90);
    // 背景
    const bg = cx.createRadialGradient(g.cx0, g.cy0, g.R * .1, g.cx0, g.cy0, Math.max(g.W, g.H) * .75);
    bg.addColorStop(0, '#1b2457'); bg.addColorStop(.6, '#0f1638'); bg.addColorStop(1, '#070a1c');
    cx.globalCompositeOperation = 'source-over'; cx.fillStyle = bg; cx.fillRect(0, 0, g.W, g.H);
    // 線の層
    cx.globalCompositeOperation = 'lighter'; cx.drawImage(lay, 0, 0);
    // 新しくつながった線（光がはしる）
    for (const s of sparks) {
      if (!st.pause) s.life -= dt * 1.7;
      if (s.life <= 0) continue;
      const x1 = g.cx0 + N.px[s.a] * g.R, y1 = g.cy0 + N.py[s.a] * g.R, x2 = g.cx0 + N.px[s.b] * g.R, y2 = g.cy0 + N.py[s.b] * g.R, q = 1 - s.life;
      cx.strokeStyle = s.you ? `rgba(253,224,71,${s.life * .75})` : `rgba(199,210,254,${s.life * .6})`; cx.lineWidth = 1.6 * g.d;
      cx.beginPath(); cx.moveTo(x1, y1); cx.lineTo(x2, y2); cx.stroke();
      const hx = lerp(x1, x2, clamp(q * 1.4, 0, 1)), hy = lerp(y1, y2, clamp(q * 1.4, 0, 1));
      cx.fillStyle = `rgba(255,255,255,${s.life})`; cx.beginPath(); cx.arc(hx, hy, 2.6 * g.d, 0, TAU); cx.fill();
    }
    sparks = sparks.filter(s => s.life > 0);
    // 点（人）
    cx.globalCompositeOperation = 'source-over';
    const rd = clamp(g.R * (N.ring ? 2.4 / Math.max(8, M) : 0.46 / Math.sqrt(M)), 1.9 * g.d, 11 * g.d), shown = RM ? M : Math.min(M, Math.floor(N.t / N.T0 * M) + 1);
    for (let i = shown - 1; i >= 0; i--) {
      const x = g.cx0 + N.px[i] * g.R, y = g.cy0 + N.py[i] * g.R, f = M > 1 ? N.deg[i] / (M - 1) : 0;
      const born = RM ? 1 : clamp((N.t - i / M * N.T0) / .25, 0, 1), pop = born < 1 ? 1 + (1 - born) * .9 : 1, r0 = rd * pop * (i === 0 ? 1.45 : 1);
      if (i === 0) {
        const pu = RM ? .5 : (Math.sin(N.t * 3.2) * .5 + .5);
        cx.strokeStyle = `rgba(251,113,133,${.55 - pu * .35})`; cx.lineWidth = 1.5 * g.d; cx.beginPath(); cx.arc(x, y, r0 + (3 + pu * 6) * g.d, 0, TAU); cx.stroke();
        cx.fillStyle = '#fb7185'; cx.beginPath(); cx.arc(x, y, r0, 0, TAU); cx.fill();
        cx.fillStyle = '#fff'; cx.beginPath(); cx.arc(x - r0 * .28, y - r0 * .3, r0 * .3, 0, TAU); cx.fill();
      } else {
        const cr = Math.round(lerp(148, 253, f)), cg = Math.round(lerp(163, 224, f)), cb = Math.round(lerp(214, 71, f));
        if (f > .02) { cx.fillStyle = `rgba(253,224,71,${(.05 + f * .2) * (N.ring ? 1 : .5)})`; cx.beginPath(); cx.arc(x, y, r0 * (1.6 + f * (N.ring ? 1.3 : .7)), 0, TAU); cx.fill(); }
        cx.fillStyle = `rgb(${cr},${cg},${cb})`; cx.beginPath(); cx.arc(x, y, r0, 0, TAU); cx.fill();
      }
    }
    if (M >= 1 && shown >= 1) {
      const x = g.cx0 + N.px[0] * g.R, y = g.cy0 + N.py[0] * g.R, fs = 12 * g.d;
      cx.font = `800 ${fs}px ${FONT}`; cx.textAlign = 'center'; cx.textBaseline = 'bottom'; cx.lineWidth = 3 * g.d; cx.strokeStyle = 'rgba(7,10,28,.85)'; cx.fillStyle = '#fecdd3';
      const ty = y - rd * 1.45 - 5 * g.d; cx.strokeText('あなた', x, ty); cx.fillText('あなた', x, ty);
    }
    // HUD
    const ph = N.drawn < first || first === 0 ? 1 : 2, f1 = first ? Math.min(1, N.drawn / first) : 1, f2 = N.L > first ? (N.drawn - first) / (N.L - first) : 1;
    const pr = pairs(N.n), others = N.n - 1;
    let t, b, s;
    if (N.n < 2) { t = 'ひとりだけ'; b = '0組'; s = '相手がいません'; }
    else if (ph === 1) { t = '① あなたが、全員の名前を知っていく'; b = jp(Math.round(others * f1)) + '人'; s = `ぜんぶで ${jp(others)}人（自分のほか）`; }
    else { const cur = N.done ? pr : Math.round(others + (pr - others) * clamp(f2, 0, 1)); t = N.done ? '② 全員が、全員の名前を知った！' : '② 全員が、全員と自己紹介していく'; b = (N.done ? yak(pr) : '') + jp(cur) + '組'; s = `ぜんぶで ${yak(pr)}${jp(pr)}組`; }
    const key = t + b + s;
    if (key !== hudKey) { hudKey = key; $('hudT').textContent = t; $('hudN').textContent = b; $('hudS').textContent = s; $('hudScale').textContent = N.per > 1.0001 ? `点1つ＝約${jp(+N.per.toPrecision(3))}人ぶん（点は${M}こ）` : `点1つ＝1人（${M}人）`; }
  }

  // ---------- ② 知っている顔の数とくらべる（目もりは10倍ずつ） ----------
  const bcv = $('znBar'), bx = bcv.getContext('2d'); let barA = 0, barDirty = true;
  function drawBar() {
    fit(bcv); const W = bcv.width, H = bcv.height, d = W / Math.max(1, bcv.clientWidth), c = bx;
    c.clearRect(0, 0, W, H); c.fillStyle = '#fbfbfe'; c.fillRect(0, 0, W, H);
    const rows = [
      { l: `ダンバー数：約${S.DUNBAR}人`, v: S.DUNBAR, col: '#a78bfa' },
      { l: `知っている顔：平均 約${S.FACE.toLocaleString('ja-JP')}（研究）`, v: S.FACE, lo: S.FACE_LO, hi: S.FACE_HI, col: '#2dd4bf' },
      { l: `👉 いまの人数：${jp(st.n)}人`, v: st.n, col: '#f59e0b', me: true },
    ].concat(PRE.map(p => ({ l: `${p.e} ${p.n}：${jp(p.v)}人`, v: p.v, col: '#94a3b8' })));
    const padL = 10 * d, padR = 14 * d, top = 8 * d, bot = 26 * d, x0 = padL, x1 = W - padR, DEC = 9;
    const X = v => x0 + (x1 - x0) * clamp(Math.log10(Math.max(1, v)) / DEC, 0, 1);
    const rh = (H - top - bot) / rows.length, fs = clamp(rh * .36, 10.5 * d, 14 * d), bh = clamp(rh * .34, 6 * d, 16 * d);
    c.textBaseline = 'middle';
    const TK = ['1', '10', '100', '1,000', '1万', '10万', '100万', '1000万', '1億', '10億'];
    for (let i = 0; i <= DEC; i++) {
      const x = X(Math.pow(10, i)); c.strokeStyle = '#e5e7eb'; c.lineWidth = 1 * d; c.beginPath(); c.moveTo(x, top); c.lineTo(x, H - bot); c.stroke();
      if (W / d > 560 || i % 2 === 0) { c.fillStyle = '#64748b'; c.font = `700 ${10.5 * d}px ${FONT}`; c.textAlign = i === 0 ? 'left' : i === DEC ? 'right' : 'center'; c.fillText(TK[i] + (i === DEC ? '人' : ''), x, H - bot + 12 * d); }
    }
    const e = easeOut(clamp(barA, 0, 1));
    rows.forEach((r, i) => {
      const y = top + rh * i, ty = y + rh * .3, by = y + rh * .62, xe = lerp(x0, X(r.v), e);
      c.font = `${r.me ? 800 : 700} ${fs}px ${FONT}`; c.textAlign = 'left'; c.fillStyle = r.me ? '#92400e' : '#1f2937'; c.fillText(r.l, x0 + 2 * d, ty);
      c.fillStyle = '#eef2f7'; rr(c, x0, by, x1 - x0, bh, bh / 2); c.fill();
      c.fillStyle = r.col; rr(c, x0, by, Math.max(bh, xe - x0), bh, bh / 2); c.fill();
      if (r.lo) { const xa = lerp(x0, X(r.lo), e), xb = lerp(x0, X(r.hi), e), ym = by + bh / 2; c.strokeStyle = '#0f766e'; c.lineWidth = 2 * d; c.beginPath(); c.moveTo(xa, ym); c.lineTo(xb, ym); c.moveTo(xa, by - 2 * d); c.lineTo(xa, by + bh + 2 * d); c.moveTo(xb, by - 2 * d); c.lineTo(xb, by + bh + 2 * d); c.stroke(); }
      if (r.me) { c.fillStyle = '#b45309'; c.beginPath(); c.arc(xe, by + bh / 2, bh * .75, 0, TAU); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.arc(xe, by + bh / 2, bh * .3, 0, TAU); c.fill(); }
    });
  }
  function rr(c, x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }

  // ---------- ④ 追いつけるか ----------
  const ccv = $('znCatch'), ccx = ccv.getContext('2d'); let cu = null, cuT = 0;
  function drawCatch(dt) {
    fit(ccv); const W = ccv.width, H = ccv.height, d = W / Math.max(1, ccv.clientWidth), c = ccx;
    c.clearRect(0, 0, W, H); c.fillStyle = '#fbfbfe'; c.fillRect(0, 0, W, H);
    if (!cu) return;
    const padL = 12 * d, padR = 14 * d, top = 30 * d, bot = 30 * d, x0 = padL, x1 = W - padR, y0 = H - bot, y1 = top;
    const U0 = Math.max(1, st.n - 1), plainDays = U0 / cu.perDay, maxD = Math.max(cu.days, cu.ok ? plainDays : 0) * 1.08 || 1;
    let maxU = U0; for (const p of cu.pts) if (p[1] > maxU) maxU = p[1];
    const X = dd => x0 + (x1 - x0) * dd / maxD, Y = u => y0 - (y0 - y1) * u / (maxU * 1.04);
    // 目もり
    c.strokeStyle = '#e5e7eb'; c.lineWidth = 1 * d; c.fillStyle = '#64748b'; c.font = `700 ${10.5 * d}px ${FONT}`; c.textBaseline = 'top';
    const unitY = maxD >= K.YD * 2, span = unitY ? maxD / K.YD : maxD, stepRaw = span / 5, pw = Math.pow(10, Math.floor(Math.log10(stepRaw || 1))), step = [1, 2, 5, 10].map(m => m * pw).find(v => v >= stepRaw) || pw;
    if (maxD >= 1) for (let v = 0; v <= span + 1e-9; v += step) { const x = X(unitY ? v * K.YD : v); c.beginPath(); c.moveTo(x, y1); c.lineTo(x, y0); c.stroke(); c.textAlign = v === 0 ? 'left' : 'center'; c.fillText((+v.toFixed(6)).toLocaleString('ja-JP') + (unitY ? '年' : '日'), x, y0 + 6 * d); }
    c.strokeStyle = '#94a3b8'; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y0); c.stroke();
    c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillStyle = '#334155'; c.font = `800 ${11.5 * d}px ${FONT}`;
    c.fillText('まだ名前を知らない人', x0, 12 * d);
    // 生まれる人・亡くなる人を入れない線
    c.setLineDash([5 * d, 4 * d]); c.strokeStyle = '#94a3b8'; c.lineWidth = 2 * d; c.beginPath(); c.moveTo(X(0), Y(U0)); c.lineTo(X(Math.min(plainDays, maxD)), Y(Math.max(0, U0 - cu.perDay * Math.min(plainDays, maxD)))); c.stroke(); c.setLineDash([]);
    // 入れた線
    const gr = c.createLinearGradient(0, y1, 0, y0); gr.addColorStop(0, 'rgba(99,102,241,.28)'); gr.addColorStop(1, 'rgba(99,102,241,.03)');
    c.beginPath(); c.moveTo(X(0), y0); for (const p of cu.pts) c.lineTo(X(p[0]), Y(p[1])); c.lineTo(X(cu.pts[cu.pts.length - 1][0]), y0); c.closePath(); c.fillStyle = gr; c.fill();
    c.beginPath(); cu.pts.forEach((p, i) => i ? c.lineTo(X(p[0]), Y(p[1])) : c.moveTo(X(p[0]), Y(p[1]))); c.strokeStyle = cu.ok ? '#4f46e5' : '#dc2626'; c.lineWidth = 2.6 * d; c.stroke();
    // 動く点
    if (!RM && !st.pause) cuT = (cuT + dt / 5) % 1.25;
    const q = RM ? 1 : clamp(cuT, 0, 1), dd = q * cu.days; let u = cu.pts[cu.pts.length - 1][1];
    for (let i = 1; i < cu.pts.length; i++) if (cu.pts[i][0] >= dd) { const a = cu.pts[i - 1], b = cu.pts[i]; u = lerp(a[1], b[1], b[0] > a[0] ? (dd - a[0]) / (b[0] - a[0]) : 1); break; }
    c.fillStyle = 'rgba(253,224,71,.4)'; c.beginPath(); c.arc(X(dd), Y(u), 9 * d, 0, TAU); c.fill(); c.fillStyle = '#f59e0b'; c.beginPath(); c.arc(X(dd), Y(u), 4.5 * d, 0, TAU); c.fill();
    // はんれい
    c.font = `700 ${10.5 * d}px ${FONT}`; c.textAlign = 'right'; c.fillStyle = cu.ok ? '#4338ca' : '#b91c1c'; c.fillText('━ 生まれる人・亡くなる人あり', x1, 10 * d); c.fillStyle = '#64748b'; c.fillText('┅ なし（人数が変わらないとき）', x1, 23 * d);
  }

  // ---------- 文字の表示 ----------
  let domDirty = true;
  function setT(id, s) { const e = $(id); if (e.textContent !== s) e.textContent = s; }
  function renderDom() {
    const r = calc(), n = r.n, hrTxt = `1日${st.hr}時間`;
    setT('znNV', jp(n) + '人'); setT('znSV', st.s + '秒'); setT('znHV', st.hr + '時間'); setT('znTV', st.t + '秒'); setT('znLV', st.L + '人');
    document.querySelectorAll('#znPre button').forEach(b => { const on = +b.dataset.v === n; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on ? 'true' : 'false'); });
    setT('rRead', dur(r.readCal)); setT('rReadS', `${jp(r.others)}人×${st.s}秒。${r.readWork > st.hr * 3600 ? `${hrTxt}ずつ。休まず続けると${dur(r.read24)}` : '1日で終わります'}`);
    setT('rPairs', yak(r.pairs) + jp(r.pairs) + '組'); setT('rPairsS', `${jp(n)}×${jp(r.others)}÷2`);
    setT('rPar', dur(r.parCal)); setT('rParS', `${jp(r.rounds)}回×${st.t}秒。${r.parWork > st.hr * 3600 ? `${hrTxt}ずつ。休まず続けると${dur(r.parWork)}` : '1日で終わります'}`);
    setT('rSer', dur(r.serCal)); setT('rSerS', `組の数×${st.t}秒。${r.serWork > st.hr * 3600 ? `${hrTxt}ずつ` : '1日で終わります'}`);
    const face = S.FACE;
    setT('znNote', n <= face
      ? `💡 ${jp(n)}人なら、全員の名前を読むのは${dur(r.readCal)}。自己紹介は${yak(r.pairs)}${jp(r.pairs)}組です。人が知っている顔の数（研究の平均 約${face.toLocaleString('ja-JP')}）より少ない人数です。`
      : `💡 ${jp(n)}人だと、名前を読むだけで${dur(r.readCal)}、自己紹介は${yak(r.pairs)}${jp(r.pairs)}組。人が知っている顔の数（研究の平均 約${face.toLocaleString('ja-JP')}）の約${jp(r.faceRatio)}倍の人数です。`);
    setT('znBarNote', n <= S.DUNBAR ? `👥 ${jp(n)}人は、ダンバー数（約${S.DUNBAR}人）より少ない人数です。`
      : n <= face ? `👥 ${jp(n)}人は、ダンバー数（約${S.DUNBAR}人）より多く、知っている顔の平均（約${face.toLocaleString('ja-JP')}）より少ない人数です。`
      : `👥 ${jp(n)}人は、知っている顔の平均（約${face.toLocaleString('ja-JP')}）の約${jp(r.faceRatio)}倍。${face.toLocaleString('ja-JP')}人は、全体の約${r.facePct < .01 ? r.facePct.toFixed(4) : r.facePct.toFixed(2)}%にあたります。`);
    setT('rPage', yak(r.pages) + jp(r.pages) + 'ページ'); setT('rPageS', `1ページ${st.L}人`);
    setT('rHigh', '約' + lenTxt(r.heightM)); setT('rHighS', `両面印刷で紙${jp(r.sheets)}枚×${K.PAPER}mm`);
    setT('rGB', byteTxt(r.bytes)); setT('rGBS', `1人${K.B}バイト（漢字4文字ぶん）`);
    setT('rAll', byteTxt(r.bytes * n)); setT('rAllS', `名簿のデータ×${jp(n)}人`);
    cu = catchUp(n, st.s, st.hr, true);
    const f1 = v => v >= 100 ? jp(v) : v >= 1 ? v.toFixed(0) : v >= .01 ? v.toFixed(2) : v.toFixed(4);
    setT('rCu', cu.ok ? dur(cu.days * 86400 < 86400 ? r.readWork : cu.days * 86400) : '追いつけない'); setT('rCuS', cu.ok ? `${hrTxt}ずつ読んだとき` : `${K.CMAX}年たっても、まだ約${jp(cu.left)}人`);
    setT('rPer', jp(cu.perDay) + '人'); setT('rPerS', `${st.hr}時間÷${st.s}秒`);
    setT('rBorn', '約' + f1(cu.born) + '人'); setT('rBornS', n === NJ ? `${S.BIRTH.toLocaleString('ja-JP')}人÷${K.YD}日（2025年）` : '日本と同じ割合のめやす');
    setT('rDied', '約' + f1(cu.died) + '人'); setT('rDiedS', n === NJ ? `${S.DEATH.toLocaleString('ja-JP')}人÷${K.YD}日（2025年）` : '日本と同じ割合のめやす');
    setT('znCuNote', cu.ok
      ? (cu.born >= 1 ? `📈 1日に約${f1(cu.born)}人が生まれます。その名前を読むだけで、1日に約${dur(cu.bornMin * 60)}。1日に読める${jp(cu.perDay)}人のほうが多いので、追いつけます。` : `📈 この人数だと、生まれる人は1日に1人より少ないので、すぐに追いつけます。`)
      : `⚠️ 1日に読めるのは${jp(cu.perDay)}人。1日に生まれる約${f1(cu.born)}人より少ないので、いつまでも追いつけません。`);
  }

  // ---------- そうさ ----------
  const LN0 = Math.log(2), LN1 = Math.log(NJ);
  const nToV = n => Math.round((Math.log(Math.max(2, n)) - LN0) / (LN1 - LN0) * 1000), vToN = v => v >= 1000 ? NJ : Math.round(Math.exp(lerp(LN0, LN1, v / 1000)));
  function setN(n, fromSlider) { st.n = clamp(Math.floor(n), 2, NJ); if (!fromSlider) $('znN').value = nToV(st.n); buildNet(); domDirty = true; barA = RM ? 1 : 0; barDirty = true; cuT = 0; }
  $('znPre').innerHTML = PRE.map(p => `<button type="button" data-v="${p.v}" aria-pressed="false">${p.e} ${p.n}<small>${jp(p.v)}人</small></button>`).join('');
  $('znPre').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setN(+b.dataset.v); });
  $('znN').addEventListener('input', e => setN(vToN(+e.target.value), true));
  function slider(id, key, min, max, step) { const e = $(id); e.min = min; e.max = max; e.step = step; e.value = st[key]; e.addEventListener('input', () => { st[key] = +e.value; domDirty = true; cuT = 0; }); }
  slider('znS', 's', K.S_MIN, K.S_MAX, K.S_STEP); slider('znH', 'hr', K.HR_MIN, K.HR_MAX, 1); slider('znT', 't', K.T_MIN, K.T_MAX, 1); slider('znL', 'L', K.L_MIN, K.L_MAX, K.L_STEP);
  $('znPlay').addEventListener('click', () => { st.pause = false; syncPause(); buildNet(); });
  function syncPause() { const b = $('znPause'); b.textContent = st.pause ? '▶ 動かす' : '⏸ 止める'; b.setAttribute('aria-pressed', st.pause ? 'true' : 'false'); }
  $('znPause').addEventListener('click', () => { st.pause = !st.pause; syncPause(); });
  let rsT = 0, lastW = 0;
  window.addEventListener('resize', () => { clearTimeout(rsT); rsT = setTimeout(() => { const w = cv.clientWidth; if ((w < 520) !== (lastW < 520)) buildNet(); lastW = w; barDirty = true; }, 150); });

  // ---------- シェア ----------
  function shareText() { const r = calc(); return `🧑‍🤝‍🧑 ${jp(r.n)}人の全員が、全員の名前を知るには？ 名前を読むだけで${dur(r.readCal)}（1人${st.s}秒・1日${st.hr}時間）、自己紹介は${yak(r.pairs)}${jp(r.pairs)}組！`; }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- はじめる ----------
  let last = 0;
  function loop(ts) {
    const dt = Math.min(.1, (ts - last) / 1000 || .016); last = ts;
    if (domDirty) { domDirty = false; renderDom(); barDirty = true; }
    drawNet(dt);
    if (barA < 1) { barA = Math.min(1, barA + dt / .7); barDirty = true; }
    if (barDirty || bcv.width !== Math.round(bcv.getBoundingClientRect().width * Math.min(2, window.devicePixelRatio || 1))) { barDirty = false; drawBar(); }
    drawCatch(dt);
    requestAnimationFrame(loop);
  }
  lastW = cv.clientWidth; fit(cv); $('znN').value = nToV(st.n); buildNet(); if (RM) barA = 1;
  requestAnimationFrame(loop);

  window.__t = {
    CFG,
    pairs, rounds, readSec, calSec, jp, dur,
    // calc({n, s, hr, t, L})：いまの設定に上書きして計算（画面は変えない）
    calc(o) { return calc(o); },
    // catchUp(n, s, hr)：生まれる人・亡くなる人がいても読み終わるか。{ok, days, years, perDay, born, died, bornMin, left}
    catchUp(n, s, hr) { const r = catchUp(n == null ? st.n : n, s == null ? st.s : s, hr == null ? st.hr : hr, false); delete r.pts; return r; },
    // set({n, s, hr, t, L, pause})：画面の設定を変える。n は 'class' 'school' 'city' 'japan' でもよい
    set(o) { o = o || {}; if (o.s != null) { st.s = clamp(+o.s, K.S_MIN, K.S_MAX); $('znS').value = st.s; } if (o.hr != null) { st.hr = clamp(+o.hr, K.HR_MIN, K.HR_MAX); $('znH').value = st.hr; } if (o.t != null) { st.t = clamp(+o.t, K.T_MIN, K.T_MAX); $('znT').value = st.t; } if (o.L != null) { st.L = clamp(+o.L, K.L_MIN, K.L_MAX); $('znL').value = st.L; }
      if (o.pause != null) { st.pause = !!o.pause; syncPause(); } if (o.n != null) { const p = PRE.find(q => q.id === o.n); setN(p ? p.v : +o.n); } domDirty = false; renderDom(); barDirty = true; return this.s; },
    // finish()：点と線のアニメを最後まで進める
    finish() { if (net) { net.t = net.T0 + net.T1 + net.T2 + 1; drawNet(0); } return this.s; },
    get s() { const r = calc(); return { n: st.n, sec: st.s, hours: st.hr, pairSec: st.t, perPage: st.L, pause: st.pause, reducedMotion: RM, dots: net ? net.M : 0, lines: net ? net.drawn : 0, linesAll: net ? net.L : 0, done: net ? net.done : false, calc: r, share: shareText() }; },
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


def build():
    url = f"{BASE}/sims/{SLUG}/"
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
    js = JS.replace("/*CFG*/", json.dumps(CFG, ensure_ascii=False, separators=(",", ":")))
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
    <p class="zn-req"><b>💌 リクエストから生まれました</b><span>「{esc(REQ)}」</span></p>
    <p class="lead">{esc(LEAD)}</p>
    <p class="zn-lead-note">{esc(NOTE)}</p>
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
    for s, _, _ in REL:
        assert os.path.isdir(os.path.join(ROOT, "sims", s)), f"関連シミュが見つかりません: {s}"
    out = os.path.join(ROOT, "sims", SLUG, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    io.open(out, "w", encoding="utf-8", newline="\n").write(build())
    print("wrote", out)
    print(f"  日本 {NJ:,}人 / 読む {READ_Y8:.2f}年（8h）・{READ_Y24:.2f}年（24h） / 組 {PAIRS_J:,} / 同時 {PAR_Y24:.2f}年・{PAR_Y8:.1f}年 / 順番 {jp(SER_Y24)}年")
    print(f"  小学校 {SCH}人 / 生 {BORN_D:.1f}・死 {DIED_D:.1f} 人/日 / 追いつく {CU['years']:.3f}年 ok={CU['ok']} / 名簿 {PAGES_J:,}p {HEIGHT_J:.1f}m {GB_J:.3f}GB 全員 {jp(ALL_GB_J)}GB")
