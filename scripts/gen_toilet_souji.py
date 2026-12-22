# -*- coding: utf-8 -*-
"""トイレ掃除 シミュレーター（2026-12-22・リクエスト「トイレ掃除」）
   sims/toilet-souji/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_toilet_souji.py
   ①そうじ：部屋は、式で作った形（回転面・丸い箱・管）の3D。汚れは 100×110 の表に「厚み」で持ち、道具×ゆるみ×力×動かした長さ×向きで減らす。
     洗剤は「つけて待つ」とゆるむ。菌のモデルは、道具と面の間を行き来する（ライトで見える）。
   ②実験：クエン酸が方解石（炭酸カルシウム）をとかす速さ。速さの定数・酸の強さ・拡散係数は REFS で確かめた値。
   安全：塩素系と酸性は、1回のそうじで どちらか一方だけ。まぜようとしたら止めて理由を出し、まぜた結果は見せない。
     まぜ方・ガスの濃度・消毒液の作り方は書かない。商品名は出さない。
   汚れの落ち方・点数・時間・菌の移り方は、このページで決めた設定（めやす）。"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "toilet-souji"
NAME = "トイレ掃除シミュレーター"
CAT = "あそぶ・実験"
REQ = "トイレ掃除"   # 読者のリクエスト（原文のまま）
TITLE = "トイレ掃除シミュレーター｜指でこすってピカピカに！つけて待つ・順番・洗剤のえらび方がわかる無料ゲーム｜シミュラボ"
DESC = ("便器・便座・タンク・手洗い・ドアノブ・ゆかを、指でこすってピカピカにする無料のトイレ掃除ゲーム。尿石・黄ばみ・黒ずみ・ほこり・水あかで、効く洗剤と道具がちがいます。"
        "「つけて待つ」と落ちやすくなり、順番をまちがえると菌が広がる様子がライトで見えます。酸が石をとかす速さの実験と、「まぜるな危険」の理由も公的資料つきで紹介。")
OG_T = "トイレ掃除\nこすってピカピカ！"
OG_D = "指でこすると、よごれが本当に減っていく。つけて待つ、上から下へ、きれいな所から。お客さんが来るまでに、間に合うかな？"
H1 = "トイレ掃除シミュレーター"
LEAD = "指でこすると、ピカピカになります。コツは「洗剤をえらぶ」「つけて待つ」「きれいな所から先に」。お客さんが来るまでに、間に合うかな？"
NOTE = ("よごれの落ち方・点数・時間・菌の移り方は、このページで決めた設定（めやす）です。本物のそうじでは、洗剤のラベルに書いてある使い方を守ってください。")

# ---------- このページで決めた設定（めやす） ----------
# 汚れの番号: 0尿石 1黄ばみ・手あか 2黒ずみ 3ほこり 4水あか ／ 洗剤の番号: 0中性 1酸性 2塩素系
K = dict(
    EFF=[[.05, 1, 0], [1, .35, .4], [.5, .15, 1], [0, 0, 0], [.15, 1, 0]],   # 洗剤が汚れをゆるめる強さ
    TAU=[10, 4, 7, 1, 7],                # ゆるむまでの時間（ゲームの中の秒）
    HARD=[.05, .3, .16, .9, .12],        # つけない時の落ちやすさ（1=すぐ落ちる）
    ETCH=.008, DRY=70, RUB=.05, SPR=11, SPQ=5.5, RINSE=1.3, CHG=1.2, PICK=.0016,
    TOOL=dict(brush=dict(r=9, k=[1, .75, 1, .3, .8], fill=0), cloth=dict(r=10, k=[.4, 1, .6, .7, .85], fill=.0011), paper=dict(r=9, k=[.12, .45, .25, 1.1, .35], fill=.0016)),
    GERM={"1": .2, "2": .15, "3": .2, "4": .5, "5": .12, "6": .15, "8": .55, "9": .6, "10": .9, "12": .6, "14": .95, "15": .12},   # はじめの菌（モデル）
    CERA=[1, 9, 10, 11, 14],             # 酸性・塩素系をかけてよい所（陶器）
    SOFT=[3, 6, 8],                      # ブラシを強く当てると傷がつく所
)
LV = [
    dict(name="家", time=75, goal=60, views=[1, 3, 4], heavy=.8, say="手洗い・便座・便器の 3か所。先に 洗剤をかけて、待つ間に ほかを ふくのが コツ。"),
    dict(name="学校", time=98, goal=60, views=[1, 2, 3, 4, 5], heavy=.95, say="5か所。きれいな所から 先に。ふきんは とちゅうで とりかえよう。"),
    dict(name="駅", time=80, goal=73, views=[1, 2, 3, 4, 5], heavy=1.1, say="よごれが ぶあつい。つけて 待つ順番が、勝負を きめる。"),
]
# ---------- 実験の値（REFS で確かめた値と、設定） ----------
CH = dict(
    K=[10 ** -3.128, 10 ** -4.761, 10 ** -6.396],     # クエン酸の電離定数（25℃）
    KS=10 ** (0.198 - 444.0 / 298.15) * 10,           # 方解石の速さの定数 k1（mmol/cm2/s → mol/m2/s）
    DH=9.31e-9,                                       # 水素イオンの拡散係数（m2/s・25℃）
    VM=100.09 / 2.71 * 1e-6,                          # 方解石 1mol の体積（m3）
    H0=5, FILM=2e-3, D0=200, D1=20, RUBT=30, TMAX=30, # 設定：石の厚さμm・液の厚さm・動かない層の厚さμm（そのまま/こすった後）・こすった効き目の秒数・分
)


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


U = dict(
    kokusen="https://www.kokusen.go.jp/news/data/n-20260318_1.html",
    mhlw="https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/kenkou_iryou/shokuhin/syokuchu/kanren/yobou/040204-1.html",
    senjo="https://senjozai.jp/01_tadashiku.html",
    kochi="https://www.pref.kochi.lg.jp/doc/2016072900306/file_contents/kannkyou2.pdf",
    jsda="https://jsda.org/w/04_yakud/cleannote32.html",
    vt="https://vtechworks.lib.vt.edu/server/api/core/bitstreams/252dda62-cc9b-474a-ba19-3d04cc896871/content",
    usgs="https://water.usgs.gov/water-resources/software/PHREEQC/Phreeqc_2_1999_manual.pdf",
    cit="https://www.nist.gov/system/files/documents/srd/jpcrd615.pdf",
    dh="https://vitroid.github.io/water-science/water/water_properties.html",
    calc="https://www.handbookofmineralogy.org/pdfs/calcite.pdf",
)

FAQ = [
    ("塩素系と酸性の洗剤をまぜると、どうなりますか？",
     "有毒な塩素ガスが出て、とても危険です。同時に使うのも、続けて使うのもやめてください。国民生活センターは、塩素系洗浄剤は必ず単独で使うこと、使ったあとは十分に水を流し、ほかの洗浄剤を続けて使わないことを呼びかけています。レモンの汁や酢、クエン酸も酸性なので、同じように危険です。"),
    ("もし刺激のあるにおいがしたら、どうすればいいですか？",
     "すぐにその場をはなれてください。国民生活センターは、換気をよくしてその場をはなれ、においがなくなるまで立ち入らないこと、ガスを吸いこんでしまったら医師に相談することをすすめています。子どもだけで片づけようとせず、大人を呼びましょう。"),
    ("尿石（にょうせき）って何ですか？",
     "おしっこの成分が固まった、石のような汚れです。おしっこの尿素が分解されるとアルカリ性に変わり、カルシウムなどが石になって出てきます。できるのは、方解石（炭酸カルシウム）・リン酸カルシウム・ストルバイトなどです。石なのでこするだけでは落ちにくく、酸でとかすと落ちやすくなります。"),
    ("トイレ掃除は、どんな順番がいいですか？",
     "きれいな所から、よごれた所へ進むのが基本です。高知県の資料では、洗面台のまわり、洗面台、（手を洗ってから）せっけんや紙の補充、便器のまわりと便器、最後にゆか、の順番です。便器は、ふたの表とうら、便座の表、便座のうら、便器の順にふきます。ふきんは、便器ごとにかえます。"),
    ("洗剤をつけて長く待つほど、よく落ちますか？",
     "このページの実験では、はじめは速く、だんだんゆっくりになります。酸が使われて弱くなるからです。本物の洗剤は、長く置きすぎると便器や金ぞくをいためることがあります。待つ時間は、必ずラベルに書いてある時間を守ってください。"),
    ("便座をトイレットペーパーでふいてもいいですか？",
     "かわいたままこするのはやめましょう。日本石鹸洗剤工業会は、ふたや便座がプラスチック（樹脂）の場合、かわいたトイレットペーパーでふくとかんたんに傷がつくので、必ず水かトイレ用の洗剤でしめらせてからふくようにすすめています。"),
    ("ノロウイルスがはやっている時の掃除は、ふつうの掃除と同じでいいですか？",
     "同じではありません。吐いた物などの片づけは、子どもだけでせず、大人にまかせてください。使い捨ての手袋・マスク・エプロンが必要で、かわく前に、静かにふき取ります。消毒のしかたは、厚生労働省の「ノロウイルスに関するQ&A」や、住んでいる町の保健所の案内を見てください。"),
]
REL = [("toilet-isoge", "🚽", "トイレへいそげ！"), ("virus-sekken-alcohol", "🧼", "ウイルスと洗剤・アルコール"), ("sekken-shabondama", "🫧", "せっけんとシャボン玉のしくみ"),
       ("kansen-agent", "🦠", "感染はこう広がる"), ("haisha-san", "🦷", "歯医者さんになってみよう"), ("mizu-setsuyaku", "💧", "節水の効果"), ("juui-san", "🩺", "獣医師シミュレーター")]
QUIZ = [
    ("問1　便器のふち裏の、茶色くてかたい「尿石」。効くのは、どの洗剤？", "<b>酸性の洗剤</b>。尿石はアルカリ性になったおしっこから出てくる石で、酸でとけます。かけたら、ラベルの時間だけ待ってからこすります。"),
    ("問2　酸性の洗剤で落ちなかった。つづけて塩素系を使ってもいい？", "<b>ぜったいにダメ</b>。残った酸とまざって、有毒な塩素ガスが出るおそれがあります。"),
    ("問3　ドアノブ・便器・手洗い。先にふくのは、どっち側？", "<b>手洗いやドアノブ（きれいな側）</b>。便器をふいたふきんで手洗いをふくと、菌を運んでしまいます。"),
    ("問4　実験で、酸のこさを2倍にすると、とける速さも2倍になる？", "<b>ならない</b>。クエン酸は、うすめるほどバラバラに分かれやすい「弱い酸」なので、このモデルでは、はじめの速さは約1.4倍です。"),
]

DANGER = f"""
  <section class="ts-danger" aria-label="まぜるな危険">
    <div class="ts-dm" aria-hidden="true"><b>まぜるな</b><strong>危険</strong></div>
    <div><p><b>塩素系の洗剤と、酸性の洗剤を、まぜてはいけません。</b>有毒な<b>塩素ガス</b>が出ます（酢・クエン酸も酸性）。<b>換気と手袋</b>もわすれずに。強い洗剤は大人が使います。<a href="#ts-safe">くわしく ↓</a></p></div>
  </section>
"""

ARTICLE = f"""
<h2>答え：ピカピカのコツは「洗剤・待つ・順番」の3つ</h2>
<ol>
<li><b>よごれに合う洗剤をえらぶ</b>：石のような尿石や水あかは酸性。手あかや黄ばみは中性。ほこりは、ぬらす前にかわいたまま取ります。</li>
<li><b>つけて、待つ</b>：洗剤がしみこんで、よごれがゆるみます。ゆるんでからこすると、同じ力でもずっと落ちます。</li>
<li><b>きれいな所から、よごれた所へ。上から、下へ</b>：逆にすると、ふきんについた菌やよごれを、きれいな所へ運んでしまいます。</li>
</ol>

<h2 id="ts-safe">まぜるな危険：なぜ、いっしょに使ってはいけないの？</h2>
<p>塩素系の洗剤に酸性のものがまざると、<b>有毒な塩素ガス</b>が出るからです。国民生活センターが2026年3月18日に公表したテストでは、浴室で2つをいっしょに使うと、数分のうちに「生命の危険がある」こさになりました。1987年には、家の中で亡くなる事故も起きています。</p>
<div class="ts-safe"><ul>
<li><b>必ず1つだけで使う。</b>クエン酸・酢・レモン汁とも、いっしょに使わない。アルコールともまぜない。</li>
<li><b>続けて使わない。</b>排水口の水の中に、前の洗剤が残っていることがあります。使ったあとは、十分に水を流します。</li>
<li><b>換気をして、手袋などで守る。</b>換気できない所では使わない。ゴム手袋・マスク・保護めがねで、手や目につかないようにします。</li>
<li><b>つんとするにおいがしたら、すぐはなれる。</b>においがなくなるまで入らない。吸いこんでしまったら、医師に相談。</li>
</ul><p>（国民生活センター「住宅用塩素系洗浄剤の使い方－まぜるな危険！浴室などで事故が発生しています－」から、やさしい言葉にまとめました）</p></div>
<p>このゲームでも、1回のそうじで使えるのは、酸性か塩素系のどちらか1つだけです。もう片方をえらぶと止まります。まぜたあとの様子は、見せません。</p>

<h2>よごれと洗剤の組み合わせ（ゲームの設定）</h2>
<div class="tbl-scroll"><table><thead><tr><th>よごれ</th><th>どんなもの？</th><th>ゲームで効くもの</th></tr></thead><tbody>
<tr><td>尿石（にょうせき）</td><td>おしっこがアルカリ性に変わって出てきた石</td><td>酸性＋待つ＋ブラシ</td></tr>
<tr><td>黄ばみ・手あか</td><td>飛びちりや、手のあぶら</td><td>中性＋ふきん</td></tr>
<tr><td>黒ずみ</td><td>しめった所のカビやぬめり</td><td>中性＋待つ＋ブラシ、または塩素系だけで</td></tr>
<tr><td>ほこり</td><td>服や紙から出たせんい</td><td>かわいたペーパーで、一方向に</td></tr>
<tr><td>水あか</td><td>水がかわいて残った白いもの</td><td>酸性＋待つ（陶器だけ）</td></tr>
</tbody></table></div>
<p>酸性・塩素系を「陶器だけ」にしたのは、業界団体が、どちらも金ぞく製品には使わないように注意しているからです。タンクの中にも、洗剤を入れてはいけません。</p>

<h2>尿石は、どうしてできるの？</h2>
<p>おしっこの中の<b>尿素</b>が細菌の力で分解されると、アンモニアができて、少し酸性だったおしっこが、pH9くらいのアルカリ性に変わります。すると、とけていたカルシウムやマグネシウムが、とけきれずに石になります。できる石は、方解石（炭酸カルシウム）・リン酸カルシウム・ストルバイトなどです。</p>
<p>だから、いちばんの予防は、石になる前に洗うこと。毎日少しずつのそうじが、いちばん楽なのです。</p>

<h2>順番の見本：便器ごとに、ふきんをかえる</h2>
<p>高知県の資料にあるトイレ清掃の手順を、短くまとめると、こうなります。</p>
<ol><li>洗面台のまわり（鏡・かべ）→ 洗面台。排水口は最後。</li><li>手を洗ってから、せっけん・紙の補充。</li><li>手袋をして、便器のまわりと便器。ふたの表→うら→便座の表→便座のうら→便器。</li><li>手袋を外して手を洗い、最後にゆか。</li></ol>
<p>同じ資料は、「ふきんは便器ごとにかえる」「次の場所へ行く前に、必ず手を洗う」とも書いています。ゲームの「🔦ライト」をつけると、よごれたふきんが菌を運ぶ様子が見えます（本物の菌が、こう光るわけではありません）。</p>

<h2>実験の読み方：酸のこさを2倍にしても、速さは2倍にならない</h2>
<p>尿石に入っている石のうち、速さの値がよく調べられている<b>方解石</b>で計算しました。酸は、レモンにも入っている<b>クエン酸</b>です。このモデルで分かることは3つです。</p>
<ul>
<li><b>こさ2倍 → はじめの速さは約1.4倍。</b>弱い酸は、こくしても、石をとかす「水素イオン」が2倍にはふえません。こくするより、守られた使い方で待つほうがかしこい、ということです。</li>
<li><b>待つほどとけるが、だんだんおそくなる。</b>酸が使われて、水素イオンがへるからです。</li>
<li><b>こすると速くなる。</b>石のすぐ上には、酸を使い切った「動かない水の層」があります。こすると、そこへ新しい酸が届きます。</li>
</ul>
<h3>計算の式</h3>
<p class="ts-eq">とける速さ ＝ k<sub>1</sub> × 石の表面の水素イオン</p>
<p>k<sub>1</sub> は、米国地質調査所（USGS）の計算ソフトの説明書にある Plummer らの式、log k<sub>1</sub> ＝ 0.198 − 444 ÷ 絶対温度（単位 mmol/cm²/秒）から、25℃で <b>0.51 mol/m²/秒</b> です。表面の水素イオンは、液の中から層を通って広がってくる量（拡散係数 9.31×10⁻⁹ m²/秒）と、石に使われる量のつり合いで決めます。クエン酸は、3つの電離（pK 3.13・4.76・6.40）を計算しています。</p>
<p>石の厚さ5μm、液の厚さ2mm、動かない層200μm（こすって30秒は20μm）は、設定（めやす）です。目もりの「こさ」は計算用で、<b>本物のそうじの分量ではありません</b>。</p>

