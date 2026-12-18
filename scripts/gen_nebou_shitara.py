# -*- coding: utf-8 -*-
"""ねぼうしたらどうする？シミュレーター（2026-12-18・リクエスト「ネボをするな」「ネボをしたらどうする？」）
   sims/nebou-shitara/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_nebou_shitara.py
   ① 起きた時刻・家を出る時刻・学校（会社）まで歩く時間・朝のしたく（分数は自分で入れる）→ 間に合うか／何をけずれば間に合うか。
      歩く・はや歩き・走るで、着く時刻がどう変わるか。時計が回り、キャラがしたくをして走る Canvas アニメ。
   ② 年れい別のすいみん時間（厚生労働省「健康づくりのための睡眠ガイド2023」）から、起きたい時刻 → ねる時刻を逆算。
   ③ ねぼうしたとき、まずやること（しからない・こわがらせない）。
   ※ 出どころのある数字は SRC（すいみん時間・歩く速さ／走る速さ・交通事故の数字）。REFS の資料を開いて確かめたもの。
   ※ それ以外（はじめの時刻、したくの分数、ねつくまでの時間、アニメの長さなど）は、このページで決めた設定（めやす）＝ K。
   ※ sims/sleep-debt（睡眠負債の計算）・sims/seimei-suimin（一生で寝る時間）とは別。こちらは「朝、間に合うか」と「ねる時刻の逆算」。"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "nebou-shitara"
NAME = "ねぼうしたらどうする？シミュレーター"
CAT = "学生・勉強"
REQS = ["ネボをするな", "ネボをしたらどうする？"]   # 読者のリクエスト（2件・原文のまま）

# ---------- 出どころのある数字（REFS を見て確かめたもの） ----------
SRC = dict(
    # 厚生労働省 健康づくりサポートネット「生活活動のメッツ表」「運動のメッツ表」（m/分）
    V_SLOW=53,     # ゆっくりした歩行（平地、遅い＝53m/分）
    V_WALK=67,     # 普通歩行（平地、67m/分）
    V_MID=(75, 85),  # 歩行（平地、75〜85m/分、ほどほどの速さ、散歩など）
    V_FAST=93,     # やや速歩（平地、やや速めに＝93m/分）
    V_VFAST=107,   # かなり速歩（平地、速く＝107m/分）
    V_RUN=(134, 139, 161, 188),   # ランニング（134・139・161・188m/分）
    # 厚生労働省「健康づくりのための睡眠ガイド2023」（時間）
    SLEEP=[
        dict(k="b1", n="1〜2歳", lo=11, hi=14),
        dict(k="b3", n="3〜5歳", lo=10, hi=13),
        dict(k="es", n="小学生", lo=9, hi=12),
        dict(k="jh", n="中学・高校生", lo=8, hi=10),
        dict(k="ad", n="おとな", lo=6, hi=8),
    ],
    SCREEN_H=2, MOVE_MIN=60,   # 小・中・高校生：スクリーンタイム2時間以下、1日60分以上からだを動かす（同ガイド）
    # 政府広報オンライン（警察庁の分析。令和3〜7年）
    ACC_TOTAL=1842,   # 歩行中の小学生の死者・重傷者（5年間）
)

# ---------- このページで決めた設定（めやす） ----------
K = dict(
    W0=7 * 60 + 30, L0=7 * 60 + 50, T0=15,   # 設定：はじめの「起きた時刻」「家を出る時刻」「歩いてかかる時間（分）」
    VW0=SRC["V_WALK"], VR0=SRC["V_RUN"][0], VF=SRC["V_FAST"],   # 速さのはじめの数字（メッツ表の数字）
    VWMIN=30, VWMAX=130, VRMIN=60, VRMAX=400, TMIN=1, TMAX=120, MMAX=90,   # 設定：入れられるはんい
    TASKS=[   # 設定：したくの名前と、はじめの分数（自分の時間に直して使う）。keep＝けずる提案に入れないもの
        dict(e="👕", n="着がえ", m=5, keep=1),
        dict(e="🍚", n="朝ごはん", m=15, keep=1),
        dict(e="🚽", n="トイレ", m=3, keep=1),
        dict(e="🪥", n="歯みがき", m=3, keep=0),
        dict(e="💧", n="顔をあらう", m=2, keep=0),
        dict(e="💇", n="かみをとかす", m=2, keep=0),
        dict(e="🎒", n="もちものチェック", m=3, keep=0),
        dict(e="✏️", n="そのほか", m=0, keep=0),
    ],
    WSP=[dict(v=SRC["V_SLOW"], n="ゆっくり"), dict(v=SRC["V_WALK"], n="ふつう"), dict(v=SRC["V_FAST"], n="やや速歩"), dict(v=SRC["V_VFAST"], n="かなり速歩")],
    RSP=[dict(v=v, n="ランニング") for v in SRC["V_RUN"]],
    DUR=10,           # 設定：アニメの長さ（秒）
    GROUPS=[g for g in SRC["SLEEP"] if g["k"] in ("es", "jh", "ad")],   # ②でえらべる年れい
    BW0=6 * 60 + 30,  # 設定：②のはじめの「起きたい時刻」
    FALL0=15, FALLMAX=90,   # 設定：ふとんに入ってから、ねむるまでの時間（分）と上限
)


def ft(m):
    s = round(m * 60) % 86400
    h, mi, se = s // 3600, s % 3600 // 60, s % 60
    return f"{h}:{mi:02d}" + (f":{se:02d}" if se else "")
def fm(x):
    r = round(x * 10) / 10
    return str(int(r)) if r == int(r) else f"{r:.1f}"
def travel(walk_min, vw, v): return walk_min * vw / v
def kmh(v): return v * 60 / 1000


# ---------- はじめの数字での計算（本文用。JS と同じ式） ----------
TS = K["TASKS"]
PREP = sum(t["m"] for t in TS)                          # 33分
READY = K["W0"] + PREP                                   # 8:03
DEAD = K["L0"] + K["T0"]                                 # 8:05（いつも着く時刻）
DIST = K["T0"] * K["VW0"]                                # 1,005m
T_FAST, T_RUN = travel(K["T0"], K["VW0"], K["VF"]), travel(K["T0"], K["VW0"], K["VR0"])
LATE_W, LATE_F, LATE_R = READY + K["T0"] - DEAD, READY + T_FAST - DEAD, READY + T_RUN - DEAD
WAKE_OK = K["L0"] - PREP                                 # 7:17
CUTTABLE = sum(t["m"] for t in TS if not t["keep"])     # 10分
ES, JH, AD = (next(g for g in SRC["SLEEP"] if g["k"] == k) for k in ("es", "jh", "ad"))

TITLE = "ねぼうしたらどうする？シミュレーター｜間に合う？何をけずる？歩く・走るで着く時刻とねる時刻の逆算｜シミュラボ"
DESC = ("ねぼうした朝、学校や会社に間に合うかを計算する無料シミュレーター。起きた時刻・家を出る時刻・歩いてかかる時間・朝のしたく（分数は自分で入力）を入れると、"
        "何をけずれば間に合うか、歩く・はや歩き・走るで着く時刻がどう変わるかを、時計とキャラクターのアニメで見せます。"
        "厚生労働省「健康づくりのための睡眠ガイド2023」のすいみん時間から、ねる時刻の逆算もできます。")
OG_T = "ねぼうしたら\nどうする？"
OG_D = "起きた時刻としたくの時間を入れると、間に合うか・何をけずればいいかがわかる。ねる時刻の逆算つき。"
H1 = "ねぼうしたら<br>どうする？"
LEAD = ("ねぼうは、だれにでも あります。まず、おちついて 時間を 見てみましょう。起きた時刻と、朝の したくの 時間を 入れると、"
        "間に合うか、何を けずれば 間に合うかが わかります。下には、ねぼうしにくくなる「ねる時刻」の 計算と、ねぼうした ときに まず やる ことも あります。")
NOTE = ("💌 このシミュレーターは、「" + "」「".join(REQS) + "」というリクエストから生まれました。リクエストの「ネボ」は「ねぼう（寝坊）」のことだと考えて作っています。"
        "すいみん時間・歩く速さと走る速さ・交通事故の数字は、国の機関のページで確かめたものです。"
        "したくの分数や、はじめに入っている時刻は、このページで決めた設定（めやす）なので、自分の数字に直して使ってください（くわしくは下の解説と参考資料）。")


def speed_table():
    rows = [
        ("ゆっくりした歩行（遅い）", f"{SRC['V_SLOW']}m", SRC["V_SLOW"]),
        ("普通歩行", f"{SRC['V_WALK']}m", SRC["V_WALK"]),
        ("やや速歩（やや速めに）", f"{SRC['V_FAST']}m", SRC["V_FAST"]),
        ("かなり速歩（速く）", f"{SRC['V_VFAST']}m", SRC["V_VFAST"]),
    ] + [("ランニング", f"{v}m", v) for v in SRC["V_RUN"]]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{kmh(v):.2f}km</td><td>{fm(travel(K['T0'], K['VW0'], v))}分</td></tr>" for a, b, v in rows)
    return ('<div class="tbl-scroll"><table><thead><tr><th>メッツ表の書き方</th><th>1分に進むきょり</th><th>1時間に進むきょり（計算）</th>'
            f'<th>{DIST:,}mの道にかかる時間（計算）</th></tr></thead><tbody>{body}</tbody></table></div>')


def sleep_table():
    rows = "".join(f"<tr><td>{g['n']}</td><td>{g['lo']}〜{g['hi']}時間</td></tr>" for g in SRC["SLEEP"][:4])
    rows += f"<tr><td>おとな</td><td>6時間以上（おおよそ{AD['lo']}〜{AD['hi']}時間が適正）</td></tr>"
    rows += "<tr><td>高齢の人</td><td>ふとんの中にいる時間（床上時間）が8時間以上にならないことをめやすに</td></tr>"
    return f'<div class="tbl-scroll"><table><thead><tr><th>年れい</th><th>すいみん時間のめやす（睡眠ガイド2023）</th></tr></thead><tbody>{rows}</tbody></table></div>'


def bed_table():
    rows = ""
    for w in (6 * 60, 6 * 60 + 30, 7 * 60):
        rows += f"<tr><td>{ft(w)}</td>" + "".join(f"<td>{ft(w - g['hi'] * 60)}〜{ft(w - g['lo'] * 60)}</td>" for g in (ES, JH, AD)) + "</tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>起きたい時刻（設定）</th>'
            + "".join(f"<th>{g['n']}（{g['lo']}〜{g['hi']}時間）</th>" for g in (ES, JH, AD))
            + f"</tr></thead><tbody>{rows}</tbody></table></div>")


def const_table():
    rows = [
        ("歩く速さのはじめの数字", f"1分に{SRC['V_WALK']}m（普通歩行）", "厚生労働省 健康づくりサポートネット「生活活動のメッツ表」"),
        ("はや歩きの速さ", f"1分に{SRC['V_FAST']}m（やや速歩）", "同じ表"),
        ("走る速さのはじめの数字", f"1分に{SRC['V_RUN'][0]}m（ランニング）", "同「運動のメッツ表」"),
        ("すいみん時間（小学生）", f"{ES['lo']}〜{ES['hi']}時間", "厚生労働省「健康づくりのための睡眠ガイド2023」"),
        ("すいみん時間（中学・高校生）", f"{JH['lo']}〜{JH['hi']}時間", "同じ資料"),
        ("すいみん時間（おとな）", f"6時間以上（おおよそ{AD['lo']}〜{AD['hi']}時間が適正）", "同じ資料"),
        ("学校までの道のり", "歩いてかかる時間×歩く速さ", "計算"),
        ("走ってかかる時間", "道のり÷走る速さ", "計算"),
        ("はじめの時刻", f"起きた {ft(K['W0'])}・家を出る {ft(K['L0'])}・歩いて{K['T0']}分", "設定（めやす）"),
        ("したくの分数", "・".join(f"{t['n']}{t['m']}分" for t in TS if t["m"]), "設定（めやす）。自分の時間に直す"),
        ("けずる提案に入れないしたく", "・".join(t["n"] for t in TS if t["keep"]), "設定（朝ごはんは睡眠ガイド2023で大切とされている）"),
        ("ねつくまでの時間", f"{K['FALL0']}分（0〜{K['FALLMAX']}分で変えられる）", "設定（めやす）"),
        ("アニメの長さ", f"{K['DUR']}秒", "設定（めやす）"),
    ]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return f'<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>数字</th><th>出どころ</th></tr></thead><tbody>{body}</tbody></table></div>'


FAQ = [
    ("ねぼうしたとき、まず何をすればいいですか？",
     "あわてて外へ飛び出さず、まず時計を見て、おうちの人に伝えましょう。おくれそうなら、学校や会社に連絡します（子どもは、大人にたのんでかまいません）。"
     "そのあと、けずれるしたくを決めて、道では、わたる前にかならず止まって右と左を見ます。おくれて着いても、「おくれました」と言えば大丈夫です。"),
    ("走ると、歩くより何分早く着きますか？",
     f"道のりと速さで決まります。歩いて{K['T0']}分の道（1分に{SRC['V_WALK']}mで歩くと{DIST:,}m）を、1分に{SRC['V_RUN'][0]}mで走りつづけると{fm(T_RUN)}分で、{fm(K['T0'] - T_RUN)}分早く着きます。"
     "ただし、信号を待つ時間や、とちゅうでつかれて歩く時間は、計算に入れていません。走りつづけるのは大変なので、めやすです。"),
    ("朝ごはんをぬけば、間に合いますか？",
     "計算の上では、ぬいた分だけ早く出られます。でも、このページの「けずる提案」には、朝ごはん・着がえ・トイレを入れていません。"
     "厚生労働省の睡眠ガイド2023には、朝食をぬかないことは、早寝・早起きの習慣を保つうえで重要だと書かれています。朝ごはんをぬくより、おくれると連絡するほうをおすすめします。"),
    ("小学生は、何時間ねるといいですか？",
     f"厚生労働省「健康づくりのための睡眠ガイド2023」は、小学生は{ES['lo']}〜{ES['hi']}時間、中学・高校生は{JH['lo']}〜{JH['hi']}時間を参考に、すいみん時間を確保することをすすめています。"
     f"朝{ft(6 * 60 + 30)}に起きる小学生なら、{ft(6 * 60 + 30 - ES['lo'] * 60)}までにねむると{ES['lo']}時間です。必要な時間は人によってちがいます。"),
    ("歩く速さ・走る速さの数字は、どこから来ていますか？",
     f"厚生労働省のサイト「健康づくりサポートネット」にある「生活活動のメッツ表」「運動のメッツ表」の数字です（普通歩行は1分に{SRC['V_WALK']}m、ランニングは1分に{SRC['V_RUN'][0]}mなど）。"
     "運動の強さをまとめた表の数字で、子どもの速さをはかったものではありません。自分の速さを知っている人は、数字を入れかえてください。"),
    ("毎日のように朝起きられないときは、どうすればいいですか？",
     "なまけているとはかぎりません。睡眠ガイド2023には、思春期が始まるころから、体のリズムがおそいほうへずれて、朝起きるのがむずかしくなる傾向があると書かれています。"
     "つらい日がつづくときは、ひとりでなやまず、おうちの人や学校の先生、お医者さんに相談してください。このページは、病気の診断や治療の助言をするものではありません。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "たし算・ひき算と「道のり÷速さ」の計算は正確です。ただし、信号待ち・坂道・つかれ・くつをはく時間などは入れていません。"
     "したくの分数も、日によって変わります。「だいたいこのくらい」のめやすとして使ってください。"),
]
REL = [("sleep-debt", "😴", "睡眠負債シミュレーター"), ("seimei-suimin", "🛏️", "一生で寝てる時間シミュレーター"),
       ("caffeine", "☕", "カフェイン残量シミュレーター"), ("jikan-keisan", "⏱️", "時間計算機（経過時間）"),
       ("run-pace", "🏃", "ランニング目標ペース計算"), ("mainichi-ippo", "👣", "毎日いっぽシミュレーター")]

QUIZ = [
    (f"問1　歩いて{K['T0']}分の道を、歩く速さの2倍で走りつづけると、何分で着く？",
     f"<b>{fm(K['T0'] / 2)}分</b>。同じ道のりなら、速さが2倍になると、時間は半分です。{K['T0']}÷2＝{fm(K['T0'] / 2)}。"),
    (f"問2　朝{ft(6 * 60 + 30)}に起きたい小学生が、{ES['lo']}時間ねむるには、何時までにねむればいい？",
     f"<b>{ft(6 * 60 + 30 - ES['lo'] * 60)}</b>。{ft(6 * 60 + 30)}から{ES['lo']}時間もどります。ふとんに入るのは、ねつくまでの時間ぶん、もう少し早くします。"),
    (f"問3　したくの合計が{PREP}分で、家を出る時刻が{ft(K['L0'])}。ぜんぶやって間に合うには、何時までに起きればいい？",
     f"<b>{ft(WAKE_OK)}</b>。{ft(K['L0'])}から{PREP}分もどります。"),
]

ARTICLE = f"""
<h2>こたえ：ねぼうしたら、まず時計を見て、大人に伝える。走るのは、そのあと</h2>
<p>ねぼうした朝に大事なのは、<b>あわてて飛び出さないこと</b>です。このページでは、次の3つがわかります。</p>
<ul>
<li><b>間に合うか</b>：起きた時刻に、したくの時間と、学校（会社）までの時間をたして、いつも着く時刻とくらべます。</li>
<li><b>何をけずれば間に合うか</b>：たりない分数を出して、けずりやすいしたくの中から、いちばん少なくてすむ組み合わせを出します。</li>
<li><b>走るとどのくらい早いか</b>：歩いて{K['T0']}分の道（{DIST:,}m）なら、1分に{SRC['V_RUN'][0]}mで走りつづけると{fm(T_RUN)}分。早くなるのは{fm(K['T0'] - T_RUN)}分です。</li>
</ul>
<p>はじめに入っている数字（{ft(K['W0'])}に起きる・{ft(K['L0'])}に家を出る・歩いて{K['T0']}分・したく{PREP}分）では、歩くと{fm(LATE_W)}分おくれ、走りつづけても{fm(LATE_R)}分おくれます。
走るだけでは、とりもどせないことが多いのです。だから、<b>したくを少しけずるか、おくれると連絡する</b>ほうが、たしかです。</p>

