# -*- coding: utf-8 -*-
"""自己複製シミュレーター（2026-12-03・リクエスト「自己複製シミュレーション」）
   モードA＝自分を作るロボット（単純にしたモデル）／モードB＝ラングトンのループ（1984年・8状態・フォン・ノイマン近傍）
   sims/jiko-fukusei/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_jiko_fukusei.py

   ラングトンのループのルール表（219行・CNESWC'・回転対称）と初期配置の出どころ:
     Golly の Rules/Langtons-Loops.rule と Patterns/Loops/Langtons-Loops.rle
     （元は H. Sayama 氏サイトの loops.java。C. G. Langton, Physica D 10 (1984) 135-144）
   検証（2026-12-03・Node で同じ表を実行）:
     ・初期配置は 86 セル。未定義の遷移は 0 回（わくのはしに届くまで）。
     ・151 世代目に、子ループ（右へ 11 マス）が初期配置と 1 マスもちがわず同じになる。その後も 151 世代ごと。
     ・文献（Wikipedia "Langton's loops" の表：86 cells / replication period 151）と一致。"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "jiko-fukusei"
NAME = "自己複製シミュレーター"
CAT = "ふしぎ・現象"
TITLE = "自己複製シミュレーター｜自分のコピーを作るロボットとラングトンのループ（セル・オートマトン）｜シミュラボ"
DESC = ("自分のコピーを作るものが増えていく様子を見るシミュレーター。材料を集めて自分と同じロボットを組み立てる「自分を作るロボット」と、"
        "1984年に発表された自己複製セル・オートマトン「ラングトンのループ」の2つを切りかえて動かせます。倍々の増え方と、材料や場所が足りなくなって頭打ちになる様子をグラフで確かめられます。")
OG_T = "自己複製シミュレーター 自分のコピーを作るロボットとラングトンのループ"
OG_D = "材料を集めて自分のコピーを組み立てるロボットと、本物の自己複製セル・オートマトン「ラングトンのループ」。倍々に増えて、やがて頭打ちになる様子を見る。"
H1 = "自己複製シミュレーター<br>自分のコピーを作るロボットとラングトンのループ"
LEAD = ("自分と同じものを自分で作ることを「自己複製」といいます。このページでは、材料を集めて自分のコピーを組み立てるロボットと、"
        "マス目の上で自分の形をコピーしていく「ラングトンのループ」を動かして、数が倍々に増えていく様子と、やがて頭打ちになる様子を見ることができます。")
NOTE = ("💌 このシミュレーターは、リクエスト「自己複製シミュレーション」から作りました。"
        "「自分を作るロボット」は、増え方のしくみを見るために単純にしたモデルで、本物のロボットや生き物の増え方を予測するものではありません。"
        "「ラングトンのループ」は、公開されているルール表をそのまま使っています。")

FAQ = [
    ("どうやって遊びますか？", "上のボタンで「🤖 自分を作るロボット」と「🔁 ラングトンのループ」を切りかえます。ロボットのモードでは、広場をタップすると材料をまいたり、新しいロボットを置いたりできます。下の「設定」で、材料のわき出す速さや寿命を変えると、増え方が変わります。ループのモードでは、速さを変えたり、1歩ずつ進めたり、拡大してマスの数字を見たりできます。"),
    ("なぜ、とちゅうから増えなくなるのですか？", "コピーを作るには材料がいります。ロボットが少ないうちは材料があまっているので、数は倍々に増えます。ロボットが増えると材料の取り合いになり、1秒間に作れるコピーの数は「わき出す材料の数 ÷ コピー1体に必要な数」までになります。こわれる数と新しくできる数がつり合ったところで、数はほぼ一定になります。"),
    ("「倍になる時間」とは何ですか？", "ロボットの数がはじめて2体、4体、8体、16体…になったときの時間をはかり、その間かくを表示しています。材料がたくさんあるあいだは、この時間がほぼ同じ長さになります。これが倍々（指数関数的）な増え方のしるしです。材料が足りなくなると、この時間が長くなっていきます。"),
    ("「コピーのまちがい（変異）」を大きくすると、どうなりますか？", "ときどき、歩く速さや体の大きさが親と少しちがうコピーができます。ちがいは子どもにも受けつがれます。長く動かすと、たくさんコピーを残せた性質のロボットの子孫が、広場に多くなっていきます。このページで何回か試したところ、少ない材料で作れる小さいロボットの子孫が増えることがよくありました。歩く速さは、回によって速くなったり、おそくなったりしました。ロボットの数が少ないときは、たまたま残った性質が広がることもあります。下の「平均の速さ」「コピーに必要な材料（平均）」の数字が、時間とともにどう動くかを見てください。"),
    ("ラングトンのループは、本物のルールですか？", "はい。1984年にクリストファー・ラングトンが発表したルール（1マスが8つの状態をとり、上下左右の4マスを見て次の状態が決まる）を、公開されているルール表（219行）のまま使っています。このページのプログラムで、最初の配置（86マス）から動かして、151世代目に子どものループが最初の形と1マスもちがわず同じになることを確かめてあります。"),
    ("ループのまん中のほうが暗い色になるのはなぜですか？", "まわりを別のループに囲まれると、うでをのばす場所がなくなり、中を回っていた信号が消えます。このページでは、信号が消えて止まったループを暗い色でぬっています。コピーを続けているのは、いつも外がわのループだけです。"),
]
REL = [("life", "🦠", "ライフゲーム"), ("shinka-sim", "🧬", "進化シミュレーター"),
       ("saibou-bunretsu", "🧫", "細胞分裂シミュレーター（体細胞分裂・減数分裂と受精）"),
       ("pcr-hou", "🧬", "PCR法のシミュレーター（熱変性・アニーリング・伸長とDNAの増え方）"),
       ("dna", "🧬", "DNA二重らせんシミュレーター")]

ARTICLE = """
<h2>自己複製（じこふくせい）とは</h2>
<p>自己複製とは、あるものが<b>自分と同じもの（コピー）を自分で作る</b>ことです。できあがったコピーも同じようにコピーを作るので、数は 1 → 2 → 4 → 8 … と<b>倍々</b>に増えていきます。生き物の細胞が分かれて増えるのも、自己複製のひとつです。</p>
<p>このページには、2つのモードがあります。1つは、しくみが分かりやすいように単純にした「自分を作るロボット」。もう1つは、研究の歴史にのこる本物の自己複製セル・オートマトン「ラングトンのループ」です。</p>

<h2>🤖「自分を作るロボット」のしくみ</h2>
<p>このモードは、増え方のしくみを見るために作った<b>単純なモデル</b>です。次の決まりで動いています。</p>
<ul>
<li>広場には、材料（部品）が決まった速さでわき出します。はじめから少し置いてあります。</li>
<li>ロボットは、近くの材料まで歩いて拾います。同じ材料をねらうロボットがもっと近くにいるときは、ゆずって別の材料をさがします。胸の黄色いメーターが、集めた材料の量です。</li>
<li>決まった数の材料がたまると、その場で止まり、となりに自分のコピーを下から順に組み立てます。</li>
<li>できあがったコピーは、すぐに同じことを始めます。親も、また材料を集めに行きます。</li>
<li>ロボットには寿命があり、時間がたつと止まって消えます。持っていた材料は広場にもどります。</li>
<li>体の色は世代をあらわします。最初の1体が第1世代、そのコピーが第2世代、そのまたコピーが第3世代です。</li>
<li>「コピーのまちがい（変異）」を0%より大きくすると、ときどき、歩く速さと体の大きさが親と少しちがうコピーができます。体が小さいロボットは少ない材料で作れますが、寿命が短くなります。速いロボットは材料のところへ早く着けますが、やはり寿命が短くなります（このモデルで、そう決めてあります）。</li>
</ul>

<h2>倍々の増え方と、材料の限界</h2>
<p>材料がたくさんあるあいだ、ロボットの数は同じくらいの時間ごとに2倍になります。2倍を10回くり返すと1,024倍、20回で約100万倍、30回で約10億倍です。倍々の増え方は、はじめはゆっくりに見えて、あとから急に大きくなります。</p>
<p>けれども、材料がわき出す速さには限りがあります。ロボットが増えると材料の取り合いになり、1秒間に作れるコピーの数は「<b>わき出す材料の数 ÷ コピー1体に必要な材料の数</b>」より多くはなりません。こわれる数と新しくできる数がつり合うと、数は増えなくなります。グラフでは、はじめに急に立ち上がり、やがて横ばいになる線として見えます。</p>
<p>横ばいになる数のめやすは「<b>わき出す速さ ÷ 必要な材料の数 × 寿命</b>」です。たとえば、1秒に4個・必要な材料4個・寿命約60秒なら、4 ÷ 4 × 60 ＝ 60体ほどになります（変異を0%にしてこのページで試すと、60体前後で落ち着きました）。</p>
<p>はじめは急に増え、やがてゆるやかになって、ある数に近づいていく。このような増え方をあらわす式（ロジスティック関数）は、フェルフルスト（Verhulst）が1838年からの論文で、人口の増え方のモデルとして発表しました。</p>

<h2>フォン・ノイマンの「自己増殖オートマトン」</h2>
<p>「機械は、自分と同じ機械を作れるのか」。この問いを、数学を使って本格的に考えたのが、ジョン・フォン・ノイマンです。1940年代に、コンピューターを使わずに設計しました。舞台は、スタニスワフ・ウラムが考えた「セル・オートマトン」（マス目の1つ1つが、まわりのマスを見て次の状態を決めるしくみ）で、1マスが29種類の状態をとります。</p>
<p>フォン・ノイマンの機械は、3つの部分からできています。<b>自分の設計図</b>、設計図を読んでそのとおりに組み立てる<b>万能の組み立て機</b>、設計図をそのまま写す<b>コピー機</b>です。設計図は「読んで組み立てる」ことと「そのまま写して子どもにわたす」ことの、2通りに使われます。</p>
<p>この考えは、DNAの構造が分かるよりも前に出されました。あとになって、設計図を読んで組み立てることは生き物の「翻訳」に、設計図をそのまま写すことは「DNAの複製」にあたることが分かりました。フォン・ノイマンの研究は、亡くなったあとにアーサー・バークスがまとめ、1966年に本（Theory of Self-Reproducing Automata）として出版されました。</p>

<h2>🔁 ラングトンのループ（1984年）</h2>
<p>フォン・ノイマンの機械はとても大きく、かんたんには動かせませんでした。1968年にエドガー・コッドが、状態の数を29から8にへらしたセル・オートマトンを作りました。そして1984年、クリストファー・ラングトンが、コッドのしくみをもとに、「どんなものでも作れる」という条件をはずして、<b>自分のコピーを作ることだけ</b>にしぼった小さな形を発表しました。これがラングトンのループです。</p>
<ul>
<li>1マスは<b>8つの状態</b>（0〜7）のどれかです。次の状態は、自分と上下左右の4マス（フォン・ノイマン近傍）で決まります。</li>
<li>最初の形は<b>86マス</b>です。「かべ」（状態2）にはさまれた通り道の中を、信号がぐるぐる回っています。</li>
<li>回っている信号が設計図です。「7・0」の信号は、通り道の先を1マスのばします。「4・0」の信号が2つ続くと、左に曲がります。</li>
<li>回っている信号は、輪とうでの分かれ道でコピーされて、うでの先へも送られます。うでは少しずつのび、左に3回曲がって輪を閉じます。輪が閉じると、親と子は切りはなされます。</li>
<li>最初のコピーができるまでは<b>151世代</b>です。このページのプログラムでも、151世代目に、子どものループが最初の形と1マスもちがわず同じになることを確かめました。</li>
<li>まわりを囲まれたループは、うでをのばせなくなって止まります。そのため、外がわだけがコピーを続け、内がわに止まったループがのこる、サンゴのような形に広がっていきます。</li>
</ul>
<p>ループの数は、はじめは 1 → 2 → 4 → 8 と倍々に増えますが、内がわのループが止まりはじめると、倍々ではなくなります。ロボットのモードでは「材料」が、ループのモードでは「場所」が、増え方の限界を決めています。下のグラフで、2つのモードの線の形をくらべてみてください。</p>
<p>このページでは、たて300マス×よこ300マスの中で動かしています。わくのはしに届いたら、そこで止めます（わくの外にはみ出すと、本来とちがう動きになるためです）。</p>

