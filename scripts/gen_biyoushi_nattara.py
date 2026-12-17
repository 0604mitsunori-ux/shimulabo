# -*- coding: utf-8 -*-
"""美容師になったらシミュレーター（2026-12-17・リクエスト「美容師になったら」理由「将来の夢だから」）
   sims/biyoushi-nattara/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_biyoushi_nattara.py
   ① 美容師の1日を体験（お客さん3人：注文を聞く→カット→カラー→ブロー。Canvas）
   ② なるまでの道のり（養成施設→国家試験→免許。合格率は試験研修センターの公表値）
   ③ お給料と働き方（令和7年賃金構造基本統計調査・衛生行政報告例）
   ④ 髪の科学（のびる速さ・カラー・パーマのしくみ）
   出どころのある数字は SRC / EX / W（REFS を見て確かめたもの）。ゲームの点数・絵の長さなどは K（このページの設定＝めやす）。
   数字はこのファイルの定数から計算して、本文と JS の両方に入れる。"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "biyoushi-nattara"
NAME = "美容師になったらシミュレーター"
CAT = "仕事・働き方"
REQ = "美容師になったら"          # 読者のリクエスト（原文のまま）
REQ_WHY = "将来の夢だから"        # リクエストの理由（原文のまま）
TITLE = "美容師になったらシミュレーター｜カット・カラー・ブローを体験、なり方・国家試験・お給料もわかる｜シミュラボ"
DESC = ("将来の夢が美容師の人へ。お客さんの注文を聞いて、カット・カラー・ブローをする「美容師の1日」を体験できる無料シミュレーター。"
        "美容師になるまでの道のり（養成施設→国家試験→免許）、国家試験の合格率、お給料の統計、美容室の数、"
        "髪がのびる速さやカラー・パーマのしくみを、厚生労働省などの公式の数字と出典つきで、やさしく説明します。")
OG_T = "美容師になったら\nシミュレーター"
OG_D = "注文を聞いて、カット・カラー・ブロー。美容師の1日を体験しよう。なり方・国家試験の合格率・お給料の統計・髪の科学つき。"
H1 = "美容師になったら<br>シミュレーター"
LEAD = ("美容師になった1日を、体験してみましょう。お客さんの注文を聞いて、はさみで髪を切り、色をぬり、ドライヤーでかわかします。"
        "下では、美容師になるまでの道のり・お給料の統計・髪の科学も、公式の数字で見られます。")
NOTE = ("なり方・試験の合格率・お給料・美容室の数は、厚生労働省や理容師美容師試験研修センターなどの公式の数字です。"
        "ゲームの点数・髪の長さの線・お客さんの注文は、このページで決めた設定（めやす）で、本物の仕事の採点ではありません（くわしくは下の解説と参考資料）。")

# ---------- 出どころのある数字（REFS を見て確かめたもの） ----------
SRC = dict(
    Y_DAY=2, Y_NIGHT=2, Y_TSUSHIN=3,          # 養成施設の修業期間（年以上）：昼間・夜間・通信（厚生労働省）
    Q_N=55, Q_RATE=60, Q_KAMOKU=9,            # 筆記試験：55問中60%以上・9課目（試験研修センター「合格基準」）
    P_EISEI=20, P_KADAI=30,                   # 実技試験：衛生上の取扱い 減点20点以下／第1・第2課題 それぞれ減点30点以下
    KANRI_Y=3,                                # 管理美容師：美容師歴3年以上＋講習
    N_BIYOSHI=596942, N_BIYOSHI_UP=8651,      # 従業美容師数（令和8年3月末・衛生行政報告例）と前年からの増加
    N_SHOP=281687, N_SHOP_UP_PCT=1.4,         # 美容所数（令和8年3月末）と前年度比
    N_NEW=19261,                              # 令和7年度中に新しく免許を取った人
    GROW_D=0.3, GROW_M0=8, GROW_M1=10,        # 髪がのびる速さ：1日約0.3mm・1か月約8〜10mm（日本ヘアカラー工業会）
    HAIRS="約10万本", FALL0=50, FALL1=70,      # 髪の本数・1日に自然にぬける本数（同）
    COL_KEEP="2〜3か月", MANI_KEEP="約2〜4週間",  # 色もち：酸化染毛剤／ヘアマニキュア（同）
)
# 美容師国家試験の実施状況（理容師美容師試験研修センター「過去の試験実施状況」）：回・年度・受験者数・合格者数・合格率
EX = [
    (45, "令和3年度", 18536, 17104, 92.3), (46, "令和4年度", 3548, 2145, 60.5), (47, "令和4年度", 19505, 17266, 88.5),
    (48, "令和5年度", 4149, 2478, 59.7), (49, "令和5年度", 19523, 16888, 86.5), (50, "令和6年度", 4763, 2622, 55.0),
    (51, "令和6年度", 19776, 17427, 88.1), (52, "令和7年度", 4569, 2989, 65.4), (53, "令和7年度", 19850, 17273, 87.0),
    (54, "令和8年度", 4660, 3024, 64.9),
]
for _n, _y, _a, _b, _r in EX:
    assert round(_b / _a * 100, 1) == _r, (_n, _b / _a * 100)
# 令和7年賃金構造基本統計調査 職種第1表「理容・美容師」（一般労働者・産業計）
# 並び：年齢(歳)・勤続年数(年)・所定内実労働時間数(時間)・超過実労働時間数(時間)・きまって支給する現金給与額(千円)・所定内給与額(千円)・年間賞与その他特別給与額(千円)・労働者数(十人)
W = dict(
    all=[30.0, 6.8, 175, 6, 314.9, 303.1, 106.4, 4967],
    m=[31.5, 8.6, 176, 8, 365.6, 349.9, 138.2, 1653],
    f=[29.2, 5.9, 174, 5, 289.7, 279.7, 90.5, 3314],
    big=[44.2, 12.5, 178, 20, 379.9, 334.0, 279.3, 172],     # 企業規模 1,000人以上（男女計）
    mid=[27.0, 6.0, 178, 10, 323.2, 308.3, 90.5, 2072],      # 100〜999人
    small=[31.3, 7.1, 172, 3, 304.5, 297.2, 107.5, 2723],    # 10〜99人
)
WN = dict(all="男女の合計", m="男性", f="女性", big="1,000人以上の会社", mid="100〜999人の会社", small="10〜99人の会社")

# ---------- このページで決めた設定（めやす） ----------
K = dict(
    N=64, NS=10,                 # 絵：髪の束の数・1束を分ける数
    SPAN=50,                     # 絵：頭のてっぺんから画面の下までを50cmとしてかく
    L0=44.5, LJ=1.7,             # 絵：来たときの髪の長さ（頭のてっぺんから cm）と、ばらつき
    LMIN=13,                     # 絵：これより上（えりあしより上）は、はさみで切れない
    DOME=9,                      # 絵：頭の丸みの深さ cm
    LINES=dict(ago=23, kata=29, mune=37),     # 絵：あご・かた・むねの線（頭のてっぺんから cm）
    LNAME=dict(ago="あごの線", kata="かたの線", mune="むねの線"),
    COLS=dict(brown=["ナチュラルブラウン", "#8b5a3c"], pink=["ピンクブラウン", "#b0606e"], ash=["アッシュグレー", "#7d8794"], orange=["オレンジブラウン", "#c0702e"]),
    ORD=[  # お客さんの注文（このページで作った例）
        dict(t="朝", who="1人目", len="kata", col="brown", base="#2a1d16", say="かたの線で、まっすぐそろえてください。色は、ナチュラルブラウンでおねがいします。"),
        dict(t="昼", who="2人目", len="ago", col="pink", base="#1f1a1c", say="思いきって、あごの線のボブにしたいです。色は、ピンクブラウンがいいな。"),
        dict(t="夕方", who="3人目", len="mune", col="ash", base="#33241a", say="長さは、むねの線でそろえるだけで。色は、アッシュグレーにしてみたいです。"),
    ],
    KC=14,                       # 採点：カット＝100−14×（注文の長さからのずれの平均 cm）
    WRONG=0.4,                   # 採点：色をまちがえたとき、カラーの点にかける数
    KH=8,                        # 採点：ドライヤーを同じ所に当てすぎた1回につき、ブローから引く点
    WT=[0.4, 0.3, 0.3],          # 採点：まんぞく度＝カット×0.4＋カラー×0.3＋ブロー×0.3
    STAR=[90, 75, 60, 40],       # 星5・4・3・2になる点
    BRUSH=0.085,                 # 操作：はけが色をぬる広さ（絵のはばの何倍か）
    DRYR=0.2, DRY=1.25,          # 操作：ドライヤーの風がとどくはば（絵のはばの何倍か）と、1秒でかわく量
    HOT=1.5,                     # 操作：ドライヤーを同じ所に当てつづけて「あつい！」になるまでの秒数
    DEVT=2.0,                    # 演出：カラーを流す時間（秒）。本物は薬をぬってから時間をおく
)


def yen_man(sen):  # 千円 → 「◯万◯千円」
    v = round(sen * 1000)
    man, rest = divmod(v, 10000)
    return f"{man}万{rest:,}円" if rest else f"{man}万円"


def annual(key):   # 1年分のめやす（千円）＝きまって支給する現金給与額×12＋年間賞与その他特別給与額
    r = W[key]
    return round(r[4] * 12 + r[6], 1)


LINE_TXT = "・".join(K["LNAME"][k] + str(v) + "cm" for k, v in K["LINES"].items())
PER_SHOP = SRC["N_BIYOSHI"] / SRC["N_SHOP"]
BIG = [e for e in EX if e[2] >= 10000]
SML = [e for e in EX if e[2] < 10000]
LAST_BIG, LAST_SML = BIG[-1], SML[-1]


def exam_table():
    rows = "".join(f"<tr><td>第{n}回（{y}）</td><td>{a:,}人</td><td>{b:,}人</td><td>{r:.1f}%</td></tr>" for n, y, a, b, r in reversed(EX))
    return ('<div class="tbl-scroll"><table><thead><tr><th>回（実施年度）</th><th>受験した人</th><th>合格した人</th><th>合格率</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def road_table():
    rows = [("昼間課程", f"{SRC['Y_DAY']}年以上", "昼に学校へ通う"), ("夜間課程", f"{SRC['Y_NIGHT']}年以上", "夜に学校へ通う"),
            ("通信課程", f"{SRC['Y_TSUSHIN']}年以上", "家で学び、決められた日に学校で授業を受ける")]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return f'<div class="tbl-scroll"><table><thead><tr><th>学び方</th><th>学ぶ長さ</th><th>どんな学び方？</th></tr></thead><tbody>{body}</tbody></table></div>'


def wage_table():
    rows = ""
    for k in ("all", "m", "f", "small", "mid", "big"):
        r = W[k]
        rows += (f"<tr><td>{WN[k]}</td><td>{r[0]:.1f}歳</td><td>{r[1]:.1f}年</td><td>{r[2]}＋{r[3]}時間</td><td>{yen_man(r[4])}</td>"
                 f"<td>{yen_man(r[6])}</td><td>{yen_man(annual(k))}</td><td>{r[7] * 10:,}人</td></tr>")
    return ('<div class="tbl-scroll"><table class="bn-wide"><thead><tr><th>くくり</th><th>平均の年齢</th><th>つとめた年数</th><th>1か月の時間（決まった時間＋残業）</th>'
            '<th>月の給料（6月分）</th><th>1年のボーナスなど</th><th>1年分（計算）</th><th>調べた人数</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def const_table():
    rows = [
        ("養成施設で学ぶ長さ", f"昼間{SRC['Y_DAY']}年・夜間{SRC['Y_NIGHT']}年・通信{SRC['Y_TSUSHIN']}年（以上）", "厚生労働省"),
        ("筆記試験の合格の基準", f"{SRC['Q_N']}問中{SRC['Q_RATE']}%以上（{SRC['Q_KAMOKU']}課目に0点がない）", "試験研修センター"),
        ("実技試験の合格の基準", f"衛生上の取扱い：減点{SRC['P_EISEI']}点以下／第1課題・第2課題：それぞれ減点{SRC['P_KADAI']}点以下", "試験研修センター"),
        (f"第{LAST_SML[0]}回の合格率", f"{LAST_SML[4]:.1f}%（{LAST_SML[2]:,}人中{LAST_SML[3]:,}人）", "試験研修センター"),
        (f"第{LAST_BIG[0]}回の合格率", f"{LAST_BIG[4]:.1f}%（{LAST_BIG[2]:,}人中{LAST_BIG[3]:,}人）", "試験研修センター"),
        ("はたらいている美容師", f"{SRC['N_BIYOSHI']:,}人（令和8年3月末）", "厚生労働省（衛生行政報告例）"),
        ("美容所（美容室）の数", f"{SRC['N_SHOP']:,}施設（令和8年3月末）", "厚生労働省（衛生行政報告例）"),
        ("1施設あたりの美容師", f"約{PER_SHOP:.1f}人（上の2つをわり算）", "このページの計算"),
        ("月の給料（男女の合計）", f"{yen_man(W['all'][4])}（令和7年6月分）", "賃金構造基本統計調査"),
        ("1年のボーナスなど（男女の合計）", yen_man(W["all"][6]), "賃金構造基本統計調査"),
        ("1年分", f"{yen_man(annual('all'))}（月の給料×12＋ボーナスなど）", "このページの計算"),
        ("髪がのびる速さ", f"1日約{SRC['GROW_D']}mm・1か月約{SRC['GROW_M0']}〜{SRC['GROW_M1']}mm", "日本ヘアカラー工業会"),
        ("髪の長さの線（絵）", LINE_TXT + f"、来たときの長さ 約{K['L0']}cm（頭のてっぺんから）", "設定（めやす）"),
        ("カットの点", f"100−{K['KC']}×（注文からのずれの平均cm）", "設定（めやす）"),
        ("カラーの点", f"色をぬれた割合。色をまちがえたら×{K['WRONG']}", "設定（めやす）"),
        ("ブローの点", f"かわいた割合−{K['KH']}点×（当てすぎの回数）", "設定（めやす）"),
        ("まんぞく度", f"カット×{K['WT'][0]}＋カラー×{K['WT'][1]}＋ブロー×{K['WT'][2]}", "設定（めやす）"),
    ]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return f'<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>数字</th><th>出どころ</th></tr></thead><tbody>{body}</tbody></table></div>'


FAQ = [
    ("美容師になるには、どうすればいいですか？",
     f"高校を卒業したあと、都道府県知事が指定した「美容師養成施設」（美容の専門学校など）で学び、国家試験に合格して、免許を申請します。"
     f"学ぶ長さは、昼間課程と夜間課程が{SRC['Y_DAY']}年以上、通信課程が{SRC['Y_TSUSHIN']}年以上です。厚生労働省のページには、入学できる人について「高等学校卒業者（当分の間は中学校卒業者も可）」と書かれています。"),
    ("美容師の国家試験は、むずかしいですか？",
     f"試験は1つの年度に2回あります。最近では、第{LAST_BIG[0]}回（受けた人{LAST_BIG[2]:,}人）の合格率が{LAST_BIG[4]:.1f}%、第{LAST_SML[0]}回（受けた人{LAST_SML[2]:,}人）が{LAST_SML[4]:.1f}%でした。"
     f"受ける人が多い回は、10人のうち9人近くが合格しています。試験には、筆記試験（{SRC['Q_N']}問中{SRC['Q_RATE']}%以上の正解が必要）と、実技試験（カッティングなど）があります。"),
    ("美容師のお給料は、どのくらいですか？",
     f"国の「令和7年賃金構造基本統計調査」では、理容師・美容師（会社などにやとわれている人・平均{W['all'][0]:.1f}歳）の月の給料は{yen_man(W['all'][4])}、1年のボーナスなどは{yen_man(W['all'][6])}でした。"
     f"1年分を計算すると、約{yen_man(annual('all'))}です。ただし、これは10人以上がはたらく会社でやとわれている人の平均です。"
     "小さなお店の人や、自分でお店を開いている人は入っていません。経験やお客さんの数で、人によって大きくちがいます。"),
    ("美容師は、日本に何人くらいいますか？",
     f"厚生労働省によると、令和8年3月末に、美容所（美容室）ではたらいている美容師は{SRC['N_BIYOSHI']:,}人、美容所は{SRC['N_SHOP']:,}施設です。"
     f"わり算をすると、1施設あたり約{PER_SHOP:.1f}人。小さなお店が多いことがわかります。令和7年度には、{SRC['N_NEW']:,}人が新しく美容師の免許を取りました。"),
    ("髪の毛は、1か月にどのくらいのびますか？",
     f"日本ヘアカラー工業会のページによると、1日に約{SRC['GROW_D']}mm、1か月に約{SRC['GROW_M0']}〜{SRC['GROW_M1']}mmです。"
     f"1cmに少し足りないくらいですね。髪は全部で{SRC['HAIRS']}あり、1日に平均{SRC['FALL0']}〜{SRC['FALL1']}本が自然にぬけるとされています。のび方は、人によってちがいます。"),
    ("ヘアカラーで、どうして髪の色が変わるのですか？",
     "いちばんよく使われる「酸化染毛剤（ヘアカラー）」は、2つの薬をまぜて使います。アルカリ剤で髪がふくらみ、色のもと（酸化染料）が中に入ります。"
     "そこで色のもとが酸化して、くっつき合って色が出ます。同時に、過酸化水素が、髪の黒い色のもと（メラニン色素）を分解して、髪を明るくします。"
     "かぶれることがあるので、毎回、使う前に皮膚アレルギー試験（パッチテスト）が必要とされています。"),
    ("このゲームの点数は、本物の美容師の採点と同じですか？",
     "いいえ。ゲームの点数（まんぞく度）は、このページで決めた設定（めやす）です。本物の仕事では、お客さんの髪のくせ・量・いたみ具合、顔の形、気持ちなどを見て、もっとたくさんのことを考えます。"
     "国家試験の実技も、決められた課題と減点のルールで採点されるので、このゲームとはちがいます。"),
]
REL = [("sensei-ni-nattara", "🏫", "先生になったらどうなる？シミュレーター"), ("kami-nobiru", "✂️", "髪が伸びるまでシミュレーター"),
       ("biyou-iji", "💇", "美容の年間維持費シミュレーター"), ("kinmu-jikan", "⏱", "勤務時間 計算"),
       ("color-test", "🎨", "色のテスト"), ("natto-mazeru", "🥢", "納豆まぜまぜシミュレーター")]

QUIZ = [
    ("問1　美容師になるために、国家試験の前に通う所は？",
     f"<b>美容師養成施設</b>（都道府県知事が指定した、美容の専門学校など）。昼間・夜間は{SRC['Y_DAY']}年以上、通信は{SRC['Y_TSUSHIN']}年以上、学びます。"),
    ("問2　美容師の免許は、だれの免許？",
     "<b>厚生労働大臣の免許</b>。免許がない人は、仕事として美容をすることができません。"),
    (f"問3　筆記試験は{SRC['Q_N']}問。何%以上の正解が必要？",
     f"<b>{SRC['Q_RATE']}%以上</b>。しかも、{SRC['Q_KAMOKU']}つの課目のどれも、0点ではいけません。"),
    ("問4　髪は、1か月にどのくらいのびる？",
     f"<b>約{SRC['GROW_M0']}〜{SRC['GROW_M1']}mm</b>（1日に約{SRC['GROW_D']}mm）。1cmに少し足りないくらいです。"),
    ("問5　パーマの1剤は、髪の中の何を切る？",
     "<b>シスチン結合</b>（硫黄どうしのつながり）。形を変えたあと、2剤でつなぎ直すと、その形が残ります。"),
]

ARTICLE = f"""
<h2>このシミュレーターでできること</h2>
<ol>
<li><b>注文を聞く</b>：お客さんの話を読んで、「長さ」と「色」をえらびます。聞きまちがえると、その後がじょうずでも、まんぞく度は下がります。</li>
<li><b>カット</b>：絵の上を、指やマウスで横になぞると、はさみで髪が切れます。ピンクの点線が、えらんだ長さです。切った髪は、もどりません。</li>
<li><b>カラー</b>：髪の上をなぞって、色のクリームをぬります。ぬりのこしが少ないほど、高い点になります。</li>
<li><b>ブロー</b>：ドライヤーを動かしながら、髪をかわかします。同じ所に当てつづけると「あつい！」となって、点が引かれます。</li>
<li><b>しあがり</b>：お客さんのまんぞく度（星5つまで）が出ます。朝・昼・夕方の3人で、1日が終わります。</li>
</ol>
<p>指でうまくなぞれないときは、「お手本（じどう）」をおすと、今の作業を代わりにやってくれます。点数は、すべてこのページで決めた<b>設定（めやす）</b>です。</p>

