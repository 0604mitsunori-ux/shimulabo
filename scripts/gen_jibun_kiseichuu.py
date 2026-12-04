# -*- coding: utf-8 -*-
"""自分だけの寄生虫を作るシミュレーター（2026-12-04・リクエスト「寄生虫を作る」）
   sims/jibun-kiseichuu/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_jibun_kiseichuu.py"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "jibun-kiseichuu"
NAME = "自分だけの寄生虫を作るシミュレーター"
CAT = "あそぶ・実験"
TITLE = "自分だけの寄生虫を作る｜池と草地に放して、広がるか・絶えるか・共倒れかをためすシミュレーター（宿主・生活環）｜シミュラボ"
DESC = ("すむ場所・うつり方・宿主の数・たまごの数・宿主から取る栄養・宿主をあやつる力を決めると、自分だけの寄生虫ができます。"
        "巻貝や小魚、鳥やけもののいる池と草地に放すと、1ぴきの宿主から次に何びきへうつるか（R）と、宿主・寄生虫の数の変化が見られます。"
        "取りすぎると宿主が先にへって共倒れ、ひかえめすぎると広がれない、というつり合いを体験し、アニサキスやハリガネムシなど実在の寄生虫の生活環とくらべられます。")
OG_T = "自分だけの寄生虫を作る 池と草地に放して、広がるか・絶えるかをためす"
OG_D = "うつり方・たまごの数・宿主から取る栄養を決めて放してみよう。取りすぎると宿主と共倒れ、ひかえめすぎると広がれない。実在の寄生虫の生活環ともくらべられる。"
H1 = "自分だけの寄生虫を作る<br>池と草地に放して、ためしてみよう"
LEAD = ("寄生虫は、ほかの生きもの（宿主）の体の中や外で暮らし、栄養をもらって生きる生きものです。"
        "すむ場所やうつり方、たまごの数、宿主から取る栄養の量を決めて、巻貝・小魚・鳥・けもののいる小さな自然に放してみましょう。"
        "広がるか、絶えるか、それとも宿主と共倒れになるか。つり合いのとれた寄生虫を作れるでしょうか。")
NOTE = "💌 このシミュレーターは、リクエスト「寄生虫を作る」から作りました。仕組みを見るための簡単なモデルで、本物の寄生虫は種ごとに、もっといろいろな暮らし方をしています。"

FAQ = [
    ("どうやって遊びますか？", "「② 寄生虫を設計する」で、すむ場所・うつり方・宿主の数・たまごの数・宿主から取る栄養などを決めて、「🦠 この寄生虫を放す」を押します。上の絵の池と草地で日数が進み、寄生された宿主には寄生虫の色の点がつきます。宿主をタップすると、その宿主に何びき入っているかが見られます。設計のとなりに出る「うつる数 R」が1より大きいと広がりやすく、1より小さいと絶えやすくなります。"),
    ("「うつる数 R」とは何ですか？", "1ぴきの宿主に入った寄生虫が、その一生のあいだに、次に何びきの宿主へうつるかの見こみです。感染症の研究でいう「基本再生産数」にあたる数で、1より大きいと広がり、1より小さいと、いつかは絶えます。宿主の数がへったり、宿主の免疫が効いてきたりすると、「いまのR」は小さくなります。このシミュレーターの R は、モデルの式から計算した見こみの数です。"),
    ("宿主から栄養をたくさん取れば、強い寄生虫になりますか？", "たまごはたくさん作れますが、宿主が弱って早く死んでしまうと、次へうつる前に自分も一緒にいなくなります。宿主が全部いなくなると、寄生虫も生きていけません（共倒れ）。反対に、取る量が少なすぎると、たまごが作れず広がれません。このように「よい面と困る面がつり合う」関係をトレードオフといいます。"),
    ("寄生虫は悪い生きものなのですか？", "寄生は、生きものどうしのくらし方の1つです。宿主に害をあたえることがありますが、自然の中では食べる・食べられるのつながりの一部で、宿主の数がふえすぎるのをおさえたり、ほかの生きもののえさを運んだりする役わりもあります。人や家畜の病気の原因になるものもあるので、食べもののあつかいなどでは、国や自治体の説明にしたがって予防します。体の具合が気になるときは、自分で判断せず、おうちの人や病院に相談してください。"),
    ("図かんはどこに保存されますか？", "このブラウザの中（ローカルストレージ）だけに保存されます。サーバーには送られません。ブラウザの記録を消したり、別の端末で開いたりすると、図かんは見えなくなります。"),
]
REL = [("jibun-seimei", "🐟", "自分だけの生きものを作る"), ("jibun-shokubutsu", "🌱", "自分だけの植物を作って育てる"),
       ("shokumotsu-rensa", "🦊", "食物連鎖ピラミッドのシミュレーター（自然界のつり合い）"), ("meneki", "🛡", "免疫のシミュレーター"),
       ("kansen-agent", "🦠", "感染はこう広がる SIRシミュレーター")]

ARTICLE = """
<h2>寄生は、生きものどうしの「くらし方」の1つ</h2>
<p>ちがう種類の生きものが、深くかかわり合って暮らすことを<b>共生</b>といいます。共生には、おたがいに得をする関係（相利共生）、片方だけが得をして、もう片方は得も損もしない関係（片利共生）、そして片方が得をして、もう片方が損をする関係があります。最後の関係が<b>寄生</b>です。寄生する生きものを<b>寄生者（寄生虫）</b>、寄生される生きものを<b>宿主</b>（しゅくしゅ）といいます。</p>
<p>寄生虫には、体の中にすむもの（回虫・サナダムシのなかま・吸虫など）と、体の外にくっつくもの（ノミ・マダニなど）がいます。目に見えないほど小さな単細胞の生きもの（原虫）から、長さが何メートルにもなる条虫まで、大きさもさまざまです。</p>

<h2>宿主をわたっていく道すじ＝生活環</h2>
<p>寄生虫は、宿主の中だけで一生を終えることはできません。たまごや幼虫が外に出て、次の宿主にたどりつく必要があります。この、宿主をわたっていく道すじを<b>生活環</b>といいます。成虫になってたまごを産む宿主を<b>終宿主</b>、幼虫が育つあいだに入る宿主を<b>中間宿主</b>といいます。</p>
<ul>
<li><b>食べられてうつる</b>：中間宿主が終宿主に食べられることで、次へ進みます。アニサキスは、オキアミ（中間宿主）→魚やイカ→クジラやイルカ（終宿主）と、海の「食べる・食べられる」をわたっていきます。</li>
<li><b>水の中を泳いでうつる</b>：日本住血吸虫の幼虫は、ミヤイリガイという小さな巻貝から出て、水の中を泳ぎ、けものの皮ふから入ります。</li>
<li><b>虫に運んでもらう</b>：犬糸状虫（フィラリア）は、カが血をすうときに、イヌからイヌへ運ばれます。</li>
<li><b>ふれてうつる</b>：マダニのように体の外にすむものは、草むらで待ち、通りかかった動物にとりつきます。</li>
</ul>
<p>中間宿主をへる生活環は、遠回りに見えますが、食べる・食べられるの関係にうまく乗ると、遠くの大きな動物までたどりつけます。そのかわり、どれか1つの宿主がいなくなると、生活環がつながらなくなります。</p>

<h2>取りすぎても、ひかえめすぎてもだめ（トレードオフ）</h2>
<p>このシミュレーターで「宿主から取る栄養」を大きくすると、寄生虫はたくさんのたまごを作れます。でも、宿主は弱って早く死にやすくなります。宿主が死ぬと、中にいる寄生虫も一緒にいなくなるので、次の宿主へうつる時間がへってしまいます。さらに、宿主がつぎつぎに死んで全部いなくなると、寄生虫も生きていけなくなります（<b>共倒れ</b>）。反対に、取る量が少なすぎると、たまごが足りずに広がれません。</p>
<p>この「たまごをたくさん作ること」と「宿主を長く生かしておくこと」のつり合いは、寄生虫の研究でもよく話題になる考え方です。ただし、本物の寄生虫では、宿主の種類や、うつり方によって、つり合う場所がちがいます。いつも「害が少ないほうへ進化する」とは限りません。</p>
<p>シミュレーターの「うつる数 R」は、1ぴきの宿主から、次に何びきの宿主へうつるかの見こみです。R が1より大きければ広がり、1より小さければ、いつかは絶えます。宿主の免疫が効いてきたり、宿主の数がへったりすると、「いまのR」は小さくなっていきます。</p>

<h2>宿主をあやつる寄生虫</h2>
<p>寄生虫の中には、宿主の行動を変えて、次の宿主に食べられやすくするものがいます。</p>
<ul>
<li><b>ハリガネムシ</b>：カマドウマやキリギリスのなかまの体の中で育ち、おとなになると、宿主を水辺へ向かわせて、水に飛びこませます。ハリガネムシは水の中で暮らし、たまごを産みます。</li>
<li><b>ロイコクロリディウム</b>：カタツムリのなかま（オカモノアラガイ）の触角に入りこみ、しまもようの触角がイモムシのように動いて、鳥に見つかりやすくなります。</li>
</ul>
<p>シミュレーターの「宿主をあやつる力」を大きくすると、寄生された巻貝や小魚が、鳥やけものに食べられやすくなります。そのかわり、あやつるのに力を使うぶん、たまごはへります。</p>

<h2>生態系の中での役わり</h2>
<p>寄生虫は、自然の中の「食べる・食べられる」のつながりの一部です。京都大学などの研究では、ハリガネムシにあやつられて川に飛びこんだカマドウマなどが、ある川ではイワナが1年に食べる量の約6割をしめていたことがわかりました。寄生虫が、森から川へ、魚のえさを運んでいたのです。</p>
<p>また、寄生虫は宿主の数がふえすぎるのをおさえたり、宿主どうしの強さのバランスを変えたりもします。寄生虫がいなくなると、思いがけない形で生態系が変わることもあります。</p>

<h2>日本住血吸虫症をなくした歴史</h2>
<p>山梨県の甲府盆地などでは、昔から「地方病」とよばれる病気が人々を苦しめてきました。原因が日本住血吸虫という寄生虫であることがわかったのは1904年です。その後、この寄生虫の中間宿主が、小さな巻貝のミヤイリガイであることがわかりました（1913年・めやす）。</p>
<p>そこで、ミヤイリガイがすむ用水路をコンクリートにしたり、貝を減らす薬をまいたりして、生活環を「中間宿主のところで切る」対策が長く続けられました。山梨県では、1996年に流行終息宣言が出されました。生活環を知ることが、病気をなくす手がかりになった例です。（一方で、水辺の自然が大きく変わったという面もありました。）</p>

<h2>食べものと寄生虫（予防のめやす）</h2>
<p>ここでは、国や自治体が出している予防の説明を紹介します。体の具合についての判断や治療の話はしません。気になることがあれば、おうちの人や病院に相談してください。</p>
<ul>
<li><b>アニサキス</b>（厚生労働省）：幼虫は長さ2〜3cm、幅0.5〜1mmくらいで、サバ・アジ・サンマ・カツオ・イワシ・サケ・イカなどにいることがあります。予防には、−20℃で24時間以上の冷凍、または70℃以上か60℃で1分の加熱が示されています。一般的な料理で使う酢、塩づけ、しょうゆやわさびでは死なないとされています。</li>
<li><b>エキノコックス</b>（北海道）：たまごは直径0.03ミリメートルで目には見えません。キツネにさわらない、十分な加熱や手洗いで予防できると説明されています。</li>
</ul>

