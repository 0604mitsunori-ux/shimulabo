// 元のページのプログラム（計算・つまみ・グラフ）。scripts/renew_yougan_ondo.py が作る
export const g = {};
(() => {
  'use strict';
  const D = {"NAME": "溶岩は何度？シミュレーター", "K": {"N": 200, "DT": 0.004166666666666667, "Q": 0.00072, "ERUPT": 13.0, "FREEZE": 600, "COOL": 24.0, "CBASE": 0.35, "HREF": 0.012, "G": 150.0, "MOB": {"basalt": 1.0, "andesite": 0.5, "rhyolite": 0.4}, "YIELD": {"basalt": 0.03, "andesite": 0.15, "rhyolite": 0.32}, "HMIN": {"basalt": 0.0035, "andesite": 0.008, "rhyolite": 0.014}, "FOUNT": {"basalt": 1.0, "andesite": 0.42, "rhyolite": 0.1}, "SLOPES": {"gentle": 0.055, "steep": 0.2}, "SLOPE0": "steep", "VXMAX": 1.5, "CRUST": 170, "GLOW": 7.0, "TH_NEAR": 1600, "TH_FAR": 6000, "T3_MIN": 700, "T3_MAX": 1250}, "TYPES": [{"id": "basalt", "name": "玄武岩質", "nick": "さらさら", "lo": 1100, "hi": 1250, "t0": 1170, "t0src": "ハワイ・キラウエア火山の溶岩（USGS）", "visc": "弱い", "shape": "たて状火山", "shapeD": "うすく広がって、平たい山になりやすい", "speed": "急な斜面で先の速さは最大で時速10kmほど、ゆるい斜面ではふつう時速1kmより遅い（USGS）", "src": "USGS カリフォルニア火山観測所"}, {"id": "andesite", "name": "安山岩質", "nick": "中くらい", "lo": 900, "hi": 1100, "t0": 1000, "t0src": "はばのまん中（設定）", "visc": "中くらい", "shape": "成層火山", "shapeD": "あつい流れになり、円すいの形の山になりやすい", "speed": "1時間に数kmほどで、火口から8kmより先まで流れることは、めったにない（USGS）", "src": "USGS 火山ハザードプログラム用語集"}, {"id": "rhyolite", "name": "流紋岩質", "nick": "ねばねば", "lo": 700, "hi": 1000, "t0": 800, "t0src": "2つの資料のはばのさかい目（設定）", "visc": "強い", "shape": "溶岩ドーム", "shapeD": "ほとんど流れず、火口の上にもり上がる", "speed": "溶岩ドームをつくる流れは、ふつう1時間に数mより遅い（USGS）", "src": "産総研 地質調査総合センター／USGS"}], "TH": [{"id": "bath", "e": "🛁", "n": "おふろのお湯", "lo": 41, "hi": 41, "t": "41℃以下", "s": "消費者庁", "d": "消費者庁は、おふろのお湯は41度以下をめやすに、とよびかけています。", "kind": "life"}, {"id": "boil", "e": "🫖", "n": "ふっとうするお湯", "lo": 99.974, "hi": 99.974, "t": "約100℃", "s": "PubChem", "d": "水がふっとうする温度は99.974℃（1気圧）。約100℃です。", "kind": "life"}, {"id": "oven", "e": "🍪", "n": "家のオーブン", "lo": 260, "hi": 260, "t": "260℃ほど", "s": "USGS", "d": "USGSの記事では、ふつうのオーブンは260℃ほどまで、と紹介されています。", "kind": "life"}, {"id": "pizza", "e": "🍕", "n": "まきのピザがま", "lo": 370, "hi": 540, "t": "370〜540℃", "s": "USGS", "d": "USGSの記事では、まきで焼くピザがまは370〜540℃ではたらき、1〜2分でピザが焼ける、と紹介されています。", "kind": "life"}, {"id": "wood", "e": "🪵", "n": "木が燃え出す", "lo": 420, "hi": 460, "t": "約420〜460℃", "s": "林野庁の資料", "d": "木は、火を近づけなくても、約420〜460℃前後まで熱くなると燃え出します（発火点）。", "kind": "life"}, {"id": "aluminum", "e": "🥫", "n": "アルミニウムがとける", "lo": 660.29, "hi": 660.29, "t": "660.29℃", "s": "PubChem", "d": "アルミニウムがとける温度（融点）は660.29℃です。", "kind": "metal"}, {"id": "rhyolite", "e": "🌋", "n": "流紋岩質の溶岩", "lo": 700, "hi": 1000, "t": "700〜1,000℃", "s": "産総研・USGS", "d": "ねばねばの溶岩。産総研は流紋岩質マグマを800〜700℃、USGSはケイ素の多いマグマの噴火温度を800〜1,000℃くらいとしています。", "kind": "lava"}, {"id": "andesite", "e": "🌋", "n": "安山岩質の溶岩", "lo": 900, "hi": 1100, "t": "900〜1,100℃", "s": "USGS", "d": "中くらいのねばりけ。USGSの用語集では、安山岩は900〜1,100℃でふき出します。", "kind": "lava"}, {"id": "gold", "e": "🥇", "n": "金がとける", "lo": 1064.18, "hi": 1064.18, "t": "1,064.18℃", "s": "PubChem", "d": "金がとける温度（融点）は1,064.18℃です。", "kind": "metal"}, {"id": "basalt", "e": "🌋", "n": "玄武岩質の溶岩", "lo": 1100, "hi": 1250, "t": "1,100〜1,250℃", "s": "USGS", "d": "さらさらの溶岩。USGSによると、玄武岩などのマグマの噴火温度は1,100〜1,250℃にもなります。ハワイのキラウエア火山の溶岩は約1,170℃です。", "kind": "lava"}, {"id": "glass", "e": "🫙", "n": "ガラスの原料をとかす", "lo": 1320, "hi": 1320, "t": "約1,320℃", "s": "USGS", "d": "USGSの記事では、原料をとかしてガラスにするのは約1,320℃、と紹介されています。", "kind": "life"}, {"id": "candle", "e": "🕯️", "n": "ろうそくの炎", "lo": 1400, "hi": 1400, "t": "最高1,400℃", "s": "NISTの論文", "d": "ろうそくの炎のいちばん熱い所は1,400℃（NISTの研究者の論文にある表の数字）。溶岩より熱いのです。", "kind": "life"}, {"id": "iron", "e": "🔩", "n": "鉄がとける", "lo": 1538.0, "hi": 1538.0, "t": "約1,538℃", "s": "PubChem", "d": "鉄がとける温度（融点）は約1,538℃です。", "kind": "metal"}, {"id": "quartz", "e": "💎", "n": "石英（水晶）がとける", "lo": 1710, "hi": 1736, "t": "約1,710〜1,736℃", "s": "PubChem", "d": "砂や水晶のおもな成分の二酸化ケイ素（石英）がとける温度は、約1,710〜1,736℃（結晶の形でちがいます）。", "kind": "metal"}, {"id": "tungsten", "e": "💡", "n": "タングステンがとける", "lo": 3422.0, "hi": 3422.0, "t": "約3,422℃", "s": "PubChem", "d": "タングステンという金属がとける温度（融点）は約3,422℃です。", "kind": "metal"}, {"id": "sun", "e": "☀️", "n": "太陽の表面", "lo": 5500, "hi": 5500, "t": "約5,500℃", "s": "NASA", "d": "NASAによると、太陽の表面（光球）は約5,500℃です。", "kind": "life"}], "ITEMS": [{"id": "water", "e": "💧", "n": "水", "lo": 99.974, "hi": 99.974, "kind": "boil", "t": "ふっとうする温度 99.974℃（約100℃）", "s": "PubChem"}, {"id": "wood", "e": "🪵", "n": "木", "lo": 420, "hi": 460, "kind": "burn", "t": "燃え出す温度 約420〜460℃", "s": "林野庁の資料"}, {"id": "tin", "e": "🥄", "n": "すず", "lo": 231.93, "hi": 231.93, "kind": "melt", "t": "とける温度 231.93℃", "s": "PubChem"}, {"id": "lead", "e": "⚓", "n": "なまり", "lo": 327.46, "hi": 327.46, "kind": "melt", "t": "とける温度 327.46℃", "s": "PubChem"}, {"id": "aluminum", "e": "🥫", "n": "アルミニウム", "lo": 660.29, "hi": 660.29, "kind": "melt", "t": "とける温度 660.29℃", "s": "PubChem"}, {"id": "silver", "e": "🥈", "n": "銀", "lo": 961.78, "hi": 961.78, "kind": "melt", "t": "とける温度 961.78℃", "s": "PubChem"}, {"id": "gold", "e": "🥇", "n": "金", "lo": 1064.18, "hi": 1064.18, "kind": "melt", "t": "とける温度 1,064.18℃", "s": "PubChem"}, {"id": "copper", "e": "🥉", "n": "銅", "lo": 1084.62, "hi": 1084.62, "kind": "melt", "t": "とける温度 1,084.62℃", "s": "PubChem"}, {"id": "iron", "e": "🔩", "n": "鉄", "lo": 1538.0, "hi": 1538.0, "kind": "melt", "t": "とける温度 約1,538℃", "s": "PubChem"}, {"id": "quartz", "e": "💎", "n": "石英（石の成分）", "lo": 1710, "hi": 1736, "kind": "melt", "t": "とける温度 約1,710〜1,736℃", "s": "PubChem"}, {"id": "tungsten", "e": "💡", "n": "タングステン", "lo": 3422.0, "hi": 3422.0, "kind": "melt", "t": "とける温度 約3,422℃", "s": "PubChem"}]}, K = D.K, TY = {}; D.TYPES.forEach(t => { TY[t.id] = t; });
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const TAU = Math.PI * 2;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  let RM = !!(MQ && MQ.matches); if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { RM = e.matches; });
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  const nf = (v, d) => (+v).toLocaleString('ja-JP', { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 });
  const hash = n => { let x = (n * 2654435761) >>> 0; x ^= x >>> 15; x = Math.imul(x, 2246822519) >>> 0; x ^= x >>> 13; return (x >>> 0) / 4294967296; };
  function fit(c) { const w = c.clientWidth || 640, h = c.clientHeight || 360, d = Math.min(2, window.devicePixelRatio || 1); if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); } const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); return [w, h, g]; }
  function rr(g, x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }

  // ---------- 色と温度（600℃より上は USGS の説明：黄 1000〜1200・オレンジ 800〜1000・赤 600〜800。下は設定） ----------
  const CS = [[450, [28, 24, 23]], [600, [92, 20, 16]], [700, [186, 30, 24]], [800, [236, 70, 22]], [900, [255, 122, 26]], [1000, [255, 172, 44]], [1100, [255, 214, 72]], [1250, [255, 244, 170]]];
  function rgbT(T) { if (T <= CS[0][0]) return CS[0][1]; for (let i = 1; i < CS.length; i++) if (T <= CS[i][0]) { const a = CS[i - 1], b = CS[i], u = (T - a[0]) / (b[0] - a[0]); return a[1].map((v, k) => Math.round(v + (b[1][k] - v) * u)); } return CS[CS.length - 1][1]; }
  const colT = T => { const c = rgbT(T); return 'rgb(' + c[0] + ',' + c[1] + ',' + c[2] + ')'; };
  const colName = T => T >= 1000 ? '黄色' : T >= 800 ? 'オレンジ色' : T >= 600 ? '赤色' : '暗い色';

  // =====================================================================
  // ① 温度計
  // =====================================================================
  const TH = D.TH.slice().sort((a, b) => (a.lo + a.hi) - (b.lo + b.hi));
  const th = { mode: 'near', sel: 'basalt', level: 0, target: 0, boxes: [], raf: 0, t: 0 };
  const thItem = id => TH.find(x => x.id === id);
  const thMax = () => th.mode === 'near' ? K.TH_NEAR : K.TH_FAR;
  const cvT = $('yoTh');
  function drawTh() {
    const [w, h, g] = fit(cvT), max = thMax(), padT = 34, padB = 30, tx = 50, tw = 20, y = v => h - padB - clamp(v / max, 0, 1) * (h - padT - padB);
    g.clearRect(0, 0, w, h); g.fillStyle = '#fffdf9'; g.fillRect(0, 0, w, h);
    // 目もり
    const stepT = th.mode === 'near' ? 200 : 1000;
    g.font = '700 11px ' + FONT; g.textAlign = 'right'; g.textBaseline = 'middle';
    for (let v = 0; v <= max; v += stepT) { g.strokeStyle = '#e7e1d8'; g.lineWidth = 1; g.beginPath(); g.moveTo(tx - 4, y(v)); g.lineTo(w - 6, y(v)); g.stroke(); g.fillStyle = '#6b7280'; g.fillText(nf(v), tx - 8, y(v)); }
    g.textAlign = 'left'; g.fillStyle = '#6b7280'; g.fillText('℃', 6, padT - 20);
    // 管
    g.fillStyle = '#f1ede6'; rr(g, tx, padT - 8, tw, h - padT - padB + 16, tw / 2); g.fill(); g.strokeStyle = '#c9c1b4'; g.lineWidth = 1.5; g.stroke();
    const ly = y(th.level), gr = g.createLinearGradient(0, y(0), 0, y(max));
    gr.addColorStop(0, '#60a5fa'); gr.addColorStop(clamp(300 / max, 0, 1), '#f59e0b'); gr.addColorStop(clamp(800 / max, 0, 1), '#ef4444'); gr.addColorStop(clamp(1250 / max, 0, 1), '#fb923c'); gr.addColorStop(1, '#fde047');
    g.save(); rr(g, tx + 3, padT - 5, tw - 6, h - padT - padB + 10, (tw - 6) / 2); g.clip(); g.fillStyle = gr; g.fillRect(tx, ly, tw, h); g.restore();
    g.fillStyle = '#3b82f6'; g.beginPath(); g.arc(tx + tw / 2, h - padB + 10, 13, 0, TAU); g.fill(); g.strokeStyle = '#c9c1b4'; g.stroke();
    // 溶岩のおび
    const pul = RM ? 0.5 : 0.5 + 0.5 * Math.sin(th.t * 3);
    for (const it of TH) if (it.kind === 'lava') { const y1 = y(it.hi), y2 = y(it.lo), on = it.id === th.sel; g.fillStyle = 'rgba(251,146,60,' + (on ? 0.3 + 0.14 * pul : 0.13) + ')'; g.fillRect(tx + tw + 2, y1, w - tx - tw - 8, Math.max(2, y2 - y1)); }
    // ラベルのならべ方
    const bx = tx + tw + 12, lx = bx + 26, gap = 22, items = TH.slice().reverse().map(it => ({ it, vy: y((it.lo + it.hi) / 2), over: it.lo > max }));
    let prev = padT - 12; for (const o of items) { o.ly = Math.max(o.vy, prev + gap); prev = o.ly; }
    let nxt = h - 6; for (let i = items.length - 1; i >= 0; i--) { items[i].ly = Math.min(items[i].ly, nxt - gap); nxt = items[i].ly; }
    th.boxes = [];
    for (const o of items) {
      const it = o.it, on = it.id === th.sel, lava = it.kind === 'lava', col = lava ? '#c2410c' : it.kind === 'metal' ? '#475569' : '#0f766e';
      // はば or 点
      if (!o.over) { if (it.hi > it.lo) { g.fillStyle = col; rr(g, bx - 4, y(it.hi), 6, Math.max(3, y(it.lo) - y(it.hi)), 3); g.fill(); } else { g.fillStyle = col; g.beginPath(); g.arc(bx - 1, o.vy, 3.5, 0, TAU); g.fill(); } }
      g.strokeStyle = on ? col : 'rgba(100,116,139,.45)'; g.lineWidth = on ? 1.8 : 1; g.beginPath(); g.moveTo(bx + 4, o.over ? padT - 6 : o.vy); g.lineTo(lx - 4, o.ly); g.stroke();
      const txt = (o.over ? '↑ ' : '') + it.e + ' ' + it.n + '　' + it.t; g.font = (on ? '900 ' : '700 ') + '12.5px ' + FONT;
      const mw = w - lx - 8, tw2 = Math.min(mw, g.measureText(txt).width);
      if (on) { g.fillStyle = lava ? '#ffedd5' : '#eef2f7'; rr(g, lx - 5, o.ly - 10, tw2 + 10, 20, 8); g.fill(); g.strokeStyle = col; g.lineWidth = 1.5; g.stroke(); }
      g.fillStyle = on ? '#1f2937' : lava ? '#9a3412' : '#374151'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(txt, lx, o.ly + 0.5, mw);
      th.boxes.push({ id: it.id, x: lx - 8, y: o.ly - gap / 2, w: mw + 16, h: gap });
    }
    // えらんだ温度の線
    const s = thItem(th.sel), sv = (s.lo + s.hi) / 2;
    if (s.lo <= max) { g.strokeStyle = '#dc2626'; g.lineWidth = 2; g.beginPath(); g.moveTo(tx - 3, ly); g.lineTo(tx + tw + 3, ly); g.stroke(); }
    g.font = '900 13px ' + FONT; g.fillStyle = '#7c2d12'; g.textAlign = 'right'; g.textBaseline = 'top'; g.fillText(th.mode === 'near' ? '目もり 0〜' + nf(K.TH_NEAR) + '℃' : '目もり 0〜' + nf(K.TH_FAR) + '℃', w - 8, 8);
    return sv;
  }
  function thLoop(ts) { th.raf = 0; const dt = th.last ? Math.min(0.05, (ts - th.last) / 1000) : 1 / 60; th.last = ts; th.t += dt;
    const d = th.target - th.level; th.level = Math.abs(d) < 1 ? th.target : th.level + d * Math.min(1, dt * 6); drawTh();
    if (th.level !== th.target || (!RM && th.t < th.until)) th.raf = requestAnimationFrame(thLoop); else th.last = 0; }
  function thSelect(id, quiet) {
    const it = thItem(id); if (!it) return; th.sel = id; th.target = Math.min((it.lo + it.hi) / 2, thMax()); if (RM) th.level = th.target; th.until = th.t + 2.2;
    $('yoThNote').textContent = it.e + ' ' + it.n + '：' + it.t + '。' + it.d + '（出どころ：' + it.s + '）' + (it.lo > thMax() ? ' 目もりを「太陽まで」にすると、場所が分かります。' : '');
    for (const b of $('yoThMode').querySelectorAll('button')) b.classList.toggle('on', b.dataset.m === th.mode);
    if (!th.raf) th.raf = requestAnimationFrame(thLoop);
  }
  function thMode(m) { th.mode = m === 'far' ? 'far' : 'near'; thSelect(th.sel); }
  cvT.addEventListener('click', e => { const r = cvT.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; for (const b of th.boxes) if (x >= b.x && x <= b.x + b.w && y >= b.y && y <= b.y + b.h) { thSelect(b.id); return; } });
  $('yoThMode').addEventListener('click', e => { const b = e.target.closest('button'); if (b) thMode(b.dataset.m); });
  const thStep = d => { const i = TH.findIndex(x => x.id === th.sel); thSelect(TH[clamp(i + d, 0, TH.length - 1)].id); };
  $('yoThPrev').addEventListener('click', () => thStep(-1)); $('yoThNext').addEventListener('click', () => thStep(1));

  // =====================================================================
  // ② 溶岩を流す（山を横から切った形。計算のしかたは設定）
  // =====================================================================
  const N = K.N, dx = 1 / N, C = N >> 1;
  const b0 = new Float32Array(N), b = new Float32Array(N), hh = new Float32Array(N), TT = new Float32Array(N), heat = new Float32Array(N), fl = new Float32Array(N);
  const st = { type: 'basalt', temp: TY.basalt.t0, slope: K.SLOPE0, t: 0, te: 0, erupting: false, run: false, done: false, count: 0, anim: 0, probe: null };
  let trees = [], strata = [], sparks = [], puffs = [];
  function terrain() {
    const Hb = K.SLOPES[st.slope];
    for (let i = 0; i < N; i++) { const x = (i + 0.5) / N, d = Math.abs(x - 0.5) / 0.5; b0[i] = Hb * Math.max(0, 1 - d) + 0.004 * Math.sin(x * 37) * (1 - d) + 0.0025 * Math.sin(x * 91 + 1); if (b0[i] < 0) b0[i] = 0; b[i] = b0[i]; hh[i] = 0; TT[i] = 0; heat[i] = 0; }
    trees = [0.06, 0.12, 0.19, 0.26, 0.33, 0.39, 0.61, 0.67, 0.74, 0.81, 0.88, 0.94].map((x, k) => ({ x, i: Math.floor(x * N), s: 0.75 + hash(k + 3) * 0.5, state: 0, t: 0 }));
    strata = []; sparks = []; puffs = [];
    st.t = 0; st.te = 0; st.erupting = false; st.run = false; st.done = false; st.count = 0;
  }
  const fT = (T, ty) => Math.sqrt(clamp((T - K.FREEZE) / (ty.hi - K.FREEZE), 0, 1));
  function step(dt) {
    const ty = TY[st.type], Y = K.YIELD[st.type] * dx, M = K.MOB[st.type], hmin = K.HMIN[st.type];
    if (st.erupting) {
      const add = K.Q * dt / (3 * dx);
      for (let i = C - 1; i <= C + 1; i++) { const nh = hh[i] + add; TT[i] = (TT[i] * hh[i] + st.temp * add) / nh; hh[i] = nh; }
      st.te += dt; if (st.te >= K.ERUPT) st.erupting = false;
    }
    for (let i = 0; i < N - 1; i++) {
      const d = (b[i] + hh[i]) - (b[i + 1] + hh[i + 1]), up = d > 0 ? i : i + 1, ad = Math.abs(d) - Y; fl[i] = 0;
      if (ad > 0 && hh[up] > hmin) { const a = Math.min((hh[up] - hmin * 0.5) * 0.5, ad * 0.5) * Math.min(1, M * fT(TT[up], ty) * dt * K.G); fl[i] = d > 0 ? a : -a; }
    }
    for (let i = 0; i < N - 1; i++) {
      const a = Math.abs(fl[i]); if (a <= 0) continue; const up = fl[i] > 0 ? i : i + 1, dn = fl[i] > 0 ? i + 1 : i, m = Math.min(a, hh[up]);
      TT[dn] = (TT[dn] * hh[dn] + TT[up] * m) / (hh[dn] + m); hh[dn] += m; hh[up] -= m;
    }
    hh[0] = 0; hh[N - 1] = 0;
    let liquid = 0;
    for (let i = 0; i < N; i++) {
      if (hh[i] > 1e-7) {
        TT[i] -= K.COOL * dt * (K.CBASE + K.HREF / (hh[i] + K.HREF));
        if (TT[i] <= K.FREEZE) { b[i] += hh[i]; hh[i] = 0; heat[i] = 1; } else liquid += hh[i];
      } else { hh[i] = 0; if (heat[i] > 0) heat[i] = Math.max(0, heat[i] - dt / K.GLOW); }
    }
    for (const tr of trees) { if (tr.state === 0 && (hh[tr.i] > 0.0015 || b[tr.i] - b0[tr.i] > 0.0015)) { tr.state = 1; tr.t = 0; } else if (tr.state === 1) { tr.t += dt; if (tr.t > 2.4) tr.state = 2; } }
    st.t += dt;
    if (!st.erupting && liquid < 1e-6) { st.run = false; st.done = true; strata.push(Float32Array.from(b)); if (strata.length > 10) strata.shift(); }
  }
  function measure() {
    let lo = -1, hi = -1, tmax = 0, liquid = 0, top = 0;
    for (let i = 0; i < N; i++) { if (hh[i] > 1e-4 || b[i] - b0[i] > 1e-4) { if (lo < 0) lo = i; hi = i; } if (hh[i] > 1e-4) { liquid += hh[i] * dx; if (TT[i] > tmax) tmax = TT[i]; } }
    for (let i = C - 2; i <= C + 2; i++) top = Math.max(top, b[i] + hh[i] - b0[i]);
    const width = lo < 0 ? 0 : (hi - lo + 1) / N;
    return { width, widthPct: +(width * 100).toFixed(1), top, topPct: +(top * 100).toFixed(1), flat: top > 1e-4 ? +(width / top).toFixed(1) : 0, tmax: Math.round(tmax), liquid, edge: lo >= 0 && (lo <= 1 || hi >= N - 2) };
  }

  const drawFlow = () => {};
  function probeText(i) { return hh[i] > 1e-4 ? 'ここ：約' + nf(Math.round(TT[i] / 10) * 10) + '℃（' + colName(TT[i]) + '）' : b[i] - b0[i] > 1e-4 ? 'ここ：固まった岩（' + K.FREEZE + '℃より下）' : 'ここ：まだ溶岩は来ていない'; }

  // ---------- 表示 ----------
  let uiKey = '';
  function uiFlow(force) {
    const ty = TY[st.type], m = measure(), key = [st.type, st.temp, st.slope, st.erupting, st.run, st.done, st.count, m.widthPct, m.topPct, Math.round(m.tmax / 10)].join('|');
    if (!force && key === uiKey) return; uiKey = key;
    const stat = (k, v) => '<div><small>' + k + '</small><b>' + v + '</b></div>';
    $('yoStats').innerHTML = stat('いちばん熱い所', m.tmax ? '約' + nf(Math.round(m.tmax / 10) * 10) + '℃（' + colName(m.tmax) + '）' : st.count ? '固まった' : '—') + stat('広がったはば（設定）', '画面の' + m.widthPct + '%') + stat('火口につもった厚さ（設定）', '画面のはばの' + m.topPct + '%') + stat('平たさ（はば÷厚さ）', m.flat ? m.flat + '倍' : '—');
    $('yoTempT').textContent = nf(st.temp) + '℃（' + colName(st.temp) + 'に光る）';
    $('yoPlay').textContent = st.run ? '⏸ 止める' : st.paused ? '▶ つづきから' : st.count ? '▶ もう一度（上に重ねる）' : '▶ ふき出させる';
    for (const bt of $('yoType').querySelectorAll('button')) bt.classList.toggle('on', bt.dataset.t === st.type);
    for (const bt of $('yoSlope').querySelectorAll('button')) bt.classList.toggle('on', bt.dataset.s === st.slope);
    let note;
    if (st.run) note = ty.name + 'の溶岩（' + nf(st.temp) + '℃）が流れています。本物の速さのめやす：' + ty.speed + '。';
    else if (st.done) note = '流れが止まって、固まりました。' + ty.name + '（' + nf(st.temp) + '℃）は、画面のはばの' + m.widthPct + '%まで広がり、火口には' + m.topPct + '%ぶんの厚さでつもりました（' + st.count + '回ぶん・設定での結果）。' + ty.shapeD + '。これが「' + ty.shape + '」のもとになる流れ方です。' + (m.edge ? '溶岩は、画面のはしまでとどきました。' : '');
    else if (st.paused) note = '止めています。「▶ つづきから」で、また流れます。';
    else note = ty.name + '（' + ty.nick + '・ねばりけ ' + ty.visc + '）。ふき出す温度は' + nf(ty.lo) + '〜' + nf(ty.hi) + '℃（' + ty.src + '）。はじめの' + nf(ty.t0) + '℃は、' + ty.t0src + 'です。「▶ ふき出させる」をおしてください。';
    $('yoNote').textContent = note;
  }

  // ---------- ループ ----------
  let raf = 0, acc = 0;
  function frame(dt) { if (st.run) { acc += dt; let n = 0; while (acc >= K.DT && n < 16 && st.run) { step(K.DT); acc -= K.DT; n++; } if (n >= 16) acc = 0; } st.anim += dt; uiFlow(false); }   // 3Dの1コマごとに呼ばれる
  const wake = () => {};
  function runSync(sec) { let n = Math.round((sec || 60) / K.DT); while (n-- > 0 && st.run) step(K.DT); sparks = []; puffs = []; drawFlow(); uiFlow(true); }
  function erupt() { if (st.run) return; if (!st.paused) { st.erupting = true; st.te = 0; st.count++; st.done = false; } st.paused = false; st.run = true; if (RM) { runSync(90); return; } uiFlow(true); wake(); }
  function pause() { if (!st.run) return; st.run = false; st.paused = true; uiFlow(true); drawFlow(); }
  function resetFlow() { st.paused = false; terrain(); drawFlow(); uiFlow(true); }
  function setType(id, keepTemp) { if (!TY[id]) return; const ty = TY[id]; st.type = id; const sl = $('yoTemp'); sl.min = ty.lo; sl.max = ty.hi; if (!keepTemp) st.temp = ty.t0; st.temp = clamp(st.temp, ty.lo, ty.hi); sl.value = st.temp; st.paused = false; terrain(); drawFlow(); uiFlow(true); setT3(st.temp); if (thItem(id)) thSelect(id, true); }
  function setTemp(v) { const ty = TY[st.type]; st.temp = clamp(Math.round(+v), ty.lo, ty.hi); $('yoTemp').value = st.temp; uiFlow(true); drawFlow(); setT3(st.temp); }
  function setSlope(sn) { if (!(sn in K.SLOPES)) return; st.slope = sn; st.paused = false; terrain(); drawFlow(); uiFlow(true); }
  $('yoPlay').addEventListener('click', () => st.run ? pause() : erupt());
  $('yoReset').addEventListener('click', resetFlow);
  $('yoType').addEventListener('click', e => { const bt = e.target.closest('button'); if (bt) setType(bt.dataset.t); });
  $('yoSlope').addEventListener('click', e => { const bt = e.target.closest('button'); if (bt) setSlope(bt.dataset.s); });
  $('yoTemp').addEventListener('input', e => setTemp(e.target.value));
  document.addEventListener('visibilitychange', () => { if (document.hidden && st.run) pause(); });

  // =====================================================================
  // ③ 物をのせたら
  // =====================================================================
  const IT = {}; D.ITEMS.forEach(x => { IT[x.id] = x; });
  const d3 = { item: 'gold', T: TY.basalt.t0, t: 9, raf: 0, last: 0 };
  // 判定：とける温度（燃え出す温度）と、溶岩の温度をくらべるだけ（設定）
  function melts(id, T) {
    const it = IT[id]; if (!it) return null; T = +T;
    let code, verdict;
    if (it.kind === 'boil') { code = 'boil'; verdict = 'ふっとうして水蒸気になる'; }
    else if (it.kind === 'burn') { code = T >= it.hi ? 'burn' : T >= it.lo ? 'maybe' : 'no'; verdict = code === 'burn' ? '燃える' : code === 'maybe' ? '燃え出すかもしれない' : '燃えない'; }
    else { code = T >= it.hi ? 'melt' : T >= it.lo ? 'maybe' : 'no'; verdict = code === 'melt' ? 'とける' : code === 'maybe' ? 'とけはじめる' : 'とけない'; }
    return { id, name: it.n, lava: T, point: it.lo, pointHi: it.hi, diff: +(T - it.hi).toFixed(2), code, verdict, src: it.s };
  }
  const drawDrop = () => {};
  function uiDrop() {
    const r = melts(d3.item, d3.T), it = IT[d3.item], types = D.TYPES.filter(t => d3.T >= t.lo && d3.T <= t.hi).map(t => t.name).join('・');
    $('yoT3T').textContent = nf(d3.T) + '℃' + (types ? '（' + types + '）' : '');
    for (const b2 of $('yoItems').querySelectorAll('button')) b2.classList.toggle('on', b2.dataset.i === d3.item);
    let why;
    if (r.code === 'boil') why = '水がふっとうする温度（約100℃）より、溶岩はずっと熱いからです。USGSによると、溶岩が水に入ると、水がはげしくふっとうして、とけた溶岩のしぶきが飛びちることがあります。';
    else if (it.kind === 'burn') why = '木が燃え出す温度は約' + nf(it.lo) + '〜' + nf(it.hi) + '℃前後（林野庁の資料）。溶岩の' + nf(d3.T) + '℃は、それより' + nf(d3.T - it.hi) + '℃高い温度です。';
    else if (r.code === 'melt') why = it.n + 'が' + it.t + '。溶岩の' + nf(d3.T) + '℃のほうが、' + nf(r.diff, r.diff % 1 ? 2 : 0) + '℃高いので、とける計算です。';
    else if (r.code === 'maybe') why = it.n + 'が' + it.t + '。溶岩の' + nf(d3.T) + '℃は、そのはばの中です。';
    else why = it.n + 'が' + it.t + '。溶岩の' + nf(d3.T) + '℃は、それより' + nf(-r.diff, r.diff % 1 ? 2 : 0) + '℃低いので、とけません。熱くはなります。';
    $('yoRes').innerHTML = '<div class="v' + (r.code === 'no' ? ' no' : '') + '">' + it.e + ' ' + it.n + ' → ' + r.verdict + '</div><p>' + why + '（出どころ：' + it.s + '）</p>';
  }
  function pick(id) { if (!IT[id]) return; d3.item = id; d3.t = RM ? 9 : 0; uiDrop(); d3.n = (d3.n || 0) + 1; }
  function setT3(v) { d3.T = clamp(Math.round(+v), K.T3_MIN, K.T3_MAX); $('yoT3').value = d3.T; uiDrop(); if (!d3.raf) drawDrop(); }
  $('yoItems').addEventListener('click', e => { const b2 = e.target.closest('button'); if (b2) pick(b2.dataset.i); });
  $('yoT3').addEventListener('input', e => setT3(e.target.value));

  // ---------- シェア ----------
  const shareText = () => { const ty = TY[st.type], g1 = melts('gold', st.temp), i1 = melts('iron', st.temp); return '溶岩は何度？ ' + ty.name + 'の溶岩は' + nf(ty.lo) + '〜' + nf(ty.hi) + '℃。' + nf(st.temp) + '℃の溶岩に、金は「' + g1.verdict + '」、鉄は「' + i1.verdict + '」でした｜' + D.NAME; };
  function flashMsg(s) { const b2 = $('copyBtn'), o = b2.textContent; b2.textContent = s; setTimeout(() => b2.textContent = o, 1600); }

  let rz = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { drawTh(); if (!raf) drawFlow(); if (!d3.raf) drawDrop(); }, 120); });
  terrain(); setType('basalt'); th.level = 0; thSelect('basalt'); pick('gold');

  // ---------- テスト用 ----------
  Object.defineProperties(g, Object.getOwnPropertyDescriptors({ st, K, N, C, TY, D, IT, d3, b0, b, hh, TT, heat, get strata() { return strata; }, get trees() { return trees; }, get RM() { return RM; }, step, measure, melts, probeText, colName, rgbT, nf, erupt, pause, resetFlow, setType, setTemp, setSlope, pick, setT3, frame, uiFlow, shareText }));
  window.__t = {
    D, melts, colT, colName, measure,
    lava(id, temp) { if (id) setType(id); if (temp != null) setTemp(temp); const ty = TY[st.type]; return { id: ty.id, name: ty.name, lo: ty.lo, hi: ty.hi, t0: ty.t0, temp: st.temp, color: colName(st.temp), visc: ty.visc, shape: ty.shape, speed: ty.speed, mob: K.MOB[ty.id], yield: K.YIELD[ty.id] }; },
    temp(v) { setTemp(v); return st.temp; },
    slope(sn) { setSlope(sn); return st.slope; },
    erupt() { erupt(); return this.s; }, pause() { pause(); return this.s; }, reset() { resetFlow(); return this.s; },
    run(sec) { if (!st.run) { st.paused = false; st.erupting = true; st.te = 0; st.count++; st.done = false; st.run = true; } runSync(sec || 90); return this.s; },
    probe(x) { st.probe = x; drawFlow(); return probeText(clamp(Math.floor(x * N), 0, N - 1)); },
    pick(id, T) { if (T != null) setT3(T); pick(id); d3.t = 9; drawDrop(); return melts(d3.item, d3.T); },
    thermo(id, mode) { if (mode) thMode(mode); if (id) thSelect(id); th.level = th.target; drawTh(); return { sel: th.sel, mode: th.mode, level: th.level, note: $('yoThNote').textContent, boxes: th.boxes.length }; },
    get s() { const m = measure(); return Object.assign({ type: st.type, temp: st.temp, slope: st.slope, t: +st.t.toFixed(2), erupting: st.erupting, run: st.run, done: st.done, count: st.count, reducedMotion: RM, running: !!raf, note: $('yoNote').textContent, stats: $('yoStats').textContent, share: shareText(), res: $('yoRes').textContent }, m); },
  };
})();