<h2>美容師になるまでの道</h2>
<p>結論から言うと、<b>学校で学ぶ → 国家試験に合格する → 免許をもらう</b>、の3つです。美容師は、厚生労働大臣の免許がいる仕事で、免許がない人は、仕事として美容をすることができません。</p>
<ol>
<li><b>美容師養成施設に入る</b>：都道府県知事が指定した学校です。厚生労働省のページには、入れる人について「高等学校卒業者（当分の間は中学校卒業者も可）」と書かれています。</li>
<li><b>決められた長さだけ学ぶ</b>：下の表のとおりです。学科（教科書の勉強）と実習（手を動かす練習）の両方があります。</li>
<li><b>国家試験を受ける</b>：養成施設を卒業した人が受けられます。試験は、理容師美容師試験研修センターが行います。</li>
<li><b>免許を申請する</b>：合格した人が申請すると、美容師名簿に登録されて、免許がもらえます。</li>
</ol>
{road_table()}
<p>高校を卒業した年の春に昼間課程に入ると、いちばん早くて{18 + SRC['Y_DAY']}歳になる年度に卒業できる計算です（入学した年度のはじめの年齢＋学ぶ年数で計算しためやす）。</p>

<h2>国家試験は、どんな試験？</h2>
<p>筆記試験と実技試験の2つがあります。試験研修センターが公表している合格の基準は、次のとおりです。</p>
<ul>
<li><b>筆記試験</b>：{SRC['Q_N']}問のうち{SRC['Q_RATE']}%以上の正解。課目は、関係法規・制度及び運営管理、公衆衛生・環境衛生、感染症、衛生管理技術、人体の構造及び機能、皮膚科学、香粧品化学、文化論、美容技術理論の{SRC['Q_KAMOKU']}つで、どれも0点ではいけません。</li>
<li><b>実技試験</b>：「衛生上の取扱い」は減点{SRC['P_EISEI']}点以下。「基礎的技術」は、第1課題（カッティング）と第2課題（第54回はワインディング）が、それぞれ減点{SRC['P_KADAI']}点以下。</li>
</ul>
<p>はさみの技術だけでなく、<b>清潔にすること・皮膚や髪の科学・法律</b>も出るのが、この試験の特ちょうです。お客さんのはだや髪にさわる仕事だからです。</p>
<p>合格率は、回によって大きくちがいます。下の表を見ると、試験は1つの年度に2回あって、受ける人が約2万人の回と、5千人より少ない回が、交互にならんでいます。</p>
{exam_table()}
<p>受ける人が多い回の合格率は{min(e[4] for e in BIG):.1f}〜{max(e[4] for e in BIG):.1f}%、少ない回は{min(e[4] for e in SML):.1f}〜{max(e[4] for e in SML):.1f}%でした（第{EX[0][0]}回〜第{EX[-1][0]}回）。学校でしっかり練習した人の多くが、合格している試験だと言えそうです。</p>

