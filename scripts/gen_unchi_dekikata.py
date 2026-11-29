# -*- coding: utf-8 -*-
"""うんちはどうやってできる？（食べものの旅シミュレーター）（2026-11-29・リクエスト「うんちはどうやってできる？」）
   sims/unchi-dekikata/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_unchi_dekikata.py"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "unchi-dekikata"
NAME = "うんちはどうやってできる？（食べものの旅シミュレーター）"
CAT = "健康・カラダ"
TITLE = "うんちはどうやってできる？｜食べものの旅シミュレーター（口・胃・小腸・大腸の消化と吸収）｜シミュラボ"
DESC = ("食べものをえらんで「食べる」をおすと、口・食道・胃・小腸・大腸を通ってうんちになるまでを、体の断面図とアニメーションで見られるシミュレーター。"
        "食べものの種類と水をのむ量で、うんちのかたさや、出るまでの時間のめやすが変わります。うんちの中身（水分・食べものの残りかす・腸内細菌など）の帯グラフつき。")
OG_T = "うんちはどうやってできる？ 食べものの旅シミュレーター"
OG_D = "口→食道→胃→小腸→大腸。食べものがうんちになるまでを、体の中のアニメーションで見てみよう。"
H1 = "うんちはどうやってできる？<br>食べものの旅シミュレーター"
LEAD = ("食べものをえらんで「食べる」をおすと、口から食道、胃、小腸、大腸を通って、うんちになるまでの旅を見ることができます。"
        "食べものや水をのむ量を変えて、うんちのかたさがどう変わるか、たしかめてみましょう。")
NOTE = "時間や割合はめやすで、人や食べものでちがいます。おなかの調子がずっと悪いときは、おうちの人やお医者さんに相談しましょう。"

FAQ = [
    ("食べてから、うんちになって出るまで、どのくらいかかりますか？",
     "口から入った食べものが、うんちになって出るまでは、およそ1〜3日といわれます。胃にいるのはおよそ2〜4時間、小腸は数時間で、いちばん長くいるのは大腸です。人や食べもの、その日の体の調子によって大きくちがいます。"),
    ("うんちは、食べものの残りかすだけでできているのですか？",
     "いいえ。ちょうどよいかたさのうんちは、およそ7〜8割が水分です。のこりは、食べものの残りかす（食物せんいなど）のほかに、腸内細菌（ちょうないさいきん）や、はがれた腸のかべの細胞などでできています。"),
    ("どうして、水分や食物せんいが少ないと、かたくなるのですか？",
     "大腸は、中身から水分を吸収します。大腸に長くとどまるほど水分がぬけて、かたくなります。食物せんいは水分をかかえて、うんちのかさを大きく、やわらかくするので、少ないとかたくなりやすいのです。"),
    ("バナナの形のうんちがよいといわれるのは、なぜですか？",
     "水分がちょうどよく、力を入れすぎなくても、するっと出やすいかたさだからです。コロコロしたうんちは水分が少なくてかたく、水っぽいうんちは水分が多すぎるじょうたいです。"),
]
REL = [("hito-karada", "🫀", "人の体のつくりと働き（血液の循環・呼吸・消化）"),
       ("hone-kinniku", "🦴", "ほねときん肉のシミュレーター（うでの曲げのばし・関節）"),
       ("kouso-hannou-sokudo", "🧪", "酵素の反応速度シミュレーター（酵素濃度・基質濃度と反応速度のグラフ）")]

ARTICLE = """
<h2>食べものの旅（口・胃・小腸・大腸の役わり）</h2>
<p>口から、こう門（うんちの出口）までは、1本の長い管（くだ）でつながっています。これを<b>消化管（しょうかかん）</b>といいます。食べものは、この管の中を進みながら、体に取り入れやすい形に変えられ（<b>消化</b>）、体の中に取り入れられます（<b>吸収</b>）。</p>
<ul>
<li><b>口</b>：歯でかんで細かくし、だ液（つば）とまぜます。だ液には、ごはんなどにふくまれるでんぷんを、別のものに変えるはたらきがあります。</li>
<li><b>食道</b>：口と胃をつなぐ管です。かべの筋肉が上から順にちぢんで、食べものを胃へ送ります（ぜん動運動）。</li>
<li><b>胃</b>：ふくろのような形をしています。胃液（いえき）とまぜながらこねて、食べものをドロドロにします。胃液は、肉や魚などにふくまれるたんぱく質を消化しはじめます。</li>
<li><b>小腸</b>：おなかの中で折りたたまれた、とても長い管です。すい液や胆汁（たんじゅう）などもくわわって消化が進みます。かべにあるたくさんの小さなでっぱり（柔毛：じゅうもう）から、養分（栄養）と水分が吸収されます。吸収された養分は、柔毛の中の毛細血管（もうさいけっかん）やリンパ管に入り、全身へ運ばれます。</li>
<li><b>大腸</b>：小腸で吸収されなかったものから、さらに水分を吸収します。中身はだんだん固まって、うんちになります。大腸には、たくさんの腸内細菌（ちょうないさいきん）がすんでいます。</li>
<li><b>こう門</b>：うんちの出口です。</li>
</ul>
<p>口から出るまでの時間は、<b>およそ1〜3日</b>といわれます。胃にいるのはおよそ2〜4時間、小腸は数時間で、いちばん長くいるのは大腸です。ただし、人や食べもの、その日の体の調子によって大きくちがいます。</p>

<h2>うんちは何でできている？</h2>
<p>うんちは「食べものの残りかす」だけでできているように思えますが、じつはちがいます。ちょうどよいかたさのうんちでは、<b>およそ7〜8割が水分</b>です。のこりは、おもに次の3つです。</p>
<ul>
<li>食べものの残りかす（消化されにくい食物せんいなど）</li>
<li>腸内細菌（生きているものも、死んだものも）</li>
<li>はがれた腸のかべの細胞など</li>
</ul>
<p>だから、食べる量が少ない日でも、うんちは作られます。のこりの内わけの割合は、人や食事によってちがいます。</p>

<h2>なぜ茶色い？</h2>
<p>うんちの茶色は、食べものの色ではありません。肝臓（かんぞう）で作られる<b>胆汁（たんじゅう）</b>という消化液に、黄色っぽい色のもと（ビリルビン）がふくまれています。この色のもとが、腸の中を進むあいだに腸内細菌などのはたらきで変化して、茶色になります。食べたものによって、色が少し変わることもあります。</p>

<h2>なぜにおう？</h2>
<p>大腸にいる腸内細菌が、食べものの残りを分解するときに、においのあるガスや物質ができます。これが、うんちやおならのにおいのもとです。肉などのたんぱく質が多い食事のあとは、においが強くなりやすいといわれます。</p>

<h2>いいうんちのために</h2>
<ul>
<li><b>食物せんい</b>：野菜・くだもの・豆・海そう・きのこなどに多くふくまれます。水分をかかえて、うんちのかさを大きく、やわらかくします。</li>
<li><b>水分</b>：のどがかわく前に、こまめにとりましょう。</li>
<li><b>運動</b>：体を動かすと、腸も動きやすくなります。</li>
<li><b>すいみん</b>：早ね早おきで、生活のリズムをととのえましょう。</li>
<li><b>朝ごはん</b>：朝ごはんを食べると腸が動き出して、うんちが出やすくなります。朝、トイレに行く時間をつくりましょう。</li>
</ul>

