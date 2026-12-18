# -*- coding: utf-8 -*-
"""たまごどろぼうゲーム（2026-12-18・リクエスト「卵を盗む」）
   sims/tamago-dorobou/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_tamago_dorobou.py
   ① はこぶ：小さな恐竜になって、親が向こうを向いているすきに卵を1つずつ運ぶ（「だるまさんがころんだ」の形・全5ステージ）。
   ② まもる：親鳥になって、左右から来る動物を見て追いはらい、巣の卵を守る。
   ③ 本当の自然の話：卵を食べる動物・卵を守る工夫・カッコウの托卵・オヴィラプトル（出典つき）。
   ふり向く間かく・速さ・点数などは、このページで決めた設定（めやす）＝定数 K。出どころのある数字は SRC と REFS。
   数字は K / SRC から計算して、本文と JS の両方に入れる。"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "tamago-dorobou"
NAME = "たまごどろぼうゲーム"
CAT = "あそぶ・実験"
TITLE = "たまごどろぼうゲーム｜親がふり向く前に卵をはこぶ・親鳥になって巣を守る（カッコウの托卵とオヴィラプトルの話つき）｜シミュラボ"
DESC = ("小さな恐竜になって、親が向こうを向いているすきに卵を1つずつ運ぶ、無料のミニゲームです。親がふり向いたときに動いていると見つかる、「だるまさんがころんだ」の形。"
        "おしている間だけ進むので、スマホでも遊べます。立場を入れかえて、親鳥になって巣を守るモードもあります。"
        "卵を食べる動物、卵を守る色やもよう、カッコウの托卵、名前が「卵どろぼう」なのに自分の卵の上にすわっていた恐竜オヴィラプトルの話を、出典つきでやさしく解説します。")
OG_T = "たまごどろぼうゲーム\nふり向く前に卵をはこべ"
OG_D = "親が向こうを向いているすきに、卵を1つずつ運ぶゲーム。親鳥になって巣を守るモードも。カッコウの托卵と、恐竜オヴィラプトルの本当の話つき。"
H1 = "たまごどろぼうゲーム<br>ふり向く前に卵をはこべ"
LEAD = ("小さな恐竜になって、親が向こうを向いているすきに、巣から卵を1つずつ運ぶゲームです。親がふり向いたときに動いていると、見つかります。"
        "立場を入れかえて、親鳥になって巣を守ることもできます。下には、本当の自然の「卵をめぐる話」をまとめました。")
REQ = "卵を盗む"
NOTE = (f"💌 リクエストから生まれました：「{REQ}」。"
        "人の物をぬすむのは、だめなことです。このページは、生き物が生きるために卵を食べたり、卵を守ったりする、自然の話として作りました。"
        "ゲームに出てくる動物と、ふり向く間かく・点数などは、このページで決めた設定（めやす）です。本当の自然の話は、下の解説に出典つきで書いています。")

# ---------- 定数（すべて、このページで決めた設定＝めやす。出どころのある数字は SRC のほう） ----------
K = dict(
    HEARTS=3,          # はこぶ：1ステージで見つかってよい回数
    LEFT=2,            # はこぶ：運ぶ数のほかに、巣に残る卵の数
    EGG_PT=100,        # はこぶ：卵1つを運んだ点
    HEART_PT=50,       # はこぶ：クリアしたとき、残ったハート1つの点
    GRACE=0.15,        # はこぶ：ふり向いてから、この秒数までは動いていても見つからない
    V_WALK=0.20,       # はこぶ：歩く速さ（1秒に、画面の横はばの何倍進むか）
    V_CARRY=0.16,      # はこぶ：卵を持っているときの速さ
    RUN=0.60,          # はこぶ：見つかって、にげ帰る速さ
    CAUGHT_T=1.4,      # はこぶ：見つかったあとの待ち時間（秒）
    X_HOME=0.09, X_REACH=0.77, X_NEST=0.87, HOME_SAFE=0.02,
    ST=[               # ステージ：運ぶ卵・親の数・向こうを向いている秒・ふり向く前の合図の秒・こちらを見ている秒・草むらの場所
        dict(eggs=2, par=1, away=[2.6, 3.6], warn=0.9, look=[1.4, 1.8], bush=[]),
        dict(eggs=3, par=1, away=[1.8, 3.2], warn=0.7, look=[1.4, 2.2], bush=[[0.40, 0.52]]),
        dict(eggs=3, par=2, away=[2.4, 4.0], warn=0.7, look=[1.2, 2.0], bush=[[0.28, 0.39], [0.55, 0.66]]),
        dict(eggs=4, par=1, away=[0.9, 3.4], warn=0.5, look=[1.0, 2.6], bush=[[0.43, 0.54]]),
        dict(eggs=5, par=2, away=[1.2, 3.6], warn=0.5, look=[1.0, 2.4], bush=[[0.26, 0.37], [0.54, 0.65]]),
    ],
    M_EGGS=4,          # まもる：はじめの卵の数
    M_T=40,            # まもる：時間（秒）
    M_FIRST=1.2,       # まもる：最初の動物が出るまで（秒）
    M_SP0=3.0, M_SP1=1.5,    # まもる：動物が出る間かく（はじめ→おわり・秒）
    M_V0=0.17, M_V1=0.25,    # まもる：動物の速さ（はじめ→おわり。1秒に道のりの何倍進むか）
    M_STARE=0.7,       # まもる：この秒数見つめると、にげていく
    M_FLEE=0.9, M_MAX=2,
    M_PT=100,          # まもる：守った卵1つの点
    M_BPT=10,          # まもる：追いはらった1回の点
)
MAX_PTS = [s["eggs"] * K["EGG_PT"] + K["HEARTS"] * K["HEART_PT"] for s in K["ST"]]
MAX_ALL = sum(MAX_PTS)
EGGS_ALL = sum(s["eggs"] for s in K["ST"])
NST = len(K["ST"])
# ---------- 出どころのある数字（REFS を参照） ----------
SRC = dict(OV_FOUND=1923, OV_NAMED=1924, OV_EMB=1993, OV_SCI=1994, OV_NAT=1995, OV_LEN="1.6〜2",
           CK_HOSTS=100, CK_NESTS=50, CK_DAY=14, CK_X=3, CK_FEED="4〜5", CK_RATIO=7,
           TR_YEAR=2016, TR_SP=9, TR_PLOVER_M=62, TR_NIGHTJAR_M=1.9, TR_YEARS="2012〜2013")


def stage_table():
    rows = ""
    for i, s in enumerate(K["ST"], 1):
        bush = "なし" if not s["bush"] else f'{len(s["bush"])}か所'
        rows += (f'<tr><td>{i}</td><td>{s["eggs"]}こ</td><td>{s["par"]}羽</td><td>{s["away"][0]:g}〜{s["away"][1]:g}秒</td>'
                 f'<td>{s["warn"]:g}秒</td><td>{s["look"][0]:g}〜{s["look"][1]:g}秒</td><td>{bush}</td><td>{MAX_PTS[i - 1]}点</td></tr>')
    return ('<div class="tbl-scroll"><table><thead><tr><th>ステージ</th><th>運ぶ卵</th><th>親</th><th>向こうを向いている時間</th><th>ふり向く前の合図</th>'
            f'<th>こちらを見ている時間</th><th>草むら</th><th>いちばん高い点</th></tr></thead><tbody>{rows}</tbody></table></div>')


def timeline_svg():
    pts = [(SRC["OV_FOUND"], "#d97706", "モンゴルで、卵の巣の上の骨が見つかる"), (SRC["OV_NAMED"], "#e5484d", "「卵どろぼう」という意味の名前がつく"),
           (SRC["OV_EMB"], "#2f6fed", "卵の中に、なかまの赤ちゃんの骨が見つかる"), (SRC["OV_SCI"], "#2f6fed", "その発見が、論文になる"),
           (SRC["OV_NAT"], "#16a34a", "卵の上にすわった親の化石が、論文になる")]

    def x(y): return 30 + (y - 1920) / 80 * 300
    ticks = "".join(f'<line x1="{x(v):.1f}" y1="40" x2="{x(v):.1f}" y2="48" stroke="#5b6470" stroke-width="1.5"/>'
                    f'<text x="{x(v):.1f}" y="62" font-size="11" text-anchor="middle" fill="#5b6470">{v}</text>' for v in (1920, 1940, 1960, 1980, 2000))
    dots = "".join(f'<circle cx="{x(v):.1f}" cy="40" r="6" fill="{c}" stroke="#fff" stroke-width="1.5"/>' for v, c, _ in pts)
    leg = "".join(f'<circle cx="36" cy="{86 + i * 20}" r="5" fill="{c}"/><text x="48" y="{90 + i * 20}" font-size="11.5" fill="#14181d">{v}年：{t}</text>' for i, (v, c, t) in enumerate(pts))
    return ('<figure style="margin:14px 0"><svg viewBox="0 0 360 190" role="img" '
            f'aria-label="オヴィラプトルの年表。{SRC["OV_FOUND"]}年に発見、{SRC["OV_NAMED"]}年に命名、{SRC["OV_EMB"]}年に卵の中の赤ちゃんの骨の発見、{SRC["OV_NAT"]}年に卵の上にすわった親の化石の論文" '
            'style="width:100%;max-width:520px;height:auto;display:block;margin:0 auto;background:#f6f8fb;border-radius:12px">'
            '<text x="30" y="20" font-size="11.5" fill="#5b6470" font-weight="700">「卵どろぼう」の名前がついてから、およそ70年</text>'
            f'<line x1="30" y1="40" x2="330" y2="40" stroke="#5b6470" stroke-width="2"/>{ticks}{dots}{leg}'
            '</svg><figcaption style="font-size:12.5px;color:var(--ink-2);text-align:center;margin-top:6px">図：オヴィラプトルと、そのなかまの発見の流れ（年の出どころは、下の参考資料）。</figcaption></figure>')


FAQ = [
    ("どうやって遊びますか？",
     "画面（または「おしている間だけ進む」ボタン）をおしている間だけ、小さな恐竜が進みます。指をはなすと止まります。"
     "親がこちらを見ているときに動いていると、見つかります。巣に着くと卵を1つ持ち、そのままおし続けると、すみかへ帰ります。パソコンでは、スペースキーでも進めます。"),
    ("親がふり向くタイミングは、どう見分けますか？",
     "ふり向く前に、親の頭がゆれて、「？」のマークが出ます。これが合図です。合図が出たら、すぐに指をはなしましょう。"
     f"合図の長さは、ステージ1で{K['ST'][0]['warn']:g}秒、ステージ{NST}で{K['ST'][-1]['warn']:g}秒です（このページの設定）。"),
    ("草むらに入ると、どうなりますか？",
     "草むらの中にいる間は、動いていても見つかりません。草むらから出るときに、親がこちらを見ていないか、たしかめてから進みましょう。"
     "これはゲームのきまりです。本当の自然では、草にかくれていても、音やにおいで見つかることがあります。"),
    ("「まもる」モードは、どんなゲームですか？",
     f"親鳥になって、左右から近づく動物から巣を守ります。画面の左がわ・右がわをタップすると、そちらを向きます。見つめられた動物は止まり、{K['M_STARE']:g}秒見つめると、にげていきます。"
     f"{K['M_T']}秒の間、卵を守りきりましょう（数字は、このページの設定）。"),
    ("本当に、卵を食べる動物はいるのですか？",
     "います。たとえばアフリカにすむタマゴヘビのなかまは、卵だけを食べるヘビとして知られています。卵を丸のみにして、のどの中で、せぼねのでっぱりにおし当てて、からをわります。"
     "中身を飲んだあと、つぶれたからは、はき出します。"),
    ("オヴィラプトルは、卵どろぼうだったのですか？",
     f"今は、そうではなかったと考えられています。{SRC['OV_FOUND']}年に卵の巣の上で骨が見つかり、ほかの恐竜の卵をぬすもうとしていたと考えられて、「卵どろぼう」という意味の名前がつきました。"
     f"ところが{SRC['OV_EMB']}年に、同じ形の卵の中から、オヴィラプトルのなかまの赤ちゃんの骨が見つかりました。巣の卵は、自分の卵だったと考えられています。"),
    ("カッコウの托卵（たくらん）とは、何ですか？",
     "ほかの鳥の巣に卵を産んで、子育てをまかせることです。カッコウのメスは、巣の持ち主がいないすきに、卵を1つぬき取って、かわりに自分の卵を産みます。"
     "かえったカッコウのヒナは、巣の中のほかの卵やヒナを、せなかでおし出してしまいます。"),
    ("人の物をぬすむゲームで、だいじょうぶですか？",
     "人の物をぬすむのは、だめなことです。このゲームは、人のくらしの話ではなく、生き物が食べたり、子どもを守ったりする、自然のすがたをもとにしています。"
     "「まもる」モードで親の立場も体験して、「食べるがわ」と「守るがわ」のどちらも、生きるためにがんばっていることを考えてみてください。"),
]
REL = [("shokumotsu-rensa", "🌿", "食物連鎖のピラミッド シミュレーター"), ("shinka-sim", "🧬", "進化シミュレーター"),
       ("kisetsu-seibutsu", "🐸", "季節と生き物のシミュレーション"), ("tamago-size", "🥚", "卵のサイズと重さ"),
       ("sakana-mure", "🐟", "魚の群れシミュレーター"), ("reaction-test", "⚡", "反応速度テスト")]

QUIZ = [
    ("問1　「オヴィラプトル」という名前は、どんな意味？",
     "<b>「卵どろぼう」（卵をつかむもの）</b>。卵の巣の上で骨が見つかったので、卵をぬすもうとしていた、と考えられたからです。"),
    ("問2　そのあとの発見で、オヴィラプトルの巣の卵は、だれの卵だったと考えられるようになった？",
     f"<b>自分の卵</b>。{SRC['OV_EMB']}年に、同じ形の卵の中から、オヴィラプトルのなかまの赤ちゃんの骨が見つかりました。"),
    ("問3　カッコウのヒナは、巣の中のほかの卵を、どうする？",
     "<b>せなかでおして、巣の外へ出してしまう</b>。そうして、育ての親が運ぶエサを、ひとりじめします。"),
    ("問4　地面に卵を産む鳥の研究で、生きのこりやすかったのは、どんな卵？",
     "<b>まわりの地面と、明るさ・暗さのもようが似ている卵</b>。アフリカのザンビアで、チドリやスナバシリのなかまを調べた研究の結果です。"),
    ("問5　人の物をぬすんでもよい？",
     "<b>だめ</b>。このページは、生き物が生きるために卵を食べたり、守ったりする、自然の話です。"),
]

ARTICLE = f"""
<h2>このページのしくみ・あそび方</h2>
<p><b>親が向こうを向いているすきに進み、ふり向いたら止まる。これだけのゲームです。</b>「だるまさんがころんだ」と同じ形です。あなたは、卵が大好物の、小さな恐竜になります。</p>
<ol>
<li><b>おしている間だけ進む</b>：画面か、下の大きなボタンをおし続けると、右へ進みます。指をはなすと、ぴたりと止まります。</li>
<li><b>「？」が出たら、はなす</b>：親の頭がゆれて「？」が出たら、もうすぐふり向く合図です。ふり向いたときに動いていると、「！」が出て見つかります。</li>
<li><b>卵を1つ持って帰る</b>：巣に着くと、卵を1つ持ちます。そのままおし続けると、左のすみかへ帰ります。卵は重いので、歩くのが少しおそくなります。</li>
<li><b>草むらにかくれる</b>：ステージ2からは、草むらがあります。中にいる間は、動いても見つかりません。</li>
</ol>
<p>見つかっても、だいじょうぶ。親に「こらー！」と追いはらわれて、すみかへにげ帰るだけです。持っていた卵は、巣にもどります。1つのステージで{K['HEARTS']}回見つかると、そのステージをやり直します。</p>
<p>「まもる」モードでは、立場が入れかわります。あなたは親鳥です。左右から近づく動物のほうを向いて、{K['M_STARE']:g}秒見つめると、動物はにげていきます。{K['M_T']}秒の間、{K['M_EGGS']}この卵を守りましょう。</p>

