# -*- coding: utf-8 -*-
"""パン屋さん体験（リクエスト「パン屋さん」）のページを作る。 python3 scripts/gen_panya_san.py → そのあと python3 scripts/_patch_fig3d.py panya-san"""
import hashlib, io, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLUG = "panya-san"
NAME = "パン屋さん体験 3D"
CAT = "あそぶ・実験"
REQ = "パン屋さん"   # 読者のリクエスト（原文のまま）
TITLE = "パン屋さん体験 3D｜こねて、ふくらませて、石がまで焼くシミュレーター｜シミュラボ"
DESC = ("パン屋さんになって、フランスパン・クロワッサン・食パンなど6種類を焼く無料の3Dシミュレーター。かまの温度と時間を決めると、"
        "ふくらみ・焼き色・皮の厚さを熱の伝わり方から計算。切った中まで見られます。")
OG_T = "パン屋さん体験\n石がまで焼こう"
OG_D = "生地をふくらませて、形を作って、石がまで焼く。温度と時間で焼き色が変わる、パン屋さんの3D。"
LEAD = "朝4時、パン屋さんの1日が始まります。生地をふくらませて、形を作って、石がまで焼こう。温度と時間を変えると、焼き上がりも変わります。"
NOTE = ("温度・皮の厚さ・焼き色は、外からの熱が中へ伝わり、水がぬけて皮ができるようすを1分ごとに計算したものです。パンの大きさ、熱の伝わりやすさ、色づきの速さは、"
        "このページの<b>設定（めやす）</b>です。家のオーブンや本物の店とは、時間や焼き色がちがいます。")


def a(url, t=None): return f'<a href="{url}" target="_blank" rel="noopener">{t or url}</a>'


U = dict(
    bake="https://bakerpedia.com/processes/baking/",
    cro="https://bakerpedia.com/processes/croissant/",
    bag="https://bakerpedia.com/processes/baguette/",
    exp="https://annex.exploratorium.edu/cooking/icooks/4-1-03.html",
    king="https://www.kingarthurbaking.com/pro/reference/water",
    waza="https://waza.mhlw.go.jp/shokushu/list/pan.html",
    job="https://shigoto.mhlw.go.jp/User/Occupation/Detail/2",
    coupe="https://delishkitchen.tv/articles/1172",
)

FAQ = [
    ("パンは、どうしてふくらむのですか？", "生地の中の酵母が糖を食べて、ガスを出すからです。ガスは泡になって、生地の中にたまります。かまに入れると、中の温度が35〜70℃のあいだに、泡がぐんとふくらみます。"),
    ("どうして、皮だけが茶色くなるのですか？", "皮は水がぬけて、100℃より熱くなるからです。茶色い色と香りが生まれる反応は、105℃をこえたあたりから進みます。中は水が残っているので、100℃くらいまでしか上がらず、白いままです。"),
    ("フランスパンの切れ目は、何のためにあるのですか？", "生地がふくらみやすくなり、火も通りやすくなるからです。切れ目は「クープ」とよばれます。切れ目がないと、先に固まった皮にじゃまされて、うまくのびません。"),
    ("家のオーブンでも、同じ温度と時間で焼けますか？", "そのままは使えません。オーブンの大きさ、火の当たり方、生地の重さで変わるからです。このページは、温度と時間で何が変わるかを見るためのものです。家で焼くときは、レシピとオーブンの説明書に合わせてください。"),
    ("パン屋さんになるのに、資格はいりますか？", "パンを作る仕事につくのに、必ず要る資格はありません。腕前をしめす国の検定に「パン製造技能士」があります。店を開くときは、保健所の許可など、別の手続きが要ります。"),
    ("焼いたパンの写真は保存できますか？", "できます。3Dの右上にあるカメラのボタンを押すと、いま見えている場面を画像で保存できます。"),
]

REL = [("curry-tsukuru", "🍛", "カレーを作るシミュレーター"), ("tenpo-keiei", "🏪", "この店、あと3ヶ月でつぶれます。"), ("nail-gradation", "💅", "ネイリスト体験 3D"),
       ("slime-bokujou", "🫧", "スライム牧場"), ("yuuenchi-tsukuru", "🎠", "遊園地を作るシミュレーター"), ("kouso-hannou-sokudo", "🧪", "酵素の反応速度")]

