# -*- coding: utf-8 -*-
"""はかりシミュレーター（上皿てんびん・ばねばかり・台ばかり）（2026-12-02・リクエスト「はかり」）
   sims/hakari-tenbin/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_hakari_tenbin.py"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "hakari-tenbin"
NAME = "はかりシミュレーター"
CAT = "あそぶ・実験"
TITLE = "はかりシミュレーター｜上皿てんびん・ばねばかり・台ばかりで重さをはかる（分銅・風袋引き・月での重さ）｜シミュラボ"
DESC = ("上皿てんびん・ばねばかり・台ばかりの3つのはかりで、りんごやえんぴつ、なぞの箱の重さをはかるシミュレーター。"
        "分銅をのせたり下ろしたりしてつり合わせる、入れ物の重さを引く「0にする」、月に持っていくと目もりがどう変わるか（重さと質量のちがい）をためせます。")
OG_T = "はかりシミュレーター（上皿てんびん・ばねばかり・台ばかり）"
OG_D = "分銅をのせてつり合わせる。ばねののびではかる。月に持っていくと、てんびんだけはつり合ったまま。"
H1 = "はかりシミュレーター<br>上皿てんびん・ばねばかり・台ばかりで重さをはかる"
LEAD = ("上皿てんびん・ばねばかり・台ばかりの3つのはかりで、りんごやえんぴつの重さをはかってみましょう。"
        "分銅（ふんどう：重さが決まっているおもり）をのせたり下ろしたりしてつり合わせたり、月に持っていくと目もりがどう変わるかをたしかめたりできます。")
NOTE = "💌 このシミュレーターは、リクエスト「はかり」から作りました。物の重さは、このシミュレーターの中での値です。"

FAQ = [
    ("分銅は、どんな順番でのせるとよいですか？", "重い分銅から順にのせます。分銅のほうが重くなったら、その分銅を下ろして、次に軽い分銅にかえます。物のほうがまだ重ければ、その分銅はのせたまま、次に軽い分銅を足します。これをくり返すと、少ない回数でつり合わせることができます。"),
    ("針が止まるまで、待たないといけませんか？", "待たなくてもだいじょうぶです。針が目もりのまん中から左右に同じはばでふれていれば、つり合っています。このシミュレーターでは、ゆれが小さくなったところで「つり合いました」と表示します。"),
    ("月に行くと、体重は軽くなりますか？", "ばねを使った体重計にのると、目もりは地球の約6分の1になります。月が物を引く力（重力）が、地球の約6分の1だからです。ただし、体そのものの量（質量）がへったわけではありません。上皿てんびんで分銅とくらべると、月でも地球と同じ結果になります。"),
    ("「0にする」（風袋引き）とは何ですか？", "入れ物をのせたまま表示を0にもどすことです。風袋（ふうたい）は、入れ物やふくろのことです。0にしてから中身を入れると、中身だけの重さが分かります。料理で、ボウルに入れた小麦粉や水をはかるときによく使います。"),
]
REL = [("teko-tsuriai", "⚖️", "てこのつり合いシミュレーター"), ("mono-omosa", "🧱", "物と重さのシミュレーター（形をかえる・同じ大きさでくらべる）"), ("bane-nobi", "🌀", "ばねののびと力のシミュレーター（フックの法則・重さと質量）")]

ARTICLE = """
<h2>はかりの種類としくみ</h2>
<p>重さをはかる道具には、大きく分けて2つのしくみがあります。</p>
<ul>
<li><b>つり合いでくらべる（上皿てんびん）</b>：重さが分かっている分銅（ふんどう）と、はかりたい物を、左右の皿にのせてくらべます。うでが水平になってつり合ったとき、物の重さは分銅の合計と同じです。</li>
<li><b>ばねののびではかる（ばねばかり・台ばかり）</b>：ばねは、引く力が2倍になると、のびも2倍になります（のびが力に比例する。フックの法則）。この性質を使って、ばねののびを目もりに直しています。台ばかりの中にも、ばねが入っているものが多くあります。</li>
</ul>
<p>このシミュレーターのばねばかりは、10gで1cmのびるばねです。20gなら2cm、100gなら10cmのびます。いろいろな物をつるして、のびと目もりをくらべてみましょう。</p>

<h2>上皿てんびんの使い方</h2>
<ul>
<li><b>水平な所に置く</b>：かたむいた台の上では、正しくはかれません。何ものせないときに、針が目もりのまん中で左右に同じはばでふれるように、調節ねじで合わせます。</li>
<li><b>はかりたい物を一方の皿に、分銅をもう一方の皿に</b>のせます。どちらの皿に何をのせるかは、きき手や、はかる目的によって説明がちがうことがあります。学校では、教科書や先生の説明にしたがってください。</li>
<li><b>分銅はピンセットで持つ</b>：手でさわると、よごれやさびがついて、分銅の重さが変わってしまうからです（このシミュレーターでは、タップやドラッグで動かします）。</li>
<li><b>重い分銅からのせる</b>：重すぎたら下ろして、次に軽い分銅にかえます。軽い分銅から足していくより、ずっと少ない回数ですみます。</li>
<li><b>針の動きを見る</b>：針が左右に同じはばでふれていれば、つり合っています。止まるまで待たなくてもかまいません。</li>
</ul>

<h2>同じ重さとは？</h2>
<p>ねんどを丸めても、平たくのばしても、いくつかに分けても、ぜんぶ合わせた重さは変わりません。<b>物は、形を変えても重さは変わらない</b>からです。「🟤 ねんど」をえらんで「形を変える」をおし、はかりの表示が変わらないことをたしかめてみましょう。</p>
<p>いっぽう、同じ大きさ（体積）でも、物の種類がちがうと重さはちがいます。同じ大きさの鉄と木では、鉄のほうがずっと重くなります。</p>

<h2>月では重さが変わる？（重さと質量）</h2>
<p>月が物を引く力（重力）は、地球の約6分の1です。「🌙 月に持っていく」をおすと、3つのはかりで結果がちがいます。</p>
<ul>
<li><b>ばねばかり・台ばかり</b>：目もりは約6分の1になります。物が下に引かれる力が小さくなり、ばねののびも小さくなるからです。</li>
<li><b>上皿てんびん</b>：つり合ったままです。はかりたい物も分銅も、同じように軽くなるからです。</li>
</ul>
<p>理科では、物が下に引かれる力の大きさを<b>重さ</b>、場所が変わっても変わらない物そのものの量を<b>質量（しつりょう）</b>とよんで区別します。ばねばかりは重さを、上皿てんびんは質量をはかる道具です。重さ（力）の単位はニュートン（N）で、地球の上では、質量100gの物にはたらく重力がおよそ1Nです。</p>

