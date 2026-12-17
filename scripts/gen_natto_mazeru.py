# -*- coding: utf-8 -*-
"""納豆まぜまぜシミュレーター（2026-12-17・リクエスト「納豆を混ぜるだけのゲーム」）
   sims/natto-mazeru/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_natto_mazeru.py
   器の納豆を指でぐるぐるなぞって混ぜるだけ。回した角度を足し算して回数を数え、糸・泡・ねばりが Canvas で育つ。
   ねばり・泡・糸ののびの計算は、このページで決めた設定（めやす）。成分やアンケートの数字は REFS の出どころのもの。
   数字はこのファイルの定数 K から計算して、本文と JS の両方に入れる。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "natto-mazeru"
NAME = "納豆まぜまぜシミュレーター"
CAT = "あそぶ・実験"
TITLE = "納豆まぜまぜシミュレーター｜指でぐるぐる、糸と泡を育てる・10秒で何回まぜられる？｜シミュラボ"
DESC = ("器の納豆を指でぐるぐるなぞって混ぜるだけの無料ゲーム。まぜた回数を数え、のびる糸・白い泡・ねばりが育っていきます。"
        "10秒で何回まぜられるかの計測、たれを先に入れるか後に入れるかのくらべっこつき。"
        "ねばねばの正体（ポリグルタミン酸とフラクタン）と、まぜると何が変わると言われているかを、出典つきでやさしく解説します。")
OG_T = "納豆まぜまぜ\nシミュレーター"
OG_D = "指でぐるぐる、まぜるだけ。糸がのびて、泡で白くなっていく。10秒で何回まぜられる？ねばねばの正体の解説つき。"
H1 = "納豆まぜまぜ<br>シミュレーター"
LEAD = ("器の中を、指（またはマウス）でぐるぐるなぞってください。おはしが動いて、納豆がまざります。"
        "まぜるほど、糸がふえて長くのび、泡で白くふんわりしていきます。10秒で何回まぜられるかも、はかれます。")
NOTE = ("💌 このシミュレーターは、「納豆を混ぜるだけのゲーム」というリクエストにこたえて作りました。"
        "ねばねばの成分や、まぜ方についての説明は、納豆メーカーの公式ページ・全国納豆協同組合連合会のページなどで確かめた内容です。"
        "糸ののび方・泡のふえ方・ねばりの数字は、ゲーム用に決めた設定（めやす）で、本物の納豆を測った数字ではありません（くわしくは下の解説と参考資料）。")

# ---------- 定数（すべて、このページで決めた設定。出どころのある数字は SRC のほう） ----------
K = dict(
    TS=58,          # 設定：ねばりがふえる速さ。ねばり＝1−exp(−ねばり用の回数÷TS)
    TA=135,         # 設定：泡がふえる速さ。泡＝1−exp(−まぜた回数÷TA)
    RT=0.7,         # 設定：たれが入っているとき、1回まぜてふえる「ねばり用の回数」（たれなしは1）
    LMAX=60,        # 設定：糸ののびの上限 cm（絵とめやす表示だけに使う）
    LP=1.4,         # 設定：糸ののび＝LMAX×ねばり^LP
    CR0=400,        # 設定：これより多くまぜると、つぶの形が少しずつくずれる絵にする
    CRT=600,        # 設定：くずれ方＝1−exp(−(回数−CR0)÷CRT)
    CH=10,          # 10秒チャレンジの長さ（秒）
    AUTO=2.4,       # 設定：「じどうでまぜる」の速さ（1秒あたりの回数）
    RMIN=0.14,      # 設定：器のまん中に近すぎる所（半径の何倍か）は角度を数えない
    DMAX=2.0,       # 設定：1回の動きでこれより大きい角度（ラジアン）は、とびとして数えない
    REV=0.6,        # 設定：ぎゃく向きにこの角度（ラジアン）より多く回したら、向きを変えたとみなす
    TH0=4, TH1=80,  # 設定：同時に出る糸の本数の上限＝TH0＋TH1×ねばり
    NB=42,          # 設定：豆のつぶの数（絵）
    MS=[10, 30, 50, 100, 200, 400, 1000],   # 節目（ゲームの演出。30＝アンケートで一番多い「20〜30回」、200・400＝味覚センサーの記事に出てくる回数）
)
# 出どころのある数字（REFS を見て確かめたもの）
SRC = dict(
    PGA_N="5万個近く",     # グルタミン酸が一列につながる数（メーカーの公式ページ）
    LONG_M=20,             # ネバネバが切れなかった実験の長さ m 以上（同）
    Q_BEFORE=64, Q_AFTER=24, Q_NONE=7,           # アンケート100人：たれを入れるタイミング（%）
    C_2030=41, C_TARE=27, C_4050=12, C_100=7,    # アンケート100人：まぜる回数（%）
)


def S_of(neff): return 1 - math.exp(-neff / K["TS"])
def A_of(n): return 1 - math.exp(-n / K["TA"])
def L_of(s): return K["LMAX"] * s ** K["LP"]
def pct(v): return f"{v * 100:.0f}"


def growth_table():
    rows = ""
    for n in (10, 30, 50, 100, 200, 400):
        s0, s1 = S_of(n), S_of(n * K["RT"])
        rows += (f"<tr><td>{n}回</td><td>{pct(s0)}%</td><td>{pct(s1)}%</td><td>{pct(A_of(n))}%</td><td>約{L_of(s0):.0f}cm</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>まぜた回数</th><th>ねばり（たれなし・たれは後）</th><th>ねばり（たれが先）</th><th>泡</th><th>糸ののび（たれなし）</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def claim_table():
    rows = [
        ("納豆メーカーの「よくある質問」（2社）",
         "まぜる回数で栄養価が大きく変わることはなかった。栄養価やうまみ成分は、まぜる回数のえいきょうを受けないと言われている。まぜると、ねばりが空気をふくんで、ふんわり・まろやかな口あたりになる。",
         "回数のおすすめは、書かれていない（お好みで）。"),
        ("ニュースサイトの連載記事（2014年6月）",
         "味覚センサーという機械で測ったところ、400回より多くまぜても、うまみはふえなかった。多くの人が味のちがいを感じられるのは200回まで。たれは、まぜた後に入れたほうが、うまみが多かった、と書かれている。",
         "グラフはあるが、くわしい数字や測り方は記事に書かれていない。「◯倍」という数字も出ていない。"),
        ("三重県伊賀市のサイトにある研究発表のスライド「納豆の追究」",
         "50・100・150・200・250回まぜて、糸の部分のグルタミン酸のこさを調べた。どの道具でも150〜200回くらいがいちばん高く、250回では下がった。",
         "回数は250回まで。小さな実験なので、いつもこうなるとは言えない。"),
    ]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return ('<div class="tbl-scroll"><table><thead><tr><th>出どころ</th><th>書かれていること</th><th>気をつけること</th></tr></thead>'
            f"<tbody>{body}</tbody></table></div>")


def const_table():
    rows = [
        ("グルタミン酸がつながる数", SRC["PGA_N"], "メーカーの公式ページ"),
        ("ネバネバが切れなかった実験", f"{SRC['LONG_M']}m以上", "メーカーの公式ページ"),
        ("たれを入れるタイミング（100人）", f"まぜる前 {SRC['Q_BEFORE']}%／まぜた後 {SRC['Q_AFTER']}%／たれは使わない {SRC['Q_NONE']}%", "メーカーのアンケート"),
        ("まぜる回数（100人）", f"20〜30回ぐらい {SRC['C_2030']}%／たれがまざるていど {SRC['C_TARE']}%／40〜50回ほど {SRC['C_4050']}%／100回以上 {SRC['C_100']}%", "メーカーのアンケート"),
        ("ねばりの計算", f"1−exp(−ねばり用の回数÷{K['TS']})", "設定（めやす）"),
        ("泡の計算", f"1−exp(−まぜた回数÷{K['TA']})", "設定（めやす）"),
        ("たれが入っているときのねばりののび", f"1回につき{K['RT']}回ぶん", "設定（めやす）"),
        ("糸ののび", f"{K['LMAX']}cm×ねばりの{K['LP']}乗", "設定（めやす）"),
        ("つぶがくずれはじめる回数（絵）", f"{K['CR0']}回から少しずつ", "設定（めやす）"),
        ("じどうでまぜる速さ", f"1秒に{K['AUTO']}回", "設定（めやす）"),
        ("節目の演出", "・".join(str(m) for m in K["MS"]) + "回", "ゲームの演出"),
    ]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return f'<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>数字</th><th>出どころ</th></tr></thead><tbody>{body}</tbody></table></div>'


def chain_svg():
    beads = "".join(f'<circle cx="{38 + i * 30}" cy="{46 + (8 if i % 2 else -8)}" r="12" fill="#f4c26b" stroke="#a8691c" stroke-width="2"/>'
                    f'<text x="{38 + i * 30}" y="{50 + (8 if i % 2 else -8)}" font-size="9" text-anchor="middle" fill="#5b3a12" font-weight="700">グ</text>' for i in range(10))
    return ('<figure style="margin:14px 0"><svg viewBox="0 0 360 120" role="img" aria-label="グルタミン酸の玉が、くさりのように長くつながって、ポリグルタミン酸になる図" '
            'style="width:100%;max-width:520px;height:auto;display:block;margin:0 auto;background:#fff8ea;border-radius:12px">'
            '<path d="M38 38 L68 54 L98 38 L128 54 L158 38 L188 54 L218 38 L248 54 L278 38 L308 54" fill="none" stroke="#a8691c" stroke-width="3"/>'
            f'{beads}<text x="336" y="50" font-size="16" fill="#a8691c" font-weight="700">…</text>'
            '<text x="180" y="98" font-size="12.5" text-anchor="middle" fill="#5b3a12" font-weight="700">グルタミン酸（グ）が長くつながる ＝ ポリグルタミン酸</text>'
            '</svg><figcaption style="font-size:12.5px;color:var(--ink-2);text-align:center;margin-top:6px">図：ねばねばの糸のもと。玉の1つ1つがグルタミン酸です（絵は10個だけですが、本当はずっと長くつながります）。</figcaption></figure>')


FAQ = [
    ("納豆のねばねばの正体は、何ですか？",
     "納豆菌が作る「ポリグルタミン酸」と、「フラクタン」という糖のなかまが、からみあったものです。"
     "ポリグルタミン酸は、こんぶのうまみ成分としても知られるグルタミン酸が、くさりのように長くつながったものです。フラクタンには味はなく、ねばねばを安定させる役目があると説明されています。"),
    ("納豆は、何回まぜるのがいちばんおいしいですか？",
     "「この回数が正解」という決まりは見つかりませんでした。納豆メーカーの「よくある質問」では、栄養価やうまみ成分は、まぜる回数のえいきょうを受けないと言われている、と説明されています。"
     "まぜると、ねばりが空気をふくんで、ふんわり・まろやかな口あたりになるので、好みの回数でまぜるのがよさそうです。"),
    ("「400回まぜるとうまみがふえる」という話は、本当ですか？",
     "味覚センサーという機械で測って「400回より多くまぜても、うまみはふえなかった」と書いたニュースサイトの記事（2014年）があります。"
     "ただし、くわしい数字や測り方は記事に書かれていません。メーカーは「うまみ成分は回数のえいきょうを受けないと言われている」と説明しています。"
     "「◯回まぜると◯倍」という数字は、出どころを確かめられなかったので、このページには書いていません。"),
    ("たれは、まぜる前とまぜた後、どちらに入れるのがよいですか？",
     f"はっきりした答えは見つかりませんでした。メーカーが100人に聞いたアンケートでは、「まぜる前に入れる」が{SRC['Q_BEFORE']}%、「まぜてから入れる」が{SRC['Q_AFTER']}%でした。"
     "「たれの酸味や塩分でねばりがおさえられるので、先にねばらせてから入れるとよい」と言う人もいますが、「たれの糖分はねばりを強める」という説明もあり、そのメーカーにもデータはないそうです。好みでえらんでよさそうです。"),
    ("まぜると、どうして白くなるのですか？",
     "まぜると、ねばねばの中に空気の小さな泡がたくさん入ります。メーカーの説明でも「ねばりが空気をふくむ」と書かれています。"
     "小さな泡がたくさんあると、光がいろいろな向きにはね返るので、白っぽく見えます。せっけんの泡や、あわ立てた卵白が白く見えるのと同じ理由です。"),
    ("回数は、どうやって数えていますか？",
     "器のまん中から見た、指の「角度」の変化を足し算しています。合計が360度になるたびに、1回と数えます。"
     "小さく回しても大きく回しても、1周は1回です。行ったり来たりするだけの小さな動きは数えません。時計回りでも反時計回りでも数えます。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "成分の説明やアンケートの数字は、参考資料で確かめたものです。いっぽう、ねばり・泡・糸ののびの数字と、たれによるちがいは、ゲーム用に決めた設定（めやす）です。"
     "本物の納豆は、豆の種類・温度・発酵のぐあい・たれの中身で変わります。ぜひ本物の納豆でも、くらべてみてください。"),
]
REL = [("click-cps", "🖱️", "クリック連打速度テスト（CPS）"), ("coffee-milk", "☕", "コーヒーにミルクを落とすと"),
       ("kouso-hannou-sokudo", "🧪", "酵素の反応速度シミュレーター"), ("mikaku-type", "👅", "味覚タイプ診断"),
       ("kome-mizu", "🍚", "米の水加減 計算"), ("curling-game", "🥌", "カーリングゲーム シミュレーター")]

QUIZ = [
    ("問1　納豆のねばねばの糸のもと「ポリグルタミン酸」は、何がつながってできている？",
     "<b>グルタミン酸</b>。こんぶのうまみ成分としても知られるアミノ酸です。納豆菌が、これを長くつなげます。"),
    ("問2　ねばねばにふくまれる「フラクタン」は、何のなかま？",
     "<b>糖のなかま</b>。味はなく、ねばねばを安定させる役目があると説明されています。"),
    ("問3　納豆をよくまぜると白っぽくなるのは、何が入るから？",
     "<b>空気（小さな泡）</b>。ねばりが空気をふくんで、ふんわり・まろやかな口あたりになります。"),
    ("問4　納豆メーカーの説明では、まぜる回数で栄養価は大きく変わる？",
     "<b>大きくは変わらない</b>。メーカーが確かめたところ、まぜる回数で栄養価が大きく変わることはなかった、と説明されています。"),
    ("問5　このページで、まぜた回数はどうやって数えている？",
     "<b>器のまん中から見た角度を足し算して、360度で1回</b>。だから、小さく回しても大きく回しても、1周は1回です。"),
]

ARTICLE = f"""
<h2>このシミュレーターのしくみ・あそび方</h2>
<ol>
<li><b>ぐるぐるなぞる</b>：器の中を、指やマウスで円をかくようになぞります。おはしが動いて、豆がまざります。時計回りでも反時計回りでも数えます。</li>
<li><b>育つようすを見る</b>：まぜるほど、糸がふえて長くのび、白い泡がふえ、豆がつやつやしてきます。{K['MS'][0]}回・{K['MS'][1]}回・{K['MS'][3]}回・{K['MS'][5]}回などの節目では、お祝いの演出が出ます。</li>
<li><b>糸をのばす</b>：「おはしを持ち上げる」をおすと、糸がどのくらいのびるか（設定のめやす）を見られます。</li>
<li><b>たれを入れる</b>：好きなタイミングで「たれを入れる」をおします。先に入れるか、まぜてから入れるかで、ねばりの育ち方が変わる設定です。</li>
<li><b>10秒チャレンジ</b>：10秒で何回まぜられるかを、はかります。まぜはじめた時からスタートします。</li>
</ol>
<p>指でうまくなぞれないときは、「じどうでまぜる」を使ってください（10秒チャレンジでは使えません）。</p>