<h2>たしかめクイズ</h2>
<div class="ts-quiz">{"".join(f"<details><summary>{q}</summary><p>{x}</p></details>" for q, x in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>よごれは、画面を 100×110 のますに分けて、1ますずつ厚みを計算しています。減り方＝道具の相性×ゆるみ×力×こすった長さ×向き（かたいよごれは、向きを変えてこすると最大1.7倍）。どれも設定です。</li>
<li>「つけて待つ」の時間は、ゲームのために短くしています。本物の時間は、洗剤のラベルを見てください。</li>
<li>菌の量・移り方・光り方はモデルです。どれだけ病気になりやすいかは、表していません。</li>
<li>実験は、方解石とクエン酸だけの計算です。リン酸カルシウムなどは、入れていません。クエン酸そのものが層を通って届くはたらきと、こすって石がけずれるはたらきも、入れていません。二酸化炭素は、すぐにぬけるとしています。</li>
</ul>

<h2>まとめ：力より、作戦</h2>
<p>強くこするより、合う洗剤をえらんで、待つ。待つ間に、ほかのきれいな所をふく。そうじの上手な人は、力持ちではなく、作戦がうまい人です。遊んだら、大人といっしょに、本物のトイレでも1か所だけためしてみましょう。</p>
"""

REFS = [
    "独立行政法人 国民生活センター「住宅用塩素系洗浄剤の使い方－まぜるな危険！浴室などで事故が発生しています－」（2026年3月18日） " + a(U["kokusen"]) + " （塩素ガス、単独で使う、換気と保護具、続けて使わない、発生した時の行動。1987年の事故と、消費者庁が所管する「まぜるな危険」表示の決まりは、報告書の本文から）",
    "厚生労働省「ノロウイルスに関するQ&A」 " + a(U["mhlw"]) + " （片づけの時の手袋・マスク・エプロン、かわく前にふき取ること、換気、手洗い）",
    "日本家庭用洗浄剤工業会「洗浄剤を正しく安全に使っていただくために」 " + a(U["senjo"]) + " （酸性・塩素系は金ぞく製品に使わない、タンクの中に使わない、手袋、換気）",
    "高知県「環境整備に関する相談　相談２：トイレ清掃について」 " + a(U["kochi"]) + " （そうじの順番、ふきんを便器ごとにかえること）",
    "日本石鹸洗剤工業会「役立つ情報 小ワザ裏ワザ」 " + a(U["jsda"]) + " （かわいたトイレットペーパーで便座に傷がつくこと）",
    "A. A. Gagnon, <i>Struvite Recovery from Source-Separated Urine Utilizing a Fluidized Bed Reactor</i>（バージニア工科大学 修士論文, 2016） " + a(U["vt"]) + " （尿素の分解でpH9くらいになり、方解石・リン酸カルシウム・ストルバイトなどが出てくること）",
    "米国地質調査所（USGS）<i>User's Guide to PHREEQC (Version 2)</i>（1999） " + a(U["usgs"]) + " （RATES の例「Calcite」。Plummer ら（1978）の速さの式と k1 の値）",
    "R. N. Goldberg, N. Kishore, R. M. Lennen, <i>Thermodynamic Quantities for the Ionization Reactions of Buffers</i>（米国 NIST, 2002） " + a(U["cit"]) + " （クエン酸の3つの電離 pK 3.128・4.761・6.396、25℃）",
    "「Water Structure and Science」（M. Chaplin）の水の性質の表（写し） " + a(U["dh"]) + " （水素イオンの拡散係数・25℃）",
    "Handbook of Mineralogy「Calcite」 " + a(U["calc"]) + " （方解石の密度 2.71 g/cm³）",
]

STYLE = r"""
<style>
.ts-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#eef9f8;border:1.5px solid #8fd0cb;border-radius:12px;padding:9px 13px;margin:12px 0 14px;font-size:13.5px;line-height:1.6}
.ts-req b{color:#0b5d64;font-size:12.5px;white-space:nowrap}.ts-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px}
.sim-head .ts-note{font-size:12.5px;line-height:1.7;color:var(--ink-2);margin:6px 0 12px}
.ts-danger{display:flex;gap:14px;align-items:center;background:#fff8d9;border:3px solid #d92b1f;border-radius:14px;padding:12px 14px;margin:0 0 16px;font-size:13.5px;line-height:1.7}
.ts-danger p{margin:0}.ts-danger p+p{margin-top:6px}.ts-danger a{color:#9c1a10;font-weight:700}
.ts-dm{flex:0 0 auto;background:#fff;border:3px solid #1b1b1b;border-radius:8px;padding:6px 10px;text-align:center;line-height:1.05}.ts-dm b{display:block;font-size:17px;font-weight:900;color:#ffd400;-webkit-text-stroke:4px #1b1b1b;paint-order:stroke fill;letter-spacing:.04em}.ts-dm strong{display:block;font-size:36px;font-weight:900;color:#d3170c;margin-top:3px}
.panel h2.ts-h{margin:30px 0 8px;padding:0;border:0;font-size:18px;color:var(--ink);display:block}
.ts-grid{display:grid;gap:12px}
.ts-seg{display:grid;grid-template-columns:1.25fr 1fr 1fr 1fr;gap:6px;margin:0 0 8px}
.ts-seg button,.ts-fo button{border:1.5px solid var(--line);background:#fff;border-radius:12px;padding:6px 2px;font:inherit;font-size:13.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:46px;line-height:1.25}
.ts-seg small{display:block;font-size:11px;font-weight:700;color:var(--ink-2)}
.ts-seg button.on{background:#0f7d86;border-color:#0f7d86;color:#fff}.ts-seg button.on small{color:#d9f4f3}
#tsWrap{position:relative;border-radius:18px;overflow:hidden;background:#bcd3d5;aspect-ratio:10/11;box-shadow:0 10px 26px rgba(20,70,80,.22)}
#tsGl,#tsOv{position:absolute;inset:0;width:100%;height:100%;display:block}#tsOv{touch-action:pan-y;cursor:none;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
.ts-top{position:absolute;right:8px;top:8px;display:flex;gap:6px}
.ts-top button{border:0;border-radius:999px;background:rgba(10,45,52,.78);color:#fff;font:inherit;font-weight:800;font-size:13px;padding:7px 12px;min-height:42px;min-width:42px;cursor:pointer}.ts-top button.on{background:#17c98b;color:#03281b}
#tsClock{position:absolute;left:8px;top:8px;width:46%;background:rgba(10,45,52,.78);color:#fff;border-radius:12px;padding:5px 10px 8px;font-size:11px;font-weight:700;pointer-events:none}
#tsClock b{font-size:20px;font-variant-numeric:tabular-nums;margin:0 2px 0 4px}#tsClock .rd{position:relative;height:22px;border-bottom:3px solid #8fd0cb}#tsClock .rd::after{content:"";position:absolute;right:0;bottom:0;width:12px;height:20px;background:#d99a56;border-radius:3px 3px 0 0;border:1.5px solid #f6d9b4;border-bottom:0}#tsWalk{position:absolute;bottom:0;left:0;width:18px;height:21px;animation:tsW .5s infinite alternate ease-in-out}#tsClock.hot{background:rgba(170,30,20,.9)}
@keyframes tsW{from{transform:rotate(-6deg)}to{transform:rotate(6deg) translateY(-1.5px)}}
#tsDemo{position:absolute;left:0;right:0;bottom:0;padding:34px 10px 14px;text-align:center;pointer-events:none;background:linear-gradient(transparent,rgba(5,40,48,.72));color:#fff;font-weight:900;font-size:19px;text-shadow:0 2px 6px rgba(0,30,40,.7)}#tsDemo span{display:inline-block;background:#ffd84a;color:#3b2a00;border-radius:999px;padding:9px 22px;box-shadow:0 5px 0 #b98a00;text-shadow:none;animation:tsP 1s infinite alternate ease-in-out}@keyframes tsP{to{transform:translateY(-4px) scale(1.03)}}
#tsSoak{position:absolute;left:8px;bottom:8px;width:44%;background:rgba(10,45,52,.8);color:#fff;border-radius:10px;padding:5px 9px 7px;font-size:11.5px;font-weight:800;pointer-events:none}#tsSoak div{height:7px;border-radius:9px;background:rgba(255,255,255,.25);margin-top:3px;overflow:hidden}#tsSoak i{display:block;height:100%;background:linear-gradient(90deg,#69c6f0,#ffe26a);width:0;transition:width .2s}#tsSoak.go{background:#ffd84a;color:#3b2a00}#tsSoak.go i{background:#d9480f}
#tsNo{position:absolute;inset:0;margin:0;padding:30px 20px;background:#e7f1f2;font-weight:700;line-height:1.8}
#tsRes{position:absolute;left:8px;right:8px;top:8px;background:rgba(255,255,255,.93);border-radius:16px;padding:9px 12px 10px;text-align:center;box-shadow:0 10px 24px rgba(10,50,60,.3);animation:tsUp .4s cubic-bezier(.2,1.4,.4,1);display:grid;grid-template-columns:1fr auto;align-items:center;gap:0 10px}#tsRes>:first-child{grid-column:1/-1}#tsEnd{margin:9px 0 0;border:2px solid #8fd0cb;border-radius:14px;padding:10px 12px 12px;background:#fff}.ts-end .ts-ctl{opacity:.38;pointer-events:none}.ts-end .ts-msg,.ts-end #tsClock,.ts-end #tsUv,.ts-end #tsSnd,.ts-end #tsSoak{display:none}@keyframes tsUp{from{transform:translateY(-24px);opacity:0}}
#tsEndT{font-size:22px;font-weight:900;color:#0b5d64;line-height:1.3}#tsStar{white-space:nowrap}#tsStar svg{width:36px;height:36px;margin:2px 2px 0}#tsStar path{fill:#dde5e6;stroke:#b7c4c6;stroke-width:1.5}#tsStar .on path{fill:#ffc928;stroke:#c98e00}
#tsPt{font-size:34px;font-weight:900;line-height:1.05;font-variant-numeric:tabular-nums;text-align:left;white-space:nowrap}#tsPt i{font-style:normal;font-size:15px;margin-left:2px}#tsPt small{display:block;font-size:12px;color:var(--ink-2);margin-top:3px}#tsPt em{font-style:normal;color:#c2410c}
#tsRows{display:grid;grid-template-columns:repeat(4,1fr);gap:5px;margin:0 0 8px}#tsRows div{background:#eaf5f5;border-radius:9px;padding:6px 1px;text-align:center}#tsRows span{display:block;font-size:11px;white-space:nowrap;font-weight:700;color:#41565b}#tsRows b{font-size:14.5px;color:#0b5d64}
#tsHint{font-size:13.5px;line-height:1.65;margin:0 0 10px}#tsEnd .bt .ts-b{padding:9px 13px;font-size:13.5px;white-space:nowrap}#tsEnd .bt{display:flex;gap:7px;justify-content:center;flex-wrap:wrap}
.ts-b{border:0;background:#0f7d86;color:#fff;border-radius:999px;padding:9px 18px;font:inherit;font-size:14.5px;font-weight:800;cursor:pointer;min-height:44px}.ts-b.gh{background:#fff;color:#0b5d64;border:1.5px solid #8fd0cb}
#tsStop{position:absolute;inset:0;background:rgba(40,8,5,.72);display:flex;align-items:center;justify-content:center;padding:12px}#tsStop>div{background:#fff8d9;border:4px solid #d92b1f;border-radius:16px;padding:10px 13px 12px;max-width:400px;text-align:center;font-size:13px;line-height:1.55}#tsStop p{margin:6px 0;text-align:left}#tsStop .ts-dm{display:inline-block;padding:5px 12px}#tsStop .ts-dm b,#tsStop .ts-dm strong{display:inline-block;margin:0 3px;font-size:24px}#tsStop .ts-dm b{font-size:20px}
#tsTabs{display:grid;gap:5px;margin:8px 0}#tsTabs button{position:relative;border:1.5px solid var(--line);background:#fff;border-radius:10px;padding:16px 1px 7px;font:inherit;cursor:pointer;color:var(--ink);min-height:46px;overflow:hidden;line-height:1.2}#tsTabs small{display:block;font-size:10.5px;font-weight:800;white-space:nowrap;letter-spacing:-.03em}#tsTabs b{font-size:14px;font-variant-numeric:tabular-nums}#tsTabs i{position:absolute;left:0;bottom:0;height:4px;background:#19a9b3;width:0}#tsTabs .on{border-color:#0f7d86;background:#e3f4f4;box-shadow:inset 0 0 0 1px #0f7d86}#tsTabs .ok b{color:#0c7a4b}#tsTabs .ok i{background:#17b26a}
#tsTabs .soak::after,#tsTabs .ready::after{content:"待";position:absolute;left:0;right:0;top:0;height:15px;font-size:10px;line-height:15px;font-weight:900;text-align:center;background:#3f8fd8;color:#fff}#tsTabs .ready::after{content:"今！";background:#d9480f}
.ts-tools{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:5px}
.ts-tools button{border:1.5px solid var(--line);background:linear-gradient(#fff,#eef5f5);border-radius:12px;padding:2px 0 5px;font:inherit;font-size:11.5px;font-weight:800;cursor:pointer;color:var(--ink);line-height:1.15;white-space:nowrap;letter-spacing:-.04em;min-height:66px;position:relative;touch-action:manipulation}.ts-tools canvas{display:block;width:100%;max-width:62px;margin:0 auto;aspect-ratio:112/92}
.ts-tools .on{border-color:#d9820f;background:linear-gradient(#fffdf2,#ffe9b0);box-shadow:0 0 0 2px #ffc94d}.ts-tools .lock::after{content:"🚫";position:absolute;right:3px;top:2px;font-size:15px}
.ts-row{display:grid;grid-template-columns:1.25fr 1fr 1.1fr;gap:6px;margin-top:7px}.ts-row button{border:0;border-radius:12px;font:inherit;font-size:13px;font-weight:800;min-height:46px;cursor:pointer;padding:4px 2px;line-height:1.25;touch-action:manipulation}
#tsRin{background:linear-gradient(#59c3e6,#1c86b8);color:#fff;box-shadow:0 4px 0 #10597d}#tsRin:active{transform:translateY(3px);box-shadow:0 1px 0 #10597d}#tsNew{background:#e6f1fb;color:#164a75;border:1.5px solid #a9cbe8!important}
#tsPrep{word-break:keep-all;background:#fff;color:#8a2d10;border:2px dashed #e0803c!important}#tsPrep.on{background:#e4f7ec;color:#0c6a41;border:2px solid #45b27d!important}#tsPrep.hey{animation:tsH .45s 3}@keyframes tsH{50%{transform:scale(1.07);background:#ffe1a8}}
.ts-fo{display:grid;grid-template-columns:auto 1fr 1fr 1fr;gap:6px;align-items:center;margin-top:7px;font-size:12.5px;font-weight:800}.ts-fo button{min-height:38px;border-radius:999px;padding:3px;font-size:12.5px}.ts-fo .on{background:#fff0c9;border-color:#d9820f}
.ts-msg{margin:9px 0 0;background:#eef7f7;border-left:5px solid #4fb3b3;border-radius:10px;padding:9px 12px;font-size:13.5px;line-height:1.65;min-height:62px}.ts-msg.near{background:#fff3d6;border-color:#f08c00}.ts-msg.ok{background:#e6f8ec;border-color:#1f9d61}.ts-msg.info{background:#edf4fd;border-color:#3f83e6}
.ts-foot{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between;margin-top:10px;font-size:12.5px;font-weight:700;color:var(--ink-2)}
#lbCv{display:block;width:100%;aspect-ratio:2/1;border:1px solid #cfe0e2;border-radius:14px}
.lb-sl{display:grid;grid-template-columns:repeat(3,1fr);gap:4px 18px;margin-top:10px}.lb-sl label{display:flex;justify-content:space-between;font-weight:800;font-size:13px}.lb-sl b{color:#0b5d64;font-variant-numeric:tabular-nums}.lb-sl input{width:100%;height:36px;accent-color:#0f7d86;touch-action:pan-y}
.lb-pre{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin:10px 0}.lb-pre button{border:1.5px solid #8fd0cb;background:#fff;border-radius:12px;padding:8px 3px;font:inherit;font-size:12.5px;font-weight:800;min-height:46px;cursor:pointer;color:#0b5d64;line-height:1.3}.lb-pre .on{background:#e3f4f4;border-color:#0f7d86}
#lbR{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:8px}#lbR div{background:#f2f5f6;border-radius:12px;padding:9px 6px;text-align:center}#lbR .me{background:#e3f4f4}#lbR span,#lbR small{display:block;font-size:11.5px;font-weight:700;color:#4a5a60;line-height:1.4}#lbR b{font-size:20px;color:#0b5d64;font-variant-numeric:tabular-nums}
.ts-hint{font-size:13px;color:var(--ink-2);line-height:1.75;margin:6px 0 10px}
.ts-eq{background:#eaf5f5;border-radius:10px;padding:10px 14px;font-weight:800;text-align:center}.ts-safe{background:#fff8d9;border:2px solid #d92b1f;border-radius:14px;padding:6px 14px;margin:12px 0}.ts-safe p{font-size:12.5px}.article .seo-refs li{overflow-wrap:anywhere}.article .tbl-scroll{overflow-x:auto}.article h3{font-size:16px;margin:18px 0 6px}
.ts-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}.ts-quiz summary{cursor:pointer;font-weight:700}.ts-quiz p{margin:8px 0 2px}
[hidden]{display:none!important}
@media (min-width:860px){.ts-grid{grid-template-columns:minmax(0,1.12fr) minmax(0,1fr);gap:18px;align-items:start}.ts-tools{grid-template-columns:repeat(3,1fr);gap:8px}.ts-tools button{font-size:13px;padding:6px 0 9px}.ts-tools canvas{max-width:84px}#tsTabs{margin-top:0}#tsTabs small{font-size:11.5px}}
@media (max-width:640px){.ts-danger{flex-direction:column;align-items:stretch;gap:9px;font-size:13px}.ts-danger .ts-dm b,.ts-danger .ts-dm strong{display:inline-block;margin:0 4px;font-size:25px}.ts-danger .ts-dm b{font-size:21px}#lbCv{aspect-ratio:1/1.12}.lb-sl{grid-template-columns:1fr}#lbR{gap:5px}#lbR b{font-size:17px}#lbR span,#lbR small{font-size:10.5px}}
@media (prefers-reduced-motion:reduce){#tsDemo span,#tsWalk,#tsRes,#tsPrep.hey{animation:none!important}}
</style>
"""

BODY = r"""

  <section class="panel" id="resultPanel">
    <div class="ts-grid">
      <div>
        <div class="ts-seg" role="group" aria-label="あそび方をえらぶ">
          <button type="button" data-md="-1">のんびり<small>時間は むげん</small></button>
          <button type="button" data-md="0">家<small>やさしい</small></button>
          <button type="button" data-md="1">学校<small>ふつう</small></button>
          <button type="button" data-md="2">駅<small>むずかしい</small></button>
        </div>
        <div id="tsWrap">
          <canvas id="tsGl" aria-hidden="true"></canvas>
          <canvas id="tsOv" role="img" aria-label="トイレの絵。指やマウスでこすると、よごれが落ちます"></canvas>
          <div id="tsClock" hidden>お客さんまで<b id="tsClT">0</b>秒<div class="rd"><span id="tsWalk"><svg viewBox="0 0 18 21" width="18" height="21"><circle cx="9" cy="4.4" r="4" fill="#ffd9b8"/><path d="M5 3.8a4 4 0 0 1 8 0z" fill="#5b3a28"/><path d="M4.6 15l1.4-6h6l1.4 6z" fill="#ffb13b"/><path d="M7 15l-1.6 6M11 15l1.8 6" stroke="#29566b" stroke-width="2.4" stroke-linecap="round"/></svg></span></div></div>
          <div class="ts-top"><button type="button" id="tsUv" aria-pressed="false">🔦 ライト</button><button type="button" id="tsSnd" aria-label="音" aria-pressed="false">🔇</button></div>
          <div id="tsSoak" hidden><span id="tsSoakT"></span><div><i id="tsSoakB"></i></div></div>
          <div id="tsDemo"><span>👆 さわって こする</span></div>
          <div id="tsRes" hidden><div id="tsEndT"></div><div id="tsPt"></div><div id="tsStar"></div></div>
          <div id="tsStop" hidden role="alertdialog" aria-label="まぜるな危険"><div><div class="ts-dm"><b>まぜるな</b><strong>危険</strong></div><p><b id="tsStopWhy"></b></p><p>塩素系と 酸性の 洗剤が まざると、<b>有毒な 塩素ガス</b>が 出ます。流しても、排水の中に 残ることが あります。<b>続けて 使うのも ダメ</b>。</p><p>つんとする においが したら、<b>すぐ はなれて</b>、大人に 知らせよう。</p><button type="button" class="ts-b" id="tsStopOk">わかった。使わない</button></div></div>
          <p id="tsNo" hidden>この端末では、3Dの絵が 出せません。下の「実験」と 解説は 使えます。</p>
        </div>
        <div id="tsEnd" hidden><div id="tsRows"></div><p id="tsHint"></p><div class="bt"><button type="button" class="ts-b" id="tsAgain">もう1回</button><button type="button" class="ts-b" id="tsNext" hidden></button><button type="button" class="ts-b gh" id="tsFree">のんびり</button></div></div>
        <div class="ts-msg" id="tsMsg" aria-live="polite">見本が 動いています。絵を さわると、すぐに 始まります。</div>
      </div>
      <div class="ts-ctl">
        <div id="tsTabs" role="group" aria-label="そうじする場所"></div>
        <div class="ts-tools" role="group" aria-label="道具と洗剤">
          <button type="button" data-tl="brush"><canvas></canvas>ブラシ</button><button type="button" data-tl="cloth"><canvas></canvas>ふきん</button><button type="button" data-tl="paper"><canvas></canvas>ペーパー</button>
          <button type="button" data-tl="s0"><canvas></canvas>中性</button><button type="button" data-tl="s1"><canvas></canvas>酸性</button><button type="button" data-tl="s2"><canvas></canvas>塩素系</button>
        </div>
        <div class="ts-row"><button type="button" id="tsRin">🚿 <span>水を ながす</span></button><button type="button" id="tsNew">ふきんを<br>とりかえる</button><button type="button" id="tsPrep" aria-pressed="false">🧤 <span id="tsPrepT">換気・手袋 する</span></button></div>
        <div class="ts-fo" role="group" aria-label="こする力">力<button type="button" data-fo="0">やさしく</button><button type="button" data-fo="1">ふつう</button><button type="button" data-fo="2">つよく</button></div>
        <div class="ts-foot"><span>自己ベスト　<span id="tsBest"></span></span><button type="button" class="ts-b gh" id="tsMore">新しい よごれ</button></div>
      </div>
    </div>

    <h2 class="ts-h">🧪 実験：酸は、石を どれくらいの速さで とかす？</h2>
    <p class="ts-hint">尿石に入っている石のなかま「方解石」を、弱い酸（クエン酸）につけた計算です。左の灰色が「もと」、青緑が あなたの条件。赤い つぶは、石をとかす 水素イオン。</p>
    <canvas id="lbCv" role="img" aria-label="石の厚さが、時間とともに へっていくグラフと、表面を横から見た図"></canvas>
    <div class="lb-pre"><button type="button" data-lb="0.2,0">こさを<br>2倍に</button><button type="button" data-lb="0.4,0">こさを<br>4倍に</button><button type="button" data-lb="0.1,20">20回<br>こする</button></div>
    <div class="lb-sl"><div><label for="lbC">酸の こさ<b id="lcV"></b></label><input type="range" id="lbC" min="0.05" max="0.4" step="0.01" value="0.2"></div><div><label for="lbRb">30分の間に こする回数<b id="lrV"></b></label><input type="range" id="lbRb" min="0" max="30" step="1" value="0"></div><div><label for="lbT">待つ時間<b id="ltV"></b></label><input type="range" id="lbT" min="0" max="30" step="0.2" value="10"></div></div>
    <div id="lbR" aria-live="off"></div>
    <p class="ts-hint">※ こさは 計算用の 目もりです。本物の そうじの 分量では ありません。μm（マイクロメートル）は、1mmの 1000分の1。</p>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <p id="resultText" hidden></p>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

GL = r"""
const VS = 'attribute vec2 a;varying vec2 v;void main(){v=a;gl_Position=vec4(a,0.,1.);}';
/* ===== 絵 =====
   ①部屋の形を式で作り（曲線を回した面・丸い箱・管）、カメラごとに1回だけ「色・面の向き・場所の番号」を絵にしまう。影と、すみの暗さも、このとき計算。
   ②毎コマは、その絵＋汚れの厚みの表（GW×GH）から、つや・泡・水・汚れだけを計算する。だから軽い。 */
const ss = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); }, aiR = y => .42 + 1.2 * ss(.9, 3.35, y);
function room() {
  const V = [], I = []; let base = 0;
  const grid = (n, m, f, id) => { // f(i,j)=[x,y,z]。面の向きは、となりの点との差から
    const P = []; for (let i = 0; i <= n; i++) for (let j = 0; j <= m; j++) P.push(f(i / n, j / m, i, j)); const at = (i, j) => P[Math.min(n, Math.max(0, i)) * (m + 1) + Math.min(m, Math.max(0, j))];
    const wrap = Math.hypot(...at(0, m >> 1).map((q, k) => q - at(n, m >> 1)[k])) < 1e-4;
    for (let i = 0; i <= n; i++) for (let j = 0; j <= m; j++) { const p = at(i, j), a = wrap ? [at(i ? i - 1 : n - 1, j), at(i < n ? i + 1 : 1, j)] : [at(i - 1, j), at(i + 1, j)], b = [at(i, j - 1), at(i, j + 1)]; const u = a[1].map((q, k) => q - a[0][k]), v = b[1].map((q, k) => q - b[0][k]); let q = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...q); if (l < 1e-9) { const w = b[1].map((c, k) => (c - b[0][k])); q = j ? [0, 1, 0] : [0, 1, 0]; l = 1; if (f.ax) q = f.ax; } V.push(...p, q[0] / l, q[1] / l, q[2] / l, typeof id === 'function' ? id(j / m, j) : id); }
    for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const a = base + i * (m + 1) + j, b = a + m + 1; I.push(a + 1, b, a, b + 1, b, a + 1); } base += (n + 1) * (m + 1); };
  const quad = (o, u, v, id) => grid(1, 1, (a, b) => o.map((q, k) => q + u[k] * a + v[k] * b), id);
  const box = (c, h, r, id) => { // 丸い箱：立方体の面を、角だけ球にする
    const S = 5, T = []; for (let i = 0; i <= S; i++) T.push([-1, i / S]); for (let i = 0; i <= S; i++) T.push([1, i / S]); const e = t => { const a = (t[0] < 0 ? t[1] - 1 : t[1]) * Math.PI / 4; return [t[0], Math.tan(a)]; }, k = T.map(e); for (let ax = 0; ax < 3; ax++) for (const s of [-1, 1]) { const u = (ax + 1) % 3, v = (ax + 2) % 3, P = [], n = k.length; for (const a of k) for (const b of k) { const d = [0, 0, 0]; d[ax] = s; d[u] = a[1]; d[v] = b[1]; const l = Math.hypot(...d), N = d.map(q => q / l), p = [0, 0, 0]; p[ax] = s * (h[ax] - r); p[u] = a[0] * (h[u] - r); p[v] = b[0] * (h[v] - r); V.push(c[0] + p[0] + N[0] * r, c[1] + p[1] + N[1] * r, c[2] + p[2] + N[2] * r, ...N, id); } for (let i = 0; i < n - 1; i++) for (let j = 0; j < n - 1; j++) { const a = base + i * n + j, b = a + n; I.push(a, b, a + 1, b, b + 1, a + 1); } base += n * n; } };
  const curve = (pts, m) => { // 角を丸めた折れ線を、同じ長さずつの点に
    const q = []; for (const p of pts) { if (p.length === 2) q.push(p); else q.push(...p); } const L = [0]; for (let i = 1; i < q.length; i++) L.push(L[i - 1] + Math.hypot(q[i][0] - q[i - 1][0], q[i][1] - q[i - 1][1])); const o = []; let k = 1; for (let i = 0; i <= m; i++) { const s = L[L.length - 1] * i / m; while (k < L.length - 1 && L[k] < s) k++; const t = (s - L[k - 1]) / (L[k] - L[k - 1] || 1); o.push([q[k - 1][0] + (q[k][0] - q[k - 1][0]) * t, q[k - 1][1] + (q[k][1] - q[k - 1][1]) * t]); } return o; };
  const arc = (x, y, r, a, b, n = 8) => Array.from({ length: n + 1 }, (_, i) => { const t = (a + (b - a) * i / n) * Math.PI / 180; return [x + r * Math.cos(t), y + r * Math.sin(t)]; });
  const rev = (pr, m, place, id, n = 72) => { const c = curve(pr, m); grid(n, m, (u, w, i, j) => place(c[j][0], c[j][1], u * Math.PI * 2), id && id.call ? (w, j) => id(c[j], j) : id); };
  const egg = (cx, cy, cz) => (r, y, a) => { const s = Math.sin(a), c = Math.cos(a); return [cx + r * s, cy + y, cz + r * c * (1.27 + .15 * c)]; };
  const tube = (pts, r, id, n = 14) => { const m = 40, f = t => { const q = t * (pts.length - 1), i = Math.min(pts.length - 2, q | 0), u = q - i, g = k => pts[Math.min(pts.length - 1, Math.max(0, k))]; return [0, 1, 2].map(k => { const a = g(i - 1)[k], b = g(i)[k], c = g(i + 1)[k], d = g(i + 2)[k]; return .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u * u * u); }); }; grid(n, m, (u, w) => { const e = .06, p = f(w), q = f(Math.min(1, w + .01)), z = f(Math.max(0, w - .01)); let t = q.map((x, k) => x - z[k]); const l = Math.hypot(...t) || 1; t = t.map(x => x / l); const h = Math.abs(t[0]) > .8 ? [0, 0, 1] : [1, 0, 0]; let A = [t[1] * h[2] - t[2] * h[1], t[2] * h[0] - t[0] * h[2], t[0] * h[1] - t[1] * h[0]]; const L = Math.hypot(...A); A = A.map(x => x / L); const B = [t[1] * A[2] - t[2] * A[1], t[2] * A[0] - t[0] * A[2], t[0] * A[1] - t[1] * A[0]]; const d = Math.min(w, 1 - w), R = r * (d < e ? Math.sqrt(1 - (1 - d / e) ** 2) : 1), a = u * Math.PI * 2; return p.map((x, k) => x + R * (Math.cos(a) * A[k] + Math.sin(a) * B[k])); }, id); };
  // ゆか・かべ・出っぱり
  quad([-7, 0, -5], [13, 0, 0], [0, 0, 18], 12); quad([-7, -1, -3.6], [13, 0, 0], [0, 16, 0], 5); quad([-5.3, -1, -5], [0, 0, 18], [0, 16, 0], 5); box([0, 6.35, -3.6], [6, .13, .2], .05, 15); box([-5.3, 6.35, 3], [.2, .13, 9], .05, 15);
  // ドアとノブ
  quad([4.56, -1, -5], [0, 0, 18], [0, 16, 0], 3); for (const [y, z, h, d] of [[5, -1.75, 8.6, .45], [5, 4.55, 8.6, .45], [13.1, 1.4, .5, 3.6], [.4, 1.4, .8, 3.6]]) box([4.6, y, z], [.2, h, d], .05, 3); box([4.6, 6.4, 1.4], [.15, 5.7, 2.35], .1, 3);
  rev([[0, .02], [.5, .02], arc(.5, .08, .05, -90, 90, 6), [.2, .15], arc(.24, .24, .08, 250, 180, 5), [.16, .55], arc(.3, .6, .12, 180, 120, 5), arc(0, .98, .52, -46, 60, 16), arc(0, 1.03, .45, 62, 90, 8)], 60, (r, h, a) => [4.42 - h, 9 + r * Math.cos(a), -.35 + r * Math.sin(a)], 4, 56);
  // 便器：外がわ→ふちの上→内がわ→ふち裏→中
  { const o = []; for (let y = 0; y <= 3.72; y += .12) o.push([1.12 + .74 * ss(.2, 3.7, y) + .2 * ss(.7, 0, y), y]); const p = o.concat([arc(1.70, 3.76, .16, 0, 90), arc(1.46, 3.80, .12, 90, 180), [1.34, 3.6], arc(1.42, 3.52, .08, 180, 270), arc(1.5, 3.36, .1, 90, 10, 6)]); for (let y = 3.3; y > 1; y -= .1) p.push([aiR(y), y]); p.push([.3, 1], [0, .98]); rev(p, 190, egg(0, 0, 0), (c, j) => c[1] < .97 || j < 70 ? 9 : c[0] > 1.345 && c[1] < 3.6 && c[1] > 3.33 && j > 95 ? 14 : c[1] < 3.6 && j > 95 ? 10 : 9, 96); }
  box([0, 2.0, -2.75], [1.1, 1.9, .84], .2, 9); box([0, .8, -2.1], [.95, .8, 1], .2, 9); grid(64, 1, (u, w) => egg(0, 1.95, 0)(w * (aiR(1.95) + .01), 0, u * Math.PI * 2), 11);
  rev([arc(1.78, 4.11, .11, 0, 90), arc(1.29, 4.11, .11, 90, 180), arc(1.29, 4.08, .09, 180, 270), arc(1.79, 4.08, .09, 270, 360)], 70, egg(0, 0, 0), 8, 96);
  // タンク
  box([0, 5.62, -2.7], [1.85, 1.6, .82], .24, 6); box([0, 7.32, -2.66], [1.96, .16, .92], .12, 6); tube([[-1.25, 6.65, -1.95], [-1.25, 6.65, -1.8], [-1.25, 6.65, -1.66]], .2, 2, 24); tube([[-1.3, 6.66, -1.64], [-1, 6.62, -1.6], [-.6, 6.55, -1.58]], .085, 2);
  // 手洗い
  { const p = [], C = egg2 => (r, y, a) => [-3.65 + r * Math.sin(a), 8 + y, -2.35 + r * .9 * Math.cos(a)]; for (let t = 90; t > 6; t -= 4) p.push([1.45 * Math.cos(t * Math.PI / 180), -1.25 * Math.sin(t * Math.PI / 180)]); p.push(arc(1.385, -.06, .07, 0, 90), arc(1.22, -.05, .06, 90, 170)); for (let t = 6; t <= 90; t += 4) p.push([1.16 * Math.cos(t * Math.PI / 180), -.86 * Math.sin(t * Math.PI / 180)]); rev(p, 130, C(), 1, 80); }
  box([-3.65, 7.86, -3.3], [1.2, .14, .36], .1, 1); tube([[-3.65, 7.98, -3.3], [-3.65, 8.2, -3.3], [-3.65, 8.45, -3.3], [-3.65, 8.75, -3.2], [-3.65, 8.82, -2.9], [-3.65, 8.76, -2.6], [-3.65, 8.55, -2.48]], .125, 2, 20); tube([[-3.65, 7.96, -3.3], [-3.65, 8.1, -3.3], [-3.65, 8.3, -3.3]], .19, 2, 20); tube([[-3.65, 8.75, -3.24], [-3.65, 8.95, -3.28], [-3.65, 9.02, -3.3]], .09, 2); tube([[-3.95, 9.02, -3.3], [-3.65, 9.02, -3.3], [-3.35, 9.02, -3.3]], .085, 2); tube([[-3.65, 9.02, -3.0], [-3.65, 9.02, -3.3], [-3.65, 9.02, -3.55]], .085, 2);
  rev([[0, 0], [.13, .0], arc(.15, .02, .03, -90, 90, 5), [.12, .03], [0, .02]], 20, (r, h, a) => [-3.65 + r * Math.sin(a), 7.16 + h, -2.35 + r * Math.cos(a)], 2, 32);
  // ペーパー
  rev([[.18, -.52], [.52, -.52], arc(.52, -.48, .04, -90, 0, 4), arc(.52, .48, .04, 0, 90, 4), [.18, .52], [.18, -.52]], 50, (r, h, a) => [3.05 + h, 5.2 + r * Math.cos(a), -2.95 + r * Math.sin(a)], 13, 48); box([3.05, 4.5, -2.4], [.5, .72, .02], .015, 13); box([3.05, 5.84, -3.05], [.72, .05, .6], .04, 2); box([3.73, 5.4, -3.3], [.04, .45, .3], .03, 2); box([2.37, 5.4, -3.3], [.04, .45, .3], .03, 2);
  return { v: new Float32Array(V), i: new Uint32Array(I) };
}
const VM = `#version 300 es
in vec3 aP,aN;in float aI;uniform mat3 uB;uniform vec3 uE,uJ;out vec3 P,Nn;flat out float Id;
void main(){P=aP;Nn=aN;Id=aI;vec3 q=(aP-uE)*uB;gl_Position=vec4(q.x*uJ.x/uJ.y,q.y*uJ.x,-q.z*1.005013-.200501,-q.z);}`;
const VS3 = '#version 300 es\nin vec2 a;out vec2 v;void main(){v=a;gl_Position=vec4(a,0.,1.);}';
const GEO = `#version 300 es
precision highp float;in vec3 P,Nn;flat in float Id;uniform mat3 uB;uniform vec3 uE;layout(location=0) out vec4 O0;layout(location=1) out vec4 O1;layout(location=2) out vec4 O2;
float hs(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1.,0.)),f.x),mix(hs(i+vec2(0.,1.)),hs(i+vec2(1.,1.)),f.x),f.y);}
vec2 pk(float x){x=clamp(x,0.,1.)*255.;return vec2(floor(x)/255.,fract(x));}
void main(){vec3 p=P,n=normalize(Nn);if(dot(n,p-uE)>0.)n=-n;float id=floor(Id+.5);vec3 al=vec3(.93,.94,.94);float gl=0.;
 if(id==12.){vec2 q=p.xz;vec2 c=floor(q),f=abs(fract(q)-.5);float g=max(f.x,f.y);float a=smoothstep(.455,.485,g);
  float h1=hs(c);al=mix(mix(vec3(.42,.56,.60),vec3(.52,.66,.69),h1),vec3(.86,.83,.76),step(.72,hs(c+7.)));al*=.94+.1*ns(p.xz*9.);al=mix(al,vec3(.40,.41,.40),a);
  vec2 s=sign(fract(q)-.5)*smoothstep(.42,.47,f)*(1.-a);n=normalize(n+vec3(s.x,0.,s.y)*.28);gl=a;}
 if(id==5.||id==15.){if(id==5.&&p.y<6.35){vec2 q=(n.z>.5?vec2(p.x,p.y):vec2(p.z,p.y))*vec2(.62,.9)+vec2(.5,.14);q.x+=.5*mod(floor(q.y),2.);vec2 f=abs(fract(q)-.5);float g=max(f.x,f.y);float a=smoothstep(.468,.486,g);
   al=mix(vec3(.90,.95,.94)*(.96+.06*hs(floor(q))),vec3(.68,.72,.71),a);vec2 s=sign(fract(q)-.5)*smoothstep(.43,.475,f)*(1.-a);n=normalize(n+(n.z>.5?vec3(s,0.):vec3(0.,s.y,s.x))*.22);}
  else if(id==5.){al=vec3(.98,.87,.70)*(.97+.05*ns(p.xy*14.));gl=1.;}else al=vec3(.97,.96,.92);}
 if(id==3.){float w=ns(vec2(p.z*7.,p.y*.55+ns(p.zy*vec2(1.2,.4))*2.));float w2=ns(vec2(p.z*38.,p.y*1.6));al=mix(vec3(.62,.38,.20),vec3(.80,.55,.32),w*.75+w2*.25);}
 if(id==2.||id==4.)al=id==4.?vec3(.86,.70,.40):vec3(.72,.75,.78);
 if(id==8.)al=vec3(.97,.955,.92);if(id==11.)al=vec3(.55,.80,.86);if(id==13.)al=vec3(.98,.97,.95)*(.95+.06*ns(p.xy*24.));
 vec3 q=n*uB;vec2 w=vec2(p.x/12.+.5,p.y/11.);if(id==3.||id==4.)w=vec2(p.z/8.+.5,p.y/14.);if(id==10.||id==14.||id==9.)w=vec2(atan(p.x,p.z)/6.2832+.5,(p.y-1.6)/2.6);if(id==11.)w=p.xz/3.2+.5;if(id==12.)w=p.xz/16.+.5;
 O0=vec4(sqrt(clamp(al,0.,1.)),1.);O1=vec4(pk(q.x*.5+.5),pk(q.y*.5+.5));O2=vec4(id/255.,clamp(w,0.,1.),gl);}`;
// 明るさ：光・影（光から見た奥ゆき）・すみの暗さ（まわりの奥ゆき）
const LIT = `#version 300 es
precision highp float;precision highp sampler2D;in vec2 v;out vec4 O;uniform sampler2D tC,tN,tM,tZd,tS;uniform mat3 uB,uLB;uniform vec3 uE,uJ,uL;uniform float uLF;
float zv(float d){return .200501/(2.*d-1.-1.005013);} // 奥ゆき→カメラからの z（負）
vec3 vp(vec2 u){float z=zv(texture(tZd,u).r);vec2 s=(u*2.-1.)*vec2(uJ.y,1.)/uJ.x;return vec3(s*-z,z);}
void main(){vec2 u=v*.5+.5;vec4 nn=texture(tN,u);float id=floor(texture(tM,u).r*255.+.5);vec3 al=texture(tC,u).rgb;al*=al;vec3 n;n.xy=vec2(nn.r+nn.g/255.,nn.b+nn.a/255.)*2.-1.;n.z=sqrt(max(0.,1.-dot(n.xy,n.xy)));
 vec3 q=vp(u),p=uE+uB*q,N=uB*n;vec3 L=normalize(uL-p);
 float ao=0.,wt=0.;float a0=6.2832*fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))));
 for(int i=0;i<96;i++){float k=(float(i)+.5)/96.,r=(i%2==0?.55:2.1)*sqrt(k)+.04,a=a0+float(i)*2.39996;vec2 o=vec2(cos(a),sin(a))*r*uJ.x/-q.z*vec2(1./uJ.y,1.)*.5;vec3 d=vp(clamp(u+o,.002,.998))-q;float l=length(d);ao+=max(0.,dot(d,n)/(l+.001)-.06)*smoothstep(r*2.6,r*.6,l);wt+=1.;}
 ao=clamp(1.-2.3*ao/wt,0.,1.);
 vec3 s=(p+N*.05-uL)*uLB;vec2 su=s.xy*uLF/-s.z*.5+.5;float sd=(-s.z*(30.+5.)/25.-2.*30.*5./25.)/-s.z*.5+.5,sh=0.;
 for(int i=0;i<40;i++){float r=sqrt((float(i)+.5)/40.)*.0085,a=a0+float(i)*2.39996;sh+=step(sd-.0016,texture(tS,su+vec2(cos(a),sin(a))*r).r);}sh=.2+.8*sh/40.;
 float df=clamp(dot(N,L),0.,1.);
 vec3 l=vec3(1.12,1.05,.94)*df*sh+vec3(.42,.47,.54)*(.55+.45*N.y)*ao+vec3(.24,.20,.16)*(.5-.5*N.y)*ao+vec3(.16)*ao*clamp(dot(n,normalize(-q)),0.,1.);
 if(id==10.||id==14.||id==11.)l=l*.80+vec3(.42,.43,.43)*(.35+.65*ao);
 if(id==8.)l+=vec3(.20,.21,.22)*clamp(-N.y,0.,1.);
 vec3 c=al*l*.78;if(id==2.||id==4.)c*=.6;O=vec4(sqrt(clamp(c,0.,1.)),1.);}`;
const SHD = `precision highp float;varying vec2 v;uniform sampler2D tC,tN,tM,tA,tD,tE,tZ,tP;uniform mat3 uB;uniform float uF,uA,uT,uFl,uUV,uOv,uPk;
vec3 env(vec3 d){vec3 c=mix(vec3(.30,.27,.24),vec3(.62,.66,.70),smoothstep(-.6,.7,d.y));
 if(d.y>.05){vec2 q=d.xz/d.y-vec2(-.35,.55);vec2 a=abs(q)-vec2(.62,.24);c+=vec3(2.6,2.5,2.3)*smoothstep(.09,-.05,max(a.x,a.y));}
 if(d.z>.05){vec2 q=d.xy/d.z-vec2(-.75,.42);vec2 a=abs(q)-vec2(.42,.52);float w=smoothstep(.05,-.04,max(a.x,a.y))*smoothstep(.02,.06,abs(q.x))*smoothstep(.02,.06,abs(q.y-.08));c+=vec3(1.5,1.75,2.)*w;}
 return c;}
void main(){vec2 uv=v*.5+.5;vec4 cc=texture2D(tC,uv),nn=texture2D(tN,uv),m=texture2D(tM,uv);float id=floor(m.r*255.+.5);
 vec3 c=cc.rgb*cc.rgb;vec3 n;n.xy=vec2(nn.r+nn.g/255.,nn.b+nn.a/255.)*2.-1.;n.z=sqrt(max(.0,1.-dot(n.xy,n.xy)));
 vec3 rd=normalize(vec3(v.x*uA,v.y,-uF));
 vec2 q=vec2(uv.x,1.-uv.y);vec4 z=texture2D(tZ,uv*vec2(1.7,1.9)),z2=texture2D(tZ,uv*vec2(2.7,2.97)+.37);
 vec2 w=q+(z.rg-.5)*.03;vec4 a=texture2D(tA,w),d=texture2D(tD,w),e=texture2D(tE,w);
 vec4 pd=texture2D(tP,vec2((id+.5)/16.,.5));if(uOv>.5){a=pd*(.12+1.5*smoothstep(.40,.60,z.r));d=vec4(0.);e=vec4(0.);}
 float metal=(id==2.||id==4.)?1.:0.;
 float gb=id==12.?.55:id==5.?(m.a>.5?.0:.75):id==3.?.4:id==13.?0.:id==15.?.35:1.;if(id==12.)gb*=1.-m.a;
 float fl=0.;vec2 nb=vec2(0.);
 // 水（たまり水・うず）
 if(id==11.){vec2 p=(m.gb-.5)*2.;p.y*=.8;float r=length(p),an=atan(p.y,p.x);float sp=uFl;
  float s1=texture2D(tZ,vec2(an*.4775+r*1.1-uT*1.5*sp,r*.6+uT*sp*.5)).r;float s2=texture2D(tZ,p*.30+uT*vec2(.012,.017)).r;float s3=texture2D(tZ,p*.38-uT*vec2(.015,.008)+.4).r;s1=mix(s2,s1,min(1.,sp*2.5));
  vec2 g=vec2(s1-.5,s3-.5);nb=g*(.30+.8*sp);c=mix(vec3(.86,.94,.95),vec3(.26,.58,.68),smoothstep(1.05,.15,r)*.85+.1)*(.45+.6*cc.g)*(.88+.24*smoothstep(.45,.62,s2*.5+s3*.5));c+=sp*vec3(.75,.85,.88)*smoothstep(.55,.8,s1)*.7;c*=1.-sp*.5*smoothstep(.45,.0,r);gb=2.6;}
 // 流れる水のすじ
 if(uFl>0.&&(id==10.||id==14.)){float s=texture2D(tZ,vec2(m.g*3.,m.b*.35+uT*.9)).r;fl=uFl*smoothstep(.36,.7,s);nb+=(s-.5)*vec2(.5,.7)*uFl;c=mix(c,vec3(.80,.90,.93),fl*.35);}
 // 汚れ（色とざらざら）
 float cov=0.;vec3 k;float t;
 t=smoothstep(.12,.62,a.g*1.25-(z.g-.4)*.5);k=c*vec3(1.,.80,.40);c=mix(c,k,t*.85);cov=max(cov,t*.55);
 t=smoothstep(.0,.36,a.r*1.35-z2.r*.55);k=vec3(.70,.55,.31)*(.55+.75*z2.g)*(.35+.9*cc.g);c=mix(c,k,t*.9);cov=max(cov,t);nb+=(z2.rg-.5)*t*.7;
 t=smoothstep(.05,.5,a.b*1.4-z2.r*.85);c=mix(c,c*.18+vec3(.02,.026,.024),t*.86);cov=max(cov,t*.8);
 t=smoothstep(.02,.5,d.r*1.3-z2.r*.6);c=mix(c,vec3(.83,.85,.84)*(.45+.6*cc.g),t*(.34+.4*z2.r));cov=max(cov,t*.85);
 t=smoothstep(.0,.55,a.a*1.4-z.g*.32);{float fb=1.-smoothstep(.0,.34,texture2D(tZ,uv*vec2(1.5,1.65)+.6).a),f2=1.-smoothstep(.0,.4,z2.a);k=mix(vec3(.33,.31,.31),vec3(.70,.68,.66),clamp(fb*.75+f2*.45+(z2.g-.5)*.5,0.,1.))*(.40+.75*cc.g);c=mix(c,k,t*(.72+.24*max(fb,f2)));}cov=max(cov,t);nb+=(z2.rg-.5)*t*.25;
 // きず
 {float s=smoothstep(.35,.9,e.g)*step(.62,texture2D(tZ,vec2(uv.x*1.3+uv.y*.4,uv.y*9.-uv.x*3.)).a);c*=1.-.28*s;cov=max(cov,s*.8);}
 // ぬれ・しずく
 float wt=d.a;{float s=smoothstep(.60,.70,z2.b)*wt;nb+=(z2.rg-.5)*s*.22;}
 // 洗剤の液
 float dt=clamp(d.g*1.2,0.,1.);{float s=smoothstep(.12,.5,dt+(z.r-.5)*.4);vec3 tc=mix(mix(vec3(.55,.86,.62),vec3(.52,.74,.98),e.b),vec3(.98,.90,.45),e.a);c=mix(c,c*tc,s*.72);nb+=(z.rg-.5)*s*.34;gb=max(gb,s*1.1);cov*=1.-s*.5;}
 n=normalize(n+vec3(nb,0.));
 // 泡
 float fo=0.;vec3 fn=n;{vec4 b1=texture2D(tZ,uv*vec2(5.5,6.05)+vec2(0.,uT*.004)),b2=texture2D(tZ,uv*vec2(11.,12.1)+.21);float hh=b1.b*.6+b2.b*.4;fo=smoothstep(.06,.34,d.b*1.35-.30*(1.-hh));
  c=mix(c,vec3(.90,.95,.97)*(.46+.55*hh)*(.62+.45*cc.g),fo*.95);fn=normalize(n+vec3((b1.rg-.5)*.8,0.));}
 float ndv=clamp(dot(n,-rd),0.,1.);vec3 r=uB*reflect(rd,n);float F=.055+.955*pow(1.-ndv,5.);
 float g=gb*(1.-cov)*(1.-fo);vec3 en=env(r);if(metal>.5)en=mix(en*vec3(.62,.65,.70),en*1.35,smoothstep(-.12,.10,r.y+.10*sin(r.x*3.)));
 if(metal>.5){vec3 mt=id==4.?vec3(1.,.80,.46):vec3(.88,.91,.94);c=mix(c,en*mt*(.42+.75*cc.g),1.-cov*.85*(1.-.0)-fo*.9*(1.-cov*.85));}
 else c+=en*min(F*1.35,.8)*g*(1.+uPk*.6)*(id==14.||id==10.?.6:1.)*(.35+.75*cc.g);
 c+=en*F*wt*.45*(1.-fo)*(.3+.7*cc.g);
 // いろのついた泡のてかり
 if(fo>.01){vec3 r2=reflect(rd,fn);float s=pow(clamp(r2.y*.5+r2.z*.3+.35,0.,1.),14.);c+=fo*s*vec3(.6,.62,.66);}
 // 見えないものが見えるライト
 if(uUV>0.){float gm=uOv>.5?pd.a*.0:e.r;float sp=smoothstep(.02,.5,gm*1.35-z2.g*.55)*(.45+.9*z2.r)+gm*.35;vec3 u=c*vec3(.16,.10,.42)+vec3(.012,.006,.05);u+=vec3(.25,1.,.62)*sp*1.05;c=mix(c,u,uUV);}
 c=c*(1.+c*.12);c=pow(clamp(c,0.,1.),vec3(.4545));float vg=dot(v,v);c*=1.-.09*vg;gl_FragColor=vec4(c,1.);}`;
const FXA = `precision mediump float;varying vec2 v;uniform sampler2D tC;uniform vec2 uR;float L(vec3 c){return dot(c,vec3(.3,.59,.11));}
void main(){vec2 u=v*.5+.5;vec3 m=texture2D(tC,u).rgb;float a=L(texture2D(tC,u+vec2(-1.,-1.)*uR).rgb),b=L(texture2D(tC,u+vec2(1.,-1.)*uR).rgb),c=L(texture2D(tC,u+vec2(-1.,1.)*uR).rgb),d=L(texture2D(tC,u+vec2(1.,1.)*uR).rgb),M=L(m);
 float lo=min(M,min(min(a,b),min(c,d))),hi=max(M,max(max(a,b),max(c,d)));if(hi-lo<.06){gl_FragColor=vec4(m,1.);return;}
 vec2 D=vec2(-((a+b)-(c+d)),(a+c)-(b+d));float k=1./(min(abs(D.x),abs(D.y))+max((a+b+c+d)*.03,.008));D=clamp(D*k,-6.,6.)*uR;
 vec3 A=.5*(texture2D(tC,u-D/6.).rgb+texture2D(tC,u+D/6.).rgb),B=A*.5+.25*(texture2D(tC,u-D*.5).rgb+texture2D(tC,u+D*.5).rgb);float lb=L(B);gl_FragColor=vec4(lb<lo||lb>hi?A:B,1.);}`;
// 見る場所（カメラ）
const CAM = [
  { e: [-1.0, 10.2, 13.2], t: [-.2, 5.1, -1.2], f: 1.95 },   // 全体
  { e: [-2.6, 11.0, 2.0], t: [-3.65, 7.75, -2.3], f: 1.75 }, // 手洗い
  { e: [-.9, 10.0, 1.3], t: [4.5, 8.7, -.45], f: 1.75 },     // ドア
  { e: [.9, 9.6, 5.6], t: [0, 5.0, -1.35], f: 1.7 },         // タンクと便座
  { e: [0, 3.2, 1.55], t: [0, 2.62, -1.6], f: .86 },         // 便器の中
  { e: [2.6, 6.2, 6.6], t: [.5, .9, 1.0], f: 1.75 },         // ゆか
];
const GW = 100, GH = 110, ASP = GW / GH;
class Gfx {
  constructor(cv) {
    const gl = this.gl = cv.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'high-performance' }); if (!gl) throw new Error('no webgl');
    this.cv = cv; this.pG = this.prog(GEO, VM); this.pL = this.prog(LIT, VS3); this.pS = this.prog(SHD); this.pF = this.prog(FXA);
    const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    const R = room(); this.vao = gl.createVertexArray(); gl.bindVertexArray(this.vao); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, R.v, gl.STATIC_DRAW); [[1, 3, 0], [2, 3, 12], [3, 1, 24]].forEach(([k, n, o]) => { gl.enableVertexAttribArray(k); gl.vertexAttribPointer(k, n, gl.FLOAT, false, 28, o); }); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, R.i, gl.STATIC_DRAW); this.ni = R.i.length; gl.bindVertexArray(null); this.shadow();
    this.g = {}; this.masks = {}; this.d = [0, 1, 2].map(() => this.tex(GW, GH, null, true)); this.buf = [0, 1, 2].map(() => new Uint8Array(GW * GH * 4));
    this.pd = this.tex(16, 1, null, false); this.pb = new Uint8Array(64); this.noise(); this.size();
  }
  prog(fs, vs) {
    const gl = this.gl, p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, vs || VS], [gl.FRAGMENT_SHADER, fs]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS) && !gl.isContextLost()) throw new Error(gl.getShaderInfoLog(h)); gl.attachShader(p, h); }
    ['a', 'aP', 'aN', 'aI'].forEach((n, i) => gl.bindAttribLocation(p, i, n)); gl.linkProgram(p); const u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS) || 0; for (let i = 0; i < n; i++) { const nm = gl.getActiveUniform(p, i).name; u[nm] = gl.getUniformLocation(p, nm); } return { p, u };
  }
  tex(w, h, data, lin, rep) { const gl = this.gl, t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, data); const f = lin ? gl.LINEAR : gl.NEAREST, r = rep ? gl.REPEAT : gl.CLAMP_TO_EDGE; gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, f); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, f); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, r); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, r); return t; }
  target(w, h, lin) { const gl = this.gl, t = this.tex(w, h, null, lin), f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return { t, f, w, h }; }
  noise() { // R:もや G:こまかいもや B:泡の丸み A:せんい
    const N = 256, d = new Uint8Array(N * N * 4); let s = 7; const R = () => (s = (s * 16807) % 2147483647) / 2147483647;
    const lat = n => { const g = new Float32Array(n * n); for (let i = 0; i < g.length; i++) g[i] = R(); return (x, y) => { const X = x * n / N, Y = y * n / N, i = X | 0, j = Y | 0; let u = X - i, v = Y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); const a = (p, q) => g[(q % n) * n + p % n]; return (a(i, j) * (1 - u) + a(i + 1, j) * u) * (1 - v) + (a(i, j + 1) * (1 - u) + a(i + 1, j + 1) * u) * v; }; };
    const A = [8, 16, 32, 64].map(lat), B = [32, 64, 128].map(lat), C = [14, 20].map(lat), M = 18, P = []; for (let i = 0; i < M * M; i++) P.push([R(), R(), .35 + .4 * R()]);
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const k = (y * N + x) * 4; d[k] = 255 * (A[0](x, y) * .42 + A[1](x, y) * .3 + A[2](x, y) * .18 + A[3](x, y) * .1); d[k + 1] = 255 * (B[0](x, y) * .45 + B[1](x, y) * .33 + B[2](x, y) * .22);
      const X = x * M / N, Y = y * M / N, ci = X | 0, cj = Y | 0; let h = 0; for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++) { const a = ci + i, b = cj + j, q = P[((b + M) % M) * M + (a + M) % M], r = Math.hypot(a + q[0] - X, b + q[1] - Y) / (q[2] * 1.5); if (r < 1) h = Math.max(h, Math.sqrt(1 - r * r) * (.55 + q[2] * .6)); } d[k + 2] = 255 * Math.min(1, h);
      const f = Math.min(Math.abs(C[0](x, y) - .5), Math.abs(C[1](x, y) - .5) * 1.1); d[k + 3] = 255 * Math.min(1, f * 7);
    }
    this.z = this.tex(N, N, d, true, true); this.gl.generateMipmap(this.gl.TEXTURE_2D); this.gl.texParameteri(this.gl.TEXTURE_2D, this.gl.TEXTURE_MIN_FILTER, this.gl.LINEAR_MIPMAP_LINEAR);
  }
  size() { const r = this.cv.getBoundingClientRect(), k = Math.min(2, devicePixelRatio || 1) * (this.q || 1), w = Math.max(200, Math.min(900, Math.round(r.width * k))), h = Math.round(w / ASP); if (w === this.w) return false; this.w = this.cv.width = w; this.h = this.cv.height = h; const gl = this.gl; for (const i in this.g) this.g[i].forEach(o => { gl.deleteTexture(o.t); if (o.f) gl.deleteFramebuffer(o.f); }); this.g = {}; if (this.sc) { gl.deleteTexture(this.sc.t); gl.deleteFramebuffer(this.sc.f); } this.sc = this.target(w, h, true); return true; }
  cam(i, k0) { const c = k0 || CAM[i], s = (a, b) => a.map((x, k) => x - b[k]), nz = a => { const l = Math.hypot(...a); return a.map(x => x / l); }, cr = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; const z = nz(s(c.e, c.t)), x = nz(cr([0, 1, 0], z)), y = cr(z, x); return { e: c.e, f: c.f, B: [...x, ...y, ...z] }; }
  depth(w, h) { const gl = this.gl, t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.DEPTH_COMPONENT24, w, h, 0, gl.DEPTH_COMPONENT, gl.UNSIGNED_INT, null); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); return t; }
  mesh(P, c, w, h) { const gl = this.gl; gl.viewport(0, 0, w, h); gl.useProgram(P.p); gl.uniform3fv(P.u.uE, c.e); gl.uniformMatrix3fv(P.u.uB, false, c.B); gl.uniform3f(P.u.uJ, c.f, ASP, 0); gl.enable(gl.DEPTH_TEST); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.bindVertexArray(this.vao); gl.drawElements(gl.TRIANGLES, this.ni, gl.UNSIGNED_INT, 0); gl.bindVertexArray(null); gl.disable(gl.DEPTH_TEST); }
  shadow() { // 光から見た奥ゆき
    const gl = this.gl, S = 2048, c = this.cam(0, { e: [-1.2, 17, 9], t: [0, 3, -1], f: 2 }), P = this.prog('#version 300 es\nprecision lowp float;out vec4 O;void main(){O=vec4(1.);}', VM.replace('q.x*uJ.x/uJ.y', 'q.x*uJ.x').replace('-q.z*1.005013-.200501', '-q.z*1.4-12.')); this.lt = c; this.ls = this.depth(S, S); const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, this.ls, 0); gl.drawBuffers([gl.NONE]); this.mesh(P, c, S, S); gl.deleteFramebuffer(f); }
  gbuf(i, w, h) { const gl = this.gl, T = [0, 1, 2].map(() => this.tex(w, h, null, false)), z = this.depth(w, h), f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); T.forEach((t, k) => gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0 + k, gl.TEXTURE_2D, t, 0)); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, z, 0); gl.drawBuffers([0, 1, 2].map(k => gl.COLOR_ATTACHMENT0 + k)); this.mesh(this.pG, this.cam(i), w, h); return { T, z, f }; }
  view(i) {
    if (this.g[i]) return this.g[i]; const gl = this.gl, w = this.w, h = this.h, b = this.gbuf(i, w, h), o = this.target(w, h, false), P = this.pL, c = this.cam(i); gl.bindFramebuffer(gl.FRAMEBUFFER, o.f); gl.viewport(0, 0, w, h); gl.useProgram(P.p); [['tC', b.T[0]], ['tN', b.T[1]], ['tM', b.T[2]], ['tZd', b.z], ['tS', this.ls]].forEach(([n, t], k) => { gl.activeTexture(gl.TEXTURE0 + k); gl.bindTexture(gl.TEXTURE_2D, t); gl.uniform1i(P.u[n], k); });
    gl.uniformMatrix3fv(P.u.uB, false, c.B); gl.uniform3fv(P.u.uE, c.e); gl.uniform3f(P.u.uJ, c.f, ASP, 0); gl.uniformMatrix3fv(P.u.uLB, false, this.lt.B); gl.uniform3fv(P.u.uL, this.lt.e); gl.uniform1f(P.u.uLF, this.lt.f); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.deleteTexture(b.T[0]); gl.deleteTexture(b.z); gl.deleteFramebuffer(b.f); return this.g[i] = [o, { t: b.T[1] }, { t: b.T[2] }]; }
  mask(i) { // 計算用のあらい表：場所の番号・u・v
    if (this.masks[i]) return this.masks[i]; const gl = this.gl, o = this.gbuf(i, GW, GH), d = new Uint8Array(GW * GH * 4); gl.readBuffer(gl.COLOR_ATTACHMENT2); gl.readPixels(0, 0, GW, GH, gl.RGBA, gl.UNSIGNED_BYTE, d); o.T.forEach(t => gl.deleteTexture(t)); gl.deleteTexture(o.z); gl.deleteFramebuffer(o.f);
    const N = GW * GH, m = { id: new Uint8Array(N), u: new Float32Array(N), v: new Float32Array(N) }; for (let y = 0; y < GH; y++) for (let x = 0; x < GW; x++) { const a = (y * GW + x), b = ((GH - 1 - y) * GW + x) * 4; m.id[a] = d[b]; m.u[a] = d[b + 1] / 255; m.v[a] = d[b + 2] / 255; } return this.masks[i] = m;
  }
  upload(V) { const gl = this.gl, [A, D, E] = this.buf, N = GW * GH, b = x => x <= 0 ? 0 : x >= 1 ? 255 : x * 255; for (let i = 0, k = 0; i < N; i++, k += 4) { A[k] = b(V.T[0][i]); A[k + 1] = b(V.T[1][i]); A[k + 2] = b(V.T[2][i]); A[k + 3] = b(V.T[3][i]); const d = V.D[0][i] + V.D[1][i] + V.D[2][i]; D[k] = b(V.T[4][i]); D[k + 1] = b(d); D[k + 2] = b(V.foam[i]); D[k + 3] = b(V.wet[i]); E[k] = b(V.germ[i]); E[k + 1] = b(V.scr[i]); E[k + 2] = d > .01 ? b(V.D[1][i] / d) : 0; E[k + 3] = d > .01 ? b(V.D[2][i] / d) : 0; }
    this.buf.forEach((q, j) => { gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.d[j]); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, GW, GH, gl.RGBA, gl.UNSIGNED_BYTE, q); }); }
  draw(i, o) {
    const gl = this.gl, g = this.view(i), P = this.pS, c = this.cam(i); if (o.pd) { this.pb.set(o.pd); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.pd); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 16, 1, gl.RGBA, gl.UNSIGNED_BYTE, this.pb); }
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.sc.f); gl.viewport(0, 0, this.w, this.h); gl.useProgram(P.p);
    [['tC', g[0].t], ['tN', g[1].t], ['tM', g[2].t], ['tA', this.d[0]], ['tD', this.d[1]], ['tE', this.d[2]], ['tZ', this.z], ['tP', this.pd]].forEach(([n, t], k) => { gl.activeTexture(gl.TEXTURE0 + k); gl.bindTexture(gl.TEXTURE_2D, t); gl.uniform1i(P.u[n], k); });
    gl.uniformMatrix3fv(P.u.uB, false, c.B); gl.uniform1f(P.u.uF, c.f); gl.uniform1f(P.u.uA, ASP); gl.uniform1f(P.u.uT, o.t || 0); gl.uniform1f(P.u.uFl, o.fl || 0); gl.uniform1f(P.u.uUV, o.uv || 0); gl.uniform1f(P.u.uOv, i ? 0 : 1); gl.uniform1f(P.u.uPk, o.pk || 0); gl.drawArrays(gl.TRIANGLES, 0, 3);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, this.w, this.h); gl.useProgram(this.pF.p); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.sc.t); gl.uniform1i(this.pF.u.tC, 0); gl.uniform2f(this.pF.u.uR, 1 / this.w, 1 / this.h); gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
}

"""

SIM = r"""
/* ===== 汚れの計算（GW×GH の表。1ますごとに、厚み・洗剤・泡・ぬれ・菌・きず） ===== */
const DN = ['尿石', '黄ばみ・手あか', '黒ずみ', 'ほこり', '水あか'], TN = { brush: 'ブラシ', cloth: 'ふきん', paper: 'ペーパー' }, SN = ['中性洗剤', '酸性の洗剤', '塩素系の洗剤'];
const VN = ['', '手洗い', 'ドア・かべ', 'タンク・便座', '便器の中', 'ゆか'];
const C = __K__;
const seedR = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const N = GW * GH, F32 = () => new Float32Array(N), cl = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
function field(R, n) { // なめらかな でこぼこ（0〜1）
  const m = Math.ceil(n * 1.1) + 2, g = Array.from({ length: (n + 2) * (m + 2) }, R), o = F32(); for (let y = 0; y < GH; y++) for (let x = 0; x < GW; x++) { const X = x / GW * n, Y = y / GH * n * 1.1, i = X | 0, j = Y | 0; let u = X - i, v = Y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); const a = (p, q) => g[q * (n + 2) + p]; o[y * GW + x] = (a(i, j) * (1 - u) + a(i + 1, j) * u) * (1 - v) + (a(i, j + 1) * (1 - u) + a(i + 1, j + 1) * u) * v; } return o; }
class Place {
  constructor(vi, mask, heavy, R) {
    this.vi = vi; this.m = mask; this.T = [0, 1, 2, 3, 4].map(F32); this.L = [0, 1, 2, 3, 4].map(F32); this.D = [0, 1, 2].map(F32); this.foam = F32(); this.wet = F32(); this.germ = F32(); this.scr = F32(); this.ang = F32().fill(9); this.rz = null;
    const a = field(R, 5), b = field(R, 11), c = field(R, 23), id = mask.id, u = mask.u, v = mask.v, T = this.T, s = (x, p, q) => cl((x - p) / (q - p)), H = heavy;
    const dr = Array.from({ length: 6 }, () => [.36 + .28 * R(), .012 + .02 * R(), .5 + .5 * R()]);   // たれたあと
    for (let i = 0; i < N; i++) {
      const k = id[i], n = a[i] * .55 + b[i] * .3 + c[i] * .15, y = (i / GW | 0) / GH, x = i % GW / GW;
      if (vi === 1) { if (k === 1) { T[4][i] = s(n, .34, .62) * .85 * H; T[2][i] = s(b[i] * .5 + c[i] * .2 + (1 - Math.hypot((x - .5) * 2.3, (y - .60) * 3.4)) * .55, .56, .85) * .85 * H; } if (k === 2) T[4][i] = s(n, .3, .6) * .6 * H; if (k === 5 || k === 15) T[3][i] = s(n + (k === 15 ? .25 : 0), .5, .8) * .7 * H; }
      if (vi === 2) { if (k === 3 || k === 4) { const r = Math.hypot((x - .5) * 1.15, y - .5); T[1][i] = s(n + .42 - r * 1.25, .44, .72) * .8 * H; T[2][i] = s(c[i] * .6 + a[i] * .4 - r * .3, .55, .75) * .55 * H; } if (k === 3) T[3][i] = s(b[i] * .6 + (1 - y) * .5, .66, .95) * .6 * H; if (k === 5 || k === 15) T[3][i] = s(n + (k === 15 ? .3 : 0), .5, .78) * .7 * H; }
      if (vi === 3) { if (k === 6) T[3][i] = s(n + (v[i] > .665 ? .42 : 0), .52, .82) * .95 * H; if (k === 8) { T[1][i] = s(n, .42, .66) * .8 * H; T[2][i] = s(c[i], .72, .9) * .5 * H; } if (k === 5 || k === 15) T[3][i] = s(n + (k === 15 ? .3 : 0), .5, .8) * .6 * H; if (k === 9) T[1][i] = s(n, .52, .78) * .6 * H; if (k === 2) T[4][i] = s(n, .4, .7) * .5 * H; }
      if (vi === 4) { if (k === 14) T[0][i] = s(n, .24, .52) * H; if (k === 10) { const h = v[i]; T[0][i] = Math.max(s(h + n * .5, .92, 1.12), s(n * .8 + .3 - Math.abs(h - .2) * 2.6, .42, .62) * .9) * H; T[2][i] = s(n * .7 + .5 - Math.abs(h - .17) * 6, .52, .8) * .95 * H; let q = 0; for (const d of dr) { let w = Math.abs(u[i] - (d[0] < .5 ? d[0] - .36 : d[0] + .36)); w = Math.min(w, 1 - w); q = Math.max(q, s(d[1] * (1.3 + b[i]) - w, 0, .02) * d[2]); } T[1][i] = Math.max(s(n, .5, .72) * .7, q * .8) * H; } if (k === 9) T[1][i] = s(n, .5, .75) * .6 * H; }
      if (vi === 5) { if (k === 12) { T[3][i] = s(n, .46, .74) * .9 * H; T[2][i] = s(c[i] * .5 + a[i] * .5, .5, .72) * .7 * H; const r = Math.hypot(x - .44, (y - .62) * 1.2); T[1][i] = s(b[i] * .6 + .5 - r, .5, .72) * .75 * H; } if (k === 9) T[1][i] = s(n + (y - .5) * .4, .5, .75) * .6 * H; }
      let t = 0; for (let j = 0; j < 5; j++) { T[j][i] = cl(T[j][i]); t += T[j][i]; } if (t > 1.15) for (let j = 0; j < 5; j++) T[j][i] *= 1.15 / t;
      const g = C.GERM[k] || 0; this.germ[i] = g * cl(.35 + 1.1 * (b[i] - .25)) ;
    }
    this.ok = new Uint8Array(N); for (let i = 0; i < N; i++) this.ok[i] = C.GERM[id[i]] !== undefined && id[i] !== 11 ? 1 : 0;
    this.T0 = this.sum(); this.g0 = this.gsum(); this.k0 = T.map(t => t.reduce((p, q) => p + q, 0)); this.tiles = []; for (let y = 0; y < 11; y++) for (let x = 0; x < 10; x++) { const s0 = this.tile(x, y); this.tiles.push(s0 > 6 ? s0 : 0); }
  }
  sum() { let s = 0; for (const t of this.T) for (let i = 0; i < N; i++) s += t[i]; return s; }
  gsum() { let s = 0; for (let i = 0; i < N; i++) s += this.germ[i]; return s; }
  tile(x, y) { let s = 0; for (const t of this.T) for (let j = 0; j < 10; j++) for (let i = 0; i < 10; i++) s += t[(y * 10 + j) * GW + x * 10 + i]; return s; }
  clean() { return cl(1 - this.sum() / (this.T0 || 1)); }
  left() { let s = 0; for (const d of this.D) for (let i = 0; i < N; i++) s += d[i]; for (let i = 0; i < N; i++) s += this.foam[i]; return s / N; }
  scratch() { let s = 0; for (let i = 0; i < N; i++) s += this.scr[i]; return s / N; }
  soft() { // 洗剤がついている汚れの、ゆるみぐあい（0〜1）
    let a = 0, b = 0; for (const k of [0, 1, 2, 4]) for (let i = 0; i < N; i++) { const t = this.T[k][i]; if (t > .05 && this.D[0][i] + this.D[1][i] + this.D[2][i] > .05) { a += t * this.L[k][i]; b += t; } } return b > 12 ? a / b : -1; }
  spray(x, y, s, dt) { const R = C.SPR; let hit = 0, no = 0; for (let j = Math.max(0, y - R | 0); j <= Math.min(GH - 1, y + R); j++) for (let i = Math.max(0, x - R | 0); i <= Math.min(GW - 1, x + R); i++) { const r = Math.hypot(i - x, j - y) / R; if (r > 1) continue; const q = j * GW + i, id = this.m.id[q]; if (!this.ok[q]) continue; if (s > 0 && !C.CERA.includes(id)) { no++; continue; } hit++; const a = (1 - r * r) * dt * C.SPQ; this.D[s][q] = Math.min(1, this.D[s][q] + a); this.wet[q] = Math.min(1, this.wet[q] + a); if (s === 0) this.foam[q] = Math.min(.5, this.foam[q] + a * .12); } return hit ? 1 : no ? -1 : 0; }
  soak(dt) { // つけて待つ：洗剤が汚れをゆるめる。酸は、尿石と水あかを少しずつとかす
    const { T, L, D, foam, wet } = this; for (let i = 0; i < N; i++) {
      const a = D[0][i], b = D[1][i], c = D[2][i], d = a + b + c;
      if (d > .01) {
        for (let k = 0; k < 5; k++) if (T[k][i] > 0) { const E = C.EFF[k], e = Math.max(E[0] * Math.min(1, a * 2.2), E[1] * Math.min(1, b * 2.2), E[2] * Math.min(1, c * 2.2)); if (e > 0) { L[k][i] += (1 - L[k][i]) * (1 - Math.exp(-e * dt / C.TAU[k])); if (b > .02 && (k === 0 || k === 4)) { T[k][i] = Math.max(0, T[k][i] - e * dt * C.ETCH); if (T[k][i] > .1 && foam[i] < .3) foam[i] += dt * .05; } } }
        const q = Math.exp(-dt / C.DRY); D[0][i] *= q; D[1][i] *= q; D[2][i] *= q;
        const w = i + GW; if (w < N && this.ok[w]) { const s = 1 - Math.exp(-dt * .09); for (let k = 0; k < 3; k++) { const m = D[k][i] * s; if (D[k][w] + m < 1) { D[k][i] -= m; D[k][w] += m; } } }
      }
      if (foam[i] > 0) foam[i] = Math.max(0, foam[i] - dt * .012); if (wet[i] > 0) wet[i] = Math.max(0, wet[i] - dt * .03);
    }
  }
  rub(x0, y0, x1, y1, tool, F) { // こする：道具の相性×ゆるみ×力×動かした長さ×向き
    const K = C.TOOL[tool.n], R = K.r, dx = x1 - x0, dy = y1 - y0, len = Math.hypot(dx, dy); if (len < .05) return { d: 0, c: 0 }; const an = Math.atan2(dy, dx), st = Math.max(1, Math.ceil(len / (R * .5))), l = len / st; let got = 0, cnt = 0, pick = 0, put = 0, foamy = 0; const dull = 1 - .6 * tool.load, fo = [.6, 1, 1.45][F];
    for (let s = 1; s <= st; s++) {
      const cx = x0 + dx * s / st, cy = y0 + dy * s / st; for (let j = Math.max(0, cy - R | 0); j <= Math.min(GH - 1, cy + R); j++) for (let i = Math.max(0, cx - R | 0); i <= Math.min(GW - 1, cx + R); i++) {
        const r = Math.hypot(i - cx, j - cy) / R; if (r > 1) continue; const q = j * GW + i; if (!this.ok[q]) continue; cnt++; const a = (1 - r * r * .7) * l * fo * C.RUB, det = this.D[0][q] + this.D[1][q] + this.D[2][q], wt = this.wet[q] + det; let turn = Math.abs(Math.sin(an - this.ang[q])), back = Math.cos(an - this.ang[q]) < -.3; if (this.ang[q] === 9) { turn = 0; back = false; }
        for (let k = 0; k < 5; k++) { const t = this.T[k][q]; if (t <= 0) continue; let h = C.HARD[k] + (1 - C.HARD[k]) * this.L[k][q]; if (k === 3) h = wt > .25 ? .3 : back ? .5 : 1; else h *= 1 + .7 * turn; const d = Math.min(t, a * K.k[k] * h * dull); this.T[k][q] = t - d; got += d; }
        if (det > .03) { this.foam[q] = Math.min(1, this.foam[q] + a * 1.1 * Math.min(1, det * 2)); foamy++; }
        const g = this.germ[q], o = g * Math.min(1, a * 1.6), p = tool.germ * Math.min(1, a * 1.3) * .5 * (1 - g); this.germ[q] = cl(g - o + p); pick += o; put += p;
        const id = this.m.id[q]; if ((id === 8 && tool.n === 'paper' && wt < .12) || (F === 2 && tool.n === 'brush' && C.SOFT.includes(id))) this.scr[q] = Math.min(1, this.scr[q] + a * .3); if (tool.n === 'cloth') this.wet[q] = Math.max(this.wet[q], .22);
        if (s === st) this.ang[q] = an;
      }
    }
    tool.load = cl(tool.load + got * K.fill); tool.germ = cl(tool.germ + (pick * 1.0 - put) * C.PICK); return { d: got, c: cnt, foam: foamy, put };
  }
  rinse() { if (!this.rz) this.rz = { y: 0 }; }
  stepRinse(dt) { if (!this.rz) return false; const a = this.rz.y | 0; this.rz.y += dt * GH / C.RINSE; const b = Math.min(GH, this.rz.y | 0); for (let q = a * GW; q < b * GW; q++) { if (!this.ok[q]) continue; this.foam[q] = 0; for (const d of this.D) d[q] = 0; this.wet[q] = 1; for (let k = 0; k < 5; k++) { this.T[k][q] *= 1 - .45 * this.L[k][q]; this.L[k][q] *= .8; } this.germ[q] *= .5; } if (b >= GH) { this.rz = null; return true; } return false; }
}
const newTool = n => ({ n, load: 0, germ: n === 'brush' ? .3 : 0 });
/* 実験：クエン酸が方解石（炭酸カルシウム）をとかす速さ */
const CH = __CH__;
function hion(c, ca) { let a = -9, b = 0; const [K1, K2, K3] = CH.K; for (let i = 0; i < 44; i++) { const m = (a + b) / 2, H = 10 ** m, D = H * H * H + K1 * H * H + K1 * K2 * H + K1 * K2 * K3; c * (K1 * H * H + 2 * K1 * K2 * H + 3 * K1 * K2 * K3) / D - H - 2 * ca > 0 ? a = m : b = m; } return 10 ** ((a + b) / 2); }
function dissolve(c, rubs, min = CH.TMAX) { // 1秒ずつ。{h:厚みμm, pH}
  let h = CH.H0 * 1e-6, n = 0; const out = [], S = min * 60, at = Array.from({ length: rubs }, (_, i) => (i + 1) * S / (rubs + 1)); for (let t = 0; t <= S; t++) {
    const H = hion(c, n / CH.FILM / 1000), d = at.some(q => t >= q && t < q + CH.RUBT) ? CH.D1 : CH.D0, kd = CH.DH / (d * 1e-6), ks = CH.KS / 1000, r = h > 0 ? ks * kd / (kd + 2 * ks) * H * 1000 : 0; if (t % 10 === 0) out.push({ t: t / 60, h: h * 1e6, pH: -Math.log10(H) }); const m = Math.min(h, r * CH.VM); h -= m; n += m / CH.VM; } return out; }

"""

ART = r"""
/* ===== 道具の絵（Canvas 2D） ===== */
const TINT = ['#59b27a', '#3f8fd8', '#e0b400'];
function lg(c, x0, y0, x1, y1, ...s) { const g = c.createLinearGradient(x0, y0, x1, y1); s.forEach((q, i) => g.addColorStop(i / (s.length - 1), q)); return g; }
function rg(c, x, y, r, x2, y2, ...s) { const g = c.createRadialGradient(x, y, 0, x2, y2, r); s.forEach((q, i) => g.addColorStop(i / (s.length - 1), q)); return g; }
function glove(c, s) { // ゴム手袋（手のひらを下にして、おさえる形）
  c.save(); c.scale(s, s); c.fillStyle = lg(c, 20, -60, 95, -20, '#ffb9c4', '#f07c92', '#c9506b'); c.beginPath(); c.moveTo(34, -10); c.bezierCurveTo(60, 8, 78, -4, 104, -38); c.lineTo(76, -74); c.bezierCurveTo(48, -60, 36, -48, 24, -30); c.closePath(); c.fill();
  c.fillStyle = lg(c, 80, -80, 118, -40, '#ffd3da', '#e8748b', '#b8455f'); c.beginPath(); c.moveTo(72, -72); c.quadraticCurveTo(80, -84, 90, -80); c.lineTo(114, -46); c.quadraticCurveTo(116, -34, 104, -34); c.closePath(); c.fill();
  for (let i = 0; i < 4; i++) { c.save(); c.translate(20 + i * 9.5, -30 + i * 9); c.rotate(-.62 + i * .05); const L = [30, 34, 33, 26][i]; c.fillStyle = lg(c, 0, -7, 0, 8, '#ffd0d8', '#f28ba0', '#c4506a'); c.beginPath(); c.roundRect(-L, -6.5, L + 14, 13, 6.5); c.fill(); c.fillStyle = 'rgba(255,255,255,.5)'; c.beginPath(); c.ellipse(-L * .45, -3, L * .34, 1.5, 0, 0, 7); c.fill(); c.restore(); }
  c.restore(); }
function sprite(c, k, o) { // 先っぽ（面にふれる所）が (0,0)
  const s = o.s || 1, w = o.w || 0, ld = o.load || 0; c.save(); c.scale(s, s);
  c.save(); c.globalAlpha = .28; c.fillStyle = '#0c1d22'; c.beginPath(); c.ellipse(6, 9, 34, 17, 0, 0, 7); c.fill(); c.restore();
  if (k === 'brush') {
    c.save(); c.rotate(o.a || 0); c.strokeStyle = lg(c, 8, 0, 22, 0, '#2c8f8a', '#b9f0e6', '#2c9a92', '#176a66'); c.lineCap = 'round'; c.lineWidth = 11; c.beginPath(); c.moveTo(10, -14); c.quadraticCurveTo(26, -54, 74, -122); c.strokeStyle = lg(c, 20, -60, 40, -48, '#8fe6da', '#2fa79d', '#12605c'); c.stroke(); c.lineWidth = 2.5; c.strokeStyle = 'rgba(255,255,255,.65)'; c.beginPath(); c.moveTo(15, -30); c.quadraticCurveTo(27, -58, 68, -118); c.stroke();
    for (let L = 0; L < 3; L++) for (let i = 0; i < 46; i++) { const a = i / 46 * Math.PI * 2 + L * .3, r = 25 - L * 6, bx = Math.cos(a) * r * 1.12 - w * 5, by = Math.sin(a) * r * .74 + 2; c.strokeStyle = `hsl(${190 - ld * 140},${20 + ld * 14}%,${96 - L * 6 - ld * 34 - (i % 3) * 4}%)`; c.lineWidth = 2.4; c.beginPath(); c.moveTo(6 + Math.cos(a) * 9, -10 + Math.sin(a) * 5); c.quadraticCurveTo(Math.cos(a) * r * .8 + 3, Math.sin(a) * r * .4 - 5, bx, by); c.stroke(); }
    c.fillStyle = rg(c, 4, -14, 16, 7, -11, '#c9fbf1', '#37b0a5', '#17706a'); c.beginPath(); c.ellipse(7, -11, 13, 9, .5, 0, 7); c.fill(); c.restore();
  } else if (k === 'cloth') {
    const h = 204 - ld * 160, l = 74 - ld * 22; c.fillStyle = lg(c, -30, -26, 30, 26, `hsl(${h},72%,${l + 12}%)`, `hsl(${h},58%,${l - 6}%)`, `hsl(${h},50%,${l - 24}%)`); c.beginPath(); for (let i = 0; i <= 26; i++) { const a = i / 26 * Math.PI * 2, r = 34 + Math.sin(a * 5 + 1) * 4.5 + Math.sin(a * 3 + w * 3) * 3; const x = Math.cos(a) * r * 1.12 - w * 6 * Math.cos(a), y = Math.sin(a) * r * .74; i ? c.lineTo(x, y) : c.moveTo(x, y); } c.fill();
    c.strokeStyle = 'rgba(255,255,255,.55)'; c.lineWidth = 2; for (let i = 0; i < 4; i++) { c.beginPath(); c.moveTo(-28 + i * 7, -10 + i * 8); c.quadraticCurveTo(-8 + i * 4, -18 + i * 9 + w * 3, 14 + i * 6, -14 + i * 9); c.stroke(); } c.strokeStyle = 'rgba(20,50,80,.18)'; for (let i = 0; i < 4; i++) { c.beginPath(); c.moveTo(-28 + i * 7, -7 + i * 8); c.quadraticCurveTo(-8 + i * 4, -15 + i * 9 + w * 3, 14 + i * 6, -11 + i * 9); c.stroke(); } glove(c, .92);
  } else if (k === 'paper') {
    for (let i = 0; i < 9; i++) { const a = i * 2.4, r = 6 + i * 2.2, x = Math.cos(a) * r, y = Math.sin(a) * r * .7; c.fillStyle = `hsl(${40},${10 + ld * 20}%,${97 - (i % 4) * 5 - ld * 22}%)`; c.beginPath(); c.ellipse(x, y, 17, 11, a, 0, 7); c.fill(); c.strokeStyle = 'rgba(90,100,110,.16)'; c.lineWidth = 1.2; c.stroke(); } glove(c, .92);
  } else if (k[0] === 's') { // 洗剤のボトル（ラベルは液のなかまだけ）
    const t = TINT[+k[1]]; c.translate(46, -52); c.rotate(-.12); c.fillStyle = lg(c, -22, 0, 24, 0, '#ffffff', t, t, '#24333a'); c.globalAlpha = 1; c.beginPath(); c.roundRect(-20, 6, 42, 62, 11); c.fill(); c.fillStyle = 'rgba(255,255,255,.55)'; c.beginPath(); c.roundRect(-15, 12, 6, 48, 3); c.fill(); c.fillStyle = '#fffdf6'; c.beginPath(); c.roundRect(-13, 24, 30, 27, 5); c.fill(); c.fillStyle = '#26343a'; c.font = '900 17px "Hiragino Kaku Gothic ProN","Yu Gothic","Meiryo",sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(['中', '酸', '塩'][+k[1]], 2, 38);
    c.fillStyle = lg(c, -20, 0, 18, 0, '#ffffff', '#c9d4d8', '#7d8c92'); c.beginPath(); c.roundRect(-9, -6, 19, 14, 3); c.fill(); c.beginPath(); c.moveTo(-26, -19); c.lineTo(18, -21); c.lineTo(20, -6); c.lineTo(-8, -5); c.lineTo(-10, -9); c.lineTo(-26, -10); c.fill(); c.fillStyle = t; c.beginPath(); c.roundRect(-34, -20, 9, 11, 2); c.fill(); c.strokeStyle = '#6a787e'; c.lineWidth = 4; c.lineCap = 'round'; c.beginPath(); c.moveTo(-10, -4); c.quadraticCurveTo(-18 + (o.sq || 0) * 6, 4, -14 + (o.sq || 0) * 6, 12); c.stroke();
  }
  c.restore(); }
function person(c, x, y, s, t, sad) { // お客さん（終わりの画面）
  c.save(); c.translate(x, y + Math.sin(t * 2.2) * 2); c.scale(s, s); c.fillStyle = lg(c, -60, 0, 60, 0, '#ffd27a', '#f3a53a', '#c9761b'); c.beginPath(); c.moveTo(-64, 96); c.bezierCurveTo(-66, 34, -40, 18, -14, 14); c.lineTo(16, 14); c.bezierCurveTo(44, 18, 66, 34, 66, 96); c.fill();
  c.fillStyle = '#fff4dc'; c.beginPath(); c.moveTo(-14, 13); c.quadraticCurveTo(0, 34, 16, 13); c.lineTo(10, 4); c.lineTo(-9, 4); c.fill(); c.fillStyle = '#e2a07c'; c.beginPath(); c.roundRect(-11, -8, 22, 28, 9); c.fill();
  c.fillStyle = lg(c, -34, -60, 34, 0, '#ffdcc0', '#f6bd98', '#dd9672'); c.beginPath(); c.ellipse(0, -34, 33, 36, 0, 0, 7); c.fill(); c.beginPath(); c.ellipse(-33, -31, 6, 9, 0, 0, 7); c.ellipse(33, -31, 6, 9, 0, 0, 7); c.fill();
  c.fillStyle = lg(c, -30, -80, 30, -40, '#6b4632', '#3c2419'); c.beginPath(); c.moveTo(-35, -32); c.bezierCurveTo(-42, -86, 44, -90, 36, -30); c.bezierCurveTo(30, -48, 22, -54, 12, -55); c.bezierCurveTo(6, -48, -14, -46, -22, -52); c.bezierCurveTo(-28, -48, -32, -42, -35, -32); c.fill(); c.strokeStyle = 'rgba(255,220,180,.35)'; c.lineWidth = 3; c.beginPath(); c.arc(-4, -42, 30, 3.7, 4.8); c.stroke();
  const bl = (t % 3.4) < .12; for (const e of [-13, 13]) { c.fillStyle = '#2c1c16'; c.beginPath(); c.ellipse(e, -30, 4.4, bl ? .8 : 6, 0, 0, 7); c.fill(); if (!bl) { c.fillStyle = '#fff'; c.beginPath(); c.arc(e + 1.6, -32.5, 1.9, 0, 7); c.fill(); } } c.strokeStyle = '#4a2c20'; c.lineWidth = 2.6; c.lineCap = 'round'; for (const e of [-1, 1]) { c.beginPath(); c.moveTo(e * 19, -41 - (sad ? 0 : 2)); c.quadraticCurveTo(e * 13, -45 - (sad ? 1 : 3), e * 7, -42 - (sad ? 3 : 0)); c.stroke(); }
  c.fillStyle = 'rgba(240,110,100,.32)'; c.beginPath(); c.ellipse(-21, -19, 7, 4.5, 0, 0, 7); c.ellipse(21, -19, 7, 4.5, 0, 0, 7); c.fill(); if (sad) { c.beginPath(); c.moveTo(-7, -12); c.quadraticCurveTo(0, -15, 8, -11); c.stroke(); } else { c.fillStyle = '#a63c36'; c.beginPath(); c.moveTo(-11, -17); c.quadraticCurveTo(0, -15, 11, -17); c.quadraticCurveTo(8, -1, 0, -2); c.quadraticCurveTo(-8, -1, -11, -17); c.fill(); c.fillStyle = '#ff9d94'; c.beginPath(); c.ellipse(0, -5, 5, 2.6, 0, 0, 7); c.fill(); }
  c.restore(); }

"""

GAME = r"""
/* ===== 音 ===== */
const $ = i => document.getElementById(i), RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
const AU = { on: false, c: null };
function au() { if (AU.c) { AU.c.resume(); return; } const K = window.AudioContext || window.webkitAudioContext; if (!K) return; const c = AU.c = new K(), b = c.createBuffer(1, c.sampleRate * 2, c.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; AU.n = b; const s = c.createBufferSource(); s.buffer = b; s.loop = true; const f = AU.f = c.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 1800; f.Q.value = .8; const g = AU.g = c.createGain(); g.gain.value = 0; s.connect(f).connect(g).connect(c.destination); s.start(); }
function rubSnd(v, f) { if (!AU.g) return; const t = AU.c.currentTime; AU.g.gain.setTargetAtTime(AU.on ? v : 0, t, .03); if (f) AU.f.frequency.setTargetAtTime(f, t, .05); }
function tone(f, d, v, ty, f2, at) { if (!AU.on || !AU.c) return; const c = AU.c, t = c.currentTime + (at || 0), o = c.createOscillator(), g = c.createGain(); o.type = ty || 'sine'; o.frequency.setValueAtTime(f, t); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + d); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + .008); g.gain.exponentialRampToValueAtTime(.0008, t + d); o.connect(g).connect(c.destination); o.start(t); o.stop(t + d + .02); }
function wash(d, f1, f2, v) { if (!AU.on || !AU.c) return; const c = AU.c, t = c.currentTime, s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(); s.buffer = AU.n; f.type = 'lowpass'; f.frequency.setValueAtTime(f1, t); f.frequency.exponentialRampToValueAtTime(f2, t + d); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + .1); g.gain.linearRampToValueAtTime(0, t + d); s.connect(f).connect(g).connect(c.destination); s.start(t); s.stop(t + d); }
const ping = k => { const n = [0, 2, 4, 7, 9, 12, 14, 16][k % 8]; tone(1040 * 2 ** (n / 12), .5, .07, 'sine'); tone(2080 * 2 ** (n / 12), .35, .035, 'triangle', 0, .03); };
$('tsSnd').onclick = () => { AU.on = !AU.on; if (AU.on) { au(); ping(3); } $('tsSnd').textContent = AU.on ? '🔊' : '🔇'; $('tsSnd').setAttribute('aria-pressed', AU.on); };

/* ===== 遊びの進み ===== */
const LV = __LV__, VS_ = ['', '手洗い', 'ドア', '便座', '便器', 'ゆか'];
let SV = { best: [0, 0, 0], n: 0, tiles: 0 }; try { SV = Object.assign(SV, JSON.parse(localStorage.getItem('simulab:toilet-souji') || '{}')); } catch (e) { }
const save = () => { try { localStorage.setItem('simulab:toilet-souji', JSON.stringify(SV)); } catch (e) { } };
let gfx = null, T0 = 0; const cv = $('tsGl'), ov = $('tsOv'), ox = ov.getContext('2d');
const G = { mode: 'demo', lv: -1, P: {}, vi: 4, tool: 'brush', F: 1, tools: {}, prep: false, chem: 0, t: 0, dur: 0, ptr: null, fl: 0, uv: 0, uvOn: false, pop: [], par: [], pk: 0, stop: 0, wait: 0, freeN: 0, turns: [], run: 0, seed: 1 };
function places(lv, seed) { const R = seedR(seed), P = {}; const L = lv < 0 ? { views: [1, 2, 3, 4, 5], heavy: .85 } : LV[lv]; for (const v of L.views) P[v] = new Place(v, gfx.mask(v), L.heavy * (.92 + .16 * R()), R); return P; }
function setup(mode, lv) {
  G.mode = mode; G.lv = lv; G.seed = (Date.now() & 0xffffff) + G.run++; G.P = places(lv, G.seed); G.tools = { brush: newTool('brush'), cloth: newTool('cloth'), paper: newTool('paper') }; G.chem = 0; G.t = 0; G.fl = 0; G.par = []; G.pop = []; G.uvOn = false; G.ptr = null; G.wait = 0; G.dur = lv < 0 ? 0 : LV[lv].time; G.stop = 0; G.vi = mode === 'demo' ? 4 : lv < 0 ? G.vi || 4 : LV[lv].views[0]; if (mode !== 'demo') G.prep = lv < 0 ? G.prep : false; if (!G.vi) G.vi = 4;
  pick(mode === 'demo' ? 'brush' : lv < 0 ? G.tool : G.vi === 4 ? 'brush' : 'cloth'); $('tsEnd').hidden = $('tsRes').hidden = true; $('resultPanel').classList.remove('ts-end'); cv.style.touchAction = ov.style.touchAction = mode === 'demo' ? 'pan-y' : 'none'; $('tsDemo').hidden = mode !== 'demo'; $('tsClock').hidden = mode !== 'job'; tabs(true); ui(); lite(); }
function mm(h, k) { const m = $('tsMsg'); if (m.innerHTML !== h) m.innerHTML = h; m.className = 'ts-msg ' + (k || ''); G.msgT = T0; }
function ui() { document.querySelectorAll('[data-md]').forEach(b => { const on = G.mode !== 'demo' && +b.dataset.md === G.lv; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }); document.querySelectorAll('[data-tl]').forEach(b => { const on = b.dataset.tl === G.tool; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }); document.querySelectorAll('[data-fo]').forEach(b => { const on = +b.dataset.fo === G.F; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }); $('tsPrep').classList.toggle('on', G.prep); $('tsPrep').setAttribute('aria-pressed', G.prep); $('tsPrepT').textContent = G.prep ? '換気・手袋 OK' : '換気・手袋 する'; $('tsRin').querySelector('span').textContent = G.vi === 4 ? '水を ながす' : '水で すすぐ'; document.querySelector('[data-tl="s1"]').classList.toggle('lock', G.chem === 2); document.querySelector('[data-tl="s2"]').classList.toggle('lock', G.chem === 1); }
function lite() { $('tsUv').classList.toggle('on', G.uvOn); $('tsUv').setAttribute('aria-pressed', G.uvOn); }
function tabs(mk) { const vs = Object.keys(G.P).map(Number); if (mk) { $('tsTabs').innerHTML = vs.map(v => `<button type="button" data-vi="${v}" aria-label="${VN[v]}へ うつる"><small>${VS_[v]}</small><b>0%</b><i></i></button>`).join(''); $('tsTabs').style.gridTemplateColumns = `repeat(${vs.length},minmax(0,1fr))`; $('tsTabs').querySelectorAll('button').forEach(b => b.onclick = () => go(+b.dataset.vi)); }
  $('tsTabs').querySelectorAll('button').forEach(b => { const v = +b.dataset.vi, p = Math.round(shown(G.P[v]) * 100), s = G.P[v].soft(); b.classList.toggle('on', v === G.vi); b.setAttribute('aria-pressed', v === G.vi); b.querySelector('b').textContent = p + '%'; b.querySelector('i').style.width = p + '%'; b.classList.toggle('ok', p >= 90); b.classList.toggle('soak', s >= 0 && s < .8); b.classList.toggle('ready', s >= .8); }); }
const shown = P => cl(P.clean() - Math.min(.12, P.left() * .5));
const tipOf = v => ({ 1: '水あかと 黒ずみ。白い 水あかは、酸性の洗剤で つけて 待つと やわらかくなる。', 2: '手あかが べったり。中性洗剤＋ふきん。金ぞくと 木には、酸性・塩素系を かけない。', 3: 'ほこりは、ぬらす前に かわいた ペーパーで。便座は かわいた 紙で こすると、きずが つく。', 4: 'ふち裏の 茶色いのが 尿石。酸性の洗剤を かけて、待ってから ブラシで。', 5: 'まず ほこり。そのあと、中性洗剤＋ブラシで タイルの 目地を。' })[v];
function go(v) { if (!G.P[v] || G.mode === 'end') return; if (G.mode === 'demo') setup('free', -1); if (v !== G.vi) { G.vi = v; G.ptr = null; G.cut = RM ? 0 : .28; tone(420, .09, .05, 'triangle', 640); if (v === 4 && G.tool === 'cloth') pick('brush'); else if (v !== 4 && v !== 5 && G.tool === 'brush') pick('cloth'); mm('<b>' + VN[v] + '</b>　' + tipOf(v)); } ui(); tabs(); }
function pick(t) { // 道具・洗剤をえらぶ。まぜるな危険は、ここで止める
  if (t[0] === 's') { const s = +t[1]; if (s && G.mode !== 'demo') { if (G.chem && G.chem !== s) { danger(); return; } if (!G.prep) { mm('⚠️ <b>さきに「換気と手袋」</b>。まどを開けるか 換気扇を回し、ゴム手袋をしてから 使います。', 'near'); $('tsPrep').classList.remove('hey'); void $('tsPrep').offsetWidth; $('tsPrep').classList.add('hey'); tone(300, .15, .08, 'square', 200); return; } } }
  if (t === 'paper' && G.tool !== 'paper' && G.tools.paper) G.tools.paper = newTool('paper'); G.tool = t; ui(); }
function danger() { G.stop = T0; G.ptr = null; const now = SN[G.chem], x = $('tsStop'); $('tsStopWhy').textContent = `今日のそうじでは、もう「${now}」を 使っています。`; x.hidden = false; $('tsStopOk').focus({ preventScroll: true }); tone(180, .35, .14, 'square', 120); tone(180, .35, .14, 'square', 120, .4); }
$('tsStopOk').onclick = () => { $('tsStop').hidden = true; mm(`🛑 まぜる前に 止まりました。このそうじは「${SN[G.chem]}」だけで つづけます。`, 'near'); };
$('tsPrep').onclick = () => { if (G.mode === 'demo') setup('free', -1); G.prep = !G.prep; ui(); tone(G.prep ? 620 : 300, .12, .07, 'triangle', G.prep ? 880 : 200); mm(G.prep ? '🧤 換気と手袋、よし！ 酸性・塩素系も 使えます（<b>どちらか 1つだけ</b>）。' : '換気と手袋を やめました。強い洗剤は 使えません。', 'info'); };
document.querySelectorAll('[data-tl]').forEach(b => b.onclick = () => { if (G.mode === 'demo') setup('free', -1); pick(b.dataset.tl); if (G.tool === b.dataset.tl) { tone(520, .06, .05, 'triangle', 700); mm({ brush: '<b>ブラシ</b>　かたい汚れに つよい。便器と ゆか用。菌が つきやすいので、手洗いには 使わない。', cloth: '<b>ふきん</b>　手あか・水あかに。よごれたら「とりかえる」。', paper: '<b>ペーパー</b>　かわいた ほこり取りに いちばん。1回ごとに 新しくなる。', s0: '<b>中性洗剤</b>　どこでも 使える。手あか・黄ばみ・黒ずみに。', s1: '<b>酸性の洗剤</b>　尿石・水あかに。陶器だけに かける。', s2: '<b>塩素系の洗剤</b>　黒ずみ（カビ）に。陶器だけに かける。ぜったいに ほかと まぜない。' }[G.tool], G.tool[0] === 's' && G.tool !== 's0' ? 'near' : ''); } });
document.querySelectorAll('[data-fo]').forEach(b => b.onclick = () => { G.F = +b.dataset.fo; ui(); });
document.querySelectorAll('[data-md]').forEach(b => b.onclick = () => { const m = +b.dataset.md; setup(m < 0 ? 'free' : 'job', m); if (m >= 0) { mm(`<b>${LV[m].name}</b>　お客さんが 来るまで <b>${LV[m].time}秒</b>。${LV[m].say}`, 'info'); tone(660, .12, .08, 'triangle'); tone(880, .2, .08, 'triangle', 0, .13); } else mm('時間は むげん。すきな所を、すきなだけ どうぞ。' + tipOf(G.vi)); });
$('tsRin').onclick = () => { if (G.mode === 'demo') setup('free', -1); if (G.mode === 'end') return; rinse(); };
function rinse() { const P = G.P[G.vi]; if (P.rz) return; P.rinse(); G.fl = 1; wash(2.2, G.vi === 4 ? 1500 : 4000, 260, .22); if (P.soft() >= 0 && P.soft() < .5) mm('💧 まだ ゆるむ前に 流しました。もう少し 待つと、もっと 落ちます。', 'near'); }
$('tsNew').onclick = () => { if (G.mode === 'demo') setup('free', -1); if (G.mode === 'end' || G.wait > 0) return; G.tools.cloth = newTool('cloth'); G.tools.paper = newTool('paper'); G.wait = C.CHG; pick('cloth'); G.ptr = null; mm('🧺 新しい ふきんに しました。菌も リセット。', 'ok'); tone(700, .1, .06, 'triangle', 1000); };
$('tsUv').onclick = () => { if (G.mode === 'demo') setup('free', -1); G.uvOn = !G.uvOn; lite(); mm(G.uvOn ? '🔦 <b>見えないものが 見えるライト</b>　緑が 菌の モデル。よごれた ふきんで ふくと、きれいな所へ うつります。' : 'ライトを 消しました。', 'info'); tone(G.uvOn ? 240 : 480, .25, .06, 'sine', G.uvOn ? 720 : 200); };
$('tsMore').onclick = () => { setup('free', -1); mm('✨ 新しい よごれを 用意しました。', 'info'); };

/* 指・マウス */
const at = e => { const r = ov.getBoundingClientRect(); return [(e.clientX - r.left) / r.width * GW, (e.clientY - r.top) / r.height * GH]; };
ov.addEventListener('pointerdown', e => { if (e.button) return; if (AU.on) au(); if (G.mode === 'end' || !$('tsStop').hidden) return; if (G.mode === 'demo') { setup('free', -1); mm('👆 そのまま こすって！ ' + tipOf(4)); if (e.pointerType === 'touch') { ov.style.touchAction = 'none'; } } try { ov.setPointerCapture(e.pointerId); } catch (x) { } const [x, y] = at(e); G.ptr = { id: e.pointerId, x, y, px: x, py: y, vx: 0 }; if (G.tool === 'paper') G.tools.paper = newTool('paper'); });
ov.addEventListener('pointermove', e => { const [x, y] = at(e); if (G.ptr && e.pointerId === G.ptr.id) { G.ptr.x = x; G.ptr.y = y; } else if (e.pointerType === 'mouse') G.hov = [x, y]; });
for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) ov.addEventListener(n, e => { if (G.ptr && e.pointerId === G.ptr.id) { act(0); G.hov = e.pointerType === 'mouse' ? [G.ptr.x, G.ptr.y] : null; G.ptr = null; rubSnd(0); } });
ov.addEventListener('pointerleave', () => G.hov = null);

/* 1コマぶんの そうじ */
function act(dt) {
  const p = G.ptr, P = G.P[G.vi]; if (!p || !P || G.wait > 0) return; const x0 = p.px, y0 = p.py; p.px = p.x; p.py = p.y; const len = Math.hypot(p.x - x0, p.y - y0); p.vx = p.vx * .8 + (p.x - x0) * .2;
  if (G.tool[0] === 's') { const s = +G.tool[1], h = P.spray(p.x, p.y, s, dt); if (h > 0) { if (s && G.mode !== 'demo') { if (!G.chem) { G.chem = s; ui(); } } if (Math.random() < .5) G.par.push({ k: 'd', x: p.x + 6, y: p.y - 9, vx: -40 - 50 * Math.random(), vy: 40 + 50 * Math.random(), l: .16, c: TINT[s] }); rubSnd(.09, 5200); } else { rubSnd(0); if (h < 0 && G.mode !== 'demo' && T0 - (G.noT || 0) > 1.2) { G.noT = T0; mm(`✋ ここは 陶器では ありません。${SN[s]}は かけません（金ぞくが いたむことが あります）。`, 'near'); tone(260, .12, .07, 'square', 200); } } return; }
  if (len < .05) { rubSnd(0); return; } const T = G.tools[G.tool], r = P.rub(x0, y0, p.x, p.y, T, G.F); const pc = P.clean(); if (r.c) rubSnd(Math.min(.2, .03 + len * .018), G.tool === 'brush' ? 1500 + len * 120 : 700 + len * 60 + pc * 500); else rubSnd(0);
  if (r.foam > 12 && Math.random() < .35) G.par.push({ k: 'b', x: p.x + (Math.random() - .5) * 14, y: p.y + (Math.random() - .5) * 8, vx: (Math.random() - .5) * 10, vy: -8 - 12 * Math.random(), l: 1.6 + Math.random(), r: 1 + Math.random() * 2.4 }); else if (r.d > .4 && Math.random() < .5) G.par.push({ k: 'g', x: p.x, y: p.y, vx: (Math.random() - .5) * 60, vy: -20 * Math.random(), l: .5 });
  shine(P, p.x, p.y); if (r.put > .6 && T.germ > .35 && G.vi !== 4 && G.mode !== 'demo' && T0 - (G.gT || 0) > 6) { G.gT = T0; mm('🦠 きたない所を さわった 道具です。きれいな所へ <b>菌を うつして</b> います（🔦で 見えます）。', 'near'); }
}
function shine(P, x, y) { const i = x / 10 | 0, j = y / 10 | 0; for (let b = Math.max(0, j - 1); b <= Math.min(10, j + 1); b++) for (let a = Math.max(0, i - 1); a <= Math.min(9, i + 1); a++) { const k = b * 10 + a, t = P.tiles[k]; if (t > 0 && P.tile(a, b) < t * .1) { P.tiles[k] = -1; if (G.mode === 'demo') { star(a, b); continue; } G.cmb = T0 - (G.cmT || 0) < 2.2 ? (G.cmb || 0) + 1 : 0; G.cmT = T0; star(a, b); ping(G.cmb); G.pk = Math.min(1, G.pk + .35); if (G.cmb && G.cmb % 4 === 0) G.pop.push({ x: a * 10 + 5, y: b * 10 + 2, s: ['キュッ！', 'ピカッ！', 'つるつる！', 'ピカピカ！！'][Math.min(3, G.cmb / 4 - 1)], l: 1 }); if (++SV.tiles % 50 === 0) save(); } } if (!P.fin && P.clean() > .93 && G.mode !== 'demo') { P.fin = 1; G.pop.push({ x: 50, y: 48, s: VN[P.vi] + ' ピカピカ！', l: 1.8, b: 1 }); [0, 1, 2, 3].forEach(k => setTimeout(() => ping(k * 2), k * 90)); mm(P.left() > .03 ? '✨ よごれは 落ちました！ 泡と 洗剤が のこっています。<b>水で すすいで</b> しあげ。' : '✨ ピカピカ！ つぎの場所へ どうぞ。', 'ok'); } }
const star = (a, b) => { for (let k = 0; k < 2; k++) G.par.push({ k: 's', x: a * 10 + 1 + Math.random() * 8, y: b * 10 + 1 + Math.random() * 8, vx: 0, vy: 0, l: .5 + Math.random() * .4, r: 3 + Math.random() * 3.5, d: k * .1 }); };
function step(dt) { // 画面に出ていなくても、つけた洗剤は 全部の場所で はたらく
  if (!$('tsStop').hidden) return; if (G.mode === 'demo') demo(dt); act(dt); if (G.wait > 0) G.wait -= dt;
  G.ac = (G.ac || 0) + dt; if (G.ac > .2) { for (const v in G.P) G.P[v].soak(G.ac); G.ac = 0; const s = G.P[G.vi].soft(); $('tsSoak').hidden = s < 0 || G.mode === 'demo'; if (s >= 0) { $('tsSoakB').style.width = Math.round(s * 100) + '%'; $('tsSoakT').textContent = s < .35 ? 'しみこみ中…' : s < .75 ? 'ゆるんできた' : 'いまだ！ こすろう'; $('tsSoak').classList.toggle('go', s >= .75); } tabs(); }
  for (const v in G.P) if (G.P[v].stepRinse(dt) && +v === G.vi && G.mode !== 'demo') { shineAll(G.P[v]); } G.fl = Math.max(0, G.fl - dt / (C.RINSE + .5));
  G.uv += ((G.uvOn ? 1 : 0) - G.uv) * Math.min(1, dt * 7); G.pk = Math.max(0, G.pk - dt * .7); if (G.cut > 0) G.cut -= dt;
  if (G.mode === 'job') { const a = G.t; G.t += dt; const L = G.dur - G.t; $('tsClT').textContent = Math.max(0, Math.ceil(L)); const f = cl(G.t / G.dur); $('tsWalk').style.left = `calc(${(f * 100).toFixed(1)}% - ${(f * 24).toFixed(1)}px)`; $('tsClock').classList.toggle('hot', L < 15); if (L < 10 && Math.ceil(L) !== Math.ceil(G.dur - a) && L > 0) tone(880, .07, .06, 'square'); if (L <= 0) finish(); }
}
function shineAll(P) { for (let j = 0; j < 11; j += 3) for (let i = 0; i < 10; i += 3) shine(P, i * 10 + 5, j * 10 + 5); }
function score(Ps) { // きれいさ・菌の移り・洗剤の残り・きず
  const v = Object.values(Ps), av = f => v.reduce((a, p) => a + f(p), 0) / v.length; const clean = av(p => p.clean()), left = av(p => cl(p.left() * 3)), germ = av(p => cl(p.gsum() / (p.g0 + 60) * (p.vi <= 3 ? 1 : .6))), scr = av(p => cl(p.scratch() * 12)); return { clean, left, germ, scr, pt: Math.max(0, Math.round(100 * clean - 12 * left - 14 * germ - 10 * scr)) }; }
function finish() { const s = score(G.P), L = LV[G.lv], win = s.pt >= L.goal; G.res = s; G.mode = 'end'; G.ptr = null; rubSnd(0); G.uvOn = false; lite(); G.win = win; const st = s.pt >= L.goal + (100 - L.goal) * .66 ? 3 : s.pt >= L.goal + (100 - L.goal) * .33 ? 2 : win ? 1 : 0; const old = SV.best[G.lv] || 0, nb = s.pt > old; if (nb) SV.best[G.lv] = s.pt; SV.n++; save(); best();
  $('tsEndT').textContent = win ? ['', 'まにあった！', 'とても きれい！', 'かんぺきな ピカピカ！'][st] : s.pt >= L.goal - 8 ? 'おしい！ あと少し' : 'お客さんが 来ちゃった！'; $('tsStar').innerHTML = [1, 2, 3].map(k => `<svg viewBox="0 0 40 40" class="${k <= st ? 'on' : ''}"><path d="M20 3l5.2 11.2 12.3 1.5-9.1 8.4 2.4 12.1L20 30.1 9.2 36.2l2.4-12.1L2.5 15.7l12.3-1.5z"/></svg>`).join(''); $('tsPt').innerHTML = `${s.pt}<i>点</i><small>目標 ${L.goal}点${nb && (win || old) ? '　<em>自己ベスト！</em>' : old ? `　ベスト ${old}点` : ''}</small>`; $('resultPanel').classList.add('ts-end'); $('tsRes').hidden = false; $('tsNext').hidden = !(win && G.lv < 2); if (win && G.lv < 2) $('tsNext').textContent = 'つぎは ' + LV[G.lv + 1].name;
  const w = s.clean, rows = [['落とした', Math.round(w * 100) + '%'], ['菌', s.germ < .25 ? '少ない' : s.germ < .5 ? 'ふつう' : '多い'], ['洗剤のこり', s.left < .08 ? 'なし' : s.left < .3 ? '少し' : '多い'], ['きず', s.scr < .05 ? 'なし' : 'あり']]; $('tsRows').innerHTML = rows.map(r => `<div><span>${r[0]}</span><b>${r[1]}</b></div>`).join('');
  let worst = null, wt = -1, wk = 0; for (const p of Object.values(G.P)) p.T.forEach((t, k) => { const a = t.reduce((x, y) => x + y, 0); if (a > wt) { wt = a; wk = k; worst = p; } }); $('tsHint').innerHTML = w > .97 ? 'すみずみまで ピカピカです。<b>これ以上 きれいに できない</b> くらい！' : w < .35 ? 'まだ たくさん のこっています。<b>先に 洗剤を かけて</b>、待つ間に ほかの場所を ふこう。' : s.left > .3 ? '泡と 洗剤が のこりました。さいごに <b>水で すすごう</b>。' : s.germ > .55 ? '菌が 広がりました。<b>きれいな所から 先に</b>、とちゅうで ふきんを とりかえよう。' : `いちばん のこったのは <b>${VN[worst.vi]}の「${DN[wk]}」</b>。` + ['酸性の洗剤を 先に かけて、待つ間に ほかを そうじ。', '中性洗剤＋ふきんで。', '中性洗剤を つけて 少し待ち、ブラシで。', 'ぬらす前に、かわいた ペーパーで 一方向に。', '陶器なら 酸性の洗剤で 待つ。金ぞくは 中性洗剤＋ふきん。'][wk]; $('tsEnd').hidden = false; $('tsSoak').hidden = true; if (win) [0, 4, 7, 12].forEach((k, i) => tone(523 * 2 ** (k / 12), .5, .1, 'triangle', 0, i * .12)); else { tone(330, .3, .09, 'triangle', 300); tone(262, .5, .09, 'triangle', 230, .3); }
  const X = $('resultText'); X.textContent = `${L.name} ${s.pt}点${win ? '（せいこう）' : ''}`; }
function best() { $('tsBest').textContent = LV.map((l, i) => `${l.name} ${SV.best[i] ? SV.best[i] + '点' : 'ー'}`).join('　'); }
$('tsAgain').onclick = () => { setup('job', G.lv); mm(LV[G.lv].say, 'info'); }; $('tsNext').onclick = () => { setup('job', G.lv + 1); mm(LV[G.lv].say, 'info'); }; $('tsFree').onclick = () => setup('free', -1);

/* 見本：尿石に洗剤 → 待つ → こする → 流す を くり返す */
function demo(dt) { const P = G.P[4]; if (!P) return; const t = G.t += dt; const pos = (u, r) => [50 + Math.cos(u) * r * 1.25, 34 + Math.sin(u) * r * .62]; if (t < .02) G.ptr = null;
  if (t < 1.5) { G.tool = 's1'; const [x, y] = [12 + t / 1.5 * 78, 20 + Math.sin(t * 9) * 7]; mv(x, y); if (t < .3) for (const k of [0, 4, 1, 2]) for (let i = 0; i < N; i++) if (P.D[1][i] > 0) P.L[k][i] = .9; } else if (t < 11) { if (G.tool !== 'brush') { G.tool = 'brush'; G.ptr = null; for (let k = 0; k < 5; k++) for (let i = 0; i < N; i++) P.L[k][i] = Math.max(P.L[k][i], .75); } const u = (t - 1.5) / 9.5, x = 6 + u * 88, y = 40 + Math.sin(t * 13) * 34; mv(x, y); } else if (t < 11.1) { G.ptr = null; if (!P.rz) { P.rinse(); G.fl = 1; } } else if (t > 16) { G.P[4] = new Place(4, gfx.mask(4), .85, seedR(++G.seed)); G.t = 0; } }
const mv = (x, y) => { if (!G.ptr) G.ptr = { id: -1, x, y, px: x, py: y, vx: 0 }; G.ptr.x = x; G.ptr.y = y; };

/* ===== 描く ===== */
function overlay(t, dt) {
  const w = ov.width, h = ov.height, s = w / GW, u = w / 360; ox.setTransform(1, 0, 0, 1, 0, 0); ox.clearRect(0, 0, w, h);
  for (const p of G.par) { p.l -= dt; if (p.d > 0) { p.d -= dt; continue; } p.x += p.vx * dt; p.y += p.vy * dt; const x = p.x * s, y = p.y * s; if (p.k === 'b') { const r = p.r * s, a = Math.min(1, p.l); ox.globalAlpha = a; ox.fillStyle = rg(ox, x - r * .3, y - r * .3, r * 1.1, x, y, 'rgba(255,255,255,.15)', 'rgba(190,230,255,.16)', 'rgba(255,255,255,.75)'); ox.beginPath(); ox.arc(x, y, r, 0, 7); ox.fill(); ox.fillStyle = 'rgba(255,255,255,.95)'; ox.beginPath(); ox.ellipse(x - r * .38, y - r * .42, r * .24, r * .15, -.7, 0, 7); ox.fill(); } else if (p.k === 'd') { ox.globalAlpha = .7; ox.fillStyle = p.c; ox.beginPath(); ox.ellipse(x, y, 1.6 * u, 3 * u, .8, 0, 7); ox.fill(); } else if (p.k === 'g') { p.vy += 160 * dt; ox.globalAlpha = Math.max(0, p.l); ox.fillStyle = '#8d8064'; ox.fillRect(x, y, 2 * u, 2 * u); } else { const q = Math.sin(Math.min(1, p.l * 2) * Math.PI), r = p.r * s * q; if (r <= 0) continue; ox.globalAlpha = 1; ox.fillStyle = rg(ox, x, y, r * .9, x, y, 'rgba(255,255,255,.9)', 'rgba(255,250,210,0)'); ox.beginPath(); ox.arc(x, y, r * .9, 0, 7); ox.fill(); ox.fillStyle = '#fff'; ox.beginPath(); for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4 + .2, z = k % 2 ? r * .14 : r; ox.lineTo(x + Math.cos(a) * z, y + Math.sin(a) * z); } ox.fill(); } }
  ox.globalAlpha = 1; G.par = G.par.filter(p => p.l > 0).slice(-110); const p = G.ptr || (G.hov && G.mode === 'free' || G.hov && G.mode === 'job' ? { x: G.hov[0], y: G.hov[1], vx: 0 } : null);
  if (p && G.mode !== 'end' && G.wait <= 0) { ox.save(); const jit = G.ptr ? Math.sin(t * 40) * .6 * u : 0; ox.translate(p.x * s, p.y * s + jit); const T = G.tools[G.tool]; if (G.tool[0] === 's' && G.ptr) { ox.fillStyle = 'rgba(255,255,255,.35)'; ox.beginPath(); ox.moveTo(16 * u, -62 * u); ox.lineTo(-30 * u, 4 * u); ox.lineTo(26 * u, 14 * u); ox.fill(); } sprite(ox, G.tool, { s: u * (G.F === 2 && G.ptr ? .97 : 1), w: cl(p.vx * .3, -1, 1), a: cl(p.vx * .05, -.25, .25), load: T ? T.load : 0, sq: G.ptr ? 1 : 0 }); ox.restore(); }
  for (const p of G.pop) { p.l -= dt; const q = 1 - p.l, k = Math.min(1, q * 6), z = (p.b ? 30 : 21) * u * (.5 + .5 * k + Math.sin(k * Math.PI) * .25); ox.globalAlpha = cl(p.l * 3); ox.font = `900 ${z}px "Hiragino Kaku Gothic ProN","Yu Gothic","Meiryo",sans-serif`; ox.textAlign = 'center'; ox.lineJoin = 'round'; ox.lineWidth = z * .26; ox.strokeStyle = '#0f6d76'; const y = p.y * s - q * 14 * u, hw = ox.measureText(p.s).width / 2 + 8 * u, x = cl(p.x * s, hw, w - hw); ox.strokeText(p.s, x, y); ox.fillStyle = '#fffbe0'; ox.fillText(p.s, x, y); } ox.globalAlpha = 1; G.pop = G.pop.filter(p => p.l > 0);
  if (G.mode === 'end') { person(ox, w * .2, h * .87, u * .98, t, !G.win); ox.font = `900 ${15 * u}px "Hiragino Kaku Gothic ProN","Yu Gothic","Meiryo",sans-serif`; const m = G.win ? 'わあ、ピカピカ！' : 'あれ… まだ よごれてる', q = ox.measureText(m).width + 22 * u, X = w * .345, Y = h * .66; ox.fillStyle = 'rgba(255,255,255,.96)'; ox.beginPath(); ox.roundRect(X, Y, q, 32 * u, 16 * u); ox.fill(); ox.beginPath(); ox.moveTo(X + 8 * u, Y + 20 * u); ox.lineTo(X - 11 * u, Y + 32 * u); ox.lineTo(X + 18 * u, Y + 30 * u); ox.fill(); ox.fillStyle = '#23454b'; ox.textAlign = 'left'; ox.textBaseline = 'middle'; ox.fillText(m, X + 11 * u, Y + 16.5 * u); ox.textBaseline = 'alphabetic'; } if (G.cut > 0) { ox.fillStyle = `rgba(240,250,250,${G.cut / .28 * .8})`; ox.fillRect(0, 0, w, h); }
}
function partMean() { // 全体の絵では、場所ごとの平均の汚れを色にする
  const b = new Uint8Array(64), m = {}; for (const v in G.P) { const P = G.P[v]; for (let i = 0; i < N; i += 3) { const k = P.m.id[i]; const q = m[k] = m[k] || [0, 0, 0, 0, 0]; for (let j = 0; j < 4; j++) q[j] += P.T[j][i]; q[0] += P.T[4][i] * .5; q[4]++; } } for (const k in m) for (let j = 0; j < 4; j++) b[k * 4 + j] = Math.min(255, m[k][j] / m[k][4] * 640); return b; }
let vis = true, last = 0, cost = 0, slow = 0;
function frame(ts) { requestAnimationFrame(frame); if (!vis || document.hidden) { last = ts; return; } const dt = Math.min(.05, (ts - last) / 1000 || .016); last = ts; T0 += dt; const a = performance.now(); step(dt); render(dt); cost += (performance.now() - a - cost) * .1; $f = dt; slow += ((dt > .034 ? 1 : 0) - slow) * .02; if (slow > .7 && T0 > 6 && (gfx.q || 1) > .55) { gfx.q = (gfx.q || 1) * .75; slow = 0; gfx.size(); } }
let $f = 0;
function render(dt) { const vi = G.mode === 'end' ? 0 : G.vi; if (vi) gfx.upload(G.P[vi]); gfx.draw(vi, { t: T0, fl: Math.min(1, G.fl * 1.6), uv: G.uv, pk: G.pk, pd: vi ? null : partMean() }); overlay(T0, dt); }
function fit() { gfx.size(); const r = ov.getBoundingClientRect(), k = Math.min(2, devicePixelRatio || 1), w = Math.round(r.width * k), h = Math.round(r.height * k); if (ov.width !== w || ov.height !== h) { ov.width = w; ov.height = h; } }
function icons() { document.querySelectorAll('[data-tl] canvas').forEach(c => { const k = c.parentElement.dataset.tl, x = c.getContext('2d'); c.width = 112; c.height = 92; x.translate(k[0] === 's' ? 14 : k === 'brush' ? 40 : 42, k[0] === 's' ? 82 : 64); sprite(x, k, { s: k === 'brush' ? .56 : k[0] === 's' ? .98 : .78 }); }); }
icons(); best();
try { gfx = new Gfx(cv); fit(); setup('demo', -1); requestAnimationFrame(frame); new IntersectionObserver(e => { vis = e[0].isIntersecting; if (!vis) rubSnd(0); }).observe($('tsWrap')); addEventListener('resize', () => { clearTimeout(G.rs); G.rs = setTimeout(fit, 150); }); cv.addEventListener('webglcontextlost', e => { e.preventDefault(); vis = false; $('tsNo').hidden = false; $('tsNo').textContent = '絵が 止まりました。ページを 読みなおすと、もう1度 遊べます。'; }); } catch (e) { $('tsNo').hidden = false; console.warn(e); }

/* ===== 自動で遊んで、むずかしさを たしかめる（画面には出さない） ===== */
function bot(lv, kind, seed) {
  const L = LV[lv], P = places(lv, seed), R = seedR(seed + 99), tl = { brush: newTool('brush'), cloth: newTool('cloth'), paper: newTool('paper') }; let t = 0, ac = 0, x = 50, y = 50, ang = 0, vi = L.views[0], idx = 0, trace = []; const sp = kind === 'pro' ? 210 : 120, dt = 1 / 30;
  const tick = f => { const n = Math.max(1, Math.round(f / dt)); for (let i = 0; i < n && t < L.time; i++) { t += dt; ac += dt; if (ac > .2) { for (const v in P) P[v].soak(ac); ac = 0; } for (const v in P) P[v].stepRinse(dt); } };
  const best = ks => { // いちばん汚れている近くへ
    const p = P[vi]; let b = -1, B = [50, 50]; for (let j = 0; j < 11; j++) for (let i = 0; i < 10; i++) { let s = 0; for (const k of ks) for (let q = 0; q < 10; q += 3) for (let r = 0; r < 10; r += 3) s += p.T[k][(j * 10 + q) * GW + i * 10 + r]; s = s / (1 + Math.hypot(i * 10 + 5 - x, j * 10 + 5 - y) * .02) * (.8 + .4 * R()); if (s > b) { b = s; B = [i * 10 + 5, j * 10 + 5]; } } return B; };
  const scrub = (tool, ks, sec, F = 1) => { const e = Math.min(L.time, t + sec); let tx = x, ty = y, n = 0; while (t < e) { if (n-- <= 0) { if (kind === 'pro' || R() < .7) [tx, ty] = best(ks); else { tx = R() * GW; ty = R() * GH; } n = kind === 'pro' ? 14 : 22; ang = R() * 6.28; } const a = t * 9, g = kind === 'pro' ? 9 : 12, nx = cl(tx + Math.cos(a + ang) * g + (R() - .5) * 4, 0, GW - 1), ny = cl(ty + Math.sin(a * 1.3) * g + (R() - .5) * 4, 0, GH - 1), d = Math.hypot(nx - x, ny - y), m = Math.min(d, sp * dt); const x1 = x + (nx - x) / (d || 1) * m, y1 = y + (ny - y) / (d || 1) * m; if (P[vi].ok[(y1 | 0) * GW + (x1 | 0)] || 1) P[vi].rub(x, y, x1, y1, tl[tool], F); x = x1; y = y1; tick(dt); } };
  const spray = (s, ks, sec) => { const e = Math.min(L.time, t + sec); let c = 0; while (t < e) { if (c-- <= 0) { [x, y] = best(ks); if (kind !== 'pro') { x += (R() - .5) * 20; y += (R() - .5) * 20; } c = 5; } P[vi].spray(cl(x + (R() - .5) * 14, 0, 99), cl(y + (R() - .5) * 14, 0, 109), s, dt); tick(dt); } };
  const need = (ks, v) => { let s = 0; for (const k of ks) for (let i = 0; i < N; i += 4) s += P[v || vi].T[k][i]; return s * 4; };
  if (kind === 'idle') { tick(L.time); }
  else if (kind === 'novice') { while (t < L.time) { for (vi of L.views) { if (t >= L.time) break; const T = L.time / L.views.length - 1; tick(1); const s = vi === 4 && R() < .6 ? 1 : 0; spray(s, [0, 1, 2, 3, 4], 3); scrub(vi === 4 || vi === 5 ? 'brush' : 'cloth', [0, 1, 2, 3, 4], T - 7); if (R() < .6) { P[vi].rinse(); tick(2); } } } }
  else { tick(1.5); const V = L.views; if (V.includes(4)) { vi = 4; spray(1, [0], 2.6); spray(0, [1, 2], 1.4); tick(.6); } if (V.includes(1)) { vi = 1; spray(1, [4], 1.8); spray(0, [2], .8); tick(.6); }
    const T = L.time - 6 - t - V.length * 3.2, W = { 1: .17, 2: .16, 3: .19, 4: .27, 5: .21 }; let ws = 0; for (const v of V) ws += W[v]; const ord = [2, 1, 3, 4, 5].filter(v => V.includes(v)); for (vi of ord) { const b = T * W[vi] / ws; tick(.6); let e = t + b; if (need([3]) > 60) { tl.paper = newTool('paper'); scrub('paper', [3], b * .3); } if (vi !== 4 && vi !== 1) spray(0, [1, 2], 1.6); const to = vi >= 4 ? 'brush' : 'cloth'; if (vi === 1 || vi === 2 || vi === 3) tl.cloth = newTool('cloth'); while (t < e) scrub(to, [0, 1, 2, 4].concat(need([3]) > 60 ? [] : [3]), Math.min(2, e - t + .1)); P[vi].rinse(); tick(C.RINSE + .1); } while (t < L.time - 3) { vi = V.reduce((a, b) => P[a].clean() < P[b].clean() ? a : b); scrub(vi >= 4 ? 'brush' : 'cloth', [0, 1, 2, 3, 4], 2); } tick(9); }
  const s = score(P); return { win: s.pt >= L.goal, pt: s.pt, c: +(s.clean).toFixed(2), l: +s.left.toFixed(2), g: +s.germ.toFixed(2), s: +s.scr.toFixed(2), by: L.views.map(v => Math.round(P[v].clean() * 100)) }; }
window.__t = { G, SV, C, LV, setup, go, pick, score, bot, Place, places, dissolve, get gfx() { return gfx; }, get cost() { return cost; }, view(i) { G.vi = i; }, get s() { const o = {}; for (const v in G.P) o[v] = Math.round(G.P[v].clean() * 100); return { mode: G.mode, lv: G.lv, vi: G.vi, tool: G.tool, chem: G.chem, t: +G.t.toFixed(1), clean: o, soft: G.P[G.vi] ? +G.P[G.vi].soft().toFixed(2) : 0, cloth: +G.tools.cloth.germ.toFixed(2), q: gfx && gfx.q, w: gfx && gfx.w, ms: +cost.toFixed(2) }; } };

"""

LAB = r"""
/* ===== 実験：酸が 石を とかす速さ ===== */
{ const cv = $('lbCv'), c = cv.getContext('2d'), o = { c: .2, r: 0, t: 10 }, base = dissolve(.1, 0); let mine = dissolve(o.c, o.r), auto = true, on = false, ph = 0, W = 0, H = 0, dots = Array.from({ length: 150 }, (_, i) => [Math.random(), Math.random(), Math.random() * 6]);
  const at = (d, t) => d[Math.min(d.length - 1, Math.round(t * 6))];
  function size() { const r = cv.getBoundingClientRect(), k = Math.min(2, devicePixelRatio || 1); W = r.width; H = r.height; cv.width = W * k; cv.height = H * k; c.setTransform(k, 0, 0, k, 0, 0); }
  const F = (s, w) => { c.font = `${w || 700} ${s}px "Hiragino Kaku Gothic ProN","Yu Gothic","Meiryo",sans-serif`; };
  function cut(x, y, w, h, d, name, col, rub) { // 便器の表面を 横から見た図
    const p = at(d, o.t), th = p.h / CH.H0, gy = y + h * .74, hs = h * .34 * th; c.save(); c.beginPath(); c.roundRect(x, y, w, h, 12); c.clip(); c.fillStyle = lg(c, 0, y, 0, y + h, '#eef7ff', '#cfe6fa', '#b7d6f2'); c.fillRect(x, y, w, h);
    const n = Math.min(150, Math.round(4200 * 10 ** -p.pH)); for (let i = 0; i < n; i++) { const q = dots[i], X = x + ((q[0] + ph * .012 * Math.sin(q[2]) + 1) % 1) * w, Y = y + 24 + ((q[1] + ph * .02) % 1) * (gy - y - 26 - hs); c.fillStyle = rg(c, X - 1, Y - 1, 4, X, Y, '#ffd0c0', '#e8502e'); c.beginPath(); c.arc(X, Y, 2.7, 0, 7); c.fill(); }
    if (th > .002) { c.fillStyle = lg(c, 0, gy - hs, 0, gy, '#d9bd84', '#b08d50', '#8a6a38'); c.beginPath(); c.moveTo(x, gy); for (let i = 0; i <= 40; i++) c.lineTo(x + w * i / 40, gy - hs * (.9 + .1 * Math.sin(i * 1.7) + .06 * Math.sin(i * 4.1))); c.lineTo(x + w, gy); c.fill(); c.strokeStyle = 'rgba(255,240,200,.7)'; c.lineWidth = 1.5; c.beginPath(); for (let i = 0; i <= 40; i++) c.lineTo(x + w * i / 40, gy - hs * (.9 + .1 * Math.sin(i * 1.7) + .06 * Math.sin(i * 4.1))); c.stroke(); for (let i = 0; i < 7; i++) { const f = (ph * .35 + i * .37) % 1, X = x + w * ((i * .618) % 1), Y = gy - hs - f * (gy - hs - y - 22); c.strokeStyle = `rgba(255,255,255,${.95 - f * .7})`; c.lineWidth = 1.4; c.beginPath(); c.arc(X, Y, 2 + f * 3, 0, 7); c.stroke(); } }
    c.fillStyle = lg(c, 0, gy, 0, y + h, '#ffffff', '#e3e8ea', '#c3ccd0'); c.fillRect(x, gy, w, h); c.fillStyle = 'rgba(255,255,255,.95)'; c.fillRect(x, gy, w, 3);
    if (rub) { const X = x + w * (.5 + .34 * Math.sin(ph * 5)); c.save(); c.translate(X, gy - hs - 2); sprite(c, 'brush', { s: .5 }); c.restore(); }
    c.restore(); c.fillStyle = col; c.beginPath(); c.roundRect(x + 6, y + 6, Math.min(w - 12, 128), 20, 6); c.fill(); c.fillStyle = '#fff'; F(11.5, 800); c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillText(name, x + 12, y + 16.5); c.fillStyle = '#26343a'; F(12, 800); c.textAlign = 'center'; c.fillText(`のこり ${p.h.toFixed(1)} μm`, x + w / 2, y + h - 11); }
  function draw() { c.clearRect(0, 0, W, H); c.fillStyle = '#fbfdfd'; c.fillRect(0, 0, W, H); const nar = W < 560, cw = nar ? (W - 30) / 2 : W * .24, chh = nar ? H * .42 : H - 20; const rub = o.r > 0 && ((o.t * 60) % (CH.TMAX * 60 / (o.r + 1))) < CH.RUBT * 1.6 && o.t > 1; cut(10, 10, cw, chh, base, 'もと', '#7b8790', false); cut(20 + cw, 10, cw, chh, mine, 'あなたの条件', '#0f7d86', rub);
    const x0 = nar ? 42 : 2 * cw + 72, y0 = nar ? chh + 40 : 34, x1 = W - 14, y1 = H - 34, X = t => x0 + (x1 - x0) * t / CH.TMAX, Y = h => y1 - (y1 - y0) * h / CH.H0; c.strokeStyle = '#dfe7e8'; c.lineWidth = 1; c.fillStyle = '#4a5a60'; F(11); for (let h = 0; h <= CH.H0; h++) { c.beginPath(); c.moveTo(x0, Y(h)); c.lineTo(x1, Y(h)); c.stroke(); c.textAlign = 'right'; c.fillText(h, x0 - 6, Y(h)); } for (let t = 0; t <= CH.TMAX; t += 5) { c.textAlign = 'center'; c.fillText(t, X(t), y1 + 12); } c.textAlign = 'left'; c.fillText('のこりの厚さ（μm）', x0 - 26, y0 - 15); c.textAlign = 'right'; c.fillText('待った時間（分）', x1, y1 + 26);
    for (const [d, col] of [[base, '#8b979f'], [mine, '#0f7d86']]) { c.strokeStyle = col; c.lineWidth = 3; c.lineJoin = 'round'; c.beginPath(); d.forEach((p, i) => i ? c.lineTo(X(p.t), Y(p.h)) : c.moveTo(X(p.t), Y(p.h))); c.stroke(); const p = at(d, o.t); c.fillStyle = col; c.beginPath(); c.arc(X(p.t), Y(p.h), 5.5, 0, 7); c.fill(); c.strokeStyle = '#fff'; c.lineWidth = 2; c.stroke(); } c.strokeStyle = 'rgba(200,80,40,.55)'; c.lineWidth = 1.5; c.setLineDash([4, 4]); c.beginPath(); c.moveTo(X(o.t), y0); c.lineTo(X(o.t), y1); c.stroke(); c.setLineDash([]); }
  function txt() { $('lcV').textContent = o.c.toFixed(2) + ' mol/L'; $('lrV').textContent = o.r + '回'; $('ltV').textContent = o.t.toFixed(0) + '分'; const a = at(base, o.t), b = at(mine, o.t), A = CH.H0 - a.h, B = CH.H0 - b.h, v0 = (base[0].h - base[1].h), v1 = mine[0].h - mine[1].h; $('lbR').innerHTML = `<div><span>もと（0.10 mol/L・こすらない）</span><b>${A.toFixed(2)} μm</b><small>とけた厚さ・pH ${a.pH.toFixed(1)}</small></div><div class="me"><span>あなたの条件</span><b>${B.toFixed(2)} μm</b><small>とけた厚さ・pH ${b.pH.toFixed(1)}</small></div><div><span>くらべると</span><b>${o.t < .5 ? 'ー' : (B / A).toFixed(2) + '倍'}</b><small>はじめの速さは ${(v1 / v0).toFixed(2)}倍</small></div>`; }
  function set() { mine = dissolve(o.c, o.r); txt(); draw(); }
  const stop = () => { auto = false; }; $('lbC').oninput = e => { o.c = +e.target.value; stop(); set(); }; $('lbRb').oninput = e => { o.r = +e.target.value; stop(); set(); }; $('lbT').oninput = e => { o.t = +e.target.value; stop(); txt(); draw(); };
  document.querySelectorAll('[data-lb]').forEach(b => b.onclick = () => { const [C1, r] = b.dataset.lb.split(',').map(Number); o.c = C1; o.r = r; o.t = 0; auto = true; $('lbC').value = C1; $('lbRb').value = r; document.querySelectorAll('[data-lb]').forEach(q => q.classList.toggle('on', q === b)); set(); });
  let l = 0; const loop = ts => { if (!on) return; requestAnimationFrame(loop); const dt = Math.min(.05, (ts - l) / 1000 || 0); l = ts; ph += dt; if (auto && !RM) { o.t += dt * 3; if (o.t >= CH.TMAX) { o.t = CH.TMAX; auto = false; } $('lbT').value = o.t; txt(); } draw(); };
  size(); set(); new IntersectionObserver(e => { const v = e[0].isIntersecting; if (v && !on) { on = true; requestAnimationFrame(loop); } else if (!v) on = false; }).observe(cv); addEventListener('resize', () => { size(); draw(); }); window.__t.lab = o; }
const shareText = () => { const b = SV.best.map((x, i) => x ? `${LV[i].name}${x}点` : '').filter(Boolean).join('・'); return b ? `トイレ掃除シミュレーターで ${b}！ こすると ピカピカになる。` : 'トイレ掃除シミュレーターで、便器を ピカピカに みがきました！'; };
$('shareBtn').addEventListener('click', () => window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n#シミュラボ\n') + '&url=' + encodeURIComponent('https://shimulabo.com/sims/toilet-souji/'), '_blank', 'noopener'));
$('copyBtn').onclick = async () => { try { await navigator.clipboard.writeText(shareText() + '\nhttps://shimulabo.com/sims/toilet-souji/'); $('copyBtn').textContent = 'コピーしました'; setTimeout(() => $('copyBtn').textContent = '結果をコピー', 1600); } catch (e) { } };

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
    for s, _, _ in REL:
        assert os.path.isfile(os.path.join(ROOT, "sims", s, "index.html")), f"関連リンクのページがありません: {s}"
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{a_}</dd>" for q, a_ in FAQ)
    refs = "".join(f"<li>{r}</li>" for r in REFS)
    js = "\n".join([GL, SIM.replace("__K__", json.dumps(K)).replace("__CH__", json.dumps(CH)), ART, GAME.replace("__LV__", json.dumps(LV, ensure_ascii=False)), LAB])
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
{STYLE}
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
    <p class="ts-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead">{esc(LEAD)}</p>
    <p class="ts-note" style="font-weight:400">{NOTE}</p>
  </div>
{DANGER}{body}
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

<script>
(() => {{
"use strict";
{js}
}})();
</script>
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
