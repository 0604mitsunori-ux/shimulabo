// バーベルと続く道の3D：形を作る道具（2026-12-27 担当B。旅館版 choba3d-geo.js の写し）
// 1つの形に、色・模様の番号・ざらつき・金属・ぬれ・すけ・でこぼこ・部品の番号を、頂点ごとに持たせる。だから材質は1つで済み、描く回数がへる。
// 細かい物（米つぶ・大根のけん・衣のかけら）は fine に分けて、影や映りこみでは省く。
import * as THREE from '../../assets/three/three.module.js';
export { THREE };
export const { min, max, abs, sin, cos, sqrt, floor, round, hypot, PI, sign, pow, exp, atan2 } = Math, TAU = Math.PI * 2;
export const rng = (s = 1) => () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, lerp = (a, b, k) => a + (b - a) * k, smooth = (a, b, v) => { v = clamp((v - a) / (b - a)); return v * v * (3 - 2 * v); };
// なめらかな乱れ（3つの数から）
const hs = (x, y, z) => { let h = Math.imul(x, 374761393) + Math.imul(y, 668265263) + Math.imul(z, 1274126177) | 0; h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
export const ns = (x, y = 0, z = 0) => { const X = floor(x), Y = floor(y), Z = floor(z); let a = x - X, b = y - Y, c = z - Z; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); c = c * c * (3 - 2 * c); const h = (i, j, k) => hs(X + i, Y + j, Z + k); return lerp(lerp(lerp(h(0, 0, 0), h(1, 0, 0), a), lerp(h(0, 1, 0), h(1, 1, 0), a), b), lerp(lerp(h(0, 0, 1), h(1, 0, 1), a), lerp(h(0, 1, 1), h(1, 1, 1), a), b), c) * 2 - 1; };
export const fbm = (x, y = 0, z = 0, o = 3) => { let s = 0, a = .5; for (let i = 0; i < o; i++) { s += a * ns(x, y, z); x = x * 2.03 + 7.1; y = y * 2.03 + 3.7; z = z * 2.03 + 5.3; a *= .5; } return s; };

const FX = (() => {   // 角を落とした箱の面の並び（角ごとに3つの頂点）
  const b = .8, P = [], N = []; for (let c = 0; c < 8; c++) for (let a = 0; a < 3; a++) { const s = [c & 1 ? 1 : -1, c & 2 ? 1 : -1, c & 4 ? 1 : -1]; P.push(s.map((v, i) => i === a ? v : v * b)); N.push(s.map((v, i) => i === a ? v : 0)); }
  const tri = (i, j, k) => { const p = P[i], q = P[j], r = P[k], u = q.map((v, n) => v - p[n]), w = r.map((v, n) => v - p[n]), n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], o = p.map((v, n) => v + q[n] + r[n]); return n[0] * o[0] + n[1] * o[1] + n[2] * o[2] > 0 ? [i, j, k] : [i, k, j]; };
  const quad = (a, b, c, d) => [...tri(a, b, c), ...tri(a, c, d)], F = [], E = [];
  for (let a = 0; a < 3; a++) { const A = 1 << a, B = 1 << (a + 1) % 3, C = 1 << (a + 2) % 3; for (const s of [0, A]) F.push(...quad(s * 3 + a, (s | B) * 3 + a, (s | B | C) * 3 + a, (s | C) * 3 + a)); const p = (a + 1) % 3, q = (a + 2) % 3; for (const s of [0, B]) for (const t of [0, C]) E.push(...quad((s | t) * 3 + p, (s | t | A) * 3 + p, (s | t | A) * 3 + q, (s | t) * 3 + q)); }
  for (let c = 0; c < 8; c++) E.push(...tri(c * 3, c * 3 + 1, c * 3 + 2)); return { N, F, E };
})();

