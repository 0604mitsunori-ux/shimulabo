# -*- coding: utf-8 -*-
"""食事のエネルギーは運動何分ぶん？シミュレーター（2026-12-09・リクエスト「この食事は何キロカロリーで消費できる？」）
   sims/shokuji-shouhi/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_shokuji_shouhi.py
   ① 食べ物をタップでトレーにのせる（合計kcal） ② 体重と運動をえらぶ ③ キャラクターが動いてエネルギーのゲージがへる
   ④ 運動どうしのレース。 既存の shomou-undou（運動→kcal）・gohan-cal（ごはんのkcal）とは逆向き（食べたもの→何分）。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "shokuji-shouhi"
NAME = "食事のエネルギーは運動何分ぶん？シミュレーター"
CAT = "からだ・健康"
TITLE = "この食事のエネルギーは運動何分ぶん？シミュレーター｜おにぎり・カレー・ケーキを歩く・走る・泳ぐでくらべる｜シミュラボ"
DESC = ("おにぎり・カレーライス・ハンバーガー・ケーキなどをトレーにのせると、合計のエネルギー（kcal）と、"
        "それを歩く・ジョギング・自転車・水泳・なわとびなどで使い切るのに何分かかるかを、アニメーションで見られるシミュレーター。"
        "食べ物は日本食品標準成分表（八訂）増補2023年、運動は国立健康・栄養研究所のメッツ表の値で計算します。")
OG_T = "この食事のエネルギーは\n運動何分ぶん？"
OG_D = "おにぎり1個は、歩いて何分ぶん？ 食べ物をトレーにのせて、走る・泳ぐ・なわとびなど12の動きでくらべられます。"
H1 = "この食事のエネルギーは<br>運動何分ぶん？シミュレーター"
LEAD = ("食べ物をタップしてトレーにのせると、エネルギー（kcal）の合計が出ます。体重と運動をえらんでスタートをおすと、"
        "キャラクターが歩いたり泳いだりして、エネルギーのゲージがへっていきます。運動どうしのレースもできます。")
NOTE = ("💌 このシミュレーターは、リクエスト「この食事は何キロカロリーで消費できる？」から作りました。"
        "食べ物のエネルギーは、体を動かす・考える・大きくなるための大事な燃料です。「食べたら運動で消さなければいけない」ということではありません。"
        "じっとしていても、ねていても、体はエネルギーを使っています。")

K105 = 1.05   # 厚生労働省の資料の式：強度（メッツ）×体重×時間（h）×1.05
W0 = 30       # はじめの体重 kg（このページで決めためやす）

# ---------- 食べ物：key, 絵文字, 名前, 1食分の書き方, 仲間, [(成分表の食品名, 食品番号, kcal/100g, g)] ----------
# kcal/100g は 文部科学省「日本食品標準成分表（八訂）増補2023年」（食品成分データベースで1件ずつ開いて確かめた値）。
# g（1食分の重さ）は、このページで決めためやす。
FOODS_SRC = [
    ("onigiri", "🍙", "おにぎり", "1こ 100g", "main", [("おにぎり", "01111", 170, 100)]),
    ("gohan", "🍚", "ごはん", "茶わん1ぱい 150g", "main", [("水稲めし 精白米 うるち米", "01088", 156, 150)]),
    ("pan", "🍞", "食パン", "6まい切り1まい 60g", "main", [("角形食パン 食パン", "01026", 248, 60)]),
    ("curry", "🍛", "カレーライス", "ごはん200g＋カレー180g", "main",
     [("水稲めし 精白米 うるち米", "01088", 156, 200), ("カレー類 ポークカレー", "18041", 116, 180)]),
    ("ramen", "🍜", "カップラーメン", "しょうゆ味・スープもぜんぶ 380g", "main",
     [("中華スタイル即席カップめん 油揚げ しょうゆ味 調理後全体", "01200", 90, 380)]),
    ("burger", "🍔", "ハンバーガー", "パン50g＋ハンバーグ60g", "main",
     [("ロールパン", "01034", 309, 50), ("合いびきハンバーグ", "18050", 197, 60)]),
    ("potato", "🍟", "フライドポテト", "100g", "okazu", [("じゃがいも フライドポテト（市販冷凍食品を揚げたもの）", "02020", 229, 100)]),
    ("karaage", "🍗", "からあげ", "1こ 30g", "okazu", [("若どり もも 皮つき から揚げ", "11289", 307, 30)]),
    ("gyoza", "🥟", "ぎょうざ", "1こ 25g", "okazu", [("ぎょうざ", "18002", 209, 25)]),
    ("tamago", "🥚", "ゆでたまご", "1こ 50g", "okazu", [("鶏卵 全卵 ゆで", "12005", 134, 50)]),
    ("natto", "🫘", "なっとう", "1パック 45g", "okazu", [("糸引き納豆", "04046", 184, 45)]),
    ("cake", "🍰", "ショートケーキ", "1こ 100g", "oyatsu", [("ショートケーキ いちご", "15170", 314, 100)]),
    ("ice", "🍨", "アイスクリーム", "1こ 100g", "oyatsu", [("アイスクリーム 普通脂肪", "13043", 178, 100)]),
    ("donut", "🍩", "ドーナツ", "1こ 50g", "oyatsu", [("イーストドーナッツ プレーン", "15077", 379, 50)]),
    ("choco", "🍫", "チョコレート", "板チョコ1まい 50g", "oyatsu", [("ミルクチョコレート", "15116", 550, 50)]),
    ("purin", "🍮", "プリン", "1こ 100g", "oyatsu", [("カスタードプリン", "15086", 116, 100)]),
    ("senbei", "🍘", "せんべい", "1まい 15g", "oyatsu", [("米菓 しょうゆせんべい", "15060", 368, 15)]),
    ("yogurt", "🥣", "ヨーグルト", "1こ 100g", "oyatsu", [("ヨーグルト 脱脂加糖", "13026", 65, 100)]),
    ("banana", "🍌", "バナナ", "1本 100g（皮なし）", "fruit", [("バナナ 生", "07107", 93, 100)]),
    ("ringo", "🍎", "りんご", "半分 125g（皮なし）", "fruit", [("りんご 皮なし 生", "07148", 53, 125)]),
    ("mikan", "🍊", "みかん", "1こ 80g（皮なし）", "fruit", [("うんしゅうみかん じょうのう 普通 生", "07027", 49, 80)]),
    ("juice", "🧃", "りんごジュース", "コップ1ぱい 200g", "drink", [("りんご 果実飲料 濃縮還元ジュース", "07150", 47, 200)]),
    ("cola", "🥤", "コーラ", "350g", "drink", [("炭酸飲料類 コーラ", "16053", 46, 350)]),
    ("milk", "🥛", "牛乳", "コップ1ぱい 200g", "drink", [("普通牛乳", "13003", 61, 200)]),
    ("mugicha", "🍵", "むぎ茶", "コップ1ぱい 200g", "drink", [("麦茶 浸出液", "16055", 1, 200)]),
]
CATS = [("all", "ぜんぶ"), ("main", "ごはん・めん・パン"), ("okazu", "おかず"), ("oyatsu", "おやつ"), ("fruit", "くだもの"), ("drink", "のみもの")]


def r0(x): return int(math.floor(x + 0.5))


FOODS = []
for k, e, n, u, cat, parts in FOODS_SRC:
    FOODS.append(dict(k=k, e=e, n=n, u=u, cat=cat, kcal=r0(sum(c * g / 100.0 for _, _, c, g in parts)), parts=parts))
FD = {f["k"]: f for f in FOODS}

# ---------- 運動：key, 絵文字, 名前, メッツ, コード, メッツ表での書き方 ----------
# 国立健康・栄養研究所「改訂版 身体活動のメッツ（METs）表」（2012年4月11日改訂。PDFを開いて確かめた値）
EX = [
    ("walk", "🚶", "歩く", 4.0, "17270", "歩行：通勤や通学"),
    ("jog", "🏃", "ジョギング", 7.0, "12020", "ジョギング：全般"),
    ("bike", "🚲", "自転車", 4.0, "01010", "自転車に乗る：16.1km/時未満、レジャー、通勤、娯楽"),
    ("swim", "🏊", "水泳", 6.0, "18310", "水泳：のんびりと泳ぐ、競泳用プール以外、全般"),
    ("rope", "➰", "なわとび", 8.8, "15552", "縄跳び：ゆっくり、毎分100ステップ未満、両足跳び、リズムに合わせて跳ぶ"),
    ("soccer", "⚽", "サッカー", 7.0, "15610", "サッカー：形式ばらない、全般"),
    ("basket", "🏀", "バスケットボール", 6.5, "15055", "バスケットボール：全般"),
    ("dodge", "🤾", "ドッジボールなどの遊び", 5.8, "15135", "こどもの遊びを大人が遊ぶ（例：けんけん遊び、ドッジボール、公園の遊具 など）"),
    ("stairs", "🪜", "階段を上る", 4.0, "17133", "階段を上る：ゆっくり"),
    ("clean", "🧹", "そうじ", 3.3, "05043", "掃除機をかける：全般、ほどほどの労力"),
    ("study", "✏️", "すわって勉強", 1.3, "09060", "座位：勉強、全般、読み書きを含む、楽な労力"),
    ("sleep", "😴", "ねている", 1.0, "07030", "睡眠"),
]
XD = {x[0]: x for x in EX}


def calc(kcal, w, key):
    """合計kcal・体重kg・運動キー → 使い切るまでの分"""
    return kcal / (XD[key][3] * w * K105) * 60.0


def nf(v, dg=0):
    s = f"{v:,.{dg}f}"
    if dg and "." in s: s = s.rstrip("0").rstrip(".")
    return s


def fmin(m):
    m = r0(m)
    if m < 60: return f"{m}分"
    return f"{m // 60}時間{m % 60}分" if m % 60 else f"{m // 60}時間"


def food_table():
    rows = ""
    for f in FOODS:
        src = "<br>".join(f"{n}（{no}）{c}kcal × {g}g" for n, no, c, g in f["parts"])
        rows += f"<tr><td>{f['e']} <b>{f['n']}</b></td><td>{f['u']}</td><td>{src}</td><td><b>{f['kcal']}kcal</b></td><td>{fmin(calc(f['kcal'], W0, 'walk'))}</td><td>{fmin(calc(f['kcal'], W0, 'jog'))}</td></tr>"
    return ('<div class="tbl-scroll sk-tbl"><table><thead><tr><th>食べ物</th><th>1食分（めやす）</th><th>成分表の食品名（食品番号）100gあたり × 重さ</th><th>エネルギー</th>'
            f'<th>歩く<br>（体重{W0}kg）</th><th>ジョギング<br>（体重{W0}kg）</th></tr></thead><tbody>{rows}</tbody></table></div>')


def ex_table():
    rows = ""
    for k, e, n, m, code, jp in EX:
        rows += f"<tr><td>{e} <b>{n}</b></td><td>{m}</td><td>{code}</td><td>{jp}</td><td>{nf(m * W0 * K105, 1)}kcal</td><td>{fmin(calc(FD['onigiri']['kcal'], W0, k))}</td></tr>"
    return ('<div class="tbl-scroll sk-tbl"><table><thead><tr><th>動き</th><th>メッツ</th><th>コード</th><th>メッツ表での書き方</th>'
            f'<th>1時間に使うエネルギー<br>（体重{W0}kg）</th><th>おにぎり1こ（{FD["onigiri"]["kcal"]}kcal）ぶん</th></tr></thead><tbody>{rows}</tbody></table></div>')


ONI = FD["onigiri"]["kcal"]
CUR = FD["curry"]["kcal"]
CAKE = FD["cake"]["kcal"]
SLEEP_H = XD["sleep"][3] * W0 * K105          # ねている1時間に使うkcal（体重30kg）
SLEEP_9H = SLEEP_H * 9
# 厚生労働省「日本人の食事摂取基準（2025年版）」参考表2 推定エネルギー必要量（kcal/日）身体活動レベル「ふつう」
EER = [("6〜7歳", 1550, 1450), ("8〜9歳", 1850, 1700), ("10〜11歳", 2250, 2100), ("12〜14歳", 2600, 2400)]
EER_T = ('<div class="tbl-scroll"><table><thead><tr><th>年れい</th><th>男子</th><th>女子</th></tr></thead><tbody>'
         + "".join(f"<tr><td><b>{a}</b></td><td>{nf(m)}kcal</td><td>{nf(f)}kcal</td></tr>" for a, m, f in EER) + "</tbody></table></div>")

FAQ = [
    ("おにぎり1このエネルギーは、歩いて何分ぶんですか？",
     f"おにぎり1こ（100g）は{ONI}kcalです。体重{W0}kgの人が歩く（4.0メッツ）と、約{fmin(calc(ONI, W0, 'walk'))}ぶんです。"
     f"ジョギング（7.0メッツ）なら約{fmin(calc(ONI, W0, 'jog'))}ぶんです。体重が重いほど、同じ時間に使うエネルギーが多くなるので、時間は短くなります。"),
    ("食べたら、そのぶん運動しないといけませんか？",
     "いいえ。食べ物のエネルギーは、運動のときだけ使われるのではありません。心ぞうを動かす、息をする、体温をたもつ、考える、体を大きくするためにも、1日中使われています。"
     f"たとえば体重{W0}kgの人は、ねているだけでも1時間に約{nf(SLEEP_H, 1)}kcalを使う計算です。成長期は、3食をしっかり食べることが大事です。"),
    ("何もしなくても使うエネルギー（基礎代謝）とは何ですか？",
     "じっと横になっているときにも、生きるために体が使っているエネルギーのことです。このシミュレーターでは、メッツ表の「睡眠＝1.0メッツ」を使って、"
     "「ねているだけで使うエネルギー」をめやすとして出しています。"),
    ("メッツ（METs）とは何ですか？",
     "体を動かすときに使うエネルギーが、しずかにすわっているときの何倍かをあらわす数字です。歩く（通学）は4.0メッツ、ジョギングは7.0メッツ、なわとび（ゆっくり）は8.8メッツです。"),
    ("計算の式を教えてください。",
     f"使うエネルギー（kcal）＝ メッツ × 体重（kg）× 時間（時間）× 1.05 です。使い切るまでの時間（分）＝ 食べ物のエネルギー ÷（メッツ × 体重 × 1.05）× 60 で計算しています。"
     f"1.05 をかけるのは、厚生労働省の資料の式に合わせたものです。"),
    ("子どもでも、この数字はそのまま当てはまりますか？",
     "めやすです。メッツ表は、おもに大人の調査をもとに作られています。子どもは体が小さく、成長にもエネルギーを使うので、本当の数字は人によってちがいます。"),
    ("食べ物のエネルギーの数字は、どこから来ていますか？",
     "文部科学省「日本食品標準成分表（八訂）増補2023年」の100gあたりのエネルギーに、1食分の重さをかけて計算しています。1食分の重さは、このページで決めためやすです。"
     "お店や商品、作り方によって、本当の数字は変わります。"),
]
REL = [("shomou-undou", "🏃", "運動の消費カロリー計算"), ("gohan-cal", "🍚", "ご飯のカロリー計算"),
       ("kiso-taisha", "🔥", "基礎代謝の計算"), ("hito-karada", "🧍", "人の体のシミュレーター"),
       ("coaster-energy", "🎢", "ジェットコースターとエネルギー")]

QUIZ = [
    (f"問1　体重{W0}kgの人が1時間歩く（4.0メッツ）と、何kcal使う？",
     f"<b>{nf(4.0 * W0 * K105, 0)}kcal</b>。4.0 × {W0} × 1 × 1.05 ＝ {nf(4.0 * W0 * K105, 0)} です。"),
    ("問2　体重が2倍の人が同じ運動をすると、同じ食べ物のエネルギーを使い切る時間は？",
     "<b>半分</b>。使うエネルギーは体重に比例するので、時間は半分になります。"),
    (f"問3　体重{W0}kgの人が、夜に9時間ねると、そのあいだに何kcal使う？（睡眠は1.0メッツ）",
     f"<b>約{nf(SLEEP_9H, 0)}kcal</b>。1.0 × {W0} × 9 × 1.05 ＝ {nf(SLEEP_9H, 1)}。おにぎり約{nf(SLEEP_9H / ONI, 1)}こぶんです。ねているあいだも、体ははたらいています。"),
]

ARTICLE = f"""
<h2>このシミュレーターのしくみ</h2>
<p>食べ物をトレーにのせると、エネルギー（kcal＝キロカロリー）の合計を出します。つぎに、体重と動きをえらぶと、その動きを何分つづけると同じだけのエネルギーを使うかを計算します。「運動 → 使うエネルギー」ではなく、「<b>食べたもの → その動き何分ぶん？</b>」を見るシミュレーターです。</p>
<p>ステージの上のゲージは、のこりのエネルギーです。時間が進むとゲージがへり、食べ物のアイコンが、のせた順に1つずつ光ります。光ったら、その食べ物のぶんのエネルギーを使った、という意味です。</p>

