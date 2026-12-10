# -*- coding: utf-8 -*-
"""電車の混み具合シミュレーター（2026-12-10・リクエスト「電車の混み具合」／ジャンル：クルマ・乗り物）
   sims/densha-komiguai/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_densha_komiguai.py
   ① 架空の路線を朝6〜10時に走らせる（上から見た路線・駅のホームのズーム・車両ごとの混雑率の色）
   ② 時間帯別のグラフ（混雑の山／車両ごと／ダイヤ図） ③ 自分が乗る電車（何時何分・何号車）を追いかける
   ※ manin-densha（1両の中の体感）・jisa-shukkin（時差出勤で山をならす）とは主役がちがう（路線・駅・車両・おくれ）"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "densha-komiguai"
NAME = "電車の混み具合シミュレーター"
CAT = "クルマ・乗り物"
TITLE = "電車の混み具合シミュレーター｜駅・時間・車両でどう変わる？混雑率の色分け・だんご運転・すわれる車両｜シミュラボ"
DESC = ("郊外の始発駅から都心のターミナルまで、架空の路線に朝6時〜10時の電車を走らせて、駅ごと・時間ごと・車両ごとの混み具合を色で見るシミュレーター。"
        "運転本数、車両の数、階段の位置、電車のおくれを変えると混雑率がどう変わるか、何時何分の何号車に乗るとすわれるかまでたしかめられます。国土交通省の混雑率のめやすと最新の調査結果つき。")
OG_T = "電車の混み具合シミュレーター｜何時の何号車がすいている？"
OG_D = "朝6〜10時の電車を走らせて、駅・時間・車両ごとの混雑率を色で見よう。階段に近い車両はなぜ混む？ 1本おくれるとどうなる？ 10分早く出るとすわれる？"
H1 = "電車の混み具合シミュレーター<br>駅・時間・車両でどう変わる？"
LEAD = ("郊外の始発駅から都心のターミナルまで、朝6時から10時の電車を走らせてみましょう。駅に着くたびに人が降りて乗り、車両ごとの混雑率が色で変わっていきます。"
        "運転本数や階段の位置、電車のおくれを変えたり、「自分が乗る電車」を追いかけたりできます。")
NOTE = ("💌 このシミュレーターは、リクエスト「電車の混み具合」にこたえて作りました。"
        "混雑率の計算のしかたと色分けのめやすは国土交通省の資料、乗る時刻のかたよりは国土交通省のアンケート調査をもとにしています。"
        "路線と駅は架空で、各駅で乗る人・降りる人の割合などは、このページで決めた「設定（めやす）」です（くわしくは下の解説と参考資料）。")

# ---------- モデルの定数（JS と同じ値。本文の数字はここから入れる） ----------
# 駅：名前, 種類, 6〜10時に乗る人の割合（設定）, 着いたときに降りる人の割合（設定）, 「駅ごとにばらばら」のときの階段の位置 0=いちばん後ろ〜1=いちばん前（設定）
ST = [("ほしぞら野", "始発の駅（郊外）", 0.262, 0.0, 0.86),
      ("こもれび台", "住宅地の駅", 0.243, 0.0, 0.12),
      ("かざはな", "住宅地の駅", 0.217, 0.035, 0.5),
      ("ゆめの橋", "乗りかえ駅", 0.208, 0.31, 0.71),
      ("ひかり通り", "都心の駅", 0.07, 0.18, 0.29),
      ("まんなか中央", "都心のターミナル", 0.0, 1.0, 0.5)]
RUN = [4.5, 3.5, 5.0, 4.0, 3.5]      # 駅の間を走る時間（分）設定
# 通勤で電車に乗る時刻の分布（東京圏・2019年11月ごろ・774人）。5:30〜 から 30分ごと 10:00〜 まで（%）
# 国土交通省「鉄道の混雑緩和に資する情報提供に関するガイドライン（第1版）」参考2 鉄道利用者アンケート調査結果 p.6
BINS = [2.6, 4.5, 10.3, 17.3, 19.3, 21.3, 9.4, 5.8, 2.1, 1.3]
BIN_LAB = ["5:30〜", "6:00〜", "6:30〜", "7:00〜", "7:30〜", "8:00〜", "8:30〜", "9:00〜", "9:30〜", "10:00〜"]
CAP_E, CAP_M, SEAT_E, SEAT_M = 144, 155, 45, 51   # 1両の定員と座席（先頭車・中間車）。乗りものニュース掲載の通勤電車の諸元表より
D_BASE = 170900      # 6〜10時にこの路線に乗る人の数（設定）。はじめの設定でピーク1時間の平均が東京圏の平均（143%）に近くなるように決めた
DWN = 0.75           # 時刻表の停車時間（分）設定
DW0 = 0.3            # ドアを開けてしめるのにかかる最低の時間（分）設定
KD = 0.0024          # いちばん乗り降りの多い車両の1人あたりにのびる停車時間（分）設定
SEP = 1.0            # 前の電車が発車してから次の電車がホームに入れるまで（分）設定
LIM = 2.5            # これ以上は乗れないことにする混雑率（設定）
LAM = 3.0            # 階段からはなれるほど人がへる、そのへり方（両）設定
DWT = 0.6            # 終点で全員が降りる時間（分）設定
DELAY_T = 90         # おくれを入れる電車：始発駅を 7:30 以降で最初に出る電車（設定）
SD = 1               # おくれが起きる駅（こもれび台）
WALK_DEF = 0.52      # 「同じ電車でも…できるだけすいている場所から乗車している」あてはまる＋ややあてはまる 52.4%（2020年11月・東京圏＋大阪圏1,389人）
PPD = 4              # 点1つ＝4人

CARS10 = 2 * CAP_E + 8 * CAP_M
SEATS10 = 2 * SEAT_E + 8 * SEAT_M

# 国土交通省の資料（令和7年度）にある混雑率のめやす：混雑率, 原文, やさしい言い方, 色, 帯の名前
MEYASU = [(100, "座席につくか、座席前の吊革につかまるか、ドア付近の柱につかまることができる。", "すわるか、つりかわや柱につかまることができる。", "#4ade80", "100%〜150%"),
          (150, "肩が触れ合わない程度。ドア付近の人が多くなる。", "かたがふれ合わないくらい。ドアの近くの人が多くなる。", "#facc15", "150%〜180%"),
          (180, "肩が触れ合い、やや圧迫感がある。ドア付近の人は窮屈となり、体の向きを変えるのが困難となる。", "かたがふれ合い、少しおされる感じがする。ドアの近くはきゅうくつで、体の向きを変えにくい。", "#fb923c", "180%〜200%"),
          (200, "体が触れ合い、相当圧迫感がある。ドア付近の人は身動きがとれない。", "体がふれ合い、かなりおされる感じがする。ドアの近くの人は動けない。", "#ef4444", "200%以上")]
# 三大都市圏の主要区間の平均混雑率（国土交通省 資料1-2）：年度, 東京圏, 大阪圏, 名古屋圏
TREND = [("昭和50（1975）", 221, 199, 205), ("平成元（1989）", 202, 168, 175), ("平成20（2008）", 171, 130, 139), ("令和元（2019）", 163, 126, 132),
         ("令和2（2020）", 107, 103, 104), ("令和6（2024）", 139, 116, 126), ("令和7（2025）", 143, 117, 126)]
# 計算の例（国土交通省 資料2 令和7年度）：圏, 事業者・線, 区間, 時間帯, 両, 本, 輸送力, 輸送人員, 混雑率
EXAMPLES = [("東京圏", "東京地下鉄 東西線", "木場→門前仲町", "7:50〜8:50", 10, 27, 40500, 64800, 160),
            ("大阪圏", "大阪市高速電気軌道 御堂筋線", "梅田→淀屋橋", "8:00〜8:59", 10, 27, 36720, 48589, 132),
            ("名古屋圏", "名古屋市 東山線", "伏見→名古屋", "17:30〜18:30", 6, 20, 12382, 15850, 128)]
TOKYO_CAP, TOKYO_PAX = 944, 1345     # 東京圏31区間の輸送力・輸送人員（千人）令和7年度


def meyasu_table():
    rows = (f'<tr><td><b style="display:inline-block;min-width:5.4em;text-align:center;border-radius:8px;padding:2px 6px;background:#38bdf8;color:#082f49">100%未満</b></td>'
            "<td>（資料にめやすの文はありません）</td><td>定員より少ない。すわれる人もいる。</td></tr>")
    for pct, org, easy, col, lab in MEYASU:
        ink = "#ffffff" if pct == 200 else "#1c1917"
        rows += (f'<tr><td><b style="display:inline-block;min-width:5.4em;text-align:center;border-radius:8px;padding:2px 6px;background:{col};color:{ink}">{pct}%</b></td>'
                 f"<td>{org}</td><td>{easy}</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>混雑率</th><th>国土交通省の資料の文（令和7年度）</th><th>やさしく言うと</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def trend_table():
    rows = "".join(f"<tr><td><b>{y}年度</b></td><td>{a}%</td><td>{b}%</td><td>{c}%</td></tr>" for y, a, b, c in TREND)
    return ('<div class="tbl-scroll"><table><thead><tr><th>年度</th><th>東京圏（31区間）</th><th>大阪圏（20区間）</th><th>名古屋圏（8区間）</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def example_table():
    rows = ""
    for area, line, sec, tm, cars, n, cap, pax, pct in EXAMPLES:
        rows += (f"<tr><td>{area}</td><td><b>{line}</b><br>{sec}</td><td>{tm}</td><td>{cars}両 × {n}本</td><td>{cap:,}人</td><td>{pax:,}人</td>"
                 f"<td>{pax:,} ÷ {cap:,} ＝ <b>{pct}%</b></td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>地域</th><th>線・区間</th><th>いちばん混む1時間</th><th>編成・本数</th><th>輸送力</th><th>輸送人員</th><th>混雑率</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def bins_table():
    return ('<div class="tbl-scroll"><table><thead><tr><th>乗る時刻</th>' + "".join(f"<th>{l}</th>" for l in BIN_LAB) + "</tr></thead>"
            "<tbody><tr><td><b>人の割合</b></td>" + "".join(f"<td>{v}%</td>" for v in BINS) + "</tr></tbody></table></div>")


def station_table():
    rows = ""
    for i, (n, k, share, out, mix) in enumerate(ST):
        nxt = f"{RUN[i]:g}分" if i < len(RUN) else "―"
        rows += (f"<tr><td><b>{n}</b></td><td>{k}</td><td>{share * 100:.1f}%</td><td>{out * 100:.1f}%</td>"
                 f"<td>{'前から' if mix > .5 else '後ろから' if mix < .5 else 'まん中'}（{mix * 100:.0f}%の位置）</td><td>{nxt}</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>駅（架空）</th><th>種類</th><th>6〜10時に乗る人の割合</th><th>着いたときに降りる人の割合</th>'
            '<th>階段の位置（「駅ごとにばらばら」のとき）</th><th>次の駅まで</th></tr></thead>' f"<tbody>{rows}</tbody></table></div>")


FAQ = [
    ("混雑率とは何ですか？ どうやって計算しますか？",
     "混雑率は、電車がどのくらい混んでいるかをあらわす数字です。国土交通省の説明では「混雑率 ＝ 輸送人員 ÷ 輸送力 × 100（%）」で、輸送力は「車両の定員 × 車両の数 × 電車の本数」です。"
     "毎年発表される混雑率は、いちばん混む区間の、いちばん混む1時間の平均です。たとえば定員が合わせて1,000人の電車に1,500人が乗っていれば、混雑率は150%です。"),
    ("混雑率100%は「満員」という意味ですか？",
     "いいえ。混雑率100%は「定員ちょうど」という意味です。電車の定員は、座席の数（座席定員）と、立つ人の数（立席定員）を合わせた数なので、100%でも立っている人がいます。"
     "国土交通省の資料では、100%のめやすは「座席につくか、座席前の吊革につかまるか、ドア付近の柱につかまることができる」です。"),
    ("定員をこえて乗るのは、きまりに反しないのですか？",
     "反しません。国土交通省 中部運輸局の説明によると、電車の定員は、利用する人が快適に乗ることができる「サービス定員」で、それ以上乗ると危険だという「保安定員」とはちがいます。"
     "電車は十分な強さで造られているので、定員より多くの人が乗っても、すぐに事故につながるおそれはないとされています。"),
    ("同じ電車なのに、車両によって混み方がちがうのはなぜですか？",
     "多くの人が、ホームの階段やエスカレーターの近くで電車を待つからです。国土交通省のガイドラインにも、車両ごとの混雑のかたよりは「駅ホーム上の階段の位置などに依存することが多い」と書かれています。"
     "このシミュレーターで「空いている車両へ歩く人の割合」を0%にすると、階段の近くの車両だけがとても混みます。"),
    ("電車が1本おくれると、なぜその電車は混むのですか？",
     "前の電車との間があくと、そのあいだにホームに来た人が、みんなおくれた電車に乗ろうとするからです。乗り降りに時間がかかるので、おくれた電車はもっとおくれます。"
     "反対に、すぐ後ろの電車は待っている人が少ないので、すいたまま前の電車に追いつきます。電車がくっついて走るこのようすを「だんご運転」とよびます。"),
    ("何時ごろ、どの車両に乗るとすわれますか？",
     "路線や駅によってちがうので、決まった答えはありません。このシミュレーターでは、始発の駅から乗る、混む時間より早く乗る、階段から遠い車両に乗る、の3つが効きます。"
     "③で駅・時刻・号車をえらぶと、「10分早く出る」「2本見送る」「階段から遠い車両へ」のときとくらべられます。じっさいの電車の混み具合は、鉄道会社のアプリやウェブサイトで調べられることがあります。"),
    ("この路線や駅は、本当にあるのですか？",
     "ありません。路線も駅の名前も、このページのために作った架空のものです。各駅で乗る人・降りる人の割合、駅の間の時間、階段の近くに集まる強さなどは、このページで決めた設定（めやす）です。"
     "混雑率の計算のしかた、色分けのめやす、乗る時刻のかたより、1両の定員と座席の数は、下の「参考にした資料」の値を使っています。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "「人が多く乗るほど混む」「本数をふやすと混雑率が下がる」「階段の近くの車両が混む」「おくれた電車が混む」といったしくみを、かんたんな計算で見られるようにしたものです。"
     "じっさいの路線では、急行と各駅停車があったり、降りる駅の出口に近い車両をえらぶ人がいたり、日によって乗る人の数が変わったりします。数字はめやすとして見てください。"),
]
REL = [("manin-densha", "🚃", "満員電車 混雑率シミュレーター（1両の中のようす）"), ("jisa-shukkin", "🕗", "時差出勤の効果シミュレーター"),
       ("hinan-crowd", "🚪", "群衆避難シミュレーター"), ("tsukin", "⏱", "通勤時間の生涯コストシミュレーター"),
       ("kousaten-roundabout", "🔄", "交差点くらべシミュレーター（信号とラウンドアバウト）"), ("jutai", "🚗", "渋滞シミュレーター"),
       ("tsukin-car", "🚙", "車通勤 vs 電車通勤シミュレーター"), ("elevator-sim", "🛗", "エレベーター待ち時間シミュレーター")]

QUIZ = [
    ("問1　定員が合わせて1,528人の電車に、2,292人が乗っています。混雑率は何%？",
     f"<b>150%</b>。2,292 ÷ 1,528 ＝ 1.5 なので150%です。国土交通省のめやすでは「肩が触れ合わない程度。ドア付近の人が多くなる」です。"),
    ("問2　混雑率100%のとき、車内の人はみんなすわれる？",
     f"<b>すわれない</b>。定員は「座席の数＋立つ人の数」です。このページの10両の電車では、定員{CARS10:,}人のうち座席は{SEATS10}人分なので、100%のときは3人に2人が立っています。"),
    ("問3　電車の数を2倍にふやすと（乗る人の数は同じ）、混雑率はどうなる？",
     "<b>およそ半分になる</b>。混雑率＝輸送人員÷輸送力で、本数が2倍になると輸送力が2倍になるからです。①で「何分おき」を5分から2分30秒にして、たしかめてみましょう。"),
    ("問4　同じ電車の中で、いちばん混みやすいのはどの車両？",
     "<b>ホームの階段に近い車両</b>。多くの人が階段の近くで待つからです。「駅ごとにばらばら」にすると、駅によって混む車両が変わり、かたよりが小さくなります。"),
    ("問5　電車に乗るとき、先なのは「乗る人」と「降りる人」のどちら？",
     "<b>降りる人</b>。「降りる人が優先」です。ドアの近くに立っているときは、駅に着いたら一度ホームに出て、降りる人の通り道をあけましょう（トレたび「今さら聞けない鉄道利用のマナー・ルール」）。"),
]

SH_SUM = sum(BINS[1:9])
ARTICLE = f"""
<h2>このシミュレーターのしくみ</h2>
<p>郊外の始発駅「{ST[0][0]}」から、都心のターミナル「{ST[5][0]}」まで、6つの駅がある架空の路線です。朝6時から10時まで、決まった間かくで電車を走らせます。</p>
<ul>
<li><b>ホームに来る人</b>：それぞれの駅に、時刻に合わせた人数が来ます。時刻ごとの多さは、国土交通省のアンケート調査（東京圏で通勤する人が電車に乗る時刻）の割合を使っています。</li>
<li><b>どの車両の前で待つか</b>：階段の近くで待つ人と、ホーム全体に散らばって待つ人（空いている車両へ歩く人）に分かれます。</li>
<li><b>電車が着いたら</b>：先に人が降り、そのあと待っていた人が乗ります。混雑率が{LIM * 100:.0f}%（設定）になった車両には、それ以上乗れません。乗れなかった人は次の電車を待ちます。</li>
<li><b>停車時間</b>：乗り降りする人が多いほど、長くなります。時刻表より長くなると、電車がおくれます。</li>
<li><b>混雑率</b>：車両ごとに「乗っている人 ÷ 定員」で計算し、国土交通省のめやす（100・150・180・200%）で色を分けています。</li>
</ul>
<p>①の上の絵は路線を上から見たところ、下の絵は1つの駅のホームを上から見たところです。②は時間帯別のグラフ、③は自分が乗る電車の混み具合です。</p>

