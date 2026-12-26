// 歯科の街：形を作る道具（2026-12-26）
// 動かない物は全部ここで1つの形にまとめる。頂点ごとに「色・すみの暗さ・面の種類・光る強さ・敷地の番号」を持たせるので、材質は1つで済む。
import * as THREE from '../../assets/three/three.module.js';
export { THREE };
export const PI = Math.PI, TAU = PI * 2;
export const rng = (s = 1) => () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, lerp = (a, b, k) => a + (b - a) * k, smooth = (a, b, v) => { v = clamp((v - a) / (b - a)); return v * v * (3 - 2 * v); }, mix3 = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
export const hash = (a, b = 0) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };

// 面の種類。1〜8 は窓のある壁（uv＝窓のます）、9〜14 は手ざわりだけ、20〜 は特別な描き方
export const K = { flat: 0, house: 1, apt: 2, office: 3, ribbon: 4, glass: 5, shop: 6, danchi: 7, side: 8, kawara: 9, seam: 10, conc: 11, brick: 12, wood: 13, solar: 14, soil: 15, leaf: 20, sign: 21, lamp: 22, field: 23, name: 24, tooth: 25, water: 26 };
// 木の種類（季節の色と葉の多さは uLeaf で変える）
export const LF = { sakura: 0, zelkova: 1, ginkgo: 2, green: 3, conifer: 4, hedge: 5 };

const BX = [[0, 1, 5, 4], [2, 3, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5], [4, 5, 7, 6], [0, 1, 3, 2]];

