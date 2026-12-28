// 元のページのプログラム（計算・つまみ・グラフ）。scripts/renew_volleyball_game.py が作る
export const g = {};
(function () {
  'use strict';
  const K = {"G": 9.8, "R": 0.105, "RK": 0.1, "BD": 0.165, "HITY": 2.9, "JS": 3.55, "JB": 3.2, "W": [0.07, 0.15, 0.27], "SPK": [16, 14, 12], "SIG": [0.8, 2.0, 3.6], "WMIN": 2.0, "FS": 1.6, "WOB": 9, "COV": 0.75, "LV": [{"nm": "やさしい", "sp": 0.72, "wf": 1.7, "hold": 0.5, "as": 1, "near": 9, "help": 1.3, "hd": 1.0, "hs": 0.5, "sk": 1.0}, {"nm": "ふつう", "sp": 0.86, "wf": 1.25, "hold": 0.2, "as": 0, "near": 0.7, "help": 0.8, "hd": 1.2, "hs": 0.8, "sk": 1.08}, {"nm": "むずかしい", "sp": 1.0, "wf": 1.0, "hold": 0.05, "as": 0, "near": 0.3, "help": 0.55, "hd": 1.5, "hs": 1.0, "sk": 1.18}], "AI": [{"sg": 0.25, "re": 0.5, "run": 3.5, "blk": 0.15, "smart": 0.1, "quick": 0.05, "hr": 1.0}, {"sg": 0.135, "re": 0.25, "run": 4.4, "blk": 0.5, "smart": 0.55, "quick": 0.2, "hr": 2.2}, {"sg": 0.1, "re": 0.14, "run": 4.75, "blk": 0.8, "smart": 0.85, "quick": 0.35, "hr": 3.3}], "L": {"h": 2.9, "v": 26, "d": 1.0, "up": 10, "hk": 2.4, "vk": 14}}, SRC = {"NET_M": 2.43, "NET_W": 2.24, "HALF": 9.0, "COURT_L": 18, "COURT_W": 9, "ATT": 3, "BC": [65, 67], "BW": [260, 280], "NET_K": 2.0, "HALF_K": 8.0, "ATT_K": 2.7, "BCK": [62, 64], "BWK": [200, 220], "SPIKE_H": 290.2, "SPIKE_V": 26.16, "SPIKE_JV": 3.47, "SPIKE_N": 11};
  const $ = id => document.getElementById(id), D2 = Math.PI / 180, TAU = Math.PI * 2;
  const clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t, ez = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const RM = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  const Gv = K.G, R = K.R, NET = SRC.NET_M, HALF = SRC.HALF;
  const gauss = () => { let u = 0; while (!u) u = Math.random(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(TAU * Math.random()); };

  // ---------- 入る窓の計算（解説・実験・ゲームで同じ式） ----------
  // 打つ高さ h・ネットまで d・速さ v のとき、ネットをこえてコートに入る角度のはんい（度。水平より下はマイナス）
  function win(h, v, d, net, half, r) {
    r = r || R; const k = Gv / (2 * v * v);
    const low = (X, drop) => { const q = X * X - 4 * k * X * X * (k * X * X - drop); return q < 0 ? null : Math.atan((X - Math.sqrt(q)) / (2 * k * X * X)) / D2; };
    const lo = low(d, h - net - r), hi0 = low(d + half, h - r), hi = hi0 === null ? 45 : hi0;
    if (lo === null) return { lo: null, hi, w: 0 };
    return { lo, hi, w: Math.max(0, hi - lo) };
  }
  function shot(h, v, d, a, net, half, r) {
    r = r || R; const c = v * Math.cos(a * D2), s = v * Math.sin(a * D2), tn = d / c, yn = h + s * tn - Gv * tn * tn / 2;
    const T = (s + Math.sqrt(s * s + 2 * Gv * (h - r))) / Gv, X = c * T - d;
    const res = X < 0 || yn < net + r ? 'net' : X > half ? 'out' : 'in';
    return { res, yn, X, T, tn };
  }

  // ---------- 選手 ----------
  const LEN = { th: .48, sh: .46, an: .08, w1: .29, w2: .28, hd: .24, ua: .32, fa: .29, hn: .10 };
  const KEYS = ['hx', 'hy', 't1', 't2', 'hd', 'sN', 'eN', 'sF', 'eF', 'nx', 'ny', 'np', 'fx', 'fy', 'fp'];
  const BASE = { hx: 0, hy: .95, t1: 4, t2: 8, hd: 0, sN: 12, eN: 30, sF: 18, eF: 30, nx: -.13, ny: 0, np: 0, fx: .15, fy: 0, fp: 0 };
  const REACH = 2.33;         // 設定：立って手をのばした高さ（m）
  const LOOK = [
    { skin: '#f2c39b', skinD: '#c98a62', hair: '#3a2417', hairL: '#6b4630', style: 0, no: '7' },
    { skin: '#d99a6c', skinD: '#a5673f', hair: '#1d1a20', hairL: '#4a4452', style: 1, no: '2' },
    { skin: '#f5cda8', skinD: '#cd9670', hair: '#8a4b1f', hairL: '#c47a3a', style: 2, no: '4' },
    { skin: '#b97a50', skinD: '#855233', hair: '#17141a', hairL: '#413b49', style: 3, no: '9' },
  ];
  const TEAM = [{ c: '#ee5a36', l: '#ff8a5e', d: '#a93316', s: '#2b2f45', sl: '#474d6b', sd: '#191c2c', nm: 'きみ' }, { c: '#0f8f8c', l: '#3fc0b4', d: '#085a5c', s: '#f1ead8', sl: '#ffffff', sd: '#bfb394', nm: 'あいて' }];
  function mkP(i) {
    const s = i >> 1, f = s ? -1 : 1, q = Object.assign({}, BASE), qv = {}; KEYS.forEach(k => qv[k] = 0);
    return { i, s, f, x: f * (i % 2 ? -2.4 : -6), vx: 0, y: 0, vy: 0, act: 'ready', at: 0, want: 0, lock: 0, z: i % 2 ? .45 : -.35, q, qv, ph: Math.random(), fc: 1, fs: 1, ikw: 0, ikx: 0, iky: 0, hair: 0, hairV: 0, air: '', sw: null, cont: null, role: i % 2, seed: Math.random() * 9 };
  }

  // ---------- 試合のようす ----------
  let G = null, HEAD = false;     // HEAD=絵なしで回す（自動対戦の計算用）
  const ctl = [null, null];       // 人がさわる側の入力 {ax, ay, fx, fy}
  function newMatch(o) {
    o = Object.assign({ level: 0, pts: 5, who: ['ai', 'ai'], par: [null, null], demo: false }, o);
    const lv = K.LV[o.level];
    G = { o, lv, t: 0, P: [0, 1, 2, 3].map(mkP), B: { x: -9.6, y: 1.2, vx: 0, vy: 0, rot: 0, w: 0, wob: 0, tw: 0, hot: 0, on: false, tr: [] }, sc: [0, 0], serve: 0, srv: [0, 2], ph: 'serve', pt: 0, T: { s: 0, n: 0, last: null, who: null },
      rally: 0, best: 0, rallies: [], touches: 0, heat: 0, slow: 1, stop: 0, net: 0, netV: 0, netY: 1.9, pops: [], dust: [], marks: [], call: null, stat: [mkS(), mkS()], why: '', plan: {}, over: false, win: -1, wig: Math.random() * 9, style: Math.random() * 4 | 0, shake: 0, flash: 0, cheer: 0 };
    G.par = [0, 1].map(s => o.par[s] || K.AI[o.level]);
    for (const s of [0, 1]) ctl[s] = { ax: 0, ay: 0, fx: 0, fy: 0, ft: -9 };
    G.serve = Math.random() < .5 || !o.demo ? 0 : 1; startServe();
  }
  const mkS = () => ({ perf: 0, hits: 0, top: 0, fast: 0, kill: 0, blk: 0, dig: 0, wsum: 0, wn: 0 });
  const sf = s => s ? -1 : 1, uOf = (x, s) => -x * sf(s), xOf = (u, s) => -u * sf(s), mates = s => [G.P[s * 2], G.P[s * 2 + 1]];
  const human = s => G.o.who[s] === 'human', tight = () => human(0) && human(1) ? 1 / (1 + Math.max(0, G.rally - 2) * .16) : 1, wfac = s => human(s) ? G.lv.wf * tight() : 1;   // 2人対戦は、ラリーが長いほど「ちょうど」の幅がせまくなる（終わらなくなるのをふせぐ設定）
  const set = (p, a) => { p.act = a; p.at = 0; };
  function startServe() {
    const s = G.serve; G.ph = 'serve'; G.pt = 0; G.T = { s, n: 0, last: null, who: null }; G.rally = 0; G.touches = 0; G.plan = {}; G.B.on = false; G.B.wob = 0; G.B.hot = 0; G.B.tr = []; G.why = '';
    G.sp = G.P[G.srv[s]]; for (const p of G.P) { p.cont = null; p.sw = null; p.lock = 0; p.fc = 1; p.after = null; if (p.act !== 'air') set(p, 'ready'); }
    mates(1 - s).forEach((p, j) => p.role = j);
    const m = mates(s).find(p => p !== G.sp); m.role = 1; G.sp.role = 0;
  }
  // ボールの行き先（いまの速さのまま飛んだとき）
  function tAt(y, B) { B = B || G.B; const q = B.vy * B.vy + 2 * Gv * (B.y - y); return q < 0 ? null : (B.vy + Math.sqrt(q)) / Gv; }
  function path() {
    const B = G.B, tl = tAt(R), out = { tl, xl: B.x + B.vx * tl, net: false };
    if (B.x * B.vx < 0) { const tn = -B.x / B.vx; if (tn < tl) { const y = B.y + B.vy * tn - Gv * tn * tn / 2; out.yn = y; out.tn = tn; if (y < NET + R && y > NET - 1.05) { out.net = true; out.xl = -Math.sign(B.vx) * .3; } } }
    return out;
  }
  function meet(n) {           // さわる場所：高さ・x・あと何秒
    const B = G.B; let hs = n === 1 ? [2.12, .95, .45] : n === 2 ? [2.12, .95, .45] : [.95, .45];
    for (const y of hs) { const t = tAt(y); if (t !== null && t > -.02 && (B.vy > 0 || B.y > y - .05)) { const pk = B.y + B.vy * B.vy / (2 * Gv); if (y > 2 && pk < 2.3) continue; let x = B.x + B.vx * t; return { y, x, t }; } }
    return { y: Math.max(.2, B.y), x: B.x, t: 0 };
  }
  function hitPt() { const B = G.B, pk = B.y + (B.vy > 0 ? B.vy * B.vy / (2 * Gv) : 0), y = Math.min(K.HITY, pk - .03), t = tAt(y); return { y, t: t === null ? 0 : t, x: B.x + B.vx * (t || 0) }; }
  function pickWho(s) {
    const T = G.T, m = mates(s); if (T.n >= 3) return null; if (T.last !== null) return m.find(p => p.i !== T.last);
    const e = meet(0); let b = null, bc = 1e9; for (const p of m) { const c = Math.abs(e.x - p.x) / 5 + (p.y > 0 || p.lock > 0 ? .55 : 0) + (p.role ? .12 : 0); if (c < bc) { bc = c; b = p; } } return b;
  }
  function afterHit(s) {       // ボールの向きが変わった直後：だれの番かを決めなおす
    const e = path(), land = e.net ? s : (e.xl < 0 ? 0 : 1), T = G.T;
    if (land !== T.s) { const o = land; G.T = { s: o, n: 0, last: null, who: null }; const m = mates(1 - o).slice().sort((a, b) => uOf(a.x, a.s) - uOf(b.x, b.s)); m[0].role = 1; m[1].role = 0; }
    const w = pickWho(G.T.s); G.T.who = w ? w.i : null; G.T.t0 = G.t; G.plan = {}; for (const p of G.P) if (p.sw === null && p.act !== 'air') p.cont = null;
  }
  const outBy = () => { const B = G.B, t = tAt(R); return Math.abs(B.x + B.vx * t) - HALF; };   // このまま落ちると、線からどれだけ外か（m）
  const hs = s => human(s) ? G.lv.hs : 1;        // 人の側のばらつきの倍率（やさしいほど小さい）
  const spd = () => Math.hypot(G.B.vx, G.B.vy);
  function launch(tx, ty, apex) { const B = G.B, H = Math.max(apex, B.y + .12, ty + .12), vy = Math.sqrt(2 * Gv * (H - B.y)), t = (vy + Math.sqrt(2 * Gv * (H - ty))) / Gv; B.vx = (tx - B.x) / t; B.vy = vy; B.w = -B.vx * .5; B.wob = 0; B.hot = 0; }
  const gradeOf = (e, wf) => { e = Math.abs(e); return e < K.W[0] * wf ? 0 : e < K.W[1] * wf ? 1 : e < K.W[2] * wf ? 2 : 3; };
  const GN = ['ぴったり！', 'いいね', 'おしい', ''], GC = ['#ffd447', '#a9f0c2', '#ffffff', '#fff'];
  function pop(x, y, s, c, big) { if (!HEAD) G.pops.push({ x, y, s, c, t: 0, big }); }
  function dust(x, n, v) { if (HEAD) return; for (let i = 0; i < n; i++) G.dust.push({ x: x + (Math.random() - .5) * .3, y: .04, vx: (Math.random() - .5) * 2.4 + (v || 0), vy: Math.random() * .9, t: 0, l: .35 + Math.random() * .3 }); }
  function mark(x, z, l) { if (HEAD) return; G.marks.push({ x, z: z + (Math.random() - .5) * .25, l, a: .32, r: Math.random() }); if (G.marks.length > 70) G.marks.shift(); }

  function dirOf(p) {          // 指・キーの向き → a:前(+)後(-)  up:上
    const s = p.s; if (!human(s)) { const d = G.plan.dir || [0, 0]; return { a: d[0], up: d[1] }; }
    const c = ctl[s], fresh = G.t - c.ft < .6; const x = fresh && (c.fx || c.fy) ? c.fx : c.ax, y = fresh && (c.fx || c.fy) ? c.fy : c.ay; return { a: x * p.f, up: y };
  }
  const aimOf = d => d.up > .45 && d.up >= Math.abs(d.a) * .8 ? 'feint' : d.a > .35 ? 'deep' : d.a < -.35 || d.up < -.45 ? 'near' : 'mid';
  const AIMN = { feint: 'フェイント', deep: 'おくへ強打', near: '手前へ強打', mid: '強打' };

  // ---------- 押したとき（人もCPUも同じ入口） ----------
  function press(s) {
    const T = G.T, B = G.B;
    if (G.ph === 'serve') { if (G.serve !== s || G.pt < .15) return; const p = G.sp; G.ph = 'toss'; G.pt = 0; set(p, 'toss'); B.on = true; B.x = p.x + p.f * .32; B.y = 1.45; B.vx = p.f * .16; B.vy = Math.sqrt(2 * Gv * (3.35 - 1.45)); B.w = 1; G.plan = {}; snd('toss'); return; }
    if (G.ph === 'toss') { if (G.serve !== s || G.sp.cont) return; const p = G.sp, t = tAt(2.4); if (B.vy > 0 && t > .5) return; const e = -t; if (t > K.W[2] * wfac(s) + .12) { set(p, 'whiff'); p.lock = .2; pop(p.x, 2.7, 'はやい', '#fff'); return; } p.cont = { t: G.t + Math.max(t, .05), k: 'serve', g: gradeOf(e, wfac(s)) }; set(p, 'swing'); return; }
    if (G.ph !== 'rally') return;
    if (T.s !== s) {           // 相手の番：前の選手がブロックにとぶ
      if (T.n < 1) return; const p = mates(s).find(q => q.role === 1); if (p && p.y === 0 && p.lock <= 0 && p.act !== 'plant' && uOf(p.x, s) < 2.2) { set(p, 'plant'); p.air = 'block'; p.pd = .09; }
      return;
    }
    const p = T.who === null ? null : G.P[T.who]; if (!p || p.cont || p.lock > 0) return;
    if (T.n === 2) return pressSpike(p);
    tryTouch(p, T.n === 1 ? 'set' : 'dig');
  }
  function tryTouch(p, kind, help) {
    const s = p.s, wf = wfac(s); let e = meet(kind === 'set' ? 1 : 0), late1 = 0;
    if (kind === 'set' && !help && G.B.vy < 0 && G.B.y < 2.12 && G.B.y > 1.35) { const tl = tAt(2.12); if (tl !== null && tl < 0) { late1 = tl; e = { y: 2.1, x: G.B.x, t: 0 }; } }      // 少しおそいトス：いまの高さで、すぐさわる
    const over = e.y > 2, off = over ? .1 : .4, fast = spd() > 8.5, W3 = K.W[2] * wf + (fast ? .2 : 0);
    let rem = e.t; const dx = e.x - p.f * off - p.x; if (e.x * p.f > .25) return;
    if (rem > W3 + .02) { if (rem < .75) { set(p, 'whiff'); p.lock = .2; pop(p.x, 2.2, 'はやい', '#fff'); } return; }
    const d = Math.abs(dx), late = e.y < .9 && kind === 'dig' && !over; let g = Math.min(late1 ? 2 : 3, gradeOf(late1 || (fast ? rem * .6 : rem), wf)); if (late || help) g = 2;
    const ok = .5 + 4.2 * Math.max(rem, .04), dv = ok + 1.25;
    if (d > dv) { set(p, 'dive'); p.fc = Math.sign(dx) * p.f || 1; p.vx = Math.sign(dx) * 4.2; p.lock = .75; pop(p.x, 1.6, 'とどかない', '#fff'); return; }
    const dive = d > ok; if (dive) g = Math.max(1, Math.min(2, g + 1));
    p.cont = { t: G.t + (dive ? Math.max(rem, Math.min(.09, tAt(R) - .03)) : Math.max(rem, .02)), k: kind, g, dive, help, over: over && !dive, off };
    set(p, dive ? 'dive' : over ? 'set' : 'dig'); if (dive) { p.fc = Math.sign(dx) * p.f || 1; p.lock = .8; }
    p.tx = e.x - (dive ? p.f * p.fc * .95 : p.f * off);
  }
  function pressSpike(p) {
    const s = p.s, wf = wfac(s), h = hitPt();
    if (p.act === 'plant' && p.air === 'spike') return;
    if (p.y === 0 && p.act !== 'plant') {
      const tj = h.t - .36 - .13; if (h.t < .16 || h.y < 2.35) return tryTouch(p, 'free'); if (tj > .75) return;
      const hold = human(s) ? G.lv.hold : .06; set(p, 'plant'); p.air = 'spike'; p.pd = .13 + clamp(tj, 0, hold); p.je = tj; return;
    }
    if (p.y > 0 && p.sw === null) {
      let tb = null; for (let t = 0; t < .7; t += .01) { const y = G.B.y + G.B.vy * t - Gv * t * t / 2, j = p.y + p.vy * t - Gv * t * t / 2; if (j < 0) break; const X = Math.abs(G.B.x + G.B.vx * t - (p.x + p.vx * t) - p.f * .25); if (y <= REACH + j + .04 && y > REACH + j - .75 && X < .85) { tb = t; break; } }
      const lead = .085; p.sw = G.t; if (tb === null || tb - lead > K.W[2] * wf) { p.lock = .3; pop(p.x, p.y + 2.5, tb === null ? 'からぶり' : 'はやい', '#fff'); snd('whoosh'); return; }
      p.cont = { t: G.t + Math.max(lead, tb), k: 'spike', g: gradeOf(lead - tb, wf) }; snd('whoosh');
    }
  }

  // ---------- ボールにさわった ----------
  function contact(p) {
    const c = p.cont, B = G.B, T = G.T, s = p.s, g = Math.min(2, c.g), st = G.stat[s]; p.cont = null; G.lts = s; st.hits++; G.touches++; if (g === 0) st.perf++;
    p.ikw = 1; p.ikx = B.x; p.iky = B.y; p.last = G.t;
    if (c.k === 'serve') {
      const a = aimOf(dirOf(p)), u = a === 'deep' ? 7.9 : a === 'near' || a === 'feint' ? 4.0 : 6.3; launch(xOf(u + gauss() * [.3, .6, 1][g] * hs(s), 1 - s), R, [3.55, 4.2, 5.1][g] + (a === 'near' ? .35 : 0));
      if (g === 0) { B.wob = K.WOB; B.tw = Math.random() * TAU; B.w = 0; } G.ph = 'rally'; G.T.n = 3; G.T.last = p.i; if (human(s) || g === 0) pop(p.x, 2.9, g === 0 ? 'ゆれるサーブ！' : GN[g], GC[g], g === 0); snd(g === 0 ? 'hit2' : 'hit'); G.B.hot = g === 0 ? .5 : 0; afterHit(s); p.role = 0; return;
    }
    if (c.k === 'spike') return spike(p, g);
    const fast = spd() > 8.5; T.n++; T.last = p.i; const dv = (c.dive ? 1.7 : 1) * (c.help ? G.lv.hd : 1);
    if (c.k === 'dig') {
      if (fast) st.dig++; const sg = [.22, .55, 1.05][g] * dv * (fast ? K.FS : 1) * hs(s); let u = 1.75 + gauss() * sg; if (u < .5 && Math.random() < .6) u = .7;
      launch(xOf(u, s), 2.12, [4.5, 4.3, 3.9][g] + gauss() * .15 * (g + 1) + (c.dive ? .5 : 0)); snd(fast ? 'dig2' : 'dig');
      if (fast && !HEAD) { G.cheer = Math.min(1, G.cheer + .3); G.shake = .3; }
    } else if (c.k === 'set') {
      const q = aimOf(dirOf(p)) === 'deep' && g < 2, sg = [.08, .24, .5][g] * dv * hs(s); let u = clamp(1.15 + gauss() * sg, .55, 4); launch(xOf(u, s), K.HITY, (q ? 3.75 : [4.75, 4.6, 4.3][g]) + gauss() * .08 * g); G.quick = q; snd('set');
      const h = mates(s).find(m => m !== p); if (Math.abs(p.x - p.f * 0) > 4.5) launch(xOf(clamp(uOf(p.x, s) * .35, 1.1, 3), s), K.HITY, 5.3); h.role = 1;
    } else { launch(xOf(6.4 + gauss() * [.6, 1.1, 1.9][g], 1 - s), R, 4.6); snd('set'); }
    pop(p.x, Math.max(B.y + .55, p.y + 2.45), c.dive ? 'とびついた！' : GN[g], GC[g], g === 0 || c.dive); if (c.dive) G.cheer = 1;
    afterHit(s);
  }
  function spike(p, g) {
    const B = G.B, s = p.s, st = G.stat[s], h = B.y, d = Math.max(.15, uOf(B.x, s)), aim = aimOf(dirOf(p)); G.T.n = 3; G.T.last = p.i; p.aim = aim;
    let v = K.SPK[g] * G.lv.sk, w = win(h, v, d, NET, HALF); const w0 = w; st.top = Math.max(st.top, h); st.wsum += w0.w; st.wn++;
    if (aim === 'feint' || w.w < K.WMIN) {
      const u = aim === 'feint' ? 2.7 + gauss() * [.25, .5, .9][g] : 6 + gauss() * [.8, 1.2, 1.8][g]; launch(xOf(u, 1 - s), R, aim === 'feint' ? Math.max(h + .25, 3.4) : Math.max(h + .5, 3.7)); v = spd(); snd('set');
    } else {
      const f = aim === 'deep' ? .84 : aim === 'near' ? .2 : .5, a = w.lo + f * (w.hi - w.lo) + gauss() * K.SIG[g] * hs(s); B.vx = p.f * v * Math.cos(a * D2); B.vy = v * Math.sin(a * D2); B.w = p.f * -34; B.hot = 1; B.wob = 0; st.fast = Math.max(st.fast, v);
      snd('spike'); if (!HEAD) { G.stop = .055; G.shake = RM ? .15 : .8; G.flash = 1; G.cheer = Math.min(1, G.cheer + .25); }
    }
    G.call = { t: 0, h, w: w0.w, v, s, x: B.x, aim, g }; pop(B.x, h + .5, aim === 'feint' ? 'フェイント！' : w0.w < K.WMIN ? 'ひくい！' : GN[g], aim === 'feint' ? '#9fe8ff' : GC[g], true);
    afterHit(s); if (human(1 - s) && B.hot && !RM) G.slowT = .3;
  }

  // ---------- CPU ----------
  function ai(s, dt) {
    const T = G.T, A = G.par[s], pl = G.plan, B = G.B, j = k => (pl[k] === undefined ? (pl[k] = gauss()) : pl[k]);
    if (G.ph === 'serve') { if (G.serve === s && G.pt > .9) { press(s); } return; }
    if (G.ph === 'toss') { if (G.serve !== s) return; const t = tAt(2.4); if (!pl.dir) { const r = Math.random(); pl.dir = r < .35 ? [1, 0] : r < .5 ? [-1, 0] : [0, 0]; } if (B.vy < 0 && t < j('a') * A.sg + .02) press(s); return; }
    if (G.ph !== 'rally') return;
    if (T.s !== s) {           // 守り：相手が打つ高さを見て、ブロックにとぶか決める
      if (T.n === 2 && B.hot === 0) { const key = 'blk' + s; const h = hitPt(), op = T.who === null ? null : G.P[T.who]; if (pl[key] === undefined) { const sty = s === 1 && !G.o.demo && G.style === 1 ? .2 : 0; pl[key] = op && uOf(h.x, T.s) < 2.1 && Math.random() < clamp((A.blk + sty) * (G.quick ? .5 : 1), 0, .97) ? 1 : 0; pl[key + 't'] = gauss() * A.sg * .9 + (G.quick ? .06 : 0); } if (pl[key] === 1 && h.t < .36 + .08 - pl[key + 't'] && op && (op.act === 'plant' || op.y > 0)) { pl[key] = 2; press(s); } }
      return;
    }
    const p = T.who === null ? null : G.P[T.who]; if (!p || p.cont || p.lock > 0) return; if (G.t - T.t0 < A.re * (B.hot ? A.hr : 1)) return;
    if (T.n === 2) {
      const h = hitPt(), tj = h.t - .49; if (!pl.dir) pl.dir = [0, 0];
      if (p.y === 0 && p.act !== 'plant') { if (tj < j('a') * A.sg * .8 && tj < .3) press(s); }
      else if (p.y > 0 && p.sw === null) { const t = bestT(p); if (t !== null && t - .085 < Math.max(-.07, j('b') * A.sg * .7)) { chooseAim(p, A); press(s); } }
      return;
    }
    if (T.n === 1 && !pl.dir) pl.dir = Math.random() < A.quick ? [1, 0] : [0, 0];
    if (T.n === 0 && outBy() > .12 + j('o') * A.sg * 3) return;       // アウトになりそうなら、さわらない
    if (human(s)) { if (pl.due === undefined) pl.due = G.t + meet(T.n).t; if (G.t > pl.due + j('a') * A.sg - .01) press(s); return; }      // 自動プレイは、早すぎ・おそすぎの両方をまねる
    const e = meet(T.n); if (e.t < Math.abs(j('a')) * A.sg + .015) press(s);
  }
  function bot(s, dt) {         // 人のかわりに押す「自動プレイ」（たしかめ用）：人と同じ入口・同じ判定で動く
    const c = ctl[s], T = G.T, A = G.par[s]; ai(s, dt); const d = G.plan.dir; if (d) { c.fx = d[0] * sf(s); c.fy = d[1]; c.ft = G.t; } c.ax = 0;
    if (G.lv.as < 1 && G.ph === 'rally' && T.s === s && T.who !== null && T.n < 2 && G.t - T.t0 > A.re) { const p = G.P[T.who], e = meet(T.n), dx = e.x - p.f * (e.y > 2 ? .1 : .4) - p.x; if (Math.abs(dx) > .22) c.ax = clamp(dx * 2.5, -1, 1); }
  }
  function bestT(p) { for (let t = 0; t < .6; t += .01) { const y = G.B.y + G.B.vy * t - Gv * t * t / 2, q = p.y + p.vy * t - Gv * t * t / 2; if (q < 0) return null; if (y <= REACH + q + .04) return t; } return null; }
  function chooseAim(p, A) {   // 相手のブロックと、うしろの選手の位置を見て、コースを決める
    const o = mates(1 - p.s), bl = o.find(q => q.y > .1 || q.act === 'plant'), df = o.find(q => q !== bl && q.role === 0) || o[0], du = uOf(df.x, df.s); let r = Math.random(), a;
    const sty = p.s === 1 && !G.o.demo ? G.style : -1;
    if (r > A.smart) a = ['mid', 'mid', 'deep', 'near', 'feint'][Math.random() * 5 | 0];
    else if (bl) a = du > 5 && Math.random() < .5 ? 'feint' : 'deep'; else a = [['near', 4], ['mid', 6], ['deep', 8], ['feint', 2.7]].map(q => [q[0], Math.abs(q[1] - du) + Math.random() * 1.6]).sort((x, y) => y[1] - x[1])[0][0];
    if (sty === 2 && Math.random() < .3) a = 'feint'; if (sty === 0 && Math.random() < .3) a = 'mid';
    G.plan.dir = { feint: [0, 1], deep: [1, 0], near: [-1, 0], mid: [0, 0] }[a];
  }

  // ---------- 動く場所 ----------
  function move(p, dt) {
    const s = p.s, T = G.T, c = ctl[s], A = G.par[s], own = T.s === s, hu = human(s); let x = null, sp = hu ? 5.2 : A.run, manual = false, assist = 1;
    if (G.ph === 'serve' || G.ph === 'toss') { x = p === G.sp ? xOf(9.45, s) : s === G.serve ? xOf(2.6, s) : xOf(p.role ? 2.7 : 6.3, s); sp = 4.4; }
    else if (G.ph === 'rally') {
      if (own && T.who === p.i && T.n < 2) { const e = meet(T.n), over = e.y > 2; x = e.x - p.f * (over ? .1 : .4); x = p.f * Math.min(p.f * x, -.35); if (!hu && G.t - T.t0 < A.re * (G.B.hot ? A.hr : 1)) x = p.x; if (hu) { manual = true; assist = G.lv.as; } }
      else if (own && T.who === p.i) {       // 助走
        const h = hitPt(), tx = h.x - p.f * (.25 + .45), tj = h.t - .49, dd = (tx - p.x) * p.f;
        if (h.y < 2.35) { const e = meet(2); x = e.x - p.f * .4; } else if (dd > .12) { const need = dd / 4.7 + .02; x = tj <= need ? tx : p.x; if (tj > need && uOf(p.x, s) > uOf(tx, s) + 3.2) x = tx - p.f * 2.6; sp = 6.2; } else x = tj < .25 ? tx : Math.min(0, dd) < -.1 ? tx - p.f * .9 : p.x;
      } else if (own) x = T.n === 0 ? xOf(1.75, s) : T.n === 1 ? xOf(4.1, s) : xOf(3.0, s);
      else if (p.role) x = xOf(T.n < 1 ? 1.1 : .46, s);
      else {                                 // 後ろの守り：入る窓から、落ちそうな所のまん中へ
        let u = 5.7; if (T.n === 2) { const h = hitPt(), d = Math.max(.2, uOf(h.x, T.s)), w = win(h.y, K.SPK[1] * G.lv.sk, d, NET, HALF); if (w.w > 1) { const a = shot(h.y, K.SPK[1] * G.lv.sk, d, w.lo, NET, HALF).X, b = shot(h.y, K.SPK[1] * G.lv.sk, d, w.hi, NET, HALF).X; u = clamp(lerp(a, b, .46) - .4, 3.6, 6.3); } }
        x = xOf(u, s); if (hu) { manual = true; assist = 1; }
      }
    } else { x = p.x; }
    let w = x === null ? 0 : clamp((x - p.x) * 7, -sp, sp);
    if (manual) { const ax = Math.abs(c.ax) > .15 ? clamp(c.ax * 1.3, -1, 1) : 0; if (ax) w = ax * 5.4; else w *= assist; if (hu && !ax && assist < 1 && Math.abs(x - p.x) < G.lv.near) w = clamp((x - p.x) * 7, -sp, sp); }
    if (G.ph !== 'serve' && G.ph !== 'toss') { const lim = p.x + w * .05; if (lim * p.f > -.32 && w * p.f > 0) w = 0; }
    p.want = w;
  }

  // ---------- 1こま ----------
  function step(dt) {
    G.t += dt; G.pt += dt; const B = G.B;
    if (!G.over) for (const s of [0, 1]) if (!human(s)) ai(s, dt); else if (G.o.bot) bot(s, dt);
    for (const p of G.P) {
      p.at += dt; if (p.lock > 0) p.lock -= dt; move(p, dt);
      if (p.y > 0 || p.vy > 0) {
        p.vy -= Gv * dt; p.y += p.vy * dt; p.x += p.vx * dt; if (p.x * p.f > -.3) p.x = -.3 * p.f;
        if (p.y <= 0) { p.y = 0; p.vy = 0; if (p.act === 'air') { set(p, 'land'); p.lock = Math.max(p.lock, .16); p.sw = null; if (p.cont && p.cont.k === 'spike') p.cont = null; dust(p.x, 7, p.vx * .3); mark(p.x + .1, p.z, .22); snd('land'); } }
      } else {
        const st = p.act;
        if (st === 'plant') { p.vx *= Math.exp(-dt * 16); if (p.at >= p.pd) { const blk = p.air === 'block'; set(p, 'air'); p.y = .001; p.vy = blk ? K.JB : K.JS; p.vx = blk ? 0 : p.f * 1.15; p.sw = null; dust(p.x, 5); mark(p.x, p.z, .3); snd('squeak'); } }
        else if (st === 'dive') { p.vx *= Math.exp(-dt * 4); p.x += p.vx * dt; if (p.at > .85) { set(p, 'ready'); p.fc = 1; } }
        else {
          if (st === 'land' && p.at > .42 || st === 'whiff' && p.at > .3 || st === 'swing' && !p.cont && p.at > .55 || (st === 'dig' || st === 'set') && !p.cont && p.at > .34) set(p, 'ready');
          let w = p.want; if (st === 'land') w *= p.at < .14 ? 0 : .6; if (p.cont && p.cont.k !== 'serve') w = clamp((p.tx - p.x) * 12, -6, 6); else if (st === 'dig' || st === 'set') w *= .25; if (st === 'swing' || st === 'toss') w = 0;
          if (p.after && p.act === 'ready' && G.ph !== 'rally') { set(p, p.after); p.after = null; }
          const ac = 26 * dt, dv = w - p.vx; if (Math.abs(dv) > 3.6 && Math.abs(p.vx) > 2 && !HEAD && Math.random() < dt * 14) { mark(p.x, p.z, .25); snd('squeak'); } p.vx += clamp(dv, -ac, ac); if (Math.abs(p.vx) < .02) p.vx = 0;
          p.x += p.vx * dt; const pu = uOf(p.x, s2(p)); if (pu < .32 && G.ph === 'rally') { p.x = xOf(.32, p.s); } if (pu > 11.2) { p.x = xOf(11.2, p.s); p.vx = 0; }
          if (G.ph === 'rally' && st === 'ready') p.fc = Math.abs(p.vx) > 3.4 && p.vx * p.f < 0 && G.T.who === p.i && G.T.s === p.s ? -1 : 1;
        }
        if (p.act === 'dive' && p.cont) p.x += clamp((p.tx - p.x) * 14, -7.5, 7.5) * dt;
      }
      if (p.ikw > 0) p.ikw = Math.max(0, p.ikw - dt / .14);
      if (!HEAD) pose(p, dt);
    }
    // おしおくれでも、正しい場所にいれば、うでに当たって「おしい」で上がる（はんいと、ばらつきは、むずかしさで変わる）
    if (G.ph === 'rally' && human(G.T.s) && G.T.n < 2 && G.T.who !== null && B.vy < 0 && B.y < .62) { const p = G.P[G.T.who]; if (!p.cont && p.lock <= 0 && p.act !== 'dive' && Math.abs(B.x - p.x - p.f * .3) < G.lv.help * (tight() < .5 ? 0 : tight()) && outBy() < .1) tryTouch(p, G.T.n ? 'set' : 'dig', true); }
    // ボール
    if (G.ph === 'serve') { const p = G.sp; B.x = p.x + p.f * .42; B.y = 1.12 + .02 * Math.sin(G.t * 3); B.vx = B.vy = 0; B.rot += dt; }
    else {
      const x0 = B.x; if (B.wob) { B.tw += dt * TAU / 1.05; B.vx += Math.sin(B.tw) * B.wob * dt; B.vy += Math.cos(B.tw * 1.3) * B.wob * .35 * dt; }
      B.vy -= Gv * dt; B.x += B.vx * dt; B.y += B.vy * dt - Gv * dt * dt / 2 + Gv * dt * dt; B.rot += B.w * dt;
      for (const p of G.P) if (p.cont && G.t >= p.cont.t) { if (G.ph === 'rally' && G.T.s !== p.s && p.cont.k !== 'serve') { p.cont = null; continue; } contact(p); break; }
      if (G.ph === 'toss' && B.y < 1.3 && B.vy < 0) { G.ph = 'serve'; G.pt = 0; set(G.sp, 'ready'); B.on = false; }
      if (G.ph === 'rally') { blockChk(); if (x0 * B.x <= 0 && x0 !== B.x) cross(x0); }
      else if (x0 * B.x < 0 && B.y < NET && B.y > NET - 1) { B.x = x0; B.vx *= -.2; }
      if (B.y <= R) { B.y = R; if (G.ph === 'rally') endRally(); if (B.vy < 0) { if (B.vy < -1.2) { snd('bounce'); dust(B.x, 4); } B.vy *= -.58; B.vx *= .72; B.w = -B.vx * 6; } }
      if (!HEAD) { B.tr.push(B.x, B.y); if (B.tr.length > 44) B.tr.splice(0, 2); }
    }
    G.netV += (-G.net * 260 - G.netV * 4.2) * dt; G.net += G.netV * dt;
    if (G.ph === 'dead' && G.pt > (HEAD ? .1 : 1.9)) { if (Math.max(...G.sc) >= G.o.pts && (G.o.pts < 15 || Math.abs(G.sc[0] - G.sc[1]) >= 2)) { G.over = true; G.win = G.sc[0] > G.sc[1] ? 0 : 1; G.ph = 'over'; G.pt = 0; } else startServe(); }
    if (HEAD) return;
    if (G.call) { G.call.t += dt; if (G.call.t > 2.6) G.call = null; }
    G.pops = G.pops.filter(q => (q.t += dt) < 1); G.dust = G.dust.filter(q => { q.t += dt; q.x += q.vx * dt; q.y += q.vy * dt; q.vy -= 2.4 * dt; q.vx *= .97; return q.t < q.l; });
    const h = clamp((G.rally - 2) / 9, 0, 1); G.heat += (h - G.heat) * dt * 1.6; G.cheer *= Math.exp(-dt * .9); for (const m of G.marks) m.a *= Math.exp(-dt * .035);
  }
  const s2 = p => p.s;
  function cross(x0) {
    const B = G.B; if (B.y > NET + R * .6) { G.rally++; if (B.y < NET + R * 1.6) { G.netV += Math.sign(B.vx) * 2.2; B.vx *= .55; afterHit(G.T.last === null ? G.T.s : G.T.last >> 1); if (!HEAD) snd('net'); } if (!HEAD && G.rally === 8) { pop(0, 3.6, 'ロングラリー！', '#ffd447', true); G.cheer = 1; } return; }
    if (B.y < NET - 1.02) return; G.netV += Math.sign(B.vx) * Math.min(9, Math.abs(B.vx) * .55); G.netY = B.y; B.x = x0; B.vx *= -.14; B.vy *= .3; B.w *= .3; B.hot = 0; B.wob = 0; snd('net'); G.why = 'net'; const s = B.x < 0 ? 0 : 1; if (G.T.s !== s) { G.T = { s, n: 3, last: G.T.last, who: null }; } afterHit(s);
  }
  function blockChk() {
    const B = G.B; for (const p of G.P) if (p.act === 'air' && p.air === 'block' && !p.bk) {
      const u = uOf(B.x, p.s); if (B.vx * p.f > 0 || u < -.06 || u > .5) continue; const top = REACH + p.y + .1, d = top - B.y; if (d < 0 || d > .8) continue; p.bk = true; if (Math.random() > K.COV) continue;
      p.ikw = 1; p.ikx = B.x; p.iky = B.y; G.touches++; B.wob = 0;
      if (d > .16 && B.hot) { B.vx = p.f * Math.abs(B.vx) * .33; B.vy = -1.2 + Math.random() * 2.6; G.stat[p.s].blk++; pop(B.x, B.y + .4, 'ブロック！', '#ffd447', true); if (!HEAD) { G.stop = .05; G.shake = .7; G.cheer = 1; } snd('block'); G.T = { s: 1 - p.s, n: 0, last: null, who: null }; G.lts = p.s; }
      else { B.vx *= .3; B.vy = 4 + Math.random() * 1.4; pop(B.x, B.y + .4, 'ワンタッチ', '#d7f7ff'); snd('dig'); G.T = { s: p.s, n: 0, last: null, who: null }; G.lts = p.s; }
      B.hot = 0; B.w *= -.3; G.rally += 0; afterHit(p.s); return;
    }
    for (const p of G.P) if (p.bk && p.y === 0) p.bk = false;
  }
  function endRally() {
    const B = G.B, land = B.x < 0 ? 0 : 1, inn = Math.abs(B.x) <= HALF + .02; const lt = G.lts; let w, why;
    if (inn) { w = 1 - land; why = G.why === 'net' && land === lt ? 'ネットに かかった' : lt === w ? 'コートに 入った！' : 'つながらなかった'; } else { w = 1 - lt; why = 'アウト'; }
    G.sc[w]++; G.rallies.push(G.rally); G.best = Math.max(G.best, G.rally); if (inn && lt === w) G.stat[w].kill++; G.ph = 'dead'; G.pt = 0; G.why = why; G.wside = w; G.T.who = null;
    if (w !== G.serve) { G.serve = w; G.srv[w] = w * 2 + (G.srv[w] % 2 ? 0 : 1); }
    for (const p of G.P) { p.cont = null; p.fc = 1; if (p.y === 0 && p.act !== 'dive') set(p, p.s === w ? 'joy' : 'sad'); else p.after = p.s === w ? 'joy' : 'sad'; }
    G.cheer = 1; B.hot = 0; B.wob = 0; snd('whistle'); if (G.rally >= 6) snd('crowd');
  }

  // ---------- 体の動き（関節の角度を、ばねで なめらかに追いかける） ----------
  const T0 = {};
  function pose(p, dt) {
    const o = Object.assign(T0, BASE), a = p.act, t = p.at, m = Math.abs(p.vx), dir = Math.sign(p.vx * p.f * p.fc) || 1; let w = 9 * TAU / 6, wl = 60, z = .72, foot = false;
    const own = G.T.s === p.s, meUp = G.T.who === p.i && own, B = G.B; w = 13;
    const cyc = (amp) => {
      const L = 1.2 + .27 * m, st = .42, S = L * st, k = Math.min(1, m / 1.1); p.ph = (p.ph + m * dt / L) % 1; foot = m > .35;
      const ft = f => { if (f < st) { const u = f / st; return [S * (.5 - u), 0, u > .65 ? (u - .65) * 120 : u < .2 ? -14 * (1 - u * 5) : 0]; } const u = (f - st) / (1 - st); return [S * (-.5 + ez(u)), .34 * Math.sin(Math.PI * Math.pow(u, .8)) * Math.min(1, m / 3.4), 62 * Math.sin(Math.PI * Math.min(1, u * 1.35)) * (u < .74 ? 1 : 0)]; };
      const n = ft(p.ph), f = ft((p.ph + .5) % 1), s = Math.sin(p.ph * TAU + .5); o.nx = lerp(o.nx, n[0] * dir, k); o.ny = n[1] * k; o.np = n[2] * k; o.fx = lerp(o.fx, f[0] * dir, k); o.fy = f[1] * k; o.fp = f[2] * k;
      o.hy = lerp(o.hy, .92 + .035 * Math.cos(p.ph * 2 * TAU), k); o.t1 += m * 2.4 * dir * k; o.t2 += m * 1.6 * dir * k; if (amp) { o.sN = lerp(o.sN, 8 - s * 52 * amp, k); o.eN = lerp(o.eN, 82, k); o.sF = lerp(o.sF, 8 + s * 52 * amp, k); o.eF = lerp(o.eF, 82, k); }
    };
    if (a === 'ready') {
      const br = Math.sin(G.t * 3.1 + p.seed) * .5 + .5;
      if (G.ph === 'serve' && p === G.sp) { o.sN = 58; o.eN = 34; o.sF = 48; o.eF = 40; o.hy = .95 + br * .01; o.hd = 4; if (m > .35) cyc(0); }
      else if (!own && p.role && G.ph === 'rally') { o.hy = .9 + br * .02; o.sN = 95; o.eN = 88; o.sF = 100; o.eF = 84; o.hd = -8; o.t1 = 8; if (m > .35) cyc(.3); }
      else { const low = own ? (meUp && G.T.n === 0 ? 1 : .35) : 1; o.hy = .95 - .15 * low + br * .025; o.t1 = 8 + 15 * low; o.t2 = 12 + 18 * low; o.hd = -12 * low; o.sN = 34; o.eN = 52; o.sF = 40; o.eF = 48; o.nx = -.2 - .08 * low; o.fx = .2 + .1 * low; if (m > .35) cyc(m > 2.2 ? 1 : .35); }
      if (meUp && !p.cont && m < 3 && G.ph === 'rally' && G.T.n < 2) { const e = meet(G.T.n); if (e.t < .42) { const k = ez((.42 - e.t) / .25); if (e.y > 2) { o.sN = lerp(o.sN, 138, k); o.eN = lerp(o.eN, 70, k); o.sF = lerp(o.sF, 146, k); o.eF = lerp(o.eF, 66, k); o.hd = -26 * k; } else { o.sN = lerp(o.sN, 50, k); o.eN = lerp(o.eN, 6, k); o.sF = lerp(o.sF, 52, k); o.eF = lerp(o.eF, 6, k); } } }
      if (own && G.T.n === 2 && meUp) o.hd = -22;
    } else if (a === 'plant') {      // 助走の「ため」：しずんで、うでを後ろへ
      const k = p.air === 'spike' ? 1 : .6; o.hy = lerp(.95, .66, k); o.hx = -.06 * k; o.t1 = 30 * k; o.t2 = 34 * k; o.hd = -34 * k; o.sN = p.air === 'spike' ? -82 : 80; o.eN = p.air === 'spike' ? 8 : 90; o.sF = p.air === 'spike' ? -70 : 84; o.eF = p.air === 'spike' ? 10 : 88; o.nx = -.1; o.fx = .27; w = 24;
    } else if (a === 'air') {
      const down = p.vy < 0 && p.y < .3;
      if (p.air === 'block') { o.hy = 1.03; o.t1 = 1; o.t2 = 5; o.hd = -8; o.sN = 168; o.eN = 6; o.sF = 172; o.eF = 6; o.nx = -.05; o.ny = .05; o.np = 45; o.fx = .06; o.fy = .05; o.fp = 45; w = 24; if (p.vy < -1.4) { o.sN = 120; o.sF = 126; o.eN = o.eF = 50; } }
      else if (p.sw === null) {      // 空中で反る：ひざを後ろへ、ひじを高く
        const k = ez(t / .22); o.hy = 1.03; o.hx = .05 * k; o.t1 = 6 - 14 * k; o.t2 = 8 - 36 * k; o.hd = -8; o.sN = 206; o.eN = 104; const an = Math.atan2(p.fs * p.f * (B.x - p.x), -(B.y - p.y - 1.55)) / D2; o.sF = clamp(an < 0 ? an + 360 : an, 120, 182); o.eF = 6; o.nx = -.46 * k; o.ny = .04 + .40 * k; o.np = 70; o.fx = -.30 * k + .08; o.fy = .03 + .24 * k; o.fp = 62; w = t < .16 ? 19 : 24;
      } else { const u = (G.t - p.sw) / .1; if (u < 1) { o.hy = 1.03; o.t1 = 9; o.t2 = 12; o.hd = 0; o.sN = 170; o.eN = 4; o.sF = 52; o.eF = 88; o.nx = .1; o.ny = .1; o.np = 40; o.fx = .16; o.fy = .1; o.fp = 40; w = 34; } else { o.hy = 1.0; o.t1 = 16; o.t2 = 30; o.hd = 4; o.sN = 24; o.eN = 22; o.sF = -26; o.eF = 58; o.nx = .02; o.ny = .06; o.np = 34; o.fx = .2; o.fy = .1; o.fp = 24; w = 19; } }
      if (down) { o.ny = 0; o.fy = 0; o.np = 24; o.fp = 24; o.nx = -.1; o.fx = .14; o.hy = .98; }
    } else if (a === 'land') { const k = t < .15 ? 1 : 1 - ez((t - .15) / .26); o.hy = .95 - .34 * k; o.hx = -.05 * k; o.t1 = 8 + 26 * k; o.t2 = 10 + 24 * k; o.hd = -14 * k; o.sN = 30 + 14 * k; o.eN = 40; o.sF = 34 + 24 * k; o.eF = 36; o.nx = -.14; o.fx = .2; w = t < .15 ? 19 : 11; z = .6; if (t > .2 && m > .5) cyc(.7); }
    else if (a === 'dig') { const h = p.cont ? 0 : 1; o.hy = lerp(.72, .84, h); o.t1 = 28 - 8 * h; o.t2 = 36 - 10 * h; o.hd = -26; o.sN = 56 + 22 * h; o.eN = 2; o.sF = 59 + 22 * h; o.eF = 2; o.nx = -.3; o.fx = .28; w = 20; if (m > 1.2) { cyc(0); o.hy = .8; } }
    else if (a === 'set') { const h = p.cont ? 0 : 1; o.hy = lerp(.86, 1.0, h); o.t1 = 2; o.t2 = 2 - 3 * h; o.hd = -28; o.sN = 140 + 28 * h; o.eN = 74 - 66 * h; o.sF = 146 + 26 * h; o.eF = 70 - 62 * h; o.np = o.fp = 24 * h; o.nx = -.14; o.fx = .2; w = 20; if (m > 1.2) cyc(0); }
    else if (a === 'dive') { const up = ez((t - .5) / .3); o.hy = lerp(.36, .85, up); o.t1 = lerp(74, 20, up); o.t2 = lerp(80, 24, up); o.hd = -40 * (1 - up); o.sN = lerp(100, 40, up); o.eN = 4 + 40 * up; o.sF = lerp(104, 44, up); o.eF = 4 + 40 * up; o.nx = lerp(-.86, -.2, up); o.ny = .1 * (1 - up); o.np = 70 * (1 - up); o.fx = lerp(-.7, .2, up); o.fy = .26 * (1 - up); o.fp = 60 * (1 - up); w = up ? 14 : 32; wl = 30; if (t > .16 && t < .5 && Math.random() < dt * 24) dust(p.x + p.f * p.fc * .4, 1); }
    else if (a === 'toss') { o.hy = .93; o.t1 = -4; o.t2 = -14; o.hd = -24; o.sF = t < .4 ? 150 : 165; o.eF = 6; o.sN = t < .3 ? 60 : 204; o.eN = t < .3 ? 50 : 100; o.nx = -.2; o.fx = .22; w = 12; }
    else if (a === 'swing') { o.hy = 1.0; o.t1 = 8; o.t2 = 16; o.nx = -.24; o.fx = .24; o.np = 30; if (p.cont) { o.sN = 180; o.eN = 40; o.sF = 90; o.eF = 60; o.t2 = -4; w = 20; } else { o.sN = 40; o.eN = 16; o.sF = -10; o.eF = 60; w = 18; o.t2 = 22; } }
    else if (a === 'whiff') { o.hy = .9; o.t1 = 16; o.t2 = 22; o.sN = 90; o.eN = 10; o.sF = 94; o.eF = 12; w = 20; }
    else if (a === 'joy') { const j = Math.abs(Math.sin((t + p.seed * .1) * 6.4)), g = Math.sin((t + p.seed * .1) * 6.4) > 0; o.hy = .84 + .16 * j; o.sN = g ? 176 : 120; o.eN = g ? 8 : 96; o.sF = g ? 130 : 172; o.eF = g ? 90 : 10; o.t1 = -3; o.t2 = -8; o.hd = -12; o.ny = o.fy = .16 * j; o.np = o.fp = 40 * j; w = 17; }
    else if (a === 'sad') { o.hy = .84; o.t1 = 26; o.t2 = 40; o.hd = 24; o.sN = 22; o.eN = 24; o.sF = 26; o.eF = 22; o.nx = -.15; o.fx = .2; w = 6; }
    const q = p.q, v = p.qv, kf = 1 - Math.exp(-dt * 46);
    for (const k of KEYS) { const leg = k === 'nx' || k === 'ny' || k === 'np' || k === 'fx' || k === 'fy' || k === 'fp'; if (leg && foot) { const n = q[k] + (o[k] - q[k]) * kf; v[k] = 0; q[k] = n; continue; } const W = leg && p.y === 0 ? Math.min(wl, w * 1.5) : w; v[k] += (W * W * (o[k] - q[k]) - 2 * z * W * v[k]) * dt; q[k] += v[k] * dt; }
    if (p.y === 0) { q.ny = Math.max(0, q.ny); q.fy = Math.max(0, q.fy); }
    p.fs += (p.fc - p.fs) * (1 - Math.exp(-dt * (p.act === 'dive' ? 45 : 20))); const tv = -p.vx * p.f * p.fc * 5 - p.vy * 9 * (p.y > 0 ? 1 : 0); p.hairV += ((clamp(tv, -45, 60) - p.hair) * 150 - p.hairV * 11) * dt; p.hair += p.hairV * dt;
  }
  const V = (a, l) => [Math.sin(a * D2) * l, Math.cos(a * D2) * l];
  function ik(dx, dy, a, b) { const d = clamp(Math.hypot(dx, dy), Math.abs(a - b) + .02, a + b - .004), e = Math.PI - Math.acos(clamp((a * a + b * b - d * d) / (2 * a * b), -1, 1)); return { th: Math.atan2(dx, -dy), e, d }; }
  function joints(p) {
    const q = p.q, hip = [q.hx, p.y + q.hy], w1 = V(q.t1, LEN.w1), wa = [hip[0] + w1[0], hip[1] + w1[1]], w2 = V(q.t2, LEN.w2), ch = [wa[0] + w2[0], wa[1] + w2[1]];
    const ha = q.t2 * .5 + q.hd, h = V(ha, LEN.hd), hd = [ch[0] + h[0] + .02, ch[1] + h[1]], J = { hip, wa, ch, hd, ha };
    for (const [n, ox, oy] of [['N', -.015, -.035], ['F', .035, -.02]]) {
      const sh = [ch[0] + ox, ch[1] + oy]; let s = q['s' + n], e = q['e' + n]; const lu = LEN.ua, lf = LEN.fa;
      let kw = p.ikw, tx = p.ikx, ty = p.iky; const c = p.cont; if (c) { const lead = c.k === 'spike' || c.k === 'serve' ? .05 : .11, u = 1 - (c.t - G.t) / lead; if (u > kw) { kw = ez(u); tx = G.B.x; ty = G.B.y; } }
      if (kw > 0 && !(n === 'F' && (p.act === 'air' && p.air === 'spike' || p.act === 'swing'))) { const X = (tx - p.x) * p.f / (Math.abs(p.fs) < .3 ? .3 * Math.sign(p.fs || 1) : p.fs), hit = p.act === 'air' || p.act === 'swing', r = ik(X - sh[0] + (hit ? -.07 : 0) - (n === 'F' ? .02 : .0), ty - sh[1] - (hit ? .02 : .1), lu, lf + (hit ? .06 : .02)); let ks = (r.th - Math.atan2((lf) * Math.sin(r.e), lu + lf * Math.cos(r.e))) / D2, ke = r.e / D2; while (ks < s - 180) ks += 360; while (ks > s + 180) ks -= 360; s = lerp(s, ks, kw); e = lerp(e, ke, kw); }
      const el = [sh[0] + Math.sin(s * D2) * lu, sh[1] - Math.cos(s * D2) * lu], f = s + e, wr = [el[0] + Math.sin(f * D2) * lf, el[1] - Math.cos(f * D2) * lf]; J['sh' + n] = sh; J['el' + n] = el; J['wr' + n] = wr; J['f' + n] = f;
    }
    for (const n of ['n', 'f']) {
      const hp = [hip[0] + (n === 'n' ? -.02 : .03), hip[1] - .02], pt = q[n + 'p'], an = [q[n + 'x'] + (pt > 0 ? .0 : 0), p.y + q[n + 'y'] + LEN.an + Math.sin(clamp(pt, 0, 90) * D2) * .13], r = ik(an[0] - hp[0], an[1] - hp[1], LEN.th, LEN.sh), up = r.th + Math.atan2(LEN.sh * Math.sin(r.e), LEN.th + LEN.sh * Math.cos(r.e));
      const kn = [hp[0] + Math.sin(up) * LEN.th, hp[1] - Math.cos(up) * LEN.th], lo = up - r.e; J['hp' + n] = hp; J['kn' + n] = kn; J['an' + n] = [kn[0] + Math.sin(lo) * LEN.sh, kn[1] - Math.cos(lo) * LEN.sh]; J['pt' + n] = pt;
    }
    return J;
  }

  // ---------- 選手をかく ----------
  function limb(c, a, b, ra, rb, col, hi, lo) {
    const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1e-4, nx = -dy / L, ny = dx / L, an = Math.atan2(ny, nx);
    c.beginPath(); c.arc(a[0], a[1], ra, an, an + Math.PI); c.arc(b[0], b[1], rb, an + Math.PI, an + TAU); c.closePath(); c.fillStyle = col; c.fill(); if (lo) { c.strokeStyle = lo; c.lineWidth = .014; c.stroke(); }
    if (hi) { const k = (nx * -.5 + ny * .86) > 0 ? 1 : -1, ox = nx * k, oy = ny * k; c.beginPath(); c.lineCap = 'round'; c.lineWidth = Math.min(ra, rb) * .62; c.strokeStyle = hi; c.moveTo(a[0] + ox * ra * .42, a[1] + oy * ra * .42); c.lineTo(b[0] + ox * rb * .42, b[1] + oy * rb * .42); c.stroke(); }
  }
  function drawP(c, p, flat) {
    const J = joints(p), k = LOOK[p.i], T = TEAM[p.s], fs = Math.abs(p.fs) < .18 ? .18 * (Math.sign(p.fs) || 1) : p.fs, H = !flat; c.save(); c.scale(p.f * fs, 1); c.lineJoin = 'round';
    const sk = k.skin, sd = k.skinD, hi = H ? 'rgba(255,255,255,.28)' : null;
    const arm = (n, far) => { const sh = J['sh' + n], el = J['el' + n], wr = J['wr' + n], f = J['f' + n] * D2, col = far ? sd : sk, lo = H ? (far ? 'rgba(60,25,15,.35)' : sd) : null; limb(c, el, wr, .046, .034, col, far ? null : hi, lo); limb(c, sh, el, .062, .047, col, far ? null : hi, lo);
      const hx = wr[0] + Math.sin(f) * .055, hy = wr[1] - Math.cos(f) * .055; c.beginPath(); c.ellipse(hx, hy, .068, .042, f - Math.PI / 2, 0, TAU); c.fillStyle = col; c.fill(); if (lo) { c.strokeStyle = lo; c.lineWidth = .012; c.stroke(); }
      const m = [lerp(sh[0], el[0], .52), lerp(sh[1], el[1], .52)]; limb(c, sh, m, .085, .076, far ? T.d : T.c, far || !H ? null : T.l, H ? T.d : null); if (H) { limb(c, [lerp(el[0], wr[0], .8), lerp(el[1], wr[1], .8)], [lerp(el[0], wr[0], .95), lerp(el[1], wr[1], .95)], .041, .038, far ? T.d : '#fff', null, null); } };
    const leg = (n, far) => { const hp = J['hp' + n], kn = J['kn' + n], an = J['an' + n], pt = J['pt' + n], col = far ? sd : sk, lo = H ? (far ? 'rgba(60,25,15,.35)' : sd) : null; limb(c, kn, an, .068, .043, col, far ? null : hi, lo); const so = [lerp(kn[0], an[0], .62), lerp(kn[1], an[1], .62)]; limb(c, so, an, .054, .047, far ? '#cfd3da' : '#fff', null, H ? '#aeb4c0' : null); limb(c, hp, kn, .108, .07, col, far ? null : hi, lo);
      c.beginPath(); c.arc(kn[0] + .012, kn[1], .077, 0, TAU); c.fillStyle = far ? '#16181f' : '#2a2e3b'; c.fill(); if (H && !far) { c.beginPath(); c.arc(kn[0] - .012, kn[1] + .024, .033, 0, TAU); c.fillStyle = 'rgba(255,255,255,.2)'; c.fill(); }
      const e = [lerp(hp[0], kn[0], .56), lerp(hp[1], kn[1], .56)]; limb(c, hp, e, .128, .115, far ? T.sd : T.s, far || !H ? null : T.sl, H ? T.sd : null);
      c.save(); c.translate(an[0], an[1]); c.rotate(-pt * D2); c.beginPath(); c.moveTo(-.075, .03); c.quadraticCurveTo(-.10, -.05, -.075, -.075); c.lineTo(.19, -.075); c.quadraticCurveTo(.215, -.03, .13, -.008); c.quadraticCurveTo(.06, .02, .045, .035); c.closePath(); c.fillStyle = far ? T.d : T.c; c.fill(); if (H) { c.strokeStyle = T.d; c.lineWidth = .012; c.stroke(); } c.fillStyle = far ? '#c9c9cf' : '#fff'; c.fillRect(-.082, -.085, .28, .026); if (H && !far) { c.strokeStyle = '#fff'; c.lineWidth = .02; c.beginPath(); c.moveTo(.0, -.045); c.lineTo(.07, -.005); c.stroke(); } c.restore(); };
    arm('F', true); leg('f', true);
    // 胴
    const h = J.hip, w = J.wa, ch = J.ch, n1 = V(p.q.t1 + 90, 1), n2 = V(p.q.t2 + 90, 1), nm = [(n1[0] + n2[0]) / 2, (n1[1] + n2[1]) / 2], up = V(p.q.t2, .05);
    const pt = (o, n, r) => [o[0] + n[0] * r, o[1] + n[1] * r], a1 = pt(h, n1, .125), a2 = pt(w, nm, .118), a3 = pt(ch, n2, .125), b1 = pt(h, n1, -.125), b2 = pt(w, nm, -.108), b3 = pt(ch, n2, -.125);
    limb(c, [h[0], h[1] + .03], [h[0], h[1] - .05], .128, .125, T.s, null, null);
    limb(c, ch, J.hd, .05, .05, sd, null, null);
    const body = () => { c.beginPath(); c.moveTo(a1[0], a1[1] - .02); c.quadraticCurveTo(a2[0], a2[1], a3[0], a3[1] - .04); c.quadraticCurveTo(a3[0] + up[0], a3[1] + up[1], ch[0] + up[0], ch[1] + up[1]); c.quadraticCurveTo(b3[0] + up[0], b3[1] + up[1], b3[0], b3[1] - .04); c.quadraticCurveTo(b2[0], b2[1], b1[0], b1[1] - .02); c.closePath(); };
    body(); c.fillStyle = T.c; c.fill(); if (H) {
      c.save(); c.clip(); c.lineCap = 'round'; c.lineWidth = .07; c.strokeStyle = T.l; c.beginPath(); c.moveTo(b1[0] + .01, b1[1]); c.quadraticCurveTo(b2[0] + .012, b2[1], b3[0] + .02, b3[1] + .02); c.globalAlpha = .75; c.stroke(); c.strokeStyle = T.d; c.globalAlpha = .55; c.lineWidth = .08; c.beginPath(); c.moveTo(a1[0], a1[1]); c.quadraticCurveTo(a2[0], a2[1], a3[0], a3[1]); c.stroke(); c.globalAlpha = 1; c.strokeStyle = '#fff'; c.lineWidth = .028; c.beginPath(); c.moveTo(b1[0], b1[1] + .1); c.lineTo(a1[0], a1[1] + .1); c.stroke(); c.restore();
      c.strokeStyle = T.d; c.lineWidth = .014; body(); c.stroke(); const mid = [lerp(w[0], ch[0], .45), lerp(w[1], ch[1], .45)]; c.save(); c.translate(mid[0], mid[1]); c.rotate(-(p.q.t2) * D2); c.scale(p.f * Math.sign(fs), -1); c.fillStyle = '#fff'; c.font = '900 .17px system-ui,sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(k.no, 0, 0); c.restore();
    }
    leg('n', false); head(c, p, J, k, H); arm('N', false); c.restore();
  }
  function head(c, p, J, k, H) {
    const r = .158; c.save(); c.translate(J.hd[0], J.hd[1]); c.rotate(-J.ha * D2); const hr = p.hair * D2;
    if (k.style === 2 || k.style === 0) { c.save(); c.translate(-r * .82, k.style === 2 ? .05 : .02); c.rotate(-hr * 1.0); c.beginPath(); if (k.style === 2) { c.moveTo(.03, .05); c.quadraticCurveTo(-.17, .06, -.17, -.14); c.quadraticCurveTo(-.17, -.29, -.09, -.33); c.quadraticCurveTo(-.04, -.16, .04, -.06); } else { c.moveTo(.06, .1); c.quadraticCurveTo(-.09, .02, -.07, -.13); c.quadraticCurveTo(.0, -.16, .08, -.1); } c.closePath(); c.fillStyle = k.hair; c.fill(); if (H && k.style === 2) { c.strokeStyle = k.hairL; c.lineWidth = .018; c.beginPath(); c.moveTo(-.04, .02); c.quadraticCurveTo(-.13, -.02, -.12, -.2); c.stroke(); c.fillStyle = TEAM[p.s].l; c.beginPath(); c.arc(0, .02, .032, 0, TAU); c.fill(); } c.restore(); }
    c.beginPath(); c.moveTo(-r, .02); c.bezierCurveTo(-r, .22, r * .98, .22, r * .96, .03); c.lineTo(r * 1.13, -.025); c.lineTo(r * .96, -.045); c.quadraticCurveTo(r * .95, -.16, .05, -.172); c.quadraticCurveTo(-r * .85, -.13, -r, .02); c.closePath(); c.fillStyle = k.skin; c.fill(); if (!H) { c.restore(); return; }
    c.save(); c.clip(); c.fillStyle = k.skinD; c.globalAlpha = .45; c.beginPath(); c.ellipse(-.02, -.16, .16, .055, 0, 0, TAU); c.fill(); c.globalAlpha = 1; c.restore(); c.strokeStyle = k.skinD; c.lineWidth = .013; c.stroke();
    // 髪
    c.fillStyle = k.hair; c.beginPath();
    if (k.style === 1) { c.moveTo(.13, .07); c.quadraticCurveTo(.02, .1, -.04, .03); c.lineTo(-.09, -.07); c.quadraticCurveTo(-.19, -.02, -.175, .06); c.bezierCurveTo(-.17, .2, .0, .22, .06, .2); c.lineTo(.10 , .235); c.lineTo(.115, .185); c.lineTo(.18, .19); c.quadraticCurveTo(.17, .12, .13, .07); }
    else if (k.style === 3) { c.moveTo(.15, .085); c.quadraticCurveTo(0, .1, -.06, .0); c.lineTo(-.09, -.09); c.quadraticCurveTo(-.18, -.05, -.17, .05); c.bezierCurveTo(-.17, .19, .13, .23, .15, .085); }
    else { c.moveTo(.155, .05); c.quadraticCurveTo(.09, .1, -.01, .06); c.quadraticCurveTo(-.05, 0, -.075, -.07); c.quadraticCurveTo(-.17, -.08, -.176, .04); c.bezierCurveTo(-.18, .22, .15, .25, .175, .07); c.quadraticCurveTo(.17, .03, .155, .05); }
    c.closePath(); c.fill(); c.strokeStyle = k.hairL; c.lineWidth = .022; c.lineCap = 'round'; c.beginPath(); c.arc(-.01, .03, .128, 1.7, 2.7); c.stroke(); if (k.style === 3) { c.strokeStyle = '#ffd447'; c.lineWidth = .036; c.beginPath(); c.moveTo(-.165, .035); c.quadraticCurveTo(-.03, .11, .148, .088); c.stroke(); }
    c.fillStyle = k.skinD; c.beginPath(); c.ellipse(-.045, -.035, .024, .034, .2, 0, TAU); c.fill();
    const blink = Math.sin(G.t * .9 + p.seed * 7) > .985, eff = p.act === 'air' || p.act === 'dive' || p.act === 'joy';
    c.fillStyle = '#fff'; c.beginPath(); c.ellipse(.088, .002, .03, blink ? .004 : .034, 0, 0, TAU); c.fill(); c.fillStyle = '#20151a'; if (!blink) { c.beginPath(); c.ellipse(.1, .002, .017, .026, 0, 0, TAU); c.fill(); }
    c.strokeStyle = k.hair; c.lineWidth = .017; c.beginPath(); c.moveTo(.055, eff ? .052 : .05); c.lineTo(.122, eff ? .036 : .052); c.stroke();
    if (eff) { c.fillStyle = '#7a2230'; c.beginPath(); c.ellipse(.092, -.085, .03, .026, 0, 0, TAU); c.fill(); } else { c.strokeStyle = '#8c4030'; c.lineWidth = .014; c.beginPath(); if (p.act === 'sad') c.arc(.095, -.115, .03, .5, 2.4); else c.arc(.09, -.07, .03, 3.6, 5.6); c.stroke(); }
    c.fillStyle = 'rgba(240,110,90,.28)'; c.beginPath(); c.ellipse(.045, -.055, .028, .017, 0, 0, TAU); c.fill(); c.restore();
  }

  // ---------- ボールの絵（球に模様をはって、先に1枚つくる） ----------
  let BALL = null, SHADE = null;
  function mkBall() {
    const n = 96, c = document.createElement('canvas'); c.width = c.height = n; const x = c.getContext('2d'), im = x.createImageData(n, n), C = [[250, 246, 236], [240, 96, 62], [24, 78, 112]], rx = .62, ry = .5;
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      const u = (i + .5) / n * 2 - 1, v = (j + .5) / n * 2 - 1, d = u * u + v * v, o = (j * n + i) * 4; if (d > 1) continue; let X = u, Y = v, Z = Math.sqrt(1 - d); let t = Y * Math.cos(rx) - Z * Math.sin(rx); Z = Y * Math.sin(rx) + Z * Math.cos(rx); Y = t; t = X * Math.cos(ry) - Z * Math.sin(ry); Z = X * Math.sin(ry) + Z * Math.cos(ry); X = t;
      const A = [Math.abs(X), Math.abs(Y), Math.abs(Z)], m = Math.max(...A), ax = A.indexOf(m), s = ax === 0 ? Y / m : ax === 1 ? Z / m : X / m, e = ax === 0 ? Z / m : ax === 1 ? X / m : Y / m; let st = s < -.34 ? 0 : s < .34 ? 1 : 2, col = C[(ax + (st === 1 ? 1 : 0)) % 3]; const seam = Math.min(Math.abs(s + .34), Math.abs(s - .34), 1 - Math.abs(s), 1 - Math.abs(e)); const f = seam < .05 ? .5 : 1;
      im.data[o] = col[0] * f; im.data[o + 1] = col[1] * f; im.data[o + 2] = col[2] * f; im.data[o + 3] = clamp((1 - Math.sqrt(d)) * n / 2, 0, 1) * 255;
    } x.putImageData(im, 0, 0); BALL = c;
    SHADE = document.createElement('canvas'); SHADE.width = SHADE.height = n; const y = SHADE.getContext('2d'); let g = y.createRadialGradient(n * .34, n * .28, 2, n * .46, n * .44, n * .56); g.addColorStop(0, 'rgba(255,255,255,.75)'); g.addColorStop(.28, 'rgba(255,255,255,.1)'); g.addColorStop(.62, 'rgba(30,20,40,.08)'); g.addColorStop(1, 'rgba(25,12,30,.6)'); y.fillStyle = g; y.beginPath(); y.arc(n / 2, n / 2, n / 2 - .5, 0, TAU); y.fill();
  }

  // ---------- 大きな画面は 3D（view3d.js）。ここは、下の実験の絵の大きさだけ ----------
  let W = 0, H = 0, DPR = 1; const camera = () => { }, draw = () => { };
  function size() { DPR = Math.min(2, window.devicePixelRatio || 1); W = 1; H = 1; const lc = $('vbLab').getBoundingClientRect(); if (lc.width) { lb.W = lc.width; lb.H = lc.height; $('vbLab').width = lc.width * DPR; $('vbLab').height = lc.height * DPR; } }
  function curP() { const T = G.T; if (G.ph === 'serve' || G.ph === 'toss') return human(G.serve) ? G.sp : null; if (G.ph !== 'rally' || T.who === null || !human(T.s)) return null; return G.P[T.who]; }
  function txt(c, s, x, y, f, col, al, st) { c.font = f; c.textAlign = al || 'center'; c.textBaseline = 'middle'; if (st) { c.lineWidth = st; c.strokeStyle = 'rgba(30,14,20,.86)'; c.lineJoin = 'round'; c.strokeText(s, x, y); } c.fillStyle = col; c.fillText(s, x, y); }
  const F = 'px "Hiragino Maru Gothic ProN","BIZ UDPGothic","Yu Gothic UI",system-ui,sans-serif';
  function rr(c, x, y, w, h, r) { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }

  // ---------- 音（はじめは消音） ----------
  const AC = null, amb = null, son = false; function snd(k) { if (HEAD || G.o.demo && !g.loud) return; g.sfx?.(k); }
  let beat = 0;

  // ---------- 進める ----------
  let live = false, paused = false, vis = true, lastTs = 0, acc = 0, raf = 0;
  function advance(rd) {
    rd = Math.min(rd, .05); if (G.stop > 0) { G.stop -= rd; return; } if (G.slowT > 0) G.slowT -= rd; const air = G.P.some(p => human(p.s) && p.act === 'air' && p.air === 'spike' && p.sw === null), tgt = G.slowT > 0 ? .5 : air && !RM ? .82 : 1; G.slow += (tgt - G.slow) * (tgt < G.slow ? 1 : 1 - Math.exp(-rd * 9));
    acc += rd * (G.o.demo ? .8 : G.lv.sp) * G.slow; let n = 0; while (acc >= 1 / 120 && n++ < 12) { step(1 / 120); acc -= 1 / 120; } if (n >= 12) acc = 0; G.shake *= Math.exp(-rd * 9); G.flash *= Math.exp(-rd * 13); camera(rd);
    if (AC && amb) { amb.gain.value = son && live ? .012 + G.heat * .05 + G.cheer * .06 : 0; if (son && live && G.ph === 'rally' && G.heat > .25) { beat -= rd; if (beat <= 0) { beat = .52 - G.heat * .2; snd('drum'); } } }
    if (G.over && live) finish(); else if (G.over && !live && G.pt > 1.2) demo();
  }
  function frame(rd) { if (paused || !vis || (RM && !live && !g.loud)) return; advance(rd); ui(); }
  function wake() { }
  function demo() { newMatch({ level: 1, pts: 5, demo: true }); live = false; camera(0, true); }

  // ---------- 設定・記録 ----------
  let lvl = 0, two = false, pts = 5; const KEY = 'simulab:volleyball-game:1'; let sv = { best: [0, 0, 0], win: [0, 0, 0], streak: 0, top: 0 };
  try { const q = JSON.parse(localStorage.getItem(KEY)); if (q && q.best) sv = Object.assign(sv, q); } catch (e) { }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(sv)); } catch (e) { } };
  function recUi() { $('rB').textContent = Math.max(...sv.best) + '回'; $('rW').textContent = sv.win.join('・'); $('rS').textContent = sv.streak + '連勝'; $('rT').textContent = sv.top ? sv.top.toFixed(2) + ' m' : '—'; }
  function start() {
    newMatch({ level: lvl, pts, who: two ? ['human', 'human'] : ['human', 'ai'] }); live = true; paused = false; done = false; $('vbRes').hidden = true; $('vbPlay').hidden = true; $('vbMenu').hidden = true; $('vbC1').hidden = two; $('vbC2').hidden = !two; $('vbPause').hidden = false; $('vbPause').textContent = '⏸'; camera(0, true); lastLab = ''; msg(two ? '左の1Pと、右の2Pで対戦。ラリーが長いほど、タイミングがきびしくなるよ。' : ''); wake();
    const r = $('view3d').getBoundingClientRect(), hd = document.querySelector('.site-header'), hh = hd ? hd.getBoundingClientRect().height : 0, need = r.height + 175; if (r.top < hh || r.top + need > innerHeight) window.scrollTo({ top: scrollY + r.top - hh - 14, behavior: 'auto' });
  }
  let done = false, lastRes = null;
  function finish() {
    if (done || G.pt < .5) return; done = true; const st = G.stat[0], w = G.win === 0, nb2 = !two && G.best > sv.best[lvl]; if (!two) { sv.best[lvl] = Math.max(sv.best[lvl], G.best); if (w) { sv.win[lvl]++; sv.streak++; } else sv.streak = 0; } sv.top = Math.max(sv.top, st.top); save(); recUi();
    lastRes = { w, sc: G.sc.slice(), best: G.best, top: st.top, fast: st.fast * 3.6, perf: st.perf, hits: st.hits, win: st.wn ? st.wsum / st.wn : 0, lvl, two };
    $('resT').textContent = two ? (w ? '1P の かち！' : '2P の かち！') : w ? 'かった！' : 'おしい！ もう1回'; $('resT').className = w || two ? 'w' : 'l'; $('resS').textContent = G.sc[0] + ' - ' + G.sc[1]; $('resG').innerHTML = [['いちばん長いラリー', G.best + '回' + (nb2 ? ' 🎉' : '')], ['ぴったり', st.perf + ' / ' + st.hits + '回'], ['さいこう打点', st.top ? st.top.toFixed(2) + ' m' : '—'], ['入る窓の平均', st.wn ? (st.wsum / st.wn).toFixed(1) + '°' : '—']].map(q => '<div><span>' + q[0] + '</span><b>' + q[1] + '</b></div>').join('');
    $('resN').hidden = two || lvl > 1 || !w; $('vbRes').hidden = false; $('vbC1').hidden = $('vbC2').hidden = true; $('vbMenu').hidden = false; $('vbPause').hidden = true; if (st.top) { lb.h = +clamp(st.top, 2, 3.6).toFixed(2); $('lNote').hidden = false; $('lNote').textContent = 'いまの試合の さいこう打点 ' + st.top.toFixed(2) + ' m を、この実験に入れました。'; labUi(true); }
    msg(w ? 'つぎは、もっと長いラリーをめざそう。' : 'コツ：トスのあと、緑の輪が小さくなったら「ジャンプ」。いちばん高い所で「スパイク」。');
  }
  const msg = s => { if ($('vbMsg').textContent !== s) $('vbMsg').textContent = s; };

  function label(s) {
    const T = G.T; if (G.ph === 'serve') return G.serve === s ? ['サーブ', 'ボールを なげる', 'a'] : ['まつ', 'あいての サーブ', '']; if (G.ph === 'toss') return G.serve === s ? ['うつ！', '輪が かさなったら', 'c'] : ['まつ', 'サーブが くるよ', '']; if (G.ph !== 'rally') return ['…', '', ''];
    if (T.s !== s) return T.n === 2 ? ['ブロック', 'あいてが とんだら', 'd'] : ['まつ', T.n ? 'トスを 見よう' : '', '']; const p = T.who === null ? null : G.P[T.who]; if (!p) return ['…', '', '']; if (T.n === 0) return ['レシーブ', '影へ 動いて', 'a']; if (T.n === 1) return ['トス', '前へ はらうと 速いトス', 'b']; return p.y > 0 ? ['スパイク！', '向きで コース', 'c'] : ['ジャンプ', '緑の輪が 小さくなったら', 'e'];
  }
  const HINT = { 'サーブ': 'ボタンを1回で ボールを上へ。もう1回で うつ。', 'うつ！': 'ボールが輪と かさなった所で、もう1回！', 'レシーブ': '黄色い輪へ動いて、ボールが輪に入ったらおす。', 'トス': '頭の上の輪に入ったらおす。前へはらうと、速いトス。', 'ジャンプ': '足もとの緑の輪が小さくなったら、ジャンプ！', 'スパイク！': 'いちばん高い所で！ →おく ←手前 ↑フェイント', 'ブロック': 'あいてがとんだら、おしてブロック。まにあわなくても、うしろの人がひろうよ。' };
  let lastLab = '';
  function ui() {
    if (!live || done) return; const L = [0, 1].map(label), k = L.map(q => q[0]).join(); if (k === lastLab) return; lastLab = k;
    for (const [id, s] of two ? [['hB1', 0], ['hB2', 1]] : [['hB0', 0]]) { const b = $(id); b.innerHTML = '<b>' + L[s][0] + '</b><small>' + L[s][1] + '</small>'; b.dataset.k = L[s][2]; } if (!two && HINT[L[0][0]]) msg(HINT[L[0][0]]);
  }

  // ---------- 入力 ----------
  const okP = () => live && !paused && !done;
  function tapBtn(el, s) {
    let id = null, sx = 0, sy = 0; el.addEventListener('pointerdown', e => { e.preventDefault(); if (!okP()) return; id = e.pointerId; sx = e.clientX; sy = e.clientY; try { el.setPointerCapture(id); } catch (x) { } const c = ctl[s()]; c.fx = c.fy = 0; press(s()); el.classList.add('dn'); });
    el.addEventListener('pointermove', e => { if (e.pointerId !== id) return; const dx = e.clientX - sx, dy = e.clientY - sy, d = Math.hypot(dx, dy); if (d > 10) { const c = ctl[s()]; c.fx = dx / d; c.fy = -dy / d; c.ft = G.t; } });
    const up = e => { if (e.pointerId === id) { id = null; el.classList.remove('dn'); } }; el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up); el.addEventListener('contextmenu', e => e.preventDefault()); el.addEventListener('click', e => { if (e.detail === 0 && okP()) press(s()); });
  }
  function pad(el, s) {
    let id = null, ox = 0, oy = 0; const kn = el.querySelector('i'); const mv = e => { const r = el.getBoundingClientRect(), R0 = Math.min(38, r.width * .3), dx = clamp((e.clientX - ox) / R0, -1, 1), dy = clamp((e.clientY - oy) / R0, -1, 1), c = ctl[s]; c.ax = Math.abs(dx) < .18 ? 0 : dx; c.ay = Math.abs(dy) < .3 ? 0 : -dy; kn.style.transform = 'translate(' + dx * 24 + 'px,' + dy * 14 + 'px)'; };
    el.addEventListener('pointerdown', e => { e.preventDefault(); id = e.pointerId; try { el.setPointerCapture(id); } catch (x) { } const r = el.getBoundingClientRect(); ox = r.left + r.width / 2; oy = r.top + r.height / 2; mv(e); }); el.addEventListener('pointermove', e => { if (e.pointerId === id) mv(e); });
    const up = e => { if (e.pointerId !== id) return; id = null; ctl[s].ax = ctl[s].ay = 0; kn.style.transform = ''; }; el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up); el.addEventListener('contextmenu', e => e.preventDefault());
  }
  let cvS = 0; g.hook = cv => { cv.addEventListener('pointerdown', e => { const r = cv.getBoundingClientRect(); cvS = two && e.clientX > r.left + r.width / 2 ? 1 : 0; }, true); tapBtn(cv, () => cvS); };
  tapBtn($('hB0'), () => 0); tapBtn($('hB1'), () => 0); tapBtn($('hB2'), () => 1); pad($('pd0'), 0); pad($('pd1'), 0); pad($('pd2'), 1);
  const dn = {}; function keys() { const A = two ? [['KeyA', 'KeyD', 'KeyW', 'KeyS'], ['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown']] : [['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 'KeyA', 'KeyD', 'KeyW', 'KeyS']]; A.forEach((k, s) => { const v = i => dn[k[i]] || dn[k[i + 4]] ? 1 : 0; ctl[s].ax = v(1) - v(0); ctl[s].ay = v(2) - v(3); }); }
  document.addEventListener('keydown', e => { const g = e.target && e.target.tagName; if (!okP() || e.ctrlKey || e.metaKey || e.altKey || g === 'INPUT' || g === 'TEXTAREA' || g === 'SELECT') return; const c = e.code; if (/^Arrow|^Key[ADWS]$/.test(c)) { dn[c] = 1; keys(); e.preventDefault(); return; } if (c === 'Space' || c === 'Enter' || c === 'KeyF') { e.preventDefault(); if (e.repeat) return; press(two && c === 'Enter' ? 1 : 0); } });
  document.addEventListener('keyup', e => { if (dn[e.code]) { dn[e.code] = 0; keys(); } });
  const pick = (sel, f) => document.querySelectorAll(sel).forEach(b => b.addEventListener('click', () => { document.querySelectorAll(sel).forEach(q => { q.classList.toggle('on', q === b); q.setAttribute('aria-pressed', q === b); }); f(b); }));
  pick('[data-lv]', b => lvl = +b.dataset.lv); pick('[data-md]', b => { two = b.dataset.md === '2'; $('vbK').textContent = two ? K2 : K1; }); pick('[data-pt]', b => pts = +b.dataset.pt);
  const K1 = 'パソコン：← → で動く（A・Dでも）／スペースキーで おす／スパイクのとき → おく・← 手前・↑ フェイント', K2 = 'パソコン：1P＝A・Dで動く＋スペース（W フェイント）／2P＝← →で動く＋Enter（↑ フェイント）'; $('vbK').textContent = K1;
  $('vbPlay').addEventListener('click', start); $('vbStart').addEventListener('click', start); $('resA').addEventListener('click', start); $('resN').addEventListener('click', () => { document.querySelector('[data-lv="' + (lvl + 1) + '"]').click(); start(); });
  $('vbPause').addEventListener('click', () => { paused = !paused; $('vbPause').textContent = paused ? '▶' : '⏸'; $('vbPause').setAttribute('aria-label', paused ? 'つづける' : 'とめる'); if (!paused) wake(); else if (amb) amb.gain.value = 0; });
  if ('IntersectionObserver' in window) new IntersectionObserver(es => { vis = es[0].isIntersecting; if (vis) wake(); }).observe($('view3d'));
  document.addEventListener('visibilitychange', () => { if (document.hidden) { if (amb) amb.gain.value = 0; } else wake(); });

  // ---------- 実験：入る窓 ----------
  const lb = { h: K.L.h, v: K.L.v, d: K.L.d, up: K.L.up, a: 0, net: 0, W: 0, H: 0, t: -1, raf: 0, last: 0, tried: false }; const NETS = [[SRC.NET_M, SRC.HALF, K.R], [SRC.NET_W, SRC.HALF, K.R], [SRC.NET_K, SRC.HALF_K, K.RK]];
  const lwin = h => win(h, lb.v, lb.d, ...NETS[lb.net]);
  let man = null;
  function labUi(rst) {
    const w = lwin(lb.h), w2 = lwin(lb.h + lb.up / 100); if (rst) { lb.a = w.w > 0 ? +((w.lo + w.hi) / 2).toFixed(1) : -10; } $('lH').value = lb.h; $('lV').value = lb.v; $('lD').value = lb.d; $('lU').value = lb.up; $('lA').value = lb.a;
    $('vH').textContent = lb.h.toFixed(2) + ' m'; $('vV').textContent = lb.v + ' m/秒（' + Math.round(lb.v * 3.6) + 'km/h）'; $('vD').textContent = lb.d.toFixed(1) + ' m'; $('vU').textContent = '＋' + lb.up + ' cm'; $('vA').textContent = lb.a.toFixed(1) + '°';
    $('oW').textContent = w.w.toFixed(1) + '°'; $('oW2').textContent = w2.w.toFixed(1) + '°'; $('oD').textContent = (w2.w - w.w >= 0 ? '＋' : '−') + Math.abs(w2.w - w.w).toFixed(1) + '°'; $('oU').textContent = 'ジャンプ＋' + lb.up + 'cm';
    $('oT').textContent = w.w <= 0 ? 'この高さと速さでは、まっすぐな強打は入りません（窓が0度）。高くとぶか、速さを下げてみよう。' + (w2.w > 0 ? 'あと' + lb.up + 'cm高ければ、' + w2.w.toFixed(1) + '度の窓が開きます。' : '') : '水平から下へ ' + (-w.hi).toFixed(1) + '〜' + (-w.lo).toFixed(1) + '度のあいだなら入ります。あと' + lb.up + 'cm高いと、窓は ' + w2.w.toFixed(1) + '度（' + (w2.w / w.w).toFixed(1) + '倍）になります。'; lb.t = -1; labDraw();
  }
  function labDraw() {
    const c = $('vbLab').getContext('2d'), W = lb.W, H = lb.H; if (!W || !G) return; const [net, half, r] = NETS[lb.net], x0 = -lb.d - 1.25, x1 = half + 1, s = W / (x1 - x0), fy = H - 30, X = x => (x - x0) * s, Y = y => fy - y * s, top = lb.h + lb.up / 100; c.setTransform(DPR, 0, 0, DPR, 0, 0);
    let g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#16303a'); g.addColorStop(1, '#3a5a58'); c.fillStyle = g; c.fillRect(0, 0, W, H); g = c.createLinearGradient(0, fy, 0, H); g.addColorStop(0, '#d58b50'); g.addColorStop(1, '#a9632f'); c.fillStyle = g; c.fillRect(0, fy, W, H - fy); c.fillStyle = '#fff'; c.fillRect(X(0), fy, X(half) - X(0), 3); c.fillRect(X(half) - 2, fy, 4, 9);
    c.strokeStyle = 'rgba(255,255,255,.09)'; c.lineWidth = 1; for (let y = 1; y < 6; y++) { c.beginPath(); c.moveTo(0, Y(y)); c.lineTo(W, Y(y)); c.stroke(); if (Y(y) > 12) txt(c, y + 'm', W - 5, Y(y) - 6, '600 10' + F, 'rgba(255,255,255,.6)', 'right'); }
    const pathOf = (h, a) => { const o = [], q = shot(h, lb.v, lb.d, a, net, half, r), vx = lb.v * Math.cos(a * D2), vy = lb.v * Math.sin(a * D2); for (let i = 0; i <= 26; i++) { const t = q.T * i / 26; o.push([X(vx * t - lb.d), Y(h + vy * t - Gv * t * t / 2)]); } return o; };
    const wedge = (h, w, f, st) => { if (w.w <= 0) return; const a = pathOf(h, w.hi), b = pathOf(h, w.lo).reverse(); c.beginPath(); a.concat(b).forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])); c.closePath(); c.fillStyle = f; c.fill(); c.strokeStyle = st; c.lineWidth = 1.6; c.stroke(); }; const w = lwin(lb.h), w2 = lwin(top); wedge(top, w2, 'rgba(255,170,60,.30)', 'rgba(255,190,90,.95)'); wedge(lb.h, w, 'rgba(70,225,195,.42)', 'rgba(130,255,226,.95)');
    // ネット
    c.strokeStyle = 'rgba(255,255,255,.55)'; c.lineWidth = 1; c.beginPath(); for (let i = 0; i <= 8; i++) { const y = net - i / 8; c.moveTo(X(-.05), Y(y)); c.lineTo(X(.05), Y(y)); } c.stroke(); c.fillStyle = '#e9eef0'; c.fillRect(X(0) - 1.5, Y(net), 3, fy - Y(net)); c.fillStyle = '#fff'; c.fillRect(X(-.06), Y(net), .12 * s, Math.max(3, .07 * s)); txt(c, 'ネット ' + net.toFixed(2) + 'm', X(0) + 7, Y(net * .42), '700 11' + F, '#fff', 'left', 3);
    // 打つ人（ゲームと同じ、関節のある体）
    if (!man) man = mkP(0); man.x = -lb.d - .28; man.y = Math.max(0, lb.h - REACH); man.vy = 0; man.act = 'air'; man.air = 'spike'; man.cont = null; man.fs = 1; const gt = G.t; man.sw = gt - .05; for (let i = 0; i < 50; i++) pose(man, 1 / 60); man.ikw = 1; man.ikx = -lb.d; man.iky = lb.h; c.save(); c.translate(X(man.x), Y(0)); c.scale(s, -s); drawP(c, man, false); c.restore();
    c.strokeStyle = 'rgba(255,255,255,.7)'; c.setLineDash([3, 4]); c.beginPath(); c.moveTo(X(-lb.d), Y(lb.h)); c.lineTo(X(-lb.d) + 74, Y(lb.h)); c.stroke(); c.setLineDash([]); txt(c, '水平', X(-lb.d) + 78, Y(lb.h) - 2, '700 10' + F, '#fff', 'left', 3);
    const q = shot(lb.h, lb.v, lb.d, lb.a, net, half, r), vx = lb.v * Math.cos(lb.a * D2), vy = lb.v * Math.sin(lb.a * D2), te = q.res === 'net' ? q.tn : q.T, t = lb.t < 0 ? 0 : Math.min(lb.t, te); c.strokeStyle = '#fff'; c.lineWidth = 2; c.setLineDash([6, 5]); c.beginPath(); for (let i = 0; i <= 20; i++) { const u = te * i / 20; const a = X(vx * u - lb.d), b = Y(lb.h + vy * u - Gv * u * u / 2); i ? c.lineTo(a, b) : c.moveTo(a, b); } c.stroke(); c.setLineDash([]);
    let bx = vx * t - lb.d, by = lb.h + vy * t - Gv * t * t / 2; if (lb.t > te && q.res === 'net') { const u = Math.min(lb.t - te, .6); bx -= u * .8; by = Math.max(r, by - 5 * u * u); } const br = Math.max(6, K.BD * s); c.save(); c.translate(X(bx), Y(by)); c.save(); c.rotate(Math.max(0, lb.t) * 20); c.drawImage(BALL, -br, -br, br * 2, br * 2); c.restore(); c.drawImage(SHADE, -br, -br, br * 2, br * 2); c.restore();
    const f = W < 500 ? 12 : 15; txt(c, w.w.toFixed(1) + '°', 10, 16, '900 ' + (f + 5) + F, '#8dffe4', 'left', 4); txt(c, '打点 ' + lb.h.toFixed(2) + 'm の窓', 12 + (f + 5) * 2.9, 16, '700 ' + f + F, '#fff', 'left', 3); txt(c, w2.w.toFixed(1) + '°', 10, 16 + f * 1.9, '900 ' + (f + 5) + F, '#ffc46b', 'left', 4); txt(c, '＋' + lb.up + 'cm の窓', 12 + (f + 5) * 2.9, 16 + f * 1.9, '700 ' + f + F, '#fff', 'left', 3);
    if (lb.t > te) { const S = { in: ['入った！', '#ffd447'], net: ['ネット…', '#ff9a8a'], out: ['アウト！', '#ff9a8a'] }[q.res]; txt(c, S[0], W * .68, H * .30, '900 ' + f * 2.3 + F, S[1], 'center', 6); }
    chart(w, w2);
  }
  function chart(w, w2) {
    const e = $('vbCh'), r = e.getBoundingClientRect(), W = r.width, H = r.height; if (!W) return; if (e.width !== Math.round(W * DPR)) { e.width = Math.round(W * DPR); e.height = Math.round(H * DPR); } const c = e.getContext('2d'); c.setTransform(DPR, 0, 0, DPR, 0, 0); c.clearRect(0, 0, W, H); const l = 40, b = 34, tp = 14, a0 = 2, a1 = 3.7; let mx = 5; for (let h = a0; h <= a1; h += .02) mx = Math.max(mx, lwin(h).w); mx = Math.ceil(mx / 5) * 5; const X = h => l + (h - a0) / (a1 - a0) * (W - l - 12), Y = v => H - b - v / mx * (H - b - tp);
    c.strokeStyle = '#e4dccf'; c.lineWidth = 1; const stp = mx > 30 ? 10 : 5; for (let v = 0; v <= mx; v += stp) { c.beginPath(); c.moveTo(l, Y(v)); c.lineTo(W - 12, Y(v)); c.stroke(); txt(c, v + '°', l - 6, Y(v), '600 11' + F, '#5d5148', 'right'); } for (let h = 2; h <= 3.61; h += .4) txt(c, h.toFixed(1) + 'm', X(h), H - b + 12, '600 11' + F, '#5d5148'); txt(c, '打つ高さ', W / 2, H - 7, '700 11' + F, '#5d5148');
    const n = NETS[lb.net][0]; c.setLineDash([4, 4]); c.strokeStyle = '#8a7a6a'; c.beginPath(); c.moveTo(X(n), tp); c.lineTo(X(n), H - b); c.stroke(); c.setLineDash([]); txt(c, 'ネットの高さ', X(n) + 5, tp + 6, '700 10.5' + F, '#6b5b4b', 'left');
    c.beginPath(); for (let h = a0; h <= a1; h += .01) { const x = X(h), y = Y(lwin(h).w); h === a0 ? c.moveTo(x, y) : c.lineTo(x, y); } c.strokeStyle = '#0b8f7c'; c.lineWidth = 3; c.stroke(); for (const [h, q, k] of [[lb.h + lb.up / 100, w2, '#e8861a'], [lb.h, w, '#0b6e5c']]) { c.strokeStyle = k; c.lineWidth = 1.5; c.beginPath(); c.moveTo(X(h), H - b); c.lineTo(X(h), Y(q.w)); c.stroke(); c.fillStyle = k; c.beginPath(); c.arc(X(h), Y(q.w), 6, 0, TAU); c.fill(); c.strokeStyle = '#fff'; c.lineWidth = 2; c.stroke(); }
    txt(c, w.w.toFixed(1) + '°', X(lb.h) - 10, Y(w.w) - 10, '900 13' + F, '#0b6e5c', 'right'); txt(c, w2.w.toFixed(1) + '°', X(lb.h + lb.up / 100) + (X(lb.h) > W * .8 ? -10 : 10), Y(w2.w) + (X(lb.h) > W * .8 ? -12 : 8), '900 13' + F, '#c2600a', X(lb.h) > W * .8 ? 'right' : 'left');
  }
  function labShot() { lb.t = 0; lb.last = 0; if (lb.raf) return; const f = ts => { const d = lb.last ? Math.min(.05, (ts - lb.last) / 1000) : 0; lb.last = ts; lb.t += d * .5; labDraw(); if (lb.t < 1.9) lb.raf = requestAnimationFrame(f); else { lb.raf = 0; } }; lb.raf = requestAnimationFrame(f); const q = shot(lb.h, lb.v, lb.d, lb.a, ...NETS[lb.net]); snd('spike'); return q; }
  for (const [id, k] of [['lH', 'h'], ['lV', 'v'], ['lD', 'd'], ['lU', 'up'], ['lA', 'a']]) $(id).addEventListener('input', e => { lb[k] = +e.target.value; labUi(k !== 'a'); });
  $('lGo').addEventListener('click', labShot); pick('[data-net]', b => { lb.net = +b.dataset.net; if (lb.net === 2) { lb.h = K.L.hk; lb.v = K.L.vk; } else { lb.h = K.L.h; lb.v = K.L.v; } labUi(true); });

  // ---------- シェア ----------
  const shareText = () => lastRes ? 'バレーボールゲームで ' + lastRes.sc.join('-') + (lastRes.two ? '（2人対戦）' : (lastRes.w ? ' でかった！' : ' でまけた…') + '（' + K.LV[lastRes.lvl].nm + '）') + ' いちばん長いラリー' + lastRes.best + '回・さいこう打点' + lastRes.top.toFixed(2) + 'm｜バレーボールゲーム' : 'レシーブ→トス→スパイクをつなぐ バレーボールゲーム｜打点が10cm上がると、入る角度の窓はどれだけ広がる？';
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }

  let rz = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { size(); camera(0, true); draw(); labDraw(); }, 120); });
  mkBall(); demo(); size(); camera(0, true); recUi(); labUi(true); for (let i = 0; i < 200; i++) step(1 / 120); draw(); wake();

  Object.defineProperties(g, Object.getOwnPropertyDescriptors({ K, SRC, LEN, REACH, TEAM, GC, AIMN, tAt, path, meet, hitPt, bestT, outBy, win, shot, human, uOf, xOf, curP, aimOf, dirOf, press, start, demo, newMatch, step, frame, shareText, label, get G() { return G; }, get live() { return live; }, get paused() { return paused; }, get done() { return done; }, get two() { return two; }, get lvl() { return lvl; } }));
  // ---------- テスト用 ----------
  window.__t = {
    K, SRC, win: (h, v, d, n) => { const q = win(h, v, d, ...NETS[n || 0]); return { lo: q.lo === null ? null : +q.lo.toFixed(3), hi: +q.hi.toFixed(3), w: +q.w.toFixed(3) }; }, shot: (h, v, d, a, n) => shot(h, v, d, a, ...NETS[n || 0]),
    get G() { return G; }, get s() { const p = G.T.who === null ? null : G.P[G.T.who]; return { live, done, ph: G.ph, sc: G.sc.slice(), rally: G.rally, best: G.best, T: Object.assign({}, G.T), act: p && p.act, lab: label(0)[0], lvl, two, pts, res: lastRes, style: G.style }; },
    lab: () => ({ h: lb.h, v: lb.v, w: lwin(lb.h).w, w2: lwin(lb.h + lb.up / 100).w }), press, ctl, start, meet, tAt, hitPt, bestT, outBy, step: (n) => { for (let i = 0; i < n; i++) step(1 / 120); if (n > 1) draw(); },
    play(par) { G.o.bot = 1; G.par[0] = Object.assign({}, K.AI[1], par || {}); if (two) G.par[1] = G.par[0]; }, freeze(v) { paused = v; if (!v) wake(); }, joints,
    // 絵なしで n 試合まわす。bot＝人のかわりの自動プレイ（人と同じ判定・操作）。なしなら CPU どうし
    auto(o) { o = Object.assign({ n: 20, level: 0, pts: 5, bot: null }, o); const keep = G; HEAD = true; const R0 = [], sc = [0, 0], why = {}; let secs = 0, w = 0, tops = [], wins = [], blk = 0, sp = 0; for (let i = 0; i < o.n; i++) { newMatch({ level: o.level, pts: o.pts, who: [o.bot ? 'human' : 'ai', 'ai'], bot: !!o.bot, par: [o.bot ? Object.assign({}, K.AI[1], o.bot, { sg: o.bot.sg * K.LV[o.level].sp, re: o.bot.re * K.LV[o.level].sp }) : null, null] }); let g = 0, lp = ''; while (!G.over && g++ < 400000) { step(1 / 120); if (G.ph === 'dead' && lp !== 'dead') why[G.why] = (why[G.why] || 0) + 1; lp = G.ph; } secs += G.t / G.lv.sp; if (G.win === 0) w++; R0.push(...G.rallies); sc[0] += G.sc[0]; sc[1] += G.sc[1]; if (G.stat[0].top) tops.push(G.stat[0].top); wins.push(G.stat[0].wn ? G.stat[0].wsum / G.stat[0].wn : 0); blk += G.stat[0].blk + G.stat[1].blk; sp += G.stat[0].wn + G.stat[1].wn; } HEAD = false; G = keep; for (const s of [0, 1]) ctl[s] = { ax: 0, ay: 0, fx: 0, fy: 0, ft: -9 }; R0.sort((a, b) => a - b); const q = p => R0[Math.min(R0.length - 1, R0.length * p | 0)], av = a => +(a.reduce((x, y) => x + y, 0) / a.length).toFixed(2); return { win: w + '/' + o.n, sc, rallies: R0.length, mean: av(R0), p25: q(.25), p50: q(.5), p75: q(.75), p90: q(.9), max: q(1), ge8: +(R0.filter(x => x >= 8).length / R0.length).toFixed(3), le1: +(R0.filter(x => x <= 1).length / R0.length).toFixed(3), secPerMatch: +(secs / o.n).toFixed(0), top: av(tops), win_deg: av(wins), blkPerSpike: +(blk / sp).toFixed(2), why }; },
  };
})();
