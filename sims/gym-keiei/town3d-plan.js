// ジムの街：地図。道・川・線路・区画・家の場所・通り道。まっすぐな碁盤（u,v）の上で考えて、最後にゆるく曲げて世界（x,z）にする
// 1＝およそ30メートル。自分のジムは (0,4) のあたり。手前（カメラのほう）が +z、おくが −z
import { PI, TAU, clamp, lerp, smooth, rng, hash } from './rokka3d-core.js';
export const BX = { x0: -50, z0: -64, x1: 50, z1: 36 };
export const WID = [0, 1.05, 1.75, 3.5], SID = [0, 0, .36, .50];                  // 車道のはば・歩道のはば（1 細い道 2 ふつうの道 3 大きな道）
export const R1 = 13.5, R2 = 28;                                                   // 歩いて10分・自転車や車で15分
export const WY = -.95;                                                            // 水面の高さ
const half = t => WID[t] / 2 + SID[t], C0 = 7, K0 = 9;
export const reach = d => d <= 800 ? Math.max(5.2, R1 * d / 800) : R1 + 15.5 * (1 - Math.exp(-(d - 800) / 1300));   // メートル → 絵の中の遠さ

// 場所ごとの街の形。zones：[種類, 左の列, 右の列, 上の行, 下の行]（自分のますを 0,0 として）
const LOC = {
  eki: { wa: .5, wb: .5, tv: { 0: 2, 1: 2, '-3': 2, 4: 2 }, th: { 0: 2, 1: 3, '-1': 2, 4: 2 }, rail: -2, z: [['station', 0, 2, -1, -1], ['park', -3, -3, 1, 1], ['school', 4, 5, 2, 3], ['mall', -3, -2, -1, -1]], ty: (c, r, h) => { const d = Math.hypot(c - 1, (r + 1) * 1.2); return r > 0 && Math.abs(c) < 2 ? 'shop' : d < 2.6 ? 'office' : d < 4.2 ? (h < .5 ? 'office' : 'apt') : h < .22 ? 'apt' : 'house'; } },
  juta: { wa: 2.1, wb: 1.5, tv: { 1: 2, '-4': 2 }, th: { 1: 2, '-2': 2 }, river: 4, z: [['park', 1, 2, -1, -1], ['school', -4, -3, -3, -2], ['danchi', 1, 2, -4, -4], ['shrine', -2, -2, 2, 2]], ty: (c, r, h) => h < .06 ? 'apt' : 'house' },
  road: { wa: .7, wb: .6, tv: { 2: 2, '-3': 2, 5: 2 }, th: { 1: 3, '-3': 2 }, z: [['park', -3, -3, -2, -2], ['school', 3, 4, -4, -3], ['home', 2, 3, 1, 1], ['field', -6, -5, -3, -2], ['field', 5, 6, 2, 3], ['field', -5, -4, 2, 3], ['field', 4, 5, -6, -5]], ty: (c, r, h) => r === 0 || r === 1 ? 'road' : h < .08 ? 'apt' : 'house' },
  shote: { wa: 1.1, wb: .9, tv: { 1: 2, 4: 2, '-3': 2 }, th: { 1: 2, '-3': 2 }, rail: -6, arc: [1, -5, 0], z: [['park', -3, -3, -1, -1], ['shrine', 3, 3, -3, -3], ['school', -5, -4, 1, 2]], ty: (c, r, h) => (c === 0 || c === 1) && r <= 0 && r > -6 ? 'arc' : Math.abs(c) < 3 && Math.abs(r) < 3 ? (h < .5 ? 'shop' : 'house') : h < .10 ? 'apt' : 'house' },
  soko: { wa: 0, wb: 0, tv: { 0: 2, 3: 2, '-1': 2 }, th: { 1: 2, '-2': 3, 3: 2 }, river: -3, z: [['fac', 1, 2, -1, -1], ['yard', -2, -1, -1, 0], ['fac', -1, 0, -4, -3], ['ware', 1, 2, -4, -3], ['ware', -2, -1, 1, 2], ['tank', 4, 5, -4, -4], ['park', 3, 3, 1, 1], ['ware', -6, -5, -2, -1], ['fac', -6, -5, 1, 2], ['ware', -6, -5, -5, -4]], ty: (c, r, h) => c >= 3 ? (h < .22 ? 'apt' : 'house') : c < -3 ? (h < .6 ? 'ware' : 'fac') : r > 0 ? (h < .5 ? 'house' : 'ware') : h < .75 ? 'ware' : 'fac' },
};