<h2>使っている式</h2>
<ul>
<li><b>使うエネルギー（kcal）</b> ＝ メッツ × 体重（kg）× 時間（時間）× 1.05</li>
<li><b>使い切るまでの時間（分）</b> ＝ 食べ物のエネルギー（kcal）÷（メッツ × 体重 × 1.05）× 60</li>
</ul>
<p>メッツ（METs）は、しずかにすわっているときの何倍のエネルギーを使うかをあらわす数字です。メッツの値は、国立健康・栄養研究所「改訂版 身体活動のメッツ（METs）表」からとりました。メッツ表そのものには計算の式がのっていないので、式は厚生労働省の資料（「強度（メッツ）×体重×時間（h）×1.05」）に合わせて、<b>1.05 をかけています</b>。</p>
<p>この式で出るのは、その時間に体が使うエネルギーぜんぶです。じっとしていても使うぶん（1メッツぶん）も入っています。</p>

<h2>食べ物のエネルギー</h2>
{food_table()}
<p>100gあたりのエネルギーは、文部科学省「日本食品標準成分表（八訂）増補2023年」の値です。<b>1食分の重さは、このページで決めためやす</b>です。カレーライスとハンバーガーは、成分表にある食品を組み合わせて計算しました。カップラーメンは、スープもぜんぶ飲んだときの数字です。お店や商品、大きさによって、本当の数字は変わります。</p>

<h2>動きごとのメッツ</h2>
{ex_table()}
<p>同じ食べ物でも、動きによって時間が大きくちがいます。なわとび（8.8メッツ）は、歩く（4.0メッツ）の2.2倍のはやさでエネルギーを使います。</p>

<h2>何もしなくても、体はエネルギーを使っている</h2>
<p>心ぞうを動かす、息をする、体温をたもつ、食べ物を消化する、考える。体は、じっとしていても、ねていても、ずっとエネルギーを使っています。生きるためにさいていげん必要なこのエネルギーを<b>基礎代謝（きそたいしゃ）</b>といいます。</p>
<p>メッツ表では、睡眠は1.0メッツです。体重{W0}kgの人なら、ねているだけで1時間に約{nf(SLEEP_H, 1)}kcal、9時間ねると約{nf(SLEEP_9H, 0)}kcalを使う計算になります。おにぎり約{nf(SLEEP_9H / ONI, 1)}こぶんです（めやす）。シミュレーターで「😴 ねている」や「✏️ すわって勉強」をえらぶと、たしかめられます。</p>

<h2>「食べたら運動で消す」ではありません</h2>
<p>このシミュレーターの「○分」は、食べ物のエネルギーの大きさを、運動の時間におきかえて感じるためのものです。<b>「食べたら、そのぶん運動しないといけない」という意味ではありません。</b></p>
<p>食べ物のエネルギーは、体を動かすだけでなく、ほねや筋肉を作って大きくなるためにも使われます。小学生・中学生は成長期なので、大人より体重のわりにたくさんのエネルギーが必要です。厚生労働省「日本人の食事摂取基準（2025年版）」では、1日に必要なエネルギーのめやす（ふつうに体を動かす人）は、つぎのとおりです。</p>
{EER_T}
<p>たとえばカレーライス（{CUR}kcal）は、10〜11歳の1日ぶん（2,100〜2,250kcal）の約{nf(CUR / 2250 * 100, 0)}〜{nf(CUR / 2100 * 100, 0)}%です。朝・昼・夜の3食をしっかり食べて、よく動いて、よくねることが、体を作ります。食事をへらしたり、ぬいたりする必要はありません。体のことで心配があるときは、おうちの人や保健室の先生、お医者さんに相談しましょう。</p>