<h2>ステージと点数（このページの設定・めやす）</h2>
<p>下の表の数字は、どれも、ゲーム用にこのページで決めたものです。本当の鳥や恐竜が、この間かくでふり向くわけではありません。</p>
{stage_table()}
<ul>
<li>卵を1つ運ぶと{K['EGG_PT']}点。クリアしたとき、残ったハート1つにつき{K['HEART_PT']}点が足されます。全{NST}ステージで、卵は合わせて{EGGS_ALL}こ、いちばん高い点は{MAX_ALL}点です。</li>
<li>ふり向いてから{K['GRACE']:g}秒までは、動いていても見つかりません（指をはなすまでの、ほんの少しのゆとり）。</li>
<li>親が2羽いるステージでは、どちらか1羽でもこちらを見ていたら、動けません。</li>
<li>「まもる」モードは、守った卵1つが{K['M_PT']}点、追いはらった1回が{K['M_BPT']}点です。動物は、時間がたつほど、はやく・たくさん出てきます。</li>
</ul>

<h2>大事なこと：人の物をぬすむのは、だめ</h2>
<p><b>人の物をぬすむのは、だめなことです。これは、生き物が生きるための話です。</b>自然の中には、卵を食べてくらす動物がいます。いっぽうで、卵を産んだ親は、子どもを残すために、けんめいに卵を守ります。どちらも、生きるためにしていることです。</p>
<p>このページでは、「食べるがわ」と「守るがわ」の両方を遊べるようにしました。遊んだあとで、下の本当の話も読んでみてください。</p>

<h2>卵を食べる動物は、本当にいる</h2>
<p><b>います。卵だけを食べるヘビもいます。</b>アフリカにすむタマゴヘビのなかま（学名 Dasypeltis）は、卵だけを食べるようになった、めずらしいヘビです。</p>
<ul>
<li>口を大きく開けて、卵を丸ごと、のどへ送ります。</li>
<li>のどの中で、せぼねから出ている骨のでっぱりに卵をおし当てて、からをわります。</li>
<li>中身をしぼって飲みこみ、つぶれたからは、口からはき出します。</li>
</ul>
<p>地面に巣を作る鳥を調べた、アフリカ・ザンビアの研究では、巣の前に置いたカメラに、シママングース、ベルベットモンキー、ヤブモズのなかまの鳥などが写っていました。卵をねらう動物は、1種類ではありません。</p>

<h2>卵を守る工夫：色ともようで、かくす</h2>
<p><b>まわりの地面にそっくりな卵ほど、生きのこりやすいことが、研究でたしかめられています。</b>研究チームは、{SRC['TR_YEARS']}年にザンビアで、地面に卵を産む{SRC['TR_SP']}種類の鳥（チドリのなかま・スナバシリのなかま・ヨタカのなかま）の巣を調べました。卵や親鳥が、敵の目にどのくらい見つけにくいかを、写真から計算して、巣が無事だったかどうかとくらべたのです（{SRC['TR_YEAR']}年の論文）。</p>
<ul>
<li><b>チドリなどのなかま</b>：敵が近づくと、親は早めににげます（平均で、およそ{SRC['TR_PLOVER_M']}メートル手前）。卵だけが残るので、卵の明るさ・暗さのもようが、まわりの地面に似ている巣ほど、無事でした。</li>
<li><b>ヨタカのなかま</b>：親は、ぎりぎりまで動きません（平均で、およそ{SRC['TR_NIGHTJAR_M']}メートルまで）。こちらは、卵ではなく、すわっている親の羽のもようが、まわりに似ている巣ほど、無事でした。</li>
</ul>
<p>「にげる鳥は、卵をかくす色に。動かない鳥は、自分がかくれる色に」。守り方によって、かくし方もちがうのです。ゲームの「草むら」は、この「見つからなければ、おそわれない」という考えを、かんたんにしたものです。</p>

<h2>カッコウの托卵（たくらん）：卵を、あずけてしまう鳥</h2>
<p><b>カッコウは、自分で巣を作らず、ほかの鳥の巣に卵を産んで、子育てをまかせます。これを托卵といいます。</b>卵を「ぬすむ」のではなく、こっそり「入れかえる」鳥です。</p>
<ol>
<li><b>すきを見て、卵を入れかえる</b>：カッコウのメスは、巣の持ち主が卵を産みはじめたころ、るすのすきに巣へ行きます。卵を1つぬき取り、かわりに自分の卵を1つ産みます。</li>
<li><b>卵のもようを、似せる</b>：カッコウの卵は、体のわりに小さく、色ともようが、巣の持ち主の卵に似ています。</li>
<li><b>先にかえって、ほかの卵をおし出す</b>：カッコウのヒナは、ほんの少し早くかえります。そして、巣の中のほかの卵やヒナを、せなかでおして、外へ出してしまいます。</li>
<li><b>エサを、ひとりじめする</b>：育ての親は、ヒナ{SRC['CK_FEED']}羽ぶんのエサを、1羽のカッコウに運ぶことになります。ヒナは、育ての親より大きくなります。</li>
</ol>
<p>日本では、おもにオオヨシキリの巣に托卵します。オオヨシキリの体の長さは、カッコウの{SRC['CK_RATIO']}割ほどです。近ごろは、オナガという鳥の巣にも托卵するようになりました。世界では、{SRC['CK_HOSTS']}種類をこえる鳥が、カッコウに托卵された記録があります。1羽のメスが、1回の子育ての季節に、{SRC['CK_NESTS']}もの巣をたずねることもあるそうです。ヨーロッパでは、かえって{SRC['CK_DAY']}日目のカッコウのヒナが、育ての親（ヨーロッパヨシキリ）のおとなの、およそ{SRC['CK_X']}倍の大きさになります。</p>
<p>托卵される鳥のほうも、やられっぱなしではありません。カッコウの卵を見やぶるようになった鳥もいる、と考えられています。「だます工夫」と「見やぶる工夫」の、長い長いくらべっこです。</p>

