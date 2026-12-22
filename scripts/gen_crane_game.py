# -*- coding: utf-8 -*-
"""クレーンゲーム シミュレーター（2026-12-22・リクエスト「クレーンゲーム」）
   sims/crane-game/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_crane_game.py
   ・PHYS  = 3Dの剛体の計算（接触・まさつ・力に上限のあるつめ・ワイヤー）。乱数は使わない＝同じ入力なら同じ結果
   ・STAGES= 景品の形と3つの台、実験用の台。PILES = ぬいぐるみの山の、落ちついた形（重心の場所と向き・6とおり。同じ計算で前もって落としたもの）
   ・VIEW  = three.js の絵（計算の答えを写すだけ） / GAME = 操作・記録・リプレイ / LAB = 真横から見る実験と、ねらう場所の地図
   つめの力・重さ・すべりにくさは設定（めやす）。景品の値段の決まりは REFS の公式資料で確かめたもの。
   お金の節約の計算は sims/gecen-chokin の役目なので、ここでは「使ったつもり」の記録だけ。"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "crane-game"
NAME = "クレーンゲーム シミュレーター"
CAT = "あそぶ・実験"
REQ = "クレーンゲーム"   # 読者のリクエスト（原文のまま）
TITLE = "クレーンゲーム シミュレーター｜確率なし・重心とつめの力で取れるかが決まる無料3Dゲーム｜なぜすべり落ちる？を力の矢印で実験｜シミュラボ"
DESC = ("アームを横→奥と動かして景品をねらう、無料の3Dクレーンゲーム。取れるかどうかは確率ではなく、重心・つめの力・まさつを物理で計算して決まります。"
        "ぬいぐるみの山、2本の棒に渡した箱、わっか引っかけの3つの台で練習でき、使ったつもりのお金と、取れるまでの回数も記録。"
        "実験では、重心やつめの力を変えて「なぜすべり落ちるか」を力の矢印で見られ、ねらう場所ごとの結果の地図も作れます。")
OG_T = "クレーンゲーム\n確率なし・力だけで決まる"
OG_D = "重心・つめの力・まさつを、ぜんぶ計算。同じ所に同じように下ろせば、必ず同じ結果。なぜすべり落ちるのかも、力の矢印で見えます。"
H1 = "クレーンゲーム<br>シミュレーター"
LEAD = ("取れるかどうかは、くじ引きではありません。つめの力・景品の重心・すべりやすさを計算して、持ち上がるか、ずれるか、落ちるかが決まります。"
        "3つの台で、何回でも遊べます。")
NOTE = (f"このシミュレーターは、「{REQ}」というリクエストにこたえて作りました。<b>確率は使っていません。同じ所に同じように下ろせば、同じ結果になります</b>（「もう一度見る」で、その場でたしかめられます）。"
        "お金はかかりません。つめの力・景品の重さなどの数字は、このページで決めた設定（めやす）です。")

# 確かめた数字（REFS の資料を開いて確認したもの）
SRC = dict(LIMIT=1000, NPA_DATE="令和8年7月1日", JAIA_REV="2022年3月1日", JAIA_MADE="2014年3月27日", G=9.8)

FAQ = [
    ("クレーンゲームは、確率で決まっているのですか？",
     "このページのゲームは、確率を使っていません。つめと景品がふれた所の力を、1秒に240回ずつ計算して決めています。同じ形から、同じ所に下ろせば、必ず同じ結果になります。本物のお店の機械の中のしくみは、このページでは調べていません。"),
    ("持ち上がったのに、とちゅうで落ちるのはなぜ？",
     "おもな理由は3つです。①つめの力が、重さをささえるのに足りない。②まさつが足りなくて、すべる。③つかんだ所が重心からはなれていて、景品がかたむき、つめからぬける。下の実験で、1つずつ変えてたしかめられます。"),
    ("重心をねらうと、取りやすくなりますか？",
     "まっすぐ持ち上げる台では、取りやすくなります。重心の真上を持つと、景品がかたむきにくく、重さが3本のつめに分かれるからです。いっぽう、2本の棒に渡した箱では、わざと重心から外れたはしを持ち上げて、向きを変えるやり方も役に立ちます。"),
    ("2本の棒の箱は、どうやって取るのですか？",
     "はしを持ち上げて、少しずつずらすのが基本です（うまくつかめると、まるごと持ち上がることもあります）。箱のはしが棒から外れると、重心をささえられなくなって、棒の間から落ちます。箱がどちらに動いたかを見て、次にねらう所を決めましょう。"),
    ("クレーンゲームの景品の値段に、決まりはありますか？",
     f"あります。警察庁の解釈運用基準（{SRC['NPA_DATE']}）では、クレーンで釣り上げるなどした物品で、小売価格がおおむね{SRC['LIMIT']:,}円以下のものを提供する場合は、法律で禁止されている「遊技の結果に応じて賞品を提供」することには当たらない、という取りあつかいです。業界団体のガイドラインも、おおむね{SRC['LIMIT']:,}円以下としています。"),
    ("「使ったつもりのお金」とは何ですか？",
     "自分で決めた1回の値段に、遊んだ回数をかけた金額です。はじめは1回100円の設定ですが、自由に変えられます。本当のお金は、かかりません。1こ取るまでに何回かかったかを見ると、お金の感覚がつかめます。"),
    ("ここで取れるようになれば、本物でも取れますか？",
     "同じようには、いきません。本物は、つめの形・力・景品の重さ・置き方が、台ごとにちがうからです。ただ、「重心はどこか」「どちらにかたむくか」「おくゆきを横から見る」という考え方は、本物の景品を見るときにも使えます。"),
]
REL = [("gecen-chokin", "🪙", "ゲームセンターをやめたら貯まるお金"), ("masatsu-zero", "🧊", "もしも摩擦がなかったら？"),
       ("chikara-gousei", "➡️", "力の合成と分解"), ("teko-tsuriai", "⚖️", "てこのつり合い"),
       ("furiko-jikken", "⏱️", "振り子の実験"), ("gacha", "🎴", "ガチャ天井シミュレーター"), ("trampoline-jump", "🤸", "トランポリン")]
QUIZ = [
    ("問1　重さ2.9Nの景品を、3本のつめでまっすぐ止めておくには、上向きの力は合わせて何N？", "<b>2.9N</b>。止まっているとき、上向きの力と重さは同じ大きさです（つり合い）。"),
    ("問2　頭の重いぬいぐるみの、おしりだけを持ち上げると、どうなる？", "<b>頭のほうへ、かたむく</b>。持った所と重心がはなれているほど、回そうとするはたらきが大きくなります。"),
    ("問3　まさつの大きさを決めるのは、「すべりにくさ」と、あと1つは何？", "<b>つめが景品をおす力</b>。強くおすほど、まさつの限界も大きくなります。"),
    ("問4　1回100円の台で、8回目に取れた。使ったお金は？", "<b>800円</b>。景品だけを見ると忘れやすいので、回数を数えておくのがコツです。"),
]


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


def why_svg():
    """なぜ落ちるか：3つの理由の図"""
    def bear(x, y, r=0):
        return (f'<g transform="translate({x} {y}) rotate({r})"><circle cx="-11" cy="-37" r="6" fill="#a8683a"/><circle cx="11" cy="-37" r="6" fill="#a8683a"/><ellipse cy="0" rx="18" ry="18" fill="#b9783f"/>'
                f'<circle cy="-24" r="15" fill="#c88850"/><ellipse cy="3" rx="10" ry="11" fill="#f3d9b0"/><circle cx="-5" cy="-26" r="2" fill="#18110f"/><circle cx="5" cy="-26" r="2" fill="#18110f"/><ellipse cy="-20" rx="5" ry="3.6" fill="#f3d9b0"/>'
                f'<ellipse cx="-10" cy="17" rx="7" ry="5" fill="#b9783f"/><ellipse cx="10" cy="17" rx="7" ry="5" fill="#b9783f"/></g>')
    def claw(x, y, w=26, tip=14):
        out = ""
        for col, sw in (("#5d666e", 6), ("#cfd8dd", 3)):
            out += f'<path d="M{x} {y} L{x - w} {y + 14} L{x - w} {y + 46} L{x - tip} {y + 66} M{x} {y} L{x + w} {y + 14} L{x + w} {y + 46} L{x + tip} {y + 66}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
        return out + f'<path d="M{x} 0 V{y}" stroke="#444" stroke-width="2.5"/><ellipse cx="{x}" cy="{y}" rx="13" ry="9" fill="#e4572e"/>'
    def arr(x, y0, y1, c): return f'<path d="M{x} {y0} V{y1}" stroke="{c}" stroke-width="4" marker-end="url(#cg{"r" if c == "#d21f1f" else "b"})"/>'
    t = '<text x="{}" y="{}" font-size="{}" text-anchor="middle" fill="{}" font-weight="800">{}</text>'
    mk = "".join(f'<marker id="cg{i}" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="3.6" markerHeight="3.6" orient="auto"><path d="M0 0 L10 5 L0 10 Z" fill="{c}"/></marker>' for i, c in (("r", "#d21f1f"), ("b", "#1160d0")))
    g = (claw(62, 26, 34, 27) + bear(62, 104) + arr(62, 104, 150, "#d21f1f") + arr(34, 104, 86, "#1160d0") + arr(90, 104, 86, "#1160d0")
         + claw(186, 26, 27, 17) + bear(186, 96) + '<path d="M160 84 l-7 9 M212 84 l7 9 M160 96 l-7 9 M212 96 l7 9" stroke="#e08a00" stroke-width="3" stroke-linecap="round"/>' + arr(186, 96, 140, "#d21f1f")
         + claw(300, 26, 27, 15) + bear(312, 96, 34) + arr(322, 90, 136, "#d21f1f") + '<path d="M340 58 A34 34 0 0 1 348 98" fill="none" stroke="#e08a00" stroke-width="3" marker-end="url(#cgb)"/>')
    return ('<figure style="margin:14px 0"><svg viewBox="0 0 372 214" role="img" aria-label="景品が落ちる3つの理由の図。力が足りない、まさつが足りない、重心がずれてかたむく" style="width:100%;max-width:600px;height:auto;display:block;margin:0 auto;background:#fdf1e2;border-radius:12px">'
            f'<defs>{mk}</defs><path d="M124 12 V202 M248 12 V202" stroke="#e8cfb2" stroke-width="1.5"/>{g}'
            + t.format(62, 180, 12.5, "#5a2c10", "① 力が足りない") + t.format(62, 197, 10, "#5a2c10", "つめが開いてしまう")
            + t.format(186, 180, 12.5, "#5a2c10", "② すべる") + t.format(186, 197, 10, "#5a2c10", "まさつの限界をこえる")
            + t.format(310, 180, 12.5, "#5a2c10", "③ かたむく") + t.format(310, 197, 10, "#5a2c10", "重心が外れている")
            + '</svg><figcaption style="font-size:12.5px;color:var(--ink-2);text-align:center;margin-top:6px">図1：景品が落ちる3つの理由（赤＝重さ、青＝つめがささえる力）。</figcaption></figure>')


def money_table():
    rows = "".join(f"<tr><td>{n}回</td>" + "".join(f"<td>{n * p:,}円</td>" for p in (100, 200)) + "</tr>" for n in (1, 3, 5, 10, 20, 30))
    return f'<div class="tbl-scroll"><table><thead><tr><th>取れるまでの回数</th><th>1回100円とすると</th><th>1回200円とすると</th></tr></thead><tbody>{rows}</tbody></table></div>'


def const_table():
    st = [("ぬいぐるみの山", "3本", "2.0／1.1／0.8 N", "0.50／0.40／0.32"), ("2本の棒と箱", "2本", "1.8／0.75／0.7 N", "0.32／0.20／0.18"), ("わっか引っかけ", "2本", "2.2／0.9／0.6 N", "0.45／0.38／0.32（わっかは、この半分）")]
    body = "".join(f"<tr><td>{x[0]}</td><td>{x[1]}</td><td>{x[2]}</td><td>{x[3]}</td></tr>" for x in st)
    return ('<div class="tbl-scroll"><table><thead><tr><th>台</th><th>つめ</th><th>つめの先の力（やさしい／ふつう／むずかしい）</th><th>つめのすべりにくさ（同じ順）</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div><p>景品の重さは、くま200g・うさぎ180g・ひよこ160g・かぶ220g・箱550g・ポーチ320gです。2本の棒は、むずかしいほど間がせまくなり（棒の中心どうしで17.4／16.0／14.4cm）、棒のすべりにくさは0.28／0.36／0.36です。実験のくまは300g。床のすべりにくさは0.5前後。どれも<b>設定（めやす）</b>で、本物をはかった数字ではありません。</p>')


ARTICLE = f"""
<h2>答え：取れるかどうかは「力・まさつ・重心」の3つで決まる</h2>
<p>景品を持ち上げて運ぶには、次の3つが、ぜんぶそろう必要があります。</p>
<ol>
<li><b>力</b>：つめが上向きにささえる力が、景品の重さに負けない。</li>
<li><b>まさつ</b>：つめと景品の間が、すべらない。</li>
<li><b>重心</b>：重さの中心が、つめのささえる範囲から外れない。</li>
</ol>
{why_svg()}
<p>どれか1つでも足りないと、とちゅうで落ちます。このページのゲームは、この3つを力の計算だけで決めています。くじ引きのような確率は、どこにも入れていません。</p>

<h2>あそび方</h2>
<h3>アームの動かし方</h3>
<ul>
<li><b>やさしい</b>：矢印のボタンで、前後左右に何回でも動かせます。赤い光が、アームの下りる所です。きまったら「下ろす」。</li>
<li><b>ふつう・むずかしい</b>：①をおしている間だけ右へ、②をおしている間だけおくへ動きます。動かせるのは1回ずつ。②をはなすと、アームが下ります。赤い光は出ません。むずかしいは、つめの力も弱くなります。</li>
</ul>
<p>まよったら「よこから」のボタンで、台を横から見ましょう。おくゆきは、正面からだと分かりにくいからです。パソコンでは、絵をクリックしてから矢印キーで動かし、スペースキーで下ろせます。</p>
<h3>3つの台のコツ</h3>
<ul>
<li><b>ぬいぐるみの山</b>：体の真ん中をつかむか、おなか・うで・首の下に、つめを引っかけます。上にのっている景品が、ねらいやすい的です。</li>
<li><b>2本の棒と箱</b>：はしを持ち上げて、少しずつずらします。棒から外れて、間から落ちたら成功です。</li>
<li><b>わっか引っかけ</b>：体は大きくてつかめません。金色のわっかに、つめの先を通します。わっかの向きと、つめの開く向きをくらべましょう。</li>
</ul>
<h3>同じ結果になるか、たしかめる</h3>
<p>1回遊んだあとに「もう一度見る」をおすと、いまの1回を、はじめの形から計算しなおします。最後に「止まった場所のちがい」が出ます。確率を使っていないので、ちがいは 0.000 cm になります。</p>

<h2>なぜ、すべり落ちるの？ 力の矢印で見てみよう</h2>
<p>実験の図では、<b>赤い矢印が重さ</b>、<b>青い矢印がつめのおす力</b>です。白黒の丸が、重心です。</p>
<h3>力が足りないとき</h3>
<p>「つめが弱い」をおしてみましょう。つめは、ばねのようにとじようとしますが、力には上限があります。重さがそれをこえると、つめがおし広げられて、景品はぬけてしまいます。</p>
<h3>まさつが足りないとき</h3>
<p>「つるつる」をおしてみましょう。まさつがふんばれる力には、限界があります。</p>
<p class="cg-eq">まさつの限界 ＝ すべりにくさ × つめがおす力</p>
<p>たとえば、すべりにくさが0.3で、つめが2Nでおしているなら、限界は 0.3 × 2 ＝ 0.6N です。これより大きな力で下に引かれると、すべりだします。図の下の「まさつの使いぐあい」が100%なら、限界まで来ています。</p>
<p>ただし、つめが景品の<b>下</b>に回りこんでいれば、まさつが小さくても、つめの先に「のせて」運べます。山の台で、わきの下やおしりの下に、つめを入れるのが強いのは、このためです。</p>
<h3>重心がずれているとき</h3>
<p>「頭が重い（重心が横）」をおしてみましょう。つめの真ん中と重心がはなれていると、景品を回そうとするはたらき（モーメント）が生まれます。</p>
<p class="cg-eq">回そうとするはたらき ＝ 重さ × 重心までの横のきょり</p>
<p>2倍はなれると、回そうとするはたらきも2倍です。景品がかたむくと、つめが当たる場所も変わり、ささえが外れやすくなります。シーソーや、てこのつり合いと、同じ考え方です。</p>

<h2>ねらう場所の地図の見方</h2>
<p>地図は、同じ景品・同じつめのまま、<b>ねらう場所だけ</b>を変えて、1か所ずつ計算した結果です。○は持ち上がった所、△はとちゅうで落ちた所、×は上がらなかった所です。</p>
<p>○は、真ん中に1つにかたまるとは、かぎりません。はしのほうでも、うでや足の下に、つめがうまく入れば持ち上がります。反対に、○のすぐとなりが×のこともあります。1cmのちがいで結果が変わるのは、つめの当たる場所が変わるからです。</p>
<p>重心やつめの力を変えて、地図を作りなおしてみましょう。○のふえかた、へりかたが分かります。</p>

<h2>お金の感覚：1こ取るまでに、いくら使った？</h2>
<p>クレーンゲームは、1回の値段が小さいので、合計を忘れやすい遊びです。回数をかけ算すると、こうなります。</p>
{money_table()}
<p>「あと1回で取れそう」と感じるときこそ、いま何回目かを数えてみましょう。すでに使ったお金は、つづけても、やめても、もどってきません。つぎの1回をやるかどうかは、「つぎの1回に、その値段を出したいか」だけで決めるのが、すっきりした考え方です。</p>
<p>遊ぶ前に「きょうは何円まで」と決めておくのも、よい方法です。行く回数をへらしたときに、1年でいくら貯まるかは、<a href="../gecen-chokin/">ゲームセンターをやめたら貯まるお金シミュレーター</a>で計算できます。</p>

<h2>景品の値段には、決まりがある</h2>
<p>クレーンゲームの景品には、値段のめやすがあります。どちらも、公式の資料を開いてたしかめました。</p>
<ul>
<li><b>警察庁</b>：{SRC['NPA_DATE']}の「解釈運用基準」に、クレーンで釣り上げるなどした物品で、<b>小売価格がおおむね{SRC['LIMIT']:,}円以下</b>のものを提供する場合は、法律（風営法 第23条第2項）で禁じられている「遊技の結果に応じて賞品を提供」することには当たらないものとして取りあつかう、と書かれています。</li>
<li><b>日本アミューズメント産業協会（JAIA）</b>：景品提供営業のガイドライン（{SRC['JAIA_REV']}改正）で、景品は<b>小売価格でおおむね{SRC['LIMIT']:,}円以下</b>のもの、としています。景品専用に作られた物も、1個あたりおおむね{SRC['LIMIT']:,}円以下です。</li>
</ul>
<p>JAIAのガイドラインには、ほかにも、次のような決まりがあります。</p>
<ul>
<li>景品は、表示されている物と、同じ物でなければならない。</li>
<li>景品とちがう高い物を、見本としてかざってはいけない。</li>
<li>カプセルに品名などを書いた紙を入れて、それを景品と交換してはいけない。</li>
<li>たばこ・お酒・金券・刃物・にせのブランド品などは、景品にしてはいけない。</li>
</ul>
<p>つまり、おおむね{SRC['LIMIT']:,}円以下の物を取るために、いくらまで使うか、という見方もできます。ただし、取るまでの楽しさにお金をはらう、という考え方もあります。どちらが正しい、というものではありません。</p>

<h2>計算のしかた</h2>
<ol>
<li>景品を、丸い形や箱の形の集まりとして表します。重さと重心、回りにくさも決めます。</li>
<li>1秒を240こまに分けて、1こまごとに、つめ・景品・床・棒がふれている所を、すべて調べます。</li>
<li>ふれている所ごとに、めりこまないようにおし返す力と、すべりを止めるまさつの力を計算します。まさつは「すべりにくさ × おす力」までしか、はたらきません。</li>
<li>つめは、決めた強さまでしか、とじる力を出せません。それより大きな力がかかると、開きます。</li>
<li>重力（{SRC['G']} m/s²）と、ワイヤーのゆれも加えて、景品とアームを動かします。</li>
</ol>
<p>重さ（N）は「重さの量（kg）× {SRC['G']}」で計算しています。300gのくまなら、0.3 × {SRC['G']} ＝ {0.3 * SRC['G']:.1f}N です。</p>

<h2>このページで決めた設定（めやす）</h2>
{const_table()}