ARTICLE = f"""
    <h2>皮は茶色いのに、中が白いのはなぜ？</h2>
    <p>同じかまで焼いているのに、皮はこんがり、中は白くてふわふわです。ひみつは<b>水</b>にあります。</p>
    <p>水が残っている所は、水が蒸気になるときに熱を使います。だから、まわりが220℃でも、100℃くらいより上がりません。いっぽう、いちばん外は水がぬけてかわき、100℃をこえて熱くなります。茶色い色と香りが生まれる「メイラード反応」が進むのは、<b>105℃より上</b>です（{a(U['bake'], '製パンの専門サイト BAKERpedia・英語')}）。だから、皮はこんがり、中は白いままになります。</p>
    <p>このページの計算では、フランスパンを220℃で25分焼くと、皮は約167℃、中は約97℃、皮の厚さは約4mmになりました。</p>

    <h2>かまの中で、順番に起きること</h2>
    <p>かまに入れたパンの中では、温度が上がるにつれて、ちがうことが次々に起きます。</p>
    <div class="py-tw"><table class="py-tb"><thead><tr><th>生地の温度</th><th>起きること</th></tr></thead><tbody>
    <tr><td><b>35〜70℃</b></td><td>ガスがふくらみ、パンがぐんと大きくなる</td></tr><tr><td><b>60〜70℃</b></td><td>酵母が死に、ガスを出さなくなる。たんぱく質が固まり始める</td></tr><tr><td><b>76℃〜</b></td><td>でんぷんが水を吸ってふくらみ、固まり始める</td></tr><tr><td><b>105℃〜</b></td><td>皮だけが茶色くなる</td></tr><tr><td><b>160℃</b></td><td>糖がこげて、カラメルになる</td></tr></tbody></table></div>
    <p>はじめに、酵母が出したガスがふくらみます。やがて酵母は死に、でんぷんとたんぱく質が固まって、パンの骨組みができます。</p>
    <p>ふくらむのと、固まるのは、ほとんど入れかわりです。早く固まりすぎると、小さなパンになります。上のグラフで、中の温度（オレンジの線）が色の帯を通るところを見てください。</p>

    <h2>温度が高すぎると、小さくてこげたパンになる</h2>
    <p>「早く焼きたいから、もっと熱くしよう」と、280℃で焼いてみてください。皮が先にかわいて固まり、中がふくらもうとしても、のびられません。しかも、中に火が通るころには、皮はまっ黒です。</p>
    <p>反対に150℃だと、火は通っても、なかなか色がつきません。「焼き時間でくらべる」を押すと、5つのパンをならべて見くらべられます。</p>
    <p>フランスパンの目安として、BAKERpediaは205〜220℃で20〜30分をあげています（{a(U['bag'], 'バゲットの説明・英語')}）。クロワッサンは200℃で10〜20分です（{a(U['cro'], 'クロワッサンの説明・英語')}）。</p>

    <h2>フランスパンに、蒸気を入れるわけ</h2>
    <p>フランスパンを焼くとき、パン屋さんは最初に<b>蒸気</b>を入れます。皮がかわくのをおくらせて、のびる時間をかせぐためです（{a(U['exp'], 'サンフランシスコの科学館の解説・英語')}）。</p>
    <p>もう1つの役目は、つやです。ぬれた表面で、でんぷんがふくらんで、つやのあるまくになります。蒸気が役に立つのは、焼き時間の<b>はじめの3分の1ほど</b>。あとから入れても、取り返せません（{a(U['king'], 'アメリカの製粉会社の解説・英語')}）。</p>
    <p>皮に入れる切れ目は「クープ」とよばれます。生地がふくらみやすくなり、火の通りも助けます（{a(U['coupe'], 'クープの解説')}）。</p>

    <h2>クロワッサンの層は、かけ算でふえる</h2>
    <p>クロワッサンの生地には、うすいバターがはさんであります。のばして、3つに折る。これをくり返すと、バターの層は3倍ずつふえます。</p>
    <p>バター1枚から始めて3回折ると、<b>1→3→9→27</b>。はじめにバターを2枚にしておけば、54になります。BAKERpediaの作り方も、バター2枚から三つ折りを3回して、54の層です。</p>
    <p>焼くと、層のあいだにとじこめられた水が蒸気になります。蒸気が層を押し広げるので、すきまができます。上の「切る」で、うずまきのすきまを見てください。</p>

    <h2>パン屋さんの仕事</h2>
    <p>パン屋さんの朝は早く、まだ暗いうちから仕込みが始まる店もあります。大きな流れは、次のとおりです（{a(U['job'], '厚生労働省 job tag「パン製造、パン職人」')}）。</p>
    <ol><li><b>仕込み：</b>粉・酵母・塩などの材料をはかって、まぜて、こねる</li><li><b>発酵：</b>生地をふくらませる</li><li><b>分割と成形：</b>同じ重さに分けて、形を作る</li><li><b>もう一度ふくらませる</b></li><li><b>焼き上げ：</b>パンに合わせて、温度と時間を決める</li></ol>
    <p>このページの「作るところを見る」は、見やすいように、いくつかの手順をまとめています。本物は、この何倍も手間と時間がかかります。</p>
    <p>腕前をしめす国の検定には「パン製造技能士」があります（{a(U['waza'], '厚生労働省「技のとびら」')}）。</p>

    <h2>かまを使うときに、気をつけること</h2>
    <ul>
      <li>オーブンの中と天板は、とても熱くなります。子どもだけで使わず、おとなといっしょに。</li>
      <li>出すときは、かわいたオーブン用の手ぶくろを使います。ぬれた布は、熱が伝わりやすくて危険です。</li>
      <li>家のオーブンに水をかけて蒸気を出すのは、やめましょう。やけどや故障のもとです。説明書にある方法だけを使います。</li>
    </ul>

    <h2>このページで決めたこと（めやす）</h2>
    <ul>
      <li>パンの太さ・形・熱の伝わりやすさは、下の目安の時間で中が97℃前後になるように決めました。</li>
      <li>「ふくらみ」は、目安の温度と時間で焼いたときを100%としています。</li>
      <li>かまの温度は、焼いているあいだ変わらないことにしています。本物の石がまは、場所によって温度がちがいます。</li>
      <li>焼き色は、皮の温度が高いほど速く進む式で計算しました。砂糖や卵の量のちがいは、パンごとの設定にまとめています。</li>
    </ul>
"""

