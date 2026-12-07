# -*- coding: utf-8 -*-
"""りんごができるまでシミュレーター（2026-12-08・リクエスト「林檎ができるまで」）
   sims/ringo-dekiru-made/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_ringo_dekiru_made.py
   ① りんご畑の1年（冬→芽→花→受粉→摘果→ふくらむ→色づく→収穫→落葉）を再生
   ② 食べているのは花のどこ？（花→実の断面アニメ） ③ 種から育てる？接ぎ木で増やす？
   時期・大きさは、青森県「りんご生産情報」の黒石（りんご研究所）の平年値。"""
import html as H, io, json, os, sys, datetime

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "ringo-dekiru-made"
NAME = "りんごができるまでシミュレーター"
CAT = "ふしぎ・現象"
TITLE = "りんごができるまでシミュレーター｜りんご畑の1年（芽・花・受粉・摘果・収穫）と、食べている部分・接ぎ木のひみつ｜シミュラボ"
DESC = ("りんごの木の1年を、雪の冬から芽・花・ハチの受粉・摘果・実がふくらんで赤くなる収穫まで、アニメーションで早送りできるシミュレーター。"
        "同じ品種の花粉では実がつきにくいこと、実をへらすと大きくなること、食べている部分が花のどこから育つのか、"
        "種ではなく接ぎ木で増やす理由も体験できます。時期と大きさは青森県の平年値です。")
OG_T = "りんごができるまでシミュレーター"
OG_D = "雪の冬から、芽・花・ハチ・摘果・収穫まで、りんご畑の1年を早送り。同じ品種の花粉では実がつかない？食べているのは花のどこ？"
H1 = "りんごができるまで<br>シミュレーター"
LEAD = ("りんごの木の1年を早送りで見てみましょう。雪の中で休む冬、芽が出て花が咲く春、ハチが花粉を運び、"
        "農家の人が実をへらして（摘果）、夏から秋に実が大きく赤くなって、収穫されるまで。"
        "どの品種の花粉をつけるか、実をどれだけへらすかを、自分で決めることもできます。")
NOTE = ("💌 このシミュレーターは、リクエスト「林檎ができるまで」から作りました。"
        "時期と実の大きさは、青森県黒石市にある「りんご研究所」の平年値（何年分かの平均）を使っています。"
        "場所や年によって、何日もずれます（下の解説を見てください）。")


# ---------- データ（出どころは REFS。JS にもそのまま渡す） ----------
def md(s):
    m, d = map(int, s.split("-"))
    return (datetime.date(2026, m, d) - datetime.date(2026, 1, 1)).days


def jd(s):
    m, d = map(int, s.split("-"))
    return f"{m}月{d}日"


# 黒石（りんご研究所）の平年値。発芽・展葉・開花・満開・落花＝2006〜2025年の20か年平均（令和8年 りんご生産情報 第1号・第3号）
# 横径＝令和8年 第6〜14号の「平年」（6月1日だけ令和7年 第5号の「平年」）
VAR = {
    "fuji": {
        "n": "ふじ", "kind": "晩生種", "bud": "04-06", "leaf": "04-16", "bloom": "05-06", "full": "05-11", "fall": "05-15",
        "harvest": "11-04",   # めやす：令和8年は「平年より3日程度進み、無袋果は11月1日頃から」→平年は11月4日ごろと読んだ
        "color": "09-25",     # 色づき始め（絵のめやす）
        "size": [["06-01", 1.6], ["06-21", 3.6], ["07-01", 4.3], ["07-21", 5.6], ["08-21", 7.2], ["09-11", 8.0],
                 ["10-01", 8.5], ["10-21", 8.8], ["11-01", 8.9]],
        "wK": round(356 / 8.9 ** 3, 4),   # 重さ＝wK×横径³。11月1日の平年横径8.9cm・11月6日の平年果重356g（第14号）に合わせた
        "thin": 4, "weightTxt": "350グラム程度", "parents": "国光×デリシャス",
        "origin": "農林省園芸試験場東北支場（当時・青森県藤崎町）が育成、1962年（昭和37年）命名・登録",
        "harvestTxt": "11月上旬ごろ（遅くとも11月15日までに）",
    },
    "tsugaru": {
        "n": "つがる", "kind": "早生種", "bud": "04-05", "leaf": "04-18", "bloom": "05-06", "full": "05-11", "fall": "05-16",
        "harvest": "09-07",   # めやす：令和7年は黒石で9月7日頃から、令和8年は「平年よりやや進み9月5日頃から」の見込み
        "color": "08-12",
        "size": [["06-01", 1.9], ["06-21", 4.0], ["07-01", 4.8], ["07-21", 6.5], ["08-21", 8.2], ["09-11", 8.9]],
        "wK": round(248 / 8.2 ** 3, 4),   # 8月21日の平年横径8.2cm・8月26日の平年果重248g（第10号）に合わせた
        "thin": 3.5, "weightTxt": "300グラム程度", "parents": "ゴールデンデリシャス×紅玉",
        "origin": "青森県りんご試験場（いまの りんご研究所）が育成、1975年（昭和50年）品種登録",
        "harvestTxt": "9月上旬〜中旬",
    },
}
POLLEN = {  # 花粉：ふじ・つがる・王林は2倍体で、たがいに受粉できる。ジョナゴールドは3倍体で花粉親に向かない（青森県 H11 試験成績）
    "fuji": "ふじ", "tsugaru": "つがる", "ourin": "王林", "jona": "ジョナゴールド",
}
FULL_BY_AREA = [  # ふじの満開日の平年（令和8年 第3号）
    ("黒石市（りんご研究所）", "5.11", "5.4"), ("五戸町（県南果樹部）", "5.12", "5.6"), ("青森市浪岡", "5.12", "5.5"),
    ("弘前市独狐", "5.10", "5.4"), ("板柳町", "5.12", "5.6"), ("三戸町", "5.8", "5.2"),
]
THIN_STD = [("紅玉", "3頂芽に1果"), ("つがる・ジョナゴールド", "3.5頂芽に1果"), ("ふじ・王林・トキ など", "4頂芽に1果"),
            ("北斗", "4.5頂芽に1果"), ("陸奥・世界一", "5頂芽に1果")]


def stage_table():
    rows = [("🌱 芽が出る（発芽）", "bud", "芽の先がやぶれて、緑色が3つ以上見えた日"),
            ("🍃 葉が開く（展葉）", "leaf", "葉の形が1まいでも分かった日"),
            ("🌸 花が咲く（開花）", "bloom", "1本の木で1〜2この花が咲いた日"),
            ("🌼 満開", "full", "いちばん先の芽の花が70〜80%咲いた日"),
            ("🌬 花びらが散る（落花）", "fall", "いちばん先の芽の花が70〜80%散った日")]
    tr = "".join(f"<tr><td><b>{a}</b></td><td>{jd(VAR['fuji'][k])}</td><td>{jd(VAR['tsugaru'][k])}</td><td>{c}</td></tr>" for a, k, c in rows)
    tr += ("<tr><td><b>🧺 収穫のはじまり</b></td><td>11月上旬ごろ<br><small>（めやす）</small></td><td>9月上旬ごろ<br><small>（めやす）</small></td>"
           "<td>年ごとの見こみ（下の説明）から読んだ、めやす</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>できごと</th><th>ふじ</th><th>つがる</th><th>どう決める？</th></tr></thead>'
            f"<tbody>{tr}</tbody></table></div>")


def size_table():
    f = dict(VAR["fuji"]["size"]); t = dict(VAR["tsugaru"]["size"])
    keys = [k for k, _ in VAR["fuji"]["size"]]
    tr = "".join(f"<tr><td>{jd(k)}</td><td>{t[k]:.1f}cm</td><td>{f[k]:.1f}cm</td></tr>" if k in t else
                 f"<tr><td>{jd(k)}</td><td>（収穫ずみ）</td><td>{f[k]:.1f}cm</td></tr>" for k in keys)
    return ('<div class="tbl-scroll"><table><thead><tr><th>日付</th><th>つがる</th><th>ふじ</th></tr></thead>'
            f"<tbody>{tr}</tbody></table></div>")


def area_table():
    tr = "".join(f"<tr><td>{a}</td><td>{b.replace('.', '月')}日</td><td>{c.replace('.', '月')}日</td></tr>" for a, b, c in FULL_BY_AREA)
    return ('<div class="tbl-scroll"><table><thead><tr><th>場所（青森県）</th><th>ふじの満開日<br>（平年）</th><th>2026年の満開日</th></tr></thead>'
            f"<tbody>{tr}</tbody></table></div>")


def thin_table():
    tr = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in THIN_STD)
    return ('<div class="tbl-scroll"><table><thead><tr><th>品種</th><th>残す実のめやす</th></tr></thead>'
            f"<tbody>{tr}</tbody></table></div>")


FJ, TG = VAR["fuji"], VAR["tsugaru"]
W_FUJI = round(FJ["wK"] * 8.9 ** 3)
W_TSU = round(TG["wK"] * 8.8 ** 3)

FAQ = [
    ("りんごの花は、いつ咲きますか？",
     f"青森県黒石市の平年（2006〜2025年の平均）では、ふじもつがるも{jd(FJ['bloom'])}ごろに咲きはじめ、{jd(FJ['full'])}ごろに満開になります。"
     "同じ青森県でも、三戸町は黒石より3日ほど早く満開になります。年によってもずれ、2026年は平年より1週間ほど早く満開になりました。"),
    ("りんごは、同じ木の花粉で実がなりますか？",
     "ほとんどの品種は、同じ品種の花粉では実がなりません。これを「自家不和合性（じかふわごうせい）」といいます。"
     "そのため、りんご畑には花粉をくれる別の品種の木（受粉樹）を植えたり、人が別の品種の花粉をつけたり（人工授粉）、マメコバチというハチに運んでもらったりします。"),
    ("摘果（てきか）とは何ですか？",
     "りんごは1つの芽（花そう）に5つくらいの花が咲き、実もいくつもつきます。全部をならせると、1つの実に回る栄養が足りなくなり、小さなりんごしかできず、次の年の花もできにくくなります。"
     "そこで、よい実を残して、ほかの実を取るのが摘果です。青森県のめやすでは、ふじは4つの芽に1つ、つがるは3.5の芽に1つの実を残します。"),
    ("りんごの食べている部分は、花のどこですか？",
     "おもに、花のつけ根の部分（花托〈かたく〉。花びらやがく・おしべのつけ根もいっしょになった部分）が大きく育ったところです。"
     "めしべのもとの「子房」は、まん中の芯（種が入っている部屋）になります。りんごのおしりのギザギザは、花のがくのあとです。"),
    ("りんごの種をまくと、同じりんごがなりますか？",
     "なりません。種は、母親の木と、花粉をくれた父親の木の性質がまざってできるので、親とはちがうりんごになります。"
     "そのため、ふじの木をふやすときは、ふじの枝を別の木（台木）につなぐ「接ぎ木」をします。新しい品種を作るときは、反対に種から育てて、よいものを選びます。"),
    ("収穫は、いつですか？",
     f"品種によってちがいます。つがるは9月上旬〜中旬、ふじは11月上旬ごろが多く（青森県）、ふじは遅くとも11月15日までにとり終えるよう呼びかけられています。"
     "年によって数日ずれるので、毎年、実のかたさ・甘さ・でんぷんの量などを調べて、収穫の日を決めています。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "発芽・展葉・開花・満開・落花の日と、実の横径（よこの直径）は、青森県が発表している黒石市（りんご研究所）の平年値です。"
     "収穫の日・色づきはじめ・葉が落ちる日・雪の時期は、発表から読んだ「めやす」です。実の重さは横径から計算しためやす、"
     "摘果をしないときの大きさや甘さは、このページの簡単なモデルで、実際の数字ではありません。"),
]
REL = [("hana-jufun", "🌸", "受粉・花のつくりのシミュレーター（花から実へ）"), ("kougousei", "🌿", "光合成と呼吸のシミュレーション"),
       ("kisetsu-seibutsu", "🍂", "季節と生き物のシミュレーション"), ("mendel-iden", "🧬", "メンデルの法則・遺伝の規則性シミュレーター"),
       ("jibun-shokubutsu", "🌱", "自分だけの植物を作って育てる")]

QUIZ = [
    ("問1　ふじの木に、ふじの花粉だけをつけると、どうなる？",
     "<b>実がほとんどつきません</b>。りんごは同じ品種の花粉では受精しにくい「自家不和合性」という性質があるからです。つがるや王林など、別の品種の花粉が要ります。"),
    ("問2　ジョナゴールドの花粉は、受粉に使える？",
     "<b>使えません</b>。ジョナゴールドは「3倍体」という品種で、ちゃんとはたらく花粉が少ないため、花粉をあげる役には向きません（青森県の試験）。"),
    ("問3　りんごのおしりのギザギザは、花のどこ？",
     "<b>がく</b>です。花の時期に花びらの外がわにあった、緑色の小さな葉のような部分が、実のおしりに残っています。"),
    ("問4　ふじの木をふやすには？",
     "<b>接ぎ木</b>。種をまくと親とちがうりんごになるので、ふじの枝（穂木）を、根のついた別の木（台木）につないでふやします。"),
]

