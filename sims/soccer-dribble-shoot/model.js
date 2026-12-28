// 元のページのプログラム（計算・つまみ・グラフ）。scripts/renew_soccer_dribble_shoot.py が作る
export const g = {};
const GM = g;   // 3Dの画面（view3d.js）とのつなぎ
(() => {
  'use strict';
  const K = {"GW": 7.32, "GH": 2.44, "POST": 0.12, "PAD": 16.5, "GAD": 5.5, "PM": 11.0, "CR": 9.15, "M": 0.424, "DIA": 0.218, "RHO": 1.2, "G": 9.80665, "CD0": 0.17, "CDS": 0.11, "CLMAX": 0.35, "SP0": 0.15, "VDASH": 5.263, "RTH": 0.231, "VMAX": 30.0, "SPINMAX": 10.0, "FW": 32.0, "L": 34.0, "START": 4.0, "PMIN": 0.4, "EMAX": 40.0, "ITER": 6, "PACC": 11.0, "BOFF": 0.55, "BFOL": 14.0, "STEAL": 0.7, "DA": 6.0, "AWARE": 13.0, "LUNGE": 3.0, "KEEP": 1.5, "CHASE": 0.85, "GIVEUP": 2.5, "PASSY": 1.2, "KOFF": 0.9, "KR": 0.4, "KA": 20.0, "KV": 3.6, "KH0": 1.3, "KB0": 0.5, "KLEN": 1.0, "KOUT": 4.0, "ERR0": 1.0, "ERR1": 2.5, "NOSPIN": 1.0, "WOB": 0.06, "WOBF": 1.6, "BNC": 0.6, "BFR": 0.8, "ROLL": 2.5, "BLOCKR": 0.45, "BLOCKH": 1.8, "NETD": 2.0, "NETT": 0.9, "SC_GOAL": 500, "SC_BEAT": 150, "B_TOP": 300, "B_SIDE": 150, "B_CURVE": 200, "B_NOSPIN": 200, "B_LONG": 200, "B_FAST": 100, "GOD": 400, "TOPX": 1.0, "TOPZ": 0.9, "SIDEX": 0.8, "CURVE_M": 0.5, "NOSPIN_V": 22.0, "LONG_M": 20.0, "FAST_V": 27.0, "NX": 30, "NZ": 10}, ST = [{"n": "キーパーと1対1", "krt": 0.35, "defs": []}, {"n": "1人かわしてシュート", "krt": 0.3, "defs": [{"x": 0.5, "y": 17.0, "v": 4.4, "re": 0.4}]}, {"n": "2人かわして神シュート", "krt": 0.25, "defs": [{"x": -3.0, "y": 14.0, "v": 4.6, "re": 0.36}, {"x": 3.5, "y": 21.5, "v": 4.8, "re": 0.32}]}], EX0 = {"dist": 16.5, "speed": 25.0, "react": 0.3, "spin": 0.0, "ax": 2.9, "az": 1.9};
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const rad = d => d * Math.PI / 180;
  const r3 = v => v == null ? null : Math.round(v * 1000) / 1000;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  const calm = () => !!(MQ && MQ.matches);
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  const HZ = 120, DT = 1 / HZ, HW = K.FW / 2, TAU = 2 * Math.PI;
  const BR = K.DIA / 2, KF = .5 * K.RHO * Math.PI * BR * BR / K.M, EMAX = rad(K.EMAX);
  const kmh = v => (v * 3.6).toFixed(0);

  // ---------- ボールの飛び方（重力・空気の抵抗・回転で曲がる力） ----------
  const coef = sp => { const f = 1 - Math.exp(-sp / K.SP0); return [K.CD0 + K.CDS * f, K.CLMAX * f]; };
  function acc(vx, vy, vz, w) {
    const sp = Math.sqrt(vx * vx + vy * vy + vz * vz) || 1e-9, c = coef(BR * Math.abs(w) / sp), kd = KF * c[0] * sp;
    let ax = -kd * vx, ay = -kd * vy, az = -kd * vz - K.G;
    if (w) { const vh = Math.hypot(vx, vy) || 1e-9, m = KF * c[1] * sp * sp * (w > 0 ? 1 : -1) / vh; ax += -m * vy; ay += m * vx; }
    return [ax, ay, az];
  }
  function flyTo(x0, y0, a, e, v, spin, yEnd, dt, path) {
    let x = x0, y = y0, z = BR, t = 0, vx = v * Math.cos(e) * Math.sin(a), vy = v * Math.cos(e) * Math.cos(a), vz = v * Math.sin(e);
    const w = -TAU * spin;
    while (t < 4) {
      const px = x, py = y, pz = z, A = acc(vx, vy, vz, w);
      vx += A[0] * dt; vy += A[1] * dt; vz += A[2] * dt; x += vx * dt; y += vy * dt; z += vz * dt; t += dt;
      if (path) path.push(x, y);
      if (y >= yEnd) { const f = (yEnd - py) / (y - py); return [px + (x - px) * f, pz + (z - pz) * f, t - dt + f * dt, true]; }
      if (vy < .2) break;
    }
    return [x, z, t, false];
  }
  function solve(x0, y0, v, spin, ax, az, dt) {
    const D = Math.hypot(ax - x0, K.L - y0); let a = Math.atan2(ax - x0, K.L - y0), e = clamp(Math.atan2(az - BR, D) + K.G * D / (2 * v * v), 0, EMAX);
    for (let i = 0; i < K.ITER; i++) {
      const r = flyTo(x0, y0, a, e, v, spin, K.L, dt);
      if (!r[3]) { e = Math.min(e + .06, EMAX); continue; }
      a -= (r[0] - ax) / D; e = clamp(e - (r[1] - az) / D, 0, EMAX);
    }
    return [a, e];
  }
  function predict(sx, sz, svx, svz, rem) {
    let x = sx, z = sz, vz = svz, sc = 1;
    for (let i = 0; i < 4; i++) {
      const up = Math.sqrt(Math.max(0, vz * vz + 2 * K.G * (z - BR))), tg = (vz + up) / K.G;
      if (rem <= tg) return [x + svx * sc * rem, z + vz * rem - .5 * K.G * rem * rem];
      x += svx * sc * tg; vz = up * K.BNC; z = BR; rem = (rem - tg) / K.BFR; sc *= K.BFR;
      if (vz < .6) break;
    }
    return [x + svx * sc * rem, BR];
  }
  function segDist(px, pz, ax, az, bx, bz) { const dx = bx - ax, dz = bz - az, l2 = dx * dx + dz * dz, f = l2 > 1e-12 ? clamp(((px - ax) * dx + (pz - az) * dz) / l2, 0, 1) : 0; return Math.hypot(px - ax - dx * f, pz - az - dz * f); }
  function rng(seed) { let s = (seed >>> 0) || 1; return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const gauss = r => Math.sqrt(-2 * Math.log(1 - r() * .999999)) * Math.cos(TAU * r());

  // シュート1本ぶんの計算。o: {bx, by, power|speed, curve|spin, aimX, aimY, react, kx, defs, noise, seed, dt, lite}
  function shot(o) {
    const dt = o.dt || 1 / 240, L = K.L, bx = +o.bx || 0, by = o.by == null ? L - K.PAD : +o.by;
    const v = o.speed != null ? +o.speed : K.VMAX * clamp(o.power == null ? .8 : +o.power, K.PMIN, 1);
    const spin = o.spin != null ? +o.spin : K.SPINMAX * clamp(+o.curve || 0, -1, 1);
    const aimX = +o.aimX || 0, aimY = o.aimY == null ? 1 : +o.aimY, krt = o.react == null ? .3 : +o.react, lite = !!o.lite;
    const dist = Math.hypot(bx, L - by);
    let ae = solve(bx, by, v, spin, aimX, aimY, dt), a = ae[0], e = ae[1], wob = null;
    if (o.noise) {
      const r = rng(o.seed == null ? (Math.random() * 1e9) | 0 : o.seed), sg = rad(K.ERR0 + K.ERR1 * (v / K.VMAX) * (v / K.VMAX));
      a += gauss(r) * sg; e = clamp(e + gauss(r) * sg * .6, 0, EMAX);
      if (Math.abs(spin) < K.NOSPIN) wob = [r() * TAU, r() * TAU];
    }
    const kp = L - K.KOFF, kx = o.kx != null ? +o.kx : clamp(bx * K.KOFF / Math.max(1, L - by), -1.2, 1.2);
    const w = -TAU * spin, lag = Math.round(krt / dt), defs = o.defs || [];
    let x = bx, y = by, z = BR, t = 0, vx = v * Math.cos(e) * Math.sin(a), vy = v * Math.cos(e) * Math.cos(a), vz = v * Math.sin(e);
    let hx = kx, hz = K.KH0, hvx = 0, hvz = 0;
    const hist = [], T = [];
    let res = null, tK = null, gap = null, tG = null, gx = null, gz = null, vG = null, tEv = 0, iEv = 0, netHit = null, kHit = null, ex = bx, ey = by;
    const n = Math.round(4.5 / dt);
    for (let i = 0; i < n; i++) {
      hist.push(x, y, z, vx, vy, vz);
      const j = i - lag;
      if (tK === null && j >= 0) {
        const q = j * 6, svy = hist[q + 4];
        if (svy > .5) {
          const pr = predict(hist[q], hist[q + 2], hist[q + 3], hist[q + 5], Math.max(0, (kp - hist[q + 1]) / svy));
          const px = clamp(pr[0], -K.GW / 2 - .6, K.GW / 2 + .6), pz = clamp(pr[1], .2, K.GH + .2);
          const dx = px - hx, dz = pz - hz, d = Math.hypot(dx, dz);
          if (d > 1e-6) {
            let ux = dx / d * K.KV - hvx, uz = dz / d * K.KV - hvz; const ul = Math.hypot(ux, uz), um = K.KA * dt;
            if (ul > um) { ux *= um / ul; uz *= um / ul; }
            hvx += ux; hvz += uz;
            if (Math.hypot(hvx, hvz) * dt >= d) { hx = px; hz = pz; } else { hx += hvx * dt; hz += hvz * dt; }
          }
        }
      } else if (tK !== null) { hvx *= .985; hvz -= 5 * dt; hx += hvx * dt; hz = Math.max(.3, hz + hvz * dt); }
      const px0 = x, py0 = y, pz0 = z, A = acc(vx, vy, vz, w);
      if (wob && !res) { const k = KF * K.WOB * (vx * vx + vy * vy + vz * vz); A[0] += k * Math.sin(TAU * K.WOBF * t + wob[0]); A[2] += .5 * k * Math.sin(TAU * K.WOBF * 1.3 * t + wob[1]); }
      vx += A[0] * dt; vy += A[1] * dt; vz += A[2] * dt; x += vx * dt; y += vy * dt; z += vz * dt; t += dt;
      if (z < BR) { z = BR; if (vz < 0) { vz = -vz * K.BNC; if (vz < .6) vz = 0; vx *= K.BFR; vy *= K.BFR; } }
      if (z <= BR + 1e-9 && vz === 0) { const sh = Math.hypot(vx, vy); if (sh > 0) { const ns = Math.max(0, sh - K.ROLL * dt); vx *= ns / sh; vy *= ns / sh; } }
      if (!res) {
        for (const d of defs) if (z < K.BLOCKH && Math.hypot(x - d.x, y - d.y) < K.BLOCKR + BR) { res = 'block'; vy = -vy * .3; vx = vx * .5 + (x > d.x ? 2 : -2); vz = Math.abs(vz) * .4 + 2; break; }
        if (!res && tK === null && py0 < kp && y >= kp) {
          const f = (kp - py0) / (y - py0), cx = px0 + (x - px0) * f, cz = pz0 + (z - pz0) * f; tK = t - dt + f * dt;
          const c0 = hx - clamp(hx - kx, -K.KLEN, K.KLEN); gap = segDist(cx, cz, c0, K.KB0, hx, hz) - K.KR; kHit = [cx, cz];
          if (gap < 0) { res = 'save'; vy = -Math.abs(vy) * .25; vx = vx * .4 + (cx > hx ? 2 : -2); vz = Math.abs(vz) * .4 + 1.5; }
        }
        if (!res && py0 < L && y >= L) {
          const f = (L - py0) / (y - py0); gx = px0 + (x - px0) * f; gz = pz0 + (z - pz0) * f; tG = t - dt + f * dt; vG = Math.sqrt(vx * vx + vy * vy + vz * vz);
          if (Math.abs(gx) <= K.GW / 2 - BR && gz <= K.GH - BR) res = 'goal';
          else if (Math.abs(gx) <= K.GW / 2 + K.POST + BR && gz <= K.GH + K.POST + BR) { res = 'post'; vy = -Math.abs(vy) * .45; vx *= .6; vz *= .5; }
          else res = 'miss';
        }
        if (!res && (t > 4 || (Math.hypot(vx, vy) < .4 && z <= BR + .01))) res = 'short';
        if (res) { tEv = t; iEv = i; ex = x; ey = y; if (lite) break; }
      } else if (res === 'goal') {
        const dep = lerp(K.NETD, K.NETT, clamp(z / K.GH, 0, 1));
        if (y > L + dep - BR) { y = L + dep - BR; if (!netHit) netHit = [x, z, t, Math.hypot(vx, vy, vz)]; vx *= .2; vy = 0; vz *= .3; }
        if (Math.abs(x) > K.GW / 2 - BR) { x = (x > 0 ? 1 : -1) * (K.GW / 2 - BR); vx = 0; }
        if (z > K.GH - BR) { z = K.GH - BR; if (vz > 0) vz = 0; }
      }
      if (!lite) T.push(x, y, z, hx, hz);
      if (res && t - tEv > 1.2) break;
    }
    if (!res) { res = 'short'; tEv = t; iEv = n - 1; ex = x; ey = y; }
    let bend = 0;
    if (!lite) { const cx = ex - bx, cy = ey - by, cl = Math.hypot(cx, cy) || 1; for (let i = 0; i <= iEv && i * 5 < T.length; i += 2) { const d = ((T[i * 5] - bx) * cy - (T[i * 5 + 1] - by) * cx) / cl; if (Math.abs(d) > Math.abs(bend)) bend = d; } }
    return { result: res, v0: v, spin, dist, a, e, aimX, aimY, react: krt, kx, tGoal: tG, tKeeper: tK, gap, x: gx, z: gz, vGoal: vG, bend, kHit, netHit, T, dt, iEv, tEv, bx, by, wobble: !!wob };
  }
  function bendAt(dist, speed, spin) { return flyTo(0, 0, 0, rad(10), speed, spin, dist, 1 / 240)[0]; }
  function score(r, beat) {
    const bonus = [];
    if (r.result !== 'goal') return { score: 0, bonus, god: false, sum: 0 };
    const ax = Math.abs(r.x), top = ax > K.GW / 2 - K.TOPX && r.z > K.GH - K.TOPZ;
    if (top) bonus.push(['🎯 上のすみ', K.B_TOP]); else if (ax > K.GW / 2 - K.SIDEX) bonus.push(['🥅 サイドネット', K.B_SIDE]);
    if (Math.abs(r.bend) >= K.CURVE_M) bonus.push(['🌀 カーブ', K.B_CURVE]);
    if (Math.abs(r.spin) < K.NOSPIN && r.v0 >= K.NOSPIN_V) bonus.push(['〰 無回転', K.B_NOSPIN]);
    if (r.dist >= K.LONG_M) bonus.push(['🚀 ロング', K.B_LONG]);
    if (r.v0 >= K.FAST_V) bonus.push(['💥 弾丸', K.B_FAST]);
    const sum = bonus.reduce((a, b) => a + b[1], 0);
    return { score: K.SC_GOAL + beat * K.SC_BEAT + sum, bonus, god: sum >= K.GOD, sum };
  }
  const summary = r => ({ result: r.result, v0: r3(r.v0), spin: r3(r.spin), dist: r3(r.dist), tGoal: r3(r.tGoal), tKeeper: r3(r.tKeeper), gap: r3(r.gap), x: r3(r.x), z: r3(r.z), vGoal: r3(r.vGoal), bend: r3(r.bend), elev: r3(r.e * 180 / Math.PI), react: r.react, kx: r3(r.kx) });

  // ---------- ゲームの状態 ----------
  const g = { mode: 'ready', stage: 0, t: 0, time: 0, p: null, b: null, defs: [], beat: 0, lost: 0, hist: [], kx: 0, banner: null, shake: 0,
    auto: false, aTry: 0, sound: false, sc: [null, null, null], best: { score: 0, st: [0, 0, 0] }, last: null, why: '', runPh: 0,
    fl: null, net: null, pt: 0, swipe: null, aimT: 0, crowd: 0 };
  const PT = [], CF = [];
  const inp = { id: null, x: 0, y: 0, down: false, syn: null };
  const LSK = 'shimulabo_soccer_dribble_shoot_v1';
  try { const b = JSON.parse(localStorage.getItem(LSK) || 'null'); if (b && typeof b === 'object') { g.best.score = +b.score || 0; if (Array.isArray(b.st)) g.best.st = [0, 1, 2].map(i => +b.st[i] || 0); } } catch (_) {}
  const saveBest = () => { if (GM.demo) return; try { localStorage.setItem(LSK, JSON.stringify(g.best)); } catch (_) {} };

  // ---------- 音（はじめはオフ） ----------
  function beep(f, d, type, vol) { GM.sfx?.(f, d, type, vol); }

  function reset(n, keepAuto) {
    const s = ST[n]; g.stage = n; g.mode = 'ready'; g.t = 0; g.time = 0; g.beat = 0;
    g.p = { x: 0, y: K.START, vx: 0, vy: 0, face: 0 }; g.b = { x: 0, y: K.START + K.BOFF, vx: 0, vy: 0, roll: 0 };
    g.defs = s.defs.map(d => ({ x: d.x, y: d.y, vx: 0, vy: 0, v: d.v, re: d.re, st: 'wait', bt: 0, face: Math.PI, alert: 0, ph: Math.random() * 6, side: 0 }));
    g.hist.length = 0; g.banner = null; g.shake = 0; g.fl = null; g.net = null; g.swipe = null; g.kx = 0; g.why = ''; g.crowd = 0;
    if (!keepAuto) { g.auto = false; g.aTry = 0; g.lost = 0; }
    PT.length = 0; CF.length = 0; inp.syn = null;
    ui();
  }
  const total = () => g.sc.reduce((a, v) => a + (v || 0), 0);
  const goalDist = () => Math.hypot(g.b.x, K.L - g.b.y);

  // ---------- ドリブル ----------
  function getTarget() {
    if (g.auto) return autoTarget();
    if (inp.syn) return inp.syn;
    const kt = GM.keyT?.(); if (kt) return kt;
    if (inp.down && viewTop()) return GM.pick(inp.x, inp.y);
    return null;
  }
  function autoTarget() {
    const b = g.b, p = g.p; let tx = b.x * .4, ty = p.y + 7, near = 1e9, press = null;
    for (const d of g.defs) {
      if (d.st === 'out' || d.st === 'beaten') continue;
      const dd = Math.hypot(d.x - b.x, d.y - b.y); if (d.y > b.y - 1 && dd < near) { near = dd; press = d; }
    }
    if (press && near < 10) {
      const d = press;
      if (!d.side) { d.side = d.x >= b.x ? -1 : 1; if (g.aTry % 2) d.side = -d.side; if (b.x * d.side > HW - 8) d.side = -d.side; }
      tx = b.x + d.side * 7; ty = p.y + (near < 5 ? 5.5 : 3);
    }
    const gd = goalDist();
    if (g.mode === 'play' && ((gd < 17 && near > 3.2) || (near < 2.6 && gd < 27) || gd < 9)) {
      const side0 = Math.abs(b.x) < .5 ? (g.aTry % 2 ? -1 : 1) : (b.x > 0 ? -1 : 1);
      for (const side of [side0, -side0]) {
        const ax = side * (K.GW / 2 - .75), lx = ax - b.x, ly = K.L - b.y, ll = Math.hypot(lx, ly); let clear = true;
        for (const d of g.defs) { const u = ((d.x - b.x) * lx + (d.y - b.y) * ly) / ll, off = Math.abs((d.x - b.x) * ly - (d.y - b.y) * lx) / ll; if (u > 0 && u < ll && off < 1.6) clear = false; }
        if (clear || gd < 9) { enterAim(); fire({ power: .86, aimX: ax, aimY: K.GH - .6, curve: -side * .85 }, false); return null; }
      }
    }
    return { x: clamp(tx, -HW + 1.5, HW - 1.5), y: Math.min(ty, K.L - 6) };
  }
  function tick(dt) {
    g.t += dt; fxStep(dt);
    if (g.banner) g.banner.t += dt;
    if (g.mode === 'lost') { g.wait -= dt; if (g.wait <= 0) { if (g.auto) g.aTry++; reset(g.stage, true); } return; }
    if (g.mode !== 'play' && g.mode !== 'ready') return;
    const I = getTarget();
    if (g.mode === 'ready') { if (I) { g.mode = 'play'; g.banner = null; beep(660, .08); ui(); } else return; }
    if (g.mode !== 'play') return;
    g.time += dt;
    const p = g.p, b = g.b; let wx = 0, wy = 0;
    if (I) { const dx = I.x - p.x, dy = I.y - p.y, d = Math.hypot(dx, dy); if (d > .25) { const sp = Math.min(K.VDASH, d * 2.6); wx = dx / d * sp; wy = dy / d * sp; } }
    let ax = wx - p.vx, ay = wy - p.vy; const al = Math.hypot(ax, ay), amax = K.PACC * dt;
    if (al > amax) { ax *= amax / al; ay *= amax / al; }
    p.vx += ax; p.vy += ay; p.x += p.vx * dt; p.y += p.vy * dt;
    p.x = clamp(p.x, -HW - .5, HW + .5); p.y = Math.max(.5, p.y);
    const ps = Math.hypot(p.vx, p.vy);
    if (ps > .4) { let da = Math.atan2(p.vx, p.vy) - p.face; while (da > Math.PI) da -= TAU; while (da < -Math.PI) da += TAU; p.face += da * (1 - Math.exp(-12 * dt)); }
    g.runPh += ps * dt * 2.6;
    const tx = p.x + Math.sin(p.face) * K.BOFF, ty = p.y + Math.cos(p.face) * K.BOFF, kq = 1 - Math.exp(-K.BFOL * dt), ox = b.x, oy = b.y;
    b.x += (tx - b.x) * kq; b.y += (ty - b.y) * kq; b.vx = (b.x - ox) / dt; b.vy = (b.y - oy) / dt; b.roll += Math.hypot(b.x - ox, b.y - oy);
    g.hist.push([b.x, b.y, b.vx, b.vy]); if (g.hist.length > HZ * 1.5) g.hist.shift();
    g.kx = lerp(g.kx, clamp(b.x * K.KOFF / Math.max(1, K.L - b.y), -1.2, 1.2), 1 - Math.exp(-5 * dt));
    for (const d of g.defs) defStep(d, dt);
    if (g.mode !== 'play') return;
    if (Math.abs(b.x) > HW) { lose('ボールが横の線から出た'); return; }
    if (b.y > K.L - .3) { lose('ボールがゴールラインをこえた'); return; }
    if (Math.hypot(b.x - g.kx, b.y - (K.L - K.KOFF)) < K.KOUT) lose('近づきすぎて、キーパーにボールを取られた');
  }
  function defStep(d, dt) {
    const b = g.b, p = g.p; d.alert = Math.max(0, d.alert - dt);
    d.ph += Math.hypot(d.vx, d.vy) * dt * 2.6;
    if (d.st === 'out') { const k = Math.exp(-4 * dt); d.vx *= k; d.vy *= k; d.x += d.vx * dt; d.y += d.vy * dt; return; }
    const sv = g.hist[Math.max(0, g.hist.length - 1 - Math.round(d.re * HZ))]; if (!sv) return;
    const d0 = Math.hypot(sv[0] - d.x, sv[1] - d.y);
    if (d.st === 'wait') { if (d0 < K.AWARE) { d.st = 'press'; d.alert = .7; } else return; }
    const lead = Math.min(.5, .4 * d0 / d.v); let tx = clamp(sv[0] + sv[2] * lead, -HW, HW), ty = sv[1] + sv[3] * lead, sp = d.v;
    if (d.st === 'beaten') { sp = d.v * K.CHASE; d.bt += dt; if (d.bt > K.GIVEUP) d.st = 'out'; }
    else if (d0 > K.LUNGE) ty += K.KEEP;
    const dx = tx - d.x, dy = ty - d.y, L = Math.hypot(dx, dy) || 1, f = Math.min(1, L / .4);
    let ax = dx / L * sp * f - d.vx, ay = dy / L * sp * f - d.vy; const al = Math.hypot(ax, ay), amax = K.DA * dt;
    if (al > amax) { ax *= amax / al; ay *= amax / al; }
    d.vx += ax; d.vy += ay; d.x += d.vx * dt; d.y += d.vy * dt; d.face = Math.atan2(b.x - d.x, b.y - d.y);
    const pd = Math.hypot(p.x - d.x, p.y - d.y); if (pd < .75 && pd > 1e-6) { const k = (.75 - pd) / pd; p.x += (p.x - d.x) * k * .5; p.y += (p.y - d.y) * k * .5; p.vx *= .9; p.vy *= .9; }
    if (g.mode !== 'play') return;
    if (Math.hypot(b.x - d.x, b.y - d.y) < K.STEAL) { d.alert = 1; lose('ディフェンダーにボールを取られた'); return; }
    if (d.st === 'press' && b.y > d.y + K.PASSY) { d.st = 'beaten'; g.beat++; pop(d.x, d.y + 1.4, g.beat + '人かわした！', '#fde047', 1.25); beep(990, .12, 'triangle'); ui(); }
  }
  function lose(why) {
    g.mode = 'lost'; g.wait = 1.6; g.lost++; g.why = why; g.banner = { text: why.indexOf('線') >= 0 || why.indexOf('ライン') >= 0 ? 'ラインアウト' : '取られた…', sub: why + '。もう一度！', t: 0, col: '#fecaca' };
    if (!calm()) g.shake = .35; beep(130, .25, 'sawtooth', .05); ui();
  }

  // ---------- シュート ----------
  const viewTop = () => g.mode === 'ready' || g.mode === 'play' || g.mode === 'lost';
  function enterAim() { if (g.mode !== 'play' && g.mode !== 'ready') return false; g.mode = 'aim'; g.banner = null; g.swipe = null; g.aimT = 0; inp.down = false; inp.id = null; beep(520, .08, 'triangle'); ui(); return true; }
  function cancelAim() { if (g.mode !== 'aim') return; g.mode = 'play'; g.swipe = null; inp.down = false; inp.id = null; ui(); }
  function fire(o, noise, seed) {
    if (g.mode !== 'aim') return null;
    const s = ST[g.stage];
    const r = shot({ bx: g.b.x, by: g.b.y, power: o.power, speed: o.speed, curve: o.curve, spin: o.spin, aimX: o.aimX, aimY: o.aimY, react: s.krt, kx: g.kx,
      defs: g.defs.map(d => ({ x: d.x, y: d.y })), noise: !!noise, seed });
    r.sc = score(r, g.beat); r.beat = g.beat; r.stage = g.stage;
    g.fl = { r, t: 0, rate: 1, done: false, hit: false }; g.mode = 'fly'; g.swipe = null; g.net = null; g.pt = 0; g.last = r;
    beep(180, .12, 'square', .06); ui();
    return r;
  }
  // スワイプ（画面の点のならび [x, y, 秒]）→ シュートの数字
  function swipeToShot(pts) {
    if (!pts || pts.length < 2) return null;
    const a = pts[0], b = pts[pts.length - 1], cx = b[0] - a[0], cy = b[1] - a[1], len = Math.hypot(cx, cy), dur = Math.max(.04, b[2] - a[2]);
    if (len < Math.max(28, Hh * .07) || cy > -8) return null;
    let dev = 0; for (const q of pts) { const d = ((q[0] - a[0]) * -cy + (q[1] - a[1]) * cx) / len; if (Math.abs(d) > Math.abs(dev)) dev = d; }
    const rel = len / Hh / dur, k = dev / len, aim = unproject(b[0], b[1]);
    return { power: clamp(lerp(K.PMIN, 1, (rel - .7) / 2.3), K.PMIN, 1), curve: Math.abs(k) < .03 ? 0 : clamp(-k / .2, -1, 1), aimX: clamp(aim[0], -K.GW / 2 - 2, K.GW / 2 + 2), aimY: clamp(aim[1], .15, K.GH + 1.4) };
  }
  function flightStep(dtR) {
    const F = g.fl, r = F.r; if (!F) return;
    F.t += dtR * F.rate; g.pt = F.t;
    if (!F.hit && F.t >= r.tEv) {
      F.hit = true;
      const res = r.result, god = r.sc.god;
      const txt = { goal: god ? '神シュート！！' : 'ゴール！', save: 'キーパーが止めた！', post: 'ポスト！', miss: 'わくの外…', block: 'ブロックされた', short: 'とどかなかった…' }[res];
      const sub = res === 'goal' ? r.sc.score + '点' + (r.sc.bonus.length ? '　' + r.sc.bonus.map(b => b[0]).join(' ') : '') :
        res === 'save' ? 'キーパーの手がとどいた' : res === 'miss' ? 'ねらいがずれて、ゴールのわくをはずれた' : res === 'post' ? 'あと少し内がわなら…' : res === 'block' ? 'ディフェンダーの体に当たった' : '弱すぎて、ゴールまでとどかない';
      g.banner = { text: txt, sub, t: 0, col: res === 'goal' ? '#fef08a' : '#fecaca' };
      if (res === 'goal') { confetti(god ? 160 : 80); g.crowd = 1; beep(784, .12); setTimeout(() => beep(1047, .2), 120); if (god) setTimeout(() => beep(1319, .3), 260); if (!calm()) g.shake = god ? .4 : .2; }
      else { beep(res === 'save' ? 220 : 150, .2, 'sawtooth', .05); if (!calm() && (res === 'post' || res === 'save')) g.shake = .25; }
    }
    if (r.netHit && !g.net && F.t >= r.netHit[2]) g.net = { x: r.netHit[0], z: r.netHit[1], t: r.netHit[2], a: clamp(r.netHit[3] * .04, .3, 1) };
    if (!F.done && F.t >= r.tEv + 1.15) {
      const first = !F.shown; F.done = true; F.shown = true; g.mode = 'done';
      if (first) {
        if (r.result === 'goal') {
          const n = g.stage, sc = r.sc.score; if (g.sc[n] == null || sc > g.sc[n]) g.sc[n] = sc;
          if (sc > g.best.st[n]) g.best.st[n] = sc; if (total() > g.best.score) g.best.score = total(); saveBest();
        }
        if (g.auto) { g.auto = false; }
      }
      ui();
    }
  }

  // ---------- 演出 ----------
  function pop(x, y, txt, col, sz) { PT.push({ x, y, vx: 0, vy: 1.1, life: 1.1, max: 1.1, txt, col, sz: sz || 1 }); }
  function confetti(n) { if (calm()) return; const cols = ['#fde047', '#38bdf8', '#f472b6', '#4ade80', '#fb923c', '#ffffff']; for (let i = 0; i < n; i++) CF.push({ x: Math.random(), y: -Math.random() * .3, vx: (Math.random() - .5) * .25, vy: .25 + Math.random() * .45, r: Math.random() * 6.283, vr: (Math.random() - .5) * 9, c: cols[i % cols.length], s: 4 + Math.random() * 5, life: 3.2 }); }
  function fxStep(dt) { for (let i = PT.length - 1; i >= 0; i--) { const q = PT[i]; q.life -= dt; q.y += q.vy * dt; if (q.life <= 0) PT.splice(i, 1); } }

  // ---------- 絵の道具 ----------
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
  let W = 600, Hh = 400, S = 12, OY = 380, shx = 0, shy = 0;
  const X = x => W / 2 + x * S + shx, Y = y => OY - y * S + shy;
  function ball(c, x, y, r, roll, shadow) {
    if (shadow !== false) { c.fillStyle = 'rgba(0,0,0,.3)'; c.beginPath(); c.ellipse(x + r * .35, y + r * .45, r, r * .8, 0, 0, 6.283); c.fill(); }
    c.fillStyle = '#fff'; c.strokeStyle = '#111827'; c.lineWidth = 1; c.beginPath(); c.arc(x, y, r, 0, 6.283); c.fill(); c.stroke();
    if (r < 3) return;
    c.save(); c.beginPath(); c.arc(x, y, r, 0, 6.283); c.clip(); c.fillStyle = '#111827';
    for (let i = 0; i < 5; i++) { const q = roll + i * 1.2566; c.beginPath(); c.arc(x + Math.cos(q) * r * .72, y + Math.sin(q) * r * .72, r * .27, 0, 6.283); c.fill(); }
    c.beginPath(); c.arc(x + Math.cos(roll * .5) * r * .12, y + Math.sin(roll * .5) * r * .12, r * .3, 0, 6.283); c.fill(); c.restore();
  }

  // 大きな画面は 3D（view3d.js）。画面の場所 → ゴールの面
  const unproject = (x, y) => GM.unproj ? GM.unproj(x, y) : [0, 1], draw = () => { };

  // ---------- 画面の文字 ----------
  const RES = { goal: 'ゴール！', save: 'セーブされた', post: 'ポスト', miss: 'わくの外', block: 'ブロック', short: 'とどかず' };
  function ui() {
    const s = ST[g.stage], r = g.last && (g.mode === 'fly' || g.mode === 'done') ? g.last : null, done = g.mode === 'done';
    document.querySelectorAll('#ssStage button').forEach(b => { const i = +b.dataset.s; b.classList.toggle('on', i === g.stage); b.textContent = (g.sc[i] != null ? '✅ ' : '') + (i + 1) + ' ' + ST[i].n; });
    $('rRes').textContent = done && r ? (r.sc.god ? '神シュート！' : RES[r.result]) : '—'; $('rRes').style.color = done && r && r.result !== 'goal' ? '#b91c1c' : '#14532d';
    $('rResS').textContent = 'ステージ' + (g.stage + 1) + '・かわした ' + g.beat + '人';
    $('rSpd').textContent = r ? '秒速' + r.v0.toFixed(1) + 'm' : '—'; $('rSpdS').textContent = r ? '時速' + kmh(r.v0) + 'km・' + (Math.abs(r.spin) < K.NOSPIN ? '無回転' : '毎秒' + Math.abs(r.spin).toFixed(1) + '回転') : '強さ・回転';
    $('rT').textContent = r ? r.dist.toFixed(1) + 'm' : goalDist().toFixed(1) + 'm'; $('rTS').textContent = r && done ? (r.tGoal != null ? r.tGoal.toFixed(2) + '秒でゴールラインへ' : r.tKeeper != null ? r.tKeeper.toFixed(2) + '秒でキーパーの前へ' : 'ゴールにとどかず') : 'きょり・時間';
    $('rScore').textContent = total() + '点'; $('rBest').textContent = '自己ベスト ' + (g.best.score ? g.best.score + '点' : '—');
    $('ssBonus').innerHTML = done && r && r.result === 'goal' ? ['⚽ ゴール ' + K.SC_GOAL].concat(r.beat ? ['👟 ' + r.beat + '人かわした ' + r.beat * K.SC_BEAT] : [], r.sc.bonus.map(b => b[0] + ' +' + b[1])).map(t => '<span>' + t + '</span>').join('') : '';
    $('ssNext').style.display = done && r && r.result === 'goal' && g.stage < ST.length - 1 ? '' : 'none';
    $('ssSlow').style.display = done ? '' : 'none';
    $('ssAuto').textContent = g.auto ? '■ お手本を止める' : '🤖 お手本プレー';
    const sb = $('ssShoot'); sb.hidden = !(g.mode === 'play' || g.mode === 'ready' || g.mode === 'aim'); sb.textContent = g.mode === 'aim' ? '↩ ドリブルにもどる' : '⚽ シュート'; sb.classList.toggle('back', g.mode === 'aim');
    cv.setAttribute('aria-label', viewTop() ? '上から見たピッチ。青い選手がボールをドリブルし、赤いディフェンダーが追ってきます' : 'ゴール前の画面。ボールからゴールへスワイプするとシュートします');
    let m;
    if (g.mode === 'ready') m = 'ステージ' + (g.stage + 1) + '「' + s.n + '」。' + (s.defs.length ? 'ディフェンダー' + s.defs.length + '人をかわして、シュートを決めましょう。' : 'まずは、キーパーと1対1。好きなところまで運んで、シュートを決めましょう。') + 'キーパーの反応時間は' + s.krt.toFixed(2) + '秒（設定）。';
    else if (g.mode === 'play') m = 'ドリブル中…　ゴールまで ' + goalDist().toFixed(1) + 'm。近づくほど入りやすくなります（黄色い点線の中まで行くと、キーパーに取られます）。';
    else if (g.mode === 'aim') m = '時間が止まりました。ボールからゴールへ、すばやくスワイプ！　すみをねらうとボーナス、強すぎるとずれやすくなります。';
    else if (g.mode === 'lost') m = g.why + '。';
    else if (g.mode === 'fly') m = 'シュート！';
    else if (r) {
      const kt = r.tKeeper != null ? Math.max(0, r.tKeeper - r.react) : null;
      m = (r.result === 'goal' ? (r.sc.god ? '神シュート！ ' : 'ゴール！ ') + r.sc.score + '点。' : RES[r.result] + '。') + 'ゴールから' + r.dist.toFixed(1) + 'm・秒速' + r.v0.toFixed(1) + 'm。' +
        (r.tKeeper != null ? 'ボールは' + r.tKeeper.toFixed(2) + '秒でキーパーの前へ。キーパーは反応' + r.react.toFixed(2) + '秒のあと、' + kt.toFixed(2) + '秒だけ動けて、' + (r.gap < 0 ? '手がとどきました。' : 'ボールまであと' + r.gap.toFixed(2) + 'mとどきませんでした。') : '') +
        (Math.abs(r.bend) >= .3 ? 'ボールは' + (r.bend > 0 ? '右' : '左') + 'へ' + Math.abs(r.bend).toFixed(2) + 'm曲がりました。' : '') +
        (r.result === 'miss' || r.result === 'post' ? '強くけるほど、ねらいはずれやすくなります（設定）。' : '');
    }
    $('ssNote').textContent = m || '';
  }

  // ---------- 操作 ----------
  const stopAuto = () => { if (g.auto) { g.auto = false; ui(); } };
  function pos(e) { const r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; }
  GM.hook = el => {   // 3Dの画面に、指とマウスの操作をつなぐ
    el.addEventListener('pointerdown', e => {
      if (inp.id !== null || GM.busy || e.button) return; const q = pos(e); el.focus({ preventScroll: true }); e.preventDefault(); if (GM.exTap) { GM.exTap(q[0], q[1]); return; }
      if (viewTop()) stopAuto(); inp.id = e.pointerId; try { el.setPointerCapture(e.pointerId); } catch (_) {} inp.x = q[0]; inp.y = q[1]; inp.down = true;
      if (g.mode === 'aim') g.swipe = { pts: [[q[0], q[1], performance.now() / 1000]] };
    });
    el.addEventListener('pointermove', e => {
      if (e.pointerId !== inp.id) return; const q = pos(e); inp.x = q[0]; inp.y = q[1];
      if (g.mode === 'aim' && g.swipe) { const P = g.swipe.pts, l = P[P.length - 1]; if (Math.hypot(q[0] - l[0], q[1] - l[1]) > 3) P.push([q[0], q[1], performance.now() / 1000]); }
    });
    const up = e => {
      if (e.pointerId !== inp.id) return; inp.id = null; inp.down = false;
      if (g.mode === 'aim' && g.swipe) { const P = g.swipe.pts, l = P[P.length - 1]; P.push([l[0], l[1], performance.now() / 1000]); const o = swipeToShot(P); g.swipe = null; if (o && e.type === 'pointerup') fire(o, true); }
    };
    el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up); el.addEventListener('lostpointercapture', up); el.addEventListener('contextmenu', e => e.preventDefault());
  };
  window.addEventListener('keydown', e => { const a = document.activeElement; if (!a || !$('view3d').contains(a)) return; if (e.key === ' ') { if (g.mode === 'aim') cancelAim(); else enterAim(); e.preventDefault(); } });
  window.addEventListener('blur', () => { inp.down = false; inp.id = null; });
  $('ssShoot').addEventListener('click', () => { stopAuto(); if (g.mode === 'aim') cancelAim(); else enterAim(); GM.el?.focus({ preventScroll: true }); });
  ST.forEach((s, i) => { const b = document.createElement('button'); b.type = 'button'; b.dataset.s = i; b.addEventListener('click', () => reset(i)); $('ssStage').appendChild(b); });
  $('ssNext').addEventListener('click', () => { if (g.stage < ST.length - 1) reset(g.stage + 1); GM.el?.focus({ preventScroll: true }); });
  $('ssRetry').addEventListener('click', () => reset(g.stage));
  $('ssSlow').addEventListener('click', () => { if (!g.fl) return; g.fl.t = 0; g.fl.rate = .3; g.fl.done = false; g.fl.hit = false; g.net = null; g.banner = null; g.mode = 'fly'; ui(); });
  $('ssAuto').addEventListener('click', () => { if (g.auto) { stopAuto(); return; } reset(g.stage); g.auto = true; g.aTry = 0; ui(); });
  function manRead() {
    const p = +$('mPow').value / 100, cu = +$('mCurve').value / 100, x = +$('mX').value, y = +$('mY').value;
    $('vmPow').textContent = Math.round(p * 100) + '%（秒速' + (K.VMAX * p).toFixed(1) + 'm）'; $('vmCurve').textContent = cu === 0 ? '無回転' : (cu > 0 ? '右へ ' : '左へ ') + '毎秒' + Math.abs(cu * K.SPINMAX).toFixed(1) + '回転';
    $('vmX').textContent = (x === 0 ? 'まん中' : (x > 0 ? '右へ ' : '左へ ') + Math.abs(x).toFixed(1) + 'm') + (Math.abs(x) > K.GW / 2 ? '（わくの外）' : ''); $('vmY').textContent = '高さ ' + y.toFixed(1) + 'm' + (y > K.GH ? '（バーの上）' : '');
    return { power: p, curve: cu, aimX: x, aimY: y };
  }
  ['mPow', 'mCurve', 'mX', 'mY'].forEach(id => $(id).addEventListener('input', manRead));
  $('mFire').addEventListener('click', () => { stopAuto(); if (g.mode === 'done' || g.mode === 'lost') reset(g.stage); if (g.mode !== 'aim') enterAim(); draw(); fire(manRead(), true); cv.scrollIntoView({ block: 'nearest', behavior: calm() ? 'auto' : 'smooth' }); });

  // ---------- 実験モード ----------
  const ex = { dist: EX0.dist, speed: EX0.speed, react: EX0.react, spin: EX0.spin, ax: EX0.ax, az: EX0.az, map: null, key: '', r: null, open: 0, dirty: true, bend: 0 };
  const cvG = $('ssGoal'), cvM = $('ssMag');
  const GV = { x0: -4.7, x1: 4.7, z0: -.4, z1: 3.3 };
  const cellX = i => -K.GW / 2 + BR + (K.GW - 2 * BR) * (i + .5) / K.NX, cellZ = j => BR + (K.GH - 2 * BR) * (j + .5) / K.NZ;
  const exShot = (ax, az, lite) => shot({ bx: 0, by: K.L - ex.dist, speed: ex.speed, spin: ex.spin, aimX: ax, aimY: az, react: ex.react, kx: 0, dt: 1 / 120, lite });
  function exCalc() {
    const key = [ex.dist, ex.speed, ex.react, ex.spin].join('|');
    if (ex.key !== key) {
      ex.key = key; ex.map = []; let n = 0;
      for (let j = 0; j < K.NZ; j++) for (let i = 0; i < K.NX; i++) { const r = exShot(cellX(i), cellZ(j), true); ex.map.push(r.result === 'goal' ? Math.max(.01, r.gap) : r.result === 'save' ? Math.min(-.01, r.gap) : 0); if (r.result === 'goal') n++; }
      ex.open = 100 * n / (K.NX * K.NZ); ex.bend = bendAt(ex.dist, ex.speed, ex.spin);
    }
    const r = ex.r = exShot(ex.ax, ex.az, false);
    $('vDist').textContent = ex.dist.toFixed(1) + 'm'; $('vSpeed').textContent = '秒速' + ex.speed.toFixed(1) + 'm（時速' + kmh(ex.speed) + 'km）';
    $('vReact').textContent = ex.react.toFixed(2) + '秒'; $('vSpin').textContent = ex.spin === 0 ? '回転なし' : '毎秒' + Math.abs(ex.spin) + '回転（' + (ex.spin > 0 ? '右' : '左') + 'へ）';
    const ok = r.result === 'goal';
    $('eRes').textContent = ok ? '入る！' : r.result === 'save' ? '止められる' : RES[r.result]; $('eRes').style.color = ok ? '#15803d' : '#b91c1c';
    $('eResS').textContent = (ex.ax >= 0 ? '右' : '左') + 'へ' + Math.abs(ex.ax).toFixed(1) + 'm・高さ' + ex.az.toFixed(1) + 'm';
    const tk = r.tKeeper;
    $('eT').textContent = tk != null ? tk.toFixed(2) + '秒' : '—'; $('eTS').textContent = tk != null ? 'キーパーの前（ゴールの' + K.KOFF + 'm手前）まで' : 'とどかない';
    $('eRd').textContent = (ex.speed * ex.react).toFixed(1) + 'm'; $('eRdS').textContent = ex.speed.toFixed(1) + '×' + ex.react.toFixed(2);
    $('eOpen').textContent = ex.open.toFixed(0) + '%';
    if (tk != null) {
      const mv = Math.max(0, tk - ex.react), tot = Math.max(tk, ex.react);
      $('bRe').style.width = (100 * Math.min(ex.react, tk) / tot) + '%'; $('bMv').style.width = (100 * mv / tot) + '%';
      $('bRe').textContent = '反応 ' + Math.min(ex.react, tk).toFixed(2) + '秒'; $('bMv').textContent = mv > 0 ? '動ける ' + mv.toFixed(2) + '秒' : '';
      $('bCap').textContent = 'ボールがとどくまでの' + tk.toFixed(2) + '秒のうち、灰色＝キーパーがまだ反応できない時間、オレンジ＝キーパーが動ける時間。';
      $('exNote').textContent = 'ゴールから' + ex.dist.toFixed(1) + 'm・秒速' + ex.speed.toFixed(1) + 'mのシュートは、' + tk.toFixed(2) + '秒でキーパーの前にとどきます。キーパーが反応するまでの' + ex.react.toFixed(2) + '秒で、ボールは約' + (ex.speed * ex.react).toFixed(1) + 'm進みます。' +
        (mv <= 0 ? 'キーパーは動き出す前にボールが通りすぎます。' : 'キーパーが動けるのは、のこりの' + mv.toFixed(2) + '秒。') + (ok ? '手はボールまであと' + r.gap.toFixed(2) + 'mとどかず、ゴールです。' : r.result === 'save' ? '手（体）がとどいて、止められます。' : '') + ' この条件で、ねらうと入る場所はゴールの面の' + ex.open.toFixed(0) + '%です。';
    } else { $('bRe').style.width = '0'; $('bMv').style.width = '0'; $('bCap').textContent = ''; $('exNote').textContent = 'この速さでは、ボールがゴールまでとどきません。速さを上げるか、きょりを近くしてみましょう。'; }
    $('magNote').textContent = ex.spin === 0 ? '回転なし：空気はボールの左右を同じように流れるので、まっすぐ進みます。②の「横回転」を動かしてみましょう。' :
      '毎秒' + Math.abs(ex.spin) + '回転（上から見て' + (ex.spin > 0 ? '時計回り' : '反時計回り') + '）・秒速' + ex.speed.toFixed(1) + 'm：ボールの後ろの空気が' + (ex.spin > 0 ? '左' : '右') + 'へ曲げられ、ボールは反対の' + (ex.spin > 0 ? '右' : '左') + 'へおされます。まっすぐけっても、' + ex.dist.toFixed(1) + 'm先で約' + Math.abs(ex.bend).toFixed(2) + 'm' + (ex.spin > 0 ? '右' : '左') + 'にずれます。';
    drawGoal(); drawMag();
  }
  function exRead() { ex.dist = +$('xDist').value; ex.speed = +$('xSpeed').value; ex.react = +$('xReact').value; ex.spin = +$('xSpin').value; ex.dirty = true; }
  function drawGoal() {
    const f = fit(cvG), w = f[0], h = f[1], c = f[2], sx = w / (GV.x1 - GV.x0), sz = h / (GV.z1 - GV.z0), s = Math.min(sx, sz), ox = w / 2, oz = h - (h - (GV.z1 - GV.z0) * s) / 2 + GV.z0 * s;
    const Xg = x => ox + x * s, Zg = z => oz - z * s; ex.gv = { s, ox, oz };
    c.fillStyle = '#0f172a'; c.fillRect(0, 0, w, h); c.fillStyle = '#14532d'; c.fillRect(0, Zg(0), w, h - Zg(0));
    const cw = (K.GW - 2 * BR) / K.NX * s, ch = (K.GH - 2 * BR) / K.NZ * s;
    if (ex.map) for (let j = 0; j < K.NZ; j++) for (let i = 0; i < K.NX; i++) {
      const m = ex.map[j * K.NX + i], a = clamp(Math.abs(m) / 2.2, 0, 1);
      c.fillStyle = m > 0 ? `rgb(${Math.round(lerp(187, 22, a))},${Math.round(lerp(247, 163, a))},${Math.round(lerp(208, 74, a))})` : m < 0 ? `rgb(${Math.round(lerp(254, 185, Math.min(1, a * 2)))},${Math.round(lerp(202, 28, Math.min(1, a * 2)))},${Math.round(lerp(202, 28, Math.min(1, a * 2)))})` : '#64748b';
      c.fillRect(Xg(cellX(i)) - cw / 2, Zg(cellZ(j)) - ch / 2, cw + .6, ch + .6);
    }
    c.strokeStyle = '#fff'; c.lineWidth = Math.max(3, K.POST * s); c.lineJoin = 'round'; c.beginPath(); c.moveTo(Xg(-K.GW / 2) - c.lineWidth / 2, Zg(0)); c.lineTo(Xg(-K.GW / 2) - c.lineWidth / 2, Zg(K.GH) - c.lineWidth / 2); c.lineTo(Xg(K.GW / 2) + c.lineWidth / 2, Zg(K.GH) - c.lineWidth / 2); c.lineTo(Xg(K.GW / 2) + c.lineWidth / 2, Zg(0)); c.stroke();
    // キーパー（まん中）
    const u = s; c.lineCap = 'round'; c.strokeStyle = '#1f2937'; c.lineWidth = Math.max(2, u * .16); c.beginPath(); c.moveTo(Xg(-.18), Zg(0)); c.lineTo(Xg(0), Zg(.9)); c.moveTo(Xg(.18), Zg(0)); c.lineTo(Xg(0), Zg(.9)); c.stroke();
    c.strokeStyle = '#facc15'; c.lineWidth = Math.max(4, u * .36); c.beginPath(); c.moveTo(Xg(0), Zg(.9)); c.lineTo(Xg(0), Zg(1.42)); c.stroke();
    c.lineWidth = Math.max(2, u * .12); c.beginPath(); c.moveTo(Xg(-.16), Zg(1.4)); c.lineTo(Xg(-.5), Zg(K.KH0)); c.moveTo(Xg(.16), Zg(1.4)); c.lineTo(Xg(.5), Zg(K.KH0)); c.stroke();
    c.fillStyle = '#f5d0a9'; c.beginPath(); c.arc(Xg(0), Zg(1.66), Math.max(3, u * .13), 0, 6.283); c.fill(); c.lineCap = 'butt';
    // ねらい
    const mx = Xg(ex.ax), mz = Zg(ex.az); c.fillStyle = '#fff'; c.strokeStyle = '#0f172a'; c.lineWidth = 2.5; c.beginPath(); c.arc(mx, mz, 7, 0, 6.283); c.fill(); c.stroke();
    c.font = `700 10.5px ${FONT}`; c.fillStyle = '#e2e8f0'; c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText('はば ' + K.GW + 'm', Xg(0), Math.min(h - 8, Zg(0) + 11)); c.save(); c.translate(Math.max(9, Xg(-K.GW / 2) - 16), Zg(K.GH / 2)); c.rotate(-Math.PI / 2); c.fillText('高さ ' + K.GH + 'm', 0, 0); c.restore();
    pill(c, w, h, '入る場所 ' + ex.open.toFixed(0) + '%', w - 6, 14, 'r', '#052e16', 11.5, 'rgba(134,239,172,.95)');
  }
  function magArrow(c, x0, y0, x1, y1, col, lw) { const a = Math.atan2(y1 - y0, x1 - x0); c.strokeStyle = col; c.fillStyle = col; c.lineWidth = lw; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke(); c.beginPath(); c.moveTo(x1, y1); c.lineTo(x1 - Math.cos(a - .45) * lw * 3.2, y1 - Math.sin(a - .45) * lw * 3.2); c.lineTo(x1 - Math.cos(a + .45) * lw * 3.2, y1 - Math.sin(a + .45) * lw * 3.2); c.closePath(); c.fill(); }
  let magT = 0;
  function drawMag() {
    const f = fit(cvM), w = f[0], h = f[1], c = f[2], narrow = w < 480;
    c.fillStyle = '#0f172a'; c.fillRect(0, 0, w, h);
    // 左（せまい画面では上）：ボールと空気の流れ。ボールは右へ進む（空気は右から左へ）
    const aw = narrow ? w : w * .4, ah = narrow ? h * .5 : h, cx = aw / 2, cy = ah / 2 + 4, R = Math.min(aw, ah) * .17, k = clamp(ex.spin / K.SPINMAX, -1, 1);
    c.save(); c.beginPath(); c.rect(0, 0, aw, ah); c.clip();
    c.lineWidth = 1.6; c.setLineDash([7, 6]); c.lineDashOffset = calm() ? 0 : -magT * 40;
    for (let i = -3; i <= 3; i++) {
      if (i === 0) continue; const y0 = cy + i * R * .62, sgn = i > 0 ? 1 : -1, bul = sgn * R * (1.15 - Math.abs(i) * .25) * (Math.abs(i) < 3 ? 1 : .3), yb = Math.abs(i) === 1 ? cy + sgn * R * 1.18 : y0 + bul * .25;
      const tilt = -k * R * 1.7 * (1 - Math.abs(i) * .2);
      c.strokeStyle = 'rgba(147,197,253,.8)'; c.beginPath(); c.moveTo(aw + 4, y0); c.bezierCurveTo(cx + R * 2.2, y0, cx + R * 1.2, yb, cx, yb); c.bezierCurveTo(cx - R * 1.2, yb, cx - R * 2, y0 + tilt * .5, -4, y0 + tilt); c.stroke();
    }
    c.setLineDash([]);
    c.fillStyle = '#fff'; c.strokeStyle = '#111827'; c.lineWidth = 1.5; c.beginPath(); c.arc(cx, cy, R, 0, 6.283); c.fill(); c.stroke();
    const rot = calm() ? .6 : magT * k * 5; c.fillStyle = '#111827'; for (let i = 0; i < 5; i++) { const q = rot + i * 1.2566; c.beginPath(); c.arc(cx + Math.cos(q) * R * .62, cy + Math.sin(q) * R * .62, R * .2, 0, 6.283); c.fill(); }
    if (k !== 0) {
      const dir = k > 0 ? 1 : -1; c.strokeStyle = '#f97316'; c.lineWidth = 3; c.beginPath(); c.arc(cx, cy, R * 1.28, -2.3, -.85, false); c.stroke();
      const ea = dir > 0 ? -.85 : -2.3, ex1 = cx + Math.cos(ea) * R * 1.28, ey1 = cy + Math.sin(ea) * R * 1.28, ta = ea + dir * Math.PI / 2; magArrow(c, ex1 - Math.cos(ta) * 2, ey1 - Math.sin(ta) * 2, ex1 + Math.cos(ta) * 4, ey1 + Math.sin(ta) * 4, '#f97316', 3);
      magArrow(c, cx, cy, cx, cy + dir * R * (1.2 + 1.1 * Math.abs(k)), '#fde047', 4);
      pill(c, aw, ah, '曲がる力', cx + R * 1.5, cy + dir * R * 1.9, 'l', '#422006', 11, 'rgba(253,224,71,.95)');
    }
    magArrow(c, cx - R * .2, 16, cx + R * 1.5, 16, '#e2e8f0', 2); c.font = `700 11px ${FONT}`; c.fillStyle = '#e2e8f0'; c.textAlign = 'right'; c.textBaseline = 'middle'; c.fillText('ボールの進む向き', cx - R * .35, 16);
    c.textAlign = 'left'; c.fillStyle = '#93c5fd'; c.fillText('← 空気の流れ（ボールから見て）', 8, ah - 12);
    c.restore();
    // 右（下）：通り道。右へ進む、下が「ける人から見て右」
    const px = narrow ? 0 : aw, py = narrow ? ah : 0, pw = w - px, ph = h - py, L0 = px + 38, R0 = px + pw - 14, T0 = py + 20, B0 = py + ph - 24, my = (T0 + B0) / 2;
    const path = []; flyTo(0, 0, 0, rad(10), ex.speed, ex.spin, ex.dist, 1 / 120, path);
    const lim = Math.max(1.5, Math.ceil(Math.abs(ex.bend) + .5)), Xp = y => L0 + (R0 - L0) * y / ex.dist, Yp = x => my + (B0 - my) * x / lim;
    c.strokeStyle = 'rgba(255,255,255,.12)'; c.lineWidth = 1; c.font = `700 10px ${FONT}`; c.fillStyle = '#94a3b8'; c.textAlign = 'right'; c.textBaseline = 'middle';
    for (let m = -lim; m <= lim; m++) { c.beginPath(); c.moveTo(L0, Yp(m)); c.lineTo(R0, Yp(m)); c.stroke(); if (m % (lim > 3 ? 2 : 1) === 0) c.fillText(m === 0 ? '0' : (m > 0 ? '右' : '左') + Math.abs(m) + 'm', L0 - 4, Yp(m)); }
    c.textAlign = 'center'; for (let d = 0; d <= ex.dist; d += ex.dist > 16 ? 10 : 5) c.fillText(d + 'm', Xp(d), B0 + 12);
    c.strokeStyle = 'rgba(255,255,255,.7)'; c.setLineDash([5, 5]); c.lineWidth = 1.5; c.beginPath(); c.moveTo(Xp(0), Yp(0)); c.lineTo(Xp(ex.dist), Yp(0)); c.stroke(); c.setLineDash([]);
    c.strokeStyle = '#fde047'; c.lineWidth = 3; c.beginPath(); c.moveTo(Xp(0), Yp(0)); for (let i = 0; i < path.length; i += 2) { if (path[i + 1] > ex.dist) break; c.lineTo(Xp(path[i + 1]), Yp(path[i])); } c.lineTo(Xp(ex.dist), Yp(ex.bend)); c.stroke();
    c.strokeStyle = '#fff'; c.lineWidth = 4; c.beginPath(); c.moveTo(Xp(ex.dist), Yp(-Math.min(lim, K.GW / 2))); c.lineTo(Xp(ex.dist), Yp(Math.min(lim, K.GW / 2))); c.stroke();
    ball(c, Xp(ex.dist) - 2, Yp(ex.bend), 6, magT * 4, false); ball(c, Xp(0), Yp(0), 6, 0, false);
    pill(c, w, h, ex.spin === 0 ? 'まっすぐ' : (ex.bend > 0 ? '右' : '左') + 'へ ' + Math.abs(ex.bend).toFixed(2) + 'm', Xp(ex.dist) - 12, Yp(ex.bend) + (ex.bend >= 0 ? -16 : 16), 'r', '#422006', 11.5, 'rgba(253,224,71,.95)');
  }
  ['xDist', 'xSpeed', 'xReact', 'xSpin'].forEach(id => $(id).addEventListener('input', exRead));
  cvG.addEventListener('click', e => { const v = ex.gv; if (!v) return; const r = cvG.getBoundingClientRect(); ex.ax = clamp((e.clientX - r.left - v.ox) / v.s, -K.GW / 2 + BR + .02, K.GW / 2 - BR - .02); ex.az = clamp((v.oz - (e.clientY - r.top)) / v.s, BR + .02, K.GH - BR - .02); ex.dirty = true; });

  // ---------- シェア ----------
  function shareText() {
    const r = g.last;
    if (r && r.result === 'goal') return '⚽ ドリブルから' + (r.sc.god ? '神シュート' : 'シュート') + 'を決めた！ ゴールから' + r.dist.toFixed(1) + 'm・時速' + kmh(r.v0) + 'km' + (r.sc.bonus.length ? '（' + r.sc.bonus.map(b => b[0].replace(/^\S+\s/, '')).join('・') + '）' : '') + ' ' + r.sc.score + '点。';
    return '⚽ ドリブルから神シュート。ゴールから' + ex.dist.toFixed(1) + 'm・秒速' + ex.speed.toFixed(1) + 'mのシュートは、ねらうと入る場所がゴールの面の' + ex.open.toFixed(0) + '%（キーパーの反応' + ex.react.toFixed(2) + '秒の設定）。';
  }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }

  // ---------- ループ ----------
  let prev = 0, accT = 0, vis = true, visM = true, lastD = '';
  if ('IntersectionObserver' in window) { new IntersectionObserver(es => { vis = es[0].isIntersecting; }).observe($('view3d')); new IntersectionObserver(es => { visM = es[0].isIntersecting; }).observe(cvM); }
  function frame(dtR) {   // 3Dの1コマごとに呼ばれる
    if (document.hidden) return; W = cv.clientWidth || 600; Hh = cv.clientHeight || 400;
    if (!GM.hold) {
      g.shake = Math.max(0, g.shake - dtR); g.crowd = Math.max(0, g.crowd - dtR * .25);
      accT += dtR; let n = 0; while (accT >= DT && n++ < 12) { tick(DT); accT -= DT; }
      if (g.mode === 'aim') { g.aimT += dtR; g.t += dtR; }
      if (g.mode === 'fly' || g.mode === 'done') { g.t += dtR; if (g.banner) g.banner.t += dtR; if (g.fl) { if (g.mode === 'fly') flightStep(dtR); else { g.fl.t += dtR; g.pt = g.fl.t; } } }
    }
    CF.length = 0; if (vis && g.mode === 'play') { const d = goalDist().toFixed(1); if (d !== lastD) { lastD = d; $('rT').textContent = d + 'm'; } }
    if (ex.dirty) { ex.dirty = false; exCalc(); } else if (visM && !calm()) { magT += dtR || .016; drawMag(); }
  }
  window.addEventListener('resize', () => { draw(); drawGoal(); drawMag(); });

  // ---------- はじめる ----------
  reset(0); manRead(); exRead(); ex.dirty = false; exCalc();
  const exSet = o => { for (const [k, i] of [['dist', 'xDist'], ['speed', 'xSpeed'], ['react', 'xReact'], ['spin', 'xSpin']]) if (o[k] != null) $(i).value = o[k]; exRead(); if (o.ax != null) ex.ax = +o.ax; if (o.az != null) ex.az = +o.az; ex.dirty = false; exCalc(); }, exAim = (x, z) => { ex.ax = clamp(x, -K.GW / 2 + BR + .02, K.GW / 2 - BR - .02); ex.az = clamp(z, BR + .02, K.GH - BR - .02); ex.dirty = true; };
  Object.defineProperties(GM, Object.getOwnPropertyDescriptors({ g, K, ST, PT, inp, ex, exSet, exAim, shot, score, reset, tick, frame, fire, enterAim, cancelAim, swipeToShot, stopAuto, total, goalDist, shareText, ui, kmh, calm }));
  window.__t = {
    K, ST,
    calc(o) { const r = shot(Object.assign({}, o)); const sc = score(r, o.beat || 0); return Object.assign(summary(r), { score: sc.score, bonus: sc.bonus.map(b => b[0]), god: sc.god }); },
    // いまのボールの場所からうつ（ねらいのずれは、noise:true のときだけ）
    shoot(o) { o = o || {}; if (g.mode === 'done' || g.mode === 'lost' || g.mode === 'fly') reset(g.stage); if (o.bx != null) { g.b.x = +o.bx; g.p.x = +o.bx; } if (o.by != null) { g.b.y = +o.by; g.p.y = +o.by - K.BOFF; } g.kx = clamp(g.b.x * K.KOFF / Math.max(1, K.L - g.b.y), -1.2, 1.2); if (g.mode !== 'aim') enterAim(); const r = fire(o, !!o.noise, o.seed); if (!r) return null; if (o.finish !== false) { for (let i = 0; i < 400 && g.mode === 'fly'; i++) flightStep(.02); } draw(); return Object.assign(summary(r), { score: r.sc.score, bonus: r.sc.bonus.map(b => b[0]), god: r.sc.god, mode: g.mode }); },
    swipe(pts) { return swipeToShot(pts); },
    stage(n) { reset(clamp((n | 0) - 1, 0, ST.length - 1)); return g.stage + 1; },
    step(sec) { const n = Math.max(1, Math.round(sec * HZ)); for (let i = 0; i < n; i++) { if (g.mode === 'fly') flightStep(DT); else tick(DT); } draw(); return this.s; },
    input(x, y) { inp.syn = x == null ? null : { x: +x, y: +y }; },
    aim() { return enterAim(); }, back() { cancelAim(); return g.mode; },
    auto(on) { if (on) { reset(g.stage); g.auto = true; } else g.auto = false; ui(); },
    // お手本の動きでステージ n を最後まで（ねらいのずれなし）。最大 maxTry 回
    run(n, maxTry) { reset(clamp((n | 0) - 1, 0, ST.length - 1)); g.auto = true; g.aTry = 0; const _f = fire; let i = 0; const lim = 90 * HZ; while (g.mode !== 'done' && i++ < lim && g.aTry < (maxTry || 6)) { if (g.mode === 'fly') flightStep(DT); else tick(DT); } const ok = g.mode === 'done'; g.auto = false; draw(); ui(); return { stage: n, shot: ok, tries: g.aTry + 1, simSec: r3(i / HZ), beat: g.beat, last: g.last ? Object.assign(summary(g.last), { score: g.last.sc.score, bonus: g.last.sc.bonus.map(b => b[0]), god: g.last.sc.god }) : null }; },
    ex(o) { o = o || {}; if (o.dist != null) $('xDist').value = o.dist; if (o.speed != null) $('xSpeed').value = o.speed; if (o.react != null) $('xReact').value = o.react; if (o.spin != null) $('xSpin').value = o.spin; exRead(); if (o.ax != null) ex.ax = +o.ax; if (o.az != null) ex.az = +o.az; ex.dirty = false; exCalc(); return Object.assign(summary(ex.r), { open: r3(ex.open), bend20: r3(ex.bend) }); },
    bendAt(d, v, s) { return r3(bendAt(d, v, s)); },
    get s() { return { mode: g.mode, view: viewTop() ? 'top' : 'goal', stage: g.stage + 1, time: r3(g.time), beat: g.beat, lost: g.lost, auto: g.auto, sound: g.sound, calm: calm(), goalDist: r3(goalDist()),
      p: { x: r3(g.p.x), y: r3(g.p.y), v: r3(Math.hypot(g.p.vx, g.p.vy)) }, b: { x: r3(g.b.x), y: r3(g.b.y) }, kx: r3(g.kx), defs: g.defs.map(d => ({ x: r3(d.x), y: r3(d.y), st: d.st })),
      scores: g.sc.slice(), total: total(), best: JSON.parse(JSON.stringify(g.best)), last: g.last ? Object.assign(summary(g.last), { score: g.last.sc.score, bonus: g.last.sc.bonus.map(b => b[0]), god: g.last.sc.god }) : null, why: g.why, confetti: CF.length, net: !!g.net, banner: g.banner ? g.banner.text : null,
      ex: { dist: ex.dist, speed: ex.speed, react: ex.react, spin: ex.spin, ax: r3(ex.ax), az: r3(ex.az), open: r3(ex.open), result: ex.r && ex.r.result }, share: shareText() }; },
  };
})();