export class Geo {
  constructor(cap = 20000) { this.cap = cap; this.ic = cap * 3; this.P = new Float32Array(cap * 3); this.N = new Int8Array(cap * 4); this.U = new Float32Array(cap * 2); this.C = new Uint8Array(cap * 4); this.M = new Uint8Array(cap * 4); this.I = new Uint32Array(cap * 3); this.nv = this.ni = 0; this.X = [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0]; this.S = []; this.id = 0; this.rd = 0; this.or = 0; this.m(0xffffff); }
  // 色と種類。e=光る強さ0〜4
  m(c, k = 0, e = 0) { this.r = c >> 16 & 255; this.g = c >> 8 & 255; this.b = c & 255; this.k = k; this.e = Math.min(255, e * 63.75); return this; }
  sh(f) { this.r = clamp(this.r * f, 0, 255); this.g = clamp(this.g * f, 0, 255); this.b = clamp(this.b * f, 0, 255); return this; }   // 明るさを変える
  push(x = 0, y = 0, z = 0, ry = 0, rx = 0, rz = 0, s = 1) {
    this.S.push(this.X); const A = this.X, cy = Math.cos(ry), sy = Math.sin(ry), cx = Math.cos(rx), sx = Math.sin(rx), cz = Math.cos(rz), sz = Math.sin(rz);
    const R = [cy * cz + sy * sx * sz, cx * sz, -sy * cz + cy * sx * sz, -cy * sz + sy * sx * cz, cx * cz, sy * sz + cy * sx * cz, sy * cx, -sx, cy * cx].map(v => v * s), B = new Array(12);
    for (let c = 0; c < 3; c++) for (let r = 0; r < 3; r++) B[c * 3 + r] = A[r] * R[c * 3] + A[3 + r] * R[c * 3 + 1] + A[6 + r] * R[c * 3 + 2];
    for (let r = 0; r < 3; r++) B[9 + r] = A[r] * x + A[3 + r] * y + A[6 + r] * z + A[9 + r]; this.X = B; return this;
  }
  pop() { this.X = this.S.pop(); return this; }
  at(x, y, z) { const m = this.X; return [m[0] * x + m[3] * y + m[6] * z + m[9], m[1] * x + m[4] * y + m[7] * z + m[10], m[2] * x + m[5] * y + m[8] * z + m[11]]; }
  _grow() { const g = (a, k) => { const b = new a.constructor(this.cap * 2 * k); b.set(a); return b; }; this.P = g(this.P, 3); this.N = g(this.N, 4); this.U = g(this.U, 2); this.C = g(this.C, 4); this.M = g(this.M, 4); this.cap *= 2; }
  v(x, y, z, a, b, c, u = 0, v = 0, ao = 255) {
    const i = this.nv++; if (i >= this.cap) this._grow(); const m = this.X, j = i * 3, k = i * 4, P = this.P, N = this.N, C = this.C, M = this.M;
    P[j] = m[0] * x + m[3] * y + m[6] * z + m[9]; P[j + 1] = m[1] * x + m[4] * y + m[7] * z + m[10]; P[j + 2] = m[2] * x + m[5] * y + m[8] * z + m[11];
    const nx = m[0] * a + m[3] * b + m[6] * c, ny = m[1] * a + m[4] * b + m[7] * c, nz = m[2] * a + m[5] * b + m[8] * c, l = 127 / (Math.hypot(nx, ny, nz) || 1); N[k] = nx * l; N[k + 1] = ny * l; N[k + 2] = nz * l; N[k + 3] = this.or * 127;
    this.U[i * 2] = u; this.U[i * 2 + 1] = v; C[k] = this.r; C[k + 1] = this.g; C[k + 2] = this.b; C[k + 3] = ao; M[k] = this.k; M[k + 1] = this.e; M[k + 2] = this.id; M[k + 3] = this.rd; return i;
  }
  tri(a, b, c) { if (this.ni + 3 > this.ic) { this.ic *= 2; const q = new Uint32Array(this.ic); q.set(this.I); this.I = q; } const I = this.I; I[this.ni++] = a; I[this.ni++] = b; I[this.ni++] = c; }
  // 四角。外から見て 左下→右下→右上→左上
  quad(a, b, c, d, u0 = 0, v0 = 0, u1 = 1, v1 = 1) {
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], wx = d[0] - a[0], wy = d[1] - a[1], wz = d[2] - a[2]; let nx = uy * wz - uz * wy, ny = uz * wx - ux * wz, nz = ux * wy - uy * wx;
    if (!nx && !ny && !nz) { const qx = c[0] - a[0], qy = c[1] - a[1], qz = c[2] - a[2]; nx = uy * qz - uz * qy; ny = uz * qx - ux * qz; nz = ux * qy - uy * qx; }
    const i = this.v(a[0], a[1], a[2], nx, ny, nz, u0, v0); this.v(b[0], b[1], b[2], nx, ny, nz, u1, v0); this.v(c[0], c[1], c[2], nx, ny, nz, u1, v1); this.v(d[0], d[1], d[2], nx, ny, nz, u0, v1); this.tri(i, i + 1, i + 2); this.tri(i, i + 2, i + 3); return this;
  }
  tri3(a, b, c, uv = [0, 0, 1, 0, .5, 1]) { const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], wx = c[0] - a[0], wy = c[1] - a[1], wz = c[2] - a[2], n = [uy * wz - uz * wy, uz * wx - ux * wz, ux * wy - uy * wx], i = this.v(...a, ...n, uv[0], uv[1]); this.v(...b, ...n, uv[2], uv[3]); this.v(...c, ...n, uv[4], uv[5]); this.tri(i, i + 1, i + 2); return this; }
  // 箱。底の中心(x,y,z)・幅・高さ・奥行き。nc/nd/nf＝正面・側面の窓の数と階数。skip＝作らない面（'fblrtd'＝手前 奥 左 右 上 下）
  box(x, y, z, w, h, d, { nc = 1, nd = 1, nf = 1, skip = 'd', u0 = 0, v0 = 0 } = {}) {
    const a = x - w / 2, b = x + w / 2, c = z - d / 2, e = z + d / 2, t = y + h, s = q => !skip.includes(q), v1 = v0 + nf;
    if (s('f')) this.quad([a, y, e], [b, y, e], [b, t, e], [a, t, e], u0, v0, u0 + nc, v1); if (s('b')) this.quad([b, y, c], [a, y, c], [a, t, c], [b, t, c], u0 + 40, v0, u0 + 40 + nc, v1);
    if (s('l')) this.quad([a, y, c], [a, y, e], [a, t, e], [a, t, c], u0 + 20, v0, u0 + 20 + nd, v1); if (s('r')) this.quad([b, y, e], [b, y, c], [b, t, c], [b, t, e], u0 + 60, v0, u0 + 60 + nd, v1);
    if (s('t')) this.quad([a, t, e], [b, t, e], [b, t, c], [a, t, c], 0, 0, w, d); if (s('d')) this.quad([a, y, c], [b, y, c], [b, y, e], [a, y, e], 0, 0, w, d); return this;
  }
  bb(x0, y0, z0, x1, y1, z1, o) { return this.box((x0 + x1) / 2, y0, (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0, o); }
  // 平らな屋根：ふち（立ち上がり）つき
  flat(x, y, z, w, d, rim = .08, th = .05, cTop = 0x9a9a96, cRim = null, kTop = K.conc) {
    const a = x - w / 2, b = x + w / 2, c = z - d / 2, e = z + d / 2, i0 = a + th, i1 = b - th, k0 = c + th, k1 = e - th, t = y + rim, sv = [this.r, this.g, this.b, this.k, this.e];
    if (cRim !== null) this.m(cRim); else this.k = 0, this.e = 0;
    this.quad([a, y, e], [b, y, e], [b, t, e], [a, t, e]); this.quad([b, y, c], [a, y, c], [a, t, c], [b, t, c]); this.quad([a, y, c], [a, y, e], [a, t, e], [a, t, c]); this.quad([b, y, e], [b, y, c], [b, t, c], [b, t, e]);
    this.quad([a, t, e], [b, t, e], [i1, t, k1], [i0, t, k1]); this.quad([b, t, c], [a, t, c], [i0, t, k0], [i1, t, k0]); this.quad([a, t, c], [a, t, e], [i0, t, k1], [i0, t, k0]); this.quad([b, t, e], [b, t, c], [i1, t, k0], [i1, t, k1]);
    this.quad([i1, y, k1], [i0, y, k1], [i0, t, k1], [i1, t, k1]); this.quad([i0, y, k0], [i1, y, k0], [i1, t, k0], [i0, t, k0]); this.quad([i0, y, k1], [i0, y, k0], [i0, t, k0], [i0, t, k1]); this.quad([i1, y, k0], [i1, y, k1], [i1, t, k1], [i1, t, k0]);
    this.m(cTop, kTop); this.quad([i0, y + .004, k1], [i1, y + .004, k1], [i1, y + .004, k0], [i0, y + .004, k0], 0, 0, w, d); [this.r, this.g, this.b, this.k, this.e] = sv; return this;
  }
  // 切り妻の屋根。棟は x の向き。ov＝のき、cw＝妻の壁の色
  gable(x, y, z, w, d, h, ov = .1, cw = 0xffffff, kw = 0) {
    const a = x - w / 2, b = x + w / 2, c = z - d / 2, e = z + d / 2, oy = -h * ov / (d / 2), A = a - ov, B = b + ov, C = c - ov, E = e + ov, t = y + h, th = .045, sl = Math.hypot(h, d / 2) + ov, sv = [this.r, this.g, this.b, this.k, this.e];
    this.quad([A, y + oy + th, E], [B, y + oy + th, E], [B, t + th, z], [A, t + th, z], 0, 0, w + ov * 2, sl); this.quad([B, y + oy + th, C], [A, y + oy + th, C], [A, t + th, z], [B, t + th, z], 0, 0, w + ov * 2, sl);
    this.k = 0; this.sh(.78); this.quad([A, y + oy, E], [B, y + oy, E], [B, y + oy + th, E], [A, y + oy + th, E]); this.quad([B, y + oy, C], [A, y + oy, C], [A, y + oy + th, C], [B, y + oy + th, C]);
    for (const [X, s] of [[A, -1], [B, 1]]) { const f = [X, y + oy, C], g = [X, y + oy, E], q = [X, t, z], f2 = [X, y + oy + th, C], g2 = [X, y + oy + th, E], q2 = [X, t + th, z]; if (s < 0) { this.quad(f, q, q2, f2); this.quad(q, g, g2, q2); } else { this.quad(g, q, q2, g2); this.quad(q, f, f2, q2); } }
    this.m(cw, kw); this.tri3([a, y, c], [a, y, e], [a, t - .01, z], [0, 0, 1, 0, .5, .8]); this.tri3([b, y, e], [b, y, c], [b, t - .01, z], [0, 0, 1, 0, .5, .8]); [this.r, this.g, this.b, this.k, this.e] = sv; return this;
  }
  // 寄せ棟の屋根
  hip(x, y, z, w, d, h, ov = .1) {
    const A = x - w / 2 - ov, B = x + w / 2 + ov, C = z - d / 2 - ov, E = z + d / 2 + ov, r = Math.min(w, d) / 2 * .92, rx = Math.max(.02, w / 2 - r), rz = Math.max(.02, d / 2 - r), t = y + h, sv = [this.r, this.g, this.b, this.k, this.e], sl = Math.hypot(h, r);
    this.quad([A, y, E], [B, y, E], [x + rx, t, z + rz], [x - rx, t, z + rz], 0, 0, w, sl); this.quad([B, y, C], [A, y, C], [x - rx, t, z - rz], [x + rx, t, z - rz], 0, 0, w, sl); this.quad([A, y, C], [A, y, E], [x - rx, t, z + rz], [x - rx, t, z - rz], 0, 0, d, sl); this.quad([B, y, E], [B, y, C], [x + rx, t, z - rz], [x + rx, t, z + rz], 0, 0, d, sl); this.quad([x - rx, t, z + rz], [x + rx, t, z + rz], [x + rx, t, z - rz], [x - rx, t, z - rz]);
    this.k = 0; this.sh(.8); const u = y - .04; this.quad([A, u, E], [B, u, E], [B, y, E], [A, y, E]); this.quad([B, u, C], [A, u, C], [A, y, C], [B, y, C]); this.quad([A, u, C], [A, u, E], [A, y, E], [A, y, C]); this.quad([B, u, E], [B, u, C], [B, y, C], [B, y, E]); [this.r, this.g, this.b, this.k, this.e] = sv; return this;
  }
  // 円柱・円すい（r2＝上の半径）
  cyl(x, y, z, r, h, seg = 10, r2 = r, cap = 1, { us = 1, a0 = 0, a1 = TAU } = {}) {
    const n0 = this.nv, sl = (r - r2) / (h || 1); for (let i = 0; i <= seg; i++) { const a = a0 + (a1 - a0) * i / seg, c = Math.sin(a), s = Math.cos(a); this.v(x + c * r, y, z + s * r, c, sl, s, i / seg * us, 0); this.v(x + c * r2, y + h, z + s * r2, c, sl, s, i / seg * us, 1); }
    for (let i = 0; i < seg; i++) { const a = n0 + i * 2; this.tri(a, a + 2, a + 3); if (r2 > 1e-4) this.tri(a, a + 3, a + 1); }
    if (cap & 1 && r2 > 1e-4) this.disc(x, y + h, z, r2, seg); if (cap & 2) this.disc(x, y, z, r, seg, -1); return this;
  }
  disc(x, y, z, r, seg = 12, up = 1, rz = r) { const c = this.v(x, y, z, 0, up, 0, .5, .5); for (let i = 0; i <= seg; i++) { const a = i / seg * TAU; this.v(x + Math.sin(a) * r, y, z + Math.cos(a) * rz, 0, up, 0, .5 + Math.sin(a) * .5, .5 + Math.cos(a) * .5); } for (let i = 0; i < seg; i++) up > 0 ? this.tri(c, c + 1 + i, c + 2 + i) : this.tri(c, c + 2 + i, c + 1 + i); return this; }
  // 回転体
  lat(x, y, z, pr, seg = 14, sx = 1, sz = 1) { const n0 = this.nv, W = seg + 1, n = pr.length; for (let i = 0; i < n; i++) { const p = pr[i], a = pr[Math.max(0, i - 1)], b = pr[Math.min(n - 1, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1]; for (let j = 0; j <= seg; j++) { const t = j / seg * TAU, c = Math.sin(t), s = Math.cos(t); this.v(x + c * p[0] * sx, y + p[1], z + s * p[0] * sz, c * dy, -dx, s * dy, j / seg, i / (n - 1)); } } for (let i = 0; i < n - 1; i++) for (let j = 0; j < seg; j++) { const a = n0 + i * W + j; this.tri(a, a + 1, a + W + 1); this.tri(a, a + W + 1, a + W); } return this; }
  sph(x, y, z, rx, ry = rx, rz = rx, ws = 10, hs = 7) { const n0 = this.nv, W = ws + 1; for (let i = 0; i <= hs; i++) { const p = PI * i / hs, sp = Math.sin(p), cp = Math.cos(p); for (let j = 0; j <= ws; j++) { const a = j / ws * TAU, c = Math.sin(a) * sp, d = Math.cos(a) * sp; this.v(x + c * rx, y + cp * ry, z + d * rz, c / rx, cp / ry, d / rz, j / ws, i / hs); } } for (let i = 0; i < hs; i++) for (let j = 0; j < ws; j++) { const a = n0 + i * W + j, b = a + 1, c = a + W, d = c + 1; if (i) this.tri(a, d, b); if (i < hs - 1) this.tri(a, c, d); } return this; }
  // 棒。n＝角の数
  rod(a, b, r, n = 4, r2 = r) {
    const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], l = Math.hypot(dx, dy, dz) || 1, t = [dx / l, dy / l, dz / l], h = Math.abs(t[1]) < .9 ? [0, 1, 0] : [1, 0, 0]; let p = [t[1] * h[2] - t[2] * h[1], t[2] * h[0] - t[0] * h[2], t[0] * h[1] - t[1] * h[0]]; const pl = Math.hypot(...p); p = p.map(q => q / pl); const q = [t[1] * p[2] - t[2] * p[1], t[2] * p[0] - t[0] * p[2], t[0] * p[1] - t[1] * p[0]], n0 = this.nv;
    for (let i = 0; i <= n; i++) { const s = i / n * TAU, c = Math.cos(s), d = Math.sin(s), o = [0, 1, 2].map(k => p[k] * c + q[k] * d); this.v(a[0] + o[0] * r, a[1] + o[1] * r, a[2] + o[2] * r, ...o, i / n, 0); this.v(b[0] + o[0] * r2, b[1] + o[1] * r2, b[2] + o[2] * r2, ...o, i / n, 1); } for (let i = 0; i < n; i++) { const k = n0 + i * 2; this.tri(k, k + 2, k + 3); this.tri(k, k + 3, k + 1); } return this;
  }
  // 点の列を棒でつなぐ
  line(pts, r, n = 4) { for (let i = 0; i < pts.length - 1; i++) this.rod(pts[i], pts[i + 1], r, n); return this; }
  // 平らな多角形（上向き・反時計まわりに見えるように並べる）
  poly(pts, y, us = 1) { const n0 = this.nv; let A = 0; for (let i = 0; i < pts.length; i++) { const p = pts[i], q = pts[(i + 1) % pts.length]; A += p[0] * q[1] - q[0] * p[1]; } for (const p of pts) this.v(p[0], y, p[1], 0, 1, 0, p[0] * us, p[1] * us); for (let i = 1; i < pts.length - 1; i++) A < 0 ? this.tri(n0, n0 + i, n0 + i + 1) : this.tri(n0, n0 + i + 1, n0 + i); return this; }
  // 押し出し：上から見た形 pts を y0〜y1 に
  ext(pts, y0, y1, us = 1) { let A = 0; for (let i = 0; i < pts.length; i++) { const p = pts[i], q = pts[(i + 1) % pts.length]; A += p[0] * q[1] - q[0] * p[1]; } const P = A < 0 ? pts : [...pts].reverse(); for (let i = 0; i < P.length; i++) { const p = P[i], q = P[(i + 1) % P.length], l = Math.hypot(q[0] - p[0], q[1] - p[1]); this.quad([p[0], y0, p[1]], [q[0], y0, q[1]], [q[0], y1, q[1]], [p[0], y1, p[1]], 0, 0, l * us, (y1 - y0) * us); } return this.poly(P, y1, us); }
  // ひとかたまりの葉。頂点の uv.x に半径を入れておき、冬は中心へちぢめる
  blob(x, y, z, r, ry, ty, sd = 0, lod = 1) {
    const B = ICO[lod], n0 = this.nv, R = this.rd; this.k = K.leaf; for (const p of B.p) { const f = 1 + .22 * (hash(p[0] * 3.1 + sd, p[1] * 5.7 + p[2] * 2.3) - .5) * 2, fl = p[1] < -.35 ? .72 : 1; this.v(x + p[0] * r * f, y + p[1] * ry * f * fl, z + p[2] * r * f, p[0], p[1] * r / ry, p[2], r * f, ty, 120 + 135 * clamp(p[1] * .5 + .55) | 0); } for (const t of B.t) this.tri(n0 + t[0], n0 + t[1], n0 + t[2]); this.rd = R; return this;
  }
  get tris() { return this.ni / 3; }
  // ほかの形を写して足す（SDFで作った歯など）
  mesh(m, x = 0, y = 0, z = 0, s = 1) { const n0 = this.nv; for (let i = 0; i < m.n; i++) this.v(m.P[i * 3] * s + x, m.P[i * 3 + 1] * s + y, m.P[i * 3 + 2] * s + z, m.N[i * 3], m.N[i * 3 + 1], m.N[i * 3 + 2], m.P[i * 3], m.P[i * 3 + 1], m.A ? m.A[i] : 255); for (let i = 0; i < m.I.length; i += 3) this.tri(n0 + m.I[i], n0 + m.I[i + 1], n0 + m.I[i + 2]); return this; }
  // 三角形を大きい順の3つの山に分ける（遠くでは小さい物を、水の映りこみでは大きい物だけを描く）。n1＝映りこみ用、n2＝遠くから見る時
  sort() {
    const { P, I, M } = this, n = this.ni / 3, B = new Uint8Array(n), c = [0, 0, 0]; for (let i = 0; i < n; i++) { const a = I[i * 3], b = I[i * 3 + 1] * 3, d = I[i * 3 + 2] * 3, q = a * 3, ux = P[b] - P[q], uy = P[b + 1] - P[q + 1], uz = P[b + 2] - P[q + 2], wx = P[d] - P[q], wy = P[d + 1] - P[q + 1], wz = P[d + 2] - P[q + 2], s = Math.hypot(uy * wz - uz * wy, uz * wx - ux * wz, ux * wy - uy * wx) / 2, k = M[a * 4]; c[B[i] = s > (k === K.leaf ? .0075 : k === K.lamp ? .004 : .014) ? 0 : s > .0016 || k === K.lamp ? 1 : 2]++; }
    const o = new Uint32Array(this.ni), p = [0, c[0] * 3, (c[0] + c[1]) * 3]; for (let i = 0; i < n; i++) { const k = B[i]; o[p[k]++] = I[i * 3]; o[p[k]++] = I[i * 3 + 1]; o[p[k]++] = I[i * 3 + 2]; } this.I = o; this.ic = o.length; this.n1 = c[0] * 3; this.n2 = (c[0] + c[1]) * 3; return this;
  }
  build(g = new THREE.BufferGeometry()) { const n = this.nv, a = (A, k, nm) => new THREE.BufferAttribute(A.slice(0, n * k), k, nm); g.setAttribute('position', a(this.P, 3)); g.setAttribute('aN', a(this.N, 4, true)); g.setAttribute('uv', a(this.U, 2)); g.setAttribute('aC', a(this.C, 4, true)); g.setAttribute('aM', a(this.M, 4)); g.setIndex(new THREE.BufferAttribute(n < 65536 ? new Uint16Array(this.I.subarray(0, this.ni)) : this.I.slice(0, this.ni), 1)); g.n1 = this.n1; g.n2 = this.n2; return g; }
}

