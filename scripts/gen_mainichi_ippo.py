# -*- coding: utf-8 -*-
"""毎日いっぽシミュレーター（2026-12-17・リクエスト「毎日いっぽ」）
   sims/mainichi-ippo/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_mainichi_ippo.py
   ① 本当の一歩：毎日きのうより1歩だけ多く歩く（1日目1歩、2日目2歩…）。合計の歩数＝1+2+…+n＝n(n+1)/2。歩幅をかけて、きょりにする
   ② かいだんの図：1+2+…+n が n×(n+1)÷2 になるわけ
   ③ 少しずつの一歩：毎日同じ量だけふやす（たし算）と、毎日同じ割合でふやす（かけ算。1.01の365乗）をグラフでくらべる
   ④ きょうのいっぽ スタンプ（端末の中 localStorage にだけ保存）
   ※ 出どころのある数字は SRC（歩幅の係数・富士山の高さ・マラソンの長さ・地球の半径・月までのきょり）。
   ※ それ以外（1年＝365日、はじめの身長、アニメの長さなど）は、このページで決めた設定（めやす）。K に入れて本文と JS の両方で使う。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "mainichi-ippo"
NAME = "毎日いっぽシミュレーター"
CAT = "学生・勉強"
REQ = "毎日いっぽ"   # 読者のリクエスト（原文のまま）

# ---------- 出どころのある数字（REFS を見て確かめたもの） ----------
SRC = dict(
    STRIDE_K=0.45,        # 歩幅のめやす＝身長×0.45（仙台市「ウォーキングマップ」）
    FUJI_M=3776,          # 富士山の標高 m（国土地理院）
    MARATHON_M=42195,     # マラソンの長さ m（ワールドアスレティックス）
    EARTH_R_KM=6378.137,  # 地球の赤道の半径 km（NASA Earth Fact Sheet）
    MOON_KM=384400,       # 月の軌道の長半径 km（NASA Moon Fact Sheet の 0.3844×10^6 km）
)
EARTH_M = round(2 * math.pi * SRC["EARTH_R_KM"] * 1000)   # 赤道1周（半径から計算）＝40,075,017m
MOON_M = SRC["MOON_KM"] * 1000

# ---------- このページで決めた設定（めやす） ----------
K = dict(
    SK=SRC["STRIDE_K"],
    YEAR=365,            # 設定：1年＝365日（うるう年は数えない）
    DMAX=36500,          # 設定：日数の上限（365日×100）
    H0=140, HMIN=90, HMAX=200,     # 設定：はじめの身長 cm と、えらべるはんい
    S0=63, SMIN=20, SMAX=100,      # 歩幅を直接入れるときのはじめの数字 cm（140×0.45）と、はんい
    N0=365,              # はじめの日数
    DUR=9,               # 設定：「あるく」アニメの長さ（秒）
    SPD=230,             # 設定：アニメで道が流れる速さ（px/秒）
    R0=10, RMIN=1, RMAX=30,        # ふやす割合のスライダー（0.1%きざみ。10＝1.0%）
    G0=365, GMIN=30, GMAX=1095,    # グラフの日数
    MS=[
        dict(k="fuji", m=SRC["FUJI_M"], e="🗻", n="富士山の高さ", u="こぶん", t=f"{SRC['FUJI_M']:,}m"),
        dict(k="mara", m=SRC["MARATHON_M"], e="🏃", n="フルマラソン", u="回ぶん", t="42.195km"),
        dict(k="earth", m=EARTH_M, e="🌏", n="地球1しゅう", u="しゅう", t=f"約{EARTH_M / 1000:,.0f}km"),
        dict(k="moon", m=MOON_M, e="🌕", n="月までのきょり", u="回ぶん", t=f"約{SRC['MOON_KM']:,}km"),
    ],
)


def steps(n): return n * (n + 1) // 2
def dist_m(n, cm): return steps(n) * cm / 100
def reach(m, cm):
    """合計のきょりが m メートル以上になる、いちばん早い日"""
    n = max(1, int((math.sqrt(1 + 8 * m * 100 / cm) - 1) / 2) - 2)
    while dist_m(n, cm) < m: n += 1
    return n
def fd(m):
    if m < 1000: return f"{m:,.0f}m"
    if m < 100000: return f"{m / 1000:,.2f}km"
    return f"{m / 1000:,.0f}km"
def yrs(n): return f"{n:,}日目" if n < K["YEAR"] else f"{n:,}日目（約{n / K['YEAR']:.1f}年）"


S0 = K["H0"] * SRC["STRIDE_K"]                     # 63.0cm
Y1, Y10 = K["YEAR"], K["YEAR"] * 10
ST1, ST10 = steps(Y1), steps(Y10)                  # 66,795歩／6,663,075歩
D1, D10 = dist_m(Y1, S0), dist_m(Y10, S0)
GAP_MARA = SRC["MARATHON_M"] - D1                  # 1年目の終わりで、マラソンまであと何m
C365 = 1.01 ** 365
L365 = 1 + 0.01 * 365
DN365 = 0.99 ** 365
DBL = next(n for n in range(1, 400) if 1.01 ** n >= 2)   # 1.01倍をくり返して、はじめて2倍をこえる日

TITLE = "毎日いっぽシミュレーター｜毎日1歩ずつふやすと1年・10年でどこまで行ける？1.01の365乗もグラフで｜シミュラボ"
DESC = (f"毎日、きのうより1歩だけ多く歩いたら、どこまで行ける？ 1日目1歩、2日目2歩…とふやすと、1年で合計{ST1:,}歩、10年で{ST10:,}歩。"
        "身長から歩幅を決めて、富士山の高さ・フルマラソン・地球1しゅう・月までのきょりとくらべます。"
        "「毎日同じだけふやす（たし算）」と「毎日1%ずつふやす（かけ算・1.01の365乗）」のグラフ、きょうのいっぽスタンプつき。")
OG_T = "毎日いっぽ\nシミュレーター"
OG_D = f"毎日1歩ずつふやして歩くと、1年で{ST1:,}歩。10年・100年でどこまで行ける？ 1.01の365乗のグラフと、きょうのいっぽスタンプつき。"
H1 = "毎日いっぽ<br>シミュレーター"
LEAD = ("まいにち、きのうより 1歩だけ 多く あるいたら、どこまで 行けるでしょう。1日目は1歩、2日目は2歩、3日目は3歩…。"
        "日数をえらんで「あるく」をおすと、キャラクターが道をすすみます。下には、たし算とかけ算のグラフと、「きょうのいっぽ」スタンプもあります。")
NOTE = (f"💌 このシミュレーターは、「{REQ}」というリクエストから生まれました。"
        f"歩幅のめやす（身長×{SRC['STRIDE_K']}）・富士山の高さ・マラソンの長さ・地球の大きさ・月までのきょりは、市や国の機関などの公式ページで確かめた数字です。"
        "「1年＝365日」などは、このページで決めた設定（めやす）です（くわしくは下の解説と参考資料）。")


def reach_table():
    rows = ""
    for h in (110, 125, 140, 155, 170):
        cm = h * SRC["STRIDE_K"]
        rows += (f"<tr><td>{h}cm</td><td>{cm:.1f}cm</td><td>{fd(dist_m(Y1, cm))}</td><td>{fd(dist_m(Y10, cm))}</td>"
                 f"<td>{yrs(reach(SRC['FUJI_M'], cm))}</td><td>{yrs(reach(SRC['MARATHON_M'], cm))}</td>"
                 f"<td>{yrs(reach(EARTH_M, cm))}</td><td>{yrs(reach(MOON_M, cm))}</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>身長（設定）</th><th>歩幅（×' + str(SRC["STRIDE_K"]) + '）</th><th>1年（365日）の合計</th><th>10年（3,650日）の合計</th>'
            '<th>富士山の高さをこえる日</th><th>マラソンの長さをこえる日</th><th>地球1しゅうをこえる日</th><th>月までのきょりをこえる日</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def day_table():
    rows = ""
    for n in (7, 30, 100, 365, 1000, 3650, 10950, 36500):
        rows += f"<tr><td>{n:,}日</td><td>{n:,}歩</td><td>{steps(n):,}歩</td><td>{fd(dist_m(n, S0))}</td><td>{fd(n * S0 / 100)}</td></tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>日数</th><th>その日の歩数</th><th>合計の歩数 n×(n+1)÷2</th>'
            f'<th>合計のきょり（歩幅{S0:.0f}cm）</th><th>毎日1歩だけのとき</th></tr></thead><tbody>{rows}</tbody></table></div>')


def grow_table():
    rows = ""
    for n in (30, 70, 100, 200, 300, 365):
        rows += f"<tr><td>{n}日</td><td>{1 + 0.01 * n:.2f}</td><td>{1.01 ** n:.2f}</td><td>{0.99 ** n:.3f}</td></tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>日数</th><th>たし算（毎日＋0.01）</th><th>かけ算（毎日×1.01）</th><th>毎日×0.99（1%ずつへる）</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def const_table():
    rows = [
        ("歩幅のめやす", f"身長×{SRC['STRIDE_K']}", "仙台市「ウォーキングマップ」"),
        ("富士山の高さ", f"{SRC['FUJI_M']:,}m", "国土地理院"),
        ("フルマラソンの長さ", "42.195km", "ワールドアスレティックス（世界陸連）"),
        ("地球の赤道の半径", f"{SRC['EARTH_R_KM']}km", "NASA Earth Fact Sheet"),
        ("地球1しゅう（赤道）", f"約{EARTH_M / 1000:,.0f}km", "上の半径×2×円周率で計算"),
        ("月までのきょり", f"約{SRC['MOON_KM']:,}km", "NASA Moon Fact Sheet（軌道の長半径）"),
        ("合計の歩数", "n×(n+1)÷2", "計算（1からnまでの合計）"),
        ("1年の日数", f"{K['YEAR']}日（うるう年は数えない）", "設定（めやす）"),
        ("はじめの身長", f"{K['H0']}cm（{K['HMIN']}〜{K['HMAX']}cmでえらべる）", "設定（めやす）"),
        ("日数の上限", f"{K['DMAX']:,}日（365日×100）", "設定（めやす）"),
        ("グラフのふやす割合", f"{K['RMIN'] / 10:.1f}〜{K['RMAX'] / 10:.1f}%（はじめは{K['R0'] / 10:.1f}%）", "設定（めやす）"),
        ("アニメの長さ", f"{K['DUR']}秒", "設定（めやす）"),
    ]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return f'<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>数字</th><th>出どころ</th></tr></thead><tbody>{body}</tbody></table></div>'


FAQ = [
    ("毎日1歩ずつふやして歩くと、1年で何歩になりますか？",
     f"1日目1歩、2日目2歩…と365日つづけると、合計は 365×366÷2＝{ST1:,}歩です。身長{K['H0']}cm（歩幅{S0:.0f}cm）なら、約{D1 / 1000:.2f}kmです。"
     f"フルマラソン（42.195km）に、あと約{GAP_MARA:.0f}mの長さです。"),
    ("10年つづけると、どこまで行けますか？",
     f"3,650日の合計は 3,650×3,651÷2＝{ST10:,}歩です。歩幅{S0:.0f}cmなら、約{D10 / 1000:,.0f}kmです。"
     f"同じ歩幅で、地球1しゅう（赤道・約{EARTH_M / 1000:,.0f}km）をこえるのは{yrs(reach(EARTH_M, S0))}、月までのきょり（約{SRC['MOON_KM']:,}km）をこえるのは{yrs(reach(MOON_M, S0))}です。"),
    ("歩幅は、どうやって決めていますか？",
     f"「身長×{SRC['STRIDE_K']}」で計算しています。仙台市の「ウォーキングマップ」のページで使われている、歩幅のめやすです。"
     "ただし、歩幅は人によっても、歩く速さによってもちがいます。10歩あるいた長さをはかって10でわると、自分の歩幅がわかります。その数字を「歩幅を入れる」に入れてください。"),
    ("1.01の365乗は、本当に約37.8ですか？",
     f"はい。1.01を365回かけると、約{C365:.2f}になります。計算としては正しいです。毎日0.01ずつたすだけ（たし算）だと 1＋0.01×365＝{L365:.2f} なので、大きな差がつきます。"
     "ただし、人の力が本当に毎日1%ずつ、365日ずっとのびるわけではありません。「かけ算は、たし算より速く大きくなる」ことを見るための計算です。"),
    ("0.99の365乗は、いくつですか？",
     f"約{DN365:.3f}です。毎日1%ずつへると、1年で、もとの約{DN365 * 100:.1f}%になります。これも計算としては正しいですが、1日休んだら力が1%へる、という意味ではありません。"),
    ("スタンプの記録は、どこに保存されますか？",
     "いま使っている端末（スマホやパソコン）のブラウザの中にだけ、保存されます。ほかの人や、このサイトには送られません。"
     "ブラウザのデータを消したり、ちがう端末で開いたりすると、記録は出ません。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "歩数の合計と、かけ算・たし算の計算は、正確です。きょりは「歩幅がずっと同じ」と考えた計算なので、めやすです。"
     f"また、{K['DMAX']:,}日目には1日に{K['DMAX']:,}歩（歩幅{S0:.0f}cmで約{K['DMAX'] * S0 / 100000:.1f}km）歩くことになり、本当につづけるのは、とても大変です。"),
]
REL = [("sanpo", "🐕", "犬の散歩 生涯距離シミュレーター"), ("tsumitate-fukuri", "💰", "つみたて複利シミュレーター"),
       ("marathon-yosoku", "🏃", "フルマラソン完走タイム予測"), ("tsuki-kyori-3d", "🌕", "地球と月の本当の距離 3D"),
       ("jinsei-calendar", "📅", "人生カレンダーシミュレーター"), ("minna-jishushitsu", "📚", "みんなの自習室")]

QUIZ = [
    ("問1　1日目1歩、2日目2歩…とふやして、10日つづけました。合計は何歩？",
     "<b>55歩</b>。10×11÷2＝55 です。1+2+3+4+5+6+7+8+9+10 と、じゅんばんにたしても同じです。"),
    ("問2　同じやり方で100日つづけると、合計は何歩？",
     f"<b>{steps(100):,}歩</b>。100×101÷2＝{steps(100):,} です。"),
    ("問3　1を、毎日1.01倍していきます。はじめて2より大きくなるのは、何日目？",
     f"<b>{DBL}日目</b>。1.01を{DBL}回かけると約{1.01 ** DBL:.3f}です。たし算（毎日＋0.01）だと、2になるのは100日目です。"),
    ("問4　日数を2倍にすると、合計の歩数は、およそ何倍になる？",
     f"<b>およそ4倍</b>。365日で{ST1:,}歩、730日で{steps(730):,}歩（約{steps(730) / ST1:.2f}倍）です。合計は、日数×日数にほぼ比例します。"),
    ("問5　身長150cmの人の歩幅のめやす（身長×0.45）は、何cm？",
     f"<b>{150 * SRC['STRIDE_K']:.1f}cm</b>。150×0.45＝{150 * SRC['STRIDE_K']:.1f} です。本当の歩幅は人によってちがうので、はかってみるのがいちばんです。"),
]

ARTICLE = f"""
<h2>こたえ：1年で{ST1:,}歩。身長{K['H0']}cmなら、ほぼフルマラソン1回ぶん</h2>
<p>1日目は1歩、2日目は2歩、3日目は3歩…と、毎日きのうより1歩だけ多く歩くとします。</p>
<ul>
<li><b>1年（365日）</b>の合計は <b>{ST1:,}歩</b>。身長{K['H0']}cm（歩幅{S0:.0f}cm）なら、<b>約{D1 / 1000:.2f}km</b>です。フルマラソン（42.195km）に、あと約{GAP_MARA:.0f}mの長さです。</li>
<li><b>10年（3,650日）</b>の合計は <b>{ST10:,}歩</b>。同じ歩幅で、<b>約{D10 / 1000:,.0f}km</b>です。</li>
<li>同じ歩幅で、地球1しゅうをこえるのは<b>{yrs(reach(EARTH_M, S0))}</b>、月までのきょりをこえるのは<b>{yrs(reach(MOON_M, S0))}</b>です。</li>
</ul>
<p>毎日ずっと「1歩だけ」なら、1年で365歩（歩幅{S0:.0f}cmで約{365 * S0 / 100:.0f}m）です。「きのうより1歩だけ多く」に変えるだけで、合計は{ST1 // 365}倍になります。</p>

<h2>あそび方</h2>
<ol>
<li><b>日数をえらぶ</b>：「1年」「10年」などのボタンか、スライダーで日数を決めます。</li>
<li><b>「あるく」をおす</b>：キャラクターが1日目から歩きます。合計のきょりがのびると、まちの道 → 山の道 → 海の道 → 星の道 と、けしきが変わります。</li>
<li><b>歩幅を決める</b>：身長を入れると、歩幅のめやす（身長×{SRC['STRIDE_K']}）が出ます。自分の歩幅を知っている人は「歩幅を入れる」をえらびます。</li>
<li><b>かいだんの図・グラフを見る</b>：合計の式のわけと、たし算・かけ算のちがいを、図でたしかめます。</li>
<li><b>「きょうのいっぽ」をおす</b>：1日1回、スタンプをおせます。何かを1つがんばった日に、おしてみましょう。</li>
</ol>

<h2>合計の歩数は n×(n+1)÷2</h2>
<p>1日目からn日目までの歩数をぜんぶたすと、<b>1+2+3+…+n</b> です。この合計は、<b>n×(n+1)÷2</b> で、すぐに計算できます。</p>
<p>わけは、上の「かいだんの図」を見るとわかります。1こ、2こ、3こ…とつみ上げたかいだんを、もう1つ、さかさまにしてかさねると、たてが n+1、よこが n の長方形になります。長方形のブロックは n×(n+1)こ。かいだん1つぶんは、その半分です。</p>
<p>たとえば365日なら、365×366÷2＝{ST1:,}。1日ずつたさなくても、かけ算とわり算だけで出せます。</p>
{day_table()}
<p>日数を2倍にすると、合計はおよそ4倍になります（365日で{ST1:,}歩、730日で{steps(730):,}歩）。合計が「日数×日数」にほぼ比例するからです。</p>

<h2>歩幅は「身長×{SRC['STRIDE_K']}」をめやすにした</h2>
<p>歩数をきょりに直すには、1歩の長さ（歩幅）がいります。このページでは、仙台市の「ウォーキングマップ」のページで使われている <b>「歩幅のめやす＝身長×{SRC['STRIDE_K']}」</b> で計算しています。身長{K['H0']}cmなら {K['H0']}×{SRC['STRIDE_K']}＝{S0:.0f}cm です。</p>
<p>ただし、歩幅は人によってちがいます。同じ人でも、ゆっくり歩くときと、急いで歩くときでは変わります。自分の歩幅を知りたいときは、<b>10歩あるいた長さをメジャーではかって、10でわって</b>ください。その数字を「歩幅を入れる」に入れると、自分の歩幅で計算できます。</p>
{reach_table()}
<p>表の身長は、れいとしてえらんだ数字（設定）です。きょりは「歩幅がずっと同じ」と考えて計算した、めやすです。</p>

<h2>くらべている4つの長さ</h2>
<ul>
<li><b>富士山の高さ：{SRC['FUJI_M']:,}m</b>（国土地理院）。歩いたきょりを、高さの数字とくらべています。富士山に登る道の長さではありません。</li>
<li><b>フルマラソン：42.195km</b>（ワールドアスレティックス）。</li>
<li><b>地球1しゅう：約{EARTH_M / 1000:,.0f}km</b>。NASAの資料にある、赤道の半径 {SRC['EARTH_R_KM']}km から計算した、赤道の1しゅうの長さです。</li>
<li><b>月までのきょり：約{SRC['MOON_KM']:,}km</b>（NASA）。月は地球のまわりを、少しつぶれた円をえがいて回っているので、近い時と遠い時があります。この数字は、その道のりのまん中あたりの値です。</li>
</ul>
<p>地球1しゅうや月までの道は、本当は歩けません（海や宇宙があります）。「長さをくらべるためのめやす」として使っています。都市と都市のあいだのきょりは、出どころを確かめられなかったので、このページでは使っていません。</p>

<h2>たし算の一歩と、かけ算の一歩</h2>
<p>「少しずつふやす」には、2つのやり方があります。</p>
<ul>
<li><b>たし算</b>：毎日、同じ「量」だけふやす。1からはじめて毎日0.01ずつたすと、365日後は 1＋0.01×365＝<b>{L365:.2f}</b>。</li>
<li><b>かけ算</b>：毎日、同じ「割合」でふやす。1からはじめて毎日1.01倍にすると、365日後は 1.01の365乗＝<b>約{C365:.2f}</b>。</li>
</ul>
<p>はじめのうちは、ほとんど同じです。30日目は、たし算が{1 + 0.3:.2f}、かけ算が{1.01 ** 30:.2f}。ところが、かけ算は「ふえた分にも、またかけ算がかかる」ので、あとになるほど速く大きくなります。{DBL}日目に2倍をこえ、365日目には約{C365:.1f}倍です。</p>
{grow_table()}
<p>お金の「複利」も、このかけ算と同じしくみです（関連ページ「つみたて複利シミュレーター」）。</p>

<h2>正直な話：人は、毎日1%ずつは、のびない</h2>
<p>「1.01の365乗は約{C365:.1f}。毎日1%がんばれば、1年で約38倍」という話を、聞いたことがあるかもしれません。<b>計算は正しい</b>です。でも、人の成長が本当にこうなるわけではありません。</p>
<ul>
<li>テストの点は、100点より上にはなりません。50点の人が38倍の点をとることは、できません。</li>
<li>走る速さや、おぼえられる量にも、かぎりがあります。のびやすい時期と、なかなかのびない時期があります。</li>
<li>「力が1%のびた」を、毎日きっちりはかる方法も、ふつうはありません。</li>
</ul>
<p>反対に、「0.99の365乗は約{DN365:.2f}。毎日1%サボると、ほとんど0になる」という話も、計算は正しいですが、1日休んだら力が1%へる、という意味ではありません。休むことは、大切です。</p>
<p>このグラフが教えてくれるのは、「<b>かけ算でふえるものは、たし算でふえるものより、あとで大きくのびる</b>」という、数のせいしつです。「毎日やれば、かならず38倍」というやくそくではありません。</p>

<h2>「毎日1歩ずつふやす」も、ずっとはつづかない</h2>
<p>じつは、①の「毎日1歩ずつふやして歩く」も、長くつづけると大変です。10年目（3,650日目）には、1日に3,650歩（歩幅{S0:.0f}cmで約{3650 * S0 / 100000:.1f}km）。100年目（{K['DMAX']:,}日目）には、1日に{K['DMAX']:,}歩（約{K['DMAX'] * S0 / 100000:.1f}km）を歩くことになります。</p>
<p>だから、このページの数字は「もし、つづけられたら」の計算です。小さな一歩でも、つみかさなると大きな数になる。そのおどろきを、楽しんでください。</p>

<h2>使った数字</h2>
{const_table()}

<h2>たしかめクイズ</h2>
<div class="mi-quiz">{"".join(f"<details><summary>{q}</summary><p>{a_}</p></details>" for q, a_ in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること（めやす）</h2>
<ul>
<li>歩幅は、ずっと同じとして計算しています。本当は、つかれ・道のようす・せいちょうで変わります。</li>
<li>1年は{K['YEAR']}日として数えています。うるう年は入れていません。</li>
<li>富士山・地球・月とのくらべっこは、長さの数字だけをくらべています。本当にそこまで歩ける、という意味ではありません。</li>
<li>けしき（まち・山・海・星）と、キャラクターは、絵としてのえんしゅつです。じっさいの場所ではありません。</li>
<li>グラフの「たし算」は、はじめの量の◯%を毎日たす計算、「かけ算」は、前の日の量に毎日（1＋◯%）をかける計算です。</li>
<li>スタンプは、おした日を数えるだけです。歩数や、がんばった中身は、はかっていません。</li>
</ul>

<h2>まとめ：小さな一歩も、つみかさなると大きい</h2>
<p>毎日きのうより1歩だけ多く歩くと、1年で{ST1:,}歩、10年で{ST10:,}歩になります。合計は n×(n+1)÷2 で計算でき、日数が2倍になると、およそ4倍にふえます。たし算とかけ算では、ふえ方がちがい、かけ算はあとで大きくのびます。ただし、1.01の365乗が約{C365:.1f}になるのは数の計算の話で、人が毎日1%ずつのびるわけではありません。むりをせず、きょうのいっぽを、1つだけ。できた日は、スタンプをおしてみてください。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "仙台市「ウォーキングマップ」 " + a("https://www.city.sendai.jp/kenkosesaku-zoshin/kurashi/kenkotofukushi/kenkoiryo/kenkozukuri/walking/index.html") +
    f" （「ウォーキングによる歩数・消費エネルギーの目安」で、歩幅のめやすを 身長×{SRC['STRIDE_K']} として計算している）",
    "国土地理院 報道発表「衛星測位を基盤とする三角点「富士山」の新しい標高」 " + a("https://www.gsi.go.jp/WNEW/PRESS-RELEASE/keikaku61003.html") +
    f" （富士山の最高地点の標高は「{SRC['FUJI_M']}m」のままで変更はない、と書かれている）",
    "World Athletics（ワールドアスレティックス・世界陸連）「Marathon」 " + a("https://worldathletics.org/disciplines/road-running/marathon") +
    " （マラソンは 42.195km を走る道路の競走）",
    "NASA（アメリカ航空宇宙局）NSSDC「Earth Fact Sheet」 " + a("https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html") +
    f" （地球の赤道の半径 {SRC['EARTH_R_KM']}km。このページでは、半径×2×円周率で、赤道1しゅうを約{EARTH_M / 1000:,.0f}kmと計算した）",
    "NASA（アメリカ航空宇宙局）NSSDC「Moon Fact Sheet」 " + a("https://nssdc.gsfc.nasa.gov/planetary/factsheet/moonfact.html") +
    f" （月の軌道の長半径 0.3844×10<sup>6</sup>km＝{SRC['MOON_KM']:,}km。近い時は約363,300km、遠い時は約405,500km）",
    f"1年＝{K['YEAR']}日、はじめの身長{K['H0']}cm、日数の上限{K['DMAX']:,}日、グラフのふやす割合のはんい、アニメの長さ、けしきの切りかわりは、このページで決めた設定（めやす）です。"
    "合計の歩数 n×(n+1)÷2 と、1.01の365乗などは、このページで計算した数字です。",
]

STAGE = r"""
<style>
.panel h2.mi-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.mi-h:first-child{margin-top:0}
#miWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #9cc7b8;background:#cfeee4}
#miMain{display:block;width:100%;aspect-ratio:16/9}
.mi-hud{position:absolute;left:8px;top:8px;font-weight:800;color:#fff;background:rgba(15,60,70,.84);border-radius:12px;padding:6px 12px 7px;line-height:1.25;pointer-events:none;white-space:nowrap;max-width:calc(100% - 16px);overflow:hidden}
.mi-hud small{display:block;font-size:11.5px;font-weight:700;opacity:.9}
.mi-hud b{font-size:28px;font-variant-numeric:tabular-nums;letter-spacing:.01em}
.mi-hud span{font-size:13px;margin-left:2px}
.mi-hud i{display:block;font-style:normal;font-size:12px;color:#fde68a;min-height:1.2em}
.mi-hint{font-size:13px;color:var(--ink-2);margin:8px 0;line-height:1.75}
.mi-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.mi-ctrl .btn{width:auto;padding:11px 18px;min-height:46px}
.mi-ctrl .btn:disabled{opacity:.45;cursor:default}
.mi-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.mi-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px;display:inline-flex;align-items:center;gap:6px}
.mi-chips button.on{background:#dff5ee;border-color:#12806a;color:#0c5446}
.mi-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;align-self:center}
.mi-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:12px}
.mi-sum div{background:#e8f7f2;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.mi-sum.cmp div{background:#fff6e0}
.mi-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700;overflow-wrap:anywhere}
.mi-sum b{display:block;font-size:18px;color:#0c5446;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.mi-sum.cmp b{color:#8a5a1c}
.mi-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.mi-note{font-size:13.5px;color:var(--ink);background:#e8f7f2;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7;overflow-wrap:anywhere}
.mi-warn{background:#fff6e0}
.mi-req{font-size:13.5px;background:#fff6e0;border:1.5px dashed #d9a441;border-radius:12px;padding:9px 12px;margin:10px 0 0;line-height:1.7;overflow-wrap:anywhere}
.mi-req b{font-size:15px}
.mi-sl{margin-top:10px}
.mi-sl label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:13px}
.mi-sl label b{font-size:13.5px;color:#0c5446;font-variant-numeric:tabular-nums;text-align:right}
.mi-sl input[type=range]{width:100%;height:32px;accent-color:#12806a}
#miStair{display:block;width:100%;aspect-ratio:16/9;border-radius:14px;background:#fbfdfc;border:1px solid var(--line)}
#miGraph{display:block;width:100%;aspect-ratio:16/9;border-radius:14px;background:#fbfdfc;border:1px solid var(--line)}
.mi-stamp{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin-top:4px}
#miStampBtn{border:0;border-radius:20px;background:#f59e0b;color:#3b2500;font:inherit;font-weight:900;font-size:19px;padding:16px 24px;min-height:64px;cursor:pointer;box-shadow:0 4px 0 #b45309;transition:transform .08s,box-shadow .08s}
#miStampBtn:active{transform:translateY(3px);box-shadow:0 1px 0 #b45309}
#miStampBtn.done{background:#dff5ee;color:#0c5446;box-shadow:0 4px 0 #9cc7b8}
.mi-stat{font-size:14px;font-weight:800;line-height:1.7;min-width:0;overflow-wrap:anywhere}
.mi-stat b{font-size:22px;color:#b45309;font-variant-numeric:tabular-nums}
.mi-calhead{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:14px 0 6px;font-weight:800}
.mi-calhead button{border:1.5px solid var(--line);background:#fff;border-radius:999px;min-width:44px;min-height:40px;font:inherit;font-weight:800;cursor:pointer;color:var(--ink)}
.mi-cal{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:4px}
.mi-cal div{aspect-ratio:1/1;border-radius:10px;background:#f4f2ec;display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:12px;font-weight:700;color:var(--ink-2);min-width:0;line-height:1.1}
.mi-cal div.wd{aspect-ratio:auto;background:none;padding:2px 0;font-size:11.5px}
.mi-cal div.emp{background:none}
.mi-cal div.on{background:#fde9b8;color:#7a4a00}
.mi-cal div.on::after{content:"👣";font-size:15px}
.mi-cal div.today{outline:2.5px solid #12806a;outline-offset:-2px}
.mi-cal div.pop{animation:miPop .5s ease-out}
@keyframes miPop{0%{transform:scale(.4)}60%{transform:scale(1.25)}100%{transform:scale(1)}}
@media (prefers-reduced-motion:reduce){.mi-cal div.pop{animation:none}}
.mi-mini{border:0;background:none;color:var(--ink-2);font:inherit;font-size:12.5px;text-decoration:underline;cursor:pointer;padding:10px 4px;min-height:40px}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:560px}
.mi-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.mi-quiz summary{cursor:pointer;font-weight:700}
.mi-quiz p{margin:8px 0 2px}
@media (max-width:760px){.mi-sum{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#miMain{aspect-ratio:4/3}#miStair,#miGraph{aspect-ratio:4/3}.mi-sum b{font-size:16.5px}.mi-hud{padding:4px 10px 5px}.mi-hud small{display:none}.mi-hud b{font-size:20px}.mi-hud span{font-size:12px}.mi-hud i{font-size:11.5px}.mi-ctrl .btn{padding:11px 14px}#miStampBtn{font-size:17px;padding:14px 18px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="mi-h">① まいにち 1歩ずつ ふやして あるく</h2>
    <div id="miWrap">
      <canvas id="miMain" aria-label="キャラクターが道をあるくアニメーション。合計のきょりがのびると、まち・山・海・星の道へと、けしきが変わります"></canvas>
      <div class="mi-hud"><small>いま</small><b id="miDay">365</b><span>日目</span><i id="miHudS"></i></div>
    </div>
    <div class="mi-ctrl">
      <button class="btn btn-primary" id="miPlay" type="button">▶ あるく（1日目から）</button>
    </div>
    <div class="mi-chips" id="miDays">
      <span class="mi-lab">にっすう</span>
      <button type="button" data-d="7">1しゅうかん</button>
      <button type="button" data-d="30">30日</button>
      <button type="button" data-d="365">1年</button>
      <button type="button" data-d="3650">10年</button>
      <button type="button" data-d="10950">30年</button>
      <button type="button" data-d="36500">100年</button>
    </div>
    <div class="mi-sl"><label for="miN"><span>📅 つづける日数</span><b id="miNT"></b></label><input type="range" id="miN" min="0" max="1000" step="1" value="562"></div>
    <div class="mi-chips" id="miMode">
      <span class="mi-lab">ほはば</span>
      <button type="button" data-m="h" class="on" aria-pressed="true">📏 身長から決める</button>
      <button type="button" data-m="s" aria-pressed="false">👟 歩幅を入れる</button>
    </div>
    <div class="mi-sl" id="miHBox"><label for="miH"><span>📏 身長</span><b id="miHT"></b></label><input type="range" id="miH" min="90" max="200" step="1" value="140"></div>
    <div class="mi-sl" id="miSBox" hidden><label for="miS"><span>👟 歩幅（1歩の長さ）</span><b id="miST"></b></label><input type="range" id="miS" min="20" max="100" step="1" value="63"></div>

    <div class="mi-sum">
      <div><span id="rDayL">365日目の歩数</span><b id="rDay">365歩</b><small>きのうより 1歩 多い</small></div>
      <div><span>合計の歩数</span><b id="rSteps">0歩</b><small id="rStepsS"></small></div>
      <div><span>合計のきょり</span><b id="rDist">0m</b><small id="rDistS"></small></div>
      <div><span>毎日1歩だけ なら</span><b id="rOne">0歩</b><small id="rOneS"></small></div>
    </div>
    <div class="mi-sum cmp" id="miCmp"></div>
    <p class="mi-note" id="miNote" aria-live="polite"></p>
    <p class="mi-hint">※ 歩幅は「身長×0.45」のめやす（仙台市のページで使われている計算）です。歩幅は人によってちがうので、10歩あるいた長さをはかって10でわった数字を「歩幅を入れる」に入れると、自分の歩幅で計算できます。きょりは、歩幅がずっと同じと考えためやすです。</p>

    <h2 class="mi-h">② かいだんの図：1+2+…+n は どうして n×(n+1)÷2？</h2>
    <canvas id="miStair" aria-label="青いブロックのかいだんに、オレンジのかいだんをさかさまにかさねると、長方形になる図"></canvas>
    <div class="mi-sl"><label for="miK"><span>🧱 かいだんのだん数（日数）</span><b id="miKT"></b></label><input type="range" id="miK" min="1" max="15" step="1" value="7"></div>
    <div class="mi-chips"><button type="button" id="miFlip" class="on" aria-pressed="true">🟧 もう1つ かさねる</button></div>
    <p class="mi-note" id="miStairNote"></p>

    <h2 class="mi-h">③ たし算の一歩 と かけ算の一歩（グラフ）</h2>
    <canvas id="miGraph" aria-label="毎日同じ量だけふやすたし算の線と、毎日同じ割合でふやすかけ算の線をくらべるグラフ"></canvas>
    <div class="mi-sl"><label for="gR"><span>📈 1日にふやす割合</span><b id="gRT"></b></label><input type="range" id="gR" min="1" max="30" step="1" value="10"></div>
    <div class="mi-sl"><label for="gN"><span>📅 日数</span><b id="gNT"></b></label><input type="range" id="gN" min="30" max="1095" step="1" value="365"></div>
    <div class="mi-chips">
      <button type="button" id="gDown" aria-pressed="false">📉 毎日へる線も見る</button>
      <button type="button" id="gLog" aria-pressed="false">🔢 けたのめもり（対数）にする</button>
    </div>
    <p class="mi-note" id="gNote"></p>
    <p class="mi-note mi-warn">⚠️ 「1.01の365乗＝約37.8」は、計算としては正しいです。でも、人の力が本当に毎日1%ずつ、365日ずっとのびるわけではありません。「かけ算は、たし算より、あとで大きくのびる」ことを見るためのグラフです（くわしくは下の解説へ）。</p>

    <h2 class="mi-h">④ きょうのいっぽ スタンプ</h2>
    <p class="mi-hint" style="margin-top:0">きょう、なにか 1つ がんばったら、ボタンを おしてね。1日に 1こ、あしあとの スタンプが つくよ。（きろくは、この たんまつの 中だけに のこります）</p>
    <div class="mi-stamp">
      <button type="button" id="miStampBtn">👣 きょうのいっぽ</button>
      <div class="mi-stat" id="miStampStat" aria-live="polite"></div>
    </div>
    <div class="mi-calhead"><button type="button" id="calPrev" aria-label="前の月">◀</button><span id="calTitle"></span><button type="button" id="calNext" aria-label="次の月">▶</button></div>
    <div class="mi-cal" id="miCal"></div>
    <p class="mi-note" id="miStampNote"></p>
    <div class="mi-chips">
      <button type="button" id="miUse">👉 スタンプの数を ①の日数に 入れる</button>
    </div>
    <button type="button" class="mi-mini" id="miClear">スタンプを ぜんぶ けす</button>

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
  const TAU = Math.PI * 2, MS = K.MS;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  let RM = !!(MQ && MQ.matches); if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { RM = e.matches; });
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  const hash = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

  // ---------- 計算 ----------
  const steps = n => n * (n + 1) / 2;                      // 1+2+…+n
  const compound = (r, n) => Math.pow(1 + r, n);           // かけ算：毎日 (1+r) 倍
  const linear = (r, n) => 1 + r * n;                      // たし算：毎日 r ずつたす
  const strideOf = h => Math.round(h * K.SK * 10) / 10;    // 歩幅 cm（身長×0.45）
  const dist = (n, cm) => steps(n) * cm / 100;             // 合計のきょり m
  function reach(m, cm) { let n = Math.max(1, Math.floor((Math.sqrt(1 + 8 * m * 100 / cm) - 1) / 2) - 2); while (dist(n, cm) < m) n++; return n; }
  const fi = v => Math.round(v).toLocaleString('ja-JP');
  function fd(m) { if (m < 100) return (Math.round(m * 10) / 10).toLocaleString('ja-JP') + 'm'; if (m < 1000) return fi(m) + 'm'; if (m < 100000) return (m / 1000).toFixed(2) + 'km'; return fi(m / 1000) + 'km'; }
  const fy = n => n < K.YEAR ? n + '日' : fi(n) + '日（約' + (n / K.YEAR).toFixed(1) + '年）';
  const fyD = n => n < K.YEAR ? n + '日目' : fi(n) + '日目（約' + (n / K.YEAR).toFixed(1) + '年）';
  function big(v) { if (v >= 1e8) return '約' + (v / 1e8).toFixed(2) + '億'; if (v >= 1e4) return '約' + (v / 1e4).toFixed(1) + '万'; return ''; }
  function ratio(d, m, u) { const x = d / m; if (x < 1) return 'まだ ' + (x * 100 < 0.1 ? (x * 100).toFixed(3) : (x * 100).toFixed(1)) + '%'; return (x >= 100 ? fi(x) : x.toFixed(2)) + u; }

  // ---------- 状態 ----------
  const st = { N: K.N0, day: K.N0, mode: 'h', h: K.H0, s: K.S0, play: null, sx: 0, ph: 0, t: 0, banner: null, jump: 0, flip: true, flipT: 1, down: false, log: false };
  const FX = [];
  const cm = () => st.mode === 'h' ? strideOf(st.h) : st.s;
  const D = n => dist(n, cm());
  const zoneOf = d => d < MS[0].m ? 0 : d < MS[1].m ? 1 : d < MS[2].m ? 2 : 3;
  const ZN = ['まちの道', '山の道', '海の道', '星の道'];
  const sl2day = v => Math.max(1, Math.round(Math.exp(Math.log(K.DMAX) * v / 1000)));
  const day2sl = n => Math.round(Math.log(Math.max(1, n)) / Math.log(K.DMAX) * 1000);

  // ---------- 絵 ----------
  function fit(c) { const w = c.clientWidth || 600, h = c.clientHeight || 340, d = Math.min(2, window.devicePixelRatio || 1); if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); } const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); return [w, h, g]; }
  function rr(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  function tile(w, S, f, fn) { const off = st.sx * f, i0 = Math.floor(off / S); for (let i = i0 - 1; i <= i0 + Math.ceil(w / S) + 1; i++) fn(i * S - off, i); }
  function cloud(g, x, y, s, al) { g.fillStyle = 'rgba(255,255,255,' + al + ')'; g.beginPath(); g.arc(x, y, s, 0, TAU); g.arc(x + s * 1.1, y - s * 0.35, s * 1.2, 0, TAU); g.arc(x + s * 2.3, y, s * 0.95, 0, TAU); g.fill(); g.fillRect(x, y, s * 2.3, s * 0.95); }
  function tree(g, x, y, s, pine) {
    g.fillStyle = '#7a5230'; g.fillRect(x - s * 0.08, y - s * 0.45, s * 0.16, s * 0.45);
    if (pine) { g.fillStyle = '#1f7a4f'; for (let k = 0; k < 3; k++) { const yy = y - s * (0.35 + k * 0.3), ww = s * (0.5 - k * 0.11); g.beginPath(); g.moveTo(x - ww, yy); g.lineTo(x, yy - s * 0.48); g.lineTo(x + ww, yy); g.closePath(); g.fill(); } }
    else { g.fillStyle = '#3fa35c'; g.beginPath(); g.arc(x, y - s * 0.75, s * 0.42, 0, TAU); g.fill(); g.fillStyle = '#58bd72'; g.beginPath(); g.arc(x - s * 0.14, y - s * 0.86, s * 0.22, 0, TAU); g.fill(); }
  }
  function chara(g, cx, fy, u) {
    const ph = st.ph, walking = !!st.play, sw = walking ? 1 : 0.25, bob = walking ? Math.abs(Math.sin(ph)) * 0.07 * u : 0, jy = st.jump > 0 ? Math.sin(Math.min(1, st.jump) * Math.PI) * 0.7 * u : 0;
    g.fillStyle = 'rgba(0,0,0,.18)'; g.beginPath(); g.ellipse(cx, fy + u * 0.06, u * (0.62 - jy / u * 0.2), u * 0.11, 0, 0, TAU); g.fill();
    const by = fy - u * 1.02 - bob - jy;
    // リュック
    g.fillStyle = '#e2572e'; rr(g, cx - u * 0.82, by - u * 0.32, u * 0.5, u * 0.72, u * 0.14); g.fill(); g.fillStyle = '#f7b04a'; rr(g, cx - u * 0.76, by - u * 0.02, u * 0.3, u * 0.22, u * 0.06); g.fill();
    // 足
    g.lineCap = 'round';
    for (const [o, sg] of [[-0.2, 1], [0.2, -1]]) {
      const a = Math.sin(ph) * sg * sw, hx = cx + o * u, hy = by + u * 0.5, fx = hx + a * u * 0.5, ffy = fy - Math.max(0, Math.cos(ph) * sg * sw) * u * 0.2 - jy;
      g.strokeStyle = '#0d5b4c'; g.lineWidth = u * 0.17; g.beginPath(); g.moveTo(hx, hy); g.lineTo(fx, ffy - u * 0.06); g.stroke();
      g.fillStyle = '#f4a22a'; g.beginPath(); g.ellipse(fx + u * 0.1, ffy - u * 0.02, u * 0.22, u * 0.11, 0, 0, TAU); g.fill();
    }
    // からだ
    const gr = g.createRadialGradient(cx - u * 0.2, by - u * 0.25, u * 0.1, cx, by, u * 0.8); gr.addColorStop(0, '#5fe0c2'); gr.addColorStop(0.7, '#1fae90'); gr.addColorStop(1, '#12806a');
    g.fillStyle = gr; g.beginPath(); g.ellipse(cx, by, u * 0.62, u * 0.68, 0, 0, TAU); g.fill();
    g.fillStyle = 'rgba(255,255,255,.55)'; g.beginPath(); g.ellipse(cx + u * 0.1, by + u * 0.2, u * 0.34, u * 0.3, 0, 0, TAU); g.fill();
    // うで
    const aa = Math.sin(ph + Math.PI) * sw; g.strokeStyle = '#12806a'; g.lineWidth = u * 0.14; g.beginPath(); g.moveTo(cx + u * 0.05, by + u * 0.05); g.lineTo(cx + u * 0.05 + aa * u * 0.42, by + u * 0.42); g.stroke();
    // ぼうし
    g.fillStyle = '#f59e0b'; g.beginPath(); g.arc(cx + u * 0.02, by - u * 0.46, u * 0.42, Math.PI, 0); g.fill(); rr(g, cx + u * 0.1, by - u * 0.5, u * 0.62, u * 0.1, u * 0.05); g.fill();
    g.fillStyle = '#fff'; g.beginPath(); g.arc(cx + u * 0.02, by - u * 0.86, u * 0.08, 0, TAU); g.fill();
    // 顔
    g.fillStyle = '#fff'; g.beginPath(); g.arc(cx + u * 0.12, by - u * 0.16, u * 0.13, 0, TAU); g.arc(cx + u * 0.42, by - u * 0.16, u * 0.12, 0, TAU); g.fill();
    g.fillStyle = '#14181d'; g.beginPath(); g.arc(cx + u * 0.16, by - u * 0.15, u * 0.065, 0, TAU); g.arc(cx + u * 0.45, by - u * 0.15, u * 0.06, 0, TAU); g.fill();
    g.fillStyle = 'rgba(255,120,120,.55)'; g.beginPath(); g.arc(cx - u * 0.02, by + u * 0.03, u * 0.08, 0, TAU); g.fill();
    g.strokeStyle = '#0d4a3e'; g.lineWidth = Math.max(1.2, u * 0.05); g.beginPath(); g.arc(cx + u * 0.3, by + u * 0.02, u * 0.12, 0.15 * Math.PI, 0.85 * Math.PI); g.stroke();
  }
  function sign(g, x, gy, hgt, m, passed) {
    const f = Math.max(11, hgt * 0.26), t1 = m.e + ' ' + m.n, t2 = m.t; g.font = '800 ' + f + 'px ' + FONT; const bw = Math.max(g.measureText(t1).width, g.measureText(t2).width) + 16, bh = f * 2.5;
    g.fillStyle = '#7a5230'; g.fillRect(x - 3, gy - hgt, 6, hgt);
    g.fillStyle = passed ? '#dff5ee' : '#fffdf5'; g.strokeStyle = '#7a5230'; g.lineWidth = 2; rr(g, x - bw / 2, gy - hgt - bh + 4, bw, bh, 8); g.fill(); g.stroke();
    g.fillStyle = '#3b2a14'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(t1, x, gy - hgt - bh + 4 + bh * 0.32); g.font = '700 ' + (f * 0.86) + 'px ' + FONT; g.fillText(t2, x, gy - hgt - bh + 4 + bh * 0.72);
  }
  function draw() {
    const c = $('miMain'), [w, h, g] = fit(c), d = D(st.day), z = zoneOf(d), gy = h * 0.64, cx = w * 0.3, u = h * 0.12;
    // 空
    const SKY = [['#aee0ff', '#eaf8ff'], ['#8fcdf3', '#eef7dc'], ['#ffc58f', '#c9eef5'], ['#060a22', '#1c2560']][z];
    let gr = g.createLinearGradient(0, 0, 0, gy); gr.addColorStop(0, SKY[0]); gr.addColorStop(1, SKY[1]); g.fillStyle = gr; g.fillRect(0, 0, w, gy + 2);
    if (z === 0) {
      g.fillStyle = '#ffe37a'; g.beginPath(); g.arc(w * 0.86, h * 0.16, h * 0.075, 0, TAU); g.fill();
      tile(w, w * 0.46 + 60, 0.06, (x, i) => cloud(g, x + hash(i) * 80, h * (0.12 + hash(i + 9) * 0.16), h * 0.035 + hash(i + 3) * h * 0.02, 0.9));
      tile(w, 58, 0.22, (x, i) => { const bh = h * (0.1 + hash(i) * 0.2), bw = 44 + hash(i + 5) * 10; g.fillStyle = ['#f6c9a8', '#cfe3f5', '#f7e3a1', '#d7ecc7', '#e9cdea'][Math.floor(hash(i + 2) * 5)]; g.fillRect(x, gy - bh, bw, bh);
        if (hash(i + 7) > 0.5) { g.fillStyle = '#c4533a'; g.beginPath(); g.moveTo(x - 4, gy - bh); g.lineTo(x + bw / 2, gy - bh - 16); g.lineTo(x + bw + 4, gy - bh); g.closePath(); g.fill(); }
        g.fillStyle = 'rgba(255,255,255,.75)'; for (let r = 0; r < Math.floor(bh / 20); r++) for (let q = 0; q < 2; q++) g.fillRect(x + 8 + q * 18, gy - bh + 8 + r * 20, 9, 10); });
      tile(w, 170, 0.6, (x, i) => tree(g, x + hash(i + 1) * 60, gy + 2, h * (0.2 + hash(i) * 0.08), false));
    } else if (z === 1) {
      tile(w, w * 0.5 + 60, 0.04, (x, i) => cloud(g, x + hash(i) * 80, h * (0.1 + hash(i + 9) * 0.14), h * 0.03 + hash(i + 3) * h * 0.02, 0.85));
      const mx = w * 0.68, mw = w * 0.42, mh = h * 0.44; g.fillStyle = '#6f8fb5'; g.beginPath(); g.moveTo(mx - mw, gy); g.quadraticCurveTo(mx - mw * 0.35, gy - mh * 0.5, mx - mw * 0.14, gy - mh); g.lineTo(mx + mw * 0.14, gy - mh); g.quadraticCurveTo(mx + mw * 0.35, gy - mh * 0.5, mx + mw, gy); g.closePath(); g.fill();
      g.fillStyle = '#fff'; g.beginPath(); g.moveTo(mx - mw * 0.14, gy - mh); g.lineTo(mx + mw * 0.14, gy - mh); g.lineTo(mx + mw * 0.26, gy - mh * 0.7); g.lineTo(mx + mw * 0.13, gy - mh * 0.78); g.lineTo(mx + mw * 0.03, gy - mh * 0.66); g.lineTo(mx - mw * 0.09, gy - mh * 0.79); g.lineTo(mx - mw * 0.26, gy - mh * 0.7); g.closePath(); g.fill();
      g.fillStyle = '#8cc77b'; g.beginPath(); g.moveTo(0, gy); for (let x = 0; x <= w; x += 8) g.lineTo(x, gy - h * 0.07 - Math.sin((x + st.sx * 0.15) / 90) * h * 0.035 - Math.sin((x + st.sx * 0.15) / 37) * h * 0.012); g.lineTo(w, gy); g.closePath(); g.fill();
      tile(w, 120, 0.6, (x, i) => tree(g, x + hash(i + 1) * 50, gy + 2, h * (0.2 + hash(i) * 0.1), true));
    } else if (z === 2) {
      g.fillStyle = '#fff1b8'; g.beginPath(); g.arc(w * 0.74, gy - h * 0.2, h * 0.1, 0, TAU); g.fill();
      tile(w, w * 0.6 + 60, 0.04, (x, i) => cloud(g, x + hash(i) * 80, h * (0.1 + hash(i + 9) * 0.12), h * 0.03, 0.7));
      const sy = gy - h * 0.17; gr = g.createLinearGradient(0, sy, 0, gy); gr.addColorStop(0, '#3fa7d6'); gr.addColorStop(1, '#2b7fb8'); g.fillStyle = gr; g.fillRect(0, sy, w, gy - sy + 2);
      tile(w, 260, 0.08, (x, i) => { g.fillStyle = '#4e8f6b'; g.beginPath(); g.ellipse(x + hash(i) * 120, sy + 2, 46 + hash(i + 4) * 30, h * 0.035, 0, Math.PI, 0); g.fill(); });
      g.strokeStyle = 'rgba(255,255,255,.6)'; g.lineWidth = 2; tile(w, 46, 0.3, (x, i) => { const yy = sy + 8 + hash(i) * (gy - sy - 14); g.beginPath(); g.moveTo(x, yy); g.quadraticCurveTo(x + 8, yy - 4, x + 16, yy); g.stroke(); });
      g.strokeStyle = '#33455c'; g.lineWidth = 1.6; tile(w, 210, 0.12, (x, i) => { const yy = h * (0.14 + hash(i) * 0.14), s = 7; g.beginPath(); g.moveTo(x - s, yy); g.quadraticCurveTo(x - s / 2, yy - s * 0.7, x, yy); g.quadraticCurveTo(x + s / 2, yy - s * 0.7, x + s, yy); g.stroke(); });
    } else {
      for (let i = 0; i < 90; i++) { const x = ((hash(i) * w * 1.6 - st.sx * 0.02) % w + w) % w, y = hash(i + 50) * gy * 0.95, s = 0.6 + hash(i + 20) * 1.5, al = 0.5 + 0.5 * Math.sin(st.t * 2 + i); g.fillStyle = 'rgba(255,255,255,' + (0.35 + 0.6 * al).toFixed(2) + ')'; g.beginPath(); g.arc(x, y, s, 0, TAU); g.fill(); }
      const p = clamp((d - MS[2].m) / (MS[3].m - MS[2].m), 0, 1), mr = h * (0.07 + 0.15 * p), mx = w * 0.78, my = h * 0.24;
      gr = g.createRadialGradient(mx - mr * 0.3, my - mr * 0.3, mr * 0.1, mx, my, mr); gr.addColorStop(0, '#fffbe0'); gr.addColorStop(1, '#e8d27a'); g.fillStyle = gr; g.beginPath(); g.arc(mx, my, mr, 0, TAU); g.fill();
      g.fillStyle = 'rgba(180,150,60,.35)'; for (const [a, b, s] of [[-0.3, 0.1, 0.2], [0.25, -0.3, 0.14], [0.2, 0.4, 0.17]]) { g.beginPath(); g.arc(mx + a * mr, my + b * mr, s * mr, 0, TAU); g.fill(); }
      const er = h * 0.05; g.fillStyle = '#3b8fe0'; g.beginPath(); g.arc(w * 0.1, h * 0.3, er, 0, TAU); g.fill(); g.fillStyle = '#58c26e'; g.beginPath(); g.arc(w * 0.1 - er * 0.25, h * 0.3 - er * 0.15, er * 0.45, 0, TAU); g.arc(w * 0.1 + er * 0.35, h * 0.3 + er * 0.3, er * 0.3, 0, TAU); g.fill();
    }
    // 地面と道
    g.fillStyle = ['#8fd18a', '#84c47a', '#f1dba6', '#131a45'][z]; g.fillRect(0, gy, w, h - gy);
    const ry = gy + h * 0.05, rh = h * 0.17; g.fillStyle = ['#d9c7a3', '#c9b48d', '#e9d3a0', '#3d4a9a'][z]; g.fillRect(0, ry, w, rh);
    g.fillStyle = z === 3 ? 'rgba(160,200,255,.55)' : 'rgba(255,255,255,.55)'; tile(w, 70, 1, x => g.fillRect(x, ry + rh * 0.47, 34, rh * 0.07));
    g.fillStyle = z === 3 ? 'rgba(160,200,255,.4)' : 'rgba(120,90,50,.35)'; g.fillRect(0, ry, w, 2); g.fillRect(0, ry + rh - 2, w, 2);
    // あしあと
    const fyy = ry + rh * 0.52, sp = u * 0.75, off = st.sx % (sp * 2);
    for (let k = 0; k < 12; k++) { const x = cx - u * 0.4 - k * sp - off + sp * 2; if (x > cx - u * 0.2) continue; const al = clamp(1 - (cx - x) / (cx + 10), 0, 1) * 0.5; g.fillStyle = (z === 3 ? 'rgba(200,225,255,' : 'rgba(90,60,25,') + al.toFixed(2) + ')'; g.beginPath(); g.ellipse(x, fyy + (k % 2 ? 5 : -5), u * 0.14, u * 0.07, 0, 0, TAU); g.fill(); }
    // めじるし
    for (const m of MS) { const span = m.m * 0.3, left = m.m - d; if (left <= span && left > -span * 0.4) sign(g, cx + left / span * (w * 0.62), ry + 2, h * 0.17, m, left <= 0); }
    chara(g, cx, fyy + u * 0.05, u);
    // 下の帯：つぎのめじるし
    const nx = MS.find(m => d < m.m), py = ry + rh + h * 0.025, phh = h - py - h * 0.025, f = Math.max(10.5, Math.min(14, h * 0.045));
    g.fillStyle = 'rgba(255,255,255,.9)'; rr(g, 8, py, w - 16, phh, 9); g.fill();
    g.font = '800 ' + f + 'px ' + FONT; g.textBaseline = 'middle'; g.fillStyle = '#14181d'; g.textAlign = 'left';
    if (nx) {
      const prev = MS[MS.indexOf(nx) - 1], base = prev ? prev.m : 0, p = clamp((d - base) / (nx.m - base), 0, 1);
      g.fillText('つぎ：' + nx.e + nx.n + '（' + nx.t + '）まで あと ' + fd(nx.m - d), 16, py + phh * 0.34, w - 32);
      g.fillStyle = '#e3e8e5'; rr(g, 16, py + phh * 0.62, w - 32, phh * 0.2, phh * 0.1); g.fill(); g.fillStyle = '#12806a'; rr(g, 16, py + phh * 0.62, Math.max(phh * 0.2, (w - 32) * p), phh * 0.2, phh * 0.1); g.fill();
    } else { g.fillText('🌕 月までのきょりを こえました！ 合計 ' + fd(d), 16, py + phh * 0.5, w - 32); }
    g.textAlign = 'right'; g.font = '800 ' + f + 'px ' + FONT; const zt = 'いま：' + ZN[z], zw = g.measureText(zt).width + 16; g.fillStyle = 'rgba(15,60,70,.78)'; rr(g, w - zw - 8, 8, zw, f + 12, 8); g.fill(); g.fillStyle = '#fff'; g.fillText(zt, w - 16, 8 + (f + 12) / 2);
    // 紙ふぶき
    for (const p of FX) { const al = 1 - p.life / p.max; g.save(); g.translate(p.x * w, p.y * h); g.rotate(p.sp + p.life * 6); g.globalAlpha = clamp(al * 1.4, 0, 1); g.fillStyle = p.c; g.fillRect(-5, -3, 10, 6); g.restore(); }
    g.globalAlpha = 1;
    const bn = st.banner;
    if (bn) {
      const k = RM ? 1 : clamp(bn.t / 0.25, 0, 1), out = RM ? 1 : clamp((bn.dur - bn.t) / 0.4, 0, 1), f1 = Math.max(17, h * 0.085), f2 = Math.max(11.5, h * 0.05);
      g.globalAlpha = out; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '800 ' + f2 + 'px ' + FONT; const w2 = g.measureText(bn.b).width; g.font = '900 ' + f1 + 'px ' + FONT; const w1 = g.measureText(bn.a).width;
      const bw = Math.min(w - 16, Math.max(w1, w2) + 36), bh = f1 + f2 + 26, bx = w / 2 - bw / 2, by = h * 0.3 - bh / 2 + (1 - k) * 14;
      g.fillStyle = 'rgba(15,60,70,.9)'; rr(g, bx, by, bw, bh, 16); g.fill(); g.fillStyle = '#fde68a'; g.fillText(bn.a, w / 2, by + 12 + f1 / 2, bw - 20); g.font = '800 ' + f2 + 'px ' + FONT; g.fillStyle = '#fff'; g.fillText(bn.b, w / 2, by + 18 + f1 + f2 / 2, bw - 20); g.globalAlpha = 1;
    }
  }

  // ---------- 動き ----------
  function celebrate(m, day) {
    st.banner = { a: m.e + ' ' + m.n + '！', b: fi(day) + '日目に、' + m.t + ' を こえた', t: 0, dur: 2.6 }; st.jump = 0.001;
    if (!RM) for (let i = 0; i < 40; i++) { const a = Math.random() * TAU, v = 0.2 + Math.random() * 0.5; FX.push({ x: 0.5, y: 0.3, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 0.25, life: 0, max: 0.9 + Math.random() * 0.7, c: ['#fde68a', '#f59e0b', '#1fae90', '#ffffff', '#f472b6'][i % 5], sp: Math.random() * 6 }); }
  }
  function update(dt) {
    st.t += dt;
    const p = st.play;
    if (p) {
      p.t += dt; const q = Math.min(1, p.t / p.dur), day = q >= 1 ? p.N : Math.max(1, Math.round(p.N * q * q)), d0 = D(st.day), d1 = D(day);
      if (day > st.day) { let hit = null; for (const m of MS) if (d0 < m.m && d1 >= m.m) hit = m; if (hit) celebrate(hit, reach(hit.m, cm())); }
      st.day = day; st.sx += dt * K.SPD; st.ph += dt * 9;
      if (q >= 1) { st.play = null; st.day = p.N; }
    }
    if (st.jump > 0) { st.jump += dt * 1.8; if (st.jump >= 1) st.jump = 0; }
    for (let i = FX.length - 1; i >= 0; i--) { const f = FX[i]; f.life += dt; f.x += f.vx * dt; f.y += f.vy * dt; f.vy += 0.9 * dt; if (f.life > f.max) FX.splice(i, 1); }
    if (st.banner) { st.banner.t += dt; if (st.banner.t > st.banner.dur) st.banner = null; }
    if (st.flipT < 1) st.flipT = Math.min(1, st.flipT + dt / 0.7);
  }
  const active = () => !!st.play || FX.length > 0 || !!st.banner || st.jump > 0 || st.flipT < 1;
  let raf = 0, last = 0;
  function frame(ts) { raf = 0; const dt = last ? Math.min(0.05, (ts - last) / 1000) : 1 / 60; last = ts; const fl = st.flipT < 1; update(dt); draw(); if (fl) drawStair(); ui(); if (active()) raf = requestAnimationFrame(frame); else { last = 0; ui(true); } }
  function wake() { if (!raf) raf = requestAnimationFrame(frame); }

  // ---------- 表示 ----------
  let uiKey = '';
  function ui(force) {
    const n = st.day, s = cm(), tot = steps(n), d = D(n), key = [n, s, st.mode, !!st.play, st.N].join('|');
    if (!force && key === uiKey) return; uiKey = key;
    $('miDay').textContent = fi(n); $('miHudS').textContent = '合計 ' + fd(d);
    $('miNT').textContent = fy(st.N); $('miHT').textContent = st.h + 'cm → 歩幅 ' + strideOf(st.h) + 'cm'; $('miST').textContent = st.s + 'cm';
    $('rDayL').textContent = fi(n) + '日目の歩数'; $('rDay').textContent = fi(n) + '歩';
    $('rSteps').textContent = fi(tot) + '歩'; $('rStepsS').textContent = fi(n) + '×' + fi(n + 1) + '÷2' + (big(tot) ? '（' + big(tot) + '歩）' : '');
    $('rDist').textContent = fd(d); $('rDistS').textContent = '歩幅 ' + s + 'cm のとき（めやす）';
    $('rOne').textContent = fi(n) + '歩'; $('rOneS').textContent = fd(n * s / 100) + '。1歩ずつふやすと ' + (tot / n >= 100 ? fi(tot / n) : (tot / n).toFixed(1)) + '倍';
    $('miCmp').innerHTML = MS.map(m => '<div><span>' + m.e + ' ' + m.n + '（' + m.t + '）</span><b>' + ratio(d, m.m, m.u) + '</b><small>' + (d >= m.m ? fi(reach(m.m, s)) + '日目に こえた' : 'こえるのは ' + fyD(reach(m.m, s))) + '</small></div>').join('');
    let note;
    if (st.play) note = '🚶 あるいています… ' + fi(n) + '日目。きょうは ' + fi(n) + '歩。';
    else note = fy(n) + 'つづけると、合計 ' + fi(tot) + '歩・' + fd(d) + '。さいごの日は、1日に ' + fi(n) + '歩（' + fd(n * s / 100) + '）あるきます。' + (n >= 20000 ? '1日にこれだけあるくのは、とても大変です（「もし、つづけられたら」の計算です）。' : '');
    $('miNote').textContent = note;
    $('miPlay').textContent = st.play ? '⏹ とめる' : '▶ あるく（1日目から）';
    for (const b of $('miDays').querySelectorAll('button')) b.classList.toggle('on', +b.dataset.d === st.N);
  }

  // ---------- そうさ ----------
  function setDay(n, keepSl) { n = clamp(Math.round(+n || 1), 1, K.DMAX); st.play = null; st.N = st.day = n; if (!keepSl) $('miN').value = day2sl(n); ui(true); draw(); }
  function play() {
    if (st.play) { st.play = null; st.day = st.N; ui(true); draw(); return; }
    if (RM) { st.day = st.N; ui(true); draw(); return; }
    st.day = 1; st.banner = null; st.play = { t: 0, dur: K.DUR, N: st.N }; ui(true); wake();
  }
  $('miPlay').addEventListener('click', play);
  $('miDays').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setDay(+b.dataset.d); });
  $('miN').addEventListener('input', e => setDay(sl2day(+e.target.value), true));
  $('miH').addEventListener('input', e => { st.h = +e.target.value; ui(true); draw(); });
  $('miS').addEventListener('input', e => { st.s = +e.target.value; ui(true); draw(); });
  function setMode(m) { st.mode = m === 's' ? 's' : 'h'; for (const b of $('miMode').querySelectorAll('button')) { const on = b.dataset.m === st.mode; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); } $('miHBox').hidden = st.mode !== 'h'; $('miSBox').hidden = st.mode !== 's'; ui(true); draw(); }
  $('miMode').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setMode(b.dataset.m); });
  document.addEventListener('visibilitychange', () => { if (document.hidden && st.play) { st.play = null; st.day = st.N; ui(true); } });

  // ---------- ② かいだんの図 ----------
  function drawStair() {
    const c = $('miStair'), [w, h, g] = fit(c), n = +$('miK').value, show = st.flip, e = RM ? 1 : 1 - Math.pow(1 - st.flipT, 3);
    g.clearRect(0, 0, w, h);
    const cs = Math.min((w - 24) / n, (h - 46) / (n + 1), 44), x0 = (w - cs * n) / 2, yb = h - 26, gap = Math.max(1, cs * 0.06);
    for (let i = 1; i <= n; i++) {
      const x = x0 + (i - 1) * cs;
      for (let k = 0; k < i; k++) { g.fillStyle = '#2f8fd8'; rr(g, x + gap, yb - (k + 1) * cs + gap, cs - gap * 2, cs - gap * 2, cs * 0.16); g.fill(); }
      if (show) { g.globalAlpha = e; const dy = -(1 - e) * cs * 2.5; for (let k = i; k < n + 1; k++) { g.fillStyle = '#f59e0b'; rr(g, x + gap, yb - (k + 1) * cs + gap + dy, cs - gap * 2, cs - gap * 2, cs * 0.16); g.fill(); } g.globalAlpha = 1; }
      if (cs >= 15) { g.fillStyle = '#14181d'; g.font = '700 ' + Math.min(13, cs * 0.55) + 'px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'top'; g.fillText(i, x + cs / 2, yb + 5); }
    }
    if (show && e >= 1) { g.strokeStyle = '#14181d'; g.lineWidth = 1.5; g.setLineDash([5, 4]); g.strokeRect(x0, yb - (n + 1) * cs, cs * n, cs * (n + 1)); g.setLineDash([]); }
    $('miKT').textContent = n + 'だん（' + n + '日）';
    $('miFlip').classList.toggle('on', show); $('miFlip').setAttribute('aria-pressed', show); $('miFlip').textContent = show ? '🟦 オレンジを はずす' : '🟧 もう1つ かさねる';
    const tot = steps(n), sum = n <= 8 ? Array.from({ length: n }, (_, i) => i + 1).join('+') : '1+2+3+…+' + n;
    $('miStairNote').textContent = show ? '青 ' + tot + 'こ ＋ オレンジ ' + tot + 'こ ＝ よこ' + n + '×たて' + (n + 1) + ' ＝ ' + n * (n + 1) + 'こ の長方形。青はその半分だから、' + sum + ' ＝ ' + n + '×' + (n + 1) + '÷2 ＝ ' + tot + '。'
      : '青いブロックは ' + sum + ' ＝ ' + tot + 'こ。「もう1つ かさねる」をおすと、長方形になります。';
  }
  $('miK').addEventListener('input', drawStair);
  $('miFlip').addEventListener('click', () => { st.flip = !st.flip; st.flipT = st.flip && !RM ? 0 : 1; drawStair(); if (st.flipT < 1) wake(); });

  // ---------- ③ グラフ ----------
  function nice(v) { const p = Math.pow(10, Math.floor(Math.log10(v))), m = v / p; return (m < 1.5 ? 1 : m < 3.5 ? 2 : m < 7.5 ? 5 : 10) * p; }
  const fx = v => v >= 1000 ? fi(v) : v >= 100 ? v.toFixed(0) : v >= 0.1 ? v.toFixed(2) : v.toFixed(3);
  function drawGraph() {
    const c = $('miGraph'), [w, h, g] = fit(c), r = +$('gR').value / 1000, N = +$('gN').value, L = 46, Rm = 14, Tp = 16, B = 28, pw = w - L - Rm, ph = h - Tp - B;
    const vc = compound(r, N), vl = linear(r, N), vd = compound(-r, N), ymax = vc * 1.06, lg = st.log, lo = lg ? Math.log10(st.down ? Math.min(1, vd) * 0.9 : 0.9) : 0, hi = lg ? Math.log10(ymax) : ymax;
    const X = n => L + n / N * pw, Y = v => Tp + (1 - ((lg ? Math.log10(Math.max(v, 1e-9)) : v) - lo) / (hi - lo)) * ph;
    g.clearRect(0, 0, w, h); g.font = '700 11px ' + FONT; g.textBaseline = 'middle';
    const ticks = [];
    if (lg) { for (let e = Math.ceil(lo); e <= Math.floor(hi); e++) ticks.push(Math.pow(10, e)); if (ticks.length < 2) ticks.push(1, ymax / 1.06); }
    else { const stp = nice(ymax / 4); for (let v = 0; v <= ymax; v += stp) ticks.push(v); }
    for (const v of ticks) { const y = Y(v); if (y < Tp - 1 || y > Tp + ph + 1) continue; g.strokeStyle = '#e6ebe8'; g.lineWidth = 1; g.beginPath(); g.moveTo(L, y); g.lineTo(w - Rm, y); g.stroke(); g.fillStyle = '#5d6b66'; g.textAlign = 'right'; g.fillText((v >= 10 || v === 0 ? fi(v) : fx(v)) + '倍', L - 4, y); }
    g.strokeStyle = '#9aa8a2'; g.beginPath(); g.moveTo(L, Tp); g.lineTo(L, Tp + ph); g.lineTo(w - Rm, Tp + ph); g.stroke();
    g.textAlign = 'center'; g.textBaseline = 'top'; g.fillStyle = '#5d6b66'; for (let i = 0; i <= 4; i++) { const n = Math.round(N * i / 4); g.textAlign = i === 4 ? 'right' : i === 0 ? 'left' : 'center'; g.fillText(n + '日', X(n), h - B + 6); }
    const line = (fn, col, lw, dash) => { g.strokeStyle = col; g.lineWidth = lw; g.setLineDash(dash || []); g.beginPath(); const stp = Math.max(1, Math.floor(N / 240)); for (let n = 0; n <= N; n += stp) { const x = X(n), y = Y(fn(n)); n ? g.lineTo(x, y) : g.moveTo(x, y); } g.lineTo(X(N), Y(fn(N))); g.stroke(); g.setLineDash([]); };
    if (st.down) line(n => compound(-r, n), '#8b929c', 2, [4, 4]);
    line(n => linear(r, n), '#2f8fd8', 2.5); line(n => compound(r, n), '#e8730c', 3);
    g.fillStyle = '#e8730c'; g.beginPath(); g.arc(X(N), Y(vc), 4.5, 0, TAU); g.fill(); g.fillStyle = '#2f8fd8'; g.beginPath(); g.arc(X(N), Y(vl), 4.5, 0, TAU); g.fill();
    g.textBaseline = 'middle'; g.textAlign = 'right'; g.font = '800 12px ' + FONT;
    g.fillStyle = '#b2560a'; g.fillText('かけ算 ' + fx(vc) + '倍', w - Rm - 9, clamp(Y(vc) + 12, Tp + 8, Tp + ph - 8));
    g.fillStyle = '#1f6fae'; g.fillText('たし算 ' + fx(vl) + '倍', w - Rm - 9, clamp(Y(vl) - 12, Tp + 26, Tp + ph - 8));
    g.textAlign = 'left'; g.font = '700 11.5px ' + FONT; const lx = L + 10; let ly = Tp + 12;
    g.fillStyle = '#e8730c'; g.fillRect(lx, ly - 2, 18, 4); g.fillStyle = '#14181d'; g.fillText('かけ算（毎日×' + (1 + r).toFixed(3) + '）', lx + 24, ly); ly += 17;
    g.fillStyle = '#2f8fd8'; g.fillRect(lx, ly - 2, 18, 4); g.fillStyle = '#14181d'; g.fillText('たし算（毎日＋' + r.toFixed(3) + '）', lx + 24, ly); ly += 17;
    if (st.down) { g.fillStyle = '#8b929c'; g.fillRect(lx, ly - 2, 7, 4); g.fillRect(lx + 11, ly - 2, 7, 4); g.fillStyle = '#14181d'; g.fillText('毎日×' + (1 - r).toFixed(3) + '（へる）', lx + 24, ly); }
    $('gRT').textContent = (r * 100).toFixed(1) + '%'; $('gNT').textContent = fy(N);
    $('gDown').classList.toggle('on', st.down); $('gDown').setAttribute('aria-pressed', st.down); $('gLog').classList.toggle('on', lg); $('gLog').setAttribute('aria-pressed', lg);
    let dbl = 0; for (let n = 1; n <= 5000; n++) if (compound(r, n) >= 2) { dbl = n; break; }
    $('gNote').textContent = 'はじめを1として、' + N + '日後：たし算は ' + fx(vl) + '倍、かけ算（' + (1 + r).toFixed(3) + 'の' + N + '乗）は 約' + fx(vc) + '倍。' + (st.down ? '毎日' + (r * 100).toFixed(1) + '%ずつへると 約' + fx(vd) + '倍。' : '') + 'かけ算が2倍をこえるのは ' + dbl + '日目です（計算）。';
  }
  $('gR').addEventListener('input', drawGraph); $('gN').addEventListener('input', drawGraph);
  $('gDown').addEventListener('click', () => { st.down = !st.down; drawGraph(); });
  $('gLog').addEventListener('click', () => { st.log = !st.log; drawGraph(); });

  // ---------- ④ スタンプ（この端末の中だけ） ----------
  const SKEY = 'mi_stamps';
  let stamps = [];
  try { const a = JSON.parse(localStorage.getItem(SKEY) || '[]'); if (Array.isArray(a)) stamps = a.filter(x => typeof x === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(x)); } catch (_) {}
  const save = () => { try { localStorage.setItem(SKEY, JSON.stringify(stamps)); } catch (_) {} };
  const p2 = v => String(v).padStart(2, '0');
  const dkey = d => d.getFullYear() + '-' + p2(d.getMonth() + 1) + '-' + p2(d.getDate());
  let fakeToday = null; const today = () => fakeToday ? new Date(fakeToday + 'T12:00:00') : new Date();
  const cal = { y: today().getFullYear(), m: today().getMonth() };
  function streak() { const set = new Set(stamps), d = today(); if (!set.has(dkey(d))) d.setDate(d.getDate() - 1); let n = 0; while (set.has(dkey(d))) { n++; d.setDate(d.getDate() - 1); } return n; }
  let clearArm = 0, popKey = '';
  function stampUI() {
    const tk = dkey(today()), done = stamps.includes(tk), n = stamps.length, sk = streak();
    $('miStampBtn').classList.toggle('done', done); $('miStampBtn').textContent = done ? '✅ きょうは おしたよ' : '👣 きょうのいっぽ';
    $('miStampStat').innerHTML = 'スタンプ <b>' + n + '</b>こ　／　つづけて <b>' + sk + '</b>日';
    $('calTitle').textContent = cal.y + '年 ' + (cal.m + 1) + '月';
    const first = new Date(cal.y, cal.m, 1).getDay(), dim = new Date(cal.y, cal.m + 1, 0).getDate(); let html = ['日', '月', '火', '水', '木', '金', '土'].map(x => '<div class="wd">' + x + '</div>').join('');
    for (let i = 0; i < first; i++) html += '<div class="emp"></div>';
    for (let d = 1; d <= dim; d++) { const k = cal.y + '-' + p2(cal.m + 1) + '-' + p2(d); html += '<div class="' + (stamps.includes(k) ? 'on ' : '') + (k === tk ? 'today ' : '') + (k === popKey ? 'pop' : '') + '">' + d + '</div>'; }
    $('miCal').innerHTML = html; popKey = '';
    $('miStampNote').textContent = n === 0 ? 'まだ スタンプは ありません。きょうの いっぽを、おしてみよう。'
      : 'スタンプ ' + n + 'こ。もし 1日目から 1歩ずつ ふやして あるいていたら、合計 ' + fi(steps(n)) + '歩（' + n + '×' + (n + 1) + '÷2）・' + fd(dist(n, cm())) + ' です。' + (done ? ' また あした！' : '');
    $('miClear').textContent = clearArm ? 'ほんとうに けす？ もう1回 おすと、けします' : 'スタンプを ぜんぶ けす';
  }
  function doStamp() {
    const t = today(), k = dkey(t); cal.y = t.getFullYear(); cal.m = t.getMonth(); clearArm = 0;
    if (!stamps.includes(k)) { stamps.push(k); stamps.sort(); save(); popKey = k; st.jump = 0.001; st.banner = { a: '👣 いっぽ！', b: 'スタンプ ' + stamps.length + 'こ目', t: 0, dur: 2 }; wake(); }
    stampUI();
  }
  $('miStampBtn').addEventListener('click', doStamp);
  $('calPrev').addEventListener('click', () => { cal.m--; if (cal.m < 0) { cal.m = 11; cal.y--; } stampUI(); });
  $('calNext').addEventListener('click', () => { cal.m++; if (cal.m > 11) { cal.m = 0; cal.y++; } stampUI(); });
  $('miUse').addEventListener('click', () => { if (stamps.length) { setDay(stamps.length); $('miWrap').scrollIntoView({ behavior: RM ? 'auto' : 'smooth', block: 'center' }); } });
  $('miClear').addEventListener('click', () => { if (!clearArm) { clearArm = 1; stampUI(); return; } clearArm = 0; stamps = []; save(); stampUI(); });

  // ---------- シェア ----------
  const shareText = () => '毎日1歩ずつふやして' + fy(st.N) + 'あるくと、合計' + fi(steps(st.N)) + '歩・' + fd(D(st.N)) + '（歩幅' + cm() + 'cmのめやす）。1.01の365乗は約' + compound(0.01, 365).toFixed(2) + '｜毎日いっぽシミュレーター';
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  let rz = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { draw(); drawStair(); drawGraph(); }, 120); });
  $('miN').value = day2sl(st.N); ui(true); draw(); drawStair(); drawGraph(); stampUI();

  // ---------- テスト用 ----------
  window.__t = {
    K, steps, compound, linear, stride: strideOf, dist, reach, fd,
    setDay(n) { setDay(n); return this.s; },
    setHeight(h) { st.h = clamp(Math.round(+h), K.HMIN, K.HMAX); $('miH').value = st.h; setMode('h'); return this.s; },
    setStride(c) { st.s = clamp(Math.round(+c), K.SMIN, K.SMAX); $('miS').value = st.s; setMode('s'); return this.s; },
    play() { play(); return !!st.play; },
    frames(n, dt) { for (let i = 0; i < (n || 1); i++) update(dt || 1 / 60); draw(); drawStair(); ui(true); return this.s; },
    stair(n, flip) { $('miK').value = n; if (flip !== undefined) { st.flip = !!flip; st.flipT = 1; } drawStair(); return $('miStairNote').textContent; },
    graph(r, n, down, log) { if (r) $('gR').value = Math.round(r * 1000); if (n) $('gN').value = n; st.down = !!down; st.log = !!log; drawGraph(); return $('gNote').textContent; },
    today(k) { fakeToday = k || null; const t = today(); cal.y = t.getFullYear(); cal.m = t.getMonth(); stampUI(); return dkey(t); },
    stamp() { doStamp(); return this.s.stamps; },
    clearStamps() { stamps = []; save(); clearArm = 0; stampUI(); return 0; },
    get s() { const n = st.day, s = cm(), d = D(n); return { N: st.N, day: n, mode: st.mode, h: st.h, strideCm: s, steps: steps(n), distM: +d.toFixed(3), zone: zoneOf(d), zoneName: ZN[zoneOf(d)], playing: !!st.play, banner: st.banner ? st.banner.a : null, fx: FX.length,
      stamps: stamps.length, streak: streak(), stampList: stamps.slice(), calTitle: $('calTitle').textContent, hud: $('miHudS').textContent, note: $('miNote').textContent, cmp: $('miCmp').textContent, stampNote: $('miStampNote').textContent, share: shareText(), reducedMotion: RM, running: !!raf }; },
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
    js = JS.replace("__CONST__", json.dumps(K, ensure_ascii=False))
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
    <h1>{H1}</h1>
    <p class="mi-req">💌 リクエストから生まれました：<b>「{esc(REQ)}」</b></p>
    <p class="lead">{esc(LEAD)}</p>
    <p class="mi-note" style="font-weight:400">{esc(NOTE)}</p>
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
    print(f"  365日: {ST1:,}歩 {fd(D1)}（マラソンまであと{GAP_MARA:.1f}m）  3650日: {ST10:,}歩 {fd(D10)}")
    print(f"  1.01^365={C365:.4f}  1+0.01*365={L365:.2f}  0.99^365={DN365:.4f}  2倍をこえる日={DBL}")
    for m in K["MS"]:
        print(f"  {m['n']}（{m['t']}）: 歩幅{S0:.0f}cmで {yrs(reach(m['m'], S0))}")
