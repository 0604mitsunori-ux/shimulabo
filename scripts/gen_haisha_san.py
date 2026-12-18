# -*- coding: utf-8 -*-
"""歯医者さんになってみようシミュレーター（2026-12-18・リクエスト「歯医者さん」）
   sims/haisha-san/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_haisha_san.py
   ① 歯医者さん体験（ミラーでのぞく→歯こうをみがく→むし歯をつめる。Canvas・指でなぞる）
   ② むし歯のしくみ（食べるたびに口の中が酸性になり、pH5.5より下で歯がとけはじめ、だ液で元にもどる。1日のグラフ）
   ③ 歯の数と生えかわり・むし歯のある子の割合（学校保健統計調査）
   出どころのある数字は SRC / CAR（REFS を見て確かめたもの）。グラフの形・ゲームの点数などは K（このページの設定＝めやす）。
   数字はこのファイルの定数から計算して、本文と JS の両方に入れる。"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "haisha-san"
NAME = "歯医者さんになってみようシミュレーター"
CAT = "健康・カラダ"
REQ = "歯医者さん"          # 読者のリクエスト（原文のまま）
TITLE = "歯医者さんになってみようシミュレーター｜ミラーでのぞいて、みがいて、つめる。むし歯のしくみもグラフでわかる｜シミュラボ"
DESC = ("歯医者さんになって、ミラーで歯をのぞき、歯こうをみがき、むし歯をつめる体験ができる無料シミュレーター。こわい絵は出てきません。"
        "おやつの回数・だらだら食べ・歯みがきで、1日のうち歯がとけている時間がどう変わるかをグラフで見られます。"
        "乳歯20本・永久歯28本の生えかわりや、むし歯のある子の割合の移り変わりも、文部科学省などの資料と出典つきで、やさしく説明します。")
OG_T = "歯医者さんに\nなってみよう"
OG_D = "ミラーでのぞいて、みがいて、つめる。歯医者さんの仕事を体験しよう。おやつと歯みがきで「歯がとける時間」が変わるグラフつき。"
H1 = "歯医者さんに<br>なってみよう"
LEAD = ("歯医者さんになって、口の中をのぞいてみましょう。ミラーで歯を見て、歯こうをみがいて、むし歯に白いつめ物をします。"
        "いたい絵や、こわい絵は出てきません。下では、むし歯ができるしくみと、歯の数のひみつも見られます。")
NOTE = ("「pH5.5より下で歯がとけはじめる」ことや、歯の数、むし歯のある子の割合は、文部科学省・厚生労働省・日本歯科医師会などの資料の数字です。"
        "グラフの形（下がる深さ・もどる速さ・歯みがきのきき方）と、ゲームの点数は、このページで決めた設定（めやす）です。"
        "このページは、病気の診断や治療の相談をするものではありません。歯がいたいとき・気になるときは、歯医者さんへ行きましょう。")

# ---------- 出どころのある数字（REFS を見て確かめたもの） ----------
SRC = dict(
    PH=5.5,                      # 歯こうのpHがこれ以下になると歯がとけはじめる（文部科学省 学校歯科保健参考資料・8020推進財団）
    PH_F=4.5,                    # フルオロアパタイトは約pH4.5まで（厚生労働科学研究班「フッ化物洗口マニュアル（2022年版）」）
    BABY=20, PERM=28, WIS=4, ALL=32,   # 乳歯20本・永久歯28本（親知らずをのぞく）・親知らず4本・ぜんぶで32本
    DMF0=4.30, DMF0_Y="平成元年", DMF1=0.84, DMF1_Y="平成28年",   # 12歳児の1人平均う歯数（厚生労働省資料・もとは学校保健統計調査）
    CF0=88.3, CF1=35.5,          # 12歳児のう蝕有病率（同）
    N_KENKO=3143588, P_KENKO=25.4,     # 令和7年度 学校保健統計調査（健康状態）の対象人数と抽出率
)
# 令和7年度学校保健統計（文部科学省・令和8年2月13日公表）「むし歯（う歯）の者の割合」（%）
# key: [名前, いちばん多かった年度, その割合, 平成27, 令和元, 令和6, 令和7]
CAR = dict(
    you=["幼稚園", "昭和45", 95.40, 36.23, 31.16, 20.74, 19.44],
    sho=["小学校", "昭和54", 94.76, 50.76, 44.82, 32.89, 30.83],
    chu=["中学校", "昭和54", 94.52, 40.48, 34.00, 26.50, 25.23],
    kou=["高等学校", "昭和55", 95.90, 52.46, 43.68, 34.70, 32.77],
)

# ---------- このページで決めた設定（めやす） ----------
K = dict(
    # ② 1日のpHグラフ（形はすべて設定）
    REST=6.9,                    # 何も食べていないときの歯こうのpH
    PM_MEAL=5.1, PM_SNACK=4.6,   # 食事／あまいおやつのあとに下がっていく先のpH（歯こうがたっぷりあるとき）
    TF=4, TR=28,                 # 下がる速さ・もどる速さ（分。1分ごとに、目的のpHとの差の 1/TF・1/TR だけ動く）
    NIGHT=6,                     # ねている間は、もどる速さが 1/6 になる（だ液がへるため。倍率は設定）
    LINGER=6,                    # 食べおわってから、酸がつくられつづける分数
    MEALS=[420, 735, 1110],      # 食事の時刻（分）＝7:00・12:15・18:30
    MEAL_D=20,                   # 食事にかける分数
    SLOTS=[900, 600, 1020, 810, 960, 1200],   # おやつの時刻（ふやす順）＝15:00・10:00・17:00・13:30・16:00・20:00
    AM=450, BED=1290,            # 朝の歯みがき 7:30・ねる前の歯みがき 21:30
    NSNACK=1305, NSNACK_D=7,     # ねる前のあまい物 21:45・7分
    SLEEP=[1320, 360],           # ねている時間 22:00〜6:00
    Q0=0.75, REGROW=480,         # 歯みがき直後の歯こうの量（みがく前を1として）と、元の量にもどるまでの分数
    AFTER=2,                     # 「食べたらすぐ」は、食べおわって2分後にみがく
    # ① 歯医者さん体験
    TW=[1.35, 1.3, 1.0, 0.85, 0.85, 0.85, 0.85, 1.0, 1.3, 1.35],   # 絵：下の乳歯10本の大きさ（おく歯・糸切り歯・前歯）
    NCAV=3, NPLQ=5,              # むし歯の歯の数・歯こうがついた歯の数（1人ぶん）
    BR=2.4,                      # みがく：指を絵のはば1つぶん動かすと、歯こうが 2.4 へる（1本の歯こうは 0.7〜1）
    FILLT=2.4,                   # つめる：おしたまま 2.4秒 で1本（きれいにする→つめる→光でかためる）
    T0=50, KS=0.5, SMIN=60,      # 点：100−0.5×（50秒をこえた秒数）。いちばん低くても60点
    STAR=[90, 75],               # 星5・星4になる点（それより下は星3）
)


def simulate(n, dur, brush, night):
    """1日のpH（6:00→次の日の6:00の1440分）を計算。JS の simulate と同じ手順。 戻り値: (pHのリスト, pH5.5より下の分数, 下がった回数, いちばん低いpH)"""
    ev = [(s, K["MEAL_D"], K["PM_MEAL"]) for s in K["MEALS"]] + [(s, dur, K["PM_SNACK"]) for s in sorted(K["SLOTS"][:n])]
    br = set()
    if brush == "ampm":
        br = {K["AM"], K["BED"]}
    elif brush == "every":
        br = {(s + d + K["AFTER"]) % 1440 for s, d, _ in ev} | {K["BED"]}
    if night:
        ev.append((K["NSNACK"], K["NSNACK_D"], K["PM_SNACK"]))
    p, last, out = K["REST"], -1, []
    for m in range(1440 * 3 + 360):
        tod, day = m % 1440, m // 1440 * 1440
        if tod in br:
            last = m
        q = 1 if last < 0 else min(1, K["Q0"] + (m - last) / K["REGROW"] * (1 - K["Q0"]))
        tg = None
        for s, d, pm in ev:
            a, e = day + s, day + s + d + K["LINGER"]
            if last >= a + d and last < e:
                e = last
            if a <= m < e:
                v = K["REST"] - (K["REST"] - pm) * q
                tg = v if tg is None or v < tg else tg
        if tg is not None:
            p += (tg - p) / K["TF"]
        else:
            sleep = tod >= K["SLEEP"][0] or tod < K["SLEEP"][1]
            p += (K["REST"] - p) / (K["TR"] * (K["NIGHT"] if sleep else 1))
        if m >= 1440 * 2 + 360:
            out.append(p)
    under = sum(1 for v in out if v < SRC["PH"])
    dips = sum(1 for i, v in enumerate(out) if v < SRC["PH"] and (i == 0 or out[i - 1] >= SRC["PH"]))
    return out, under, dips, min(out)


def hm(m):
    h, r = divmod(m, 60)
    return (f"{h}時間" if h else "") + (f"{r}分" if r or not h else "")


def hhmm(t): return f"{t // 60}:{t % 60:02d}"


CASES = [  # 本文の表に出す例（おやつの回数・1回の分数・歯みがき・ねる前のあまい物）
    ("おやつ1回（7分）・朝と夜にみがく", 1, 7, "ampm", False),
    ("おやつ3回（7分ずつ）・朝と夜にみがく", 3, 7, "ampm", False),
    ("おやつ5回（7分ずつ）・朝と夜にみがく", 5, 7, "ampm", False),
    ("おやつ1回を60分だらだら・朝と夜にみがく", 1, 60, "ampm", False),
    ("おやつ1回（7分）＋ねる前にあまい物・朝と夜にみがく", 1, 7, "ampm", True),
    ("おやつ3回（7分ずつ）・みがかない", 3, 7, "none", False),
    ("おやつ3回（7分ずつ）・食べたらすぐみがく", 3, 7, "every", False),
]
RES = [simulate(n, d, b, ng) for _, n, d, b, ng in CASES]
U = [r[1] for r in RES]


def case_table():
    rows = "".join(f"<tr><td>{c[0]}</td><td>{hm(r[1])}</td><td>{r[2]}回</td></tr>" for c, r in zip(CASES, RES))
    return ('<div class="tbl-scroll"><table><thead><tr><th>1日のすごし方</th><th>pH5.5より下の時間</th><th>下がった回数</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def car_table():
    rows = "".join(f"<tr><td>{v[0]}</td><td>{v[2]:.2f}%（{v[1]}年度）</td><td>{v[3]:.2f}%</td><td>{v[4]:.2f}%</td><td>{v[5]:.2f}%</td><td>{v[6]:.2f}%</td></tr>" for v in CAR.values())
    return ('<div class="tbl-scroll"><table class="hs-wide"><thead><tr><th>学校</th><th>いちばん多かった年度</th><th>平成27年度</th><th>令和元年度</th><th>令和6年度</th><th>令和7年度</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def grow_table():
    rows = [
        ("生後6〜8か月", "さいしょの乳歯が、下のまん中から生えてくる", "日本歯科医師会"),
        ("2歳半〜3歳ごろ", f"乳歯が{SRC['BABY']}本、生えそろう", "文部科学省の資料"),
        ("6歳前後", "さいしょの永久歯が生えてくる（おくに生える第1大臼歯か、下の前歯）", "日本歯科医師会"),
        ("9〜12歳ごろ", "糸切り歯と、その後ろの乳歯が、じゅんに生えかわる。いちばん後ろに第2大臼歯が生える", "日本歯科医師会"),
        ("12歳ごろ", f"永久歯のならび（親知らずをのぞいて{SRC['PERM']}本）ができあがる", "文部科学省の資料"),
        ("10代後半〜20代前半", f"親知らず（ぜんぶ生えると{SRC['WIS']}本）が生える人もいる", "日本歯科医師会"),
    ]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return f'<div class="tbl-scroll"><table><thead><tr><th>いつごろ</th><th>どうなる？</th><th>出どころ</th></tr></thead><tbody>{body}</tbody></table></div>'


def const_table():
    rows = [
        ("歯がとけはじめるpH", f"歯こうのpHが{SRC['PH']}以下", "文部科学省の資料・8020推進財団"),
        ("フッ化物でできる、とけにくい歯の成分", f"約pH{SRC['PH_F']}まで、とけるほうが勝たない", "フッ化物洗口マニュアル（2022年版）"),
        ("乳歯の数", f"{SRC['BABY']}本（上10本・下10本）", "文部科学省の資料"),
        ("永久歯の数", f"{SRC['PERM']}本（親知らずをのぞく）。親知らず{SRC['WIS']}本がぜんぶ生えると{SRC['ALL']}本", "文部科学省の資料・8020推進財団"),
        ("むし歯のある子の割合（中学校）", f"{CAR['chu'][2]:.2f}%（{CAR['chu'][1]}年度）→ {CAR['chu'][6]:.2f}%（令和7年度）", "文部科学省 学校保健統計"),
        ("12歳の子の、むし歯の平均の本数", f"{SRC['DMF0']:.2f}本（{SRC['DMF0_Y']}）→ {SRC['DMF1']:.2f}本（{SRC['DMF1_Y']}）", "厚生労働省の資料（もとは学校保健統計調査）"),
        ("何も食べていないときのpH", f"{K['REST']}", "設定（めやす）"),
        ("食べたあとに下がっていく先のpH", f"食事 {K['PM_MEAL']}・あまいおやつ {K['PM_SNACK']}（歯こうがたっぷりあるとき）", "設定（めやす）"),
        ("下がる速さ・もどる速さ", f"1分ごとに、目的のpHとの差の1/{K['TF']}（下がる）・1/{K['TR']}（もどる）だけ動く", "設定（めやす）"),
        ("ねている間", f"{hhmm(K['SLEEP'][0])}〜{hhmm(K['SLEEP'][1])}は、もどる速さが1/{K['NIGHT']}", "設定（めやす）"),
        ("歯みがきのきき方", f"みがくと歯こうが{K['Q0']}倍にへり、{K['REGROW'] // 60}時間かけて元の量にもどる", "設定（めやす）"),
        ("食事とおやつの時刻", "食事 " + "・".join(hhmm(t) for t in K["MEALS"]) + f"（{K['MEAL_D']}分）／おやつ " + "・".join(hhmm(t) for t in K["SLOTS"]) + "（ふやす順）", "設定（めやす）"),
        ("ゲームの点", f"100−{K['KS']}×（{K['T0']}秒をこえた秒数）。いちばん低くても{K['SMIN']}点", "設定（めやす）"),
    ]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return f'<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>数字</th><th>出どころ</th></tr></thead><tbody>{body}</tbody></table></div>'


FAQ = [
    ("むし歯は、どうしてできるのですか？",
     "口の中の細菌（むし歯菌）が、食べ物や飲み物の糖分を食べて、酸を出すからです。細菌は、歯の表面で「歯こう（プラーク）」というネバネバのかたまりになっています。"
     f"文部科学省の資料によると、歯こうの中のpHが{SRC['PH']}以下になると、歯がとけはじめます（脱灰）。時間がたつと、だ液の力でpHが元にもどり、とけた所が直っていきます（再石灰化）。"
     "あまい物を何度も食べて、とけるほうが多くなると、むし歯になります。"),
    ("おやつを食べると、かならずむし歯になりますか？",
     "いいえ。日本歯科医師会のページには、おやつも大切だと書かれています。気をつけたいのは、長い時間をかけて「だらだら食べる」ことです。"
     "口の中で、むし歯菌が酸をつくりつづけることになるからです。時間を決めて食べること、ねる前に食べてそのままねないことが、すすめられています。"),
    ("歯みがきは、いつするのがいいですか？",
     "日本歯科医師会のページでは、「食事をしたらすぐ歯をみがく」のが基本とされています。1日に何回もみがくのがむずかしいときは、朝ごはんの後・昼ごはんかおやつの後・ねる前でじゅうぶん、と説明されています。"
     "とくに、ねている間は、だ液が出にくく、細菌がはたらきやすいので、ねる前の歯みがきが大切です。"),
    ("子どもの歯と大人の歯は、何本ありますか？",
     f"子どもの歯（乳歯）は、上10本・下10本で{SRC['BABY']}本です。大人の歯（永久歯）は、親知らずをのぞくと上14本・下14本で{SRC['PERM']}本。"
     f"親知らずが4本ぜんぶ生えると{SRC['ALL']}本になります。親知らずは、生えない人もいるので、大人の歯の数は人によって{SRC['PERM']}〜{SRC['ALL']}本です。"),
    ("歯は、いつ生えかわりますか？",
     "日本歯科医師会のページによると、6歳前後にさいしょの永久歯が生えてきて、6歳前後から12歳ごろにかけて、乳歯から永久歯への生えかわりが進みます。"
     "生える時期は、人によって少しちがいます。気になるときは、歯医者さんに見てもらいましょう。"),
    ("むし歯のある子どもは、ふえていますか？",
     f"へっています。文部科学省の令和7年度の調査では、むし歯のある子（なおした子もふくむ）の割合は、小学校で{CAR['sho'][6]:.2f}%、中学校で{CAR['chu'][6]:.2f}%でした。"
     f"いちばん多かったころは、小学校で{CAR['sho'][2]:.2f}%（{CAR['sho'][1]}年度）、中学校で{CAR['chu'][2]:.2f}%（{CAR['chu'][1]}年度）だったので、大きくへったことがわかります。"),
    ("このグラフやゲームは、本物と同じですか？",
     f"いいえ。「pH{SRC['PH']}より下で歯がとけはじめる」ことは資料の数字ですが、グラフの下がる深さ・もどる速さ・歯みがきのきき方は、このページで決めた設定（めやす）です。"
     "本当のpHの動きは、人や食べ物によって大きくちがいます。ゲームの点数も設定で、本物の歯医者さんの仕事とはちがいます。歯がいたいとき・気になるときは、歯医者さんへ行きましょう。"),
]
REL = [("biyoushi-nattara", "✂️", "美容師になったらシミュレーター"), ("sensei-ni-nattara", "🏫", "先生になったらどうなる？シミュレーター"),
       ("hone-kinniku", "💪", "骨と筋肉・関節のシミュレーター"), ("hito-karada", "🫀", "血液の循環（肺循環・体循環）シミュレーション"),
       ("chuwa-ion", "🧪", "中和とイオンのシミュレーター"), ("shokuji-shouhi", "🍙", "この食事のエネルギーは運動何分ぶん？シミュレーター")]
for _s, _e, _t in REL:
    assert os.path.isfile(os.path.join(ROOT, "sims", _s, "index.html")), _s

QUIZ = [
    ("問1　歯こうのpHがいくつ以下になると、歯がとけはじめる？",
     f"<b>pH{SRC['PH']}以下</b>。数字が小さいほど、酸性が強いという意味です。"),
    ("問2　とけた歯を、元にもどしてくれるものは？",
     "<b>だ液（つば）</b>。酸を弱めて、カルシウムやリン酸で、とけた所を直してくれます（再石灰化）。"),
    ("問3　子どもの歯（乳歯）は、ぜんぶで何本？",
     f"<b>{SRC['BABY']}本</b>。上に10本、下に10本です。"),
    ("問4　大人の歯（永久歯）は、親知らずをのぞいて何本？",
     f"<b>{SRC['PERM']}本</b>。親知らずが4本ぜんぶ生えると、{SRC['ALL']}本になります。"),
    ("問5　ねる前に、あまい物を食べてそのままねると、よくないのはなぜ？",
     "<b>ねている間は、だ液がへる</b>から。酸が、歯の表面に長くとどまってしまいます。"),
]

ARTICLE = f"""
<h2>このシミュレーターでできること</h2>
<ol>
<li><b>歯医者さん体験</b>：ミラーで10本の歯を見て、歯こうとむし歯を見つけます。歯こうはブラシでみがき、むし歯には白いつめ物をします。さいごに、歯がキラッと光ります。</li>
<li><b>むし歯のしくみ</b>：おやつの回数・食べる長さ・歯みがきを変えると、1日のうち「歯がとけている時間」がどう変わるかを、グラフで見られます。</li>
<li><b>歯の数と生えかわり</b>：年れいを動かすと、乳歯から永久歯に変わっていくようすが見られます。むし歯のある子の割合が、昔からどれだけへったかも、国の調査の数字で見られます。</li>
</ol>
<p>指でうまくなぞれないときは、「お手本（じどう）」をおすと、今の作業を代わりにやってくれます。ゆっくりで、だいじょうぶです。</p>