// 球を三角に割ったもの（0＝20枚 1＝80枚 2＝320枚）
export const ICO = (() => { const t = (1 + Math.sqrt(5)) / 2, nm = p => { const l = Math.hypot(...p); return p.map(v => v / l); }; let p = [[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t], [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]].map(nm), f = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]]; const o = [{ p, t: f }]; for (let k = 0; k < 2; k++) { p = [...p]; const M = new Map(), mid = (a, b) => { const q = a < b ? a * 1e4 + b : b * 1e4 + a; if (!M.has(q)) { M.set(q, p.length); p.push(nm([0, 1, 2].map(i => p[a][i] + p[b][i]))); } return M.get(q); }; f = f.flatMap(([a, b, c]) => { const d = mid(a, b), e = mid(b, c), g = mid(c, a); return [[a, d, g], [b, e, d], [c, g, e], [d, e, g]]; }); o.push({ p, t: f }); } return o; })();

// ---- 「中が負になる式」から面を作る（表面の網）。f(x,y,z) ＝ 面までの距離のめやす
export function sdfMesh(f, lo, hi, n) {
  const st = (hi[0] - lo[0]) / n, nx = n + 1, ny = Math.ceil((hi[1] - lo[1]) / st) + 1, nz = Math.ceil((hi[2] - lo[2]) / st) + 1, F = new Float32Array(nx * ny * nz), at = (i, j, k) => i + nx * (j + ny * k);
  for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) F[at(i, j, k)] = f(lo[0] + i * st, lo[1] + j * st, lo[2] + k * st);
  const id = new Int32Array(nx * ny * nz).fill(-1), P = [], I = [];
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    let m = 0; const v = new Array(8); for (let c = 0; c < 8; c++) { v[c] = F[at(i + (c & 1), j + (c >> 1 & 1), k + (c >> 2))]; if (v[c] < 0) m |= 1 << c; } if (m === 0 || m === 255) continue;
    let x = 0, y = 0, z = 0, q = 0; for (let a = 0; a < 8; a++) for (const b of [1, 2, 4]) if (!(a & b)) { const c = a | b, p = v[a], r = v[c]; if (p < 0 !== r < 0) { const t = p / (p - r); x += (a & 1) + (b === 1 ? t : 0); y += (a >> 1 & 1) + (b === 2 ? t : 0); z += (a >> 2) + (b === 4 ? t : 0); q++; } }
    id[at(i, j, k)] = P.length / 3; P.push(lo[0] + (i + x / q) * st, lo[1] + (j + y / q) * st, lo[2] + (k + z / q) * st);
  }
  const face = (a, b, c, d, s) => { if (a < 0 || b < 0 || c < 0 || d < 0) return; s ? I.push(a, b, c, a, c, d) : I.push(a, c, b, a, d, c); };
  for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) { const p = F[at(i, j, k)] < 0; if (p !== F[at(i + 1, j, k)] < 0) face(id[at(i, j - 1, k - 1)], id[at(i, j, k - 1)], id[at(i, j, k)], id[at(i, j - 1, k)], p); if (p !== F[at(i, j + 1, k)] < 0) face(id[at(i - 1, j, k - 1)], id[at(i - 1, j, k)], id[at(i, j, k)], id[at(i, j, k - 1)], p); if (p !== F[at(i, j, k + 1)] < 0) face(id[at(i - 1, j - 1, k)], id[at(i, j - 1, k)], id[at(i, j, k)], id[at(i - 1, j, k)], p); }
  const N = new Float32Array(P.length), e = st * .7; for (let i = 0; i < P.length; i += 3) { const x = P[i], y = P[i + 1], z = P[i + 2], a = f(x + e, y, z) - f(x - e, y, z), b = f(x, y + e, z) - f(x, y - e, z), c = f(x, y, z + e) - f(x, y, z - e), l = Math.hypot(a, b, c) || 1; N[i] = a / l; N[i + 1] = b / l; N[i + 2] = c / l; }
  return { n: P.length / 3, P: Float32Array.from(P), N, I: Uint32Array.from(I) };
}
export const smin = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * .25; }, smax = (a, b, k) => -smin(-a, -b, k);
// 奥歯（看板用）：高さ1くらい、原点が真ん中。4つの山・まん中のくぼみ・2本の根
export const toothSDF = (x, y, z) => {
  const az = Math.abs(z), q = (px, py, pz, ax, ay, a2) => { const u = (x - px) / ax, v = (y - py) / ay, w = (z - pz) / a2, l = Math.hypot(u, v, w); return (l - 1) * Math.min(ax, ay, a2); };
  let d = q(0, .16, 0, .40, .33, .31); for (const s of [-1, 1]) for (const t of [-1, 1]) d = smin(d, q(s * .20, .31, t * .125, .205, .20, .185), .12);
  d = smax(d, -(Math.hypot(x * .72, y - .60, z * 1.1) - .155), .13);
  for (const s of [-1, 1]) { const t = clamp((.06 - y) / .56), cx = s * (.175 + .075 * Math.sin(t * PI * .9) - .05 * t * t), r = lerp(.205, .062, t ** .85), py = Math.max(y - .06, -.50 - y, 0); d = smin(d, Math.hypot(x - cx, z * .92, py) - r, .10); }
  return smax(d, -(Math.hypot(x, (y + .50) * .62, z * .35) - .118), .07);
};