<h2>オヴィラプトル：「卵どろぼう」と名づけられた恐竜の、本当の話</h2>
<p><b>オヴィラプトルは、卵どろぼうではなく、自分の卵の上にすわっていた親だった、と今は考えられています。</b>名前の意味は、ラテン語で「卵どろぼう（卵をつかむもの）」です。体の長さは、およそ{SRC['OV_LEN']}メートルと見つもられています。</p>
{timeline_svg()}
<ul>
<li><b>{SRC['OV_FOUND']}年</b>：アメリカ自然史博物館の調査隊が、モンゴルのゴビ砂漠で、卵の巣の上に重なった恐竜の骨を見つけました。</li>
<li><b>{SRC['OV_NAMED']}年</b>：学者のオズボーンが、この恐竜を「オヴィラプトル」と名づけました。巣の卵は、プロトケラトプスという別の恐竜のものだと考えられていたので、「卵をぬすみに来て、砂あらしにあった」と思われたのです。ただしオズボーン自身も、「この名前は、まちがった印象をあたえるかもしれない」と書きのこしています。</li>
<li><b>{SRC['OV_EMB']}年</b>：同じゴビ砂漠のウハートルゴドという場所で、卵の中に、赤ちゃんの骨が残った化石が見つかりました。それは、オヴィラプトルのなかまの赤ちゃんでした（{SRC['OV_SCI']}年に論文）。この卵は、{SRC['OV_FOUND']}年の巣の卵と同じ形でした。</li>
<li><b>{SRC['OV_NAT']}年</b>：卵の上に、おとなのオヴィラプトルのなかまがすわった形の化石が、論文になりました。体を巣のまん中に置き、うでを巣のまわりに回していて、今の鳥が卵の上にすわるときと、よく似たしせいでした。</li>
</ul>
<p>つまり、最初の化石も、卵をぬすみに来たのではなく、自分の巣にいた親だった、と考えられるようになりました。{SRC['OV_NAT']}年の論文は、「巣の上にすわっていた」ことを言っています。体で卵を温めていたのか、卵を守っていたのかまでは、その化石だけでは言い切れません。</p>
<p>では、オヴィラプトルは何を食べていたのでしょう。最初の化石のおなかのあたりからは、トカゲの骨が見つかっています。植物、木の実、小さな動物など、いろいろな考えが出されていて、まだ決まっていません。名前は、今も「卵どろぼう」という意味のままです。</p>

<h2>たしかめクイズ</h2>
<div class="td-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このページで単純にしていること（めやす）</h2>
<ul>
<li>ゲームの小さな恐竜と親は、このページで考えた、絵の中の生き物です。本当にいた恐竜の種類ではありません。</li>
<li>ふり向く間かく、合図の長さ、歩く速さ、ハートの数、点数は、ゲーム用に決めた設定です。研究にもとづく数字ではありません。</li>
<li>本当の親鳥は、目だけでなく、音や動きでも敵に気づきます。「動かなければ見つからない」「草むらなら見つからない」は、ゲームのきまりです。</li>
<li>「まもる」モードの「見つめると、にげる」も、ゲームのきまりです。本当の鳥の守り方は、このページでは、くわしくあつかっていません。</li>
<li>点数や記録は、保存しません。ページを閉じると消えます。</li>
</ul>

<h2>まとめ：ぬすむ話ではなく、生きる話</h2>
<p>卵は、食べるがわにとっては大事な食べ物で、産んだ親にとっては大事な子どもです。卵だけを食べるヘビがいて、地面にとけこむ色の卵があり、ほかの鳥に子育てをまかせるカッコウがいます。そして、「卵どろぼう」と名づけられたオヴィラプトルは、じつは自分の卵の上にすわる親でした。見た目や名前だけで決めつけず、新しい証拠が出たら考えを直す。それが科学のおもしろいところです。そして、人の物をぬすむのは、だめ。これは、ずっと変わりません。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "The Embryo Project Encyclopedia（アリゾナ州立大学）「Oviraptor philoceratops Dinosaurs」 " + a("https://embryo.asu.edu/pages/oviraptor-philoceratops-dinosaurs") +
    f" （{SRC['OV_FOUND']}年に、アメリカ自然史博物館のジョージ・オルセンが、ゴビ砂漠で卵の巣の上の骨を発見。{SRC['OV_NAMED']}年にオズボーンが命名。"
    f"{SRC['OV_EMB']}年に、ノレルたちがウハートルゴドで卵の中の赤ちゃんの骨を発見。巣にかぶさったおとなの化石は、うでを巣の後ろへ回していた。卵どろぼうではなく、親だったという結論）",
    "Norell MA, Clark JM, Dashzeveg D, et al. (1994) &quot;A theropod dinosaur embryo and the affinities of the Flaming Cliffs dinosaur eggs&quot; Science 266(5186):779–782 "
    + a("https://doi.org/10.1126/science.266.5186.779") + " （卵の中の、オヴィラプトルのなかまの赤ちゃんの骨。この論文は、要旨と紹介記事で内容を確かめました）",
    "Norell MA, Clark JM, Chiappe LM, Dashzeveg D (1995) &quot;A nesting dinosaur&quot; Nature 378:774–776 " + a("https://doi.org/10.1038/378774a0") +
    " （卵の上に、今の鳥に似たしせいですわった、おとなのオヴィラプトルのなかまの化石。この論文は、要旨と紹介記事で内容を確かめました）",
    "Wikipedia（英語版）「Oviraptor」 " + a("https://en.wikipedia.org/wiki/Oviraptor") +
    f" （名前の意味、オズボーンが名前について書いた注意、体の長さの見つもり{SRC['OV_LEN']}メートル、おなかのあたりのトカゲの骨、食べ物についてのいろいろな考え）",
    f"Troscianko J, Wilson-Aggarwal J, Stevens M, Spottiswoode CN ({SRC['TR_YEAR']}) &quot;Camouflage predicts survival in ground-nesting birds&quot; Scientific Reports 6:19966 "
    + a("https://pmc.ncbi.nlm.nih.gov/articles/PMC4731810/") +
    f" （ザンビアで{SRC['TR_YEARS']}年に、地面に巣を作る{SRC['TR_SP']}種類の鳥を調査。チドリ・スナバシリのなかまは平均およそ{SRC['TR_PLOVER_M']}メートルでにげ、卵のコントラストがまわりに合う巣ほど無事。"
    f"ヨタカのなかまは平均およそ{SRC['TR_NIGHTJAR_M']}メートルまで動かず、親の羽のもようがまわりに合う巣ほど無事。カメラには、シママングース・ベルベットモンキー・ヤブモズのなかまの鳥などが写った）",
    "松原 始（東京大学総合研究博物館）「子育てを丸投げするカッコウの深すぎる生き方」山と溪谷オンライン（2022年12月17日） " + a("https://www.yamakei-online.com/yama-ya/detail.php?id=2217") +
    f" （おもな托卵の相手はオオヨシキリ、近ごろはオナガにも。相手の体の長さはカッコウの{SRC['CK_RATIO']}割ほど。卵を1つぬき取って産む。卵のもようが似ている。少し早くかえり、ほかの卵やヒナをおし出す。ヒナ{SRC['CK_FEED']}羽ぶんのエサ）",
    "Wikipedia（英語版）「Common cuckoo」 " + a("https://en.wikipedia.org/wiki/Common_cuckoo") +
    f" （托卵された記録のある鳥は{SRC['CK_HOSTS']}種類をこえる。メスは1回の子育ての季節に{SRC['CK_NESTS']}もの巣をたずねることがある。かえって{SRC['CK_DAY']}日目のヒナは、ヨーロッパヨシキリのおとなのおよそ{SRC['CK_X']}倍の大きさ）",
    "Wikipedia（英語版）「Dasypeltis」 " + a("https://en.wikipedia.org/wiki/Dasypeltis") +
    " （アフリカにすむタマゴヘビのなかま。卵だけを食べる。せぼねの骨のでっぱりでからをわり、つぶれたからをはき出す）",
    f"ステージの数（{NST}）・運ぶ卵の数・親の数・ふり向く間かく・合図の長さ・歩く速さ・ハートの数（{K['HEARTS']}）・点数（卵{K['EGG_PT']}点、ハート{K['HEART_PT']}点）、"
    f"「まもる」モードの時間（{K['M_T']}秒）・卵の数（{K['M_EGGS']}）・見つめる時間（{K['M_STARE']:g}秒）・点数は、このページでゲーム用に決めた設定（めやす）です。"
    "ゲームの恐竜と親は、このページで考えた絵の中の生き物で、特定の種類ではありません。",
]