<h2>このシミュレーターが単純にしていること</h2>
<ul>
<li>宿主は「池の生きもの（巻貝・小魚）」と「鳥・けもの」の2つのグループだけです。本物の生活環には、3つ以上の宿主をわたるものや、待機宿主（育たずに待つだけの宿主）をはさむものもあります。</li>
<li>たまごの数・栄養を取る量・寿命・免疫のききかた・宿主の生まれる速さなど、モデルの中の係数は、<b>しくみが見やすく遊びやすくなるように置いた値</b>で、特定の寄生虫や動物を再現したものではありません。「1日に約○個」と出るたまごの数も、モデルの中の数です。</li>
<li>寄生虫は進化しません（設計図は放したときのまま）。本物の寄生虫は、世代を重ねるうちに宿主への害の強さなどが変わることがあります。</li>
<li>実在の寄生虫カードの「近さ」は、つまみの位置で大まかにくらべたものです。カードの数字は、下の資料にある値です。確かめきれなかった値には「めやす」と書いています。</li>
</ul>
"""

REFS = [
    '厚生労働省「アニサキスによる食中毒を予防しましょう」（大きさ、主な魚介類、冷凍・加熱の条件、酢・しょうゆ・わさびでは死なないこと） https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/0000042953.html',
    '農林水産省「食中毒をおこす微生物・自然毒等の情報（アニサキス）」（中間宿主オキアミ、終宿主クジラ・イルカ・アザラシ、待機宿主の海産魚介類） https://www.maff.go.jp/j/syouan/seisaku/foodpoisoning/f_encyclopedia/attach/pdf/anisakis-1.pdf',
    '北海道「エキノコックス症について」「エキノコックス症の知識と予防」（キツネと野ネズミ、たまごの大きさ、予防） https://www.pref.hokkaido.lg.jp/hf/kst/ekino2.html',
    '京都大学 2011年4月12日 研究成果（ハリガネムシに操作されたカマドウマ・キリギリス類がイワナの年間摂餌量の約6割） https://www.kyoto-u.ac.jp/ja/archive/prev/news_data/h/h1/news6/2011/110412_2',
    '食品安全委員会「食品により媒介される感染症等に関する文献調査報告書」抜粋（日本海裂頭条虫：成虫の全長5〜10m、第1中間宿主ケンミジンコ、第2中間宿主サクラマス・カラフトマス／トキソプラズマ：ネコが終宿主） https://www.fsc.go.jp/sonota/hazard/H22_26.pdf ・ https://www.fsc.go.jp/sonota/hazard/H21_24.pdf',
    'MSDマニュアル プロフェッショナル版「回虫症」（雌の成虫20〜35cm、1日約200,000個の虫卵）',
    '山梨県 教育委員会フォトニュース「地方病をのりこえて」（病原体の発見 1904年、流行終息宣言 1996年） https://www.pref.yamanashi.jp/kyouiku-kikaku/photonews/tihoubyouwonorikoete.html',
    '鳥栖市の資料・藤木篤「環境保全と公衆衛生の相反」（ミヤイリガイ発見 1913年、用水路のコンクリート化・殺貝剤）※本文は未確認のため「めやす」',
    '目黒寄生虫館（日本海裂頭条虫 8.8mの標本の展示）※報道記事での確認のため「めやす」 https://www.kiseichu.org/',
    '文部科学省「中学校学習指導要領（平成29年告示）解説 理科編」（生物と環境、食物連鎖）',
]

STAGE = r"""
<style>
#kpWrap{position:relative;border-radius:16px;overflow:hidden;border:1px solid var(--line);background:#9fd8a8;touch-action:manipulation;margin-top:6px}
#kp{display:block;width:100%;aspect-ratio:16/10;cursor:pointer}
.kp-play{position:absolute;left:8px;top:8px;display:flex;gap:5px;flex-wrap:wrap;max-width:calc(100% - 16px)}
.kp-play button{border:0;border-radius:999px;background:rgba(20,40,30,.72);color:#fff;font:inherit;font-weight:800;font-size:12.5px;padding:8px 12px;min-height:34px;cursor:pointer}
.kp-play button.on{background:#fbbf24;color:#111}
.kp-msg{position:absolute;left:50%;bottom:10px;transform:translateX(-50%);background:rgba(20,40,30,.86);color:#fff;font-size:12.5px;font-weight:700;border-radius:12px;padding:6px 14px;max-width:92%;text-align:center;pointer-events:none;opacity:0;transition:opacity .3s}
.kp-msg.show{opacity:1}
.kp-info{position:absolute;right:8px;top:8px;background:rgba(255,255,255,.94);color:#1f2937;border-radius:12px;padding:7px 11px;font-size:12.5px;font-weight:700;line-height:1.55;max-width:56%;box-shadow:0 2px 8px rgba(0,0,0,.15)}
.kp-info[hidden]{display:none}
.kp-over{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;background:rgba(15,35,25,.7);color:#fff;text-align:center;padding:18px}
.kp-over[hidden]{display:none}
.kp-over b{font-size:22px}
.kp-over p{margin:0;font-size:14.5px;font-weight:700;max-width:460px;line-height:1.7}
.kp-over button{border:0;border-radius:999px;background:#fbbf24;color:#111;font:inherit;font-weight:800;font-size:15px;padding:11px 26px;cursor:pointer}
.kp-tap{font-size:12.5px;color:var(--ink-2);margin:6px 0 0}
.kp-sum{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;margin-top:10px}
.kp-sum div{background:#f0f7ee;border-radius:12px;padding:10px 4px;text-align:center;min-width:0}
.kp-sum b{display:block;font-size:19px;color:#2f6b3a;font-variant-numeric:tabular-nums;white-space:nowrap}
.kp-sum b small{font-size:11px}
.kp-sum span{font-size:11.5px;color:var(--ink-2);font-weight:700;display:block;line-height:1.35}
.kp-note{font-size:13.5px;color:var(--ink);background:#f0f7ee;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700}
#resultPanel h2.kp-h{margin:26px 0 10px;padding:0;border:0;font-size:18px;font-weight:800;letter-spacing:0;color:var(--ink)}
.kp-hint{font-size:13px;color:var(--ink-2);margin:0 0 8px}
.kp-design{display:grid;grid-template-columns:minmax(230px,300px) minmax(0,1fr);gap:18px;align-items:start}
.kp-pv{min-width:0}
#kpPv{display:block;width:100%;aspect-ratio:3/2;border-radius:14px;border:1px solid var(--line)}
.kp-name{display:flex;gap:6px;margin-top:8px}
.kp-name input{flex:1;min-width:0;border:1.5px solid var(--line);border-radius:10px;padding:9px 12px;font:inherit;font-size:15px;font-weight:800}
.kp-btns{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.kp-btns button,.kp-seg button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 12px;min-height:38px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink)}
.kp-btns button.main{background:#2f6b3a;border-color:#2f6b3a;color:#fff;flex:1 1 100%;padding:11px 13px;font-size:14.5px}
.kp-btns button.main.dirty{box-shadow:0 0 0 4px rgba(251,191,36,.6)}
.kp-seg{display:flex;flex-wrap:wrap;gap:6px}
.kp-seg button.on{background:#2f6b3a;border-color:#2f6b3a;color:#fff}
.kp-r{margin-top:10px;border-radius:12px;padding:9px 12px;background:#f0f7ee;font-size:12.5px;font-weight:700;color:var(--ink-2);line-height:1.5}
.kp-r b{font-size:22px;font-variant-numeric:tabular-nums;margin-right:6px}
.kp-r.lo b{color:#b91c1c}.kp-r.mid b{color:#b45309}.kp-r.hi b{color:#15803d}
.kp-r .warn{display:block;color:#9a3412;margin-top:3px}
.kp-meter{margin-top:10px;display:grid;gap:5px}
.kp-meter div{display:grid;grid-template-columns:122px 1fr;gap:8px;align-items:center;font-size:12px;font-weight:700;color:var(--ink-2)}
.kp-meter u{display:block;height:8px;border-radius:99px;background:#e5ede6;overflow:hidden;text-decoration:none}
.kp-meter u i{display:block;height:100%;border-radius:99px;background:#4ade80;transition:width .2s}
.kp-meter div.bad u i{background:#fb923c}
.kp-cols{display:grid;grid-template-columns:1fr 1fr;gap:2px 20px;min-width:0}
.kp-cols .field{margin-bottom:10px;min-width:0}
.kp-cols .field label{margin-bottom:4px}
.kp-cols .field.wide{grid-column:1/-1}
.kp-tip{font-size:11.5px;color:var(--ink-2);margin:3px 0 0;line-height:1.5}
#kpK_hue{-webkit-appearance:none;appearance:none;background:linear-gradient(90deg,hsl(0,70%,62%),hsl(60,70%,62%),hsl(120,70%,62%),hsl(180,70%,62%),hsl(240,70%,62%),hsl(300,70%,62%),hsl(360,70%,62%));border-radius:999px;height:12px;margin:8px 0}
#kpK_hue::-webkit-slider-thumb{-webkit-appearance:none;appearance:none;width:24px;height:24px;border-radius:50%;background:#fff;border:3px solid #334155;cursor:pointer}
#kpK_hue::-moz-range-thumb{width:20px;height:20px;border-radius:50%;background:#fff;border:3px solid #334155;cursor:pointer}
#kpG{display:block;width:100%;height:180px;margin-top:6px}
.kp-leg{display:flex;flex-wrap:wrap;gap:4px 12px;margin-top:4px;font-size:12px;font-weight:700;color:var(--ink-2)}
.kp-leg i{display:inline-block;width:14px;height:4px;border-radius:2px;vertical-align:3px;margin-right:4px}
.kp-leg i.dash{background:repeating-linear-gradient(90deg,currentColor 0 4px,transparent 4px 7px)!important;height:3px}
#kpCyc{display:block;width:100%;aspect-ratio:16/9;border-radius:14px;border:1px solid var(--line);background:#fffdf6}
.kp-cycc{font-size:13px;color:var(--ink-2);margin:6px 0 0;font-weight:700}
.kp-real{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px;margin-top:8px}
.kp-rc{border:1.5px solid var(--line);border-radius:12px;padding:8px;background:#fff;min-width:0;position:relative}
.kp-rc.near{border-color:#2f6b3a;box-shadow:0 0 0 2px #bbf7d0}
.kp-rc .bd{display:none;position:absolute;right:8px;top:8px;background:#2f6b3a;color:#fff;font-size:11px;font-weight:800;border-radius:999px;padding:2px 8px}
.kp-rc.near .bd{display:block}
.kp-rc h3{margin:0 0 2px;font-size:15px}
.kp-rc.near h3{padding-right:86px}
.kp-rc .kd{font-size:11.5px;color:var(--ink-2);font-weight:700}
.kp-rc canvas{display:block;width:100%;aspect-ratio:16/11;border-radius:8px;background:#fffdf6;margin:6px 0}
.kp-rc p{margin:0;font-size:12.5px;line-height:1.6}
.kp-rc ul{margin:5px 0 0;padding-left:18px;font-size:12px;line-height:1.55;color:var(--ink-2)}
.kp-cbtn{display:flex;gap:5px;margin-top:7px}
.kp-cbtn button{flex:1;border:1px solid var(--line);background:#f8fafc;border-radius:8px;padding:8px 2px;min-height:36px;font:inherit;font-size:12px;white-space:nowrap;font-weight:800;cursor:pointer}
.kp-cbtn button[data-a=del]{flex:0 0 40px}
.kp-book{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:10px;margin-top:8px}
.kp-card{border:1.5px solid var(--line);border-radius:12px;padding:6px;background:#fff;text-align:center;min-width:0}
.kp-card canvas{display:block;width:100%;aspect-ratio:3/2;border-radius:8px}
.kp-card b{display:block;font-size:13.5px;margin-top:4px;word-break:break-all}
.kp-card span{display:block;font-size:11px;color:var(--ink-2);line-height:1.45}
article.article .seo-refs li{overflow-wrap:anywhere;word-break:break-all}
.kp-cols input[type=range]{margin-left:0;margin-right:0}
#resultPanel:fullscreen,#resultPanel:-webkit-full-screen{overflow:auto;padding:16px;background:var(--bg,#faf8f3)}
@media (max-width:700px){.kp-design{grid-template-columns:1fr}}
@media (max-width:560px){.kp-sum{grid-template-columns:repeat(3,1fr)}.kp-sum div:nth-child(n+4){grid-column:span 1}.kp-cols{grid-template-columns:1fr}.kp-play button{padding:7px 10px;font-size:12px}.kp-over b{font-size:19px}.kp-over p{font-size:13px}.kp-info{max-width:70%;top:auto;bottom:8px;font-size:12px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <div id="kpWrap">
      <canvas id="kp" aria-label="池と草地で、寄生虫が宿主にうつっていくようすの絵"></canvas>
      <div class="kp-play"><button type="button" id="kpPlay">⏸ 止める</button><button type="button" data-sp="1" class="on">×1</button><button type="button" data-sp="4">×4</button><button type="button" data-sp="16">×16</button><button type="button" id="kpFs" hidden>⛶ 全画面</button></div>
      <div class="kp-info" id="kpInfo" hidden></div>
      <div class="kp-msg" id="kpMsg"></div>
      <div class="kp-over" id="kpOver" hidden><b id="kpOverT">絶えました</b><p id="kpWhy"></p><button type="button" id="kpAgain">🔄 もう一度</button></div>
    </div>
    <p class="kp-tap">👆 宿主（巻貝・小魚・鳥・けもの）をタップすると、中に何びき入っているかが見られます。色の点が寄生虫、青い輪が免疫です。</p>
    <div class="kp-sum">
      <div><b id="kpDay">0</b><span>経過した日数</span></div>
      <div><b id="kpNA">0</b><span>池の生きもの<br>（寄生/全体）</span></div>
      <div><b id="kpNB">0</b><span>鳥・けもの<br>（寄生/全体）</span></div>
      <div><b id="kpNP">0</b><span>寄生虫の数</span></div>
      <div><b id="kpRn">-</b><span>いまのR<br>（うつる数）</span></div>
    </div>
    <p class="kp-note" id="kpNote">🦠 寄生虫を放しました。</p>

    <h2 class="kp-h">② 寄生虫を設計する</h2>
    <div class="kp-design">
      <div class="kp-pv">
        <canvas id="kpPv" aria-label="設計した寄生虫の模式図"></canvas>
        <div class="kp-name"><input id="kpName" type="text" maxlength="16" aria-label="寄生虫の名前"></div>
        <div class="kp-btns">
          <button type="button" class="main" id="kpGo">🦠 この寄生虫を放す</button>
          <button type="button" id="kpRand">🎲 おまかせ</button>
          <button type="button" id="kpSave">📖 図かんに保存</button>
        </div>
        <div class="kp-r" id="kpRbox"><b id="kpR0">-</b><span id="kpR0t"></span></div>
        <div class="kp-meter" id="kpMeter"></div>
      </div>
      <div class="kp-cols" id="kpGenes"></div>
    </div>

    <h2 class="kp-h">③ 池と草地の環境（いつでも変えられます）</h2>
    <div class="kp-cols">
      <div class="field"><label>🛡 宿主の免疫</label><div class="kp-seg" id="kpImm"><button type="button" data-v="1" class="on">あり</button><button type="button" data-v="0">なし</button></div><p class="kp-tip">「あり」だと、寄生されるたびに少しずつ効くようになる</p></div>
      <div class="field"><label>🐌 宿主の数 <span class="hint">（<b id="kpV_hosts"></b>）</span></label><input type="range" id="kpE_hosts" min="50" max="150" step="10" value="100" aria-label="宿主の数"><p class="kp-tip">変えると、はじめからやり直します</p></div>
    </div>

    <h2 class="kp-h">④ 宿主と寄生虫の数の変化</h2>
    <canvas id="kpG" aria-label="宿主と寄生虫の数の変化のグラフ"></canvas>
    <div class="kp-leg"><span><i style="background:#2b7bb9"></i>池の生きもの</span><span style="color:#2b7bb9"><i class="dash"></i>うち寄生</span><span><i style="background:#c2410c"></i>鳥・けもの</span><span style="color:#c2410c"><i class="dash"></i>うち寄生</span><span><i id="kpLegP" style="background:#a21caf"></i>寄生虫の数（右の目もり）</span></div>

    <h2 class="kp-h">⑤ 生活環（宿主をどうわたるか）</h2>
    <canvas id="kpCyc" aria-label="生活環の図"></canvas>
    <p class="kp-cycc" id="kpCycC"></p>
    <div class="kp-btns"><button type="button" id="kpCycMine">🦠 自分の寄生虫の生活環を見る</button></div>

    <h2 class="kp-h">⑥ 実在の寄生虫とくらべる</h2>
    <p class="kp-hint">つまみの位置で大まかにくらべて、あなたの設計にいちばん近いものに印がつきます。「この設計でためす」は、つまみをそのカードに近い位置にします（数字は遊びやすくするためのめやすです）。</p>
    <div class="kp-real" id="kpReal"></div>

    <h2 class="kp-h">⑦ 図かん</h2>
    <p class="kp-hint">「📖 図かんに保存」で12種まで保存できます（このブラウザの中だけ）。</p>
    <p class="kp-hint" id="kpBookEmpty">まだ何も保存されていません。</p>
    <div class="kp-book" id="kpBook"></div>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で寄生虫をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
(() => {
  const $ = id => document.getElementById(id);
  const cv = $('kp'), ctx = cv.getContext('2d');
  const TAU = Math.PI * 2;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const gn = () => { let u = 0, v = 0; while (!u) u = Math.random(); while (!v) v = Math.random(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(TAU * v); };
  function pois(l) { if (!(l > 0)) return 0; if (l > 40) return Math.max(0, Math.round(l + Math.sqrt(l) * gn())); const L = Math.exp(-l); let k = 0, p = 1; do { k++; p *= Math.random(); } while (p > L); return k - 1; }
  function binom(n, p) { if (n <= 0 || !(p > 0)) return 0; if (p >= 1) return n; if (n > 40) return clamp(Math.round(n * p + Math.sqrt(n * p * (1 - p)) * gn()), 0, n); let k = 0; for (let i = 0; i < n; i++) if (Math.random() < p) k++; return k; }
  function esc(s) { return String(s).replace(/[&<>"']/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch])); }

  // ---------- 設計（つまみ） ----------
  const LIVE = [['in', '体の中'], ['out', '体の外（ノミ・ダニ型）']];
  const ROUTE = [['eat', '食べられてうつる'], ['water', '水の中を泳いでうつる'], ['vector', '虫に運んでもらう'], ['touch', 'ふれてうつる']];
  const CYC = [[1, '1種類だけ'], [2, '中間宿主→終宿主']];
  const LOOK = [['himo', 'ひも型'], ['hira', 'ひらたい型'], ['maru', 'まる型']];
  const SL = [
    ['egg', 'たまごの数', null, '多いほどうつりやすいが、作るのに宿主の栄養を使う'],
    ['take', '宿主から取る栄養', ['少し', 'ふつう', 'たくさん'], '多いほどたまごを作れるが、宿主が弱って死にやすい'],
    ['manip', '宿主をあやつる力', ['弱い', 'ふつう', '強い'], '中間宿主が終宿主に食べられやすくなる（そのぶん、たまごがへる）'],
    ['size', '体の大きさ', ['小さい', 'ふつう', '大きい'], '大きいと長生きでたまごも多いが、害も大きい'],
  ];
  const ROUTE_TIP = { eat: 'たまごが、ふんや土にまじって食べられる', water: '幼虫が水の中を泳いで宿主に入る（陸の動物には入りにくい）', vector: 'カなどの虫が運ぶ。宿主が少なくても見つけやすい', touch: '宿主どうしがふれ合うとうつる。宿主が多いとうつりやすい' };
  const clone = g => Object.assign({}, g);
  let design = { live: 'in', route: 'eat', cyc: 2, egg: .5, take: .4, manip: .4, size: .5, hue: 22, look: 'himo' }, nameEdited = false, dirty = false;
  function randGenes() {
    const R = Math.random, pk = a => a[Math.floor(R() * a.length)][0];
    const live = R() < .25 ? 'out' : 'in';
    return { live, route: live === 'out' ? (R() < .6 ? 'touch' : 'vector') : pk(ROUTE), cyc: R() < .6 ? 2 : 1, egg: +(.3 + R() * .65).toFixed(2), take: +(.18 + R() * .62).toFixed(2), manip: +(R() * .9).toFixed(2), size: +(R()).toFixed(2), hue: Math.floor(R() * 360), look: pk(LOOK) };
  }
  const eggN = e => Math.pow(10, 1 + 5 * e);
  function fmtN(n) { if (n >= 1e4) { const m = n / 1e4; return (m >= 10 ? Math.round(m) : +m.toFixed(1)) + '万'; } if (n >= 1000) return (Math.round(n / 100) * 100).toLocaleString('ja-JP'); return String(Math.round(n)); }
  const lv3 = (v, a) => a[v < .34 ? 0 : v < .67 ? 1 : 2];
  function autoName(g) {
    const pre = g.manip > .62 ? 'あやつり' : g.take > .72 ? 'くいしんぼ' : g.egg > .78 ? 'たまご' : g.take < .22 ? 'ひかえめ' : g.size > .8 ? 'おおきな' : g.size < .2 ? 'ちびっこ' : '';
    const body = g.live === 'out' ? 'ダニ' : { himo: 'ヒモ', hira: 'ヒラ', maru: 'マル' }[g.look];
    return pre + body + ['ムシ', 'チュウ', 'ぴょん', 'ムシ', 'すけ', 'りん'][Math.floor(g.hue / 60) % 6];
  }

  // ---------- モデル（係数は遊びやすくするために置いた値） ----------
  const EFF = { in: { eat: [1, .8], water: [1.3, .25], vector: [.15, .8], touch: [.4, .9] }, out: { eat: [.5, .4], water: [.5, .15], vector: [.2, 1], touch: [.5, 1.3] } };
  const DEC = { eat: .03, water: .5, vector: .25, touch: 1 };
  const B0 = 2e-4, PRED = .006, IMR = .6, IMC = .015;
  const HB = { A: { K: 40, r: .08, mu: 1 / 90 }, B: { K: 14, r: .02, mu: 1 / 300 } };
  const env = { imm: 1, hosts: 100 };
  const KK = k => Math.max(4, Math.round(HB[k].K * env.hosts / 100));
  function par(g) {
    const out = g.live === 'out', t = g.take, s = g.size, e = g.egg, m = g.manip;
    const f = Math.pow(10, .45 + 2.25 * e) * Math.pow(.15 + t, .7) * (.6 + .8 * s) * (1 - .4 * m);
    const hB = .0025 * (.1 + 2.2 * Math.pow(t, 1.5)) * (.6 + .8 * s) * (.7 + .6 * e) * (out ? .7 : 1);
    const d = DEC[g.route], eff = EFF[g.live][g.route], k1 = g.cyc === 1 ? .25 : 1, man = g.cyc === 1 ? 1 + .8 * m : 1;
    const src = g.cyc === 2 ? 'B' : (g.route === 'water' ? 'A' : 'B');
    return {
      f, hA: hB * 2.5, hB, muA: 1 / (60 + 200 * s), muB: 1 / (40 + 200 * s), groom: out ? .008 + .012 * s : 0, d,
      bA: B0 * eff[0] * d / .03 * k1 * man, bB: B0 * eff[1] * d / .03 * k1 * man, immK: (out ? .002 : .006) * (.4 + t),
      src, tgt: g.cyc === 2 ? 'A' : src, xfer: (out ? .3 : 1) * .8, mExtra: g.cyc === 1 ? .003 * m : 0, predM: g.cyc === 2 ? 1 + 6 * m : 1,
    };
  }
  // うつる数 R（モデルの式からの見こみ）。nA,nB は宿主の数／満員の数、iA,iB は免疫の平均
  function calcR(g, nA, nB, iA, iB) {
    const p = par(g), sA = p.src === 'A';
    const imS = sA ? iA : iB, imT = p.tgt === 'A' ? iA : iB;
    const muH = HB[p.src].mu + (sA ? PRED * nB : 0) + p.mExtra, h = sA ? p.hA : p.hB, mu = (sA ? p.muA : p.muB) + p.groom + IMC * imS;
    const tau = 1 / (mu + muH + h), beta = p.tgt === 'A' ? p.bA : p.bB, dens = g.route === 'vector' ? (p.tgt === 'A' ? (nA > 0 ? 1 : 0) : (nB > 0 ? 1 : 0)) : (p.tgt === 'A' ? nA : nB);
    let R = p.f * tau * beta * dens * (1 - IMR * imT) / p.d;
    if (g.cyc === 2) { const rate = PRED * nB * p.predM; R *= rate / (rate + HB.A.mu + p.hA + p.muA + p.groom + IMC * iA) * p.xfer * (1 - IMR * iB); }
    return R;
  }

  // ---------- 世界 ----------
  let WW = 960, WH = 600, Y0 = 130;
  const PD = { cx: 0, cy: 0, rx: 0, ry: 0 };
  function geo() { Y0 = WH * .22; PD.cx = WW * .37; PD.cy = WH * .63; PD.rx = WW * .33; PD.ry = WH * .3; }
  const inPond = (x, y, s) => { const u = (x - PD.cx) / (PD.rx * (s || 1)), v = (y - PD.cy) / (PD.ry * (s || 1)); return u * u + v * v < 1; };
  let simG = clone(design), simName = '', hosts = [], ghosts = [], fx = [], prt = [], pool = 0, day = 0, acc = 0, uid = 0;
  let endState = '', endWhy = '', hist = [], cnt = { harm: 0, other: 0, eaten: 0, newInf: 0 }, maxP = 0, everB = false, sel = null, nanSeen = false;
  let playing = true, speedX = 1;
  const DPS = 1.5;   // ×1 のとき 1秒あたりの日数
  function spot(sub, near) {
    for (let k = 0; k < 40; k++) {
      let x, y;
      if (near && k < 20) { x = near.x + (Math.random() - .5) * 60; y = near.y + (Math.random() - .5) * 40; }
      else if (sub === 'snail') { const a = Math.random() * TAU, r = Math.sqrt(Math.random()); x = PD.cx + Math.cos(a) * r * PD.rx * .85; y = PD.cy + PD.ry * (.15 + .7 * Math.random()); }
      else if (sub === 'fish') { const a = Math.random() * TAU, r = Math.sqrt(Math.random()) * .78; x = PD.cx + Math.cos(a) * r * PD.rx; y = PD.cy + Math.sin(a) * r * PD.ry; }
      else if (sub === 'bird') { const a = -Math.PI * (.05 + .9 * Math.random()), r = 1.06 + Math.random() * .16; x = PD.cx + Math.cos(a) * r * PD.rx; y = PD.cy + Math.sin(a) * r * PD.ry; if (Math.random() < .35) { x = WW * (.74 + Math.random() * .22); y = Y0 + 30 + Math.random() * (WH - Y0 - 60); } }
      else { x = WW * (.72 + Math.random() * .25); y = Y0 + 30 + Math.random() * (WH - Y0 - 55); }
      x = clamp(x, 18, WW - 18); y = clamp(y, Y0 + 16, WH - 14);
      const ip = inPond(x, y, sub === 'snail' ? .92 : sub === 'fish' ? .9 : 1.08);
      if ((sub === 'snail' || sub === 'fish') === ip) return [x, y];
    }
    return sub === 'snail' || sub === 'fish' ? [PD.cx, PD.cy] : [WW * .85, WH * .6];
  }
  function mkHost(k, near) {
    const sub = k === 'A' ? (Math.random() < .5 ? 'snail' : 'fish') : (Math.random() < .5 ? 'bird' : 'beast');
    const [x, y] = spot(sub, near);
    const h = { k, sub, L: 0, imm: 0, age: 0, id: ++uid, x, y, tx: x, ty: y, wt: Math.random() * 3, ph: Math.random() * TAU, dir: Math.random() < .5 ? -1 : 1, pop: .6, sz: .85 + Math.random() * .3, fl: 0, dead: null, hue: Math.random() };
    return h;
  }
  function reset(o) {
    o = o || {};
    simG = clone(design); simName = curName();
    hosts = []; ghosts = []; fx = []; prt = []; pool = 0; day = 0; acc = 0; endState = ''; endWhy = ''; hist = []; cnt = { harm: 0, other: 0, eaten: 0, newInf: 0 }; maxP = 0; sel = null; nanSeen = false;
    const nA = Math.round(KK('A') * .82), nB = Math.round(KK('B') * .86);
    for (let i = 0; i < nA; i++) { const h = mkHost('A'); h.age = Math.random() * 60; h.pop = 0; hosts.push(h); }
    for (let i = 0; i < nB; i++) { const h = mkHost('B'); h.age = Math.random() * 200; h.pop = 0; hosts.push(h); }
    const p = par(simG), src = hosts.filter(h => h.k === p.src), n = Math.min(src.length, o.n || 3);
    for (let i = 0; i < n; i++) { src[i].L = 2; src[i].fl = 1; }
    everB = true;
    record(); $('kpOver').hidden = true; $('kpInfo').hidden = true; playing = true; updPlay(); uiT = 0; gT = 0;
    dirty = false; $('kpGo').classList.remove('dirty');
  }
  function totalL() { let s = 0; for (const h of hosts) s += h.L; return s; }
  function simDay() {
    if (endState) return;
    day++;
    const g = simG, p = par(g), KA = KK('A'), KB = KK('B');
    let A = hosts.filter(h => h.k === 'A'), B = hosts.filter(h => h.k === 'B');
    // たまご・幼虫が外へ（たまり場 pool は、たまごがどれだけ外にあるかの量）
    let out = 0; for (const h of hosts) if (h.k === p.src && h.L > 0) out += h.L * p.f;
    pool = pool * (1 - p.d) + out;
    // 外から宿主へ
    const T = p.tgt === 'A' ? A : B, beta = p.tgt === 'A' ? p.bA : p.bB, norm = g.route === 'vector' ? Math.max(1, T.length) : (p.tgt === 'A' ? KA : KB);
    const lam = beta * pool / norm;
    for (const h of T) { const n = pois(lam * (1 - IMR * h.imm)); if (n) { if (!h.L) cnt.newInf++; h.L = Math.min(999, h.L + n); h.fl = 1; } }
    // 池の生きものが鳥・けものに食べられる（中間宿主→終宿主）
    const nB = B.length / KB;
    if (B.length) for (const a of A) {
      if (Math.random() < PRED * nB * (a.L > 0 ? p.predM : 1)) {
        a.dead = 'eaten'; cnt.eaten++; const b = B[(Math.random() * B.length) | 0];
        let n = 0; if (g.cyc === 2 && a.L > 0) { n = binom(a.L, p.xfer * (1 - IMR * b.imm)); if (n) { if (!b.L) cnt.newInf++; b.L = Math.min(999, b.L + n); b.fl = 1; } }
        fx.push({ k: 'eat', x: a.x, y: a.y, b, t: 0, inf: n > 0 });
      }
    }
    // 寄生虫の寿命・免疫・宿主の死
    for (const h of hosts) {
      if (h.dead) continue; h.age++;
      const isA = h.k === 'A';
      if (h.L > 0) h.L -= binom(h.L, Math.min(1, (isA ? p.muA : p.muB) + p.groom + IMC * h.imm));
      if (env.imm) { if (h.L > 0) h.imm += p.immK * (1 - h.imm); h.imm -= .002 * h.imm; } else h.imm = 0;
      const harm = h.L > 0 ? 1 - Math.exp(-(isA ? p.hA : p.hB) * h.L) + p.mExtra : 0;
      if (Math.random() < harm) { h.dead = 'harm'; cnt.harm++; } else if (Math.random() < HB[h.k].mu) { h.dead = 'other'; cnt.other++; }
    }
    for (let i = hosts.length - 1; i >= 0; i--) { const h = hosts[i]; if (h.dead) { if (h === sel) sel = null; if (h.dead !== 'eaten') ghosts.push({ h, t: 0 }); else fx.push({ k: 'puff', x: h.x, y: h.y, t: 0 }); hosts[i] = hosts[hosts.length - 1]; hosts.pop(); } }
    // 宿主が生まれる（寄生虫が多いと子どもを残しにくい）
    for (const k of ['A', 'B']) {
      const list = hosts.filter(h => h.k === k), N = list.length, Kk = KK(k); let nb = 0;
      for (const h of list) { const w = Math.max(.1, 1 - .08 * g.take * h.L * (1 + g.size)); if (Math.random() < HB[k].r * Math.max(0, 1 - N / Kk) * w) nb++; }
      for (let i = 0; i < nb; i++) hosts.push(mkHost(k, list[(Math.random() * N) | 0]));
    }
    record();
    // 終わりの判定
    A = hosts.filter(h => h.k === 'A'); B = hosts.filter(h => h.k === 'B');
    const need = g.cyc === 2 ? [['B', '鳥・けもの（終宿主）'], ['A', '池の生きもの（中間宿主）']] : [[p.src, p.src === 'A' ? '池の生きもの' : '鳥・けもの']];
    for (const [k, lab] of need) if (!(k === 'A' ? A : B).length) { endState = 'collapse'; endWhy = `寄生虫に弱らされて、${lab}がいなくなりました。宿主がいないと、寄生虫も子どもを残せません。宿主から取る栄養をへらしてみましょう。`; break; }
    if (!endState) {
      const tl = totalL(), T2 = p.tgt === 'A' ? A : B, left = pool * (p.tgt === 'A' ? p.bA : p.bB) * T2.length / (g.route === 'vector' ? Math.max(1, T2.length) : (p.tgt === 'A' ? KA : KB)) / p.d;
      if (tl === 0 && left < .3) { endState = 'extinct'; endWhy = whyExtinct(); }
    }
    if (endState) { $('kpOverT').textContent = endState === 'collapse' ? '共倒れになりました' : '寄生虫が絶えました'; $('kpWhy').textContent = endWhy; $('kpOver').hidden = false; uiT = 0; gT = 0; }
  }
  function whyExtinct() {
    const g = simG, R0 = calcR(g, .82, .86, 0, 0), p = par(g);
    if (R0 < 1) {
      if (g.cyc === 1 && g.route === 'water' && false) return '';
      if (g.take < .25) return '宿主から取る栄養が少なすぎて、たまごを十分に作れませんでした。うつる数 R が1より小さかったので、広がれませんでした。';
      if (g.egg < .3) return 'たまごが少なすぎて、次の宿主にたどりつけませんでした。うつる数 R が1より小さかったので、広がれませんでした。';
      if (g.cyc === 2 && g.manip < .2) return '中間宿主が終宿主になかなか食べられず、生活環がつながりませんでした。あやつる力を強くするか、たまごをふやしてみましょう。';
      if (g.live === 'out' && (g.route === 'eat' || g.route === 'water')) return '体の外にすむ寄生虫は、食べられたり泳いだりしてうつるのが苦手です。「ふれてうつる」や「虫に運んでもらう」にしてみましょう。';
      if (g.route === 'water' && p.tgt === 'B') return '泳ぐ幼虫は、陸の鳥やけものにはたどりつきにくいようです。';
      return 'うつる数 R が1より小さく、宿主から宿主へのリレーが続きませんでした。';
    }
    const k = cnt.harm, o = cnt.other + cnt.eaten;
    if (k > 6 && k > o * .4) return '宿主を弱らせすぎて、次へうつる前に宿主が死んでしまうことが多くありました。';
    let im = 0, n = 0; for (const h of hosts) { im += h.imm; n++; } if (n && im / n > .3) return '宿主の免疫が効くようになって、寄生虫が追い出されてしまいました。';
    return 'はじめの数が少ないうちに、たまたまリレーがとぎれてしまいました（数が少ないときは運にも左右されます）。もう一度ためしてみましょう。';
  }
  let histStep = 1;
  function record() {
    let a = 0, ai = 0, b = 0, bi = 0, ia = 0, ib = 0; for (const h of hosts) { if (h.k === 'A') { a++; if (h.L) ai++; ia += h.imm; } else { b++; if (h.L) bi++; ib += h.imm; } }
    const P = totalL(); if (P > maxP) maxP = P;
    if (day % histStep === 0) { hist.push({ d: day, a, ai, b, bi, P }); if (hist.length > 600) { hist = hist.filter((q, i) => i % 2 === 0); histStep *= 2; } }
    curR = calcR(simG, a / KK('A'), b / KK('B'), a ? ia / a : 0, b ? ib / b : 0);
    if (curR !== curR) nanSeen = true;
  }
  let curR = 0;

  // ---------- 描く ----------
  let dpr = 1, S = 1, bg = null;
  function size() {
    const w = cv.clientWidth || 600; dpr = Math.min(2, window.devicePixelRatio || 1);
    const mob = w < 520, nW = mob ? 540 : 960, nH = mob ? 660 : 600, W = Math.round(w * dpr), Hh = Math.round(w * nH / nW * dpr);
    if (cv.width === W && cv.height === Hh && nW === WW && nH === WH && bg) return;
    cv.style.aspectRatio = nW + '/' + nH; cv.width = W; cv.height = Hh;
    if (nW !== WW || nH !== WH) { const fx2 = nW / WW, fy = nH / WH; for (const h of hosts) { h.x *= fx2; h.y *= fy; h.tx *= fx2; h.ty *= fy; } }
    WW = nW; WH = nH; S = W / WW; geo(); buildScene();
    for (const h of hosts) { const sub = h.sub, ok = (sub === 'snail' || sub === 'fish') === inPond(h.x, h.y, 1); if (!ok) { const q = spot(sub); h.x = h.tx = q[0]; h.y = h.ty = q[1]; } }
  }
  function buildScene() {
    const W = cv.width, Hh = cv.height, R = rng(20261204);
    bg = document.createElement('canvas'); bg.width = W; bg.height = Hh; const b = bg.getContext('2d'); b.setTransform(S, 0, 0, S, 0, 0);
    const sky = b.createLinearGradient(0, 0, 0, Y0); sky.addColorStop(0, '#bfe6ff'); sky.addColorStop(1, '#eaf7ff'); b.fillStyle = sky; b.fillRect(0, 0, WW, Y0 + 2);
    b.fillStyle = 'rgba(255,255,255,.9)'; for (const [x, y, r] of [[.15, .08, 22], [.22, .07, 16], [.62, .1, 20], [.7, .085, 26], [.78, .1, 17]]) { b.beginPath(); b.arc(WW * x, WH * y, r, 0, TAU); b.fill(); }
    b.fillStyle = '#a7d3a0'; b.beginPath(); b.moveTo(0, Y0); for (let x = 0; x <= WW; x += 20) b.lineTo(x, Y0 - 18 - 16 * Math.sin(x * .008 + 1) - 8 * Math.sin(x * .021)); b.lineTo(WW, Y0 + 2); b.lineTo(0, Y0 + 2); b.closePath(); b.fill();
    const gr = b.createLinearGradient(0, Y0, 0, WH); gr.addColorStop(0, '#9fd38f'); gr.addColorStop(1, '#6fb267'); b.fillStyle = gr; b.fillRect(0, Y0, WW, WH - Y0);
    for (let i = 0; i < 260; i++) { const x = R() * WW, y = Y0 + 6 + R() * (WH - Y0); if (inPond(x, y, 1.04)) continue; b.strokeStyle = `rgba(40,110,50,${.25 + R() * .3})`; b.lineWidth = 1.4; b.beginPath(); b.moveTo(x, y); b.lineTo(x + (R() - .5) * 4, y - 5 - R() * 6); b.stroke(); }
    for (let i = 0; i < 16; i++) { const x = R() * WW, y = Y0 + 20 + R() * (WH - Y0 - 30); if (inPond(x, y, 1.1)) continue; b.fillStyle = ['#fde047', '#fff', '#f9a8d4'][i % 3]; for (let j = 0; j < 5; j++) { b.beginPath(); b.arc(x + Math.cos(j * 1.257) * 3, y + Math.sin(j * 1.257) * 3, 2.4, 0, TAU); b.fill(); } b.fillStyle = '#f59e0b'; b.beginPath(); b.arc(x, y, 1.8, 0, TAU); b.fill(); }
    // 池
    b.save(); b.translate(PD.cx, PD.cy);
    b.fillStyle = '#c9b48a'; b.beginPath(); b.ellipse(0, 0, PD.rx * 1.05, PD.ry * 1.06, 0, 0, TAU); b.fill();
    const pg = b.createRadialGradient(0, -PD.ry * .3, PD.ry * .2, 0, 0, PD.rx); pg.addColorStop(0, '#7cc8e6'); pg.addColorStop(1, '#3a8fb8'); b.fillStyle = pg; b.beginPath(); b.ellipse(0, 0, PD.rx, PD.ry, 0, 0, TAU); b.fill();
    b.fillStyle = 'rgba(60,90,70,.25)'; b.beginPath(); b.ellipse(0, PD.ry * .55, PD.rx * .8, PD.ry * .35, 0, 0, TAU); b.fill();
    b.strokeStyle = 'rgba(255,255,255,.45)'; b.lineWidth = 2; for (let i = 0; i < 4; i++) { b.beginPath(); b.ellipse(-PD.rx * .3 + i * PD.rx * .2, -PD.ry * .55 + i * 9, 18, 4, 0, 0, TAU); b.stroke(); }
    b.restore();
    // あし
    for (let i = 0; i < 22; i++) { const a = -Math.PI * (.62 + R() * .5), x = PD.cx + Math.cos(a) * PD.rx * (1 + R() * .06), y = PD.cy + Math.sin(a) * PD.ry * (1 + R() * .05); b.strokeStyle = `hsl(${95 + R() * 30},45%,${30 + R() * 12}%)`; b.lineWidth = 2.2; b.beginPath(); b.moveTo(x, y); b.quadraticCurveTo(x + (R() - .5) * 8, y - 20, x + (R() - .5) * 12, y - 34 - R() * 16); b.stroke(); }
    // 岩
    for (const [fx2, fy, rw, rh] of [[.82, .9, 34, 18], [.92, .5, 22, 13]]) { const x = WW * fx2, y = WH * fy; b.fillStyle = '#94a3b8'; b.beginPath(); b.ellipse(x, y, rw, rh, 0, Math.PI, TAU); b.fill(); b.fillStyle = 'rgba(255,255,255,.3)'; b.beginPath(); b.ellipse(x - rw * .3, y - rh * .6, rw * .3, rh * .2, 0, 0, TAU); b.fill(); }
  }
  // 宿主の絵（かわいめの模式図）
  function drawHost(c, h, x, y, k, alpha, dead) {
    c.save(); c.translate(x, y); c.scale(h.dir * k, k); if (alpha != null) c.globalAlpha = alpha;
    const ln = 'rgba(30,40,40,.75)';
    c.lineJoin = 'round'; c.lineCap = 'round'; c.lineWidth = 1.4; c.strokeStyle = ln;
    if (h.sub === 'snail') {
      c.fillStyle = dead ? '#cbd5e1' : '#e9c46a'; c.beginPath(); c.ellipse(-1, 6, 13, 4.5, 0, 0, TAU); c.fill(); c.stroke();
      c.beginPath(); c.moveTo(9, 3); c.lineTo(13, -5); c.moveTo(7, 3); c.lineTo(9, -6); c.stroke();
      c.fillStyle = dead ? '#94a3b8' : '#a0522d'; c.beginPath(); c.arc(-3, -1, 9, 0, TAU); c.fill(); c.stroke();
      c.strokeStyle = 'rgba(255,230,190,.8)'; c.beginPath(); for (let a = 0; a < 9; a += .3) { const r = 7.5 - a * .78, px = -3 + Math.cos(a) * r, py = -1 + Math.sin(a) * r; a ? c.lineTo(px, py) : c.moveTo(px, py); } c.stroke();
    } else if (h.sub === 'fish') {
      c.fillStyle = dead ? '#cbd5e1' : `hsl(${195 + h.hue * 35},45%,${70 + h.hue * 10}%)`;
      const w = Math.sin(h.ph * 3) * 3;
      c.beginPath(); c.moveTo(-10, 0); c.lineTo(-18, -6 + w); c.lineTo(-18, 6 + w); c.closePath(); c.fill(); c.stroke();
      c.beginPath(); c.ellipse(0, 0, 12, 6.5, 0, 0, TAU); c.fill(); c.stroke();
      c.fillStyle = '#fff'; c.beginPath(); c.arc(6, -1.5, 2.4, 0, TAU); c.fill(); c.fillStyle = '#111'; c.beginPath(); c.arc(6.6, -1.5, 1.2, 0, TAU); c.fill();
    } else if (h.sub === 'bird') {
      c.strokeStyle = '#b45309'; c.lineWidth = 2; c.beginPath(); c.moveTo(-2, 8); c.lineTo(-3, 20); c.moveTo(3, 8); c.lineTo(4, 20); c.stroke();
      c.strokeStyle = ln; c.lineWidth = 1.4;
      c.fillStyle = dead ? '#cbd5e1' : '#f1f5f9'; c.beginPath(); c.ellipse(0, 2, 12, 9, -.2, 0, TAU); c.fill(); c.stroke();
      c.beginPath(); c.moveTo(6, -2); c.quadraticCurveTo(10, -10, 9, -16); c.lineWidth = 5; c.strokeStyle = dead ? '#cbd5e1' : '#f1f5f9'; c.stroke(); c.lineWidth = 1.4; c.strokeStyle = ln;
      c.fillStyle = dead ? '#cbd5e1' : '#f8fafc'; c.beginPath(); c.arc(10, -17, 5, 0, TAU); c.fill(); c.stroke();
      c.fillStyle = '#f59e0b'; c.beginPath(); c.moveTo(14, -18); c.lineTo(23, -16); c.lineTo(14, -15); c.closePath(); c.fill();
      c.fillStyle = '#111'; c.beginPath(); c.arc(11.5, -18, 1.2, 0, TAU); c.fill();
      c.fillStyle = 'rgba(148,163,184,.6)'; c.beginPath(); c.ellipse(-3, 2, 7, 4, -.3, 0, TAU); c.fill();
    } else {
      const col = dead ? '#cbd5e1' : '#b7793f';
      c.fillStyle = col; c.beginPath(); c.ellipse(-14, -2, 7, 4, -.6, 0, TAU); c.fill(); c.stroke();
      c.beginPath(); c.ellipse(0, 3, 13, 8.5, 0, 0, TAU); c.fill(); c.stroke();
      c.fillRect(-9, 9, 3.5, 6); c.fillRect(5, 9, 3.5, 6);
      c.beginPath(); c.arc(11, -4, 7.5, 0, TAU); c.fill(); c.stroke();
      c.beginPath(); c.moveTo(7, -9); c.lineTo(8, -16); c.lineTo(12, -11); c.closePath(); c.fill(); c.stroke();
      c.fillStyle = dead ? '#e2e8f0' : '#f5deb3'; c.beginPath(); c.ellipse(15, -2, 4, 3, 0, 0, TAU); c.fill();
      c.fillStyle = '#111'; c.beginPath(); c.arc(12, -6, 1.3, 0, TAU); c.arc(18.6, -2.5, 1.3, 0, TAU); c.fill();
    }
    c.restore();
  }
  const HR = { snail: 11, fish: 11, bird: 16, beast: 15 };
  function moveHost(h, dt) {
    const sp = { snail: 5, fish: 34, bird: 16, beast: 24 }[h.sub] * Math.min(3, Math.sqrt(speedX));
    h.ph += dt * (h.sub === 'fish' ? 3 : 1.5);
    const dx = h.tx - h.x, dy = h.ty - h.y, q = Math.hypot(dx, dy);
    if (q < 3) { h.wt -= dt; if (h.wt <= 0) { const p = spot(h.sub, Math.random() < .7 ? h : null); h.tx = p[0]; h.ty = p[1]; h.wt = h.sub === 'snail' ? 2 : .5 + Math.random() * 3; } }
    else { const m = Math.min(q, sp * dt); h.x += dx / q * m; h.y += dy / q * m; if (Math.abs(dx) > 2) h.dir = dx > 0 ? 1 : -1; }
    if (h.pop > 0) h.pop = Math.max(0, h.pop - dt); if (h.fl > 0) h.fl = Math.max(0, h.fl - dt * .8);
  }
  let amb = 0;
  function draw() {
    size(); const c = ctx, W = cv.width, Hh = cv.height, hue = simG.hue;
    c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.drawImage(bg, 0, 0); c.setTransform(S, 0, 0, S, 0, 0);
    const pc = `hsl(${hue},75%,52%)`, p = par(simG);
    // たまご・幼虫・虫（外にいる量のめやす）
    const want = endState ? 0 : Math.min(70, Math.round(9 * Math.log10(1 + pool * (simG.route === 'touch' ? 3 : 1))));
    while (prt.length < want) { const kind = simG.route, tgtA = p.tgt === 'A'; let x, y; if (kind === 'water' || (kind === 'eat' && tgtA)) { const q = spot('fish'); x = q[0]; y = q[1]; } else { const q = spot('beast'); x = q[0]; y = q[1]; } prt.push({ x, y, ph: Math.random() * TAU, t: 0, life: 4 + Math.random() * 6, kind }); }
    if (prt.length > want) prt.length = want;
    for (const q of prt) {
      q.t += .016; q.ph += .05;
      if (q.kind === 'water') { const x = q.x + Math.sin(q.ph * 2) * 6, y = q.y + Math.cos(q.ph * 1.3) * 4; c.strokeStyle = pc; c.lineWidth = 1.6; c.beginPath(); c.moveTo(x - 4, y); c.quadraticCurveTo(x, y + Math.sin(q.ph * 8) * 3, x + 4, y); c.stroke(); }
      else if (q.kind === 'vector') { const x = q.x + Math.sin(q.ph * 1.7) * 26, y = q.y - 20 + Math.cos(q.ph * 2.3) * 14; c.fillStyle = '#334155'; c.beginPath(); c.ellipse(x, y, 2.4, 1.4, 0, 0, TAU); c.fill(); c.strokeStyle = 'rgba(255,255,255,.85)'; c.lineWidth = 1; c.beginPath(); c.ellipse(x - 1, y - 2, 2.2, 1, -.6 + Math.sin(q.ph * 20) * .4, 0, TAU); c.stroke(); c.fillStyle = pc; c.beginPath(); c.arc(x + 2.5, y, 1, 0, TAU); c.fill(); }
      else if (q.kind === 'touch') { const a = (Math.sin(q.ph) * .5 + .5); c.fillStyle = `hsla(${hue},75%,55%,${(a * .5).toFixed(2)})`; c.beginPath(); c.arc(q.x, q.y, 2, 0, TAU); c.fill(); }
      else { c.fillStyle = '#fff8e1'; c.strokeStyle = pc; c.lineWidth = 1; c.beginPath(); c.ellipse(q.x, q.y, 2.6, 1.9, .3, 0, TAU); c.fill(); c.stroke(); }
    }
    // 死んだ宿主
    for (const q of ghosts) drawHost(c, q.h, q.h.x, q.h.y - q.t * 8, q.h.sz, clamp(1 - q.t / 2, 0, 1) * .8, true);
    // 宿主（奥から順に）
    const order = hosts.slice().sort((a, b) => a.y - b.y);
    for (const h of order) {
      const k = h.sz * (1 - h.pop * .7);
      if (h.L > 0) { c.fillStyle = `hsla(${hue},85%,58%,${Math.min(.42, .16 + .05 * Math.log2(h.L + 1)).toFixed(2)})`; c.beginPath(); c.arc(h.x, h.y, HR[h.sub] * k + 5, 0, TAU); c.fill(); }
      drawHost(c, h, h.x, h.y, k);
      if (h.imm > .08) { c.strokeStyle = `rgba(59,130,246,${(h.imm * .85).toFixed(2)})`; c.lineWidth = 2.2; c.beginPath(); c.arc(h.x, h.y, HR[h.sub] * k + 4, 0, TAU); c.stroke(); }
      if (h.L > 0) {
        const n = Math.min(7, Math.ceil(Math.log2(h.L + 1))); c.fillStyle = pc; c.strokeStyle = `hsl(${hue},60%,22%)`; c.lineWidth = 1.3;
        for (let i = 0; i < n; i++) { const a = h.ph * .4 + i * TAU / n, r = HR[h.sub] * k * .55; c.beginPath(); c.arc(h.x + Math.cos(a) * r, h.y + Math.sin(a) * r * .7, 3.6, 0, TAU); c.fill(); c.stroke(); }
      }
      if (h.fl > 0) { c.strokeStyle = `hsla(${hue},80%,50%,${h.fl.toFixed(2)})`; c.lineWidth = 2; c.beginPath(); c.arc(h.x, h.y, HR[h.sub] * k + 6 + (1 - h.fl) * 10, 0, TAU); c.stroke(); }
      if (h === sel) { c.strokeStyle = '#111'; c.setLineDash([4, 3]); c.lineWidth = 1.6; c.beginPath(); c.arc(h.x, h.y, HR[h.sub] * k + 9, 0, TAU); c.stroke(); c.setLineDash([]); }
    }
    for (const f of fx) {
      const u = clamp(f.t / 1.2, 0, 1);
      if (f.k === 'eat') { const bx = f.b.x, by = f.b.y, x = lerp(f.x, bx, u), y = lerp(f.y, by, u) - Math.sin(u * Math.PI) * 30; c.strokeStyle = `rgba(255,255,255,${(.8 * (1 - u)).toFixed(2)})`; c.lineWidth = 1.5; c.setLineDash([3, 4]); c.beginPath(); c.moveTo(f.x, f.y); c.quadraticCurveTo((f.x + bx) / 2, (f.y + by) / 2 - 40, bx, by); c.stroke(); c.setLineDash([]); if (f.inf) { c.fillStyle = pc; c.beginPath(); c.arc(x, y, 3.5, 0, TAU); c.fill(); } }
      else { c.strokeStyle = `rgba(255,255,255,${(.9 - u * .9).toFixed(2)})`; c.lineWidth = 1.4; for (let j = 0; j < 6; j++) { const a = j * 1.05, r = 5 + u * 20; c.beginPath(); c.arc(f.x + Math.cos(a) * r, f.y + Math.sin(a) * r - u * 12, 2.4, 0, TAU); c.stroke(); } }
    }
    // ラベル
    c.font = 'bold 13px system-ui,sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
    const lab = (t, x, y) => { const w = c.measureText(t).width + 12; c.fillStyle = 'rgba(255,255,255,.78)'; c.beginPath(); c.roundRect ? c.roundRect(x - w / 2, y - 10, w, 20, 10) : c.rect(x - w / 2, y - 10, w, 20); c.fill(); c.fillStyle = '#1f3b2a'; c.fillText(t, x, y); };
    lab('池（巻貝・小魚）', PD.cx, PD.cy + PD.ry + 2 > WH - 12 ? WH - 14 : PD.cy + PD.ry + 2);
    lab('草地（鳥・けもの）', WW * .85, WH - 14);
  }

  // ---------- 寄生虫の模式図 ----------
  function drawPara(c, g, cx, cy, U, t, o) {
    o = o || {};
    const h = g.hue, col = `hsl(${h},68%,64%)`, dark = `hsl(${h},50%,32%)`, light = `hsl(${(h + 15) % 360},90%,88%)`, out = g.live === 'out';
    const k = (.6 + .6 * g.size) * U, R = rng(7 + Math.round(h));
    c.save(); c.translate(cx, cy); c.lineJoin = 'round'; c.lineCap = 'round';
    let fx0 = 0, fy0 = 0, es = 6 * k, eggPts = [];
    if (out) {
      const rx = { himo: 34, hira: 30, maru: 25 }[g.look] * k, ry = { himo: 17, hira: 13, maru: 22 }[g.look] * k;
      c.strokeStyle = dark; c.lineWidth = 3 * k;
      for (let i = 0; i < 4; i++) for (const sd of [-1, 1]) { const bx = lerp(-rx * .5, rx * .45, i / 3), w = Math.sin(t * 7 + i * 1.4 + (sd > 0 ? 0 : 1.7)) * 3 * k; c.beginPath(); c.moveTo(bx, sd * ry * .7); c.quadraticCurveTo(bx + (i - 1.5) * 9 * k, sd * (ry + 8 * k), bx + (i - 1.5) * 16 * k + w, sd * (ry + 13 * k)); c.stroke(); }
      c.fillStyle = col; c.strokeStyle = dark; c.lineWidth = 2.6 * k; c.beginPath(); c.ellipse(0, 0, rx, ry, 0, 0, TAU); c.fill(); c.stroke();
      c.fillStyle = 'rgba(255,255,255,.35)'; c.beginPath(); c.ellipse(-rx * .2, -ry * .45, rx * .45, ry * .2, 0, 0, TAU); c.fill();
      fx0 = rx * .45; fy0 = 0; es = Math.min(ry * .4, 7 * k);
      for (let i = 0; i < 14; i++) eggPts.push([(-.6 + R() * .7) * rx, (R() - .5) * ry * 1.1]);
    } else if (g.look === 'himo') {
      const L = 68 * k, th = 19 * k, pts = [];
      for (let i = 0; i <= 26; i++) { const u = i / 26, x = lerp(-L, L * .8, u); pts.push([x, Math.sin(u * 7 - t * 4) * 9 * k * (1 - .4 * u)]); }
      for (const [w, s] of [[th + 3 * k, dark], [th, col]]) { c.strokeStyle = s; c.lineWidth = w; c.beginPath(); pts.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])); c.stroke(); }
      c.strokeStyle = 'rgba(255,255,255,.35)'; c.lineWidth = th * .25; c.beginPath(); pts.forEach((q, i) => i ? c.lineTo(q[0], q[1] - th * .22) : c.moveTo(q[0], q[1] - th * .22)); c.stroke();
      const e = pts[pts.length - 1]; c.fillStyle = col; c.strokeStyle = dark; c.lineWidth = 1.6 * k; c.beginPath(); c.arc(e[0], e[1], th * .82, 0, TAU); c.fill(); c.stroke();
      fx0 = e[0] + th * .1; fy0 = e[1]; es = th * .36;
      for (let i = 0; i < 14; i++) { const q = pts[2 + Math.floor(R() * 18)]; eggPts.push([q[0], q[1] + (R() - .5) * th * .3]); }
    } else if (g.look === 'hira') {
      const L = 46 * k, W2 = 20 * k, wv = Math.sin(t * 2.5) * 2 * k;
      c.fillStyle = col; c.strokeStyle = dark; c.lineWidth = 2.4 * k; c.beginPath(); c.moveTo(L, 0); c.bezierCurveTo(L * .7, -W2 * 1.2 + wv, -L * .7, -W2 + wv, -L, 0); c.bezierCurveTo(-L * .7, W2 - wv, L * .7, W2 * 1.2 - wv, L, 0); c.closePath(); c.fill(); c.stroke();
      c.fillStyle = light; c.strokeStyle = dark; c.lineWidth = 1.6 * k; c.beginPath(); c.arc(L * .05, W2 * .1, 6 * k, 0, TAU); c.fill(); c.stroke();
      fx0 = L * .6; fy0 = -1 * k; es = 5 * k;
      for (let i = 0; i < 14; i++) eggPts.push([(-.75 + R() * .7) * L, (R() - .5) * W2 * 1.1]);
    } else {
      const r = 30 * k;
      c.strokeStyle = dark; c.lineWidth = 1.4 * k; c.beginPath(); for (let i = 0; i < 28; i++) { const a = i / 28 * TAU, w = Math.sin(t * 6 + i) * .15; c.moveTo(Math.cos(a) * r, Math.sin(a) * r); c.lineTo(Math.cos(a + w) * (r + 7 * k), Math.sin(a + w) * (r + 7 * k)); } c.stroke();
      c.fillStyle = col; c.strokeStyle = dark; c.lineWidth = 2.4 * k; c.beginPath(); for (let i = 0; i <= 40; i++) { const a = i / 40 * TAU, rr = r * (1 + .05 * Math.sin(a * 3 + t * 2)); i ? c.lineTo(Math.cos(a) * rr, Math.sin(a) * rr) : c.moveTo(Math.cos(a) * rr, Math.sin(a) * rr); } c.closePath(); c.fill(); c.stroke();
      fx0 = 0; fy0 = -r * .15; es = 9 * k;
      for (let i = 0; i < 14; i++) { const a = R() * TAU, q = Math.sqrt(R()) * r * .7; eggPts.push([Math.cos(a) * q, r * .25 + Math.abs(Math.sin(a)) * q * .4]); }
    }
    // たまご
    const ne = 2 + Math.round(g.egg * 10); c.fillStyle = light; c.strokeStyle = dark; c.lineWidth = .9 * k;
    for (let i = 0; i < Math.min(ne, eggPts.length); i++) { const [x, y] = eggPts[i]; c.beginPath(); c.ellipse(x, y, 3.4 * k, 2.6 * k, .4, 0, TAU); c.fill(); c.stroke(); }
    // あやつる力（アンテナと波）
    if (g.manip > .12) {
      const ax = fx0 - es * .2, ay = fy0 - es * 1.6, top = ay - (6 + 10 * g.manip) * k;
      c.strokeStyle = dark; c.lineWidth = 1.6 * k; c.beginPath(); c.moveTo(ax, ay + es * .6); c.quadraticCurveTo(ax + 3 * k, (ay + top) / 2, ax, top); c.stroke();
      c.fillStyle = '#fde047'; c.strokeStyle = dark; c.lineWidth = 1 * k; c.beginPath(); for (let i = 0; i < 10; i++) { const a = i / 10 * TAU - Math.PI / 2, rr = (i % 2 ? 2 : 4.6) * k; c.lineTo(ax + Math.cos(a) * rr, top + Math.sin(a) * rr); } c.closePath(); c.fill(); c.stroke();
      const nw = Math.ceil(g.manip * 3); c.strokeStyle = `hsla(${h},80%,45%,.7)`; c.lineWidth = 1.4 * k;
      for (let i = 1; i <= nw; i++) { const r = (5 + i * 4 + (t * 8 % 4)) * k; c.beginPath(); c.arc(ax, top, r, -Math.PI * .85, -Math.PI * .15); c.stroke(); }
    }
    // 顔（目・ほっぺ・口）
    const blink = (o.blink || 0) > .5;
    for (const sd of [-1, 1]) {
      const ex = fx0 + sd * es * .95, ey = fy0 - es * .2;
      if (blink) { c.strokeStyle = '#1f2937'; c.lineWidth = 1.4 * k; c.beginPath(); c.arc(ex, ey, es * .5, Math.PI * .15, Math.PI * .85); c.stroke(); }
      else { c.fillStyle = '#fff'; c.beginPath(); c.arc(ex, ey, es * .62, 0, TAU); c.fill(); c.fillStyle = '#1b1830'; c.beginPath(); c.arc(ex + es * .12, ey + es * .05, es * .38, 0, TAU); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.arc(ex + es * .22, ey - es * .12, es * .13, 0, TAU); c.fill(); }
      c.fillStyle = 'rgba(255,120,150,.45)'; c.beginPath(); c.ellipse(ex + sd * es * .3, ey + es * .8, es * .38, es * .22, 0, 0, TAU); c.fill();
    }
    const mr = es * (.25 + .55 * g.take), my = fy0 + es * .75;
    if (g.take > .55) { c.fillStyle = '#7f1d3a'; c.beginPath(); c.ellipse(fx0, my, mr, mr * .8, 0, 0, TAU); c.fill(); c.fillStyle = '#fff'; const nh = Math.round(g.take * 5); for (let i = 0; i < nh; i++) { const a = -Math.PI * .85 + i / Math.max(1, nh - 1) * Math.PI * .7, x = fx0 + Math.cos(a) * mr * .95, y = my + Math.sin(a) * mr * .75; c.beginPath(); c.moveTo(x - mr * .16, y); c.lineTo(x + mr * .16, y); c.lineTo(x, y + mr * .3); c.closePath(); c.fill(); } }
    else { c.strokeStyle = '#4c1d2a'; c.lineWidth = 1.5 * k; c.beginPath(); c.arc(fx0, my - mr * .4, mr, Math.PI * .15, Math.PI * .85); c.stroke(); }
    c.restore();
  }
  function portrait(can, g, tt, o) {
    const w = can.clientWidth, h = can.clientHeight; if (!w || !h) return;
    const r = Math.min(2, window.devicePixelRatio || 1); if (can.width !== Math.round(w * r) || can.height !== Math.round(h * r)) { can.width = Math.round(w * r); can.height = Math.round(h * r); }
    const c = can.getContext('2d'), W = can.width, Hh = can.height; c.setTransform(1, 0, 0, 1, 0, 0);
    const gr = c.createLinearGradient(0, 0, 0, Hh); gr.addColorStop(0, '#fff7ed'); gr.addColorStop(1, '#fde9d9'); c.fillStyle = gr; c.fillRect(0, 0, W, Hh);
    c.fillStyle = 'rgba(255,255,255,.6)'; for (let i = 0; i < 6; i++) { c.beginPath(); c.arc(W * (.1 + i * .17), Hh * (.2 + .6 * ((i * 37) % 10) / 10), W * .03, 0, TAU); c.fill(); }
    const U = Math.min(W / 230, Hh / 150);
    drawPara(c, g, W / 2, Hh * .52, U, tt, o);
    if (o && o.ruler) { c.fillStyle = 'rgba(31,41,55,.6)'; c.font = `bold ${Math.round(11 * r)}px system-ui,sans-serif`; c.textAlign = 'left'; c.textBaseline = 'bottom'; c.fillText(g.live === 'out' ? '体の外にすむ' : '体の中にすむ', 8 * r, Hh - 6 * r); }
  }

  // ---------- 生活環の図 ----------
  function wrap(c, t, maxW) { const out = []; let line = ''; for (const ch of t) { if (c.measureText(line + ch).width > maxW && line) { out.push(line); line = ch; } else line += ch; } if (line) out.push(line); return out; }
  function drawCycle(can, spec, hue, small) {
    const w = can.clientWidth, h = can.clientHeight; if (!w || !h) return;
    const r = Math.min(2, window.devicePixelRatio || 1); if (can.width !== Math.round(w * r) || can.height !== Math.round(h * r)) { can.width = Math.round(w * r); can.height = Math.round(h * r); }
    const c = can.getContext('2d'), W = can.width, Hh = can.height; c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, W, Hh);
    c.fillStyle = '#fffdf6'; c.fillRect(0, 0, W, Hh);
    const n = spec.nodes.length, rad = Math.min(W * (small ? .075 : .065), Hh * .13), cx = W / 2, cy = Hh * (small && n === 3 ? .43 : .5);
    const ax = W * (n === 2 ? .3 : .33), ay = Hh * (n === 2 ? 0 : small ? .28 : .32);
    const P = spec.nodes.map((q, i) => { if (n === 2) return [cx + (i ? ax : -ax), cy]; const a = -Math.PI / 2 + i * TAU / n + (n === 4 ? Math.PI / 4 : 0); return [cx + Math.cos(a) * ax * (n === 4 ? 1.1 : 1), cy + Math.sin(a) * ay * (n === 4 ? 1.25 : 1.15)]; });
    const pc = `hsl(${hue},70%,45%)`;
    // 矢印
    spec.edges.forEach(([a, b, t], ei) => {
      const [x1, y1] = P[a], [x2, y2] = P[b], dx = x2 - x1, dy = y2 - y1, d = Math.hypot(dx, dy) || 1, nx = -dy / d, ny = dx / d;
      const bend = (n === 2 ? .28 : .18) * d, mx = (x1 + x2) / 2 + nx * bend * (n === 2 ? 1 : -1) * (n === 2 && ei ? 1 : 1), my = (y1 + y2) / 2 + ny * bend * (n === 2 ? 1 : -1);
      const tA = rad * 1.2 / d, s1x = lerp(x1, mx, tA * 1.6), s1y = lerp(y1, my, tA * 1.6), e2x = lerp(x2, mx, tA * 1.6), e2y = lerp(y2, my, tA * 1.6);
      c.strokeStyle = pc; c.lineWidth = Math.max(2, rad * .07); c.beginPath(); c.moveTo(s1x, s1y); c.quadraticCurveTo(mx, my, e2x, e2y); c.stroke();
      const ang = Math.atan2(e2y - my, e2x - mx), hl = rad * .32; c.fillStyle = pc; c.beginPath(); c.moveTo(e2x, e2y); c.lineTo(e2x - Math.cos(ang - .45) * hl, e2y - Math.sin(ang - .45) * hl); c.lineTo(e2x - Math.cos(ang + .45) * hl, e2y - Math.sin(ang + .45) * hl); c.closePath(); c.fill();
      if (!small && t) {
        const fs = Math.max(10 * r, Math.min(13 * r, W / 52)); c.font = `bold ${fs}px system-ui,sans-serif`; const lines = wrap(c, t, W * .22); const lw = Math.max(...lines.map(l => c.measureText(l).width)) + fs * .8, lh = fs * 1.3, bh = lines.length * lh + fs * .3;
        let lx = mx * .75 + (x1 + x2) / 2 * .25, ly = my * .75 + (y1 + y2) / 2 * .25; lx = clamp(lx, lw / 2 + 2, W - lw / 2 - 2); ly = clamp(ly, bh / 2 + 2, Hh - bh / 2 - 2);
        c.fillStyle = 'rgba(255,255,255,.95)'; c.strokeStyle = pc; c.lineWidth = r; c.beginPath(); c.roundRect ? c.roundRect(lx - lw / 2, ly - bh / 2, lw, bh, fs * .4) : c.rect(lx - lw / 2, ly - bh / 2, lw, bh); c.fill(); c.stroke();
        c.fillStyle = '#7c2d12'; c.textAlign = 'center'; c.textBaseline = 'middle'; lines.forEach((l, i) => c.fillText(l, lx, ly - bh / 2 + fs * .15 + lh * (i + .5)));
      }
    });
    // ノード
    spec.nodes.forEach(([e, t], i) => {
      const [x, y] = P[i];
      c.fillStyle = '#fff'; c.strokeStyle = '#d6c7a1'; c.lineWidth = 2 * r; c.beginPath(); c.arc(x, y, rad, 0, TAU); c.fill(); c.stroke();
      c.font = `${rad * 1.05}px "Segoe UI Emoji","Apple Color Emoji","Noto Color Emoji",sans-serif`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#000'; c.fillText(e, x, y + rad * .05);
      const fs = small ? Math.max(10 * r, W / 27) : Math.max(11 * r, Math.min(14 * r, W / 44)); c.font = `bold ${fs}px system-ui,sans-serif`; c.fillStyle = '#1f2937';
      const lines = wrap(c, t, small ? W * .34 : W * .24), up = n === 4 && y < cy, hb = (lines.length - 1) * fs * 1.2; let ly = up ? y - rad - fs * .7 - hb : y + rad + fs * .9; if (!up && ly + hb + fs * .6 > Hh - 2) ly = y - rad - fs * .7 - hb; if (ly - fs * .6 < 2) ly = y + rad + fs * .9;
      lines.forEach((l, j) => { const tw = c.measureText(l).width; let tx = clamp(x, tw / 2 + 3, W - tw / 2 - 3); c.fillStyle = 'rgba(255,253,246,.85)'; c.fillRect(tx - tw / 2 - 2, ly + j * fs * 1.2 - fs * .6, tw + 4, fs * 1.2); c.fillStyle = '#1f2937'; c.fillText(l, tx, ly + j * fs * 1.2); });
    });
  }
  const ENVN = { eat: ['🥚', 'たまご（ふん・土の中）'], water: ['💧', '水の中を泳ぐ幼虫'], vector: ['🦟', '虫が運ぶ'], touch: ['🌿', 'ふれ合う場所'] };
  const RL = Object.fromEntries(ROUTE);
  function mySpec(g) {
    const p = par(g), en = ENVN[g.route];
    if (g.cyc === 2) return { nodes: [['🦊', '終宿主（鳥・けもの）'], en, ['🐌', '中間宿主（巻貝・小魚）']], edges: [[0, 1, g.route === 'vector' ? '虫が血をすうとき取りこむ' : 'たまごがふんと出る'], [1, 2, RL[g.route]], [2, 0, g.manip > .5 ? 'あやつられて食べられる' : '食べられる']] };
    const host = p.src === 'A' ? ['🐟', '宿主（巻貝・小魚）'] : ['🦊', '宿主（鳥・けもの）'];
    if (g.route === 'touch') return { nodes: [host, [p.src === 'A' ? '🐌' : '🦌', 'となりの宿主（同じなかま）']], edges: [[0, 1, g.live === 'out' ? 'ふれたときに乗りうつる' : 'ふれてうつる'], [1, 0, 'ふれてうつる']] };
    return { nodes: [host, en], edges: [[0, 1, g.route === 'vector' ? '虫が血をすうとき取りこむ' : 'たまごがふんと出る'], [1, 0, RL[g.route]]] };
  }

  // ---------- 実在の寄生虫カード（数字は記事の「参考にした資料」より） ----------
  const REAL = [
    { id: 'anisakis', e: '🐟', name: 'アニサキス', kind: '線虫のなかま・体の中', g: { live: 'in', route: 'eat', cyc: 2, egg: .6, take: .3, manip: .1, size: .35, look: 'himo', hue: 40 },
      cyc: { nodes: [['🐋', '終宿主：クジラ・イルカ・アザラシ'], ['🥚', 'たまご（海の中）'], ['🦐', '中間宿主：オキアミ'], ['🐟', 'サバ・イカなど（幼虫のまま待つ）']], edges: [[0, 1, 'ふんと出る'], [1, 2, '食べられる'], [2, 3, '食べられる'], [3, 0, '食べられる']] },
      txt: '海の「食べる・食べられる」をわたっていく。魚やイカの中では、成虫にならずに待っている。', facts: ['幼虫は長さ2〜3cm、幅0.5〜1mmくらい（厚生労働省）', '中間宿主はオキアミ、終宿主はクジラ・イルカ・アザラシなど（農林水産省）'] },
    { id: 'harigane', e: '🦗', name: 'ハリガネムシ', kind: '類線形動物・体の中', g: { live: 'in', route: 'eat', cyc: 2, egg: .7, take: .5, manip: 1, size: .95, look: 'himo', hue: 30 },
      cyc: { nodes: [['💧', '水の中（たまご・幼虫）'], ['🐛', '水生昆虫（カゲロウなど）'], ['🦗', 'カマドウマ・キリギリス類']], edges: [[0, 1, '幼虫が入る'], [1, 2, '羽化して陸へ→食べられる'], [2, 0, 'あやつって水に飛びこませる']] },
      txt: 'おとなになると、宿主の虫を水辺に向かわせる。飛びこんだ虫は、川の魚の大事なえさにもなる。', facts: ['こうした虫が、イワナが1年に食べる量の約6割をしめていた川がある（京都大学 2011年）'] },
    { id: 'leuco', e: '🐌', name: 'ロイコクロリディウム', kind: '吸虫のなかま・体の中', g: { live: 'in', route: 'eat', cyc: 2, egg: .5, take: .3, manip: .9, size: .25, look: 'hira', hue: 100 },
      cyc: { nodes: [['🐦', '終宿主：鳥'], ['🥚', '鳥のふん（たまご）'], ['🐌', '中間宿主：オカモノアラガイ']], edges: [[0, 1, 'ふんと出る'], [1, 2, '食べられる'], [2, 0, '触角がイモムシのように見えて食べられる']] },
      txt: 'カタツムリのなかまの触角に入り、しまもようが動いて、鳥に見つかりやすくなる。', facts: [] },
    { id: 'echino', e: '🦊', name: 'エキノコックス', kind: '条虫のなかま・体の中', g: { live: 'in', route: 'eat', cyc: 2, egg: .65, take: .45, manip: .15, size: .05, look: 'hira', hue: 50 },
      cyc: { nodes: [['🦊', '終宿主：キツネ・イヌ'], ['🥚', 'ふん（たまご）'], ['🐭', '中間宿主：野ネズミ']], edges: [[0, 1, 'ふんと出る'], [1, 2, '食べられる'], [2, 0, '食べられる']] },
      txt: '北海道の自然の中では、主にキツネと野ネズミのあいだをめぐっている。', facts: ['たまごは直径0.03ミリメートルで、目には見えない（北海道）'] },
    { id: 'nihon', e: '🐌', name: '日本住血吸虫', kind: '吸虫のなかま・体の中', g: { live: 'in', route: 'water', cyc: 2, egg: .6, take: .5, manip: .1, size: .25, look: 'hira', hue: 200 },
      cyc: { nodes: [['🐄', '終宿主：ウシなどのほ乳類'], ['🥚', '水の中のたまご'], ['🐌', '中間宿主：ミヤイリガイ'], ['💧', '水の中を泳ぐ幼虫']], edges: [[0, 1, 'ふんと出る'], [1, 2, '貝に入る'], [2, 3, '貝から出る'], [3, 0, '皮ふから入る']] },
      txt: 'ミヤイリガイという小さな巻貝がいないと、生活環がつながらない。この性質が、病気をなくす手がかりになった。', facts: ['病原体の発見は1904年、山梨県の流行終息宣言は1996年（山梨県）', 'ミヤイリガイが中間宿主とわかったのは1913年（めやす）'] },
    { id: 'sanada', e: '🐟', name: '日本海裂頭条虫（サナダムシのなかま）', kind: '条虫のなかま・体の中', g: { live: 'in', route: 'eat', cyc: 2, egg: .9, take: .4, manip: .05, size: 1, look: 'hira', hue: 45 },
      cyc: { nodes: [['🐻', '終宿主：イヌ・ネコ・キツネ・クマなど'], ['🥚', '水の中のたまご'], ['🦐', '第1中間宿主：ケンミジンコ'], ['🐟', '第2中間宿主：サクラマス・カラフトマス']], edges: [[0, 1, 'ふんと出る'], [1, 2, '食べられる'], [2, 3, '食べられる'], [3, 0, '食べられる']] },
      txt: '平たくて長い体。ふしのような部分が、たくさんつながっている。', facts: ['成虫は全長5〜10mになる大型の条虫（食品安全委員会）', '目黒寄生虫館に長さ8.8mの標本がある（めやす）'] },
    { id: 'toxo', e: '🐈', name: 'トキソプラズマ', kind: '原虫（小さな単細胞の生きもの）', g: { live: 'in', route: 'eat', cyc: 2, egg: .8, take: .2, manip: .7, size: 0, look: 'maru', hue: 280 },
      cyc: { nodes: [['🐈', '終宿主：ネコのなかま'], ['🥚', 'ふん（オーシスト）'], ['🐭', '中間宿主：ネズミ・鳥など']], edges: [[0, 1, 'ふんと出る'], [1, 2, '口から入る'], [2, 0, '食べられる']] },
      txt: '目に見えないほど小さい。ネズミの行動を変えるという研究がある。', facts: ['ネコのなかまが終宿主で、ほかの動物は中間宿主になる（食品安全委員会の資料）'] },
    { id: 'kaichu', e: '🐷', name: '回虫のなかま', kind: '線虫のなかま・体の中', g: { live: 'in', route: 'eat', cyc: 1, egg: 1, take: .4, manip: 0, size: .6, look: 'himo', hue: 15 },
      cyc: { nodes: [['🐷', '宿主（ブタ回虫ならブタ）'], ['🥚', '土の中のたまご']], edges: [[0, 1, 'ふんと出る'], [1, 0, '口から入る']] },
      txt: '宿主は1種類だけ。そのかわり、たまごの数がとても多い。', facts: ['ヒトの回虫のメスは1日に約20万個のたまごを産み、体長は20〜35cm（MSDマニュアル）'] },
    { id: 'madani', e: '🦌', name: 'マダニ', kind: 'ダニのなかま・体の外', g: { live: 'out', route: 'touch', cyc: 1, egg: .8, take: .3, manip: 0, size: .2, look: 'maru', hue: 15 },
      cyc: { nodes: [['🦌', '宿主：シカなどのけもの'], ['🌿', '草むらで待ちぶせ']], edges: [[0, 1, '血をすって落ち、たまごを産む'], [1, 0, '通りかかった動物にとりつく']] },
      txt: '体の外にくっついて血をすう。草の先で、通りかかる動物を待つ。', facts: [] },
    { id: 'filaria', e: '🦟', name: '犬糸状虫（フィラリア）', kind: '線虫のなかま・体の中', g: { live: 'in', route: 'vector', cyc: 2, egg: .7, take: .45, manip: .05, size: .7, look: 'himo', hue: 0 },
      cyc: { nodes: [['🐕', '終宿主：イヌ'], ['🦟', '中間宿主：カ']], edges: [[0, 1, 'カが血をすうとき幼虫を取りこむ'], [1, 0, 'カの中で育ち、次のイヌへ']] },
      txt: 'カに運んでもらう。カの体の中で育ってから、次のイヌに入る。', facts: [] },
  ];
  function near(g) {
    let best = null, bd = 1e9;
    for (const q of REAL) { const a = q.g; const d = (a.live !== g.live ? 1.2 : 0) + (a.route !== g.route ? 1.2 : 0) + (a.cyc !== g.cyc ? 1 : 0) + .8 * (Math.abs(a.egg - g.egg) + Math.abs(a.take - g.take) + Math.abs(a.manip - g.manip) + Math.abs(a.size - g.size)); if (d < bd) { bd = d; best = q; } }
    return best;
  }
  let cycShow = null;   // null=自分の設計 / REAL の id
  function renderReal() {
    $('kpReal').innerHTML = REAL.map(q => `<div class="kp-rc" data-id="${q.id}"><span class="bd">いちばん近い</span><h3>${q.e} ${esc(q.name)}</h3><div class="kd">${esc(q.kind)}・${q.g.cyc === 2 ? '中間宿主→終宿主' : '宿主は1種類'}・${esc(RL[q.g.route])}</div><canvas aria-label="${esc(q.name)}の生活環"></canvas><p>${esc(q.txt)}</p>${q.facts.length ? '<ul>' + q.facts.map(f => `<li>${esc(f)}</li>`).join('') + '</ul>' : ''}<div class="kp-cbtn"><button type="button" data-a="cyc">生活環を大きく</button><button type="button" data-a="try">この設計でためす</button></div></div>`).join('');
    drawRealCyc();
  }
  function drawRealCyc() { document.querySelectorAll('#kpReal .kp-rc').forEach(el => { const q = REAL.find(r => r.id === el.dataset.id); drawCycle(el.querySelector('canvas'), q.cyc, q.g.hue, true); }); }
  function markNear() { const q = near(design); document.querySelectorAll('#kpReal .kp-rc').forEach(el => el.classList.toggle('near', el.dataset.id === q.id)); return q; }
  function drawMainCyc() {
    if (cycShow) { const q = REAL.find(r => r.id === cycShow); drawCycle($('kpCyc'), q.cyc, q.g.hue); $('kpCycC').textContent = `${q.e} ${q.name}の生活環（大まかな図）`; }
    else { drawCycle($('kpCyc'), mySpec(design), design.hue); const q = near(design); $('kpCycC').textContent = `🦠 「${curName()}」の生活環。いちばん近い実在の寄生虫は「${q.name}」です。`; }
  }
  $('kpReal').addEventListener('click', e => {
    const b = e.target.closest('button'), card = e.target.closest('.kp-rc'); if (!b || !card) return; const q = REAL.find(r => r.id === card.dataset.id);
    if (b.dataset.a === 'cyc') { cycShow = q.id; drawMainCyc(); $('kpCyc').scrollIntoView({ behavior: 'smooth', block: 'center' }); }
    else { design = Object.assign(clone(design), q.g); $('kpName').value = q.name.replace(/（.*/, '') + 'ふう'; nameEdited = true; syncDesign(); reset(); cycShow = null; drawMainCyc(); flash(`「${q.name}」に近い設計で放しました`); $('kpWrap').scrollIntoView({ behavior: 'smooth', block: 'center' }); }
  });
  $('kpCycMine').addEventListener('click', () => { cycShow = null; drawMainCyc(); });

  // ---------- 数字・グラフ ----------
  let uiT = 0, gT = 0;
  function curName() { return $('kpName').value.trim() || autoName(design); }
  function counts() { let a = 0, ai = 0, b = 0, bi = 0, im = 0; for (const h of hosts) { if (h.k === 'A') { a++; if (h.L) ai++; } else { b++; if (h.L) bi++; } im += h.imm; } return { a, ai, b, bi, im: hosts.length ? im / hosts.length : 0 }; }
  function noteText() {
    const k = counts(), p = par(simG);
    if (endState) return (endState === 'collapse' ? '💀 共倒れ：' : '🍂 絶えた：') + endWhy;
    const srcN = p.src === 'A' ? k.a : k.b, srcK = KK(p.src), srcI = p.src === 'A' ? k.ai : k.bi;
    if (srcN < srcK * .45 && day > 30) return '⚠ 宿主が大きくへっています。このままだと宿主がいなくなって、寄生虫も共倒れになるかもしれません。';
    if (k.im > .35 && curR < 1.2) return '🛡 宿主の免疫が効いてきて、「いまのR」が小さくなっています。';
    if (srcI >= srcN * .5 && day > 40) return `🦠 寄生虫が広がっています（${p.src === 'A' ? '池の生きもの' : '鳥・けもの'}の${Math.round(srcI / Math.max(1, srcN) * 100)}%が寄生されています）。宿主も生き残っていて、つり合っています。`;
    if (day < 20) return `🦠 「${simName}」を放しました。色の点がついた宿主が、寄生された宿主です。`;
    return `🦠 ${day}日目。寄生虫の数は ${totalL()} ぴきです。グラフで宿主と寄生虫の数の動きを見てみましょう。`;
  }
  function ui() {
    const k = counts();
    $('kpDay').innerHTML = day + '<small>日</small>'; $('kpNA').innerHTML = k.ai + '<small>/</small>' + k.a; $('kpNB').innerHTML = k.bi + '<small>/</small>' + k.b;
    $('kpNP').innerHTML = totalL() + '<small>ひき</small>'; $('kpRn').textContent = curR >= 100 ? '100+' : curR.toFixed(curR < 10 ? 2 : 1);
    $('kpNote').textContent = noteText();
    if (sel) { const nm = { snail: '🐌 巻貝', fish: '🐟 小魚', bird: '🐦 鳥', beast: '🦊 けもの' }[sel.sub]; $('kpInfo').hidden = false; $('kpInfo').innerHTML = `${nm}（${sel.k === 'A' ? '池の生きもの' : '鳥・けもの'}）<br>寄生虫：${sel.L}ぴき／免疫：${Math.round(sel.imm * 100)}%<br>生まれてから ${Math.round(sel.age)}日`; }
    else $('kpInfo').hidden = true;
  }
  function drawGraph() {
    const gc = $('kpG'), w = gc.clientWidth, h = gc.clientHeight; if (!w) return;
    const r = Math.min(2, window.devicePixelRatio || 1); if (gc.width !== Math.round(w * r) || gc.height !== Math.round(h * r)) { gc.width = Math.round(w * r); gc.height = Math.round(h * r); }
    const c = gc.getContext('2d'), W = gc.width, Hh = gc.height, pl = 30 * r, pr = 44 * r, pt = 10 * r, pb = 20 * r;
    c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, W, Hh);
    const maxD = Math.max(120, day), maxH = Math.max(KK('A'), 10), pm = Math.max(10, maxP), lpm = Math.log10(pm + 1);
    const X = d => pl + d / maxD * (W - pl - pr), Y = v => Hh - pb - v / maxH * (Hh - pt - pb), YP = v => Hh - pb - Math.log10(v + 1) / lpm * (Hh - pt - pb);
    c.strokeStyle = '#e2e8f0'; c.lineWidth = r; c.fillStyle = '#64748b'; c.font = `${10 * r}px system-ui,sans-serif`; c.textBaseline = 'middle';
    [0, .5, 1].forEach(f => { const y = Y(f * maxH); c.beginPath(); c.moveTo(pl, y); c.lineTo(W - pr, y); c.stroke(); c.textAlign = 'right'; c.fillText(Math.round(f * maxH), pl - 4 * r, y); c.textAlign = 'left'; const pv = Math.round(Math.pow(10, f * lpm) - 1); c.fillStyle = '#a21caf'; c.fillText(pv >= 1000 ? (pv / 1000).toFixed(1) + '千' : pv, W - pr + 4 * r, y); c.fillStyle = '#64748b'; });
    c.textAlign = 'center'; c.textBaseline = 'top'; c.fillText('0日', X(0), Hh - 14 * r); c.fillText(Math.round(maxD) + '日', X(maxD) - 8 * r, Hh - 14 * r);
    c.save(); c.translate(9 * r, (pt + Hh - pb) / 2); c.rotate(-Math.PI / 2); c.textBaseline = 'top'; c.fillText('宿主の数', 0, -6 * r); c.restore();
    if (hist.length < 2) return;
    const line = (fn, col, dash, wd) => { c.strokeStyle = col; c.lineWidth = wd * r; c.setLineDash(dash ? [5 * r, 4 * r] : []); c.beginPath(); hist.forEach((q, i) => { const y = fn(q); i ? c.lineTo(X(q.d), y) : c.moveTo(X(q.d), y); }); c.stroke(); c.setLineDash([]); };
    line(q => YP(q.P), '#a21caf', false, 2);
    line(q => Y(q.a), '#2b7bb9', false, 2.2); line(q => Y(q.ai), '#2b7bb9', true, 1.8);
    line(q => Y(q.b), '#c2410c', false, 2.2); line(q => Y(q.bi), '#c2410c', true, 1.8);
  }

  // ---------- 設計の操作 ----------
  const SEGS = [['live', '🏠 すむ場所', LIVE, 'ノミ・ダニ型は、宿主の免疫にあまり見つからないが、毛づくろいで取られやすい'], ['route', '🚶 うつり方', ROUTE, ''], ['cyc', '🔁 宿主の数', CYC, '中間宿主→終宿主：池の生きもの（中間宿主）で育ち、鳥・けもの（終宿主）に食べられて、そこでたまごを産む'], ['look', '🎨 見た目', LOOK, '']];
  $('kpGenes').innerHTML = SEGS.map(([k, lab, opts, tip]) => `<div class="field${k === 'route' || k === 'cyc' ? ' wide' : ''}"><label>${lab}</label><div class="kp-seg" data-k="${k}">${opts.map(([v, t]) => `<button type="button" data-v="${v}">${t}</button>`).join('')}</div><p class="kp-tip" id="kpT_${k}">${tip}</p></div>`).join('')
    + SL.map(([k, lab, , tip]) => `<div class="field"><label>${lab} <span class="hint">（<b id="kpV_${k}"></b>）</span></label><input type="range" id="kpK_${k}" min="0" max="100" step="1" aria-label="${lab}"><p class="kp-tip">${tip}</p></div>`).join('')
    + `<div class="field"><label>体の色</label><input type="range" id="kpK_hue" min="0" max="359" step="1" aria-label="体の色"></div>`;
  $('kpMeter').innerHTML = [['egg', 'たまごを作る力', ''], ['life', '寄生虫の寿命', ''], ['harm', '宿主への害', 'bad'], ['imm', '免疫に見つかりやすさ', 'bad']].map(([k, l, cl]) => `<div class="${cl}"><span>${l}</span><u><i id="kpM_${k}"></i></u></div>`).join('');
  function syncDesign() {
    document.querySelectorAll('#kpGenes .kp-seg').forEach(s => { const k = s.dataset.k; s.querySelectorAll('button').forEach(b => b.classList.toggle('on', String(design[k]) === b.dataset.v)); });
    $('kpT_route').textContent = ROUTE_TIP[design.route];
    $('kpT_cyc').textContent = design.cyc === 2 ? '池の生きもの（中間宿主）で育ち、鳥・けもの（終宿主）に食べられて、そこでたまごを産む' : (design.route === 'water' ? '宿主は池の生きもの（巻貝・小魚）だけ' : '宿主は鳥・けものだけ') + '。中間宿主はいらない';
    SL.forEach(([k, , w]) => { $('kpK_' + k).value = Math.round(design[k] * 100); $('kpV_' + k).textContent = k === 'egg' ? '1日に約' + fmtN(eggN(design.egg)) + '個' : (k === 'manip' && design.manip < .1 ? 'なし' : lv3(design[k], w)); });
    $('kpK_hue').value = Math.round(design.hue);
    const p = par(design), M = (k, v) => $('kpM_' + k).style.width = clamp(v * 100, 4, 100).toFixed(0) + '%';
    M('egg', Math.log10(p.f) / 3.3); M('life', (1 / (p.muB + p.groom)) / 240); M('harm', p.hB / .011); M('imm', p.immK / .014);
    const R0 = calcR(design, .82, .86, 0, 0), box = $('kpRbox');
    $('kpR0').textContent = R0 >= 100 ? '100+' : R0.toFixed(R0 < 10 ? 2 : 1);
    box.className = 'kp-r ' + (R0 < 1 ? 'lo' : R0 < 1.6 ? 'mid' : 'hi');
    const warn = p.hB > .006 && R0 > 1 ? '<span class="warn">⚠ 宿主への害が大きいので、宿主がへって共倒れになるかもしれません。</span>' : '';
    $('kpR0t').innerHTML = 'うつる数 R（1ぴきの宿主から、次に何びきの宿主へうつるかの見こみ）：' + (R0 < 1 ? '1より小さいので、広がれない見こみ' : R0 < 1.6 ? 'ぎりぎり広がれるかどうか' : '1より大きいので、広がる見こみ') + warn;
    if (!nameEdited) $('kpName').value = autoName(design);
    markNear(); if (!cycShow) drawMainCyc();
  }
  function touch() { dirty = true; $('kpGo').classList.add('dirty'); cycShow = null; syncDesign(); }
  $('kpGenes').addEventListener('click', e => { const b = e.target.closest('.kp-seg button'); if (!b) return; const k = b.parentNode.dataset.k; design[k] = k === 'cyc' ? +b.dataset.v : b.dataset.v; touch(); });
  SL.forEach(([k]) => $('kpK_' + k).addEventListener('input', e => { design[k] = +e.target.value / 100; touch(); }));
  $('kpK_hue').addEventListener('input', e => { design.hue = +e.target.value; touch(); });
  $('kpName').addEventListener('input', () => { nameEdited = $('kpName').value.trim() !== ''; });
  $('kpGo').addEventListener('click', () => { reset(); flash(`「${curName()}」を放しました`); $('kpWrap').scrollIntoView({ behavior: 'smooth', block: 'center' }); });
  $('kpRand').addEventListener('click', () => { design = randGenes(); nameEdited = false; cycShow = null; syncDesign(); reset(); flash(`おまかせで「${curName()}」ができました`); });
  $('kpAgain').addEventListener('click', () => { reset(); flash('もう一度、はじめから放します'); });
  $('kpImm').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; env.imm = +b.dataset.v; syncEnv(); flash(env.imm ? '宿主の免疫：あり' : '宿主の免疫：なし'); });
  $('kpE_hosts').addEventListener('input', e => { env.hosts = +e.target.value; syncEnv(); });
  $('kpE_hosts').addEventListener('change', () => { reset(); flash('宿主の数を変えて、はじめからやり直します'); });
  function syncEnv() { $('kpE_hosts').value = env.hosts; $('kpV_hosts').textContent = (env.hosts < 80 ? '少ない' : env.hosts > 120 ? '多い' : 'ふつう') + `・池${KK('A')}／鳥・けもの${KK('B')}まで`; document.querySelectorAll('#kpImm button').forEach(b => b.classList.toggle('on', +b.dataset.v === env.imm)); }
  function flash(s, ms) { const el = $('kpMsg'); el.textContent = s; el.classList.add('show'); clearTimeout(flash.t); flash.t = setTimeout(() => el.classList.remove('show'), ms || 2600); }
  function updPlay() { $('kpPlay').textContent = playing ? '⏸ 止める' : '▶ 動かす'; document.querySelectorAll('#kpWrap [data-sp]').forEach(b => b.classList.toggle('on', +b.dataset.sp === speedX)); }
  $('kpPlay').addEventListener('click', () => { playing = !playing; updPlay(); });
  document.querySelectorAll('#kpWrap [data-sp]').forEach(b => b.addEventListener('click', () => { speedX = +b.dataset.sp; playing = true; updPlay(); }));
  cv.addEventListener('pointerdown', e => {
    const r = cv.getBoundingClientRect(), x = (e.clientX - r.left) / r.width * WW, y = (e.clientY - r.top) / r.height * WH;
    let best = null, bd = 34 * 34; for (const h of hosts) { const q = (h.x - x) ** 2 + (h.y - y) ** 2; if (q < bd) { bd = q; best = h; } }
    sel = best; uiT = 0; if (!best) flash('宿主（巻貝・小魚・鳥・けもの）の上をタップしてください', 1800);
  });
  (function () { const fs = $('kpFs'), panel = $('resultPanel'), req = panel.requestFullscreen || panel.webkitRequestFullscreen;
    if (req) { fs.hidden = false; fs.addEventListener('click', () => { const cur = document.fullscreenElement || document.webkitFullscreenElement; if (cur) (document.exitFullscreen || document.webkitExitFullscreen).call(document); else { const pr = req.call(panel); if (pr && pr.catch) pr.catch(() => flash('全画面にできませんでした')); } }); } })();

  // ---------- 図かん ----------
  const KEY = 'shimulabo_kiseichuu_v1';
  const loadBook = () => { try { const b = JSON.parse(localStorage.getItem(KEY) || '[]'); return Array.isArray(b) ? b.filter(p => p && p.g && typeof p.g.take === 'number').slice(0, 12) : []; } catch (e) { return []; } };
  const saveBook = b => { try { localStorage.setItem(KEY, JSON.stringify(b)); return true; } catch (e) { flash('保存できませんでした（ブラウザの設定を確認してください）'); return false; } };
  let book = [];
  function bdesc(g) { return `${g.live === 'out' ? '体の外' : '体の中'}・${RL[g.route]}・${g.cyc === 2 ? '中間宿主あり' : '宿主1種類'}・栄養${lv3(g.take, ['少し', 'ふつう', 'たくさん'])}`; }
  function renderBook() {
    book = loadBook(); $('kpBookEmpty').style.display = book.length ? 'none' : '';
    $('kpBook').innerHTML = book.map((p, i) => `<div class="kp-card" data-i="${i}"><canvas aria-label="${esc(p.name)}の絵"></canvas><b>${esc(p.name)}</b><span>${esc(bdesc(p.g))}${p.res ? '<br>' + esc(p.res) : ''}</span><div class="kp-cbtn"><button type="button" data-a="go">放す</button><button type="button" data-a="del" aria-label="消す">🗑</button></div></div>`).join('');
  }
  function resText() { const k = counts(); return endState === 'collapse' ? `${day}日目に共倒れ` : endState === 'extinct' ? `${day}日目に絶えた` : `${day}日目・寄生虫${totalL()}ぴき・宿主${k.a + k.b}`; }
  $('kpSave').addEventListener('click', () => {
    const b = loadBook(); if (b.length >= 12) { flash('図かんはいっぱいです（12種まで）。どれかを消してください'); return; }
    const same = JSON.stringify(simG) === JSON.stringify(design);
    b.unshift({ name: curName().slice(0, 20), g: clone(design), res: same && day > 0 ? resText() : '' }); if (saveBook(b)) { renderBook(); flash(`「${curName()}」を図かんに保存しました📖`); }
  });
  $('kpBook').addEventListener('click', e => {
    const btn = e.target.closest('button'), card = e.target.closest('.kp-card'); if (!btn || !card) return;
    const i = +card.dataset.i, b = loadBook(), p = b[i]; if (!p) return;
    if (btn.dataset.a === 'go') { design = Object.assign(clone(design), p.g); $('kpName').value = p.name; nameEdited = true; cycShow = null; syncDesign(); reset(); flash(`「${p.name}」を放しました`); $('kpWrap').scrollIntoView({ behavior: 'smooth', block: 'center' }); }
    if (btn.dataset.a === 'del') { if (!confirm(`「${p.name}」を図かんから消しますか？`)) return; b.splice(i, 1); saveBook(b); renderBook(); }
  });

  // ---------- シェア ----------
  function shareText() { return endState === 'collapse' ? `自分だけの寄生虫「${simName}」は、${day}日目に宿主と共倒れになってしまいました…🦠` : endState === 'extinct' ? `自分だけの寄生虫「${simName}」は、${day}日目に絶えてしまいました🍂` : `自分だけの寄生虫「${simName}」を池と草地に放したら、${day}日目で${totalL()}ぴきに。宿主とつり合っています🦠`; }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flash('コピーしました'); } catch (e) { flash('コピーできませんでした'); } });

  // ---------- 動かす ----------
  let tPrev = performance.now(), frame = 0, pvBl = 0, pvT = 2, lastW = 0;
  function tickAnim(dt) {
    amb += dt;
    for (const h of hosts) moveHost(h, dt);
    for (let i = ghosts.length - 1; i >= 0; i--) { ghosts[i].t += dt; if (ghosts[i].t > 2) ghosts.splice(i, 1); }
    for (let i = fx.length - 1; i >= 0; i--) { fx[i].t += dt; if (fx[i].t > 1.2) fx.splice(i, 1); }
  }
  function side(dt) {
    frame++; pvT -= dt; if (pvT <= 0) { pvT = 2.5 + Math.random() * 3; pvBl = 1; } if (pvBl > 0) pvBl = Math.max(0, pvBl - dt * 5);
    portrait($('kpPv'), design, amb, { blink: pvBl, ruler: true });
    if (frame % 4 === 0) { const th = document.querySelectorAll('#kpBook canvas'); for (let i = 0; i < th.length; i++) if (book[i]) portrait(th[i], book[i].g, amb + i * 1.7); }
    const w = $('kpCyc').clientWidth; if (w !== lastW) { lastW = w; drawMainCyc(); drawRealCyc(); }
    const now = performance.now(); if (now - uiT > 250) { uiT = now; ui(); } if (now - gT > 500) { gT = now; drawGraph(); }
  }
  function loop(now) {
    const dt = Math.min(.05, (now - tPrev) / 1000); tPrev = now;
    if (playing && !endState) { acc += dt * DPS * speedX; let n = 0; while (acc >= 1 && n < 64 && !endState) { simDay(); acc -= 1; n++; } }
    tickAnim(dt); draw(); side(dt); requestAnimationFrame(loop);
  }
  size(); syncEnv(); renderReal(); syncDesign(); renderBook(); reset(); updPlay(); ui(); drawGraph();
  requestAnimationFrame(loop);

  // ---------- テスト用（裏のタブでは requestAnimationFrame が止まるため） ----------
  window.__t = {
    step(days) { const n = Math.round(days || 1); for (let i = 0; i < n && !endState; i++) simDay(); tickAnim(.3); draw(); uiT = 0; gT = 0; side(.016); return this.s; },
    set(o) {
      let ch = false; for (const k in o) { if (k in design) { design[k] = o[k]; ch = true; } }
      if ('imm' in o) env.imm = o.imm ? 1 : 0; if ('hosts' in o) { env.hosts = clamp(+o.hosts, 50, 150); ch = true; }
      if ('speedX' in o) speedX = o.speedX; if ('play' in o) playing = !!o.play; if (o.name) { $('kpName').value = o.name; nameEdited = true; }
      cycShow = null; syncDesign(); syncEnv(); updPlay(); if (ch || o.restart) reset({ n: o.n });
      return this.s;
    },
    random() { design = randGenes(); nameEdited = false; cycShow = null; syncDesign(); reset(); return clone(design); },
    showCycle(id) { cycShow = id || null; drawMainCyc(); },
    select(i) { sel = hosts[i] || null; uiT = 0; ui(); },
    get design() { return clone(design); }, calcR, par,
    get s() {
      const k = counts(); let bad = nanSeen; for (const h of hosts) if (h.x !== h.x || h.L !== h.L || h.imm !== h.imm) bad = true;
      return { day, A: [k.a, k.ai], B: [k.b, k.bi], para: totalL(), pool: +pool.toFixed(2), R0: +calcR(simG, .82, .86, 0, 0).toFixed(3), Rnow: +curR.toFixed(3), imm: +k.im.toFixed(3), end: endState, why: endWhy, deaths: Object.assign({}, cnt), nan: bad, world: [WW, WH], canvas: [cv.width, cv.height] };
    },
  };
})();
"""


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
    refs = "".join(f"<li>{esc(r)}</li>" for r in REFS)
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
    <p class="kp-note" style="font-weight:400">{esc(NOTE)}</p>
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