// ---- 建物の高さの地図：すみの暗さと、夜の光のとどき方を調べる
export class HGrid {
  constructor(HX, HZ, st = .16) { this.HX = HX; this.HZ = HZ; this.st = st; this.w = Math.ceil(HX * 2 / st); this.h = Math.ceil(HZ * 2 / st); this.H = new Float32Array(this.w * this.h); }
  rect(x, z, w, d, ry, h, y0 = 0) { const c = Math.cos(ry), s = Math.sin(ry), r = Math.hypot(w, d) / 2, st = this.st, i0 = Math.max(0, Math.floor((x - r + this.HX) / st)), i1 = Math.min(this.w - 1, Math.ceil((x + r + this.HX) / st)), j0 = Math.max(0, Math.floor((z - r + this.HZ) / st)), j1 = Math.min(this.h - 1, Math.ceil((z + r + this.HZ) / st)); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const dx = (i + .5) * st - this.HX - x, dz = (j + .5) * st - this.HZ - z, u = dx * c - dz * s, v = dx * s + dz * c; if (Math.abs(u) < w / 2 && Math.abs(v) < d / 2) { const k = j * this.w + i; if (this.H[k] < h) this.H[k] = h; } } }
  clear(x, z, w, d, ry) { const c = Math.cos(ry), s = Math.sin(ry), r = Math.hypot(w, d) / 2, st = this.st; for (let j = Math.max(0, Math.floor((z - r + this.HZ) / st)); j <= Math.min(this.h - 1, Math.ceil((z + r + this.HZ) / st)); j++) for (let i = Math.max(0, Math.floor((x - r + this.HX) / st)); i <= Math.min(this.w - 1, Math.ceil((x + r + this.HX) / st)); i++) { const dx = (i + .5) * st - this.HX - x, dz = (j + .5) * st - this.HZ - z; if (Math.abs(dx * c - dz * s) < w / 2 && Math.abs(dx * s + dz * c) < d / 2) this.H[j * this.w + i] = 0; } }
  get(x, z) { const i = (x + this.HX) / this.st | 0, j = (z + this.HZ) / this.st | 0; return x < -this.HX || z < -this.HZ || i >= this.w || j >= this.h ? 0 : this.H[j * this.w + i]; }
  max(x, z, r) { let m = 0; for (let a = 0; a < 12; a++) for (const q of [r * .4, r * .75, r]) m = Math.max(m, this.get(x + Math.cos(a / 12 * TAU) * q, z + Math.sin(a / 12 * TAU) * q)); return Math.max(m, this.get(x, z)); }
  // 空がどれだけ見えるか（0〜1）
  vis(x, y, z, nx, ny, nz) { const up = ny > .5, dn = ny < -.5; if (dn) return .35; let s = 0, w = 0; for (const [a, b] of DIR) { const d = up ? 1 : a * nx + b * nz; if (d < .08) continue; let t = 0; for (const q of STP) { const h = (this.get(x + a * q + nx * .06, z + b * q + nz * .06) - y - .02) / q; if (h > t) t = h; } s += d * (1 - t / Math.sqrt(1 + t * t)); w += d; } return w ? s / w : 1; }
  // 街全体の明るさの絵（RGB＝夜の明かり、A＝空の見え方）
  see(ax, ay, az, bx, bz) { const n = 6; for (let i = 1; i < n; i++) { const k = i / n; if (this.get(lerp(ax, bx, k), lerp(az, bz, k)) > lerp(ay, .05, k)) return 0; } return 1; }
  bake(geo) { const P = geo.P, N = geo.N, C = geo.C, M = geo.M; for (let i = 0; i < geo.nv; i++) { const j = i * 3, k = i * 4, m = M[k]; if (m === K.water) continue; const nx = N[k] / 127, ny = N[k + 1] / 127, nz = N[k + 2] / 127; C[k + 3] = C[k + 3] * (.10 + .90 * this.vis(P[j] + nx * .05, P[j + 1], P[j + 2] + nz * .05, nx, ny, nz)); } }
}
const DIR = Array.from({ length: 8 }, (_, i) => [Math.cos((i + .5) / 8 * TAU), Math.sin((i + .5) / 8 * TAU)]), STP = [.22, .5, 1, 1.9, 3.4];