<h2>混雑率とは（国土交通省の定義）</h2>
<p>混雑率は、列車の中の混み具合をあらわす数字です。国土交通省 中部運輸局の用語の説明では、次の式で計算します。</p>
<p style="text-align:center;font-weight:800">混雑率 ＝ 輸送人員 ÷ 輸送力 × 100（%）　／　輸送力 ＝ 車両の定員 × 車両の数 × 電車の本数</p>
<p>国土交通省が毎年発表している混雑率は、「いちばん混む区間の、いちばん混む1時間の平均」です。発表された表から、計算の例を3つあげます（混雑率の高い順にならべた表ではありません）。</p>
{example_table()}
<p>東京圏の31区間を合わせると、令和7年度は輸送力が約{TOKYO_CAP}千人、輸送人員が約{TOKYO_PAX:,}千人で、{TOKYO_PAX:,} ÷ {TOKYO_CAP} ＝ 約1.43、つまり<b>143%</b>です。①の「ピーク1時間の平均」は、これと同じ考え方で計算しています。</p>

<h2>混雑率のめやす（100・150・180・200%）</h2>
<p>国土交通省の資料には、混雑率のめやすが絵と文でのっています。令和7年度の資料にあるのは、次の4つです。</p>
{meyasu_table()}
<p>資料には「混雑率の目安については、有識者等の意見も踏まえ、時代に即した表現に見直しています」と書かれています。平成29年度までの推移をのせた前の資料では、150%は「広げて楽に新聞を読める」、180%は「折りたたむなど無理をすれば新聞を読める」、200%は「体がふれあい相当圧迫感があるが、週刊誌程度なら何とか読める」で、250%（「電車がゆれるたびに体が斜めになって身動きができず、手も動かせない」）ものっていました。</p>
<p>このシミュレーターの色は、いまの資料の4つの数字で分けています。混雑率{LIM * 100:.0f}%は、このページで決めた「これ以上は乗れない」上限（設定）です。1両の中のようすは「<a href="../manin-densha/">満員電車 混雑率シミュレーター</a>」で見られます。</p>

<h2>三大都市圏の平均混雑率（令和7年度）</h2>
<p>国土交通省が令和8年（2026年）7月28日に発表した調査結果では、令和7（2025）年度の主要区間の平均混雑率は、<b>東京圏143%、大阪圏117%、名古屋圏126%</b>でした。前の年度とくらべて、東京圏は4ポイント、大阪圏は1ポイントふえ、名古屋圏は同じでした。</p>
{trend_table()}
<p>昭和50年度には東京圏で221%でしたが、電車の本数や車両をふやして輸送力を上げたことで、少しずつ下がってきました。令和2年度に大きく下がり、そのあとはまた少しずつ上がっています。</p>

<h2>定員は「座席＋立つ人」</h2>
<p>電車の定員は、<b>座席定員</b>（すわれる人の数）と<b>立席定員</b>（立つ人の数）を合わせた数です。国土交通省 中部運輸局の説明では、定員は車両の床の広さから計算されていて、利用する人が快適に乗ることができる「サービス定員」です。自動車や飛行機のような「それ以上乗ると危険」という定員（保安定員）とはちがいます。</p>
<p>立席定員は、座席とその前の部分をのぞいた床の広さを、1人あたりの広さで割って決めます（日本産業規格 JIS E 7103。解説記事による）。つりかわや手すりの数で決まるのではありません。</p>
<p>このシミュレーターでは、ある通勤電車の諸元表（乗りものニュース掲載）と同じ数を使いました。<b>中間の車両は定員{CAP_M}人（座席{SEAT_M}人＋立席{CAP_M - SEAT_M}人）、先頭の車両は定員{CAP_E}人（座席{SEAT_E}人＋立席{CAP_E - SEAT_E}人）</b>です。10両の電車では、定員{CARS10:,}人のうち、座席は{SEATS10}人分（約{SEATS10 / CARS10 * 100:.0f}%）です。国土交通省の表でも、10両の電車の輸送力は1両あたり約140〜152人で計算されています。</p>

<h2>なぜ車両によって混み方がちがう？</h2>
<p>国土交通省の「鉄道の混雑緩和に資する情報提供に関するガイドライン」には、<b>車両ごとの混雑のかたよりは、駅のホームの階段の位置などで決まることが多い</b>と書かれています。階段の近くに着く車両に、人が集まるからです。</p>
<p>同じ資料のアンケート調査（2020年11月、東京圏と大阪圏の1,389人）では、「同じ電車でも、混雑している車両や扉位置は避け、出来るだけすいている場所から乗車している」に「あてはまる」「ややあてはまる」と答えた人は、合わせて<b>52.4%</b>でした。①の「空いている車両へ歩く人の割合」のはじめの値（{WALK_DEF * 100:.0f}%）は、この数字に合わせています。</p>
<p>階段がどの駅でも同じ位置にあると、同じ車両ばかりが混みます。「駅ごとにばらばら」にすると、駅によって混む車両が変わるので、かたよりが小さくなります。</p>

<h2>1本おくれると、どうなる？（だんご運転）</h2>
<p>①の「電車のおくれ」を1分以上にすると、7時30分ごろに始発駅を出る電車が、2つ目の駅「{ST[SD][0]}」で止まります。たとえば電車が3分おきに走っているとき、1本が3分おくれると、前の電車との間が6分になり、ホームには<b>2本分の人</b>がたまります。</p>
<ul>
<li>おくれた電車は、2本分の人を乗せるので混みます。乗り降りに時間がかかり、次の駅でもおくれが広がります。</li>
<li>すぐ後ろの電車は、待っている人が少ないのですいています。でも前の電車を追いこせないので、後ろにつながって走ります。</li>
</ul>
<p>②の「ダイヤ図」に切りかえると、ななめの線（電車）がくっついていくようすが見えます。国土交通省の資料では、10分未満の小さなおくれの主な原因は「乗降時間の超過、ドアの再開閉、急病人等」で、令和6年11月の調査では、小さなおくれの原因の<b>63.9%</b>が旅客に関係するものでした（東京圏の46路線、平日20日間の349件）。</p>

<h2>電車のマナー（混んでいるときこそ）</h2>
<ul>
<li><b>降りる人が先</b>：降りる人が全員出てから、順番に乗ります（トレたび）。</li>
<li><b>ドアの近くで立ち止まらない</b>：できるだけ車内のおくや通路のほうへ進みます。ドアの近くに立っているときは、駅に着いたら一度ホームに出て、降りる人の通り道をあけます（トレたび）。</li>
<li><b>リュックは前にかかえるか、手に持つ</b>：背負ったままだと、後ろの人にぶつかったり通路をふさいだりします（トレたび）。</li>
<li><b>かけこみ乗車をしない</b>：ドアをもう一度開けることになり、電車がおくれる原因になります。</li>
</ul>
<p>日本民営鉄道協会の「2025年度 駅と電車内の迷惑行為ランキング」（5,202人が回答）では、「扉付近での滞留」が27.6%で総合4位でした。「乗降時のマナー」の中では、「扉付近での滞留（乗降を妨げる、奥に詰めない等）」が26.6%、「降りる人を待たずに乗り込む」が22.9%でした。</p>

<h2>学校の勉強とのつながり</h2>
<ul>
<li><b>小学校3・4年 社会</b>：市や県の交通のようす。住宅地から都心へ、朝にたくさんの人が電車で移動します。</li>
<li><b>小学校5年 算数</b>：「割合」と「単位量あたりの大きさ」。混雑率は「乗っている人 ÷ 定員」という割合で、百分率（%）であらわします。</li>
<li><b>中学校1年 数学</b>：「データの活用」。②の時間帯別のグラフは、どの時間に電車が混むかをあらわす分布のグラフです。山の形や、いちばん高いところを読み取ります。</li>
</ul>

<h2>たしかめクイズ</h2>
<div class="dk-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このページで使った値と設定（めやす）</h2>
<p>乗る時刻の割合は、国土交通省のアンケート調査（東京圏で鉄道で通勤していた774人が、2019年11月ごろに電車に乗っていた時刻）の値です。30分ごとの割合をなめらかにつないで使い、どの駅でも同じ形にしています。6時から10時までの合計は{SH_SUM:.1f}%です。</p>
{bins_table()}
<p>駅ごとの値は、このページで決めた設定です。</p>
{station_table()}
<ul>
<li>6時から10時までにこの路線に乗る人は、はじめの設定で{D_BASE:,}人です（設定）。はじめの設定（2分30秒おき・10両）のとき、ピーク1時間の平均が東京圏の平均（143%）に近くなるように決めました。</li>
<li>階段の近くで待つ人は、階段から{LAM:g}両はなれるごとに約37%にへるようにしています（設定）。空いている車両へ歩く人は、すべての車両に同じ数ずつ散らばります（設定）。</li>
<li>停車時間は、{DW0 * 60:.0f}秒＋「いちばん乗り降りの多い車両の人数 × {KD * 60:.2f}秒」です。電車全体の混雑率が150%をこえると、さらに長くなります（設定）。時刻表の停車時間は{DWN * 60:.0f}秒です（設定）。</li>
<li>前の電車が発車してから{SEP * 60:.0f}秒たつまで、次の電車はホームに入れません（設定）。</li>
<li>座席は、空いていれば必ずだれかがすわることにしています。「すわれる見こみ」は、空いた座席の数 ÷ その車両に乗る人の数です（先に車内で立っていた人が先にすわる、として計算）。</li>
<li>絵の中の点は、1つが{PPD}人です。四角い点はすわっている人、丸い点は立っている人です。</li>
</ul>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>電車はすべて各駅停車で、同じ長さです。急行や、とちゅうの駅から出る電車はありません。</li>
<li>降りる人は、どの車両からも同じ割合で降ります。じっさいは、降りる駅の出口に近い車両をえらぶ人がいます。</li>
<li>乗る人は、目の前の車両が満員でも、となりの車両に動きません。</li>
<li>階段は1つの駅に1か所です。じっさいの駅には、階段やエスカレーターがいくつもあります。</li>
<li>乗る人の数は毎日同じで、天気や曜日による変化はありません。都心から郊外へ向かう電車は走らせていません。</li>
<li>ホームの絵の大きさや人のならび方は、見やすいように変えています。数字（混雑率・人数）は計算した値です。</li>
</ul>

