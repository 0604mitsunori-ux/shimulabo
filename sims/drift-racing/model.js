// 元のページのプログラム（計算・つまみ・グラフ）。scripts/renew_drift_racing.py が作る
export const g = {};
(() => {
  'use strict';
  const K = {"G": 9.80665, "SURF": [{"k": "dry", "name": "かわいた路面", "e": "☀️", "mut": "1.0", "mu": 1.0, "muk": 0.7, "lo": 1.0, "hi": 1.0, "col": "#f97316"}, {"k": "wet", "name": "ぬれた路面", "e": "🌧️", "mut": "0.6", "mu": 0.6, "muk": 0.4, "lo": 0.5, "hi": 0.7, "col": "#0ea5e9"}, {"k": "snow", "name": "雪（ふみかためた雪）", "e": "❄️", "mut": "0.36", "mu": 0.36, "muk": 0.25, "lo": 0.21, "hi": 0.36, "col": "#6366f1"}], "M": 1180.0, "L": 2.6, "A": 1.25, "APK": 8.0, "DRV": 0.75, "FXCAP": 0.92, "BRKF": 0.8, "CRR": 0.015, "CRRG": 0.06, "GRASS": 0.55, "CDA": 0.9, "RHO": 1.2, "DMAX": 1.2, "DMARG": 0.12, "KA": 1.0, "AS_S0": 20.0, "AS_SW": 25.0, "AS_T0": 30.0, "AS_TW": 25.0, "AS_TLO": 0.15, "W": 12.0, "VS": 1, "SEG": [["S", 60], ["A", 30, 90, 1], ["S", 123], ["A", 16, 180, 1], ["S", 40], ["A", 22, 90, -1], ["S", 77], ["A", 45, 90, 1], ["S", 20], ["A", 26, 90, 1], ["S", 60]], "D_ON": 12.0, "D_OFF": 8.0, "D_FULL": 35.0, "D_OVER": 65.0, "D_SPIN": 110.0, "D_VMIN": 7.0, "PTS": 3.0, "LINE": 0.6, "PILOT": {"kg": 0.88, "kd": 0.8, "bt": 24.0, "kb": 0.5, "kt": 4.0, "t0": 0.35, "inn": 4.0, "lo": 0.05, "exit": 8, "vhi": 1.3, "vcut": 1.1, "ov": [{}, {"kd": 0.75, "t0": 0.5, "inn": 2.0, "vcut": 0.95}, {"kd": 0.65, "kt": 2.0, "t0": 0.5, "inn": 2.0, "vcut": 0.95}]}, "B": 1.35, "IZ": 1991.3, "FZR": 5563.387980769231, "FZF": 6008.459019230769, "FMAX": 4172.5, "LEN": 623.5};
  const $ = id => document.getElementById(id);
  const G = K.G, M = K.M, LW = K.L, LA = K.A, LB = K.B, IZ = K.IZ, W = K.W, VS = K.VS, PI = Math.PI;
  const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
  const wrap = a => { while (a > PI) a -= 2 * PI; while (a < -PI) a += 2 * PI; return a; };
  const deg = r => r * 180 / PI, kmh = v => v * 3.6;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  let RM = !!(MQ && MQ.matches);
  // 路面ごとの、横の力の曲線（横すべり角 APK でいちばん大きく、大きくすべると muk/mu 倍まで下がる）
  K.SURF.forEach(s => { s.C = 2 * (PI - Math.asin(s.muk / s.mu)) / PI; s.Bf = Math.tan(PI / (2 * s.C)) / (K.APK * PI / 180); });
  const vmax = (mu, r) => Math.sqrt(mu * G * r);

  // ---------- コース ----------
  const TR = (() => {
    const P = [], corners = []; let x = 0, y = 0, h = 0, s = 0, ci = 0;
    for (const sg of K.SEG) {
      if (sg[0] === 'S') { for (let i = 0; i < sg[1]; i++) { P.push({ x, y, h, k: 0, ci: -1, s }); x += Math.cos(h); y += Math.sin(h); s += 1; } }
      else {
        const R = sg[1], dir = sg[3], len = R * sg[2] * PI / 180, n = Math.round(len), ds = len / n, dh = dir * ds / R, i0 = P.length;
        for (let i = 0; i < n; i++) { P.push({ x, y, h, k: dir / R, ci, s }); x += Math.cos(h + dh / 2) * ds; y += Math.sin(h + dh / 2) * ds; h += dh; s += ds; }
        corners.push({ no: ci + 1, R, dir, deg: sg[2], i0, i1: P.length - 1 }); ci++;
      }
    }
    const n = P.length;
    let X0 = 1e9, X1 = -1e9, Y0 = 1e9, Y1 = -1e9;
    P.forEach(p => { X0 = Math.min(X0, p.x); X1 = Math.max(X1, p.x); Y0 = Math.min(Y0, p.y); Y1 = Math.max(Y1, p.y); });
    return { P, corners, n, len: s, X0: X0 - 30, X1: X1 + 30, Y0: Y0 - 30, Y1: Y1 + 30, cx: (X0 + X1) / 2, cy: (Y0 + Y1) / 2 };
  })();
  const P = TR.P, N = TR.n;
  const off = (p, d) => [p.x - Math.sin(p.h) * d, p.y + Math.cos(p.h) * d];   // d>0 は進む向きの左
  function nearest(x, y, hint) {
    let bi = -1, bd = 1e18;
    const scan = (a, b) => { for (let j = a; j <= b; j++) { const i = ((j % N) + N) % N, p = P[i], d = (p.x - x) * (p.x - x) + (p.y - y) * (p.y - y); if (d < bd) { bd = d; bi = i; } } };
    if (hint == null || hint < 0) scan(0, N - 1); else { scan(hint - 40, hint + 40); if (bd > 900) scan(0, N - 1); }
    const p = P[bi];
    return { i: bi, d: -Math.sin(p.h) * (x - p.x) + Math.cos(p.h) * (y - p.y), dist: Math.sqrt(bd) };
  }
  // かざり（木・タイヤのかべ）
  const DECO = (() => {
    let sd = 20261217; const rnd = () => { sd = (sd * 1103515245 + 12345) & 0x7fffffff; return sd / 0x7fffffff; };
    const trees = []; let guard = 0;
    while (trees.length < 90 && guard++ < 4000) {
      const x = TR.X0 - 20 + rnd() * (TR.X1 - TR.X0 + 40), y = TR.Y0 - 20 + rnd() * (TR.Y1 - TR.Y0 + 40);
      if (nearest(x, y).dist < W / 2 + 15) continue;
      if (y < -12 && y > -40 && x > -50 && x < 50) continue;
      if (y > 11 && y < 26 && x > -44 && x < 24) continue;
      trees.push({ x, y, r: 2.2 + rnd() * 2.4, t: rnd() });
    }
    const tires = []; const c = TR.corners[1];
    for (let j = c.i0 + 4; j < c.i1 - 2; j += 2) { const o = off(P[j], -c.dir * (W / 2 + 13.5)); tires.push({ x: o[0], y: o[1], c: (j >> 1) % 3 }); }
    return { trees, tires };
  })();
  // ---------- タイヤと車の計算 ----------
  // 横すべり角 alpha と、前後の力 Fx から、タイヤの力を出す（まさつ円でしぼる）
  function tireF(alpha, Fx, Fz, sf, gf) {
    const Fm = sf.mu * gf * Fz, fx = clamp(Fx, -K.FXCAP * Fm, K.FXCAP * Fm), lm = Math.sqrt(Math.max(0, Fm * Fm - fx * fx));
    const fy = -lm * Math.sin(sf.C * Math.atan(sf.Bf * alpha));
    return { fx, fy, Fm, use: Math.hypot(fx, fy) / Fm };
  }
  const newCar = () => ({ x: 0, y: 0, psi: 0, vx: 0, vy: 0, r: 0, d: 0, af: 0, ar: 0, fu: 0, ru: 0, ffx: 0, ffy: 0, rfx: 0, rfy: 0 });
  // u: {d 前のタイヤの角度 rad, thr 0〜1, brk 0〜1}　sf: 路面　gf: 地面の係数（コースの上＝1）
  function stepCar(c, u, sf, gf, dt) {
    const v = Math.hypot(c.vx, c.vy), vxs = Math.max(c.vx, 2), dl = u.d, cd = Math.cos(dl), sd = Math.sin(dl);
    const af = Math.atan2(c.vy + LA * c.r, vxs) - dl, ar = Math.atan2(c.vy - LB * c.r, vxs);
    const sg = c.vx > 0.05 ? 1 : c.vx < -0.05 ? -1 : 0, mu = sf.mu * gf;
    const Ff = tireF(af, -sg * K.BRKF * mu * K.FZF * u.brk, K.FZF, sf, gf);
    const Fr = tireF(ar, u.thr * K.FMAX - sg * K.BRKF * mu * K.FZR * u.brk, K.FZR, sf, gf);
    let Fdx = 0, Fdy = 0;
    if (v > 0.05) { const Fd = (gf < 1 ? K.CRRG : K.CRR) * M * G + 0.5 * K.RHO * K.CDA * v * v; Fdx = -Fd * c.vx / v; Fdy = -Fd * c.vy / v; }
    const fyB = Ff.fy * cd + Ff.fx * sd;
    const ax = (Ff.fx * cd - Ff.fy * sd + Fr.fx + Fdx) / M + c.vy * c.r, ay = (fyB + Fr.fy + Fdy) / M - c.vx * c.r, rd = (LA * fyB - LB * Fr.fy) / IZ;
    const vx0 = c.vx;
    c.vx += ax * dt; c.vy += ay * dt; c.r += rd * dt;
    if (u.brk > 0 && u.thr === 0 && vx0 * c.vx < 0) c.vx = 0;
    if (u.thr === 0 && Math.hypot(c.vx, c.vy) < 0.35) { c.vx = 0; c.vy = 0; c.r = 0; }
    c.psi += c.r * dt;
    const cs = Math.cos(c.psi), sn = Math.sin(c.psi);
    c.x += (c.vx * cs - c.vy * sn) * dt; c.y += (c.vx * sn + c.vy * cs) * dt;
    c.d = dl; c.af = af; c.ar = ar; c.fu = Ff.use; c.ru = Fr.use; c.ffx = Ff.fx / Ff.Fm; c.ffy = Ff.fy / Ff.Fm; c.rfx = Fr.fx / Fr.Fm; c.rfy = Fr.fy / Fr.Fm;
  }
  const beta = c => (Math.hypot(c.vx, c.vy) > 1.5 ? Math.atan2(c.vy, c.vx) : 0);   // 車の向きと進む向きのずれ
  const dlim = v => Math.min(0.5, Math.atan(LW * G / Math.max(v * v, 1)) + K.DMARG);   // ボタンで切れる角度（速いほど小さい）

  // ---------- 状態 ----------
  const st = {
    c: newCar(), run: false, started: false, surf: 0, view: RM ? 0 : 1, assist: true, autoThr: false, pilot: null, snd: false,
    s: 0, th: 0, time: 0, near: { i: 0, d: 0, dist: 0 }, gf: 1,
    lap: { on: false, n: 0, t: 0, prog: 0, pts: 0, last: null },
    dr: { on: false, tOn: 0, tOff: 0, tOut: 0, dist: 0, pts: 0, max: 0, sum: 0, time: 0, side: 0 },
    best: { drift: 0, lapPts: null, ang: 0, lapT: null, total: 0, n: 0 }, cnt: { off: 0, spin: 0, drifts: 0, reset: 0 },
    cam: { x: 0, y: 0, phi: 0 }, banner: null, last: '', maxBeta: 0, dist: 0,
  };
  const inp = { l: false, r: false, a: false, b: false, cl: 0, cr: 0, ov: null };
  const PT = [];           // けむり
  const wheelPrev = [null, null, null, null];
  const SF = () => K.SURF[st.surf];

  function placeAt(i, keepSpeed) {
    const p = P[((i % N) + N) % N], c = st.c;
    c.x = p.x; c.y = p.y; c.psi = p.h; c.vy = 0; c.r = 0; c.vx = keepSpeed ? Math.min(8, Math.hypot(c.vx, c.vy)) : 0;
    st.near = nearest(c.x, c.y); st.s = 0; st.th = 0; st.cam.x = c.x; st.cam.y = c.y; st.cam.phi = c.psi;
    for (let k = 0; k < 4; k++) wheelPrev[k] = null;
    st.dr.on = false; st.dr.tOn = 0; g.placed?.();
  }
  function resetRun() {
    placeAt(N - 8, false);
    st.time = 0; st.lap = { on: false, n: 0, t: 0, prog: 0, pts: 0, last: null }; st.banner = null; PT.length = 0; st.pilot = null; st.maxBeta = 0; st.dist = 0;
    st.last = 'スタート位置にもどしました。'; ui();
  }
  function clearMarks() { g.clear?.(); }

  // ---------- 自動運転（お手本・テスト用）----------
  function plan(c, kk) {
    const v = Math.hypot(c.vx, c.vy), mu = SF().mu, ab = 0.5 * mu * G, i = st.near.i; let vt = 70;
    for (let m = 0; m < 110; m += 2) { const q = P[(i + m) % N]; if (q.k) { const vc = kk * Math.sqrt(mu * G / Math.abs(q.k)); vt = Math.min(vt, Math.sqrt(vc * vc + 2 * ab * m)); } }
    return { v, vt };
  }
  function pilot(c, style) {
    const drift = style === 'drift', T = Object.assign({}, K.PILOT, drift ? K.PILOT.ov[st.surf] : null), pl = plan(c, drift ? T.kd : T.kg), v = pl.v, i = st.near.i, b = beta(c), bA = Math.abs(deg(b));
    const kc = P[i].k || P[(i + 5) % N].k, mr = SF().mu / K.SURF[0].mu, vc = kc ? Math.sqrt(SF().mu * G / Math.abs(kc)) : 99;
    const dOn = drift && kc && st.gf === 1 && bA < 70 && c.vx > 0 && P[(i + T.exit) % N].k;
    // ねらう点（ドリフトのときは、コーナーの内がわへ inn m よせる）。車の向きではなく、進む向きを合わせる
    const Ld = 6 + 0.45 * v, tp = P[(i + Math.round(Ld)) % N]; let tx = tp.x, ty = tp.y;
    if (drift && tp.k) { const o = off(tp, Math.sign(tp.k) * T.inn); tx = o[0]; ty = o[1]; }
    const dx = tx - c.x, dy = ty - c.y, ang = wrap(Math.atan2(dy, dx) - c.psi - b);
    let d = Math.atan(2 * LW * Math.sin(ang) / Math.max(4, Math.hypot(dx, dy)));
    let thr = clamp((pl.vt - v) * 0.6, 0, 1), brk = v > pl.vt + 1 ? clamp((v - pl.vt - 1) * 0.5, 0, 1) : 0;
    if (dOn && v < T.vhi * vc) {
      // ドリフト：ねらう角度（bt）より小さければアクセルを足し、大きければゆるめて、前のタイヤをもどす
      brk = 0; const bt = -Math.sign(kc) * T.bt * PI / 180;
      d += T.kb * (b - bt);
      thr = clamp(T.t0 + T.kt * (T.bt - bA) / T.bt, T.lo, 1) * mr;
      if (v > T.vcut * vc) thr = Math.min(thr, T.lo);
    } else if (kc) thr = Math.min(thr, (drift && bA > 12 ? 0.25 : 0.45) * mr);
    else thr = Math.min(thr, Math.max(0.5, mr * 1.2));
    if (st.gf < 1) thr = clamp(thr, 0.3, 0.6);
    if (brk) thr = 0;
    return { d, thr, brk };
  }
  function controls(dt) {
    const c = st.c, v = Math.hypot(c.vx, c.vy), b = v > 3 && c.vx > 0 ? Math.atan2(c.vy, c.vx) : 0;
    let d, thr, brk, as = st.assist;
    if (st.pilot) { const p = pilot(c, st.pilot); d = p.d; thr = p.thr; brk = p.brk; as = true; }
    else {
      // 人の操作（ボタン・キー・絵の左右）。inp.ov はテスト用（同じ道すじを通る）
      const o = inp.ov, bA = Math.abs(deg(b)), aOn = o ? o.thr > 0 : inp.a, bOn = o ? o.brk > 0 : inp.b;
      const sT = o ? clamp(o.steer, -1, 1) : ((inp.l || inp.cl > 0) ? 1 : 0) - ((inp.r || inp.cr > 0) ? 1 : 0);
      const rate = (sT === 0 || sT * st.s < 0 ? 7 : 4.5) * dt; st.s += clamp(sT - st.s, -rate, rate);
      d = st.s * (st.assist ? dlim(v) : Math.max(dlim(v), 0.45)); brk = bOn ? 1 : 0;
      // おたすけ：すべりすぎたら、角度をふやす向きのハンドルを弱める
      if (st.assist && st.s * b < 0) d *= clamp(1 - (bA - K.AS_S0) / K.AS_SW, 0, 1);
      let tT = aOn ? 1 : 0;
      if (st.autoThr && !bOn) { const pl = plan(c, 1.0); tT = clamp((pl.vt - v) * 0.6, 0, 1); if (v > pl.vt + 1.5) brk = clamp((v - pl.vt - 1.5) * 0.5, 0, 1); if (aOn) tT = 1; }
      const tr = (tT > st.th ? 3 : 9) * dt; st.th += clamp(tT - st.th, -tr, tr); thr = brk ? 0 : st.th;
      // おたすけ：すべりすぎたら、アクセルを自動でゆるめる
      if (st.assist) thr *= clamp(1 - (bA - K.AS_T0) / K.AS_TW, K.AS_TLO, 1);
    }
    if (as) d += K.KA * b;
    return { d: clamp(d, -K.DMAX, K.DMAX), thr, brk };
  }

  // ---------- 音（任意・はじめはオフ）----------
  let AC = null, eng = null, sq = null;
  function sndInit() {
    try {
      AC = AC || new (window.AudioContext || window.webkitAudioContext)();
      if (AC.state === 'suspended') AC.resume();
      if (!eng) {
        const o = AC.createOscillator(), f = AC.createBiquadFilter(), g = AC.createGain(); o.type = 'sawtooth'; f.type = 'lowpass'; f.frequency.value = 700; g.gain.value = 0;
        o.connect(f); f.connect(g); g.connect(AC.destination); o.start(); eng = { o, g };
        const buf = AC.createBuffer(1, AC.sampleRate, AC.sampleRate), ch = buf.getChannelData(0); for (let i = 0; i < ch.length; i++) ch[i] = Math.random() * 2 - 1;
        const s = AC.createBufferSource(), bf = AC.createBiquadFilter(), g2 = AC.createGain(); s.buffer = buf; s.loop = true; bf.type = 'bandpass'; bf.frequency.value = 1500; bf.Q.value = 3; g2.gain.value = 0;
        s.connect(bf); bf.connect(g2); g2.connect(AC.destination); s.start(); sq = { g: g2 };
      }
    } catch (_) { st.snd = false; }
  }
  function sndUpdate(slip) {
    if (!eng || !AC) return;
    const on = st.snd && st.run, t = AC.currentTime, v = Math.hypot(st.c.vx, st.c.vy);
    try {
      eng.o.frequency.setTargetAtTime(55 + v * 5.5 + st.th * 25, t, 0.05);
      eng.g.gain.setTargetAtTime(on ? 0.02 + 0.015 * st.th : 0, t, 0.08);
      sq.g.gain.setTargetAtTime(on && st.surf === 0 ? 0.05 * slip : on ? 0.015 * slip : 0, t, 0.06);
    } catch (_) {}
  }

  // ---------- 1コマ進める ----------
  function setBanner(text, col) { st.banner = { text, col: col || '#fde047', t: 0 }; }
  function endDrift(why) {
    const d = st.dr; if (!d.on) return; d.on = false;
    if (why) { st.last = why + '　このドリフトは0点です（' + Math.round(d.pts) + '点がなくなりました）。'; setBanner(why, '#fca5a5'); if (why.indexOf('スピン') >= 0) st.cnt.spin++; else st.cnt.off++; ui(); return; }
    if (d.dist < 5) return;
    const pts = Math.round(d.pts), avg = d.sum / Math.max(d.time, 0.01);
    st.cnt.drifts++; st.best.total += pts; st.best.n++; st.lap.pts += pts;
    if (pts > st.best.drift) st.best.drift = pts; if (d.max > st.best.ang) st.best.ang = d.max;
    const word = pts >= 150 ? 'すごいドリフト！' : pts >= 80 ? 'ナイスドリフト！' : pts >= 30 ? 'ドリフト成功' : 'ちょっとすべった';
    st.last = word + '　＋' + pts + '点（長さ ' + d.dist.toFixed(0) + 'm・平均の角度 ' + avg.toFixed(0) + '°・最大 ' + d.max.toFixed(0) + '°）';
    setBanner(word + ' ＋' + pts + '点', pts >= 80 ? '#fde047' : '#fff'); ui();
  }
  function tick(dt) {
    if (!st.run) return;
    const c = st.c, sf = SF(), n = Math.max(1, Math.ceil(dt * 240)), h = dt / n;
    for (let k = 0; k < n; k++) { const u = controls(h); g.u = u; stepCar(c, u, sf, st.gf, h); }
    st.time += dt;
    const v = Math.hypot(c.vx, c.vy); st.dist += v * dt;
    const pi = st.near.i; st.near = nearest(c.x, c.y, pi);
    const dAbs = Math.abs(st.near.d), onTrack = dAbs <= W / 2 + 1.1; st.gf = onTrack ? 1 : K.GRASS;
    if (g.out ? g.out(st.near) : st.near.dist > W / 2 + 28) { endDrift('コースアウト'); st.cnt.reset++; placeAt(st.near.i, false); st.last = 'かべの近くまで出たので、コースにもどしました。'; ui(); return; }
    // 周回
    let di = (st.near.i - pi + N) % N; if (di > N / 2) di -= N;
    const L = st.lap; L.prog += di; if (L.on) L.t += dt;
    if (di > 0 && st.near.i < pi) {
      if (!L.on) { L.on = true; L.t = 0; L.prog = 0; L.pts = 0; L.n = 1; }
      else if (L.prog > N * 0.9) {
        L.last = { t: L.t, pts: L.pts }; if (st.best.lapT == null || L.t < st.best.lapT) st.best.lapT = L.t; if (st.best.lapPts == null || L.pts > st.best.lapPts) st.best.lapPts = L.pts;
        st.last = L.n + '周目：' + L.t.toFixed(1) + '秒・ドリフト ' + L.pts + '点'; setBanner(L.n + '周目 ' + L.t.toFixed(1) + '秒／' + L.pts + '点', '#bbf7d0');
        L.n++; L.t = 0; L.prog = 0; L.pts = 0; ui();
      } else L.prog = 0;
    }
    // ドリフトの採点
    const bAbs = Math.abs(deg(beta(c))), d = st.dr; if (c.vx > 0 && v > 3) st.maxBeta = Math.max(st.maxBeta, bAbs);
    if (!d.on) {
      if (bAbs >= K.D_ON && bAbs < K.D_SPIN && v > K.D_VMIN && c.vx > 0 && onTrack) { d.tOn += dt; if (d.tOn > 0.15) Object.assign(d, { on: true, tOff: 0, tOut: 0, dist: 0, pts: 0, max: 0, sum: 0, time: 0 }); } else d.tOn = 0;
    } else {
      d.tOut = onTrack ? 0 : d.tOut + dt; d.tOff = bAbs < K.D_OFF ? d.tOff + dt : 0;
      if (bAbs > K.D_SPIN || c.vx <= 0 || v < 3.5) endDrift('スピン！');
      else if (d.tOut > 0.25) endDrift('コースアウト！');
      else if (d.tOff > 0.35) endDrift();
      else {
        const fa = bAbs <= K.D_OVER ? clamp((bAbs - K.D_ON) / (K.D_FULL - K.D_ON), 0, 1) : clamp(1 - 0.7 * (bAbs - K.D_OVER) / (K.D_SPIN - K.D_OVER), 0.3, 1);
        const fl = 1 - K.LINE * Math.min(1, dAbs / (W / 2));
        d.dist += v * dt; d.pts += v * dt * K.PTS * fa * fl; d.max = Math.max(d.max, bAbs); d.sum += bAbs * dt; d.time += dt;
      }
    }
    // けむり・タイヤあと
    const cs = Math.cos(c.psi), sn = Math.sin(c.psi);
    const rs = Math.abs(c.vy - LB * c.r) + (c.ru > 0.985 && Math.abs(c.rfx) > 0.9 ? 3 : 0), fs = Math.abs(Math.sin(c.af)) * v;
    const ri = v > 2 ? clamp((rs - 1.6) / 5, 0, 1) : 0, fi = v > 2 ? clamp((fs - 2.2) / 5, 0, 1) : 0;
    const WH = [[-LB, 0.82, ri], [-LB, -0.82, ri], [LA, 0.8, fi], [LA, -0.8, fi]];
    for (let k = 0; k < 4; k++) {
      const w = WH[k], wx = c.x + (w[0] * cs - w[1] * sn) * VS, wy = c.y + (w[0] * sn + w[1] * cs) * VS, it = w[2], pv = wheelPrev[k];
      g.mark?.(k, pv, [wx, wy], it, onTrack);
      wheelPrev[k] = [wx, wy];
      g.puff?.(k, wx, wy, it, c, onTrack);
    }
    for (let k = PT.length - 1; k >= 0; k--) { const p = PT[k]; p.t += dt; if (p.t >= p.life) { PT.splice(k, 1); continue; } p.x += p.vx * dt; p.y += p.vy * dt; p.vx *= 0.96; p.vy *= 0.96; }
    // カメラ
    const tphi = v > 2.5 ? Math.atan2(c.vx * sn + c.vy * cs, c.vx * cs - c.vy * sn) : c.psi, ck = clamp(dt * 3.2, 0, 1);
    st.cam.phi = wrap(st.cam.phi + wrap(tphi - st.cam.phi) * ck);
    const la = st.view ? 0 : Math.min(14, v * 0.5);
    st.cam.x += (c.x + Math.cos(tphi) * la - st.cam.x) * clamp(dt * 6, 0, 1); st.cam.y += (c.y + Math.sin(tphi) * la - st.cam.y) * clamp(dt * 6, 0, 1);
    if (st.banner) { st.banner.t += dt; if (st.banner.t > 2.2) st.banner = null; }
    sndUpdate(ri);
  }

  // ---------- 絵 ----------
  const cv = $('view3d');
  let CW = 0, CH = 0, DPR = 1;
  function fit(c) { const r = c.getBoundingClientRect(), d = Math.min(window.devicePixelRatio || 1, 2), w = Math.max(1, Math.round(r.width)), h = Math.max(1, Math.round(r.height)); if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); } return [w, h, d]; }
  function rr(q, x, y, w, h, r) { q.beginPath(); q.moveTo(x + r, y); q.lineTo(x + w - r, y); q.quadraticCurveTo(x + w, y, x + w, y + r); q.lineTo(x + w, y + h - r); q.quadraticCurveTo(x + w, y + h, x + w - r, y + h); q.lineTo(x + r, y + h); q.quadraticCurveTo(x, y + h, x, y + h - r); q.lineTo(x, y + r); q.quadraticCurveTo(x, y, x + r, y); q.closePath(); }
  // 車（+x が前。q は車のまん中に合わせ、前が +x になるように回してあること）
  function drawCar(q, sc, dl, col, brake) {
    q.save(); q.scale(sc, sc);
    q.fillStyle = 'rgba(0,0,0,.3)'; rr(q, -2.0, -0.82, 4.3, 1.9, 0.5); q.fill();
    const tire = (x, y, l, w, a) => { q.save(); q.translate(x, y); q.rotate(a); q.fillStyle = '#0b0f17'; rr(q, -l / 2, -w / 2, l, w, 0.1); q.fill(); q.fillStyle = '#3f4856'; q.fillRect(-l / 2 + 0.1, -0.03, l - 0.2, 0.06); q.restore(); };
    q.strokeStyle = '#1f2937'; q.lineWidth = 0.08; q.beginPath(); q.moveTo(LA, -0.8); q.lineTo(LA, 0.8); q.moveTo(-LB, -0.82); q.lineTo(-LB, 0.82); q.moveTo(LA - 0.3, 0); q.lineTo(LA, -0.8); q.moveTo(LA - 0.3, 0); q.lineTo(LA, 0.8); q.stroke();
    tire(-LB, -0.82, 0.76, 0.46, 0); tire(-LB, 0.82, 0.76, 0.46, 0); tire(LA, -0.8, 0.68, 0.38, -dl); tire(LA, 0.8, 0.68, 0.38, -dl);
    q.fillStyle = '#0f172a'; rr(q, -2.12, -0.88, 0.38, 1.76, 0.08); q.fill(); rr(q, 1.9, -0.92, 0.32, 1.84, 0.08); q.fill();
    q.fillStyle = '#e2e8f0'; q.fillRect(-2.12, -0.88, 0.38, 0.14); q.fillRect(-2.12, 0.74, 0.38, 0.14);
    q.fillStyle = col; q.beginPath(); q.moveTo(2.16, -0.13); q.lineTo(2.16, 0.13); q.lineTo(0.92, 0.36); q.lineTo(0.48, 0.74); q.lineTo(-1.12, 0.74); q.lineTo(-1.8, 0.38); q.lineTo(-1.8, -0.38); q.lineTo(-1.12, -0.74); q.lineTo(0.48, -0.74); q.lineTo(0.92, -0.36); q.closePath(); q.fill();
    q.fillStyle = 'rgba(0,0,0,.18)'; q.beginPath(); q.moveTo(0.48, 0.74); q.lineTo(-1.12, 0.74); q.lineTo(-1.5, 0.5); q.lineTo(0.3, 0.5); q.closePath(); q.fill();
    q.fillStyle = '#fff'; q.fillRect(-1.78, -0.09, 3.9, 0.18);
    q.fillStyle = '#0f172a'; q.beginPath(); q.ellipse(-0.05, 0, 0.56, 0.3, 0, 0, 7); q.fill();
    q.fillStyle = '#fde047'; q.beginPath(); q.arc(-0.14, 0, 0.21, 0, 7); q.fill();
    q.fillStyle = '#0f172a'; q.fillRect(-0.02, -0.14, 0.09, 0.28);
    if (brake) { q.fillStyle = '#ef4444'; q.fillRect(-1.86, -0.3, 0.1, 0.6); }
    q.restore();
  }
  const THEME = [
    { grass: '#2f7d32', grass2: '#2a722d', road: '#3a414d', line: '#f8fafc', sand: '#d9c58b', cen: 'rgba(255,255,255,.28)' },
    { grass: '#25642a', grass2: '#215b26', road: '#262c36', line: '#dbe4ee', sand: '#b3a273', cen: 'rgba(255,255,255,.22)' },
    { grass: '#e6edf5', grass2: '#dde6f0', road: '#c3ccd8', line: '#64748b', sand: '#d5dde8', cen: 'rgba(51,65,85,.3)' },
  ];
  const WX = Array.from({ length: 60 }, (_, i) => ({ x: (i * 0.618034) % 1, y: (i * 0.381966 + 0.13) % 1, s: 0.6 + ((i * 7) % 5) / 6 }));
  function draw() {}
  function nextCorner() { const i = st.near.i; for (const cn of TR.corners) if (cn.i1 >= i) return cn; return TR.corners[0]; }
  function ui() {
    const b = st.best;
    $('rBest').textContent = b.drift ? b.drift + '点' : '—'; $('rBestS').textContent = b.n ? 'これまで' + b.n + '回・合計' + b.total + '点' : '1回のドリフトの点';
    $('rLap').textContent = b.lapPts != null ? b.lapPts + '点' : '—'; $('rAng').textContent = b.ang ? b.ang.toFixed(0) + '°' : '—';
    $('rTime').textContent = b.lapT != null ? b.lapT.toFixed(1) + '秒' : '—'; $('rTimeS').textContent = K.SURF[st.surf].name + '・1周' + K.LEN + 'm';
    if (st.last) { $('drStat').textContent = st.last; $('drNote').textContent = st.last; }
    document.querySelectorAll('#drSurf button').forEach(e => e.classList.toggle('on', +e.dataset.s === st.surf));
    document.querySelectorAll('#drView button').forEach(e => e.classList.toggle('on', +e.dataset.v === st.view));
    document.querySelectorAll('#drDemo button').forEach(e => e.classList.toggle('on', e.dataset.d === st.pilot));
    $('oAssist').checked = st.assist; $('oAuto').checked = st.autoThr; g.onUi?.();
  }
  function start() { st.run = true; st.started = true; lastT = 0; if (st.snd) sndInit(); ui(); }
  function pause() { st.run = false; inp.l = inp.r = inp.a = inp.b = false; inp.cl = inp.cr = 0; padSync(); sndUpdate(0); ui(); draw(); }
  function setSurf(i) { st.surf = i; clearMarks(); PT.length = 0; st.best.lapT = null; st.last = K.SURF[i].name + '（まさつ係数 ' + K.SURF[i].mut + '）にしました。限界の速さが変わります。'; ui(); draw(); }

  // ---------- 入力 ----------
  const PAD = { bL: 'l', bR: 'r', bA: 'a', bB: 'b' };
  function padSync() { Object.keys(PAD).forEach(id => $(id).classList.toggle('on', !!inp[PAD[id]])); }
  function userAct() { if (st.pilot) { st.pilot = null; ui(); } if (!st.run) start(); }
  Object.keys(PAD).forEach(id => {
    const el = $(id), k = PAD[id];
    const up = () => { inp[k] = false; padSync(); };
    el.addEventListener('pointerdown', e => { userAct(); inp[k] = true; padSync(); try { el.setPointerCapture(e.pointerId); } catch (_) {} e.preventDefault(); });
    el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up); el.addEventListener('lostpointercapture', up);
    el.addEventListener('contextmenu', e => e.preventDefault());
    el.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { userAct(); inp[k] = true; padSync(); e.preventDefault(); } });
    el.addEventListener('keyup', e => { if (e.key === 'Enter' || e.key === ' ') up(); });
    el.addEventListener('blur', up);
  });
  const cvP = new Map();
  const cvCount = () => { inp.cl = 0; inp.cr = 0; cvP.forEach(s => { if (s < 0) inp.cl++; else inp.cr++; }); };
  cv.addEventListener('pointerdown', e => { if (!st.run || st.pilot || e.target.tagName !== 'CANVAS' || e.target.closest('#dvO')) return; const r = cv.getBoundingClientRect(); cvP.set(e.pointerId, e.clientX - r.left < r.width / 2 ? -1 : 1); cvCount(); try { cv.setPointerCapture(e.pointerId); } catch (_) {} e.preventDefault(); });
  const cvUp = e => { cvP.delete(e.pointerId); cvCount(); };
  cv.addEventListener('pointerup', cvUp); cv.addEventListener('pointercancel', cvUp); cv.addEventListener('lostpointercapture', cvUp);
  cv.addEventListener('contextmenu', e => { if (st.run) e.preventDefault(); });
  const KEY = { ArrowLeft: 'l', ArrowRight: 'r', ArrowUp: 'a', ArrowDown: 'b', a: 'l', d: 'r', w: 'a', s: 'b', ' ': 'b' };
  window.addEventListener('keydown', e => {
    const k = KEY[e.key]; if (!k || !st.run || e.ctrlKey || e.metaKey || e.altKey) return;
    const tg = e.target && e.target.tagName; if (tg === 'INPUT' || tg === 'TEXTAREA' || tg === 'SELECT' || tg === 'BUTTON') return;
    if (st.pilot) { st.pilot = null; ui(); } inp[k] = true; padSync(); e.preventDefault();
  });
  window.addEventListener('keyup', e => { const k = KEY[e.key]; if (k) { inp[k] = false; padSync(); } });
  window.addEventListener('blur', () => { inp.l = inp.r = inp.a = inp.b = false; cvP.clear(); cvCount(); padSync(); });
  document.addEventListener('visibilitychange', () => { if (document.hidden && st.run) pause(); });

  K.SURF.forEach((s, i) => { ['drSurf', 'lSurf'].forEach(id => { const b = document.createElement('button'); b.type = 'button'; b.dataset.s = i; b.textContent = s.e + ' ' + s.name; $(id).appendChild(b); }); });
  $('drSurf').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setSurf(+b.dataset.s); });
  $('drDemo').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; st.pilot = st.pilot === b.dataset.d ? null : b.dataset.d; if (st.pilot) { st.last = 'お手本（自動運転）：' + b.textContent + '。ボタンをおすと、自分の運転にもどります。'; if (!st.run) start(); } ui(); });
  $('oAssist').addEventListener('change', e => { st.assist = e.target.checked; });
  $('oAuto').addEventListener('change', e => { st.autoThr = e.target.checked; st.last = st.autoThr ? 'アクセルおまかせ：速さはコンピューターが決めます。ハンドルだけで走れます（アクセルをおすと全開）。' : 'アクセルを自分でふみます。'; ui(); });
  $('drReset').addEventListener('click', () => { resetRun(); draw(); });
  $('drBack').addEventListener('click', () => { endDrift(); st.dr.on = false; placeAt(st.near.i, false); st.last = 'コースのまん中にもどしました。'; ui(); draw(); });
  $('drClear').addEventListener('click', () => { clearMarks(); draw(); });
  if (MQ) { const f = () => { RM = MQ.matches; }; if (MQ.addEventListener) MQ.addEventListener('change', f); else if (MQ.addListener) MQ.addListener(f); }

  // ---------- 実験モード ----------
  const lc = $('drLab'), lx = lc.getContext('2d');
  const lab = { r: 30, v: 50, m: K.M, surf: 0, t: -1, run: false };
  const labCalc = () => { const sf = K.SURF[lab.surf], v = lab.v / 3.6, vm = vmax(sf.mu, lab.r); return { sf, v, vm, vmKmh: kmh(vm), need: lab.m * v * v / lab.r, fric: sf.mu * lab.m * G, latG: v * v / lab.r / G, ok: v <= vm + 1e-9 }; };
  function labUi() {
    const q = labCalc();
    $('lRT').textContent = lab.r + 'm'; $('lVT').textContent = '時速' + lab.v + 'km'; $('lMT').textContent = lab.m + 'kg';
    $('lLim').textContent = '時速' + q.vmKmh.toFixed(1) + 'km'; $('lLimS').textContent = '√(' + q.sf.mut + '×' + G + '×' + lab.r + ')＝秒速' + q.vm.toFixed(2) + 'm';
    $('lNeed').textContent = Math.round(q.need).toLocaleString() + 'N'; $('lFric').textContent = Math.round(q.fric).toLocaleString() + 'N';
    $('lRes').textContent = q.ok ? '曲がれる' : 'すべる'; $('lRes').style.color = q.ok ? '#166534' : '#b91c1c';
    $('lResS').textContent = 'いる力は限界の' + (q.need / q.fric * 100).toFixed(0) + '%';
    document.querySelectorAll('#lSurf button').forEach(e => e.classList.toggle('on', +e.dataset.s === lab.surf));
    $('lTb').innerHTML = '<thead><tr><th>路面</th><th>まさつ係数 μ</th><th>半径' + lab.r + 'mの限界</th><th>時速' + lab.v + 'kmでは</th></tr></thead><tbody>' + K.SURF.map((s, i) => { const vm = kmh(vmax(s.mu, lab.r)); return '<tr' + (i === lab.surf ? ' class="sel"' : '') + '><td>' + s.e + ' ' + s.name + '</td><td>' + s.mut + (s.lo !== s.hi ? '（' + s.lo + '〜' + s.hi + '）' : '') + '</td><td>時速' + vm.toFixed(1) + 'km</td><td>' + (lab.v <= vm ? '⭕ 曲がれる' : '❌ すべる') + '</td></tr>'; }).join('') + '</tbody>';
    $('lNote').textContent = q.ok
      ? '時速' + lab.v + 'kmは、限界（時速' + q.vmKmh.toFixed(1) + 'km）より小さいので、すべらずに曲がれます。曲がるのにいる力 ' + Math.round(q.need).toLocaleString() + 'N ≦ まさつの限界 ' + Math.round(q.fric).toLocaleString() + 'N。車の重さを変えても、限界の速さは変わりません。'
      : '時速' + lab.v + 'kmは、限界（時速' + q.vmKmh.toFixed(1) + 'km）をこえています。曲がるのにいる力 ' + Math.round(q.need).toLocaleString() + 'N ＞ まさつの限界 ' + Math.round(q.fric).toLocaleString() + 'N。足りないので、車は外へふくらみます（まさつの限界で曲がれる半径は ' + (q.v * q.v / (q.sf.mu * G)).toFixed(0) + 'm）。';
  }
  function labDraw() {
    const f = fit(lc), Wd = f[0], Hd = f[1]; lx.setTransform(f[2], 0, 0, f[2], 0, 0); lx.clearRect(0, 0, Wd, Hd);
    const stack = Hd > Wd * 0.85, q = labCalc();
    const A = stack ? { x: 0, y: 0, w: Wd, h: Hd * 0.46 } : { x: 0, y: 0, w: Wd * 0.44, h: Hd };
    const B = stack ? { x: 0, y: Hd * 0.46, w: Wd, h: Hd * 0.54 } : { x: Wd * 0.44, y: 0, w: Wd * 0.56, h: Hd };
    // --- 左（上）：カーブの絵
    const th = THEME[lab.surf];
    lx.save(); lx.beginPath(); lx.rect(A.x, A.y, A.w, A.h); lx.clip();
    lx.fillStyle = th.grass; lx.fillRect(A.x, A.y, A.w, A.h);
    const hd = 28, ft = 24, ih = A.h - hd - ft, Rp = Math.min(A.w * 0.3, ih * 0.5), wp = clamp(K.W * Rp / lab.r, 9, Rp * 0.5), cx = A.x + A.w * 0.5, cy = A.y + hd + Rp + wp / 2 + 8, ex = cx + Rp, ap = A.h;
    lx.lineCap = 'butt'; lx.lineJoin = 'round';
    const road = () => { lx.beginPath(); lx.moveTo(ex, cy + ap); lx.lineTo(ex, cy); lx.arc(cx, cy, Rp, 0, PI, true); lx.lineTo(cx - Rp, cy + ap); };
    lx.strokeStyle = th.sand; lx.lineWidth = wp + Rp * 0.9; lx.beginPath(); lx.arc(cx, cy, Rp + wp * 0.2, -0.1, PI + 0.1, true); lx.stroke();
    lx.strokeStyle = '#f8fafc'; lx.lineWidth = wp + 5; road(); lx.stroke(); lx.strokeStyle = '#dc2626'; lx.setLineDash([6, 6]); lx.beginPath(); lx.arc(cx, cy, Rp, 0, PI, true); lx.stroke(); lx.setLineDash([]);
    lx.strokeStyle = th.road; lx.lineWidth = wp; road(); lx.stroke();
    lx.strokeStyle = th.cen; lx.lineWidth = 1.2; lx.setLineDash([5, 6]); road(); lx.stroke(); lx.setLineDash([]);
    // 半径の線
    lx.strokeStyle = lab.surf === 2 ? '#334155' : '#fff'; lx.lineWidth = 1.2; lx.setLineDash([3, 3]); lx.beginPath(); lx.moveTo(cx, cy); lx.lineTo(cx - Rp * 0.707, cy - Rp * 0.707); lx.stroke(); lx.setLineDash([]);
    lx.fillStyle = lab.surf === 2 ? '#0f172a' : '#fff'; lx.font = '800 12px sans-serif'; lx.textAlign = 'center'; lx.textBaseline = 'middle'; lx.fillText('半径 ' + lab.r + 'm', cx, cy + 13); lx.beginPath(); lx.arc(cx, cy, 2.5, 0, 7); lx.fill();
    // 車の道すじ
    const ratio = q.ok ? 1 : (q.v * q.v) / (q.vm * q.vm), R2 = Rp * ratio, c2x = ex - R2;
    let thEnd = PI; if (!q.ok) { for (let a = 0; a <= PI; a += 0.01) { const px = c2x + R2 * Math.cos(a), py = cy - R2 * Math.sin(a); if (Math.hypot(px - cx, py - cy) > Rp + wp / 2 + Rp * 0.3 || py < A.y + hd + 18 || px < A.x + 14) { thEnd = a; break; } } }
    const lenS = ap * 0.42, lenA = R2 * thEnd, tot = lenS + lenA + (q.ok ? ap * 0.3 : 0);
    const u = lab.t < 0 ? (q.ok ? 0.55 : 1) : clamp(lab.t, 0, 1), sAt = u * tot;
    const pos = s => { if (s < lenS) return [ex, cy + lenS - s, -PI / 2]; const a = Math.min((s - lenS) / R2, thEnd); if (s <= lenS + lenA) return [c2x + R2 * Math.cos(a), cy - R2 * Math.sin(a), -PI / 2 - a]; return [cx - Rp, cy + (s - lenS - lenA), PI / 2]; };
    if (!q.ok && sAt > lenS) { lx.strokeStyle = lab.surf === 0 ? 'rgba(10,10,14,.6)' : lab.surf === 1 ? 'rgba(226,240,255,.5)' : 'rgba(71,85,105,.6)'; lx.lineWidth = 2; for (const o of [-4, 4]) { lx.beginPath(); lx.arc(c2x, cy, R2 + o, 0, -Math.min((sAt - lenS) / R2, thEnd), true); lx.stroke(); } }
    const p = pos(sAt), slid = !q.ok && sAt > lenS, scp = clamp(Rp * 0.3 / 4.4, 5, 16);
    // 力の矢印（車から中心へ）
    const arrow = (len, col, wd, lbl, side) => { const dx = cx - p[0], dy = cy - p[1], dd = Math.hypot(dx, dy) || 1, ux = dx / dd, uy = dy / dd, ox = -uy * side * 5, oy = ux * side * 5, x1 = p[0] + ox, y1 = p[1] + oy, x2 = x1 + ux * len, y2 = y1 + uy * len; lx.strokeStyle = col; lx.fillStyle = col; lx.lineWidth = wd; lx.beginPath(); lx.moveTo(x1, y1); lx.lineTo(x2, y2); lx.stroke(); lx.beginPath(); lx.moveTo(x2 + ux * 7, y2 + uy * 7); lx.lineTo(x2 - uy * 5, y2 + ux * 5); lx.lineTo(x2 + uy * 5, y2 - ux * 5); lx.closePath(); lx.fill(); };
    const aMax = Rp * 0.62, fr = q.need / q.fric;
    if (sAt >= lenS && sAt <= lenS + lenA + 1) { arrow(aMax / Math.max(1, fr), '#16a34a', 5, '', 1); arrow(aMax * fr / Math.max(1, fr), '#f59e0b', 3, '', -1); }
    lx.save(); lx.translate(p[0], p[1]); lx.rotate(p[2] + (slid ? -0.45 * Math.min(1, (sAt - lenS) / (R2 * 0.6)) : 0)); drawCar(lx, scp, slid ? 0.3 : (sAt > lenS && sAt < lenS + lenA ? 0.12 : 0), '#ef4444', false); lx.restore();
    // ラベル（上の帯：路面・速さ・結果／下の帯：矢印の色）
    lx.fillStyle = 'rgba(15,23,42,.9)'; lx.fillRect(A.x, A.y, A.w, hd); lx.fillRect(A.x, A.y + A.h - ft, A.w, ft);
    lx.textBaseline = 'middle'; lx.font = '800 12.5px sans-serif'; lx.textAlign = 'left';
    const t1 = q.sf.e + ' ' + q.sf.name + '・時速' + lab.v + 'km → ', t2 = q.ok ? '⭕ 曲がれる' : '❌ すべる';
    lx.fillStyle = '#fff'; lx.fillText(t1, A.x + 8, A.y + hd / 2 + 1); lx.fillStyle = q.ok ? '#86efac' : '#fca5a5'; lx.fillText(t2, A.x + 8 + lx.measureText(t1).width, A.y + hd / 2 + 1);
    lx.font = '700 11.5px sans-serif'; const fy = A.y + A.h - ft / 2 + 1;
    lx.fillStyle = '#4ade80'; lx.fillRect(A.x + 8, fy - 3, 16, 5); lx.fillStyle = '#fff'; lx.fillText('まさつの限界', A.x + 28, fy);
    lx.fillStyle = '#fbbf24'; lx.fillRect(A.x + 112, fy - 2, 16, 3); lx.fillStyle = '#fff'; lx.fillText('曲がるのにいる力', A.x + 132, fy);
    lx.restore();
    // --- 右（下）：グラフ
    lx.fillStyle = '#fff'; lx.fillRect(B.x, B.y, B.w, B.h);
    const gx0 = B.x + 44, gy0 = B.y + 30, gw = B.w - 58, gh = B.h - 66, RX = 120, VY = 140, X = r => gx0 + r / RX * gw, Y = v => gy0 + gh - v / VY * gh;
    lx.font = '800 12.5px sans-serif'; lx.fillStyle = '#0f172a'; lx.textAlign = 'left'; lx.textBaseline = 'top'; lx.fillText('すべらずに曲がれる速さの限界（線より上はすべる）', B.x + 8, B.y + 8, B.w - 14);
    lx.strokeStyle = '#e2e8f0'; lx.lineWidth = 1; lx.font = '600 10.5px sans-serif'; lx.fillStyle = '#475569';
    for (let v = 0; v <= VY; v += 20) { lx.beginPath(); lx.moveTo(gx0, Y(v)); lx.lineTo(gx0 + gw, Y(v)); lx.stroke(); lx.textAlign = 'right'; lx.textBaseline = 'middle'; lx.fillText(v, gx0 - 5, Y(v)); }
    for (let r = 0; r <= RX; r += 20) { lx.beginPath(); lx.moveTo(X(r), gy0); lx.lineTo(X(r), gy0 + gh); lx.stroke(); lx.textAlign = 'center'; lx.textBaseline = 'top'; lx.fillText(r, X(r), gy0 + gh + 5); }
    lx.textAlign = 'center'; lx.fillText('カーブの半径（m）', gx0 + gw / 2, gy0 + gh + 20); lx.save(); lx.translate(B.x + 11, gy0 + gh / 2); lx.rotate(-PI / 2); lx.textBaseline = 'middle'; lx.fillText('速さ（時速km）', 0, 0); lx.restore();
    lx.save(); lx.beginPath(); lx.rect(gx0, gy0, gw, gh); lx.clip();
    K.SURF.forEach((s, i) => {
      if (s.lo !== s.hi) { lx.fillStyle = s.col + '22'; lx.beginPath(); for (let r = 0; r <= RX; r += 2) lx.lineTo(X(r), Y(kmh(vmax(s.hi, r)))); for (let r = RX; r >= 0; r -= 2) lx.lineTo(X(r), Y(kmh(vmax(s.lo, r)))); lx.closePath(); lx.fill(); }
      lx.strokeStyle = s.col; lx.lineWidth = i === lab.surf ? 3.5 : 1.8; lx.globalAlpha = i === lab.surf ? 1 : 0.6; lx.beginPath(); for (let r = 0; r <= RX; r += 1) { const y = Y(kmh(vmax(s.mu, r))); if (r) lx.lineTo(X(r), y); else lx.moveTo(X(r), y); } lx.stroke(); lx.globalAlpha = 1;
    });
    lx.restore();
    K.SURF.forEach((s, i) => { lx.fillStyle = s.col; lx.font = (i === lab.surf ? '800' : '700') + ' 11px sans-serif'; lx.textAlign = 'right'; lx.textBaseline = 'bottom'; lx.fillText(s.e + 'μ=' + s.mut, gx0 + gw - 3, Math.max(gy0 + 12, Y(kmh(vmax(s.mu, RX))) - 4)); });
    const px = X(lab.r), py = Y(Math.min(lab.v, VY));
    lx.strokeStyle = '#64748b'; lx.setLineDash([4, 4]); lx.lineWidth = 1; lx.beginPath(); lx.moveTo(px, gy0 + gh); lx.lineTo(px, py); lx.lineTo(gx0, py); lx.stroke(); lx.setLineDash([]);
    lx.fillStyle = q.sf.col; lx.beginPath(); lx.arc(px, Y(q.vmKmh), 4, 0, 7); lx.fill();
    lx.fillStyle = q.ok ? '#16a34a' : '#dc2626'; lx.strokeStyle = '#fff'; lx.lineWidth = 2; lx.beginPath(); lx.arc(px, py, 7, 0, 7); lx.fill(); lx.stroke();
    lx.font = '800 11.5px sans-serif'; lx.textBaseline = 'middle'; const lt = (q.ok ? '⭕ ' : '❌ ') + '時速' + lab.v + 'km', lw = lx.measureText(lt).width, right = px + 12 + lw < gx0 + gw;
    lx.textAlign = right ? 'left' : 'right'; lx.fillStyle = q.ok ? '#166534' : '#991b1b'; lx.fillText(lt, right ? px + 11 : px - 11, clamp(py - 10, gy0 + 8, gy0 + gh - 8));
  }
  function labSet(o) { if (o) { if (o.r != null) lab.r = clamp(Math.round(+o.r), 10, 120); if (o.v != null) lab.v = clamp(Math.round(+o.v), 10, 140); if (o.m != null) lab.m = clamp(Math.round(+o.m / 10) * 10, 600, 1800); if (o.surf != null) lab.surf = clamp(+o.surf | 0, 0, K.SURF.length - 1); } $('lR').value = lab.r; $('lV').value = lab.v; $('lM').value = lab.m; lab.t = -1; lab.run = false; labUi(); labDraw(); }
  $('lR').addEventListener('input', e => labSet({ r: e.target.value })); $('lV').addEventListener('input', e => labSet({ v: e.target.value })); $('lM').addEventListener('input', e => labSet({ m: e.target.value }));
  $('lSurf').addEventListener('click', e => { const b = e.target.closest('button'); if (b) labSet({ surf: +b.dataset.s }); });
  $('lGo').addEventListener('click', () => { if (RM) { lab.t = 1; lab.run = false; labDraw(); } else { lab.t = 0; lab.run = true; } });
  $('lMax').addEventListener('click', () => labSet({ v: Math.floor(labCalc().vmKmh) }));

  // ---------- シェア ----------
  function shareText() {
    const b = st.best;
    return b.drift ? 'レーシングカーのドリフトで、ベスト' + b.drift + '点（最大の角度 ' + b.ang.toFixed(0) + '°）' + (b.lapT != null ? '・ベストラップ ' + b.lapT.toFixed(1) + '秒' : '') + '。うしろのタイヤをすべらせて曲がるシミュレーター（サーキットの話。公道ではまねしないでね）'
      : '半径' + lab.r + 'mのカーブは、' + K.SURF[lab.surf].name + 'なら時速' + labCalc().vmKmh.toFixed(0) + 'kmまですべらずに曲がれる。レーシングカーのドリフトで、まさつと遠心力をたしかめるシミュレーター';
  }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }

  // ---------- はじめる ----------
  Object.assign(g, { K, st, TR, P, N, off, nearest, beta, vmax, SF, tick, start, pause, resetRun, setSurf, ui, shareText, setSurfQ: i => { if (st.surf !== i) setSurf(i); } });
  let lastT = 0;
  function loop(ts) {
    const dt = Math.min(0.05, lastT ? (ts - lastT) / 1000 : 0); lastT = ts;
        if (lab.run) { lab.t += dt / 2.6; if (lab.t >= 1) { lab.t = 1; lab.run = false; } labDraw(); }
    requestAnimationFrame(loop);
  }
  resetRun(); st.last = ''; labSet();
  window.addEventListener('resize', () => { draw(); labDraw(); });
  requestAnimationFrame(loop);

  // ---------- テスト用 ----------
  const r3 = v => Math.round(v * 1000) / 1000;
  // 円の上を一定の速さで走らせて、半径をたもてるかを車のモデルで確かめる（画面は変えない）
  function hold(o) {
    o = o || {}; const R = o.r || 30, sf = Object.assign({}, K.SURF[o.surf || 0]); if (o.mu != null) { sf.muk = sf.muk / sf.mu * o.mu; sf.mu = o.mu; }
    const v0 = o.v != null ? +o.v : 0.95 * vmax(sf.mu, R), sec = o.sec || 10, dt = 1 / 240, c = newCar();
    c.x = R; c.y = 0; c.psi = PI / 2; c.vx = v0; c.r = v0 / R; let maxDev = 0, thr = 0.1, t = 0, maxB = 0;
    for (; t < sec; t += dt) {
      const rho = Math.hypot(c.x, c.y), e = rho - R, tang = Math.atan2(c.y, c.x) + PI / 2, he = wrap(tang - c.psi), v = Math.hypot(c.vx, c.vy);
      const d = clamp(Math.atan(LW / R) + 0.12 * e + 1.2 * he + 0.8 * Math.atan2(c.vy, Math.max(c.vx, 2)), -K.DMAX, K.DMAX);
      thr = clamp(thr + (v0 - v) * 0.02, 0, 1);
      stepCar(c, { d, thr: clamp((v0 - v) * 2 + thr, 0, 1), brk: 0 }, sf, 1, dt);
      if (t > 1) { maxDev = Math.max(maxDev, Math.abs(e)); maxB = Math.max(maxB, Math.abs(deg(beta(c)))); }
      if (Math.abs(e) > 0.5 * R) break;
    }
    return { r: R, mu: sf.mu, v: r3(v0), vmax: r3(vmax(sf.mu, R)), ratio: r3(v0 / vmax(sf.mu, R)), maxDev: r3(maxDev), maxBetaDeg: r3(maxB), time: r3(t), held: maxDev < 1 && t >= sec - 0.01, endSpeed: r3(Math.hypot(c.vx, c.vy)) };
  }
  window.__t = {
    K, TR: { len: TR.len, n: N, corners: TR.corners, pt: i => Object.assign({}, P[((i % N) + N) % N]) },
    // すべらずに曲がれる速さの限界 m/s（＝√(μgr)）。o: {r, mu, g}
    vmax(o) { o = o || {}; return Math.sqrt((o.mu == null ? K.SURF[0].mu : +o.mu) * (o.g == null ? G : +o.g) * (+o.r || 0)); },
    vmaxKmh(o) { return this.vmax(o) * 3.6; },
    need(o) { return o.m * o.v * o.v / o.r; }, fric(o) { return o.mu * o.m * (o.g == null ? G : o.g); },
    tire(alphaDeg, fxRatio, surf) { const sf = K.SURF[surf || 0], q = tireF(alphaDeg * PI / 180, (fxRatio || 0) * sf.mu * K.FZR, K.FZR, sf, 1); return { fx: r3(q.fx / q.Fm), fy: r3(q.fy / q.Fm), use: r3(q.use) }; },
    hold,
    set(o) { o = o || {}; if (o.surf != null) setSurf(+o.surf); if (o.assist != null) st.assist = !!o.assist; if (o.view != null) st.view = +o.view; if (o.autoThr != null) st.autoThr = !!o.autoThr; if (o.pilot !== undefined) st.pilot = o.pilot; ui(); draw(); },
    input(o) { inp.ov = o ? { steer: +o.steer || 0, thr: +o.thr || 0, brk: +o.brk || 0 } : null; },
    start() { start(); }, pause() { pause(); }, reset() { resetRun(); draw(); },
    step(sec) { const was = st.run; st.run = true; const n = Math.max(1, Math.round(sec * 60)); for (let i = 0; i < n; i++) tick(1 / 60); st.run = was; draw(); return this.s; },
    // 自動運転で sec 秒ぶん進めて、結果を返す。o: {style:'grip'|'drift', surf, reset}
    auto(sec, o) {
      o = o || {}; if (o.surf != null) setSurf(+o.surf); if (o.reset !== false) { resetRun(); st.best = { drift: 0, lapPts: null, ang: 0, lapT: null, total: 0, n: 0 }; st.cnt = { off: 0, spin: 0, drifts: 0, reset: 0 }; }
      const was = st.run; st.pilot = o.style || 'grip'; st.run = true; let vm = 0, offT = 0; const n = Math.round((sec || 30) * 60);
      for (let i = 0; i < n; i++) { tick(1 / 60); vm = Math.max(vm, Math.hypot(st.c.vx, st.c.vy)); if (st.gf < 1) offT += 1 / 60; }
      st.run = was; st.pilot = null; ui(); draw();
      return { style: o.style || 'grip', surf: K.SURF[st.surf].k, sec: n / 60, dist: r3(st.dist), laps: st.lap.on ? st.lap.n - 1 : 0, bestLap: st.best.lapT == null ? null : r3(st.best.lapT), lapPtsBest: st.best.lapPts, drifts: st.cnt.drifts, driftTotal: st.best.total, bestDrift: st.best.drift, bestAngle: r3(st.best.ang), maxBetaDeg: r3(st.maxBeta), spins: st.cnt.spin, offs: st.cnt.off, resets: st.cnt.reset, offTrackSec: r3(offT), topKmh: r3(vm * 3.6) };
    },
    lab(o) { labSet(o); const q = labCalc(); return { r: lab.r, v: lab.v, m: lab.m, surf: q.sf.k, mu: q.sf.mu, vmax: q.vm, vmaxKmh: q.vmKmh, need: q.need, fric: q.fric, ok: q.ok }; },
    labGo(t) { lab.t = t == null ? 1 : t; lab.run = false; labDraw(); },
    get s() { const c = st.c; return { run: st.run, surf: K.SURF[st.surf].k, view: st.view, assist: st.assist, autoThr: st.autoThr, pilot: st.pilot, snd: st.snd, x: r3(c.x), y: r3(c.y), psiDeg: r3(deg(c.psi)), kmh: r3(kmh(Math.hypot(c.vx, c.vy))), betaDeg: r3(deg(beta(c))), yawRate: r3(c.r), frontUse: r3(c.fu), rearUse: r3(c.ru), near: { i: st.near.i, d: r3(st.near.d) }, onTrack: st.gf === 1, lap: Object.assign({}, st.lap), drift: Object.assign({}, st.dr), best: Object.assign({}, st.best), cnt: Object.assign({}, st.cnt), smoke: PT.length, reducedMotion: RM, hud: $('drHud').textContent, stat: $('drStat').textContent, share: shareText() }; },
  };
})();