<h2>ねばねばの正体は「ポリグルタミン酸」と「フラクタン」</h2>
<p>納豆は、むした大豆に<b>納豆菌</b>（なっとうきん）という小さな生き物をつけて、発酵（はっこう）させた食べ物です。納豆菌は、大豆のたんぱく質を分解しながら、ねばねばを作ります。</p>
<p>納豆メーカーの公式ページによると、ねばねばは2つの成分からできています。</p>
<ul>
<li><b>ポリグルタミン酸</b>：グルタミン酸が、くさりのように長くつながったもの。グルタミン酸は、こんぶにもふくまれる、うまみ成分です。長く糸を引くのは、このくさりのおかげと言われています。</li>
<li><b>フラクタン</b>：糖のなかま。味はありませんが、ねばねばを安定させる役目があります。</li>
</ul>
{chain_svg()}
<p>別のメーカーの公式ページでは、グルタミン酸は一列に<b>{SRC['PGA_N']}</b>もつながっていて、この長い糸がフラクタンとからみあって、ねばねばの糸になると説明されています。ねばねばの糸が<b>{SRC['LONG_M']}m以上</b>のびても切れなかった実験もあるそうです。「ポリ」は「たくさん」という意味の言葉です。</p>

<h2>まぜると、何が変わると言われている？</h2>
<p>納豆メーカー2社の「よくある質問」を読むと、次のように説明されています。</p>
<ul>
<li>まぜると、豆のまわりのねばり成分が集まって<b>空気をふくみ</b>、ふんわり・まろやかな口あたりになる。</li>
<li>まぜる回数で、<b>栄養価が大きく変わることはなかった</b>。</li>
<li>栄養価やうまみ成分は、まぜる回数のえいきょうを<b>受けないと言われている</b>。おいしさは、口あたりの変化による所が大きいようだ。</li>
</ul>
<p>つまり、まぜて変わるのは、おもに「口あたり」です。このシミュレーターで、まぜるほど白い泡がふえていくのは、この「空気をふくむ」ようすを絵にしたものです。</p>

<h2>「◯回まぜるとおいしい」は本当？ 出どころをくらべる</h2>
<p>「納豆は◯回まぜるとおいしい」「うまみが◯倍になる」という話を、聞いたことがあるかもしれません。出どころを調べて、表にしました。</p>
{claim_table()}
<p>読みくらべると、言っていることは同じではありません。測り方や、納豆の種類がちがうと、結果も変わるからです。そこでこのページでは、「◯回でうまみが◯倍」という数字は書かないことにしました。<b>「決まった正解はない。好みの回数でよい」</b>が、今のところ、いちばん正直な答えです。</p>
<p>ゲームの中の節目（{"・".join(str(m) for m in K["MS"])}回）は、お祝いの演出のための数字です。「この回数がおいしい」という意味ではありません。</p>

<h2>たれは先？ 後？</h2>
<p>納豆メーカーが100人に聞いたアンケートでは、「まぜる前にたれを入れる」が<b>{SRC['Q_BEFORE']}%</b>、「まぜてからたれを入れる」が<b>{SRC['Q_AFTER']}%</b>、「たれは使わない」が{SRC['Q_NONE']}%でした。先に入れる人のほうが多いようです。</p>
<p>同じページには、こう書かれています。「たれの酸味や塩分で、ねばりがおさえられるので、ねばらせてから入れるとよい」と言う人がいる。いっぽうで、今のたれには糖分も多く、糖分はねばりを強めるはたらきがある。そして、そのメーカーにもデータはない、とのことです。ニュースサイトの記事（2014年）には、まぜた後に入れたほうがうまみが多かった、と書かれていますが、くわしい数字はのっていません。</p>
<p>そこでこのシミュレーターでは、「たれが入っていると、1回まぜたときのねばりののびが{K['RT']}倍になる」という単純な<b>設定（めやす）</b>にしました。たれを先に入れると、ねばりはゆっくり育ちます。それでも、たくさんまぜれば、差は小さくなります。本物の納豆でどうなるかは、ぜひ自分でためしてみてください。</p>
{growth_table()}
<p>表の数字は、すべてこのページの設定から計算しためやすです。本物の納豆を測った数字ではありません。</p>

<h2>みんなは何回まぜている？</h2>
<p>同じアンケート（100人）では、まぜる回数は「20〜30回ぐらい」が<b>{SRC['C_2030']}%</b>でいちばん多く、「たれがまざるていど」が{SRC['C_TARE']}%、「40〜50回ほど」が{SRC['C_4050']}%、「100回以上」が{SRC['C_100']}%でした。100回以上まぜる人は、少ないようです。ゲームなら、うでがつかれないので、{K['MS'][5]}回でも{K['MS'][6]}回でもまぜられます。</p>