<h2>歯医者さんは、口の中で何をしているの？</h2>
<p>結論から言うと、<b>よく見て、よごれを取り、こまった所を直す</b>人です。上のゲームでは、それを3つにしました。</p>
<ul>
<li><b>見る</b>：小さなミラーを使うと、歯のうら側や、おくの歯まで見えます。</li>
<li><b>よごれを取る</b>：歯の表面には「歯こう（プラーク）」がつきます。日本歯科医師会のページによると、歯こうは、むし歯菌がつくるネバネバで歯にくっついていて、うがいでは取れません。だから、歯ブラシでこすって取ります。</li>
<li><b>直す</b>：ゲームでは、むし歯の所をきれいにして、白いつめ物を入れ、光でかためました。本物の治療は、むし歯の大きさや場所でやり方が変わります。</li>
</ul>
<p>日本歯科医師会のページには、歯の表面が白くにごったくらいの「はじまりのむし歯」なら、だ液のはたらきで元にもどることがある、と書かれています。早く見つけるほど、かんたんにすみます。歯医者さんは、こわい所ではなく、<b>歯を守るのを手つだってくれる所</b>です。</p>

<h2>むし歯のしくみ：とける（脱灰）と、もどる（再石灰化）</h2>
<p>結論から言うと、<b>歯は、食べるたびに少しとけて、だ液で元にもどっています</b>。とけるほうが多くなったとき、むし歯になります。</p>
<ol>
<li><b>酸ができる</b>：歯こうの中の細菌が、食べ物や飲み物の糖分を取りこんで、酸を出します。</li>
<li><b>とける（脱灰）</b>：文部科学省の資料によると、歯こうの中のpHが<b>{SRC['PH']}以下</b>になると、歯がとけはじめます。pHは、酸性の強さをあらわす数字で、小さいほど酸性が強いという意味です。</li>
<li><b>もどる（再石灰化）</b>：pHは、ずっと低いままではありません。だ液の力で、元にもどっていきます。厚生労働省のページによると、だ液は、酸を弱めて中性に近づけ、カルシウムやリン酸で、とけた歯を直します。</li>
<li><b>バランスがくずれる</b>：あまい物をたえず食べていると、もどる時間が足りなくなり、とけるほうが大きくなります。これが、むし歯のはじまりです。</li>
</ol>
<p>食べた後に歯こうのpHが下がって、ゆっくり元にもどるグラフは、研究した人の名前から「ステファン曲線（ステファンカーブ）」とよばれています。下がり方やもどり方は、人や食べ物によって大きくちがうことが、日本の研究でもたしかめられています。上の②のグラフは、その形をまねて、このページの設定でかいたものです。</p>

<h2>だらだら食べは、なぜよくない？</h2>
<p>結論から言うと、<b>もどる時間がなくなるから</b>です。文部科学省の資料には、砂糖をふくむ食べ物の「食べ方」について、次のように書かれています。</p>
<ul>
<li>食事のときより、<b>間食（おやつ）のとき</b>にとると、むし歯がふえる。とくに<b>ねる前</b>は、あぶない。ねている間は、だ液がへって、酸が歯の表面に長くとどまるため。</li>
<li>歯に<b>くっつきやすい</b>おやつは、口の中に糖分が長くのこる。</li>
<li><b>何度も、ばらばらの時間に</b>とると、むし歯がふえる。pHが元にもどりかけたときに、また酸がつくられて、歯がとけつづけるため。だから、おやつは時間をあけて、決まった時間にとる。</li>
</ul>
<p>上の②で、ためしてみましょう。このページの設定で計算すると、次のようになります。</p>
{case_table()}
<p>おやつが1回から5回になると、とけている時間は{hm(U[0])}から{hm(U[2])}にふえます。1回のおやつを60分かけて食べると{hm(U[3])}。ねる前にあまい物を食べると{hm(U[4])}です。この時間は、<b>設定（めやす）で計算した数字</b>で、本当の口の中をはかったものではありません。「回数が多いほど・長いほど・ねる前ほど、とける時間がのびる」という向きを、見てください。</p>

