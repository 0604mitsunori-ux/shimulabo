// 元のページのプログラム（計算・つまみ・グラフ）。scripts/renew_soccer_dribble.py が作る
export const g = {};
const GM = g;   // 3Dの画面（view3d.js）とのつなぎ
(() => {
  'use strict';
  const K = {"GW": 7.32, "PAD": 16.5, "GAD": 5.5, "PM": 11.0, "CR": 9.15, "BALLR": 0.1098, "VDASH": 5.263, "RTH": 0.231, "FW": 20.0, "VIEWH": 24.0, "VRUN": 4.0, "PACC": 11.0, "BDEC": 5.0, "RT": 0.75, "TEXT": [1.6, 2.6, 3.8], "TSPD": [0.8, 0.9, 1.0], "REACH": 0.9, "STEAL0": 0.45, "DA": 6.0, "AWARE": 10.0, "LUNGE": 3.2, "KEEP": 1.8, "JOCK": 0.8, "ADV": 1.2, "CHASE": 0.85, "GIVEUP": 2.0, "PASSY": 1.0, "CUT": 55, "FCD": 1.2, "FLOCK": 0.45, "STAM_USE": 2.4, "STAM_REC": 4.0, "CONE_PEN": 1.0, "MISS_PEN": 2.0, "ZONE": 2.0, "SC_CLEAR": 500, "SC_BEAT": 300, "SC_T": 40, "SC_LOST": 100, "DV": 5.263}, ST = [{"n": "コーンのジグザグ", "L": 30.0, "par": 16.0, "goal": false, "defs": [], "cones": [[0.0, 5.0, 1], [0.0, 9.0, -1], [0.0, 13.0, 1], [0.0, 17.0, -1], [0.0, 21.0, 1], [0.0, 25.0, -1]]}, {"n": "1対1", "L": 28.0, "par": 12.0, "goal": false, "cones": [], "defs": [{"x": 0.0, "y": 14.0, "v": 4.3, "re": 0.4}]}, {"n": "2人ぬき", "L": 34.0, "par": 15.0, "goal": false, "cones": [], "defs": [{"x": -2.0, "y": 13.0, "v": 4.5, "re": 0.36}, {"x": 3.0, "y": 23.0, "v": 4.7, "re": 0.34}]}, {"n": "3人ぬいてゴール前へ", "L": 46.0, "par": 20.0, "goal": true, "cones": [], "defs": [{"x": 0.5, "y": 13.0, "v": 4.6, "re": 0.34}, {"x": -3.5, "y": 21.0, "v": 4.8, "re": 0.3}, {"x": 3.5, "y": 28.5, "v": 5.0, "re": 0.28}]}];
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const rad = d => d * Math.PI / 180;
  const r3 = v => Math.round(v * 1000) / 1000;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  const calm = () => !!(MQ && MQ.matches);
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  const HZ = 120, DT = 1 / HZ, HW = K.FW / 2;

  // ---------- 実験モードの計算（反応時間×速さ） ----------
  function defMoved(u) { if (u <= 0) return 0; const ta = K.DV / K.DA; return u < ta ? .5 * K.DA * u * u : .5 * K.DA * ta * ta + K.DV * (u - ta); }
  function duel(o, n) {
    const sp = +o.speed, th = rad(+o.cutAngle), re = +o.react, gap = +o.gap, s = Math.sin(th), c = Math.cos(th), T = gap / (sp * c);
    n = n || Math.max(1, Math.ceil(T * 400));
    let margin = Infinity, tm = 0;
    for (let i = 0; i <= n; i++) { const t = T * i / n, m = Math.hypot(sp * t * s, sp * t * c - gap) - K.REACH - defMoved(t - re); if (m < margin) { margin = m; tm = t; } }
    return { pass: margin > 0, margin: r3(margin), T: r3(T), tMin: r3(tm), lateral: r3(gap * Math.tan(th)), reactDist: r3(sp * re), defTime: r3(Math.max(0, T - re)), defMoved: r3(defMoved(T - re)) };
  }

  // ---------- ゲームの状態 ----------
  const g = { mode: 'ready', stage: 0, t: 0, time: 0, p: null, b: null, defs: [], cones: [], beat: 0, lost: 0, hits: 0, miss: 0, touches: 0,
    touch: 1, dash: false, dashing: false, stam: 1, tired: false, fcd: 0, lock: 0, lx: 0, ly: 1, feintT: -9, hist: [], camY: 0, banner: null, shake: 0, slow: 0,
    auto: false, aSide: 0, aDef: null, aTry: 0, sound: false, ghost: true, optSlow: true, sc: [null, null, null, null], last: null, shot: null, msg: '', why: '',
    best: { score: 0, time: 0, st: [0, 0, 0, 0] }, keeper: { x: 0, dive: 0 }, net: 0, runPh: 0 };
  const PT = [], CF = [], TRAIL = [];
  const inp = { id: null, sx: 0, sy: 0, cx: 0, cy: 0, keys: {}, syn: null };
  const LSK = 'shimulabo_soccer_dribble_v1';
  try { const b = JSON.parse(localStorage.getItem(LSK) || 'null'); if (b && typeof b === 'object') { g.best.score = +b.score || 0; g.best.time = +b.time || 0; if (Array.isArray(b.st)) g.best.st = [0, 1, 2, 3].map(i => +b.st[i] || 0); } } catch (_) {}
  const saveBest = () => { if (GM.demo) return; try { localStorage.setItem(LSK, JSON.stringify(g.best)); } catch (_) {} };

  // ---------- 音（はじめはオフ） ----------
  function beep(f, d, type, vol) { GM.sfx?.(f, d, type, vol); }

  function reset(n, keepAuto) {
    const s = ST[n]; g.stage = n; g.mode = 'ready'; g.t = 0; g.time = 0; g.beat = 0; g.hits = 0; g.miss = 0; g.touches = 0;
    g.p = { x: 0, y: 1.5, vx: 0, vy: 0, face: 0 }; g.b = { x: 0, y: 2.05, vx: 0, vy: 0, roll: 0 };
    g.defs = s.defs.map(d => ({ x: d.x, y: d.y, hx: d.x, hy: d.y, vx: 0, vy: 0, v: d.v, re: d.re, st: 'wait', bt: 0, face: Math.PI, alert: 0, ph: Math.random() * 6 }));
    g.cones = s.cones.map(c => ({ x: c[0], y: c[1], side: c[2], done: false, fall: 0, ok: 0 }));
    g.stam = 1; g.tired = false; g.fcd = 0; g.lock = 0; g.fq = 0; g.aCut = false; g.hist.length = 0; g.banner = null; g.shake = 0; g.slow = 0; g.shot = null; g.net = 0; g.keeper.dive = 0;
    g.aSide = 0; g.aDef = null; if (!keepAuto) { g.auto = false; g.aTry = 0; }
    g.camY = 0; PT.length = 0; TRAIL.length = 0; CF.length = 0; g.why = '';
    ui();
  }
  const total = () => g.sc.reduce((a, v) => a + (v || 0), 0);
  const allDone = () => g.sc.every(v => v != null);

  // ---------- 入力 ----------
  function getInput() {
    if (g.auto) return autoInput();
    if (g.lock > 0) return { x: g.lx, y: g.ly, m: 1 };
    if (inp.syn) return inp.syn;
    const k = inp.keys; let kx = (k.ArrowRight || k.d ? 1 : 0) - (k.ArrowLeft || k.a ? 1 : 0), ky = (k.ArrowUp || k.w ? 1 : 0) - (k.ArrowDown || k.s ? 1 : 0);
    if (kx || ky) { const l = Math.hypot(kx, ky); return { x: kx / l, y: ky / l, m: 1 }; }
    if (inp.id !== null) { const dx = inp.cx - inp.sx, dy = inp.cy - inp.sy, l = Math.hypot(dx, dy); if (l > 5) return { x: dx / l, y: -dy / l, m: clamp(l / 36, .25, 1) }; }
    return { x: 0, y: 0, m: 0 };
  }
  function nearestDef(all) { let best = null, bd = 1e9; for (const d of g.defs) { if (!all && (d.st === 'out' || d.st === 'beaten' || d.y < g.b.y - .5)) continue; const q = Math.hypot(d.x - g.b.x, d.y - g.b.y); if (q < bd) { bd = q; best = d; } } return best ? { d: best, dist: bd } : null; }
  const AP = { bait: 55, after: 30, fd: 3.0 };   // お手本プレーの動き方（設定）
  function autoInput() {
    if (g.lock > 0) return { x: g.lx, y: g.ly, m: 1 };
    const s = ST[g.stage], p = g.p; let tx = 0, ty = s.goal ? s.L - K.PM : s.L + 3; g.dash = false;
    const c = g.cones.find(c => !c.done);
    if (c) { tx = c.x + c.side * 1.4; ty = c.y + .3; if ((g.b.x - c.x) * c.side < .5 && c.y - g.b.y < 1.6) ty = p.y; }
    let dx = tx - p.x, dy = ty - p.y;
    const nd = nearestDef(false);
    if (nd && nd.dist < 8) {
      const d = nd.d;
      if (g.aDef !== d) { g.aDef = d; g.aCut = false; g.aSide = d.x > p.x ? -1 : 1; if (g.aTry % 2) g.aSide = -g.aSide; if (p.x * g.aSide > HW - 6) g.aSide = -g.aSide; }
      const fd = AP.fd - .3 * (g.aTry % 3);
      if (!g.aCut && nd.dist < fd && g.fcd <= 0) { p.vx = g.aSide * Math.max(1, Math.abs(p.vx)); feint(); g.aCut = true; g.aSide = -g.aSide; }
      const ang = rad(g.aCut ? AP.after : AP.bait); dx = g.aSide * Math.sin(ang); dy = Math.cos(ang); g.dash = g.aCut;
      if (p.x * g.aSide > HW - 2) dx = 0;
    } else if (!c) { g.dash = g.stam > .5 && !nd; if (Math.abs(p.x) > 5) dx = -p.x * .4; }
    const l = Math.hypot(dx, dy) || 1; return { x: dx / l, y: dy / l, m: 1 };
  }
  function feint() {
    if (g.mode !== 'play' || g.fcd > 0) return false;
    const p = g.p, b = g.b; if (Math.hypot(p.x - b.x, p.y - b.y) > 1.1) { g.fq = .7; return false; }
    g.fq = 0;
    let sx = Math.abs(p.vx) > .5 ? Math.sign(p.vx) : 0;
    if (!sx) { const nd = nearestDef(false); sx = nd ? (nd.d.x >= p.x ? 1 : -1) : 1; }
    const a = rad(K.CUT), nx = -sx * Math.sin(a), ny = Math.cos(a), sp = Math.max(Math.hypot(p.vx, p.vy), K.VRUN * .9);
    p.vx = nx * sp; p.vy = ny * sp; b.x = p.x + nx * .5; b.y = p.y + ny * .5; b.vx = nx * (sp + K.TEXT[0]); b.vy = ny * (sp + K.TEXT[0]);
    g.lock = K.FLOCK; g.lx = nx; g.ly = ny; g.fcd = K.FCD; g.feintT = g.t;
    dust(p.x, p.y, 9, '#e7f7d0'); pop(p.x, p.y + 1, '切り返し！', '#fde047'); beep(520, .09, 'triangle');
    return true;
  }

  // ---------- 1コマ進める ----------
  function tick(dt) {
    g.t += dt; fxStep(dt);
    if (g.banner) g.banner.t += dt;
    if (g.mode === 'shot') { shotStep(dt); return; }
    if (g.mode === 'lost') { g.wait -= dt; for (const d of g.defs) { d.vx *= .9; d.vy *= .9; } if (g.wait <= 0) { reset(g.stage, true); if (g.auto) g.aTry++; } return; }
    if (g.mode === 'clear' || g.mode === 'all') { g.b.vx *= .94; g.b.vy *= .94; return; }
    const s = ST[g.stage], p = g.p, b = g.b, I = getInput();
    if (g.mode === 'ready') { if (I.m > .1) { g.mode = 'play'; g.banner = null; beep(660, .08); ui(); } else return; }
    g.time += dt; g.fcd = Math.max(0, g.fcd - dt); g.lock = Math.max(0, g.lock - dt);
    if (g.fq > 0) { g.fq -= dt; feint(); }
    // スタミナとダッシュ
    const wantDash = g.dash && I.m > .1 && !g.tired;
    g.dashing = wantDash;
    if (wantDash) { g.stam -= dt / K.STAM_USE; if (g.stam <= 0) { g.stam = 0; g.tired = true; } } else { g.stam = Math.min(1, g.stam + dt / K.STAM_REC); if (g.stam > .35) g.tired = false; }
    const tk = g.auto ? (g.cones.length ? 0 : Math.min(g.touch, 1)) : g.touch, vmax = (wantDash ? K.VDASH : K.VRUN) * K.TSPD[tk];
    // 選手：ボールが足もとからはなれていたら、まずボールへ
    let pb = Math.hypot(b.x - p.x, b.y - p.y), wx, wy;
    if (pb > K.RT) { const f = (I.m > .1 ? vmax : K.VRUN * .7) / pb; wx = (b.x - p.x) * f; wy = (b.y - p.y) * f; }
    else { wx = I.x * vmax * I.m; wy = I.y * vmax * I.m; }
    let ax = wx - p.vx, ay = wy - p.vy; const al = Math.hypot(ax, ay), amax = K.PACC * dt;
    if (al > amax) { ax *= amax / al; ay *= amax / al; }
    p.vx += ax; p.vy += ay; p.x += p.vx * dt; p.y += p.vy * dt;
    p.x = clamp(p.x, -HW - 1, HW + 1); p.y = Math.max(-1.5, p.y);
    const ps = Math.hypot(p.vx, p.vy); if (ps > .3) p.face = Math.atan2(p.vx, p.vy); g.runPh += ps * dt * 2.6;
    // タッチ（追いつくたびに前へおし出す）
    pb = Math.hypot(b.x - p.x, b.y - p.y);
    if (pb <= K.RT) {
      if (I.m < .1) { const k = Math.exp(-9 * dt); b.vx *= k; b.vy *= k; }
      else {
        const along = b.vx * I.x + b.vy * I.y;
        if (along < ps * .92 || along < 1) {
          const u = Math.max(ps, 1.6) + K.TEXT[tk] * (wantDash ? 1.2 : 1) * I.m;
          b.vx = I.x * u; b.vy = I.y * u; g.touches++; dust(b.x, b.y, 3, '#d9f99d'); beep(240, .04, 'square', .025);
        }
      }
    }
    const bs = Math.hypot(b.vx, b.vy);
    if (bs > 0) { const ns = Math.max(0, bs - K.BDEC * dt); b.vx *= ns / bs; b.vy *= ns / bs; }
    const by0 = b.y; b.x += b.vx * dt; b.y += b.vy * dt; b.roll += bs * dt; if (b.y < -1.5) { b.y = -1.5; b.vy = 0; }
    g.hist.push([b.x, b.y, b.vx, b.vy]); if (g.hist.length > HZ * 1.5) g.hist.shift();
    if (bs > 1 && (g.hist.length & 3) === 0) { TRAIL.push([b.x, b.y, 0]); if (TRAIL.length > 26) TRAIL.shift(); }
    if (wantDash && !calm() && Math.random() < .5) PT.push({ x: p.x + (Math.random() - .5) * .8, y: p.y, vx: -p.vx * .4, vy: -p.vy * .4, life: .28, max: .28, type: 'line', col: '#ffffff' });

    // コーン
    for (const c of g.cones) {
      if (!c.fall && (Math.hypot(b.x - c.x, b.y - c.y) < .3 || Math.hypot(p.x - c.x, p.y - c.y) < .36)) { c.fall = .01; g.hits++; g.time += K.CONE_PEN; pop(c.x, c.y + .8, '+' + K.CONE_PEN + '秒', '#fca5a5'); beep(150, .12, 'sawtooth', .04); if (!calm()) g.shake = .18; }
      if (!c.done && by0 < c.y && b.y >= c.y) {
        c.done = true;
        if ((b.x - c.x) * c.side < .15) { g.miss++; g.time += K.MISS_PEN; c.ok = -1; pop(c.x, c.y + .8, '反対がわ！ +' + K.MISS_PEN + '秒', '#fca5a5'); beep(150, .12, 'sawtooth', .04); }
        else { c.ok = 1; pop(c.x + c.side * 1.2, c.y + .4, 'OK', '#bbf7d0'); beep(880, .05); }
      }
    }
    // ディフェンダー
    for (const d of g.defs) defStep(d, dt);
    if (g.mode !== 'play') return;
    // 線から出た
    if (Math.abs(b.x) > HW) { lose('ボールが横の線から出た'); return; }
    // ゴール
    if (s.goal ? Math.hypot(b.x, b.y - (s.L - K.PM)) < K.ZONE : b.y >= s.L) clear();
  }
  function seen(re) { const h = g.hist; return h[Math.max(0, h.length - 1 - Math.round(re * HZ))]; }
  function defStep(d, dt) {
    const b = g.b, p = g.p; d.alert = Math.max(0, d.alert - dt);
    const sp0 = Math.hypot(d.vx, d.vy); d.ph += sp0 * dt * 2.6;
    if (d.st === 'out') { d.vx *= Math.exp(-4 * dt); d.vy *= Math.exp(-4 * dt); d.x += d.vx * dt; d.y += d.vy * dt; return; }
    const sv = seen(d.re); if (!sv) return;
    d.sx = sv[0]; d.sy = sv[1];
    if (d.st === 'wait') { if (sv[1] > d.y - K.AWARE) { d.st = 'jockey'; d.alert = .7; } else return; }
    let tx, ty, sp, jk = false;
    if (d.st === 'beaten') { tx = sv[0]; ty = sv[1]; sp = d.v * K.CHASE; d.bt += dt; if (d.bt > K.GIVEUP) d.st = 'out'; }
    else {
      const d0 = Math.hypot(sv[0] - d.x, sv[1] - d.y), lead = d.re + Math.min(.4, .45 * d0 / d.v);
      const lx = clamp(sv[0] + sv[2] * lead, -HW, HW), ly = sv[1] + sv[3] * lead, dl = Math.hypot(lx - d.x, ly - d.y);
      if (d0 > K.LUNGE) { jk = true; tx = lx; ty = ly + K.KEEP; sp = d.v * K.JOCK; } else { tx = lx; ty = ly; sp = d.v; }
    }
    let dx = tx - d.x, dy = ty - d.y; const L = Math.hypot(dx, dy) || 1, f = Math.min(1, L / .4);
    let wx = dx / L * sp * f, wy = dy / L * sp * f;
    if (jk) { wx = clamp(dx / .5, -1, 1) * sp; wy = clamp(dy / 1.5, -1, 1) * K.ADV; }   // 待つとき：横は合わせる、前後はじりじり
    let ax = wx - d.vx, ay = wy - d.vy; const al = Math.hypot(ax, ay), amax = K.DA * dt;
    if (al > amax) { ax *= amax / al; ay *= amax / al; }
    d.vx += ax; d.vy += ay; d.x += d.vx * dt; d.y += d.vy * dt;
    const fx = b.x - d.x, fy = b.y - d.y; d.face = Math.atan2(fx, fy);
    // 体がぶつかったら少しおし返す
    const pd = Math.hypot(p.x - d.x, p.y - d.y); if (pd < .75 && pd > 1e-6) { const k = (.75 - pd) / pd; p.x += (p.x - d.x) * k * .5; p.y += (p.y - d.y) * k * .5; p.vx *= .9; p.vy *= .9; }
    if (g.mode !== 'play') return;
    // ボールを取る：足がとどくはんいで、選手より先にボールにさわれたとき
    const db = Math.hypot(fx, fy), pb = Math.hypot(b.x - p.x, b.y - p.y);
    if (db < K.STEAL0 || (db < K.REACH && db < pb - .1)) { d.alert = 1; lose('ディフェンダーにボールを取られた', d); return; }
    if (d.st === 'jockey' && b.y > d.y + K.PASSY && p.y > d.y) {
      d.st = 'beaten'; g.beat++; pop(d.x, d.y + 1.2, g.beat + '人ぬいた！', '#fde047', 1.3); beep(990, .12, 'triangle'); beep(1320, .18, 'triangle');
      if (g.optSlow && !calm() && !g.auto) g.slow = .5; ui();
    }
  }
  function lose(why, d) {
    g.mode = 'lost'; g.wait = 1.5; g.lost++; g.why = why; g.banner = { text: '取られた…', sub: why + '。もう一度！', t: 0, col: '#fecaca' };
    if (why.indexOf('線') >= 0) g.banner.text = 'ラインアウト';
    if (d) { g.b.vx = d.vx * 1.2; g.b.vy = -3; }
    if (!calm()) g.shake = .35; beep(130, .25, 'sawtooth', .05); ui();
  }
  function stageScore() { const s = ST[g.stage]; return Math.max(0, K.SC_CLEAR + g.beat * K.SC_BEAT + Math.max(0, Math.round((s.par - g.time) * K.SC_T)) - g.lost * K.SC_LOST); }
  function clear() {
    const s = ST[g.stage];
    if (s.goal && !g.shot) { g.mode = 'shot'; const side = g.keeper.x > 0 ? -1 : 1; g.shot = { t: 0, x0: g.b.x, y0: g.b.y, x1: side * 2.6, y1: s.L + 1.1, side }; g.keeper.dive = -side; beep(300, .1, 'square', .05); return; }
    finishStage();
  }
  function finishStage() {
    const n = g.stage, sc = stageScore(); g.sc[n] = sc; g.last = { stage: n, time: r3(g.time), beat: g.beat, score: sc, lost: g.lost, hits: g.hits, miss: g.miss, touches: g.touches };
    if (!g.best.st[n] || g.time < g.best.st[n]) g.best.st[n] = r3(g.time);
    const fin = n === ST.length - 1 && allDone();
    g.mode = fin ? 'all' : 'clear'; g.lost = 0;
    if (allDone() && total() > g.best.score) { g.best.score = total(); }
    saveBest();
    g.banner = { text: fin ? '全ステージ クリア！' : 'クリア！', sub: g.time.toFixed(1) + '秒・' + g.beat + '人ぬき・' + sc + '点', t: 0, col: '#fef08a' };
    confetti(fin ? 140 : 70); beep(784, .12); setTimeout(() => beep(1047, .2), 120); ui();
  }
  function shotStep(dt) {
    const S = g.shot, s = ST[g.stage]; S.t += dt; const u = clamp(S.t / .55, 0, 1);
    g.b.x = lerp(S.x0, S.x1, u); g.b.y = lerp(S.y0, S.y1, u); g.b.roll += 14 * dt; g.b.vx = 0; g.b.vy = 0;
    if (u >= 1 && !S.in) { S.in = true; g.net = 1; beep(200, .2, 'triangle', .06); if (!calm()) g.shake = .25; }
    if (S.t > 1.0) finishStage();
  }

  // ---------- 演出 ----------
  function dust(x, y, n, col) { if (calm()) n = Math.min(n, 2); for (let i = 0; i < n; i++) { const a = Math.random() * 6.283, v = .6 + Math.random() * 1.6; PT.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, life: .45, max: .45, type: 'dust', col }); } }
  function pop(x, y, txt, col, sz) { PT.push({ x, y, vx: 0, vy: 1.1, life: 1.1, max: 1.1, type: 'txt', txt, col, sz: sz || 1 }); }
  function confetti(n) { if (calm()) return; const cols = ['#fde047', '#38bdf8', '#f472b6', '#4ade80', '#fb923c', '#ffffff']; for (let i = 0; i < n; i++) CF.push({ x: Math.random(), y: -Math.random() * .3, vx: (Math.random() - .5) * .25, vy: .25 + Math.random() * .45, r: Math.random() * 6.283, vr: (Math.random() - .5) * 9, c: cols[i % cols.length], s: 4 + Math.random() * 5, life: 3.2 }); }
  function fxStep(dt) {
    for (let i = PT.length - 1; i >= 0; i--) { const q = PT[i]; q.life -= dt; q.x += q.vx * dt; q.y += q.vy * dt; if (q.life <= 0) PT.splice(i, 1); }
    for (const t of TRAIL) t[2] += dt;
    for (const c of g.cones) if (c.fall > 0 && c.fall < 1) c.fall = Math.min(1, c.fall + dt * 5);
    g.net = Math.max(0, g.net - dt * 1.2);
    g.keeper.x = g.keeper.dive ? lerp(g.keeper.x, g.keeper.dive * 2.4, 1 - Math.exp(-6 * dt)) : Math.sin(g.t * 1.3) * 1.5;
  }

  // ---------- 絵 ----------
  const cv = $('view3d');
  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 400, d = Math.min(2, window.devicePixelRatio || 1);
    const pw = Math.round(w * d), ph = Math.round(h * d);
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    const x = c.getContext('2d'); x.setTransform(d, 0, 0, d, 0, 0); return [w, h, x];
  }
  function rr(c, x, y, w, h, r) { c.beginPath(); if (c.roundRect) c.roundRect(x, y, w, h, r); else c.rect(x, y, w, h); }
  function pill(c, W, Hh, text, x, y, align, col, size, bg) {
    size = size || 12; c.font = `800 ${size}px ${FONT}`; c.textBaseline = 'middle';
    const tw = c.measureText(text).width, w = tw + 14, hh = size + 10;
    const x0 = clamp(align === 'c' ? x - w / 2 : align === 'r' ? x - w : x, 3, Math.max(3, W - w - 3)), y0 = clamp(y - hh / 2, 3, Hh - hh - 3);
    c.fillStyle = bg || 'rgba(15,23,42,.72)'; rr(c, x0, y0, w, hh, hh / 2); c.fill();
    c.fillStyle = col || '#f8fafc'; c.textAlign = 'left'; c.fillText(text, x0 + 7, y0 + hh / 2 + .5);
  }
  let W = 600, Hh = 400, S = 20, c2 = null, shx = 0, shy = 0;
  const X = x => W / 2 + x * S + shx, Y = y => Hh * .76 - (y - g.camY) * S + shy;
  function man(c, x, y, R, face, col, col2, ph, speed, tired) {
    const sw = speed > .3 ? Math.sin(ph) : 0;
    c.fillStyle = 'rgba(0,0,0,.28)'; c.beginPath(); c.ellipse(x + R * .25, y + R * .3, R * 1.05, R * .8, 0, 0, 6.283); c.fill();
    c.save(); c.translate(x, y); c.rotate(face);
    c.fillStyle = '#1f2937';
    c.beginPath(); c.ellipse(-R * .42, -sw * R * .75, R * .26, R * .42, 0, 0, 6.283); c.fill();
    c.beginPath(); c.ellipse(R * .42, sw * R * .75, R * .26, R * .42, 0, 0, 6.283); c.fill();
    c.fillStyle = col2; c.beginPath(); c.ellipse(-R * .95, sw * R * .35, R * .24, R * .3, 0, 0, 6.283); c.fill(); c.beginPath(); c.ellipse(R * .95, -sw * R * .35, R * .24, R * .3, 0, 0, 6.283); c.fill();
    c.fillStyle = col; c.strokeStyle = 'rgba(0,0,0,.35)'; c.lineWidth = 1; c.beginPath(); c.ellipse(0, 0, R * 1.02, R * .62, 0, 0, 6.283); c.fill(); c.stroke();
    c.fillStyle = 'rgba(255,255,255,.55)'; c.fillRect(-R * .12, -R * .6, R * .24, R * 1.2);
    c.fillStyle = '#f5d0a9'; c.beginPath(); c.arc(0, -R * .08, R * .44, 0, 6.283); c.fill();
    c.fillStyle = '#3f2a14'; c.beginPath(); c.arc(0, R * .02, R * .44, .15, Math.PI - .15); c.fill();
    c.restore();
    if (tired) { c.font = `800 ${Math.round(R * 1.2)}px ${FONT}`; c.textAlign = 'center'; c.fillStyle = '#bae6fd'; c.fillText('💦', x + R * 1.3, y - R); }
  }
  function ball(c, x, y, r, roll) {
    c.fillStyle = 'rgba(0,0,0,.3)'; c.beginPath(); c.ellipse(x + r * .35, y + r * .45, r, r * .8, 0, 0, 6.283); c.fill();
    c.fillStyle = '#fff'; c.strokeStyle = '#111827'; c.lineWidth = 1; c.beginPath(); c.arc(x, y, r, 0, 6.283); c.fill(); c.stroke();
    c.save(); c.beginPath(); c.arc(x, y, r, 0, 6.283); c.clip(); c.fillStyle = '#111827';
    const a = roll / K.BALLR * .35, off = ((roll * 3) % 2 - 1) * r;
    for (let i = 0; i < 5; i++) { const q = a + i * 1.2566; c.beginPath(); c.arc(x + Math.cos(q) * r * .72, y + Math.sin(q) * r * .72, r * .27, 0, 6.283); c.fill(); }
    c.beginPath(); c.arc(x + off * .15, y, r * .3, 0, 6.283); c.fill(); c.restore();
  }
  const draw = () => { };   // 大きな画面は 3D（view3d.js）

  // ---------- 画面の文字 ----------
  function ui() {
    const s = ST[g.stage];
    $('rTimeS').textContent = '目標 ' + s.par + '秒（設定）';
    $('rBeat').textContent = g.beat + '人'; $('rBeatS').textContent = s.defs.length ? 'このステージは' + s.defs.length + '人' : 'コーン ' + g.cones.filter(c => c.ok > 0).length + '/' + g.cones.length + '本';
    $('rScore').textContent = total() + '点'; $('rScoreS').textContent = g.sc.map((v, i) => (i + 1) + ':' + (v == null ? '—' : v)).join('　');
    $('rBest').textContent = g.best.score ? g.best.score + '点' : '—';
    $('rBestS').textContent = g.best.st[g.stage] ? 'ステージ' + (g.stage + 1) + ' 最速 ' + g.best.st[g.stage].toFixed(1) + '秒' : 'この端末に保存';
    document.querySelectorAll('#sdStage button').forEach(b => { const i = +b.dataset.s; b.classList.toggle('on', i === g.stage); b.textContent = (g.sc[i] != null ? '✅ ' : '') + (i + 1) + ' ' + ST[i].n; });
    document.querySelectorAll('#sdTouch button').forEach(b => b.classList.toggle('on', +b.dataset.k === g.touch));
    $('sdNext').style.display = (g.mode === 'clear' && g.stage < ST.length - 1) ? '' : 'none';
    $('sdAuto').textContent = g.auto ? '■ お手本を止める' : '🤖 お手本プレー';
    let m;
    if (g.mode === 'ready') m = 'ステージ' + (g.stage + 1) + '「' + s.n + '」。' + (s.cones.length ? 'コーンを、矢印のがわを通ってジグザグにぬけます。コーンに当たると+' + K.CONE_PEN + '秒、反対がわを通ると+' + K.MISS_PEN + '秒。' : s.goal ? 'ディフェンダー3人をかわして、キーパーの前の黄色い円までボールを運びます。' : 'ディフェンダー' + s.defs.length + '人をかわして、ゴールの線までボールを運びます。');
    else if (g.mode === 'play') m = 'ドリブル中…　相手が近づいたら、↩ フェイント → 💨 ダッシュ。';
    else if (g.mode === 'lost') m = g.why + '。相手より先にボールにさわれる間合いで、切り返してみましょう。';
    else if (g.last) { const L = g.last; m = (g.mode === 'all' ? '全ステージ クリア！ 合計 ' + total() + '点。' : 'ステージ' + (L.stage + 1) + ' クリア！ ') + 'タイム ' + L.time.toFixed(1) + '秒・' + L.beat + '人ぬき・タッチ ' + L.touches + '回・' + L.score + '点（クリア' + K.SC_CLEAR + '＋ぬいた人数×' + K.SC_BEAT + '＋目標より早い1秒ごとに' + K.SC_T + '−取られた回数×' + K.SC_LOST + '）'; }
    $('sdNote').textContent = m || '';
  }
  let lastT = '';
  function hud() { const t = g.time.toFixed(1) + '秒'; if (t !== lastT) { lastT = t; $('rTime').textContent = t; } const f = $('sdFeint'); f.classList.toggle('cd', g.fcd > 0); $('sdDash').classList.toggle('on', g.dashing); }

  // ---------- 操作 ----------
  const stopAuto = () => { if (g.auto) { g.auto = false; g.dash = false; ui(); } };
  function pos(e) { const r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; }
  GM.hook = el => {   // 3Dの画面に、指の操作をつなぐ
    el.addEventListener('pointerdown', e => { if (inp.id !== null || GM.busy) return; stopAuto(); inp.id = e.pointerId; try { el.setPointerCapture(e.pointerId); } catch (_) {} const q = pos(e); inp.sx = inp.cx = q[0]; inp.sy = inp.cy = q[1]; el.focus({ preventScroll: true }); e.preventDefault(); });
    el.addEventListener('pointermove', e => { if (e.pointerId !== inp.id) return; const q = pos(e); inp.cx = q[0]; inp.cy = q[1]; e.preventDefault(); });
    const up = e => { if (e.pointerId === inp.id) inp.id = null; };
    el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up); el.addEventListener('lostpointercapture', up); el.addEventListener('contextmenu', e => e.preventDefault());
  };
  const KEYS = ['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'w', 'a', 's', 'd'];
  const inGame = () => { const a = document.activeElement; return !!a && $('view3d').contains(a); };
  window.addEventListener('keydown', e => {
    if (!inGame()) return;
    const k = e.key.length === 1 ? e.key.toLowerCase() : e.key;
    if (KEYS.indexOf(k) >= 0) { stopAuto(); inp.keys[k] = true; e.preventDefault(); }
    else if (k === ' ') { if (!e.repeat) feint(); e.preventDefault(); }
    else if (k === 'Shift') g.dash = true;
  });
  window.addEventListener('keyup', e => { const k = e.key.length === 1 ? e.key.toLowerCase() : e.key; if (KEYS.indexOf(k) >= 0) inp.keys[k] = false; else if (k === 'Shift') g.dash = false; });
  window.addEventListener('blur', () => { inp.keys = {}; g.dash = false; inp.id = null; });
  const dashBtn = $('sdDash'), feintBtn = $('sdFeint');
  dashBtn.addEventListener('pointerdown', e => { stopAuto(); g.dash = true; try { dashBtn.setPointerCapture(e.pointerId); } catch (_) {} e.preventDefault(); });
  ['pointerup', 'pointercancel', 'lostpointercapture'].forEach(n => dashBtn.addEventListener(n, () => { if (!g.auto) g.dash = false; }));
  feintBtn.addEventListener('pointerdown', e => { stopAuto(); feint(); e.preventDefault(); });
  [dashBtn, feintBtn].forEach(b => { b.addEventListener('contextmenu', e => e.preventDefault()); b.addEventListener('keydown', e => { if (e.key === 'Enter') { if (b === feintBtn) feint(); e.preventDefault(); } }); });
  ST.forEach((s, i) => { const b = document.createElement('button'); b.type = 'button'; b.dataset.s = i; b.addEventListener('click', () => reset(i)); $('sdStage').appendChild(b); });
  document.querySelectorAll('#sdTouch button').forEach(b => b.addEventListener('click', () => { g.touch = +b.dataset.k; ui(); }));
  $('sdNext').addEventListener('click', () => { if (g.stage < ST.length - 1) reset(g.stage + 1); GM.el?.focus({ preventScroll: true }); });
  $('sdRetry').addEventListener('click', () => { g.lost = 0; reset(g.stage); });
  $('sdAuto').addEventListener('click', () => { if (g.auto) { stopAuto(); return; } g.lost = 0; reset(g.stage); g.auto = true; g.aTry = 0; ui(); });
  $('oGhost').addEventListener('change', e => g.ghost = e.target.checked);
  $('oSlow').addEventListener('change', e => g.optSlow = e.target.checked);

  // ---------- 実験モード ----------
  const ex = { speed: 5.3, cutAngle: 40, react: .23, gap: 5.5, t: 0, hold: 0, r: null, map: null, mapKey: '' };
  const cvE = $('sdEx'), cvM = $('sdMap');
  const GX = [1, 8], GY = [5, 80], MC = 56, MR = 50;
  function exRead() { ex.cutAngle = +$('xCut').value; ex.speed = +$('xSpeed').value; ex.react = +$('xReact').value; ex.gap = +$('xGap').value; exCalc(); }
  function exCalc() {
    const r = ex.r = duel(ex); ex.t = 0; ex.hold = 0;
    $('vCut').textContent = ex.cutAngle + '°'; $('vSpeed').textContent = '秒速' + ex.speed.toFixed(1) + 'm（時速' + (ex.speed * 3.6).toFixed(1) + 'km）';
    $('vReact').textContent = ex.react.toFixed(2) + '秒'; $('vGap').textContent = ex.gap.toFixed(1) + 'm';
    $('eRes').textContent = r.pass ? 'ぬける！' : '取られる'; $('eRes').style.color = r.pass ? '#15803d' : '#b91c1c';
    $('eResS').textContent = r.pass ? 'よゆう ' + r.margin.toFixed(2) + 'm' : (ex.gap <= K.REACH ? '近すぎて足がとどく' : 'あと ' + (-r.margin).toFixed(2) + 'm 足りない');
    $('eRd').textContent = r.reactDist.toFixed(2) + 'm'; $('eRdS').textContent = ex.speed.toFixed(1) + '×' + ex.react.toFixed(2);
    $('eLat').textContent = r.lateral.toFixed(2) + 'm'; $('eMv').textContent = r.defTime.toFixed(2) + '秒'; $('eMvS').textContent = 'そのあいだに ' + r.defMoved.toFixed(2) + 'm 動ける';
    $('exNote').textContent = '相手が反応するまでの' + ex.react.toFixed(2) + '秒で、あなたは ' + ex.speed.toFixed(1) + '×' + ex.react.toFixed(2) + '＝' + r.reactDist.toFixed(2) + 'm 進みます。相手の横に着くまで' + r.T.toFixed(2) + '秒。相手が動けるのは、のこりの' + r.defTime.toFixed(2) + '秒だけです。' +
      (r.pass ? 'いちばん近づいたときも、足がとどくはんいの ' + r.margin.toFixed(2) + 'm 外にいるので、ぬけます。' : (ex.gap <= K.REACH ? '間合いが近すぎて、はじめから足がとどいてしまいます。' : '切り返してから' + r.tMin.toFixed(2) + '秒後に、足がとどくはんいに入ってしまいます。反応時間を長くするか、間合い・角度・速さを変えてみましょう。'));
    drawMap(); drawEx();
  }
  function drawEx() {
    const f = fit(cvE), w = f[0], h = f[1], c = f[2], r = ex.r, th = rad(ex.cutAngle), sn = Math.sin(th), cs = Math.cos(th);
    const t = Math.min(ex.t, r.T), px = ex.speed * t * sn, py = ex.speed * t * cs, mv = defMoved(t - ex.react), reach = K.REACH + mv;
    const hw = Math.max(r.lateral + 1.6, K.REACH + r.defMoved + .8, 3.2), top = ex.gap + Math.max(1.6, K.REACH + r.defMoved * .6), bot = -1.8;
    const s = Math.min(w / (2 * hw), h / (top - bot)), ox = w / 2, oy = h - (0 - bot) * s - (h - (top - bot) * s) / 2;
    const Xe = x => ox + x * s, Ye = y => oy - y * s;
    c.fillStyle = '#1d7a3a'; c.fillRect(0, 0, w, h);
    c.strokeStyle = 'rgba(255,255,255,.1)'; c.lineWidth = 1; c.beginPath();
    for (let m = -Math.ceil(hw); m <= Math.ceil(hw); m++) { c.moveTo(Xe(m), 0); c.lineTo(Xe(m), h); }
    for (let m = Math.floor(bot); m <= Math.ceil(top); m++) { c.moveTo(0, Ye(m)); c.lineTo(w, Ye(m)); }
    c.stroke();
    // 1mの目もり
    c.strokeStyle = '#fff'; c.lineWidth = 2; c.beginPath(); c.moveTo(10, h - 12); c.lineTo(10 + s, h - 12); c.moveTo(10, h - 16); c.lineTo(10, h - 8); c.moveTo(10 + s, h - 16); c.lineTo(10 + s, h - 8); c.stroke();
    c.font = `700 11px ${FONT}`; c.fillStyle = '#fff'; c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillText('1m', 14 + s, h - 12);
    // 相手の横の線
    c.strokeStyle = 'rgba(255,255,255,.5)'; c.setLineDash([5, 5]); c.lineWidth = 1.5; c.beginPath(); c.moveTo(0, Ye(ex.gap)); c.lineTo(w, Ye(ex.gap)); c.stroke();
    // まっすぐ行った場合
    c.strokeStyle = 'rgba(255,255,255,.35)'; c.beginPath(); c.moveTo(Xe(0), Ye(bot)); c.lineTo(Xe(0), Ye(ex.gap)); c.stroke(); c.setLineDash([]);
    // 足がとどくはんい
    c.fillStyle = r.pass ? 'rgba(239,68,68,.22)' : 'rgba(239,68,68,.38)'; c.strokeStyle = '#fecaca'; c.lineWidth = 1.5; c.beginPath(); c.arc(Xe(0), Ye(ex.gap), reach * s, 0, 6.283); c.fill(); c.stroke();
    c.strokeStyle = 'rgba(254,202,202,.7)'; c.setLineDash([3, 3]); c.beginPath(); c.arc(Xe(0), Ye(ex.gap), K.REACH * s, 0, 6.283); c.stroke(); c.setLineDash([]);
    // 道すじ
    const ex1 = r.T * ex.speed * sn, ey1 = ex.gap;
    c.strokeStyle = '#93c5fd'; c.lineWidth = 3; c.beginPath(); c.moveTo(Xe(0), Ye(bot)); c.lineTo(Xe(0), Ye(0)); c.lineTo(Xe(ex1), Ye(ey1)); c.stroke();
    const rd = Math.min(r.reactDist, r.T * ex.speed);
    c.strokeStyle = '#fde047'; c.lineWidth = 6; c.lineCap = 'round'; c.beginPath(); c.moveTo(Xe(0), Ye(0)); c.lineTo(Xe(rd * sn), Ye(rd * cs)); c.stroke(); c.lineCap = 'butt';
    // 角度
    c.strokeStyle = '#fff'; c.lineWidth = 1.5; c.beginPath(); c.arc(Xe(0), Ye(0), 22, -Math.PI / 2, -Math.PI / 2 + th); c.stroke();
    // 人
    const dd = Math.hypot(px, py - ex.gap) || 1, k = Math.min(mv, Math.max(0, dd - .4)) / dd, dxp = px * k, dyp = ex.gap + (py - ex.gap) * k;
    const R = clamp(.42 * s, 7, 16);
    man(c, Xe(dxp), Ye(dyp), R, Math.atan2(px - dxp, py - dyp), '#dc2626', '#fecaca', t * 14, mv > 0 ? 2 : 0, false);
    man(c, Xe(px), Ye(py), R, th, '#2563eb', '#bfdbfe', t * 16, 2, false);
    ball(c, Xe(px + sn * .45), Ye(py + cs * .45), Math.max(4, R * .45), t * ex.speed);
    if (t < ex.react) pill(c, w, h, '？ まだ反応できない', Xe(0), Ye(ex.gap) - R * 2.4, 'c', '#1e3a8a', 11, 'rgba(255,255,255,.92)');
    pill(c, w, h, '反応までに ' + r.reactDist.toFixed(2) + 'm', Xe(rd * sn) + 10, Ye(rd * cs * .5), 'l', '#422006', 11, 'rgba(253,224,71,.95)');
    pill(c, w, h, '間合い ' + ex.gap.toFixed(1) + 'm', Xe(0) - 8, Ye(ex.gap / 2), 'r', '#fff', 11);
    pill(c, w, h, t.toFixed(2) + '秒', w - 8, 16, 'r', '#fff', 12);
    const done = ex.t >= r.T || (!r.pass && ex.t >= r.tMin);
    if (done || calm()) pill(c, w, h, r.pass ? '⭕ ぬけた！（よゆう ' + r.margin.toFixed(2) + 'm）' : '✖ 取られた', w / 2, 16, 'c', r.pass ? '#052e16' : '#fff', 13, r.pass ? 'rgba(134,239,172,.95)' : 'rgba(185,28,28,.95)');
  }
  function drawMap() {
    const f = fit(cvM), w = f[0], h = f[1], c = f[2], key = ex.speed + '|' + ex.react;
    if (ex.mapKey !== key) {
      ex.mapKey = key; ex.map = [];
      for (let j = 0; j < MR; j++) for (let i = 0; i < MC; i++) ex.map.push(duel({ speed: ex.speed, react: ex.react, gap: lerp(GX[0], GX[1], (i + .5) / MC), cutAngle: lerp(GY[0], GY[1], (j + .5) / MR) }, 70).margin);
    }
    const L = 38, B = 30, T = 10, Rr = 10, pw = w - L - Rr, ph = h - T - B;
    c.fillStyle = '#0f172a'; c.fillRect(0, 0, w, h);
    for (let j = 0; j < MR; j++) for (let i = 0; i < MC; i++) {
      const m = ex.map[j * MC + i], a = clamp(Math.abs(m) / 1.2, 0, 1);
      c.fillStyle = m > 0 ? `rgb(${Math.round(lerp(187, 22, a))},${Math.round(lerp(247, 163, a))},${Math.round(lerp(208, 74, a))})` : `rgb(${Math.round(lerp(254, 185, a))},${Math.round(lerp(202, 28, a))},${Math.round(lerp(202, 28, a))})`;
      c.fillRect(L + pw * i / MC, T + ph * (1 - (j + 1) / MR), pw / MC + .6, ph / MR + .6);
    }
    c.font = `700 11px ${FONT}`; c.fillStyle = '#e2e8f0'; c.textBaseline = 'middle'; c.textAlign = 'center';
    for (let v = GX[0]; v <= GX[1]; v++) c.fillText(v + 'm', L + pw * (v - GX[0]) / (GX[1] - GX[0]), h - B + 10);
    c.fillText('間合い（切り返すときのきょり）', L + pw / 2, h - 7);
    c.textAlign = 'right'; for (let v = 20; v <= 80; v += 20) c.fillText(v + '°', L - 5, T + ph * (1 - (v - GY[0]) / (GY[1] - GY[0])));
    c.save(); c.translate(10, T + ph / 2); c.rotate(-Math.PI / 2); c.textAlign = 'center'; c.fillText('切り返しの角度', 0, 0); c.restore();
    const mx = L + pw * clamp((ex.gap - GX[0]) / (GX[1] - GX[0]), 0, 1), my = T + ph * (1 - clamp((ex.cutAngle - GY[0]) / (GY[1] - GY[0]), 0, 1));
    c.strokeStyle = 'rgba(15,23,42,.6)'; c.lineWidth = 1; c.beginPath(); c.moveTo(mx, T); c.lineTo(mx, T + ph); c.moveTo(L, my); c.lineTo(L + pw, my); c.stroke();
    c.fillStyle = '#fff'; c.strokeStyle = '#0f172a'; c.lineWidth = 2.5; c.beginPath(); c.arc(mx, my, 7, 0, 6.283); c.fill(); c.stroke();
    ex.box = [L, T, pw, ph];
  }
  ['xCut', 'xSpeed', 'xReact', 'xGap'].forEach(id => $(id).addEventListener('input', exRead));
  $('xPlay').addEventListener('click', () => { ex.t = 0; ex.hold = 0; ex.force = true; });
  cvM.addEventListener('click', e => {
    if (!ex.box) return; const r = cvM.getBoundingClientRect(), u = (e.clientX - r.left - ex.box[0]) / ex.box[2], v = 1 - (e.clientY - r.top - ex.box[1]) / ex.box[3];
    if (u < -.05 || u > 1.05 || v < -.05 || v > 1.05) return;
    $('xGap').value = lerp(GX[0], GX[1], clamp(u, 0, 1)).toFixed(1); $('xCut').value = Math.round(lerp(GY[0], GY[1], clamp(v, 0, 1))); exRead();
  });
  function exStep(dt) {
    const r = ex.r; if (!r) return;
    if (calm() && !ex.force) { if (ex.t !== r.T) { ex.t = r.T; drawEx(); } return; }
    const end = r.pass ? r.T : r.tMin;
    if (ex.t < end) { ex.t = Math.min(end, ex.t + dt * .55); drawEx(); }
    else { ex.hold += dt; if (ex.hold > 1.8) { ex.hold = 0; if (calm()) { ex.force = false; } else ex.t = 0; } }
  }

  // ---------- シェア ----------
  function shareText() {
    if (allDone()) return '⚽ サッカー ドリブルゲームで全' + ST.length + 'ステージ クリア！ 合計 ' + total() + '点。ぬけるかどうかは「速さ×相手の反応時間」で決まる。';
    if (g.last) return '⚽ サッカー ドリブルゲーム ステージ' + (g.last.stage + 1) + '「' + ST[g.last.stage].n + '」を' + g.last.time.toFixed(1) + '秒でクリア（' + g.last.beat + '人ぬき・' + g.last.score + '点）。';
    return '⚽ サッカー ドリブルゲーム。実験モード：秒速' + ex.speed.toFixed(1) + 'm・切り返し' + ex.cutAngle + '°・相手の反応' + ex.react.toFixed(2) + '秒・間合い' + ex.gap.toFixed(1) + 'm → ' + (ex.r && ex.r.pass ? 'ぬける' : '取られる') + '。';
  }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }

  // ---------- ループ ----------
  let prev = 0, acc = 0, vis = true;
  if ('IntersectionObserver' in window) new IntersectionObserver(es => { vis = es[0].isIntersecting; }).observe($('view3d'));
  function camStep(dt) { const want = Math.max(0, g.p.y - 1.5); g.camY = lerp(g.camY, want, 1 - Math.exp(-6 * dt)); }
  function frame(dtR) {   // 3Dの1コマごとに呼ばれる
    if (document.hidden) return;
    const ts = g.slow > 0 ? .35 : 1; g.slow = Math.max(0, g.slow - dtR); g.shake = Math.max(0, g.shake - dtR);
    if (!GM.hold) { acc += dtR * ts * (GM.speed ?? 1); let n = 0; while (acc >= DT && n++ < 12) { tick(DT); acc -= DT; } }
    CF.length = 0; camStep(dtR); if (vis) hud();
    exStep(dtR);
  }
  window.addEventListener('resize', () => { draw(); drawMap(); drawEx(); });

  // ---------- はじめる ----------
  reset(0); exRead();
  Object.defineProperties(GM, Object.getOwnPropertyDescriptors({ K, ST, AP, HW, g, PT, inp, ex, reset, feint, tick, frame, getInput, nearestDef, total, allDone, shareText, stopAuto, ui, defMoved, duel, exRead, clamp, calm }));
  window.__t = {
    K, ST, AP, duel(o) { return duel(o); },
    stage(n) { reset(clamp((n | 0) - 1, 0, ST.length - 1)); return g.stage + 1; },
    step(sec) { const n = Math.max(1, Math.round(sec * HZ)); for (let i = 0; i < n; i++) { tick(DT); camStep(DT); } draw(); hud(); return this.s; },
    input(x, y) { const l = Math.hypot(x, y); inp.syn = l > 0 ? { x: x / l, y: y / l, m: Math.min(1, l) } : null; },
    feint() { return feint(); }, dash(on) { g.dash = !!on; }, touch(k) { g.touch = clamp(k | 0, 0, 2); ui(); },
    auto(on) { g.auto = !!on; g.aTry = 0; if (!on) g.dash = false; ui(); },
    // 自動操作でステージ n をクリアできるか（最大 maxSec 秒ぶん進める）
    run(n, maxSec) { reset(clamp((n | 0) - 1, 0, ST.length - 1)); g.lost = 0; g.auto = true; g.aTry = 0; let i = 0, lim = (maxSec || 120) * HZ; while (g.mode !== 'clear' && g.mode !== 'all' && i++ < lim) tick(DT); const ok = g.mode === 'clear' || g.mode === 'all'; g.auto = false; g.dash = false; draw(); ui(); return { stage: n, clear: ok, tries: g.aTry + 1, simSec: r3(i / HZ), last: g.last }; },
    ex(o) { o = o || {}; if (o.speed != null) $('xSpeed').value = o.speed; if (o.cutAngle != null) $('xCut').value = o.cutAngle; if (o.react != null) $('xReact').value = o.react; if (o.gap != null) $('xGap').value = o.gap; exRead(); return ex.r; },
    get s() { return { mode: g.mode, stage: g.stage + 1, time: r3(g.time), beat: g.beat, lost: g.lost, hits: g.hits, miss: g.miss, touches: g.touches, touch: g.touch, stam: r3(g.stam), auto: g.auto, sound: g.sound, calm: calm(),
      p: { x: r3(g.p.x), y: r3(g.p.y), v: r3(Math.hypot(g.p.vx, g.p.vy)) }, b: { x: r3(g.b.x), y: r3(g.b.y), v: r3(Math.hypot(g.b.vx, g.b.vy)) }, gap: r3(Math.hypot(g.b.x - g.p.x, g.b.y - g.p.y)),
      defs: g.defs.map(d => ({ x: r3(d.x), y: r3(d.y), st: d.st })), scores: g.sc.slice(), total: total(), best: JSON.parse(JSON.stringify(g.best)), last: g.last, why: g.why, particles: PT.length, confetti: CF.length, ex: Object.assign({ speed: ex.speed, cutAngle: ex.cutAngle, react: ex.react, gap: ex.gap }, ex.r), share: shareText() }; },
  };
})();
