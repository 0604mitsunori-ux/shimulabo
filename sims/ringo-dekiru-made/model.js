// 元のページのプログラム（計算・つまみ・グラフ）。scripts/renew_ringo_dekiru_made.py が作る
export const g = {};
(() => {
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const ease = t => t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
  const sm = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const D = {"cum": [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334], "v": {"fuji": {"n": "ふじ", "kind": "晩生種", "bud": "04-06", "leaf": "04-16", "bloom": "05-06", "full": "05-11", "fall": "05-15", "harvest": "11-04", "color": "09-25", "size": [["06-01", 1.6], ["06-21", 3.6], ["07-01", 4.3], ["07-21", 5.6], ["08-21", 7.2], ["09-11", 8.0], ["10-01", 8.5], ["10-21", 8.8], ["11-01", 8.9]], "wK": 0.505, "thin": 4, "harvestTxt": "11月上旬ごろ（遅くとも11月15日までに）"}, "tsugaru": {"n": "つがる", "kind": "早生種", "bud": "04-05", "leaf": "04-18", "bloom": "05-06", "full": "05-11", "fall": "05-16", "harvest": "09-07", "color": "08-12", "size": [["06-01", 1.9], ["06-21", 4.0], ["07-01", 4.8], ["07-21", 6.5], ["08-21", 8.2], ["09-11", 8.9]], "wK": 0.4498, "thin": 3.5, "harvestTxt": "9月上旬〜中旬"}}, "pol": {"fuji": "ふじ", "tsugaru": "つがる", "ourin": "王林", "jona": "ジョナゴールド"}};
  const MD = s => { const [m, d] = s.split('-').map(Number); return D.cum[m - 1] + d - 1; };
  const dateJ = x => { const n = clamp(Math.floor(x), 0, 364); let m = 0; while (m < 11 && D.cum[m + 1] <= n) m++; return (m + 1) + '月' + (n - D.cum[m] + 1) + '日'; };
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  const EFONT = '"Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif';

  // ---------- 品種ごとの日付（年の初めから何日目） ----------
  const V = {};
  for (const k in D.v) {
    const o = D.v[k], q = { k, n: o.n, kind: o.kind, thin: o.thin, wK: o.wK, harvestTxt: o.harvestTxt };
    for (const f of ['bud', 'leaf', 'bloom', 'full', 'fall', 'harvest', 'color']) q[f] = MD(o[f]);
    q.size = o.size.map(([d, c]) => [MD(d), c]);
    q.thinA = q.fall + 10; q.thinB = q.fall + 15; q.thinC = q.fall + 45;   // 一つ成り摘果（落花10〜15日後）→仕上げ摘果
    V[k] = q;
  }
  const LEAF_Y = MD('11-01'), LEAF_F0 = MD('11-08'), LEAF_F1 = MD('11-30');    // 黄葉・落葉（めやす）
  const SNOW_OFF0 = MD('03-15'), SNOW_OFF1 = MD('04-08'), SNOW_ON0 = MD('12-01'), SNOW_ON1 = MD('12-22'); // 雪（めやす）
  const SNOWFALL_END = MD('03-10'), SNOWFALL_START = MD('11-25');
  const PRUNE0 = MD('01-25'), PRUNE1 = MD('03-31');
  const POL = D.pol, PK = Object.keys(POL);
  const compat = (v, p) => p !== v && p !== 'jona';

  const st = { v: 'fuji', day: 0, run: false, spd: 'auto', pol: 'tsugaru', thin: 'std', askPol: true, askThin: true, cut: 0, cutRun: false, cutCol: true, cutX: false, g: 'seed', gt: 0, gRun: false };
  let T = 0, dirty = true, card = { until: -1 }, prevDay = 0, lastStage = '';

  // ---------- 木の形（一度だけ作る） ----------
  const SEG = [], CL = [], LV = [];
  (function makeTree() {
    const R = rng(11);
    function br(x, y, a, len, w, dep) {
      const x2 = x + Math.sin(a) * len, y2 = y - Math.cos(a) * len;
      const bend = (R() - .5) * .12;
      SEG.push({ x, y, x2, y2, w, dep, cx: (x + x2) / 2 + Math.cos(a) * bend * len, cy: (y + y2) / 2 + Math.sin(a) * bend * len });
      if (dep >= 4) return;
      const n = dep === 0 ? 4 : (R() < .55 ? 2 : 3);
      for (let i = 0; i < n; i++) {
        let na;
        if (dep === 0) na = [-1.05, -.45, .4, 1.0][i] + (R() - .5) * .15;
        else na = a + (i - (n - 1) / 2) * (.5 + R() * .25) + (R() - .5) * .2;
        na = clamp(na, -1.45, 1.45);
        br(x2, y2, na, len * (dep === 0 ? .62 : .7 + R() * .1), w * .66, dep + 1);
      }
    }
    br(0, 0, 0, .3, .07, 0);
    const tips = SEG.filter(s => s.dep >= 2);
    for (let i = 0; i < 40; i++) { const s = tips[Math.floor(R() * tips.length)], t = .35 + R() * .65; CL.push({ x: lerp(s.x, s.x2, t) + (R() - .5) * .03, y: lerp(s.y, s.y2, t) + (R() - .5) * .02, r: R() }); }
    CL.sort((a, b) => a.x - b.x);
    CL.forEach((c, i) => c.i = i);
    for (let i = 0; i < 340; i++) { const s = tips[Math.floor(R() * tips.length)], t = R(); LV.push({ x: lerp(s.x, s.x2, t) + (R() - .5) * .09, y: lerp(s.y, s.y2, t) + (R() - .5) * .08, a: R() * 6.28, s: .7 + R() * .6, g: R() }); }
  })();

  // ---------- 実のリスト（品種・花粉・摘果で決まる） ----------
  let FR = [];
  function keepStd(i, th) { return th === 4 ? i % 4 === 0 : Math.floor((i + 1) * 2 / 7) > Math.floor(i * 2 / 7); }
  function buildFruits() {
    const v = V[st.v], R = rng(77 + (st.v === 'fuji' ? 0 : 5)), ok = compat(st.v, st.pol);
    FR = [];
    for (const c of CL) for (let j = 0; j < 3; j++) {
      const f = { c, j, dx: j === 0 ? 0 : (j === 1 ? -1 : 1) * .016, dy: j === 0 ? .004 : .012, var: (.94 + R() * .12) * (j ? .93 : 1), rm: 1e9, hv: 1e9, ph: R() * 6.28 };
      if (!ok) f.rm = v.fall + 5 + R() * 13;
      else {
        let keep;
        if (st.thin === 'none') keep = true;
        else if (st.thin === 'half') keep = j === 0 && c.i % 2 === 0;
        else keep = j === 0 && keepStd(c.i, v.thin);
        if (!keep) f.rm = j > 0 && st.thin !== 'none' ? v.thinA + R() * (v.thinB - v.thinA) : v.thinB + R() * (v.thinC - v.thinB);
        else f.hv = v.harvest + R() * 4;
      }
      FR.push(f);
    }
    dirty = true;
  }
  const keptCount = () => FR.filter(f => f.rm > 1e8).length;
  // 摘果のモデル（めやす）：100頂芽あたりの実の数 → 1つの実に回る栄養の比 → 重さの比 ＝（標準の数 ÷ 実の数）^0.35
  function thinModel(th) {
    const v = V[st.v], std = 100 / v.thin, n = th === 'none' ? 300 : th === 'half' ? 50 : std;
    const W = Math.min(1, Math.pow(std / n, .35));
    return { W, Df: Math.cbrt(W), sweet: th === 'none' ? 2 : th === 'half' ? 4 : 5, next: th === 'none' ? 'できにくい' : th === 'half' ? '少しへる' : 'よく咲く' };
  }
  // 平年の横径（cm）
  function diamAt(d, v) {
    v = v || V[st.v]; const s = v.size;
    if (d < v.fall) return 0;
    if (d <= s[0][0]) return lerp(.35, s[0][1], sm(v.fall, s[0][0], d) * .3 + (d - v.fall) / (s[0][0] - v.fall) * .7);
    for (let i = 1; i < s.length; i++) if (d <= s[i][0]) return lerp(s[i - 1][1], s[i][1], (d - s[i - 1][0]) / (s[i][0] - s[i - 1][0]));
    const a = s[s.length - 2], b = s[s.length - 1]; return b[1] + Math.min(.4, (b[1] - a[1]) / (b[0] - a[0]) * (d - b[0]));
  }
  function diamNow(d) { const v = V[st.v], m = thinModel(st.thin); const k = compat(st.v, st.pol) ? lerp(1, m.Df, sm(v.thinA, v.thinC + 30, d)) : 1; return diamAt(d) * k; }
  const redAt = d => { const v = V[st.v]; return clamp((d - v.color) / (v.harvest - v.color), 0, 1); };

  // ---------- 段階 ----------
  function stageAt(d) {
    const v = V[st.v], ok = compat(st.v, st.pol);
    if (d < v.bud) return { k: 'winter', e: '❄', n: '冬の休眠', s: d >= PRUNE0 && d <= PRUNE1 ? 'せん定（枝切り）の季節' : '雪の中で春を待つ' };
    if (d < v.leaf) return { k: 'bud', e: '🌱', n: '芽が出る', s: '発芽（平年 ' + dateJ(v.bud) + '）' };
    if (d < v.bloom - 7) return { k: 'leaf', e: '🍃', n: '葉が開く', s: '展葉（平年 ' + dateJ(v.leaf) + '）' };
    if (d < v.bloom) return { k: 'tsubomi', e: '🌷', n: 'つぼみ', s: 'こいピンクのつぼみ' };
    if (d < v.full) return { k: 'bloom', e: '🌸', n: '花が咲く', s: '開花（平年 ' + dateJ(v.bloom) + '）' };
    if (d < v.fall) return { k: 'full', e: '🐝', n: '満開・受粉', s: '満開（平年 ' + dateJ(v.full) + '）' };
    if (!ok && d < v.harvest) return d < v.fall + 20 ? { k: 'drop', e: '😢', n: '実が落ちる', s: '受粉できなかった' } : { k: 'nofruit', e: '🍃', n: '実のない木', s: '葉だけがしげる' };
    if (d < v.thinA) return { k: 'fall', e: '🌬', n: '花が散る・実がつく', s: '落花（平年 ' + dateJ(v.fall) + '）' };
    if (d < v.thinC + 5) return { k: 'thin', e: '✂', n: '摘果', s: d < v.thinB ? '一つ成り摘果' : '仕上げ摘果' };
    if (d < v.color) return { k: 'grow', e: '☀', n: '実がふくらむ', s: '葉で作った糖が実へ' };
    if (d < v.harvest) return { k: 'color', e: '🍎', n: '色づく', s: '葉つみ・玉まわし' };
    if (d < v.harvest + 6) return { k: 'harvest', e: '🧺', n: '収穫', s: v.harvestTxt };
    if (d < LEAF_F0) return { k: 'after', e: '🍂', n: '収穫のあと', s: '葉は秋まで光合成' };
    if (d < LEAF_F1 + 3) return { k: 'leaffall', e: '🍂', n: '葉が落ちる', s: '冬じたく（めやす）' };
    return { k: 'winter2', e: '❄', n: '冬', s: '雪の中で休む' };
  }
  const CARD = {
    winter: ['❄ 冬の休眠', 'りんごの木は葉を落として、雪の中で春を待っています。1月の終わりから3月に、農家の人は枝を切る「せん定」をして、日がよく当たる形にととのえます。'],
    bud: ['🌱 芽が出た（発芽）', () => `黒石市の平年では、${V[st.v].n}は${dateJ(V[st.v].bud)}ごろ。芽の先がやぶれて、緑色が見えはじめます。`],
    leaf: ['🍃 葉が開いた（展葉）', '葉が光合成をはじめます。この葉が作る糖が、あとで実を大きく、あまくします。'],
    tsubomi: ['🌷 つぼみがふくらむ', 'りんごのつぼみは、こいピンク色。1つの芽（花そう）から、5つくらいの花がまとまって咲きます。'],
    bloom: ['🌸 花が咲いた（開花）', 'まん中の「中心花」から先に咲き、まわりの「側花」があとから咲きます。花びらは白く、うすいピンクがまじります。'],
    full: ['🐝 満開！ ハチが花粉を運ぶ', 'りんごは、同じ品種の花粉ではほとんど実がつきません。下の「受粉に使う花粉」で、どの品種の花粉をつけるか選んでね。'],
    fall: ['🌬 花びらが散った（落花）', '受粉した花は、花びらが散ったあと、つけ根がふくらみはじめます。これが小さなりんごです。'],
    drop: ['😢 実が落ちてしまった', '同じ品種（または花粉の少ない品種）の花粉だったので、受精できず、小さな実は育たずに落ちました。1月にもどって、別の品種の花粉でためしてみよう。'],
    thin: ['✂ 摘果（てきか）', '1つの花そうに実がいくつもつきました。全部育てると小さくなるので、よい実を残して、ほかを取ります。下の「摘果」で決めてね。'],
    grow: ['☀ 実がふくらむ', '6月から8月に、実はぐんぐん大きくなります。葉が光合成で作った糖が、実に運ばれます。'],
    color: ['🍎 色づく', '日光が当たると赤くなります。実に影をつくる葉をつむ「葉つみ」や、実を回す「玉まわし」で、色をつけます。'],
    harvest: ['🧺 収穫！', () => `${V[st.v].n}の収穫は${V[st.v].harvestTxt}。1つずつ、手でていねいにもぎとります。`],
    leaffall: ['🍂 葉が落ちる', '秋の終わりに葉が黄色くなって落ち、木は冬じたくをします。来年の花の芽は、もう枝の先にできています。'],
    nofruit: ['🍃 実のない木', '花は咲いたのに、受粉できなかったので、この木には実がなりませんでした。'],
  };

  // ---------- キャンバス（カレンダーとグラフだけ。木・断面・接ぎ木は3D） ----------
  const VW = g, BEES = []; let PT = [];
  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1);
    const pw = Math.round(w * d), ph = Math.round(h * d);
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    return [w, h, d];
  }
  const snowAt = d => d < SNOW_OFF0 ? 1 : d < SNOW_OFF1 ? 1 - sm(SNOW_OFF0, SNOW_OFF1, d) : d > SNOW_ON0 ? sm(SNOW_ON0, SNOW_ON1, d) : 0;
  function leafAmt(d) { const v = V[st.v]; if (d < v.leaf - 3) return 0; if (d < LEAF_F0) return clamp((d - v.leaf + 3) / (MD('06-05') - v.leaf + 3), 0, 1); return 1 - sm(LEAF_F0, LEAF_F1, d); }
  function leafSize(d) { const v = V[st.v]; if (d < v.bud) return 0; return clamp((d - v.bud) / (MD('06-10') - v.bud), .12, 1); }
  const yellow = d => sm(LEAF_Y, LEAF_F0 + 8, d);
  const tc = $('rgTime'), tcx = tc.getContext('2d');

  // ---------- タイムライン ----------
  const TPAD = 16;
  function drawTime() {
    const [w, h, dp] = fit(tc), c = tcx; c.setTransform(dp, 0, 0, dp, 0, 0);
    c.fillStyle = '#fff7ed'; c.fillRect(0, 0, w, h);
    const x0 = TPAD, x1 = w - TPAD, X = d => x0 + (x1 - x0) * d / 365, y = h * .56, v = V[st.v];
    // 季節の帯
    const band = [[0, SNOW_OFF1, '#dbeafe'], [SNOW_OFF1, MD('06-01'), '#dcfce7'], [MD('06-01'), MD('09-01'), '#bbf7d0'], [MD('09-01'), MD('11-30'), '#fed7aa'], [MD('11-30'), 365, '#dbeafe']];
    for (const [a, b, col] of band) { c.fillStyle = col; c.fillRect(X(a), y - 7, X(b) - X(a), 14); }
    c.fillStyle = 'rgba(220,38,38,.85)'; c.fillRect(X(0), y - 7, X(st.day) - X(0), 3);
    c.font = `700 10.5px ${FONT}`; c.fillStyle = '#9a3412'; c.textAlign = 'center'; c.textBaseline = 'top';
    const narrow = w < 520;
    for (let m = 0; m < 12; m++) { const xm = X(D.cum[m]); c.fillStyle = 'rgba(154,52,18,.35)'; c.fillRect(xm, y - 9, 1, 18); if (!narrow || m % 2 === 0) { c.fillStyle = '#9a3412'; c.fillText((m + 1) + '月', X(D.cum[m] + 15), y + 11); } }
    // 印
    const ok = compat(st.v, st.pol);
    const marks = [[v.bud, '🌱'], [v.full, '🌸'], [v.thinA, '✂'], [v.harvest, ok ? '🧺' : '✖'], [LEAF_F0 + 8, '🍂']].filter(m => !narrow || (m[1] !== '✂' && m[1] !== '🍂'));
    c.textBaseline = 'middle';
    for (const [d, e] of marks) { c.font = `${narrow ? 13 : 15}px ${EFONT}`; c.fillText(e, X(d), y - 20); }
    // 再生位置
    const px = X(st.day);
    c.strokeStyle = '#dc2626'; c.lineWidth = 2; c.beginPath(); c.moveTo(px, y - 12); c.lineTo(px, y + 9); c.stroke();
    c.fillStyle = '#dc2626'; c.beginPath(); c.arc(px, y, 6.5, 0, 6.3); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.arc(px, y, 2.5, 0, 6.3); c.fill();
  }

  // ---------- 実の大きさグラフ ----------
  const ch = $('rgChart'), chx = ch.getContext('2d');
  function drawChart() {
    const [w, h, dp] = fit(ch), c = chx; c.setTransform(dp, 0, 0, dp, 0, 0);
    c.clearRect(0, 0, w, h);
    const L = 40, R = 12, Tp = 30, B = 26, d0 = MD('05-01'), d1 = MD('11-30');
    const X = d => L + (w - L - R) * (d - d0) / (d1 - d0), Y = cm => h - B - (h - B - Tp) * cm / 10;
    c.font = `700 11px ${FONT}`; c.textBaseline = 'middle'; c.textAlign = 'right';
    for (let cm = 0; cm <= 10; cm += 2) { c.strokeStyle = '#eef0f3'; c.lineWidth = 1; c.beginPath(); c.moveTo(L, Y(cm)); c.lineTo(w - R, Y(cm)); c.stroke(); c.fillStyle = '#64748b'; c.fillText(cm + 'cm', L - 4, Y(cm)); }
    c.textAlign = 'center'; c.textBaseline = 'top';
    for (let m = 4; m <= 10; m++) { const x = X(D.cum[m]); c.strokeStyle = '#eef0f3'; c.beginPath(); c.moveTo(x, Tp); c.lineTo(x, h - B); c.stroke(); c.fillStyle = '#64748b'; c.fillText((m + 1) + '月', X(D.cum[m] + 15) > w - R ? x : X(D.cum[m] + 15), h - B + 5); }
    const cols = { fuji: '#b91c1c', tsugaru: '#ea580c' };
    for (const k of ['tsugaru', 'fuji']) {
      const v = V[k], on = k === st.v; c.strokeStyle = cols[k]; c.lineWidth = on ? 3 : 1.6; c.globalAlpha = on ? 1 : .45;
      c.setLineDash([]); c.beginPath(); c.moveTo(X(v.size[0][0]), Y(v.size[0][1])); for (const [d, cm] of v.size) c.lineTo(X(d), Y(cm)); c.stroke();
      c.setLineDash([3, 3]); c.beginPath(); c.moveTo(X(v.fall), Y(.35)); c.lineTo(X(v.size[0][0]), Y(v.size[0][1])); c.stroke(); c.setLineDash([]);
      c.fillStyle = cols[k]; for (const [d, cm] of v.size) { c.beginPath(); c.arc(X(d), Y(cm), on ? 3.5 : 2.5, 0, 6.3); c.fill(); }
      c.font = `${on ? 800 : 700} 11.5px ${FONT}`; c.fillStyle = cols[k]; c.textAlign = 'left'; c.textBaseline = 'middle';
      const lst = v.size[v.size.length - 1];
      if (k === 'fuji') { c.textAlign = 'right'; c.fillText('ふじ', X(lst[0]) - 4, Y(lst[1]) + 16); } else c.fillText('つがる', X(lst[0]) + 6, Y(lst[1]) + 12);
      // 収穫
      c.font = `12px ${EFONT}`; c.textAlign = 'center'; c.fillText('🧺', X(v.harvest), Y(diamAt(v.harvest, v)) - 14);
      c.globalAlpha = 1;
    }
    // いま
    if (st.day >= d0 && st.day <= d1) {
      const x = X(st.day); c.strokeStyle = 'rgba(220,38,38,.5)'; c.lineWidth = 1; c.beginPath(); c.moveTo(x, Tp); c.lineTo(x, h - B); c.stroke();
      const dn = diamNow(st.day), alive = FR.some(f => st.day < f.rm && st.day < f.hv) && st.day >= V[st.v].fall;
      if (alive) { c.fillStyle = '#dc2626'; c.beginPath(); c.arc(x, Y(dn), 5, 0, 6.3); c.fill(); }
    }
    c.font = `800 12px ${FONT}`; c.fillStyle = '#1f2937'; c.textAlign = 'left'; c.textBaseline = 'top';
    c.fillText(w < 420 ? '実の横径（平年・黒石）' : '実の横径（平年・黒石）　点＝発表の値　赤い点＝いま', 8, 8);
  }

  // ---------- 文字の更新 ----------
  function spdText() { if (st.spd === 'auto') return 'おまかせ（1秒で約' + Math.max(1, Math.round(autoSpd(st.day))) + '日）'; return '1秒で' + st.spd + '日'; }
  function ui(force) {
    if (!dirty && !force) return; dirty = false;
    const v = V[st.v], d = st.day, sg = stageAt(d), ok = compat(st.v, st.pol), m = thinModel(st.thin);
    document.querySelectorAll('#rgVar button').forEach(b => b.classList.toggle('on', b.dataset.v === st.v));
    document.querySelectorAll('#rgSpd button').forEach(b => b.classList.toggle('on', b.dataset.s === st.spd));
    document.querySelectorAll('#rgPol button').forEach(b => { b.classList.toggle('on', b.dataset.p === st.pol); b.classList.toggle('ng', !compat(st.v, b.dataset.p)); });
    document.querySelectorAll('#rgThin button').forEach(b => b.classList.toggle('on', b.dataset.t === st.thin));
    $('rgThinStd').textContent = `県のめやす（${v.thin}頂芽に1果）`;
    $('rgPol').classList.toggle('ask', st.run === false && st.waitPol === true);
    $('rgThin').classList.toggle('ask', st.run === false && st.waitThin === true);
    $('rgDate').textContent = dateJ(d); $('rgDateS').textContent = '青森県黒石市の平年で';
    $('rgStage').textContent = sg.e + ' ' + sg.n; $('rgStageS').textContent = sg.s;
    const alive = FR.filter(f => d >= v.fall && d < f.rm && d < f.hv).length, dn = diamNow(d);
    if (alive && ok) {
      $('rgDiam').textContent = (d < v.size[0][0] ? '約' + dn.toFixed(1) : dn.toFixed(1)) + 'cm';
      $('rgDiamS').textContent = d < v.size[0][0] ? '6月1日より前は絵のめやす' : st.thin === 'std' ? '平年値（発表の値をつないだ線）' : 'モデルで小さくしためやす';
      $('rgWt').textContent = '約' + Math.round(v.wK * dn * dn * dn) + 'g'; $('rgWtS').textContent = 'k×横径³で計算';
    } else if (!ok && d >= v.fall) { $('rgDiam').textContent = '—'; $('rgDiamS').textContent = '受粉できず実が育たない'; $('rgWt').textContent = '—'; $('rgWtS').textContent = ''; }
    else if (d >= v.harvest) { const hd = diamAt(v.harvest) * (ok ? m.Df : 1); $('rgDiam').textContent = hd.toFixed(1) + 'cm'; $('rgDiamS').textContent = '収穫のときの横径'; $('rgWt').textContent = '約' + Math.round(v.wK * hd * hd * hd) + 'g'; $('rgWtS').textContent = '収穫のときの重さ'; }
    else { $('rgDiam').textContent = '—'; $('rgDiamS').textContent = d < v.bloom ? 'まだ花も咲いていない' : '花のつけ根がふくらむ前'; $('rgWt').textContent = '—'; $('rgWtS').textContent = ''; }
    const hv = FR.filter(f => f.hv < 1e8 && d >= f.hv).length;
    $('rgCnt').textContent = d < v.fall ? (d >= v.bloom ? '花 ' + CL.length * 5 + 'こ' : '—') : alive + 'こ' + (hv ? ' ＋収穫' + hv + 'こ' : '');
    $('rgCntS').textContent = d < v.fall ? '花そう40こ×5つの花' : !ok ? '受粉できなかった' : d < v.thinA ? '摘果の前' : `摘果：${{ none: 'しない', half: '半分だけ', std: '県のめやす' }[st.thin]}`;
    $('rgCol').textContent = ok && d >= v.fall && d < v.harvest + 6 ? Math.round(redAt(d) * 100) + '%' : '—';
    $('rgSw').textContent = ok ? '★'.repeat(m.sweet) + '☆'.repeat(5 - m.sweet) : '—'; $('rgSwS').textContent = ok ? 'モデルのめやす（実の数が多いほど低い）' : '';
    $('rgNx').textContent = ok ? m.next : 'よく咲く';
    $('rgPlay').textContent = st.run ? '⏸ 一時停止' : d >= 364 ? '🔁 もう一度' : d > 0 ? '▶ つづける' : '▶ 1年をスタート';
    $('rgNote').textContent = noteText(sg);
    const L = [['🌱 発芽', v.bud], ['🍃 展葉', v.leaf], ['🌸 開花', v.bloom], ['🐝 満開', v.full], ['🌬 落花', v.fall], ['✂ 摘果', v.thinA], [ok ? '🧺 収穫（めやす）' : '✖ 実がならない', v.harvest], ['🍂 落葉（めやす）', LEAF_F0 + 8]];
    $('rgLog').innerHTML = L.map(([n, dd], i) => `<li class="${d >= dd ? 'ok' : ''} ${d >= dd && (i === L.length - 1 || d < L[i + 1][1]) ? 'now' : ''}"><span>${d >= dd ? '✅' : ''}${n}</span><span>${dateJ(dd)}</span></li>`).join('');
  }
  function noteText(sg) {
    const v = V[st.v], d = st.day, ok = compat(st.v, st.pol);
    if (st.waitPol && !st.run) return `🐝 満開です！ ${v.n}の花に、どの品種の花粉をつける？「受粉に使う花粉」をえらぶと、つづきが始まります。`;
    if (st.waitThin && !st.run) return `✂ 小さな実がたくさんつきました。「摘果」で、実をどれだけへらすか決めると、つづきが始まります。`;
    if (d === 0 && !st.run) return `👆「1年をスタート」をおすと、1月1日から${v.n}の木の1年が進みます。`;
    if (!ok && d >= v.fall) return `😢 ${POL[st.pol]}の花粉では、${v.n}は実がなりませんでした（${st.pol === st.v ? '同じ品種の花粉は受精できない＝自家不和合性' : 'ジョナゴールドは3倍体で、はたらく花粉が少ない'}）。`;
    if (sg.k === 'harvest' || sg.k === 'after' || sg.k === 'leaffall' || sg.k === 'winter2') { const m = thinModel(st.thin), hd = diamAt(v.harvest) * m.Df; return `🧺 ${v.n}を収穫しました。横径 約${hd.toFixed(1)}cm・重さ 約${Math.round(v.wK * hd ** 3)}g（めやす）。摘果：${{ none: 'しない', half: '半分だけ', std: '県のめやす' }[st.thin]}。`; }
    if (ok && d >= v.fall) return `🐝 ${POL[st.pol]}の花粉で受粉できました。${v.n}の収穫は${v.harvestTxt}（めやす）。`;
    return `${sg.e} ${sg.n}：${sg.s}`;
  }

  // ---------- 動かす ----------
  function autoSpd(d) {
    const v = V[st.v];
    const win = [[v.bloom - 8, v.fall + 4, 1.4], [v.thinA - 2, v.thinC, 3.2], [v.harvest - 8, v.harvest + 6, 1.8], [v.bud - 4, v.leaf + 4, 3], [LEAF_F0 - 3, LEAF_F1, 3], [v.color, v.harvest - 8, 5]];
    let s = 11;
    for (const [a, b, k] of win) if (d >= a && d <= b) s = Math.min(s, k);
    return s;
  }
  function showCard(k) {
    const cd = CARD[k]; if (!cd) return;
    const t = typeof cd[1] === 'function' ? cd[1]() : cd[1];
    $('rgCard').innerHTML = `<b>${cd[0]}</b>${t}`; card.until = T + 4.2;
  }
  function sim(dt) {
    T += dt;
    const v = V[st.v], d0 = st.day;
    if (st.run) {
      const sp = st.spd === 'auto' ? autoSpd(st.day) : +st.spd;
      let nd = st.day + sp * dt;
      if (st.askPol && d0 < v.full && nd >= v.full) { nd = v.full; st.run = false; st.waitPol = true; st.askPol = false; showCard('full'); card.until = T + 6; }
      else if (st.askThin && compat(st.v, st.pol) && d0 < v.thinA && nd >= v.thinA) { nd = v.thinA; st.run = false; st.waitThin = true; st.askThin = false; showCard('thin'); card.until = T + 6; }
      if (nd >= 364.99) { nd = 364.99; st.run = false; }
      st.day = nd; dirty = true;
      const sg = stageAt(st.day).k;
      if (sg !== lastStage) { if (!(sg === 'full' || sg === 'thin')) showCard(sg); lastStage = sg; }
    }
    events(prevDay, st.day, dt); prevDay = st.day;
    particles(dt);
    if (card.until >= 0 && T > card.until) card.until = -1;
  }
  // 日付をまたいだときのできごと（落ちる実・収穫で飛ぶ実）は3Dの側へ知らせる
  const events = (a, b) => { if (b > a && b - a <= 25) VW.ev?.(a, b); }, particles = () => { };

  function cutNote() {
    const t = st.cut;
    if (t < .3) return '🌸 りんごの花では、めしべのもと（子房）が、花のつけ根（花托）の中にうまっています。色分けで、どこが何になるか見てみよう。';
    if (t < .82) return '🌱 受粉したあと、花びらとおしべはしおれ、子房をつつむ花のつけ根が大きくふくらんでいきます。';
    return '🍎 食べているのは、おもに花のつけ根（オレンジ色）が育った部分。子房（緑色）は芯に、胚珠は種になりました。おしりのギザギザは「がく」のあとです。';
  }

  function gNote() {
    const t = st.gt;
    if (st.g === 'seed') return t < .3 ? '🌱 ふじの実から種を出してまきます。種は、ふじ（母親）と、花粉をくれた品種（父親）の性質がまざってできています。' : t < .78 ? '⏳ 種から育てると、実がなるまで何年もかかります。' : '🍎 なったりんごは、色も大きさもバラバラ。ふじと同じにはなりません。新しい品種は、こうして生まれた中から、よいものを選んで作ります（20年以上かかることも）。';
    return t < .38 ? '✂ ふじの枝（穂木）を切り取り、根のついた別の木（台木）の切り口に合わせます。' : t < .5 ? '🩹 テープでしっかりまいて、くっつくのを待ちます。' : t < .9 ? '🌿 つないだ枝の芽がのびて、木になります。根は台木、枝から上はふじです。' : '🍎 ふじの枝からは、ふじの実がなります。だから、りんごの木は接ぎ木でふやします。';
  }

  // ---------- まとめて描く ----------
  const onScreen = c => { const r = c.getBoundingClientRect(); return r.bottom > -40 && r.top < (window.innerHeight || 800) + 40; };
  function drawAll(force) {
    if (force || onScreen(tc)) drawTime();
    if (force || onScreen(ch)) drawChart();
    $('rgCard').classList.toggle('show', card.until >= 0);
    ui();
    $('rgCutV').textContent = st.cut < .3 ? '花' : st.cut < .82 ? 'ふくらみ中' : '実';
    $('rgCutNote').textContent = cutNote(); $('rgGNote').textContent = gNote();
  }
  let tPrev = performance.now();
  function loop(now) {
    const dt = Math.min(.05, (now - tPrev) / 1000); tPrev = now;
    sim(dt);
    if (st.cutRun) { st.cut = Math.min(1, st.cut + dt / 6); $('rgCutR').value = Math.round(st.cut * 1000); if (st.cut >= 1) st.cutRun = false; }
    if (st.gRun) { st.gt = Math.min(1, st.gt + dt / 9); if (st.gt >= 1) st.gRun = false; }
    drawAll(false); requestAnimationFrame(loop);
  }

  // ---------- 操作 ----------
  $('rgPol').insertAdjacentHTML('beforeend', PK.map(k => `<button type="button" data-p="${k}">${POL[k]}</button>`).join(''));
  function resetAsk() { const v = V[st.v]; st.askPol = st.day < v.full; st.askThin = st.day < v.thinA; st.waitPol = false; st.waitThin = false; }
  function setV(k) { if (!V[k]) return; st.v = k; if (st.pol === k) st.pol = k === 'fuji' ? 'tsugaru' : 'fuji'; buildFruits(); resetAsk(); lastStage = stageAt(st.day).k; PT = []; dirty = true; }
  function setDay(d, silent) { const jump = Math.abs(d - st.day) > 3; st.day = clamp(d, 0, 364.99); if (silent) prevDay = st.day; if (jump) PT = []; resetAsk(); lastStage = stageAt(st.day).k; dirty = true; }
  function play() {
    if (st.run) { st.run = false; dirty = true; return; }
    if (st.day >= 364.9) { setDay(0, true); PT = []; }
    st.waitPol = false; st.waitThin = false; st.run = true; dirty = true;
  }
  $('rgVar').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setV(b.dataset.v); });
  $('rgSpd').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.spd = b.dataset.s; dirty = true; } });
  $('rgPol').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; st.pol = b.dataset.p; buildFruits(); if (st.waitPol) { st.waitPol = false; st.run = true; } card.until = -1; dirty = true; });
  $('rgThin').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; st.thin = b.dataset.t; buildFruits(); if (st.waitThin) { st.waitThin = false; st.run = true; } card.until = -1; dirty = true; });
  $('rgPlay').addEventListener('click', play);
  $('rgReset').addEventListener('click', () => { st.run = false; setDay(0, true); PT = []; card.until = -1; });
  $('rgFs').addEventListener('click', () => {
    const el = $('rgK');
    if (document.fullscreenElement) document.exitFullscreen && document.exitFullscreen();
    else if (el.requestFullscreen) el.requestFullscreen().catch(() => {});
    else if (el.webkitRequestFullscreen) el.webkitRequestFullscreen();
  });
  document.addEventListener('fullscreenchange', () => { $('rgFs').textContent = document.fullscreenElement ? '✕ もどる' : '⛶ 全画面'; });
  function dragKind(canvas, onMove) {
    let p = null;
    canvas.addEventListener('pointerdown', e => { p = { id: e.pointerId, x: e.clientX, y: e.clientY, drag: e.pointerType === 'mouse' }; try { canvas.setPointerCapture(e.pointerId); } catch (er) {} if (p.drag) onMove(e); });
    canvas.addEventListener('pointermove', e => { if (!p || e.pointerId !== p.id) return; if (!p.drag && Math.abs(e.clientX - p.x) > 6 && Math.abs(e.clientX - p.x) >= Math.abs(e.clientY - p.y)) p.drag = true; if (p.drag) onMove(e); });
    const end = (e, cancel) => { if (!p || e.pointerId !== p.id) return; if (!p.drag && !cancel) onMove(e); p = null; };
    canvas.addEventListener('pointerup', e => end(e, false)); canvas.addEventListener('pointercancel', e => end(e, true));
  }
  dragKind(tc, e => { const r = tc.getBoundingClientRect(); st.run = false; setDay(clamp((e.clientX - r.left - TPAD) / (r.width - 2 * TPAD), 0, 1) * 365, false); });
  $('rgCutR').addEventListener('input', e => { st.cut = +e.target.value / 1000; st.cutRun = false; });
  $('rgCutPlay').addEventListener('click', () => { if (st.cut >= 1) st.cut = 0; st.cutRun = !st.cutRun; });
  $('rgCutCol').addEventListener('click', () => { st.cutCol = !st.cutCol; $('rgCutCol').classList.toggle('on', st.cutCol); });
  $('rgCutX').addEventListener('click', () => { st.cutX = !st.cutX; $('rgCutX').classList.toggle('on', st.cutX); });
  $('rgGB').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; st.g = b.dataset.g; st.gt = 0; st.gRun = true; document.querySelectorAll('#rgGB button').forEach(x => x.classList.toggle('on', x === b)); });

  // ---------- シェア ----------
  function shareText() {
    const v = V[st.v], ok = compat(st.v, st.pol), m = thinModel(st.thin), hd = diamAt(v.harvest) * m.Df;
    if (!ok) return `🍎${v.n}の木に${POL[st.pol]}の花粉をつけたら、実がなりませんでした😢 りんごは同じ品種の花粉では実がつきにくい（自家不和合性）！`;
    return `🍎${v.n}の1年を早送り！ ${POL[st.pol]}の花粉で受粉、摘果は「${{ none: 'しない', half: '半分だけ', std: '県のめやす' }[st.thin]}」で、収穫のりんごは横径約${hd.toFixed(1)}cm・約${Math.round(v.wK * hd ** 3)}g（めやす）でした🧺`;
  }
  function flash(s) { $('rgCard').innerHTML = `<b>${s}</b>`; card.until = T + 2; }

  // ---------- はじめる ----------
  buildFruits(); lastStage = stageAt(0).k;
  document.querySelectorAll('#rgGB button')[0].classList.add('on');
  drawAll(true);
  requestAnimationFrame(loop);
  Object.assign(g, { V, D, CL, MD, POL, PK, dateJ, st, stageAt, diamAt, diamNow, redAt, compat, thinModel, snowAt, leafAmt, leafSize, yellow, LEAF_Y, LEAF_F0, LEAF_F1, SNOWFALL_END, SNOWFALL_START, play, setDay, setV, buildFruits, shareText, spdText, touch() { dirty = true; }, prev(d) { prevDay = d; lastStage = stageAt(d).k; card.until = -1; } }); Object.defineProperty(g, 'FR', { get: () => FR });
  window.__t = {
    // step(日数)：そのぶん日付を進める（再生中と同じ処理。満開・摘果では止まる）。 stepSec(秒)：画面の時間だけ進める
    step(days) { const was = st.run; st.run = true; const sp0 = st.spd; st.spd = '1'; const n = Math.max(1, Math.round(Math.abs(days) * 4)); for (let i = 0; i < n && st.run; i++) sim(days / n); st.spd = sp0; if (!st.waitPol && !st.waitThin) st.run = was && st.run; dirty = true; drawAll(true); return this.s; },
    stepSec(sec) { const n = Math.max(1, Math.round(sec * 30)); for (let i = 0; i < n; i++) { sim(sec / n); if (st.cutRun) st.cut = Math.min(1, st.cut + sec / n / 6); if (st.gRun) st.gt = Math.min(1, st.gt + sec / n / 9); } dirty = true; drawAll(true); return this.s; },
    set(o) {
      if (o.v != null) setV(o.v);
      if (o.pollen != null && POL[o.pollen]) { st.pol = o.pollen; buildFruits(); st.waitPol = false; }
      if (o.thin != null && ['none', 'half', 'std'].includes(o.thin)) { st.thin = o.thin; buildFruits(); st.waitThin = false; }
      if (o.spd != null) st.spd = String(o.spd);
      if (o.date != null) { setDay(MD(o.date), true); card.until = -1; }
      if (o.day != null) setDay(+o.day, true);
      if (o.ask === false) { st.askPol = false; st.askThin = false; }
      if (o.run != null) { st.run = !!o.run; st.waitPol = st.waitThin = false; }
      if (o.cut != null) { st.cut = clamp(+o.cut, 0, 1); st.cutRun = false; $('rgCutR').value = Math.round(st.cut * 1000); }
      if (o.cutCol != null) { st.cutCol = !!o.cutCol; $('rgCutCol').classList.toggle('on', st.cutCol); }
      if (o.cutX != null) { st.cutX = !!o.cutX; $('rgCutX').classList.toggle('on', st.cutX); }
      if (o.graft != null) { st.g = o.graft === 'graft' ? 'graft' : 'seed'; st.gRun = false; document.querySelectorAll('#rgGB button').forEach(x => x.classList.toggle('on', x.dataset.g === st.g)); }
      if (o.gt != null) { st.gt = clamp(+o.gt, 0, 1); st.gRun = false; }
      dirty = true; drawAll(true); return this.s;
    },
    get s() {
      const v = V[st.v], d = st.day, ok = compat(st.v, st.pol), m = thinModel(st.thin), dn = diamNow(d);
      const alive = FR.filter(f => d >= v.fall && d < f.rm && d < f.hv).length, hv = FR.filter(f => f.hv < 1e8 && d >= f.hv).length;
      return { T, v: st.v, day: d, date: dateJ(d), stage: stageAt(d).k, stageName: stageAt(d).n, run: st.run, spd: st.spd, waitPol: !!st.waitPol, waitThin: !!st.waitThin,
        pollen: st.pol, compatible: ok, thin: st.thin, fruitsOnTree: alive, harvested: hv, kept: keptCount(), diamCm: alive && ok ? +dn.toFixed(2) : 0, weightG: alive && ok ? Math.round(v.wK * dn ** 3) : 0,
        harvestDiamCm: ok ? +(diamAt(v.harvest) * m.Df).toFixed(2) : 0, harvestWeightG: ok ? Math.round(v.wK * (diamAt(v.harvest) * m.Df) ** 3) : 0, redness: +redAt(d).toFixed(3), sweetStars: ok ? m.sweet : 0, nextYear: m.next,
        dates: { bud: dateJ(v.bud), leaf: dateJ(v.leaf), bloom: dateJ(v.bloom), full: dateJ(v.full), fall: dateJ(v.fall), thin: dateJ(v.thinA), harvest: dateJ(v.harvest) },
        particles: PT.length, bees: BEES.length, card: card.until >= 0 ? $('rgCard').textContent : '', note: $('rgNote').textContent,
        cut: st.cut, cutCol: st.cutCol, cutX: st.cutX, graft: st.g, gt: st.gt, share: shareText() };
    },
  };
})();
