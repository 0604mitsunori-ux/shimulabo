// 元のページのプログラム（計算・つまみ・グラフ）。scripts/renew_sakana_mure.py が作る
export const g = {};
(() => {
  'use strict';
  const K = {"V0": 58, "VMIN": 0.55, "VMAX": 1.45, "SR": 2.2, "FB": 0.9, "TFEAR": 0.9, "AN": 420, "DY": 0.15, "BL": 13, "RS": 15, "AS": 150, "AA": 2.4, "AC": 0.3, "BLIND": -0.55, "SEP0": 1.5, "ALI0": 1.0, "COH0": 1.0, "WMAX": 3, "R0": 54, "RMIN": 20, "RMAX": 120, "WM": 46, "AW": 330, "RP": 92, "AP": 900, "PL": 74, "PV": 0.62, "PVD": 3.2, "PK": 4.0, "RF": 125, "AF": 150, "EAT": 8, "FS": 13, "FL": 24, "FMAX": 48, "FDROP": 4, "NMIN": 10, "NMAX": 1500, "N_PC": 900, "N_SP": 420, "NFLOOR": 40, "FPSLOW": 38, "SLOWT": 2.0, "NCUT": 0.8, "UREF": 600, "UMIN": 0.7, "UMAX": 1.4, "CN": 110, "CSEED": 20261217, "CSTEPS": 3000, "CAVG": 300, "CW": 640, "CH": 400, "GSEC": 40, "GDT": 0.25, "O1": 0.3, "O2": 0.7};
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const TAU = Math.PI * 2;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  const RM = !!(MQ && MQ.matches);
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const scaleOf = (w, h) => clamp(Math.sqrt(w * h) / K.UREF, K.UMIN, K.UMAX);

  // ---------- 群れの計算（絵とは切りはなしてある） ----------
  function mkWorld(n, seed, w, h, u0) {
    const N = K.NMAX, F = () => new Float32Array(N);
    const W = { w, h, u: u0 || scaleOf(w, h), R: rng(seed), n: 0, x: F(), y: F(), vx: F(), vy: F(), nx: F(), ny: F(), ph: F(), sz: F(), fear: F(), next: new Int32Array(N), head: null,
      food: [], eaten: 0, pred: { on: false, x: w * 0.5, y: h * 0.45, vx: 0, vy: 0, tx: null, ty: null, wa: 0 }, t: 0, ord: 0, nnd: 0, alone: 0, mx: w / 2, my: h / 2 };
    setN(W, n); measure(W); return W;
  }
  function spawn(W, i) {
    const R = W.R, a = R() * TAU, v = K.V0 * W.u;
    W.x[i] = (0.06 + R() * 0.88) * W.w; W.y[i] = (0.07 + R() * 0.76) * W.h; W.vx[i] = Math.cos(a) * v; W.vy[i] = Math.sin(a) * v; W.ph[i] = R() * TAU; W.sz[i] = 0.85 + R() * 0.3; W.fear[i] = 0;
  }
  function setN(W, n) { n = clamp(Math.round(n), K.NMIN, K.NMAX); for (let i = W.n; i < n; i++) spawn(W, i); W.n = n; }
  function shuffle(W) { const n = W.n; W.n = 0; setN(W, n); W.food.length = 0; measure(W); }
  function measure(W) { let sx = 0, sy = 0; for (let i = 0; i < W.n; i++) { const s = Math.hypot(W.vx[i], W.vy[i]) || 1e-6; sx += W.vx[i] / s; sy += W.vy[i] / s; } W.ord = W.n ? Math.hypot(sx, sy) / W.n : 0; }

  function step(W, P, dt) {
    const n = W.n, u = W.u, x = W.x, y = W.y, vx = W.vx, vy = W.vy, nx = W.nx, ny = W.ny, R = W.R;
    const Rv = P.r * u, Rs = K.RS * u, Rm = Math.max(Rv, Rs), Rm2 = Rm * Rm, Rv2 = Rv * Rv, v0 = K.V0 * u;
    const cs0 = Math.max(Rm, 8), gw = Math.max(1, Math.floor(W.w / cs0)), cs = W.w / gw, gh = Math.floor(W.h / cs) + 1, nc = Math.min(3, gw), hw = W.w / 2;
    if (!W.head || W.head.length < gw * gh) W.head = new Int32Array(gw * gh);
    const head = W.head, next = W.next; head.fill(-1, 0, gw * gh);
    for (let i = 0; i < n; i++) { const c = clamp(Math.floor(x[i] / cs), 0, gw - 1) + clamp(Math.floor(y[i] / cs), 0, gh - 1) * gw; next[i] = head[c]; head[c] = i; }
    const pr = W.pred, RP = K.RP * u, RF = K.RF * u, RF2 = RF * RF, eat = K.EAT * u, food = W.food;
    const m = K.WM * u, top = 0, bot = W.h * 0.9;
    let sx = 0, sy = 0, dS = 0, dC = 0, al = 0, mx = 0, my = 0;
    for (let i = 0; i < n; i++) {
      const xi = x[i], yi = y[i], sp = Math.hypot(vx[i], vy[i]) || 1e-6, hx = vx[i] / sp, hy = vy[i] / sp;
      let sepx = 0, sepy = 0, avx = 0, avy = 0, cx = 0, cy = 0, cnt = 0, near = 1e9;
      const gx = clamp(Math.floor(xi / cs), 0, gw - 1), gy = clamp(Math.floor(yi / cs), 0, gh - 1);
      for (let yy = Math.max(0, gy - 1); yy <= Math.min(gh - 1, gy + 1); yy++) for (let k = 0; k < nc; k++) {
        for (let j = head[(gx - 1 + k + gw) % gw + yy * gw]; j >= 0; j = next[j]) {
          if (j === i) continue;
          let dx = x[j] - xi; if (dx > hw) dx -= W.w; else if (dx < -hw) dx += W.w;
          const dy = y[j] - yi, d2 = dx * dx + dy * dy; if (d2 > Rm2) continue;
          const d = Math.sqrt(d2) || 1e-4; if (d < near) near = d;
          if (d < Rs) { const f = (Rs - d) / Rs; sepx -= dx / d * f; sepy -= dy / d * f; }
          if (d2 <= Rv2 && (dx * hx + dy * hy) / d >= K.BLIND) { avx += vx[j]; avy += vy[j]; cx += dx; cy += dy; cnt++; }
        }
      }
      let fx = sepx * P.sep * K.AS * u, fy = sepy * P.sep * K.AS * u;
      if (cnt) { fx += (avx / cnt - vx[i]) * P.ali * K.AA + cx / cnt * P.coh * K.AC; fy += (avy / cnt - vy[i]) * P.ali * K.AA + cy / cnt * P.coh * K.AC; } else al++;
      if (near < 1e8) { dS += near; dC++; }
      if (yi < top + m) fy += (top + m - yi) / m * K.AW * u; else if (yi > bot - m) fy -= (yi - (bot - m)) / m * K.AW * u;
      let fear = W.fear[i];
      if (pr.on) { let dx = xi - pr.x; if (dx > hw) dx -= W.w; else if (dx < -hw) dx += W.w; const dy = yi - pr.y, d = Math.hypot(dx, dy) || 1e-4; if (d < RP) { const f = 1 - d / RP; fx += dx / d * f * K.AP * u; fy += dy / d * f * K.AP * u; fear = Math.max(fear, Math.min(1, f * 2)); } }
      if (food.length) {
        let bj = -1, bd = RF2; for (let j = 0; j < food.length; j++) { let dx = food[j].x - xi; if (dx > hw) dx -= W.w; else if (dx < -hw) dx += W.w; const dy = food[j].y - yi, d2 = dx * dx + dy * dy; if (d2 < bd) { bd = d2; bj = j; } }
        if (bj >= 0) { const d = Math.sqrt(bd) || 1e-4; if (d < eat) { food.splice(bj, 1); W.eaten++; } else { let ex = food[bj].x - xi; if (ex > hw) ex -= W.w; else if (ex < -hw) ex += W.w; fx += ex / d * K.AF * u; fy += (food[bj].y - yi) / d * K.AF * u; } }
      }
      fx += (R() - 0.5) * 2 * K.AN * u; fy += (R() - 0.5) * 2 * K.AN * u - vy[i] * K.DY;
      let ax = vx[i] + fx * dt, ay = vy[i] + fy * dt, s = Math.hypot(ax, ay) || 1e-6;
      const boost = 1 + K.FB * fear, s2 = clamp(s + (v0 * boost - s) * Math.min(1, K.SR * dt), K.VMIN * v0, K.VMAX * v0 * boost);
      ax *= s2 / s; ay *= s2 / s; nx[i] = ax; ny[i] = ay; W.fear[i] = Math.max(0, fear - dt / K.TFEAR);
      sx += ax / s2; sy += ay / s2; mx += xi; my += yi;
    }
    for (let i = 0; i < n; i++) { vx[i] = nx[i]; vy[i] = ny[i]; x[i] = (x[i] + vx[i] * dt + W.w) % W.w; y[i] = clamp(y[i] + vy[i] * dt, 2, W.h * 0.93); W.ph[i] += dt * (7 + Math.hypot(vx[i], vy[i]) / (v0 || 1) * 9); }
    W.ord = n ? Math.hypot(sx, sy) / n : 0; W.nnd = dC ? dS / dC : 0; W.alone = n ? al / n : 0; W.mx = n ? mx / n : W.w / 2; W.my = n ? my / n : W.h / 2;
    for (let j = food.length - 1; j >= 0; j--) { const f = food[j]; f.life -= dt; if (f.y < W.h * 0.88) f.y += K.FS * u * dt; f.x += Math.sin(W.t * 2 + f.s) * 4 * u * dt; if (f.life <= 0) food.splice(j, 1); }
    if (pr.on) {
      const pm = K.PL * u * 0.5;
      if (pr.tx !== null) { let ex = pr.tx - pr.x; if (ex > hw) ex -= W.w; else if (ex < -hw) ex += W.w; let dvx = ex * K.PK, dvy = (pr.ty - pr.y) * K.PK; const s = Math.hypot(dvx, dvy), mxs = K.PVD * v0; if (s > mxs) { dvx *= mxs / s; dvy *= mxs / s; } pr.vx += (dvx - pr.vx) * Math.min(1, 8 * dt); pr.vy += (dvy - pr.vy) * Math.min(1, 8 * dt); }
      else { pr.wa += dt; const tx = W.w * (0.5 + 0.36 * Math.cos(pr.wa * 0.21)), ty = W.h * (0.42 + 0.26 * Math.sin(pr.wa * 0.34)); let dx = tx - pr.x; if (dx > hw) dx -= W.w; else if (dx < -hw) dx += W.w; const dy = ty - pr.y, d = Math.hypot(dx, dy) || 1e-4, sp = K.PV * v0; pr.vx += (dx / d * sp - pr.vx) * Math.min(1, 1.2 * dt); pr.vy += (dy / d * sp - pr.vy) * Math.min(1, 1.2 * dt); }
      pr.x = (pr.x + pr.vx * dt + W.w) % W.w; pr.y = clamp(pr.y + pr.vy * dt, pm * 0.5, W.h * 0.86);
    }
    W.t += dt;
  }
  function addFood(W, x, y, k) { for (let i = 0; i < k; i++) { if (W.food.length >= K.FMAX) W.food.shift(); W.food.push({ x: clamp(x + (W.R() - 0.5) * 26 * W.u, 6, W.w - 6), y: clamp(y + (W.R() - 0.5) * 18 * W.u, 6, W.h * 0.86), life: K.FL, s: W.R() * TAU }); } }

  // ---------- 画面 ----------
  const gc = $('smGraph');
  const small = Math.min(window.innerWidth, window.innerHeight) < 700 || (navigator.hardwareConcurrency || 4) <= 4;
  const P = { sep: K.SEP0, ali: K.ALI0, coh: K.COH0, r: K.R0 };
  let dpr = 1, W = null, bg = null, mode = 'food', running = !RM, visible = true, raf = 0, last = 0, autoN = true, emaDt = 1 / 60, slowT = 0, autoCut = 0;
  const hist = [], marks = []; let gAcc = 0, uiAcc = 0, wordPrev = '';
  function size() { if (!W) { W = mkWorld(small ? K.N_SP : K.N_PC, (Date.now() & 0xffffff) || 1, 960, 440, 1); W.pred.on = true; } }
  function draw() {}
  function fit(c) { const r = c.getBoundingClientRect(), d = Math.min(2, window.devicePixelRatio || 1), w = Math.max(120, Math.round(r.width)), h = Math.max(60, Math.round(r.height)); if (c.width !== Math.round(w * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); } const x = c.getContext('2d'); x.setTransform(d, 0, 0, d, 0, 0); return [w, h, x]; }
  function drawGraph() {
    const [w, h, x] = fit(gc), L = 34, Rm = 10, T = 12, B = 22, pw = w - L - Rm, ph = h - T - B, NP = Math.round(K.GSEC / K.GDT), X = i => L + i / (NP - 1) * pw, Y = v => T + (1 - v) * ph;
    x.clearRect(0, 0, w, h); x.font = '700 11px ' + FONT; x.textBaseline = 'middle';
    x.fillStyle = 'rgba(47,134,181,.08)'; x.fillRect(L, Y(1), pw, Y(K.O2) - Y(1));
    for (const v of [0, 0.5, 1]) { const y = Y(v); x.strokeStyle = v ? '#d5e6ee' : '#9db7c5'; x.lineWidth = 1; x.beginPath(); x.moveTo(L, y); x.lineTo(w - Rm, y); x.stroke(); x.fillStyle = '#4f6b7a'; x.textAlign = 'right'; x.fillText(v.toFixed(1), L - 5, y); }
    x.textAlign = 'center'; x.textBaseline = 'top'; x.fillStyle = '#4f6b7a'; x.fillText(K.GSEC + '秒前', L + 16, h - B + 5); x.fillText('いま', w - Rm - 10, h - B + 5);
    const off = NP - hist.length;
    x.textAlign = 'left'; for (const m of marks) { const xx = X(m.i + off); if (xx < L) continue; x.strokeStyle = '#e8590c'; x.setLineDash([3, 3]); x.beginPath(); x.moveTo(xx, T); x.lineTo(xx, T + ph); x.stroke(); x.setLineDash([]); x.fillStyle = '#b6460a'; const tw = x.measureText(m.s).width; x.fillText(m.s, Math.min(xx + 3, w - Rm - tw), T + 1); }
    if (hist.length > 1) { x.strokeStyle = '#0b6fa0'; x.lineWidth = 2.4; x.lineJoin = 'round'; x.beginPath(); for (let i = 0; i < hist.length; i++) { const xx = X(i + off), yy = Y(hist[i]); i ? x.lineTo(xx, yy) : x.moveTo(xx, yy); } x.stroke(); x.fillStyle = '#0b6fa0'; x.beginPath(); x.arc(X(NP - 1), Y(hist[hist.length - 1]), 4, 0, TAU); x.fill(); }
  }
  const word = o => o < K.O1 ? 'バラバラ' : o < K.O2 ? 'すこしそろっている' : 'よくそろっている';
  function mark(s) { marks.push({ i: hist.length - 1, s }); if (marks.length > 8) marks.shift(); }
  function sample(dt) {
    gAcc += dt; let ch = false;
    while (gAcc >= K.GDT) { gAcc -= K.GDT; hist.push(W.ord); if (hist.length > Math.round(K.GSEC / K.GDT)) { hist.shift(); for (const m of marks) m.i--; while (marks.length && marks[0].i < 0) marks.shift(); } ch = true; }
    return ch;
  }
  function ui(force) {
    const o = W.ord, wd = word(o);
    $('rO').textContent = o.toFixed(2); $('rOW').textContent = wd;
    $('rD').textContent = W.nnd > 0 ? (W.nnd / (K.BL * W.u)).toFixed(1) + '倍' : '—';
    $('rN').textContent = W.n + 'ひき'; $('rNS').textContent = small ? 'スマホ向けのはじめの数' : 'はじめの数は設定';
    $('rE').textContent = W.eaten + 'こ';
    if (force) { $('vSep').textContent = P.sep.toFixed(1) + (P.sep === 0 ? '（なし）' : ''); $('vAli').textContent = P.ali.toFixed(1) + (P.ali === 0 ? '（なし）' : ''); $('vCoh').textContent = P.coh.toFixed(1) + (P.coh === 0 ? '（なし）' : ''); $('vR').textContent = '体の長さの約' + (P.r / K.BL).toFixed(1) + '倍'; $('vN').textContent = W.n + 'ひき'; $('sSep').value = P.sep; $('sAli').value = P.ali; $('sCoh').value = P.coh; $('sR').value = P.r; $('sN').value = W.n;
      const key = [P.sep > 0 ? 1 : 0, P.ali > 0 ? 1 : 0, P.coh > 0 ? 1 : 0].join(','); document.querySelectorAll('[data-pre]').forEach(b => b.classList.toggle('on', b.dataset.pre === key)); }
  }
  const msg = s => { $('smMsg').textContent = s; };
  function sim(dt) { step(W, P, dt); }
  function tick(dt) { if (!running) return; dt = Math.min(dt, 1 / 30); step(W, P, dt); const ch = sample(dt); uiAcc += dt; if (uiAcc > 0.2) { uiAcc = 0; ui(false); } if (ch) drawGraph(); }
  function start() {}
  function setRun(v) { running = v; const b = $('smPause'); b.textContent = v ? '⏸ とめる' : '▶ うごかす'; b.setAttribute('aria-pressed', String(!v)); if (v) start(); else draw(); }
  $('smPause').addEventListener('click', () => setRun(!running));
  document.addEventListener('visibilitychange', () => { visible = !document.hidden; if (visible) start(); });

  // ---------- そうさ ----------
  function setMode(m) { mode = m; $('mFood').classList.toggle('on', m === 'food'); $('mPred').classList.toggle('on', m === 'pred'); $('mFood').setAttribute('aria-pressed', String(m === 'food')); $('mPred').setAttribute('aria-pressed', String(m === 'pred')); if (m === 'pred') setPred(true); if (!running) draw(); }
  function setPred(on) { W.pred.on = on; if (!on) W.pred.tx = null; const b = $('smPredOn'); b.textContent = on ? '大きな魚：いる' : '大きな魚：いない'; b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on)); if (!on && mode === 'pred') setMode('food'); if (!running) draw(); }
  $('mFood').addEventListener('click', () => { setMode('food'); msg('海の中をタップすると、エサが落ちます。近くの魚が気づいて、集まってきます。'); });
  $('mPred').addEventListener('click', () => { setMode('pred'); msg('海の中をなぞると、大きな魚が指についてきます（この間は、見る向きは回りません）。群れが割れて、よけるようすを見てみましょう。'); });
  $('smPredOn').addEventListener('click', () => { setPred(!W.pred.on); msg(W.pred.on ? '大きな魚が、ひとりでゆっくり泳ぎます。近づくと、小さな魚はにげます。' : '大きな魚を、海から出しました。'); });
  let lastDrop = 0, firstFood = true; const up = () => { W.pred.tx = null; };
  function act(x, y, first) {
    if (mode === 'pred') { W.pred.on = true; W.pred.tx = x; W.pred.ty = Math.min(y, W.h * 0.86); }
    else { const tm = performance.now(); if (first || tm - lastDrop > 110) { addFood(W, x, y, first ? K.FDROP : 1); lastDrop = tm; if (firstFood) { firstFood = false; msg('エサをまきました。エサに気づく魚と、気づかない魚がいます（気づく距離は設定です）。'); } } }
  }
  $('sSep').max = $('sAli').max = $('sCoh').max = K.WMAX; $('sR').min = K.RMIN; $('sR').max = K.RMAX; $('sN').min = K.NMIN; $('sN').max = K.NMAX;
  const bind = (id, fn) => $(id).addEventListener('input', e => { fn(+e.target.value); ui(true); if (!running) draw(); });
  bind('sSep', v => { P.sep = v; }); bind('sAli', v => { P.ali = v; }); bind('sCoh', v => { P.coh = v; }); bind('sR', v => { P.r = v; });
  bind('sN', v => { setN(W, v); autoN = false; autoCut = 0; });
  for (const id of ['sSep', 'sAli', 'sCoh', 'sR', 'sN']) $(id).addEventListener('change', () => mark({ sSep: '①', sAli: '②', sCoh: '③', sR: '範囲', sN: '数' }[id] + 'を変えた'));
  const PRE = { '1,1,1': ['3つともあり', 'きまりを3つとも入れました。だんだん群れにもどります。'], '0,1,1': ['①なし', '「はなれる」を消しました。魚どうしが、重なるくらい近づきます。'], '1,0,1': ['②なし', '「そろえる」を消しました。集まるけれど、向きはそろいません。'], '1,1,0': ['③なし', '「よる」を消しました。向きはそろいますが、となりとのきょりが広がっていきます。'], '0,0,0': ['ぜんぶなし', 'きまりを全部消しました。それぞれが好きな向きに泳ぎます。'] };
  function preset(key) { const a = key.split(',').map(Number); P.sep = a[0] * K.SEP0; P.ali = a[1] * K.ALI0; P.coh = a[2] * K.COH0; mark(PRE[key][0]); msg(PRE[key][1]); ui(true); drawGraph(); }
  document.querySelectorAll('[data-pre]').forEach(b => b.addEventListener('click', () => preset(b.dataset.pre)));
  $('smShuffle').addEventListener('click', () => { shuffle(W); mark('やり直し'); msg('魚をバラバラにしました。向きのそろい方が、0に近い所から上がっていくか、見てみましょう。'); ui(true); draw(); drawGraph(); });

  // ---------- くらべる実験（上の海とは別に、計算だけ行う） ----------
  const CONDS = [['3つともあり', 1, 1, 1], ['① はなれる なし', 0, 1, 1], ['② そろえる なし', 1, 0, 1], ['③ よる なし', 1, 1, 0], ['ぜんぶなし', 0, 0, 0]];
  function runCond(c) {
    const W2 = mkWorld(K.CN, K.CSEED, K.CW, K.CH), P2 = { sep: c[1] * K.SEP0, ali: c[2] * K.ALI0, coh: c[3] * K.COH0, r: K.R0 }; let so = 0, sd = 0, cd = 0, sa = 0;
    for (let k = 0; k < K.CSTEPS; k++) { step(W2, P2, 1 / 60); if (k >= K.CSTEPS - K.CAVG) { so += W2.ord; sa += W2.alone; if (W2.nnd > 0) { sd += W2.nnd; cd++; } } }
    return { name: c[0], o: so / K.CAVG, d: cd ? sd / cd / (K.BL * W2.u) : null, alone: sa / K.CAVG };
  }
  let cmpRes = null;
  function showCmp(res) { $('smCmpBox').hidden = false; $('smCmpBody').innerHTML = res.map(r => '<tr><td>' + r.name + '</td><td class="n">' + r.o.toFixed(2) + '（' + word(r.o) + '）</td><td class="n">' + (r.d === null ? '—' : '体の長さの' + r.d.toFixed(1) + '倍') + '</td><td class="n">' + (r.alone * 100).toFixed(0) + '%</td></tr>').join(''); }
  $('smCmp').addEventListener('click', () => {
    const b = $('smCmp'); b.disabled = true; const res = []; let i = 0;
    const next = () => { if (i < CONDS.length) { b.textContent = '計算中… ' + (i + 1) + '/' + CONDS.length; setTimeout(() => { res.push(runCond(CONDS[i++])); next(); }, 30); } else { cmpRes = res; showCmp(res); b.disabled = false; b.textContent = '⏩ 5つの条件をくらべる'; msg('くらべた結果を、下の表に出しました（このページの設定での1回の結果です）。'); } };
    next();
  });

  // ---------- シェア ----------
  const shareText = () => '魚' + W.n + 'ひきの群れ：向きのそろい方 ' + W.ord.toFixed(2) + '（' + word(W.ord) + '）。きまりは「はなれる・そろえる・よる」の3つだけ｜魚の群れシミュレーター';
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }

  Object.assign(g, { K, P, world: () => W, sim, tick, act, up, addFood, setN: n => { setN(W, n); ui(true); }, setMode, mode: () => mode, setPred, preset, setRun, running: () => running, word, ui, shareText, runCond, CONDS, shuffle: () => { shuffle(W); hist.length = 0; hist.push(W.ord); marks.length = 0; ui(true); drawGraph(); } });
  let rz = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { size(); draw(); drawGraph(); }, 120); });
  size(); hist.push(W.ord); ui(true); draw(); drawGraph();
  if (RM) { setRun(false); msg('動きをへらす設定になっているので、とめた状態ではじめています。「▶ うごかす」で動きます。'); } else start();

  // ---------- テスト用 ----------
  window.__t = {
    K,
    set(o) { o = o || {}; if (o.sep !== undefined) P.sep = clamp(+o.sep, 0, K.WMAX); if (o.ali !== undefined) P.ali = clamp(+o.ali, 0, K.WMAX); if (o.coh !== undefined) P.coh = clamp(+o.coh, 0, K.WMAX); if (o.r !== undefined) P.r = clamp(+o.r, K.RMIN, K.RMAX); if (o.n !== undefined) { setN(W, +o.n); autoN = false; } if (o.pred !== undefined) setPred(!!o.pred); ui(true); draw(); return this.s; },
    order() { return +W.ord.toFixed(4); },
    seed(s, n) { const pon = W.pred.on; W = mkWorld(n || W.n, s || 1, W.w, W.h, W.u); W.pred.on = pon; hist.length = 0; marks.length = 0; ui(true); draw(); drawGraph(); return this.order(); },
    run(steps, dt) { for (let i = 0; i < (steps || 1); i++) { step(W, P, dt || 1 / 60); sample(dt || 1 / 60); } ui(true); draw(); drawGraph(); return this.order(); },
    avg(steps, dt) { let s = 0; for (let i = 0; i < steps; i++) { step(W, P, dt || 1 / 60); s += W.ord; } ui(true); draw(); return +(s / steps).toFixed(4); },
    food(x, y, k) { addFood(W, x * W.w, y * W.h, k || K.FDROP); draw(); return W.food.length; },
    pred(x, y) { setPred(true); W.pred.x = x * W.w; W.pred.y = y * W.h; W.pred.tx = null; draw(); return this.s.pred; },
    mode(m) { setMode(m); return mode; }, pause(v) { setRun(!v); return running; }, shuffle() { shuffle(W); ui(true); draw(); return this.order(); },
    compare() { cmpRes = CONDS.map(runCond); showCmp(cmpRes); return cmpRes.map(r => ({ name: r.name, o: +r.o.toFixed(4), d: r.d === null ? null : +r.d.toFixed(3), alone: +r.alone.toFixed(4) })); },
    auto(v) { autoN = !!v; return autoN; },
    get s() { let inb = true, fear = 0; for (let i = 0; i < W.n; i++) { if (!(W.x[i] >= 0 && W.x[i] <= W.w && W.y[i] >= 0 && W.y[i] <= W.h) || !isFinite(W.vx[i])) inb = false; if (W.fear[i] > 0.3) fear++; }
      return { n: W.n, sep: P.sep, ali: P.ali, coh: P.coh, r: P.r, order: +W.ord.toFixed(4), nnd: W.nnd > 0 ? +(W.nnd / (K.BL * W.u)).toFixed(3) : null, alone: +W.alone.toFixed(4), eaten: W.eaten, food: W.food.length, pred: { on: W.pred.on, x: +(W.pred.x / W.w).toFixed(3), y: +(W.pred.y / W.h).toFixed(3) }, fear, inBounds: inb, w: W.w, h: W.h, u: +W.u.toFixed(3), small, autoN, autoCut, mode, running, reducedMotion: RM, hist: hist.length, marks: marks.map(m => m.s), hud: $('smO').textContent + ' ' + $('smOW').textContent, msg: $('smMsg').textContent, share: shareText() }; },
  };
})();
