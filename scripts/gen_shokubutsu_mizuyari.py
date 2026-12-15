# -*- coding: utf-8 -*-
"""いろいろな植物の水やりシミュレーター（2026-12-15・リクエスト「いろいろな植物の水やり」）
   sims/shokubutsu-mizuyari/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_shokubutsu_mizuyari.py
   ① 育てる（鉢の断面：土のしめり具合・根・しみこむ水・鉢底から出る水・蒸発と蒸散。じょうろ／自動の水やりルール／早送り）
   ② ならべてくらべる（2〜4種類に同じ水やり）  ③ 水の出入り（収支）  ④ 水やりカレンダー  ⑤ 水の通り道・気孔・通気組織の図
   ※ sims/jibun-shokubutsu/（タネの形を決めて育てる・かけ合わせ）とは別物。こちらは「植物によって、ちょうどいい水やりがちがう」が主役。
   ※ 植物ごとの水やりのめやす（本文の表）は出典に書かれた内容だけ。計算に使う値（CFG）は、このページで決めた設定（めやす）。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "shokubutsu-mizuyari"
NAME = "いろいろな植物の水やりシミュレーター"
CAT = "あそぶ・実験"
TITLE = "いろいろな植物の水やりシミュレーター｜アサガオ・ミニトマト・サボテン・イネ…植物でちがう「ちょうどいい水」を育てて確かめる｜シミュラボ"
DESC = ("アサガオ・ミニトマト・ヒマワリ・ホウセンカ・チューリップ・サボテン・多肉植物・ポトス・イネ・バジルの10種類を、鉢の断面の絵で育てる水やりシミュレーター。"
        "じょうろの水がしみこむ、鉢底から出る、葉から蒸散で出ていくようすが見え、水が足りないとしおれ、多すぎると根ぐされに。同じ水やりで数種類をくらべるモード、水の収支、水やりカレンダーつき。")
OG_T = "いろいろな植物の水やりシミュレーター"
OG_D = "サボテンとイネに同じ水やりをしたら、どうなる？ 鉢の中をのぞきながら、植物ごとの「ちょうどいい水やり」を育てて確かめよう。"
H1 = "いろいろな植物の<br>水やりシミュレーター"
LEAD = ("毎日たっぷり水がほしい植物もあれば、土がすっかりかわくまで待ったほうがいい植物もあります。"
        "鉢を切って中をのぞいた絵で、土のしめり具合と根のようすを見ながら、10種類の植物を育ててみましょう。")
NOTE = ("💌 このシミュレーターは、「いろいろな植物の水やり」というリクエストにこたえて作りました。"
        "植物ごとの水やりのめやすは、NHK出版「みんなの趣味の園芸」や種苗メーカー、JAグループなどの資料に書かれた内容です。"
        "土のかわく速さなど計算に使う数字は、このページで決めた設定（めやす）で、本当は育てる場所や鉢、土、天気で大きく変わります（くわしくは下の解説と参考資料）。")

# ---------- 設定（めやす）。JS にそのまま渡す。本文の表もここから作る ----------
# tr: 大きく育った株が、春の晴れた日なたで1日に葉から出す水 mL（6号鉢のとき）／mLo: これより土がかわくと水が足りない／mHi: これよりしめった時間が長いと根が弱る
# （m は土のしめり具合。0＝植物がもう水をすえない、1＝水をやって余分が流れ出たあと）／sd: 体にためた水でがまんできる日数／rot: 根が弱る速さ／days: 実や花まで育つ日数
PLANTS = [
    dict(id="asagao", n="アサガオ", e="🌺", kind="vine", h=1.0, tr=260, mLo=.25, mHi=.9, sd=1.5, rot=.05, days=60, dorm=[], cam=False, aer=False, light="sun",
         rec=dict(pot="p6", soil="baiyou", rule="surface"), st=["つぼみがついた", "花がさいた", "タネができた"], col="#6366f1",
         tip="花がさくまでは少しひかえめに、さきはじめたらたっぷり。夏は朝と夕方に。"),
    dict(id="tomato", n="ミニトマト", e="🍅", kind="tomato", h=.92, tr=330, mLo=.22, mHi=.9, sd=2, rot=.05, days=65, dorm=[], cam=False, aer=False, light="sun",
         rec=dict(pot="p8", soil="baiyou", rule="surface"), st=["つぼみがついた", "花がさいた", "実が赤くなった"], col="#facc15",
         tip="土の表面がかわいてから、根もとにたっぷり。朝のうちに。"),
    dict(id="himawari", n="ヒマワリ", e="🌻", kind="sun", h=1.0, tr=390, mLo=.28, mHi=.9, sd=1.2, rot=.05, days=60, dorm=[], cam=False, aer=False, light="sun",
         rec=dict(pot="p8", soil="baiyou", rule="surface"), st=["つぼみがついた", "花がさいた", "タネができた"], col="#f59e0b",
         tip="小さいうちは、表面がかわいたらたっぷり。大きくなると、夏はほぼ毎日。"),
    dict(id="housenka", n="ホウセンカ", e="🌸", kind="herb", h=.72, tr=240, mLo=.45, mHi=1.0, sd=1, rot=.05, days=55, dorm=[], cam=False, aer=False, light="sun",
         rec=dict(pot="p6", soil="baiyou", rule="surface"), st=["つぼみがついた", "花がさいた", "タネができた"], col="#ec4899",
         tip="かんそうに弱いので、土の表面がかわく前にたっぷり。"),
    dict(id="tulip", n="チューリップ", e="🌷", kind="tulip", h=.6, tr=90, mLo=.2, mHi=.9, sd=3, rot=.05, days=75, dorm=["summer"], cam=False, aer=False, light="sun",
         rec=dict(pot="p6", soil="baiyou", rule="surface"), st=["つぼみがついた", "花がさいた", "花がさきそろった"], col="#ef4444",
         tip="鉢植えは、土の表面がよくかわいたらたっぷり。"),
    dict(id="saboten", n="サボテン", e="🌵", kind="cactus", h=.55, tr=9, mLo=.03, mHi=.6, sd=70, rot=.08, days=150, dorm=["winter"], cam=True, aer=False, light="sun",
         rec=dict(pot="p4", soil="hake", rule="deep", place="eave"), st=["つぼみがついた", "花がさいた", "大きく育った"], col="#f472b6",
         tip="土がすっかりかわいてから。春〜秋は2週間に1回、冬は1か月に1回がめやす。"),
    dict(id="taniku", n="多肉植物（エケベリア）", e="🪴", kind="rosette", h=.36, tr=14, mLo=.05, mHi=.75, sd=35, rot=.07, days=120, dorm=["summer", "winter"], cam=True, aer=False, light="sun",
         rec=dict(pot="p4", soil="hake", rule="surface", place="eave"), st=["花のくきがのびた", "花がさいた", "大きく育った"], col="#fb923c",
         tip="春と秋は、表面がかわいたらたっぷり。夏と冬は休むので、ひかえめに。"),
    dict(id="pothos", n="ポトス", e="🌿", kind="pothos", h=.5, tr=60, mLo=.18, mHi=.85, sd=6, rot=.05, days=90, dorm=["winter"], cam=False, aer=False, light="shade",
         rec=dict(pot="p6", soil="baiyou", rule="surface", place="in"), st=["つるがのびてきた", "葉がふえた", "つるが長くのびた"], col="#84cc16",
         tip="春〜秋は、土の表面がかわいてきたら。冬はかわかしぎみに。"),
    dict(id="ine", n="イネ（バケツ稲）", e="🌾", kind="rice", h=.86, tr=310, mLo=.9, mHi=99, sd=2, rot=0, days=110, dorm=[], cam=False, aer=True, light="sun",
         rec=dict(pot="bk", soil="ta", rule="pond"), st=["くきがふくらんだ", "穂が出た", "お米が実った"], col="#eab308",
         tip="根づいたら、水を深さ5cmにためておく。"),
    dict(id="basil", n="バジル", e="🌱", kind="basil", h=.6, tr=170, mLo=.3, mHi=.88, sd=1.3, rot=.05, days=45, dorm=[], cam=False, aer=False, light="sun",
         rec=dict(pot="p6", soil="baiyou", rule="surface"), st=["葉がふえた", "しゅうかくできる", "花の穂が出た"], col="#f8fafc",
         tip="かんそうに弱いけれど、根ぐされも多い。表面が白っぽくかわいてからたっぷり。"),
]
# d: 口の直径 cm／V: 土の量 mL／rim: 土の上のあき cm（水がたまる所）／hole: 底のあな
POTS = [dict(id="p4", n="4号鉢（直径12cm）", d=12, V=600, rim=1.5, hole=True, s=.74, hr=.9, br=.68),
        dict(id="p6", n="6号鉢（直径18cm）", d=18, V=2200, rim=2, hole=True, s=.9, hr=.88, br=.68),
        dict(id="p8", n="8号鉢（直径24cm）", d=24, V=5100, rim=2.5, hole=True, s=1.0, hr=.86, br=.68),
        dict(id="bk", n="バケツ（あななし）", d=27, V=8600, rim=9, hole=False, s=1.0, hr=1.0, br=.82)]
# sat: すきまの割合／fc: 余分な水が流れ出たあとに土が持っている水の割合／wp: 植物がすえない水の割合／kd: 余分な水が1日にぬける割合
SOILS = [dict(id="baiyou", n="ふつうの培養土", sat=.60, fc=.42, wp=.10, kd=.85),
         dict(id="hake", n="水はけのよい土（サボテン・多肉用）", sat=.50, fc=.24, wp=.05, kd=.97),
         dict(id="ta", n="水もちのよい土（田んぼの土）", sat=.58, fc=.50, wp=.18, kd=.5)]
SEASON = dict(spring=dict(n="春", f=1.0), summer=dict(n="夏", f=1.7), autumn=dict(n="秋", f=.8), winter=dict(n="冬", f=.35))
WEATHER = dict(sun=dict(n="晴れ", e="☀", f=1.0), cloud=dict(n="くもり", e="☁", f=.55), rain=dict(n="雨", e="☔", f=.2))
PLACE = dict(sun=dict(n="日なた", f=1.0, rain=True), eave=dict(n="軒下（日なた・雨は当たらない）", f=.9, rain=False), shade=dict(n="日かげ", f=.5, rain=True), **{"in": dict(n="室内", f=.35, rain=False)})
LIGHT = dict(sun=dict(sun=1.0, eave=.95, shade=.55, **{"in": .35}), shade=dict(sun=.7, eave=.8, shade=1.0, **{"in": .85}))
K = dict(E0=.25, RAIN_MM=14, SURF=.5, DEEP=.08, M0=.7, POND_CM=5, SAUC_CAP=.12, SAUC_WET=.85, AIR_DRY=.4, M_CRIT=.4, V_REF=2200,
         DORM_T=.25, DORM_R=1.5, DMG=.25, REC_S=.8, REC_R=.03, ROT_FIX=.6, TAP_X=.06, WPROB=[.5, .3, .2])
CFG = dict(plants=PLANTS, pots=POTS, soils=SOILS, season=SEASON, weather=WEATHER, place=PLACE, light=LIGHT, k=K)

U = dict(  # 出典のURL
    asagao="https://www.shuminoengei.jp/m-pc/a-page_p_detail/target_plant_code-141/target_tab-2",
    tomato="https://www.shuminoengei.jp/m-pc/a-page_p_detail/target_plant_code-493/target_tab-2",
    kagome="https://and.kagome.co.jp/article/hakase/secret/119148/",
    himawari="https://www.shuminoengei.jp/m-pc/a-page_p_detail/target_plant_code-216/target_tab-2",
    housenka="https://www.kincho-engei.co.jp/cultivation/detail/4989/",
    tulip="https://www.shuminoengei.jp/m-pc/a-page_p_detail/target_plant_code-215/target_tab-2",
    saboten="https://www.hyponex.co.jp/garden_support/garden_support-236/",
    fuyu="https://www.shuminoengei.jp/article/content/00000862.php",
    type="https://www.shuminoengei.jp/?m=pc&a=page_s_cactus_type",
    taniku="https://www.shuminoengei.jp/m-pc/a-page_p_detail/target_plant_code-985/target_tab-2",
    pothos="https://www.shuminoengei.jp/m-pc/a-page_p_detail/target_plant_code-78/target_tab-2",
    ja1="https://life.ja-group.jp/pdf/education/baketsu_manual.pdf",
    ja2="https://life.ja-group.jp/pdf/education/bucket_growth.pdf",
    basil="https://sakata-tsushin.com/lesson-vegetable/detail_193/",
    rika="https://www.mext.go.jp/content/20211020-mxt_kyoiku02-100002607_05.pdf",
    seikatsu="https://www.mext.go.jp/component/a_menu/education/micro_detail/__icsFiles/afieldfile/2019/03/18/1387017_006.pdf",
    cam="https://ja.wikipedia.org/wiki/CAM型光合成",
    jousan="https://ja.wikipedia.org/wiki/蒸散",
    nagoya="https://www.nagoya-u.ac.jp/about-nu/public-relations/researchinfo/upload_images/20190924_agr1.pdf",
)
GUIDE = [  # 植物, 資料に書かれている水やり, 出典名, URL
    ("アサガオ", "花がさくまでは少しひかえめに。花がさきはじめたら、かわかさないようにたっぷり。よく育つ夏は朝と夕方に、気温が高くならないうちにやる。", "みんなの趣味の園芸", U["asagao"]),
    ("ミニトマト", "土の表面がかわいてからたっぷり。早朝から午前9時ごろまでに、葉にかけずに根もとへ。受け皿に水をためたままにしない。", "カゴメ（記事監修：カゴメアグリフレッシュ）", U["kagome"]),
    ("ヒマワリ", "芽が出てから小さいうちは、土の表面がかわいたらたっぷり。育つにつれて少しずつへらす。葉が大きく背の高い品種は夏にしおれやすいので、ほぼ毎日。", "みんなの趣味の園芸", U["himawari"]),
    ("ホウセンカ", "体に水を多くふくみ、かんそうに弱い。土の表面がかわく前にたっぷり。かわかしすぎると、かれることもある。", "KINCHO園芸", U["housenka"]),
    ("チューリップ", "球根を植えたときに水をやる。鉢植えは、土の表面がよくかわいたときにたっぷり。次の年もさかせたいときは、花のあとも葉がかれるまで続ける。", "みんなの趣味の園芸", U["tulip"]),
    ("サボテン", "春から秋は2週間に1回、冬は1か月に1回。土がすっかりかわいてから、サボテンにかからないようにやる。", "ハイポネックスジャパン", U["saboten"]),
    ("多肉植物（エケベリア）", "育つ時期の春と秋は、土の表面がかわいたらたっぷり。梅雨明けから夏と、冬の休む時期はひかえて、かわいた状態にする。", "みんなの趣味の園芸", U["taniku"]),
    ("ポトス", "春から秋は、鉢の土の表面がかわいてきたらやる。冬はかわかしぎみに。葉には霧ふきで水をこまめにかける。", "みんなの趣味の園芸", U["pothos"]),
    ("イネ（バケツ稲）", "苗を植えかえたら水を深さ1cmに、根づいたら深さ5cmにためる。くきがふくらみはじめてから穂が出るまでは5cm、穂が出たあとは3cm。とちゅうで水をぬいて土をかわかす「中干し」をする。", "JAグループ「バケツ稲づくり」", U["ja1"]),
    ("バジル", "かんそうに弱いので、土の表面がかわいたら、底から流れ出すくらいたっぷり。ただし、かれる原因の多くは根ぐされなので、表面が白っぽくかわいてからやる。", "サカタのタネ 園芸通信", U["basil"]),
]
RULE_N = dict(manual="自分でやる", daily="毎日やる", surface="表面がかわいたらたっぷり", deep="中までかわいてからたっぷり", pond="水をためておく（深さ5cm）")
PI = {p["id"]: p for p in PLANTS}
POTI = {p["id"]: p for p in POTS}
SOI = {s["id"]: s for s in SOILS}


def area(pot): return math.pi * pot["d"] ** 2 / 4          # 土の表面の広さ cm²
def avail(pot, so): return (so["fc"] - so["wp"]) * pot["V"]  # 植物が使える水 mL（余分が流れ出たあと）


def guide_table():
    rows = "".join(f'<tr><td><b>{a}</b></td><td>{b}</td><td><a href="{H.escape(u)}" target="_blank" rel="noopener">{c}</a></td></tr>' for a, b, c, u in GUIDE)
    return ('<div class="tbl-scroll"><table><thead><tr><th>植物</th><th>資料に書かれている水やり</th><th>出典</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def plant_table():
    rows = ""
    for p in PLANTS:
        dm = "、".join(SEASON[s]["n"] for s in p["dorm"]) or "―"
        hi = "―（水の中でもよい）" if p["aer"] else f'{p["mHi"]:g}'
        rows += (f'<tr><td><b>{p["n"]}</b></td><td>{p["tr"]}mL</td><td>{p["mLo"]:g}</td><td>{hi}</td><td>{p["sd"]:g}日</td><td>{p["days"]}日</td><td>{dm}</td>'
                 f'<td>{PLACE[p["rec"].get("place", "sun")]["n"]}・{POTI[p["rec"]["pot"]]["n"]}・{SOI[p["rec"]["soil"]]["n"]}・{RULE_N[p["rec"]["rule"]]}</td></tr>')
    return ('<div class="tbl-scroll"><table><thead><tr><th>植物</th><th>葉から出す水<br>（大きい株・春の晴れ・日なた・6号鉢・1日）</th><th>これよりかわくと<br>水不足</th>'
            '<th>これよりしめった時間が<br>長いと根が弱る</th><th>ためた水で<br>がまんできる日数</th><th>花や実まで</th><th>休む季節</th><th>「合うセット」の中身</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def pot_table():
    rows = ""
    for s in SOILS:
        rows += f'<tr><td><b>{s["n"]}</b></td>' + "".join(f'<td>{avail(p, s):,.0f}mL</td>' for p in POTS) + f'<td>{(1 - s["fc"] / s["sat"]) * 100:.0f}%</td></tr>'
    head = "".join(f'<th>{p["n"]}<br>土 {p["V"]:,}mL</th>' for p in POTS)
    return ('<div class="tbl-scroll"><table><thead><tr><th>土の種類</th>' + head + '<th>水をやったあとに<br>残る空気（すきまのうち）</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


E_DAY = {p["id"]: K["E0"] * area(p) for p in POTS}   # 春の晴れ・日なたで、しめった土の表面から1日に蒸発する水 mL
RAIN_ML = {p["id"]: K["RAIN_MM"] * .1 * area(p) for p in POTS}

FAQ = [
    ("水やりは、毎日したほうがいいのですか？",
     "植物によってちがいます。鉢植えの多くの草花や野菜は「土の表面がかわいたら、鉢の底から水が流れ出るまでたっぷり」が基本です。"
     "土がまだしめっているのに毎日やり続けると、土の中の空気が少なくなり、根が弱って「根ぐされ」になることがあります。ぎゃくに、夏の大きなヒマワリやアサガオは、毎日（朝と夕方）必要になることもあります。"),
    ("根ぐされとは、何ですか？",
     "根は、土の中の酸素を使って呼吸をしています。土がずっと水びたしだと、すきまの空気がなくなって根が息をできず、弱ってくさってしまいます。これが根ぐされです。"
     "受け皿に水をためたままにするのも、根ぐされの原因になります。"),
    ("サボテンは、なぜ水が少なくても平気なのですか？",
     "サボテンは雨の少ない土地の植物で、体の中に水をためています。さらに、多くの植物が昼に気孔（きこう）を開くのに対して、サボテンのなかまはすずしい夜に気孔を開いて二酸化炭素を取り入れ、昼は気孔を閉じて水が出ていくのをふせぎます。"
     "このしくみをCAM型光合成といいます。水をやりすぎると、根ぐされになりやすいので注意します。"),
    ("イネは、なぜ水の中で育つのですか？",
     "ふつうの植物の根は、水びたしの土では酸素が足りなくなります。イネは、くきや根の中に空気の通り道（通気組織）があり、地上の部分から根の先まで酸素をとどけられるので、水の中でも根が息をできます。"
     "水をはると、このしくみを持たない多くの雑草が育ちにくくなるという良い点もあります。"),
    ("水やりは、いつするのがよいですか？",
     "朝がおすすめです。カゴメの解説では、光合成がさかんになる午前中に水が行きわたるよう、早朝から午前9時ごろまでにすませ、夕方より後は、くきがひょろひょろにのびたり病気になったりしやすいのでひかえる、とされています。"
     "「みんなの趣味の園芸」のアサガオのページでも、夏の水やりは気温が高くならないうちに、とされています。"),
    ("受け皿にたまった水は、どうすればいいですか？",
     "すてます。ためたままにすると、鉢の底の土がずっと水につかって、根ぐされや虫がわく原因になります。このシミュレーターでも「受け皿：水をためたまま」にすると、土の中の空気が少なくなるようすが見られます。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "植物ごとの水やりのめやす（解説の表）は、参考資料に書かれた内容です。いっぽう、土のかわく速さ、植物が出す水の量、しおれるまでの日数、根が弱る速さなどは、このページで決めた設定（めやす）です。"
     "本当のかわき方は、気温・風・日当たり・鉢の材質・土・株の大きさで大きく変わります。じっさいに育てるときは、数字ではなく、土をさわってたしかめてください。"),
]
REL = [("jibun-shokubutsu", "🌱", "自分だけの植物を作って育てるシミュレーター"), ("hatsuga-jouken", "🫘", "発芽の条件シミュレーション（小5理科）"),
       ("kougousei", "🍃", "光合成と呼吸のシミュレーション"), ("hana-jufun", "🌼", "受粉・花のつくりのシミュレーター"),
       ("ringo-dekiru-made", "🍎", "りんごができるまでシミュレーター"), ("amamizu-yukue", "🌧️", "雨水のゆくえと地面のようす（小4理科）")]

QUIZ = [
    ("問1　鉢植えの草花や野菜の水やりの基本は？",
     "<b>土の表面がかわいたら、鉢の底から流れ出るまでたっぷり</b>。土がかわくと、すきまに空気がもどり、根が息をしやすくなります。"),
    ("問2　土がずっと水びたしだと、根はどうなる？",
     "<b>息ができなくなって弱り、くさってしまう（根ぐされ）</b>。根も、土の中の酸素を使って呼吸をしています。"),
    ("問3　根からすい上げた水は、おもにどこから出ていく？",
     "<b>葉</b>。葉にある気孔（きこう）という小さなあなから、水蒸気になって出ていきます。これを蒸散（じょうさん）といいます（小6理科）。"),
    ("問4　サボテンが気孔を開くのは、昼と夜のどちら？",
     "<b>夜</b>。すずしい夜に気孔を開いて二酸化炭素を取り入れ、昼は閉じて水が出ていくのをふせぎます（CAM型光合成）。"),
    ("問5　イネが水の中でも育つのは、なぜ？",
     "<b>くきや根の中に空気の通り道（通気組織）があり、根まで酸素がとどくから</b>。"),
]

ARTICLE = f"""
<h2>このシミュレーターのしくみ</h2>
<ul>
<li><b>① 育てる</b>：植物をえらび、じょうろで水をやって、日にちを進めます。鉢を切って中をのぞいた絵で、土のしめり具合（色）、土の中の空気（白いあわ）と水（青いつぶ）、根ののび方が見えます。水は、土にしみこみ、余分は鉢の底から出て、土の表面からは蒸発し、葉からは蒸散で出ていきます。</li>
<li><b>水やりのルール</b>：自分でやるほかに、「毎日やる」「表面がかわいたらたっぷり」「中までかわいてからたっぷり」「水をためておく」をえらぶと、毎朝、自動で水やりをします。</li>
<li><b>かわく速さを変えるもの</b>：季節、天気、置き場所、鉢の大きさ、土の種類、受け皿の水。</li>
<li><b>② ならべてくらべる</b>：2〜4種類の植物に、同じ鉢・同じ土・同じ水やりをして、ちがいをくらべます。</li>
<li><b>③ 水の出入り</b>：入れた水が、土に残る・流れ出る・蒸発する・蒸散する、のどこへ行ったかを帯グラフで見られます。</li>
<li><b>④ 水やりカレンダー</b>：いつ、どれだけ水をやったかが、自動でカレンダーになります。</li>
<li><b>⑤ 水の通り道</b>：ふつうの植物・サボテン・イネの、気孔や空気の通り道のちがいを絵で見られます。</li>
</ul>