<h2>回数の数え方：角度の足し算</h2>
<p>このゲームは、器のまん中から見た、指の「角度」の変化を足し算しています。合計が360度になるたびに、1回です。だから、小さな円でも大きな円でも、1周は1回。器のまん中に近すぎる所は、角度が大きくとびやすいので、数えていません。向きを変えても数えますが、行ったり来たりするだけの小さな動きは数えません。</p>
<p>10秒チャレンジの結果を10でわると、「1秒あたりの回数」になります。回る速さを表すこの数字は、理科では「回転数」とよばれます。</p>

<h2>使った数字</h2>
{const_table()}

<h2>たしかめクイズ</h2>
<div class="nm-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること（めやす）</h2>
<ul>
<li>ねばり・泡・糸ののびは、まぜた回数だけで決まる式にしています。本物は、豆の種類・温度・発酵のぐあい・時間でも変わります。</li>
<li>まぜる速さや、円の大きさによるちがいは、計算に入れていません。</li>
<li>たれによるちがい（ねばりののびが{K['RT']}倍）は、ゲーム用の設定です。たれの中身（塩分・糖分・水分）によるちがいは入れていません。</li>
<li>糸ののび（上限{K['LMAX']}cm）は、絵とめやすのための数字です。本物の糸は、もっと長くのびることもあります。</li>
<li>{K['CR0']}回をこえると、つぶの形が少しずつくずれる絵になります。これも設定です。</li>
<li>ねぎは、かざりです。ねばりや泡の数字は変わりません。</li>
<li>味・におい・栄養は、計算していません。</li>
</ul>

<h2>まとめ：まぜるのは、ねばねばに空気を入れること</h2>
<p>納豆のねばねばは、納豆菌が作ったポリグルタミン酸とフラクタンです。まぜると、ねばねばが空気をふくんで、ふんわり白くなります。栄養やうまみ成分は、まぜる回数では大きく変わらないと言われていて、「何回が正解」という決まりはありません。上のゲームで気がすむまでまぜたら、本物の納豆でも、回数やたれのタイミングを変えて、口あたりをくらべてみましょう。まぜた納豆は、おいしく食べてくださいね。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "納豆メーカーの公式サイト（こども向けの解説）「ネバネバの正体」 " + a("https://www.takanofoods.co.jp/fun/study/natto_03.html") +
    " （ねばねばは、納豆菌が作るポリグルタミン酸と、糖の一種フラクタンからできている。グルタミン酸はこんぶにもふくまれるうまみ成分。フラクタンに味はなく、ねばねばを安定させる。長く糸を引くのは、ポリグルタミン酸のつながり方のためと言われている）",
    "納豆メーカーの公式サイト「納豆のQ&amp;A（お客様相談室）」 " + a("https://www.takanofoods.co.jp/contact/faq/product/natto_2.html") +
    " （栄養価やうまみ成分は、まぜる回数のえいきょうを受けないと言われている。まぜると、ねばり成分が集まって空気をふくみ、口あたりがまろやかになる）",
    "納豆メーカーの公式サイト「納豆まめ知識」 " + a("https://www.mizkan.co.jp/natto-information/mame/") +
    " （グルタミン酸が一列に5万個近くつながった長い糸が、フラクタンとからみあって、ねばねばの糸になる。20m以上ねばねばが切れなかった実験もある）",
    "納豆メーカーの公式サイト「よくあるご質問：納豆はよく混ぜた方が栄養価が高くなりますか？何回混ぜればいいですか？」 " + a("https://faq.mizkan.co.jp/faq/show/2963?site_domain=default") +
    " （まぜる回数で栄養価が大きく変わることはなかった。まぜると、ねばりが空気をふくんで、ふんわりした食感やまろやかさが感じられる。お好みで）",
    "納豆メーカーの公式サイト「100人に聞いてみた！納豆をかき混ぜるタイミング」 " + a("https://www.yamadafoods.co.jp/kizaminatto/questionnaire/vol-7-100%E4%BA%BA%E3%81%AB%E8%81%9E%E3%81%84%E3%81%A6%E3%81%BF%E3%81%9F%EF%BC%81%E7%B4%8D%E8%B1%86%E3%82%92%E3%81%8B%E3%81%8D%E6%B7%B7%E3%81%9C%E3%82%8B%E3%82%BF%E3%82%A4%E3%83%9F%E3%83%B3%E3%82%B0/") +
    " （100人のアンケート：たれは、まぜる前64%・まぜてから24%・使わない7%。まぜる回数は、20〜30回ぐらい41%・たれがまざるていど27%・40〜50回ほど12%・100回以上7%。たれとねばりの関係については、データがないと書かれている）",
    "全国納豆協同組合連合会 納豆PRセンター「納豆の発酵による機能性：ポリグルタミン酸」 " + a("https://www.natto.or.jp/kenkou/nattokin/nat05.html") +
    " （ポリグルタミン酸は、グルタミン酸がたくさんつながったもので、納豆のねばりと糸のもと）",
    "ITmedia ねとらぼ（2014年6月7日）「納豆は何回混ぜれば一番おいしくなるの？」（連載記事） " + a("https://nlab.itmedia.co.jp/cont/articles/3235479/amp/") +
    " （味覚センサーで測ると、400回より多くまぜてもうまみはふえず、多くの人がちがいを感じられるのは200回まで。たれは、まぜた後に入れたほうがうまみが多かった。くわしい数字と測り方は書かれていない）",
    "三重県伊賀市のサイトで公開されている研究発表のスライド「納豆の追究」 " + a("https://www.city.iga.lg.jp/cmsfiles/contents/0000010/10515/4_nattounotuikyuu.pdf") +
    " （はし・フォーク・スプーン・納豆用の棒で50〜250回まぜ、糸の部分のグルタミン酸のこさを調べた。150〜200回くらいがいちばん高く、250回では下がった）",
    f"ねばりの計算（÷{K['TS']}）、泡の計算（÷{K['TA']}）、たれが入っているときののび（{K['RT']}倍）、糸ののび（上限{K['LMAX']}cm・{K['LP']}乗）、つぶがくずれはじめる回数（{K['CR0']}回）、"
    f"じどうでまぜる速さ（1秒に{K['AUTO']}回）、節目の回数、回数の数え方の細かい決まりは、このページでゲーム用に決めた設定（めやす）です。",
]

