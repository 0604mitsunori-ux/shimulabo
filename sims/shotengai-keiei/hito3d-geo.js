// 人・総会・まちの3D：形を作る道具（箱・丸・管・ふくらんだ箱・輪を重ねた形）と、数の道具。前作（ジム版 gym3d-geo.js）を写して使う
import * as THREE from '../../assets/three/three.module.js';
export { THREE };
export const rng = s => { let a = s * 2654435761 >>> 0 || 1; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
export const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, lerp = (a, b, k) => a + (b - a) * k, smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
// 模様の番号（色と、でこぼこの高さ）。総会の部屋・まちが使う
export const TN = ['flat', 'ita', 'tata', 'kabe', 'tetu', 'nuno', 'kami', 'tile', 'cork', 'road', 'leaf', 'roof', 'mado', 'grass', 'noise', 'water'], T = Object.fromEntries(TN.map((n, i) => [n, i])), LAYERS = TN.length;

const FX = (() => {   // 角を落とした箱の面の並び（角ごとに3つの頂点）
  const b = .8, P = [], N = []; for (let c = 0; c < 8; c++) for (let a = 0; a < 3; a++) { const s = [c & 1 ? 1 : -1, c & 2 ? 1 : -1, c & 4 ? 1 : -1]; P.push(s.map((v, i) => i === a ? v : v * b)); N.push(s.map((v, i) => i === a ? v : 0)); }
  const tri = (i, j, k) => { const p = P[i], q = P[j], r = P[k], u = q.map((v, n) => v - p[n]), w = r.map((v, n) => v - p[n]), n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], o = p.map((v, n) => v + q[n] + r[n]); return n[0] * o[0] + n[1] * o[1] + n[2] * o[2] > 0 ? [i, j, k] : [i, k, j]; };
  const quad = (a, b, c, d) => [...tri(a, b, c), ...tri(a, c, d)], F = [], E = [];
  for (let a = 0; a < 3; a++) { const A = 1 << a, B = 1 << (a + 1) % 3, C = 1 << (a + 2) % 3; for (const s of [0, A]) F.push(...quad(s * 3 + a, (s | B) * 3 + a, (s | B | C) * 3 + a, (s | C) * 3 + a)); const p = (a + 1) % 3, q = (a + 2) % 3; for (const s of [0, B]) for (const t of [0, C]) E.push(...quad((s | t) * 3 + p, (s | t | A) * 3 + p, (s | t | A) * 3 + q, (s | t) * 3 + q)); }
  for (let c = 0; c < 8; c++) E.push(...tri(c * 3, c * 3 + 1, c * 3 + 2)); return { N, F, E };
})();