<h2>たしかめクイズ</h2>
<div class="cg-quiz">{"".join(f"<details><summary>{q}</summary><p>{x}</p></details>" for q, x in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>つめの力は、1回の中で、ずっと同じです。本物の機械の力の設定は、調べていません。</li>
<li>景品は、かたい形の集まりです。つめが当たった所のへこみや、着地したときのつぶれは、絵の表現で、計算には入れていません（ふれた所のやわらかさは、少し入れています）。</li>
<li>わっかは、体にしっかりついている物として計算しています。ひもがぐにゃりと曲がる動きは、入れていません。</li>
<li>アームの頭は、かたむかないことにしています。ゆれは、前後左右の動きだけです。</li>
<li>下ろす前に、アームのゆれが止まるのを待ちます。だから、同じ所に下ろせば、同じ結果になります。</li>
<li>実験のくまは1ぴきだけです。まわりの景品にじゃまされることは、ありません。</li>
</ul>

<h2>まとめ：落ちたら「なぜ？」を見てみよう</h2>
<p>クレーンゲームで景品が落ちるのには、理由があります。力が足りないのか、すべったのか、かたむいたのか。落ち方を見れば、つぎにねらう場所のヒントになります。そして、何回で取れたかも、いっしょに数えておきましょう。</p>
"""

REFS = [
    f"警察庁「風俗営業等の規制及び業務の適正化等に関する法律等の解釈運用基準について（通達）」（{SRC['NPA_DATE']}） " + a("https://www.npa.go.jp/laws/notification/seian/hoan/hoantsutatu2/R080701kaisiyaku.pdf") +
    " （「遊技場営業を営む者の禁止行為」の(3)に、クレーンで釣り上げるなどした物品で、小売価格がおおむね1,000円以下のものの取りあつかいが書かれている）",
    "警察庁「遊技場営業について」 " + a("https://www.npa.go.jp/bureau/safetylife/hoan/yugijoueigilyou.html") + " （ゲームセンター等営業に関する、法令遵守のお願い）",
    f"一般社団法人 日本アミューズメント産業協会（JAIA）「アミューズメント施設における景品提供営業のガイドライン」（{SRC['JAIA_MADE']}制定・{SRC['JAIA_REV']}改正） " + a("https://jaia.jp/wp-content/uploads/2023/11/AM_Prize_guideline20220301.pdf") +
    " （景品の価額、景品にしてはいけない物、景品提供の方法）",
    "つめの力・すべりにくさ・景品の重さと大きさ・1回の値段のはじめの値（100円）は、このページで決めた設定（めやす）です。力のつり合い・まさつ・モーメントの式は、力学の基本の式です。",
]

STAGE = r"""
<style>
.panel h2.cg-h{margin:26px 0 10px;padding:0;border:0;font-size:18px;color:var(--ink);display:block}
.panel h2.cg-h:first-child{margin-top:0}
.cg-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#fff4e6;border:1.5px solid #ffc078;border-radius:12px;padding:9px 13px;margin:12px 0 14px;font-size:13.5px;line-height:1.6}
.cg-req b{color:#c2410c;font-size:12.5px;white-space:nowrap}
.cg-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px;overflow-wrap:anywhere}
.cg-seg{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;margin:0 0 8px}
.cg-seg button{border:1.5px solid var(--line);background:#fff;border-radius:12px;padding:8px 4px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink);min-height:44px;line-height:1.3}
.cg-seg button.on{background:#fff0e4;border-color:#e4572e;color:#a8320f}
.cg-seg.lv button{min-height:38px;padding:5px 4px;border-radius:999px;font-size:12.5px}
#cgWrap{position:relative;border-radius:18px 18px 0 0;overflow:hidden;background:#1b1522}
#cgMain{display:block;width:100%;aspect-ratio:16/10;touch-action:pan-y;outline-offset:-3px}
.cg-hud{position:absolute;left:10px;top:10px;color:#fff;background:rgba(27,16,20,.78);border-radius:12px;padding:6px 12px;font-size:11.5px;font-weight:700;line-height:1.35;pointer-events:none}
.cg-hud b{font-size:17px;font-variant-numeric:tabular-nums;margin-left:4px}
.cg-ov{position:absolute;right:10px;top:10px;display:flex;gap:6px}
.cg-ov button{border:0;border-radius:999px;background:rgba(27,16,20,.78);color:#fff;font:inherit;font-weight:800;font-size:12.5px;padding:8px 13px;min-height:40px;cursor:pointer}
.cg-demo{position:absolute;left:50%;bottom:7px;transform:translateX(-50%);background:rgba(255,248,232,.92);color:#8a2d10;font-weight:800;font-size:12px;border-radius:999px;padding:4px 14px;white-space:nowrap;pointer-events:none;box-shadow:0 4px 14px rgba(0,0,0,.35)}
.cg-get{position:absolute;left:0;right:0;bottom:5%;text-align:center;pointer-events:none;color:#fff;text-shadow:0 2px 0 #7a1f08,0 4px 18px rgba(0,0,0,.6);font-weight:900;animation:cgPop .5s cubic-bezier(.2,1.6,.4,1)}
.cg-get b{display:block;font-size:44px;line-height:1.1;color:#ffe27a;-webkit-text-stroke:1.5px #7a1f08;paint-order:stroke fill}
.cg-get span{display:block;font-size:17px}.cg-get small{display:inline-block;background:rgba(27,16,20,.8);border-radius:999px;padding:5px 12px;margin-top:4px;font-size:12px;text-shadow:none}
@keyframes cgPop{from{transform:scale(.4);opacity:0}}
.cg-deck{background:linear-gradient(180deg,#f06a40,#c43f1a 12%,#a93312);border-radius:0 0 18px 18px;padding:12px 12px 14px;box-shadow:inset 0 3px 0 rgba(255,255,255,.35),0 8px 18px rgba(120,45,15,.25)}
.cg-two{display:grid;grid-template-columns:1fr 1fr;gap:14px;max-width:440px;margin:0 auto}
.cg-deck button{font:inherit;cursor:pointer;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent}
.cg-big{border:0;border-radius:20px;min-height:84px;color:#4a2600;font-weight:900;font-size:17px;background:radial-gradient(circle at 40% 18%,#fffbe0,#ffd64a 45%,#e9a800);box-shadow:0 8px 0 #8d5b00,0 12px 16px rgba(0,0,0,.3);touch-action:none;transition:transform .05s,box-shadow .05s}
.cg-big span{display:block;font-size:27px;line-height:1.05}
.cg-big.b2{background:radial-gradient(circle at 40% 18%,#e8fbff,#6fd0ee 45%,#1f97c4);color:#052c3d;box-shadow:0 8px 0 #0f5877,0 12px 16px rgba(0,0,0,.3)}
.cg-deck button.dn,.cg-big:active:not(:disabled){transform:translateY(6px);box-shadow:0 2px 0 #6b3d00!important}
.cg-deck button:disabled{filter:grayscale(.75) brightness(.8);cursor:default}
.cg-deck button.next:not(.dn){animation:cgGlow 1.1s ease-in-out infinite alternate}
@keyframes cgGlow{to{filter:brightness(1.13);outline:4px solid rgba(255,255,255,.6);outline-offset:1px}}
.cg-pad{display:grid;grid-template-columns:repeat(3,54px) minmax(0,1fr);grid-template-rows:46px 46px;gap:8px;max-width:440px;margin:0 auto;align-items:stretch}
.cg-pad button{border:0;border-radius:14px;font-size:20px;font-weight:900;color:#4a2600;background:linear-gradient(180deg,#fff3bf,#ffc93c);box-shadow:0 5px 0 #8d5b00;touch-action:none}
#pU{grid-area:1/2}#pL{grid-area:2/1}#pD{grid-area:2/2}#pR{grid-area:2/3}
#bDrop{grid-area:1/4/3/5;margin-left:8px;border-radius:20px;font-size:21px;background:radial-gradient(circle at 40% 18%,#ffe3e0,#ff6b5e 45%,#d92c20);color:#fff;text-shadow:0 1px 2px rgba(110,10,0,.6);box-shadow:0 8px 0 #7d140b;touch-action:manipulation}
#bDrop small{display:block;font-size:11.5px}
.cg-msg{margin:12px 0 0;background:#fff7ea;border-left:5px solid #f0a95a;border-radius:10px;padding:10px 13px;font-size:14px;line-height:1.7;min-height:44px;overflow-wrap:anywhere}
.cg-msg.ok{background:#e9f9ef;border-color:#25a469}.cg-msg.near{background:#fff0d6;border-color:#f08c00}.cg-msg.info{background:#eef5ff;border-color:#3f83e6}
.cg-row{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 0}
.cg-row button,.cg-b{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:9px 14px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink);min-height:44px}
.cg-row button:disabled{opacity:.42;cursor:default}
.cg-row button.on{background:#fff0e4;border-color:#e4572e;color:#a8320f}
.cg-b.go{background:#e4572e;border-color:#e4572e;color:#fff;font-size:15px;padding:10px 22px}
.cg-b.next{border-color:#1f8f68;background:#e6f7ef;color:#10583f}
.cg-how{font-size:13.5px;line-height:1.7;margin:10px 0 0;color:var(--ink)}
.cg-sum{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:8px;margin-top:10px}
.cg-sum.four{grid-template-columns:repeat(4,minmax(0,1fr))}.cg-sum div{background:#fdf3e6;border-radius:12px;padding:10px 6px;text-align:center;min-width:0}
.cg-sum span{display:block;font-size:11.5px;color:#6b4a34;font-weight:700}
.cg-sum b{display:block;font-size:19px;color:#8a2d10;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
.cg-sum b.ok{color:#12734f}.cg-sum b.mid{color:#a85b00}.cg-sum b.no{color:#a82020}
.cg-sum small{display:block;font-size:11px;color:#6b4a34}
.cg-price{display:flex;flex-wrap:wrap;align-items:center;gap:8px;font-weight:800;font-size:13.5px}
.cg-price input{width:92px;font:inherit;font-size:16px;font-weight:800;text-align:right;padding:8px 10px;border:1.5px solid var(--line);border-radius:10px}
.cg-shelf{display:grid;grid-template-columns:repeat(auto-fill,minmax(62px,1fr));gap:0 6px;margin-top:12px;background:linear-gradient(180deg,#8d5a35,#6c4225);border-radius:14px;padding:10px 10px 6px;box-shadow:inset 0 6px 14px rgba(30,10,0,.45)}
.cg-shelf div{text-align:center;border-bottom:6px solid #c08a58;margin-bottom:6px}.cg-shelf img{width:100%;max-width:84px;display:block;margin:0 auto -4px;filter:drop-shadow(0 5px 4px rgba(20,5,0,.45))}.cg-shelf small{display:inline-block;background:#fff6e2;color:#5b3214;border-radius:6px;font-size:11px;font-weight:800;padding:0 7px;position:relative;top:4px}.cg-shelf p{grid-column:1/-1;margin:10px;color:#ffe9cc;font-size:13px;font-weight:700}
.cg-bill{background:#fffdf6;border:1.5px dashed #c9a27a;border-radius:12px;padding:12px 15px;margin-top:12px;font-size:14px;line-height:1.75}.cg-bill p{margin:6px 0}.cg-bill strong{color:#a8320f}
#cgLab{display:block;width:100%;aspect-ratio:16/10;border-radius:14px;border:1px solid #e3c4a4;touch-action:pan-y}
#cgMap{display:block;width:100%;max-width:560px;margin:0 auto;aspect-ratio:15/11;border-radius:12px;border:1px solid #e3c4a4;cursor:pointer;touch-action:manipulation}
.cg-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4px 20px;margin-top:10px}
.cg-sl label{display:flex;justify-content:space-between;gap:8px;font-weight:800;font-size:13px}.cg-sl label b{color:#a8320f;font-variant-numeric:tabular-nums;white-space:nowrap}
.cg-sl input{width:100%;height:34px;accent-color:#e4572e;touch-action:pan-y}
.cg-time{display:flex;align-items:center;gap:10px;margin-top:8px;font-size:12.5px;font-weight:800}.cg-time input{flex:1;min-width:0;height:34px;accent-color:#1160d0;touch-action:pan-y}
.cg-hint{font-size:13px;color:var(--ink-2);margin:8px 0;line-height:1.7}
.cg-lg{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:12.5px;font-weight:800;margin:8px 0}.cg-lg i{display:inline-block;width:20px;height:20px;border-radius:5px;margin-right:5px;vertical-align:-5px;text-align:center;font-style:normal;line-height:20px}
.cg-eq{background:#fff4e6;border-radius:10px;padding:10px 14px;font-weight:800;text-align:center}
.article .seo-refs li{overflow-wrap:anywhere}.article .tbl-scroll{overflow-x:auto}.article h3{font-size:16px;margin:18px 0 6px}
.cg-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}.cg-quiz summary{cursor:pointer;font-weight:700}.cg-quiz p{margin:8px 0 2px}
[hidden]{display:none!important}
@media (max-width:640px){#cgMain{aspect-ratio:1/1.12}#cgLab{aspect-ratio:1/1.12}.cg-grid{grid-template-columns:1fr}.cg-sum{grid-template-columns:repeat(2,minmax(0,1fr))}.cg-sum.four{grid-template-columns:repeat(2,minmax(0,1fr))}.cg-sum.odd div:first-child{grid-column:1/-1}.cg-get b{font-size:36px}}
@media (prefers-reduced-motion:reduce){.cg-get,.cg-deck button.next{animation:none!important}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <div class="cg-seg" role="group" aria-label="台をえらぶ">
      <button type="button" data-st="0" class="on" aria-pressed="true">ぬいぐるみ<br>の山</button>
      <button type="button" data-st="1" aria-pressed="false">2本の棒<br>と箱</button>
      <button type="button" data-st="2" aria-pressed="false">わっか<br>引っかけ</button>
    </div>
    <div class="cg-seg lv" role="group" aria-label="むずかしさをえらぶ">
      <button type="button" data-lv="0" class="on" aria-pressed="true">やさしい</button>
      <button type="button" data-lv="1" aria-pressed="false">ふつう</button>
      <button type="button" data-lv="2" aria-pressed="false">むずかしい</button>
    </div>
    <div id="cgWrap">
      <canvas id="cgMain" tabindex="0" aria-label="クレーンゲームの台。矢印キーでアームを動かし、スペースキーで下ろします"></canvas>
      <div class="cg-hud">この1こに<b id="hN">0回</b><br>つもりのお金<b id="hY">0円</b></div>
      <div class="cg-ov"><button type="button" id="cgSide" aria-pressed="false">👁 よこから</button><button type="button" id="cgSnd" aria-label="音" aria-pressed="false">🔇</button></div>
      <div class="cg-demo" id="cgDemo">見本の うごき中　ボタンで スタート</div>
      <div class="cg-get" id="cgGet" hidden><b id="cgGetT"></b><span id="cgGetS"></span><small id="cgGetN"></small></div>
      <p id="cgNo3d" hidden style="color:#fff;padding:20px">この端末では、3Dの絵が出せません。下の「実験」は使えます。</p>
    </div>
    <div class="cg-deck">
      <div class="cg-pad" id="cgPad">
        <button type="button" id="pU" aria-label="おくへ">▲</button><button type="button" id="pL" aria-label="左へ">◀</button><button type="button" id="pD" aria-label="手前へ">▼</button><button type="button" id="pR" aria-label="右へ">▶</button>
        <button type="button" id="bDrop" disabled>下ろす<small>きまったら おす</small></button>
      </div>
      <div class="cg-two" id="cgTwo" hidden>
        <button type="button" class="cg-big" id="bX"><span>→</span>① よこ</button>
        <button type="button" class="cg-big b2" id="bZ" disabled><span>↑</span>② おく</button>
      </div>
    </div>
    <p class="cg-msg" id="cgMsg" aria-live="polite">ボタンを おすと、スタートします。</p>
    <div class="cg-row"><button type="button" id="bRe" disabled>🔁 もう一度見る（力の矢印つき）</button><button type="button" id="bNew">🧺 ならべなおす</button></div>
    <p class="cg-how" id="cgHow"></p>

    <h2 class="cg-h">使ったつもりのお金</h2>
    <div class="cg-price"><label for="cgPrice">1回の値段（自分できめる）</label><span><input type="number" id="cgPrice" min="0" max="10000" step="10" inputmode="numeric"> 円</span></div>
    <div class="cg-sum odd">
      <div><span>合計</span><b id="sYen">0円</b><small>本当のお金は 0円</small></div>
      <div><span>遊んだ回数</span><b id="sPlays">0回</b><small>ぜんぶの台</small></div>
      <div><span>取れた数</span><b id="sGot">0こ</b><small>ぜんぶの台</small></div>
      <div><span>1こあたり</span><b id="sPer">—</b><small id="sPerN"></small></div>
      <div><span>いちばん少ない回数</span><b id="sBest">—</b><small id="sBestN"></small></div>
    </div>
    <div class="cg-shelf" id="cgShelf"></div>
    <div class="cg-row"><button type="button" id="bEnd">🧾 おしまいにして まとめを見る</button></div>
    <div class="cg-bill" id="cgBill" hidden></div>

    <h2 class="cg-h">実験：なぜ、すべり落ちるの？</h2>
    <div class="cg-row" style="margin:0 0 10px" role="group" aria-label="ためす条件">
      <button type="button" data-pre="base" class="on">きほん</button><button type="button" data-pre="weak">つめが弱い</button><button type="button" data-pre="slip">つるつる</button><button type="button" data-pre="head">重心が横</button><button type="button" data-pre="edge">はしをねらう</button>
    </div>
    <canvas id="cgLab" role="img" aria-label="真横から見た、つめとくまのぬいぐるみ。赤い矢印は重さ、青い矢印はつめの力"></canvas>
    <div class="cg-time"><label for="lS">時間</label><input type="range" id="lS" min="0" max="100" value="0"><button type="button" class="cg-b" id="lKey">📌 だいじな所</button></div>
    <p class="cg-msg" id="lT"></p>
    <div class="cg-sum four">
      <div><span>けっか</span><b id="lR">—</b></div>
      <div><span>重さ</span><b id="lW">—</b><small>下向き</small></div>
      <div><span>つめの上向きの力</span><b id="lU">—</b><small>📌の時</small></div>
      <div><span>まさつの使いぐあい</span><b id="lM">—</b><small>100%で すべる</small></div>
    </div>
    <div class="cg-row"><button type="button" class="cg-b go" id="lGo">▶ つかんでみる</button><button type="button" id="lSpd" aria-pressed="false">🐢 ゆっくり</button></div>
    <div class="cg-grid">
      <div class="cg-sl"><label for="lCom"><span>重心の位置</span><b id="lComV"></b></label><input type="range" id="lCom" min="-4.5" max="4.5" step="0.5"></div>
      <div class="cg-sl"><label for="lF"><span>つめの力（1本）</span><b id="lFV"></b></label><input type="range" id="lF" min="0.2" max="3" step="0.1"></div>
      <div class="cg-sl"><label for="lOpen"><span>つめの開き（先のはば）</span><b id="lOpenV"></b></label><input type="range" id="lOpen" min="0.3" max="0.8" step="0.02"></div>
      <div class="cg-sl"><label for="lMu"><span>すべりにくさ</span><b id="lMuV"></b></label><input type="range" id="lMu" min="0.02" max="0.8" step="0.02"></div>
      <div class="cg-sl"><label for="lDx"><span>ねらう場所 <small id="lDz"></small></span><b id="lDxV"></b></label><input type="range" id="lDx" min="-7" max="7" step="0.5"></div>
    </div>

    <h2 class="cg-h">ねらう場所の 結果の地図</h2>
    <p class="cg-hint">上から見た図です（うすい線が くま。下が手前）。同じ条件で、ねらう場所だけを変えて、1か所ずつ計算します。</p>
    <canvas id="cgMap" role="img" aria-label="ねらう場所ごとの結果の地図。丸は持ち上がった、三角はとちゅうで落ちた、ばつは上がらない"></canvas>
    <div class="cg-lg"><span><i style="background:#3aa981;color:#fff">○</i>持ち上がった</span><span><i style="background:#ffc56b;color:#7a4300">△</i>とちゅうで落ちた</span><span><i style="background:#efe3d6;color:#7c6a59">×</i>上がらない</span><span><i style="border:3px solid #d21f1f;width:14px;height:14px;vertical-align:-3px"></i>いまの ねらい</span></div>
    <button type="button" class="cg-b" id="mGo">🗺️ 地図をつくる</button>
    <p class="cg-hint" id="mT" aria-live="polite"></p>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

PHYS = r"""
// ---------- 物理（cm・kg・秒。力は kg·cm/s² ＝ 0.01 N）。乱数は使わない ----------
const DT = 1 / 240, GR = 980;
const PH = (() => {
  const hyp = (a, b, c) => Math.sqrt(a * a + b * b + (c === undefined ? 0 : c * c));
  // カプセル w が、中心 p・半径 R の球の外にあるか（はやく見わけるため）
  const far = (w, p, R) => { const mx = (w[0] + w[3]) / 2 - p[0], my = (w[1] + w[4]) / 2 - p[1], mz = (w[2] + w[5]) / 2 - p[2], dx = w[3] - w[0], dy = w[4] - w[1], dz = w[5] - w[2], q = R + w[6] + Math.sqrt(dx * dx + dy * dy + dz * dz) / 2 + .2; return mx * mx + my * my + mz * mz > q * q; };
  // カプセル = [ax,ay,az,bx,by,bz,r]（球は a=b）。箱 = [hx,hy,hz]
  function quatMat(q, R) { const x = q[0], y = q[1], z = q[2], w = q[3];
    R[0] = 1 - 2 * (y * y + z * z); R[1] = 2 * (x * y - z * w); R[2] = 2 * (x * z + y * w);
    R[3] = 2 * (x * y + z * w); R[4] = 1 - 2 * (x * x + z * z); R[5] = 2 * (y * z - x * w);
    R[6] = 2 * (x * z - y * w); R[7] = 2 * (y * z + x * w); R[8] = 1 - 2 * (x * x + y * y); }
  function makeBody(def, pose) {
    const c = def.com, b = { def, m: def.m, im: 1 / def.m, p: [0, 0, 0], q: pose.q.slice(), v: [0, 0, 0], w: [0, 0, 0], R: new Float64Array(9), ii: [0, 0, 0], caps: [], W: [], box: null, br: 0, rest: 0, out: false, sleep: false, yMax: 0 };
    let sx = 0, sy = 0, sz = 0, vol = 0;
    if (def.box) { const h = def.box; b.box = h; b.boxc = [-c[0], -c[1], -c[2]]; sx = (h[1] * h[1] + h[2] * h[2]) / 3; sy = (h[0] * h[0] + h[2] * h[2]) / 3; sz = (h[0] * h[0] + h[1] * h[1]) / 3; vol = 1; b.br = hyp(h[0], h[1], h[2]) + hyp(c[0], c[1], c[2]); }
    for (const k of def.caps || []) {
      const l = [k[0] - c[0], k[1] - c[1], k[2] - c[2], k[3] - c[0], k[4] - c[1], k[5] - c[2], k[6]]; b.caps.push(l); b.W.push(new Float64Array(7));
      const r = k[6], n = 3; for (let i = 0; i < n; i++) { const t = i / (n - 1), x = l[0] + (l[3] - l[0]) * t, y = l[1] + (l[4] - l[1]) * t, z = l[2] + (l[5] - l[2]) * t, V = r * r * r, d = .4 * r * r; if (!def.box) { sx += V * (y * y + z * z + d); sy += V * (x * x + z * z + d); sz += V * (x * x + y * y + d); vol += V; } }
      b.br = Math.max(b.br, hyp(l[0], l[1], l[2]) + r, hyp(l[3], l[4], l[5]) + r);
    }
    b.ii = [vol / (sx * b.m), vol / (sy * b.m), vol / (sz * b.m)];
    quatMat(b.q, b.R); const R = b.R;   // pose.p は「モデルの原点」の場所
    b.p = [pose.p[0] + R[0] * c[0] + R[1] * c[1] + R[2] * c[2], pose.p[1] + R[3] * c[0] + R[4] * c[1] + R[5] * c[2], pose.p[2] + R[6] * c[0] + R[7] * c[1] + R[8] * c[2]];
    upd(b); return b;
  }
  function upd(b) { quatMat(b.q, b.R); const R = b.R, p = b.p;
    for (let i = 0; i < b.caps.length; i++) { const l = b.caps[i], w = b.W[i];
      w[0] = p[0] + R[0] * l[0] + R[1] * l[1] + R[2] * l[2]; w[1] = p[1] + R[3] * l[0] + R[4] * l[1] + R[5] * l[2]; w[2] = p[2] + R[6] * l[0] + R[7] * l[1] + R[8] * l[2];
      w[3] = p[0] + R[0] * l[3] + R[1] * l[4] + R[2] * l[5]; w[4] = p[1] + R[3] * l[3] + R[4] * l[4] + R[5] * l[5]; w[5] = p[2] + R[6] * l[3] + R[7] * l[4] + R[8] * l[5]; w[6] = l[6]; } }

  // つめの形（根もとの軸からみた 半径方向 r・上下 y）。閉じたとき th=0、開くと外へ回る
  const SHAPE = { 3: [[0, 0], [5.4, -3.4], [5.2, -7.8], [-.6, -11.6]], 2: [[0, 0], [6.4, -2.2], [6.6, -6.6], [-1.2, -12.2]] };
  const TIPW = { 3: 1.3, 2: 1.3 }, PR = .42, HUB = 1.8;

  // 力がかかる相手（k: -1=動かない・0=景品・1=つめ・2=アームの頭）
  class Side { constructor() { this.k = -1; this.i = 0; this.b = null; this.rx = 0.1; this.ry = 0.1; this.rz = 0.1; this.ax = 0.1; this.az = 0.1; } }
  const CL = [-1, 0, 1, 2].map(i => ({ claw: i }));
  class World {
    constructor(cfg) { // cfg: {n:2|3, F(N), open(rad), mu, muF, muB, W,D, chute:{x0,x1,z0,z1,h}, floor:true|false, bars:[caps], walls:[{c,h}], home:[x,z], top}
      this.c = cfg; this.bodies = []; this.head = { p: [cfg.home[0], cfg.top, cfg.home[1]], v: [0, 0, 0] }; this.car = { x: cfg.home[0], z: cfg.home[1], vx: 0, vz: 0 }; this.winch = cfg.top; this.wv = 0; this.T = 0; this.slack = 0; this.brake = 0;
      this.th = []; this.om = []; this.az = []; for (let i = 0; i < cfg.n; i++) { this.th.push(.12); this.om.push(0); this.az.push(cfg.n === 3 ? Math.PI / 2 + i * TAU3 : i * Math.PI); }
      this.closeCmd = 0; this.pool = [[], []]; this.cache = new Map(); this.steps = 0; this.M = 1.3; this.Ip = 7; this.contacts = []; this.pw = []; for (let i = 0; i < cfg.n; i++) this.pw.push([new Float64Array(7), new Float64Array(7), new Float64Array(7), new Float64Array(7)]);
      this.updClaw(); }
    add(def, pose) { const b = makeBody(def, pose); b.id = this.bodies.length; this.bodies.push(b); return b; }
    updClaw() { const S = SHAPE[this.c.n], h = this.head.p;
      for (let i = 0; i < this.th.length; i++) { const a = this.az[i], ca = Math.cos(a), sa = Math.sin(a), c = Math.cos(this.th[i]), s = Math.sin(this.th[i]);
        const P = S.map(([r, y]) => { const rr = HUB + r * c - y * s, yy = y * c + r * s; return [h[0] + ca * rr, h[1] + yy, h[2] + sa * rr]; });
        for (let k = 0; k < 3; k++) { const w = this.pw[i][k]; w[0] = P[k][0]; w[1] = P[k][1]; w[2] = P[k][2]; w[3] = P[k + 1][0]; w[4] = P[k + 1][1]; w[5] = P[k + 1][2]; w[6] = PR; }
        const t = P[3], w = this.pw[i][3], u = this.c.tw || TIPW[this.c.n]; w[0] = t[0] - sa * u; w[1] = t[1]; w[2] = t[2] + ca * u; w[3] = t[0] + sa * u; w[4] = t[1]; w[5] = t[2] - ca * u; w[6] = PR; } }
    // ---- 当たりの検出 ----
    push(A, B, px, py, pz, nx, ny, nz, dep, mu, key, soft) { if (dep < -.12) return; const pool = this.pool[this.steps & 1]; let c = pool[this.contacts.length]; if (!c) { c = { A: null, B: null, a: new Side(), b: new Side(), px: 0.1, py: 0.1, pz: 0.1, nx: 0.1, ny: 0.1, nz: 0.1, dep: 0.1, mu: 0.1, key: 0.1, soft: 0, jn: 0.1, jt: 0.1, ju: 0.1, tx: 0.1, ty: 0.1, tz: 0.1, ux: 0.1, uy: 0.1, uz: 0.1, mn: 0.1, mt: 0.1, mu2: 0.1, br: 0.1, ms: 0.1, is: 0.1 }; pool.push(c); }
      c.A = A; c.B = B; c.px = px; c.py = py; c.pz = pz; c.nx = nx; c.ny = ny; c.nz = nz; c.dep = dep; c.mu = mu; c.key = key; c.soft = soft; c.jn = 0; c.jt = 0; c.ju = 0; this.contacts.push(c); }
    capcap(A, B, a, b, mu, key, soft) { // 線分どうしのいちばん近い所（n は B→A）
      const d1x = a[3] - a[0], d1y = a[4] - a[1], d1z = a[5] - a[2], d2x = b[3] - b[0], d2y = b[4] - b[1], d2z = b[5] - b[2], rx = a[0] - b[0], ry = a[1] - b[1], rz = a[2] - b[2];
      const aa = d1x * d1x + d1y * d1y + d1z * d1z, e = d2x * d2x + d2y * d2y + d2z * d2z, f = d2x * rx + d2y * ry + d2z * rz; let s, t; const cl = v => v < 0 ? 0 : v > 1 ? 1 : v;
      if (aa < 1e-9 && e < 1e-9) { s = t = 0; } else if (aa < 1e-9) { s = 0; t = cl(f / e); } else { const c = d1x * rx + d1y * ry + d1z * rz; if (e < 1e-9) { t = 0; s = cl(-c / aa); } else { const bb = d1x * d2x + d1y * d2y + d1z * d2z, den = aa * e - bb * bb; s = den > 1e-9 * aa * e ? cl((bb * f - c * e) / den) : .5; t = (bb * s + f) / e; if (t < 0) { t = 0; s = cl(-c / aa); } else if (t > 1) { t = 1; s = cl((bb - c) / aa); } } }
      const px = a[0] + d1x * s, py = a[1] + d1y * s, pz = a[2] + d1z * s, qx = b[0] + d2x * t, qy = b[1] + d2y * t, qz = b[2] + d2z * t; let nx = px - qx, ny = py - qy, nz = pz - qz; const d = hyp(nx, ny, nz), R = a[6] + b[6]; if (d > R + .12) return;
      if (d < 1e-6) { nx = 0; ny = 1; nz = 0; } else { nx /= d; ny /= d; nz /= d; }
      const g = b[6] + (d - R) / 2; this.push(A, B, qx + nx * g, qy + ny * g, qz + nz * g, nx, ny, nz, R - d, mu, key, soft); }
    // カプセル（A側）と 箱（中心 c・回転 R・半分の大きさ h）。n は 箱→カプセル
    capbox(A, B, a, c, R, h, mu, key, soft, flip) {
      const L = (x, y, z) => { x -= c[0]; y -= c[1]; z -= c[2]; return [R[0] * x + R[3] * y + R[6] * z, R[1] * x + R[4] * y + R[7] * z, R[2] * x + R[5] * y + R[8] * z]; };
      const p = L(a[0], a[1], a[2]), q = L(a[3], a[4], a[5]), r = a[6]; let t0 = 0, t1 = 1; const d = [q[0] - p[0], q[1] - p[1], q[2] - p[2]];
      for (let i = 0; i < 3; i++) { const H = h[i] + r + .1; if (Math.abs(d[i]) < 1e-9) { if (p[i] < -H || p[i] > H) return; } else { let u = (-H - p[i]) / d[i], v = (H - p[i]) / d[i]; if (u > v) { const w = u; u = v; v = w; } if (u > t0) t0 = u; if (v < t1) t1 = v; if (t0 > t1) return; } }
      const len = hyp(d[0], d[1], d[2]), ins = len > 0 ? Math.min((t1 - t0) * .45, (r + .12) / len) : 0; let ts;
      if (len < 1e-6) ts = [0]; else { const a0 = t0 > 0 ? t0 + ins : 0, a1 = t1 < 1 ? t1 - ins : 1; ts = (a1 - a0) * len < .6 ? [(a0 + a1) / 2] : [a0, (a0 + a1) / 2, a1]; }
      ts.forEach((t, i) => { const x = p[0] + d[0] * t, y = p[1] + d[1] * t, z = p[2] + d[2] * t; const cx = Math.max(-h[0], Math.min(h[0], x)), cy = Math.max(-h[1], Math.min(h[1], y)), cz = Math.max(-h[2], Math.min(h[2], z)); let nx = x - cx, ny = y - cy, nz = z - cz, D = hyp(nx, ny, nz), sd;
        if (D > 1e-6) { nx /= D; ny /= D; nz /= D; sd = D; } else { const ex = h[0] - Math.abs(x), ey = h[1] - Math.abs(y), ez = h[2] - Math.abs(z); nx = ny = nz = 0; if (ex < ey && ex < ez) { nx = Math.sign(x) || 1; sd = -ex; } else if (ey < ez) { ny = Math.sign(y) || 1; sd = -ey; } else { nz = Math.sign(z) || 1; sd = -ez; } }
        if (sd > r + .12) return; const wx = R[0] * nx + R[1] * ny + R[2] * nz, wy = R[3] * nx + R[4] * ny + R[5] * nz, wz = R[6] * nx + R[7] * ny + R[8] * nz, sx = x - nx * sd, sy = y - ny * sd, sz = z - nz * sd;
        const X = c[0] + R[0] * sx + R[1] * sy + R[2] * sz, Y = c[1] + R[3] * sx + R[4] * sy + R[5] * sz, Z = c[2] + R[6] * sx + R[7] * sy + R[8] * sz;
        if (flip) this.push(B, A, X, Y, Z, -wx, -wy, -wz, r - sd, mu, key + i, soft); else this.push(A, B, X, Y, Z, wx, wy, wz, r - sd, mu, key + i, soft); }); }
    detect() {
      const C = this.c, N = this.bodies.length; this.contacts.length = 0; const I9 = ID;
      for (let i = 0; i < N; i++) { const b = this.bodies[i]; if (b.out) continue; const p = b.p, br = b.br, kb = i * 1e6, zz = b.sleep;
        // ゆか・かべ
        const inCh = C.chute, plane = (x, y, z, r, key) => { // 点（半径 r の球）
          if (C.floor && y - r < .12 && y > -3 && !(inCh && x > inCh.x0 && x < inCh.x1 && z > inCh.z0 && z < inCh.z1)) this.push(b, null, x, 0, z, 0, 1, 0, r - y, C.muF, key, 1);
          if (x - r < -C.W + .12) this.push(b, null, -C.W, y, z, 1, 0, 0, -C.W - x + r, .25, key + 1, 1); if (x + r > C.W - .12) this.push(b, null, C.W, y, z, -1, 0, 0, x + r - C.W, .25, key + 2, 1);
          if (z - r < -C.D + .12) this.push(b, null, x, y, -C.D, 0, 0, 1, -C.D - z + r, .25, key + 3, 1); if (z + r > C.D - .12) this.push(b, null, x, y, C.D, 0, 0, -1, z + r - C.D, .25, key + 4, 1); };
        const near = p[1] < br + 1 || Math.abs(p[0]) + br > C.W || Math.abs(p[2]) + br > C.D;
        if (near && !zz) for (let k = 0; k < b.W.length; k++) { const w = b.W[k]; plane(w[0], w[1], w[2], w[6], kb + k * 20); if (w[0] !== w[3] || w[1] !== w[4] || w[2] !== w[5]) plane(w[3], w[4], w[5], w[6], kb + k * 20 + 10); }
        let bc = null; if (b.box) { const R = b.R, o = b.boxc, h = b.box; bc = [p[0] + R[0] * o[0] + R[1] * o[1] + R[2] * o[2], p[1] + R[3] * o[0] + R[4] * o[1] + R[5] * o[2], p[2] + R[6] * o[0] + R[7] * o[1] + R[8] * o[2]]; b.bc = bc;
          if (near && !zz) for (let k = 0; k < 8; k++) { const x = (k & 1 ? 1 : -1) * h[0], y = (k & 2 ? 1 : -1) * h[1], z = (k & 4 ? 1 : -1) * h[2]; plane(bc[0] + R[0] * x + R[1] * y + R[2] * z, bc[1] + R[3] * x + R[4] * y + R[5] * z, bc[2] + R[6] * x + R[7] * y + R[8] * z, .05, kb + 5000 + k * 10); } }
        if (!zz) (C.walls || []).forEach((wl, j) => { if (Math.abs(p[0] - wl.c[0]) > wl.h[0] + br || Math.abs(p[1] - wl.c[1]) > wl.h[1] + br || Math.abs(p[2] - wl.c[2]) > wl.h[2] + br) return; for (let k = 0; k < b.W.length; k++) this.capbox(b, null, b.W[k], wl.c, I9, wl.h, C.muW || .12, kb + 6000 + j * 200 + k * 4, 1, false); });
        if (!zz) (C.bars || []).forEach((w, j) => { if (bc) this.capbox(null, b, w, bc, b.R, b.box, C.muB, kb + 8000 + j * 4, 0, true); for (let k = 0; k < b.W.length; k++) this.capcap(b, null, b.W[k], w, C.muB, kb + 8100 + j * 40 + k, 1); });
        // 景品どうし
        for (let j = i + 1; j < N; j++) { const o = this.bodies[j]; if (o.out || (zz && o.sleep)) continue; const dx = o.p[0] - p[0], dy = o.p[1] - p[1], dz = o.p[2] - p[2], s = br + o.br; if (dx * dx + dy * dy + dz * dz > s * s) continue;
          for (let k = 0; k < b.W.length; k++) { const u = b.W[k]; if (!far(u, o.p, o.br)) for (let l = 0; l < o.W.length; l++) { const v = o.W[l]; this.capcap(b, o, u, v, C.muP || .55, kb + 10000 + j * 1000 + k * 30 + l, 1); } } }
        // つめ
        const h = this.head.p, reach = br + 16; if (Math.abs(p[0] - h[0]) < reach && Math.abs(p[2] - h[2]) < reach && p[1] + br > h[1] - 17) {
          for (let c = 0; c < this.th.length; c++) for (let s = 0; s < 4; s++) { const w = this.pw[c][s]; if (far(w, p, br)) continue; const kk = kb + 400000 + c * 20000 + s * 400;
            if (bc) this.capbox(CL[c + 1], b, w, bc, b.R, b.box, C.mu, kk, 0, false); for (let k = 0; k < b.W.length; k++) this.capcap(CL[c + 1], b, w, b.W[k], b.def.muK ? C.mu * b.def.muK : C.mu, kk + 10 + k, b.def.hard ? 0 : 2); }
          const hw = [h[0], h[1] + .5, h[2], h[0], h[1] + 2, h[2], 2.6]; if (bc) this.capbox(CL[0], b, hw, bc, b.R, b.box, .3, kb + 900000, 0, false); for (let k = 0; k < b.W.length; k++) this.capcap(CL[0], b, hw, b.W[k], .3, kb + 900010 + k, 2); } }
      // つめ と 棒・ゆか・しきり
      for (let c = 0; c < this.th.length; c++) for (let s = 0; s < 4; s++) { const w = this.pw[c][s], kk = 9e8 + c * 1000 + s * 100; (C.bars || []).forEach((b, j) => this.capcap(CL[c + 1], null, w, b, .2, kk + j, 0));
        if (s === 3 && C.floor) for (let e = 0; e < 2; e++) { const y = w[e * 3 + 1]; if (y - PR < .1 && y > -2) this.push(CL[c + 1], null, w[e * 3], 0, w[e * 3 + 2], 0, 1, 0, PR - y, .2, kk + 50 + e, 0); } }
    }
    // ---- 力の計算 ----
    side(o, A, x, y, z) { if (!A || A.sleep) { o.k = -1; return; } if (A.claw !== undefined) { if (A.claw < 0) { o.k = 2; return; } const a = this.az[A.claw], h = this.head.p; o.k = 1; o.i = A.claw; o.rx = x - h[0] - Math.cos(a) * HUB; o.ry = y - h[1]; o.rz = z - h[2] - Math.sin(a) * HUB; o.ax = -Math.sin(a); o.az = Math.cos(a); return; } o.k = 0; o.b = A; o.rx = x - A.p[0]; o.ry = y - A.p[1]; o.rz = z - A.p[2]; }
    vel(s, o) { if (s.k < 0) { o[0] = o[1] = o[2] = 0; return; } if (s.k === 0) { const v = s.b.v, w = s.b.w; o[0] = v[0] + w[1] * s.rz - w[2] * s.ry; o[1] = v[1] + w[2] * s.rx - w[0] * s.rz; o[2] = v[2] + w[0] * s.ry - w[1] * s.rx; return; }
      const v = this.head.v; o[0] = v[0]; o[1] = v[1]; o[2] = v[2]; if (s.k === 1) { const w = this.om[s.i]; o[0] += w * (-s.az * s.ry); o[1] += w * (s.az * s.rx - s.ax * s.rz); o[2] += w * s.ax * s.ry; } }
    // om の向き: th がふえる = 開く。軸 = (ax,0,az)
    k(s, nx, ny, nz) { if (s.k < 0) return 0; if (s.k === 2) return 1 / this.M; const cx = s.ry * nz - s.rz * ny, cy = s.rz * nx - s.rx * nz, cz = s.rx * ny - s.ry * nx; if (s.k === 0) { const b = s.b, R = b.R, ii = b.ii, a = R[0] * cx + R[3] * cy + R[6] * cz, d = R[1] * cx + R[4] * cy + R[7] * cz, e = R[2] * cx + R[5] * cy + R[8] * cz; return b.im + a * a * ii[0] + d * d * ii[1] + e * e * ii[2]; }
      const q = s.ax * cx + s.az * cz; return 1 / this.M + q * q / this.Ip; }
    imp(s, x, y, z) { if (s.k < 0) return; if (s.k === 0) { const b = s.b, v = b.v, w = b.w, R = b.R, ii = b.ii; v[0] += x * b.im; v[1] += y * b.im; v[2] += z * b.im; const cx = s.ry * z - s.rz * y, cy = s.rz * x - s.rx * z, cz = s.rx * y - s.ry * x, a = (R[0] * cx + R[3] * cy + R[6] * cz) * ii[0], d = (R[1] * cx + R[4] * cy + R[7] * cz) * ii[1], e = (R[2] * cx + R[5] * cy + R[8] * cz) * ii[2]; w[0] += R[0] * a + R[1] * d + R[2] * e; w[1] += R[3] * a + R[4] * d + R[5] * e; w[2] += R[6] * a + R[7] * d + R[8] * e; return; }
      const v = this.head.v, m = 1 / this.M; v[0] += x * m; v[1] += y * m; v[2] += z * m; if (s.k === 1) { const cx = s.ry * z - s.rz * y, cz = s.rx * y - s.ry * x; this.om[s.i] += (s.ax * cx + s.az * cz) / this.Ip; } }
    step() {
      const C = this.c, H = this.head, dt = DT, M = this.M; this.steps++;
      this.detect(); this.wake(); const cs = this.contacts, old = this.cache, v1 = V1, v2 = V2;
      // 重力・ワイヤーのゆれ
      for (const b of this.bodies) if (!b.out && !b.sleep) { b.v[1] -= GR * dt; const d = 1 - (b.def.spin || 1.2) * dt; b.w[0] *= d; b.w[1] *= d; b.w[2] *= d; b.v[0] *= 1 - .15 * dt; b.v[2] *= 1 - .15 * dt; }
      const L = C.top + 14 - H.p[1], T = Math.min(this.T, 40 * GR); H.v[1] -= GR * dt; const kx = T / (L * M); H.v[0] += (-(H.p[0] - this.car.x) * kx - (H.v[0] - this.car.vx) * (1.7 + this.brake)) * dt; H.v[2] += (-(H.p[2] - this.car.z) * kx - (H.v[2] - this.car.vz) * (1.7 + this.brake)) * dt;
      // 当たりの下ごしらえ
      for (const c of cs) { this.side(c.a, c.A, c.px, c.py, c.pz); this.side(c.b, c.B, c.px, c.py, c.pz); let tx, ty, tz; if (Math.abs(c.ny) < .8) { tx = -c.nz; ty = 0; tz = c.nx; } else { tx = 0; ty = c.nz; tz = -c.ny; } const l = hyp(tx, ty, tz); tx /= l; ty /= l; tz /= l; c.tx = tx; c.ty = ty; c.tz = tz; c.ux = c.ny * tz - c.nz * ty; c.uy = c.nz * tx - c.nx * tz; c.uz = c.nx * ty - c.ny * tx;
        c.mn = 1 / (this.k(c.a, c.nx, c.ny, c.nz) + this.k(c.b, c.nx, c.ny, c.nz)); c.mt = 1 / (this.k(c.a, tx, ty, tz) + this.k(c.b, tx, ty, tz)); c.mu2 = 1 / (this.k(c.a, c.ux, c.uy, c.uz) + this.k(c.b, c.ux, c.uy, c.uz));
        const hz = c.soft === 2 ? 14 : c.soft ? 22 : 50, z = c.soft ? 2 : 5, om = 2 * Math.PI * hz, a1 = 2 * z + dt * om, a2 = dt * om * a1, a3 = 1 / (1 + a2); c.br = om / a1; c.ms = a2 * a3; c.is = a3;
        const o = old.get(c.key); if (o) { c.jn = o.jn * .95; c.jt = o.jt * .95; c.ju = o.ju * .95; this.app(c, c.jn, c.jt, c.ju); } }
      const tq = C.F * 100 * 11.5 * dt, wt = this.closeCmd ? -2.6 : 3.2, jm = this.th.map(() => 0); let jw = 0; const err = this.winch - H.p[1], wb = Math.max(-4, Math.min(30, err * 30)) + (err > -.02 ? Math.min(this.wv, 0) + Math.max(this.wv, 0) : 0);
      const tq2 = Math.max(tq, 2.2 * 100 * 11.5 * dt);
      for (let it = 0; it < 9; it++) { const relax = it >= 7;
        for (let i = 0; i < this.th.length; i++) { // つめのモーター：力に上限がある
          const lim = this.closeCmd ? tq : tq2, w = this.th[i] < -.05 && this.closeCmd ? 0 : (!this.closeCmd ? Math.max(-3, Math.min(3.2, (C.open - this.th[i]) * 14)) : wt), d = (w - this.om[i]) * this.Ip, o = jm[i]; jm[i] = Math.max(-lim, Math.min(lim, o + d)); this.om[i] += (jm[i] - o) / this.Ip; }
        for (const c of cs) { this.vel(c.a, v1); this.vel(c.b, v2); const dx = v1[0] - v2[0], dy = v1[1] - v2[1], dz = v1[2] - v2[2]; let lt = c.jt - (dx * c.tx + dy * c.ty + dz * c.tz) * c.mt, lu = c.ju - (dx * c.ux + dy * c.uy + dz * c.uz) * c.mu2; const mx = c.mu * c.jn, l = hyp(lt, lu); if (l > mx) { lt *= mx / l; lu *= mx / l; } const pt = lt - c.jt, pu = lu - c.ju; c.jt = lt; c.ju = lu; this.app(c, 0, pt, pu); }
        for (const c of cs) { this.vel(c.a, v1); this.vel(c.b, v2); const vn = (v1[0] - v2[0]) * c.nx + (v1[1] - v2[1]) * c.ny + (v1[2] - v2[2]) * c.nz; let bias = 0, ms = 1, is = 0; const s = -c.dep; if (s > 0) bias = s / dt; else if (!relax) { bias = Math.max(c.br * (s + .02), -60); ms = c.ms; is = c.is; } let d = -c.mn * ms * (vn + bias) - is * c.jn; const j = Math.max(0, c.jn + d); d = j - c.jn; c.jn = j; this.app(c, d, 0, 0); }
        { const d = (wb - H.v[1]) * M, o = jw; if (err > -.05) { jw = Math.max(0, o + d); H.v[1] += (jw - o) / M; } } // ワイヤーは引くだけ
      }
      this.T = jw / dt; this.slack = this.winch - H.p[1] < 0 ? H.p[1] - this.winch : 0;
      old.clear(); for (const c of cs) if (c.jn > 0) old.set(c.key, c);
      // 動かす
      H.p[0] += H.v[0] * dt; H.p[1] += H.v[1] * dt; H.p[2] += H.v[2] * dt;
      for (let i = 0; i < this.th.length; i++) { this.th[i] += this.om[i] * dt; if (this.th[i] < -.06) { this.th[i] = -.06; this.om[i] = Math.max(0, this.om[i]); } if (this.th[i] > C.open + .25) { this.th[i] = C.open + .25; this.om[i] = Math.min(0, this.om[i]); } }
      for (const b of this.bodies) if (!b.out && !b.sleep) { const v = b.v, w = b.w, q = b.q; b.p[0] += v[0] * dt; b.p[1] += v[1] * dt; b.p[2] += v[2] * dt; const hx = w[0] * dt / 2, hy = w[1] * dt / 2, hz = w[2] * dt / 2, x = q[0], y = q[1], z = q[2], s = q[3]; q[0] += hx * s + hy * z - hz * y; q[1] += hy * s + hz * x - hx * z; q[2] += hz * s + hx * y - hy * x; q[3] += -hx * x - hy * y - hz * z; const l = 1 / Math.sqrt(q[0] * q[0] + q[1] * q[1] + q[2] * q[2] + q[3] * q[3]); q[0] *= l; q[1] *= l; q[2] *= l; q[3] *= l; upd(b); b.yMax = Math.max(b.yMax, b.p[1]); if (b.p[1] < -16) b.out = true; }
      this.updClaw(); }
    // ほとんど動いていない景品は休ませる。つめや、動いている景品がふれたら起こす
    wake() { for (const c of this.contacts) { const A = c.A, B = c.B; if (B && B.sleep && A) { if (A.claw !== undefined || hyp(A.v[0], A.v[1], A.v[2]) > 2) this.up1(B); } if (A && A.sleep && B && hyp(B.v[0], B.v[1], B.v[2]) > 2) this.up1(A); }
      for (const b of this.bodies) if (!b.out && !b.sleep) { const s = Math.max(hyp(b.v[0], b.v[1], b.v[2]), 5 * hyp(b.w[0], b.w[1], b.w[2])); b.rest = s < 1.6 ? b.rest + 1 : 0; if (b.rest > 120) { b.sleep = true; b.v = [0, 0, 0]; b.w = [0, 0, 0]; } } }
    up1(b) { b.sleep = false; b.rest = 0; }
    app(c, n, t, u) { const x = c.nx * n + c.tx * t + c.ux * u, y = c.ny * n + c.ty * t + c.uy * u, z = c.nz * n + c.tz * t + c.uz * u; this.imp(c.a, x, y, z); this.imp(c.b, -x, -y, -z); }
    save() { const o = JSON.stringify({ b: this.bodies.map(b => [b.p, b.q, b.v, b.w, b.out]), h: this.head, c: this.car, w: this.winch, wv: this.wv, T: this.T, th: this.th, om: this.om, cc: this.closeCmd }); return o; }
    load(s) { const o = JSON.parse(s); o.b.forEach((k, i) => { const b = this.bodies[i]; b.p = k[0]; b.q = k[1]; b.v = k[2]; b.w = k[3]; b.out = k[4]; b.sleep = !b.out; b.rest = 0; b.yMax = b.p[1]; upd(b); }); this.head = o.h; this.car = o.c; this.winch = o.w; this.wv = o.wv; this.T = o.T; this.th = o.th; this.om = o.om; this.closeCmd = o.cc; this.cache.clear(); this.contacts.length = 0; this.updClaw(); }
    calm() { for (const b of this.bodies) if (!b.out) { b.v = [0, 0, 0]; b.w = [0, 0, 0]; b.sleep = true; b.rest = 0; } this.cache.clear(); }
    // アームのゆれを止めて、位置を 0.01cm にそろえる（同じ所に下ろせば、必ず同じ計算になるように）
    settle() { const H = this.head, c = this.car, R = v => Math.round(v * 100) / 100; c.x = R(c.x); c.z = R(c.z); c.vx = c.vz = 0; H.p = [c.x, this.c.top, c.z]; H.v = [0, 0, 0]; this.winch = this.c.top; this.wv = 0; this.T = this.M * GR; this.th = this.th.map(() => this.c.open); this.om = this.om.map(() => 0); this.slack = 0; this.cache.clear(); this.updClaw(); }
    hang() { const H = this.head.p; return this.bodies.some(b => !b.out && b.p[1] > H[1] - 23 && hyp(b.p[0] - H[0], b.p[2] - H[2]) < 11); } // つめに、まだぶら下がっているか
    speed() { let m = 0; for (const b of this.bodies) if (!b.out && !b.sleep) m = Math.max(m, hyp(b.v[0], b.v[1], b.v[2]), 5 * hyp(b.w[0], b.w[1], b.w[2])); return m; }
  }
  const TAU3 = Math.PI * 2 / 3, ID = [1, 0, 0, 0, 1, 0, 0, 0, 1], V1 = [0, 0, 0], V2 = [0, 0, 0];
  // 1回ぶんの動き：よこ→おく→下ろす→つかむ→上げる→もどる→ひらく
  class Play {
    constructor(w, o) { this.w = w; this.o = Object.assign({ v: 15, down: 20, up: 17, minY: w.c.minY || 11.5, drop: w.c.drop || w.c.home }, o); this.ph = 'idle'; this.t = 0; this.pv = [0, 0]; this.done = false; this.touch = false; this.res = null; }
    fin() { this.w.calm(); this.w.settle(); this.go('end'); this.done = true; }
    go(ph) { this.ph = ph; this.t = 0; }
    axis(k, tgt, vmax) { const c = this.w.car, vk = 'v' + k, a = 90 * DT; let want = 0; if (tgt !== null) { const d = tgt - c[k]; want = Math.sign(d) * Math.min(vmax, Math.sqrt(2 * 80 * Math.abs(d)), Math.abs(d) / DT); } const dv = Math.max(-a, Math.min(a, want - c[vk])); c[vk] += dv; if (tgt !== null && Math.abs(tgt - c[k]) < .01 && Math.abs(c[vk]) < 1) { c[k] = tgt; c[vk] = 0; } c[k] += c[vk] * DT; }
    wind(v) { const w = this.w, a = 160 * DT; w.wv += Math.max(-a, Math.min(a, v - w.wv)); w.winch += w.wv * DT; }
    tick(cmd) { const w = this.w, o = this.o, C = w.c; this.t += DT;
      if (this.ph === 'idle') { const L = C.lim, c = w.car; let tx = null, tz = null; if (cmd && cmd.x) tx = cmd.x > 0 ? L[1] : L[0]; if (cmd && cmd.z) tz = cmd.z > 0 ? L[3] : L[2]; if (cmd && cmd.tx !== undefined) { tx = cmd.tx; tz = cmd.tz; } this.axis('x', tx, o.v); this.axis('z', tz, o.v); }
      else if (this.ph === 'down') { this.axis('x', null, 0); this.axis('z', null, 0); w.closeCmd = 0; w.brake = 11; if (this.t > .8 && !this.set) { this.set = true; w.brake = 0; w.settle(); } if (this.t > .8) { this.wind(-o.down); if (w.slack > (w.c.press || .35) && this.t > 1) { this.touch = true; } if (this.touch || w.winch <= o.minY) { w.wv = 0; w.winch = Math.max(o.minY, w.winch); this.go('grab'); } } }
      else if (this.ph === 'grab') { if (this.t > .25) w.closeCmd = 1; if (this.t > 1.35) this.go('up'); }
      else if (this.ph === 'up') { const d = C.top - w.winch; this.wind(Math.min(o.up, d * 6 + .3)); if (d < .05) { w.winch = C.top; w.wv = 0; if (this.t > .5) this.go('home'); } }
      else if (this.ph === 'home') { if (this.t > .35) { this.axis('x', o.drop[0], o.v); this.axis('z', o.drop[1], o.v); } if (w.car.x === o.drop[0] && w.car.z === o.drop[1]) this.go('open'); }
      else if (this.ph === 'open') { if (this.t > .5) w.closeCmd = 0; if (this.t > 2 && this.t < 5 && w.hang()) { w.closeCmd = (this.t * 2.5 | 0) % 2; this.shook = true; } if (this.t > 1.8 && !w.closeCmd && (w.speed() < 1.2 || this.t > 5)) { if (o.drop === C.home) this.fin(); else this.go('back'); } }
      else if (this.ph === 'back') { this.axis('x', C.home[0], o.v); this.axis('z', C.home[1], o.v); if (w.car.x === C.home[0] && w.car.z === C.home[1] && (w.speed() < 1.2 || this.t > 6)) this.fin(); }
      w.step(); } }
  return { World, Play, SHAPE, HUB, PR, TIPW, quatMat };
})();
"""

STAGES = r"""
// ---------- 景品の形（カプセルの集まり）と 3つの台。数字はどれも、このページの設定 ----------
const mir = (a) => a.concat(a.filter(k => k[0] !== 0 || k[3] !== 0).map(k => [-k[0], k[1], k[2], -k[3], k[4], k[5], k[6]]));
const DEF = {
  bear: { name: 'くまのぬいぐるみ', m: .20, com: [0, 6.6, 1.3], caps: mir([[0, 5.2, 0, 0, 5.6, 0, 5.0], [0, 12.2, .4, 0, 12.2, .4, 4.5], [3.5, 15.6, .2, 3.5, 15.6, .2, 1.7], [4.4, 7.8, .8, 6.9, 4.9, 2.2, 1.6], [2.7, 2.1, 2.4, 3.6, 2.0, 6.2, 2.0]]) },
  bunny: { name: 'うさぎのぬいぐるみ', m: .18, com: [0, 6.6, 1.1], caps: mir([[0, 4.8, 0, 0, 5.6, 0, 4.5], [0, 11.6, .4, 0, 11.6, .4, 4.1], [1.7, 14.8, 0, 2.7, 20.2, -.8, 1.3], [4.0, 7.3, .8, 5.9, 4.6, 2.4, 1.4], [2.4, 1.9, 2.0, 3.2, 1.8, 5.6, 1.8]]) },
  chick: { name: 'ひよこのぬいぐるみ', m: .16, com: [0, 5.8, .5], caps: mir([[0, 5.6, 0, 0, 6.0, 0, 5.6], [0, 11.6, .8, 0, 11.6, .8, 4.0], [5.0, 7.4, -.2, 6.4, 5.0, -1.2, 1.4], [0, 5.4, -5.0, 0, 7.0, -7.0, 1.4], [1.9, .9, 2.4, 2.1, .9, 4.2, .9]]) },
  kabu: { name: 'かぶのぬいぐるみ', m: .22, com: [0, 5.6, 0], caps: mir([[1.2, 6.0, 0, -1.2, 6.0, 0, 6.0], [0, 11.6, 0, 0, 16.6, .6, 1.5], [.8, 11.6, 0, 4.2, 16.0, 0, 1.4], [0, 1.6, 0, 0, .8, 0, .8]]).slice(0, 5) },
  hako: { name: 'おかしの箱', m: .55, com: [0, 0, 0], box: [4.2, 3.8, 10.4], spin: 1.5 },
  pouch: { name: 'わっか付きポーチ', m: .32, muK: .5, com: [0, 5.6, 0], ring: { r: 3.1, y: 14.6 }, caps: [] },
};
DEF.pouch.caps = [[-1.7, 5.6, 0, 1.7, 5.6, 0, 5.5], [-1.2, 9.2, 0, 1.2, 9.2, 0, 3.6]];
{ const n = 10, R = DEF.pouch.ring; const P = []; for (let i = 0; i <= n; i++) { const a = -.5 + (Math.PI + 1) * i / n; P.push([Math.cos(a) * R.r, R.y + Math.sin(a) * R.r]); } for (let i = 0; i < n; i++) DEF.pouch.caps.push([P[i][0], P[i][1], 0, P[i + 1][0], P[i + 1][1], 0, .45]); }
const eq = (yaw, pit, rol) => { const [a, b, c] = [yaw / 2, (pit || 0) / 2, (rol || 0) / 2], cy = Math.cos(a), sy = Math.sin(a), cx = Math.cos(b), sx = Math.sin(b), cz = Math.cos(c), sz = Math.sin(c); return [cy * sx * cz + sy * cx * sz, sy * cx * cz - cy * sx * sz, cy * cx * sz - sy * sx * cz, cy * cx * cz + sy * sx * sz]; };
const CH = { x0: -26, x1: -9, z0: 3, z1: 20, h: 7 };
const chWalls = [{ c: [-8.6, -4, 11.7], h: [.4, 11, 8.7] }, { c: [-17.1, -4, 2.6], h: [8.9, 11, .4] }];
const chBars = [[-8.6, 7, 2.6, -8.6, 7, 20, .4], [-26, 7, 2.6, -8.6, 7, 2.6, .4]];
// 台の設定。F＝つめの先の力（N）・mu＝つめのすべりにくさ
const STAGES = [
  { id: 'nui', n: 3, press: 1.2, F: [2, 1.1, .8], open: .65, mu: [.5, .4, .32], muF: .55, muB: .3, W: 26, D: 20, floor: true, chute: CH, walls: chWalls, bars: chBars, home: [-17.5, 11.5], top: 44, lim: [-17.5, 19, -13, 11.5], minY: 11.8 },
  { id: 'hashi', n: 2, F: [1.8, .75, .7], gap: [8.7, 8, 7.2], open: .74, mu: [.32, .2, .18], muF: .4, muB: [.28, .36, .36], W: 26, D: 20, floor: false, walls: [], bars: [[-26, 14, -7.6, 26, 14, -7.6, .8], [-26, 14, 7.6, 26, 14, 7.6, .8]], home: [-17.5, 11.5], drop: [-9, 0], top: 46, lim: [-17.5, 19, -13, 11.5], minY: 25 },
  { id: 'wakka', n: 2, tw: .5, F: [2.2, .9, .6], open: .58, mu: [.45, .38, .32], muF: .5, muB: .3, W: 26, D: 20, floor: true, chute: CH, walls: chWalls, bars: chBars, home: [-17.5, 11.5], top: 44, lim: [-17.5, 19, -13, 11.5], minY: 26.2 },
];
function makeStage(i, lv) { const S = STAGES[i], c = Object.assign({}, S, { F: S.F[lv], mu: S.mu[lv], muB: S.muB.length ? S.muB[lv] : S.muB }); if (S.gap) c.bars = S.bars.map((b, i) => { const g = (i ? 1 : -1) * S.gap[lv]; return [b[0], b[1], g, b[3], b[4], g, b[6]]; }); const w = new PH.World(c); w.head.p[0] = c.home[0]; return w; }
// 重心の場所と向きで、景品を置く
function place(w, k, p, q) { const b = w.add(DEF[k], { p: [0, 0, 0], q }); b.p = p.slice(); b.sleep = false; return b; }

// 景品のならべ方（6とおり。むずかしさで、わっかの向き・箱の向きが変わる）
const POUCH = [[[-1, -7, .1], [9, 3, -.2], [19, -6, .25]], [[-2, -8, -.2], [8, -3, .15], [18, 4, .1]], [[1, -9, .2], [6, 5, -.1], [18, -4, -.25]], [[-1, 3, .15], [9, -8, .2], [19, 0, -.1]], [[0, -4, -.25], [11, 5, .1], [15, -9, .2]], [[-2, -10, .1], [5, 0, .25], [17, 4, -.2]]];
const HAKO = [[0, 0, 0], [2, .4, .06], [-2, -.4, -.06], [4, .2, -.1], [1, -.5, .1], [-3, .5, .04]];
function layout(w, st, lv, L) {
  if (st === 0) for (const b of PILES[L]) place(w, b[0], b.slice(1, 4), b.slice(4));
  if (st === 1) { const h = HAKO[L]; place(w, 'hako', [h[0], 18.5, h[1]], eq(h[2])); }
  if (st === 2) POUCH[L].forEach((a, i) => w.add(DEF.pouch, { p: [a[0], .1, a[1]], q: eq(Math.PI / 2 + a[2] + [0, .55, .85][lv] * ((i + L) % 2 ? 1 : -1)) }));
  for (let i = 0; i < 260; i++) w.step(); w.calm(); w.settle(); return w; }
// ---------- 実験：1ぴきだけを、まん中の床に置いて、2本づめでつかむ ----------
const LABD = { m: .30, F: 1, mu: .3, open: .62, com: 0, dx: 0, dz: 0 };
function makeLab(o) {
  const w = new PH.World({ n: 3, F: o.F, open: o.open, mu: o.mu, muF: .5, muB: .3, W: 60, D: 60, floor: true, home: [0, 0], top: 40, minY: 13, lim: [-9, 9, -9, 9] });
  w.add(Object.assign({}, DEF.bear, { m: o.m, com: [o.com, 6.6, 1.0] }), { p: [0, 0, 0], q: [0, 0, 0, 1] }); w.bodies[0].sleep = true;
  w.car.x = o.dx; w.car.z = o.dz; w.c.home = [o.dx, o.dz]; w.settle(); return w; }
// 上がりきって 0.6 秒たっても持っていれば「持ち上がった」。res: 2=持ち上がった 1=とちゅうで落ちた 0=上がらない
function labRun(w, onStep) { const b = w.bodies[0], y0 = b.p[1], p = new PH.Play(w); p.go('down'); let n = 0, top = 0; while (n++ < 2400) { p.tick(); top = Math.max(top, b.p[1] - y0); if (onStep) onStep(p, n); if (p.ph === 'open' && p.t > .4) break; if ((p.ph === 'up' || p.ph === 'home') && p.t > .5 && w.head.p[1] - b.p[1] > 26) break; } const hold = b.p[1] > 14 && w.head.p[1] - b.p[1] < 24; return { res: hold ? 2 : top > 2.5 ? 1 : 0, top, n }; }
"""

VIEW = r"""
// ---------- 絵（3D）。物理の答えをそのまま写すだけで、絵から結果を変えることはない ----------
const mulberry = a => () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const THEME = [
  { body: 0xe4572e, trim: 0xffd9a0, wall: ['#ffe7c2', '#ffb98a'], art: '#e4572e', sub: '#fff6e6', floor: ['#fff3df', '#ffdcb8'], lamp: 0xffe2b8 },
  { body: 0xe0a100, trim: 0xfff0b8, wall: ['#2f5d50', '#17372f'], art: '#ffd34d', sub: '#f7f0d4', floor: ['#23463d', '#1b3831'], lamp: 0xfff0c8 },
  { body: 0x1f9e8f, trim: 0xd9fff4, wall: ['#d8f4ec', '#8fd6c9'], art: '#0f6f66', sub: '#ffffff', floor: ['#eefaf6', '#cfeee6'], lamp: 0xe6fff8 },
];
function makeView(cv, mobile) {
  const T3 = THREE, r = new T3.WebGLRenderer({ canvas: cv, antialias: !mobile || devicePixelRatio < 2, powerPreference: 'high-performance' });
  r.outputColorSpace = T3.SRGBColorSpace; r.toneMapping = T3.ACESFilmicToneMapping; r.toneMappingExposure = 1.12; r.shadowMap.enabled = true; r.shadowMap.type = T3.PCFSoftShadowMap;
  const scene = new T3.Scene(), cam = new T3.PerspectiveCamera(34, 1, 5, 400);
  const tex = (w, h, f, rep) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new T3.CanvasTexture(c); t.colorSpace = T3.SRGBColorSpace; t.anisotropy = 4; if (rep) { t.wrapS = t.wrapT = T3.RepeatWrapping; } return t; };
  const std = (color, o) => new T3.MeshStandardMaterial(Object.assign({ color, roughness: .6, metalness: 0 }, o));
  // 映りこみ用の小さな部屋（ライトの帯がある）
  { const s = new T3.Scene(); s.background = new T3.Color(0x2a2430); const bx = (x, y, z, w, h, d, c, k) => { const m = new T3.Mesh(new T3.BoxGeometry(w, h, d), new T3.MeshBasicMaterial({ color: new T3.Color(c).multiplyScalar(k) })); m.position.set(x, y, z); s.add(m); };
    bx(0, 9, 0, 8, .3, 5, 0xfff2dc, 7); bx(-9, 2, 2, .3, 8, 2, 0xff8f6a, 4); bx(9, 3, -2, .3, 7, 3, 0x7fd6ff, 3.2); bx(0, 2, 11, 10, 3, .3, 0xffe6c4, 1.6); bx(3, 5, -11, 3, 5, .3, 0xffffff, 2.4); bx(0, -8, 0, 18, .3, 18, 0xc9a98a, .5);
    const pm = new T3.PMREMGenerator(r); scene.environment = pm.fromScene(s, .03).texture; pm.dispose(); }
  // ゲームセンターの うしろの ぼんやりした明かり
  scene.background = tex(512, 512, (c, w, h) => { const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#1b1522'); g.addColorStop(.6, '#33222c'); g.addColorStop(1, '#1a1318'); c.fillStyle = g; c.fillRect(0, 0, w, h); const R = mulberry(4), col = ['255,170,90', '255,110,90', '120,210,220', '255,220,140', '180,140,230']; for (let i = 0; i < 46; i++) { const x = R() * w, y = h * (.1 + R() * .7), q = 8 + R() * 30, a = .08 + R() * .22, k = col[R() * 5 | 0]; const s = c.createRadialGradient(x, y, q * .55, x, y, q); s.addColorStop(0, `rgba(${k},${a})`); s.addColorStop(.85, `rgba(${k},${a * 1.25})`); s.addColorStop(1, `rgba(${k},0)`); c.fillStyle = s; c.fillRect(x - q, y - q, q * 2, q * 2); } });
  scene.add(new T3.HemisphereLight(0xfffaf2, 0xb89078, .95));
  const sun = new T3.DirectionalLight(0xfff1dc, 2.3); sun.position.set(-14, 78, 26); sun.target.position.set(0, 8, 0); sun.castShadow = true; sun.shadow.mapSize.set(mobile ? 1024 : 2048, mobile ? 1024 : 2048); Object.assign(sun.shadow.camera, { left: -34, right: 34, top: 32, bottom: -32, near: 20, far: 130 }); sun.shadow.bias = -.0006; sun.shadow.normalBias = .12; sun.shadow.radius = 4; scene.add(sun, sun.target);
  const fill = new T3.DirectionalLight(0xffd0b0, .5); fill.position.set(30, 22, 60); scene.add(fill);

  // ---- ふわふわの毛（うすい層を重ねる） ----
  const furTex = (() => { const N = 128, d = new Uint8Array(N * N * 4), R = mulberry(9); const base = []; for (let i = 0; i < N * N; i++) base.push(R()); const G = 16, cl = []; for (let i = 0; i < G * G; i++) cl.push(R()); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const u = x / N * G, v = y / N * G, i = u | 0, j = v | 0, f = u - i, g = v - j, k = (a, b) => cl[(b % G) * G + a % G], s = t => t * t * (3 - 2 * t); const c = (k(i, j) * (1 - s(f)) + k(i + 1, j) * s(f)) * (1 - s(g)) + (k(i, j + 1) * (1 - s(f)) + k(i + 1, j + 1) * s(f)) * s(g); const o = (y * N + x) * 4; d[o] = 255 * base[y * N + x]; d[o + 1] = 255 * c; d[o + 2] = 0; d[o + 3] = 255; } const t = new T3.DataTexture(d, N, N); t.wrapS = t.wrapT = T3.RepeatWrapping; t.magFilter = T3.LinearFilter; t.minFilter = T3.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t; })();
  function furMat(len, shell, den) { const m = std(0xffffff, { vertexColors: true, roughness: .95, envMapIntensity: .55 }); m.userData.u = { uDent: { value: [0, 1, 2, 3].map(() => new T3.Vector4(0, -999, 0, 0)) }, uLen: { value: len }, uFur: { value: furTex } };
    m.onBeforeCompile = s => { Object.assign(s.uniforms, m.userData.u);
      s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${shell ? 'attribute float aS;' : ''}\nuniform vec4 uDent[4]; uniform float uLen; varying float vS; varying vec3 vO; varying vec3 vON;`)
        .replace('#include <begin_vertex>', `vec3 transformed = position; vO = position; vON = normal; float S = ${shell ? 'aS' : '0.'}; vS = S;
          for (int i = 0; i < 4; i++) { float d = distance(position, uDent[i].xyz); transformed -= normal * uDent[i].w * smoothstep(3.4, .4, d); }
          vec3 gd = (inverse(mat3(modelMatrix)) * vec3(0., -1., 0.)); transformed += normalize(normal + gd * .35 * S) * uLen * S;`);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nuniform sampler2D uFur; varying float vS; varying vec3 vO; varying vec3 vON;`)
        .replace('#include <color_fragment>', `#include <color_fragment>
          vec3 an = abs(vON); vec2 q = an.x > an.y && an.x > an.z ? vO.zy : an.y > an.z ? vO.xz + 7. : vO.xy + 3.; vec4 fn = texture2D(uFur, q * ${den.toFixed(3)}, -1.4);
          ${shell ? 'if (fn.r * .72 + fn.g * .5 < vS * 1.02 + .04) discard;' : ''} diffuseColor.rgb *= ${shell ? 'mix(.7, 1.3, vS)' : '.72'} * (.84 + .3 * fn.g);`); }; return m; }
  let ql = 0, fc = 0; const QR = [1, .85, .72, .6, .5], QN = [1, .8, .65, .5, .4], shells = o => { if (!o.userData.sn) return; const g = o.geometry, a = g.attributes.aS, k = Math.max(3, Math.round(o.userData.sn * QN[ql])); for (let i = 0; i < k; i++) a.array[i] = (i + 1) / k; a.needsUpdate = true; g.instanceCount = k; }; // 重い端末では、毛の層と画面のこまかさを へらす
  const furKey = (m, k) => { m.customProgramCacheKey = () => 'fur' + k; return m; };
  function geoMerge(list) { const P = [], N = [], C = [], I = []; let o = 0; const v = new T3.Vector3(), n = new T3.Vector3(), nm = new T3.Matrix3(); for (const [g, mtx, colf] of list) { nm.getNormalMatrix(mtx); const p = g.attributes.position, q = g.attributes.normal; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(mtx); n.fromBufferAttribute(q, i).applyMatrix3(nm).normalize(); P.push(v.x, v.y, v.z); N.push(n.x, n.y, n.z); const c = colf(v); C.push(c.r, c.g, c.b); } for (let i = 0; i < g.index.count; i++) I.push(g.index.getX(i) + o); o += p.count; } const G = new T3.BufferGeometry(); G.setAttribute('position', new T3.Float32BufferAttribute(P, 3)); G.setAttribute('normal', new T3.Float32BufferAttribute(N, 3)); G.setAttribute('color', new T3.Float32BufferAttribute(C, 3)); G.setIndex(I); return G; }
  const SPH = new T3.SphereGeometry(1, mobile ? 16 : 24, mobile ? 11 : 16), SPL = new T3.SphereGeometry(1, 10, 8), COLR = h => new T3.Color(h), M4 = (x, y, z, a, b, c, q) => new T3.Matrix4().compose(new T3.Vector3(x, y, z), q || new T3.Quaternion(), new T3.Vector3(a, b === undefined ? a : b, c === undefined ? a : c));
  const ell = (x, y, z, a, b, c, col, q, small) => [small ? SPL : SPH, M4(x, y, z, a, b, c, q), typeof col === 'function' ? col : () => col];
  const limb = (k, col, mul) => { const A = new T3.Vector3(k[0], k[1], k[2]), B = new T3.Vector3(k[3], k[4], k[5]), L = A.distanceTo(B), q = new T3.Quaternion().setFromUnitVectors(new T3.Vector3(0, 1, 0), B.clone().sub(A).normalize()), g = new T3.CapsuleGeometry(k[6] * (mul || 1), L, mobile ? (k[6] > 3 ? 7 : 3) : 7, mobile ? (k[6] > 3 ? 18 : 9) : 18); const idx = g.index; return [g, new T3.Matrix4().compose(A.add(B).multiplyScalar(.5), q, new T3.Vector3(1, 1, 1)), typeof col === 'function' ? col : () => col, idx]; };
  const eyeM = std(0x18110f, { roughness: .08, envMapIntensity: 1.6 }), hiM = new T3.MeshBasicMaterial({ color: 0xffffff }), felt = c => std(c, { roughness: .9 });
  const both = f => [f(1), f(-1)];
  function plush(kind, v) { // v = 色ちがい
    const D = DEF[kind].caps, fur = [], hard = []; const add = (m, x, y, z, a, b, c, rz) => { const e = new T3.Mesh(SPL, m); e.position.set(x, y, z + (kind === 'pouch' ? .12 : .42)); e.scale.set(a * 1.14, (b || a) * 1.14, c || a); if (rz) e.rotation.z = rz; hard.push(e); };
    const eyes = (x, y, z, s) => { for (const k of [1, -1]) { add(eyeM, k * x, y, z, s, s * 1.12, s * .7); add(hiM, k * x + s * .3, y + s * .45, z + s * .56, s * .3, s * .3, s * .2); } };
    if (kind === 'bear') { const c = COLR([0xb9783f, 0xe9c79a, 0x8a9bb0][v % 3]), l = COLR([0xf3d9b0, 0xfff3e0, 0xe7edf3][v % 3]), belly = p => { const d = Math.hypot(p.x / 3.2, (p.y - 5) / 3.6); return p.z > 1 && d < 1 ? l : c; };
      fur.push(ell(0, 5.4, 0, 5.1, 5.3, 4.9, belly), ell(0, 12.2, .4, 4.75, 4.35, 4.4, c), ell(0, 11.1, 3.9, 1.95, 1.5, 1.5, l)); both(k => fur.push(ell(k * 3.5, 15.6, .2, 1.75, 1.75, 1.2, c), limb([k * 4.4, 7.8, .8, k * 6.9, 4.9, 2.2, 1.6], c), limb([k * 2.7, 2.1, 2.4, k * 3.6, 2, 6.2, 2], p => p.z > 7.2 ? l : c))); fur.push(ell(0, 3, -4.9, 1.3, 1.3, 1.3, c, null, true));
      both(k => add(felt(l), k * 3.5, 15.55, 1.25, 1, 1, .5)); eyes(1.9, 12.9, 4.55, .52); add(eyeM, 0, 11.75, 5.45, .62, .44, .4); add(felt(0xe58a78), 3.1, 11.5, 3.7, .8, .5, .3); add(felt(0xe58a78), -3.1, 11.5, 3.7, .8, .5, .3);
      const t = new T3.Mesh(new T3.TorusGeometry(4.0, .85, 8, 26), felt([0xd23c3c, 0x2f7d6b, 0xf0b429][v % 3])); t.rotation.x = Math.PI / 2; t.position.set(0, 9, .2); hard.push(t); add(felt([0xd23c3c, 0x2f7d6b, 0xf0b429][v % 3]), 1.6, 7.6, 4.6, .8, 1.9, .4, .3); }
    if (kind === 'bunny') { const c = COLR([0xf7efe6, 0xf2b8bd, 0xcdb9a4][v % 3]), l = COLR([0xf3a9ae, 0xfff0ee, 0xf6e6d6][v % 3]);
      fur.push(ell(0, 5.2, 0, 4.6, 4.9, 4.4, c), ell(0, 11.6, .4, 4.35, 3.95, 4.05, c), ell(0, 10.6, 3.6, 1.5, 1.1, 1.2, COLR(0xffffff)), ell(0, 3.2, -4.4, 1.7, 1.7, 1.7, COLR(0xffffff), null, true)); both(k => fur.push(limb([k * 1.7, 14.8, 0, k * 2.7, 20.2, -.8, 1.3], c), limb([k * 4, 7.3, .8, k * 5.9, 4.6, 2.4, 1.4], c), limb([k * 2.4, 1.9, 2, k * 3.2, 1.8, 5.6, 1.8], c)));
      both(k => { const e = new T3.Mesh(SPL, felt(l)); e.position.set(k * 2.35, 17.6, 1.25); e.scale.set(.7, 2.9, .4); e.rotation.z = -k * .18; hard.push(e); }); eyes(1.8, 12.2, 4.2, .5); add(felt(0xd9737c), 0, 11.1, 4.75, .42, .32, .3); both(k => add(felt(0xf6b7ba), k * 2.9, 10.9, 3.5, .75, .45, .3)); }
    if (kind === 'chick') { const c = COLR([0xffcf3f, 0xffe9a8, 0x9ed7e6][v % 3]), l = COLR([0xfff0bb, 0xfff9e4, 0xf1fbfd][v % 3]);
      fur.push(ell(0, 5.8, 0, 5.6, 5.7, 5.5, p => p.z > 2.4 && Math.hypot(p.x / 3.8, (p.y - 5.4) / 3.9) < 1 ? l : c), ell(0, 11.6, .8, 4.05, 3.9, 3.95, c), ell(0, 15.5, .8, .75, 1.3, .6, c, null, true), limb([0, 5.4, -5, 0, 7, -7, 1.4], c)); both(k => fur.push(limb([k * 5, 7.4, -.2, k * 6.4, 5, -1.2, 1.4], c)));
      eyes(1.7, 12.2, 4.2, .5); const bk = new T3.Mesh(new T3.ConeGeometry(1.05, 2, 4), felt(0xf08a24)); bk.rotation.set(Math.PI / 2, Math.PI / 4, 0); bk.scale.set(1, 1, .7); bk.position.set(0, 11.2, 5.2); hard.push(bk); both(k => { add(felt(0xf08a24), k * 1.9, .7, 3.6, 1, .6, 2); add(felt(0xff9f7a), k * 2.7, 11, 3.6, .7, .42, .3); }); }
    if (kind === 'kabu') { const c = COLR(0xfffaf4), p2 = COLR([0xe45b86, 0x8c62b4, 0xd7dfd0][v % 3]), g = COLR(0x5fae4b), g2 = COLR(0x3f8f45), body = p => { const t = Math.max(0, Math.min(1, (p.y - 6.4) / 4)); return c.clone().lerp(p2, t); };
      fur.push(ell(0, 6, 0, 7.1, 6, 6, body), ell(0, .9, 0, .8, 1.1, .8, c, null, true), limb([0, 11.6, 0, 0, 16.6, .6, 1.5], g), limb([.8, 11.6, 0, 4.2, 16, 0, 1.4], g2), limb([-.8, 11.6, 0, -4.2, 16, 0, 1.4], g2));
      eyes(2.1, 6.2, 5.55, .55); add(felt(0xb8433f), 0, 4.9, 5.95, .55, .3, .2); both(k => add(felt(0xf59aa2), k * 3.7, 4.8, 4.75, .9, .5, .35)); }
    if (kind === 'pouch') { const c = COLR([0xd9534a, 0x2f6fb0, 0xe2a02a][v % 3]), c2 = COLR(0xfff1d8); fur.push(limb(D[0], p => Math.abs(((p.x + 20) % 3.4) - 1.7) < .5 ? c2 : c), limb([-1.2, 9.2, 0, 1.2, 9.2, 0, 3.6], c));
      const R = DEF.pouch.ring, gold = std(0xe9b949, { metalness: .95, roughness: .22, envMapIntensity: 1.5 }); const t = new T3.Mesh(new T3.TorusGeometry(R.r, .45, 12, 36, Math.PI + 1), gold); t.rotation.z = -.5; t.position.set(0, R.y, 0); hard.push(t); const bar = new T3.Mesh(new T3.CapsuleGeometry(.62, 5.4, 6, 14), gold); bar.rotation.z = Math.PI / 2; bar.position.y = 12.5; hard.push(bar); both(k => add(gold, 0, 9.6, k * 3.6, .75, .75, .4));
      eyes(1.5, 6.6, 5.3, .48); add(felt(0xffffff), 0, 5.5, 5.5, .5, .28, .2); }
    const g = geoMerge(fur), grp = new T3.Group(), len = kind === 'pouch' ? .22 : kind === 'kabu' ? .42 : .7, n = kind === 'pouch' ? 4 : mobile ? 8 : 12; const base = furKey(furMat(len, false, .05), 0), sh = furKey(furMat(len, true, .05), 1); sh.userData.u.uDent = base.userData.u.uDent;
    const b = new T3.Mesh(g, base); b.castShadow = b.receiveShadow = true; grp.add(b); const ig = new T3.InstancedBufferGeometry(); ig.index = g.index; for (const k of ['position', 'normal', 'color']) ig.setAttribute(k, g.attributes[k]); ig.instanceCount = n; ig.setAttribute('aS', new T3.InstancedBufferAttribute(new Float32Array(Array.from({ length: n }, (_, i) => (i + 1) / n)), 1)); const s = new T3.Mesh(ig, sh); s.userData.sn = n; shells(s); s.receiveShadow = true; s.frustumCulled = false; grp.add(s); hard.forEach(h => { h.castShadow = h.geometry.type !== 'SphereGeometry'; h.receiveShadow = true; grp.add(h); }); grp.userData.dent = base.userData.u.uDent.value; return grp; }
  function snackBox() { const [hx, hy, hz] = DEF.hako.box, S = 32, face = (w, h, f) => std(0xffffff, { roughness: .38, envMapIntensity: .7, map: tex(w * S | 0, h * S | 0, f) });
    const bg = (c, w, h) => { const g = c.createLinearGradient(0, 0, w, h); g.addColorStop(0, '#f25c3b'); g.addColorStop(1, '#d93a2b'); c.fillStyle = g; c.fillRect(0, 0, w, h); c.fillStyle = 'rgba(255,214,92,.9)'; for (let i = -h; i < w + h; i += 74) { c.beginPath(); c.moveTo(i, h); c.lineTo(i + 26, h); c.lineTo(i + 26 + h * .5, 0); c.lineTo(i + h * .5, 0); c.fill(); } c.strokeStyle = 'rgba(90,20,10,.35)'; c.lineWidth = 6; c.strokeRect(3, 3, w - 6, h - 6); };
    const FT = '"M PLUS Rounded 1c","Hiragino Maru Gothic ProN","Yu Gothic",Meiryo,sans-serif';
    const top = face(hx * 2, hz * 2, (c, w, h) => { bg(c, w, h); c.fillStyle = '#fff8e6'; c.beginPath(); c.ellipse(w / 2, h * .4, w * .42, h * .27, 0, 0, 7); c.fill(); const R = mulberry(3); for (let i = 0; i < 15; i++) { const x = w * (.18 + R() * .64), y = h * (.68 + R() * .22), q = 26 + R() * 14; c.fillStyle = '#8a4b1f'; c.beginPath(); c.arc(x + 3, y + 5, q, 0, 7); c.fill(); c.fillStyle = '#d99a4e'; c.beginPath(); c.arc(x, y, q, 0, 7); c.fill(); c.fillStyle = 'rgba(255,240,200,.55)'; c.beginPath(); c.arc(x - q * .3, y - q * .35, q * .3, 0, 7); c.fill(); } c.textAlign = 'center'; c.fillStyle = '#c62f22'; c.font = `900 ${w * .17}px ${FT}`; c.fillText('ころころ', w / 2, h * .38); c.fillStyle = '#7a3d12'; c.font = `900 ${w * .13}px ${FT}`; c.fillText('まめボール', w / 2, h * .49); });
    const side = face(hz * 2, hy * 2, (c, w, h) => { bg(c, w, h); c.fillStyle = '#fff8e6'; c.fillRect(w * .1, h * .28, w * .8, h * .44); c.fillStyle = '#c62f22'; c.textAlign = 'center'; c.font = `900 ${h * .3}px ${FT}`; c.fillText('ころころ まめボール', w / 2, h * .6); }), end = face(hx * 2, hy * 2, (c, w, h) => { bg(c, w, h); c.fillStyle = '#fff8e6'; c.beginPath(); c.arc(w / 2, h / 2, h * .34, 0, 7); c.fill(); c.fillStyle = '#c62f22'; c.textAlign = 'center'; c.font = `900 ${h * .34}px ${FT}`; c.fillText('豆', w / 2, h * .62); });
    const m = new T3.Mesh(new T3.BoxGeometry(hx * 2, hy * 2, hz * 2), [side, side, top, top, end, end]); m.castShadow = m.receiveShadow = true; const g = new T3.Group(); g.add(m); return g; }

  // ---- 台 ----
  const cab = new T3.Group(); scene.add(cab); const bulbs = []; let glass, sideG; const chrome = std(0xe8edf0, { metalness: 1, roughness: .17, envMapIntensity: 1.5 }), steel = std(0xb6bec4, { metalness: .95, roughness: .34, envMapIntensity: 1.1 });
  const box = (w, h, d, x, y, z, m, par, sh) => { const o = new T3.Mesh(new T3.BoxGeometry(w, h, d), m); o.position.set(x, y, z); o.receiveShadow = true; o.castShadow = !!sh; (par || cab).add(o); return o; };
  const acry = new T3.MeshStandardMaterial({ color: 0xdff6ff, transparent: true, opacity: .2, roughness: .06, metalness: .1, envMapIntensity: 1.4, depthWrite: false, side: T3.DoubleSide }), edge = std(0xeafcff, { emissive: 0x9fe0f0, emissiveIntensity: .35, transparent: true, opacity: .75 });
  function cabinet(st) { cab.clear(); bulbs.length = 0; const t = THEME[st], paint = std(t.body, { roughness: .28, metalness: .15, envMapIntensity: .9 }), H = 62, W = 27, D = 21;
    const floorT = tex(256, 256, (c, w) => { c.fillStyle = t.floor[0]; c.fillRect(0, 0, w, w); c.fillStyle = t.floor[1]; for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) if ((i + j) % 2) c.fillRect(i * 64, j * 64, 64, 64); }, true), fm = (u, v) => { const k = floorT.clone(); k.needsUpdate = true; k.repeat.set(u / 24, v / 24); return std(0xffffff, { map: k, roughness: .3, envMapIntensity: .5 }); };
    if (STAGES[st].floor) { const x1 = CH.x1 + .8, z0 = CH.z0 - .8; box(W - x1, 2, D * 2, (W + x1) / 2, -1, 0, fm(W - x1, D * 2)); box(W + x1, 2, D + z0, (x1 - W) / 2, -1, (z0 - D) / 2, fm(W + x1, D + z0)); box(W + x1, .5, D - z0, (x1 - W) / 2, -17, (z0 + D) / 2, std(0x2a1a16));
      for (const w of STAGES[st].walls) { const m = box(w.h[0] * 2, 9, w.h[2] * 2, w.c[0], 2.4, w.c[2], acry); m.renderOrder = 3; box(w.h[0] * 2 + .15, .5, w.h[2] * 2 + .15, w.c[0], 7, w.c[2], edge); box(w.h[0] * 2, 16, w.h[2] * 2, w.c[0], -10, w.c[2], std(t.body, { roughness: .7 })); }
      const sg = tex(256, 64, (c, w, h) => { c.fillStyle = '#fff'; c.fillRect(0, 0, w, h); c.fillStyle = '#d9452b'; c.font = '900 40px "Yu Gothic",Meiryo,sans-serif'; c.textAlign = 'center'; c.fillText('とりだし口', w / 2, 46); }); const p = new T3.Mesh(new T3.PlaneGeometry(9, 2.4), std(0xffffff, { map: sg })); p.position.set(-8.1, 3.4, 11.7); p.rotation.y = Math.PI / 2; cab.add(p); }
    else { box(W * 2, .6, D * 2, 0, -17, 0, fm(W * 2, D * 2)); for (const b of [[0, -9.4, -D, W * 2, 18, .6], [-W, -9.4, 0, .6, 18, D * 2], [W, -9.4, 0, .6, 18, D * 2]]) box(b[3], b[4], b[5], b[0], b[1], b[2], std(0x1f4439, { roughness: .8 })); }
    // うしろの絵
    const wall = tex(1024, 1024, (c, w, h) => { const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, t.wall[0]); g.addColorStop(1, t.wall[1]); c.fillStyle = g; c.fillRect(0, 0, w, h); c.save(); c.translate(w / 2, h * .95); c.fillStyle = 'rgba(255,255,255,.17)'; for (let i = 0; i < 24; i += 2) { c.beginPath(); c.moveTo(0, 0); c.arc(0, 0, w * 1.3, Math.PI + i * Math.PI / 24, Math.PI + (i + 1) * Math.PI / 24); c.fill(); } c.restore();
      const word = ['ふわふわ', 'わたしばし', 'わっかに'][st], w2 = ['ぬいぐるみ', 'まめボール', 'ひっかけて！'][st]; c.textAlign = 'center'; c.lineJoin = 'round'; for (const [s, y, z] of [[word, .36, .125], [w2, .52, .15]]) { c.font = `900 ${w * z}px "M PLUS Rounded 1c","Hiragino Maru Gothic ProN","Yu Gothic",Meiryo,sans-serif`; c.lineWidth = 34; c.strokeStyle = t.sub; c.strokeText(s, w / 2, h * y); c.fillStyle = t.art; c.fillText(s, w / 2, h * y); } const R = mulberry(st + 2); for (let i = 0; i < 26; i++) { const x = R() * w, y = h * (.05 + R() * .9), s = 8 + R() * 18; if (Math.abs(y / h - .43) < .16 && Math.abs(x / w - .5) < .42) continue; c.fillStyle = `rgba(255,255,255,${.35 + R() * .4})`; c.beginPath(); for (let k = 0; k < 10; k++) { const a = k * Math.PI / 5 - Math.PI / 2, q = k % 2 ? s * .45 : s; c.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); } c.fill(); } });
    box(W * 2, H + 18, .6, 0, H / 2 - 9, -D - .3, std(0xffffff, { map: wall, roughness: .5, envMapIntensity: .4 }));
    // 左の壁・わく・天井のあかり・ふちの電球
    box(.4, H, D * 2, -W - .2, H / 2, 0, std(t.wall[1], { roughness: .22, envMapIntensity: .8 })); sideG = box(.2, H, D * 2, W + .2, H / 2, 0, acry); sideG.renderOrder = 5;
    for (const [x, z] of [[-W, D], [W, D], [W, -D], [-W, -D]]) { const m = box(1.8, H + 20, 1.8, x + Math.sign(x) * .9, H / 2 - 10, z + Math.sign(z) * .5, paint); box(.4, H, .4, x + Math.sign(x) * -.1, H / 2, z + Math.sign(z) * 1.4, chrome); }
    box(W * 2 + 3.6, 11, 2, 0, H + 4, D + .6, paint); box(W * 2 + 3.6, 1, D * 2 + 3, 0, H + 1, 0, std(0xfff6e8, { roughness: .8 })); box(W * 2 + 3.8, .5, 2.4, 0, H - 1.6, D + .6, chrome); box(W * 2 + 3.6, 3, 2, 0, -2.2, D + .6, paint); box(W * 2 + 3.8, .5, 2.4, 0, -.5, D + .6, chrome); box(W * 2 + 3.6, 14, 2, 0, -10.5, D + .6, paint);
    const lamp = new T3.MeshBasicMaterial({ color: t.lamp }); box(W * 1.7, .5, 2.6, 0, H - .3, -D + 5, lamp); box(W * 1.7, .5, 2.6, 0, H - .3, D - 4, lamp); box(.6, H - 6, .6, -W + .8, H / 2, -D + .8, lamp); box(.6, H - 6, .6, W - .8, H / 2, -D + .8, lamp);
    const mq = tex(1024, 160, (c, w, h) => { c.fillStyle = '#fff7e4'; c.fillRect(0, 0, w, h); c.fillStyle = '#' + new T3.Color(t.body).getHexString(); c.font = '900 104px "M PLUS Rounded 1c","Hiragino Maru Gothic ProN","Yu Gothic",Meiryo,sans-serif'; c.textAlign = 'center'; c.fillText(['ぬいぐるみの山', '2本の棒と箱', 'わっか引っかけ'][st], w / 2, 118); }); const mp = new T3.Mesh(new T3.PlaneGeometry(38, 6), new T3.MeshBasicMaterial({ map: mq })); mp.position.set(0, H + 4, D + 1.75); cab.add(mp);
    const bg = new T3.SphereGeometry(.62, 10, 8); for (let i = 0; i < 22; i++) for (const y of [H - .1, H + 8.4]) { const m = new T3.Mesh(bg, new T3.MeshBasicMaterial({ color: 0xffe9b0 })); m.position.set(-26 + i * 52 / 21, y, D + 1.9); cab.add(m); bulbs.push(m); }
    (STAGES[st].bars || []).forEach(b => { if (STAGES[st].floor) return; });
    // 前のガラス：ななめの光のすじ
    const gt = tex(512, 512, (c, w, h) => { c.clearRect(0, 0, w, h); c.save(); c.translate(w * .5, h * .5); c.rotate(-.5); for (const [x, q, a] of [[-250, 60, .1], [-165, 14, .1], [150, 80, .07], [245, 18, .08]]) { const g = c.createLinearGradient(x, 0, x + q, 0); g.addColorStop(0, `rgba(255,255,255,${a * .4})`); g.addColorStop(.5, `rgba(255,255,255,${a})`); g.addColorStop(1, `rgba(255,255,255,${a * .3})`); c.fillStyle = g; c.fillRect(x, -500, q, 1000); } c.restore(); const g = c.createRadialGradient(w * .84, h * .13, 2, w * .84, h * .13, 90); g.addColorStop(0, 'rgba(255,240,210,.3)'); g.addColorStop(1, 'rgba(255,240,210,0)'); c.fillStyle = g; c.fillRect(0, 0, w, h); }, true); glass = new T3.Mesh(new T3.PlaneGeometry(W * 2, H), new T3.MeshBasicMaterial({ map: gt, transparent: true, depthWrite: false, blending: T3.AdditiveBlending })); glass.position.set(0, H / 2, D + .4); glass.renderOrder = 9; cab.add(glass);
    // レール
    for (const z of [-D + 1.6, D - 1.6]) box(W * 2, 1.2, 1, 0, 59, z, steel); }

  // ---- アーム ----
  const arm = new T3.Group(); scene.add(arm); let prong = [], claw, rail, trolley, wire, coil, led; const barG = new T3.Group(); scene.add(barG);
  function buildArm(c) { arm.clear(); prong = []; rail = new T3.Group(); for (const x of [-1.5, 1.5]) box(.8, .9, 38, x, 57.6, 0, steel, rail); arm.add(rail); trolley = new T3.Group(); box(6.4, 3, 5.4, 0, 56.4, 0, std(0xf4f0e8, { roughness: .35 }), trolley, true); box(6.6, .6, 5.6, 0, 55.2, 0, std(c, { roughness: .3 }), trolley); arm.add(trolley);
    wire = new T3.Mesh(new T3.CylinderGeometry(.16, .16, 1, 8), steel); arm.add(wire); class H extends T3.Curve { getPoint(t) { const a = t * Math.PI * 2 * 13; return new T3.Vector3(Math.cos(a) * .55, t - .5, Math.sin(a) * .55); } } coil = new T3.Mesh(new T3.TubeGeometry(new H(), 220, .13, 5), std(0x4a4f57, { roughness: .45 })); arm.add(coil);
    claw = new T3.Group(); arm.add(claw); const col = std(c, { roughness: .22, metalness: .1, envMapIntensity: 1.1 }); const L = [[0, 4.6], [1.1, 4.6], [1.5, 4.1], [2.5, 3.5], [2.75, 2.4], [2.75, .6], [2.3, -.1], [1.4, -.9], [.5, -1.3], [0, -1.35]].map(p => new T3.Vector2(p[0], p[1])).reverse(); const hub = new T3.Mesh(new T3.LatheGeometry(L, 30), col); hub.castShadow = true; claw.add(hub); const rg = new T3.Mesh(new T3.TorusGeometry(2.78, .26, 10, 36), chrome); rg.rotation.x = Math.PI / 2; rg.position.y = 1.2; claw.add(rg); led = new T3.Mesh(new T3.TorusGeometry(2.66, .2, 8, 36), new T3.MeshBasicMaterial({ color: 0xffe9a8 })); led.rotation.x = Math.PI / 2; led.position.y = 2.3; claw.add(led); }
  function prongs(w) { prong.forEach(p => claw.remove(p.a)); prong = []; const S = PH.SHAPE[w.c.n], tw = w.c.tw || PH.TIPW[w.c.n]; for (let i = 0; i < w.c.n; i++) { const a = new T3.Group(), h = new T3.Group(); a.rotation.y = -w.az[i]; h.position.x = PH.HUB; a.add(h); claw.add(a); for (let k = 0; k < 3; k++) { const A = S[k], B = S[k + 1], l = Math.hypot(B[0] - A[0], B[1] - A[1]), m = new T3.Mesh(new T3.CapsuleGeometry(.42, l, 5, 12), chrome); m.position.set((A[0] + B[0]) / 2, (A[1] + B[1]) / 2, 0); m.rotation.z = Math.atan2(B[1] - A[1], B[0] - A[0]) - Math.PI / 2; m.scale.z = 1.9 - k * .25; m.castShadow = true; h.add(m); } const t = new T3.Mesh(new T3.CapsuleGeometry(.44, tw * 2, 5, 12), chrome); t.rotation.x = Math.PI / 2; t.position.set(S[3][0], S[3][1], 0); t.castShadow = true; h.add(t); const j = new T3.Mesh(new T3.CylinderGeometry(.75, .75, 2, 14), steel); j.rotation.x = Math.PI / 2; h.add(j); prong.push({ a, h }); } }

  // ---- 景品と、そのほか ----
  const bod = new T3.Group(); scene.add(bod); let items = [], W0 = null, stNow = -1;
  const guide = new T3.Group(); scene.add(guide); { const g = new T3.Mesh(new T3.CylinderGeometry(.16, .16, 1, 8, 1, true), new T3.MeshBasicMaterial({ color: 0xff3b30, transparent: true, opacity: .5, depthWrite: false, blending: T3.AdditiveBlending })); guide.add(g); const o = new T3.Mesh(new T3.RingGeometry(1.1, 1.6, 28), new T3.MeshBasicMaterial({ color: 0xff3b30, transparent: true, opacity: .95, depthTest: false })); o.rotation.x = -Math.PI / 2; o.renderOrder = 8; guide.add(o); }
  const bits = new T3.InstancedMesh(new T3.PlaneGeometry(.9, 1.5), new T3.MeshBasicMaterial({ side: T3.DoubleSide }), 90); bits.frustumCulled = false; bits.count = 0; scene.add(bits); let bp = [];
  const arrows = [0, 1, 2, 3].map(i => { const a = new T3.ArrowHelper(new T3.Vector3(0, 1, 0), new T3.Vector3(), 1, i ? 0x1677ff : 0xe02020, 2, 1.4); a.visible = false; a.traverse(o => { if (o.material) { o.material.depthTest = false; o.material.transparent = true; } o.renderOrder = 12; }); a.line.visible = false; const s = new T3.Mesh(new T3.CylinderGeometry(.32, .32, 1, 8), new T3.MeshBasicMaterial({ color: i ? 0x1677ff : 0xe02020, depthTest: false, transparent: true })); s.position.y = .5; s.renderOrder = 12; a.add(s); a.userData.s = s; scene.add(a); return a; });
  const prize = new T3.Group(); scene.add(prize); let prizeT = -1;
  function setWorld(w, st) { W0 = w; if (st !== stNow) { stNow = st; cabinet(st); buildArm(THEME[st].body); } prongs(w); bod.clear(); items = w.bodies.map((b, i) => { const kind = Object.keys(DEF).find(k => DEF[k] === b.def), g = new T3.Group(), m = kind === 'hako' ? snackBox() : plush(kind, i + (i / 4 | 0)); m.position.set(-b.def.com[0], -b.def.com[1], -b.def.com[2]); const q = new T3.Group(); q.add(m); g.add(q); bod.add(g); return { g, q, m, kind, v: i + (i / 4 | 0), sq: 0, sv: 0, lv: 0 }; });
    barG.clear(); if (!w.c.floor) for (const b of w.c.bars) { const L = b[3] - b[0], m = new T3.Mesh(new T3.CylinderGeometry(b[6] - .12, b[6] - .12, L, 20), chrome); m.rotation.z = Math.PI / 2; m.position.set(0, b[1], b[2]); m.castShadow = m.receiveShadow = true; barG.add(m); for (const x of [-9, 0, 9]) { const r2 = new T3.Mesh(new T3.CylinderGeometry(b[6], b[6], 5.4, 20), std(0xff6f91, { roughness: .75 })); r2.rotation.z = Math.PI / 2; r2.position.set(x, b[1], b[2]); r2.castShadow = r2.receiveShadow = true; barG.add(r2); } } }
  const camP = new T3.Vector3(0, 40, 90), camT = new T3.Vector3(0, 20, 0), wantP = new T3.Vector3(), wantT = new T3.Vector3(), tv = new T3.Vector3(), tq = new T3.Quaternion(); let asp = 1, side = 0, shake = 0;
  const inv = new T3.Matrix4();
  function dents(w) { for (let i = 0; i < items.length; i++) { const it = items[i], d = it.m.userData.dent; if (!d) continue; const b = w.bodies[i], near = !b.out && Math.abs(b.p[0] - w.head.p[0]) < 14 && w.head.p[1] - b.p[1] < 26; if (!near) { for (let k = 0; k < 4; k++) d[k].w = 0; continue; } it.m.updateWorldMatrix(true, false); inv.copy(it.m.matrixWorld).invert(); for (let k = 0; k < Math.min(3, w.c.n); k++) { const t = w.pw[k][3]; tv.set((t[0] + t[3]) / 2, t[1], (t[2] + t[5]) / 2).applyMatrix4(inv); d[k].set(tv.x, tv.y, tv.z, 1.15); } } }
  function draw(w, t, dt, o) { // o: {side, guide, forces}
    const h = w.head.p; rail.position.x = w.car.x; trolley.position.set(w.car.x, 0, w.car.z); const top = 55, y0 = h[1] + 4.5, dx = h[0] - w.car.x, dz = h[2] - w.car.z, L = Math.hypot(dx, top - y0, dz); for (const m of [wire, coil]) { m.position.set(w.car.x + dx / 2, (top + y0) / 2, w.car.z + dz / 2); m.quaternion.setFromUnitVectors(tv.set(0, 1, 0), camT.clone().set(-dx, top - y0, -dz).normalize()); m.scale.set(1, L, 1); }
    claw.position.set(h[0], h[1], h[2]); prong.forEach((p, i) => { p.h.rotation.z = w.th[i]; }); led.material.color.setHex(w.closeCmd ? 0xff5a3c : 0xfff0b8);
    items.forEach((it, i) => { const b = w.bodies[i]; it.g.visible = !b.out || b.p[1] > -15; it.g.position.set(b.p[0], b.p[1], b.p[2]); it.q.quaternion.set(b.q[0], b.q[1], b.q[2], b.q[3]); const dv = b.v[1] - it.lv; it.lv = b.v[1]; if (it.kind !== 'hako') { if (dv > 14) it.sv -= Math.min(4, dv * .05); it.sv += (-it.sq * 420 - it.sv * 13) * dt; it.sq = Math.max(-.16, Math.min(.16, it.sq + it.sv * dt)); it.g.scale.set(1 - it.sq * .5, 1 + it.sq, 1 - it.sq * .5); } });
    dents(w);
    guide.visible = !!o.guide; if (o.guide) { let gy = w.c.floor ? 0 : -16; for (const b of w.bodies) if (!b.out) { for (const k of b.W) { const d = Math.hypot(h[0] - k[0], h[2] - k[2]); if (d < k[6]) gy = Math.max(gy, k[1] + Math.sqrt(k[6] * k[6] - d * d)); } if (b.box) { const R = b.R, q = [h[0] - b.p[0], h[2] - b.p[2]]; if (Math.abs(q[0] * R[0] + q[1] * R[6]) < b.box[0] && Math.abs(q[0] * R[2] + q[1] * R[8]) < b.box[2]) gy = Math.max(gy, b.p[1] + b.box[1]); } } const a = guide.children[0], len = Math.max(1, h[1] - 2 - gy); a.scale.y = len; a.position.set(h[0], gy + len / 2, h[2]); guide.children[1].position.set(h[0], gy + .3, h[2]); }
    // 力の矢印（リプレイのとき）
    arrows.forEach(a => a.visible = false); if (o.forces) { const f = o.forces; f.list.forEach((q, i) => { const l = Math.hypot(q.f[0], q.f[1], q.f[2]) * 6; if (l < 1 || i > 3) return; const a = arrows[i]; a.visible = true; a.position.set(q.p[0], q.p[1], q.p[2]); a.setDirection(tv.set(q.f[0], q.f[1], q.f[2]).normalize()); a.setLength(l, 2, 1.5); a.userData.s.scale.set(1, Math.max(.1, l - 1.6), 1); a.userData.s.position.y = Math.max(.05, (l - 1.6) / 2); }); }
    bulbs.forEach((b, i) => { const on = ((i >> 1) + (t * (o.party ? 9 : 2.5) | 0)) % 3 !== 0; b.material.color.setHex(on ? 0xfff0c0 : 0xb06a35); });
    // 紙ふぶき・とれた景品
    if (bp.length) { const m = new T3.Matrix4(), e = new T3.Euler(); let n = 0; bp.forEach(p => { p.l -= dt; if (p.l <= 0) return; p.v[1] -= 34 * dt; p.v[0] *= 1 - 1.4 * dt; p.v[1] *= 1 - 1.2 * dt; for (let k = 0; k < 3; k++) p.p[k] += p.v[k] * dt; m.makeRotationFromEuler(e.set(p.a + t * p.s, t * p.s * 1.3, 0)); m.setPosition(p.p[0], p.p[1], p.p[2]); bits.setMatrixAt(n, m); bits.setColorAt(n, p.c); n++; }); bits.count = n; bits.instanceMatrix.needsUpdate = true; if (bits.instanceColor) bits.instanceColor.needsUpdate = true; if (!n) bp = []; } else bits.count = 0;
    if (prizeT >= 0) { prizeT += dt; const u = Math.min(1, prizeT / .55), e = 1 + 2.7 * Math.pow(u - 1, 3) + 1.7 * Math.pow(u - 1, 2); prize.visible = true; prize.position.set(cam.position.x * .42, 31.5 + Math.sin(prizeT * 2) * .5, cam.position.z * .42); prize.scale.setScalar(Math.max(.01, e) * .82); prize.rotation.y = Math.sin(prizeT * 1.1) * .55; } else prize.visible = false;
    // カメラ
    side += ((o.side ? 1 : 0) - side) * Math.min(1, dt * 5); const k = asp < 1.1 ? Math.max(1, .98 / asp) : 1, a = side * 1.42; const dist = (o.side ? 96 : 97) * k * (asp < 1.1 ? 1 : 1.06); wantP.set(Math.sin(a) * dist, 41 - side * 8, Math.cos(a) * dist); wantT.set(h[0] * .06, 26, 0); const f = Math.min(1, dt * 6); camP.lerp(wantP, f); camP.setLength(Math.max(camP.length(), dist)); camT.set(wantT.x, wantT.y, 0); cam.position.copy(camP); if (shake > 0) { shake -= dt; cam.position.x += Math.sin(t * 60) * shake * 1.6; } cam.lookAt(camT); if (glass) { glass.material.map.offset.x = -w.car.x * .0016 + side * .4; glass.visible = side < .6; } if (sideG) sideG.visible = side < .5;
    r.shadowMap.autoUpdate = false; if (ql < 2 || fc++ % 2 === 0) r.shadowMap.needsUpdate = true; r.render(scene, cam); }
  let warm = {}; return {
    r, setWorld, draw, get ql() { return ql; }, quality(l) { ql = Math.max(0, Math.min(4, l)); scene.traverse(shells); }, resize(w, h) { const pr = Math.min(mobile ? 1.6 : 1.75, devicePixelRatio || 1); r.setPixelRatio(Math.max(Math.min(pr, .85), pr * QR[ql])); r.setSize(w, h, false); asp = w / h; cam.aspect = asp; cam.fov = asp < 1.1 ? 37 : 40; cam.updateProjectionMatrix(); },
    party(kind, v) { prize.clear(); const m = kind === 'hako' ? snackBox() : plush(kind, v); const c = DEF[kind].com; m.position.set(-c[0], -c[1], -c[2]); prize.add(m); prizeT = 0; bp = []; const R = mulberry(prizeT + performance.now() | 0), cs = [0xff5a4d, 0xffc83d, 0x35c6a0, 0x4aa8ff, 0xff8fc0, 0xffffff].map(COLR); for (let i = 0; i < 90; i++) { const s = i % 2 ? 1 : -1; bp.push({ p: [s * 20, 14, 30], v: [-s * (8 + R() * 34), 28 + R() * 38, (R() - .3) * 14], l: 2 + R() * 1.6, a: R() * 6, s: 2 + R() * 7, c: cs[i % 6] }); } }, partyEnd() { prizeT = -1; prize.clear(); }, bump() { shake = .25; }, info: () => Object.assign({}, r.info.render), get items() { return items; },
    thumb(kind, v) { const key = kind + v % 3; if (warm[key]) return warm[key]; const s = new T3.Scene(); s.environment = scene.environment; s.add(new T3.HemisphereLight(0xffffff, 0xd8b090, 1.3)); const d = new T3.DirectionalLight(0xfff2e0, 2); d.position.set(-6, 12, 14); s.add(d); const m = kind === 'hako' ? snackBox() : plush(kind, v); if (kind === 'hako') { m.rotation.set(1, .5, 0); } s.add(m); const c = new T3.PerspectiveCamera(28, 1, 1, 200); const cy = kind === 'hako' ? 0 : 9; c.position.set(8, cy + 8, 46); c.lookAt(0, cy, 0); const rt = new T3.WebGLRenderTarget(160, 160); rt.texture.colorSpace = T3.SRGBColorSpace; const px = new Uint8Array(160 * 160 * 4), oc = r.getClearAlpha(); r.setRenderTarget(rt); r.setClearColor(0, 0); r.clear(); r.render(s, c); r.readRenderTargetPixels(rt, 0, 0, 160, 160, px); r.setRenderTarget(null); r.setClearColor(0, oc); rt.dispose(); const q = document.createElement('canvas'); q.width = q.height = 160; const x = q.getContext('2d'), im = x.createImageData(160, 160); for (let y = 0; y < 160; y++) for (let i = 0; i < 640; i += 4) { const a = (159 - y) * 640 + i, o = y * 640 + i; for (let k = 0; k < 4; k++) im.data[o + k] = k < 3 ? 255 * Math.pow(px[a + k] / 255, 1 / 2.2) : px[a + 3]; } x.putImageData(im, 0, 0); return warm[key] = q.toDataURL(); } };
}
"""

GAME = r"""
// ---------- あそぶ ----------
const $ = id => document.getElementById(id), MOB = matchMedia('(max-width:760px)').matches, MQ = matchMedia('(prefers-reduced-motion: reduce)'), RM = MQ.matches;
const yen = n => Math.round(n).toLocaleString('ja-JP'), LSK = 'shimulabo_crane_game_v1';
const LVN = ['やさしい', 'ふつう', 'むずかしい'];
const G = { st: 0, lv: 0, L: 0, w: null, p: null, mode: 'demo', snap: '', rec: [], hold: { x: 0, z: 0 }, one: [0, 0], sideOn: false, n: 0, end: '', last: null, busy: 0, dm: 0, wait: 0, party: 0, spd: 1, f: null, tr: null };
let SV = { price: 100, plays: 0, got: 0, shelf: [], best: {} };
try { const s = JSON.parse(localStorage.getItem(LSK) || 'null'); if (s && typeof s.plays === 'number' && Array.isArray(s.shelf)) SV = Object.assign(SV, s); } catch (e) { }
const save = () => { try { localStorage.setItem(LSK, JSON.stringify(SV)); } catch (e) { } };
let V = null; try { V = makeView($('cgMain'), MOB); } catch (e) { $('cgNo3d').hidden = false; }

// ---- 音（はじめは消音） ----
const A = { on: false, c: null, hum: null };
function au() { if (!A.c) { const C = window.AudioContext || window.webkitAudioContext; if (!C) return; A.c = new C(); const o = A.c.createOscillator(), o2 = A.c.createOscillator(), f = A.c.createBiquadFilter(), g = A.c.createGain(); o.type = 'sawtooth'; o2.type = 'square'; o.frequency.value = 74; o2.frequency.value = 111; f.type = 'lowpass'; f.frequency.value = 420; g.gain.value = 0; o.connect(f); o2.connect(f); f.connect(g); g.connect(A.c.destination); o.start(); o2.start(); A.hum = [o, o2, g]; } A.c.resume && A.c.resume(); }
function tone(f, d, v, ty, f2, at) { if (!A.on || !A.c) return; const t = A.c.currentTime + (at || 0), o = A.c.createOscillator(), g = A.c.createGain(); o.type = ty || 'sine'; o.frequency.setValueAtTime(f, t); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + d); g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(v, t + .01); g.gain.exponentialRampToValueAtTime(.0001, t + d); o.connect(g); g.connect(A.c.destination); o.start(t); o.stop(t + d + .02); }
const SE = { click() { tone(520, .06, .12, 'square', 300); }, grab() { tone(240, .12, .1, 'square', 120); tone(1500, .05, .05, 'triangle'); }, thud() { tone(120, .2, .22, 'sine', 50); }, up() { tone(330, .3, .05, 'triangle', 660); }, get() { [523, 659, 784, 1047, 1319].forEach((f, i) => tone(f, .32, .13, 'triangle', 0, i * .1)); }, miss() { tone(300, .3, .09, 'triangle', 170); tone(200, .35, .08, 'triangle', 120, .16); } };
function hum(v, f) { if (!A.hum) return; const t = A.c.currentTime; A.hum[2].gain.setTargetAtTime(A.on ? v : 0, t, .04); A.hum[0].frequency.setTargetAtTime(f, t, .05); A.hum[1].frequency.setTargetAtTime(f * 1.5, t, .05); }
$('cgSnd').addEventListener('click', () => { A.on = !A.on; if (A.on) { au(); SE.click(); } $('cgSnd').textContent = A.on ? '🔊' : '🔇'; $('cgSnd').setAttribute('aria-pressed', A.on); });

const msg = (h, k) => { const m = $('cgMsg'); m.innerHTML = h; m.className = 'cg-msg ' + (k || ''); };
const stat = () => { const now = G.n * SV.price; $('hN').textContent = G.n + '回'; $('hY').textContent = yen(now) + '円'; $('sPlays').textContent = SV.plays + '回'; $('sYen').textContent = yen(SV.plays * SV.price) + '円'; $('sGot').textContent = SV.got + 'こ'; $('sPer').textContent = SV.got ? yen(SV.plays * SV.price / SV.got) + '円' : '—'; $('sPerN').textContent = SV.got ? '平均 ' + (SV.plays / SV.got).toFixed(1) + '回で1こ' : 'まだ取れていません'; const b = SV.best[G.st + '-' + G.lv]; $('sBest').textContent = b ? b + '回' : '—'; $('sBestN').textContent = STN[G.st] + '・' + LVN[G.lv]; };
const STN = ['ぬいぐるみの山', '2本の棒と箱', 'わっか引っかけ'];
function shelf() { const s = $('cgShelf'); const it = SV.shelf.slice(-12).reverse(); s.innerHTML = it.length ? it.map(a => `<div><img alt="${DEF[a[0]] ? DEF[a[0]].name : ''}" src="${V && DEF[a[0]] ? V.thumb(a[0], a[1]) : ''}"><small>${+a[2] || 1}回</small></div>`).join('') : '<p>取れた景品が、ここにならびます。</p>'; }

function fresh(next) { if (next) G.L = (G.L + 1) % 6; G.w = layout(makeStage(G.st, G.lv), G.st, G.lv, G.L); G.snap = G.w.save(); G.p = new PH.Play(G.w); G.f = null; if (V) V.setWorld(G.w, G.st); }
function ready() { // つぎの1回をまつ
  G.w.calm(); G.w.settle(); G.snap = G.w.save(); G.p = new PH.Play(G.w); G.rec = []; G.mode = 'ready'; G.one = [0, 0]; G.hold.x = G.hold.z = 0; G.tr = null; G.f = null; G.spd = 1; btn(); }
function btn() { const e = G.lv === 0, on = G.mode === 'ready' || G.mode === 'move' || G.mode === 'demo'; $('cgPad').hidden = !e; $('cgTwo').hidden = e; $('bX').disabled = !(on && !G.one[0]); $('bZ').disabled = !(on && G.mode !== 'demo' && (G.one[0] === 2 && !G.one[1])); $('bX').classList.toggle('next', on && !G.one[0]); $('bZ').classList.toggle('next', !$('bZ').disabled); document.querySelectorAll('#cgPad button').forEach(b => b.disabled = !on); $('bDrop').disabled = !(G.mode === 'move'); $('bDrop').classList.toggle('next', G.mode === 'move'); $('bRe').disabled = !(G.last && G.mode === 'ready'); $('bNew').disabled = !(on); }
const DEMO = __DEMO__;
function demo() { if (RM) { G.mode = 'demo'; btn(); return; } G.w.load(G.snap); G.w.settle(); G.p = new PH.Play(G.w); const l = DEMO[G.st]; G.dt = l[G.dm++ % l.length]; G.mode = 'demo'; G.wait = 0; btn(); }
function begin() { if (V) V.partyEnd(); G.party = 0; if (G.mode === 'demo') { G.w.load(G.snap); ready(); } if (G.mode === 'ready') { G.mode = 'move'; SV.plays++; G.n++; save(); stat(); msg(G.lv ? '①で <b>よこ</b>、②で <b>おく</b>へ。はなすと止まります。②をはなすと、アームが下ります。' : 'よこと おくに、何回でも動かせます。赤い光が、下りる所です。きまったら <b>下ろす</b>。'); $('cgDemo').hidden = true; btn(); } return G.mode === 'move'; }
function press(ax, d) { if (G.mode !== 'demo' && G.mode !== 'ready' && G.mode !== 'move') return; if (!begin()) return; if (G.lv) { const i = ax === 'x' ? 0 : 1; if (G.one[i] || (i && G.one[0] !== 2)) return; G.one[i] = 1; } G.hold[ax] = d; SE.click(); }
function release(ax) { if (!G.hold[ax]) return; G.hold[ax] = 0; if (G.lv) { const i = ax === 'x' ? 0 : 1; if (G.one[i] === 1) G.one[i] = 2; btn(); if (i) drop(); } }
function drop() { if (G.mode !== 'move') return; G.hold.x = G.hold.z = 0; G.mode = 'run'; G.rec.push([0, 'go']); G.p.go('down'); track(); btn(); SE.click(); msg('下りて、つかみます…'); }
function track() { const w = G.w; G.tr = { y0: w.bodies.map(b => b.p[1]), p0: w.bodies.map(b => b.p.slice()), o0: w.bodies.map(b => b.out), top: 0, i: -1, lost: '', tilt: 0, R0: w.bodies.map(b => b.R[4]) }; }
// つめが景品におよぼしている力（N）をならして取り出す
function forces(w, f) { const k = .94; f = f || { p: w.th.map(() => [0, 0, 0]), f: w.th.map(() => [0, 0, 0]), n: w.th.map(() => 0), t: w.th.map(() => 0), q: w.th.map(() => 0), b: null }; const n = w.th.length; for (let i = 0; i < n; i++) { let x = 0, y = 0, z = 0, a = 0, px = 0, py = 0, pz = 0, tt = 0; for (const c of w.contacts) if (c.A && c.A.claw === i && c.B) { f.b = c.B; const fx = -(c.nx * c.jn + c.tx * c.jt + c.ux * c.ju), fy = -(c.ny * c.jn + c.ty * c.jt + c.uy * c.ju), fz = -(c.nz * c.jn + c.tz * c.jt + c.uz * c.ju); x += fx; y += fy; z += fz; a += c.jn; tt += Math.sqrt(c.jt * c.jt + c.ju * c.ju); px += c.px * c.jn; py += c.py * c.jn; pz += c.pz * c.jn; } const s = 1 / (DT * 1e5); // kg·cm/s² → N は 1/100、cm 単位の力積→力 は 1/DT
    const S = s * 1000; f.f[i][0] = f.f[i][0] * k + x * S * (1 - k); f.f[i][1] = f.f[i][1] * k + y * S * (1 - k); f.f[i][2] = f.f[i][2] * k + z * S * (1 - k); f.n[i] = f.n[i] * k + a * S * (1 - k); f.t[i] = f.t[i] * k + tt * S * (1 - k); if (a > 0) { const g = f.q[i] ? .1 : 1; f.q[i] = 1; f.p[i][0] += (px / a - f.p[i][0]) * g; f.p[i][1] += (py / a - f.p[i][1]) * g; f.p[i][2] += (pz / a - f.p[i][2]) * g; } else if (f.n[i] < .02) f.q[i] = 0; }
  return f; }
function one() { // 物理を1こま進める
  const w = G.w, p = G.p; let cmd = null;
  if (G.mode === 'demo') { if (p.ph === 'idle') { if (G.wait < 1.2) G.wait += DT; else { cmd = { tx: G.dt[0], tz: G.dt[1] }; if (w.car.x === G.dt[0] && w.car.z === G.dt[1]) { p.go('down'); return; } } } }
  else if (G.mode === 'move') { const c = [G.hold.x, G.hold.z], r = G.rec, l = r[r.length - 1]; if (l && l[1] === c[0] && l[2] === c[1]) l[0]++; else r.push([1, c[0], c[1]]); cmd = { x: c[0], z: c[1] }; }
  else if (G.mode === 'replay' && p.ph === 'idle') { const q = G.last.rec[G.ri]; if (q[1] === 'go') { p.go('down'); track(); return; } cmd = { x: q[1], z: q[2] }; if (++G.rk >= q[0]) { G.ri++; G.rk = 0; } }
  const ph = p.ph; p.tick(cmd); if (p.ph !== ph) { if (p.ph === 'grab') { SE.grab(); } if (p.ph === 'up') { SE.up(); if (G.mode === 'run') msg('持ち上がるかな…'); } if (p.ph === 'open') SE.click(); }
  if (G.mode === 'replay') G.f = forces(w, G.f);
  const T = G.tr; if (T && (p.ph === 'up' || p.ph === 'home' || p.ph === 'open')) { let m = -1, mx = 2; w.bodies.forEach((b, i) => { const d = b.p[1] - T.y0[i]; if (!T.o0[i] && d > mx) { mx = d; m = i; } }); if (m >= 0) { if (mx > T.top) { T.top = mx; T.i = m; } } if (T.i >= 0) { const b = w.bodies[T.i], near = w.head.p[1] - b.p[1] < 25 && Math.hypot(b.p[0] - w.head.p[0], b.p[2] - w.head.p[2]) < 13; if (near) { T.lost = ''; } else if (!T.lost) { T.lost = p.ph; T.tilt = Math.acos(Math.max(-1, Math.min(1, b.R[4]))) * 57.3; if (p.ph !== 'open') { SE.thud(); } } } }
  if (p.done) finish(); }
function finish() { const w = G.w, T = G.tr;
  if (G.mode === 'demo') { G.busy = 1; return; }
  if (G.mode === 'replay') { const e = w.save(), a = JSON.parse(e).b, b = JSON.parse(G.last.end).b; let d = 0; a.forEach((q, i) => { for (let k = 0; k < 3; k++) d = Math.max(d, Math.abs(q[0][k] - b[i][0][k])); }); G.diff = d; G.sideOn = G.last.side; sideBtn(); ready(); msg(`🔁 同じ動きを、もう一度 計算しました。止まった場所のちがいは <b>${d.toFixed(3)} cm</b>。${d === 0 ? '同じ所に 同じように下ろすと、<b>必ず同じ結果</b>になります（確率は使っていません）。' : ''}`, 'info'); return; }
  const got = w.bodies.filter((b, i) => b.out && !T.o0[i]); G.last = { snap: G.snap, rec: G.rec, end: w.save(), side: G.sideOn }; const n = G.n; let far = 0; w.bodies.forEach((b, i) => { if (!b.out) far = Math.max(far, Math.hypot(b.p[0] - T.p0[i][0], b.p[1] - T.p0[i][1], b.p[2] - T.p0[i][2])); });
  G.res = { got: got.length, top: T.top, lost: T.lost, tilt: T.tilt, far, n };
  if (got.length) { got.forEach(b => { const i = b.id, it = V ? V.items[i] : { kind: Object.keys(DEF).find(k => DEF[k] === b.def), v: i }; SV.got++; SV.shelf.push([it.kind, it.v, n]); }); SV.shelf = SV.shelf.slice(-40); const k = G.st + '-' + G.lv, nb = !SV.best[k] || n < SV.best[k]; if (nb) SV.best[k] = n; save(); SE.get(); const it = SV.shelf[SV.shelf.length - 1]; if (V) { V.party(it[0], it[1]); } G.party = 4.2; $('cgGet').hidden = false; $('cgGetT').textContent = 'とれた！'; $('cgGetS').textContent = `${DEF[it[0]].name}${got.length > 1 ? ' ほか' : ''}`; $('cgGetN').textContent = `${n}回・使ったつもりのお金 ${yen(n * SV.price)}円${nb ? '　★自己ベスト' : ''}`; msg(`🎉 <b>とれた！</b> ${n}回で ${got.length}こ。1回 ${yen(SV.price)}円なら、<b>${yen(n * SV.price)}円</b> 使ったつもりです。`, 'ok'); G.n = 0; stat(); shelf(); const left = w.bodies.filter(b => !b.out).length; ready(); if (G.st === 1 || left < (G.st ? 1 : 5)) { G.re = true; G.last = null; } btn(); return; }
  SE.miss(); const t = T.top; let s; if (t > 4) { const why = T.lost === 'open' || !T.lost ? (G.st === 1 ? 'でも、棒の上に もどりました。' : 'でも、とりだし口の外に落ちました。') : T.tilt > 28 ? `<b>${Math.round(T.tilt)}度 かたむいて</b>、つめから ぬけました。重心から はなれた所を つかんだのかも。` : '<b>つめから すべって</b> 落ちました。'; s = `${t > 12 ? '😮 おしい！' : ''} ${Math.round(t)}cm 持ち上がりました。${why}`; } else if (far > .5) s = `景品が <b>${far.toFixed(1)}cm</b> 動きました。${G.st === 1 ? 'この「ずらし」を つみかさねると、棒の間に落ちます。' : 'つめは とどいています。'}`; else s = 'つめが、景品を とらえませんでした。「よこから」で、おくゆきを たしかめてみましょう。';
  if (G.n >= 10) s += `<br><small>ここまで ${G.n}回＝${yen(G.n * SV.price)}円ぶん。やめ時を 自分できめるのも、だいじな わざです。</small>`; msg(s, t > 12 ? 'near' : ''); stat(); ready(); if (G.st === 1) { const b = w.bodies[0], L = w.c.lim; if (b.p[0] > L[1] + 3 || b.p[0] < L[0] - 3 || (far < .3 && t < 1 && ++G.stuck > 3)) { G.stuck = 0; msg(s + '<br>箱が 取りにくい所で 止まったら「ならべなおす」を どうぞ（お金はかかりません）。'); } } }
function replay() { if (!G.last || G.mode !== 'ready') return; G.w.load(G.last.snap); G.p = new PH.Play(G.w); G.mode = 'replay'; G.ri = 0; G.rk = 0; G.f = null; G.last.side = G.sideOn; G.sideOn = true; sideBtn(); G.spd = 1; btn(); msg('🔁 <b>いまの1回</b>を、はじめの形から もう一度 計算しています。<b style="color:#d21f1f">赤</b>＝重さ、<b style="color:#1160d0">青</b>＝つめが おす力。', 'info'); }
const sideBtn = () => { $('cgSide').setAttribute('aria-pressed', G.sideOn); $('cgSide').textContent = G.sideOn ? '👁 前から見る' : '👁 よこから'; };
$('cgSide').addEventListener('click', () => { G.sideOn = !G.sideOn; sideBtn(); SE.click(); });
$('bRe').addEventListener('click', replay); $('bNew').addEventListener('click', () => { if (G.mode === 'move') { SV.plays--; G.n--; save(); } fresh(true); G.last = null; G.stuck = 0; ready(); stat(); msg('景品を ならべなおしました。'); $('cgDemo').hidden = true; });
function hold(el, ax, d) { const dn = e => { e.preventDefault(); if (el.disabled) return; try { el.setPointerCapture(e.pointerId); } catch (x) { } el.classList.add('dn'); press(ax, d); }, up = () => { if (!el.classList.contains('dn')) return; el.classList.remove('dn'); release(ax); }; el.addEventListener('pointerdown', dn); for (const k of ['pointerup', 'pointercancel', 'lostpointercapture']) el.addEventListener(k, up); el.addEventListener('contextmenu', e => e.preventDefault()); el.addEventListener('keydown', e => { if ((e.key === 'Enter' || e.key === ' ') && !e.repeat) { e.preventDefault(); e.stopPropagation(); el.classList.add('dn'); press(ax, d); } }); el.addEventListener('keyup', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); e.stopPropagation(); up(); } }); }
hold($('bX'), 'x', 1); hold($('bZ'), 'z', -1); hold($('pL'), 'x', -1); hold($('pR'), 'x', 1); hold($('pU'), 'z', -1); hold($('pD'), 'z', 1); $('bDrop').addEventListener('click', drop);
const KEY = { ArrowLeft: ['x', -1], ArrowRight: ['x', 1], ArrowUp: ['z', -1], ArrowDown: ['z', 1] };
$('cgMain').addEventListener('keydown', e => { const k = KEY[e.key]; if (k) { e.preventDefault(); if (!e.repeat && !(G.lv && (e.key === 'ArrowLeft' || e.key === 'ArrowDown'))) press(k[0], k[1]); } else if (e.key === ' ') { e.preventDefault(); if (!e.repeat) drop(); } }); $('cgMain').addEventListener('keyup', e => { const k = KEY[e.key]; if (k) release(k[0]); });
function pick(attr, cb) { document.querySelectorAll(`[data-${attr}]`).forEach(b => b.addEventListener('click', () => { document.querySelectorAll(`[data-${attr}]`).forEach(q => { const o = q === b; q.classList.toggle('on', o); q.setAttribute('aria-pressed', o); }); cb(+b.dataset[attr]); })); }
const change = () => { G.n = 0; G.last = null; G.party = 0; G.re = false; G.stuck = 0; if (V) V.partyEnd(); $('cgGet').hidden = true; fresh(); stat(); $('cgHow').innerHTML = HOW[G.st]; if (RM) ready(); else demo(); $('cgDemo').hidden = false; msg('ボタンを おすと、スタートします。'); };
const HOW = ['🧸 <b>つかむ</b>だけでなく、おなかや うでの下に つめを <b>引っかける</b> のもコツ。', '📦 はしを持ち上げて <b>少しずつ ずらす</b>。棒の間から 落ちたら成功。うまく つかめると、まるごと 持ち上がる ことも あります。', '⭕ つめの先を、金色の <b>わっかに 通す</b>。体は大きくて つかめません。'];
pick('st', i => { G.st = i; G.L = 0; G.dm = 0; change(); }); pick('lv', i => { G.lv = i; change(); });
$('cgPrice').addEventListener('input', () => { SV.price = Math.max(0, Math.min(10000, Math.round(+$('cgPrice').value || 0))); save(); stat(); }); $('cgPrice').value = SV.price;
$('bEnd').addEventListener('click', () => { const y = SV.plays * SV.price; $('cgBill').hidden = false; $('cgBill').innerHTML = `<b>きょうの まとめ</b><p>${SV.plays}回 遊んで、${SV.got}こ 取れました。1回 ${yen(SV.price)}円なら、使ったつもりのお金は <strong>${yen(y)}円</strong>。${SV.got ? `1こあたり <strong>${yen(y / SV.got)}円</strong> です。` : ''}</p><p>本当に使ったお金は <strong>0円</strong> です。本物のお店へ行く前に、「きょうは いくらまで」を 自分できめておくと、安心して楽しめます。</p><button type="button" class="btn btn-ghost" id="bReset">記録を 0にもどす</button>`; $('bReset').addEventListener('click', () => { SV = { price: SV.price, plays: 0, got: 0, shelf: [], best: {} }; G.n = 0; save(); stat(); shelf(); $('cgBill').hidden = true; }); });

// ---- 画面のくりかえし ----
let vis = true, last = 0, acc = 0, T0 = 0; new IntersectionObserver(e => { vis = e[0].isIntersecting; last = 0; if (!vis) hum(0, 74); }).observe($('cgMain'));
let ema = 16.7, slow = -70, ups = 0;
function size() { if (!V) return; const c = $('cgMain'), w = c.clientWidth, h = c.clientHeight; if (w && h) V.resize(w, h); }
function frame(now) { requestAnimationFrame(frame); if (!vis || document.hidden) { last = 0; return; } if (!last) last = now; if (V && now > last && now - last < 400) { ema += (now - last - ema) * .05; if (++slow > 50 && ema > 21 && V.ql < 4) { V.quality(V.ql + 1); size(); slow = 0; ema = 16.7; } else if (slow > 420 && ema < 17.6 && V.ql > 0 && ups < 5) { ups++; V.quality(V.ql - 1); size(); slow = 0; } } const dt = Math.min(.05, (now - last) / 1000); last = now; T0 += dt; acc += dt * G.spd; let k = 0;
  if (G.busy) { G.busy += dt; if (G.busy > 2) { G.busy = 0; demo(); } } else while (acc >= DT && k < 14) { acc -= DT; k++; if (G.mode === 'ready' || (G.mode === 'demo' && RM)) { G.w.step(); } else { one(); if (G.busy) break; } } if (k >= 14) acc = 0;
  const w = G.w, mv = Math.abs(w.car.vx) + Math.abs(w.car.vz), vv = Math.abs(w.wv); hum(mv > .5 ? .05 : vv > .5 ? .06 : 0, vv > .5 ? 58 + vv : 74 + mv);
  if (G.party > 0) { G.party -= dt; if (G.party <= 0 || (G.mode !== 'ready')) { G.party = 0; V && V.partyEnd(); $('cgGet').hidden = true; if (G.re) { G.re = false; fresh(true); ready(); msg('つぎの景品を ならべました。'); } } }
  if (V) { let f = null; if (G.mode === 'replay' && G.f && G.f.b) { const b = G.f.b, any = G.f.n.reduce((a, c) => a + c, 0) > .1; if (any) f = { list: [{ p: b.p, f: [0, -b.m * 9.8, 0] }, ...G.f.f.map((q, i) => ({ p: G.f.p[i], f: q }))] }; } V.draw(w, T0, dt, { side: G.sideOn, guide: G.lv === 0 && (G.p.ph === 'idle' || G.p.ph === 'down') && G.party <= 0, forces: f, party: G.party > 0 }); } }
"""

LAB = r"""
// ---------- 実験：真横から見る ----------
const Lb = { o: Object.assign({}, LABD), fr: [], i: 0, play: false, key: 0, res: null, t: 0, map: null, vis: false, mvis: false, job: 0 };
const c2 = $('cgLab'), x2 = c2.getContext('2d'), FN = '"Hiragino Sans","Noto Sans JP","Yu Gothic",Meiryo,sans-serif';
function labCalc() { const w = makeLab(Lb.o), b = w.bodies[0], y0 = b.p[1]; let f = null; const fr = []; const W = Lb.o.m * 9.8; let best = 0, bi = 0, lossI = -1, held = 0;
  const r = labRun(w, (p, n) => { f = forces(w, f); if (n % 4) return; const up = f.f.reduce((a, q) => a + q[1], 0); fr.push({ ph: p.ph, p: b.p.slice(), R: Array.from(b.R), h: w.head.p.slice(), th: w.th.slice(), f: f.f.map(q => q.slice()), q: f.p.map(q => q.slice()), n: f.n.slice(), t: f.t.slice(), up, y: b.p[1] - y0 }); const i = fr.length - 1; if (p.ph === 'up' || p.ph === 'grab') { if (up > best) { best = up; bi = i; } } if (b.p[1] - y0 > 1.5 && up > W * .55) { held = i; } });
  let k = bi; if (r.res === 2) { k = fr.findIndex(q => q.ph === 'up' && q.y > 9); if (k < 0) k = held; } else if (r.res === 1) k = held || bi; Lb.fr = fr; Lb.key = k; Lb.res = Object.assign(r, { best, W, tilt: Math.acos(Math.max(-1, Math.min(1, fr[Math.max(0, k)].R[4]))) * 57.3 }); return Lb.res; }
const N1 = v => v.toFixed(1);
function labText() { const r = Lb.res, f = Lb.fr[Lb.key], o = Lb.o; let use = 0; f.n.forEach((n, i) => { if (n > .05) use = Math.max(use, f.t[i] / (n * o.mu)); }); use = Math.min(1, use); $('lW').textContent = N1(r.W) + ' N'; $('lU').textContent = N1(Math.max(0, f.up)) + ' N'; $('lM').textContent = Math.round(use * 100) + '%'; $('lR').textContent = ['上がらない', 'とちゅうで落ちた', '持ち上がった！'][r.res]; $('lR').className = ['no', 'mid', 'ok'][r.res];
  let cx = 0, k = 0; f.n.forEach((n, i) => { cx += f.q[i][0] * n; k += n; }); const off = k ? f.p[0] - cx / k : 0; let s;
  if (r.res === 2) s = `つめが 上向きに ささえる力（青い矢印の 上向き分）と、重さ ${N1(r.W)} N が <b>つり合って</b> います。だから 落ちません。`;
  else if (r.res === 1) s = `いちどは ${Math.round(r.top)}cm 持ち上がりましたが、${r.tilt > 20 ? `景品が <b>${Math.round(r.tilt)}度 かたむいて</b>、つめの ささえが 外れました。` : use > .95 ? 'つめと景品の間が <b>すべって</b>、ささえきれなくなりました。' : 'つめの力が 足りず、つめが <b>開いて</b> ぬけました。'}`;
  else if (r.best < .15) s = 'つめが 景品を とらえていません。ねらう場所を 真ん中に近づけてみましょう。';
  else if (r.best < r.W * .97) s = `つめが 上向きに出せた力は、いちばん大きいときで <b>${N1(r.best)} N</b>。重さ ${N1(r.W)} N に <b>とどかない</b> ので、つめが 開いて ぬけます。`;
  else s = `力は 足りていますが、<b>${Math.abs(o.com) > 1.4 ? '重心が ' + (o.com > 0 ? '右' : '左') + 'に ずれていて' : 'つめの当たりが かたよっていて'}</b>、持ち上げる前に かたむいて ぬけました。`;
  if (r.res < 2 && Math.abs(o.com) > 1.4 && r.best < r.W * .97) s += `重心が ${o.com > 0 ? '右' : '左'}に ${N1(Math.abs(o.com))}cm ずれているので、片方の つめに 重さが かたよっています。`;
  if (r.res < 2 && use > .95 && o.mu < .25) s += ' まさつは 限界（100%）まで使っていて、これ以上 ふんばれません。'; $('lT').innerHTML = s; }
function furEdge(x, cx, cy, r, col, hi, lo, seed) { const R = mulberry(seed); x.beginPath(); const n = Math.max(26, r * 1.9 | 0); for (let i = 0; i <= n; i++) { const a = i / n * 6.2832, q = r * (1 + (i % 2 ? .055 : -.01) + (R() - .5) * .02); x.lineTo(cx + Math.cos(a) * q, cy + Math.sin(a) * q); } x.closePath(); const g = x.createRadialGradient(cx - r * .4, cy - r * .5, r * .1, cx, cy, r * 1.08); g.addColorStop(0, hi); g.addColorStop(.55, col); g.addColorStop(1, lo); x.fillStyle = g; x.fill(); x.save(); x.globalAlpha = .22; x.strokeStyle = lo; x.lineWidth = Math.max(.7, r * .018); for (let i = 0; i < r * .9; i++) { const a = R() * 6.28, d = Math.sqrt(R()) * r * .92, px = cx + Math.cos(a) * d, py = cy + Math.sin(a) * d; x.beginPath(); x.moveTo(px, py); x.quadraticCurveTo(px + 1, py + r * .04, px - r * .015, py + r * .085); x.stroke(); } x.restore(); }
function arrow(x, x0, y0, x1, y1, col, w) { const a = Math.atan2(y1 - y0, x1 - x0), l = Math.hypot(x1 - x0, y1 - y0); if (l < 5) return; const h = Math.min(w * 2.6, l * .6), bx = x1 - Math.cos(a) * h, by = y1 - Math.sin(a) * h; x.lineCap = 'round'; for (const [c, k] of [['#fff', w + 3.5], [col, w]]) { x.strokeStyle = c; x.lineWidth = k; x.beginPath(); x.moveTo(x0, y0); x.lineTo(bx, by); x.stroke(); x.beginPath(); const e = c === '#fff' ? 2 : 0, hw = h * .55 + e; x.moveTo(x1 + Math.cos(a) * e * 1.4, y1 + Math.sin(a) * e * 1.4); x.lineTo(bx - Math.sin(a) * hw - Math.cos(a) * e, by + Math.cos(a) * hw - Math.sin(a) * e); x.lineTo(bx + Math.sin(a) * hw - Math.cos(a) * e, by - Math.cos(a) * hw - Math.sin(a) * e); x.closePath(); x.fillStyle = c; x.fill(); } }
function tag(x, s, px, py, col, W) { x.font = '800 12.5px ' + FN; const w = x.measureText(s).width + 14; px = Math.max(4, Math.min(W - w - 4, px)); x.fillStyle = 'rgba(255,255,255,.94)'; x.beginPath(); x.roundRect(px, py - 11, w, 22, 11); x.fill(); x.strokeStyle = col; x.lineWidth = 1.5; x.stroke(); x.fillStyle = col; x.textBaseline = 'middle'; x.fillText(s, px + 7, py + 1); x.textBaseline = 'alphabetic'; }
function labDraw() { const W = c2.clientWidth, H = c2.clientHeight, d = Math.min(2, devicePixelRatio || 1); if (!W) return; if (c2.width !== Math.round(W * d)) { c2.width = Math.round(W * d); c2.height = Math.round(H * d); } const x = x2; x.setTransform(d, 0, 0, d, 0, 0); const f = Lb.fr[Math.min(Lb.fr.length - 1, Lb.i | 0)]; if (!f) return;
  const S = H / 45, gx = W / 2, gy = H - 3.4 * S, X = v => gx + v * S, Y = v => gy - v * S;
  let g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#fdeedd'); g.addColorStop(1, '#f6d6ba'); x.fillStyle = g; x.fillRect(0, 0, W, H); x.fillStyle = 'rgba(255,255,255,.4)'; for (let i = -40; i < 40; i += 8) { x.beginPath(); x.moveTo(X(i), 0); x.lineTo(X(i + 4), 0); x.lineTo(X(i + 1), gy); x.lineTo(X(i - 3), gy); x.fill(); }
  g = x.createLinearGradient(0, gy, 0, H); g.addColorStop(0, '#c98a5b'); g.addColorStop(1, '#9c6239'); x.fillStyle = g; x.fillRect(0, gy, W, H - gy); x.fillStyle = 'rgba(255,240,220,.65)'; x.fillRect(0, gy, W, 2);
  x.font = '700 11px ' + FN; x.fillStyle = 'rgba(110,60,30,.75)'; x.textAlign = 'right'; for (let i = 10; i <= 30; i += 10) { x.fillRect(W - 12, Y(i), 12, 1.5); x.fillText(i + 'cm', W - 15, Y(i) + 4); } x.textAlign = 'left';
  // 影
  const hgt = Math.max(0, f.p[1] - 6); x.fillStyle = `rgba(90,45,20,${.34 / (1 + hgt * .06)})`; x.beginPath(); x.ellipse(X(f.p[0]), gy + 4, S * (7 + hgt * .12), S * 1.1, 0, 0, 7); x.fill();
  // ワイヤー・アーム
  const hx = X(f.h[0]), hy = Y(f.h[1]); x.strokeStyle = '#55585e'; x.lineWidth = 3; x.beginPath(); x.moveTo(X(Lb.o.dx), -4); x.lineTo(hx, hy - 4 * S); x.stroke(); x.strokeStyle = '#2b2b30'; x.lineWidth = 2; x.beginPath(); const y1 = hy - 4 * S; for (let i = 0; i <= 60; i++) { const u = i / 60; x.lineTo(X(Lb.o.dx) * (1 - u) + hx * u + Math.sin(u * 62) * S * .7, -4 + (y1 + 4) * u); } x.stroke();
  const SH = PH.SHAPE[3], prong = i => { const a = Math.PI / 2 + i * Math.PI * 2 / 3, ca = Math.cos(a), c = Math.cos(f.th[i]), s = Math.sin(f.th[i]); const P = SH.map(([r, y]) => [hx + ca * (PH.HUB + r * c - y * s) * S, hy - (y * c + r * s) * S]); x.lineJoin = x.lineCap = 'round'; for (const [col, w, o] of [['#5d666e', 1.15, 0], ['#aeb9c1', .85, -.06], ['#f4f9fb', .3, -.2]]) { x.strokeStyle = col; x.lineWidth = w * S; x.beginPath(); P.forEach((p, k) => x.lineTo(p[0] + o * S, p[1] + o * S)); x.stroke(); } const t = P[3], tw = PH.TIPW[3] * Math.abs(Math.sin(a)); x.strokeStyle = '#5d666e'; x.lineWidth = 1.15 * S; x.beginPath(); x.moveTo(t[0] - tw * S, t[1]); x.lineTo(t[0] + tw * S, t[1]); x.stroke(); x.strokeStyle = '#cfd8dd'; x.lineWidth = .7 * S; x.stroke(); };
  prong(1); prong(2);
  // くま
  const R = f.R, cm = [Lb.o.com, 6.6, 1], P3 = (a, b, c) => { a -= cm[0]; b -= cm[1]; c -= cm[2]; return [X(f.p[0] + R[0] * a + R[1] * b + R[2] * c), Y(f.p[1] + R[3] * a + R[4] * b + R[5] * c), f.p[2] + R[6] * a + R[7] * b + R[8] * c]; };
  const C = ['#b9783f', '#dfa468', '#7d4a22'], L = ['#f3d9b0', '#fff1da', '#cfa777'], pc = []; const ad = (a, b, c, r, q, s) => { const p = P3(a, b, c); pc.push([p[2] + r * .4, () => furEdge(x, p[0], p[1], r * S, q[0], q[1], q[2], s)]); };
  ad(0, 5.4, 0, 5.2, C, 1); ad(0, 12.2, .4, 4.6, C, 2); for (const k of [1, -1]) { ad(k * 3.5, 15.6, .2, 1.8, C, 3); ad(k * 3.5, 15.6, .9, 1, L, 4); for (let u = 0; u < 9; u++) { ad(k * (4.4 + 2.5 * u / 8), 7.8 - 2.9 * u / 8, .8 + 1.4 * u / 8, 1.6, C, 5); } ad(k * 3.1, 2.05, 4, 2, C, 9); ad(k * 3.6, 2, 6.2, 2, L, 10); } ad(0, 5, 3.2, 3.2, L, 11); ad(0, 11.1, 3.9, 1.8, L, 12); pc.sort((a, b) => a[0] - b[0]).forEach(p => p[1]());
  const el = (a, b, c, r, r2, col) => { const p = P3(a, b, c); x.fillStyle = col; x.beginPath(); x.ellipse(p[0], p[1], r * S, r2 * S, -Math.atan2(R[3], R[0]), 0, 7); x.fill(); return p; }; for (const k of [1, -1]) { el(k * 1.9, 12.9, 4.6, .52, .6, '#18110f'); el(k * 1.9 + .18, 13.15, 4.8, .17, .17, '#fff'); el(k * 3.1, 11.5, 3.7, .8, .5, 'rgba(229,120,100,.65)'); } el(0, 11.75, 5.5, .65, .45, '#18110f'); { const a = P3(-3.6, 8.9, 1), b = P3(3.6, 8.9, 1), m = P3(0, 7.9, 5); x.strokeStyle = '#a82c2c'; x.lineWidth = 1.35 * S; x.beginPath(); x.moveTo(a[0], a[1]); x.quadraticCurveTo(m[0], m[1], b[0], b[1]); x.stroke(); x.strokeStyle = '#d23c3c'; x.lineWidth = 1 * S; x.stroke(); }
  // 頭と手前のつめ
  g = x.createLinearGradient(hx - 3 * S, 0, hx + 3 * S, 0); g.addColorStop(0, '#f58a63'); g.addColorStop(.4, '#e4572e'); g.addColorStop(1, '#a33514'); x.fillStyle = g; x.beginPath(); x.moveTo(hx - 1.2 * S, hy - 4.6 * S); x.lineTo(hx + 1.2 * S, hy - 4.6 * S); x.quadraticCurveTo(hx + 2.8 * S, hy - 3.6 * S, hx + 2.8 * S, hy - 1 * S); x.quadraticCurveTo(hx + 2.4 * S, hy + 1.3 * S, hx, hy + 1.4 * S); x.quadraticCurveTo(hx - 2.4 * S, hy + 1.3 * S, hx - 2.8 * S, hy - S); x.quadraticCurveTo(hx - 2.8 * S, hy - 3.6 * S, hx - 1.2 * S, hy - 4.6 * S); x.fill(); x.fillStyle = '#e9eef0'; x.fillRect(hx - 2.9 * S, hy - 1.5 * S, 5.8 * S, .5 * S);
  x.globalAlpha = .5; prong(0); x.globalAlpha = 1;
  // 力の矢印
  const FS = S * 3.1, com = [X(f.p[0]), Y(f.p[1])], WN = Lb.o.m * 9.8; let cx = 0, k = 0; f.n.forEach((n, i) => { cx += f.q[i][0] * n; k += n; }); const act = k > .08; if (act) { x.setLineDash([5, 5]); x.lineWidth = 1.6; x.strokeStyle = '#d21f1f'; x.beginPath(); x.moveTo(com[0], Y(f.p[1] + 13)); x.lineTo(com[0], Y(f.p[1] - 8)); x.stroke(); x.setLineDash([]); }
  arrow(x, com[0], com[1], com[0], com[1] + WN * FS, '#d21f1f', 6); let big = -1; if (act) f.f.forEach((q, i) => { const l = Math.hypot(q[0], q[1]); if (l < .12) return; if (big < 0 || l > Math.hypot(f.f[big][0], f.f[big][1])) big = i; arrow(x, X(f.q[i][0]), Y(f.q[i][1]), X(f.q[i][0]) + q[0] * FS, Y(f.q[i][1]) - q[1] * FS, '#1160d0', 5); });
  x.save(); x.translate(com[0], com[1]); for (let i = 0; i < 4; i++) { x.beginPath(); x.moveTo(0, 0); x.arc(0, 0, 7.5, i * Math.PI / 2, (i + 1) * Math.PI / 2); x.fillStyle = i % 2 ? '#fff' : '#111'; x.fill(); } x.strokeStyle = '#111'; x.lineWidth = 1.6; x.beginPath(); x.arc(0, 0, 7.5, 0, 7); x.stroke(); x.restore();
  const lf = big >= 0 && X(f.q[big][0]) < com[0]; tag(x, '重心', com[0] + (lf ? 14 : -62), com[1] + 2, '#111', W); tag(x, `重さ ${N1(WN)}N`, com[0] + 12, Math.min(H - 13, com[1] + WN * FS * .75), '#d21f1f', W); if (big >= 0) { const q = f.f[big], r = X(f.q[big][0]) < com[0]; tag(x, `つめ1本 ${N1(Math.hypot(q[0], q[1], q[2]))}N`, X(f.q[big][0]) + (r ? -118 : 26), Y(f.q[big][1]) + 16, '#1160d0', W); }
  const nm = { down: '下ろす', grab: 'つかむ', up: '持ち上げる', home: '持ったまま', open: '持ったまま' }[f.ph] || ''; tag(x, (Math.abs(Lb.i - Lb.key) < 1 && !Lb.play ? '📌 ' + ['いちばん力が出た時', '落ちる すこし前', '持ち上げている時'][Lb.res.res] : nm), 8, 18, '#7a3d12', W); }
function labGo(play) { labCalc(); labText(); Lb.play = play && !RM; Lb.i = Lb.play ? Math.max(0, Lb.fr.findIndex(q => q.ph === 'grab') - 25) : Lb.key; Lb.t = 0; $('lS').max = Lb.fr.length - 1; $('lS').value = Lb.i | 0; $('lGo').textContent = '▶ つかんでみる'; Lb.dirty = true; }
const SL = [['lCom', 'com', v => v === 0 ? 'まん中' : (v > 0 ? '右へ ' : '左へ ') + N1(Math.abs(v)) + 'cm'], ['lF', 'F', v => N1(v) + ' N'], ['lOpen', 'open', v => (2 * (PH.HUB + PH.SHAPE[3][3][0] * Math.cos(v) - PH.SHAPE[3][3][1] * Math.sin(v))).toFixed(0) + ' cm'], ['lMu', 'mu', v => v.toFixed(2) + (v < .15 ? '（つるつる）' : v > .45 ? '（すべらない）' : '')], ['lDx', 'dx', v => v === 0 ? 'まん中' : (v > 0 ? '右へ ' : '左へ ') + N1(Math.abs(v)) + 'cm']];
let deb = 0; function slSync() { SL.forEach(([id, k, f]) => { $(id).value = Lb.o[k]; $(id + 'V').textContent = f(Lb.o[k]); }); $('lDz').textContent = Lb.o.dz ? `（おくゆきは ${Lb.o.dz > 0 ? '手前' : 'おく'}へ ${Math.abs(Lb.o.dz)}cm）` : ''; }
SL.forEach(([id, k]) => $(id).addEventListener('input', () => { Lb.o[k] = +$(id).value; if (k === 'dx') Lb.o.dz = 0; slSync(); clearTimeout(deb); deb = setTimeout(() => { labGo(false); if (k !== 'dx') mapOld(); else mapDraw(); }, 60); }));
$('lGo').addEventListener('click', () => labGo(true)); $('lS').addEventListener('input', () => { Lb.play = false; Lb.i = +$('lS').value; Lb.dirty = true; }); $('lKey').addEventListener('click', () => { Lb.play = false; Lb.i = Lb.key; $('lS').value = Lb.key; Lb.dirty = true; });
const PRE = { base: {}, weak: { F: .7 }, slip: { mu: .1 }, head: { com: 3.5 }, edge: { dx: -5 } }; document.querySelectorAll('[data-pre]').forEach(b => b.addEventListener('click', () => { document.querySelectorAll('[data-pre]').forEach(q => q.classList.toggle('on', q === b)); Object.assign(Lb.o, LABD, PRE[b.dataset.pre]); slSync(); labGo(true); mapOld(); }));
$('lSpd').addEventListener('click', () => { Lb.slow = !Lb.slow; $('lSpd').setAttribute('aria-pressed', !!Lb.slow); $('lSpd').classList.toggle('on', !!Lb.slow); });
new IntersectionObserver(e => { Lb.vis = e[0].isIntersecting; Lb.dirty = true; if (Lb.vis && !Lb.seen) { Lb.seen = true; labGo(true); } }).observe(c2);
let l2 = 0; (function lf(t) { requestAnimationFrame(lf); const dt = Math.min(.05, (t - l2) / 1000 || 0); l2 = t; if (!Lb.vis) return; if (Lb.play) { Lb.i += dt * 60 * (Lb.slow ? .3 : 1); if (Lb.i >= Lb.fr.length - 1) { Lb.i = Lb.fr.length - 1; Lb.hold = (Lb.hold || 0) + dt; if (Lb.hold > .7) { Lb.hold = 0; Lb.play = false; Lb.i = Lb.key; } } $('lS').value = Lb.i | 0; Lb.dirty = true; } if (Lb.dirty) { Lb.dirty = false; labDraw(); } })(0);

// ---------- ねらう場所の地図 ----------
const c3 = $('cgMap'), x3 = c3.getContext('2d'), MX = 15, MZ = 9, mx = i => i - 7, mz = j => (j - 4) * 1.5; let mp = new Int8Array(MX * MZ).fill(-1), mst = 'none', mjob = 0;
const mapOrder = Array.from({ length: MX * MZ }, (_, i) => i).sort((a, b) => Math.hypot(mx(a % MX), mz(a / MX | 0)) - Math.hypot(mx(b % MX), mz(b / MX | 0)));
function mapOld() { mjob++; if (mst !== 'none') mst = 'old'; $('mGo').textContent = '🗺️ いまの条件で 地図をつくる'; $('mGo').classList.add('next'); mapDraw(); }
function mapGo() { const id = ++mjob, o = Object.assign({}, Lb.o); mp.fill(-1); mst = 'run'; $('mGo').classList.remove('next'); let k = 0; const f = () => { if (id !== mjob) return; if (!Lb.mvis || document.hidden || G.mode === 'run' && vis) { setTimeout(f, 200); return; } const t = performance.now(); while (k < mapOrder.length && performance.now() - t < 14) { const i = mapOrder[k++]; mp[i] = labRun(makeLab(Object.assign({}, o, { dx: mx(i % MX), dz: mz(i / MX | 0) }))).res; } $('mGo').textContent = `計算中… ${Math.round(k / mapOrder.length * 100)}%`; mapDraw(); if (k < mapOrder.length) setTimeout(f, 10); else { mst = 'done'; $('mGo').textContent = '🗺️ もう一度つくる'; mapText(); } }; f(); }
const mapCnt = () => { const c = [0, 0, 0]; mp.forEach(v => { if (v >= 0) c[v]++; }); return c; };
function mapText() { const c = mapCnt(); $('mT').innerHTML = `${MX * MZ}か所の うち、<b>持ち上がった ${c[2]}</b>・とちゅうで落ちた ${c[1]}・上がらない ${c[0]}。ちがうのは <b>ねらう場所だけ</b>です。マスを おすと、その場所を 上の図で たしかめられます。`; }
function mapDraw() { const W = c3.clientWidth, H = c3.clientHeight, d = Math.min(2, devicePixelRatio || 1); if (!W) return; if (c3.width !== Math.round(W * d)) { c3.width = Math.round(W * d); c3.height = Math.round(H * d); } const x = x3; x.setTransform(d, 0, 0, d, 0, 0); x.fillStyle = '#fdf4e8'; x.fillRect(0, 0, W, H); const cw = W / MX, ch = (H - 4) / MZ, S = cw, X = v => (v + 7.5) * cw, Z = v => 2 + (v / 1.5 + 4.5) * ch, sz = ch / 1.5;
  mp.forEach((v, i) => { const a = i % MX * cw, b = 2 + (i / MX | 0) * ch; x.fillStyle = v < 0 ? 'rgba(120,80,50,.09)' : ['#efe3d6', '#ffc56b', '#3aa981'][v]; x.beginPath(); x.roundRect(a + 1, b + 1, cw - 2, ch - 2, 4); x.fill(); });
  // 上から見た くま（うすく）
  x.save(); x.globalAlpha = .3; x.strokeStyle = '#7d4a22'; x.lineWidth = 2; const e = (a, c, r, r2) => { x.beginPath(); x.ellipse(X(a), Z(c), r * S, (r2 || r) * sz, 0, 0, 7); x.stroke(); }; e(0, 0, 5.1, 4.9); e(0, .4, 4.6, 4.4); for (const k of [1, -1]) { e(k * 3.5, .2, 1.7, 1.2); e(k * 3.4, 5, 2); e(k * 5.9, 1.6, 1.7); } x.restore();
  x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = `800 ${Math.min(17, cw * .62)}px ${FN}`; mp.forEach((v, i) => { if (v < 0) return; x.fillStyle = ['#a08d7b', '#7a4300', '#fff'][v]; x.fillText(['×', '△', '○'][v], (i % MX + .5) * cw, 2 + ((i / MX | 0) + .54) * ch); }); x.textAlign = 'left'; x.textBaseline = 'alphabetic';
  x.strokeStyle = '#d21f1f'; x.lineWidth = 3; x.strokeRect(X(Lb.o.dx) - cw / 2, Z(Lb.o.dz) - ch / 2, cw, ch); if (mst === 'old') { x.fillStyle = 'rgba(253,244,232,.6)'; x.fillRect(0, 0, W, H); } }
$('mGo').addEventListener('click', mapGo); c3.addEventListener('click', e => { const r = c3.getBoundingClientRect(), i = Math.max(0, Math.min(MX - 1, (e.clientX - r.left) / r.width * MX | 0)), j = Math.max(0, Math.min(MZ - 1, (e.clientY - r.top) / r.height * MZ | 0)); Lb.o.dx = mx(i); Lb.o.dz = mz(j); slSync(); labGo(true); mapDraw(); $('cgLab').scrollIntoView({ block: 'center', behavior: RM ? 'auto' : 'smooth' }); });
new IntersectionObserver(e => { Lb.mvis = e[0].isIntersecting; if (Lb.mvis) { mapDraw(); if (mst === 'none') mapGo(); } }).observe(c3);

// ---- シェア・はじまり ----
const shareText = () => `クレーンゲーム シミュレーターで ${SV.plays}回 遊んで ${SV.got}こ 取れた！ 使ったつもりのお金は ${yen(SV.plays * SV.price)}円（1回${yen(SV.price)}円の設定）。確率なし、力の計算だけで きまるクレーンゲーム`;
$('shareBtn').addEventListener('click', () => window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n#シミュラボ\n') + '&url=' + encodeURIComponent('https://shimulabo.com/sims/crane-game/'), '_blank', 'noopener'));
$('copyBtn').addEventListener('click', async () => { const b = $('copyBtn'), o = b.textContent; try { await navigator.clipboard.writeText(shareText() + '\nhttps://shimulabo.com/sims/crane-game/'); b.textContent = 'コピーしました'; } catch (e) { b.textContent = 'コピーできませんでした'; } setTimeout(() => b.textContent = o, 1600); });
addEventListener('resize', () => { size(); Lb.dirty = true; mapDraw(); });
size(); change(); slSync(); shelf(); requestAnimationFrame(frame);
window.__t = { G, Lb, PH, V, get SV() { return SV; }, makeStage, layout, makeLab, labRun, LABD, labCalc, STAGES, DEF,
  // ねらって1回あそぶ（画面とは別の台で計算）
  play1(w, x, z) { const p = new PH.Play(w), o0 = w.bodies.map(b => b.out); let n = 0; while (n++ < 4000 && !(w.car.x === x && w.car.z === z)) p.tick({ tx: x, tz: z }); p.go('down'); n = 0; while (!p.done && n++ < 6000) p.tick(); return w.bodies.filter((b, i) => b.out && !o0[i]).length; },
  same(st, lv, x, z) { const r = [0, 1].map(() => { const w = layout(makeStage(st, lv), st, lv, 1); this.play1(w, x, z); return w.save(); }); return r[0] === r[1]; },
  get s() { return { mode: G.mode, ph: G.p.ph, n: G.n, st: G.st, lv: G.lv, car: [G.w.car.x, G.w.car.z], res: G.res, diff: G.diff, plays: SV.plays, got: SV.got, msg: $('cgMsg').textContent, info: V && V.info() }; } };
"""

PILES = r"""[[["bear",-6.714,6.825,-13.875,-0.0486,0.2294,0.1991,0.9515],["bunny",8.902,6.064,-11.059,-0.0526,-0.5392,-0.0091,0.8405],["chick",20.88,5.812,-11.57,0.119,0.8298,0.1876,0.512],["kabu",-18.918,5.672,-7.488,-0.0653,0.0181,0.0769,0.9947],["bear",-3.847,6.152,0.147,-0.5482,0.2437,0.4813,0.6391],["bunny",7.448,6.889,0.442,0.0369,0.2399,0.026,0.9697],["chick",19.67,6.049,-0.072,-0.0742,-0.8185,-0.405,0.4007],["kabu",-1.011,6.183,13.736,0.2025,0.0091,0.2683,0.9418],["bear",12.006,6.422,11.596,-0.0186,0.7365,0.0143,0.676],["bunny",-1.147,14.095,-10.107,-0.3479,0.809,-0.177,0.4395]],[["bunny",-9.372,6.635,-13.057,-0.1009,0.73,-0.0281,0.6753],["chick",2.109,7.002,-12.071,-0.2693,0.474,0.4683,0.6953],["kabu",14.524,7.146,-13.839,0.0136,-0.2204,-0.7576,0.6142],["bear",-17.476,6.55,-5.266,-0.0051,-0.0885,-0.0004,0.9961],["bunny",1.453,11.068,1.729,0.1483,-0.9209,-0.2,0.3001],["chick",18.013,5.856,-1.155,-0.1376,-0.111,-0.2729,0.9457],["kabu",18.566,5.795,10.717,-0.1006,-0.2883,-0.1024,0.9467],["bear",-5.564,11.691,9.745,0.3895,0.1233,-0.2736,0.8707],["bunny",3.649,6.974,15.029,0.1776,-0.0625,-0.7249,0.6627],["chick",8.849,14.171,9.979,0.4757,0.2086,-0.8455,-0.1239]],[["chick",-10.623,5.164,-13.804,-0.1651,0.3963,-0.1902,0.8829],["kabu",6.497,6.974,-7.248,-0.262,-0.2222,0.5812,0.7377],["bear",17.435,6.539,-10.507,-0.1189,0.4181,-0.0363,0.8998],["bunny",-18.881,6.315,-4.023,0.1366,0.8678,0.2801,0.387],["chick",-3.366,5.987,-0.894,-0.47,0.5476,0.0055,0.6922],["kabu",3.323,13.378,3.86,-0.408,-0.8804,-0.1744,0.1674],["bear",17.199,9.311,2.359,0.2759,0.1701,0.2518,0.9119],["bunny",-3.063,6.835,10.151,0.0305,0.4542,0.1109,0.8834],["chick",10.25,6.3,10.623,0.161,0.808,0.5039,0.2595]],[["kabu",-7.403,5.566,-10.468,-0.0146,-0.919,-0.0586,0.3897],["bear",8.196,8.775,-13.042,0.0546,0.4318,-0.3538,0.8279],["bunny",19.651,6.475,-11.457,-0.0098,0.6959,0.0096,0.718],["chick",-19.108,5.969,-12.155,-0.3606,0.3869,-0.1022,0.8425],["kabu",0.773,6.443,-1.197,0.3724,-0.7931,-0.0432,0.48],["bear",14.069,6.421,-1.87,-0.0232,0.136,-0.0013,0.9904],["bunny",19.862,9.302,5.201,0.2436,-0.1611,-0.1083,0.9502],["chick",-1.229,5.791,14.653,-0.0272,-0.1581,-0.0423,0.9861],["kabu",16.203,5.596,13.019,0.233,0.0243,0.0109,0.9721],["bear",4.921,12.822,10.124,0.3749,-0.425,-0.5875,0.5776]],[["bear",-13.546,7.226,-13.122,-0.0293,0.0837,0.3531,0.9314],["bunny",2.819,5.365,-15.06,-0.2248,0.2558,0.4346,0.8337],["chick",20.662,5.89,-12.471,-0.2456,0.2461,-0.1908,0.918],["kabu",-18.414,5.868,-4.694,0.3477,-0.2688,0.1989,0.876],["bear",-3.861,6.384,-2.043,-0.3239,-0.4577,0.1536,0.8136],["bunny",10.467,6.352,-3.657,-0.3554,-0.3914,-0.2991,0.7944],["chick",20.155,7.055,1.662,0.4382,-0.7102,0.1792,0.5211],["kabu",-1.185,5.821,12.168,0.1809,-0.7724,0.0166,0.6086],["bear",13.725,6.501,11.988,-0.0425,-0.5167,-0.1691,0.8383],["bunny",6.465,12.701,5.392,0.4215,-0.4666,-0.672,0.3912]],[["bunny",-6.412,6.431,-12.555,-0.0628,0.1661,0.0309,0.9836],["chick",6.366,5.851,-12.888,-0.0067,-0.3777,-0.0548,0.9243],["kabu",19.018,5.905,-13.079,-0.0948,0.3236,-0.1499,0.9294],["bear",-17.752,6.485,-6.032,-0.0113,-0.1116,-0.0015,0.9937],["bunny",-3.822,6.491,-1.48,-0.0674,0.5694,0.2517,0.7797],["chick",12.276,5.718,-0.757,-0.2166,-0.1218,-0.2559,0.9342],["kabu",18.46,10.258,13.125,0.6436,0.0548,0.648,-0.4036],["bear",-2.595,6.546,11.67,-0.1008,0.2602,0.255,0.9258],["bunny",10.521,6.509,10.463,-0.1232,0.5828,0.0665,0.8005],["chick",2.731,11.042,0.579,0.515,-0.3327,0.0098,0.79]]]"""

# 見本の動きで ねらう場所（やさしい・1番目のならべ方で取れる所）
DEMO = [[[8, 0.5], [-0.5, -11.5], [-1, 11.5]], [[2, -4], [4, 4]], [[2, 2], [14, -6], [6, 0]]]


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
    js = "\n".join([PHYS, "const PILES = " + PILES + ";", STAGES, VIEW, GAME.replace("__DEMO__", json.dumps(DEMO)), LAB])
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
    <p class="cg-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead">{esc(LEAD)}</p>
    <p class="cg-note" style="font-weight:400">{NOTE}</p>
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

<script type="module">
import * as THREE from "../../assets/three/three.module.js";
{js}</script>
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