<h2>美容師は、どのくらいいる？</h2>
<p>厚生労働省のページによると、令和8年3月末に、美容所（美容室）ではたらいている美容師は<b>{SRC['N_BIYOSHI']:,}人</b>で、前の年より{SRC['N_BIYOSHI_UP']:,}人ふえました。美容所は<b>{SRC['N_SHOP']:,}施設</b>で、前の年度より{SRC['N_SHOP_UP_PCT']}%ふえています。令和7年度に新しく免許を取った人は{SRC['N_NEW']:,}人です。</p>
<p>人数を施設の数でわると、1施設あたり約<b>{PER_SHOP:.1f}人</b>（このページの計算）。1人や2人でやっている小さなお店が、たくさんあることがわかります。</p>
<p>同じページには、お店が多すぎること・料金が安くなっていること・お客さんがへっていることが、もうけがへる原因になっている、とも書かれています。お店の数が多いぶん、えらんでもらう工夫がいる仕事です。</p>

<h2>お給料の統計を、正直に読む</h2>
<p>国が毎年調べている「賃金構造基本統計調査」（令和7年）には、「理容・美容師」の数字があります。男女の合計では、平均{W['all'][0]:.1f}歳・つとめて{W['all'][1]:.1f}年の人で、<b>月の給料は{yen_man(W['all'][4])}</b>（令和7年6月分。税金などを引く前で、残業代もふくむ）、<b>1年のボーナスなどは{yen_man(W['all'][6])}</b>でした。月の給料を12倍してボーナスなどを足すと、1年分は約<b>{yen_man(annual('all'))}</b>です（このページの計算）。</p>
{wage_table()}
<p>この数字を読むときは、次の4つに気をつけてください。</p>
<ul>
<li><b>理容師と美容師が、いっしょ</b>の数字です。美容師だけの数字ではありません。</li>
<li><b>10人以上がはたらく会社などに、やとわれている人</b>の平均です。調べた人数は、男女の合計で{W['all'][7] * 10:,}人。はたらいている美容師{SRC['N_BIYOSHI']:,}人の、ほんの一部です。小さなお店の人や、自分でお店を開いている人は、入っていません。</li>
<li><b>平均の年齢がわかい</b>（{W['all'][0]:.1f}歳・つとめて{W['all'][1]:.1f}年）人たちの数字です。経験が長い人の給料が、これと同じとはかぎりません。</li>
<li>男性と女性、会社の大きさでくらべるときは、<b>年齢やつとめた年数もちがう</b>ことに注意します。人数が少ないくくりは、数字がゆれやすくなります。</li>
</ul>
<p>お金だけを見ると、とても高い仕事とは言えないかもしれません。でも、この統計に入っていない、自分のお店を開く道もあります（下の「はたらき方」へ）。お客さんの「ありがとう」を、目の前で聞ける仕事でもあります。</p>

<h2>はたらき方：お店ではたらく・自分のお店を開く</h2>
<p>厚生労働省の「美容師法の概要」には、美容師のはたらき方のルールが書かれています。</p>
<ul>
<li><b>美容は、美容所でする</b>のが決まりです。病気などでお店に来られない人の所へ行くときや、結婚式などの直前に行うときなどは、出かけてすることができます。</li>
<li><b>道具やタオルは、清潔に</b>しておかなければなりません。保健所の人（環境衛生監視員）が、お店を見に来ることもあります。</li>
<li><b>お店を開くとき</b>は、都道府県知事（保健所のある市や特別区では、市長や区長）に届け出て、検査を受けてから使います。</li>
<li>美容師がいつも2人以上いるお店には、<b>管理美容師</b>をおきます。美容師を{SRC['KANRI_Y']}年以上して、決められた講習を終えた人がなれます。</li>
<li>髪を切る・パーマ・髪をゆう・化粧のほか、<b>髪を染めること・まつ毛エクステンション</b>も、美容師の仕事にふくまれます。</li>
</ul>

<h2>髪の科学①：髪は1か月にどのくらいのびる？</h2>
<p>日本ヘアカラー工業会のページによると、髪は<b>1日に約{SRC['GROW_D']}mm、1か月に約{SRC['GROW_M0']}〜{SRC['GROW_M1']}mm</b>のびます。髪は全部で{SRC['HAIRS']}。1日に平均{SRC['FALL0']}〜{SRC['FALL1']}本が、自然にぬけるとされています。</p>
<p>だから、前髪を1cm切りすぎても、1か月と少しで、もとの長さにもどる計算です。「切った髪はもどらないけれど、また、のびてくる」。美容師さんが、長さをお客さんとよく相談してから切るのは、このためです。</p>

<h2>髪の科学②：カラーのしくみ</h2>
<p>髪は、外がわの「キューティクル」、中の「コルテックス」、しんの「メデュラ」の3つの層でできています。髪の色は、コルテックスにある<b>メラニン色素</b>で決まります。メラニンには、黒かっ色のユーメラニンと、黄赤色のフェオメラニンの2種類があります。</p>
<p>美容室でよく使う「酸化染毛剤（ヘアカラー）」は、色のもと（酸化染料）が入った1剤と、過酸化水素が入った2剤を、まぜて使います。</p>
<ol>
<li><b>ふくらむ</b>：アルカリ剤で、髪がふくらみます。</li>
<li><b>入る</b>：色のもと（酸化染料）が、髪の中に入ります。</li>
<li><b>明るくなる</b>：過酸化水素が、メラニン色素を分解して、髪を明るくします。</li>
<li><b>色が出る</b>：色のもとが酸化して、くっつき合って、色が出ます。</li>
</ol>
<p>色もちは{SRC['COL_KEEP']}と説明されています。いっぽう、ヘアマニキュアは、髪の表面の近くに色をつけるもので、色もちは{SRC['MANI_KEEP']}です。ヘアカラーは、体の調子などで、かぶれること（アレルギー）があるので、毎回、使う前に<b>皮膚アレルギー試験（パッチテスト）</b>が必要とされています。子どもが自分でためすものではありません。</p>

<h2>髪の科学③：パーマのしくみ</h2>
<p>髪は、おもに「ケラチン」というたんぱく質でできています。ケラチンどうしは、いくつかの種類のつながりで、形がとめられています。その1つが、硫黄どうしがつながった<b>シスチン結合</b>です。日本パーマネントウェーブ液工業組合のページでは、パーマのしくみが次のように説明されています。</p>
<ol>
<li><b>1剤で切る</b>：1剤（還元剤）が、シスチン結合を切ります。髪はやわらかくなります。</li>
<li><b>形を作る</b>：ロッドにまいて、カールの形にします。</li>
<li><b>2剤でつなぐ</b>：2剤（酸化剤）が、切れた結合を、その形のままつなぎ直します。これで、カールが残ります。</li>
</ol>
<p>ストレートパーマも、しくみは同じです。2剤でつなぎ直すとき、髪が曲がっているか、まっすぐかのちがいだけ、と説明されています。上の「④ 髪の科学」のスライダーで、ようすを見られます（絵は、わかりやすくした図です）。</p>

<h2>使った数字</h2>
{const_table()}

<h2>たしかめクイズ</h2>
<div class="bn-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること（めやす）</h2>
<ul>
<li>髪は、後ろから見た{K['N']}本の束としてかいています。本物の髪は{SRC['HAIRS']}あり、くせ・太さ・量が人によってちがいます。</li>
<li>あご・かた・むねの線と、来たときの髪の長さは、絵のための設定です。本物は、体の大きさで変わります。</li>
<li>カットは「横にまっすぐそろえる」だけです。本物は、段をつけたり、量をへらしたり、たくさんの切り方があります。</li>
<li>カラーは、ぬったらすぐに色が出るようにしています。本物は、薬をぬってから時間をおきます。パッチテストや、薬をまぜる作業も、はぶいています。</li>
<li>お客さんの注文は、このページで作った例です。1日に3人というのも、ゲームのための数です。</li>
<li>シャンプー・そうじ・予約の受付・練習など、ほかの仕事は入れていません。</li>
<li>まんぞく度の点数と星は、すべて設定（めやす）です。</li>
</ul>

<h2>まとめ：美容師は、技術と科学と、話を聞く力の仕事</h2>
<p>美容師になるには、養成施設で{SRC['Y_DAY']}年以上（通信は{SRC['Y_TSUSHIN']}年以上）学び、国家試験に合格して、免許をもらいます。試験には、はさみの技術だけでなく、衛生や髪の科学も出ます。お給料の統計は、けっして高いとは言えませんが、自分のお店を開く道もある仕事です。上のゲームで、注文を聞きまちがえると点が下がったように、いちばん大事なのは「お客さんの話をよく聞くこと」かもしれません。将来の夢が美容師の人は、家の人の髪をかわかすお手つだいから、はじめてみてはどうでしょう。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "厚生労働省「美容師法の概要」 " + a("https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/0000124874.html") +
    " （美容師は厚生労働大臣の免許。養成施設は昼間課程2年・夜間課程2年・通信課程3年以上。美容所の届出と検査、管理美容師は美容師歴3年以上で講習を修了、染毛やまつ毛エクステンションも美容にあたる、道具の清潔、出張できる場合）",
    "厚生労働省「理容師・美容師免許の取得まで」 " + a("https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/kenkou/riyoushi/") +
    " （入所資格は高等学校卒業者（当分の間は中学校卒業者も可）。国家試験と名簿への登録は、厚生労働大臣が指定した理容師美容師試験研修センターが行う）",
    "厚生労働省「美容業概要」 " + a("https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/kenkou_iryou/kenkou/seikatsu-eisei/seikatsu-eisei03/06.html") +
    " （令和8年3月末の従業美容師数59万6,942人・前年より8,651人増、美容所数28万1,687施設・前年度比1.4%増＝衛生行政報告例。令和7年度に新たに免許を取得した者19,261人＝試験研修センター調べ。経営の動向）",
    "公益財団法人 理容師美容師試験研修センター「過去の試験実施状況」 " + a("https://www.rbc.or.jp/exam/past_result/") +
    f" （美容師国家試験 第{EX[0][0]}回〜第{EX[-1][0]}回の受験者数・合格者数・合格率）",
    "公益財団法人 理容師美容師試験研修センター「理容師国家試験及び美容師国家試験の合格基準」 " + a("https://www.rbc.or.jp/exam/criteria/") +
    " （筆記試験は55問中60%以上の正答率で、どの課目にも無得点がないこと。実技試験は、衛生上の取扱試験が減点20点以下、第1課題（カッティング）・第2課題（ワインディング）がそれぞれ減点30点以下）",
    "厚生労働省「令和7年賃金構造基本統計調査」一般労働者 職種 第1表「職種（小分類）、性別きまって支給する現金給与額、所定内給与額及び年間賞与その他特別給与額（産業計）」（政府統計の総合窓口 e-Stat・2026年3月24日公開） " +
    a("https://www.e-stat.go.jp/stat-search/files?tclass=000001229512&cycle=0") +
    " （「理容・美容師」の年齢・勤続年数・実労働時間数・きまって支給する現金給与額・年間賞与その他特別給与額・労働者数。企業規模10人以上）",
    "日本ヘアカラー工業会「毛髪の基礎知識」 " + a("https://jhcia.org/information/2_basicknowledge.html") +
    " （髪は1日約0.3mm・1か月約8〜10mmのびる。頭髪は約10万本、自然にぬけるのは1日平均50〜70本。キューティクル・コルテックス・メデュラの3層。メラニン色素は2種類）",
    "日本ヘアカラー工業会「ヘアカラーリング製品の分類（詳細）」 " + a("https://jhcia.org/information/1_classification.html") +
    " （酸化染毛剤のしくみ：アルカリ剤で毛髪が膨潤し、酸化染料が浸透して酸化・結合し発色。過酸化水素がメラニン色素を分解。色持ち2〜3か月。ヘアマニキュアは約2〜4週間。毎回のパッチテスト）",
    "日本パーマネントウェーブ液工業組合「パーマのメカニズム」 " + a("https://www.perm.or.jp/about-perm/mechanism/") +
    " （毛髪の主成分はケラチン。1剤の還元剤がシスチン結合を切り、2剤の酸化剤が再結合させる。ウェーブとストレートのしくみは同じ）",
    f"髪の長さの線（{LINE_TXT}）、来たときの髪の長さ、お客さんの注文、カット・カラー・ブローの点数とまんぞく度の計算、ドライヤーの「あつい！」の秒数は、"
    "このページでゲーム用に決めた設定（めやす）です。1年分の給料と1施設あたりの人数は、上の統計の数字からこのページで計算しました。",
]

