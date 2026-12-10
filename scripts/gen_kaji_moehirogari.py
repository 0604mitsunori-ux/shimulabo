# -*- coding: utf-8 -*-
"""家の火事シミュレーター（2026-12-10・リクエスト「火事」受付番号 fa2fafd1a0）
   sims/kaji-moehirogari/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_kaji_moehirogari.py
   ① 家の断面で、火と煙の広がりを見る（t²火災・煙の層・フラッシュオーバー／ドア・窓・警報器・消火器・燃えやすい物の量）
   ② 燃焼の3要素の実験 ③ 煙の中をにげる ④ 消防庁のデータ"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "kaji-moehirogari"
NAME = "家の火事シミュレーター"
CAT = "ふしぎ・現象"
TITLE = "家の火事シミュレーター｜火と煙はどう広がる？煙の層・フラッシュオーバー・ドアと警報器・にげ方｜シミュラボ"
DESC = ("家の断面の絵で、こんろ・ストーブ・コンセント・たばこから出た火が家具に燃えうつり、熱い煙が天井にたまって下がり、階段を上がり、フラッシュオーバーにいたるまでを時間とともに見るシミュレーター。"
        "ドアや窓の開け閉め、住宅用火災警報器、消火器、燃えやすい物の量でどう変わるかをたしかめ、燃焼の3要素の実験と、煙の中のにげ方、消防庁の最新データも学べます。")
OG_T = "家の火事シミュレーター｜火と煙はどう広がる？"
OG_D = "出火場所をえらぶと、炎が広がり、煙が天井にたまって階段を上がっていく。ドアを閉めると？ 警報器があると？ 燃焼の3要素と、にげ方もたしかめよう。"
H1 = "家の火事シミュレーター<br>火と煙はどう広がる？"
LEAD = ("出火場所をえらんで、家の中で火と煙がどう広がるかを見てみましょう。熱い煙は天井にたまって下がり、階段を上がっていきます。"
        "ドアを閉める、警報器をつける、といったことで何が変わるかをたしかめて、火事から身を守る方法を学びます。")
NOTE = ("💌 このシミュレーターは、「火事」というリクエストにこたえて作りました。"
        "火の育ち方や煙のたまり方は、火災の研究で使われる式をもとにした学習用のモデルです。本当の火事を予測するものではありません。"
        "部屋の大きさなど、このページで決めた値は「設定（めやす）」です（くわしくは下の解説と参考資料）。")

# ---------- 定数（JS と同じ値。本文の数字はここで計算して入れる） ----------
TG = [(600, "ゆっくり"), (300, "ふつう"), (150, "速い"), (75, "とても速い")]   # 1,055kW になるまでの秒数
Q_REF = 1055.0
HC, HD, WD = 2.4, 2.0, 0.8
VENT_D = WD * HD * math.sqrt(HD)
WINW, WINH = 1.65, 1.1
VENT_W = WINW * WINH * math.sqrt(WINH)
T_END = 600

# 消防庁「令和7年（1～12月）における火災の状況（確定値）」令和8年12月8日
FIRE_TOTAL, FIRE_BLDG, FIRE_HOME = 40887, 22407, 12436
DEAD_TOTAL, HURT_TOTAL = 1436, 6047
HOME_DEAD, HOME_DEAD_OLD = 1016, 770
KEIKA = [("逃げおくれ", 442), ("着衣着火（服に火がつく）", 40), ("出火後再進入（もどって中に入る）", 21), ("その他", 513)]
CAUSE_ALL = [("たばこ", 3499, 8.6), ("たき火", 3312, 8.1), ("電気機器", 3276, 8.0), ("こんろ", 2871, 7.0), ("放火", 2422, 5.9)]
CAUSE_BLDG = [("こんろ", 2802, 12.5), ("電気機器", 2568, 11.5), ("たばこ", 1897, 8.5), ("配線器具", 1641, 7.3), ("電灯電話等の配線", 1174, 5.2)]
CAUSE_DEAD = [("たばこ", 141, 13.9), ("ストーブ", 112, 11.0), ("電灯電話等の配線", 73, 7.2), ("こんろ", 50, 4.9), ("配線器具", 41, 4.0)]
CAUSE_DEAD_UNKNOWN = (476, 46.9)
JUKEIKI_RATE, JUKEIKI_FIT = 85.5, 66.8     # 令和8年6月1日時点


def n0(v): return f"{v:,}"
def alpha(tg): return Q_REF / tg ** 2


def bars(rows, total=None, unit="件", color="#ea580c"):
    mx = max(r[1] for r in rows)
    out = ""
    for i, r in enumerate(rows):
        pct = r[2] if len(r) > 2 else (r[1] / total * 100 if total else None)
        out += (f'<div class="kj-bar"><span class="n">{i + 1 if len(r) > 2 else ""}</span><span class="l">{r[0]}</span>'
                f'<span class="b"><i style="width:{r[1] / mx * 100:.1f}%;background:{color}"></i></span>'
                f'<span class="v">{n0(r[1])}{unit}' + (f'<small>{pct:.1f}%</small>' if pct is not None else "") + '</span></div>')
    return f'<div class="kj-bars">{out}</div>'


def growth_table():
    rows = ""
    for tg, n in TG:
        a = alpha(tg)
        rows += (f"<tr><td><b>{n}</b></td><td>{tg}秒</td><td>{a:.4g}</td><td>約{a * 60 ** 2:,.0f}kW</td><td>約{a * 180 ** 2:,.0f}kW</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>火の育ち方の区分</th><th>1,055kWになるまでの時間</th><th>成長率 α（kW/秒²）＝1,055÷時間²</th>'
            f'<th>1分後の火の強さ（計算値）</th><th>3分後の火の強さ（計算値）</th></tr></thead><tbody>{rows}</tbody></table></div>')


def origin_table():
    rows = [("🍳 こんろ（台所）", "なべの油に火がつく", "1段階 速くする", "0秒", "90cm"),
            ("🔥 ストーブ（居間）", "上にほした洗たく物が落ちて火がつく", "そのまま", "0秒", "35cm"),
            ("🔌 コンセント（居間）", "ほこりのたまったプラグから火花が出る", "そのまま", "40秒", "25cm"),
            ("🚬 たばこ（居間）", "消し忘れたすいがらが、ソファでくすぶる", "そのまま", "150秒", "45cm")]
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return ('<div class="tbl-scroll"><table><thead><tr><th>出火場所</th><th>想定（設定）</th><th>火の育ち方</th><th>炎が出るまでのくすぶり時間</th><th>火元の高さ</th></tr></thead>'
            f"<tbody>{body}</tbody></table></div>")


FAQ = [
    ("火事のとき、炎と煙はどちらが先に来ますか？",
     "煙です。煙は熱くて空気より軽いので、まず天井にたまり、階段などを伝わって上の階へ一気に広がります。東京消防庁の小学生向け教材では、階段などを上がるスピードは1秒に約3m〜5mとされています。"
     "火災で亡くなる人の多くは、煙を吸いこんで避難できなくなることが原因です（東京消防庁）。"),
    ("フラッシュオーバーとは何ですか？",
     "火事になった部屋の中の燃える物が熱せられ、ある時に一気に燃え出して、部屋全体が炎につつまれる現象です（札幌市消防局）。"
     "アメリカの国立標準技術研究所（NIST）は、部屋の上にたまった熱いガスが600℃をこえることをめやすとして説明しています。発生すると避難する時間はほとんどありません。"),
    ("ドアを閉めると、どうして火や煙の広がりがおそくなるのですか？",
     "煙は、ドアの上の方から、となりの部屋へ流れ出します。ドアを閉めると、すきまからしか出られません。また、火の部屋に入る空気（酸素）がへるので、火も育ちにくくなります。"
     "福岡市消防局は、避難するとき「被害が広がらないよう、燃えている部屋のドアを閉める」とよびかけています。"),
    ("住宅用火災警報器は、どのくらい役に立ちますか？",
     "消防庁が令和2年から令和5年までの4年間の住宅火災（失火が原因のもの）を調べたところ、住宅用火災警報器が設置されている場合は、設置されていない場合にくらべて、死者数と損害額は半減、焼損床面積は約6割減でした。"
     f"令和8年6月1日時点の全国の設置率は{JUKEIKI_RATE}%です。警報器の寿命は10年とされ、設置後10年をめやすに交換します。"),
    ("火事を見つけたら、子どもも消火器で消したほうがよいですか？",
     "いいえ。東京消防庁の小学生向け教材は「消火よりも、避難することが一番大切」「子供だけで消火することは危険」「自分の背の高さよりも高い炎を消すことは、無理」と教えています。"
     "大きな声で「火事だー！」とまわりに知らせ、にげて、安全な場所から119番通報をします（自分でできないときは近くの大人にたのみます）。"),
    ("初期消火は、いつまでできますか？",
     "大人が消火器などで消せるのは、火が小さいうちだけです。福岡市消防局は「火が天井まで届いたら、消火をあきらめて速やかに避難する」、東京消防庁は「火が天井まで達した時は避難を開始しましょう」としています。消火するときは、先ににげ道を確保します。"),
    ("天ぷら油の火に、水をかけてもよいですか？",
     "いけません。北九州市消防局は「消火のために水をかけると炎が爆発的に拡大し、大変危険です」と注意しています。油なべの火は、消火器を使う、なべをすっぽりおおうふたをする、などの方法で大人が消します。"),
    ("このシミュレーターは、本当の火事と同じですか？",
     "同じではありません。火の育ち方（時間の2乗で大きくなる）、煙のわき出す量、部屋の上の層の温度は、火災の研究で使われる式で計算していますが、部屋の大きさ、ドアのすきま、警報器が鳴る条件などは、このページで決めた設定（めやす）です。"
     "本当の火事は、家のつくり、燃える物、風などで大きく変わります。学習用のモデルとして見てください。"),
]
REL = [("forest-fire", "🌲", "森林火災シミュレーター（木の密度と燃え広がり）"), ("hinan-crowd", "🚪", "群衆避難シミュレーター"),
       ("nenshou", "🕯", "ものの燃え方と空気のシミュレーター（小6理科）"), ("atatamarikata", "♨", "物のあたたまり方シミュレーター（小4理科）"),
       ("jishin-yure-shindo", "🏠", "地震のゆれシミュレーター"), ("kuuki-seibun", "🫧", "空気の成分のシミュレーター"),
       ("taifuu-shikumi", "🌀", "台風のしくみシミュレーター"), ("rika-ichimon-ittou", "🧪", "中学理科 一問一答")]

QUIZ = [
    ("問1　火事のとき、煙がまずたまるのは、部屋の上の方（天井）と下の方（床）のどちら？",
     "<b>上の方（天井）</b>。煙は熱くて空気より軽いので、天井にたまり、だんだん下がってきます。だから、にげるときは姿勢を低くします。"),
    ("問2　燃焼の3要素は、「燃える物」「酸素」と、あと1つは何？",
     "<b>熱</b>。3つのうち1つでも取りのぞくと、火は消えます。水をかけるのは熱をうばう方法、ふたをするのは酸素をさえぎる方法です。"),
    ("問3　火事の部屋からにげるとき、その部屋のドアはどうする？",
     "<b>閉める</b>。煙と火が広がるのをおそくできます（福岡市消防局「被害が広がらないよう、燃えている部屋のドアを閉める」）。"),
    ("問4　外ににげたあと、大事な物を取りに家の中へもどってもよい？",
     "<b>もどらない</b>。福岡市消防局は「外に出たら、絶対に中に戻らない！」とよびかけています。"
     f"消防庁の統計でも、令和7年に住宅火災で亡くなった{n0(HOME_DEAD)}人（放火自殺者等を除く）のうち{KEIKA[2][1]}人が「出火後再進入」でした。"),
    ("問5　天ぷら油に火がついたとき、水をかけるとどうなる？",
     "<b>炎が爆発的に広がって、とても危険</b>（北九州市消防局）。水は油よりも重く、熱い油の中で一気に水じょう気になって、油を飛びちらせます。"),
]

ESCAPE_PCT = KEIKA[0][1] / HOME_DEAD * 100
OLD_PCT = HOME_DEAD_OLD / HOME_DEAD * 100

ARTICLE = f"""
<h2>このシミュレーターのしくみ</h2>
<p>①では、2階建ての家を横から見た絵（断面）で、出火から{T_END // 60}分間の火と煙の動きを計算して見せます。家には、1階に台所・居間・げんかんホール（階段）、2階に寝室とろうかがあり、家の人は2階の寝室でねている、という設定です。</p>
<ul>
<li><b>火の強さ</b>：炎が出てからの時間の2乗に比例して大きくなる「t²（ティーじじょう）火災」のモデルを使っています（下の表）。</li>
<li><b>煙の層</b>：炎の上に立ちのぼる熱い気流（プルーム）は、まわりの空気をまきこみながら天井にたまります。まきこむ量の式（NFPA 92B の式）から、煙の層が下がる速さを計算しています。</li>
<li><b>となりの部屋へ</b>：煙の層がドアの上のわく（床から{HD:g}m）より下がると、ドアの上の方からとなりへ流れ出します。階段では、煙は2階の天井まで上がってからたまります。</li>
<li><b>天井付近の温度</b>：火の部屋は、火の強さ・開いているドアや窓の大きさ・かべの材料から上の層の温度を求める式（McCaffrey・Quintiere・Harkleroad の式）で計算しています。</li>
<li><b>空気（酸素）</b>：火は、ドアや窓から入る空気の分だけ燃え続けられます（開口の面積×高さの平方根×1,500kW）。閉めきった部屋では、部屋の中の酸素を使ってしまうと火が弱まります。</li>
<li><b>フラッシュオーバー</b>：火の部屋の上の層が600℃になったら、部屋全体が燃えるフラッシュオーバーが起きたことにしています。</li>
</ul>
<p>炎や煙のつぶ、火の粉の絵は、計算した火の強さ・炎の高さ・煙の層の高さに合わせてえがいた表現です。</p>

<h2>火はどう育つ？（t² 火災成長モデル）</h2>
<p>火事の火の強さ（1秒あたりに出る熱の量。単位はkW）は、はじめはゆっくり、あとになるほど急に大きくなります。火災の研究では、「火の強さ ＝ α × 時間²」という式がよく使われます。アメリカの防火基準（NFPA 92B・NFPA 204）では、火の強さが1,055kWになるまでの時間によって、育ち方を4つに分けています。α は、1,055 を時間の2乗でわって計算しました。</p>
{growth_table()}
<p>時間が2倍になると、火の強さは4倍になります。「ふつう」の育ち方でも、1分後は小さな火なのに、3分後にはその9倍です。<b>気づくのが1分おくれるだけで、消せる火が消せない火になります</b>。</p>
<p>このページでは、「燃えやすい物の量」が少ないときは「ゆっくり」、ふつうのときは「ふつう」、多いときは「速い」としました（設定）。本当の火事では、何が燃えるかで育ち方は大きく変わります。</p>
{origin_table()}
<p>たばこのくすぶりは、本当は何十分も続くことがありますが、ここでは短くしています。くすぶっている間も、煙は出ています。</p>

<h2>煙は炎より先にやって来る</h2>
<p>煙は、燃えた物から出るので熱く、空気より軽いので、天井の方や上の階に上がっていきます。東京消防庁の小学5・6年生向けの教材には、次のように書かれています。</p>
<ul>
<li>階段など、たての空間を上がるスピードは、1秒に約3m〜5m。</li>
<li>火災で亡くなる人の多くは、煙を吸いこみ、避難できなくなり、亡くなってしまう。</li>
<li>煙には有毒なガスも多くふくまれている。火災の時に発生する一酸化炭素は、1、2回吸いこむだけで危険である。</li>
</ul>
<p>北九州市消防局は、煙の広がる速さを「水平方向では毎秒約0.5メートル、垂直方向（上方）へは毎秒3メートル〜5メートル」と説明しています。火災の煙を長く研究した神忠久さん（工学博士）は、ろうかなど横方向は風がないとき毎秒0.2〜0.5mで、人の歩く速さ（毎秒1mほど）よりおそいけれど、階段では毎秒3〜5mで上がり、人が階段を上る速さの10倍以上になると書いています。</p>
<p>また、はじめの煙は10cmほどの厚さで天井にはりつくように流れますが、時間がたつと層が厚くなり、それまで見えていた出口が急に見えなくなります。<b>煙が天井にあるうちににげることが大切</b>です。</p>

<h2>フラッシュオーバーと空気</h2>
<p><b>フラッシュオーバー</b>は、「火災室内の可燃物が加熱され、ある時期に一気に燃えだして室内が炎に包まれる現象」です（札幌市消防局）。天井にたまった熱い煙が、部屋中の家具やかべを上から熱して、まだ燃えていなかった物まで一度に燃え出します。NIST（アメリカ国立標準技術研究所）は、火災のガスが600℃をこえることや、床が受ける熱が1m²あたり20kWになることを、めやすとしてあげています。フラッシュオーバーが起きている部屋の中は、約1,000℃になります。</p>
<p>火が燃え続けるには、空気（酸素）が必要です。このシミュレーターで「部屋のドアを閉める」をえらび、窓も閉めておくと、火は部屋の中の酸素を使ってしまい、とちゅうで弱まります。ただし、火が消えたわけではありません。<b>閉まっているドアを開けると、空気が入って急にはげしく燃え上がることがあります</b>（バックドラフト。札幌市消防局）。けむりが出ている部屋のドアは、開けないでください。</p>

<h2>消防庁のデータで見る火事（令和7年）</h2>
<p>消防庁が令和8年12月8日に発表した「令和7年（1〜12月）における火災の状況（確定値）」によると、令和7年の1年間に全国で起きた火災は<b>{n0(FIRE_TOTAL)}件</b>でした。1日あたり約112件、約13分に1件の火災が起きたことになります。火災で亡くなった人は{n0(DEAD_TOTAL)}人、けがをした人は{n0(HURT_TOTAL)}人です。</p>
<h3>出火原因（すべての火災 {n0(FIRE_TOTAL)}件）上位5つ</h3>
{bars(CAUSE_ALL)}
<h3>建物の火災（{n0(FIRE_BLDG)}件）の出火原因 上位5つ</h3>
{bars(CAUSE_BLDG, color="#dc2626")}
<p>建物の火災のうち、住宅（一般の家・アパートなど）の火災は{n0(FIRE_HOME)}件でした。建物の火災で亡くなった人のうち、住宅火災で亡くなった人は90.4%をしめています。</p>
<h3>住宅火災で亡くなった{n0(HOME_DEAD)}人（放火自殺者等を除く）の、亡くなるまでのようす</h3>
{bars(KEIKA, total=HOME_DEAD, unit="人", color="#7c3aed")}
<p>もっとも多いのは「<b>逃げおくれ</b>」の{KEIKA[0][1]}人で、このページで計算すると約{ESCAPE_PCT:.1f}%です。また、{n0(HOME_DEAD)}人のうち{HOME_DEAD_OLD}人（{OLD_PCT:.1f}%）が65歳以上でした。</p>
<h3>住宅火災で亡くなった{n0(HOME_DEAD)}人の、火元の出火原因 上位5つ</h3>
{bars(CAUSE_DEAD, unit="人", color="#0f766e")}
<p>このほか、「不明・調査中」が{CAUSE_DEAD_UNKNOWN[0]}人（{CAUSE_DEAD_UNKNOWN[1]}%）あります。消防庁は「死者の発生した住宅火災の主な原因は、たばこ、ストーブ、こんろです」とまとめています。</p>

<h2>住宅用火災警報器で、早く気づく</h2>
<p>住宅用火災警報器（住警器）は、煙や熱を感じて、大きな音や声で火事を知らせてくれる機械です。消防庁が令和2年から令和5年までの4年間の住宅火災（失火が原因のもの）を調べたところ、<b>警報器が設置されている場合は、設置されていない場合にくらべて、死者数と損害額は半減、焼損床面積は約6割減</b>でした。</p>
<p>令和8年6月1日時点の全国の設置率は<b>{JUKEIKI_RATE}%</b>、家の中の決められた場所すべてについている割合（条例適合率）は{JUKEIKI_FIT}%です（消防庁）。警報器の寿命は10年とされ、消防庁は、定期的に点検して、設置後10年をめやすに交換するようよびかけています。同じ調査では、作動をたしかめた世帯の4.3%で、電池切れや故障が見つかりました。</p>
<p>このシミュレーターの「警報器あり」は、寝室・2階の階段の上・台所の3か所についている設定です。つける場所の決まりは市町村によってちがうので、家の人といっしょに、自分の家のどこについているか調べてみましょう。</p>

<h2>消防庁「住宅防火 いのちを守る 10のポイント」の4つの習慣</h2>
<ol>
<li>寝たばこは絶対にしない、させない</li>
<li>ストーブの周りに燃えやすいものを置かない</li>
<li>こんろを使うときは火のそばを離れない</li>
<li>コンセントはほこりを清掃し、不必要なプラグは抜く</li>
</ol>
<p>このシミュレーターの4つの出火場所（たばこ・ストーブ・こんろ・コンセント）は、この4つの習慣に合わせてえらびました。6つの対策には、安全装置のついた機器を使う、住宅用火災警報器を定期的に点検して10年をめやすに交換する、防炎品を使う、消火器を置いて使い方をたしかめておく、などがあります。</p>

<h2>よくあるかんちがい</h2>
<ul>
<li><b>「火が見えてからにげればよい」</b> → 煙は炎より先に来ます。警報器が鳴ったり、こげたにおいがしたりしたら、すぐに動きます。</li>
<li><b>「天ぷら油の火は水で消せる」</b> → 水をかけると炎が爆発的に広がります（北九州市消防局）。福岡市消防局も「油鍋に水をかけない」としています。</li>
<li><b>「がんばれば、大きな火でも消せる」</b> → 初期消火は、火が天井にとどくまで。子どもだけで消そうとしてはいけません（東京消防庁・福岡市消防局）。</li>
<li><b>「ドアは開けたままにげたほうが早い」</b> → 燃えている部屋のドアを閉めると、煙と火の広がりをおそくできます（福岡市消防局）。</li>
<li><b>「大事な物を取りに、少しだけもどる」</b> → 外に出たら、絶対に中にもどりません（福岡市消防局）。</li>
<li><b>「ハンカチは必ず水でぬらす」</b> → 神忠久さんは、タオルは水でぬらす必要はなく、ぬらす水をさがしているうちに、にげる時間がなくなると書いています。口と鼻をおおい、姿勢を低くして、すぐににげます。</li>
</ul>

<h2>学校の勉強とのつながり</h2>
<ul>
<li><b>小学3年の社会「地域の安全を守る働き」</b>（教科書では「火事からくらしを守る」などの単元）：消防署、119番通報のしくみ、消防団、学校や町の消火器・火災報知設備などを学びます。このページの「警報器」「119番」「消火器」は、そこで学ぶ内容とつながっています。</li>
<li><b>小学4年の理科「金属、水、空気と温度」</b>：あたためられた空気は上へ動きます。煙が天井にたまり、階段を上がるのは、このためです（<a href="../atatamarikata/">物のあたたまり方シミュレーター</a>）。</li>
<li><b>小学6年の理科「燃焼の仕組み」</b>：物が燃えると、空気中の酸素が使われて二酸化炭素ができます。②の実験や、閉めきった部屋で火が弱まるようすは、この学習とつながっています（<a href="../nenshou/">ものの燃え方と空気のシミュレーター</a>）。</li>
</ul>

<h2>たしかめクイズ</h2>
<div class="kj-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このページで使った式と設定（めやす）</h2>
<ul>
<li><b>火の強さ</b>：Q ＝ α × t²。α ＝ 1,055 ÷（育つ時間）²。育つ時間は600・300・150・75秒（NFPA 92B・NFPA 204。Klote 1997 の表より）。</li>
<li><b>煙のわき出す量</b>：m ＝ 0.071 × Qc<sup>1/3</sup> × z<sup>5/3</sup> ＋ 0.0018 × Qc（kg/秒。Qc は熱のうち気流で運ばれる分で、Q の7割とする設定。z は火元から煙の層までの高さ。NFPA 92B の式）。</li>
<li><b>炎の高さ</b>：0.235 × Q<sup>2/5</sup> − 1.02 × D（m。Heskestad の式。D は火の直径で、床1m²あたり500kWとして求める設定）。</li>
<li><b>上の層の温度</b>：ΔT ＝ 6.85 ×［Q² ÷（A√H × h<sub>k</sub> × A<sub>T</sub>）］<sup>1/3</sup>（McCaffrey・Quintiere・Harkleroad の式。かべは石こうボードとし、kρc ＝ 0.18 を使用）。</li>
<li><b>空気で決まる火の強さの上限</b>：1,500 × A√H（kW）。ドア1つ（はば{WD:g}m・高さ{HD:g}m）で約{1500 * VENT_D:,.0f}kW、窓（はば{WINW:g}m・高さ{WINH:g}m）で約{1500 * VENT_W:,.0f}kW。</li>
<li><b>フラッシュオーバーのめやす</b>：上の層が600℃（NIST）。そのあとは、空気が入る分だけ燃えるとし、30秒後に、ドアが開いているとなりの部屋へ燃えうつる設定。</li>
<li><b>部屋の広さ（設定）</b>：台所6畳（9.72m²）、居間8畳（12.96m²）、寝室8畳（12.96m²）、階段・ろうか4.84m²。天井の高さ{HC:g}m。</li>
<li><b>閉めたドア（設定）</b>：すきまから、開いているときの2%だけ煙と空気が通る。{T_END // 60}分の間は、ドアは燃えぬけないことにしている。</li>
<li><b>酸素（設定）</b>：閉めきった部屋では、酸素が16%より下がると火が弱まり始め、12%でほとんど炎が出なくなる。</li>
<li><b>警報器（設定）</b>：寝室・2階の階段の上・台所にあり、その場所の煙の層が10cmの厚さになったら鳴る。家の人は、鳴ったらすぐ気づく。</li>
<li><b>警報器がないとき（設定）</b>：寝室の煙の層が、床から80cmまで下がったら目がさめる。</li>
<li><b>にげる（設定）</b>：気づいて5秒後に動き出し、2階のろうかの煙の下が50cmより高ければ、25秒で階段から外へ出る。そうでなければ、寝室のドアを閉めてベランダで助けを待つ。</li>
<li><b>初期消火（設定）</b>：大人が気づいてから20秒後に消火器を持って火元に着く。炎が天井にとどく前だけ消せる。</li>
<li>③の顔の高さ（立つ1.3m・中ごし0.9m・はう0.4m）、進む速さ、にげる道のり11mも設定です。見える距離は「煙のこさ（減光係数）×見える距離 ≒ 2」（神忠久）で計算しています。</li>
</ul>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>部屋の中を「上の熱い煙の層」と「下の空気」の2つだけに分けています。本当の煙は、もっと複雑に動き、うすい煙は下の方にもまじります。</li>
<li>煙の層の高さは、実際より早く下がる計算になることがあります。反対に、有毒なガス（一酸化炭素など）のこさは計算していません。煙の層より下にいても、安全とはかぎりません。</li>
<li>警報器は「煙の層の厚さ」で鳴ることにしています。本当の警報器は煙のこさや熱で鳴るので、鳴るまでの時間はちがいます。</li>
<li>かべ・天井・ドアそのものが燃えること、窓ガラスが熱でわれること、風のえいきょうは計算していません。</li>
<li>人は記号の絵で、けがをするようすはえがいていません。にげる時間や消火にかかる時間は、人によって大きくちがいます。</li>
<li><b>実際の火事は、条件で大きく変わります。</b>このページの秒数を「このくらいなら大丈夫」というめやすにしないでください。</li>
</ul>

<h2>まとめ：早く気づいて、低い姿勢で、ドアを閉めてにげる</h2>
<p>火は、時間がたつほど急に大きくなります。煙は炎より先に来て、天井から下がり、階段を上がります。だから、①住宅用火災警報器で早く気づく、②大きな声で知らせる、③姿勢を低くしてにげる、④燃えている部屋のドアを閉める、⑤外に出たらもどらない、⑥安全な場所から119番、が大切です。火遊びは絶対にしないでください。ライターやマッチは、さわらない・遊ばない（東京消防庁）。</p>
"""

REFS = [
    "消防庁「令和7年（1～12月）における火災の状況（確定値）」令和8年12月8日 https://www.fdma.go.jp/pressrelease/statistics/items/20261208_boujou_kasai2.pdf （総出火件数、死者・負傷者数、出火原因別件数、住宅火災の死者の経過別・出火原因別の人数）／一覧ページ https://www.fdma.go.jp/pressrelease/statistics/",
    "消防庁予防課「住宅防火関係 住宅用火災警報器を設置しましょう！」https://www.fdma.go.jp/relocation/html/life/juukei.html （設置されている場合は死者数と損害額は半減、焼損床面積は約6割減＝令和2年から令和5年までの4年間における失火を原因とした住宅火災。寿命は10年。死者の発生した住宅火災の主な原因）",
    "消防庁「消防の動き」2026年10月号「住宅用火災警報器の設置率等の調査結果（令和8年6月1日時点）」https://www.fdma.go.jp/publication/ugoki/items/rei_0810_15.pdf （設置率85.5%、条例適合率66.8%、作動確認で4.3%の世帯に電池切れや故障）",
    "消防庁「火災予防啓発映像『住宅防火 いのちを守る10のポイント』の制作・発表」令和4年2月25日 https://www.soumu.go.jp/main_content/000795012.pdf （4つの習慣・6つの対策）",
    "東京消防庁 電子学習室「リモート防災学習 火災編～小学校5・6年生用～」煙の動き・煙のこわさ https://www.tfd.metro.tokyo.lg.jp/learning/contents/bosai_kasai/contents04_14.html ／姿勢は低く、煙は吸わない https://www.tfd.metro.tokyo.lg.jp/learning/contents/bosai_kasai/contents04_11.html ／消火よりも避難することが一番大切 https://www.tfd.metro.tokyo.lg.jp/learning/contents/bosai_kasai/contents04_7.html ／119番通報 https://www.tfd.metro.tokyo.lg.jp/learning/contents/bosai_kasai/contents04_6.html ／火遊びはしない https://www.tfd.metro.tokyo.lg.jp/learning/contents/bosai_kasai/contents04_16.html",
    "東京消防庁「知っていますか？初期消火」https://www.tfd.metro.tokyo.lg.jp/content/000088094.pdf （火が天井まで達した時は避難を開始しましょう）",
    "福岡市消防局「火災時の初動対応について」https://www.city.fukuoka.lg.jp/syobo/yobo/anzen-anshin/shodoutaiou.html （119番通報、油鍋に水をかけない、火が天井まで届いたら消火をあきらめて避難、燃えている部屋のドアを閉める、低い姿勢で避難、外に出たら絶対に中に戻らない）",
    "北九州市消防局「火災からの避難」https://www.city.kitakyushu.lg.jp/shoubou/file_0024.html （煙の速さ＝水平方向 毎秒約0.5m・垂直方向 毎秒3〜5m）／「てんぷら油火災」https://www.city.kitakyushu.lg.jp/shoubou/file_0020.html （水をかけると炎が爆発的に拡大）",
    "札幌市消防局「フラッシュオーバー・バックドラフト再現実験」https://www.city.sapporo.jp/shobo/shokai/gakko/labo/movie/flashover-backdraft.html （フラッシュオーバーとバックドラフトの説明）",
    "神忠久「生死を分ける避難の知恵 その1 火災避難時の基礎知識」照明工業会報 2014年7月 https://jlma.or.jp/anzen/pdf/bousai_hinan_tie.pdf （燃焼の3要素と消火の方法、煙の広がる速さ、煙のこさ×視界≒2、煙感知器が鳴るこさ、外に出てから再度戻らない）",
    "NIST（アメリカ国立標準技術研究所）“Fire Dynamics” https://www.nist.gov/el/fire-research-division-73300/firegov-fire-service/fire-dynamics （フラッシュオーバーの説明：火災のガスが600℃をこえる、床への熱20kW/m²、フラッシュオーバー中の室内は約1,000℃）",
    "J. Quintiere “A Simple Correlation for Predicting Temperature in a Room Fire” NBSIR 83-2712（1983）https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nbsir83-2712.pdf （上の層の温度の式 ΔT＝6.85［Q²/(A√H・hk・A)］^(1/3)、石こうボードの kρc＝0.18、空気で決まる上限 1,500×A√H kW、フラッシュオーバーのめやすの温度上昇500〜600℃）",
    "J. H. Klote “Prediction of Smoke Movement in Atria: Part I—Physical Concepts” ASHRAE Transactions（1997）https://aivc.org/sites/default/files/airbase_10519.pdf （t² 火災の区分と育つ時間600・300・150・75秒＝NFPA 204・NFPA 92B、プルームの式、Heskestad の炎の高さの式）",
    "文部科学省「小学校学習指導要領（平成29年告示）解説」https://www.mext.go.jp/a_menu/shotou/new-cs/1387014.htm （社会 第3学年「地域の安全を守る働き」、理科 第4学年「金属、水、空気と温度」・第6学年「燃焼の仕組み」）",
    "部屋の広さ、ドアや窓の大きさ、閉めたドアのすきま、酸素と火の弱まり方、警報器が鳴る条件、人が気づく・にげる・消火するまでの時間、出火場所ごとの想定は、このページで決めた設定（めやす）です。",
]

STAGE = r"""
<style>
.panel h2.kj-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.kj-h:first-child{margin-top:0}
#kjWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #334155;background:#0b1220}
#kjHouse{display:block;width:100%;aspect-ratio:3/2;touch-action:pan-y}
.kj-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.kj-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.kj-ctrl .btn{width:auto;padding:11px 18px;min-height:44px}
.kj-ctrl .btn[disabled]{opacity:.45;cursor:not-allowed}
#kjExt{background:#dc2626;color:#fff;border-color:#dc2626}
.kj-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px;align-items:center}
.kj-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 12px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px;min-width:44px}
.kj-chips button.on{background:#fff7ed;border-color:#c2410c;color:#9a3412}
.kj-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px}
.kj-sw{display:inline-flex;align-items:center;gap:8px;border:1.5px solid var(--line);border-radius:999px;padding:8px 14px;font-size:13.5px;font-weight:800;cursor:pointer;min-height:44px;background:#fff;user-select:none}
.kj-sw input{width:18px;height:18px;accent-color:#0f766e}
.kj-sw:has(input:checked){background:#f0fdfa;border-color:#0f766e;color:#115e59}
.kj-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:12px}
.kj-sum div{background:#f1f5f9;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.kj-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.kj-sum b{display:block;font-size:16.5px;color:#0f172a;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.kj-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.kj-meters{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:12px}
.kj-m{border:1px solid var(--line);border-radius:12px;padding:10px 10px 8px;background:#fff;min-width:0}
.kj-m h3{margin:0 0 6px;font-size:13.5px;border:0;padding:0;display:flex;justify-content:space-between;gap:6px;align-items:baseline}
.kj-m h3 em{font-style:normal;font-size:11px;font-weight:800;border-radius:999px;padding:2px 8px;background:#dcfce7;color:#166534;white-space:nowrap}
.kj-m h3 em.w{background:#fef9c3;color:#854d0e}.kj-m h3 em.d{background:#fee2e2;color:#991b1b}.kj-m h3 em.f{background:#7f1d1d;color:#fff}
.kj-m .row{display:grid;grid-template-columns:auto 1fr auto;gap:6px;align-items:center;font-size:11.5px;color:var(--ink-2);font-weight:700;margin-top:4px}
.kj-m .row b{font-size:13px;color:#0f172a;font-variant-numeric:tabular-nums;min-width:3.6em;text-align:right}
.kj-m .bar{height:9px;border-radius:5px;background:#e2e8f0;overflow:hidden}
.kj-m .bar i{display:block;height:100%;width:0;border-radius:5px}
.kj-m .bar.t i{background:linear-gradient(90deg,#38bdf8,#facc15 35%,#f97316 65%,#b91c1c)}
.kj-m .bar.s i{background:#475569}
.kj-note{font-size:13.5px;color:var(--ink);background:#f1f5f9;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7}
.kj-src{font-size:12px;color:var(--ink-2);margin:6px 0 0;line-height:1.6}
#kjLog{margin:10px 0 0;padding:0;list-style:none;display:grid;gap:6px}
#kjLog li{display:grid;grid-template-columns:auto 1fr;gap:8px;align-items:start;background:#fff7ed;border:1px solid #fed7aa;border-radius:12px;padding:8px 12px;font-size:13.5px;line-height:1.65}
#kjLog li.good{background:#f0fdf4;border-color:#bbf7d0}#kjLog li.bad{background:#fff1f2;border-color:#fecdd3}
#kjLog li i{font-style:normal;font-weight:900;font-variant-numeric:tabular-nums;color:#9a3412;white-space:nowrap}
#kjLog li.good i{color:#166534}#kjLog li.bad i{color:#be123c}
#kjTri{display:block;width:100%;aspect-ratio:16/9;border-radius:14px;background:#f8fafc;border:1px solid var(--line);touch-action:pan-y}
#kjEsc{display:block;width:100%;aspect-ratio:16/8;border-radius:14px;background:#e2e8f0;border:1px solid var(--line);touch-action:pan-y}
.kj-slider{margin-top:10px}
.kj-slider label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:14px;margin-bottom:4px}
.kj-slider label b{font-size:19px;color:#c2410c;font-variant-numeric:tabular-nums;white-space:nowrap}
.kj-slider input[type=range]{width:100%;height:34px;accent-color:#c2410c}
.kj-steps{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:10px}
.kj-steps div{border-radius:14px;padding:12px 10px;text-align:center;background:linear-gradient(160deg,#ecfdf5,#f0f9ff);border:1px solid #a7f3d0;min-width:0}
.kj-steps .e{font-size:30px;line-height:1.1;display:block}
.kj-steps b{display:block;font-size:15px;color:#065f46;margin:4px 0 2px}
.kj-steps span{font-size:12.5px;line-height:1.6;color:var(--ink);display:block}
.kj-end{background:linear-gradient(135deg,#fff7ed,#eff6ff);border:1px solid #fed7aa;border-radius:14px;padding:14px 16px;margin-top:12px;font-size:14px;line-height:1.8}
.kj-end b{color:#c2410c}
.kj-warn{background:#fef2f2;border:1px solid #fecaca;border-radius:12px;padding:10px 14px;font-size:13.5px;line-height:1.75;margin:10px 0 0}
.kj-warn b{color:#b91c1c}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:600px}
.article h3{font-size:15px;margin:18px 0 6px}
.kj-bars{display:grid;gap:5px;margin:8px 0 12px}
.kj-bar{display:grid;grid-template-columns:1.2em minmax(6.5em,11em) 1fr minmax(6.2em,auto);gap:8px;align-items:center;font-size:13.5px}
.kj-bar .n{font-weight:900;color:var(--ink-2);text-align:right}
.kj-bar .l{font-weight:700;overflow-wrap:anywhere;line-height:1.35}
.kj-bar .b{height:14px;border-radius:7px;background:#eef2f6;overflow:hidden;min-width:0}
.kj-bar .b i{display:block;height:100%;border-radius:7px}
.kj-bar .v{font-variant-numeric:tabular-nums;font-weight:800;text-align:right;white-space:nowrap}
.kj-bar .v small{font-weight:700;color:var(--ink-2);margin-left:5px}
.kj-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.kj-quiz summary{cursor:pointer;font-weight:700}
.kj-quiz p{margin:8px 0 2px}
@media (max-width:760px){.kj-sum{grid-template-columns:repeat(2,minmax(0,1fr))}.kj-meters{grid-template-columns:repeat(2,minmax(0,1fr))}.kj-steps{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#kjHouse{aspect-ratio:5/4}#kjTri{aspect-ratio:4/5}#kjEsc{aspect-ratio:2/1}.kj-sum b{font-size:15px}.kj-ctrl .btn{padding:11px 14px}.kj-chips button{padding:8px 10px}.kj-bar{grid-template-columns:1em minmax(5em,7.5em) 1fr auto;gap:6px;font-size:12.5px}.kj-bar .v small{display:block;margin:0}.kj-sw{padding:8px 11px;font-size:13px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="kj-h">① 出火場所をえらんで、火と煙の広がりを見る</h2>
    <div id="kjWrap">
      <canvas id="kjHouse" aria-label="2階建ての家を横から見た絵。出火場所から炎が広がり、煙が天井にたまって下がり、階段を上がっていくようす"></canvas>
    </div>
    <div class="kj-chips" id="kjOrigin" role="group" aria-label="出火場所"><span class="kj-lab">出火場所</span>
      <button type="button" data-o="konro">🍳 こんろ</button><button type="button" data-o="stove">🔥 ストーブ</button><button type="button" data-o="outlet">🔌 コンセント</button><button type="button" data-o="tabako">🚬 たばこ</button>
    </div>
    <div class="kj-ctrl">
      <button class="btn btn-primary" id="kjPlay" type="button">▶ はじめる</button>
      <button class="btn btn-ghost" id="kjReset" type="button">↩ はじめにもどす</button>
      <button class="btn" id="kjExt" type="button" disabled>🧯 大人が消火器で消す</button>
    </div>
    <div class="kj-ctrl">
      <label class="kj-sw"><input type="checkbox" id="kjDoor"><span>🚪 部屋のドアを閉める</span></label>
      <label class="kj-sw"><input type="checkbox" id="kjWin"><span>🪟 火元の部屋の窓を開ける</span></label>
      <label class="kj-sw"><input type="checkbox" id="kjAlarm" checked><span>🔔 住宅用火災警報器あり</span></label>
      <label class="kj-sw"><input type="checkbox" id="kjCalm"><span>🫧 動きをへらす</span></label>
    </div>
    <div class="kj-chips" id="kjFuel" role="group" aria-label="燃えやすい物の量"><span class="kj-lab">燃えやすい物の量</span>
      <button type="button" data-f="0">少ない</button><button type="button" data-f="1">ふつう</button><button type="button" data-f="2">多い</button>
    </div>
    <div class="kj-chips" id="kjSpd" role="group" aria-label="時間の進む速さ"><span class="kj-lab">時間の速さ</span>
      <button type="button" data-s="4">ゆっくり（4倍）</button><button type="button" data-s="10">ふつう（10倍）</button><button type="button" data-s="30">はやい（30倍）</button>
    </div>
    <div class="kj-sum">
      <div><span>出火からの時間</span><b id="rT"></b><small id="rTs"></small></div>
      <div><span>火の強さ</span><b id="rQ"></b><small id="rQs"></small></div>
      <div><span>火事に気づいた時間</span><b id="rN"></b><small id="rNs"></small></div>
      <div><span>フラッシュオーバー</span><b id="rF"></b><small id="rFs"></small></div>
    </div>
    <div class="kj-meters" id="kjMeters" aria-label="部屋ごとの天井付近の温度と煙の層"></div>
    <p class="kj-note" id="kjNote"></p>
    <ul id="kjLog" aria-live="polite"></ul>
    <p class="kj-src">「煙の下」は、床から煙の層の下のはしまでの高さです。温度は、天井付近（煙の層）の温度です。学習用のモデルで、<b>実際の火事は条件で大きく変わります</b>。画面の人は記号の絵です。消火器を使うのは大人です。</p>

    <h2 class="kj-h">② 燃焼の3要素：1つ取りのぞくと、火は消える</h2>
    <canvas id="kjTri" aria-label="ろうそくの火と、燃える物・酸素・熱の三角形。1つを取りのぞくと火が消えるようす"></canvas>
    <div class="kj-chips" id="kjTriB" role="group" aria-label="取りのぞくもの"><span class="kj-lab">取りのぞく</span>
      <button type="button" data-k="fuel">🕯 燃える物（しんをつまむ）</button><button type="button" data-k="o2">🫙 酸素（びんをかぶせる）</button><button type="button" data-k="heat">💧 熱（水でひやす）</button><button type="button" data-k="none">🔥 火をつけ直す</button>
    </div>
    <p class="kj-note" id="kjTriNote"></p>
    <p class="kj-src">物が燃え続けるには「燃える物」「酸素」「熱」の3つが必要で、1つでも欠けると燃え続けられません（燃焼の3要素）。小学6年の理科「燃焼の仕組み」では、びんの中でろうそくを燃やすと酸素がへることを学びます。この実験は絵で見るためのものです。本物の火を使う実験は、必ず先生や大人といっしょにしてください。</p>

    <h2 class="kj-h">③ 煙の中をにげる：姿勢と道をえらぶ</h2>
    <canvas id="kjEsc" aria-label="煙がたまったろうかを、えらんだ姿勢で進むようす"></canvas>
    <div class="kj-slider">
      <label for="kjEz"><span>🌫 煙の下の高さ（床から）</span><b id="kjEzV"></b></label>
      <input type="range" id="kjEz" min="20" max="220" step="5" value="110" aria-label="床から煙の層の下までの高さ">
    </div>
    <div class="kj-chips" id="kjEc" role="group" aria-label="煙のこさ"><span class="kj-lab">煙のこさ</span>
      <button type="button" data-c="0.1">うすい</button><button type="button" data-c="0.5">こい</button><button type="button" data-c="2">とてもこい</button>
    </div>
    <div class="kj-chips" id="kjEp" role="group" aria-label="姿勢"><span class="kj-lab">姿勢</span>
      <button type="button" data-p="0">🧍 立って歩く</button><button type="button" data-p="1">🙇 中ごしで進む</button><button type="button" data-p="2">🧎 はって進む</button>
    </div>
    <div class="kj-chips" id="kjEr" role="group" aria-label="にげる道"><span class="kj-lab">道</span>
      <button type="button" data-r="stairs">階段から外へ</button><button type="button" data-r="veranda">ドアを閉めて、窓・ベランダで助けを待つ</button><button type="button" data-r="back">外に出たあと、物を取りにもどる</button>
    </div>
    <div class="kj-ctrl"><button class="btn btn-primary" id="kjEgo" type="button">▶ この方法でにげてみる</button></div>
    <p class="kj-note" id="kjEscOut" aria-live="polite"></p>
    <p class="kj-src">見える距離は「煙のこさ（減光係数）×見える距離≒2」（神忠久）で計算。顔の高さ（立つ1.3m・中ごし0.9m・はう0.4m）、進む速さ、道のり11mは設定（めやす）です。煙の中では、目やのどが痛くなり、落ち着いて考えることもむずかしくなります。</p>
    <div class="kj-steps">
      <div><span class="e">📣</span><b>知らせる</b><span>大きな声で「火事だー！」。安全な場所から119番。</span></div>
      <div><span class="e">🧎</span><b>姿勢を低く</b><span>煙を吸わないように、口と鼻をおおって低く進む。</span></div>
      <div><span class="e">🚪</span><b>ドアを閉める</b><span>燃えている部屋のドアを閉めて、広がりをおそくする。</span></div>
      <div><span class="e">🚫</span><b>もどらない</b><span>外に出たら、絶対に中にもどらない。</span></div>
    </div>
    <p class="kj-warn"><b>⚠ 火遊びは絶対にしない。</b>ライターやマッチは、さわらない・遊ばない（東京消防庁）。このページは、火事のこわさと身の守り方を学ぶためのものです。子どもだけで火を消そうとせず、まず大人に知らせて、にげてください。</p>

    <div class="kj-end" id="kjEnd"></div>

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
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const R = Math.random;

__MODEL__

  // ---------- 状態 ----------
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  const st = { origin: 'stove', door: false, window: false, alarm: true, fuel: 1, speed: 10, run: false, done: false, calm: !!(MQ && MQ.matches) };
  let sim = makeFire(st), TT = 0, lastKey = '', msg = '';
  const DT = 0.25;
  let P = [];                                  // 炎・煙・火の粉のつぶ（絵のためのもの）
  const fmtT = s => { s = Math.max(0, Math.round(s)); const m = Math.floor(s / 60), r = s % 60; return m ? `${m}分${r ? r + '秒' : ''}` : `${r}秒`; };
  const fmtKW = q => q < 10 ? q.toFixed(1) + 'kW' : q < 1000 ? Math.round(q) + 'kW' : (q / 1000).toFixed(1) + 'MW';
  const ROOMX = { K: [0, 3.6], L: [3.6, 8.4], H: [8.4, 10.6], B: [3.6, 8.4] };

  function res() {
    const S = sim.S, e = S.ev, og = S.og, F = S.fires[og.room], r1 = v => v == null ? null : Math.round(v * 10) / 10, o = {}, tp = {}, ar = {};
    for (const k in ZONES) { o[k] = r1(sim.clear(k)); tp[k] = Math.round(S.z[k].T - 273); ar[k] = r1(e.arrive[k]); }
    const w = sim.extWindow();
    return { t: r1(S.t), origin: st.origin, room: og.room, door: st.door ? 'closed' : 'open', window: st.window ? 'open' : 'closed', alarm: st.alarm, fuel: st.fuel, growth: TGN[S.cls], growthTime: TG[S.cls],
      hrr: Math.round(S.hrr), peakHrr: Math.round(S.peak), o2: r1(S.z[og.room].o2), flameTop: r1(Math.min(HC, F.base + F.flame)), smokeLayer: o, temp: tp, smokeArrive: ar,
      flashover: e.flashAt != null, flashoverAt: r1(e.flashAt), spreadFlashoverAt: r1(e.flash2At), alarmAt: r1(e.alarmAt), alarmRoom: e.alarmRoom, noticeAt: r1(e.noticeAt), flameCeilAt: r1(e.flameCeilAt),
      extWindow: w ? [r1(w[0]), r1(w[1])] : null, stairSmokeAt: r1(e.stairSmokeAt), stairBlockedAt: r1(e.stairBlockedAt), weakAt: r1(e.weakAt), escapedAt: r1(e.escapedAt), shelterAt: r1(e.shelterAt),
      extinguished: S.ext, extAt: r1(e.extAt), phase: phase(), done: st.done };
  }
  function phase() {
    const S = sim.S, F = S.fires[S.og.room], e = S.ev;
    if (S.ext) return '消火した';
    if (S.t <= 0) return 'まだ火は出ていない';
    if (e.flashAt != null) return 'フラッシュオーバー';
    if (S.t < F.t0) return 'くすぶっている';
    if (F.f < 0.5) return '空気が足りず弱まっている';
    if (e.flameCeilAt != null) return '炎が天井にとどいた';
    return '火が育っている';
  }
  function advance(sec) {
    const n = Math.max(1, Math.round(sec / DT));
    for (let i = 0; i < n && sim.S.t < T_END; i++) sim.step(DT);
    if (sim.S.t >= T_END - 1e-6 && !st.done) { st.done = true; st.run = false; }
  }
  function reset() { sim = makeFire(st); P = []; st.run = false; st.done = false; msg = ''; lastKey = ''; pers = { u: 0, mode: 'sleep' }; extFx = 0; }

  // ---------- キャンバス ----------
  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1);
    const pw = Math.round(w * d), ph = Math.round(h * d);
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    const x = c.getContext('2d'); x.setTransform(d, 0, 0, d, 0, 0); return [w, h, x];
  }
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  function rr(c, x, y, w, h, r) { c.beginPath(); c.roundRect ? c.roundRect(x, y, w, h, r) : c.rect(x, y, w, h); }
  function pill(c, W, Hh, text, x, y, align, col, size, bg) {
    size = size || 12; c.font = `700 ${size}px ${FONT}`; c.textBaseline = 'middle';
    const tw = c.measureText(text).width, w = tw + 12, hh = size + 8;
    const x0 = clamp(align === 'c' ? x - w / 2 : align === 'r' ? x - w : x, 2, Math.max(2, W - w - 2)), y0 = clamp(y - hh / 2, 2, Hh - hh - 2);
    c.fillStyle = bg || 'rgba(15,23,42,.8)'; rr(c, x0, y0, w, hh, hh / 2); c.fill();
    c.fillStyle = col || '#f8fafc'; c.textAlign = 'left'; c.fillText(text, x0 + 6, y0 + hh / 2 + .5);
    return { x: x0, y: y0, w, h: hh };
  }
  const tempCol = T => { const k = clamp((T - 20) / 780, 0, 1); return k < .33 ? `rgb(${Math.round(lerp(56, 250, k / .33))},${Math.round(lerp(189, 204, k / .33))},${Math.round(lerp(248, 21, k / .33))})` : k < .66 ? `rgb(${Math.round(lerp(250, 249, (k - .33) / .33))},${Math.round(lerp(204, 115, (k - .33) / .33))},22)` : `rgb(${Math.round(lerp(249, 185, (k - .66) / .34))},${Math.round(lerp(115, 28, (k - .66) / .34))},28)`; };

  // ---------- ① 家の絵 ----------
  const hc = $('kjHouse');
  let pers = { u: 0, mode: 'sleep' }, extFx = 0;
  const STARS = (() => { const r = rng(11), a = []; for (let i = 0; i < 46; i++) a.push([r(), r() * .5, .5 + r()]); return a; })();
  const PATH = [[6.9, F2], [8.15, F2], [8.9, F2], [10.2, 0], [10.9, 0], [11.25, 0]];
  function pathPt(u) { const n = PATH.length - 1, f = clamp(u, 0, 1) * n, i = Math.min(n - 1, Math.floor(f)), k = f - i; return [lerp(PATH[i][0], PATH[i + 1][0], k), lerp(PATH[i][1], PATH[i + 1][1], k)]; }
  function geom(W, H) {
    const small = W < 520, top = small ? 30 : 36, bot = small ? 44 : 50;
    const s = Math.min((W - 4) / 12.1, (H - top - bot) / 6.7), ox = (W - 12.1 * s) / 2 + .55 * s, gy = top + 6.45 * s + Math.max(0, (H - top - bot - 6.7 * s) / 2);
    return { s, ox, gy, top, bot, small };
  }
  function emit(real) {
    if (!st.run && !extFx) return;
    const S = sim.S, lim = st.calm ? 70 : (hc.clientWidth < 520 ? 240 : 420), dens = st.calm ? .25 : 1;
    for (const k in S.fires) {
      const F = S.fires[k], Q = F.Q; if (Q < .5) continue;
      const [x0, x1] = ROOMX[k], fo = F.fo != null, org = k === S.og.room, cx = org ? S.og.x : (x0 + x1) / 2;
      const D = Math.sqrt(4 * Q / (Math.PI * HRRPUA)), wd = fo ? (x1 - x0) * .94 : clamp(D * 1.3, .12, (x1 - x0) * .8), cc = clamp(cx, x0 + wd / 2 + .05, x1 - wd / 2 - .05);
      const fh = fo ? HC - .1 : Math.min(F.flame, HC - F.base + .25), rate = (fo ? 150 : Q < 5 ? 3 : 16 + 46 * Math.sqrt(Q / 300)) * dens;
      let n = rate * real; n = Math.floor(n) + (R() < n % 1 ? 1 : 0);
      for (let i = 0; i < n && P.length < lim; i++) {
        const life = .45 + R() * .5, by = fo ? R() * .5 : F.base;
        P.push({ k: 'f', x: cc + (R() - .5) * wd, y: by, vx: (R() - .5) * .5, vy: Math.max(.25, fh) / life * (.55 + R() * .6), a: 0, life, r: clamp(.1 + .3 * Math.sqrt(Q / 900), .08, .42) * (.7 + R() * .6), top: ZONES[k].f + HC - .04, x0, x1 });
      }
      if (F.base + F.flame >= HC - .15 || fo) {            // 天井をはう炎
        let m = (fo ? 40 : 14) * dens * real; m = Math.floor(m) + (R() < m % 1 ? 1 : 0);
        for (let i = 0; i < m && P.length < lim; i++) P.push({ k: 'f', x: cc + (R() - .5) * wd, y: HC - .12 - R() * .2, vx: (R() < .5 ? -1 : 1) * (.6 + R() * 1.2), vy: .05, a: 0, life: .5 + R() * .4, r: .16 + R() * .14, top: HC - .04, x0, x1 });
      }
      if (Q > 120 && R() < (st.calm ? .02 : .12) * real * 60 / 6) P.push({ k: 's', x: cc + (R() - .5) * wd, y: F.base + R() * .6, vx: (R() - .5) * 2.2, vy: 1 + R() * 2.2, a: 0, life: .8 + R() * .7, r: .02, top: HC - .02, x0, x1 });
      const sr = (Q < 5 ? 5 : 9) * dens * real; let ns = Math.floor(sr) + (R() < sr % 1 ? 1 : 0);        // 立ちのぼる煙
      const zl = sim.zAbs(k) - ZONES[k].f;
      for (let i = 0; i < ns && P.length < lim; i++) P.push({ k: 'm', x: cc + (R() - .5) * wd * .7, y: F.base + Math.min(fh, 1.2) * R(), vx: (R() - .5) * .3, vy: .9 + R() * .9, a: 0, life: 1.6 + R(), r: .14 + R() * .16, top: Math.max(zl, .3) + .1, x0, x1, g: .5 });
    }
    // ドアの上からとなりへ流れ出る煙・階段を上がる煙
    for (const d of DOORS) {
      if (!(d.m > .002)) continue;
      const wx = d.a === 'K' ? 3.6 : 8.4, dir = (d.src === 'K' || (d.src === 'L' && d.a === 'L') || (d.src === 'B')) ? 1 : -1, yb = (d.b === 'H' && d.a === 'B') ? F2 : 0;
      const rate = clamp(d.m * 40, .6, 9) * dens * real * (st.door ? .5 : 1); let n = Math.floor(rate) + (R() < rate % 1 ? 1 : 0);
      const dst = d.src === d.a ? d.b : d.a;
      for (let i = 0; i < n && P.length < lim; i++) {
        const up = dst === 'H';
        P.push({ k: 'm', x: wx + dir * .05, y: yb + HD - .05 - R() * (st.door ? .04 : .3), vx: dir * (.5 + R() * .5), vy: up ? 1.8 + R() * 1.6 : .25, a: 0, life: up ? 2 + R() : 1.4 + R(), r: .14 + R() * .14, top: up ? HT - .1 : yb + HC - .08, x0: ROOMX[dst][0], x1: ROOMX[dst][1], g: .6 });
      }
    }
    if (extFx > 0) { const og = S.og; for (let i = 0; i < (st.calm ? 1 : 4) && P.length < lim + 40; i++) P.push({ k: 'e', x: og.x + 1.0, y: 1.05, vx: -(2.2 + R() * 1.4), vy: (R() - .6) * 1.6, a: 0, life: .5 + R() * .3, r: .09 + R() * .1, top: HC, x0: ROOMX[og.room][0], x1: ROOMX[og.room][1] }); }
  }
  function moveP(real) {
    for (const p of P) {
      p.a += real; p.x += p.vx * real; p.y += p.vy * real;
      if (p.k === 's') p.vy -= 3.2 * real;
      if (p.k === 'f' && !st.calm) p.vx += (R() - .5) * 2.4 * real;
      if (p.y > p.top) { p.y = p.top; p.vy = 0; if (p.k === 'm') p.vx += (R() - .5) * .4; else if (p.k === 'f') p.vx = (p.vx || (R() - .5)) * 1.02; }
      if (p.x < p.x0 + .08) { p.x = p.x0 + .08; p.vx = Math.abs(p.vx) * .5; } else if (p.x > p.x1 - .08) { p.x = p.x1 - .08; p.vx = -Math.abs(p.vx) * .5; }
    }
    if (P.length) P = P.filter(p => p.a < p.life);
  }
  function person(c, x, y, s, pose, col) {       // 記号の人。pose 0=立つ 1=低い姿勢 2=ねている 3=手をふる
    c.save(); c.translate(x, y); c.lineCap = 'round'; c.lineJoin = 'round';
    const u = s * .11; c.strokeStyle = col || '#0f766e'; c.fillStyle = '#fde0c2'; c.lineWidth = Math.max(2, u * .9);
    if (pose === 2) { c.beginPath(); c.arc(0, -u * 1.2, u * 1.25, 0, 6.3); c.fill(); c.restore(); return; }
    if (pose === 1) {
      c.beginPath(); c.moveTo(-u * 4, -u * 3.2); c.lineTo(u * 1.2, -u * 4.2); c.stroke();                    // 体
      c.beginPath(); c.moveTo(-u * 4, -u * 3.2); c.lineTo(-u * 3.2, 0); c.moveTo(-u * 2.2, -u * 3.5); c.lineTo(-u * 4.8, -u * .2); c.moveTo(u * 1.2, -u * 4.2); c.lineTo(u * 1.8, 0); c.stroke();
      c.beginPath(); c.arc(u * 2.9, -u * 4.9, u * 1.5, 0, 6.3); c.fill(); c.strokeStyle = '#e2e8f0'; c.lineWidth = Math.max(1.5, u * .7); c.beginPath(); c.moveTo(u * 3.4, -u * 4.4); c.lineTo(u * 4.4, -u * 4.6); c.stroke();
    } else {
      c.beginPath(); c.moveTo(0, -u * 8.2); c.lineTo(0, -u * 3.6); c.lineTo(-u * 1.6, 0); c.moveTo(0, -u * 3.6); c.lineTo(u * 1.6, 0); c.stroke();
      c.beginPath(); c.moveTo(0, -u * 7.2); c.lineTo(-u * 2.2, pose === 3 ? -u * 10.4 : -u * 4.8); c.moveTo(0, -u * 7.2); c.lineTo(u * 2.2, pose === 3 ? -u * 10.4 : -u * 4.8); c.stroke();
      c.beginPath(); c.arc(0, -u * 9.9, u * 1.6, 0, 6.3); c.fill();
    }
    c.restore();
  }
  function drawHouse() {
    const [W, H, c] = fit(hc), Gm = geom(W, H), s = Gm.s, S = sim.S, e = S.ev, og = S.og;
    const X = x => Gm.ox + x * s, Y = y => Gm.gy - y * s, fs = Gm.small ? 10 : 11.5;
    // 夜の空
    const sky = c.createLinearGradient(0, 0, 0, H); sky.addColorStop(0, '#0b1220'); sky.addColorStop(1, '#1e293b'); c.fillStyle = sky; c.fillRect(0, 0, W, H);
    for (const q of STARS) { c.fillStyle = `rgba(226,232,240,${.35 + .3 * Math.sin(TT * .6 + q[0] * 30) * (st.calm ? 0 : 1)})`; c.fillRect(q[0] * W, Gm.top + q[1] * H * .6, q[2], q[2]); }
    c.fillStyle = '#fef9c3'; c.beginPath(); c.arc(X(1.2), Y(5.5), .32 * s, 0, 6.3); c.fill(); c.fillStyle = '#0d1525'; c.beginPath(); c.arc(X(1.34), Y(5.6), .28 * s, 0, 6.3); c.fill();
    c.fillStyle = '#14532d'; c.fillRect(0, Y(0), W, H - Y(0)); c.fillStyle = '#166534'; c.fillRect(0, Y(0), W, 3);
    const clipRooms = () => { c.beginPath(); for (const k in ZONES) { const [x0, x1] = ROOMX[k], Z = ZONES[k]; c.rect(X(x0), Y(Z.f + Z.H), (x1 - x0) * s, Z.H * s); } c.clip(); };
    // 屋根
    c.fillStyle = '#7c2d12'; c.beginPath(); c.moveTo(X(3.3), Y(5.0)); c.lineTo(X(7.1), Y(6.25)); c.lineTo(X(10.9), Y(5.0)); c.closePath(); c.fill();
    c.fillStyle = '#9a3412'; c.fillRect(X(-.15), Y(2.6), 3.75 * s, .2 * s + 1);
    c.strokeStyle = '#94a3b8'; c.lineWidth = 1.5; c.beginPath(); c.moveTo(X(1.9), Y(2.6)); c.lineTo(X(1.9), Y(3.5)); c.lineTo(X(3.6), Y(3.5)); c.stroke(); for (let i = 1; i < 5; i++) { c.beginPath(); c.moveTo(X(1.9 + i * .34), Y(2.6)); c.lineTo(X(1.9 + i * .34), Y(3.5)); c.stroke(); }
    // 部屋のかべ紙
    const bg = { K: '#fef3c7', L: '#fdebd3', H: '#e7e5e4', B: '#dbeafe' };
    const rect = (k, f) => { const [x0, x1] = ROOMX[k], Z = ZONES[k]; f(X(x0), Y(Z.f + Z.H), (x1 - x0) * s, Z.H * s); };
    for (const k in ZONES) { c.fillStyle = bg[k]; rect(k, (x, y, w, h) => c.fillRect(x, y, w, h)); }
    c.fillStyle = '#d6d3d1'; c.fillRect(X(8.4), Y(F2), .75 * s, .2 * s);                                   // 2階のおどり場
    // 窓
    const wins = { K: [1.2, 2.3], L: [4.3, 5.5], B: [4.2, 5.4] };
    for (const k in wins) {
      const [a, b] = wins[k], f = ZONES[k].f, open = st.window && k === og.room, lit = S.fires[k] ? clamp(S.fires[k].Q / 600, 0, 1) : 0;
      c.fillStyle = '#64748b'; c.fillRect(X(a) - 2, Y(f + 1.9) - 2, (b - a) * s + 4, 1.0 * s + 4);
      c.fillStyle = lit > 0 ? `rgb(${Math.round(lerp(30, 250, lit))},${Math.round(lerp(41, 140, lit))},${Math.round(lerp(80, 40, lit))})` : '#1e2a4a'; c.fillRect(X(a), Y(f + 1.9), (b - a) * s, 1.0 * s);
      c.strokeStyle = '#94a3b8'; c.lineWidth = 1.5; c.beginPath(); c.moveTo(X(open ? a + (b - a) * .22 : (a + b) / 2), Y(f + 1.9)); c.lineTo(X(open ? a + (b - a) * .22 : (a + b) / 2), Y(f + .9)); c.stroke();
      if (open) { c.fillStyle = '#7dd3fc'; c.font = `800 ${fs}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; const ph = st.calm ? 0 : (TT * .8) % 1; c.globalAlpha = .9; c.fillText('空気 →', X((a + b) / 2 + .1 + ph * .12), Y(f + 1.4)); c.globalAlpha = 1; }
    }
    // 家具（燃えると黒くなる）
    const burn = k => S.z[k].burn || 0, bx = (col, k) => { c.fillStyle = col; };
    // 台所
    c.fillStyle = '#e5e7eb'; c.fillRect(X(.25), Y(.85), 2.0 * s, .85 * s); c.fillStyle = '#9ca3af'; c.fillRect(X(.25), Y(.9), 2.0 * s, .06 * s);
    c.fillStyle = '#374151'; c.fillRect(X(.62), Y(.93), .56 * s, .05 * s); c.fillStyle = '#6b7280'; rr(c, X(.68), Y(1.12), .44 * s, .19 * s, 3); c.fill(); c.fillRect(X(1.1), Y(1.07), .22 * s, .035 * s);
    c.fillStyle = '#94a3b8'; c.beginPath(); c.moveTo(X(.5), Y(1.95)); c.lineTo(X(1.3), Y(1.95)); c.lineTo(X(1.5), Y(1.75)); c.lineTo(X(.3), Y(1.75)); c.closePath(); c.fill(); c.fillRect(X(.75), Y(2.4), .3 * s, .45 * s);
    c.fillStyle = '#f1f5f9'; rr(c, X(2.6), Y(1.75), .72 * s, 1.75 * s, 3); c.fill(); c.strokeStyle = '#cbd5e1'; c.lineWidth = 1; c.strokeRect(X(2.6), Y(1.75), .72 * s, .6 * s);
    // 居間
    c.fillStyle = '#60a5fa'; rr(c, X(3.95), Y(.5), 1.5 * s, .5 * s, 4); c.fill(); c.fillStyle = '#3b82f6'; rr(c, X(3.95), Y(.95), .28 * s, .95 * s, 4); c.fill(); c.fillStyle = '#93c5fd'; rr(c, X(4.25), Y(.62), 1.15 * s, .16 * s, 3); c.fill();
    c.fillStyle = '#a16207'; c.fillRect(X(5.5), Y(.45), .3 * s, .04 * s); c.fillRect(X(5.63), Y(.45), .04 * s, .45 * s); c.fillStyle = '#e5e7eb'; c.beginPath(); c.ellipse(X(5.65), Y(.47), .09 * s, .03 * s, 0, 0, 6.3); c.fill();
    c.fillStyle = '#d1d5db'; rr(c, X(5.78), Y(.55), .5 * s, .55 * s, 3); c.fill(); c.fillStyle = '#f97316'; c.fillRect(X(5.84), Y(.42), .38 * s, .2 * s); c.fillStyle = '#6b7280'; c.fillRect(X(5.78), Y(.6), .5 * s, .05 * s);
    c.strokeStyle = '#94a3b8'; c.lineWidth = 1; c.beginPath(); c.moveTo(X(5.5), Y(1.72)); c.lineTo(X(6.7), Y(1.72)); c.stroke();
    [['#fca5a5', 5.6], ['#86efac', 5.95], ['#fde68a', 6.3]].forEach(([col, x], i) => { c.fillStyle = col; c.fillRect(X(x), Y(1.72), .26 * s, (.42 + i * .06) * s); });
    c.fillStyle = '#44403c'; c.fillRect(X(7.15), Y(.45), 1.1 * s, .45 * s); c.fillStyle = '#111827'; rr(c, X(7.25), Y(1.2), .9 * s, .7 * s, 2); c.fill(); c.fillStyle = '#1d4ed8'; c.fillRect(X(7.3), Y(1.15), .8 * s, .58 * s);
    c.fillStyle = '#f8fafc'; c.fillRect(X(7.82), Y(.34), .16 * s, .18 * s); c.fillStyle = '#334155'; c.fillRect(X(7.86), Y(.3), .03 * s, .05 * s); c.fillRect(X(7.92), Y(.3), .03 * s, .05 * s);
    c.fillStyle = '#fda4af'; c.fillRect(X(4.18), Y(1.98), .18 * s, 1.15 * s); c.fillRect(X(5.44), Y(1.98), .18 * s, 1.15 * s);
    // 寝室
    c.fillStyle = '#a8a29e'; rr(c, X(3.85), Y(F2 + 1.8), 1.0 * s, 1.8 * s, 3); c.fill(); c.strokeStyle = '#78716c'; c.beginPath(); c.moveTo(X(4.35), Y(F2 + 1.8)); c.lineTo(X(4.35), Y(F2)); c.stroke();
    c.fillStyle = '#92400e'; c.fillRect(X(5.6), Y(F2 + .32), 2.2 * s, .32 * s); c.fillRect(X(7.72), Y(F2 + .8), .1 * s, .8 * s);
    c.fillStyle = '#f8fafc'; rr(c, X(7.2), Y(F2 + .5), .48 * s, .16 * s, 4); c.fill(); c.fillStyle = '#818cf8'; rr(c, X(5.65), Y(F2 + .55), 1.6 * s, .25 * s, 5); c.fill();
    // 階段・げんかん
    c.fillStyle = '#a8a29e'; for (let i = 0; i < 8; i++) c.fillRect(X(10.3 - i * .165 - .165), Y((i + 1) * F2 / 8), .2 * s + 1, (i + 1) * F2 / 8 * s);
    c.fillStyle = '#78350f'; c.fillRect(X(10.28), Y(.42), .25 * s, .42 * s);
    // 火の部屋は黒くこげる・フラッシュオーバーは部屋全体が明るくなる（ゆっくり変わる）
    for (const k in S.fires) {
      const F = S.fires[k], b = burn(k);
      c.fillStyle = `rgba(28,18,12,${.5 * b})`; rect(k, (x, y, w, h) => c.fillRect(x, y, w, h));
      const [x0, x1] = ROOMX[k], cx = k === og.room ? og.x : (x0 + x1) / 2, gl = clamp(Math.sqrt(F.Q / 1500), 0, 1);
      if (gl > .01) { const g = c.createRadialGradient(X(cx), Y(F.base + .3), 2, X(cx), Y(F.base + .3), (1 + 3.4 * gl) * s); g.addColorStop(0, `rgba(255,170,60,${.5 * gl + .12})`); g.addColorStop(1, 'rgba(255,120,30,0)'); c.save(); c.beginPath(); rect(k, (x, y, w, h) => c.rect(x, y, w, h)); c.clip(); c.fillStyle = g; c.fillRect(0, 0, W, H); c.restore(); }
      if (F.fo != null) { const a = sm((S.t - F.fo) / 10); c.fillStyle = `rgba(255,110,20,${.42 * a})`; rect(k, (x, y, w, h) => c.fillRect(x, y, w, h)); }
    }
    // ねている人・にげる人
    if (pers.mode === 'sleep') { person(c, X(7.42), Y(F2 + .6), s, 2); if (!st.calm || true) { c.fillStyle = 'rgba(30,41,59,.75)'; c.font = `800 ${fs}px ${FONT}`; c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillText('Zzz', X(7.5), Y(F2 + 1.05)); } }
    // くすぶり・小さな火の赤い点
    { const F = S.fires[og.room]; if (!S.ext && S.t > 0 && F.Q < 6) { c.fillStyle = `rgba(239,68,68,${.75 + .2 * Math.sin(TT * 2)})`; c.beginPath(); c.arc(X(og.x), Y(og.base + .03), Math.max(2.2, .05 * s), 0, 6.3); c.fill(); } }
    // 煙の層
    for (const k in ZONES) {
      const Z = ZONES[k], [x0, x1] = ROOMX[k], d = sim.depth(k); if (d < .01) continue;
      const Tc = S.z[k].T - 273, yt = Y(Z.f + Z.H), yb = Y(Z.f + Z.H - d), dk = clamp(.42 + d * .22 + Tc / 900, 0, .93);
      const g = c.createLinearGradient(0, yt, 0, yb + 6); const fd = clamp(1 - Math.min(.22 * s, (yb - yt) * .5) / (yb - yt + 6), 0, .98); g.addColorStop(0, `rgba(24,22,24,${dk})`); g.addColorStop(fd, `rgba(46,44,50,${dk * .94})`); g.addColorStop(1, `rgba(70,68,76,${dk * .25})`);
      c.fillStyle = g; c.beginPath(); c.moveTo(X(x0), yt); c.lineTo(X(x1), yt); c.lineTo(X(x1), yb);
      const n = 14; for (let i = n; i >= 0; i--) { const xx = x0 + (x1 - x0) * i / n; c.lineTo(X(xx), yb + (st.calm ? 0 : Math.sin(TT * 1.3 + xx * 2.1 + Z.f) * .045 * s)); }
      c.closePath(); c.fill();
      if (Tc > 300) { c.fillStyle = `rgba(255,110,30,${clamp((Tc - 300) / 700, 0, 1) * .3})`; c.fillRect(X(x0), yt, (x1 - x0) * s, Math.max(2, yb - yt)); }
    }
    c.save(); clipRooms();
    for (const p of P) if (p.k === 'm') { const f = p.a / p.life; c.fillStyle = `rgba(60,58,66,${.3 * Math.sin(Math.PI * Math.min(1, f * 1.1))})`; c.beginPath(); c.arc(X(p.x), Y(p.y), p.r * s * (1 + f * .9), 0, 6.3); c.fill(); }
    c.restore();
    // 炎・火の粉（つぶ）
    c.save(); clipRooms(); c.globalCompositeOperation = 'lighter';
    for (const p of P) {
      if (p.k === 'f') { const f = p.a / p.life, r = p.r * s * (1 - .55 * f); c.fillStyle = f < .25 ? `rgba(255,214,120,${.36 * (1 - f)})` : f < .6 ? `rgba(255,130,30,${.34 * (1 - f)})` : `rgba(215,55,20,${.3 * (1 - f)})`; c.beginPath(); c.arc(X(p.x), Y(p.y), Math.max(1.2, r), 0, 6.3); c.fill(); }
      else if (p.k === 's') { c.fillStyle = `rgba(255,220,120,${1 - p.a / p.life})`; c.fillRect(X(p.x), Y(p.y), 1.8, 1.8); }
    }
    c.restore();
    c.save(); clipRooms();
    for (const p of P) if (p.k === 'e') { c.fillStyle = `rgba(253,242,248,${.7 * (1 - p.a / p.life)})`; c.beginPath(); c.arc(X(p.x), Y(p.y), p.r * s * (1 + p.a), 0, 6.3); c.fill(); }
    c.restore();
    // かべ・床・ドア
    c.fillStyle = '#57534e';
    const wall = (x, y0, y1) => c.fillRect(X(x) - .06 * s, Y(y1), .12 * s, (y1 - y0) * s);
    wall(0, 0, HC); wall(10.6, HD, HT); wall(3.6, HD, HC); wall(8.4, HD, HC); wall(3.6, F2, HT); wall(8.4, F2 + HD, HT);
    c.fillRect(X(-.06), Y(HC + .2), 8.46 * s + .12 * s, .2 * s); c.fillRect(X(-.06), Y(0) , 10.72 * s, .08 * s); c.fillRect(X(3.54), Y(HT + .1), 7.12 * s, .1 * s);
    const door = (x, y0, closed, sw) => { if (closed) { c.fillStyle = '#b45309'; c.fillRect(X(x) - .05 * s, Y(y0 + HD), .1 * s, HD * s); c.fillStyle = '#fde68a'; c.beginPath(); c.arc(X(x), Y(y0 + 1), Math.max(1.6, .035 * s), 0, 6.3); c.fill(); } else { c.fillStyle = 'rgba(180,83,9,.85)'; c.beginPath(); c.moveTo(X(x), Y(y0 + HD)); c.lineTo(X(x + sw * .5), Y(y0 + HD - .06)); c.lineTo(X(x + sw * .5), Y(y0 + .05)); c.lineTo(X(x), Y(y0)); c.closePath(); c.fill(); } };
    const bedClosed = st.door || pers.mode === 'shelter';
    door(3.6, 0, st.door, -1); door(8.4, 0, st.door, -1); door(8.4, F2, bedClosed, -1);
    c.fillStyle = '#7c2d12'; c.fillRect(X(10.6) - .05 * s, Y(HD), .1 * s, HD * s); c.fillStyle = '#fde68a'; c.beginPath(); c.arc(X(10.6), Y(1), Math.max(1.6, .035 * s), 0, 6.3); c.fill();
    // 天井の温度の色・部屋の名前とメーター
    for (const k in ZONES) {
      const Z = ZONES[k], [x0, x1] = ROOMX[k], Tc = S.z[k].T - 273, d = sim.depth(k);
      c.fillStyle = d > .01 ? tempCol(Tc) : '#64748b'; c.fillRect(X(x0) + .08 * s, Y(Z.f + Z.H) - 1, (x1 - x0) * s - .16 * s, 3);
      const cl = sim.clear(k), nm = k === 'H' ? (Gm.small ? '階段' : '階段・ろうか') : Z.n, yy = k === 'H' ? Y(F2 + 1.45) : Y(Z.f + .95);
      const fo = S.fires[k] && S.fires[k].fo != null;
      const t1 = d > .01 ? `${nm} ${Math.round(Tc)}℃` : nm, p = pill(c, W, H, t1, X((x0 + x1) / 2), yy - (fs + 9), 'c', '#fff', fs, fo ? 'rgba(153,27,27,.92)' : 'rgba(15,23,42,.72)');
      if (d > .01) pill(c, W, H, fo ? '部屋全体が燃えている' : `煙の下 ${cl.toFixed(1)}m`, X((x0 + x1) / 2), yy + 2, 'c', '#0f172a', fs, cl <= CRAWL ? 'rgba(254,202,202,.95)' : cl < 1.5 ? 'rgba(254,240,138,.95)' : 'rgba(255,255,255,.92)');
    }
    // 警報器
    if (st.alarm) for (const [k, ax, ay] of [['K', 1.9, HC], ['H', 9.6, HT], ['B', 6.3, HT]]) {
      const on = e.alarmAt != null && !S.ext && sim.depth(k) >= DET;
      c.fillStyle = on ? '#fecaca' : '#f8fafc'; c.strokeStyle = '#475569'; c.lineWidth = 1; c.beginPath(); c.ellipse(X(ax), Y(ay) + .06 * s, .16 * s, .06 * s, 0, 0, 6.3); c.fill(); c.stroke();
      c.fillStyle = on ? '#dc2626' : '#22c55e'; c.beginPath(); c.arc(X(ax), Y(ay) + .06 * s, Math.max(1.3, .025 * s), 0, 6.3); c.fill();
      if (on) { if (!st.calm) for (let i = 0; i < 2; i++) { const ph = ((TT * .7 + i * .5) % 1); c.strokeStyle = `rgba(248,113,113,${.6 * (1 - ph)})`; c.lineWidth = 1.5; c.beginPath(); c.arc(X(ax), Y(ay) + .06 * s, (.2 + ph * .5) * s, .15 * Math.PI, .85 * Math.PI); c.stroke(); } if (k === e.alarmRoom) pill(c, W, H, Gm.small ? 'ピーッ 火事です' : 'ピーッ ピーッ 火事です', X(ax), Y(ay) - .3 * s, 'c', '#7f1d1d', fs, 'rgba(254,226,226,.96)'); }
    }
    // 人
    if (pers.mode !== 'sleep') {
      let px, py, pose = 0, say = '';
      if (pers.mode === 'wake') { px = 6.9; py = F2; say = '火事だー！'; }
      else if (pers.mode === 'esc') { [px, py] = pathPt(pers.u); pose = sim.clear('H') < 1.5 && pers.u < .82 ? 1 : 0; say = pers.u < .3 ? '火事だー！' : ''; }
      else if (pers.mode === 'out') { px = 11.25; py = 0; say = '外から119番'; }
      else { px = 2.75; py = 2.8; pose = 3; say = Gm.small ? '助けて！119番' : 'ドアを閉めた。助けて！ 119番'; }
      person(c, X(px), Y(py), s, pose);
      if (say) pill(c, W, H, say, X(px), Y(py) - (pose === 1 ? .75 : 1.35) * s, 'c', '#0f172a', fs, 'rgba(255,255,255,.96)');
      if (pers.mode === 'out') pill(c, W, H, 'もどらない', X(px), Y(py) - 1.35 * s - (fs + 11), 'c', '#fff', fs, 'rgba(15,118,110,.95)');
    }
    if (extFx > 0) { person(c, X(og.x + 1.15), Y(0), s, 0, '#1d4ed8'); c.fillStyle = '#dc2626'; rr(c, X(og.x + .98), Y(1.15), .12 * s, .34 * s, 2); c.fill(); }
    // 上の表示
    c.fillStyle = 'rgba(11,18,32,.88)'; c.fillRect(0, 0, W, Gm.top - 4);
    const p1 = pill(c, W, H, '⏱ ' + fmtT(S.t), 5, Gm.top / 2 - 2, 'l', '#0f172a', fs + 2, '#fde68a');
    const p2 = pill(c, W, H, '🔥 ' + fmtKW(S.hrr), p1.x + p1.w + 5, Gm.top / 2 - 2, 'l', '#fff', fs + 1, S.hrr > 1000 ? 'rgba(185,28,28,.95)' : 'rgba(194,65,12,.95)');
    pill(c, W, H, st.run || S.t > 0 ? phase() : '▶ をおすと、' + og.n + 'から火が出ます', p2.x + p2.w + 5, Gm.top / 2 - 2, 'l', '#f8fafc', fs + 1, 'rgba(51,65,85,.9)');
    // 下の時間の線
    const y0 = H - Gm.bot + 6, tx0 = 10, tw = W - 20, xt = t => tx0 + t / T_END * tw;
    c.fillStyle = 'rgba(11,18,32,.9)'; c.fillRect(0, H - Gm.bot, W, Gm.bot);
    c.fillStyle = '#334155'; rr(c, tx0, y0 + 10, tw, 7, 3.5); c.fill();
    const w = sim.extWindow(); if (w && !S.ext) { c.fillStyle = 'rgba(74,222,128,.85)'; const b = w[1] == null ? Math.max(w[0], S.t) : w[1]; if (b > w[0]) c.fillRect(xt(w[0]), y0 + 10, xt(Math.min(b, T_END)) - xt(w[0]), 7); }
    c.fillStyle = '#f97316'; rr(c, tx0, y0 + 10, Math.max(2, xt(S.t) - tx0), 7, 3.5); c.fill();
    if (w && !S.ext) { c.fillStyle = 'rgba(74,222,128,.9)'; const b = w[1] == null ? Math.max(w[0], S.t) : w[1]; if (b > w[0]) c.fillRect(xt(w[0]), y0 + 15, xt(Math.min(b, T_END)) - xt(w[0]), 2); }
    c.font = `700 ${Gm.small ? 9 : 10.5}px ${FONT}`; c.textBaseline = 'top'; c.textAlign = 'center'; c.fillStyle = '#94a3b8';
    for (let m = 0; m <= 10; m += Gm.small ? 2 : 1) { c.fillRect(xt(m * 60) - .5, y0 + 18, 1, 4); c.fillText(m + '分', clamp(xt(m * 60), 12, W - 14), y0 + 23); }
    const marks = [[e.noticeAt, '🔔', '#fde68a'], [e.flameCeilAt, '🔺', '#fb923c'], [e.stairBlockedAt, '🚫', '#fca5a5'], [e.flashAt, '💥', '#f87171'], [e.extAt, '🧯', '#86efac']];
    c.textBaseline = 'bottom'; c.font = `${Gm.small ? 11 : 13}px ${FONT}`;
    for (const [t, ic, col] of marks) if (t != null) { c.fillStyle = col; c.fillRect(xt(t) - 1, y0 + 7, 2, 12); c.fillText(ic, clamp(xt(t), 9, W - 9), y0 + 9); }
  }

  // ---------- 文字 ----------
  const MET = ['K', 'L', 'H', 'B'];
  $('kjMeters').innerHTML = MET.map(k => `<div class="kj-m"><h3><span>${k === 'H' ? '階段・2階ろうか' : ZONES[k].n}</span><em id="ms${k}">安全</em></h3><div class="row"><span>🌡 天井</span><div class="bar t"><i id="mt${k}"></i></div><b id="mT${k}"></b></div><div class="row"><span>🌫 煙の下</span><div class="bar s"><i id="mz${k}"></i></div><b id="mZ${k}"></b></div></div>`).join('');
  function logItems() {
    const S = sim.S, e = S.ev, og = S.og, L = [], add = (t, cls, s) => { if (t != null) L.push({ t, cls, s }); };
    add(e.arrive[og.room], '', `${ZONES[og.room].n}の天井に煙がたまり始めた。`);
    if (st.alarm) add(e.alarmAt, 'good', `${e.alarmRoom === 'K' ? '台所' : e.alarmRoom === 'H' ? '階段の上' : '寝室'}の警報器が鳴って、火事に気づいた。`);
    else add(e.noticeAt, 'bad', '寝室に煙がたまって、やっと目がさめた（警報器なし）。');
    add(e.stairSmokeAt, '', '階段に煙が入り、2階へ上がり始めた。');
    add(e.weakAt, 'good', '部屋を閉めきっているので、酸素が足りなくなって火が弱まった（ドアを開けると急に燃え上がるので、開けない）。');
    add(e.flameCeilAt, 'bad', '炎が天井にとどいた。初期消火はここまで。消火はあきらめて、すぐにげる。');
    add(e.stairBlockedAt, 'bad', '2階のろうかの煙が、はう高さ（50cm）まで下がった。階段は使えない。');
    add(e.escapedAt, 'good', '階段から外へ出た。外から119番。中にはもどらない。');
    add(e.shelterAt, '', '階段は煙でいっぱい。寝室のドアを閉めて、ベランダで助けを待つ（119番）。');
    add(e.extAt, 'good', '大人が消火器で火を消した（炎が天井にとどく前）。');
    add(e.flashAt, 'bad', `フラッシュオーバー。${ZONES[og.room].n}全体が一気に燃え上がった（天井付近が600℃）。`);
    add(e.flash2At, 'bad', 'となりの部屋にも燃えうつって、そこでもフラッシュオーバーが起きた。');
    return L.sort((a, b) => a.t - b.t);
  }
  function updateText() {
    const S = sim.S, e = S.ev, og = S.og, r = res();
    const key = [Math.floor(S.t * 2), st.run, st.done, st.origin, st.door, st.window, st.alarm, st.fuel, st.speed, msg, S.ext].join('|');
    if (key === lastKey) return; lastKey = key;
    $('rT').textContent = fmtT(S.t); $('rTs').textContent = st.done ? `${T_END / 60}分でおわり` : phase();
    $('rQ').textContent = fmtKW(S.hrr); $('rQs').textContent = `育ち方「${TGN[S.cls]}」・火元の酸素 ${r.o2.toFixed(1)}%`;
    $('rN').textContent = e.noticeAt != null ? fmtT(e.noticeAt) : (S.t > 0 ? 'まだ気づいていない' : '―'); $('rNs').textContent = st.alarm ? '警報器あり' : '警報器なし（煙で目がさめるまで）';
    $('rF').textContent = e.flashAt != null ? fmtT(e.flashAt) : (S.ext ? '起きなかった（消火）' : st.done ? `${T_END / 60}分では起きなかった` : 'まだ'); $('rFs').textContent = e.flashAt != null ? '部屋全体が一気に燃えた' : '天井付近が600℃で発生（めやす）';
    for (const k of MET) {
      const Tc = S.z[k].T - 273, cl = sim.clear(k), d = sim.depth(k), fo = S.fires[k] && S.fires[k].fo != null;
      $('mt' + k).style.width = clamp(Tc / 1000 * 100, 2, 100) + '%'; $('mT' + k).textContent = Math.round(Tc) + '℃';
      $('mz' + k).style.width = clamp((1 - cl / HC) * 100, 0, 100) + '%'; $('mZ' + k).textContent = d < .01 ? '煙なし' : cl.toFixed(1) + 'm';
      const em = $('ms' + k); em.className = fo ? 'f' : cl <= CRAWL || Tc > 150 ? 'd' : d >= DET ? 'w' : ''; em.textContent = fo ? '全体が燃えている' : cl <= CRAWL ? '通れない' : Tc > 150 ? '熱くて危険' : d >= DET ? (cl < 1.5 ? '低い姿勢で' : '煙あり') : '煙なし';
    }
    const w = sim.extWindow();
    let note = msg || '';
    if (!note) {
      if (S.t <= 0) note = `出火場所は「${og.n}」（${ZONES[og.room].n}）。火の育ち方は「${TGN[S.cls]}」（1,055kWになるまで${TG[S.cls]}秒）です。条件をえらんで「▶ はじめる」をおしましょう。`;
      else if (S.ext) note = `消火できました。気づいたのが${fmtT(e.noticeAt)}、消したのが${fmtT(e.extAt)}。火が小さいうちに気づけたからです。「警報器あり」をはずすと、どうなるでしょう。`;
      else if (w && S.t >= w[0] && e.flameCeilAt == null) note = '🧯 いまなら、大人が消火器で消せます（炎が天井にとどく前）。子どもは大きな声で知らせて、にげます。';
      else if (st.done) note = (e.flashAt != null ? `フラッシュオーバーは${fmtT(e.flashAt)}でした。` : 'この条件では、10分の間にフラッシュオーバーは起きませんでした。') + (e.noticeAt == null ? '家の人は、10分たっても火事に気づいていません。「🔔 警報器あり」にして、くらべてみましょう。' : e.escapedAt != null ? `気づいたのは${fmtT(e.noticeAt)}。階段が使えるうちに外へ出られました。` : e.shelterAt != null ? `気づいたのは${fmtT(e.noticeAt)}で、もう階段は煙でいっぱいでした。「🔔 警報器あり」や「🚪 ドアを閉める」でくらべてみましょう。` : '') ;
      else note = e.noticeAt == null ? '家の人は、まだ火事に気づいていません。煙は、炎より先に広がっていきます。' : e.flashAt != null ? '部屋全体が燃えています。消防隊でなければ消せません。' : '火は、時間がたつほど急に大きくなります（時間が2倍で、強さは4倍）。';
    }
    $('kjNote').textContent = note;
    $('kjLog').innerHTML = logItems().map(l => `<li class="${l.cls}"><i>${fmtT(l.t)}</i><span>${l.s}</span></li>`).join('');
    $('kjPlay').textContent = st.run ? '⏸ 止める' : st.done || S.ext ? '▶ もう一度' : S.t > 0 ? '▶ つづける' : '▶ はじめる';
    const xb = $('kjExt'), can = st.run && !S.ext && w && S.t >= w[0] && e.flameCeilAt == null;
    xb.disabled = !can; xb.textContent = S.ext ? '🧯 消火できた' : e.flameCeilAt != null ? '🧯 もう消せない（炎が天井に）' : can ? '🧯 大人が消火器で消す（いま！）' : '🧯 大人が消火器で消す';
    document.querySelectorAll('#kjOrigin button').forEach(b => b.classList.toggle('on', b.dataset.o === st.origin));
    document.querySelectorAll('#kjFuel button').forEach(b => b.classList.toggle('on', +b.dataset.f === st.fuel));
    document.querySelectorAll('#kjSpd button').forEach(b => b.classList.toggle('on', +b.dataset.s === st.speed));
    $('kjEnd').innerHTML = '🚒 <b>煙は炎より先に来て、天井から下がり、階段を上がります。</b>火の強さは時間の2乗で大きくなるので、早く気づくことがいちばん大切です。<b>住宅用火災警報器で早く気づく → 大きな声で知らせる → 姿勢を低くしてにげる → 燃えている部屋のドアを閉める → 外に出たらもどらない → 安全な場所から119番</b>。今日、自分の家の警報器がどこについているか、家の人とたしかめてみましょう。';
  }
  function personStep() {
    const S = sim.S, e = S.ev;
    if (e.escapedAt != null) { pers.mode = 'out'; pers.u = 1; }
    else if (e.escStart != null) { pers.mode = 'esc'; pers.u = clamp((S.t - e.escStart) / ESC_T, 0, 1); }
    else if (e.shelterAt != null) pers.mode = 'shelter';
    else if (e.noticeAt != null) pers.mode = 'wake';
    else pers.mode = 'sleep';
  }

  // ---------- ② 燃焼の3要素 ----------
  const tc = $('kjTri');
  const tri = { k: 'none', t: 0, flame: 1, o2: 21, drops: [] };
  const TRI_TXT = {
    none: 'ろうそくが燃えています。「燃える物（ろう）」「酸素（空気）」「熱（炎の熱）」の3つがそろっているからです。1つ取りのぞいてみましょう。',
    fuel: '【燃える物を取る】しんをピンセットでつまむと、とけたろうがしんを上がれなくなり、火は消えます。ガスの元せんを閉める、燃える物を火から遠ざけるのも同じ考えです。',
    o2: '【酸素を取る】びんをかぶせると、中の酸素がへって（約21%→約17%）、火は消えます。なべにふたをする、消火器の粉やあわでおおうのも同じ考えです。火事の部屋のドアを閉めるのも、空気をへらします。',
    heat: '【熱を取る】水をかけると、熱がうばわれて温度が下がり、火は消えます。消防隊が水をかけるのは、このためです。ただし、油の火に水をかけてはいけません（炎が爆発的に広がる）。',
  };
  function triStep(dt) {
    tri.t += dt;
    if (tri.k === 'none') { tri.flame = Math.min(1, tri.flame + dt * 1.5); tri.o2 = Math.min(21, tri.o2 + dt * 4); }
    else if (tri.k === 'fuel') tri.flame = Math.max(0, tri.flame - dt / 1.6);
    else if (tri.k === 'o2') { if (tri.t > .8) { tri.o2 = Math.max(17, tri.o2 - dt * 1.0); tri.flame = clamp((tri.o2 - 17) / 3.2, 0, 1); } }
    else if (tri.k === 'heat') { if (tri.t > .5) tri.flame = Math.max(0, tri.flame - dt / .9); if (tri.t < 1.6 && !st.calm) for (let i = 0; i < 2; i++) tri.drops.push({ x: R(), a: 0 }); }
    for (const d of tri.drops) d.a += dt * 2.2; tri.drops = tri.drops.filter(d => d.a < 1);
  }
  function drawTri() {
    const [W, H, c] = fit(tc), small = W < 520, cw = small ? W : W * .46, ch = small ? H * .52 : H;
    c.fillStyle = '#f8fafc'; c.fillRect(0, 0, W, H);
    // ろうそく
    const cx = cw / 2, by = ch * .86, u = Math.min(cw, ch) / 10;
    c.fillStyle = '#cbd5e1'; c.beginPath(); c.ellipse(cx, by, u * 2.6, u * .35, 0, 0, 6.3); c.fill();
    c.fillStyle = '#fef3c7'; rr(c, cx - u * .55, by - u * 3.6, u * 1.1, u * 3.6, 4); c.fill(); c.strokeStyle = '#eab308'; c.lineWidth = 1; c.stroke();
    c.strokeStyle = '#1f2937'; c.lineWidth = 2; c.beginPath(); c.moveTo(cx, by - u * 3.6); c.lineTo(cx, by - u * 4.1); c.stroke();
    const fl = tri.flame, fy = by - u * 4.1, fhh = u * 2.1 * fl * (st.calm ? 1 : 1 + .05 * Math.sin(TT * 9)), fw = u * .62 * Math.sqrt(fl);
    if (fl > .02) {
      const g = c.createRadialGradient(cx, fy - fhh * .4, 1, cx, fy - fhh * .4, u * 3.2 * fl); g.addColorStop(0, 'rgba(253,224,71,.35)'); g.addColorStop(1, 'rgba(253,224,71,0)'); c.fillStyle = g; c.fillRect(0, 0, cw, ch);
      const sway = st.calm ? 0 : Math.sin(TT * 3.1) * u * .08;
      c.fillStyle = '#f97316'; c.beginPath(); c.moveTo(cx - fw, fy - fhh * .15); c.quadraticCurveTo(cx - fw * 1.1, fy - fhh * .6, cx + sway, fy - fhh); c.quadraticCurveTo(cx + fw * 1.1, fy - fhh * .6, cx + fw, fy - fhh * .15); c.quadraticCurveTo(cx, fy + fhh * .12, cx - fw, fy - fhh * .15); c.fill();
      c.fillStyle = '#fde047'; c.beginPath(); c.ellipse(cx, fy - fhh * .32, fw * .55, fhh * .34, 0, 0, 6.3); c.fill();
    } else if (tri.k !== 'none') { c.strokeStyle = 'rgba(100,116,139,.6)'; c.lineWidth = 2; c.beginPath(); for (let i = 0; i < 16; i++) { const yy = fy - i * u * .16, xx = cx + Math.sin(i * .7 + (st.calm ? 0 : TT * 2)) * u * .14; i ? c.lineTo(xx, yy) : c.moveTo(xx, yy); } c.stroke(); }
    if (tri.k === 'fuel') { const k = sm(tri.t / .6); c.strokeStyle = '#475569'; c.lineWidth = 3; c.beginPath(); c.moveTo(cx + u * 3.2, fy - u * 1.4); c.lineTo(cx + lerp(u * 1.2, u * .12, k), fy + u * .22); c.moveTo(cx + u * 3.2, fy - u * .5); c.lineTo(cx + lerp(u * 1.2, u * .12, k), fy + u * .34); c.stroke(); }
    if (tri.k === 'o2') {
      const k = sm(tri.t / .8), jy = lerp(-u * 3, 0, k); c.strokeStyle = 'rgba(14,116,144,.85)'; c.lineWidth = 2.5; c.fillStyle = 'rgba(186,230,253,.28)';
      c.beginPath(); c.moveTo(cx - u * 2.1, by + jy); c.lineTo(cx - u * 2.1, by - u * 6.6 + jy); c.quadraticCurveTo(cx, by - u * 7.6 + jy, cx + u * 2.1, by - u * 6.6 + jy); c.lineTo(cx + u * 2.1, by + jy); c.fill(); c.stroke();
      pill(c, W, H, `びんの中の酸素 約${tri.o2.toFixed(1)}%`, cx, by - u * 8.2, 'c', '#fff', small ? 11 : 12.5, 'rgba(14,116,144,.92)');
    }
    if (tri.k === 'heat') { c.fillStyle = '#38bdf8'; for (const d of tri.drops) { c.beginPath(); c.arc(cx + lerp(u * 3.4, (d.x - .5) * u, d.a), lerp(fy - u * 2.6, fy - u * .2, d.a * d.a), 2.4, 0, 6.3); c.fill(); } c.fillStyle = '#0ea5e9'; rr(c, cx + u * 3.2, fy - u * 3.4, u * 1.0, u * 1.6, 4); c.fill(); c.fillRect(cx + u * 2.8, fy - u * 3.1, u * .5, u * .3); }
    // 三角形
    const ox = small ? 0 : cw, oy = small ? ch : 0, tw = W - ox, th = H - oy, mx = ox + tw / 2, r = Math.min(tw * .4, th * .42), my = oy + th * .56;
    const A = [mx, my - r], B = [mx - r * .95, my + r * .62], C = [mx + r * .95, my + r * .62];
    const sides = [['fuel', A, B, '燃える物', '#b45309'], ['o2', A, C, '酸素', '#0e7490'], ['heat', B, C, '熱', '#dc2626']];
    for (const [k, p, q, name, col] of sides) {
      const off = tri.k === k, kk = off ? sm(tri.t / .8) : 0, nx = (p[1] - q[1]), ny = (q[0] - p[0]), nl = Math.hypot(nx, ny), sg = ((p[0] + q[0]) / 2 - mx) * nx + ((p[1] + q[1]) / 2 - my) * ny > 0 ? 1 : -1;
      const dx = nx / nl * sg * kk * r * .22, dy = ny / nl * sg * kk * r * .22;
      c.strokeStyle = col; c.globalAlpha = off ? lerp(1, .3, kk) : 1; c.lineWidth = small ? 9 : 12; c.lineCap = 'round'; if (off) c.setLineDash([10, 10]);
      c.beginPath(); c.moveTo(p[0] + dx, p[1] + dy); c.lineTo(q[0] + dx, q[1] + dy); c.stroke(); c.setLineDash([]);
      const lx = (p[0] + q[0]) / 2 + nx / nl * sg * (small ? 20 : 26) + dx, ly = (p[1] + q[1]) / 2 + ny / nl * sg * (small ? 14 : 20) + dy;
      c.globalAlpha = 1; pill(c, W, H, (off ? '✕ ' : '') + name, lx, ly, 'c', '#fff', small ? 12 : 14, col);
    }
    c.font = `${Math.round(r * .5)}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.globalAlpha = clamp(tri.flame, .12, 1); c.fillText('🔥', mx, my + r * .12); c.globalAlpha = 1;
    pill(c, W, H, tri.flame > .05 ? '3つそろうと、燃え続ける' : '1つ欠けると、火は消える', mx, oy + (small ? 14 : 20), 'c', '#0f172a', small ? 11.5 : 13, 'rgba(226,232,240,.95)');
  }

  // ---------- ③ にげる ----------
  const ec = $('kjEsc');
  const FACE = [1.3, 0.9, 0.4], SPD = [1.0, 0.6, 0.3], PNAME = ['立って歩く', '中ごしで進む', 'はって進む'], ROUTE_LEN = 11, SMOKE_SLOW = 0.3;
  const es = { z: 1.1, cs: 0.5, p: 0, r: 'stairs', run: false, x: 0, t: 0, out: null };
  function escCalc() {
    const face = FACE[es.p], inSmoke = face > es.z, vis = inSmoke ? 2 / es.cs : null, v = SPD[es.p] * (inSmoke ? SMOKE_SLOW : 1), blocked = es.z < FACE[2];
    return { face, inSmoke, visibility: vis, speed: v, blocked, time: ROUTE_LEN / v };
  }
  function escVerdict() {
    const k = escCalc();
    if (es.r === 'back') return { ok: false, s: '✕ もどりません。福岡市消防局は「外に出たら、絶対に中に戻らない！」とよびかけています。令和7年の住宅火災では、中にもどって（出火後再進入）亡くなった人が21人いました（消防庁）。大事な物より、命が大事です。' };
    if (es.r === 'veranda') return { ok: true, s: k.blocked ? '○ 正しい判断です。煙の下が40cmより低く、はっても煙を吸ってしまいます。部屋のドアを閉めて煙を入れないようにし、窓やベランダなど外の空気が吸える所で、大きな声と119番で助けをよびます（東京消防庁）。' : '△ 安全な方法ですが、いまは煙の下に通れる高さがあります。階段が使えるうちは、低い姿勢で階段から外へ出るのが基本です。階段が煙でいっぱいのときは、この方法をえらびます。' };
    if (k.blocked) return { ok: false, s: '✕ 煙の下が40cmより低く、はっても顔が煙の中に入ります。この階段は使えません。ドアを閉めて、窓・ベランダで助けを待つ方法をえらびましょう。' };
    if (k.inSmoke) return { ok: false, s: `✕ 「${PNAME[es.p]}」だと、顔（床から${k.face}m）が煙の中に入ります。見える距離は約${k.visibility < 10 ? k.visibility.toFixed(1) : Math.round(k.visibility)}m。煙を吸うと、動けなくなるおそれがあります。もっと姿勢を低くしましょう。` };
    return { ok: true, s: `○ 「${PNAME[es.p]}」なら、顔（床から${k.face}m）は煙の下です。${ROUTE_LEN}mの道のりを約${Math.round(k.time)}秒で外へ出られます（進む速さ 毎秒${k.speed}m・設定）。口と鼻をハンカチや服でおおって進み、外に出たら119番。` + (es.p === 0 && es.z < 1.8 ? ' ただし、煙はすぐ下がってきます。低い姿勢のほうが安全です。' : '') };
  }
  function drawEsc() {
    const [W, H, c] = fit(ec), small = W < 520, s = Math.min((W - 16) / 12.6, (H - 40) / 3.0), ox = (W - 12.6 * s) / 2 + .8 * s, gy = H - 22;
    const X = x => ox + x * s, Y = y => gy - y * s, k = escCalc();
    c.fillStyle = '#f1f5f9'; c.fillRect(0, 0, W, H);
    c.fillStyle = '#e7e5e4'; c.fillRect(X(-.6), Y(2.4), 12.2 * s, 2.4 * s); c.fillStyle = '#a8a29e'; c.fillRect(X(-.6), Y(0), 12.2 * s, 5); c.fillRect(X(-.6), Y(2.4) - 5, 12.2 * s, 5);
    c.fillStyle = '#b45309'; c.fillRect(X(-.45), Y(2.0), .12 * s, 2.0 * s);                                         // 部屋のドア
    c.fillStyle = '#78716c'; for (let i = 0; i < 5; i++) c.fillRect(X(4 + i * .8), Y(.9 - i * .18), .8 * s, (.9 - i * .18) * s);      // 階段（下り）のしるし
    c.fillStyle = '#16a34a'; rr(c, X(10.75), Y(2.0), .7 * s, 2.0 * s, 3); c.fill(); c.fillStyle = '#dcfce7'; c.font = `800 ${small ? 10 : 12}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('出口', X(11.1), Y(1.2));
    c.fillStyle = '#475569'; c.font = `700 ${small ? 9.5 : 11}px ${FONT}`; c.textBaseline = 'top'; c.fillText('2階のろうか', X(1.8), gy + 6); c.fillText('階段', X(6), gy + 6); c.fillText('げんかん', X(9.4), gy + 6);
    for (let i = 0; i < 3; i++) { c.strokeStyle = 'rgba(100,116,139,.5)'; c.setLineDash([4, 4]); c.lineWidth = 1; c.beginPath(); c.moveTo(X(-.6), Y(FACE[i])); c.lineTo(X(-.2), Y(FACE[i])); c.stroke(); c.setLineDash([]); }
    // 人
    const px = es.r === 'veranda' && es.run ? Math.max(-.3, -es.x) : es.x;
    person(c, X(px), Y(0), s * (es.p === 0 ? 1.18 : 1.05), es.p === 0 ? 0 : 1, k.inSmoke ? '#b91c1c' : '#0f766e');
    c.fillStyle = k.inSmoke ? '#b91c1c' : '#0f766e'; c.beginPath(); c.arc(X(px + (es.p ? .35 : 0)), Y(k.face), 3.5, 0, 6.3); c.fill();
    // 煙の層
    const dk = es.cs >= 2 ? .9 : es.cs >= .5 ? .74 : .45, yb = Y(es.z);
    const g = c.createLinearGradient(0, Y(2.4), 0, yb + 5); g.addColorStop(0, `rgba(30,28,30,${dk})`); g.addColorStop(.8, `rgba(60,58,64,${dk * .92})`); g.addColorStop(1, `rgba(70,68,76,${dk * .2})`);
    c.fillStyle = g; c.beginPath(); c.moveTo(X(-.6), Y(2.4)); c.lineTo(X(11.6), Y(2.4)); c.lineTo(X(11.6), yb); for (let i = 24; i >= 0; i--) { const xx = -.6 + 12.2 * i / 24; c.lineTo(X(xx), yb + (st.calm ? 0 : Math.sin(TT * 1.2 + xx * 1.7) * .04 * s)); } c.closePath(); c.fill();
    if (k.inSmoke) {      // 見える距離より先は、かすんで見えない
      const x1 = X(px + k.visibility); if (x1 < X(11.6)) { const fg = c.createLinearGradient(x1 - .6 * s, 0, x1 + .4 * s, 0); fg.addColorStop(0, 'rgba(60,58,64,0)'); fg.addColorStop(1, 'rgba(60,58,64,.93)'); c.fillStyle = fg; c.fillRect(x1 - .6 * s, Y(2.4), X(11.6) - x1 + .6 * s, 2.4 * s); }
      c.strokeStyle = '#fde047'; c.lineWidth = 2; c.beginPath(); c.moveTo(X(px), Y(k.face)); c.lineTo(Math.min(x1, X(11.5)), Y(k.face)); c.stroke();
      pill(c, W, H, `見える距離 約${k.visibility < 10 ? k.visibility.toFixed(1) : Math.round(k.visibility)}m`, Math.min((X(px) + Math.min(x1, X(11.5))) / 2, W - 60), Y(k.face) - 12, 'c', '#422006', small ? 10 : 11.5, 'rgba(253,224,71,.95)');
    }
    pill(c, W, H, `煙の下 ${es.z.toFixed(2)}m`, X(11.5), yb + 10, 'r', '#fff', small ? 10 : 11.5, 'rgba(51,65,85,.9)');
    pill(c, W, H, `${PNAME[es.p]}：顔の高さ ${k.face}m → ${k.inSmoke ? '煙の中' : '煙の下'}`, 6, 13, 'l', '#fff', small ? 10.5 : 12, k.inSmoke ? 'rgba(185,28,28,.94)' : 'rgba(15,118,110,.94)');
    if (es.run || es.t > 0) pill(c, W, H, `⏱ ${es.t.toFixed(0)}秒`, W - 6, 13, 'r', '#0f172a', small ? 10.5 : 12, '#fde68a');
  }
  function escStep(dt) {
    if (!es.run) return;
    const k = escCalc(), v = es.r === 'stairs' ? k.speed : .8, goal = es.r === 'stairs' ? (k.blocked || k.inSmoke ? Math.min(ROUTE_LEN, k.inSmoke ? 2.5 : 0) : ROUTE_LEN) : .3;
    const sp = st.calm ? 1 : 3;                 // 絵は3倍速
    es.x = Math.min(goal, es.x + v * dt * sp); es.t += dt * sp;
    if (es.x >= goal - 1e-6) { es.run = false; if (es.r === 'stairs' && goal === ROUTE_LEN) es.t = k.time; $('kjEscOut').textContent = escVerdict().s; }
  }
  function escUI() {
    $('kjEzV').textContent = es.z.toFixed(2) + 'm';
    document.querySelectorAll('#kjEc button').forEach(b => b.classList.toggle('on', +b.dataset.c === es.cs));
    document.querySelectorAll('#kjEp button').forEach(b => b.classList.toggle('on', +b.dataset.p === es.p));
    document.querySelectorAll('#kjEr button').forEach(b => b.classList.toggle('on', b.dataset.r === es.r));
    const k = escCalc();
    $('kjEscOut').textContent = `いまの設定：${PNAME[es.p]}（顔の高さ ${k.face}m）は、${k.inSmoke ? `煙の中。見える距離は約${k.visibility < 10 ? k.visibility.toFixed(1) : Math.round(k.visibility)}m。` : '煙の下。'}「▶ この方法でにげてみる」をおして、たしかめましょう。`;
  }
  function escReset() { es.run = false; es.x = 0; es.t = 0; escUI(); }
  function escGo() { es.x = 0; es.t = 0; if (es.r === 'back') { es.run = false; $('kjEscOut').textContent = escVerdict().s; return; } es.run = true; $('kjEscOut').textContent = 'にげています…'; }

  // ---------- 動き ----------
  const VIS = { kjHouse: true, kjTri: true, kjEsc: true };
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es2 => es2.forEach(x => VIS[x.target.id] = x.isIntersecting), { rootMargin: '80px' }); Object.keys(VIS).forEach(id => io.observe($(id))); }
  function drawAll(force) { personStep(); if (force || VIS.kjHouse) drawHouse(); if (force || VIS.kjTri) drawTri(); if (force || VIS.kjEsc) drawEsc(); updateText(); }
  let tPrev = performance.now();
  function loop(now) {
    const dt = Math.min(.05, (now - tPrev) / 1000); tPrev = now; TT += dt;
    if (st.run) { advance(dt * st.speed); if (sim.S.ext && sim.S.hrr < 1) { st.run = false; st.done = true; } }
    if (extFx > 0) extFx = Math.max(0, extFx - dt);
    if (VIS.kjHouse) { emit(dt); moveP(dt); } else if (P.length) P = [];
    triStep(dt); escStep(dt);
    drawAll(false); requestAnimationFrame(loop);
  }

  // ---------- 操作 ----------
  function play() { if (st.done || sim.S.ext) reset(); st.run = true; msg = ''; lastKey = ''; }
  function ext() {
    const r = sim.tryExt();
    msg = r === 'ok' ? '' : r === 'unnoticed' ? 'まだ火事に気づいていないので、消火できません。' : r === 'coming' ? '大人が消火器を取りに行っています（気づいてから20秒・設定）。' : r === 'toolate' ? '炎が天井にとどきました。消火はあきらめて、すぐにげます。' : '';
    if (r === 'ok') extFx = 3; lastKey = ''; return r;
  }
  $('kjPlay').addEventListener('click', () => { if (st.run) { st.run = false; lastKey = ''; } else play(); });
  $('kjReset').addEventListener('click', reset);
  $('kjExt').addEventListener('click', ext);
  $('kjOrigin').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.origin = b.dataset.o; reset(); } });
  $('kjFuel').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.fuel = +b.dataset.f; reset(); } });
  $('kjSpd').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.speed = +b.dataset.s; lastKey = ''; } });
  $('kjDoor').addEventListener('change', e => { st.door = e.target.checked; reset(); });
  $('kjWin').addEventListener('change', e => { st.window = e.target.checked; reset(); });
  $('kjAlarm').addEventListener('change', e => { st.alarm = e.target.checked; reset(); });
  $('kjCalm').addEventListener('change', e => { st.calm = e.target.checked; });
  if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { if (e.matches) { st.calm = true; $('kjCalm').checked = true; } });
  $('kjTriB').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; tri.k = b.dataset.k; tri.t = 0; tri.drops = []; if (tri.k !== 'none' && tri.flame < .5) { tri.flame = 1; tri.o2 = 21; } $('kjTriNote').textContent = TRI_TXT[tri.k]; document.querySelectorAll('#kjTriB button').forEach(x => x.classList.toggle('on', x === b)); });
  $('kjEz').addEventListener('input', e => { es.z = +e.target.value / 100; escReset(); });
  $('kjEc').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { es.cs = +b.dataset.c; escReset(); } });
  $('kjEp').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { es.p = +b.dataset.p; escReset(); } });
  $('kjEr').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { es.r = b.dataset.r; escReset(); } });
  $('kjEgo').addEventListener('click', escGo);

  // ---------- シェア ----------
  function shareText() {
    const S = sim.S, e = S.ev, og = S.og;
    if (S.t <= 0) return '🏠🔥 家の中で、火と煙はどう広がる？ 煙は炎より先に来て、階段を上がる。ドアを閉めると？ 警報器があると？ 家の火事シミュレーターでたしかめよう。';
    const cond = `${og.n}から出火・ドア${st.door ? '閉' : '開'}・警報器${st.alarm ? 'あり' : 'なし'}`;
    if (S.ext) return `🏠🧯 ${cond}でためしたら、${fmtT(e.noticeAt)}で気づいて、${fmtT(e.extAt)}で大人が消火できた。早く気づくのが大事。`;
    return `🏠🔥 ${cond}でためしたら、気づいたのは${e.noticeAt != null ? fmtT(e.noticeAt) : '10分たっても気づかず'}、フラッシュオーバーは${e.flashAt != null ? fmtT(e.flashAt) : '起きなかった'}。ドアや警報器でどう変わる？`;
  }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- はじめる ----------
  $('kjCalm').checked = st.calm; $('kjTriNote').textContent = TRI_TXT.none; document.querySelector('#kjTriB button[data-k="none"]').classList.add('on');
  escUI(); drawAll(true);
  requestAnimationFrame(loop);
  const bool = (v, t) => v === true || v === t || v === 1;
  window.__t = {
    res, escCalc, escVerdict,
    set(o) {
      o = o || {};
      if (o.origin != null && ORIGINS[o.origin]) st.origin = o.origin;
      if (o.door != null) { st.door = bool(o.door, 'closed'); $('kjDoor').checked = st.door; }
      if (o.window != null) { st.window = bool(o.window, 'open'); $('kjWin').checked = st.window; }
      if (o.alarm != null) { st.alarm = !!o.alarm; $('kjAlarm').checked = st.alarm; }
      if (o.fuel != null) st.fuel = typeof o.fuel === 'string' ? Math.max(0, ['low', 'mid', 'high'].indexOf(o.fuel)) : clamp(o.fuel | 0, 0, 2);
      if (o.speed != null) st.speed = +o.speed;
      if (o.calm != null) { st.calm = !!o.calm; $('kjCalm').checked = st.calm; }
      if (o.tri != null) { tri.k = o.tri; tri.t = 0; $('kjTriNote').textContent = TRI_TXT[tri.k]; }
      if (o.esc) { Object.assign(es, o.esc); $('kjEz').value = Math.round(es.z * 100); escReset(); }
      reset(); drawAll(true);
    },
    run(sec, extAt) { reset(); const end = sec == null ? T_END : +sec; if (extAt != null) { advance(+extAt); ext(); } advance(Math.max(0, end - sim.S.t)); lastKey = ''; drawAll(true); return res(); },
    step(sec) { advance(+sec || 1); lastKey = ''; drawAll(true); return res(); },
    ext() { const r = ext(); drawAll(true); return r; },
    play() { play(); }, triRun(k, sec) { tri.k = k; tri.t = 0; tri.flame = 1; tri.o2 = 21; for (let i = 0; i < (sec || 8) * 20; i++) triStep(.05); drawAll(true); return { removed: k, flame: +tri.flame.toFixed(2), o2: +tri.o2.toFixed(1) }; },
    get s() { return { origin: st.origin, door: st.door ? 'closed' : 'open', window: st.window ? 'open' : 'closed', alarm: st.alarm, fuel: st.fuel, speed: st.speed, calm: st.calm, run: st.run, done: st.done, t: sim.S.t, particles: P.length, person: pers.mode, share: shareText(), note: $('kjNote').textContent, log: logItems(), res: res(), esc: Object.assign({}, es, escCalc()) }; },
  };
})();
"""

MODEL = r"""
  // ---------- 火と煙のモデル（部屋ごとに「上の熱い煙の層」と「下の空気」に分けるゾーンモデル） ----------
  const G = 9.8, TA = 293, RHO = 1.2, CP = 1.05;
  const HC = 2.4, HD = 2.0, WD = 0.8, F2 = 2.6, HT = 5.0;            // 天井高・ドアの高さ・ドアのはば・2階の床の高さ・階段室の高さ（m・設定）
  const WINW = 1.65, WINH = 1.1, WINTOP = 1.9;                        // 窓（設定）
  const LEAK = 0.02;                                                  // しめたドアのすきま＝開いたドアの2%（設定）
  const VENT_D = WD * HD * Math.sqrt(HD), VENT_W = WINW * WINH * Math.sqrt(WINH), VENT_MIN = 0.25 * VENT_D;
  const TG = [600, 300, 150, 75], TGN = ['ゆっくり', 'ふつう', '速い', 'とても速い'];   // 1,055kWになるまでの秒数（NFPA 92B・Klote 1997）
  const KRC = 0.18, HK_MIN = 0.0107;                                  // 石こうボードの kρc と、熱がしみ通ったあとの値（NBSIR 83-2712）
  const T_FO = 600;                                                   // フラッシュオーバーのめやす：上の層が600℃（NIST）
  const HRRPUA = 500, O2_HI = 16, O2_LO = 12;                         // 設定
  const DET = 0.10, WAKE_Z = 0.8, CRAWL = 0.5, EXT_GO = 20, ESC_WAIT = 5, ESC_T = 25, SPREAD_T = 30, T_END = 600;   // 設定
  const ORIGINS = {
    konro: { n: 'こんろ', room: 'K', base: 0.9, shift: 1, t0: 0, x: 0.9 },
    stove: { n: 'ストーブ', room: 'L', base: 0.35, shift: 0, t0: 0, x: 6.03 },
    outlet: { n: 'コンセント', room: 'L', base: 0.25, shift: 0, t0: 40, x: 7.9 },
    tabako: { n: 'たばこ', room: 'L', base: 0.45, shift: 0, t0: 150, x: 5.3 },
  };
  const ZONES = { K: { n: '台所', A: 9.72, P: 12.6, f: 0, H: HC }, L: { n: '居間', A: 12.96, P: 15.0, f: 0, H: HC }, H: { n: '階段・2階ろうか', A: 4.84, P: 8.8, f: 0, H: HT }, B: { n: '寝室', A: 12.96, P: 15.0, f: F2, H: HC } };
  const DOORS = [{ a: 'K', b: 'L', top: HD }, { a: 'L', b: 'H', top: HD }, { a: 'B', b: 'H', top: F2 + HD }];
  const o2f = y => Math.max(0, Math.min(1, (y - O2_LO) / (O2_HI - O2_LO)));

  function makeFire(cfg0) {
    const cfg = { origin: cfg0.origin, door: !!cfg0.door, window: !!cfg0.window, alarm: !!cfg0.alarm, fuel: cfg0.fuel | 0 };
    const og = ORIGINS[cfg.origin] || ORIGINS.stove;
    const S = { t: 0, cfg, og, z: {}, fires: {}, ev: { arrive: {}, alarmAt: null, alarmRoom: null, noticeAt: null, flameCeilAt: null, flashAt: null, flash2At: null, stairSmokeAt: null, stairBlockedAt: null, extAt: null, escStart: null, escapedAt: null, shelterAt: null, weakAt: null }, ext: false, hrr: 0, peak: 0 };
    for (const k in ZONES) S.z[k] = { M: 0, T: TA, o2: 20.9, burn: 0 };
    for (const d of DOORS) { d.m = 0; d.src = d.a; }
    const cls = Math.max(0, Math.min(3, cfg.fuel + og.shift));
    S.cls = cls;
    S.fires[og.room] = { t0: og.t0, tg: TG[cls], base: og.base, Q: 0, Qd: 0, flame: 0, fo: null, f: 1 };
    const zAbs = k => { const Z = ZONES[k], s = S.z[k]; return Z.f + Z.H - (s.M * s.T / 353) / Z.A; };
    const depth = k => (S.z[k].M * S.z[k].T / 353) / ZONES[k].A;
    const clear = k => k === 'H' ? Math.max(0, Math.min(HC, zAbs('H') - F2)) : Math.max(0, ZONES[k].H - depth(k));
    const doorOpen = d => !cfg.door;
    function vents(k) {      // 部屋 k の開口の A√H の合計（開いている分）
      let v = 0;
      for (const d of DOORS) if (d.a === k || d.b === k) v += VENT_D * (doorOpen(d) ? 1 : LEAK);
      if (cfg.window && k === og.room) v += VENT_W;
      return v;
    }
    function step(dt) {
      const t = S.t; let total = 0;
      // 1) 火（部屋ごと）
      for (const k in S.fires) {
        const F = S.fires[k], Z = ZONES[k], s = S.z[k], tf = t - F.t0;
        let Qd;
        if (S.ext) { Qd = F.Q * Math.exp(-dt / 1.5); if (Qd < 0.5) Qd = 0; }
        else if (tf < 0) Qd = 3;                                        // くすぶり（設定：3kW）
        else { Qd = Math.max(3, 1055 * (tf / F.tg) * (tf / F.tg)); if (F.fo != null) Qd += (t - F.fo) / 15 * 4000; }
        const v = vents(k), Qs = 1500 * v, Mroom = RHO * Z.A * Z.H;
        let Q;
        if (S.ext) Q = Qd;
        else if (Qd > Qs) { const E = (Qd - Qs) * o2f(s.o2); Q = Qs + E; s.o2 = Math.max(0, s.o2 - 20.9 * E / 3000 / Mroom * dt); }
        else { Q = Qd; s.o2 = Math.min(20.9, s.o2 + (20.9 - s.o2) * ((Qs - Qd) / 3000) / Mroom * dt); }
        F.Qd = Qd; F.Q = Q; F.f = Qd > 0 ? Q / Qd : 1; total += Q;
        if (!S.ext && F.fo == null && tf > 0 && F.f < 0.5 && S.ev.weakAt == null && k === og.room) S.ev.weakAt = t;
        // 炎の高さ（Heskestad の式）
        const D = Math.sqrt(4 * Q / (Math.PI * HRRPUA));
        F.flame = Q > 5 ? Math.max(0.08, 0.235 * Math.pow(Q, 0.4) - 1.02 * D) : (Q > 0.5 ? 0.05 : 0);
        if (k === og.room && !S.ext && S.ev.flameCeilAt == null && F.base + F.flame >= HC) S.ev.flameCeilAt = t;
        // 上の層の温度（McCaffrey・Quintiere・Harkleroad の式）
        const hk = Math.max(Math.sqrt(KRC / Math.max(tf, 10)), HK_MIN), AT = 2 * Z.A + Z.P * Z.H;
        const dT = Math.min(980, 6.85 * Math.cbrt(Q * Q / (Math.max(v, VENT_MIN) * hk * AT)));
        s.T += (TA + dT - s.T) * Math.min(1, dt / 8);
        // 煙のわき出し（プルームがまきこむ空気：NFPA 92B の式）
        const zc = Math.max(0.1, zAbs(k) - Z.f - F.base), Qc = 0.7 * Q;
        if (Q > 0.5) s.M += (0.071 * Math.cbrt(Qc) * Math.pow(zc, 5 / 3) + 0.0018 * Qc) * dt;
        if (F.fo == null && !S.ext && s.T - 273 >= T_FO) { F.fo = t; if (k === og.room) S.ev.flashAt = t; else if (S.ev.flash2At == null) S.ev.flash2At = t; }
        s.burn = Math.max(s.burn, F.fo != null ? 1 : Math.min(0.95, Q / 1500));
      }
      S.hrr = total; S.peak = Math.max(S.peak, total);
      // 2) フラッシュオーバーした部屋から、開いたドアごしにとなりへ燃えうつる
      for (const d of DOORS) {
        if (!doorOpen(d)) continue;
        for (const [a, b] of [[d.a, d.b], [d.b, d.a]]) {
          const F = S.fires[a];
          if (F && F.fo != null && !S.fires[b] && b !== 'H' && t - F.fo >= SPREAD_T && !S.ext) S.fires[b] = { t0: t, tg: TG[3], base: 0.3, Q: 0, Qd: 0, flame: 0, fo: null, f: 1 };
        }
      }
      // 3) ドアの上の方から、となりへ流れる煙
      for (const d of DOORS) {
        d.m = 0;
        const da = Math.max(0, d.top - zAbs(d.a)), db = Math.max(0, d.top - zAbs(d.b));
        if (da === db) continue;
        const src = da > db ? d.a : d.b, dst = da > db ? d.b : d.a, dd = Math.abs(da - db), s = S.z[src], r = S.z[dst];
        if (s.T <= TA + 0.5) continue;
        let m = (2 / 3) * 0.7 * WD * (353 / s.T) * Math.sqrt(2 * G * (s.T - TA) / TA) * Math.pow(dd, 1.5) * (doorOpen(d) ? 1 : LEAK) * dt;
        m = Math.min(m, s.M * 0.5, (353 / s.T) * ZONES[src].A * dd * 0.5);
        if (m <= 0) continue;
        s.M -= m; d.m = m / dt; d.src = src;
        if (!S.fires[dst]) r.T = (r.M * r.T + m * s.T) / (r.M + m);
        r.M += m;
      }
      // 4) 開いた窓から外へ出る煙
      if (cfg.window) {
        const k = og.room, s = S.z[k], dd = Math.max(0, WINTOP - (zAbs(k) - ZONES[k].f));
        if (dd > 0 && s.T > TA + 0.5) s.M -= Math.min(s.M * 0.5, (2 / 3) * 0.7 * WINW * (353 / s.T) * Math.sqrt(2 * G * (s.T - TA) / TA) * Math.pow(dd, 1.5) * dt);
      }
      // 5) 火のない部屋の煙は、かべや天井にひやされる。部屋の高さより厚くはならない
      for (const k in ZONES) {
        const Z = ZONES[k], s = S.z[k];
        if (!S.fires[k] && s.M > 0) s.T -= (s.T - TA) * Math.min(0.5, 0.012 * (Z.A + Z.P * depth(k)) / (CP * Math.max(s.M, 0.3)) * dt);
        if (S.ext && S.fires[k]) s.T -= (s.T - TA) * Math.min(0.5, dt / 60);
        const Mmax = (353 / s.T) * Z.A * (Z.H - 0.02); if (s.M > Mmax) s.M = Mmax;
        if (S.ev.arrive[k] == null && depth(k) >= DET) S.ev.arrive[k] = t;
      }
      // 6) できごと
      const ev = S.ev;
      if (ev.stairSmokeAt == null && depth('H') >= DET) ev.stairSmokeAt = t;
      if (ev.stairBlockedAt == null && zAbs('H') <= F2 + CRAWL) ev.stairBlockedAt = t;
      if (cfg.alarm && ev.alarmAt == null) for (const k of ['K', 'H', 'B']) if (depth(k) >= DET) { ev.alarmAt = t; ev.alarmRoom = k; break; }
      if (ev.noticeAt == null) { if (cfg.alarm ? ev.alarmAt != null : clear('B') <= WAKE_Z) ev.noticeAt = t; }
      if (ev.noticeAt != null && ev.escStart == null && ev.shelterAt == null && t >= ev.noticeAt + ESC_WAIT) { if (clear('H') > CRAWL) ev.escStart = t; else ev.shelterAt = t; }
      if (ev.escStart != null && ev.escapedAt == null && t >= ev.escStart + ESC_T) ev.escapedAt = t;
      S.t = t + dt;
    }
    function extWindow() { const ev = S.ev; if (ev.noticeAt == null) return null; const a = ev.noticeAt + EXT_GO, b = ev.extAt != null ? ev.extAt : ev.flameCeilAt; if (b != null && a >= b) return null; return [a, b]; }
    function tryExt() {
      const ev = S.ev;
      if (S.ext) return 'done';
      if (ev.noticeAt == null) return 'unnoticed';
      if (S.t < ev.noticeAt + EXT_GO) return 'coming';
      if (ev.flameCeilAt != null) return 'toolate';
      S.ext = true; ev.extAt = S.t; return 'ok';
    }
    return { S, step, zAbs, depth, clear, vents, extWindow, tryExt, cls };
  }
"""
JS = JS.replace("__MODEL__", MODEL)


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
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL
                  if os.path.isfile(os.path.join(ROOT, "sims", s, "index.html")))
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
    <p class="kj-note" style="font-weight:400">{esc(NOTE)}</p>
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
    assert sum(v for _n, v in KEIKA) == HOME_DEAD
    out = os.path.join(ROOT, "sims", SLUG, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    io.open(out, "w", encoding="utf-8", newline="\n").write(build())
    print("wrote", out)
    print("  t²の成長率: " + " / ".join(f"{n}={alpha(tg):.4g}kW/s²" for tg, n in TG))
    print(f"  空気で決まる上限: ドア {1500 * VENT_D:,.0f}kW / 窓 {1500 * VENT_W:,.0f}kW   逃げおくれ {ESCAPE_PCT:.1f}%  65歳以上 {OLD_PCT:.1f}%")
    print("  関連シミュ（実在のみ）: " + " ".join(s for s, _e, _t in REL if os.path.isfile(os.path.join(ROOT, "sims", s, "index.html"))))