REFS = [
    f"BAKERpedia「Baking」（英語）{a(U['bake'])}",
    f"BAKERpedia「Baguette」（英語）{a(U['bag'])}",
    f"BAKERpedia「Croissant」（英語）{a(U['cro'])}",
    f"Exploratorium「The Accidental Scientist: Science of Cooking」（英語）{a(U['exp'])}",
    f"King Arthur Baking「Water」（英語）{a(U['king'])}",
    f"厚生労働省 職業情報提供サイト job tag「パン製造、パン職人」{a(U['job'])}",
    f"厚生労働省 技のとびら「パン製造技能士」{a(U['waza'])}",
    f"デリッシュキッチン「パンのクープとは？」{a(U['coupe'])}",
]

STYLE = r"""
<style>
.py-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:linear-gradient(100deg,#fff6e6,#fdeed8 60%,#fbe6cf);border:1.5px solid #ecd0a6;border-radius:12px;padding:9px 13px;margin:12px 0 14px;font-size:13.5px;line-height:1.6}.py-req b{color:#8a4d17;font-size:12.5px;white-space:nowrap}.py-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px}
.py-note{font-size:12.5px;line-height:1.7;color:var(--ink-2);margin:8px 0 12px}.panel.py{padding-top:14px}[hidden]{display:none!important}
#view3d.py-st{height:min(76vh,660px);background:linear-gradient(160deg,#4a3120,#2a1a10);box-shadow:0 18px 40px rgba(90,50,20,.28)}#view3d.py-st .load{color:#ffe3bd}
#pyName{position:absolute;left:14px;top:12px;z-index:3;font-size:15px;font-weight:900;letter-spacing:.05em;color:#fff;background:rgba(38,22,12,.52);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);border-radius:99px;padding:6px 15px;pointer-events:none}
.py-ic{position:absolute;right:58px;top:12px;z-index:3;display:flex;gap:6px}.py-ic button{width:40px;height:40px;border:0;border-radius:50%;font-size:17px;color:#fff;background:rgba(20,12,8,.5);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);cursor:pointer}
#pyPop{position:absolute;left:50%;bottom:80px;transform:translate(-50%,8px);z-index:3;width:max-content;max-width:92%;text-align:center;color:#fff;background:rgba(34,20,11,.62);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);border-radius:16px;padding:8px 20px 10px;opacity:0;pointer-events:none;transition:opacity .4s,transform .4s}#pyPop.on{opacity:1;transform:translate(-50%,0)}#pyPop b{display:block;font-size:18px;font-weight:900;line-height:1.45}#pyPop span{font-size:13.5px;font-weight:600;line-height:1.6;display:block;color:#ffe9cd}#pyPop span:empty{display:none}
#pyAct{position:absolute;left:0;right:0;bottom:16px;z-index:3;display:flex;justify-content:center;gap:9px;pointer-events:none}#pyAct button{pointer-events:auto;border:0;border-radius:999px;font:inherit;font-weight:900;font-size:15.5px;min-height:50px;padding:10px 22px;cursor:pointer;white-space:nowrap;color:#4a2810;background:rgba(255,248,236,.93);box-shadow:0 6px 18px rgba(40,20,8,.32)}#pyAct #pyMy{color:#fff;background:linear-gradient(100deg,#f29a2e,#dd5a24 60%,#b83a1e);box-shadow:0 8px 22px rgba(170,60,20,.42)}#pyAct button:active{transform:translateY(2px)}
#pyBar{position:absolute;left:0;bottom:0;height:5px;width:0;z-index:4;background:linear-gradient(90deg,#ffe0a0,#f29a2e,#c2431f)}
#pyHud{position:absolute;left:50%;top:12px;transform:translateX(-50%);z-index:3;display:flex;align-items:center;gap:14px;color:#fff;background:rgba(28,14,8,.66);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);border-radius:18px;padding:7px 18px 8px;font-size:13px;font-weight:700;pointer-events:none;white-space:nowrap}#pyHud b{font-size:23px;font-weight:900;font-variant-numeric:tabular-nums;display:inline-block;min-width:1.2em;text-align:right;margin:0 1px 0 4px}#pyHud .s b{color:#ff9f5c;min-width:1.75em}#pyHud .c b{color:#ffd27a;min-width:1.75em}
#view3d .py-t span{font-size:15px;font-weight:900}#view3d .py-t.key span{background:#d8622a;color:#fff}
#view3d.og{position:fixed;inset:0;height:100vh!important;z-index:2147483000;border-radius:0;margin:0}#view3d.og>*:not(canvas){display:none!important}
.py-h{font-weight:800;font-size:14px;margin:18px 0 8px;display:flex;justify-content:space-between;align-items:baseline;gap:8px}.py-h small{font-weight:600;font-size:12px;color:var(--ink-2)}
#pyPick{display:grid;grid-template-columns:repeat(6,1fr);gap:8px}#pyPick button{border:2px solid transparent;background:#fff8ec;border-radius:16px;padding:4px 4px 7px;font:inherit;font-size:13px;font-weight:800;color:var(--ink);cursor:pointer;min-width:0;line-height:1.35}#pyPick img{display:block;width:100%;height:auto;aspect-ratio:132/100;object-fit:cover;border-radius:12px;margin-bottom:5px;background:#e9d8bf}#pyPick span{white-space:nowrap}#pyPick button.on{border-color:#d8622a;background:#fff}
.py-2{display:grid;grid-template-columns:1fr 1fr;gap:8px 24px;margin-top:14px}.py-sl{min-width:0}.py-sl .r{display:flex;justify-content:space-between;align-items:baseline;font-size:14px;font-weight:800}.py-sl .r b{color:#b8481c;font-size:19px}.py-sl input{width:100%;height:36px;margin:0;accent-color:#d8622a;touch-action:pan-y}.py-sl input:disabled{opacity:.45}
.py-row{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:8px}.py-row button{border:1.5px solid var(--line);background:#fff;border-radius:99px;font:inherit;font-size:13.5px;font-weight:800;color:var(--ink);min-height:44px;padding:6px 16px;cursor:pointer;white-space:nowrap}.py-row button.on{background:linear-gradient(100deg,#eb8a2c,#d0521f);border-color:transparent;color:#fff}#pySt{display:flex;gap:6px;align-items:center;font-size:13.5px;font-weight:800}
#pyV{background:linear-gradient(110deg,#fff5e2,#fdebd3);border-radius:13px;padding:11px 15px;font-weight:800;font-size:15px;margin:14px 0 0;line-height:1.6;color:#5b3012}
.py-cards{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;margin-top:12px}.py-cards div{background:#fff;border:1.5px solid var(--line);border-radius:12px;padding:9px 11px 9px;min-width:0}.py-cards span{display:block;font-size:12px;font-weight:700;color:var(--ink-2)}.py-cards b{font-size:21px;line-height:1.4;color:#6b3415;white-space:nowrap;font-variant-numeric:tabular-nums}.py-cards em{font-style:normal;font-size:13px;font-weight:800;color:#6b3415;margin-left:2px}.py-cards i{display:block;height:15px;border-radius:9px;margin:5px 0 3px;border:1px solid rgba(80,40,10,.14)}.py-cards #pyK1w{font-size:14.5px}
#pyGraph{display:block;width:100%;height:250px;border-radius:12px;background:#fffdf8;border:1.5px solid var(--line)}.py-lg{display:flex;gap:16px;font-size:12.5px;font-weight:700;color:var(--ink-2);margin:7px 0 0}.py-lg i{display:inline-block;width:22px;height:5px;border-radius:3px;vertical-align:3px;margin-right:6px}
.py-tw{overflow-x:auto}.py-tb{width:100%;border-collapse:collapse;font-size:14px;margin:8px 0 14px}.py-tb th,.py-tb td{border:1px solid var(--line);padding:8px 10px;text-align:left}.py-tb th{background:#fbeedb}.py-tb td:first-child{white-space:nowrap}.article ol li{margin:4px 0}.article .seo-refs li{overflow-wrap:anywhere}
@media (max-width:640px){#view3d.py-st{height:min(68vh,540px);margin:0 -10px;width:calc(100% + 20px)}#pyName{font-size:13.5px;padding:6px 13px;left:10px}#pyPop{bottom:70px;padding:7px 15px 8px}#pyPop b{font-size:16px}#pyPop span{font-size:12.5px}#pyAct{bottom:12px;gap:6px}#pyAct button{font-size:13.5px;padding:9px 11px;min-height:48px}#pyHud{top:60px;gap:11px;padding:6px 14px 7px;font-size:12px}#pyHud b{font-size:20px}#pyPick{grid-template-columns:repeat(3,1fr)}#pyPick button{font-size:12.5px}.py-2{grid-template-columns:1fr;gap:4px}.py-cards{grid-template-columns:repeat(6,1fr);gap:7px}.py-cards div{grid-column:span 2;padding:8px 9px}.py-cards div:nth-child(1),.py-cards div:nth-child(2){grid-column:span 3}#pyGraph{height:220px}.py-row button{padding:6px 13px;font-size:13px}}
</style>
"""