<h2>たしかめクイズ</h2>
<div class="sk-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>メッツ表は、おもに大人の調査から作られた値です。子どもは体重のわりに使うエネルギーが多いことが知られていますが、ここでは大人と同じメッツの値を使っています。</li>
<li>使うエネルギーは体重だけで決めています。年れい、身長、筋肉の量、走るはやさ、その日の気温などによるちがいは入れていません。</li>
<li>「使い切る」は、食べ物のエネルギーと同じ量を使う、という計算上の意味です。本当の体では、食べたものはゆっくり消化され、体にたくわえられたり、成長に使われたりします。食べたものがそのままの順番で使われるわけではありません。アイコンが順に光るのは、分かりやすくするための見せ方です。</li>
<li>1食分の重さは、このページで決めためやすです。成分表の値は、たくさんの食品を調べた代表の数字で、お店や商品、作り方で変わります。</li>
<li>飲み物は、重さ（g）で計算しています。コップ1ぱいを200gとしました。</li>
<li>「😴 ねている」の1.0メッツは、基礎代謝のめやすとして使っています。本当の基礎代謝は、年れいや体つきでちがいます。</li>
<li>ステージの時間は、見やすいように早送りしています（×1で、1秒が1分）。キャラクターや背景は、動きを分かりやすくするための絵です。</li>
<li>はじめの体重{W0}kgは、このページで決めためやすです（スライダーで15〜80kgに変えられます）。</li>
</ul>
"""

REFS = [
    "文部科学省「日本食品標準成分表（八訂）増補2023年」／食品成分データベース https://fooddb.mext.go.jp/ （100gあたりのエネルギー。食品番号は上の表のとおり。1件ずつ開いて確かめました）",
    "国立研究開発法人 医薬基盤・健康・栄養研究所 国立健康・栄養研究所「改訂版 身体活動のメッツ（METs）表」（2012年4月11日改訂） https://www.nibn.go.jp/eiken/programs/2011mets.pdf （歩行：通勤や通学 4.0、ジョギング：全般 7.0、自転車 16.1km/時未満 4.0、水泳：のんびりと泳ぐ 6.0、縄跳び：ゆっくり 8.8、サッカー：全般 7.0、バスケットボール：全般 6.5、こどもの遊び 5.8、階段を上る：ゆっくり 4.0、掃除機をかける 3.3、座位：勉強 1.3、睡眠 1.0）",
    "厚生労働省 運動所要量・運動指針の策定検討会 資料（2006年7月）「運動で消費するエネルギー量」 https://www.mhlw.go.jp/shingi/2006/07/dl/s0725-9f-21.pdf （「エネルギー消費量は、強度（メッツ）×体重×時間（h）×1.05の式」。この資料の表は安静時のぶんを引いた値ですが、このページでは引かずに、その時間に使うぜんぶのエネルギーを出しています）",
    "厚生労働省「日本人の食事摂取基準（2025年版）の策定ポイント」参考表2 推定エネルギー必要量（kcal/日） https://www.mhlw.go.jp/content/10904750/001734207.pdf （身体活動レベル「ふつう」：6〜7歳 男1,550・女1,450、8〜9歳 男1,850・女1,700、10〜11歳 男2,250・女2,100、12〜14歳 男2,600・女2,400）",
    "1食分の重さ（おにぎり100g、ごはん150g など）と、はじめの体重30kgは、公的な資料で確かめた値ではなく、このページで決めためやすです。",
]

STAGE = r"""
<style>
.panel h2.sk-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.sk-h:first-of-type{margin-top:4px}
.sk-sticky{position:sticky;top:var(--sk-top,58px);z-index:20;background:rgba(255,255,255,.97);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);border:1px solid var(--line);border-radius:14px;padding:6px;margin:0 0 10px;box-shadow:0 6px 18px rgba(20,24,29,.08)}
#skTray{display:block;width:100%;aspect-ratio:4.6/1;border-radius:10px;touch-action:pan-y;background:#fde9c8}
.sk-totrow{display:flex;align-items:center;gap:8px;padding:6px 6px 2px}
.sk-tot{font-weight:900;font-size:26px;color:#c2410c;font-variant-numeric:tabular-nums;line-height:1.1;white-space:nowrap}
.sk-tot small{font-size:12px;color:var(--ink-2);font-weight:700;margin-right:6px}
.sk-tot i{font-style:normal;font-size:14px;margin-left:2px}
.sk-totrow .sk-sub{font-size:12.5px;color:var(--ink-2);font-weight:700;flex:1;min-width:0;line-height:1.4;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.sk-mini{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:6px 12px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:36px;white-space:nowrap}
.sk-chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0;align-items:center}
.sk-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:7px 12px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:36px}
.sk-chips button.on{background:#fff7ed;border-color:#ea580c;color:#c2410c}
.sk-chips.ex button.on{background:#eff6ff;border-color:#2563eb;color:#1d4ed8}
.sk-chips .lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px}
.sk-foods{display:grid;grid-template-columns:repeat(auto-fill,minmax(112px,1fr));gap:8px;margin:8px 0 4px}
.sk-fc{border:1.5px solid var(--line);border-radius:14px;background:#fff;overflow:hidden;display:flex;flex-direction:column;min-width:0}
.sk-fc.has{border-color:#ea580c;background:#fff7ed}
.sk-fc[hidden]{display:none}
.sk-add{border:0;background:transparent;font:inherit;cursor:pointer;padding:8px 4px 4px;display:flex;flex-direction:column;align-items:center;gap:1px;color:var(--ink);min-height:74px;width:100%}
.sk-add .e{font-size:30px;line-height:1.1}
.sk-add b{font-size:12.5px;line-height:1.3;overflow-wrap:anywhere}
.sk-add small{font-size:11px;color:var(--ink-2);line-height:1.3}
.sk-add em{font-style:normal;font-size:12.5px;font-weight:900;color:#c2410c}
.sk-q{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;border-top:1px solid var(--line)}
.sk-q button{border:0;background:transparent;font:inherit;font-size:18px;font-weight:900;cursor:pointer;min-height:36px;color:var(--ink)}
.sk-q button:disabled{opacity:.25;cursor:default}
.sk-q span{font-weight:900;font-size:14px;min-width:26px;text-align:center;font-variant-numeric:tabular-nums}
.sk-w{display:flex;align-items:center;gap:10px;margin:6px 0 2px}
.sk-w label{font-weight:800;font-size:13.5px;white-space:nowrap}
.sk-w b{font-size:19px;color:#1d4ed8;font-variant-numeric:tabular-nums;min-width:58px;text-align:right}
.sk-w input[type=range]{flex:1;min-width:0;accent-color:#2563eb;height:36px;margin:0}
#skStage{position:relative;border-radius:14px;overflow:hidden;background:#bfe3ff;border:1px solid var(--line)}
#skMain{display:block;width:100%;aspect-ratio:16/10;touch-action:pan-y}
#skStage:fullscreen{display:flex;flex-direction:column;border-radius:0;border:0;background:#0f172a}
#skStage:fullscreen #skMain{flex:1;aspect-ratio:auto;min-height:0}
.sk-ov{position:absolute;right:8px;bottom:8px;display:flex;gap:6px;z-index:2}
.sk-ov button{border:0;border-radius:999px;background:rgba(30,41,59,.85);color:#fff;font:inherit;font-weight:800;font-size:12.5px;padding:8px 12px;cursor:pointer;min-height:36px}
.sk-toast{position:absolute;left:50%;top:37%;transform:translate(-50%,12px) scale(.94);opacity:0;transition:opacity .3s,transform .4s cubic-bezier(.2,1.4,.4,1);background:rgba(255,251,235,.97);color:#78350f;font-weight:800;padding:8px 16px;border-radius:18px;pointer-events:none;font-size:14px;width:max-content;max-width:90%;text-align:center;line-height:1.5;box-shadow:0 8px 24px rgba(0,0,0,.25);z-index:3}
.sk-toast.show{opacity:1;transform:translate(-50%,0) scale(1)}
.sk-ctrl{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 4px}
.sk-ctrl .btn{width:auto;padding:10px 16px;min-height:44px}
.sk-cards{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:12px}
.sk-cards div{background:#eff6ff;border-radius:12px;padding:9px 8px;text-align:center;min-width:0}
.sk-cards span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.sk-cards b{display:block;font-size:17px;color:#1e3a8a;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.sk-cards small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.sk-note{font-size:13.5px;color:var(--ink);background:#ecfdf5;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7}
.sk-hint{font-size:13px;color:var(--ink-2);margin:6px 0}
#skRace{display:block;width:100%;border-radius:14px;touch-action:pan-y;background:#f0fdf4;border:1px solid var(--line)}
.sk-list{display:grid;gap:4px;margin-top:10px}
.sk-list button{display:grid;grid-template-columns:minmax(0,190px) minmax(0,1fr) 92px;gap:8px;align-items:center;border:1.5px solid transparent;background:#f8fafc;border-radius:10px;padding:4px 8px;font:inherit;font-size:12.5px;cursor:pointer;min-height:36px;text-align:left;color:var(--ink)}
.sk-list button.on{border-color:#2563eb;background:#eff6ff}
.sk-list .nm{font-weight:800;overflow-wrap:anywhere;line-height:1.25}
.sk-list .bar{height:10px;border-radius:999px;background:#e2e8f0;overflow:hidden}
.sk-list .bar i{display:block;height:100%;border-radius:999px;background:linear-gradient(90deg,#38bdf8,#2563eb);transition:width .35s}
.sk-list .tm{font-weight:900;text-align:right;font-variant-numeric:tabular-nums;color:#1e3a8a;white-space:nowrap}
.sk-formula{font-size:12.5px;color:var(--ink-2);margin:8px 0 0;line-height:1.7}
.article .seo-refs li{overflow-wrap:anywhere}
.sk-tbl table{min-width:720px}.sk-tbl td,.sk-tbl th{font-size:12.5px}
.sk-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.sk-quiz summary{cursor:pointer;font-weight:700}
.sk-quiz p{margin:8px 0 2px}
@media (max-width:760px){.sk-cards{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#skTray{aspect-ratio:2.7/1}#skMain{aspect-ratio:1/1.08}.sk-foods{grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}
 .sk-add .e{font-size:26px}.sk-add b{font-size:12px}.sk-tot{font-size:22px}.sk-ctrl .btn{padding:10px 12px;font-size:13.5px}.sk-toast{font-size:13px}
 .sk-list button{grid-template-columns:minmax(0,104px) minmax(0,1fr) 78px;gap:6px;padding:4px 6px;font-size:12px}.sk-ov button{padding:8px 10px;font-size:12px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="sk-h">① 食べ物をトレーにのせる</h2>
    <div class="sk-s1">
    <div class="sk-sticky" id="skBar">
      <canvas id="skTray" aria-label="食べ物をのせたトレー"></canvas>
      <div class="sk-totrow">
        <div class="sk-tot"><small>合計</small><span id="skTot" aria-live="polite">0</span><i>kcal</i></div>
        <div class="sk-sub" id="skSub"></div>
        <button type="button" class="sk-mini" id="skClear">🧽 からっぽにする</button>
      </div>
    </div>
    <div class="sk-chips" id="skCat"></div>
    <div class="sk-foods" id="skFoods"></div>
    <div class="sk-chips" id="skPre"><span class="lab">セット：</span>
      <button type="button" data-p="asa">🌅 朝ごはん</button><button type="button" data-p="curry">🍛 カレーの日</button><button type="button" data-p="burger">🍔 ハンバーガーセット</button><button type="button" data-p="oyatsu">🍰 おやつ</button>
    </div>
    </div>

    <h2 class="sk-h">② 体重と動きをえらぶ</h2>
    <div class="sk-w"><label for="skW">⚖️ 体重</label><input type="range" id="skW" min="15" max="80" step="1" value="30" aria-label="体重（kg）"><b id="skWv">30kg</b></div>
    <div class="sk-chips ex" id="skEx"></div>

    <h2 class="sk-h">③ 動いてみる</h2>
    <div id="skStage">
      <canvas id="skMain" aria-label="えらんだ動きをするキャラクターと、エネルギーのゲージ"></canvas>
      <div class="sk-ov"><button type="button" id="skFs">⛶ 全画面</button></div>
      <div class="sk-toast" id="skToast"></div>
    </div>
    <div class="sk-ctrl">
      <button class="btn btn-primary" id="skGo" type="button">▶ スタート</button>
      <button class="btn btn-ghost" id="skPause" type="button">⏸ 一時停止</button>
      <button class="btn btn-ghost" id="skSp" type="button">⏩ 早送り ×1</button>
      <button class="btn btn-ghost" id="skReset" type="button">↺ さいしょから</button>
    </div>
    <div class="sk-cards">
      <div><span>使い切るまで</span><b id="skC1"></b><small id="skC1s"></small></div>
      <div><span>1分に使うエネルギー</span><b id="skC2"></b><small id="skC2s"></small></div>
      <div><span>ねているだけなら</span><b id="skC3"></b><small id="skC3s"></small></div>
      <div><span>1日に必要なエネルギーのうち</span><b id="skC4"></b><small>10〜11歳のめやす（2,100〜2,250kcal）とくらべて</small></div>
    </div>
    <p class="sk-note">🍚 食べ物のエネルギーは、体を動かす・考える・大きくなるための燃料です。「食べたら運動で消す」ためのものではありません。じっとしていても、ねていても、体はずっとエネルギーを使っています。成長期は、しっかり食べることが大事です。</p>

    <h2 class="sk-h">④ 動きどうしでレース</h2>
    <p class="sk-hint">同じ食べ物のエネルギーを、どの動きがいちばん早く使い切るか、いっせいにスタートしてくらべます。</p>
    <canvas id="skRace" aria-label="12の動きが、同じエネルギーを使い切るまでの時間をくらべるレース"></canvas>
    <div class="sk-ctrl">
      <button class="btn btn-primary" id="skRgo" type="button">🏁 いっせいにスタート</button>
      <button class="btn btn-ghost" id="skRreset" type="button">↺ ならびなおす</button>
    </div>
    <div class="sk-list" id="skList"></div>
    <p class="sk-formula">計算のしかた：使い切るまでの時間（分）＝ 食べ物のエネルギー（kcal）÷（メッツ × 体重kg × 1.05）× 60。食べ物は文部科学省「日本食品標準成分表（八訂）増補2023年」、メッツは国立健康・栄養研究所「改訂版 身体活動のメッツ（METs）表」から。1食分の重さは、めやすです。</p>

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
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t;
  const mod = (a, b) => ((a % b) + b) % b, TAU = Math.PI * 2;
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const RND = rng(20261209);

  // ---------- データ（出どころは記事の「参考にした資料」） ----------
  const FOODS = __FOODS__;   // kcal＝成分表の100gあたり × 1食分の重さ（めやす）
  const EX = __EX__;         // m＝メッツ（国立健康・栄養研究所のメッツ表）
  const K105 = 1.05, WMIN = 15, WMAX = 80, MAXN = 24, RATES = [1, 5, 20, 60];
  const EER_LO = 2100, EER_HI = 2250;   // 10〜11歳の1日に必要なエネルギーのめやす（女子・男子、活動ふつう）
  const CATS = __CATS__;
  const PRE = { asa: ['gohan', 'natto', 'tamago', 'milk'], curry: ['curry', 'ringo', 'mugicha'], burger: ['burger', 'potato', 'juice'], oyatsu: ['cake', 'milk'] };
  const FD = {}, XD = {}; FOODS.forEach(f => FD[f.k] = f); EX.forEach(x => XD[x.k] = x);
  const PHS = { walk: 6, jog: 10, bike: 7, swim: 4.5, rope: 9, soccer: 9.5, basket: 8, dodge: 4, stairs: 6, clean: 4, study: 3, sleep: 1.5 };
  const SCR = { walk: 70, jog: 170, bike: 240, soccer: 150, basket: 110, swim: 80, stairs: 60 };
  const FONT = '"Hiragino Sans","Noto Sans JP","Yu Gothic","Meiryo",sans-serif', EMO = '"Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif';

  const st = { w: 30, ex: 'jog', mode: 'idle', paused: false, t: 0, sp: 0, cat: 'all', lit: 0, doneAt: 0 };
  const rs = { on: false, t: 0, done: false, T: 0 };
  let tray = [], uid = 0, cum = [], T = 0, ph = 0, sc = 0, shown = 0, dirty = true;
  const gone = [], pops = [], tparts = [], parts = [];
  let iconPos = [], litAt = {}, gEdge = [0, 0], actorPos = [0, 0], lastDt = 1 / 60;

  // ---------- 計算 ----------
  function calc(kcal, w, key) { const x = XD[key]; kcal = +kcal; w = +w; if (!x || !(kcal >= 0) || !(w > 0)) return NaN; return kcal / (x.m * w * K105) * 60; }
  const perMin = (w, key) => XD[key].m * w * K105 / 60;
  const total = () => tray.reduce((a, i) => a + FD[i.k].kcal, 0);
  const counts = () => { const o = {}; tray.forEach(i => o[i.k] = (o[i.k] || 0) + 1); return o; };
  const burned = () => Math.min(total(), perMin(st.w, st.ex) * st.t);
  function recum() { cum = []; let a = 0; tray.forEach(i => { a += FD[i.k].kcal; cum.push(a); }); }

  // ---------- 数字の書き方 ----------
  const nf = (v, dg) => v.toLocaleString('ja-JP', { minimumFractionDigits: 0, maximumFractionDigits: dg || 0 });
  function fmin(m) { if (!(m > 0)) return '0分'; if (m < 1) return '1分未満'; m = Math.round(m); if (m < 60) return m + '分'; return Math.floor(m / 60) + '時間' + (m % 60 ? (m % 60) + '分' : ''); }
  function fmin2(m) { m = Math.floor(m + 1e-6); return m < 60 ? m + '分' : Math.floor(m / 60) + '時間' + (m % 60 ? (m % 60) + '分' : ''); }

  // ---------- canvas の道具 ----------
  function fit(cv) { const r = cv.getBoundingClientRect(), d = Math.min(2, window.devicePixelRatio || 1), w = Math.max(1, Math.round(r.width * d)), h = Math.max(1, Math.round(r.height * d)); if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; } const c = cv.getContext('2d'); c.setTransform(d, 0, 0, d, 0, 0); return { c, W: r.width, H: r.height }; }
  function onScreen(cv) { const r = cv.getBoundingClientRect(); return r.bottom > -40 && r.top < (window.innerHeight || 800) + 40; }
  function rr(c, x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
  function emo(c, e, x, y, px) { c.font = px + 'px ' + EMO; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#000'; c.fillText(e, x, y + px * .06); }
  function txt(c, s, x, y, px, col, al, wt, maxW) { let p = px; c.font = (wt || 800) + ' ' + p + 'px ' + FONT; if (maxW) while (p > 8 && c.measureText(s).width > maxW) { p -= .5; c.font = (wt || 800) + ' ' + p + 'px ' + FONT; } c.textAlign = al || 'left'; c.textBaseline = 'middle'; c.fillStyle = col; c.fillText(s, x, y); }
  function pill(c, s, x, y, px, bg, col, al, maxW) { let p = px; c.font = '800 ' + p + 'px ' + FONT; while (maxW && p > 8 && c.measureText(s).width + 20 > maxW) { p -= .5; c.font = '800 ' + p + 'px ' + FONT; } const w = c.measureText(s).width + 20, h = p * 1.9, x0 = al === 'center' ? x - w / 2 : al === 'right' ? x - w : x; c.fillStyle = bg; rr(c, x0, y - h / 2, w, h, h / 2); c.fill(); c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillStyle = col; c.fillText(s, x0 + 10, y + .5); return w; }

  // ---------- キャラクター（関節の角度から体をえがく） ----------
  function ik(ax, ay, bx, by, l1, l2, dir) { let dx = bx - ax, dy = by - ay, d = Math.hypot(dx, dy); const mx = l1 + l2 - .01; if (d > mx) { dx *= mx / d; dy *= mx / d; d = mx; } if (d < .01) d = .01; const a = Math.atan2(dy, dx), b = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)) * dir; return [ax + Math.cos(a + b) * l1, ay + Math.sin(a + b) * l1, ax + dx, ay + dy]; }
  function seg(c, p, w, col) { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); c.stroke(); }
  function leg(hx, hy, a, k, foot) { if (foot) { const j = ik(hx, hy, foot[0], foot[1], 22, 22, -1); return [hx, hy, j[0], j[1], j[2], j[3]]; } const kx = hx + Math.sin(a) * 22, ky = hy + Math.cos(a) * 22; return [hx, hy, kx, ky, kx + Math.sin(a - k) * 22, ky + Math.cos(a - k) * 22]; }
  function arm(sx, sy, a, e, hand) { if (hand) { const j = ik(sx, sy, hand[0], hand[1], 16, 16, 1); return [sx, sy, j[0], j[1], j[2], j[3]]; } const ex = sx + Math.sin(a) * 16, ey = sy + Math.cos(a) * 16; return [sx, sy, ex, ey, ex + Math.sin(a + e) * 16, ey + Math.cos(a + e) * 16]; }
  function fig(c, P, col) {
    let hx = P.hx || 0, hy = P.hy || 0;
    const L = leg(hx, hy, P.hipL || 0, P.kneeL || 0, P.footL), R = leg(hx, hy, P.hipR || 0, P.kneeR || 0, P.footR);
    if (P.ground) { const d = -Math.max(L[5], R[5]) - 3 - (P.lift || 0); hy += d; for (let i = 1; i < 6; i += 2) { L[i] += d; R[i] += d; } }
    const ln = P.lean || 0, nx = hx + Math.sin(ln) * 30, ny = hy - Math.cos(ln) * 30, cx = nx + Math.sin(ln) * 13, cy = ny - Math.cos(ln) * 13;
    const sx = nx - Math.sin(ln) * 4, sy = ny + Math.cos(ln) * 4;
    const AL = arm(sx, sy, P.shL || 0, P.elL == null ? .2 : P.elL, P.handL), AR = arm(sx, sy, P.shR || 0, P.elR == null ? .2 : P.elR, P.handR);
    c.lineCap = 'round'; c.lineJoin = 'round';
    seg(c, AL, 6.5, '#eab58a'); seg(c, L, 8, '#1e293b'); c.fillStyle = '#b91c1c'; c.beginPath(); c.ellipse(L[4] + 3, L[5] + 1, 7, 3.6, 0, 0, TAU); c.fill();
    seg(c, [hx, hy, nx, ny], 16, col || '#2563eb');
    seg(c, R, 8, '#334155'); c.fillStyle = '#ef4444'; c.beginPath(); c.ellipse(R[4] + 3, R[5] + 1, 7, 3.6, 0, 0, TAU); c.fill();
    c.fillStyle = '#ffd2a8'; c.beginPath(); c.arc(cx, cy, 12.5, 0, TAU); c.fill();
    c.fillStyle = '#5b3a1e'; c.beginPath(); c.arc(cx, cy, 12.9, Math.PI * .86 + ln, Math.PI * 1.8 + ln); c.closePath(); c.fill();
    const fx = Math.cos(ln), fy = Math.sin(ln);
    c.strokeStyle = '#3b2a1a'; c.fillStyle = '#3b2a1a'; c.lineWidth = 1.6;
    if (P.eyes === 'shut') { c.beginPath(); c.arc(cx + fx * 5.5, cy + fy * 5.5 + 1, 2.4, 0, Math.PI); c.stroke(); } else { c.beginPath(); c.arc(cx + fx * 5.5 - fy * 1, cy + fy * 5.5 + fx * 1, 1.9, 0, TAU); c.fill(); }
    c.beginPath(); c.arc(cx + fx * 5 - fy * 6, cy + fy * 5 + fx * 6, 3, .2 + ln, 2.2 + ln); c.stroke();
    c.fillStyle = 'rgba(244,114,182,.55)'; c.beginPath(); c.arc(cx + fx * 8 - fy * 4.5, cy + fy * 8 + fx * 4.5, 2.4, 0, TAU); c.fill();
    seg(c, AR, 6.5, '#ffd2a8');
    return { hl: [AL[4], AL[5]], hr: [AR[4], AR[5]], fl: [L[4], L[5]], fr: [R[4], R[5]], head: [cx, cy], hip: [hx, hy] };
  }
  function gait(p, A, k0, k1, ar, el, lean) { const s = Math.sin(p), co = Math.cos(p); return { ground: true, lean, hipL: A * s, kneeL: k0 + k1 * Math.max(0, co), hipR: -A * s, kneeR: k0 + k1 * Math.max(0, -co), shL: -ar * s, shR: ar * s, elL: el, elR: el }; }
  function ball(c, x, y, r, col, rot, kind) {
    c.save(); c.translate(x, y); c.rotate(rot || 0); c.fillStyle = col; c.beginPath(); c.arc(0, 0, r, 0, TAU); c.fill(); c.strokeStyle = 'rgba(0,0,0,.55)'; c.lineWidth = 1.2; c.beginPath(); c.arc(0, 0, r, 0, TAU); c.stroke();
    if (kind === 'soccer') { c.fillStyle = '#1f2937'; for (let i = 0; i < 5; i++) { const a = i * TAU / 5; c.beginPath(); c.arc(Math.cos(a) * r * .55, Math.sin(a) * r * .55, r * .22, 0, TAU); c.fill(); } }
    else { c.beginPath(); c.moveTo(-r, 0); c.lineTo(r, 0); c.moveTo(0, -r); c.lineTo(0, r); c.stroke(); }
    c.restore();
  }
  // key の動きをするキャラクターを、足もと (x,y)・大きさ s でえがく。p は動きの位相。
  function actor(c, key, x, y, s, p, o) {
    o = o || {}; const col = o.col || '#2563eb';
    c.save(); c.translate(x, y); c.scale(s * (o.flip ? -1 : 1), s); c.lineCap = 'round'; c.lineJoin = 'round';
    if (o.cheer && key !== 'sleep') { const j = Math.abs(Math.sin(p * 1.2)); fig(c, { ground: true, lift: 12 * j, hipL: .15, hipR: -.15, kneeL: .3 * (1 - j), kneeR: .3 * (1 - j), shL: -2.5 - .2 * j, shR: 2.5 + .2 * j, elL: -.25, elR: .25 }, col); c.restore(); return; }
    if (key === 'walk') fig(c, gait(p, .5, .08, .55, .5, .3, .05), col);
    else if (key === 'jog') fig(c, Object.assign(gait(p, .85, .35, 1.0, .9, 1.35, .2), { lift: 4 * Math.abs(Math.sin(p)) }), col);
    else if (key === 'soccer') { fig(c, Object.assign(gait(p, .8, .3, .95, .8, 1.2, .18), { lift: 3 * Math.abs(Math.sin(p)) }), col); ball(c, 34 + 9 * Math.sin(p), -8, 7.5, '#fff', p * 1.4, 'soccer'); }
    else if (key === 'basket') { const g = gait(p, .5, .25, .6, .5, 1.0, .16); g.shR = .95; g.elR = .45 + .3 * Math.sin(p * 2 + 1); fig(c, g, col); ball(c, 27, -8.5 - 34 * Math.abs(Math.sin(p)), 8.5, '#f97316', p, 'basket'); }
    else if (key === 'stairs') { const a = Math.max(0, Math.sin(p)), b = Math.max(0, -Math.sin(p)); if (o.prop) { c.fillStyle = '#cbd5e1'; c.fillRect(-18, -3, 20, 3); c.fillRect(2, -9, 20, 9); c.fillRect(22, -15, 14, 15); } fig(c, { ground: true, lean: .14, hipL: 1.0 * a, kneeL: 1.3 * a, hipR: 1.0 * b, kneeR: 1.3 * b, shL: -.5 * Math.sin(p), shR: .5 * Math.sin(p), elL: .7, elR: .7 }, col); }
    else if (key === 'clean') {
      const g = gait(p, .28, .1, .3, 0, .3, .26), hx = 22 + 5 * Math.sin(p), hy = -40; g.handL = [hx - 3, hy - 2]; g.handR = [hx, hy]; fig(c, g, col);
      const vx = 50 + 7 * Math.sin(p); c.strokeStyle = '#64748b'; c.lineWidth = 3; c.beginPath(); c.moveTo(hx, hy); c.lineTo(vx, -5); c.stroke(); c.fillStyle = '#0ea5e9'; rr(c, vx - 9, -7, 20, 7, 3); c.fill();
      for (let i = 0; i < 3; i++) { const u = mod(p * .35 + i / 3, 1); c.fillStyle = 'rgba(120,113,108,' + (.7 * (1 - u)) + ')'; c.beginPath(); c.arc(vx + 22 - u * 18, -3 - Math.sin(u * 3) * 3, 1.6, 0, TAU); c.fill(); }
    }
    else if (key === 'bike') {
      const cx = 2, cy = -15, w1 = -24, w2 = 28, wr = 15;
      c.strokeStyle = '#1f2937'; for (const wx of [w1, w2]) { c.lineWidth = 3; c.beginPath(); c.arc(wx, -wr, wr - 1.5, 0, TAU); c.stroke(); c.lineWidth = 1; for (let i = 0; i < 6; i++) { const a = p + i * TAU / 6; c.beginPath(); c.moveTo(wx, -wr); c.lineTo(wx + Math.cos(a) * (wr - 2), -wr + Math.sin(a) * (wr - 2)); c.stroke(); } }
      c.strokeStyle = '#ef4444'; c.lineWidth = 3.5; c.beginPath(); c.moveTo(w1, -wr); c.lineTo(cx, cy); c.lineTo(-8, -40); c.lineTo(w1, -wr); c.moveTo(-8, -40); c.lineTo(20, -42); c.lineTo(cx, cy); c.moveTo(w2, -wr); c.lineTo(20, -42); c.lineTo(22, -52); c.stroke();
      c.strokeStyle = '#1f2937'; c.lineWidth = 4; c.beginPath(); c.moveTo(-14, -42); c.lineTo(-2, -42); c.moveTo(18, -52); c.lineTo(27, -53); c.stroke();
      const p1 = [cx + Math.cos(p) * 7, cy + Math.sin(p) * 7], p2 = [cx - Math.cos(p) * 7, cy - Math.sin(p) * 7];
      c.lineWidth = 2; c.beginPath(); c.moveTo(p1[0], p1[1]); c.lineTo(p2[0], p2[1]); c.stroke();
      fig(c, { hx: -8, hy: -47, lean: .5, footL: [p2[0], p2[1] - 3], footR: [p1[0], p1[1] - 3], handL: [23, -54], handR: [24, -53] }, col);
    }
    else if (key === 'swim') {
      c.save(); c.translate(-14, -12 + Math.sin(p) * 1.2); c.rotate(Math.PI / 2 - .1);
      fig(c, { hipL: .28 * Math.sin(p * 3), hipR: -.28 * Math.sin(p * 3), kneeL: .12, kneeR: .12, shL: p + Math.PI, shR: p, elL: .15, elR: .15 }, col); c.restore();
      c.fillStyle = 'rgba(56,189,248,.5)'; c.fillRect(-58, -9, 124, 16);
      c.strokeStyle = 'rgba(255,255,255,.9)'; c.lineWidth = 1.6; for (let i = 0; i < 5; i++) { const xx = -52 + i * 26 + mod(-p * 3, 26); c.beginPath(); c.arc(xx, -8, 5, Math.PI * 1.15, Math.PI * 1.85); c.stroke(); }
      for (let i = 0; i < 4; i++) { const u = mod(p / TAU * 2 + i / 4, 1); c.fillStyle = 'rgba(255,255,255,' + (.9 * (1 - u)) + ')'; c.beginPath(); c.arc(40 + u * 10 + i * 2, -10 - Math.sin(u * Math.PI) * 12, 2, 0, TAU); c.fill(); c.beginPath(); c.arc(-50 - u * 8, -10 - Math.sin(u * Math.PI) * 8, 1.6, 0, TAU); c.fill(); }
    }
    else if (key === 'rope') {
      const co = Math.cos(p), j = Math.pow(Math.max(0, co), 1.5) * 13, P = { ground: true, lift: j, hipL: .1, hipR: -.1, kneeL: .15 + .25 * (1 - Math.max(0, co)), kneeR: .15 + .25 * (1 - Math.max(0, co)), shL: -1.05, shR: 1.05, elL: -.5, elR: .5 };
      const hl = [-21, -66 - j], hr = [21, -66 - j], mid = -50 + 58 * co - j * .3;
      const rope = () => { c.strokeStyle = '#e11d48'; c.lineWidth = 2.2; c.beginPath(); c.moveTo(hl[0], hl[1]); c.quadraticCurveTo(0, 2 * mid - (hl[1] + hr[1]) / 2, hr[0], hr[1]); c.stroke(); };
      if (Math.sin(p) < 0) rope(); const f = fig(c, P, col); hl[0] = f.hl[0]; hl[1] = f.hl[1]; hr[0] = f.hr[0]; hr[1] = f.hr[1]; if (Math.sin(p) >= 0) rope();
    }
    else if (key === 'dodge') {
      const s1 = Math.sin(p); fig(c, { ground: true, lean: .06 * s1, hipL: .3 + .08 * s1, hipR: -.3 + .08 * s1, kneeL: .2, kneeR: .15, shL: -.4 - .3 * s1, shR: .7 + 1.7 * s1, elL: .5, elR: .3 }, col);
      if (!o.noBall) ball(c, 30 + 16 * (.5 - .5 * Math.cos(p)), -74 - 14 * Math.sin(p), 8, '#facc15', p, 'x');
    }
    else if (key === 'study') {
      c.fillStyle = '#92400e'; rr(c, -22, -24, 26, 5, 2); c.fill(); c.fillRect(-22, -50, 4, 50); c.fillRect(0, -22, 4, 22);
      c.fillStyle = '#b45309'; rr(c, 12, -40, 46, 5, 2); c.fill(); c.fillRect(50, -36, 4, 36); c.fillRect(16, -36, 3, 36);
      c.fillStyle = '#fff'; c.fillRect(22, -43, 18, 3); c.fillStyle = '#fde68a'; c.fillRect(42, -47, 10, 7);
      const f = fig(c, { hx: -8, hy: -28, lean: .16, hipL: 1.45, hipR: 1.5, kneeL: 1.45, kneeR: 1.5, shL: .55, elL: 1.05, shR: .7, elR: .95 + .07 * Math.sin(p * 4) }, col);
      c.strokeStyle = '#f59e0b'; c.lineWidth = 2; c.beginPath(); c.moveTo(f.hr[0], f.hr[1] + 2); c.lineTo(f.hr[0] + 3, f.hr[1] - 9); c.stroke();
    }
    else if (key === 'sleep') {
      const br = Math.sin(p) * 1.2;
      c.fillStyle = '#92400e'; c.fillRect(-56, -30, 5, 30); c.fillRect(56, -16, 5, 16); c.fillStyle = '#e2e8f0'; rr(c, -54, -16, 114, 9, 4); c.fill();
      c.fillStyle = '#fff'; rr(c, -50, -24, 24, 9, 4); c.fill();
      c.save(); c.translate(6, -22); c.rotate(-Math.PI / 2); fig(c, { hipL: .04, hipR: -.04, shL: .15, shR: -.1, eyes: 'shut' }, col); c.restore();
      c.fillStyle = '#f472b6'; rr(c, -22, -33 - br, 80, 18 + br, 7); c.fill(); c.fillStyle = 'rgba(255,255,255,.35)'; rr(c, -22, -33 - br, 80, 5, 3); c.fill();
      for (let i = 0; i < 3; i++) { const u = mod(p / 5 + i / 3, 1); txt(c, 'z', -40 + u * 16, -44 - u * 30, 8 + u * 9, 'rgba(71,85,105,' + (1 - u) + ')', 'center', 900); }
    }
    c.restore();
  }

  // ---------- トレー ----------
  const tc = $('skTray'), mc = $('skMain'), rc = $('skRace');
  function slots(n, x, y, w, h) { let best = 1, bs = 0; for (let co = 1; co <= n; co++) { const s = Math.min(w / co, h / Math.ceil(n / co)); if (s > bs) { bs = s; best = co; } } bs = Math.min(bs, h * .86); const rows = Math.ceil(n / best), out = []; for (let i = 0; i < n; i++) { const r = Math.floor(i / best), inRow = r === rows - 1 ? n - best * (rows - 1) : best, cI = i - r * best; out.push([x + w / 2 + (cI - (inRow - 1) / 2) * bs, y + h / 2 + (r - (rows - 1) / 2) * bs, bs]); } return out; }
  function drawTray(dt) {
    const { c, W, H } = fit(tc);
    c.fillStyle = '#fde9c8'; c.fillRect(0, 0, W, H); c.strokeStyle = 'rgba(180,120,60,.18)'; c.lineWidth = 1; for (let y = 8; y < H; y += 14) { c.beginPath(); c.moveTo(0, y); c.bezierCurveTo(W * .3, y + 4, W * .7, y - 4, W, y); c.stroke(); }
    const tx = W * .03, ty = H * .09, tw = W * .94, th = H * .82;
    c.fillStyle = 'rgba(120,80,40,.18)'; rr(c, tx + 2, ty + 5, tw, th, 18); c.fill();
    c.fillStyle = '#fb923c'; rr(c, tx, ty, tw, th, 18); c.fill(); c.fillStyle = '#fff7ed'; rr(c, tx + 6, ty + 6, tw - 12, th - 12, 13); c.fill();
    const n = tray.length;
    if (!n && !gone.length) txt(c, '👇 下の食べ物をタップして、のせてみよう', W / 2, H / 2, W < 420 ? 12.5 : 15, '#9a3412', 'center', 800, tw - 30);
    const sl = slots(Math.max(n, 1), tx + 14, ty + 10, tw - 28, th - 20);
    tray.forEach((it, i) => {
      const s = sl[i], tx2 = s[0], ty2 = s[1]; it.a += dt; if (it.a < 0) return; let x, y, k = 1, rot = 0;
      if (it.a < .55) { const p = it.a / .55, e = 1 - Math.pow(1 - p, 2); x = lerp(clamp(it.sx, 20, W - 20), tx2, e); y = lerp(H + 24, ty2, e) - Math.sin(Math.PI * p) * H * .42; rot = (1 - p) * 5 * it.sp; k = .6 + .4 * p; it.x = tx2; it.y = ty2; }
      else {
        if (!it.landed) { it.landed = true; it.x = tx2; it.y = ty2; pops.push({ x: tx2, y: ty2 - s[2] * .35, s: '+' + FD[it.k].kcal + 'kcal', a: 0 }); for (let j = 0; j < 9; j++) { const a = RND() * TAU; tparts.push({ x: tx2, y: ty2 + s[2] * .25, vx: Math.cos(a) * (30 + RND() * 50), vy: -Math.abs(Math.sin(a)) * 60 - 10, a: 0, m: .45 + RND() * .25, col: ['#fbbf24', '#fb923c', '#fde68a'][j % 3] }); } }
        it.x += (tx2 - it.x) * Math.min(1, dt * 10); it.y += (ty2 - it.y) * Math.min(1, dt * 10); x = it.x; y = it.y; const b = it.a - .55; k = 1 + .22 * Math.exp(-b * 8) * Math.cos(b * 24);
      }
      const px = s[2] * .7; c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, it.a < .55 ? k : 2 - k);
      c.fillStyle = 'rgba(120,80,40,.16)'; c.beginPath(); c.ellipse(0, px * .5, px * .42, px * .12, 0, 0, TAU); c.fill(); emo(c, FD[it.k].e, 0, 0, px); c.restore();
    });
    for (let i = gone.length - 1; i >= 0; i--) { const g = gone[i]; g.a += dt; const p = g.a / .4; if (p >= 1) { gone.splice(i, 1); continue; } c.globalAlpha = 1 - p; emo(c, FD[g.k].e, g.x, g.y - p * 30, 26 * (1 - p * .4)); c.globalAlpha = 1; }
    for (let i = tparts.length - 1; i >= 0; i--) { const q = tparts[i]; q.a += dt; if (q.a >= q.m) { tparts.splice(i, 1); continue; } q.vy += 220 * dt; q.x += q.vx * dt; q.y += q.vy * dt; c.fillStyle = q.col; c.globalAlpha = 1 - q.a / q.m; c.beginPath(); c.arc(q.x, q.y, 2.6, 0, TAU); c.fill(); c.globalAlpha = 1; }
    for (let i = pops.length - 1; i >= 0; i--) { const q = pops[i]; q.a += dt; const p = q.a / 1.1; if (p >= 1) { pops.splice(i, 1); continue; } c.globalAlpha = p < .15 ? p / .15 : 1 - (p - .15) / .85; pill(c, q.s, q.x, clamp(q.y - p * 26, 12, H - 12), 12, '#c2410c', '#fff', 'center'); c.globalAlpha = 1; }
  }

  // ---------- ステージ（背景） ----------
  function cloud(c, x, y, s) { c.fillStyle = 'rgba(255,255,255,.92)'; c.beginPath(); c.arc(x, y, 14 * s, 0, TAU); c.arc(x + 16 * s, y - 7 * s, 17 * s, 0, TAU); c.arc(x + 36 * s, y, 13 * s, 0, TAU); c.fill(); c.fillRect(x, y, 36 * s, 13 * s); }
  function tree(c, x, gy, s) { c.fillStyle = '#92400e'; c.fillRect(x - 3 * s, gy - 26 * s, 6 * s, 26 * s); c.fillStyle = '#22c55e'; c.beginPath(); c.arc(x, gy - 40 * s, 20 * s, 0, TAU); c.fill(); c.fillStyle = '#16a34a'; c.beginPath(); c.arc(x - 8 * s, gy - 34 * s, 11 * s, 0, TAU); c.fill(); }
  function house(c, x, gy, s, col) { c.fillStyle = col; c.fillRect(x - 22 * s, gy - 34 * s, 44 * s, 34 * s); c.fillStyle = '#b91c1c'; c.beginPath(); c.moveTo(x - 28 * s, gy - 34 * s); c.lineTo(x, gy - 58 * s); c.lineTo(x + 28 * s, gy - 34 * s); c.closePath(); c.fill(); c.fillStyle = '#bae6fd'; c.fillRect(x - 14 * s, gy - 26 * s, 11 * s, 11 * s); c.fillStyle = '#78350f'; c.fillRect(x + 4 * s, gy - 20 * s, 10 * s, 20 * s); }
  function scene(c, W, H, key, gy, s, top) {
    if (key === 'swim') {
      c.fillStyle = '#e0f2fe'; c.fillRect(0, 0, W, H); c.strokeStyle = 'rgba(14,165,233,.25)'; c.lineWidth = 1; for (let x = mod(-sc * .3, 34); x < W; x += 34) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, gy); c.stroke(); } for (let y = top; y < gy; y += 34) { c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); }
      const ws = gy - 10 * s, wg = c.createLinearGradient(0, ws, 0, H); wg.addColorStop(0, '#38bdf8'); wg.addColorStop(1, '#0369a1'); c.fillStyle = wg; c.fillRect(0, ws, W, H - ws);
      c.strokeStyle = 'rgba(255,255,255,.65)'; c.lineWidth = 2; c.beginPath(); for (let x = 0; x <= W; x += 6) { const y = ws + Math.sin((x + sc * 1.2) * .06 + T * 2) * 2.5; x ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke();
      for (let x = mod(-sc, 26) - 26; x < W; x += 26) { c.fillStyle = (Math.floor((x + sc) / 26 + .5) % 2) ? '#ef4444' : '#fff'; rr(c, x, ws + (H - ws) * .55, 18, 7, 3.5); c.fill(); }
      return;
    }
    if (key === 'clean' || key === 'study' || key === 'sleep') {
      const night = key === 'sleep'; c.fillStyle = night ? '#1e293b' : '#fef3c7'; c.fillRect(0, 0, W, gy); c.fillStyle = night ? '#0f172a' : '#d6b48a'; c.fillRect(0, gy - 4, W, H - gy + 4);
      c.strokeStyle = night ? 'rgba(148,163,184,.15)' : 'rgba(120,80,40,.25)'; c.lineWidth = 1; for (let x = 0; x < W + 30; x += 46) { c.beginPath(); c.moveTo(x, gy - 4); c.lineTo(x - 18, H); c.stroke(); }
      const ww = Math.min(110, W * .24), wh = ww * .8, wx = W * .7, wy = top + (gy - top) * .12; c.fillStyle = night ? '#0b1030' : '#bae6fd'; rr(c, wx, wy, ww, wh, 6); c.fill();
      if (night) { c.fillStyle = '#fde68a'; c.beginPath(); c.arc(wx + ww * .7, wy + wh * .35, wh * .16, 0, TAU); c.fill(); c.fillStyle = '#0b1030'; c.beginPath(); c.arc(wx + ww * .76, wy + wh * .3, wh * .14, 0, TAU); c.fill(); for (let i = 0; i < 6; i++) { c.fillStyle = 'rgba(255,255,255,' + (.5 + .5 * Math.sin(T * 2 + i * 1.7)) + ')'; c.beginPath(); c.arc(wx + ww * (.1 + .09 * i), wy + wh * (.2 + .6 * ((i * 37) % 10) / 10), 1.3, 0, TAU); c.fill(); } }
      else { c.save(); rr(c, wx, wy, ww, wh, 6); c.clip(); cloud(c, wx + mod(T * 6, ww + 40) - 30, wy + wh * .45, .45); c.restore(); }
      c.strokeStyle = night ? '#475569' : '#fff'; c.lineWidth = 4; rr(c, wx, wy, ww, wh, 6); c.stroke(); c.beginPath(); c.moveTo(wx + ww / 2, wy); c.lineTo(wx + ww / 2, wy + wh); c.stroke();
      if (!night) { const bx = W * .06, bw = Math.min(90, W * .2), bh = (gy - top) * .5; c.fillStyle = '#b45309'; c.fillRect(bx, gy - 4 - bh, bw, bh); const cs = ['#ef4444', '#3b82f6', '#22c55e', '#f59e0b', '#a855f7']; for (let r = 0; r < 3; r++) { c.fillStyle = '#fef3c7'; c.fillRect(bx + 5, gy - 4 - bh + 5 + r * bh / 3, bw - 10, bh / 3 - 8); for (let i = 0; i < 6; i++) { c.fillStyle = cs[(i + r) % 5]; c.fillRect(bx + 8 + i * (bw - 16) / 6, gy - 4 - bh + 8 + r * bh / 3, (bw - 16) / 6 - 2, bh / 3 - 11); } } }
      return;
    }
    if (key === 'stairs') {
      c.fillStyle = '#e0e7ff'; c.fillRect(0, 0, W, H); const sw = 30 * s, sh = 18 * s, o = mod(sc * s * .5, sw), ax = W * .4;
      c.fillStyle = '#c7d2fe'; for (let i = 0; i < 4; i++) { rr(c, W * (.08 + .25 * i), top + 14 + i * 6, W * .12, (gy - top) * .28, 6); c.fill(); }
      c.beginPath(); c.moveTo(-10, H + 10); let px = ax - 12 * sw - o, py = gy + 12 * sh + o * sh / sw; c.lineTo(px, py); for (let i = -12; i < 26; i++) { c.lineTo(px + sw, py); px += sw; py -= sh; c.lineTo(px, py); } c.lineTo(W + 10, py); c.lineTo(W + 10, H + 10); c.closePath(); c.fillStyle = '#94a3b8'; c.fill(); c.strokeStyle = '#475569'; c.lineWidth = 2; c.stroke();
      return;
    }
    if (key === 'basket') {
      c.fillStyle = '#fef9c3'; c.fillRect(0, 0, W, gy); c.fillStyle = '#fbbf24'; c.fillRect(0, gy - 3, W, H - gy + 3); c.strokeStyle = 'rgba(146,64,14,.3)'; c.lineWidth = 1; for (let x = mod(-sc, 60) - 60; x < W + 60; x += 60) { c.beginPath(); c.moveTo(x, gy - 3); c.lineTo(x - 24, H); c.stroke(); }
      const span = W + 260, hx = mod(W * .8 - sc * .6, span) - 100, hy = top + (gy - top) * .3; c.fillStyle = '#64748b'; c.fillRect(hx + 30, hy - 10, 6, gy - hy + 10); c.fillStyle = '#fff'; c.strokeStyle = '#1f2937'; c.lineWidth = 2; rr(c, hx + 6, hy - 34, 34, 44, 3); c.fill(); c.stroke(); c.strokeStyle = '#ef4444'; c.lineWidth = 3; c.beginPath(); c.ellipse(hx - 8, hy + 4, 16, 4, 0, 0, TAU); c.stroke(); c.strokeStyle = 'rgba(100,116,139,.8)'; c.lineWidth = 1; for (let i = 0; i < 5; i++) { c.beginPath(); c.moveTo(hx - 22 + i * 7, hy + 6); c.lineTo(hx - 16 + i * 4, hy + 26); c.stroke(); }
      return;
    }
    const g = c.createLinearGradient(0, 0, 0, gy); g.addColorStop(0, '#7dd3fc'); g.addColorStop(1, '#e0f2fe'); c.fillStyle = g; c.fillRect(0, 0, W, gy);
    c.fillStyle = '#fde047'; c.beginPath(); c.arc(W * .86, top + 30, 18, 0, TAU); c.fill(); c.strokeStyle = 'rgba(253,224,71,.7)'; c.lineWidth = 3; for (let i = 0; i < 8; i++) { const a = i * TAU / 8 + T * .3; c.beginPath(); c.moveTo(W * .86 + Math.cos(a) * 23, top + 30 + Math.sin(a) * 23); c.lineTo(W * .86 + Math.cos(a) * 29, top + 30 + Math.sin(a) * 29); c.stroke(); }
    for (let i = 0; i < 3; i++) cloud(c, mod(i * (W * .45 + 40) - sc * .06 - T * 4, W + 160) - 80, top + 24 + i * 22, .6 + i * .12);
    c.fillStyle = '#86efac'; c.beginPath(); c.moveTo(0, gy); for (let x = 0; x <= W; x += 10) c.lineTo(x, gy - 26 - 18 * Math.sin((x + sc * .15) * .012) - 10 * Math.sin((x + sc * .15) * .031)); c.lineTo(W, gy); c.closePath(); c.fill();
    const k = clamp(s / 1.6, .6, 1.3), sp = 170 * k, n = Math.ceil(W / sp) + 2, o = mod(sc * .5, sp), base = Math.floor(sc * .5 / sp);
    for (let i = -1; i < n; i++) { const id = i + base, x = i * sp - o + 60; if (mod(id, 3) === 1) house(c, x, gy, k, ['#fde68a', '#fecaca', '#bfdbfe'][mod(Math.floor(id / 3), 3)]); else tree(c, x, gy, k * (.9 + .2 * mod(id, 2))); }
    c.fillStyle = key === 'soccer' ? '#4ade80' : '#a3e635'; c.fillRect(0, gy - 2, W, H - gy + 2);
    if (key === 'soccer') { c.fillStyle = 'rgba(255,255,255,.4)'; for (let x = mod(-sc, 120) - 120; x < W + 120; x += 120) { c.beginPath(); c.moveTo(x, gy - 2); c.lineTo(x + 50, gy - 2); c.lineTo(x + 30, H); c.lineTo(x - 30, H); c.closePath(); c.fill(); } }
    else { c.fillStyle = '#e7e5e4'; c.fillRect(0, gy + (H - gy) * .15, W, (H - gy) * .5); c.fillStyle = '#fff'; for (let x = mod(-sc, 70) - 70; x < W + 70; x += 70) c.fillRect(x, gy + (H - gy) * .38, 34, 3); }
  }

  // ---------- ステージ（ゲージ・アイコン・キャラクター） ----------
  function hudGeo(W) { const n = Math.max(1, tray.length), rows = n > 12 ? 2 : 1, cols = Math.ceil(n / rows), isz = clamp((W - 28) / cols - 5, 15, 34); return { rows, cols, isz, ih: rows * (isz + 6) + 4, x: 8, y: 8, w: W - 16, h: rows * (isz + 6) + 4 + 44 }; }
  function drawMain() {
    const { c, W, H } = fit(mc), key = st.ex, x = XD[key], hu = hudGeo(W), small = W < 460;
    const gy = Math.round(H * .84), top = hu.y + hu.h, tot = total(), bd = burned(), done = st.mode === 'done';
    const s = clamp((gy - top - 40) / 112, .55, 2.6);
    scene(c, W, H, key, gy, s, top);
    let ax = W * .4, ay = gy;
    if (key === 'rope' || key === 'study' || key === 'sleep') ax = W * .5; else if (key === 'clean') ax = W * .4 + Math.sin(ph * .22) * W * .12; else if (key === 'dodge') ax = W * .28;
    if (key === 'stairs') { const sw = 30 * s, sh = 18 * s, o = mod(sc * s * .5, sw); ay = gy + o * sh / sw; }
    const shadow = xx => { c.fillStyle = 'rgba(0,0,0,.14)'; c.beginPath(); c.ellipse(xx, ay + 2, 30 * s, 5 * s, 0, 0, TAU); c.fill(); };
    if (key !== 'swim' && key !== 'stairs') shadow(ax);
    if (key === 'dodge' && !done) {
      const bx = Math.min(W * .8, ax + 190 * s); shadow(bx); actor(c, key, ax, ay, s, ph, { noBall: true }); actor(c, key, bx, ay, s, ph + Math.PI, { noBall: true, flip: true, col: '#16a34a' });
      const u = mod((ph - Math.PI / 2) / Math.PI, 2), v = u < 1 ? u : 2 - u; ball(c, lerp(ax + 30 * s, bx - 30 * s, v), ay - 84 * s - Math.sin(Math.PI * v) * 34 * s, 8 * s, '#facc15', ph * 2, 'x');
    } else actor(c, key, ax, ay, s, ph, { cheer: done });
    actorPos = [ax, ay - 60 * s];
    // 上のパネル：食べ物アイコンとゲージ
    c.fillStyle = 'rgba(255,255,255,.93)'; rr(c, hu.x, hu.y, hu.w, hu.h, 14); c.fill();
    iconPos = []; const n = tray.length;
    for (let i = 0; i < n; i++) {
      const r = Math.floor(i / hu.cols), inRow = r === hu.rows - 1 ? n - hu.cols * (hu.rows - 1) : hu.cols, ci = i - r * hu.cols, cx = W / 2 + (ci - (inRow - 1) / 2) * (hu.isz + 5), cy = hu.y + 5 + hu.isz / 2 + r * (hu.isz + 6), R = hu.isz / 2;
      iconPos.push([cx, cy]); const k0 = i ? cum[i - 1] : 0, fr = clamp((bd - k0) / Math.max(1e-6, cum[i] - k0), 0, 1), lit = bd >= cum[i] - 1e-9 && st.mode !== 'idle';
      const la = litAt[tray[i].id], pu = lit && la != null ? Math.max(0, 1 - (T - la) / .6) : 0;
      c.save(); c.translate(cx, cy); c.scale(1 + pu * .35, 1 + pu * .35);
      if (lit) { c.shadowColor = '#f59e0b'; c.shadowBlur = 8 + pu * 14; c.fillStyle = '#fde68a'; } else c.fillStyle = '#f1f5f9';
      c.beginPath(); c.arc(0, 0, R, 0, TAU); c.fill(); c.shadowBlur = 0;
      emo(c, FD[tray[i].k].e, 0, 0, hu.isz * .62);
      if (!lit && fr > 0) { c.strokeStyle = '#f97316'; c.lineWidth = 3; c.beginPath(); c.arc(0, 0, R - 1.5, -Math.PI / 2, -Math.PI / 2 + TAU * fr); c.stroke(); }
      if (lit) { c.strokeStyle = '#f59e0b'; c.lineWidth = 2; c.beginPath(); c.arc(0, 0, R - 1, 0, TAU); c.stroke(); if (hu.isz >= 20) { c.fillStyle = '#16a34a'; c.beginPath(); c.arc(R * .7, R * .7, R * .36, 0, TAU); c.fill(); c.strokeStyle = '#fff'; c.lineWidth = 1.6; c.beginPath(); c.moveTo(R * .52, R * .7); c.lineTo(R * .66, R * .84); c.lineTo(R * .9, R * .56); c.stroke(); } }
      c.restore();
    }
    if (!n) txt(c, '食べ物をトレーにのせてね', W / 2, hu.y + 5 + hu.isz / 2, small ? 12 : 14, '#64748b', 'center');
    const gx = hu.x + 10, gyy = hu.y + hu.ih + 2, gw = hu.w - 20, gh = 15, rem = tot > 0 ? 1 - bd / tot : 0;
    c.fillStyle = '#e2e8f0'; rr(c, gx, gyy, gw, gh, gh / 2); c.fill();
    if (rem > 0) { const gg = c.createLinearGradient(gx, 0, gx + gw, 0); gg.addColorStop(0, '#f97316'); gg.addColorStop(1, '#facc15'); c.save(); rr(c, gx, gyy, gw, gh, gh / 2); c.clip(); c.fillStyle = gg; c.fillRect(gx, gyy, gw * rem, gh); c.fillStyle = 'rgba(255,255,255,.35)'; for (let xx = mod(T * 30, 22) - 22; xx < gw * rem; xx += 22) { c.beginPath(); c.moveTo(gx + xx, gyy + gh); c.lineTo(gx + xx + 8, gyy); c.lineTo(gx + xx + 14, gyy); c.lineTo(gx + xx + 6, gyy + gh); c.closePath(); c.fill(); } c.restore(); }
    gEdge = [gx + gw * rem, gyy + gh / 2];
    const fs = small ? 11.5 : 13, Tm = calc(tot, st.w, key);
    txt(c, '🔋 のこり ' + nf(Math.max(0, tot - bd)) + 'kcal（合計 ' + nf(tot) + 'kcal）', gx, gyy + gh + 13, fs, '#9a3412', 'left', 800, gw * .6);
    txt(c, '⏱ ' + fmin2(st.t) + ' ／ ' + fmin(Tm), gx + gw, gyy + gh + 13, fs, '#1e3a8a', 'right', 800, gw * .38);
    // エネルギーの粒（キャラクター → ゲージ）と紙ふぶき
    for (let i = parts.length - 1; i >= 0; i--) {
      const q = parts[i]; q.a += lastDt; if (q.a >= q.m) { parts.splice(i, 1); continue; } const p = q.a / q.m;
      if (q.t === 'spark') { const e = p * p, xx = lerp(q.x, gEdge[0], e) + Math.sin(p * 9 + q.r) * 8 * (1 - p), yy = lerp(q.y, gEdge[1], e); c.fillStyle = 'rgba(250,204,21,' + (1 - p * .4) + ')'; c.beginPath(); c.arc(xx, yy, 3.4 * (1 - p * .5), 0, TAU); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.arc(xx, yy, 1.2, 0, TAU); c.fill(); }
      else { q.vy += 380 * lastDt; q.x += q.vx * lastDt; q.y += q.vy * lastDt; c.save(); c.translate(q.x, q.y); c.rotate(q.r + p * 8); c.globalAlpha = 1 - p * p; c.fillStyle = q.col; c.fillRect(-4, -2.5, 8, 5); c.restore(); }
    }
    // ラベル
    pill(c, x.e + ' ' + x.n + '（' + x.m + 'メッツ）1分に' + nf(perMin(st.w, key), 1) + 'kcal', 8, H - 24, small ? 11 : 12.5, 'rgba(255,255,255,.92)', '#1e3a8a', 'left', W - 122);
    if (st.mode === 'idle' && tot > 0) { c.globalAlpha = .78 + .22 * Math.sin(T * 4); pill(c, '▶ スタートをおすと、ゲージがへっていきます', W / 2, top + 20, small ? 12 : 14, '#1d4ed8', '#fff', 'center', W - 30); c.globalAlpha = 1; }
    if (done) pill(c, '🎉 ' + fmin(Tm) + 'ぶんで、ぜんぶ使い切った！', W / 2, top + 20, small ? 13 : 16, '#16a34a', '#fff', 'center', W - 30);
    if (st.mode === 'run' && RATES[st.sp] > 1) pill(c, '⏩ ×' + RATES[st.sp], W - 10, top + 18, small ? 11 : 12.5, 'rgba(30,41,59,.8)', '#fff', 'right');
  }

  // ---------- レース ----------
  function raceGeo() { const W = rc.parentNode.getBoundingClientRect().width || 320, small = W < 480, lh = small ? 36 : 46; return { small, lh, head: 26, h: 26 + EX.length * lh + 6 }; }
  function sizeRace() { rc.style.height = raceGeo().h + 'px'; }
  function drawRace() {
    const g = raceGeo(), { c, W, H } = fit(rc), tot = total(), lw = g.small ? 86 : 168, x0 = lw + 20, x1 = W - (g.small ? 94 : 108), fs = g.small ? 10.5 : 12.5;
    c.clearRect(0, 0, W, H); const Ts = EX.map(e => calc(tot, st.w, e.k));
    txt(c, '⏱ ' + fmin2(rs.t), 10, 14, fs + 1.5, '#1e3a8a', 'left', 900); if (!g.small) txt(c, 'スタート', x0, 14, fs - 1, '#64748b', 'center'); txt(c, '🏁 ゴール', x1 + 16, 14, fs - 1, '#64748b', 'center');
    EX.forEach((e, i) => {
      const y = g.head + i * g.lh, Ti = Ts[i], p = tot > 0 ? clamp(rs.t / Ti, 0, 1) : 0, fin = tot > 0 && p >= 1 && (rs.on || rs.done), tw = g.small ? 60 : 78;
      c.fillStyle = e.k === st.ex ? '#dbeafe' : (i % 2 ? '#ecfdf5' : '#f7fee7'); rr(c, 4, y + 1, W - 8, g.lh - 2, 8); c.fill();
      txt(c, e.e + ' ' + (g.small ? e.s : e.n), 9, y + g.lh / 2, fs, '#0f172a', 'left', 800, lw + 2);
      c.strokeStyle = 'rgba(100,116,139,.35)'; c.lineWidth = 1; c.setLineDash([3, 4]); c.beginPath(); c.moveTo(x0, y + g.lh - 5); c.lineTo(x1 + 12, y + g.lh - 5); c.stroke(); c.setLineDash([]);
      c.fillStyle = '#94a3b8'; c.fillRect(x0 - 1, y + 4, 2, g.lh - 8);
      const q = (g.lh - 8) / 4; for (let j = 0; j < 4; j++) { c.fillStyle = j % 2 ? '#fff' : '#1f2937'; c.fillRect(x1 + 12, y + 4 + j * q, 4, q); c.fillStyle = j % 2 ? '#1f2937' : '#fff'; c.fillRect(x1 + 16, y + 4 + j * q, 4, q); }
      const sA = (g.lh - 7) / 108, xa = lerp(x0, x1, p);
      actor(c, e.k, xa + (e.k === 'sleep' ? 14 * sA : 0), y + g.lh - 5, sA * (e.k === 'sleep' ? .8 : e.k === 'study' ? .9 : 1), rs.T * PHS[e.k] * (rs.on ? 1 : .6) + i, { cheer: fin, prop: true });
      if (fin) { const rank = 1 + Ts.filter(v => v < Ti - 1e-9).length; txt(c, (rank <= 3 ? ['🥇', '🥈', '🥉'][rank - 1] : '') + fmin(Ti), W - 8, y + g.lh / 2, fs, '#166534', 'right', 900, tw); }
      else txt(c, tot > 0 ? fmin(Ti) : '—', W - 8, y + g.lh / 2, fs, '#64748b', 'right', 700, tw);
    });
  }

  // ---------- 画面の文字 ----------
  let toastUntil = -1;
  function toast(s, sec) { const el = $('skToast'); el.textContent = s; el.classList.add('show'); toastUntil = T + (sec || 1.8); }
  function ui() {
    const cn = counts(), tot = total(), x = XD[st.ex], Tm = calc(tot, st.w, st.ex), Ts = calc(tot, st.w, 'sleep');
    document.querySelectorAll('#skFoods .sk-fc').forEach(el => { const k = el.dataset.k, n = cn[k] || 0; el.classList.toggle('has', n > 0); el.querySelector('span').textContent = n; el.querySelector('.mi').disabled = !n; el.hidden = !(st.cat === 'all' || FD[k].cat === st.cat); });
    document.querySelectorAll('#skCat button').forEach(b => b.classList.toggle('on', b.dataset.c === st.cat));
    document.querySelectorAll('#skEx button').forEach(b => b.classList.toggle('on', b.dataset.k === st.ex));
    const names = Object.keys(cn).map(k => FD[k].e + (cn[k] > 1 ? '×' + cn[k] : '')).join(' ');
    $('skSub').textContent = tray.length ? names + '（' + tray.length + 'こ）' : 'まだ何ものっていません';
    $('skWv').textContent = st.w + 'kg'; $('skW').value = st.w;
    $('skC1').textContent = tot ? fmin(Tm) : '—'; $('skC1s').textContent = x.e + ' ' + x.n + '（' + x.m + 'メッツ）をつづけたとき';
    $('skC2').textContent = nf(perMin(st.w, st.ex), 1) + 'kcal'; $('skC2s').textContent = '体重' + st.w + 'kg・1時間で' + nf(perMin(st.w, st.ex) * 60, 1) + 'kcal';
    $('skC3').textContent = tot ? fmin(Ts) : '—'; $('skC3s').textContent = '運動しなくても、体は1時間に' + nf(perMin(st.w, 'sleep') * 60, 1) + 'kcal使っている（めやす）';
    const a = Math.round(tot / EER_HI * 100), b = Math.round(tot / EER_LO * 100); $('skC4').textContent = tot ? '約' + (a === b ? a : a + '〜' + b) + '%' : '—';
    $('skGo').textContent = st.mode === 'run' ? '⏹ とめる' : st.mode === 'done' ? '▶ もう一度' : '▶ スタート';
    $('skPause').textContent = st.paused ? '▶ つづける' : '⏸ 一時停止'; $('skSp').textContent = '⏩ 早送り ×' + RATES[st.sp];
    $('skRgo').textContent = rs.on ? '⏹ とめる' : '🏁 いっせいにスタート';
    const Tmax = Math.max.apply(null, EX.map(e => calc(tot, st.w, e.k)));
    document.querySelectorAll('#skList button').forEach(b => { const k = b.dataset.k, t = calc(tot, st.w, k); b.classList.toggle('on', k === st.ex); b.querySelector('.tm').textContent = tot ? fmin(t) : '—'; b.querySelector('i').style.width = (tot ? Math.max(2, t / Tmax * 100) : 0) + '%'; });
  }

  // ---------- うごかす ----------
  function resetRun(keep) { st.t = 0; st.lit = 0; litAt = {}; if (!keep || st.mode === 'done') st.mode = 'idle'; rs.on = false; rs.t = 0; rs.done = false; parts.length = 0; dirty = true; }
  function add(k, sx, quiet) { if (!FD[k]) return false; if (tray.length >= MAXN) { if (!quiet) toast('トレーがいっぱいです（' + MAXN + 'こまで）'); return false; } tray.push({ k, id: ++uid, a: 0, sx: sx == null ? 40 + RND() * 200 : sx, sp: RND() < .5 ? -1 : 1, x: 0, y: 0 }); recum(); resetRun(); return true; }
  function remove(k) { for (let i = tray.length - 1; i >= 0; i--) if (tray[i].k === k) { const it = tray.splice(i, 1)[0]; if (it.landed) gone.push({ k, x: it.x, y: it.y, a: 0 }); recum(); resetRun(); return true; } return false; }
  function clearTray() { tray.forEach(it => { if (it.landed) gone.push({ k: it.k, x: it.x, y: it.y, a: 0 }); }); tray = []; recum(); resetRun(); }
  function start() { if (!total()) { toast('さきに、食べ物をトレーにのせてね'); return; } st.t = 0; st.lit = 0; litAt = {}; st.mode = 'run'; st.paused = false; parts.length = 0; dirty = true; }
  function confetti(W, H) { const cs = ['#f43f5e', '#f59e0b', '#22c55e', '#3b82f6', '#a855f7', '#facc15']; for (let i = 0; i < 90; i++) parts.push({ t: 'conf', x: W * RND(), y: H * .35 + RND() * 30, vx: (RND() - .5) * 260, vy: -160 - RND() * 240, a: 0, m: 1.4 + RND() * .9, r: RND() * 6, col: cs[i % 6] }); }
  let sparkAcc = 0;
  function sim(dt) {
    T += dt; const run = st.mode === 'run', mul = run ? [1, 1.25, 1.5, 1.8][st.sp] : (st.mode === 'done' ? 1 : .8);
    ph += dt * PHS[st.ex] * mul; if (st.mode !== 'done') sc += dt * (SCR[st.ex] || 0) * mul;
    const tot = total(); if (shown !== tot) { shown += (tot - shown) * Math.min(1, dt * 7); if (Math.abs(tot - shown) < .6) shown = tot; $('skTot').textContent = nf(Math.round(shown)); }
    if (run) {
      const Tm = calc(tot, st.w, st.ex); st.t = Math.min(Tm, st.t + dt * RATES[st.sp]); const bd = burned();
      sparkAcc += dt * 9; while (sparkAcc >= 1) { sparkAcc -= 1; if (parts.length < 160) parts.push({ t: 'spark', x: actorPos[0] + (RND() - .5) * 24, y: actorPos[1] + (RND() - .5) * 30, a: 0, m: .7 + RND() * .3, r: RND() * 6 }); }
      let ln = 0; for (let i = 0; i < cum.length; i++) if (bd >= cum[i] - 1e-9) ln++;
      if (ln > st.lit) { for (let i = st.lit; i < ln; i++) { litAt[tray[i].id] = T; const p = iconPos[i]; if (p) for (let j = 0; j < 12; j++) { const a = j / 12 * TAU; parts.push({ t: 'conf', x: p[0], y: p[1], vx: Math.cos(a) * 110, vy: Math.sin(a) * 110 - 60, a: 0, m: .55, r: a, col: j % 2 ? '#f59e0b' : '#fde047' }); } } const f = FD[tray[ln - 1].k]; if (ln < cum.length) toast(f.e + ' ' + f.n + '（' + f.kcal + 'kcal）ぶんを使い切った！', 1.5); st.lit = ln; }
      if (st.t >= Tm - 1e-9) { st.mode = 'done'; st.doneAt = T; const r = mc.getBoundingClientRect(); confetti(r.width, r.height); $('skToast').classList.remove('show'); toastUntil = -1; dirty = true; }
    }
    rs.T += dt;
    if (rs.on) { const Ts = EX.map(e => calc(tot, st.w, e.k)), mx = Math.max.apply(null, Ts), mn = Math.min.apply(null, Ts); rs.t += dt * (rs.t < mn ? mn / 3.5 : mx / 11); if (rs.t >= mx) { rs.t = mx; rs.on = false; rs.done = true; dirty = true; } }
    if (toastUntil >= 0 && T > toastUntil) { $('skToast').classList.remove('show'); toastUntil = -1; }
  }
  function drawAll(force, dt) {
    if (force || onScreen(tc)) drawTray(dt);
    if (force || onScreen(mc)) drawMain();
    if (force || onScreen(rc)) drawRace();
    if (dirty) { ui(); dirty = false; }
  }
  let tPrev = performance.now();
  function loop(now) { const dt = Math.min(.05, (now - tPrev) / 1000); tPrev = now; lastDt = st.paused ? 0 : dt; if (!st.paused) sim(dt); drawAll(false, lastDt); requestAnimationFrame(loop); }

  // ---------- 部品を作る ----------
  $('skCat').innerHTML = CATS.map(c => '<button type="button" data-c="' + c[0] + '">' + c[1] + '</button>').join('');
  $('skFoods').innerHTML = FOODS.map(f => '<div class="sk-fc" data-k="' + f.k + '"><button type="button" class="sk-add" aria-label="' + f.n + 'をのせる（' + f.kcal + 'kcal）"><i class="e" style="font-style:normal">' + f.e + '</i><b>' + f.n + '</b><small>' + f.u + '</small><em>' + f.kcal + 'kcal</em></button><div class="sk-q"><button type="button" class="mi" aria-label="' + f.n + 'を1つへらす">−</button><span>0</span><button type="button" class="pl" aria-label="' + f.n + 'を1つふやす">＋</button></div></div>').join('');
  $('skEx').innerHTML = EX.map(e => '<button type="button" data-k="' + e.k + '">' + e.e + ' ' + e.n + '</button>').join('');
  $('skList').innerHTML = EX.map(e => '<button type="button" data-k="' + e.k + '"><span class="nm">' + e.e + ' ' + e.n + '</span><span class="bar"><i></i></span><span class="tm"></span></button>').join('');

  // ---------- 操作 ----------
  $('skFoods').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const k = b.closest('.sk-fc').dataset.k; if (b.classList.contains('mi')) remove(k); else { const r = b.getBoundingClientRect(), t = tc.getBoundingClientRect(); add(k, r.left + r.width / 2 - t.left); } });
  $('skCat').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.cat = b.dataset.c; dirty = true; } });
  $('skPre').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; clearTray(); const t = tc.getBoundingClientRect(); PRE[b.dataset.p].forEach((k, i) => { if (add(k, t.width * (.2 + .2 * i), true)) tray[tray.length - 1].a = -i * .16; }); });
  $('skClear').addEventListener('click', clearTray);
  $('skW').addEventListener('input', e => { st.w = clamp(Math.round(+e.target.value), WMIN, WMAX); resetRun(true); });
  function setEx(k) { if (!XD[k] || k === st.ex) return; st.ex = k; resetRun(true); }
  $('skEx').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setEx(b.dataset.k); });
  $('skList').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setEx(b.dataset.k); });
  $('skGo').addEventListener('click', () => { if (st.mode === 'run') { st.mode = 'idle'; st.t = 0; st.lit = 0; litAt = {}; dirty = true; } else start(); });
  $('skPause').addEventListener('click', () => { st.paused = !st.paused; tPrev = performance.now(); ui(); });
  $('skSp').addEventListener('click', () => { st.sp = (st.sp + 1) % RATES.length; dirty = true; if (st.paused) ui(); });
  $('skReset').addEventListener('click', () => { resetRun(); st.paused = false; });
  $('skRgo').addEventListener('click', () => { if (rs.on) { rs.on = false; rs.t = 0; rs.done = false; } else { if (!total()) { toast('さきに、食べ物をトレーにのせてね'); return; } rs.t = 0; rs.done = false; rs.on = true; st.paused = false; } dirty = true; });
  $('skRreset').addEventListener('click', () => { rs.on = false; rs.t = 0; rs.done = false; dirty = true; });
  $('skFs').addEventListener('click', () => { const el = $('skStage'); if (document.fullscreenElement) document.exitFullscreen && document.exitFullscreen(); else if (el.requestFullscreen) el.requestFullscreen().catch(() => {}); else if (el.webkitRequestFullscreen) el.webkitRequestFullscreen(); });
  document.addEventListener('fullscreenchange', () => { $('skFs').textContent = document.fullscreenElement ? '✕ もどる' : '⛶ 全画面'; });
  function setTop() { const hd = document.querySelector('.site-header'); document.documentElement.style.setProperty('--sk-top', ((hd ? hd.offsetHeight : 56) + 6) + 'px'); sizeRace(); }
  setTop(); window.addEventListener('resize', setTop);

  // ---------- シェア ----------
  function shareText() {
    const cn = counts(), tot = total(), x = XD[st.ex], names = Object.keys(cn).map(k => FD[k].e + FD[k].n + (cn[k] > 1 ? '×' + cn[k] : '')).join('・');
    if (!tot) return '🍙食べ物のエネルギーは、運動何分ぶん？ トレーにのせてたしかめよう';
    return `${names}（合計${nf(tot)}kcal）のエネルギーは、体重${st.w}kgの人の${x.n}約${fmin(calc(tot, st.w, st.ex))}ぶん。ねているだけでも約${fmin(calc(tot, st.w, 'sleep'))}で同じだけ使います。食べ物は体を動かす大事な燃料！`;
  }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); toast('コピーしました', 1.6); } catch (e) { toast('コピーできませんでした', 1.6); } });

  // ---------- はじめる ----------
  add('onigiri', 80, true); add('milk', 200, true); tray[1].a = -.25;
  ui(); drawAll(true, 0);
  requestAnimationFrame(loop);
  function snap() { tray.forEach(it => { if (it.a < 2) it.a = 2; }); shown = total(); $('skTot').textContent = nf(shown); gone.length = 0; drawTray(0); pops.length = 0; tparts.length = 0; }
  window.__t = {
    step(sec) { const n = Math.max(1, Math.round(sec * 60)); for (let i = 0; i < n; i++) { lastDt = sec / n; sim(sec / n); drawTray(sec / n); drawMain(); } lastDt = 0; dirty = true; drawAll(true, 0); lastDt = 1 / 60; },
    set(o) {
      o = o || {};
      if (o.foods != null) { tray = []; gone.length = 0; Object.keys(o.foods).forEach(k => { for (let i = 0; i < Math.max(0, Math.round(+o.foods[k])); i++) add(k, null, true); }); recum(); resetRun(); }
      if (o.add != null) add(o.add, null, true);
      if (o.remove != null) remove(o.remove);
      if (o.w != null) { st.w = clamp(Math.round(+o.w), WMIN, WMAX); resetRun(true); }
      if (o.ex != null && XD[o.ex]) { st.ex = o.ex; resetRun(true); }
      if (o.cat != null) st.cat = o.cat;
      if (o.speed != null) { const i = RATES.indexOf(+o.speed); st.sp = i >= 0 ? i : clamp(Math.round(+o.speed), 0, RATES.length - 1); }
      if (o.run === true) start(); else if (o.run === false) resetRun();
      if (o.t != null) { const Tm = calc(total(), st.w, st.ex); st.t = clamp(+o.t, 0, Tm || 0); st.mode = total() > 0 && st.t >= Tm ? 'done' : 'run'; st.lit = 0; const bd = burned(); for (let i = 0; i < cum.length; i++) if (bd >= cum[i] - 1e-9) st.lit++; }
      if (o.race === true) { rs.on = true; rs.t = 0; rs.done = false; } else if (o.race === false) { rs.on = false; rs.t = 0; rs.done = false; }
      if (o.raceT != null) rs.t = Math.max(0, +o.raceT);
      if (o.paused != null) st.paused = !!o.paused;
      if (o.snap !== false) snap();
      dirty = true; lastDt = 0; drawAll(true, 0); lastDt = 1 / 60;
    },
    get s() {
      const tot = total(), bd = burned();
      return { foods: counts(), order: tray.map(i => i.k), total: tot, shown: Math.round(shown), w: st.w, ex: st.ex, mets: XD[st.ex].m, mode: st.mode, paused: st.paused, t: st.t, speed: RATES[st.sp], burned: bd, remain: tot - bd, lit: st.lit,
        minutes: calc(tot, st.w, st.ex), sleepMinutes: calc(tot, st.w, 'sleep'), kcalPerMin: perMin(st.w, st.ex), race: { on: rs.on, t: rs.t, done: rs.done }, toast: toastUntil >= 0 ? $('skToast').textContent : '', particles: parts.length, share: shareText() };
    },
    calc,
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


SHORT = {"basket": "バスケ", "dodge": "ドッジボール", "stairs": "階段", "study": "勉強"}


def build():
    url = f"{BASE}/sims/{SLUG}/"
    js = (JS.replace("__FOODS__", json.dumps([dict(k=f["k"], e=f["e"], n=f["n"], u=f["u"], cat=f["cat"], kcal=f["kcal"]) for f in FOODS], ensure_ascii=False))
          .replace("__EX__", json.dumps([dict(k=k, e=e, n=n, s=SHORT.get(k, n), m=m, code=code) for k, e, n, m, code, _ in EX], ensure_ascii=False))
          .replace("__CATS__", json.dumps(CATS, ensure_ascii=False)))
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
    <p class="sk-note" style="font-weight:400">{esc(NOTE)}</p>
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
    for f in FOODS: print(f"  {f['e']} {f['n']} {f['kcal']}kcal")
    for kcal, w, k in ((FD["onigiri"]["kcal"], 30, "walk"), (FD["onigiri"]["kcal"], 30, "jog"), (FD["curry"]["kcal"], 40, "swim"), (FD["cake"]["kcal"], 30, "sleep")):
        print(f"  calc({kcal}, {w}, '{k}') = {calc(kcal, w, k):.2f} 分")
