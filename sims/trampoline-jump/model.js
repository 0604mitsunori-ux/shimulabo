// 元のページのプログラム（計算・つまみ・グラフ）。scripts/renew_trampoline_jump.py が作る
export const g = {};
(() => {
  'use strict';
  const K = {"GM": 30, "GK": 5000, "H0": 0.6, "HMIN": 0.35, "ETA": 0.9, "FAILK": 0.5, "PUSH": [0.95, 0.55, 0.2], "CB": 0.06, "CMAX": 8, "W": [60, 130, 230], "TP": 0.09, "NJ": 20, "HP": 10, "TPTS": [20, 10, 3, 0, 0], "TD": [0.45, 0.6, 0.8], "TR": [30, 50, 80], "CUE": 0.7, "M0": 30, "MMIN": 15, "MMAX": 90, "K0": 5000, "KMIN": 2000, "KMAX": 9000, "KSTEP": 100, "X0": 0.5, "XMIN": 0.2, "XMAX": 0.9, "FF": 4, "CH": 1.3, "TREE": 5, "VT0": 5.5}, SRC = {"G_EARTH": 9.8, "G_MOON": 1.62, "G_MARS": 3.73, "G_MARS_EQ": 3.71, "BED_L": 428, "BED_W": 214, "BED_H": 115.5, "FRAME_L": 505, "FRAME_W": 291, "ZONE_L": 215, "ZONE_W": 108, "CROSS": 70, "FIG_HIGH": 10, "SKILLS": 10, "OLY": 2000, "NORMS_Y": 2026, "CAA_Y": 2022};
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t, sm = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const TAU = Math.PI * 2;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  const RM = !!(MQ && MQ.matches);
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  const f2 = n => n.toFixed(2);
  function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

  // ---------- 計算（絵とは切りはなしてある） ----------
  // しずみこみ x のばねのエネルギー k x^2/2 が、ぜんぶ位置エネルギー m g (h + x) になるとしたときの、ベッドからの高さ h
  const height = o => { const m = +o.m, k = +o.k, x = +o.x, g = +o.g; return k * x * x / (2 * m * g) - x; };
  const airTime = (h, g) => h > 0 ? 2 * Math.sqrt(2 * h / g) : 0;
  const speed = (h, g) => h > 0 ? Math.sqrt(2 * g * h) : 0;
  // 高さ h から落ちてきたとき、ベッドがいちばん深くしずむ深さ（height の逆の計算）
  const depth = o => { const w = o.m * o.g; return (w + Math.sqrt(w * w + 2 * o.k * w * Math.max(0, o.h))) / o.k; };
  const WORLDS = [{ id: 'earth', name: '地球', g: SRC.G_EARTH }, { id: 'mars', name: '火星', g: SRC.G_MARS }, { id: 'moon', name: '月', g: SRC.G_MOON }];
  const BEDH = SRC.BED_H / 100, BL = SRC.BED_L / 200, FL = SRC.FRAME_L / 200;
  const JN = ['ぴったり！', 'いいね！', 'おしい', '', 'しりもち…'], JC = ['#ffd43b', '#8ce99a', '#d0ebff', '#fff', '#ffa8a8'];
  const TN = ['かいきゃく', 'ひねり', 'ちゅうがえり'];

  let mode = 'game', running = true;
  const L = { m: K.M0, k: K.K0, x: K.X0, w: 0, ff: false };
  const S = { ph: 'air', t: 0, h: K.H0, hout: K.H0, m: K.GM, k: K.GK, g: SRC.G_EARTH, v0: 0, Ta: 0, apex: false, tap: null, lock: false, late: false, trick: null, fail: false, ci: null, co: null, tp: 0, o: null, sinceOff: 9, world: 0, lastQ: -1 };
  const G = { on: false, live: false, over: false, j: 0, score: 0, best: 0, combo: 0, maxCombo: 0, tricks: 0, cnt: [0, 0, 0, 0, 0], tc: [0, 0, 0], st: 0 };
  const pops = [], parts = [];
  let emax = 1, lastFrame = 0;

  function conParams(h) { const w = Math.sqrt(S.k / S.m), a = S.m * S.g / S.k, b = speed(h, S.g) / w, R = Math.hypot(a, b), phi = Math.atan2(b, a); return { w, a, R, phi, D: a + R, T: (Math.PI - phi) / w }; }
  function startAir(h) { S.ph = 'air'; S.t = 0; S.h = h; S.hout = h; S.v0 = speed(h, S.g); S.Ta = airTime(h, S.g); S.apex = false; S.tap = null; S.lock = false; S.late = false; S.trick = null; S.fail = false; S.sinceOff = 0; }
  function startCon() { S.ph = 'con'; S.t = 0; S.ci = conParams(S.h); S.co = null; S.tp = 0; }
  function bottom() { let hout = S.h; if (mode === 'game') hout = gameBottom(); S.hout = hout; S.co = conParams(hout); S.tp = Math.abs(S.co.D - S.ci.D) > 1e-4 ? K.TP : 0; }
  function fromBottom(h) { S.h = h; S.hout = h; S.ph = 'con'; S.ci = conParams(h); S.co = S.ci; S.tp = 0; S.t = S.ci.T; S.tap = null; S.lock = false; S.trick = null; S.fail = false; }
  function pos() {
    if (S.ph === 'air') return { y: S.v0 * S.t - 0.5 * S.g * S.t * S.t, v: S.v0 - S.g * S.t };
    if (S.ph === 'osc') { const o = S.o; return { y: -o.a - o.A * Math.cos(o.w * S.t), v: o.A * o.w * Math.sin(o.w * S.t) }; }
    const c = S.ci; if (!S.co || S.t < c.T) return { y: -c.a + c.R * Math.cos(c.w * S.t + c.phi), v: -c.R * c.w * Math.sin(c.w * S.t + c.phi) };
    const o = S.co; if (S.t < c.T + S.tp) return { y: -lerp(c.D, o.D, sm((S.t - c.T) / S.tp)), v: 0 };
    const s = S.t - c.T - S.tp; return { y: -o.a - o.R * Math.cos(o.w * s), v: o.R * o.w * Math.sin(o.w * s) };
  }
  function refDepth() { if (S.ph === 'osc') return S.o.D; if (S.ph === 'air') return depth({ m: S.m, k: S.k, g: S.g, h: S.h }); return Math.max(S.ci.D, S.co ? S.co.D : 0); }
  function energy() { const p = pos(), D = refDepth(), d = Math.max(0, -p.y); const ke = 0.5 * S.m * p.v * p.v, ee = 0.5 * S.k * d * d, pe = S.m * S.g * (p.y + D); return { ke, ee, pe, total: ke + ee + pe }; }
  function advance(dt) {
    let guard = 0;
    while (dt > 1e-9 && guard++ < 400) {
      if (S.ph === 'osc') { S.t += dt; dt = 0; }
      else if (S.ph === 'air') {
        const step = Math.min(dt, S.Ta - S.t); S.t += step; dt -= step; S.sinceOff += step;
        if (!S.apex && S.t >= S.Ta / 2) { S.apex = true; onApex(); }
        if (S.trick && S.t >= S.trick.t0 + S.trick.dur - 1e-9) onTrickDone();
        if (S.t >= S.Ta - 1e-9) { onTouch(); startCon(); }
      } else {
        const c = S.ci;
        if (!S.co) { const step = Math.min(dt, c.T - S.t); S.t += step; dt -= step; if (S.t >= c.T - 1e-9) bottom(); }
        else { const end = c.T + S.tp + S.co.T, step = Math.min(dt, end - S.t); S.t += step; dt -= step; if (S.t >= end - 1e-9) startAir(S.hout); }
      }
    }
  }

  // ---------- ゲーム ----------
  const judge = off => { const a = Math.abs(off); return a <= K.W[0] ? 0 : a <= K.W[1] ? 1 : a <= K.W[2] ? 2 : 3; };
  function pop(txt, col, y) { g.pop?.(txt, col); pops.push({ txt, col: col || '#fff', y: y === undefined ? Math.max(0.4, pos().y) + K.CH + 0.3 : y, t: 0 }); if (pops.length > 6) pops.shift(); }
  function burst(n, col) { const r = Math.random; for (let i = 0; i < n; i++) parts.push({ x: (r() - 0.5) * 1.2, y: BEDH + 0.1, vx: (r() - 0.5) * 5, vy: 2 + r() * 4.5, t: 0, life: 0.6 + r() * 0.5, col, star: col !== '#fff' }); if (parts.length > 160) parts.splice(0, parts.length - 160); }
  function resetGame() {
    S.m = K.GM; S.k = K.GK; S.g = SRC.G_EARTH; S.world = 0; S.lastQ = -1;
    Object.assign(G, { on: false, live: false, over: false, j: 0, score: 0, best: 0, combo: 0, maxCombo: 0, tricks: 0, cnt: [0, 0, 0, 0, 0], tc: [0, 0, 0], st: 0 });
    pops.length = 0; parts.length = 0; emax = 1; startAir(K.H0); view.top = K.VT0;
    $('tjPush').firstChild.nodeValue = '⬇ ふみこむ！'; msg('「ふみこむ！」をおすと、スタートします。'); ui(true);
  }
  function gameBottom() {
    const h = S.h;
    if (!G.on) return G.over ? Math.max(K.HMIN, K.ETA * h) : h;
    if (G.j >= K.NJ) { finish(); return Math.max(K.HMIN, K.ETA * h); }
    const q = S.fail ? 4 : (S.lock || S.tap === null) ? 3 : judge(S.tap);
    G.cnt[q]++; S.lastQ = q;
    if (q === 0) G.combo++; else if (q !== 1) G.combo = 0;
    G.maxCombo = Math.max(G.maxCombo, G.combo);
    let hout = q === 4 ? K.FAILK * h : K.ETA * h + (q < 3 ? K.PUSH[q] : 0) + (q < 2 ? Math.min(G.combo, K.CMAX) * K.CB : 0);
    hout = Math.max(K.HMIN, hout);
    G.score += K.TPTS[q]; G.live = true;
    if (q < 3) { pop(JN[q] + (q === 0 && G.combo > 1 ? ' ×' + G.combo : ''), JC[q], 0.5 + K.CH); burst(q === 0 ? 16 : q === 1 ? 8 : 3, q === 0 ? '#ffd43b' : q === 1 ? '#8ce99a' : '#fff'); }
    else if (q === 4) msg('技のとちゅうで着地して、しりもち。高さが半分になりました。技は、高くとんだときに出そう。');
    return hout;
  }
  function onApex() {
    if (mode !== 'game' || !G.live) return;
    G.j++; G.score += Math.round(S.h * K.HP); if (S.h > G.best) G.best = S.h;
    if (G.st < 1 && S.h + BEDH >= K.TREE) { G.st = 1; pop('木より高い！', '#fff3bf'); msg('木（' + K.TREE + ' m・設定）より高くとびました！'); }
    if (G.st < 2 && S.h >= SRC.FIG_HIGH) { G.st = 2; pop('ビルより高い！', '#fff3bf'); msg('3階だてのビル（' + SRC.FIG_HIGH + ' m）より高くとびました！'); }
    if (G.j === K.NJ) msg('さいごのジャンプです！');
  }
  function onTouch() {
    if (mode === 'game' && S.trick) { S.fail = true; S.trick = null; pop(JN[4], JC[4], 0.5 + K.CH); }
    burst(3, '#fff');
  }
  function onTrickDone() { const i = S.trick.i; S.trick = null; G.score += K.TR[i]; G.tricks++; G.tc[i]++; pop(TN[i] + ' +' + K.TR[i], '#ffec99'); }
  function doTrick(i) {
    if (mode !== 'game' || G.over) return false;
    if (!G.live) { msg('まず「ふみこむ！」でスタートして、高くとんでから、技を出そう。'); return false; }
    if (S.ph !== 'air' || S.trick || S.fail) return false;
    S.trick = { i, t0: S.t, dur: K.TD[i] }; return true;
  }
  function finish() {
    G.on = false; G.live = false; G.over = true; $('tjPush').firstChild.nodeValue = '↺ もういちど あそぶ';
    msg('おしまい！ さいこうの高さ ' + f2(G.best) + ' m、とくてん ' + G.score + '点（ぴったり ' + G.cnt[0] + '回・技 ' + G.tricks + '回）。「もういちど あそぶ」で、また ちょうせんできます。');
    ui(true);
  }
  function onPush() {
    if (mode !== 'game') return;
    if (!running) setRun(true);
    if (G.over) { resetGame(); return; }
    if (!G.on) { G.on = true; msg('スタート！ 足がベッドにつくしゅんかんに、もう一度「ふみこむ！」をおそう。'); }
    const extra = running && lastFrame ? clamp((performance.now() - lastFrame) / 1000, 0, 0.05) : 0;
    if (S.ph === 'air') {
      if (S.tap !== null || S.lock) return;
      const rem = (S.Ta - S.t - extra) * 1000;
      if (rem <= K.W[2]) S.tap = -rem;
      else if (S.t > S.Ta / 2 && G.live) { S.lock = true; pop('はやい！', '#ffa8a8'); }
    } else if (S.ph === 'con') {
      if (!S.co) { if (S.tap === null && !S.lock) S.tap = (S.t + extra) * 1000; }
      else if (!S.late && S.lastQ === 3) { S.late = true; pop('おそい！', '#ffa8a8', 0.5 + K.CH); }
    }
  }

  // ---------- 実験 ----------
  function labApply() {
    S.m = L.m; S.k = L.k; S.g = WORLDS[L.w].g; S.world = L.w;
    const h = height({ m: L.m, k: L.k, x: L.x, g: S.g });
    if (h > 1e-6) fromBottom(h);
    else { const a = S.m * S.g / S.k; S.ph = 'osc'; S.t = 0; S.h = 0; S.hout = 0; S.Ta = 0; S.o = { a, A: Math.max(0, L.x - a), w: Math.sqrt(S.k / S.m), D: Math.max(L.x, a) }; }
    emax = 1; pops.length = 0; parts.length = 0; ui(true);
  }
  function labResult() { const g = WORLDS[L.w].g, h = height({ m: L.m, k: L.k, x: L.x, g }); return { m: L.m, k: L.k, x: L.x, g, h, t: airTime(h, g), v: speed(h, g), e: 0.5 * L.k * L.x * L.x }; }

  // ---------- 絵 ----------
  const bc = $('tjBars'), bx = bc.getContext('2d');
  let BW = 300, BH = 130, tNow = 0;
  const view = { top: K.VT0 };
  function fit(c) { const r = c.getBoundingClientRect(), d = Math.min(2, window.devicePixelRatio || 1), w = Math.max(10, Math.round(r.width)), h = Math.max(10, Math.round(r.height)); if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); } c.getContext('2d').setTransform(d, 0, 0, d, 0, 0); return { w, h }; }
  function size() { const s = fit(bc); BW = s.w; BH = s.h; }
  function camTarget() { const peak = S.ph === 'osc' ? 0 : Math.max(S.h, S.hout || 0); return Math.max(K.VT0, BEDH + peak * 1.14 + K.CH + 1.2); }
  function draw() {}
  function drawBars() {
    const e = energy(); emax = Math.max(emax, e.total, 1);
    const c = bx; c.clearRect(0, 0, BW, BH);
    const items = [['運動', e.ke, '#f08c00'], ['ばね（弾性）', e.ee, '#2f9e44'], ['位置', e.pe, '#1c7ed6'], ['合計', e.total, '#868e96']];
    const pl = 12, pr = 12, pt = 24, pb = 34, gw = (BW - pl - pr) / items.length, bw = Math.min(64, gw * 0.56), h0 = BH - pb;
    c.strokeStyle = '#ced4da'; c.lineWidth = 1; c.beginPath(); c.moveTo(pl, h0 + 0.5); c.lineTo(BW - pr, h0 + 0.5); c.stroke();
    items.forEach((it, i) => { const cx = pl + gw * (i + 0.5), bh = clamp(it[1] / emax, 0, 1) * (h0 - pt); c.fillStyle = '#e9ecef'; c.fillRect(cx - bw / 2, pt, bw, h0 - pt); c.fillStyle = it[2]; c.fillRect(cx - bw / 2, h0 - bh, bw, bh);
      c.textAlign = 'center'; c.fillStyle = '#123a52'; c.font = '800 ' + (BW < 420 ? 11 : 12.5) + 'px ' + FONT; c.fillText(it[0], cx, h0 + 15); c.font = '700 ' + (BW < 420 ? 10.5 : 12) + 'px ' + FONT; c.fillStyle = '#495057'; c.fillText(Math.round(Math.max(0, it[1])) + ' J', cx, h0 + 29); });
    c.textAlign = 'left'; c.font = '700 11px ' + FONT; c.fillStyle = '#495057'; c.fillText('エネルギー（J＝ジュール）', pl, 14);
  }

  // ---------- 表示 ----------
  function msg(s) { $('tjMsg').textContent = s; }
  let uiT = 0;
  function ui(force) {
    const now = performance.now(); if (!force && now - uiT < 90) return; uiT = now;
    const p = pos();
    g.hud ||= {}; g.hud.h = f2(Math.max(0, p.y));
    document.querySelectorAll('[data-trick]').forEach(b => { b.disabled = !(mode === 'game' && G.live && S.ph === 'air' && !S.trick && !S.fail); });
    if (mode === 'game') {
      $('gBest').textContent = f2(G.best) + ' m'; $('gScore').textContent = G.score + '点';
      $('gCombo').textContent = G.combo + '回'; $('gComboS').textContent = 'さいこう ' + G.maxCombo + '回';
      $('gLeft').textContent = Math.max(0, K.NJ - G.j) + '回'; $('gLeftS').textContent = '技 ' + G.tricks + '回・ぴったり ' + G.cnt[0] + '回';
      $('gBestS').textContent = G.best >= SRC.FIG_HIGH ? '3階だてのビルより高い' : G.best + BEDH >= K.TREE ? '木（設定）より高い' : 'ベッドからの高さ';
    } else {
      g.hud.lh = S.ph === 'osc' ? '0.00' : f2(S.h); g.hud.lt = f2(airTime(S.h, S.g));
    }
  }
  function labUi() {
    const r = labResult(), ok = r.h > 1e-6;
    $('vM').textContent = L.m + ' kg'; $('vK').textContent = L.k + ' N/m'; $('vX').textContent = f2(L.x) + ' m（' + Math.round(L.x * 100) + ' cm）';
    $('lH').textContent = ok ? f2(r.h) + ' m' : 'とべません'; $('lT').textContent = ok ? f2(r.t) + ' 秒' : '—'; $('lV').textContent = ok ? f2(r.v) + ' m/秒' : '—'; $('lE').textContent = Math.round(r.e) + ' J';
    $('lF').innerHTML = ok
      ? '<b>' + WORLDS[L.w].name + '</b>での計算：高さ h ＝ k×x×x ÷（2×m×g）− x ＝ ' + L.k + '×' + f2(L.x) + '×' + f2(L.x) + ' ÷（2×' + L.m + '×' + f2(r.g) + '）− ' + f2(L.x) + ' ＝ <b>' + f2(r.h) + ' m</b>。空中にいる時間 t ＝ 2×√(2×h÷g) ＝ <b>' + f2(r.t) + ' 秒</b>。'
      : '<b>' + WORLDS[L.w].name + '</b>での計算：高さ h ＝ k×x×x ÷（2×m×g）− x が0より小さくなりました。ばねの力が足りなくて、ベッドからはなれられません（この体重だと、のっているだけで ' + f2(L.m * r.g / L.k) + ' m しずみます）。ばねを強くするか、しずみこみを深くするか、体重を軽くしてみましょう。';
    $('lTbl').innerHTML = WORLDS.map((w, i) => { const h = height({ m: L.m, k: L.k, x: L.x, g: w.g }); return '<tr' + (i === L.w ? ' class="on"' : '') + '><td>' + w.name + '（' + f2(w.g) + ' m/s²）</td><td class="n">' + (h > 1e-6 ? f2(h) + ' m' : 'とべません') + '</td><td class="n">' + (h > 1e-6 ? f2(airTime(h, w.g)) + ' 秒' : '—') + '</td></tr>'; }).join('');
    document.querySelectorAll('[data-world]').forEach(b => { const on = +b.dataset.world === L.w; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); });
    msg(ok ? WORLDS[L.w].name + 'では、高さ ' + f2(r.h) + ' m、空中にいる時間は ' + f2(r.t) + ' 秒です（空気のていこう・ベッドでのロスは0として計算）。' : 'ばねの力が足りなくて、とべません。');
  }
  function setMode(m) {
    mode = m === 'lab' ? 'lab' : 'game'; const gm = mode === 'game';
    $('mGame').classList.toggle('on', gm); $('mGame').setAttribute('aria-pressed', gm); $('mLab').classList.toggle('on', !gm); $('mLab').setAttribute('aria-pressed', !gm);
    $('tjGameBox').hidden = !gm; $('tjLabBox').hidden = gm; $('tjSumG').hidden = !gm; $('tjSumL').hidden = gm; $('tjLabOut').hidden = gm;
    $('tjH1').textContent = gm ? '① タイミングよく ふみこんで、高くとぼう' : '① 体重・ばね・重力を変えて、とばしてみよう';
    $('tjH2').textContent = gm ? '② けっか' : '② 計算のけっか';
    $('tjHint').innerHTML = gm ? '👆 キャラクターが落ちてくると、ベッドに<b>輪</b>が出ます。足がつくしゅんかんに「ふみこむ！」（絵をタップしてもOK）。空中では、技のボタンがおせます。技が終わる前に着地すると「しりもち」です。'
      : '🔬 スライダーを動かすと、すぐに計算しなおします。いちばん下までしずめた所から手をはなした、と考えた計算です。体重・ばねの強さ・しずみこみのはじめの値とはんいは、<b>設定（めやす）</b>です。';
    
    view.top = K.VT0;
    if (gm) resetGame(); else { labApply(); labUi(); }
    draw(); drawBars();
  }
  function setRun(v) { running = !!v; const b = $('tjPause'); b.textContent = running ? '⏸ とめる' : '▶ うごかす'; b.setAttribute('aria-pressed', !running); lastFrame = 0; }
  function tick(dt) {
    advance(dt); tNow += dt;
    for (let i = parts.length - 1; i >= 0; i--) { const q = parts[i]; q.t += dt; q.vy -= 9 * dt; q.x += q.vx * dt; q.y += q.vy * dt; if (q.t > q.life) parts.splice(i, 1); }
    for (let i = pops.length - 1; i >= 0; i--) { pops[i].t += dt; if (pops[i].t > 1.1) pops.splice(i, 1); }
    view.top += (camTarget() - view.top) * (1 - Math.exp(-dt * 3.2));
  }
  g.frame = dt => { if (!running) return; lastFrame = performance.now(); tick(dt * (mode === 'lab' && L.ff ? K.FF : 1)); drawBars(); ui(false); };

  // ---------- 入力 ----------
  const pb = $('tjPush');
  pb.addEventListener('pointerdown', e => { e.preventDefault(); onPush(); });
  pb.addEventListener('click', e => { if (e.detail === 0) onPush(); });
  document.querySelectorAll('[data-trick]').forEach(b => { b.addEventListener('pointerdown', e => { e.preventDefault(); doTrick(+b.dataset.trick); ui(true); }); b.addEventListener('click', e => { if (e.detail === 0) { doTrick(+b.dataset.trick); ui(true); } }); });
  document.addEventListener('keydown', e => {
    const t = e.target, tag = t && t.tagName; if (e.repeat || e.ctrlKey || e.metaKey || e.altKey || mode !== 'game') return;
    if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || tag === 'A' || tag === 'SUMMARY') return;
    if (e.code === 'Space' || (e.key === 'Enter' && tag !== 'BUTTON')) { if (tag === 'BUTTON' && t !== pb) return; e.preventDefault(); onPush(); }
    else if (e.key === '1' || e.key === '2' || e.key === '3') { doTrick(+e.key - 1); ui(true); }
  });
  $('mGame').addEventListener('click', () => setMode('game'));
  $('mLab').addEventListener('click', () => setMode('lab'));
  $('tjPause').addEventListener('click', () => setRun(!running));
  const sM = $('sM'), sK = $('sK'), sX = $('sX');
  sM.min = K.MMIN; sM.max = K.MMAX; sK.min = K.KMIN; sK.max = K.KMAX; sK.step = K.KSTEP; sX.min = K.XMIN; sX.max = K.XMAX;
  function slSync() { sM.value = L.m; sK.value = L.k; sX.value = L.x; }
  function onSl() { L.m = +sM.value; L.k = +sK.value; L.x = +sX.value; labApply(); labUi(); if (!running) { draw(); drawBars(); } }
  [sM, sK, sX].forEach(s => s.addEventListener('input', onSl));
  document.querySelectorAll('[data-world]').forEach(b => b.addEventListener('click', () => { L.w = +b.dataset.world; labApply(); labUi(); if (!running) { draw(); drawBars(); } }));
  $('tjFF').addEventListener('click', () => { L.ff = !L.ff; const b = $('tjFF'); b.classList.toggle('on', L.ff); b.setAttribute('aria-pressed', L.ff); b.textContent = L.ff ? '⏩ 早送り中（' + K.FF + '倍）' : '⏩ 早送り'; });
  $('tjLabReset').addEventListener('click', () => { L.m = K.M0; L.k = K.K0; L.x = K.X0; L.w = 0; slSync(); labApply(); labUi(); if (!running) { draw(); drawBars(); } });

  // ---------- シェア ----------
  const shareText = () => {
    if (mode === 'lab') { const r = labResult(); return r.h > 1e-6 ? WORLDS[L.w].name + 'でトランポリン：体重' + L.m + 'kg・ばね' + L.k + 'N/m・しずみこみ' + f2(L.x) + 'mで、高さ' + f2(r.h) + 'm・空中' + f2(r.t) + '秒（計算）｜トランポリン シミュレーター' : 'ばねの力が足りなくて、とべませんでした｜トランポリン シミュレーター'; }
    return 'トランポリンで さいこう ' + f2(G.best) + 'm、' + G.score + '点（ぴったり' + G.cnt[0] + '回・技' + G.tricks + '回）｜トランポリン シミュレーター';
  };

  let rz = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { size(); draw(); drawBars(); }, 120); });
  size(); slSync(); resetGame(); draw(); drawBars();
  if (RM) { setRun(false); msg('動きをへらす設定になっているので、とめた状態ではじめています。「▶ うごかす」か「ふみこむ！」で動きます。'); }

  Object.assign(g, { S, G, K, SRC, L, view, parts, pos, refDepth, energy, startAir, doTrick, onPush, resetGame, setMode, setRun, shareText, mode: () => mode, lab(o) { if (mode !== 'lab') setMode('lab'); L.m = o.m; L.k = o.k; L.x = o.x; L.w = o.w; slSync(); labApply(); labUi(); } });
  // ---------- テスト用 ----------
  window.__t = {
    K, SRC, height, airTime, speed, depth,
    energy() { const e = energy(); return { ke: +e.ke.toFixed(3), ee: +e.ee.toFixed(3), pe: +e.pe.toFixed(3), total: +e.total.toFixed(3) }; },
    mode(m) { if (m) setMode(m); return mode; },
    lab(o) { o = o || {}; if (mode !== 'lab') setMode('lab'); if (o.m !== undefined) L.m = clamp(+o.m, K.MMIN, K.MMAX); if (o.k !== undefined) L.k = clamp(+o.k, K.KMIN, K.KMAX); if (o.x !== undefined) L.x = clamp(+o.x, K.XMIN, K.XMAX); if (o.w !== undefined) L.w = clamp(+o.w | 0, 0, 2); slSync(); labApply(); labUi(); draw(); drawBars(); const r = labResult(); return { h: +r.h.toFixed(4), t: +r.t.toFixed(4), v: +r.v.toFixed(4), e: +r.e.toFixed(2) }; },
    run(sec, step) { step = step || 1 / 240; let mn = Infinity, mx = -Infinity; for (let t = 0; t < sec; t += step) { tick(step); const e = energy().total; mn = Math.min(mn, e); mx = Math.max(mx, e); } draw(); drawBars(); ui(true); return { eMin: +mn.toFixed(3), eMax: +mx.toFixed(3), y: +pos().y.toFixed(4) }; },
    push() { onPush(); return this.s; }, trick(i) { return doTrick(i); }, pause(v) { setRun(!v); return running; },
    // n 回ぶん、着地とのずれ off（ミリ秒）でおしたことにして、ゲームを進める（trick を入れると、毎回いちばん上でその技を出す）
    auto(n, off, trick) { if (mode !== 'game') setMode('game'); resetGame(); G.on = true; const step = 1 / 2000; let guard = 0; n = Math.min(n || K.NJ, K.NJ);
      while (!G.over && guard++ < 4e6) { if (S.ph === 'air') { if (off !== null && off !== undefined && S.tap === null && S.Ta - S.t <= step * 1.5 && G.j < n) S.tap = off; if (trick !== undefined && !S.trick && !S.did && G.live && S.Ta > K.TD[trick] + 0.05) { doTrick(trick); S.did = true; } } else S.did = false; tick(step); if (G.j >= n && S.ph === 'air' && S.apex && n < K.NJ) break; }
      draw(); drawBars(); ui(true); return this.s; },
    get s() { const p = pos(); return { mode, running, ph: S.ph, y: +p.y.toFixed(4), h: +S.h.toFixed(4), Ta: +(S.Ta || 0).toFixed(4), rem: S.ph === 'air' ? +(S.Ta - S.t).toFixed(4) : null, g: S.g, m: S.m, k: S.k, world: WORLDS[S.world].id, on: G.on, live: G.live, over: G.over, j: G.j, score: G.score, best: +G.best.toFixed(4), combo: G.combo, maxCombo: G.maxCombo, tricks: G.tricks, cnt: G.cnt.slice(), viewTop: +view.top.toFixed(2), reducedMotion: RM, msg: $('tjMsg').textContent, share: shareText() }; },
  };
})();