STAGE = r"""
<style>
.panel h2.bn-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.bn-h:first-child{margin-top:0}
.bn-req{border:1.5px solid #e7b6c6;background:#fff5f8;border-radius:14px;padding:12px 14px;margin:12px 0 0;max-width:680px}
.bn-req b{display:block;font-size:12.5px;color:#a2365a;letter-spacing:.04em}
.bn-req blockquote{margin:6px 0 0;padding:0 0 0 12px;border-left:4px solid #e58aa8;font-size:17px;font-weight:800;color:var(--ink);line-height:1.5}
.bn-req blockquote small{display:block;font-size:13px;font-weight:700;color:var(--ink-2)}
.bn-lead2{font-size:13px;color:var(--ink-2);margin:10px 0 0;max-width:680px;line-height:1.75}
.bn-steps{display:flex;flex-wrap:wrap;gap:5px;margin:0 0 10px}
.bn-steps span{font-size:12px;font-weight:800;border-radius:999px;padding:5px 10px;border:1.5px solid var(--line);color:var(--ink-3);background:#fff}
.bn-steps span.on{background:#fde7ee;border-color:#d9537f;color:#8a1f45}
.bn-steps span.ok{background:#eefaf3;border-color:#7cc79a;color:#1c6b3d}
.bn-say{position:relative;background:#fff;border:2px solid #e7b6c6;border-radius:16px;padding:11px 14px;margin:0 0 10px;font-weight:700;line-height:1.7;font-size:14.5px;overflow-wrap:anywhere}
.bn-say small{display:block;font-size:12px;color:#a2365a;font-weight:800}
.bn-chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 0;align-items:center}
.bn-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink);min-height:42px;display:inline-flex;align-items:center;gap:6px}
.bn-chips button.on{background:#fde7ee;border-color:#d9537f;color:#8a1f45}
.bn-chips button i{display:inline-block;width:16px;height:16px;border-radius:50%;border:1px solid rgba(0,0,0,.25)}
.bn-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;min-width:2.6em}
#bnAsk{margin:0 0 12px}
#bnWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #d9b9c4;background:#f6e9e4;max-width:520px;margin:0 auto}
#bnMain{display:block;width:100%;aspect-ratio:4/5;touch-action:none;cursor:crosshair;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;outline-offset:-3px}
.bn-hud{position:absolute;left:8px;top:8px;font-weight:800;color:#fff;background:rgba(70,24,44,.84);border-radius:12px;padding:6px 11px;line-height:1.35;pointer-events:none;font-size:12.5px;max-width:62%}
.bn-hud b{font-size:15px;display:block}
.bn-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.bn-stat{font-size:13.5px;font-weight:800;color:#6b1f3c;background:#fdeef3;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.7;overflow-wrap:anywhere}
.bn-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.bn-ctrl .btn{width:auto;padding:11px 16px;min-height:46px}
.bn-ctrl .btn:disabled{opacity:.45;cursor:default}
.bn-res{margin-top:12px}
.bn-card{border:1.5px solid #e7b6c6;background:#fff;border-radius:14px;padding:12px 14px;margin:8px 0;line-height:1.7;font-size:14px;overflow-wrap:anywhere}
.bn-card b.st{font-size:20px;letter-spacing:.06em;color:#e0a100}
.bn-card small{color:var(--ink-2)}
.bn-sum{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:10px}
.bn-sum div{background:#fdeef3;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.bn-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.bn-sum b{display:block;font-size:18px;color:#6b1f3c;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.bn-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.bn-note{font-size:13.5px;color:var(--ink);background:#fdeef3;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.75;overflow-wrap:anywhere}
.bn-road{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px;margin-top:10px}
.bn-road div{background:#fff;border:1.5px solid #e7b6c6;border-radius:12px;padding:9px 6px;text-align:center;font-size:12.5px;font-weight:800;line-height:1.5;min-width:0;overflow-wrap:anywhere}
.bn-road div em{display:block;font-style:normal;font-size:20px}
.bn-road div small{display:block;font-weight:700;color:var(--ink-2);font-size:11.5px}
#bnExam{display:block;width:100%;aspect-ratio:16/8;border-radius:14px;background:#fffafb;border:1px solid var(--line);margin-top:12px}
#bnSci{display:block;width:100%;aspect-ratio:16/8;border-radius:14px;background:#fffafb;border:1px solid var(--line);margin-top:10px}
.bn-sl{margin-top:10px}
.bn-sl label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:13px}
.bn-sl label b{font-size:13.5px;color:#a2365a;font-variant-numeric:tabular-nums;text-align:right}
.bn-sl input[type=range]{width:100%;height:32px;accent-color:#d9537f}
.bn-sel{font:inherit;font-weight:800;font-size:14px;padding:8px 10px;border-radius:10px;border:1.5px solid var(--line);background:#fff;min-height:42px;max-width:100%}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:520px}.article .tbl-scroll table.bn-wide{min-width:820px}
.bn-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.bn-quiz summary{cursor:pointer;font-weight:700}
.bn-quiz p{margin:8px 0 2px}
@media (max-width:640px){#bnExam,#bnSci{aspect-ratio:4/3}.bn-ctrl .btn{padding:11px 13px}.bn-sum{grid-template-columns:repeat(2,minmax(0,1fr))}.bn-sum b{font-size:16.5px}.bn-road{grid-template-columns:repeat(2,minmax(0,1fr))}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="bn-h">① 美容師の1日を体験（お客さん3人）</h2>
    <div class="bn-steps" id="bnSteps" aria-label="作業の順番"></div>
    <p class="bn-say" id="bnSay" aria-live="polite"></p>
    <div id="bnAsk">
      <div class="bn-chips" id="bnLen"><span class="bn-lab">長さ</span></div>
      <div class="bn-chips" id="bnCol"><span class="bn-lab">色</span></div>
    </div>
    <div id="bnWrap">
      <canvas id="bnMain" tabindex="0" aria-label="美容室のいすにすわったお客さんを、後ろから見た絵。なぞると、はさみで髪が切れたり、色がぬれたり、ドライヤーでかわかせたりします"></canvas>
      <div class="bn-hud" id="bnHud"></div>
    </div>
    <p class="bn-hint" id="bnHint"></p>
    <p class="bn-stat" id="bnStat" aria-live="polite"></p>
    <div class="bn-ctrl">
      <button class="btn btn-primary" id="bnNext" type="button"></button>
      <button class="btn btn-ghost" id="bnAuto" type="button">🤖 お手本（じどう）</button>
      <button class="btn btn-ghost" id="bnRedo" type="button">↺ このお客さんをやり直す</button>
    </div>
    <div class="bn-res" id="bnRes"></div>

    <h2 class="bn-h">② 美容師になるまでの道のり</h2>
    <div class="bn-chips" id="bnCourse"><span class="bn-lab">学び方</span></div>
    <div class="bn-chips"><span class="bn-lab">入学</span>
      <select class="bn-sel" id="bnAge" aria-label="養成施設に入学する年度のはじめの年齢">
        <option value="18">高校を卒業してすぐ（18歳）</option>
        <option value="15">中学を卒業してすぐ（15歳）</option>
        <option value="22">22歳で入学</option>
        <option value="30">30歳で入学</option>
        <option value="40">40歳で入学</option>
      </select>
    </div>
    <div class="bn-road" id="bnRoad"></div>
    <p class="bn-note" id="bnRoadNote"></p>
    <canvas id="bnExam" aria-label="美容師国家試験の合格率の棒グラフ。受ける人が多い回は9割近く、少ない回は6割前後"></canvas>
    <p class="bn-hint">※ グラフは、理容師美容師試験研修センターが公表している数字です。年に2回の試験のうち、受ける人が約2万人の回（こい色）と、5千人より少ない回（うすい色）があります。</p>

    <h2 class="bn-h">③ お給料とはたらき方（国の統計）</h2>
    <div class="bn-chips" id="bnWg"><span class="bn-lab">見る</span></div>
    <div class="bn-sum">
      <div><span>月の給料（6月分）</span><b id="wM"></b><small>税金などを引く前・残業代をふくむ</small></div>
      <div><span>1年のボーナスなど</span><b id="wB"></b><small>前の年1年間の分</small></div>
      <div><span>1年分（計算）</span><b id="wY"></b><small>月の給料×12＋ボーナスなど</small></div>
      <div><span>平均の年齢</span><b id="wA"></b><small id="wAS"></small></div>
      <div><span>1か月にはたらく時間</span><b id="wH"></b><small id="wHS"></small></div>
      <div><span>調べた人数</span><b id="wN"></b><small>10人以上の会社などにやとわれている人</small></div>
    </div>
    <p class="bn-note" id="bnWgNote"></p>

    <h2 class="bn-h">④ 髪の科学：髪の中をのぞく</h2>
    <div class="bn-chips" id="bnSciMode"><span class="bn-lab">見る</span>
      <button type="button" data-m="color" class="on">🎨 カラーのしくみ</button>
      <button type="button" data-m="perm">🌀 パーマのしくみ</button>
    </div>
    <canvas id="bnSci" aria-label="髪の毛の中を大きくした図。スライダーを動かすと、カラーやパーマで髪の中がどう変わるかが見られます"></canvas>
    <div class="bn-sl"><label for="sciT"><span>▶ すすめる</span><b id="sciTT"></b></label><input type="range" id="sciT" min="0" max="100" step="1" value="0"></div>
    <p class="bn-note" id="sciCap" aria-live="polite"></p>
    <div class="bn-sl"><label for="grM"><span>📏 髪を切ってからの月数</span><b id="grMT"></b></label><input type="range" id="grM" min="1" max="36" step="1" value="1"></div>
    <p class="bn-note" id="grNote"></p>
    <p class="bn-hint">※ 図は、しくみをわかりやすくした絵です。本物の大きさや数ではありません。しくみの説明と、髪がのびる速さは、下の参考資料のものです。</p>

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
  const D = __CONST__, K = D.K, W = D.W, WN = D.WN, EX = D.EX, SRC = D.SRC;
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const sm = (t, a, b) => { const x = clamp((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
  const TAU = Math.PI * 2, N = K.N, NS = K.NS;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  let RM = !!(MQ && MQ.matches); if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { RM = e.matches; });
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  let sd = 20261217; const rnd = () => { sd = (sd * 1664525 + 1013904223) >>> 0; return sd / 4294967296; };
  const hex = h => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
  const mix = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
  const css = c => 'rgb(' + (c[0] | 0) + ',' + (c[1] | 0) + ',' + (c[2] | 0) + ')';
  const man = sen => { const v = Math.round(sen * 1000), m = Math.floor(v / 10000), r = v - m * 10000; return m + '万' + (r ? r.toLocaleString('ja-JP') + '円' : '円'); };
  function fit(c) { const r = c.getBoundingClientRect(), d = Math.min(2, window.devicePixelRatio || 1), w = Math.max(10, Math.round(r.width)), h = Math.max(10, Math.round(r.height));
    if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); } const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); return [w, h, g]; }

  // ---------- 計算（統計の数字から） ----------
  const annual = k => +(W[k][4] * 12 + W[k][6]).toFixed(1);                 // 千円
  const years = c => c === 'tsushin' ? SRC.Y_TSUSHIN : c === 'night' ? SRC.Y_NIGHT : SRC.Y_DAY;
  const finishAge = (c, start) => (+start) + years(c);
  const grow = m => [+(SRC.GROW_M0 * m / 10).toFixed(1), +(SRC.GROW_M1 * m / 10).toFixed(1)];   // cm
  const perShop = () => SRC.N_BIYOSHI / SRC.N_SHOP;
  const exam = n => EX.find(e => e[0] === n) || null;

  // ---------- ① 美容師の1日 ----------
  const cv = $('bnMain'), PH = ['ask', 'cut', 'color', 'blow', 'done'], PHN = { ask: '① 注文を聞く', cut: '② カット', color: '③ カラー', blow: '④ ブロー', done: '⑤ しあがり' };
  const st = { day: 0, ph: 'ask', plan: { len: null, col: null }, S: [], bits: [], drops: [], wind: [], spark: [], over: 0, hot: 0, res: [], t: 0, ptr: null, dev: -1, dye: null, base: [40, 30, 22], banner: null, fin: 0 };
  let G = { w: 400, h: 500, ppc: 8, cx: 200, top: 30, hw: 90 };
  const yOf = cm => G.top + cm * G.ppc, cmOf = y => (y - G.top) / G.ppc;
  const sx = (s, cm) => { const k = cm >= K.DOME ? 1 : Math.sqrt(1 - Math.pow(1 - cm / K.DOME, 2)), below = Math.max(0, cm - K.DOME); return G.cx + s.u * G.hw * (0.06 + 0.94 * k) * (1 + 0.1 * Math.sin(Math.min(below, 24) / 24 * Math.PI)) + s.sw * G.ppc * below / 30 + s.cl * below * G.ppc * 0.012; };
  const ord = () => K.ORD[st.day];
  function newCustomer() {
    const o = ord(); st.S.length = 0; st.bits.length = 0; st.drops.length = 0; st.wind.length = 0; st.spark.length = 0; st.over = 0; st.hot = 0; st.dev = -1; st.dye = null; st.fin = 0; st.banner = null;
    st.base = hex(o.base); st.plan = { len: null, col: null }; st.ph = 'ask';
    const ph0 = rnd() * TAU;
    for (let i = 0; i < N; i++) { const u = -1 + 2 * (i + 0.5) / N; st.S.push({ u, L: K.L0 + (rnd() - 0.5) * 2 * K.LJ + Math.sin(u * 5 + ph0) * 0.9, coat: new Uint8Array(NS), c: new Float32Array(NS), wet: 0, sw: 0, sv: 0, cl: 0, k: rnd(), sh: (rnd() - 0.5) * 18 - Math.pow(Math.abs(u), 3) * 16 }); }
  }
  const meanL = () => st.S.reduce((a, s) => a + s.L, 0) / N;
  const cutDev = () => { const T = K.LINES[ord().len]; return st.S.reduce((a, s) => a + Math.abs(s.L - T), 0) / N; };
  const cutScore = () => clamp(100 - K.KC * cutDev(), 0, 100);
  const coatFrac = () => { let n = 0; for (const s of st.S) for (let j = 0; j < NS; j++) n += s.coat[j]; return n / (N * NS); };
  const colScore = () => coatFrac() * 100 * (st.plan.col === ord().col ? 1 : K.WRONG);
  const dryFrac = () => 1 - st.S.reduce((a, s) => a + s.wet, 0) / N;
  const blowScore = () => clamp(dryFrac() * 100 - K.KH * st.over, 0, 100);
  const total = () => K.WT[0] * cutScore() + K.WT[1] * colScore() + K.WT[2] * blowScore();
  const stars = p => p >= K.STAR[0] ? 5 : p >= K.STAR[1] ? 4 : p >= K.STAR[2] ? 3 : p >= K.STAR[3] ? 2 : 1;

  function cutStrand(s, cm) { if (cm < K.LMIN || cm >= s.L - 0.15) return false; const len = s.L - cm, x = sx(s, cm);
    if (st.bits.length < 220) st.bits.push({ x, y: yOf(cm), len: Math.min(len, 5) * G.ppc, vx: (rnd() - 0.5) * 40, vy: 20 + rnd() * 30, a: (rnd() - 0.5) * 0.5, va: (rnd() - 0.5) * 5, life: 1, col: css(mix(st.base, [0, 0, 0], 0.1)) });
    s.L = cm; return true; }
  function cutSeg(x0, y0, x1, y1) { if (Math.abs(x1 - x0) < 0.5) return 0; let n = 0;
    for (const s of st.S) { const xa = sx(s, clamp(cmOf((y0 + y1) / 2), 0, s.L)), t = (xa - x0) / (x1 - x0); if (t < 0 || t > 1) continue; if (cutStrand(s, cmOf(y0 + t * (y1 - y0)))) n++; } return n; }
  function paintAt(x, y) { const r = K.BRUSH * G.w, r2 = r * r; let n = 0;
    for (const s of st.S) { if (Math.abs(sx(s, s.L) - x) > r * 2.2 && Math.abs(sx(s, K.DOME) - x) > r * 2.2) continue;
      for (let j = 0; j < NS; j++) { if (s.coat[j]) continue; const cm = s.L * (j + 0.5) / NS, dx = sx(s, cm) - x, dy = yOf(cm) - y; if (dx * dx + dy * dy <= r2) { s.coat[j] = 1; n++; } } } return n; }
  function develop() { st.dev = 0; st.dye = hex(K.COLS[st.plan.col][1]); }
  function finishDev() { for (const s of st.S) { for (let j = 0; j < NS; j++) s.c[j] = s.coat[j]; s.wet = 1; s.cl = (s.k - 0.5) * 2; } st.dev = -1; st.ph = 'blow'; ui(); }

  // 入力
  function pos(e) { const r = cv.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; }
  cv.addEventListener('pointerdown', e => { if (st.ph === 'ask' || st.ph === 'done' || st.dev >= 0) return; e.preventDefault(); try { cv.setPointerCapture(e.pointerId); } catch (_) {} const p = pos(e); st.ptr = { x: p.x, y: p.y, down: true, px: p.x, py: p.y }; if (st.ph === 'color') paintAt(p.x, p.y); kick(); });
  cv.addEventListener('pointermove', e => { const p = pos(e); if (!st.ptr) { st.ptr = { x: p.x, y: p.y, down: false, px: p.x, py: p.y }; kick(); return; }
    const o = st.ptr; if (o.down && st.dev < 0) { if (st.ph === 'cut') cutSeg(o.x, o.y, p.x, p.y); else if (st.ph === 'color') { const d = Math.hypot(p.x - o.x, p.y - o.y), n = Math.max(1, Math.ceil(d / (K.BRUSH * G.w * 0.5))); for (let i = 1; i <= n; i++) paintAt(lerp(o.x, p.x, i / n), lerp(o.y, p.y, i / n)); } }
    o.x = p.x; o.y = p.y; kick(); });
  const up = () => { if (st.ptr) st.ptr.down = false; ui(); };
  cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up); cv.addEventListener('pointerleave', () => { if (st.ptr && !st.ptr.down) st.ptr = null; });
  cv.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); auto(); } });

  // 進行
  function update(dt) {
    st.t += dt; const p = st.ptr, blowing = st.ph === 'blow' && p && p.down, R = K.DRYR * G.w;
    if (blowing) { const mv = Math.hypot(p.x - p.px, p.y - p.py); if (mv < 60 * dt) st.hot += dt; else st.hot = Math.max(0, st.hot - dt * 2.5);
      if (st.hot >= K.HOT) { st.hot = 0; st.over++; st.banner = { s: 'あつい！ ドライヤーを動かそう', a: 1.6 }; }
      if (!RM && st.wind.length < 60) for (let i = 0; i < 2; i++) st.wind.push({ x: p.x + (rnd() - 0.5) * 16, y: p.y + (rnd() - 0.5) * 16, vx: (G.cx - p.x) * 1.6 + (rnd() - 0.5) * 60, vy: 30 + rnd() * 80, life: 0.5 + rnd() * 0.3 });
    } else st.hot = Math.max(0, st.hot - dt * 2);
    if (p) { p.px = p.x; p.py = p.y; }
    for (const s of st.S) { const x = sx(s, s.L); let f = Math.sin(st.t * 1.3 + s.k * 9) * 0.5;
      if (blowing) { const dx = x - p.x, near = 1 - Math.abs(dx) / R; if (near > 0 && p.y > G.top - 30) { s.wet = Math.max(0, s.wet - K.DRY * near * dt); f += (dx >= 0 ? 1 : -1) * near * 26 + Math.sin(st.t * 22 + s.k * 30) * near * 14; } }
      s.sv += (f - s.sw * 9 - s.sv * 3.2) * dt * 3; s.sw += s.sv * dt; if (s.wet < 0.02) s.cl *= 0.9;
      if (s.wet > 0.4 && st.ph === 'blow' && !RM && rnd() < dt * 0.5 * s.wet && st.drops.length < 50) st.drops.push({ x, y: yOf(s.L), vy: 30, life: 1 }); }
    for (const b of st.bits) { b.vy += 520 * dt; b.x += b.vx * dt; b.y += b.vy * dt; b.a += b.va * dt; if (b.y > G.h * 0.972) { b.y = G.h * 0.972; b.vy = 0; b.vx *= 0.6; b.va = 0; b.a = Math.PI / 2 + (b.a % 0.3); b.life -= dt * 0.7; } }
    st.bits = st.bits.filter(b => b.life > 0);
    for (const d of st.drops) { d.vy += 500 * dt; d.y += d.vy * dt; if (d.y > G.h) d.life = 0; } st.drops = st.drops.filter(d => d.life > 0);
    for (const w of st.wind) { w.x += w.vx * dt; w.y += w.vy * dt; w.life -= dt; } st.wind = st.wind.filter(w => w.life > 0);
    for (const q of st.spark) { q.life -= dt; q.y -= 14 * dt; } st.spark = st.spark.filter(q => q.life > 0);
    if (st.dev >= 0) { st.dev += dt / K.DEVT; for (const s of st.S) for (let j = 0; j < NS; j++) if (s.coat[j]) s.c[j] = Math.min(1, st.dev); if (!RM && st.drops.length < 70) for (let i = 0; i < 3; i++) st.drops.push({ x: G.cx + (rnd() - 0.5) * G.hw * 2.2, y: G.top + rnd() * 40, vy: 120 + rnd() * 120, life: 1 }); if (st.dev >= 1) finishDev(); }
    if (st.ph === 'done') { st.fin += dt; if (!RM && st.spark.length < 26 && rnd() < dt * 9) st.spark.push({ x: G.cx + (rnd() - 0.5) * G.hw * 2.6, y: G.top + rnd() * G.ppc * 36, life: 0.9, s: 4 + rnd() * 7 }); }
    if (st.banner) { st.banner.a -= dt; if (st.banner.a <= 0) st.banner = null; }
  }
  const busy = () => st.bits.length || st.drops.length || st.wind.length || st.spark.length || st.dev >= 0 || st.banner || (st.ptr && st.ptr.down) || st.S.some(s => Math.abs(s.sv) > 0.4 || Math.abs(s.sw) > 0.6) || (st.ph === 'done' && st.fin < 3);

  // 絵
  function rr(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  function segCol(s, j) { let c = mix(st.base, [st.base[0] + s.sh, st.base[1] + s.sh, st.base[2] + s.sh], 1);
    if (st.dye && s.c[j] > 0) c = mix(c, st.dye, 0.86 * s.c[j]); if (s.coat[j] && (st.ph === 'color' || st.dev >= 0)) { const cr = mix(hex(K.COLS[st.plan.col][1]), [255, 255, 255], 0.5); c = mix(c, cr, st.dev >= 0 ? 0.8 * (1 - st.dev) : 0.8); }
    if (s.wet > 0) c = mix(c, [0, 0, 0], 0.28 * s.wet); return css(c); }
  function draw() {
    const [w, h, g] = fit(cv); G.w = w; G.h = h; G.ppc = h * 0.88 / K.SPAN; G.top = h * 0.07; G.cx = w / 2; G.hw = Math.min(w * 0.33, 11 * G.ppc);
    const ppc = G.ppc, cx = G.cx;
    // かべ・かがみ・ゆか
    let gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#f7ebe6'); gr.addColorStop(1, '#efd9d4'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = '#fff8f4'; rr(g, w * 0.06, h * 0.025, w * 0.88, h * 0.8, 18); g.fill(); gr = g.createLinearGradient(0, 0, w, h * 0.8); gr.addColorStop(0, '#e6f1f5'); gr.addColorStop(0.5, '#f4fafc'); gr.addColorStop(1, '#dcebf1'); g.fillStyle = gr; rr(g, w * 0.085, h * 0.045, w * 0.83, h * 0.76, 12); g.fill();
    g.strokeStyle = 'rgba(255,255,255,.75)'; g.lineWidth = 10; g.beginPath(); g.moveTo(w * 0.16, h * 0.5); g.lineTo(w * 0.36, h * 0.07); g.stroke(); g.lineWidth = 4; g.beginPath(); g.moveTo(w * 0.22, h * 0.55); g.lineTo(w * 0.43, h * 0.07); g.stroke();
    for (let i = 0; i < 7; i++) { const bx = w * (0.13 + i * 0.123), on = 0.75 + 0.25 * Math.sin(st.t * 2 + i); g.fillStyle = 'rgba(255,214,120,' + (RM ? 0.9 : on) + ')'; g.beginPath(); g.arc(bx, h * 0.035, 5, 0, TAU); g.fill(); }
    g.fillStyle = '#d9bcae'; g.fillRect(0, h * 0.83, w, h * 0.17); g.fillStyle = '#c9a797'; g.fillRect(0, h * 0.83, w, 4);
    g.fillStyle = 'rgba(120,70,60,.18)'; g.beginPath(); g.ellipse(cx, h * 0.975, G.hw * 1.7, 9, 0, 0, TAU); g.fill();
    // いす・ケープ・首・頭
    g.fillStyle = '#5b4a55'; rr(g, cx - G.hw * 1.55, yOf(30), G.hw * 3.1, h, 26); g.fill();
    const sy = yOf(28.5); g.fillStyle = '#e9e2f7'; g.beginPath(); g.moveTo(cx - G.hw * 0.5, sy - 4 * ppc); g.quadraticCurveTo(cx - G.hw * 1.5, sy - ppc, cx - G.hw * 1.95, yOf(40)); g.lineTo(cx - G.hw * 2.25, h); g.lineTo(cx + G.hw * 2.25, h); g.lineTo(cx + G.hw * 1.95, yOf(40)); g.quadraticCurveTo(cx + G.hw * 1.5, sy - ppc, cx + G.hw * 0.5, sy - 4 * ppc); g.closePath(); g.fill();
    g.strokeStyle = 'rgba(140,120,190,.28)'; g.lineWidth = 2; for (let i = -2; i <= 2; i++) { g.beginPath(); g.moveTo(cx + i * G.hw * 0.42, sy - ppc * 2); g.quadraticCurveTo(cx + i * G.hw * 0.7, yOf(40), cx + i * G.hw * 0.9, h); g.stroke(); }
    g.fillStyle = '#f0c9ad'; g.fillRect(cx - G.hw * 0.34, yOf(20), G.hw * 0.68, 6 * ppc); g.beginPath(); g.ellipse(cx, yOf(11.5), G.hw * 0.86, 11.2 * ppc, 0, 0, TAU); g.fill();
    g.beginPath(); g.ellipse(cx - G.hw * 0.9, yOf(13.5), G.hw * 0.12, 2.2 * ppc, 0, 0, TAU); g.ellipse(cx + G.hw * 0.9, yOf(13.5), G.hw * 0.12, 2.2 * ppc, 0, 0, TAU); g.fill();
    // 髪
    const lw = G.hw * 2 / N * 2.05; g.lineCap = 'round'; g.lineJoin = 'round'; g.lineWidth = lw;
    for (let pass = 0; pass < 2; pass++) for (let i = pass; i < N; i += 2) { const s = st.S[i]; let j = 0;
      while (j < NS) { const col = segCol(s, j); let e = j + 1; while (e < NS && segCol(s, e) === col) e++; g.strokeStyle = col; g.beginPath(); const a0 = s.L * j / NS, a1 = s.L * e / NS, n = Math.max(2, Math.ceil((a1 - a0) / 1.2));
        for (let q = 0; q <= n; q++) { const cm = lerp(a0, a1, q / n), x = sx(s, cm), y = yOf(cm); q ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); j = e; } }
    // つや
    g.lineWidth = lw * 0.55; for (const s of st.S) { const gl = (1 - s.wet * 0.7) * (0.05 + 0.2 * Math.pow(Math.max(0, Math.cos((s.u - 0.25) * 1.9)), 2)); if (gl < 0.02 || s.L < 15) continue; g.strokeStyle = 'rgba(255,255,255,' + gl.toFixed(3) + ')'; const c0 = 9.5 + 5 * Math.pow(s.u - 0.25, 2) + s.k * 1.2, c1 = Math.min(s.L - 1, c0 + 2.2 + s.k * 2.4); g.beginPath(); g.moveTo(sx(s, c0), yOf(c0)); g.lineTo(sx(s, c1), yOf(c1)); g.stroke(); }
    g.strokeStyle = 'rgba(255,255,255,.16)'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(cx, G.top + 2); g.lineTo(cx, yOf(5)); g.stroke();
    // めやすの線
    g.font = '700 11px ' + FONT; g.textBaseline = 'middle';
    for (const k in K.LINES) { const y = yOf(K.LINES[k]), on = st.plan.len === k && st.ph !== 'done'; g.strokeStyle = on ? '#ff6f9c' : 'rgba(110,90,100,.3)'; g.lineWidth = on ? 2.5 : 1; g.setLineDash(on ? [7, 5] : [3, 5]); g.beginPath(); g.moveTo(w * 0.1, y); g.lineTo(w * 0.9, y); g.stroke(); g.setLineDash([]);
      const tx = K.LNAME[k] + (on ? ' ← ここまで' : ''); g.textAlign = 'right'; const tw = g.measureText(tx).width + 10; g.fillStyle = on ? '#d9537f' : 'rgba(255,255,255,.85)'; rr(g, w * 0.9 - tw, y - 9, tw, 18, 9); g.fill(); g.fillStyle = on ? '#fff' : '#6b5560'; g.fillText(tx, w * 0.9 - 5, y + 0.5); }
    // 切れた髪・しずく・風・きらきら
    for (const b of st.bits) { g.save(); g.translate(b.x, b.y); g.rotate(b.a); g.globalAlpha = clamp(b.life, 0, 1); g.strokeStyle = b.col; g.lineWidth = lw * 0.8; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, b.len); g.stroke(); g.restore(); }
    g.globalAlpha = 1; g.fillStyle = 'rgba(90,170,230,.8)'; for (const d of st.drops) { g.beginPath(); g.ellipse(d.x, d.y, 2.2, 3.6, 0, 0, TAU); g.fill(); }
    g.strokeStyle = 'rgba(255,255,255,.75)'; g.lineWidth = 2; for (const q of st.wind) { g.globalAlpha = clamp(q.life * 2, 0, 1); g.beginPath(); g.moveTo(q.x, q.y); g.lineTo(q.x - q.vx * 0.05, q.y - q.vy * 0.05); g.stroke(); } g.globalAlpha = 1;
    for (const q of st.spark) { g.globalAlpha = clamp(q.life * 1.6, 0, 1); g.fillStyle = '#fff4b8'; g.beginPath(); for (let i = 0; i < 8; i++) { const r = i % 2 ? q.s * 0.35 : q.s, a = i * TAU / 8; g.lineTo(q.x + Math.cos(a) * r, q.y + Math.sin(a) * r); } g.closePath(); g.fill(); } g.globalAlpha = 1;
    // 道具
    const p = st.ptr; if (p && st.dev < 0 && (st.ph === 'cut' || st.ph === 'color' || st.ph === 'blow')) { g.save(); g.translate(p.x, p.y);
      if (st.ph === 'cut') { const op = p.down ? 0.12 + 0.12 * Math.sin(st.t * 30) : 0.32; g.rotate(-0.15); for (const sgn of [1, -1]) { g.save(); g.rotate(sgn * op); g.fillStyle = '#c9d2dc'; g.beginPath(); g.moveTo(0, -3); g.lineTo(-44, -1); g.lineTo(0, 3); g.closePath(); g.fill(); g.strokeStyle = '#d9537f'; g.lineWidth = 4; g.beginPath(); g.ellipse(20, sgn * 7, 9, 6, 0, 0, TAU); g.stroke(); g.restore(); } g.fillStyle = '#6b7684'; g.beginPath(); g.arc(0, 0, 2.5, 0, TAU); g.fill(); }
      else if (st.ph === 'color') { g.rotate(0.5); g.fillStyle = '#7a6a5a'; rr(g, -4, 6, 8, 46, 4); g.fill(); g.fillStyle = K.COLS[st.plan.col][1]; rr(g, -11, -14, 22, 22, 5); g.fill(); g.fillStyle = 'rgba(255,255,255,.4)'; rr(g, -8, -12, 6, 16, 3); g.fill(); }
      else { const dir = p.x < cx ? 1 : -1; g.scale(dir, 1); g.fillStyle = '#d9537f'; rr(g, -52, -16, 44, 32, 14); g.fill(); g.fillStyle = '#a2365a'; rr(g, -12, -11, 14, 22, 4); g.fill(); g.fillStyle = '#b84a72'; rr(g, -44, 12, 14, 34, 6); g.fill(); if (p.down) { g.fillStyle = 'rgba(255,120,80,' + (0.25 + 0.6 * st.hot / K.HOT) + ')'; g.beginPath(); g.arc(-30, 0, 7, 0, TAU); g.fill(); } }
      g.restore(); if (st.ph === 'color') { g.strokeStyle = 'rgba(217,83,127,.5)'; g.lineWidth = 1.5; g.setLineDash([4, 4]); g.beginPath(); g.arc(p.x, p.y, K.BRUSH * w, 0, TAU); g.stroke(); g.setLineDash([]); } }
    if (st.banner) { g.globalAlpha = clamp(st.banner.a * 2, 0, 1); g.font = '800 15px ' + FONT; g.textAlign = 'center'; const tw = g.measureText(st.banner.s).width + 26; g.fillStyle = 'rgba(190,40,40,.92)'; rr(g, cx - tw / 2, h * 0.87, tw, 34, 17); g.fill(); g.fillStyle = '#fff'; g.fillText(st.banner.s, cx, h * 0.87 + 17.5); g.globalAlpha = 1; }
    if (st.dev >= 0) { g.font = '800 15px ' + FONT; g.textAlign = 'center'; const s = '🚿 時間をおいて、流しています…', tw = g.measureText(s).width + 26; g.fillStyle = 'rgba(40,110,170,.9)'; rr(g, cx - tw / 2, h * 0.87, tw, 34, 17); g.fill(); g.fillStyle = '#fff'; g.fillText(s, cx, h * 0.87 + 17.5); }
  }
  let raf = 0, last = 0;
  function loop(ts) { raf = 0; const dt = Math.min(0.05, last ? (ts - last) / 1000 : 0.016); last = ts; update(dt); draw(); stat(); if (busy()) kick(); else last = 0; }
  function kick() { if (!raf) raf = requestAnimationFrame(loop); }

  // 表示
  const chip = (par, label, on, fn, sw) => { const b = document.createElement('button'); b.type = 'button'; if (sw) { const i = document.createElement('i'); i.style.background = sw; b.appendChild(i); } b.appendChild(document.createTextNode(label)); if (on) b.className = 'on'; b.setAttribute('aria-pressed', on ? 'true' : 'false'); b.addEventListener('click', fn); par.appendChild(b); };
  const clearChips = par => { while (par.children.length > 1) par.removeChild(par.lastChild); };
  function stat() {
    const o = ord(); let s = '';
    if (st.ph === 'ask') s = 'お客さんの話を読んで、上の「長さ」と「色」をえらびましょう。';
    else if (st.ph === 'cut') s = '✂️ 今の長さ（平均）：頭のてっぺんから ' + meanL().toFixed(1) + 'cm ／ えらんだ線：' + K.LNAME[st.plan.len] + '（' + K.LINES[st.plan.len] + 'cm）';
    else if (st.ph === 'color') s = '🎨 色をぬれた割合：' + (coatFrac() * 100).toFixed(0) + '%（' + K.COLS[st.plan.col][0] + '）';
    else if (st.ph === 'blow') s = '💨 かわいた割合：' + (dryFrac() * 100).toFixed(0) + '% ／ 当てすぎ：' + st.over + '回';
    else s = '🪞 しあがり！ ' + o.who + 'のまんぞく度：' + total().toFixed(0) + '点（設定のめやす）';
    if ($('bnStat').textContent !== s) $('bnStat').textContent = s;
  }
  function ui() {
    const o = ord(), ix = PH.indexOf(st.ph), sp = $('bnSteps'); sp.textContent = '';
    PH.forEach((p, i) => { const e = document.createElement('span'); e.textContent = PHN[p]; e.className = i === ix ? 'on' : i < ix ? 'ok' : ''; sp.appendChild(e); });
    const say = $('bnSay'); say.textContent = ''; const sm0 = document.createElement('small'); sm0.textContent = '💬 ' + o.t + 'のお客さん（' + o.who + '／3人）'; say.appendChild(sm0); say.appendChild(document.createTextNode('「' + o.say + '」'));
    $('bnHud').innerHTML = ''; const hb = document.createElement('b'); hb.textContent = PHN[st.ph]; $('bnHud').appendChild(hb); $('bnHud').appendChild(document.createTextNode(o.t + '・' + o.who));
    const ask = st.ph === 'ask'; $('bnAsk').style.display = ask ? '' : 'none';
    if (ask) { const a = $('bnLen'), b = $('bnCol'); clearChips(a); clearChips(b);
      for (const k in K.LINES) chip(a, K.LNAME[k], st.plan.len === k, () => { st.plan.len = k; ui(); draw(); });
      for (const k in K.COLS) chip(b, K.COLS[k][0], st.plan.col === k, () => { st.plan.col = k; ui(); draw(); }, K.COLS[k][1]); }
    const nx = $('bnNext'); nx.disabled = false;
    if (ask) { nx.textContent = 'この注文ではじめる →'; nx.disabled = !(st.plan.len && st.plan.col); }
    else if (st.ph === 'cut') nx.textContent = '✂️ カットおわり → カラーへ';
    else if (st.ph === 'color') { nx.textContent = '🚿 時間をおいて、流す → ブローへ'; nx.disabled = st.dev >= 0; }
    else if (st.ph === 'blow') nx.textContent = '🪞 しあげ おわり';
    else nx.textContent = st.day < K.ORD.length - 1 ? '次のお客さんへ →' : '☀️ もう1日やる';
    $('bnAuto').disabled = st.ph === 'done' || st.dev >= 0;
    $('bnHint').textContent = { ask: '👂 まず、お客さんの注文をよく読みます。聞きまちがえると、まんぞく度が下がります。',
      cut: '👆 絵の上を、指やマウスで「横に」なぞると、そこで髪が切れます（絵の上では、ページは動きません）。ピンクの点線まで切りましょう。切りすぎると、もどせません。',
      color: '👆 髪の上をなぞって、色のクリームをぬります。根もとから毛先まで、ぬりのこしがないように。',
      blow: '👆 おしたまま動かすと、ドライヤーの風が出ます。同じ所に当てつづけると「あつい！」となります。',
      done: '🎉 おつかれさまでした。下に、お客さんの感想が出ています。' }[st.ph];
    stat(); results();
  }
  function comment(r) { const c = []; const o = K.ORD[r.day];
    if (r.plan.len !== o.len) c.push('長さが、おねがいした「' + K.LNAME[o.len] + '」とちがいました。'); else if (r.cut >= 85) c.push('長さが、ぴったりです。'); else if (r.meanL < K.LINES[o.len] - 1) c.push('ちょっと、みじかくなりました。'); else if (r.meanL > K.LINES[o.len] + 1) c.push('もう少し、切ってほしかったです。'); else c.push('毛先が、少しガタガタです。');
    if (r.plan.col !== o.col) c.push('色が、おねがいした「' + K.COLS[o.col][0] + '」とちがいました。'); else if (r.col >= 90) c.push('色も、きれいです。'); else c.push('色が、ぬれていない所があります。');
    if (r.over > 0) c.push('ドライヤーが、少しあつかったです。'); else if (r.blow >= 90) c.push('よくかわいて、さらさらです。'); else c.push('まだ、少しぬれています。');
    return c.join(''); }
  function results() { const box = $('bnRes'); box.textContent = '';
    for (const r of st.res) { const d = document.createElement('div'); d.className = 'bn-card'; const b = document.createElement('b'); b.className = 'st'; b.textContent = '★'.repeat(r.stars) + '☆'.repeat(5 - r.stars);
      d.appendChild(document.createTextNode(K.ORD[r.day].t + '・' + K.ORD[r.day].who + '：まんぞく度 ' + r.total.toFixed(0) + '点 ')); d.appendChild(b); d.appendChild(document.createElement('br'));
      const s = document.createElement('small'); s.textContent = 'カット ' + r.cut.toFixed(0) + '点・カラー ' + r.col.toFixed(0) + '点・ブロー ' + r.blow.toFixed(0) + '点（設定のめやす）／「' + comment(r) + '」'; d.appendChild(s); box.appendChild(d); }
    if (st.res.length === K.ORD.length) { const av = st.res.reduce((a, r) => a + r.total, 0) / st.res.length, d = document.createElement('div'); d.className = 'bn-card'; d.style.background = '#fff8e1';
      d.textContent = '☀️ 1日おつかれさまでした！ 3人のまんぞく度の平均は ' + av.toFixed(0) + '点（設定のめやす）。本物の美容師さんは、このほかに、シャンプー・そうじ・道具の手入れ・練習もしています。'; box.appendChild(d); } }
  function next() {
    if (st.dev >= 0) return;
    if (st.ph === 'ask') { if (!(st.plan.len && st.plan.col)) return; st.ph = 'cut'; }
    else if (st.ph === 'cut') st.ph = 'color';
    else if (st.ph === 'color') { develop(); }
    else if (st.ph === 'blow') { st.ph = 'done'; st.fin = 0; const r = { day: st.day, plan: Object.assign({}, st.plan), cut: cutScore(), col: colScore(), blow: blowScore(), total: total(), meanL: meanL(), over: st.over }; r.stars = stars(r.total); st.res = st.res.filter(x => x.day !== st.day); st.res.push(r); }
    else { if (st.day < K.ORD.length - 1) st.day++; else { st.day = 0; st.res = []; } newCustomer(); }
    ui(); draw(); kick();
  }
  function auto() {
    if (st.ph === 'done' || st.dev >= 0) return; const o = ord();
    if (st.ph === 'ask') { st.plan.len = o.len; st.plan.col = o.col; }
    else if (st.ph === 'cut') { const T = K.LINES[st.plan.len]; for (const s of st.S) cutStrand(s, T); }
    else if (st.ph === 'color') { for (const s of st.S) s.coat.fill(1); }
    else if (st.ph === 'blow') { for (const s of st.S) { s.wet = 0; s.sv += (s.k - 0.5) * 30; } }
    ui(); draw(); kick();
  }
  $('bnNext').addEventListener('click', next); $('bnAuto').addEventListener('click', auto);
  $('bnRedo').addEventListener('click', () => { st.res = st.res.filter(x => x.day !== st.day); newCustomer(); ui(); draw(); });

  // ---------- ② 道のり ----------
  const rd = { c: 'day' }, CN = { day: '昼間課程', night: '夜間課程', tsushin: '通信課程' };
  function road() { const par = $('bnCourse'); clearChips(par); for (const k in CN) chip(par, CN[k] + '（' + years(k) + '年以上）', rd.c === k, () => { rd.c = k; road(); });
    const a0 = +$('bnAge').value, a1 = finishAge(rd.c, a0), box = $('bnRoad'); box.textContent = '';
    [['🏫', '養成施設に入学', a0 + '歳の年度'], ['📚', CN[rd.c] + 'で学ぶ', years(rd.c) + '年以上'], ['📝', '国家試験', '筆記＋実技'], ['🎓', '免許を申請', 'いちばん早くて' + a1 + '歳になる年度']].forEach(x => { const d = document.createElement('div'), e = document.createElement('em'), s = document.createElement('small'); e.textContent = x[0]; s.textContent = x[2]; d.appendChild(e); d.appendChild(document.createTextNode(x[1])); d.appendChild(s); box.appendChild(d); });
    $('bnRoadNote').textContent = a0 + '歳になる年度に入学して、' + CN[rd.c] + 'で' + years(rd.c) + '年学ぶと、卒業は、いちばん早くて ' + a1 + '歳になる年度です（年齢＋学ぶ年数で計算しためやす）。'
      + (a0 < 18 ? '厚生労働省のページでは、入学できる人は「高等学校卒業者（当分の間は中学校卒業者も可）」とされています。' : '') + '卒業したら国家試験を受け、合格して申請すると、免許がもらえます。'; }
  $('bnAge').addEventListener('change', road);
  function drawExam() { const c = $('bnExam'), [w, h, g] = fit(c), L = 34, R = 10, T = 22, B = 34, pw = w - L - R, ph = h - T - B, n = EX.length, bw = pw / n; g.clearRect(0, 0, w, h); g.font = '700 10.5px ' + FONT; g.textBaseline = 'middle';
    for (let i = 0; i <= 4; i++) { const y = T + ph * (1 - i / 4); g.strokeStyle = i ? '#f0e3e8' : '#c9b3bc'; g.lineWidth = 1; g.beginPath(); g.moveTo(L, y); g.lineTo(w - R, y); g.stroke(); g.fillStyle = '#7a6670'; g.textAlign = 'right'; g.fillText(i * 25 + '%', L - 4, y); }
    EX.forEach((e, i) => { const x = L + bw * i + bw * 0.14, bh = ph * e[4] / 100, big = e[2] >= 10000; g.fillStyle = big ? '#d9537f' : '#f3b3c6'; rr(g, x, T + ph - bh, bw * 0.72, bh, Math.min(5, bw * 0.2)); g.fill();
      g.fillStyle = '#4a2a38'; g.textAlign = 'center'; g.fillText(e[4].toFixed(bw < 34 ? 0 : 1), x + bw * 0.36, T + ph - bh - 8); g.fillStyle = '#7a6670'; g.fillText(e[0] + '', x + bw * 0.36, h - B + 10); });
    g.textAlign = 'center'; g.fillStyle = '#7a6670'; g.fillText('試験の回（第' + EX[0][0] + '回〜第' + EX[n - 1][0] + '回）／棒の上の数字は合格率（%）', L + pw / 2, h - 9); }

  // ---------- ③ お給料 ----------
  const wg = { k: 'all' };
  function wage() { const par = $('bnWg'); clearChips(par); for (const k of ['all', 'm', 'f']) chip(par, WN[k], wg.k === k, () => { wg.k = k; wage(); });
    const r = W[wg.k]; $('wM').textContent = man(r[4]); $('wB').textContent = man(r[6]); $('wY').textContent = '約' + man(annual(wg.k)); $('wA').textContent = r[0].toFixed(1) + '歳'; $('wAS').textContent = 'つとめた年数の平均 ' + r[1].toFixed(1) + '年';
    $('wH').textContent = (r[2] + r[3]) + '時間'; $('wHS').textContent = '決まった時間 ' + r[2] + '＋残業 ' + r[3]; $('wN').textContent = (r[7] * 10).toLocaleString('ja-JP') + '人';
    $('bnWgNote').textContent = '出どころ：厚生労働省「令和7年賃金構造基本統計調査」の「理容・美容師」（' + WN[wg.k] + '）。理容師と美容師がいっしょの数字で、10人以上がはたらく会社などにやとわれている人の平均です。'
      + 'はたらいている美容師は ' + SRC.N_BIYOSHI.toLocaleString('ja-JP') + '人、美容所は ' + SRC.N_SHOP.toLocaleString('ja-JP') + '施設（1施設あたり約' + perShop().toFixed(1) + '人）なので、小さなお店の人や、自分でお店を開いている人の多くは、この数字に入っていません。'; }

  // ---------- ④ 髪の科学 ----------
  const sc = { m: 'color' };
  const SP = []; for (let i = 0; i < 46; i++) SP.push([rnd(), rnd(), rnd(), rnd()]);
  const CAPS = { color: ['① はじめ：髪の中には、黒っぽい「メラニン色素」のつぶがあります。', '② アルカリ剤で髪がふくらみ、色のもと（酸化染料）が中に入っていきます。', '③ 過酸化水素が、メラニン色素を分解して、髪が明るくなります。', '④ 色のもとが酸化して、くっつき合って、色が出ます。できあがり！'],
    perm: ['① はじめ：ケラチンどうしが「シスチン結合」（黄色の線）でつながって、形がとまっています。', '② 1剤（還元剤）が、シスチン結合を切ります。髪がやわらかくなります。', '③ ロッドにまいて、カールの形にします。結合の相手が、ずれます。', '④ 2剤（酸化剤）が、ずれた位置のまま、結合をつなぎ直します。カールが残ります！'] };
  function drawSci() { const c = $('bnSci'), [w, h, g] = fit(c), t = +$('sciT').value / 100; g.clearRect(0, 0, w, h); g.lineCap = 'round';
    if (sc.m === 'color') { const sw = sm(t, 0.05, 0.3), bl = sm(t, 0.35, 0.72), dv = sm(t, 0.68, 1), cy = h * 0.54, th = h * 0.36 * (1 + 0.14 * sw), x0 = w * 0.05, x1 = w * 0.95, dye = [176, 96, 110];
      const body = mix(mix([58, 40, 30], [150, 112, 78], bl), dye, dv * 0.6); g.fillStyle = css(body); rr(g, x0, cy - th / 2, x1 - x0, th, 14); g.fill();
      g.strokeStyle = 'rgba(255,255,255,.3)'; g.lineWidth = 2; for (let x = x0 + 8; x < x1 - 10; x += 22) { for (const sy of [cy - th / 2, cy + th / 2]) { g.beginPath(); g.moveTo(x, sy); g.quadraticCurveTo(x + 11, sy + (sy < cy ? 9 : -9) * (1 + sw * 0.6), x + 22, sy); g.stroke(); } }
      SP.forEach((p, i) => { const x = lerp(x0 + 14, x1 - 14, p[0]), y = cy + (p[1] - 0.5) * th * 0.68; if (i < 26) { const a = 1 - bl * 0.88 * (0.7 + 0.3 * p[2]); g.fillStyle = 'rgba(22,14,10,' + a.toFixed(3) + ')'; g.beginPath(); g.ellipse(x, y, 4 + p[2] * 3, 2.6 + p[3] * 2, p[2] * 3, 0, TAU); g.fill(); }
        else { const e = sm(t, 0.1 + p[2] * 0.25, 0.4 + p[2] * 0.25), yy = lerp(h * 0.06 + p[3] * 10, y, e), r = lerp(2.4, 6.5, dv); g.fillStyle = css(mix([240, 190, 200], dye, 0.25 + 0.75 * dv)); g.globalAlpha = 0.95; g.beginPath(); g.arc(x, yy, r, 0, TAU); g.fill(); if (dv > 0.3) { g.beginPath(); g.arc(x + r * 1.2 * dv, yy + 2, r * 0.8, 0, TAU); g.fill(); } g.globalAlpha = 1; } });
      g.font = '700 11.5px ' + FONT; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillStyle = '#4a2a38'; g.fillText('● メラニン色素', w * 0.05, h * 0.93); g.fillStyle = '#b0606e'; g.fillText('● 色のもと（酸化染料）', w * 0.05 + 108, h * 0.93); }
    else { const cut = sm(t, 0.12, 0.3), bend = sm(t, 0.36, 0.62), join = sm(t, 0.72, 0.95), n = 9, x0 = w * 0.08, dx = (w * 0.84) / (n - 1), y1 = h * 0.36, y2 = h * 0.64, A = h * 0.13 * bend, wv = x => Math.sin((x - x0) / (w * 0.84) * TAU * 1.1) * A, sh = bend * dx;
      for (const [yb, off, col] of [[y1, 0, '#c58a4a'], [y2, sh, '#a8703a']]) { g.strokeStyle = col; g.lineWidth = 9; g.beginPath(); for (let x = x0 - 16; x <= w * 0.92 + 16; x += 6) { const y = yb + wv(x); x === x0 - 16 ? g.moveTo(x, y) : g.lineTo(x, y); } g.stroke();
        for (let i = off > 0 ? -1 : 0; i < n; i++) { const x = x0 + dx * i + off; if (x > w * 0.95 || x < x0 - 8) continue; g.fillStyle = '#f5d76e'; g.strokeStyle = '#8a6a10'; g.lineWidth = 1.5; g.beginPath(); g.arc(x, yb + wv(x), 7, 0, TAU); g.fill(); g.stroke(); g.fillStyle = '#5b4508'; g.font = '800 9px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('S', x, yb + wv(x) + 0.5); } }
      for (let i = 0; i < n; i++) { const xt = x0 + dx * i, yt = y1 + wv(xt) + 7, jb = join > 0 ? xt : xt + sh, yb = y2 + wv(jb) - 7, gap = join > 0 ? (1 - join) : cut; const mx = (xt + jb) / 2, my = (yt + yb) / 2, hf = 0.5 * (1 - gap * 0.75);
        g.strokeStyle = gap < 0.05 ? '#e2b100' : 'rgba(226,177,0,.75)'; g.lineWidth = 3.5; g.beginPath(); g.moveTo(xt, yt); g.lineTo(lerp(xt, mx, hf * 2), lerp(yt, my, hf * 2)); g.stroke(); g.beginPath(); g.moveTo(jb, yb); g.lineTo(lerp(jb, mx, hf * 2), lerp(yb, my, hf * 2)); g.stroke(); }
      g.font = '700 11.5px ' + FONT; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillStyle = '#8a6a10'; g.fillText('S ＝ 硫黄（いおう）。黄色の線 ＝ シスチン結合', w * 0.05, h * 0.93); }
    const i = t < 0.12 ? 0 : t < 0.36 ? 1 : t < 0.7 ? 2 : 3; $('sciCap').textContent = CAPS[sc.m][i]; $('sciTT').textContent = (i + 1) + '／4'; }
  $('sciT').addEventListener('input', drawSci);
  $('bnSciMode').querySelectorAll('button').forEach(b => b.addEventListener('click', () => { sc.m = b.dataset.m; $('bnSciMode').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); $('sciT').value = 0; drawSci(); }));
  function growUi() { const m = +$('grM').value, r = grow(m); $('grMT').textContent = m + 'か月'; $('grNote').textContent = '📏 ' + m + 'か月でのびる長さは、約' + r[0].toFixed(1) + '〜' + r[1].toFixed(1) + 'cm（1か月に約' + SRC.GROW_M0 + '〜' + SRC.GROW_M1 + 'mmで計算）。のび方は、人によってちがいます。'; }
  $('grM').addEventListener('input', growUi);

  // ---------- シェア ----------
  const shareText = () => { const n = st.res.length; return (n ? '美容師の1日を体験！ お客さん' + n + '人のまんぞく度は平均' + (st.res.reduce((a, r) => a + r.total, 0) / n).toFixed(0) + '点（ゲームの設定のめやす）' : '美容師の1日を体験できる') + '｜美容師になったらシミュレーター'; };
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  let rz = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { draw(); drawExam(); drawSci(); }, 120); });
  newCustomer(); ui(); draw(); road(); drawExam(); wage(); drawSci(); growUi();

  // ---------- テスト用 ----------
  window.__t = {
    K, SRC, W, EX, annual, finishAge, grow, perShop, exam,
    setPlan(len, col) { st.plan.len = len; st.plan.col = col; ui(); return this.s; },
    next() { next(); return this.s; }, auto() { auto(); return this.s; },
    cutAt(cm) { let n = 0; for (const s of st.S) if (cutStrand(s, cm)) n++; ui(); draw(); return n; },
    swipe(cm, x0, x1) { const y = yOf(cm), a = (x0 === undefined ? 0.02 : x0) * G.w, b = (x1 === undefined ? 0.98 : x1) * G.w; const n = cutSeg(a, y, b, y); ui(); draw(); return n; },
    paint(fx, fy) { const n = paintAt(fx * G.w, fy * G.h); ui(); draw(); return n; },
    paintAll() { for (const s of st.S) s.coat.fill(1); ui(); draw(); return coatFrac(); },
    dry(f) { for (const s of st.S) s.wet = Math.max(0, s.wet - (f === undefined ? 1 : f)); ui(); draw(); return dryFrac(); },
    hot(n) { st.over += (n || 1); return st.over; },
    frames(n, dt) { for (let i = 0; i < (n || 1); i++) update(dt || 1 / 60); draw(); ui(); return this.s; },
    runDay() { st.day = 0; st.res = []; newCustomer(); for (let d = 0; d < K.ORD.length; d++) { auto(); next(); auto(); next(); auto(); next(); this.frames(Math.ceil(K.DEVT * 60) + 5); auto(); next(); if (d < K.ORD.length - 1) next(); } ui(); return st.res.map(r => +r.total.toFixed(1)); },
    sci(m, v) { sc.m = m; $('sciT').value = v; drawSci(); return $('sciCap').textContent; },
    get s() { return { day: st.day, ph: st.ph, plan: Object.assign({}, st.plan), meanL: +meanL().toFixed(2), cutDev: +cutDev().toFixed(3), cut: +cutScore().toFixed(1), coat: +coatFrac().toFixed(3), col: +colScore().toFixed(1), dry: +dryFrac().toFixed(3), blow: +blowScore().toFixed(1), total: +total().toFixed(1), over: st.over, bits: st.bits.length, dev: st.dev, res: st.res.map(r => ({ day: r.day, total: +r.total.toFixed(1), stars: r.stars })), strands: st.S.length, running: !!raf, reducedMotion: RM, share: shareText(), stat: $('bnStat').textContent, say: $('bnSay').textContent, road: $('bnRoadNote').textContent, wage: $('wY').textContent, grow: $('grNote').textContent }; },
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
    js = JS.replace("__CONST__", json.dumps(dict(K=K, W=W, WN=WN, EX=EX, SRC=SRC), ensure_ascii=False))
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
    <p class="lead">{esc(LEAD)}</p>
    <div class="bn-req"><b>💌 リクエストから生まれました</b><blockquote>「{esc(REQ)}」<small>理由：「{esc(REQ_WHY)}」</small></blockquote></div>
    <p class="bn-lead2">{esc(NOTE)}</p>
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
    print(f"  1年分（男女の合計）: {annual('all')}千円 = {yen_man(annual('all'))} ／ 男性 {yen_man(annual('m'))} ／ 女性 {yen_man(annual('f'))}")
    print(f"  1施設あたり: {PER_SHOP:.3f}人 ／ 合格率 第{LAST_BIG[0]}回 {LAST_BIG[4]}%・第{LAST_SML[0]}回 {LAST_SML[4]}%")
