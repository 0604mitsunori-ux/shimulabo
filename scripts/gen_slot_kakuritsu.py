# -*- coding: utf-8 -*-
"""からくりスロット 確率シミュレーター（2026-12-22・リクエスト「スロット作って」）
   sims/slot-kakuritsu/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_slot_kakuritsu.py
   見る人に子どもが多いので、お金・メダル・課金・「勝ってふやす」表現は入れない。くりかえしたくなる演出（おしい時の引きのばしなど）も入れない。
   PICS = リールの絵（Canvas で描く）／ VIEW = three.js の機械（計算の答えを写すだけ）／ GAME = 確率・リールの動き・目押し・リール作り／ LAB = 4つの実験。
   PC = 定数（リールの速さ・ばね・目押しの速さ・点数は、このページで決めた設定）。
   sims/gacha（天井と金額）・gacha-cost（総額）・kakuritsu-keisan（計算機）・random-box-secret（箱を開ける）とは別のページ。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "slot-kakuritsu"
NAME = "からくりスロット 確率シミュレーター"
CAT = "あそぶ・実験"
REQ = "スロット作って"   # 読者のリクエスト（原文のまま）
TITLE = "スロットの確率シミュレーター｜100回に1回の当たり、100回まわせば当たる？歯車が見える機械で100万回ためす｜シミュラボ"
DESC = ("100回に1回の当たりを100回まわしても、当たるのは約63%。木と金属の「からくりスロット」を自分で回して、100万回まで一気にためせる無料シミュレーター。"
        "リールの絵とならびを自分で作ると、そろう確率が変わります。ねらって止める目押しゲーム、はずれが続いたあとの当たりやすさを数える実験つき。お金やメダルは使いません。")
OG_T = "からくりスロット\n確率シミュレーター"
OG_D = "100回に1回の当たりを100回まわしたら、当たる？ 歯車が見える機械を自分で作って、100万回ためそう。"
H1 = "からくりスロット<br>確率シミュレーター"
LEAD = ("100回に1回の当たりを100回まわしても、当たる人は約63%。3人に1人は、1回も当たりません。"
        "なぜそうなるのか、レバーを引いて、100万回まで回してたしかめよう。")

# ---------- 定数（JS にそのまま渡す。どれも、このページで決めた設定） ----------
PC = {
    'V0': 21, 'F0': 1.4, 'F1': .34, 'T1': .75, 'T2': .2,      # リール：はじめの速さ（まい/秒）・へり方・爪が落ちるまでの秒
    'CF': 5.4, 'CZ': .17,                                    # 止まるときのばね：1秒のゆれ数・おさまりやすさ
    'BACK': .3,                                              # 目押し：通りすぎが 0.3まいまでなら、爪が引きもどす
    'UP': .95, 'NEED': 3, 'MISS': 3, 'DEMO': 3.2,
    'LV': {
        'e': {'n': 'やさしい', 'ms': 400, 'tn': 2, 'mul': [1, 1, 1]},
        'n': {'n': 'ふつう', 'ms': 275, 'tn': 1, 'mul': [1, 1, 1]},
        'h': {'n': 'むずかしい', 'ms': 120, 'tn': 1, 'mul': [1, 1.06, .95]},
    },
    'OWN': [0, 2, 5, 10, 20, 50, 100, 200, 500, 1000],
    'CN': 2000,
}
LV = PC['LV']
P100 = 1 - .99 ** 100
NOTE = (f"このシミュレーターは、「{REQ}」というリクエストにこたえて作りました。確率のしくみを知るための、オリジナルの機械です。お金・メダル・景品は出てきません。"
        "本物の遊技機とは、絵も、動きも、当たりの決まり方もちがいます。")


def need(p, q): return math.ceil(math.log(1 - q) / math.log(1 - p))


def tbl(head, rows):
    return ('<div class="tbl-scroll"><table><thead><tr>' + "".join(f"<th>{x}</th>" for x in head) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>" for r in rows) + "</tbody></table></div>")


T_ANY = tbl(["当たる確率", "その回数だけ回すと", "50%をこえる回数", "90%をこえる回数", "99%をこえる回数"],
            [[f"{n}回に1回", f"{n}回で {(1 - (1 - 1 / n) ** n) * 100:.1f}%", f"{need(1 / n, .5):,}回", f"{need(1 / n, .9):,}回", f"{need(1 / n, .99):,}回"] for n in (10, 50, 100, 500, 1000)])
T_ST = tbl(["リール1", "リール2", "リール3", "いちごがそろう確率", "平均すると"],
           [[f"{a}まい", f"{b}まい", f"{c}まい", f"{a * b * c}/1728（{a * b * c / 17.28:.2f}%）", f"{1728 / (a * b * c):.1f}回に1回"] for a, b, c in ((3, 3, 3), (6, 6, 1), (5, 5, 5), (9, 9, 1), (1, 1, 1))])
T_LV = tbl(["むずかしさ", "はじめの速さ", "リール1周", "止められる時間のはば"],
           [[v['n'], f"1秒に{1000 / v['ms']:.1f}まい", f"{v['ms'] * 12 / 1000:.1f}秒", f"{v['ms'] / 1000:.2f}秒"] for v in LV.values()])

FAQ = [
    ("100回に1回の当たりは、100回まわせば必ず当たりますか？", f"必ずではありません。1回以上当たる確率は約{P100 * 100:.0f}%です。100回ぜんぶはずれる確率が、0.99を100回かけた約{(1 - P100) * 100:.0f}%あるからです。90%をこえるには{need(.01, .9)}回、99%をこえるには{need(.01, .99)}回いります。"),
    ("はずれが続いたら、次は当たりやすくなりますか？", "1回ごとにべつべつに決まるくじなら、変わりません。このページの実験②では、はずれが10回以上続いたすぐ次の1回だけを集めて数えます。何度ためしても、ぜんぶの回とほとんど同じ割合になります。"),
    ("「おしい！」が続くのは、当たりが近いしるしですか？", "ちがいます。2つそろって1つだけちがうのも、はずれの1つです。リールの絵のならべ方しだいで、当たりをふやさずに「おしい！」だけをふやすこともできます。「リールをつくる」の「おしいが多い」でためせます。"),
    ("目押しモードがうまくなると、本物でも役に立ちますか？", "役に立つものではありません。このモードは、押したときのリールの位置だけで結果が決まる、反応とリズムのゲームです。本物の遊技機とは、しくみも速さもちがいます。"),
    ("自分で当たる確率を決めたとき、絵はどうやって止まるのですか？", "先に、決めた確率のくじを引きます。当たりなら、そろう止まり方の中から1つ、はずれなら、そろわない止まり方の中から1つを選んで、リールをそこで止めています。"),
    ("お金やメダルは使いますか？", "使いません。買うものも、もらえるものもありません。実験③の「点」は、割合の計算を見せるための数字です。"),
    ("このページの機械は、本物の歯車のしくみですか？", "形はこのページのために考えたものです。歯車の歯の数（36・12・30・10）と回る速さの比は、本当の歯車と同じ計算です。どこで止まるかは、コンピューターの乱数で決めてから、その場所に来たときに爪を落としています。"),
]
REL = [("kakuritsu-keisan", "🎲", "確率計算機（1回以上当たる確率）"), ("random-box-secret", "📦", "ランダムボックスのシークレット確率"), ("gacha", "🎴", "ガチャ天井シミュレーター"),
       ("gacha-cost", "💸", "ソシャゲ課金 生涯コスト計算"), ("galton", "🔻", "ガルトンボード"), ("saikoro-2ko-3d", "🎯", "2つのさいころの確率 3D"), ("hansha-shinkei", "⚡", "反射神経テスト"), ("gears", "⚙️", "歯車シミュレーター")]
QUIZ = [("問1　10回に1回当たるくじを10回引きます。1回以上当たる確率は、約何%？", f"<b>約{(1 - .9 ** 10) * 100:.0f}%</b>。0.9を10回かけると約{.9 ** 10 * 100:.0f}%。これが「ぜんぶはずれ」なので、100%から引きます。"),
        ("問2　はずれが10回続きました。次の1回で当たる確率は？", "<b>10回に1回のまま</b>。くじは前の結果をおぼえていません。"),
        ("問3　12まいのリール3本に、ねこが3まいずつ。ねこが3つそろう確率は？", f"<b>27/1728 ＝ 64回に1回</b>。3/12 を3回かけます。"),
        ("問4　もどる割合が90%で、1回に10点使うと、1回ごとに平均で何点へる？", "<b>1点</b>。10点使って、平均9点がもどるからです。")]

ARTICLE = f"""
<h2>答え：100回に1回の当たりは、100回まわしても約{P100 * 100:.0f}%</h2>
<p>「100回に1回」は、「100回のうちに必ず1回」という意味ではありません。<b>ずっと長くくり返したときの、平均の割合</b>です。</p>
<p>計算は「ぜんぶはずれる確率」から考えると、かんたんです。</p>
<ol>
<li>1回はずれる確率は、99%（0.99）。</li>
<li>100回ぜんぶはずれる確率は、0.99 を100回かけて、約{(1 - P100) * 100:.1f}%。</li>
<li>のこりの約{P100 * 100:.1f}%が、「1回以上当たる」確率です。</li>
</ol>
{T_ANY}
<p>どの確率でも、「その回数だけ」回したときは、だいたい63〜65%です。当たる人の中には2回、3回と当たる人がいるので、そのぶん、1回も当たらない人が出ます。</p>

<h2>あそび方</h2>
<ul>
<li><b>まわす</b>：レバーを引くと、ばねがのびて、下まで来たところでリールが走りだします。「1,000回」「100万回」で、一気にためせます。</li>
<li><b>ねらって止める</b>：ねらいの絵がまん中に来るときに、ストップをおします。{PC['MISS']}回しっぱいするまでに{PC['NEED']}回そろえるとクリア。</li>
<li><b>リールをつくる</b>：絵をえらんで、12まいのますに置きます。自分でかいた絵も使えます。</li>
</ul>
<p>画面を横になぞると、機械を横から見られます。パソコンでは、スペースキーがレバーとストップです。</p>

<h2>そろう確率は、リールの絵の数で決まる</h2>
<p>1本のリールには、絵が12まい。3本あるので、止まり方は 12×12×12 ＝ <b>1728とおり</b>です。どれも同じ確率で起こるとき、「同じ絵が3つ」になる止まり方を数えれば、確率がわかります。</p>
<p>いちごが、リール1に3まい、リール2に3まい、リール3に3まいなら、3×3×3＝27とおり。27/1728 で、64回に1回です。</p>
{T_ST}
<p>おもしろいのは、2行目と4行目です。左の2本にたくさんあって、右の1本に1まいだけだと、<b>「2つまでそろったのに！」が何度も出るわりに、3つそろうことは少ない</b>。「リールをつくる」の「おしいが多い」でたしかめてください。</p>

<h2>回すほど、割合は計算の値に近づく（大数の法則）</h2>
<p>10回くらいでは、1回も当たらなかったり、続けて当たったりします。1,000回、100万回とふやすと、当たった割合は計算の値に近づいていきます。これを<b>大数（たいすう）の法則</b>といいます。</p>
<p>グラフの緑のはばは、「100回やれば95回くらいは、この中に入る」というめやすです（2×√(p(1−p)÷回数)）。回数が100倍になると、はばは10分の1になります。</p>
<p>気をつけたいのは、<b>割合が近づくのであって、はずれた分を取りもどすのではない</b>こと。はじめの運の悪さは、あとの当たりで打ち消されるのではなく、たくさんの回の中でうすまって見えなくなるだけです。</p>
<p>中学校の数学では、1年生で「多数の観察や多数回の試行によって得られる確率」を、2年生で「場合の数を基にして得られる確率」を学びます。このページでは、グラフの赤い線が1年生、1728とおりの計算が2年生の内容です。</p>

<h2>「そろそろ当たるはず」は、なぜまちがい？（実験②）</h2>
<p>はずれが10回続くと、「次こそは」と感じます。でも、リールには前の結果をおぼえておく部品がありません。1回ごとに、同じ12まいの中から、また1から決まります。</p>
<p>実験②は、20万回のくじの中から、<b>はずれが10回以上続いた、すぐ次の1回だけ</b>をひろって数えます。10回に1回のくじなら、はずれが10回続くことは {.9 ** 10 * 100:.0f}% の確率で起きる、めずらしくないことです。</p>

<h2>もどる割合が100%より低いと、続けるほどへる（実験③）</h2>
<p>1回に10点を使い、平均で9点がもどる遊びを考えます。もどる割合は90%。1回だけなら、大きく当たって点がふえることもあります。でも、1回ごとに平均1点ずつへっていくので、2,000回なら平均2,000点ぶんの、下向きの力がかかります。</p>
<p>ばらつきは回数の「ルート」でしか大きくならないのに、へる分は回数に比例します。だから、<b>短い間はふえる人がいても、長く続けるほど、ふえたままの人は少なくなります</b>。実験③の100本の線で見てください。使う点や割合は、しくみを見せるための設定で、実在の台の数字ではありません。</p>

<h2>「おしい！」と感じると、もう1回やりたくなる</h2>
<p>イギリスの研究（2009年）では、40人の大学生に、かんたんなスロットの課題をしてもらいました。あと1つで外れた「ニアミス」は、ふつうのはずれより<b>いやな気持ちになるのに、「続けたい」気持ちは強くなる</b>、という結果でした。ただし、これは自分で絵をえらんだときに見られたもので、コンピューターがえらんだときは、ちがいました。</p>
<p>「おしい」は、次の当たりやすさを変えません。それでも、心は動きます。だからこのページでは、おしいときに音や光でもり上げたり、止まるのを引きのばしたりする演出を、入れていません。</p>

<h2>ねらって止めるのは、反応ではなくリズム</h2>
<p>「ねらって止める」は、運ではなく腕の遊びです。押したときの位置だけで、結果が決まります。</p>
{T_LV}
<p>実験④で、見てからおすまでの時間をはかってみてください。たとえば0.3秒かかるなら、「ふつう」の速さでは、その間に絵が{300 / LV['n']['ms']:.1f}まい進みます。見てからでは間に合わないので、<b>同じ調子で回ってくるのをおぼえて、先におす</b>のがコツです。</p>
<p>でたらめにおしたとき、ねらいの絵が1まいのリール3本で全部止まる確率は、1/12 を3回かけた1/1728。何度もそろえられたら、それは運ではなく、うでです。</p>

<h2>中の歯車を見てみよう</h2>
<p>「よこ」ボタンで、左のガラスの中が見えます。リールの軸の大きな歯車（36枚）が、小さな歯車（12枚）を回すので、小さいほうは3倍の速さ。同じ軸の30枚が10枚を回して、さらに3倍。いちばんうしろの羽根は、<b>リールの9倍</b>の速さで回ります。</p>
<p>止まるときは、鉄の爪が、12この「みぞ」の1つに落ちます。勢いがのこっているので、リールは少し行きすぎて、ばねのようにゆれてから止まります。</p>

<h2>ルールと、こまったときの相談先</h2>
<p>警察庁の通達には、ぱちんこ屋などの風俗営業の店は、<b>18歳未満の人が立ち入ってはならないことを、店の入口に表示しなければならない</b>、と書かれています（風営適正化法 第18条）。このページは、そういう店に行くことや、かけごとをすすめるものではありません。</p>
<p class="note">自分や家族が「やめたいのに、やめられない」と感じたら、ひとりでかかえこまず、<b>お住まいの地域の「精神保健福祉センター」や「保健所」</b>に相談できます。精神保健福祉センターは、都道府県と政令指定都市にあります（「こころの健康センター」という名前のところもあります）。さがし方は、<a href="https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/0000070789.html" target="_blank" rel="noopener">厚生労働省「依存症対策」のページ</a>にあります。子どもの人は、まず、家の人や学校の先生に話してみてください。</p>

<h2>たしかめクイズ</h2>
<div class="sk-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで、かんたんにしていること</h2>
<ul>
<li>どこで止まるかは、乱数で先に決めています。そのあと、その絵が来たときに爪を落とします。本物の機械なら、部品のくせで、止まりやすい場所ができることもあります。</li>
<li>「1,000回」「100万回」は、機械の動きを1回ずつ計算せず、同じくじだけをくり返しています。さいごの1回だけ、機械が見せます。</li>
<li>そろう、とみなすのは、まん中の横1列だけです。</li>
<li>目押しでは、絵が通りすぎても{PC['BACK']}まい分までなら、爪が引きもどします。画面やタッチのおくれ（数十ミリ秒）は、直していません。</li>
<li>リールの速さ、ばねの強さ、目押しの速さ、実験の点数や人数は、このページで決めた設定（めやす）です。</li>
</ul>

<h2>まとめ</h2>
<p>「100回に1回」を100回まわしても、3人に1人くらいは当たりません。はずれが続いても、次の確率は同じ。割合が計算どおりに見えてくるのは、何千回、何万回とくり返したときです。運のように見えるものも、数えてみると、ちゃんとしくみが見えてきます。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "Clark L, Lawrence AJ, Astley-Jones F, Gray N（2009）Gambling Near-Misses Enhance Motivation to Gamble and Recruit Win-Related Brain Circuitry. Neuron 61(3), 481–490 " + a("https://pmc.ncbi.nlm.nih.gov/articles/PMC2658737/") + " （実験1は大学生40人。ニアミスは、完全なはずれよりいやな気持ちだが、続けたい気持ちは強くなった。自分で絵をえらんだときに見られた）",
    "文部科学省「中学校学習指導要領（平成29年告示）解説 数学編」 " + a("https://www.mext.go.jp/component/a_menu/education/micro_detail/__icsFiles/afieldfile/2019/03/18/1387018_004.pdf") + " （第1学年＝多数の観察や多数回の試行によって得られる確率、第2学年＝場合の数を基にして得られる確率）",
    "警察庁「風俗営業等の規制及び業務の適正化等に関する法律等の解釈運用基準について（通達）」令和4年3月1日 " + a("https://www.npa.go.jp/laws/notification/seian/hoan/hoan20220301-1.pdf") + " （18歳未満の者が立ち入ってはならない旨を、営業所の入口に表示する義務）",
    "厚生労働省「依存症対策」 " + a("https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/0000070789.html") + " （保健所・精神保健福祉センターなどの相談先）",
    "確率は、(1−p) を回数だけかける式と、1728とおりをぜんぶ数える計算で出しています。リールの動きは、まさつとばねの式です。資料は2026年12月22日に確認しました。",
]

