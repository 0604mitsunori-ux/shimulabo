// 元のページのプログラム（計算・つまみ・グラフ）。scripts/renew_hotcake_yaku.py が作る
export const g = {};
(() => {
  'use strict';
  const C = {"MIXG": 150, "MILK": 100, "EGG": 1, "MAI": 3, "MIXSTD": 30, "SEC1": 180, "SEC2": 120, "TSTD": 160, "POURH": 30, "MIXH": [[30, 2.5], [60, 2.1], [90, 1.3]], "HMAX": 2.5, "TM": 140, "TM2": 165, "TC": 170, "BOIL": 100, "TDONE": 75, "HOLD": 60, "ROOM": 20, "H0": 1.0, "N": 12, "DT": 0.25, "ALPHA": 0.0045, "BI": 3.0, "BA": 0.02, "G0": 40, "G1": 85, "U0": 0.45, "U1": 0.75, "SIG": [0.4, 0.8], "ESC": 120, "LOSS": 0.3, "EARLY": 0.75, "PRE": 0.02, "PREMAX": 0.9, "DRY": 2700, "CR": 0.75, "TAU": 8, "KB": 0.0062, "SC": 16, "KC": 0.0006, "BOK": [0.7, 1.3], "MIXLOW": 20, "LOWA": 0.6, "LOWB": 0.02, "HFLOOR": 1.1, "OVER": 0.01, "REST": 60, "PT": [20, 15, 30, 35], "BURN": 1.9, "PEN": 10, "RANK": [90, 78, 55], "TMIN": 120, "TMAX": 240, "MIXMAX": 120, "SECMAX": 600};
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  let RM = !!(MQ && MQ.matches); if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { RM = e.matches; });
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  const TAU = Math.PI * 2;
  function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const fm = (v, d) => (Math.round(v * Math.pow(10, d == null ? 1 : d)) / Math.pow(10, d == null ? 1 : d)).toFixed(d == null ? 1 : d);
  const mss = s => Math.floor(s / 60) + ':' + String(Math.floor(s % 60)).padStart(2, '0');

  // ---------- 計算（scripts/gen_hotcake_yaku.py の simulate() と同じ） ----------
  function pot(mix) {
    const p = C.MIXH;
    if (mix <= p[0][0]) return p[0][1];
    for (let i = 1; i < p.length; i++) if (mix <= p[i][0]) { const a = p[i - 1], b = p[i]; return a[1] + (b[1] - a[1]) * (mix - a[0]) / (b[0] - a[0]); }
    const l = p[p.length - 1]; return Math.max(C.HFLOOR, l[1] - (mix - l[0]) * C.OVER);
  }
  function newSim(mix) {
    const N = C.N, r = rng(20261217 + mix), sf = lerp(1.25, 0.5, clamp((mix - 30) / 60, 0, 1)), bubs = [];
    for (let i = 0; i < 54; i++) bubs.push({ u: 0.04 + r() * 0.92, v: 0.06 + r() * 0.88, th: r() * 0.85, r: (0.05 + r() * 0.1) * sf });
    return { mix, P: pot(mix), mixF: mix < C.MIXLOW ? C.LOWA + C.LOWB * mix : 1, T: new Array(N).fill(C.ROOM), Tm: new Array(N).fill(C.ROOM), hold: new Array(N).fill(0),
      h: C.H0, esc: 0, bub: 0, rise: 0, t: 0, t1: 0, t2: 0, phase: 1, early: false, bubFlip: 0, bubs,
      c: [{ T: C.ROOM, d: 0, B: 0, first: true }, { T: C.ROOM, d: 0, B: 0, first: false }] };
  }
  function step(S, Tp) {
    const N = C.N, dt = C.DT, T = S.T, dx = S.h / N, k = C.ALPHA * dt / (dx * dx);
    const Tb = Tp == null ? (T[0] + C.BA * C.ROOM) / (1 + C.BA) : Math.min(C.BOIL, (T[0] + C.BI * Tp) / (1 + C.BI));
    const Ta = (T[N - 1] + C.BA * C.ROOM) / (1 + C.BA);
    const n = new Array(N); let g = 0;
    for (let i = 0; i < N; i++) {
      const lo = i === 0 ? 2 * (Tb - T[0]) : T[i - 1] - T[i], hi = i === N - 1 ? 2 * (Ta - T[i]) : T[i + 1] - T[i];
      n[i] = Math.min(C.BOIL, T[i] + k * (lo + hi));
    }
    for (let i = 0; i < N; i++) {
      if (n[i] > S.Tm[i]) S.Tm[i] = n[i];
      if (n[i] >= C.TDONE) S.hold[i] += dt;
      g += clamp((S.Tm[i] - C.G0) / (C.G1 - C.G0), 0, 1);
    }
    S.T = n; S.rise = g / N;
    if (S.phase === 1) {
      S.bub = clamp((S.rise - C.U0) / (C.U1 - C.U0), 0, 1);
      if (S.bub >= 1) S.esc = Math.min(1, S.esc + dt / C.ESC);
      S.c[1].d = Math.min(C.PREMAX, S.c[1].d + dt * C.PRE * clamp((n[N - 1] - 30) / 40, 0, 1));
    }
    S.h = C.H0 + (S.P - C.H0) * S.mixF * (S.early ? C.EARLY : 1) * S.rise * (1 - C.LOSS * S.esc);
    for (let j = 0; j < 2; j++) {
      const cc = S.c[j]; let tg;
      if (j === 0 && Tp != null) {
        if (cc.d < 1) { tg = Math.min(Tp, C.BOIL); cc.d += dt * Math.max(0, Tp - C.BOIL) / C.DRY * (0.2 + 0.8 * clamp((n[0] - 20) / 60, 0, 1)); }
        else tg = C.BOIL + C.CR * (Tp - C.BOIL);
      } else tg = j === 1 ? Ta : Tb;
      cc.T += (tg - cc.T) * Math.min(1, dt / C.TAU);
      if (cc.T > C.BOIL) cc.B += dt * C.KB * Math.pow(2, (cc.T - C.TM) / C.SC);
      if (cc.T > C.TC) cc.B += dt * C.KC * (cc.T - C.TC);
    }
    S.t += dt; if (S.phase === 1) S.t1 += dt; else if (S.phase === 2) S.t2 += dt;
  }
  function flip(S) {
    S.early = S.c[0].d < 1; S.bubFlip = S.bub;
    S.T.reverse(); S.Tm.reverse(); S.hold.reverse(); S.c.reverse(); S.phase = 2;
    for (const b of S.bubs) b.v = 1 - b.v;
  }
  function finish(S) { S.phase = 3; for (let i = 0, n = Math.round(C.REST / C.DT); i < n; i++) step(S, null); }
  const colScore = B => B < C.BOK[0] ? Math.pow(B / C.BOK[0], 1.2) : B <= C.BOK[1] ? 1 : Math.max(0, 1 - (B - C.BOK[1]) / 1.2);
  const colName = B => B < 0.25 ? '白っぽい' : B < C.BOK[0] ? 'うすい色' : B <= C.BOK[1] ? 'きつね色' : B <= C.BURN ? 'こげ茶色' : 'まっ黒こげ';
  function result(S) {
    const N = C.N; let ok = 0; for (const x of S.hold) if (x >= C.HOLD) ok++;
    const done = ok / N, B1 = S.c.find(c => c.first).B, B2 = S.c.find(c => !c.first).B;
    const color = C.PT[0] * colScore(B1) + C.PT[1] * colScore(B2), rise = C.PT[2] * clamp((S.h - C.H0) / (C.HMAX - C.H0), 0, 1), inside = C.PT[3] * Math.pow(done, 3);
    const pen = C.PEN * ((B1 > C.BURN ? 1 : 0) + (B2 > C.BURN ? 1 : 0)), total = Math.max(0, Math.round(color + rise + inside - pen));
    return { total, pen, rank: total >= C.RANK[0] ? 'S' : total >= C.RANK[1] ? 'A' : total >= C.RANK[2] ? 'B' : 'C', color, rise, inside, h: S.h, B1, B2, done, tmin: Math.min.apply(null, S.Tm),
      early: S.early, esc: S.esc, bubFlip: S.bubFlip, name1: colName(B1), name2: colName(B2), mix: S.mix, sec1: S.t1, sec2: S.t2 };
  }
  function bakeCalc(o) {
    const mix = o.mix == null ? C.MIXSTD : o.mix, temp = o.temp == null ? C.TSTD : o.temp, S = newSim(mix);
    for (let i = 0, n = Math.round((o.sec1 == null ? C.SEC1 : o.sec1) / C.DT); i < n; i++) step(S, temp);
    flip(S);
    for (let i = 0, n = Math.round((o.sec2 == null ? C.SEC2 : o.sec2) / C.DT); i < n; i++) step(S, temp);
    finish(S); const r = result(S); r.temp = temp; return r;
  }

  // ---------- 状態 ----------
  const st = { phase: 'mix', mix: 0, temp: C.TSTD, speed: 6, S: null, res: null, snd: false, heat: false, hint: true, demo: false, an: null, now: 0,
    swirl: 0, swirlT: 0, acc: 0, steam: [], panT: C.ROOM, tempUsed: C.TSTD, lumps: [], tb: [], spots: [], fx: [] };
  (() => { const r = rng(77);
    for (let i = 0; i < 48; i++) st.lumps.push({ a: r() * TAU, rr: Math.sqrt(r()) * 0.8, r: 0.035 + r() * 0.05, th: i < 6 ? 46 + r() * 30 : 5 + r() * 27 });
    for (let i = 0; i < 70; i++) st.tb.push({ a: r() * TAU, rr: Math.sqrt(r()) * 0.9, th: r() * 0.95, sz: 0.03 + r() * 0.035 });
    for (let i = 0; i < 30; i++) st.spots.push({ a: r() * TAU, rr: Math.sqrt(r()) * 0.86, sz: 0.06 + r() * 0.13, k: r() });
  })();

  // ---------- 色 ----------
  const BST = [[0, [247, 228, 176]], [0.45, [237, 200, 126]], [1.0, [203, 140, 62]], [1.6, [140, 84, 36]], [2.3, [74, 44, 20]], [3.2, [26, 18, 12]]];
  function bRGB(B) { B = clamp(B, 0, 3.2); for (let i = 1; i < BST.length; i++) if (B <= BST[i][0]) { const a = BST[i - 1], b = BST[i], t = (B - a[0]) / (b[0] - a[0]); return [0, 1, 2].map(j => Math.round(lerp(a[1][j], b[1][j], t))); } return BST[BST.length - 1][1]; }
  const bcol = (B, al) => { const c = bRGB(B); return 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',' + (al == null ? 1 : al) + ')'; };
  function tcol(T) { const t = clamp((T - C.ROOM) / (C.BOIL - C.ROOM), 0, 1), s = [[59, 130, 246], [45, 212, 191], [253, 224, 71], [249, 115, 22], [220, 38, 38]], x = t * 4, i = Math.min(3, Math.floor(x)), f = x - i; return 'rgb(' + [0, 1, 2].map(j => Math.round(lerp(s[i][j], s[i + 1][j], f))).join(',') + ')'; }
  function crumb(Tm) { const k = clamp((Tm - 55) / 25, 0, 1); return 'rgb(' + Math.round(lerp(243, 253, k)) + ',' + Math.round(lerp(220, 240, k)) + ',' + Math.round(lerp(160, 190, k)) + ')'; }

  // ---------- 音（はじめはオフ） ----------
  let AC = null, sz = null, szL = -1;
  function ac() { if (!st.snd) return null; try { AC = AC || new (window.AudioContext || window.webkitAudioContext)(); if (AC.state === 'suspended') AC.resume(); return AC; } catch (_) { return null; } }
  function beep(f, d, v, type) { const a = ac(); if (!a) return; try { const o = a.createOscillator(), g = a.createGain(); o.type = type || 'sine'; o.frequency.value = f; g.gain.setValueAtTime(v || 0.06, a.currentTime); g.gain.exponentialRampToValueAtTime(0.0001, a.currentTime + d); o.connect(g); g.connect(a.destination); o.start(); o.stop(a.currentTime + d); } catch (_) {} }
  function sizzle(lv) {
    lv = Math.round(lv * 50) / 50; if (lv === szL) return; szL = lv;
    if (!st.snd || !lv) { if (sz && AC) { try { sz.gain.setTargetAtTime(0, AC.currentTime, 0.1); } catch (_) {} } return; }
    const a = ac(); if (!a) return;
    try {
      if (!sz) { const b = a.createBuffer(1, a.sampleRate, a.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
        const s = a.createBufferSource(); s.buffer = b; s.loop = true; const f = a.createBiquadFilter(); f.type = 'highpass'; f.frequency.value = 3400; const g = a.createGain(); g.gain.value = 0; s.connect(f); f.connect(g); g.connect(a.destination); s.start(); sz = g; }
      sz.gain.setTargetAtTime(lv, a.currentTime, 0.2);
    } catch (_) {}
  }

  // ---------- 進行 ----------
  function stir(n) {
    if (st.phase !== 'mix') return;
    st.mix = clamp(st.mix + n, 0, C.MIXMAX); st.swirlT += n * (RM ? 0 : TAU * 0.55); if (RM) st.swirl = st.swirlT = st.mix * 1.3;
    beep(300 + (st.mix % 5) * 30, 0.05, 0.03, 'triangle'); ui();
  }
  function act() {
    if (st.an) return;
    if (st.phase === 'mix') { if (st.mix < 1) { flash('まず、ボウルをタップして生地をまぜましょう。'); return; } st.phase = 'heat'; beep(520, 0.1); }
    else if (st.phase === 'heat') { st.S = newSim(st.mix); st.tempUsed = st.temp; st.acc = 0; st.phase = 'side1'; st.an = { type: 'pour', t: 0, dur: RM ? 0.01 : 2.6 }; beep(240, 0.25, 0.05, 'sawtooth'); }
    else if (st.phase === 'side1') doFlip();
    else if (st.phase === 'side2') doPlate();
    else if (st.phase === 'result') { st.phase = 'heat'; st.S = null; st.demo = false; }
    ui();
  }
  function doFlip() { if (st.phase !== 'side1' || st.an) return; st.oldBub = st.S.bub; flip(st.S); st.phase = 'side2'; st.an = { type: 'flip', t: 0, dur: RM ? 0.01 : 1.5 }; beep(660, 0.12, 0.06); ui(); }
  function doPlate() {
    if (st.phase !== 'side2' || st.an) return;
    finish(st.S); st.res = result(st.S); st.res.temp = st.tempUsed; st.phase = 'result'; st.an = { type: 'plate', t: 0, dur: RM ? 0.01 : 1.3 }; st.steam.length = 0;
    if (st.res.total >= 75) { beep(784, 0.14, 0.06); setTimeout(() => beep(1047, 0.25, 0.06), 140); } else beep(330, 0.3, 0.05);
    if (!RM && st.res.total >= 75) { const r = rng(st.res.total * 31 + 5); for (let i = 0; i < 26; i++) st.fx.push({ x: r(), y: 0.2 + r() * 0.3, vx: (r() - 0.5) * 0.5, vy: -0.25 - r() * 0.45, life: 1.2 + r() * 0.8, t: 0, c: ['#f59e0b', '#fde047', '#fb7185', '#34d399'][i % 4] }); }
    showResult(); ui();
  }
  function reset() { st.phase = 'mix'; st.mix = 0; st.S = null; st.an = null; st.demo = false; st.swirl = st.swirlT = 0; st.steam.length = 0; st.fx.length = 0; ui(); }
  function demo() { reset(); st.demo = true; st.mix = C.MIXSTD; st.swirl = st.swirlT = 39; st.temp = C.TSTD; $('cT').value = C.TSTD; st.speed = 12; st.phase = 'heat'; st.demoW = 0.9; ui(); }
  let flashT = 0, flashS = '';
  function flash(s) { flashS = s; flashT = 2.2; }

  function tick(dt) {
    st.now += dt; if (flashT > 0) flashT -= dt;
    st.swirl += (st.swirlT - st.swirl) * Math.min(1, dt * 7);
    const hot = st.phase !== 'mix'; st.panT += ((hot ? st.temp : C.ROOM) - st.panT) * Math.min(1, dt * 5);
    if (st.an) { st.an.t += dt; if (st.an.t >= st.an.dur) st.an = null; }
    if (st.demo && st.phase === 'heat') { st.demoW -= dt; if (st.demoW <= 0) act(); }
    const baking = (st.phase === 'side1' || st.phase === 'side2') && !st.an && st.S;
    if (baking) {
      const S = st.S; st.acc += dt * st.speed; let n = 0;
      while (st.acc >= C.DT && n < 400) { step(S, st.temp); st.acc -= C.DT; n++;
        if (st.demo && st.phase === 'side1' && S.t1 >= C.SEC1) { doFlip(); break; }
        if (st.demo && st.phase === 'side2' && S.t2 >= C.SEC2) { doPlate(); break; }
        if (st.phase === 'side1' && S.t1 >= C.SECMAX) { doFlip(); break; }
        if (st.phase === 'side2' && S.t2 >= C.SECMAX) { doPlate(); break; } }
      st.tempUsed = st.temp;
    }
    sizzle(baking ? 0.02 + 0.04 * clamp((st.temp - 120) / 120, 0, 1) : 0);
    // 湯気
    if (!RM) {
      const S = st.S, lv = st.phase === 'result' ? 0.5 : baking ? clamp((S.c[0].T - 60) / 90, 0, 1.2) : 0;
      if (lv > 0 && Math.random() < dt * 14 * lv) st.steam.push({ x: (Math.random() - 0.5) * 1.1, y: 0, vx: (Math.random() - 0.5) * 0.12, t: 0, life: 1.3 + Math.random() * 1.1, r: 0.07 + Math.random() * 0.08, ph: Math.random() * 6 });
      for (let i = st.steam.length - 1; i >= 0; i--) { const p = st.steam[i]; p.t += dt; p.y -= dt * 0.42; p.x += (p.vx + Math.sin(st.now * 2 + p.ph) * 0.06) * dt; if (p.t > p.life) st.steam.splice(i, 1); }
      for (let i = st.fx.length - 1; i >= 0; i--) { const p = st.fx[i]; p.t += dt; p.x += p.vx * dt; p.y += p.vy * dt; p.vy += dt * 0.9; if (p.t > p.life) st.fx.splice(i, 1); }
    } else { st.steam.length = 0; st.fx.length = 0; }
    hud();
  }

  // ---------- 絵 ----------
  function fit(c) { const w = c.clientWidth || 600, h = c.clientHeight || 450, d = Math.min(2, window.devicePixelRatio || 1); if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); } const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); return { g, w, h }; }
  function rr(g, x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); g.beginPath(); g.moveTo(x + r, y); g.lineTo(x + w - r, y); g.quadraticCurveTo(x + w, y, x + w, y + r); g.lineTo(x + w, y + h - r); g.quadraticCurveTo(x + w, y + h, x + w - r, y + h); g.lineTo(x + r, y + h); g.quadraticCurveTo(x, y + h, x, y + h - r); g.lineTo(x, y + r); g.quadraticCurveTo(x, y, x + r, y); g.closePath(); }
  function text(g, s, x, y, size, col, al, wt) { g.font = (wt || 800) + ' ' + size + 'px ' + FONT; g.fillStyle = col || '#0f172a'; g.textAlign = al || 'left'; g.fillText(s, x, y); }
  function tag(g, s, x, y, size, bg, fg, al) { g.font = '800 ' + size + 'px ' + FONT; const w = g.measureText(s).width + 14, h = size + 9, x0 = al === 'center' ? x - w / 2 : al === 'right' ? x - w : x; g.fillStyle = bg; rr(g, x0, y - h + 4, w, h, h / 2); g.fill(); g.fillStyle = fg; g.textAlign = 'left'; g.fillText(s, x0 + 7, y - 1); return w; }
  function bg(g, w, h) {
    const sp = h * 0.42; g.fillStyle = '#fdf3e3'; g.fillRect(0, 0, w, sp);
    g.strokeStyle = 'rgba(180,140,90,.16)'; g.lineWidth = 1; const ts = Math.max(34, w / 9);
    for (let x = ts * 0.5; x < w; x += ts) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, sp); g.stroke(); }
    for (let y = ts * 0.4; y < sp; y += ts) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
    const gr = g.createLinearGradient(0, sp, 0, h); gr.addColorStop(0, '#e9cda4'); gr.addColorStop(1, '#d2ab7c'); g.fillStyle = gr; g.fillRect(0, sp, w, h - sp);
    g.strokeStyle = 'rgba(120,80,40,.13)'; for (let i = 1; i < 6; i++) { const y = sp + (h - sp) * i / 6; g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(w * 0.3, y + 5, w * 0.6, y - 5, w, y + 2); g.stroke(); }
    g.fillStyle = 'rgba(120,80,40,.25)'; g.fillRect(0, sp - 2, w, 3);
  }
  function drawSection(g, x, y, w, hh, S, o) {
    o = o || {}; const pc = Math.min((hh - 62) / 2.9, (w - 52) / 7.2), sw = 7 * pc, sx = x + 36 + (w - 42 - sw) / 2, by = y + hh - 30, sh = S.h * pc, top = by - sh, N = C.N, rad = Math.min(sh * 0.48, pc * 0.55);
    // フライパン／お皿
    if (o.pan != null) { const hot = clamp((o.pan - 60) / 180, 0, 1); g.fillStyle = '#1f2937'; rr(g, x + 8, by, w - 16, 12, 5); g.fill();
      const gr = g.createLinearGradient(0, by + 12, 0, by + 26); gr.addColorStop(0, 'rgba(249,115,22,' + (0.3 + 0.6 * hot) + ')'); gr.addColorStop(1, 'rgba(249,115,22,0)'); g.fillStyle = gr; g.fillRect(x + 20, by + 12, w - 40, 14);
      if (!RM) { g.strokeStyle = 'rgba(239,68,68,.75)'; g.lineWidth = 2; for (let i = 0; i < 5; i++) { const ax = sx + sw * (0.12 + i * 0.19), ph = (st.now * 1.2 + i * 0.3) % 1; g.globalAlpha = 1 - ph; g.beginPath(); g.moveTo(ax, by - 2 - ph * 10); g.lineTo(ax, by - 10 - ph * 10); g.moveTo(ax - 3, by - 7 - ph * 10); g.lineTo(ax, by - 11 - ph * 10); g.lineTo(ax + 3, by - 7 - ph * 10); g.stroke(); } g.globalAlpha = 1; }
    } else { g.fillStyle = '#fff'; g.strokeStyle = '#cbd5e1'; g.lineWidth = 1.5; rr(g, x + 14, by, w - 28, 8, 4); g.fill(); g.stroke(); }
    g.save();
    if (o.fl != null) { const mx = sx + sw / 2, cyy = by - sh / 2, q = Math.cos(Math.PI * o.fl); g.translate(mx, cyy - (o.lift || 0)); g.scale(1, (q < 0 ? -1 : 1) * Math.max(0.06, Math.abs(q))); g.translate(-mx, -cyy); }
    rr(g, sx, top, sw, sh, rad); g.save(); g.clip();
    for (let i = 0; i < N; i++) { const y1 = by - sh * (i + 1) / N; g.fillStyle = o.heat ? tcol(S.T[i]) : crumb(S.Tm[i]); g.fillRect(sx, y1 - 0.5, sw, sh / N + 1); }
    if (!o.heat) { for (let i = 0; i < N; i++) { if (S.hold[i] >= C.HOLD || S.phase !== 3) continue; const y1 = by - sh * (i + 1) / N; g.fillStyle = 'rgba(214,150,60,.5)'; g.fillRect(sx + sw * 0.06, y1 - 0.5, sw * 0.88, sh / N + 1); g.fillStyle = 'rgba(255,255,255,.35)'; g.fillRect(sx + sw * 0.2, y1 + 1, sw * 0.5, 1.5); } }
    for (const b of S.bubs) { const li = clamp(Math.floor(b.v * N), 0, N - 1), gq = clamp((S.Tm[li] - C.G0) / (C.G1 - C.G0), 0, 1); if (gq <= b.th * 0.6) continue; const q = b.r * pc * (0.35 + 0.65 * gq) * (S.h / Math.max(S.P, 1.2) + 0.35);
      g.fillStyle = o.heat ? 'rgba(255,255,255,.55)' : 'rgba(255,251,232,.95)'; g.beginPath(); g.ellipse(sx + b.u * sw, by - b.v * sh, q * 1.15, q, 0, 0, TAU); g.fill(); g.strokeStyle = 'rgba(160,115,45,.55)'; g.lineWidth = 1; g.stroke(); }
    if (S.phase === 1 && !RM && S.rise > 0.08) { for (let i = 0; i < 9; i++) { const ph = (st.now * (0.35 + i * 0.03) + i * 0.37) % 1, lim = clamp(S.rise * 1.5, 0, 1); if (ph > lim) continue; g.fillStyle = 'rgba(255,255,255,.8)'; g.beginPath(); g.arc(sx + sw * (0.08 + ((i * 0.37) % 0.84)) + Math.sin(st.now * 3 + i) * 2, by - ph * sh, 1.8 + (i % 3), 0, TAU); g.fill(); } }
    g.restore();
    // 焼けた表面（下・上）
    const c0 = S.c[0], c1 = S.c[1];
    g.lineCap = 'round'; g.lineWidth = Math.max(3, pc * 0.13);
    if (c0.d > 0.05 || c0.B > 0.02) { g.strokeStyle = bcol(Math.max(c0.B, 0.3 * c0.d), clamp(c0.d * 1.2, 0.2, 1)); g.beginPath(); g.moveTo(sx + rad, by - 1.5); g.lineTo(sx + sw - rad, by - 1.5); g.stroke(); }
    if (c1.B > 0.02) { g.strokeStyle = bcol(c1.B); g.beginPath(); g.moveTo(sx + rad, top + 1.5); g.lineTo(sx + sw - rad, top + 1.5); g.stroke(); }
    g.strokeStyle = 'rgba(120,80,30,.55)'; g.lineWidth = 1.2; rr(g, sx, top, sw, sh, rad); g.stroke();
    if (S.phase === 1 && S.bub > 0.02) { const n = Math.round(S.bub * 12); for (let i = 0; i < n; i++) { const u = 0.1 + ((i * 0.618) % 0.8), pz = RM ? 0.6 : (st.now * 1.3 + i * 0.41) % 1; g.fillStyle = 'rgba(255,253,240,.95)'; g.strokeStyle = 'rgba(160,115,45,.7)'; g.lineWidth = 1; g.beginPath(); g.arc(sx + u * sw, top + 1, 2 + pz * 3.2, Math.PI, 0); g.fill(); g.stroke(); } }
    g.restore();
    // ものさし
    const rx = sx - 14; g.strokeStyle = '#475569'; g.lineWidth = 1.2; g.beginPath(); g.moveTo(rx, by); g.lineTo(rx, by - 2.5 * pc); g.stroke();
    for (let i = 0; i <= 5; i++) { const yy = by - i * 0.5 * pc; g.beginPath(); g.moveTo(rx, yy); g.lineTo(rx - (i % 2 ? 4 : 7), yy); g.stroke(); if (i && i % 2 === 0) text(g, (i / 2) + 'cm', rx - 8, yy + 4, 9.5, '#475569', 'right', 700); }
    if (o.fl == null) { g.strokeStyle = '#b45309'; g.setLineDash([4, 3]); g.beginPath(); g.moveTo(rx, top); g.lineTo(sx + sw + 6, top); g.stroke(); g.setLineDash([]); }
    if (o.title) text(g, o.title, x + 10, y + 16, 12.5, '#78350f');
    if (o.l1) text(g, o.l1, x + 10, y + 33, 11.5, '#334155', 'left', 700);
    if (o.l2) text(g, o.l2, x + 10, y + 48, 11.5, '#334155', 'left', 700);
  }
  function secLabels(S, pan) {
    const mid = (S.T[C.N / 2 - 1] + S.T[C.N / 2]) / 2;
    return { l1: '厚さ ' + fm(S.h) + 'cm ／ まん中 ' + Math.round(mid) + '℃', l2: pan != null ? 'フライパンがわの表面 ' + Math.round(S.c[0].T) + '℃ ／ 上の表面 ' + Math.round(S.c[1].T) + '℃' : 'いちばん冷たかったところ：さいこう ' + Math.round(Math.min.apply(null, S.Tm)) + '℃' };
  }
  function panel(g, x, y, w, h) { g.fillStyle = 'rgba(255,253,247,.93)'; rr(g, x, y, w, h, 12); g.fill(); g.strokeStyle = 'rgba(146,64,14,.35)'; g.lineWidth = 1; g.stroke(); }
  function drawPlate(g, ax, ay, aw, ah) {
    const S = st.S, r = st.res, cx = ax + aw * 0.5, cy = ay + ah * 0.6, rx = Math.min(aw * 0.4, ah * 0.62), ry = rx * 0.4, a = st.an && st.an.type === 'plate' ? st.an.t / st.an.dur : 1, e = 1 - Math.pow(1 - a, 3);
    g.fillStyle = 'rgba(80,50,20,.2)'; g.beginPath(); g.ellipse(cx, cy + ry * 0.22, rx * 1.03, ry * 1.03, 0, 0, TAU); g.fill();
    let gr = g.createRadialGradient(cx, cy - ry * 0.3, rx * 0.2, cx, cy, rx); gr.addColorStop(0, '#fff'); gr.addColorStop(0.7, '#f8fafc'); gr.addColorStop(1, '#dbe3ec'); g.fillStyle = gr; g.beginPath(); g.ellipse(cx, cy, rx, ry, 0, 0, TAU); g.fill();
    g.strokeStyle = '#cbd5e1'; g.lineWidth = 1.5; g.stroke(); g.beginPath(); g.ellipse(cx, cy, rx * 0.72, ry * 0.72, 0, 0, TAU); g.stroke();
    const cr = rx * 0.6, cry = ry * 0.6, hp = S.h * rx * 0.085, dy = (1 - e) * -ah * 0.5, topC = S.c.find(c => c.first), botC = S.c.find(c => !c.first), ty = cy - hp + dy;
    g.fillStyle = bcol(botC.B); g.beginPath(); g.ellipse(cx, cy + dy, cr, cry, 0, 0, TAU); g.fill();
    gr = g.createLinearGradient(0, ty, 0, cy + dy); gr.addColorStop(0, bcol(topC.B * 0.8)); gr.addColorStop(0.25, '#f1d894'); gr.addColorStop(0.75, '#efd48e'); gr.addColorStop(1, bcol(botC.B * 0.8)); g.fillStyle = gr; g.fillRect(cx - cr, ty, cr * 2, hp);
    g.save(); g.translate(cx, ty); g.scale(1, cry / cr); g.beginPath(); g.arc(0, 0, cr, 0, TAU); g.clip();
    gr = g.createRadialGradient(0, 0, cr * 0.1, 0, 0, cr); gr.addColorStop(0, bcol(topC.B * 0.96)); gr.addColorStop(0.72, bcol(topC.B * 1.06)); gr.addColorStop(0.9, bcol(topC.B * 0.8)); gr.addColorStop(1, bcol(topC.B * 0.45 + 0.05)); g.fillStyle = gr; g.fillRect(-cr, -cr, cr * 2, cr * 2);
    for (const s of st.spots) { g.fillStyle = bcol(topC.B * (s.k < 0.5 ? 1.3 : 0.78), 0.16); g.beginPath(); g.arc(s.rr * cr * Math.cos(s.a), s.rr * cr * Math.sin(s.a), s.sz * cr, 0, TAU); g.fill(); }
    g.restore();
    g.strokeStyle = 'rgba(120,80,30,.45)'; g.lineWidth = 1.2; g.beginPath(); g.ellipse(cx, ty, cr, cry, 0, 0, TAU); g.stroke();
    if (a >= 1) { // シロップとバター
      g.fillStyle = 'rgba(180,90,10,.62)'; g.beginPath(); g.ellipse(cx + cr * 0.05, ty + cry * 0.05, cr * 0.5, cry * 0.42, 0.2, 0, TAU); g.fill();
      g.beginPath(); g.moveTo(cx + cr * 0.4, ty); g.quadraticCurveTo(cx + cr * 0.82, ty + cry * 0.6, cx + cr * 0.7, ty + cry * 0.75 + hp * 0.9); g.quadraticCurveTo(cx + cr * 0.55, ty + cry * 0.9, cx + cr * 0.5, ty + cry * 0.3); g.fill();
      g.fillStyle = 'rgba(255,255,255,.35)'; g.beginPath(); g.ellipse(cx - cr * 0.1, ty - cry * 0.08, cr * 0.2, cry * 0.1, 0.2, 0, TAU); g.fill();
      const bs = cr * 0.2; g.fillStyle = '#fde68a'; g.beginPath(); g.ellipse(cx, ty + bs * 0.12, bs * 0.95, bs * 0.42, 0, 0, TAU); g.fill();
      g.fillStyle = '#fcd34d'; g.beginPath(); g.moveTo(cx - bs * 0.7, ty - bs * 0.05); g.lineTo(cx, ty + bs * 0.2); g.lineTo(cx + bs * 0.7, ty - bs * 0.05); g.lineTo(cx, ty - bs * 0.3); g.closePath(); g.fill();
      g.fillStyle = '#fef3c7'; g.beginPath(); g.moveTo(cx - bs * 0.7, ty - bs * 0.22); g.lineTo(cx, ty + bs * 0.03); g.lineTo(cx + bs * 0.7, ty - bs * 0.22); g.lineTo(cx, ty - bs * 0.47); g.closePath(); g.fill();
      g.fillStyle = '#fbbf24'; g.beginPath(); g.moveTo(cx - bs * 0.7, ty - bs * 0.22); g.lineTo(cx, ty + bs * 0.03); g.lineTo(cx, ty + bs * 0.2); g.lineTo(cx - bs * 0.7, ty - bs * 0.05); g.closePath(); g.fill();
      drawSteam(g, cx, ty - cry * 0.3, cr);
      const col = r.rank === 'S' ? '#b45309' : r.rank === 'A' ? '#3f6212' : r.rank === 'B' ? '#1d4ed8' : '#6b7280';
      tag(g, r.total + '点　' + r.rank, cx, ay + 34, Math.min(26, aw * 0.07), 'rgba(255,255,255,.95)', col, 'center');
    }
    for (const p of st.fx) { g.fillStyle = p.c; g.globalAlpha = clamp(1 - p.t / p.life, 0, 1); g.save(); g.translate(ax + p.x * aw, ay + p.y * ah); g.rotate(p.t * 5); g.fillRect(-4, -2, 8, 4); g.restore(); } g.globalAlpha = 1;
  }
  // ---------- 画面の文字 ----------
  let hudS = '', statS = '';
  function hud() {
    const S = st.S; let s;
    if (st.phase === 'mix') s = '🥣 まぜる：' + st.mix + '回';
    else if (st.phase === 'heat') s = '🔥 フライパン ' + st.temp + '℃';
    else if (st.phase === 'result') s = '🍽 できあがり';
    else s = '⏱ おもて ' + mss(S.t1) + (st.phase === 'side2' ? '　うら ' + mss(S.t2) : '') + '<br>🔥 ' + st.temp + '℃　×' + st.speed;
    if (s !== hudS) { hudS = s; }
    let m;
    if (flashT > 0) m = flashS;
    else if (st.phase === 'mix') m = st.mix < 1 ? 'ボウルをタップして、生地をまぜましょう。めやすは' + C.MIXSTD + '回（右に15回・左に15回）。' : st.mix < C.MIXLOW ? 'まだ粉っぽい。もう少しまぜよう（今 ' + st.mix + '回）。' : st.mix <= 40 ? 'ちょうどいい！ ダマが少しのこるくらいでOK（今 ' + st.mix + '回）。「まぜおわった」をおそう。' : st.mix < 60 ? 'そろそろ、まぜすぎ（今 ' + st.mix + '回）。ふくらみがへってきます。' : 'まぜすぎ！（今 ' + st.mix + '回）グルテンが強くなり、ガスもぬけて、うすく・かたくなります。';
    else if (st.phase === 'heat') m = 'フライパンの温度を決めて、「生地を流す」をおそう。ホットプレートのめやすは約' + C.TSTD + '℃（今 ' + st.temp + '℃）。';
    else if (st.phase === 'side1') { const b = S.bub;
      m = !st.hint ? 'おもてを焼いています。表面の泡を見て、ひっくり返そう。' : S.c[0].d < 1 ? 'まだ底がかたまっていません。今ひっくり返すと、くずれます。' : b < 0.05 ? '下からあたたまっています。まだ泡は出ていません。' : b < C.SIG[0] ? '小さな泡が出はじめた。もう少し。' : b <= C.SIG[1] ? '✨ 泡がプツプツ！ ひっくり返す合図です（画面をタップ）。' : b < 1 ? '泡がふえてきた。いそいで、ひっくり返そう。' : '泡が出すぎ！ ガスがにげて、ふくらみがへっています。';
      if (S.c[0].B > 1.6) m += '　⚠ 下がこげてきた！'; }
    else if (st.phase === 'side2') { const ok = S.hold.filter(x => x >= C.HOLD - C.REST).length / C.N;
      m = !st.hint ? 'うらを焼いています。焼けたと思ったら「お皿にのせる」。' : S.c[0].B > 1.6 ? '⚠ うらがこげてきた！「お皿にのせる」をおそう。' : ok >= 1 && S.c[0].B >= C.BOK[0] ? '✨ 中まで火が通り、色もついた。「お皿にのせる」をおそう。' : ok < 1 ? 'うらを焼いています。まだ、中まで火が通っていません。' : '中まで火が通りました。うらの色は、まだうすめです。'; }
    else m = st.res ? 'できあがり！ ' + st.res.total + '点（' + st.res.rank + '）。下の「② 採点」を見てみよう。' : '';
    if (m !== statS) { statS = m; $('hcStat').textContent = m; }
  }
  function ui() {
    const p = st.phase, a = $('hcAct'), idx = { mix: 0, heat: 1, side1: 3, side2: 4, result: 5 }[p];
    a.textContent = p === 'mix' ? '✅ まぜおわった（フライパンへ）' : p === 'heat' ? '🫗 生地を流す' : p === 'side1' ? '🔄 ひっくり返す' : p === 'side2' ? '🍽 お皿にのせる' : '🥞 もう1まい焼く';
    $('hcStir').disabled = $('hcStir5').disabled = $('cM').disabled = p !== 'mix';
    [].forEach.call($('hcSteps').children, (li, i) => { const on = p === 'side1' && st.an && st.an.type === 'pour' ? i === 2 : i === idx; li.className = on ? 'on' : i < idx ? 'done' : ''; });
    $('vT').textContent = st.temp + '℃'; const ct = C.BOIL + C.CR * (st.temp - C.BOIL);
    $('vTs').textContent = (st.temp < 145 ? '弱い：色がつきにくい' : st.temp <= 175 ? 'ちょうどよい（めやす' + C.TSTD + '℃）' : st.temp <= 200 ? '強い：こげやすい' : 'とても強い：すぐこげる') + '。かわいた表面は約' + Math.round(ct) + '℃（設定）';
    $('cM').value = st.mix; $('vM').textContent = st.mix + '回'; $('vMs').textContent = 'いちばんふくらんだときの厚さ：約' + fm(C.H0 + (pot(st.mix) - C.H0) * (st.mix < C.MIXLOW ? C.LOWA + C.LOWB * st.mix : 1)) + 'cm';
    [].forEach.call($('hcSp').querySelectorAll('button'), b => b.classList.toggle('on', +b.dataset.s === st.speed));
    hud();
  }
  function showResult() {
    const r = st.res; if (!r) return;
    $('rTot').textContent = r.total + '点（' + r.rank + '）'; $('rTotS').textContent = r.temp + '℃・おもて' + mss(r.sec1) + '・うら' + mss(r.sec2) + '・' + r.mix + '回';
    $('rCol').textContent = fm(r.color) + '点'; $('rColS').textContent = 'おもて：' + r.name1 + '／うら：' + r.name2; $('bCol').style.width = (r.color / (C.PT[0] + C.PT[1]) * 100) + '%';
    $('rRise').textContent = fm(r.rise) + '点'; $('rRiseS').textContent = '厚さ ' + fm(r.h) + 'cm（さいこう' + C.HMAX + 'cm）'; $('bRise').style.width = (r.rise / C.PT[2] * 100) + '%';
    $('rIn').textContent = fm(r.inside) + '点'; $('rInS').textContent = '火が通った割合 ' + Math.round(r.done * 100) + '%'; $('bIn').style.width = (r.inside / C.PT[3] * 100) + '%';
    const t = [];
    if (r.rank === 'S') t.push('🎉 おみごと！ きつね色で、ふっくら、中までしっかり。');
    if (r.early) t.push('ひっくり返すのが早すぎて、底がかたまる前だったので、形がくずれました（ふくらみが' + C.EARLY + '倍）。');
    if (r.esc > 0.15) t.push('泡が出すぎるまで待ったので、ガスがにげて、ふくらみがへりました。');
    if (r.done < 1) t.push('中に、' + C.TDONE + '℃で1分にとどかなかったところがあります（生焼け）。時間を長くしてみましょう。火を強くしても、中は早く焼けません。');
    if (r.pen) t.push('こげました（まっ黒こげの面は、1面につき' + C.PEN + '点引きます）。温度が高すぎるか、時間が長すぎます。');
    else if (r.B1 > C.BOK[1] || r.B2 > C.BOK[1]) t.push('少し焼きすぎの色です。温度を下げるか、時間を短くしてみましょう。');
    if (r.B1 < C.BOK[0] || r.B2 < C.BOK[0]) t.push('色がうすい面があります。表面が' + C.TM + '℃くらいにならないと、メイラード反応が進みません。温度を上げるか、時間を長くしてみましょう。');
    if (r.mix >= 60) t.push('まぜすぎで、ふくらみが小さくなりました（グルテンとガスぬけ）。めやすは' + C.MIXSTD + '回です。');
    else if (r.mix < C.MIXLOW) t.push('まぜ方が足りず、ふくらみにむらが出ました。めやすは' + C.MIXSTD + '回です。');
    if (!t.length) t.push('なかなかの出来です。' + C.RANK[0] + '点以上でSです。');
    $('hcNote').textContent = t.join(' ');
  }

  // ---------- 入力 ----------
  $('hcAct').addEventListener('click', act);
  $('hcStir').addEventListener('click', () => stir(1)); $('hcStir5').addEventListener('click', () => stir(5));
  $('hcReset').addEventListener('click', reset); $('hcDemo').addEventListener('click', demo);
  $('cT').addEventListener('input', e => { st.temp = +e.target.value; ui(); });
  $('cM').addEventListener('input', e => { if (st.phase !== 'mix') return; const v = +e.target.value; st.swirlT += (v - st.mix) * (RM ? 0 : 0.5); st.mix = v; ui(); });
  $('hcSp').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; st.speed = +b.dataset.s; ui(); });
  $('oHeat').addEventListener('change', e => { st.heat = e.target.checked; }); $('oHint').addEventListener('change', e => { st.hint = e.target.checked; });
  document.addEventListener('keydown', e => { if (e.code !== 'Space' || /INPUT|BUTTON|TEXTAREA|SELECT|SUMMARY|A/.test(e.target.tagName)) return; const r = $('view3d').getBoundingClientRect(); if (r.bottom < 0 || r.top > innerHeight) return; e.preventDefault(); if (st.phase === 'mix') stir(1); else act(); });

  // ---------- 実験モード ----------
  const lab = { tab: 0, v: [60, 120, 30, 180], play: false, snap: null, acc: 0 };
  const LT = [
    { n: '🌡 生地の温度', min: 20, max: 100, step: 1, u: '℃', sp: 14 },
    { n: '⏱ 焼いた時間', min: 0, max: 300, step: 5, u: '秒', sp: 50 },
    { n: '🥣 まぜた回数', min: 5, max: 120, step: 1, u: '回', sp: 18 },
    { n: '⏱ 焼きはじめてからの時間（' + C.TSTD + '℃・' + C.MIXSTD + '回）', min: 0, max: 360, step: 5, u: '秒', sp: 45 },
  ];
  const LR = rng(4242), LG = [], LNODE = [], LLINK = [];
  for (let i = 0; i < 18; i++) LG.push({ u: 0.06 + LR() * 0.88, v: 0.1 + LR() * 0.8, k: 0.55 + LR() * 0.9, th: LR() * 0.5 });
  for (let i = 0; i < 34; i++) LNODE.push({ u: 0.05 + LR() * 0.9, v: 0.06 + LR() * 0.88 });
  for (let i = 0; i < LNODE.length; i++) for (let j = i + 1; j < LNODE.length; j++) { const d = Math.hypot(LNODE[i].u - LNODE[j].u, LNODE[i].v - LNODE[j].v); if (d < 0.3) LLINK.push({ i, j, d, k: LR() }); }
  LLINK.sort((a, b) => a.k - b.k);
  function snaps() { if (lab.snap) return lab.snap; const S = newSim(C.MIXSTD), out = []; const cp = () => ({ mix: S.mix, P: S.P, T: S.T.slice(), Tm: S.Tm.slice(), hold: S.hold.slice(), h: S.h, bub: S.bub, rise: S.rise, phase: 1, bubs: S.bubs, esc: S.esc, c: S.c.map(c => Object.assign({}, c)) });
    out.push(cp()); for (let t = 5; t <= 360; t += 5) { for (let i = 0; i < 5 / C.DT; i++) step(S, C.TSTD); out.push(cp()); } lab.snap = out; return out; }
  const bAt = (Ts, t) => t * ((Ts > C.BOIL ? C.KB * Math.pow(2, (Ts - C.TM) / C.SC) : 0) + (Ts > C.TC ? C.KC * (Ts - C.TC) : 0));
  function labDraw() {
    const { g, w, h } = fit($('hcLab')), v = lab.v[lab.tab]; g.clearRect(0, 0, w, h); g.fillStyle = '#fffaf0'; g.fillRect(0, 0, w, h);
    const sm = w < 480; let note = '';
    if (lab.tab === 0) {
      const gq = clamp((v - C.G0) / (C.G1 - C.G0), 0, 1), bx = w * 0.08, bw = w * 0.84, by = h - 44, bh0 = h * 0.26, bh = bh0 * (1 + 1.25 * gq);
      text(g, '生地を大きくして見た絵', 12, 20, 13, '#78350f'); text(g, '小さい白いつぶ＝ベーキングパウダー ／ 泡＝二酸化炭素（CO₂）', 12, 38, sm ? 10 : 12, '#334155', 'left', 700);
      g.fillStyle = '#1f2937'; rr(g, bx - 10, by, bw + 20, 12, 5); g.fill(); const gr = g.createLinearGradient(0, by + 12, 0, by + 28); gr.addColorStop(0, 'rgba(249,115,22,' + (0.15 + 0.75 * clamp((v - 20) / 80, 0, 1)) + ')'); gr.addColorStop(1, 'rgba(249,115,22,0)'); g.fillStyle = gr; g.fillRect(bx, by + 12, bw, 16);
      g.fillStyle = o_crumb(v); rr(g, bx, by - bh, bw, bh, 14); g.fill(); g.strokeStyle = 'rgba(120,80,30,.55)'; g.lineWidth = 1.5; g.stroke();
      g.strokeStyle = '#b45309'; g.setLineDash([5, 4]); g.beginPath(); g.moveTo(bx, by - bh0); g.lineTo(bx + bw, by - bh0); g.stroke(); g.setLineDash([]); tag(g, 'はじめの高さ', bx + 6, by - bh0 + 2, 10, 'rgba(255,250,240,.9)', '#b45309');
      for (const p of LG) { const x = bx + p.u * bw, y = by - p.v * bh, a = clamp(0.08 + gq * 1.15 - p.th * 0.5, 0.06, 1), q = (3 + 15 * a * p.k) * (sm ? 0.8 : 1), wob = RM ? 0 : Math.sin(st.now * 2 + p.u * 20) * 1.5 * gq;
        g.fillStyle = 'rgba(255,253,240,.95)'; g.strokeStyle = 'rgba(160,115,45,.65)'; g.lineWidth = 1.2; g.beginPath(); g.arc(x, y + wob, q, 0, TAU); g.fill(); g.stroke();
        if (q > 11) text(g, 'CO₂', x, y + wob + 3.5, 9, '#92400e', 'center');
        const gs = 3.2 * (1 - 0.7 * gq); g.fillStyle = '#fff'; g.strokeStyle = '#94a3b8'; g.beginPath(); g.arc(x - q * 0.2, y + wob + q * 0.55 + gs, gs, 0, TAU); g.fill(); g.stroke(); }
      tag(g, '生地の温度 ' + v + '℃', w - 12, 62, 13, '#78350f', '#fff', 'right');
      note = v < C.G0 ? '水分にふれたときから、二酸化炭素は少しずつ出ています。' + C.G0 + '℃をこえると、泡がふえはじめます（温度は設定）。' : v < C.G1 ? '熱で二酸化炭素がふえて、泡が大きくなり、生地を持ち上げています。今の高さは、はじめの約' + fm(1 + 1.25 * gq) + '倍。' : '泡がいっぱいになり、まわりの生地もかたまって、ふっくらした形がのこります。炭酸水素ナトリウム → 炭酸ナトリウム＋水＋二酸化炭素。';
    } else if (lab.tab === 1) {
      const x0 = w * 0.08, x1 = w * 0.94, y0 = h * 0.27, sh = h * 0.2, X = T => x0 + (x1 - x0) * (T - 100) / 120;
      text(g, '同じ時間だけ焼いたとき、表面の温度で色はどう変わる？', 12, 20, sm ? 11.5 : 13, '#78350f');
      for (let i = 0; i < 120; i++) { const T = 100 + i; g.fillStyle = bcol(bAt(T + 0.5, v)); g.fillRect(X(T), y0, (x1 - x0) / 120 + 1, sh); }
      g.strokeStyle = '#78350f'; g.lineWidth = 1.5; g.strokeRect(x0, y0, x1 - x0, sh);
      for (let T = 100; T <= 220; T += 20) { g.strokeStyle = '#475569'; g.beginPath(); g.moveTo(X(T), y0 + sh); g.lineTo(X(T), y0 + sh + 6); g.stroke(); text(g, T + '℃', X(T), y0 + sh + 19, 10.5, '#475569', 'center', 700); }
      text(g, '表面の温度 →', x0, y0 + sh + 36, 10.5, '#475569', 'left', 700);
      g.fillStyle = 'rgba(132,204,22,.25)'; g.fillRect(X(C.TM), y0 - 16, X(C.TM2) - X(C.TM), 12); g.strokeStyle = '#4d7c0f'; g.strokeRect(X(C.TM), y0 - 16, X(C.TM2) - X(C.TM), 12); text(g, 'みどり＝メイラード反応が速い ' + C.TM + '〜' + C.TM2 + '℃', x0, y0 - 24, sm ? 10 : 11.5, '#3f6212');
      g.strokeStyle = '#b91c1c'; g.setLineDash([4, 3]); g.beginPath(); g.moveTo(X(C.TC), y0 - 18); g.lineTo(X(C.TC), y0 + sh); g.stroke(); g.setLineDash([]); text(g, C.TC + '℃〜 砂糖のカラメル化', X(C.TC) + 4, y0 - 6, sm ? 10 : 11.5, '#b91c1c');
      const ps = [130, 160, 200], cy = h * 0.79, r = Math.min(h * 0.1, w * 0.11);
      ps.forEach((p, i) => { const cx = w * (0.2 + i * 0.3), Ts = C.BOIL + C.CR * (p - C.BOIL), tt = Math.max(0, v - 45), B = bAt(Ts, tt);
        const gr = g.createRadialGradient(cx, cy, r * 0.1, cx, cy, r); gr.addColorStop(0, bcol(B * 0.96)); gr.addColorStop(0.75, bcol(B * 1.06)); gr.addColorStop(1, bcol(B * 0.5 + 0.05)); g.fillStyle = gr; g.beginPath(); g.arc(cx, cy, r, 0, TAU); g.fill(); g.strokeStyle = 'rgba(120,80,30,.5)'; g.lineWidth = 1.2; g.stroke();
        text(g, 'フライパン' + p + '℃', cx, cy - r - 8, sm ? 10.5 : 12, '#334155', 'center'); text(g, '表面 約' + Math.round(Ts) + '℃', cx, cy + r + 14, sm ? 10 : 11, '#475569', 'center', 700); text(g, colName(B), cx, cy + r + 28, sm ? 10.5 : 11.5, '#78350f', 'center'); });
      tag(g, mss(v) + ' 焼いた', x1, y0 + sh + 38, 12, '#78350f', '#fff', 'right');
      note = '上の帯は、表面の温度ごとの色です。下の3つは、フライパンの温度をかえたときのホットケーキ（表面がかわくまでの45秒は色がつかないとした設定）。温度が高いほど、色は速く進みます。色の速さは設定です。';
    } else if (lab.tab === 2) {
      const k = clamp((v - 10) / 90, 0, 1), L = sm ? [w * 0.04, h * 0.1, w * 0.92, h * 0.4] : [w * 0.04, h * 0.14, w * 0.44, h * 0.72], R = sm ? [w * 0.04, h * 0.56, w * 0.92, h * 0.4] : [w * 0.53, h * 0.14, w * 0.43, h * 0.72];
      text(g, 'まぜた回数 ' + v + '回：生地の中（大きくした絵）', 12, sm ? 16 : 22, sm ? 11.5 : 13, '#78350f');
      g.fillStyle = '#f6e3ad'; rr(g, L[0], L[1], L[2], L[3], 12); g.fill(); g.strokeStyle = 'rgba(120,80,30,.5)'; g.lineWidth = 1.2; g.stroke();
      g.save(); rr(g, L[0], L[1], L[2], L[3], 12); g.clip();
      const nl = Math.round(LLINK.length * k); g.strokeStyle = 'rgba(180,83,9,' + (0.3 + 0.5 * k) + ')'; g.lineWidth = 1 + 2 * k;
      for (let i = 0; i < nl; i++) { const a = LNODE[LLINK[i].i], b = LNODE[LLINK[i].j], wv = RM ? 0 : Math.sin(st.now * 1.5 + i) * 2 * (1 - k); g.beginPath(); g.moveTo(L[0] + a.u * L[2], L[1] + a.v * L[3]); g.quadraticCurveTo(L[0] + (a.u + b.u) / 2 * L[2] + wv, L[1] + (a.v + b.v) / 2 * L[3] - wv, L[0] + b.u * L[2], L[1] + b.v * L[3]); g.stroke(); }
      const br = lerp(sm ? 13 : 17, 4.5, clamp((v - 30) / 60, 0, 1)) * (v < 30 ? 1 : 1), nb = Math.round(lerp(9, 16, k));
      for (let i = 0; i < nb; i++) { const p = LG[i]; g.fillStyle = 'rgba(255,253,240,.96)'; g.strokeStyle = 'rgba(160,115,45,.65)'; g.lineWidth = 1.2; g.beginPath(); g.arc(L[0] + p.u * L[2], L[1] + p.v * L[3], br * (0.7 + 0.4 * p.k), 0, TAU); g.fill(); g.stroke(); }
      g.restore(); text(g, '線＝グルテンの網目　○＝泡', L[0] + 6, L[1] + L[3] - 7, 10.5, '#7c2d12', 'left', 700);
      // 厚さのくらべ
      const items = C.MIXH.map(m => ({ n: m[0] + '回', h: m[1], ref: true })).concat([{ n: 'あなた ' + v + '回', h: C.H0 + (pot(v) - C.H0) * (v < C.MIXLOW ? C.LOWA + C.LOWB * v : 1), ref: false }]);
      const colw = R[2] / items.length, base = R[1] + R[3] - 22, pc = (R[3] - 50) / 2.7;
      g.strokeStyle = '#475569'; g.lineWidth = 1.2; g.beginPath(); g.moveTo(R[0], base); g.lineTo(R[0] + R[2], base); g.stroke();
      items.forEach((it, i) => { const cx = R[0] + colw * (i + 0.5), bw = colw * 0.72, bh = it.h * pc; g.fillStyle = it.ref ? '#f3d98f' : '#fbbf24'; rr(g, cx - bw / 2, base - bh, bw, bh, Math.min(10, bh * 0.4)); g.fill(); g.strokeStyle = it.ref ? 'rgba(120,80,30,.6)' : '#b45309'; g.lineWidth = it.ref ? 1.2 : 2.2; g.stroke();
        g.strokeStyle = bcol(1); g.lineWidth = 3; g.beginPath(); g.moveTo(cx - bw / 2 + 6, base - bh + 2); g.lineTo(cx + bw / 2 - 6, base - bh + 2); g.moveTo(cx - bw / 2 + 6, base - 2); g.lineTo(cx + bw / 2 - 6, base - 2); g.stroke();
        text(g, fm(it.h) + 'cm', cx, base - bh - 6, sm ? 11 : 12.5, '#78350f', 'center'); text(g, it.n, cx, base + 15, sm ? 9.5 : 11, it.ref ? '#475569' : '#b45309', 'center'); });
      text(g, '焼けた厚さ（30・60・90回は資料の例）', R[0] + 2, R[1] + 10, sm ? 10 : 11.5, '#334155', 'left', 700);
      note = v < C.MIXLOW ? 'まだまざりきっていません。粉のかたまりが多く、ふくらみにむらが出ます（設定）。' : v <= 40 ? 'グルテンの網目は少なめ。大きな泡がのこり、ふっくら焼けます。少しダマがのこるくらいが、ちょうどよいのです。' : v < 75 ? 'まぜるほど、グルテンの網目がふえて、泡は小さくなっていきます。ガスもぬけはじめます。' : 'グルテンの網目がびっしり。生地はねばって、泡がふくらみにくく、うすくてかたい焼き上がりになります。';
    } else {
      const sn = snaps(), S = sn[clamp(Math.round(v / 5), 0, sn.length - 1)], b = S.bub;
      const hh = Math.min(h - 8, (w - 60) / 7.2 * 2.9 + 110), y0 = 4 + (h - 8 - hh) / 2;
      drawSection(g, 4, y0, w - 8, hh, S, { heat: true, pan: C.TSTD, title: '色＝温度（青：冷たい → 赤：熱い）　' + mss(v), l1: '厚さ ' + fm(S.h) + 'cm ／ いちばん上 ' + Math.round(S.T[C.N - 1]) + '℃ ／ 下の表面 ' + Math.round(S.c[0].T) + '℃' });
      const s = b < 0.05 ? 'まだ泡は出ない' : b < C.SIG[0] ? '小さな泡が出はじめた' : b <= C.SIG[1] ? '✨ いまが合図！' : b < 1 ? '泡がふえてきた' : '泡が出すぎ';
      tag(g, s, w - 12, y0 + 66, sm ? 12 : 14, b >= C.SIG[0] && b <= C.SIG[1] ? '#65a30d' : b > C.SIG[1] ? '#b91c1c' : '#78350f', '#fff', 'right');
      note = 'フライパンにふれている下から、熱がじわじわ上がっていきます。あたたまったところで二酸化炭素の泡がふえ、上へのぼって、表面でプツプツはじけます。泡が出たら、中ほどまで熱がとどいた合図です（泡の出方は設定）。';
    }
    if ($('lNote').textContent !== note) $('lNote').textContent = note;
  }
  function o_crumb(T) { const k = clamp((T - 55) / 30, 0, 1); return 'rgb(' + Math.round(lerp(243, 252, k)) + ',' + Math.round(lerp(222, 238, k)) + ',' + Math.round(lerp(165, 188, k)) + ')'; }
  function labUI() { const t = LT[lab.tab], s = $('lV'); s.min = t.min; s.max = t.max; s.step = t.step; s.value = lab.v[lab.tab]; $('lVn').textContent = t.n; $('lVT').textContent = (t.u === '秒' ? mss(lab.v[lab.tab]) + '（' + lab.v[lab.tab] + '秒）' : lab.v[lab.tab] + t.u);
    [].forEach.call($('lTab').children, b => b.classList.toggle('on', +b.dataset.k === lab.tab)); $('lGo').textContent = lab.play ? '⏸ 止める' : '▶ 動かす'; labDraw(); }
  $('lTab').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; lab.tab = +b.dataset.k; lab.play = false; labUI(); });
  $('lV').addEventListener('input', e => { lab.v[lab.tab] = +e.target.value; lab.play = false; labUI(); });
  $('lGo').addEventListener('click', () => { lab.play = !lab.play; const t = LT[lab.tab]; if (lab.play && lab.v[lab.tab] >= t.max) lab.v[lab.tab] = t.min; lab.acc = 0; labUI(); });
  function labTick(dt) {
    const t = LT[lab.tab];
    if (lab.play) { lab.acc += dt * t.sp; const stp = RM ? (t.max - t.min) / 8 : t.step; if (lab.acc >= stp) { const n = Math.floor(lab.acc / stp); lab.acc -= n * stp; lab.v[lab.tab] = Math.min(t.max, Math.round((lab.v[lab.tab] + n * stp) / t.step) * t.step); if (lab.v[lab.tab] >= t.max) lab.play = false; labUI(); return; } }
    if (!RM && labVis) labDraw();
  }
  let labVis = true, mainVis = true;
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => { for (const e of es) { if (e.target.id === 'hcLab') labVis = e.isIntersecting; else mainVis = e.isIntersecting; } }); io.observe($('hcLab')); }

  // ---------- シェア ----------
  function shareText() { const r = st.res; if (r) return '🥞 ホットケーキを焼くゲームで ' + r.total + '点（' + r.rank + '）！ ' + r.temp + '℃・' + r.mix + '回まぜ・厚さ' + fm(r.h) + 'cm・' + r.name1 + '。泡がプツプツ出たら、ひっくり返す合図。'; return '🥞 まぜて、焼いて、ひっくり返す。焼き色・ふくらみ・中の火の通りで採点するホットケーキゲーム。ふくらむ理由も実験できる。'; }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }

  // ---------- はじめる ----------
  Object.assign(g, { C, st, stir, act, reset, ui, step, flip, finish, result, newSim, shareText });
  let lastT = 0;
  function loop(ts) { const dt = Math.min(0.05, lastT ? (ts - lastT) / 1000 : 0); lastT = ts; tick(dt); labTick(dt); requestAnimationFrame(loop); }
  ui(); labUI();
  window.addEventListener('resize', () => { labDraw(); });
  requestAnimationFrame(loop);
  const r2 = v => Math.round(v * 100) / 100;
  window.__t = {
    C,
    get s() { return st; },
    // その場で計算して返す（画面は変えない）。o: {temp, sec1, sec2, mix}
    bake(o) { const r = bakeCalc(o || {}); return { total: r.total, rank: r.rank, pen: r.pen, color: r2(r.color), rise: r2(r.rise), inside: r2(r.inside), h: r2(r.h), B1: r2(r.B1), B2: r2(r.B2), done: r2(r.done), tmin: r2(r.tmin), early: r.early, esc: r2(r.esc), name1: r.name1, name2: r.name2 }; },
    pot, stir, act, reset, demo, flip: doFlip, plate: doPlate,
    // 画面のゲームを、きまった秒数だけ進める（テスト用）
    run(sec) { const S = st.S; if (!S || st.an) { st.an = null; } if (!st.S) return null; for (let i = 0, n = Math.round(sec / C.DT); i < n; i++) step(st.S, st.temp); return { t1: st.S.t1, t2: st.S.t2, h: r2(st.S.h), bub: r2(st.S.bub) }; },
    lab(tab, v) { lab.tab = tab; if (v != null) lab.v[tab] = v; lab.play = false; labUI(); return $('lNote').textContent; },
    overflow() { return document.documentElement.scrollWidth - document.documentElement.clientWidth; },
  };
})();