export class Geo {
  constructor(cap = 24000) { this.cap = cap; this.ic = cap * 3; this.P = new Float32Array(cap * 3); this.N = new Int8Array(cap * 4); this.U = new Float32Array(cap * 2); this.C = new Uint8Array(cap * 4); this.M = new Uint8Array(cap * 4); this.G = new Uint8Array(cap * 4); this.I = new Uint32Array(cap * 3); this.J = new Uint32Array(cap); this.nv = this.ni = this.nj = 0; this.X = [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0]; this.S = []; this.r = rng(5); this.lo = 1; this.id = 0; this.fine = false; this.co = this._j = 0; this.uo = this.vo = 0; this.m(0, 0xffffff); }
  grow() { const g = (a, k) => { const b = new a.constructor(this.cap * 2 * k); b.set(a); return b; }; this.P = g(this.P, 3); this.N = g(this.N, 4); this.U = g(this.U, 2); this.C = g(this.C, 4); this.M = g(this.M, 4); this.G = g(this.G, 4); this.cap *= 2; }
  tri(a, b, c) { if (this.ni + 3 > this.I.length) { const b2 = new Uint32Array(this.I.length * 2); b2.set(this.I); this.I = b2; } const I = this.I; I[this.ni++] = a; I[this.ni++] = b; I[this.ni++] = c; if (this.fine || this._j) return; this.tj(a, b, c); }
  tj(a, b, c) { if (this.nj + 3 > this.J.length) { const b2 = new Uint32Array(this.J.length * 2); b2.set(this.J); this.J = b2; } const J = this.J; J[this.nj++] = a; J[this.nj++] = b; J[this.nj++] = c; }
  // 影や映りこみ用の、あらい面（co を立てた時だけ）：点はそのままで、1つおき・2つおきにつなぐ。o＝面の向き
  rough(n0, W, rows, cols, o) { this._j = 0; if (this.fine) return; const st = n => n >= 36 ? 3 : n >= 10 ? 2 : 1, su = st(cols), sv = st(rows); for (let j = 0; j < rows; j += sv) { const J = min(rows, j + sv); for (let i = 0; i < cols; i += su) { const I = min(cols, i + su), a = n0 + j * W + i, b = n0 + j * W + I, c = n0 + J * W + i, d = n0 + J * W + I; if (o) { this.tj(a, d, b); this.tj(a, c, d); } else { this.tj(a, b, d); this.tj(a, d, c); } } } }
  // 材質：m(模様の番号, 色, { s:1 くり返しの長さ, r:.5 ざらつき, me:0 金属, c:0 ぬれ・うわぐすり, ss:0 すけ, b:.3 でこぼこ, e:0 光る組, x:0 予備, rot:模様を90度 })
  m(t, c = 0xffffff, o = {}) { this.q = { t, s: 1, r: .6, me: 0, c: 0, ss: 0, b: .5, e: 0, x: 0, rot: 0, ...o }; return this.col(c); }
  col(c) { if (Array.isArray(c)) { this.cr = c[0]; this.cg = c[1]; this.cb = c[2]; } else { this.cr = c >> 16 & 255; this.cg = c >> 8 & 255; this.cb = c & 255; } return this; }
  jit(k = .1) { const f = 1 + (this.r() - .5) * 2 * k; this.cr = clamp(this.cr * f, 0, 255); this.cg = clamp(this.cg * f, 0, 255); this.cb = clamp(this.cb * f, 0, 255); return this; }
  push(x = 0, y = 0, z = 0, ry = 0, rx = 0, rz = 0, s = 1) {
    const cy = cos(ry), sy = sin(ry), cx = cos(rx), sx = sin(rx), cz = cos(rz), sz = sin(rz), k = typeof s === 'number' ? [s, s, s] : s;
    return this.mat([(cy * cz + sy * sx * sz) * k[0], cx * sz * k[0], (-sy * cz + cy * sx * sz) * k[0], (-cy * sz + sy * sx * cz) * k[1], cx * cz * k[1], (sy * sz + cy * sx * cz) * k[1], sy * cx * k[2], -sx * k[2], cy * cx * k[2], x, y, z]);   // YXZ
  }
  mat(R) { this.S.push(this.X); const A = this.X, B = new Array(12); for (let c = 0; c < 3; c++) for (let r = 0; r < 3; r++) B[c * 3 + r] = A[r] * R[c * 3] + A[3 + r] * R[c * 3 + 1] + A[6 + r] * R[c * 3 + 2]; for (let r = 0; r < 3; r++) B[9 + r] = A[r] * R[9] + A[3 + r] * R[10] + A[6 + r] * R[11] + A[9 + r]; this.X = B; return this; }
  pop() { this.X = this.S.pop(); return this; }
  at(x, y, z) { const m = this.X; return [m[0] * x + m[3] * y + m[6] * z + m[9], m[1] * x + m[4] * y + m[7] * z + m[10], m[2] * x + m[5] * y + m[8] * z + m[11]]; }
  v(x, y, z, a, b, c, u, v) {
    const i = this.nv++; if (i >= this.cap) this.grow(); const m = this.X, j = i * 3, k = i * 4, q = this.q, P = this.P, N = this.N;
    P[j] = m[0] * x + m[3] * y + m[6] * z + m[9]; P[j + 1] = m[1] * x + m[4] * y + m[7] * z + m[10]; P[j + 2] = m[2] * x + m[5] * y + m[8] * z + m[11];
    let nx = m[0] * a + m[3] * b + m[6] * c, ny = m[1] * a + m[4] * b + m[7] * c, nz = m[2] * a + m[5] * b + m[8] * c; const l = 127 / (hypot(nx, ny, nz) || 1); N[k] = nx * l; N[k + 1] = ny * l; N[k + 2] = nz * l; N[k + 3] = q.b * 127;
    this.U[i * 2] = u + this.uo; this.U[i * 2 + 1] = v + this.vo; const C = this.C, M = this.M, G = this.G; C[k] = this.cr; C[k + 1] = this.cg; C[k + 2] = this.cb; C[k + 3] = q.t; M[k] = q.r * 255; M[k + 1] = q.me * 255; M[k + 2] = q.c * 255; M[k + 3] = q.ss * 255; G[k] = this.id; G[k + 1] = q.e; G[k + 2] = q.x; G[k + 3] = this.fine ? 1 : 0; return i;
  }
  // 箱：中心x・底y・中心z、幅・高さ・奥行き、角の落とし
  box(x, y, z, w, h, d, b = 0) { return this.bb(x - w / 2, y, z - d / 2, x + w / 2, y + h, z + d / 2, b); }
  bb(x0, y0, z0, x1, y1, z1, b = 0) {
    const s = 1 / this.q.s, D = [x1 - x0, y1 - y0, z1 - z0], g = this.q.grain, ou = g ? this.r() * 3 : 0, ov = g ? this.r() * 3 : 0, n0 = this.nv; b = min(b, D[0] / 2.01, D[1] / 2.01, D[2] / 2.01);
    for (let c = 0; c < 8; c++) for (let a = 0; a < 3; a++) {
      const bx = a === 0 ? 0 : b, by = a === 1 ? 0 : b, bz = a === 2 ? 0 : b, x = c & 1 ? x1 - bx : x0 + bx, y = c & 2 ? y1 - by : y0 + by, z = c & 4 ? z1 - bz : z0 + bz, n = FX.N[c * 3 + a];
      let u = a === 0 ? z : x, v = a === 1 ? z : -y, du = a === 0 ? D[2] : D[0], dv = a === 1 ? D[2] : D[1]; if (g ? dv > du : this.q.rot) { const t = u; u = v; v = t; } this.v(x, y, z, n[0], n[1], n[2], u * s + ou, v * s + ov);
    }
    const F = FX.F, E = FX.E; for (let i = 0; i < F.length; i += 3) this.tri(n0 + F[i], n0 + F[i + 1], n0 + F[i + 2]); if (b > 0) for (let i = 0; i < E.length; i += 3) this.tri(n0 + E[i], n0 + E[i + 1], n0 + E[i + 2]); return this;
  }
  // 回転体：[[半径,高さ],…]。折れ目がきつい所は自動で角を立てる。f(角度,高さの番号)→半径の倍率
  lat(x, y, z, pr, seg = 24, { sx = 1, sz = 1, a0 = 0, a1 = TAU, us = 0, uv = null, ang = .7, f = null, sp = 0 } = {}) {
    if (this.lo < 1) seg = max(8, round(seg * this.lo)); const s = 1 / this.q.s, rows = []; let len = 0; const n = pr.length, T = []; for (let i = 0; i < n - 1; i++) { const dx = pr[i + 1][0] - pr[i][0], dy = pr[i + 1][1] - pr[i][1], l = hypot(dx, dy) || 1e-6; T.push([dy / l, -dx / l, l]); }
    for (let i = 0; i < n; i++) { const A = T[i - 1], B = T[i]; if (A) len += A[2]; if (A && B && A[0] * B[0] + A[1] * B[1] < ang) { rows.push([pr[i], A, len, 0], [pr[i], B, len, 1]); } else { const m = A && B ? [A[0] + B[0], A[1] + B[1]] : (A || B); rows.push([pr[i], m, len, 1]); } }
    const tot = len || 1, n0 = this.nv, W = seg + 1, v0 = this.nv, i0 = this.ni, e = sp ? 2 / sp : 1; rows.forEach(([p, m, l]) => { const nl = hypot(m[0], m[1]) || 1; for (let j = 0; j <= seg; j++) { const a = a0 + (a1 - a0) * j / seg; let c = sin(a), d = cos(a); const k = f ? f(a, p[1], l / tot) : 1; let qx = c, qz = d; if (sp) { qx = sign(c) * abs(c) ** e; qz = sign(d) * abs(d) ** e; const t = sp - 1; c = sign(c) * abs(qx) ** t; d = sign(d) * abs(qz) ** t; } this.v(x + qx * p[0] * sx * k, y + p[1], z + qz * p[0] * sz * k, c * m[0] / nl / sx, m[1] / nl, d * m[0] / nl / sz, uv ? uv[0] + (uv[2] - uv[0]) * j / seg : (us || max(.02, pr[0][0], p[0]) * TAU) * j / seg * s, uv ? uv[3] + (uv[1] - uv[3]) * l / tot : -l * s); } });
    const co = this.co && !this.fine && seg >= 10, su = this.id > 13 ? 1 : 2; if (co) this._j = 1; for (let r = 0; r < rows.length - 1; r++) { if (rows[r][3] === 0) continue; if (co) for (let j = 0; j < seg; j += su) { const a = n0 + r * W + j, b = n0 + r * W + min(seg, j + su), c = a + W, d = b + W; if (rows[r][0][0] > 1e-5) this.tj(a, b, d); if (rows[r + 1][0][0] > 1e-5) this.tj(a, d, c); } for (let j = 0; j < seg; j++) { const a = n0 + r * W + j, b = a + 1, c = a + W, d = c + 1; if (rows[r][0][0] > 1e-5) this.tri(a, b, d); if (rows[r + 1][0][0] > 1e-5) this.tri(a, d, c); } } this._j = 0; if (f) this.fix(v0, i0, .5); return this;
  }
  cyl(x, y, z, r, h, seg = 16, r2 = r, cap = 3) { const p = []; if (cap & 1) p.push([0, 0]); p.push([r, 0], [r2, h]); if (cap & 2) p.push([0, h]); return this.lat(x, y, z, p, seg, { ang: .9 }); }
  // 丸い角の円柱（ふち b）
  can(x, y, z, r, h, seg = 20, b = .01) { return this.lat(x, y, z, [[0, 0], [r - b, 0], [r - b * .3, b * .3], [r, b], [r, h - b], [r - b * .3, h - b * .3], [r - b, h], [0, h]], seg, { ang: .5 }); }
  sph(x, y, z, rx, ry = rx, rz = rx, ws = 18, hs = 12, p0 = 0, p1 = PI, f = null) {
    if (this.lo < 1) { ws = max(6, round(ws * this.lo)); hs = max(4, round(hs * this.lo)); } const n0 = this.nv, i0 = this.ni, W = ws + 1; for (let i = 0; i <= hs; i++) { const p = p0 + (p1 - p0) * i / hs, sp = sin(p), cp = cos(p); for (let j = 0; j <= ws; j++) { const a = j / ws * TAU, c = sin(a) * sp, d = cos(a) * sp, k = f ? f(c, cp, d) : 1; this.v(x + c * rx * k, y + cp * ry * k, z + d * rz * k, c / rx, cp / ry, d / rz, j / ws * rx * TAU / this.q.s, i / hs * ry * PI / this.q.s); } }
    if (this.co) this._j = 1; for (let i = 0; i < hs; i++) for (let j = 0; j < ws; j++) { const a = n0 + i * W + j, b = a + 1, c = a + W, d = c + 1; if (i > 0 || p0 > 0) this.tri(a, d, b); if (i < hs - 1 || p1 < 3.14) this.tri(a, c, d); } if (this.co) this.rough(n0, W, hs, ws, 1); if (f) this.fix(n0, i0); return this;
  }
  // 管：点の列をなめらかにつなぐ。r は数か (0〜1)=>太さ
  tub(pts, r, seg = 10, rad = 6, { cap = false, closed = false, straight = false, flat = 1 } = {}) {
    if (this.lo < 1) { rad = max(4, round(rad * this.lo)); if (!straight && seg > 4) seg = max(4, round(seg * this.lo)); } const n = pts.length, R = typeof r === 'function' ? r : () => r, Q = []; const G = i => pts[closed ? (i + n) % n : clamp(i, 0, n - 1)];
    for (let i = 0; i <= seg; i++) { const t = i / seg * (closed ? n : n - 1), k = min(floor(t), closed ? n - 1 : n - 2), f = t - k, a = G(k - 1), b = G(k), c = G(k + 1), d = G(k + 2); Q.push(straight ? [0, 1, 2].map(j => b[j] + (c[j] - b[j]) * f) : [0, 1, 2].map(j => .5 * (2 * b[j] + (c[j] - a[j]) * f + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * f * f + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * f * f * f))); }
    let nx = 0, ny = 0, nz = 0; const n0 = this.nv, W = rad + 1; let len = 0; const T = [];
    for (let i = 0; i <= seg; i++) {
      const a = Q[closed && !i ? seg - 1 : max(0, i - 1)], b = Q[closed && i === seg ? 1 : min(seg, i + 1)], p = Q[i]; let tx = b[0] - a[0], ty = b[1] - a[1], tz = b[2] - a[2]; const tl = hypot(tx, ty, tz) || 1; tx /= tl; ty /= tl; tz /= tl; T.push([tx, ty, tz]); if (i) len += hypot(p[0] - Q[i - 1][0], p[1] - Q[i - 1][1], p[2] - Q[i - 1][2]);
      if (!i) { if (abs(ty) < .9) { nx = 0; ny = 1; nz = 0; } else { nx = 1; ny = 0; nz = 0; } } let dt = nx * tx + ny * ty + nz * tz; nx -= dt * tx; ny -= dt * ty; nz -= dt * tz; const nl = hypot(nx, ny, nz) || 1; nx /= nl; ny /= nl; nz /= nl; const bx = ty * nz - tz * ny, by = tz * nx - tx * nz, bz = tx * ny - ty * nx, rr = R(i / seg);
      for (let j = 0; j <= rad; j++) { const an = j / rad * TAU, c = cos(an) * flat, s = sin(an), ox = nx * c + bx * s, oy = ny * c + by * s, oz = nz * c + bz * s; this.v(p[0] + ox * rr, p[1] + oy * rr, p[2] + oz * rr, nx * cos(an) + bx * s * flat, ny * cos(an) + by * s * flat, nz * cos(an) + bz * s * flat, len / this.q.s, j / rad * rr * TAU / this.q.s); }
    }
    if (this.co) this._j = 1; for (let i = 0; i < seg; i++) for (let j = 0; j < rad; j++) { const a = n0 + i * W + j, b = a + 1, c = a + W, d = c + 1; this.tri(a, b, d); this.tri(a, d, c); } if (this.co) this.rough(n0, W, seg, rad, 0);
    if (cap) for (const e of [0, seg]) { const t = T[e], g = e ? 1 : -1, b0 = this.nv; this.v(...Q[e], t[0] * g, t[1] * g, t[2] * g, 0, 0); for (let j = 0; j <= rad; j++) { const o = (n0 + e * W + j) * 3, m = this.X; void m; const P = this.P, i = this.v(0, 0, 0, t[0] * g, t[1] * g, t[2] * g, 0, 0); this.P[i * 3] = P[o]; this.P[i * 3 + 1] = P[o + 1]; this.P[i * 3 + 2] = P[o + 2]; } for (let j = 0; j < rad; j++) e ? this.tri(b0, b0 + 1 + j, b0 + 2 + j) : this.tri(b0, b0 + 2 + j, b0 + 1 + j); } return this;
  }
  // まっすぐな棒
  rod(a, b, r, rad = 6, r2 = r, cap = false) { return this.tub([a, b], r === r2 ? r : k => r + (r2 - r) * k, 1, rad, { straight: true, cap }); }
  // 輪
  tor(x, y, z, R, r, seg = 24, rad = 8, ax = 'y', a1 = TAU) { const p = []; const n = 12; for (let i = 0; i < (a1 < 6.28 ? n + 1 : n); i++) { const a = i / n * a1, c = cos(a) * R, s = sin(a) * R; p.push(ax === 'y' ? [x + c, y, z + s] : ax === 'z' ? [x + c, y + s, z] : [x, y + c, z + s]); } return this.tub(p, r, seg, rad, { closed: a1 >= 6.28 }); }
  // 細かく割った面。o=すみ、U・V=へりの向き。f(u,v)=面からの高さ。uv=[u0,v0,u1,v1] なら絵を貼る
  grd(o, U, V, nu = 1, nv = 1, { f = null, uv = null, flip = false } = {}) {
    let nx = U[1] * V[2] - U[2] * V[1], ny = U[2] * V[0] - U[0] * V[2], nz = U[0] * V[1] - U[1] * V[0]; const nl = (flip ? -1 : 1) * hypot(nx, ny, nz); nx /= nl; ny /= nl; nz /= nl; const lu = hypot(...U), lv = hypot(...V), s = 1 / this.q.s, n0 = this.nv, W = nu + 1, du = U.map(q => q / lu), dv = V.map(q => q / lv), rot = this.q.rot;
    for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
      const a = i / nu, b = j / nv, h = f ? f(a, b) : 0; let mx = nx, my = ny, mz = nz; if (f) { const e = .01, hu = (f(a + e, b) - f(a - e, b)) / (2 * e * lu), hv = (f(a, b + e) - f(a, b - e)) / (2 * e * lv); mx -= du[0] * hu + dv[0] * hv; my -= du[1] * hu + dv[1] * hv; mz -= du[2] * hu + dv[2] * hv; }
      let u = a * lu * s, v = -b * lv * s; if (rot) { const t = u; u = v; v = t; } if (uv) { u = uv[0] + (uv[2] - uv[0]) * a; v = uv[3] + (uv[1] - uv[3]) * b; } this.v(o[0] + U[0] * a + V[0] * b + nx * h, o[1] + U[1] * a + V[1] * b + ny * h, o[2] + U[2] * a + V[2] * b + nz * h, mx, my, mz, u, v);
    }
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = n0 + j * W + i, b = a + 1, c = a + W, d = c + 1; flip ? (this.tri(a, d, b), this.tri(a, c, d)) : (this.tri(a, b, d), this.tri(a, d, c)); } return this;
  }
  // 絵の板（中心・幅・高さ・uvの四角）。手前(+z)向き
  pic(x, y, z, w, h, uv, nu = 1, nv = 1) { return this.grd([x - w / 2, y - h / 2, z], [w, 0, 0], [0, h, 0], nu, nv, { uv }); }
  // 自由な面：f(u,v)→[x,y,z]。th があれば、うら側とふちも作る（厚みのある葉・切り身・紙）
  sheet(f, nu, nv, { uv = null, th = 0, closed = false } = {}) {
    if (this.lo < 1) { nu = max(2, round(nu * this.lo)); nv = max(2, round(nv * this.lo)); } const n0 = this.nv, i0 = this.ni, W = nu + 1, s = 1 / this.q.s, put = () => { for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const a = i / nu, b = j / nv, p = f(a, b); this.v(p[0], p[1], p[2], 0, 1, 0, uv ? uv[0] + (uv[2] - uv[0]) * a : p[0] * s, uv ? uv[1] + (uv[3] - uv[1]) * b : p[2] * s); } }; put();
    if (this.co) this._j = 1; for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = n0 + j * W + i, b = a + 1, c = a + W, d = c + 1; this.tri(a, d, b); this.tri(a, c, d); } if (this.co) this.rough(n0, W, nv, nu, 1); this.fix(n0, i0); if (!th) return this; if (this.co) this._j = 1;
    const n1 = this.nv, i1 = this.ni, P = this.P, N = this.N; put(); for (let i = 0; i < W * (nv + 1); i++) for (let c = 0; c < 3; c++) this.P[(n1 + i) * 3 + c] = P[(n0 + i) * 3 + c] - N[(n0 + i) * 4 + c] / 127 * th; for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = n1 + j * W + i, b = a + 1, c = a + W, d = c + 1; this.tri(a, b, d); this.tri(a, d, c); } this.fix(n1, i1); if (closed) { this._j = 0; return this; }
    const E = []; for (let i = 0; i < nu; i++) E.push([i, i + 1]); for (let j = 0; j < nv; j++) E.push([j * W + nu, (j + 1) * W + nu]); for (let i = nu; i > 0; i--) E.push([nv * W + i, nv * W + i - 1]); for (let j = nv; j > 0; j--) E.push([j * W, (j - 1) * W]); const v2 = this.nv, i2 = this.ni; for (const [p, q] of E) { const k = [n0 + p, n0 + q, n1 + q, n1 + p].map(i => { const n = this.v(0, 0, 0, 0, 1, 0, this.U[i * 2], this.U[i * 2 + 1]); for (let c = 0; c < 3; c++) this.P[n * 3 + c] = this.P[i * 3 + c]; return n; }); this.tri(k[0], k[1], k[2]); this.tri(k[0], k[2], k[3]); } this._j = 0; return this.fix(v2, i2);
  }
  // 向きを作り直す（v0・i0から先）。同じ場所の点はまとめるので、つなぎ目が出ない。keep＝もとの向きをまぜる
  fix(v0, i0, keep = 0) {
    const P = this.P, I = this.I, N = this.N, n = this.nv - v0, M = new Map(), id = new Int32Array(n), ac = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { const j = (i + v0) * 3, k = round(P[j] * 5000) * 1e10 + round(P[j + 1] * 5000 + 5e4) * 1e5 + round(P[j + 2] * 5000); const h = M.get(k); if (h === undefined) { M.set(k, i); id[i] = i; } else id[i] = h; }
    for (let i = i0; i < this.ni; i += 3) { const a = I[i] * 3, b = I[i + 1] * 3, c = I[i + 2] * 3, ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx; for (let e = 0; e < 3; e++) { const j = id[I[i + e] - v0] * 3; ac[j] += x; ac[j + 1] += y; ac[j + 2] += z; } }
    for (let i = 0; i < n; i++) { const j = id[i] * 3, k = (i + v0) * 4, l = 127 / (hypot(ac[j], ac[j + 1], ac[j + 2]) || 1); if (keep) { const a = ac[j] * l * (1 - keep) + N[k] * keep, b = ac[j + 1] * l * (1 - keep) + N[k + 1] * keep, c = ac[j + 2] * l * (1 - keep) + N[k + 2] * keep, m = 127 / (hypot(a, b, c) || 1); N[k] = a * m; N[k + 1] = b * m; N[k + 2] = c * m; } else { N[k] = ac[j] * l; N[k + 1] = ac[j + 1] * l; N[k + 2] = ac[j + 2] * l; } } return this;
  }
  // できた点を動かす：v0 から先の点に f(x,y,z)→[x,y,z]。向きは作り直す
  bend(v0, i0, f) { const P = this.P; for (let i = v0; i < this.nv; i++) { const j = i * 3, q = f(P[j], P[j + 1], P[j + 2]); P[j] = q[0]; P[j + 1] = q[1]; P[j + 2] = q[2]; } return this.fix(v0, i0); }
  // 輪を重ねてつなぐ。rows=[[中心x,y,z, 横の半径ベクトル, 縦の半径ベクトル, 角ばり?],…]。cap 1=はじめ 2=終わり
  loft(rows, seg = 14, { p = 2.4, cap = 3, us = 1, a0 = 0, a1 = TAU, uv = null, cf = null } = {}) {
    if (this.lo < 1) seg = max(6, round(seg * this.lo)); const n0 = this.nv, i0 = this.ni, W = seg + 1, s = 1 / this.q.s; let len = 0; rows.forEach((r, j) => { const e = 2 / (r[9] || p); if (j) { const q = rows[j - 1]; len += hypot(r[0] - q[0], r[1] - q[1], r[2] - q[2]); } const ru = hypot(r[3], r[4], r[5]), rv = hypot(r[6], r[7], r[8]), pr = (ru + rv) * 3.1; for (let i = 0; i <= seg; i++) { const t = a0 + (a1 - a0) * i / seg, sn = sin(t), cs = cos(t), a = sign(sn) * abs(sn) ** e, b = sign(cs) * abs(cs) ** e; if (cf) cf(j / (rows.length - 1), a, b, i / seg); this.v(r[0] + r[3] * a + r[6] * b, r[1] + r[4] * a + r[7] * b, r[2] + r[5] * a + r[8] * b, 0, 1, 0, uv ? uv[0] + (uv[2] - uv[0]) * i / seg : i / seg * pr * s * us, uv ? uv[1] + (uv[3] - uv[1]) * j / (rows.length - 1) : len * s); } });
    const A = rows[0], B = rows[rows.length - 1], M = rows[rows.length >> 1], cx = M[4] * M[8] - M[5] * M[7], cy = M[5] * M[6] - M[3] * M[8], cz = M[3] * M[7] - M[4] * M[6], fl = cx * (B[0] - A[0]) + cy * (B[1] - A[1]) + cz * (B[2] - A[2]) > 0; const t3 = (a, b, c) => fl ? this.tri(a, c, b) : this.tri(a, b, c);
    if (this.co) this._j = 1; for (let j = 0; j < rows.length - 1; j++) for (let i = 0; i < seg; i++) { const a = n0 + j * W + i; t3(a, a + 1, a + W + 1); t3(a, a + W + 1, a + W); } if (this.co) this.rough(n0, W, rows.length - 1, seg, fl ? 1 : 0); const n1 = n0 + (rows.length - 1) * W; if (cap & 1) { const c = this.v(A[0], A[1], A[2], 0, 1, 0, 0, 0); for (let i = 0; i < seg; i++) t3(c, n0 + i + 1, n0 + i); } if (cap & 2) { const c = this.v(B[0], B[1], B[2], 0, 1, 0, 0, 0); for (let i = 0; i < seg; i++) t3(c, n1 + i, n1 + i + 1); }
    this.fix(n0, i0); return this;
  }
  // ふくらんだ箱。中心と半分の大きさ。p が大きいほど角ばる。mod(x,y,z)→[x,y,z] で形をくずす
  sup(x, y, z, hx, hy, hz, p = 4, ws = 20, hs = 12, mod = null, uvm = 0) {
    if (this.lo < 1) { ws = max(8, round(ws * this.lo)); hs = max(5, round(hs * this.lo)); } const n0 = this.nv, i0 = this.ni, W = ws + 1, s = 1 / this.q.s; for (let i = 0; i <= hs; i++) { const a = i / hs * PI, sa = sin(a), ca = cos(a); for (let j = 0; j <= ws; j++) { const b = j / ws * TAU, dx = sin(b) * sa, dy = ca, dz = cos(b) * sa, t = (abs(dx) ** p + abs(dy) ** p + abs(dz) ** p) ** (-1 / p); let X = dx * t * hx, Y = dy * t * hy, Z = dz * t * hz; const u0 = X, v0 = Z, w0 = Y; if (mod) [X, Y, Z] = mod(X, Y, Z); const nx = sign(dx) * abs(dx * t) ** (p - 1) / hx, ny = sign(dy) * abs(dy * t) ** (p - 1) / hy, nz = sign(dz) * abs(dz * t) ** (p - 1) / hz, up = abs(ny) * hy > .5; this.v(x + X, y + Y, z + Z, nx, ny, nz, uvm ? u0 * s : (up ? u0 : abs(dx * t) > .8 ? v0 : u0) * s, uvm ? (v0 + w0) * s : (up ? v0 : -w0) * s); } }
    if (this.co) this._j = 1; for (let i = 0; i < hs; i++) for (let j = 0; j < ws; j++) { const a = n0 + i * W + j, b = a + 1, c = a + W, d = c + 1; if (i) this.tri(a, d, b); if (i < hs - 1) this.tri(a, c, d); } if (this.co) this.rough(n0, W, hs, ws, 1); if (mod) this.fix(n0, i0); return this;
  }
  // 角の丸い箱（丸みを k 段で）。中心x・底y・中心z
  pad(x, y, z, w, h, d, r = .03, k = 2, mod = null) {
    r = min(r, w / 2.01, h / 2.01, d / 2.01); const hx = w / 2 - r, hy = h / 2 - r, hz = d / 2 - r, cy = y + h / 2, n0 = this.nv, i0 = this.ni, s = 1 / this.q.s, H = PI / 2, W = 4 * (k + 1), rows = 2 * (k + 1);
    for (let i = 0; i < rows; i++) { const lo = i > k, th = (lo ? H + (i - k - 1) / k * H : i / k * H), st = sin(th), ct = cos(th); for (let q = 0; q < 4; q++) for (let j = 0; j <= k; j++) { const ph = q * H + j / k * H, nx = sin(ph) * st, nz = cos(ph) * st, sx = q < 2 ? 1 : -1, sz = q === 0 || q === 3 ? 1 : -1; let X = sx * hx + nx * r, Y = (lo ? -hy : hy) + ct * r, Z = sz * hz + nz * r; const u0 = X, w0 = Y, v0 = Z; if (mod) [X, Y, Z] = mod(X, Y, Z); const up = abs(ct) > .75, sd = abs(nx) > abs(nz); this.v(x + X, cy + Y, z + Z, nx, ct, nz, (up ? u0 : sd ? v0 : u0) * s, (up ? v0 : -w0) * s); } }
    for (let i = 0; i < rows - 1; i++) for (let j = 0; j < W; j++) { const a = n0 + i * W + j, b = n0 + i * W + (j + 1) % W, c = a + W, e = b + W; this.tri(a, e, b); this.tri(a, c, e); } const c = q => n0 + q * (k + 1), e = q => n0 + (rows - 1) * W + q * (k + 1); this.tri(c(0), c(1), c(2)); this.tri(c(0), c(2), c(3)); this.tri(e(0), e(2), e(1)); this.tri(e(0), e(3), e(2)); if (mod) this.fix(n0, i0); return this;
  }
  // 板：輪郭（正面から見て左回り・へこみなし）を、z0〜z1 の厚みに押し出す
  slab(P, z0, z1, back = true) {
    const n = P.length, s = 1 / this.q.s, a = this.nv; for (const [x, y] of P) this.v(x, y, z1, 0, 0, 1, x * s, -y * s); for (let i = 1; i < n - 1; i++) this.tri(a, a + i, a + i + 1);
    if (back) { const b = this.nv; for (const [x, y] of P) this.v(x, y, z0, 0, 0, -1, x * s, -y * s); for (let i = 1; i < n - 1; i++) this.tri(b, b + i + 1, b + i); }
    for (let i = 0; i < n; i++) { const p = P[i], q = P[(i + 1) % n], dx = q[0] - p[0], dy = q[1] - p[1], c = this.nv; if (hypot(dx, dy) < 1e-5) continue; for (const [r, z] of [[p, z0], [q, z0], [q, z1], [p, z1]]) this.v(r[0], r[1], z, dy, -dx, 0, r[0] * s, z * s); this.tri(c, c + 1, c + 2); this.tri(c, c + 2, c + 3); } return this;
  }
  // ほかの形を、今の場所に写す（米つぶ・豆など、同じ形をたくさん）。色は今の色を使う
  cp(g, own = false) { const n0 = this.nv, P = g.P, N = g.N, U = g.U, C = g.C; for (let i = 0; i < g.nv; i++) { if (own) { this.cr = C[i * 4]; this.cg = C[i * 4 + 1]; this.cb = C[i * 4 + 2]; } this.v(P[i * 3], P[i * 3 + 1], P[i * 3 + 2], N[i * 4], N[i * 4 + 1], N[i * 4 + 2], U[i * 2], U[i * 2 + 1]); } for (let i = 0; i < g.ni; i += 3) this.tri(n0 + g.I[i], n0 + g.I[i + 1], n0 + g.I[i + 2]); return this; }
  get tris() { return this.ni / 3; }
  // できた形を three の形に。lo＝影や映りこみ用（細かい物を省いた形）
  build() {
    const g = new THREE.BufferGeometry(), n = this.nv, a = (A, k, nm) => new THREE.BufferAttribute(A.slice(0, n * k), k, nm); g.setAttribute('position', a(this.P, 3)); g.setAttribute('aN', a(this.N, 4, true)); g.setAttribute('uv', a(this.U, 2)); g.setAttribute('aC', a(this.C, 4, true)); g.setAttribute('aM', a(this.M, 4, true)); g.setAttribute('aI', a(this.G, 4, true));
    const ix = (I, k) => new THREE.BufferAttribute(n < 65536 ? new Uint16Array(I.subarray(0, k)) : I.slice(0, k), 1); g.setIndex(ix(this.I, this.ni)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e4); g.nv = n; if (this.nj < this.ni) { const l = g.lo = new THREE.BufferGeometry(); for (const k in g.attributes) l.setAttribute(k, g.attributes[k]); l.setIndex(ix(this.J, this.nj)); l.boundingSphere = g.boundingSphere; } return g;
  }
}