ARTICLE = f"""
<h2>りんごの木の1年（青森県黒石市の平年）</h2>
<p>上のアニメーションの日付は、青森県黒石市にある<b>りんご研究所</b>（青森県産業技術センター）が毎年はかっている記録の<b>平年値</b>（2006〜2025年の20年間の平均）です。青森県は、毎年「りんご生産情報」でこの記録を発表しています。</p>
{stage_table()}
<p>収穫のはじまりは年ごとに「見こみ」として発表されます。2026年は、ふじ（袋をかけない無袋のもの）が「平年より3日程度進み、11月1日ごろから」、つがるが「平年よりやや進み、9月5日ごろから」でした（2025年のつがるは9月7日ごろから）。ここから、平年をふじ11月4日ごろ、つがる9月7日ごろと読み、<b>めやす</b>として使っています。</p>

<h2>同じ青森県でも、場所と年で時期がちがう</h2>
<p>花の咲く日は、春の気温で決まります。同じ青森県の中でも、平年の満開日は数日ちがいます。また、暖かい春の年は早くなり、2026年は平年より1週間ほど早く満開になりました。青森県より暖かい地方では、花も収穫も、もっと早くなることが多いです。</p>
{area_table()}

<h2>同じ品種の花粉では、実がつかない（自家不和合性）</h2>
<p>りんごのほとんどの品種は、同じ品種の花粉がめしべについても受精しません。これを<b>自家不和合性</b>といいます。めしべが「自分と同じ型の花粉」を見分けて、花粉管がのびるのを止めてしまうしくみで、その型は<b>S遺伝子</b>で決まっています。</p>
<ul>
<li>りんご畑では、花粉をくれる別の品種の木（<b>受粉樹</b>）をまぜて植えたり、人が花粉をつけたり（人工授粉）します。</li>
<li>青森県では、<b>マメコバチ</b>という小さなハチに花粉を運んでもらう方法が広く使われ、機械で花粉をつけることも増えています。</li>
<li>S遺伝子の型が同じ品種どうしも受粉できません。また、<b>ジョナゴールド・北斗・陸奥</b>は「3倍体」という品種で、はたらく花粉が少ないため、花粉をあげる役には向きません。</li>
<li>最近、自分の花粉でも実がなる「自家和合性」をもつ品種（「Vered」）が見つかり、農研機構が、その性質を苗のうちに調べられるDNAマーカーを作りました。</li>
</ul>

<h2>摘果（てきか）で、実を大きく、おいしく</h2>
<p>りんごは1つの芽（<b>花そう</b>）から5つくらいの花が咲きます。まん中の<b>中心花</b>が先に咲き、まわりの<b>側花</b>が後から咲きます。受粉した花がみんな実になると、1つの実に回る栄養（葉が光合成で作った糖）が足りなくなり、小さな実にしかならず、次の年の花もできにくくなります。</p>
<p>そこで農家の人は、まず花がらから10〜15日後ごろに1つの花そうに1つだけ残し（<b>一つ成り摘果</b>）、そのあと木全体で残す数をへらします（<b>仕上げ摘果</b>）。青森県のめやすは、品種ごとに次のとおりです（「頂芽」は枝の先の芽）。</p>
{thin_table()}
<p>シミュレーターの「摘果しない」「半分だけ」は、どれだけ小さくなるかを、<b>このページで作った簡単なモデル</b>で計算しています（実の数がふえると、1つの実が使える栄養が少なくなる、という考え方）。本当の大きさや甘さは、木の元気さ・天気・葉の数でかわります。</p>

<h2>実は、夏から秋にかけて大きくなる</h2>
<p>実の大きさ（横の直径＝横径）の平年値です（黒石市・りんご研究所）。6月から8月にぐんぐん大きくなり、秋はゆっくりになります。</p>
{size_table()}
<p>実の重さは、横径から「重さ ＝ k ×（横径）³」で計算しためやすです。kは、ふじは11月の平年値（横径8.9cm・重さ356g）、つがるは8月の平年値（横径8.2cm・重さ248g）に合わせました。収穫のころの重さは、ふじ約{W_FUJI}g・つがる約{W_TSU}gになり、青森県の紹介（ふじ350グラム程度・つがる300グラム程度）とほぼ同じです。</p>
<p>実が赤くなるには、日光が必要です。農家の人は、実に影をつくる葉をつみとる「葉つみ」や、日の当たらない面を日なたに向ける「玉まわし」をして、色をつけます。</p>

<h2>食べているのは、花のどこ？</h2>
<p>中学校の理科では「めしべのもとの子房が実になる」と習います。りんごはちょっとちがって、子房をつつむ<b>花のつけ根の部分</b>（花托〈かたく〉。がく・花びら・おしべのつけ根もいっしょになった、つつのような部分）が大きく育ち、わたしたちが食べる部分になります。子房は、まん中の<b>芯</b>（種が入っている部屋）になります。このように、子房のほかの部分が大きくなった実を<b>偽果（ぎか）</b>ということがあります。</p>
<ul>
<li>りんごを横に切ると、芯に<b>星の形の5つの部屋</b>が見えます。めしべの5つの部屋（心皮）のあとです。</li>
<li>りんごのおしりのギザギザは<b>がく</b>のあと、上の細い軸（つる）は<b>花の柄</b>です。</li>
</ul>

<h2>種をまいても、ふじにはならない → 接ぎ木でふやす</h2>
<p>種は、母親の木と、花粉をくれた父親の木の性質がまざってできます。だから、ふじの実の種をまいて育てても、ふじとはちがうりんごになります。新しい品種づくりでは、これを使って、ねらった親どうしをかけ合わせて種から育て、できた実を食べくらべて選びます。新しい品種ができるまで、20年以上かかることもあります。</p>
<p>反対に、同じ品種をふやすときは<b>接ぎ木（つぎき）</b>をします。ふやしたい品種の枝（<b>穂木</b>）を、根のついた別の木（<b>台木</b>。マルバカイドウなど）に切り口を合わせてつなぎます。枝は、つないだ品種のままのびるので、ふじの枝からは、ふじの実がなります。台木は、根の強さや、木がどこまで大きくなるかを決める役目があり、木を低くおさえる「わい性台木」も使われています。</p>
<p>※品種によっては、自分で苗をふやすときに、品種を作った人（育成者）の許しが要る場合があります。</p>

<h2>このアニメの品種</h2>
<ul>
<li><b>ふじ</b>：{FJ['parents']}。{FJ['origin']}。{FJ['weightTxt']}。青森県のりんごの約半分がふじです。</li>
<li><b>つがる</b>：{TG['parents']}。{TG['origin']}。{TG['weightTxt']}。9月に食べられる早生種の代表です。</li>
</ul>

<h2>たしかめクイズ</h2>
<div class="rg-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>日付は黒石市の<b>平年</b>だけを使っています。ほかの場所・年では数日〜1週間以上ずれます。</li>
<li>収穫の日・色づきはじめ・葉が落ちる日・雪がつもる時期は、発表から読んだ、または絵のための<b>めやす</b>です。</li>
<li>6月1日より前の実の大きさは、絵のためのめやすです（6月1日の平年横径：ふじ1.6cm・つがる1.9cm）。</li>
<li>1本の木に描いている花そうは40こだけです。実の数・大きさは、見やすいように大きくかいています。</li>
<li>摘果をしない・半分だけのときの大きさ・甘さ・次の年の花は、簡単なモデルの<b>めやす</b>です。</li>
<li>袋をかける（有袋）・かけない（無袋）のちがい、病気や虫、天気の害は入れていません。</li>
<li>受粉は「花粉の品種」を1つ選ぶだけにしています。本当は、いろいろな品種の花粉がまざって運ばれます。</li>
</ul>
"""

REFS = [
    "青森県「りんご生産情報 第1号」（令和8年4月9日発表）https://www.pref.aomori.lg.jp/release/files/2026/80379.pdf （黒石・発芽日の平年：つがる4月5日・ふじ4月6日、展葉日の平年：つがる4月18日・ふじ4月16日／平年値＝2006〜2025年の20か年平均）",
    "青森県「りんご生産情報 第3号」（令和8年5月14日発表）https://www.pref.aomori.lg.jp/release/files/2026/80588.pdf （開花・満開・落花日の平年と2026年の値、各地の満開日、摘果の時期、品種別の標準的な着果程度：つがる3.5頂芽に1果・ふじ4頂芽に1果ほか）",
    "青森県「りんご生産情報 第5号」（令和7年6月4日発表）https://www.pref.aomori.lg.jp/release/files/2025/78270.pdf （6月1日の横径の平年：つがる1.9cm・ふじ1.6cm）",
    "青森県「りんご生産情報 第6号・第7号・第8号」（令和8年6月25日・7月9日・7月24日発表）https://www.pref.aomori.lg.jp/release/files/2026/80857.pdf ・ https://www.pref.aomori.lg.jp/release/files/2026/80954.pdf ・ https://www.pref.aomori.lg.jp/release/files/2026/81081.pdf （6月21日・7月1日・7月21日の横径の平年、成らせすぎは翌年の花芽形成をおさえる）",
    "青森県「りんご生産情報 第10号」（令和8年8月27日発表）https://www.pref.aomori.lg.jp/release/files/2026/81272.pdf （8月21日の横径の平年、つがるの平年果重248g、収穫始めは黒石で9月5日頃からの見込み）／同 令和7年 第10号 https://www.pref.aomori.lg.jp/release/files/2025/78790.pdf （9月7日頃からの見込み）",
    "青森県「りんご生産情報 第11号〜第14号」（令和8年9月17日〜11月6日発表）https://www.pref.aomori.lg.jp/release/files/2026/81438.pdf ・ https://www.pref.aomori.lg.jp/release/files/2026/81560.pdf ・ https://www.pref.aomori.lg.jp/release/files/2026/81643.pdf ・ https://www.pref.aomori.lg.jp/release/files/2026/81751.pdf （9月11日〜11月1日の横径の平年、ふじの収穫始めの見込み、ふじ（無袋）11月6日の平年果重356g、遅くとも11月15日までに収穫）",
    "青森県農林水産部りんご果樹課「青森りんご」（令和5年版）https://www.pref.aomori.lg.jp/soshiki/nourin/ringo/files/R5aomoriringo.pdf （品種紹介：ふじ・つがるの育成・登録年・親・重さ・収穫時期、毎月の作業、授粉とマメコバチ、1つの花そうに5つくらいの花・摘果、葉つみ・玉まわし、品種改良に20年以上）",
    "青森県「りんご育成系統『青り13号』の遺伝子型による交雑和合性の判定」（平成11年度 試験研究成果）https://www.pref.aomori.lg.jp/soshiki/nourin/nosui/files/H11-154-1.pdf （自家不和合性遺伝子型が同じ組み合わせは授粉に使えない、ジョナゴールド・北斗・陸奥は3倍体で花粉親に適さない）",
    "日本政策金融公庫「技術の窓 No.2765 リンゴの自家和合性遺伝子を選抜するDNAマーカーの開発」（農研機構 果樹茶業研究部門、令和8年8月25日）https://www.jfc.go.jp/n/finance/keiei/pdf/2765.pdf （リンゴは同じ品種の花粉では受精・結実しない／受粉樹の混植・人工受粉／「Vered」）",
    "富山県農林水産総合技術センター「マルバカイドウを台木としたリンゴの苗木育成技術」（令和3年度）https://taffrc.pref.toyama.jp/nsgc/fruit/ （マルバカイドウ台木に穂品種「ふじ」を接ぎ木する方法、自家増殖に育成者権者の許諾が要る場合）",
    "University of British Columbia, Biology 210 “Fruit Development” https://blogs.ubc.ca/biology210/lab/lab-9-angiosperms/fruit-development/ ／ Esau, K. (1977) “Anatomy of Seed Plants” （りんごの食べる部分は子房のまわりの花托・花筒が育ったもの、芯は子房（心皮）から）",
]