<h2>あそび方</h2>
<ol>
<li><b>時刻を入れる</b>：起きた時刻、いつも家を出る時刻、学校（会社）までふだん歩いてかかる時間を入れます。</li>
<li><b>したくの分数を入れる</b>：着がえ・朝ごはん・歯みがきなどの分数を、自分の時間に直します。やらないものは、チェックをはずします。</li>
<li><b>行き方をえらぶ</b>：「あるく」「はや歩き」「はしる」をえらぶと、着く時刻が変わります。</li>
<li><b>「▶ あさを スタート」をおす</b>：時計が回り、キャラクターがしたくをして、学校へ向かいます。</li>
<li><b>ねる時刻を計算する</b>：②で、年れいと起きたい時刻を入れると、ねる時刻のめやすが出ます。</li>
</ol>

<h2>計算のしかた</h2>
<ul>
<li><b>したくが終わる時刻</b>＝起きた時刻＋したくの合計</li>
<li><b>いつも着く時刻</b>＝いつも家を出る時刻＋ふだん歩いてかかる時間</li>
<li><b>学校までの道のり</b>＝ふだん歩いてかかる時間×歩く速さ</li>
<li><b>走ってかかる時間</b>＝道のり÷走る速さ</li>
<li><b>着く時刻</b>＝したくが終わる時刻＋かかる時間。いつも着く時刻よりおそければ「おくれ」、早ければ「よゆう」です。</li>
</ul>
<p>はじめの数字なら、したくが終わるのは {ft(K['W0'])}＋{PREP}分＝{ft(READY)}。いつも着く時刻は {ft(K['L0'])}＋{K['T0']}分＝{ft(DEAD)}。
歩くと {ft(READY + K['T0'])}、はや歩きで {ft(READY + T_FAST)}、走ると {ft(READY + T_RUN)} に着きます。
ぜんぶのしたくをして、歩いて間に合うには、{ft(K['L0'])}から{PREP}分もどって、<b>{ft(WAKE_OK)}</b>までに起きる計算です。</p>

<h2>歩く速さと走る速さ（出どころのある数字）</h2>
<p>速さのはじめの数字は、厚生労働省のサイト「健康づくりサポートネット」の「生活活動のメッツ表」「運動のメッツ表」にある数字です。メッツ表は、運動の強さをまとめた表で、その中に速さが書かれています。</p>
{speed_table()}
<p>右の2つの列は、このページで計算した数字です。メッツ表の数字は、子どもの速さをはかったものではありません。体の大きさや年れいで、速さは変わります。
自分の速さを知りたいときは、きょりのわかっている道（たとえば学校の100mのコース）を歩いて、かかった時間をはかってみてください。100m÷かかった分数が、1分に進むきょりです。</p>
<p>また、走りつづけるのは大変です。信号で止まる時間も、この計算には入っていません。「走れば間に合う」と出ても、ぎりぎりのときは、おくれると思っておくほうが安全です。</p>

<h2>ねぼうしないために：年れいべつの、すいみん時間</h2>
<p>厚生労働省の「健康づくりのための睡眠ガイド2023」（令和6年2月）には、年れいごとのすいみん時間のめやすが書かれています。</p>
{sleep_table()}
<p>1〜2歳と3〜5歳の数字は、同じガイドの中で、アメリカの睡眠医学会がすすめる時間として紹介されているものです。小さい子は昼寝もします。
高校生までは、おとなより長いすいみんが必要だと書かれています。必要な時間は、人によってもちがいます。</p>
<p>このガイドは、小学生からは、<b>早起きの習慣を保ったうえで、すいみん時間から逆算して、夜ねる時刻を決める</b>ことをすすめています。②の計算は、この考え方をそのまま使っています。</p>
{bed_table()}
<p>表は「ねむる時刻」です。ふとんに入ってからねむるまでの時間ぶん、早くふとんに入ります（②では、その時間を自分で入れられます）。</p>

<h2>ねぼうしにくくなる生活（睡眠ガイド2023に書かれていること）</h2>
<ul>
<li><b>朝は、太陽の光をあびる</b>：小学生からは、登校のときや学校で、日光を十分にあびましょう、と書かれています。</li>
<li><b>休みの日も、ふだんと同じ時間に起きる</b>：休みの日におそくまでねると、午前中に日光をあびられず、体のリズムがおそいほうへずれやすくなります。</li>
<li><b>朝ごはんを食べる</b>：朝ごはんをぬく習慣は、体のリズムがおそくなることにつながると報告されています。</li>
<li><b>昼は体を動かす</b>：小・中・高校生は、1日{SRC['MOVE_MIN']}分以上からだを動かし、テレビ・ゲーム・スマホなどの時間（スクリーンタイム）は{SRC['SCREEN_H']}時間以下にすることがすすめられています。ねる直前のはげしい運動は、ひかえます。</li>
<li><b>スマホやゲーム機は、寝室に持ちこまない</b>：電源を切って、別の部屋におきましょう、と書かれています。ねころんで使うと、画面が目に近くなり、ねつきが悪くなることにつながります。</li>
</ul>
<p>ぜんぶを一度にやらなくても、大丈夫です。できそうなものを1つだけ、えらんでみてください。</p>

<h2>ねぼうは、なまけているからとは、かぎらない</h2>
<p>同じガイドには、<b>思春期が始まるころから、体のリズムがおそいほうへずれて、夜ねる時刻がおそくなり、朝起きるのがむずかしくなる傾向がある</b>と書かれています。ねむりにかかわるホルモンが出はじめる時刻が、おそくなるためです。
部活動や勉強、友だちとのつきあいで、夜がおそくなることも重なります。</p>
<p>夜ふかしと朝ねぼうが長くつづいて、朝どうしても起きられず、学校へ行くのがむずかしくなることもあります。ガイドには、そのようなときは、できるだけ早く医師に相談することが大切だと書かれています。
ひとりでなやまず、おうちの人や先生、お医者さんに話してください。</p>