<h2>植物ごとの水やりのめやす</h2>
<p>このページの10種類について、資料に書かれている水やりをまとめました。同じ「水やり」でも、植物によってこんなにちがいます。</p>
{guide_table()}
<p>サボテンや多肉植物の冬については、「みんなの趣味の園芸」の記事に、水をやるなら1か月に数回、鉢の中が軽くしめるくらいでよく、株が少ししぼんでも、体にたくわえた水を使っている自然なすがただと書かれています（<a href="{U['fuyu']}" target="_blank" rel="noopener">出典</a>）。</p>

<h2>「土の表面がかわいたら、たっぷり」が基本のわけ</h2>
<p>植物の根は、土の中の酸素を使って呼吸をしています。土のつぶとつぶの間のすきまには、水と空気の両方が入っています。水をやりすぎてすきまが水でいっぱいになると、空気がなくなって、根が息をできなくなります。これが続くと根が弱り、くさってしまいます（根ぐされ）。</p>
<p>だから、鉢植えの草花や野菜の多くは、<b>土の表面がかわくまで待ってから、鉢の底から流れ出るまでたっぷり</b>やるのが基本です。①で「表面がかわいたらたっぷり」をえらんで早送りすると、土の色がこくなったりうすくなったりをくり返し、土の中の空気（白いあわ）がもどるようすが見られます。</p>
<p>ただし、ホウセンカのようにかんそうに弱くて「かわく前に」やる植物、サボテンのように「すっかりかわいてから」やる植物、イネのように「水をためておく」植物もあります。</p>

<h2>水の通り道と蒸散（小6理科）</h2>
<p>根からすい上げられた水は、根・くき・葉の中にある水の通り道を通って体じゅうに運ばれ、おもに葉から水蒸気になって出ていきます。これを<b>蒸散（じょうさん）</b>といいます。水蒸気が出ていくのは、<b>気孔（きこう）</b>という小さなあなで、葉のうら側に多くあります。</p>
<p>晴れた日や夏は、蒸散で出ていく水が多いので、土が早くかわきます。くもりや雨の日、室内では、出ていく水が少ないので、土はなかなかかわきません。同じ植物でも、季節や天気で水やりの回数が変わるのは、このためです。</p>

<h2>サボテンは、なぜ水が少なくていいの？</h2>
<p>サボテンは雨の少ない土地で生まれた植物で、体の中に水をためています。しばらく水がなくても、ためた水を使って生きられます。</p>
<p>もう一つのひみつは、気孔を開く時間です。ふつうの植物は、昼に気孔を開いて二酸化炭素を取り入れますが、そのとき水もたくさん出ていってしまいます。サボテンのなかまは、すずしい夜に気孔を開いて二酸化炭素を取り入れておき、昼は気孔を閉じて、水が出ていくのをふせぎます。このやり方を<b>CAM型光合成</b>といい、サボテン科やベンケイソウ科（エケベリアなどの多肉植物）で知られています。</p>
<p>そのかわり、育つのはゆっくりです。水をあまり使わないので、水をやりすぎると土がいつまでもかわかず、根ぐされになりやすくなります。</p>

<h2>イネは、なぜ水の中で育つの？</h2>
<p>ふつうの植物の根は、水びたしの土では酸素が足りなくなって育ちにくくなります。イネは、根の中に<b>通気組織（つうきそしき）</b>という空気の通り道を作ることができ、地上の部分から根の先まで酸素がとどきます。JAグループの資料にも、イネはくきのまん中にあいたあなを酸素が通るので、酸素の少ない水の中でも育つこと、このしくみのない多くの雑草は育ちにくくなることが書かれています。</p>
<p>バケツ稲では、とちゅうで水をぬいて土をかわかす「中干し（なかぼし）」もします。土が酸素を取りこみ、根が水をもとめてのびるので、じょうぶなイネになります。</p>

<h2>朝に水をやるとよい理由・受け皿に水をためない理由</h2>
<ul>
<li><b>朝にやる</b>：光合成がさかんになる午前中に、水が行きわたるようにするためです。カゴメの解説では、早朝から午前9時ごろまでにすませ、夕方より後は、くきがひょろひょろにのびる「徒長（とちょう）」や病気の原因になるので、ひかえるのがよいとされています。アサガオのページでも、夏は気温が高くならないうちに、とされています。</li>
<li><b>受け皿に水をためない</b>：たまったままの水は、根ぐされや虫がわく原因になります。水やりのあと、受け皿に出た水はすてましょう。</li>
<li><b>葉ではなく根もとに</b>：ミニトマトは、病気をふせぐために、葉にかけずに根もとにやります。サボテンも、体にかからないようにやります。</li>
</ul>

<h2>学校の勉強とのつながり</h2>
<ul>
<li><b>小1・小2 生活科</b>：「動物を飼ったり植物を育てたりする活動」。アサガオやミニトマトなどを自分の鉢で育て、毎日の水やりや世話を通して、育つようすに気づきます。</li>
<li><b>小3 理科「身の回りの生物」</b>：植物の育ち方には決まった順序があり、体は根・くき・葉からできています。</li>
<li><b>小4 理科「季節と生物」</b>：植物の成長は、季節によってちがいます。</li>
<li><b>小5 理科「植物の発芽、成長、結実」</b>：発芽や成長に必要な条件を調べます。</li>
<li><b>小6 理科「植物の養分と水の通り道」</b>：根・くき・葉には水の通り道があり、根からすい上げられた水は、おもに葉から蒸散によって出ていきます。</li>
</ul>

<h2>たしかめクイズ</h2>
<div class="mz-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターの設定（めやす）</h2>
<p>ここから下の数字は、資料の数字ではなく、<b>このページで決めた設定（めやす）</b>です。本当のかわき方は、気温・風・日当たり・鉢の材質・土・株の大きさで大きく変わります。</p>
<h3>植物ごとの設定</h3>
{plant_table()}
<p>「しめり具合」は、0が「植物がもう水をすえない」、1が「たっぷり水をやって、余分が流れ出たあと」です。「表面がかわいた」は {K['SURF']:g} より下、「中までかわいた」は {K['DEEP']:g} より下としています。はじめの土のしめり具合は {K['M0']:g} です。</p>
<h3>鉢と土：植物が使える水の量（たっぷりやったあと）</h3>
{pot_table()}
<h3>かわく速さの倍率</h3>
<ul>
<li><b>季節</b>：{"・".join(f'{v["n"]} {v["f"]:g}倍' for v in SEASON.values())}（春が1）</li>
<li><b>天気</b>：{"・".join(f'{v["n"]} {v["f"]:g}倍' for v in WEATHER.values())}。「おまかせ」では、{"・".join(f'{v["n"]} {int(w * 100)}%' for v, w in zip(WEATHER.values(), K["WPROB"]))} の割合で日がわりになります。</li>
<li><b>置き場所</b>：{"・".join(f'{v["n"]} {v["f"]:g}倍' for v in PLACE.values())}。軒下と室内には雨が当たりません。</li>
<li><b>土の表面からの蒸発</b>：春の晴れた日なたで、しめった土から1日に深さ{K['E0'] * 10:g}mmぶん（6号鉢で約{E_DAY['p6']:.0f}mL）。土がかわくほど少なくなります。</li>
<li><b>雨</b>：雨の日は{K['RAIN_MM']}mmふるとしています（6号鉢で約{RAIN_ML['p6']:.0f}mL）。</li>
<li><b>受け皿</b>：「ためたまま」にすると、土の量の{int(K['SAUC_CAP'] * 100)}%まで水がたまり、土が下から水をすい上げます。</li>
</ul>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>季節は「かわく速さ」と「休む季節」を変えるだけです。寒さや暑さで植物がいたむこと、その季節に本当に育つかどうかは入れていません（たとえば、冬のアサガオも育ってしまいます）。</li>
<li>肥料、病気や虫、風、鉢の材質（素焼きとプラスチックのちがい）は入れていません。</li>
<li>土のしめり具合は、鉢全体で1つの数字にしています。本当は、表面が先にかわき、底のほうは長くしめっています。絵では、上のほうを少しうすい色にしています。</li>
<li>イネの「中干し」や、穂が出たあとに水を浅くすることは、自動のルールには入れていません（自分で水やりを止めると、ためせます）。</li>
<li>サボテンと多肉植物は、昼に蒸散をしないことにしています。ポトスの「葉水」（霧ふき）は入れていません。</li>
<li>育つ速さは、見やすいように本当より速くしてあります。植物の絵は、ふんいきを伝えるための表現です。</li>
<li>鉢の「号」は口の直径のめやす（1号が約3cm）で、土の量は、このページで決めた数字です。</li>
</ul>