STAGE = r"""
<style>
.panel h2.sk-h{margin:28px 0 8px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.sk-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#f6ecd9;border:1.5px solid #cfa566;border-radius:12px;padding:9px 13px;margin:12px 0 0;font-size:13.5px;line-height:1.6}
.sk-req b{color:#8a4a1c;font-size:12.5px;white-space:nowrap}.sk-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px;overflow-wrap:anywhere}
.sk-note{font-size:13px;line-height:1.75;color:var(--ink-2);margin:10px 0 0}
#sk button{font:inherit;-webkit-tap-highlight-color:transparent;touch-action:manipulation;cursor:pointer;color:var(--ink)}
.sk-tabs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;margin:0 0 8px}
.sk-tabs button,.sk-seg button,.sk-row button,.sk-lab button{border:1.5px solid #d8ccb6;background:#fffdf8;border-radius:9px;padding:8px 4px;font-size:13px!important;font-weight:800;min-height:44px;line-height:1.3}
#sk .sk-tabs button.on,#sk .sk-lab button.on{background:#5d3a22;border-color:#5d3a22;color:#fff}
#sk .sk-seg button.on{background:#f6ecd9;border-color:#b8392b;color:#96281c}
.sk-stage{position:relative;overflow:hidden;border-radius:12px;background:#cfc0a4;-webkit-user-select:none;user-select:none}
#skCv{display:block;width:100%;height:392px;touch-action:pan-y;cursor:pointer}
.sk-ov{position:absolute;right:8px;top:8px;display:flex;gap:6px}

.sk-ov.l{right:auto;left:8px}
#sk .sk-ov button{border:0;height:42px;min-width:42px;padding:0 11px;border-radius:21px;background:rgba(58,34,18,.78);color:#fff;font-size:13px;font-weight:800}
#sk .sk-ov button[aria-pressed=true]{background:#b8392b}
.sk-msg{position:absolute;left:8px;right:8px;bottom:8px;margin:auto;width:fit-content;max-width:calc(100% - 16px);background:#fffaf0;color:#3b2a1e;border-radius:10px;padding:7px 14px 8px;text-align:center;opacity:0;transform:translateY(10px);transition:.2s;pointer-events:none;box-shadow:0 4px 14px rgba(60,30,10,.3);line-height:1.45;font-size:12.5px;font-weight:700}
.sk-msg.on{opacity:1;transform:none}.sk-msg b{font-size:17px}.sk-msg span{display:block}.sk-msg.ok{background:#fff0c2}.sk-msg.ok b{color:#96281c}
.sk-hud{position:absolute;left:8px;top:8px;display:flex;gap:9px;align-items:center;background:rgba(255,250,240,.94);border-radius:11px;padding:4px 12px 4px 5px;pointer-events:none;box-shadow:0 3px 10px rgba(60,30,10,.25)}
.sk-hud canvas{width:54px;height:54px;display:block}.sk-hud small{display:block;font-size:11px;font-weight:700;color:#6b6257;line-height:1.3}.sk-hud b{font-size:15px;line-height:1.3}
.sk-st{display:flex;justify-content:space-between;align-items:center;gap:8px;margin:9px 2px 0;font-size:13px;font-weight:700}.sk-st b{font-size:19px;font-variant-numeric:tabular-nums}
#skNg i{display:inline-block;width:13px;height:13px;border-radius:50%;border:2px solid #a89a86;margin-left:4px;vertical-align:-1px}#skNg i.x{background:#b8392b;border-color:#b8392b}
.sk-act{display:grid;grid-template-columns:1.5fr 1fr 1fr;gap:8px;margin-top:10px}
#sk .sk-act button,#sk #skGo{border:0;border-radius:12px;min-height:66px;color:#fff;font-weight:800;padding:5px 3px;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
.sk-act b,#skGo b{display:block;font-size:18px;line-height:1.3;pointer-events:none}.sk-act small,#skGo small{display:block;font-size:11px;pointer-events:none}
#sk #skLever,#sk #skGo{background:linear-gradient(#cf4a38,#ab3022);box-shadow:0 5px 0 #741c12;touch-action:none}#sk #skLever:active,#sk #skGo:active{transform:translateY(4px);box-shadow:0 1px 0 #741c12}
#sk #skK,#sk #skM{background:linear-gradient(#3a7d70,#295f55);box-shadow:0 5px 0 #183f38}#sk #skK:active,#sk #skM:active{transform:translateY(4px);box-shadow:0 1px 0 #183f38}
.sk-stop{display:grid;grid-template-columns:repeat(3,1fr);gap:9px;margin-top:10px}
#sk .sk-stop button{border:0;border-radius:14px;min-height:78px;background:linear-gradient(#fdf4e1,#e8d3a8);box-shadow:0 5px 0 #a97f42;font-weight:800;touch-action:none;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
.sk-stop b{display:block;font-size:20px;line-height:1.3;pointer-events:none}.sk-stop small{font-size:12px;pointer-events:none}
#sk .sk-stop button:disabled{transform:translateY(4px);box-shadow:0 1px 0 #a97f42;color:#8b7d68}#sk .sk-stop button.ok{background:#2f6d62;color:#fff}#sk .sk-stop button.ng{background:#e9d2c6;color:#8a2c1c}
#sk #skGo{width:100%;margin-top:10px;min-height:60px}
.sk-num{display:grid;grid-template-columns:repeat(4,auto);justify-content:space-between;gap:4px 10px;margin:14px 0 0}.sk-num div{line-height:1.3}.sk-num small{display:block;font-size:11px;font-weight:700;color:#6b6257}.sk-num b{font-size:17px;font-variant-numeric:tabular-nums}
#skG{display:block;width:100%;height:210px;margin-top:6px}.sk-cap{font-size:12px;line-height:1.7;color:#6b6257;margin:2px 0 0}.sk-cap i{display:inline-block;width:18px;height:0;border-top:3px solid #b8392b;vertical-align:middle;margin-right:4px}.sk-cap i.p{border-top:2px dashed #2f6d62;margin-left:10px}.sk-cap i.o{border-top:2px solid #b3a68f;margin-left:10px}
.sk-seg{display:flex;gap:6px;margin-top:10px;flex-wrap:wrap}.sk-seg button{flex:1;min-width:0}
.sk-row{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}.sk-row button{flex:1 1 auto;padding:8px 11px}
.sk-sl{margin-top:16px}.sk-sl label{display:flex;justify-content:space-between;font-size:13px;font-weight:800}.sk-sl input{width:100%;height:40px;accent-color:#b8392b;touch-action:pan-y;margin:0}
#skBs{margin-top:8px}
#skE{display:block;width:100%;height:130px}
.sk-p{font-size:13.5px;line-height:1.8;margin:8px 0 0}
#skPal{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:6px}#sk #skPal button{border:2px solid #e2d8c4;background:#fbf5e8;border-radius:10px;padding:3px 1px 4px;min-width:0}#sk #skPal button.on{border-color:#b8392b;background:#fff}#skPal canvas{width:46px;height:46px;display:block;margin:auto}#skPal small{display:block;font-size:10.5px;font-weight:700;line-height:1.25;white-space:nowrap;overflow:hidden}
#skCells{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:5px;margin-top:8px}#sk #skCells button{position:relative;border:1px solid #d8ccb6;background:#f7eeda;border-radius:7px;padding:4px 0;min-width:0}#skCells canvas{width:44px;height:44px;display:block;margin:auto;max-width:100%}#skCells i{position:absolute;left:4px;top:2px;font-size:10px;font-style:normal;font-weight:700;color:#8a7c66}
#skOd{margin-top:14px;border-top:2px solid #5d3a22;padding-top:10px;font-size:13px;line-height:1.75}.sk-big{font-size:14px;font-weight:800}.sk-big b{font-size:23px;color:#96281c;margin:0 6px}.sk-big span{display:block;font-weight:700;color:#4c443a}#skOd ul{margin:6px 0;padding-left:18px}#skOd p{margin:0}
#skPad{margin-top:10px;background:#fbf5e8;border:1.5px solid #cfa566;border-radius:12px;padding:12px}#skPad p{margin:0 0 8px;font-weight:800;font-size:14px}#skDraw{display:block;width:min(100%,250px);aspect-ratio:1;margin:auto;touch-action:none;background:#fff9ec;border:1px dashed #b79a68;border-radius:8px;cursor:crosshair}
#sk #skDone{background:#2f6d62;border-color:#2f6d62;color:#fff}
#skCols{display:grid;grid-template-columns:repeat(10,1fr);gap:4px;margin:10px 0 0}#sk #skCols button{height:36px;min-width:0;padding:0;border-radius:7px;border:1px solid rgba(60,40,20,.35)}#sk #skCols button.on{outline:3px solid #3b2a1e;outline-offset:1px}
.sk-lab{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px;margin-bottom:10px}
.sk-q{font-size:15px;font-weight:800;line-height:1.6;margin:0 0 8px}
#laC{display:block;width:100%;height:270px}#lbC{display:block;width:100%;height:330px}#lcC{display:block;width:100%;height:270px}.sk-out{font-size:13.5px;line-height:1.85}.sk-out p{margin:8px 0 0}.sk-ans{background:#f6ecd9;border-left:5px solid #b8392b;padding:8px 12px;border-radius:0 8px 8px 0}.sk-out ul{margin:8px 0 0;padding-left:20px}
.sk-tri{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:4px}.sk-tri small{display:block;font-size:11px;font-weight:700;color:#6b6257;line-height:1.4}.sk-tri b{font-size:18px;font-variant-numeric:tabular-nums}
#sk .sk-re{display:flex;flex-direction:column;align-items:center;justify-content:center;width:100%;min-height:190px;border:0;border-radius:12px;background:#5d3a22;color:#fff;font-weight:800;font-size:14px;touch-action:manipulation;-webkit-user-select:none;user-select:none;padding:10px}#sk .sk-re canvas{width:96px;height:96px}#sk .sk-re.w{background:#3c5f7e}#sk .sk-re.g{background:#fff0c2;color:#3b2a1e}
.article .seo-refs li{overflow-wrap:anywhere}.article .tbl-scroll table{min-width:500px}.article .note{line-height:1.85}
.sk-quiz details{border:1px solid var(--line);border-radius:10px;padding:10px 14px;margin:8px 0;background:#fff}.sk-quiz summary{cursor:pointer;font-weight:700}.sk-quiz p{margin:8px 0 2px}
#sk [hidden]{display:none!important}
@media (min-width:700px){#skCv{height:540px}#skG{height:260px}.sk-lab{grid-template-columns:repeat(4,minmax(0,1fr))}#skPal{grid-template-columns:repeat(10,minmax(0,1fr))}#skCells{grid-template-columns:repeat(12,minmax(0,1fr))}#laC{height:330px}#lcC{height:330px}.sk-num{justify-content:start;gap:4px 44px}.sk-num b{font-size:21px}.sk-act b{font-size:21px}#skCols{max-width:420px;margin:10px auto 0}}
@media (max-width:350px){.sk-act b{font-size:15.5px}.sk-num b{font-size:15px}}
@media (prefers-reduced-motion:reduce){.sk-msg{transition:none}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel"><div id="sk">
    <div class="sk-tabs" role="group" aria-label="あそび方をえらぶ"><button type="button" data-m="spin">まわす</button><button type="button" data-m="aim">ねらって<br>止める</button><button type="button" data-m="make">リールを<br>つくる</button></div>
    <div class="sk-stage">
      <canvas id="skCv" role="img" aria-label="木と真ちゅうの、からくりスロット。右のレバーを引くと3本のリールが回り、左のガラスから中の歯車が見えます"></canvas>
      <div class="sk-hud" id="skHud" hidden><canvas id="skTg"></canvas><div><small>ねらいの絵</small><b id="skTn"></b></div></div>
      <div class="sk-ov l" id="skOvL"><button type="button" id="skSide" aria-pressed="false">よこ</button><button type="button" id="skPic" aria-label="写真をとって保存">写真</button></div><div class="sk-ov"><button type="button" id="skSnd" aria-label="音を出す" aria-pressed="false">🔇</button></div>
      <div class="sk-msg" id="skMsg" role="status"></div>
    </div>
    <p class="sk-p" id="skNo" hidden>この端末では立体の絵を出せませんでした。確率の計算とグラフ、下の実験は使えます。</p>

    <div id="sk-spin">
      <div class="sk-act"><button type="button" id="skLever"><b>レバーを引く</b><small>1回まわす</small></button><button type="button" id="skK"><b>1,000回</b><small>一気に回す</small></button><button type="button" id="skM"><b>100万回</b><small>一気に回す</small></button></div>
      <div class="sk-num"><div><small>まわした</small><b id="skN">0</b></div><div><small>そろった</small><b id="skH">0</b></div><div><small>そろった割合</small><b id="skR">―</b></div><div><small>計算の値</small><b id="skP"></b></div></div>
      <canvas id="skG" role="img" aria-label="回した回数と、そろった割合のグラフ。回すほど、計算の値の点線に近づく"></canvas>
      <p class="sk-cap"><i></i>そろった割合<i class="p"></i>計算の値<i class="o"></i>前の記録　緑のはば＝ばらつきのめやす</p>
      <p class="sk-cap" id="skTwo"></p>
      <div class="sk-sl"><label for="skOwn"><span>そろう確率を 自分で決める</span><span id="skOwnT"></span></label><input type="range" id="skOwn" min="0" max="9" value="0"><p class="sk-cap"><span id="skOwnN"></span> いまの確率：<b id="skPf"></b></p></div>
      <div class="sk-row"><button type="button" id="skRe">はじめから数えなおす</button></div>
    </div>

    <div id="sk-aim" hidden>
      <div class="sk-st"><span>そろえた <b id="skOk">0</b>回</span><span>しっぱい <span id="skNg"></span></span><span>1秒に <b id="skSp"></b>まい</span></div>
      <div class="sk-stop"><button type="button" data-s="0"><b>左</b><small>ストップ</small></button><button type="button" data-s="1"><b>中</b><small>ストップ</small></button><button type="button" data-s="2"><b>右</b><small>ストップ</small></button></div>
      <button type="button" id="skGo"><b>スタート</b><small>ねらいの絵が まん中に来たら ストップ</small></button>
      <div class="sk-seg" role="group" aria-label="むずかしさ"><button type="button" data-lv="e">やさしい</button><button type="button" data-lv="n">ふつう</button><button type="button" data-lv="h">むずかしい</button></div>
      <p class="sk-cap" id="skBs"></p>
      <h2 class="sk-h">あなたの「ずれ」</h2>
      <canvas id="skE" role="img" aria-label="ストップをおしたタイミングのずれを、点で表したグラフ"></canvas>
      <p class="sk-p" id="skEo"></p>
      <p class="sk-note">運ではなく、おした位置だけで決まる遊びです。本物の台とは、しくみも速さもちがいます。</p>
    </div>

    <div id="sk-make" hidden>
      <h2 class="sk-h">① 絵をえらぶ</h2><div id="skPal"></div>
      <div id="skPad" hidden><p id="skPadT"></p><canvas id="skDraw" width="192" height="192" role="img" aria-label="絵をかくところ"></canvas><div id="skCols"></div><div class="sk-row"><button type="button" id="skThin">ふとさ：中</button><button type="button" id="skUndo">もどす</button><button type="button" id="skWipe">ぜんぶけす</button><button type="button" id="skDone">できた！</button></div></div>
      <h2 class="sk-h">② ますをおして、置く</h2>
      <div class="sk-seg" role="group" aria-label="リールをえらぶ" style="margin-top:0"><button type="button" data-r="0">左のリール</button><button type="button" data-r="1">中</button><button type="button" data-r="2">右</button></div>
      <div id="skCells"></div>
      <div class="sk-row"><button type="button" id="skCopy">3本とも これにする</button><button type="button" id="skMix">ならびをまぜる</button></div>
      <div id="skOd"></div>
      <h2 class="sk-h">見本からえらぶ</h2>
      <div class="sk-row" style="margin-top:0"><button type="button" data-p="k4">絵が4しゅるい</button><button type="button" data-p="k6">6しゅるい</button><button type="button" data-p="k8">8しゅるい</button><button type="button" data-p="oshii">「おしい」が多い</button></div>
      <button type="button" class="btn btn-primary" id="skTry" style="margin-top:14px;color:#fff;width:100%">このリールで まわす</button>
    </div>

    <h2 class="sk-h">実験：当たると思う？ 先に予想しよう</h2>
    <div id="skLab">
      <div class="sk-lab" role="group" aria-label="実験をえらぶ"><button type="button" data-lab="0">① 100回に1回を<br>100回まわす</button><button type="button" data-lab="1">② はずれが続いた<br>あとは？</button><button type="button" data-lab="2">③ 長く続けると<br>どうなる？</button><button type="button" data-lab="3">④ 見てからで<br>間に合う？</button></div>
      <div id="lab0"><p class="sk-q">100回に1回の当たりを、100回まわします。1回以上当たる人は、何%くらい？</p>
        <div class="sk-seg" style="margin:0 0 10px"><button type="button" data-ga="100">100%</button><button type="button" data-ga="90">90%</button><button type="button" data-ga="63">63%</button><button type="button" data-ga="50">50%</button></div>
        <canvas id="laC" role="img" aria-label="1,000人の小さな人の絵。当たった人から色が変わる"></canvas><div class="sk-out" id="laO" aria-live="polite"></div>
        <div id="laMore" hidden><p class="sk-p">ひとりが回す回数を変えると？</p><div class="sk-seg" style="margin-top:6px"><button type="button" data-an="50">50回</button><button type="button" data-an="100" class="on">100回</button><button type="button" data-an="230">230回</button><button type="button" data-an="459">459回</button></div><div class="sk-row"><button type="button" id="laRe">もう一度 ためす</button></div></div></div>
      <div id="lab1" hidden><p class="sk-q">10回に1回当たるくじ。はずれが10回以上続いた、すぐ次の1回は？</p>
        <div class="sk-seg" style="margin:0 0 10px"><button type="button" data-gb="up">当たり<br>やすい</button><button type="button" data-gb="same">変わら<br>ない</button><button type="button" data-gb="dn">当たり<br>にくい</button></div>
        <canvas id="lbC" role="img" aria-label="くじの結果の列と、ぜんぶの回・はずれが続いた次の回の当たりの割合"></canvas><p class="sk-cap">上の列：高い板＝当たり、低い板＝はずれ。緑のわくは、はずれが続いたすぐ次の1回。</p><div class="sk-out" id="lbO" aria-live="polite"></div>
        <div id="lbMore" hidden><p class="sk-p">はずれが何回続いたあとを数える？</p><div class="sk-seg" style="margin-top:6px"><button type="button" data-bd="3">3回</button><button type="button" data-bd="10" class="on">10回</button><button type="button" data-bd="20">20回</button></div><div class="sk-row"><button type="button" id="lbRe">もう一度 数える</button></div></div></div>
      <div id="lab2" hidden><p class="sk-q">100人が1,000点から始めて、1回に10点ずつ使います。長く続けると、点はどうなる？</p>
        <canvas id="lcC" role="img" aria-label="100人の点数の折れ線と、平均の太い線"></canvas>
        <div class="sk-tri"><div><small>はじめより多い人</small><b id="lcU"></b></div><div><small>0点になった人</small><b id="lcZ"></b></div><div><small>平均</small><b id="lcA"></b></div></div>
        <div class="sk-sl"><label for="lcR"><span>もどってくる割合</span><span id="lcRt">90%</span></label><input type="range" id="lcR" min="70" max="100" step="5" value="90"></div><div class="sk-out" id="lcO" aria-live="polite"></div>
        <div class="sk-row"><button type="button" id="lcRe">べつの100人で ためす</button></div><p class="sk-cap">「点」はお金ではありません。10回に1回当たる設定で、実在の台の数字ではありません。</p></div>
      <div id="lab3" hidden><p class="sk-q">絵が「いちご」に変わったら、すぐおす。見てからおすまで、何秒？</p>
        <button type="button" class="sk-re" id="ldB"><canvas id="ldC" width="96" height="96"></canvas><span id="ldS">ここをおすと はじまる（5回）</span></button><div class="sk-out" id="ldO" aria-live="polite"></div></div>
    </div>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn" style="color:#fff">𝕏 で結果をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </div></section>
"""