<h2>このシミュレーターのしくみ</h2>
<p>このシミュレーターでは、食物せんいが多い食べものほど、また水をのむ量が多いほど、大腸を通る時間が短くなり、うんちにのこる水分が多くなる、というかんたんな計算をしています。時間や割合の数字は、このシミュレーターの中のめやすです。本物の体はもっと複雑で、運動やすいみん、体の調子などでも変わります。</p>
<p>なお、水はたくさんのめばのむほどよい、というわけではありません。吸収された水分のうち、体にいらない分は、おしっこになって出ていきます。うんちが水っぽくなるのは、大腸で水分がじゅうぶんに吸収されないまま出てきたときです。</p>
"""

REFS = [
    "文部科学省「小学校学習指導要領（平成29年告示）解説 理科編」（第6学年「人の体のつくりと働き」）",
    "文部科学省「中学校学習指導要領（平成29年告示）解説 理科編」（第2学年「動物の体のつくりと働き」消化と吸収）",
]

STAGE = r"""
<style>
.un-ctl{display:grid;gap:10px;margin-bottom:12px}
.un-row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.un-row>b{font-size:13.5px;min-width:7.2em}
.un-seg{display:flex;flex-wrap:wrap;gap:6px}
.un-seg button,.un-mini{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:13.5px;font-weight:800;cursor:pointer;color:var(--ink)}
.un-seg button.on{background:#b45309;border-color:#b45309;color:#fff}
.un-mini.on{background:#f59e0b;border-color:#f59e0b;color:#111}
#unWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid var(--line);background:#fffbeb;margin-top:12px}
#un{display:block;width:100%;height:420px;touch-action:manipulation;cursor:pointer}
.un-msg{position:absolute;left:50%;top:10px;transform:translateX(-50%);background:rgba(15,23,42,.85);color:#fff;font-size:12.5px;font-weight:700;border-radius:12px;padding:6px 14px;max-width:92%;text-align:center;pointer-events:none;opacity:0;transition:opacity .3s;white-space:nowrap}
.un-msg.show{opacity:1}
.un-sum{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;margin-top:12px}
.un-sum div{background:#fffbeb;border-radius:12px;padding:10px 4px;text-align:center}
.un-sum b{display:block;font-size:18px;color:#b45309;font-variant-numeric:tabular-nums;line-height:1.35}
.un-sum span{font-size:11.5px;color:var(--ink-2);font-weight:700}
.un-note{font-size:13.5px;color:var(--ink);background:#fffbeb;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700}
.un-hint{font-size:13.5px;color:var(--ink);margin:0 0 6px;font-weight:700}
#unR{display:block;width:100%;height:236px;margin-top:8px}
.un-rec{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 0;padding:0;list-style:none}
.un-rec li{font-size:12.5px;background:#f8fafc;border:1px solid var(--line);border-radius:999px;padding:5px 10px;font-weight:700}
.un-rec li.none{background:none;border:0;padding:0;color:var(--ink-2);font-weight:500}
@media (max-width:640px){.un-sum{grid-template-columns:repeat(6,1fr)}.un-sum div{grid-column:span 2}.un-sum div:nth-child(n+4){grid-column:span 3}.un-sum b{font-size:16px}.un-row>b{min-width:100%}.un-seg button,.un-mini{padding:8px 11px;font-size:13px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <div class="un-ctl">
      <div class="un-row"><b>① 食べものをえらぶ</b><div class="un-seg" id="unFood"></div></div>
      <div class="un-row"><b>② 水をのむ量</b><div class="un-seg" id="unWater"></div></div>
      <div class="un-row"><b>⏩ 早送りの速さ</b><div class="un-seg" id="unSpeed"><button type="button" data-v="1" class="on">ゆっくり</button><button type="button" data-v="2">ふつう</button><button type="button" data-v="4">はやい</button></div><button type="button" class="un-mini" id="unPause">⏸ 止める</button></div>
    </div>
    <div class="un-row">
      <button class="btn btn-primary" id="unEat" type="button" style="width:auto;padding:12px 22px;">🍴 食べる（旅をスタート）</button>
      <button class="btn btn-ghost" id="unSkip" type="button" style="width:auto;padding:12px 16px;">⏭ 結果まで進める</button>
    </div>

    <div id="unWrap">
      <canvas id="un" aria-label="体の断面図。食べものが口から食道、胃、小腸、大腸を通ってうんちになるようす"></canvas>
      <div class="un-msg" id="unMsg"></div>
    </div>
    <div class="un-sum">
      <div><b id="unT">0秒</b><span>たった時間</span></div>
      <div><b id="unPlace">口</b><span>いまいる場所</span></div>
      <div><b id="unNut">0%</b><span>吸収された栄養</span></div>
      <div><b id="unWat">0%</b><span>吸収された水</span></div>
      <div><b id="unSW">—</b><span>うんちの水分のめやす</span></div>
    </div>
    <p class="un-note" id="unNote">🍴 食べものの旅が始まります。</p>

    <h2 style="margin:20px 0 6px;font-size:18px;">結果：うんちの中身と、かたさ</h2>
    <p class="un-hint" id="unRes">旅が終わると、ここに結果が出ます。</p>
    <canvas id="unR" aria-label="うんちの中身の帯グラフと、うんちのかたさの段階の絵"></canvas>

    <h2 style="margin:18px 0 4px;font-size:18px;">これまでの記録</h2>
    <ul class="un-rec" id="unRec"><li class="none">食べものや水の量を変えて、くらべてみましょう。</li></ul>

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
  const cv = $('un'), ctx = cv.getContext('2d'), rc = $('unR'), rx = rc.getContext('2d');
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t, ease = t => t * t * (3 - 2 * t), TAU = Math.PI * 2;
  const mix3 = (a, b, t) => 'rgb(' + a.map((v, i) => Math.round(lerp(v, b[i], t))).join(',') + ')';
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';

  // ---------- 食べもの・水・場所 ----------
  const FOODS = {
    rice: { e: '🍚', n: 'ごはん', fiber: .3, stH: 2.5, cols: ['#fffdf2', '#f3ecd2'], mash: [244, 236, 208] },
    meat: { e: '🍖', n: '肉', fiber: .05, stH: 4, cols: ['#c2715a', '#a3543f'], mash: [198, 132, 108] },
    veg: { e: '🥦', n: '野菜', fiber: 1, stH: 2.5, cols: ['#65a30d', '#84cc16', '#f97316'], mash: [150, 186, 96] },
    mix: { e: '🍱', n: 'バランス定食', fiber: .65, stH: 3, cols: ['#fffdf2', '#c2715a', '#65a30d', '#f97316'], mash: [226, 194, 134] },
  };
  const WATER = ['少ない', 'ふつう', '多い'];
  const STG = [
    { k: 'mouth', n: '口', dur: 5, tm: '数十秒' }, { k: 'eso', n: '食道', dur: 2.6, tm: '数秒' }, { k: 'stomach', n: '胃', dur: 8, tm: '2〜4時間' },
    { k: 'si', n: '小腸', dur: 10, tm: '数時間' }, { k: 'li', n: '大腸', dur: 12, tm: '半日〜2日' }, { k: 'out', n: 'こう門', dur: 3.4, tm: '出口' }];
  const LV = [null,
    { n: 'コロコロ', sfx: 'コロン…', cap: 'コロコロで、かたくて出にくいうんち', msg: 'コロコロでかたいうんちです。水分や食物せんいが少ないと、大腸に長くとどまって水分がたくさん吸収され、かたく、出にくくなります。' },
    { n: 'かため', sfx: 'ゴロン', cap: 'すこしかためのうんち', msg: 'すこしかためのうんちです。野菜などの食物せんいや、水をのむ量をふやして、もう一度ためしてみましょう。' },
    { n: 'バナナ', sfx: 'するっ！', cap: 'バナナの形の、ちょうどよいうんち', msg: 'バナナの形の、ちょうどよいうんちです。水分がちょうどよく、するっと出やすいかたさです。' },
    { n: 'やわらかめ', sfx: 'ぽちゃ', cap: '水分が多めの、やわらかいうんち', msg: 'やわらかめのうんちです。食物せんいが水分をたくさんかかえています。' },
    { n: '水っぽい' }];
  const CHYME = [236, 214, 150];
  const CAP = { mouth: '歯でかんで細かくし、だ液（つば）とまぜる', eso: 'かべの筋肉が上から順にちぢんで、胃へ送る', stomach: '胃液とまぜながらこねて、ドロドロにする', si: 'かべのでっぱり（柔毛）から、栄養と水分を吸収', li: '水分を吸収して固める。腸内細菌がたくさんいる', out: 'うんちになって、体の外へ' };
  const NOTES = {
    mouth: '🦷 口：歯でかんで細かくし、だ液（つば）とまぜています。',
    eso: '⬇️ 食道：かべの筋肉が上から順にちぢんで、食べものを胃へ送っています（ぜん動運動）。',
    stomach: '🌀 胃：胃液（いえき）とまぜながらこねて、ドロドロにしています。',
    si: '✨ 小腸：かべの小さなでっぱり（柔毛：じゅうもう）から、栄養と水分が吸収されています。食物せんいは吸収されずに進みます。',
    li: '💧 大腸：のこった水分が吸収されて、だんだん固まっています。腸内細菌が、残りかすを分解しています。',
    out: '🚽 もうすぐ出口（こう門）です。' };

  const st = { food: 'mix', water: 1, speed: 1 };
  let plan = null, trip = { i: 0, u: 0, done: false, on: false }, paused = false, auto = true, eatN = 0, animT = 0, parts = [], recs = [], resDirty = true;

  function mkPlan() {
    const f = FOODS[st.food], w = [0, .5, 1][st.water];
    const score = .62 * f.fiber + .38 * w;
    const level = score < .14 ? 1 : score < .42 ? 2 : score < .88 ? 3 : 4;
    const R = rng(4321 + eatN * 97), cols = f.cols;
    const brown = [92, 58, 30].map((v, i) => lerp(v, [170, 120, 62][i], score));
    return {
      f, score, level, stoolW: 60 + 26 * score, wFinal: 99 - 3.5 * score, hrs: [.012, .003, f.stH, 5, 46 - 30 * score, .15], mash: f.mash, brown, brownDk: brown.map(v => v * .68),
      pieces: Array.from({ length: 46 }, (_, j) => ({ x: 52 + R() * 296, f: R(), c: cols[j % cols.length], ph: R() * TAU, a: R() * TAU, rr: R() })),
      nut: Array.from({ length: 44 }, (_, j) => ({ x: 22 + R() * 350, y: 60 + R() * 52, ty: j % 3, tu: j < 40 ? .04 + .84 * ((j * 7 % 40) / 40) + R() * .02 : 9, ph: R() * TAU })),
      wat: Array.from({ length: 16 }, (_, j) => ({ x: 22 + R() * 350, y: 60 + R() * 52, tu: j < 13 ? .1 + .78 * ((j * 5 % 13) / 13) + R() * .02 : 9, ph: R() * TAU })),
      fib: Array.from({ length: Math.round(2 + 9 * f.fiber) }, () => ({ x: 20 + R() * 330, y: 62 + R() * 46, ph: R() * TAU, a: R() * 1.2 - .6 })),
      bac: Array.from({ length: 11 }, (_, j) => ({ x: 30 + R() * 340, y: j % 2 ? 76 + R() * 14 : 172 + R() * 14, c: ['#34d399', '#a78bfa', '#f472b6', '#60a5fa', '#fbbf24'][j % 5], ph: R() * TAU, l: 17 + R() * 8 })),
    };
  }
  const durOf = i => (STG[i].k === 'out' && plan.level === 1) ? 5.2 : STG[i].dur;
  function hours() { let h = 0; for (let j = 0; j < trip.i; j++) h += plan.hrs[j]; return h + plan.hrs[trip.i] * trip.u; }
  function nutrient() { const i = trip.i, u = trip.u; return i < 3 ? 0 : i === 3 ? 90 * (1 - (1 - u) * (1 - u)) : 90; }
  function waterAbs() { const i = trip.i, u = trip.u; return i < 3 ? 0 : i === 3 ? 82 * (1 - (1 - u) * (1 - u)) : i === 4 ? lerp(82, plan.wFinal, ease(u)) : plan.wFinal; }
  function stoolWater() { const i = trip.i; return i < 4 ? null : i === 4 ? lerp(93, plan.stoolW, ease(trip.u)) : plan.stoolW; }
  function tf(h) {
    if (h < 1 / 60) return Math.max(5, Math.round(h * 3600 / 5) * 5) + '秒';
    if (h < 1) return Math.round(h * 60) + '分';
    if (h < 10) return (Math.round(h * 10) / 10).toFixed(1) + '時間';
    if (Math.round(h) < 24) return Math.round(h) + '時間';
    const tt = Math.round(h), d = Math.floor(tt / 24), r = tt % 24; return d + '日' + (r ? 'と' + r + '時間' : '');
  }

  // ---------- 消化管の道すじ（体の図の座標 340×472） ----------
  function roundPoly(pts, r) {
    const raw = [];
    for (let i = 0; i < pts.length; i++) {
      const p = pts[i];
      if (i === 0 || i === pts.length - 1 || !r) { raw.push([p[0], p[1]]); continue; }
      const a = pts[i - 1], b = pts[i + 1], da = Math.hypot(p[0] - a[0], p[1] - a[1]), db = Math.hypot(b[0] - p[0], b[1] - p[1]);
      const ra = Math.min(r, da / 2), rb = Math.min(r, db / 2);
      const s = [p[0] + (a[0] - p[0]) / da * ra, p[1] + (a[1] - p[1]) / da * ra], e = [p[0] + (b[0] - p[0]) / db * rb, p[1] + (b[1] - p[1]) / db * rb];
      for (let k = 0; k <= 8; k++) { const t = k / 8, v = 1 - t; raw.push([v * v * s[0] + 2 * v * t * p[0] + t * t * e[0], v * v * s[1] + 2 * v * t * p[1] + t * t * e[1]]); }
    }
    const out = [{ x: raw[0][0], y: raw[0][1] }];
    for (let i = 1; i < raw.length; i++) {
      const x0 = raw[i - 1][0], y0 = raw[i - 1][1], x1 = raw[i][0], y1 = raw[i][1], d = Math.hypot(x1 - x0, y1 - y0); if (d < .01) continue;
      const n = Math.max(1, Math.round(d / 2.2));
      for (let k = 1; k <= n; k++) out.push({ x: x0 + (x1 - x0) * k / n, y: y0 + (y1 - y0) * k / n });
    }
    let s = 0; out.forEach((p, i) => { if (i) s += Math.hypot(p.x - out[i - 1].x, p.y - out[i - 1].y); p.s = s; });
    out.forEach((p, i) => { const a = out[Math.max(0, i - 2)], b = out[Math.min(out.length - 1, i + 2)], dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy) || 1; p.nx = -dy / d; p.ny = dx / d; });
    out.len = s; return out;
  }
  function at(P, s) {
    s = clamp(s, 0, P.len); let lo = 0, hi = P.length - 1;
    while (hi - lo > 1) { const m = (lo + hi) >> 1; if (P[m].s < s) lo = m; else hi = m; }
    const a = P[lo], b = P[hi], f = (s - a.s) / ((b.s - a.s) || 1); return { x: lerp(a.x, b.x, f), y: lerp(a.y, b.y, f), nx: a.nx, ny: a.ny };
  }
  function tubePath(c, P, wfn, s0, s1) {
    const L = [], Rr = [];
    for (const p of P) { if (p.s < s0 || p.s > s1) continue; const w = wfn(p.s); L.push(p.x + p.nx * w, p.y + p.ny * w); Rr.push(p.x - p.nx * w, p.y - p.ny * w); }
    if (L.length < 4) return false;
    c.beginPath(); c.moveTo(L[0], L[1]); for (let i = 2; i < L.length; i += 2) c.lineTo(L[i], L[i + 1]); for (let i = Rr.length - 2; i >= 0; i -= 2) c.lineTo(Rr[i], Rr[i + 1]); c.closePath(); return true;
  }
  const P_ESO = roundPoly([[170, 84], [170, 160]], 0);
  const P_SI = roundPoly([[144, 228], [122, 234], [116, 262], [126, 290], [226, 290], [226, 312], [118, 312], [118, 334], [226, 334], [226, 356], [114, 356], [96, 372]], 11);
  const P_LI = roundPoly([[86, 384], [86, 268], [254, 268], [254, 382], [232, 402], [190, 402], [170, 416], [170, 450]], 18);
  let S_RECT = P_LI.len - 30; { let best = 1e9; P_LI.forEach(p => { const d = Math.hypot(p.x - 170, p.y - 420); if (d < best) { best = d; S_RECT = p.s; } }); }
  function stomachPath(c, t, a) {
    const w = p => Math.sin(t * 2.6 + p) * a;
    c.beginPath(); c.moveTo(-28, -37); c.lineTo(-16, -39);
    c.bezierCurveTo(2 + w(0), -53 + w(1), 40 + w(2), -44 + w(.5), 40 + w(1.5), -8 + w(2.5));
    c.bezierCurveTo(40 + w(3), 28 + w(3.5), 4 + w(4), 46 + w(4.5), -36, 38 + w(5) * .4);
    c.lineTo(-50, 37); c.lineTo(-50, 25); c.lineTo(-38, 25);
    c.bezierCurveTo(-20 + w(5.5), 26 + w(6), -8 + w(6.5), 14 + w(7), -10 + w(7.5), -6 + w(8));
    c.bezierCurveTo(-12 + w(8.5), -20, -24, -26, -28, -37); c.closePath();
  }
  function bolusPos() {
    const k = STG[trip.i].k, u = trip.u;
    if (k === 'mouth') return { x: 170, y: 75 };
    if (k === 'eso') return at(P_ESO, u * P_ESO.len);
    if (k === 'stomach') { const a = animT * 1.6; if (u < .9) return { x: 197 + Math.cos(a) * 8, y: 210 + Math.sin(a) * 5 }; const q = (u - .9) / .1; return { x: lerp(197, 148, q), y: lerp(210, 228, q) }; }
    if (k === 'si') return at(P_SI, u * P_SI.len);
    if (k === 'li') return at(P_LI, lerp(14, S_RECT, u));
    return at(P_LI, Math.min(P_LI.len, lerp(S_RECT, P_LI.len + 30, ease(u))));
  }

  // ---------- 描く道具 ----------
  let dpr = 1, lay = null, curK = 1;
  const fz = n => Math.max(n, 10 / curK);
  function rr(c, x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
  function txt(c, s, x, y, o) {
    o = o || {}; const z = o.z || 12; c.font = (o.b ? '800 ' : '600 ') + z + 'px ' + FONT; c.textAlign = o.a || 'left'; c.textBaseline = 'middle';
    if (o.halo) { c.lineWidth = z * .32; c.strokeStyle = o.halo; c.lineJoin = 'round'; c.strokeText(s, x, y); }
    c.fillStyle = o.c || '#0f172a'; c.fillText(s, x, y);
  }
  function drop(c, x, y, r, col) { c.fillStyle = col; c.beginPath(); c.moveTo(x, y - r * 1.5); c.bezierCurveTo(x + r * 1.2, y - r * .2, x + r, y + r, x, y + r); c.bezierCurveTo(x - r, y + r, x - r * 1.2, y - r * .2, x, y - r * 1.5); c.fill(); }
  function arrow(c, x0, y0, x1, y1, col, lw) { const a = Math.atan2(y1 - y0, x1 - x0), h = 5 + lw * 1.6; c.strokeStyle = c.fillStyle = col; c.lineWidth = lw; c.lineCap = 'round'; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke(); c.beginPath(); c.moveTo(x1 + Math.cos(a) * 2, y1 + Math.sin(a) * 2); c.lineTo(x1 - h * Math.cos(a - .55), y1 - h * Math.sin(a - .55)); c.lineTo(x1 - h * Math.cos(a + .55), y1 - h * Math.sin(a + .55)); c.closePath(); c.fill(); }
  function star(c, x, y, r, col) { c.fillStyle = col; c.beginPath(); for (let k = 0; k < 8; k++) { const a = k / 8 * TAU, q = k % 2 ? r * .35 : r; c.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); } c.closePath(); c.fill(); }
  function size() {
    const w = cv.clientWidth || 340; dpr = Math.min(2, window.devicePixelRatio || 1);
    const wide = w >= 560; let h, body, lens, strip;
    if (wide) { h = Math.round(w * .6); const kb = Math.min(.4 * w / 340, (h - 10) / 472); body = { k: kb, x: (.41 * w - 340 * kb) / 2 + 2, y: (h - 472 * kb) / 2 }; const kl = .57 * w / 400; lens = { k: kl, x: .415 * w, y: .022 * w }; strip = { x: .415 * w, y: .022 * w + 270 * kl + .02 * w, w: .57 * w, h: .13 * w }; }
    else { const bh = .92 * w, kb = Math.min(w / 340, bh / 472); body = { k: kb, x: (w - 340 * kb) / 2, y: 0 }; const kl = (w - 12) / 400; lens = { k: kl, x: 6, y: bh + 2 }; strip = { x: 6, y: bh + 2 + 270 * kl + 4, w: w - 12, h: 46 }; h = Math.round(strip.y + strip.h + 4); }
    if (cv.style.height !== h + 'px') cv.style.height = h + 'px';
    const W = Math.round(w * dpr), Hh = Math.round(h * dpr); if (cv.width !== W || cv.height !== Hh) { cv.width = W; cv.height = Hh; }
    lay = { w, h, wide, body, lens, strip };
  }
  function area(a) { const k = a.k * dpr; ctx.setTransform(k, 0, 0, k, a.x * dpr, a.y * dpr); curK = a.k; }

  // ---------- うんちの絵（かたさ1〜5） ----------
  function face(c, x, y, s, sad) {
    c.fillStyle = '#fff'; c.beginPath(); c.arc(x - 6 * s, y, 3.6 * s, 0, TAU); c.arc(x + 6 * s, y, 3.6 * s, 0, TAU); c.fill();
    c.fillStyle = '#1f2937'; c.beginPath(); c.arc(x - 6 * s, y + .4 * s, 1.9 * s, 0, TAU); c.arc(x + 6 * s, y + .4 * s, 1.9 * s, 0, TAU); c.fill();
    c.strokeStyle = '#1f2937'; c.lineWidth = 1.5 * s; c.lineCap = 'round'; c.beginPath(); if (sad) { c.moveTo(x - 3 * s, y + 7 * s); c.lineTo(x + 3 * s, y + 7 * s); } else c.arc(x, y + 4.5 * s, 3.6 * s, .15 * Math.PI, .85 * Math.PI); c.stroke();
  }
  function drawPoop(c, lv, x, y, k, withFace) {
    c.save(); c.translate(x, y); c.scale(k, k);
    const col = ['', '#5b3a1e', '#70461f', '#8f5d2a', '#a9773d', '#b98a4e'][lv], dk = ['', '#3b2410', '#4a2d13', '#6b4420', '#825a2c', '#94693a'][lv];
    c.fillStyle = col; c.strokeStyle = dk; c.lineWidth = 2; c.lineJoin = c.lineCap = 'round';
    if (lv === 1) { [[-25, 4], [-9, -5], [9, 5], [26, -3], [0, 14]].forEach(q => { c.beginPath(); c.arc(q[0], q[1], 9, 0, TAU); c.fill(); c.stroke(); }); if (withFace) face(c, 9, 4, .62, true); }
    else if (lv === 2) { [[-27, 2], [-13, -2], [1, 2], [15, -2], [28, 2]].forEach(q => { c.beginPath(); c.arc(q[0], q[1], 13, 0, TAU); c.fill(); c.stroke(); }); c.fillStyle = col; c.beginPath(); c.ellipse(0, 0, 30, 8, 0, 0, TAU); c.fill(); c.beginPath(); c.moveTo(-20, -9); c.lineTo(-17, -4); c.moveTo(21, 6); c.lineTo(23, 10); c.stroke(); if (withFace) face(c, 0, -1, .9, false); }
    else if (lv === 3) { c.beginPath(); c.moveTo(-33, -5); c.quadraticCurveTo(0, 15, 33, -5); c.strokeStyle = dk; c.lineWidth = 28; c.stroke(); c.strokeStyle = col; c.lineWidth = 24; c.stroke(); c.strokeStyle = 'rgba(255,255,255,.28)'; c.lineWidth = 4; c.beginPath(); c.moveTo(-30, -11); c.quadraticCurveTo(-10, 0, 8, -3); c.stroke(); if (withFace) face(c, 0, 4, 1, false); }
    else if (lv === 4) { [[-16, 7, 22, 11], [16, 8, 20, 10], [0, -3, 19, 12]].forEach(q => { c.beginPath(); c.ellipse(q[0], q[1], q[2], q[3], 0, 0, TAU); c.fill(); c.stroke(); }); c.beginPath(); c.ellipse(0, 6, 26, 8, 0, 0, TAU); c.fill(); if (withFace) face(c, 0, -1, .9, false); }
    else { c.beginPath(); c.ellipse(0, 8, 37, 9, 0, 0, TAU); c.fill(); c.stroke(); [[-28, -6, 4], [25, -8, 3.5], [3, -9, 3]].forEach(q => { c.beginPath(); c.arc(q[0], q[1], q[2], 0, TAU); c.fill(); c.stroke(); }); }
    c.restore();
  }

  // ---------- 体の図 ----------
  function drawBody(c, t) {
    const i = trip.i, u = trip.u, k = trip.done ? 'done' : STG[i].k, f = plan.f;
    const glow = on => { c.shadowColor = on ? 'rgba(245,158,11,.95)' : 'rgba(0,0,0,0)'; c.shadowBlur = on ? 13 * dpr * curK : 0; };
    c.lineJoin = 'round'; c.lineCap = 'round';
    // 体
    c.fillStyle = '#fdebd9'; c.strokeStyle = '#efbf97'; c.lineWidth = 2.5;
    rr(c, 56, 114, 228, 342, 50); c.fill(); c.stroke();
    c.fillRect(153, 92, 34, 32); c.beginPath(); c.moveTo(153, 96); c.lineTo(153, 115); c.moveTo(187, 96); c.lineTo(187, 115); c.stroke();
    c.beginPath(); c.arc(170, 54, 44, 0, TAU); c.fill(); c.stroke();
    c.fillStyle = '#7c4a21'; c.beginPath(); c.arc(170, 54, 44, Math.PI * 1.08, Math.PI * 1.92); c.quadraticCurveTo(170, 20, 128.6, 43); c.fill();
    c.fillStyle = '#334155';
    if ((t % 4.2) > 4.05) { c.fillRect(150, 47, 9, 2); c.fillRect(181, 47, 9, 2); } else { c.beginPath(); c.arc(154.5, 48, 3.6, 0, TAU); c.arc(185.5, 48, 3.6, 0, TAU); c.fill(); }
    c.fillStyle = 'rgba(251,113,133,.35)'; c.beginPath(); c.ellipse(142, 63, 8, 5, 0, 0, TAU); c.ellipse(198, 63, 8, 5, 0, 0, TAU); c.fill();
    if (k === 'mouth') { const open = .5 + .5 * Math.sin(t * 6.5); c.fillStyle = '#be123c'; c.beginPath(); c.ellipse(170, 75, 10, 2.5 + 4.5 * open, 0, 0, TAU); c.fill(); }
    else { c.strokeStyle = '#be123c'; c.lineWidth = 2.4; c.beginPath(); c.arc(170, 69, 9, .18 * Math.PI, .82 * Math.PI); c.stroke(); }
    // 食道
    const sbE = k === 'eso' ? u * P_ESO.len : -99;
    const wE = s => 5 + 4 * Math.exp(-(((s - sbE) / 9) ** 2)) - 2.6 * Math.exp(-(((s - sbE + 17) / 7) ** 2));
    c.fillStyle = '#fb7185'; tubePath(c, P_ESO, s => wE(s) + 2.6, 0, P_ESO.len); c.fill();
    glow(k === 'eso'); c.fill(); glow(false);
    c.fillStyle = '#ffe4e6'; tubePath(c, P_ESO, wE, 0, P_ESO.len); c.fill();
    // 小腸
    const sbS = u * P_SI.len;
    const wS = s => 6 * (1 + .08 * Math.sin(s * .17 - t * 4.2)) + (k === 'si' ? 1.5 * Math.exp(-(((s - sbS + 20) / 30) ** 2)) : 0);
    glow(k === 'si'); c.fillStyle = '#f472b6'; tubePath(c, P_SI, s => wS(s) + 2.4, 0, P_SI.len); c.fill(); glow(false);
    c.fillStyle = '#fce7f3'; tubePath(c, P_SI, wS, 0, P_SI.len); c.fill();
    // 大腸
    const wL = s => 11 * (.9 + .15 * Math.abs(Math.sin(s * .112))) * (1 + .035 * Math.sin(s * .09 - t * 2.6));
    glow(k === 'li' || k === 'out'); c.fillStyle = '#a78bfa'; c.beginPath(); c.arc(86, 388, 14, 0, TAU); c.fill(); tubePath(c, P_LI, s => wL(s) * (s > S_RECT ? .78 : 1) + 2.6, 0, P_LI.len); c.fill(); glow(false);
    c.fillStyle = '#ede9fe'; c.beginPath(); c.arc(86, 388, 11.4, 0, TAU); c.fill(); tubePath(c, P_LI, s => wL(s) * (s > S_RECT ? .78 : 1), 0, P_LI.len); c.fill();
    // 胃
    c.save(); c.translate(192, 196);
    glow(k === 'stomach'); stomachPath(c, t, k === 'stomach' ? 1.5 : .5); c.fillStyle = '#ffe4e6'; c.fill(); glow(false);
    if (k === 'stomach') {
      c.save(); c.clip(); const fl = u < .85 ? .66 : lerp(.66, .1, (u - .85) / .15), yl = 46 - 92 * fl;
      c.fillStyle = mix3(plan.mash, CHYME, ease(u)); c.beginPath(); c.moveTo(-60, 60); for (let x = -60; x <= 50; x += 5) c.lineTo(x, yl + Math.sin(x * .16 + t * 3.4) * 1.6); c.lineTo(50, 60); c.closePath(); c.fill(); c.restore();
    }
    stomachPath(c, t, k === 'stomach' ? 1.5 : .5); c.strokeStyle = '#fb7185'; c.lineWidth = 3; c.stroke(); c.restore();
    // 中身
    if (k === 'eso') { const p = at(P_ESO, sbE); c.fillStyle = mix3(plan.mash, [255, 255, 255], .1); c.strokeStyle = 'rgba(0,0,0,.25)'; c.lineWidth = 1; c.beginPath(); c.ellipse(p.x, p.y, 6.6, 10, 0, 0, TAU); c.fill(); c.stroke(); }
    if (k === 'si') {
      const len = lerp(66, 30, u), s0 = Math.max(0, sbS - len), sp = Math.max(1, sbS - s0);
      c.fillStyle = mix3(CHYME, [214, 186, 84], u); c.strokeStyle = 'rgba(120,80,10,.45)'; c.lineWidth = 1;
      if (tubePath(c, P_SI, s => Math.max(.6, (wS(s) - 1.2) * Math.pow(Math.sin(Math.PI * clamp((s - s0) / sp, 0, 1)), .35) * lerp(1, .78, u)), s0, sbS)) { c.fill(); c.stroke(); }
    }
    if (k === 'li' || k === 'out') {
      const e = k === 'li' ? ease(u) : 1, sb = k === 'li' ? lerp(14, S_RECT, u) : lerp(S_RECT, P_LI.len + 40, ease(u));
      const len = lerp(50, 30 + 12 * plan.score, e), s0 = Math.max(0, sb - len), sp = Math.max(1, sb - s0);
      c.fillStyle = mix3([218, 180, 92], plan.brown, e); c.strokeStyle = mix3([150, 110, 40], plan.brownDk, e); c.lineWidth = 1.2;
      if (tubePath(c, P_LI, s => Math.max(.6, (wL(s) * (s > S_RECT ? .78 : 1) - 1.5) * Math.pow(Math.sin(Math.PI * clamp((s - s0) / sp, 0, 1)), .35) * lerp(1, .8, e)), s0, Math.min(sb, P_LI.len))) { c.fill(); c.stroke(); }
      if (k === 'out' && u > .5) drawPoop(c, plan.level, 170, 452 + (u - .5) * 26, .36, false);
    }
    if (k === 'done') drawPoop(c, plan.level, 170, 463, .36, false);
    if (k === 'mouth' && u < .22) { const q = ease(u / .22); c.globalAlpha = 1 - q * .2; c.fillStyle = '#000'; c.font = lerp(34, 14, q) + 'px ' + FONT; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(f.e, lerp(262, 172, q), lerp(40, 75, q)); c.globalAlpha = 1; }
    // 吸収されるつぶ
    parts.forEach(p => { c.globalAlpha = clamp(p.life / p.max, 0, 1); if (p.ty) drop(c, p.x, p.y, 2.4, '#0ea5e9'); else { c.fillStyle = '#f59e0b'; c.beginPath(); c.arc(p.x, p.y, 2.1, 0, TAU); c.fill(); } }); c.globalAlpha = 1;
    // いまいる場所
    if (!trip.done) { const p = bolusPos(), r = 13 + 2 * Math.sin(t * 5); c.lineWidth = 4.6; c.strokeStyle = 'rgba(255,255,255,.9)'; c.beginPath(); c.arc(p.x, p.y, r, 0, TAU); c.stroke(); c.lineWidth = 2.6; c.strokeStyle = '#f59e0b'; c.beginPath(); c.arc(p.x, p.y, r, 0, TAU); c.stroke(); }
    // 名前
    const lab = (s, tx, ty, px, py, al, on) => {
      c.strokeStyle = on ? '#b45309' : '#94a3b8'; c.lineWidth = 1.1; c.beginPath(); c.moveTo(tx + (al === 'right' ? 3 : -3), ty); c.lineTo(px, py); c.stroke(); c.fillStyle = on ? '#b45309' : '#94a3b8'; c.beginPath(); c.arc(px, py, 2.2, 0, TAU); c.fill();
      txt(c, s, tx + (al === 'right' ? 0 : 0), ty, { z: fz(11.5), b: 1, a: al === 'right' ? 'right' : 'left', c: on ? '#b45309' : '#475569', halo: '#fffbeb' });
    };
    lab('口', 232, 75, 186, 75, 'left', k === 'mouth');
    lab('食道', 124, 100, 165, 128, 'right', k === 'eso');
    lab('胃', 296, 190, 234, 190, 'left', k === 'stomach');
    lab('小腸', 50, 323, 122, 323, 'right', k === 'si');
    lab('大腸', 296, 318, 267, 318, 'left', k === 'li');
    lab('こう門', 222, 462, 178, 451, 'left', k === 'out' || k === 'done');
  }

  // ---------- 拡大図（400×270） ----------
  function tooth(c, x, y, w, h) { c.fillStyle = '#fff'; c.strokeStyle = '#cbd5e1'; c.lineWidth = 1.5; rr(c, x, y, w, h, 10); c.fill(); c.stroke(); }
  function sMouth(c, t, u) {
    c.fillStyle = '#fecdd3'; c.fillRect(8, 32, 384, 198);
    const open = .5 + .5 * Math.sin(t * 6.5), low = 112 + 44 * open;
    c.fillStyle = '#fb7185'; c.beginPath(); c.ellipse(200, low + 36, 176, 30, 0, 0, TAU); c.fill();
    const n = Math.floor(lerp(4, 46, u)), r0 = lerp(17, 4, Math.sqrt(u));
    for (let j = 0; j < n; j++) { const p = plan.pieces[j], y = lerp(100, low - 2, .25 + .7 * p.f) + Math.sin(t * 6.5 + p.ph) * 2 * (1 - open), r = r0 * (.75 + .25 * p.rr); c.fillStyle = p.c; c.strokeStyle = 'rgba(0,0,0,.2)'; c.lineWidth = 1; c.beginPath(); c.ellipse(p.x, y, r, r * .8, p.a, 0, TAU); c.fill(); c.stroke(); }
    if (u > .05) { c.globalAlpha = .34 * u; c.fillStyle = '#7dd3fc'; c.fillRect(8, 94, 384, low - 86); c.globalAlpha = 1; for (let j = 0; j < 6; j++) { const yy = 96 + ((t * 70 + j * 41) % Math.max(20, low - 84)); drop(c, 48 + j * 62 + Math.sin(j * 9) * 10, yy, 4.6, 'rgba(14,165,233,.85)'); } }
    c.fillStyle = '#f9a8d4'; c.fillRect(8, 32, 384, 34);
    for (let j = 0; j < 8; j++) tooth(c, 14 + j * 47, 58, 41, 38);
    c.fillStyle = '#f9a8d4'; c.fillRect(8, low + 30, 384, 200);
    for (let j = 0; j < 8; j++) tooth(c, 14 + j * 47, low, 41, 36);
    drop(c, 24, 49, 5, '#0ea5e9'); txt(c, 'だ液（つば）', 34, 48, { z: fz(11.5), b: 1, c: '#0c4a6e' });
    txt(c, open < .35 ? 'もぐ' : 'もぐもぐ', 380, 48, { z: fz(13), b: 1, a: 'right', c: '#9f1239' });
  }
  function sEso(c, t, u) {
    c.fillStyle = '#fff1f2'; c.fillRect(8, 32, 384, 198);
    const yb = lerp(50, 212, u), hw = y => 30 + 22 * Math.exp(-(((y - yb) / 30) ** 2)) - 22 * Math.exp(-(((y - yb + 60) / 24) ** 2));
    const poly = off => { c.beginPath(); for (let y = 28; y <= 234; y += 4) c.lineTo(200 - hw(y) - off, y); for (let y = 232; y >= 28; y -= 4) c.lineTo(200 + hw(y) + off, y); c.closePath(); };
    c.fillStyle = '#fb7185'; poly(24); c.fill(); c.strokeStyle = '#e11d48'; c.lineWidth = 2; c.stroke();
    c.strokeStyle = 'rgba(190,18,60,.35)'; c.lineWidth = 2; for (let y = 40; y < 230; y += 13) { const h0 = hw(y); c.beginPath(); c.moveTo(200 - h0 - 20, y); c.lineTo(200 - h0 - 4, y + 3); c.moveTo(200 + h0 + 20, y); c.lineTo(200 + h0 + 4, y + 3); c.stroke(); }
    c.fillStyle = '#ffe4e6'; poly(0); c.fill();
    c.fillStyle = mix3(plan.mash, [255, 255, 255], .08); c.strokeStyle = 'rgba(0,0,0,.25)'; c.lineWidth = 1.5; c.beginPath(); c.ellipse(200, yb, hw(yb) - 5, 31, 0, 0, TAU); c.fill(); c.stroke();
    for (let j = 0; j < 12; j++) { const p = plan.pieces[j]; c.fillStyle = p.c; c.beginPath(); c.arc(200 + Math.cos(p.a) * 26 * p.f, yb + Math.sin(p.a) * 20 * p.rr, 3.6, 0, TAU); c.fill(); }
    c.fillStyle = 'rgba(125,211,252,.35)'; c.beginPath(); c.ellipse(200, yb, hw(yb) - 5, 31, 0, 0, TAU); c.fill();
    const yc = yb - 60; if (yc > 44) { const h0 = hw(yc) + 28; arrow(c, 200 - h0 - 38, yc, 200 - h0 - 4, yc, '#be123c', 3); arrow(c, 200 + h0 + 38, yc, 200 + h0 + 4, yc, '#be123c', 3); txt(c, 'ぎゅっ', 200 - h0 - 44, yc, { z: fz(13), b: 1, a: 'right', c: '#be123c' }); txt(c, 'ぎゅっ', 200 + h0 + 44, yc, { z: fz(13), b: 1, c: '#be123c' }); }
    if (yb < 172) arrow(c, 200, yb + 40, 200, yb + 58, '#9f1239', 3);
    txt(c, 'かべの筋肉', 22, 214, { z: fz(11.5), b: 1, c: '#9f1239' }); txt(c, '↓ 胃へ', 378, 214, { z: fz(11.5), b: 1, a: 'right', c: '#9f1239' });
  }
  function sStomach(c, t, u) {
    c.fillStyle = '#fff7ed'; c.fillRect(8, 32, 384, 198);
    c.save(); c.translate(214, 132); c.scale(2.05, 2.05);
    stomachPath(c, t, 2.4); c.fillStyle = '#ffe4e6'; c.fill();
    c.save(); c.clip();
    const fl = u < .85 ? .66 : lerp(.66, .12, (u - .85) / .15), yl = 46 - 92 * fl;
    c.fillStyle = mix3(plan.mash, CHYME, ease(u)); c.beginPath(); c.moveTo(-60, 60); for (let x = -60; x <= 50; x += 4) c.lineTo(x, yl + Math.sin(x * .13 + t * 3.2) * 2.2); c.lineTo(50, 60); c.closePath(); c.fill();
    c.globalAlpha = clamp(1.15 - u, 0, 1);
    for (let j = 0; j < 34; j++) { const p = plan.pieces[j], ang = p.a + t * (1.2 + .6 * p.rr), rad = 5 + 25 * p.f, x = -1 + Math.cos(ang) * rad * 1.15, y = (yl + 46) / 2 + 2 + Math.sin(ang) * rad * .6; if (y < yl + 2) continue; const r = lerp(3.3, .7, u) * (.7 + .3 * p.rr); c.fillStyle = p.c; c.strokeStyle = 'rgba(0,0,0,.18)'; c.lineWidth = .4; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); c.stroke(); }
    c.globalAlpha = 1;
    for (let j = 0; j < 7; j++) { const ph = (t * .5 + j / 7) % 1, x = -20 + j * 9, y0 = -42 + Math.abs(j - 4) * 2.4; drop(c, x, lerp(y0, yl, ph * ph), 1.9, 'rgba(132,204,22,.95)'); }
    c.restore();
    stomachPath(c, t, 2.4); c.strokeStyle = '#fb7185'; c.lineWidth = 4; c.lineJoin = 'round'; c.stroke();
    c.restore();
    c.strokeStyle = 'rgba(159,18,57,.55)'; c.lineWidth = 2.5; c.lineCap = 'round';
    const a0 = t * 1.4; c.beginPath(); c.arc(214, 166, 34, a0, a0 + 1.9); c.stroke(); c.beginPath(); c.arc(214, 166, 34, a0 + Math.PI, a0 + Math.PI + 1.9); c.stroke();
    drop(c, 292, 50, 5, '#84cc16'); txt(c, '胃液（いえき）', 384, 50, { z: fz(11.5), b: 1, c: '#3f6212', a: 'right' });
    txt(c, '食道から ↓', 150, 48, { z: fz(11.5), b: 1, a: 'right', c: '#9f1239' });
    if (u > .85) { for (let j = 0; j < 4; j++) { const x = 108 - ((t * 60 + j * 24) % 96); c.fillStyle = mix3(plan.mash, CHYME, 1); c.strokeStyle = 'rgba(120,80,10,.4)'; c.lineWidth = 1; c.beginPath(); c.arc(x, 196, 7, 0, TAU); c.fill(); c.stroke(); } }
    txt(c, '← 小腸へ', 18, 218, { z: fz(11.5), b: 1, c: u > .85 ? '#9f1239' : '#94a3b8' });
    txt(c, u < .4 ? 'こねこね' : u < .85 ? 'ドロドロ' : '少しずつ小腸へ', 378, 214, { z: fz(13), b: 1, a: 'right', c: '#9a3412' });
  }
  function absPos(p, u, t) {
    const fx = p.x + 30 * Math.min(u, p.tu) + Math.sin(t * 1.3 + p.ph) * 5, fy = p.y + Math.cos(t * 1.7 + p.ph) * 4;
    if (u < p.tu) return [fx, fy, 1, 0];
    const vi = clamp(Math.round((p.x + 30 * p.tu - 39) / 46), 0, 7), vx = 39 + 46 * vi, d = u - p.tu;
    if (d < .06) { const q = ease(d / .06); return [lerp(fx, vx, q), lerp(fy, 126, q), 1, 0]; }
    if (d < .11) { const q = (d - .06) / .05; return [vx + 5 * q, lerp(126, 210, q), 1, 1]; }
    const q = (d - .11) / .1; return [vx + 5 + q * 170, 210, clamp(1.2 - q, 0, 1), 1];
  }
  function sSI(c, t, u) {
    c.fillStyle = '#fffbeb'; c.fillRect(8, 32, 384, 198);
    c.globalAlpha = lerp(.7, .12, u); c.fillStyle = '#fcd34d'; c.fillRect(8, 32, 384, 166); c.globalAlpha = 1;
    c.fillStyle = '#fecdd3'; c.fillRect(8, 194, 384, 40);
    c.fillStyle = '#ef4444'; c.fillRect(8, 203, 384, 14);
    c.strokeStyle = 'rgba(255,255,255,.5)'; c.lineWidth = 2; c.setLineDash([8, 14]); c.lineDashOffset = -t * 44; c.beginPath(); c.moveTo(8, 210); c.lineTo(392, 210); c.stroke(); c.setLineDash([]);
    for (let i = 0; i < 8; i++) {
      c.save(); c.translate(39 + 46 * i, 196); c.transform(1, 0, Math.sin(t * 1.6 + i * .9) * .05, 1, 0, 0);
      c.fillStyle = '#fda4af'; c.strokeStyle = '#f43f5e'; c.lineWidth = 1.6; c.beginPath(); c.moveTo(-16, 3); c.lineTo(-16, -60); c.arc(0, -60, 16, Math.PI, 0); c.lineTo(16, 3); c.fill(); c.stroke();
      c.strokeStyle = '#ef4444'; c.lineWidth = 2.2; c.beginPath(); c.moveTo(-5, 9); c.lineTo(-5, -58); c.arc(0, -58, 5, Math.PI, 0); c.lineTo(5, 9); c.stroke(); c.restore();
    }
    plan.fib.forEach(p => { const x = p.x + 46 * u + Math.sin(t + p.ph) * 4, y = p.y + Math.cos(t * 1.2 + p.ph) * 4; c.save(); c.translate(x, y); c.rotate(p.a + Math.sin(t + p.ph) * .25); c.strokeStyle = '#15803d'; c.lineWidth = 2.8; c.lineCap = 'round'; c.beginPath(); c.moveTo(-10, 0); c.quadraticCurveTo(-5, -6, 0, 0); c.quadraticCurveTo(5, 6, 10, 0); c.stroke(); c.restore(); });
    plan.wat.forEach(p => { const q = absPos(p, u, t); if (q[2] <= 0) return; c.globalAlpha = q[2]; drop(c, q[0], q[1], q[3] ? 3 : 4.6, '#0ea5e9'); });
    plan.nut.forEach(p => { const q = absPos(p, u, t); if (q[2] <= 0) return; c.globalAlpha = q[2]; const r = q[3] ? 3.8 : 5; c.fillStyle = ['#f59e0b', '#ec4899', '#eab308'][p.ty]; c.strokeStyle = '#fff'; c.lineWidth = 1; if (p.ty === 1) rr(c, q[0] - r, q[1] - r, r * 2, r * 2, 1.6); else { c.beginPath(); c.arc(q[0], q[1], r, 0, TAU); } c.fill(); c.stroke(); });
    c.globalAlpha = 1;
    c.fillStyle = 'rgba(255,255,255,.9)'; rr(c, 13, 36, 374, 21, 10); c.fill();
    c.fillStyle = '#f59e0b'; c.beginPath(); c.arc(25, 46.5, 4.5, 0, TAU); c.fill(); c.fillStyle = '#ec4899'; rr(c, 32, 42.5, 8, 8, 1.5); c.fill(); txt(c, '栄養', 44, 47, { z: fz(11), b: 1 });
    drop(c, 92, 47.5, 4, '#0ea5e9'); txt(c, '水分', 100, 47, { z: fz(11), b: 1 });
    c.strokeStyle = '#15803d'; c.lineWidth = 2.6; c.beginPath(); c.moveTo(140, 47); c.quadraticCurveTo(144, 42, 148, 47); c.quadraticCurveTo(152, 52, 156, 47); c.stroke(); txt(c, '食物せんい（吸収されない）', 161, 47, { z: fz(11), b: 1 });
    txt(c, '柔毛（じゅうもう）', 384, 76, { z: fz(11.5), b: 1, a: 'right', c: '#9f1239', halo: 'rgba(255,255,255,.85)' });
    c.strokeStyle = '#9f1239'; c.lineWidth = 1.2; c.beginPath(); c.moveTo(366, 85); c.lineTo(362, 120); c.stroke();
    txt(c, '血管', 384, 210, { z: fz(11), b: 1, a: 'right', c: '#fff' });
  }
  function sLI(c, t, u) {
    c.fillStyle = '#f5f3ff'; c.fillRect(8, 32, 384, 198);
    const sc = plan.score, e = ease(u);
    c.fillStyle = '#c4b5fd'; c.strokeStyle = '#8b5cf6'; c.lineWidth = 2;
    c.beginPath(); c.moveTo(4, 28); for (let x = 4; x <= 396; x += 4) c.lineTo(x, 56 + 10 * Math.abs(Math.sin((x + t * 3) * Math.PI / 96))); c.lineTo(396, 28); c.closePath(); c.fill(); c.stroke();
    c.beginPath(); c.moveTo(4, 236); for (let x = 4; x <= 396; x += 4) c.lineTo(x, 204 - 10 * Math.abs(Math.sin((x + 30 + t * 3) * Math.PI / 96))); c.lineTo(396, 236); c.closePath(); c.fill(); c.stroke();
    const mw = lerp(470, lerp(196, 282, sc), e), mh = lerp(134, lerp(60, 86, sc), e), cx = 200 + Math.sin(t * .8) * 4, cy = 130;
    c.fillStyle = mix3([232, 200, 112], plan.brown, e); c.strokeStyle = mix3([190, 150, 60], plan.brownDk, e); c.lineWidth = 2.2;
    c.beginPath(); const N = 72, sq = lerp(2.3, 3.2, e);
    for (let j = 0; j <= N; j++) { const a = j / N * TAU, ca = Math.cos(a), sa = Math.sin(a); const x = cx + Math.sign(ca) * Math.pow(Math.abs(ca), 2 / sq) * mw / 2, y = cy + Math.sign(sa) * Math.pow(Math.abs(sa), 2 / sq) * mh / 2 + Math.sin(a * 7 + t * 3) * 4.5 * (1 - e) + Math.sin(a * 5) * 3.5 * e * (1 - sc); if (j) c.lineTo(x, y); else c.moveTo(x, y); }
    c.closePath(); c.fill(); c.stroke();
    c.fillStyle = 'rgba(255,255,255,' + (.22 * (1 - e) + .08) + ')'; c.beginPath(); c.ellipse(cx - mw * .14, cy - mh * .22, mw * .26, mh * .12, 0, 0, TAU); c.fill();
    plan.fib.forEach(p => { const x = cx + (p.x / 350 - .5) * Math.min(mw, 360) * .78, y = cy + ((p.y - 62) / 46 - .5) * mh * .55; c.save(); c.translate(x, y); c.rotate(p.a); c.strokeStyle = 'rgba(21,128,61,.85)'; c.lineWidth = 2.6; c.lineCap = 'round'; c.beginPath(); c.moveTo(-9, 0); c.quadraticCurveTo(-4, -5, 0, 0); c.quadraticCurveTo(4, 5, 9, 0); c.stroke(); c.restore(); });
    if (sc < .42 && e > .55) { c.strokeStyle = mix3(plan.brownDk, [0, 0, 0], .2); c.lineWidth = 1.8; c.globalAlpha = (e - .55) / .45; [[-.25, -.1], [.05, .15], [.28, -.12], [-.05, -.2]].forEach((q, j) => { const x = cx + q[0] * mw, y = cy + q[1] * mh; c.beginPath(); c.moveTo(x - 5, y - 6); c.lineTo(x + 1, y); c.lineTo(x - 3, y + 7); c.stroke(); }); c.globalAlpha = 1; }
    const nd = Math.round(lerp(9, 4, sc));
    if (!trip.done) for (let j = 0; j < nd; j++) { const ph = (t * .42 + j / nd) % 1, up = j % 2, x = cx + (((j * 37) % 100) / 100 - .5) * Math.min(mw, 360) * .8, y0 = cy + (up ? -1 : 1) * mh / 2, y1 = up ? 62 : 198; c.globalAlpha = clamp(1.25 - ph * 1.2, 0, 1) * clamp(1.4 - u, .25, 1); drop(c, x, lerp(y0, y1, ease(ph)), 4.8, '#0ea5e9'); }
    c.globalAlpha = 1;
    plan.bac.forEach((p, j) => {
      const x = p.x + Math.sin(t * .7 + p.ph) * 9, y = p.y + Math.cos(t * .9 + p.ph) * 4;
      if (j % 4 === 0) { const by = (t * 14 + j * 13) % 26; c.strokeStyle = 'rgba(100,116,139,' + (1 - by / 26) * .8 + ')'; c.lineWidth = 1.2; c.beginPath(); c.arc(x + 6, y - 8 - by, 2.6, 0, TAU); c.stroke(); }
      c.save(); c.translate(x, y); c.rotate(Math.sin(t * 2 + p.ph) * .35);
      c.strokeStyle = p.c; c.lineWidth = 1.5; c.beginPath(); c.moveTo(-p.l / 2, 0); for (let q = 0; q <= 10; q++) c.lineTo(-p.l / 2 - q, Math.sin(q * 1.1 + t * 9 + p.ph) * 2.2); c.stroke();
      c.fillStyle = p.c; c.strokeStyle = 'rgba(0,0,0,.28)'; c.lineWidth = 1; rr(c, -p.l / 2, -5, p.l, 10, 5); c.fill(); c.stroke();
      c.fillStyle = '#fff'; c.beginPath(); c.arc(p.l * .12, -1, 2.3, 0, TAU); c.arc(p.l * .34, -1, 2.3, 0, TAU); c.fill(); c.fillStyle = '#111'; c.beginPath(); c.arc(p.l * .14, -1, 1.1, 0, TAU); c.arc(p.l * .36, -1, 1.1, 0, TAU); c.fill();
      c.restore();
    });
    txt(c, '↑ 水分がかべへ', 18, 44, { z: fz(11.5), b: 1, c: '#4c1d95' }); txt(c, '腸内細菌', 382, 44, { z: fz(11.5), b: 1, a: 'right', c: '#4c1d95' }); { const b0 = plan.bac.filter(p => p.y < 100).sort((a, b) => b.x - a.x)[0]; if (b0) { c.strokeStyle = '#4c1d95'; c.lineWidth = 1.2; c.beginPath(); c.moveTo(356, 52); c.lineTo(b0.x + Math.sin(t * .7 + b0.ph) * 9, b0.y - 7); c.stroke(); } }
    txt(c, e < .35 ? 'まだドロドロ' : e < .75 ? '固まってきた' : LV[plan.level].n + 'に', 382, 218, { z: fz(12.5), b: 1, a: 'right', c: '#4c1d95' });
  }
  function sOut(c, t, u) {
    const lv = plan.level; c.fillStyle = '#eff6ff'; c.fillRect(8, 32, 384, 198);
    c.fillStyle = '#dbeafe'; c.fillRect(8, 196, 384, 40);
    c.fillStyle = '#e2e8f0'; c.strokeStyle = '#cbd5e1'; c.lineWidth = 3; rr(c, 92, 40, 216, 96, 12); c.fill(); c.stroke();
    c.fillStyle = '#f8fafc'; rr(c, 116, 52, 168, 130, 46); c.fill(); c.stroke();
    c.fillStyle = '#cbd5e1'; rr(c, 276, 30, 22, 12, 4); c.fill();
    c.fillStyle = '#f8fafc';
    c.beginPath(); c.moveTo(74, 168); c.bezierCurveTo(84, 236, 130, 246, 200, 246); c.bezierCurveTo(270, 246, 316, 236, 326, 168); c.closePath(); c.fill(); c.stroke();
    c.fillStyle = '#fff'; c.beginPath(); c.ellipse(200, 168, 128, 34, 0, 0, TAU); c.fill(); c.stroke();
    c.fillStyle = '#bae6fd'; c.strokeStyle = '#7dd3fc'; c.lineWidth = 2; c.beginPath(); c.ellipse(200, 172, 100, 24, 0, 0, TAU); c.fill(); c.stroke();
    const land = trip.done ? 1 : clamp(u / .72, 0, 1), y = lerp(8, 160, land * land);
    if (land >= 1) { const ph = (t * .7) % 1; c.strokeStyle = 'rgba(255,255,255,' + (1 - ph) + ')'; c.lineWidth = 2; c.beginPath(); c.ellipse(200, 174, 46 + 44 * ph, 10 + 10 * ph, 0, 0, TAU); c.stroke(); }
    drawPoop(c, lv, 200, y + (land >= 1 ? Math.sin(t * 2.4) * 1.5 : 0), 1.3, true);
    if (land >= 1) { [[40, 150, 0], [356, 150, 1.3], [66, 196, 2.2], [340, 200, 3.1], [150, 120, 4], [252, 112, 5]].forEach(q => star(c, q[0], q[1], 7 + 4 * Math.sin(t * 4 + q[2]), '#facc15')); txt(c, LV[lv].sfx, 200, 100, { z: fz(18), b: 1, a: 'center', c: '#1d4ed8', halo: '#fff' }); }
    else if (lv === 1) txt(c, 'うーん…（出にくい）', 200, 214, { z: fz(12.5), b: 1, a: 'center', c: '#1e3a8a', halo: '#fff' });
  }
  function drawLens(c, t) {
    const k = trip.done ? 'out' : STG[trip.i].k;
    c.fillStyle = '#fff'; c.strokeStyle = '#e2e8f0'; c.lineWidth = 1.5; rr(c, 0, 0, 400, 270, 14); c.fill(); c.stroke();
    txt(c, '🔍 いま：' + (trip.done ? 'ゴール！' : k === 'out' ? 'こう門（出口）' : STG[trip.i].n + 'の中'), 12, 17, { z: fz(14), b: 1, c: '#000' });
    txt(c, '体の中で ' + tf(hours()), 388, 17, { z: fz(12), b: 1, a: 'right', c: '#b45309' });
    c.save(); rr(c, 8, 32, 384, 198, 10); c.clip();
    ({ mouth: sMouth, eso: sEso, stomach: sStomach, si: sSI, li: sLI, out: sOut })[k](c, t, trip.u);
    c.restore();
    c.strokeStyle = '#e2e8f0'; c.lineWidth = 1.5; rr(c, 8, 32, 384, 198, 10); c.stroke();
    txt(c, trip.done ? LV[plan.level].cap : CAP[k], 200, 251, { z: fz(12.5), b: 1, a: 'center', c: '#334155' });
  }
  function drawStrip(c) {
    const a = lay.strip; c.setTransform(dpr, 0, 0, dpr, a.x * dpr, a.y * dpr);
    const n = STG.length, x0 = 24, x1 = a.w - 24, y = lay.wide ? a.h * .3 : 12, X = j => x0 + (x1 - x0) * j / (n - 1);
    const px = trip.done ? X(n - 1) : lerp(X(trip.i), X(Math.min(n - 1, trip.i + 1)), trip.u);
    c.lineCap = 'round'; c.lineWidth = 5; c.strokeStyle = '#e7e0cf'; c.beginPath(); c.moveTo(x0, y); c.lineTo(x1, y); c.stroke();
    c.strokeStyle = '#f59e0b'; c.beginPath(); c.moveTo(x0, y); c.lineTo(px, y); c.stroke();
    for (let j = 0; j < n; j++) {
      const cur = !trip.done && j === trip.i, past = trip.done || j < trip.i;
      c.fillStyle = cur || past ? '#f59e0b' : '#d6d0c0'; c.beginPath(); c.arc(X(j), y, cur ? 8 : 6, 0, TAU); c.fill();
      if (cur) { c.fillStyle = '#fff'; c.beginPath(); c.arc(X(j), y, 3.5, 0, TAU); c.fill(); }
      txt(c, STG[j].n, X(j), y + 18, { z: 11, b: cur, a: 'center', c: cur ? '#b45309' : '#475569' });
      if (lay.wide) txt(c, STG[j].tm, X(j), y + 34, { z: 10.5, a: 'center', c: '#64748b' });
    }
    if (lay.wide) txt(c, '↑ それぞれの場所にいる時間のめやす（人や食べものでちがいます）', a.w / 2, y + 54, { z: 10.5, a: 'center', c: '#64748b' });
  }

  // ---------- 結果の図（中身の帯グラフ・かたさの段階） ----------
  function drawResult() {
    const w = rc.clientWidth || 340, wide = w >= 560, h = wide ? 236 : 420;
    if (rc.style.height !== h + 'px') rc.style.height = h + 'px';
    const W = Math.round(w * dpr), Hh = Math.round(h * dpr); if (rc.width !== W || rc.height !== Hh) { rc.width = W; rc.height = Hh; }
    const c = rx; c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, w, h);
    const on = trip.done, bw = wide ? w / 2 - 26 : w - 12;
    c.globalAlpha = on ? 1 : .32;
    // 帯グラフ
    { const x = 6, y = 4, Wp = on ? plan.stoolW : 75, ww = bw * Wp / 100, f = plan.f.fiber;
      txt(c, 'うんちの中身（めやす）', x, y + 10, { z: 14, b: 1 });
      c.fillStyle = '#0ea5e9'; rr(c, x, y + 28, bw, 36, 8); c.fill(); c.save(); rr(c, x, y + 28, bw, 36, 8); c.clip(); c.fillStyle = '#92400e'; c.fillRect(x + ww, y + 28, bw - ww, 36); c.restore();
      txt(c, on ? '水分 およそ' + Math.round(Wp) + '%' : '水分 ？%', x + ww / 2, y + 46, { z: 13.5, b: 1, a: 'center', c: '#fff' });
      txt(c, 'のこり', x + ww + (bw - ww) / 2, y + 46, { z: 11, b: 1, a: 'center', c: '#fff' });
      c.fillStyle = 'rgba(146,64,14,.13)'; c.beginPath(); c.moveTo(x + ww, y + 64); c.lineTo(x + bw, y + 64); c.lineTo(x + bw, y + 96); c.lineTo(x, y + 96); c.closePath(); c.fill();
      txt(c, '「のこり」を大きくして見ると…', x + 4, y + 82, { z: 11, c: '#78350f' });
      const seg = [[.25 + .3 * f, '#65a30d', '残りかす'], [.38, '#7c3aed', '腸内細菌'], [.22, '#db2777', '細胞など']], tot = seg.reduce((s, q) => s + q[0], 0); let sx = x;
      c.save(); rr(c, x, y + 96, bw, 34, 8); c.clip(); seg.forEach(q => { const sw = bw * q[0] / tot; c.fillStyle = q[1]; c.fillRect(sx, y + 96, sw + 1, 34); txt(c, q[2], sx + sw / 2, y + 113, { z: 11.5, b: 1, a: 'center', c: '#fff' }); sx += sw; }); c.restore();
      const lg = [['#65a30d', '食べものの残りかす（食物せんいなど）'], ['#7c3aed', '腸内細菌（生きているものも、死んだものも）'], ['#db2777', 'はがれた腸のかべの細胞など']];
      lg.forEach((q, j) => { c.fillStyle = q[0]; rr(c, x + 2, y + 140 + j * 18, 10, 10, 2); c.fill(); txt(c, q[1], x + 17, y + 145.5 + j * 18, { z: 11.5 }); });
      txt(c, '※「のこり」の3つの広さはイメージです（人や食事でちがいます）', x + 2, y + 201, { z: 10.5, c: '#64748b' });
    }
    // かたさの段階
    { const x = wide ? w / 2 + 14 : 6, y = wide ? 4 : 222, sw = bw / 5;
      txt(c, 'うんちのかたさ' + (on ? '　今回：' + LV[plan.level].n : ''), x, y + 10, { z: 14, b: 1 });
      for (let l = 1; l <= 5; l++) {
        const cx = x + sw * (l - .5), cur = on && l === plan.level;
        if (cur) { c.fillStyle = '#fef3c7'; c.strokeStyle = '#f59e0b'; c.lineWidth = 2; rr(c, cx - sw / 2 + 2, y + 26, sw - 4, 112, 10); c.fill(); c.stroke(); }
        drawPoop(c, l, cx, y + 68, Math.min(.95, sw / 98), cur);
        txt(c, LV[l].n, cx, y + 108, { z: 11.5, b: 1, a: 'center', c: cur ? '#b45309' : '#334155' });
        if (l === 3) txt(c, 'ちょうどよい', cx, y + 125, { z: 10.5, b: 1, a: 'center', c: '#15803d' });
        if (cur) { c.fillStyle = '#f59e0b'; rr(c, cx - 17, y + 20, 34, 16, 8); c.fill(); txt(c, '今回', cx, y + 28.5, { z: 10.5, b: 1, a: 'center', c: '#fff' }); }
      }
      arrow(c, x + bw / 2 - 30, y + 156, x + 8, y + 156, '#94a3b8', 2); arrow(c, x + bw / 2 + 30, y + 156, x + bw - 8, y + 156, '#94a3b8', 2);
      txt(c, 'かたい・出にくい', x + 4, y + 174, { z: 11, b: 1, c: '#475569' }); txt(c, 'ゆるい（水分が多い）', x + bw - 4, y + 174, { z: 11, b: 1, a: 'right', c: '#475569' });
    }
    c.globalAlpha = 1;
    if (!on) { c.fillStyle = 'rgba(255,255,255,.55)'; c.fillRect(0, 0, w, h); const yy = wide ? h / 2 : 110; c.fillStyle = 'rgba(15,23,42,.82)'; rr(c, w / 2 - 138, yy - 17, 276, 34, 17); c.fill(); txt(c, '旅が終わると、ここに結果が出ます', w / 2, yy, { z: 13, b: 1, a: 'center', c: '#fff' }); }
    resDirty = false; drawResult.w = w;
  }

  // ---------- 全体を描く ----------
  function draw() {
    size(); const c = ctx; c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = '#fffbeb'; c.fillRect(0, 0, cv.width, cv.height);
    area(lay.body); drawBody(c, animT);
    c.setTransform(dpr, 0, 0, dpr, 0, 0); c.fillStyle = '#000'; c.font = '800 12px ' + FONT; c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillText(plan.f.e + ' ' + plan.f.n, 10, 16); c.fillText('💧 水：' + WATER[st.water], 10, 34);
    area(lay.lens); drawLens(c, animT);
    drawStrip(c);
    if (resDirty || drawResult.w !== (rc.clientWidth || 340)) drawResult();
    ui();
  }

  // ---------- 数字とひとこと ----------
  let lastUI = 0;
  function ui(force) {
    const now = performance.now(); if (!force && now - lastUI < 150) return; lastUI = now;
    $('unT').textContent = tf(hours());
    $('unPlace').textContent = trip.done ? 'ゴール' : STG[trip.i].n;
    $('unNut').textContent = 'およそ' + Math.round(nutrient()) + '%';
    $('unWat').textContent = 'およそ' + Math.round(waterAbs()) + '%';
    const sw = stoolWater(); $('unSW').textContent = sw == null ? '—' : 'およそ' + Math.round(sw) + '%';
    let note = trip.done ? ['', '🪨', '🌰', '🍌', '☁️'][plan.level] + ' ' + LV[plan.level].msg : NOTES[STG[trip.i].k];
    if (!trip.done && STG[trip.i].k === 'stomach' && st.food === 'meat') note += '肉やあぶらの多いものは、胃に長くとどまります。';
    if (paused && !trip.done) note = '⏸ 止まっています。「▶ 動かす」か、図をタップすると動きます。';
    if ($('unNote').textContent !== note) $('unNote').textContent = note;
  }
  function flash(s) { const el = $('unMsg'); el.textContent = s; el.classList.add('show'); clearTimeout(flash.t); flash.t = setTimeout(() => el.classList.remove('show'), 2200); }
  function sync() {
    document.querySelectorAll('#unFood button').forEach(b => b.classList.toggle('on', b.dataset.v === st.food));
    document.querySelectorAll('#unWater button').forEach(b => b.classList.toggle('on', +b.dataset.v === st.water));
    document.querySelectorAll('#unSpeed button').forEach(b => b.classList.toggle('on', +b.dataset.v === st.speed));
    $('unPause').textContent = paused ? '▶ 動かす' : '⏸ 止める'; $('unPause').classList.toggle('on', paused);
  }
  function resText() { return plan.f.n + '・水' + WATER[st.water] + ' → ' + LV[plan.level].n + '（出るまで およそ' + tf(plan.hrs.reduce((a, b) => a + b, 0)) + '）'; }
  function finish() {
    recs.unshift(plan.f.e + ' ' + resText()); recs = recs.slice(0, 6);
    $('unRec').innerHTML = recs.map(r => '<li>' + r + '</li>').join('');
    $('unRes').textContent = '今回は「' + LV[plan.level].n + '」のうんちでした。口から出るまで、このシミュレーターではおよそ' + tf(plan.hrs.reduce((a, b) => a + b, 0)) + '。うんちの水分のめやすは、およそ' + Math.round(plan.stoolW) + '%です。';
    resDirty = true; flash('うんちが出ました！ ' + LV[plan.level].n);
  }
  function eat(quiet) {
    eatN++; plan = mkPlan(); trip = { i: 0, u: 0, done: false, on: true }; parts = []; paused = false; resDirty = true;
    $('unRes').textContent = '旅が終わると、ここに結果が出ます。'; sync(); if (!quiet) flash(plan.f.e + ' ' + plan.f.n + 'を食べました（水：' + WATER[st.water] + '）');
  }

  // ---------- 時間を進める ----------
  function tick(dt) {
    animT += dt;
    if (trip.on && !trip.done && !paused) {
      let rem = dt * st.speed;
      while (rem > 0 && !trip.done) {
        const d = durOf(trip.i), left = (1 - trip.u) * d;
        if (rem < left) { trip.u += rem / d; rem = 0; }
        else { rem -= left; if (trip.i >= STG.length - 1) { trip.u = 1; trip.done = true; finish(); } else { trip.i++; trip.u = 0; } }
      }
      const k = STG[trip.i].k;
      if (!trip.done && (k === 'si' || k === 'li')) {
        tick.acc = (tick.acc || 0) + dt * (k === 'si' ? 16 : 9);
        while (tick.acc >= 1) { tick.acc -= 1; const p = bolusPos(), a = Math.random() * TAU, v = 13 + Math.random() * 12, ty = k === 'li' ? 1 : (Math.random() < .3 ? 1 : 0); parts.push({ x: p.x - (p.ny || 0) * 0 + Math.cos(a) * 4, y: p.y + Math.sin(a) * 4, vx: Math.cos(a) * v, vy: Math.sin(a) * v, life: 1, max: 1, ty }); }
      }
    }
    parts.forEach(p => { p.x += p.vx * dt; p.y += p.vy * dt; p.life -= dt; }); parts = parts.filter(p => p.life > 0);
  }
  let tPrev = performance.now();
  function loop(now) { const dt = Math.min(.1, (now - tPrev) / 1000); tPrev = now; tick(dt); draw(); requestAnimationFrame(loop); }

  // ---------- 操作 ----------
  $('unFood').innerHTML = Object.keys(FOODS).map(k => '<button type="button" data-v="' + k + '">' + FOODS[k].e + ' ' + FOODS[k].n + (k === 'veg' ? '（食物せんいが多い）' : '') + '</button>').join('');
  $('unWater').innerHTML = WATER.map((n, i) => '<button type="button" data-v="' + i + '">' + ['🥛', '🥛🥛', '🥛🥛🥛'][i] + ' ' + n + '</button>').join('');
  $('unFood').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; auto = false; st.food = b.dataset.v; eat(); });
  $('unWater').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; auto = false; st.water = +b.dataset.v; eat(); });
  $('unSpeed').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; auto = false; st.speed = +b.dataset.v; paused = false; sync(); });
  $('unPause').addEventListener('click', () => { auto = false; if (trip.done) { flash('旅は終わりました。「食べる」で、もう一度始められます'); return; } paused = !paused; sync(); ui(true); });
  cv.addEventListener('click', () => { auto = false; if (trip.done) { eat(); return; } paused = !paused; sync(); ui(true); flash(paused ? '⏸ 止めました（もう一度タップで動きます）' : '▶ 動かします'); });
  $('unEat').addEventListener('click', () => { auto = false; eat(); $('unWrap').scrollIntoView({ behavior: 'smooth', block: 'nearest' }); });
  function skip() { paused = false; let n = 0; const sp = st.speed; st.speed = 8; while (!trip.done && n < 3000) { tick(.1); n++; } st.speed = sp; sync(); ui(true); }
  $('unSkip').addEventListener('click', () => { auto = false; if (trip.done) { flash('もう結果が出ています。「食べる」で、もう一度始められます'); return; } skip(); });

  // ---------- シェア ----------
  function shareText() { return trip.done ? '食べものの旅シミュレーターで「' + plan.f.n + '・水' + WATER[st.water] + '」をためしたら、およそ' + tf(plan.hrs.reduce((a, b) => a + b, 0)) + 'で「' + LV[plan.level].n + '」のうんちになりました。' : '食べものが口から胃・小腸・大腸を通って、うんちになるまでを見られるシミュレーター。'; }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flash('コピーしました'); } catch (e) { flash('コピーできませんでした'); } });

  // ---------- はじめる（開いたら自動で1回食べる） ----------
  eat(true); sync();
  window.addEventListener('resize', () => { resDirty = true; });
  requestAnimationFrame(loop);
  window.__t = {
    step(sec) { const n = Math.max(1, Math.ceil(sec / .05)); for (let i = 0; i < n; i++) tick(sec / n); draw(); ui(true); },
    set(o) { o = o || {}; if (o.food != null && FOODS[o.food]) st.food = o.food; if (o.water != null) st.water = clamp(Math.round(+o.water) || 0, 0, 2); if (o.speed != null) st.speed = +o.speed || 1; sync(); },
    eat() { auto = false; eat(true); draw(); ui(true); },
    skip,
    get s() {
      const h = hours(), nu = nutrient(), wa = waterAbs(), sw = stoolWater(), p = trip.done ? { x: 0, y: 0 } : bolusPos();
      const nums = [h, nu, wa, plan.score, plan.stoolW, trip.u, p.x, p.y].concat(sw == null ? [] : [sw]);
      return { place: trip.done ? 'ゴール' : STG[trip.i].n, stage: STG[trip.i].k, u: trip.u, hours: h, nutrient: nu, water: wa, stoolWater: sw, done: trip.done, hardness: plan.level, hardnessName: LV[plan.level].n, food: st.food, waterLevel: st.water, speed: st.speed, paused, auto, parts: parts.length, nan: nums.some(v => !Number.isFinite(v)) };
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
    <p class="un-note" style="font-weight:400">{esc(NOTE)}</p>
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
