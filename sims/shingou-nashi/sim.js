// 信号が無くなったら：交差点の交通の計算（絵とは別。1台ずつ、前の車・信号・ゆずりあいを見て走る）
// 座標：交差点のまん中が原点。x=東 z=南。車は左側通行。片側2車線＋右折専用の車線
export const LANE = [1.5, 4.6, 7.8], HALF = 9.8, XW = [12, 16], STOP = 17.6, APP = 150, OUT = 120, S0 = APP - STOP;
export const TYPES = [{ n: 'kei', L: 3.4, W: 1.48 }, { n: 'sedan', L: 4.6, W: 1.78 }, { n: 'hatch', L: 4.0, W: 1.7 }, { n: 'suv', L: 4.55, W: 1.84 }, { n: 'van', L: 4.7, W: 1.72 }, { n: 'truck', L: 6.4, W: 2.1 }, { n: 'bus', L: 10.4, W: 2.45 }];
// 進む向き f と、左の向き l（k=0 南から北へ, 1 西から東へ, 2 北から南へ, 3 東から西へ）
export const DIR = [[0, -1], [1, 0], [0, 1], [-1, 0]], LEFT = [[-1, 0], [0, -1], [1, 0], [0, 1]];
const V0 = 13.9, clamp = (x, a, b) => Math.max(a, Math.min(b, x));
export const rnd = s => () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
// ── 通り道：腕4本 × [左折(外), 直進(外), 直進(中), 右折(右折車線)]
class Path {
  constructor(k, m) {
    this.k = k; this.m = m; this.lane = m < 2 ? 2 : m === 2 ? 1 : 0; const E = m === 3 ? LANE[1] : LANE[2]; this.E = E; const v = LANE[this.lane], f = DIR[k], l = LEFT[k]; this.f = f; this.l = l; this.v = v; this.xk = m === 0 ? (k + 3) % 4 : m === 3 ? (k + 1) % 4 : k;   // xk=出ていく向き
    if (m === 0) { this.r = 5.6; this.a0 = APP - E - this.r; } else if (m === 3) { this.r = 13.3; this.a0 = APP + E - this.r; } else { this.r = 0; this.a0 = 1e9; } this.arc = this.r * Math.PI / 2; const e1 = m === 0 ? this.v + this.r : this.r - this.v; this.len = this.r ? this.a0 + this.arc + OUT - e1 : APP + OUT;
    this.vb = m === 0 ? 5.2 : m === 3 ? 7 : 12.5;   // 交差点の中の速さ
    this.outW0 = this.r ? this.a0 + this.arc + XW[0] - e1 : APP + XW[0]; this.outW1 = this.outW0 + XW[1] - XW[0]; this.exit = this.xk * 3 + (m === 2 || m === 3 ? 1 : 2);
  }
  // s での位置 [u=前, v=左] → [x,z,向き(角)]
  at(s, o = []) {
    let u, v, a = 0; if (s <= this.a0) { u = s - APP; v = this.v; } else { const q = Math.min(1, (s - this.a0) / this.arc), t = q * Math.PI / 2, e = Math.max(0, s - this.a0 - this.arc); if (this.m === 0) { u = this.a0 - APP + this.r * Math.sin(t); v = this.v + this.r * (1 - Math.cos(t)) + e; a = t; } else { u = this.a0 - APP + this.r * Math.sin(t); v = this.v - this.r * (1 - Math.cos(t)) - e; a = -t; } }
    o[0] = this.f[0] * u + this.l[0] * v; o[1] = this.f[1] * u + this.l[1] * v; o[2] = Math.atan2(this.f[0], this.f[1]) + a; return o;
  }
}
export const PATHS = []; for (let k = 0; k < 4; k++) for (let m = 0; m < 4; m++) PATHS.push(new Path(k, m)); PATHS.forEach((p, i) => p.i = i);
// ぶつかる区間（中心どうしが 2.3m より近い）
export const CONF = PATHS.map(() => PATHS.map(() => null));
{ const S = PATHS.map(p => { const r = []; for (let s = S0; s < p.outW1 + 3; s += .4) r.push([s, ...p.at(s)]); return r; }); for (let i = 0; i < 16; i++) for (let j = 0; j < 16; j++) { const a = PATHS[i], b = PATHS[j]; if (a.k === b.k) continue; let x0 = 1e9, x1 = -1; for (const p of S[i]) for (const q of S[j]) { const dx = p[1] - q[1], dz = p[2] - q[2]; if (dx * dx + dz * dz < 5.3) { x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); break; } } if (x1 > 0) CONF[i][j] = [x0, a.exit === b.exit ? Math.min(x1, x0 + 9) : x1]; } }
// 右折車が交差点の中で待つ場所（向かいの直進車のじゃまにならない所）
PATHS.forEach(p => { if (p.m === 3) { const q = PATHS[((p.k + 2) % 4) * 4 + 2]; p.w = CONF[p.i][q.i][0] - 1.4; } });
// 横断歩道 w=腕（w=0 は南がわの道路をわたる…k=0 の車の入口）。入口 = k、出口 = (xk+2)%4
export const wIn = p => p.k, wOut = p => (p.xk + 2) % 4;
const IDM = { a: 1.7, b: 2.4, T: 1.15, s0: 2 };
export class Traffic {
  // mode: signal 信号あり / none 信号なし / police 手信号 / slot 話しあう車
  constructor({ mode = 'signal', cars = 1200, peds = 300, seed = 5 } = {}) { this.r = rnd(seed); this.t = 0; this.cars = []; this.id = 0; this.flow = cars; this.pedFlow = peds; this.done = []; this.next = PATHS.map(() => 1e9); this.lanesQ = Array.from({ length: 12 }, () => []); this.walk = Array.from({ length: 4 }, () => ({ wait: [], on: [], open: false, tOpen: -99, tReq: -1, rs: null })); this.pid = 0; this.miai = 0; this.ev = []; this.out = 0; this.nextCar = Array.from({ length: 4 }, () => this.r() * 5); this.nextPed = Array.from({ length: 4 }, () => this.r() * 12); this.setMode(mode, true); }
  setMode(m, first) { this.mode = m; this.ph = 0; this.tp = this.t; this.sub = 0; this.dark = m === 'none' || m === 'slot'; for (const c of this.cars) { c.rs = null; c.arr = -1; if (c.s < S0 - 1) c.go = false; } for (const w of this.walk) { w.rs = null; if (!w.on.length) w.open = false; } if (!first) { this.done = []; this.miai = 0; } this.t0 = this.t; }
  // 信号の色：向きの組 0=南北 1=東西 → 'g','y','r' と右折の矢印
  sig(g) { const T = this.t - this.tp; if (this.mode === 'signal') { const C = [30, 3, 7, 2, 2], A = this.ph === g; if (!A) return { c: 'r', arr: 0, ped: 'r' }; let s = 0, i = 0; while (i < 5 && T >= s + C[i]) s += C[i++]; return { c: 'gyrrr'[i] || 'r', arr: i === 2 ? 1 : 0, ay: i === 3 ? 1 : 0, ped: i === 0 ? (T < C[0] - 13 ? 'g' : T < C[0] - 4 ? 'f' : 'r') : 'r' }; } if (this.mode === 'police') { const A = this.ph === g; return { c: A && this.sub === 0 ? 'g' : A && this.sub === 1 ? 'y' : 'r', arr: A && this.sub === 1 && T > 1 && T < 3.6 ? 1 : 0, ped: A && this.sub === 0 && T < 12 ? 'g' : 'r' }; } return { c: 'o', arr: 0, ped: 'o' }; }
  phase(dt) {
    const T = this.t - this.tp; if (this.mode === 'signal') { if (T >= 44) { this.ph ^= 1; this.tp = this.t; } } else if (this.mode === 'police') {
      if (this.sub === 0) { let need = 0, other = 0; for (const c of this.cars) { const d = S0 - c.s; if (c.p.k % 2 === this.ph) { if (d > 0 && d < 42 && !c.go) need++; } else if (d > 0 && d < 90) other++; } if ((T > 20 && need === 0 && other > 0) || (T > 50 && other > 0)) { this.sub = 1; this.tp = this.t; this.ev.push(['turn', this.ph ^ 1]); } } else if (T > 7) { this.ph ^= 1; this.sub = 0; this.tp = this.t; }
    }
  }
  spawn() {
    const per = this.flow / 4 / 3600; for (let k = 0; k < 4; k++) {
      while (this.t > this.nextCar[k]) { this.nextCar[k] += per > 0 ? -Math.log(1 - this.r() * .9999) / per * .8 + .2 / per : 1e9; const x = this.r(), m = x < .13 ? 3 : x < .28 ? 0 : 1, L = this.lanesQ, n = q => L[q].length * 8 + this.cars.reduce((a, c) => a + (c.q === q && c.s < S0 ? 1 : 0), 0), mm = m === 1 && n(k * 3 + 1) + this.r() < n(k * 3 + 2) + this.r() ? 2 : m, y = this.r(), big = mm === 1 || mm === 2, ty = y < .27 ? 0 : y < .47 ? 1 : y < .68 ? 2 : y < .83 ? 3 : y < .93 || !big ? 4 : y < .975 ? 5 : 6, p = PATHS[k * 4 + mm]; if (L[k * 3 + p.lane].length < 40) L[k * 3 + p.lane].push({ p, ty, t: this.t }); else this.lost = (this.lost || 0) + 1; }
      if (per <= 0) this.nextCar[k] = this.t + 1; if (this.nextCar[k] > this.t + 200) this.nextCar[k] = this.t + this.r() * 10; }
    for (let q = 0; q < 12; q++) { const Q = this.lanesQ[q]; if (!Q.length) continue; const n = Q[0], L = TYPES[n.ty].L; let last = null; for (const c of this.cars) if (c.q === q && c.s < 60 && (!last || c.s < last.s)) last = c; const room = last ? last.s - last.L : 1e9; if (room < 6 + L * .2) continue; Q.shift(); const v = last ? Math.min(V0, Math.max(0, (room - 5) / 1.3), last.v + 3) : V0; this.cars.push({ id: ++this.id, p: n.p, q, s: 0, v, a: 0, L, W: TYPES[n.ty].W, ty: n.ty, t: n.t, go: false, arr: -1, look: .7 + this.r() * .9, wait: 0, vf: .92 + this.r() * .14, hue: this.r(), seed: this.r(), goR: false, rs: null, blink: n.p.m === 0 ? -1 : n.p.m === 3 ? 1 : 0, flash: 0, brake: 0 }); }
    const pp = this.pedFlow / 4 / 3600; for (let w = 0; w < 4; w++) while (this.t > this.nextPed[w]) { this.nextPed[w] += pp > 0 ? -Math.log(1 - this.r() * .9999) / pp : 1e9; if (pp <= 0) { this.nextPed[w] = this.t + 2; break; } const side = this.r() < .5 ? 1 : -1, W = this.walk[w]; if (W.wait.length < 26) W.wait.push({ id: ++this.pid, w, side, x: -12, off: (this.r() - .5) * 3, v: 1.15 + this.r() * .4, t: this.t, seed: this.r() }); if (this.nextPed[w] > this.t + 400) this.nextPed[w] = this.t + this.r() * 20; }
  }
  // 横断歩道に人がいる（または出てくる）か。near=その車から見た近い側だけ
  busy(w) { return this.walk[w].on.length > 0; }
  peds(dt) {
    for (let w = 0; w < 4; w++) {
      const W = this.walk[w], sg = this.sig((w + 1) % 2); let open = false;   // 腕 w の道をわたる人は、もう一方の道と同じ向きに歩く
      if (this.mode === 'signal' || this.mode === 'police') open = sg.ped === 'g';
      else if (this.mode === 'none') { if (W.open) { if (this.t - W.tOpen > 3.5) W.open = false; } else if (W.wait.length && !W.on.length && this.t - W.tOpen > 12 && this.t - W.wait[0].t > 1.5) { if (!this.cars.some(c => c.s > S0 - 1.5 && c.go && ((wIn(c.p) === w && c.s - c.L < APP - XW[0] + .5) || (wOut(c.p) === w && c.s < c.p.outW1 + c.L)))) { W.open = true; W.tOpen = this.t; } } open = W.open; }
      else { if (!W.rs && W.wait.length && !W.on.length && this.t - W.wait[0].t > .5) W.rs = this.bookWalk(w); if (W.rs && this.t >= W.rs[0]) { open = this.t < W.rs[0] + 1.6; if (this.t > W.rs[1]) W.rs = null; } }
      if (open && W.wait.length) { W.on.push(...W.wait); W.wait = []; } for (const p of W.on) p.x += p.v * (sg.ped === 'f' || (this.mode === 'signal' && sg.ped === 'r') ? 1.35 : 1) * dt; if (W.on.some(p => p.x > 11)) { for (const p of W.on) if (p.x > 11) this.ev.push(['walked', p]); W.on = W.on.filter(p => p.x <= 11); }
    }
  }
  bookWalk(w) { const D = 18; for (let t = this.t + 3; t < this.t + 90; t += .5) { let ok = true; for (const c of this.cars) { if (!c.rs) continue; for (const [a, b] of this.zoneW(c.p, w)) { const x = c.rs.t + (a - S0) / c.p.vb - .5, y = c.rs.t + (b + c.L - S0) / c.p.vb + .4; if (x < t + D && y > t) { ok = false; break; } } if (!ok) break; } if (ok) return [t, t + D]; } return null; }
  zoneW(p, w) { const r = []; if (wIn(p) === w) r.push([APP - XW[1], APP - XW[0]]); if (wOut(p) === w) r.push([p.outW0, p.outW1]); return r; }
  // 話しあう車：交差点に入る時こくを予約する
  book(c) {
    const p = c.p, d = S0 - c.s; let lead = null; for (const o of this.cars) if (o.q === c.q && o.s > c.s && o.rs && (!lead || o.rs.t > lead.rs.t)) lead = o; const v = Math.max(c.v, 4); let t = this.t + d / Math.max(V0 * .92, p.vb) + Math.max(0, (V0 * .9 - v) / 4) + (p.vb < 8 ? .9 : 0); if (lead) t = Math.max(t, lead.rs.t + (lead.L + 3.5) / Math.min(lead.p.vb, 9) + (lead.p.vb < 8 && p.vb > 8 ? 1.5 : .3)); const L = this.cars.filter(o => o !== c && o.rs && CONF[p.i][o.p.i] && o.rs.t > this.t - 12); t = Math.max(t, this.t + .2);
    for (let n = 0; n < 900; n++, t += .1) { let ok = true; for (const o of L) { const A = CONF[p.i][o.p.i], B = CONF[o.p.i][p.i], a0 = t + (A[0] - S0) / p.vb - .3, a1 = t + (A[1] + c.L - S0) / p.vb + .3, b0 = o.rs.t + (B[0] - S0) / o.p.vb, b1 = o.rs.t + (B[1] + o.L - S0) / o.p.vb; if (a0 < b1 && a1 > b0) { ok = false; break; } } if (ok) for (let w = 0; w < 4 && ok; w++) { const R = this.walk[w].rs; if (R) for (const [a, b] of this.zoneW(p, w)) { if (t + (a - S0) / p.vb < R[1] && t + (b + c.L - S0) / p.vb > R[0] - .4) ok = false; } } if (ok) { c.rs = { t }; return; } }
  }
  step(dt) {
    this.t += dt; this.spawn(); this.phase(dt); this.peds(dt); const C = this.cars, mode = this.mode; C.sort((a, b) => b.s - a.s);
    if (mode === 'none') this.yieldRule(); const Q = Array.from({ length: 12 }, () => []), IN = []; for (const c of C) { c.qi = Q[c.q].length; Q[c.q].push(c); if (c.s > S0) IN.push(c); }
    for (let i = 0; i < C.length; i++) {
      const c = C[i], p = c.p, d = S0 - c.s; let v0 = V0 * c.vf, T = IDM.T, acc; if (p.r) { const dA = p.a0 - c.s; if (c.s < p.a0 + p.arc) v0 = Math.min(v0, Math.sqrt(p.vb * p.vb + 2 * 1.6 * Math.max(0, dA))); }
      if (mode === 'slot' && !c.rs && d > 0 && d < 118) this.book(c);
      let gap = 1e9, lv = 0; const near = (o, g) => { if (g < gap) { gap = g; lv = o.v; } }; for (let j = c.qi - 1, n = 0; j >= 0 && n < 4; j--, n++) { const o = Q[c.q][j]; if (o.p === p || o.s - o.L < Math.min(o.p.a0, p.a0) + 5) { near(o, o.s - o.L - c.s); if (o.p === p) break; } } if (c.s > S0) for (const o of IN) { if (o === c || o.q === c.q) continue; let g = 1e9; if (o.p.exit === p.exit) { const e = (p.len - c.s) - (o.p.len - o.s); if (e > 0 && o.s > CONF[o.p.i][p.i]?.[0]) g = e - o.L; } if (g < gap) { gap = g; lv = o.v; } }
      const idm = (g, v, TT = T, s0 = IDM.s0) => { const s = s0 + Math.max(0, c.v * TT + c.v * (c.v - v) / (2 * Math.sqrt(IDM.a * IDM.b))); return IDM.a * (1 - Math.pow(c.v / Math.max(v0, .1), 4) - (s / Math.max(g, .15)) ** 2); };
      if (mode === 'slot' && c.rs && d > 0) { const tau = c.rs.t - this.t, vb = p.vb, a = 2; let x; const D = tau * tau - 2 * (vb * tau - d) / a; if (tau < .05) x = 0; else x = D < 0 ? vb : a * (tau - Math.sqrt(D)); const v1 = clamp(vb - x, 0, 15.5); acc = clamp((v1 - c.v) / .35, -4.2, 2.6); acc = Math.min(acc, idm(gap, lv, .35, 1.2)); if (gap > 9) acc = clamp((v1 - c.v) / .35, -4.2, 2.6); }
      else if (mode === 'slot' && c.rs) { v0 = c.s > p.outW0 - 6 || !p.r ? V0 : p.vb; acc = Math.min(clamp((v0 - c.v) / .5, -3, 2), gap < 7 ? idm(gap, lv, .35, 1.2) : 9); }
      else {
        acc = idm(gap, lv); let st = 1e9; const G = this.sig(p.k % 2);
        if (d > -.5 && !c.go) {
          if (mode === 'signal' || mode === 'police') { const need = c.v * c.v / (2 * 3); const ok = G.c === 'g' || (G.c === 'y' && d < need) || (p.m === 3 && G.arr); if (ok && d < 3) c.go = true; else if (!ok && d > -.5) st = d; if (ok && G.c === 'y' && d < need) c.go = true; }
          else if (mode === 'none') { v0 = Math.min(v0, Math.sqrt(2.8 * 2.8 + 2 * 1.5 * Math.max(0, d - 2))); acc = Math.min(acc, idm(gap, lv)); if (!c.ok) st = d; else if (d < 1) c.go = true; } else st = d;
        }
        if (mode === 'none' && c.go && c.s < S0 + 14) v0 = Math.min(v0, 7);
        // 右折は、向かいから来る直進・左折を待つ
        if (p.m === 3 && c.go && !c.goR && mode !== 'none') { const w = p.w; if (c.s < w + 2) { let clear = true; const op = (p.k + 2) % 4, f = this.sig(p.k % 2); for (const o of C) { if (o.p.k !== op || o.p.m === 3 || o.s < S0 - 100) continue; const B = CONF[o.p.i][p.i]; if (!B) continue; if (o.s - o.L > B[1]) continue; const stopd = !o.go && f.c !== 'g' && (o.v < 1.5 || S0 - o.s > o.v * o.v / 6 + 1.5); if (stopd) continue; const tt = (B[0] - o.s) / Math.max(o.v, 3); const D = CONF[p.i][o.p.i][1] + c.L - c.s, me = (-c.v + Math.sqrt(c.v * c.v + 2 * 1.45 * D)) / 1.45; if (tt < Math.min(me, D / 4.6 + 1.6) + .7) { clear = false; break; } } if (this.busy(wOut(p)) && f.c === 'g') clear = false; if (clear && w - c.s < 8) c.goR = true; if (!c.goR) st = Math.min(st, Math.max(.02, w - c.s)); } }
        if (c.go && p.m !== 3 && c.s < APP + 6) for (const o of IN) if (o.v < 2.5 && o.goR) { const A = CONF[p.i][o.p.i], B = CONF[o.p.i][p.i]; if (A && o.s > B[0] && o.s - o.L < B[1] && A[0] > c.s) st = Math.min(st, A[0] - .8 - c.s); }
        // 曲がった先の横断歩道
        if (c.s > S0 && c.s < p.outW0 && p.r) { if (this.busy(wOut(p))) st = Math.min(st, p.outW0 - .8 - c.s); } else if (mode === 'none' && c.go && c.s < p.outW0 && this.busy(wOut(p))) st = Math.min(st, p.outW0 - .8 - c.s); if (c.s < S0 && this.walk[p.k].on.length && d > -.5) st = Math.min(st, Math.max(d, .3));
        if (st < 1e8) acc = Math.min(acc, idm(st + 1.4, 0, .9, 1.4));
      }
      c.na = clamp(acc, -7.5, 2.6);
    }
    for (const c of C) { c.a = c.na; c.v = Math.max(0, c.v + c.a * dt); if (c.v < .03 && c.a < .2) c.v = 0; c.s += c.v * dt; if (c.v < 1.2 && c.s < S0 + 20) c.wait += dt; c.brake += ((c.a < -.5 || c.v < .3 ? 1 : 0) - c.brake) * Math.min(1, dt * 9); if (c.flash > 0) c.flash -= dt; }
    if (C.length && C[0].s > 200) this.cars = C.filter(c => { if (c.s < c.p.len) return true; this.out++; const free = c.p.len / V0 + (c.p.r ? 5 : 0); this.done.push([this.t, Math.max(0, this.t - c.t - free), c.p.k]); return false; }); while (this.done.length && this.done[0][0] < this.t - 180) this.done.shift();
  }
  // 信号なし：線の手前で見て、先に着いた順。同時なら左がわの車が先（道路交通法36条1項）。横断する人がいれば待つ
  yieldRule() {
    const F = [], A = []; for (const c of this.cars) { if (c.go || c.ok) { if (c.s - c.L < c.p.outW1) A.push(c); } } for (let q = 0; q < 12; q++) { let b = null; for (const c of this.cars) if (c.q === q && !c.go && !c.ok && c.s < S0 + .6 && (!b || c.s > b.s)) b = c; if (b) { b.d = S0 - b.s; F.push(b); } }
    for (const c of F) { if (c.d < 2.6 && c.v < 1.4 && c.arr < 0) { c.arr = this.t; for (const o of F) if (o !== c && o.arr > 0 && this.t - o.arr < 1.1 && CONF[c.p.i][o.p.i] && !o.mi && !c.mi) { c.mi = o.mi = 1; c.look += .9; o.look += .9; const y = this.left(c, o) ? c : o; y.flash = 1.1; this.miai++; this.ev.push(['miai', y, y === c ? o : c]); } } }
    F.sort((a, b) => (a.arr < 0 ? 1e9 : a.arr) - (b.arr < 0 ? 1e9 : b.arr));
    for (const c of F) {
      if (this.busy(wIn(c.p)) || this.walk[wIn(c.p)].open) continue; const W = this.walk[wIn(c.p)]; if (W.wait.length && this.t - W.wait[0].t > 1.5 && this.t - W.tOpen > 12 && c.arr > 0 && this.t - c.arr < 6) continue; if (this.busy(wOut(c.p)) && c.p.r) continue; let ok = true;
      for (const o of A) { const B = CONF[o.p.i][c.p.i]; if (B && o.s - o.L < B[1]) { ok = false; break; } } if (!ok) continue;
      if (c.arr < 0) { if (c.d > 9) continue; for (const o of F) if (o !== c && CONF[c.p.i][o.p.i] && (o.arr > 0 || o.d < 26)) { ok = false; break; } if (!ok) continue; for (const o of A) if (CONF[o.p.i][c.p.i]) ok = false; if (!ok) continue; c.ok = true; A.push(c); continue; }   // だれもいなければ、ゆっくりそのまま
      if (this.t - c.arr < c.look) continue; for (const o of F) { if (o === c || o.arr < 0 || !CONF[c.p.i][o.p.i]) continue; if (this.busy(wIn(o.p))) continue; const e = o.arr - c.arr; if (e < -1.1 || (Math.abs(e) <= 1.1 && this.left(o, c))) { ok = false; break; } } if (ok) { c.ok = true; A.push(c); this.ev.push(['go', c]); }
    }
  }
  // a は b から見て左から来るか（同じなら番号の若い方）
  left(a, b) { return a.p.k === (b.p.k + 1) % 4 || (a.p.k === (b.p.k + 2) % 4 && a.id < b.id); }
  stats() { const n = this.done.length, w = Math.min(180, Math.max(20, this.t - this.t0)); let q = 0, sum = 0; for (const c of this.cars) if (c.s < S0 + 2 && c.v < 1.5) q++; for (const L of this.lanesQ) q += L.length; for (const d of this.done) sum += d[1]; let live = 0, ln = 0; for (const c of this.cars) if (c.s < S0) { live += Math.max(0, this.t - c.t - c.s / V0); ln++; } for (const L of this.lanesQ) for (const c of L) { live += this.t - c.t; ln++; } return { delay: n ? sum / n : ln ? live / ln : 0, live: ln ? live / ln : 0, perMin: n / w * 60, queue: q, miai: this.miai }; }
}
// 絵なしで、空の道路から min 分走らせる。通りぬけた車と、まだ待っている車をあわせた1台あたりの待ち時間(秒)と、1時間あたりの通過台数
export function measure(mode, cars, peds = 300, min = 30, seed = 3) { const T = new Traffic({ mode, cars, peds, seed }), dt = .1; let n = 0, sum = 0, last = 0; for (let i = 0; i < min * 600; i++) { T.step(dt); for (let j = T.done.length - 1; j >= 0 && T.done[j][0] > last + 1e-6; j--) { n++; sum += T.done[j][1]; } last = T.t; } const out = n; for (const c of T.cars) if (c.s < S0) { n++; sum += Math.max(0, T.t - c.t - c.s / V0); } for (const L of T.lanesQ) for (const c of L) { n++; sum += T.t - c.t; } return { delay: n ? sum / n : 0, flow: out / min * 60, left: T.lanesQ.reduce((a, b) => a + b.length, 0), live: 0, miai: T.miai, lost: T.lost || 0 }; }