BODY = r"""
  <section class="panel py">
    <div id="view3d" class="py-st" role="img" aria-label="朝の光がさすパン屋さんの作業台の3D。まな板の上に焼きたてのパンが1つ、後ろにほかのパンと、パンでいっぱいの棚。温度と時間を変えると、パンの焼き色とふくらみが変わる">
      <div class="load">かまを温めています…</div>
      <div id="pyName"></div>
      <div class="py-ic"><button type="button" id="pyShot" aria-label="写真を保存">📷</button><button type="button" id="pySnd" aria-label="音を出す・消す">🔇</button></div>
      <div id="pyHud" hidden><span><b id="pyM">0</b>分</span><span class="s">皮<b id="pyS">28</b>℃</span><span class="c">中<b id="pyC">28</b>℃</span></div>
      <div id="pyPop" aria-live="polite"></div>
      <div id="pyAct"><button type="button" id="pyGo">▶ 作るところを見る</button><button type="button" id="pyMy">🔥 自分で焼く</button><button type="button" id="pyCut">🔪 切る</button></div>
      <div id="pyBar"></div>
    </div>

    <p class="py-h">パンをえらぶ</p>
    <div id="pyPick" role="group" aria-label="パンの種類"></div>

    <div class="py-2"><div class="py-sl"><div class="r"><label for="pyT">🔥 かまの温度</label><b id="pyTV"></b></div><input type="range" id="pyT" min="140" max="300" step="5" value="200"></div><div class="py-sl"><div class="r"><label for="pyMin">⏱ 焼く時間</label><b id="pyMinV"></b></div><input type="range" id="pyMin" min="0" max="60" step="0.5" value="16"></div></div>
    <div class="py-row"><div id="pySt" role="group" aria-label="蒸気">💨 蒸気 <button type="button" data-v="1">入れる</button><button type="button" data-v="0">入れない</button></div><button type="button" id="pyBack">目安にもどす</button><button type="button" id="pyRow" aria-pressed="false">🥖 焼き時間でくらべる</button></div>
    <p id="pyV" aria-live="polite"></p>
    <div class="py-cards"><div><span>焼き色</span><i id="pyK1"></i><b id="pyK1w"></b></div><div><span>ふくらみ</span><b id="pyK5"></b><em>%</em></div><div><span>皮の温度</span><b id="pyK2"></b><em>℃</em></div><div><span>中の温度</span><b id="pyK3"></b><em>℃</em></div><div><span>皮の厚さ</span><b id="pyK4"></b><em>mm</em></div></div>

    <p class="py-h">皮と中の温度は、こう変わる</p>
    <canvas id="pyGraph" role="img" aria-label="焼いた時間と、皮の温度・中の温度のグラフ。中は100℃くらいで止まり、皮はその上まで上がる"></canvas>
    <p class="py-lg"><span><i style="background:#7b3513"></i>皮の温度</span><span><i style="background:#e08a2c"></i>中の温度</span></p>
    <div style="text-align:center;margin-top:18px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="actions"><button class="btn btn-x" id="shareBtn" type="button">𝕏 でシェア</button></div>
  </section>
"""