<h2>ねぼうしたときに、まずやること</h2>
<ol>
<li><b>時計を見て、大きく息をする</b>：何分おくれているかがわかると、やることが決まります。</li>
<li><b>おうちの人に言う・連絡する</b>：おくれそうなら、学校や会社に伝えます。子どもは、大人にたのんで大丈夫です。</li>
<li><b>けずるしたくを決める</b>：かみをとかす、顔をあらう、などは短くできます。朝ごはんは、少しでも食べるほうをおすすめします。</li>
<li><b>道では、わたる前にかならず止まる</b>：走っていても、道をわたる前は止まって、右と左を見ます。</li>
<li><b>着いたら「おくれました」と言う</b>：それで大丈夫です。あしたから、ねる時刻を少し早くしてみましょう。</li>
</ol>
<p>1〜3と5は、このページの提案です。4には、わけがあります。政府広報オンラインの記事（警察庁の分析）によると、令和3年から令和7年の5年間に、歩いているときの事故で亡くなったり大けがをしたりした小学生は{SRC['ACC_TOTAL']:,}人で、<b>その約3割は「飛び出し」が原因</b>でした。
時間帯では、午前7時台と、午後2時台から5時台が多くなっています。同じ記事は、わたる前に「必ず立ち止まる」「右左をよく見る」「車が止まっているのを確認する」こと、信号が点滅を始めたらわたり始めないことを教えましょう、と書いています。</p>
<p>ちこくは、あとで取り返せます。だから、急いでいる朝ほど、道をわたる前の「止まる」を、いちばん大事にしてください。</p>

<h2>使った数字</h2>
{const_table()}