PICS = r"""
// ---------- 絵（ぜんぶ、このページのために描いたもの）。100×100 のわくの中に描く。光は左上から ----------
const TAU = Math.PI * 2, clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t, ease = t => t * t * (3 - 2 * t);
const lin = (c, x0, y0, x1, y1, ...s) => { const g = c.createLinearGradient(x0, y0, x1, y1); s.forEach((k, i) => g.addColorStop(i / (s.length - 1), k)); return g; };
const rad = (c, x, y, r, ...s) => { const g = c.createRadialGradient(x, y, r * .05, x, y, r); s.forEach((k, i) => g.addColorStop(i / (s.length - 1), k)); return g; };
const P2 = d => new Path2D(d);
const el = (c, x, y, a, b, f, r = 0) => { c.fillStyle = f; c.beginPath(); c.ellipse(x, y, a, b, r, 0, TAU); c.fill(); };
const st = (c, d, col, w) => { c.strokeStyle = col; c.lineWidth = w; c.lineCap = c.lineJoin = 'round'; c.stroke(typeof d === 'string' ? P2(d) : d); };
const eye = (c, x, y, r) => { el(c, x, y, r, r * 1.12, '#2a1c1a'); el(c, x - r * .32, y - r * .42, r * .36, r * .36, '#fff'); };
const PIC = [
  { id: 'ichigo', n: 'いちご', c: '#d8354a', d(c) {
    const p = P2('M50 90 C28 80 12 56 17 38 C21 24 38 22 50 28 C62 22 79 24 83 38 C88 56 72 80 50 90Z'); c.fillStyle = rad(c, 38, 38, 58, '#ff7a72', '#e63c4c', '#b01f3a'); c.fill(p);
    c.save(); c.clip(p); el(c, 78, 72, 26, 34, 'rgba(120,10,40,.22)', .5); el(c, 31, 40, 7, 12, 'rgba(255,255,255,.35)', .5); c.restore();
    for (const [x, y] of [[33, 50], [46, 44], [60, 47], [73, 45], [28, 38], [40, 60], [54, 60], [67, 60], [47, 74], [59, 74]]) { el(c, x + .7, y + 1, 1.9, 2.9, 'rgba(110,10,30,.55)'); el(c, x, y, 1.6, 2.6, '#ffe08a'); }
    c.fillStyle = lin(c, 30, 10, 60, 36, '#7cc04e', '#2f7d3c'); c.fill(P2('M50 24 C44 34 34 37 22 33 C28 28 30 24 28 18 C36 18 42 18 47 21 C46 14 47 10 51 7 L56 9 C53 13 53 17 54 21 C60 17 67 17 74 19 C71 25 73 29 79 33 C68 37 57 35 50 24Z')); st(c, 'M50 24 C44 29 36 31 29 31 M52 24 C58 29 65 31 72 31', 'rgba(20,80,40,.5)', 1.4); } },
  { id: 'momo', n: 'もも', c: '#f08a90', d(c) {
    const p = P2('M50 26 C32 14 10 28 12 54 C14 76 34 88 50 91 C66 88 86 76 88 54 C90 28 68 14 50 26Z'); c.fillStyle = rad(c, 40, 72, 66, '#fff0c9', '#ffc4ae', '#f27c88'); c.fill(p);
    c.save(); c.clip(p); el(c, 30, 36, 20, 18, 'rgba(240,80,110,.34)'); el(c, 84, 60, 20, 38, 'rgba(190,50,90,.2)'); el(c, 28, 38, 6, 10, 'rgba(255,255,255,.5)', .6); c.restore();
    st(c, 'M50 27 C58 42 59 62 50 90', 'rgba(200,70,90,.55)', 2.4); st(c, 'M50 27 C49 20 50 15 53 10', '#7a4a2a', 3.4);
    c.fillStyle = lin(c, 52, 10, 86, 30, '#8ccf5a', '#3a8a45'); c.fill(P2('M52 22 C58 8 74 4 90 12 C84 26 66 32 52 22Z')); st(c, 'M54 21 C64 17 74 14 86 13', 'rgba(20,90,40,.5)', 1.4); } },
  { id: 'painappuru', n: 'パイン', c: '#e8a51e', d(c) {
    c.fillStyle = lin(c, 40, 4, 62, 38, '#79c25a', '#23703f'); for (const d of ['M50 40 C30 34 20 24 18 12 C32 16 44 26 50 40Z', 'M50 40 C70 34 80 24 82 12 C68 16 56 26 50 40Z', 'M50 40 C36 28 33 14 37 3 C46 12 51 24 50 40Z', 'M50 40 C64 28 67 14 63 3 C54 12 49 24 50 40Z']) c.fill(P2(d)); c.fillStyle = '#3f9a4d'; c.fill(P2('M50 42 C42 28 43 12 50 1 C57 12 58 28 50 42Z')); st(c, 'M50 38 L50 9', 'rgba(10,70,40,.45)', 1.4);
    const p = P2('M50 34 C70 34 78 48 77 64 C76 82 65 95 50 95 C35 95 24 82 23 64 C22 48 30 34 50 34Z'); c.fillStyle = rad(c, 40, 52, 48, '#ffe07a', '#f0ae2a', '#c0701a'); c.fill(p);
    c.save(); c.clip(p); for (let i = -5; i < 9; i++) { st(c, `M${i * 13 - 10} 98 Q${i * 13 + 22} 66 ${i * 13 + 34} 30`, 'rgba(140,70,10,.55)', 2); st(c, `M${110 - i * 13} 98 Q${78 - i * 13} 66 ${66 - i * 13} 30`, 'rgba(140,70,10,.55)', 2); } for (let y = 0; y < 5; y++) for (let x = 0; x < 5; x++) el(c, 24 + x * 13 + (y % 2) * 6.5, 42 + y * 12, 1.7, 1.7, '#fff0b0'); el(c, 78, 70, 14, 34, 'rgba(120,40,0,.25)'); c.restore(); } },
  { id: 'neko', n: 'ねこ', c: '#d98b45', d(c) {
    st(c, 'M70 84 C92 84 95 64 84 58 C78 55 76 62 81 64', '#c9742f', 8); st(c, 'M85 75 l7 3 M89 66 l6 -2', '#8c4a1c', 3);
    const b = P2('M50 44 C70 46 78 66 75 84 C74 92 66 93 50 93 C34 93 26 92 25 84 C22 66 30 46 50 44Z'); c.fillStyle = lin(c, 28, 44, 74, 94, '#f0ab62', '#c56f2c'); c.fill(b); c.save(); c.clip(b); el(c, 50, 80, 13, 22, '#fff1dc'); st(c, 'M22 66 l12 3 M22 76 l11 1 M78 66 l-12 3 M78 76 l-11 1', '#a35a22', 4); c.restore();
    el(c, 40, 91, 8, 4.5, '#fff1dc'); el(c, 60, 91, 8, 4.5, '#fff1dc');
    const h = P2('M23 12 C27 13 34 17 39 21 C46 19 54 19 61 21 C66 17 73 13 77 12 C80 20 80 28 78 36 C76 50 64 56 50 56 C36 56 24 50 22 36 C20 28 20 20 23 12Z'); c.fillStyle = lin(c, 24, 12, 74, 58, '#ffc27a', '#d17c36'); c.fill(h); c.fillStyle = '#f7a9a0'; c.fill(P2('M27 18 C30 20 33 22 35 24 C31 26 28 29 26 32 C25 27 25 22 27 18Z M73 18 C70 20 67 22 65 24 C69 26 72 29 74 32 C75 27 75 22 73 18Z'));
    c.save(); c.clip(h); st(c, 'M50 18 L50 28 M42 19 L43 27 M58 19 L57 27 M20 40 l9 1 M80 40 l-9 1', '#a35a22', 3.6); el(c, 50, 49, 13, 9, '#fff1dc'); c.restore();
    eye(c, 38, 38, 4.6); eye(c, 62, 38, 4.6); c.fillStyle = '#d9606a'; c.fill(P2('M46.500 44 h7 L50 48Z')); st(c, 'M50 48 C49 52 45 52 43.500 50 M50 48 C51 52 55 52 56.500 50', '#6a3420', 1.8); st(c, 'M29 45 L17 43 M29 48 L18 50 M71 45 L83 43 M71 48 L82 50', 'rgba(90,50,30,.55)', 1.2); } },
  { id: 'kujira', n: 'くじら', c: '#3c78b4', d(c) {
    st(c, 'M38 30 C37 20 30 14 22 16 M38 30 C39 20 46 14 54 16 M38 30 L38 15', '#7cc6e8', 4); el(c, 20, 21, 2.6, 3.4, '#7cc6e8'); el(c, 57, 21, 2.6, 3.4, '#7cc6e8');
    const p = P2('M8 58 C8 40 26 32 44 33 C62 34 70 48 78 48 C82 47 82 40 78 34 C76 30 80 27 84 30 C88 33 89 34 90 38 C93 34 97 32 98 36 C99 44 94 52 91 56 C88 78 66 86 44 86 C20 86 8 74 8 58Z'); c.fillStyle = lin(c, 20, 32, 60, 88, '#6cb0dc', '#3a78b8', '#27528c'); c.fill(p);
    c.save(); c.clip(p); c.fillStyle = '#e9f4f8'; c.fill(P2('M4 62 C20 70 44 70 66 62 C60 90 20 94 4 80Z')); for (let i = 0; i < 6; i++) st(c, `M${12 + i * 8} ${68 + (i < 3 ? i * .6 : (5 - i) * .5)} C${14 + i * 8} 76 ${16 + i * 8} 82 ${20 + i * 7} 88`, 'rgba(60,110,160,.45)', 1.8); el(c, 34, 40, 16, 4, 'rgba(255,255,255,.28)', -.1); c.restore();
    c.fillStyle = lin(c, 44, 62, 62, 84, '#3f7fbc', '#1f4a80'); c.fill(P2('M44 64 C54 64 62 70 64 80 C54 82 46 76 44 64Z')); eye(c, 24, 57, 4.2); st(c, 'M10 65 C16 69 24 70 31 67', '#1d3f6c', 2); el(c, 31, 62, 4, 2.4, 'rgba(255,150,150,.55)'); } },
  { id: 'fukurou', n: 'ふくろう', c: '#8a6a4c', d(c) {
    st(c, 'M8 88 C30 84 66 90 94 85', '#7a5032', 7); el(c, 88, 80, 7, 3.6, '#5fa04c', -.6);
    const p = P2('M24 14 C34 16 40 20 50 20 C60 20 66 16 76 14 C82 26 84 42 82 58 C80 78 66 88 50 88 C34 88 20 78 18 58 C16 42 18 26 24 14Z'); c.fillStyle = lin(c, 24, 14, 76, 88, '#b08a62', '#7a5a40'); c.fill(p);
    c.save(); c.clip(p); el(c, 50, 72, 21, 26, '#f3e2c2'); for (let r = 0; r < 4; r++) for (let i = 0; i < 4; i++) st(c, `M${33 + i * 10 + (r % 2) * 4} ${58 + r * 8} q3 4 6 0`, '#b58a58', 2); c.restore();
    c.fillStyle = lin(c, 14, 44, 32, 80, '#96704c', '#5c4230'); c.fill(P2('M19 44 C12 56 14 72 26 82 C33 70 31 52 19 44Z')); c.fillStyle = lin(c, 70, 44, 88, 80, '#80603f', '#4c3626'); c.fill(P2('M81 44 C88 56 86 72 74 82 C67 70 69 52 81 44Z'));
    el(c, 36, 38, 14.500, 14.500, '#f7ead0'); el(c, 64, 38, 14.500, 14.500, '#f7ead0'); el(c, 36, 38, 9.500, 9.500, '#f0b23a'); el(c, 64, 38, 9.500, 9.500, '#f0b23a'); eye(c, 36, 38, 6); eye(c, 64, 38, 6); c.fillStyle = '#e0853a'; c.fill(P2('M44.500 44 C48 42 52 42 55.500 44 C55 50 52 54 50 56 C48 54 45 50 44.500 44Z')); st(c, 'M40 86 v5 M44 87 v5 M56 87 v5 M60 86 v5', '#e0a040', 3); } },
  { id: 'harinezumi', n: 'はりねずみ', c: '#6f5a86', d(c) {
    el(c, 52, 87, 38, 4, 'rgba(80,50,30,.16)'); c.fillStyle = lin(c, 30, 18, 84, 88, '#8d79a6', '#4c3a62'); c.beginPath(); const n = 17; c.moveTo(34, 82); for (let i = 0; i <= n; i++) { const a = Math.PI * (1.02 + .98 * i / n) - .18, q = 35 + (i % 2) * 0; const x = 56 + Math.cos(a) * 34, y = 66 + Math.sin(a) * 38, a2 = a + .1; c.lineTo(x, y); c.lineTo(56 + Math.cos(a2) * 44, 66 + Math.sin(a2) * 50); } c.lineTo(90, 82); c.closePath(); c.fill();
    for (let r = 0; r < 3; r++) for (let i = 0; i < 8 - r; i++) { const a = Math.PI * (1.12 + .8 * i / (7 - r)), q = 30 - r * 8; st(c, `M${56 + Math.cos(a) * q} ${68 + Math.sin(a) * q * 1.1} l${Math.cos(a) * 6 + 1} ${Math.sin(a) * 7}`, r % 2 ? '#c3b2d6' : '#392a4c', 2.2); }
    const f = P2('M40 46 C50 52 52 74 46 84 C36 88 26 84 20 78 C12 77 6 74 6 70 C7 66 13 64 18 60 C22 50 30 44 40 46Z'); c.fillStyle = lin(c, 14, 46, 46, 86, '#ffe6c4', '#e9b98a'); c.fill(f); c.fillStyle = lin(c, 40, 74, 80, 90, '#f3d0a6', '#d9a878'); c.fill(P2('M38 78 C56 72 80 74 88 82 C80 90 50 90 38 84Z')); el(c, 7, 69, 4.200, 3.800, '#3a2430'); eye(c, 26, 61, 4); el(c, 32, 70, 5, 3, 'rgba(240,120,110,.5)'); el(c, 42, 50, 6.500, 7, '#e0a878'); el(c, 42, 51, 3.800, 4.400, '#f7c9a8'); st(c, 'M12 75 C17 78 21 77 24 74', '#8c5040', 1.8); el(c, 36, 87, 6, 3.4, '#cf9c70'); el(c, 74, 87, 6, 3.4, '#cf9c70'); } },
  { id: 'kitsune', n: 'きつね', c: '#e07a2c', d(c) {
    c.fillStyle = lin(c, 60, 40, 96, 90, '#f39a44', '#c8571c'); c.fill(P2('M58 88 C80 92 98 78 94 56 C92 46 84 42 80 48 C84 60 76 72 58 76Z')); c.fillStyle = '#fff3e0'; c.fill(P2('M94 58 C93 46 84 42 80 48 C83 55 82 60 80 64 C86 64 90 62 94 58Z'));
    const b = P2('M46 46 C62 50 70 70 68 90 C56 94 34 94 24 90 C22 70 30 50 46 46Z'); c.fillStyle = lin(c, 26, 46, 68, 92, '#f49a48', '#c95e20'); c.fill(b); c.fillStyle = '#fff3e0'; c.fill(P2('M46 52 C54 58 56 72 46 82 C36 72 38 58 46 52Z')); st(c, 'M36 78 L36 90 M56 78 L56 90', '#8f3d12', 2); el(c, 34, 91, 7, 3.6, '#5a2c1c'); el(c, 58, 91, 7, 3.6, '#5a2c1c');
    const h = P2('M14 8 C22 12 30 18 36 22 C42 20 50 20 56 22 C62 18 70 12 78 8 C82 20 82 30 78 38 C70 50 56 58 46 64 C36 58 22 50 14 38 C10 30 10 20 14 8Z'); c.fillStyle = lin(c, 16, 10, 74, 60, '#ffae58', '#d4682a'); c.fill(h); c.fillStyle = '#5a2c1c'; c.fill(P2('M17 13 C23 16 28 20 31 24 C26 26 21 30 18 35 C15 27 15 20 17 13Z M75 13 C69 16 64 20 61 24 C66 26 71 30 74 35 C77 27 77 20 75 13Z'));
    c.fillStyle = '#fff3e0'; c.fill(P2('M14 38 C24 40 36 42 46 54 C56 42 68 40 78 38 C70 50 56 58 46 64 C36 58 22 50 14 38Z')); eye(c, 33, 36, 4.4); eye(c, 59, 36, 4.4); el(c, 46, 59, 4.800, 3.800, '#3a1c18'); } },
];
"""

