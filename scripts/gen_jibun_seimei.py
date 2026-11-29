# -*- coding: utf-8 -*-
"""自分だけの生きものを作るシミュレーター（2026-11-29・リクエスト「自分だけの生命を作る」）
   sims/jibun-seimei/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_jibun_seimei.py"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "jibun-seimei"
NAME = "自分だけの生きものを作るシミュレーター"
CAT = "あそぶ・実験"
TITLE = "自分だけの生きものを作る｜水そうで育てて、くらべるシミュレーター（設計図・突然変異・自然選択）｜シミュラボ"
DESC = ("体の大きさ・形・ひれ・しっぽ・目・口・色と模様・とげ・速さを決めると、自分だけの生きものが水そうに生まれて、泳ぎ、えさを食べ、育ち、子どもを残します。"
        "えさの量・水の温度・天敵・水の流れを変えると、生きのびやすい体が変わります。世代がすすむと設計図の平均が少しずつ動くようすをグラフで見られ、図かんに保存した2種をくらべることもできます。")
OG_T = "自分だけの生きものを作る 水そうで育てて、くらべるシミュレーター"
OG_D = "体の設計図を決めると、自分だけの生きものが水そうで泳ぎ、食べ、子どもを残す。環境を変えて、どんな体が生きのびるかくらべよう。"
H1 = "自分だけの生きものを作る<br>水そうで育てて、くらべる"
LEAD = ("体の大きさや形、ひれ、目、口、とげなどの「設計図」を決めると、自分だけの生きものが水そうに生まれて、泳ぎ、えさを食べ、育ち、子どもを残します。"
        "えさの量や水の温度、天敵のいる・いないを変えて、どんな体が生きのびやすいかをくらべてみましょう。")
NOTE = "💌 リクエスト「自分だけの生命を作る」から作りました。これは仕組みを見るための簡単なモデルです。本物の生きものは、もっとたくさんの条件の中で生きています。"

FAQ = [
    ("どうやって遊びますか？", "「② 設計図」のつまみで体のつくりを決めて、「🐣 この生きものを水そうに放す」を押します。生きものは緑のえさを食べてエネルギーをため、十分にたまると子どもを1ぴき産みます。「③ 水そうの環境」でえさの量や水の温度、天敵、水の流れを変えられます。水そうをタップ（クリック）すると、その場所にえさをまけます。すぐに絶滅してしまうときは、体を小さく、動きをゆっくりにするか、えさをふやしてみてください。"),
    ("生きものが、自分で体を変えて進化しているのですか？", "いいえ。1ぴきの体のつくりは、生まれてから死ぬまで変わりません。子どもが生まれるときに、設計図がたまたま少しだけ変わることがあり（突然変異）、その中で環境に合っていたものが、より多くの子どもを残します。その結果、世代をこえて水そう全体の「割合」が変わっていきます。「速くなりたい」と思って速くなるわけではなく、進化に目的や目標はありません。"),
    ("いちばん強い設計はありますか？", "どんな環境でもいちばん強い、という設計はありません。たとえば、とげやこうらは天敵がいるときには役に立ちますが、天敵がいないときには、重くてエネルギーを使うだけの荷物になります。環境が変わると、有利な体も変わります。図かんの「くらべる」で、同じ2種を環境だけ変えてくらべてみてください。"),
    ("図かんはどこに保存されますか？", "このブラウザの中（ローカルストレージ）だけに保存されます。サーバーには送られません。ブラウザの記録を消したり、別の端末で開いたりすると、図かんは見えなくなります。"),
]
REL = [("jibun-shokubutsu", "🌱", "自分だけの植物を作って育てる"), ("shinka-sim", "🧬", "進化シミュレーター"),
       ("shokumotsu-rensa", "🐟", "食物連鎖ピラミッドのシミュレーター（自然界のつり合い・生産者・消費者・分解者）")]

ARTICLE = """
<h2>生きものの体は「設計図」で決まる</h2>
<p>生きものの体の大きさや形、色などの特ちょう（形質）は、親から受けついだ<b>遺伝子</b>のはたらきで決まります。遺伝子の本体は、DNAという物質です。このシミュレーターでは、遺伝子のかわりに、体の大きさ・形・ひれ・目・口などの<b>つまみの数字</b>を「設計図」として使っています。</p>
<p>本物の生きものでは、同じ遺伝子をもっていても、育つ環境（食べものの量や温度など）によって体のようすが変わります。このシミュレーターでも、えさをたくさん食べた個体はおなかがふくらみ、生まれたばかりの個体は小さく描かれます。</p>

<h2>体の形と暮らしは、つり合っている（トレードオフ）</h2>
<p>「何かを得ると、かわりに何かを失う」関係を<b>トレードオフ</b>といいます。このシミュレーターでは、どのつまみにも、よい面と困る面の両方があります。</p>
<ul>
<li><b>体が大きい</b>：エネルギーをたくさんためられて長生きしやすいが、毎日たくさん食べないと足りない。</li>
<li><b>動きが速い</b>：えさに先にたどりつけて、天敵からもにげやすいが、すぐにおなかがへる。</li>
<li><b>目が大きい</b>：遠くのえさや天敵に早く気づけるが、そのぶんエネルギーを使う。</li>
<li><b>とげ・こうらがある</b>：天敵に食べられにくいが、重くて泳ぎがおそくなり、エネルギーも使う。</li>
<li><b>体が丸い／細長い</b>：丸い体はたくわえが多いが、水の抵抗が大きく、流されやすい。細長い体はその反対。</li>
</ul>
<p>だから、「ぜんぶ最大」にした生きものは、たいてい食べる量が足りなくなります。</p>

<h2>子どもは親に似るが、少しだけちがう（突然変異）</h2>
<p>子どもは親の設計図を受けつぐので、親によく似ています。ただし、受けつぐときに設計図が少しだけ変わることがあります。これを<b>突然変異</b>といいます。突然変異は、役に立つ方向をねらって起きるわけではありません。たまたま生きのびやすくなることもあれば、生きにくくなることも、ほとんど何も変わらないこともあります。</p>

<h2>環境に合うものが多く子を残す（自然選択）＝進化</h2>
<p>えさが少ない水そうでは、少ないエネルギーで暮らせる個体が、より長く生きて、より多くの子どもを残します。子どもは親に似るので、次の世代では、そのような体の個体の<b>割合</b>がふえます。これを<b>自然選択</b>といい、こうして生きものの集団の性質が世代を重ねて変わっていくことを<b>進化</b>といいます。</p>
<p>大切な点が2つあります。1つめは、<b>1ぴきの個体が自分で変わるのではない</b>こと。変わるのは、世代をこえた集団の中の割合です。2つめは、<b>進化には目的がない</b>こと。「もっと速く」「もっと強く」と目ざして進むのではなく、そのときの環境でたまたま子どもを多く残せたものが、結果としてふえるだけです。環境が変われば、有利な体も変わります。</p>

<h2>ためしてみたいこと</h2>
<ul>
<li><b>体を最大、動きを最速にして、えさを少なくする</b>：使うエネルギーに食べる量が追いつかず、数がへっていきます。</li>
<li><b>天敵を「いる」にして、しばらく早送りする</b>：下の「設計図の平均」で、とげ・こうらや速さ、目の大きさがどう動くかを見てみましょう。</li>
<li><b>天敵を「いない」にもどす</b>：守りにエネルギーを使う個体は、少しずつ不利になります。</li>
<li><b>図かんの2種をくらべる</b>：同じ2種でも、えさの量や水の温度を変えると、生きのこる側が入れかわることがあります。</li>
</ul>