STAGE = r"""
<style>
.panel h2.nm-h{margin:24px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.nm-h:first-child{margin-top:0}
#nmWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #c9a56a;background:#ead2a4;max-width:620px;margin:0 auto}
#nmMain{display:block;width:100%;aspect-ratio:1/1;touch-action:none;cursor:grab;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;outline-offset:-3px}
#nmMain:active{cursor:grabbing}
.nm-hud{position:absolute;left:8px;top:8px;font-weight:800;color:#fff;background:rgba(60,32,10,.82);border-radius:12px;padding:6px 12px 7px;line-height:1.25;pointer-events:none;white-space:nowrap}
.nm-hud small{display:block;font-size:11.5px;font-weight:700;opacity:.9}
.nm-hud b{font-size:30px;font-variant-numeric:tabular-nums;letter-spacing:.01em}
.nm-hud span{font-size:13px;margin-left:2px}
.nm-hud i{display:block;font-style:normal;font-size:12px;color:#fde68a;min-height:1.2em}
.nm-ov{position:absolute;right:8px;top:8px;display:flex;gap:6px}
.nm-ov button{border:0;border-radius:999px;background:rgba(60,32,10,.82);color:#fff;font:inherit;font-weight:800;font-size:12.5px;padding:8px 12px;cursor:pointer;min-height:38px}
.nm-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.nm-stat{font-size:13.5px;font-weight:800;color:#5b3a12;background:#fdf1d8;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.7;overflow-wrap:anywhere}
.nm-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.nm-ctrl .btn{width:auto;padding:11px 16px;min-height:46px}
.nm-ctrl .btn:disabled{opacity:.45;cursor:default}
.nm-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.nm-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px;display:inline-flex;align-items:center;gap:6px}
.nm-chips button.on{background:#fdf1d8;border-color:#b8762f;color:#5b3a12}
.nm-chips button:disabled{opacity:.45;cursor:default}
.nm-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;align-self:center}
.nm-badges{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.nm-badges span{font-size:12px;font-weight:800;border-radius:999px;padding:5px 11px;border:1.5px dashed var(--line);color:var(--ink-3);background:#fff;font-variant-numeric:tabular-nums}
.nm-badges span.on{border:1.5px solid #b8762f;background:#fdf1d8;color:#5b3a12}
.nm-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:4px}
.nm-sum div{background:#fdf1d8;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.nm-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.nm-sum b{display:block;font-size:19px;color:#5b3a12;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.nm-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.nm-bar{display:block;height:7px;border-radius:99px;background:#f1dcb0;margin:4px 6px 0;overflow:hidden}
.nm-bar i{display:block;height:100%;width:0;background:#b8762f;border-radius:99px}
.nm-note{font-size:13.5px;color:var(--ink);background:#fdf1d8;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7;overflow-wrap:anywhere}
#nmCmp{display:block;width:100%;aspect-ratio:16/8;border-radius:14px;background:#fffaf0;border:1px solid var(--line)}
.nm-sl{margin-top:10px}
.nm-sl label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:13px}
.nm-sl label b{font-size:13.5px;color:#8a5a1c;font-variant-numeric:tabular-nums;text-align:right}
.nm-sl input[type=range]{width:100%;height:32px;accent-color:#b8762f}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:520px}
.nm-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.nm-quiz summary{cursor:pointer;font-weight:700}
.nm-quiz p{margin:8px 0 2px}
@media (max-width:760px){.nm-sum{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#nmCmp{aspect-ratio:4/3}.nm-ctrl .btn{padding:11px 13px}.nm-sum b{font-size:17px}.nm-hud b{font-size:26px}.nm-ov button{font-size:12px;padding:8px 10px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="nm-h">① 納豆をまぜる</h2>
    <div id="nmWrap">
      <canvas id="nmMain" tabindex="0" aria-label="上から見た器と納豆の絵。指でぐるぐるなぞると、おはしが動いて、糸と泡がふえていきます"></canvas>
      <div class="nm-hud" id="nmHud"><small>まぜた回数</small><b id="nmN">0</b><span>回</span><i id="nmHudS"></i></div>
      <div class="nm-ov"><button type="button" id="nmSnd" aria-pressed="false">🔇 音：オフ</button></div>
    </div>
    <p class="nm-hint">👆 器の中を、指やマウスで<b>ぐるぐる円をかくように</b>なぞります（絵の上では、ページは動きません）。まん中ではなく、少し外がわを回すと数えやすくなります。</p>
    <p class="nm-stat" id="nmStat" aria-live="polite"></p>
    <div class="nm-ctrl">
      <button class="btn btn-primary" id="nmCh" type="button">⏱ 10秒チャレンジ</button>
      <button class="btn btn-ghost" id="nmLift" type="button">🥢 おはしを持ち上げる（糸をのばす）</button>
    </div>
    <div class="nm-chips">
      <span class="nm-lab">入れる</span>
      <button type="button" id="nmTare">🫗 たれを入れる</button>
      <button type="button" id="nmNegi">🌿 ねぎをのせる（かざり）</button>
    </div>
    <div class="nm-chips">
      <span class="nm-lab">そうさ</span>
      <button type="button" id="nmAuto" aria-pressed="false">🤖 じどうでまぜる</button>
      <button type="button" id="nmReset">↺ 新しい納豆にする</button>
    </div>
    <div class="nm-badges" id="nmBadges" aria-label="節目のバッジ"></div>

    <h2 class="nm-h">② いまの納豆（設定のめやす）</h2>
    <div class="nm-sum">
      <div><span>まぜた回数</span><b id="rN">0回</b><small id="rNS">まだまぜていません</small></div>
      <div><span>ねばり</span><b id="rS">0%</b><span class="nm-bar"><i id="rSB"></i></span><small>設定（めやす）</small></div>
      <div><span>泡（白さ）</span><b id="rA">0%</b><span class="nm-bar"><i id="rAB"></i></span><small>設定（めやす）</small></div>
      <div><span>糸ののび</span><b id="rL">約0cm</b><small>設定（めやす）</small></div>
    </div>
    <p class="nm-note" id="nmNote">器の中を、ぐるぐるなぞってみましょう。</p>
    <p class="nm-note" id="nmChNote">⏱ 10秒チャレンジ：まだ、はかっていません。</p>

    <h2 class="nm-h">③ たれは先？ 後？ ねばりの育ち方をくらべる（設定のめやす）</h2>
    <canvas id="nmCmp" aria-label="たれを先に入れたとき、後から入れたとき、入れないときの、ねばりの育ち方をくらべるグラフ"></canvas>
    <div class="nm-sl"><label for="cT"><span>🫗 たれを入れるタイミング</span><b id="cTT"></b></label><input type="range" id="cT" min="0" max="400" step="1" value="30"></div>
    <p class="nm-note" id="cNote"></p>
    <p class="nm-hint">※ このグラフは「たれが入っていると、ねばりがゆっくり育つ」という、このページの<b>設定（めやす）</b>で計算しています。本物の納豆を測った数字ではありません。たれとねばりの関係は、メーカーにもデータがないとされています（下の解説へ）。</p>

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
  const TAU = Math.PI * 2, NB = K.NB;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  let RM = !!(MQ && MQ.matches); if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { RM = e.matches; });
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  const MST = { 10: ['10回！', '糸が出てきた'], 30: ['30回！', 'アンケートで一番多い「20〜30回」をこえた'], 50: ['50回！', '泡がふえてきた'], 100: ['100回！', '白くふんわりしてきた'],
    200: ['200回！', '糸がよくのびる'], 400: ['400回！', 'ねばりは、ほぼいっぱい（設定）'], 1000: ['1000回！', 'まぜ名人。おつかれさま'] };
  let fake = null; const now = () => fake !== null ? fake : performance.now();
  let sd = 20261217; const rnd = () => { sd = (sd * 1664525 + 1013904223) >>> 0; return sd / 4294967296; };
  const cv = $('nmMain');

  // ---------- 状態 ----------
  const st = { turns: 0, neff: 0, tare: false, tareAt: null, negi: false, snd: false, dir: 0, rev: 0, omega: 0, lastA: null, lastFeed: -1e9, auto: false, autoA: 0,
    tip: { x: 0.34, y: -0.12, vx: 0, vy: 0, on: false, tm: 0 }, marks: {}, ch: null, chRes: null, best: 0, lift: null, pour: null, banner: null, th: [], t: 0, half: 0 };
  try { st.best = Math.max(0, parseInt(localStorage.getItem('nm_best') || '0', 10) || 0); } catch (_) {}
  const Sv = () => 1 - Math.exp(-st.neff / K.TS);
  const Av = () => 1 - Math.exp(-st.turns / K.TA);
  const Lv = () => K.LMAX * Math.pow(Sv(), K.LP);
  const Cv = () => st.turns > K.CR0 ? 1 - Math.exp(-(st.turns - K.CR0) / K.CRT) : 0;
  const count = () => Math.floor(st.turns + 1e-9);

  // ---------- 豆・泡・ねぎ（器の半径を1とした座標） ----------
  const beans = [], foam = [], bub = [], negi = [];
  function initBeans() {
    beans.length = 0; let guard = 0;
    while (beans.length < NB && guard++ < 4000) {
      const r = Math.sqrt(rnd()) * 0.64, a = rnd() * TAU, x = r * Math.cos(a), y = r * Math.sin(a), s = 0.098 + rnd() * 0.02;
      let ok = true; for (const b of beans) if (Math.hypot(b.x - x, b.y - y) < (b.s + s) * 0.72) { ok = false; break; }
      if (ok) beans.push({ x, y, vx: 0, vy: 0, s, a: rnd() * TAU, w: 0, k: rnd(), tone: rnd() });
    }
    while (beans.length < NB) { const a = rnd() * TAU, r = rnd() * 0.6; beans.push({ x: r * Math.cos(a), y: r * Math.sin(a), vx: 0, vy: 0, s: 0.105, a: rnd() * TAU, w: 0, k: rnd(), tone: rnd() }); }
  }
  function initDeco() {
    foam.length = bub.length = negi.length = 0;
    for (let i = 0; i < 64; i++) foam.push({ r: Math.sqrt(rnd()) * 0.7, a: rnd() * TAU, s: 0.16 + rnd() * 0.16, k: rnd() });
    for (let i = 0; i < 150; i++) bub.push({ r: Math.sqrt(rnd()) * 0.76, a: rnd() * TAU, s: 0.014 + rnd() * rnd() * 0.042, k: rnd() });
    for (let i = 0; i < 24; i++) negi.push({ r: Math.sqrt(rnd()) * 0.6, a: rnd() * TAU, s: 0.034 + rnd() * 0.016, k: rnd() });
  }
  initBeans(); initDeco();

  // ---------- 糸 ----------
  const maxTh = S => (K.TH0 + S * K.TH1) | 0;
  function spawnThreads(S, tries) {
    const mx = maxTh(S);
    for (let q = 0; q < tries && st.th.length < mx; q++) {
      const i = (Math.random() * NB) | 0, j = (Math.random() * NB) | 0; if (i === j) continue;
      const d = Math.hypot(beans[i].x - beans[j].x, beans[i].y - beans[j].y);
      if (d < 0.34) st.th.push({ i, j, ph: Math.random() * TAU, age: 0, life: 0.9 + 3 * S + Math.random() * 1.5 });
    }
  }
  function spawnTip(S) {
    let nt = 0; for (const t of st.th) if (t.j < 0) nt++;
    if (nt >= 2 + S * 8 || Math.random() > 0.15 + S * 0.5) return;
    const i = (Math.random() * NB) | 0, b = beans[i];
    if (Math.hypot(b.x - st.tip.x, b.y - st.tip.y) < 0.2) st.th.push({ i, j: -1, ph: Math.random() * TAU, age: 0, life: 0.7 + 2.4 * S + Math.random() });
  }

  // ---------- 音（はじめはオフ） ----------
  let AC = null;
  function ac() { if (!st.snd) return null; try { AC = AC || new (window.AudioContext || window.webkitAudioContext)(); if (AC.state === 'suspended') AC.resume(); return AC; } catch (_) { return null; } }
  function squish() {
    const c = ac(); if (!c) return; const S = Sv();
    try {
      const n = Math.floor(c.sampleRate * 0.07), buf = c.createBuffer(1, n, c.sampleRate), d = buf.getChannelData(0);
      for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / n, 2);
      const src = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
      src.buffer = buf; f.type = 'bandpass'; f.frequency.value = 900 - 420 * S + Math.random() * 160; f.Q.value = 1.6; g.gain.value = 0.07 + 0.05 * S;
      src.connect(f); f.connect(g); g.connect(c.destination); src.start();
    } catch (_) {}
  }
  function chime(k) {
    const c = ac(); if (!c) return;
    try { [523.25, 659.25, 783.99].slice(0, k || 3).forEach((fq, i) => { const o = c.createOscillator(), g = c.createGain(), t0 = c.currentTime + i * 0.09; o.type = 'triangle'; o.frequency.value = fq;
      g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(0.11, t0 + 0.02); g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.4); o.connect(g); g.connect(c.destination); o.start(t0); o.stop(t0 + 0.45); }); } catch (_) {}
  }

  // ---------- 回数（角度の足し算） ----------
  const FX = [];
  function celebrate(m, quiet) {
    st.marks[m] = true;
    if (quiet) return;
    st.banner = { a: MST[m][0], b: MST[m][1], t: 0, dur: 2.8 };
    if (!RM) for (let i = 0; i < 46; i++) { const a = Math.random() * TAU, v = 0.6 + Math.random() * 1.5; FX.push({ x: 0, y: 0, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 0.3, life: 0, max: 0.9 + Math.random() * 0.7, c: ['#fff7e0', '#e8b25a', '#b8762f', '#86c35a', '#ffffff'][i % 5], s: 0.018 + Math.random() * 0.02, sp: Math.random() * 6 }); }
    chime(m >= 100 ? 3 : 2);
  }
  function addAngle(d, quiet) {
    if (st.ch && !st.ch.done) { const tn = now(); if (st.ch.t0 === null) { st.ch.t0 = tn; st.ch.base = st.turns; } else if (tn - st.ch.t0 >= K.CH * 1000) { finishCh(); } }
    const before = count();
    st.turns += d / TAU; st.neff += d / TAU * (st.tare ? K.RT : 1);
    const after = count();
    if (after > before) for (const m of K.MS) if (before < m && after >= m && !st.marks[m]) celebrate(m, quiet);
    const h = Math.floor(st.turns * 2); if (h !== st.half) { st.half = h; if (!quiet) squish(); }
  }
  function feed(x, y, tm) {
    const tip = st.tip, r0 = Math.hypot(x, y), lim = 0.78; if (r0 > lim) { x *= lim / r0; y *= lim / r0; }
    const dtm = Math.max(1, tm - tip.tm); tip.vx = clamp((x - tip.x) / dtm * 1000, -9, 9); tip.vy = clamp((y - tip.y) / dtm * 1000, -9, 9); tip.x = x; tip.y = y; tip.tm = tm;
    if (Math.min(r0, lim) < K.RMIN) { st.lastA = null; return; }
    const a = Math.atan2(y, x);
    if (st.lastA !== null) {
      let d = a - st.lastA; if (d > Math.PI) d -= TAU; else if (d < -Math.PI) d += TAU;
      if (Math.abs(d) < K.DMAX && d !== 0) {
        const sg = d > 0 ? 1 : -1; if (st.dir === 0) st.dir = sg;
        if (sg === st.dir) { const pay = Math.min(st.rev, Math.abs(d)); st.rev -= pay; if (Math.abs(d) > pay) addAngle(Math.abs(d) - pay); st.omega += (clamp(d / (dtm / 1000), -16, 16) - st.omega) * 0.3; st.lastFeed = tm; }
        else { st.rev += Math.abs(d); if (st.rev > K.REV) { st.dir = sg; st.rev = 0; } }
      }
    }
    st.lastA = a;
  }

  // ---------- 10秒チャレンジ ----------
  function startCh() { if (st.lift) return; setAuto(false); st.ch = { t0: null, base: null, done: false }; st.chRes = null; ui(true); wake(); }
  function finishCh() {
    const c = st.ch; if (!c || c.done) return; c.done = true;
    const got = Math.floor(st.turns - c.base + 1e-9), per = got / K.CH, rec = got > st.best;
    if (rec) { st.best = got; try { localStorage.setItem('nm_best', String(got)); } catch (_) {} }
    st.chRes = { n: got, per, rec }; st.ch = null;
    st.banner = { a: '10秒で ' + got + '回！', b: '1秒に約' + per.toFixed(1) + '回' + (rec ? '（新記録）' : ''), t: 0, dur: 3.2 }; chime(3); ui(true);
  }

  // ---------- 動き ----------
  function update(dt) {
    st.t += dt; const S = Sv(), tn = now();
    if (st.ch && !st.ch.done && st.ch.t0 !== null && tn - st.ch.t0 >= K.CH * 1000) finishCh();
    if (st.auto && !st.lift) { st.autoA += K.AUTO * TAU * dt; const rr = 0.46 + 0.06 * Math.sin(st.autoA * 0.31); feed(rr * Math.cos(st.autoA), rr * Math.sin(st.autoA), tn); }
    const stirring = tn - st.lastFeed < 140;
    if (!stirring) { st.omega *= Math.exp(-dt * (1.6 + 3.5 * S)); st.tip.vx *= 0.8; st.tip.vy *= 0.8; }
    const om = st.omega, tip = st.tip, damp = Math.exp(-dt * (5 + 7 * S));
    for (const b of beans) {
      const r = Math.hypot(b.x, b.y), g = om * dt * (0.35 + 0.65 * Math.min(1, r / 0.5)) * (0.55 + 0.45 * b.k), c = Math.cos(g), s = Math.sin(g), x = b.x * c - b.y * s, y = b.x * s + b.y * c;
      b.x = x; b.y = y; b.a += g * 0.7 + b.w * dt;
      if (tip.on || st.auto) { const dx = b.x - tip.x, dy = b.y - tip.y, d = Math.hypot(dx, dy); if (d < 0.3) { const f = 1 - d / 0.3; b.vx += tip.vx * f * dt * 3; b.vy += tip.vy * f * dt * 3; b.w += (b.k - 0.5) * f * dt * 30; if (d < 0.1 && d > 1e-4) { b.vx += dx / d * dt * 4; b.vy += dy / d * dt * 4; } } }
      b.x += b.vx * dt; b.y += b.vy * dt; b.vx *= damp; b.vy *= damp; b.w *= damp;
    }
    for (let i = 0; i < NB; i++) for (let j = i + 1; j < NB; j++) {
      const p = beans[i], q = beans[j], dx = q.x - p.x, dy = q.y - p.y, d = Math.hypot(dx, dy), mn = (p.s + q.s) * 0.8;
      if (d < mn && d > 1e-5) { const u = (mn - d) / 2 * 0.6; p.x -= dx / d * u; p.y -= dy / d * u; q.x += dx / d * u; q.y += dy / d * u; }
    }
    for (const b of beans) { const r = Math.hypot(b.x, b.y), lim = 0.74 - b.s * 0.4; if (r > lim) { b.x *= lim / r; b.y *= lim / r; } }
    const dg = om * dt; for (const f of foam) f.a += dg * (0.5 + 0.4 * f.k); for (const f of bub) f.a += dg * (0.55 + 0.4 * f.k); for (const f of negi) f.a += dg * (0.6 + 0.3 * f.k);
    if (Math.abs(om) > 0.3) {
      spawnThreads(S, 1 + ((S * 5) | 0)); if (tip.on || st.auto) spawnTip(S);
      const mb = 0.2 + 0.95 * S, mt = 0.25 + 1.1 * S;
      for (let i = st.th.length - 1; i >= 0; i--) { const t = st.th[i]; t.age += dt; const b = beans[t.i], d = t.j < 0 ? Math.hypot(b.x - tip.x, b.y - tip.y) : Math.hypot(b.x - beans[t.j].x, b.y - beans[t.j].y); t.d = d; if (d > (t.j < 0 ? mt : mb) || t.age > t.life) st.th.splice(i, 1); }
      if (stirring && Math.random() < dt * 3 * Av()) { const f = bub[(Math.random() * bub.length) | 0]; f.r = Math.sqrt(Math.random()) * 0.74; f.a = Math.random() * TAU; }
    }
    for (let i = FX.length - 1; i >= 0; i--) { const p = FX[i]; p.life += dt; p.x += p.vx * dt; p.y += p.vy * dt; p.vy += 1.6 * dt; p.vx *= 0.985; if (p.life > p.max) FX.splice(i, 1); }
    if (st.banner) { st.banner.t += dt; if (st.banner.t > st.banner.dur) st.banner = null; }
    if (st.pour) { st.pour.t += dt; if (st.pour.t > 1.1) st.pour = null; }
    if (st.lift) { st.lift.t += dt; if (st.lift.t > st.lift.dur + 1.1) { st.lift = null; ui(true); } }
  }
  const active = () => st.tip.on || st.auto || Math.abs(st.omega) > 0.05 || FX.length > 0 || !!st.banner || !!st.lift || !!st.pour || (st.ch && st.ch.t0 !== null);

  // ---------- 絵 ----------
  const G = { w: 0, h: 0, cx: 0, cy: 0, R: 1, g: null };
  function fit(c) { const w = c.clientWidth || 600, h = c.clientHeight || 400, d = Math.min(2, window.devicePixelRatio || 1); if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); } const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); return [w, h, g]; }
  const blob = document.createElement('canvas'); blob.width = blob.height = 64;
  (() => { const g = blob.getContext('2d'), gr = g.createRadialGradient(32, 32, 2, 32, 32, 32); gr.addColorStop(0, 'rgba(255,253,244,1)'); gr.addColorStop(0.55, 'rgba(255,250,235,.55)'); gr.addColorStop(1, 'rgba(255,250,235,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); })();
  const mix = (a, b, t) => 'rgb(' + Math.round(a[0] + (b[0] - a[0]) * t) + ',' + Math.round(a[1] + (b[1] - a[1]) * t) + ',' + Math.round(a[2] + (b[2] - a[2]) * t) + ')';
  const mixA = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
  function thread(g, x1, y1, x2, y2, ten, S, ph, wmul) {
    const dx = x2 - x1, dy = y2 - y1, d = Math.hypot(dx, dy) || 1, wob = RM ? 0 : Math.sin(ph + st.t * 3) * 0.3;
    const sag = (0.2 * (1 - ten) + 0.04) * d * (Math.sin(ph) * 0.8 + wob), qx = (x1 + x2) / 2 - dy / d * sag, qy = (y1 + y2) / 2 + dx / d * sag;
    const lw = Math.max(0.8, (1.1 + 1.9 * S) * (1 - 0.7 * ten) * (wmul || 1) * G.R / 170), al = (wmul ? 0.5 : 0.34) + 0.4 * S * (1 - 0.4 * ten);
    g.lineWidth = lw + 1.2; g.strokeStyle = 'rgba(70,38,8,' + (al * 0.22).toFixed(3) + ')';
    g.beginPath(); g.moveTo(x1 + 0.8, y1 + 1.2); g.quadraticCurveTo(qx + 0.8, qy + 1.2, x2 + 0.8, y2 + 1.2); g.stroke();
    g.lineWidth = lw; g.strokeStyle = 'rgba(255,251,238,' + al.toFixed(3) + ')';
    g.beginPath(); g.moveTo(x1, y1); g.quadraticCurveTo(qx, qy, x2, y2); g.stroke();
    if (wmul && lw > 1.6) { const bx = (x1 + 2 * qx + x2) / 4, by = (y1 + 2 * qy + y2) / 4; g.fillStyle = 'rgba(255,255,255,' + (al * 0.9).toFixed(3) + ')'; g.beginPath(); g.arc(bx, by, lw * 0.75, 0, TAU); g.fill(); }
  }
  function sticks(g, tx, ty, sc, alpha) {
    const R = G.R, sway = clamp(st.tip.vx * 0.012, -0.12, 0.12), ux = Math.sin(0.62 + sway), uy = Math.cos(0.62 + sway), px = uy, py = -ux, len = R * 2.3 * sc;
    for (let pass = 0; pass < 2; pass++) for (const o of [-1, 1]) {
      const ox = px * o * R * 0.03 * sc, oy = py * o * R * 0.03 * sc, sx = pass ? 0 : R * 0.05 * sc, sy = pass ? 0 : R * 0.07 * sc;
      const x1 = tx + ox + sx, y1 = ty + oy + sy, x2 = tx + ox * 3.4 + ux * len + sx, y2 = ty + oy * 3.4 + uy * len + sy, w1 = R * 0.018 * sc, w2 = R * 0.045 * sc;
      g.beginPath(); g.moveTo(x1 - px * w1, y1 - py * w1); g.lineTo(x2 - px * w2, y2 - py * w2); g.lineTo(x2 + px * w2, y2 + py * w2); g.lineTo(x1 + px * w1, y1 + py * w1); g.closePath();
      if (!pass) { g.fillStyle = 'rgba(40,20,5,' + (0.22 * alpha).toFixed(3) + ')'; g.fill(); }
      else { const gr = g.createLinearGradient(x1 - px * w2, y1 - py * w2, x1 + px * w2, y1 + py * w2); gr.addColorStop(0, '#f3dcaa'); gr.addColorStop(0.5, '#e2bd7a'); gr.addColorStop(1, '#b98d4b'); g.globalAlpha = alpha; g.fillStyle = gr; g.fill(); g.strokeStyle = 'rgba(110,70,25,.55)'; g.lineWidth = 1; g.stroke(); g.globalAlpha = 1; }
    }
  }
  function draw() {
    const [w, h, g] = fit(cv); G.w = w; G.h = h; G.g = g; G.cx = w / 2; G.cy = h * 0.52; const R = G.R = Math.min(w, h) * 0.45, cx = G.cx, cy = G.cy;
    const S = Sv(), A = Av(), C = Cv(), X = u => cx + u * R, Y = u => cy + u * R;
    // つくえ
    let gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, '#f2deb6'); gr.addColorStop(1, '#dcbd8a'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.strokeStyle = 'rgba(150,105,50,.16)'; g.lineWidth = 1.2; for (let i = 0; i < 9; i++) { const y0 = h * (0.06 + i * 0.115); g.beginPath(); g.moveTo(0, y0); g.bezierCurveTo(w * 0.3, y0 + 9, w * 0.65, y0 - 8, w, y0 + 5); g.stroke(); }
    // 器
    g.fillStyle = 'rgba(70,40,10,.28)'; g.beginPath(); g.ellipse(cx + R * 0.05, cy + R * 0.08, R * 1.04, R * 1.03, 0, 0, TAU); g.fill();
    gr = g.createRadialGradient(cx - R * 0.3, cy - R * 0.35, R * 0.2, cx, cy, R * 1.03); gr.addColorStop(0, '#ffffff'); gr.addColorStop(0.8, '#eef2f7'); gr.addColorStop(1, '#cbd5e1'); g.fillStyle = gr; g.beginPath(); g.arc(cx, cy, R * 1.02, 0, TAU); g.fill();
    gr = g.createRadialGradient(cx, cy + R * 0.1, R * 0.1, cx, cy, R * 0.93); gr.addColorStop(0, '#1b3a5c'); gr.addColorStop(0.75, '#234b74'); gr.addColorStop(1, '#16314f'); g.fillStyle = gr; g.beginPath(); g.arc(cx, cy, R * 0.93, 0, TAU); g.fill();
    g.strokeStyle = 'rgba(255,255,255,.2)'; g.lineWidth = R * 0.012; g.beginPath(); g.arc(cx, cy, R * 0.86, Math.PI * 1.05, Math.PI * 1.55); g.stroke();
    g.save(); g.beginPath(); g.arc(cx, cy, R * 0.925, 0, TAU); g.clip();
    // たれ
    if (st.tare) { const since = st.turns - st.tareAt, al = 0.5 * Math.exp(-since / 12) + 0.14; gr = g.createRadialGradient(cx, cy, R * 0.05, cx, cy, R * 0.8); gr.addColorStop(0, 'rgba(84,42,12,' + al.toFixed(3) + ')'); gr.addColorStop(1, 'rgba(84,42,12,' + (al * 0.35).toFixed(3) + ')'); g.fillStyle = gr; g.beginPath(); g.arc(cx, cy, R * 0.8, 0, TAU); g.fill(); }
    // 泡（下の層）
    const nf = Math.floor(A * foam.length + 0.5);
    for (let i = 0; i < nf; i++) { const f = foam[i], s = f.s * R * (0.8 + 0.5 * A); g.globalAlpha = 0.24 + 0.46 * A; g.drawImage(blob, X(f.r * Math.cos(f.a)) - s, Y(f.r * Math.sin(f.a)) - s, s * 2, s * 2); }
    g.globalAlpha = 1;
    // ねばりのまく
    if (S > 0.02) { g.globalAlpha = 0.34 * S; for (const b of beans) { const s = b.s * R * 2.5; g.drawImage(blob, X(b.x) - s, Y(b.y) - s, s * 2, s * 2); } g.globalAlpha = 1; }
    g.lineCap = 'round';
    // 豆
    const base = st.tare ? [150, 88, 34] : [186, 122, 50], pale = [226, 196, 140], asp = 1.26 + 0.2 * C;
    const order = beans.slice().sort((p, q) => p.y - q.y);
    for (const b of order) {
      const col = mixA(mixA(base, [204, 142, 62], b.tone * 0.5), pale, A * 0.5), rx = b.s * R * asp, ry = b.s * R * (1 - 0.12 * C);
      g.save(); g.translate(X(b.x), Y(b.y)); g.rotate(b.a);
      g.fillStyle = 'rgba(30,18,6,.28)'; g.beginPath(); g.ellipse(rx * 0.06, ry * 0.16, rx, ry, 0, 0, TAU); g.fill();
      const bg = g.createRadialGradient(-rx * 0.3, -ry * 0.35, ry * 0.1, 0, 0, rx); bg.addColorStop(0, mix(col, [255, 236, 190], 0.55)); bg.addColorStop(0.55, mix(col, [0, 0, 0], 0)); bg.addColorStop(1, mix(col, [70, 36, 8], 0.5));
      g.fillStyle = bg; g.beginPath(); g.ellipse(0, 0, rx, ry, 0, 0, TAU); g.fill();
      g.strokeStyle = 'rgba(96,52,14,.4)'; g.lineWidth = Math.max(0.8, R * 0.006); g.beginPath(); g.moveTo(-rx * 0.28, ry * 0.18); g.quadraticCurveTo(0, ry * 0.36, rx * 0.28, ry * 0.18); g.stroke();
      g.fillStyle = 'rgba(255,255,255,' + (0.3 + 0.32 * S).toFixed(3) + ')'; g.beginPath(); g.ellipse(-rx * 0.34, -ry * 0.42, rx * 0.3, ry * 0.15, -0.4, 0, TAU); g.fill();
      g.restore();
    }
    // 糸（豆どうし）
    g.lineCap = 'round';
    for (const t of st.th) if (t.j >= 0) { const p = beans[t.i], q = beans[t.j], d = Math.hypot(p.x - q.x, p.y - q.y); thread(g, X(p.x), Y(p.y), X(q.x), Y(q.y), clamp(d / (0.2 + 0.95 * S), 0, 1), S, t.ph); }
    // 泡（上の層）と小さな泡
    const nf2 = Math.floor(A * foam.length * 0.7);
    for (let i = 0; i < nf2; i++) { const f = foam[foam.length - 1 - i], s = f.s * R * 0.9; g.globalAlpha = 0.12 + 0.3 * A; g.drawImage(blob, X(f.r * Math.cos(f.a + 1)) - s, Y(f.r * Math.sin(f.a + 1)) - s, s * 2, s * 2); }
    g.globalAlpha = 1;
    const nb = Math.floor(A * bub.length + 0.5); g.lineWidth = Math.max(0.7, R * 0.005);
    for (let i = 0; i < nb; i++) { const f = bub[i], x = X(f.r * Math.cos(f.a)), y = Y(f.r * Math.sin(f.a)), s = f.s * R; g.fillStyle = 'rgba(255,255,255,.2)'; g.strokeStyle = 'rgba(255,255,255,.78)'; g.beginPath(); g.arc(x, y, s, 0, TAU); g.fill(); g.stroke(); g.fillStyle = 'rgba(255,255,255,.9)'; g.beginPath(); g.arc(x - s * 0.35, y - s * 0.35, s * 0.22, 0, TAU); g.fill(); }
    // ねぎ
    if (st.negi) for (const f of negi) { const x = X(f.r * Math.cos(f.a)), y = Y(f.r * Math.sin(f.a)), s = f.s * R; g.strokeStyle = f.k > 0.4 ? '#4d9a3a' : '#a8d58a'; g.lineWidth = s * 0.5; g.beginPath(); g.arc(x, y, s, 0, TAU); g.stroke(); g.strokeStyle = 'rgba(255,255,255,.5)'; g.lineWidth = s * 0.12; g.beginPath(); g.arc(x, y, s * 1.1, 3.6, 4.9); g.stroke(); }
    // たれをそそぐ
    if (st.pour) { const p = st.pour.t / 1.1, rr = R * (0.08 + 0.5 * p); g.fillStyle = 'rgba(84,42,12,' + (0.6 * (1 - p)).toFixed(3) + ')'; g.beginPath(); g.arc(cx, cy, rr, 0, TAU); g.fill(); if (p < 0.6) { g.strokeStyle = 'rgba(84,42,12,.85)'; g.lineWidth = R * 0.035; g.beginPath(); g.moveTo(cx + R * 0.02, cy - R * 0.9); g.lineTo(cx, cy); g.stroke(); } }
    g.restore();
    // おはしと糸
    const lf = st.lift; let tx = X(st.tip.x), ty = Y(st.tip.y), sc = 1;
    if (lf) {
      const p = RM ? 1 : clamp(lf.t / lf.dur, 0, 1), e = 1 - Math.pow(1 - p, 3); sc = 1 + 0.85 * e; tx = X(lf.x0 + (0.02 - lf.x0) * e); ty = Y(lf.y0 + (-0.34 - lf.y0) * e);
      for (const t of lf.ths) if (e <= t.q) thread(g, tx, ty, X(t.x), Y(t.y), e / t.q * 0.55, lf.S, t.ph, 3.2);
      const bx = tx, by = ty, rr = R * 0.11 * sc; g.fillStyle = 'rgba(30,18,6,.25)'; g.beginPath(); g.ellipse(bx + rr * 0.2, by + rr * 0.3, rr * 1.26, rr, 0.4, 0, TAU); g.fill();
      const bg = g.createRadialGradient(bx - rr * 0.3, by - rr * 0.3, rr * 0.1, bx, by, rr * 1.2); bg.addColorStop(0, '#f1cf8e'); bg.addColorStop(0.6, '#c08338'); bg.addColorStop(1, '#7a4a16'); g.fillStyle = bg; g.beginPath(); g.ellipse(bx, by, rr * 1.26, rr, 0.4, 0, TAU); g.fill();
      const cm = lf.L * e, tt = lf.L < 1 ? 'まだ糸は、ほとんどのびません' : '糸ののび：約' + cm.toFixed(0) + 'cm（設定）';
      g.font = '800 ' + Math.max(13, R * 0.085) + 'px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineWidth = 4; g.strokeStyle = 'rgba(60,32,10,.85)'; g.strokeText(tt, cx, cy + R * 0.72); g.fillStyle = '#fff'; g.fillText(tt, cx, cy + R * 0.72);
    } else {
      for (const t of st.th) if (t.j < 0) { const b = beans[t.i], d = Math.hypot(b.x - st.tip.x, b.y - st.tip.y); thread(g, tx, ty, X(b.x), Y(b.y), clamp(d / (0.25 + 1.1 * S), 0, 1), S, t.ph, 1.2); }
    }
    sticks(g, tx, ty, sc, 1);
    // 紙ふぶき
    for (const p of FX) { const al = 1 - p.life / p.max, s = p.s * R; g.save(); g.translate(X(p.x), Y(p.y)); g.rotate(p.sp + p.life * 6); g.globalAlpha = clamp(al * 1.4, 0, 1); g.fillStyle = p.c; g.fillRect(-s, -s * 0.6, s * 2, s * 1.2); g.restore(); }
    g.globalAlpha = 1;
    // 節目のバナー
    const bn = st.banner;
    if (bn) {
      const k = RM ? 1 : clamp(bn.t / 0.25, 0, 1), out = RM ? 1 : clamp((bn.dur - bn.t) / 0.4, 0, 1), f1 = Math.max(20, R * 0.2), f2 = Math.max(11.5, R * 0.068);
      g.globalAlpha = out; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.font = '800 ' + f2 + 'px ' + FONT; const w2 = g.measureText(bn.b).width; g.font = '900 ' + f1 + 'px ' + FONT; const w1 = g.measureText(bn.a).width;
      const bw = Math.min(w - 16, Math.max(w1, w2) + 36), bh = f1 + f2 + 26, bx = cx - bw / 2, by = cy - bh / 2 - R * 0.05 + (1 - k) * 14, rad = 16;
      g.fillStyle = 'rgba(60,32,10,.88)'; g.beginPath(); g.moveTo(bx + rad, by); g.arcTo(bx + bw, by, bx + bw, by + bh, rad); g.arcTo(bx + bw, by + bh, bx, by + bh, rad); g.arcTo(bx, by + bh, bx, by, rad); g.arcTo(bx, by, bx + bw, by, rad); g.closePath(); g.fill();
      g.fillStyle = '#fde68a'; g.fillText(bn.a, cx, by + 12 + f1 / 2, bw - 20); g.font = '800 ' + f2 + 'px ' + FONT; g.fillStyle = '#fff'; g.fillText(bn.b, cx, by + 18 + f1 + f2 / 2, bw - 20); g.globalAlpha = 1;
    }
  }

  // ---------- 表示 ----------
  const dirName = () => st.dir > 0 ? '時計回り' : st.dir < 0 ? '反時計回り' : '—';
  let uiKey = '';
  function ui(force) {
    const n = count(), S = Sv(), A = Av(), L = Lv(), chOn = !!(st.ch && !st.ch.done), tn = now();
    const left = chOn && st.ch.t0 !== null ? Math.max(0, K.CH - (tn - st.ch.t0) / 1000) : null, sp = Math.abs(st.omega) / TAU;
    const key = [n, Math.round(S * 1000), Math.round(A * 1000), st.tare, st.negi, st.auto, chOn, left === null ? '' : left.toFixed(1), sp.toFixed(1), st.dir, !!st.lift, st.chRes ? st.chRes.n : '', st.best, st.snd].join('|');
    if (!force && key === uiKey) return; uiKey = key;
    $('nmN').textContent = n;
    $('nmHudS').textContent = chOn ? (left === null ? '⏱ まぜはじめるとスタート' : '⏱ のこり ' + left.toFixed(1) + '秒・' + Math.floor(st.turns - st.ch.base + 1e-9) + '回') : '';
    $('rN').textContent = n + '回'; $('rNS').textContent = n === 0 ? 'まだまぜていません' : '向き：' + dirName();
    $('rS').textContent = (S * 100).toFixed(0) + '%'; $('rSB').style.width = (S * 100).toFixed(1) + '%';
    $('rA').textContent = (A * 100).toFixed(0) + '%'; $('rAB').style.width = (A * 100).toFixed(1) + '%';
    $('rL').textContent = '約' + L.toFixed(0) + 'cm';
    $('nmStat').textContent = 'いまの速さ：1秒に約' + sp.toFixed(1) + '回　／　向き：' + dirName() + '　／　たれ：' + (st.tare ? st.tareAt.toFixed(0) + '回まぜてから入れた' + (st.tareAt < 1 ? '（先に入れた）' : '') : 'まだ入れていない');
    let note;
    if (n === 0) note = '器の中を、ぐるぐるなぞってみましょう。';
    else if (n < 10) note = 'まだ、豆がばらばらです。糸は少しだけ。';
    else if (n < 30) note = '糸が出てきました。豆のまわりに、ねばねばが集まっています。';
    else if (n < 100) note = '糸がふえて、泡もまじってきました。アンケートでは「20〜30回ぐらい」まぜる人がいちばん多いそうです。';
    else if (n < 400) note = '泡で白く、ふんわりしてきました。メーカーの説明では、ねばりが空気をふくんで、まろやかな口あたりになります。';
    else note = 'ねばりは、ほぼいっぱいです（設定）。つぶの形が、少しずつくずれてきます。ここから先は、気がすむまで。';
    $('nmNote').textContent = note;
    const r = st.chRes;
    $('nmChNote').textContent = chOn ? (left === null ? '⏱ 10秒チャレンジ：じゅんびOK。まぜはじめた時からスタートします。' : '⏱ 10秒チャレンジ：はかっています… のこり ' + left.toFixed(1) + '秒')
      : r ? '⏱ 10秒チャレンジ：10秒で ' + r.n + '回（1秒に約' + r.per.toFixed(1) + '回）' + (r.rec ? '。新記録！' : '') + '　ベスト：' + st.best + '回'
      : '⏱ 10秒チャレンジ：まだ、はかっていません。' + (st.best ? 'ベスト：' + st.best + '回' : '');
    $('nmCh').textContent = chOn ? '⏱ はかるのをやめる' : '⏱ 10秒チャレンジ';
    $('nmTare').disabled = st.tare; $('nmTare').textContent = st.tare ? '🫗 たれ：入れた' : '🫗 たれを入れる'; $('nmTare').classList.toggle('on', st.tare);
    $('nmNegi').classList.toggle('on', st.negi); $('nmNegi').setAttribute('aria-pressed', st.negi);
    $('nmAuto').classList.toggle('on', st.auto); $('nmAuto').setAttribute('aria-pressed', st.auto); $('nmAuto').disabled = chOn; $('nmAuto').textContent = st.auto ? '🤖 じどう：とめる' : '🤖 じどうでまぜる';
    $('nmLift').disabled = !!st.lift || chOn;
    $('nmSnd').textContent = st.snd ? '🔊 音：オン' : '🔇 音：オフ'; $('nmSnd').setAttribute('aria-pressed', st.snd);
    const bd = $('nmBadges'); if (!bd.children.length) bd.innerHTML = K.MS.map(m => '<span data-m="' + m + '">' + m + '回</span>').join('');
    for (const el of bd.children) el.classList.toggle('on', !!st.marks[el.dataset.m]);
  }

  // ---------- ループ ----------
  let raf = 0, last = 0;
  function frame(ts) { raf = 0; const dt = last ? Math.min(0.05, (ts - last) / 1000) : 1 / 60; last = ts; update(dt); draw(); ui(); if (active()) raf = requestAnimationFrame(frame); else { last = 0; ui(true); } }
  function wake() { if (!raf) raf = requestAnimationFrame(frame); }

  // ---------- そうさ ----------
  function pt(e) { const r = cv.getBoundingClientRect(), R = Math.min(r.width, r.height) * 0.45; return [(e.clientX - r.left - r.width / 2) / R, (e.clientY - r.top - r.height * 0.52) / R]; }
  function setAuto(v) { st.auto = !!v; if (st.auto) { st.autoA = Math.atan2(st.tip.y, st.tip.x); st.lastA = null; st.dir = 1; } else st.lastA = null; ui(true); wake(); }
  cv.addEventListener('pointerdown', e => {
    if (st.lift) return; e.preventDefault(); if (st.auto) setAuto(false);
    try { cv.setPointerCapture(e.pointerId); } catch (_) {}
    const [x, y] = pt(e), r = Math.hypot(x, y), k = r > 0.78 ? 0.78 / r : 1; st.tip.on = true; st.tip.x = x * k; st.tip.y = y * k; st.tip.vx = st.tip.vy = 0; st.tip.tm = now(); st.lastA = r >= K.RMIN ? Math.atan2(y, x) : null; ac(); wake();
  });
  cv.addEventListener('pointermove', e => { if (!st.tip.on || st.lift) return; e.preventDefault(); const [x, y] = pt(e); feed(x, y, now()); wake(); });
  const up = () => { st.tip.on = false; st.lastA = null; wake(); };
  cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up); cv.addEventListener('lostpointercapture', up);
  cv.addEventListener('contextmenu', e => e.preventDefault());
  cv.addEventListener('keydown', e => { if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); if (!(st.ch && !st.ch.done)) setAuto(!st.auto); } });
  $('nmAuto').addEventListener('click', () => setAuto(!st.auto));
  $('nmCh').addEventListener('click', () => { if (st.ch && !st.ch.done) { st.ch = null; ui(true); } else startCh(); });
  function addTare() { if (st.tare) return; st.tare = true; st.tareAt = st.turns; st.pour = { t: 0 }; if (RM) st.pour = null; ui(true); draw(); wake(); }
  $('nmTare').addEventListener('click', addTare);
  $('nmNegi').addEventListener('click', () => { st.negi = !st.negi; ui(true); draw(); });
  function doLift() {
    if (st.lift || (st.ch && !st.ch.done)) return; setAuto(false); st.tip.on = false;
    const S = Sv(), ths = [], nt = S < 0.03 ? 0 : 3 + Math.round(S * 22);
    for (let i = 0; i < nt; i++) { const b = beans[(Math.random() * NB) | 0]; ths.push({ x: b.x, y: b.y, ph: Math.random() * TAU, q: i === 0 ? 1.01 : clamp((0.35 + 0.65 * Math.random()) * (0.3 + 0.8 * S), 0.05, 1.01) }); }
    st.lift = { t: 0, dur: RM ? 0.01 : 2.2, S, L: Lv(), ths, x0: st.tip.x, y0: st.tip.y }; ui(true); wake();
  }
  $('nmLift').addEventListener('click', doLift);
  function reset() {
    st.turns = st.neff = 0; st.tare = false; st.tareAt = null; st.dir = 0; st.rev = 0; st.omega = 0; st.lastA = null; st.auto = false; st.marks = {}; st.ch = null; st.lift = null; st.pour = null; st.banner = null; st.th.length = 0; st.half = 0; FX.length = 0;
    st.tip.x = 0.34; st.tip.y = -0.12; st.tip.vx = st.tip.vy = 0; st.tip.on = false; sd = 20261217; initBeans(); initDeco(); ui(true); draw();
  }
  $('nmReset').addEventListener('click', reset);
  $('nmSnd').addEventListener('click', () => { st.snd = !st.snd; if (st.snd) { ac(); chime(2); } ui(true); });
  document.addEventListener('visibilitychange', () => { if (document.hidden) { st.tip.on = false; if (st.auto) setAuto(false); } });

  // ---------- ③ たれ 先・後のグラフ ----------
  const sAt = (n, T) => 1 - Math.exp(-(n <= T ? n : T + (n - T) * K.RT) / K.TS);
  function drawCmp() {
    const c = $('nmCmp'), [w, h, g] = fit(c), T = +$('cT').value, NX = 400, L = 40, Rm = 24, Tp = 16, B = 30, pw = w - L - Rm, ph = h - Tp - B, X = n => L + n / NX * pw, Y = s => Tp + (1 - s) * ph;
    g.clearRect(0, 0, w, h); g.font = '700 11px ' + FONT; g.textBaseline = 'middle';
    for (let i = 0; i <= 4; i++) { const y = Y(i / 4); g.strokeStyle = i ? '#eadfc8' : '#b9a77f'; g.lineWidth = 1; g.beginPath(); g.moveTo(L, y); g.lineTo(w - Rm, y); g.stroke(); g.fillStyle = '#7a6a4a'; g.textAlign = 'right'; g.fillText(i * 25 + '%', L - 5, y); }
    g.textAlign = 'center'; g.textBaseline = 'top'; for (const n of [0, 100, 200, 300, 400]) g.fillText(n + '回', X(n), h - B + 6);
    g.textBaseline = 'middle';
    if (T > 0) { g.strokeStyle = '#8a4b1c'; g.setLineDash([4, 4]); g.beginPath(); g.moveTo(X(T), Tp); g.lineTo(X(T), Tp + ph); g.stroke(); g.setLineDash([]); }
    const line = (fn, col, lw) => { g.strokeStyle = col; g.lineWidth = lw; g.beginPath(); for (let n = 0; n <= NX; n += 2) { const x = X(n), y = Y(fn(n)); n ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); };
    g.setLineDash([3, 4]); line(n => sAt(n, 1e9), '#8b929c', 2); g.setLineDash([]); line(n => sAt(n, 0), '#0284c7', 2.5); line(n => sAt(n, T), '#d97706', 3);
    const n0 = Math.min(NX, count()); if (n0 > 0) { g.fillStyle = '#14181d'; g.beginPath(); g.arc(X(n0), Y(Sv()), 4.5, 0, TAU); g.fill(); }
    g.textAlign = 'left'; const lx = L + pw * 0.4, ly = Tp + ph * 0.5;
    g.fillStyle = '#d97706'; g.fillRect(lx, ly - 2, 18, 4); g.fillStyle = '#14181d'; g.fillText(T + '回まぜてから入れる', lx + 24, ly);
    g.fillStyle = '#0284c7'; g.fillRect(lx, ly + 16, 18, 4); g.fillStyle = '#14181d'; g.fillText('たれを先に入れる', lx + 24, ly + 18);
    g.fillStyle = '#8b929c'; g.fillRect(lx, ly + 34, 7, 4); g.fillRect(lx + 11, ly + 34, 7, 4); g.fillStyle = '#14181d'; g.fillText('たれを入れない', lx + 24, ly + 36);
    if (n0 > 0) { g.beginPath(); g.arc(lx + 9, ly + 54, 4, 0, TAU); g.fill(); g.fillText('いまの納豆', lx + 24, ly + 54); }
    $('cTT').textContent = T === 0 ? '0回（先に入れる）' : T + '回まぜてから';
    const p = v => (v * 100).toFixed(0) + '%';
    $('cNote').textContent = '100回まぜたときのねばり：たれが先 ' + p(sAt(100, 0)) + '／' + T + '回まぜてから ' + p(sAt(100, T)) + '。400回では：たれが先 ' + p(sAt(400, 0)) + '／' + T + '回まぜてから ' + p(sAt(400, T)) + '。たくさんまぜると、差は小さくなります（設定のめやす）。';
  }
  $('cT').addEventListener('input', drawCmp);

  // ---------- シェア ----------
  const shareText = () => '納豆を' + count() + '回まぜました！ ねばり' + (Sv() * 100).toFixed(0) + '%・泡' + (Av() * 100).toFixed(0) + '%（ゲームの設定のめやす）' + (st.best ? '／10秒チャレンジのベスト ' + st.best + '回' : '') + '｜納豆まぜまぜシミュレーター';
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  let rz = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { draw(); drawCmp(); }, 120); });
  ui(true); draw(); drawCmp();

  // ---------- テスト用 ----------
  const settle = () => { const S = Sv(); st.th.length = 0; spawnThreads(S, 600); st.omega = 0; ui(true); draw(); drawCmp(); };
  window.__t = {
    K,
    mix(n) { n = Math.max(0, +n || 0); const b = count(); st.turns += n; st.neff += n * (st.tare ? K.RT : 1); const a2 = count(); for (const m of K.MS) if (b < m && a2 >= m) st.marks[m] = true; if (st.dir === 0) st.dir = 1; st.half = Math.floor(st.turns * 2); settle(); return this.s; },
    spin(turns, dir, r) { dir = dir < 0 ? -1 : 1; r = r || 0.5; const a0 = st.lastA === null ? 0 : st.lastA, steps = Math.max(1, Math.round(Math.abs(turns) * 48)); let tm = now(); st.lastA = null; feed(r * Math.cos(a0), r * Math.sin(a0), tm); for (let i = 1; i <= steps; i++) { tm += 8; const a = a0 + dir * i / steps * Math.abs(turns) * TAU; feed(r * Math.cos(a), r * Math.sin(a), tm); } st.lastA = null; ui(true); draw(); return this.s; },
    tare() { addTare(); return this.s; },
    lift() { doLift(); return !!st.lift; },
    reset() { reset(); drawCmp(); return this.s; },
    chRun(turns) { startCh(); fake = 1000; const steps = Math.max(1, Math.round(turns * 24)); for (let i = 0; i < steps; i++) { addAngle(turns * TAU / steps, true); fake += K.CH * 1000 / (steps + 1); } fake = 1000 + K.CH * 1000 + 1; update(0); fake = null; settle(); return st.chRes; },
    frames(n, dt) { for (let i = 0; i < (n || 1); i++) update(dt || 1 / 60); draw(); ui(true); return this.s; },
    sAt,
    get s() { return { n: count(), turns: +st.turns.toFixed(3), neff: +st.neff.toFixed(3), S: +Sv().toFixed(4), A: +Av().toFixed(4), L: +Lv().toFixed(2), crush: +Cv().toFixed(4), tare: st.tare, tareAt: st.tareAt, negi: st.negi, dir: st.dir, threads: st.th.length, maxThreads: maxTh(Sv()), bubbles: Math.floor(Av() * bub.length + 0.5), foam: Math.floor(Av() * foam.length + 0.5), beans: beans.length, beansIn: beans.every(b => Math.hypot(b.x, b.y) <= 0.75), marks: Object.keys(st.marks).map(Number), ch: st.ch ? Object.assign({}, st.ch) : null, chRes: st.chRes, best: st.best, auto: st.auto, snd: st.snd, lift: !!st.lift, banner: st.banner ? st.banner.a : null, fx: FX.length, reducedMotion: RM, running: !!raf, share: shareText(), hud: $('nmHud').textContent, stat: $('nmStat').textContent, note: $('nmNote').textContent }; },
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
    <p class="nm-note" style="font-weight:400">{esc(NOTE)}</p>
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
    for n in (10, 30, 100, 200, 400, 1000):
        print(f"  {n:>4}回: ねばり {S_of(n) * 100:5.1f}%（たれ先 {S_of(n * K['RT']) * 100:5.1f}%） 泡 {A_of(n) * 100:5.1f}%  糸 {L_of(S_of(n)):.1f}cm")