STAGE = r"""
<style>
.panel h2.rg-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.rg-h:first-child{margin-top:0}
.rg-row{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:8px 0}
.rg-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;min-width:5.5em}
.rg-chips button,.rg-seg button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink);min-height:38px;line-height:1.25}
.rg-chips button.on{background:#fef2f2;border-color:#dc2626;color:#991b1b}
.rg-chips button.ng{border-style:dashed}
.rg-chips.ask button{animation:rgPulse 1s ease-in-out infinite}
@keyframes rgPulse{0%,100%{box-shadow:0 0 0 0 rgba(220,38,38,.0)}50%{box-shadow:0 0 0 4px rgba(220,38,38,.25)}}
.rg-seg{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-bottom:10px}
.rg-seg button{border-radius:14px;padding:9px 6px;font-size:14px;min-height:54px}
.rg-seg button small{display:block;font-size:11.5px;font-weight:700;color:var(--ink-2)}
.rg-seg button.on{background:#b91c1c;border-color:#b91c1c;color:#fff}
.rg-seg button.on small{color:#fee2e2}
#rgWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #cbd5e1;background:#dbeafe}
#rgMain{display:block;width:100%;aspect-ratio:16/10;touch-action:pan-y}
#rgTime{display:block;width:100%;height:74px;touch-action:pan-y;cursor:pointer;background:#fff7ed;border-top:1px solid #fed7aa}
#rgWrap:fullscreen{display:flex;flex-direction:column;border-radius:0;border:0}
#rgWrap:fullscreen #rgMain{flex:1;aspect-ratio:auto;min-height:0}
.rg-ov{position:absolute;right:8px;top:8px;display:flex;gap:6px}
.rg-ov button{border:0;border-radius:999px;background:rgba(15,23,42,.78);color:#fff;font:inherit;font-weight:800;font-size:12.5px;padding:8px 12px;cursor:pointer;min-height:36px}
.rg-card{position:absolute;left:50%;top:64px;transform:translateX(-50%) translateY(-8px);width:min(470px,90%);background:rgba(255,255,255,.96);color:#1f2937;border-radius:14px;padding:9px 13px;font-size:13.5px;line-height:1.6;box-shadow:0 8px 24px rgba(0,0,0,.25);pointer-events:none;opacity:0;transition:opacity .35s,transform .35s;border-left:5px solid #dc2626}
.rg-card.show{opacity:1;transform:translateX(-50%) translateY(0)}
.rg-card b{display:block;font-size:14.5px;color:#991b1b}
.rg-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.rg-ctrl .btn{width:auto;padding:11px 18px;min-height:44px}
.rg-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:12px}
.rg-sum div{background:#fef2f2;border-radius:12px;padding:9px 7px;text-align:center;min-width:0}
.rg-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.rg-sum b{display:block;font-size:16px;color:#991b1b;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.rg-sum small{display:block;font-size:11px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.rg-note{font-size:13.5px;color:var(--ink);background:#fff7ed;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700}
.rg-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.rg-log{list-style:none;margin:12px 0 0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4px}
.rg-log li{display:flex;justify-content:space-between;gap:6px;font-size:12.5px;padding:6px 9px;border-radius:10px;background:#f8fafc;color:var(--ink-2)}
.rg-log li.ok{background:#fee2e2;color:#7f1d1d;font-weight:700}
.rg-log li.now{outline:2px solid #dc2626}
.rg-log li span:last-child{white-space:nowrap;font-variant-numeric:tabular-nums}
#rgChart{display:block;width:100%;aspect-ratio:16/7;border-radius:12px;background:#fff;border:1px solid var(--line);margin-top:12px}
#rgCut,#rgGraft{display:block;width:100%;aspect-ratio:16/10;border-radius:14px;background:#fffbeb;border:1px solid #fde68a}
#rgCutR{margin:0;display:block}
.rg-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.rg-quiz summary{cursor:pointer;font-weight:700}
.rg-quiz p{margin:8px 0 2px}
.article .seo-refs li{overflow-wrap:anywhere}
@media (max-width:640px){#rgMain{aspect-ratio:1/1}.rg-sum{grid-template-columns:repeat(2,minmax(0,1fr))}.rg-log{grid-template-columns:1fr}
 #rgChart{aspect-ratio:4/3}#rgCut,#rgGraft{aspect-ratio:1/1}.rg-card{font-size:12.5px;top:60px}.rg-lab{min-width:0;width:100%}.rg-chips button{font-size:12.5px;padding:8px 11px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="rg-h">① りんご畑の1年を早送り</h2>
    <div class="rg-seg" id="rgVar">
      <button type="button" data-v="fuji">🍎 ふじ<small>晩生種・11月に収穫</small></button>
      <button type="button" data-v="tsugaru">🍎 つがる<small>早生種・9月に収穫</small></button>
    </div>
    <div id="rgWrap">
      <canvas id="rgMain" aria-label="りんごの木の1年。冬の雪、芽、花、ハチ、実がふくらんで赤くなり収穫されるまで"></canvas>
      <canvas id="rgTime" aria-label="1月から12月までのタイムライン。なぞると日付を動かせます"></canvas>
      <div class="rg-ov"><button type="button" id="rgPlay2" aria-label="再生・一時停止">▶</button><button type="button" id="rgFs">⛶ 全画面</button></div>
      <div class="rg-card" id="rgCard"></div>
    </div>
    <p class="rg-hint">👆 下のカレンダーを指でなぞると、好きな日に動かせます。花が満開になると「どの花粉をつける？」、実がついたら「摘果する？」で止まります。</p>
    <div class="rg-ctrl">
      <button class="btn btn-primary" id="rgPlay" type="button">▶ 1年をスタート</button>
      <button class="btn btn-ghost" id="rgReset" type="button">↩ 1月1日にもどる</button>
    </div>
    <div class="rg-row rg-chips" id="rgSpd"><span class="rg-lab">⏩ 早送り</span>
      <button type="button" data-s="auto">おまかせ</button><button type="button" data-s="1">1秒で1日</button><button type="button" data-s="5">1秒で5日</button><button type="button" data-s="15">1秒で15日</button>
    </div>
    <div class="rg-row rg-chips" id="rgPol"><span class="rg-lab">🐝 受粉に使う花粉</span></div>
    <div class="rg-row rg-chips" id="rgThin"><span class="rg-lab">✂ 摘果</span>
      <button type="button" data-t="none">摘果しない</button><button type="button" data-t="half">半分だけ</button><button type="button" data-t="std" id="rgThinStd">県のめやす</button>
    </div>
    <div class="rg-sum">
      <div><span>きょう（平年）</span><b id="rgDate"></b><small id="rgDateS"></small></div>
      <div><span>いまの木</span><b id="rgStage"></b><small id="rgStageS"></small></div>
      <div><span>実の横径</span><b id="rgDiam"></b><small id="rgDiamS"></small></div>
      <div><span>実の重さ（めやす）</span><b id="rgWt"></b><small id="rgWtS"></small></div>
      <div><span>この木の実の数</span><b id="rgCnt"></b><small id="rgCntS"></small></div>
      <div><span>色づき</span><b id="rgCol"></b><small>絵のめやす</small></div>
      <div><span>甘さ（めやす）</span><b id="rgSw"></b><small id="rgSwS"></small></div>
      <div><span>次の年の花</span><b id="rgNx"></b><small>摘果のしかたで変わる</small></div>
    </div>
    <p class="rg-note" id="rgNote"></p>
    <canvas id="rgChart" aria-label="実の横径の平年値のグラフ。ふじとつがる"></canvas>
    <ul class="rg-log" id="rgLog"></ul>

    <h2 class="rg-h">② 食べているのは、花のどこ？</h2>
    <canvas id="rgCut" aria-label="りんごの花を縦に切った図が、実を縦に切った図に変わるアニメーション"></canvas>
    <div class="field" style="margin-top:8px"><label>🌸 花 → 🍎 実 <span class="hint">（<b id="rgCutV"></b>）</span></label><input type="range" id="rgCutR" min="0" max="1000" step="1" value="0" aria-label="花から実への変化"></div>
    <div class="rg-row rg-chips" id="rgCutB">
      <button type="button" id="rgCutPlay">▶ 花が実になるまで</button><button type="button" id="rgCutCol" class="on">🎨 色分け</button><button type="button" id="rgCutX">🔪 横に切る</button>
    </div>
    <p class="rg-note" id="rgCutNote"></p>

    <h2 class="rg-h">③ 種から育てる？ 接ぎ木でふやす？</h2>
    <canvas id="rgGraft" aria-label="ふじの種を育てると親とちがうりんごになり、接ぎ木をするとふじのままになるアニメーション"></canvas>
    <div class="rg-row rg-chips" id="rgGB">
      <button type="button" data-g="seed">🌱 ふじの種をまく</button><button type="button" data-g="graft">✂ ふじの枝を接ぎ木する</button>
    </div>
    <p class="rg-note" id="rgGNote"></p>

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
  const ease = t => t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
  const sm = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const D = __DATA__;
  const MD = s => { const [m, d] = s.split('-').map(Number); return D.cum[m - 1] + d - 1; };
  const dateJ = x => { const n = clamp(Math.floor(x), 0, 364); let m = 0; while (m < 11 && D.cum[m + 1] <= n) m++; return (m + 1) + '月' + (n - D.cum[m] + 1) + '日'; };
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  const EFONT = '"Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif';

  // ---------- 品種ごとの日付（年の初めから何日目） ----------
  const V = {};
  for (const k in D.v) {
    const o = D.v[k], q = { k, n: o.n, kind: o.kind, thin: o.thin, wK: o.wK, harvestTxt: o.harvestTxt };
    for (const f of ['bud', 'leaf', 'bloom', 'full', 'fall', 'harvest', 'color']) q[f] = MD(o[f]);
    q.size = o.size.map(([d, c]) => [MD(d), c]);
    q.thinA = q.fall + 10; q.thinB = q.fall + 15; q.thinC = q.fall + 45;   // 一つ成り摘果（落花10〜15日後）→仕上げ摘果
    V[k] = q;
  }
  const LEAF_Y = MD('11-01'), LEAF_F0 = MD('11-08'), LEAF_F1 = MD('11-30');    // 黄葉・落葉（めやす）
  const SNOW_OFF0 = MD('03-15'), SNOW_OFF1 = MD('04-08'), SNOW_ON0 = MD('12-01'), SNOW_ON1 = MD('12-22'); // 雪（めやす）
  const SNOWFALL_END = MD('03-10'), SNOWFALL_START = MD('11-25');
  const PRUNE0 = MD('01-25'), PRUNE1 = MD('03-31');
  const POL = D.pol, PK = Object.keys(POL);
  const compat = (v, p) => p !== v && p !== 'jona';

  const st = { v: 'fuji', day: 0, run: false, spd: 'auto', pol: 'tsugaru', thin: 'std', askPol: true, askThin: true, cut: 0, cutRun: false, cutCol: true, cutX: false, g: 'seed', gt: 0, gRun: false };
  let T = 0, dirty = true, card = { until: -1 }, prevDay = 0, lastStage = '';

  // ---------- 木の形（一度だけ作る） ----------
  const SEG = [], CL = [], LV = [];
  (function makeTree() {
    const R = rng(11);
    function br(x, y, a, len, w, dep) {
      const x2 = x + Math.sin(a) * len, y2 = y - Math.cos(a) * len;
      const bend = (R() - .5) * .12;
      SEG.push({ x, y, x2, y2, w, dep, cx: (x + x2) / 2 + Math.cos(a) * bend * len, cy: (y + y2) / 2 + Math.sin(a) * bend * len });
      if (dep >= 4) return;
      const n = dep === 0 ? 4 : (R() < .55 ? 2 : 3);
      for (let i = 0; i < n; i++) {
        let na;
        if (dep === 0) na = [-1.05, -.45, .4, 1.0][i] + (R() - .5) * .15;
        else na = a + (i - (n - 1) / 2) * (.5 + R() * .25) + (R() - .5) * .2;
        na = clamp(na, -1.45, 1.45);
        br(x2, y2, na, len * (dep === 0 ? .62 : .7 + R() * .1), w * .66, dep + 1);
      }
    }
    br(0, 0, 0, .3, .07, 0);
    const tips = SEG.filter(s => s.dep >= 2);
    for (let i = 0; i < 40; i++) { const s = tips[Math.floor(R() * tips.length)], t = .35 + R() * .65; CL.push({ x: lerp(s.x, s.x2, t) + (R() - .5) * .03, y: lerp(s.y, s.y2, t) + (R() - .5) * .02, r: R() }); }
    CL.sort((a, b) => a.x - b.x);
    CL.forEach((c, i) => c.i = i);
    for (let i = 0; i < 340; i++) { const s = tips[Math.floor(R() * tips.length)], t = R(); LV.push({ x: lerp(s.x, s.x2, t) + (R() - .5) * .09, y: lerp(s.y, s.y2, t) + (R() - .5) * .08, a: R() * 6.28, s: .7 + R() * .6, g: R() }); }
  })();

  // ---------- 実のリスト（品種・花粉・摘果で決まる） ----------
  let FR = [];
  function keepStd(i, th) { return th === 4 ? i % 4 === 0 : Math.floor((i + 1) * 2 / 7) > Math.floor(i * 2 / 7); }
  function buildFruits() {
    const v = V[st.v], R = rng(77 + (st.v === 'fuji' ? 0 : 5)), ok = compat(st.v, st.pol);
    FR = [];
    for (const c of CL) for (let j = 0; j < 3; j++) {
      const f = { c, j, dx: j === 0 ? 0 : (j === 1 ? -1 : 1) * .016, dy: j === 0 ? .004 : .012, var: (.94 + R() * .12) * (j ? .93 : 1), rm: 1e9, hv: 1e9, ph: R() * 6.28 };
      if (!ok) f.rm = v.fall + 5 + R() * 13;
      else {
        let keep;
        if (st.thin === 'none') keep = true;
        else if (st.thin === 'half') keep = j === 0 && c.i % 2 === 0;
        else keep = j === 0 && keepStd(c.i, v.thin);
        if (!keep) f.rm = j > 0 && st.thin !== 'none' ? v.thinA + R() * (v.thinB - v.thinA) : v.thinB + R() * (v.thinC - v.thinB);
        else f.hv = v.harvest + R() * 4;
      }
      FR.push(f);
    }
    dirty = true;
  }
  const keptCount = () => FR.filter(f => f.rm > 1e8).length;
  // 摘果のモデル（めやす）：100頂芽あたりの実の数 → 1つの実に回る栄養の比 → 重さの比 ＝（標準の数 ÷ 実の数）^0.35
  function thinModel(th) {
    const v = V[st.v], std = 100 / v.thin, n = th === 'none' ? 300 : th === 'half' ? 50 : std;
    const W = Math.min(1, Math.pow(std / n, .35));
    return { W, Df: Math.cbrt(W), sweet: th === 'none' ? 2 : th === 'half' ? 4 : 5, next: th === 'none' ? 'できにくい' : th === 'half' ? '少しへる' : 'よく咲く' };
  }
  // 平年の横径（cm）
  function diamAt(d, v) {
    v = v || V[st.v]; const s = v.size;
    if (d < v.fall) return 0;
    if (d <= s[0][0]) return lerp(.35, s[0][1], sm(v.fall, s[0][0], d) * .3 + (d - v.fall) / (s[0][0] - v.fall) * .7);
    for (let i = 1; i < s.length; i++) if (d <= s[i][0]) return lerp(s[i - 1][1], s[i][1], (d - s[i - 1][0]) / (s[i][0] - s[i - 1][0]));
    const a = s[s.length - 2], b = s[s.length - 1]; return b[1] + Math.min(.4, (b[1] - a[1]) / (b[0] - a[0]) * (d - b[0]));
  }
  function diamNow(d) { const v = V[st.v], m = thinModel(st.thin); const k = compat(st.v, st.pol) ? lerp(1, m.Df, sm(v.thinA, v.thinC + 30, d)) : 1; return diamAt(d) * k; }
  const redAt = d => { const v = V[st.v]; return clamp((d - v.color) / (v.harvest - v.color), 0, 1); };

  // ---------- 段階 ----------
  function stageAt(d) {
    const v = V[st.v], ok = compat(st.v, st.pol);
    if (d < v.bud) return { k: 'winter', e: '❄', n: '冬の休眠', s: d >= PRUNE0 && d <= PRUNE1 ? 'せん定（枝切り）の季節' : '雪の中で春を待つ' };
    if (d < v.leaf) return { k: 'bud', e: '🌱', n: '芽が出る', s: '発芽（平年 ' + dateJ(v.bud) + '）' };
    if (d < v.bloom - 7) return { k: 'leaf', e: '🍃', n: '葉が開く', s: '展葉（平年 ' + dateJ(v.leaf) + '）' };
    if (d < v.bloom) return { k: 'tsubomi', e: '🌷', n: 'つぼみ', s: 'こいピンクのつぼみ' };
    if (d < v.full) return { k: 'bloom', e: '🌸', n: '花が咲く', s: '開花（平年 ' + dateJ(v.bloom) + '）' };
    if (d < v.fall) return { k: 'full', e: '🐝', n: '満開・受粉', s: '満開（平年 ' + dateJ(v.full) + '）' };
    if (!ok && d < v.harvest) return d < v.fall + 20 ? { k: 'drop', e: '😢', n: '実が落ちる', s: '受粉できなかった' } : { k: 'nofruit', e: '🍃', n: '実のない木', s: '葉だけがしげる' };
    if (d < v.thinA) return { k: 'fall', e: '🌬', n: '花が散る・実がつく', s: '落花（平年 ' + dateJ(v.fall) + '）' };
    if (d < v.thinC + 5) return { k: 'thin', e: '✂', n: '摘果', s: d < v.thinB ? '一つ成り摘果' : '仕上げ摘果' };
    if (d < v.color) return { k: 'grow', e: '☀', n: '実がふくらむ', s: '葉で作った糖が実へ' };
    if (d < v.harvest) return { k: 'color', e: '🍎', n: '色づく', s: '葉つみ・玉まわし' };
    if (d < v.harvest + 6) return { k: 'harvest', e: '🧺', n: '収穫', s: v.harvestTxt };
    if (d < LEAF_F0) return { k: 'after', e: '🍂', n: '収穫のあと', s: '葉は秋まで光合成' };
    if (d < LEAF_F1 + 3) return { k: 'leaffall', e: '🍂', n: '葉が落ちる', s: '冬じたく（めやす）' };
    return { k: 'winter2', e: '❄', n: '冬', s: '雪の中で休む' };
  }
  const CARD = {
    winter: ['❄ 冬の休眠', 'りんごの木は葉を落として、雪の中で春を待っています。1月の終わりから3月に、農家の人は枝を切る「せん定」をして、日がよく当たる形にととのえます。'],
    bud: ['🌱 芽が出た（発芽）', () => `黒石市の平年では、${V[st.v].n}は${dateJ(V[st.v].bud)}ごろ。芽の先がやぶれて、緑色が見えはじめます。`],
    leaf: ['🍃 葉が開いた（展葉）', '葉が光合成をはじめます。この葉が作る糖が、あとで実を大きく、あまくします。'],
    tsubomi: ['🌷 つぼみがふくらむ', 'りんごのつぼみは、こいピンク色。1つの芽（花そう）から、5つくらいの花がまとまって咲きます。'],
    bloom: ['🌸 花が咲いた（開花）', 'まん中の「中心花」から先に咲き、まわりの「側花」があとから咲きます。花びらは白く、うすいピンクがまじります。'],
    full: ['🐝 満開！ ハチが花粉を運ぶ', 'りんごは、同じ品種の花粉ではほとんど実がつきません。下の「受粉に使う花粉」で、どの品種の花粉をつけるか選んでね。'],
    fall: ['🌬 花びらが散った（落花）', '受粉した花は、花びらが散ったあと、つけ根がふくらみはじめます。これが小さなりんごです。'],
    drop: ['😢 実が落ちてしまった', '同じ品種（または花粉の少ない品種）の花粉だったので、受精できず、小さな実は育たずに落ちました。1月にもどって、別の品種の花粉でためしてみよう。'],
    thin: ['✂ 摘果（てきか）', '1つの花そうに実がいくつもつきました。全部育てると小さくなるので、よい実を残して、ほかを取ります。下の「摘果」で決めてね。'],
    grow: ['☀ 実がふくらむ', '6月から8月に、実はぐんぐん大きくなります。葉が光合成で作った糖が、実に運ばれます。'],
    color: ['🍎 色づく', '日光が当たると赤くなります。実に影をつくる葉をつむ「葉つみ」や、実を回す「玉まわし」で、色をつけます。'],
    harvest: ['🧺 収穫！', () => `${V[st.v].n}の収穫は${V[st.v].harvestTxt}。1つずつ、手でていねいにもぎとります。`],
    leaffall: ['🍂 葉が落ちる', '秋の終わりに葉が黄色くなって落ち、木は冬じたくをします。来年の花の芽は、もう枝の先にできています。'],
    nofruit: ['🍃 実のない木', '花は咲いたのに、受粉できなかったので、この木には実がなりませんでした。'],
  };

  // ---------- キャンバス ----------
  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1);
    const pw = Math.round(w * d), ph = Math.round(h * d);
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    return [w, h, d];
  }
  function pill(c, W, Hh, text, x, y, align, col, size, bg) {
    c.font = `700 ${size || 12}px ${FONT}`; c.textBaseline = 'middle';
    const tw = c.measureText(text).width, w = tw + 14, hh = (size || 12) + 9;
    const x0 = clamp(align === 'c' ? x - w / 2 : align === 'r' ? x - w : x, 3, W - w - 3), y0 = clamp(y - hh / 2, 3, Hh - hh - 3);
    c.fillStyle = bg || 'rgba(255,255,255,.88)'; c.beginPath(); c.roundRect ? c.roundRect(x0, y0, w, hh, hh / 2) : c.rect(x0, y0, w, hh); c.fill();
    c.fillStyle = col || '#1f2937'; c.textAlign = 'left'; c.fillText(text, x0 + 7, y0 + hh / 2 + .5);
    return [x0, y0, w, hh];
  }
  const mix = (a, b, t) => { const pa = a.match(/\w\w/g).map(h => parseInt(h, 16)), pb = b.match(/\w\w/g).map(h => parseInt(h, 16)); return `rgb(${pa.map((v, i) => Math.round(lerp(v, pb[i], t))).join(',')})`; };
  function keyCol(keys, d) { for (let i = 1; i < keys.length; i++) if (d <= keys[i][0]) return mix(keys[i - 1][1], keys[i][1], (d - keys[i - 1][0]) / (keys[i][0] - keys[i - 1][0])); return keys[keys.length - 1][1]; }
  const SKY_T = [[0, '#c7d2dd'], [75, '#c9dbea'], [110, '#a7d3f5'], [140, '#8ccbff'], [200, '#5eb0f5'], [260, '#86bff0'], [300, '#a9c4dc'], [330, '#bcc6d0'], [365, '#c7d2dd']];
  const SKY_B = [[0, '#eef2f6'], [75, '#f1f5f9'], [110, '#e6f4fb'], [140, '#e0f5ff'], [200, '#d6efff'], [260, '#fdf0d8'], [300, '#f6e7cf'], [330, '#e8ecf0'], [365, '#eef2f6']];
  const GRASS = [[0, '#9aa38a'], [95, '#9aa073'], [120, '#8bc34a'], [160, '#6fae3c'], [220, '#5c9a35'], [280, '#93a245'], [310, '#a99a52'], [340, '#9a9478'], [365, '#9aa38a']];
  const snowAt = d => d < SNOW_OFF0 ? 1 : d < SNOW_OFF1 ? 1 - sm(SNOW_OFF0, SNOW_OFF1, d) : d > SNOW_ON0 ? sm(SNOW_ON0, SNOW_ON1, d) : 0;
  function leafAmt(d) { const v = V[st.v]; if (d < v.leaf - 3) return 0; if (d < LEAF_F0) return clamp((d - v.leaf + 3) / (MD('06-05') - v.leaf + 3), 0, 1); return 1 - sm(LEAF_F0, LEAF_F1, d); }
  function leafSize(d) { const v = V[st.v]; if (d < v.bud) return 0; return clamp((d - v.bud) / (MD('06-10') - v.bud), .12, 1); }
  const yellow = d => sm(LEAF_Y, LEAF_F0 + 8, d);

  const cv = $('rgMain'), ctx = cv.getContext('2d'), tc = $('rgTime'), tcx = tc.getContext('2d');
  let W = 600, Hh = 375, GEO = null;
  function geo(w, h) {
    const narrow = w / h < 1.2;
    const S = Math.min(h * .66, w * (narrow ? .62 : .5)), gy = h * .86;
    return { S, gy, tx: w * (narrow ? .44 : .4), px: w * (narrow ? .9 : .84), pS: S * (narrow ? .42 : .5), bx: w * (narrow ? .7 : .62), narrow };
  }
  const P = (g, x, y) => [g.tx + x * g.S, g.gy + y * g.S];
  const PP = (g, x, y) => [g.px + x * g.pS, g.gy + y * g.pS];

  // 粒子
  let PT = [];
  const MAXP = 420;
  function addP(p) { if (PT.length < MAXP) PT.push(p); }

  // ハチ
  const BEES = [];
  function beeTarget(onMain) { const c = CL[Math.floor(Math.random() * CL.length)]; return onMain ? { main: true, c } : { main: false, c }; }

  function drawTree(c, g, d, scaleFn, isPol) {
    const la = leafAmt(d), ls = leafSize(d), yl = yellow(d), snow = snowAt(d);
    const ptf = scaleFn;
    // 幹と枝
    c.lineCap = 'round';
    for (const s of SEG) {
      const [x1, y1] = ptf(g, s.x, s.y), [x2, y2] = ptf(g, s.x2, s.y2), [cx, cy] = ptf(g, s.cx, s.cy), w = s.w * (isPol ? g.pS : g.S);
      c.strokeStyle = '#5b4030'; c.lineWidth = Math.max(1.2, w); c.beginPath(); c.moveTo(x1, y1); c.quadraticCurveTo(cx, cy, x2, y2); c.stroke();
      if (snow > .35 && s.dep >= 1 && Math.abs(s.x2 - s.x) > Math.abs(s.y2 - s.y) * .3) { c.strokeStyle = `rgba(255,255,255,${(snow - .35) * 1.4})`; c.lineWidth = Math.max(1, w * .45); c.beginPath(); c.moveTo(x1, y1 - w * .4); c.quadraticCurveTo(cx, cy - w * .4, x2, y2 - w * .4); c.stroke(); }
    }
    // 芽（葉の前）
    const v = V[st.v];
    if (d >= v.bud - 12 && d < LEAF_F0 && la < .3) {
      const bt = sm(v.bud - 12, v.bud + 4, d);
      c.fillStyle = mix('7a5c3e', '9acd32', bt);
      for (const cl of CL) { const [x, y] = ptf(g, cl.x, cl.y); c.beginPath(); c.ellipse(x, y, 2.2 + bt * 1.5, 3 + bt * 2, 0, 0, 6.3); c.fill(); }
    }
    // 葉
    if (la > 0) {
      const n = Math.round(LV.length * la), base = isPol ? g.pS : g.S, sz = base * .028 * ls;
      for (let i = 0; i < n; i++) {
        const L = LV[i], [x, y] = ptf(g, L.x, L.y), sway = Math.sin(T * 1.4 + L.a * 3) * .08;
        const gcol = mix('4f9a2e', '7cbf3a', L.g), col = yl > 0 ? mix(L.g > .5 ? '4f9a2e' : '6aa834', L.g > .4 ? 'e0a526' : 'c2611f', clamp(yl * (.6 + L.g * .8), 0, 1)) : gcol;
        c.fillStyle = col; c.save(); c.translate(x, y); c.rotate(L.a + sway); c.beginPath(); c.ellipse(0, 0, sz * L.s, sz * L.s * .5, 0, 0, 6.3); c.fill(); c.restore();
      }
    }
  }
  function drawFlowers(c, g, d, ptf, isPol, polVar) {
    const v = isPol ? V[polVar === 'tsugaru' || polVar === 'fuji' ? polVar : 'fuji'] : V[st.v];
    const off = isPol ? (polVar === 'ourin' ? -2 : polVar === 'jona' ? -1 : 0) : 0;
    const b0 = v.bloom + off - 8, b1 = v.fall + off + 3;
    if (d < b0 || d > b1) return;
    const base = isPol ? g.pS : g.S, fs = base * .02;
    for (const cl of CL) {
      const [x, y] = ptf(g, cl.x, cl.y);
      for (let j = 0; j < 5; j++) {
        const a = j === 0 ? 0 : (j - .5) * 1.5 + cl.r, ox = j === 0 ? 0 : Math.cos(a) * fs * 1.5, oy = j === 0 ? -fs * .4 : Math.sin(a) * fs * 1.1;
        const open = sm(v.bloom + off + (j ? 1.5 : 0) + cl.r * 2 - 1, v.bloom + off + (j ? 3.5 : 2) + cl.r * 2, d);
        const fallT = sm(v.fall + off - 3 + cl.r * 3 + j * .4, v.fall + off + cl.r * 3 + j * .4, d);
        if (fallT >= 1) continue;
        const fx = x + ox, fy = y + oy;
        if (open < .05) { // つぼみ
          const gr = sm(b0, v.bloom + off, d);
          c.fillStyle = '#e8578a'; c.beginPath(); c.arc(fx, fy, fs * (.25 + .3 * gr), 0, 6.3); c.fill();
          continue;
        }
        const pr = fs * (.35 + .65 * open) * (1 - fallT * .7);
        c.globalAlpha = 1 - fallT;
        for (let p = 0; p < 5; p++) {
          const pa = p * 1.2566 + cl.r * 3 + j;
          const px = fx + Math.cos(pa) * pr * .6, py = fy + Math.sin(pa) * pr * .6;
          const gg = c.createRadialGradient(fx, fy, 0, px, py, pr * .7);
          gg.addColorStop(0, '#f9a8c5'); gg.addColorStop(.5, '#fff1f5'); gg.addColorStop(1, '#ffffff');
          c.fillStyle = open < .6 ? '#f7b6cd' : gg; c.beginPath(); c.arc(px, py, pr * .55, 0, 6.3); c.fill();
        }
        c.fillStyle = '#facc15'; c.beginPath(); c.arc(fx, fy, pr * .22, 0, 6.3); c.fill();
        c.globalAlpha = 1;
      }
    }
  }
  function appleCol(r, small) { return r <= 0 ? (small ? '#8fc63f' : '#a3cf4a') : r < .45 ? mix('a3cf4a', 'e8a93a', r / .45) : mix('e8a93a', 'd42a2f', (r - .45) / .55); }
  function drawApple(c, x, y, rad, red, ph, vk) {
    if (rad < .6) return;
    const col = appleCol(red, rad < 4);
    c.save(); c.translate(x, y); c.rotate(Math.sin(T * 1.3 + ph) * .06);
    // つる
    c.strokeStyle = '#6b4f2a'; c.lineWidth = Math.max(1, rad * .12); c.beginPath(); c.moveTo(0, -rad * .85); c.lineTo(rad * .1, -rad * 1.35); c.stroke();
    const g = c.createRadialGradient(-rad * .35, -rad * .35, rad * .1, 0, 0, rad * 1.1);
    g.addColorStop(0, '#fff7e0'); g.addColorStop(.22, col); g.addColorStop(1, red > .6 ? '#8f1a1f' : mix('5f8a26', '9b1c1c', red));
    c.fillStyle = g; c.beginPath(); c.moveTo(0, -rad * .78);
    c.bezierCurveTo(rad * .7, -rad * 1.15, rad * 1.18, -rad * .2, rad * .78, rad * .55); c.bezierCurveTo(rad * .5, rad * 1.05, -rad * .5, rad * 1.05, -rad * .78, rad * .55); c.bezierCurveTo(-rad * 1.18, -rad * .2, -rad * .7, -rad * 1.15, 0, -rad * .78); c.fill();
    if (vk === 'fuji' && red > .5 && rad > 5) { c.globalAlpha = (red - .5) * .6; c.strokeStyle = '#7f1d1d'; c.lineWidth = Math.max(.6, rad * .06); for (let i = -2; i <= 2; i++) { c.beginPath(); c.moveTo(i * rad * .28, -rad * .6); c.quadraticCurveTo(i * rad * .34, 0, i * rad * .22, rad * .7); c.stroke(); } c.globalAlpha = 1; }
    c.fillStyle = 'rgba(255,255,255,.35)'; c.beginPath(); c.ellipse(-rad * .35, -rad * .3, rad * .16, rad * .26, -.5, 0, 6.3); c.fill();
    c.restore();
  }
  function fruitR(g, dcm) { return dcm * g.S * .0066; }   // 見やすくするため大きめ
  function fruitPos(g, f) { const [x, y] = P(g, f.c.x + f.dx, f.c.y + f.dy); return [x, y + fruitR(g, Math.max(1.5, diamNow(st.day))) * 1.1]; }

  function drawMain() {
    const [w, h, dp] = fit(cv); W = w; Hh = h; const c = ctx; c.setTransform(dp, 0, 0, dp, 0, 0);
    const g = GEO = geo(w, h), d = st.day, v = V[st.v], snow = snowAt(d);
    // 空
    const sky = c.createLinearGradient(0, 0, 0, g.gy); sky.addColorStop(0, keyCol(SKY_T, d)); sky.addColorStop(1, keyCol(SKY_B, d));
    c.fillStyle = sky; c.fillRect(0, 0, w, h);
    // 太陽
    const sunY = h * (.2 - .08 * Math.sin((d - 80) / 365 * 6.283)), sunX = w * .9;
    const sg = c.createRadialGradient(sunX, sunY, 0, sunX, sunY, h * .14); sg.addColorStop(0, 'rgba(255,250,220,.95)'); sg.addColorStop(.25, 'rgba(255,236,170,.6)'); sg.addColorStop(1, 'rgba(255,236,170,0)');
    c.fillStyle = sg; c.beginPath(); c.arc(sunX, sunY, h * .14, 0, 6.3); c.fill();
    // 山（岩木山ふう）
    c.fillStyle = mix('8aa0b4', '7f97ad', .5); c.beginPath(); c.moveTo(0, g.gy - h * .12);
    c.quadraticCurveTo(w * .18, g.gy - h * .2, w * .3, g.gy - h * .3); c.quadraticCurveTo(w * .38, g.gy - h * .38, w * .46, g.gy - h * .28); c.quadraticCurveTo(w * .7, g.gy - h * .12, w, g.gy - h * .16); c.lineTo(w, g.gy); c.lineTo(0, g.gy); c.fill();
    const cap = Math.max(snow, d < MD('05-31') ? .6 : d > MD('11-10') ? .5 : 0);
    if (cap > 0) { c.fillStyle = `rgba(255,255,255,${.85 * cap})`; c.beginPath(); c.moveTo(w * .33, g.gy - h * .32); c.quadraticCurveTo(w * .38, g.gy - h * .385, w * .43, g.gy - h * .315); c.quadraticCurveTo(w * .4, g.gy - h * .3, w * .38, g.gy - h * .31); c.quadraticCurveTo(w * .36, g.gy - h * .295, w * .33, g.gy - h * .32); c.fill(); }
    // 遠くの木のならび
    c.fillStyle = mix('6d8f5a', 'a3b39a', snow); for (let i = 0; i < 14; i++) { const x = (i + .5) * w / 14, r = h * .035; c.beginPath(); c.arc(x, g.gy - h * .07, r, 0, 6.3); c.fill(); c.fillRect(x - 1, g.gy - h * .07, 2, h * .05); }
    // 地面
    c.fillStyle = keyCol(GRASS, d); c.fillRect(0, g.gy - h * .05, w, h);
    const gr = c.createLinearGradient(0, g.gy - h * .05, 0, h); gr.addColorStop(0, 'rgba(30,45,20,0)'); gr.addColorStop(1, 'rgba(30,45,20,.3)');
    c.fillStyle = gr; c.fillRect(0, g.gy - h * .05, w, h);
    if (snow > 0) { c.fillStyle = `rgba(250,252,255,${snow})`; c.beginPath(); c.moveTo(0, g.gy - h * .05); for (let x = 0; x <= w; x += 20) c.lineTo(x, g.gy - h * .05 - Math.sin(x * .03) * 3 * snow); c.lineTo(w, h); c.lineTo(0, h); c.fill(); }
    // 受粉樹（右おく）
    const pv = st.pol;
    c.save(); c.globalAlpha = .92; drawTree(c, g, d, PP, true); drawFlowers(c, g, d, PP, true, pv); c.restore();
    if (d >= v.bloom - 8 && d <= v.fall + 3) { const [lx, ly] = PP(g, 0, -1.15); pill(c, w, h, `受粉樹：${POL[pv]}`, lx, ly, 'c', compat(st.v, pv) ? '#166534' : '#991b1b', 11); }
    // 木のかげ
    c.fillStyle = 'rgba(0,0,0,.12)'; c.beginPath(); c.ellipse(g.tx + g.S * .05, g.gy + 4, g.S * .55 * Math.max(.3, leafAmt(d)), 8, 0, 0, 6.3); c.fill();
    // 本体の木
    drawTree(c, g, d, P, false);
    drawFlowers(c, g, d, P, false);
    // 実
    if (d >= v.fall - 1) {
      const dc = diamNow(d), red = redAt(d), ok = compat(st.v, st.pol);
      for (const f of FR) {
        if (d >= f.rm || d >= f.hv) continue;
        let dcm = dc * f.var;
        if (d < v.fall + 2) dcm *= sm(v.fall - 1, v.fall + 2, d);
        if (!ok) dcm = Math.min(dcm, .8) * (1 - sm(f.rm - 4, f.rm, d) * .4);
        if (f.rm < 1e8 && ok && d > f.rm - 3) dcm *= 1;
        const [x, y] = fruitPos(g, f); drawApple(c, x, y, Math.max(1.1, fruitR(g, dcm)), ok ? red : 0, f.ph, st.v);
      }
    }
    // かご（収穫）
    const hv = FR.filter(f => f.hv < 1e8 && d >= f.hv).length;
    if (d >= v.harvest - 1 && d < v.harvest + 40 && compat(st.v, st.pol)) {
      const a = d < v.harvest + 34 ? 1 : 1 - (d - v.harvest - 34) / 6, bx = g.bx, by = g.gy + h * .04, bw = Math.max(46, g.S * .16), bh = bw * .55;
      c.globalAlpha = clamp(a, 0, 1);
      for (let i = 0; i < Math.min(hv, 16); i++) { const r = bw * .12, col = i % 2; drawApple(c, bx - bw * .32 + (i % 5) * bw * .16, by - bh * .1 - Math.floor(i / 5) * r * 1.2, r, 1, i, st.v); }
      c.fillStyle = '#b7833f'; c.beginPath(); c.moveTo(bx - bw / 2, by); c.lineTo(bx + bw / 2, by); c.lineTo(bx + bw * .4, by + bh); c.lineTo(bx - bw * .4, by + bh); c.closePath(); c.fill();
      c.strokeStyle = '#8a5a26'; c.lineWidth = 1.2; for (let i = 1; i < 4; i++) { c.beginPath(); c.moveTo(bx - bw / 2 + bw * .03 * i, by + bh * i / 4); c.lineTo(bx + bw / 2 - bw * .03 * i, by + bh * i / 4); c.stroke(); }
      pill(c, w, h, `🧺 ${hv}こ`, bx, by + bh + 12, 'c', '#7c2d12', 11);
      c.globalAlpha = 1;
    }
    // 粒子
    for (const p of PT) drawP(c, p);
    // ハチ
    for (const b of BEES) drawBee(c, b);
    // 文字
    const sg2 = stageAt(d);
    pill(c, w, h, `${dateJ(d)}（平年）`, 10, 20, 'l', '#7c2d12', 13);
    pill(c, w, h, `${sg2.e} ${sg2.n}`, 10, 46, 'l', '#1f2937', 12.5);
    if (st.run) pill(c, w, h, '⏩ ' + spdText(), 10, 72, 'l', '#1e3a8a', 11);
  }
  function drawP(c, p) {
    c.save(); c.globalAlpha = clamp(p.a, 0, 1); c.translate(p.x, p.y); c.rotate(p.r || 0);
    if (p.k === 'snow') { c.fillStyle = '#fff'; c.beginPath(); c.arc(0, 0, p.s, 0, 6.3); c.fill(); }
    else if (p.k === 'petal') { c.fillStyle = p.c; c.beginPath(); c.ellipse(0, 0, p.s, p.s * .6 * Math.abs(Math.cos(p.f)), 0, 0, 6.3); c.fill(); }
    else if (p.k === 'leaf') { c.fillStyle = p.c; c.beginPath(); c.ellipse(0, 0, p.s, p.s * .5 * Math.abs(Math.cos(p.f)) + .5, 0, 0, 6.3); c.fill(); }
    else if (p.k === 'fruit') { c.rotate(-(p.r || 0)); drawApple(c, 0, 0, p.s, p.red, p.f, st.v); }
    else if (p.k === 'spark') { c.strokeStyle = p.c; c.lineWidth = 1.6; const s = p.s * (1 + (1 - p.a)); for (let i = 0; i < 4; i++) { c.rotate(Math.PI / 4); c.beginPath(); c.moveTo(0, -s * .3); c.lineTo(0, -s); c.stroke(); } }
    else if (p.k === 'ng') { c.strokeStyle = p.c; c.lineWidth = 2; const s = p.s; c.beginPath(); c.moveTo(-s, -s); c.lineTo(s, s); c.moveTo(s, -s); c.lineTo(-s, s); c.stroke(); }
    c.restore();
  }
  function drawBee(c, b) {
    const s = Math.max(4, GEO.S * .016);
    c.save(); c.translate(b.x, b.y); c.scale(b.dir, 1);
    c.fillStyle = 'rgba(255,255,255,.75)'; const fl = Math.sin(T * 60 + b.ph) * .5 + .5;
    c.beginPath(); c.ellipse(-s * .1, -s * .7, s * .45, s * (.25 + .25 * fl), -.4, 0, 6.3); c.fill();
    c.beginPath(); c.ellipse(s * .3, -s * .65, s * .4, s * (.2 + .2 * fl), .3, 0, 6.3); c.fill();
    c.fillStyle = '#3b2a1a'; c.beginPath(); c.ellipse(0, 0, s * .8, s * .55, 0, 0, 6.3); c.fill();
    c.fillStyle = '#e0a526'; c.fillRect(-s * .35, -s * .5, s * .22, s); c.fillRect(s * .1, -s * .5, s * .2, s);
    if (b.load) { c.fillStyle = b.pc; c.beginPath(); c.arc(-s * .1, s * .55, s * .3, 0, 6.3); c.fill(); }
    c.restore();
  }

  // ---------- タイムライン ----------
  const TPAD = 16;
  function drawTime() {
    const [w, h, dp] = fit(tc), c = tcx; c.setTransform(dp, 0, 0, dp, 0, 0);
    c.fillStyle = '#fff7ed'; c.fillRect(0, 0, w, h);
    const x0 = TPAD, x1 = w - TPAD, X = d => x0 + (x1 - x0) * d / 365, y = h * .56, v = V[st.v];
    // 季節の帯
    const band = [[0, SNOW_OFF1, '#dbeafe'], [SNOW_OFF1, MD('06-01'), '#dcfce7'], [MD('06-01'), MD('09-01'), '#bbf7d0'], [MD('09-01'), MD('11-30'), '#fed7aa'], [MD('11-30'), 365, '#dbeafe']];
    for (const [a, b, col] of band) { c.fillStyle = col; c.fillRect(X(a), y - 7, X(b) - X(a), 14); }
    c.fillStyle = 'rgba(220,38,38,.85)'; c.fillRect(X(0), y - 7, X(st.day) - X(0), 3);
    c.font = `700 10.5px ${FONT}`; c.fillStyle = '#9a3412'; c.textAlign = 'center'; c.textBaseline = 'top';
    const narrow = w < 520;
    for (let m = 0; m < 12; m++) { const xm = X(D.cum[m]); c.fillStyle = 'rgba(154,52,18,.35)'; c.fillRect(xm, y - 9, 1, 18); if (!narrow || m % 2 === 0) { c.fillStyle = '#9a3412'; c.fillText((m + 1) + '月', X(D.cum[m] + 15), y + 11); } }
    // 印
    const ok = compat(st.v, st.pol);
    const marks = [[v.bud, '🌱'], [v.full, '🌸'], [v.thinA, '✂'], [v.harvest, ok ? '🧺' : '✖'], [LEAF_F0 + 8, '🍂']].filter(m => !narrow || (m[1] !== '✂' && m[1] !== '🍂'));
    c.textBaseline = 'middle';
    for (const [d, e] of marks) { c.font = `${narrow ? 13 : 15}px ${EFONT}`; c.fillText(e, X(d), y - 20); }
    // 再生位置
    const px = X(st.day);
    c.strokeStyle = '#dc2626'; c.lineWidth = 2; c.beginPath(); c.moveTo(px, y - 12); c.lineTo(px, y + 9); c.stroke();
    c.fillStyle = '#dc2626'; c.beginPath(); c.arc(px, y, 6.5, 0, 6.3); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.arc(px, y, 2.5, 0, 6.3); c.fill();
  }

  // ---------- 実の大きさグラフ ----------
  const ch = $('rgChart'), chx = ch.getContext('2d');
  function drawChart() {
    const [w, h, dp] = fit(ch), c = chx; c.setTransform(dp, 0, 0, dp, 0, 0);
    c.clearRect(0, 0, w, h);
    const L = 40, R = 12, Tp = 30, B = 26, d0 = MD('05-01'), d1 = MD('11-30');
    const X = d => L + (w - L - R) * (d - d0) / (d1 - d0), Y = cm => h - B - (h - B - Tp) * cm / 10;
    c.font = `700 11px ${FONT}`; c.textBaseline = 'middle'; c.textAlign = 'right';
    for (let cm = 0; cm <= 10; cm += 2) { c.strokeStyle = '#eef0f3'; c.lineWidth = 1; c.beginPath(); c.moveTo(L, Y(cm)); c.lineTo(w - R, Y(cm)); c.stroke(); c.fillStyle = '#64748b'; c.fillText(cm + 'cm', L - 4, Y(cm)); }
    c.textAlign = 'center'; c.textBaseline = 'top';
    for (let m = 4; m <= 10; m++) { const x = X(D.cum[m]); c.strokeStyle = '#eef0f3'; c.beginPath(); c.moveTo(x, Tp); c.lineTo(x, h - B); c.stroke(); c.fillStyle = '#64748b'; c.fillText((m + 1) + '月', X(D.cum[m] + 15) > w - R ? x : X(D.cum[m] + 15), h - B + 5); }
    const cols = { fuji: '#b91c1c', tsugaru: '#ea580c' };
    for (const k of ['tsugaru', 'fuji']) {
      const v = V[k], on = k === st.v; c.strokeStyle = cols[k]; c.lineWidth = on ? 3 : 1.6; c.globalAlpha = on ? 1 : .45;
      c.setLineDash([]); c.beginPath(); c.moveTo(X(v.size[0][0]), Y(v.size[0][1])); for (const [d, cm] of v.size) c.lineTo(X(d), Y(cm)); c.stroke();
      c.setLineDash([3, 3]); c.beginPath(); c.moveTo(X(v.fall), Y(.35)); c.lineTo(X(v.size[0][0]), Y(v.size[0][1])); c.stroke(); c.setLineDash([]);
      c.fillStyle = cols[k]; for (const [d, cm] of v.size) { c.beginPath(); c.arc(X(d), Y(cm), on ? 3.5 : 2.5, 0, 6.3); c.fill(); }
      c.font = `${on ? 800 : 700} 11.5px ${FONT}`; c.fillStyle = cols[k]; c.textAlign = 'left'; c.textBaseline = 'middle';
      const lst = v.size[v.size.length - 1];
      if (k === 'fuji') { c.textAlign = 'right'; c.fillText('ふじ', X(lst[0]) - 4, Y(lst[1]) + 16); } else c.fillText('つがる', X(lst[0]) + 6, Y(lst[1]) + 12);
      // 収穫
      c.font = `12px ${EFONT}`; c.textAlign = 'center'; c.fillText('🧺', X(v.harvest), Y(diamAt(v.harvest, v)) - 14);
      c.globalAlpha = 1;
    }
    // いま
    if (st.day >= d0 && st.day <= d1) {
      const x = X(st.day); c.strokeStyle = 'rgba(220,38,38,.5)'; c.lineWidth = 1; c.beginPath(); c.moveTo(x, Tp); c.lineTo(x, h - B); c.stroke();
      const dn = diamNow(st.day), alive = FR.some(f => st.day < f.rm && st.day < f.hv) && st.day >= V[st.v].fall;
      if (alive) { c.fillStyle = '#dc2626'; c.beginPath(); c.arc(x, Y(dn), 5, 0, 6.3); c.fill(); }
    }
    c.font = `800 12px ${FONT}`; c.fillStyle = '#1f2937'; c.textAlign = 'left'; c.textBaseline = 'top';
    c.fillText(w < 420 ? '実の横径（平年・黒石）' : '実の横径（平年・黒石）　点＝発表の値　赤い点＝いま', 8, 8);
  }

  // ---------- 文字の更新 ----------
  function spdText() { if (st.spd === 'auto') return 'おまかせ（1秒で約' + Math.max(1, Math.round(autoSpd(st.day))) + '日）'; return '1秒で' + st.spd + '日'; }
  function ui(force) {
    if (!dirty && !force) return; dirty = false;
    const v = V[st.v], d = st.day, sg = stageAt(d), ok = compat(st.v, st.pol), m = thinModel(st.thin);
    document.querySelectorAll('#rgVar button').forEach(b => b.classList.toggle('on', b.dataset.v === st.v));
    document.querySelectorAll('#rgSpd button').forEach(b => b.classList.toggle('on', b.dataset.s === st.spd));
    document.querySelectorAll('#rgPol button').forEach(b => { b.classList.toggle('on', b.dataset.p === st.pol); b.classList.toggle('ng', !compat(st.v, b.dataset.p)); });
    document.querySelectorAll('#rgThin button').forEach(b => b.classList.toggle('on', b.dataset.t === st.thin));
    $('rgThinStd').textContent = `県のめやす（${v.thin}頂芽に1果）`;
    $('rgPol').classList.toggle('ask', st.run === false && st.waitPol === true);
    $('rgThin').classList.toggle('ask', st.run === false && st.waitThin === true);
    $('rgDate').textContent = dateJ(d); $('rgDateS').textContent = '青森県黒石市の平年で';
    $('rgStage').textContent = sg.e + ' ' + sg.n; $('rgStageS').textContent = sg.s;
    const alive = FR.filter(f => d >= v.fall && d < f.rm && d < f.hv).length, dn = diamNow(d);
    if (alive && ok) {
      $('rgDiam').textContent = (d < v.size[0][0] ? '約' + dn.toFixed(1) : dn.toFixed(1)) + 'cm';
      $('rgDiamS').textContent = d < v.size[0][0] ? '6月1日より前は絵のめやす' : st.thin === 'std' ? '平年値（発表の値をつないだ線）' : 'モデルで小さくしためやす';
      $('rgWt').textContent = '約' + Math.round(v.wK * dn * dn * dn) + 'g'; $('rgWtS').textContent = 'k×横径³で計算';
    } else if (!ok && d >= v.fall) { $('rgDiam').textContent = '—'; $('rgDiamS').textContent = '受粉できず実が育たない'; $('rgWt').textContent = '—'; $('rgWtS').textContent = ''; }
    else if (d >= v.harvest) { const hd = diamAt(v.harvest) * (ok ? m.Df : 1); $('rgDiam').textContent = hd.toFixed(1) + 'cm'; $('rgDiamS').textContent = '収穫のときの横径'; $('rgWt').textContent = '約' + Math.round(v.wK * hd * hd * hd) + 'g'; $('rgWtS').textContent = '収穫のときの重さ'; }
    else { $('rgDiam').textContent = '—'; $('rgDiamS').textContent = d < v.bloom ? 'まだ花も咲いていない' : '花のつけ根がふくらむ前'; $('rgWt').textContent = '—'; $('rgWtS').textContent = ''; }
    const hv = FR.filter(f => f.hv < 1e8 && d >= f.hv).length;
    $('rgCnt').textContent = d < v.fall ? (d >= v.bloom ? '花 ' + CL.length * 5 + 'こ' : '—') : alive + 'こ' + (hv ? ' ＋収穫' + hv + 'こ' : '');
    $('rgCntS').textContent = d < v.fall ? '花そう40こ×5つの花' : !ok ? '受粉できなかった' : d < v.thinA ? '摘果の前' : `摘果：${{ none: 'しない', half: '半分だけ', std: '県のめやす' }[st.thin]}`;
    $('rgCol').textContent = ok && d >= v.fall && d < v.harvest + 6 ? Math.round(redAt(d) * 100) + '%' : '—';
    $('rgSw').textContent = ok ? '★'.repeat(m.sweet) + '☆'.repeat(5 - m.sweet) : '—'; $('rgSwS').textContent = ok ? 'モデルのめやす（実の数が多いほど低い）' : '';
    $('rgNx').textContent = ok ? m.next : 'よく咲く';
    $('rgPlay').textContent = st.run ? '⏸ 一時停止' : d >= 364 ? '🔁 もう一度' : d > 0 ? '▶ つづける' : '▶ 1年をスタート';
    $('rgPlay2').textContent = st.run ? '⏸' : '▶';
    $('rgNote').textContent = noteText(sg);
    const L = [['🌱 発芽', v.bud], ['🍃 展葉', v.leaf], ['🌸 開花', v.bloom], ['🐝 満開', v.full], ['🌬 落花', v.fall], ['✂ 摘果', v.thinA], [ok ? '🧺 収穫（めやす）' : '✖ 実がならない', v.harvest], ['🍂 落葉（めやす）', LEAF_F0 + 8]];
    $('rgLog').innerHTML = L.map(([n, dd], i) => `<li class="${d >= dd ? 'ok' : ''} ${d >= dd && (i === L.length - 1 || d < L[i + 1][1]) ? 'now' : ''}"><span>${d >= dd ? '✅' : ''}${n}</span><span>${dateJ(dd)}</span></li>`).join('');
  }
  function noteText(sg) {
    const v = V[st.v], d = st.day, ok = compat(st.v, st.pol);
    if (st.waitPol && !st.run) return `🐝 満開です！ ${v.n}の花に、どの品種の花粉をつける？「受粉に使う花粉」をえらぶと、つづきが始まります。`;
    if (st.waitThin && !st.run) return `✂ 小さな実がたくさんつきました。「摘果」で、実をどれだけへらすか決めると、つづきが始まります。`;
    if (d === 0 && !st.run) return `👆「1年をスタート」をおすと、1月1日から${v.n}の木の1年が進みます。`;
    if (!ok && d >= v.fall) return `😢 ${POL[st.pol]}の花粉では、${v.n}は実がなりませんでした（${st.pol === st.v ? '同じ品種の花粉は受精できない＝自家不和合性' : 'ジョナゴールドは3倍体で、はたらく花粉が少ない'}）。`;
    if (sg.k === 'harvest' || sg.k === 'after' || sg.k === 'leaffall' || sg.k === 'winter2') { const m = thinModel(st.thin), hd = diamAt(v.harvest) * m.Df; return `🧺 ${v.n}を収穫しました。横径 約${hd.toFixed(1)}cm・重さ 約${Math.round(v.wK * hd ** 3)}g（めやす）。摘果：${{ none: 'しない', half: '半分だけ', std: '県のめやす' }[st.thin]}。`; }
    if (ok && d >= v.fall) return `🐝 ${POL[st.pol]}の花粉で受粉できました。${v.n}の収穫は${v.harvestTxt}（めやす）。`;
    return `${sg.e} ${sg.n}：${sg.s}`;
  }

  // ---------- 動かす ----------
  function autoSpd(d) {
    const v = V[st.v];
    const win = [[v.bloom - 8, v.fall + 4, 1.4], [v.thinA - 2, v.thinC, 3.2], [v.harvest - 8, v.harvest + 6, 1.8], [v.bud - 4, v.leaf + 4, 3], [LEAF_F0 - 3, LEAF_F1, 3], [v.color, v.harvest - 8, 5]];
    let s = 11;
    for (const [a, b, k] of win) if (d >= a && d <= b) s = Math.min(s, k);
    return s;
  }
  function showCard(k) {
    const cd = CARD[k]; if (!cd) return;
    const t = typeof cd[1] === 'function' ? cd[1]() : cd[1];
    $('rgCard').innerHTML = `<b>${cd[0]}</b>${t}`; card.until = T + 4.2;
  }
  function sim(dt) {
    T += dt;
    const v = V[st.v], d0 = st.day;
    if (st.run) {
      const sp = st.spd === 'auto' ? autoSpd(st.day) : +st.spd;
      let nd = st.day + sp * dt;
      if (st.askPol && d0 < v.full && nd >= v.full) { nd = v.full; st.run = false; st.waitPol = true; st.askPol = false; showCard('full'); card.until = T + 6; }
      else if (st.askThin && compat(st.v, st.pol) && d0 < v.thinA && nd >= v.thinA) { nd = v.thinA; st.run = false; st.waitThin = true; st.askThin = false; showCard('thin'); card.until = T + 6; }
      if (nd >= 364.99) { nd = 364.99; st.run = false; }
      st.day = nd; dirty = true;
      const sg = stageAt(st.day).k;
      if (sg !== lastStage) { if (!(sg === 'full' || sg === 'thin')) showCard(sg); lastStage = sg; }
    }
    events(prevDay, st.day, dt); prevDay = st.day;
    particles(dt);
    if (card.until >= 0 && T > card.until) card.until = -1;
  }
  // 日付をまたいだときのできごと（摘果で落ちる実・収穫で飛ぶ実）
  function events(a, b, dt) {
    if (!GEO || b <= a || b - a > 25) return;
    const g = GEO, v = V[st.v];
    for (const f of FR) {
      if (f.rm > a && f.rm <= b) { const [x, y] = fruitPos(g, f); const dcm = compat(st.v, st.pol) ? diamNow(f.rm) * f.var : .8; addP({ k: 'fruit', x, y, vx: (Math.random() - .5) * 30, vy: -10, s: Math.max(1.5, fruitR(g, dcm)), red: 0, a: 1, r: 0, f: f.ph, life: 3.5, ground: g.gy + 6 + Math.random() * 14, bounce: true }); }
      if (f.hv > a && f.hv <= b) { const [x, y] = fruitPos(g, f), tx = g.bx + (Math.random() - .5) * g.S * .08, ty = g.gy + Hh * .03, dur = .9; addP({ k: 'fruit', x, y, x0: x, y0: y, tx, ty, t: 0, dur, s: fruitR(g, diamNow(f.hv) * f.var), red: 1, a: 1, f: f.ph, arc: true, life: dur }); }
    }
  }
  function particles(dt) {
    if (!GEO) return;
    const g = GEO, d = st.day, v = V[st.v], w = W, h = Hh;
    // 雪
    if (d < SNOWFALL_END || d > SNOWFALL_START) { const n = Math.random() < dt * 26 ? 1 : 0; for (let i = 0; i < n; i++) addP({ k: 'snow', x: Math.random() * w, y: -5, vx: 0, vy: 22 + Math.random() * 22, s: 1.2 + Math.random() * 2.2, a: .9, life: 30, sway: Math.random() * 6, ground: g.gy + Math.random() * h * .12 }); }
    // 花びら
    const pf = sm(v.full - 1, v.full + 1, d) * (1 - sm(v.fall + 1, v.fall + 4, d));
    if (pf > 0 && Math.random() < dt * 18 * pf) { const cl = CL[Math.floor(Math.random() * CL.length)], [x, y] = P(g, cl.x, cl.y); addP({ k: 'petal', x, y, vx: 8 + Math.random() * 14, vy: 10 + Math.random() * 10, s: 2.5 + Math.random() * 2.5, a: 1, r: Math.random() * 6, vr: (Math.random() - .5) * 4, f: Math.random() * 6, c: Math.random() < .5 ? '#ffe4ec' : '#fff', life: 7, sway: Math.random() * 6, ground: g.gy + Math.random() * h * .1 }); }
    // 落ち葉
    const lf = sm(LEAF_F0 - 2, LEAF_F0 + 3, d) * (1 - sm(LEAF_F1 - 3, LEAF_F1 + 1, d));
    if (lf > 0 && Math.random() < dt * 16 * lf) { const L = LV[Math.floor(Math.random() * LV.length)], [x, y] = P(g, L.x, L.y); addP({ k: 'leaf', x, y, vx: 6 + Math.random() * 10, vy: 14 + Math.random() * 10, s: 3 + Math.random() * 3, a: 1, r: Math.random() * 6, vr: (Math.random() - .5) * 3, f: Math.random() * 6, c: Math.random() < .5 ? '#e0a526' : '#c2611f', life: 8, sway: Math.random() * 6, ground: g.gy + Math.random() * h * .1 }); }
    for (const p of PT) {
      p.life -= dt;
      if (p.arc) { p.t += dt / p.dur; const t = ease(clamp(p.t, 0, 1)); p.x = lerp(p.x0, p.tx, t); p.y = lerp(p.y0, p.ty, t) - Math.sin(t * Math.PI) * Hh * .12; if (p.t >= 1) p.a = 0; continue; }
      if (p.k === 'fruit') { p.vy += 380 * dt; p.x += p.vx * dt; p.y += p.vy * dt; if (p.y > p.ground) { p.y = p.ground; p.vy *= -.35; p.vx *= .6; } if (p.life < 1) p.a = p.life; continue; }
      p.x += (p.vx + Math.sin(T * 1.6 + (p.sway || 0)) * 10) * dt; p.y += p.vy * dt; if (p.vr) p.r += p.vr * dt; if (p.f != null) p.f += dt * 3;
      if (p.y > p.ground) { p.y = p.ground; p.vx = 0; p.vy = 0; p.vr = 0; p.a -= dt * .6; }
      if (p.k === 'spark' || p.k === 'ng') p.a -= dt * 1.4;
    }
    PT = PT.filter(p => p.a > 0 && p.life > 0 && p.x > -40 && p.x < w + 40);
    // ハチ
    const bi = sm(v.bloom - 1, v.bloom + 1, d) * (1 - sm(v.fall, v.fall + 2, d));
    const want = Math.round(7 * bi);
    while (BEES.length < want) BEES.push(newBee(Math.random() < .5));
    if (BEES.length > want) BEES.length = want;
    for (const b of BEES) {
      b.t += dt / b.dur; const t = clamp(b.t, 0, 1), e = ease(t);
      const [ax, ay] = b.from, [bx, by] = b.to;
      const nx = lerp(ax, bx, e) + Math.sin(t * 9 + b.ph) * 6, ny = lerp(ay, by, e) - Math.sin(t * Math.PI) * g.S * .12 + Math.cos(t * 13 + b.ph) * 4;
      b.dir = nx >= b.x ? 1 : -1; b.x = nx; b.y = ny;
      if (t >= 1) {
        if (b.toMain) { const ok = compat(st.v, st.pol); addP(ok ? { k: 'spark', x: bx, y: by, s: 7, a: 1, c: '#f59e0b', life: 1 } : { k: 'ng', x: bx, y: by, s: 4, a: 1, c: '#64748b', life: 1 }); }
        Object.assign(b, newBee(!b.toMain, [bx, by]));
      }
    }
  }
  function newBee(toMain, from) {
    const g = GEO, cm = CL[Math.floor(Math.random() * CL.length)], cp = CL[Math.floor(Math.random() * CL.length)];
    const pm = P(g, cm.x, cm.y), pp = PP(g, cp.x, cp.y);
    const f = from || (toMain ? pp : pm);
    return { from: f, to: toMain ? pm : pp, toMain, load: toMain, t: 0, dur: 1.4 + Math.random() * 1.2, ph: Math.random() * 6, x: f[0], y: f[1], dir: 1, pc: '#fde047' };
  }

  // ---------- ② 断面 ----------
  const ct = $('rgCut'), ctx2 = ct.getContext('2d');
  function drawCut() {
    const [w, h, dp] = fit(ct), c = ctx2; c.setTransform(dp, 0, 0, dp, 0, 0);
    c.fillStyle = '#fffbeb'; c.fillRect(0, 0, w, h);
    const t = st.cut, narrow = w < 520, u = Math.min(w * (narrow ? .26 : .2), h * .3), cx = narrow ? w * .5 : w * .42, cy = h * (narrow ? .5 : .52);
    const col = st.cutCol, rot = Math.PI * ease(sm(.82, 1, t)), grow = ease(sm(.12, .8, t));
    const HYP = col ? '#fdba74' : '#fff4d6', HYPs = col ? '#ea580c' : '#e7c77a', OV = col ? '#86efac' : '#f5f0dc', OVs = col ? '#16a34a' : '#cbbf8f';
    c.save(); c.translate(cx, cy); c.rotate(rot);
    // 座標：花の柄が下（+y）、花びらが上（-y）
    const R = lerp(.36, 1.0, grow) * u, hy = lerp(.1, 0, grow) * u;  // 花托（つぼ）の大きさ
    // 花の柄 → つる
    c.strokeStyle = '#7c5a2c'; c.lineWidth = lerp(.05, .06, grow) * u; c.lineCap = 'round';
    c.beginPath(); c.moveTo(0, hy + R * .85); c.lineTo(0, hy + R * .85 + lerp(.7, .38, grow) * u); c.stroke();
    // 花びら（だんだん散る）
    const pet = 1 - sm(.1, .3, t);
    if (pet > 0) {
      c.globalAlpha = pet;
      for (const s of [-1, 1]) { c.save(); c.translate(s * R * .7, hy - R * .55); c.rotate(s * (.6 + (1 - pet) * .8)); c.fillStyle = '#fde2ea'; c.strokeStyle = '#f9a8c5'; c.lineWidth = 1.5; c.beginPath(); c.ellipse(s * u * .35, -u * .22, u * .42, u * .2, 0, 0, 6.3); c.fill(); c.stroke(); c.restore(); }
      c.globalAlpha = 1;
    }
    // 花托（つぼの形 → 丸い実）
    const top = hy - R * lerp(.55, .92, grow);
    c.fillStyle = HYP; c.strokeStyle = HYPs; c.lineWidth = 2.5;
    c.beginPath(); c.moveTo(-R * lerp(.5, .22, grow), top);
    c.bezierCurveTo(-R * lerp(.7, 1.25, grow), top + R * lerp(.2, .05, grow), -R * lerp(.75, 1.15, grow), hy + R * .85, 0, hy + R * .85);
    c.bezierCurveTo(R * lerp(.75, 1.15, grow), hy + R * .85, R * lerp(.7, 1.25, grow), top + R * lerp(.2, .05, grow), R * lerp(.5, .22, grow), top);
    c.quadraticCurveTo(0, top + R * lerp(.25, .12, grow), -R * lerp(.5, .22, grow), top); c.fill(); c.stroke();
    // 皮（実になると赤）
    if (grow > .5 && !col) { c.strokeStyle = `rgba(200,30,42,${(grow - .5) * 2})`; c.lineWidth = 4; c.stroke(); }
    if (grow > .5 && col) { c.strokeStyle = `rgba(200,30,42,${(grow - .5) * 1.4})`; c.lineWidth = 3; c.stroke(); }
    // 子房 → 芯
    const oy = hy + R * .05, ow = lerp(.16, .3, grow) * u, oh = lerp(.2, .36, grow) * u;
    c.fillStyle = OV; c.strokeStyle = OVs; c.lineWidth = 2;
    c.beginPath(); c.moveTo(0, oy - oh); c.bezierCurveTo(ow * 1.3, oy - oh * .6, ow * 1.3, oy + oh * .6, 0, oy + oh); c.bezierCurveTo(-ow * 1.3, oy + oh * .6, -ow * 1.3, oy - oh * .6, 0, oy - oh); c.fill(); c.stroke();
    // 胚珠 → 種
    for (const s of [-1, 1]) { const sx = s * ow * .38, sy = oy + oh * .05, ss = lerp(.03, .075, grow) * u; c.fillStyle = grow > .55 ? mix('d6c38e', '4a2c17', sm(.55, .8, t)) : '#fef9c3'; c.strokeStyle = '#78350f'; c.lineWidth = 1; c.beginPath(); c.ellipse(sx, sy, ss * .6, ss, s * .25, 0, 6.3); c.fill(); c.stroke(); }
    // めしべ（花柱）
    const sty = 1 - sm(.25, .55, t);
    c.strokeStyle = `rgba(22,163,74,${.3 + .7 * sty})`; c.lineWidth = 2.5;
    for (const s of [-1, 0, 1]) { c.beginPath(); c.moveTo(s * ow * .2, oy - oh); c.lineTo(s * u * .06 * (1 - grow * .7), top - lerp(.35, .06, grow) * u); c.stroke(); }
    // おしべ
    const stam = 1 - sm(.2, .6, t) * .75;
    c.strokeStyle = `rgba(234,179,8,${stam})`; c.lineWidth = 1.5;
    for (let i = -3; i <= 3; i++) { if (!i) continue; const bx = Math.sign(i) * R * lerp(.42, .2, grow), by = top + R * .04, L = lerp(.3, .08, grow) * u; const ex = bx + i * u * .025, ey = by - L; c.beginPath(); c.moveTo(bx, by); c.lineTo(ex, ey); c.stroke(); c.fillStyle = `rgba(202,138,4,${stam})`; c.beginPath(); c.arc(ex, ey, 2.4, 0, 6.3); c.fill(); }
    // がく
    c.fillStyle = '#65a30d';
    for (const s of [-1, 1]) { c.beginPath(); c.moveTo(s * R * lerp(.5, .22, grow), top + 2); c.lineTo(s * R * lerp(.85, .32, grow), top - lerp(.22, .1, grow) * u); c.lineTo(s * R * lerp(.6, .15, grow), top + 1); c.fill(); }
    c.restore();
    // ラベル（回転を考えて位置を出す）
    const rp = (x, y) => [cx + x * Math.cos(rot) - y * Math.sin(rot), cy + x * Math.sin(rot) + y * Math.cos(rot)];
    // ラベル：回転後の画面上の位置から、左右どちらに出すかを決め、重ならないように上下にずらす
    const fr = t > .55, showLab = !(t > .8 && t < .97);
    const L = narrow ? 6 : cx - u * 1.6, Rr = narrow ? w - 6 : cx + u * 1.6, fsz = narrow ? 11 : 12;
    const N = (a, b) => narrow ? b : a;
    const LB = [
      [fr ? N('食べる部分（花托などが育った）', '食べる部分') : N('花托（花のつけ根）', '花托'), fr ? R * .55 : -R * .8, hy + R * .25, col ? '#c2410c' : '#1f2937', 'l', 0],
      [fr ? N('芯（子房が育った・種のへや）', '芯（子房から）') : N('子房（めしべのもと）', '子房'), ow * .9, oy - oh * .3, col ? '#15803d' : '#1f2937', 'r', -24],
      [fr ? N('種（胚珠が育った）', '種') : N('胚珠（種のもと）', '胚珠'), fr ? -ow * .38 : ow * .38, oy + oh * .05, '#78350f', 'r', 30],
      [fr ? N('がくのあと（おしりのギザギザ）', 'がくのあと') : 'がく', R * lerp(.75, .27, grow), top - lerp(.12, .05, grow) * u, '#3f6212', 'r', fr ? 10 : -30],
      [fr ? N('つる（花の柄だった）', 'つる') : '花の柄', 0, hy + R * .85 + lerp(.5, .3, grow) * u, '#7c5a2c', fr ? 'l' : 'r', 0],
    ];
    if (!fr) LB.push(['めしべ', 0, hy - R * .55 - .25 * u, '#166534', 'l', -40]);
    if (showLab) {
      const items = LB.map(([txt, px, py, color, pref, dy]) => { const [x, y] = rp(px, py); const side = x < cx - 6 ? 'l' : x > cx + 6 ? 'r' : pref; return { txt, x, y, color, side, ty: y + dy }; });
      for (const sd of ['l', 'r']) {
        const g2 = items.filter(o => o.side === sd).sort((a, b) => a.ty - b.ty);
        for (let k = 0; k < g2.length; k++) { g2[k].ty = clamp(g2[k].ty, 40, h - 14); if (k && g2[k].ty < g2[k - 1].ty + 26) g2[k].ty = g2[k - 1].ty + 26; }
        for (let k = g2.length - 1; k >= 0; k--) { if (g2[k].ty > h - 14) g2[k].ty = h - 14; if (k < g2.length - 1 && g2[k].ty > g2[k + 1].ty - 26) g2[k].ty = g2[k + 1].ty - 26; }
      }
      for (const o of items) {
        c.font = `700 ${fsz}px ${FONT}`; const tw = c.measureText(o.txt).width + 14;
        const tx = o.side === 'l' ? L : Rr, ex = o.side === 'l' ? L + tw : Rr - tw;
        c.strokeStyle = 'rgba(31,41,55,.5)'; c.lineWidth = 1; c.beginPath(); c.moveTo(o.x, o.y); c.lineTo(ex, o.ty); c.stroke();
        c.fillStyle = '#1f2937'; c.beginPath(); c.arc(o.x, o.y, 2.6, 0, 6.3); c.fill();
        pill(c, w, h, o.txt, tx, o.ty, o.side, o.color, fsz, 'rgba(255,255,255,.95)');
      }
    }
    // 横に切った図
    if (st.cutX) {
      const r = Math.min(w, h) * (narrow ? .11 : .17), x = narrow ? w - r - 12 : w - r - 18, y = narrow ? r + 46 : r + 22, gr2 = Math.max(.25, grow);
      c.fillStyle = 'rgba(255,255,255,.96)'; c.strokeStyle = '#e5e7eb'; c.beginPath(); c.arc(x, y, r + 8, 0, 6.3); c.fill(); c.stroke();
      c.fillStyle = col ? '#fdba74' : '#fff4d6'; c.strokeStyle = grow > .5 ? '#c81e2a' : '#e7c77a'; c.lineWidth = 3; c.beginPath(); c.arc(x, y, r * gr2 + r * .1, 0, 6.3); c.fill(); c.stroke();
      c.fillStyle = col ? '#86efac' : '#f5f0dc'; c.strokeStyle = col ? '#16a34a' : '#b8a36a'; c.lineWidth = 1.5; c.beginPath();
      for (let i = 0; i <= 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, rr = (i % 2 ? .18 : .42) * r * Math.max(.5, gr2); c.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } c.closePath(); c.fill(); c.stroke();
      for (let i = 0; i < 5; i++) { const a = -Math.PI / 2 + i * Math.PI * 2 / 5, rr = .26 * r * Math.max(.5, gr2); c.fillStyle = grow > .55 ? '#4a2c17' : '#fef9c3'; c.beginPath(); c.ellipse(x + Math.cos(a) * rr, y + Math.sin(a) * rr, 2.6 + 2 * grow, 4 + 3 * grow, a + Math.PI / 2, 0, 6.3); c.fill(); }
      if (narrow) pill(c, w, h, '横に切ると5つのへや', x, y - r - 16, 'c', '#1f2937', 10.5); else pill(c, w, h, '横に切ると：星形の5つのへや', x, y + r + 14, 'c', '#1f2937', 11);
    }
    pill(c, w, h, t < .3 ? '🌸 花を縦に切ったところ' : t < .82 ? '🌱 花がらのあと、つけ根がふくらむ' : '🍎 実を縦に切ったところ', 10, 18, 'l', '#7c2d12', 12.5);
  }
  function cutNote() {
    const t = st.cut;
    if (t < .3) return '🌸 りんごの花では、めしべのもと（子房）が、花のつけ根（花托）の中にうまっています。色分けで、どこが何になるか見てみよう。';
    if (t < .82) return '🌱 受粉したあと、花びらとおしべはしおれ、子房をつつむ花のつけ根が大きくふくらんでいきます。';
    return '🍎 食べているのは、おもに花のつけ根（オレンジ色）が育った部分。子房（緑色）は芯に、胚珠は種になりました。おしりのギザギザは「がく」のあとです。';
  }

  // ---------- ③ 種・接ぎ木 ----------
  const gc = $('rgGraft'), gcx = gc.getContext('2d');
  function miniTree(c, x, y, s, grow, fruitCols, seed, tag) {
    const R = rng(seed);
    c.strokeStyle = '#5b4030'; c.lineCap = 'round'; c.lineWidth = Math.max(1.5, s * .07 * grow);
    const th = s * grow; c.beginPath(); c.moveTo(x, y); c.lineTo(x, y - th * .45); c.stroke();
    const pts = [];
    for (let i = 0; i < 5; i++) { const a = -1.2 + i * .6 + (R() - .5) * .2, L = th * (.35 + R() * .15); const ex = x + Math.sin(a) * L, ey = y - th * .45 - Math.cos(a) * L; c.lineWidth = Math.max(1, s * .035 * grow); c.beginPath(); c.moveTo(x, y - th * .45); c.lineTo(ex, ey); c.stroke(); pts.push([ex, ey]); }
    if (grow > .3) { c.fillStyle = '#5fa83a'; for (const [ex, ey] of pts) { c.beginPath(); c.arc(ex, ey, th * .17 * sm(.3, 1, grow), 0, 6.3); c.fill(); } c.beginPath(); c.arc(x, y - th * .78, th * .22 * sm(.3, 1, grow), 0, 6.3); c.fill(); }
    if (fruitCols) { pts.forEach(([ex, ey], i) => { const fc = fruitCols[i % fruitCols.length]; drawAppleC(c, ex + (R() - .5) * 6, ey + th * .08, s * .07 * fc.s, fc); }); }
    if (tag) pill(c, gc.clientWidth, gc.clientHeight, tag, x, y + 14, 'c', '#1f2937', 11);
  }
  function drawAppleC(c, x, y, r, fc) {
    c.save(); c.translate(x, y); const g = c.createRadialGradient(-r * .35, -r * .35, r * .1, 0, 0, r * 1.1); g.addColorStop(0, '#fff7e0'); g.addColorStop(.3, fc.c); g.addColorStop(1, fc.d);
    c.fillStyle = g; c.beginPath(); c.arc(0, 0, r, 0, 6.3); c.fill(); if (fc.st) { c.strokeStyle = 'rgba(127,29,29,.5)'; c.lineWidth = 1; for (let i = -1; i <= 1; i++) { c.beginPath(); c.moveTo(i * r * .35, -r * .8); c.lineTo(i * r * .3, r * .8); c.stroke(); } }
    c.strokeStyle = '#6b4f2a'; c.lineWidth = 1.2; c.beginPath(); c.moveTo(0, -r); c.lineTo(r * .15, -r * 1.4); c.stroke(); c.restore();
  }
  const FUJI_C = { c: '#d9363e', d: '#7f1d1d', s: 1, st: true };
  const KIDS = [[{ c: '#c8d94a', d: '#6b7a1e', s: .8 }], [{ c: '#e24a3b', d: '#8a1c1c', s: .6 }], [{ c: '#e9c440', d: '#9a6b12', s: 1.1 }], [{ c: '#f08a5d', d: '#9a3412', s: .9, st: true }]];
  function drawGraft() {
    const [w, h, dp] = fit(gc), c = gcx; c.setTransform(dp, 0, 0, dp, 0, 0);
    const t = st.gt, narrow = w < 520, gy = h * .8;
    const sky = c.createLinearGradient(0, 0, 0, gy); sky.addColorStop(0, '#dbeafe'); sky.addColorStop(1, '#fef9c3'); c.fillStyle = sky; c.fillRect(0, 0, w, h);
    c.fillStyle = '#8b6b4a'; c.fillRect(0, gy, w, h - gy); c.fillStyle = '#6fae3c'; c.fillRect(0, gy - 4, w, 6);
    if (st.g === 'seed') {
      // 1) ふじの実を切って種を出す
      const ax = w * .14, ay = h * .3, ar = Math.min(w, h) * .09;
      const s1 = sm(0, .12, t);
      drawAppleC(c, ax, ay, ar, FUJI_C);
      if (s1 > 0) { c.fillStyle = '#fff4d6'; c.beginPath(); c.arc(ax, ay, ar * .82, -Math.PI / 2, Math.PI / 2); c.fill(); c.fillStyle = '#4a2c17'; c.beginPath(); c.ellipse(ax + ar * .25, ay, 3, 5, 0, 0, 6.3); c.fill(); }
      pill(c, w, h, '親：ふじ', ax, ay - ar - 16, 'c', '#991b1b', 11.5);
      const xs = [.35, .52, .69, .86].map(k => w * k);
      xs.forEach((x, i) => {
        const fly = sm(.1 + i * .03, .25 + i * .03, t);
        if (fly < 1) { const sx = lerp(ax + ar * .25, x, ease(fly)), sy = lerp(ay, gy - 3, ease(fly)) - Math.sin(fly * Math.PI) * h * .15; c.fillStyle = '#4a2c17'; c.beginPath(); c.ellipse(sx, sy, 3, 5, fly * 6, 0, 6.3); c.fill(); return; }
        const grow = sm(.3, .75, t), sz = Math.min(h * .55, w * .2);
        if (grow <= 0) { c.fillStyle = '#4a2c17'; c.beginPath(); c.ellipse(x, gy - 2, 3, 5, 0, 0, 6.3); c.fill(); return; }
        miniTree(c, x, gy, sz, Math.max(.08, grow), t > .78 ? KIDS[i] : null, 30 + i, null);
        if (t > .82) pill(c, w, h, '？', x, gy - sz * .95, 'c', '#7c2d12', 13);
      });
      if (t > .3 && t < .78) pill(c, w, h, '⏳ 実がなるまで、何年もかかる', w * .6, h * .1, 'c', '#1e3a8a', 12);
      if (t >= .78) pill(c, w, h, '4本とも、ふじとはちがうりんご！', w * .6, h * .1, 'c', '#991b1b', 12.5);
    } else {
      // 2) 接ぎ木
      const fx = w * (narrow ? .2 : .16), sz = Math.min(h * .55, w * .22);
      miniTree(c, fx, gy, sz, 1, [FUJI_C], 7, null);
      pill(c, w, h, 'ふじの木', fx, gy + 14, 'c', '#991b1b', 11.5);
      const rx = w * (narrow ? .62 : .55), rh = h * .12, cutY = gy - rh;
      // 台木（根つき）
      c.strokeStyle = '#6b4f2a'; c.lineWidth = 2; for (let i = -2; i <= 2; i++) { c.beginPath(); c.moveTo(rx, gy + 2); c.quadraticCurveTo(rx + i * 10, gy + 18, rx + i * 18, gy + 30 + Math.abs(i) * 4); c.stroke(); }
      c.fillStyle = '#7a5a3a'; c.fillRect(rx - 6, cutY, 12, rh);
      pill(c, w, h, '台木（マルバカイドウなど）', rx + (narrow ? 0 : 70), gy + 40 > h - 12 ? h - 14 : gy + 40, 'c', '#7c2d12', 11);
      // 穂木：ふじの枝 → 台木へ
      const mv = ease(sm(.08, .38, t)), sx = lerp(fx + sz * .2, rx, mv), sy = lerp(gy - sz * .8, cutY - h * .13, mv);
      c.save(); c.translate(sx, sy); c.rotate(lerp(.9, 0, mv)); c.fillStyle = '#8a6a44'; c.fillRect(-4, 0, 8, h * .13); c.fillStyle = '#5b8f2a'; for (let i = 0; i < 3; i++) { c.beginPath(); c.arc(i % 2 ? 5 : -5, h * .03 + i * h * .035, 3, 0, 6.3); c.fill(); } c.restore();
      if (t > .02 && t < .45) pill(c, w, h, '穂木（ふじの枝）', sx, sy - 14, 'c', '#991b1b', 11);
      // テープ
      const tp = sm(.38, .5, t);
      if (tp > 0) { c.strokeStyle = '#38bdf8'; c.lineWidth = 3; for (let i = 0; i < Math.ceil(tp * 4); i++) { const yy = cutY - 12 + i * 7; c.beginPath(); c.moveTo(rx - 8, yy); c.lineTo(rx + 8, yy + 5); c.stroke(); } }
      // 育つ
      const gr = sm(.5, .85, t);
      if (gr > 0) { miniTree(c, rx, cutY - h * .02, Math.min(h * .55, w * .25) * Math.max(.3, gr), Math.max(.3, gr), t > .86 ? [FUJI_C] : null, 7, null); }
      if (tp > .9) pill(c, w, h, 'つないだところ', rx + (narrow ? -6 : 10), cutY - 4, narrow ? 'r' : 'l', '#0369a1', 11);
      if (t > .9) pill(c, w, h, 'ふじのまま！', rx, h * .08, 'c', '#991b1b', 12.5);
      if (t > .5 && t < .9) pill(c, w, h, 'つないだ枝がのびる', rx, h * .08, 'c', '#1e3a8a', 12);
    }
  }
  function gNote() {
    const t = st.gt;
    if (st.g === 'seed') return t < .3 ? '🌱 ふじの実から種を出してまきます。種は、ふじ（母親）と、花粉をくれた品種（父親）の性質がまざってできています。' : t < .78 ? '⏳ 種から育てると、実がなるまで何年もかかります。' : '🍎 なったりんごは、色も大きさもバラバラ。ふじと同じにはなりません。新しい品種は、こうして生まれた中から、よいものを選んで作ります（20年以上かかることも）。';
    return t < .38 ? '✂ ふじの枝（穂木）を切り取り、根のついた別の木（台木）の切り口に合わせます。' : t < .5 ? '🩹 テープでしっかりまいて、くっつくのを待ちます。' : t < .9 ? '🌿 つないだ枝の芽がのびて、木になります。根は台木、枝から上はふじです。' : '🍎 ふじの枝からは、ふじの実がなります。だから、りんごの木は接ぎ木でふやします。';
  }

  // ---------- まとめて描く ----------
  const onScreen = c => { const r = c.getBoundingClientRect(); return r.bottom > -40 && r.top < (window.innerHeight || 800) + 40; };
  function drawAll(force) {
    if (force || onScreen(cv)) { drawMain(); drawTime(); }
    if (force || onScreen(ch)) drawChart();
    if (force || onScreen(ct)) drawCut();
    if (force || onScreen(gc)) drawGraft();
    $('rgCard').classList.toggle('show', card.until >= 0);
    ui();
    $('rgCutV').textContent = st.cut < .3 ? '花' : st.cut < .82 ? 'ふくらみ中' : '実';
    $('rgCutNote').textContent = cutNote(); $('rgGNote').textContent = gNote();
  }
  let tPrev = performance.now();
  function loop(now) {
    const dt = Math.min(.05, (now - tPrev) / 1000); tPrev = now;
    sim(dt);
    if (st.cutRun) { st.cut = Math.min(1, st.cut + dt / 6); $('rgCutR').value = Math.round(st.cut * 1000); if (st.cut >= 1) st.cutRun = false; }
    if (st.gRun) { st.gt = Math.min(1, st.gt + dt / 9); if (st.gt >= 1) st.gRun = false; }
    drawAll(false); requestAnimationFrame(loop);
  }

  // ---------- 操作 ----------
  $('rgPol').insertAdjacentHTML('beforeend', PK.map(k => `<button type="button" data-p="${k}">${POL[k]}</button>`).join(''));
  function resetAsk() { const v = V[st.v]; st.askPol = st.day < v.full; st.askThin = st.day < v.thinA; st.waitPol = false; st.waitThin = false; }
  function setV(k) { if (!V[k]) return; st.v = k; if (st.pol === k) st.pol = k === 'fuji' ? 'tsugaru' : 'fuji'; buildFruits(); resetAsk(); lastStage = stageAt(st.day).k; PT = []; dirty = true; }
  function setDay(d, silent) { const jump = Math.abs(d - st.day) > 3; st.day = clamp(d, 0, 364.99); if (silent) prevDay = st.day; if (jump) PT = []; resetAsk(); lastStage = stageAt(st.day).k; dirty = true; }
  function play() {
    if (st.run) { st.run = false; dirty = true; return; }
    if (st.day >= 364.9) { setDay(0, true); PT = []; }
    st.waitPol = false; st.waitThin = false; st.run = true; dirty = true;
  }
  $('rgVar').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setV(b.dataset.v); });
  $('rgSpd').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.spd = b.dataset.s; dirty = true; } });
  $('rgPol').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; st.pol = b.dataset.p; buildFruits(); if (st.waitPol) { st.waitPol = false; st.run = true; } card.until = -1; dirty = true; });
  $('rgThin').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; st.thin = b.dataset.t; buildFruits(); if (st.waitThin) { st.waitThin = false; st.run = true; } card.until = -1; dirty = true; });
  $('rgPlay').addEventListener('click', play); $('rgPlay2').addEventListener('click', play);
  $('rgReset').addEventListener('click', () => { st.run = false; setDay(0, true); PT = []; card.until = -1; });
  $('rgFs').addEventListener('click', () => {
    const el = $('rgWrap');
    if (document.fullscreenElement) document.exitFullscreen && document.exitFullscreen();
    else if (el.requestFullscreen) el.requestFullscreen().catch(() => {});
    else if (el.webkitRequestFullscreen) el.webkitRequestFullscreen();
  });
  document.addEventListener('fullscreenchange', () => { $('rgFs').textContent = document.fullscreenElement ? '✕ もどる' : '⛶ 全画面'; });
  function dragKind(canvas, onMove) {
    let p = null;
    canvas.addEventListener('pointerdown', e => { p = { id: e.pointerId, x: e.clientX, y: e.clientY, drag: e.pointerType === 'mouse' }; try { canvas.setPointerCapture(e.pointerId); } catch (er) {} if (p.drag) onMove(e); });
    canvas.addEventListener('pointermove', e => { if (!p || e.pointerId !== p.id) return; if (!p.drag && Math.abs(e.clientX - p.x) > 6 && Math.abs(e.clientX - p.x) >= Math.abs(e.clientY - p.y)) p.drag = true; if (p.drag) onMove(e); });
    const end = (e, cancel) => { if (!p || e.pointerId !== p.id) return; if (!p.drag && !cancel) onMove(e); p = null; };
    canvas.addEventListener('pointerup', e => end(e, false)); canvas.addEventListener('pointercancel', e => end(e, true));
  }
  dragKind(tc, e => { const r = tc.getBoundingClientRect(); st.run = false; setDay(clamp((e.clientX - r.left - TPAD) / (r.width - 2 * TPAD), 0, 1) * 365, false); });
  $('rgCutR').addEventListener('input', e => { st.cut = +e.target.value / 1000; st.cutRun = false; });
  $('rgCutPlay').addEventListener('click', () => { if (st.cut >= 1) st.cut = 0; st.cutRun = !st.cutRun; });
  $('rgCutCol').addEventListener('click', () => { st.cutCol = !st.cutCol; $('rgCutCol').classList.toggle('on', st.cutCol); });
  $('rgCutX').addEventListener('click', () => { st.cutX = !st.cutX; $('rgCutX').classList.toggle('on', st.cutX); });
  $('rgGB').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; st.g = b.dataset.g; st.gt = 0; st.gRun = true; document.querySelectorAll('#rgGB button').forEach(x => x.classList.toggle('on', x === b)); });

  // ---------- シェア ----------
  function shareText() {
    const v = V[st.v], ok = compat(st.v, st.pol), m = thinModel(st.thin), hd = diamAt(v.harvest) * m.Df;
    if (!ok) return `🍎${v.n}の木に${POL[st.pol]}の花粉をつけたら、実がなりませんでした😢 りんごは同じ品種の花粉では実がつきにくい（自家不和合性）！`;
    return `🍎${v.n}の1年を早送り！ ${POL[st.pol]}の花粉で受粉、摘果は「${{ none: 'しない', half: '半分だけ', std: '県のめやす' }[st.thin]}」で、収穫のりんごは横径約${hd.toFixed(1)}cm・約${Math.round(v.wK * hd ** 3)}g（めやす）でした🧺`;
  }
  function flash(s) { $('rgCard').innerHTML = `<b>${s}</b>`; card.until = T + 2; }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flash('コピーしました'); } catch (e) { flash('コピーできませんでした'); } });

  // ---------- はじめる ----------
  buildFruits(); fit(cv); GEO = geo(cv.clientWidth || 600, cv.clientHeight || 375); lastStage = stageAt(0).k;
  document.querySelectorAll('#rgGB button')[0].classList.add('on');
  drawAll(true);
  requestAnimationFrame(loop);
  window.__t = {
    // step(日数)：そのぶん日付を進める（再生中と同じ処理。満開・摘果では止まる）。 stepSec(秒)：画面の時間だけ進める
    step(days) { const was = st.run; st.run = true; const sp0 = st.spd; st.spd = '1'; const n = Math.max(1, Math.round(Math.abs(days) * 4)); for (let i = 0; i < n && st.run; i++) sim(days / n); st.spd = sp0; if (!st.waitPol && !st.waitThin) st.run = was && st.run; dirty = true; drawAll(true); return this.s; },
    stepSec(sec) { const n = Math.max(1, Math.round(sec * 30)); for (let i = 0; i < n; i++) { sim(sec / n); if (st.cutRun) st.cut = Math.min(1, st.cut + sec / n / 6); if (st.gRun) st.gt = Math.min(1, st.gt + sec / n / 9); } dirty = true; drawAll(true); return this.s; },
    set(o) {
      if (o.v != null) setV(o.v);
      if (o.pollen != null && POL[o.pollen]) { st.pol = o.pollen; buildFruits(); st.waitPol = false; }
      if (o.thin != null && ['none', 'half', 'std'].includes(o.thin)) { st.thin = o.thin; buildFruits(); st.waitThin = false; }
      if (o.spd != null) st.spd = String(o.spd);
      if (o.date != null) { setDay(MD(o.date), true); card.until = -1; }
      if (o.day != null) setDay(+o.day, true);
      if (o.ask === false) { st.askPol = false; st.askThin = false; }
      if (o.run != null) { st.run = !!o.run; st.waitPol = st.waitThin = false; }
      if (o.cut != null) { st.cut = clamp(+o.cut, 0, 1); st.cutRun = false; $('rgCutR').value = Math.round(st.cut * 1000); }
      if (o.cutCol != null) { st.cutCol = !!o.cutCol; $('rgCutCol').classList.toggle('on', st.cutCol); }
      if (o.cutX != null) { st.cutX = !!o.cutX; $('rgCutX').classList.toggle('on', st.cutX); }
      if (o.graft != null) { st.g = o.graft === 'graft' ? 'graft' : 'seed'; st.gRun = false; document.querySelectorAll('#rgGB button').forEach(x => x.classList.toggle('on', x.dataset.g === st.g)); }
      if (o.gt != null) { st.gt = clamp(+o.gt, 0, 1); st.gRun = false; }
      dirty = true; drawAll(true); return this.s;
    },
    get s() {
      const v = V[st.v], d = st.day, ok = compat(st.v, st.pol), m = thinModel(st.thin), dn = diamNow(d);
      const alive = FR.filter(f => d >= v.fall && d < f.rm && d < f.hv).length, hv = FR.filter(f => f.hv < 1e8 && d >= f.hv).length;
      return { T, v: st.v, day: d, date: dateJ(d), stage: stageAt(d).k, stageName: stageAt(d).n, run: st.run, spd: st.spd, waitPol: !!st.waitPol, waitThin: !!st.waitThin,
        pollen: st.pol, compatible: ok, thin: st.thin, fruitsOnTree: alive, harvested: hv, kept: keptCount(), diamCm: alive && ok ? +dn.toFixed(2) : 0, weightG: alive && ok ? Math.round(v.wK * dn ** 3) : 0,
        harvestDiamCm: ok ? +(diamAt(v.harvest) * m.Df).toFixed(2) : 0, harvestWeightG: ok ? Math.round(v.wK * (diamAt(v.harvest) * m.Df) ** 3) : 0, redness: +redAt(d).toFixed(3), sweetStars: ok ? m.sweet : 0, nextYear: m.next,
        dates: { bud: dateJ(v.bud), leaf: dateJ(v.leaf), bloom: dateJ(v.bloom), full: dateJ(v.full), fall: dateJ(v.fall), thin: dateJ(v.thinA), harvest: dateJ(v.harvest) },
        particles: PT.length, bees: BEES.length, card: card.until >= 0 ? $('rgCard').textContent : '', note: $('rgNote').textContent,
        cut: st.cut, cutCol: st.cutCol, cutX: st.cutX, graft: st.g, gt: st.gt, share: shareText() };
    },
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


def js_data():
    cum = [0]
    for m in range(1, 12):
        cum.append((datetime.date(2026, m + 1, 1) - datetime.date(2026, 1, 1)).days)
    v = {k: {kk: vv for kk, vv in o.items() if kk in ("n", "kind", "bud", "leaf", "bloom", "full", "fall", "harvest", "color", "size", "wK", "thin", "harvestTxt")}
         for k, o in VAR.items()}
    return json.dumps({"cum": cum, "v": v, "pol": POLLEN}, ensure_ascii=False)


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
    js = JS.replace("__DATA__", js_data())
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
    <p class="rg-note" style="font-weight:400">{esc(NOTE)}</p>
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
    print(f"  収穫のめやす：ふじ 約{W_FUJI}g・つがる 約{W_TSU}g")