<h2>まとめ：混み具合は「時間」と「場所」で変わる</h2>
<p>同じ路線でも、電車の混み具合は、乗る時刻で大きく変わります。そして同じ電車の中でも、階段に近い車両と遠い車両で変わります。少し早い電車に乗る、ホームのはしまで歩く、といった小さな工夫で、すいた車両に乗れることがあります。みんなが散らばって乗ると、乗り降りが早くなり、電車もおくれにくくなります。</p>
"""

REFS = [
    "国土交通省 報道発表「平均混雑率が東京圏・大阪圏で増加、名古屋圏は横ばい～都市鉄道の混雑率調査結果を公表（令和7年度実績）～」（令和8年7月28日）https://www.mlit.go.jp/report/press/tetsudo04_hh_000139.html （東京圏143%・大阪圏117%・名古屋圏126%、混雑率は最混雑時間帯1時間の平均）",
    "国土交通省「資料1 三大都市圏の主要区間の平均混雑率の推移（2025）」https://www.mlit.go.jp/report/press/content/002016573.pdf （混雑率の目安 100・150・180・200%の文、昭和50年度からの推移、東京圏の輸送力・輸送人員）",
    "国土交通省「資料2 三大都市圏の主要区間の混雑率（2025）」https://www.mlit.go.jp/report/press/content/002015141.pdf （区間ごとの時間帯、編成・本数、輸送力、輸送人員、混雑率）",
    "国土交通省「三大都市圏における主要区間の平均混雑率・輸送力・輸送人員の推移」（平成29年度までの資料）https://www.mlit.go.jp/common/001245346.pdf （見直し前の混雑率の目安。250%の文をふくむ）",
    "国土交通省 中部運輸局「鉄道用語」https://wwwtb.mlit.go.jp/chubu/tetsudou/yougo.html （混雑率＝輸送人員÷輸送力×100、輸送力＝車両定員×組成数×列車本数）",
    "国土交通省 中部運輸局「よくある質問（鉄道関係）Q&A」https://wwwtb.mlit.go.jp/chubu/goiken/faq_railroad.pdf （定員は座席定員と立席定員を合わせたもの、車両の床面積によって算定、サービス定員と保安定員のちがい）",
    "国土交通省「鉄道の混雑緩和に資する情報提供に関するガイドライン（第1版）」（令和3年3月）https://www.mlit.go.jp/tetudo/content/001403571.pdf （車両間の混雑の偏在は駅ホーム上の階段の位置などに依存することが多い／参考2 鉄道利用者アンケート調査結果：乗車時刻の分布、すいている場所から乗車している人の割合）",
    "国土交通省 報道発表資料「東京圏の鉄道路線の遅延「見える化」（令和6年度）」（令和8年4月10日）https://www.mlit.go.jp/report/press/content/001995846.pdf （小規模な遅延の原因は旅客関係が63.9%、小規模な遅延の主な原因＝乗降時間の超過、ドアの再開閉、急病人等）",
    "乗りものニュース「諸元表『小田急電鉄5000形電車』」https://trafficnews.jp/post/91221 （中間車 定員155人＝座席51＋立席104、先頭車 定員144人＝座席45＋立席99）",
    "川辺謙一「《電車の定員》通勤電車の『混雑率100％』の元となる『座席定員』『立席定員』の数値はどうやって決まるのか？」マネーポストWEB（2025年8月10日）https://www.moneypost.jp/1304129 （JIS E 7103 による立席定員の考え方）",
    "一般社団法人 日本民営鉄道協会「2025年度 駅と電車内の迷惑行為ランキング」https://www.mintetsu.or.jp/activity/enquete/2025.html （調査期間2025年10月1日〜11月30日、回答5,202名。扉付近での滞留 27.6%・総合4位ほか）",
    "トレたび（交通新聞社・JRグループ協力）「親子で振り返ろう！ 今さら聞けない鉄道利用のマナー・ルール」https://www.toretabi.jp/railway_info/entry-24688.html （降りる人が優先、ドアの近くに立ち止まらない、リュックは体の前に）",
    "路線・駅名、各駅で乗る人・降りる人の割合、駅の間の時間、階段の近くに集まる強さ、停車時間の式、乗れなくなる上限（250%）、6〜10時に乗る人の数は、このページで決めた設定（めやす）です。実在の路線・駅・鉄道会社とは関係ありません。",
]

STAGE = r"""
<style>
.panel h2.dk-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.dk-h:first-child{margin-top:0}
.dk-clock{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:0 0 8px}
.dk-clock b{font-size:26px;font-variant-numeric:tabular-nums;color:#0f172a;line-height:1;min-width:3.4em}
.dk-clock span{font-size:12.5px;color:var(--ink-2);font-weight:700;line-height:1.5}
#dkLine{display:block;width:100%;aspect-ratio:16/4.7;border-radius:14px 14px 0 0;background:#eaf2ea;touch-action:pan-y;cursor:pointer;border:1px solid #cbd5e1;border-bottom:0}
#dkZoom{display:block;width:100%;aspect-ratio:16/5.7;border-radius:0 0 14px 14px;background:#f8fafc;touch-action:pan-y;border:1px solid #cbd5e1}
#dkChart{display:block;width:100%;aspect-ratio:16/7;border-radius:14px;background:#fff;border:1px solid #cbd5e1;touch-action:pan-y}
#dkRide{display:block;width:100%;aspect-ratio:16/6;border-radius:14px;background:#fff;border:1px solid #cbd5e1;touch-action:pan-y;margin-top:10px}
.dk-legend{display:flex;flex-wrap:wrap;gap:4px 10px;margin:8px 0 0;font-size:12px;color:var(--ink-2);font-weight:700;align-items:center}
.dk-legend i{display:inline-block;width:14px;height:14px;border-radius:4px;vertical-align:-2px;margin-right:4px}
.dk-legend span{white-space:nowrap}
.dk-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.dk-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.dk-ctrl .btn{width:auto;padding:11px 18px;min-height:44px}
.dk-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px;align-items:center}
.dk-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 12px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px;min-width:44px}
.dk-chips button.on{background:#eff6ff;border-color:#1d4ed8;color:#1e3a8a}
.dk-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px}
.dk-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4px 18px;margin-top:6px}
.dk-slider{margin-top:10px;min-width:0}
.dk-slider label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:14px;margin-bottom:2px}
.dk-slider label b{font-size:17px;color:#1d4ed8;font-variant-numeric:tabular-nums;white-space:nowrap}
.dk-slider input[type=range]{width:100%;height:34px;accent-color:#1d4ed8}
.dk-slider small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.5}
.dk-sw{display:inline-flex;align-items:center;gap:8px;border:1.5px solid var(--line);border-radius:999px;padding:6px 12px;font-size:13px;font-weight:800;cursor:pointer;min-height:40px;background:#fff;user-select:none;margin-top:4px}
.dk-sw input{width:18px;height:18px;accent-color:#1d4ed8}
.dk-sw:has(input:checked){background:#eff6ff;border-color:#1d4ed8;color:#1e3a8a}
.dk-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:12px}
.dk-sum div{background:#f1f5f9;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.dk-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.dk-sum b{display:block;font-size:19px;color:#0f172a;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.dk-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.dk-note{font-size:13.5px;color:var(--ink);background:#f1f5f9;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7}
.dk-src{font-size:12px;color:var(--ink-2);margin:6px 0 0;line-height:1.6}
.dk-opts{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:10px}
.dk-opt{border:2px solid var(--line);border-radius:12px;padding:10px 10px 9px;background:#fff;min-width:0;font-size:12.5px;line-height:1.6}
.dk-opt h3{margin:0 0 4px;font-size:13.5px;display:flex;align-items:center;gap:6px;line-height:1.35}
.dk-opt h3 i{width:12px;height:12px;border-radius:50%;display:inline-block;flex:0 0 auto}
.dk-opt .r{display:block;font-size:22px;font-weight:900;font-variant-numeric:tabular-nums;line-height:1.2}
.dk-opt .tag{display:inline-block;border-radius:999px;padding:1px 8px;font-weight:800;font-size:12px;margin:3px 0}
.dk-opt .cells{display:flex;gap:2px;margin:5px 0 3px}
.dk-opt .cells span{flex:1;height:10px;border-radius:2px;min-width:0}
.dk-opt small{display:block;color:var(--ink-2);font-size:11.5px;line-height:1.5;overflow-wrap:anywhere}
.dk-end{background:linear-gradient(135deg,#eff6ff,#f0fdf4);border:1px solid #bfdbfe;border-radius:14px;padding:14px 16px;margin-top:14px;font-size:14px;line-height:1.8}
.dk-end b{color:#1d4ed8}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:600px}
.dk-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.dk-quiz summary{cursor:pointer;font-weight:700}
.dk-quiz p{margin:8px 0 2px}
@media (max-width:760px){.dk-sum{grid-template-columns:repeat(2,minmax(0,1fr))}.dk-opts{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#dkLine{aspect-ratio:16/9.8}#dkZoom{aspect-ratio:10/6.7}#dkChart{aspect-ratio:4/3.1}#dkRide{aspect-ratio:16/10.5}.dk-grid{grid-template-columns:1fr}.dk-ctrl .btn{padding:11px 13px}.dk-chips button{padding:8px 10px}.dk-sum b{font-size:17px}.dk-clock b{font-size:23px}.dk-opt .r{font-size:19px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="dk-h">① 朝6時〜10時の電車を走らせる</h2>
    <div class="dk-clock"><b id="dkClock">6:00</b><span id="dkLive"></span></div>
    <canvas id="dkLine" aria-label="上から見た架空の路線。郊外の始発駅から都心のターミナルまで電車が走り、車両ごとの混雑率が色で変わります。駅をおすと下の絵がその駅になります"></canvas>
    <canvas id="dkZoom" aria-label="1つの駅のホームを上から見た絵。電車が着くとドアごとに人が降りて乗り、車両ごとの混雑率の色が変わります"></canvas>
    <div class="dk-legend" aria-label="混雑率の色分け">
      <span><i style="background:#38bdf8"></i>100%未満</span><span><i style="background:#4ade80"></i>100%〜</span><span><i style="background:#facc15"></i>150%〜</span>
      <span><i style="background:#fb923c"></i>180%〜</span><span><i style="background:#ef4444"></i>200%〜</span><span><i style="background:#86198f"></i>250%（もう乗れない）</span><span>● 立つ人</span><span><b style="color:#0f766e">■</b> すわる人</span><span><b style="color:#2563eb">●</b> 待つ人</span><span><b style="color:#ea580c">●</b> 降りる人</span><span>（点1つ＝4人）</span>
    </div>
    <div class="dk-chips" id="dkSt" role="group" aria-label="下の絵で見る駅"><span class="dk-lab">🔍 見る駅</span></div>
    <div class="dk-ctrl">
      <button class="btn btn-primary" id="dkPlay" type="button">▶ 走らせる</button>
      <button class="btn btn-ghost" id="dkReset" type="button">↩ 6時から</button>
      <button class="btn btn-ghost" id="dkSkip" type="button">⏭ 10時まで一気に</button>
    </div>
    <div class="dk-chips" id="dkSpeed" role="group" aria-label="時間の進む速さ"><span class="dk-lab">速さ</span>
      <button type="button" data-v="0.4">ゆっくり</button><button type="button" data-v="2">ふつう</button><button type="button" data-v="8">早送り</button>
    </div>
    <p class="dk-hint">上の絵の駅や電車をおすと、下の絵がその駅（その電車）になります。「ゆっくり」にすると、人が降りて乗るようすがよく見えます。</p>

    <div class="dk-chips" id="dkPre" role="group" aria-label="ためしてみる設定"><span class="dk-lab">ためす</span>
      <button type="button" data-p="def">はじめの設定</button><button type="button" data-p="few">本数をへらす（5分おき）</button>
      <button type="button" data-p="stairs">みんな階段の近くで待つ</button><button type="button" data-p="mix">階段を駅ごとにばらばらに</button><button type="button" data-p="delay">1本が4分おくれる</button>
    </div>
    <div class="dk-grid">
      <div class="dk-slider">
        <label for="dkHead"><span>🚃 運転本数（何分おき）</span><b id="dkHeadV"></b></label>
        <input type="range" id="dkHead" min="2" max="10" step="0.5" value="2.5" aria-label="何分おきに電車が来るか">
      </div>
      <div class="dk-slider">
        <label for="dkDem"><span>🧍 乗る人の多さ</span><b id="dkDemV"></b></label>
        <input type="range" id="dkDem" min="50" max="150" step="5" value="100" aria-label="乗る人の多さ">
      </div>
      <div class="dk-slider">
        <label for="dkStairs"><span>🪜 階段の位置（すべての駅）</span><b id="dkStairsV"></b></label>
        <input type="range" id="dkStairs" min="0" max="100" step="1" value="80" aria-label="ホームの階段の位置">
        <label class="dk-sw"><input type="checkbox" id="dkMix"><span>駅ごとにばらばらにする</span></label>
      </div>
      <div class="dk-slider">
        <label for="dkWalk"><span>🚶 空いている車両へ歩く人の割合</span><b id="dkWalkV"></b></label>
        <input type="range" id="dkWalk" min="0" max="100" step="1" value="52" aria-label="空いている車両へ歩く人の割合">
        <small>のこりの人は、階段の近くで待ちます。</small>
      </div>
      <div class="dk-slider">
        <label for="dkDelay"><span>⚠ 電車のおくれ（7時30分ごろの1本）</span><b id="dkDelayV"></b></label>
        <input type="range" id="dkDelay" min="0" max="8" step="1" value="0" aria-label="電車のおくれ">
        <small id="dkDelayS"></small>
      </div>
      <div class="dk-slider">
        <label><span>🚋 車両の数</span><b id="dkCarsV"></b></label>
        <div class="dk-chips" id="dkCars" role="group" aria-label="車両の数" style="margin-top:2px">
          <button type="button" data-v="6">6両</button><button type="button" data-v="8">8両</button><button type="button" data-v="10">10両</button><button type="button" data-v="12">12両</button><button type="button" data-v="15">15両</button>
        </div>
      </div>
    </div>
    <div class="dk-sum">
      <div><span>いちばん混んだ電車</span><b id="rPeak"></b><small id="rPeakS"></small></div>
      <div><span>ピーク1時間の平均</span><b id="rHour"></b><small id="rHourS"></small></div>
      <div><span>いちばん混んだ車両</span><b id="rCar"></b><small id="rCarS"></small></div>
      <div><span>おくれ・乗れなかった人</span><b id="rLate"></b><small id="rLateS"></small></div>
    </div>
    <p class="dk-note" id="dkNote" aria-live="polite"></p>
    <p class="dk-src">色分けは、国土交通省の資料にある混雑率のめやす（100・150・180・200%）に合わせています。「ピーク1時間の平均」は、国土交通省の調査と同じ「いちばん混む区間の、いちばん混む1時間の 輸送人員÷輸送力」です。路線と駅は架空で、乗る人の数などは設定（めやす）です。</p>

    <h2 class="dk-h">② 時間帯別のグラフ：混雑の山ができていく</h2>
    <div class="dk-chips" id="dkView" role="group" aria-label="グラフの種類"><span class="dk-lab">グラフ</span>
      <button type="button" data-v="yama">混雑の山</button><button type="button" data-v="cars">車両ごと</button><button type="button" data-v="dia">ダイヤ図（おくれ）</button>
    </div>
    <canvas id="dkChart" style="margin-top:8px" aria-label="時間帯別の混雑率のグラフ。電車が走るにつれて、7時台から8時台に山ができていきます"></canvas>
    <p class="dk-src" id="dkChartCap"></p>

    <h2 class="dk-h">③ 自分が乗る電車：何時何分の、何号車？ すわれる？</h2>
    <div class="dk-chips" id="dkRS" role="group" aria-label="乗る駅"><span class="dk-lab">乗る駅</span></div>
    <div class="dk-slider">
      <label for="dkRT"><span>🕖 ホームに着く時刻</span><b id="dkRTV"></b></label>
      <input type="range" id="dkRT" min="0" max="220" step="1" value="95" aria-label="ホームに着く時刻">
    </div>
    <div class="dk-chips" id="dkRC" role="group" aria-label="乗る車両"><span class="dk-lab">号車</span></div>
    <p class="dk-hint" id="dkRHint"></p>
    <div class="dk-opts" id="dkOpts" aria-live="polite"></div>
    <canvas id="dkRide" aria-label="自分が乗っている車両の混雑率が、駅を進むごとにどう変わるかの折れ線グラフ。4つの乗り方をくらべます"></canvas>
    <div class="dk-ctrl"><button class="btn btn-primary" id="dkFollow" type="button">🔍 この電車を上の絵で追いかける</button></div>
    <p class="dk-src">「すわれる見こみ」は、空いた座席の数 ÷ その車両に乗る人の数で計算しためやすです。1号車がいちばん後ろ、数字の大きい車両が前（都心側）です。</p>

    <div class="dk-end" id="dkEnd"></div>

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
  const hh = (a, b) => { let x = (Math.imul(a | 0, 374761393) + Math.imul(b | 0, 668265263)) | 0; x = Math.imul(x ^ (x >>> 13), 1274126177); return ((x ^ (x >>> 16)) >>> 0) / 4294967296; };

  /*CORE-BEGIN*/
  // ---------- 定数（出どころは記事の「参考にした資料」と「設定」） ----------
  const ST = __ST__, RUN = __RUN__, BINS = __BINS__;
  const NS = ST.length, D_BASE = __DBASE__, DWN = __DWN__, DW0 = __DW0__, KD = __KD__, SEP = __SEP__, LIM = __LIM__, LAM = __LAM__, DWT = __DWT__, DELAY_T = __DELAYT__, SD = __SD__;
  const CAP_E = __CAPE__, CAP_M = __CAPM__, SEAT_E = __SEATE__, SEAT_M = __SEATM__;
  // 乗る時刻の分布（30分ごとの%）をなめらかにつないで、6:00〜10:00 の合計が1になるようにする
  function vden(t) { const x = (t + 15) / 30; if (x <= 0) return BINS[0]; if (x >= BINS.length - 1) return BINS[BINS.length - 1]; const i = Math.floor(x); return BINS[i] + (BINS[i + 1] - BINS[i]) * (x - i); }
  const FT0 = -45, FDT = 0.25, FN = Math.round((320 - FT0) / FDT);
  const FCUM = (() => { const a = new Float64Array(FN + 1); for (let i = 1; i <= FN; i++) a[i] = a[i - 1] + (vden(FT0 + (i - 1) * FDT) + vden(FT0 + i * FDT)) / 2 * FDT; const i0 = Math.round((0 - FT0) / FDT), i1 = Math.round((240 - FT0) / FDT), nrm = a[i1] - a[i0]; for (let i = 0; i <= FN; i++) a[i] /= nrm; return a; })();
  const FNORM = (() => { let s = 0; for (let t = 0; t < 240; t += FDT) s += (vden(t) + vden(t + FDT)) / 2 * FDT; return s; })();
  function Fc(t) { const x = clamp((t - FT0) / FDT, 0, FN), i = Math.min(FN - 1, Math.floor(x)); return FCUM[i] + (FCUM[i + 1] - FCUM[i]) * (x - i); }
  const hm = t => { const m = Math.floor(t + 1e-6) + 360; return Math.floor(m / 60) + ':' + String(m % 60).padStart(2, '0'); };
  const sum = a => { let s = 0; for (let i = 0; i < a.length; i++) s += a[i]; return s; };

  function compute(P) {
    const N = P.cars, h = P.headway, w = P.walk, D = D_BASE * P.demand;
    const cap = [], seat = []; let capT = 0, seatT = 0;
    for (let i = 0; i < N; i++) { const e = i === 0 || i === N - 1; cap.push(e ? CAP_E : CAP_M); seat.push(e ? SEAT_E : SEAT_M); capT += cap[i]; seatT += seat[i]; }
    const W = [], SP = [];
    for (let s = 0; s < NS; s++) {
      const p = P.mix ? ST[s].mix : P.stairs; SP.push(p);
      const c = p * (N - 1), raw = []; let sm0 = 0;
      for (let i = 0; i < N; i++) { raw.push(Math.exp(-Math.abs(i - c) / LAM)); sm0 += raw[i]; }
      W.push(raw.map(v => (1 - w) * v / sm0 + w / N));
    }
    const off = [0]; for (let s = 1; s < NS; s++) off.push(off[s - 1] + RUN[s - 1] + DWN);
    const acc0 = off.map(o => o - h);
    const n = Math.floor(240 / h + 1e-9) + 1;
    const kd = Math.min(n - 1, Math.ceil(DELAY_T / h - 1e-9));
    const left = []; for (let s = 0; s < NS; s++) left.push(new Array(N).fill(0));
    const prevCut = acc0.slice(), tr = [];
    let leftTot = 0;
    for (let k = 0; k < n; k++) {
      const T = { k, arr: [], dep: [], cut: [], load: [], q0: [], al: [], bo: [], lf: [], boS: [], alS: [], rate: [], late: [] };
      let L = new Array(N).fill(0);
      for (let s = 0; s < NS; s++) {
        let a = s === 0 ? k * h - DWN : T.dep[s - 1] + RUN[s - 1];
        if (k > 0) a = Math.max(a, tr[k - 1].dep[s] + SEP);
        T.arr.push(a);
        const q0 = new Array(N), al = new Array(N), bo = new Array(N), lf = new Array(N), nl = new Array(N);
        if (s === NS - 1) {
          for (let i = 0; i < N; i++) { q0[i] = 0; al[i] = L[i]; bo[i] = 0; lf[i] = 0; nl[i] = 0; }
          T.dep.push(a + DWT); T.cut.push(a + DWT);
        } else {
          const ex = (P.delay > 0 && k === kd && s === SD) ? P.delay : 0;
          const cut = a + DW0 + ex, dF = Math.max(0, Fc(cut) - Fc(prevCut[s])), k0 = D * ST[s].share;
          let mx = 0, tot = 0;
          for (let i = 0; i < N; i++) {
            q0[i] = left[s][i] + k0 * W[s][i] * dF;
            al[i] = L[i] * ST[s].out;
            const room = Math.max(0, LIM * cap[i] - (L[i] - al[i]));
            bo[i] = Math.min(q0[i], room); lf[i] = q0[i] - bo[i]; nl[i] = L[i] - al[i] + bo[i];
            if (al[i] + bo[i] > mx) mx = al[i] + bo[i]; tot += nl[i]; leftTot += lf[i];
            left[s][i] = lf[i];
          }
          const need = DW0 + ex + KD * mx * (1 + Math.max(0, tot / capT - 1.5) * 0.5);
          T.dep.push(Math.max(a + need, k * h + off[s])); T.cut.push(cut); prevCut[s] = cut;
        }
        T.q0.push(q0); T.al.push(al); T.bo.push(bo); T.lf.push(lf); T.load.push(nl); T.boS.push(sum(bo)); T.alS.push(sum(al));
        T.rate.push(sum(nl) / capT); T.late.push(T.dep[s] - (k * h + off[s] + (s === NS - 1 ? DWT - DWN : 0)));
        L = nl;
      }
      T.maxRate = 0; T.maxSec = 0;
      for (let s = 0; s < NS - 1; s++) if (T.rate[s] > T.maxRate) { T.maxRate = T.rate[s]; T.maxSec = s; }
      T.carMax = 0; T.carMaxI = 0; T.carMin = 9; T.carMinI = 0;
      for (let i = 0; i < N; i++) { const r = T.load[T.maxSec][i] / cap[i]; if (r > T.carMax) { T.carMax = r; T.carMaxI = i; } if (r < T.carMin) { T.carMin = r; T.carMinI = i; } }
      T.maxLate = Math.max.apply(null, T.late.slice(0, NS - 1));
      tr.push(T);
    }
    // まとめ
    let pk = tr[0], cm = { rate: 0, k: 0, s: 0, i: 0 }, ml = { v: 0, k: 0, s: 0 };
    for (const T of tr) {
      if (T.maxRate > pk.maxRate) pk = T;
      for (let s = 0; s < NS - 1; s++) { if (T.late[s] > ml.v) ml = { v: T.late[s], k: T.k, s }; for (let i = 0; i < N; i++) { const r = T.load[s][i] / cap[i]; if (r > cm.rate) cm = { rate: r, k: T.k, s, i }; } }
    }
    let p1 = { rate: 0, s: 0, t0: 0, n: 0 };
    for (let s = 0; s < NS - 1; s++) {
      let b = 0, acc = 0;
      for (let a = 0; a < n; a++) {
        while (b < n && tr[b].dep[s] < tr[a].dep[s] + 60) { acc += tr[b].rate[s]; b++; }
        if (tr[a].dep[s] + 60 <= tr[n - 1].dep[s] + h + 1e-6 || a === 0) { const r = acc / (b - a); if (r > p1.rate) p1 = { rate: r, s, t0: tr[a].dep[s], n: b - a }; }
        acc -= tr[a].rate[s];
      }
    }
    return { P: Object.assign({}, P), N, n, D, cap, seat, capT, seatT, W, SP, off, acc0, tr, kd,
      peak: { rate: pk.maxRate, k: pk.k, s: pk.maxSec, time: pk.dep[pk.maxSec] }, peak1h: p1, carMax: cm, maxLate: ml, left: leftTot, tEnd: tr[n - 1].dep[NS - 1] + 1 };
  }
  // 時刻 t に、電車 T がどこにいて、何人乗せているか
  function trainAt(T, t) {
    if (t < T.arr[0] - 0.6 || t >= T.dep[NS - 1]) return null;
    if (t < T.arr[0]) return { s: -1, f: 1 - (T.arr[0] - t) / 0.6, dwell: false, load: null };
    for (let s = 0; s < NS; s++) {
      if (t < T.dep[s]) return { s, f: 0, dwell: true, load: s > 0 ? T.load[s - 1] : null, p: (t - T.arr[s]) / (T.dep[s] - T.arr[s]) };
      if (s < NS - 1 && t < T.arr[s + 1]) return { s, f: (t - T.dep[s]) / (T.arr[s + 1] - T.dep[s]), dwell: false, load: T.load[s] };
    }
    return null;
  }
  function totals(R, t) {
    let b = 0, a = 0, on = 0, arrv = 0, run = 0;
    for (const T of R.tr) {
      let last = -1;
      for (let s = 0; s < NS; s++) if (T.dep[s] <= t) { b += T.boS[s]; a += T.alS[s]; last = s; }
      if (last >= 0 && last < NS - 1) { on += sum(T.load[last]); }
      if (t >= T.arr[0] && t < T.dep[NS - 1]) run++;
    }
    for (let s = 0; s < NS - 1; s++) arrv += R.D * ST[s].share * (Fc(Math.max(t, R.acc0[s])) - Fc(R.acc0[s]));
    return { boarded: b, alighted: a, onboard: on, arrived: arrv, waiting: arrv - b, running: run };
  }
  // 自分が乗る電車：駅 S に時刻 time に着いて、car 号車に乗る（skip 本見送る）
  function ride(R, o) {
    const S = clamp(o.station | 0, 0, NS - 2), c = clamp((o.car | 0) - 1, 0, R.N - 1);
    let tm = o.time; if (typeof tm === 'string') { const m = tm.split(':'); tm = (+m[0]) * 60 + (+m[1]) - 360; }
    let k = -1; for (let i = 0; i < R.n; i++) if (R.tr[i].cut[S] >= tm) { k = i; break; }
    if (k < 0) return null; k += (o.skip | 0); if (k >= R.n) return null;
    const T = R.tr[k], rates = [], avg = [], seat = R.seat[c];
    for (let s = S; s < NS - 1; s++) { rates.push(T.load[s][c] / R.cap[c]); avg.push(T.rate[s]); }
    const Lb = S > 0 ? T.load[S - 1][c] : 0, f = ST[S].out, sd = Math.min(seat, Lb);
    const freed = seat - sd * (1 - f), stand = (Lb - sd) * (1 - f), forB = Math.max(0, freed - stand), bo = T.bo[S][c];
    const p0 = bo > 1e-9 ? Math.min(1, forB / bo) : (forB > 0 ? 1 : 0);
    let stay = 1 - p0; const by = [p0];
    for (let s = S + 1; s < NS - 1; s++) {
      const L2 = T.load[s - 1][c], s2 = Math.min(seat, L2), f2 = ST[s].out, fr = s2 * f2, st2 = (L2 - s2) * (1 - f2);
      const p = st2 > 1e-9 ? Math.min(1, fr / st2) : 1; stay *= (1 - p); by.push(1 - stay);
    }
    return { train: k + 1, k, station: S, car: c + 1, dep: T.dep[S], depText: hm(T.dep[S]), wait: Math.max(0, T.dep[S] - tm), arrive: T.arr[NS - 1], arriveText: hm(T.arr[NS - 1]),
      rideMin: T.arr[NS - 1] - T.dep[S], rates, trainRates: avg, maxRate: Math.max.apply(null, rates), seat: p0, seatLater: by[by.length - 1], seatBy: by,
      full: T.lf[S][c] > 0.5, late: T.late[S] };
  }
  /*CORE-END*/

  // ---------- 見た目 ----------
  const PPD = __PPD__, WALK_DEF = __WALK__;
  const BC = ['#38bdf8', '#4ade80', '#facc15', '#fb923c', '#ef4444', '#86198f'];
  const BT = ['#e0f2fe', '#dcfce7', '#fef9c3', '#ffedd5', '#fee2e2', '#f5d0fe'];
  const BI = ['#082f49', '#052e16', '#422006', '#431407', '#ffffff', '#ffffff'];
  const band = r => r < 1 ? 0 : r < 1.5 ? 1 : r < 1.8 ? 2 : r < 2 ? 3 : r < LIM - 0.005 ? 4 : 5;
  const pct = r => Math.round(r * 100) + '%';
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  const DEF = { headway: 2.5, cars: 10, demand: 1, stairs: 0.8, mix: false, walk: WALK_DEF, delay: 0 };
  const st = { P: Object.assign({}, DEF), t: -2, play: false, speed: 2, zs: 3, follow: -1, view: 'yama', calm: !!(MQ && MQ.matches), done: false,
    rS: 1, rT: 95, rC: 8 };
  let R = compute(st.P), TT = 0, RD = null;
  const cvL = $('dkLine'), cvZ = $('dkZoom'), cvC = $('dkChart'), cvR = $('dkRide');

  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1);
    const pw = Math.round(w * d), ph = Math.round(h * d);
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    const x = c.getContext('2d'); x.setTransform(d, 0, 0, d, 0, 0); return [w, h, x, d];
  }
  function rr(c, x, y, w, h, r) { c.beginPath(); if (c.roundRect) c.roundRect(x, y, w, h, r); else c.rect(x, y, w, h); }
  function txt(c, s, x, y, size, col, align, bold) { c.font = (bold ? '800 ' : '600 ') + size + 'px ' + FONT; c.fillStyle = col; c.textAlign = align || 'left'; c.textBaseline = 'middle'; c.fillText(s, x, y); }

  // ホームで待っている人（駅 s・時刻 t・車両ごと）と、いま停車中の電車
  function queueAt(s, t) {
    const tr = R.tr, N = R.N; let kL = -1, lo = 0, hi = tr.length - 1;
    while (lo <= hi) { const m = (lo + hi) >> 1; if (tr[m].dep[s] <= t) { kL = m; lo = m + 1; } else hi = m - 1; }
    const nx = kL + 1 < tr.length ? tr[kL + 1] : null, q = new Array(N), k0 = R.D * ST[s].share, Ws = R.W[s];
    const from = kL >= 0 ? tr[kL].cut[s] : R.acc0[s], base = kL >= 0 ? tr[kL].lf[s] : null;
    if (nx && t >= nx.cut[s] && s < NS - 1) {
      const u2 = nx.dep[s] - nx.cut[s] > 1e-6 ? sm((t - nx.cut[s]) / (nx.dep[s] - nx.cut[s])) : 1, dF = Fc(t) - Fc(nx.cut[s]);
      for (let i = 0; i < N; i++) q[i] = nx.q0[s][i] - nx.bo[s][i] * u2 + k0 * Ws[i] * dF;
      return { q, T: nx, u1: 1, u2, prev: kL };
    }
    const dF = Math.max(0, Fc(t) - Fc(from));
    for (let i = 0; i < N; i++) q[i] = (base ? base[i] : 0) + k0 * Ws[i] * dF;
    if (nx && t >= nx.arr[s]) return { q, T: nx, u1: sm((t - nx.arr[s]) / Math.max(1e-6, nx.cut[s] - nx.arr[s])), u2: 0, prev: kL };
    return { q, T: null, u1: 0, u2: 0, prev: kL, next: nx };
  }

  // ---------- 路線の絵（上から見たところ） ----------
  let bgL = null, LG = null;
  function lineGeom(W, H) {
    const m = W < 480 ? 26 : 46, tot = sum(RUN), X = [m]; let acc = 0;
    for (let s = 0; s < NS - 1; s++) { acc += RUN[s]; X.push(m + (W - 2 * m) * acc / tot); }
    return { X, y: Math.round(H * (W < 480 ? .4 : .45)), m, tot };
  }
  function lineBg(W, H, d, g) {
    if (bgL && bgL.w === W && bgL.h === H && bgL.d === d) return bgL.c;
    const cv = document.createElement('canvas'); cv.width = Math.round(W * d); cv.height = Math.round(H * d);
    const c = cv.getContext('2d'); c.scale(d, d);
    const gr = c.createLinearGradient(0, 0, W, 0); gr.addColorStop(0, '#dcefd9'); gr.addColorStop(.55, '#e6efe6'); gr.addColorStop(1, '#dfe6f0');
    c.fillStyle = gr; c.fillRect(0, 0, W, H);
    const y = g.y, sc = W < 480 ? .8 : 1;
    // 郊外の木と家、都心のビル（架空の町）
    for (let x = 6, j = 0; x < W - 4; x += 15 * sc + hh(j, 3) * 9, j++) {
      const u = x / W, r = hh(j, 11), by = y - 15 * sc;
      if (u < .34 && r < .3) { c.fillStyle = '#86c98a'; c.beginPath(); c.arc(x, by - 4 * sc, 5 * sc, 0, 7); c.fill(); c.fillStyle = '#7a5b3a'; c.fillRect(x - .8, by - 1, 1.6, 5 * sc); }
      else if (u < .62) { const hw = (6 + r * 4) * sc, hH = (6 + hh(j, 5) * 4) * sc; c.fillStyle = ['#f6d7b0', '#efe3c8', '#d5e0ee'][j % 3]; c.fillRect(x - hw / 2, by - hH + 4, hw, hH); c.strokeStyle = 'rgba(71,85,105,.45)'; c.lineWidth = .7; c.strokeRect(x - hw / 2, by - hH + 4, hw, hH);
        c.fillStyle = ['#c2410c', '#92400e', '#475569'][j % 3]; c.beginPath(); c.moveTo(x - hw / 2 - 1.5, by - hH + 4); c.lineTo(x, by - hH - 3 * sc); c.lineTo(x + hw / 2 + 1.5, by - hH + 4); c.closePath(); c.fill(); }
      else { const bw = (8 + r * 6) * sc, bh = (12 + hh(j, 9) * (y - 34) * clamp((u - .55) * 2.4, .2, 1)) ; c.fillStyle = ['#b6c2d4', '#c9d3e2', '#a9b7cc'][j % 3]; c.fillRect(x - bw / 2, by + 4 - bh, bw, bh);
        c.fillStyle = 'rgba(255,255,255,.75)'; for (let wy = by + 1 - bh + 3; wy < by; wy += 5) for (let wx = x - bw / 2 + 2; wx < x + bw / 2 - 2; wx += 4) c.fillRect(wx, wy, 1.8, 2.2); }
    }
    // 線路
    c.fillStyle = '#cfc9bd'; c.fillRect(0, y - 8, W, 16);
    c.strokeStyle = '#a8a091'; c.lineWidth = 1; for (let x = 2; x < W; x += 6) { c.beginPath(); c.moveTo(x, y - 6); c.lineTo(x, y + 6); c.stroke(); }
    c.strokeStyle = '#6b7280'; c.lineWidth = 1.2; c.beginPath(); c.moveTo(0, y - 3.5); c.lineTo(W, y - 3.5); c.moveTo(0, y + 3.5); c.lineTo(W, y + 3.5); c.stroke();
    // ホーム
    for (let s = 0; s < NS; s++) { c.fillStyle = '#f8fafc'; c.strokeStyle = '#94a3b8'; c.lineWidth = 1; rr(c, g.X[s] - 21 * sc, y + 9, 42 * sc, 9, 2); c.fill(); c.stroke(); }
    txt(c, '郊外', 6, 10, 10.5, '#3f6b45', 'left', true); txt(c, '都心 →', W - 6, 10, 10.5, '#475569', 'right', true);
    bgL = { w: W, h: H, d, c: cv }; return cv;
  }
  function trainX(g, T, a) {
    if (a.s < 0) return g.X[0] - (1 - a.f) * (g.m + 30);
    if (a.dwell) return g.X[a.s];
    return lerp(g.X[a.s], g.X[a.s + 1], sm(a.f));
  }
  function drawLine() {
    const [W, H, c, d] = fit(cvL), g = lineGeom(W, H), N = R.N, t = st.t, small = W < 480;
    c.drawImage(lineBg(W, H, d, g), 0, 0, W, H);
    const sc = small ? .8 : 1, y = g.y;
    // 駅：待っている人の点と名前
    const wait = [];
    for (let s = 0; s < NS; s++) {
      const x = g.X[s], Q = s < NS - 1 ? queueAt(s, t) : null, w = Q ? Math.max(0, sum(Q.q)) : 0; wait.push(w);
      // 階段のしるし
      const sp = R.SP[s]; c.fillStyle = '#64748b'; c.fillRect(x - 21 * sc + 42 * sc * (0.08 + sp * .84) - 2.5, y + 14.5, 5, 3.5);
      if (Q) {
        const nd = Math.min(small ? 60 : 90, Math.round(w / (small ? 14 : 10))); c.fillStyle = '#2563eb'; c.beginPath();
        for (let j = 0; j < nd; j++) { const col = j % 10, row = (j / 10) | 0, px = x - 18 * sc + col * 4 * sc + hh(j, s) * 1.6, py = y + 23 + row * 3.6 + hh(j, s + 9) * 1.2; c.moveTo(px + 1.25, py); c.arc(px, py, 1.25, 0, 7); }
        c.fill();
      }
      const ny = Math.min(H - (small ? 22 : 24), y + (small ? 68 : 72)) + (small && s % 2 ? 25 : 0) - (small ? 14 : 0);
      if (s === st.zs) { c.strokeStyle = '#1d4ed8'; c.lineWidth = 2; rr(c, x - 24 * sc, y - 12, 48 * sc, 32, 6); c.stroke(); }
      const nm = ST[s].n, fs = small ? 9.5 : 12; let al = 'center', tx = x; if (s === 0) { al = 'left'; tx = Math.max(3, x - 24 * sc); } if (s === NS - 1) { al = 'right'; tx = Math.min(W - 3, x + 24 * sc); }
      txt(c, nm, tx, ny, fs, s === st.zs ? '#1d4ed8' : '#0f172a', al, true);
      txt(c, s === NS - 1 ? '終点' : '待ち ' + Math.round(w) + '人', tx, ny + (small ? 12 : 14), small ? 9 : 10.5, '#475569', al, false);
    }
    // 電車
    const spPx = (W - 2 * g.m) * R.P.headway / (g.tot + (NS - 1) * DWN), cl = clamp(spPx * .78 / N, 1.3, small ? 5 : 7), chh = small ? 9 : 11, hit = [];
    let prevX = 1e9;
    for (const T of R.tr) {
      const a = trainAt(T, t); if (!a) continue;
      const x = Math.min(trainX(g, T, a), prevX - N * cl - 4), x0 = x - N * cl / 2; prevX = x;
      c.fillStyle = '#0f172a'; rr(c, x0 - 1, y - chh / 2 - 1, N * cl + 2.5, chh + 2, 2); c.fill();
      for (let i = 0; i < N; i++) { const L = a.load ? a.load[i] : 0; c.fillStyle = BC[band(L / R.cap[i])]; c.fillRect(x0 + i * cl, y - chh / 2, Math.max(.8, cl - .5), chh); }
      if (T.k === st.follow) { c.strokeStyle = '#1d4ed8'; c.lineWidth = 2; rr(c, x0 - 3, y - chh / 2 - 3, N * cl + 6.5, chh + 6, 4); c.stroke(); txt(c, '★', x, y - chh / 2 - 9, 11, '#1d4ed8', 'center', true); }
      else if (R.P.delay > 0 && T.k === R.kd && T.maxLate > .2) txt(c, '⚠', x, y - chh / 2 - 9, 11, '#b91c1c', 'center', true);
      hit.push({ k: T.k, x });
    }
    LG = { g, hit, W, H };
  }

  // ---------- 駅のホームのズーム ----------
  const slotCache = {};
  function carSlots(bw, ch, seats, ds) {
    const key = Math.round(bw * 4) + '_' + ch + '_' + seats + '_' + ds; if (slotCache[key]) return slotCache[key];
    const ns = Math.round(seats / PPD), top = Math.ceil(ns / 2), S = [];
    for (let j = 0; j < ns; j++) { const up = j % 2 === 0, idx = (j / 2) | 0, cnt = up ? top : ns - top; S.push({ x: (idx + .5) / cnt * (bw - 4) + 2, y: up ? 3.2 * ds : ch - 3.2 * ds, seat: true }); }
    const cols = Math.max(3, Math.floor((bw - 4) / (3.3 * ds))), rows = Math.max(4, Math.floor((ch - 13 * ds) / (3.5 * ds))), A = [];
    for (let r = 0; r < rows; r++) for (let q = 0; q < cols; q++) {
      const x = 2.5 + (q + .5) / cols * (bw - 5) + (hh(q, r) - .5) * 1.1, y = 7 * ds + (r + .5) / rows * (ch - 14 * ds) + (hh(r, q + 7) - .5) * 1.1;
      let dd = 9; for (let k = 0; k < 4; k++) dd = Math.min(dd, Math.abs(x / bw - (k + .5) / 4)); A.push({ x, y, seat: false, o: dd * 3 + (1 - y / ch) * .5 + hh(q * 31 + r, 5) * .5 });
    }
    A.sort((a, b) => a.o - b.o);
    for (let j = 0; j < 90; j++) A.push({ x: 3 + hh(j, 21) * (bw - 6), y: 7 * ds + hh(j, 22) * (ch - 14 * ds), seat: false });
    return (slotCache[key] = S.concat(A));
  }
  function drawZoom() {
    const [W, H, c] = fit(cvZ), N = R.N, s = st.zs, t = st.t, small = W < 480;
    c.clearRect(0, 0, W, H);
    const pad = small ? 5 : 16, cw = (W - 2 * pad) / N, gp = Math.min(3, cw * .08), bw = cw - gp, top = small ? 40 : 48, ch = small ? 46 : 74, ds = small ? 1 : 1.45, dr = 1.2 * ds;
    const platY = top + ch + 7, platH = H - platY - 5, AP = .32;
    // 線路とホーム
    c.fillStyle = '#d6d0c4'; c.fillRect(0, top - 6, W, ch + 12);
    c.strokeStyle = '#a8a091'; c.lineWidth = 1; for (let x = 3; x < W; x += 9) { c.beginPath(); c.moveTo(x, top - 3); c.lineTo(x, top + ch + 3); c.stroke(); }
    c.strokeStyle = '#6b7280'; c.lineWidth = 1.4; c.beginPath(); c.moveTo(0, top + ch * .22); c.lineTo(W, top + ch * .22); c.moveTo(0, top + ch * .78); c.lineTo(W, top + ch * .78); c.stroke();
    c.fillStyle = '#eef2f6'; c.fillRect(0, platY, W, platH);
    c.fillStyle = '#facc15'; for (let x = 2; x < W; x += 7) c.fillRect(x, platY + 2, 4.5, 2.2);
    const stX = pad + (R.SP[s] * (N - 1) + .5) * cw, stW = clamp(cw * 1.5, 30, 62), stY = platY + platH - 31;
    c.fillStyle = '#94a3b8'; rr(c, stX - stW / 2, stY, stW, 15, 3); c.fill();
    c.strokeStyle = '#e2e8f0'; c.lineWidth = 1; for (let i = 1; i < 6; i++) { c.beginPath(); c.moveTo(stX - stW / 2 + stW * i / 6, stY + 1); c.lineTo(stX - stW / 2 + stW * i / 6, stY + 14); c.stroke(); }
    txt(c, '階段', clamp(stX, 16, W - 16), stY - 7, small ? 9.5 : 11, '#475569', 'center', true);
    // どの電車を見せるか
    const Q = queueAt(s, t); let T = null, ox = 0, Ld = null, mode = 0, u1 = 0, u2 = 0;
    if (Q.T) { T = Q.T; mode = 1; u1 = Q.u1; u2 = Q.u2; }
    else if (Q.next && t >= Q.next.arr[s] - AP) { T = Q.next; mode = 0; ox = -(1 - sm((t - (T.arr[s] - AP)) / AP)) * (W + 20); }
    else if (Q.prev >= 0 && t <= R.tr[Q.prev].dep[s] + AP) { T = R.tr[Q.prev]; mode = 2; ox = sm((t - T.dep[s]) / AP) * (W + 20); }
    // 上の文字
    const nm = '🔍 ' + ST[s].n + '（' + ST[s].k + '）';
    txt(c, nm, pad + 2, 11, small ? 11 : 13, '#0f172a', 'left', true);
    let msg = '';
    if (T && mode === 1) msg = s === NS - 1 ? '終点：みんな降ります' : (u2 > 0 ? '乗っています' : (sum(T.al[s]) > 1 ? '降りる人が先' : 'ドアが開きました')) + (T.late[s] > .5 ? '（' + Math.round(T.late[s]) + '分おくれ）' : '');
    else if (T && mode === 2) msg = hm(T.dep[s]) + ' 発車' + (s < NS - 1 && sum(T.lf[s]) > 1 ? '（乗れなかった人 ' + Math.round(sum(T.lf[s])) + '人）' : '');
    else { const nx = Q.T || Q.next; if (nx) { const w = Math.max(0, nx.arr[s] - t); msg = 'つぎの電車まで ' + ms(w); } else msg = 'きょうの朝の電車は終わりました'; }
    txt(c, msg, W - pad - 2, 11, small ? 10.5 : 12.5, mode === 2 && T && s < NS - 1 && sum(T.lf[s]) > 1 ? '#b91c1c' : '#334155', 'right', true);
    // 電車
    if (T) {
      const Lb = s > 0 ? T.load[s - 1] : null;
      Ld = new Array(N);
      for (let i = 0; i < N; i++) { const b = Lb ? Lb[i] : 0; Ld[i] = mode === 0 ? b : mode === 2 ? T.load[s][i] : b - T.al[s][i] * u1 + T.bo[s][i] * u2; }
      const fsz = N > 12 && small ? 7.5 : small ? 9 : 11;
      c.save(); c.beginPath(); c.rect(0, 16, W, top + ch + 4 - 16); c.clip();
      const seatsP = new Path2D(), standP = new Path2D();
      for (let i = 0; i < N; i++) {
        const x = pad + i * cw + gp / 2 + ox; if (x > W + 4 || x + bw < -4) continue;
        const r = Ld[i] / R.cap[i], b = band(r);
        c.fillStyle = BT[b]; c.strokeStyle = BC[b]; c.lineWidth = 2.2; rr(c, x, top, bw, ch, i === N - 1 ? [4, 12, 12, 4] : i === 0 ? [9, 4, 4, 9] : 4); c.fill(); c.stroke();
        // ドア（ホーム側）
        c.fillStyle = mode === 1 ? '#f8fafc' : '#475569'; for (let k = 0; k < 4; k++) c.fillRect(x + bw * (k + .5) / 4 - 2, top + ch - 1.6, 4, 3.2);
        const sl = carSlots(bw, ch, R.seat[i], ds), nd = Math.min(sl.length, Math.round(Ld[i] / PPD));
        for (let j = 0; j < nd; j++) { const p = sl[j]; if (p.seat) seatsP.rect(x + p.x - dr, top + p.y - dr, dr * 2, dr * 2); else { standP.moveTo(x + p.x + dr, top + p.y); standP.arc(x + p.x, top + p.y, dr, 0, 7); } }
        c.fillStyle = BC[b]; rr(c, x + bw / 2 - fsz * 1.55, top - fsz - 5.5, fsz * 3.1, fsz + 4, 4); c.fill();
        txt(c, Math.round(r * 100) + '%', x + bw / 2, top - fsz / 2 - 3.2, fsz, BI[b], 'center', true);
      }
      c.fillStyle = '#0f766e'; c.fill(seatsP); c.fillStyle = '#0f172a'; c.fill(standP);
      c.restore();
    }
    for (let i = 0; i < N; i++) txt(c, (i + 1) + (small ? '' : '号車'), pad + i * cw + cw / 2, small ? 23 : 25, small ? 8.5 : 10, '#64748b', 'center', false);
    // ホームで待つ人
    if (s < NS - 1) {
      const rs = 3.3 * ds, maxRow = Math.max(2, Math.floor((platH - 30) / rs));
      c.fillStyle = '#2563eb'; c.beginPath();
      for (let i = 0; i < N; i++) {
        const x = pad + i * cw + gp / 2, nd = Math.round(Math.max(0, Q.q[i]) / PPD), lim = Math.min(nd, maxRow * 8);
        for (let j = 0; j < lim; j++) { const dq = j % 4, pr = (j >> 2) & 1, row = j >> 3, px = x + bw * (dq + .5) / 4 + (pr ? 1.5 : -1.5) * ds, py = platY + 8 * ds + row * rs; c.moveTo(px + dr, py); c.arc(px, py, dr, 0, 7); }
        if (nd > lim) txt(c, '+', x + bw / 2, platY + 8 * ds + maxRow * rs + 3, 9, '#1d4ed8', 'center', true), c.fillStyle = '#2563eb';
      }
      c.fill();
    }
    // 降りる人・乗る人の流れ
    if (T && mode === 1) {
      const u1r = clamp((t - T.arr[s]) / Math.max(1e-6, T.cut[s] - T.arr[s]), 0, 1), u2r = T.dep[s] - T.cut[s] > 1e-6 ? clamp((t - T.cut[s]) / (T.dep[s] - T.cut[s]), 0, 1) : 1;
      const A = new Path2D(), B = new Path2D();
      for (let i = 0; i < N; i++) {
        const x = pad + i * cw + gp / 2, na = Math.min(40, Math.round(T.al[s][i] / PPD)), nb = Math.min(40, Math.round(T.bo[s][i] / PPD));
        if (u1r > 0 && u1r < 1 || (s === NS - 1 && u1r < 1)) for (let j = 0; j < na; j++) {
          const u = (u1r - hh(i * 131 + j, T.k) * .5) / .5; if (u <= 0 || u >= 1) continue;
          const dx = x + bw * ((j % 4) + .5) / 4, ly = platY + 12 + hh(j, i + 3) * Math.max(6, platH - 42); let px, py;
          if (u < .22) { px = dx; py = lerp(top + ch - 4, ly, u / .22); } else if (u < .86) { px = lerp(dx, stX, (u - .22) / .64); py = ly; } else { px = stX + (hh(j, 77) - .5) * stW * .6; py = lerp(ly, stY + 7, (u - .86) / .14); }
          A.moveTo(px + dr * 1.1, py); A.arc(px, py, dr * 1.1, 0, 7);
        }
        if (u2r > 0 && u2r < 1) for (let j = 0; j < nb; j++) {
          const u = (u2r - hh(i * 57 + j, T.k + 5) * .7) / .3; if (u <= 0 || u >= 1) continue;
          const dx = x + bw * ((j % 4) + .5) / 4; const by2 = lerp(platY + 6, top + ch - 8 - hh(j, 9) * 10, u); B.moveTo(dx + dr * 1.1, by2); B.arc(dx, by2, dr * 1.1, 0, 7);
        }
      }
      c.fillStyle = '#ea580c'; c.fill(A); c.fillStyle = '#2563eb'; c.fill(B);
    }
    // 階段から歩いてくる人（かざり）
    if (s < NS - 1 && st.play && !st.calm) {
      const nW = clamp(Math.round(R.D * ST[s].share * vden(t) / FNORM / 16), 0, 26);
      c.fillStyle = '#60a5fa'; c.beginPath();
      for (let m = 0; m < nW; m++) {
        const cyc = TT / 1.9 + hh(m, 7), ph = cyc % 1, gen = Math.floor(cyc); let r = hh(m, gen), ti = 0; for (; ti < N - 1; ti++) { r -= R.W[s][ti]; if (r <= 0) break; }
        const tx = pad + ti * cw + cw * (.2 + hh(m, gen + 3) * .6), ly = stY - 8 - hh(m, gen + 1) * 14; let px, py;
        if (ph < .12) { px = stX; py = lerp(stY + 6, ly, ph / .12); } else if (ph < .8) { px = lerp(stX, tx, (ph - .12) / .68); py = ly; } else { px = tx; py = lerp(ly, platY + 14 + hh(m, gen + 2) * 18, (ph - .8) / .2); }
        c.moveTo(px + dr, py); c.arc(px, py, dr, 0, 7);
      }
      c.fill();
    }
    txt(c, '← 後ろ', pad + 2, H - 8, small ? 9 : 10.5, '#64748b', 'left', false); txt(c, '前（都心ゆき）→', W - pad - 2, H - 8, small ? 9 : 10.5, '#64748b', 'right', false);
  }

  // ---------- グラフ ----------
  function axes(c, W, H, L, Rg, Tp, Bt, tA, tB, yMax, small) {
    const X = t => L + (W - L - Rg) * (t - tA) / (tB - tA), Y = v => H - Bt - (H - Bt - Tp) * v / yMax;
    const lv = [0, 1, 1.5, 1.8, 2, yMax];
    for (let i = 0; i < 5; i++) { c.fillStyle = BT[i]; c.globalAlpha = .55; c.fillRect(L, Y(lv[i + 1]), W - L - Rg, Y(lv[i]) - Y(lv[i + 1])); }
    c.globalAlpha = 1;
    [1, 1.5, 1.8, 2].forEach(v => { c.strokeStyle = '#cbd5e1'; c.lineWidth = 1; c.beginPath(); c.moveTo(L, Y(v)); c.lineTo(W - Rg, Y(v)); c.stroke(); txt(c, Math.round(v * 100) + '%', L - 4, Y(v), small ? 9 : 10.5, '#475569', 'right', false); });
    for (let m = Math.ceil(tA / 30) * 30; m <= tB; m += 30) { if ((tB - tA) > 150 && m % 60) continue; c.strokeStyle = '#e2e8f0'; c.beginPath(); c.moveTo(X(m), Tp); c.lineTo(X(m), H - Bt); c.stroke(); txt(c, hm(m), X(m), H - Bt + 9, small ? 9 : 10.5, '#475569', 'center', false); }
    c.strokeStyle = '#64748b'; c.lineWidth = 1.2; c.beginPath(); c.moveTo(L, Tp); c.lineTo(L, H - Bt); c.lineTo(W - Rg, H - Bt); c.stroke();
    return [X, Y];
  }
  function drawChart() {
    const [W, H, c] = fit(cvC), small = W < 480, N = R.N, t = st.t, full = st.done || t >= R.tEnd;
    c.clearRect(0, 0, W, H);
    if (st.view === 'yama') {
      const L = small ? 34 : 44, Rg = 8, Tp = 22, Bt = 20, [X, Y] = axes(c, W, H, L, Rg, Tp, Bt, 0, 270, 2.7, small);
      const bwid = Math.max(1.4, (X(R.P.headway) - X(0)) * .78);
      for (const T of R.tr) {
        const tx = T.dep[T.maxSec]; if (!full && tx > t) continue;
        const x = X(tx), b = band(T.maxRate);
        c.fillStyle = BC[b]; c.fillRect(x - bwid / 2, Y(T.maxRate), bwid, Y(0) - Y(T.maxRate));
        c.strokeStyle = 'rgba(15,23,42,.5)'; c.lineWidth = Math.min(1, bwid * .4); c.beginPath(); c.moveTo(x, Y(Math.min(2.68, T.carMax))); c.lineTo(x, Y(T.carMin)); c.stroke();
        if (R.P.delay > 0 && T.k === R.kd) txt(c, '⚠', x, Y(Math.min(2.6, T.carMax)) - 7, 10, '#b91c1c', 'center', true);
      }
      const p = R.peak1h; if (full || p.t0 + 60 <= t) { const xa = X(p.t0), xb = X(p.t0 + 60), yy = Y(p.rate);
        c.strokeStyle = '#1d4ed8'; c.lineWidth = 2; c.setLineDash([5, 3]); c.beginPath(); c.moveTo(xa, yy); c.lineTo(xb, yy); c.stroke(); c.setLineDash([]);
        txt(c, 'ピーク1時間の平均 ' + pct(p.rate), clamp((xa + xb) / 2, L + 70, W - 74), 11, small ? 10.5 : 12, '#1d4ed8', 'center', true); c.strokeStyle = '#1d4ed8'; c.lineWidth = 1; c.beginPath(); c.moveTo(xa, yy); c.lineTo(xa, 18); c.moveTo(xb, yy); c.lineTo(xb, 18); c.stroke(); }
      if (!full && t > 0) { c.strokeStyle = '#0f172a'; c.lineWidth = 1.2; c.beginPath(); c.moveTo(X(t), Tp); c.lineTo(X(t), H - Bt); c.stroke(); }
    } else if (st.view === 'cars') {
      const L = small ? 30 : 46, Rg = 8, Tp = 10, Bt = 20, X = v => L + (W - L - Rg) * v / 270, rh = (H - Tp - Bt) / N, bwid = Math.max(1.4, (X(R.P.headway) - X(0)) * .92);
      c.fillStyle = '#f1f5f9'; c.fillRect(L, Tp, W - L - Rg, H - Tp - Bt);
      for (const T of R.tr) { const tx = T.dep[T.maxSec]; if (!full && tx > t) continue; const x = X(tx);
        for (let i = 0; i < N; i++) { c.fillStyle = BC[band(T.load[T.maxSec][i] / R.cap[i])]; c.fillRect(x - bwid / 2, Tp + (N - 1 - i) * rh, bwid, rh - .6); } }
      for (let i = 0; i < N; i++) if (N <= 10 || i % 2 === 0 || i === N - 1) txt(c, (i + 1) + (small ? '' : '号車'), L - 4, Tp + (N - 1 - i + .5) * rh, small ? 9 : 10.5, '#475569', 'right', false);
      for (let m = 0; m <= 270; m += 60) txt(c, hm(m), X(m), H - Bt + 9, small ? 9 : 10.5, '#475569', 'center', false);
      if (!R.P.mix) { const yy = Tp + (N - 1 - R.SP[0] * (N - 1) + .5) * rh; txt(c, '◀階段', W - Rg - 2, yy, small ? 9 : 10.5, '#0f172a', 'right', true); }
    } else {
      const L = small ? 62 : 92, Rg = 8, Tp = 12, Bt = 20, t0 = full ? clamp((R.P.delay > 0 ? R.tr[R.kd].arr[SD] - 12 : 80), 0, 180) : clamp(t - 68, 0, 180), t1 = t0 + 90;
      const X = v => L + (W - L - Rg) * (v - t0) / 90, tot = sum(RUN), ys = [Tp + 4]; let acc = 0;
      for (let s = 0; s < NS - 1; s++) { acc += RUN[s]; ys.push(Tp + 4 + (H - Tp - Bt - 8) * acc / tot); }
      for (let s = 0; s < NS; s++) { c.strokeStyle = '#cbd5e1'; c.lineWidth = 1; c.beginPath(); c.moveTo(L, ys[s]); c.lineTo(W - Rg, ys[s]); c.stroke(); txt(c, ST[s].n, L - 4, ys[s], small ? 9 : 11, '#334155', 'right', true); }
      for (let m = Math.ceil(t0 / 15) * 15; m <= t1; m += 15) { c.strokeStyle = '#e2e8f0'; c.beginPath(); c.moveTo(X(m), Tp); c.lineTo(X(m), H - Bt); c.stroke(); txt(c, hm(m), X(m), H - Bt + 9, small ? 9 : 10.5, '#475569', 'center', false); }
      c.save(); c.beginPath(); c.rect(L, 0, (full ? W - Rg : Math.min(W - Rg, X(t))) - L, H); c.clip();
      for (const T of R.tr) {
        if (T.dep[NS - 1] < t0 || T.arr[0] > t1) continue;
        const dl = R.P.delay > 0 && T.k === R.kd;
        if (dl) { c.strokeStyle = '#94a3b8'; c.lineWidth = 1; c.setLineDash([3, 3]); c.beginPath(); for (let s = 0; s < NS; s++) { const sx = X(T.k * R.P.headway + R.off[s]); if (s) c.lineTo(sx - (X(DWN) - X(0)), ys[s]); c.moveTo(sx, ys[s]); } c.stroke(); c.setLineDash([]); }
        for (let s = 0; s < NS; s++) {
          c.strokeStyle = '#0f172a'; c.lineWidth = dl ? 3 : 1.6; c.beginPath(); c.moveTo(X(T.arr[s]), ys[s]); c.lineTo(X(T.dep[s]), ys[s]); c.stroke();
          if (s < NS - 1) { c.strokeStyle = BC[band(T.rate[s])]; c.lineWidth = dl ? 3.4 : 2; c.beginPath(); c.moveTo(X(T.dep[s]), ys[s]); c.lineTo(X(T.arr[s + 1]), ys[s + 1]); c.stroke(); }
        }
      }
      c.restore();
      if (!full) { c.strokeStyle = '#0f172a'; c.lineWidth = 1.2; c.beginPath(); c.moveTo(X(t), Tp); c.lineTo(X(t), H - Bt); c.stroke(); }
    }
  }
  const CAPS = {
    yama: '横は時刻、たては混雑率です。1本の棒が1本の電車（いちばん混んだ区間）で、黒いたての線は「いちばんすいた車両〜いちばん混んだ車両」のはばです。青い点線は、国土交通省の調査と同じ「ピーク1時間の平均」です。',
    cars: '横は時刻、たては号車（上が前・都心側）です。1つのマスが1両で、色は混雑率です。階段に近い車両が、横にのびる帯のように混みます。',
    dia: '横は時刻、たては駅です。ななめの線が1本の電車で、線の色は走っているあいだの混雑率です。おくれを入れると、太い線の電車の後ろに、次の電車がくっついていきます（だんご運転）。点線は時刻表どおりの線です。'
  };

  // ---------- ③ 自分が乗る電車 ----------
  const OPT = [{ id: 'base', n: 'えらんだ乗り方', col: '#0f172a' }, { id: 'early', n: '10分早く出る', col: '#2563eb' }, { id: 'skip', n: '2本見送る', col: '#9333ea' }, { id: 'far', n: '階段から遠い車両へ', col: '#059669' }];
  function farCar(S) { return R.SP[S] * (R.N - 1) >= (R.N - 1) / 2 ? 1 : R.N; }
  function rideAll() {
    const S = st.rS, c = clamp(st.rC, 1, R.N);
    return { base: ride(R, { station: S, time: st.rT, car: c }), early: ride(R, { station: S, time: st.rT - 10, car: c }),
      skip: ride(R, { station: S, time: st.rT, car: c, skip: 2 }), far: ride(R, { station: S, time: st.rT, car: farCar(S) }) };
  }
  function seatWord(r) { return r.seat >= .8 ? ['すわれそう', '#dcfce7', '#166534'] : r.seat >= .3 ? ['すわれるかも', '#fef9c3', '#854d0e'] : r.seatLater >= .5 ? ['とちゅうからすわれるかも', '#e0f2fe', '#075985'] : ['ずっと立ちそう', '#fee2e2', '#991b1b']; }
  function updateRide() {
    RD = rideAll(); const S = st.rS, b0 = RD.base;
    $('dkRTV').textContent = hm(st.rT).replace(':', '時') + '分';
    $('dkRHint').textContent = b0 ? ST[S].n + 'のホームに ' + hm(st.rT) + ' に着くと、' + b0.depText + ' 発の電車（' + ms(b0.wait) + '待ち）に乗れます。この駅の階段にいちばん近いのは ' + (Math.round(R.SP[S] * (R.N - 1)) + 1) + '号車です。' : 'この時刻より後の電車はありません。';
    $('dkOpts').innerHTML = OPT.map(o => {
      const r = RD[o.id]; if (!r) return `<div class="dk-opt"><h3><i style="background:${o.col}"></i>${o.n}</h3><small>この時間には、もう電車がありません。</small></div>`;
      const w = seatWord(r), b = band(r.maxRate), sub = o.id === 'far' ? r.car + '号車' : o.id === 'early' ? hm(st.rT - 10) + ' にホームへ' : o.id === 'skip' ? '同じ ' + r.car + '号車' : r.car + '号車';
      return `<div class="dk-opt" style="border-color:${o.col}"><h3><i style="background:${o.col}"></i>${o.n}</h3><small>${r.depText} 発・${sub}</small>` +
        `<span class="r" style="color:${b >= 4 ? '#b91c1c' : '#0f172a'}">最大 ${pct(r.maxRate)}</span>` +
        `<div class="cells" title="駅を進むごとの混雑率">${r.rates.map(v => `<span style="background:${BC[band(v)]}"></span>`).join('')}</div>` +
        `<span class="tag" style="background:${w[1]};color:${w[2]}">${w[0]}</span>` +
        `<small>すわれる見こみ：乗ってすぐ ${Math.round(r.seat * 100)}%／終点までに ${Math.round(r.seatLater * 100)}%<br>${ST[NS - 1].n}に ${r.arriveText} 着${r.full ? '<br>⚠ 満員で乗れない人が出ます' : ''}</small></div>`;
    }).join('');
    drawRide();
  }
  function drawRide() {
    const [W, H, c] = fit(cvR), small = W < 480; c.clearRect(0, 0, W, H); if (!RD) return;
    const S = st.rS, L = small ? 34 : 44, Rg = 10, Tp = 12, Bt = small ? 36 : 24, nSec = NS - 1 - S, Y = v => H - Bt - (H - Bt - Tp) * Math.min(2.7, v) / 2.7, X = j => L + (W - L - Rg) * j / nSec;
    const lv = [0, 1, 1.5, 1.8, 2, 2.7];
    for (let i = 0; i < 5; i++) { c.fillStyle = BT[i]; c.globalAlpha = .55; c.fillRect(L, Y(lv[i + 1]), W - L - Rg, Y(lv[i]) - Y(lv[i + 1])); } c.globalAlpha = 1;
    [1, 1.5, 1.8, 2].forEach(v => txt(c, Math.round(v * 100) + '%', L - 4, Y(v), small ? 9 : 10.5, '#475569', 'right', false));
    for (let j = 0; j <= nSec; j++) { c.strokeStyle = '#cbd5e1'; c.lineWidth = 1; c.beginPath(); c.moveTo(X(j), Tp); c.lineTo(X(j), H - Bt); c.stroke();
      txt(c, ST[S + j].n, j === 0 ? L - 2 : j === nSec ? W - 3 : X(j), H - Bt + 11 + (small && j % 2 ? 13 : 0), small ? 9.5 : 11, '#334155', j === 0 ? 'left' : j === nSec ? 'right' : 'center', true); }
    OPT.slice().reverse().forEach((o, oi) => { const r = RD[o.id]; if (!r) return; const dy = (3 - oi - 1.5) * 1.6;
      c.strokeStyle = o.col; c.lineWidth = o.id === 'base' ? 3.2 : 2.2; c.lineJoin = 'round'; c.beginPath();
      for (let j = 0; j < nSec; j++) { const yy = Y(r.rates[j]) + dy; if (j === 0) c.moveTo(X(0), yy); else c.lineTo(X(j), yy); c.lineTo(X(j + 1), yy); }
      c.stroke(); });
  }

  // ---------- 文字の更新 ----------
  let lastKey = '';
  function ms(v) { const q = Math.round(v * 6) * 10, m = Math.floor(q / 60), s = q % 60; return (m ? m + '分' : '') + (s || !m ? s + '秒' : ''); }
  function hw(h) { const m = Math.floor(h), s = Math.round((h - m) * 60); return m + '分' + (s ? s + '秒' : '') + 'おき'; }
  function updateText() {
    const P = st.P, key = [P.headway, P.cars, P.demand, P.stairs, P.mix, P.walk, P.delay, st.zs, st.view, st.play, st.speed, st.follow >= 0].join('|') + '|' + Math.floor(st.t * 2);
    if (key === lastKey) return; lastKey = key;
    const tt = totals(R, st.t), t = clamp(st.t, 0, R.tEnd);
    $('dkClock').textContent = hm(t);
    $('dkLive').textContent = '走っている電車 ' + tt.running + '本 ／ 乗っている人 ' + Math.round(tt.onboard).toLocaleString() + '人 ／ ホームで待つ人 ' + Math.round(Math.max(0, tt.waiting)).toLocaleString() + '人';
    $('dkPlay').textContent = st.play ? '⏸ 止める' : (st.done ? '▶ もう一度' : '▶ 走らせる');
    $('dkHeadV').textContent = hw(P.headway) + '（1時間に' + Math.round(600 / P.headway) / 10 + '本）';
    $('dkDemV').textContent = Math.round(P.demand * 100) + '%（' + (Math.round(R.D / 1000) / 10) + '万人）';
    $('dkStairsV').textContent = P.mix ? '駅ごとにばらばら' : (Math.round(P.stairs * (P.cars - 1)) + 1) + '号車の前（' + (P.stairs > .62 ? '前より' : P.stairs < .38 ? '後ろより' : 'まん中') + '）';
    $('dkStairs').disabled = P.mix;
    $('dkWalkV').textContent = Math.round(P.walk * 100) + '%';
    $('dkDelayV').textContent = P.delay > 0 ? P.delay + '分おくれる' : 'おくれなし';
    $('dkDelayS').textContent = hm(R.kd * P.headway) + ' に始発駅を出る電車が、' + ST[SD].n + 'で' + (P.delay > 0 ? P.delay + '分止まります。' : '止まる時間を入れられます。');
    $('dkCarsV').textContent = P.cars + '両（定員 ' + R.capT.toLocaleString() + '人・座席 ' + R.seatT + '人）';
    document.querySelectorAll('#dkCars button').forEach(b => b.classList.toggle('on', +b.dataset.v === P.cars));
    document.querySelectorAll('#dkSpeed button').forEach(b => b.classList.toggle('on', +b.dataset.v === st.speed));
    document.querySelectorAll('#dkView button').forEach(b => b.classList.toggle('on', b.dataset.v === st.view));
    document.querySelectorAll('#dkSt button').forEach(b => b.classList.toggle('on', +b.dataset.s === st.zs));
    document.querySelectorAll('#dkRS button').forEach(b => b.classList.toggle('on', +b.dataset.s === st.rS));
    document.querySelectorAll('#dkRC button').forEach(b => b.classList.toggle('on', +b.dataset.c === st.rC));
    $('dkChartCap').textContent = CAPS[st.view];
    const pk = R.peak, T = R.tr[pk.k], cm = R.carMax, p1 = R.peak1h, ml = R.maxLate;
    $('rPeak').textContent = pct(pk.rate); $('rPeakS').textContent = hm(R.tr[pk.k].dep[0]) + ' 始発駅発・' + ST[pk.s].n + '→' + ST[pk.s + 1].n;
    $('rHour').textContent = pct(p1.rate); $('rHourS').textContent = hm(p1.t0) + '〜の1時間・' + ST[p1.s].n + '→' + ST[p1.s + 1].n + '（' + p1.n + '本）';
    $('rCar').textContent = pct(cm.rate); $('rCarS').textContent = (cm.i + 1) + '号車（' + hm(R.tr[cm.k].dep[cm.s]) + ' ' + ST[cm.s].n + '発）';
    $('rLate').textContent = ml.v >= .5 ? '最大 ' + (Math.round(ml.v * 10) / 10) + '分おくれ' : 'ほぼ時刻どおり'; $('rLateS').textContent = R.left >= 1 ? '満員で乗れず次を待った人 のべ' + Math.round(R.left).toLocaleString() + '人' : '乗れなかった人はいません';
    let note = 'いちばん混んだ ' + hm(T.dep[pk.s]) + ' ' + ST[pk.s].n + '発の電車は、全体で ' + pct(pk.rate) + '。同じ電車でも、' + (T.carMaxI + 1) + '号車は ' + pct(T.carMax) + '、' + (T.carMinI + 1) + '号車は ' + pct(T.carMin) + ' でした。';
    if (P.delay > 0) { const A = R.tr[R.kd], B = R.tr[Math.min(R.n - 1, R.kd + 1)], s2 = 2; note += ' ⚠ おくれた電車は ' + ST[s2].n + 'を出るとき ' + pct(A.rate[s2]) + '、すぐ後ろの電車は ' + pct(B.rate[s2]) + '。おくれは ' + P.delay + '分 → 終点の手前で ' + (Math.round(A.late[NS - 2] * 10) / 10) + '分に。'; }
    $('dkNote').textContent = note;
    $('dkEnd').innerHTML = '<b>ためしてみよう</b>：' + (P.walk < .3 ? '「空いている車両へ歩く人の割合」をふやすと、車両ごとの差が小さくなり、乗り降りも早くなります。' : P.delay > 0 ? '②を「ダイヤ図」にすると、おくれた電車の後ろに次の電車がくっつくようすが見えます。' : P.headway >= 4 ? '本数をふやす（何分おきを小さくする）と、同じ人数でも混雑率が下がります。' : '「みんな階段の近くで待つ」「1本が4分おくれる」をためしたり、③で自分が乗る電車をえらんだりしてみましょう。');
  }

  // ---------- くり返し ----------
  const VIS = { dkLine: true, dkZoom: true, dkChart: true };
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => es.forEach(e => VIS[e.target.id] = e.isIntersecting), { rootMargin: '80px' }); Object.keys(VIS).forEach(id => io.observe($(id))); }
  let chartKey = '';
  function followStep() {
    if (st.follow < 0) return; const T = R.tr[st.follow]; if (!T) { st.follow = -1; return; }
    const a = trainAt(T, st.t); if (!a) { if (st.t >= T.dep[NS - 1]) st.follow = -1; return; }
    st.zs = a.s < 0 ? 0 : a.dwell ? a.s : (a.f > .3 ? Math.min(NS - 1, a.s + 1) : a.s);
  }
  function drawAll(force) {
    followStep();
    if (force || VIS.dkLine) drawLine();
    if (force || VIS.dkZoom) drawZoom();
    const ck = st.view + '|' + Math.floor(st.t * (st.view === 'dia' ? 6 : 2)) + '|' + st.done + '|' + cvC.clientWidth;
    if (force || (VIS.dkChart && ck !== chartKey)) { chartKey = ck; drawChart(); }
    updateText();
  }
  let tPrev = performance.now();
  function loop(now) {
    const dt = Math.min(.05, (now - tPrev) / 1000); tPrev = now; TT += dt;
    if (st.play && (VIS.dkLine || VIS.dkZoom || VIS.dkChart)) { st.t += dt * st.speed; if (st.t >= R.tEnd) { st.t = R.tEnd; st.play = false; st.done = true; } drawAll(false); }
    requestAnimationFrame(loop);
  }

  // ---------- 操作 ----------
  function recompute(keepT) { R = compute(st.P); if (st.rC > R.N) st.rC = R.N; buildCars(); if (st.follow >= R.n) st.follow = -1; if (!keepT) { st.done = false; } if (st.t > R.tEnd) st.t = R.tEnd; lastKey = ''; chartKey = ''; updateRide(); drawAll(true); }
  function setP(o, jump) { Object.assign(st.P, o); recompute(true); if (jump != null) { st.t = jump; st.done = false; if (!st.calm) st.play = true; drawAll(true); } }
  function buildCars() { const el = $('dkRC'); el.querySelectorAll('button').forEach(b => b.remove()); let h = ''; for (let i = 1; i <= R.N; i++) h += `<button type="button" data-c="${i}" aria-label="${i}号車">${i}</button>`; el.insertAdjacentHTML('beforeend', h); }
  $('dkSt').insertAdjacentHTML('beforeend', ST.map((s, i) => `<button type="button" data-s="${i}">${s.n}</button>`).join(''));
  $('dkRS').insertAdjacentHTML('beforeend', ST.slice(0, NS - 1).map((s, i) => `<button type="button" data-s="${i}">${s.n}</button>`).join(''));
  $('dkSt').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.zs = +b.dataset.s; st.follow = -1; drawAll(true); } });
  $('dkPlay').addEventListener('click', () => { if (st.done || st.t >= R.tEnd) { st.t = -2; st.done = false; st.play = true; } else st.play = !st.play; lastKey = ''; drawAll(true); });
  $('dkReset').addEventListener('click', () => { st.t = -2; st.done = false; st.follow = -1; lastKey = ''; chartKey = ''; drawAll(true); });
  $('dkSkip').addEventListener('click', () => { st.t = R.tEnd; st.play = false; st.done = true; st.follow = -1; lastKey = ''; chartKey = ''; drawAll(true); });
  $('dkSpeed').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.speed = +b.dataset.v; lastKey = ''; updateText(); } });
  $('dkView').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.view = b.dataset.v; drawAll(true); } });
  $('dkHead').addEventListener('input', e => setP({ headway: +e.target.value }));
  $('dkDem').addEventListener('input', e => setP({ demand: +e.target.value / 100 }));
  $('dkStairs').addEventListener('input', e => setP({ stairs: +e.target.value / 100 }));
  $('dkMix').addEventListener('change', e => setP({ mix: e.target.checked }));
  $('dkWalk').addEventListener('input', e => setP({ walk: +e.target.value / 100 }));
  $('dkDelay').addEventListener('change', e => { const v = +e.target.value; setP({ delay: v }, v > 0 ? R.kd * st.P.headway - 3 : null); if (v > 0) { st.zs = SD; st.follow = -1; st.view = 'dia'; drawAll(true); } });
  $('dkDelay').addEventListener('input', e => { $('dkDelayV').textContent = +e.target.value > 0 ? e.target.value + '分おくれる' : 'おくれなし'; });
  $('dkCars').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setP({ cars: +b.dataset.v }); });
  function syncInputs() { const P = st.P; $('dkHead').value = P.headway; $('dkDem').value = Math.round(P.demand * 100); $('dkStairs').value = Math.round(P.stairs * 100); $('dkMix').checked = P.mix; $('dkWalk').value = Math.round(P.walk * 100); $('dkDelay').value = P.delay; $('dkRT').value = st.rT; }
  $('dkPre').addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return; const p = b.dataset.p, o = Object.assign({}, DEF);
    if (p === 'few') o.headway = 5; if (p === 'stairs') o.walk = 0; if (p === 'mix') o.mix = true; if (p === 'delay') o.delay = 4;
    st.P = o; st.follow = -1; recompute(true);
    if (p === 'delay') { st.t = R.kd * o.headway - 3; st.zs = SD; st.view = 'dia'; } else { st.t = 55; if (p === 'stairs' || p === 'mix') st.view = 'cars'; else st.view = 'yama'; }
    st.done = false; if (!st.calm) st.play = true; syncInputs(); lastKey = ''; chartKey = ''; drawAll(true);
  });
  cvL.addEventListener('click', e => {
    if (!LG) return; const r = cvL.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; let best = null, bd = 16;
    if (Math.abs(y - LG.g.y) < 16) for (const h of LG.hit) { const d = Math.abs(h.x - x); if (d < bd) { bd = d; best = h; } }
    if (best) { st.follow = best.k; } else { let bs = 0, d0 = 1e9; for (let s = 0; s < NS; s++) { const d = Math.abs(LG.g.X[s] - x); if (d < d0) { d0 = d; bs = s; } } st.zs = bs; st.follow = -1; }
    drawAll(true);
  });
  $('dkRS').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.rS = +b.dataset.s; lastKey = ''; updateRide(); updateText(); } });
  $('dkRC').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.rC = +b.dataset.c; lastKey = ''; updateRide(); updateText(); } });
  $('dkRT').addEventListener('input', e => { st.rT = +e.target.value; updateRide(); });
  $('dkFollow').addEventListener('click', () => {
    if (!RD || !RD.base) return; const T = R.tr[RD.base.k]; st.follow = T.k; st.zs = st.rS; st.t = T.arr[st.rS] - 1.2; st.done = false; st.speed = st.calm ? st.speed : .4; st.play = !st.calm; lastKey = ''; chartKey = ''; drawAll(true);
    cvL.scrollIntoView({ behavior: st.calm ? 'auto' : 'smooth', block: 'start' });
  });
  let rsT = 0; window.addEventListener('resize', () => { clearTimeout(rsT); rsT = setTimeout(() => { chartKey = ''; drawAll(true); drawRide(); }, 120); });
  if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { st.calm = e.matches; if (e.matches) st.play = false; lastKey = ''; drawAll(true); });

  // ---------- シェア ----------
  function shareText() {
    const pk = R.peak, T = R.tr[pk.k];
    return '🚃 架空の路線で朝6〜10時の電車を走らせたら…いちばん混んだ電車は ' + hm(T.dep[pk.s]) + ' ' + ST[pk.s].n + '発で混雑率 ' + pct(pk.rate) + '。同じ電車でも ' + (T.carMaxI + 1) + '号車は ' + pct(T.carMax) + '、' + (T.carMinI + 1) + '号車は ' + pct(T.carMin) + '。階段の位置や1本のおくれで、混み具合はどう変わる？';
  }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- はじめる ----------
  buildCars(); syncInputs();
  if (st.calm) { st.t = 125; st.play = false; } else st.play = true;
  updateRide(); drawAll(true);
  requestAnimationFrame(loop);

  const stairsNum = v => v === 'front' ? .8 : v === 'mid' ? .5 : v === 'rear' ? .2 : clamp(+v, 0, 1);
  function snap(t) {
    const tt = totals(R, t), trains = [];
    for (const T of R.tr) {
      if (T.dep[0] > t) continue; const a = trainAt(T, t), on = !!a;
      let last = -1; for (let s = 0; s < NS - 1; s++) if (T.dep[s] <= t) last = s;
      const sec = on ? last : T.maxSec, L = T.load[sec];
      trains.push({ no: T.k + 1, dep0: hm(T.dep[0]), onLine: on, section: ST[sec].n + '→' + ST[sec + 1].n, cars: L.map((v, i) => +(v / R.cap[i] * 100).toFixed(1)), people: Math.round(sum(L)), rate: +(sum(L) / R.capT * 100).toFixed(1),
        maxRate: +(T.maxRate * 100).toFixed(1), late: +T.maxLate.toFixed(2) });
    }
    const pk = R.peak, cm = R.carMax, p1 = R.peak1h;
    return { time: hm(t), t, trains, peak: +(pk.rate * 100).toFixed(1), peakTime: hm(pk.time), peakTrain: pk.k + 1, peakSection: ST[pk.s].n + '→' + ST[pk.s + 1].n,
      peak1h: +(p1.rate * 100).toFixed(1), peak1hFrom: hm(p1.t0), peak1hSection: ST[p1.s].n + '→' + ST[p1.s + 1].n,
      peakCar: +(cm.rate * 100).toFixed(1), peakCarNo: cm.i + 1, maxLate: +R.maxLate.v.toFixed(2), leftBehind: Math.round(R.left),
      boarded: +tt.boarded.toFixed(3), alighted: +tt.alighted.toFixed(3), onboard: +tt.onboard.toFixed(3), arrived: +tt.arrived.toFixed(3), waiting: +tt.waiting.toFixed(3), running: tt.running,
      capacity: R.capT, seats: R.seatT, nTrains: R.n, delayedTrain: R.kd + 1 };
  }
  window.__t = {
    compute, ride: o => { o = o || {}; const r = ride(R, { station: o.station == null ? st.rS : o.station, time: o.time == null ? st.rT : o.time, car: o.car == null ? st.rC : o.car, skip: o.skip || 0 }); if (!r) return null;
      return Object.assign({}, r, { maxRate: +(r.maxRate * 100).toFixed(1), rates: r.rates.map(v => +(v * 100).toFixed(1)), trainRates: r.trainRates.map(v => +(v * 100).toFixed(1)), seat: +r.seat.toFixed(3), seatLater: +r.seatLater.toFixed(3), seatWord: seatWord(r)[0] }); },
    rideOptions() { const o = rideAll(), out = {}; Object.keys(o).forEach(k => { const r = o[k]; out[k] = r ? { train: r.train, dep: r.depText, car: r.car, maxRate: +(r.maxRate * 100).toFixed(1), seat: +r.seat.toFixed(3), seatLater: +r.seatLater.toFixed(3), word: seatWord(r)[0] } : null; }); return out; },
    set(o) {
      o = o || {}; const P = st.P;
      if (o.headway != null) P.headway = clamp(+o.headway, 2, 10);
      if (o.cars != null) P.cars = clamp(Math.round(+o.cars), 4, 15);
      if (o.demand != null) P.demand = clamp(+o.demand, .3, 2);
      if (o.stairs != null) { if (o.stairs === 'mix') P.mix = true; else { P.mix = false; P.stairs = stairsNum(o.stairs); } }
      if (o.mix != null) P.mix = !!o.mix;
      if (o.walkShare != null) P.walk = clamp(+o.walkShare > 1 ? +o.walkShare / 100 : +o.walkShare, 0, 1);
      if (o.delay != null) P.delay = clamp(+o.delay, 0, 15);
      if (o.station != null) st.zs = clamp(o.station | 0, 0, NS - 1);
      if (o.view != null) st.view = o.view;
      if (o.speed != null) st.speed = +o.speed;
      if (o.play != null) st.play = !!o.play;
      if (o.ride) { if (o.ride.station != null) st.rS = clamp(o.ride.station | 0, 0, NS - 2); if (o.ride.time != null) st.rT = +o.ride.time; if (o.ride.car != null) st.rC = o.ride.car | 0; }
      syncInputs(); recompute(true); return snap(st.t);
    },
    run(min) { st.t = min == null ? R.tEnd : clamp(+min, -2, R.tEnd); st.play = false; st.done = st.t >= R.tEnd; lastKey = ''; chartKey = ''; drawAll(true); return snap(st.t); },
    snap, hm, queue: (s, t) => queueAt(s, t == null ? st.t : t).q,
    get R() { return R; },
    get s() { return { P: Object.assign({}, st.P), t: st.t, time: hm(st.t), play: st.play, speed: st.speed, station: st.zs, follow: st.follow, view: st.view, calm: st.calm, done: st.done, ride: { station: st.rS, time: st.rT, car: st.rC }, share: shareText(), snap: snap(st.t) }; },
  };
})();
"""
ST_JS = [{"n": n, "k": k, "share": sh, "out": out, "mix": mix} for n, k, sh, out, mix in ST]
for a, b in (("__ST__", json.dumps(ST_JS, ensure_ascii=False)), ("__RUN__", json.dumps(RUN)), ("__BINS__", json.dumps(BINS)), ("__DBASE__", str(D_BASE)),
             ("__DWN__", str(DWN)), ("__DW0__", str(DW0)), ("__KD__", str(KD)), ("__SEP__", str(SEP)), ("__LIM__", str(LIM)), ("__LAM__", str(LAM)), ("__DWT__", str(DWT)),
             ("__DELAYT__", str(DELAY_T)), ("__SD__", str(SD)), ("__CAPE__", str(CAP_E)), ("__CAPM__", str(CAP_M)), ("__SEATE__", str(SEAT_E)), ("__SEATM__", str(SEAT_M)),
             ("__PPD__", str(PPD)), ("__WALK__", str(WALK_DEF))):
    JS = JS.replace(a, b)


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
    <p class="dk-note" style="font-weight:400">{esc(NOTE)}</p>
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

<script>{JS}</script>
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
    print(f"  10両の定員 {CARS10}人・座席 {SEATS10}人 ／ 6〜10時の割合の合計 {SH_SUM:.1f}% ／ 乗る人の割合の合計 {sum(s[2] for s in ST):.3f}")