export class Geo {
  constructor(cap = 24000) { this.cap = cap; this.ic = cap * 3; this.P = new Float32Array(cap * 3); this.N = new Int8Array(cap * 4); this.U = new Float32Array(cap * 2); this.C = new Uint8Array(cap * 4); this.M = new Uint8Array(cap * 4); this.G = new Uint8Array(cap * 4); this.I = new Uint32Array(cap * 3); this.nv = this.ni = 0; this.X = [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0]; this.S = []; this.r = rng(5); this.w = 0; this.lo = 1; this.sn = 1; this.m('flat', 0xffffff); }
  grow() { const g = (a, k) => { const b = new a.constructor(this.cap * 2 * k); b.set(a); return b; }; this.P = g(this.P, 3); this.N = g(this.N, 4); this.U = g(this.U, 2); this.C = g(this.C, 4); this.M = g(this.M, 4); this.G = g(this.G, 4); this.cap *= 2; }
  tri(a, b, c) { if (this.ni + 3 > this.ic) { this.ic *= 2; const b2 = new Uint32Array(this.ic); b2.set(this.I); this.I = b2; } const I = this.I; I[this.ni++] = a; I[this.ni++] = b; I[this.ni++] = c; }
  // 材質：m('grain', 0x8a5a34, { s:1 くり返しの長さm, r:.5 ざらつき, me:0 金属, e:0 光る強さ, k:印, b:.3 でこぼこ, rot:模様を90度 })
  m(t, c = 0xffffff, o = {}) { const q = this.q = { t: typeof t === 'number' ? t : T[t], s: 1, r: .7, me: 0, e: 0, k: 0, b: 0, rot: 0, id: 0, sn: this.sn, w: 0, ph: 0, ...o }; if (q.t === undefined) throw Error('模様? ' + t); this.col(c); return this; }
  col(c) { this.cr = c >> 16 & 255; this.cg = c >> 8 & 255; this.cb = c & 255; return this; }
  jit(k = .1) { const f = 1 + (this.r() - .5) * 2 * k; this.cr = clamp(this.cr * f, 0, 255); this.cg = clamp(this.cg * f, 0, 255); this.cb = clamp(this.cb * f, 0, 255); return this; }
  push(x = 0, y = 0, z = 0, ry = 0, rx = 0, rz = 0, s = 1) {
    this.S.push(this.X); const A = this.X, cy = Math.cos(ry), sy = Math.sin(ry), cx = Math.cos(rx), sx = Math.sin(rx), cz = Math.cos(rz), sz = Math.sin(rz);
    const R = [cy * cz + sy * sx * sz, cx * sz, -sy * cz + cy * sx * sz, -cy * sz + sy * sx * cz, cx * cz, sy * sz + cy * sx * cz, sy * cx, -sx, cy * cx].map(v => v * s), B = new Array(12);   // YXZ
    for (let c = 0; c < 3; c++) for (let r = 0; r < 3; r++) B[c * 3 + r] = A[r] * R[c * 3] + A[3 + r] * R[c * 3 + 1] + A[6 + r] * R[c * 3 + 2]; for (let r = 0; r < 3; r++) B[9 + r] = A[r] * x + A[3 + r] * y + A[6 + r] * z + A[9 + r]; this.X = B; return this;
  }
  pop() { this.X = this.S.pop(); return this; }
  at(x, y, z) { const m = this.X; return [m[0] * x + m[3] * y + m[6] * z + m[9], m[1] * x + m[4] * y + m[7] * z + m[10], m[2] * x + m[5] * y + m[8] * z + m[11]]; }
  v(x, y, z, a, b, c, u, v, w) {
    const i = this.nv++; if (i >= this.cap) this.grow(); const m = this.X, j = i * 3, k = i * 4, q = this.q, P = this.P, N = this.N;
    P[j] = m[0] * x + m[3] * y + m[6] * z + m[9]; P[j + 1] = m[1] * x + m[4] * y + m[7] * z + m[10]; P[j + 2] = m[2] * x + m[5] * y + m[8] * z + m[11];
    let nx = m[0] * a + m[3] * b + m[6] * c, ny = m[1] * a + m[4] * b + m[7] * c, nz = m[2] * a + m[5] * b + m[8] * c; const l = 127 / (Math.hypot(nx, ny, nz) || 1); N[k] = nx * l; N[k + 1] = ny * l; N[k + 2] = nz * l; N[k + 3] = q.b * 127;
    this.U[i * 2] = u; this.U[i * 2 + 1] = v; const C = this.C, M = this.M, G = this.G; G[k] = q.id; G[k + 1] = q.sn * 255; G[k + 2] = clamp(w ?? q.w) * 255; G[k + 3] = q.ph * 255; C[k] = this.cr; C[k + 1] = this.cg; C[k + 2] = this.cb; C[k + 3] = q.t; M[k] = q.r * 255; M[k + 1] = q.me * 255; M[k + 2] = Math.min(255, (this.bl ? this.bk(P[j], P[j + 1], P[j + 2], nx * l, ny * l, nz * l) * (q.e || 1) : q.e) * 63.75); M[k + 3] = q.k; return i;
  }
  // 部屋の灯り [x,y,z,強さ,まわりこみ]
  bk(x, y, z, a, b, c) { const L = this.bl, dx = L[0] - x, dy = L[1] - y, dz = L[2] - z, d2 = dx * dx + dy * dy + dz * dz, d = Math.sqrt(d2) + 1e-6; return L[3] * (Math.max(0, (dx * a + dy * b + dz * c) / d / 127) * .85 + L[4]) / (.55 + d2 * .42); }
  beg() { } end() { return this; }
  // 箱：中心x・底y・中心z、幅・高さ・奥行き、角の落とし
  box(x, y, z, w, h, d, b = 0) { return this.bb(x - w / 2, y, z - d / 2, x + w / 2, y + h, z + d / 2, b); }
  // skip=作らない面（1,2=左右 4,8=下上 16,32=奥手前）
  bb(x0, y0, z0, x1, y1, z1, b = 0, skip = 0) {
    this.beg(); const s = 1 / this.q.s, g = this.q.t === T.ita, D = [x1 - x0, y1 - y0, z1 - z0], ou = this.r(), ov = this.r(), n0 = this.nv; b = Math.min(b, D[0] / 2.01, D[1] / 2.01, D[2] / 2.01);
    for (let c = 0; c < 8; c++) for (let a = 0; a < 3; a++) {
      const bx = a === 0 ? 0 : b, by = a === 1 ? 0 : b, bz = a === 2 ? 0 : b, x = c & 1 ? x1 - bx : x0 + bx, y = c & 2 ? y1 - by : y0 + by, z = c & 4 ? z1 - bz : z0 + bz, n = FX.N[c * 3 + a];
      let u = a === 0 ? z : x, v = a === 1 ? z : -y, du = a === 0 ? D[2] : D[0], dv = a === 1 ? D[2] : D[1]; if (g ? dv > du : this.q.rot) { const t = u; u = v; v = t; } this.v(x, y, z, n[0], n[1], n[2], u * s + (g ? ou : 0), v * s + (g ? ov : 0));
    }
    for (let k = 0; k < 36; k += 6) { const i = FX.F[k], a = i % 3; if (skip && skip & 1 << a * 2 + ((i / 3 | 0) >> a & 1)) continue; for (let j = k; j < k + 6; j++) this.ix(n0 + FX.F[j]); } if (b > 0) for (const i of FX.E) this.ix(n0 + i); return this.end();
  }
  ix(i) { if (this.ni >= this.ic) { this.ic *= 2; const b2 = new Uint32Array(this.ic); b2.set(this.I); this.I = b2; } this.I[this.ni++] = i; }
  // 回転体：[[半径,高さ],…]。折れ目がきつい所は自動で角を立てる
  lat(x, y, z, pr, seg = 16, { sx = 1, sz = 1, a0 = 0, a1 = 6.28318, us = 0, uv = null, ang = .7, w = null } = {}) {
    this.beg(); if (this.lo < 1) seg = Math.max(6, Math.round(seg * this.lo)); const s = 1 / this.q.s, rows = []; let len = 0; const n = pr.length, T = []; for (let i = 0; i < n - 1; i++) { const dx = pr[i + 1][0] - pr[i][0], dy = pr[i + 1][1] - pr[i][1], l = Math.hypot(dx, dy) || 1e-6; T.push([dy / l, -dx / l, l]); }
    for (let i = 0; i < n; i++) { const A = T[i - 1], B = T[i]; if (A) len += A[2]; if (A && B && A[0] * B[0] + A[1] * B[1] < ang) { rows.push([pr[i], A, len, 0], [pr[i], B, len, 1]); } else { const m = A && B ? [A[0] + B[0], A[1] + B[1]] : (A || B); rows.push([pr[i], m, len, 1]); } }
    const tot = len || 1, n0 = this.nv, W = seg + 1; rows.forEach(([p, m, l], ri) => { const nl = Math.hypot(m[0], m[1]) || 1; for (let j = 0; j <= seg; j++) { const a = a0 + (a1 - a0) * j / seg, c = Math.sin(a), d = Math.cos(a); this.v(x + c * p[0] * sx, y + p[1], z + d * p[0] * sz, c * m[0] / nl / sx, m[1] / nl, d * m[0] / nl / sz, uv ? uv[0] + (uv[2] - uv[0]) * j / seg : (us || Math.max(.02, pr[0][0], p[0]) * 6.28) * j / seg * s, uv ? uv[3] + (uv[1] - uv[3]) * l / tot : -l * s, w ? w(p) : undefined); } });
    for (let r = 0; r < rows.length - 1; r++) { if (rows[r][3] === 0) continue; for (let j = 0; j < seg; j++) { const a = n0 + r * W + j, b = a + 1, c = a + W, d = c + 1; if (rows[r][0][0] > 1e-5) this.tri(a, b, d); if (rows[r + 1][0][0] > 1e-5) this.tri(a, d, c); } } return this.end();
  }
  cyl(x, y, z, r, h, seg = 12, r2 = r, cap = 3) { const p = []; if (cap & 1) p.push([0, 0]); p.push([r, 0], [r2, h]); if (cap & 2) p.push([0, h]); return this.lat(x, y, z, p, seg, { ang: .9 }); }
  // 丸い角の円柱（ふち b）
  can(x, y, z, r, h, seg = 14, b = .01) { return this.lat(x, y, z, [[0, 0], [r - b, 0], [r, b], [r, h - b], [r - b, h], [0, h]], seg, { ang: .5 }); }
  sph(x, y, z, rx, ry = rx, rz = rx, ws = 14, hs = 9, p0 = 0, p1 = 3.14159) {
    this.beg(); if (this.lo < 1) { ws = Math.max(6, Math.round(ws * this.lo)); hs = Math.max(4, Math.round(hs * this.lo)); } const n0 = this.nv, W = ws + 1; for (let i = 0; i <= hs; i++) { const p = p0 + (p1 - p0) * i / hs, sp = Math.sin(p), cp = Math.cos(p); for (let j = 0; j <= ws; j++) { const a = j / ws * 6.28318, c = Math.sin(a) * sp, d = Math.cos(a) * sp; this.v(x + c * rx, y + cp * ry, z + d * rz, c / rx, cp / ry, d / rz, j / ws * rx * 6 / this.q.s, i / hs * ry * 3 / this.q.s); } }
    for (let i = 0; i < hs; i++) for (let j = 0; j < ws; j++) { const a = n0 + i * W + j, b = a + 1, c = a + W, d = c + 1; if (i > 0 || p0 > 0) this.tri(a, d, b); if (i < hs - 1 || p1 < 3.14) this.tri(a, c, d); } return this.end();
  }
  // 管：点の列をなめらかにつなぐ。r は数か (0〜1)=>太さ
  tub(pts, r, seg = 10, rad = 6, { cap = false, closed = false, straight = false, flat = 1 } = {}) {
    this.beg(); if (this.lo < 1) { rad = Math.max(4, Math.round(rad * this.lo)); if (!straight && seg > 4) seg = Math.max(4, Math.round(seg * this.lo)); } const n = pts.length, R = typeof r === 'function' ? r : () => r, Q = []; const G = i => pts[closed ? (i + n) % n : clamp(i, 0, n - 1)];
    for (let i = 0; i <= seg; i++) { const t = i / seg * (closed ? n : n - 1), k = Math.min(Math.floor(t), closed ? n - 1 : n - 2), f = t - k, a = G(k - 1), b = G(k), c = G(k + 1), d = G(k + 2); Q.push(straight ? [0, 1, 2].map(j => b[j] + (c[j] - b[j]) * f) : [0, 1, 2].map(j => .5 * (2 * b[j] + (c[j] - a[j]) * f + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * f * f + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * f * f * f))); }
    let nx = 0, ny = 0, nz = 0; const n0 = this.nv, W = rad + 1; let len = 0;
    for (let i = 0; i <= seg; i++) {
      const a = Q[Math.max(0, i - 1)], b = Q[Math.min(seg, i + 1)], p = Q[i]; let tx = b[0] - a[0], ty = b[1] - a[1], tz = b[2] - a[2]; const tl = Math.hypot(tx, ty, tz) || 1; tx /= tl; ty /= tl; tz /= tl; if (i) len += Math.hypot(p[0] - Q[i - 1][0], p[1] - Q[i - 1][1], p[2] - Q[i - 1][2]);
      if (!i) { if (Math.abs(ty) < .9) { nx = 0; ny = 1; nz = 0; } else { nx = 1; ny = 0; nz = 0; } } let dt = nx * tx + ny * ty + nz * tz; nx -= dt * tx; ny -= dt * ty; nz -= dt * tz; const nl = Math.hypot(nx, ny, nz) || 1; nx /= nl; ny /= nl; nz /= nl; const bx = ty * nz - tz * ny, by = tz * nx - tx * nz, bz = tx * ny - ty * nx, rr = R(i / seg);
      for (let j = 0; j <= rad; j++) { const an = j / rad * 6.28318, c = Math.cos(an) * flat, s = Math.sin(an), ox = nx * c + bx * s, oy = ny * c + by * s, oz = nz * c + bz * s; this.v(p[0] + ox * rr, p[1] + oy * rr, p[2] + oz * rr, ox, oy, oz, len / this.q.s, j / rad * rr * 6.28 / this.q.s); }
    }
    for (let i = 0; i < seg; i++) for (let j = 0; j < rad; j++) { const a = n0 + i * W + j, b = a + 1, c = a + W, d = c + 1; this.tri(a, b, d); this.tri(a, d, c); }
    if (cap) for (const e of [0, seg]) { const c = this.v(...Q[e], 0, 1, 0, 0, 0); for (let j = 0; j < rad; j++) e ? this.tri(c, n0 + e * W + j, n0 + e * W + j + 1) : this.tri(c, n0 + e * W + j + 1, n0 + e * W + j); } return this.end();
  }
  // まっすぐな棒
  rod(a, b, r, rad = 6, r2 = r) { return this.tub([a, b], r === r2 ? r : k => r + (r2 - r) * k, 1, rad, { straight: true }); }
  // 細かく割った面。o=すみ、U・V=へりの向き。f(u,v)=面からの高さ。uv=[u0,v0,u1,v1] なら絵を貼る
  grd(o, U, V, nu = 1, nv = 1, { f = null, uv = null, w = null, flip = false, big = true } = {}) {
    this.beg(); let nx = U[1] * V[2] - U[2] * V[1], ny = U[2] * V[0] - U[0] * V[2], nz = U[0] * V[1] - U[1] * V[0]; const nl = (flip ? -1 : 1) * Math.hypot(nx, ny, nz); nx /= nl; ny /= nl; nz /= nl; const lu = Math.hypot(...U), lv = Math.hypot(...V), s = 1 / this.q.s, n0 = this.nv, W = nu + 1;
    const du = U.map(q => q / lu), dv = V.map(q => q / lv), rot = this.q.rot, wx = du[0] + du[2] * (Math.abs(du[2]) > .5 ? 1 : 0), bu = (o[0] * du[0] + o[1] * du[1] + o[2] * du[2]), bv = -(o[0] * dv[0] + o[1] * dv[1] + o[2] * dv[2]);
    for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
      const a = i / nu, b = j / nv, h = f ? f(a, b) : 0; let mx = nx, my = ny, mz = nz; if (f) { const e = .01, hu = (f(a + e, b) - f(a - e, b)) / (2 * e * lu), hv = (f(a, b + e) - f(a, b - e)) / (2 * e * lv); mx -= du[0] * hu + dv[0] * hv; my -= du[1] * hu + dv[1] * hv; mz -= du[2] * hu + dv[2] * hv; }
      let u = bu * s + a * lu * s, v = bv * s - b * lv * s; if (rot) { const t = u; u = v; v = t; } if (uv) { u = uv[0] + (uv[2] - uv[0]) * a; v = uv[3] + (uv[1] - uv[3]) * b; } this.v(o[0] + U[0] * a + V[0] * b + nx * h, o[1] + U[1] * a + V[1] * b + ny * h, o[2] + U[2] * a + V[2] * b + nz * h, mx, my, mz, u, v, w ? w(a, b) : undefined);
    }
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = n0 + j * W + i, b = a + 1, c = a + W, d = c + 1; flip ? (this.tri(a, d, b), this.tri(a, c, d)) : (this.tri(a, b, d), this.tri(a, d, c)); } return this.end(big);
  }
  // 絵の板（中心・幅・高さ・uvの四角）。手前(+z)向き
  pic(x, y, z, w, h, uv, nu = 1, nv = 1) { return this.grd([x - w / 2, y - h / 2, z], [w, 0, 0], [0, h, 0], nu, nv, { uv, big: false }); }
  // ---- なめらかな形
  // 向きを作り直す（v0・i0から先）。同じ場所の点はまとめるので、つなぎ目が出ない
  fix(v0, i0) {
    const P = this.P, I = this.I, N = this.N, n = this.nv - v0, M = new Map(), id = new Int32Array(n), ac = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { const j = (i + v0) * 3, k = Math.round(P[j] * 4000) * 1e10 + Math.round(P[j + 1] * 4000 + 4e4) * 1e5 + Math.round(P[j + 2] * 4000); const h = M.get(k); if (h === undefined) { M.set(k, i); id[i] = i; } else id[i] = h; }
    for (let i = i0; i < this.ni; i += 3) { const a = I[i] * 3, b = I[i + 1] * 3, c = I[i + 2] * 3, ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx; for (const q of [I[i], I[i + 1], I[i + 2]]) { const j = id[q - v0] * 3; ac[j] += x; ac[j + 1] += y; ac[j + 2] += z; } }
    for (let i = 0; i < n; i++) { const j = id[i] * 3, k = (i + v0) * 4, l = 127 / (Math.hypot(ac[j], ac[j + 1], ac[j + 2]) || 1); N[k] = ac[j] * l; N[k + 1] = ac[j + 1] * l; N[k + 2] = ac[j + 2] * l; } return this;
  }
  // 輪を重ねてつなぐ。rows=[[中心x,y,z, 横の半径ベクトル, 縦の半径ベクトル, 角ばり?],…]。cap 1=はじめ 2=終わり
  loft(rows, seg = 14, { p = 2.4, cap = 3, us = 1, a0 = 0, a1 = 6.28318 } = {}) {
    this.beg(); const n0 = this.nv, i0 = this.ni, W = seg + 1, s = 1 / this.q.s; let len = 0; rows.forEach((r, j) => { const e = 2 / (r[9] || p); if (j) { const q = rows[j - 1]; len += Math.hypot(r[0] - q[0], r[1] - q[1], r[2] - q[2]); } const ru = Math.hypot(r[3], r[4], r[5]), rv = Math.hypot(r[6], r[7], r[8]), pr = (ru + rv) * 3.1; for (let i = 0; i <= seg; i++) { const t = a0 + (a1 - a0) * i / seg, sn = Math.sin(t), cs = Math.cos(t), a = Math.sign(sn) * Math.abs(sn) ** e, b = Math.sign(cs) * Math.abs(cs) ** e; this.v(r[0] + r[3] * a + r[6] * b, r[1] + r[4] * a + r[7] * b, r[2] + r[5] * a + r[8] * b, 0, 1, 0, i / seg * pr * s * us, len * s); } });
    const A = rows[0], B = rows[rows.length - 1], M = rows[rows.length >> 1], cx = M[4] * M[8] - M[5] * M[7], cy = M[5] * M[6] - M[3] * M[8], cz = M[3] * M[7] - M[4] * M[6], fl = cx * (B[0] - A[0]) + cy * (B[1] - A[1]) + cz * (B[2] - A[2]) > 0; const t3 = (a, b, c) => fl ? this.tri(a, c, b) : this.tri(a, b, c);
    for (let j = 0; j < rows.length - 1; j++) for (let i = 0; i < seg; i++) { const a = n0 + j * W + i; t3(a, a + 1, a + W + 1); t3(a, a + W + 1, a + W); } const n1 = n0 + (rows.length - 1) * W; if (cap & 1) { const c = this.v(A[0], A[1], A[2], 0, 1, 0, 0, 0); for (let i = 0; i < seg; i++) t3(c, n0 + i + 1, n0 + i); } if (cap & 2) { const c = this.v(B[0], B[1], B[2], 0, 1, 0, 0, 0); for (let i = 0; i < seg; i++) t3(c, n1 + i, n1 + i + 1); }
    this.fix(n0, i0); return this.end();
  }
  // ふくらんだ箱（クッション）。中心と半分の大きさ。p が大きいほど角ばる
  sup(x, y, z, hx, hy, hz, p = 4, ws = 16, hs = 10, mod = null) {
    this.beg(); const n0 = this.nv, i0 = this.ni, W = ws + 1, s = 1 / this.q.s; for (let i = 0; i <= hs; i++) { const a = i / hs * Math.PI, sa = Math.sin(a), ca = Math.cos(a); for (let j = 0; j <= ws; j++) { const b = j / ws * 6.28318, dx = Math.sin(b) * sa, dy = ca, dz = Math.cos(b) * sa, t = (Math.abs(dx) ** p + Math.abs(dy) ** p + Math.abs(dz) ** p) ** (-1 / p); let X = dx * t * hx, Y = dy * t * hy, Z = dz * t * hz; if (mod) [X, Y, Z] = mod(X, Y, Z); const nx = Math.sign(dx) * Math.abs(dx * t) ** (p - 1) / hx, ny = Math.sign(dy) * Math.abs(dy * t) ** (p - 1) / hy, nz = Math.sign(dz) * Math.abs(dz * t) ** (p - 1) / hz, up = Math.abs(ny) * hy > .5; this.v(x + X, y + Y, z + Z, nx, ny, nz, (up ? X : Math.abs(dx * t) > .8 ? Z : X) * s, (up ? Z : -Y) * s); } }
    for (let i = 0; i < hs; i++) for (let j = 0; j < ws; j++) { const a = n0 + i * W + j, b = a + 1, c = a + W, d = c + 1; if (i) this.tri(a, d, b); if (i < hs - 1) this.tri(a, c, d); } if (mod) this.fix(n0, i0); return this.end();
  }
  // 角の丸い箱（丸みを k 段で）。中心x・底y・中心z
  pad(x, y, z, w, h, d, r = .03, k = 2, mod = null) {
    this.beg(); if (this.lo < .7 && !mod) k = 1; r = Math.min(r, w / 2.01, h / 2.01, d / 2.01); const hx = w / 2 - r, hy = h / 2 - r, hz = d / 2 - r, cy = y + h / 2, n0 = this.nv, i0 = this.ni, s = 1 / this.q.s, H = Math.PI / 2, W = 4 * (k + 1), rows = 2 * (k + 1);
    for (let i = 0; i < rows; i++) { const lo = i > k, th = (lo ? H + (i - k - 1) / k * H : i / k * H), st = Math.sin(th), ct = Math.cos(th); for (let q = 0; q < 4; q++) for (let j = 0; j <= k; j++) { const ph = q * H + j / k * H, nx = Math.sin(ph) * st, nz = Math.cos(ph) * st, sx = q < 2 ? 1 : -1, sz = q === 0 || q === 3 ? 1 : -1; let X = sx * hx + nx * r, Y = (lo ? -hy : hy) + ct * r, Z = sz * hz + nz * r; if (mod) [X, Y, Z] = mod(X, Y, Z); const up = Math.abs(ct) > .75, sd = Math.abs(nx) > Math.abs(nz); this.v(x + X, cy + Y, z + Z, nx, ct, nz, (up ? X : sd ? Z : X) * s, (up ? Z : -Y) * s); } }
    for (let i = 0; i < rows - 1; i++) for (let j = 0; j < W; j++) { const a = n0 + i * W + j, b = n0 + i * W + (j + 1) % W, c = a + W, e = b + W; this.tri(a, e, b); this.tri(a, c, e); } const c = q => n0 + q * (k + 1), e = q => n0 + (rows - 1) * W + q * (k + 1); this.tri(c(0), c(1), c(2)); this.tri(c(0), c(2), c(3)); this.tri(e(0), e(2), e(1)); this.tri(e(0), e(3), e(2)); if (mod) this.fix(n0, i0); return this.end();
  }
  // 板：輪郭（正面から見て左回り・へこみなし）を、z0〜z1 の厚みに押し出す。back=false なら裏は作らない
  slab(P, z0, z1, back = true) {
    this.beg(); const n = P.length, s = 1 / this.q.s, a = this.nv; for (const [x, y] of P) this.v(x, y, z1, 0, 0, 1, x * s, -y * s); for (let i = 1; i < n - 1; i++) this.tri(a, a + i, a + i + 1);
    if (back) { const b = this.nv; for (const [x, y] of P) this.v(x, y, z0, 0, 0, -1, x * s, -y * s); for (let i = 1; i < n - 1; i++) this.tri(b, b + i + 1, b + i); }
    for (let i = 0; i < n; i++) { const p = P[i], q = P[(i + 1) % n], dx = q[0] - p[0], dy = q[1] - p[1], c = this.nv; if (Math.hypot(dx, dy) < 1e-5) continue; for (const [r, z] of [[p, z0], [q, z0], [q, z1], [p, z1]]) this.v(r[0], r[1], z, dy, -dx, 0, r[0] * s, z * s); this.tri(c, c + 1, c + 2); this.tri(c, c + 2, c + 3); } return this.end();
  }
  get tris() { return this.ni / 3; }
  // 形を「動く部品」と、場所ごとのかたまりに分ける。点と番号はみんなで使いまわして、描く範囲だけを変える（見えないかたまりは描かずにすむ）
  split(mov, cell) { const g = this.splitG(mov, cell); let r; while (!(r = g.next()).done); return r.value; }
  *splitG(mov, cell) {   // 少しずつ（とちゅうで画面へ返せるように）
    const I = this.I, P = this.P, M = this.M, B = new Map(); for (let i = 0; i < this.ni; i += 3) { if (i && i % 24000 === 0) yield; const a = I[i] * 3, b = I[i + 1] * 3, c = I[i + 2] * 3, ex = Math.max(Math.abs(P[a] - P[b]), Math.abs(P[a + 2] - P[b + 2]), Math.abs(P[a] - P[c]), Math.abs(P[a + 2] - P[c + 2])), k = M[I[i] * 4 + 3] === mov ? 'mv' : ex > 2.6 ? 'big' : cell((P[a] + P[b] + P[c]) / 3, (P[a + 2] + P[b + 2] + P[c + 2]) / 3); let L = B.get(k); if (!L) B.set(k, L = []); L.push(i); }
    yield; const J = new Uint32Array(this.ni), R = []; let n = 0, c0 = 0; for (const k of [...B.keys()].sort((x, y) => (x === 'mv') - (y === 'mv'))) { const L = B.get(k), s = n, lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (const i of L) for (let j = 0; j < 3; j++) { const v = J[n++] = I[i + j]; for (let q = 0; q < 3; q++) { const w = P[v * 3 + q]; if (w < lo[q]) lo[q] = w; if (w > hi[q]) hi[q] = w; } } R.push({ k, s, n: n - s, c: lo.map((v, q) => (v + hi[q]) / 2), r: Math.hypot(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]) / 2 }); if ((c0 += L.length) > 9000) { c0 = 0; yield; } } I.set(J); yield; const g = yield* this.buildG(), sub = (s, m) => { const o = new THREE.BufferGeometry(); for (const nm in g.attributes) o.setAttribute(nm, g.attributes[nm]); o.setIndex(g.index); o.setDrawRange(s, m); return o; }, mv = R.find(q => q.k === 'mv'), st = R.filter(q => q !== mv); return { tris: this.ni / 3, still: sub(0, mv ? mv.s : this.ni), mv: mv ? sub(mv.s, mv.n) : null, list: st.map(q => ({ g: sub(q.s, q.n), c: q.c, r: q.r, any: q.k === 'big' })) };
  }
  // できた形を three の形に。範囲外の番号がないかも見る
  build() { const g = this.buildG(); let r; while (!(r = g.next()).done); return r.value; }
  *buildG() { const g = new THREE.BufferGeometry(), n = this.nv, a = (A, k, nm) => new THREE.BufferAttribute(A.slice(0, n * k), k, nm); g.setAttribute('position', a(this.P, 3)); g.setAttribute('aN', a(this.N, 4, true)); if (n > 30000) yield; g.setAttribute('uv', a(this.U, 2)); g.setAttribute('aC', a(this.C, 4, true)); if (n > 30000) yield; g.setAttribute('aM', a(this.M, 4, true)); g.setAttribute('aG', a(this.G, 4, false)); g.setIndex(new THREE.BufferAttribute(n < 65536 ? new Uint16Array(this.I.subarray(0, this.ni)) : this.I.slice(0, this.ni), 1)); return g; }
}

