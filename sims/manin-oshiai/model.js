// 元のページのプログラム（計算・つまみ・グラフ）。scripts/renew_manin_oshiai.py が作る
export const g = {};
(() => {
'use strict';
const K = {"CAP": 38.75, "SEATS": 14, "DH": 0.65, "KN": 10000.0, "MU": 0.3, "HOLD0": 50, "HOLD1": 500, "A_GO": 0.92, "A_BR": 1.11, "A_EB": 1.39, "A_CV": 0.63, "L": 5.0, "W": 2.8, "VH": 0.89, "SD": 0.62, "CLOTH": 0.015, "GAP": 0.05, "DOORBIAS": 0.7, "NERVE": 0.3, "CN": 420, "CT": 300, "FCAP": 2500, "KS0": 1500, "KS1": 3000, "CS": 60, "WIDE": 2, "DRIVE": 130, "CREEP": 0.0006, "SPREAD": 0.05, "HOME": 0.25, "KT": 30, "TQ": 18, "CW": 4, "BUMP": 0.06, "RAIL": 0.8, "NSTRAP": 11, "TAU": 0.12, "DT": 0.008333333333333333}, SRC = {"H": 1654.7, "Hs": 84.52, "M": 58.1, "Ms": 9.09, "S": 432.8, "Ss": 32.03, "C": 211.8, "Cs": 16.9};
// ---------- 物理（ここは画面なしでも動く） ----------
const TAU = Math.PI * 2, clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t;
const U8 = Array.from({ length: 8 }, (_, i) => [Math.cos(i * TAU / 8), Math.sin(i * TAU / 8)]);
const hyp = (x, y) => Math.sqrt(x * x + y * y);
const wrapd = d => d > K.L / 2 ? d - K.L : d < -K.L / 2 ? d + K.L : d;
const wrapx = x => ((x % K.L) + K.L) % K.L;
const mulberry = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const CX = K.L / 2;
// z＝平均からのずれ（標準偏差の何倍か）→ 体の寸法
function bodyOf(z) {
  return { z, h: (SRC.H + SRC.Hs * z) / 1000, m: SRC.M + SRC.Ms * z, sh: (SRC.S + SRC.Ss * z) / 1000, ch: (SRC.C + SRC.Cs * z) / 1000 };
}
function setBody(p, z) { const b = bodyOf(z); p.z = z; p.h = b.h; p.m = b.m; p.a = b.sh / 2 + K.CLOTH; p.b = b.ch / 2 + K.CLOTH; p.hl = p.a - p.b; p.I = p.m * (p.a * p.a + p.b * p.b) / 4; }
const SPOTS = [
  { id: 'door', x: CX, y: 0.19, th: 0, z: 1 },                        // ドアの前（ひらく側）
  { id: 'cornF', x: CX + K.VH - 0.14, y: 0.27, th: Math.PI / 2, z: 1 },    // ドア横のすみ・前がわ（進む方）
  { id: 'cornR', x: CX - K.VH + 0.14, y: 0.27, th: Math.PI / 2, z: 1 },    // ドア横のすみ・後ろがわ
  { id: 'opp', x: CX, y: K.W - 0.19, th: 0, z: 1 },                    // 反対のドアの前
  { id: 'mid', x: CX, y: K.W / 2, th: 0, z: 1 },                      // ドアとドアのあいだ
  { id: 'strap', x: CX + K.VH + 0.92, y: K.SD + 0.17, th: 0 },          // 座席の前のつり革
];
class Crowd {
  constructor(o) {
    this.o = o; this.R = mulberry(o.seed || 1); this.t = 0; this.P = []; this.C = []; this.ev = []; this.q = [];
    this.ax = this.ay = 0; this.gap = 0; this.door = 'closed'; this.dt0 = 0; this.pairs = []; this.np = 0; this.id = 1; this.moving = 1; this.bump = 0;
    this.max = 0; this.sum = 0; this.ns = 0; this.wide = !!o.wide; this.drive = o.drive || 1;
    const seats = K.SEATS, total = Math.max(seats + 1, Math.round(K.CAP * o.rate / 100)); this.total = total;
    this.stand = total - Math.min(seats, total - 1);
    const sp = SPOTS[o.spot || 0];
    this.you = this.add(o.x ?? sp.x, o.y ?? sp.y, sp.th, o.z || 0); this.you.you = 1; this.you.spot = o.spot || 0;
    this.fill(this.stand - 1); this.relax(3.2); this.holds(); for (const p of this.P) { p.hx = p.fx; p.hy = p.fy; }
  }
  gauss() { let u = 0, v = 0; while (!u) u = this.R(); v = this.R(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(TAU * v); }
  add(x, y, th, z) {
    const p = { id: this.id++, x: wrapx(x), y, th, th0: th, vx: 0, vy: 0, w: 0, fx: wrapx(x), fy: y, F: 0, Fs: 0, D: new Float32Array(8), ax: 0, ay: 0, tq: 0, hold: 0, look: Math.floor(this.R() * 1e6), nerve: K.NERVE + (1 - K.NERVE) * this.R(), drive: 0, sx: 0, sy: 0 };
    setBody(p, z); this.P.push(p); return p;
  }
  zs() { return clamp((this.o.mean || 0) + this.gauss() * (this.o.spread ?? 1), -2.6, 2.6); }
  fill(n) {
    const R = this.R, S = [];
    for (const s of [K.SD + 0.17, K.W - K.SD - 0.17]) for (let i = 0; i < 7; i++) S.push([CX + K.VH + 0.23 + i * 0.46, s, 0]);
    for (const sx of [-1, 1]) for (const y of [0.27, K.W - 0.27]) S.push([CX + sx * (K.VH - 0.14), y, Math.PI / 2]);
    for (let i = S.length - 1; i > 0; i--) { const j = Math.floor(R() * (i + 1)); [S[i], S[j]] = [S[j], S[i]]; }
    const y0 = this.you, far = s => hyp(wrapd(s[0] - y0.x), s[1] - y0.y) > 0.33;
    for (const s of S) { if (n <= 0) return; if (!far(s)) continue; n--; this.add(s[0] + (R() - .5) * .04, s[1], s[2] + (R() - .5) * .3, this.zs()); }
    while (n-- > 0) {
      let best = null, bd = -1; const v = R() < K.DOORBIAS;
      for (let k = 0; k < 14; k++) {
        const x = v ? CX + (R() * 2 - 1) * (K.VH - .15) : CX + K.VH + R() * (K.L - 2 * K.VH), y = v ? .16 + R() * (K.W - .32) : K.SD + .3 + R() * (K.W - 2 * K.SD - .6);
        let d = 9; for (const p of this.P) d = Math.min(d, hyp(wrapd(p.x - x), p.y - y)); if (d > bd) { bd = d; best = [x, y]; }
      }
      this.add(best[0], best[1], (R() - .5) * TAU, this.zs());
    }
  }
  relax(sec) { const you = this.you, sx = you.x, sy = you.y; this.relaxing = 1; const ob = this.bump; this.bump = 0; for (let t = 0; t < sec; t += K.DT) this.step(K.DT); this.relaxing = 0; this.bump = ob; for (const p of this.P) { p.vx = p.vy = p.w = 0; p.fx = p.x; p.fy = p.y; p.Fs = p.F; } this.max = this.sum = this.ns = 0; }
  // つり革・柱：いちばん近い人が1人ずつつかまる
  holds() {
    for (const p of this.P) { p.hold = 0; p.strap = null; }
    const give = (x, y, r, t) => { let b = null, bd = r; for (const p of this.P) { if (p.hold || p.y < 0) continue; let d = hyp(wrapd(p.x - x), p.y - y); if (p.you) d *= .55; if (d < bd) { bd = d; b = p; } } if (b) { b.hold = t; b.strap = [x, y]; } };
    for (const sx of [-1, 1]) for (const y of [.12, K.W - .12]) give(CX + sx * (K.VH - .03), y, .34, 2);
    for (const y of [K.RAIL, K.W - K.RAIL]) for (let i = 0; i < K.NSTRAP; i++) give((i + .5) * K.L / K.NSTRAP, y, .27, 1);
  }
  push(type, o) { this.q.push({ type, ...o }); }
  busy() { return this.ev.length > 0 || this.q.length > 0 || this.door !== 'closed'; }
  start(e) {
    const g = this.drive, A = { go: [K.A_GO * Math.min(1, g), 0, .9, 2.4, .7], brake: [g > 1 ? -K.A_EB : -K.A_BR * g, 0, .8, 2.4, .22], curveL: [0, K.A_CV * Math.min(1, g), .9, 2.4, .9], curveR: [0, -K.A_CV * Math.min(1, g), .9, 2.4, .9] }[e.type];
    if (A) this.ev.push({ type: e.type, t: 0, ax: A[0], ay: A[1], r: A[2], h: A[3], f: A[4] });
    else { this.door = 'opening'; this.dt0 = 0; this.board = { n: e.n, off: e.off || 0, k: 0 }; this.ev.push({ type: e.type, t: 0, door: 1 }); this.moving = 0; }
  }
  stepEvents(dt) {
    if (!this.ev.length && this.q.length) this.start(this.q.shift());
    let ax = 0, ay = 0;
    for (const e of this.ev) { if (e.door) continue; e.t += dt; const s = e.t < e.r ? smooth(e.t / e.r) : e.t < e.r + e.h ? 1 : 1 - smooth((e.t - e.r - e.h) / e.f); ax += e.ax * s; ay += e.ay * s; }
    this.ev = this.ev.filter(e => e.door ? this.door !== 'closed' : e.t < e.r + e.h + e.f + .5);
    if (this.bump) { ax += this.bump * .5 * Math.sin(this.t * 9.1); ay += this.bump * Math.sin(this.t * 7.3 + 1.3 * Math.sin(this.t * 2.1)); }
    this.ax = ax; this.ay = ay;
    if (this.door !== 'closed') {
      this.dt0 += dt; const b = this.board;
      if (this.door === 'opening') {
        this.gap = K.DH * smooth(this.dt0 / .7);
        if (this.dt0 > .8) {
          this.door = 'open'; this.dt0 = 0;
          // 降りる人：ドアの近くから（あなた以外）
          const c = this.P.filter(p => !p.you).sort((p, q) => hyp(wrapd(p.x - CX), p.y) - hyp(wrapd(q.x - CX), q.y)).slice(0, b.off * 2); for (let i = 0; i < b.off; i++) { const p = c[i * 2 + 1 < c.length ? i * 2 + 1 : i]; if (p) this.P.splice(this.P.indexOf(p), 1); }
        }
      } else if (this.door === 'open') {
        if (b.k < b.n && this.dt0 > b.k * .34 && this.dt0 > 0) { const i = b.k++; const p = this.add(CX + (i % 3 - 1) * .4 + (this.R() - .5) * .08, -.42 - (this.R()) * .06, (this.R() - .5) * .5, this.zs()); p.drive = 1; p.fx = p.x; p.fy = p.y; }
        const out = this.P.filter(p => p.y < .12);
        if (b.k >= b.n && (!out.length && this.dt0 > b.n * .34 + .5 || this.dt0 > b.n * .34 + 3.2)) { this.door = 'closing'; this.dt0 = 0; }
      } else {
        this.gap = K.DH * (1 - smooth(this.dt0 / 1.1));
        if (this.dt0 > 1.2) { this.gap = 0; this.door = 'closed'; this.moving = 1; for (const p of this.P) { p.drive = 0; if (p.y < 0) p.y = .1; p.hx = p.x; p.hy = p.y; } this.total = this.P.length + K.SEATS; this.stand = this.P.length; this.holds(); }
      }
    }
  }
  build() {
    const P = this.P, L = this.pairs; let n = 0;
    for (let i = 0; i < P.length; i++) for (let j = i + 1; j < P.length; j++) { const a = P[i], b = P[j], dx = wrapd(b.x - a.x), dy = b.y - a.y, r = a.a + b.a + .1; if (dx * dx + dy * dy < r * r) { L[n++] = a; L[n++] = b; } }
    this.np = n;
  }
  hit(a, b, nx, ny, d, px, py, dt) { // a が b（null＝かべ）から n の向きにおされる
    let rvx = a.vx - a.w * (py - a.y), rvy = a.vy + a.w * (px - a.xx);
    if (b) { rvx -= b.vx - b.w * (py - b.y); rvy -= b.vy + b.w * (px - b.xx); }
    const vn = rvx * nx + rvy * ny, tx = -ny, ty = nx, vt = rvx * tx + rvy * ty;
    const fn = Math.min(K.FCAP, Math.max(0, K.KN * d - K.CN * vn)); if (fn <= 0) return;
    const ft = clamp(-K.CT * vt, -K.MU * fn, K.MU * fn), fx = fn * nx + ft * tx, fy = fn * ny + ft * ty;
    a.ax += fx; a.ay += fy; a.tq += (px - a.xx) * fy - (py - a.y) * fx; a.cx += fn * nx; a.cy += fn * ny;
    for (let k = 0; k < 8; k++) { const c = nx * U8[k][0] + ny * U8[k][1]; if (c > 0) a.D[k] += fn * c; else if (b) b.D[k] -= fn * c; }
    if (b) { b.ax -= fx; b.ay -= fy; b.tq -= (px - b.xx) * fy - (py - b.y) * fx; b.cx -= fn * nx; b.cy -= fn * ny; }
    if (this.rec && fn > 4) this.C.push(a, b, px, py, fn, nx, ny);
  }
  step(dt) {
    this.t += dt; if (!this.relaxing) this.stepEvents(dt);
    const P = this.P; if (!(this.sc = (this.sc | 0) + 1 & 7) || !this.np) this.build();
    if (this.rec) this.C.length = 0;
    for (const p of P) { p.ax = -p.m * this.ax; p.ay = -p.m * this.ay; p.tq = 0; p.cx = p.cy = p.sx = p.sy = 0; p.D.fill(0); p.ux = Math.cos(p.th) * p.hl; p.uy = Math.sin(p.th) * p.hl; p.xx = p.x; }
    // 人と人（長丸どうし）
    for (let q = 0; q < this.np; q += 2) {
      const a = this.pairs[q], b = this.pairs[q + 1], dx = wrapd(b.x - a.x), dy = b.y - a.y, rr = a.a + b.a + K.GAP; if (dx * dx + dy * dy > rr * rr) continue;
      // 2本の線分のいちばん近い点（中心±u）
      const A = a.ux * a.ux + a.uy * a.uy + 1e-9, E = b.ux * b.ux + b.uy * b.uy + 1e-9, B = a.ux * b.ux + a.uy * b.uy, c = a.ux * dx + a.uy * dy, f = b.ux * dx + b.uy * dy, den = A * E - B * B;
      let s = den > 1e-9 ? clamp((c * E - B * f) / den, -1, 1) : 0, t = (B * s - f) / E; if (t < -1) { t = -1; s = clamp((c - B) / A, -1, 1); } else if (t > 1) { t = 1; s = clamp((c + B) / A, -1, 1); }
      const p1x = a.ux * s, p1y = a.uy * s, p2x = dx + b.ux * t, p2y = dy + b.uy * t; let nx = p1x - p2x, ny = p1y - p2y, d = hyp(nx, ny); if (d < 1e-5) { nx = -dx || .01; ny = -dy; d = hyp(nx, ny); }
      nx /= d; ny /= d; const pen = a.b + b.b - d;
      if (pen > -K.GAP) { const g = Math.min(1, (pen + K.GAP) / K.GAP); a.sx += nx * g; a.sy += ny * g; b.sx -= nx * g; b.sy -= ny * g; }
      if (pen > 0) { b.xx = a.x + dx; this.hit(a, b, nx, ny, pen, a.x + p1x - nx * (a.b - pen / 2), a.y + p1y - ny * (a.b - pen / 2), dt); b.xx = b.x; }
    }
    // かべ・座席・ドア
    for (const p of P) for (let e = -1; e <= 1; e += 2) {
      const X = p.x + p.ux * e, Y = p.y + p.uy * e, r = p.b, u = wrapd(X - CX), au = Math.abs(u), su = u < 0 ? -1 : 1;
      // 下のかべ（ドアがあいている所は、ぬける）
      if (Y < r) { if (au >= this.gap) this.hit(p, null, 0, 1, Math.min(r - Y, r * 1.6), X, Y - r, dt); else { const qx = this.gap - au, d = hyp(qx, Math.max(0, Y)); if (d < r && d > 1e-4) this.hit(p, null, -su * qx / d, Math.max(0, Y) / d, r - d, X + su * qx, Math.max(0, Y), dt); } }
      if (Y > K.W - r) this.hit(p, null, 0, -1, r - (K.W - Y), X, Y + r, dt);
      // 座席（すわっている人のひざまで）
      for (let s = 0; s < 2; s++) {
        const y = s ? K.W - Y : Y, sg = s ? -1 : 1, qx = K.VH - au, qy = y - K.SD;
        if (qx < r && qy < r) {
          if (qx <= 0 && qy <= 0) { if (-qx < -qy) this.hit(p, null, -su, 0, r - qx, X + su * qx, Y, dt); else this.hit(p, null, 0, sg, r - qy, X, Y - sg * qy, dt); }
          else if (qx <= 0) this.hit(p, null, 0, sg, r - qy, X, Y - sg * qy, dt);
          else if (qy <= 0) this.hit(p, null, -su, 0, r - qx, X + su * qx, Y, dt);
          else { const d = hyp(qx, qy); if (d < r) this.hit(p, null, -su * qx / d, sg * qy / d, r - d, X + su * qx, Y - sg * qy, dt); }
        }
      }
    }
    // 足のふんばり・つり革
    for (const p of P) {
      let lim = p.m / 60 * (p.hold ? K.HOLD1 : K.HOLD0 * (p.you ? 1 : p.nerve)), ks = p.hold ? K.KS1 : K.KS0;
      if (p.you) { if (this.wide && !p.hold) lim *= K.WIDE; }
      let ex = wrapd(p.fx - p.x), ey = p.fy - p.y, el = hyp(ex, ey);
      if (this.relaxing) { p.fx = p.x; p.fy = p.y; ex = ey = el = 0; }
      if (el * ks > lim) { const s = lim / ks / el; ex *= s; ey *= s; p.fx = wrapx(p.x + ex); p.fy = p.y + ey; }
      let gx = ex * ks, gy = ey * ks;
      if (p.drive && p.y < .3) { gy += K.DRIVE; gx += -wrapd(p.x - CX) * 120; }
      const cd = this.relaxing ? 260 : K.CS;
      p.supx = gx; p.supy = gy;
      p.ax += gx - cd * p.vx; p.ay += gy - cd * p.vy; if (this.relaxing) { p.ax += p.sx * 26; p.ay += p.sy * 26; }
      // 足の置き場を、らくな方へ少しずつ動かす
      if (!this.relaxing) {
        const c = (p.you ? .35 : 1), cr = K.CREEP * c; p.fx = wrapx(p.fx + (p.cx * cr + p.sx * K.SPREAD * c + (p.hx === undefined ? 0 : wrapd(p.hx - p.fx) * K.HOME)) * dt); p.fy += (p.cy * cr + p.sy * K.SPREAD * c + (p.hy === undefined ? 0 : (p.hy - p.fy) * K.HOME)) * dt;
        if (p.drive) { p.fx = p.x; p.fy = p.y; }
      }
      p.tq += clamp(wrapA(p.th0 - p.th) * K.KT, -K.TQ, K.TQ) - K.CW * p.w;
      p.vx += p.ax / p.m * dt; p.vy += p.ay / p.m * dt; p.w += p.tq / p.I * dt;
      const v = hyp(p.vx, p.vy); if (v > 2.2) { p.vx *= 2.2 / v; p.vy *= 2.2 / v; } p.w = clamp(p.w, -5, 5);
      if (this.relaxing && p.you) { p.vx *= .2; p.vy *= .2; p.w *= .2; }
      p.x = wrapx(p.x + p.vx * dt); p.y += p.vy * dt; p.th += p.w * dt;
      let mx = 0; for (let k = 0; k < 8; k++) if (p.D[k] > mx) mx = p.D[k]; p.F = mx; p.Fs += (mx - p.Fs) * Math.min(1, dt / K.TAU);
    }
    const F = this.you.Fs; if (F > this.max) this.max = F; this.sum += F * dt; this.ns += dt;
  }
}
const wrapA = a => { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; };
const smooth = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
// ---------- 画面 ----------
const $ = id => document.getElementById(id), MQ = window.matchMedia ? matchMedia('(prefers-reduced-motion: reduce)') : null, RM = !!(MQ && MQ.matches);
const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
const SN = { door: 'ドアの前', cornF: 'ドア横のすみ（前がわ）', cornR: 'ドア横のすみ（後ろがわ）', opp: '反対のドアの前', mid: 'ドアの間のまん中', strap: '座席の前のつり革' };
const EN = { go: '発車', brake: 'ブレーキ', curveL: '左カーブ', curveR: '右カーブ', board: '乗ってくる', door: 'ドアがしまる' };
const S = { rate: 180, z: 0, mean: 0, spread: 1, spot: 1, wide: false, drive: 1, seed: 7, x: null, y: null };
let mode = 'lab', running = true, demo = true, demoT = .9, demoI = 0, cr = null, vis = true, onScreen = true, sound = false;
let W = 0, Hh = 0, sc = 1, dpr = 1, OX = 0, OY = 0; const TOP = .44, BOT = .62;
const mt = $('moMeter'), gm = mt.getContext('2d'), gr = $('moGraph'), gg = gr.getContext('2d');
const kg = n => n / 9.8, f0 = n => String(Math.round(n)), kgs = n => { const k = kg(n); return k < .05 ? '0' : k < 10 ? k.toFixed(1) : f0(k); };
// 力の色（0→うすい黄→だいだい→朱→赤むらさき）
const HEAT = [[0, 255, 236, 150], [.25, 255, 201, 60], [.5, 247, 135, 32], [.75, 214, 62, 38], [1, 134, 24, 70]];
function heatRGB(t) { t = clamp(t, 0, 1); for (let i = 1; i < HEAT.length; i++) if (t <= HEAT[i][0]) { const a = HEAT[i - 1], b = HEAT[i], u = (t - a[0]) / (b[0] - a[0]); return [1, 2, 3].map(k => Math.round(lerp(a[k], b[k], u))); } return [134, 24, 70]; }
const heatT = F => Math.pow(clamp(F / 300, 0, 1), .62), css = c => `rgb(${c[0]},${c[1]},${c[2]})`;
const leg = {}; let px0 = 0, vv = 1, plat = 0, lx = 0, ly = 0, lvx = 0, lvy = 0;
const drawScene = () => { };
// ---- ふくろのメーター ----
let sq = 0, sqv = 0, shownF = 0; const M = { w: 0, h: 0 };
function drawMeter(dt) {
  const k = gm, w = M.w, h = M.h, F = cr.you.Fs; if (!w) return; shownF += (F - shownF) * Math.min(1, dt * 9); const n = kg(shownF) / 5; const tgt = clamp(n / 8, 0, 1.2); sqv += (tgt - sq) * 160 * dt - sqv * 11 * dt; sq += sqv * dt;
  k.setTransform(dpr, 0, 0, dpr, 0, 0); k.clearRect(0, 0, w, h); const q = k.createLinearGradient(0, 0, 0, h); q.addColorStop(0, '#fbf6ea'); q.addColorStop(1, '#eadfc8'); k.fillStyle = q; k.fillRect(0, 0, w, h); k.fillStyle = '#c7a97c'; k.fillRect(0, h - 16, w, 16); k.fillStyle = 'rgba(90,60,25,.25)'; for (let i = 0; i < 6; i++) k.fillRect(i * w / 6 + 8, h - 16, 1.5, 16); k.fillStyle = 'rgba(255,255,255,.35)'; k.fillRect(0, h - 16, w, 2);
  const cx = w * .72, cw = Math.min(w * .5, 210), ch = 30 * (1 - clamp(sq, -.1, 1.1) * .62), y0 = h - 14; k.fillStyle = 'rgba(60,35,10,.25)'; k.beginPath(); k.ellipse(cx + 5, y0 + 2, cw * .55, 6, 0, 0, TAU); k.fill();
  const bul = (1 + sq * .1), q2 = k.createLinearGradient(0, y0 - ch, 0, y0); q2.addColorStop(0, '#4fb0d3'); q2.addColorStop(1, '#17607f'); k.fillStyle = q2; k.beginPath(); k.moveTo(cx - cw / 2 * bul, y0 - 3); k.quadraticCurveTo(cx - cw / 2 * bul - 7, y0 - ch * .5, cx - cw / 2 * bul + 4, y0 - ch); k.quadraticCurveTo(cx, y0 - ch - 5 * (1 - sq) + sq * 7, cx + cw / 2 * bul - 4, y0 - ch); k.quadraticCurveTo(cx + cw / 2 * bul + 7, y0 - ch * .5, cx + cw / 2 * bul, y0 - 3); k.closePath(); k.fill(); k.strokeStyle = 'rgba(255,255,255,.55)'; k.lineWidth = 1.5; k.setLineDash([4, 4]); k.beginPath(); k.moveTo(cx - cw / 2 + 5, y0 - ch * .5); k.lineTo(cx + cw / 2 - 5, y0 - ch * .5); k.stroke(); k.setLineDash([]);
  g.pix?.cushion(k, cx, y0, cw, sq, w);
  const rows = [4, 3, 2, 1], sw = Math.min(cw / 4.2, 46), sh = sw * .56; let left = Math.min(n, 10), yy = y0 - ch + 1 + sq * 3;
  for (const r of rows) { for (let i = 0; i < r && left > .06; i++) { const f = Math.min(1, left); left -= 1; sack(k, cx + (i - (r - 1) / 2) * sw, yy, sw * (.45 + .55 * f), sh * (.4 + .6 * f), f === 1); } yy -= sh * .92; }
  k.textAlign = 'left'; k.textBaseline = 'alphabetic'; k.fillStyle = '#4c3a22'; k.font = `700 12px ${FONT}`; k.fillText('あなたが おされている力', 12, 22); const col = shownF < 6 ? '#0b4f70' : css(heatRGB(.5 + heatT(shownF) * .45)); k.fillStyle = col; k.font = `800 34px ${FONT}`; const t = f0(shownF); k.fillText(t, 12, 58); const tw = k.measureText(t).width; k.font = `800 16px ${FONT}`; k.fillText('N', 16 + tw, 58);
  k.fillStyle = '#4c3a22'; k.font = `800 14px ${FONT}`; k.fillText('だいたい ' + kgs(shownF) + ' kg', 12, 80); k.font = `600 11.5px ${FONT}`; k.fillText('のふくろがのっている感じ', 12, 96);
}
function sack(k, x, y, w, h, tag) { if (g.pix) { g.pix.bag(k, x, y, w, h); if (tag) { k.fillStyle = '#7a3a12'; k.font = `900 ${Math.max(9, h * .44)}px ${FONT}`; k.textAlign = 'center'; k.textBaseline = 'middle'; k.fillText('5kg', x, y - h * .46); } return; } const q = k.createLinearGradient(x - w / 2, y - h, x + w / 2, y); q.addColorStop(0, '#fff3d6'); q.addColorStop(.5, '#e2c48f'); q.addColorStop(1, '#a97f45'); k.fillStyle = q; k.strokeStyle = '#7c5a2c'; k.lineWidth = 1.2; k.beginPath(); k.moveTo(x - w * .4, y); k.quadraticCurveTo(x - w * .56, y - h * .5, x - w * .42, y - h * .92); k.quadraticCurveTo(x, y - h * 1.1, x + w * .42, y - h * .92); k.quadraticCurveTo(x + w * .56, y - h * .5, x + w * .4, y); k.quadraticCurveTo(x, y + h * .08, x - w * .4, y); k.fill(); k.stroke(); k.strokeStyle = 'rgba(124,90,44,.5)'; k.beginPath(); k.moveTo(x - w * .36, y - h * .8); k.quadraticCurveTo(x, y - h * .92, x + w * .36, y - h * .8); k.stroke(); if (tag) { k.fillStyle = '#7a4a12'; k.font = `800 ${Math.max(9, h * .46)}px ${FONT}`; k.textAlign = 'center'; k.textBaseline = 'middle'; k.fillText('5kg', x, y - h * .4); } }
// ---- 時間のグラフ ----
const HN = 20, hist = [], marks = []; let ht = 0;
function drawGraph() {
  const k = gg, w = Gz.w, h = Gz.h; if (!w) return; k.setTransform(dpr, 0, 0, dpr, 0, 0); k.clearRect(0, 0, w, h); k.fillStyle = '#fffdf7'; k.fillRect(0, 0, w, h); const L = 38, R = 10, T = 26, B = 20, mx = Math.max(120, cr.max * 1.15, ...hist.map(a => a[1])), st = mx > 400 ? 200 : mx > 200 ? 100 : 50, xx = t => L + (w - L - R) * (1 - (ht - t) / HN), yy = f => h - B - (h - T - B) * f / mx;
  k.font = `600 11px ${FONT}`; k.textBaseline = 'middle'; for (let f = 0; f <= mx; f += st) { k.strokeStyle = '#e9e1d0'; k.lineWidth = 1; k.beginPath(); k.moveTo(L, yy(f)); k.lineTo(w - R, yy(f)); k.stroke(); k.fillStyle = '#6b6252'; k.textAlign = 'right'; k.fillText(f, L - 5, yy(f)); }
  k.save(); k.beginPath(); k.rect(L, 0, w - L - R, h); k.clip(); let lastX = -99; for (const m of marks) { const x = xx(m[0]); if (x < L - 60) continue; k.strokeStyle = 'rgba(11,79,112,.45)'; k.setLineDash([3, 3]); k.beginPath(); k.moveTo(x, T - 6); k.lineTo(x, h - B); k.stroke(); k.setLineDash([]); if (x - lastX > 48) { k.fillStyle = '#0b4f70'; k.textAlign = 'left'; k.fillText(m[1], x + 3, 12); lastX = x; } }
  if (hist.length > 1) { k.beginPath(); hist.forEach((a, i) => i ? k.lineTo(xx(a[0]), yy(a[1])) : k.moveTo(xx(a[0]), yy(a[1]))); k.strokeStyle = '#d6501f'; k.lineWidth = 2.4; k.lineJoin = 'round'; k.stroke(); k.lineTo(xx(hist[hist.length - 1][0]), yy(0)); k.lineTo(xx(hist[0][0]), yy(0)); k.closePath(); k.fillStyle = 'rgba(240,140,60,.2)'; k.fill(); }
  k.restore(); if (cr.max > 6) { k.strokeStyle = '#861846'; k.setLineDash([6, 4]); k.lineWidth = 1.4; k.beginPath(); k.moveTo(L, yy(cr.max)); k.lineTo(w - R, yy(cr.max)); k.stroke(); k.setLineDash([]); k.fillStyle = '#861846'; k.font = `800 11.5px ${FONT}`; k.textAlign = 'right'; k.fillText('最大 ' + f0(cr.max) + ' N', w - R - 2, yy(cr.max) - 8); }
  k.fillStyle = '#6b6252'; k.font = `600 11px ${FONT}`; k.textAlign = 'left'; k.fillText('20秒前', L, h - 9); k.textAlign = 'right'; k.fillText('いま', w - R, h - 9); k.textAlign = 'left'; k.fillText('N', 6, 12);
}
const Gz = { w: 0, h: 0 };
function fit(c, o) { const r = c.getBoundingClientRect(); o.w = r.width; o.h = r.height; c.width = Math.round(r.width * dpr); c.height = Math.round(r.height * dpr); }
function size() { dpr = Math.min(2, window.devicePixelRatio || 1); fit(mt, M); fit(gr, Gz); }

// ---------- 音（はじめは消音） ----------
let AC = null, hum = null, rub = null;
function audioOn() { if (AC) { AC.resume(); return; } try { AC = new (window.AudioContext || window.webkitAudioContext)(); const n = AC.createBuffer(1, AC.sampleRate * 2, AC.sampleRate), d = n.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; const mkN = (type, f, Q) => { const s = AC.createBufferSource(); s.buffer = n; s.loop = true; const b = AC.createBiquadFilter(); b.type = type; b.frequency.value = f; b.Q.value = Q; const a = AC.createGain(); a.gain.value = 0; s.connect(b); b.connect(a); a.connect(AC.destination); s.start(); return { b, a }; }; hum = mkN('lowpass', 170, 1); rub = mkN('bandpass', 1500, .7); } catch (e) { AC = null; } }
function tone(f, t, d, v, ty) { if (!sound || !AC) return; const o = AC.createOscillator(), a = AC.createGain(), T = AC.currentTime + t; o.type = ty || 'sine'; o.frequency.value = f; a.gain.setValueAtTime(0, T); a.gain.linearRampToValueAtTime(v || .12, T + .012); a.gain.exponentialRampToValueAtTime(.0008, T + d); o.connect(a); a.connect(AC.destination); o.start(T); o.stop(T + d + .05); }
const sfx = { tap: () => tone(520, 0, .08, .08, 'triangle'), door: () => { tone(784, 0, .5, .1); tone(622, .28, .7, .1); }, thud: () => { tone(90, 0, .2, .3, 'triangle'); }, good: () => [523, 659, 784, 1047].forEach((f, i) => tone(f, i * .09, .35, .12, 'triangle')), so: () => { tone(523, 0, .25, .1, 'triangle'); tone(494, .16, .35, .1, 'triangle'); } };

// ---------- 実験 ----------
let drag = null, resetT = 0;
function make(keep) {
  const old = cr; cr = new Crowd({ rate: S.rate, seed: S.seed, spot: S.spot, x: S.x ?? undefined, y: S.y ?? undefined, z: S.z, mean: S.mean, spread: S.spread, wide: S.wide, drive: S.drive });
  if (S.x !== null) { cr.you.th = cr.you.th0 = youTh(S.x, S.y); cr.you.spot = -1; }
  cr.bump = K.BUMP; cr.rec = 1; cr.P.forEach((p, i) => { const o = keep && old && old.P[i]; p.dx = o ? o.dx : p.x; p.dy = o ? o.dy : p.y; }); for (const k in leg) delete leg[k]; origin();
}
const origin = () => { cr.x0 = cr.you.x; cr.y0 = cr.you.y; cr.shift = 0; };
const youTh = (x, y) => Math.abs(wrapd(x - CX)) > .55 && Math.abs(wrapd(x - CX)) < K.VH && (y < .6 || y > K.W - .6) ? Math.PI / 2 : 0;
function legal(x, y) { x = clamp(x, .02, K.L - .02); const u = wrapd(x - CX), v = Math.abs(u); if (v < K.VH) { x = CX + clamp(u, -K.VH + .13, K.VH - .13); y = clamp(y, .17, K.W - .17); if (v > K.VH - .13 && y > K.SD + .15 && y < K.W - K.SD - .15) x = CX + u; } else y = clamp(y, K.SD + .16, K.W - K.SD - .16); return [x, y]; }
function moveYou(x, y, spot) {
  [x, y] = legal(x, y); const Yo = cr.you; let b = null, bd = .3; for (const p of cr.P) if (p !== Yo) { const d = hyp(wrapd(p.x - x), p.y - y); if (d < bd) { bd = d; b = p; } } if (b) { b.x = b.fx = b.hx = Yo.x; b.y = b.fy = b.hy = Yo.y; }
  Yo.x = Yo.fx = Yo.hx = x; Yo.y = Yo.fy = Yo.hy = y; Yo.th = Yo.th0 = spot >= 0 ? SPOTS[spot].th : youTh(x, y); Yo.spot = spot ?? -1; cr.np = 0; S.x = spot >= 0 ? null : x; S.y = spot >= 0 ? null : y; if (spot >= 0) S.spot = spot;
  cr.relax(1); cr.holds(); for (const p of cr.P) { p.hx = p.fx; p.hy = p.fy; } resetMax(); origin(); ui();
}
function resetMax() { cr.max = cr.sum = cr.ns = 0; hist.length = 0; marks.length = 0; ht = 0; }
function fire(type, o) {
  if (type === 'curve') type = curveN++ % 2 ? 'curveR' : 'curveL'; if (cr.q.length > 1) return false;
  if (type === 'board') { if (S.rate >= 250) { msg('これ以上は、乗れません（このページの上限は250%）。'); return false; } if (!o) S.rate = Math.min(250, S.rate + 10); cr.push('board', { n: 4, off: 0 }); syncSl(); }
  else if (type === 'door') cr.push('door', { n: 3, off: 3 }); else cr.push(type); return true;
}
let curveN = 0, lastEv = null;
const WHY = { go: '電車が前へ動きだすと、体はその場にのこるので、<b>後ろ</b>へおされます。', brake: '電車が止まろうとすると、体は進みつづけるので、<b>前</b>へおされます。', curveL: '左へまがると、体はまっすぐ進もうとして、<b>右</b>（ひらくドアの側）へおされます。', curveR: '右へまがると、体はまっすぐ進もうとして、<b>左</b>（反対のドアの側）へおされます。', board: 'ホームから4人が乗ってきます。ドアの前から、おくへ力がつたわります。', door: '3人おりて、3人乗ります。ドアがしまるまで、ドアの前がおされます。' };
const msg = s => { $('moMsg').innerHTML = s; };
function onEvents() { const e = cr.ev[0]; if (e && e !== lastEv) { marks.push([ht, EN[e.type]]); while (marks.length > 12) marks.shift(); msg(WHY[e.type]); if (e.door) sfx.door(); } if (!e && lastEv && lastEv.door) { sfx.thud(); if (!RM) lvy += .25; } lastEv = e; }

// ---------- くらべる（同じ人たちの中で、場所だけ変えて計算） ----------
let job = null;
function startJob(o) { job = { ...o, i: 0, out: [], c: null }; kick(); }
function runJob(ms) {
  if (!job) return; const t0 = performance.now();
  while (performance.now() - t0 < ms) {
    const J = job; if (!J.c) { if (J.i >= J.spots.length) { job = null; J.done(J.out); return; } J.c = new Crowd({ ...J.o, spot: J.spots[J.i] }); J.c.bump = K.BUMP; for (const e of J.seq) J.c.push(e, EVO[e]); J.n = 0; J.x0 = J.c.you.x; J.y0 = J.c.you.y; J.sh = 0; continue; }
    for (let k = 0; k < 12; k++) { J.c.step(K.DT); J.n++; } J.sh = Math.max(J.sh, hyp(wrapd(J.c.you.x - J.x0), J.c.you.y - J.y0)); if (!J.c.busy() || J.n > 5400) { J.out.push({ spot: J.spots[J.i], max: J.c.max, avg: J.c.sum / J.c.ns, sh: J.sh }); J.i++; J.c = null; if (J.prog) J.prog(J.out, J.spots.length); }
  }
}
const EVO = { board: { n: 4, off: 0 }, door: { n: 3, off: 3 } };
function bars(el, out, n, me) { const mx = Math.max(60, ...out.map(o => o.max)), mn = Math.min(...out.map(o => o.max)); el.innerHTML = out.map(o => `<div class="mo-bar${o.spot === me ? ' me' : ''}"><span>${o.max === mn && out.length === n ? '👍 ' : ''}${SN[SPOTS[o.spot].id]}</span><i><u style="width:${Math.max(1.5, o.max / mx * 100)}%;background:${css(heatRGB(.2 + heatT(o.max) * .75))}"></u></i><b>${f0(o.max)} N<small>${kgs(o.max)} kg分</small></b></div>`).join('') + (out.length < n ? `<p class="mo-hint">計算中… ${out.length} / ${n}</p>` : ''); }

// ---------- ゲーム：らくな場所をよそう ----------
const LV = [{ n: 'やさしい', need: 7, r: [130, 150], sp: [0, 1, 2, 3, 4], seq: [['brake'], ['go'], ['board'], ['brake'], ['door']] }, { n: 'ふつう', need: 7, r: [160, 180], sp: [0, 1, 2, 3], seq: [['go', 'curveL'], ['curveR', 'brake'], ['board', 'go'], ['board', 'brake'], ['go', 'curveR'], ['curveL', 'brake']] }, { n: 'むずかしい', need: 8, r: [180, 200], sp: [0, 1, 2], seq: [['go', 'brake'], ['board', 'brake'], ['go', 'curveL', 'brake'], ['board', 'go'], ['curveL', 'brake'], ['door', 'curveR', 'go'], ['go', 'curveR']] }];
const G = { ph: 'off', lv: 0, k: 0, stars: 0, seq: [], res: null, log: [], used: [] };
const bestKey = l => 'simulab:manin-oshiai:best' + l, getBest = l => { try { return +localStorage.getItem(bestKey(l)) || 0; } catch (e) { return 0; } }, setBest = (l, v) => { try { localStorage.setItem(bestKey(l), v); } catch (e) { } };
function gameStart(lv) { G.lv = lv; G.k = 0; G.stars = 0; G.log = []; G.used = []; gameNext(); }
function gameNext(fix) {
  const L = LV[G.lv]; let i; do { i = Math.floor(Math.random() * L.seq.length); } while (G.used.includes(i)); G.used.push(i); G.seq = L.seq[i]; G.o = { rate: L.r[0] + Math.floor(Math.random() * 3) * (L.r[1] - L.r[0]) / 2, seed: 1 + Math.floor(Math.random() * 9999), z: S.z, mean: S.mean, spread: S.spread, drive: S.drive, wide: false };
  G.ph = 'pick'; G.all = null; G.mine = null; const keepS = [S.rate, S.seed, S.spot, S.x, S.wide]; const old = cr; G.pick = LV[G.lv].sp[0]; cr = new Crowd({ ...G.o, spot: G.pick }); cr.rec = 1; cr.P.forEach((p, i) => { const o = old && old.P[i]; p.dx = o ? o.dx : p.x; p.dy = o ? o.dy : p.y; }); for (const k in leg) delete leg[k]; origin(); resetMax(); lastEv = null; job = null; gameUi();
}
function gamePick(i) { if (G.ph !== 'pick') return; const old = cr; cr = new Crowd({ ...G.o, spot: i }); cr.rec = 1; cr.P.forEach((p, j) => { const o = old.P[j]; p.dx = o ? o.dx : p.x; p.dy = o ? o.dy : p.y; }); for (const k in leg) delete leg[k]; origin(); G.pick = i; sfx.tap(); gameUi(); }
const showScene = () => { const t = $('moWrap').getBoundingClientRect().top; if (t < 60 || t > innerHeight * .4) window.scrollBy({ top: t - 72, behavior: RM ? 'auto' : 'smooth' }); };
function gameGo() { if (G.ph !== 'pick') return; showScene(); G.ph = 'run'; cr.bump = K.BUMP; resetMax(); for (const e of G.seq) cr.push(e, EVO[e]); startJob({ o: G.o, spots: LV[G.lv].sp.filter(i => i !== G.pick), seq: G.seq, done: o => { G.all = o; gameCheck(); } }); sfx.tap(); gameUi(); }
function starOf(mine, all) { const v = all.map(a => a.max), mn = Math.min(...v), mx = Math.max(...v); return mine <= mn + 12 ? 3 : mine <= mn + (mx - mn) * .4 ? 2 : 1; }
function gameCheck() { if (G.ph === 'run' && G.mine !== null && G.all) { const all = [...G.all, { spot: G.pick, max: G.mine }].sort((a, b) => Math.round(a.max) - Math.round(b.max) || (b.spot === G.pick) - (a.spot === G.pick)); G.res = { all, star: starOf(G.mine, all) }; G.stars += G.res.star; G.log.push(G.res.star); G.k++; G.ph = G.k >= 3 ? 'end' : 'result'; if (G.ph === 'end' && G.stars > getBest(G.lv)) { G.newBest = getBest(G.lv) > 0; setBest(G.lv, G.stars); } G.res.star === 3 ? sfx.good() : sfx.so(); gameUi(); } }
const starS = n => '<span class="mo-star">' + '★'.repeat(n) + '<i>' + '★'.repeat(3 - n) + '</i></span>';
function reason() { const b = SPOTS[G.res.all[0].spot].id, w = SPOTS[G.res.all[G.res.all.length - 1].spot].id, s = G.seq; const r = []; if (s.includes('board') || s.includes('door')) r.push('乗ってくる人は、ドアの前からおくへおします。'); if (s.includes('brake')) r.push('ブレーキでは、みんなが前へよりかかるので、前がわのすみに力が集まりやすくなります。'); if (s.includes('go')) r.push('発車では、みんなが後ろへよりかかるので、後ろがわのすみに力が集まりやすくなります。'); if (s.some(e => e.startsWith('curve'))) r.push('カーブでは、まがる向きと反対がわのドアへ、力がかかります。'); return `いちばんらくだったのは「${SN[b]}」${Math.round(G.res.all[1].max) === Math.round(G.res.all[0].max) ? 'など' : ''}、いちばんおされたのは「${SN[w]}」。` + r.join(''); }
function gameUi() {
  const b = $('moGameBox'), ph = G.ph; document.querySelectorAll('[data-lv]').forEach(e => e.classList.toggle('on', +e.dataset.lv === G.lv)); let h = '';
  if (ph === 'pick') h = `<div class="mo-fore"><small>${G.k + 1} / 3 駅目　乗車率 ${G.o.rate}%${['', '　まん中は満員', '　A・B・Cだけ立てます'][G.lv]}</small><p>つぎに起きること：${G.seq.map((e, i) => `<b>${'①②③'[i]}${EN[e]}</b>`).join(' → ')}</p><p class="mo-sub">いちばんおされない場所を、絵の ${LV[G.lv].sp.map(i => 'ABCDE'[i]).join('・')} からタップ！</p></div><button type="button" class="mo-go" id="moGo">出発する！</button>`;
  else if (ph === 'run') h = `<div class="mo-fore"><small>${G.k + 1} / 3 駅目　走行中</small><p>${G.seq.map((e, i) => `<b>${'①②③'[i]}${EN[e]}</b>`).join(' → ')}</p><p class="mo-sub">${G.mine !== null ? 'ほかの場所の力を計算しています…' : 'おされる力の、いちばん大きい所をはかっています。'}</p></div>`;
  else if (ph === 'result' || ph === 'end') h = `<div class="mo-res"><p class="mo-resh">${starS(G.res.star)} ${G.res.star === 3 ? 'おみごと！ らくな場所でした' : G.res.star === 2 ? 'まずまず。もっとらくな場所がありました' : 'ぎゅうっ。ほかの場所がらくでした'}</p><div id="moGB"></div><p class="mo-sub">${reason()}</p></div>` + (ph === 'end' ? `<div class="mo-end"><small>${LV[G.lv].n}・3駅の合計</small><b>★ ${G.stars} / 9</b><small>${G.newBest ? '自己ベスト更新！' : '自己ベスト ★ ' + getBest(G.lv) + ' / 9'}　${G.stars >= LV[G.lv].need ? 'クリア！ 力の流れを読めています' : LV[G.lv].need + 'こでクリア。ブレーキは前、発車は後ろがヒント'}</small></div><button type="button" class="mo-go" id="moGo">もう1回</button>` : '<button type="button" class="mo-go" id="moGo">つぎの駅へ</button>');
  b.innerHTML = h; if (G.res && (ph === 'result' || ph === 'end')) bars($('moGB'), G.res.all, G.res.all.length, G.pick); const q = $('moGo'); if (q) q.onclick = () => { if (ph === 'pick') gameGo(); else if (ph === 'end') { G.newBest = false; G.pick = null; gameStart(G.lv); } else { G.pick = null; gameNext(); } if (mode === 'game' && G.ph === 'pick') showScene(); };
}
function setMode(m) { mode = m; demo = false; $('mLab').classList.toggle('on', m === 'lab'); $('mGame').classList.toggle('on', m === 'game'); $('mLab').setAttribute('aria-pressed', m === 'lab'); $('mGame').setAttribute('aria-pressed', m === 'game'); $('moLab').hidden = $('moLab2').hidden = m !== 'lab'; $('moStage').classList.toggle('lab', m === 'lab'); $('moGame').hidden = m !== 'game'; $('moMsg').hidden = m !== 'lab'; job = null; if (m === 'game') { G.pick = null; gameStart(G.lv); } else { G.ph = 'off'; make(true); resetMax(); ui(); msg('下のボタンで電車を動かして、力のつたわり方を見てみましょう。'); } $('moDemo').hidden = true; }

// ---------- 表示とそうさ ----------
const sizeS = z => { const b = bodyOf(z); return `身長 ${f0(b.h * 100)}cm・体重 ${f0(b.m)}kg・肩はば ${f0(b.sh * 100)}cm`; };
const guide = r => r < 125 ? '100%のめやす：座席につくか、つり革や、ドア近くの柱につかまれる' : r < 165 ? '150%のめやす：肩がふれ合わないくらい。ドアの近くの人が多くなる' : r < 190 ? '180%のめやす：肩がふれ合い、やや圧迫感。ドア近くは体の向きを変えにくい' : r <= 200 ? '200%のめやす：体がふれ合い、相当な圧迫感。ドア近くは身動きがとれない' : '国の資料のめやすは200%まで。ここから先は、ためし用です';
function syncSl() { $('sR').value = S.rate; $('sZ').value = Math.round(bodyOf(S.z).h * 100); $('sS').value = S.spread; }
function ui() {
  $('vR').textContent = S.rate + '%'; $('vRg').textContent = guide(S.rate); $('vZ').textContent = '身長 ' + $('sZ').value + 'cm'; $('vZg').textContent = sizeS(S.z); $('vS').textContent = S.spread === 0 ? '全員おなじ' : S.spread === 1 ? '実際のばらつき' : 'ばらつき ' + S.spread.toFixed(2).replace(/0$/, '') + '倍';
  document.querySelectorAll('[data-spot]').forEach(b => b.classList.toggle('on', cr.you.spot === +b.dataset.spot)); document.querySelectorAll('[data-mean]').forEach(b => b.classList.toggle('on', S.mean === +b.dataset.mean)); document.querySelectorAll('[data-drive]').forEach(b => b.classList.toggle('on', S.drive === +b.dataset.drive)); document.querySelectorAll('[data-wide]').forEach(b => b.classList.toggle('on', S.wide === !!+b.dataset.wide)); stats();
}
function stats() { const y = cr.you; $('oMax').textContent = f0(cr.max) + ' N'; $('oMaxS').textContent = 'だいたい ' + kgs(cr.max) + ' kg分'; $('oW').textContent = f0(cr.max / (y.m * 9.8) * 100) + '%'; $('oWS').textContent = `体重 ${f0(y.m)} kg とくらべて`; $('oSh').textContent = f0((cr.shift || 0) * 100) + ' cm'; $('oN').textContent = cr.P.length + K.SEATS + '人'; $('oNS').textContent = `立つ人${cr.P.length}・すわる人${K.SEATS}`; }
const touch = () => { if (demo) { demo = false; $('moDemo').hidden = true; } };
document.querySelectorAll('[data-ev]').forEach(b => b.addEventListener('click', () => { if (demo) { touch(); cr.q.length = 0; } if (!running) setRun(true); if (sound) audioOn(); sfx.tap(); fire(b.dataset.ev); ui(); }));
document.querySelectorAll('[data-spot]').forEach(b => b.addEventListener('click', () => { touch(); sfx.tap(); const s = SPOTS[+b.dataset.spot]; moveYou(s.x, s.y, +b.dataset.spot); msg(`「${SN[s.id]}」に立ちました。${cr.you.hold ? 'つり革（柱）につかまっています。' : 'つかまる物は、ありません。'}`); }));
document.querySelectorAll('[data-mean]').forEach(b => b.addEventListener('click', () => { touch(); S.mean = +b.dataset.mean; make(true); resetMax(); ui(); }));
document.querySelectorAll('[data-drive]').forEach(b => b.addEventListener('click', () => { touch(); S.drive = +b.dataset.drive; cr.drive = S.drive; ui(); }));
document.querySelectorAll('[data-wide]').forEach(b => b.addEventListener('click', () => { touch(); S.wide = !!+b.dataset.wide; cr.wide = S.wide; ui(); }));
let deb = 0; const later = () => { touch(); ui(); g.off?.(); clearTimeout(deb); deb = setTimeout(() => { make(true); resetMax(); ui(); }, 90); };
$('sR').addEventListener('input', e => { S.rate = +e.target.value; later(); }); $('sZ').addEventListener('input', e => { S.z = clamp((+e.target.value * 10 - SRC.H) / SRC.Hs, -1.65, 1.65); later(); }); $('sS').addEventListener('input', e => { S.spread = +e.target.value; later(); });
document.querySelectorAll('[data-rate]').forEach(b => b.addEventListener('click', () => { S.rate = +b.dataset.rate; syncSl(); later(); }));
$('moShuf').addEventListener('click', () => { touch(); S.seed = 1 + Math.floor(Math.random() * 9999); make(true); resetMax(); ui(); msg('乗っている人と、ならび方を変えました。同じ乗車率でも、力は変わります。'); });
$('moCmp').addEventListener('click', () => { touch(); const o = { rate: S.rate, seed: S.seed, z: S.z, mean: S.mean, spread: S.spread, drive: S.drive, wide: S.wide }; $('moCmp').disabled = true; $('moCmpT').textContent = `乗車率 ${S.rate}%・${sizeS(S.z)}`; bars($('moCmpB'), [], 6); $('moCmpB').innerHTML = '<p class="mo-hint">計算中…</p>'; startJob({ o, spots: [0, 1, 2, 3, 4, 5], seq: ['door', 'go', 'curveL', 'brake'], prog: (out, n) => bars($('moCmpB'), out, n), done: out => { const s = out.slice().sort((a, b) => a.max - b.max); bars($('moCmpB'), s, 6); $('moCmp').disabled = false; lastCmp = s; g.onCmp?.(s); $('moCmpT').innerHTML += `<br>いちばんらく：<b>${SN[SPOTS[s[0].spot].id]}</b>（${kgs(s[0].max)} kg分）／いちばんおされた：<b>${SN[SPOTS[s[5].spot].id]}</b>（${kgs(s[5].max)} kg分）`; } }); });
let lastCmp = null;
document.querySelectorAll('[data-lv]').forEach(b => b.addEventListener('click', () => { G.pick = null; G.newBest = false; gameStart(+b.dataset.lv); }));
$('mLab').addEventListener('click', () => setMode('lab')); $('mGame').addEventListener('click', () => setMode('game')); $('moToGame').addEventListener('click', () => { setMode('game'); $('resultPanel').scrollIntoView({ block: 'start' }); });
function setRun(v) { running = v; $('moPause').textContent = v ? '⏸ とめる' : '▶ うごかす'; $('moPause').setAttribute('aria-pressed', !v); if (v) kick(); }
$('moPause').addEventListener('click', () => setRun(!running)); $('moSnd').addEventListener('click', () => { sound = !sound; $('moSnd').textContent = sound ? '🔊 音あり' : '🔇 音なし'; $('moSnd').setAttribute('aria-pressed', sound); g.onSnd?.(sound); if (sound) { audioOn(); sfx.door(); } else if (AC) { hum.a.gain.value = 0; rub.a.gain.value = 0; } });
// 3Dの画面から：あなたを (x,y) へうつす（指ではなした所・タップした所）
const canMove = () => mode === 'lab' && cr.door === 'closed';
function put(x, y) { const m = hyp(wrapd(x - cr.you.x), y - cr.you.y); if (m <= .12) return; cr.you.dx = x; cr.you.dy = y; moveYou(x, y, -1); sfx.tap(); msg(cr.you.hold ? 'ここに立ちました。つり革（柱）につかまっています。' : 'ここに立ちました。つかまる物は、ありません。'); }
function tapAt(x, y) { if (!canMove() || y <= 0 || y >= K.W) return; touch(); moveYou(x, y, -1); sfx.tap(); msg('タップした場所に、うつりました。'); }

// ---------- 毎フレーム ----------
let acc = 0, last = 0, raf = 0, uiT = 0;
function tick(dt) {
  acc += dt; let n = 0; const c = cr;
  if (demo && !c.busy()) { demoT -= dt; if (demoT <= 0) { demoT = 1; fire(['brake', 'go', 'door', 'curve'][demoI++ % 4], 1); } }
  while (acc >= K.DT && n++ < 6) { acc -= K.DT; c.rec = acc < K.DT ? 1 : 0; c.step(K.DT); } if (n >= 6) acc = 0; onEvents();
  c.shift = Math.max(c.shift || 0, hyp(wrapd(c.you.x - c.x0), c.you.y - c.y0));
  if (mode === 'game' && G.ph === 'run' && G.mine === null && !c.busy()) { G.mine = c.max; gameUi(); gameCheck(); }
  for (const p of c.P) { if (p.dx === undefined) { p.dx = p.x; p.dy = p.y; } const k = Math.min(1, dt * 16); p.dx = wrapx(p.dx + wrapd(p.x - p.dx) * k); p.dy += (p.y - p.dy) * k; }
  // 力の線：ちらつかないように、なめらかにする
  for (const k in leg) leg[k].t = 0; const C = c.C; for (let i = 0; i < C.length; i += 7) { const a = C[i], b = C[i + 1], key = b ? (a.id < b.id ? a.id * 1000 + b.id : b.id * 1000 + a.id) : 'w' + a.id + '_' + Math.round(C[i + 5]) + Math.round(C[i + 6]); let L = leg[key]; if (!L) L = leg[key] = { f: 0, t: 0 }; L.a = a; L.b = b; L.x = C[i + 2]; L.y = C[i + 3]; L.t += C[i + 4]; } const kk = Math.min(1, dt * 14); for (const k in leg) { const L = leg[k]; L.f += (L.t - L.f) * kk; if (L.f < 2 && !L.t) delete leg[k]; }
  // 見た目：体のかたむき・外の景色
  lvx += ((-c.ax * .085 - lx) * 70 - lvx * 7) * dt; lvy += ((-c.ay * .085 - ly) * 70 - lvy * 7) * dt; lx += lvx * dt; ly += lvy * dt; const e = c.ev[0], st = e && e.door; vv += ((st ? 0 : e && e.type === 'brake' ? .3 : 1) - vv) * Math.min(1, dt * (st ? 4 : 1.2)); plat += ((st ? 1 : 0) - plat) * Math.min(1, dt * 7); px0 += vv * dt * (RM ? 1.2 : 5.5);
  ht += dt; hist.push([ht, c.you.Fs]); while (hist.length && ht - hist[0][0] > HN) hist.shift();
  if (AC && sound) { hum.a.gain.value = g.snd3 ? 0 : .05 + .07 * vv; hum.b.frequency.value = 90 + 160 * vv; rub.a.gain.value = clamp(c.you.Fs / 300, 0, 1) * .05; }
  g.after?.(dt);
}
// 3Dの1コマごとに呼ばれる。3Dが止まっている間（画面の外など）は、下の loop が進める
let ext3 = -1e9;
function frame(dt) { ext3 = performance.now(); if (running) { tick(dt); if (mt._v !== false) drawMeter(dt); if ((uiT += dt) > .1) { uiT = 0; if (gr._v !== false) drawGraph(); stats(); } } if (job) runJob(running ? 7 : 14); }
const kick = () => { };
if (window.IntersectionObserver) { const ob = new IntersectionObserver(es => { for (const e of es) e.target._v = e.isIntersecting; onScreen = !!(mt._v || gr._v); }); [mt, gr].forEach(c => ob.observe(c)); }
requestAnimationFrame(function loop(t) { requestAnimationFrame(loop); const dt = Math.min(.05, (t - last) / 1000 || .016); last = t; if (performance.now() - ext3 > 250 && !document.hidden && (onScreen || job)) { const e = ext3; frame(dt); ext3 = e; } });
const shareText = () => mode === 'game' && G.ph === 'end' ? `満員電車「らくな場所さがし」${LV[G.lv].n}で ★${G.stars}/9 でした！` : `満員電車の押し合いシミュレーター：乗車率${S.rate}%・${cr.you.spot >= 0 ? SN[SPOTS[cr.you.spot].id] : '自分でえらんだ場所'}で、おされる力は最大 ${f0(cr.max)}N（だいたい${kgs(cr.max)}kgのふくろの重さ）でした。`;
let rz = 0, lw = 0; window.addEventListener('resize', () => { if (mt.clientWidth === lw) return; clearTimeout(rz); rz = setTimeout(() => { lw = mt.clientWidth; size(); drawMeter(.016); drawGraph(); }, 120); });
size(); lw = mt.clientWidth; make(); syncSl(); ui(); drawScene(); drawMeter(.016); drawGraph(); msg('満員電車が走っています。色と線が、おされている力です。');
if (RM) { demo = false; $('moDemo').hidden = true; } kick();
// 3Dの画面へわたす物。計算は、上のプログラムのまま
Object.assign(g, { K, SPOTS, LV, SN, S, G, leg, hist, kgs, kg, f0, heatRGB, heatT, legal, wrapd, fire, EVO, Crowd, frame, shareText, canMove, touch, sfx, put, tapAt, gamePick, setMode,
  // 通し再生：今のようすを、とっておいて、もどす
  save() { return { S: { ...S }, G: { ...G }, cr, mode, running, demo, demoT, demoI, hist: hist.slice(), marks: marks.slice(), ht, plat, vv, lastEv, job, curveN, msg: $('moMsg').innerHTML }; },
  back(o) { Object.assign(S, o.S); for (const k in G) delete G[k]; Object.assign(G, o.G); cr = o.cr; mode = o.mode; demo = o.demo; demoT = o.demoT; demoI = o.demoI; hist.length = marks.length = 0; hist.push(...o.hist); marks.push(...o.marks); ht = o.ht; plat = o.plat; vv = o.vv; lastEv = o.lastEv; job = o.job; curveN = o.curveN; for (const k in leg) delete leg[k]; setRun(o.running); $('moDemo').hidden = !demo; msg(o.msg); syncSl(); ui(); },
  scene(o) { mode = 'lab'; demo = false; job = null; Object.assign(S, { rate: 180, z: 0, mean: 0, spread: 1, spot: 1, wide: false, drive: 1, seed: 7, x: null, y: null }, o); lastEv = null; plat = 0; make(false); resetMax(); if (!running) setRun(true); syncSl(); ui(); },
  ev(l) { for (const e of l) cr.push(e, EVO[e]); },
  // 6つの場所を、同じ人たちの中でくらべる（③と同じ計算）
  six(o, seq) { return SPOTS.map((s, i) => { const c = new Crowd({ rate: 180, z: 0, mean: 0, spread: 1, drive: 1, seed: 7, wide: false, ...o, spot: i }); c.bump = K.BUMP; for (const e of seq) c.push(e, EVO[e]); let n = 0; while (n++ < 5400) { c.step(K.DT); if (!c.busy()) break; } return { spot: i, max: c.max }; }); } });
Object.defineProperties(g, { cr: { get: () => cr }, lx: { get: () => lx }, ly: { get: () => ly }, px0: { get: () => px0 }, plat: { get: () => plat }, vv: { get: () => vv }, mode: { get: () => mode }, demo: { get: () => demo }, running: { get: () => running }, lastCmp: { get: () => lastCmp } });
window.__t = { K, SRC, Crowd, SPOTS, LV, G, S, starOf, EVO, bodyOf, get c() { return cr; }, run(o, seq) { const c = new Crowd(o); for (const e of seq || []) c.push(e, EVO[e]); let n = 0; while (c.busy() && n++ < 6000 || n < 60) c.step(K.DT); return { max: +c.max.toFixed(1), kg: +kg(c.max).toFixed(2), n: c.P.length }; }, bench(n) { const a = performance.now(); for (let i = 0; i < n; i++) tick(1 / 60); const b = performance.now(); for (let i = 0; i < n; i++) { drawScene(); drawMeter(.016); } return [+((b - a) / n).toFixed(2), +((performance.now() - b) / n).toFixed(2)]; }, fire, moveYou, setMode, gamePick, gameGo, get s() { return { mode, rate: S.rate, F: +cr.you.Fs.toFixed(1), max: +cr.max.toFixed(1), n: cr.P.length, door: cr.door, spot: cr.you.spot, hold: cr.you.hold, demo, job: !!job, ph: G.ph, k: G.k, stars: G.stars, log: G.log, cmp: lastCmp }; } };
})();