VIEW = r"""
// ---------- 立体の絵（three.js）。計算の答え（リールの位置・レバー・爪）を写すだけで、絵から結果を変えることはない ----------
const NS = 12, RR = 2, RX = [-1.24, 0, 1.24], RW = 1.16;   // 1リール12まい・半径・置き場所・はば
const G1 = 36, G2 = 12, G3 = 30, G4 = 10, GM = .058;       // 歯の数と、歯の大きさ（モジュール）
const seeded = a => () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
function makeView(cv, mobile) {
  const T = THREE, r = new T.WebGLRenderer({ canvas: cv, antialias: true, powerPreference: 'high-performance' });
  r.outputColorSpace = T.SRGBColorSpace; r.toneMapping = T.ACESFilmicToneMapping; r.toneMappingExposure = 1.08; r.shadowMap.enabled = true; r.shadowMap.type = T.PCFSoftShadowMap;
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(34, 1, 1, 60), R = seeded(7);
  const tex = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t; };
  const std = (color, o) => new T.MeshStandardMaterial(Object.assign({ color, roughness: .6, metalness: 0 }, o));
  const add = (p, g, m, x = 0, y = 0, z = 0, sh = 3) => { const o = new T.Mesh(g, m); o.position.set(x, y, z); o.castShadow = !!(sh & 1); o.receiveShadow = !!(sh & 2); p.add(o); return o; };
  const box = (w, h, d) => new T.BoxGeometry(w, h, d), cyl = (a, b, h, n = 28) => new T.CylinderGeometry(a, b, h, n);
  // 映りこみ用の部屋（まど・電球・木の色）
  { const s = new T.Scene(); s.background = new T.Color(0x3a3029); const bx = (x, y, z, w, h, d, c, k) => { const m = new T.Mesh(box(w, h, d), new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(k) })); m.position.set(x, y, z); s.add(m); };
    bx(-9, 4, 4, .3, 7, 3, 0xfff3d8, 6); bx(-9, 4, 0, .3, 7, 2.6, 0xfff3d8, 5); bx(3, 9, 5, 5, .3, 2, 0xffe0b0, 4); bx(9, 1, 3, .3, 6, 5, 0xc98a55, 1.3); bx(0, 1, 11, 7, 6, .3, 0xd8c8b0, .9); bx(2, 3, 11, .8, 7, .3, 0xffffff, 3); bx(0, -7, 0, 18, .3, 18, 0x9a6a40, .7);
    const pm = new T.PMREMGenerator(r); scene.environment = pm.fromScene(s, .03).texture; pm.dispose(); }
  scene.background = new T.Color(0xcfc0a4);
  scene.add(new T.HemisphereLight(0xfff4e0, 0x9a7050, .75));
  const sun = new T.DirectionalLight(0xffe9c6, 3); sun.position.set(-4.5, 8, 15); sun.castShadow = true; sun.shadow.mapSize.set(mobile ? 1024 : 2048, mobile ? 1024 : 2048); Object.assign(sun.shadow.camera, { left: -8, right: 8, top: 8, bottom: -7, near: 4, far: 34 }); sun.shadow.bias = -.0008; sun.shadow.normalBias = .03; sun.shadow.radius = 5; scene.add(sun);
  const lampL = new T.PointLight(0xffc98a, 14, 7, 1.6); lampL.position.set(-3.6, 1.4, 1.2); scene.add(lampL);
  // 木目
  const wood = (a, b, w, h, n, seed) => { const t = tex(w, h, c => { const q = seeded(seed); c.fillStyle = a; c.fillRect(0, 0, w, h); for (let i = 0; i < n; i++) { const y = q() * h, am = 2 + q() * 9, f = .004 + q() * .008, ph = q() * 9; c.strokeStyle = b; c.globalAlpha = .06 + q() * .24; c.lineWidth = .6 + q() * 2.6; c.beginPath(); for (let x = -8; x <= w + 8; x += 8) c.lineTo(x, y + Math.sin(x * f + ph) * am + Math.sin(x * f * 3.1 + ph) * am * .25); c.stroke(); } for (let i = 0; i < 3; i++) { const x = q() * w, y = q() * h; for (let k = 5; k > 0; k--) { c.globalAlpha = .12; c.strokeStyle = b; c.lineWidth = 2; c.beginPath(); c.ellipse(x, y, k * 9, k * 3.2, 0, 0, TAU); c.stroke(); } } c.globalAlpha = 1; }); t.wrapS = t.wrapT = T.RepeatWrapping; return t; };
  const wA = wood('#8a5230', '#3e1f10', 512, 256, 90, 3), wB = wood('#d5a468', '#8a5a2c', 1024, 512, 120, 5), wV = wA.clone(); wV.rotation = Math.PI / 2; wV.repeat.set(.6, .8); wV.needsUpdate = true;
  const walnut = std(0xffffff, { map: wA, roughness: .42, envMapIntensity: .8 }), walnutV = std(0xffffff, { map: wV, roughness: .42, envMapIntensity: .8 }), bench = std(0xffffff, { map: wB, roughness: .55 }), dark = std(0x35211a, { roughness: .8 });
  const brass = std(0xe2ab4c, { metalness: 1, roughness: .27 }), brassD = std(0xb9812f, { metalness: 1, roughness: .38 }), steel = std(0xc9d0d4, { metalness: 1, roughness: .3 }), copper = std(0xc9764a, { metalness: 1, roughness: .32 }), enamel = std(0x2f6d62, { roughness: .3, envMapIntensity: .9 }), lacq = std(0xb8392b, { roughness: .18 }), paper = std(0xf3e8d2, { roughness: .75 });
  // うしろの かべ（工房）
  { const t = tex(1024, 768, (c, w, h) => { c.fillStyle = lin(c, 0, 0, w, h, '#efdfbf', '#d9c29a', '#b99a70'); c.fillRect(0, 0, w, h); const q = seeded(21); for (let i = 0; i < 1500; i++) { c.fillStyle = `rgba(${q() < .5 ? '255,250,230' : '120,80,40'},${q() * .05})`; c.beginPath(); c.arc(q() * w, q() * h, 2 + q() * 16, 0, TAU); c.fill(); }
      c.save(); c.filter = 'blur(5px)'; c.fillStyle = 'rgba(255,246,214,.75)'; for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) { c.beginPath(); const x = 610 + i * 130 + j * 34, y = 90 + j * 150; c.moveTo(x, y); c.lineTo(x + 112, y + 26); c.lineTo(x + 142, y + 160); c.lineTo(x + 30, y + 134); c.fill(); } c.restore();
      c.save(); c.filter = 'blur(2.5px)'; c.fillStyle = 'rgba(70,40,20,.28)'; c.fillRect(40, 288, 430, 26); c.fillStyle = '#8a5a34'; c.fillRect(30, 268, 440, 20); c.fillStyle = '#6d4426'; c.fillRect(30, 286, 440, 6);
      const jar = (x, W, H, col, li) => { c.fillStyle = 'rgba(70,40,20,.2)'; c.fillRect(x + 8, 268 - H + 8, W, H - 8); c.fillStyle = lin(c, x, 0, x + W, 0, '#fff6', col, col); c.fillRect(x, 268 - H, W, H); c.fillStyle = li; c.fillRect(x - 3, 262 - H, W + 6, 10); }; jar(60, 46, 74, '#7fa89a', '#b98a4a'); jar(118, 34, 52, '#c98b5a', '#8a5a34'); jar(330, 52, 88, '#a9b98a', '#b98a4a'); jar(394, 38, 60, '#c7695a', '#8a5a34');
      const gear = (x, y, q, n, col) => { c.fillStyle = col; c.beginPath(); for (let i = 0; i < n * 2; i++) { const a = i / n * Math.PI, k = i % 2 ? q : q * .84; c.lineTo(x + Math.cos(a) * k, y + Math.sin(a) * k); c.lineTo(x + Math.cos(a + .1) * k, y + Math.sin(a + .1) * k); } c.fill(); c.fillStyle = '#d3bd97'; c.beginPath(); c.arc(x, y, q * .3, 0, TAU); c.fill(); }; gear(232, 214, 54, 14, '#c0934a'); gear(286, 236, 32, 10, '#8f8478');
      for (const [x, L] of [[90, 120], [140, 90], [190, 140], [240, 100]]) { c.strokeStyle = '#6d4426'; c.lineWidth = 9; c.beginPath(); c.moveTo(x, 400); c.lineTo(x, 400 + L); c.stroke(); c.fillStyle = '#9aa0a0'; c.fillRect(x - 14, 396, 28, 16); } c.restore(); });
    const m = add(scene, new T.PlaneGeometry(44, 32), new T.MeshBasicMaterial({ map: t, toneMapped: false }), 1, 5, -10, 0); m.material.color.setScalar(.92); }
  const wBt = wB.clone(); wBt.repeat.set(1.4, 1); wBt.needsUpdate = true; bench.map = wBt; add(scene, box(30, .6, 17), bench, 0, -3.62, -2.2, 2);
  for (let i = 0; i < 3; i++) add(scene, box(30, .01, .035), dark, 0, -3.318, 4.2 - i * 3.2, 0);

  const M = new T.Group(); scene.add(M);                    // 本体（ゆれる）
  const ex = (s, d, b = .03) => new T.ExtrudeGeometry(s, { depth: d, bevelEnabled: b > 0, bevelSize: b, bevelThickness: b, bevelSegments: 2, curveSegments: 18, steps: 1 });
  const uvS = (g, k) => { const u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * k + .3, u.getY(i) * k + .2); return g; };
  const rr = (s, x, y, w, h, q) => { s.moveTo(x + q, y); s.lineTo(x + w - q, y); s.quadraticCurveTo(x + w, y, x + w, y + q); s.lineTo(x + w, y + h - q); s.quadraticCurveTo(x + w, y + h, x + w - q, y + h); s.lineTo(x + q, y + h); s.quadraticCurveTo(x, y + h, x, y + h - q); s.lineTo(x, y + q); s.quadraticCurveTo(x, y, x + q, y); return s; };
  // 前の板：ほうろうの緑、まどの穴
  { const s = new T.Shape(); s.moveTo(-2.45, -2.7); s.lineTo(2.45, -2.7); s.lineTo(2.45, 2.35); s.quadraticCurveTo(0, 3.35, -2.45, 2.35); s.closePath(); s.holes.push(rr(new T.Path(), -1.94, -1.22, 3.88, 2.44, .22)); add(M, ex(s, .14), enamel, 0, 0, 2.16);
    const f = rr(new T.Shape(), -2.1, -1.38, 4.2, 2.76, .32); f.holes.push(rr(new T.Path(), -1.93, -1.21, 3.86, 2.42, .2)); add(M, ex(f, .12, .05), brass, 0, 0, 2.32);
    for (const x of [-1.9, 1.9]) for (const y of [-1.2, 1.2]) { const b = add(M, new T.SphereGeometry(.05, 12, 8), brassD, x * 1.055, y * 1.075, 2.5, 0); b.scale.z = .5; }
    for (const x of [-.62, .62]) add(M, box(.05, 2.5, .1), brassD, x, 0, 2.1);
    // まん中の線をしめす矢じり
    for (const k of [-1, 1]) { const a = new T.Shape(); a.moveTo(0, .15); a.lineTo(.27 * -k, 0); a.lineTo(0, -.15); add(M, ex(a, .05, .015), lacq, 2.02 * k, 0, 2.5, 0); }
    // なまえの板
    const p = rr(new T.Shape(), -1.5, -.27, 3, .54, .12); add(M, ex(p, .04, .02), brassD, 0, 1.86, 2.34);
    const nt = tex(768, 140, (c, w, h) => { c.fillStyle = lin(c, 0, 0, w, h, '#f1cd80', '#d9a748', '#e9bf6a'); c.fillRect(0, 0, w, h); for (let i = 0; i < 90; i++) { c.fillStyle = `rgba(255,255,255,${R() * .1})`; c.fillRect(0, R() * h, w, 1); } c.font = '700 74px "Hiragino Mincho ProN","Yu Mincho","Noto Serif JP",serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = 'rgba(255,245,210,.9)'; c.fillText('からくりスロット', w / 2 + 2, h / 2 + 6); c.fillStyle = '#4a2a12'; c.fillText('からくりスロット', w / 2, h / 2 + 3); });
    add(M, new T.PlaneGeometry(2.86, .5), std(0xffffff, { map: nt, metalness: .35, roughness: .4 }), 0, 1.86, 2.405, 2); for (const x of [-1.38, 1.38]) add(M, cyl(.035, .035, .03, 10), steel, x, 1.86, 2.42, 0).rotation.x = Math.PI / 2; }
  // 左の わくと ガラス、右の板、うしろ、底
  for (const z of [-2.3, 2.02]) add(M, box(.24, 5.15, .3), walnutV, -2.38, -.12, z); add(M, box(.24, .3, 4.4), walnut, -2.38, -2.55, -.14); add(M, box(.24, .24, 4.4), walnut, -2.38, 2.33, -.14);
  add(M, box(.2, 5.15, 4.6), walnutV, 2.38, -.12, -.14); add(M, box(4.7, 5.15, .16), walnutV, 0, -.12, -2.4); add(M, box(4.8, .16, 4.6), dark, 0, -2.66, -.14, 2);
  const glass = new T.MeshStandardMaterial({ color: 0xe8fff6, transparent: true, opacity: .1, roughness: .03, metalness: .1, envMapIntensity: 2.2, depthWrite: false }); add(M, box(.03, 4.7, 4.05), glass, -2.44, -.1, -.14, 0);
  { const g = tex(256, 256, (c, w, h) => { c.fillStyle = 'rgba(255,255,255,.34)'; c.beginPath(); c.moveTo(40, 0); c.lineTo(104, 0); c.lineTo(0, 150); c.lineTo(0, 60); c.fill(); c.fillStyle = 'rgba(255,255,255,.18)'; c.beginPath(); c.moveTo(122, 0); c.lineTo(142, 0); c.lineTo(0, 205); c.lineTo(0, 176); c.fill(); }); const m = add(M, new T.PlaneGeometry(4.05, 4.7), new T.MeshBasicMaterial({ map: g, transparent: true, depthWrite: false, opacity: .8 }), -2.47, -.1, -.14, 0); m.rotation.y = -Math.PI / 2; }
  // 屋根
  { const s = new T.Shape(); s.moveTo(-2.78, 2.34); s.quadraticCurveTo(0, 3.5, 2.78, 2.34); s.lineTo(2.78, 2.6); s.quadraticCurveTo(0, 3.86, -2.78, 2.6); s.closePath(); add(M, uvS(ex(s, 5.1, .04), .2), walnut, 0, 0, -2.55); }
  // 台と足
  add(M, box(5.7, .34, 5.4), walnut, 0, -2.9, 0); add(M, box(5.45, .1, 5.15), brassD, 0, -2.7, 0); for (const x of [-2.5, 2.5]) for (const z of [-2.3, 2.3]) add(M, new T.SphereGeometry(.24, 18, 12), brass, x, -3.16, z).scale.y = .75;
  // 押しボタン
  const btn = RX.map(x => { const p = add(M, cyl(.36, .4, .1, 32), brassD, x, -1.98, 2.36); p.rotation.x = Math.PI / 2; const b = add(M, cyl(.255, .27, .2, 32), paper, x, -1.98, 2.46); b.rotation.x = Math.PI / 2; return b; });

  // 歯車のかたち
  const gearG = (n, d, hole, sp) => { const p = GM * n / 2, ro = p + GM * .95, ri = p - GM * 1.15, s = new T.Shape(), q = TAU / n; for (let i = 0; i < n; i++) { const a = i * q; for (const [k, w] of [[ri, -.29], [ro, -.13], [ro, .13], [ri, .29]]) { const x = Math.cos(a + w * q) * k, y = Math.sin(a + w * q) * k; i || k !== ri || w > 0 ? s.lineTo(x, y) : s.moveTo(x, y); } } s.closePath();
    const c = new T.Path(); c.absarc(0, 0, hole, 0, TAU, true); s.holes.push(c); if (sp) for (let i = 0; i < sp; i++) { const a = i / sp * TAU, w = TAU / sp, o = ri - .13, u = hole + .16, h = new T.Path(); h.absarc(0, 0, o, a + w * .12, a + w * .88, false); h.absarc(0, 0, u, a + w * .76, a + w * .24, true); s.holes.push(h); }
    const g = new T.ExtrudeGeometry(s, { depth: d, bevelEnabled: true, bevelSize: .008, bevelThickness: .012, bevelSegments: 1, curveSegments: 10 }); g.rotateY(-Math.PI / 2); return g; };
  const notchG = () => { const s = new T.Shape(), n = NS, q = TAU / n; for (let i = 0; i < n; i++) { const a = i * q; for (const [k, w] of [[1.62, .1], [1.62, .9]]) { const x = Math.cos(a + w * q) * k, y = Math.sin(a + w * q) * k; i || w > .5 ? s.lineTo(x, y) : s.moveTo(x, y); } s.lineTo(Math.cos(a + q) * 1.4, Math.sin(a + q) * 1.4); } s.closePath(); const c = new T.Path(); c.absarc(0, 0, 1.22, 0, TAU, true); s.holes.push(c); const g = new T.ExtrudeGeometry(s, { depth: .07, bevelEnabled: true, bevelSize: .01, bevelThickness: .01, bevelSegments: 1, curveSegments: 8 }); g.rotateY(-Math.PI / 2); return g; };
  // リール
  const ringG = (() => { const N = 120, p = [], u = [], nn = [], ix = []; for (let i = 0; i <= N; i++) { const a = i / N * TAU; for (const k of [0, 1]) { p.push((k - .5) * RW, Math.sin(a) * RR, Math.cos(a) * RR); nn.push(0, Math.sin(a), Math.cos(a)); u.push(k, i / N); } if (i < N) { const b = i * 2; ix.push(b, b + 1, b + 3, b, b + 3, b + 2); } } const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(nn, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(u, 2)); g.setIndex(ix); return g; })();
  const reels = RX.map((x, i) => { const g = new T.Group(); g.position.x = x; M.add(g); const m = std(0xffffff, { roughness: .55, envMapIntensity: .55 }); m.userData.u = { uB: { value: 0 }, uW: { value: 0 }, uP: { value: 0 } };
    m.onBeforeCompile = s => { Object.assign(s.uniforms, m.userData.u); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uB, uW, uP;')
      .replace('#include <map_fragment>', `vec4 bs = vec4(0.); float nz = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))); for (int i = 0; i < 12; i++) bs += texture2D(map, vMapUv + vec2(0., uB * ((float(i) + nz) / 12. - .5))); bs /= 12.;
        float wd = abs(fract(vMapUv.y - uP + .5) - .5) * 12.; diffuseColor *= bs; diffuseColor.rgb = mix(diffuseColor.rgb, min(diffuseColor.rgb * 1.5 + vec3(.1, .07, .0), vec3(1.25)), uW * smoothstep(.56, .46, wd));`); };
    add(g, ringG, m); for (const k of [-1, 1]) { const t = add(g, new T.TorusGeometry(RR - .01, .045, 10, 90), brass, k * RW / 2, 0, 0); t.rotation.y = Math.PI / 2; }
    for (const k of i ? [1] : [-1, 1]) { for (let j = 0; j < 6; j++) { const a = j / 6 * TAU, b = add(g, box(.1, RR * 1.96, .17), walnutV, k * (RW / 2 - .06), 0, 0); if (j < 3) b.rotation.x = a; else g.remove(b); } }
    const hub = add(g, cyl(.3, .3, RW + .02, 28), walnutV, 0, 0, 0); hub.rotation.z = Math.PI / 2; return { g, m }; });
  const shaft = add(M, cyl(.09, .09, 4.7, 18), steel, 0, 0, 0); shaft.rotation.z = Math.PI / 2;
  // 左の歯車れつ（リール1の軸 → 36枚 → 12枚 ＝同じ軸＝ 30枚 → 10枚 ＋ 羽根）
  const XA = -1.98, XB = -2.16, d1 = GM * (G1 + G2) / 2, d2 = GM * (G3 + G4) / 2, A1 = 2.42, c1 = [d1 * Math.sin(A1), d1 * Math.cos(A1)], A2 = 1.02, c2 = [c1[0] + d2 * Math.sin(A2), c1[1] + d2 * Math.cos(A2)];
  const gm = reels[0].g, main = add(gm, gearG(G1, .1, .14, 6), brass, XA + .12 - RX[0], 0, 0), notch = add(gm, notchG(), steel, -1.86 - RX[0] + .06, 0, 0); for (let i = 0; i < 6; i++) { const b = add(gm, cyl(.03, .03, .16, 8), copper, -1.95 - RX[0], Math.sin(i / 6 * TAU + .52) * 1.31, Math.cos(i / 6 * TAU + .52) * 1.31, 0); b.rotation.z = Math.PI / 2; }
  const g2 = new T.Group(); g2.position.set(0, c1[0], c1[1]); M.add(g2); add(g2, gearG(G2, .14, .05, 0), copper, XA + .13, 0, 0); const g2b = add(g2, gearG(G3, .08, .1, 5), brass, XB + .06, 0, 0);
  const g3 = new T.Group(); g3.position.set(0, c2[0], c2[1]); M.add(g3); add(g3, gearG(G4, .13, .04, 0), copper, XB + .08, 0, 0); for (let i = 0; i < 4; i++) { const b = add(g3, box(.02, .5, .24), copper, -2.32, 0, 0); b.rotation.x = i / 4 * TAU; b.position.y = Math.cos(i / 4 * TAU) * .3; b.position.z = Math.sin(i / 4 * TAU) * .3; }
  const fanD = add(M, new T.CircleGeometry(.56, 28), new T.MeshBasicMaterial({ color: 0xd98c5c, transparent: true, opacity: 0, side: T.DoubleSide, depthWrite: false }), -2.335, c2[0], c2[1], 0); fanD.rotation.y = -Math.PI / 2;
  for (const [y, z] of [[0, 0], c1, c2]) { const b = add(M, new T.SphereGeometry(.085, 14, 10), steel, -2.34, y, z, 0); b.scale.x = .5; }
  add(M, cyl(.035, .035, .9, 10), steel, -1.95, c1[0], c1[1], 0).rotation.z = Math.PI / 2; add(M, cyl(.03, .03, .9, 10), steel, -1.95, c2[0], c2[1], 0).rotation.z = Math.PI / 2;
  // 爪（リールの みぞに落ちて止める）
  const claw = new T.Group(); claw.position.set(-1.84, -1.89, -.25); M.add(claw); { const s = new T.Shape(); s.moveTo(-.1, -.1); s.lineTo(1.02, .2); s.lineTo(.96, .66); s.lineTo(.84, .36); s.lineTo(-.1, .13); s.closePath(); const g = ex(s, .1, .015); g.rotateY(-Math.PI / 2); add(claw, g, lacq, .05, 0, 0); add(claw, cyl(.11, .11, .22, 18), brass, 0, 0, 0).rotation.z = Math.PI / 2; }
  // レバー
  const lev = new T.Group(); lev.position.set(3.2, -1.5, 1.5); M.add(lev); { add(M, box(.6, 1.1, 1.1), walnutV, 2.75, -1.5, 1.5); const h = add(lev, cyl(.42, .42, .26, 32), brass, 0, 0, 0); h.rotation.z = Math.PI / 2; const h2 = add(lev, cyl(.2, .2, .34, 24), brassD, 0, 0, 0); h2.rotation.z = Math.PI / 2; const a = add(lev, cyl(.075, .12, 2.9, 18), steel, .02, 1.45, 0); add(lev, cyl(.13, .13, .12, 20), brass, .02, 2.86, 0); const k = add(lev, new T.SphereGeometry(.36, 30, 22), lacq, .02, 3.2, 0); k.scale.set(1, 1.08, 1); }
  // ばね（レバーを引くと のびる）
  const crank = new T.Group(); crank.position.set(-2.24, -1.55, 1.35); M.add(crank); add(crank, box(.07, .62, .13), brassD, 0, .27, 0); add(crank, cyl(.07, .07, .13, 14), steel, 0, .52, 0).rotation.z = Math.PI / 2; const SP0 = new T.Vector3(-2.26, -2.2, -1.95), spG = new T.BufferGeometry(), SN = 220, SR = 5, spP = new Float32Array((SN + 1) * SR * 3), spN = new Float32Array((SN + 1) * SR * 3); { const ix = []; for (let i = 0; i < SN; i++) for (let j = 0; j < SR; j++) { const a = i * SR + j, b = i * SR + (j + 1) % SR; ix.push(a, a + SR, b, b, a + SR, b + SR); } spG.setAttribute('position', new T.BufferAttribute(spP, 3)); spG.setAttribute('normal', new T.BufferAttribute(spN, 3)); spG.setIndex(ix); }
  const spring = add(M, spG, steel, 0, 0, 0, 1); spring.frustumCulled = false; const vA = new T.Vector3(), vB = new T.Vector3(), vD = new T.Vector3(), vU = new T.Vector3(1, 0, 0), vW = new T.Vector3();
  function coil(y, z) { vA.copy(SP0); vB.set(-2.26, y, z); vD.subVectors(vB, vA); const L = vD.length(); vD.normalize(); vW.crossVectors(vD, vU).normalize(); const turns = 17, q = .1; for (let i = 0; i <= SN; i++) { const u = i / SN, a = u * turns * TAU, k = u < .04 || u > .96 ? .3 : 1, ca = Math.cos(a) * q * k, sa = Math.sin(a) * q * k; const cx = vA.x + vD.x * L * u + vU.x * ca + vW.x * sa, cy = vA.y + vD.y * L * u + vU.y * ca + vW.y * sa, cz = vA.z + vD.z * L * u + vU.z * ca + vW.z * sa; const nx = vU.x * Math.cos(a) + vW.x * Math.sin(a), ny = vU.y * Math.cos(a) + vW.y * Math.sin(a), nz = vU.z * Math.cos(a) + vW.z * Math.sin(a); for (let j = 0; j < SR; j++) { const b = j / SR * TAU, cb = Math.cos(b), sb = Math.sin(b), o = (i * SR + j) * 3, X = nx * cb + vD.x * sb, Y = ny * cb + vD.y * sb, Z = nz * cb + vD.z * sb; spN[o] = X; spN[o + 1] = Y; spN[o + 2] = Z; spP[o] = cx + X * .022; spP[o + 1] = cy + Y * .022; spP[o + 2] = cz + Z * .022; } } spG.attributes.position.needsUpdate = spG.attributes.normal.needsUpdate = true; }
  // 屋根の上の 鳥の家（そろうと、木の鳥が出てくる）
  const hs = new T.Group(); hs.position.set(0, 3.24, 1.2); M.add(hs); { const s = new T.Shape(); s.moveTo(-.52, 0); s.lineTo(.52, 0); s.lineTo(.52, .72); s.lineTo(0, 1.16); s.lineTo(-.52, .72); s.closePath(); const h = new T.Path(); h.absarc(0, .5, .27, 0, TAU, true); s.holes.push(h); add(hs, ex(s, .08, .02), paper, 0, 0, .46); add(hs, box(1.04, .74, .9), dark, 0, .37, -.02); const rf = box(.86, .08, 1.3); for (const k of [-1, 1]) { const m = add(hs, rf, lacq, k * .33, .99, .02); m.rotation.z = -k * .71; } const t = add(hs, new T.TorusGeometry(.28, .035, 8, 30), brass, 0, .5, .57); }
  const bird = new T.Group(); hs.add(bird); { const y = std(0xf0b93a, { roughness: .5 }), w = std(0x2f6d62, { roughness: .5 }); add(bird, new T.SphereGeometry(.2, 22, 16), y, 0, 0, 0).scale.set(.95, .95, 1.1); add(bird, new T.SphereGeometry(.145, 20, 14), y, 0, .2, .1); const b = add(bird, new T.ConeGeometry(.055, .16, 12), lacq, 0, .19, .29); b.rotation.x = Math.PI / 2; for (const k of [-1, 1]) { add(bird, new T.SphereGeometry(.026, 10, 8), dark, k * .075, .235, .215, 0); const g = add(bird, new T.SphereGeometry(.15, 14, 10), w, k * .19, .02, -.02); g.scale.set(.28, .8, 1.15); g.name = 'w'; g.userData.k = k; } add(bird, cyl(.03, .03, .8, 10), brass, 0, -.02, -.5).rotation.x = Math.PI / 2; }
  // まどの上下の かげ
  { const g = tex(8, 128, (c, w, h) => { c.fillStyle = lin(c, 0, 0, 0, h, 'rgba(30,12,4,.72)', 'rgba(30,12,4,.12)', 'rgba(30,12,4,0)', 'rgba(30,12,4,0)', 'rgba(30,12,4,.06)', 'rgba(30,12,4,.5)'); c.fillRect(0, 0, w, h); }); add(M, new T.PlaneGeometry(3.9, 2.46), new T.MeshBasicMaterial({ map: g, transparent: true, depthWrite: false }), 0, 0, 2.2, 0); }

  // リールの紙：12まいの絵をならべて まく
  const CW = 212, CH = 192, sheets = [0, 1, 2].map(() => { const c = document.createElement('canvas'); c.width = CW; c.height = CH * NS; const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.wrapT = T.RepeatWrapping; t.anisotropy = 8; return { c, t }; });
  function strip(i, ids, paint) { const { c, t } = sheets[i], k = c.getContext('2d'); k.fillStyle = '#f7eeda'; k.fillRect(0, 0, c.width, c.height); const q = seeded(40 + i); for (let j = 0; j < 260; j++) { k.fillStyle = `rgba(150,110,60,${q() * .06})`; k.fillRect(q() * CW, q() * c.height, 1 + q() * 3, 1 + q() * 3); }
    for (let j = 0; j <= NS; j++) { const y = c.height - j * CH; k.fillStyle = 'rgba(120,80,40,.4)'; k.fillRect(10, y - CH / 2 - 1.5, CW - 20, 3); k.save(); k.translate(CW / 2, y); k.scale(1.72, 1.72); k.translate(-50, -50); paint(k, ids[j % NS]); k.restore(); } t.needsUpdate = true; reels[i].m.map = t; reels[i].m.needsUpdate = true; }

  let ql = 0, asp = 1, W = 1, H = 1, fc = 0; const QR = [1, .85, .7, .58, .48];
  const camP = { yaw: -.4, pitch: .14, w: 7.4, x: 0, y: .3 }, camT = { ...camP }; let cs = .1;
  function place(dt) { const k = 1 - Math.exp(-dt * 4.2); let mv = 0; for (const n in camP) { const d = camT[n] - camP[n]; camP[n] += d * k; mv += Math.abs(d); } cs = mv; const hv = Math.tan(17 * Math.PI / 180), need = Math.max(camP.w / 2 / (hv * asp), camP.w * .58 / hv), D = need + 1.6; cam.position.set(camP.x + Math.sin(camP.yaw) * Math.cos(camP.pitch) * D, camP.y + Math.sin(camP.pitch) * D, Math.cos(camP.yaw) * Math.cos(camP.pitch) * D); cam.lookAt(camP.x, camP.y, 0); }
  return {
    r, strip, camT, get moving() { return cs > .004; }, get ql() { return ql; }, quality(l) { ql = clamp(l, 0, 4); },
    resize(w, h) { W = w; H = h; const pr = Math.min(mobile ? 1.7 : 1.75, devicePixelRatio || 1); r.setPixelRatio(Math.max(.8, pr * QR[ql])); r.setSize(w, h, false); asp = w / h; cam.aspect = asp; cam.updateProjectionMatrix(); },
    snapCam() { Object.assign(camP, camT); },
    draw(S, dt) { place(dt);
      for (let i = 0; i < 3; i++) { const a = S.pos[i] / NS * TAU; reels[i].g.rotation.x = a; const u = reels[i].m.userData.u; u.uB.value = Math.min(1.5, Math.abs(S.vel[i]) * .016) / NS; u.uW.value = S.win; u.uP.value = ((S.pos[i] / NS) % 1 + 1) % 1; }
      const t1 = -S.pos[0] / NS * TAU, t2 = A1 + Math.PI - Math.PI / G2 + (A1 - t1) * G1 / G2, t3 = A2 + Math.PI - Math.PI / G4 + (A2 - t2) * G3 / G4; g2.rotation.x = -t2; g3.rotation.x = -t3; fanD.material.opacity = clamp((Math.abs(S.vel[0]) - 6) / 14, 0, 1) * .5;
      claw.rotation.x = S.claw * .2; lev.rotation.x = S.lever * 1.02; crank.rotation.x = S.lever * .95; const ca = S.lever * .95; coil(-1.55 + .52 * Math.cos(ca), 1.35 + .52 * Math.sin(ca));
      btn.forEach((b, i) => { b.position.z = 2.46 - S.btn[i] * .1; }); M.position.y = S.sy; M.rotation.x = S.rx; M.rotation.z = S.rz;
      bird.position.set(0, .46 + Math.sin(S.t * 13) * .035 * S.bird, lerp(-.15, .92, S.bird)); bird.visible = S.bird > .02; bird.children.forEach(o => { if (o.name === 'w') o.rotation.z = -o.userData.k * (.35 + .35 * Math.sin(S.t * 22)) * S.bird; });
      r.shadowMap.autoUpdate = false; if (ql < 2 || fc++ % 2 === 0) r.shadowMap.needsUpdate = true; r.render(scene, cam); },
  };
}
"""

