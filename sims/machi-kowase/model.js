// 元のページのプログラム（計算・つまみ・グラフ）。scripts/renew_machi_kowase.py が作る
export const g = {};
(() => {
  'use strict';
  const K = {"G": 9.80665, "U": 0.25, "VX0": -1.5, "VX1": 11.25, "VY0": -0.9, "VY1": 7.5, "WALL_L": -1.5, "WALL_R": 11.25, "AY": 6.6, "BOOM": 7.0, "DENS": 4.0, "F_BLOCK": 0.5, "F_BALL": 0.3, "F_GROUND": 0.6, "M_MIN": 2, "M_MAX": 20, "M_DEF": 8, "L_MIN": 2.0, "L_MAX": 5.5, "L_DEF": 4.5, "X_MIN": 3.0, "X_MAX": 7.0, "X_DEF": 4.2, "H_MIN": 0.2, "H_DEF": 2.0, "DX_MIN": 5.5, "DX_MAX": 11.0, "DX_DEF": 7.0, "DH_MIN": 0.5, "DH_MAX": 6.0, "DH_DEF": 4.0, "BALL_R": 0.2, "HAMMER": 5.0, "MOVE": 0.2, "TILT": 20, "DT": 0.008333333333333333, "ITER": 10, "BETA": 0.2, "SLOP": 0.01, "TMAX": 10, "SCORE_MAX": 1000, "SCORE_STEP": 150, "SCORE_MIN": 100, "BUILD_MAX": 36, "BX0": 5.5, "BX1": 11.0, "BH": 6.0, "TYPES": {"S": [0.25, 0.25], "W": [0.5, 0.25], "P": [0.75, 0.125], "C": [0.125, 0.5]}}, STAGES = [{"name": "はじめての塔", "par": 2, "b": [["S", 26, 0], ["S", 26, 2], ["S", 26, 4], ["S", 26, 6], ["S", 26, 8], ["S", 26, 10], ["S", 32, 0], ["S", 32, 2], ["S", 32, 4]]}, {"name": "ならんだ家", "par": 2, "b": [["C", 23, 0], ["C", 28, 0], ["P", 23, 4], ["S", 25, 5], ["C", 30, 0], ["C", 35, 0], ["P", 30, 4], ["S", 32, 5], ["C", 37, 0], ["C", 42, 0], ["P", 37, 4], ["S", 39, 5]]}, {"name": "高いビル", "par": 2, "b": [["C", 27, 0], ["C", 32, 0], ["P", 27, 4], ["C", 27, 5], ["C", 32, 5], ["P", 27, 9], ["C", 27, 10], ["C", 32, 10], ["P", 27, 14], ["C", 27, 15], ["C", 32, 15], ["P", 27, 19], ["S", 35, 0], ["S", 35, 2], ["S", 37, 0], ["S", 37, 2]]}, {"name": "橋のある街", "par": 3, "b": [["W", 24, 0], ["W", 24, 2], ["W", 24, 4], ["W", 24, 6], ["W", 32, 0], ["W", 32, 2], ["W", 32, 4], ["W", 32, 6], ["P", 27, 8], ["S", 24, 8], ["S", 34, 8], ["C", 38, 0], ["C", 43, 0], ["P", 38, 4], ["S", 40, 5]]}, {"name": "つみきの大通り", "par": 4, "b": [["C", 22, 0], ["C", 27, 0], ["P", 22, 4], ["C", 22, 5], ["C", 27, 5], ["P", 22, 9], ["C", 22, 10], ["C", 27, 10], ["P", 22, 14], ["S", 29, 0], ["S", 29, 2], ["S", 29, 4], ["S", 29, 6], ["S", 29, 8], ["W", 32, 0], ["W", 32, 2], ["W", 32, 4], ["P", 31, 6], ["S", 33, 7], ["C", 38, 0], ["C", 43, 0], ["P", 38, 4], ["C", 38, 5], ["C", 43, 5], ["P", 38, 9], ["S", 40, 10]]}], SAMPLE = [["C", 26, 0], ["C", 31, 0], ["P", 26, 4], ["C", 26, 5], ["C", 31, 5], ["P", 26, 9], ["S", 28, 10], ["W", 34, 0], ["W", 34, 2], ["P", 33, 4], ["C", 35, 5]];
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const TAU = Math.PI * 2, U = K.U, G = K.G, DT = K.DT, TILT = K.TILT * Math.PI / 180;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  let RM = !!(MQ && MQ.matches); if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { RM = e.matches; });
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  const r1 = v => (Math.round(v * 10) / 10).toFixed(1), r2 = v => (Math.round(v * 100) / 100).toFixed(2);

  // ---------- 計算（出どころのある式） ----------
  const speed = h => Math.sqrt(2 * G * Math.max(0, h));       // いちばん下での速さ v = √(2gh)
  const energy = (m, h) => m * G * h;                           // 位置エネルギー m×g×h
  // ---------- 設定（めやす） ----------
  const ballR = m => K.BALL_R * Math.cbrt(m);
  const scoreOf = moves => Math.max(K.SCORE_MIN, K.SCORE_MAX - K.SCORE_STEP * (moves - 1));
  const starsOf = (moves, par) => moves <= par ? 3 : moves <= par + 2 ? 2 : 1;
  function hMax(L, x) { const s = clamp((x - K.VX0 - 0.3) / L, 0, 1); return Math.max(K.H_MIN, Math.floor(L * (1 - Math.sqrt(1 - s * s)) * 10 + 1e-6) / 10); }

  // ---------- 物理（自作：箱と円の剛体。順番に力積を解く） ----------
  function mkBox(type, x, y, ci) { const hw = K.TYPES[type][0], hh = K.TYPES[type][1], m = K.DENS * 4 * hw * hh, I = m * (hw * hw + hh * hh) / 3;
    return { k: 0, id: ci, type, x, y, a: 0, vx: 0, vy: 0, w: 0, hw, hh, rad: Math.hypot(hw, hh), m, im: 1 / m, iI: 1 / I, f: K.F_BLOCK, x0: x, y0: y, down: false, ci }; }
  function mkBall(x, y, m) { const r = ballR(m), I = 0.5 * m * r * r; return { k: 1, id: 999, x, y, a: 0, vx: 0, vy: 0, w: 0, r, rad: r, m, im: 1 / m, iI: 1 / I, f: K.F_BALL }; }
  const FIX = { k: 2, x: 0, y: 0, vx: 0, vy: 0, w: 0, im: 0, iI: 0, f: K.F_GROUND };
  const PL = [[0, 1, 0], [1, 0, K.WALL_L], [-1, 0, -K.WALL_R]];
  function newWorld(list) {
    const W = { b: [], ball: null, rope: null, arb: new Map(), t: 0, hitV: null, hitT: null, vMax: 0, ev: [], calm: 0, ret: false, slowT: 0, moves: 0, tool: null, gone: null, m: 0, h: 0, yref: 0 };
    list.forEach((q, i) => { const d = K.TYPES[q[0]]; W.b.push(mkBox(q[0], q[1] * U + d[0], q[2] * U + d[1], i)); }); return W;
  }
  function boxPlane(A, p, out) { const c = Math.cos(A.a), s = Math.sin(A.a);
    for (let i = 0; i < 4; i++) { const sx = (i & 1 ? 1 : -1) * A.hw, sy = (i & 2 ? 1 : -1) * A.hh, cx = A.x + c * sx - s * sy, cy = A.y + s * sx + c * sy, sep = p[0] * cx + p[1] * cy - p[2];
      if (sep <= 0) out.push({ px: cx, py: cy, nx: p[0], ny: p[1], sep }); } }
  function ballPlane(B, p, out) { const sep = p[0] * B.x + p[1] * B.y - p[2] - B.r; if (sep <= 0) out.push({ px: B.x - p[0] * B.r, py: B.y - p[1] * B.r, nx: p[0], ny: p[1], sep }); }
  function boxBall(A, B, out) {
    const c = Math.cos(A.a), s = Math.sin(A.a), dx = B.x - A.x, dy = B.y - A.y, lx = c * dx + s * dy, ly = -s * dx + c * dy;
    let qx = clamp(lx, -A.hw, A.hw), qy = clamp(ly, -A.hh, A.hh), ex = lx - qx, ey = ly - qy, d2 = ex * ex + ey * ey, nlx, nly, sep;
    if (d2 > B.r * B.r) return;
    if (d2 > 1e-12) { const d = Math.sqrt(d2); nlx = ex / d; nly = ey / d; sep = d - B.r; }
    else { const px = A.hw - Math.abs(lx), py = A.hh - Math.abs(ly);
      if (px < py) { nlx = lx < 0 ? -1 : 1; nly = 0; qx = nlx * A.hw; sep = -px - B.r; } else { nlx = 0; nly = ly < 0 ? -1 : 1; qy = nly * A.hh; sep = -py - B.r; } }
    out.push({ px: A.x + c * qx - s * qy, py: A.y + s * qx + c * qy, nx: c * nlx - s * nly, ny: s * nlx + c * nly, sep });
  }
  function incident(h0, h1, px, py, c, s, fx, fy) {
    const nx = -(c * fx + s * fy), ny = -(-s * fx + c * fy); let ax, ay, bx, by;
    if (Math.abs(nx) > Math.abs(ny)) { if (nx > 0) { ax = h0; ay = -h1; bx = h0; by = h1; } else { ax = -h0; ay = h1; bx = -h0; by = -h1; } }
    else { if (ny > 0) { ax = h0; ay = h1; bx = -h0; by = h1; } else { ax = -h0; ay = -h1; bx = h0; by = -h1; } }
    return [px + c * ax - s * ay, py + s * ax + c * ay, px + c * bx - s * by, py + s * bx + c * by];
  }
  function clip(v, nx, ny, off) {
    const d0 = nx * v[0] + ny * v[1] - off, d1 = nx * v[2] + ny * v[3] - off, o = [];
    if (d0 <= 0) o.push(v[0], v[1]); if (d1 <= 0) o.push(v[2], v[3]);
    if (d0 * d1 < 0) { const t = d0 / (d0 - d1); o.push(v[0] + t * (v[2] - v[0]), v[1] + t * (v[3] - v[1])); }
    return o;
  }
  function boxBox(A, B, out) {
    const cA = Math.cos(A.a), sA = Math.sin(A.a), cB = Math.cos(B.a), sB = Math.sin(B.a), dx = B.x - A.x, dy = B.y - A.y;
    const dAx = cA * dx + sA * dy, dAy = -sA * dx + cA * dy, dBx = cB * dx + sB * dy, dBy = -sB * dx + cB * dy;
    const c11 = Math.abs(cA * cB + sA * sB), c12 = Math.abs(-cA * sB + sA * cB), c21 = Math.abs(-sA * cB + cA * sB), c22 = c11;
    const fAx = Math.abs(dAx) - A.hw - (c11 * B.hw + c12 * B.hh); if (fAx > 0) return;
    const fAy = Math.abs(dAy) - A.hh - (c21 * B.hw + c22 * B.hh); if (fAy > 0) return;
    const fBx = Math.abs(dBx) - (c11 * A.hw + c21 * A.hh) - B.hw; if (fBx > 0) return;
    const fBy = Math.abs(dBy) - (c12 * A.hw + c22 * A.hh) - B.hh; if (fBy > 0) return;
    let axis = 0, sep = fAx, nx = dAx > 0 ? cA : -cA, ny = dAx > 0 ? sA : -sA;
    if (fAy > 0.95 * sep + 0.01 * A.hh) { axis = 1; sep = fAy; nx = dAy > 0 ? -sA : sA; ny = dAy > 0 ? cA : -cA; }
    if (fBx > 0.95 * sep + 0.01 * B.hw) { axis = 2; sep = fBx; nx = dBx > 0 ? cB : -cB; ny = dBx > 0 ? sB : -sB; }
    if (fBy > 0.95 * sep + 0.01 * B.hh) { axis = 3; sep = fBy; nx = dBy > 0 ? -sB : sB; ny = dBy > 0 ? cB : -cB; }
    let fx, fy, front, snx, sny, neg, pos, inc;
    if (axis === 0) { fx = nx; fy = ny; front = A.x * fx + A.y * fy + A.hw; snx = -sA; sny = cA; const side = A.x * snx + A.y * sny; neg = -side + A.hh; pos = side + A.hh; inc = incident(B.hw, B.hh, B.x, B.y, cB, sB, fx, fy); }
    else if (axis === 1) { fx = nx; fy = ny; front = A.x * fx + A.y * fy + A.hh; snx = cA; sny = sA; const side = A.x * snx + A.y * sny; neg = -side + A.hw; pos = side + A.hw; inc = incident(B.hw, B.hh, B.x, B.y, cB, sB, fx, fy); }
    else if (axis === 2) { fx = -nx; fy = -ny; front = B.x * fx + B.y * fy + B.hw; snx = -sB; sny = cB; const side = B.x * snx + B.y * sny; neg = -side + B.hh; pos = side + B.hh; inc = incident(A.hw, A.hh, A.x, A.y, cA, sA, fx, fy); }
    else { fx = -nx; fy = -ny; front = B.x * fx + B.y * fy + B.hh; snx = cB; sny = sB; const side = B.x * snx + B.y * sny; neg = -side + B.hw; pos = side + B.hw; inc = incident(A.hw, A.hh, A.x, A.y, cA, sA, fx, fy); }
    let c1 = clip(inc, -snx, -sny, neg); if (c1.length < 4) return;
    c1 = clip(c1, snx, sny, pos); if (c1.length < 4) return;
    for (let i = 0; i < 4; i += 2) { const s = fx * c1[i] + fy * c1[i + 1] - front; if (s <= 0) out.push({ px: c1[i] - s * fx, py: c1[i + 1] - s * fy, nx, ny, sep: s }); }
  }
  function step(W, dt) {
    const inv = 1 / dt, bs = W.ball ? W.b.concat(W.ball) : W.b, n = bs.length, arb = new Map(), tmp = [];
    const add = (key, A, B) => { if (!tmp.length) return; const old = W.arb.get(key), cs = tmp.splice(0);
      for (const c of cs) { c.Pn = 0; c.Pt = 0; if (old) for (const o of old.c) if (Math.abs(o.px - c.px) + Math.abs(o.py - c.py) < 0.08) { c.Pn = o.Pn; c.Pt = o.Pt; break; } }
      arb.set(key, { A, B, c: cs, f: Math.sqrt(A.f * B.f), fresh: !old }); };
    for (let i = 0; i < n; i++) { const A = bs[i];
      for (let p = 0; p < 3; p++) { const q = PL[p]; if (q[0] * A.x + q[1] * A.y - q[2] > A.rad) continue; if (A.k === 0) boxPlane(A, q, tmp); else ballPlane(A, q, tmp); add(1e6 + p * 1000 + A.id, FIX, A); }
      for (let j = i + 1; j < n; j++) { const B = bs[j], rr = A.rad + B.rad; if (Math.abs(B.x - A.x) > rr || Math.abs(B.y - A.y) > rr) continue;
        if (B.k === 0) boxBox(A, B, tmp); else { boxBall(A, B, tmp); if (tmp.length && W.hitV === null) { W.hitV = Math.hypot(B.vx, B.vy); W.hitT = W.t; } }
        add(A.id * 1000 + B.id, A, B); } }
    const damp = 1 / (1 + dt * (W.t > 4 ? 0.12 + (W.t - 4) * 0.5 : 0.12));   // 長引いたら、少しずつ止まりやすくする（設定）
    for (const b of bs) { b.vy -= G * dt; if (b.k === 0) { b.vx *= damp; b.vy *= damp; b.w *= damp; } }
    const rp = W.ball && W.rope ? W.rope : null; let rnx = 0, rny = 0, rb = 0, rOn = false;
    if (rp) { const dx = W.ball.x - rp.ax, dy = W.ball.y - rp.ay, d = Math.hypot(dx, dy); rp.P = 0; if (d >= rp.L - 1e-4) { rOn = true; rnx = dx / d; rny = dy / d; rb = K.BETA * inv * Math.max(0, d - rp.L); } }
    for (const ar of arb.values()) { const A = ar.A, B = ar.B;
      for (const c of ar.c) { const ax = c.px - A.x, ay = c.py - A.y, bx = c.px - B.x, by = c.py - B.y, tx = c.ny, ty = -c.nx;
        const rn1 = ax * c.nx + ay * c.ny, rn2 = bx * c.nx + by * c.ny, rt1 = ax * tx + ay * ty, rt2 = bx * tx + by * ty, a2 = ax * ax + ay * ay, b2 = bx * bx + by * by;
        c.mn = 1 / (A.im + B.im + A.iI * (a2 - rn1 * rn1) + B.iI * (b2 - rn2 * rn2)); c.mt = 1 / (A.im + B.im + A.iI * (a2 - rt1 * rt1) + B.iI * (b2 - rt2 * rt2));
        c.bias = -K.BETA * inv * Math.min(0, c.sep + K.SLOP); c.ax = ax; c.ay = ay; c.bx = bx; c.by = by;
        const Px = c.Pn * c.nx + c.Pt * tx, Py = c.Pn * c.ny + c.Pt * ty;
        A.vx -= A.im * Px; A.vy -= A.im * Py; A.w -= A.iI * (ax * Py - ay * Px); B.vx += B.im * Px; B.vy += B.im * Py; B.w += B.iI * (bx * Py - by * Px); } }
    for (let it = 0; it < K.ITER; it++) {
      if (rOn) { const b = W.ball, vn = b.vx * rnx + b.vy * rny; let dP = -b.m * (vn + rb); const P0 = rp.P; rp.P = Math.min(P0 + dP, 0); dP = rp.P - P0; b.vx += dP * rnx * b.im; b.vy += dP * rny * b.im; }
      for (const ar of arb.values()) { const A = ar.A, B = ar.B;
        for (const c of ar.c) { const tx = c.ny, ty = -c.nx;
          let dvx = B.vx - B.w * c.by - A.vx + A.w * c.ay, dvy = B.vy + B.w * c.bx - A.vy - A.w * c.ax;
          let dP = c.mn * (-(dvx * c.nx + dvy * c.ny) + c.bias); const P0 = c.Pn; c.Pn = Math.max(P0 + dP, 0); dP = c.Pn - P0;
          let Px = dP * c.nx, Py = dP * c.ny;
          A.vx -= A.im * Px; A.vy -= A.im * Py; A.w -= A.iI * (c.ax * Py - c.ay * Px); B.vx += B.im * Px; B.vy += B.im * Py; B.w += B.iI * (c.bx * Py - c.by * Px);
          dvx = B.vx - B.w * c.by - A.vx + A.w * c.ay; dvy = B.vy + B.w * c.bx - A.vy - A.w * c.ax;
          let dT = c.mt * -(dvx * tx + dvy * ty); const mx = ar.f * c.Pn, T0 = c.Pt; c.Pt = clamp(T0 + dT, -mx, mx); dT = c.Pt - T0;
          Px = dT * tx; Py = dT * ty;
          A.vx -= A.im * Px; A.vy -= A.im * Py; A.w -= A.iI * (c.ax * Py - c.ay * Px); B.vx += B.im * Px; B.vy += B.im * Py; B.w += B.iI * (c.bx * Py - c.by * Px); } }
    }
    for (const b of bs) { b.x += b.vx * dt; b.y += b.vy * dt; b.a += b.w * dt; }
    if (W.ev.length < 40) for (const ar of arb.values()) if (ar.fresh) { let p = 0; for (const c of ar.c) p += c.Pn; if (p > 0.5) W.ev.push({ x: ar.c[0].px, y: ar.c[0].py, p, ball: ar.B.k === 1 }); }
    W.arb = arb; W.t += dt;
    if (W.ball && W.hitT === null) W.vMax = Math.max(W.vMax, Math.hypot(W.ball.vx, W.ball.vy));
  }
  // 1こま進めたあとの、ゲームの決まり。true＝ぜんぶ止まった
  function tick(W, dt) {
    for (const b of W.b) if (!b.down && (Math.hypot(b.x - b.x0, b.y - b.y0) > K.MOVE || Math.abs(b.a) > TILT)) b.down = true;
    const q = W.ball;
    if (q) { let out = W.t > 7 || (W.hitT !== null && W.t - W.hitT > 2.5);
      const sp = Math.hypot(q.vx, q.vy); W.slowT = sp < 0.2 && W.t > 0.3 ? W.slowT + dt : 0; if (W.slowT > 0.5) out = true;
      if (W.tool === 'pend') { if (!W.ret && q.vx < 0 && W.t > 0.15) W.ret = true; else if (W.ret && (q.x < W.rope.ax || q.vx > 0)) out = true; }
      if (out) { W.gone = { x: q.x, y: q.y, r: q.r, ax: W.rope ? W.rope.ax : q.x, pend: !!W.rope }; W.ball = null; W.rope = null; } }
    let still = !W.ball; if (still) for (const b of W.b) if (b.vx * b.vx + b.vy * b.vy > 0.012 || Math.abs(b.w) > 0.25) { still = false; break; }
    W.calm = still ? W.calm + dt : 0;
    return W.calm > 0.6 || W.t > K.TMAX;
  }
  function startPos(o) { if (o.tool === 'pend') { const th = Math.acos(clamp(1 - o.h / o.L, -1, 1)); return { x: o.x - o.L * Math.sin(th), y: K.AY - o.L * Math.cos(th), th }; } return { x: o.x, y: ballR(o.m) + o.h }; }
  function blocked(W, o) { const p = startPos(o), q = mkBall(p.x, p.y, o.m), t = []; for (const b of W.b) boxBall(b, q, t); return t.some(c => c.sep < -0.02); }
  function begin(W) { W.t = 0; W.hitV = null; W.hitT = null; W.vMax = 0; W.ret = false; W.calm = 0; W.slowT = 0; W.gone = null; W.moves++; for (const b of W.b) { b.vx = b.vy = b.w = 0; } W.arb = new Map(); }
  function launch(W, o) { begin(W); const p = startPos(o); W.ball = mkBall(p.x, p.y, o.m); W.tool = o.tool; W.m = o.m; W.h = o.h;
    if (o.tool === 'pend') { W.rope = { ax: o.x, ay: K.AY, L: o.L, P: 0 }; W.yref = K.AY - o.L; } else { W.rope = null; W.yref = W.ball.r; } }
  function hammer(W, b, dir, py) { begin(W); W.tool = 'hammer'; W.ball = null; W.rope = null; const J = dir * K.HAMMER; b.vx += J * b.im; b.w += b.iI * -(clamp(py - b.y, -b.rad, b.rad)) * J; }
  function runToSettle(W) { for (let i = 0, n = Math.ceil(K.TMAX / DT) + 10; i < n; i++) { step(W, DT); W.ev.length = 0; if (tick(W, DT)) break; } return W; }
  const remain = W => W.b.reduce((s, b) => s + (b.down ? 0 : 1), 0);

  // ---------- 状態 ----------
  const st = { mode: 'stage', stage: 0, tool: 'pend', m: K.M_DEF, h: K.H_DEF, L: K.L_DEF, x: K.X_DEF, dx: K.DX_DEF, dh: K.DH_DEF, phase: 'aim', W: null,
    slow: true, snd: false, btype: 'S', build: [], edit: false, best: {}, last: null, score: null, stars: 0, msg: '', lastDown: 0 };
  let cv = null; const VW = g, CW = 0, CH = 0;
  const cur = () => st.mode === 'stage' ? STAGES[st.stage].b : st.build;
  const opt = () => st.tool === 'drop' ? { tool: 'drop', m: st.m, h: st.dh, x: st.dx } : { tool: 'pend', m: st.m, h: st.h, L: st.L, x: st.x };
  function reload() { st.W = newWorld(cur()); st.phase = 'aim'; st.score = null; st.stars = 0; st.last = null; FX.length = 0; shake = 0; slowUntil = 0; }
  function setMode(m) { if (st.phase === 'run') finish(); st.mode = m; st.edit = m === 'build'; reload(); say(m === 'build' ? 'つみきを置いて、自分の街を作りましょう（' + K.BUILD_MAX + 'こまで）。' : ''); ui(); }
  function setStage(i) { if (st.phase === 'run') finish(); st.stage = clamp(i | 0, 0, STAGES.length - 1); st.mode = 'stage'; st.edit = false; reload(); say(''); ui(); }
  function setTool(t) { if (st.phase === 'run') return; st.tool = t; say(''); ui(); }
  function say(s) { st.msg = s; }

  // ---------- つくってこわす ----------
  function place(type, wx) {
    if (st.build.length >= K.BUILD_MAX) { say('つみきは' + K.BUILD_MAX + 'こまでです。'); return false; }
    const d = K.TYPES[type], w = Math.round(d[0] * 2 / U), h = Math.round(d[1] * 2 / U);
    const xl = clamp(Math.round((wx - d[0]) / U), Math.round(K.BX0 / U), Math.round(K.BX1 / U) - w); let y = 0;
    for (const q of st.build) { const e = K.TYPES[q[0]], w2 = Math.round(e[0] * 2 / U), h2 = Math.round(e[1] * 2 / U); if (xl < q[1] + w2 && q[1] < xl + w) y = Math.max(y, q[2] + h2); }
    if ((y + h) * U > K.BH + 1e-9) { say('これより高くは積めません（高さ' + K.BH + 'mまで）。'); return false; }
    st.build.push([type, xl, y]); st.W = newWorld(st.build); say('つみき ' + st.build.length + '／' + K.BUILD_MAX + 'こ。'); return true;
  }

  // ---------- えんしゅつ（ほこり・星・紙ふぶき・ゆれ・スロー） ----------
  const FX = []; let shake = 0, slowUntil = 0, AC = null, lastBeep = 0;
  const beep = (f, d, v) => VW.se?.(f, d, v), puff = (x, y, p, ball) => VW.fx?.('puff', x, y, p, ball), confetti = () => VW.fx?.('conf');
  function fxStep(dt) { for (let i = FX.length - 1; i >= 0; i--) { const f = FX[i]; f.t += dt; if (f.t > f.T) { FX.splice(i, 1); continue; } f.x += f.vx * dt; f.y += f.vy * dt; if (f.k === 0) { f.vx *= 0.96; f.vy *= 0.96; f.r += dt * 0.25; } else if (f.k === 1) f.vy -= 6 * dt; else if (f.k === 2) { f.vx += Math.sin(f.t * 3 + f.s) * dt; } }
    shake *= Math.pow(0.02, dt); if (shake < 0.002) shake = 0; }

  // ---------- 進行 ----------
  function fire() {
    if (st.phase === 'clear') { if (st.mode === 'stage' && st.stage < STAGES.length - 1) setStage(st.stage + 1); else { reload(); say(''); ui(); } return; }
    if (st.phase !== 'aim') return;
    if (st.edit) { if (!st.build.length) { say('まず、つみきを1こ以上置いてください。'); ui(); return; } st.edit = false; reload(); say('街ができました。道具をえらんで、こわしてみましょう。'); ui(); return; }
    if (st.tool === 'hammer') { say('ハンマーは、絵の中のつみきをタップしてたたきます。'); ui(); return; }
    const o = opt(); if (blocked(st.W, o)) { say('ボールがつみきに重なっています。場所や高さを変えてください。'); ui(); return; }
    st.lastDown = st.W.b.length - remain(st.W); launch(st.W, o); st.phase = 'run'; say(''); ui();
  }
  function hitAt(wx, wy) {
    let best = null, bd = 1e9;
    for (const b of st.W.b) { const c = Math.cos(b.a), s = Math.sin(b.a), dx = wx - b.x, dy = wy - b.y, lx = c * dx + s * dy, ly = -s * dx + c * dy;
      if (Math.abs(lx) <= b.hw + 0.14 && Math.abs(ly) <= b.hh + 0.14) { const d = dx * dx + dy * dy; if (d < bd) { bd = d; best = b; } } }
    if (!best) { say('つみきの上をタップしてください。'); ui(); return false; }
    const dir = wx <= best.x ? 1 : -1; st.lastDown = st.W.b.length - remain(st.W);
    hammer(st.W, best, dir, wy); st.phase = 'run'; VW.fx?.('ham', wx, wy, dir); puff(wx, wy, 2, false); beep(180, 0.12, 0.1); say(''); ui(); return true;
  }
  function settle() {
    const W = st.W, rem = remain(W), tot = W.b.length, got = tot - rem - st.lastDown;
    st.last = { tool: W.tool, got, vHit: W.hitV, vCalc: W.tool === 'hammer' ? null : speed(W.h), m: W.m, h: W.h };
    if (rem === 0) { st.phase = 'clear'; st.score = scoreOf(W.moves); st.stars = st.mode === 'stage' ? starsOf(W.moves, STAGES[st.stage].par) : 0;
      if (st.mode === 'stage') { const b = st.best[st.stage]; if (!b || st.score > b) st.best[st.stage] = st.score; }
      if (!RM) confetti(); beep(880, 0.25, 0.09); }
    else st.phase = 'aim';
    let s = '今回たおした数：' + got + 'こ。';
    if (W.tool !== 'hammer') s += W.hitV !== null ? '当たる直前の速さは ' + r1(W.hitV) + ' m/s でした（' + (W.tool === 'pend' ? 'いちばん下での計算は ' : '地面の高さでの計算は ') + r2(speed(W.h)) + ' m/s）。' : 'つみきに当たりませんでした。場所・高さ・ロープの長さを変えてみましょう。';
    if (rem === 0) s = '🎉 ぜんぶたおしました！ ' + W.moves + '回・' + st.score + '点' + (st.stars ? '（' + '★'.repeat(st.stars) + '）' : '') + '。' + s;
    say(s); ui();
  }
  function finish() { if (st.phase !== 'run') return; runToSettle(st.W); settle(); }

  // 絵は3Dの画面（view3d.js）がかく
  let cloudT = 0; const draw = () => { }, resize = () => { };

  // ---------- 画面の部品 ----------
  function rng(el, min, max, v) { el.min = min; el.max = max; el.value = v; }
  function ui() {
    const W = st.W, run = st.phase === 'run', pend = st.tool === 'pend', drop = st.tool === 'drop', ham = st.tool === 'hammer';
    $('mkMode0').classList.toggle('on', st.mode === 'stage'); $('mkMode1').classList.toggle('on', st.mode === 'build'); $('mkMode0').setAttribute('aria-pressed', st.mode === 'stage'); $('mkMode1').setAttribute('aria-pressed', st.mode === 'build');
    $('mkStages').hidden = st.mode !== 'stage'; $('mkBuild').hidden = st.mode !== 'build';
    for (const el of $('mkStages').querySelectorAll('button')) { const on = +el.dataset.i === st.stage; el.classList.toggle('on', on); el.setAttribute('aria-pressed', on); el.textContent = (+el.dataset.i + 1) + ' ' + STAGES[+el.dataset.i].name + (st.best[el.dataset.i] ? ' ✓' : ''); }
    for (const el of $('mkPal').querySelectorAll('button')) { el.classList.toggle('on', el.dataset.t === st.btype); el.disabled = !st.edit; }
    $('mkUndo').disabled = $('mkClear').disabled = !st.edit || !st.build.length; $('mkSample').disabled = !st.edit; $('mkEdit').hidden = st.edit; $('mkEdit').disabled = run;
    for (const el of $('mkTools').querySelectorAll('button')) { const on = el.dataset.t === st.tool; el.classList.toggle('on', on); el.setAttribute('aria-pressed', on); el.disabled = run; }
    const hm = hMax(st.L, st.x); if (st.h > hm) st.h = hm; if (st.h < K.H_MIN) st.h = K.H_MIN;
    $('lM').hidden = ham; $('lH').hidden = ham; $('lL').hidden = !pend; $('lX').hidden = ham;
    rng($('sM'), K.M_MIN, K.M_MAX, st.m); $('oM').textContent = st.m + ' kg';
    if (drop) { rng($('sH'), K.DH_MIN, K.DH_MAX, st.dh); $('oH').textContent = r1(st.dh) + ' m'; $('tH').textContent = '落とす高さ h'; rng($('sX'), K.DX_MIN, K.DX_MAX, st.dx); $('oX').textContent = r1(st.dx) + ' m'; $('tX').textContent = '落とす場所'; }
    else { rng($('sH'), K.H_MIN, hm, st.h); $('oH').textContent = r1(st.h) + ' m'; $('tH').textContent = '引く高さ h'; rng($('sX'), K.X_MIN, K.X_MAX, st.x); $('oX').textContent = r1(st.x) + ' m'; $('tX').textContent = 'クレーンの位置'; }
    rng($('sL'), K.L_MIN, K.L_MAX, st.L); $('oL').textContent = r1(st.L) + ' m';
    for (const id of ['sM', 'sH', 'sL', 'sX']) $(id).disabled = run;
    const o = opt();
    $('mkInfo').textContent = ham ? 'ハンマーの強さは、いつも同じです（設定）。下の柱をたたくと、上のつみきもいっしょにくずれます。1回たたくと、1回と数えます。'
      : '位置エネルギー m×g×h ＝ ' + o.m + '×' + G + '×' + r1(o.h) + ' ＝ ' + Math.round(energy(o.m, o.h)) + ' J　→　' + (pend ? 'いちばん下' : '地面の高さ') + 'での速さ √(2gh) ＝ ' + r2(speed(o.h)) + ' m/s（時速 約' + Math.round(speed(o.h) * 3.6) + ' km）。速さは、重さを変えても同じです。';
    const go = $('mkGo'); go.disabled = run;
    go.textContent = st.phase === 'clear' ? (st.mode === 'stage' && st.stage < STAGES.length - 1 ? '▶ つぎのステージへ' : '↺ もう一度あそぶ') : st.edit ? '▶ この街をこわす' : ham ? '🔨 つみきをタップ' : pend ? '▶ はなす（鉄球をふる）' : '▶ はなす（ボールを落とす）';
    $('mkSlow').textContent = st.slow ? '🐢 スロー：オン' : '🐢 スロー：オフ'; $('mkSlow').setAttribute('aria-pressed', st.slow);
    const rem = remain(W), tot = W.b.length;
    $('rRemain').textContent = tot ? rem + '／' + tot : '–'; $('rMoves').textContent = W.moves + '回'; $('rScore').textContent = st.score !== null ? st.score + '点' : '–';
    $('rStar').textContent = st.stars ? '★'.repeat(st.stars) + '☆'.repeat(3 - st.stars) : st.mode === 'stage' ? STAGES[st.stage].par + '回で★3' : '–'; $('rStar').style.fontSize = st.stars ? '' : '12px'; $('rStar').style.lineHeight = st.stars ? '' : '2';
    $('mkStat').textContent = st.msg || (run ? 'くずれています…（止まるまで、少し待ってください）' : st.edit ? 'つみきを置いて、自分の街を作りましょう（' + K.BUILD_MAX + 'こまで）。'
      : 'だれもいない、つみきの街です。のこり ' + rem + 'こ。' + (ham ? 'たたきたいつみきを、タップしてください。' : '「はなす」をおすと、ボールが動きます。'));
  }
  function buildStages() { STAGES.forEach((s, i) => { const b = document.createElement('button'); b.type = 'button'; b.dataset.i = i; b.addEventListener('click', () => setStage(i)); $('mkStages').appendChild(b); }); }

  // ---------- 入力 ----------
  const wpos = e => VW.wp(e);
  function nearBall(p) { if (st.phase !== 'aim' || st.edit || st.tool === 'hammer') return false; const o = opt(), s = startPos(o); return Math.hypot(p.x - s.x, p.y - s.y) < ballR(o.m) + Math.max(0.45, 22 / VW.pxm()); }
  let drag = false;
  function dragTo(p) {
    if (st.tool === 'pend') { const th = clamp(Math.atan2(st.x - p.x, K.AY - p.y), 0, Math.PI / 2); st.h = clamp(Math.round(st.L * (1 - Math.cos(th)) * 10) / 10, K.H_MIN, hMax(st.L, st.x)); }
    else { st.dx = clamp(Math.round(p.x * 10) / 10, K.DX_MIN, K.DX_MAX); st.dh = clamp(Math.round((p.y - ballR(st.m)) * 10) / 10, K.DH_MIN, K.DH_MAX); }
    ui();
  }
  const bindIn = c => { cv = c;
  cv.addEventListener('touchstart', e => { const t = e.touches[0]; if (VW.auto?.()) return; if (t && nearBall(wpos(t))) e.preventDefault(); }, { passive: false });
  cv.addEventListener('pointerdown', e => { if (VW.auto?.()) return; const p = wpos(e);
    if (st.phase !== 'aim') return;
    if (st.edit) { place(st.btype, p.x); ui(); return; }
    if (st.tool === 'hammer') { hitAt(p.x, p.y); return; }
    if (nearBall(p)) { drag = true; try { cv.setPointerCapture(e.pointerId); } catch (err) {} e.preventDefault(); } });
  cv.addEventListener('pointermove', e => { if (drag) dragTo(wpos(e)); });
  const endDrag = () => { drag = false; }; cv.addEventListener('pointerup', endDrag); cv.addEventListener('pointercancel', endDrag); };
  $('mkMode0').addEventListener('click', () => setMode('stage')); $('mkMode1').addEventListener('click', () => setMode('build'));
  for (const el of $('mkTools').querySelectorAll('button')) el.addEventListener('click', () => setTool(el.dataset.t));
  for (const el of $('mkPal').querySelectorAll('button')) el.addEventListener('click', () => { st.btype = el.dataset.t; ui(); });
  $('sM').addEventListener('input', e => { st.m = +e.target.value; ui(); });
  $('sH').addEventListener('input', e => { if (st.tool === 'drop') st.dh = +e.target.value; else st.h = +e.target.value; ui(); });
  $('sL').addEventListener('input', e => { st.L = +e.target.value; ui(); });
  $('sX').addEventListener('input', e => { if (st.tool === 'drop') st.dx = +e.target.value; else st.x = +e.target.value; ui(); });
  $('mkGo').addEventListener('click', fire);
  $('mkReset').addEventListener('click', () => { reload(); if (st.mode === 'build' && !st.build.length) st.edit = true; say('はじめの形にもどしました。'); ui(); });
  $('mkSlow').addEventListener('click', () => { st.slow = !st.slow; ui(); });
  $('mkUndo').addEventListener('click', () => { st.build.pop(); st.W = newWorld(st.build); say('1つもどしました。'); ui(); });
  $('mkClear').addEventListener('click', () => { st.build = []; st.W = newWorld(st.build); say('ぜんぶ消しました。'); ui(); });
  $('mkSample').addEventListener('click', () => { st.build = SAMPLE.map(q => q.slice()); st.W = newWorld(st.build); say('おてほんを置きました。つみきを足したり、もどしたりできます。'); ui(); });
  $('mkEdit').addEventListener('click', () => { if (st.phase === 'run') return; st.edit = true; reload(); say('街をつくり直せます。'); ui(); });

  // ---------- シェア ----------
  const shareText = () => { const nm = st.mode === 'stage' ? 'ステージ「' + STAGES[st.stage].name + '」' : '自分で作った街'; return st.phase === 'clear' ? 'つみきの街の' + nm + 'を、' + st.W.moves + '回でぜんぶたおした！（' + st.score + '点）｜つみきの街をこわせ' : 'だれもいない、つみきの街を、鉄球のふりこでくずす物理ゲーム。速さは v=√(2gh)｜つみきの街をこわせ'; };
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }

  // ---------- ループ ----------
  let last = 0, acc = 0, raf = 0;
  function frame(ts) {
    const real = Math.min(0.05, (ts - last) / 1000 || 0); last = ts; if (!RM) cloudT += real;
    if (st.phase === 'run') { const W = st.W, sc = performance.now() < slowUntil ? 0.22 : 1; acc += real * sc; let done = false, hadHit = W.hitT !== null;
      while (acc >= DT && !done) { acc -= DT; step(W, DT); done = tick(W, DT); }
      for (const e of W.ev) { puff(e.x, e.y, e.p, e.ball); if (!RM) shake = Math.min(0.16, shake + e.p * (e.ball ? 0.006 : 0.0015)); beep(e.ball ? 110 : 160 + Math.random() * 80, 0.09, Math.min(0.12, 0.02 + e.p * 0.01)); } W.ev.length = 0;
      if (!hadHit && W.hitT !== null && st.slow && !RM && W.hitV > 2) slowUntil = performance.now() + 800;
      if (W.gone && W.gone.a === undefined) W.gone.a = 1;
      $('rRemain').textContent = remain(W) + '／' + W.b.length;
      if (done) { acc = 0; settle(); } }
    const gn = st.W.gone; if (gn && gn.a > 0) { gn.a = Math.max(0, gn.a - real * 2.5); gn.y += real * 3; }
    fxStep(real); draw(); raf = requestAnimationFrame(frame);
  }
  Object.assign(VW, { K, STAGES, SAMPLE, st, opt, startPos, ballR, speed, energy, remain, hMax, setStage, setMode, setTool, fire, finish, reload, ui, say, hitAt, place, shareText, bindIn, newWorld, blocked });
  const RO = { RM: () => RM, slowing: () => st.phase === 'run' && performance.now() < slowUntil, shake: () => shake, drag: () => drag }; for (const k in RO) Object.defineProperty(VW, k, { get: RO[k] });
  buildStages(); reload(); resize(); ui(); draw();
  window.addEventListener('resize', () => { resize(); draw(); });
  document.addEventListener('visibilitychange', () => { if (document.hidden) { cancelAnimationFrame(raf); raf = 0; } else if (!raf) { last = performance.now(); raf = requestAnimationFrame(frame); } });
  raf = requestAnimationFrame(frame);

  // ---------- テスト用 ----------
  window.__t = {
    K, STAGES, speed, energy, ballR, scoreOf, starsOf, hMax,
    // 1回ふって（または落として）、止まるまで計算する。画面の街は変えない。o: {stage, blocks, tool, m, h, L, x}
    swing(o) { o = Object.assign({ tool: 'pend', m: st.m, h: st.h, L: st.L, x: st.x }, o || {}); if (o.tool === 'drop' && (!('x' in (arguments[0] || {})))) o.x = st.dx;
      const W = newWorld(o.blocks || STAGES[o.stage === undefined ? st.stage : o.stage].b); if (blocked(W, o)) return { error: 'blocked' }; launch(W, o); runToSettle(W);
      return { total: W.b.length, remain: remain(W), down: W.b.length - remain(W), vHit: W.hitV, vMax: W.vMax, vTheory: speed(o.h), t: +W.t.toFixed(2) }; },
    // つみきなしで、ふりこをいちばん下まで動かして、速さをたしかめる
    pendulum(o) { o = Object.assign({ tool: 'pend', m: 8, h: 2, L: 4.5, x: 4.2 }, o || {}); const W = newWorld([]); launch(W, o); let v = 0; for (let i = 0; i < 2000 && W.ball.x < o.x; i++) { step(W, DT); v = Math.hypot(W.ball.vx, W.ball.vy); }
      return { vSim: v, vTheory: speed(o.h), err: v / speed(o.h) - 1 }; },
    // 何もしないで置いておいたとき、自分でくずれないか
    rest(o) { const W = newWorld((o && o.blocks) || STAGES[(o && o.stage) || 0].b); for (let i = 0; i < 600; i++) { step(W, DT); tick(W, DT); } return { down: W.b.length - remain(W), maxMove: Math.max(...W.b.map(b => Math.hypot(b.x - b.x0, b.y - b.y0))) }; },
    set(o) { if (st.phase === 'run') finish(); for (const k of ['m', 'h', 'L', 'x', 'dx', 'dh', 'slow']) if (k in o) st[k] = o[k]; if (o.tool) st.tool = o.tool; ui(); return this.s; },
    stage(i) { setStage(i); return this.s; }, mode(m) { setMode(m); return this.s; },
    fire() { fire(); return this.s; }, finish() { finish(); return this.s; }, reset() { $('mkReset').click(); return this.s; },
    hammer(i, dir) { if (st.phase !== 'aim' || st.edit) return null; const b = st.W.b[i]; return hitAt(b.x + (dir < 0 ? 0.05 : -0.05), b.y); },
    place(type, x) { const ok = st.edit && place(type, x); ui(); return ok; },
    get s() { const W = st.W; return { mode: st.mode, stage: st.stage, tool: st.tool, phase: st.phase, edit: st.edit, m: st.m, h: st.h, L: st.L, x: st.x, dx: st.dx, dh: st.dh, total: W.b.length, remain: remain(W), moves: W.moves, score: st.score, stars: st.stars, build: st.build.length, fx: FX.length, msg: $('mkStat').textContent, info: $('mkInfo').textContent, go: $('mkGo').textContent, share: shareText(), CW: Math.round(CW), CH: Math.round(CH), running: !!raf, reducedMotion: RM }; },
  };
})();
