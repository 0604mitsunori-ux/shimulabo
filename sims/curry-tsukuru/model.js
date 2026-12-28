// 元のページのプログラム（計算・つまみ・グラフ）。scripts/renew_curry_tsukuru.py が作る
export const g = {};
//BEGIN
(() => {
  'use strict';
  const K = {"BOIL": 99.5, "T0": 20, "FRY_M": 0.75, "SIM_M": 0.6, "BLOCK": 20, "WATER_MAX": 1200, "WPB": 140, "EASY_TOL": 22, "HARD_TOL": 11, "PASS": 60, "S2": 75, "S3": 90}, SRC = {"ALPHA": 0.111, "SOFT": {"potato": [145, 0.3, 0.87], "carrot": [98, 0.275, 0.88], "pumpkin": [101, 0.606, 0.94]}, "THETA_POTATO": 6.8, "SAFE_T": 75, "SAFE_MIN": 1, "GEL_T": 62, "ROUX_T": 90}, ING = {"beef": {"n": "牛肉", "g": "肉", "h": 2.4, "wall": "#a8323a", "skin": "#e9d2bd", "cw": "#7a4a30", "cs": "#8a5a3c", "cut": 1, "meat": 1}, "pork": {"n": "ぶた肉", "g": "肉", "h": 2.2, "wall": "#dd8f8c", "skin": "#f5e6da", "cw": "#c39a78", "cs": "#e0c7a6", "cut": 1, "meat": 1}, "chicken": {"n": "とり肉", "g": "肉", "h": 2.4, "wall": "#efb9a6", "skin": "#f1d49a", "cw": "#ead2ae", "cs": "#d9a45a", "cut": 1, "meat": 1}, "shrimp": {"n": "えび", "g": "海", "h": 1.2, "cut": 0, "meat": 1, "num": 9, "r": 1.25}, "squid": {"n": "いか", "g": "海", "h": 1.0, "cut": 0, "meat": 1, "num": 9, "r": 1.3}, "chickpea": {"n": "ひよこ豆", "g": "豆", "h": 1.0, "cut": 0, "num": 24, "r": 0.55}, "redbean": {"n": "赤い豆", "g": "豆", "h": 1.0, "cut": 0, "num": 20, "r": 0.65}, "potato": {"n": "じゃがいも", "g": "野菜", "h": 4.0, "wall": "#ead08a", "skin": "#ecd08c", "cw": "#efc963", "cs": "#dfb04c", "cut": 1, "soft": 1}, "carrot": {"n": "にんじん", "g": "野菜", "h": 3.0, "wall": "#ef8a35", "skin": "#df6f1c", "cw": "#ea7a22", "cs": "#d8661a", "cut": 1, "soft": 1}, "pumpkin": {"n": "かぼちゃ", "g": "野菜", "h": 2.6, "wall": "#f0a92e", "skin": "#3f6b3a", "cw": "#e59a20", "cs": "#3a5a2c", "cut": 1, "soft": 1}, "eggplant": {"n": "なす", "g": "野菜", "h": 3.4, "wall": "#efe6c0", "skin": "#46285f", "cw": "#c9ab6a", "cs": "#3c2340", "cut": 1}, "pepper": {"n": "ピーマン", "g": "野菜", "h": 0.9, "wall": "#9ccf62", "skin": "#3f8a35", "cw": "#8aa848", "cs": "#4d7a2c", "cut": 1}, "tomato": {"n": "トマト", "g": "野菜", "h": 3.2, "wall": "#e8573f", "skin": "#cf2f22", "cw": "#d5482c", "cs": "#b83320", "cut": 1}, "mushroom": {"n": "きのこ", "g": "野菜", "h": 0.8, "cut": 0, "num": 12, "r": 1.05}, "okra": {"n": "オクラ", "g": "野菜", "h": 0.8, "cut": 0, "num": 14, "r": 0.75}, "onion": {"n": "玉ねぎ", "g": "野菜", "h": 3.0, "wall": "#eef0d2", "skin": "#f4f1dc", "cw": "#e8dfae", "cs": "#e8dfae", "cut": 1}}, WHO = [{"id": "kaba", "n": "モフ", "k": "かばの", "say": "大きめの具が ほくほくで、とろっと したのが すき！", "t": [52, 58, 58, 0, 24]}, {"id": "fuku", "n": "ヨル", "k": "ふくろうの", "say": "玉ねぎの あまみが たっぷり出た カレーを、おねがい。", "t": [55, 88, 48, 0, 28]}, {"id": "hari", "n": "チク", "k": "はりねずみの", "say": "さらっとしていて、いもは やわらか〜いのが いいな。", "t": [70, 52, 26, 0, 56]}];
  const $ = id => document.getElementById(id), TAU = Math.PI * 2, PI = Math.PI;
  const clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t, sm = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  const RM = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  function mulb(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  let rnd = mulb((Date.now() & 0xffffff) + 7);
  const hex = h => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
  const mixc = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
  const css = (c, a) => a === undefined ? `rgb(${c[0] | 0},${c[1] | 0},${c[2] | 0})` : `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`;
  function ramp(st, t) { for (let i = 1; i < st.length; i++) if (t <= st[i][0]) return mixc(st[i - 1][1], st[i][1], clamp((t - st[i - 1][0]) / (st[i][0] - st[i - 1][0]), 0, 1)); return st[st.length - 1][1]; }
  const mk = (w, h) => { const c = document.createElement('canvas'); c.width = Math.max(1, Math.ceil(w)); c.height = Math.max(1, Math.ceil(h)); return c; };

  // ---------- ノイズ（256×256・くり返し） ----------
  const NZ = 256, noise = new Float32Array(NZ * NZ);
  (() => { const r = mulb(4107); let amp = 1, tot = 0;
    for (let o = 8; o <= 64; o *= 2) { const g = new Float32Array(o * o); for (let i = 0; i < o * o; i++) g[i] = r() * 2 - 1; tot += amp;
      for (let y = 0; y < NZ; y++) for (let x = 0; x < NZ; x++) { const u = x / NZ * o, v = y / NZ * o, i = u | 0, j = v | 0; let a = u - i, b = v - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); const i1 = (i + 1) % o, j1 = (j + 1) % o;
        noise[y * NZ + x] += amp * lerp(lerp(g[j * o + i], g[j * o + i1], a), lerp(g[j1 * o + i], g[j1 * o + i1], a), b); } amp *= .5; }
    for (let i = 0; i < noise.length; i++) noise[i] /= tot; })();
  function nz(u, v) { u = ((u % NZ) + NZ) % NZ; v = ((v % NZ) + NZ) % NZ; const i = u | 0, j = v | 0, a = u - i, b = v - j, i1 = (i + 1) & 255, j1 = ((j + 1) & 255) * NZ, j0 = j * NZ; const p = noise[j0 + i], q = noise[j0 + i1], r = noise[j1 + i], s = noise[j1 + i1]; const t = p + (q - p) * a; return t + (r + (s - r) * a - t) * b; }

  // ---------- やわらかい粒（かげ・湯気） ----------
  function soft(col, a) { const c = mk(64, 64), g = c.getContext('2d'), q = g.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, `rgba(${col},${a})`); q.addColorStop(.5, `rgba(${col},${a * .45})`); q.addColorStop(1, `rgba(${col},0)`); g.fillStyle = q; g.fillRect(0, 0, 64, 64); return c; }
  const SHD = soft('30,14,4', .62), PUFF = (() => { const c = mk(160, 160), g = c.getContext('2d'), s = soft('255,252,246', .5), r = mulb(9); for (let i = 0; i < 16; i++) { const w = 46 + r() * 50, a = r() * TAU, d = r() * 40; g.globalAlpha = .4; g.drawImage(s, 80 + Math.cos(a) * d - w / 2, 80 + Math.sin(a) * d - w / 2, w, w); } return c; })();
  function shadow(g, x, y, rx, ry, a) { g.globalAlpha = a; g.drawImage(SHD, x - rx, y - ry, rx * 2, ry * 2); g.globalAlpha = 1; }

  // ---------- 具の形（cm。どれも凸な多角形） ----------
  function ellPts(rx, ry, n, wob, seed, pw) { const r = mulb(seed), o = [], ph = r() * 6; for (let i = 0; i < n; i++) { const a = i / n * TAU, c = Math.cos(a), s = Math.sin(a), w = 1 + wob * (Math.sin(a * 2 + ph) * .6 + Math.sin(a * 3 + ph * 2) * .4), p = pw || 1; o.push([Math.sign(c) * Math.pow(Math.abs(c), p) * rx * w, Math.sign(s) * Math.pow(Math.abs(s), p) * ry * w]); } return o; }
  function hull(p) { p = p.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]); const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]), l = [], u = []; for (const q of p) { while (l.length > 1 && cr(l[l.length - 2], l[l.length - 1], q) <= 0) l.pop(); l.push(q); } for (const q of p.reverse()) { while (u.length > 1 && cr(u[u.length - 2], u[u.length - 1], q) <= 0) u.pop(); u.push(q); } l.pop(); u.pop(); return l.concat(u); }
  const SHAPE = {
    potato: () => ellPts(4.5, 3.3, 34, .04, 5, .92), onion: () => ellPts(3.9, 3.5, 32, .015, 3, .95),
    carrot: () => { const o = []; for (let i = 0; i <= 10; i++) { const t = i / 10; o.push([-7 + 14 * t, -lerp(2.05, .62, Math.pow(t, 1.15))]); } o.push([7.35, -.3], [7.35, .3]); for (let i = 10; i >= 0; i--) { const t = i / 10; o.push([-7 + 14 * t, lerp(2.05, .62, Math.pow(t, 1.15))]); } o.push([-7.4, 1.3], [-7.4, -1.3]); return o; },
    beef: () => ellPts(5.6, 3.7, 34, .035, 11, .72), pork: () => ellPts(5.4, 3.6, 34, .03, 23, .7), chicken: () => ellPts(5.4, 3.9, 34, .05, 31, .85),
    pumpkin: () => { const o = []; for (let i = 0; i <= 22; i++) { const a = PI * i / 22; o.push([Math.cos(a) * 6, 2.6 - Math.sin(a) * 5.4]); } o.push([-5.4, 3], [5.4, 3]); return o; },
    eggplant: () => { const o = []; for (let i = 0; i < 34; i++) { const a = i / 34 * TAU, x = Math.cos(a); o.push([x * 6.6, Math.sin(a) * lerp(2.7, 1.9, (x + 1) / 2)]); } return o; },
    pepper: () => ellPts(4.3, 3, 32, .03, 41, .8), tomato: () => ellPts(3.7, 3.4, 32, .015, 17, .95),
  };
  const TS = 34;   // 絵の細かさ（1cm あたりのピクセル）
  const TEX = {};
  function texture(id, ck) {
    const key = id + (ck ? 1 : 0); if (TEX[key]) return TEX[key];
    const P = hull(SHAPE[id]()), c = mk(17 * TS, 12 * TS), g = c.getContext('2d'), r = mulb(id.length * 77 + id.charCodeAt(0)); g.translate(c.width / 2, c.height / 2); g.scale(TS, TS); g.lineCap = 'round';
    const all = f => { g.fillStyle = f; g.fillRect(-9, -7, 18, 14); }, rad = (x, y, R, a, b) => { const q = g.createRadialGradient(x, y, 0, x, y, R); q.addColorStop(0, a); q.addColorStop(1, b); return q; };
    const poly = () => { g.beginPath(); P.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath(); };
    const specks = (n, col, a, b, al) => { for (let i = 0; i < n; i++) { g.globalAlpha = al * (.4 + r() * .6); g.fillStyle = col; g.beginPath(); g.ellipse((r() - .5) * 16, (r() - .5) * 9, a + r() * b, a * .7 + r() * b * .6, r() * 3, 0, TAU); g.fill(); } g.globalAlpha = 1; };
    if (id === 'potato') { all(rad(-1.4, -1.2, 6, ck ? '#fde7a0' : '#fbeeb9', ck ? '#e8ba50' : '#e7cd84')); specks(150, '#fffbe2', .04, .1, .5); specks(60, '#c69a48', .03, .05, .35);
      if (!ck) for (let i = 0; i < 9; i++) { g.strokeStyle = 'rgba(255,253,235,.45)'; g.lineWidth = .28; g.beginPath(); const y = -3 + i * .75; g.moveTo(-4, y + r() * .3); g.quadraticCurveTo(0, y - .5 + r(), 4, y + r() * .4); g.stroke(); } }
    else if (id === 'carrot') { const q = g.createLinearGradient(0, -2.2, 0, 2.2); q.addColorStop(0, '#f79a45'); q.addColorStop(.3, '#ffad58'); q.addColorStop(.62, ck ? '#e87b1d' : '#f1852c'); q.addColorStop(1, ck ? '#bf5410' : '#cc6215'); all(q); for (let i = 0; i < 46; i++) { const x = -7 + r() * 14, y = (r() - .5) * 3.4, l = .25 + r() * .8; g.strokeStyle = r() < .5 ? 'rgba(170,70,10,.32)' : 'rgba(255,214,150,.4)'; g.lineWidth = .05 + r() * .05; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + .12, y + l / 2, x, y + l); g.stroke(); } }
    else if (id === 'onion') { all(rad(-1.2, -1.2, 5, '#ffffff', '#e4e6bc')); for (let i = -7; i <= 7; i++) { g.strokeStyle = i % 2 ? 'rgba(150,170,100,.42)' : 'rgba(255,255,255,.9)'; g.lineWidth = .07; g.beginPath(); g.moveTo(-3.9, i * .05); g.bezierCurveTo(-2, i * .5, 2, i * .5, 3.9, i * .05); g.stroke(); } g.fillStyle = 'rgba(200,190,130,.6)'; g.beginPath(); g.arc(-3.7, 0, .4, 0, TAU); g.fill(); }
    else if (id === 'beef' || id === 'pork' || id === 'chicken') {
      const C = { beef: ['#cf4850', '#a22a35', '#f4d7c8', '#8d5838', '#5e3520'], pork: ['#f5b3ad', '#e08e8c', '#fdf1e8', '#dcb68e', '#b48558'], chicken: ['#fbd5c4', '#eeb49f', '#fff2de', '#f7e3bf', '#dcae68'] }[id];
      all(ck ? rad(-1, -1, 7, C[3], C[4]) : rad(-1, -1, 7, C[0], C[1])); g.lineWidth = .06;
      for (let i = 0; i < 90; i++) { const x = (r() - .5) * 12, y = (r() - .5) * 8; g.strokeStyle = ck ? (r() < .5 ? 'rgba(50,25,10,.25)' : 'rgba(255,225,180,.28)') : 'rgba(110,10,20,.13)'; g.beginPath(); g.moveTo(x, y); g.lineTo(x + .7 + r(), y + (r() - .5) * .5); g.stroke(); }
      for (let i = 0; i < (id === 'beef' ? 40 : 9); i++) { let x = (r() - .5) * 10, y = (r() - .5) * 6; g.strokeStyle = C[2]; g.globalAlpha = ck ? .35 : .85; g.lineWidth = .03 + r() * .1; g.beginPath(); g.moveTo(x, y); for (let j = 0; j < 3; j++) { const X = x + .4 + r() * .7, Y = y + (r() - .5) * .55; g.quadraticCurveTo(x + .3, y + (r() - .5) * .5, X, Y); x = X; y = Y; } g.stroke(); } g.globalAlpha = 1;
      poly(); g.strokeStyle = ck ? css(mixc(hex(C[2]), hex(C[4]), .5)) : C[2]; g.lineWidth = id === 'pork' ? 1.1 : .55; g.stroke(); if (ck) specks(40, C[4], .12, .35, .5); }
    else if (id === 'pumpkin') { all(rad(0, 2.4, 6, ck ? '#ffb934' : '#ffd064', ck ? '#e79a1a' : '#f6aa35')); for (let i = 0; i < 60; i++) { const a = PI * r(), d = 1 + r() * 3.5; g.strokeStyle = 'rgba(255,238,160,.35)'; g.lineWidth = .07; g.beginPath(); g.moveTo(Math.cos(a) * d, 2.6 - Math.sin(a) * d); g.lineTo(Math.cos(a) * (d + .9), 2.6 - Math.sin(a) * (d + .9)); g.stroke(); }
      g.lineWidth = .75; g.strokeStyle = '#2f5b31'; g.beginPath(); g.ellipse(0, 2.6, 6, 5.4, 0, PI, TAU); g.stroke(); g.lineWidth = .2; g.strokeStyle = '#a9b650'; g.beginPath(); g.ellipse(0, 2.6, 5.55, 4.95, 0, PI, TAU); g.stroke(); }
    else if (id === 'eggplant') { const q = g.createLinearGradient(0, -2.7, 0, 2.7); q.addColorStop(0, ck ? '#6a4560' : '#5b3a86'); q.addColorStop(.28, ck ? '#8a5f74' : '#8d6cb8'); q.addColorStop(.45, ck ? '#55304a' : '#4b2a72'); q.addColorStop(1, ck ? '#2c1524' : '#25123e'); all(q); if (!ck) { g.fillStyle = '#5b8a3b'; g.beginPath(); g.moveTo(6.8, -2); g.lineTo(4.6, -1.5); g.lineTo(5.3, -.6); g.lineTo(4.2, 0); g.lineTo(5.3, .7); g.lineTo(4.6, 1.5); g.lineTo(6.8, 2); g.fill(); } }
    else if (id === 'pepper') { all(rad(-1.3, -1.2, 5, ck ? '#a5b84e' : '#8ed052', ck ? '#5d8230' : '#2f7f30')); for (const y of [-1.1, .3, 1.5]) { g.strokeStyle = 'rgba(20,70,20,.35)'; g.lineWidth = .3; g.beginPath(); g.moveTo(-4, y * .5); g.quadraticCurveTo(0, y * 1.5, 4, y * .5); g.stroke(); g.strokeStyle = 'rgba(230,255,190,.5)'; g.lineWidth = .16; g.beginPath(); g.moveTo(-3, y * .7 - .45); g.quadraticCurveTo(0, y * 1.5 - .5, 2.6, y * .7 - .4); g.stroke(); } }
    else if (id === 'tomato') { all(rad(-1.2, -1.2, 4.6, ck ? '#ee6a46' : '#ff7a5c', ck ? '#b1301d' : '#d22b1e')); g.fillStyle = 'rgba(255,240,225,.55)'; g.beginPath(); g.ellipse(-1.5, -1.6, .9, .4, -.6, 0, TAU); g.fill(); if (!ck) { g.strokeStyle = '#4f8a35'; g.lineWidth = .3; for (let i = 0; i < 5; i++) { const a = i / 5 * TAU; g.beginPath(); g.moveTo(1.6, 0); g.lineTo(1.6 + Math.cos(a) * 1.1, Math.sin(a) * 1.1); g.stroke(); } } }
    return TEX[key] = c;
  }

  // ---------- 切る（凸多角形を直線で2つに分ける） ----------
  // a・b は包丁の線の2点。切れたら [かたほう, もうかたほう]、かすっただけなら null
  function split(p, a, b) {
    const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy); if (L < .01) return null;
    const n = p.pts.length, d = p.pts.map(q => ((q[0] - a[0]) * dy - (q[1] - a[1]) * dx) / L);
    if (Math.max(...d) < .12 || Math.min(...d) > -.12) return null;
    const A = [], Ae = [], B = [], Be = [];
    for (let i = 0; i < n; i++) { const j = (i + 1) % n, P = p.pts[i], Q = p.pts[j], di = d[i], dj = d[j];
      if (di >= 0) { A.push(P); Ae.push(p.ed[i]); } else { B.push(P); Be.push(p.ed[i]); }
      if ((di >= 0) !== (dj >= 0)) { const t = di / (di - dj), X = [lerp(P[0], Q[0], t), lerp(P[1], Q[1], t)], s = ((X[0] - a[0]) * dx + (X[1] - a[1]) * dy) / L; if (s < -1.1 || s > L + 1.1) return null; A.push(X); B.push(X.slice()); if (di >= 0) { Ae.push(1); Be.push(p.ed[i]); } else { Be.push(1); Ae.push(p.ed[i]); } } }
    const mkp = (pts, ed) => ({ id: p.id, pts, ed, x: p.x, y: p.y, vx: 0, vy: 0, spr: null });
    if (area(A) < .12 || area(B) < .12) return null;
    return [mkp(A, Ae), mkp(B, Be)];
  }
  function area(p) { let s = 0; for (let i = 0; i < p.length; i++) { const q = p[(i + 1) % p.length]; s += p[i][0] * q[1] - q[0] * p[i][1]; } return Math.abs(s / 2); }
  function perim(p) { let s = 0; for (let i = 0; i < p.length; i++) { const q = p[(i + 1) % p.length]; s += Math.hypot(p[i][0] - q[0], p[i][1] - q[1]); } return s; }
  function cen(p) { let x = 0, y = 0, s = 0; for (let i = 0; i < p.length; i++) { const q = p[(i + 1) % p.length], c = p[i][0] * q[1] - q[0] * p[i][1]; s += c; x += (p[i][0] + q[0]) * c; y += (p[i][1] + q[1]) * c; } return [x / (3 * s), y / (3 * s)]; }
  // 体積と表面積のわりあいが同じ球の半径（cm）
  const eqR = p => { const A = area(p.pts), h = ING[p.id].h; return Math.max(.3, 3 * A * h / (2 * A + perim(p.pts) * h)); };

  // ---------- 1切れの絵（上の面＋切り口の側面） ----------
  function pieceSprite(p, S, rot, hp, ck, coat, rd, sq) {
    const I = ING[p.id], c0 = cen(p.pts), cs = Math.cos(rot), sn = Math.sin(rot); sq = sq || .84;
    let pts = p.pts.map(q => { const x = q[0] - c0[0], y = q[1] - c0[1]; return [(x * cs - y * sn) * S, (x * sn + y * cs) * S * sq]; }), ed = p.ed.slice();
    for (let k = 0; k < (rd > .55 ? 2 : 1); k++) { const q = .1 + .16 * clamp(rd * (k ? .8 : 1.6), 0, 1), o = [], e = []; for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; o.push([lerp(a[0], b[0], q), lerp(a[1], b[1], q)], [lerp(a[0], b[0], 1 - q), lerp(a[1], b[1], 1 - q)]); e.push(ed[i], ed[i]); } pts = o; ed = e; }
    let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const q of pts) { x0 = Math.min(x0, q[0]); x1 = Math.max(x1, q[0]); y0 = Math.min(y0, q[1]); y1 = Math.max(y1, q[1]); }
    const D = 2, c = mk((x1 - x0 + 6) * D, (y1 - y0 + hp + 6) * D), g = c.getContext('2d'); g.scale(D, D); g.translate(3 - x0, 3 - y0);
    const w0 = mixc(hex(I.wall), hex(I.cw), ck), s0 = mixc(hex(I.skin), hex(I.cs), ck);
    let sg = 0; for (let i = 0; i < pts.length; i++) { const q = pts[(i + 1) % pts.length]; sg += pts[i][0] * q[1] - q[0] * pts[i][1]; } sg = sg > 0 ? 1 : -1;
    for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length], ex = b[0] - a[0], ey = b[1] - a[1], l = Math.hypot(ex, ey) || 1, nx = ey / l * sg, ny = -ex / l * sg; if (ny <= .001) continue;
      const lum = .84 - nx * .16 - (1 - ny) * .06, col = (ed[i] ? w0 : s0).map(v => v * lum), q = g.createLinearGradient(0, Math.min(a[1], b[1]), 0, Math.max(a[1], b[1]) + hp); q.addColorStop(0, css(col)); q.addColorStop(1, css([col[0] * .8, col[1] * .7, col[2] * .55])); g.fillStyle = q; g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.lineTo(b[0], b[1] + hp); g.lineTo(a[0], a[1] + hp); g.closePath(); g.fill(); g.strokeStyle = q; g.lineWidth = .7; g.stroke(); }
    const path = () => { g.beginPath(); pts.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); };
    g.save(); path(); g.clip(); g.scale(1, sq); g.rotate(rot); g.translate(-c0[0] * S, -c0[1] * S); g.scale(S / TS, S / TS); const t0 = texture(p.id, 0); g.drawImage(t0, -t0.width / 2, -t0.height / 2); if (ck > .02) { const t1 = texture(p.id, 1); g.globalAlpha = ck; g.drawImage(t1, -t1.width / 2, -t1.height / 2); } g.restore();
    g.save(); path(); g.clip(); let q = g.createLinearGradient(x0, y0, x1 * .6, y1); q.addColorStop(0, 'rgba(255,255,255,.34)'); q.addColorStop(.45, 'rgba(255,255,255,0)'); q.addColorStop(1, 'rgba(60,20,0,.22)'); g.fillStyle = q; g.fillRect(x0, y0, x1 - x0, y1 - y0); path(); g.strokeStyle = 'rgba(255,255,255,.5)'; g.lineWidth = 1.6; g.stroke(); g.restore();
    if (coat) { g.save(); g.globalCompositeOperation = 'source-atop'; q = g.createLinearGradient(0, y0, 0, y1 + hp); q.addColorStop(0, css(coat.c, coat.a * .5)); q.addColorStop(.5, css(coat.c, coat.a * .85)); q.addColorStop(1, css(coat.c.map(v => v * .85), Math.min(1, coat.a * 1.5))); g.fillStyle = q; g.fillRect(x0 - 3, y0 - 3, x1 - x0 + 6, y1 - y0 + hp + 6);
      path(); g.clip(); gloss(g, x0, y0, x1 - x0, y1 - y0, coat.g); g.restore(); }
    return { c, ox: 3 - x0, oy: 3 - y0, w: c.width / D, h: c.height / D, rx: (x1 - x0) / 2, ry: (y1 - y0) / 2, hp };
  }
  function gloss(g, x, y, w, h, a) { g.save(); g.globalAlpha = a; g.fillStyle = '#fffbe8'; g.beginPath(); g.ellipse(x + w * .34, y + h * .3, w * .19, h * .085, -.35, 0, TAU); g.fill(); g.globalAlpha = a * .7; g.beginPath(); g.ellipse(x + w * .58, y + h * .2, w * .06, h * .045, -.2, 0, TAU); g.fill(); g.restore(); }

  // ---------- 切らない具の絵 ----------
  function miniSprite(id, r, ck, coat, seed) {
    const D = 2, R = r * 1.5 + 5, c = mk(R * 2 * D, R * 2 * D), g = c.getContext('2d'), q = mulb(seed), A = q() * TAU; g.scale(D, D); g.translate(R, R); g.lineCap = 'round'; g.lineJoin = 'round';
    const M = (a, b) => css(mixc(hex(a), hex(b), ck));
    if (id === 'shrimp') { g.scale(1, .92); g.rotate(A); const a0 = -2.7, a1 = 1.25, W = t => r * (t < .12 ? lerp(.3, .46, t / .12) : lerp(.46, .17, (t - .12) / .88)), P = (t, k) => { const a = lerp(a0, a1, t), d = r * .66 + W(t) * k; return [Math.cos(a) * d, Math.sin(a) * d]; };
      const body = dy => { g.beginPath(); for (let j = 0; j <= 24; j++) { const p = P(j / 24, 1); g.lineTo(p[0], p[1] + dy); } for (let j = 24; j >= 0; j--) { const p = P(j / 24, -1); g.lineTo(p[0], p[1] + dy); } g.closePath(); };
      const tail = (dy, c) => { const p = P(1, 0), b = a1 + PI / 2; g.fillStyle = c; for (const q of [-.55, 0, .55]) { g.beginPath(); g.ellipse(p[0] + Math.cos(b + q) * r * .3, p[1] + Math.sin(b + q) * r * .3 + dy, r * .34, r * .13, b + q, 0, TAU); g.fill(); } };
      tail(2.4, M('#59666b', '#a8371c')); body(3); g.fillStyle = M('#76858a', '#c9683f'); g.fill(); tail(0, M('#8b9a9f', '#ee6a3e')); body(0); g.fillStyle = M('#ccd4d2', '#ffdcc6'); g.fill(); g.save(); body(0); g.clip();
      for (let j = 0; j < 6; j++) { const t = .1 + j * .155, p = P(t, 1.1), m = P(t + .045, 0), q2 = P(t, -1.1); g.strokeStyle = M('#a3b0b3', '#fb8a58'); g.lineWidth = r * lerp(.17, .1, t); g.beginPath(); g.moveTo(p[0], p[1]); g.quadraticCurveTo(m[0], m[1], q2[0], q2[1]); g.stroke(); }
      g.strokeStyle = M('#93a2a6', '#f47a48'); g.lineWidth = r * .16; g.beginPath(); for (let j = 0; j <= 24; j++) { const p = P(j / 24, 1); g.lineTo(p[0], p[1]); } g.stroke(); g.restore();
      g.strokeStyle = 'rgba(255,255,255,.8)'; g.lineWidth = r * .1; g.beginPath(); for (let j = 3; j <= 11; j++) { const p = P(j / 24, .3); g.lineTo(p[0], p[1]); } g.stroke(); }
    else if (id === 'squid') { g.scale(1, .82); for (const k of [0, 1]) { g.strokeStyle = k ? M('#f3ecec', '#fffaf0') : M('#a89aa6', '#c4a58c'); g.lineWidth = r * .36; g.beginPath(); g.ellipse(0, k ? 0 : 3.4, r * .74, r * .68, 0, 0, TAU); g.stroke(); } g.strokeStyle = M('#cdb4c4', '#e8b9a0'); g.lineWidth = 1; g.beginPath(); g.ellipse(0, 0, r * .92, r * .86, 0, 0, TAU); g.stroke(); g.strokeStyle = 'rgba(255,255,255,.95)'; g.lineWidth = 1.5; g.beginPath(); g.ellipse(0, 0, r * .74, r * .68, 0, 3.5, 4.6); g.stroke(); }
    else if (id === 'chickpea' || id === 'redbean') { const red = id === 'redbean'; g.rotate(red ? A : 0); const f = g.createRadialGradient(-r * .3, -r * .35, 0, 0, 0, r * 1.15), a = red ? ['#c8574a', '#6e1d1c'] : ['#fff0c4', '#cf9e52']; f.addColorStop(0, a[0]); f.addColorStop(1, a[1]); g.fillStyle = f; g.beginPath(); red ? g.ellipse(0, 0, r * 1.2, r * .78, 0, 0, TAU) : g.arc(0, 0, r, 0, TAU); g.fill(); if (!red) { g.strokeStyle = 'rgba(150,95,40,.5)'; g.lineWidth = .9; g.beginPath(); g.arc(r * .2, r * .3, r * .5, 3.6, 5.6); g.stroke(); } g.fillStyle = 'rgba(255,255,255,.75)'; g.beginPath(); g.ellipse(-r * .35, -r * .35, r * .22, r * .12, -.6, 0, TAU); g.fill(); }
    else if (id === 'mushroom') { g.rotate((A - PI) * .35); for (const k of [0, 1]) { g.save(); g.translate(0, k ? 0 : 3.2); g.fillStyle = k ? M('#fbf3e4', '#e6cba0') : '#8f6a48'; g.beginPath(); g.moveTo(-r, .1 * r); g.bezierCurveTo(-r, -r * 1.05, r, -r * 1.05, r, .1 * r); g.quadraticCurveTo(r * .7, r * .3, r * .3, r * .1); g.lineTo(r * .34, r * .85); g.quadraticCurveTo(0, r * 1.02, -r * .34, r * .85); g.lineTo(-r * .3, r * .1); g.quadraticCurveTo(-r * .7, r * .3, -r, r * .1); g.fill(); g.restore(); } g.strokeStyle = M('#a98b67', '#7a4c26'); g.lineWidth = 1.6; g.beginPath(); g.moveTo(-r * .95, 0); g.bezierCurveTo(-r, -r * 1, r, -r * 1, r * .95, 0); g.stroke(); g.strokeStyle = 'rgba(120,80,45,.5)'; g.lineWidth = 1.3; g.beginPath(); g.arc(0, -r * .02, r * .5, PI * 1.1, PI * 1.9); g.stroke(); }
    else if (id === 'okra') { g.scale(1, .85); g.rotate(A); for (const k of [0, 1]) { g.fillStyle = k ? M('#7fb74a', '#8a9a3c') : '#3e6420'; g.beginPath(); for (let i = 0; i <= 20; i++) { const a = i / 20 * TAU, d = r * (.84 + .16 * Math.cos(a * 5)); g.lineTo(Math.cos(a) * d + (k ? 0 : Math.sin(A) * 2.6), Math.sin(a) * d + (k ? 0 : Math.cos(A) * 2.6)); } g.fill(); } g.fillStyle = M('#e2f0b8', '#d8d698'); g.beginPath(); for (let i = 0; i <= 20; i++) { const a = i / 20 * TAU, d = r * (.64 + .12 * Math.cos(a * 5)); g.lineTo(Math.cos(a) * d, Math.sin(a) * d); } g.fill(); for (let i = 0; i < 5; i++) { const a = i / 5 * TAU; g.fillStyle = 'rgba(110,150,60,.55)'; g.beginPath(); g.ellipse(Math.cos(a) * r * .4, Math.sin(a) * r * .4, r * .17, r * .11, a, 0, TAU); g.fill(); g.fillStyle = '#fffbe0'; g.beginPath(); g.arc(Math.cos(a) * r * .4, Math.sin(a) * r * .4, r * .08, 0, TAU); g.fill(); } }
    if (coat) { g.setTransform(D, 0, 0, D, 0, 0); g.globalCompositeOperation = 'source-atop'; g.fillStyle = css(coat.c, coat.a * .8); g.fillRect(0, 0, R * 2, R * 2); gloss(g, R - r, R - r, r * 2, r * 2, coat.g * .8); }
    return { c, ox: R, oy: R, w: R * 2, h: R * 2, rx: r, ry: r * .9, hp: 3 };
  }
  const icon = (g, s, sz) => { const k = Math.min(sz * .9 / s.w, sz * .9 / s.h, 1.6); shadow(g, sz / 2, sz / 2 + s.h * k * .34, s.w * k * .52, s.h * k * .26, .7); g.drawImage(s.c, sz / 2 - s.w * k / 2, sz / 2 - s.h * k / 2, s.w * k, s.h * k); };
  // 玉ねぎの色（いろづき b：0 白 → .2 とうめい → .5 きつね色 → .9 あめ色 → 1.3 こげ）
  const ONR = [[0, [252, 251, 236]], [.12, [240, 236, 196]], [.3, [238, 206, 128]], [.5, [216, 156, 66]], [.72, [176, 104, 36]], [.95, [124, 62, 20]], [1.2, [62, 32, 16]], [1.6, [24, 16, 12]]];
  // ================= 計算（絵とは別。テストでもそのまま使う） =================
  const RG = 8.314e-3, ST0 = ['home', 'cut', 'onion', 'fry', 'water', 'simmer', 'roux', 'plate', 'eat'];
  const PR = 10;   // なべの半径（cm・設定）
  let G = null;
  const softP = id => SRC.SOFT[id] || [100, .5, .9];
  const kSoft = (id, T) => { const s = softP(id); return s[1] * Math.exp(-s[0] / RG * (1 / (T + 273.15) - 1 / (K.BOIL + 273.15))); };
  const ktOpt = id => -Math.log(1 - softP(id)[2]);
  // 球の熱伝導（中心から外へ n 等分・外がわの温度 Te・dt 分）
  function heat(o, Te, dt) {
    const n = o.T.length - 1, dr = o.r / n, al = SRC.ALPHA, mx = dr * dr / (6.5 * al), s = Math.min(40, Math.max(1, Math.ceil(dt / mx))), h = Math.min(dt / s, mx), T = o.T, k = al * h / (dr * dr);
    for (let q = 0; q < s; q++) { T[n] = Te; let prev = T[0]; T[0] += 6 * k * (T[1] - T[0]); for (let i = 1; i < n; i++) { const c = T[i]; T[i] += k * ((T[i + 1] - 2 * c + prev) + (T[i + 1] - prev) / i); prev = c; } }
  }
  const newHeat = (r, n) => ({ r, T: new Float64Array((n || 6) + 1).fill(K.T0) });

  function newGame(sel, mode, who) {
    G = { step: 'cut', sel: sel.slice(), mode: mode || 0, who: who || 0, fire: .45, parts: [], on: [], boards: [], bi: 0, water: 0, Tw: K.T0, roux: 0, rouxIn: 0, blocks: [], lump: 0, gel: 0, scorch: 0, panT: 25, tm: 0, simT: 0, aku: [], akuMade: 0, akuTaken: 0, tomato: sel.includes('tomato') ? 1 : 0, dis: 0, stirE: 0, idle: 0, boil: 0, onB: 0, onW: 1, onX: 0, meltOn: 0 };
    ['onion'].concat(sel.filter(i => ING[i].cut)).forEach(id => { const pts = hull(SHAPE[id]()); G.boards.push({ id, ps: [{ id, pts, ed: pts.map(() => 0), x: 0, y: 0, vx: 0, vy: 0, spr: null }], cuts: 0 }); });
    return G;
  }
  // まな板：線 a→b で切る（まな板の cm）。切れた数をかえす
  function cutBoard(bd, a, b) {
    let n = 0; const out = [], dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1;
    for (const p of bd.ps) { const r = bd.ps.length + n < 44 ? split(p, [a[0] - p.x, a[1] - p.y], [b[0] - p.x, b[1] - p.y]) : null; if (!r) { out.push(p); continue; } n++; const f = 1.7; r[0].vx = dy / L * f; r[0].vy = -dx / L * f; r[1].vx = -dy / L * f; r[1].vy = dx / L * f; out.push(r[0], r[1]); }
    bd.ps = out; if (n) bd.cuts++; return n;
  }
  function boardMove(bd, dt) { const f = Math.exp(-dt * 9); for (const p of bd.ps) { p.x += p.vx * dt; p.y += p.vy * dt; p.vx *= f; p.vy *= f; } }
  function gridLines(id, s, s2) { const P = hull(SHAPE[id]()); let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; P.forEach(q => { x0 = Math.min(x0, q[0]); x1 = Math.max(x1, q[0]); y0 = Math.min(y0, q[1]); y1 = Math.max(y1, q[1]); }); const o = [], nx = Math.max(1, Math.round((x1 - x0) / s)), ny = Math.max(1, Math.round((y1 - y0) / (s2 || s))); for (let i = 1; i < nx; i++) { const x = lerp(x0, x1, i / nx); o.push([[x, y0 - 2], [x, y1 + 2]]); } for (let i = 1; i < ny; i++) { const y = lerp(y0, y1, i / ny); o.push([[x0 - 2, y], [x1 + 2, y]]); } return o; }

  function toOnion() {
    G.step = 'onion'; const bd = G.boards[0]; G.on = [];
    for (const p of bd.ps) { const A = area(p.pts), c = cen(p.pts); let D = 0; p.pts.forEach(q => { D = Math.max(D, Math.hypot(q[0] - c[0], q[1] - c[1]) * 2); }); const s = A / D, n = clamp(Math.round(A * 1.05), 1, 46);
      for (let i = 0; i < n; i++) { const a = rnd() * TAU, d = Math.sqrt(rnd()) * PR * .72; G.on.push({ x: Math.cos(a) * d, y: Math.sin(a) * d, vx: 0, vy: 0, a: rnd() * TAU, len: clamp(D * .85, 1.7, 6.5), th: clamp(.5 + s * .16, .5, 1), s: clamp(s, .4, 3.4), bend: .25 + rnd() * .35, w: 1, b: 0, h: 0, q: .82 + rnd() * .36 }); } }
    while (G.on.length > 54) G.on.splice((rnd() * G.on.length) | 0, 1);
  }
  function toFry() {
    G.step = 'fry';
    for (const bd of G.boards.slice(1)) for (const p of bd.ps) { const r = eqR(p), A = area(p.pts), a = rnd() * TAU, d = Math.sqrt(rnd()) * PR * .7; G.parts.push(Object.assign(newHeat(r), { k: 1, id: p.id, pts: p.pts, ed: p.ed, x: Math.cos(a) * d, y: Math.sin(a) * d, vx: 0, vy: 0, R: Math.sqrt(A / PI) * .95, vol: A * ING[p.id].h, rot: (rnd() - .5) * 2.4, kt: 0, ks: 0, safe: 0, sear: 0, z: 1 + rnd() * .8, ph: rnd() * TAU, sink: rnd() })); }
    for (const id of G.sel) if (!ING[id].cut) for (let i = 0; i < ING[id].num; i++) { const a = rnd() * TAU, d = Math.sqrt(rnd()) * PR * .75, r = ING[id].r; G.parts.push(Object.assign(newHeat(Math.max(.3, r * .5)), { k: 2, id, seed: (rnd() * 1e6) | 0, x: Math.cos(a) * d, y: Math.sin(a) * d, vx: 0, vy: 0, R: r * .92, vol: r * r * r * 2, rot: 0, kt: 0, ks: 0, safe: 0, sear: 0, z: 1 + rnd() * .8, ph: rnd() * TAU, sink: rnd() })); }
    G.parts.sort((a, b) => b.R - a.R);
  }
  const pMax = () => 45 + G.fire * 225;
  function panStep(dt) {   // いためる：dt 秒
    const m = dt * K.FRY_M; G.tm += m; G.panT += (pMax() - G.panT) * (1 - Math.exp(-dt * .9)); G.idle += dt; const add = G.step === 'fry';
    let sb = 0, sw = 0, sx = 0;
    for (const o of G.on) { o.h = Math.min(1, o.h + dt / 3.2); const d = Math.hypot(o.x, o.y) / PR, Te = G.panT + 34 * o.h * o.h - 14 * d - (add ? 22 : 0), f = 1 / (.62 + .3 * o.s);
      o.w = Math.max(0, o.w - m * Math.max(0, Te - 88) / 100 * .125 * f * o.q);
      if (o.w < .4) o.b += m * .066 * Math.pow(2, clamp((Te - 170) / 29, -4, 3.6)) * f * o.q * (1 - o.w * 1.6); else o.b = Math.max(o.b, (1 - o.w) * .2);
      sb += o.b; sw += o.w; sx += clamp((o.b - 1.08) / .3, 0, 1); }
    const n = G.on.length || 1; G.onB = sb / n; G.onW = sw / n; G.onX = sx / n;
    if (add) for (const p of G.parts) { p.sear = Math.min(1, p.sear + dt * clamp((G.panT - 95) / 130, 0, 1.2) * .3 * (ING[p.id].meat ? 1.3 : .35)); heat(p, 25 + Math.min(55, G.panT * .3), m); }
  }
  function pour(ml) { if (G.water >= K.WATER_MAX) return 0; ml = Math.min(ml, K.WATER_MAX - G.water); const w0 = G.water; G.water += ml; G.Tw = (G.Tw * (w0 + 120) + K.T0 * ml) / (w0 + 120 + ml); return ml; }
  function toSimmer() { G.step = 'simmer'; G.simT = 0; const has = G.sel.some(i => ING[i].meat); G.akuMax = has ? 16 : 6; }
  function solids() { let v = 0; for (const p of G.parts) v += p.vol; return Math.min(700, v); }
  const conc = () => G.roux / (G.roux + G.water + 1);
  function visc() { return clamp(Math.pow(conc() / .125, 1.7) * 50 * G.gel + G.dis * 60 * Math.min(1, G.gel + .3), 0, 100); }
  function wetStep(dt) {   // 煮る・ルウ：dt 秒
    const m = dt * K.SIM_M; G.tm += m; G.simT += m; G.idle += dt;
    const M = G.water + 220, Q = G.fire * 1.15 * 17200, loss = (G.Tw > 90 || G.fire > .05 ? .068 : .014) * (G.Tw - 25) * M;   // cal/分
    let dT = (Q - loss) / M * m; G.boil = 0;
    if (G.Tw + dT > K.BOIL) { const ex = Math.max(0, Q - loss); G.boil = clamp(ex / 14000, 0, 1); G.water = Math.max(60, G.water - ex / 540 * m); G.Tw = K.BOIL; } else G.Tw += dT;
    const Tw = G.Tw;
    for (const p of G.parts) { heat(p, Tw, m); const c = p.T[0]; p.kt += kSoft(p.id, c) * m; p.ks += kSoft(p.id, Tw) * m; if (c >= SRC.SAFE_T) p.safe += m; p.sear = Math.min(1, Math.max(p.sear, ING[p.id].meat ? clamp((p.T[4] - 48) / 25, 0, 1) : clamp(p.kt / ktOpt(p.id), 0, 1)));
      if (p.id === 'potato' && p.ks > ktOpt('potato') * 2.3) { const q = m * .012 * (p.ks / ktOpt('potato') - 2.3) * (.5 + G.boil + G.stirE * .02); p.R = Math.max(.35, p.R * (1 - q * .3)); G.dis = Math.min(.5, G.dis + q * p.vol / 900); p.sh = (p.sh || 1) * (1 - q * .3); } }
    // あく
    if (G.step === 'simmer' && Tw > 82 && G.akuMade < G.akuMax && rnd() < dt * 1.9) { G.akuMade++; const a = rnd() * TAU, d = PR * (.25 + rnd() * .55); G.aku.push({ x: Math.cos(a) * d, y: Math.sin(a) * d, r: .2, R: .8 + rnd() * .9, a: rnd() * 6 }); }
    // ルウ
    for (const b of G.blocks) { if (b.m <= 0) continue; b.age += dt; if (Tw > 45) { const q = Math.min(b.m, dt * (1.1 + Math.min(9, G.stirE) * 1.5) * (Tw > 95 ? .75 : 1)); b.m -= q; G.roux += q * (1 - b.bad); } if (b.m <= .01) { b.m = 0; G.lump += b.bad * K.BLOCK; } }
    G.blocks = G.blocks.filter(b => b.m > 0);
    if (G.lump > 0) { const q = Math.min(G.lump, dt * Math.min(6, G.stirE) * .22); G.lump -= q; G.roux += q; }
    if (G.roux > 1 && Tw > SRC.GEL_T) G.gel = 1 - (1 - G.gel) * Math.exp(-m * .27 * sm(SRC.GEL_T, 88, Tw));
    // なべ底のこげ
    const v = visc(); if (G.roux > 5 && v > 14 && G.fire > .3) G.scorch = Math.min(1.5, G.scorch + dt * (G.fire - .28) * (v / 60) * sm(1.6, 4.2, G.idle) * .3);
    G.stirE *= Math.exp(-dt * 1.7);
  }
  function addRoux(x, y) { const bad = G.Tw > 96 ? .4 : G.Tw > 93 ? .15 : 0; G.blocks.push({ x, y, vx: 0, vy: 0, m: K.BLOCK, bad, age: 0, a: rnd() * 3 }); G.rouxIn++; }
  const unsafe = () => G.parts.filter(p => ING[p.id].meat && p.safe < SRC.SAFE_MIN);
  // なべの中の動き（cm の円の中。力は指 or 煮え立ち）
  function moveParts(L, dt, wet) {
    const f = Math.exp(-dt * (wet ? 2.2 + visc() * .05 : 7)), n = L.length;
    for (const p of L) { if (wet) { const b = G.boil * 9 + (G.Tw > 90 ? .8 : 0); p.vx += (rnd() - .5) * b * dt * 6; p.vy += (rnd() - .5) * b * dt * 6; } p.x += p.vx * dt; p.y += p.vy * dt; p.vx *= f; p.vy *= f; }
    for (let i = 0; i < n; i++) { const a = L[i], ra = a.len ? a.len * .2 : a.R; for (let j = i + 1; j < n; j++) { const b = L[j], dx = b.x - a.x, dy = b.y - a.y, rb = b.len ? b.len * .2 : b.R, q = (ra + rb) * .9, d2 = dx * dx + dy * dy; if (d2 < q * q && d2 > 1e-6) { const d = Math.sqrt(d2), s = (q - d) / d * .12, wa = rb / (ra + rb); a.x -= dx * s * wa; a.y -= dy * s * wa; b.x += dx * s * (1 - wa); b.y += dy * s * (1 - wa); } } }
    for (const p of L) { const l = PR * .985 - (p.len ? Math.max(.6, p.len * .42) : (p.R || .5) * 1.22), d = Math.hypot(p.x, p.y), o = d / l - .62; if (o > 0) { const k = o * 5 * dt / d; p.x -= p.x * k; p.y -= p.y * k; } if (d > l) { const k = Math.max(.01, l) / d; p.x *= k; p.y *= k; } }
  }
  // 指でまぜる（cm・cm/秒）
  function stirAt(x, y, vx, vy, dt) {
    const sp = Math.hypot(vx, vy); G.stirE = Math.min(14, G.stirE + sp * dt * .32); if (sp > 3) G.idle = 0;
    const act = (L, R, k) => { for (const p of L) { const d = Math.hypot(p.x - x, p.y - y); if (d < R + (p.R || .4)) { const w = 1 - d / (R + (p.R || .4)); p.vx += (vx - p.vx) * w * k; p.vy += (vy - p.vy) * w * k; if (sp > 3) { const z = Math.min(sp, 40) * w * .34; p.vx += (rnd() - .5) * z - p.x * z * .035; p.vy += (rnd() - .5) * z - p.y * z * .035; p.h = Math.max(0, (p.h || 0) - w * 1.4); if (p.a !== undefined) p.a += (rnd() - .5) * w * .5; } } else if (sp > 6 && p.h) p.h = Math.max(0, p.h - dt * .5); } };
    act(G.parts, 2.6, .5); if (G.step === 'onion' || G.step === 'fry') act(G.on, 2.9, .55); act(G.aku, 2.2, .3); act(G.blocks, 2, .5);
  }
  function skim(x, y) { let n = 0; G.aku = G.aku.filter(a => { if (Math.hypot(a.x - x, a.y - y) < a.r + 1.5) { n++; return false; } return true; }); G.akuTaken += n; return n; }

  // 5つの味（0〜100）
  function taste() {
    let L = G.parts.filter(p => p.id === 'potato'), what = 'じゃがいもの固さ'; if (!L.length) { L = G.parts.filter(p => ING[p.id].soft); what = '野菜の固さ'; } if (!L.length) { L = G.parts.filter(p => p.k === 1 && !ING[p.id].meat); what = '具の固さ'; }
    const si = p => { const o = ktOpt(p.id), q = p.kt / o, x = (1 - Math.exp(-p.kt)) / softP(p.id)[2]; return clamp(q < 1 ? 50 * Math.pow(x, 1.4) : 50 + 50 * clamp((q * .6 + p.ks / o * .4 - 1.45) / 2.6, 0, 1), 0, 100); };
    let s = 0, w = 0, mn = 100, mx = 0; for (const p of L) { const v = si(p); s += v * p.vol; w += p.vol; mn = Math.min(mn, v); mx = Math.max(mx, v); }
    const soft = w ? s / w : 50; let sweet = 0; for (const o of G.on) { const pg = clamp((1 - o.w) / .6, 0, 1), cn = 1 - o.w; sweet += 8 + 22 * pg + 18 * cn + 50 * clamp(o.b / .92, 0, 1) - 60 * clamp((o.b - 1.12) / .35, 0, 1); } sweet = clamp(sweet / (G.on.length || 1) + clamp(G.simT / 12, 0, 1) * 10 * G.onW, 0, 100);
    const burn = clamp(G.onX * 85 + G.scorch * 80, 0, 100), per = (G.water + 25) / Math.max(1, (G.roux + G.lump) / K.BLOCK), wat = clamp((per - 95) / 1.7, 0, 100);
    return { soft, sweet, thick: visc(), burn, wat, mn, mx, what, hasSoft: w > 0, lump: G.lump, per, aku: G.akuMade ? G.aku.length / G.akuMade : 0 };
  }
  function judge(t, mode, who) {
    const T = WHO[who].t, tol = mode === 2 ? K.HARD_TOL : K.EASY_TOL, v = [t.hasSoft ? t.soft : T[0], t.sweet, t.thick, t.burn, t.wat], k = mode === 2 ? 1.15 : .8;
    let s = 100; const d = v.map((x, i) => { const e = Math.max(0, Math.abs(x - T[i]) - (i === 3 ? tol * .5 : tol)); s -= e * k; return Math.sign(x - T[i]) * e; }); s -= Math.min(12, t.lump * .5) + t.aku * 6; if (t.hasSoft && t.mx - t.mn > 45) s -= 5;
    s = Math.round(clamp(s, 5, 100)); return { score: s, star: s >= K.S3 ? 3 : s >= K.S2 ? 2 : s >= K.PASS ? 1 : 0, d };
  }

  // ---------- 液の面（なべ）：波の式＋光 ----------
  const N = 150;
  const Liq = { h: new Float32Array(N * N), v: new Float32Array(N * N), c: mk(N, N), sw: 0, swv: 0, t: 0, M: 40, q: new Float32Array(1600), q2: new Float32Array(1600), vx: new Float32Array(1600), vy: new Float32Array(1600), mask: new Float32Array(N * N) };
  Liq.g = Liq.c.getContext('2d'); Liq.im = Liq.g.createImageData(N, N);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const d = Math.hypot((x + .5) / N * 2 - 1, (y + .5) / N * 2 - 1); Liq.mask[y * N + x] = clamp((1 - d) * N / 2 / 1.4, 0, 1); }
  Liq.clear = () => { Liq.h.fill(0); Liq.v.fill(0); Liq.q.fill(0); Liq.vx.fill(0); Liq.vy.fill(0); Liq.sw = Liq.swv = 0; };
  Liq.push = (u, v, r, a) => { const cx = (u + 1) / 2 * N, cy = (v + 1) / 2 * N, R = r * N / 2, x0 = Math.max(1, cx - R | 0), x1 = Math.min(N - 2, cx + R + 1 | 0), y0 = Math.max(1, cy - R | 0), y1 = Math.min(N - 2, cy + R + 1 | 0); for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) { const d = ((x - cx) * (x - cx) + (y - cy) * (y - cy)) / (R * R); if (d < 1) Liq.h[y * N + x] += a * (1 - d) * (1 - d); } };
  Liq.step = (th) => {   // th 0＝水 … 1＝とろとろ
    const h = Liq.h, v = Liq.v, c2 = lerp(.24, .06, th), dm = lerp(.982, .72, th), rl = lerp(0, .05, th);
    for (let y = 1; y < N - 1; y++) { let i = y * N + 1; for (let x = 1; x < N - 1; x++, i++) v[i] = (v[i] + (h[i - 1] + h[i + 1] + h[i - N] + h[i + N] - 4 * h[i]) * c2) * dm; }
    for (let i = N; i < N * N - N; i++) { h[i] = (h[i] + v[i]) * (Liq.mask[i] > 0 ? .9985 - rl * .25 : 0); }
    Liq.sw += Liq.swv; Liq.swv *= lerp(.985, .95, th);
  };
  // ルウの色の広がり
  Liq.dye = (u, v, r, a) => { const M = Liq.M, cx = (u + 1) / 2 * M, cy = (v + 1) / 2 * M, R = r * M / 2; for (let y = Math.max(0, cy - R | 0); y <= Math.min(M - 1, cy + R); y++) for (let x = Math.max(0, cx - R | 0); x <= Math.min(M - 1, cx + R); x++) { const d = Math.hypot(x - cx, y - cy) / R; if (d < 1) Liq.q[y * M + x] += a * (1 - d); } };
  Liq.wind = (u, v, du, dv) => { const M = Liq.M, cx = (u + 1) / 2 * M, cy = (v + 1) / 2 * M, R = 7; for (let y = Math.max(1, cy - R | 0); y <= Math.min(M - 2, cy + R); y++) for (let x = Math.max(1, cx - R | 0); x <= Math.min(M - 2, cx + R); x++) { const d = Math.hypot(x - cx, y - cy) / R; if (d < 1) { const i = y * M + x; Liq.vx[i] = lerp(Liq.vx[i], du, (1 - d) * .6); Liq.vy[i] = lerp(Liq.vy[i], dv, (1 - d) * .6); } } };
  Liq.flow = (dt, avg) => { const M = Liq.M, q = Liq.q, o = Liq.q2, vx = Liq.vx, vy = Liq.vy; let s = 0, n = 0; const bo = G.boil * 2;
    for (let y = 0; y < M; y++) for (let x = 0; x < M; x++) { const i = y * M + x, a = (x + .5) / M * 2 - 1, b = (y + .5) / M * 2 - 1; if (a * a + b * b > 1.04) { o[i] = q[i]; continue; } const fx = clamp(x - (vx[i] - b * Liq.swv * 18) * dt * M / 2 + (rnd() - .5) * bo, 0, M - 1.01), fy = clamp(y - (vy[i] + a * Liq.swv * 18) * dt * M / 2 + (rnd() - .5) * bo, 0, M - 1.01), X = fx | 0, Y = fy | 0, p = fx - X, r = fy - Y, j = Y * M + X; const A = q[j] * (1 - p) + q[j + 1] * p, B = q[j + M] * (1 - p) + q[j + M + 1] * p; let c = A * (1 - r) + B * r; const l = x ? q[i - 1] : c, R = x < M - 1 ? q[i + 1] : c, U = y ? q[i - M] : c, D = y < M - 1 ? q[i + M] : c; c += (l + R + U + D - 4 * q[i]) * .07; o[i] = c; s += c; n++; vx[i] *= .96; vy[i] *= .96; }
    Liq.q = o; Liq.q2 = q; const m = s / n; if (m > 1e-6) { const k = avg / m, z = clamp(dt * (.12 + G.boil * .5 + G.stirE * .08), 0, .5); for (let i = 0; i < o.length; i++) o[i] = lerp(o[i] * k, avg, z); } };
  // 色と光。o={ob 玉ねぎの色, tom, th, clear 透明さ}
  const BR0 = [226, 190, 112], BR1 = [186, 116, 48], CU0 = [196, 116, 38], CU1 = [136, 68, 20], CU2 = [92, 42, 14];
  // 画素ごとに毎コマ同じになる数は、先に表にしておく
  // ---------- お皿の上のカレー：ねばりのある流れ ----------
  const PW = 168, PH = 124;
  const Pl = { rice: new Float32Array(PW * PH), c: new Float32Array(PW * PH), d: new Float32Array(PW * PH), im: null, cv: mk(PW, PH), act: 0, amt: 0, parts: [], tops: [], shape: 0 };
  Pl.g = Pl.cv.getContext('2d'); Pl.im = Pl.g.createImageData(PW, PH);
  const RICE = ['まんまる', '半月', 'ほし', 'ねこ'];
  function riceH(s, u, v) {   // u,v は -1〜1（お皿）
    const cap = (d) => d <= 0 ? 0 : Math.min(1, Math.sqrt(Math.min(1, d * 3.4)));
    if (s === 0) return cap(.52 - Math.hypot(u + .2, (v + .02) * .82)); if (s === 1) return u > -.02 ? 0 : cap(Math.min(.8 - Math.hypot(u, v * .92), (-.02 - u) * 1.2));
    if (s === 2) { const x = u + .14, y = v + .02, a = Math.atan2(x, -y), m = TAU / 5, b = Math.abs(((a % m) + m) % m - m / 2), d = Math.hypot(x, y * .84), R = .62 * Math.cos(PI * .3) / Math.cos(b - PI * .3 + .628) * .92; return cap(lerp(.36, .66, Math.pow(b / (m / 2), 1.6)) - d); }
    const x = u + .16, y = v - .06, d = .46 - Math.hypot(x, y * .86), ear = (q) => { const X = Math.abs(x - q), Y = y + .55; return Y < -.14 || Y > .36 ? -1 : (Y + .14) * .52 - X; }; return cap(Math.max(d, ear(-.3), ear(.3)));
  }
  const inPl = (x, y) => { const u = (x + .5) / PW * 2 - 1, v = (y + .5) / PH * 2 - 1; return u * u + v * v; };
  const pMask = new Float32Array(PW * PH); for (let y = 0; y < PH; y++) for (let x = 0; x < PW; x++) pMask[y * PW + x] = inPl(x, y) < .74 ? 1 : 0;
  Pl.setRice = s => { Pl.shape = s; for (let y = 0; y < PH; y++) for (let x = 0; x < PW; x++) Pl.rice[y * PW + x] = riceH(s, (x + .5) / PW * 2 - 1, (y + .5) / PH * 2 - 1) * 2.7; Pl.rc = null; };
  Pl.clear = () => { Pl.c.fill(0); Pl.amt = 0; Pl.parts = []; Pl.tops = []; Pl.act = 0; };
  Pl.add = (u, v, a) => { const cx = (u + 1) / 2 * PW, cy = (v + 1) / 2 * PH, R = 13; for (let y = Math.max(1, cy - R | 0); y <= Math.min(PH - 2, cy + R); y++) for (let x = Math.max(1, cx - R | 0); x <= Math.min(PW - 2, cx + R); x++) { const d = ((x - cx) ** 2 + (y - cy) ** 2) / R / R; if (d < 1) Pl.c[y * PW + x] += a * (1 - d); } Pl.amt += a; Pl.act = 2.6; };
  Pl.step = th => { const c = Pl.c, r = Pl.rice, d = Pl.d, mob = lerp(.24, .17, th), yl = lerp(.004, .02, th); d.fill(0);
    for (let y = 1; y < PH - 1; y++) for (let x = 1; x < PW - 1; x++) { const i = y * PW + x; for (const j of [i + 1, i + PW]) { if (!pMask[i] || !pMask[j]) continue; const s = c[i] + r[i] * .5 - c[j] - r[j] * .5, w = s > 0 ? c[i] : c[j]; if (w < .015) continue; const a = Math.abs(s) - yl; if (a <= 0) continue; const f = Math.sign(s) * Math.min(a * mob * Math.min(1, w * 1.4), w * .2); d[i] -= f; d[j] += f; } }
    for (let i = 0; i < c.length; i++) c[i] += d[i]; };
  Pl.paint = () => { };
  // ================= 絵 =================
  const cv = { style: {} }; let W = 345, Hh = 460, T = 0, bg = {};
  const ptr = { x: 0, y: 0, sx: 0, sy: 0, down: false, vx: 0, vy: 0, t: 0, mv: 0 };
  let bubs = [], steam = [], pops = [], fx = [], poke = null, chop = null, tray = null, pourA = 0, shake = 0, demo = 0, fallT = 0, ladle = { x: 0, y: 0, a: 0 }, eatT = 0, last = null;
  const rr = (g, x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
  const lg = (g, x0, y0, x1, y1, ...st) => { const q = g.createLinearGradient(x0, y0, x1, y1); st.forEach((s, i) => Array.isArray(s) ? q.addColorStop(s[0], s[1]) : q.addColorStop(i / (st.length - 1), s)); return q; };
  const el = (g, x, y, a, b, r) => { g.beginPath(); g.ellipse(x, y, Math.max(0, a), Math.max(0, b), r || 0, 0, TAU); };
  const F = '"Hiragino Maru Gothic ProN","Yu Gothic UI","Noto Sans JP",sans-serif';
  function txt(g, s, x, y, sz, col, al, st) { g.font = `800 ${sz}px ${F}`; g.textAlign = al || 'center'; g.textBaseline = 'middle'; if (st) { g.strokeStyle = st; g.lineWidth = sz * .26; g.lineJoin = 'round'; g.strokeText(s, x, y); } g.fillStyle = col; g.fillText(s, x, y); }
  function size() { const w = cv.clientWidth || 345, h = cv.clientHeight || 460; dpr = Math.min(2, window.devicePixelRatio || 1); Hh = 460; S = h / Hh; W = w / S; cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); bg = {}; flm = {}; flmN = 0; bbK = ''; G && G.on && G.on.forEach(o => { o.c0 = o.c1 = null; }); G && G.parts && G.parts.forEach(o => { o.fs = null; }); }
  const pre = (key, f) => { if (!bg[key]) { const c = mk(cv.width, cv.height), g = c.getContext('2d', { alpha: false }); g.scale(S * dpr, S * dpr); f(g); g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(c, 0, 0, c.width - 1, c.height - 1, 0, 0, c.width, c.height); bg[key] = c; } const t = cx2.getTransform(); cx2.setTransform(1, 0, 0, 1, 0, 0); cx2.drawImage(bg[key], 0, 0); cx2.setTransform(t); };
  function wood(g, x, y, w, h, a, b, seed, vert) { g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); g.fillStyle = a; g.fillRect(x, y, w, h); const r = mulb(seed); g.strokeStyle = b; for (let i = 0; i < 70; i++) { const p = r(), q = r(); g.globalAlpha = .08 + r() * .22; g.lineWidth = .5 + r() * 2; g.beginPath(); if (vert) { const X = x + p * w; g.moveTo(X, y); g.bezierCurveTo(X + q * 9, y + h * .3, X - q * 9, y + h * .7, X + 3, y + h); } else { const Y = y + p * h; g.moveTo(x, Y); g.bezierCurveTo(x + w * .3, Y + q * 9, x + w * .7, Y - q * 9, x + w, Y + 3); } g.stroke(); } g.restore(); g.globalAlpha = 1; }

  const PX = () => W / 2, PY = 178;
  function floorE() { return { x: PX(), y: PY + 26, rx: 133, ry: 90 }; }
  function surfE() { const l = clamp((G.water + G.rouxIn * 14) / 1000, 0, 1), k = Math.pow(l, .6); return { x: PX(), y: PY + lerp(26, 5, k), rx: lerp(133, 149, k), ry: lerp(90, 107, k) }; }
  const curryC = () => { const k = clamp(conc() * 5.2 + clamp(G.onB * .5 + G.scorch * .5, 0, .6), 0, 1); return mixc(G.tomato ? mixc(CU0, [206, 84, 30], .5) : CU0, CU1, k); };
  function coatOf() { const c = conc(); if (c < .008) return null; const q = Math.min(6, Math.round(c * 60)); return { q, c: curryC().map((v, i) => v * [.98, .92, .85][i]), a: .2 + q * .075, g: .34 + q * .045 }; }
  function stepBubs(dt) {
    const th = visc() / 100, b = G.boil, w = G.water > 0; if (w && (b > .01 || G.Tw > 93)) { const rate = b > .01 ? lerp(70, 11, Math.min(1, th * 2.2)) * (.2 + b) : 3; let n = rate * dt; while (n > 0) { if (rnd() < n) { const a = rnd() * TAU, d = Math.sqrt(rnd()) * (.35 + b * .55), r = lerp(2 + rnd() * 5.5, 6 + rnd() * 11, Math.min(1, th * 1.9)); if (bubs.length < 80) bubs.push({ x: Math.cos(a) * d, y: Math.sin(a) * d, r, t: 0, l: lerp(.28 + rnd() * .5, .6 + rnd() * .7, th * 1.5), pop: 0 }); } n--; } }
    for (const q of bubs) { if (q.pop) q.pop += dt * 5; else { q.t += dt; if (q.t > q.l) { q.pop = .01; Liq.push(q.x, q.y, .05 + q.r * .008, -.3 - th * .35); if (q.r > 9) { snd('blop', q.r); if (!RM && rnd() < .5) { const e = surfE(); for (let i = 0; i < 3; i++) fx.push({ x: e.x + q.x * e.rx, y: e.y + q.y * e.ry, vx: (rnd() - .5) * 70, vy: -50 - rnd() * 60, t: 0, l: .42, c: css(curryC()), r: 1.8 }); } } } else if (q.t < .1) Liq.push(q.x, q.y, .06 + q.r * .006, .05); } } bubs = bubs.filter(q => q.pop < 1);
  }
  const PLATE = () => ({ x: W / 2, y: 226, rx: Math.min(166, W / 2 - 6), ry: 123 });
  const TOPS = { parsley: 'パセリ', egg: '目玉やき', pickle: '赤いつけもの', cheese: 'チーズ' };
  // ---------- まな板 ----------
  const BD = () => ({ x: W / 2, y: 206, s: Math.min(W * .93, 500) / 17.2, w: Math.min(W * .95, 560), h: 258 });
  let scars = [];
  const say = (s, x, y, z, c, l) => g.pop?.(s, c, l);
  // 竹ぐし：断面と温度
  const TCOL = [[20, [70, 120, 200]], [45, [90, 190, 205]], [60, [235, 220, 120]], [75, [246, 160, 50]], [90, [226, 78, 34]], [100, [176, 28, 24]]];
  const snd = (k, a) => g.snd?.(k, a);
  // ================= 進行・操作 =================
  const KEY = 'simulab:curry:v1'; let book = [], bestS = {}, mode = 0, who = 0, sel = ['beef', 'potato', 'carrot'];
  try { const o = JSON.parse(localStorage.getItem(KEY) || 'null'); if (o && Array.isArray(o.b)) { book = o.b.slice(0, 24); bestS = o.s || {}; } } catch (e) { }
  const store = () => { try { localStorage.setItem(KEY, JSON.stringify({ b: book, s: bestS })); return true; } catch (e) { return false; } };
  const names = l => l.map(i => ING[i].n).join('・');
  let hintK = '', btnK = '', gK = '', plQ = [], pourTot = 0, topSel = '', ready = false, accL = 0;
  const steps = [...$('ctSteps').children], SI = { home: -1, cut: 0, onion: 1, fry: 1, water: 2, simmer: 3, roux: 4, plate: 5, eat: 6 };
  function hint(s) { if (s !== hintK) { hintK = s; $('ctHint').innerHTML = s; } }
  function btns(l) { const k = JSON.stringify(l.map(b => [b.t, b.d, b.m, b.s])); if (k === btnK) return; btnK = k; const box = $('ctBtns'); box.innerHTML = ''; l.forEach(b => { const e = document.createElement('button'); e.type = 'button'; e.id = b.id; e.innerHTML = b.t + (b.s ? `<small>${b.s}</small>` : ''); if (b.m) e.className = 'main'; if (b.w || l.length === 1) e.classList.add('wide'); e.disabled = !!b.d; e.addEventListener('click', b.f); box.appendChild(e); }); }
  function gauges(l) { const k = JSON.stringify(l); if (k === gK) return; gK = k; $('ctGauge').innerHTML = l.map(q => `<div class="ct-g"><div>${q[0]}</div><i>${q[3] ? `<s style="left:${q[3][0]}%;width:${q[3][1] - q[3][0]}%"></s>` : ''}<u style="width:${clamp(q[1], 0, 100).toFixed(0)}%${q[4] ? ';background:' + q[4] : ''}"></u></i><span>${q[2]}</span></div>`).join(''); }
  const hz = () => { const z = zone(0) || [42, 66]; return [100 - z[1], 100 - z[0]]; };
  const zone = i => { if (G.mode !== 1) return null; const t = WHO[G.who].t[i]; return [clamp(t - K.EASY_TOL, 0, 100), clamp(t + K.EASY_TOL, 0, 100)]; };
  function setStep(s) { G.step = s; hintK = btnK = gK = ''; cv.style.touchAction = s === 'home' || s === 'eat' ? 'pan-y' : 'none'; $('ctSteps').hidden = s === 'home'; $('ctGo2').hidden = s !== 'home'; steps.forEach((e, i) => { e.className = i === SI[s] ? 'on' : i < SI[s] ? 'done' : ''; }); $('ctFire').hidden = !['onion', 'fry', 'simmer', 'roux'].includes(s); $('ctPick').hidden = s !== 'home'; $('ctPlate').hidden = s !== 'plate'; $('ctRes').hidden = s !== 'eat'; ui(); }
  function setFire(f) { G.fire = clamp(f, 0, 1); $('ctF').value = Math.round(G.fire * 100); fireT(); }
  function fireT() { const f = G.fire; $('ctFv').textContent = f < .02 ? '止' : f < .34 ? '弱火' : f < .68 ? '中火' : '強火'; }

  const DEMO = () => { const r = rnd; rnd = mulb(2026); newGame(['beef', 'potato', 'carrot'], 0, 0); G.boards.forEach((b, i) => { gridLines(b.id, [1, 2.9, 2.4, 2.4][i], i ? 0 : 3.5).forEach(l => cutBoard(b, l[0], l[1])); }); toOnion(); for (let i = 0; i < 1500 && G.onB < .72; i++) { panStep(1 / 30); G.on.forEach(o => o.h = 0); } toFry(); for (let i = 0; i < 60; i++) { panStep(1 / 30); moveParts(G.parts, 1 / 30, 0); } pour(720); toSimmer(); G.fire = .5; for (let i = 0; i < 700; i++) { wetStep(1 / 25); if (i % 4 === 0) moveParts(G.parts, 1 / 25, 1); } G.aku = []; for (let i = 0; i < 5; i++) { addRoux(0, 0); } G.blocks.forEach(b => b.bad = 0); for (let i = 0; i < 400; i++) { G.stirE = 5; G.idle = 0; wetStep(1 / 25); } G.fire = .4; Liq.clear(); Liq.q.fill(conc()); G.parts.forEach(p => { p.sink *= .72; }); rnd = r; };
  function goHome() { DEMO(); pops = []; fx = []; steam = []; bubs = []; poke = null; tray = null; setStep('home'); trayUi(); }
  function start() { newGame(sel, mode, mode ? who : (rnd() * 3) | 0); scars = []; demo = 0; pops = []; fx = []; steam = []; bubs = []; Liq.clear(); last = null; setFire(.45); setStep('cut'); say('トントン 切ろう！', W / 2, 96, 22); snd('ok'); g.step3?.('start'); }
  function nextBoard() { G.auto = 0; if (G.bi < G.boards.length - 1) { G.bi++; scars = []; snd('tick'); btnK = ''; ui(); } else { G.bi = G.boards.length; toOnion(); setStep('onion'); say('じゅわ〜', W / 2, 110, 24); snd('plop'); } }
  function autoCut() { if (G.auto) return; const bd = G.boards[G.bi]; G.auto = { l: gridLines(bd.id, bd.id === 'onion' ? 1 : 2.8, bd.id === 'onion' ? 3.5 : 0), t: 0 }; }
  function doCut(x0, y0, x1, y1) { const b = BD(), bd = G.boards[G.bi], q = (x, y) => [(x - b.x) / b.s, (y - b.y) / b.s], n = cutBoard(bd, q(x0, y0), q(x1, y1)); chop = { l: [x0, y0, x1, y1], t: 0 }; if (n) { scars.push([x0, y0, x1, y1]); if (scars.length > 30) scars.shift(); snd('cut'); for (let i = 0; i < 9; i++) { const k = rnd(); fx.push({ x: lerp(x0, x1, k), y: lerp(y0, y1, k), vx: (rnd() - .5) * 130, vy: -50 - rnd() * 80, t: 0, l: .4, c: ING[bd.id].wall, r: 1 + rnd() * 1.6 }); } if (n > 2) say(['サクッ', 'トンッ', 'ザクッ'][(rnd() * 3) | 0], (x0 + x1) / 2, 88, 20); } else say('具に かすらなかった', W / 2, 92, 15, '#ffe9c0', .8); ui(); return n; }

  const dst = (p) => { const e = G.water > 0 ? surfE() : floorE(); return [(p.x - e.x) / e.rx, (p.y - e.y) / e.ry]; };
  const pos = e => g.pos(e); g.L = [];
  g.L.push(['pointerdown', e => { const [x, y] = pos(e); Object.assign(ptr, { x, y, sx: x, sy: y, vx: 0, vy: 0, down: true, t: performance.now(), mv: 0, lt: performance.now() }); try { cv.setPointerCapture(e.pointerId); } catch (_) { }
    if (G.step === 'home') { const [u, v] = dst(ptr); if (u * u + v * v < 1) { Liq.push(u, v, .2, -1.4); bubs.push({ x: u, y: v, r: 15, t: 0, l: .7, pop: 0 }); snd('plop'); } } if (G.step === 'roux' && y > 392) tray = { x, y }; if (G.step === 'plate' && topSel) placeTop(x, y); }]);
  g.L.push(['pointermove', e => { if (!ptr.down) return; const [x, y] = pos(e), t = performance.now(), d = Math.max(.008, (t - ptr.lt) / 1000); ptr.vx = lerp(ptr.vx, (x - ptr.x) / d, .6); ptr.vy = lerp(ptr.vy, (y - ptr.y) / d, .6); ptr.mv += Math.hypot(x - ptr.x, y - ptr.y); ptr.lt = t; ptr.x = x; ptr.y = y; }]);
  function up() { if (!ptr.down) return; ptr.down = false; const q = performance.now() - ptr.t;
    if (G.step === 'cut' && !G.auto) { if (Math.hypot(ptr.x - ptr.sx, ptr.y - ptr.sy) > 22) doCut(ptr.sx, ptr.sy, ptr.x, ptr.y); else say('指で なぞってみて', W / 2, 92, 16, '#fff'); }
    if (tray) { const [u, v] = dst(ptr); if (u * u + v * v < 1.05) dropRoux(clamp(u, -.75, .75), clamp(v, -.75, .75)); else if (ptr.mv < 14) dropRoux((rnd() - .5) * .9, (rnd() - .5) * .8); tray = null; }
    else if ((G.step === 'simmer' || G.step === 'roux') && ptr.mv < 9 && q < 450) doPoke(ptr.x, ptr.y); }
  g.L.push(['pointerup', up], ['pointercancel', () => { ptr.down = false; tray = null; }]);
  function dropRoux(u, v) { if (G.rouxIn >= 12) return say('ルウは ここまで！'); const bad = G.Tw > 93; addRoux(u * PR, v * PR); setTimeout(() => { Liq.push(u, v, .2, -1.2); snd('plop'); }, 230); if (bad) { say('あつすぎる！ だまに なりそう', W / 2, 110, 17, '#ffd0a0', 1.7); snd('ng'); } btnK = ''; ui(); }
  function doPoke(x, y) { const e = surfE(); let b = null, bd = 1e9; for (const p of G.parts) { const d = Math.hypot(e.x + p.x / PR * e.rx - x, e.y + p.y / PR * e.ry - y) / (p.R + 1); if (d < bd) { bd = d; b = p; } } if (!b || bd > 26) return; const q = b.kt / ktOpt(b.id), m = ING[b.id].meat; poke = { p: b, t: 0, s: m ? (b.safe >= SRC.SAFE_MIN ? '中まで OK' : 'まだ 生かも') : q < .25 ? 'カチカチ' : q < .75 ? 'まだ かたい' : q < 1.5 ? 'すっと 入った' : q < 3.2 ? 'やわらかい' : 'ほろっ…' }; snd('tick'); }
  function placeTop(x, y) { const p = PLATE(), u = (x - p.x) / p.rx, v = (y - p.y) / p.ry; if (u * u + v * v > .66) return; if (Pl.tops.length > 7) Pl.tops.shift(); Pl.tops.push({ id: topSel, u, v, s: (rnd() * 1e6) | 0 }); snd('plop'); }
  function toPlate() { const u = unsafe(); if (u.length) { say('お肉や えびの 中が まだ！', W / 2, 120, 18, '#ffd0a0', 2); snd('ng'); return false; } G.auto = 0; Pl.clear(); Pl.setRice(Pl.shape); topSel = ''; G.fire = 0;
    const by = {}; G.parts.slice().sort((a, b) => b.R - a.R).forEach(p => (by[p.id] = by[p.id] || []).push(p)); plQ = []; for (let i = 0; plQ.length < 15 && i < 20; i++) for (const k in by) if (by[k][i] && plQ.length < 15) plQ.push(by[k][i]); if (plQ.length > 6) plQ.sort(() => rnd() - .5); pourTot = 0; setStep('plate'); plateUi(); say('もりつけ！', W / 2, 60, 24); snd('ok'); return true; }
  const PMAX = 34;
  function platePour(dt, x, y) { const p = PLATE(), u = clamp((x - p.x) / p.rx, -.82, .82), v = clamp((y - p.y) / p.ry, -.82, .82); if (pourTot >= PMAX || u * u + v * v > .7) return; const a = dt * 8.5; Pl.add(u, v, a); pourTot += a; const want = Math.floor(pourTot / PMAX * plQ.length); while (Pl.parts.length < want) { const q = plQ[Pl.parts.length], an = rnd() * TAU, d = .1 + rnd() * .3; let U = u + Math.cos(an) * d, V = v + Math.sin(an) * d; for (let k = 0; k < 9; k++) for (const o of Pl.parts) { const X = U - o.u, Y = V - o.v, D = Math.hypot(X, Y) || .01, m = (q.R + o.p.R) * .068; if (D < m) { U += X / D * (m - D) * .7; V += Y / D * (m - D) * .7; } } const D = Math.hypot(U, V); if (D > .74) { U *= .74 / D; V *= .74 / D; } Pl.parts.push({ p: q, u: U, v: V, t: 0 }); snd('blop', 8); } }
  const plO = () => ({ cc: conc(), dk: clamp(G.onB * .5 + G.scorch * .5, 0, .6), tom: G.tomato });
  function finish() { const t = taste(), j = judge(t, G.mode, G.who); let mood = 1; const free = G.mode === 0; const f = Math.round(clamp(100 - Math.abs(t.soft - 56) * .5 - t.burn * .7 - Math.max(0, 55 - t.sweet) * .4 - Math.abs(t.thick - 50) * .4 - Math.abs(t.wat - 30) * .35 - t.lump * .4 - t.aku * 5, 10, 100)); const sc = free ? f : j.score; mood = sc >= 72 ? 2 : sc >= 45 ? 1 : 0;
    last = { t, j, sc, mood, free }; eatT = 0; if (!free) { const k = G.mode + ':' + WHO[G.who].id; last.nb = j.score > (bestS[k] || 0); bestS[k] = Math.max(bestS[k] || 0, j.score); store(); } Pl.paint(plO(), 2); setStep('eat'); result(); snd(mood === 2 ? 'fin' : 'ok'); }
  const W5 = [['かたい', 'すこし かため', 'ほくほく', 'やわらかい', 'くずれた'], ['からい・あっさり', 'ほんのり', 'やさしい甘み', 'しっかり', 'とても甘い'], ['さらさら', 'かるい', 'ほどよい', 'とろとろ', 'もったり'], ['なし', 'すこし', '気になる', 'にがい', 'まっくろ'], ['こい味', 'ほどよい', 'うすめ', '水っぽい', 'とても水っぽい']];
  const wd = (i, v) => W5[i][i === 0 ? (v < 28 ? 0 : v < 43 ? 1 : v < 62 ? 2 : v < 80 ? 3 : 4) : i === 3 ? (v < 6 ? 0 : v < 20 ? 1 : v < 42 ? 2 : v < 72 ? 3 : 4) : i === 4 ? (v < 12 ? 0 : v < 45 ? 1 : v < 64 ? 2 : v < 84 ? 3 : 4) : (v < 20 ? 0 : v < 40 ? 1 : v < 62 ? 2 : v < 82 ? 3 : 4)];
  function comment() {
    const { t, j, free } = last, w = WHO[G.who], s = t.what.replace('の固さ', ''), P = [], N = [];
    if (t.hasSoft) { if (t.soft < 35) N.push([70 - t.soft, `${s}が、まだ ガリッと かたい…`]); else if (t.soft > 78) (free || j.d[0] > 0 ? N : P).push([t.soft - 50, `${s}が くずれて、ルウに とけちゃった。`]); else P.push([40, `${s}が ${t.soft > 60 ? 'ふんわり やわらかい' : 'ほくほく'}！`]); if (t.mx - t.mn > 45) N.push([44, '大きいのは かたくて、小さいのは くずれてる。大きさが ばらばらだったかな。']); }
    if (t.burn > 18) N.push([t.burn + 25, 'ちょっと にがいかも。どこかで こげたね。']); if (t.sweet > 66) P.push([t.sweet, '玉ねぎの あまみが すごい！']); else if (t.sweet < 32) N.push([50 - t.sweet, '玉ねぎが まだ さっぱり。もっと いためたら あまくなりそう。']);
    if (t.lump > 6) N.push([45, 'ルウの かたまり（だま）を かじっちゃった。']); if (t.wat > 66) (free || j.d[4] > 0 ? N : P).push([t.wat - 20, 'スープみたいに さらさらだね。']); else if (t.wat < 9) N.push([42, 'こくて しょっぱい！ ごはんが すすみすぎる。']);
    if (t.thick > 40 && t.thick < 82) P.push([45, 'とろみが ごはんに よくからむ。']); else if (t.thick >= 82) (free || j.d[2] > 0 ? N : P).push([30, 'もったり。スプーンが 立ちそう。']); if (t.aku < .25 && G.akuMade > 5) P.push([20, 'あくを 取ったから、すっきりした味。']);
    P.sort((a, b) => b[0] - a[0]); N.sort((a, b) => b[0] - a[0]); const q = []; if (last.mood === 2) { if (P[0]) q.push(P[0][1]); if (P[1]) q.push(P[1][1]); if (N[0] && !free && j.star < 3) q.push(N[0][1]); q.push(['おかわり！', 'また 作ってね。', 'ぺろりと 食べちゃった。'][Math.floor(t.sweet) % 3]); } else { if (N[0]) q.push(N[0][1]); if (N[1]) q.push(N[1][1]); if (P[0]) q.push('でも、' + P[0][1]); }
    if (!q.length) q.push('うん、カレーの あじ。ほっとするね。'); return q.join(' ');
  }
  function tipT() { const { t, j, free } = last, o = []; const D = j.d; const tg = free ? [0, 0, 0, 0, 0] : D; if (t.burn > 18) o.push('こげは「火が強い・まぜない」で出ます。色がつきはじめたら、弱めの火に。'); if ((free ? t.soft < 40 : tg[0] < 0) && t.hasSoft) o.push('固いときは、小さめに切るか、もう少し長く煮ます。大きさが2倍だと、熱が中までとどくのに、およそ4倍かかります。'); if (!free && tg[0] > 0) o.push('くずれすぎたら、大きめに切るか、煮る時間を短くします。'); if (!free && tg[1] < 0) o.push('甘みを出すには、弱めの中火で、あめ色まで。'); if (!free && tg[1] > 0) o.push('今回は、玉ねぎを早めに切り上げたほうが、このみに近づきます。'); if (t.lump > 6) o.push('だまは、火を止めてからルウを入れると、できにくくなります。'); if (!free && tg[2] < 0) o.push('とろみは、ルウをとかしたあと、弱火でまぜながら煮るとつきます。'); if (!free && tg[2] > 0) o.push('とろみが強すぎました。ルウをへらすか、水を多めに。'); if (!free && tg[4] > 0) o.push('水っぽいときは、ルウを1かけふやします。'); if (!free && tg[4] < 0) o.push('こすぎました。水を多めにしてみましょう。'); return o.slice(0, 2).join('<br>') || '切る大きさや火かげんを変えると、ちがう味になります。'; }
  function result() { const { t, j, sc, free } = last, w = WHO[G.who]; $('ctStar').innerHTML = free ? `できあがり！<small>おいしさ ${sc}点</small>` : `${'★'.repeat(j.star)}${'☆'.repeat(3 - j.star)}<small>${w.n}の まんぞく ${sc}点${last.nb ? '（自己ベスト！）' : '（ベスト ' + bestS[G.mode + ':' + w.id] + '点）'}</small>`;
    $('ctSay').innerHTML = `<b>${w.k}${w.n}</b>「${comment()}」`; const v = [t.soft, t.sweet, t.thick, t.burn, t.wat], L = [t.what, '玉ねぎの甘み', 'とろみ', 'こげ', '水っぽさ'], C = ['#d29a22', '#c9641a', '#8a4516', '#33241c', '#4c8ea8'], tol = G.mode === 2 ? K.HARD_TOL : K.EASY_TOL;
    $('ctBars').innerHTML = L.map((n, i) => { if (i === 0 && !t.hasSoft) return ''; const TI = i ? w.t[i] : 100 - w.t[0], z = free ? null : [clamp(TI - (i === 3 ? tol * .5 : tol), 0, 100), clamp(TI + (i === 3 ? tol * .5 : tol), 0, 100)]; return `<div class="ct-g"><div>${n}</div><i>${z ? `<s style="left:${z[0]}%;width:${z[1] - z[0]}%"></s>` : ''}<u style="width:${Math.max(2, i ? v[i] : 100 - v[0])}%;background:${C[i]}"></u></i><span>${wd(i, v[i])}</span></div>`; }).join('') + (free ? '' : `<p class="ct-tip">緑の帯が、${w.n}の「ちょうどいい」です。</p>`);
    $('ctTip').innerHTML = '💡 ' + tipT(); $('ctName').value = autoName(); $('ctSave').disabled = false; $('ctSave').textContent = 'レシピ帳に入れる'; }
  function autoName() { const { t } = last, a = t.burn > 40 ? 'ほろにが' : t.sweet > 70 ? 'あめ色' : t.thick > 65 ? 'とろとろ' : t.wat > 60 ? 'さらさら' : t.soft > 70 ? 'とけるおいもの' : 'ほくほく', m = G.sel[0]; return a + (m ? ING[m].n : '玉ねぎ') + 'カレー'; }
  function advice() {   // 説明の1行
    const s = G.step, ez = G.mode < 2;
    if (s === 'home') return hint('🍛 急がなくて だいじょうぶ。おすと、すぐに はじまります。');
    if (s === 'cut') { const bd = G.boards[G.bi]; if (!bd) return; return hint(bd.cuts && bd.id === 'onion' ? '🔪 <b>玉ねぎ</b>：うすく切るほど、早く 色がついて あまくなります。' : bd.cuts ? `🔪 <b>${ING[bd.id].n}</b>：大きいほど、火が通りにくくなります。すきな大きさに切ってね。` : `🔪 <b>${ING[bd.id].n}</b>を、指で なぞって切ろう。なぞった線で切れます。`); }
    if (s === 'onion' || s === 'fry') { if (G.onX > .1) return hint('🔥 <b>こげはじめた！</b> 火を弱めて、ぐるぐる まぜよう。'); if (s === 'fry') return hint('🥄 お肉の色が変わるまで、かるく まぜよう。よければ、水を入れます。'); const b = G.onB; return hint(b < .13 ? '🧅 なべの中を ぐるぐる。白い玉ねぎが、すきとおってきます。' : b < .3 ? '🧅 すきとおってきた。ここから 色がつきます。' : b < .62 ? '🧅 <b>きつね色</b>。いい かおり。もう少しで あめ色です。' : b < 1 ? '🧅 <b>あめ色</b>！ 甘みたっぷり。こげる前に、ほかの具を入れよう。' : '🧅 こげる 手前。いそいで つぎへ！'); }
    if (s === 'water') return hint('💧 なべを <b>長おし</b>すると、水が出ます。はなすと止まります。ふつうは 600〜800 mL。');
    if (s === 'simmer') { if (G.fire < .02) return hint(unsafe().length ? '🥩 お肉などの中が、まだ 75℃で1分に なっていません。もう少し煮よう。' : '🍲 火を止めました。ルウを入れる 準備 OK！'); if (G.boil < .02 && G.Tw < 97) return hint('🍲 火をつけて、ふっとうを 待とう。具をタップすると、竹ぐしで 固さがわかります。'); return hint(G.aku.length ? '🥄 白っぽい <b>あく</b>が うかんできた。おたまで なぞって 取ろう。' : '🍲 ことこと。具をタップして、竹ぐしが <b>すっと</b> 入ったら OK。'); }
    if (s === 'roux') { const n = (G.water / K.WPB); if (!G.rouxIn) return hint(G.fire > .02 && G.Tw > 93 ? '🔥 ぐつぐつの ままだと、ルウが だまに なりやすい。<b>火を止めてから</b>入れよう。' : `🍫 下のルウを、なべへ。この水の量なら ${Math.max(1, Math.round(n))}かけ くらいが ふつうの こさです。`); if (G.blocks.length || G.lump > 1) return hint('🥄 ぐるぐる まぜて、ルウを とかそう。'); if (G.gel < .55) return hint(G.fire < .1 ? '🔥 とけた！ <b>弱火</b>をつけて、まぜながら煮ると とろみがつきます。' : '🥄 でんぷんが ふくらんで、とろみが ついてきます。底が こげないように まぜて。'); return hint('🍛 とろっと してきた！ このみの とろみで、もりつけよう。'); }
    if (s === 'plate') return hint(topSel ? `👆 お皿をタップして、<b>${TOPS[topSel]}</b>を のせよう。` : pourTot < 8 ? '🍛 お皿を <b>長おし</b>すると、カレーが出ます。すきな所に かけてね。' : '✨ トッピングもできます。できたら「いただきます」！');
    if (s === 'eat') return hint('😋 名前をつけて、レシピ帳に のこそう。');
  }
  function ui() {
    if (!ready) return; advice(); const s = G.step, ez = G.mode < 2;
    if (s === 'home') { btns([{ id: 'ctGo', t: '🔪 この具で 作りはじめる', s: names(sel) ? '玉ねぎ・' + names(sel) : '玉ねぎだけ', m: 1, f: start }]); gauges([]); }
    else if (s === 'cut') { const bd = G.boards[G.bi]; if (!bd) return; const l = G.bi === G.boards.length - 1; btns([{ id: 'ctAuto', t: '✨ おまかせ', f: autoCut, d: !!G.auto }, { id: 'ctNext', t: l ? '🍳 いためる →' : '次の具へ →', s: l ? '' : ING[G.boards[G.bi + 1].id].n, m: 1, f: nextBoard, d: !!G.auto }]); const r = bd.ps.map(eqR), a = Math.max(...r) * 2, b = Math.min(...r) * 2; gauges([['いちばん大きい', a * 16, '約 ' + a.toFixed(1) + ' cm'], ['いちばん小さい', b * 16, '約 ' + b.toFixed(1) + ' cm']]); }
    else if (s === 'onion') { btns([{ id: 'ctNext', t: '🥕 ほかの具を入れる →', m: 1, f: () => { if (G.step !== 'onion') return; toFry(); fallT = 1; setStep('fry'); snd('plop'); } }]); gauges(ez ? [['玉ねぎの甘み', taste().sweet, G.onX > .1 ? 'こげてる！' : G.onB < .13 ? '白い' : G.onB < .3 ? 'とうめい' : G.onB < .62 ? 'きつね色' : 'あめ色', zone(1), css(ramp(ONR, Math.max(.3, G.onB)))]] : []); }
    else if (s === 'fry') { btns([{ id: 'ctNext', t: '💧 水を入れる →', m: 1, f: () => { if (G.step === 'fry') setStep('water'); } }]); gauges(ez ? [['玉ねぎの甘み', taste().sweet, G.onX > .1 ? 'こげてる！' : 'いい感じ', zone(1), css(ramp(ONR, Math.max(.3, G.onB)))]] : []); }
    else if (s === 'water') { btns([{ id: 'ctNext', t: '🔥 煮はじめる →', s: G.water < 300 ? '300 mL から' : '', m: 1, d: G.water < 300, f: () => { if (G.step !== 'water') return; toSimmer(); setFire(.6); setStep('simmer'); } }]); gauges([['水', G.water / 12, Math.round(G.water / 10) * 10 + ' mL', [50, 67], '#4c8ea8']]); }
    else if (s === 'simmer') { btns([{ id: 'ctOff', t: G.fire < .02 ? '🔥 火をつける' : '🛑 火を止める', f: () => { setFire(G.fire < .02 ? .45 : 0); btnK = ''; ui(); } }, { id: 'ctNext', t: '🍫 ルウの段へ', m: 1, f: () => { if (G.step === 'simmer') { G.aku.length && say('あくが ' + G.aku.length + 'こ のこった', W / 2, 110, 15); setStep('roux'); } } }]); const t = taste(), u = unsafe().length; gauges(ez ? [[t.what, 100 - t.soft, wd(0, t.soft), hz(), '#d29a22']].filter(() => t.hasSoft).concat(G.parts.some(p => ING[p.id].meat) ? [['肉・えびなどの中', u ? 40 : 100, u ? 'まだ 生かも' : '75℃で1分 OK', null, u ? '#c0392b' : '#5a9a3c']] : []) : []); }
    else if (s === 'roux') { btns([{ id: 'ctOff', t: G.fire < .02 ? '🔥 弱火をつける' : '🛑 火を止める', f: () => { setFire(G.fire < .02 ? .25 : 0); btnK = ''; ui(); } }, { id: 'ctNext', t: '🍚 もりつける', m: 1, d: G.roux < 10 || G.blocks.length > 0, f: () => { if (G.step === 'roux') toPlate(); } }]); const t = taste(); gauges(ez ? [['とろみ', t.thick, wd(2, t.thick), zone(2) || [36, 64], '#8a4516'], ['ルウ', G.rouxIn * 100 / 12, G.rouxIn + ' かけ', null, '#7a3c13']].concat(t.hasSoft ? [[t.what, 100 - t.soft, wd(0, t.soft), hz(), '#d29a22']] : []) : [['ルウ', G.rouxIn * 100 / 12, G.rouxIn + ' かけ', null, '#7a3c13']]); }
    else if (s === 'plate') { btns([{ id: 'ctNext', t: '🥄 いただきます！', m: 1, d: pourTot < 8, f: () => { if (G.step === 'plate') finish(); } }]); gauges([['カレー', pourTot / PMAX * 100, pourTot >= PMAX ? 'からっぽ' : Math.round(pourTot / PMAX * 100) + '%']]); }
    else { btns([]); gauges([]); }
    const h = $('ctHud'); let q = '';
    if (s === 'home') q = 'カレーを作るだけ'; else if (s === 'cut') q = G.boards[G.bi] ? `${ING[G.boards[G.bi].id].n}<small>${G.boards[G.bi].ps.length > 1 ? G.boards[G.bi].ps.length + 'こに なった' : 'まるごと'}</small>` : ''; else if (s === 'onion' || s === 'fry') q = `いためて ${Math.round(G.tm)}分<small>なべ ${Math.round(G.panT / 5) * 5}℃くらい</small>`; else if (s === 'water') q = `${Math.round(G.water / 10) * 10} mL`; else if (s === 'simmer' || s === 'roux') q = `${s === 'simmer' ? '煮て' : 'ルウを とかす'} ${s === 'simmer' ? Math.round(G.simT) + '分' : ''}<small>湯 ${Math.round(G.Tw)}℃${s === 'simmer' ? '・あく ' + G.akuTaken + 'こ' : ''}</small>`; else if (s === 'plate') q = 'もりつけ'; else q = WHO[G.who].k + WHO[G.who].n;
    if (h.innerHTML !== q) h.innerHTML = q;
  }
  // 具をえらぶ
  function trayUi() { const box = $('ctTray'); if (!box.childElementCount) { ['onion'].concat(Object.keys(ING).filter(i => i !== 'onion')).forEach(id => { const b = document.createElement('button'); b.type = 'button'; b.dataset.i = id; const c = mk(144, 144), g = c.getContext('2d'); g.scale(2, 2); let s; if (ING[id].cut) { const P = hull(SHAPE[id]()); s = pieceSprite({ id, pts: P, ed: P.map(() => 0) }, 5.3, id === 'carrot' || id === 'eggplant' ? -.5 : 0, 5, 0, null, 0, .9); } else s = miniSprite(id, id === 'chickpea' || id === 'redbean' ? 13 : 19, 0, null, 7); icon(g, s, 72); b.appendChild(c); b.appendChild(document.createTextNode(ING[id].n)); if (id === 'onion') { b.className = 'on fix'; b.title = 'いつも入ります'; b.addEventListener('click', () => hint('🧅 玉ねぎは、カレーの土台。いつも入ります。')); } else b.addEventListener('click', () => { const k = sel.indexOf(id); if (k >= 0) sel.splice(k, 1); else { if (sel.length >= 5) sel.shift(); sel.push(id); } snd('tick'); trayUi(); btnK = ''; ui(); }); box.appendChild(b); }); }
    [...box.children].forEach(b => { if (b.dataset.i !== 'onion') { const on = sel.includes(b.dataset.i); b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); } }); $('ctCnt').textContent = `玉ねぎ ＋ すきな具を5つまで（いま ${sel.length}つ）`;
    const o = $('ctOrder'); o.hidden = !mode; if (mode) { const w = WHO[who]; o.innerHTML = `<b>${w.k}${w.n}の おねがい</b>「${w.say}」<br>自己ベスト：${bestS[mode + ':' + w.id] ? bestS[mode + ':' + w.id] + '点' : 'まだ'}${mode === 2 ? '　めもりは 出ません。色と竹ぐしが たよりです。' : ''} <button type="button" id="ctWho" style="border:1.5px solid #dcc9ab;background:#fff;border-radius:999px;padding:7px 12px;font:inherit;font-weight:800;min-height:38px;cursor:pointer">🔁 べつの人にする</button>`; $('ctWho').onclick = () => { who = (who + 1) % 3; trayUi(); }; } }
  [...$('ctMode').children].forEach(b => b.addEventListener('click', () => { mode = +b.dataset.m; [...$('ctMode').children].forEach(q => { q.classList.toggle('on', q === b); q.setAttribute('aria-pressed', q === b); }); snd('tick'); trayUi(); }));
  function plateUi() { const r = $('ctRice'), t = $('ctTop'); if (r.children.length < 2) { RICE.forEach((n, i) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = n; b.addEventListener('click', () => { if (G.step !== 'plate') return; Pl.setRice(i); Pl.act = 2; plateUi(); snd('tick'); }); r.appendChild(b); }); Object.keys(TOPS).forEach(k => { const b = document.createElement('button'); b.type = 'button'; b.dataset.k = k; b.textContent = TOPS[k]; b.addEventListener('click', () => { topSel = topSel === k ? '' : k; plateUi(); ui(); }); t.appendChild(b); }); const b = document.createElement('button'); b.type = 'button'; b.dataset.k = '-'; b.textContent = '↺ のせたものを取る'; b.addEventListener('click', () => { Pl.tops = []; topSel = ''; plateUi(); ui(); }); t.appendChild(b); }
    [...r.children].slice(1).forEach((b, i) => b.classList.toggle('on', i === Pl.shape)); [...t.children].slice(1).forEach(b => b.classList.toggle('on', b.dataset.k === topSel)); }
  $('ctF').addEventListener('input', e => { G.fire = +e.target.value / 100; fireT(); btnK = ''; ui(); });
  $('ctGo2').addEventListener('click', start);
  $('ctAgain').addEventListener('click', () => { goHome(); $('resultPanel').scrollIntoView({ block: 'start' }); });

  // ---------- 画像・レシピ帳 ----------
  function card(w, h, full) { const c = mk(w, h), q = c.getContext('2d'); if (!full) { g.snap(q, 0, 0, w, h); return c; } const k = w / 345; q.save(); q.scale(k, k); const H = h / k; g.snap(q, 0, 0, 345, H, 1); const n = $('ctName').value.trim() || 'わたしのカレー'; q.fillStyle = 'rgba(255,248,232,.94)'; rr(q, 16, 16, 313, 66, 14); q.fill(); txt(q, n, 172.5, 42, Math.min(25, 290 / Math.max(6, [...n].length)), '#7a2f08'); txt(q, '玉ねぎ' + (G.sel.length ? '・' + names(G.sel) : ''), 172.5, 67, Math.min(11.5, 290 / (4 + names(G.sel).length)), '#5b3d22');
        const t = last.t, v = [t.soft, t.sweet, t.thick, t.burn, t.wat], L = [t.what, '玉ねぎの甘み', 'とろみ', 'こげ', '水っぽさ'], C = ['#d29a22', '#c9641a', '#8a4516', '#33241c', '#4c8ea8']; q.fillStyle = 'rgba(255,248,232,.94)'; rr(q, 16, 350, 313, 70, 12); q.fill(); L.forEach((s, i) => { const x = 47 + i * 62.5; q.fillStyle = '#eadcc4'; rr(q, x - 25, 372, 50, 8, 4); q.fill(); q.fillStyle = C[i]; rr(q, x - 25, 372, Math.max(8, (i ? v[i] : 100 - v[0]) * .5), 8, 4); q.fill(); txt(q, s, x, 362, Math.min(9, 58 / s.length), '#5b3d22'); txt(q, i === 0 && !t.hasSoft ? '—' : wd(i, v[i]), x, 394, Math.min(9, 58 / wd(i, v[i]).length), '#7a2f08'); }); txt(q, 'シミュラボ shimulabo.com', 172.5, 411, 8.5, '#8a7358'); q.restore(); return c; }
  $('ctImg').addEventListener('click', () => { const b = $('ctImg'), o = '📷 画像で保存'; try { card(1080, 1350, true).toBlob(x => { if (!x) { b.textContent = '保存できませんでした'; return; } const a = document.createElement('a'); a.href = URL.createObjectURL(x); a.download = 'curry.png'; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); b.textContent = '保存しました'; setTimeout(() => b.textContent = o, 1800); }, 'image/png'); } catch (e) { b.textContent = '保存できませんでした'; } });
  $('ctSave').addEventListener('click', () => { if (!last) return; const t = last.t; book.unshift({ n: ($('ctName').value.trim() || 'わたしのカレー').slice(0, 16), p: card(320, 240).toDataURL('image/jpeg', .82), i: names(G.sel), w: [wd(0, t.soft), wd(1, t.sweet), wd(2, t.thick)], s: last.sc, m: G.mode, k: WHO[G.who].n }); book = book.slice(0, 24); while (!store() && book.length > 1) book.pop(); $('ctSave').disabled = true; $('ctSave').textContent = '入れました！'; snd('fin'); bookUi(); });
  function bookUi() { const b = $('ctBook'); b.innerHTML = ''; book.forEach((r, i) => { const d = document.createElement('div'), im = document.createElement('img'), n = document.createElement('b'), s = document.createElement('span'), x = document.createElement('button'); im.src = /^data:image\/jpeg/.test(r.p) ? r.p : ''; im.alt = r.n; n.textContent = r.n; s.textContent = `玉ねぎ${r.i ? '・' + r.i : ''}／${(r.w || []).join('・')}／${r.m ? r.k + ' ' : ''}${r.s}点`; x.type = 'button'; x.textContent = '×'; x.setAttribute('aria-label', r.n + 'を消す'); let arm = 0; x.addEventListener('click', () => { if (Date.now() - arm < 3000) { book.splice(i, 1); store(); bookUi(); } else { arm = Date.now(); x.textContent = '消す'; x.style.borderRadius = '10px'; x.style.width = '44px'; setTimeout(() => { x.textContent = '×'; x.style.width = ''; x.style.borderRadius = ''; }, 3000); } }); d.append(im, n, s, x); b.appendChild(d); }); $('ctBookT').textContent = book.length ? `${book.length}まい。この端末のブラウザの中だけに のこります（24まいまで）。` : 'まだ ありません。作ったカレーに名前をつけると、ここに ならびます（この端末の中だけ）。'; }

  // ================= くり返し =================
  function autoStir(dt) { T_ += dt; return [Math.cos(T_ * 1.15) * 5.2, Math.sin(T_ * 1.15) * 5]; } let T_ = 0;
  function update(dt) {
    const s = G.step; pourA = 0; if (fallT > 0) fallT = Math.max(0, fallT - dt * 2.6);
    if (s === 'cut' && G.auto) { G.auto.t -= dt; if (G.auto.t <= 0) { const l = G.auto.l.shift(), b = BD(); if (l) { doCut(b.x + l[0][0] * b.s, b.y + l[0][1] * b.s, b.x + l[1][0] * b.s, b.y + l[1][1] * b.s); G.auto.t = .17; } else { G.auto = 0; btnK = ''; ui(); } } }
    if (s === 'onion' || s === 'fry') { panStep(dt * (G.mode < 2 && G.onB > .85 ? .42 : 1)); if (ptr.down) { const e = floorE(), q = PR; stirAt((ptr.x - e.x) / e.rx * q, (ptr.y - e.y) / e.ry * q, ptr.vx / e.rx * q, ptr.vy / e.ry * q, dt); } moveParts(G.on, dt, 0); if (s === 'fry') moveParts(G.parts, dt, 0); }
    if (s === 'water' && ptr.down) { const n = pour(dt * 230); if (n) { pourA = 1; const [u, v] = [clamp(dst(ptr)[0], -.6, .6), clamp(dst(ptr)[1], -.4, .7)]; Liq.push(u, v, .12, (rnd() - .6) * .9); } }
    const wet = G.water > 0 && ['water', 'simmer', 'roux', 'home'].includes(s);
    if (wet) {
      if (s === 'home') { const [x, y] = autoStir(dt), vx = -Math.sin(T_ * 1.15) * 6, vy = Math.cos(T_ * 1.15) * 6; if (T_ % 9 < 5.5) { ladle.x = x; ladle.y = y; ladle.on = 1; stirAt(x, y, vx, vy, dt); Liq.push(x / PR, y / PR, .13, -.05); Liq.push((x + vx * .12) / PR, (y + vy * .12) / PR, .09, .05); Liq.swv += .00005; } else ladle.on = 0; G.boil = .32; G.Tw = 99; G.stirE = 0; }
      else if (s !== 'water') wetStep(dt);
      if (ptr.down && (s === 'simmer' || s === 'roux') && !tray) { const e = surfE(), x = (ptr.x - e.x) / e.rx * PR, y = (ptr.y - e.y) / e.ry * PR, vx = ptr.vx / e.rx * PR, vy = ptr.vy / e.ry * PR; if (Math.hypot(x, y) < PR * 1.02) { stirAt(x, y, vx, vy, dt); const n = s === 'simmer' ? skim(x, y) : 0; if (n) { snd('blop', 3); say('あく +' + n, ptr.x, ptr.y - 30, 15, '#fff', .7); } const sp = Math.min(1, Math.hypot(vx, vy) / 40); if (sp > .05) { Liq.push(x / PR, y / PR, .12, -.16 * sp); Liq.push((x + vx * .03) / PR, (y + vy * .03) / PR, .09, .14 * sp); Liq.wind(x / PR, y / PR, vx / PR, vy / PR); Liq.swv = clamp(Liq.swv + (x * vy - y * vx) * dt * .000014, -.03, .03); } } }
      for (const b of G.blocks) { b.x += b.vx * dt; b.y += b.vy * dt; b.vx *= .95; b.vy *= .95; const d = Math.hypot(b.x, b.y); if (d > 8.4) { b.x *= 8.4 / d; b.y *= 8.4 / d; } if (b.age > .3) Liq.dye(b.x / PR, b.y / PR, .24, dt * (.02 + G.stirE * .03)); }
      moveParts(G.parts, dt, 1); for (const a of G.aku) { a.r = Math.min(a.R, a.r + dt * .8); a.x += (a.vx || 0) * dt + a.x * dt * .05; a.y += (a.vy || 0) * dt + a.y * dt * .05; if (a.vx) { a.vx *= .9; a.vy *= .9; } const d = Math.hypot(a.x, a.y); if (d > 8.8) { a.x *= 8.8 / d; a.y *= 8.8 / d; } }
      const th = visc() / 100; accL = Math.min(accL + dt, .05); while (accL >= 1 / 60) { Liq.step(th); accL -= 1 / 60; } Liq.t += dt * (.3 + G.boil); Liq.flow(dt, conc()); stepBubs(dt);
    }
    if (s === 'plate') { if (ptr.down && !topSel) { platePour(dt, ptr.x, ptr.y); pourA = pourTot < PMAX ? 1 : 0; } }
    if (s === 'plate' || s === 'eat') { for (const p of Pl.parts) p.t += dt; if (Pl.act > 0) { const th = visc() / 100; for (let i = 0; i < 4; i++) Pl.step(th); Pl.act -= dt; Pl.paint(plO(), Pl.act <= 0 ? 2 : 1); } }
    ptr.vx *= Math.exp(-dt * 9); ptr.vy *= Math.exp(-dt * 9);
  }
  let uiT = 0; const kick = () => { }; g.frame = dt => { update(dt); uiT += dt; if (uiT > .2) { uiT = 0; ui(); } };

  // ================= 実験 =================
  const lc = $('ctLab'), lx = lc.getContext('2d'); let LB = null, lrun = false, lraf = 0, llt = 0;
  // 一辺 L の角切りを、直径 L の球とみなす
  function labCalc(s, Tw) { const o = [1, 2, 3].map(m => ({ L: s * m, h: newHeat(s * m / 2, 18), kt: 0, t75: null, ts: null, pts: [], sn: [] })); const dt = .05, END = 60; for (let i = 0; i * dt <= 400; i++) { const t = i * dt; let done = true; o.forEach(p => { const c = p.h.T[0]; if (i % 4 === 0 && t <= END) { p.pts.push(c); p.sn.push(Float32Array.from(p.h.T)); } if (p.t75 === null && c >= 75) p.t75 = t; if (p.ts === null && p.kt >= ktOpt('potato')) p.ts = t; if (p.t75 === null || p.ts === null) done = false; heat(p.h, Tw, dt); p.kt += kSoft('potato', c) * dt; }); if (done && t > END) break; } return { o, Tw, s, t: 0, END }; }
  const mn = v => v === null ? '—' : v.toFixed(1) + '分';
  function labUi() { $('lSv').textContent = (+$('lS').value).toFixed(1) + ' cm'; $('lTv').textContent = (+$('lT').value).toFixed(1) + ' ℃'; const o = LB.o; $('lTb').innerHTML = o.map((p, i) => `<tr><td>${p.L.toFixed(1)} cm<br>（${i + 1}倍）</td><td>${mn(p.t75)}</td><td>${p.t75 && o[0].t75 ? (p.t75 / o[0].t75).toFixed(1) + '倍' : '—'}</td><td>${p.ts === null ? '400分でも まだ' : mn(p.ts)}</td></tr>`).join(''); $('lMsg').innerHTML = LB.Tw < 75 ? '<b>お湯が75℃より低いと、中心は いつまでも75℃になりません。</b>安全のめやす（75℃で1分以上）にも とどきません。' : LB.Tw < 90 ? '<b>お湯がぬるいと、熱は伝わっても、なかなかやわらかくなりません。</b>野菜がやわらかくなるのは、おもに80℃以上だからです。' : '<b>大きさが2倍で、熱がとどく時間は およそ4倍。3倍で およそ9倍。</b>大きさをそろえて切ると、同じころに火が通ります。'; }
  function labDraw() { const w = lc.clientWidth || 343, h = lc.clientHeight || 457, d = Math.min(2, devicePixelRatio || 1); if (lc.width !== Math.round(w * d)) { lc.width = Math.round(w * d); lc.height = Math.round(h * d); } const g = lx; g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, w, h); const wide = w > 600, pw = wide ? w * .5 : w, ph = wide ? h : h * .5, L = LB, k = Math.min(20, pw / (L.s * 6 + 3.4), ph * .56 / (L.s * 3));
    g.fillStyle = lg(g, 0, 0, 0, ph, '#cfe8ee', '#9fcfdc'); g.fillRect(0, 0, pw, ph); if (lrun && L.Tw > 95) { const r = mulb((T_l * 9) | 0); for (let i = 0; i < 26; i++) { g.fillStyle = 'rgba(255,255,255,.55)'; el(g, r() * pw, r() * ph, 1 + r() * 4, 1 + r() * 4); g.fill(); } }
    txt(g, `お湯 ${L.Tw.toFixed(1)}℃`, 12, 17, 13, '#1d5566', 'left'); txt(g, `${L.t.toFixed(1)} 分`, pw - 12, 18, 18, '#8f3f08', 'right'); let x = pw / 2 - (L.s * 6 * k + 28) / 2; const sn = Math.min(L.o[0].sn.length - 1, Math.round(L.t / .2));
    L.o.forEach((p, i) => { const R = p.L / 2 * k, X = x + R, Y = ph * .43; x += R * 2 + 14; shadow(g, X + 3, Y + R * .35 + 5, R * 1.25, R * 1.15, .6); const T0 = p.sn[sn], n = T0.length - 1, q = g.createRadialGradient(X, Y, 0, X, Y, R); for (let j = 0; j <= n; j++) q.addColorStop(j / n, css(ramp(TCOL, T0[j]))); g.fillStyle = '#c9a04e'; el(g, X, Y, R + 2.5, R + 2.5); g.fill(); g.fillStyle = q; el(g, X, Y, R, R); g.fill(); g.fillStyle = 'rgba(255,255,255,.28)'; el(g, X - R * .3, Y - R * .45, R * .35, R * .16, -.5); g.fill(); txt(g, Math.round(T0[0]) + '℃', X, Y, clamp(R * .62, 12, 20), '#fff', 'center', 'rgba(50,20,0,.75)'); txt(g, `${p.L.toFixed(1)}cm`, X, ph * .43 + L.s * 1.5 * k + 22, 13, '#1d4452'); const st = p.ts !== null && L.t >= p.ts ? 'ほくほく！' : p.t75 !== null && L.t >= p.t75 ? '75℃ OK' : ''; if (st) txt(g, st, X, ph * .43 - L.s * 1.5 * k - 13 + (i === 0 ? 0 : 0), 12, '#a33d05'); });
    const lgx = 14, lgy = ph - 15, lw = Math.min(pw - 28, 320), q = g.createLinearGradient(lgx, 0, lgx + lw, 0); TCOL.forEach(c => q.addColorStop((c[0] - 20) / 80, css(c[1]))); g.fillStyle = q; rr(g, lgx, lgy, lw, 7, 3.5); g.fill(); [20, 60, 75, 100].forEach(v => txt(g, v + '℃', clamp(lgx + (v - 20) / 80 * lw, lgx + 11, lgx + lw - 13), lgy - 8, 10.5, '#1d4452'));
    const gx = (wide ? pw : 0) + 38, gy = (wide ? 0 : ph) + 26, gw = w - gx - 14, gh = (wide ? h : h - ph) - 58, tx = v => gx + v / L.END * gw, ty = v => gy + gh * (1 - (v - 15) / 90); g.strokeStyle = '#e6d8bf'; g.lineWidth = 1; for (const v of [20, 40, 60, 80, 100]) { g.beginPath(); g.moveTo(gx, ty(v)); g.lineTo(gx + gw, ty(v)); g.stroke(); txt(g, v, gx - 6, ty(v), 11, '#7a6248', 'right'); } for (let v = 0; v <= 60; v += 15) txt(g, v + '分', tx(v), gy + gh + 13, 11, '#7a6248'); txt(g, '中心の温度（℃）', gx - 28, gy - 14, 12, '#5b3d22', 'left'); g.setLineDash([5, 4]); g.strokeStyle = '#d9480f'; g.beginPath(); g.moveTo(gx, ty(75)); g.lineTo(gx + gw, ty(75)); g.stroke(); g.setLineDash([]); txt(g, '75℃', gx + gw - 2, ty(75) + 9, 11, '#d9480f', 'right');
    const C = ['#2b8a9a', '#c98a14', '#8a3f16']; L.o.forEach((p, i) => { g.strokeStyle = C[i]; g.lineWidth = 3; g.lineJoin = 'round'; g.beginPath(); for (let j = 0; j <= sn; j++) { const X = tx(j * .2), Y = ty(p.pts[j]); j ? g.lineTo(X, Y) : g.moveTo(X, Y); } g.stroke(); g.fillStyle = C[i]; el(g, tx(sn * .2), ty(p.pts[sn]), 4.5, 4.5); g.fill(); txt(g, `● ${p.L.toFixed(1)}cm`, gx + gw - 4 - (2 - i) * 62, gy - 14, 11, C[i], 'right'); }); }
  let T_l = 0; function labLoop(ts) { lraf = 0; if (!lrun) return; const dt = llt ? Math.min(.05, (ts - llt) / 1000) : 0; llt = ts; T_l += dt; LB.t = Math.min(LB.END, LB.t + dt * (LB.t < 12 ? 2.4 : 5)); if (LB.t >= LB.END) { lrun = false; $('lGo').textContent = '▶ もう一度 お湯に入れる'; } labDraw(); if (lrun) lraf = requestAnimationFrame(labLoop); }
  function labNew() { LB = labCalc(+$('lS').value, +$('lT').value); lrun = false; $('lGo').textContent = '▶ お湯に入れる'; labUi(); labDraw(); }
  $('lS').addEventListener('input', labNew); $('lT').addEventListener('input', labNew);
  $('lGo').addEventListener('click', () => { if (lrun) { lrun = false; $('lGo').textContent = '▶ つづける'; return; } if (LB.t >= LB.END) LB.t = 0; lrun = true; llt = 0; $('lGo').textContent = '⏸ 止める'; if (!lraf) lraf = requestAnimationFrame(labLoop); });

  // ---------- シェア ----------
  const shareText = () => last ? `わたしのカレー「${$('ctName').value || 'わたしのカレー'}」${last.free ? 'おいしさ ' + last.sc + '点' : WHO[G.who].n + 'の まんぞく ' + last.sc + '点 ' + '★'.repeat(last.j.star)}（${wd(1, last.t.sweet)}・${wd(2, last.t.thick)}）｜カレーを作るだけのゲーム` : '切って、いためて、煮て、もりつけるだけ。カレーを作るだけのゲーム';
  let rz = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(labDraw, 120); });

  Object.defineProperties(g, Object.getOwnPropertyDescriptors({ K, SRC, ING, WHO, SHAPE, ONR, TCOL, TOPS, PW, PH, PR, PMAX, Liq, Pl, ptr, hull, cen, area, ramp, mixc, clamp, ktOpt, BD, PLATE, surfE, floorE, conc, visc, curryC, coatOf, plO, taste, wd, unsafe, update, ui, start, goHome, nextBoard, autoCut, setFire, dropRoux, dst, trayUi, shareText, BR0, BR1, boardMove, RICE, PXY: [W / 2, PY],
    get G() { return G; }, get bubs() { return bubs; }, get fx() { return fx; }, get chop() { return chop; }, set chop(v) { chop = v; }, get scars() { return scars; }, get tray() { return tray; }, get poke() { return poke; }, set poke(v) { poke = v; }, get ladle() { return ladle; }, get pourA() { return pourA; }, get fallT() { return fallT; }, get last() { return last; }, get topSel() { return topSel; }, set topSel(v) { topSel = v; }, get pourTot() { return pourTot; }, get tm() { return uiT; }, eq: eqR,
    pick(l) { sel = l; mode = 0; [...$('ctMode').children].forEach((b, i) => { b.classList.toggle('on', !i); b.setAttribute('aria-pressed', !i); }); trayUi(); } }));

  // ---------- 自動プレイ（テスト用）：腕前 o で最後まで計算だけ進める ----------
  function autoPlay(o) {
    if (o.blind) return blindPlay(o); const keep = G, r = rnd; rnd = mulb(o.seed || 1); newGame(o.sel || ['beef', 'potato', 'carrot'], o.mode, o.who); const dt = 1 / 30, W0 = WHO[o.who].t, er = () => (rnd() - .5) * 2 * o.err;
    G.boards.forEach(b => gridLines(b.id, (b.id === 'onion' ? 1.3 : o.cut || 2.8) * (1 + er() * .4)).forEach(l => cutBoard(b, [l[0][0] + er() * .6, l[0][1]], [l[1][0] + er() * .6, l[1][1]])));
    toOnion(); G.fire = clamp(.42 + er() * .25, .2, .9); const wantS = W0[1] * (1 + er() * .35); let n = 0; while (n++ < 3000) { panStep(dt); if (rnd() < (o.stir || .85) * dt * 1.6) { G.on.forEach(p => { p.h = 0; }); G.idle = 0; } if (taste().sweet >= wantS || G.onX > .3) break; }
    toFry(); for (let i = 0; i < 70; i++) { panStep(dt); if (i % 20 === 0) G.on.forEach(p => { p.h = 0; }); } const wat = 700 * (1 + er() * .25); pour(wat); toSimmer(); G.fire = .5; n = 0; const wantF = W0[0] * (1 + er() * .3); while (n++ < 5000) { wetStep(dt); if (G.aku.length && rnd() < dt * 2 * (1 - o.err)) { G.aku.pop(); G.akuTaken++; } const t = taste(); if (t.soft >= Math.min(94, wantF - 6) && !unsafe().length) break; }
    if (!o.noStop) G.fire = 0; for (let i = 0; i < 90 && !o.noStop; i++) wetStep(dt); const tp = 95 + W0[4] * 1.7, bl = clamp(Math.round((G.water + 25) / tp * (1 + er() * .3)), 1, 12); for (let i = 0; i < bl; i++) addRoux(0, 0); n = 0; while ((G.blocks.length || G.lump > .5) && n++ < 900) { G.stirE = 6; G.idle = 0; wetStep(dt); } G.fire = .25; const wantT = W0[2]; n = 0; while (n++ < 700) { G.stirE = 2; G.idle = rnd() < .5 ? 0 : 1; wetStep(dt); if (visc() >= wantT * (1 + er() * .3) || G.gel > .97) break; }
    const t = taste(), j = judge(t, o.mode, o.who), out = { score: j.score, star: j.star, v: [t.soft, t.sweet, t.thick, t.burn, t.wat].map(Math.round), d: j.d.map(Math.round), bl, min: Math.round(G.tm), unsafe: unsafe().length }; rnd = r; G = keep; return out;
  }
  function blindPlay(o) { const keep = G, r = rnd; rnd = mulb(o.seed || 1); newGame(['beef', 'potato', 'carrot'], o.mode, o.who); const d = 1 / 30, R = (a, b) => lerp(a, b, rnd()); G.boards.forEach(b => { for (let i = 0, n = R(2, 7) | 0; i < n; i++) { const v = rnd() < .6, p = R(-4, 4); cutBoard(b, v ? [p, -8] : [-9, p * .7], v ? [p + R(-1, 1), 8] : [9, p * .7 + R(-1, 1)]); } }); toOnion(); G.fire = R(.3, .7); for (let i = 0, n = R(10, 40) * 30; i < n; i++) { panStep(d); if (rnd() < d * 1.2) G.on.forEach(p => { p.h = 0; }); } toFry(); for (let i = 0; i < 90; i++) panStep(d); pour(R(450, 1000)); toSimmer(); G.fire = R(.35, .8); for (let i = 0, n = R(12, 45) * 30; i < n || unsafe().length; i++) wetStep(d); if (rnd() < .6) G.fire = 0; for (let i = 0; i < 80; i++) wetStep(d); for (let i = 0, n = R(3, 8) | 0; i < n; i++) addRoux(0, 0); for (let i = 0, n = R(8, 25) * 30; i < n; i++) { G.stirE = 4; G.idle = rnd() * 2; wetStep(d); } const t = taste(), j = judge(t, o.mode, o.who); rnd = r; G = keep; return { score: j.score, star: j.star, v: [t.soft, t.sweet, t.thick, t.burn, t.wat].map(Math.round) }; }
  window.__t = {
    K, SRC, cook: (L, Tw) => { const h = newHeat(L / 2, 24); let t = 0, kt = 0, a = null; const dt = .01; while (t < 600) { if (a === null && h.T[0] >= 75) a = t; if (kt >= ktOpt('potato')) return { t75: +a.toFixed(2), soft: +t.toFixed(2) }; heat(h, Tw || K.BOIL, dt); kt += kSoft('potato', h.T[0]) * dt; t += dt; } return { t75: a, soft: null }; },
    auto: (n, o) => { let w = 0, s = 0, s3 = 0, ex = null; for (let i = 0; i < n; i++) { const r = autoPlay(Object.assign({}, o, { seed: i * 13 + 5, who: o.who === undefined ? i % 3 : o.who })); s += r.score; if (r.star) w++; if (r.star === 3) s3++; ex = ex || r; } return { pass: Math.round(w / n * 100), three: Math.round(s3 / n * 100), avg: Math.round(s / n), ex }; },
    get s() { return { step: G.step, pieces: G.parts.length, onB: +G.onB.toFixed(2), onX: +G.onX.toFixed(2), panT: Math.round(G.panT), Tw: +G.Tw.toFixed(1), water: Math.round(G.water), roux: +G.roux.toFixed(1), lump: +G.lump.toFixed(1), gel: +G.gel.toFixed(2), visc: +visc().toFixed(1), scorch: +G.scorch.toFixed(2), boil: +G.boil.toFixed(2), aku: [G.akuMade, G.akuTaken], unsafe: unsafe().length, taste: G.parts.length ? taste() : null, last: last && last.sc, tm: +G.tm.toFixed(1), book: book.length }; },
    demo: (l, w, o, wh) => { goHome(); sel = l; mode = 0; who = wh || 0; start(); return __t.to(w, o).step; },
    to: (w, o) => { o = o || {}; const S = ST0.indexOf(w); if (G.step === 'home') start(); const d = 1 / 30; while (ST0.indexOf(G.step) < S) { const s = G.step; if (s === 'cut') { G.boards.forEach(b => gridLines(b.id, b.id === 'onion' ? 1 : o.cut || 2.8, b.id === 'onion' ? 3.5 : 0).forEach(l => cutBoard(b, l[0], l[1]))); G.bi = G.boards.length; toOnion(); setStep('onion'); } else if (s === 'onion') { let n = 0; while (G.onB < (o.b === undefined ? .8 : o.b) && n++ < 2500) { panStep(d); if (n % 9 === 0) G.on.forEach(p => { p.h = 0; }); } toFry(); setStep('fry'); } else if (s === 'fry') { for (let i = 0; i < 80; i++) { panStep(d); G.on.forEach(p => { p.h = 0; }); moveParts(G.parts, d, 0); } setStep('water'); } else if (s === 'water') { pour(o.w || 700); toSimmer(); setFire(.55); setStep('simmer'); } else if (s === 'simmer') { let n = 0; while (n++ < 3000 && !(taste().soft > (o.soft || 50) && !unsafe().length)) { wetStep(d); if (n % 3 === 0) moveParts(G.parts, d, 1); } G.aku = []; setFire(0); for (n = 0; n < 90; n++) wetStep(d); setStep('roux'); } else if (s === 'roux') { for (let i = 0; i < (o.r || 5); i++) addRoux((i - 2) * 2, 1); let n = 0; while (n++ < 900 && (G.blocks.length || visc() < (o.t || 45))) { G.stirE = 6; G.idle = 0; if (!G.blocks.length) G.fire = .25; wetStep(d); } G.fire = .2; Liq.q.fill(conc()); if (w === 'roux2') break; if (!toPlate()) break; } else if (s === 'plate') { for (let i = 0; i < 260; i++) platePour(d, PLATE().x + 25 + 62 * Math.sin(i * .06), PLATE().y + 45 * Math.cos(i * .045)); for (let i = 0; i < 400; i++) Pl.step(visc() / 100); Pl.parts.forEach(p => { p.t = 1; }); finish(); } } ui(); return __t.s; },
    adv: t => { for (let i = 0; i < t * 60; i++) update(1 / 60); if (G.step === 'onion') G.on.forEach(o => { o.h *= .6; }); ui(); return 1; },
    prof: () => { const o = {}, m = (k, f) => { const t = performance.now(); for (let i = 0; i < 20; i++) f(); o[k] = +((performance.now() - t) / 20).toFixed(2); }; m('liq', () => Liq.step(.5)); m('flow', () => Liq.flow(1 / 60, .1)); m('update', () => update(1 / 60)); return o; },
    area: () => { const bd = G.boards[G.bi]; return bd ? +bd.ps.reduce((a, p) => a + area(p.pts), 0).toFixed(3) : null; }, go: start, home: goHome, set: o => Object.assign(G, o), mode: (m, w) => { mode = m; who = w || 0; trayUi(); }, sel: l => { sel = l; trayUi(); }, card: () => card(540, 675, true).toDataURL('image/jpeg', .8).length, cost: () => { const t = performance.now(); for (let i = 0; i < 60; i++) { update(1 / 60); } return +((performance.now() - t) / 60).toFixed(2); }, showCard: () => { const c = card(1080, 1350, true); c.id = 'cardX'; c.style.width = '340px'; document.body.prepend(c); return c.width; },
  };
  labNew(); bookUi(); ready = true; goHome();
})();
//END