<h2>生き物とのつながり</h2>
<ul>
<li><b>細胞分裂</b>：生き物の体は細胞でできていて、細胞は分かれて増えます。1個が2個、2個が4個と、倍々に増えます（<a href="../saibou-bunretsu/">細胞分裂シミュレーター</a>）。</li>
<li><b>DNAの複製</b>：細胞が分かれる前には、設計図であるDNAがコピーされます。2本の鎖がほどけ、それぞれの鎖を手本にして新しい鎖が作られるので、できあがった2つのDNAは、どちらも「もとの鎖1本＋新しい鎖1本」になります（半保存的複製）。1958年に、メセルソンとスタールが大腸菌を使った実験で、このしくみを支持する結果を出しました。</li>
<li><b>大腸菌の増え方</b>：大腸菌は、条件がよければ20分ほどで1回分かれます。けれども、実際には栄養や場所が足りなくなるので、いつまでも倍々には増えません。ロボットの数が頭打ちになるのと同じです。</li>
<li><b>PCR法</b>：DNAの複製のしくみを利用して、試験管の中でDNAを倍々に増やす方法です（<a href="../pcr-hou/">PCR法のシミュレーター</a>）。</li>
<li><b>コピーのまちがいと進化</b>：生き物のコピーには、まれにまちがい（突然変異）が起きます。このちがいが子孫に受けつがれ、残りやすいものが増えていくことが、進化のもとになります（<a href="../shinka-sim/">進化シミュレーター</a>）。</li>
</ul>