<h2>このシミュレーターが単純にしていること</h2>
<ul>
<li>設計図は11個の数字だけです。本物の生きものの遺伝子は、けたちがいに多く、たがいに複雑にかかわり合っています。</li>
<li>1ぴきの親から子どもが生まれます。本物では、おすとめすの2ひきの親から遺伝子を受けつぐ生きものもたくさんいます。</li>
<li>変化が早く見えるように、突然変異の起こりやすさを本物よりずっと大きくしています。本物の進化は、とても長い時間をかけて起こります。</li>
<li>えさは1種類、天敵は1種類だけで、病気や季節、なわばり、学習などは入っていません。</li>
<li>エネルギーの出入りや寿命の数字は、仕組みが見やすくなるように決めたもので、特定の生きものを再現したものではありません。</li>
</ul>
"""

REFS = [
    "文部科学省「中学校学習指導要領（平成29年告示）解説 理科編」（生物の成長と殖え方、遺伝の規則性と遺伝子、生物の種類の多様性と進化、生物と環境）",
    "文部科学省「高等学校学習指導要領（平成30年告示）解説 理科編 理数編」（生物基礎・生物：生物の進化、生態と環境）",
    "ダーウィン『種の起源』（1859年）（自然選択の考え方）",
]

STAGE = r"""
<style>
#smWrap{position:relative;border-radius:16px;overflow:hidden;border:1px solid var(--line);background:#2f86bf;touch-action:manipulation;margin-top:6px}
#sm{display:block;width:100%;aspect-ratio:16/10;cursor:pointer}
.sm-play{position:absolute;left:10px;top:10px;display:flex;gap:6px;flex-wrap:wrap}
.sm-play button{border:0;border-radius:999px;background:rgba(10,30,56,.72);color:#fff;font:inherit;font-weight:800;font-size:12.5px;padding:7px 12px;cursor:pointer}
.sm-play button.on{background:#fbbf24;color:#111}
.sm-vs{position:absolute;right:10px;top:10px;background:rgba(10,30,56,.72);color:#fff;border-radius:12px;padding:6px 11px;font-size:12px;font-weight:800;line-height:1.5;max-width:58%;text-align:right}
.sm-vs[hidden]{display:none}
.sm-msg{position:absolute;left:50%;bottom:10px;transform:translateX(-50%);background:rgba(10,30,56,.86);color:#fff;font-size:12.5px;font-weight:700;border-radius:12px;padding:6px 14px;max-width:92%;text-align:center;pointer-events:none;opacity:0;transition:opacity .3s}
.sm-msg.show{opacity:1}
.sm-over{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;background:rgba(8,25,48,.66);color:#fff;text-align:center;padding:18px}
.sm-over[hidden]{display:none}
.sm-over b{font-size:22px}
.sm-over p{margin:0;font-size:14.5px;font-weight:700;max-width:440px;line-height:1.7}
.sm-over button{border:0;border-radius:999px;background:#fbbf24;color:#111;font:inherit;font-weight:800;font-size:15px;padding:11px 26px;cursor:pointer}
.sm-tap{font-size:12.5px;color:var(--ink-2);margin:6px 0 0}
.sm-sum{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;margin-top:10px}
.sm-sum div{background:#eff8fc;border-radius:12px;padding:10px 4px;text-align:center;min-width:0}
.sm-sum b{display:block;font-size:20px;color:#0f6a94;font-variant-numeric:tabular-nums}
.sm-sum b small{font-size:11.5px}
.sm-sum span{font-size:11.5px;color:var(--ink-2);font-weight:700}
.sm-note{font-size:13.5px;color:var(--ink);background:#eff8fc;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700}
#resultPanel h2.sm-h{margin:26px 0 10px;padding:0;border:0;font-size:18px;font-weight:800;letter-spacing:0;color:var(--ink)}
.sm-hint{font-size:13px;color:var(--ink-2);margin:0 0 8px}
.sm-design{display:grid;grid-template-columns:minmax(230px,300px) minmax(0,1fr);gap:18px;align-items:start}
.sm-pv{min-width:0}
#smPv{display:block;width:100%;aspect-ratio:3/2;border-radius:14px;border:1px solid var(--line)}
.sm-name{display:flex;gap:6px;margin-top:8px}
.sm-name input{flex:1;min-width:0;border:1.5px solid var(--line);border-radius:10px;padding:9px 12px;font:inherit;font-size:15px;font-weight:800}
.sm-btns{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.sm-btns button,.sm-seg button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink)}
.sm-btns button.main{background:#0f6a94;border-color:#0f6a94;color:#fff;flex:1 1 100%;padding:11px 13px;font-size:14.5px}
.sm-btns button.main.dirty{box-shadow:0 0 0 4px rgba(251,191,36,.55)}
.sm-seg{display:flex;flex-wrap:wrap;gap:6px}
.sm-seg button.on{background:#0f6a94;border-color:#0f6a94;color:#fff}
.sm-meter{margin-top:10px;display:grid;gap:5px}
.sm-meter div{display:grid;grid-template-columns:128px 1fr;gap:8px;align-items:center;font-size:12px;font-weight:700;color:var(--ink-2)}
.sm-meter u{display:block;height:8px;border-radius:99px;background:#e5edf2;overflow:hidden;text-decoration:none}
.sm-meter u i{display:block;height:100%;border-radius:99px;background:#38bdf8;transition:width .2s}
.sm-meter div.cost u i{background:#fb923c}
.sm-cols{display:grid;grid-template-columns:1fr 1fr;gap:2px 20px;min-width:0}
.sm-cols .field{margin-bottom:10px;min-width:0}
.sm-cols .field label{margin-bottom:2px}
.sm-tip{font-size:11.5px;color:var(--ink-2);margin:0;line-height:1.5}
#smK_hue{-webkit-appearance:none;appearance:none;background:linear-gradient(90deg,hsl(0,74%,57%),hsl(60,74%,57%),hsl(120,74%,57%),hsl(180,74%,57%),hsl(240,74%,57%),hsl(300,74%,57%),hsl(360,74%,57%));border-radius:999px;height:12px;margin:8px 0}
#smK_hue::-webkit-slider-thumb{-webkit-appearance:none;appearance:none;width:22px;height:22px;border-radius:50%;background:#fff;border:3px solid #334155;cursor:pointer}
#smK_hue::-moz-range-thumb{width:18px;height:18px;border-radius:50%;background:#fff;border:3px solid #334155;cursor:pointer}
#smV_hue{display:inline-block;width:16px;height:16px;border-radius:50%;vertical-align:-3px;border:1px solid rgba(0,0,0,.15)}
.sm-evo{display:grid;grid-template-columns:auto minmax(0,1fr);gap:16px;align-items:start}
.sm-pts{display:flex;gap:8px;align-items:center}
.sm-pts figure{margin:0;text-align:center;font-size:12px;font-weight:700;color:var(--ink-2)}
.sm-pts canvas{display:block;width:132px;height:92px;border-radius:12px;border:1px solid var(--line);margin-bottom:3px}
.sm-pts span{font-size:20px;color:var(--ink-2)}
.sm-bars{display:grid;gap:5px;min-width:0}
.sm-bars div{display:grid;grid-template-columns:96px minmax(0,1fr) 62px;gap:8px;align-items:center;font-size:12px;font-weight:700;color:var(--ink-2)}
.sm-bars u{position:relative;display:block;height:10px;border-radius:99px;background:#e5edf2;text-decoration:none}
.sm-bars u i{position:absolute;left:0;top:0;height:100%;border-radius:99px;background:#7dd3fc}
.sm-bars u s{position:absolute;top:-3px;width:3px;height:16px;border-radius:2px;background:#0f172a;margin-left:-1.5px}
.sm-bars b{font-variant-numeric:tabular-nums;font-size:12px;color:var(--ink);text-align:right;white-space:nowrap}
.sm-bars b.up{color:#b45309}.sm-bars b.dn{color:#1d4ed8}
#smG{display:block;width:100%;height:160px;margin-top:10px}
.sm-leg{display:flex;flex-wrap:wrap;gap:5px;margin-top:4px}
.sm-leg button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:4px 9px;font:inherit;font-size:11.5px;font-weight:800;cursor:pointer;color:var(--ink-2);opacity:.55}
.sm-leg button.on{opacity:1;color:var(--ink)}
.sm-leg button i{display:inline-block;width:12px;height:3px;border-radius:2px;vertical-align:3px;margin-right:4px}
.sm-book{display:grid;grid-template-columns:repeat(auto-fill,minmax(138px,1fr));gap:10px;margin-top:8px}
.sm-card{border:1.5px solid var(--line);border-radius:12px;padding:6px;background:#fff;text-align:center;min-width:0}
.sm-card.on{border-color:#0f6a94;box-shadow:0 0 0 2px #bae6fd}
.sm-card canvas{display:block;width:100%;aspect-ratio:3/2;border-radius:8px}
.sm-card b{display:block;font-size:13.5px;margin-top:4px;word-break:break-all}
.sm-card span{display:block;font-size:11px;color:var(--ink-2)}
.sm-cbtn{display:flex;gap:4px;margin-top:6px}
.sm-cbtn button{flex:1;border:1px solid var(--line);background:#f8fafc;border-radius:8px;padding:6px 1px;font:inherit;font-size:11.5px;white-space:nowrap;font-weight:800;cursor:pointer}
.sm-cbtn button[data-a=del]{flex:0 0 28px}
#smDuo:disabled{opacity:.45;cursor:not-allowed}
@media (max-width:700px){.sm-design{grid-template-columns:1fr}.sm-evo{grid-template-columns:1fr}.sm-pts{justify-content:center}}
@media (max-width:560px){.sm-sum{grid-template-columns:repeat(3,1fr)}.sm-cols{grid-template-columns:1fr}.sm-play button{padding:6px 10px;font-size:12px}.sm-over b{font-size:19px}.sm-over p{font-size:13px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <div id="smWrap">
      <canvas id="sm" aria-label="生きものが泳いでいる水そうの絵"></canvas>
      <div class="sm-play"><button type="button" id="smPlay">⏸ 止める</button><button type="button" data-sp="1" class="on">×1</button><button type="button" data-sp="4">×4</button><button type="button" data-sp="16">×16</button></div>
      <div class="sm-vs" id="smVs" hidden></div>
      <div class="sm-msg" id="smMsg"></div>
      <div class="sm-over" id="smOver" hidden><b>絶滅しました</b><p id="smWhy"></p><button type="button" id="smAgain">🔄 もう一度</button></div>
    </div>
    <p class="sm-tap">👆 水そうをタップ（クリック）すると、そこにえさをまけます。</p>
    <div class="sm-sum">
      <div><b id="smN">0</b><span>いまの数</span></div>
      <div><b id="smGen">1</b><span>世代</span></div>
      <div><b id="smLife">-</b><span>平均の寿命</span></div>
      <div><b id="smOld">0</b><span>いちばん長生き</span></div>
      <div><b id="smDay">0</b><span>水そうの日数</span></div>
    </div>
    <p class="sm-note" id="smNote">🐠 生きものが泳いでいます。</p>

    <h2 class="sm-h">② 設計図（体のつくりを決める）</h2>
    <div class="sm-design">
      <div class="sm-pv">
        <canvas id="smPv" aria-label="設計図から作った生きものの絵"></canvas>
        <div class="sm-name"><input id="smName" type="text" maxlength="16" aria-label="生きものの名前"></div>
        <div class="sm-btns">
          <button type="button" class="main" id="smGo">🐣 この生きものを水そうに放す</button>
          <button type="button" id="smRand">🎲 おまかせ</button>
          <button type="button" id="smAdd">＋ 3びき足す</button>
          <button type="button" id="smSave">📖 図かんに保存</button>
        </div>
        <div class="sm-meter" id="smMeter"></div>
      </div>
      <div class="sm-cols" id="smGenes"></div>
    </div>

    <h2 class="sm-h">③ 水そうの環境（いつでも変えられます）</h2>
    <div class="sm-cols">
      <div class="field"><label>🌿 えさの量 <span class="hint">（<b id="smV_food"></b>）</span></label><input type="range" id="smE_food" min="0" max="100" step="5" value="50"></div>
      <div class="field"><label>🌡 水の温度 <span class="hint">（<b id="smV_temp"></b>）</span></label><input type="range" id="smE_temp" min="5" max="35" step="1" value="20"><p class="sm-tip">あたたかいほど速く動けるが、エネルギーを多く使う</p></div>
      <div class="field"><label>🦈 天敵の魚</label><div class="sm-seg" id="smPred"><button type="button" data-v="0" class="on">いない</button><button type="button" data-v="1">1ぴき いる</button><button type="button" data-v="2">2ひき いる</button></div></div>
      <div class="field"><label>🌊 水の流れ <span class="hint">（<b id="smV_flow"></b>）</span></label><input type="range" id="smE_flow" min="0" max="100" step="5" value="0"><p class="sm-tip">流れが強いと、丸い体や大きなひれは流されやすい</p></div>
    </div>

    <h2 class="sm-h">④ 世代がすすむと、どう変わる？</h2>
    <p class="sm-hint">黒い線が「はじめ」の設計図、水色のバーが「いま泳いでいる全員の平均」です。早送りして、環境に合う形へ少しずつ動くようすを見てみましょう。</p>
    <div class="sm-evo">
      <div>
        <div class="sm-pts">
          <figure><canvas id="smP0" aria-label="はじめの姿"></canvas>はじめ</figure><span>→</span>
          <figure><canvas id="smP1" aria-label="いまの平均の姿"></canvas>いまの平均</figure>
        </div>
        <div class="sm-btns" style="justify-content:center"><button type="button" id="smSaveAvg">📖 いまの平均の姿を図かんに保存</button></div>
      </div>
      <div class="sm-bars" id="smBars"></div>
    </div>
    <canvas id="smG" aria-label="数と設計図の平均の変化のグラフ"></canvas>
    <div class="sm-leg" id="smLeg"></div>

    <h2 class="sm-h">⑤ 図かんと、くらべっこ</h2>
    <p class="sm-hint">「📖 図かんに保存」で12種まで保存できます（このブラウザの中だけ）。2種を「くらべる」で選ぶと、同じ水そうに入れて、どちらが生きのびるかをくらべられます。</p>
    <p class="sm-hint" id="smBookEmpty">まだ何も保存されていません。</p>
    <div class="sm-book" id="smBook"></div>
    <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-top:10px">
      <button class="btn btn-primary" id="smDuo" type="button" style="width:auto;padding:10px 18px;" disabled>🆚 2種を同じ水そうでくらべる</button>
      <span class="sm-hint" id="smDuoNote" style="margin:0"></span>
    </div>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で生きものをシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
(() => {
  const $ = id => document.getElementById(id);
  const cv = $('sm'), ctx = cv.getContext('2d');
  const TAU = Math.PI * 2;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const angDiff = (t, a) => { let d = t - a; while (d > Math.PI) d -= TAU; while (d < -Math.PI) d += TAU; return d; };
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const gauss = () => (Math.random() + Math.random() + Math.random() - 1.5) * 1.15;

  // ---------- 設計図（遺伝子） ----------
  const SL = [
    ['size', '体の大きさ', ['小さい', 'ふつう', '大きい'], '大きいほどたくわえが多く長生きだが、たくさん食べる'],
    ['shape', '体の形', ['丸い', 'ふつう', '細長い'], '丸い＝たくわえが多い／細長い＝水の抵抗が小さい'],
    ['finN', 'ひれ・足の数', null, '多いほど小回りがきく（少しエネルギーを使う）'],
    ['finLen', 'ひれ・足の長さ', ['短い', 'ふつう', '長い'], '長いほど小回りがきくが、流されやすい'],
    ['tail', 'しっぽの長さ', ['短い', 'ふつう', '長い'], '長いほど速く泳げる'],
    ['eye', '目の大きさ', ['小さい', 'ふつう', '大きい'], '大きいほど遠くのえさ・天敵に気づく'],
    ['mouth', '口の大きさ', ['小さい', 'ふつう', '大きい'], '大きいほど、えさをつかまえやすい'],
    ['armor', 'とげ・こうら', ['なし', '少し', 'がっちり'], '天敵から身を守るが、重くておそくなる'],
    ['speed', '動きの速さ', ['ゆっくり', 'ふつう', '速い'], '速いほど、おなかがへる'],
  ];
  const GK = SL.map(q => q[0]);
  const GCOL = { size: '#ef4444', shape: '#84cc16', finN: '#14b8a6', finLen: '#06b6d4', tail: '#8b5cf6', eye: '#3b82f6', mouth: '#ec4899', armor: '#475569', speed: '#f59e0b' };
  const gv = (g, k) => k === 'finN' ? g.finN / 6 : g[k];
  const clone = g => Object.assign({}, g);
  function randGenes() {
    const R = Math.random, r = (a, b) => a + R() * (b - a);
    return { size: r(.1, .8), shape: r(.05, .95), finN: 1 + Math.floor(R() * 6), finLen: r(.2, .95), tail: r(.15, .95), eye: r(.3, .95), mouth: r(.25, .95), hue: Math.floor(R() * 360), pat: Math.floor(R() * 3), armor: R() < .5 ? r(0, .15) : r(.15, .8), speed: r(.22, .75) };
  }
  function mutate(g) {
    const n = clone(g);
    for (const k of ['size', 'shape', 'finLen', 'tail', 'eye', 'mouth', 'armor', 'speed']) if (Math.random() < .22) n[k] = clamp(g[k] + gauss() * .08, 0, 1);
    if (Math.random() < .07) n.finN = clamp(g.finN + (Math.random() < .5 ? -1 : 1), 0, 6);
    if (Math.random() < .3) n.hue = (g.hue + gauss() * 9 + 360) % 360;
    if (Math.random() < .015) n.pat = Math.floor(Math.random() * 3);
    return n;
  }
  // 設計図 → 暮らしの数字（トレードオフはここで決まる）
  function derive(g) {
    const L0 = 22 + 44 * g.size, fa = (g.finN / 6) * (.3 + .7 * g.finLen);
    const m = Math.pow(L0 / 44, 2.6) * (1.2 - .4 * g.shape);
    return {
      L0, m, fa, Emax: 100 * m,
      vmax: (34 + 86 * g.speed) * (1 + .2 * g.tail) * (1 - .15 * g.armor) * (.92 + .16 * g.shape),
      turn: 1.5 + 2.8 * fa + .8 * (1 - g.size),
      vis: 46 + 150 * g.eye + L0 * .5,
      catchR: 6 + L0 * (.14 + .3 * g.mouth),
      basal: 1.25 * m + .16 * g.armor * m + .32 * g.eye + .3 * g.mouth + .5 * fa + .3 * g.tail,
      moveK: 2.4 * m * (1.25 - .5 * g.shape) * (1 + .3 * fa) * (1 + .15 * g.armor),
      life: 70 + 50 * g.size, mature: 9 + 13 * g.size,
      drag: .35 + .5 * (1 - g.shape) + .25 * fa,
    };
  }
  function colors(g, dh, dead) {
    const h = Math.round(((g.hue + dh) % 360 + 360) % 360), S = v => Math.round(dead ? v * .1 : v);
    return {
      back: `hsl(${h - 8},${S(66)}%,${dead ? 60 : 40}%)`, mid: `hsl(${h},${S(74)}%,${dead ? 72 : 57}%)`, belly: `hsl(${h + 18},${S(88)}%,87%)`,
      fin: `hsla(${h + 26},${S(84)}%,${dead ? 76 : 66}%,.88)`, fin2: `hsla(${h + 20},${S(70)}%,${dead ? 55 : 40}%,.8)`, finB: `hsla(${h + 22},${S(72)}%,${dead ? 66 : 52}%,.9)`, line: `hsla(${h - 6},${S(55)}%,22%,.8)`,
      pat: g.pat === 1 ? `hsla(${h - 24},${S(60)}%,22%,.5)` : `hsla(${h + 45},${S(95)}%,92%,.88)`, spike: `hsl(${h + 30},${S(45)}%,93%)`,
    };
  }
  function autoName(g) {
    const a = g.size < .3 ? 'ちび' : g.size > .7 ? 'でか' : '', b = g.shape < .3 ? 'まる' : g.shape > .7 ? 'なが' : '';
    const f = g.armor > .5 ? 'とげ' : g.speed > .7 ? 'びゅん' : g.eye > .72 ? 'めだま' : (g.finN >= 4 && g.finLen > .55) ? 'ひれ' : g.tail > .72 ? 'しっぽ' : g.mouth > .72 ? 'ぱく' : '';
    const h = g.hue, col = h < 15 || h >= 345 ? 'あか' : h < 45 ? 'だいだい' : h < 70 ? 'きいろ' : h < 160 ? 'みどり' : h < 200 ? 'みずいろ' : h < 255 ? 'あお' : h < 300 ? 'むらさき' : 'もも';
    return a + b + (f || col) + ['っぴ', 'ぎょ', 'まる', 'ぽん', 'すけ', 'りん'][Math.floor(h / 60) % 6];
  }

  // ---------- 世界 ----------
  let WW = 960, WH = 600; const SAND = 44, CAP = 120, FOODCAP = 320, FE = 18, CELL = 70;
  const env = { food: 50, temp: 20, pred: 0, flow: 0 };
  let design = randGenes(), nameEdited = false, dirty = false;
  let cs = [], foods = [], preds = [], ghosts = [], fx = [];
  let T = 0, uid = 0, foodAcc = 0, maxGen = 1, born = 0, extinct = false, extinctWhy = '';
  let deaths = { starve: 0, age: 0, eaten: 0 }, recent = [], lifeSum = 0, lifeN = 0, oldest = 0;
  let hist = [], histStep = 1, histNext = 0, startAvg = null, mode = 'solo', spNames = ['', ''], spGone = [false, false], lastSetup = null;
  let playing = true, speedX = 1, nanSeen = false, stepMs = 0, drawMs = 0;
  let gc = 14, gr = 9, fgrid = [], cgrid = [];
  function mkGrid() { gc = Math.ceil(WW / CELL); gr = Math.ceil(WH / CELL); fgrid = []; cgrid = []; for (let i = 0; i < gc * gr; i++) { fgrid.push([]); cgrid.push([]); } }
  const cellOf = (x, y) => clamp(Math.floor(x / CELL), 0, gc - 1) + clamp(Math.floor(y / CELL), 0, gr - 1) * gc;
  const FV = [0, 0];
  function flowAt(x, y) { const f = env.flow / 100 * 46, hy = (WH - SAND) / 2; FV[0] = -f * (y - hy) / hy; FV[1] = f * (x - WW / 2) / (WW / 2) * .55; }
  const foodRate = () => .25 + .05 * env.food + .001 * env.food * env.food;   // 1日にわく えさの数
  function addFood(x, y) {
    const bot = WH - SAND - 6;
    foods.push({ x: x == null ? 12 + Math.random() * (WW - 24) : clamp(x, 8, WW - 8), y: y == null ? 16 + Math.random() * (bot - 16) * .82 : clamp(y, 12, bot), life: 40 + Math.random() * 15, s: Math.random() * TAU, ok: true });
  }
  function mk(g, x, y, o) {
    o = o || {};
    const d = derive(g), R = rng((Math.random() * 1e9) | 0);
    const c = {
      id: ++uid, g, d, x, y, a: o.a != null ? o.a : (Math.random() < .5 ? 0 : Math.PI) + (Math.random() - .5) * .8, w: 0, v: d.vmax * .3, ph: Math.random() * TAU, bend: 0,
      E: d.Emax * (.5 + Math.random() * .2), age: o.age || 0, life: d.life * (.85 + Math.random() * .3), gen: o.gen || 1, sp: o.sp || 0, kids: 0, dead: null, full: false,
      vk: .94 + R() * .12, dh: (R() - .5) * 14, fq: .9 + R() * .2, dots: [], blinkT: 1 + Math.random() * 4, blink: 0, mo: 0, chew: 0, lx: .3, ly: 0, tgt: null, flee: null,
      thinkT: Math.random() * .2, wa: 0, wt: 0, cool: 2 + Math.random() * 4, flip: 1, flipT: 1, pop: o.pop || 0, grow: 1, col: null,
    };
    for (let i = 0; i < 8; i++) c.dots.push([.26 + R() * .6, (R() - .5) * 1.3, .55 + R() * .7]);
    c.wa = c.a; c.flipT = c.flip = Math.cos(c.a) >= 0 ? 1 : -1; c.col = colors(g, c.dh, false);
    return c;
  }
  const PG = { size: 1, shape: .5, finN: 5, finLen: .5, tail: .55, eye: .22, mouth: 1, hue: 236, pat: 1, armor: 0, speed: .8 }, PL = 112;
  function mkPred(i) {
    return { x: i ? WW * .12 : WW * .88, y: (WH - SAND) * (.3 + .35 * i), a: i ? 0 : Math.PI, w: 0, v: 30, ph: 0, bend: 0, st: 'cruise', t: 3 + i * 2, tgt: null, wa: i ? 0 : Math.PI, wt: 2, mo: 0, chew: 0,
      blink: 0, blinkT: 3, lx: .3, ly: 0, flip: i ? 1 : -1, flipT: i ? 1 : -1, thinkT: 0, col: colors(PG, 0, false), dots: [] };
  }
  function setPreds() { while (preds.length > env.pred) preds.pop(); while (preds.length < env.pred) preds.push(mkPred(preds.length)); }

  function kill(c, why) {
    c.dead = why; deaths[why]++; recent.push([why, c.g, c.kids]); if (recent.length > 40) recent.shift();
    lifeSum += c.age; lifeN++; if (c.age > oldest) oldest = c.age;
    if (why === 'eaten') fx.push({ k: 'puff', x: c.x, y: c.y, t: 0 }); else { c.col = colors(c.g, c.dh, true); ghosts.push({ c, t: 0 }); }
  }
  function wallPush(o, x, y, mg) {
    const bot = WH - SAND - 4;
    if (x < mg) o[0] += (mg - x) / mg * 1.8; else if (x > WW - mg) o[0] -= (x - (WW - mg)) / mg * 1.8;
    if (y < mg) o[1] += (mg - y) / mg * 1.8; else if (y > bot - mg * .7) o[1] -= (y - (bot - mg * .7)) / (mg * .7) * 1.8;
  }
  const TV = [0, 0];
  function wander(c, dt, mg) {
    c.wt -= dt;
    if (c.wt <= 0) { c.wt = 1.5 + Math.random() * 3.5; c.wa = (Math.random() < .5 ? 0 : Math.PI) + (Math.random() - .5) * 1.2; }
    const bot = WH - SAND - 4;
    if ((c.x < mg && Math.cos(c.wa) < 0) || (c.x > WW - mg && Math.cos(c.wa) > 0)) c.wa = Math.PI - c.wa;
    if ((c.y < mg && Math.sin(c.wa) < 0) || (c.y > bot - mg * .7 && Math.sin(c.wa) > 0)) c.wa = -c.wa;
    TV[0] = Math.cos(c.wa); TV[1] = Math.sin(c.wa) * .6;
  }
  function swim(c, dt, da, tr, sp, drag) {
    const wT = clamp(da * 5, -tr, tr); c.w += (wT - c.w) * Math.min(1, 7 * dt); c.a += c.w * dt;
    if (c.a > Math.PI) c.a -= TAU; else if (c.a < -Math.PI) c.a += TAU;
    sp *= 1 - .45 * Math.min(1, Math.abs(da) / 2);
    c.v += (sp - c.v) * Math.min(1, (sp > c.v ? 3 : 1.5) * dt);
    flowAt(c.x, c.y);
    c.x += (Math.cos(c.a) * c.v + FV[0] * drag) * dt; c.y += (Math.sin(c.a) * c.v + FV[1] * drag) * dt;
    c.bend += (clamp(c.w * .1, -.3, .3) - c.bend) * Math.min(1, 6 * dt);
    const ca = Math.cos(c.a); if (ca > .15) c.flipT = 1; else if (ca < -.15) c.flipT = -1;
    c.flip += clamp(c.flipT - c.flip, -7 * dt, 7 * dt);
    c.blinkT -= dt; if (c.blinkT <= 0) { c.blinkT = 2 + Math.random() * 4.5; c.blink = 1; }
    if (c.blink > 0) c.blink = Math.max(0, c.blink - dt * 6);
  }
  function stepPred(p, dt, tv) {
    p.t -= dt; p.thinkT -= dt;
    let sp = 30 * tv, tx = 0, ty = 0, chase = false;
    if (p.st === 'cruise' && p.t <= 0 && p.thinkT <= 0) {
      p.thinkT = .25; let best = null, bd = 240 * 240;
      for (let i = 0; i < cs.length; i++) { const c = cs[i]; if (c.dead || (c === p.avoid && p.avoidT > T)) continue; const dx = c.x - p.x, dy = c.y - p.y, q = dx * dx + dy * dy; if (q < bd) { bd = q; best = c; } }
      if (best) { p.tgt = best; p.st = 'chase'; p.t = 3.2; }
    }
    if (p.st === 'chase') {
      const c = p.tgt;
      if (!c || c.dead || p.t <= 0) { p.st = 'cruise'; p.t = 1; p.tgt = null; }
      else {
        tx = c.x - p.x; ty = c.y - p.y; const q = Math.hypot(tx, ty) || 1; tx /= q; ty /= q; chase = true; sp = 96 * tv;
        p.mo += ((q < 90 ? 1 : 0) - p.mo) * Math.min(1, 8 * dt);
        if (q < PL * .4 + c.d.L0 * .2) {
          if (Math.random() < (1 - .97 * Math.pow(c.g.armor, .7)) * (1 - .35 * c.g.size)) { kill(c, 'eaten'); p.st = 'digest'; p.t = 1.2 + 36 / (cs.length + 4); p.chew = .9; }
          else { fx.push({ k: 'clink', x: c.x, y: c.y, t: 0 }); p.avoid = c; p.avoidT = T + 9; p.st = 'ouch'; p.t = 2.2; p.wa = p.a + Math.PI + (Math.random() - .5); p.wt = 2.2; }
          p.tgt = null;
        }
      }
    }
    if (!chase) {
      if (p.st !== 'cruise' && p.t <= 0) { p.st = 'cruise'; p.t = .6; }
      wander(p, dt, 90); tx = TV[0]; ty = TV[1]; TV[0] = tx; TV[1] = ty; wallPush(TV, p.x, p.y, 90); tx = TV[0]; ty = TV[1];
      if (p.st === 'ouch') sp = 62 * tv;
      p.mo += (0 - p.mo) * Math.min(1, 5 * dt);
    }
    if (p.chew > 0) { p.chew -= dt; p.mo = Math.abs(Math.sin(p.chew * 16)) * .8; }
    swim(p, dt, angDiff(Math.atan2(ty, tx), p.a), 2.3 * tv, sp, .5);
    p.x = clamp(p.x, 40, WW - 40); p.y = clamp(p.y, 34, WH - SAND - 30);
    p.ph += (2.4 + 7 * p.v / 100) * dt;
    p.lx += ((chase ? .9 : .3) - p.lx) * Math.min(1, 5 * dt);
  }
  function stepC(c, dt, tm, tv) {
    const d = c.d, g = c.g;
    c.age += dt; c.grow = .5 + .5 * Math.min(1, c.age / d.mature); c.cool -= dt; if (c.pop > 0) c.pop -= dt;
    const vmax = d.vmax * tv * (.75 + .25 * c.grow), bot = WH - SAND - 5;
    c.thinkT -= dt;
    if (c.thinkT <= 0) {
      c.thinkT = .14 + Math.random() * .08; c.flee = null;
      for (let i = 0; i < preds.length; i++) { const p = preds[i], dx = p.x - c.x, dy = p.y - c.y, r = (p.tgt === c ? 20 + d.vis * .75 : 62) * (1 - .5 * g.armor); if (dx * dx + dy * dy < r * r) { c.flee = p; break; } }   // 自分をねらう天敵に気づいたらにげる（目が大きいほど早く気づく。こうらがあると、あまりにげない）
      const hungry = c.E < d.Emax * (c.full ? .74 : .92); c.full = !hungry;
      if (!c.flee && hungry) {
        let best = null, bd = d.vis * d.vis; const r = d.vis;
        const x0 = clamp(Math.floor((c.x - r) / CELL), 0, gc - 1), x1 = clamp(Math.floor((c.x + r) / CELL), 0, gc - 1), y0 = clamp(Math.floor((c.y - r) / CELL), 0, gr - 1), y1 = clamp(Math.floor((c.y + r) / CELL), 0, gr - 1);
        for (let gy = y0; gy <= y1; gy++) for (let gx = x0; gx <= x1; gx++) { const cell = fgrid[gx + gy * gc]; for (let k = 0; k < cell.length; k++) { const f = cell[k]; if (!f.ok) continue; const dx = f.x - c.x, dy = f.y - c.y, q = dx * dx + dy * dy; if (q < bd) { bd = q; best = f; } } }
        c.tgt = best;
      } else c.tgt = null;
    }
    let tx, ty, sp, near = 0, lx = .3, ly = 0;
    if (c.flee) {
      tx = c.x - c.flee.x; ty = c.y - c.flee.y; const q = Math.hypot(tx, ty) || 1; TV[0] = tx / q; TV[1] = ty / q; wallPush(TV, c.x, c.y, 50); tx = TV[0]; ty = TV[1]; sp = vmax;
      const ca = Math.cos(c.a), sa = Math.sin(c.a), ex = -(c.x - c.flee.x) / q, ey = -(c.y - c.flee.y) / q; lx = ex * ca + ey * sa; ly = -ex * sa + ey * ca;
    } else if (c.tgt && c.tgt.ok) {
      tx = c.tgt.x - c.x; ty = c.tgt.y - c.y; const q = Math.hypot(tx, ty) || 1;
      if (q < d.catchR * (.6 + .4 * c.grow) + 2) { c.tgt.ok = false; c.tgt = null; c.E = Math.min(d.Emax, c.E + FE); c.chew = .55; c.thinkT = 0; }
      tx /= q; ty /= q; sp = vmax * (q < 26 ? .7 : 1); if (q < d.catchR * 2.4 + 18) near = 1;
      const ca = Math.cos(c.a), sa = Math.sin(c.a); lx = tx * ca + ty * sa; ly = -tx * sa + ty * ca;
    } else {
      c.tgt = null; wander(c, dt, 50); wallPush(TV, c.x, c.y, 50); tx = TV[0]; ty = TV[1]; sp = vmax * (c.full ? .2 : .42);
    }
    swim(c, dt, angDiff(Math.atan2(ty, tx), c.a), d.turn * (c.flee ? 1.3 : 1) * tv, sp, d.drag);
    // なかまと重ならないように、少しだけよける
    const rr = d.L0 * .36 * c.grow, cx0 = clamp(Math.floor(c.x / CELL), 0, gc - 1), cy0 = clamp(Math.floor(c.y / CELL), 0, gr - 1);
    for (let gy = Math.max(0, cy0 - 1); gy <= Math.min(gr - 1, cy0 + 1); gy++) for (let gx = Math.max(0, cx0 - 1); gx <= Math.min(gc - 1, cx0 + 1); gx++) {
      const cell = cgrid[gx + gy * gc];
      for (let k = 0; k < cell.length; k++) { const o = cell[k]; if (o === c || o.dead) continue; const dx = c.x - o.x, dy = c.y - o.y, q = dx * dx + dy * dy, m = rr + o.d.L0 * .36 * o.grow; if (q < m * m && q > .01) { const s = Math.sqrt(q), p = (m - s) / s * Math.min(1, 7 * dt); c.x += dx * p; c.y += dy * p; } }
    }
    c.x = clamp(c.x, 8, WW - 8); c.y = clamp(c.y, 10, bot);
    c.ph += (3 + 10 * c.v / 100) * (1.5 - .6 * g.size) * c.fq * dt;
    if (c.chew > 0) { c.chew -= dt; c.mo = Math.abs(Math.sin(c.chew * 20)) * .75; } else c.mo += (near - c.mo) * Math.min(1, 9 * dt);
    c.lx += (lx - c.lx) * Math.min(1, 6 * dt); c.ly += (ly - c.ly) * Math.min(1, 6 * dt);
    // エネルギーの出入り
    const gm = c.grow * c.grow, fl = Math.hypot(FV[0], FV[1]), vv = c.v / 100;
    c.E -= ((d.basal * tm + .02 * fl * d.drag * d.m) * gm + d.moveK * gm * vv * vv) * dt;
    if (c.E !== c.E || c.x !== c.x || c.y !== c.y) { nanSeen = true; kill(c, 'starve'); return; }
    if (c.E <= 0) { kill(c, 'starve'); return; }
    if (c.age > c.life) { kill(c, 'age'); return; }
    if (c.age > d.mature && c.cool <= 0 && c.E > d.Emax * .78 && cs.length < CAP) {
      const k = mk(mutate(g), c.x - Math.cos(c.a) * d.L0 * .4, c.y - Math.sin(c.a) * d.L0 * .4, { a: c.a + (Math.random() - .5) * 1.2, gen: c.gen + 1, sp: c.sp, pop: .6 });
      k.E = Math.min(k.d.Emax * .9, d.Emax * .36); k.cool = 0; c.E -= d.Emax * .42; c.cool = 5; c.kids++; born++; if (k.gen > maxGen) maxGen = k.gen;
      cs.push(k); fx.push({ k: 'born', x: k.x, y: k.y, t: 0 });
    }
  }
  function tickFx(dt) {
    for (let i = ghosts.length - 1; i >= 0; i--) { const q = ghosts[i]; q.t += dt; q.c.y -= 9 * dt; if (q.t > 2.4) ghosts.splice(i, 1); }
    for (let i = fx.length - 1; i >= 0; i--) { fx[i].t += dt; if (fx[i].t > .8) fx.splice(i, 1); }
  }
  function step(dt) {
    T += dt;
    const tm = Math.pow(2, (env.temp - 20) / 10), tv = .45 + .0275 * env.temp, area = WW * WH / 576000;
    foodAcc += foodRate() * area * dt;
    while (foodAcc >= 1) { foodAcc -= 1; if (foods.length < FOODCAP) addFood(); }
    for (let i = 0; i < fgrid.length; i++) { fgrid[i].length = 0; cgrid[i].length = 0; }
    const bot = WH - SAND - 5;
    for (let i = foods.length - 1; i >= 0; i--) {
      const f = foods[i]; f.life -= dt;
      if (!f.ok || f.life <= 0) { f.ok = false; foods[i] = foods[foods.length - 1]; foods.pop(); continue; }
      flowAt(f.x, f.y);
      f.x += (FV[0] * .8 + Math.sin(T * .9 + f.s) * 2.5) * dt; f.y += (FV[1] * .8 + 3.5 + Math.cos(T * .7 + f.s * 2) * 2) * dt;
      if (f.x < 6) f.x = 6; else if (f.x > WW - 6) f.x = WW - 6; if (f.y < 10) f.y = 10; else if (f.y > bot) f.y = bot;
      fgrid[cellOf(f.x, f.y)].push(f);
    }
    for (let i = 0; i < cs.length; i++) cgrid[cellOf(cs[i].x, cs[i].y)].push(cs[i]);
    for (let i = 0; i < preds.length; i++) stepPred(preds[i], dt, tv);
    for (let i = cs.length - 1; i >= 0; i--) { const c = cs[i]; if (!c.dead) stepC(c, dt, tm, tv); if (c.dead) { cs[i] = cs[cs.length - 1]; cs.pop(); } }
    tickFx(dt);
    if (T >= histNext) { histNext += histStep; record(); }
    if (mode === 'duo') for (let s = 0; s < 2; s++) if (!spGone[s] && !cs.some(c => c.sp === s)) { spGone[s] = true; if (cs.length) flash(`「${spNames[s]}」がいなくなりました。「${spNames[1 - s]}」が生きのこっています`, 5000); }
    if (!cs.length && !extinct) { extinct = true; extinctWhy = whyExtinct(); $('smWhy').textContent = extinctWhy; $('smOver').hidden = false; uiT = 0; }
  }
  function avgGenes(list) {
    const o = {}; GK.forEach(k => o[k] = 0); let hx = 0, hy = 0; const pc = [0, 0, 0], n = list.length || 1;
    for (const c of list) { const g = c.g || c; GK.forEach(k => o[k] += gv(g, k)); hx += Math.cos(g.hue / 180 * Math.PI); hy += Math.sin(g.hue / 180 * Math.PI); pc[g.pat]++; }
    GK.forEach(k => o[k] /= n); o.hue = (Math.atan2(hy, hx) * 180 / Math.PI + 360) % 360; o.pat = pc.indexOf(Math.max(...pc)); return o;
  }
  const avgToGenes = a => { const g = {}; GK.forEach(k => g[k] = a[k]); g.finN = clamp(Math.round(a.finN * 6), 0, 6); g.hue = Math.round(a.hue) % 360; g.pat = a.pat; return g; };
  function record() {
    const a = avgGenes(cs); let n0 = 0; for (const c of cs) if (c.sp === 0) n0++;
    hist.push({ t: T, n: cs.length, a: n0, g: GK.map(k => a[k]) });
    if (hist.length > 420) { hist = hist.filter((q, i) => i % 2 === 0); histStep *= 2; }
  }
  function whyExtinct() {
    const r = recent.slice(-12); if (!r.length) return '生きものがいなくなりました。';
    const cnt = { starve: 0, age: 0, eaten: 0 }; r.forEach(q => cnt[q[0]]++);
    const a = avgGenes(r.map(q => q[1]));
    if (cnt.eaten >= r.length * .45) return a.armor < .35 && a.speed < .55 ? '天敵から身を守るとげ・こうらがなく、にげる速さも足りませんでした。' : '天敵に食べられて、子どもを残すのが追いつきませんでした。';
    if (cnt.age > cnt.starve) return 'エネルギーが十分にたまらず、子どもを残す前に寿命がきてしまいました。';
    if (a.size > .66) return '体が大きすぎて、えさが足りませんでした。';
    if (a.speed > .7) return '動きが速すぎて、おなかがへるのに食べる量が追いつきませんでした。';
    if (env.temp >= 29) return '水があたたかすぎて、エネルギーをたくさん使ってしまいました。';
    if (env.flow >= 60) return '水の流れが強くて、流されながら泳ぐのにエネルギーを使ってしまいました。';
    if (a.armor > .66) return 'とげ・こうらが重くて、エネルギーをたくさん使ってしまいました。';
    if (a.eye < .22) return '目が小さくて、えさをなかなか見つけられませんでした。';
    if (a.mouth < .15) return '口が小さくて、えさをうまくつかまえられませんでした。';
    if (env.food <= 20) return 'えさが少なすぎて、食べるぶんが足りませんでした。';
    return 'えさを食べる量より、使うエネルギーのほうが多くなってしまいました。';
  }
  function spawnAt(g, sp, i, n) {
    const c = mk(clone(g), WW * (.14 + .72 * ((i + .5) / n)) + (Math.random() - .5) * 40, (WH - SAND) * (.2 + Math.random() * .55), { sp });
    c.age = Math.random() * c.d.mature * 1.1; return c;
  }
  function reset(o) {
    o = o || {}; lastSetup = o;
    cs = []; foods = []; ghosts = []; fx = []; T = 0; foodAcc = 0; maxGen = 1; born = 0; extinct = false; nanSeen = false;
    deaths = { starve: 0, age: 0, eaten: 0 }; recent = []; lifeSum = 0; lifeN = 0; oldest = 0; hist = []; histStep = 1; histNext = 1; spGone = [false, false];
    if (o.duo) { mode = 'duo'; spNames = [o.duo[0].name, o.duo[1].name]; for (let s = 0; s < 2; s++) for (let i = 0; i < 6; i++) cs.push(spawnAt(o.duo[s].g, s, i * 2 + s, 12)); }
    else { mode = 'solo'; const g = o.g || design, n = o.n || 8; spNames = [o.name || curName(), '']; for (let i = 0; i < n; i++) cs.push(spawnAt(g, 0, i, n)); }
    const nf = foodRate() * (WW * WH / 576000) * 7; for (let i = 0; i < nf; i++) addFood();
    preds = []; setPreds(); startAvg = avgGenes(cs); record(); $('smOver').hidden = true; playing = true; updPlay(); uiT = 0; gT = 0;
    dirty = false; $('smGo').classList.remove('dirty');
  }

  // ---------- 生きものを描く（設計図から1ぴきずつ組み立てる） ----------
  const TS = [0, .035, .09, .17, .27, .38, .5, .62, .74, .85, .93, 1], NP = TS.length;
  const PX = new Float32Array(NP), PY = new Float32Array(NP), NX = new Float32Array(NP), NY = new Float32Array(NP), WD = new Float32Array(NP);
  const BXs = new Float32Array(NP * 2), BYs = new Float32Array(NP * 2);
  let aX = 0, aY = 0, aNX = 0, aNY = 0, aW = 0, DC = null;
  function at(t) {
    let i = 1; while (i < NP - 1 && TS[i] < t) i++;
    const j = i - 1, f = clamp((t - TS[j]) / (TS[i] - TS[j]), 0, 1);
    aX = PX[j] + (PX[i] - PX[j]) * f; aY = PY[j] + (PY[i] - PY[j]) * f; aNX = NX[j] + (NX[i] - NX[j]) * f; aNY = NY[j] + (NY[i] - NY[j]) * f; aW = WD[j] + (WD[i] - WD[j]) * f;
  }
  // ひれの形は「いまの道すじ（パス）」に足していき、同じ色のものをまとめて1回でぬる（軽くするため）
  const RB = new Float32Array(160); let rn = 0;
  function ray(x1, y1, x2, y2) { if (rn < 156) { RB[rn++] = x1; RB[rn++] = y1; RB[rn++] = x2; RB[rn++] = y2; } }
  function paddleP(bx, by, ang, len, wid) {
    const dx = Math.cos(ang), dy = Math.sin(ang), qx = -dy, qy = dx, tx = bx + dx * len, ty = by + dy * len;
    DC.moveTo(bx, by);
    DC.bezierCurveTo(bx + dx * len * .25 + qx * wid * .7, by + dy * len * .25 + qy * wid * .7, tx + qx * wid, ty + qy * wid, tx, ty);
    DC.bezierCurveTo(tx - qx * wid, ty - qy * wid, bx + dx * len * .25 - qx * wid * .7, by + dy * len * .25 - qy * wid * .7, bx, by);
    ray(bx + dx * len * .2, by + dy * len * .2, bx + dx * len * .8, by + dy * len * .8);
  }
  // 背びれ・しりびれ（sd=1 は背中側、-1 はおなか側）
  function ridgeP(t0, t1, h, sd, sway) {
    at(t0); const ax = aX + aNX * aW * .8 * sd, ay = aY + aNY * aW * .8 * sd;
    at(t0 + (t1 - t0) * .12); const c1x = aX + aNX * (aW + h * 1.15) * sd, c1y = aY + aNY * (aW + h * 1.15) * sd;
    at(t0 + (t1 - t0) * .62); const tbx = aNY, tby = -aNX, px = aX + aNX * (aW + h) * sd + tbx * (h * .5 + sway), py = aY + aNY * (aW + h) * sd + tby * (h * .5 + sway);
    at(t1); const bx = aX + aNX * aW * .8 * sd, by = aY + aNY * aW * .8 * sd, c2x = aX + aNX * (aW + h * .28) * sd, c2y = aY + aNY * (aW + h * .28) * sd;
    DC.moveTo(ax, ay); DC.quadraticCurveTo(c1x, c1y, px, py); DC.quadraticCurveTo(c2x, c2y, bx, by); DC.closePath();
    for (let j = 1; j <= 3; j++) { at(t0 + (t1 - t0) * j * .25); const sx = aX + aNX * aW * sd, sy = aY + aNY * aW * sd; ray(sx, sy, sx + (px - sx) * .62, sy + (py - sy) * .62); }
  }
  function spikesP(n, sh, bw, sd) {
    for (let j = 0; j < n; j++) {
      at(lerp(.2, .9, (j + .5) / n)); const tbx = aNY, tby = -aNX, bx = aX + aNX * aW * .9 * sd, by = aY + aNY * aW * .9 * sd, hh = sh * (.78 + .22 * Math.sin(j * 2.4 + 1)) + aW * .1;
      DC.moveTo(bx - tbx * bw, by - tby * bw); DC.lineTo(bx + aNX * hh * sd + tbx * hh * .35, by + aNY * hh * sd + tby * hh * .35); DC.lineTo(bx + tbx * bw, by + tby * bw);
    }
  }
  // q = 2: ぜんぶ描く ／ 1: 細かい線をはぶく ／ 0: いちばん軽い
  function drawCreature(c, g, o) {
    const pred = o.pred, q = o.q == null ? 2 : o.q, L0 = (pred ? PL : 22 + 44 * g.size) * o.k, col = o.col, fat = o.fat == null ? .6 : o.fat;
    const Ld = L0 * (.8 + .55 * g.shape), Hh = L0 * lerp(.36, .115, g.shape) * (.9 + .12 * fat);
    const pp = lerp(.85, .55, g.shape), qq = lerp(.62, .5, g.shape), ped = .2 + .3 * g.shape;
    const amp = o.amp, am = (.04 + .1 * g.shape) * (.35 + .65 * amp), kw = 3 + 4.6 * g.shape, ph = o.ph;
    const fl = o.flip < 0 ? Math.min(o.flip, -.22) : Math.max(o.flip, .22), sg = fl < 0 ? -1 : 1, bend = o.bend * sg;
    for (let i = 0; i < NP; i++) {
      const t = TS[i], t3 = t * t * t;
      PX[i] = Ld * (.5 - t); PY[i] = Ld * (am * (.05 + Math.pow(t, 1.7)) * Math.sin(ph - kw * t) + bend * t * t);
      WD[i] = Hh * (Math.pow(Math.sin(Math.PI * Math.pow(t, pp)), qq) * (1 - ped * t3) + ped * t3);
    }
    for (let i = 0; i < NP; i++) { const a = i ? i - 1 : 0, b = i < NP - 1 ? i + 1 : NP - 1, dx = PX[b] - PX[a], dy = PY[b] - PY[a], d = Math.hypot(dx, dy) || 1; NX[i] = -dy / d; NY[i] = dx / d; }
    DC = c; const lw = Math.max(L0 * .02, .75 * o.px);
    c.save(); c.translate(o.x, o.y); c.rotate(o.a); c.scale(1, fl);
    if (o.alpha != null) c.globalAlpha = o.alpha;
    c.lineJoin = 'round'; c.lineCap = 'round';
    const fh = L0 * (.07 + .3 * g.finLen), fn = g.finN, flap = .32 + .68 * amp; rn = 0;
    let vx = 0, vy = 0, vth = 0, wx = 0, wy = 0, wth = 0;
    if (fn >= 3) { at(.46); vth = Math.atan2(-aNX, aNY); vx = aX - aNX * aW * .82; vy = aY - aNY * aW * .82; }
    if (fn >= 6) { at(.27); wth = Math.atan2(-aNX, aNY); wx = aX - aNX * aW * .8; wy = aY - aNY * aW * .8; }
    // 奥がわの足
    if (fn >= 3 && q > 0) {
      c.beginPath(); paddleP(vx + fh * .12, vy, vth - (1.0 + .45 * flap * Math.sin(ph * .9 + 3.1)), fh * 1.05, fh * .3);
      if (fn >= 6) paddleP(wx + fh * .12, wy, wth - (1.15 + .45 * flap * Math.sin(ph * .9 + 4.6)), fh * .9, fh * .27);
      c.fillStyle = col.finB; c.fill(); rn = 0;
    }
    // しっぽ・背びれ・しりびれ・手前の足（同じ色をまとめて）
    const e = NP - 1, ex = PX[e], ey = PY[e], tl = L0 * (.14 + .6 * g.tail), th0 = Math.atan2(-NX[e], NY[e]);
    const sw = Math.sin(ph - kw - .8) * (.18 + .5 * amp) * (.6 + .5 * g.tail) + bend * 1.4, th = th0 + sw * .6, th2 = th0 + sw * 1.25, phi = .64 - .14 * g.tail, pw = WD[e];
    c.beginPath(); c.moveTo(ex + NX[e] * pw, ey + NY[e] * pw);
    c.quadraticCurveTo(ex + tl * .62 * Math.cos(th + phi * 1.4), ey + tl * .62 * Math.sin(th + phi * 1.4), ex + tl * Math.cos(th2 + phi), ey + tl * Math.sin(th2 + phi));
    c.quadraticCurveTo(ex + tl * .92 * Math.cos(th2 + phi * .38), ey + tl * .92 * Math.sin(th2 + phi * .38), ex + tl * .62 * Math.cos(th2), ey + tl * .62 * Math.sin(th2));
    c.quadraticCurveTo(ex + tl * .92 * Math.cos(th2 - phi * .38), ey + tl * .92 * Math.sin(th2 - phi * .38), ex + tl * Math.cos(th2 - phi), ey + tl * Math.sin(th2 - phi));
    c.quadraticCurveTo(ex + tl * .62 * Math.cos(th - phi * 1.4), ey + tl * .62 * Math.sin(th - phi * 1.4), ex - NX[e] * pw, ey - NY[e] * pw); c.closePath();
    if (q > 1) for (let j = -2; j <= 2; j++) { const r = j ? .8 : .52, an = th2 + phi * j * .36; ray(ex, ey, ex + tl * r * Math.cos(an), ey + tl * r * Math.sin(an)); }
    const fsw = Math.sin(ph - kw * .6 - .5) * fh * .2 * (.4 + .6 * amp);
    if (fn >= 1) ridgeP(.24, .6, fh, 1, fsw);
    if (fn >= 4) ridgeP(.66, .88, fh * .62, 1, fsw * .8);
    if (fn >= 5) ridgeP(.6, .84, fh * .62, -1, -fsw * .8);
    if (fn >= 3) paddleP(vx, vy, vth - (1.0 + .45 * flap * Math.sin(ph * .9)), fh * 1.1, fh * .32);
    if (fn >= 6) paddleP(wx, wy, wth - (1.15 + .45 * flap * Math.sin(ph * .9 + 1.5)), fh * .95, fh * .29);
    c.fillStyle = col.fin; c.fill();
    if (q > 0) { c.strokeStyle = col.fin2; c.lineWidth = lw * .8; c.stroke(); }
    if (q > 1 && rn) { c.strokeStyle = 'rgba(255,255,255,.4)'; c.lineWidth = lw * .6; c.beginPath(); for (let j = 0; j < rn; j += 4) { c.moveTo(RB[j], RB[j + 1]); c.lineTo(RB[j + 2], RB[j + 3]); } c.stroke(); }
    // とげ
    if (g.armor > .1) {
      const n = Math.round(3 + 7 * g.armor), sh = L0 * (.03 + .17 * g.armor);
      c.beginPath(); spikesP(n, sh, Ld * .032, 1); if (g.armor > .6) spikesP(Math.round(n * .6), sh * .7, Ld * .03, -1);
      c.fillStyle = col.spike; c.fill(); if (q > 0) { c.strokeStyle = col.line; c.lineWidth = lw * .7; c.stroke(); }
    }
    // 体
    const bf = 1 + .16 * fat; let n = 0; BXs[n] = PX[0]; BYs[n++] = PY[0];
    for (let i = 1; i < NP; i++) { BXs[n] = PX[i] + NX[i] * WD[i]; BYs[n++] = PY[i] + NY[i] * WD[i]; }
    for (let i = NP - 1; i >= 1; i--) { BXs[n] = PX[i] - NX[i] * WD[i] * bf; BYs[n++] = PY[i] - NY[i] * WD[i] * bf; }
    c.beginPath(); c.moveTo((BXs[n - 1] + BXs[0]) / 2, (BYs[n - 1] + BYs[0]) / 2);
    for (let i = 0; i < n; i++) { const j = (i + 1) % n; c.quadraticCurveTo(BXs[i], BYs[i], (BXs[i] + BXs[j]) / 2, (BYs[i] + BYs[j]) / 2); }
    c.closePath();
    const gr2 = c.createLinearGradient(0, -Hh, 0, Hh * bf); gr2.addColorStop(0, col.back); gr2.addColorStop(.48, col.mid); gr2.addColorStop(1, col.belly);
    c.fillStyle = gr2; c.fill(); c.strokeStyle = col.line; c.lineWidth = lw * (1 + 1.5 * g.armor); c.stroke();
    // 模様
    if (g.pat === 1) {
      c.strokeStyle = col.pat; c.lineWidth = Ld * .05; c.beginPath();
      for (let j = 0; j < 5; j++) { at(.3 + j * .125); const w = aW * .84; c.moveTo(aX + aNX * w, aY + aNY * w); c.lineTo(aX - aNX * w * .5, aY - aNY * w * .5); } c.stroke();
    } else if (g.pat === 2 && o.dots) {
      c.fillStyle = col.pat; c.beginPath();
      for (let j = 0; j < o.dots.length; j++) { const dd = o.dots[j]; at(dd[0]); const r = Math.min(aW * .3, L0 * .055) * dd[2], x = aX + aNX * aW * dd[1] * .62, y = aY + aNY * aW * dd[1] * .62; c.moveTo(x + r, y); c.arc(x, y, r, 0, TAU); } c.fill();
    }
    if (q > 1) {
      // こうら（うろこの線）とえらの線
      c.strokeStyle = `rgba(15,25,45,${(g.armor > .42 ? .1 + .32 * g.armor : .2).toFixed(2)})`; c.lineWidth = lw; c.beginPath();
      if (g.armor > .42) for (let j = 0; j < 5; j++) for (let u = -1; u <= 1; u++) { at(.25 + j * .135 + (u ? .06 : 0)); const r = aW * .3, x = aX + aNX * aW * u * .52, y = aY + aNY * aW * u * .52; c.moveTo(x + Math.cos(Math.PI - 1.15) * r, y + Math.sin(Math.PI - 1.15) * r); c.arc(x, y, r, Math.PI - 1.15, Math.PI + 1.15); }
      else { at(lerp(.3, .2, g.shape)); const r = aW * .72, x = aX + aW * .5, y = aY; c.moveTo(x + Math.cos(Math.PI - .85) * r, y + Math.sin(Math.PI - .85) * r); c.arc(x, y, r, Math.PI - .85, Math.PI + .95); }
      c.stroke();
      // 背中のつや
      c.strokeStyle = 'rgba(255,255,255,.3)'; c.lineWidth = Hh * .15; c.beginPath();
      for (let i = 2; i <= 6; i++) { const x = PX[i] + NX[i] * WD[i] * .6, y = PY[i] + NY[i] * WD[i] * .6; i === 2 ? c.moveTo(x, y) : c.lineTo(x, y); } c.stroke();
    }
    // むなびれ（体の手前）
    if (fn >= 2) { at(.31); const thb = Math.atan2(-aNX, aNY), pl = fh * .85 + L0 * .05; rn = 0; c.beginPath(); paddleP(aX - aNX * aW * .3, aY - aNY * aW * .3, thb - (.3 + .55 * flap * (.5 + .5 * Math.sin(ph + 1.3))), pl, pl * .36); c.fillStyle = col.fin; c.fill(); if (q > 0) { c.strokeStyle = col.fin2; c.lineWidth = lw * .8; c.stroke(); } }
    // 目
    at(lerp(.2, .115, g.shape));
    let er = L0 * (.042 + .1 * g.eye) * (o.juv || 1); er = Math.min(er, aW * 1.7, L0 * .2);
    const off = aW * .28 + Math.max(0, er - aW * .6) * .75, exx = aX + aNX * off, eyy = aY + aNY * off, bl = o.dead ? 0 : Math.max(o.blink, o.happy ? 1 : 0);
    if (q > 1 && !pred && !o.dead && aW > er * .8) { c.fillStyle = 'rgba(255,120,150,.4)'; c.beginPath(); c.ellipse(exx - er * .55, eyy + er * 1.2, er * .5, er * .3, 0, 0, TAU); c.fill(); }
    if (o.dead) {
      c.fillStyle = '#fff'; c.beginPath(); c.arc(exx, eyy, er, 0, TAU); c.fill(); c.strokeStyle = '#334155'; c.lineWidth = Math.max(er * .2, lw); c.beginPath(); const d = er * .5;
      c.moveTo(exx - d, eyy - d); c.lineTo(exx + d, eyy + d); c.moveTo(exx + d, eyy - d); c.lineTo(exx - d, eyy + d); c.stroke();
    } else if (bl > .75) {
      c.fillStyle = col.mid; c.beginPath(); c.arc(exx, eyy, er, 0, TAU); c.fill(); if (q > 0) { c.strokeStyle = col.line; c.lineWidth = lw * .7; c.stroke(); }
      c.strokeStyle = '#1f2937'; c.lineWidth = Math.max(er * .24, lw); c.beginPath(); c.arc(exx, eyy + er * .25, er * .62, Math.PI * 1.12, Math.PI * 1.88); c.stroke();
    } else {
      const sy = 1 - bl * .85, pr = er * (pred ? .46 : .62), lk = er - pr - er * .06, lx = exx + clamp(o.lx, -1, 1) * lk, ly = eyy + clamp(o.ly * sg, -1, 1) * lk * sy;
      c.fillStyle = '#fff'; c.beginPath(); c.ellipse(exx, eyy, er, er * sy, 0, 0, TAU); c.fill(); if (q > 0) { c.strokeStyle = col.line; c.lineWidth = lw * .9; c.stroke(); }
      c.fillStyle = '#1b1830'; c.beginPath(); c.ellipse(lx, ly, pr, pr * sy, 0, 0, TAU); c.fill();
      if (q > 0) { c.fillStyle = '#fff'; c.beginPath(); c.arc(lx + pr * .32, ly - pr * .38 * sy, pr * .36 * sy, 0, TAU); if (q > 1) { c.moveTo(lx - pr * .35 + pr * .16, ly + pr * .32 * sy); c.arc(lx - pr * .35, ly + pr * .32 * sy, pr * .16, 0, TAU); } c.fill(); }
    }
    if (pred) { c.strokeStyle = '#111827'; c.lineWidth = er * .5; c.beginPath(); c.moveTo(exx - er * 1.3, eyy - er * 1.5); c.lineTo(exx + er * 1.25, eyy - er * .55); c.stroke(); }
    // 口
    const ms = L0 * (.035 + .1 * g.mouth), mo = o.dead ? 0 : o.mo, mx = PX[0] - ms * .55 - Ld * .012, my = PY[0] + WD[2] * .52;
    if (pred) {
      const jx = PX[0] - Ld * .015, jy = PY[0] + WD[1] * .55, jl = Ld * .2, op = ms * .9 * mo;
      c.fillStyle = '#7f1d1d'; c.beginPath(); c.moveTo(jx, jy); c.lineTo(jx - jl, jy + ms * .25); c.lineTo(jx - jl * .1, jy + op + ms * .2); c.closePath(); c.fill();
      c.fillStyle = '#fff'; c.beginPath(); for (let j = 0; j < 5; j++) { const x = jx - jl * (.08 + j * .17), y = jy + ms * .25 * (.08 + j * .17); c.moveTo(x, y); c.lineTo(x - jl * .06, y + ms * .42); c.lineTo(x - jl * .12, y + ms * .03); } c.fill();
      c.strokeStyle = col.line; c.lineWidth = lw; c.beginPath(); c.moveTo(jx, jy); c.lineTo(jx - jl, jy + ms * .25); c.stroke();
    } else if (o.dead) { c.strokeStyle = 'rgba(40,30,30,.7)'; c.lineWidth = Math.max(ms * .16, lw); c.beginPath(); c.moveTo(mx - ms * .4, my); c.lineTo(mx + ms * .35, my); c.stroke(); }
    else if (mo > .15) {
      const rx = ms * (.26 + .22 * mo), ry = ms * (.2 + .42 * mo), ox = mx + ms * .12, oy = my - ms * .12;
      if (q > 0) { c.fillStyle = col.mid; c.beginPath(); c.ellipse(ox, oy, rx + ms * .16, ry + ms * .16, 0, 0, TAU); c.fill(); c.strokeStyle = col.line; c.lineWidth = lw * .9; c.stroke(); }
      c.fillStyle = '#5b1424'; c.beginPath(); c.ellipse(ox + ms * .05, oy, rx, ry, 0, 0, TAU); c.fill();
      if (q > 1) { c.fillStyle = '#fb7185'; c.beginPath(); c.ellipse(ox - rx * .1, oy + ry * .45, rx * .6, ry * .4, 0, 0, TAU); c.fill(); }
    } else if (q > 0) { c.strokeStyle = 'rgba(50,20,25,.85)'; c.lineWidth = Math.max(ms * .17, lw); c.beginPath(); c.arc(mx, my - ms * .3, ms * .62, .1 * Math.PI, .64 * Math.PI); c.stroke(); }
    c.restore();
  }
  const O = { px: 1 };
  function drawOne(c) {
    O.x = c.x; O.y = c.y; O.a = c.a; O.k = c.grow * c.vk * (c.pop > 0 ? 1 - c.pop / .6 * .55 : 1); O.ph = c.ph; O.bend = c.bend; O.amp = clamp(c.v / (c.d.vmax * .8), .12, 1);
    O.mo = c.mo; O.blink = c.blink; O.lx = c.lx; O.ly = c.ly; O.flip = c.flip; O.col = c.col; O.dots = c.dots; O.pred = false; O.dead = false; O.fat = clamp(c.E / c.d.Emax, 0, 1);
    O.juv = 1 + .45 * (1 - (c.grow - .5) * 2); O.alpha = null; O.happy = c.chew > 0; O.q = Q; drawCreature(ctx, c.g, O);
  }

  // ---------- 水そうを描く ----------
  let dpr = 1, S = 1, bg = null, ov = null, plants = [], bubbles = [], motes = [], amb = 0, Q = 2, qN = 0;
  const sandY = x => WH - SAND + Math.sin(x * .013) * 6 + Math.sin(x * .031 + 1) * 3;
  function size() {
    const w = cv.clientWidth || 600; dpr = Math.min(2, window.devicePixelRatio || 1);
    const mob = w < 520, nW = mob ? 540 : 960, nH = mob ? 608 : 600, W = Math.round(w * dpr), Hh = Math.round(w * nH / nW * dpr);
    if (cv.width === W && cv.height === Hh && nW === WW && nH === WH && bg) return;
    cv.style.aspectRatio = nW + '/' + nH; cv.width = W; cv.height = Hh;
    if (nW !== WW || nH !== WH) { const fx2 = nW / WW, fy = nH / WH; for (const c of cs) { c.x *= fx2; c.y *= fy; } for (const f of foods) { f.x *= fx2; f.y *= fy; } for (const p of preds) { p.x *= fx2; p.y *= fy; } }
    WW = nW; WH = nH; S = W / WW; mkGrid(); buildScene();
  }
  function buildScene() {
    const W = cv.width, Hh = cv.height, R = rng(20261129);
    bg = document.createElement('canvas'); bg.width = W; bg.height = Hh; const b = bg.getContext('2d'); b.setTransform(S, 0, 0, S, 0, 0);
    const g1 = b.createLinearGradient(0, 0, 0, WH); g1.addColorStop(0, '#a8ecf4'); g1.addColorStop(.3, '#5fc6e6'); g1.addColorStop(.75, '#2f8fcc'); g1.addColorStop(1, '#1f6aa8'); b.fillStyle = g1; b.fillRect(0, 0, WW, WH);
    // 遠くの水草（うすい影）
    b.lineCap = 'round';
    for (let i = 0; i < 14; i++) { const x = R() * WW, h = 60 + R() * 150, y0 = WH - SAND + 4; b.strokeStyle = `rgba(20,90,110,${.1 + R() * .1})`; b.lineWidth = 5 + R() * 7; b.beginPath(); b.moveTo(x, y0); b.quadraticCurveTo(x + (R() - .5) * 50, y0 - h * .6, x + (R() - .5) * 70, y0 - h); b.stroke(); }
    // 岩
    const rocks = WW > 700 ? [[.22, 66, 40], [.3, 40, 26], [.77, 80, 50], [.66, 36, 22]] : [[.2, 54, 34], [.8, 62, 40], [.68, 30, 20]];
    for (const [fx2, rw, rh] of rocks) {
      const x = WW * fx2, y = sandY(x) + 6; const gr2 = b.createLinearGradient(0, y - rh, 0, y); gr2.addColorStop(0, '#8fa3b8'); gr2.addColorStop(1, '#4a5d73');
      b.fillStyle = gr2; b.beginPath(); b.moveTo(x - rw, y); b.bezierCurveTo(x - rw * 1.05, y - rh * .9, x - rw * .3, y - rh * 1.25, x + rw * .2, y - rh); b.bezierCurveTo(x + rw * .8, y - rh * .85, x + rw * 1.05, y - rh * .3, x + rw, y); b.closePath(); b.fill();
      b.strokeStyle = 'rgba(255,255,255,.28)'; b.lineWidth = 3; b.beginPath(); b.moveTo(x - rw * .6, y - rh * .75); b.quadraticCurveTo(x - rw * .2, y - rh * 1.05, x + rw * .15, y - rh * .9); b.stroke();
    }
    // 砂
    const g2 = b.createLinearGradient(0, WH - SAND - 8, 0, WH); g2.addColorStop(0, '#f6e7bd'); g2.addColorStop(1, '#d6b97c'); b.fillStyle = g2;
    b.beginPath(); b.moveTo(0, WH); for (let x = 0; x <= WW; x += 12) b.lineTo(x, sandY(x)); b.lineTo(WW, WH); b.closePath(); b.fill();
    for (let i = 0; i < 360; i++) { const x = R() * WW, y = sandY(x) + 3 + R() * (SAND - 4); b.fillStyle = R() < .5 ? 'rgba(150,115,60,.35)' : 'rgba(255,255,255,.5)'; b.beginPath(); b.arc(x, y, .8 + R() * 1.4, 0, TAU); b.fill(); }
    for (let i = 0; i < 9; i++) { const x = R() * WW, y = sandY(x) + 8 + R() * 20; b.fillStyle = ['#9aa7b5', '#c9b79a', '#b08f6d'][i % 3]; b.beginPath(); b.ellipse(x, y, 5 + R() * 6, 3 + R() * 3, 0, 0, TAU); b.fill(); b.fillStyle = 'rgba(255,255,255,.35)'; b.beginPath(); b.ellipse(x - 1.5, y - 1.2, 2.2, 1, 0, 0, TAU); b.fill(); }
    // ふちの暗さとガラスのつや
    ov = document.createElement('canvas'); ov.width = W; ov.height = Hh; const o = ov.getContext('2d');
    const g3 = o.createRadialGradient(W / 2, Hh * .45, Math.min(W, Hh) * .35, W / 2, Hh * .5, Math.max(W, Hh) * .75); g3.addColorStop(0, 'rgba(5,25,60,0)'); g3.addColorStop(1, 'rgba(5,25,60,.36)'); o.fillStyle = g3; o.fillRect(0, 0, W, Hh);
    // 水草・あわ・ただようつぶ
    plants = [];
    const xs = WW > 700 ? [.035, .1, .26, .47, .6, .83, .93, .975] : [.05, .16, .45, .74, .9, .97];
    xs.forEach((f, i) => { const front = i === 0 || i === xs.length - 1, n = 4 + Math.floor(R() * 4), bl = []; for (let j = 0; j < n; j++) bl.push({ dx: (j - n / 2) * (7 + R() * 5), h: (front ? 150 : 80) + R() * (front ? 130 : 110), w: 5 + R() * 6, lean: (R() - .5) * .5, ph: R() * TAU, hue: 120 + R() * 45, l: 26 + R() * 18 }); plants.push({ x: WW * f, front, bl }); });
    bubbles = []; for (let i = 0; i < 16; i++) bubbles.push({ src: [.24, .5, .78][i % 3] * WW + (R() - .5) * 30, y: R() * WH, r: 1.6 + R() * 3.2, v: 26 + R() * 26, ph: R() * TAU });
    motes = []; for (let i = 0; i < 26; i++) motes.push({ x: R() * WW, y: R() * (WH - SAND), r: .8 + R() * 1.2, ph: R() * TAU });
  }
  function drawPlant(c, p, tt) {
    const fu = env.flow / 100;
    for (const b of p.bl) {
      const bx = p.x + b.dx, by = sandY(bx) + 5, sway = Math.sin(tt * (.7 + fu) + b.ph) * b.h * (.05 + .05 * fu) + fu * b.h * .16 * (by > WH / 2 ? -1 : 1), tx = bx + b.lean * b.h + sway, ty = by - b.h, mx = bx + b.lean * b.h * .35 + sway * .35, my = by - b.h * .55;
      c.fillStyle = `hsl(${b.hue},58%,${b.l}%)`; c.beginPath(); c.moveTo(bx - b.w, by); c.quadraticCurveTo(mx - b.w * .9, my, tx, ty); c.quadraticCurveTo(mx + b.w * .9, my, bx + b.w, by); c.closePath(); c.fill();
      c.strokeStyle = `hsla(${b.hue - 10},70%,${b.l + 26}%,.5)`; c.lineWidth = 1.2; c.beginPath(); c.moveTo(bx, by); c.quadraticCurveTo(mx, my, tx, ty); c.stroke();
    }
  }
  function draw() {
    size(); const t0 = performance.now(), c = ctx, tt = amb, W = cv.width, Hh = cv.height;
    c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.drawImage(bg, 0, 0);
    const tc = (env.temp - 20) / 15; c.fillStyle = tc < 0 ? `rgba(40,80,210,${(-tc * .2).toFixed(3)})` : `rgba(255,150,40,${(tc * .16).toFixed(3)})`; c.fillRect(0, 0, W, Hh);
    c.setTransform(S, 0, 0, S, 0, 0); O.px = 1 / S * dpr;
    // 光のすじ
    for (let i = 0; i < 5; i++) {
      const x = WW * (.08 + i * .21) + Math.sin(tt * .23 + i * 1.7) * 26, w = 34 + 22 * Math.sin(i * 2.1 + 1) + 10 * Math.sin(tt * .4 + i), al = .1 + .06 * Math.sin(tt * .5 + i * 2.3), dx = WH * .32;
      const gr2 = c.createLinearGradient(0, 0, 0, WH * .86); gr2.addColorStop(0, `rgba(255,255,235,${al.toFixed(3)})`); gr2.addColorStop(1, 'rgba(255,255,235,0)'); c.fillStyle = gr2;
      c.beginPath(); c.moveTo(x - w * .5, 0); c.lineTo(x + w * .5, 0); c.lineTo(x + w * 1.3 - dx, WH * .86); c.lineTo(x - w * 1.3 - dx, WH * .86); c.closePath(); c.fill();
    }
    for (const p of plants) if (!p.front) drawPlant(c, p, tt);
    // ただようつぶ・あわ
    c.fillStyle = 'rgba(255,255,255,.3)'; c.beginPath();
    for (const m of motes) { const x = m.x + Math.sin(tt * .3 + m.ph) * 14, y = m.y + Math.cos(tt * .24 + m.ph) * 10; c.moveTo(x + m.r, y); c.arc(x, y, m.r, 0, TAU); } c.fill();
    c.strokeStyle = 'rgba(255,255,255,.62)'; c.lineWidth = 1; c.beginPath();
    for (const b of bubbles) { const y = WH - SAND - ((tt * b.v + b.y) % (WH - SAND)), x = b.src + Math.sin(tt * 1.6 + b.ph + y * .03) * 5 + (WH - SAND - y) * env.flow / 100 * .25; c.moveTo(x + b.r, y); c.arc(x, y, b.r, 0, TAU); } c.stroke();
    // えさ
    c.fillStyle = 'rgba(200,255,150,.22)'; c.beginPath(); for (const f of foods) { c.moveTo(f.x + 6.5, f.y); c.arc(f.x, f.y, 6.5, 0, TAU); } c.fill();
    c.fillStyle = '#6cc72b'; c.beginPath(); for (const f of foods) { const r = f.life < 4 ? 3.1 * f.life / 4 : 3.1; c.moveTo(f.x + r, f.y); c.arc(f.x, f.y, r, 0, TAU); } c.fill();
    c.fillStyle = '#e9ffc4'; c.beginPath(); for (const f of foods) { c.moveTo(f.x - .9 + 1.2, f.y - .9); c.arc(f.x - .9, f.y - .9, 1.2, 0, TAU); } c.fill();
    // 生きもの
    for (const q of ghosts) { const g0 = q.c; O.x = g0.x; O.y = g0.y; O.a = g0.a; O.k = g0.grow * g0.vk; O.ph = g0.ph; O.bend = 0; O.amp = .12; O.mo = 0; O.blink = 0; O.lx = 0; O.ly = 0; O.flip = lerp(g0.flip, -g0.flip, Math.min(1, q.t / 1.1)); O.col = g0.col; O.dots = g0.dots; O.pred = false; O.dead = true; O.fat = .2; O.juv = 1; O.alpha = clamp(1 - (q.t - .8) / 1.6, 0, 1) * .9; O.happy = false; O.q = Q; drawCreature(c, g0.g, O); }
    let old = null; for (let i = 0; i < cs.length; i++) { const k = cs[i]; drawOne(k); if (!old || k.age > old.age) old = k; }
    if (mode === 'duo') for (let i = 0; i < cs.length; i++) { const k = cs[i], r = k.d.L0 * k.grow * .42 + 5; c.fillStyle = k.sp ? '#ffffff' : '#fde047'; c.strokeStyle = '#0f172a'; c.lineWidth = 1.2; c.beginPath(); if (k.sp) c.rect(k.x - 3.4, k.y - r - 3.4, 6.8, 6.8); else { c.moveTo(k.x, k.y - r - 4.6); c.lineTo(k.x + 4.4, k.y - r + 3); c.lineTo(k.x - 4.4, k.y - r + 3); c.closePath(); } c.fill(); c.stroke(); }
    else if (old && old.age > 40 && cs.length > 1) { c.font = '15px serif'; c.textAlign = 'center'; c.textBaseline = 'bottom'; c.fillText('👑', old.x, old.y - old.d.L0 * old.grow * .42 - 3); }
    for (const p of preds) { O.x = p.x; O.y = p.y; O.a = p.a; O.k = 1; O.ph = p.ph; O.bend = p.bend; O.amp = clamp(p.v / 80, .15, 1); O.mo = p.mo; O.blink = p.blink; O.lx = p.lx; O.ly = 0; O.flip = p.flip; O.col = p.col; O.dots = null; O.pred = true; O.dead = false; O.fat = .5; O.juv = 1; O.alpha = null; O.happy = false; O.q = 2; drawCreature(c, PG, O); }
    // 効果
    for (const f of fx) {
      const u = f.t / .8;
      if (f.k === 'born') { c.strokeStyle = `rgba(255,255,255,${(1 - u).toFixed(2)})`; c.lineWidth = 2; c.beginPath(); c.arc(f.x, f.y, 6 + u * 26, 0, TAU); c.stroke(); c.fillStyle = `rgba(255,240,150,${(1 - u).toFixed(2)})`; for (let j = 0; j < 5; j++) { const a = j * 1.257 + u * 2, r = 10 + u * 24; c.beginPath(); c.arc(f.x + Math.cos(a) * r, f.y + Math.sin(a) * r, 2.2 * (1 - u), 0, TAU); c.fill(); } }
      else if (f.k === 'puff') { c.strokeStyle = `rgba(255,255,255,${(.9 - u * .9).toFixed(2)})`; c.lineWidth = 1.4; for (let j = 0; j < 7; j++) { const a = j * .9, r = 6 + u * 30; c.beginPath(); c.arc(f.x + Math.cos(a) * r, f.y + Math.sin(a) * r - u * 22, 2 + (j % 3) * 1.6, 0, TAU); c.stroke(); } }
      else if (f.k === 'clink') { c.strokeStyle = `rgba(255,230,90,${(1 - u).toFixed(2)})`; c.lineWidth = 2.6; c.beginPath(); for (let j = 0; j < 8; j++) { const a = j * .785, r1 = 8 + u * 12, r2 = 16 + u * 28; c.moveTo(f.x + Math.cos(a) * r1, f.y + Math.sin(a) * r1); c.lineTo(f.x + Math.cos(a) * r2, f.y + Math.sin(a) * r2); } c.stroke(); }
      else { c.strokeStyle = `rgba(255,255,255,${(.8 - u * .8).toFixed(2)})`; c.lineWidth = 2; c.beginPath(); c.arc(f.x, f.y, 4 + u * 34, 0, TAU); c.stroke(); }
    }
    for (const p of plants) if (p.front) drawPlant(c, p, tt);
    // 水面
    c.fillStyle = 'rgba(255,255,255,.42)'; c.beginPath(); c.moveTo(0, 0); for (let x = 0; x <= WW; x += 16) c.lineTo(x, 5 + Math.sin(x * .03 + tt * 1.3) * 2.2 + Math.sin(x * .011 - tt * .8) * 1.6); c.lineTo(WW, 0); c.closePath(); c.fill();
    c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(ov, 0, 0);
    drawMs = drawMs * .9 + (performance.now() - t0) * .1;
    // 重いときは細かい線をはぶき、軽くなったらもどす
    if (++qN >= 20) { qN = 0; if (drawMs > 13 && Q > 0) { Q--; drawMs *= .6; } else if (drawMs < 5.5 && Q < 2) { Q++; drawMs *= 1.5; } }
  }

  // ---------- 小さな絵（設計図の見本・図かん） ----------
  function portrait(can, g, tt, o) {
    o = o || {}; const w = can.clientWidth, h = can.clientHeight; if (!w || !h) return;
    const r = Math.min(2, window.devicePixelRatio || 1); if (can.width !== Math.round(w * r) || can.height !== Math.round(h * r)) { can.width = Math.round(w * r); can.height = Math.round(h * r); }
    const key = JSON.stringify(g); if (can._k !== key) { can._k = key; const R = rng(77); can._dots = []; for (let i = 0; i < 8; i++) can._dots.push([.26 + R() * .6, (R() - .5) * 1.3, .55 + R() * .7]); can._col = colors(g, 0, false); }
    const c = can.getContext('2d'), W = can.width, Hh = can.height; c.setTransform(1, 0, 0, 1, 0, 0);
    const gr2 = c.createLinearGradient(0, 0, 0, Hh); gr2.addColorStop(0, '#b3eef5'); gr2.addColorStop(1, '#3f95cf'); c.fillStyle = gr2; c.fillRect(0, 0, W, Hh);
    c.fillStyle = 'rgba(255,255,240,.13)'; c.beginPath(); c.moveTo(W * .2, 0); c.lineTo(W * .42, 0); c.lineTo(W * .2, Hh); c.lineTo(-W * .1, Hh); c.closePath(); c.fill(); c.beginPath(); c.moveTo(W * .62, 0); c.lineTo(W * .74, 0); c.lineTo(W * .56, Hh); c.lineTo(W * .4, Hh); c.closePath(); c.fill();
    const L0 = 22 + 44 * g.size, Ld = L0 * (.8 + .55 * g.shape), tl = L0 * (.14 + .6 * g.tail), fh = L0 * (.07 + .3 * g.finLen), Hb = L0 * lerp(.36, .115, g.shape), sp = g.armor > .1 ? L0 * (.03 + .17 * g.armor) : 0;
    const tw = Ld + tl * .95 + 6, th = 2 * (Hb + Math.max(g.finN ? fh * 1.2 : 0, sp)) + 8;
    const sc = Math.min(W * .86 / tw, Hh * .82 / th) * (o.rel ? .62 + .38 * g.size : 1);
    c.setTransform(sc, 0, 0, sc, W / 2 + tl * .42 * sc, Hh / 2 + Math.sin(tt * 1.1) * Hh * .015);
    O.x = 0; O.y = 0; O.a = Math.sin(tt * .8) * .05; O.k = 1; O.ph = tt * (4.2 + 3 * g.speed) * (1.5 - .6 * g.size); O.bend = Math.sin(tt * .8) * .03; O.amp = .35 + .4 * g.speed; O.mo = o.mo || 0; O.blink = o.blink || 0; O.lx = o.lx == null ? .35 : o.lx; O.ly = o.ly || 0; O.flip = 1; O.col = can._col; O.dots = can._dots; O.pred = false; O.dead = false; O.fat = .6; O.juv = 1; O.alpha = null; O.happy = false; O.q = 2; O.px = 1 / sc * r;
    drawCreature(c, g, O);
  }

  // ---------- 数字・グラフ ----------
  let uiT = 0, gT = 0;
  const shown = { size: true, speed: true, eye: true, armor: true };
  const lv3 = (v, a) => a[v < .34 ? 0 : v < .67 ? 1 : 2];
  function curName() { return $('smName').value.trim() || autoName(design); }
  function noteText() {
    const n = cs.length, r = recent.slice(-14), st = r.filter(q => q[0] === 'starve').length, et = r.filter(q => q[0] === 'eaten').length;
    if (extinct) return '💀 ' + extinctWhy;
    if (mode === 'duo') { let a = 0; for (const c of cs) if (!c.sp) a++; const b = n - a; if (!a || !b) return `🏁 「${spNames[a ? 0 : 1]}」が生きのこりました（${Math.round(T)}日目）。環境を変えて、もう一度くらべてみましょう。`; return `🆚 「${spNames[0]}」${a}ひき と 「${spNames[1]}」${b}ひき が、同じえさを取り合っています。`; }
    if (n >= CAP - 2) return '🐟 水そうがいっぱいです。えさの取り合いになって、これ以上はふえません。';
    if (r.length >= 6 && et > r.length * .5) return '🦈 天敵に食べられる個体がふえています。とげ・こうら、速さ、大きな目があると、生きのびやすくなります。';
    if (r.length >= 6 && st > r.length * .6) return '🍽 えさが足りず、おなかをすかせた個体がへっています。';
    if (n <= 3) return `⚠ のこり${n}ひきです。えさをまいて助けることもできます。`;
    if (maxGen >= 5) return `🧬 第${maxGen}世代まで進みました。下の「設計図の平均」が、はじめとくらべて動いているか見てみましょう。`;
    return `🐠 「${spNames[0]}」が泳いでいます。緑のえさを食べてエネルギーがたまると、子どもを産みます。`;
  }
  function ui() {
    let mx = oldest; for (const c of cs) if (c.age > mx) mx = c.age;
    $('smN').innerHTML = cs.length + '<small>ひき</small>'; $('smGen').innerHTML = '<small>第</small>' + maxGen + '<small>世代</small>';
    $('smLife').innerHTML = lifeN ? Math.round(lifeSum / lifeN) + '<small>日</small>' : '-'; $('smOld').innerHTML = Math.round(mx) + '<small>日</small>'; $('smDay').innerHTML = Math.round(T) + '<small>日目</small>';
    $('smNote').textContent = noteText();
    const vs = $('smVs');
    if (mode === 'duo') { let a = 0; for (const c of cs) if (!c.sp) a++; vs.hidden = false; vs.innerHTML = `<span style="color:#fde047">▲</span> ${esc(spNames[0])} ${a}ひき<br><span style="color:#fff">■</span> ${esc(spNames[1])} ${cs.length - a}ひき`; } else vs.hidden = true;
    if (startAvg && cs.length) {
      const a = avgGenes(cs);
      SL.forEach(([k]) => { const row = $('smB_' + k), v0 = startAvg[k], v1 = a[k], d = Math.round(v1 * 100) - Math.round(v0 * 100); row.querySelector('i').style.width = (v1 * 100).toFixed(1) + '%'; row.querySelector('s').style.left = (v0 * 100).toFixed(1) + '%'; const b = row.querySelector('b'); b.textContent = Math.round(v0 * 100) + '→' + Math.round(v1 * 100); b.className = d >= 3 ? 'up' : d <= -3 ? 'dn' : ''; });
      avgNow = avgToGenes(a);
    }
  }
  let avgNow = null;
  function drawGraph() {
    const gc2 = $('smG'), w = gc2.clientWidth, h = gc2.clientHeight; if (!w) return;
    const r = Math.min(2, window.devicePixelRatio || 1); if (gc2.width !== Math.round(w * r)) { gc2.width = Math.round(w * r); gc2.height = Math.round(h * r); }
    const c = gc2.getContext('2d'), W = gc2.width, Hh = gc2.height, pl = 30 * r, pr = 46 * r, pt = 8 * r, pb = 18 * r;
    c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, W, Hh);
    const maxT = Math.max(60, T), X = t => pl + t / maxT * (W - pl - pr), Y = v => Hh - pb - v * (Hh - pt - pb);
    c.strokeStyle = '#e2e8f0'; c.lineWidth = r; c.fillStyle = '#64748b'; c.font = `${10 * r}px system-ui,sans-serif`; c.textBaseline = 'middle';
    [0, .5, 1].forEach(f => { const y = Y(f); c.beginPath(); c.moveTo(pl, y); c.lineTo(W - pr, y); c.stroke(); c.textAlign = 'right'; c.fillText(Math.round(f * 100), pl - 4 * r, y); c.textAlign = 'left'; c.fillText(Math.round(f * CAP) + 'ひき', W - pr + 4 * r, y); });
    c.textAlign = 'center'; c.textBaseline = 'top'; c.fillText('0日', X(0), Hh - 13 * r); c.fillText(Math.round(maxT) + '日', X(maxT), Hh - 13 * r);
    if (hist.length < 2) return;
    if (mode === 'duo') {
      [['a', '#eab308'], ['b', '#64748b']].forEach(([k, col]) => { c.strokeStyle = col; c.lineWidth = 2.6 * r; c.beginPath(); hist.forEach((q, i) => { const v = (k === 'a' ? q.a : q.n - q.a) / CAP; i ? c.lineTo(X(q.t), Y(v)) : c.moveTo(X(q.t), Y(v)); }); c.stroke(); });
    } else {
      c.fillStyle = 'rgba(100,116,139,.16)'; c.beginPath(); c.moveTo(X(hist[0].t), Y(0)); hist.forEach(q => c.lineTo(X(q.t), Y(q.n / CAP))); c.lineTo(X(hist[hist.length - 1].t), Y(0)); c.closePath(); c.fill();
      c.strokeStyle = 'rgba(100,116,139,.6)'; c.lineWidth = 1.2 * r; c.beginPath(); hist.forEach((q, i) => i ? c.lineTo(X(q.t), Y(q.n / CAP)) : c.moveTo(X(q.t), Y(q.n / CAP))); c.stroke();
    }
    GK.forEach((k, gi) => { if (!shown[k]) return; c.strokeStyle = GCOL[k]; c.lineWidth = 2 * r; c.beginPath(); let st = false; hist.forEach(q => { if (!q.n) return; st ? c.lineTo(X(q.t), Y(q.g[gi])) : c.moveTo(X(q.t), Y(q.g[gi])); st = true; }); c.stroke(); });
  }

  // ---------- 操作 ----------
  function esc(s) { return String(s).replace(/[&<>"']/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch])); }
  function flash(s, ms) { const el = $('smMsg'); el.textContent = s; el.classList.add('show'); clearTimeout(flash.t); flash.t = setTimeout(() => el.classList.remove('show'), ms || 2600); }
  function updPlay() { $('smPlay').textContent = playing ? '⏸ 止める' : '▶ 動かす'; document.querySelectorAll('#smWrap [data-sp]').forEach(b => b.classList.toggle('on', +b.dataset.sp === speedX)); }
  $('smGenes').innerHTML = SL.map(([k, lab, , tip]) => `<div class="field"><label>${lab} <span class="hint">（<b id="smV_${k}"></b>）</span></label><input type="range" id="smK_${k}" min="0" max="${k === 'finN' ? 6 : 100}" step="1" aria-label="${lab}"><p class="sm-tip">${tip}</p></div>`).join('')
    + `<div class="field"><label>体の色 <span id="smV_hue"></span></label><input type="range" id="smK_hue" min="0" max="359" step="1" aria-label="体の色"></div>`
    + `<div class="field"><label>模様</label><div class="sm-seg" id="smPat"><button type="button" data-v="0">なし</button><button type="button" data-v="1">しま</button><button type="button" data-v="2">水玉</button></div></div>`;
  $('smMeter').innerHTML = [['spd', '泳ぐ速さ'], ['vis', '見えるきょり'], ['def', '守りの強さ'], ['cost', 'おなかのへりやすさ']].map(([k, l]) => `<div class="${k}"><span>${l}</span><u><i id="smM_${k}"></i></u></div>`).join('');
  $('smBars').innerHTML = SL.map(([k, lab]) => `<div id="smB_${k}"><span>${lab}</span><u><i></i><s></s></u><b></b></div>`).join('');
  $('smLeg').innerHTML = `<button type="button" class="on" disabled style="opacity:1"><i style="background:#94a3b8;height:8px;vertical-align:0"></i>数（右の目もり）</button>` + SL.map(([k, lab]) => `<button type="button" data-k="${k}" class="${shown[k] ? 'on' : ''}"><i style="background:${GCOL[k]}"></i>${lab}</button>`).join('');
  $('smLeg').addEventListener('click', e => { const b = e.target.closest('button[data-k]'); if (!b) return; shown[b.dataset.k] = !shown[b.dataset.k]; b.classList.toggle('on', !!shown[b.dataset.k]); drawGraph(); });
  function syncDesign() {
    SL.forEach(([k, , w]) => { const v = design[k]; $('smK_' + k).value = k === 'finN' ? v : Math.round(v * 100); $('smV_' + k).textContent = k === 'finN' ? (v ? v + 'つ' : 'なし') : lv3(v, w); });
    $('smK_hue').value = Math.round(design.hue); $('smV_hue').style.background = `hsl(${Math.round(design.hue)},74%,57%)`;
    document.querySelectorAll('#smPat button').forEach(b => b.classList.toggle('on', +b.dataset.v === design.pat));
    const d = derive(design), M = (k, v) => $('smM_' + k).style.width = clamp(v * 100, 4, 100).toFixed(0) + '%';
    M('spd', d.vmax / 150); M('vis', d.vis / 230); M('def', 1 - (1 - .97 * Math.pow(design.armor, .7)) * (1 - .35 * design.size)); M('cost', (d.basal + d.moveK * Math.pow(d.vmax * .6 / 100, 2)) / 9);
    if (!nameEdited) $('smName').value = autoName(design);
  }
  function touch() { dirty = true; $('smGo').classList.add('dirty'); syncDesign(); }
  SL.forEach(([k]) => $('smK_' + k).addEventListener('input', e => { design[k] = k === 'finN' ? +e.target.value : +e.target.value / 100; touch(); }));
  $('smK_hue').addEventListener('input', e => { design.hue = +e.target.value; touch(); });
  $('smPat').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; design.pat = +b.dataset.v; touch(); });
  $('smName').addEventListener('input', () => { nameEdited = $('smName').value.trim() !== ''; });
  $('smGo').addEventListener('click', () => { reset(); flash(`「${curName()}」を8ひき、水そうに放しました`); $('smWrap').scrollIntoView({ behavior: 'smooth', block: 'center' }); });
  $('smRand').addEventListener('click', () => { design = randGenes(); nameEdited = false; syncDesign(); reset(); flash(`おまかせで「${curName()}」が生まれました`); });
  $('smAdd').addEventListener('click', () => { if (cs.length + 3 > CAP) { flash('水そうがいっぱいです'); return; } for (let i = 0; i < 3; i++) { const c = spawnAt(design, 0, i, 3); cs.push(c); fx.push({ k: 'born', x: c.x, y: c.y, t: 0 }); } if (extinct) { extinct = false; $('smOver').hidden = true; } flash(`「${curName()}」を3びき足しました`); });
  $('smAgain').addEventListener('click', () => { reset(lastSetup || {}); flash('もう一度、はじめから育てます'); });
  const envB = [
    ['food', v => v < 20 ? 'とても少ない' : v < 40 ? '少なめ' : v <= 60 ? 'ふつう' : v <= 80 ? '多め' : 'たっぷり'],
    ['temp', v => v + '℃・' + (v < 13 ? 'つめたい' : v <= 25 ? 'ふつう' : 'あたたかい')],
    ['flow', v => v === 0 ? 'なし' : v < 35 ? '弱い' : v < 70 ? 'ふつう' : '強い'],
  ];
  function syncEnv() { envB.forEach(([k, f]) => { $('smE_' + k).value = env[k]; $('smV_' + k).textContent = f(env[k]); }); document.querySelectorAll('#smPred button').forEach(b => b.classList.toggle('on', +b.dataset.v === env.pred)); setPreds(); }
  envB.forEach(([k]) => $('smE_' + k).addEventListener('input', e => { env[k] = +e.target.value; syncEnv(); }));
  $('smPred').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; env.pred = +b.dataset.v; syncEnv(); flash(env.pred ? '天敵の魚がやってきました' : '天敵の魚はいなくなりました'); });
  $('smPlay').addEventListener('click', () => { playing = !playing; updPlay(); });
  document.querySelectorAll('#smWrap [data-sp]').forEach(b => b.addEventListener('click', () => { speedX = +b.dataset.sp; playing = true; updPlay(); }));
  cv.addEventListener('click', e => {
    const r = cv.getBoundingClientRect(), x = (e.clientX - r.left) / r.width * WW, y = (e.clientY - r.top) / r.height * WH;
    for (let i = 0; i < 7; i++) { const a = Math.random() * TAU, q = Math.random() * 22; if (foods.length < FOODCAP) addFood(x + Math.cos(a) * q, y + Math.sin(a) * q); }
    fx.push({ k: 'tap', x, y: Math.min(y, WH - SAND - 6), t: 0 });
  });

  // ---------- 図かんと、くらべっこ ----------
  const KEY = 'shimulabo_seimei_v1';
  const loadBook = () => { try { const b = JSON.parse(localStorage.getItem(KEY) || '[]'); return Array.isArray(b) ? b.filter(p => p && p.g && typeof p.g.size === 'number') : []; } catch (e) { return []; } };
  const saveBook = b => { try { localStorage.setItem(KEY, JSON.stringify(b)); return true; } catch (e) { flash('保存できませんでした（ブラウザの設定を確認してください）'); return false; } };
  let pick = [], book = [];
  function addBook(name, g) {
    const b = loadBook(); if (b.length >= 12) { flash('図かんはいっぱいです（12種まで）。どれかを消してください'); return; }
    b.unshift({ name: String(name).slice(0, 20), g: clone(g) }); pick = pick.map(i => i + 1);
    if (saveBook(b)) { renderBook(); flash(`「${name}」を図かんに保存しました📖`); }
  }
  $('smSave').addEventListener('click', () => addBook(curName(), design));
  $('smSaveAvg').addEventListener('click', () => { if (!avgNow || !cs.length) { flash('いま泳いでいる生きものがいません'); return; } addBook((spNames[0] || curName()).slice(0, 12) + '・第' + maxGen + '世代', avgNow); });
  function desc(g) { return `${lv3(g.size, ['小さい', '中くらい', '大きい'])}・${lv3(g.shape, ['丸い', 'ふつう', '細長い'])}・${lv3(g.speed, ['ゆっくり', 'ふつう', '速い'])}${g.armor > .4 ? '・とげ' : ''}`; }
  function renderBook() {
    book = loadBook(); pick = pick.filter(i => i < book.length);
    $('smBookEmpty').style.display = book.length ? 'none' : '';
    $('smBook').innerHTML = book.map((p, i) => `<div class="sm-card${pick.includes(i) ? ' on' : ''}" data-i="${i}"><canvas aria-label="${esc(p.name)}の絵"></canvas><b>${esc(p.name)}</b><span>${desc(p.g)}</span><div class="sm-cbtn"><button type="button" data-a="go">水そうへ</button><button type="button" data-a="pick">${pick.includes(i) ? '✔ えらんだ' : 'くらべる'}</button><button type="button" data-a="del" aria-label="消す">🗑</button></div></div>`).join('');
    $('smDuo').disabled = pick.length !== 2;
    $('smDuoNote').textContent = pick.length === 2 ? `「${book[pick[0]].name}」と「${book[pick[1]].name}」を6ぴきずつ入れます` : `図かんから2種を選んでください（いま${pick.length}種）`;
  }
  $('smBook').addEventListener('click', e => {
    const btn = e.target.closest('button'), card = e.target.closest('.sm-card'); if (!btn || !card) return;
    const i = +card.dataset.i, b = loadBook(), p = b[i]; if (!p) return;
    if (btn.dataset.a === 'go') { design = clone(p.g); $('smName').value = p.name; nameEdited = true; syncDesign(); reset(); flash(`「${p.name}」を水そうに放しました`); $('smWrap').scrollIntoView({ behavior: 'smooth', block: 'center' }); }
    if (btn.dataset.a === 'pick') { pick = pick.includes(i) ? pick.filter(x => x !== i) : pick.concat(i).slice(-2); renderBook(); }
    if (btn.dataset.a === 'del') { if (!confirm(`「${p.name}」を図かんから消しますか？`)) return; b.splice(i, 1); pick = []; saveBook(b); renderBook(); }
  });
  $('smDuo').addEventListener('click', () => {
    const b = loadBook(); if (pick.length !== 2) return;
    reset({ duo: [{ name: b[pick[0]].name, g: b[pick[0]].g }, { name: b[pick[1]].name, g: b[pick[1]].g }] });
    flash(`▲「${b[pick[0]].name}」と ■「${b[pick[1]].name}」、どちらが生きのびるでしょう？`, 4000); $('smWrap').scrollIntoView({ behavior: 'smooth', block: 'center' });
  });

  // ---------- シェア ----------
  function shareText() { return extinct ? `自分だけの生きもの「${spNames[0]}」は、${Math.round(T)}日目・第${maxGen}世代で絶滅してしまいました…🐟` : `自分だけの生きもの「${spNames[0]}」を水そうで育てたら、${Math.round(T)}日目で第${maxGen}世代・${cs.length}ひきになりました🐠`; }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flash('コピーしました'); } catch (e) { flash('コピーできませんでした'); } });

  // ---------- 動かす ----------
  let tPrev = performance.now(), frame = 0, pvMo = 0, pvBl = 0, pvT = 2;
  function side(dt) {
    frame++; pvT -= dt; if (pvT <= 0) { pvT = 2.5 + Math.random() * 3; if (Math.random() < .5) pvMo = .6; else pvBl = 1; }
    if (pvMo > 0) pvMo = Math.max(0, pvMo - dt); if (pvBl > 0) pvBl = Math.max(0, pvBl - dt * 6);
    portrait($('smPv'), design, amb, { rel: true, mo: pvMo > 0 ? Math.abs(Math.sin(pvMo * 16)) * .8 : 0, blink: pvBl, lx: .35 + Math.sin(amb * .5) * .3, ly: Math.sin(amb * .37) * .4 });
    if (frame % 3 === 0) {
      if (startAvg) portrait($('smP0'), avgToGenes(startAvg), amb); if (avgNow) portrait($('smP1'), avgNow, amb);
      const th = document.querySelectorAll('#smBook canvas'); for (let i = 0; i < th.length; i++) if (book[i]) portrait(th[i], book[i].g, amb + i * 1.7);
    }
    const now = performance.now(); if (now - uiT > 250) { uiT = now; ui(); } if (now - gT > 500) { gT = now; drawGraph(); }
  }
  function loop(now) {
    const dt = Math.min(.05, (now - tPrev) / 1000); tPrev = now; amb += dt;
    if (playing && !extinct) { const sim = dt * speedX, n = Math.max(1, Math.ceil(sim / (1 / 30))), h = sim / n, t0 = performance.now(); for (let i = 0; i < n && !extinct; i++) step(h); stepMs = stepMs * .9 + (performance.now() - t0) / n * .1; }
    else if (extinct) tickFx(dt);
    draw(); side(dt); requestAnimationFrame(loop);
  }
  size(); syncDesign(); syncEnv(); renderBook(); reset(); updPlay();
  requestAnimationFrame(loop);

  // ---------- テスト用（裏のタブでは requestAnimationFrame が止まるため） ----------
  window.__t = {
    step(sec, h) { h = h || 1 / 30; const n = Math.round(sec / h), t0 = performance.now(); let k = 0; for (; k < n && !extinct; k++) step(h); stepMs = (performance.now() - t0) / Math.max(1, k); amb += .4; uiT = 0; gT = 0; draw(); side(.016); return this.s; },
    set(o) {
      let ch = false; for (const k in o) { if (k in design) { design[k] = o[k]; ch = true; } else if (k in env) env[k] = o[k]; }
      if ('speedX' in o) speedX = o.speedX; if ('play' in o) playing = !!o.play; if (o.name) { $('smName').value = o.name; nameEdited = true; }
      syncDesign(); syncEnv(); updPlay(); if (ch || o.restart) reset({ n: o.n });
      if (o.fill) { while (cs.length < o.fill) cs.push(spawnAt(design, 0, cs.length % 12, 12)); }
      return this.s;
    },
    random() { design = randGenes(); nameEdited = false; syncDesign(); reset(); return clone(design); },
    duo(a, b) { reset({ duo: [{ name: 'A', g: Object.assign(clone(design), a) }, { name: 'B', g: Object.assign(clone(design), b) }] }); return this.s; },
    draw(q) { if (q != null) { Q = q; qN = -1e9; } amb += .05; draw(); },
    get design() { return clone(design); }, derive, portrait,
    get s() {
      const a = avgGenes(cs), g = {}; GK.forEach(k => g[k] = +a[k].toFixed(3)); let e = 0, n0 = 0, bad = nanSeen;
      for (const c of cs) { e += c.E / c.d.Emax; if (!c.sp) n0++; if (c.x !== c.x || c.y !== c.y || c.E !== c.E || c.a !== c.a) bad = true; }
      return { n: cs.length, gen: maxGen, avgE: cs.length ? +(e / cs.length).toFixed(3) : 0, genes: g, start: startAvg ? GK.reduce((o, k) => (o[k] = +startAvg[k].toFixed(3), o), {}) : null, extinct, why: extinct ? extinctWhy : '',
        stepMs: +stepMs.toFixed(4), drawMs: +drawMs.toFixed(3), q: Q, nan: bad, day: Math.round(T), born, deaths: Object.assign({}, deaths), avgLife: lifeN ? +(lifeSum / lifeN).toFixed(1) : 0, oldest: Math.round(oldest), food: foods.length, sp: [n0, cs.length - n0], mode, world: [WW, WH], canvas: [cv.width, cv.height] };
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
    <p class="sm-note" style="font-weight:400">{esc(NOTE)}</p>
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