<h2>くらしの中のはかり</h2>
<p>はかりは、身の回りのいろいろな所で使われています。料理で材料をはかるキッチンスケール、体重計、手紙や荷物の重さで料金を決める郵便局のはかり、お店で肉や野菜を量り売りするときのはかりなどです。お店のように、重さでお金のやりとりをする所のはかりは、正しくはかれるかどうかの検査を受けるきまりがあります。</p>
<p>このシミュレーターは、はかりのしくみを知るために、動きを単純にしたものです。物の重さは、このシミュレーターの中での値で、本物の重さとはちがうことがあります。</p>
"""

REFS = [
    "文部科学省「小学校学習指導要領（平成29年告示）解説 理科編」（第3学年「物と重さ」、第6学年「てこの規則性」）",
    "文部科学省「中学校学習指導要領（平成29年告示）解説 理科編」（第1分野「力の働き」：ばねののびと力、重さと質量のちがい）",
    "NASA「Moon Fact Sheet」（月の表面の重力は約1.62 m/s²、地球は約9.80 m/s²）",
]

STAGE = r"""
<style>
.hk-tabs{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-bottom:10px}
.hk-tabs button{border:1.5px solid var(--line);background:#fff;border-radius:12px;padding:9px 4px;font:inherit;font-size:14px;font-weight:800;cursor:pointer;color:var(--ink);line-height:1.35}
.hk-tabs button i{display:block;font-style:normal;font-size:20px;line-height:1.2}
.hk-tabs button.on{background:#1d4ed8;border-color:#1d4ed8;color:#fff}
.hk-items{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px}
.hk-items button,.hk-ctrl button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 12px;font:inherit;font-size:13.5px;font-weight:800;cursor:pointer;color:var(--ink)}
.hk-items button.on{background:#fef3c7;border-color:#f59e0b}
#hkWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid var(--line);background:#eaf4ff}
#hk{display:block;width:100%;aspect-ratio:4/3;-webkit-user-select:none;user-select:none;-webkit-tap-highlight-color:transparent}
.hk-demo{position:absolute;left:50%;top:13%;transform:translateX(-50%);white-space:nowrap;background:rgba(15,23,42,.8);color:#fff;font-size:11.5px;font-weight:800;border-radius:999px;padding:5px 12px;pointer-events:none}
.hk-ctrl{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-top:10px}
.hk-ctrl button.hk-moon.on{background:#1e1b4b;border-color:#1e1b4b;color:#fff}
.hk-ctrl button.hk-main{background:#1d4ed8;border-color:#1d4ed8;color:#fff}
.hk-ctrl button[hidden]{display:none}
.hk-note{font-size:13.5px;color:var(--ink);background:#eff6ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7}
.hk-sum{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:12px}
.hk-sum div{background:#eff6ff;border-radius:12px;padding:10px 4px;text-align:center}
.hk-sum b{display:block;font-size:20px;color:#1d4ed8;font-variant-numeric:tabular-nums;white-space:nowrap}
.hk-sum span{font-size:11.5px;color:var(--ink-2);font-weight:700}
.hk-sum div.ok{background:#ecfdf5}.hk-sum div.ok b{color:#047857}
.hk-hint{font-size:12.5px;color:var(--ink-2);margin:8px 0 0}
@media (max-width:640px){#hk{aspect-ratio:4/5}.hk-sum{grid-template-columns:repeat(2,1fr)}.hk-tabs button{font-size:12.5px;padding:8px 2px}.hk-items button,.hk-ctrl button{padding:7px 10px;font-size:13px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <div class="hk-tabs" id="hkTabs" role="tablist" aria-label="はかりの種類">
      <button type="button" data-m="tenbin" class="on"><i>⚖️</i>上皿てんびん</button>
      <button type="button" data-m="bane"><i>🌀</i>ばねばかり</button>
      <button type="button" data-m="dai"><i>🍳</i>台ばかり</button>
    </div>
    <div class="hk-items" id="hkItems" aria-label="はかる物"></div>
    <div id="hkWrap">
      <canvas id="hk" aria-label="はかりで物の重さをはかっている絵"></canvas>
      <div class="hk-demo" id="hkDemo">▶ 自動デモ中（さわると止まります）</div>
    </div>
    <div class="hk-ctrl">
      <button type="button" class="hk-moon" id="hkMoon" aria-pressed="false">🌙 月に持っていく</button>
      <button type="button" class="hk-main" id="hkTare" hidden>0にする（風袋引き）</button>
      <button type="button" id="hkWater" hidden>💧 水を入れる</button>
      <button type="button" id="hkClay" hidden>🟤 ねんどの形を変える</button>
      <button type="button" id="hkNewBox" hidden>🎁 新しいなぞの箱</button>
      <button type="button" id="hkClear">分銅をぜんぶ下ろす</button>
    </div>
    <p class="hk-note" id="hkMsg" aria-live="polite">みかんをのせます。</p>
    <div class="hk-sum">
      <div id="mShowBox"><b id="mShow">？</b><span id="mShowL">いまの表示</span></div>
      <div><b id="mSub">0g</b><span id="mSubL">分銅の合計</span></div>
      <div><b id="mOps">0回</b><span>操作の回数</span></div>
      <div><b id="mState">—</b><span id="mStateL">かたむき</span></div>
    </div>
    <p class="hk-hint">物の重さは、このシミュレーターの中での値です。分銅は、タップ（クリック）するか、ドラッグして皿にのせます。皿の上の分銅をタップすると、箱にもどります。</p>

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
  const cv = $('hk'), ctx = cv.getContext('2d');
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t;
  const G_MOON = 0.165, TMAX = 0.23, A_TILT = 0.0437, PXG = 1.2;
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  const ITEMS = [
    { id: 'mikan', e: '🍊', name: 'みかん', m: 92, w: 64, h: 52 },
    { id: 'apple', e: '🍎', name: 'りんご', m: 148, w: 78, h: 78 },
    { id: 'pencil', e: '✏️', name: 'えんぴつ', m: 6, w: 118, h: 12 },
    { id: 'eraser', e: '⬜', name: '消しゴム', m: 17, w: 58, h: 26 },
    { id: 'spoon', e: '🥄', name: 'スプーン', m: 24, w: 112, h: 16 },
    { id: 'clay', e: '🟤', name: 'ねんど', m: 60, w: 96, h: 56 },
    { id: 'cup', e: '🥛', name: 'コップの水', m: 55, w: 58, h: 80 },
    { id: 'box', e: '🎁', name: 'なぞの箱', m: 0, w: 80, h: 66 },
  ];
  const IT = {}; ITEMS.forEach(o => IT[o.id] = o);
  const WDEF = [100, 50, 20, 10, 10, 5, 2, 2, 1];
  const WS = { 100: [36, 50], 50: [30, 43], 20: [25, 35], 10: [21, 29], 5: [17, 24], 2: [14, 19], 1: [12, 16] };
  const S = { mode: 'tenbin', item: 'mikan', moon: false };
  let moonT = 0, time = 0, ops = 0, lastAdd = 0, celebT = 9;
  let th = 0, om = 0, balT = 0, balanced = false, swA = 0, swB = 0, rated = '';
  let xs = 0, vs = 0, loadM = 0, loadRate = 100;
  let rk = 0, vk = 0, tare = 0, tareV = 0;
  let boxMass = 73, fillT = 1, fillV = 1, clayShape = 0, pop = 0;
  const drop = { y: -130, v: 0, landed: false, sq: 0, age: 0 };
  const weights = WDEF.map((g, i) => ({ g, i, loc: 'box', x: 0, y: 0, rx: 0, tx: 0, fx: 0, fy: 0, ft: 0, fd: .42, dest: 'box', sq: 0 }));
  const parts = [];
  const STARS = Array.from({ length: 70 }, (_, i) => [(i * 0.6180339) % 1, (i * 0.7548776) % 1, .6 + (i * 7 % 5) * .28, i * 1.7]);
  const demo = { on: true, t: 0, i: 0, touched: false };
  const DEMO = [[1.7, 'add', 100], [2.3, 'rem', 100], [1.2, 'add', 50], [1.6, 'add', 20], [1.6, 'add', 10], [1.6, 'add', 10], [1.7, 'add', 5], [2.3, 'rem', 5], [1.2, 'add', 2]];
  let drag = null, SC = 1, VW = 760, VH = 570, narrow = false, K = 1, dpr = 1, cssW = 0, G = null;

  const gE = () => lerp(1, G_MOON, moonT);
  const itemMass = () => S.item === 'cup' ? 55 + 100 * fillV : S.item === 'box' ? boxMass : IT[S.item].m;
  const onMass = () => S.mode === 'bane' ? loadM : (drop.landed ? itemMass() : 0);
  const wsum = () => weights.reduce((a, w) => a + (w.loc === 'pan' ? w.g : 0), 0);
  const fmt = v => { v = Math.round(v * 10) / 10; if (Object.is(v, -0)) v = 0; return (moonT > .02 || Math.abs(v - Math.round(v)) > .01) ? v.toFixed(1) : String(Math.round(v)); };
  const wSize = g => { const k = narrow ? .82 : 1.15; return { w: WS[g][0] * k, h: WS[g][1] * k }; };
  const fs = n => narrow ? n * 1.22 : n;
  function sysOps(m) { let rem = m, n = 0, fail = 0; for (const g of WDEF) { if (rem === 0) break; if (g === fail) continue; n++; if (g <= rem) rem -= g; else { n++; fail = g; } } return n; }

  // ---------- 置き場所（毎フレーム計算） ----------
  function resize() {
    const r = cv.getBoundingClientRect(); if (!r.width || !r.height) return false;
    narrow = r.width < 520; VW = narrow ? 460 : 760; VH = narrow ? 575 : 570;
    dpr = Math.min(2, window.devicePixelRatio || 1); cssW = r.width; SC = r.width / VW;
    cv.width = Math.round(r.width * dpr); cv.height = Math.round(r.width * VH / VW * dpr); return true;
  }
  function geo() {
    const g = { cx: VW / 2 };
    K = S.mode === 'tenbin' ? (narrow ? .9 : 1.2) : 1;
    if (S.mode === 'tenbin') {
      g.tY = VH - 150; g.L = narrow ? 140 : 215; g.panW = narrow ? 124 : 196; g.pvY = g.tY - 150 * K; g.post = 44 * K;
      const s = Math.sin(th), c = Math.cos(th);
      g.lx = g.cx - g.L * c; g.ly = g.pvY + g.L * s; g.rx = g.cx + g.L * c; g.ry = g.pvY - g.L * s;
      g.lpY = g.ly - g.post; g.rpY = g.ry - g.post;
      g.bx = narrow ? 10 : 140; g.bw = narrow ? VW - 20 : 480; g.by = g.tY + 40; g.bh = 96; g.slotW = g.bw / 9;
      g.ix = g.lx; g.iy = g.lpY - 1;
    } else if (S.mode === 'bane') {
      g.tY = VH - 58; g.sx = g.cx - (narrow ? 70 : 60); g.top = 72; g.nat = 70; g.yb = g.top + g.nat + xs * PXG;
      g.ix = g.sx; g.iy = g.yb + 40 + IT[S.item].h;
    } else {
      g.tY = VH - 58; g.k = narrow ? 1.3 : 1.4; g.bw = 236 * g.k; g.bh = 176 * g.k; g.sink = clamp(rk, 0, 300) / 300 * 8 * g.k;
      g.pY = g.tY - g.bh - 26 * g.k + g.sink; g.ix = g.cx; g.iy = g.pY;
    }
    return g;
  }
  function panLayout() {
    const list = weights.filter(w => w.loc === 'pan' || (w.loc === 'fly' && w.dest === 'pan')).sort((a, b) => b.g - a.g || a.i - b.i);
    let tot = 0; list.forEach(w => tot += wSize(w.g).w);
    const maxW = G.panW - 14 * K; let gap = 3 * K;
    if (tot + gap * (list.length - 1) > maxW) gap = (maxW - tot) / Math.max(1, list.length - 1);
    let x = -(tot + gap * (list.length - 1)) / 2;
    list.forEach(w => { const ww = wSize(w.g).w; w.tx = x + ww / 2; x += ww + gap; });
    return list;
  }
  const slotPos = w => ({ x: G.bx + G.slotW * (w.i + .5), y: G.by + G.bh - 26 });
  function placeWeights() {
    weights.forEach(w => {
      if (w.loc === 'box') { const p = slotPos(w); w.x = p.x; w.y = p.y; }
      else if (w.loc === 'pan') { w.x = G.rx + w.rx; w.y = G.rpY - 1; }
      else if (w.loc === 'fly') {
        const to = w.dest === 'pan' ? { x: G.rx + w.tx, y: G.rpY - 1 } : slotPos(w), t = clamp(w.ft, 0, 1), e = t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
        w.x = lerp(w.fx, to.x, e); w.y = lerp(w.fy, to.y, e) - Math.sin(Math.PI * t) * 46;
      }
    });
  }

  // ---------- 操作 ----------
  function sendTo(w, dest, dur) { w.fx = w.x; w.fy = w.y; w.ft = 0; w.fd = dur || .42; w.dest = dest; w.loc = 'fly'; balanced = false; balT = 0; }
  function toggleWeight(w, user) {
    if (w.loc !== 'box' && w.loc !== 'pan') return;
    const dest = w.loc === 'box' ? 'pan' : 'box';
    if (user) ops++; if (dest === 'pan') lastAdd = w.g;
    sendTo(w, dest);
  }
  function resetRound(fly) {
    ops = 0; balanced = false; balT = 0; rated = ''; tare = 0; lastAdd = 0; celebT = 9;
    weights.forEach(w => { if (w.loc !== 'box') { if (fly && S.mode === 'tenbin' && G) { if (w.loc !== 'fly' || w.dest !== 'box') sendTo(w, 'box'); } else w.loc = 'box'; } });
    drop.y = -130; drop.v = 0; drop.landed = false; drop.sq = 0; drop.age = 0; pop = 1;
    if (S.item === 'cup') { fillT = S.mode === 'dai' ? 0 : 1; fillV = fillT; }
    if (S.item === 'box') boxMass = 20 + Math.floor(Math.random() * 161);
    clayShape = 0; loadRate = Math.max(20, Math.abs(itemMass() - loadM)) / (5.2 * Math.sqrt(itemMass() + 20) / 60); syncUI();
  }
  function stopDemo() {
    if (!demo.on) return; demo.on = false; demo.touched = true; ops = 0; $('hkDemo').style.display = 'none';
  }
  function setMode(m) { if (!['tenbin', 'bane', 'dai'].includes(m) || m === S.mode) return; S.mode = m; th = om = 0; swA = swB = 0; xs = vs = 0; loadM = 0; rk = vk = 0; tareV = 0; G = geo(); resetRound(false); G = geo(); demo.touched = false; }
  function setItem(id) { if (!IT[id]) return; S.item = id; resetRound(true); demo.touched = false; }
  function setMoon(v) { v = !!v; if (v === S.moon) return; S.moon = v; if (tare) { tare = 0; flashNote = '月と地球を行き来したので、「0にする」は元にもどしました。'; } syncUI(); }
  function doTare() { if (S.mode !== 'dai') return; tare = onMass() * (S.moon ? G_MOON : 1); syncUI(); }
  let flashNote = '';

  // ---------- 時間を進める ----------
  function tick(dt) {
    time += dt; celebT += dt;
    moonT = clamp(moonT + (S.moon ? 1 : -1) * dt / 1.2, 0, 1);
    const ge = gE(); G = geo();
    pop = Math.max(0, pop - dt * 3);
    if (fillV < fillT) fillV = Math.min(fillT, fillV + dt * .55); else if (fillV > fillT) fillV = Math.max(fillT, fillV - dt * 1.6);
    drop.age += dt; drop.sq *= Math.exp(-dt * 6);
    if (S.mode === 'bane') { const dm = itemMass() - loadM, st = loadRate * dt; if (Math.abs(dm) <= st) { loadM += dm; loadRate = 400; } else loadM += Math.sign(dm) * st; }
    else if (!(drop.landed && drop.v === 0 && drop.y === 0)) {
      drop.v += 2600 * ge * dt; drop.y += drop.v * dt;
      if (drop.y >= 0) { drop.y = 0; drop.landed = true; if (drop.v > 60) { drop.sq = Math.min(1, drop.v / 700); drop.v = -drop.v * .25; } else drop.v = 0; }
    }
    if (S.mode === 'tenbin') {
      if (demo.on && drop.landed) {
        demo.t += dt; const st = DEMO[demo.i];
        if (st && demo.t >= st[0]) { demo.t = 0; demo.i++; const w = weights.find(w => w.g === st[2] && w.loc === (st[1] === 'add' ? 'box' : 'pan')); if (w) toggleWeight(w, false); }
        if (!st && (balanced || demo.t > 9)) { demo.on = false; $('hkDemo').style.display = 'none'; }
      }
      panLayout();
      weights.forEach(w => {
        w.sq *= Math.exp(-dt * 8);
        if (w.loc === 'fly') { w.ft += dt / w.fd; if (w.ft >= 1) { w.loc = w.dest; w.sq = 1; if (w.dest === 'pan') w.rx = w.tx; } }
        else if (w.loc === 'pan') w.rx += (w.tx - w.rx) * Math.min(1, dt * 10);
      });
      const ws = wsum(), diff = clamp(onMass() - ws, -14, 14);
      om += (15 * ge * (diff * A_TILT * Math.cos(th) - Math.sin(th)) - .95 * om) * dt; th += om * dt;
      if (th > TMAX) { th = TMAX; if (om > 0) om = -om * .2; }
      if (th < -TMAX) { th = -TMAX; if (om < 0) om = -om * .2; }
      swA = th > swA ? th : swA + (th - swA) * Math.min(1, dt * 1.4); swB = th < swB ? th : swB + (th - swB) * Math.min(1, dt * 1.4);
      const exact = drop.landed && ws > 0 && Math.abs(itemMass() - ws) < 1e-6 && !weights.some(w => w.loc === 'fly' || w.loc === 'drag');
      balT = exact && Math.abs(th) < .014 && Math.abs(om) < .03 ? balT + dt : 0;
      if (exact && balT > .35 && !balanced) { balanced = true; celebrate(); }
      if (!exact) balanced = false;
      G = geo(); placeWeights();
    } else if (S.mode === 'bane') {
      const m = itemMass(), w0 = 60 / Math.sqrt(m + 20);
      vs += (w0 * w0 * (loadM * ge - xs) - 2 * .13 * w0 * vs) * dt; xs += vs * dt; if (xs > 218) { xs = 218; if (vs > 0) vs = -vs * .3; } if (xs < -3) { xs = -3; if (vs < 0) vs = -vs * .3; } G = geo();
    } else {
      vk += (121 * (onMass() * ge - rk) - 2 * .3 * 11 * vk) * dt; rk += vk * dt;
      tareV += (tare - tareV) * Math.min(1, dt * 9); G = geo();
    }
    for (let i = parts.length - 1; i >= 0; i--) { const p = parts[i]; p.life -= dt; p.vy += 260 * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.r += p.vr * dt; if (p.life <= 0) parts.splice(i, 1); }
  }
  function celebrate() {
    celebT = 0;
    const cols = ['#f59e0b', '#ef4444', '#10b981', '#3b82f6', '#ec4899', '#fde047'];
    [[G.lx, G.lpY - 30], [G.rx, G.rpY - 30], [G.cx, G.pvY - 10]].forEach(([x, y]) => { for (let i = 0; i < 12; i++) { const a = Math.random() * 6.283, sp = 70 + Math.random() * 150; parts.push({ x, y, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp - 120, r: Math.random() * 6, vr: (Math.random() - .5) * 8, life: .9 + Math.random() * .8, c: cols[i % cols.length], s: 4 + Math.random() * 5 }); } });
    if (!demo.on && !demo.touched && !rated) {
      const m = Math.round(itemMass()), best = sysOps(m);
      rated = ops <= best ? `⭐⭐⭐ ${ops}回でつり合わせました。重い分銅から順にためす方法と同じか、それより少ない回数です。名人です！` : ops <= best + 4 ? `⭐⭐ ${ops}回でつり合わせました。じょうずです！（重い分銅から順にためすと ${best}回でできます）` : `⭐ ${ops}回でつり合わせました。次は、重い分銅から順にためしてみましょう（${best}回でできます）。`;
    }
  }

  // ---------- 絵の部品 ----------
  function grad(x0, y0, x1, y1, cols) { const g = ctx.createLinearGradient(x0, y0, x1, y1); cols.forEach((c, i) => g.addColorStop(i / (cols.length - 1), c)); return g; }
  function rr(x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); ctx.beginPath(); ctx.moveTo(x + r, y); ctx.lineTo(x + w - r, y); ctx.quadraticCurveTo(x + w, y, x + w, y + r); ctx.lineTo(x + w, y + h - r); ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h); ctx.lineTo(x + r, y + h); ctx.quadraticCurveTo(x, y + h, x, y + h - r); ctx.lineTo(x, y + r); ctx.quadraticCurveTo(x, y, x + r, y); ctx.closePath(); }
  function text(s, x, y, size, col, align, weight) { ctx.font = `${weight || 800} ${size}px ${FONT}`; ctx.textAlign = align || 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = col; ctx.fillText(s, x, y); }
  function shadow(x, y, rx, ry, a) { ctx.fillStyle = `rgba(0,0,0,${a || .16})`; ctx.beginPath(); ctx.ellipse(x, y, rx, ry, 0, 0, 6.283); ctx.fill(); }
  function star(x, y, r, rot, col) { ctx.fillStyle = col; ctx.beginPath(); for (let i = 0; i < 10; i++) { const a = rot + i * Math.PI / 5, q = i % 2 ? r * .45 : r; ctx.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); } ctx.closePath(); ctx.fill(); }

  function drawBg() {
    const tY = G.tY;
    ctx.fillStyle = grad(0, 0, 0, tY, ['#dcecff', '#f6faff']); ctx.fillRect(0, 0, VW, tY);
    ctx.fillStyle = 'rgba(255,255,255,.5)'; ctx.beginPath(); ctx.moveTo(VW * .55, 0); ctx.lineTo(VW * .8, 0); ctx.lineTo(VW * .5, tY); ctx.lineTo(VW * .25, tY); ctx.fill();
    ctx.fillStyle = grad(0, tY - 16, 0, VH, ['#e9c690', '#dcae6f', '#c3904f', '#b07d40']); ctx.fillRect(0, tY - 16, VW, VH - tY + 16);
    ctx.fillStyle = 'rgba(255,255,255,.45)'; ctx.fillRect(0, tY - 16, VW, 2);
    ctx.strokeStyle = 'rgba(110,65,20,.13)'; ctx.lineWidth = 1.2;
    for (let i = 0; i < 7; i++) { const y = tY - 6 + i * (VH - tY) / 6.2; ctx.beginPath(); ctx.moveTo(0, y); ctx.bezierCurveTo(VW * .3, y + 5 + i, VW * .6, y - 5, VW, y + 3); ctx.stroke(); }
    if (moonT > 0) {
      ctx.save(); ctx.globalAlpha = moonT;
      ctx.fillStyle = grad(0, 0, 0, tY, ['#050816', '#141c44']); ctx.fillRect(0, 0, VW, tY);
      STARS.forEach(s => { ctx.fillStyle = `rgba(255,255,255,${.45 + .4 * Math.sin(time * 1.3 + s[3])})`; ctx.beginPath(); ctx.arc(s[0] * VW, s[1] * (tY - 20), s[2], 0, 6.283); ctx.fill(); });
      const ex = VW - (narrow ? 52 : 86), ey = narrow ? 92 : 78, er = narrow ? 26 : 34;
      ctx.fillStyle = 'rgba(96,165,250,.18)'; ctx.beginPath(); ctx.arc(ex, ey, er + 7, 0, 6.283); ctx.fill();
      const eg = ctx.createRadialGradient(ex - er * .35, ey - er * .35, 2, ex, ey, er); eg.addColorStop(0, '#7cc4ff'); eg.addColorStop(.6, '#2563eb'); eg.addColorStop(1, '#0b2a6b');
      ctx.fillStyle = eg; ctx.beginPath(); ctx.arc(ex, ey, er, 0, 6.283); ctx.fill();
      ctx.save(); ctx.beginPath(); ctx.arc(ex, ey, er, 0, 6.283); ctx.clip();
      ctx.fillStyle = '#34d399'; ctx.beginPath(); ctx.ellipse(ex - er * .25, ey - er * .1, er * .32, er * .44, .5, 0, 6.283); ctx.fill(); ctx.beginPath(); ctx.ellipse(ex + er * .45, ey + er * .35, er * .25, er * .2, -.4, 0, 6.283); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,.75)'; ctx.beginPath(); ctx.ellipse(ex + er * .1, ey - er * .55, er * .5, er * .1, .2, 0, 6.283); ctx.fill(); ctx.beginPath(); ctx.ellipse(ex - er * .3, ey + er * .55, er * .45, er * .09, -.2, 0, 6.283); ctx.fill();
      ctx.restore();
      text('地球', ex, ey + er + 13, fs(11), 'rgba(255,255,255,.85)');
      ctx.fillStyle = grad(0, tY - 16, 0, VH, ['#c9ccd3', '#a3a7b0', '#7d818b']); ctx.fillRect(0, tY - 16, VW, VH - tY + 16);
      ctx.fillStyle = 'rgba(255,255,255,.5)'; ctx.fillRect(0, tY - 16, VW, 2);
      [[.08, .35, 36], [.3, .78, 52], [.62, .3, 30], [.86, .7, 44], [.5, .6, 22]].forEach(c => { const x = c[0] * VW, y = tY - 10 + c[1] * (VH - tY), r = c[2]; ctx.fillStyle = 'rgba(60,64,75,.28)'; ctx.beginPath(); ctx.ellipse(x, y, r, r * .28, 0, 0, 6.283); ctx.fill(); ctx.fillStyle = 'rgba(255,255,255,.3)'; ctx.beginPath(); ctx.ellipse(x, y + r * .07, r * .9, r * .2, 0, 0, Math.PI); ctx.fill(); });
      ctx.restore();
    }
  }

  // ---------- はかる物 ----------
  const ART = {
    mikan() {
      const g = ctx.createRadialGradient(-10, -34, 4, 0, -26, 36); g.addColorStop(0, '#ffd08a'); g.addColorStop(.5, '#fb923c'); g.addColorStop(1, '#c2570c');
      ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(0, -26, 32, 26, 0, 0, 6.283); ctx.fill();
      ctx.fillStyle = 'rgba(160,70,0,.25)'; for (let i = 0; i < 14; i++) { ctx.beginPath(); ctx.arc(Math.cos(i * 2.4) * (8 + i * 1.5), -26 + Math.sin(i * 2.4) * (6 + i * 1.1), 1, 0, 6.283); ctx.fill(); }
      star(0, -50, 6, .3, '#3f8f3a'); ctx.fillStyle = '#2f6b2c'; ctx.beginPath(); ctx.arc(0, -50, 2, 0, 6.283); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,.4)'; ctx.beginPath(); ctx.ellipse(-14, -36, 5, 8, .6, 0, 6.283); ctx.fill();
    },
    apple() {
      const g = ctx.createRadialGradient(-12, -50, 6, 0, -36, 46); g.addColorStop(0, '#ff9a8f'); g.addColorStop(.5, '#e53935'); g.addColorStop(1, '#931a1a');
      ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(0, -62); ctx.bezierCurveTo(-18, -76, -43, -62, -39, -36); ctx.bezierCurveTo(-37, -12, -20, 2, -6, -1); ctx.quadraticCurveTo(0, -4, 6, -1); ctx.bezierCurveTo(20, 2, 37, -12, 39, -36); ctx.bezierCurveTo(43, -62, 18, -76, 0, -62); ctx.fill();
      ctx.strokeStyle = '#6b4423'; ctx.lineWidth = 3.5; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(0, -63); ctx.quadraticCurveTo(2, -72, 7, -78); ctx.stroke();
      ctx.fillStyle = '#4caf50'; ctx.beginPath(); ctx.moveTo(4, -70); ctx.quadraticCurveTo(16, -86, 29, -75); ctx.quadraticCurveTo(16, -65, 4, -70); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,.45)'; ctx.beginPath(); ctx.ellipse(-19, -47, 6, 12, .5, 0, 6.283); ctx.fill();
    },
    pencil() {
      ctx.fillStyle = grad(0, -12, 0, 0, ['#5bbf6a', '#2e8b3d', '#1f6a2c']); ctx.fillRect(-52, -12, 88, 12);
      ctx.fillStyle = 'rgba(255,255,255,.35)'; ctx.fillRect(-52, -10, 88, 2.5);
      ctx.fillStyle = '#d4af37'; ctx.fillRect(-59, -12, 8, 12); ctx.fillStyle = '#f48fb1'; rr(-64, -12, 7, 12, 3); ctx.fill();
      ctx.fillStyle = '#f1d3a2'; ctx.beginPath(); ctx.moveTo(36, -12); ctx.lineTo(53, -7.5); ctx.lineTo(53, -4.5); ctx.lineTo(36, 0); ctx.fill();
      ctx.fillStyle = '#333'; ctx.beginPath(); ctx.moveTo(53, -7.5); ctx.lineTo(60, -6); ctx.lineTo(53, -4.5); ctx.fill();
    },
    eraser() {
      ctx.fillStyle = grad(0, -26, 0, 0, ['#ffffff', '#eef0f3', '#d5d9df']); rr(-29, -26, 58, 26, 5); ctx.fill();
      ctx.fillStyle = grad(0, -26, 0, 0, ['#4f8ef7', '#2563eb', '#1d4fc4']); rr(-29, -26, 40, 26, 4); ctx.fill();
      ctx.fillStyle = '#fff'; ctx.fillRect(-23, -17, 28, 3); ctx.fillStyle = 'rgba(255,255,255,.7)'; ctx.fillRect(-23, -11, 18, 2.5);
    },
    spoon() {
      ctx.fillStyle = grad(0, -16, 0, 0, ['#f7f9fb', '#b6c0cb', '#7d8a98', '#cfd7df']);
      ctx.beginPath(); ctx.ellipse(-36, -8, 20, 8, 0, 0, 6.283); ctx.fill();
      ctx.beginPath(); ctx.moveTo(-18, -10); ctx.quadraticCurveTo(10, -8, 54, -11); ctx.quadraticCurveTo(58, -8, 54, -5); ctx.quadraticCurveTo(10, -5, -18, -5); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,.7)'; ctx.beginPath(); ctx.ellipse(-40, -10.5, 10, 2.5, 0, 0, 6.283); ctx.fill();
    },
    clay() {
      const col = (x, y, r) => { const g = ctx.createRadialGradient(x - r * .3, y - r * .4, 2, x, y, r * 1.15); g.addColorStop(0, '#e5b98a'); g.addColorStop(.6, '#c08552'); g.addColorStop(1, '#8a5a30'); return g; };
      if (clayShape === 0) { ctx.fillStyle = col(0, -28, 30); ctx.beginPath(); ctx.ellipse(0, -27, 30, 27, 0, 0, 6.283); ctx.fill(); }
      else if (clayShape === 1) { ctx.fillStyle = col(0, -9, 46); ctx.beginPath(); ctx.ellipse(0, -9, 47, 9, 0, 0, 6.283); ctx.fill(); ctx.fillStyle = 'rgba(255,255,255,.25)'; ctx.beginPath(); ctx.ellipse(-8, -12, 26, 3, 0, 0, 6.283); ctx.fill(); }
      else if (clayShape === 2) { ctx.strokeStyle = '#b57a49'; ctx.lineWidth = 15; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-40, -8); ctx.bezierCurveTo(-18, -22, 6, 4, 40, -9); ctx.stroke(); ctx.strokeStyle = 'rgba(255,255,255,.3)'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(-38, -11); ctx.bezierCurveTo(-18, -25, 6, 1, 38, -12); ctx.stroke(); }
      else { [[-30, 17], [3, 15], [32, 12]].forEach(([x, r]) => { ctx.fillStyle = col(x, -r, r); ctx.beginPath(); ctx.arc(x, -r, r, 0, 6.283); ctx.fill(); }); }
    },
    cup() {
      const tw = 29, bw = 22, hh = 80, lv = fillV * 60;
      const xAt = y => lerp(bw, tw, y / hh);
      if (lv > .5) {
        ctx.fillStyle = grad(0, -lv, 0, 0, ['rgba(96,180,255,.85)', 'rgba(37,120,235,.9)']);
        ctx.beginPath(); ctx.moveTo(-xAt(lv + 4), -lv - 4); ctx.lineTo(xAt(lv + 4), -lv - 4); ctx.lineTo(bw - 2, -4); ctx.quadraticCurveTo(0, 0, -bw + 2, -4); ctx.closePath(); ctx.fill();
        ctx.fillStyle = 'rgba(190,225,255,.9)'; ctx.beginPath(); ctx.ellipse(0, -lv - 4, xAt(lv + 4), 3.5, 0, 0, 6.283); ctx.fill();
      }
      ctx.fillStyle = 'rgba(210,235,255,.28)'; ctx.strokeStyle = 'rgba(120,160,200,.9)'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(-tw, -hh); ctx.lineTo(-bw, -3); ctx.quadraticCurveTo(0, 3, bw, -3); ctx.lineTo(tw, -hh); ctx.fill(); ctx.stroke();
      ctx.beginPath(); ctx.ellipse(0, -hh, tw, 4, 0, 0, 6.283); ctx.stroke();
      ctx.strokeStyle = 'rgba(255,255,255,.8)'; ctx.lineWidth = 3; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-tw + 7, -hh + 12); ctx.lineTo(-bw + 5, -16); ctx.stroke();
      if (fillV < fillT) { ctx.fillStyle = 'rgba(96,180,255,.8)'; ctx.fillRect(-3 + Math.sin(time * 30) * .8, -hh - 200, 6, 200 + hh - lv - 4); }
    },
    box() {
      ctx.fillStyle = grad(0, -66, 0, 0, ['#d9a868', '#c08a4a', '#a06f36']); rr(-40, -66, 80, 66, 4); ctx.fill();
      ctx.fillStyle = 'rgba(0,0,0,.12)'; ctx.fillRect(-40, -50, 80, 2);
      ctx.fillStyle = '#f3e3b8'; ctx.fillRect(-6, -66, 12, 66); ctx.fillStyle = 'rgba(255,255,255,.3)'; ctx.fillRect(-36, -62, 4, 54);
      ctx.fillStyle = '#7c3aed'; ctx.beginPath(); ctx.arc(0, -30, 17, 0, 6.283); ctx.fill();
      text('？', 0, -29, 22, '#fff');
    },
  };
  function drawItem(x, y, sc, hang) {
    const it = IT[S.item], a = Math.min(1, drop.age * 5), q = drop.sq * Math.cos(drop.age * 24), pp = 1 + pop * .18 * Math.sin(pop * 9);
    ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y);
    if (S.item === 'box' && !hang) ctx.rotate(Math.sin(time * 5) * .015);
    ctx.scale(sc * (1 + .1 * q) * pp, sc * (1 - .13 * q) * pp);
    ART[S.item](); ctx.restore(); ctx.globalAlpha = 1;
  }

  // ---------- 分銅 ----------
  function drawWeight(x, y, g, big, lift) {
    const s = wSize(g), w = s.w * (big || 1), h = s.h * (big || 1), bh = h * .6, nh = h * .16, kh = h * .24;
    if (lift) shadow(x + 4, y + 16, w * .6, 4, .22);
    ctx.fillStyle = grad(x - w / 2, 0, x + w / 2, 0, ['#7a5a14', '#d9b54a', '#fff2b0', '#e2c257', '#b88f2c', '#6f5110']);
    rr(x - w / 2, y - bh, w, bh, Math.min(3, w * .15)); ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,.35)'; ctx.fillRect(x - w / 2, y - bh, w, 1.4);
    ctx.fillStyle = 'rgba(80,50,0,.28)'; ctx.fillRect(x - w / 2, y - 2.2, w, 2.2);
    ctx.fillStyle = grad(x - w * .2, 0, x + w * .2, 0, ['#7a5a14', '#f3dc86', '#8a681c']); ctx.fillRect(x - w * .2, y - bh - nh, w * .4, nh + 1);
    ctx.fillStyle = grad(x - w * .33, 0, x + w * .33, 0, ['#8a681c', '#fff2b0', '#d9b54a', '#7a5a14']); rr(x - w * .33, y - bh - nh - kh, w * .66, kh, kh * .45); ctx.fill();
    if (g >= 10) text(String(g), x, y - bh * .47, Math.max(8.5, w * (g >= 100 ? .4 : .46)), '#4a3305');
  }
  function drawBox() {
    const { bx, by, bw, bh } = G;
    text('分銅（ふんどう）の箱', bx + 4, by - 12, fs(12), moonT > .5 ? '#1f2937' : '#5b3a16', 'left');
    shadow(bx + bw / 2, by + bh + 3, bw * .52, 7, .2);
    ctx.fillStyle = grad(0, by, 0, by + bh, ['#6b3f1a', '#4a2a10']); rr(bx, by, bw, bh, 8); ctx.fill();
    ctx.fillStyle = '#2f1a09'; rr(bx + 6, by + 6, bw - 12, bh - 30, 5); ctx.fill();
    weights.forEach(w => { const p = slotPos(w); ctx.fillStyle = 'rgba(0,0,0,.45)'; ctx.beginPath(); ctx.ellipse(p.x, p.y, wSize(w.g).w * .58, 4, 0, 0, 6.283); ctx.fill(); });
    weights.forEach(w => { if (w.loc === 'box') drawWeight(w.x, w.y, w.g); });
    ctx.fillStyle = grad(0, by + bh - 26, 0, by + bh, ['#c08a4a', '#a06f36', '#8a5a2a']); rr(bx, by + bh - 26, bw, 26, 6); ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,.3)'; ctx.fillRect(bx + 4, by + bh - 26, bw - 8, 1.5);
    weights.forEach(w => { const p = slotPos(w); text(w.g + 'g', p.x, by + bh - 12.5, fs(11.5), w.loc === 'box' ? '#2b1705' : 'rgba(43,23,5,.45)'); });
  }

  // ---------- 上皿てんびん ----------
  function drawPan(x, pY, postTop) {
    const k = K, pw = G.panW / 2;
    ctx.fillStyle = grad(x - 4 * k, 0, x + 4 * k, 0, ['#7c8fa4', '#eef2f6', '#8fa0b3']); ctx.fillRect(x - 3.5 * k, pY + 4 * k, 7 * k, postTop - pY - 4 * k);
    ctx.fillStyle = grad(x - pw, 0, x + pw, 0, ['#6c7c8e', '#aab7c5', '#dfe6ee', '#9aa8b8', '#5d6c7d']);
    ctx.beginPath(); ctx.ellipse(x, pY + 1 * k, pw, 13 * k, 0, 0, Math.PI); ctx.fill();
    ctx.fillStyle = grad(x - pw, 0, x + pw, 0, ['#c5ced8', '#f7f9fb', '#ffffff', '#dfe5ec', '#aeb9c6']);
    ctx.beginPath(); ctx.ellipse(x, pY, pw, 7 * k, 0, 0, 6.283); ctx.fill();
    ctx.fillStyle = grad(0, pY - 5 * k, 0, pY + 5 * k, ['#b4bfcb', '#e6ebf0']);
    ctx.beginPath(); ctx.ellipse(x, pY + .6 * k, pw - 6 * k, 4.6 * k, 0, 0, 6.283); ctx.fill();
    ctx.strokeStyle = 'rgba(255,255,255,.9)'; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.ellipse(x, pY, pw - 1, 6.4 * k, 0, Math.PI * 1.08, Math.PI * 1.55); ctx.stroke();
  }
  function arrow(x, y, len, col) {
    if (len < 3) return; ctx.strokeStyle = col; ctx.fillStyle = col; ctx.lineWidth = 4; ctx.lineCap = 'butt';
    ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x, y + len - 7); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(x - 7, y + len - 9); ctx.lineTo(x + 7, y + len - 9); ctx.lineTo(x, y + len); ctx.fill();
  }
  function drawTenbin() {
    const { cx, tY, pvY, L } = G, k = K, P = 112 * k;
    shadow(cx, tY + 3, L * .86, 8);
    ctx.fillStyle = grad(0, tY - 24 * k, 0, tY, ['#6f89a8', '#3f5a79', '#2a3f58']);
    ctx.beginPath(); ctx.moveTo(cx - L * .8, tY); ctx.lineTo(cx - L * .72, tY - 18 * k); ctx.quadraticCurveTo(cx - L * .7, tY - 24 * k, cx - L * .64, tY - 24 * k); ctx.lineTo(cx + L * .64, tY - 24 * k); ctx.quadraticCurveTo(cx + L * .7, tY - 24 * k, cx + L * .72, tY - 18 * k); ctx.lineTo(cx + L * .8, tY); ctx.closePath(); ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,.35)'; ctx.fillRect(cx - L * .64, tY - 23 * k, L * 1.28, 2);
    ctx.fillStyle = grad(cx - 9 * k, 0, cx + 9 * k, 0, ['#7c8fa4', '#e8eef5', '#b9c7d6', '#718499']); ctx.fillRect(cx - 9 * k, pvY, 18 * k, tY - 22 * k - pvY);
    // 目もり板
    ctx.fillStyle = '#fff'; ctx.strokeStyle = '#64748b'; ctx.lineWidth = 1.5; rr(cx - 42 * k, pvY + 88 * k, 84 * k, 36 * k, 6 * k); ctx.fill(); ctx.stroke();
    if (swA - swB > .012) { ctx.fillStyle = 'rgba(245,158,11,.28)'; ctx.beginPath(); ctx.moveTo(cx + (P - 20 * k) * Math.sin(swB), pvY + (P - 20 * k) * Math.cos(swB)); ctx.lineTo(cx + P * Math.sin(swB), pvY + P * Math.cos(swB)); ctx.lineTo(cx + P * Math.sin(swA), pvY + P * Math.cos(swA)); ctx.lineTo(cx + (P - 20 * k) * Math.sin(swA), pvY + (P - 20 * k) * Math.cos(swA)); ctx.fill(); }
    for (let i = -5; i <= 5; i++) { const a = i * A_TILT, r0 = P - (i === 0 ? 20 : i % 5 === 0 ? 15 : 10) * k; ctx.strokeStyle = i === 0 ? '#dc2626' : '#334155'; ctx.lineWidth = i === 0 ? 2.2 : 1.2; ctx.beginPath(); ctx.moveTo(cx + r0 * Math.sin(a), pvY + r0 * Math.cos(a)); ctx.lineTo(cx + (P - 2 * k) * Math.sin(a), pvY + (P - 2 * k) * Math.cos(a)); ctx.stroke(); }
    // 重さの矢印（下に引かれる力）
    const fl = Math.min(72, onMass() * gE() * .42), fr = Math.min(72, wsum() * gE() * .42);
    ctx.globalAlpha = .8; arrow(G.lx - G.panW / 2 + 2 * k, G.lpY + 20 * k, fl * k, moonT > .5 ? '#f87171' : '#ef4444'); arrow(G.rx + G.panW / 2 - 2 * k, G.rpY + 20 * k, fr * k, moonT > .5 ? '#60a5fa' : '#2563eb'); ctx.globalAlpha = 1;
    // うでと針
    ctx.save(); ctx.translate(cx, pvY); ctx.rotate(-th);
    ctx.fillStyle = '#b91c1c'; ctx.beginPath(); ctx.moveTo(-3.2 * k, 0); ctx.lineTo(3.2 * k, 0); ctx.lineTo(0, P - 3 * k); ctx.fill();
    ctx.fillStyle = grad(0, -7 * k, 0, 7 * k, ['#f4f7fa', '#c3ced9', '#8494a6', '#b9c5d1']); rr(-L - 10 * k, -7 * k, 2 * L + 20 * k, 14 * k, 6 * k); ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,.7)'; ctx.fillRect(-L - 4 * k, -5.5 * k, 2 * L + 8 * k, 1.8 * k);
    ctx.fillStyle = grad(0, -9 * k, 0, 9 * k, ['#d9b54a', '#8a681c']); rr(-L - 22 * k, -6 * k, 12 * k, 12 * k, 2 * k); ctx.fill(); rr(L + 10 * k, -6 * k, 12 * k, 12 * k, 2 * k); ctx.fill();
    const hg = ctx.createRadialGradient(-3 * k, -3 * k, 1, 0, 0, 12 * k); hg.addColorStop(0, '#fff'); hg.addColorStop(.5, '#aab7c5'); hg.addColorStop(1, '#55657a'); ctx.fillStyle = hg; ctx.beginPath(); ctx.arc(0, 0, 11 * k, 0, 6.283); ctx.fill();
    ctx.fillStyle = '#334155'; ctx.beginPath(); ctx.arc(0, 0, 3.4 * k, 0, 6.283); ctx.fill();
    ctx.restore();
    drawPan(G.lx, G.lpY, G.ly); drawPan(G.rx, G.rpY, G.ry);
    [[G.lx, G.ly], [G.rx, G.ry]].forEach(([x, y]) => { ctx.fillStyle = '#475569'; ctx.beginPath(); ctx.arc(x, y, 5 * k, 0, 6.283); ctx.fill(); ctx.fillStyle = '#e2e8f0'; ctx.beginPath(); ctx.arc(x - 1, y - 1, 2 * k, 0, 6.283); ctx.fill(); });
    drawItem(G.ix, G.iy + drop.y, k);
    let small = 0;
    panLayout().forEach(w => { if (w.loc === 'pan') { const q = w.sq * Math.cos(w.sq * 9); ctx.save(); ctx.translate(w.x, w.y); ctx.scale(1 + .1 * q, 1 - .12 * q); drawWeight(0, 0, w.g); if (w.g < 10) text(w.g + 'g', 0, -wSize(w.g).h - 8 - (small++ % 2) * fs(10.5), fs(10), moonT > .5 ? '#fff' : '#334155'); ctx.restore(); } });
    drawBox();
    weights.forEach(w => { if (w.loc === 'fly') drawWeight(w.x, w.y, w.g, 1.08, true); });
    weights.forEach(w => { if (w.loc === 'drag') { drawWeight(w.x, w.y, w.g, 1.25, true); text(w.g + 'g', w.x, w.y - wSize(w.g).h * 1.25 - 12, fs(13), moonT > .5 ? '#fff' : '#1e293b'); } });
    text('↓ は、下に引かれる力（重さ）', narrow ? 8 : 14, G.tY - 30, fs(10.5), moonT > .5 ? 'rgba(255,255,255,.8)' : '#64748b', 'left', 700);
    if (celebT < 2.2) { const t = celebT, sc = t < .25 ? t / .25 * 1.15 : 1 + .15 * Math.exp(-(t - .25) * 6); ctx.save(); ctx.globalAlpha = clamp((2.2 - t) * 2, 0, 1); ctx.translate(cx, pvY - 58 * k); ctx.scale(sc, sc); ctx.lineWidth = 6; ctx.strokeStyle = '#fff'; ctx.font = `900 ${fs(30)}px ${FONT}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.strokeText('ぴったり！', 0, 0); ctx.fillStyle = '#ea580c'; ctx.fillText('ぴったり！', 0, 0); ctx.restore(); }
  }

  // ---------- ばねばかり ----------
  function drawBane() {
    const { cx, tY, top, nat, yb, sx } = G, px = sx - (narrow ? 88 : 150), by0 = top + nat, pl = sx + 52, pw = narrow ? 128 : 140, dark = moonT > .5;
    shadow(px + 60, tY + 3, 112, 8);
    ctx.fillStyle = grad(0, tY - 16, 0, tY, ['#6f89a8', '#2f4660']); rr(px - 40, tY - 16, 210, 16, 5); ctx.fill();
    ctx.fillStyle = grad(px - 6, 0, px + 6, 0, ['#7c8fa4', '#e8eef5', '#8ea0b4']); ctx.fillRect(px - 6, 50, 12, tY - 64);
    ctx.fillStyle = grad(0, 46, 0, 60, ['#e8eef5', '#8ea0b4']); rr(px - 10, 46, sx - px + 26, 13, 6); ctx.fill();
    ctx.fillStyle = '#475569'; ctx.beginPath(); ctx.arc(px, 52.5, 8, 0, 6.283); ctx.fill();
    // 目もり板
    ctx.fillStyle = '#fffdf5'; ctx.strokeStyle = '#94a3b8'; ctx.lineWidth = 1.5; rr(pl, by0 - 34, pw, 200 * PXG + 62, 10); ctx.fill(); ctx.stroke();
    text('目もり', pl + 8, by0 - 19, fs(10.5), '#1d4ed8', 'left'); text('のび', pl + pw - 8, by0 - 19, fs(10.5), '#0f766e', 'right');
    for (let g = 0; g <= 200; g += 10) {
      const y = by0 + g * PXG, big = g % 50 === 0;
      ctx.strokeStyle = '#1d4ed8'; ctx.lineWidth = big ? 2 : 1; ctx.beginPath(); ctx.moveTo(pl + 3, y); ctx.lineTo(pl + (big ? 18 : 11), y); ctx.stroke();
      ctx.strokeStyle = '#0f766e'; ctx.beginPath(); ctx.moveTo(pl + pw - 3, y); ctx.lineTo(pl + pw - (big ? 18 : 11), y); ctx.stroke();
      if (big) { text(g + 'g', pl + 22, y, fs(11.5), '#1e3a8a', 'left'); text(g / 10 + 'cm', pl + pw - 22, y, fs(11.5), '#115e59', 'right'); }
    }
    if (moonT > .05 && loadM > 0) { const ye = by0 + loadM * PXG; ctx.globalAlpha = moonT; ctx.setLineDash([5, 4]); ctx.strokeStyle = '#f59e0b'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(sx + 18, ye); ctx.lineTo(pl + pw + 6, ye); ctx.stroke(); ctx.setLineDash([]); text('地球でののび', pl + pw + 9, ye, fs(10.5), '#fbbf24', 'left'); ctx.globalAlpha = 1; }
    // フックとばね
    ctx.strokeStyle = '#64748b'; ctx.lineWidth = 3; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(sx, 56); ctx.lineTo(sx, top + 6); ctx.stroke();
    const n = 11, y0 = top + 6, y1 = yb - 8, R = 15, seg = 16;
    for (let pass = 0; pass < 2; pass++) {
      ctx.lineCap = 'round'; ctx.lineWidth = pass ? 4 : 3.2; ctx.strokeStyle = pass ? grad(sx - R, 0, sx + R, 0, ['#64748b', '#f8fafc', '#94a3b8']) : (dark ? '#64748b' : '#475569');
      ctx.beginPath(); let pen = false;
      for (let i = 0; i <= n * seg; i++) { const a = i / seg * 6.283, front = Math.sin(a) >= 0, x = sx + R * Math.cos(a), y = y0 + (y1 - y0) * i / (n * seg); if (front === !!pass) { pen ? ctx.lineTo(x, y) : ctx.moveTo(x, y); pen = true; } else pen = false; }
      ctx.stroke();
    }
    ctx.strokeStyle = '#64748b'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(sx, yb - 8); ctx.lineTo(sx, yb + 12); ctx.stroke();
    ctx.beginPath(); ctx.arc(sx, yb + 19, 7, -Math.PI / 2, Math.PI * .9); ctx.stroke();
    // 指針
    ctx.fillStyle = '#dc2626'; ctx.fillRect(sx - 20, yb - 1.8, pl - sx + 22, 3.6);
    ctx.beginPath(); ctx.moveTo(pl + 12, yb); ctx.lineTo(pl - 1, yb - 7); ctx.lineTo(pl - 1, yb + 7); ctx.fill();
    ctx.fillStyle = 'rgba(220,38,38,.45)'; ctx.fillRect(pl + 12, yb - .8, pw - 16, 1.6);
    // つりひもと物
    const it = IT[S.item], topY = G.iy - it.h * (S.item === 'clay' && clayShape ? .35 : 1), hw = it.w * .32;
    ctx.globalAlpha = Math.min(1, drop.age * 5); ctx.strokeStyle = dark ? '#e2e8f0' : '#475569'; ctx.lineWidth = 1.6;
    ctx.beginPath(); ctx.moveTo(sx, yb + 26); ctx.lineTo(sx - hw, topY + 4); ctx.moveTo(sx, yb + 26); ctx.lineTo(sx + hw, topY + 4); ctx.stroke(); ctx.globalAlpha = 1;
    drawItem(G.ix, G.iy, 1, true);
    arrow(sx - it.w / 2 - 16, G.iy - it.h / 2 - 12, Math.min(72, loadM * gE() * .42), dark ? '#f87171' : '#ef4444');
  }

  // ---------- 台ばかり ----------
  function drawDai() {
    const { cx, tY, bw, bh, pY, k } = G, dy = tY - bh * .53, R = 66 * k, disp = rk - tareV;
    shadow(cx, tY + 3, bw * .6, 9);
    ctx.fillStyle = grad(cx - 20 * k, 0, cx + 20 * k, 0, ['#64748b', '#e2e8f0', '#64748b']); ctx.fillRect(cx - 20 * k, pY + 8 * k, 40 * k, tY - bh - pY);
    ctx.fillStyle = grad(cx - bw / 2, 0, cx + bw / 2, 0, ['#1f6fb5', '#4aa3e8', '#2f86d1', '#17578f']);
    ctx.beginPath(); ctx.moveTo(cx - bw / 2, tY); ctx.lineTo(cx - bw / 2 + 16 * k, tY - bh + 12 * k); ctx.quadraticCurveTo(cx - bw / 2 + 18 * k, tY - bh, cx - bw / 2 + 32 * k, tY - bh); ctx.lineTo(cx + bw / 2 - 32 * k, tY - bh); ctx.quadraticCurveTo(cx + bw / 2 - 18 * k, tY - bh, cx + bw / 2 - 16 * k, tY - bh + 12 * k); ctx.lineTo(cx + bw / 2, tY); ctx.closePath(); ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,.25)'; ctx.fillRect(cx - bw / 2 + 34 * k, tY - bh + 2, bw - 68 * k, 2.5);
    ctx.fillStyle = 'rgba(0,0,0,.2)'; ctx.fillRect(cx - bw / 2 + 2, tY - 8, bw - 4, 8);
    // 皿
    ctx.fillStyle = grad(0, pY, 0, pY + 13 * k, ['#f8fafc', '#cbd5e1', '#8b9bb0']); rr(cx - 130 * k, pY, 260 * k, 13 * k, 6 * k); ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,.9)'; ctx.fillRect(cx - 124 * k, pY + 1.5, 248 * k, 2);
    // 文字盤
    ctx.fillStyle = grad(0, dy - R - 8, 0, dy + R + 8, ['#f8fafc', '#8494a6']); ctx.beginPath(); ctx.arc(cx, dy, R + 7 * k, 0, 6.283); ctx.fill();
    ctx.fillStyle = '#fffef8'; ctx.beginPath(); ctx.arc(cx, dy, R, 0, 6.283); ctx.fill();
    for (let g = 0; g < 300; g += 5) { const a = g * 1.2 * Math.PI / 180, big = g % 50 === 0, mid = g % 10 === 0, r0 = R - (big ? 13 : mid ? 8 : 4.5) * k; ctx.strokeStyle = '#1e293b'; ctx.lineWidth = big ? 2.4 : mid ? 1.2 : .8; ctx.beginPath(); ctx.moveTo(cx + r0 * Math.sin(a), dy - r0 * Math.cos(a)); ctx.lineTo(cx + (R - 2) * Math.sin(a), dy - (R - 2) * Math.cos(a)); ctx.stroke(); if (big) text(String(g), cx + (R - 25 * k) * Math.sin(a), dy - (R - 25 * k) * Math.cos(a), fs(12.5), '#0f172a'); }
    text('g', cx, dy + R * .36, fs(12), '#64748b');
    ctx.save(); ctx.translate(cx, dy); ctx.rotate(clamp(disp, -45, 310) * 1.2 * Math.PI / 180);
    ctx.fillStyle = 'rgba(0,0,0,.18)'; ctx.beginPath(); ctx.moveTo(-1, 16 * k); ctx.lineTo(6, 16 * k); ctx.lineTo(4, -R + 12 * k); ctx.fill();
    ctx.fillStyle = '#dc2626'; ctx.beginPath(); ctx.moveTo(-3.6 * k, 16 * k); ctx.lineTo(3.6 * k, 16 * k); ctx.lineTo(0, -R + 8 * k); ctx.fill(); ctx.restore();
    const cg = ctx.createRadialGradient(cx - 2, dy - 2, 1, cx, dy, 9 * k); cg.addColorStop(0, '#fff'); cg.addColorStop(1, '#475569'); ctx.fillStyle = cg; ctx.beginPath(); ctx.arc(cx, dy, 8 * k, 0, 6.283); ctx.fill();
    ctx.strokeStyle = 'rgba(255,255,255,.65)'; ctx.lineWidth = 3; ctx.lineCap = 'round'; ctx.beginPath(); ctx.arc(cx, dy, R + 3 * k, Math.PI * 1.15, Math.PI * 1.42); ctx.stroke();
    if (tare) { const tw = narrow ? 200 : 176; ctx.fillStyle = 'rgba(15,23,42,.85)'; rr(cx - tw / 2, tY - 25, tw, 21, 10); ctx.fill(); text('入れ物 ' + fmt(tare) + 'g を引いています', cx, tY - 14, fs(10.5), '#fde68a'); }
    drawItem(G.ix, G.iy + drop.y, k);
    arrow(cx + 150 * k, pY + 24 * k, Math.min(80, onMass() * gE() * .45), moonT > .5 ? '#f87171' : '#ef4444');
  }

  function bubble() {
    const it = IT[S.item]; let s = '', col = '#0f172a';
    if (S.mode === 'tenbin') {
      const d = onMass() - wsum(), fl = weights.some(w => w.loc === 'fly' || w.loc === 'drag');
      if (!drop.landed) s = it.name + 'をのせます';
      else if (balanced) { s = 'つり合いました！ ' + wsum() + 'g'; col = '#047857'; }
      else if (wsum() === 0) s = it.name + 'は何g？';
      else if (Math.abs(d) < 1e-6 && !fl) s = 'つり合っています…';
      else s = d > 0 ? '◀ ' + it.name + 'のほうが重い' : '分銅のほうが重い ▶';
    } else if (S.mode === 'bane') s = '目もり ' + fmt(xs) + 'g　のび ' + (Math.round(xs) / 10).toFixed(1) + 'cm';
    else s = '表示 ' + fmt(rk - tareV) + 'g';
    let size = fs(17); ctx.font = `800 ${size}px ${FONT}`; let w = ctx.measureText(s).width;
    if (w > VW - 50) { size *= (VW - 50) / w; w = VW - 50; }
    ctx.fillStyle = 'rgba(255,255,255,.94)'; ctx.strokeStyle = 'rgba(15,23,42,.15)'; ctx.lineWidth = 1; rr(VW / 2 - w / 2 - 16, 8, w + 32, 34, 17); ctx.fill(); ctx.stroke();
    text(s, VW / 2, 25.5, size, col);
  }
  function draw() {
    if (!cssW && !resize()) return; if (!G) G = geo();
    ctx.setTransform(dpr * SC, 0, 0, dpr * SC, 0, 0); ctx.clearRect(0, 0, VW, VH);
    drawBg();
    if (S.mode === 'tenbin') drawTenbin(); else if (S.mode === 'bane') drawBane(); else drawDai();
    parts.forEach(p => { ctx.globalAlpha = clamp(p.life * 1.6, 0, 1); star(p.x, p.y, p.s, p.r, p.c); }); ctx.globalAlpha = 1;
    bubble();
    if (moonT > .5) { ctx.fillStyle = 'rgba(15,23,42,.55)'; rr(VW / 2 - 118, 44, 236, 21, 10); ctx.fill(); text('月（重力は地球の約6分の1）', VW / 2, 55, fs(11), '#fde68a'); }
  }

  // ---------- 文字のところ ----------
  let uiKey = '';
  function syncUI() {
    document.querySelectorAll('#hkTabs button').forEach(b => b.classList.toggle('on', b.dataset.m === S.mode));
    document.querySelectorAll('#hkItems button').forEach(b => b.classList.toggle('on', b.dataset.i === S.item));
    $('hkMoon').classList.toggle('on', S.moon); $('hkMoon').setAttribute('aria-pressed', S.moon); $('hkMoon').textContent = S.moon ? '🌍 地球にもどる' : '🌙 月に持っていく';
    $('hkTare').hidden = S.mode !== 'dai'; $('hkWater').hidden = S.item !== 'cup'; $('hkClay').hidden = S.item !== 'clay'; $('hkNewBox').hidden = S.item !== 'box'; $('hkClear').hidden = S.mode !== 'tenbin';
    $('hkWater').textContent = fillT ? '🚰 水をすてる' : '💧 水を入れる';
    uiKey = '';
  }
  function updateUI() {
    const it = IT[S.item], ws = wsum(), m = itemMass(), mr = Math.round(m * 10) / 10; let msg = '', show = '？', sub = '', subL = '', st = '', stL = '', ok = false;
    const moonNote = S.moon ? ' 🌙 月では、物も分銅も同じように軽くなるので、かたむきは地球のときと変わりません。' : '';
    if (S.mode === 'tenbin') {
      const d = onMass() - ws, fl = weights.some(w => w.loc === 'fly' || w.loc === 'drag');
      subL = '分銅の合計'; sub = ws + 'g'; stL = 'かたむき';
      st = !drop.landed ? '—' : balanced ? 'つり合い' : Math.abs(d) < 1e-6 && ws > 0 ? 'ゆれています' : d > 0 ? '左が重い' : '右が重い';
      if (demo.on) msg = '▶ 自動デモ：重い分銅から順にのせて、重すぎたら下ろして、次に軽い分銅にかえています。画面をさわると、自分で動かせます。';
      else if (!drop.landed) msg = it.name + 'を左の皿にのせます。';
      else if (balanced) { show = ws + 'g'; ok = true; msg = `🎉 つり合いました！ ${it.name}の重さは、分銅の合計と同じ ${ws}g です。` + (rated ? ' ' + rated : '') + moonNote; }
      else if (ws === 0 && !fl) msg = '右の皿に分銅をのせましょう。重い分銅から順にためすのがコツです（下の箱の分銅をタップ、またはドラッグ）。' + moonNote;
      else if (Math.abs(d) < 1e-6 && !fl) msg = '針が左右に同じはばでふれています。つり合っています。ゆれが小さくなるまで、少し待ちましょう。';
      else if (d > 0) msg = `まだ${it.name}のほうが重いです。のせた分銅はそのままにして、次に重い分銅を足してみましょう。` + moonNote;
      else msg = `分銅のほうが重くなりました。${lastAdd ? '最後にのせた ' + lastAdd + 'g' : 'いちばん軽い分銅'}を下ろして、次に軽い分銅にかえましょう。` + moonNote;
    } else if (S.mode === 'bane') {
      const settled = Math.abs(loadM - m) < .01 && Math.abs(vs) < 3 && Math.abs(xs - m * gE()) < .4;
      show = fmt(xs) + 'g'; subL = 'ばねののび'; sub = (Math.round(xs) / 10).toFixed(1) + 'cm'; stL = '物の質量'; st = settled || S.item !== 'box' ? mr + 'g' : '？'; ok = settled;
      msg = !settled ? 'ばねがびよんとゆれています…' : S.moon ? `🌙 月では、物を下に引く力が地球の約6分の1です。ばねののびも目もりも約6分の1（${fmt(xs)}g）になりました。でも、${it.name}そのものの量（質量）は ${mr}g のままです。` : `${it.name}をつるすと、ばねが ${(Math.round(xs) / 10).toFixed(1)}cm のびて、目もりは ${fmt(xs)}g を指しました。このばねは 10g で 1cm のびます（のびは重さに比例します）。`;
    } else {
      const disp = rk - tareV, settled = drop.landed && Math.abs(vk) < 3 && Math.abs(rk - onMass() * gE()) < .4 && Math.abs(tareV - tare) < .3 && fillV === fillT;
      show = fmt(disp) + 'g'; subL = '引いている入れ物（風袋）'; sub = fmt(tare) + 'g'; stL = '物の質量'; st = settled || S.item !== 'box' ? mr + 'g' : '？'; ok = settled;
      if (!settled) msg = fillV !== fillT ? '水の量が変わると、針も動きます…' : '針がゆれています…';
      else if (S.item === 'cup' && !tare && !fillT) msg = `空のコップをのせました（${fmt(disp)}g）。「0にする」をおすと、表示が0にもどります。そのあと水を入れると、水だけの重さが分かります。`;
      else if (S.item === 'cup' && tare && !fillT) msg = '表示が0になりました。「💧 水を入れる」をおしてみましょう。';
      else if (S.item === 'cup' && tare && fillT) msg = `水だけの重さは ${fmt(disp)}g です。コップの重さ（${fmt(tare)}g）は引かれています。`;
      else if (tare) msg = `表示は ${fmt(disp)}g です（「0にする」で ${fmt(tare)}g を引いています）。物を下ろすと、マイナスの表示になります。`;
      else msg = `台ばかりの表示は ${fmt(disp)}g です。`;
      if (S.moon && settled) msg += ' 🌙 月では、表示は地球の約6分の1になります。物そのものの量（質量）は変わっていません。';
    }
    if (flashNote) { msg = flashNote + ' ' + msg; }
    const key = [msg, show, sub, subL, st, stL, ok, ops].join('|'); if (key === uiKey) return; uiKey = key;
    $('hkMsg').textContent = msg; $('mShow').textContent = show; $('mSub').textContent = sub; $('mSubL').textContent = subL; $('mState').textContent = st; $('mStateL').textContent = stL;
    $('mOps').textContent = S.mode === 'tenbin' ? ops + '回' : '—'; $('mShowBox').classList.toggle('ok', ok);
  }

  // ---------- さわる ----------
  const pt = e => { const r = cv.getBoundingClientRect(); return { x: (e.clientX - r.left) / r.width * VW, y: (e.clientY - r.top) / r.height * VH }; };
  function hitWeight(p) {
    if (S.mode !== 'tenbin' || !G) return null; let best = null;
    for (const w of weights) {
      if (w.loc !== 'box' && w.loc !== 'pan') continue; const s = wSize(w.g);
      const inBox = w.loc === 'box', hw = inBox ? G.slotW / 2 : Math.max(s.w / 2 + 3, 13), top = inBox ? G.by : w.y - s.h - 14, bot = inBox ? G.by + G.bh : w.y + 12;
      if (p.x >= w.x - hw && p.x <= w.x + hw && p.y >= top && p.y <= bot && (!best || Math.abs(p.x - w.x) < Math.abs(p.x - best.x))) best = w;
    }
    return best;
  }
  cv.addEventListener('touchstart', e => { const t = e.touches[0]; if (t && hitWeight(pt(t))) e.preventDefault(); }, { passive: false });
  cv.addEventListener('pointerdown', e => {
    stopDemo(); const p = pt(e), w = hitWeight(p); if (!w) return;
    drag = { w, sx: p.x, sy: p.y, from: w.loc, moved: false, id: e.pointerId }; try { cv.setPointerCapture(e.pointerId); } catch (_) {}
  });
  cv.addEventListener('pointermove', e => {
    const p = pt(e);
    if (!drag) { cv.style.cursor = hitWeight(p) ? 'grab' : 'default'; return; }
    if (!drag.moved && Math.hypot(p.x - drag.sx, p.y - drag.sy) > 9) { drag.moved = true; drag.w.loc = 'drag'; balanced = false; cv.style.cursor = 'grabbing'; }
    if (drag.moved) { drag.w.x = p.x; drag.w.y = p.y + wSize(drag.w.g).h * .5; }
  });
  function endDrag(e, cancel) {
    if (!drag) return; const d = drag, w = d.w; drag = null; cv.style.cursor = 'default';
    if (!d.moved) { if (!cancel) toggleWeight(w, true); return; }
    const p = pt(e), overPan = !cancel && p.y < G.tY - 6 && Math.abs(p.x - G.rx) < G.panW / 2 + 44, dest = cancel ? d.from : (overPan ? 'pan' : 'box');
    if (dest !== d.from) { ops++; if (dest === 'pan') lastAdd = w.g; }
    w.loc = 'fly'; sendTo(w, dest, .22);
  }
  cv.addEventListener('pointerup', e => endDrag(e, false)); cv.addEventListener('pointercancel', e => endDrag(e, true));

  $('hkItems').innerHTML = ITEMS.map(o => `<button type="button" data-i="${o.id}">${o.e} ${o.name}</button>`).join('');
  $('hkItems').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; stopDemo(); flashNote = ''; setItem(b.dataset.i); });
  $('hkTabs').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; stopDemo(); flashNote = ''; setMode(b.dataset.m); });
  $('hkMoon').addEventListener('click', () => { stopDemo(); flashNote = ''; setMoon(!S.moon); });
  $('hkTare').addEventListener('click', () => { flashNote = ''; doTare(); });
  $('hkWater').addEventListener('click', () => { stopDemo(); flashNote = ''; fillT = fillT ? 0 : 1; balanced = false; syncUI(); });
  $('hkClay').addEventListener('click', () => { stopDemo(); clayShape = (clayShape + 1) % 4; pop = 1; flashNote = ['丸めました。', '平たくのばしました。', '細長くのばしました。', '3つに分けました。'][clayShape] + '形を変えても、重さは変わりません。'; uiKey = ''; });
  $('hkNewBox').addEventListener('click', () => { stopDemo(); flashNote = ''; setItem('box'); });
  $('hkClear').addEventListener('click', () => { stopDemo(); weights.forEach(w => { if (w.loc === 'pan') sendTo(w, 'box'); }); });

  function shareText() {
    const it = IT[S.item], where = S.moon ? '月で' : '';
    if (S.mode === 'tenbin') return balanced ? `はかりシミュレーターの上皿てんびんで、${where}${it.name}を分銅 ${wsum()}g とつり合わせました（操作 ${ops}回）⚖️` : `はかりシミュレーターの上皿てんびんで、${it.name}の重さをはかっています⚖️`;
    if (S.mode === 'bane') return `はかりシミュレーターのばねばかりに${where}${it.name}をつるしたら、目もりは ${fmt(xs)}g でした🌀`;
    return `はかりシミュレーターの台ばかりに${where}${it.name}をのせたら、表示は ${fmt(rk - tareV)}g でした⚖️`;
  }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { const b = $('copyBtn'), t = b.textContent; try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); b.textContent = 'コピーしました'; } catch (e) { b.textContent = 'コピーできませんでした'; } setTimeout(() => { b.textContent = t; }, 1600); });

  // ---------- 動かす ----------
  let tPrev = performance.now();
  function loop(now) {
    const dt = Math.min(.05, Math.max(0, (now - tPrev) / 1000)); tPrev = now;
    if (cssW || resize()) { let r = dt; while (r > 1e-4) { const h = Math.min(r, 1 / 60); tick(h); r -= h; } draw(); updateUI(); }
    requestAnimationFrame(loop);
  }
  window.addEventListener('resize', () => { cssW = 0; });
  if (window.ResizeObserver) new ResizeObserver(() => { cssW = 0; }).observe(cv);
  syncUI(); requestAnimationFrame(loop);
  window.__t = {
    step(sec) { if (!cssW) resize(); const n = Math.max(1, Math.round(sec * 60)); for (let i = 0; i < n; i++) tick(1 / 60); draw(); updateUI(); return this.s; },
    set(o) { stopDemo(); flashNote = ''; if (o.mode) setMode(o.mode); if (o.item) setItem(o.item); if ('moon' in o) setMoon(o.moon); if ('boxMass' in o) boxMass = o.boxMass; if ('water' in o) { fillT = o.water ? 1 : 0; syncUI(); } return this.s; },
    addWeight(g) { stopDemo(); const w = weights.find(w => w.g === g && w.loc === 'box'); if (!w) return false; if (!G) G = geo(); placeWeights(); toggleWeight(w, true); return true; },
    removeWeight(g) { stopDemo(); const w = weights.find(w => w.g === g && w.loc === 'pan'); if (!w) return false; toggleWeight(w, true); return true; },
    tare() { doTare(); return this.s; },
    where(g, loc) { const w = weights.find(w => w.g === g && (!loc || w.loc === loc)); if (!w || !G) return null; const r = cv.getBoundingClientRect(); return { x: r.left + w.x / VW * r.width, y: r.top + (w.y - wSize(w.g).h * .4) / VH * r.height, loc: w.loc }; },
    pan() { const r = cv.getBoundingClientRect(); return { x: r.left + G.rx / VW * r.width, y: r.top + (G.rpY - 30) / VH * r.height }; },
    get s() {
      const reading = S.mode === 'tenbin' ? (balanced ? wsum() : null) : S.mode === 'bane' ? xs : rk - tareV;
      const nums = [th, om, xs, vs, rk, vk, tareV, moonT, drop.y, fillV].concat(weights.map(w => w.x + w.y));
      return { mode: S.mode, item: S.item, moon: S.moon, moonT, mass: itemMass(), onMass: onMass(), wsum: wsum(), angle: th * 180 / Math.PI, reading, ext_cm: xs / 10, balanced, ops, tare, demo: demo.on, rated, narrow, nan: nums.some(v => !isFinite(v)) };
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
    <p class="hk-note" style="font-weight:400">{esc(NOTE)}</p>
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