<h2>まとめ：水やりは「植物を見て、土をさわって」</h2>
<p>水やりのちょうどよさは、植物によっても、季節や天気、鉢や土によっても変わります。だから「何日に1回」と決めてしまうより、<b>土をさわってかわき具合をたしかめ、葉のようすを見る</b>のがいちばんです。学校や家の植物でも、土の色や重さ、葉のはりをくらべてみましょう。</p>
"""

REFS = [
    f'NHK出版「みんなの趣味の園芸」植物図鑑 アサガオの育て方 <a href="{U["asagao"]}" target="_blank" rel="noopener">{U["asagao"]}</a> （花がさくまではやや控えめ、さきはじめたらたっぷり。夏は朝夕、気温が高くならないうちに）',
    f'同 トマトの育て方 <a href="{U["tomato"]}" target="_blank" rel="noopener">{U["tomato"]}</a> （原産地は雨の少ない南米アンデス高地。水やりを控えればよいわけではなく、葉やくきにかけず根もとにたっぷり）',
    f'カゴメ「【トマト栽培】初心者でも失敗しない『水やり』の基本のルール」（記事監修：カゴメアグリフレッシュ） <a href="{U["kagome"]}" target="_blank" rel="noopener">{U["kagome"]}</a> （早朝〜午前9時ごろまで、土の表面がかわいてからたっぷり、根もとへ、受け皿の水は根ぐされや虫の原因）',
    f'「みんなの趣味の園芸」ヒマワリの育て方 <a href="{U["himawari"]}" target="_blank" rel="noopener">{U["himawari"]}</a> （発芽〜生育初期は表土がかわいたらたっぷり、育つにつれてへらす、大きな品種は夏にほぼ毎日）',
    f'KINCHO園芸「ほうせんかの育て方」（監修：園芸研究家 矢澤秀成） <a href="{U["housenka"]}" target="_blank" rel="noopener">{U["housenka"]}</a> （かんそうに弱い、土の表面がかわく前にたっぷり）',
    f'「みんなの趣味の園芸」チューリップの育て方 <a href="{U["tulip"]}" target="_blank" rel="noopener">{U["tulip"]}</a> （鉢植えは鉢土の表面がよくかわいたときにたっぷり）',
    f'ハイポネックスジャパン「サボテン類の育て方や栽培のコツ」 <a href="{U["saboten"]}" target="_blank" rel="noopener">{U["saboten"]}</a> （春から秋は2週間に1回、冬は1か月に1回。土が完全にかわいてから）',
    f'「みんなの趣味の園芸」記事「【サボテン・多肉植物の冬越し】その水やり大丈夫？迷ったら乾かす勇気を！」（2025年12月31日） <a href="{U["fuyu"]}" target="_blank" rel="noopener">{U["fuyu"]}</a> （冬は1か月に数回、鉢内が軽くしめる程度。しぼんでも、たくわえた水を使っている自然なすがた）',
    f'「みんなの趣味の園芸」多肉植物の生育タイプとは？ <a href="{H.escape(U["type"])}" target="_blank" rel="noopener">{H.escape(U["type"])}</a> （春秋型・夏型・冬型。サボテンの育て方は、ほとんどが夏型に準じる。冬型の水やりは晴れた日の午前中に）',
    f'「みんなの趣味の園芸」エケベリアの育て方 <a href="{U["taniku"]}" target="_blank" rel="noopener">{U["taniku"]}</a> （春と秋は表面がかわいたらたっぷり、梅雨明け〜夏と冬の休眠期はひかえる）',
    f'「みんなの趣味の園芸」ポトスの育て方 <a href="{U["pothos"]}" target="_blank" rel="noopener">{U["pothos"]}</a> （春〜秋は半日陰。鉢土の表面がかわいてきたら水、冬はかわかし気味、葉水をこまめに）',
    f'JAグループ「バケツ稲づくりマニュアル」 <a href="{U["ja1"]}" target="_blank" rel="noopener">{U["ja1"]}</a> （植えかえ後は水1cm、根づいたら5cm。くきがふくらみはじめてから穂が出るまで5cm、穂が出た後は3cm。中干しをすると土が酸素を取りこみ、根がのびる）',
    f'JAグループ「バケツ稲の生育」資料 <a href="{U["ja2"]}" target="_blank" rel="noopener">{U["ja2"]}</a> （イネはくきのまん中にあいたあなを酸素が通るので、酸欠の水の中でも育つ。中干しのめやす、落水）',
    f'サカタのタネ 園芸通信「バジルの育て方・栽培方法」 <a href="{U["basil"]}" target="_blank" rel="noopener">{U["basil"]}</a> （かんそうに弱い。土の表面がかわいたら底から流れ出すくらいたっぷり。かれる原因の多くは根ぐされ）',
    f'文部科学省「小学校学習指導要領（平成29年告示）解説 理科編」 <a href="{U["rika"]}" target="_blank" rel="noopener">{U["rika"]}</a> （第6学年「植物の養分と水の通り道」：根、茎及び葉には水の通り道があり、根から吸い上げられた水は主に葉から蒸散により排出される。第3学年「身の回りの生物」ほか）',
    f'文部科学省「小学校学習指導要領（平成29年告示）解説 生活編」 <a href="{U["seikatsu"]}" target="_blank" rel="noopener">{U["seikatsu"]}</a> （内容(7) 動物を飼ったり植物を育てたりする活動）',
    f'ウィキペディア日本語版「蒸散」 <a href="{U["jousan"]}" target="_blank" rel="noopener">{U["jousan"]}</a> （蒸散はおもに葉のうら側で起こる。気孔がうら側に集中しているため）',
    f'ウィキペディア日本語版「CAM型光合成」 <a href="{U["cam"]}" target="_blank" rel="noopener">{U["cam"]}</a> （すずしい夜に気孔を開けて二酸化炭素を取りこみ、昼は気孔を閉じて水分の損失をおさえる。サボテン科・ベンケイソウ科など）',
    f'名古屋大学 プレスリリース「イネの水田での生育を支える通気組織形成の仕組みを解明」（2019年9月） <a href="{U["nagoya"]}" target="_blank" rel="noopener">{U["nagoya"]}</a> （根は土の中の酸素で呼吸する。水につかって酸素が足りないと育ちにくい。通気組織は地上部から根の先への酸素の通り道）',
    "土のかわく速さ、植物が葉から出す水の量、しおれるまでの日数、根が弱る速さ、鉢の土の量、雨の量、天気の割合は、このページで決めた設定（めやす）です。",
]

STAGE = r"""
<style>
.panel h2.mz-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.mz-h:first-child{margin-top:0}
.mz-cv{display:block;width:100%;border-radius:14px;border:1px solid #bbf7d0;background:#e0f2fe;touch-action:pan-y}
#mzCv{aspect-ratio:16/10}
#mzCv.mz-cmp{aspect-ratio:16/9;cursor:pointer}
#mzLearn{aspect-ratio:16/8}
.mz-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.mz-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.mz-ctrl .btn{width:auto;padding:11px 18px;min-height:44px}
.mz-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.mz-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px}
.mz-chips button.on{background:#dcfce7;border-color:#16a34a;color:#14532d}
.mz-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;align-self:center;flex:0 0 auto}
.mz-slider{margin-top:10px}
.mz-slider label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:14px;margin-bottom:4px}
.mz-slider label b{font-size:20px;color:#15803d;font-variant-numeric:tabular-nums;text-align:right}
.mz-slider input[type=range]{width:100%;height:34px;accent-color:#16a34a}
.mz-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:12px}
.mz-sum div{background:#dcfce7;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.mz-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.mz-sum b{display:block;font-size:16px;color:#14532d;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.mz-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.mz-note{font-size:13.5px;color:var(--ink);background:#dcfce7;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700}
.mz-box{border:1px solid var(--line);border-radius:14px;padding:10px 12px 12px;margin-top:12px;background:#fff}
.mz-box>b{font-size:13.5px}
.mz-bar{display:flex;height:26px;border-radius:8px;overflow:hidden;background:#f1f5f9;margin-top:6px}
.mz-bar i{display:block;min-width:0;height:100%}
.mz-barl{font-size:12px;font-weight:800;color:var(--ink-2);margin-top:10px}
.mz-leg{display:flex;flex-wrap:wrap;gap:6px 12px;margin-top:8px;font-size:12.5px;line-height:1.5}
.mz-leg span{display:inline-flex;align-items:center;gap:5px;white-space:nowrap}
.mz-leg i{display:inline-block;width:12px;height:12px;border-radius:3px;flex:0 0 auto}
.mz-cal{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:4px;margin-top:10px}
.mz-cal div{border-radius:8px;padding:4px 2px 5px;text-align:center;font-size:10.5px;line-height:1.35;min-width:0;background:#f8fafc;border:1px solid var(--line);overflow:hidden}
.mz-cal div b{display:block;font-size:11px}
.mz-cal div em{display:block;font-style:normal;font-size:13px;line-height:1.2}
.mz-cal div small{display:block;font-size:10px;color:#1d4ed8;font-weight:800;white-space:nowrap}
.mz-cal .s-ok{background:#f0fdf4}.mz-cal .s-bloom{background:#fdf2f8}.mz-cal .s-wilt{background:#fef3c7}.mz-cal .s-wet{background:#e0e7ff}.mz-cal .s-dead{background:#e5e7eb;color:#6b7280}.mz-cal .s-now{outline:2px solid #16a34a}
.mz-empty{font-size:13px;color:var(--ink-2);background:#f8fafc;border:1px dashed var(--line);border-radius:12px;padding:14px;text-align:center;margin-top:10px}
.mz-cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:10px}
.mz-cards div{background:#f8fafc;border:1px solid var(--line);border-radius:12px;padding:10px 12px;font-size:13px;line-height:1.65;min-width:0}
.mz-cards b{display:block;color:#14532d;font-size:14px}
.mz-end{background:linear-gradient(135deg,#dcfce7,#ecfeff);border:1px solid #bbf7d0;border-radius:14px;padding:14px 16px;margin-top:12px;font-size:14px;line-height:1.8}
.mz-end b{color:#15803d}
.mz-tbl{overflow-x:auto;margin-top:10px}
.mz-tbl table{width:100%;border-collapse:collapse;font-size:12.5px;min-width:480px}
.mz-tbl th,.mz-tbl td{border:1px solid var(--line);padding:6px 8px;text-align:center}
.mz-tbl th{background:#f0fdf4}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:600px}
.mz-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.mz-quiz summary{cursor:pointer;font-weight:700}
.mz-quiz p{margin:8px 0 2px}
@media (max-width:760px){.mz-sum{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#mzCv{aspect-ratio:4/5}#mzCv.mz-cmp{aspect-ratio:4/5}#mzCv.mz-g4{aspect-ratio:3/4}#mzLearn{aspect-ratio:1/1}.mz-cards{grid-template-columns:1fr}.mz-sum b{font-size:15px}.mz-ctrl .btn{padding:11px 14px}.mz-slider label b{font-size:17px}.mz-chips button{padding:8px 11px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="mz-h">① 植物をえらんで、水やりをして育てる</h2>
    <div class="mz-chips" id="mzMode"><span class="mz-lab">モード</span><button type="button" data-v="one">1つ育てる</button><button type="button" data-v="cmp">ならべてくらべる（2〜4種類）</button></div>
    <div class="mz-chips" id="mzPlants"></div>
    <canvas class="mz-cv" id="mzCv" style="margin-top:10px" aria-label="鉢を切って中をのぞいた絵。土のしめり具合、根、しみこむ水、鉢の底から出る水、葉から出ていく水が見えます"></canvas>
    <p class="mz-hint">土の色がこいほど、しめっています。土の中の<b>青いつぶは水</b>、<b>白いあわは空気</b>です。右のたてのメーターは土のしめり具合で、<b>緑の所がその植物の「ちょうどいい」</b>です。葉から上がる水色のつぶは蒸散、土から上がる白いつぶは蒸発です。</p>
    <div class="mz-sum">
      <div><span>日にちと天気</span><b id="sD"></b><small id="sDs"></small></div>
      <div><span>土のしめり具合</span><b id="sM"></b><small id="sMs"></small></div>
      <div><span>植物のようす</span><b id="sS"></b><small id="sSs"></small></div>
      <div><span>土の中の空気</span><b id="sA"></b><small id="sAs"></small></div>
    </div>
    <p class="mz-note" id="mzNote" aria-live="polite"></p>

    <div class="mz-slider">
      <label for="mzAmt"><span>🚿 1回にやる水の量</span><b id="mzAmtV"></b></label>
      <input type="range" id="mzAmt" min="50" max="1500" step="10" value="300" aria-label="1回にやる水の量">
    </div>
    <div class="mz-ctrl">
      <button class="btn btn-primary" id="mzWater" type="button">🚿 じょうろで水をやる</button>
      <button class="btn btn-ghost" id="mzTap" type="button">💧 たっぷりやる（底から出るまで）</button>
    </div>
    <div class="mz-chips" id="mzRule"></div>
    <div class="mz-ctrl">
      <button class="btn btn-primary" id="mzPlay" type="button">▶ 日にちを進める</button>
      <button class="btn btn-ghost" id="mzD1" type="button">＋1日</button>
      <button class="btn btn-ghost" id="mzD7" type="button">＋7日</button>
      <button class="btn btn-ghost" id="mzRe" type="button">↩ はじめから</button>
    </div>
    <div class="mz-chips" id="mzSpeed"><span class="mz-lab">速さ</span><button type="button" data-v="1">ゆっくり</button><button type="button" data-v="2">ふつう</button><button type="button" data-v="3">はやい</button></div>

    <div class="mz-box">
      <b>🌤 育てる場所と鉢（かわく速さが変わります）</b>
      <div class="mz-chips" id="mzSeason"></div>
      <div class="mz-chips" id="mzWeather"></div>
      <div class="mz-chips" id="mzPlace"></div>
      <div class="mz-chips" id="mzPot"></div>
      <div class="mz-chips" id="mzSoil"></div>
      <div class="mz-chips" id="mzSaucer"><span class="mz-lab">受け皿</span><button type="button" data-v="0">出た水はすてる</button><button type="button" data-v="1">水をためたまま</button></div>
      <div class="mz-ctrl"><button class="btn btn-ghost" id="mzRec" type="button">🌱 この植物に合う置き場所・鉢・土・水やりにする</button></div>
      <p class="mz-hint" style="margin-bottom:0">鉢・土・植物を変えると、1日目からやり直しになります。季節・天気・置き場所・水やりのルールは、とちゅうでも変えられます。</p>
    </div>

    <div id="mzCmpWrap" style="display:none">
      <h2 class="mz-h">② ならべた植物の結果</h2>
      <div class="mz-tbl" id="mzCmp"></div>
      <p class="mz-hint">絵の中の鉢をタップ（クリック）すると、下の「水の出入り」と「カレンダー」がその植物に切りかわります。</p>
    </div>

    <h2 class="mz-h">③ 水の出入り（入れた水は、どこへ行った？）</h2>
    <div id="mzBud"></div>

    <h2 class="mz-h">④ 水やりカレンダー</h2>
    <p class="mz-hint" id="mzCalSum"></p>
    <div class="mz-cal" id="mzCal"></div>

    <h2 class="mz-h">⑤ 水の通り道：ふつうの植物・サボテン・イネ</h2>
    <canvas class="mz-cv" id="mzLearn" aria-label="根からすい上げた水が葉の気孔から出ていくようす。サボテンの気孔、イネの空気の通り道"></canvas>
    <div class="mz-chips" id="mzLearnMode"><button type="button" data-v="day">ふつうの植物（昼）</button><button type="button" data-v="camd">サボテン（昼）</button><button type="button" data-v="camn">サボテン（夜）</button><button type="button" data-v="rice">イネ（水の中）</button></div>
    <p class="mz-note" id="mzLearnNote"></p>
    <div class="mz-cards">
      <div><b>🌅 水やりは朝に</b>光合成がさかんになる午前中に、水が行きわたります。夏は、気温が高くならないうちに。</div>
      <div><b>🥣 受け皿の水はすてる</b>ためたままにすると、底の土がずっと水につかり、根が息をできなくなります。</div>
      <div><b>👆 土をさわってたしかめる</b>「何日に1回」と決めず、表面がかわいたかどうかを、目と指でたしかめます。</div>
    </div>

    <div class="mz-end" id="mzEnd"></div>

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
  const sm = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const fr = x => x - Math.floor(x);
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const TAU = Math.PI * 2;
  const RM = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);   // 動きを減らす設定
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';

  // ---------- 設定（めやす）。Python 側の CFG と同じもの ----------
  const CFG = /*CFG*/;
  const PL = CFG.plants, PLI = {}, POTS = {}, SOILS = {}, K = CFG.k, SEASON = CFG.season, WEATHER = CFG.weather, PLACE = CFG.place, LIGHT = CFG.light;
  PL.forEach(p => PLI[p.id] = p); CFG.pots.forEach(p => POTS[p.id] = p); CFG.soils.forEach(s => SOILS[s.id] = s);
  const RULES = [['manual', '自分でやる'], ['daily', '毎日やる'], ['surface', '表面がかわいたらたっぷり'], ['deep', '中までかわいてからたっぷり'], ['pond', '水をためておく（深さ5cm）']];
  const WK = ['sun', 'cloud', 'rain'];

  // ---------- 状態 ----------
  const st = { mode: 'one', plant: 'asagao', cmp: ['asagao', 'saboten', 'ine'], sel: 0, pot: 'p6', soil: 'baiyou', place: 'sun', season: 'spring', weather: 'auto',
    rule: 'manual', amt: 300, saucer: false, play: false, speed: 2, day: 0, tod: 0, wNow: 'sun', pots: [], seed: 7 };
  let TT = 0, dirty = true, domKey = '', calKey = '';
  const ids = () => st.mode === 'one' ? [st.plant] : st.cmp;
  function geom() { const pot = POTS[st.pot], so = SOILS[st.soil], A = Math.PI * pot.d * pot.d / 4; return { pot, so, A, V: pot.V, sat: so.sat * pot.V, fc: so.fc * pot.V, wp: so.wp * pot.V, rimV: pot.rim * A, mSat: (so.sat - so.wp) / (so.fc - so.wp) }; }
  const soilW = (p, G) => Math.min(p.W, G.sat), pondOf = (p, G) => Math.max(0, p.W - G.sat);
  const mOf = (p, G) => (soilW(p, G) - G.wp) / (G.fc - G.wp);
  const isDead = p => p.dmg >= 1 || p.rot >= 1;
  function mk(id, i) {
    const G = geom(), W = G.wp + K.M0 * (G.fc - G.wp), r = rng(1000 + i * 77 + id.length * 131 + id.charCodeAt(0) * 7), pts = [];
    for (let k = 0; k < 90; k++) pts.push({ u: r(), v: r(), r: r(), s: r() });
    return { id, P: PLI[id], W, sauc: 0, store: 1, dmg: 0, rot: 0, g: .04, led: { init: W, can: 0, rain: 0, out: 0, evap: 0, tr: 0 }, log: [], today: null,
      pour: 0, drip: 0, front: 1, fE: 0, fT: 0, wiltV: 0, pts, seed: Math.floor(r() * 1e6), nW: 0 };
  }
  function settle(p, G, f) {
    if (!G.pot.hole) { const cap = G.sat + G.rimV; if (p.W > cap) { p.led.out += p.W - cap; p.W = cap; p.drip = 1; } return; }
    const tgt = G.fc + K.SAUC_WET * (G.sat - G.fc), base = (st.saucer && p.sauc > 0) ? tgt : G.fc, ex = p.W - base;
    if (ex > 0) {
      const d = ex * (1 - Math.pow(1 - G.so.kd, f)); p.W -= d;
      if (st.saucer) { const s = Math.min(d, Math.max(0, K.SAUC_CAP * G.V - p.sauc)); p.sauc += s; p.led.out += d - s; if (d > .5) p.drip = Math.max(p.drip, d - s > .5 ? 1 : .6); }
      else { p.led.out += d; if (d > .5) p.drip = 1; }
    }
    if (st.saucer && p.sauc > 0 && p.W < tgt) { const u = Math.min(p.sauc, tgt - p.W); p.W += u; p.sauc -= u; }
  }
  function addWater(p, ml, src) {
    ml = Math.max(0, +ml || 0); if (ml <= 0) return 0; const G = geom();
    p.led[src] += ml; p.W += ml; p.front = 0;
    if (src === 'can') { p.today.ml += ml; p.today.n++; p.pour = 1; p.nW++; }
    if (G.pot.hole) { const cap = G.sat + G.rimV; if (p.W > cap) { p.led.out += p.W - cap; p.W = cap; p.drip = 1; } }
    settle(p, G, 1); dirty = true; return ml;
  }
  // たっぷり＝土が持てる分まで＋底から少し出るくらい（あななしの入れ物は、土がしめる分まで）
  function tapAmt(p) { const G = geom(), need = Math.max(0, G.fc - soilW(p, G)) / (G.pot.hole ? G.so.kd + (1 - G.so.kd) * .999 : 1) + (G.pot.hole ? K.TAP_X * G.V : 0); return pondOf(p, G) > 0 ? 0 : Math.ceil(need / 10) * 10; }
  function autoWater(p) {
    if (p.today.auto || isDead(p)) return; const G = geom(), m = mOf(p, G), pd = pondOf(p, G);
    if (st.rule === 'manual') return; p.today.auto = true;
    if (st.rule === 'daily') addWater(p, st.amt, 'can');
    else if (st.rule === 'surface') { if (m < K.SURF && pd <= 0) addWater(p, tapAmt(p), 'can'); }
    else if (st.rule === 'deep') { if (m < K.DEEP) addWater(p, tapAmt(p), 'can'); }
    else if (st.rule === 'pond') { const tgt = G.sat + (G.pot.hole ? 0 : K.POND_CM * G.A), add = Math.ceil((tgt - p.W) / 10) * 10; if (add >= 20) addWater(p, add, 'can'); }
  }
  function pickW() { const u = rng(st.seed * 7919 + st.day * 31 + 5)(); return u < K.WPROB[0] ? 'sun' : u < K.WPROB[0] + K.WPROB[1] ? 'cloud' : 'rain'; }
  function dayStart() {
    st.wNow = st.weather === 'auto' ? pickW() : st.weather; const G = geom();
    st.pots.forEach(p => {
      p.today = { d: st.day + 1, w: st.wNow, ml: 0, n: 0, rain: 0, st: '', auto: false }; p.log.push(p.today);
      if (st.wNow === 'rain' && PLACE[st.place].rain) { const r = K.RAIN_MM * .1 * G.A; p.today.rain = r; addWater(p, r, 'rain'); }
      autoWater(p);
    });
  }
  function stateOf(p) {
    const G = geom(), m = mOf(p, G);
    if (p.dmg >= 1) return 'dead-dry'; if (p.rot >= 1) return 'dead-rot';
    if (p.rot > .25) return 'rot'; if (p.store < .6) return 'wilt';
    if (!p.P.aer && m > p.P.mHi && p.rot > .05) return 'wet';
    return p.g >= 1 ? 'fruit' : p.g >= .8 ? 'bloom' : p.g >= .7 ? 'bud' : 'ok';
  }
  function stLabel(p, k) {
    k = k || stateOf(p);
    return { 'dead-dry': ['🥀', '水不足でかれた'], 'dead-rot': ['🫧', '根ぐされでかれた'], rot: ['🫧', '根ぐされぎみ'], wilt: ['🥀', p.P.cam ? 'しぼんできた' : 'しおれている'], wet: ['💦', 'しめりすぎ'],
      ok: ['🌱', '元気に育っている'], bud: ['🌿', p.P.st[0]], bloom: [p.P.e, p.P.st[1]], fruit: ['✨', p.P.st[2]] }[k];
  }
  const health = p => Math.round(100 * (1 - Math.max(p.dmg, p.rot)) * (.5 + .5 * p.store));
  function step(dt) {
    const G = geom(), isDay = st.tod < .5, D = SEASON[st.season].f * WEATHER[st.wNow].f * PLACE[st.place].f, Dc = clamp(D, .3, 1.8);
    st.pots.forEach(p => {
      const P = p.P, dead = isDead(p), dorm = P.dorm.indexOf(st.season) >= 0;
      let E = K.E0 * G.A * D * (isDay ? 1.5 : .5) * (pondOf(p, G) > 0 ? 1 : clamp(mOf(p, G), 0, 1)) * dt;
      E = Math.min(E, Math.max(0, p.W - K.AIR_DRY * G.wp)); p.W -= E; p.led.evap += E;
      let T = 0;
      if (!dead) {
        const dn = P.cam ? (isDay ? 0 : 2) : (isDay ? 2 : 0), size = (.12 + .88 * p.g) * Math.sqrt(G.V / K.V_REF);
        T = P.tr * size * D * dn * clamp(mOf(p, G) / K.M_CRIT, 0, 1) * (1 - p.rot) * (dorm ? K.DORM_T : 1) * (p.store > 0 ? 1 : .3) * dt;
        T = Math.min(T, Math.max(0, p.W - G.wp)); p.W -= T; p.led.tr += T;
      }
      p.fE = E / dt; p.fT = T / dt;
      settle(p, G, dt);
      if (dead) return;
      const m = mOf(p, G);
      if (m < P.mLo) { p.store = Math.max(0, p.store - (1 - Math.max(0, m) / P.mLo) * Dc / P.sd * dt); if (p.store <= 0) p.dmg = Math.min(1, p.dmg + K.DMG * dt); }
      else p.store = Math.min(1, p.store + K.REC_S * dt);
      const f = P.aer ? 0 : clamp((m - P.mHi) / Math.max(.05, 1.1 - P.mHi), 0, 1) + (m > 1.1 ? clamp((m - 1.1) / Math.max(.05, G.mSat - 1.1), 0, 1) * 1.5 : 0);
      if (f > 0) p.rot = Math.min(1, p.rot + f * P.rot * (dorm ? K.DORM_R : 1) * dt); else if (p.rot < K.ROT_FIX) p.rot = Math.max(0, p.rot - K.REC_R * dt);
      if (!dorm) { const vig = (p.store > .9 ? 1 : p.store * .5) * (1 - p.rot); p.g = Math.min(1, p.g + LIGHT[P.light][st.place] * vig / P.days * dt); }
    });
  }
  function advance(dd) {
    const n = Math.max(1, Math.ceil(dd * 24 - 1e-9)), h = dd / n;
    for (let i = 0; i < n; i++) {
      step(h); st.tod += h;
      if (st.tod >= 1 - 1e-9) { st.pots.forEach(p => { p.today.st = stateOf(p); }); st.tod = Math.max(0, st.tod - 1); if (st.tod < 1e-9) st.tod = 0; st.day++; dayStart(); }
    }
    dirty = true;
  }
  function reset() { st.day = 0; st.tod = 0; st.play = false; st.sel = clamp(st.sel, 0, ids().length - 1); st.pots = ids().map(mk); dayStart(); dirty = true; domKey = calKey = ''; }
  const main = () => st.pots[clamp(st.sel, 0, st.pots.length - 1)];
  function budget(p) {
    const G = geom(), L = p.led, soil = soilW(p, G), pond = pondOf(p, G), inp = L.init + L.can + L.rain, outp = soil + pond + p.sauc + L.out + L.evap + L.tr;
    return { init: L.init, can: L.can, rain: L.rain, soil, pond, saucer: p.sauc, out: L.out, evap: L.evap, transp: L.tr, inSum: inp, outSum: outp, err: inp - outp };
  }

  // ---------- 絵の道具 ----------
  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1), pw = Math.round(w * d), ph = Math.round(h * d);
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    const x = c.getContext('2d'); x.setTransform(d, 0, 0, d, 0, 0); return [w, h, x];
  }
  function pill(c, x0b, x1b, text, x, y, align, col, size, bg) {
    size = size || 12; c.font = `700 ${size}px ${FONT}`; c.textBaseline = 'middle';
    const tw = c.measureText(text).width, w = tw + 14, hh = size + 9;
    const x0 = clamp(align === 'c' ? x - w / 2 : align === 'r' ? x - w : x, x0b + 3, Math.max(x0b + 3, x1b - w - 3));
    c.fillStyle = bg || 'rgba(15,23,42,.72)'; c.beginPath(); c.roundRect ? c.roundRect(x0, y - hh / 2, w, hh, hh / 2) : c.rect(x0, y - hh / 2, w, hh); c.fill();
    c.fillStyle = col || '#fff'; c.textAlign = 'left'; c.fillText(text, x0 + 7, y + .5);
  }
  const rgb = a => 'rgb(' + a.map(v => Math.round(v)).join(',') + ')';
  const mix3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], clamp(t, 0, 1)));
  function tone(p, base) {
    if (p.dmg >= 1) return 'rgb(150,112,62)'; if (p.rot >= 1) return 'rgb(92,88,48)';
    return rgb(mix3(mix3(base, [200, 178, 84], (1 - p.store) * .55 + p.dmg * .5), [100, 98, 52], p.rot * .9));
  }
  function line(c, pts, col, lw) { c.strokeStyle = col; c.lineWidth = lw; c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath(); pts.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])); c.stroke(); }
  function leaf(c, x, y, ang, L, Wd, col, type, vein) {
    c.save(); c.translate(x, y); c.rotate(ang); c.fillStyle = col; c.beginPath();
    if (type === 'heart') { c.moveTo(0, 0); c.bezierCurveTo(L * .05, -Wd * 1.25, L * .8, -Wd * .9, L, 0); c.bezierCurveTo(L * .8, Wd * .9, L * .05, Wd * 1.25, 0, 0); }
    else if (type === 'strap') { c.moveTo(0, -Wd * .5); c.quadraticCurveTo(L * .6, -Wd * .7, L, 0); c.quadraticCurveTo(L * .6, Wd * .7, 0, Wd * .5); }
    else { c.moveTo(0, 0); c.quadraticCurveTo(L * .45, -Wd, L, 0); c.quadraticCurveTo(L * .45, Wd, 0, 0); }
    c.closePath(); c.fill();
    if (vein) { c.strokeStyle = vein; c.lineWidth = Math.max(.6, L * .035); c.beginPath(); c.moveTo(L * .05, 0); c.lineTo(L * .85, 0); c.stroke(); }
    c.restore();
  }
  // side: +1 右／−1 左。up: 上向きの角度。w: しおれ（0〜1）で下へたれる
  function sideLeaf(c, x, y, side, up, L, Wd, col, type, w, vein) { const a = lerp(-up, 1.3, w); leaf(c, x, y, side > 0 ? a : Math.PI - a, L, Wd * (1 - .35 * w), col, type, vein); }
  function stemPts(bx, by, hgt, bend, n) {
    const tipX = bx + bend * hgt * .55, tipY = by - hgt * (1 - Math.abs(bend) * .4), pts = [];
    for (let i = 0; i <= n; i++) { const t = i / n, a = (1 - t) * (1 - t), b = 2 * t * (1 - t), d = t * t; pts.push([a * bx + b * bx + d * tipX, a * by + b * (by - hgt * .75) + d * tipY]); }
    return pts;
  }
  const at = (pts, t) => pts[clamp(Math.round(t * (pts.length - 1)), 0, pts.length - 1)];
  function trumpet(c, x, y, r, col, open) {
    if (open < .5) { c.fillStyle = col; c.beginPath(); c.ellipse(x, y, r * .32, r * .75, .3, 0, TAU); c.fill(); return; }
    const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, '#fff'); g.addColorStop(.3, '#fff'); g.addColorStop(.55, col); g.addColorStop(1, col);
    c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill();
    c.strokeStyle = 'rgba(255,255,255,.85)'; c.lineWidth = Math.max(.8, r * .1); c.beginPath(); for (let k = 0; k < 5; k++) { const a = k * TAU / 5 - 1.57; c.moveTo(x, y); c.lineTo(x + Math.cos(a) * r * .9, y + Math.sin(a) * r * .9); } c.stroke();
  }
  function blossom(c, x, y, r, col, n, center) {
    c.fillStyle = col; for (let k = 0; k < n; k++) { const a = k * TAU / n; c.beginPath(); c.ellipse(x + Math.cos(a) * r * .55, y + Math.sin(a) * r * .55, r * .5, r * .3, a, 0, TAU); c.fill(); }
    c.fillStyle = center || '#fde047'; c.beginPath(); c.arc(x, y, r * .3, 0, TAU); c.fill();
  }

  // ---------- 植物の絵（e: c, p, bx, by, H＝使える高さ, g, w＝しおれ, sw＝ゆれ, pw＝鉢の口のはば） ----------
  const PAINT = {
    vine(e) {
      const { c, p, bx, by, H, g, w, sw } = e, hgt = H * (.1 + .9 * Math.pow(g, .8)), G1 = tone(p, [34, 139, 58]), dead = isDead(p);
      if (g > .12) { c.strokeStyle = '#a16207'; c.lineWidth = 2.5; c.beginPath(); c.moveTo(bx, by); c.lineTo(bx, by - H * .98); c.stroke(); }
      const n = Math.max(8, Math.round(hgt / 5)), amp = Math.min(9, H * .045) * (g > .12 ? 1 : .3), pts = [];
      for (let i = 0; i <= n; i++) { const t = i / n; pts.push([bx + Math.sin(t * hgt / 24 * Math.PI) * amp + (w * t * t * hgt * .22) + sw * t * 2, by - t * hgt * (1 - w * .28 * t)]); }
      line(c, pts, G1, Math.max(1.6, H * .012));
      const nl = Math.round(2 + g * 12), L = Math.max(7, H * .085 * (.55 + .45 * g));
      for (let i = 0; i < nl; i++) { const q = at(pts, (i + 1) / (nl + 1)); sideLeaf(c, q[0], q[1], i % 2 ? 1 : -1, .3, L, L * .55, G1, 'heart', w, 'rgba(255,255,255,.25)'); }
      if (g >= .7 && !dead) {
        const nf = g >= .8 ? 2 + Math.round((g - .8) / .2 * 4) : 2, open = g < .8 ? 0 : RM ? 1 : st.tod < .32 ? 1 : 0;
        for (let i = 0; i < nf; i++) { const q = at(pts, .35 + .6 * fr(i * .37 + .11)), s = i % 2 ? 1 : -1; trumpet(c, q[0] + s * L * .9, q[1] - L * .2, L * (g < .8 ? .35 : .62), g < .8 ? '#c7d2fe' : (i % 3 ? p.P.col : '#db2777'), g < .8 ? 0 : open || .2); }
        if (g >= 1) { c.fillStyle = '#92400e'; for (let i = 0; i < 3; i++) { const q = at(pts, .3 + i * .2); c.beginPath(); c.arc(q[0] - L * .5, q[1] + 2, L * .18, 0, TAU); c.fill(); } }
      }
      e.stem = pts;
    },
    tomato(e) {
      const { c, p, bx, by, H, g, w, sw } = e, hgt = H * (.1 + .88 * Math.pow(g, .8)), G1 = tone(p, [46, 125, 50]), dead = isDead(p);
      if (g > .2) { c.strokeStyle = '#a16207'; c.lineWidth = 2.5; c.beginPath(); c.moveTo(bx + 5, by); c.lineTo(bx + 5, by - H * .96); c.stroke(); }
      const pts = stemPts(bx, by, hgt, w * .7 + sw * .01, 14); line(c, pts, G1, Math.max(2, H * .018));
      const nl = Math.round(2 + g * 7), L = Math.max(9, H * .16 * (.5 + .5 * g));
      for (let i = 0; i < nl; i++) {
        const q = at(pts, (i + 1) / (nl + 1.2)), s = i % 2 ? 1 : -1, a = lerp(-.25, 1.2, w), dx = Math.cos(a) * s, dy = Math.sin(a);
        c.strokeStyle = G1; c.lineWidth = 1.2; c.beginPath(); c.moveTo(q[0], q[1]); c.lineTo(q[0] + dx * L, q[1] + dy * L); c.stroke();
        for (let k = 1; k <= 3; k++) { const x = q[0] + dx * L * k / 3, y = q[1] + dy * L * k / 3; leaf(c, x, y, (s > 0 ? a : Math.PI - a) - .9 * s, L * .3, L * .13, G1); leaf(c, x, y, (s > 0 ? a : Math.PI - a) + .9 * s, L * .3, L * .13, G1); }
      }
      if (g >= .7 && !dead) {
        const nc = 1 + Math.round(clamp((g - .7) / .3, 0, 1) * 3);
        for (let i = 0; i < nc; i++) {
          const q = at(pts, .35 + i * .17), s = i % 2 ? -1 : 1, x = q[0] + s * L * .45, y = q[1] + L * .15;
          if (g < .8) blossom(c, x, y, L * .16, '#fde047', 5, '#f59e0b');
          else { const ripe = clamp((g - .8) / .2 - i * .12, 0, 1); c.strokeStyle = G1; c.lineWidth = 1; c.beginPath(); c.moveTo(q[0], q[1]); c.lineTo(x, y + L * .3); c.stroke(); for (let k = 0; k < 4; k++) { c.fillStyle = rgb(mix3([132, 204, 22], [220, 38, 38], ripe - k * .08)); c.beginPath(); c.arc(x + (k % 2 ? 1 : -1) * L * .09, y + k * L * .12, L * .1, 0, TAU); c.fill(); } }
        }
      }
      e.stem = pts;
    },
    sun(e) {
      const { c, p, bx, by, H, g, w, sw } = e, hgt = H * (.1 + .86 * Math.pow(g, .75)), G1 = tone(p, [56, 142, 60]), dead = isDead(p);
      const pts = stemPts(bx, by, hgt, w * .75 + sw * .008, 14); line(c, pts, G1, Math.max(2.4, H * .024));
      const nl = Math.round(2 + g * 8), L = Math.max(9, H * .15 * (.5 + .5 * g));
      for (let i = 0; i < nl; i++) { const q = at(pts, (i + 1) / (nl + 1.6)); sideLeaf(c, q[0], q[1], i % 2 ? 1 : -1, .35, L, L * .42, G1, 'heart', w, 'rgba(255,255,255,.22)'); }
      const tip = pts[pts.length - 1];
      if (g >= .7) {
        const R = H * (g < .8 ? .045 : .1 + .03 * clamp((g - .8) / .2, 0, 1)), hx = tip[0] + w * R, hy = tip[1] + w * R * 1.2;
        if (g < .8 || dead) { c.fillStyle = dead ? '#78716c' : '#65a30d'; c.beginPath(); c.arc(hx, hy, R, 0, TAU); c.fill(); }
        else { c.fillStyle = '#fbbf24'; for (let k = 0; k < 16; k++) { const a = k * TAU / 16; c.beginPath(); c.ellipse(hx + Math.cos(a) * R * .95, hy + Math.sin(a) * R * .95 * (1 - w * .3), R * .5, R * .2, a, 0, TAU); c.fill(); } c.fillStyle = g >= 1 ? '#451a03' : '#92400e'; c.beginPath(); c.ellipse(hx, hy, R * .62, R * .62 * (1 - w * .3), 0, 0, TAU); c.fill(); }
      }
      e.stem = pts;
    },
    herb(e) {
      const { c, p, bx, by, H, g, w, sw } = e, hgt = H * (.12 + .86 * Math.pow(g, .8)), G1 = tone(p, [67, 160, 71]), dead = isDead(p);
      const pts = stemPts(bx, by, hgt, w * .8 + sw * .01, 12); line(c, pts, tone(p, [130, 170, 90]), Math.max(2.2, H * .022));
      const nl = Math.round(3 + g * 11), L = Math.max(8, H * .17 * (.5 + .5 * g));
      for (let i = 0; i < nl; i++) { const q = at(pts, (i + 1) / (nl + 1)); sideLeaf(c, q[0], q[1], i % 2 ? 1 : -1, .45, L, L * .2, G1, 'lance', w, 'rgba(255,255,255,.2)'); }
      if (g >= .7 && !dead) { const nf = 2 + Math.round(clamp((g - .7) / .3, 0, 1) * 5); for (let i = 0; i < nf; i++) { const q = at(pts, .45 + .5 * fr(i * .31 + .2)), s = i % 2 ? 1 : -1; if (g < .8) { c.fillStyle = '#fbcfe8'; c.beginPath(); c.arc(q[0] + s * 5, q[1], 2.5, 0, TAU); c.fill(); } else if (g >= 1 && i % 2) { c.fillStyle = '#84cc16'; c.beginPath(); c.ellipse(q[0] + s * 6, q[1] + 2, 2.5, 5, s * .4, 0, TAU); c.fill(); } else blossom(c, q[0] + s * 7, q[1], Math.max(4, L * .2), i % 3 ? p.P.col : '#f43f5e', 5, '#fef08a'); } }
      e.stem = pts;
    },
    basil(e) {
      const { c, p, bx, by, H, g, w, sw } = e, hgt = H * (.12 + .82 * Math.pow(g, .8)), G1 = tone(p, [56, 161, 76]), dead = isDead(p), L = Math.max(8, H * .14 * (.5 + .5 * g));
      const shoots = g > .35 ? [-.32, 0, .32] : [0];
      shoots.forEach((b, si) => {
        const pts = stemPts(bx, by, hgt * (b ? .8 : 1), b + w * .6 * (b < 0 ? -1 : 1) + sw * .01, 10); line(c, pts, tone(p, [110, 160, 80]), Math.max(1.8, H * .016));
        const nl = Math.round(2 + g * 5);
        for (let i = 0; i < nl; i++) { const q = at(pts, (i + 1.2) / (nl + .6)); sideLeaf(c, q[0], q[1], 1, .3, L, L * .36, G1, 'oval', w, 'rgba(255,255,255,.25)'); sideLeaf(c, q[0], q[1], -1, .3, L, L * .36, G1, 'oval', w, 'rgba(255,255,255,.25)'); }
        if (g >= 1 && !dead) { const t = pts[pts.length - 1]; c.fillStyle = '#f8fafc'; for (let k = 0; k < 5; k++) { c.beginPath(); c.arc(t[0] + (k % 2 ? 2 : -2), t[1] - 3 - k * 4, 2.2, 0, TAU); c.fill(); } }
        if (!si) e.stem = pts; if (!b) e.stem = pts;
      });
    },
    tulip(e) {
      const { c, p, bx, by, H, g, w, sw } = e, G1 = tone(p, [76, 152, 84]), dead = isDead(p), L = H * (.15 + .5 * Math.pow(g, .7));
      [[-1, .95], [1, .85], [-1, .6], [1, .55]].forEach((d, i) => { if (g < .1 + i * .1) return; const a = lerp(-1.25 + i * .12, .9, w); leaf(c, bx + d[0] * 2, by, d[0] > 0 ? a : Math.PI - a, L * d[1], L * .13, G1, 'strap', 'rgba(255,255,255,.2)'); });
      const hgt = H * (.05 + .85 * Math.pow(g, .9)), pts = stemPts(bx, by, hgt, w * .7 + sw * .006, 10);
      if (g > .45) line(c, pts, G1, Math.max(2, H * .02));
      if (g >= .7) {
        const t = pts[pts.length - 1], R = H * .09 * (g < .8 ? .6 : 1);
        c.save(); c.translate(t[0], t[1]); c.rotate(w * 1.6);
        c.fillStyle = dead ? '#78716c' : g < .8 ? '#86efac' : p.P.col; c.beginPath(); c.moveTo(-R * .7, 0); c.quadraticCurveTo(-R * .95, -R * 1.2, -R * .45, -R * 1.9); c.lineTo(-R * .15, -R * 1.35); c.lineTo(0, -R * 2); c.lineTo(R * .15, -R * 1.35); c.lineTo(R * .45, -R * 1.9); c.quadraticCurveTo(R * .95, -R * 1.2, R * .7, 0); c.quadraticCurveTo(0, R * .5, -R * .7, 0); c.fill();
        c.restore();
      }
      e.stem = pts;
    },
    cactus(e) {
      const { c, p, bx, by, H, g, w } = e, dead = isDead(p), bw = H * .5 * (.42 + .58 * g) * (1 - .3 * w), bh = H * .9 * (.3 + .7 * g) * (1 - .08 * w), base = tone(p, [74, 150, 96]);
      c.save(); c.translate(bx, by); c.rotate((p.rot > .4 ? (p.rot - .4) * .9 : 0));
      const gr = c.createLinearGradient(-bw / 2, 0, bw / 2, 0); gr.addColorStop(0, base); gr.addColorStop(.5, tone(p, [110, 185, 125])); gr.addColorStop(1, base);
      c.fillStyle = gr; c.beginPath(); c.moveTo(-bw * .42, 0); c.bezierCurveTo(-bw * .62, -bh * .35, -bw * .5, -bh, 0, -bh); c.bezierCurveTo(bw * .5, -bh, bw * .62, -bh * .35, bw * .42, 0); c.closePath(); c.fill();
      if (p.rot > .15) { const rg = c.createLinearGradient(0, 0, 0, -bh * .7); rg.addColorStop(0, 'rgba(70,45,25,' + clamp(p.rot * 1.1, 0, .9) + ')'); rg.addColorStop(1, 'rgba(70,45,25,0)'); c.fillStyle = rg; c.fill(); }
      c.strokeStyle = 'rgba(20,83,45,' + (.35 + .4 * w) + ')'; c.lineWidth = 1 + w; for (let k = -2; k <= 2; k++) { c.beginPath(); c.moveTo(k * bw * .16, -2); c.quadraticCurveTo(k * bw * .24, -bh * .55, k * bw * .08, -bh * .97); c.stroke(); }
      c.strokeStyle = '#fef9c3'; c.lineWidth = 1; c.beginPath(); for (let k = -2; k <= 2; k++) for (let j = 1; j <= 5; j++) { const t = j / 6, x = k * bw * (.16 + .08 * Math.sin(t * Math.PI)) * (1 - t * .5), y = -bh * t; c.moveTo(x - 2.5, y - 2); c.lineTo(x + 2.5, y + 1); c.moveTo(x + 2.5, y - 2); c.lineTo(x - 2.5, y + 1); } c.stroke();
      if (g >= .7 && !dead) { if (g < .8) { c.fillStyle = '#f9a8d4'; c.beginPath(); c.ellipse(0, -bh - 3, 3, 5, 0, 0, TAU); c.fill(); } else blossom(c, 0, -bh - H * .035, H * .07, p.P.col, 8, '#fde047'); }
      c.restore(); e.top = by - bh;
    },
    rosette(e) {
      const { c, p, bx, by, H, g, w } = e, dead = isDead(p), R = H * (1.0 + 1.3 * g), n = Math.round(7 + g * 9), base = [124, 178, 160];
      for (let layer = 0; layer < 2; layer++) for (let i = 0; i < n; i++) {
        if ((i % 2) !== layer) continue; const t = n === 1 ? .5 : i / (n - 1), a = -Math.PI + .12 + t * (Math.PI - .24), L = R * (.55 + .45 * Math.sin(t * Math.PI)) * (layer ? .8 : 1);
        const col = tone(p, layer ? [150, 200, 180] : base); leaf(c, bx, by, a + (a < -Math.PI / 2 ? -1 : 1) * w * .35, L, L * .26 * (1 - .5 * w), col, 'oval');
        if (!dead) { c.fillStyle = 'rgba(244,114,182,.75)'; c.beginPath(); c.arc(bx + Math.cos(a) * L * .96, by + Math.sin(a) * L * .96, Math.max(1.3, L * .05), 0, TAU); c.fill(); }
      }
      if (g >= .7 && !dead) { const hgt = H * 2.2 * clamp((g - .7) / .2, .2, 1), pts = stemPts(bx, by - R * .5, hgt, .5, 8); line(c, pts, '#c2857a', 1.8); if (g >= .8) for (let k = 0; k < 4; k++) { const q = at(pts, .55 + k * .14); c.fillStyle = p.P.col; c.beginPath(); c.ellipse(q[0] + 2, q[1] + 3, 2.6, 4.4, .3, 0, TAU); c.fill(); } }
      e.top = by - R;
    },
    pothos(e) {
      const { c, p, bx, by, H, g, w, sw, pw } = e, G1 = tone(p, [46, 140, 70]), G2 = tone(p, [200, 220, 120]), nv = 2 + Math.round(g * 4), L = Math.max(8, H * .2 * (.6 + .4 * g));
      for (let v = 0; v < nv; v++) {
        const s = v % 2 ? 1 : -1, k = Math.floor(v / 2), len = H * (.5 + 1.5 * g) * (1 - k * .18), up = H * (.5 - k * .12), pts = [];
        for (let i = 0; i <= 12; i++) { const t = i / 12; pts.push([bx + s * (t * (pw * .5 + 8 + k * 7) + Math.sin(t * 3) * 3) + sw * t, by - Math.sin(Math.min(1, t * 2.2) * Math.PI * .5) * up * (1 - t * .9) * (1 - w * .5) + Math.max(0, t - .45) * len]); }
        line(c, pts, G1, 1.8);
        const nl = 3 + Math.round(g * 5); for (let i = 0; i < nl; i++) { const q = at(pts, (i + 1) / (nl + .3)), a = lerp(.2, 1.35, w * .8 + (i / nl) * .5); const ang = (i % 2 ? 1 : -1) * s > 0 ? a : Math.PI - a; leaf(c, q[0], q[1], ang, L, L * .5 * (1 - .3 * w), G1, 'heart'); leaf(c, q[0], q[1], ang + .12, L * .6, L * .2, G2, 'oval'); }
      }
      e.top = by - H * .6;
    },
    rice(e) {
      const { c, p, bx, by, H, g, w, sw } = e, dead = isDead(p), n = 4 + Math.round(g * 10), gold = clamp((g - .9) / .1, 0, 1), col = tone(p, mix3([76, 160, 70], [202, 160, 50], gold));
      for (let i = 0; i < n; i++) {
        const t = n === 1 ? .5 : i / (n - 1), a = (t - .5) * .9, hgt = H * (.2 + .78 * Math.pow(g, .7)) * (.8 + .2 * fr(i * .37)), bend = a * 1.4 + (a < 0 ? -1 : 1) * w * .6;
        const pts = stemPts(bx + (t - .5) * 10, by, hgt, bend + sw * .008, 10); line(c, pts, col, Math.max(1.6, H * .013));
        if (g >= .8 && !dead && i % 2 === 0) { const tp = pts[pts.length - 1], dir = a < 0 ? -1 : 1, k = clamp((g - .8) / .2, .3, 1); c.strokeStyle = col; c.lineWidth = 1; c.beginPath(); c.moveTo(tp[0], tp[1]); c.quadraticCurveTo(tp[0] + dir * 8, tp[1] - 6, tp[0] + dir * 14 * k, tp[1] + 12 * k); c.stroke(); c.fillStyle = rgb(mix3([190, 220, 110], [234, 179, 8], gold)); for (let q = 0; q < 6; q++) { const u = q / 5; c.beginPath(); c.ellipse(tp[0] + dir * (4 + 10 * u) * k, tp[1] - 4 + 16 * u * u * k, 2.2, 1.4, .6 * dir, 0, TAU); c.fill(); } }
        if (i === Math.floor(n / 2)) e.stem = pts;
      }
    },
  };

  // ---------- 1鉢ぶんの場面 ----------
  function drawSky(c, x, y, w, h) {
    const wk = st.wNow, nk = RM ? 0 : sm((st.tod - .46) / .08) - sm((st.tod - .93) / .07);
    const top = wk === 'sun' ? [124, 196, 245] : wk === 'cloud' ? [176, 188, 202] : [132, 146, 162], bot = wk === 'sun' ? [224, 243, 255] : wk === 'cloud' ? [226, 232, 240] : [198, 208, 218];
    const g = c.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, rgb(mix3(top, [14, 24, 56], nk * .92))); g.addColorStop(1, rgb(mix3(bot, [40, 56, 96], nk * .9))); c.fillStyle = g; c.fillRect(x, y, w, h);
    if (nk < .5) { const t = RM ? .25 : st.tod / .5, sx = x + w * (.12 + .76 * t), sy = y + h * (.5 - Math.sin(Math.PI * clamp(t, 0, 1)) * .38), r = Math.max(9, Math.min(w, h) * .07); c.globalAlpha = (wk === 'sun' ? 1 : wk === 'cloud' ? .45 : .15) * (1 - nk * 2); const sg = c.createRadialGradient(sx, sy, 0, sx, sy, r * 2.4); sg.addColorStop(0, 'rgba(255,244,180,1)'); sg.addColorStop(.4, 'rgba(255,224,120,.9)'); sg.addColorStop(.45, 'rgba(255,224,120,.35)'); sg.addColorStop(1, 'rgba(255,224,120,0)'); c.fillStyle = sg; c.beginPath(); c.arc(sx, sy, r * 2.4, 0, TAU); c.fill(); c.globalAlpha = 1; }
    else { c.globalAlpha = (nk - .5) * 2; c.fillStyle = '#fef9c3'; c.beginPath(); c.arc(x + w * .78, y + h * .2, Math.max(7, Math.min(w, h) * .05), 0, TAU); c.fill(); c.fillStyle = '#fff'; for (let i = 0; i < 14; i++) { c.globalAlpha = (nk - .5) * 2 * (.4 + .6 * Math.abs(Math.sin(TT * 1.3 + i))); c.beginPath(); c.arc(x + fr(i * .618 + .1) * w, y + fr(i * .371 + .2) * h * .6, 1.1, 0, TAU); c.fill(); } c.globalAlpha = 1; }
    if (wk !== 'sun' || true) { const nc = wk === 'sun' ? 2 : 5; c.fillStyle = wk === 'rain' ? 'rgba(100,116,139,.75)' : wk === 'cloud' ? 'rgba(241,245,249,.9)' : 'rgba(255,255,255,.85)'; for (let i = 0; i < nc; i++) { const cx = x + fr(i * .37 + .08 + TT * .006 * (1 + i * .3)) * (w + 80) - 40, cy = y + h * (.1 + .13 * fr(i * .53)), r = Math.max(10, w * .06) * (1 + .4 * fr(i * .7)); c.beginPath(); c.ellipse(cx, cy, r * 1.6, r * .6, 0, 0, TAU); c.ellipse(cx - r * .7, cy + r * .15, r, r * .5, 0, 0, TAU); c.ellipse(cx + r * .8, cy + r * .12, r * 1.1, r * .5, 0, 0, TAU); c.fill(); } }
    if (wk === 'rain') { c.strokeStyle = 'rgba(219,234,254,.8)'; c.lineWidth = 1.2; c.beginPath(); for (let i = 0; i < 34; i++) { const rx = x + fr(i * .618) * w, ry = y + fr(i * .377 + TT * (RM ? 0 : 1.6)) * h; c.moveTo(rx, ry); c.lineTo(rx - 2, ry + 9); } c.stroke(); }
  }
  function drawCell(c, p, x, y, w, h, isSel, showSel, rdt) {
    const G = geom(), P = p.P, small = w < 230, m = mOf(p, G), pd = pondOf(p, G), dead = isDead(p);
    c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip();
    const floorH = Math.max(9, h * .045), floorY = y + h - floorH;
    // 背景
    if (st.place === 'in') { c.fillStyle = '#f5ead8'; c.fillRect(x, y, w, h); const wx = x + w * .5, wy = y + h * .06, ww = w * .44, wh = h * .4; c.save(); c.beginPath(); c.rect(wx, wy, ww, wh); c.clip(); drawSky(c, wx, wy, ww, wh); c.restore(); c.strokeStyle = '#fff'; c.lineWidth = 4; c.strokeRect(wx, wy, ww, wh); c.beginPath(); c.moveTo(wx + ww / 2, wy); c.lineTo(wx + ww / 2, wy + wh); c.stroke(); c.fillStyle = '#b08968'; c.fillRect(x, floorY, w, floorH); }
    else { drawSky(c, x, y, w, h); if (st.place === 'shade') { c.fillStyle = '#94a3b8'; c.fillRect(x, y, w * .13, h); c.fillStyle = '#cbd5e1'; c.fillRect(x + w * .13, y, w * .03, h); c.fillStyle = 'rgba(30,41,59,.2)'; c.beginPath(); c.moveTo(x + w * .16, y); c.lineTo(x + w, y + h * .25); c.lineTo(x + w, y + h); c.lineTo(x + w * .16, y + h); c.closePath(); c.fill(); } if (st.place === 'eave') { c.fillStyle = '#b45309'; c.beginPath(); c.moveTo(x, y); c.lineTo(x + w, y); c.lineTo(x + w, y + h * .035); c.lineTo(x, y + h * .075); c.closePath(); c.fill(); c.fillStyle = '#92400e'; c.fillRect(x, y, w * .035, h); } c.fillStyle = st.place === 'eave' ? '#d6d3d1' : '#84cc16'; c.fillRect(x, floorY, w, floorH); c.fillStyle = st.place === 'eave' ? '#a8a29e' : '#65a30d'; c.fillRect(x, floorY, w, 2); }
    // 鉢の形
    const gW = small ? 10 : 14, cx = x + (w - gW - 10) * .5, sH = G.pot.hole ? Math.max(5, h * .022) : 0;
    const pw = Math.min((w - gW - 16) * .62, h * .46) * G.pot.s, ph = pw * G.pot.hr * .82, potBot = floorY - sH, potTop = potBot - ph, bw = pw * G.pot.br, wt = Math.max(3, pw * .045);
    const rimPx = ph * (G.pot.hole ? .12 : .34), soilTop = potTop + rimPx, soilBot = potBot - wt, soilH = soilBot - soilTop;
    const halfAt = yy => lerp(pw / 2, bw / 2, (yy - potTop) / ph) - wt;
    const topLabel = y + (small ? 44 : 30), Hav = Math.max(30, soilTop - topLabel - 6), Hp = Hav * P.h;
    // 土からの蒸発（白いつぶ）
    const nE = clamp(Math.round(p.fE / 18), 0, 7);
    for (let k = 0; k < nE; k++) { const ph2 = RM ? fr(k * .31 + .2) : fr(TT * .28 * (.7 + .6 * fr(k * .618)) + k * .37), vx = cx + (fr(k * .754 + .3) - .5) * pw * .8 + Math.sin(ph2 * 6 + k) * 4, vy = soilTop - 4 - ph2 * Hav * .35; c.fillStyle = 'rgba(255,255,255,' + (.75 * (1 - ph2)) + ')'; c.beginPath(); c.arc(vx, vy, 2 + ph2 * 2.5, 0, TAU); c.fill(); }
    // 土
    const sp = () => { c.beginPath(); c.moveTo(cx - halfAt(soilTop), soilTop); c.lineTo(cx + halfAt(soilTop), soilTop); c.lineTo(cx + halfAt(soilBot), soilBot); c.lineTo(cx - halfAt(soilBot), soilBot); c.closePath(); };
    const sc = mm => mm <= 1 ? mix3([208, 172, 120], [112, 74, 42], clamp(mm, 0, 1)) : mix3([112, 74, 42], [66, 60, 70], clamp((mm - 1) / Math.max(.1, G.mSat - 1), 0, 1));
    const sg = c.createLinearGradient(0, soilTop, 0, soilBot); sg.addColorStop(0, rgb(sc(pd > 0 ? G.mSat : m - .28 * clamp(1.15 - m, 0, 1)))); sg.addColorStop(.35, rgb(sc(m))); sg.addColorStop(1, rgb(sc(m + .12)));
    sp(); c.fillStyle = sg; c.fill();
    c.save(); sp(); c.clip();
    if (p.front < 1) { const yF = soilTop + soilH * sm(p.front); c.fillStyle = 'rgba(37,99,235,' + (.3 * (1 - p.front)) + ')'; c.fillRect(cx - pw, soilTop, pw * 2, yF - soilTop); c.strokeStyle = 'rgba(147,197,253,' + (.9 * (1 - p.front)) + ')'; c.lineWidth = 2; c.beginPath(); for (let xx = cx - pw / 2; xx <= cx + pw / 2; xx += 6) { const yy = yF + Math.sin(xx * .18 + TT * 5) * 2.5; xx === cx - pw / 2 ? c.moveTo(xx, yy) : c.lineTo(xx, yy); } c.stroke(); }
    // 根
    drawRoots(c, p, cx, soilTop, soilH, halfAt, pw);
    // 水（青いつぶ）と空気（白いあわ）
    const wf = soilW(p, G) / G.sat, np = small ? 46 : 90;
    for (let k = 0; k < np; k++) { const q = p.pts[k], yy = soilTop + 4 + q.v * (soilH - 8), xx = cx + (q.u - .5) * 2 * (halfAt(yy) - 4); if (q.r < wf) { c.fillStyle = 'rgba(96,165,250,.9)'; c.beginPath(); c.arc(xx, yy, 1.5 + q.s, 0, TAU); c.fill(); } else { c.fillStyle = 'rgba(255,255,255,.22)'; c.strokeStyle = 'rgba(255,255,255,.8)'; c.lineWidth = 1; c.beginPath(); c.arc(xx, yy + (RM ? 0 : Math.sin(TT * 1.5 + k) * .8), 1.8 + q.s * 1.4, 0, TAU); c.fill(); c.stroke(); } }
    c.restore();
    // たまった水
    if (pd > 0) { const dp = Math.min(rimPx * .92, pd / G.rimV * rimPx), yw = soilTop - dp; c.fillStyle = 'rgba(59,130,246,.55)'; c.beginPath(); c.moveTo(cx - halfAt(yw), yw); c.lineTo(cx + halfAt(yw), yw); c.lineTo(cx + halfAt(soilTop), soilTop); c.lineTo(cx - halfAt(soilTop), soilTop); c.closePath(); c.fill(); c.strokeStyle = 'rgba(219,234,254,.9)'; c.lineWidth = 1.5; c.beginPath(); for (let xx = cx - halfAt(yw); xx <= cx + halfAt(yw); xx += 5) { const yy = yw + Math.sin(xx * .25 + TT * 2.5) * 1.2; xx === cx - halfAt(yw) ? c.moveTo(xx, yy) : c.lineTo(xx, yy); } c.stroke(); }
    // 鉢のかべ（切り口）
    const wc = G.pot.hole ? ['#c2410c', '#ea580c'] : ['#475569', '#64748b'], hole = G.pot.hole ? Math.max(5, bw * .1) : 0;
    c.fillStyle = wc[0];
    for (const s of [-1, 1]) { c.beginPath(); c.moveTo(cx + s * pw / 2, potTop); c.lineTo(cx + s * (pw / 2 - wt), potTop); c.lineTo(cx + s * (bw / 2 - wt), soilBot); c.lineTo(cx + s * hole / 2, soilBot); c.lineTo(cx + s * hole / 2, potBot); c.lineTo(cx + s * bw / 2, potBot); c.closePath(); c.fill(); }
    c.fillStyle = wc[1]; for (const s of [-1, 1]) c.fillRect(cx + (s > 0 ? pw / 2 - wt - 1 : -pw / 2 - 2), potTop - 2, wt + 3, Math.max(4, ph * .07));
    // 受け皿と、底から出る水
    if (G.pot.hole) { c.fillStyle = '#9a3412'; c.beginPath(); c.moveTo(cx - bw * .72, potBot); c.lineTo(cx + bw * .72, potBot); c.lineTo(cx + bw * .6, potBot + sH); c.lineTo(cx - bw * .6, potBot + sH); c.closePath(); c.fill(); if (p.sauc > .5) { const k = clamp(p.sauc / (K.SAUC_CAP * G.V), .15, 1); c.fillStyle = 'rgba(59,130,246,.85)'; c.fillRect(cx - bw * .64, potBot + sH * (1 - k) * .6, bw * 1.28, Math.max(2, sH * k * .7)); } }
    if (p.drip > 0 && G.pot.hole) { c.fillStyle = 'rgba(59,130,246,.95)'; for (let k = 0; k < 3; k++) { const ph2 = RM ? k / 3 : fr(TT * 2.2 + k / 3); c.beginPath(); c.ellipse(cx + (k - 1) * 2.5, soilBot + ph2 * (wt + sH), 1.8, 3, 0, 0, TAU); c.fill(); } if (!st.saucer) { c.fillStyle = 'rgba(59,130,246,' + (.6 * p.drip) + ')'; c.beginPath(); c.ellipse(cx + bw * .85, floorY + 2, bw * .22 * p.drip + 3, 2.5, 0, 0, TAU); c.fill(); } }
    if (p.drip > 0 && !G.pot.hole) { c.fillStyle = 'rgba(59,130,246,.9)'; for (let k = 0; k < 3; k++) { const ph2 = RM ? k / 3 : fr(TT * 1.8 + k / 3); c.beginPath(); c.ellipse(cx + pw / 2 + 3, potTop + ph2 * ph, 1.8, 3, 0, 0, TAU); c.fill(); } }
    // 植物
    const wv = p.wiltV, e = { c, p, bx: cx, by: soilTop + 1, H: Hp, g: p.g, w: wv, sw: RM || dead ? 0 : Math.sin(TT * 1.1 + p.seed) * 2, pw, stem: null, top: null };
    PAINT[P.kind](e);
    // 根からくきへ上がる水・葉からの蒸散（水色のつぶ）
    const canTop = e.stem ? e.stem[e.stem.length - 1][1] : (e.top != null ? e.top : soilTop - Hp * .6);
    if (p.fT > .3 && !dead) {
      if (e.stem) { c.fillStyle = 'rgba(37,99,235,.9)'; for (let k = 0; k < 3; k++) { const q = at(e.stem, RM ? (k + .5) / 3 : fr(TT * .45 + k / 3)); c.beginPath(); c.arc(q[0], q[1], 1.8, 0, TAU); c.fill(); } }
      const nT = clamp(Math.round(p.fT / 30) + 2, 2, small ? 9 : 14), span = Math.max(pw * .5, Hp * .5), y0 = lerp(soilTop, canTop, .6);
      for (let k = 0; k < nT; k++) { const ph2 = RM ? fr(k * .29 + .15) : fr(TT * .3 * (.7 + .6 * fr(k * .618)) + k * .41), vx = cx + (fr(k * .754 + .1) - .5) * span * 1.6 + Math.sin(ph2 * 6 + k) * 5, vy = y0 - fr(k * .33) * (y0 - canTop) - ph2 * Math.max(26, Hav * .3); c.fillStyle = 'rgba(125,211,252,' + (.85 * (1 - ph2)) + ')'; c.beginPath(); c.arc(vx, vy, 1.6 + ph2 * 2.6, 0, TAU); c.fill(); }
    }
    // じょうろ
    if (p.pour > 0) {
      const k = sm(Math.min(1, p.pour * 3)) * sm(Math.min(1, (1.05 - p.pour) * 6) + .3), jx = cx - pw * .62, jy = soilTop - Math.max(34, Hav * .42), js = Math.max(.7, Math.min(1.2, pw / 110));
      c.save(); c.globalAlpha = k; c.translate(jx, jy); c.rotate(.32); c.scale(js, js);
      c.fillStyle = '#0ea5e9'; c.beginPath(); c.roundRect ? c.roundRect(-16, -12, 30, 24, 5) : c.rect(-16, -12, 30, 24); c.fill();
      c.strokeStyle = '#0284c7'; c.lineWidth = 3.5; c.beginPath(); c.arc(-18, 0, 9, Math.PI * .5, Math.PI * 1.5); c.stroke();
      c.strokeStyle = '#0ea5e9'; c.lineWidth = 5; c.beginPath(); c.moveTo(12, 4); c.lineTo(32, -8); c.stroke(); c.fillStyle = '#0284c7'; c.beginPath(); c.ellipse(34, -9, 4, 7, .5, 0, TAU); c.fill();
      c.restore();
      const sx = jx + 34 * js, sy = jy + 4 * js; c.fillStyle = 'rgba(59,130,246,' + (.9 * k) + ')';
      for (let i = 0; i < 12; i++) { const t = RM ? i / 12 : fr(TT * 2.6 + i / 12), px = lerp(sx, cx + (fr(i * .37) - .5) * pw * .3, t), py = sy + (soilTop - sy) * t * t - Math.sin(t * Math.PI) * 4; c.beginPath(); c.ellipse(px, py, 1.7, 3.2, -.3, 0, TAU); c.fill(); }
    }
    // しめり具合のメーター
    const gx = x + w - gW - 5, gy1 = floorY - 2, gy0 = Math.max(topLabel + 4, potTop - Hav * .2), gh = gy1 - gy0, gMax = Math.max(1.4, G.mSat), yM = v => gy1 - clamp(v / gMax, 0, 1) * gh;
    c.fillStyle = 'rgba(255,255,255,.88)'; c.fillRect(gx - 2, gy0 - 2, gW + 4, gh + 4);
    c.fillStyle = '#fdba74'; c.fillRect(gx, yM(P.mLo), gW, gy1 - yM(P.mLo));
    const hi = P.aer ? gMax : Math.min(gMax, P.mHi); c.fillStyle = '#4ade80'; c.fillRect(gx, yM(hi), gW, yM(P.mLo) - yM(hi));
    if (!P.aer) { c.fillStyle = '#818cf8'; c.fillRect(gx, gy0, gW, yM(hi) - gy0); }
    const my = pd > 0 ? gy0 : yM(Math.max(0, m)); c.fillStyle = '#0f172a'; c.beginPath(); c.moveTo(gx - 7, my - 5); c.lineTo(gx + 1, my); c.lineTo(gx - 7, my + 5); c.closePath(); c.fill(); c.fillRect(gx, my - 1, gW, 2);
    // ラベル
    const lab = stLabel(p), k2 = stateOf(p), bgc = k2.indexOf('dead') === 0 ? 'rgba(71,85,105,.92)' : k2 === 'wilt' ? 'rgba(217,119,6,.95)' : (k2 === 'rot' || k2 === 'wet') ? 'rgba(79,70,229,.95)' : 'rgba(22,163,74,.95)';
    pill(c, x, x + w, P.e + ' ' + P.n.replace(/（.*/, ''), x + 5, y + 13, 'l', '#fff', small ? 10.5 : 12);
    pill(c, x, x + w, lab[0] + ' ' + lab[1], small ? x + 5 : x + w - 5, small ? y + 33 : y + 13, small ? 'l' : 'r', '#fff', small ? 10 : 11.5, bgc);
    if (pd > 0) pill(c, x, x + w - gW - 8, '水の深さ 約' + (pd / G.A).toFixed(1) + 'cm', cx, soilTop - Math.min(rimPx * .92, pd / G.rimV * rimPx) - 10, 'c', '#fff', 10, 'rgba(37,99,235,.9)');
    if (P.dorm.indexOf(st.season) >= 0 && !dead) pill(c, x, x + w - gW - 8, '💤 休む季節', cx, floorY - 9, 'c', '#fff', 10, 'rgba(100,116,139,.9)');
    if (showSel && isSel) { c.strokeStyle = '#16a34a'; c.lineWidth = 4; c.strokeRect(x + 2, y + 2, w - 4, h - 4); }
    c.restore();
    if (showSel) { c.strokeStyle = 'rgba(255,255,255,.9)'; c.lineWidth = 1; c.strokeRect(x + .5, y + .5, w - 1, h - 1); }
    // 実時間で進むアニメ
    p.pour = Math.max(0, p.pour - rdt / 1.7); p.drip = Math.max(0, p.drip - rdt / 2.2); p.front = Math.min(1, p.front + rdt / 1.8);
    const tgt = dead ? 1 : Math.max(1 - p.store, p.rot > .5 ? (p.rot - .5) * 1.6 : 0); p.wiltV = RM ? tgt : p.wiltV + (tgt - p.wiltV) * Math.min(1, rdt * 3);
    if (RM) { p.pour = 0; p.front = 1; }
  }
  function drawRoots(c, p, cx, soilTop, soilH, halfAt, pw) {
    const P = p.P, kd = P.kind, shallow = kd === 'cactus' || kd === 'rosette', fib = kd === 'rice' || kd === 'pothos' || kd === 'tulip';
    const n = shallow ? 6 : fib ? 9 : 7, depth = (shallow ? .5 : .92) * (.25 + .75 * Math.pow(p.g, .6)), spread = shallow ? 1.15 : fib ? .85 : .8;
    const col = rgb(mix3([245, 236, 214], [50, 36, 28], p.rot * 1.2)), r = rng(p.seed);
    if (kd === 'tulip') { c.fillStyle = rgb(mix3([200, 150, 90], [70, 50, 35], p.rot)); c.beginPath(); c.moveTo(cx, soilTop + 2); c.bezierCurveTo(cx + 13, soilTop + 8, cx + 12, soilTop + 26, cx, soilTop + 26); c.bezierCurveTo(cx - 12, soilTop + 26, cx - 13, soilTop + 8, cx, soilTop + 2); c.fill(); }
    const y0 = soilTop + (kd === 'tulip' ? 25 : 2);
    c.strokeStyle = col; c.lineCap = 'round';
    for (let i = 0; i < n; i++) {
      const t = n === 1 ? .5 : i / (n - 1), a = (t - .5) * 2, len = soilH * depth * (.7 + .3 * r()), ex = cx + a * spread * Math.min(halfAt(soilTop + len) - 4, pw * .45), ey = Math.min(soilTop + soilH - 3, y0 + len * (1 - Math.abs(a) * (shallow ? .55 : .25))), mx = cx + a * spread * pw * .12, my = lerp(y0, ey, .55);
      c.lineWidth = fib ? 1.3 : 1.8; c.beginPath(); c.moveTo(cx, y0); c.quadraticCurveTo(mx, my, ex, ey); c.stroke();
      c.lineWidth = 1; for (const u of [.45, .75]) { const bxp = lerp(lerp(cx, mx, u), lerp(mx, ex, u), u), byp = lerp(lerp(y0, my, u), lerp(my, ey, u), u), d = (r() - .5) * 2; c.beginPath(); c.moveTo(bxp, byp); c.lineTo(clamp(bxp + d * pw * .1, cx - halfAt(byp) + 3, cx + halfAt(byp) - 3), Math.min(soilTop + soilH - 2, byp + len * .18)); c.stroke(); }
      if (p.fT > .3 && !RM && !isDead(p)) { const u = 1 - fr(TT * .5 + i * .37), bxp = lerp(lerp(cx, mx, u), lerp(mx, ex, u), u), byp = lerp(lerp(y0, my, u), lerp(my, ey, u), u); c.fillStyle = 'rgba(37,99,235,.95)'; c.beginPath(); c.arc(bxp, byp, 1.9, 0, TAU); c.fill(); }
      if (p.rot > .3) { c.fillStyle = 'rgba(30,20,15,' + clamp(p.rot, 0, .9) + ')'; c.beginPath(); c.arc(ex, ey, 2.4, 0, TAU); c.fill(); }
    }
  }
  function layout(W, Hh) { const n = st.pots.length, cols = (W < 520 && n > 2) ? 2 : n, rows = Math.ceil(n / cols); return { n, cols, rows, cw: W / cols, ch: Hh / rows }; }
  function drawMain(rdt) {
    const cv = $('mzCv'), n = st.pots.length; cv.className = 'mz-cv' + (st.mode === 'cmp' ? ' mz-cmp' : '') + (st.mode === 'cmp' && n > 2 ? ' mz-g4' : '');
    const [W, Hh, c] = fit(cv), L = layout(W, Hh);
    c.clearRect(0, 0, W, Hh);
    st.pots.forEach((p, i) => drawCell(c, p, (i % L.cols) * L.cw, Math.floor(i / L.cols) * L.ch, L.cw, L.ch, i === st.sel, st.mode === 'cmp', rdt));
    const hr = Math.floor((st.tod * 24 + 6) % 24);
    pill(c, 0, W, (st.day + 1) + '日目 ' + (RM ? '' : (hr < 10 ? '朝' : hr < 16 ? '昼' : hr < 18 ? '夕方' : '夜') + ' ') + WEATHER[st.wNow].e + WEATHER[st.wNow].n, W / 2, Hh - 13, 'c', '#fff', W < 520 ? 11 : 12.5, 'rgba(15,23,42,.8)');
  }

  // ---------- ⑤ 水の通り道 ----------
  const lr = { mode: 'day' };
  const LNOTE = { day: 'ふつうの植物（昼）：気孔を開いて、二酸化炭素を取り入れます。そのとき、根からすい上げた水も、水蒸気になって出ていきます（蒸散）。',
    camd: 'サボテン（昼）：気孔を閉じて、水が出ていくのをふせぎます。体の中にためた水で、暑い昼をすごします。',
    camn: 'サボテン（夜）：すずしい夜に気孔を開いて、二酸化炭素を取り入れ、ためておきます（CAM型光合成）。出ていく水は少しですみます。',
    rice: 'イネ：くきや根の中に空気の通り道（通気組織）があり、地上の部分から根の先まで酸素がとどきます。だから、水の中でも根が息をできます。' };
  function drawLearn() {
    const cv = $('mzLearn'), [W, Hh, c] = fit(cv), small = W < 520, md = lr.mode, night = md === 'camn', cam = md === 'camd' || md === 'camn', rice = md === 'rice', open = md === 'day' || md === 'camn';
    const t = RM ? .35 : TT, g = c.createLinearGradient(0, 0, 0, Hh); g.addColorStop(0, night ? '#0f1c44' : '#bfe3fb'); g.addColorStop(1, night ? '#27386b' : '#eef8ff'); c.fillStyle = g; c.fillRect(0, 0, W, Hh);
    if (night) { c.fillStyle = '#fef9c3'; c.beginPath(); c.arc(W * .1, Hh * .14, 10, 0, TAU); c.fill(); } else { c.fillStyle = 'rgba(255,224,120,.95)'; c.beginPath(); c.arc(W * .1, Hh * .14, 13, 0, TAU); c.fill(); }
    const lw = small ? W : W * .5, lcx = small ? W * .5 : W * .26, lh = small ? Hh * .52 : Hh, gy = lh * .68, mx = small ? W * .5 : W * .74, my = small ? Hh * .77 : Hh * .47, mr = small ? Math.min(W * .36, Hh * .2) : Math.min(W * .19, Hh * .36);
    // 地面（イネは水）
    c.fillStyle = '#8b5e34'; c.fillRect(0, gy, lw, lh - gy); if (small) { c.fillStyle = night ? '#27386b' : '#eef8ff'; c.fillRect(0, lh, W, Hh - lh); }
    if (rice) { c.fillStyle = 'rgba(59,130,246,.55)'; c.fillRect(0, gy - lh * .08, lw, lh * .08); c.fillStyle = '#5b4636'; c.fillRect(0, gy, lw, lh - gy); }
    const dot = (x, y, col, r) => { c.fillStyle = col; c.beginPath(); c.arc(x, y, r || 2.4, 0, TAU); c.fill(); };
    const roots = [[-.9, .8], [-.45, 1], [0, 1.05], [.45, 1], [.9, .8]], rl = (lh - gy) * .8;
    c.strokeStyle = '#f5ecd6'; c.lineWidth = 2.2; roots.forEach(r2 => { c.beginPath(); c.moveTo(lcx, gy); c.quadraticCurveTo(lcx + r2[0] * lw * .06, gy + rl * .5, lcx + r2[0] * lw * .16, gy + rl * r2[1]); c.stroke(); });
    const topY = lh * .16;
    if (cam) { const bw = lw * .2, bh = gy - topY - lh * .08; c.fillStyle = '#4a9660'; c.beginPath(); c.moveTo(lcx - bw * .42, gy); c.bezierCurveTo(lcx - bw * .62, gy - bh * .35, lcx - bw * .5, gy - bh, lcx, gy - bh); c.bezierCurveTo(lcx + bw * .5, gy - bh, lcx + bw * .62, gy - bh * .35, lcx + bw * .42, gy); c.fill(); c.fillStyle = 'rgba(96,165,250,.55)'; c.beginPath(); c.ellipse(lcx, gy - bh * .45, bw * .28, bh * .36, 0, 0, TAU); c.fill(); pill(c, 0, lw, '体の中にためた水', lcx, gy - bh * .45, 'c', '#fff', small ? 10 : 11, 'rgba(37,99,235,.85)'); }
    else if (rice) { c.strokeStyle = '#4c9f46'; c.lineWidth = 7; for (const a of [-.25, 0, .25]) { c.beginPath(); c.moveTo(lcx + a * 20, gy); c.quadraticCurveTo(lcx + a * 30, lh * .4, lcx + a * lw * .5, topY); c.stroke(); } c.strokeStyle = '#eafbe7'; c.lineWidth = 2.2; for (const a of [-.25, 0, .25]) { c.beginPath(); c.moveTo(lcx + a * 20, gy); c.quadraticCurveTo(lcx + a * 30, lh * .4, lcx + a * lw * .5, topY); c.stroke(); } }
    else { c.strokeStyle = '#3f8f45'; c.lineWidth = 5; c.beginPath(); c.moveTo(lcx, gy); c.lineTo(lcx, topY + 8); c.stroke(); [[1, .3], [-1, .45], [1, .62], [-1, .78]].forEach(d => { const yy = lerp(gy, topY, d[1]); leaf(c, lcx, yy, d[0] > 0 ? -.35 : Math.PI + .35, lw * .15, lw * .055, '#43a047', 'oval', 'rgba(255,255,255,.3)'); }); }
    // 水（青）・酸素（黄緑）のつぶ
    if (rice) { for (let k = 0; k < 9; k++) { const u = fr(t * .22 + k / 9), a = [-.25, 0, .25][k % 3]; let x, y; if (u < .6) { const s = 1 - u / .6; x = lcx + a * 20 + (a * lw * .5 - a * 20) * s * s; y = lerp(gy, topY, s); } else { const s = (u - .6) / .4, r2 = roots[k % 5]; x = lcx + r2[0] * lw * .16 * s; y = gy + rl * r2[1] * s; } dot(x, y, '#d9f99d', 2.6); } pill(c, 0, lw, '酸素', lcx + lw * .18, lh * .34, 'l', '#365314', small ? 10 : 11, 'rgba(217,249,157,.95)'); }
    else { const sp = md === 'day' ? .3 : md === 'camn' ? .12 : .03; for (let k = 0; k < 8; k++) { const u = fr(t * sp + k / 8); let x, y; if (u < .4) { const s = u / .4, r2 = roots[k % 5]; x = lcx + r2[0] * lw * .16 * (1 - s); y = gy + rl * r2[1] * (1 - s); } else { x = lcx + Math.sin(k) * 2; y = lerp(gy, topY + 12, (u - .4) / .6); } dot(x, y, '#2563eb', 2.5); }
      if (open) for (let k = 0; k < (md === 'day' ? 8 : 3); k++) { const u = fr(t * .25 + k * .29); dot(lcx + (fr(k * .61) - .5) * lw * .3 + Math.sin(u * 6 + k) * 5, lerp(gy - lh * .2, topY, fr(k * .4)) - u * lh * .12, 'rgba(125,211,252,' + (1 - u) + ')', 2 + u * 3); } }
    // 虫めがね
    c.strokeStyle = 'rgba(15,23,42,.35)'; c.setLineDash([4, 4]); c.lineWidth = 1.2; c.beginPath(); c.moveTo(lcx + lw * .08, small ? gy - lh * .2 : lh * .4); c.lineTo(mx - mr * (small ? 0 : .8), my - mr * (small ? 1 : .3)); c.stroke(); c.setLineDash([]);
    c.save(); c.beginPath(); c.arc(mx, my, mr, 0, TAU); c.fillStyle = rice ? '#dcfce7' : cam ? '#b7dfc0' : '#c8ecc4'; c.fill(); c.lineWidth = 4; c.strokeStyle = '#0f172a'; c.stroke(); c.clip();
    if (rice) { c.fillStyle = '#7cc470'; c.beginPath(); c.arc(mx, my, mr * .82, 0, TAU); c.fill(); c.fillStyle = '#f0fdf4'; for (let k = 0; k < 8; k++) { const a = k * TAU / 8; c.beginPath(); c.ellipse(mx + Math.cos(a) * mr * .5, my + Math.sin(a) * mr * .5, mr * .2, mr * .12, a, 0, TAU); c.fill(); } c.fillStyle = '#4c9f46'; c.beginPath(); c.arc(mx, my, mr * .16, 0, TAU); c.fill(); for (let k = 0; k < 8; k++) { const a = k * TAU / 8, pu = .5 + .5 * Math.sin(t * 3 + k); dot(mx + Math.cos(a) * mr * .5, my + Math.sin(a) * mr * .5, 'rgba(132,204,22,' + (.5 + .5 * pu) + ')', 3); } }
    else { const gap = open ? mr * .16 : mr * .015; c.fillStyle = cam ? '#3d8a55' : '#4caf50'; c.strokeStyle = '#14532d'; c.lineWidth = 2; for (const s of [-1, 1]) { c.beginPath(); c.ellipse(mx + s * (gap + mr * .2), my, mr * .2, mr * .52, 0, 0, TAU); c.fill(); c.stroke(); } c.fillStyle = '#0f172a'; c.beginPath(); c.ellipse(mx, my, Math.max(1, gap), mr * .4, 0, 0, TAU); c.fill();
      if (open) { for (let k = 0; k < (md === 'day' ? 6 : 2); k++) { const u = fr(t * .5 + k / 6); dot(mx - gap * .3 + Math.sin(k * 2) * gap * .4, my + mr * .2 - u * mr * 1.1, 'rgba(59,130,246,' + (1 - u * .6) + ')', 3); } for (let k = 0; k < 4; k++) { const u = fr(t * .4 + k / 4); dot(mx + gap * .3 + Math.cos(k * 2) * gap * .3, my - mr * .9 + u * mr * 1.1, 'rgba(100,116,139,' + (1 - u * .4) + ')', 3); } } }
    c.restore();
    pill(c, 0, W, rice ? '🔍 くき・根の切り口：空気の通り道' : '🔍 気孔：' + (open ? '開いている' : '閉じている'), mx, my - mr - 13, 'c', '#fff', small ? 10.5 : 12);
    if (!rice && open) { pill(c, 0, W, '水蒸気が出る', mx - mr * .35, my + mr + 12, 'r', '#fff', small ? 9.5 : 11, 'rgba(37,99,235,.9)'); pill(c, 0, W, '二酸化炭素が入る', mx - mr * .25, my + mr + 12, 'l', '#fff', small ? 9.5 : 11, 'rgba(71,85,105,.9)'); }
  }

  // ---------- 画面の文字 ----------
  const mWord = (p, G) => { const m = mOf(p, G); return pondOf(p, G) > 0 ? '水がたまっている' : m > 1.1 ? 'びしょびしょ' : m >= .8 ? 'たっぷりしめっている' : m >= K.SURF ? 'しめっている' : m >= K.DEEP ? '表面がかわいた' : '中までカラカラ'; };
  const ml = v => Math.round(v).toLocaleString('ja-JP') + 'mL';
  function noteOf(p) {
    const G = geom(), P = p.P, k = stateOf(p), m = mOf(p, G), dorm = P.dorm.indexOf(st.season) >= 0;
    if (k === 'dead-dry') return '水が足りなくて、かれてしまいました。「↩ はじめから」で、水やりを変えてもう一度ためしましょう。';
    if (k === 'dead-rot') return '土がずっとぬれたままで、根が息をできなくなり、くさってしまいました（根ぐされ）。「↩ はじめから」で、水やりをへらしてためしましょう。';
    if (k === 'rot') return '根が弱ってきました（根ぐされぎみ）。土がしめりすぎです。土がかわくまで、水やりを休みましょう。';
    if (k === 'wilt') return P.cam ? '体にためた水を使って、しぼんできました。そろそろ水をやりましょう。' : 'しおれています。水が足りません。すぐに水をやると、元気にもどります。';
    if (k === 'wet') return P.n + 'には、土がしめりすぎです。このままだと根が弱ります。水やりをひかえましょう。';
    if (dorm) return 'いまの季節、' + P.n + 'は休んでいて、水をあまりすいません。水はひかえめに。';
    if (P.aer) return pondOf(p, G) > 0 ? 'イネは水の中がとくい。水をためておくと、よく育ちます。' : m < P.mLo ? 'イネには水が足りません。あなのないバケツで「水をためておく」をためしましょう。' : 'イネは、もっと水があるほうが元気です。';
    if (m < K.DEEP) return P.cam ? '土が中までかわきました。' + P.n + 'の水やりの合図です。たっぷりやりましょう。' : '土が中までカラカラです。早く水をやりましょう。';
    if (m < K.SURF) return P.mHi <= .76 ? '土の表面がかわきました。でも' + P.n + 'は、まだだいじょうぶ。' + (P.id === 'saboten' ? '中までかわくのを待ちます。' : '') : '土の表面がかわきました。水やりの合図です。底から出るまで、たっぷりやりましょう。';
    return (k === 'bloom' || k === 'fruit' ? stLabel(p)[1] + '！ ' : '土はしめっています。') + 'めやす：' + P.tip;
  }
  function chips(id, label, items, cur, multi) { $(id).innerHTML = (label ? `<span class="mz-lab">${label}</span>` : '') + items.map(it => `<button type="button" data-v="${it[0]}" class="${(multi ? cur.indexOf(it[0]) >= 0 : cur === it[0]) ? 'on' : ''}" aria-pressed="${(multi ? cur.indexOf(it[0]) >= 0 : cur === it[0])}">${it[1]}</button>`).join(''); }
  function renderChips() {
    chips('mzPlants', st.mode === 'one' ? '植物' : '植物（2〜4つ）', PL.map(p => [p.id, p.e + ' ' + p.n]), st.mode === 'one' ? st.plant : st.cmp, st.mode !== 'one');
    chips('mzRule', '水やり', RULES, st.rule);
    chips('mzSeason', '季節', Object.keys(SEASON).map(k => [k, SEASON[k].n]), st.season);
    chips('mzWeather', '天気', [['auto', 'おまかせ（日がわり）']].concat(WK.map(k => [k, WEATHER[k].e + ' ' + WEATHER[k].n])), st.weather);
    chips('mzPlace', '置き場所', Object.keys(PLACE).map(k => [k, PLACE[k].n]), st.place);
    chips('mzPot', '鉢', CFG.pots.map(p => [p.id, p.n]), st.pot);
    chips('mzSoil', '土', CFG.soils.map(s => [s.id, s.n]), st.soil);
    [...$('mzMode').querySelectorAll('button')].forEach(b => b.classList.toggle('on', b.dataset.v === st.mode));
    [...$('mzSaucer').querySelectorAll('button')].forEach(b => b.classList.toggle('on', (b.dataset.v === '1') === st.saucer));
    [...$('mzSpeed').querySelectorAll('button')].forEach(b => b.classList.toggle('on', +b.dataset.v === st.speed));
    [...$('mzLearnMode').querySelectorAll('button')].forEach(b => b.classList.toggle('on', b.dataset.v === lr.mode));
    $('mzLearnNote').textContent = LNOTE[lr.mode];
    $('mzCmpWrap').style.display = st.mode === 'cmp' ? '' : 'none';
    $('mzAmtV').textContent = ml(st.amt);
  }
  const BCOL = { init: '#a8a29e', can: '#0ea5e9', rain: '#6366f1', soil: '#92400e', pond: '#3b82f6', saucer: '#06b6d4', out: '#64748b', evap: '#e2e8f0', transp: '#34d399' };
  function renderDom() {
    const p = main(), G = geom(), m = mOf(p, G), B = budget(p), k = stateOf(p), lab = stLabel(p, k);
    const key = [st.day, Math.round(st.tod * 24), st.sel, st.wNow, st.season, st.place, st.rule, st.saucer, Math.round(p.W), Math.round(p.sauc), k, health(p), Math.round(p.g * 100), st.play, p.nW, st.pots.map(q => stateOf(q) + health(q) + Math.round(q.W / 5)).join(',')].join('|');
    if (key === domKey) return; domKey = key;
    $('sD').textContent = (st.day + 1) + '日目'; $('sDs').textContent = WEATHER[st.wNow].e + ' ' + WEATHER[st.wNow].n + '・' + SEASON[st.season].n + '・' + PLACE[st.place].n;
    $('sM').textContent = mWord(p, G); $('sMs').textContent = '土の水 ' + ml(soilW(p, G)) + '（すきまの' + Math.round(soilW(p, G) / G.sat * 100) + '%）';
    $('sS').textContent = lab[0] + ' ' + lab[1]; $('sSs').textContent = '元気 ' + health(p) + '／100・育ち ' + Math.round(p.g * 100) + '%';
    const air = Math.round((1 - soilW(p, G) / G.sat) * 100); $('sA').textContent = air + '%'; $('sAs').textContent = air < 12 ? '少ない。根が息をしにくい' : air < 48 ? '根が息をしやすい' : '多い（土はかわいている）';
    $('mzNote').textContent = (st.mode === 'cmp' ? p.P.n + '：' : '') + noteOf(p);
    $('mzPlay').textContent = st.play ? '⏸ 止める' : '▶ 日にちを進める';
    // 収支
    const seg = (arr) => arr.filter(a => a[1] > .5).map(a => `<i style="flex:${a[1].toFixed(1)} 1 0;background:${BCOL[a[0]]}" title="${a[2]} ${ml(a[1])}"></i>`).join('');
    const leg = (arr) => arr.map(a => `<span><i style="background:${BCOL[a[0]]}"></i>${a[2]} <b>${ml(a[1])}</b></span>`).join('');
    const A1 = [['init', B.init, 'はじめに土にあった水'], ['can', B.can, 'じょうろ'], ['rain', B.rain, '雨']], A2 = [['soil', B.soil, '土に残っている'], ['pond', B.pond, '土の上にたまっている'], ['saucer', B.saucer, '受け皿'], ['out', B.out, '底から流れ出た・あふれた'], ['evap', B.evap, '土から蒸発'], ['transp', B.transp, '葉から蒸散']];
    $('mzBud').innerHTML = `<div class="mz-barl">入った水　合計 ${ml(B.inSum)}</div><div class="mz-bar">${seg(A1)}</div><div class="mz-leg">${leg(A1)}</div>`
      + `<div class="mz-barl">行き先　合計 ${ml(B.outSum)}</div><div class="mz-bar">${seg(A2)}</div><div class="mz-leg">${leg(A2.filter(a => a[1] > .5 || a[0] === 'soil' || a[0] === 'out' || a[0] === 'evap' || a[0] === 'transp'))}</div>`
      + `<p class="mz-hint" style="margin-bottom:0">${st.mode === 'cmp' ? p.P.n + 'の鉢。' : ''}入った水の合計と、行き先の合計は、いつも同じになります（水は消えたり増えたりしません）。</p>`;
    // くらべる表
    if (st.mode === 'cmp') $('mzCmp').innerHTML = '<table><thead><tr><th>植物</th><th>ようす</th><th>元気</th><th>育ち</th><th>土のしめり具合</th><th>水やり</th><th>葉から出た水</th></tr></thead><tbody>'
      + st.pots.map((q, i) => { const l = stLabel(q); return `<tr${i === st.sel ? ' style="background:#f0fdf4"' : ''}><td><b>${q.P.e} ${q.P.n}</b></td><td>${l[0]} ${l[1]}</td><td>${health(q)}</td><td>${Math.round(q.g * 100)}%</td><td>${mWord(q, G)}</td><td>${q.nW}回・${ml(q.led.can)}</td><td>${ml(q.led.tr)}</td></tr>`; }).join('') + '</tbody></table>';
    const days = st.day + 1;
    $('mzEnd').innerHTML = '<b>🌱 まとめ</b>　' + p.P.n + 'を' + days + '日育てて、いまは「<b>' + lab[1] + '</b>」（元気 ' + health(p) + '）。水やりは' + p.nW + '回・合計' + ml(p.led.can) + '。'
      + 'この植物のめやす：' + p.P.tip + '　植物によって、ちょうどいい水やりはちがいます。「ならべてくらべる」で、サボテンとイネに同じ水やりをしてみましょう。';
    renderCal();
  }
  function renderCal() {
    const p = main(), key = [st.sel, p.id, p.log.length, p.today.ml, st.day].join('|') + stateOf(p); if (key === calKey) return; calKey = key;
    const logs = p.log.slice(-42), cls = k => k.indexOf('dead') === 0 ? 's-dead' : k === 'wilt' ? 's-wilt' : (k === 'rot' || k === 'wet') ? 's-wet' : (k === 'bloom' || k === 'fruit') ? 's-bloom' : 's-ok';
    $('mzCal').innerHTML = logs.map(d => { const now = d === p.today, k = now ? stateOf(p) : d.st; return `<div class="${cls(k)}${now ? ' s-now' : ''}" title="${d.d}日目 ${WEATHER[d.w].n}${d.ml > 0 ? ' 水やり' + Math.round(d.ml) + 'mL' : ''}"><b>${d.d}日</b><em>${WEATHER[d.w].e}</em><small>${d.ml > 0 ? '💧' + Math.round(d.ml) : '&nbsp;'}</small></div>`; }).join('');
    const nd = p.log.filter(d => d.ml > 0).length;
    $('mzCalSum').textContent = (st.mode === 'cmp' ? p.P.n + '：' : '') + p.log.length + '日のうち、水やりをした日は' + nd + '日（合計' + ml(p.led.can) + '）。' + (nd > 1 ? '平均すると、' + (p.log.length / nd).toFixed(1) + '日に1回です。' : '') + '💧の数字は、その日にやった水（mL）。色は植物のようす（緑＝元気、ピンク＝花や実、黄＝しおれ、青＝しめりすぎ、灰＝かれた）。' + (p.log.length > 42 ? '新しい42日ぶんを出しています。' : '');
  }

  // ---------- ループ ----------
  const vis = {};
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => es.forEach(e => { vis[e.target.id] = e.isIntersecting; }), { rootMargin: '120px' }); ['mzCv', 'mzLearn'].forEach(id => io.observe($(id))); }
  const seen = id => vis[id] !== false;
  const SPD = { 1: 5, 2: 1.6, 3: .45 };   // 1日にかける秒数
  let lastT = 0, rmAcc = 0, learnDirty = true;
  function drawAll(rdt, force) {
    if (force || seen('mzCv')) drawMain(rdt);
    renderDom();
    if ((force || seen('mzLearn')) && (!RM || learnDirty || force)) { drawLearn(); learnDirty = false; }
  }
  function loop(ts) {
    const dt = Math.min(.05, lastT ? (ts - lastT) / 1000 : .016); lastT = ts;
    if (!RM) TT += dt;
    if (st.play) {
      if (RM) { rmAcc += dt; if (rmAcc >= .8) { rmAcc = 0; advance(1); } }
      else advance(dt / SPD[st.speed]);
      if (st.pots.every(isDead)) st.play = false;
    }
    if (!RM || dirty) { drawAll(dt); dirty = false; } else renderDom();
    requestAnimationFrame(loop);
  }

  // ---------- 操作 ----------
  const pick = (id, fn) => $(id).addEventListener('click', e => { const b = e.target.closest('button'); if (b) { fn(b.dataset.v); renderChips(); dirty = true; domKey = ''; } });
  pick('mzMode', v => { st.mode = v; st.sel = 0; reset(); });
  pick('mzPlants', v => {
    if (st.mode === 'one') { st.plant = v; reset(); return; }
    const i = st.cmp.indexOf(v); if (i >= 0) { if (st.cmp.length > 2) st.cmp.splice(i, 1); } else { if (st.cmp.length >= 4) st.cmp.shift(); st.cmp.push(v); }
    st.cmp = PL.map(p => p.id).filter(id => st.cmp.indexOf(id) >= 0); st.sel = 0; reset();
  });
  pick('mzRule', v => { st.rule = v; if (st.tod < .08) st.pots.forEach(autoWater); });
  pick('mzSeason', v => { st.season = v; });
  pick('mzWeather', v => { st.weather = v; if (v !== 'auto') st.wNow = v; });
  pick('mzPlace', v => { st.place = v; });
  pick('mzPot', v => { st.pot = v; reset(); });
  pick('mzSoil', v => { st.soil = v; reset(); });
  pick('mzSaucer', v => { st.saucer = v === '1'; if (!st.saucer) st.pots.forEach(p => { p.led.out += p.sauc; p.sauc = 0; }); });
  pick('mzSpeed', v => { st.speed = +v; });
  pick('mzLearnMode', v => { lr.mode = v; learnDirty = true; });
  $('mzAmt').addEventListener('input', e => { st.amt = +e.target.value; $('mzAmtV').textContent = ml(st.amt); });
  $('mzWater').addEventListener('click', () => { st.pots.forEach(p => { if (!isDead(p)) addWater(p, st.amt, 'can'); }); domKey = ''; });
  $('mzTap').addEventListener('click', () => { st.pots.forEach(p => { if (!isDead(p)) addWater(p, tapAmt(p), 'can'); }); domKey = ''; });
  $('mzPlay').addEventListener('click', () => { st.play = !st.play; domKey = ''; });
  $('mzD1').addEventListener('click', () => { st.play = false; advance(1); });
  $('mzD7').addEventListener('click', () => { st.play = false; advance(7); });
  $('mzRe').addEventListener('click', () => { reset(); });
  $('mzRec').addEventListener('click', () => { const P = main().P; st.pot = P.rec.pot; st.soil = P.rec.soil; st.rule = (P.id === 'taniku' && P.dorm.indexOf(st.season) >= 0) ? 'deep' : P.rec.rule; st.saucer = false; st.place = P.rec.place || 'sun'; reset(); renderChips(); });
  $('mzCv').addEventListener('click', e => { if (st.mode !== 'cmp') return; const r = $('mzCv').getBoundingClientRect(), L = layout(r.width, r.height), i = Math.floor((e.clientY - r.top) / L.ch) * L.cols + Math.floor((e.clientX - r.left) / L.cw); if (i >= 0 && i < st.pots.length) { st.sel = i; domKey = calKey = ''; dirty = true; } });
  window.addEventListener('resize', () => { dirty = true; learnDirty = true; });

  // ---------- シェア ----------
  function shareText() { const p = main(), l = stLabel(p); return `🌱 ${p.P.n}を${st.day + 1}日育てて「${l[1]}」。水やりは${p.nW}回・合計${ml(p.led.can)}でした。植物によって、ちょうどいい水やりはちがう！ 鉢の中をのぞきながら育てられるシミュレーター。`; }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- はじめる ----------
  reset(); renderChips(); drawAll(.016, true);
  requestAnimationFrame(loop);
  const snap = p => { const G = geom(), B = budget(p); return { plant: p.id, moisture: Math.round(soilW(p, G) / G.sat * 1000) / 10, m: +mOf(p, G).toFixed(3), health: health(p), state: stateOf(p), label: stLabel(p)[1], growth: +p.g.toFixed(3), store: +p.store.toFixed(3), rot: +p.rot.toFixed(3), dmg: +p.dmg.toFixed(3), air: Math.round((1 - soilW(p, G) / G.sat) * 1000) / 10, pondCm: +(pondOf(p, G) / G.A).toFixed(2), waterings: p.nW, budget: Object.fromEntries(Object.entries(B).map(([k, v]) => [k, +v.toFixed(3)])) }; };
  window.__t = {
    CFG, tapAmt: () => tapAmt(main()),
    // set({plant, plants:[…], mode, pot, soil, place, season, weather, rule, amount, saucer, seed})：plant/plants/mode/pot/soil/seed を変えると1日目からやり直し
    set(o) {
      o = o || {}; let re = false;
      if (o.plants && o.plants.length) { st.cmp = o.plants.filter(id => PLI[id]).slice(0, 4); st.mode = 'cmp'; re = true; }
      if (o.plant && PLI[o.plant]) { st.plant = o.plant; if (!o.plants) st.mode = 'one'; re = true; }
      if (o.mode === 'one' || o.mode === 'cmp') { st.mode = o.mode; re = true; }
      if (o.pot && POTS[o.pot]) { st.pot = o.pot; re = true; }
      if (o.soil && SOILS[o.soil]) { st.soil = o.soil; re = true; }
      if (o.seed != null) { st.seed = +o.seed; re = true; }
      if (o.place && PLACE[o.place]) st.place = o.place;
      if (o.season && SEASON[o.season]) st.season = o.season;
      if (o.weather === 'auto' || WEATHER[o.weather]) st.weather = o.weather;
      if (o.rule && RULES.some(r => r[0] === o.rule)) st.rule = o.rule;
      if (o.amount != null) { st.amt = clamp(+o.amount, 10, 5000); $('mzAmt').value = st.amt; }
      if (o.saucer != null) st.saucer = !!o.saucer;
      if (o.sel != null) st.sel = clamp(+o.sel, 0, ids().length - 1);
      if (re || o.reset) reset(); else { if (st.weather !== 'auto') st.wNow = st.weather; if (st.tod < .08) st.pots.forEach(autoWater); }
      renderChips(); domKey = calKey = ''; drawAll(.016, true); return this.s;
    },
    water(mlv) { st.pots.forEach(p => { if (!isDead(p)) addWater(p, mlv == null ? st.amt : +mlv, 'can'); }); domKey = ''; drawAll(.016, true); return snap(main()); },
    tap() { st.pots.forEach(p => { if (!isDead(p)) addWater(p, tapAmt(p), 'can'); }); domKey = ''; drawAll(.016, true); return snap(main()); },
    days(n) { st.play = false; advance(Math.max(0, +n || 0)); st.pots.forEach(p => { p.wiltV = isDead(p) ? 1 : 1 - p.store; }); drawAll(.016, true); const r = snap(main()); r.all = st.pots.map(snap); return r; },
    reset() { reset(); drawAll(.016, true); return this.s; },
    learn(m) { if (LNOTE[m]) { lr.mode = m; learnDirty = true; renderChips(); drawAll(.016, true); } return lr.mode; },
    get s() { return { mode: st.mode, day: st.day + 1, tod: +st.tod.toFixed(3), weather: st.wNow, season: st.season, place: st.place, pot: st.pot, soil: st.soil, rule: st.rule, amount: st.amt, saucer: st.saucer, sel: st.sel, play: st.play, reducedMotion: RM,
      main: snap(main()), pots: st.pots.map(snap), log: main().log.map(d => ({ d: d.d, w: d.w, ml: Math.round(d.ml), st: d.st })), share: shareText() }; },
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
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{a}</dd>" for q, a in FAQ)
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
    <p class="lead">{esc(LEAD)}</p>
    <p class="mz-note" style="font-weight:400">{esc(NOTE)}</p>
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
    for p in POTS:
        print(f"  {p['n']}: 土の表面 {area(p):.0f}cm²  蒸発 {E_DAY[p['id']]:.0f}mL/日  雨 {RAIN_ML[p['id']]:.0f}mL  使える水 "
              + " / ".join(f"{s['n'][:5]} {avail(p, s):.0f}mL" for s in SOILS))