GAME = r"""
// ---------- しくみの計算（絵とは切りはなしてある） ----------
const PC = __PC__;
const $ = id => document.getElementById(id), RM = matchMedia('(prefers-reduced-motion: reduce)').matches, mobile = innerWidth < 768;
const mod = (a, n) => ((a % n) + n) % n;
// 乱数（xorshift128）。種は、ブラウザの乱数から
function Rng(seed) { let a = 0x9E3779B9 ^ seed, b = 0x243F6A88 ^ (seed * 31), c = 0xB7E15162 ^ (seed * 131), d = (seed * 1973 | 0) || 1; const f = () => { let t = a ^ a << 11; a = b; b = c; c = d; d = d ^ d >>> 19 ^ t ^ t >>> 8; return (d >>> 0) / 4294967296; }; for (let i = 0; i < 20; i++) f(); return f; }
const newSeed = () => { try { return crypto.getRandomValues(new Uint32Array(1))[0]; } catch (e) { return Math.random() * 4294967296 >>> 0; } };
let rnd = Rng(newSeed());
// リール3本のならびから、そろう確率をぜんぶ数える（12×12×12＝1728とおり）
function count(st) { const c = {}; st.forEach((s, i) => s.forEach(k => { (c[k] = c[k] || [0, 0, 0])[i]++; })); let hit = 0, two = 0; const by = []; for (const k in c) { const [a, b, d] = c[k], h = a * b * d; if (h) by.push([k, a, b, d, h]); hit += h; two += a * b * (NS - d) + a * (NS - b) * d + (NS - a) * b * d; } by.sort((x, y) => y[4] - x[4]); return { hit, two, all: NS ** 3, by }; }
const SK = 'simulab:slotk'; let sv = { st: null, own: [null, null], best: {}, clear: {}, err: [], N: 0 }; try { sv = Object.assign(sv, JSON.parse(localStorage.getItem(SK) || '{}')); } catch (e) { }
const save = () => { try { localStorage.setItem(SK, JSON.stringify(sv)); } catch (e) { } };
const mk = (...g) => { const o = []; for (let i = 0; o.length < NS; i++) for (const k of g) if (o.length < NS) o.push(k); return o; };
const ids = PIC.map(p => p.id), rot = (a, n) => a.map((_, i) => a[(i + n) % NS]);
const PRE = {
  k4: () => { const a = mk('ichigo', 'neko', 'kujira', 'momo'); return [a, rot(a, 1), rot(mk('ichigo', 'momo', 'neko', 'kujira'), 2)]; },
  k6: () => { const a = mk('ichigo', 'neko', 'kujira', 'momo', 'fukurou', 'painappuru'); return [a, rot(mk('neko', 'ichigo', 'fukurou', 'kujira', 'painappuru', 'momo'), 2), rot(a, 4)]; },
  k8: () => { const a = [...ids, 'neko', 'momo', 'fukurou', 'kujira'], f = (s) => { const q = Rng(s), b = a.slice(); for (let t = 0; t < 400; t++) { const i = q() * NS | 0, j = q() * NS | 0;[b[i], b[j]] = [b[j], b[i]]; if (t > 60 && b.every((k, n) => k !== b[(n + 1) % NS])) break; } return b; }; return [f(3), f(8), f(21)]; },
  oshii: () => { const a = ['ichigo', 'ichigo', 'neko', 'ichigo', 'ichigo', 'ichigo', 'momo', 'ichigo', 'ichigo', 'ichigo', 'kujira', 'ichigo']; return [a, rot(a, 4), ['neko', 'momo', 'kujira', 'neko', 'fukurou', 'ichigo', 'momo', 'kujira', 'neko', 'fukurou', 'momo', 'kujira']]; },
};
const okId = k => ids.includes(k) || k === 'own0' || k === 'own1';
let strips = Array.isArray(sv.st) && sv.st.length === 3 && sv.st.every(s => Array.isArray(s) && s.length === NS && s.every(okId)) ? sv.st : PRE.k4(), CT = count(strips), pOwn = 0;
const P = () => pOwn ? 1 / pOwn : CT.hit / CT.all;
function draw3(q) {
  if (!pOwn) { const s = [q() * NS | 0, q() * NS | 0, q() * NS | 0]; const a = strips[0][s[0]], b = strips[1][s[1]], c = strips[2][s[2]]; return { s, hit: a === b && b === c, two: !(a === b && b === c) && (a === b || b === c || a === c) }; }
  const want = q() < 1 / pOwn; for (; ;) { const s = [q() * NS | 0, q() * NS | 0, q() * NS | 0], a = strips[0][s[0]], b = strips[1][s[1]], c = strips[2][s[2]], h = a === b && b === c; if (h === want) return { s, hit: h, two: !h && (a === b || b === c || a === c) }; } }

// リール1本の動き。free＝いきおいで回る / const＝一定の速さ / catch＝爪がみぞに落ちて、ばねのようにゆれて止まる
const K_ = (TAU * PC.CF) ** 2, C_ = 2 * PC.CZ * TAU * PC.CF;
const reel = i => ({ i, pos: 0, v: 0, m: 'stop', tgt: 0, want: -1, at: 0, v0: 0, kick: 0 });
const RL = [0, 1, 2].map(reel);
function stepReel(r, dt) {
  if (r.m === 'stop') return;
  if (r.m === 'free') { if (r.kick > 0) { r.v += (r.v0 - r.v) * Math.min(1, dt * 22); r.kick -= dt; } else r.v = Math.max(5, r.v - (PC.F0 + PC.F1 * r.v) * dt); }
  if (r.m === 'const') r.v += (r.v0 - r.v) * Math.min(1, dt * 7);
  if (r.m === 'catch') { const x = r.pos - r.tgt; r.v += (-K_ * x - C_ * r.v) * dt; }
  const p0 = r.pos; r.pos += r.v * dt;
  if (r.m === 'free' && r.want >= 0) { const n = Math.floor(r.pos); if (n > Math.floor(p0) && mod(n, NS) === r.want) grab(r, n); }
  if (r.m === 'catch' && Math.abs(r.pos - r.tgt) < .003 && Math.abs(r.v) < .06) { r.pos = r.tgt; r.v = 0; r.m = 'stop'; }
}
function grab(r, n) { r.tgt = n; r.m = 'catch'; r.want = -1; clawV[r.i] = 0; SFX.stop(r.i); if (!RM) { shV.y -= .35 + r.v * .012; shV.z += (r.i - 1) * -.02; } }
// 目押し：ボタンをおしたときの位置 x で、どの絵が止まるか。通りすぎが PC.BACK まいまでなら、爪が引きもどす
const judge = x => Math.ceil(x - PC.BACK);

// ---------- 音（はじめは消音） ----------
let snd = false, ac = null, mg = null;
const SFX = (() => { const noise = () => { const b = ac.createBuffer(1, ac.sampleRate * .2, ac.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; return b; }; let nb = null;
  const tone = (f, d, g, ty = 'sine', t = 0, f2) => { if (!snd) return; const o = ac.createOscillator(), a = ac.createGain(), n = ac.currentTime + t; o.type = ty; o.frequency.setValueAtTime(f, n); if (f2) o.frequency.exponentialRampToValueAtTime(f2, n + d); a.gain.setValueAtTime(g, n); a.gain.exponentialRampToValueAtTime(.0001, n + d); o.connect(a); a.connect(mg); o.start(n); o.stop(n + d + .02); };
  const nz = (fq, q, d, g, t = 0) => { if (!snd) return; nb = nb || noise(); const s = ac.createBufferSource(), f = ac.createBiquadFilter(), a = ac.createGain(), n = ac.currentTime + t; s.buffer = nb; f.type = 'bandpass'; f.frequency.value = fq; f.Q.value = q; a.gain.setValueAtTime(g, n); a.gain.exponentialRampToValueAtTime(.0001, n + d); s.connect(f); f.connect(a); a.connect(mg); s.start(n, Math.random() * .05, d); };
  return { on() { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); ac.resume(); if (!mg) { mg = ac.createGain(); mg.gain.value = .5; mg.connect(ac.destination); } nz(1800, 3, .05, .3); }, tick() { nz(3200, 6, .025, .16); }, pull() { nz(420, 2, .16, .5); tone(150, .16, .2, 'triangle', 0, 90); }, kick() { nz(900, 1.5, .1, .7); tone(110, .2, .35, 'sine', 0, 60); }, stop(i) { nz(1500, 2, .05, .8); nz(500, 1.5, .09, .6, .01); tone(190 - i * 22, .14, .4, 'sine', 0, 80); }, bell() { [[1320, 0], [1760, .13], [2093, .26]].forEach(([f, t]) => { tone(f, 1.1, .16, 'sine', t); tone(f * 2.76, .5, .05, 'sine', t); }); for (let i = 0; i < 3; i++) { tone(2500, .09, .08, 'sine', .5 + i * .16, 3300); } }, dull() { tone(200, .16, .16, 'triangle', 0, 150); }, press() { nz(2400, 4, .03, .4); } }; })();

// ---------- 進行 ----------
let V = null, mode = 'spin', demo = true, run = true, vis = true, last = 0, T0 = 0, t = 0;
const S = { pos: [0, 0, 0], vel: [0, 0, 0], lever: 0, claw: 0, win: 0, bird: 0, btn: [0, 0, 0], sy: 0, rx: 0, rz: 0, t: 0 }, shV = { y: 0, x: 0, z: 0 }, clawV = [0, 0, 0];
let lvT = 0, lvV = 0, winT = 0, spin = null, idleT = 0, hold = false, yawD = 0, side = false, tickN = 0;
let tot = { n: 0, hit: 0, two: 0 }, curve = [], old = [], man = 0, bulk = null;
const VIEW = { spin: { yaw: -.42, pitch: .13, w: 8, x: .32, y: .42 }, watch: { yaw: -.2, pitch: .04, w: 5.3, x: .22, y: .02 }, win: { yaw: -.22, pitch: .06, w: 6.3, x: .25, y: .75 }, aim: { yaw: -.1, pitch: .02, w: 5.05, x: 0, y: -.12 }, make: { yaw: -.12, pitch: .03, w: 5.05, x: 0, y: .02 }, side: { yaw: -1.32, pitch: .07, w: 6.5, x: 0, y: -.1 } };
const wide = () => cvW / cvH > 1.15;
function view() { if (!V) return; const k = side ? 'side' : mode === 'aim' ? 'aim' : mode === 'make' ? 'make' : winT > 0 ? 'win' : spin && spin.ph === 'go' ? 'watch' : 'spin'; const o = VIEW[k]; Object.assign(V.camT, o); V.camT.yaw = clamp(o.yaw + yawD, -1.75, .6); }
const fr = p => { if (!(p > 0)) return '0'; const n = 1 / p; return n >= 1000 ? Math.round(n).toLocaleString() : n >= 20 ? String(Math.round(n)) : String(+n.toFixed(1)); };
const pc = (p, d) => { const v = p * 100; if (!v) return '0%'; return v.toFixed(d != null ? d : v >= 10 ? 1 : v >= 1 ? 2 : 3) + '%'; }, nf = n => Math.round(n).toLocaleString();
const say = (h, c = '') => { $('skMsg').innerHTML = h; $('skMsg').className = 'sk-msg on ' + c; };

function canSpin() { return pOwn ? CT.hit > 0 && CT.hit < CT.all : true; }
function pull(isDemo) { // レバーを引く → ばねがのびる → 下まで来たら、はなれてリールがける
  if (!isDemo && spin && spin.demo) spin = null; // 見本が回っている間に押されたら、見本をやめて すぐ始める
  if (mode !== 'spin' || spin || bulk) return false; if (!canSpin()) { say('3本とも同じ絵が1まいもないので、そろいません。「リールをつくる」で ふやしてね', 'dim'); return false; }
  demo = !!isDemo; winT = 0; S.win = 0; spin = { ph: 'pull', t: 0, demo, out: draw3(rnd) }; lvT = 1; SFX.pull(); $('skMsg').className = 'sk-msg'; view(); return true; }
function kickAll(out, long) { SFX.kick(); const q = rnd; RL.forEach((r, i) => { r.m = 'free'; r.v0 = PC.V0 * (1 + .1 * q()) + i * .6; r.kick = .16; r.want = -1; clawV[i] = 1; }); if (!RM) { shV.y += .5; shV.x += .1; } spin.ph = 'go'; spin.t = 0; spin.k = 0; spin.next = long || PC.T1; view(); }
function finish() { const o = spin.out, d = spin.demo; const b = spin.bulk; spin = null; idleT = 0;
  if (!d && !b) { man++; push(o); }
  if (o.hit) { winT = 2.6; if (!b) SFX.bell(); } else if (!d && !b) SFX.dull();
  if (d) { } else if (b) bulkSay(); else if (o.hit) say(`<b>そろった！</b><span>計算では、平均すると ${fr(P())}回に1回</span>`, 'ok'); else if (man && man % 12 === 0) say('<b>はずれ</b><span>1回ずつは大変。「1,000回」で一気にためせます</span>'); else say(o.two ? '<b>はずれ</b><span>2つ同じでも、次の当たりやすさは変わりません</span>' : '<b>はずれ</b><span>次も、当たる確率は同じ ' + pc(P()) + '</span>');
  view(); panel(); }
function push(o) { tot.n++; if (o.hit) tot.hit++; if (o.two) tot.two++; mark(); }
function mark() { const n = tot.n, L = curve.length ? curve[curve.length - 1][0] : 0; if (n <= 30 || n >= L * 1.018) curve.push([n, tot.hit / n]); }
// 一気に回す：1回ずつと同じくじを、コンピューターの中で n 回くり返す
function doBulk(n) { if (spin && spin.demo) spin = null; if (mode !== 'spin' || spin || bulk) return; if (!canSpin()) { pull(); return; } demo = false; const i0 = curve.length, n0 = tot.n, h0 = tot.hit, w0 = tot.two, q = rnd; let lastO = null; const hs = [];
  if (!pOwn) { const m = {}, all = [...new Set(strips.flat())]; all.forEach((k, i) => { m[k] = i; }); const [A, B, C] = strips.map(s => s.map(k => m[k])); let a, b, c, h = tot.hit, w = tot.two, nn = tot.n, nx = nn < 30 ? nn + 1 : Math.ceil(nn * 1.018); for (let i = 1; i < n; i++) { a = A[q() * NS | 0]; b = B[q() * NS | 0]; c = C[q() * NS | 0]; nn++; if (a === b && b === c) h++; else if (a === b || b === c || a === c) w++; if (nn >= nx) { curve.push([nn, h / nn]); nx = nn < 30 ? nn + 1 : Math.ceil(nn * 1.018); } } tot = { n: nn, hit: h, two: w }; }
  else { const pt = CT.two / (CT.all - CT.hit); let h = tot.hit, w = tot.two, nn = tot.n, nx = nn < 30 ? nn + 1 : Math.ceil(nn * 1.018); const p = 1 / pOwn; for (let i = 1; i < n; i++) { nn++; if (q() < p) h++; else if (q() < pt) w++; if (nn >= nx) { curve.push([nn, h / nn]); nx = nn < 30 ? nn + 1 : Math.ceil(nn * 1.018); } } tot = { n: nn, hit: h, two: w }; }
  lastO = draw3(q); push(lastO); if (curve[curve.length - 1][0] !== tot.n) curve.push([tot.n, tot.hit / tot.n]);
  bulk = { t: 0, T: RM ? .1 : n > 1e5 ? 3 : 1.7, i0, n0, h0, n, dh: tot.hit - h0 }; winT = 0; S.win = 0; spin = { ph: 'pull', t: 0, bulk: true, out: lastO }; lvT = 1; SFX.pull(); $('skMsg').className = 'sk-msg'; view(); }
const bulkSay = () => { const d = tot.hit / tot.n; say(`<b>${nf(tot.n)}回</b><span>そろった割合 ${pc(d, 3)}／計算の値 ${pc(P(), 3)}</span>`, 'ok'); };
function reset(keep) { if (curve.length > 40 && keep) { old.push({ c: curve, p: P() }); if (old.length > 3) old.shift(); } if (!keep) old = []; tot = { n: 0, hit: 0, two: 0 }; curve = []; man = 0; panel(); }

// ---------- 目押し ----------
const A = { on: false, lv: 'e', ph: 'idle', st: null, tg: '', sp: 0, ok: 0, ng: 0, got: [], n: 0, wt: 0, top: 0 };
function aimStrips(tg, lv, q) { const L = PC.LV[lv], out = []; for (let i = 0; i < 3; i++) { const s = new Array(NS).fill(null), o = q() * NS | 0; for (let j = 0; j < L.tn; j++) s[(o + Math.round(j * NS / L.tn)) % NS] = tg; const ot = ids.filter(k => k !== tg); for (let j = 0; j < NS; j++) if (!s[j]) { let k, g = 0; do k = ot[q() * ot.length | 0]; while (g++ < 30 && (k === s[(j + 11) % NS] || k === s[(j + 1) % NS])); s[j] = k; } out.push(s); } return out; }
const seen = () => { const b = cv.getBoundingClientRect(); if (b.top < 50 || b.top > 190) scrollBy({ top: b.top - 66, behavior: RM ? 'auto' : 'smooth' }); };
function aimNew(first) { if (first) { seen(); Object.assign(A, { ok: 0, ng: 0, sp: PC.LV[A.lv].ms, top: 0, n: 0 }); } const ot = ids.filter(k => k !== A.tg); A.tg = ot[rnd() * ot.length | 0]; A.st = aimStrips(A.tg, A.lv, rnd); A.got = [null, null, null]; A.ph = 'go'; A.on = true; A.n++; paintStrips(A.st); S.win = 0; winT = 0; lvT = 1; setTimeout(() => { lvT = 0; }, 260); SFX.kick(); const m = PC.LV[A.lv].mul; RL.forEach((r, i) => { r.m = 'const'; r.v0 = 1000 / A.sp * m[i]; r.v = 0; clawV[i] = 1; S.btn[i] = 0; }); $('skMsg').className = 'sk-msg'; aimUI(); }
function aimStop(i, when) { const r = RL[i]; if (mode !== 'aim' || A.ph !== 'go' || A.got[i] || r.m !== 'const') return; const x = r.pos + r.v * clamp(((when || last) - last) / 1000, -.03, .05); if (r.v < r.v0 * .8) return; r.pos = x; const n = judge(x); r.tgt = n; r.m = 'catch'; clawV[i] = 0; btnT[i] = 1; SFX.press(); SFX.stop(i); if (!RM) shV.y -= .3;
  // いちばん近い「ねらいの絵」から、何ミリ秒ずれたか（まん中＝0）
  let best = 1e9; for (let k = Math.floor(x) - NS; k <= Math.ceil(x) + NS; k++) if (A.st[i][mod(k, NS)] === A.tg) { const e = x - (k - .5 + PC.BACK); if (Math.abs(e) < Math.abs(best)) best = e; } const ms = best / r.v * 1000, hit = A.st[i][mod(n, NS)] === A.tg; A.got[i] = { hit, ms }; if (Math.abs(best) < 3) { sv.err.push(Math.round(ms)); if (sv.err.length > 60) sv.err.shift(); }
  if (A.got.every(Boolean)) { A.ph = 'end'; A.wt = 1.5; const ok = A.got.every(g => g.hit); if (ok) { A.ok++; A.top = Math.max(A.top, 1000 / A.sp); setTimeout(() => { winT = 1.4; SFX.bell(); }, 160); } else { A.ng++; SFX.dull(); } const h = A.got.filter(g => g.hit).length, e = A.got.find(g => !g.hit); const cl = ok && A.ok === PC.NEED && !sv.clear[A.lv]; if (A.ok >= PC.NEED) sv.clear[A.lv] = 1; const b = sv.best[A.lv] || 0; if (A.ok > b) sv.best[A.lv] = A.ok; save();
    if (ok) say(`<b>${cl ? 'クリア！' : '3つ止めた！'}</b><span>${cl ? PC.NEED + '回そろえました。ここからは記録にちょうせん' : '次は少し速くなるよ'}</span>`, 'ok'); else { const f = Math.abs(e.ms); say(`<b>${h}つ 止めた</b><span>${f > 900 ? 'ちがう絵のところでした' : f.toFixed(0) + 'ミリ秒 ' + (e.ms > 0 ? 'おそかった' : 'はやかった')}</span>`, 'dim'); }
    if (A.ng >= PC.MISS) { A.wt = 0; A.ph = 'over'; const c = A.ok >= PC.NEED; setTimeout(() => say(`<b>${c ? 'クリア！ ' : 'おわり '}${A.ok}回 そろえた</b><span>${A.top ? 'いちばん速いとき、1秒に' + A.top.toFixed(1) + 'まい' : PC.NEED + '回そろえるとクリア。1つずつ、絵のくる調子をおぼえて'}</span>`, c ? 'ok' : 'dim'), 900); } errDraw(); }
  aimUI(); }
const btnT = [0, 0, 0];
const phi = z => { const k = 1 / (1 + .2316419 * Math.abs(z)), d = .3989423 * Math.exp(-z * z / 2), p = d * k * (.3193815 + k * (-.3565638 + k * (1.781478 + k * (-1.821256 + k * 1.330274)))); return z > 0 ? 1 - p : p; };
// 自動で遊ばせて、難しさを数で確かめる。sd＝おすタイミングのばらつき（ミリ秒）、bias＝おくれぐせ
function aimBot(lv, sd, bias, n, how) { const q = Rng(77), g = () => Math.sqrt(-2 * Math.log(1 - q())) * Math.cos(TAU * q()); let cl = 0, sp = 0; for (let i = 0; i < n; i++) { let ok = 0, ng = 0, ms = PC.LV[lv].ms; while (ng < PC.MISS && ok < 40) { let h = 0; for (let j = 0; j < 3; j++) { const v = 1000 / ms * PC.LV[lv].mul[j]; let x; const tg = 24; if (how === 'random') { x = 12 + q() * 12; const k = mod(judge(x), NS); if (k % (NS / PC.LV[lv].tn) === 0) h++; continue; } x = tg - .5 + PC.BACK + (g() * sd + bias) / 1000 * v; if (judge(x) === tg) h++; } if (h === 3) { ok++; ms *= PC.UP; } else ng++; } if (ok >= PC.NEED) cl++; sp += ok; } return { clear: +(cl / n).toFixed(3), mean: +(sp / n).toFixed(2) }; }

// ---------- 画面の部品 ----------
function paintPic(c, id) { const p = PIC.find(q => q.id === id); if (p) { p.d(c); return; } const im = ownImg[id === 'own0' ? 0 : 1]; if (im) c.drawImage(im, 4, 4, 92, 92); else { c.fillStyle = '#c9b48f'; c.font = '700 40px sans-serif'; c.textAlign = 'center'; c.fillText('？', 50, 64); } }
const ownImg = [null, null]; const nameOf = id => (PIC.find(q => q.id === id) || { n: 'じぶんの絵' + (id === 'own0' ? 1 : 2) }).n;
function icon(cvs, id, px = 56) { const d = Math.min(2, devicePixelRatio || 1); cvs.width = cvs.height = px * d; const c = cvs.getContext('2d'); c.scale(px * d / 100, px * d / 100); paintPic(c, id); }
function paintStrips(s) { if (V) s.forEach((a, i) => V.strip(i, a, paintPic)); dirty = 2; }
function panel() { const bk = bulk ? clamp(bulk.t / bulk.T, 0, 1) : 1; let n = tot.n, h = tot.hit; if (bulk) { const c = curve[Math.min(curve.length - 1, Math.round(lerp(bulk.i0, curve.length - 1, bk)))]; n = bk < 1 ? c[0] : tot.n; h = bk < 1 ? Math.round(c[0] * c[1]) : tot.hit; }
  $('skN').textContent = nf(n); $('skH').textContent = nf(h); $('skR').textContent = n ? pc(h / n) : '―'; $('skP').textContent = P() ? pc(P()) : '0%'; $('skPf').textContent = pOwn ? `1/${pOwn}（自分で決めた）` : `${CT.hit}/${CT.all}（ならびで決まる）`; $('skTwo').innerHTML = !tot.n || bulk ? '' : `2つだけ同じだったのは <b>${nf(tot.two)}回</b>。${tot.hit ? `そろった回数の約${(tot.two / tot.hit).toFixed(1)}倍` : 'そろった回は、まだ0回'}です。`; graph(bk); }
function graph(k) { const c = fit($('skG')); if (!c) return; const { x: g, w, h } = c, p = P(), L = 46, B = 26, Tt = 14, Rr = 12, X1 = Math.max(3, Math.ceil(Math.log10(Math.max(tot.n, 1)) - .02)), ym = Math.min(1, Math.max(p * 2.6, .0004)), xx = n => L + Math.log10(Math.max(1, n)) / X1 * (w - L - Rr), yy = v => h - B - clamp(v / ym, 0, 1.04) * (h - B - Tt);
  g.clearRect(0, 0, w, h); g.font = '700 11px system-ui,sans-serif'; g.textBaseline = 'middle';
  g.fillStyle = 'rgba(47,109,98,.13)'; g.beginPath(); for (let i = 0; i <= 80; i++) { const n = 10 ** (i / 80 * X1); g.lineTo(xx(n), yy(Math.min(1, p + 2 * Math.sqrt(p * (1 - p) / n)))); } for (let i = 80; i >= 0; i--) { const n = 10 ** (i / 80 * X1); g.lineTo(xx(n), yy(Math.max(0, p - 2 * Math.sqrt(p * (1 - p) / n)))); } g.fill();
  g.strokeStyle = '#e6dfd0'; g.lineWidth = 1; g.fillStyle = '#6b6257'; g.textAlign = 'center'; for (let e = 0; e <= X1; e++) { const x = xx(10 ** e); g.beginPath(); g.moveTo(x, Tt); g.lineTo(x, h - B); g.stroke(); if (X1 > 5 && w < 500 && e % 2 !== X1 % 2) continue; g.fillText(['1回', '10', '100', '1,000', '1万', '10万', '100万', '1000万', '1億'][e], clamp(x, L + 8, w - 20), h - 11); }
  g.textAlign = 'right'; for (const v of [0, p, p * 2]) { if (v > ym) continue; if (v !== p) { g.beginPath(); g.moveTo(L, yy(v)); g.lineTo(w - Rr, yy(v)); g.stroke(); } g.fillText(v ? pc(v, v < .001 ? 3 : v < .1 ? 2 : 1) : '0%', L - 5, yy(v)); }
  const line = (a, col, lw, m) => { g.strokeStyle = col; g.lineWidth = lw; g.lineJoin = 'round'; g.beginPath(); for (let i = 0; i < m; i++) g.lineTo(xx(a[i][0]), yy(a[i][1])); g.stroke(); };
  g.save(); g.beginPath(); g.rect(L, Tt - 6, w - L, h - B - Tt + 7); g.clip(); old.forEach(o => { if (Math.abs(o.p - p) < 1e-9) line(o.c, 'rgba(120,105,85,.45)', 1.4, o.c.length); }); g.setLineDash([6, 4]); g.strokeStyle = '#2f6d62'; g.lineWidth = 2; g.beginPath(); g.moveTo(L, yy(p)); g.lineTo(w - Rr, yy(p)); g.stroke(); g.setLineDash([]);
  if (curve.length) { const m = bulk ? Math.max(1, Math.round(lerp(bulk.i0, curve.length, k))) : curve.length; line(curve, '#b8392b', 2.6, m); const e = curve[m - 1]; g.fillStyle = '#b8392b'; g.beginPath(); g.arc(xx(e[0]), yy(e[1]), 5, 0, TAU); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 2; g.stroke(); } g.restore();
  if (!curve.length) { g.fillStyle = '#6b6257'; g.textAlign = 'center'; g.font = '700 13px system-ui,sans-serif'; g.fillText('回すと、ここに そろった割合の線がのびます', (w + L) / 2, Tt + 22); } }
function fit(cv) { const w = cv.clientWidth, h = cv.clientHeight; if (!w) return null; const d = Math.min(2, devicePixelRatio || 1); if (cv.width !== Math.round(w * d) || cv.height !== Math.round(h * d)) { cv.width = Math.round(w * d); cv.height = Math.round(h * d); } const x = cv.getContext('2d'); x.setTransform(d, 0, 0, d, 0, 0); return { x, w, h }; }
function aimUI() { if (mode !== 'aim') return; const go = A.ph === 'go'; $('skHud').hidden = false; if (A.tg) icon($('skTg'), A.tg, 54); $('skTn').textContent = A.tg ? nameOf(A.tg) : '―'; $('skOk').textContent = A.ok; $('skNg').innerHTML = [0, 1, 2].map(i => `<i class="${i < A.ng ? 'x' : ''}"></i>`).join(''); $('skSp').textContent = (1000 / (A.sp || PC.LV[A.lv].ms)).toFixed(1);
  document.querySelectorAll('[data-s]').forEach((b, i) => { b.disabled = !go || !!A.got[i]; const g = A.got[i]; b.className = g ? g.hit ? 'ok' : 'ng' : ''; b.querySelector('small').textContent = g ? (g.hit ? 'とまった！' : (Math.abs(g.ms) > 900 ? 'ちがう絵' : (g.ms > 0 ? 'おそい ' : 'はやい ') + Math.abs(g.ms).toFixed(0) + 'ms')) : 'ストップ'; });
  $('skGo').hidden = go || A.ph === 'end'; $('skGo').querySelector('b').textContent = A.ph === 'over' ? 'もういちど' : 'スタート'; $('skBs').textContent = sv.best[A.lv] ? `じこベスト：${sv.best[A.lv]}回${sv.clear[A.lv] ? '（クリアずみ）' : ''}` : `${PC.NEED}回そろえると クリア。${PC.MISS}回しっぱいで おわり`; document.querySelectorAll('[data-lv]').forEach(b => b.classList.toggle('on', b.dataset.lv === A.lv)); }
function errDraw() { const c = fit($('skE')); if (!c) return; const { x: g, w, h } = c, a = sv.err, L = 14, R = w - 14, sp = A.sp || PC.LV[A.lv].ms, M = 320, xx = m => (L + R) / 2 + clamp(m / M, -1, 1) * (R - L) / 2; g.clearRect(0, 0, w, h); g.fillStyle = 'rgba(47,109,98,.18)'; g.fillRect(xx(-sp / 2), 8, xx(sp / 2) - xx(-sp / 2), h - 34); g.strokeStyle = '#2f6d62'; g.lineWidth = 2; g.beginPath(); g.moveTo(xx(0), 8); g.lineTo(xx(0), h - 26); g.stroke(); g.font = '700 11px system-ui,sans-serif'; g.fillStyle = '#6b6257'; g.textBaseline = 'middle'; for (const [m, s] of [[-250, '0.25秒 はやい'], [0, 'ぴったり'], [250, '0.25秒 おそい']]) { g.textAlign = 'center'; g.fillText(s, clamp(xx(m), 46, w - 46), h - 11); }
  a.forEach((m, i) => { const n = i >= a.length - 3; g.fillStyle = Math.abs(m) < sp / 2 ? (n ? '#2f6d62' : 'rgba(47,109,98,.5)') : (n ? '#b8392b' : 'rgba(184,57,43,.42)'); g.beginPath(); g.arc(xx(m), 18 + ((i * 37) % 50) / 50 * (h - 58), n ? 6 : 4, 0, TAU); g.fill(); });
  let o = 'ストップをおすと、1回ごとの「ずれ」が点でたまります。緑のはばの中なら、ねらいの絵で止まります。'; if (a.length >= 9) { const u = a.filter(m => Math.abs(m) < 700), me = u.reduce((s, v) => s + v, 0) / u.length, sd = Math.sqrt(u.reduce((s, v) => s + (v - me) ** 2, 0) / u.length) || 1; let ms = 900; for (; ms > 30; ms -= 2) { const q = phi((ms / 2 - me) / sd) - phi((-ms / 2 - me) / sd); if (q < .7) break; } o = `あなたは、平均で <b>${Math.abs(me).toFixed(0)}ミリ秒 ${me > 0 ? 'おそめ' : 'はやめ'}</b>、ばらつきは <b>±${sd.toFixed(0)}ミリ秒</b>。このうでなら、1秒に <b>${(1000 / ms).toFixed(1)}まい</b>の速さまでは、10回に7回は止められる計算です。`; } $('skEo').innerHTML = o; }

// ---------- リールをつくる ----------
let mkR = 0, mkP = 'ichigo', dirty = 2;
function pal() { $('skPal').innerHTML = ''; [...ids, 'own0', 'own1'].forEach(id => { const b = document.createElement('button'); b.type = 'button'; b.className = id === mkP ? 'on' : ''; b.setAttribute('aria-label', nameOf(id)); const c = document.createElement('canvas'); icon(c, id, 46); b.append(c); const s = document.createElement('small'); s.textContent = id.startsWith('own') ? (ownImg[+id[3]] ? 'かきなおす' : 'かく ✎') : nameOf(id); b.append(s); b.onclick = () => { const o = id.startsWith('own') && (mkP === id || !ownImg[+id[3]]); mkP = id; pal(); if (o) openPad(+id[3]); else $('skPad').hidden = true; }; $('skPal').append(b); }); }
function cells() { document.querySelectorAll('[data-r]').forEach(b => b.classList.toggle('on', +b.dataset.r === mkR)); $('skCells').innerHTML = ''; strips[mkR].forEach((id, i) => { const b = document.createElement('button'); b.type = 'button'; b.setAttribute('aria-label', `${i + 1}まいめ ${nameOf(id)}`); const c = document.createElement('canvas'); icon(c, id, 48); b.append(c); const n = document.createElement('i'); n.textContent = i + 1; b.append(n); b.onclick = () => { strips[mkR] = strips[mkR].slice(); strips[mkR][i] = mkP; SFX.press(); changed(); const r = RL[mkR]; r.pos = mod(r.pos, NS); r.tgt = r.pos + mod(i - r.pos + 6, NS) - 6; r.m = 'catch'; r.v = 0; soft = 1.2; }; $('skCells').append(b); }); odds(); }
let soft = 0;
function odds() { const c = CT, p = c.hit / c.all; $('skOd').innerHTML = `<div class="sk-big">そろう確率 <b>${c.hit}/${c.all}</b><span>${p ? pc(p) + '・平均すると ' + fr(p) + '回に1回' : '3本ぜんぶに同じ絵が1まいずつ いります'}</span></div><ul>${c.by.slice(0, 4).map(b => `<li>${nameOf(b[0])}　${b[1]}まい × ${b[2]}まい × ${b[3]}まい ＝ ${b[4]}とおり</li>`).join('')}${c.by.length > 4 ? `<li>ほか ${c.by.length - 4}しゅるい ＝ ${c.by.slice(4).reduce((s, b) => s + b[4], 0)}とおり</li>` : ''}</ul><p>2つだけ同じになるのは ${pc(c.two / c.all, 1)}。${p && c.two / c.hit > 9 ? '「おしい！」が当たりの ' + (c.two / c.hit).toFixed(0) + '倍も出る、がっかりしやすいならびです。' : ''}</p>`; }
function changed() { sv.st = strips; save(); CT = count(strips); reset(false); paintStrips(strips); cells(); }
// 自分の絵をかく
const PAD = { k: 0, col: '#b8392b', w: 7, un: [], d: null, dirty: false }; const COL = ['#3a2a24', '#b8392b', '#e8842c', '#f2c23c', '#4f9a4a', '#3c78b4', '#8a5aa6', '#f3a6a8', '#8a5a34', '#ffffff'];
function openPad(k) { PAD.k = k; PAD.un = []; $('skPad').hidden = false; $('skPadT').textContent = `じぶんの絵${k + 1} をかこう`; const c = $('skDraw').getContext('2d'); c.clearRect(0, 0, 192, 192); if (ownImg[k]) c.drawImage(ownImg[k], 0, 0, 192, 192); $('skPad').scrollIntoView({ block: 'nearest', behavior: RM ? 'auto' : 'smooth' }); }
function loadOwn(k, then) { if (!sv.own[k] || !/^data:image\/png;base64,/.test(sv.own[k])) return; const im = new Image(); im.onload = () => { ownImg[k] = im; then && then(); }; im.src = sv.own[k]; }

function setMode(m) { if (m !== mode) { bulk = null; spin = null; } mode = m; side = false; $('skSide').setAttribute('aria-pressed', false); yawD = 0; winT = 0; S.win = 0; lvT = 0; $('skMsg').className = 'sk-msg'; document.querySelectorAll('[data-m]').forEach(b => { b.classList.toggle('on', b.dataset.m === m); b.setAttribute('aria-pressed', b.dataset.m === m); }); for (const k of ['spin', 'aim', 'make']) $('sk-' + k).hidden = k !== m; $('skHud').hidden = m !== 'aim'; $('skOvL').hidden = m === 'aim';
  RL.forEach((r, i) => { r.pos = Math.round(mod(r.pos, NS)); r.v = 0; r.m = 'stop'; clawV[i] = 0; r.want = -1; btnT[i] = 0; }); if (m === 'aim') { A.ph = 'idle'; A.sp = PC.LV[A.lv].ms; A.ok = A.ng = 0; A.got = [null, null, null]; A.tg = A.tg || 'neko'; A.st = aimStrips(A.tg, A.lv, rnd); paintStrips(A.st); RL.forEach((r, i) => { r.pos = A.st[i].indexOf(A.tg); }); aimUI(); errDraw(); } else paintStrips(strips); if (m === 'make') { demo = false; pal(); cells(); } if (m === 'spin') panel(); view(); dirty = 3; }

// ---------- 1コマ ----------
let cvW = 1, cvH = 1, ema = 16.7, slow = 0, ups = 0, ft = 0; const cv = $('skCv');
function size() { cvW = cv.clientWidth; cvH = cv.clientHeight; if (V) V.resize(cvW, cvH); dirty = 2; }
function step(dt) {
  t += dt; S.t = t; const L = lvT - S.lever; lvV += (L * (lvT ? 420 : 260) - lvV * (lvT ? 34 : 15)) * dt; S.lever += lvV * dt; if (S.lever > 1) { S.lever = 1; lvV = 0; } if (S.lever < -.06) S.lever = -.06;
  if (spin) { spin.t += dt; if (spin.ph === 'pull' && S.lever > .93 && !hold) { kickAll(spin.out, spin.bulk ? bulk.T : 0); lvT = 0; }
    if (spin.ph === 'go') { const i = spin.k; if (i < 3 && spin.t > spin.next && RL[i].want < 0 && RL[i].m === 'free') RL[i].want = spin.out.s[i]; if (i < 3 && RL[i].m !== 'free') { spin.k++; spin.next = spin.t + PC.T2; } if (spin.k === 3 && RL[2].m === 'stop') finish(); }
    if (spin && spin.bulk && spin.ph === 'go' && spin.k === 0) RL.forEach(r => { r.v = Math.max(r.v, 30); }); }
  if (soft > 0) { soft -= dt; const r = RL[mkR]; if (r.m === 'catch') { r.pos += (r.tgt - r.pos) * Math.min(1, dt * 14); r.v = 0; if (Math.abs(r.pos - r.tgt) < .004) { r.pos = r.tgt; r.m = 'stop'; } } } else { let m = dt; while (m > 1e-6) { const h = Math.min(m, 1 / 480); for (const r of RL) stepReel(r, h); m -= h; } }
  if (snd) { const n = Math.floor(RL[0].pos); if (n !== tickN) { tickN = n; if (RL[0].v > 1) SFX.tick(); } }
  if (mode === 'aim' && A.ph === 'end') { A.wt -= dt; if (A.wt <= 0) { if (A.got.every(g => g && g.hit)) A.sp *= PC.UP; aimNew(); } }
  if (winT > 0) { winT -= dt; S.win += ((winT > .3 ? .55 + .45 * Math.sin(t * 9) ** 2 : 0) - S.win) * Math.min(1, dt * 12); S.bird += ((winT > .5 ? 1 : 0) - S.bird) * Math.min(1, dt * 9); if (winT <= 0) view(); } else { S.win *= Math.exp(-dt * 9); if (S.win < .004) S.win = 0; S.bird *= Math.exp(-dt * 9); if (S.bird < .01) S.bird = 0; }
  S.claw += ((clawV[0] ? 1 : 0) - S.claw) * Math.min(1, dt * (clawV[0] ? 16 : 40)); for (let i = 0; i < 3; i++) S.btn[i] += (btnT[i] - S.btn[i]) * Math.min(1, dt * 26); if (mode !== 'aim' || (A.ph === 'go' && !A.got.some(Boolean))) btnT.fill(0);
  shV.y += (-900 * S.sy - 26 * shV.y) * dt; S.sy = clamp(S.sy + shV.y * dt, -.06, .06); shV.x += (-700 * S.rx - 20 * shV.x) * dt; S.rx += shV.x * dt; shV.z += (-800 * S.rz - 20 * shV.z) * dt; S.rz += shV.z * dt;
  if (demo && mode === 'spin' && !spin && winT <= 0) { idleT += dt; if (idleT > PC.DEMO) { idleT = 0; pull(true); } }
  RL.forEach((r, i) => { S.pos[i] = r.pos; S.vel[i] = r.v; }); }
const busy = () => spin || bulk || winT > 0 || S.bird > 0 || S.win > 0 || RL.some(r => r.m !== 'stop') || Math.abs(S.lever - lvT) > .003 || Math.abs(shV.y) > .01 || Math.abs(S.sy) > .0005 || Math.abs(shV.z) > .002 || (V && V.moving) || btnT.some((b, i) => Math.abs(b - S.btn[i]) > .01) || Math.abs(S.claw - (clawV[0] ? 1 : 0)) > .01;
function frame(now) { requestAnimationFrame(frame); if (!vis || document.hidden || !run) { last = 0; return; } if (!last) last = now; const raw = now - last, dt = Math.min(.05, raw / 1000); last = now;
  if (V && raw > 0 && raw < 400 && busy()) { ema += (raw - ema) * .05; if (++slow > 50 && ema > 22 && V.ql < 4) { V.quality(V.ql + 1); size(); slow = 0; ema = 16.7; } else if (slow > 500 && ema < 17.5 && V.ql > 0 && ups < 3) { ups++; V.quality(V.ql - 1); size(); slow = 0; } }
  const b = busy(); step(dt); if (bulk) { bulk.t += dt; panel(); if (bulk.t >= bulk.T && !spin) { bulk = null; panel(); } else if (bulk.t >= bulk.T) panel(); }
  if (V && (b || busy() || dirty > 0)) { dirty--; const q = performance.now(); V.draw(S, dt); ft += (performance.now() - q - ft) * .1; } }

// ---------- 操作 ----------
let dg = null;
cv.addEventListener('pointerdown', e => { dg = { x: e.clientX, y: e.clientY, id: e.pointerId, m: false, t: performance.now() }; if (mode === 'aim' && A.ph === 'go') { const b = cv.getBoundingClientRect(), u = (e.clientX - b.left) / b.width; aimStop(u < .37 ? 0 : u < .63 ? 1 : 2, e.timeStamp); dg = null; } });
cv.addEventListener('pointermove', e => { if (!dg || dg.id !== e.pointerId) return; const dx = e.clientX - dg.x; if (!dg.m && Math.abs(dx) > 10) { dg.m = true; dg.y0 = yawD; try { cv.setPointerCapture(e.pointerId); } catch (x) { } } if (dg.m) { yawD = clamp(dg.y0 + dx * .006, -1.6, 1); view(); dirty = 2; } });
cv.addEventListener('pointerup', e => { if (dg && !dg.m && Math.abs(e.clientY - dg.y) < 12) { if (mode === 'spin') { if (demo) { demo = false; if (spin && spin.demo) return void (spin.demo = false); } pull(); } else if (mode === 'aim' && A.ph !== 'end') aimNew(true); } dg = null; }); cv.addEventListener('pointercancel', () => { dg = null; });
const lb = $('skLever'); lb.addEventListener('pointerdown', () => { if (demo) { demo = false; if (spin && spin.demo) { spin.demo = false; hold = false; return; } } hold = true; if (!pull()) hold = false; }); for (const n of ['pointerup', 'pointercancel', 'pointerleave', 'blur']) lb.addEventListener(n, () => { hold = false; }); lb.addEventListener('click', e => { if (e.detail === 0) { demo = false; pull(); } }); lb.addEventListener('contextmenu', e => e.preventDefault());
$('skK').onclick = () => doBulk(1000); $('skM').onclick = () => doBulk(1e6); $('skRe').onclick = () => { if (!bulk && !spin) { reset(true); $('skMsg').className = 'sk-msg'; } };
document.querySelectorAll('[data-m]').forEach(b => b.onclick = () => setMode(b.dataset.m)); document.querySelectorAll('[data-lv]').forEach(b => b.onclick = () => { A.lv = b.dataset.lv; if (mode === 'aim') { mode = ''; setMode('aim'); } });
$('skGo').onclick = () => aimNew(true); document.querySelectorAll('[data-s]').forEach((b, i) => { b.addEventListener('pointerdown', e => { e.preventDefault(); aimStop(i, e.timeStamp); }); b.addEventListener('click', e => { if (e.detail === 0) aimStop(i); }); b.addEventListener('contextmenu', e => e.preventDefault()); });
$('skOwn').oninput = e => { pOwn = PC.OWN[+e.target.value]; ownUI(); reset(false); }; const ownUI = () => { $('skOwnT').textContent = pOwn ? `1/${pOwn}` : 'ならびどおり'; $('skOwnN').textContent = pOwn ? '先に「当たり・はずれ」をくじで決めて、絵はあとから合わせています。' : 'リールは1本ずつ、12まいのどこで止まるかが同じ確率です。'; };
document.querySelectorAll('[data-r]').forEach(b => b.onclick = () => { mkR = +b.dataset.r; cells(); }); document.querySelectorAll('[data-p]').forEach(b => b.onclick = () => { strips = PRE[b.dataset.p](); changed(); }); $('skCopy').onclick = () => { strips = [0, 1, 2].map(() => strips[mkR].slice()); changed(); }; $('skMix').onclick = () => { strips = strips.map(s => { const a = s.slice(); for (let i = NS - 1; i > 0; i--) { const j = rnd() * (i + 1) | 0;[a[i], a[j]] = [a[j], a[i]]; } return a; }); changed(); }; $('skTry').onclick = () => { setMode('spin'); demo = false; pull(); };
{ const d = $('skDraw'), c = d.getContext('2d'); let on = null; const at = e => { const b = d.getBoundingClientRect(); return [(e.clientX - b.left) / b.width * 192, (e.clientY - b.top) / b.height * 192]; }; $('skCols').innerHTML = COL.map((k, i) => `<button type="button" style="background:${k}" aria-label="色${i + 1}" data-c="${k}"${k === PAD.col ? ' class="on"' : ''}></button>`).join(''); $('skCols').onclick = e => { const k = e.target.dataset.c; if (!k) return; PAD.col = k; $('skCols').querySelectorAll('button').forEach(b => b.classList.toggle('on', b === e.target)); }; d.addEventListener('pointerdown', e => { e.preventDefault(); try { d.setPointerCapture(e.pointerId); } catch (x) { } PAD.un.push(c.getImageData(0, 0, 192, 192)); if (PAD.un.length > 12) PAD.un.shift(); on = at(e); c.fillStyle = PAD.col; c.beginPath(); c.arc(on[0], on[1], PAD.w, 0, TAU); c.fill(); }); d.addEventListener('pointermove', e => { if (!on) return; const q = at(e); c.strokeStyle = PAD.col; c.lineWidth = PAD.w * 2; c.lineCap = 'round'; c.beginPath(); c.moveTo(...on); c.lineTo(...q); c.stroke(); on = q; }); for (const n of ['pointerup', 'pointercancel']) d.addEventListener(n, () => { on = null; });
  $('skThin').onclick = () => { PAD.w = PAD.w === 7 ? 15 : PAD.w === 15 ? 3.5 : 7; $('skThin').textContent = 'ふとさ：' + (PAD.w === 7 ? '中' : PAD.w === 15 ? '太' : '細'); }; $('skUndo').onclick = () => { const u = PAD.un.pop(); if (u) c.putImageData(u, 0, 0); }; $('skWipe').onclick = () => { PAD.un.push(c.getImageData(0, 0, 192, 192)); c.clearRect(0, 0, 192, 192); }; $('skDone').onclick = () => { sv.own[PAD.k] = d.toDataURL('image/png'); save(); loadOwn(PAD.k, () => { $('skPad').hidden = true; mkP = 'own' + PAD.k; pal(); cells(); paintStrips(strips); }); }; }
$('skSnd').onclick = () => { snd = !snd; if (snd) SFX.on(); $('skSnd').textContent = snd ? '🔊' : '🔇'; $('skSnd').setAttribute('aria-pressed', snd); }; $('skSide').onclick = () => { side = !side; yawD = 0; $('skSide').setAttribute('aria-pressed', side); view(); dirty = 2; };
$('skPic').onclick = () => { if (!V) return; V.draw(S, 0); cv.toBlob(b => { if (!b) return; const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = 'karakuri-slot.png'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 3000); }); };
document.addEventListener('keydown', e => { const n = e.target.tagName; if (e.ctrlKey || e.metaKey || e.altKey || /INPUT|TEXTAREA|SELECT|BUTTON|A|SUMMARY/.test(n) || !vis || e.repeat) return; if (e.code === 'Space') { e.preventDefault(); if (mode === 'spin') { demo = false; pull(); } else if (mode === 'aim') { if (A.ph === 'go') { const i = A.got.findIndex(g => !g); if (i >= 0) aimStop(i, e.timeStamp); } else if (A.ph !== 'end') aimNew(true); } } else if (mode === 'aim' && /^[123]$/.test(e.key)) aimStop(+e.key - 1, e.timeStamp); });
"""