<h2>ためしてみたいこと</h2>
<ul>
<li><b>そのまま1分ほど見る</b>：グラフが急に立ち上がり、やがて横ばいになります。「倍になるのにかかった時間」が、はじめはほぼ同じ長さで、あとから長くなることを確かめましょう。</li>
<li><b>材料のわき出す速さを半分・2倍にする</b>：横ばいになる高さが、どのくらい変わるでしょうか。</li>
<li><b>材料のわき出す速さを0にする</b>：広場の材料を使い切ると、新しいコピーが作れなくなり、ロボットはだんだんへっていきます。</li>
<li><b>コピーに必要な材料の数をふやす</b>：倍になる時間が長くなり、頭打ちの数も少なくなります。</li>
<li><b>横ばいになったところで、材料をたくさんまく</b>：数がいったん増え、まいた材料を使い切ると、またもとの数にもどっていきます。</li>
<li><b>ループを「ゆっくり」で拡大して見る</b>：マスの中の数字が見えます。黄色の「7」とピンクの「4」が、通り道を回りながら、うでの先へ送り出されていく様子を追ってみましょう。</li>
<li><b>ループを「1歩」ずつ進める</b>：151世代目の前後で、親と子がどのように切りはなされるかを見てみましょう。</li>
</ul>
"""

REFS = [
    "Langton, C. G. (1984) Self-reproduction in cellular automata. Physica D: Nonlinear Phenomena 10 (1–2), 135–144.（ラングトンのループ）",
    "Golly（セル・オートマトン用の公開ソフト）に付属する Langtons-Loops のルール表（219行）と初期配置。このページのループは、この表をそのまま使っています。<a href=\"https://sourceforge.net/p/golly/code/ci/master/tree/Rules/Langtons-Loops.rule\" rel=\"noopener\" target=\"_blank\">sourceforge.net/p/golly</a>",
    "von Neumann, J. (1966) Theory of Self-Reproducing Automata. Edited and completed by A. W. Burks. University of Illinois Press.（フォン・ノイマンの自己増殖オートマトン）",
    "Codd, E. F. (1968) Cellular Automata. Academic Press.（8状態のセル・オートマトン）",
    "Meselson, M. &amp; Stahl, F. W. (1958) The replication of DNA in Escherichia coli. Proceedings of the National Academy of Sciences 44 (7), 671–682.（DNAの半保存的複製）",
    "Wikipedia（英語版）「Langton's loops」「Von Neumann universal constructor」「Codd's cellular automaton」「Logistic function」「Escherichia coli」「Meselson–Stahl experiment」（年・状態の数・マスの数・世代数などの確認に使用。2026年12月3日に閲覧）",
]

# ---- ラングトンのループのルール表（Golly Rules/Langtons-Loops.rule の @TABLE・219行・書式 CNESWC'・rotate4） ----
LL_RULES = """
000000 000012 000020 000030 000050 000063 000071 000112 000122 000132 000212 000220
000230 000262 000272 000320 000525 000622 000722 001022 001120 002020 002030 002050
002125 002220 002322 005222 012321 012421 012525 012621 012721 012751 014221 014321
014421 014721 016251 017221 017255 017521 017621 017721 025271 100011 100061 100077
100111 100121 100211 100244 100277 100511 101011 101111 101244 101277 102026 102121
102211 102244 102263 102277 102327 102424 102626 102644 102677 102710 102727 105427
111121 111221 111244 111251 111261 111277 111522 112121 112221 112244 112251 112277
112321 112424 112621 112727 113221 122244 122277 122434 122547 123244 123277 124255
124267 125275 200012 200022 200042 200071 200122 200152 200212 200222 200232 200242
200250 200262 200272 200326 200423 200517 200522 200575 200722 201022 201122 201222
201422 201722 202022 202032 202052 202073 202122 202152 202212 202222 202272 202321
202422 202452 202520 202552 202622 202722 203122 203216 203226 203422 204222 205122
205212 205222 205521 205725 206222 206722 207122 207222 207422 207722 211222 211261
212222 212242 212262 212272 214222 215222 216222 217222 222272 222442 222462 222762
222772 300013 300022 300041 300076 300123 300421 300622 301021 301220 302511 401120
401220 401250 402120 402221 402326 402520 403221 500022 500215 500225 500232 500272
500520 502022 502122 502152 502220 502244 502722 512122 512220 512422 512722 600011
600021 602120 612125 612131 612225 700077 701120 701220 701250 702120 702221 702251
702321 702525 702720
"""
_rules = LL_RULES.split()
assert len(_rules) == 219 and all(len(r) == 6 and r.isdigit() for r in _rules), "ルール表は219行のはず"

STAGE = r"""
<style>
#resultPanel [hidden]{display:none!important}
.jf-tabs{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:10px}
.jf-tabs button{word-break:keep-all;line-height:1.35;border:1.5px solid var(--line);background:#fff;border-radius:12px;padding:11px 6px;font:inherit;font-size:14.5px;font-weight:800;cursor:pointer;color:var(--ink)}
.jf-tabs button.on{background:#4338ca;border-color:#4338ca;color:#fff}
#jfWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid var(--line);background:#eef2ff}
#jfWrap.dark{background:#0b1020;border-color:#0b1020}
#jf{display:block;width:100%;aspect-ratio:720/470;touch-action:pan-y;cursor:pointer}
#jf.jf-pan{touch-action:none;cursor:grab}
.jf-msg{position:absolute;left:50%;bottom:10px;transform:translateX(-50%);background:rgba(15,23,42,.88);color:#fff;font-size:12.5px;font-weight:700;border-radius:12px;padding:6px 14px;max-width:92%;width:max-content;text-align:center;pointer-events:none;opacity:0;transition:opacity .3s}
.jf-msg.show{opacity:1}
.jf-ctrl{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-top:10px}
.jf-seg{display:flex;flex-wrap:wrap;gap:6px}
.jf-seg button,.jf-b{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:13.5px;font-weight:800;cursor:pointer;color:var(--ink);white-space:nowrap}
.jf-seg button.on,.jf-b.on{background:#4338ca;border-color:#4338ca;color:#fff}
.jf-b.jf-main{background:#0f172a;border-color:#0f172a;color:#fff;min-width:96px}
.jf-b:disabled{opacity:.4;cursor:not-allowed}
.jf-lab{font-size:12.5px;color:var(--ink-2);font-weight:700}
.jf-sum{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;margin-top:12px}
.jf-sum div{background:#eef2ff;border-radius:12px;padding:10px 4px;text-align:center;min-width:0}
.jf-sum b{display:block;font-size:20px;color:#4338ca;font-variant-numeric:tabular-nums;white-space:nowrap}
.jf-sum b small{font-size:11.5px}
.jf-sum span{font-size:11.5px;color:var(--ink-2);font-weight:700}
.jf-note{font-size:13.5px;color:var(--ink);background:#eef2ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700}
#jfG{display:block;width:100%;height:150px;margin-top:10px}
.jf-glegend{font-size:12px;color:var(--ink-2);display:flex;gap:14px;flex-wrap:wrap}
.jf-glegend i{display:inline-block;width:18px;height:3px;vertical-align:3px;margin-right:4px;background:#4338ca}
.jf-glegend i.o{background:repeating-linear-gradient(90deg,#f97316 0 5px,transparent 5px 8px)}
.jf-glegend i.g{background:repeating-linear-gradient(90deg,#16a34a 0 5px,transparent 5px 8px)}
.jf-glegend i.v{width:2px;height:12px;vertical-align:-2px;background:#94a3b8}
.jf-hint{font-size:13px;color:var(--ink-2);margin:6px 0 0}
.jf-gens{display:flex;height:16px;border-radius:8px;overflow:hidden;margin-top:10px;background:#e2e8f0}
.jf-gens i{display:block;min-width:2px}
.jf-cols{display:grid;grid-template-columns:1fr 1fr;gap:6px 22px}
.jf-states{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:6px 18px;font-size:13.5px}
.jf-states i{display:inline-block;width:14px;height:14px;border-radius:3px;vertical-align:-2px;margin-right:6px;border:1px solid rgba(0,0,0,.15)}
@media (max-width:640px){.jf-sum{grid-template-columns:repeat(3,1fr)}.jf-cols,.jf-states{grid-template-columns:1fr}.jf-tabs button{font-size:13px;padding:10px 4px}.jf-seg button,.jf-b{padding:8px 11px;font-size:13px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <div class="jf-tabs" id="jfTabs">
      <button type="button" data-m="A" class="on">🤖 自分を作る<wbr>ロボット</button>
      <button type="button" data-m="B">🔁 ラングトンの<wbr>ループ</button>
    </div>
    <div id="jfWrap">
      <canvas id="jf" aria-label="自己複製の様子をえがいた絵"></canvas>
      <div class="jf-msg" id="jfMsg"></div>
    </div>
    <div class="jf-ctrl">
      <button type="button" id="jfPlay" class="jf-b jf-main">⏸ 止める</button>
      <button type="button" id="jfStep" class="jf-b" hidden>⏭ 1歩</button>
      <div class="jf-seg" id="jfSpeed"></div>
      <button type="button" id="jfReset" class="jf-b">↺ はじめから</button>
    </div>
    <div class="jf-ctrl" id="jfToolRow">
      <span class="jf-lab">広場をタップすると：</span>
      <div class="jf-seg" id="jfTool"><button type="button" data-v="part" class="on">🔩 材料をまく</button><button type="button" data-v="robot">🤖 ロボットを置く</button></div>
    </div>
    <div class="jf-ctrl" id="jfZoomRow" hidden>
      <span class="jf-lab">拡大：</span>
      <button type="button" id="jfZoomOut" class="jf-b" aria-label="縮小する">－</button>
      <button type="button" id="jfZoomIn" class="jf-b" aria-label="拡大する">＋</button>
      <button type="button" id="jfFit" class="jf-b on">🔍 全体を見る</button>
      <span class="jf-lab">拡大したあとは、ドラッグで動かせます</span>
    </div>

    <div class="jf-sum">
      <div><b id="jfS0">1</b><span id="jfL0"></span></div>
      <div><b id="jfS1">1</b><span id="jfL1"></span></div>
      <div><b id="jfS2">—</b><span id="jfL2"></span></div>
      <div><b id="jfS3">0</b><span id="jfL3"></span></div>
      <div><b id="jfS4">0</b><span id="jfL4"></span></div>
    </div>
    <p class="jf-note" id="jfNote"></p>
    <canvas id="jfG" aria-label="数の変化のグラフ"></canvas>
    <div class="jf-glegend" id="jfLeg"></div>
    <p class="jf-hint" id="jfDbl"></p>
    <div id="jfGenBox">
      <div class="jf-gens" id="jfGens" aria-label="世代ごとのロボットの数"></div>
      <p class="jf-hint" style="margin-top:4px">世代ごとの数（左が古い世代。色はロボットの体の色と同じです）</p>
    </div>
    <p class="jf-hint" id="jfSub"></p>

    <div id="jfSetA">
      <h2 style="margin:20px 0 10px;font-size:18px;">設定（いつでも変えられます）</h2>
      <div class="jf-cols">
        <div class="field"><label>🔩 材料のわき出す速さ <span class="hint">（<b id="vRate"></b>）</span></label><input type="range" id="kRate" min="0" max="10" step="0.5" value="4"></div>
        <div class="field"><label>📦 コピーに必要な材料の数 <span class="hint">（<b id="vNeed"></b>）</span></label><input type="range" id="kNeed" min="2" max="10" step="1" value="4"></div>
        <div class="field"><label>🎲 コピーのまちがい（変異） <span class="hint">（<b id="vMut"></b>）</span></label><input type="range" id="kMut" min="0" max="50" step="5" value="10"></div>
        <div class="field"><label>🔋 寿命 <span class="hint">（<b id="vLife"></b>）</span></label><input type="range" id="kLife" min="20" max="120" step="5" value="60"></div>
      </div>
    </div>
    <div id="jfSetB" hidden>
      <h2 style="margin:20px 0 10px;font-size:18px;">色と数字の見方</h2>
      <ul class="jf-states">
        <li><i style="background:#6366f1"></i><b>2</b>：かべ（通り道をはさむ「さや」）</li>
        <li><i style="background:#38bdf8"></i><b>1</b>：信号の通り道</li>
        <li><i style="background:#fde047"></i><b>7</b>：「7・0」で、先を1マスのばす信号</li>
        <li><i style="background:#f472b6"></i><b>4</b>：「4・0」が2つ続くと、左に曲がる信号</li>
        <li><i style="background:#34d399"></i><i style="background:#fb923c"></i><i style="background:#f8fafc"></i><b>3・5・6</b>：工事のとちゅうに、一時的にあらわれるしるし</li>
        <li><i style="background:#3a4468"></i>暗い色：信号が消えて止まったループ</li>
      </ul>
      <p class="jf-hint">大きく拡大すると、マスの中に状態の数字（0〜7）が出ます。最初の形は86マス、ルールは219行です。</p>
    </div>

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
  const $ = id => document.getElementById(id);
  const cv = $('jf'), ctx = cv.getContext('2d'), gc = $('jfG'), gx = gc.getContext('2d');
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const TAU = Math.PI * 2;
  const angDiff = (t, a) => { let d = t - a; while (d > Math.PI) d -= TAU; while (d < -Math.PI) d += TAU; return d; };
  function mulberry(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  let seed = (Math.random() * 1e9) | 0, rnd = mulberry(seed);
  const gauss = () => (rnd() + rnd() + rnd() + rnd() - 2) * 1.732;
  const vr = Math.random;                       // 見た目だけに使う乱数
  function rr(c, x, y, w, h, r) { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
  function nice(v) { const p = Math.pow(10, Math.floor(Math.log10(Math.max(1, v)))), f = v / p; return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * p; }

  let mode = 'A', playing = true;
  const SPEEDS = { A: [1, 2, 4, 8], B: [5, 30, 120, 480] };
  const SPLAB = { A: ['×1', '×2', '×4', '×8'], B: ['ゆっくり', 'ふつう', 'はやい', '最速'] };
  const spIdx = { A: 0, B: 1 };

  // ---------- 画面の大きさ ----------
  let dpr = 1, CW = 600, CH = 400, WW = 720, WH = 470, SC = 1, bgA = null;
  function pickWorld() { const w = cv.clientWidth || 600; if (w < 520) { WW = 460; WH = 500; } else { WW = 720; WH = 470; } cv.style.aspectRatio = WW + ' / ' + WH; }
  function size() {
    const w = cv.clientWidth || 600; dpr = Math.min(2, window.devicePixelRatio || 1);
    const W = Math.round(w * dpr), Hh = Math.round(w * WH / WW * dpr);
    if (cv.width !== W || cv.height !== Hh) { cv.width = W; cv.height = Hh; bgA = null; }
    CW = W; CH = Hh; SC = W / WW;
    const gw = gc.clientWidth || 600, GW = Math.round(gw * dpr), GH = Math.round(150 * dpr);
    if (gc.width !== GW || gc.height !== GH) { gc.width = GW; gc.height = GH; }
  }
  function flash(s) { const el = $('jfMsg'); el.textContent = s; el.classList.add('show'); clearTimeout(flash.t); flash.t = setTimeout(() => el.classList.remove('show'), 2600); }

  // =====================================================================
  //  モードA：自分を作るロボット（単純にしたモデル）
  // =====================================================================
  const cfg = { rate: 4, need: 4, mut: 10, life: 60 };
  const CAP_R = 160, CAP_P = 420, YMIN = 40;
  let A = null, tool = 'part';
  const genHue = g => (205 + (g - 1) * 47) % 360;
  const vis = sz => 1 + (sz - 1) * .42;                       // 体の大きさ（見た目）
  const needOf = r => Math.max(1, Math.round(cfg.need * r.sz)); // コピーに必要な材料
  const lifeOf = r => cfg.life * r.lifeK;
  const aliveN = () => { let n = 0; for (const r of A.robots) if (r.st !== 'dead') n++; return n; };
  function fx(o) { if (A.fx.length < 700) A.fx.push(o); }
  function burst(x, y, hue, n) { for (let i = 0; i < n; i++) { const a = vr() * TAU, v = 40 + vr() * 90; fx({ ty: 'star', x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 60, g: 240, life: .6 + vr() * .5, max: 1.1, hue: hue + (vr() - .5) * 50, s: 1.6 + vr() * 1.8 }); } }

  function addPart(x, y, o) {
    if (A.parts.length >= CAP_P) return null;
    const p = { x: clamp(x, 10, WW - 10), y: clamp(y, YMIN + 2, WH - 8), k: (vr() * 3) | 0, b: A.t, gone: false, fd: 0, sx: 0, sy: 0, ch: null };
    if (o) Object.assign(p, o);
    A.parts.push(p); return p;
  }
  function addRobot(x, y, gen, sp, sz, mut) {
    const r = { id: A.nid++, x: clamp(x, 14, WW - 14), y: clamp(y, YMIN, WH - 6), a: rnd() * TAU, wa: rnd() * TAU, gen, sp, sz, mut: !!mut, c: 0, st: 'seek', tgt: null, seekT: rnd() * .1, age: 0,
      lifeK: (.5 + .5 * sz) / (.5 + .5 * sp) * (.85 + .3 * rnd()), walk: vr() * 6, moving: false, blink: 1 + vr() * 3, hop: 0, pt: 0, pk: null, b: null, kids: 0, dt: 0, bt: 0, face: 1, flash: 0, rx: 0, ry: 0 };
    A.robots.push(r); if (gen > A.maxGen) A.maxGen = gen; return r;
  }
  function resetA() {
    rnd = mulberry(seed); pickWorld(); size();
    A = { t: 0, robots: [], parts: [], fx: [], hist: [], hdt: .25, hT: 0, acc: 0, sim: 0, nid: 1, born: 0, died: 0, muts: 0, placed: 0, dbl: [], nextPow: 2, lastDblT: 0, maxGen: 1, peak: 1, full: false, extinct: false, dirty: false };
    const n0 = Math.round(WW * WH / 3600);
    for (let i = 0; i < n0; i++) addPart(12 + rnd() * (WW - 24), YMIN + 4 + rnd() * (WH - YMIN - 14), { b: -9 });
    addRobot(WW / 2, WH / 2 + 10, 1, 1, 1, false);
    A.hist.push([0, 1, A.parts.length]);
  }
  function nearest(r) {
    let best = null, bd = 125 * 125;
    for (const p of A.parts) {
      if (p.gone || A.t - p.b < (p.fd || .3)) continue; const dx = p.x - r.x, dy = p.y - r.y, d = dx * dx + dy * dy; if (d >= bd) continue;
      const o = p.ch;   // もっと近くに、同じ材料をねらっているロボットがいたら、ゆずる
      if (o && o !== r && o.tgt === p && o.st === 'seek') { const ex = p.x - o.x, ey = p.y - o.y; if (ex * ex + ey * ey < d) continue; }
      bd = d; best = p;
    }
    if (best) best.ch = r;
    return best;
  }
  function onCount(n) {
    if (n > A.peak) A.peak = n;
    while (n >= A.nextPow) { const d = A.t - A.lastDblT; A.dbl.push([A.nextPow, A.t, d]); A.lastDblT = A.t; flash(`${A.nextPow}体になりました（倍になるのに ${d.toFixed(1)}秒）`); A.nextPow *= 2; }
  }
  function startBuild(r) {
    let side = rnd() < .5 ? -1 : 1; const off = 25;
    if (r.x + side * off < 16 || r.x + side * off > WW - 16) side = -side;
    let sp = r.sp, sz = r.sz, mut = false;
    if (rnd() * 100 < cfg.mut) { mut = true; sp = clamp(sp * Math.exp(gauss() * .15), .5, 2.2); sz = clamp(sz * Math.exp(gauss() * .15), .5, 1.8); }
    const need = needOf(r);
    r.b = { t: 0, dur: 1.2 + .45 * need, x: r.x + side * off, y: clamp(r.y + (rnd() - .5) * 8, YMIN, WH - 6), sp, sz, mut, need };
    r.st = 'build'; r.face = side; r.tgt = null;
  }
  function finish(r) {
    const b = r.b; r.b = null; r.st = 'seek'; r.c = Math.max(0, r.c - b.need); r.kids++;
    const ch = addRobot(b.x, b.y, r.gen + 1, b.sp, b.sz, b.mut); ch.st = 'boot'; ch.bt = .55; ch.hop = .55; ch.face = -r.face;
    A.born++; if (b.mut) A.muts++;
    const hue = genHue(ch.gen), n = aliveN();
    fx({ ty: 'ring', x: b.x, y: b.y - 14, r0: 6, r1: 36, life: .55, max: .55, hue });
    burst(b.x, b.y - 16, hue, n > 60 ? 5 : 9);
    if (n <= 10) fx({ ty: 'text', x: b.x, y: b.y - 44, vy: -16, life: 1.3, max: 1.3, s: 'コピー完成！' });
    else if (b.mut && n <= 60) fx({ ty: 'text', x: b.x, y: b.y - 44, vy: -16, life: 1.1, max: 1.1, s: '変異' });
    onCount(n);
  }
  function kill(r) {
    if (r.st === 'pick') r.c++;
    r.st = 'dead'; r.dt = 0; r.tgt = null; r.b = null; r.pk = null; A.died++;
    for (let i = 0; i < r.c; i++) { const a = rnd() * TAU, d = 10 + rnd() * 22; addPart(r.x + Math.cos(a) * d, r.y + Math.sin(a) * d * .6, { fd: .45, sx: r.x, sy: r.y - 10 }); }
    r.c = 0;
    for (let i = 0; i < 5; i++) fx({ ty: 'smoke', x: r.x + (vr() - .5) * 10, y: r.y - 14 - vr() * 10, vx: (vr() - .5) * 14, vy: -18 - vr() * 16, g: 0, life: .9 + vr() * .5, max: 1.4, s: 3 + vr() * 3 });
  }
  function tickA(dt) {
    A.t += dt;
    A.acc += cfg.rate * dt;
    while (A.acc >= 1) { A.acc -= 1; const p = addPart(12 + rnd() * (WW - 24), YMIN + 4 + rnd() * (WH - YMIN - 14)); if (p) fx({ ty: 'glint', x: p.x, y: p.y - 5, vx: 0, vy: 0, g: 0, life: .4, max: .4 }); }
    const R = A.robots;
    let n = 0, building = 0;
    for (const r of R) { if (r.st !== 'dead') n++; if (r.st === 'build') building++; }
    A.full = false;
    for (let i = 0, len = R.length; i < len; i++) {
      const r = R[i];
      r.blink -= dt; if (r.blink < -.12) r.blink = 1.2 + vr() * 3.5;
      if (r.hop > 0) r.hop = Math.max(0, r.hop - dt);
      if (r.flash > 0) r.flash = Math.max(0, r.flash - dt);
      r.moving = false;
      if (r.st === 'dead') { r.dt += dt; continue; }
      r.age += dt;
      if (r.age > lifeOf(r)) { if (r.st === 'build') building--; kill(r); n--; continue; }
      if (r.st === 'boot') { r.bt -= dt; if (r.bt <= 0) r.st = 'seek'; continue; }
      if (r.st === 'build') {
        const b = r.b; b.t += dt; r.walk += dt * 6;
        if (vr() < dt * 34) { const k = vis(b.sz), Hh = (5 + 2.2 * b.sp + 29) * k, p = b.t / b.dur; fx({ ty: 'spark', x: b.x + Math.sin(A.t * 23 + r.id) * 8 * k, y: b.y - Hh * p, vx: (vr() - .5) * 130, vy: -20 - vr() * 90, g: 320, life: .2 + vr() * .25, max: .45 }); }
        if (b.t >= b.dur) { finish(r); building--; n++; }
        continue;
      }
      if (r.st === 'pick') { r.pt -= dt; if (r.pt <= 0) { r.c++; r.pk = null; r.flash = .22; r.st = 'seek'; } continue; }
      const need = needOf(r);
      if (r.c >= need) { if (n + building < CAP_R) { startBuild(r); building++; continue; } A.full = true; }
      if (r.tgt && r.tgt.gone) r.tgt = null;
      if (r.c < need) { r.seekT -= dt; if (r.seekT <= 0) { r.seekT = .15 + rnd() * .1; r.tgt = nearest(r); } } else r.tgt = null;
      let v = 62 * r.sp;
      if (r.tgt) {
        const dx = r.tgt.x - r.x, dy = r.tgt.y - r.y, d = Math.hypot(dx, dy);
        if (d < 5) { const p = r.tgt; p.gone = true; A.dirty = true; r.tgt = null; r.st = 'pick'; r.pt = .22; r.pk = { x: p.x, y: p.y, k: p.k }; continue; }
        r.a = Math.atan2(dy, dx); if (d < v * dt) v = d / dt;
      } else {
        r.wa += (rnd() - .5) * 5 * dt;
        if (r.rx * r.rx + r.ry * r.ry > .0009) r.wa += angDiff(Math.atan2(r.ry, r.rx), r.wa) * Math.min(1, 3 * dt);   // こみ合った所からはなれる
        if (r.x < 34 && Math.cos(r.wa) < 0) r.wa = Math.PI - r.wa;
        if (r.x > WW - 34 && Math.cos(r.wa) > 0) r.wa = Math.PI - r.wa;
        if (r.y < YMIN + 14 && Math.sin(r.wa) < 0) r.wa = -r.wa;
        if (r.y > WH - 22 && Math.sin(r.wa) > 0) r.wa = -r.wa;
        r.a += angDiff(r.wa, r.a) * Math.min(1, 5 * dt); v *= .7;
      }
      r.x = clamp(r.x + Math.cos(r.a) * v * dt, 14, WW - 14); r.y = clamp(r.y + Math.sin(r.a) * v * dt, YMIN, WH - 6);
      if (Math.abs(Math.cos(r.a)) > .25) r.face = Math.cos(r.a) > 0 ? 1 : -1;
      r.walk += dt * (7 + 6 * r.sp) * (r.tgt ? 1 : .6); r.moving = true;
    }
    // 重なりすぎないように、少し押し合う
    for (const r of R) { r.rx = 0; r.ry = 0; }
    for (let i = 0; i < R.length; i++) {
      const a = R[i]; if (a.st === 'dead') continue;
      for (let j = i + 1; j < R.length; j++) {
        const b = R[j]; if (b.st === 'dead') continue;
        const dx = b.x - a.x, dy = (b.y - a.y) * 1.6, d2 = dx * dx + dy * dy;
        if (d2 < 2300 && d2 > .01) { const iv = 1 / d2; a.rx -= dx * iv; a.ry -= dy * iv; b.rx += dx * iv; b.ry += dy * iv; }
        if (d2 < 196 && d2 > .01) {
          const d = Math.sqrt(d2), push = (14 - d) * .5 * Math.min(1, 6 * dt), ux = dx / d, uy = dy / d / 1.6;
          const fa = (a.st === 'seek') ? 1 : 0, fb = (b.st === 'seek') ? 1 : 0;
          a.x -= ux * push * fa; a.y -= uy * push * fa; b.x += ux * push * fb; b.y += uy * push * fb;
        }
      }
    }
    for (const r of R) { if (r.st === 'seek') { r.x = clamp(r.x, 14, WW - 14); r.y = clamp(r.y, YMIN, WH - 6); } }
    // 演出
    const F = A.fx;
    for (let i = F.length - 1; i >= 0; i--) { const f = F[i]; f.life -= dt; if (f.life <= 0) { F[i] = F[F.length - 1]; F.pop(); continue; } if (f.vx !== undefined) { f.x += f.vx * dt; f.y += (f.vy || 0) * dt; if (f.g) f.vy += f.g * dt; } }
    // かたづけ
    if (A.dirty) { A.parts = A.parts.filter(p => !p.gone); A.dirty = false; }
    let dead = false; for (const r of R) if (r.st === 'dead' && r.dt > 1.7) { dead = true; break; }
    if (dead) A.robots = R.filter(r => !(r.st === 'dead' && r.dt > 1.7));
    if (n === 0 && !A.extinct) { A.extinct = true; flash('ロボットがいなくなりました。「🤖 ロボットを置く」で、また始められます'); setTool('robot'); }
    A.hT += dt;
    if (A.hT >= A.hdt) { A.hT -= A.hdt; A.hist.push([A.t, n, A.parts.length]); if (A.hist.length > 1400) { A.hist = A.hist.filter((q, i) => i % 2 === 0); A.hdt *= 2; } }
  }
  function scatter(x, y) {
    let k = 0;
    for (let i = 0; i < 8; i++) { const a = vr() * TAU, d = 8 + vr() * 34; if (addPart(x + Math.cos(a) * d, y + Math.sin(a) * d * .7, { fd: .4, sx: x, sy: y })) k++; }
    if (!k) { flash('広場の材料がいっぱいです'); return; }
    fx({ ty: 'ring', x, y, r0: 4, r1: 30, life: .4, max: .4, hue: 40 });
  }
  function place(x, y) {
    if (aliveN() >= CAP_R) { flash(`広場がいっぱいです（上限${CAP_R}体）`); return; }
    const r = addRobot(x, y, 1, 1, 1, false); r.st = 'boot'; r.bt = .5; r.hop = .55; A.placed++; A.extinct = false;
    fx({ ty: 'ring', x: r.x, y: r.y - 14, r0: 6, r1: 34, life: .5, max: .5, hue: genHue(1) });
    onCount(aliveN());
  }

  // ---------- モードAの絵 ----------
  const PPATH = (() => {
    const gear = new Path2D(); for (let i = 0; i < 16; i++) { const a = i / 16 * TAU, rad = (i % 2 ? 4.6 : 3.3); const a2 = a + TAU / 32; gear.lineTo(Math.cos(a) * rad, Math.sin(a) * rad); gear.lineTo(Math.cos(a2) * rad, Math.sin(a2) * rad); } gear.closePath(); gear.moveTo(1.4, 0); gear.arc(0, 0, 1.4, 0, TAU, true);
    const nut = new Path2D(); for (let i = 0; i < 6; i++) { const a = i / 6 * TAU; nut.lineTo(Math.cos(a) * 4.4, Math.sin(a) * 4.4); } nut.closePath(); nut.moveTo(1.7, 0); nut.arc(0, 0, 1.7, 0, TAU, true);
    const chip = new Path2D(); chip.rect(-3.6, -3.6, 7.2, 7.2); chip.rect(-5, -2.2, 1.4, 1.2); chip.rect(-5, 1, 1.4, 1.2); chip.rect(3.6, -2.2, 1.4, 1.2); chip.rect(3.6, 1, 1.4, 1.2);
    return [gear, nut, chip];
  })();
  const PCOL = ['#64748b', '#f59e0b', '#0d9488'];
  function makeBgA() {
    bgA = document.createElement('canvas'); bgA.width = CW; bgA.height = CH; const c = bgA.getContext('2d');
    const g = c.createLinearGradient(0, 0, 0, CH); g.addColorStop(0, '#f1f5ff'); g.addColorStop(1, '#e0e7ff'); c.fillStyle = g; c.fillRect(0, 0, CW, CH);
    c.fillStyle = 'rgba(99,102,241,.16)';
    for (let y = 16; y < WH; y += 24) for (let x = 14 + ((y / 24) % 2) * 12; x < WW; x += 24) { c.beginPath(); c.arc(x * SC, y * SC, 1.1 * SC, 0, TAU); c.fill(); }
    c.strokeStyle = 'rgba(99,102,241,.22)'; c.lineWidth = 2 * SC; rr(c, 5 * SC, (YMIN - 12) * SC, (WW - 10) * SC, (WH - YMIN + 8) * SC, 12 * SC); c.stroke();
  }
  function partPos(p, t) {
    let x = p.x, y = p.y, s = 1, lift = 0; const age = t - p.b;
    if (p.fd) { if (age < p.fd) { const u = Math.max(0, age / p.fd), e = 1 - (1 - u) * (1 - u); x = p.sx + (p.x - p.sx) * e; y = p.sy + (p.y - p.sy) * e; lift = Math.sin(u * Math.PI) * 24; } }
    else if (age < .35) { const u = Math.max(0, age / .35); s = u < .7 ? u / .7 * 1.3 : 1.3 - (u - .7) / .3 * .3; lift = Math.sin(u * Math.PI) * 6; }
    return [x, y, s, lift];
  }
  function drawBot(c, o) {
    const k = o.k, L = 5 + 2.2 * o.sp;
    const sw = o.moving ? Math.sin(o.walk) * 3.2 : 0, bob = o.moving ? Math.abs(Math.cos(o.walk)) * 1.3 : 0;
    c.save(); c.translate(o.x, o.y); if (o.fall) c.rotate(o.fall * o.face * 1.45); c.scale(k, k);
    const sat = o.gray ? 8 : 72;
    c.strokeStyle = '#334155'; c.lineWidth = 2.6; c.lineCap = 'round';
    c.beginPath(); c.moveTo(-3.6, -L - bob); c.lineTo(-3.6 + sw, 0); c.moveTo(3.6, -L - bob); c.lineTo(3.6 - sw, 0); c.stroke();
    const by = -L - 13 - bob;
    c.strokeStyle = `hsl(${o.hue},${sat * .6}%,36%)`; c.lineWidth = 2.4; c.beginPath();
    if (o.arm === 'work') { c.moveTo(o.face * 7, by + 5); c.lineTo(o.face * 14, by + 4 + Math.sin(o.walk * 3) * 1.6); c.moveTo(-o.face * 7, by + 5); c.lineTo(-o.face * 10, by + 10); }
    else if (o.arm === 'pick') { c.moveTo(o.face * 7, by + 5); c.lineTo(o.face * 11, by + 14); c.moveTo(-o.face * 7, by + 5); c.lineTo(-o.face * 10, by + 10); }
    else { c.moveTo(-8, by + 4); c.lineTo(-10.5, by + 10 - sw * .5); c.moveTo(8, by + 4); c.lineTo(10.5, by + 10 + sw * .5); }
    c.stroke();
    rr(c, -8, by, 16, 13.5, 4); c.fillStyle = `hsl(${o.hue},${sat}%,${o.flash ? 74 : 54}%)`; c.fill(); c.strokeStyle = `hsl(${o.hue},${sat}%,32%)`; c.lineWidth = 1.2; c.stroke();
    c.fillStyle = 'rgba(15,23,42,.55)'; c.fillRect(-4.5, by + 3, 9, 7.5);
    if (o.fill > 0) { c.fillStyle = '#fde047'; const h = 7.5 * Math.min(1, o.fill); c.fillRect(-4.5, by + 10.5 - h, 9, h); }
    const hy = by - 9.5;
    rr(c, -6.8, hy, 13.6, 9.5, 3.6); c.fillStyle = `hsl(${o.hue},${sat}%,69%)`; c.fill(); c.stroke();
    const ex = o.face * 1.2;
    if (o.gray) { c.strokeStyle = '#334155'; c.lineWidth = 1; c.beginPath(); for (const sx of [-2.8, 2.8]) { c.moveTo(sx - 1.2 + ex, hy + 3.4); c.lineTo(sx + 1.2 + ex, hy + 5.8); c.moveTo(sx + 1.2 + ex, hy + 3.4); c.lineTo(sx - 1.2 + ex, hy + 5.8); } c.stroke(); }
    else if (o.blink < 0) { c.strokeStyle = '#0f172a'; c.lineWidth = 1.1; c.beginPath(); c.moveTo(-4 + ex, hy + 4.8); c.lineTo(-1.6 + ex, hy + 4.8); c.moveTo(1.6 + ex, hy + 4.8); c.lineTo(4 + ex, hy + 4.8); c.stroke(); }
    else {
      c.fillStyle = '#fff'; c.beginPath(); c.arc(-2.8 + ex, hy + 4.6, 2, 0, TAU); c.moveTo(4.8 + ex, hy + 4.6); c.arc(2.8 + ex, hy + 4.6, 2, 0, TAU); c.fill();
      c.fillStyle = '#0f172a'; c.beginPath(); c.arc(-2.8 + ex * 1.6, hy + 4.7, 1, 0, TAU); c.moveTo(3.8 + ex * 1.6, hy + 4.7); c.arc(2.8 + ex * 1.6, hy + 4.7, 1, 0, TAU); c.fill();
    }
    c.strokeStyle = '#334155'; c.lineWidth = 1.2; c.beginPath(); c.moveTo(0, hy); c.lineTo(0, hy - 4); c.stroke();
    c.fillStyle = o.ant; c.beginPath(); c.arc(0, hy - 5.2, 2, 0, TAU); c.fill();
    c.restore();
  }
  function drawSite(c, r) {
    const b = r.b, p = clamp(b.t / b.dur, 0, 1), k = vis(b.sz), hue = genHue(r.gen + 1), L = 5 + 2.2 * b.sp, Hh = (L + 29) * k;
    const o = { x: b.x, y: b.y, k, sp: b.sp, hue, face: -r.face, walk: 0, moving: false, fill: 0, blink: -1, arm: 'none', ant: '#94a3b8' };
    c.fillStyle = 'rgba(15,23,42,.12)'; c.beginPath(); c.ellipse(b.x, b.y + 1, 9 * k, 3 * k, 0, 0, TAU); c.fill();
    c.globalAlpha = .2; drawBot(c, o); c.globalAlpha = 1;
    c.save(); c.beginPath(); c.rect(b.x - 18 * k, b.y - Hh * p, 36 * k, Hh * p + 3); c.clip(); drawBot(c, o); c.restore();
    const wy = b.y - Hh * p, wx = b.x + Math.sin(A.t * 23 + r.id) * 8 * k;
    c.strokeStyle = 'rgba(253,224,71,.95)'; c.lineWidth = 1.6; c.beginPath(); c.moveTo(b.x - 10 * k, wy); c.lineTo(b.x + 10 * k, wy); c.stroke();
    const kk = vis(r.sz), Lr = 5 + 2.2 * r.sp, ax = r.x + r.face * 14 * kk, ay = r.y - (Lr + 9) * kk;
    c.strokeStyle = 'rgba(56,189,248,.8)'; c.lineWidth = 1.3; c.beginPath(); c.moveTo(ax, ay); c.lineTo(wx, wy); c.stroke();
    c.fillStyle = 'rgba(253,224,71,.35)'; c.beginPath(); c.arc(wx, wy, 6 + Math.sin(A.t * 40) * 1.5, 0, TAU); c.fill();
    c.fillStyle = '#fff'; c.beginPath(); c.arc(wx, wy, 2.3, 0, TAU); c.fill();
    const bw = 28, bx = b.x - bw / 2, byy = b.y - Hh - 9;
    c.fillStyle = 'rgba(15,23,42,.78)'; rr(c, bx - 1.5, byy - 1.5, bw + 3, 7, 3.5); c.fill();
    c.fillStyle = '#4ade80'; rr(c, bx, byy, Math.max(4, bw * p), 4, 2); c.fill();
  }
  function hud(c, s, dark) {
    c.setTransform(1, 0, 0, 1, 0, 0); c.font = `700 ${12.5 * dpr}px system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif`; c.textAlign = 'left'; c.textBaseline = 'middle';
    const w = c.measureText(s).width + 20 * dpr, h = 24 * dpr;
    c.fillStyle = dark ? 'rgba(255,255,255,.14)' : 'rgba(15,23,42,.8)'; rr(c, 8 * dpr, 8 * dpr, w, h, h / 2); c.fill();
    c.fillStyle = '#fff'; c.fillText(s, 18 * dpr, 8 * dpr + h / 2 + dpr * .5);
  }
  function drawA() {
    const c = ctx, t = A.t;
    c.setTransform(1, 0, 0, 1, 0, 0);
    if (!bgA) makeBgA();
    c.drawImage(bgA, 0, 0);
    c.setTransform(SC, 0, 0, SC, 0, 0);
    // 材料（かげ → 本体）
    const P = A.parts, pos = new Array(P.length);
    c.fillStyle = 'rgba(15,23,42,.13)'; c.beginPath();
    for (let i = 0; i < P.length; i++) { const q = pos[i] = partPos(P[i], t); c.moveTo(q[0] + 4.2 * q[2], q[1] + 1.5); c.ellipse(q[0], q[1] + 1.5, 4.2 * q[2], 1.6 * q[2], 0, 0, TAU); }
    c.fill();
    for (let k = 0; k < 3; k++) {
      c.fillStyle = PCOL[k];
      for (let i = 0; i < P.length; i++) { if (P[i].k !== k) continue; const q = pos[i]; c.setTransform(SC * q[2], 0, 0, SC * q[2], q[0] * SC, (q[1] - 3 - q[3]) * SC); c.fill(PPATH[k], 'evenodd'); }
    }
    c.setTransform(SC, 0, 0, SC, 0, 0);
    // ロボット（奥から手前へ）
    const R = A.robots.slice().sort((a, b) => a.y - b.y);
    for (const r of R) {
      const k = vis(r.sz);
      if (r.st === 'build' && r.b) drawSite(c, r);
      let alpha = 1, fall = 0;
      if (r.st === 'dead') { fall = Math.min(1, r.dt / .5); alpha = r.dt < 1 ? 1 : Math.max(0, 1 - (r.dt - 1) / .7); }
      const hop = r.hop > 0 ? Math.sin((1 - r.hop / .55) * Math.PI) * 11 : 0;
      c.globalAlpha = alpha;
      c.fillStyle = 'rgba(15,23,42,.17)'; c.beginPath(); c.ellipse(r.x, r.y + 1, 9 * k * (1 - hop / 40), 3 * k, 0, 0, TAU); c.fill();
      const old = r.st !== 'dead' && r.age > lifeOf(r) * .88;
      drawBot(c, { x: r.x, y: r.y - hop, k, sp: r.sp, hue: genHue(r.gen), face: r.face, walk: r.walk, moving: r.moving, fill: r.c / needOf(r), blink: r.st === 'boot' && r.bt > .3 ? -1 : r.blink,
        arm: r.st === 'build' ? 'work' : r.st === 'pick' ? 'pick' : 'none', fall, gray: r.st === 'dead', flash: r.flash > 0,
        ant: r.st === 'dead' ? '#94a3b8' : old ? (Math.sin(t * 14) > 0 ? '#ef4444' : '#7f1d1d') : r.st === 'build' ? (Math.sin(t * 20) > 0 ? '#fde047' : '#f97316') : r.mut ? '#f472b6' : '#fde047' });
      c.globalAlpha = 1;
      if (r.pk) { const u = 1 - r.pt / .22, L = 5 + 2.2 * r.sp, tx = r.x, ty = r.y - (L + 8) * k, px = r.pk.x + (tx - r.pk.x) * u, py = r.pk.y - 3 + (ty - r.pk.y + 3) * u - Math.sin(u * Math.PI) * 8; c.fillStyle = PCOL[r.pk.k]; c.setTransform(SC * (1 - u * .4), 0, 0, SC * (1 - u * .4), px * SC, py * SC); c.fill(PPATH[r.pk.k], 'evenodd'); c.setTransform(SC, 0, 0, SC, 0, 0); }
    }
    // 演出
    const fs = Math.max(11, 12.5 * dpr / SC);
    for (const f of A.fx) {
      const u = clamp(f.life / f.max, 0, 1);
      if (f.ty === 'spark') { c.strokeStyle = `rgba(253,224,71,${u})`; c.lineWidth = 1.3; c.beginPath(); c.moveTo(f.x, f.y); c.lineTo(f.x - f.vx * .035, f.y - f.vy * .035); c.stroke(); }
      else if (f.ty === 'ring') { const rad = f.r0 + (f.r1 - f.r0) * (1 - u); c.strokeStyle = `hsla(${f.hue},90%,60%,${u})`; c.lineWidth = 2.4 * u + .6; c.beginPath(); c.arc(f.x, f.y, rad, 0, TAU); c.stroke(); }
      else if (f.ty === 'star') { c.fillStyle = `hsla(${f.hue},90%,60%,${Math.min(1, u * 1.6)})`; c.fillRect(f.x - f.s / 2, f.y - f.s / 2, f.s, f.s); }
      else if (f.ty === 'smoke') { c.fillStyle = `rgba(100,116,139,${u * .4})`; c.beginPath(); c.arc(f.x, f.y, f.s * (2 - u), 0, TAU); c.fill(); }
      else if (f.ty === 'glint') { const s = 5 * Math.sin(u * Math.PI); c.strokeStyle = `rgba(255,255,255,${u})`; c.lineWidth = 1.4; c.beginPath(); c.moveTo(f.x - s, f.y); c.lineTo(f.x + s, f.y); c.moveTo(f.x, f.y - s); c.lineTo(f.x, f.y + s); c.stroke(); }
      else if (f.ty === 'text') { c.font = `800 ${fs}px system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineWidth = fs * .28; c.lineJoin = 'round'; c.strokeStyle = `rgba(255,255,255,${u})`; c.strokeText(f.s, clamp(f.x, 40, WW - 40), f.y); c.fillStyle = `rgba(30,27,75,${u})`; c.fillText(f.s, clamp(f.x, 40, WW - 40), f.y); }
    }
    hud(c, `ロボット ${aliveN()}体・第${A.maxGen}世代・${Math.floor(A.t + 1e-6)}秒`, false);
  }

  // =====================================================================
  //  モードB：ラングトンのループ（1984年・8状態・フォン・ノイマン近傍）
  //  ルール表：Golly Rules/Langtons-Loops.rule（219行・書式 CNESWC'・回転対称）
  // =====================================================================
  const N = 300, RULES = '__LL_RULES__';
  const T = new Uint8Array(32768).fill(255);
  RULES.split(' ').forEach(r => { const c = +r[0], n = [+r[1], +r[2], +r[3], +r[4]], o = +r[5]; for (let k = 0; k < 4; k++) T[c << 12 | n[k] << 9 | n[(k + 1) & 3] << 6 | n[(k + 2) & 3] << 3 | n[(k + 3) & 3]] = o; });
  const INIT = [' 22222222', '2170140142', '2022222202', '272    212', '212    212', '202    212', '272    212', '21222222122222', '207107107111112', ' 2222222222222'];
  const OX = 135, OY = 147;
  let B = null, gA = new Uint8Array(N * N), gB = new Uint8Array(N * N);
  let off = null, octx = null, img = null, buf = null;
  const rgba = (r, g, b) => ((255 << 24) | (b << 16) | (g << 8) | r) >>> 0;
  const P32 = [rgba(11, 16, 32), rgba(56, 189, 248), rgba(99, 102, 241), rgba(52, 211, 153), rgba(244, 114, 182), rgba(251, 146, 60), rgba(248, 250, 252), rgba(253, 224, 71)];
  const P32D = [rgba(11, 16, 32), rgba(58, 68, 104), rgba(38, 42, 74), rgba(58, 68, 104), rgba(58, 68, 104), rgba(58, 68, 104), rgba(58, 68, 104), rgba(58, 68, 104)];
  function resetB() {
    gA.fill(0); gB.fill(0);
    INIT.forEach((row, y) => { for (let x = 0; x < row.length; x++) if (row[x] !== ' ') gA[(OY + y) * N + OX + x] = +row[x]; });
    let cells = 0; for (let i = 0; i < N * N; i++) if (gA[i]) cells++;
    B = { gen: 0, x0: OX, x1: OX + 14, y0: OY, y1: OY + 9, loops: [], nAlive: 0, nDead: 0, cells, first: 0, firstDead: 0, edge: false, miss: 0, hist: [], fx: [], acc: 0, auto: true, z: 0, vx: OX + 7.5, vy: OY + 5, scanGen: -1, keys: null };
    if (buf) buf.fill(P32[0]);
    scanB(true);
  }
  function stepB() {
    const x0 = Math.max(1, B.x0 - 1), x1 = Math.min(N - 2, B.x1 + 1), y0 = Math.max(1, B.y0 - 1), y1 = Math.min(N - 2, B.y1 + 1);
    const g = gA, h = gB; let cells = 0, bx0 = B.x0, bx1 = B.x1, by0 = B.y0, by1 = B.y1;
    for (let y = y0; y <= y1; y++) {
      let i = y * N + x0;
      for (let x = x0; x <= x1; x++, i++) {
        const c = g[i], n = g[i - N], e = g[i + 1], s = g[i + N], w = g[i - 1];
        if (!(c | n | e | s | w)) { h[i] = 0; continue; }
        let o = T[c << 12 | n << 9 | e << 6 | s << 3 | w]; if (o === 255) { o = c; B.miss++; }
        h[i] = o;
        if (o) { cells++; if (x < bx0) bx0 = x; if (x > bx1) bx1 = x; if (y < by0) by0 = y; if (y > by1) by1 = y; }
      }
    }
    gA = h; gB = g; B.gen++; B.cells = cells; B.x0 = bx0; B.x1 = bx1; B.y0 = by0; B.y1 = by1;
    if (bx0 <= 2 || by0 <= 2 || bx1 >= N - 3 || by1 >= N - 3) B.edge = true;
  }
  function checkFirst() {           // 子ループ（右へ11マス）が、最初の形と1マスもちがわず同じになったか
    const g = gA;
    for (let y = 0; y < 10; y++) { const row = INIT[y]; for (let x = 0; x < 15; x++) { const v = x < row.length && row[x] !== ' ' ? +row[x] : 0; if (g[(OY + y) * N + OX + 11 + x] !== v) return; } }
    B.first = B.gen; flash(`${B.gen}世代：最初の子ループが、親の最初の形と同じになりました`);
  }
  function scanB(rec) {             // 輪が閉じているループを数える（内がわのかべ 6×6 の輪＋中が空）
    const g = gA, L = []; let al = 0, de = 0;
    const x0 = Math.max(2, B.x0), x1 = B.x1 - 5, y0 = Math.max(2, B.y0), y1 = B.y1 - 5;
    for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
      const i = y * N + x;
      if (g[i] !== 2 || g[i + 5] !== 2 || g[i + 5 * N] !== 2 || g[i + 5 * N + 5] !== 2 || g[i + N + 1] !== 0) continue;
      let ok = true;
      for (let k = 1; k < 5 && ok; k++) if (g[i + k] !== 2 || g[i + 5 * N + k] !== 2 || g[i + k * N] !== 2 || g[i + k * N + 5] !== 2) ok = false;
      for (let j = 1; j < 5 && ok; j++) for (let k = 1; k < 5; k++) if (g[i + j * N + k] !== 0) { ok = false; break; }
      if (!ok) continue;
      let sig = false;
      for (let k = -1; k <= 6 && !sig; k++) { const a = g[i - N + k], b = g[i + 6 * N + k], c2 = g[i + k * N - 1], d = g[i + k * N + 6]; if ((a !== 1 && a !== 2) || (b !== 1 && b !== 2) || (c2 !== 1 && c2 !== 2) || (d !== 1 && d !== 2)) sig = true; }
      L.push(x, y, sig ? 1 : 0); if (sig) al++; else de++;
    }
    if (B.keys && B.gen > 0) { let nw = 0; const add = []; for (let q = 0; q < L.length; q += 3) { if (!B.keys.has(L[q + 1] * N + L[q])) { nw++; add.push(L[q] + 3, L[q + 1] + 3); } } if (nw && nw <= 14 && !B.quiet) for (let q = 0; q < add.length; q += 2) B.fx.push({ x: add[q], y: add[q + 1], life: .9, max: .9 }); }
    const ks = new Set(); for (let q = 0; q < L.length; q += 3) ks.add(L[q + 1] * N + L[q]); B.keys = ks;
    if (de > 0 && !B.firstDead) { B.firstDead = B.gen; flash('まわりを囲まれたループの信号が消えました（暗い色＝止まったループ）'); }
    B.loops = L; B.nAlive = al; B.nDead = de; B.scanGen = B.gen;
    if (rec) { const H2 = B.hist; if (!H2.length || H2[H2.length - 1][0] !== B.gen) H2.push([B.gen, al + de, al]); if (H2.length > 1600) B.hist = H2.filter((q, i) => i % 2 === 0 || i === H2.length - 1); }
  }
  function advanceB(n) {
    let i = 0; B.quiet = n > 16;
    for (; i < n && !B.edge; i++) { stepB(); if (!B.first && B.gen < 400) checkFirst(); if (n <= 2 || B.gen % 8 === 0) scanB(true); }
    if (B.scanGen !== B.gen) scanB(true);
    if (B.edge && playing) { playing = false; updPlay(); flash('わくのはしまで広がったので、ここで止めました'); }
    return i;
  }
  function paintB() {
    if (!off) { off = document.createElement('canvas'); off.width = off.height = N; octx = off.getContext('2d'); img = octx.createImageData(N, N); buf = new Uint32Array(img.data.buffer); buf.fill(P32[0]); }
    const g = gA, xa = Math.max(0, B.x0 - 1), xb = Math.min(N - 1, B.x1 + 1), ya = Math.max(0, B.y0 - 1), yb = Math.min(N - 1, B.y1 + 1);
    for (let y = ya; y <= yb; y++) { let i = y * N + xa; for (let x = xa; x <= xb; x++, i++) buf[i] = P32[g[i]]; }
    const L = B.loops;
    for (let q = 0; q < L.length; q += 3) if (!L[q + 2]) { const lx = L[q] - 2, ly = L[q + 1] - 2; for (let y = 0; y < 10; y++) { let i = (ly + y) * N + lx; for (let x = 0; x < 10; x++, i++) buf[i] = P32D[g[i]]; } }
    octx.putImageData(img, 0, 0);
  }
  function fitB(snap) {
    const bw = B.x1 - B.x0 + 1, bh = B.y1 - B.y0 + 1;
    const tz = clamp(Math.min(CW / (bw + 6), CH / (bh + 6)), 1, CH / 22), tx = (B.x0 + B.x1 + 1) / 2, ty = (B.y0 + B.y1 + 1) / 2;
    if (!B.z || snap) { B.z = tz; B.vx = tx; B.vy = ty; } else { B.z += (tz - B.z) * .08; B.vx += (tx - B.vx) * .08; B.vy += (ty - B.vy) * .08; }
  }
  const chan = (a, b, c2, d) => { let nz = 0, sg = 0; for (const v of [a, b, c2, d]) { if (v) nz++; if (v && v !== 2) sg++; } return nz >= 2 && sg >= 1; };   // かべにはさまれた通り道の 0
  function drawB(snap, dt) {
    const c = ctx; c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = '#0b1020'; c.fillRect(0, 0, CW, CH);
    paintB();
    if (B.auto) fitB(snap); else if (!B.z) fitB(true);
    const z = B.z, ox = CW / 2 - B.vx * z, oy = CH / 2 - B.vy * z;
    c.imageSmoothingEnabled = false; c.setTransform(z, 0, 0, z, ox, oy); c.drawImage(off, 0, 0); c.setTransform(1, 0, 0, 1, 0, 0);
    c.strokeStyle = 'rgba(148,163,184,.4)'; c.lineWidth = dpr; c.strokeRect(ox, oy, N * z, N * z);
    const cx0 = Math.max(B.x0 - 1, Math.floor(-ox / z)), cx1 = Math.min(B.x1 + 1, Math.ceil((CW - ox) / z)), cy0 = Math.max(B.y0 - 1, Math.floor(-oy / z)), cy1 = Math.min(B.y1 + 1, Math.ceil((CH - oy) / z));
    if (z >= 6 * dpr) {
      c.strokeStyle = 'rgba(11,16,32,.55)'; c.lineWidth = Math.max(1, z * .06); c.beginPath();
      for (let x = cx0; x <= cx1 + 1; x++) { c.moveTo(ox + x * z, oy + cy0 * z); c.lineTo(ox + x * z, oy + (cy1 + 1) * z); }
      for (let y = cy0; y <= cy1 + 1; y++) { c.moveTo(ox + cx0 * z, oy + y * z); c.lineTo(ox + (cx1 + 1) * z, oy + y * z); }
      c.stroke();
    }
    if (z >= 14 * dpr) {
      const g = gA; c.font = `700 ${Math.round(z * .56)}px ui-monospace,Menlo,Consolas,monospace`; c.textAlign = 'center'; c.textBaseline = 'middle';
      for (let y = Math.max(1, cy0); y <= Math.min(N - 2, cy1); y++) for (let x = Math.max(1, cx0); x <= Math.min(N - 2, cx1); x++) {
        const i = y * N + x, v = g[i];
        if (v) { c.fillStyle = v === 2 ? 'rgba(255,255,255,.75)' : 'rgba(11,16,32,.85)'; c.fillText(v, ox + (x + .5) * z, oy + (y + .56) * z); }
        else if (chan(g[i - N], g[i + 1], g[i + N], g[i - 1])) { c.fillStyle = 'rgba(148,163,184,.75)'; c.fillText('0', ox + (x + .5) * z, oy + (y + .56) * z); }
      }
    }
    const F = B.fx;
    for (let i = F.length - 1; i >= 0; i--) { const f = F[i]; f.life -= dt; if (f.life <= 0) { F.splice(i, 1); continue; } const u = f.life / f.max; c.strokeStyle = `rgba(253,224,71,${u})`; c.lineWidth = Math.max(1.5 * dpr, z * .5 * u); c.beginPath(); c.arc(ox + f.x * z, oy + f.y * z, z * (5 + (1 - u) * 6), 0, TAU); c.stroke(); }
    hud(c, `${B.gen}世代・ループ ${B.nAlive + B.nDead}個`, true);
  }

  // =====================================================================
  //  グラフ・数字・ひとこと
  // =====================================================================
  function drawGraph() {
    const c = gx, W = gc.width, Hh = gc.height; c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, W, Hh);
    const isA = mode === 'A', H2 = isA ? A.hist : B.hist;
    const pl = 38 * dpr, pr = (isA ? 40 : 12) * dpr, pt = 12 * dpr, pb = 20 * dpr;
    const xmax = isA ? Math.max(30, A.t) : Math.max(200, B.gen);
    let m1 = 4, m2 = 8; for (const q of H2) { if (q[1] > m1) m1 = q[1]; if (q[2] > m2) m2 = q[2]; }
    m1 = nice(m1); m2 = isA ? nice(m2) : m1;
    const X = v => pl + v / xmax * (W - pl - pr), Y = (v, m) => Hh - pb - v / m * (Hh - pt - pb);
    c.font = `${10.5 * dpr}px system-ui,sans-serif`; c.lineWidth = dpr; c.textBaseline = 'middle';
    [0, .5, 1].forEach(f => { const y = Y(f, 1); c.strokeStyle = '#e2e8f0'; c.beginPath(); c.moveTo(pl, y); c.lineTo(W - pr, y); c.stroke(); c.fillStyle = '#4338ca'; c.textAlign = 'right'; c.fillText(Math.round(m1 * f) + (isA ? '体' : '個'), pl - 4 * dpr, y); if (isA) { c.fillStyle = '#c2410c'; c.textAlign = 'left'; c.fillText(Math.round(m2 * f) + '個', W - pr + 4 * dpr, y); } });
    c.fillStyle = '#64748b'; c.textAlign = 'center'; c.textBaseline = 'top';
    const st = nice(xmax / 5); for (let v = 0; v <= xmax; v += st) c.fillText(v + (isA ? '秒' : '世代'), clamp(X(v), pl + 8 * dpr, W - pr - 12 * dpr), Hh - pb + 5 * dpr);
    if (isA) {
      c.textBaseline = 'bottom'; c.font = `700 ${10 * dpr}px system-ui,sans-serif`;
      for (const d of A.dbl) { const x = X(d[1]); c.strokeStyle = '#94a3b8'; c.setLineDash([2 * dpr, 3 * dpr]); c.beginPath(); c.moveTo(x, pt); c.lineTo(x, Hh - pb); c.stroke(); c.setLineDash([]); c.fillStyle = '#64748b'; c.fillText(d[0], x, pt + 1 * dpr); }
    }
    if (H2.length < 2) return;
    const grad = c.createLinearGradient(0, pt, 0, Hh - pb); grad.addColorStop(0, 'rgba(99,102,241,.32)'); grad.addColorStop(1, 'rgba(99,102,241,.03)');
    c.beginPath(); H2.forEach((q, i) => i ? c.lineTo(X(q[0]), Y(q[1], m1)) : c.moveTo(X(q[0]), Y(q[1], m1))); c.lineTo(X(H2[H2.length - 1][0]), Hh - pb); c.lineTo(X(H2[0][0]), Hh - pb); c.closePath(); c.fillStyle = grad; c.fill();
    c.lineJoin = 'round'; c.lineWidth = 2.4 * dpr; c.strokeStyle = '#4338ca'; c.beginPath(); H2.forEach((q, i) => i ? c.lineTo(X(q[0]), Y(q[1], m1)) : c.moveTo(X(q[0]), Y(q[1], m1))); c.stroke();
    c.lineWidth = 1.5 * dpr; c.strokeStyle = isA ? '#f97316' : '#16a34a'; c.setLineDash([4 * dpr, 3 * dpr]); c.beginPath(); H2.forEach((q, i) => i ? c.lineTo(X(q[0]), Y(q[2], m2)) : c.moveTo(X(q[0]), Y(q[2], m2))); c.stroke(); c.setLineDash([]);
  }
  function statA() {
    let n = 0, ss = 0, sn = 0; const gens = {};
    for (const r of A.robots) { if (r.st === 'dead') continue; n++; ss += r.sp; sn += needOf(r); gens[r.gen] = (gens[r.gen] || 0) + 1; }
    return { n, avgSp: n ? ss / n : 0, avgNeed: n ? sn / n : 0, gens };
  }
  function noteA(s) {
    const n = s.n, t = A.t, P = A.parts.length;
    if (n === 0) return '😴 ロボットがいなくなりました。「🤖 ロボットを置く」をえらんで広場をタップすると、また始められます。';
    if (A.full) return `🏁 広場がいっぱいになりました（上限${CAP_R}体）。これ以上は、新しいコピーを作れません。`;
    if (t < 4 && A.born === 0) return '🤖 最初の1体が、材料を集めはじめました。材料がたまると、自分のコピーを組み立てます。';
    let old = n; const h = A.hist; for (let i = h.length - 1; i >= 0; i--) if (h[i][0] <= t - 15) { old = h[i][1]; break; }
    if (t > 30 && n >= 8 && Math.abs(n - old) <= Math.max(2, old * .12)) return `📊 頭打ちになりました（いま${n}体）。材料がわき出すぶんしか、新しいコピーを作れなくなっています。`;
    if (n > old * 1.12 || t <= 30) return P > n * 2 ? `📈 倍々に増えています。いま${n}体、第${A.maxGen}世代まで進みました。` : `📈 増えていますが、材料が足りなくなってきました。いま${n}体です。`;
    if (n < old * .88) return `📉 へっています（いま${n}体）。こわれる数のほうが、新しくできる数より多くなっています。`;
    return `🤖 いま${n}体、第${A.maxGen}世代まで進みました。`;
  }
  function noteB() {
    const tot = B.nAlive + B.nDead;
    if (B.edge) return `🧱 わくのはしまで広がったので、${B.gen}世代で止めました。ループは${tot}個。そのうち${B.nDead}個は、まわりを囲まれて止まっています。`;
    if (!B.first) return '🔁 輪の中を回る信号がうでへ送り出され、うでが少しずつのびています。左に3回曲がると、子どものループができます。';
    if (!B.nDead) return `🔁 ${B.first}世代目に、最初の子ループが親の最初の形と同じになりました。いまループは${tot}個。どれも信号が回っています。`;
    return `🪸 いまループは${tot}個。まわりを囲まれた${B.nDead}個は信号が消えて止まり、外がわの${B.nAlive}個では、まだ信号が回っています。`;
  }
  const LABELS = { A: ['ロボット', '最新の世代', '倍になる時間', '広場の材料', 'たった時間'], B: ['世代', 'ループの数', '動いている', '止まった', '色つきのマス'] };
  let lastUI = 0;
  function ui(force) {
    const now = performance.now(); if (!force && now - lastUI < 200) return; lastUI = now;
    const set = (i, v, u) => { $('jfS' + i).innerHTML = v + (u ? '<small>' + u + '</small>' : ''); };
    if (mode === 'A') {
      const s = statA(), d = A.dbl.length ? A.dbl[A.dbl.length - 1] : null;
      set(0, s.n, '体'); set(1, '第' + A.maxGen, '世代'); set(2, d ? d[2].toFixed(1) : '—', d ? '秒' : ''); set(3, A.parts.length, '個'); set(4, Math.floor(A.t + 1e-6), '秒');
      $('jfNote').textContent = noteA(s);
      $('jfDbl').textContent = A.dbl.length ? '倍になるのにかかった時間： ' + A.dbl.map((q, i) => `${q[0] / 2}→${q[0]}体 ${q[2].toFixed(1)}秒`).join(' ／ ') : '倍になるのにかかった時間： まだありません（2体になると表示されます）';
      const ks = Object.keys(s.gens).map(Number).sort((a, b) => a - b);
      $('jfGens').innerHTML = ks.map(k => `<i style="flex:${s.gens[k]} 1 0;background:hsl(${genHue(k)},72%,54%)" title="第${k}世代 ${s.gens[k]}体"></i>`).join('');
      $('jfSub').textContent = s.n ? `平均の速さ ×${s.avgSp.toFixed(2)} ／ コピーに必要な材料（平均） ${s.avgNeed.toFixed(1)}個 ／ これまでにできたコピー ${A.born}体（そのうち変異 ${A.muts}体） ／ こわれた ${A.died}体` : `これまでにできたコピー ${A.born}体（そのうち変異 ${A.muts}体） ／ こわれた ${A.died}体`;
    } else {
      set(0, B.gen, ''); set(1, B.nAlive + B.nDead, '個'); set(2, B.nAlive, '個'); set(3, B.nDead, '個'); set(4, B.cells, '');
      $('jfNote').textContent = noteB();
      $('jfSub').textContent = '最初の子ループが、親の最初の形と同じになった世代： ' + (B.first ? B.first + '世代目' : 'まだ');
    }
  }
  function render(snap, dt) {
    size();
    if (mode === 'A') drawA(); else drawB(snap, dt || 0);
    drawGraph(); ui(snap);
  }

  // =====================================================================
  //  操作
  // =====================================================================
  function updPlay() { $('jfPlay').textContent = playing ? '⏸ 止める' : '▶ 動かす'; }
  function updSpeed() { $('jfSpeed').innerHTML = SPLAB[mode].map((s, i) => `<button type="button" data-i="${i}"${i === spIdx[mode] ? ' class="on"' : ''}>${s}</button>`).join(''); }
  function updZoom() { $('jfFit').classList.toggle('on', B.auto); cv.classList.toggle('jf-pan', mode === 'B' && !B.auto); }
  function setTool(v) { tool = v; document.querySelectorAll('#jfTool button').forEach(b => b.classList.toggle('on', b.dataset.v === v)); }
  function setMode(m) {
    mode = m === 'B' ? 'B' : 'A';
    document.querySelectorAll('#jfTabs button').forEach(b => b.classList.toggle('on', b.dataset.m === mode));
    const isA = mode === 'A';
    $('jfStep').hidden = isA; $('jfToolRow').hidden = !isA; $('jfZoomRow').hidden = isA; $('jfSetA').hidden = !isA; $('jfSetB').hidden = isA; $('jfGenBox').hidden = !isA; $('jfDbl').hidden = !isA;
    $('jfWrap').classList.toggle('dark', !isA);
    LABELS[mode].forEach((s, i) => { $('jfL' + i).textContent = s; });
    $('jfLeg').innerHTML = isA ? '<span><i></i>ロボットの数（左の目もり）</span><span><i class="o"></i>広場の材料（右の目もり）</span><span><i class="v"></i>はじめて2・4・8…体になったとき</span>' : '<span><i></i>ループの数</span><span><i class="g"></i>そのうち、動いている（信号が回っている）ループ</span>';
    cv.setAttribute('aria-label', isA ? '材料を集めて自分のコピーを組み立てるロボットたちの絵' : 'ラングトンのループが広がっていく様子の絵');
    playing = !(mode === 'B' && B.edge); updPlay(); updSpeed(); updZoom(); render(true);
  }
  $('jfTabs').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setMode(b.dataset.m); });
  $('jfPlay').addEventListener('click', () => { if (mode === 'B' && B.edge) { flash('わくのはしまで広がりました。「はじめから」で、もう一度見られます'); return; } playing = !playing; updPlay(); });
  $('jfStep').addEventListener('click', () => { if (B.edge) { flash('わくのはしまで広がりました'); return; } playing = false; updPlay(); advanceB(1); render(false, 0); ui(true); });
  $('jfSpeed').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; spIdx[mode] = +b.dataset.i; updSpeed(); if (!(mode === 'B' && B.edge)) { playing = true; updPlay(); } });
  $('jfReset').addEventListener('click', () => { if (mode === 'A') { seed = (Math.random() * 1e9) | 0; resetA(); setTool('part'); } else resetB(); playing = true; updPlay(); updZoom(); render(true); flash('はじめからやりなおします'); });
  $('jfTool').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setTool(b.dataset.v); });
  $('jfZoomIn').addEventListener('click', () => { B.auto = false; B.z = clamp(B.z * 1.5, 1, 40 * dpr); updZoom(); });
  $('jfZoomOut').addEventListener('click', () => { B.auto = false; B.z = clamp(B.z / 1.5, Math.min(CW, CH) / N * .9, 40 * dpr); updZoom(); });
  $('jfFit').addEventListener('click', () => { B.auto = true; updZoom(); });
  const SL = [
    ['kRate', 'rate', v => v === 0 ? 'わき出さない' : '1秒に' + v + '個'],
    ['kNeed', 'need', v => v + '個'],
    ['kMut', 'mut', v => v === 0 ? 'なし（0%）' : v + '%'],
    ['kLife', 'life', v => '約' + v + '秒'],
  ];
  SL.forEach(([id, key, f]) => { const el = $(id), out = $('v' + id.slice(1)); const up = () => { cfg[key] = +el.value; out.textContent = f(cfg[key]); }; el.addEventListener('input', up); up(); });

  // ---------- タップ・ドラッグ ----------
  let pd = null;
  const toWorld = e => { const b = cv.getBoundingClientRect(); return [(e.clientX - b.left) / b.width * WW, (e.clientY - b.top) / b.height * WH]; };
  function act(e) { const [x, y] = toWorld(e); if (tool === 'robot') place(x, y); else scatter(x, y); }
  cv.addEventListener('pointerdown', e => {
    pd = { x: e.clientX, y: e.clientY, t: performance.now(), moved: false, vx: B.vx, vy: B.vy, last: 0, acted: false };
    if (mode === 'A' && e.pointerType === 'mouse') { act(e); pd.acted = true; pd.last = pd.t; }
    if (mode === 'B' && (e.pointerType === 'mouse' || !B.auto)) { try { cv.setPointerCapture(e.pointerId); } catch (err) {} }
  });
  cv.addEventListener('pointermove', e => {
    if (!pd) return; const dx = e.clientX - pd.x, dy = e.clientY - pd.y; if (Math.hypot(dx, dy) > 8) pd.moved = true;
    if (mode === 'A') { if (e.pointerType === 'mouse' && tool === 'part' && pd.moved) { const now = performance.now(); if (now - pd.last > 90) { pd.last = now; act(e); } } return; }
    if (pd.moved && (e.pointerType === 'mouse' || !B.auto)) { const b = cv.getBoundingClientRect(), k = CW / b.width / B.z; if (B.auto) { B.auto = false; updZoom(); } B.vx = clamp(pd.vx - dx * k, 0, N); B.vy = clamp(pd.vy - dy * k, 0, N); }
  });
  const pup = e => { if (pd && mode === 'A' && !pd.acted && !pd.moved && performance.now() - pd.t < 700) act(e); pd = null; };
  cv.addEventListener('pointerup', pup);
  cv.addEventListener('pointercancel', () => { pd = null; });

  // ---------- シェア ----------
  function resultText() {
    if (mode === 'A') { const n = aliveN(); return `自分のコピーを作るロボットが、${Math.floor(A.t + 1e-6)}秒で${A.placed ? '' : '1体から'}${n}体になりました（第${A.maxGen}世代・これまでにできたコピー${A.born}体）🤖`; }
    return `ラングトンのループ（自己複製するセル・オートマトン）を${B.gen}世代動かしたら、ループが${B.nAlive + B.nDead}個になりました🔁`;
  }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(resultText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(resultText() + '\n' + location.origin + location.pathname); flash('コピーしました'); } catch (e) { flash('コピーできませんでした'); } });

  // ---------- 動かす ----------
  const TICK = 1 / 60;
  function advanceA(sec) { const n = Math.round(sec / TICK); for (let i = 0; i < n; i++) tickA(TICK); }
  let tPrev = performance.now();
  function loop(now) {
    const dt = Math.min(.1, (now - tPrev) / 1000); tPrev = now;
    if (playing) {
      const sp = SPEEDS[mode][spIdx[mode]];
      if (mode === 'A') { A.sim += dt * sp; let n = 0; while (A.sim >= TICK && n < 20) { tickA(TICK); A.sim -= TICK; n++; } if (n >= 20) A.sim = 0; }
      else { B.acc += dt * sp; const n = Math.min(48, Math.floor(B.acc)); if (n > 0) { B.acc -= n; advanceB(n); } if (B.acc > 4) B.acc = 0; }
    }
    render(false, dt); requestAnimationFrame(loop);
  }
  resetA(); resetB(); setMode('A');
  window.addEventListener('resize', () => { bgA = null; });
  requestAnimationFrame(loop);

  // ---------- テスト用 ----------
  window.__t = {
    step(sec) { if (mode === 'A') advanceA(sec); else advanceB(Math.round(sec * SPEEDS.B[spIdx.B])); render(true, 0); },
    gen(n) { if (mode !== 'B') setMode('B'); advanceB(n); render(true, 0); },
    set(o) {
      if (o.mode) setMode(o.mode);
      if (o.seed != null) { seed = o.seed >>> 0; resetA(); }
      const sl = { rate: 'kRate', need: 'kNeed', mut: 'kMut', life: 'kLife' };
      for (const k in sl) if (o[k] != null) { $(sl[k]).value = o[k]; $(sl[k]).dispatchEvent(new Event('input')); }
      if (o.speed != null) { spIdx[mode] = clamp(o.speed | 0, 0, 3); updSpeed(); }
      if (o.tool) setTool(o.tool);
      if (o.playing != null) { playing = !!o.playing; updPlay(); }
      if (o.reset) { if (mode === 'A') resetA(); else resetB(); }
      if (o.zoom != null) { B.auto = false; B.z = o.zoom * dpr; updZoom(); }
      if (o.center) { B.auto = false; B.vx = o.center[0]; B.vy = o.center[1]; updZoom(); }
      if (o.auto != null) { B.auto = !!o.auto; updZoom(); }
      if (o.tap) { if (o.tap[2] === 'robot') place(o.tap[0], o.tap[1]); else scatter(o.tap[0], o.tap[1]); }
      render(true, 0);
    },
    get s() {
      if (mode === 'A') { const s = statA(); return { mode: 'A', t: +A.t.toFixed(2), gen: A.maxGen, count: s.n, parts: A.parts.length, born: A.born, died: A.died, muts: A.muts, avgSpeed: +s.avgSp.toFixed(3), avgNeed: +s.avgNeed.toFixed(2), doubling: A.dbl.map(q => [q[0], +q[1].toFixed(1), +q[2].toFixed(1)]), peak: A.peak, fx: A.fx.length, world: [WW, WH], result: resultText() }; }
      return { mode: 'B', gen: B.gen, count: B.nAlive + B.nDead, alive: B.nAlive, dead: B.nDead, cells: B.cells, firstCopyGen: B.first, firstDeadGen: B.firstDead, edge: B.edge, undefinedTransitions: B.miss, bbox: [B.x0, B.y0, B.x1, B.y1], zoom: +(B.z / dpr).toFixed(2), result: resultText() };
    },
  };
})();
"""
JS = JS.replace("__LL_RULES__", " ".join(_rules))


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
    <p class="jf-note" style="font-weight:400">{esc(NOTE)}</p>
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