export class Plan {
  constructor(loc, seed) {
    const L = this.L = LOC[loc] || LOC.juta, R = this.r = rng(seed * 7919 + 31), j = k => (R() - .5) * 2 * k; this.loc = loc; this.seed = seed; this.wp = R() * TAU; this.wq = R() * TAU;
    const U = this.U = [-50, -45.5, -38.5, -31.5, -24.5, -17.5, -10.5, -3.5, 3.5, 10.5, 17.5, 24.5, 31.5, 38.5, 45.5, 50].map((v, i) => i < 1 || i > 14 || i === C0 || i === C0 + 1 ? v : v + j(.45)), V = this.V = [-64, -57, -50, -43, -36, -29, -22, -15, -8, -1, 6, 13, 20, 27, 36].map((v, i) => i < 1 || i > 13 || i === K0 || i === K0 + 1 ? v : v + j(.4)), nc = this.nc = U.length - 1, nr = this.nr = V.length - 1;
    // 川・線路は、1つのますを細くして通す
    this.rc = L.river === undefined ? -1 : C0 + L.river; if (this.rc >= 0) { const m = (U[this.rc] + U[this.rc + 1]) / 2; U[this.rc] = m - 3.3; U[this.rc + 1] = m + 3.3; } this.rr = L.rail === undefined ? -1 : K0 + L.rail; if (this.rr >= 0) { const b = V[this.rr + 1]; V[this.rr] = b - 3.6; }
    if (L.th[1] === 3) V[K0 + 1] = 6.7;
    const tv = i => i < 1 || i > nc - 1 ? 0 : L.tv[i - C0] || 1, th = k => k < 1 || k > nr - 1 ? 0 : L.th[k - K0] || 1; this.tv = U.map((_, i) => tv(i)); this.th = V.map((_, k) => th(k));
    // 大きな区画
    const Z = this.zones = L.z.map(([k, a, b, c, d]) => ({ k, c0: a + C0, c1: b + C0, r0: c + K0, r1: d + K0 })), zn = this.zn = (c, k) => Z.find(z => c >= z.c0 && c <= z.c1 && k >= z.r0 && k <= z.r1);
    // 交差点と道
    this.nd = []; this.ed = []; const ni = new Map(), node = (i, k) => { const q = i * 100 + k; if (!ni.has(q)) { ni.set(q, this.nd.length); this.nd.push({ i, k, u: U[i], v: V[k], e: [] }); } return ni.get(q); }, edge = (i, k, i2, k2, ty, x) => { const a = node(i, k), b = node(i2, k2), A = this.nd[a], B = this.nd[b], e = { id: this.ed.length, a, b, ty, hz: k === k2, c: i, k, ...x }; e.len = Math.hypot(A.u - B.u, A.v - B.v); this.ed.push(e); A.e.push(e.id); B.e.push(e.id); };
    for (let i = 1; i < nc; i++) for (let k = 0; k < nr; k++) { const a = zn(i - 1, k), b = zn(i, k); if (a && a === b) continue; const t = this.tv[i], x = {}; if (k === this.rr) { if (t < 2 && i !== C0 + 6 && i !== C0 - 5) continue; x.cross = 1; } if (L.arc && i === C0 + L.arc[0] && k >= K0 + L.arc[1] && k <= K0 + L.arc[2]) x.arc = 1; if (t === 1 && !x.cross && hash(i * 3.7 + seed, k * 5.1) < .16 && Math.abs(i - C0) + Math.abs(k - K0) > 2) continue; edge(i, k, i, k + 1, t, x); }
    for (let k = 1; k < nr; k++) for (let c = 0; c < nc; c++) { const a = zn(c, k - 1), b = zn(c, k); if (a && a === b) continue; const t = this.th[k], x = {}; if (c === this.rc) { if (t < 2 && (k + seed) % 3) continue; x.br = 1; } edge(c, k, c + 1, k, t, x); }
    this._blocks(); this._life();
  }
  // 碁盤 → 世界（ふちでは曲げない）
  W(u, v) { const L = this.L, a = 1 - Math.min(1, (u / 50) ** 2), b = 1 - Math.min(1, ((v + 14) / 50) ** 2); return [u + a * b * L.wa * (Math.sin(v * .105 + this.wp) - Math.sin(4 * .105 + this.wp)), v + a * b * L.wb * (Math.sin(u * .098 + this.wq) - Math.sin(this.wq))]; }
  dir(u, v, du, dv) { const e = .06, a = this.W(u - du * e, v - dv * e), b = this.W(u + du * e, v + dv * e), x = b[0] - a[0], z = b[1] - a[1], l = Math.hypot(x, z) || 1; return [x / l, z / l]; }
  ry(u, v, du, dv) { const d = this.dir(u, v, du, dv); return Math.atan2(d[0], d[1]); }                                     // 正面(+z)を du,dv に向ける回転
  pts(e, n = 6, o = 0) { const A = this.nd[e.a], B = this.nd[e.b], P = []; for (let i = 0; i <= n; i++) { const t = i / n, u = lerp(A.u, B.u, t), v = lerp(A.v, B.v, t); if (o) { const d = this.dir(u, v, B.u - A.u ? 1 : 0, B.v - A.v ? 1 : 0), p = this.W(u, v); P.push([p[0] - d[1] * o, p[1] + d[0] * o]); } else P.push(this.W(u, v)); } return P; }
  // ますの内がわ（道のはばを引いたもの）
  cell(c0, c1, k0, k1) { const { U, V, nc, nr } = this, L = this.L, hv = (i, m) => { let t = 0; for (let k = k0; k <= k1; k++) if (this.ed.some(e => !e.hz && e.c === i && e.k === k)) t = this.tv[i]; return half(t) + (t ? .06 : m); }, hh = (k, m) => { let t = 0; for (let c = c0; c <= c1; c++) if (this.ed.some(e => e.hz && e.k === k && e.c === c)) t = this.th[k]; return half(t) + (t ? .06 : m); }; return { u0: U[c0] + hv(c0, .1), u1: U[c1 + 1] - hv(c1 + 1, .1), v0: V[k0] + hh(k0, .1), v1: V[k1 + 1] - hh(k1 + 1, .1) }; }
  // ---- 区画と、家の場所
  _blocks() {
    const { nc, nr, L, seed } = this; this.blocks = []; let id = 16; for (const z of this.zones) Object.assign(z, this.cell(z.c0, z.c1, z.r0, z.r1), { id: id += 4 }); id += 8;
    const face = { s: [0, 1], n: [0, -1], w: [-1, 0], e: [1, 0] }, mk = (B, u, v, w, d, f, ty, row, x = {}) => { const p = this.W(u, v), h = hash(id * 1.31 + seed, 7), nf = ty === 'apt' ? 3 + Math.floor(h * 5) : ty === 'office' ? 3 + Math.floor(h * h * 7) : 2, l = { B, u, v, w, d, f, ty, row, x: p[0], z: p[1], ry: this.ry(u, v, ...face[f]), id, nf, sd: hash(id * 7.7, seed) * 9973 | 0, ...x }; id += ty === 'apt' ? nf + 1 : 1; B.lots.push(l); return l; };
    for (let c = 0; c < nc; c++) for (let k = 0; k < nr; k++) {
      if (c === this.rc || k === this.rr || this.zn(c, k)) continue; const q = this.cell(c, c, k, k), rc = c - C0, rk = k - K0, me = rc === 0 && rk === 0, h = hash(c * 3.3 + seed, k * 9.1 + 2), ty = L.ty(rc, rk, h), B = { c, k, ...q, ty, lots: [], me, id: this.blocks.length }; this.blocks.push(B); const w = q.u1 - q.u0, d = q.v1 - q.v0, m = (q.v0 + q.v1) / 2, uc = (q.u0 + q.u1) / 2, near = Math.abs(rc) < 2 && rk > 0 && rk < 4, far = Math.hypot(uc, (q.v0 + q.v1) / 2 - 4);
      const row = (r, v0, v1, f, t, n) => { let u = q.u0; for (let i = 0; i < n; i++) { const e = i === n - 1 ? q.u1 : u + w / n * (.9 + .2 * hash(c * 7 + i, k * 3 + r)); mk(B, (u + e) / 2, (v0 + v1) / 2, e - u - .08, v1 - v0 - .08, f, t(i), r); u = e; } };
      if (me) { row(0, q.v0, m - .5, 'n', i => ty === 'ware' || ty === 'fac' ? 'house' : i ? 'house' : 'shop', 3); mk(B, uc, (m - .5 + q.v1) / 2, w - .1, q.v1 - m + .4, 's', 'me', 1); continue; }
      if (ty === 'ware' || ty === 'fac') { if (h < .35) { mk(B, uc, (q.v0 + m) / 2, w - .2, m - q.v0 - .2, 'n', 'ware', 0); mk(B, uc, (m + q.v1) / 2, w - .2, q.v1 - m - .2, 's', 'ware', 1); } else mk(B, uc, m, w - .3, d - .3, 's', ty, 2); continue; }
      if (ty === 'arc') { const f = rc === 0 ? 'e' : 'w', ux = rc === 0 ? q.u1 - 1.35 : q.u0 + 1.35; for (let i = 0; i < 3; i++) mk(B, ux, lerp(q.v0, q.v1, (i + .5) / 3), d / 3 - .06, 2.6, f, 'arc', 2); const a = rc === 0 ? q.u0 : q.u0 + 2.8, b = rc === 0 ? q.u1 - 2.8 : q.u1; for (let i = 0; i < 3; i++) mk(B, (a + b) / 2, lerp(q.v0, q.v1, (i + .5) / 3), d / 3 - .1, b - a - .1, rc === 0 ? 'w' : 'e', h * 7 % 1 < .4 && i === 1 ? 'shop' : 'house', 2); continue; }
      if (ty === 'road') { const S = rk === 0 ? 's' : 'n', a = rk === 0 ? m - .4 : q.v0, b = rk === 0 ? q.v1 : m + .4, g = hash(c * 5.3, k + seed); mk(B, uc, (a + b) / 2, w - .1, b - a, S, g < .16 ? 'gas' : g < .34 ? 'conv' : 'road', rk === 0 ? 1 : 0); rk === 0 ? row(0, q.v0, a - .05, 'n', () => 'house', 3) : row(1, b + .05, q.v1, 's', () => 'house', 3); continue; }
      if (ty === 'office') { const lo = near || rk > 0 && Math.abs(rc) < 3; row(0, q.v0, m, 'n', i => hash(c + i, k) < .7 ? 'office' : 'shop', 2); row(1, m, q.v1, 's', i => hash(c + i * 3, k + 5) < .75 ? 'office' : 'shop', hash(c, k * 3) < .5 ? 2 : 3); if (lo) for (const l of B.lots) l.nf = Math.min(l.nf, 3); continue; }
      const cv = hash(c * 1.9 + seed, k * 4.3) < .055 && far < 34; for (const r of [0, 1]) { const f = r ? 's' : 'n', a = r ? m : q.v0, b = r ? q.v1 : m; if (ty === 'apt' && r === (h * 31 % 1 < .5 ? 0 : 1) && !(near && r)) { mk(B, uc, (a + b) / 2, w - .3, b - a - .1, f, 'apt', r); continue; } if (cv && r) { mk(B, uc, (a + b) / 2, w - .1, b - a - .1, f, 'conv', r); continue; } const g = hash(c * 2.7 + r, k * 6.1 + seed); if (ty === 'house' && g < .055) { mk(B, uc, (a + b) / 2, w - .1, b - a - .1, f, g < .03 ? 'park1' : 'apt2', r); continue; } row(r, a, b, f, i => ty === 'shop' ? (hash(c * 9 + i, k * 5 + r) < .55 ? 'shop' : 'house') : hash(c * 9 + i, k * 5 + r) < .035 ? 'shop' : 'house', 3); }
    }
    this.nid = id; if (id > 2040) console.warn('家の番号が多すぎます', id);
    // 相手のジムを置ける所：1つの列（小さなジム）・1つのます全部（大きなジム）
    this.sites = []; for (const B of this.blocks) { if (B.me || B.c < 1 || B.c > nc - 2 || B.k < 2 || B.k > nr - 2) continue; const w = B.u1 - B.u0, m = (B.v0 + B.v1) / 2, uc = (B.u0 + B.u1) / 2, A = { B, uc, sm: 0 }; const p = this.W(uc, m), q = this.W(uc, (m + B.v1) / 2); this.sites.push({ ...A, big: 1, w, d: B.v1 - B.v0, x: p[0], z: p[1], ry: this.ry(uc, m, 0, 1), key: B.id + 'L' }); if (B.ty !== 'arc' && !(B.ty === 'ware' && B.lots.length < 2) && B.ty !== 'fac') this.sites.push({ ...A, big: 0, w, d: B.v1 - m, x: q[0], z: q[1], ry: this.ry(uc, (m + B.v1) / 2, 0, 1), key: B.id + 'S' }); else if (B.ty === 'arc') { const e = B.c === C0 ? 1 : -1, u = e > 0 ? B.u1 - 1.35 : B.u0 + 1.35, s = this.W(u, m); this.sites.push({ ...A, big: 0, w: B.v1 - B.v0, d: 2.6, x: s[0], z: s[1], ry: this.ry(u, m, e, 0), key: B.id + 'S', arc: e }); } else { this.sites.push({ ...A, big: 0, w, d: B.v1 - B.v0, x: p[0], z: q[1], ry: this.ry(uc, m, 0, 1), key: B.id + 'L' }); } }
    this.me = this.blocks.find(b => b.me).lots.find(l => l.ty === 'me'); const f = this.W(this.me.u, this.V[K0 + 1]); this.door = [f[0], f[1]];
  }
  // 相手を、決まった遠さと向きの、近い空き地へ。一度決めた所は動かさない
  // 自分のジムを、手前でかくす場所はさける（いつものカメラは、すこし左の手前から見る）
  _cov(s, bg) { const d = s.z - this.me.z; return d > .5 && d < 15 && Math.abs(s.x - this.me.x + .26 * d) < (bg ? 5.2 : 3.4) ? (bg ? 15 : 6) * (1 - d / 18) : 0; }
  assign(rivals, mem) {
    const out = new Map(), used = new Set(); for (const r of rivals) { const s = mem.get(r.id); if (s && s.P === this && (s.big === (BIG.has(r.kind) ? 1 : 0)) && !used.has(s.B.id)) { out.set(r.id, s); used.add(s.B.id); } }
    for (const r of rivals) { if (out.has(r.id)) continue; const D = reach(Math.max(60, r.d || 500)), a = r.ang || 0, x = clamp(this.me.x + Math.cos(a) * D, -41, 41), sz = Math.sin(a) * D, z = clamp(this.me.z + (sz > 6 ? 6 + (sz - 6) * .62 : sz), -46, 22), bg = BIG.has(r.kind) ? 1 : 0; let b = null, m = 1e9; for (const s of this.sites) { if (s.big !== bg || used.has(s.B.id)) continue; const e = Math.hypot(s.x - x, s.z - z) + (Math.abs(s.x - this.me.x) < 4 && s.z > this.me.z ? 2.2 : 0) + (s.key.endsWith('L') && !bg ? 1 : 0) + (bg && s.z > this.me.z + 7 ? 5 + Math.max(0, 11 - Math.abs(s.x - this.me.x)) * .5 : 0) + this._cov(s, bg); if (e < m) { m = e; b = s; } } if (b) { b.P = this; out.set(r.id, b); used.add(b.B.id); } } return out;
  }
  // ---- 灯り・電柱・木・人の通り道
  _life() {
    const R = this.r, { nd, ed } = this; this.lamps = []; this.poles = []; this.trees = []; this.wires = [];
    const wd = nd.map(() => [0, 0]), rl = e => this.rr >= 0 && e.hz && (e.k === this.rr || e.k === this.rr + 1); for (const e of ed) for (const n of [e.a, e.b]) wd[n][e.hz ? 1 : 0] = Math.max(wd[n][e.hz ? 1 : 0], half(e.ty)); // 交わる道のはば
    for (const e of ed) { if (e.arc) continue; const h = half(e.ty) - (e.ty > 1 ? .12 : -.06), n = e.ty === 3 ? 3 : e.ty === 2 ? 2 : 1; const far = Math.hypot(nd[e.a].u, nd[e.a].v - 4) > 40, c = e.hz ? 'u' : 'v', w = e.hz ? 0 : 1, up = nd[e.a][c] < nd[e.b][c], lo = Math.min(nd[e.a][c], nd[e.b][c]) + wd[up ? e.a : e.b][w] + .25, hi = Math.max(nd[e.a][c], nd[e.b][c]) - wd[up ? e.b : e.a][w] - .25, fit = y => lo < hi ? Math.max(lo, Math.min(hi, y)) : (lo + hi) / 2; /* 交わる道に出ない所 */ for (let i = 0; i < n; i++) { if (e.ty === 1 && hash(e.id, 3) < .35) continue; const s = rl(e) ? (e.k === this.rr ? -1 : 1) : e.ty === 3 ? (i & 1 ? -1 : 1) : hash(e.id, i + 5) < .5 ? 1 : -1, t = (i + .5) / n, A = nd[e.a], B = nd[e.b], u = e.hz ? fit(lerp(A.u, B.u, t)) : lerp(A.u, B.u, t), v = e.hz ? lerp(A.v, B.v, t) : fit(lerp(A.v, B.v, t)), d = this.dir(u, v, e.hz ? 1 : 0, e.hz ? 0 : 1), p = this.W(u, v), o = h * s; if (e.br || e.cross) continue; (e.ty === 1 && !far ? this.poles : this.lamps).push({ x: p[0] - d[1] * o, z: p[1] + d[0] * o, a: Math.atan2(d[1] * s, -d[0] * s), ty: e.ty, far }); if (e.ty > 1 && !e.br && hash(e.id, i + 9) < .8) { // 街路樹は、街灯のむかい。交わる道と線路には、出さない
        const y = fit((e.hz ? u : v) + 1.3), uu = e.hz ? y : u, vv = e.hz ? v : y, q = this.W(uu, vv), f = this.dir(uu, vv, e.hz ? 1 : 0, e.hz ? 0 : 1), k = (rl(e) ? -1 : 1) * o * .98, sz = .55 + .2 * R(); if (lo < hi) this.trees.push({ x: q[0] + f[1] * k, z: q[1] - f[0] * k, s: sz, k: 0, st: 1 }); } } }
    // 通り道：自分のジムへの近道（家ごと）と、街を歩く人の道
    const E = ed.filter(e => e.hz && e.k === K0 + 1 && e.c === C0)[0]; this.home = this.tree(E ? E.id : 0, .5);
  }
  // 行き先（道の上の1点）への近道
  tree(eid, t) { const n = this.nd.length, D = new Float32Array(n).fill(1e9), nx = new Int16Array(n).fill(-1), done = new Uint8Array(n), E = this.ed[eid]; D[E.a] = E.len * t; D[E.b] = E.len * (1 - t); nx[E.a] = nx[E.b] = eid; for (let q = 0; q < n; q++) { let b = -1, m = 1e8; for (let i = 0; i < n; i++) if (!done[i] && D[i] < m) { m = D[i]; b = i; } if (b < 0) break; done[b] = 1; for (const id of this.nd[b].e) { const e = this.ed[id], o = e.a === b ? e.b : e.a, w = m + e.len; if (w < D[o]) { D[o] = w; nx[o] = id; } } } return { e: eid, t, D, nx }; }
  // 道の上の1点（道の番号と、0〜1）から、tree の行き先までの線（世界の点の列）
  route(T, eid, t, off = 0) {
    const e = this.ed[eid], P = [], add = (E, a, b) => { const A = this.nd[E.a], B = this.nd[E.b], L = Math.hypot(A.u - B.u, A.v - B.v) * Math.abs(b - a), n = Math.max(1, Math.round(L / 2.4)), o = typeof off === 'function' ? off(E) : off; for (let i = 0; i <= n; i++) { const f = i === 0 && o ? Math.min(.22, 1.2 / Math.max(L, 1)) : i === n && o ? 1 - Math.min(.22, 1.2 / Math.max(L, 1)) : i / n, s = lerp(a, b, f), u = lerp(A.u, B.u, s), v = lerp(A.v, B.v, s), p = this.W(u, v), d = this.dir(u, v, Math.sign((B.u - A.u) * (b - a)), Math.sign((B.v - A.v) * (b - a))); P.push([p[0] - d[1] * o, p[1] + d[0] * o]); } }; if (T.e === eid) { add(e, t, T.t); return P; } const L = e.len; let n = T.D[e.a] + L * t < T.D[e.b] + L * (1 - t) ? e.a : e.b; add(e, t, n === e.a ? 0 : 1); for (let q = 0; q < 60; q++) { const id = T.nx[n]; if (id < 0) break; const g = this.ed[id], a = n === g.a; if (id === T.e) { add(g, a ? 0 : 1, T.t); break; } add(g, a ? 0 : 1, a ? 1 : 0); n = a ? g.b : g.a; } return P;
  }
  // 家の前の道（番号と 0〜1）
  gate(l) { const { U, V } = this, B = l.B, hz = l.f === 's' || l.f === 'n', k = l.f === 's' ? B.k + 1 : B.k, c = l.f === 'e' ? B.c + 1 : B.c, e = hz ? this.ed.find(e => e.hz && e.k === k && e.c === B.c) : this.ed.find(e => !e.hz && e.c === c && e.k === B.k); if (!e) return null; const t = hz ? (l.u - U[B.c]) / (U[B.c + 1] - U[B.c]) : (l.v - V[B.k]) / (V[B.k + 1] - V[B.k]); return [e.id, clamp(t, .02, .98)]; }
}
export const BIG = new Set(['big', 'city', 'swim']);
export const MEC = [C0, K0];