LAB = r"""
// ---------- 実験 ----------
let labI = 0, labVis = true;
const LAB = {
  // ① 100回に1回を、100回
  a: { n: 100, g: null, run: null },
  // ② はずれが続いたあと
  b: { d: 10, g: null, run: null },
  // ③ もどってくる割合
  c: { r: 90, run: null, seed: 1 }, d: { ph: 'idle', a: [] } };
const pick = (k, v, el) => { LAB[k].g = v; el.parentNode.querySelectorAll('button').forEach(b => b.classList.toggle('on', b === el)); };
document.querySelectorAll('[data-ga]').forEach(b => b.onclick = () => { pick('a', +b.dataset.ga, b); aGo(); }); document.querySelectorAll('[data-gb]').forEach(b => b.onclick = () => { pick('b', b.dataset.gb, b); bGo(); });
document.querySelectorAll('[data-an]').forEach(b => b.onclick = () => { LAB.a.n = +b.dataset.an; document.querySelectorAll('[data-an]').forEach(q => q.classList.toggle('on', q === b)); aGo(); }); document.querySelectorAll('[data-bd]').forEach(b => b.onclick = () => { LAB.b.d = +b.dataset.bd; document.querySelectorAll('[data-bd]').forEach(q => q.classList.toggle('on', q === b)); bGo(); });
$('laRe').onclick = () => aGo(); $('lbRe').onclick = () => bGo();
const pAny = (p, n) => 1 - (1 - p) ** n;
function aSim(n, q) { const f = new Float32Array(1000), c = new Uint8Array(1000); for (let i = 0; i < 1000; i++) { f[i] = 1e9; for (let k = 1; k <= n; k++) if (q() < .01) { c[i]++; if (f[i] > 1e8) f[i] = k; } } return { n, f, c }; }
function aGo() { const L = LAB.a; L.run = aSim(L.n, rnd); L.t = 0; $('laMore').hidden = false; $('laO').innerHTML = ''; labDirty = true; }
function aDraw(dt) { const L = LAB.a, c = fit($('laC')); if (!c) return; const { x: g, w, h } = c; g.clearRect(0, 0, w, h); const nx = w > 560 ? 50 : 40, ny = 1000 / nx, sx = w / nx, sy = (h - 34) / ny; let k = 0; const R_ = L.run; if (R_) { L.t += dt; k = Math.min(1, L.t / (RM ? .1 : 3.2)); } const now = R_ ? Math.floor(k * R_.n) : 0; let hit = 0;
  for (let i = 0; i < 1000; i++) { const x = (i % nx + .5) * sx, y = 32 + ((i / nx | 0) + .5) * sy, on = R_ && R_.f[i] <= now, m = on ? R_.c[i] : 0; if (on) hit++; const pop = on && k < 1 ? clamp(1.7 - (now - R_.f[i]) / R_.n * 9, 1, 1.7) : 1, q = Math.min(sx, sy) * .5 * pop; g.fillStyle = !on ? '#d5cab6' : m > 1 && k >= 1 ? '#a8441f' : '#e89a2a'; g.beginPath(); g.arc(x, y - q * .42, q * .42, 0, TAU); g.fill(); g.beginPath(); g.ellipse(x, y + q * .55, q * .62, q * .5, 0, Math.PI, 0); g.fill(); }
  g.font = '800 14px system-ui,sans-serif'; g.textBaseline = 'middle'; g.fillStyle = '#3b2a1e'; g.textAlign = 'left'; g.fillText(R_ ? `ひとり ${now}回 まわした` : '1,000人が、100回ずつ回します', 4, 14); if (R_) { g.textAlign = 'right'; g.fillText(`1回以上 当たった人 ${hit}人`, w - 4, 14); }
  if (R_ && k >= 1 && !R_.done) { R_.done = true; const p = pAny(.01, R_.n), two = R_.c.reduce((s, v) => s + (v > 1 ? 1 : 0), 0); R_.hit = hit; $('laO').innerHTML = `${L.g ? `<p class="sk-ans">あなたの予想 <b>${L.g}%</b> → 計算は <b>${pc(p, 1)}</b>。1,000人のうち <b>${hit}人</b>（${(hit / 10).toFixed(1)}%）が当たりました。</p>` : ''}<p>計算のしかた：1回はずれる確率は 99%。${R_.n}回ぜんぶはずれるのは 0.99 を ${R_.n}回かけて <b>${pc(1 - p, 1)}</b>。のこりの <b>${pc(p, 1)}</b> が「1回以上 当たる」です。こい色の人（${two}人）は、2回以上 当たりました。そのぶん、1回も当たらない人（${1000 - hit}人）が出ます。</p>`; } return !R_ || k < 1; }
// ② 確率 1/10 のくじを続けて引き、「はずれが d 回以上続いた、すぐ次の1回」だけを別に数える
function bSim(d, N, q) { let run = 0, n = 0, h = 0, m = 0, k = 0; const tr = [], tick = []; for (let i = 0; i < N; i++) { const s = run >= d, x = q() < .1; n++; if (x) h++; if (s) { m++; if (x) k++; } if (i < 400) tick.push([x, s]); run = x ? 0 : run + 1; if (i % (N / 200) === 0 || i === N - 1) tr.push([n, h, m, k]); } return { d, tr, tick, n, h, m, k }; }
function bGo() { const L = LAB.b; L.run = bSim(L.d, 200000, rnd); L.t = 0; $('lbMore').hidden = false; $('lbO').innerHTML = ''; labDirty = true; }
function bDraw(dt) { const L = LAB.b, c = fit($('lbC')); if (!c) return; const { x: g, w, h } = c, R_ = L.run; g.clearRect(0, 0, w, h); let k = 0; if (R_) { L.t += dt; k = Math.min(1, L.t / (RM ? .1 : 5)); } const u = k * k * k, e = R_ ? R_.tr[Math.min(R_.tr.length - 1, Math.floor(u * (R_.tr.length - 1)))] : [0, 0, 0, 0];
  // 上：くじの列（はずれ＝小さい板、当たり＝大きい板、わく＝はずれが続いた次の1回）
  const off = R_ ? Math.min(360, L.t * 46) : 0, cw = 17; g.save(); g.beginPath(); g.rect(0, 0, w, 58); g.clip(); g.fillStyle = '#5d3a22'; g.fillRect(0, 44, w, 5); for (let i = 0; i < 400; i++) { const x = w * .5 + (i - off) * cw; if (x < -20 || x > w + 20) continue; const z = R_ ? R_.tick[i] : [i % 10 === 4, i % 10 === 3], seen = !R_ || i <= off; if (!seen) { g.fillStyle = '#e6dcc8'; g.fillRect(x - 5, 26, 10, 18); continue; } g.fillStyle = z[0] ? '#e89a2a' : '#a89a86'; g.fillRect(x - 6, z[0] ? 10 : 26, 12, z[0] ? 34 : 18); g.fillStyle = 'rgba(255,255,255,.35)'; g.fillRect(x - 6, z[0] ? 10 : 26, 3, z[0] ? 34 : 18); if (z[1] && R_) { g.strokeStyle = '#1f6a5e'; g.lineWidth = 2.5; g.strokeRect(x - 8, z[0] ? 7 : 23, 16, z[0] ? 39 : 23); } } g.restore();
  // 下：2つの割合
  const Y0 = h - 48, H_ = h - 134, mx = .2, bar = (cx, n, hh, col, a, b) => { const p = n ? hh / n : 0, bw = Math.min(92, w * .24), y = Y0 - clamp(p / mx, 0, 1) * H_; g.fillStyle = '#efe7d6'; g.fillRect(cx - bw / 2, Y0 - H_, bw, H_); g.fillStyle = lin(g, cx - bw / 2, 0, cx + bw / 2, 0, col[0], col[1]); g.fillRect(cx - bw / 2, y, bw, Y0 - y); if (n > 20) { const s = 2 * Math.sqrt(p * (1 - p) / n) / mx * H_; g.strokeStyle = '#3b2a1e'; g.lineWidth = 2; g.beginPath(); g.moveTo(cx, y - s); g.lineTo(cx, y + s); g.moveTo(cx - 8, y - s); g.lineTo(cx + 8, y - s); g.moveTo(cx - 8, y + s); g.lineTo(cx + 8, y + s); g.stroke(); } g.fillStyle = '#3b2a1e'; g.textAlign = 'center'; g.font = '800 19px system-ui,sans-serif'; g.fillText(n ? (p * 100).toFixed(1) + '%' : '―', cx, Y0 - H_ - 14); g.font = '700 12px system-ui,sans-serif'; g.fillText(a, cx, Y0 + 14); g.fillStyle = '#6b6257'; g.fillText(b, cx, Y0 + 32); }; g.textBaseline = 'middle'; bar(w * .27, e[0], e[1], ['#c9b48f', '#a88c62'], 'ぜんぶの回', `${nf(e[0])}回を数えた`); bar(w * .73, e[2], e[3], ['#3f8d80', '#23584f'], `はずれ${L.d}回以上のすぐ次`, `${nf(e[2])}回を数えた`); g.strokeStyle = '#b8392b'; g.setLineDash([5, 4]); g.lineWidth = 1.8; g.beginPath(); g.moveTo(8, Y0 - H_ / 2); g.lineTo(w - 8, Y0 - H_ / 2); g.stroke(); g.setLineDash([]); g.fillStyle = '#b8392b'; g.font = '700 11px system-ui,sans-serif'; g.textAlign = 'center'; g.fillText('10%', w / 2, Y0 - H_ / 2 - 9);
  if (R_ && k >= 1 && !R_.done) { R_.done = true; const j = L.g ? `<p class="sk-ans">あなたの予想「<b>${{ up: '当たりやすくなる', same: '変わらない', dn: '当たりにくくなる' }[L.g]}</b>」 → 数えたら <b>${pc(R_.h / R_.n, 1)}</b> と <b>${pc(R_.k / R_.m, 1)}</b>。ほとんど同じです。</p>` : ''; $('lbO').innerHTML = j + `<p>くじは、前の結果をおぼえていません。はずれが${L.d}回続くこと自体は ${pc(.9 ** L.d, 1)} の確率で起きますが、起きたあとの次の1回は、また 10% から始まります。</p>`; } return !R_ || k < 1; }
// ③ 100人が 1,000点から始め、1回に10点使う。1/10 で当たり、もどる点は 100×割合
function cSim(r, q) { const N = PC.CN, P_ = []; for (let i = 0; i < 100; i++) { const a = new Float32Array(201); let s = 1000; a[0] = s; for (let k = 1; k <= N; k++) { if (s >= 10) { s -= 10; if (q() < .1) s += r; } if (k % (N / 200) === 0) a[k / (N / 200)] = s; } P_.push(a); } return { r, P: P_ }; }
function cGo() { const L = LAB.c; L.run = cSim(L.r, rnd); L.t = 0; labDirty = true; }
$('lcR').oninput = e => { LAB.c.r = +e.target.value; $('lcRt').textContent = LAB.c.r + '%'; cGo(); }; $('lcRe').onclick = () => cGo();
function cDraw(dt) { const L = LAB.c, c = fit($('lcC')); if (!c || !L.run) return; const { x: g, w, h } = c, R_ = L.run; L.t += dt; const k = Math.min(1, L.t / (RM ? .1 : 3.6)), m = Math.max(1, Math.floor(k * 200)), X0 = 44, X1 = w - 10, Y0 = h - 26, Y1 = 10, ym = 2400, xx = i => X0 + i / 200 * (X1 - X0), yy = v => Y0 - v / ym * (Y0 - Y1); g.clearRect(0, 0, w, h); g.font = '700 11px system-ui,sans-serif'; g.textBaseline = 'middle'; for (const v of [0, 1000, 2000]) { g.strokeStyle = v === 1000 ? '#8a7c66' : '#e6dfd0'; g.lineWidth = v === 1000 ? 1.5 : 1; g.beginPath(); g.moveTo(X0, yy(v)); g.lineTo(X1, yy(v)); g.stroke(); g.fillStyle = '#6b6257'; g.textAlign = 'right'; g.fillText(v ? nf(v) + '点' : '0点', X0 - 4, yy(v)); } g.textAlign = 'center'; for (const v of [0, .25, .5, .75, 1]) g.fillText(nf(v * PC.CN) + '回', clamp(xx(v * 200), X0 + 10, X1 - 18), Y0 + 14);
  g.save(); g.beginPath(); g.rect(X0, Y1 - 8, X1 - X0 + 2, Y0 - Y1 + 10); g.clip(); let up = 0, ze = 0, av = 0; for (const a of R_.P) { const e = a[m]; if (e > 1000) up++; if (e < 10) ze++; av += e / 100; g.strokeStyle = e > 1000 ? 'rgba(47,109,98,.5)' : 'rgba(150,120,85,.34)'; g.lineWidth = 1.1; g.beginPath(); for (let i = 0; i <= m; i++) g.lineTo(xx(i), yy(a[i])); g.stroke(); } g.strokeStyle = '#fff'; g.lineWidth = 6; const avg = () => { g.beginPath(); for (let i = 0; i <= m; i += 2) { let s = 0; for (const a of R_.P) s += a[i]; g.lineTo(xx(i), yy(s / 100)); } g.stroke(); }; avg(); g.strokeStyle = '#b8392b'; g.lineWidth = 3; avg(); g.restore(); R_.up = up; R_.ze = ze; R_.av = av;
  $('lcU').textContent = up + '人'; $('lcZ').textContent = ze + '人'; $('lcA').textContent = nf(av) + '点'; if (k >= 1 && !R_.done) { R_.done = true; $('lcO').innerHTML = R_.r < 100 ? `もどる割合が <b>${R_.r}%</b> だと、1回ごとに平均 <b>${(10 - R_.r / 10).toFixed(1)}点</b>ずつ減ります。はじめのうちは増える人もいますが、回すほど下がる力が勝ち、<b>${nf(PC.CN)}回のあとに、はじめより多いのは100人中 ${up}人</b>でした。` : `<b>ちょうど100%</b>だと、平均は1,000点のまま。でも、ひとりずつは大きくばらつき、0点になった人は100人中 <b>${ze}人</b>でした。`; } return k < 1; }
// ④ 見てからおす
const ld = $('ldB'); let ldT = 0, ldS = 0; ld.addEventListener('pointerdown', e => { e.preventDefault(); const L = LAB.d; if (L.ph === 'idle' || L.ph === 'done') { if (L.ph === 'done') L.a = []; ldWait(); } else if (L.ph === 'wait') { clearTimeout(ldT); L.ph = 'idle'; ldIcon(null); ld.className = 'sk-re'; $('ldS').textContent = 'はやすぎ！ いちごが出てからだよ。おしてやりなおし'; } else if (L.ph === 'go') { L.a.push(e.timeStamp - ldS); if (L.a.length >= 5) { L.ph = 'done'; const s = L.a.slice().sort((x, y) => x - y)[2]; L.med = s; $('ldS').textContent = `まん中の記録 ${(s / 1000).toFixed(2)}秒（おすと、もう1度）`; ldOut(s); } else { $('ldS').textContent = `${(L.a[L.a.length - 1] / 1000).toFixed(2)}秒！ あと${5 - L.a.length}回`; L.ph = 'rest'; ldT = setTimeout(ldWait, 900); } } }); ld.addEventListener('contextmenu', e => e.preventDefault());
function ldIcon(id) { const c = $('ldC'); if (id) icon(c, id, 96); else c.getContext('2d').clearRect(0, 0, c.width, c.height); }
function ldWait() { const L = LAB.d; L.ph = 'wait'; ld.className = 'sk-re w'; ldIcon('kujira'); if (!L.a.length) $('ldS').textContent = 'いちごに かわったら、すぐおす'; ldT = setTimeout(() => { L.ph = 'go'; ldIcon('ichigo'); ld.className = 'sk-re g'; requestAnimationFrame(q => { ldS = q; }); ldS = performance.now(); }, 1100 + Math.random() * 1900); }
function ldOut(ms) { $('ldO').innerHTML = `<p class="sk-ans">見てからおすまで <b>${(ms / 1000).toFixed(2)}秒</b>。その間にも、リールの絵は進みます。</p><ul>${Object.values(PC.LV).map(l => `<li>${l.n}（1秒に${(1000 / l.ms).toFixed(1)}まい）：<b>${(ms / l.ms).toFixed(1)}まい</b> 進む</li>`).join('')}</ul><p>速くなるほど、「見えたらおす」では間に合いません。<b>同じ調子で回ってくるのをおぼえて、先におす</b>と止まります。</p>`; }
const LD = [aDraw, bDraw, cDraw, () => false]; let labDirty = true, lt = 0;
function setLab(i) { labI = i; document.querySelectorAll('[data-lab]').forEach(b => { b.classList.toggle('on', +b.dataset.lab === i); b.setAttribute('aria-pressed', +b.dataset.lab === i); }); for (let k = 0; k < 4; k++) $('lab' + k).hidden = k !== i; if (i === 2 && !LAB.c.run) cGo(); if (i !== 3) { clearTimeout(ldT); if (LAB.d.ph !== 'done') { LAB.d.ph = 'idle'; LAB.d.a = []; ld.className = 'sk-re'; } } labDirty = true; }
document.querySelectorAll('[data-lab]').forEach(b => b.onclick = () => setLab(+b.dataset.lab));
function loop2(now) { requestAnimationFrame(loop2); const dt = Math.min(.05, (now - lt) / 1000 || 0); lt = now; if (!labVis || document.hidden || !labDirty) return; const L = LAB['abc'[labI]]; if (!LD[labI](dt) || !L || !L.run) labDirty = false; }

// ---------- シェア・はじめ ----------
const shareText = () => { const b = Object.keys(PC.LV).filter(k => sv.best[k]).map(k => `${PC.LV[k].n} ${sv.best[k]}回`).join('・'); return (tot.n ? `からくりスロットを${nf(tot.n)}回まわしたら、そろった割合は${pc(tot.hit / tot.n)}（計算では${pc(P())}）。` : '「100回に1回の当たりを100回まわしたら当たる？」を、1,000人でためせます。') + (b ? `ねらって止める記録は ${b}。` : '') + '｜からくりスロット 確率シミュレーター'; };
const here = location.origin + location.pathname, fl = s => { const b = $('copyBtn'); b.textContent = s; setTimeout(() => b.textContent = '結果をコピー', 1600); }; $('shareBtn').addEventListener('click', () => window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(here) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener')); $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + here); fl('コピーしました'); } catch (e) { fl('コピーできませんでした'); } });
const bt0 = performance.now(); try { V = makeView(cv, mobile); } catch (e) { V = null; $('skNo').hidden = false; }
let lw = innerWidth, rz = 0; addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { if (Math.abs(innerWidth - lw) < 2) return; lw = innerWidth; size(); panel(); errDraw(); labDirty = true; }, 150); });
new IntersectionObserver(es => es.forEach(e => { if (e.target === cv) { vis = e.isIntersecting; dirty = 2; } else { labVis = e.isIntersecting; labDirty = true; } })).observe(cv); { const io = new IntersectionObserver(es => es.forEach(e => { labVis = e.isIntersecting; labDirty = true; })); io.observe($('skLab')); }
[0, 1].forEach(k => loadOwn(k, () => { paintStrips(mode === 'aim' ? A.st : strips); if (mode === 'make') { pal(); cells(); } }));
RL.forEach((r, i) => { r.pos = [1, 4, 9][i]; }); ownUI(); setMode('spin'); size(); view(); if (V) V.snapCam(); setLab(0); idleT = RM ? -1e9 : PC.DEMO - .9; requestAnimationFrame(frame); requestAnimationFrame(loop2);

const boot = Math.round(performance.now() - bt0); window.__t = { boot, PC, count, PRE, judge, aimBot, pAny, aSim, bSim, cSim, Rng, RL, A, S, V, LAB, sv, pull, doBulk, setMode, setLab, aimNew, aimStop, view, get spin() { return spin; }, get tot() { return tot; }, get strips() { return strips; }, get p() { return P(); }, get ms() { return +ft.toFixed(2); }, get ql() { return V && V.ql; }, get bulk() { return !!bulk; }, step, reset, set side(v) { side = v; view(); }, cam(o) { Object.assign(VIEW.spin, o); view(); },
  // ふつうに1回ずつ引いたときの割合（当たり・2つだけ）を、全部かぞえた答えとくらべる
  check(n) { const q = Rng(5); let h = 0, w = 0; for (let i = 0; i < n; i++) { const o = draw3(q); if (o.hit) h++; if (o.two) w++; } return { hit: h / n, calc: P(), two: w / n, calcTwo: CT.two / CT.all }; } };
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
    js = (PICS + VIEW + GAME + LAB).replace("__PC__", json.dumps(PC, ensure_ascii=False))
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
    <p class="sk-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead">{esc(LEAD)}</p>
    <p class="sk-note" style="font-weight:400">{NOTE}</p>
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