<h2>たしかめクイズ</h2>
<div class="nb-quiz">{"".join(f"<details><summary>{q}</summary><p>{a_}</p></details>" for q, a_ in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること（めやす）</h2>
<ul>
<li>信号を待つ時間、坂道、つかれ、くつをはく時間、エレベーターを待つ時間などは、入れていません。</li>
<li>走る速さは、ずっと同じとして計算しています。本当は、とちゅうでおそくなります。</li>
<li>電車やバスを使う人は、乗りおくれると次を待つ時間がふえるので、この計算は合いません。「家から駅まで」だけに使ってください。</li>
<li>「けずる提案」は、分数だけを見て出しています。けずったしたくは、あとでできるものは、あとでやりましょう。</li>
<li>「おとな」のねる時刻は、{AD['lo']}〜{AD['hi']}時間で計算しています。ガイドには、これより長いすいみんが合う人もいると書かれています。</li>
<li>部屋・道・ゴールの建物・キャラクターは、絵としてのえんしゅつです。</li>
</ul>

<h2>まとめ：ねぼうしても、大丈夫。おちついて、ひとつずつ</h2>
<p>ねぼうした朝は、時計を見て、大人に伝えて、けずれるしたくを決める。走るだけで取りもどせる時間は、思ったより少ないので、むりをせず、道をわたる前はかならず止まります。
そして夜は、起きたい時刻から、すいみん時間を逆算して、ねる時刻を決める。朝の光、朝ごはん、ねる前のスマホを別の部屋におくこと。できそうなものを1つだけ、ためしてみてください。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "厚生労働省 健康づくりのための睡眠指針の改訂に関する検討会「健康づくりのための睡眠ガイド2023」（令和6年2月） " + a("https://www.mhlw.go.jp/content/001305530.pdf") +
    f" （小学生は{ES['lo']}〜{ES['hi']}時間、中学・高校生は{JH['lo']}〜{JH['hi']}時間を参考にすいみん時間を確保する。成人は6時間以上をめやすに。朝は太陽の光をあびて朝食をとり、日中は運動をし、夜ふかしの習慣化をさける。"
    "すいみん時間から逆算して夜ねる時刻を決める。デジタル機器は寝室に持ちこまない。思春期からは朝起きるのがむずかしくなる傾向がある、など）",
    "厚生労働省 健康づくりサポートネット「生活活動のメッツ表」「運動のメッツ表」 " + a("https://kennet.mhlw.go.jp/tools/pdf/mets.pdf") +
    f" （普通歩行 {SRC['V_WALK']}m/分、やや速歩 {SRC['V_FAST']}m/分、かなり速歩 {SRC['V_VFAST']}m/分、ランニング {'・'.join(str(v) for v in SRC['V_RUN'])}m/分など。"
    "国立健康・栄養研究所 改訂版「身体活動のメッツ（METs）表」より改変、と書かれている）",
    "政府広報オンライン「小学校1年生の歩行中の死者・重傷者は6年生の約2.5倍。新1年生を交通事故から守るには？」（2026年3月24日。取材協力：警察庁） " + a("https://www.gov-online.go.jp/article/201804/entry-8077.html") +
    f" （令和3〜7年の歩行中の小学生の死者・重傷者は{SRC['ACC_TOTAL']:,}人。その約3割は飛び出しが原因。時間帯は午前7時台と午後2〜5時台が多い。横断の前は必ず立ち止まり、右左をよく見る）",
    "はじめに入っている時刻、したくの名前と分数、けずる提案に入れないしたく、ねつくまでの時間、アニメの長さは、このページで決めた設定（めやす）です。"
    "着く時刻・道のり・ねる時刻は、入れた数字からこのページで計算した数字です。「ねぼうしたときに、まずやること」の1〜3と5は、このページの提案です。",
]

STAGE = r"""
<style>
.panel h2.nb-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.nb-h:first-child{margin-top:0}
#nbWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #c9bdf0;background:#efeaff}
#nbMain{display:block;width:100%;aspect-ratio:16/9}
.nb-hud{position:absolute;left:8px;top:8px;font-weight:800;color:#fff;background:rgba(49,36,110,.86);border-radius:12px;padding:5px 12px 6px;line-height:1.25;pointer-events:none;white-space:nowrap;max-width:calc(100% - 16px);overflow:hidden}
.nb-hud small{font-size:11.5px;font-weight:700;opacity:.9;margin-right:4px}
.nb-hud b{font-size:24px;font-variant-numeric:tabular-nums}
.nb-hud i{display:block;font-style:normal;font-size:12px;color:#fde68a;min-height:1.2em;overflow:hidden;text-overflow:ellipsis}
.nb-hint{font-size:13px;color:var(--ink-2);margin:8px 0;line-height:1.75;overflow-wrap:anywhere}
.nb-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.nb-ctrl .btn{width:auto;padding:11px 18px;min-height:46px}
.nb-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.nb-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px;display:inline-flex;align-items:center;gap:6px}
.nb-chips button.on{background:#ebe5ff;border-color:#6a52d1;color:#3b2a8c}
.nb-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;align-self:center}
.nb-form{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:12px}
.nb-f{background:#f6f3ff;border-radius:12px;padding:9px 10px;min-width:0}
.nb-f label{display:block;font-size:12px;font-weight:800;color:var(--ink-2);line-height:1.45;margin-bottom:4px;overflow-wrap:anywhere}
.nb-f input{width:100%;min-width:0;box-sizing:border-box;font:inherit;font-size:17px;font-weight:800;padding:8px 8px;border:1.5px solid var(--line);border-radius:10px;background:#fff;color:var(--ink);min-height:44px;font-variant-numeric:tabular-nums}
.nb-f .u{display:flex;align-items:center;gap:6px}.nb-f .u span{font-size:12.5px;font-weight:800;white-space:nowrap}
.nb-tasks{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px;margin-top:8px}
.nb-task{display:flex;align-items:center;justify-content:space-between;gap:6px;background:#fff;border:1.5px solid var(--line);border-radius:12px;padding:6px 8px;min-width:0}
.nb-task.off{background:#f4f2ec;opacity:.72}
.nb-task.off .nb-ck span{text-decoration:line-through}
.nb-ck{display:flex;align-items:center;gap:6px;font-weight:800;font-size:13.5px;min-width:0;cursor:pointer;flex:1 1 auto}
.nb-ck input{width:22px;height:22px;flex:0 0 auto;accent-color:#6a52d1}
.nb-ck span{overflow-wrap:anywhere;line-height:1.3}
.nb-step{display:flex;align-items:center;gap:3px;flex:0 0 auto}
.nb-step button{width:36px;height:40px;border:1.5px solid var(--line);background:#f6f3ff;border-radius:10px;font:inherit;font-size:18px;font-weight:900;cursor:pointer;color:#3b2a8c;padding:0}
.nb-step input{width:44px;box-sizing:border-box;text-align:center;font:inherit;font-size:16px;font-weight:800;padding:6px 2px;border:1.5px solid var(--line);border-radius:10px;min-height:40px;background:#fff;color:var(--ink);-moz-appearance:textfield}
.nb-step input::-webkit-outer-spin-button,.nb-step input::-webkit-inner-spin-button{-webkit-appearance:none;margin:0}
.nb-step span{font-size:12px;font-weight:800}
.nb-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:12px}
.nb-sum div{background:#f6f3ff;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.nb-sum.cmp{grid-template-columns:repeat(3,minmax(0,1fr))}
.nb-sum.cmp div{background:#fff6e0;border:2px solid transparent}
.nb-sum.cmp div.sel{border-color:#d9a441}
.nb-sum.cmp div.ok{background:#e4f6ea}
.nb-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700;overflow-wrap:anywhere}
.nb-sum b{display:block;font-size:18px;color:#3b2a8c;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.nb-sum.cmp b{color:#8a5a1c}.nb-sum.cmp div.ok b{color:#17693a}
.nb-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.nb-note{font-size:13.5px;color:var(--ink);background:#f6f3ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7;overflow-wrap:anywhere}
.nb-warn{background:#fff6e0}
.nb-req{font-size:13.5px;background:#fff6e0;border:1.5px dashed #d9a441;border-radius:12px;padding:9px 12px;margin:10px 0 0;line-height:1.8;overflow-wrap:anywhere}
.nb-req b{font-size:15px;display:inline-block;margin-right:4px}
#nbSleep{display:block;width:100%;aspect-ratio:16/7;border-radius:14px;border:1px solid var(--line);background:#1b2150}
.nb-tips{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-top:10px;padding:0;list-style:none}
.nb-tips li{background:#fff;border:1.5px solid var(--line);border-radius:12px;padding:9px 11px;font-size:13px;line-height:1.65;min-width:0;overflow-wrap:anywhere}
.nb-tips li b{display:block;font-size:14px}
.nb-todo{counter-reset:nb;display:grid;gap:8px;margin:10px 0 0;padding:0;list-style:none}
.nb-todo li{counter-increment:nb;position:relative;background:#fff;border:1.5px solid var(--line);border-radius:12px;padding:10px 12px 10px 50px;font-size:13.5px;line-height:1.7;overflow-wrap:anywhere}
.nb-todo li::before{content:counter(nb);position:absolute;left:11px;top:10px;width:28px;height:28px;border-radius:50%;background:#6a52d1;color:#fff;font-weight:900;display:flex;align-items:center;justify-content:center}
.nb-todo li b{display:block;font-size:15px}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:520px}
.nb-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.nb-quiz summary{cursor:pointer;font-weight:700}
.nb-quiz p{margin:8px 0 2px}
@media (max-width:760px){.nb-sum{grid-template-columns:repeat(2,minmax(0,1fr))}.nb-tasks{grid-template-columns:minmax(0,1fr)}.nb-tips{grid-template-columns:minmax(0,1fr)}}
@media (max-width:640px){#nbMain{aspect-ratio:4/3}#nbSleep{aspect-ratio:4/3}.nb-form{grid-template-columns:repeat(2,minmax(0,1fr))}.nb-sum b{font-size:16px}.nb-sum.cmp b{font-size:15px}.nb-hud{padding:4px 10px 5px}.nb-hud b{font-size:19px}.nb-hud i{font-size:11.5px}.nb-ctrl .btn{padding:11px 14px}.nb-chips button{padding:8px 11px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="nb-h">① ねぼうした！ 間に合う？ なにを けずる？</h2>
    <div id="nbWrap">
      <canvas id="nbMain" aria-label="時計が回り、キャラクターが朝のしたくをして、学校や会社へ向かうアニメーション。下の帯に、したくと移動の時間がならびます"></canvas>
      <div class="nb-hud"><small>いま</small><b id="nbNow">7:30</b><i id="nbHudS"></i></div>
    </div>
    <div class="nb-ctrl">
      <button class="btn btn-primary" id="nbPlay" type="button">▶ あさを スタート</button>
    </div>
    <div class="nb-chips" id="nbMode">
      <span class="nb-lab">行き方</span>
      <button type="button" data-m="walk" class="on" aria-pressed="true">🚶 あるく</button>
      <button type="button" data-m="fast" aria-pressed="false">💨 はや歩き</button>
      <button type="button" data-m="run" aria-pressed="false">🏃 はしる</button>
    </div>

    <div class="nb-form">
      <div class="nb-f"><label for="nbWake">⏰ 起きた時刻</label><input type="time" id="nbWake" value="07:30"></div>
      <div class="nb-f"><label for="nbLeave">🚪 いつも 家を出る時刻</label><input type="time" id="nbLeave" value="07:50"></div>
      <div class="nb-f"><label for="nbWalk">🏫 学校（会社）まで ふだん 歩いて</label><div class="u"><input type="number" id="nbWalk" inputmode="numeric" min="1" max="120" step="1" value="15"><span>分</span></div></div>
    </div>

    <p class="nb-hint" style="margin-bottom:0"><b>朝の したく</b>（分数は、自分の 時間に 直してね。やらない ものは、チェックを はずす）</p>
    <div class="nb-tasks" id="nbTasks"></div>
    <div class="nb-chips">
      <button type="button" id="nbApply" hidden>👉 この ていあんを ためす</button>
      <button type="button" id="nbReset">↩ したくを ぜんぶ もどす</button>
    </div>

    <div class="nb-sum">
      <div><span>したくの 合計</span><b id="rPrep">0分</b><small id="rPrepS"></small></div>
      <div><span>したくが 終わる時刻</span><b id="rReady">0:00</b><small id="rReadyS"></small></div>
      <div><span>いつも 着く時刻</span><b id="rDead">0:00</b><small>家を出る時刻＋歩く時間</small></div>
      <div><span>学校（会社）までの 道のり</span><b id="rDist">0m</b><small id="rDistS"></small></div>
    </div>
    <div class="nb-sum cmp" id="nbCmp"></div>
    <p class="nb-note" id="nbNote" aria-live="polite"></p>
    <p class="nb-note nb-warn" id="nbWakeOK"></p>

    <div class="nb-form">
      <div class="nb-f"><label for="nbVW">🚶 歩く速さ（1分に 進む きょり）</label><div class="u"><input type="number" id="nbVW" inputmode="numeric" min="30" max="130" step="1" value="67"><span>m</span></div></div>
      <div class="nb-f"><label for="nbVR">🏃 走る速さ（1分に 進む きょり）</label><div class="u"><input type="number" id="nbVR" inputmode="numeric" min="60" max="400" step="1" value="134"><span>m</span></div></div>
    </div>
    <div class="nb-chips" id="nbWSP"><span class="nb-lab">歩く</span></div>
    <div class="nb-chips" id="nbRSP"><span class="nb-lab">走る</span></div>
    <p class="nb-hint">※ 速さの ボタンは、厚生労働省「健康づくりサポートネット」の メッツ表に ある 数字です（子どもの 速さを はかった 数字では ありません）。信号を 待つ 時間や、つかれて おそくなる 分は、入れていません。走るときも、道を わたる 前は かならず 止まって、右と 左を 見てね。</p>

    <h2 class="nb-h">② ねぼうしないために：ねる時刻を 逆算する</h2>
    <canvas id="nbSleep" aria-label="夜から朝までの帯の上に、ねむる時間と、ふとんに入る時刻をしめした図"></canvas>
    <div class="nb-chips" id="nbGrp"><span class="nb-lab">年れい</span></div>
    <div class="nb-form">
      <div class="nb-f"><label for="nbBW">🌅 起きたい時刻</label><input type="time" id="nbBW" value="06:30"></div>
      <div class="nb-f"><label for="nbFall">🛏️ ふとんに 入ってから ねむるまで</label><div class="u"><input type="number" id="nbFall" inputmode="numeric" min="0" max="90" step="1" value="15"><span>分</span></div></div>
    </div>
    <div class="nb-chips"><button type="button" id="nbUse">👉 ①で「ぜんぶ やって 間に合う 起きる時刻」を 入れる</button></div>
    <div class="nb-sum cmp" id="nbBed"></div>
    <p class="nb-note" id="nbBedNote" aria-live="polite"></p>
    <ul class="nb-tips">
      <li><b>🌞 朝は、太陽の 光を あびる</b>登校の ときや 学校で、日光を 十分に あびよう。</li>
      <li><b>📅 休みの日も、同じ 時間に 起きる</b>おそくまで ねると、体の リズムが おそい ほうへ ずれやすい。</li>
      <li><b>🍚 朝ごはんを 食べる</b>朝ごはんを ぬく 習慣は、体の リズムが おそくなる ことに つながる。</li>
      <li><b>📱 スマホ・ゲーム機は、べつの 部屋に</b>ねる 部屋には 持ちこまず、電源を 切って おこう。</li>
    </ul>
    <p class="nb-hint">※ すいみん時間と、上の 4つは、厚生労働省「健康づくりのための睡眠ガイド2023」に 書かれている ことです。必要な すいみん時間は、人に よって ちがいます。「ねつくまでの 時間」は、このページの 設定（めやす）です。朝 起きられない 日が つづいて つらい ときは、おうちの人や お医者さんに 相談してね。</p>

    <h2 class="nb-h">③ ねぼうした ときに、まず やること</h2>
    <ol class="nb-todo">
      <li><b>⏰ 時計を 見て、大きく 息を する</b>何分 おくれて いるかが わかれば、やる ことが 決まるよ。</li>
      <li><b>🗣️ おうちの人に 言う・れんらく する</b>おくれそうなら、学校や 会社に つたえよう。子どもは、大人に たのんで だいじょうぶ。</li>
      <li><b>✂️ けずる したくを 決める</b>上の ①で、何を けずれば いいかが わかるよ。朝ごはんは、少しでも 食べよう。</li>
      <li><b>🚸 道を わたる 前は、かならず 止まる</b>走って いても、わたる 前は 止まって、右と 左を 見る。信号が 点めつ したら、わたり はじめない。</li>
      <li><b>🙂 着いたら「おくれました」と 言う</b>それで だいじょうぶ。ねぼうは、だれにでも あるよ。</li>
    </ol>
    <p class="nb-hint">※ 4は、政府広報オンラインの 記事（警察庁の 分析）に 書かれている 道の わたり方です。小学生の 歩行中の 大きな 事故の 約3割は「飛び出し」が 原因でした（令和3〜7年）。ほかは、このページの ていあんです。</p>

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
  const TAU = Math.PI * 2, EPS = 1e-9;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  let RM = !!(MQ && MQ.matches); if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { RM = e.matches; });
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  const hash = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
  const COL = ['#f59e0b', '#ef6f6c', '#2bb3a3', '#4f9be8', '#a77bf0', '#e879a6', '#7cb342', '#8d6e63'];
  const MODE = { walk: { e: '🚶', n: 'あるく' }, fast: { e: '💨', n: 'はや歩き' }, run: { e: '🏃', n: 'はしる' } };

  // ---------- 計算 ----------
  const p2 = v => String(v).padStart(2, '0');
  function ft(m) { let s = Math.round(m * 60); s = ((s % 86400) + 86400) % 86400; const h = Math.floor(s / 3600), mi = Math.floor(s % 3600 / 60), se = s % 60; return h + ':' + p2(mi) + (se ? ':' + p2(se) : ''); }
  function parseT(v) { if (typeof v === 'number') return v; const a = /^(\d{1,2}):(\d{2})/.exec(String(v)); return a ? (+a[1]) * 60 + (+a[2]) : NaN; }
  const fm = x => { const r = Math.round(x * 10) / 10; return Number.isInteger(r) ? String(r) : r.toFixed(1); };
  const fi = v => Math.round(v).toLocaleString('ja-JP');
  const travel = (walkMin, vw, v) => walkMin * vw / v;       // 道のり（歩く時間×歩く速さ）÷ 速さ
  function calc(p) {
    const on = p.tasks.filter(t => t.on && t.m > 0);
    const prep = on.reduce((s, t) => s + t.m, 0), prepAll = p.tasks.reduce((s, t) => s + (t.m > 0 ? t.m : 0), 0);
    const ready = p.wake + prep, dist = p.walk * p.vw, deadline = p.leave + p.walk;
    const mk = t => ({ t, arrive: ready + t, late: ready + t - deadline });
    return { prep, prepAll, ready, dist, deadline, wakeOK: p.leave - prepAll,
      modes: { walk: mk(p.walk), fast: mk(dist / Math.max(p.vw, K.VF)), run: mk(dist / p.vr) } };
  }
  // たりない分数 need を、けずりやすいしたく（keep でないもの）の中から、いちばん少ない合計でうめる組み合わせ
  function suggest(tasks, need) {
    if (need <= EPS) return { ok: true, idx: [], names: [], cut: 0 };
    const c = []; tasks.forEach((t, i) => { if (t.on && t.m > 0 && !t.keep) c.push({ i, m: t.m, n: t.n }); });
    const maxCut = c.reduce((s, t) => s + t.m, 0);
    if (maxCut < need - EPS) return { ok: false, maxCut, short: need - maxCut, names: c.map(t => t.n) };
    let best = null;
    for (let mask = 1; mask < (1 << c.length); mask++) {
      let s = 0, cnt = 0; for (let j = 0; j < c.length; j++) if (mask >> j & 1) { s += c[j].m; cnt++; }
      if (s >= need - EPS && (!best || s < best.s - EPS || (Math.abs(s - best.s) < EPS && cnt < best.cnt))) best = { s, cnt, mask };
    }
    const pick = c.filter((_, j) => best.mask >> j & 1);
    return { ok: true, idx: pick.map(t => t.i), names: pick.map(t => t.n), cut: best.s };
  }
  // 起きたい時刻から逆算。lo・hi は、すいみん時間（時間）。fall は、ねつくまでの分数
  function bedtime(wake, lo, hi, fall) { return { asleepLate: wake - lo * 60, asleepEarly: wake - hi * 60, bedLate: wake - lo * 60 - fall, bedEarly: wake - hi * 60 - fall }; }

  // ---------- 状態 ----------
  const mkTasks = () => K.TASKS.map(t => ({ e: t.e, n: t.n, m: t.m, on: true, keep: !!t.keep }));
  const st = { wake: K.W0, leave: K.L0, walk: K.T0, vw: K.VW0, vr: K.VR0, mode: 'walk', tasks: mkTasks(),
    play: null, tm: null, t: 0, ph: 0, sx: 0, banner: null, grp: K.GROUPS[0].k, bw: K.BW0, fall: K.FALL0 };
  const FX = [];
  let R = calc(st), SG = null;
  const cur = () => R.modes[st.mode];
  const endT = () => Math.max(cur().arrive, R.deadline);

  // ---------- 絵の道具 ----------
  function fit(c) { const w = c.clientWidth || 600, h = c.clientHeight || 340, d = Math.min(2, window.devicePixelRatio || 1); if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); } const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); return [w, h, g]; }
  function rr(g, x, y, w, h, r) { r = Math.max(0, Math.min(r, w / 2, h / 2)); g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  function tile(w, S, f, fn) { const off = st.sx * f, i0 = Math.floor(off / S); for (let i = i0 - 1; i <= i0 + Math.ceil(w / S) + 1; i++) fn(i * S - off, i); }
  function cloud(g, x, y, s, al) { g.fillStyle = 'rgba(255,255,255,' + al + ')'; g.beginPath(); g.arc(x, y, s, 0, TAU); g.arc(x + s * 1.1, y - s * 0.35, s * 1.2, 0, TAU); g.arc(x + s * 2.3, y, s * 0.95, 0, TAU); g.fill(); g.fillRect(x, y, s * 2.3, s * 0.95); }

  // キャラクター（むらさき色の、ねぐせのついた まるい生きもの。このページのオリジナル）
  function chara(g, cx, fy, u, o) {
    const ph = st.ph, mv = o.move, sw = mv ? 1 : 0.2, lean = o.run ? 0.22 : mv ? 0.08 : 0;
    const bob = (mv ? Math.abs(Math.sin(ph)) * 0.1 : o.busy ? Math.abs(Math.sin(ph * 1.3)) * 0.06 : 0) * u, jy = o.jump ? Math.abs(Math.sin(st.t * 7)) * 0.35 * u : 0;
    g.fillStyle = 'rgba(0,0,0,.16)'; g.beginPath(); g.ellipse(cx, fy + u * 0.05, u * 0.6, u * 0.1, 0, 0, TAU); g.fill();
    const by = fy - u * 1.0 - bob - jy;
    g.save(); g.translate(cx, by); g.rotate(lean); g.translate(-cx, -by);
    if (o.bag) { g.fillStyle = '#2f8fd8'; rr(g, cx - u * 0.86, by - u * 0.3, u * 0.5, u * 0.7, u * 0.14); g.fill(); g.fillStyle = '#9fd0f5'; rr(g, cx - u * 0.8, by - u * 0.02, u * 0.3, u * 0.2, u * 0.06); g.fill(); }
    g.lineCap = 'round';
    for (const [of, sg] of [[-0.2, 1], [0.2, -1]]) {
      const a = Math.sin(ph) * sg * sw, hx = cx + of * u, hy = by + u * 0.5, fx = hx + a * u * (o.run ? 0.7 : 0.45), ffy = fy - jy - Math.max(0, Math.cos(ph) * sg * sw) * u * (o.run ? 0.34 : 0.18);
      g.strokeStyle = '#4b3aa8'; g.lineWidth = u * 0.16; g.beginPath(); g.moveTo(hx, hy); g.lineTo(fx, ffy - u * 0.06); g.stroke();
      g.fillStyle = '#ff8a5b'; g.beginPath(); g.ellipse(fx + u * 0.1, ffy - u * 0.02, u * 0.21, u * 0.1, 0, 0, TAU); g.fill();
    }
    const gr = g.createRadialGradient(cx - u * 0.2, by - u * 0.25, u * 0.1, cx, by, u * 0.8); gr.addColorStop(0, '#cdbfff'); gr.addColorStop(0.7, '#9480ec'); gr.addColorStop(1, '#6a52d1');
    g.fillStyle = gr; g.beginPath(); g.ellipse(cx, by, u * 0.6, u * 0.66, 0, 0, TAU); g.fill();
    g.fillStyle = 'rgba(255,255,255,.5)'; g.beginPath(); g.ellipse(cx + u * 0.1, by + u * 0.22, u * 0.32, u * 0.28, 0, 0, TAU); g.fill();
    // ねぐせ
    g.fillStyle = '#6a52d1'; for (const [dx, hh, tl] of [[-0.16, 0.34, -0.2], [0.02, 0.44, 0.12], [0.2, 0.3, 0.3]]) { g.beginPath(); g.moveTo(cx + (dx - 0.09) * u, by - u * 0.58); g.quadraticCurveTo(cx + (dx + tl) * u, by - u * (0.6 + hh) - Math.sin(st.t * 5 + dx * 9) * u * 0.03, cx + (dx + tl * 1.4) * u, by - u * (0.58 + hh * 0.8)); g.quadraticCurveTo(cx + (dx + 0.05) * u, by - u * 0.7, cx + (dx + 0.1) * u, by - u * 0.56); g.closePath(); g.fill(); }
    // うで
    const aa = Math.sin(ph + Math.PI) * (mv ? 1 : o.busy ? 0.8 : 0.15); g.strokeStyle = '#6a52d1'; g.lineWidth = u * 0.13; g.beginPath(); g.moveTo(cx + u * 0.08, by + u * 0.05); g.lineTo(cx + u * 0.08 + aa * u * 0.45, by + u * (o.busy ? 0.1 : 0.4)); g.stroke();
    // 顔
    const ex = cx + u * 0.16, ey = by - u * 0.14;
    g.fillStyle = '#fff'; g.beginPath(); g.arc(ex, ey, u * 0.13, 0, TAU); g.arc(ex + u * 0.3, ey, u * 0.12, 0, TAU); g.fill();
    g.fillStyle = '#1d1840'; g.beginPath(); g.arc(ex + u * 0.04, ey + u * 0.01, u * 0.06, 0, TAU); g.arc(ex + u * 0.33, ey + u * 0.01, u * 0.055, 0, TAU); g.fill();
    if (o.sleepy) { g.fillStyle = '#9480ec'; g.fillRect(ex - u * 0.15, ey - u * 0.15, u * 0.6, u * 0.13); }
    g.fillStyle = 'rgba(255,130,150,.55)'; g.beginPath(); g.arc(cx - u * 0.02, by + u * 0.05, u * 0.08, 0, TAU); g.fill();
    if (o.hurry) { g.fillStyle = '#3a2a72'; g.beginPath(); g.ellipse(cx + u * 0.32, by + u * 0.12, u * 0.08, u * 0.1, 0, 0, TAU); g.fill(); }
    else { g.strokeStyle = '#3a2a72'; g.lineWidth = Math.max(1.2, u * 0.05); g.beginPath(); g.arc(cx + u * 0.3, by + u * 0.04, u * 0.12, 0.15 * Math.PI, 0.85 * Math.PI); g.stroke(); }
    g.restore();
    if (o.hurry) for (let k = 0; k < 3; k++) { const q = (st.t * 1.6 + k * 0.33) % 1, sx2 = cx - u * (0.5 + q * 0.5) - k * u * 0.08, sy2 = by - u * (0.5 + k * 0.16) + q * u * 0.3; g.fillStyle = 'rgba(90,170,240,' + (0.85 * (1 - q)).toFixed(2) + ')'; g.beginPath(); g.moveTo(sx2, sy2 - u * 0.1); g.quadraticCurveTo(sx2 + u * 0.08, sy2 + u * 0.04, sx2, sy2 + u * 0.07); g.quadraticCurveTo(sx2 - u * 0.08, sy2 + u * 0.04, sx2, sy2 - u * 0.1); g.fill(); }
    if (o.run) { for (let k = 0; k < 3; k++) { const q = (st.t * 2.4 + k * 0.33) % 1; g.fillStyle = 'rgba(190,170,140,' + (0.5 * (1 - q)).toFixed(2) + ')'; g.beginPath(); g.arc(cx - u * (0.6 + q * 1.1), fy - u * 0.06 - q * u * 0.2, u * (0.1 + q * 0.14), 0, TAU); g.fill(); }
      g.strokeStyle = 'rgba(255,255,255,.75)'; g.lineWidth = 2; for (let k = 0; k < 3; k++) { const yy = by - u * 0.3 + k * u * 0.32, q = (st.t * 3 + k * 0.4) % 1; g.beginPath(); g.moveTo(cx - u * (1.1 + q * 0.6), yy); g.lineTo(cx - u * (1.5 + q * 0.6), yy); g.stroke(); } }
  }
  function clockFace(g, cx, cy, r, tm, spin) {
    g.fillStyle = 'rgba(0,0,0,.16)'; g.beginPath(); g.arc(cx + 2, cy + 3, r * 1.08, 0, TAU); g.fill();
    g.fillStyle = '#ff7a59'; g.beginPath(); g.arc(cx, cy, r * 1.08, 0, TAU); g.fill();
    g.fillStyle = '#fffdf6'; g.beginPath(); g.arc(cx, cy, r * 0.92, 0, TAU); g.fill();
    const ang = m => (m % 60) / 60 * TAU - Math.PI / 2, late = tm - R.deadline;
    if (late > EPS) { g.strokeStyle = 'rgba(239,111,108,.6)'; g.lineWidth = r * 0.16; g.beginPath(); if (late >= 60) g.arc(cx, cy, r * 0.76, 0, TAU); else g.arc(cx, cy, r * 0.76, ang(R.deadline), ang(tm)); g.stroke(); }
    for (let i = 0; i < 12; i++) { const a = i / 12 * TAU, big = i % 3 === 0; g.strokeStyle = '#3a2a72'; g.lineWidth = big ? r * 0.07 : r * 0.035; g.beginPath(); g.moveTo(cx + Math.cos(a) * r * (big ? 0.7 : 0.78), cy + Math.sin(a) * r * (big ? 0.7 : 0.78)); g.lineTo(cx + Math.cos(a) * r * 0.86, cy + Math.sin(a) * r * 0.86); g.stroke(); }
    const da = ang(R.deadline); g.fillStyle = '#17a34a'; g.beginPath(); g.arc(cx + Math.cos(da) * r * 0.92, cy + Math.sin(da) * r * 0.92, r * 0.1, 0, TAU); g.fill();
    const hand = (a, len, lw, col) => { g.strokeStyle = col; g.lineWidth = lw; g.lineCap = 'round'; g.beginPath(); g.moveTo(cx - Math.cos(a) * len * 0.12, cy - Math.sin(a) * len * 0.12); g.lineTo(cx + Math.cos(a) * len, cy + Math.sin(a) * len); g.stroke(); };
    hand((tm / 720) * TAU - Math.PI / 2, r * 0.5, r * 0.11, '#3a2a72'); hand(ang(tm), r * 0.74, r * 0.075, '#3a2a72');
    if (spin) hand(tm * TAU - Math.PI / 2, r * 0.8, r * 0.03, '#ef4444');
    g.fillStyle = '#ff7a59'; g.beginPath(); g.arc(cx, cy, r * 0.09, 0, TAU); g.fill();
  }

  // ---------- 上の絵 ----------
  function draw() {
    const c = $('nbMain'), [w, h, g] = fit(c), sel = cur(), playing = !!st.play;
    const tm = playing ? st.tm : sel.arrive, PB = Math.max(54, h * 0.25), sh = h - PB, gy = sh * 0.8, u = sh * 0.15;
    const t0 = st.wake, t1 = Math.max(endT(), t0 + 1), prog = clamp((tm - t0) / (t1 - t0), 0, 1), home = tm < R.ready - EPS;
    const lateNow = sel.late > EPS, FS = Math.max(10.5, Math.min(13.5, h * 0.042));
    g.clearRect(0, 0, w, h);
    const ck = { x: w - sh * 0.27 - 8, y: sh * 0.3, r: sh * 0.2 };
    if (home) {
      // 部屋
      let gr = g.createLinearGradient(0, 0, 0, gy); gr.addColorStop(0, '#fff0d6'); gr.addColorStop(1, '#ffe2bd'); g.fillStyle = gr; g.fillRect(0, 0, w, gy);
      g.fillStyle = 'rgba(255,255,255,.35)'; for (let i = 0; i < 16; i++) { g.beginPath(); g.arc((hash(i) * w), hash(i + 30) * gy, 3, 0, TAU); g.fill(); }
      g.fillStyle = '#d9a877'; g.fillRect(0, gy, w, sh - gy); g.fillStyle = '#c4905e'; g.fillRect(0, gy, w, 3);
      // まど
      const wx = w * 0.38, wy = sh * 0.3, ww = Math.min(w * 0.2, sh * 0.42), wh = sh * 0.34;
      gr = g.createLinearGradient(0, wy, 0, wy + wh); gr.addColorStop(0, '#8fd0ff'); gr.addColorStop(1, '#fff2c9'); g.fillStyle = gr; rr(g, wx, wy, ww, wh, 6); g.fill();
      g.save(); rr(g, wx, wy, ww, wh, 6); g.clip(); g.fillStyle = '#ffd84d'; g.beginPath(); g.arc(wx + ww * 0.66, wy + wh * (0.8 - prog * 0.7), ww * 0.17, 0, TAU); g.fill(); g.restore();
      g.strokeStyle = '#fff'; g.lineWidth = 4; rr(g, wx, wy, ww, wh, 6); g.stroke(); g.beginPath(); g.moveTo(wx + ww / 2, wy); g.lineTo(wx + ww / 2, wy + wh); g.moveTo(wx, wy + wh / 2); g.lineTo(wx + ww, wy + wh / 2); g.stroke();
      g.fillStyle = '#ef8fb1'; g.fillRect(wx - 8, wy - 6, 10, wh + 10); g.fillRect(wx + ww - 2, wy - 6, 10, wh + 10);
      // ベッド
      const bx = w * 0.03, bw = w * 0.29, bh = sh * 0.2, byy = gy - bh;
      g.fillStyle = '#8d6e63'; rr(g, bx, byy - bh * 0.5, bw * 0.08, bh * 1.5, 4); g.fill(); g.fillStyle = '#a98274'; g.fillRect(bx, byy + bh * 0.55, bw, bh * 0.45);
      g.fillStyle = '#fff'; rr(g, bx + bw * 0.06, byy + bh * 0.2, bw * 0.92, bh * 0.45, 6); g.fill(); g.fillStyle = '#f3f0ff'; rr(g, bx + bw * 0.1, byy + bh * 0.02, bw * 0.24, bh * 0.3, 6); g.fill();
      g.fillStyle = '#7fc8f0'; g.beginPath(); g.moveTo(bx + bw * 0.42, byy + bh * 0.2); g.quadraticCurveTo(bx + bw * 0.6, byy - bh * 0.2, bx + bw * 0.74, byy + bh * 0.15); g.quadraticCurveTo(bx + bw * 0.9, byy + bh * 0.02, bx + bw * 0.98, byy + bh * 0.3); g.lineTo(bx + bw * 0.98, byy + bh * 0.72); g.lineTo(bx + bw * 0.42, byy + bh * 0.72); g.closePath(); g.fill();
      if (tm - t0 < 0.8 && playing) { g.font = '900 ' + (FS * 1.4) + 'px ' + FONT; g.fillStyle = '#6a52d1'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText('z z z', bx + bw * 0.3, byy - bh * 0.5); }
      // いまのしたく
      let acc = st.wake, curT = null, q = 0, k = 0; const on = st.tasks.filter(t => t.on && t.m > 0);
      for (const t of on) { if (tm < acc + t.m - EPS) { curT = t; q = (tm - acc) / t.m; break; } acc += t.m; k++; }
      const cx = w * 0.66 - ck.r * 0.2, cxx = Math.min(cx, ck.x - ck.r - u * 1.1);
      chara(g, Math.max(w * 0.42, cxx), gy + u * 0.3, u, { busy: true, hurry: lateNow, sleepy: tm - t0 < 1.2 });
      if (curT) {
        const ci = st.tasks.indexOf(curT), label = curT.e + ' ' + curT.n; g.font = '800 ' + FS + 'px ' + FONT; const bw2 = Math.min(w * 0.5, Math.max(g.measureText(label).width + 22, 96)), bh2 = FS * 2.9, bx2 = clamp(Math.max(w * 0.42, cxx) - bw2 / 2, 6, Math.max(6, ck.x - ck.r * 1.22 - bw2)), by2 = Math.max(4, gy - u * 2.15 - bh2);
        g.fillStyle = '#fff'; g.strokeStyle = COL[ci % COL.length]; g.lineWidth = 2.5; rr(g, bx2, by2, bw2, bh2, 10); g.fill(); g.stroke();
        g.fillStyle = '#1d1840'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(label, bx2 + bw2 / 2, by2 + bh2 * 0.36, bw2 - 12);
        g.fillStyle = '#ece8f7'; rr(g, bx2 + 10, by2 + bh2 * 0.66, bw2 - 20, bh2 * 0.16, bh2 * 0.08); g.fill(); g.fillStyle = COL[ci % COL.length]; rr(g, bx2 + 10, by2 + bh2 * 0.66, Math.max(bh2 * 0.16, (bw2 - 20) * clamp(q, 0, 1)), bh2 * 0.16, bh2 * 0.08); g.fill();
      }
    } else {
      // 道
      const f = sel.t > EPS ? clamp((tm - R.ready) / sel.t, 0, 1) : 1, arrived = f >= 1 - EPS;
      let gr = g.createLinearGradient(0, 0, 0, gy); gr.addColorStop(0, '#9bd6ff'); gr.addColorStop(1, '#fff3d0'); g.fillStyle = gr; g.fillRect(0, 0, w, gy + 2);
      g.fillStyle = '#ffe37a'; g.beginPath(); g.arc(w * 0.2, sh * (0.5 - prog * 0.3), sh * 0.07, 0, TAU); g.fill();
      tile(w, w * 0.5 + 60, 0.05, (x, i) => cloud(g, x + hash(i) * 80, sh * (0.1 + hash(i + 9) * 0.14), sh * 0.03 + hash(i + 3) * sh * 0.02, 0.9));
      tile(w, 64, 0.3, (x, i) => { const bh = sh * (0.14 + hash(i) * 0.2), bw = 48 + hash(i + 5) * 10; g.fillStyle = ['#f6c9a8', '#cfe3f5', '#f7e3a1', '#d7ecc7', '#e9cdea'][Math.floor(hash(i + 2) * 5)]; g.fillRect(x, gy - bh, bw, bh);
        if (hash(i + 7) > 0.45) { g.fillStyle = '#c4533a'; g.beginPath(); g.moveTo(x - 4, gy - bh); g.lineTo(x + bw / 2, gy - bh - 15); g.lineTo(x + bw + 4, gy - bh); g.closePath(); g.fill(); }
        g.fillStyle = 'rgba(255,255,255,.75)'; for (let r = 0; r < Math.floor(bh / 20); r++) for (let q = 0; q < 2; q++) g.fillRect(x + 9 + q * 19, gy - bh + 8 + r * 20, 9, 10); });
      tile(w, 190, 0.7, (x, i) => { const s = sh * (0.2 + hash(i) * 0.07), xx = x + hash(i + 1) * 70; g.fillStyle = '#7a5230'; g.fillRect(xx - s * 0.07, gy - s * 0.4, s * 0.14, s * 0.42); g.fillStyle = '#3fa35c'; g.beginPath(); g.arc(xx, gy - s * 0.7, s * 0.38, 0, TAU); g.fill(); });
      g.fillStyle = '#8fd18a'; g.fillRect(0, gy, w, sh - gy);
      const ry = gy + sh * 0.035, rh = sh - ry; g.fillStyle = '#b9bcc6'; g.fillRect(0, ry, w, rh); g.fillStyle = 'rgba(255,255,255,.7)'; tile(w, 74, 1, x => g.fillRect(x, ry + rh * 0.48, 36, Math.max(2, rh * 0.08)));
      // ゴールの建物
      const cx = w * 0.3, gx = cx + w * 0.3 + (1 - f) * w * 1.5, bw = Math.min(w * 0.3, sh * 0.62), bh = sh * 0.44;
      if (gx < w + 10) {
        g.fillStyle = '#fff7e6'; g.fillRect(gx, gy - bh, bw, bh); g.fillStyle = '#e06b4f'; g.fillRect(gx - 5, gy - bh - 8, bw + 10, 10);
        g.fillStyle = '#fff7e6'; g.fillRect(gx + bw * 0.38, gy - bh - sh * 0.13, bw * 0.24, sh * 0.13); g.fillStyle = '#e06b4f'; g.beginPath(); g.moveTo(gx + bw * 0.34, gy - bh - sh * 0.13); g.lineTo(gx + bw * 0.5, gy - bh - sh * 0.2); g.lineTo(gx + bw * 0.66, gy - bh - sh * 0.13); g.closePath(); g.fill();
        g.fillStyle = '#fff'; g.strokeStyle = '#3a2a72'; g.lineWidth = 1.5; g.beginPath(); g.arc(gx + bw * 0.5, gy - bh - sh * 0.065, sh * 0.04, 0, TAU); g.fill(); g.stroke();
        g.fillStyle = '#9fd0f5'; for (let r = 0; r < 2; r++) for (let q = 0; q < 4; q++) g.fillRect(gx + bw * (0.08 + q * 0.23), gy - bh + bh * (0.14 + r * 0.3), bw * 0.15, bh * 0.18);
        g.fillStyle = '#8d6e63'; rr(g, gx + bw * 0.4, gy - bh * 0.3, bw * 0.2, bh * 0.3, 3); g.fill();
        g.font = '900 ' + FS + 'px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; const lb = '🏁 ゴール', lw = g.measureText(lb).width + 14; g.fillStyle = '#17a34a'; rr(g, gx + bw / 2 - lw / 2, gy - bh * 0.66, lw, FS + 8, 6); g.fill(); g.fillStyle = '#fff'; g.fillText(lb, gx + bw / 2, gy - bh * 0.66 + (FS + 8) / 2);
      }
      chara(g, cx, ry + rh * 0.42, u, { move: playing && !arrived, run: playing && !arrived && st.mode === 'run', bag: true, hurry: lateNow && !arrived, jump: arrived && !lateNow && !!st.banner });
    }
    // 時計
    clockFace(g, ck.x, ck.y, ck.r, tm, playing);
    g.font = '900 ' + (FS * 1.1) + 'px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; const dl = '🏁 ' + ft(R.deadline) + ' まで', dw = g.measureText(dl).width + 14, dx = clamp(ck.x - dw / 2, 4, w - dw - 4), dy = ck.y + ck.r * 1.18;
    g.fillStyle = 'rgba(255,255,255,.92)'; rr(g, dx, dy, dw, FS * 1.1 + 8, 7); g.fill(); g.fillStyle = '#17693a'; g.fillText(dl, dx + dw / 2, dy + (FS * 1.1 + 8) / 2);
    // 下の帯（タイムライン）
    g.fillStyle = '#fff'; g.fillRect(0, sh, w, PB); g.fillStyle = '#e4def7'; g.fillRect(0, sh, w, 2);
    const L = 12, Rm = 12, bw3 = w - L - Rm, bh3 = Math.min(20, PB * 0.3), byb = sh + (PB - bh3) / 2, X = m => L + clamp((m - t0) / (t1 - t0), 0, 1) * bw3;
    g.fillStyle = '#efeaf9'; rr(g, L, byb, bw3, bh3, bh3 / 2); g.fill();
    g.save(); rr(g, L, byb, bw3, bh3, bh3 / 2); g.clip();
    let acc = st.wake; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = (bh3 * 0.66) + 'px ' + FONT;
    st.tasks.forEach((t, i) => { if (!t.on || t.m <= 0) return; const x0 = X(acc), x1 = X(acc + t.m); g.fillStyle = COL[i % COL.length]; g.fillRect(x0, byb, Math.max(1, x1 - x0 - 1), bh3); if (x1 - x0 > bh3 * 1.05) g.fillText(t.e, (x0 + x1) / 2, byb + bh3 * 0.54); acc += t.m; });
    const xg0 = X(R.ready), xg1 = X(sel.arrive); g.fillStyle = '#5d6dd8'; g.fillRect(xg0, byb, Math.max(1, xg1 - xg0), bh3); if (xg1 - xg0 > bh3 * 1.05) g.fillText(MODE[st.mode].e, (xg0 + xg1) / 2, byb + bh3 * 0.54);
    g.restore();
    const mark = (m, col, txt, up) => { const x = X(m), yy = up ? byb - 3 : byb + bh3 + 3; g.fillStyle = col; g.beginPath(); g.moveTo(x, yy); g.lineTo(x - 5, yy + (up ? -7 : 7)); g.lineTo(x + 5, yy + (up ? -7 : 7)); g.closePath(); g.fill(); g.fillRect(x - 1, byb, 2, bh3);
      g.font = '800 ' + FS + 'px ' + FONT; g.textBaseline = 'middle'; const tw = g.measureText(txt).width, right = x + 8 + tw > w - 4; g.textAlign = right ? 'right' : 'left'; g.fillText(txt, right ? x - 8 : x + 8, yy + (up ? -4.5 : 4.5)); };
    mark(st.leave, '#c2410c', (st.leave < t0 ? '◀ ' : '') + '🚪 出る ' + ft(st.leave), true);
    mark(R.deadline, '#17693a', '🏁 いつも着く ' + ft(R.deadline), false);
    const px = X(tm); g.fillStyle = '#1d1840'; g.fillRect(px - 1.5, byb - 5, 3, bh3 + 10); g.beginPath(); g.arc(px, byb - 5, 4, 0, TAU); g.fill();
    // 紙ふぶき・おしらせ
    for (const p of FX) { const al = 1 - p.life / p.max; g.save(); g.translate(p.x * w, p.y * sh); g.rotate(p.sp + p.life * 6); g.globalAlpha = clamp(al * 1.4, 0, 1); g.fillStyle = p.c; g.fillRect(-5, -3, 10, 6); g.restore(); }
    g.globalAlpha = 1;
    const bn = st.banner;
    if (bn) {
      const k = RM ? 1 : clamp(bn.t / 0.25, 0, 1), out = RM ? 1 : clamp((bn.dur - bn.t) / 0.4, 0, 1), f1 = Math.max(16, sh * 0.1), f2 = Math.max(11.5, sh * 0.06);
      g.globalAlpha = out; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '800 ' + f2 + 'px ' + FONT; const w2 = g.measureText(bn.b).width; g.font = '900 ' + f1 + 'px ' + FONT; const w1 = g.measureText(bn.a).width;
      const bw = Math.min(w - 16, Math.max(w1, w2) + 36), bh = f1 + f2 + 26, bx = w / 2 - bw / 2, by = sh * 0.42 - bh / 2 + (1 - k) * 14;
      g.fillStyle = bn.ok ? 'rgba(23,105,58,.93)' : 'rgba(49,36,110,.93)'; rr(g, bx, by, bw, bh, 16); g.fill(); g.fillStyle = '#fde68a'; g.fillText(bn.a, w / 2, by + 12 + f1 / 2, bw - 20); g.font = '800 ' + f2 + 'px ' + FONT; g.fillStyle = '#fff'; g.fillText(bn.b, w / 2, by + 18 + f1 + f2 / 2, bw - 20); g.globalAlpha = 1;
    }
    // HUD
    let hs;
    if (home) { let a2 = st.wake, nm = ''; for (const t of st.tasks) { if (!t.on || t.m <= 0) continue; if (tm < a2 + t.m - EPS) { nm = t.e + ' ' + t.n; break; } a2 += t.m; } hs = 'したく中：' + nm; }
    else if (tm < sel.arrive - EPS) hs = MODE[st.mode].e + ' ' + MODE[st.mode].n + '（あと ' + fm(sel.arrive - tm) + '分）';
    else hs = sel.late > EPS ? '着いた！ ' + fm(sel.late) + '分 おくれ' : '着いた！ ' + fm(-sel.late) + '分 よゆう';
    $('nbNow').textContent = ft(playing ? Math.floor(tm) : tm); $('nbHudS').textContent = hs;
  }

  // ---------- 動き ----------
  function finish() {
    const s = cur(), ok = s.late <= EPS;
    st.banner = ok ? { a: '🎉 間に合った！', b: ft(s.arrive) + ' に とうちゃく（' + fm(-s.late) + '分 よゆう）', t: 0, dur: 3, ok: true }
      : { a: ft(s.arrive) + ' に とうちゃく', b: fm(s.late) + '分 おくれ。だいじょうぶ、まず れんらく しよう', t: 0, dur: 3.4, ok: false };
    if (ok && !RM) for (let i = 0; i < 44; i++) { const a = Math.random() * TAU, v = 0.2 + Math.random() * 0.5; FX.push({ x: 0.5, y: 0.4, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 0.3, life: 0, max: 0.9 + Math.random() * 0.8, c: ['#fde68a', '#f59e0b', '#9480ec', '#ffffff', '#f472b6', '#2bb3a3'][i % 6], sp: Math.random() * 6 }); }
  }
  function update(dt) {
    st.t += dt;
    const p = st.play;
    if (p) {
      p.t += dt; const q = Math.min(1, p.t / p.dur); st.tm = p.a + (p.b - p.a) * q;
      const road = st.tm >= R.ready - EPS && st.tm < cur().arrive - EPS;
      st.ph += dt * (road ? (st.mode === 'run' ? 17 : st.mode === 'fast' ? 12 : 8.5) : 9);
      if (road) st.sx += dt * (st.mode === 'run' ? 360 : st.mode === 'fast' ? 230 : 150);
      if (q >= 1) { st.play = null; st.tm = null; finish(); }
    }
    for (let i = FX.length - 1; i >= 0; i--) { const f = FX[i]; f.life += dt; f.x += f.vx * dt; f.y += f.vy * dt; f.vy += 0.9 * dt; if (f.life > f.max) FX.splice(i, 1); }
    if (st.banner) { st.banner.t += dt; if (st.banner.t > st.banner.dur) st.banner = null; }
  }
  const active = () => !!st.play || FX.length > 0 || !!st.banner;
  let raf = 0, last = 0;
  function frame(ts) { raf = 0; const dt = last ? Math.min(0.05, (ts - last) / 1000) : 1 / 60; last = ts; update(dt); draw(); if (active()) raf = requestAnimationFrame(frame); else { last = 0; ui(); draw(); } }
  function wake() { if (!raf) raf = requestAnimationFrame(frame); }
  function play() {
    if (st.play) { st.play = null; st.tm = null; st.banner = null; ui(); draw(); return; }
    st.banner = null; FX.length = 0;
    if (RM) { finish(); ui(); draw(); wake(); return; }
    st.sx = 0; st.play = { t: 0, dur: K.DUR, a: st.wake, b: cur().arrive }; st.tm = st.wake; ui(); wake();
  }

  // ---------- 表示 ----------
  function verdict() {
    const s = cur(), nm = MODE[st.mode].n; SG = null;
    if (s.late <= EPS) {
      let x = '✅ ' + nm + 'で、間に合います。' + ft(s.arrive) + ' に 着きます（' + fm(-s.late) + '分 よゆう）。';
      if (st.mode !== 'walk' && R.modes.walk.late > EPS) x += '歩くと ' + fm(R.modes.walk.late) + '分 おくれます。走るときも、道を わたる 前は かならず 止まってね。';
      return x;
    }
    let x = '⏰ ' + nm + 'だと、' + fm(s.late) + '分 おくれます（' + ft(s.arrive) + ' に 着く）。';
    const g = suggest(st.tasks, s.late);
    if (g.ok) { SG = g; x += '「' + g.names.join('」「') + '」を けずると（−' + fm(g.cut) + '分）、間に合います。けずった ものは、あとで できる ときに やろう。'; }
    else if (g.maxCut > 0) x += 'けずりやすい したく（' + g.names.join('・') + '）を ぜんぶ けずっても、あと ' + fm(g.short) + '分 たりません。だいじょうぶ。朝ごはん・着がえ・トイレは けずらずに、「おくれます」と 大人に つたえよう（下の ③）。';
    else x += 'けずりやすい したくは、もう ありません。だいじょうぶ。あわてずに、「おくれます」と 大人に つたえよう（下の ③）。';
    if (st.mode !== 'run' && R.modes.run.late <= EPS) x += '（走れば 間に合う 計算ですが、むりは しないでね）';
    return x;
  }
  function ui() {
    R = calc(st);
    $('rPrep').textContent = fm(R.prep) + '分'; $('rPrepS').textContent = st.tasks.filter(t => t.on && t.m > 0).length + 'この したく';
    $('rReady').textContent = ft(R.ready); $('rReadyS').textContent = ft(st.wake) + ' ＋ ' + fm(R.prep) + '分';
    $('rDead').textContent = ft(R.deadline);
    $('rDist').textContent = fi(R.dist) + 'm'; $('rDistS').textContent = fm(st.walk) + '分 × ' + st.vw + 'm';
    $('nbCmp').innerHTML = ['walk', 'fast', 'run'].map(k => { const m = R.modes[k], ok = m.late <= EPS; return '<div class="' + (ok ? 'ok ' : '') + (k === st.mode ? 'sel' : '') + '"><span>' + MODE[k].e + ' ' + MODE[k].n + '（' + fm(m.t) + '分）</span><b>' + ft(m.arrive) + '</b><small>' + (ok ? '⭕ ' + fm(-m.late) + '分 よゆう' : '⏰ ' + fm(m.late) + '分 おくれ') + '</small></div>'; }).join('');
    $('nbNote').textContent = verdict();
    $('nbApply').hidden = !(SG && SG.idx.length);
    $('nbWakeOK').textContent = '🌅 ぜんぶの したく（' + fm(R.prepAll) + '分）を して、歩いて 間に合うには、' + ft(R.wakeOK) + ' までに 起きる 計算です。' + (st.wake > R.wakeOK ? 'きょうは、それより ' + fm(st.wake - R.wakeOK) + '分 おそく 起きました。' : 'きょうは、間に合う 時刻に 起きています。');
    $('nbPlay').textContent = st.play ? '⏹ とめる' : '▶ あさを スタート';
    for (const b of $('nbMode').querySelectorAll('button')) { const on = b.dataset.m === st.mode; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }
    for (const b of $('nbWSP').querySelectorAll('button')) b.classList.toggle('on', +b.dataset.v === st.vw);
    for (const b of $('nbRSP').querySelectorAll('button')) b.classList.toggle('on', +b.dataset.v === st.vr);
    st.tasks.forEach((t, i) => { const row = $('nbTasks').children[i]; if (row) row.classList.toggle('off', !t.on || t.m <= 0); });
  }
  function refresh() { if (st.play) { st.play = null; st.tm = null; } st.banner = null; ui(); draw(); }

  // ---------- そうさ ----------
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  function buildTasks() {
    $('nbTasks').innerHTML = st.tasks.map((t, i) => '<div class="nb-task" data-i="' + i + '"><label class="nb-ck"><input type="checkbox"' + (t.on ? ' checked' : '') + ' aria-label="' + esc(t.n) + 'を する"><span>' + t.e + ' ' + esc(t.n) + '</span></label>'
      + '<div class="nb-step"><button type="button" data-d="-1" aria-label="' + esc(t.n) + 'を 1分 へらす">−</button><input type="number" inputmode="numeric" min="0" max="' + K.MMAX + '" step="1" value="' + t.m + '" aria-label="' + esc(t.n) + 'の 分数"><span>分</span><button type="button" data-d="1" aria-label="' + esc(t.n) + 'を 1分 ふやす">＋</button></div></div>').join('');
  }
  function syncTasks() { st.tasks.forEach((t, i) => { const row = $('nbTasks').children[i]; if (!row) return; row.querySelector('input[type=checkbox]').checked = t.on; row.querySelector('input[type=number]').value = t.m; }); }
  $('nbTasks').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const i = +b.closest('.nb-task').dataset.i, t = st.tasks[i]; t.m = clamp(Math.round(t.m + (+b.dataset.d)), 0, K.MMAX); if (t.m > 0 && +b.dataset.d > 0) t.on = true; syncTasks(); refresh(); });
  $('nbTasks').addEventListener('input', e => { const row = e.target.closest('.nb-task'); if (!row) return; const t = st.tasks[+row.dataset.i]; if (e.target.type === 'checkbox') t.on = e.target.checked; else { const v = Math.round(+e.target.value); t.m = Number.isFinite(v) ? clamp(v, 0, K.MMAX) : 0; } refresh(); });
  $('nbTasks').addEventListener('change', e => { if (e.target.type === 'number') syncTasks(); });
  $('nbApply').addEventListener('click', () => { if (!SG) return; for (const i of SG.idx) st.tasks[i].on = false; syncTasks(); refresh(); });
  $('nbReset').addEventListener('click', () => { st.tasks = mkTasks(); buildTasks(); refresh(); });
  $('nbPlay').addEventListener('click', play);
  function setMode(m) { st.mode = MODE[m] ? m : 'walk'; refresh(); }
  $('nbMode').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setMode(b.dataset.m); });
  const hhmm = m => { m = ((Math.round(m) % 1440) + 1440) % 1440; return p2(Math.floor(m / 60)) + ':' + p2(m % 60); };
  const bindT = (id, key, fn) => $(id).addEventListener('input', e => { const v = parseT(e.target.value); if (Number.isFinite(v)) { st[key] = v; (fn || refresh)(); } });
  const bindN = (id, key, lo, hi, fn) => { $(id).addEventListener('input', e => { const v = Math.round(+e.target.value); if (e.target.value !== '' && Number.isFinite(v)) { st[key] = clamp(v, lo, hi); (fn || refresh)(); } }); $(id).addEventListener('change', e => { e.target.value = st[key]; }); };
  bindT('nbWake', 'wake'); bindT('nbLeave', 'leave'); bindN('nbWalk', 'walk', K.TMIN, K.TMAX); bindN('nbVW', 'vw', K.VWMIN, K.VWMAX); bindN('nbVR', 'vr', K.VRMIN, K.VRMAX);
  $('nbWSP').insertAdjacentHTML('beforeend', K.WSP.map(s => '<button type="button" data-v="' + s.v + '">' + s.n + ' ' + s.v + 'm</button>').join(''));
  $('nbRSP').insertAdjacentHTML('beforeend', K.RSP.map(s => '<button type="button" data-v="' + s.v + '">' + s.n + ' ' + s.v + 'm</button>').join(''));
  $('nbWSP').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.vw = +b.dataset.v; $('nbVW').value = st.vw; refresh(); } });
  $('nbRSP').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.vr = +b.dataset.v; $('nbVR').value = st.vr; refresh(); } });
  document.addEventListener('visibilitychange', () => { if (document.hidden && st.play) { st.play = null; st.tm = null; ui(); } });

  // ---------- ② ねる時刻 ----------
  const grp = () => K.GROUPS.find(x => x.k === st.grp) || K.GROUPS[0];
  function drawSleep() {
    const c = $('nbSleep'), [w, h, g] = fit(c), G = grp(), B = bedtime(st.bw, G.lo, G.hi, st.fall), a0 = B.bedEarly - 70, a1 = st.bw + 70, L = 10, Rm = 10, X = m => L + (m - a0) / (a1 - a0) * (w - L - Rm);
    const FS = Math.max(10.5, Math.min(13, h * 0.075));
    let gr = g.createLinearGradient(0, 0, w, 0); gr.addColorStop(0, '#f7a66b'); gr.addColorStop(0.16, '#3b3f8f'); gr.addColorStop(0.5, '#141a44'); gr.addColorStop(0.86, '#3b4f9f'); gr.addColorStop(1, '#ffd08a'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 46; i++) { const x = w * (0.14 + hash(i) * 0.72), y = hash(i + 40) * h * 0.5, al = 0.4 + 0.5 * hash(i + 80); g.fillStyle = 'rgba(255,255,255,' + al.toFixed(2) + ')'; g.beginPath(); g.arc(x, y, 0.6 + hash(i + 12) * 1.2, 0, TAU); g.fill(); }
    g.fillStyle = '#fff3b0'; g.beginPath(); g.arc(w * 0.5, h * 0.17, h * 0.07, 0, TAU); g.fill(); g.fillStyle = '#1a2150'; g.beginPath(); g.arc(w * 0.5 + h * 0.035, h * 0.15, h * 0.06, 0, TAU); g.fill();
    const by = h * 0.5, bh = Math.max(22, h * 0.17);
    // めもり
    const pxh = (w - L - Rm) / ((a1 - a0) / 60), stp = pxh < 15 ? 4 : pxh < 22 ? 3 : pxh < 34 ? 2 : 1; g.font = '700 ' + (FS * 0.9) + 'px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'top';
    for (let m = Math.ceil(a0 / 60) * 60; m <= a1; m += 60) { const x = X(m), hr = ((m / 60) % 24 + 24) % 24; g.fillStyle = 'rgba(255,255,255,.35)'; g.fillRect(x - 0.5, by + bh + 4, 1, 6); if (hr % stp === 0 && x > 16 && x < w - 16) { g.fillStyle = 'rgba(255,255,255,.9)'; g.fillText(hr + '時', x, by + bh + 12); } }
    // おび
    g.fillStyle = 'rgba(190,175,255,.38)'; rr(g, X(B.asleepEarly), by, X(st.bw) - X(B.asleepEarly), bh, bh / 2); g.fill();
    g.fillStyle = '#9480ec'; rr(g, X(B.asleepLate), by, X(st.bw) - X(B.asleepLate), bh, bh / 2); g.fill();
    g.fillStyle = '#fff'; g.font = '800 ' + FS + 'px ' + FONT; g.textBaseline = 'middle'; g.textAlign = 'center'; const mid = (X(B.asleepLate) + X(st.bw)) / 2; g.fillText('😴 ' + G.lo + '時間', mid, by + bh / 2, X(st.bw) - X(B.asleepLate) - 8);
    const tag = (m, txt, row, col) => { const x = X(m), yy = by - 10 - row * (FS + 9); g.strokeStyle = col; g.lineWidth = 2; g.beginPath(); g.moveTo(x, yy + FS * 0.5); g.lineTo(x, by + bh); g.stroke(); g.font = '800 ' + FS + 'px ' + FONT; const tw = g.measureText(txt).width + 12, bx = clamp(x - tw / 2, 4, w - tw - 4); g.fillStyle = col; rr(g, bx, yy - FS * 0.5 - 4, tw, FS + 8, 6); g.fill(); g.fillStyle = '#1d1840'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, bx + tw / 2, yy); };
    tag(B.bedEarly, '🛏️ ' + ft(B.bedEarly) + '（' + G.hi + '時間）', 1, '#cfc4ff');
    tag(B.bedLate, '🛏️ おそくても ' + ft(B.bedLate), 0, '#fde68a');
    tag(st.bw, '🌅 ' + ft(st.bw), 1, '#ffd08a');
  }
  function bedUI() {
    const G = grp(), B = bedtime(st.bw, G.lo, G.hi, st.fall);
    for (const b of $('nbGrp').querySelectorAll('button')) { const on = b.dataset.k === st.grp; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }
    $('nbBed').innerHTML = '<div class="sel"><span>🛏️ おそくても ふとんに 入る</span><b>' + ft(B.bedLate) + '</b><small>' + G.lo + '時間 ねむる とき</small></div>'
      + '<div><span>🌙 たっぷり ねるなら</span><b>' + ft(B.bedEarly) + '</b><small>' + G.hi + '時間 ねむる とき</small></div>'
      + '<div><span>😴 すいみん時間の めやす</span><b>' + G.lo + '〜' + G.hi + '時間</b><small>' + G.n + '（睡眠ガイド2023）</small></div>';
    $('nbBedNote').textContent = G.n + 'が ' + ft(st.bw) + ' に 起きるなら、' + ft(B.asleepLate) + ' までに ねむると ' + G.lo + '時間、' + ft(B.asleepEarly) + ' なら ' + G.hi + '時間です。ねつくまで ' + st.fall + '分 かかるなら、ふとんに 入るのは ' + ft(B.bedEarly) + '〜' + ft(B.bedLate) + '。' + (G.k === 'ad' ? 'おとなは「6時間以上」が めやすです。' : '高校生までは、おとなより 長い すいみんが 必要だと されています。');
    drawSleep();
  }
  $('nbGrp').insertAdjacentHTML('beforeend', K.GROUPS.map(x => '<button type="button" data-k="' + x.k + '">' + x.n + '（' + x.lo + '〜' + x.hi + '時間）</button>').join(''));
  $('nbGrp').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.grp = b.dataset.k; bedUI(); } });
  bindT('nbBW', 'bw', bedUI); bindN('nbFall', 'fall', 0, K.FALLMAX, bedUI);
  $('nbUse').addEventListener('click', () => { st.bw = ((R.wakeOK % 1440) + 1440) % 1440; $('nbBW').value = hhmm(st.bw); bedUI(); });

  // ---------- シェア ----------
  const shareText = () => { const s = cur(); return ft(st.wake) + 'に起きて、したく' + fm(R.prep) + '分。' + MODE[st.mode].n + 'と' + ft(s.arrive) + 'に着く（' + (s.late > EPS ? fm(s.late) + '分おくれ' : fm(-s.late) + '分よゆう') + '）。ぜんぶやって間に合う起きる時刻は' + ft(R.wakeOK) + '｜ねぼうしたらどうする？シミュレーター'; };
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  let rz = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { draw(); drawSleep(); }, 120); });
  buildTasks(); ui(); draw(); bedUI();

  // ---------- テスト用 ----------
  // 例： __t.travel(15, 67, 134) → 7.5 ／ __t.calc({ wake: '7:30', leave: '7:50', walk: 15, tasks: [5, 15, 3, 3, 2, 2, 3] }).modes.run.late → 5.5
  function norm(o) {
    o = o || {}; const tasks = (o.tasks || st.tasks).map((t, i) => typeof t === 'number' ? { n: (K.TASKS[i] || {}).n || 'したく' + i, m: t, on: true, keep: !!(K.TASKS[i] || {}).keep } : Object.assign({ on: true, keep: false }, t));
    return { wake: o.wake !== undefined ? parseT(o.wake) : st.wake, leave: o.leave !== undefined ? parseT(o.leave) : st.leave, walk: o.walk !== undefined ? +o.walk : st.walk, vw: o.vw || st.vw, vr: o.vr || st.vr, tasks };
  }
  window.__t = {
    K, ft, fm, parseT, travel, bedtime,
    calc(o) { return calc(norm(o)); },
    suggest(need, o) { return suggest(norm(o).tasks, need); },
    set(o) { o = o || {}; for (const k of ['wake', 'leave', 'bw']) if (o[k] !== undefined) st[k] = parseT(o[k]); for (const k of ['walk', 'vw', 'vr', 'fall']) if (o[k] !== undefined) st[k] = +o[k];
      if (o.mode) st.mode = o.mode; if (o.grp) st.grp = o.grp; $('nbWake').value = hhmm(st.wake); $('nbLeave').value = hhmm(st.leave); $('nbWalk').value = st.walk; $('nbVW').value = st.vw; $('nbVR').value = st.vr; $('nbBW').value = hhmm(st.bw); $('nbFall').value = st.fall; refresh(); bedUI(); return this.s; },
    task(i, m, on) { const t = st.tasks[i]; if (m !== undefined && m !== null) t.m = clamp(Math.round(m), 0, K.MMAX); if (on !== undefined) t.on = !!on; syncTasks(); refresh(); return this.s; },
    apply() { $('nbApply').click(); return this.s; },
    reset() { $('nbReset').click(); return this.s; },
    play() { play(); return !!st.play; },
    frames(n, dt) { for (let i = 0; i < (n || 1); i++) update(dt || 1 / 60); draw(); ui(); return this.s; },
    get s() { const s = cur(), G = grp(); return { wake: ft(st.wake), leave: ft(st.leave), walk: st.walk, vw: st.vw, vr: st.vr, mode: st.mode, prep: R.prep, ready: ft(R.ready), deadline: ft(R.deadline), dist: R.dist, arrive: ft(s.arrive), late: +s.late.toFixed(3), wakeOK: ft(R.wakeOK),
      tasks: st.tasks.map(t => [t.n, t.m, t.on]), suggest: SG ? SG.names : null, playing: !!st.play, tm: st.tm === null ? null : +st.tm.toFixed(2), banner: st.banner ? st.banner.a : null, fx: FX.length, hud: $('nbNow').textContent + ' ' + $('nbHudS').textContent,
      note: $('nbNote').textContent, cmp: $('nbCmp').textContent, grp: st.grp, bed: bedtime(st.bw, G.lo, G.hi, st.fall), bedNote: $('nbBedNote').textContent, share: shareText(), reducedMotion: RM, running: !!raf }; },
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
    reqs = " ".join(f"<b>「{esc(r)}」</b>" for r in REQS)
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
    <p class="nb-req">💌 リクエストから生まれました：{reqs}</p>
    <p class="lead">{esc(LEAD)}</p>
    <p class="nb-note" style="font-weight:400">{esc(NOTE)}</p>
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
    for s, _, _ in REL:
        assert os.path.isfile(os.path.join(ROOT, "sims", s, "index.html")), f"関連リンク先がありません: {s}"
    out = os.path.join(ROOT, "sims", SLUG, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    io.open(out, "w", encoding="utf-8", newline="\n").write(build())
    print("wrote", out)
    print(f"  したく{PREP}分  終わる{ft(READY)}  いつも着く{ft(DEAD)}  道のり{DIST:,}m  間に合う起きる時刻{ft(WAKE_OK)}")
    print(f"  歩く{ft(READY + K['T0'])}（{fm(LATE_W)}分おくれ） はや歩き{ft(READY + T_FAST)}（{fm(LATE_F)}） 走る{ft(READY + T_RUN)}（{fm(LATE_R)}）  けずれる合計{CUTTABLE}分")