def build():
    # 共通の枠（頭・上の帯・下の帯）は、公開ずみのロケットのページと同じ作り
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import gen_rocket_mado as R
    for s, _, _ in REL: assert os.path.isfile(os.path.join(ROOT, "sims", s, "index.html")), f"関連リンクのページがありません: {s}"
    md = hashlib.md5()
    for f in ("view3d.js", "ui.js", "bread.js", "heat.js", "stage.js"): md.update(io.open(os.path.join(ROOT, "sims", SLUG, f), "rb").read())
    ver = md.hexdigest()[:8]
    R.SLUG, R.NAME, R.CAT, R.REQ, R.TITLE, R.DESC, R.OG_T, R.OG_D, R.LEAD, R.NOTE = SLUG, NAME, CAT, REQ, TITLE, DESC, OG_T, OG_D, LEAD, NOTE
    R.FAQ, R.REL, R.ARTICLE, R.REFS, R.STYLE, R.BODY, R.STOPS, R.TIMES = FAQ, REL, ARTICLE, REFS, STYLE, BODY, [], []
    real = io.open
    class IO:   # もとの版番号の計算（ロケットの部品名）をよける
        def __getattr__(s, k): return getattr(io, k)
        def open(s, p, *a, **k): return real(p if os.path.isfile(p) else os.path.join(ROOT, "sims", SLUG, "view3d.js"), *a, **k)
    R.io = IO(); h = R.build()
    h = re.sub(r'<script type="module" src="view3d\.js\?v=\w+"></script>', f'<script type="module" src="ui.js?v={ver}"></script>', h)
    h = h.replace("rm-req", "py-req").replace('class="rm-note"', 'class="py-note"')
    assert "rm-" not in h.replace("form-", ""), "ロケットの部品の名前が残っています"
    return h


if __name__ == "__main__":
    out = os.path.join(ROOT, "sims", SLUG, "index.html")
    h = build(); io.open(out, "w", encoding="utf-8", newline="\n").write(h)
    print("wrote", out, len(h))