STAGE = r"""
<style>
.panel h2.td-h{margin:24px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.td-h:first-child{margin-top:0}
.td-chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0;align-items:center}
.td-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 14px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink);min-height:42px;min-width:42px}
.td-chips button.on{background:#fff3d6;border-color:#d97706;color:#92400e}
.td-chips button:disabled{opacity:.45;cursor:default}
.td-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px}
#tdWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #1f2937;background:#14181d;max-width:820px;margin:0 auto}
#tdMain{display:block;width:100%;aspect-ratio:16/9;touch-action:pan-y;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent;outline-offset:-3px;cursor:pointer;background:#bfe6f5}
.td-bar{display:flex;flex-wrap:wrap;gap:6px;padding:8px;background:#14181d;align-items:stretch}
.td-bar button{border:0;border-radius:14px;background:#2b3340;color:#fff;font:inherit;font-weight:800;font-size:13px;padding:9px 13px;cursor:pointer;min-height:46px;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;touch-action:manipulation}
.td-bar button.go{background:#d97706;font-size:15px;flex:1 1 150px}
.td-bar button.hold{background:#16a34a;font-size:16px;flex:1 1 100%;min-height:64px;touch-action:none}
.td-bar button.hold.dn{background:#0f7a36;transform:translateY(1px)}
.td-bar button.lr{background:#2f6fed;font-size:16px;flex:1 1 40%;min-height:64px}
.td-bar button:disabled{opacity:.45;cursor:default}
.td-bar button[hidden]{display:none}
.td-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.td-note{font-size:13.5px;color:var(--ink);background:#fff6e0;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7;overflow-wrap:anywhere}
.td-tbl{width:100%;border-collapse:collapse;font-size:14px;margin-top:6px}
.td-tbl th,.td-tbl td{padding:8px 6px;border-bottom:1px solid var(--line);text-align:left;overflow-wrap:anywhere}
.td-tbl td.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap;font-weight:800}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:560px}
.article h3{font-size:16px;margin:18px 0 6px}
.td-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.td-quiz summary{cursor:pointer;font-weight:700}
.td-quiz p{margin:8px 0 2px}
@media (max-width:640px){#tdMain{aspect-ratio:4/3}.td-bar button{font-size:12.5px;padding:9px 11px}.td-bar button.hold,.td-bar button.lr{font-size:15px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="td-h">① あそび方をえらぶ</h2>
    <div class="td-chips" role="group" aria-label="あそび方">
      <span class="td-lab">あそび方</span>
      <button type="button" id="tdMode0" class="on" aria-pressed="true">🥚 はこぶ（小さな恐竜になる）</button>
      <button type="button" id="tdMode1" aria-pressed="false">🪺 まもる（親鳥になる）</button>
    </div>
    <div class="td-chips" id="tdStages" role="group" aria-label="ステージ"><span class="td-lab">ステージ</span></div>

    <h2 class="td-h">② あそぶ</h2>
    <div id="tdWrap">
      <canvas id="tdMain" tabindex="0" aria-label="ゲームの画面。左にすみか、右に卵のある巣と親がいます。おしている間だけ、小さな恐竜が進みます"></canvas>
      <div class="td-bar">
        <button type="button" class="hold" id="tdHold" disabled>👣 おしている間だけ 進む</button>
        <button type="button" class="lr" id="tdL" hidden>◀ 左を見る</button>
        <button type="button" class="lr" id="tdR" hidden>右を見る ▶</button>
        <button type="button" class="go" id="tdGo">▶ スタート</button>
        <button type="button" id="tdStop" disabled>■ やめる</button>
        <button type="button" id="tdSnd" aria-pressed="false">🔇 音：オフ</button>
      </div>
    </div>
    <p class="td-hint" id="tdHow">👆 <b>おしている間だけ進みます</b>。親の頭がゆれて「？」が出たら、ふり向く合図。すぐに指をはなしましょう（パソコンは、スペースキーでも進めます）。</p>
    <p class="td-note" id="tdStat" aria-live="polite">「スタート」をおすと、はじまります。</p>

    <h2 class="td-h">③ きろく（この画面の中だけ）</h2>
    <table class="td-tbl" id="tdTable" aria-label="きろく"></table>
    <p class="td-hint">※ ふり向く間かく・速さ・点数は、このページで決めた<b>設定（めやす）</b>です。きろくは保存しません。人の物をぬすむのは、だめ。これは、生き物が生きるための話です（下の解説へ）。</p>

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
  const NST = K.ST.length;
  const $ = id => document.getElementById(id);
  const cv = $('tdMain'), g = cv.getContext('2d');
  const RM = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  let W = 320, H = 180, u = 1, DPR = 1;
  function resize() {
    const r = cv.getBoundingClientRect(); if (r.width < 10) return;
    DPR = Math.min(2, window.devicePixelRatio || 1); W = r.width; H = r.height;
    const w = Math.round(W * DPR), h = Math.round(H * DPR);
    if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
    g.setTransform(DPR, 0, 0, DPR, 0, 0); u = clamp(W / 760, 0.62, 1.3);
  }
  function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  let R = rng(7);
  const rnd = (a, b) => a + (b - a) * R();

  // ---------- 状態 ----------
  const st = { mode: 'nusumu', phase: 'idle', stage: 1, sel: 1, t: 0, vt: 0, hold: false, snd: false, manual: false, score: 0, base: 0, hearts: K.HEARTS, got: 0, nest: 0,
    hero: { x: K.X_HOME, dir: 1, carry: false, walk: 0, moving: false, hidden: true }, parents: [], caughtT: 0, caughtBy: -1, caughtN: 0, shake: 0, stepT: 0, phaseAt: 0,
    best: { stage: 0, score: 0, eggs: 0 }, mBest: null, m: null, mScore: 0 };
  const FX = [], FOOT = [];

  // ---------- 判定（テストからも呼ぶ） ----------
  function judge(o) { return !!(o.moving && !o.hidden && o.looking && o.lookT >= K.GRACE); }
  function stagePts(eggs, hearts) { return eggs * K.EGG_PT + hearts * K.HEART_PT; }
  function mamoruPts(eggs, blocked) { return eggs * K.M_PT + blocked * K.M_BPT; }
  function hiddenAt(x, stage) { if (x <= K.X_HOME + K.HOME_SAFE) return true; return K.ST[stage - 1].bush.some(b => x >= b[0] && x <= b[1]); }

  // ---------- 音 ----------
  let AC = null;
  function beep(f, d, type, vol) { if (!st.snd || !AC) return; try { const o = AC.createOscillator(), a = AC.createGain(); o.type = type || 'sine'; o.frequency.value = f; a.gain.setValueAtTime(vol || 0.08, AC.currentTime); a.gain.exponentialRampToValueAtTime(0.0001, AC.currentTime + d); o.connect(a); a.connect(AC.destination); o.start(); o.stop(AC.currentTime + d + 0.02); } catch (e) {} }
  function say(s) { $('tdStat').textContent = s; }

  // ---------- はこぶ ----------
  function newParents(S) { const ps = []; for (let i = 0; i < S.par; i++) ps.push({ state: 'away', T: rnd(S.away[0], S.away[1]) + i * 0.9, t: 0, turn: 0 }); return ps; }
  function setupStage(n, seed) {
    const S = K.ST[n - 1]; R = rng(seed === undefined ? (Math.random() * 1e9) | 0 : seed);
    st.mode = 'nusumu'; st.stage = n; st.t = 0; st.hearts = K.HEARTS; st.got = 0; st.nest = S.eggs + K.LEFT; st.hold = false; st.caughtN = 0; st.caughtBy = -1;
    st.hero = { x: K.X_HOME, dir: 1, carry: false, walk: 0, moving: false, hidden: true }; st.parents = newParents(S); FX.length = 0; FOOT.length = 0;
  }
  function startStage(n, seed, base) {
    st.base = base || 0; st.score = st.base; setupStage(n, seed); st.sel = n; setPhase('play');
    say('ステージ' + n + '。親が向こうを向いている間に、おして進もう。「？」が出たら、はなす。');
  }
  function stepParents(dt, S) {
    for (const p of st.parents) {
      p.t += dt;
      if (p.t >= p.T) {
        if (p.state === 'away') { p.state = 'warn'; p.T = S.warn; if (st.phase === 'play') beep(520, 0.08, 'triangle', 0.05); }
        else if (p.state === 'warn') { p.state = 'look'; p.T = rnd(S.look[0], S.look[1]); if (st.phase === 'play') beep(880, 0.07, 'square', 0.04); }
        else { p.state = 'away'; p.T = rnd(S.away[0], S.away[1]); }
        p.t = 0;
      }
      p.turn += ((p.state === 'look' ? 1 : 0) - p.turn) * Math.min(1, dt * 16);
    }
  }
  function caught(i) {
    const h = st.hero; st.hearts--; st.caughtN++; st.caughtBy = i; st.caughtT = K.CAUGHT_T; st.hold = false; holdUi();
    if (h.carry) { h.carry = false; st.nest++; }
    h.dir = -1; st.shake = RM ? 0 : 0.35; setPhase('caught'); beep(300, 0.25, 'sawtooth', 0.07);
    FX.push({ k: 'txt', x: h.x, y: -46, vy: -22, life: 1.2, max: 1.2, text: 'わっ、見つかった！', col: '#e5484d' });
    say('見つかった！ 親に追いはらわれて、すみかへにげ帰ります。' + (st.hearts > 0 ? '（のこりハート ' + st.hearts + '）' : ''));
  }
  function clearStage() {
    const bonus = st.hearts * K.HEART_PT; st.score += bonus; const last = st.stage >= NST;
    if (st.stage > st.best.stage || (st.stage === st.best.stage && st.score > st.best.score)) st.best = { stage: st.stage, score: st.score, eggs: 0 };
    if (st.score > st.best.score) st.best.score = st.score;
    setPhase(last ? 'allclear' : 'clear'); beep(660, 0.12); setTimeout(() => beep(880, 0.18), 130);
    say(last ? '全ステージクリア！ 合計 ' + st.score + '点（このページの設定での点数）。「まもる」モードで、親の立場もためしてみよう。'
      : 'ステージ' + st.stage + ' クリア！ ハートのボーナス +' + bonus + '点。合計 ' + st.score + '点。');
    table();
  }
  function updateNusumu(dt) {
    const S = K.ST[st.stage - 1], h = st.hero;
    if (st.phase === 'idle') { stepParents(dt, S); return; }
    if (st.phase === 'caught') {
      st.t += dt; st.caughtT -= dt; h.x = Math.max(K.X_HOME, h.x - K.RUN * dt); h.walk += dt * 16; h.moving = h.x > K.X_HOME; h.hidden = hiddenAt(h.x, st.stage);
      for (const p of st.parents) p.turn += (1 - p.turn) * Math.min(1, dt * 16);
      if (st.caughtT <= 0 && h.x <= K.X_HOME) {
        if (st.hearts <= 0) { setPhase('over'); say('ハートがなくなりました。「もういちど」で、このステージをやり直せます。'); table(); }
        else { h.dir = 1; st.parents = newParents(S); st.caughtBy = -1; setPhase('play'); say('もういちど、そーっと行こう。'); }
      }
      return;
    }
    if (st.phase !== 'play') return;
    st.t += dt; stepParents(dt, S);
    let moving = false;
    if (st.hold) {
      const v = h.carry ? K.V_CARRY : K.V_WALK; h.x = clamp(h.x + h.dir * v * dt, K.X_HOME, K.X_REACH); moving = true; h.walk += dt * (h.carry ? 9 : 11);
      st.stepT -= dt; if (st.stepT <= 0) { st.stepT = h.carry ? 0.26 : 0.2; beep(h.carry ? 150 : 190, 0.04, 'triangle', 0.035); FOOT.push({ x: h.x, life: 2.4 }); if (FOOT.length > 30) FOOT.shift(); if (!RM) FX.push({ k: 'dust', x: h.x - h.dir * 0.012, y: -3, vx: -h.dir * 12, vy: -14, life: 0.5, max: 0.5 }); }
    }
    h.moving = moving; h.hidden = hiddenAt(h.x, st.stage);
    for (let i = 0; i < st.parents.length; i++) { const p = st.parents[i]; if (judge({ moving, hidden: h.hidden, looking: p.state === 'look', lookT: p.t })) { caught(i); return; } }
    if (!h.carry && h.dir === 1 && h.x >= K.X_REACH) {
      h.carry = true; st.nest--; h.dir = -1; beep(740, 0.09); FX.push({ k: 'txt', x: h.x, y: -50, vy: -20, life: 1, max: 1, text: '卵を1つ、持った！', col: '#92400e' });
      say('卵を1つ持ちました。そのままおして、左のすみかへ帰ろう。');
    } else if (h.carry && h.x <= K.X_HOME) {
      h.carry = false; h.dir = 1; st.got++; st.score += K.EGG_PT; beep(990, 0.1);
      FX.push({ k: 'txt', x: h.x + 0.03, y: -44, vy: -24, life: 1.1, max: 1.1, text: '+' + K.EGG_PT, col: '#16a34a' });
      if (!RM) for (let i = 0; i < 8; i++) FX.push({ k: 'star', x: h.x, y: -24, vx: Math.cos(i * 0.8) * 50, vy: Math.sin(i * 0.8) * 50 - 30, life: 0.7, max: 0.7 });
      if (st.got >= S.eggs) clearStage(); else say('運べた！ あと ' + (S.eggs - st.got) + 'こ。');
    }
  }

  // ---------- まもる ----------
  function setupMamoru(seed) { R = rng(seed === undefined ? (Math.random() * 1e9) | 0 : seed); st.mode = 'mamoru'; st.t = 0; st.m = { eggs: K.M_EGGS, face: 1, turn: 0, th: [], next: K.M_FIRST, blocked: 0, lost: 0 }; FX.length = 0; FOOT.length = 0; }
  function startMamoru(seed) { setupMamoru(seed); setPhase('play'); say('左右から来る動物のほうを向いて、見つめよう。' + K.M_STARE + '秒見つめると、にげていきます。'); }
  function setFace(d) { if (st.mode !== 'mamoru' || st.phase !== 'play') return; if (st.m.face !== d) { st.m.face = d; beep(d < 0 ? 420 : 500, 0.04, 'triangle', 0.04); } }
  function updateMamoru(dt) {
    const m = st.m; if (!m) return; m.turn += ((m.face < 0 ? 1 : 0) - m.turn) * Math.min(1, dt * 18);
    if (st.phase !== 'play') return;
    st.t += dt; const prog = Math.min(1, st.t / K.M_T);
    m.next -= dt;
    if (m.next <= 0) { const side = R() < 0.5 ? -1 : 1, kind = R() < 0.5 ? 0 : 1; if (m.th.filter(q => q.side === side && !q.flee).length < K.M_MAX) m.th.push({ side, d: 1, stare: 0, flee: false, egg: false, kind, ph: R() * 6 }); m.next = lerp(K.M_SP0, K.M_SP1, prog); }
    const v = lerp(K.M_V0, K.M_V1, prog);
    for (const q of m.th) {
      q.ph += dt * 8;
      if (q.flee) q.d += K.M_FLEE * dt;
      else if (m.face === q.side) { q.stare += dt; if (q.stare >= K.M_STARE) { q.flee = true; m.blocked++; beep(620, 0.06); FX.push({ k: 'txt', x: 0.5 + q.side * (0.08 + q.d * 0.46), y: -40, vy: -20, life: 0.8, max: 0.8, text: 'にげた！', col: '#2f6fed' }); } }
      else { q.stare = Math.max(0, q.stare - dt * 0.5); q.d -= v * dt; if (q.d <= 0) { q.d = 0; q.flee = true; q.egg = true; m.eggs--; m.lost++; st.shake = RM ? 0 : 0.25; beep(260, 0.2, 'sawtooth', 0.06); say('卵を1つ、持っていかれた！ のこり ' + m.eggs + 'こ。'); } }
    }
    m.th = m.th.filter(q => q.d < 1.2);
    if (m.eggs <= 0 || st.t >= K.M_T) {
      st.mScore = mamoruPts(m.eggs, m.blocked); if (!st.mBest || st.mScore > st.mBest.score) st.mBest = { score: st.mScore, eggs: m.eggs, blocked: m.blocked };
      setPhase('mdone'); beep(m.eggs > 0 ? 880 : 240, 0.2);
      say(m.eggs > 0 ? '守りきった！ 卵 ' + m.eggs + 'こ・追いはらった ' + m.blocked + '回で、' + st.mScore + '点（このページの設定での点数）。' : '卵がなくなってしまいました。追いはらった ' + m.blocked + '回で、' + st.mScore + '点。もういちど、ためしてみよう。');
      table();
    }
  }
  function update(dt) { if (st.mode === 'nusumu') updateNusumu(dt); else updateMamoru(dt); }

  // ---------- 絵 ----------
  const PAL = [
    { s0: '#9fd8f2', s1: '#e6f6fb', h1: '#9ccf8a', h2: '#7fbf73', g0: '#8fd06c', g1: '#5fa64a', sun: '#ffe37a' },
    { s0: '#7cc4ee', s1: '#dff3fb', h1: '#8cc98a', h2: '#6fb46c', g0: '#86c95f', g1: '#559a43', sun: '#fff2a8' },
    { s0: '#f7b983', s1: '#fde9c9', h1: '#c2b06c', h2: '#9c9a58', g0: '#a8c060', g1: '#6f9442', sun: '#ffd27a' },
    { s0: '#f08f7c', s1: '#fbd3a6', h1: '#a98f6a', h2: '#86764f', g0: '#93ad55', g1: '#5f823b', sun: '#ffb36b' },
    { s0: '#5a6fb5', s1: '#c9b7dc', h1: '#6f86a8', h2: '#566f8f', g0: '#6f9f6a', g1: '#467448', sun: '#fdf6d0' },
  ];
  const X = x => x * W;
  const GY = () => H * 0.76;
  function ell(x, y, rx, ry, col, rot) { g.beginPath(); g.ellipse(x, y, Math.max(0.1, rx), Math.max(0.1, ry), rot || 0, 0, 6.2832); g.fillStyle = col; g.fill(); }
  function rr(x, y, w, h, r, col) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); g.fillStyle = col; g.fill(); }
  function egg(x, y, s, rot, col) { g.save(); g.translate(x, y); g.rotate(rot || 0); g.beginPath(); g.ellipse(0, 0, 7 * s, 9.5 * s, 0, 0, 6.2832); g.fillStyle = col || '#fff8e6'; g.fill(); g.lineWidth = 1.2 * s; g.strokeStyle = '#c9a96a'; g.stroke(); g.fillStyle = 'rgba(201,169,106,.55)'; g.beginPath(); g.arc(-2 * s, -2 * s, 1.3 * s, 0, 6.2832); g.arc(2.5 * s, 2 * s, 1.1 * s, 0, 6.2832); g.arc(1 * s, -5 * s, 0.9 * s, 0, 6.2832); g.fill(); g.restore(); }
  function background(p) {
    const gy = GY(), t = st.vt;
    const sk = g.createLinearGradient(0, 0, 0, gy); sk.addColorStop(0, p.s0); sk.addColorStop(1, p.s1); g.fillStyle = sk; g.fillRect(0, 0, W, gy + 2);
    ell(W * 0.2, H * 0.2, 20 * u, 20 * u, p.sun); g.globalAlpha = 0.25; ell(W * 0.2, H * 0.2, 30 * u, 30 * u, p.sun); g.globalAlpha = 1;
    for (let i = 0; i < 3; i++) { const cxp = ((i * 0.37 + 0.1) * W + t * (6 + i * 3) * u) % (W + 160 * u) - 80 * u, cy = H * (0.14 + i * 0.09); g.globalAlpha = 0.85; ell(cxp, cy, 30 * u, 11 * u, '#fff'); ell(cxp + 20 * u, cy + 4 * u, 24 * u, 9 * u, '#fff'); ell(cxp - 18 * u, cy + 5 * u, 20 * u, 8 * u, '#fff'); g.globalAlpha = 1; }
    for (const [col, amp, base, f, ph] of [[p.h1, 0.07, 0.6, 2.2, 0.5], [p.h2, 0.05, 0.68, 3.6, 2.1]]) { g.beginPath(); g.moveTo(0, gy); for (let x = 0; x <= W; x += 8) g.lineTo(x, H * (base - amp * (0.5 + 0.5 * Math.sin(x / W * 6.28 * f / 2 + ph)))); g.lineTo(W, gy); g.closePath(); g.fillStyle = col; g.fill(); }
    const gr = g.createLinearGradient(0, gy, 0, H); gr.addColorStop(0, p.g0); gr.addColorStop(1, p.g1); g.fillStyle = gr; g.fillRect(0, gy - 1, W, H - gy + 1);
    g.strokeStyle = 'rgba(40,90,40,.45)'; g.lineWidth = 1.5 * u; g.lineCap = 'round';
    for (let i = 0; i < 26; i++) { const gx = ((i * 38.7 + 5) % 100) / 100 * W, yy = gy + (((i * 7) % 17) / 17) * (H - gy - 8 * u) + 4 * u, sw = RM ? 0 : Math.sin(t * 1.6 + i) * 2.5 * u; g.beginPath(); g.moveTo(gx, yy); g.lineTo(gx + sw - 3 * u, yy - 8 * u); g.moveTo(gx, yy); g.lineTo(gx + sw + 3 * u, yy - 9 * u); g.stroke(); }
    for (let i = 0; i < 9; i++) { const fx = ((i * 61.7 + 13) % 100) / 100 * W, fy = gy + 10 * u + ((i * 29) % 11) / 11 * (H - gy - 20 * u); ell(fx, fy, 2.6 * u, 2.6 * u, i % 3 ? '#fff' : '#ffd1e0'); ell(fx, fy, 1.1 * u, 1.1 * u, '#f7c948'); }
  }
  function bush(x0, x1, front) {
    const gy = GY(), w = X(x1) - X(x0), n = Math.max(3, Math.round(w / (20 * u))), sw = RM ? 0 : Math.sin(st.vt * 1.3 + x0 * 9) * 1.5 * u;
    for (let i = 0; i < n; i++) { const bx = X(x0) + (i + 0.5) / n * w, r = (20 + ((i * 7) % 3) * 4) * u, by = gy - (front ? 12 : 24) * u - ((i % 2) * 5) * u; ell(bx + sw, by, r * 0.95, r * (front ? 0.82 : 1), front ? (i % 2 ? '#3f9a4b' : '#4dad57') : (i % 2 ? '#2f7d3d' : '#35873f')); }
    if (front) { g.globalAlpha = 0.9; for (let i = 0; i < n; i++) { const bx = X(x0) + (i + 0.3) / n * w; ell(bx + sw, gy - 22 * u, 3 * u, 3 * u, '#e5484d'); } g.globalAlpha = 1; }
  }
  // 親（羽のある、鳥に似た大きな生き物）。turn 0＝右向き（向こう向き）、1＝左向き（こちら向き）
  function parent(px, py, s, turn, mood, t, tone) {
    const c = tone ? { b: '#7db6e6', w: '#4f8fc6', n: '#8fc2ec', k: '#f7a23b', cr: '#2f6fed' } : { b: '#f4b26a', w: '#dd8a34', n: '#f7c184', k: '#f7d046', cr: '#e5484d' };
    const wob = mood === 'warn' && !RM ? Math.sin(t * 26) * 3.5 * s : 0, bob = RM ? 0 : Math.sin(t * 2.2 + px) * 1.2 * s;
    g.globalAlpha = 0.18; ell(px, py + 2 * s, 36 * s, 6 * s, '#000'); g.globalAlpha = 1;
    for (let i = -1; i <= 1; i++) ell(px + 34 * s, py - 30 * s + i * 7 * s, 18 * s, 5 * s, i ? c.w : c.cr, -0.5 + i * 0.28);
    ell(px, py - 26 * s + bob, 34 * s, 27 * s, c.b); ell(px - 4 * s, py - 18 * s + bob, 22 * s, 16 * s, '#fff1d8');
    ell(px + 8 * s, py - 28 * s + bob, 19 * s, 13 * s, c.w, -0.25);
    const hx = px + lerp(20, -24, turn) * s + wob, hy = py - 72 * s + bob, nx = px + lerp(8, -10, turn) * s;
    g.strokeStyle = c.n; g.lineWidth = 13 * s; g.lineCap = 'round'; g.beginPath(); g.moveTo(nx, py - 44 * s + bob); g.quadraticCurveTo(nx + (hx - nx) * 0.2, py - 62 * s, hx, hy + 6 * s); g.stroke();
    const d = turn > 0.5 ? -1 : 1, k = Math.abs(turn - 0.5) * 2;
    for (let i = 0; i < 3; i++) ell(hx - d * (2 + i * 4) * s, hy - 15 * s - (i === 1 ? 3 : 0) * s, 3.2 * s, 7 * s, c.cr, d * (0.2 + i * 0.25));
    ell(hx, hy, 13.5 * s, 12.5 * s, c.b);
    g.beginPath(); g.moveTo(hx + d * 10 * s * k, hy - 4 * s); g.lineTo(hx + d * (10 + 15 * k) * s, hy + 1 * s); g.lineTo(hx + d * 10 * s * k, hy + 6 * s); g.closePath(); g.fillStyle = c.k; g.fill();
    const ex = hx + d * 4 * s * k, ey = hy - 3 * s;
    if (mood === 'look') { ell(ex, ey, 5 * s, 5.6 * s, '#fff'); ell(ex + d * 1.6 * s, ey + 0.4 * s, 2.6 * s, 2.9 * s, '#222'); ell(ex + d * 2.4 * s, ey - 0.8 * s, 0.9 * s, 0.9 * s, '#fff'); }
    else if (mood === 'warn') { ell(ex, ey, 3.6 * s, 3.6 * s, '#fff'); ell(ex, ey, 1.8 * s, 1.8 * s, '#222'); }
    else { g.strokeStyle = '#5b3a1a'; g.lineWidth = 1.8 * s; g.beginPath(); g.arc(ex, ey - 1 * s, 3.2 * s, 0.15 * Math.PI, 0.85 * Math.PI); g.stroke(); }
    ell(hx + d * 1 * s * k, hy + 5 * s, 3 * s, 2 * s, 'rgba(255,140,140,.55)');
    return { hx, hy };
  }
  function mark(x, y, ch, col, pop) { const s = (22 + 8 * pop) * u; g.font = '900 ' + s + 'px system-ui,sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineWidth = 5 * u; g.strokeStyle = '#fff'; g.strokeText(ch, x, y); g.fillStyle = col; g.fillText(ch, x, y); }
  function cone(hx, hy, dir, a) { if (a <= 0.02) return; const gy = GY(); g.globalAlpha = 0.2 * a; g.beginPath(); g.moveTo(hx, hy); g.lineTo(dir < 0 ? 0 : W, gy - 70 * u); g.lineTo(dir < 0 ? 0 : W, gy + 14 * u); g.lineTo(hx + dir * 30 * u, gy + 14 * u); g.closePath(); g.fillStyle = '#fff36b'; g.fill(); g.globalAlpha = 1; }
  function nestDraw(nx, n, wob) {
    const gy = GY(), s = u; ell(nx, gy - 3 * s, 34 * s, 11 * s, '#8a5a2b');
    for (let i = 0; i < n && i < 7; i++) { const ex = nx + (i - Math.min(n, 7) / 2 + 0.5) * 9 * s, ro = RM ? 0 : Math.sin(st.vt * 3 + i * 1.7) * 0.06 + (wob ? Math.sin(st.vt * 30 + i) * 0.1 * wob : 0); egg(ex, gy - 12 * s - (i % 2) * 3 * s, s * 0.95, ro); }
    g.strokeStyle = '#6b4320'; g.lineWidth = 2.2 * s; g.lineCap = 'round';
    for (let i = 0; i < 12; i++) { const a0 = i / 12 * 3.14, x0 = nx - Math.cos(a0) * 33 * s, y0 = gy - 2 * s + Math.sin(a0) * 7 * s; g.beginPath(); g.moveTo(x0 - 6 * s, y0 - 3 * s + (i % 3) * 2 * s); g.lineTo(x0 + 8 * s, y0 + 2 * s - (i % 2) * 3 * s); g.stroke(); }
    ell(nx, gy + 2 * s, 34 * s, 7 * s, '#9a6a36'); g.strokeStyle = '#7a4e25'; g.lineWidth = 1.6 * s; for (let i = 0; i < 7; i++) { g.beginPath(); g.moveTo(nx - 28 * s + i * 9 * s, gy); g.lineTo(nx - 22 * s + i * 9 * s, gy + 5 * s); g.stroke(); }
  }
  function home(n) {
    const gy = GY(), hx = X(K.X_HOME) - 6 * u; ell(hx, gy, 38 * u, 26 * u, '#b08455'); g.fillStyle = '#b08455'; g.fillRect(hx - 38 * u, gy, 76 * u, 8 * u);
    ell(hx + 4 * u, gy - 2 * u, 19 * u, 15 * u, '#3a2a1c'); g.fillStyle = '#3a2a1c'; g.fillRect(hx - 15 * u, gy - 2 * u, 38 * u, 9 * u);
    ell(hx - 20 * u, gy - 21 * u, 9 * u, 5 * u, '#6fb46c'); ell(hx - 8 * u, gy - 26 * u, 10 * u, 5 * u, '#7fbf73');
    for (let i = 0; i < n && i < 5; i++) egg(hx - 30 * u + i * 8 * u, gy + 10 * u + (i % 2) * 3 * u, u * 0.8, (i - 2) * 0.15);
  }
  // 小さな恐竜（主人公）
  function hero(h, scared) {
    const gy = GY(), s = u, x = X(h.x), d = h.dir, mv = h.moving, bob = mv ? Math.abs(Math.sin(h.walk)) * 2.5 * s : (RM ? 0 : Math.sin(st.vt * 3) * 0.8 * s), y = gy - 15 * s - bob;
    g.globalAlpha = 0.18; ell(x, gy + 1 * s, 16 * s, 4 * s, '#000'); g.globalAlpha = 1;
    g.strokeStyle = '#3d9a4f'; g.lineWidth = 4.5 * s; g.lineCap = 'round';
    for (const [o, ph] of [[-5, 0], [5, Math.PI]]) { const sw = mv ? Math.sin(h.walk + ph) * 6 * s : 0; g.beginPath(); g.moveTo(x + o * s, y + 8 * s); g.lineTo(x + o * s + sw, gy - 1 * s - (mv ? Math.max(0, Math.cos(h.walk + ph)) * 3 * s : 0)); g.stroke(); }
    g.beginPath(); g.moveTo(x - d * 10 * s, y - 2 * s); g.quadraticCurveTo(x - d * 26 * s, y + 2 * s, x - d * 30 * s, y - 8 * s + (mv ? Math.sin(h.walk) * 2 * s : 0)); g.quadraticCurveTo(x - d * 22 * s, y + 9 * s, x - d * 8 * s, y + 8 * s); g.closePath(); g.fillStyle = '#5cc06a'; g.fill();
    ell(x, y, 15 * s, 12 * s, '#5cc06a'); ell(x + d * 1 * s, y + 4 * s, 10 * s, 6.5 * s, '#d9f5c9');
    g.fillStyle = '#2f8f45'; for (let i = -1; i <= 1; i++) { g.beginPath(); g.moveTo(x - d * (2 + i * 7) * s - 3 * s, y - 10 * s); g.lineTo(x - d * (2 + i * 7) * s, y - 17 * s); g.lineTo(x - d * (2 + i * 7) * s + 3 * s, y - 10 * s); g.closePath(); g.fill(); }
    const hx = x + d * 12 * s, hy = y - 12 * s; ell(hx, hy, 10.5 * s, 9.5 * s, '#66cc74'); ell(hx + d * 8 * s, hy + 2 * s, 6 * s, 5 * s, '#66cc74');
    ell(hx + d * 2 * s, hy - 2 * s, 3.6 * s, scared ? 4.4 * s : 3.9 * s, '#fff'); ell(hx + d * 3 * s, hy - 1.6 * s, 1.8 * s, 2 * s, '#222');
    ell(hx - d * 1 * s, hy + 4 * s, 2.6 * s, 1.7 * s, 'rgba(255,130,150,.7)'); ell(hx + d * 11 * s, hy + 0.5 * s, 0.8 * s, 0.8 * s, '#2f8f45');
    g.strokeStyle = '#2b6b38'; g.lineWidth = 1.4 * s; g.beginPath(); if (scared) g.arc(hx + d * 8 * s, hy + 5 * s, 2 * s, 0, 6.2832); else g.arc(hx + d * 7 * s, hy + 2.5 * s, 3 * s, 0.1 * Math.PI, 0.8 * Math.PI); g.stroke();
    if (h.carry) { g.strokeStyle = '#5cc06a'; g.lineWidth = 3.5 * s; g.beginPath(); g.moveTo(x + d * 4 * s, y - 4 * s); g.lineTo(x + d * 2 * s, y - 20 * s); g.stroke(); egg(x + d * 1 * s, y - 27 * s, s * 1.05, Math.sin(h.walk * 1.3) * (mv ? 0.2 : 0.04)); }
    if (scared) { g.fillStyle = '#7cc4ee'; for (let i = 0; i < 2; i++) { const a = st.vt * 9 + i * 2; ell(hx - d * (6 + i * 5) * s, hy - 10 * s - (a % 1) * 8 * s, 1.8 * s, 3 * s, '#7cc4ee'); } }
  }
  function snake(x, gy, dir, q, s) {
    const fr = q.stare > 0 && !q.flee, wig = fr ? 0 : 1; g.strokeStyle = '#8bb543'; g.lineWidth = 9 * s; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath();
    for (let i = 0; i <= 12; i++) { const bx = x - dir * i * 4.5 * s, by = gy - 6 * s + Math.sin(q.ph * wig + i * 0.8) * 4 * s * (i / 12 + 0.2); if (i) g.lineTo(bx, by); else g.moveTo(bx, by); } g.stroke();
    g.strokeStyle = '#d7e98a'; g.lineWidth = 2 * s; g.setLineDash([4 * s, 7 * s]); g.stroke(); g.setLineDash([]);
    const hy = gy - 8 * s; ell(x + dir * 3 * s, hy, 8 * s, 6.5 * s, '#9cc750'); ell(x + dir * 5 * s, hy - 2 * s, 2.6 * s, fr ? 3.2 * s : 2.6 * s, '#fff'); ell(x + dir * 5.8 * s, hy - 2 * s, 1.2 * s, 1.4 * s, '#222');
    if (!fr && !q.egg && Math.sin(q.ph * 0.7) > 0.3) { g.strokeStyle = '#e5484d'; g.lineWidth = 1.5 * s; g.beginPath(); g.moveTo(x + dir * 10 * s, hy + 1 * s); g.lineTo(x + dir * 16 * s, hy + 1 * s); g.stroke(); }
    if (q.egg) egg(x + dir * 13 * s, hy, s * 0.8, 0.2);
  }
  function critter(x, gy, dir, q, s) {
    const fr = q.stare > 0 && !q.flee, wk = fr ? 0 : q.ph; g.strokeStyle = '#7a5230'; g.lineWidth = 3.5 * s; g.lineCap = 'round';
    for (const [o, ph] of [[-8, 0], [-3, 2], [5, 1], [10, 3]]) { g.beginPath(); g.moveTo(x + o * s, gy - 7 * s); g.lineTo(x + o * s + Math.sin(wk + ph) * 4 * s, gy - 1 * s); g.stroke(); }
    g.lineWidth = 5 * s; g.strokeStyle = '#8f6238'; g.beginPath(); g.moveTo(x - dir * 13 * s, gy - 11 * s); g.quadraticCurveTo(x - dir * 26 * s, gy - 16 * s, x - dir * 30 * s, gy - 8 * s + Math.sin(wk) * 2 * s); g.stroke();
    ell(x, gy - 11 * s, 16 * s, 7.5 * s, '#a4733f'); ell(x, gy - 8.5 * s, 11 * s, 4 * s, '#e9d2ae');
    const hx = x + dir * 15 * s, hy = gy - 14 * s; ell(hx - dir * 3 * s, hy - 6 * s, 3 * s, 3.4 * s, '#8f6238'); ell(hx, hy, 8 * s, 6.5 * s, '#a4733f'); ell(hx + dir * 6 * s, hy + 1.5 * s, 4 * s, 3.2 * s, '#b98852'); ell(hx + dir * 9.5 * s, hy + 1 * s, 1.4 * s, 1.2 * s, '#3a2a1c');
    ell(hx + dir * 2 * s, hy - 1.5 * s, 2.4 * s, fr ? 3 * s : 2.4 * s, '#fff'); ell(hx + dir * 2.7 * s, hy - 1.4 * s, 1.2 * s, 1.3 * s, '#222');
    if (q.egg) egg(hx + dir * 12 * s, hy + 2 * s, s * 0.8, 0.2);
  }
  function hud(items, right) {
    const fs = clamp(W / 32, 11.5, 17); g.font = '800 ' + fs + 'px system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif'; g.textBaseline = 'middle';
    const pad = 7 * u; let x = 6;
    for (const [txt, col] of items) { const w = g.measureText(txt).width + pad * 2; rr(x, 6, w, fs + 10, (fs + 10) / 2, 'rgba(255,255,255,.88)'); g.fillStyle = col || '#14181d'; g.textAlign = 'left'; g.fillText(txt, x + pad, 6 + (fs + 10) / 2 + 0.5); x += w + 5; }
    x = W - 6;
    for (const [txt, col] of right) { const w = g.measureText(txt).width + pad * 2; rr(x - w, 6, w, fs + 10, (fs + 10) / 2, 'rgba(255,255,255,.88)'); g.fillStyle = col || '#14181d'; g.textAlign = 'left'; g.fillText(txt, x - w + pad, 6 + (fs + 10) / 2 + 0.5); x -= w + 5; }
  }
  function panel(title, lines, col) {
    const maxW = W - 28; let fs = clamp(W / 22, 15, 26), fs2 = clamp(W / 36, 11.5, 15);
    const F = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
    g.font = '900 ' + fs + 'px ' + F; while (g.measureText(title).width > maxW - 24 && fs > 11) { fs -= 1; g.font = '900 ' + fs + 'px ' + F; }
    g.font = '700 ' + fs2 + 'px ' + F; while (lines.some(l => g.measureText(l).width > maxW - 24) && fs2 > 9) { fs2 -= 0.5; g.font = '700 ' + fs2 + 'px ' + F; }
    let bw = 0; for (const l of lines) bw = Math.max(bw, g.measureText(l).width); g.font = '900 ' + fs + 'px ' + F; bw = Math.min(maxW, Math.max(bw, g.measureText(title).width) + 32);
    const bh = fs + 22 + lines.length * (fs2 * 1.55), bx = (W - bw) / 2, by = H * 0.4 - bh / 2;
    g.fillStyle = 'rgba(20,24,29,.28)'; g.fillRect(0, 0, W, H); rr(bx, by, bw, bh, 14, 'rgba(255,255,255,.95)');
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = col || '#92400e'; g.fillText(title, W / 2, by + 12 + fs / 2);
    g.font = '700 ' + fs2 + 'px ' + F; g.fillStyle = '#2a3038'; lines.forEach((l, i) => g.fillText(l, W / 2, by + fs + 18 + fs2 * 0.6 + i * fs2 * 1.55));
  }
  function fxDraw() {
    const gy = GY();
    for (const f of FX) {
      const a = clamp(f.life / f.max, 0, 1), x = X(f.x) + (f.ox || 0), y = gy + f.y;
      if (f.k === 'txt') { const fs = clamp(W / 30, 12, 19); g.font = '900 ' + fs + 'px system-ui,sans-serif'; g.textBaseline = 'middle'; const w = g.measureText(f.text).width, tx = clamp(x, w / 2 + 6, W - w / 2 - 6); g.textAlign = 'center'; g.globalAlpha = a; g.lineWidth = 4; g.strokeStyle = '#fff'; g.strokeText(f.text, tx, y); g.fillStyle = f.col; g.fillText(f.text, tx, y); g.globalAlpha = 1; }
      else if (f.k === 'dust') { g.globalAlpha = a * 0.6; ell(x, y, (5 - a * 2) * u, (4 - a * 2) * u, '#e9dcc0'); g.globalAlpha = 1; }
      else { g.globalAlpha = a; ell(x, y, 3 * u, 3 * u, '#f7c948'); g.globalAlpha = 1; }
    }
  }
  function fxStep(dt) { for (const f of FX) { f.life -= dt; f.y += (f.vy || 0) * dt * u; f.ox = (f.ox || 0) + (f.vx || 0) * dt * u; } for (let i = FX.length - 1; i >= 0; i--) if (FX[i].life <= 0) FX.splice(i, 1); for (const f of FOOT) f.life -= dt; while (FOOT.length && FOOT[0].life <= 0) FOOT.shift(); if (st.shake > 0) st.shake = Math.max(0, st.shake - dt); }

  function drawNusumu() {
    const S = K.ST[st.stage - 1], gy = GY(), h = st.hero;
    background(PAL[(st.stage - 1) % PAL.length]);
    for (const f of FOOT) { g.globalAlpha = clamp(f.life / 2.4, 0, 1) * 0.35; ell(X(f.x), gy + 3 * u, 3 * u, 1.6 * u, '#3a5a2a'); g.globalAlpha = 1; }
    home(st.got);
    for (const b of S.bush) bush(b[0], b[1], false);
    const heads = [];
    if (S.par > 1) { const p = st.parents[1]; heads[1] = parent(X(0.72), gy - 20 * u, u * 0.82, p.turn, st.phase === 'caught' ? 'look' : p.state, st.vt, 1); }
    nestDraw(X(K.X_NEST), st.nest, 0);
    { const p = st.parents[0]; heads[0] = parent(X(K.X_NEST) + 14 * u, gy - 8 * u, u, p.turn, st.phase === 'caught' ? 'look' : p.state, st.vt, 0); }
    st.parents.forEach((p, i) => cone(heads[i].hx, heads[i].hy, -1, p.turn));
    hero(h, st.phase === 'caught');
    for (const b of S.bush) bush(b[0], b[1], true);
    st.parents.forEach((p, i) => {
      if (st.phase === 'caught') { if (i === st.caughtBy) mark(heads[i].hx, heads[i].hy - 30 * u, '！', '#e5484d', RM ? 0 : Math.abs(Math.sin(st.vt * 10))); }
      else if (p.state === 'warn') mark(heads[i].hx, heads[i].hy - 28 * u, '？', '#d97706', RM ? 0 : p.t / S.warn);
      else if (p.state === 'look') mark(heads[i].hx, heads[i].hy - 28 * u, '👀', '#14181d', 0);
    });
    fxDraw();
    if (st.phase === 'play' && h.hidden && h.x > K.X_HOME + K.HOME_SAFE) { const fs = clamp(W / 34, 11, 15); g.font = '800 ' + fs + 'px system-ui,sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineWidth = 3; g.strokeStyle = '#fff'; g.strokeText('かくれている', X(h.x), gy - 58 * u); g.fillStyle = '#16703a'; g.fillText('かくれている', X(h.x), gy - 58 * u); }
    hud([['ステージ' + st.stage + '/' + NST], ['♥'.repeat(Math.max(0, st.hearts)) + '♡'.repeat(K.HEARTS - Math.max(0, st.hearts)), '#e5484d']], [['★' + st.score + '点'], ['卵 ' + st.got + '/' + S.eggs, '#92400e']]);
    if (st.phase === 'idle') panel('たまごどろぼうゲーム', ['おしている間だけ進む。「？」が出たら、はなす。', '▶ スタート（ステージ' + st.stage + '）']);
    else if (st.phase === 'clear') panel('ステージ' + st.stage + ' クリア！', ['合計 ' + st.score + '点（ハート ' + st.hearts + ' こ ×' + K.HEART_PT + '点をふくむ）', '▶ つぎのステージへ'], '#16703a');
    else if (st.phase === 'allclear') panel('全ステージ クリア！', ['合計 ' + st.score + '点（設定・めやす）', '「まもる」で、親の立場もためそう'], '#16703a');
    else if (st.phase === 'over') panel('また こんど！', ['ハートがなくなりました。', '▶ もういちど（ステージ' + st.stage + '）'], '#b91c1c');
  }
  function drawMamoru() {
    const m = st.m, gy = GY(); background(PAL[1]);
    nestDraw(X(0.5), m.eggs, 0);
    const hd = parent(X(0.5), gy - 8 * u, u, m.turn, 'look', st.vt, 0);
    cone(hd.hx, hd.hy, m.turn > 0.5 ? -1 : 1, st.phase === 'play' ? 1 : 0.4);
    for (const q of m.th) {
      const x = X(0.5 + q.side * (0.08 + q.d * 0.46)), dir = q.flee ? q.side : -q.side;
      if (q.kind === 0) snake(x, gy + 4 * u, dir, q, u); else critter(x, gy + 4 * u, dir, q, u);
      if (!q.flee && q.stare > 0) { const k = clamp(q.stare / K.M_STARE, 0, 1); g.strokeStyle = '#2f6fed'; g.lineWidth = 3 * u; g.beginPath(); g.arc(x, gy - 34 * u, 8 * u, -1.57, -1.57 + 6.2832 * k); g.stroke(); mark(x, gy - 34 * u, '！', '#2f6fed', -1.2); }
    }
    fxDraw();
    hud([['のこり ' + Math.max(0, Math.ceil(K.M_T - st.t)) + '秒'], ['卵 ' + m.eggs + '/' + K.M_EGGS, '#92400e']], [['追いはらった ' + m.blocked + '回', '#1d4fc4']]);
    if (st.phase === 'idle') panel('まもる（親鳥になる）', ['左・右をタップして、そちらを向く。', '見つめると、動物はにげていく。▶ スタート'], '#1d4fc4');
    else if (st.phase === 'mdone') panel(m.eggs > 0 ? '守りきった！' : 'ざんねん…', ['卵 ' + m.eggs + 'こ・追いはらった ' + m.blocked + '回', st.mScore + '点（設定・めやす） ▶ もういちど'], m.eggs > 0 ? '#16703a' : '#b91c1c');
  }
  function draw() {
    g.save(); g.clearRect(0, 0, W, H);
    if (st.shake > 0) g.translate(Math.sin(st.vt * 70) * 4 * st.shake * u, Math.cos(st.vt * 55) * 3 * st.shake * u);
    if (st.mode === 'nusumu') drawNusumu(); else drawMamoru();
    g.restore();
  }

  // ---------- 画面の部品 ----------
  function setPhase(p) { st.phase = p; st.phaseAt = performance.now(); ui(); }
  const playing = () => st.phase === 'play' || st.phase === 'caught';
  function holdUi() { $('tdHold').classList.toggle('dn', st.hold); }
  function setHold(v) { v = !!v && st.mode === 'nusumu' && st.phase === 'play'; if (st.hold !== v) { st.hold = v; holdUi(); } }
  function ui() {
    const nu = st.mode === 'nusumu', p = st.phase;
    $('tdMode0').classList.toggle('on', nu); $('tdMode0').setAttribute('aria-pressed', nu); $('tdMode1').classList.toggle('on', !nu); $('tdMode1').setAttribute('aria-pressed', !nu);
    $('tdMode0').disabled = $('tdMode1').disabled = playing();
    for (const b of $('tdStages').querySelectorAll('button')) { const on = +b.dataset.s === st.sel; b.classList.toggle('on', on && nu); b.setAttribute('aria-pressed', on && nu); b.disabled = !nu || playing(); }
    $('tdHold').hidden = !nu; $('tdL').hidden = $('tdR').hidden = nu; $('tdHold').disabled = !(nu && p === 'play'); $('tdL').disabled = $('tdR').disabled = !(!nu && p === 'play');
    $('tdGo').disabled = playing(); $('tdStop').disabled = !playing();
    $('tdGo').textContent = p === 'clear' ? '▶ つぎのステージへ（' + (st.stage + 1) + '/' + NST + '）' : p === 'over' ? '▶ もういちど（ステージ' + st.stage + '）' : p === 'allclear' ? '▶ ステージ1から' : p === 'mdone' ? '▶ もういちど' : nu ? '▶ スタート（ステージ' + st.sel + '）' : '▶ スタート';
    $('tdSnd').textContent = st.snd ? '🔊 音：オン' : '🔇 音：オフ'; $('tdSnd').setAttribute('aria-pressed', st.snd);
    $('tdHow').innerHTML = nu ? '👆 <b>おしている間だけ進みます</b>。親の頭がゆれて「？」が出たら、ふり向く合図。すぐに指をはなしましょう（パソコンは、スペースキーでも進めます）。'
      : '👆 絵の<b>左がわ・右がわをタップ</b>すると、親鳥がそちらを向きます。見つめた動物は止まり、' + K.M_STARE + '秒でにげていきます（パソコンは、← → キーでも向きを変えられます）。';
    cv.style.touchAction = playing() ? 'none' : 'pan-y';
    cv.setAttribute('aria-label', nu ? 'ゲームの画面。左にすみか、右に卵のある巣と親がいます。おしている間だけ、小さな恐竜が進みます' : 'ゲームの画面。まん中に巣と親鳥がいて、左右から動物が近づきます。左右をタップして、親鳥の向きを変えます');
  }
  function table() {
    const b = st.best, m = st.mBest;
    $('tdTable').innerHTML = '<tbody><tr><td>🥚 はこぶ：いちばん進んだステージ</td><td class="n">' + (b.stage ? 'ステージ' + b.stage + ' クリア' : '—') + '</td></tr>'
      + '<tr><td>🥚 はこぶ：いちばん高い点</td><td class="n">' + (b.stage ? b.score + '点' : '—') + '</td></tr>'
      + '<tr><td>🪺 まもる：いちばん高い点</td><td class="n">' + (m ? m.score + '点（卵' + m.eggs + 'こ・' + m.blocked + '回）' : '—') + '</td></tr></tbody>';
  }
  function setMode(mo) { if (playing()) return; st.mode = mo; if (mo === 'nusumu') setupStage(st.sel); else setupMamoru(); setPhase('idle'); say(mo === 'nusumu' ? '「スタート」をおすと、はじまります。' : '親鳥になって、巣を守ります。「スタート」をおすと、はじまります。'); }
  function setSel(n) { if (playing() || st.mode !== 'nusumu') return; st.sel = n; setupStage(n); setPhase('idle'); say('ステージ' + n + 'をえらびました。「スタート」をおすと、はじまります。'); }
  function next(seed) {
    if (playing()) return;
    if (st.mode === 'mamoru') { startMamoru(seed); return; }
    const p = st.phase;
    if (p === 'clear') startStage(st.stage + 1, seed, st.score); else if (p === 'over') startStage(st.stage, seed, st.base); else if (p === 'allclear') startStage(1, seed, 0); else startStage(st.sel, seed, 0);
  }
  function stop() { if (!playing()) return; st.hold = false; holdUi(); if (st.mode === 'nusumu') { setupStage(st.sel); st.score = 0; st.base = 0; } else setupMamoru(); setPhase('idle'); say('やめました。「スタート」で、もういちど遊べます。'); }

  { const box = $('tdStages'); for (let i = 1; i <= NST; i++) { const b = document.createElement('button'); b.type = 'button'; b.dataset.s = i; b.textContent = i; b.setAttribute('aria-label', 'ステージ' + i); b.addEventListener('click', () => setSel(i)); box.appendChild(b); } }
  $('tdMode0').addEventListener('click', () => setMode('nusumu')); $('tdMode1').addEventListener('click', () => setMode('mamoru'));
  $('tdGo').addEventListener('click', () => next()); $('tdStop').addEventListener('click', stop);
  $('tdSnd').addEventListener('click', () => { st.snd = !st.snd; if (st.snd && !AC) { try { AC = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { st.snd = false; } } if (AC && AC.state === 'suspended') AC.resume(); ui(); beep(660, 0.1); });
  $('tdL').addEventListener('click', () => setFace(-1)); $('tdR').addEventListener('click', () => setFace(1));
  // おしている間だけ進む（ボタン・絵のどちらでも）
  function bindHold(el, isCanvas) {
    el.addEventListener('pointerdown', e => {
      if (st.phase !== 'play') return; e.preventDefault(); try { el.setPointerCapture(e.pointerId); } catch (er) {}
      if (st.mode === 'nusumu') setHold(true); else if (isCanvas) { const r = cv.getBoundingClientRect(); setFace(e.clientX - r.left < r.width / 2 ? -1 : 1); }
    });
    for (const ev of ['pointerup', 'pointercancel', 'lostpointercapture']) el.addEventListener(ev, () => setHold(false));
    el.addEventListener('contextmenu', e => e.preventDefault());
  }
  bindHold(cv, true); bindHold($('tdHold'), false);
  cv.addEventListener('click', () => { if (!playing() && performance.now() - st.phaseAt > 700) next(); });
  let keyHold = false;
  document.addEventListener('keydown', e => {
    const tg = e.target, tag = tg && tg.tagName; if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
    if (st.phase !== 'play') return;
    if (st.mode === 'nusumu' && (e.code === 'Space' || e.key === 'ArrowRight' || e.key === 'ArrowLeft')) { e.preventDefault(); keyHold = true; setHold(true); }
    else if (st.mode === 'mamoru' && (e.key === 'ArrowLeft' || e.key === 'ArrowRight')) { e.preventDefault(); setFace(e.key === 'ArrowLeft' ? -1 : 1); }
  });
  document.addEventListener('keyup', e => { if (keyHold && (e.code === 'Space' || e.key === 'ArrowRight' || e.key === 'ArrowLeft')) { keyHold = false; setHold(false); } });
  window.addEventListener('blur', () => { keyHold = false; setHold(false); });
  document.addEventListener('visibilitychange', () => { if (document.hidden) { keyHold = false; setHold(false); } });

  // ---------- シェア ----------
  const shareText = () => (st.mBest && st.mode === 'mamoru' ? '親鳥になって、卵を' + st.mBest.eggs + 'こ守りました（' + st.mBest.score + '点）。' : st.best.stage ? 'ステージ' + st.best.stage + 'までクリア（' + st.best.score + '点）。' : '')
    + '親がふり向く前に、卵をはこべ。カッコウの托卵と、恐竜オヴィラプトルの本当の話つき｜たまごどろぼうゲーム';
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const ur = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(ur) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- ループ ----------
  let last = 0, raf = 0;
  function frame(ts) { const dt = Math.min(0.05, (ts - last) / 1000 || 0); last = ts; st.vt += dt; if (!st.manual) update(dt); fxStep(dt); draw(); raf = requestAnimationFrame(frame); }
  let rz = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { resize(); draw(); }, 120); });
  if (window.ResizeObserver) new ResizeObserver(() => { resize(); draw(); }).observe(cv);
  resize(); setupStage(1); table(); ui(); draw(); raf = requestAnimationFrame(frame);

  // ---------- テスト用 ----------
  function sim(sec, dt) { dt = dt || 1 / 60; const n = Math.round(sec / dt); for (let i = 0; i < n; i++) update(dt); draw(); }
  window.__t = {
    K, judge, stagePts, mamoruPts, hiddenAt,
    manual(v) { st.manual = !!v; return this.s; },
    setMode(m) { setMode(m); return this.s; }, select(n) { setSel(n); return this.s; },
    start(n, seed) { if (playing()) stop(); if (st.mode !== 'nusumu') setMode('nusumu'); st.phase = 'idle'; st.sel = n || 1; st.manual = true; startStage(st.sel, seed === undefined ? 1 : seed, 0); return this.s; },
    startMamoru(seed) { if (playing()) stop(); st.manual = true; st.mode = 'mamoru'; startMamoru(seed === undefined ? 1 : seed); return this.s; },
    next(seed) { next(seed); return this.s; }, stop() { stop(); return this.s; },
    hold(v) { setHold(v); return this.s; }, face(d) { setFace(d); return this.s; },
    step(sec, dt) { sim(sec, dt); return this.s; },
    // 親 i を、すぐに「こちらを見ている」／「向こうを向いている」にする
    forceLook(i, on) { const p = st.parents[i || 0]; if (!p) return null; p.state = on ? 'look' : 'away'; p.t = on ? K.GRACE : 0; p.T = 99; return this.s; },
    // はこぶ：見つからない歩き方（全員が向こうを向いているとき、または草むらの中だけ進む）で、いまのステージを最後まで進める
    auto(maxSec) { const dt = 1 / 60; let n = Math.round((maxSec || 400) / dt); while (n-- > 0 && playing()) { if (st.phase === 'play') { const h = st.hero, v = h.carry ? K.V_CARRY : K.V_WALK, nx = clamp(h.x + h.dir * v * dt, K.X_HOME, K.X_REACH); const safe = st.parents.every(p => p.state === 'away' && p.T - p.t > dt * 2); st.hold = safe || (hiddenAt(h.x, st.stage) && hiddenAt(nx, st.stage)); } update(dt); } st.hold = false; holdUi(); draw(); return this.s; },
    // まもる：いちばん近い動物のほうを向きつづける
    autoMamoru() { const dt = 1 / 60; let n = Math.round((K.M_T + 5) / dt); while (n-- > 0 && st.phase === 'play') { let best = null; for (const q of st.m.th) if (!q.flee && (!best || q.d < best.d)) best = q; if (best) st.m.face = best.side; update(dt); } draw(); return this.s; },
    get s() { const h = st.hero, m = st.m; return { mode: st.mode, phase: st.phase, stage: st.stage, sel: st.sel, t: +st.t.toFixed(2), hold: st.hold, score: st.score, hearts: st.hearts, got: st.got, nest: st.nest, caughtN: st.caughtN,
      hero: { x: +h.x.toFixed(3), dir: h.dir, carry: h.carry, moving: h.moving, hidden: h.hidden }, parents: st.parents.map(p => ({ state: p.state, t: +p.t.toFixed(2), T: +p.T.toFixed(2) })),
      best: Object.assign({}, st.best), mBest: st.mBest ? Object.assign({}, st.mBest) : null, m: st.mode === 'mamoru' && m ? { eggs: m.eggs, face: m.face, blocked: m.blocked, lost: m.lost, th: m.th.length } : null, mScore: st.mScore,
      go: $('tdGo').textContent, stat: $('tdStat').textContent, share: shareText(), W: Math.round(W), H: Math.round(H), fx: FX.length, running: !!raf, manual: st.manual, reducedMotion: RM }; },
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


def build():
    url = f"{BASE}/sims/{SLUG}/"
    og_t = OG_T.replace("\n", "｜")
    ld_app = {"@context": "https://schema.org", "@type": "WebApplication", "name": NAME, "url": url, "description": DESC,
              "applicationCategory": "GameApplication", "operatingSystem": "Any", "inLanguage": "ja", "isAccessibleForFree": True,
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"}}
    ld_bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "ホーム", "item": BASE + "/"}, {"@type": "ListItem", "position": 2, "name": NAME, "item": url}]}
    ld_faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a_}} for q, a_ in FAQ]}
    for s, _, _ in REL:
        assert os.path.isfile(os.path.join(ROOT, "sims", s, "index.html")), f"関連リンク先がありません: {s}"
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
    <p class="lead">{esc(LEAD)}</p>
    <p class="td-note" style="font-weight:400">{esc(NOTE)}</p>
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
    print(f"  ステージ{NST}・卵合計{EGGS_ALL}・最高点 {MAX_PTS} 合計{MAX_ALL}")