<h2>歯みがきは、いつする？</h2>
<p>日本歯科医師会のページでは、<b>「食べたらみがく」が基本</b>とされています。食事をすると、すぐに歯こうの中の細菌が酸をつくるからです。ただ、1日に5回も6回もみがくのは、むずかしいですよね。同じページでは、<b>朝ごはんの後・昼ごはんかおやつの後・ねる前</b>でじゅうぶん、と説明されています。</p>
<ul>
<li><b>ねる前</b>がとくに大切です。ねている間は、だ液が出にくく、細菌がはたらきやすいからです。</li>
<li><b>歯と歯の間</b>は、歯ブラシだけでは取りきれません。デンタルフロス（糸ようじ）などを使います。使い方は、歯医者さんで教えてもらえます。</li>
<li>歯みがき剤には、ふつう<b>フッ化物</b>が入っています。フッ化物は、歯を酸にとけにくくします。厚生労働省の研究班のマニュアルによると、歯のもとの成分は約pH{SRC['PH']}以下でとけるほうが勝ちますが、フッ化物でできる成分は約pH{SRC['PH_F']}まで、そうなりません。</li>
</ul>
<p>②のグラフで歯みがきを切りかえると、とけている時間が変わります。ただし、歯みがきでpHがどれだけ変わるかは、このページの設定（めやす）です。「みがけば、あまい物をいくら食べてもいい」という意味ではありません。</p>

<h2>歯の数：子どもは{SRC['BABY']}本、大人は{SRC['PERM']}本と親知らず</h2>
<p>文部科学省の資料によると、乳歯は上10本・下10本の<b>{SRC['BABY']}本</b>。永久歯は、親知らずをのぞくと上14本・下14本の<b>{SRC['PERM']}本</b>です。親知らず（第3大臼歯）は、ふつう上下左右に1本ずつで{SRC['WIS']}本。ぜんぶ生えると{SRC['ALL']}本になりますが、もともとない人や、4本そろわない人もいます。</p>
{grow_table()}
<p>永久歯が生えそろう時期は、資料によって「12歳ごろ」とも「15歳前後」とも書かれています。生える時期は、人によって数か月ちがうこともあります。日本歯科医師会のページには、6歳前後から12歳ごろにかけて生えかわりが進む、と書かれています。乳歯が先に生えるのは、小さなあごに合った歯で、早くから食べ物をかめるようにするためです。</p>
<p>江戸川区のページには、6歳ごろに生える「6歳臼歯」は、生えて2〜3年の間は弱く、むし歯になりやすい、と書かれています。生えたばかりの歯ほど、ていねいにみがきましょう。</p>

<h2>むし歯のある子は、昔より大きくへった</h2>
<p>結論から言うと、<b>今の子どもは、昔の子どもより、ずっとむし歯が少ない</b>です。文部科学省は、毎年、学校の健康しんだんの結果を集めています（学校保健統計調査）。令和7年度は、子ども全体の{SRC['P_KENKO']}%にあたる{SRC['N_KENKO']:,}人の結果から計算されました。</p>
{car_table()}
<p>「むし歯のある子」には、もう治した子もふくまれます。{CAR['sho'][1]}年度の小学校では{CAR['sho'][2]:.2f}%。ほとんど全員に、むし歯があったことになります。令和7年度は{CAR['sho'][6]:.2f}%で、どの学校でも、調査がはじまってからいちばん少なくなりました。なお、令和2〜5年度は、調べた時期がちがうため、ほかの年度とはくらべられないと、文部科学省は説明しています（表には入れていません）。</p>
<p>12歳の子の「むし歯の平均の本数」（治した歯・ぬけた歯もふくむ）も、厚生労働省の資料によると、{SRC['DMF0_Y']}の<b>{SRC['DMF0']:.2f}本</b>から、{SRC['DMF1_Y']}の<b>{SRC['DMF1']:.2f}本</b>へと、へっています。むし歯のある12歳の子の割合は、{SRC['CF0']}%から{SRC['CF1']}%になりました。</p>

<h2>使った数字</h2>
{const_table()}

<h2>たしかめクイズ</h2>
<div class="hs-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること（めやす）</h2>
<ul>
<li>②のグラフは、pHが「下がる・もどる」を、かんたんな式でかいたものです。本当の動きは、人・食べ物・だ液の量・歯こうの量で、大きくちがいます。</li>
<li>何も食べていないときのpH、下がる深さ、もどる速さ、ねている間のおそさ、歯みがきのきき方、食事やおやつの時刻は、すべて設定です。</li>
<li>「pH{SRC['PH']}より下の時間」が長いほどむし歯になりやすい、という向きを見るためのもので、「何分ならだいじょうぶ」という線はありません。</li>
<li>①の絵は、下の乳歯10本を上から見たイメージです。むし歯や歯こうの数・場所は、ゲームのために決めました。</li>
<li>つめる作業は、おしたままで進むようにしています。本物の治療は、もっとたくさんの手じゅんがあり、むし歯の大きさで変わります。</li>
<li>③の絵で、歯が1本ずつ生えかわる順番は、資料の時期をもとにしためやすです。</li>
<li>ゲームの点数と星は、すべて設定です。</li>
</ul>

<h2>まとめ：歯は、毎日とけて、毎日もどっている</h2>
<p>歯こうのpHが{SRC['PH']}以下になると、歯はとけはじめます。でも、だ液が元にもどしてくれます。だから大事なのは、<b>だらだら食べないこと・ねる前にみがくこと・歯こうを取ること</b>です。むし歯のある子は、昔よりずっとへりました。歯医者さんは、歯を見て、よごれを取り、こまった所を直してくれる人です。いたくなる前に見てもらうと、かんたんにすみます。歯がいたいとき、気になるときは、がまんしないで、おうちの人と歯医者さんへ行ってみましょう。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "文部科学省「『生きる力』をはぐくむ学校での歯・口の健康づくり」（学校歯科保健参考資料）第2章 歯・口の健康づくりの理論と基礎知識 " +
    a("https://www.mext.go.jp/component/a_menu/education/detail/__icsFiles/afieldfile/2011/06/23/1306939_03.pdf") +
    " （歯こう内のpHが5.5以下になると歯がとけはじめる（脱灰）。だ液の力などで元のpHにもどり、再石灰化がおこる。ダラダラ食べ。間食・ねる前・回数とむし歯。乳歯は上下10本ずつ計20本、永久歯は親知らずをのぞくと上下14本ずつ計28本。生後6か月ごろ生えはじめ、2歳半から3歳ごろに生えそろう。12歳ごろに永久歯列が完成）",
    "厚生労働省 e-ヘルスネット「むし歯の特徴・原因・進行」 " + a("https://kennet.mhlw.go.jp/information/information/teeth/h-02-001.html") +
    " （細菌が糖分から酸を出し、歯がとかされる（脱灰）。だ液は酸を緩衝して中性に近づけ、カルシウムやリン酸で歯を修復する（再石灰化）。糖分をとる回数が多いと、脱灰された状態がつづく）",
    "公益財団法人 8020推進財団「Part1 むし歯は、こうしてできる」 " + a("https://www.8020zaidan.or.jp/10th_8020/part1/02.html") +
    " （歯こうがついた歯面のpHが5.5以下になると歯がとけはじめる。白くにごった所は、歯みがきやだ液のはたらきで修復が期待できる）",
    "日本歯科医師会 テーマパーク8020「むし歯」「むし歯の予防法」 " + a("https://www.jda.or.jp/park/trouble/index02.html") + " ・ " + a("https://www.jda.or.jp/park/trouble/index02_02.html") +
    " （プラークはうがいでは取れず、歯ブラシでこすり取る。「食べたらみがく」が基本。朝食後・昼食後かおやつの後・就寝前。ねている間はだ液が出にくい。だらだら食べ。歯みがき剤のフッ化物。はじまりのむし歯と再石灰化）",
    "日本歯科医師会「歯の健康シンポジウム2019秋 第1部」 " + a("https://www.jda.or.jp/asahiruban/vol44/symposium/") +
    " （食事でpHが下がり歯がとけはじめる（脱灰）。時間がたつと、だ液の緩衝能で中性にもどり修復される（再石灰化）。間食を何度もとるとpHがもどりきらない。ねる前のおやつ）",
    "日本歯科医師会 テーマパーク8020「歯とお口の発生と育ち方」 " + a("https://www.jda.or.jp/park/function/teeth-grow.html") +
    " （さいしょの乳歯は生後6〜8か月に下の中央から。6歳前後にさいしょの永久歯。9〜12歳ごろに側方歯群が生えかわり、第2大臼歯が生えて永久歯の歯ならびが完成。20歳ごろに親知らずが生える場合もある）",
    "日本歯科医師会 テーマパーク8020「親知らず」 " + a("https://www.jda.or.jp/park/trouble/wisdom-tooth.html") +
    " （親知らずは第3大臼歯。永久歯は通常15歳前後で生えそろう。親知らずはおおむね10代後半から20代前半。上下左右の計4本だが、ない人や4本そろわない人もいる）",
    "公益財団法人 8020推進財団「歯の本数の数え方」 " + a("https://www.8020zaidan.or.jp/what/count.html") +
    " （乳歯は全部で20本。永久歯は親知らず4本をふくめて全部生えそろうと32本。人により28〜32本）",
    "江戸川区「6歳臼歯」 " + a("https://www.city.edogawa.tokyo.jp/e052/kenko/kenko/kenkodukuri/shika/kodomo/kyushi.html") +
    " （乳歯のいちばんおくの、もっとおくに生える。生えて2・3年の間は弱く、むし歯になりやすい）",
    "文部科学省「令和7年度学校保健統計（学校保健統計調査の結果）」（令和8年2月13日公表） " + a("https://www.mext.go.jp/content/20260213-mxt_chousa01-000046876_1.pdf") +
    " （むし歯（う歯）の者の割合：幼稚園19.44%・小学校30.83%・中学校25.23%・高等学校32.77%で、いずれも過去最小。過去最大の年度と割合。平成27年度・令和元年度・令和6年度の値。健康状態の抽出率25.4%・3,143,588人。令和2〜5年度はほかの年度と比較できない）",
    "厚生労働省 医政局歯科保健課「う蝕罹患の現状」（第1回 歯科口腔保健の推進に係るう蝕対策ワーキンググループ 資料3・平成30年9月12日） " + a("https://www.mhlw.go.jp/content/10801000/000358782.pdf") +
    " （12歳児の1人平均う歯数は4.30本（平成元年）→0.84本（平成28年）、う蝕有病率は88.3%→35.5%。12歳児は学校保健統計調査）",
    "厚生労働科学研究班 編「フッ化物洗口マニュアル（2022年版）」 " + a("https://www.mhlw.go.jp/content/001037973.pdf") +
    " （ヒドロキシアパタイトは約pH5.5以下の酸性環境下で脱灰が再石灰化を上回る。フルオロアパタイトは約pH4.5まではその状況が生じない）",
    "篠宮眞琴「食品の歯垢pHにおよぼす影響とその個体差に関する研究 第1編 摂取後歯垢pH変化（Stephan曲線）の定量的指標」口腔衛生学会雑誌 32巻4号 315-324（1982） " +
    a("https://www.jstage.jst.go.jp/article/jdh1952/32/4/32_4_315/_article/-char/ja") +
    " （食べた後に歯こうのpHが下がり、ゆっくり元にもどる変化を「Stephan曲線」とよぶ。下がり方・もどり方は、食べ物と人によってちがう）",
    f"②のグラフの形（何も食べていないときのpH {K['REST']}、下がっていく先のpH、下がる速さ・もどる速さ、ねている間のおそさ、歯みがきのきき方、食事・おやつ・歯みがきの時刻）、"
    "①のむし歯・歯こうの数と場所、作業にかかる時間、点数と星、③の絵で歯が生えかわる順番は、このページで決めた設定（めやす）です。「pH5.5より下の時間」は、この設定で計算した数字です。",
]

STAGE = r"""
<style>
.panel h2.hs-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.hs-h:first-child{margin-top:0}
.hs-req{border:1.5px solid #9fd6cc;background:#f1fbf8;border-radius:14px;padding:12px 14px;margin:12px 0 0;max-width:680px}
.hs-req b{display:block;font-size:12.5px;color:#14705f;letter-spacing:.04em}
.hs-req blockquote{margin:6px 0 0;padding:0 0 0 12px;border-left:4px solid #3fb9a3;font-size:17px;font-weight:800;color:var(--ink);line-height:1.5}
.hs-lead2{font-size:13px;color:var(--ink-2);margin:10px 0 0;max-width:680px;line-height:1.75}
.hs-steps{display:flex;flex-wrap:wrap;gap:5px;margin:0 0 10px}
.hs-steps span{font-size:12px;font-weight:800;border-radius:999px;padding:5px 10px;border:1.5px solid var(--line);color:var(--ink-3);background:#fff}
.hs-steps span.on{background:#dff5ef;border-color:#2aa58f;color:#0e5a4c}
.hs-steps span.ok{background:#eef6ff;border-color:#8fb8e8;color:#2a5a94}
.hs-say{background:#fff;border:2px solid #9fd6cc;border-radius:16px;padding:11px 14px;margin:0 0 10px;font-weight:700;line-height:1.7;font-size:14.5px;overflow-wrap:anywhere}
.hs-say small{display:block;font-size:12px;color:#14705f;font-weight:800}
.hs-chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 0;align-items:center}
.hs-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink);min-height:42px}
.hs-chips button.on{background:#dff5ef;border-color:#2aa58f;color:#0e5a4c}
.hs-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;min-width:3.6em}
#hsWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #b9ddd6;background:#e9f7f4;max-width:520px;margin:0 auto}
#hsMain{display:block;width:100%;aspect-ratio:1/1;touch-action:none;cursor:crosshair;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;outline-offset:-3px}
.hs-hud{position:absolute;left:8px;top:8px;font-weight:800;color:#fff;background:rgba(14,74,64,.86);border-radius:12px;padding:6px 11px;line-height:1.35;pointer-events:none;font-size:12.5px;max-width:70%}
.hs-hud b{font-size:15px;display:block}
.hs-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.hs-stat{font-size:13.5px;font-weight:800;color:#0e5a4c;background:#e6f7f3;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.7;overflow-wrap:anywhere}
.hs-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.hs-ctrl .btn{width:auto;padding:11px 16px;min-height:46px}
.hs-ctrl .btn:disabled{opacity:.45;cursor:default}
.hs-card{border:1.5px solid #9fd6cc;background:#fff;border-radius:14px;padding:12px 14px;margin:10px 0 0;line-height:1.7;font-size:14px;overflow-wrap:anywhere}
.hs-card b.st{font-size:20px;letter-spacing:.06em;color:#e0a100}
.hs-card small{color:var(--ink-2)}
.hs-sum{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:10px}
.hs-sum div{background:#e6f7f3;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.hs-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.hs-sum b{display:block;font-size:18px;color:#0e5a4c;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.hs-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.hs-note{font-size:13.5px;color:var(--ink);background:#e6f7f3;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.75;overflow-wrap:anywhere}
#hsPh,#hsArch,#hsCar{display:block;width:100%;aspect-ratio:16/8;border-radius:14px;background:#fbfffe;border:1px solid var(--line);margin-top:12px;touch-action:pan-y}
.hs-sl{margin-top:10px}
.hs-sl label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:13px}
.hs-sl label b{font-size:13.5px;color:#14705f;font-variant-numeric:tabular-nums;text-align:right}
.hs-sl input[type=range]{width:100%;height:32px;accent-color:#2aa58f}
.hs-chk{display:flex;align-items:center;gap:8px;font-weight:800;font-size:13.5px;margin:10px 0 0;min-height:42px;cursor:pointer}
.hs-chk input{width:22px;height:22px;accent-color:#2aa58f;flex:none}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:520px}.article .tbl-scroll table.hs-wide{min-width:640px}
.hs-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.hs-quiz summary{cursor:pointer;font-weight:700}
.hs-quiz p{margin:8px 0 2px}
@media (max-width:640px){#hsPh,#hsArch,#hsCar{aspect-ratio:4/3}.hs-ctrl .btn{padding:11px 13px}.hs-sum{grid-template-columns:repeat(2,minmax(0,1fr))}.hs-sum b{font-size:16.5px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="hs-h">① 歯医者さん体験（見る → みがく → つめる）</h2>
    <div class="hs-steps" id="hsSteps" aria-label="作業の順番"></div>
    <p class="hs-say" id="hsSay" aria-live="polite"></p>
    <div id="hsWrap">
      <canvas id="hsMain" tabindex="0" aria-label="口の中を上から見た絵。下の歯が10本ならんでいます。指でなぞると、ミラーで歯を見たり、ブラシでみがいたり、つめ物をしたりできます"></canvas>
      <div class="hs-hud" id="hsHud"></div>
    </div>
    <p class="hs-hint" id="hsHint"></p>
    <p class="hs-stat" id="hsStat" aria-live="polite"></p>
    <div class="hs-ctrl">
      <button class="btn btn-primary" id="hsNext" type="button"></button>
      <button class="btn btn-ghost" id="hsAuto" type="button">🤖 お手本（じどう）</button>
      <button class="btn btn-ghost" id="hsRedo" type="button">↺ さいしょからやり直す</button>
    </div>
    <div id="hsRes"></div>

    <h2 class="hs-h">② むし歯のしくみ：1日のうち、歯がとけている時間は？</h2>
    <div class="hs-sl"><label for="phN"><span>🍬 あまいおやつの回数</span><b id="phNT"></b></label><input type="range" id="phN" min="0" max="6" step="1" value="1"></div>
    <div class="hs-sl"><label for="phD"><span>⏱ 1回のおやつにかける時間</span><b id="phDT"></b></label><input type="range" id="phD" min="5" max="90" step="1" value="7"></div>
    <div class="hs-chips" id="phB"><span class="hs-lab">歯みがき</span>
      <button type="button" data-b="none">みがかない</button>
      <button type="button" data-b="ampm" class="on">朝とねる前</button>
      <button type="button" data-b="every">食べたらすぐ</button>
    </div>
    <label class="hs-chk"><input type="checkbox" id="phNight"><span>🌙 ねる前の歯みがきの後に、あまい物を食べる</span></label>
    <canvas id="hsPh" aria-label="1日の歯こうのpHのグラフ。食べるたびに下がり、pH5.5より下の赤い所で歯がとけはじめ、だ液で元にもどります"></canvas>
    <div class="hs-ctrl"><button class="btn btn-ghost" id="phPlay" type="button">▶ 1日をさいせいする</button></div>
    <div class="hs-sum">
      <div><span>pH5.5より下の時間</span><b id="phU"></b><small>歯がとけはじめる時間（設定で計算）</small></div>
      <div><span>pH5.5より下になった回数</span><b id="phC"></b><small>1日のうち</small></div>
      <div><span>いちばん低いpH</span><b id="phM"></b><small>小さいほど酸性が強い</small></div>
    </div>
    <p class="hs-note" id="phNote" aria-live="polite"></p>
    <p class="hs-hint">※ 「pH5.5以下で歯がとけはじめる」は、文部科学省などの資料の数字です。グラフの下がる深さ・もどる速さ・歯みがきのきき方は、このページの設定（めやす）で、本当の口の中をはかったものではありません。</p>

    <h2 class="hs-h">③ 歯の数と生えかわり・むし歯のある子の割合</h2>
    <div class="hs-sl"><label for="agA"><span>🎂 年れい</span><b id="agAT"></b></label><input type="range" id="agA" min="0" max="22" step="0.5" value="7"></div>
    <canvas id="hsArch" aria-label="上の歯と下の歯のならびの絵。年れいを動かすと、乳歯から永久歯に生えかわっていきます"></canvas>
    <p class="hs-note" id="agNote" aria-live="polite"></p>
    <p class="hs-hint">※ 時期は、日本歯科医師会と文部科学省の資料のものです。絵の中で、歯が1本ずつ変わる順番は、めやすです。生える時期は、人によってちがいます。</p>
    <div class="hs-chips" id="hsSch"><span class="hs-lab">学校</span></div>
    <canvas id="hsCar" aria-label="むし歯のある子の割合の棒グラフ。いちばん多かった年度と、令和7年度をくらべます"></canvas>
    <p class="hs-note" id="carNote" aria-live="polite"></p>
    <div class="hs-sum">
      <div><span>12歳の、むし歯の平均の本数</span><b id="dmA"></b><small id="dmAS"></small></div>
      <div><span>12歳の、むし歯の平均の本数</span><b id="dmB"></b><small id="dmBS"></small></div>
      <div><span>へった本数（計算）</span><b id="dmC"></b><small>上の2つを引き算</small></div>
    </div>
    <p class="hs-hint">※ 棒グラフは、文部科学省「令和7年度学校保健統計」の数字です（治した歯もふくむ）。12歳の平均の本数は、厚生労働省の資料の数字です（もとは学校保健統計調査）。</p>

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
  const D = __CONST__, K = D.K, SRC = D.SRC, CAR = D.CAR;
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const sm = (t, a, b) => { const x = clamp((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
  const TAU = Math.PI * 2;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  let RM = !!(MQ && MQ.matches); if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { RM = e.matches; });
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  let sd = 20261218; const rnd = () => { sd = (sd * 1664525 + 1013904223) >>> 0; return sd / 4294967296; };
  const hm = m => { const h = Math.floor(m / 60), r = m % 60; return (h ? h + '時間' : '') + (r || !h ? r + '分' : ''); };
  const hhmm = t => Math.floor(t / 60) + ':' + String(t % 60).padStart(2, '0');
  function fit(c) { const r = c.getBoundingClientRect(), d = Math.min(2, window.devicePixelRatio || 1), w = Math.max(10, Math.round(r.width)), h = Math.max(10, Math.round(r.height));
    if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); } const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); return [w, h, g]; }
  function rr(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  function star(g, x, y, r, a) { if (a <= 0.01) return; g.save(); g.globalAlpha = Math.min(1, a); g.fillStyle = '#fff'; g.strokeStyle = 'rgba(120,200,255,.9)'; g.lineWidth = 1; g.beginPath();
    for (let i = 0; i < 8; i++) { const q = i * TAU / 8, rr2 = i % 2 ? r * 0.28 : r; i ? g.lineTo(x + Math.cos(q) * rr2, y + Math.sin(q) * rr2) : g.moveTo(x + Math.cos(q) * rr2, y + Math.sin(q) * rr2); } g.closePath(); g.fill(); g.stroke(); g.restore(); }

  // ---------- ② 1日のpH（Python の simulate と同じ手順） ----------
  function plan(o) {
    const ev = K.MEALS.map(s => ({ s, d: K.MEAL_D, pm: K.PM_MEAL, k: 'meal' }));
    K.SLOTS.slice(0, o.n).slice().sort((a, b) => a - b).forEach(s => ev.push({ s, d: o.dur, pm: K.PM_SNACK, k: 'snack' }));
    const br = new Set();
    if (o.brush === 'ampm') { br.add(K.AM); br.add(K.BED); }
    else if (o.brush === 'every') { ev.forEach(e => br.add((e.s + e.d + K.AFTER) % 1440)); br.add(K.BED); }
    if (o.night) ev.push({ s: K.NSNACK, d: K.NSNACK_D, pm: K.PM_SNACK, k: 'night' });
    return { ev, br };
  }
  function simulate(o) {
    const { ev, br } = plan(o), ph = new Float64Array(1440); let p = K.REST, last = -1;
    for (let m = 0; m < 1440 * 3 + 360; m++) {
      const tod = m % 1440, day = Math.floor(m / 1440) * 1440;
      if (br.has(tod)) last = m;
      const q = last < 0 ? 1 : Math.min(1, K.Q0 + (m - last) / K.REGROW * (1 - K.Q0));
      let tg = null;
      for (const e of ev) { const a = day + e.s; let en = day + e.s + e.d + K.LINGER; if (last >= a + e.d && last < en) en = last;
        if (a <= m && m < en) { const v = K.REST - (K.REST - e.pm) * q; if (tg === null || v < tg) tg = v; } }
      if (tg !== null) p += (tg - p) / K.TF;
      else { const sleep = tod >= K.SLEEP[0] || tod < K.SLEEP[1]; p += (K.REST - p) / (K.TR * (sleep ? K.NIGHT : 1)); }
      if (m >= 1440 * 2 + 360) ph[m - 1440 * 2 - 360] = p;
    }
    let under = 0, dips = 0, mn = 99;
    for (let i = 0; i < 1440; i++) { const v = ph[i]; if (v < SRC.PH) { under++; if (i === 0 || ph[i - 1] >= SRC.PH) dips++; } if (v < mn) mn = v; }
    return { ph, under, dips, min: mn, ev, br: Array.from(br) };
  }
  const R = { o: { n: 1, dur: 7, brush: 'ampm', night: false }, r: null, play: -1, pt: [] };
  const kOf = tod => (tod - 360 + 1440) % 1440;
  function drawPh() {
    const c = $('hsPh'), [w, h, g] = fit(c), r = R.r, L = 30, Rr = 8, T = 30, B = 22, X = k => L + (w - L - Rr) * k / 1440, Y = p => T + (h - T - B) * (7.4 - p) / 3.2;
    g.clearRect(0, 0, w, h);
    g.fillStyle = 'rgba(40,60,120,.08)'; g.fillRect(X(kOf(K.SLEEP[0])), T, X(1440) - X(kOf(K.SLEEP[0])), h - T - B);
    g.font = '700 10.5px ' + FONT; g.textAlign = 'right'; g.textBaseline = 'middle';
    for (const p of [5, 6, 7]) { g.strokeStyle = 'rgba(0,0,0,.08)'; g.lineWidth = 1; g.beginPath(); g.moveTo(L, Y(p)); g.lineTo(w - Rr, Y(p)); g.stroke(); g.fillStyle = '#6b7780'; g.fillText('pH' + p, L - 3, Y(p)); }
    g.textAlign = 'center'; g.textBaseline = 'top';
    for (let i = 0; i <= 8; i++) { const k = i * 180, hr = (6 + i * 3) % 24; g.fillStyle = '#6b7780'; g.fillText(hr + '時', clamp(X(k), L + 8, w - Rr - 10), h - B + 5); g.strokeStyle = 'rgba(0,0,0,.06)'; g.beginPath(); g.moveTo(X(k), T); g.lineTo(X(k), h - B); g.stroke(); }
    const y55 = Y(SRC.PH), end = R.play >= 0 ? Math.floor(R.play) : 1439;
    for (let k = 0; k <= end; k++) { const v = r.ph[k], x0 = X(k), x1 = X(k + 1); if (v < SRC.PH) { g.fillStyle = 'rgba(232,76,90,.55)'; g.fillRect(x0, y55, x1 - x0 + 0.6, Y(v) - y55); } else { g.fillStyle = 'rgba(70,170,220,.16)'; g.fillRect(x0, Y(v), x1 - x0 + 0.6, y55 - Y(v)); } }
    g.strokeStyle = '#d23c4b'; g.setLineDash([5, 4]); g.lineWidth = 1.5; g.beginPath(); g.moveTo(L, y55); g.lineTo(w - Rr, y55); g.stroke(); g.setLineDash([]);
    g.fillStyle = '#b02a39'; g.textAlign = 'right'; g.textBaseline = 'middle'; g.font = '800 10.5px ' + FONT; g.fillText('5.5', L - 3, y55); g.textAlign = 'left'; g.textBaseline = 'bottom'; g.fillText('赤い所 ＝ pH' + SRC.PH + 'より下（歯がとけはじめる）', L + 5, h - B - 4);
    g.strokeStyle = '#17786a'; g.lineWidth = 2.2; g.lineJoin = 'round'; g.beginPath(); for (let k = 0; k <= end; k++) { const x = X(k), y = Y(r.ph[k]); k ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke();
    g.font = '13px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle';
    for (const e of r.ev) g.fillText(e.k === 'meal' ? '🍚' : e.k === 'night' ? '🍫' : '🍬', X(kOf(e.s)) + 4, 10);
    g.font = '11px ' + FONT; for (const b of r.br) g.fillText('🪥', X(kOf(b)), 23);
    g.fillText('🌙', X(kOf(K.SLEEP[0])) + 12, T + 9);
    if (R.play >= 0) { const k = Math.min(1439, Math.floor(R.play)), v = r.ph[k], x = X(k), y = Y(v), bad = v < SRC.PH;
      for (const q of R.pt) { g.globalAlpha = clamp(q.l, 0, 1); g.fillStyle = q.bad ? '#e84c5a' : '#3aa7e0'; g.beginPath(); g.arc(q.x, q.y, 2.2, 0, TAU); g.fill(); } g.globalAlpha = 1;
      g.fillStyle = bad ? '#e84c5a' : '#17786a'; g.beginPath(); g.arc(x, y, 5.5, 0, TAU); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 2; g.stroke();
      const s = hhmm((360 + k) % 1440) + '　' + (bad ? 'とけている…' : v < K.REST - 0.15 ? 'だ液で、もどっている' : 'おちついている'); g.font = '800 11.5px ' + FONT; const tw = g.measureText(s).width + 14, bx = clamp(x - tw / 2, L, w - Rr - tw), by = bad ? y + 10 : y - 30;
      g.fillStyle = bad ? '#fde8ea' : '#e3f4fb'; rr(g, bx, by, tw, 20, 9); g.fill(); g.fillStyle = bad ? '#b02a39' : '#1b5f85'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(s, bx + 7, by + 10.5);
      if (!bad && v > K.REST - 0.15 && !RM) star(g, x + 9, y - 9, 6, 0.5 + 0.5 * Math.sin(R.play * 0.2));
      R.px = x; R.py = y; R.bad = bad; R.rec = v < K.REST - 0.15; }
  }
  let praf = 0, plast = 0;
  function ploop(ts) { praf = 0; const dt = Math.min(0.05, plast ? (ts - plast) / 1000 : 0.016); plast = ts; R.play += dt * 1440 / 9;
    if (!RM && R.px !== undefined && (R.bad || R.rec) && R.pt.length < 40) R.pt.push({ x: R.px + (Math.random() - 0.5) * 14, y: R.py + (R.bad ? 4 : -22), vy: R.bad ? 26 : 22, l: 0.8, bad: R.bad });
    for (const q of R.pt) { q.y += q.vy * dt; q.l -= dt * 1.4; } R.pt = R.pt.filter(q => q.l > 0);
    if (R.play >= 1440) { R.play = -1; R.pt.length = 0; plast = 0; $('phPlay').textContent = '▶ 1日をさいせいする'; drawPh(); return; }
    drawPh(); praf = requestAnimationFrame(ploop); }
  function playPh() { if (praf) { cancelAnimationFrame(praf); praf = 0; R.play = -1; R.pt.length = 0; plast = 0; $('phPlay').textContent = '▶ 1日をさいせいする'; drawPh(); return; }
    if (RM) { R.play = -1; drawPh(); return; } R.play = 0; plast = 0; $('phPlay').textContent = '■ とめる'; praf = requestAnimationFrame(ploop); }
  function phUi() {
    const o = R.o; o.n = +$('phN').value; o.dur = +$('phD').value; o.night = $('phNight').checked; R.r = simulate(o);
    $('phNT').textContent = o.n + '回'; $('phDT').textContent = o.dur + '分' + (o.dur >= 30 ? '（だらだら食べ）' : '');
    $('phB').querySelectorAll('button').forEach(b => b.classList.toggle('on', b.dataset.b === o.brush));
    const r = R.r; $('phU').textContent = hm(r.under); $('phC').textContent = r.dips + '回'; $('phM').textContent = r.min.toFixed(1);
    const base = simulate({ n: 1, dur: 7, brush: 'ampm', night: false }).under, df = r.under - base;
    $('phNote').textContent = '🦷 この1日は、24時間のうち ' + hm(r.under) + '（' + (r.under / 14.4).toFixed(1) + '%）が、pH' + SRC.PH + 'より下でした。' +
      (df > 0 ? '「おやつ1回・朝とねる前にみがく」の日より ' + hm(df) + ' 長くなっています。' : df < 0 ? '「おやつ1回・朝とねる前にみがく」の日より ' + hm(-df) + ' 短くなっています。' : '「おやつ1回・朝とねる前にみがく」の日と同じです。') +
      (o.night ? ' ねている間は、だ液がへるので、もどるのがおそくなります。' : o.dur >= 30 && o.n > 0 ? ' 長く食べていると、もどる時間がありません。' : '') + '（設定で計算しためやす）';
    drawPh();
  }
  ['phN', 'phD'].forEach(id => $(id).addEventListener('input', phUi)); $('phNight').addEventListener('change', phUi);
  $('phB').querySelectorAll('button').forEach(b => b.addEventListener('click', () => { R.o.brush = b.dataset.b; phUi(); }));
  $('phPlay').addEventListener('click', playPh);

  // ---------- ① 歯医者さん体験 ----------
  const cv = $('hsMain'), PH = ['look', 'brush', 'fill', 'done'], PHN = { look: '① ミラーで見る', brush: '② みがく', fill: '③ つめる', done: '④ ぴかぴか！' };
  const NM = { m: 'おく歯', c: '糸切り歯', i: '前歯' };
  const st = { ph: 'look', T: [], pt: [], lb: [], t: 0, ptr: null, t0: 0, sec: 0, used: false, round: 1, res: null, fin: 0, cur: -1 };
  let G = { w: 400, h: 400 };
  const A0 = -0.12 * Math.PI, A1 = 1.12 * Math.PI, CX = 0.5, CY = 0.4, RX = 0.33, RY = 0.4;
  function newPatient() {
    const sum = K.TW.reduce((a, b) => a + b, 0); let acc = 0; st.T = K.TW.map((w, i) => { const t = (acc + w / 2) / sum; acc += w; const a = lerp(A0, A1, t);
      return { i, a, x: CX + RX * Math.cos(a), y: CY + RY * Math.sin(a), r: w * 0.052, kind: w > 1.2 ? 'm' : w > 0.9 ? 'c' : 'i', seen: false, pl: 0, pl0: 0, cav: false, f: 0, pop: 0, ox: (rnd() - 0.5) * 0.5, oy: (rnd() - 0.5) * 0.4, g: rnd() * TAU }; });
    const ix = st.T.map(t => t.i); for (let i = ix.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [ix[i], ix[j]] = [ix[j], ix[i]]; }
    ix.slice(0, K.NCAV).forEach(i => { st.T[i].cav = true; }); ix.slice(K.NCAV, K.NCAV + K.NPLQ).forEach(i => { st.T[i].pl = st.T[i].pl0 = 0.7 + rnd() * 0.3; });
    st.ph = 'look'; st.pt.length = 0; st.lb.length = 0; st.t0 = 0; st.sec = 0; st.used = false; st.res = null; st.fin = 0; st.cur = -1;
  }
  const nSeen = () => st.T.filter(t => t.seen).length;
  const nCav = () => st.T.filter(t => t.cav).length, nPlq = () => st.T.filter(t => t.pl0 > 0).length;
  const foundCav = () => st.T.filter(t => t.cav && t.seen).length, foundPlq = () => st.T.filter(t => t.pl0 > 0 && t.seen).length;
  const plqLeft = () => { const a = st.T.reduce((s, t) => s + t.pl0, 0); return a ? st.T.reduce((s, t) => s + t.pl, 0) / a : 0; };
  const nFilled = () => st.T.filter(t => t.cav && t.f >= 1).length;
  const phaseDone = () => st.ph === 'look' ? nSeen() === st.T.length : st.ph === 'brush' ? plqLeft() < 0.005 : st.ph === 'fill' ? nFilled() === nCav() : true;
  const score = sec => clamp(100 - K.KS * Math.max(0, sec - K.T0), K.SMIN, 100);
  const stars = p => p >= K.STAR[0] ? 5 : p >= K.STAR[1] ? 4 : 3;
  const now = () => (window.performance && performance.now ? performance.now() : Date.now()) / 1000;
  function label(t, s, col) { st.lb.push({ x: t.x, y: t.y - t.r - 0.02, s, col, l: 1.5 }); }
  function bubbles(t, n, col) { if (RM) return; for (let i = 0; i < n && st.pt.length < 90; i++) st.pt.push({ x: t.x + (rnd() - 0.5) * t.r * 2, y: t.y + (rnd() - 0.5) * t.r * 2, vx: (rnd() - 0.5) * 0.12, vy: -0.05 - rnd() * 0.12, r: 0.006 + rnd() * 0.012, l: 0.6 + rnd() * 0.5, col }); }
  function see(t) { if (t.seen) return false; t.seen = true; t.pop = 1; if (t.cav) label(t, 'むし歯 みっけ！', '#8a5a2b'); else if (t.pl0 > 0) label(t, '歯こう みっけ！', '#9a7a00'); else label(t, 'ぴかぴか！', '#14705f'); return true; }
  function scrub(t, amt) { if (!(t.pl > 0)) return false; t.pl = Math.max(0, t.pl - amt); bubbles(t, 2, 'rgba(255,255,255,.9)'); if (t.pl <= 0) { t.pop = 1; label(t, 'つるつる！', '#14705f'); } return true; }
  function fillStep(t, dt) { if (!t.cav || t.f >= 1) return false; const b = t.f; t.f = Math.min(1, t.f + dt / K.FILLT); if (b < 0.34) bubbles(t, 1, 'rgba(150,215,255,.9)'); if (t.f >= 1) { t.pop = 1; label(t, 'なおったよ！', '#14705f'); } return true; }
  function near(x, y, k) { let best = null, bd = 1e9; for (const t of st.T) { const d = Math.hypot(t.x - x, t.y - y); if (d < t.r * k && d < bd) { bd = d; best = t; } } return best; }
  function touch(x, y, dist) { if (!st.t0 && st.ph !== 'done') st.t0 = now();
    if (st.ph === 'look') { for (const t of st.T) if (Math.hypot(t.x - x, t.y - y) < t.r * 1.25 + 0.03) see(t); }
    else if (st.ph === 'brush') { for (const t of st.T) if (Math.hypot(t.x - x, t.y - y) < t.r * 1.2 + 0.035) scrub(t, dist * K.BR); } }
  function pos(e) { const r = cv.getBoundingClientRect(); return { x: (e.clientX - r.left) / r.width, y: (e.clientY - r.top) / r.height }; }
  cv.addEventListener('pointerdown', e => { if (st.ph === 'done') return; e.preventDefault(); try { cv.setPointerCapture(e.pointerId); } catch (_) {} const p = pos(e); st.ptr = { x: p.x, y: p.y, down: true }; touch(p.x, p.y, 0.02); ui(); kick(); });
  cv.addEventListener('pointermove', e => { const p = pos(e); if (!st.ptr) { st.ptr = { x: p.x, y: p.y, down: false }; kick(); return; } const o = st.ptr; if (o.down) { const d = Math.hypot(p.x - o.x, p.y - o.y), n = Math.max(1, Math.ceil(d / 0.03)); for (let i = 1; i <= n; i++) touch(lerp(o.x, p.x, i / n), lerp(o.y, p.y, i / n), d / n); } o.x = p.x; o.y = p.y; if (o.down) ui(); kick(); });
  const up = () => { if (st.ptr) st.ptr.down = false; st.cur = -1; ui(); kick(); };
  cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up); cv.addEventListener('pointerleave', () => { if (st.ptr && !st.ptr.down) { st.ptr = null; kick(); } });
  cv.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); auto(); } });

  function update(dt) {
    st.t += dt; const p = st.ptr;
    if (st.ph === 'fill' && p && p.down) { const t = near(p.x, p.y, 1.5); if (t && t.cav && t.f < 1) { if (!st.t0) st.t0 = now(); st.cur = t.i; if (fillStep(t, dt)) ui(); } else st.cur = -1; }
    for (const t of st.T) if (t.pop > 0) t.pop = Math.max(0, t.pop - dt * 1.6);
    for (const q of st.pt) { q.x += q.vx * dt; q.y += q.vy * dt; q.l -= dt; } st.pt = st.pt.filter(q => q.l > 0);
    for (const q of st.lb) { q.y -= 0.03 * dt; q.l -= dt; } st.lb = st.lb.filter(q => q.l > 0);
    if (st.ph === 'done') st.fin += dt;
  }
  const busy = () => st.pt.length || st.lb.length || (st.ptr && st.ptr.down) || st.T.some(t => t.pop > 0) || (st.ph === 'done' && st.fin < 4 && !RM);
  let raf = 0, last = 0;
  function loop(ts) { raf = 0; const dt = Math.min(0.05, last ? (ts - last) / 1000 : 0.016); last = ts; update(dt); draw(); if (busy()) kick(); else last = 0; }
  function kick() { if (!raf) raf = requestAnimationFrame(loop); }

  function toothPath(g, t, r) { if (t.kind === 'm') rr(g, -r, -r * 0.95, r * 2, r * 1.9, r * 0.5); else if (t.kind === 'c') { g.beginPath(); g.ellipse(0, 0, r * 0.95, r * 0.86, 0, 0, TAU); } else rr(g, -r, -r * 0.62, r * 2, r * 1.24, r * 0.55); }
  function drawTooth(g, t) {
    const w = G.w, x = t.x * w, y = t.y * w, r = t.r * w * (1 + 0.12 * Math.sin(t.pop * Math.PI));
    g.save(); g.translate(x, y); g.rotate(t.a + Math.PI / 2);
    g.shadowColor = 'rgba(90,30,40,.35)'; g.shadowBlur = 6; g.shadowOffsetY = 2; toothPath(g, t, r); const gr = g.createRadialGradient(-r * 0.3, -r * 0.3, r * 0.1, 0, 0, r * 1.3); gr.addColorStop(0, '#ffffff'); gr.addColorStop(1, '#e3ebf1'); g.fillStyle = gr; g.fill();
    g.shadowColor = 'transparent'; g.shadowBlur = 0; g.shadowOffsetY = 0; g.strokeStyle = '#b6c4cf'; g.lineWidth = 1.2; g.stroke();
    if (t.kind === 'm') { g.strokeStyle = 'rgba(150,165,180,.55)'; g.lineWidth = 1.4; g.lineCap = 'round'; g.beginPath(); g.moveTo(-r * 0.5, 0); g.lineTo(r * 0.5, 0); g.moveTo(0, -r * 0.45); g.lineTo(0, r * 0.45); g.stroke(); }
    g.fillStyle = 'rgba(255,255,255,.85)'; g.beginPath(); g.ellipse(-r * 0.38, -r * (t.kind === 'i' ? 0.22 : 0.4), r * 0.26, r * 0.12, -0.5, 0, TAU); g.fill();
    if (!t.seen) { toothPath(g, t, r); g.fillStyle = 'rgba(70,95,130,.34)'; g.fill(); g.rotate(-(t.a + Math.PI / 2)); g.fillStyle = 'rgba(255,255,255,.92)'; g.font = '800 ' + Math.max(11, r * 0.9) + 'px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('？', 0, 1); g.restore(); return; }
    if (t.pl > 0) { g.save(); toothPath(g, t, r); g.clip(); for (let k = 0; k < 4; k++) { const q = t.g + k * 1.7, bx = Math.cos(q) * r * 0.45, by = Math.sin(q) * r * 0.36; g.fillStyle = 'rgba(240,205,70,' + (0.75 * Math.min(1, t.pl * 1.3)).toFixed(3) + ')'; g.beginPath(); g.ellipse(bx, by, r * (0.36 + 0.3 * t.pl), r * (0.26 + 0.22 * t.pl), q, 0, TAU); g.fill(); } g.restore(); }
    if (t.cav) { const sx = t.ox * r * 0.6, sy = t.oy * r * 0.5, c1 = 1 - sm(t.f, 0.02, 0.34), c2 = sm(t.f, 0.34, 0.67), c3 = sm(t.f, 0.67, 1);
      if (c1 > 0) { g.fillStyle = 'rgba(122,84,48,' + (0.9 * c1).toFixed(3) + ')'; g.beginPath(); g.ellipse(sx, sy, r * 0.34 * (0.45 + 0.55 * c1), r * 0.27 * (0.45 + 0.55 * c1), 0.4, 0, TAU); g.fill(); }
      if (t.f > 0.02 && t.f < 0.34) { g.strokeStyle = 'rgba(120,200,255,.9)'; g.lineWidth = 2; g.beginPath(); g.arc(sx, sy, r * 0.42, st.t * 9, st.t * 9 + 3.6); g.stroke(); }
      if (c2 > 0) { g.fillStyle = 'rgba(253,252,246,' + (0.98).toFixed(2) + ')'; g.strokeStyle = 'rgba(190,200,210,' + (0.9 * (1 - c3 * 0.75)).toFixed(3) + ')'; g.lineWidth = 1; g.beginPath(); g.ellipse(sx, sy, r * 0.34 * c2, r * 0.27 * c2, 0.4, 0, TAU); g.fill(); g.stroke(); }
      if (t.f >= 0.67 && t.f < 1) { g.strokeStyle = 'rgba(70,140,255,' + (0.5 + 0.4 * Math.sin(st.t * 14)).toFixed(3) + ')'; g.lineWidth = 3; g.beginPath(); g.arc(sx, sy, r * 0.55, 0, TAU); g.stroke(); g.fillStyle = 'rgba(90,160,255,.18)'; g.beginPath(); g.arc(sx, sy, r * 0.8, 0, TAU); g.fill(); } }
    g.restore();
    const clean = t.pl <= 0 && (!t.cav || t.f >= 1); if (clean) { const ph = RM ? 0.6 : Math.pow(Math.max(0, Math.sin(st.t * 2.2 + t.i * 1.9)), 6), big = st.ph === 'done' ? 1.5 : 1; star(g, x + r * 0.42, y - r * 0.42, r * 0.42 * big, 0.25 + ph * 0.85 + t.pop); }
  }
  function drawTool(g, w) {
    const p = st.ptr, idle = !p, x = (idle ? 0.86 : p.x) * w, y = (idle ? 0.88 : p.y) * w, s = w / 400;
    g.save(); g.translate(x, y); g.lineCap = 'round';
    if (st.ph === 'look') { g.strokeStyle = '#8795a1'; g.lineWidth = 6 * s; g.beginPath(); g.moveTo(14 * s, 14 * s); g.lineTo(46 * s, 46 * s); g.stroke();
      const gr = g.createRadialGradient(-6 * s, -6 * s, 2, 0, 0, 24 * s); gr.addColorStop(0, 'rgba(255,255,255,.95)'); gr.addColorStop(1, 'rgba(190,225,245,.55)'); g.fillStyle = gr; g.beginPath(); g.arc(0, 0, 22 * s, 0, TAU); g.fill(); g.strokeStyle = '#9aa8b4'; g.lineWidth = 3 * s; g.stroke();
      if (p && p.down && !RM) { g.fillStyle = 'rgba(255,255,220,.22)'; g.beginPath(); g.arc(0, 0, 36 * s, 0, TAU); g.fill(); } }
    else if (st.ph === 'brush') { g.rotate(-0.6 + (p && p.down && !RM ? Math.sin(st.t * 30) * 0.08 : 0)); g.fillStyle = '#3fb9a3'; rr(g, -8 * s, -4 * s, 70 * s, 9 * s, 4 * s); g.fill(); g.fillStyle = '#2aa58f'; rr(g, -14 * s, -7 * s, 30 * s, 13 * s, 5 * s); g.fill();
      g.strokeStyle = '#fff'; g.lineWidth = 2.4 * s; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo((-10 + i * 4.4) * s, -7 * s); g.lineTo((-10 + i * 4.4) * s, -17 * s); g.stroke(); } }
    else if (st.ph === 'fill') { g.rotate(0.75); g.fillStyle = '#8fb8e8'; rr(g, -5 * s, 6 * s, 10 * s, 52 * s, 5 * s); g.fill(); g.fillStyle = '#5c8fd0'; rr(g, -3.5 * s, -8 * s, 7 * s, 16 * s, 3 * s); g.fill();
      if (p && p.down && st.cur >= 0) { const t = st.T[st.cur]; if (t.f >= 0.67) { g.fillStyle = 'rgba(80,150,255,.45)'; g.beginPath(); g.arc(0, -10 * s, 12 * s, 0, TAU); g.fill(); } } }
    g.restore();
  }
  function draw() {
    const [w, h, g] = fit(cv); G.w = w; G.h = h;
    let gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#e9f7f4'); gr.addColorStop(1, '#d6efe9'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    if (!RM) for (let i = 0; i < 6; i++) { const bx = w * (0.08 + i * 0.17), by = h * (0.06 + 0.02 * Math.sin(st.t * 0.8 + i * 1.3)); g.fillStyle = 'rgba(255,255,255,.5)'; g.beginPath(); g.arc(bx, by, 5 + (i % 3) * 2, 0, TAU); g.fill(); }
    g.fillStyle = '#f2a3ac'; g.beginPath(); g.ellipse(w * 0.5, h * 0.5, w * 0.47, h * 0.475, 0, 0, TAU); g.fill();
    gr = g.createRadialGradient(w * 0.5, h * 0.3, w * 0.05, w * 0.5, h * 0.5, w * 0.46); gr.addColorStop(0, '#b65464'); gr.addColorStop(1, '#cf6f7e'); g.fillStyle = gr; g.beginPath(); g.ellipse(w * 0.5, h * 0.5, w * 0.43, h * 0.435, 0, 0, TAU); g.fill();
    gr = g.createLinearGradient(0, h * 0.1, 0, h * 0.62); gr.addColorStop(0, '#f7a0ab'); gr.addColorStop(1, '#f48897'); g.fillStyle = gr; g.beginPath(); g.ellipse(w * 0.5, h * 0.36, w * 0.17, h * 0.25, 0, 0, TAU); g.fill();
    g.strokeStyle = 'rgba(200,80,100,.45)'; g.lineWidth = 2; g.beginPath(); g.moveTo(w * 0.5, h * 0.17); g.lineTo(w * 0.5, h * 0.52); g.stroke();
    g.lineCap = 'round'; g.lineJoin = 'round'; const arch = () => { g.beginPath(); for (let i = 0; i <= 40; i++) { const a = lerp(A0 - 0.1, A1 + 0.1, i / 40), x = (CX + RX * Math.cos(a)) * w, y = (CY + RY * Math.sin(a)) * w; i ? g.lineTo(x, y) : g.moveTo(x, y); } };
    g.strokeStyle = '#f6a5b0'; g.lineWidth = w * 0.2; arch(); g.stroke(); g.strokeStyle = '#fbbdc6'; g.lineWidth = w * 0.13; arch(); g.stroke();
    for (const t of st.T) drawTooth(g, t);
    if (st.ph === 'fill') for (const t of st.T) if (t.cav && t.f < 1) { const x = t.x * w, y = t.y * w, r = t.r * w; g.strokeStyle = 'rgba(255,255,255,.9)'; g.lineWidth = 4; g.beginPath(); g.arc(x, y, r * 1.25, 0, TAU); g.stroke(); g.strokeStyle = '#2aa58f'; g.beginPath(); g.arc(x, y, r * 1.25, -Math.PI / 2, -Math.PI / 2 + TAU * t.f); g.stroke(); }
    for (const q of st.pt) { g.globalAlpha = clamp(q.l * 1.6, 0, 1); g.fillStyle = q.col; g.beginPath(); g.arc(q.x * w, q.y * w, q.r * w, 0, TAU); g.fill(); g.strokeStyle = 'rgba(120,190,230,.5)'; g.lineWidth = 1; g.stroke(); } g.globalAlpha = 1;
    if (st.ph === 'done' && !RM) for (let i = 0; i < 10; i++) { const a = st.t * 0.9 + i * 0.63, rr2 = 0.2 + 0.2 * ((i * 37) % 10) / 10; star(g, (0.5 + Math.cos(a) * rr2) * w, (0.47 + Math.sin(a * 1.3) * rr2) * w, 7 + (i % 3) * 3, Math.pow(Math.max(0, Math.sin(st.t * 3 + i)), 3)); }
    g.font = '800 12.5px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle';
    for (const q of st.lb) { const tw = g.measureText(q.s).width + 14, x = clamp(q.x * w - tw / 2, 4, w - tw - 4), y = clamp(q.y * w - 11, 4, h - 26); g.globalAlpha = clamp(q.l * 2, 0, 1); g.fillStyle = 'rgba(255,255,255,.96)'; rr(g, x, y, tw, 22, 10); g.fill(); g.fillStyle = q.col; g.fillText(q.s, x + tw / 2, y + 11.5); } g.globalAlpha = 1;
    if (st.ph !== 'done') drawTool(g, w);
  }

  function next() {
    if (!phaseDone()) return;
    if (st.ph === 'look') st.ph = nPlq() ? 'brush' : 'fill';
    else if (st.ph === 'brush') st.ph = 'fill';
    else if (st.ph === 'fill') { st.sec = st.t0 ? now() - st.t0 : 0; const p = score(st.sec); st.res = { sec: st.sec, score: p, stars: stars(p), used: st.used, cav: nCav(), plq: nPlq(), round: st.round }; st.ph = 'done'; st.fin = 0; }
    else { st.round++; newPatient(); }
    st.cur = -1; ui(); draw(); kick();
  }
  function auto() { if (st.ph === 'done') return; st.used = true; if (!st.t0) st.t0 = now();
    if (st.ph === 'look') st.T.forEach(see); else if (st.ph === 'brush') st.T.forEach(t => { if (t.pl > 0) scrub(t, 9); }); else st.T.forEach(t => { if (t.cav && t.f < 1) fillStep(t, 99); });
    ui(); draw(); kick(); }
  function ui() {
    const ix = PH.indexOf(st.ph), sp = $('hsSteps'); sp.textContent = '';
    PH.forEach((p, i) => { const e = document.createElement('span'); e.textContent = PHN[p]; e.className = i === ix ? 'on' : i < ix ? 'ok' : ''; sp.appendChild(e); });
    const say = $('hsSay'); say.textContent = ''; const s0 = document.createElement('small'); s0.textContent = '🦷 ' + st.round + '人目の子（下の歯 ' + st.T.length + '本）'; say.appendChild(s0);
    const SAY = { look: 'ミラーを動かして、10本の歯をぜんぶ見てみよう。「？」の歯をなぞると、ようすがわかるよ。', brush: '黄色い「歯こう」がついた歯を、ブラシでゴシゴシなぞろう。あわが出て、つるつるになるよ。',
      fill: '茶色い「むし歯」の歯を、おしたままにしよう。きれいにする → 白いつめ物 → 青い光でかためる、の順に進むよ。', done: 'ぜんぶの歯が、ぴかぴかになりました。「ありがとう、ぜんぜんこわくなかった！」' };
    say.appendChild(document.createTextNode(SAY[st.ph]));
    const hud = $('hsHud'); hud.textContent = ''; const hb = document.createElement('b'); hb.textContent = PHN[st.ph]; hud.appendChild(hb);
    hud.appendChild(document.createTextNode(st.ph === 'look' ? '見た歯 ' + nSeen() + '／' + st.T.length + '本' : st.ph === 'brush' ? '歯こうののこり ' + Math.round(plqLeft() * 100) + '%' : st.ph === 'fill' ? 'つめた歯 ' + nFilled() + '／' + nCav() + '本' : 'おつかれさまでした'));
    $('hsHint').textContent = st.ph === 'done' ? '※ 点数は、このページの設定（めやす）です。本物の治療は、歯医者さんが、歯のようすを見て決めます。' : '※ 指（マウス）で、絵の上をなぞります。うまくいかないときは「お手本（じどう）」をどうぞ。キーボードは、絵をえらんで Enter。';
    $('hsStat').textContent = st.ph === 'look' ? '🔍 見つけたもの：むし歯 ' + foundCav() + '本・歯こう ' + foundPlq() + '本（のこり ' + (st.T.length - nSeen()) + '本を見よう）'
      : st.ph === 'brush' ? '🪥 歯こうがついていた歯 ' + nPlq() + '本。のこり ' + Math.round(plqLeft() * 100) + '%' + (phaseDone() ? '。ぜんぶ、つるつる！' : '')
      : st.ph === 'fill' ? '✨ むし歯 ' + nCav() + '本のうち、' + nFilled() + '本をなおしました' + (phaseDone() ? '。ぜんぶ、できた！' : '')
      : '🌟 ' + st.T.length + '本の歯が、ぴかぴかです（歯こう ' + nPlq() + '本・むし歯 ' + nCav() + '本をなおした）';
    const nx = $('hsNext'); nx.disabled = !phaseDone();
    nx.textContent = st.ph === 'look' ? 'ぜんぶ見た → みがく' : st.ph === 'brush' ? 'みがきおわり → つめる' : st.ph === 'fill' ? 'つめおわり → しあげ' : 'つぎの子へ →';
    $('hsAuto').disabled = st.ph === 'done' || phaseDone();
    const rs = $('hsRes'); rs.textContent = '';
    if (st.res && st.ph === 'done') { const r = st.res, c = document.createElement('div'); c.className = 'hs-card'; const b = document.createElement('b'); b.className = 'st'; b.textContent = '★'.repeat(r.stars) + '☆'.repeat(5 - r.stars); c.appendChild(b);
      c.appendChild(document.createTextNode('　ていねい度 ' + r.score.toFixed(0) + '点')); c.appendChild(document.createElement('br'));
      c.appendChild(document.createTextNode('かかった時間 ' + r.sec.toFixed(0) + '秒／歯こうをとった歯 ' + r.plq + '本／つめた歯 ' + r.cav + '本' + (r.used ? '（お手本を使いました）' : '')));
      c.appendChild(document.createElement('br')); const s1 = document.createElement('small'); s1.textContent = '点は「100−' + K.KS + '×（' + K.T0 + '秒をこえた秒数）」で、いちばん低くても' + K.SMIN + '点。このページの設定（めやす）です。本物の歯医者さんも、いそがず、ていねいに見てくれます。'; c.appendChild(s1); rs.appendChild(c); }
  }
  $('hsNext').addEventListener('click', next); $('hsAuto').addEventListener('click', auto);
  $('hsRedo').addEventListener('click', () => { newPatient(); ui(); draw(); });

  // ---------- ③ 歯の数と生えかわり ----------
  // 片がわ8か所（0:まん中の前歯 … 4:第2乳臼歯の場所, 5:第1大臼歯, 6:第2大臼歯, 7:親知らず）。b=乳歯が生える年れい, p=永久歯になる年れい（絵の順番はめやす）
  const SLOT = [{ b: 0.5, p: 6.5 }, { b: 1, p: 7.5 }, { b: 2, p: 10.5 }, { b: 1.5, p: 9.5 }, { b: 2.5, p: 11.5 }, { p: 6 }, { p: 12 }, { p: 17, w: 1 }];
  function stage(a) {
    if (a < 0.5) return { k: 'none', s: 'まだ歯は見えません。さいしょの乳歯は、生後6〜8か月ごろに、下のまん中から生えてきます。' };
    if (a < 3) return { k: 'baby+', s: '乳歯が、じゅんに生えてくるころです。2歳半〜3歳ごろに、' + SRC.BABY + '本が生えそろいます。' };
    if (a < 6) return { k: 'baby', n: SRC.BABY, s: '乳歯が ' + SRC.BABY + '本（上10本・下10本）そろっています。6歳前後になると、さいしょの永久歯が生えてきます。' };
    if (a < 12) return { k: 'mix', s: '生えかわりのまっさいちゅう。乳歯と永久歯が、まざっています。おくには、新しい大臼歯も生えてきます。生えたばかりの歯は、むし歯になりやすいので、ていねいにみがこう。' };
    if (a < 17) return { k: 'perm', n: SRC.PERM, s: '永久歯のならびができあがるころです。親知らずをのぞいて ' + SRC.PERM + '本（上14本・下14本）。資料によって「12歳ごろ」とも「15歳前後」とも書かれています。' };
    return { k: 'wis', n: SRC.PERM + '〜' + SRC.ALL, s: '10代後半〜20代前半に、親知らずが生える人もいます。ぜんぶ生えると ' + SRC.ALL + '本。生えない人もいるので、大人の歯は ' + SRC.PERM + '〜' + SRC.ALL + '本です。' };
  }
  function drawArch() {
    const c = $('hsArch'), [w, h, g] = fit(c), a = +$('agA').value, sg = stage(a); g.clearRect(0, 0, w, h);
    $('agAT').textContent = a < 1 ? '生後' + Math.round(a * 12) + 'か月' : (a % 1 ? Math.floor(a) + '歳半' : a + '歳');
    const R0 = Math.min(w * 0.3, h * 0.36), cx = w / 2; let nb = 0, np = 0, nw = 0;
    for (const up of [1, 0]) { const cy = up ? h * 0.47 : h * 0.53, dir = up ? -1 : 1;
      g.strokeStyle = '#f6a5b0'; g.lineWidth = R0 * 0.3; g.lineCap = 'round'; g.beginPath(); for (let i = 0; i <= 30; i++) { const q = lerp(-0.06, Math.PI + 0.06, i / 30), x = cx + Math.cos(q) * R0 * 1.45, y = cy + dir * Math.sin(q) * R0 * 0.95; i ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke();
      for (const side of [-1, 1]) for (let j = 0; j < 8; j++) { const s = SLOT[j], q = Math.PI / 2 + side * (0.1 + j * 0.205), x = cx + Math.cos(q) * R0 * 1.45, y = cy + dir * Math.sin(q) * R0 * 0.95, d = up ? 0.25 : 0;
        const perm = a >= s.p + (j < 5 ? d : 0), baby = !perm && s.b !== undefined && a >= s.b + d; if (!perm && !baby) continue;
        const big = j >= 5 || (perm && j >= 3), r = R0 * (perm ? (big ? 0.125 : 0.1) : 0.085);
        if (s.w) { g.setLineDash([3, 3]); g.strokeStyle = '#6b8fb5'; g.fillStyle = 'rgba(255,255,255,.75)'; nw++; } else { g.setLineDash([]); g.strokeStyle = perm ? '#8fa6b8' : '#d1b46a'; g.fillStyle = perm ? '#ffffff' : '#fff3cf'; perm ? np++ : nb++; }
        g.lineWidth = 1.5; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill(); g.stroke(); g.setLineDash([]); } }
    g.font = '800 11.5px ' + FONT; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillStyle = '#8a6d1a'; g.fillText('● 乳歯', 8, 12); g.fillStyle = '#4a6a85'; g.fillText('○ 永久歯', 60, 12); g.fillStyle = '#6b8fb5'; g.fillText('◌ 親知らず（生えない人も）', 124, 12);
    g.textAlign = 'center'; g.fillStyle = '#6b7780'; g.font = '700 11px ' + FONT; g.fillText('上の歯', cx, h * 0.47 - R0 * 0.42); g.fillText('下の歯', cx, h * 0.53 + R0 * 0.42);
    $('agNote').textContent = '🦷 ' + (sg.n !== undefined ? '歯の数：' + sg.n + '本。' : '') + sg.s;
    return { k: sg.k, nb, np, nw };
  }
  $('agA').addEventListener('input', drawArch);
  const cs = { k: 'chu' };
  function drawCar() {
    const c = $('hsCar'), [w, h, g] = fit(c), keys = Object.keys(CAR), L = 34, Rr = 8, T = 26, B = 34, bw = (w - L - Rr) / keys.length; g.clearRect(0, 0, w, h);
    const Y = v => T + (h - T - B) * (1 - v / 100); g.font = '700 10.5px ' + FONT; g.textAlign = 'right'; g.textBaseline = 'middle';
    for (const v of [0, 25, 50, 75, 100]) { g.strokeStyle = 'rgba(0,0,0,.08)'; g.lineWidth = 1; g.beginPath(); g.moveTo(L, Y(v)); g.lineTo(w - Rr, Y(v)); g.stroke(); g.fillStyle = '#6b7780'; g.fillText(v + '%', L - 3, Y(v)); }
    keys.forEach((k, i) => { const v = CAR[k], x0 = L + bw * i, b = bw * 0.3, on = k === cs.k; g.textAlign = 'center';
      if (on) { g.fillStyle = 'rgba(42,165,143,.1)'; rr(g, x0 + 2, T - 14, bw - 4, h - T - 2, 8); g.fill(); }
      g.fillStyle = '#e9a23b'; rr(g, x0 + bw * 0.16, Y(v[2]), b, Y(0) - Y(v[2]), 4); g.fill(); g.fillStyle = '#2aa58f'; rr(g, x0 + bw * 0.54, Y(v[6]), b, Y(0) - Y(v[6]), 4); g.fill();
      g.font = '800 10.5px ' + FONT; g.textBaseline = 'bottom'; g.fillStyle = '#9a6a10'; g.fillText(v[2].toFixed(1), x0 + bw * 0.16 + b / 2, Y(v[2]) - 2); g.fillStyle = '#0e5a4c'; g.fillText(v[6].toFixed(1), x0 + bw * 0.54 + b / 2, Y(v[6]) - 2);
      g.textBaseline = 'top'; g.fillStyle = '#39444c'; g.font = '800 11px ' + FONT; g.fillText(v[0], x0 + bw / 2, h - B + 4); g.font = '700 9.5px ' + FONT; g.fillStyle = '#6b7780'; g.fillText('（' + v[1] + '〜）', x0 + bw / 2, h - B + 19); });
    g.font = '800 11px ' + FONT; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillStyle = '#9a6a10'; g.fillText('■ いちばん多かった年度', L, 9); g.fillStyle = '#0e5a4c'; g.fillText('■ 令和7年度', L + 150, 9);
    const v = CAR[cs.k]; $('carNote').textContent = '📊 ' + v[0] + '：むし歯のある子（治した子もふくむ）は、' + v[1] + '年度の ' + v[2].toFixed(2) + '% から、平成27年度 ' + v[3].toFixed(2) + '% → 令和元年度 ' + v[4].toFixed(2) + '% → 令和6年度 ' + v[5].toFixed(2) + '% → 令和7年度 ' + v[6].toFixed(2) + '% と、へってきました。' + v[1] + '年度とくらべると ' + (v[2] - v[6]).toFixed(2) + 'ポイントへっています（引き算）。';
  }
  (() => { const box = $('hsSch'); Object.keys(CAR).forEach(k => { const b = document.createElement('button'); b.type = 'button'; b.textContent = CAR[k][0]; b.dataset.k = k; b.addEventListener('click', () => { cs.k = k; box.querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); drawCar(); }); if (k === cs.k) b.className = 'on'; box.appendChild(b); });
    $('dmA').textContent = SRC.DMF0.toFixed(2) + '本'; $('dmAS').textContent = SRC.DMF0_Y; $('dmB').textContent = SRC.DMF1.toFixed(2) + '本'; $('dmBS').textContent = SRC.DMF1_Y; $('dmC').textContent = (SRC.DMF0 - SRC.DMF1).toFixed(2) + '本'; })();

  // ---------- シェア ----------
  const shareText = () => (st.res ? '歯医者さん体験で、' + st.T.length + '本の歯をぴかぴかにしました（ていねい度' + st.res.score.toFixed(0) + '点・設定のめやす）。' : '歯医者さんの仕事を体験できる。') + 'おやつと歯みがきで「歯がとける時間」が変わるグラフも｜歯医者さんになってみようシミュレーター';
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  let rz = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { draw(); drawPh(); drawArch(); drawCar(); }, 120); });
  newPatient(); ui(); draw(); phUi(); drawArch(); drawCar();

  // ---------- テスト用 ----------
  window.__t = {
    K, SRC, CAR, simulate, score, stars, stage, hm,
    under(n, dur, brush, night) { return simulate({ n, dur, brush, night: !!night }).under; },
    setPh(n, dur, brush, night) { $('phN').value = n; $('phD').value = dur; R.o.brush = brush; $('phNight').checked = !!night; phUi(); return { under: R.r.under, dips: R.r.dips, min: +R.r.min.toFixed(3), note: $('phNote').textContent }; },
    play() { playPh(); return R.play; },
    age(a) { $('agA').value = a; return Object.assign(drawArch(), { label: $('agAT').textContent, note: $('agNote').textContent }); },
    school(k) { cs.k = k; drawCar(); return $('carNote').textContent; },
    see(i) { const r = see(st.T[i]); ui(); draw(); return r; }, seeAll() { st.T.forEach(see); ui(); draw(); return nSeen(); },
    touch(x, y, d) { touch(x, y, d === undefined ? 0.05 : d); ui(); draw(); return this.s; },
    scrub(i, amt) { const r = scrub(st.T[i], amt === undefined ? 9 : amt); ui(); draw(); return r; },
    hold(i, sec) { const r = fillStep(st.T[i], sec === undefined ? 99 : sec); ui(); draw(); return r; },
    next() { next(); return this.s; }, auto() { auto(); return this.s; }, redo() { newPatient(); ui(); draw(); return this.s; },
    frames(n, dt) { for (let i = 0; i < (n || 1); i++) update(dt || 1 / 60); draw(); return this.s; },
    run() { newPatient(); for (let i = 0; i < 3; i++) { auto(); next(); } ui(); return this.s; },
    get s() { return { ph: st.ph, round: st.round, teeth: st.T.length, seen: nSeen(), cav: nCav(), plq: nPlq(), plqLeft: +plqLeft().toFixed(3), filled: nFilled(), done: phaseDone(), res: st.res ? { score: +st.res.score.toFixed(1), stars: st.res.stars, used: st.res.used } : null,
      running: !!raf, reducedMotion: RM, stat: $('hsStat').textContent, say: $('hsSay').textContent, share: shareText(), T: st.T.map(t => ({ i: t.i, kind: t.kind, seen: t.seen, pl: +t.pl.toFixed(3), cav: t.cav, f: +t.f.toFixed(3), x: +t.x.toFixed(3), y: +t.y.toFixed(3), r: +t.r.toFixed(3) })) }; },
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
    js = JS.replace("__CONST__", json.dumps(dict(K=K, SRC=SRC, CAR=CAR), ensure_ascii=False))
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
    <div class="hs-req"><b>💌 リクエストから生まれました</b><blockquote>「{esc(REQ)}」</blockquote></div>
    <p class="hs-lead2">{esc(NOTE)}</p>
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
    for c, r in zip(CASES, RES):
        print(f"  {c[0]}: pH{SRC['PH']}より下 {r[1]}分（{hm(r[1])}）・{r[2]}回・最低pH {r[3]:.3f}")
