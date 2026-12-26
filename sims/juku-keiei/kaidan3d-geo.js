// 学年の階段：形を作る道具（輪を重ねる・管・丸・角の丸い箱）。前作の道具を写して、使う分だけにした
export const { sin, cos, min, max, abs, sqrt, PI, hypot, floor, round, exp, sign, atan2, acos } = Math, TAU = PI * 2;
export const cl = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, mix = (a, b, k) => a + (b - a) * k, sm = (a, b, v) => { v = cl((v - a) / (b - a)); return v * v * (3 - 2 * v); };
export const rng = (s = 1) => () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export const hash = s => { let h = 2166136261; for (const c of String(s)) h = Math.imul(h ^ c.codePointAt(0), 16777619); return (h ^ h >>> 13) >>> 0; };
export const h1 = i => { const x = sin(i * 12.9898 + 4.13) * 43758.5453; return x - floor(x); };
// 点を通るなめらかな線の、t(0〜1)の場所
export const cr = (P, t) => { const n = P.length - 1, x = cl(t) * n, k = min(n - 1, x | 0), f = x - k, a = P[max(0, k - 1)], b = P[k], c = P[k + 1], d = P[min(n, k + 2)]; return b.map((_, j) => .5 * (2 * b[j] + (c[j] - a[j]) * f + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * f * f + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * f * f * f)); };

export class Geo {
  constructor(cap = 6000) { this.cap = cap; this.P = new Float32Array(cap * 3); this.N = new Float32Array(cap * 3); this.U = new Float32Array(cap * 2); this.C = new Uint8Array(cap * 4); this.K = new Float32Array(cap * 4); this.I = new Uint32Array(cap * 6); this.nv = this.ni = 0; this.X = [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0]; this.S = []; this.m(0xffffff); }
  grow() { const g = (a, k) => { const b = new a.constructor(this.cap * 2 * k); b.set(a); return b; }; this.P = g(this.P, 3); this.N = g(this.N, 3); this.U = g(this.U, 2); this.C = g(this.C, 4); this.K = g(this.K, 4); this.cap *= 2; }
  // 色と材質。k=種類の番号 a=まわりの暗さ(1で明るい) q=[4つの数]（ばしょごとの追加の値）
  m(c = 0xffffff, k = 0, q = null) { this.c = c; this.k = k; this.q = q || [0, 0, 0, 0]; this.sh = 1; return this; }
  tri(a, b, c) { if (this.ni + 3 > this.I.length) { const b2 = new Uint32Array(this.I.length * 2); b2.set(this.I); this.I = b2; } const I = this.I; I[this.ni++] = a; I[this.ni++] = b; I[this.ni++] = c; }
  push(x = 0, y = 0, z = 0, ry = 0, rx = 0, rz = 0, s = 1) {
    this.S.push(this.X); const A = this.X, cy = cos(ry), sy = sin(ry), cx = cos(rx), sx = sin(rx), cz = cos(rz), sz = sin(rz), R = [cy * cz + sy * sx * sz, cx * sz, -sy * cz + cy * sx * sz, -cy * sz + sy * sx * cz, cx * cz, sy * sz + cy * sx * cz, sy * cx, -sx, cy * cx].map(v => v * s), B = new Array(12);
    for (let c = 0; c < 3; c++) for (let r = 0; r < 3; r++) B[c * 3 + r] = A[r] * R[c * 3] + A[3 + r] * R[c * 3 + 1] + A[6 + r] * R[c * 3 + 2]; for (let r = 0; r < 3; r++) B[9 + r] = A[r] * x + A[3 + r] * y + A[6 + r] * z + A[9 + r]; this.X = B; return this;
  }
  pop() { this.X = this.S.pop(); return this; }
  at(x, y, z) { const m = this.X; return [m[0] * x + m[3] * y + m[6] * z + m[9], m[1] * x + m[4] * y + m[7] * z + m[10], m[2] * x + m[5] * y + m[8] * z + m[11]]; }
  v(x, y, z, a = 0, b = 1, c = 0, u = 0, v = 0) {
    const i = this.nv++; if (i >= this.cap) this.grow(); const m = this.X, j = i * 3, k = i * 4, P = this.P, N = this.N, C = this.C, s = this.sh;
    P[j] = m[0] * x + m[3] * y + m[6] * z + m[9]; P[j + 1] = m[1] * x + m[4] * y + m[7] * z + m[10]; P[j + 2] = m[2] * x + m[5] * y + m[8] * z + m[11];
    const nx = m[0] * a + m[3] * b + m[6] * c, ny = m[1] * a + m[4] * b + m[7] * c, nz = m[2] * a + m[5] * b + m[8] * c, l = 1 / (hypot(nx, ny, nz) || 1); N[j] = nx * l; N[j + 1] = ny * l; N[j + 2] = nz * l; this.U[i * 2] = u; this.U[i * 2 + 1] = v;
    C[k] = min(255, (this.c >> 16 & 255) * s); C[k + 1] = min(255, (this.c >> 8 & 255) * s); C[k + 2] = min(255, (this.c & 255) * s); C[k + 3] = this.k; this.K.set(this.q, k); return i;
  }
  // 向きを作り直す（v0・i0から先）。同じ場所の点はまとめるので、つなぎ目が出ない
  fix(v0, i0) {
    const P = this.P, I = this.I, N = this.N, n = this.nv - v0, M = new Map(), id = new Int32Array(n), ac = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { const j = (i + v0) * 3, k = round(P[j] * 5000) + '_' + round(P[j + 1] * 5000) + '_' + round(P[j + 2] * 5000), h = M.get(k); if (h === undefined) { M.set(k, i); id[i] = i; } else id[i] = h; }
    for (let i = i0; i < this.ni; i += 3) { const a = I[i] * 3, b = I[i + 1] * 3, c = I[i + 2] * 3, ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx; for (const q of [I[i], I[i + 1], I[i + 2]]) { if (q < v0) continue; const j = id[q - v0] * 3; ac[j] += x; ac[j + 1] += y; ac[j + 2] += z; } }
    for (let i = 0; i < n; i++) { const j = id[i] * 3, k = (i + v0) * 3, l = 1 / (hypot(ac[j], ac[j + 1], ac[j + 2]) || 1); N[k] = ac[j] * l; N[k + 1] = ac[j + 1] * l; N[k + 2] = ac[j + 2] * l; } return this;
  }
  // 式で作る面。f(u,v)=[x,y,z]。wrap=横につながる。flip=裏返す
  surf(nu, nv, f, { flip = false, us = 1, vs = 1 } = {}) { const a = this.nv, i0 = this.ni, w = nu + 1; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const p = f(i / nu, j / nv); this.v(p[0], p[1], p[2], 0, 1, 0, p[3] ?? i / nu * us, p[4] ?? j / nv * vs); } for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const c = a + j * w + i; flip ? (this.tri(c, c + w + 1, c + 1), this.tri(c, c + w, c + w + 1)) : (this.tri(c, c + 1, c + w + 1), this.tri(c, c + w + 1, c + w)); } return this.fix(a, i0); }
  box(x, y, z, w, h, d, b = .01) { return this.bb(x - w / 2, y, z - d / 2, x + w / 2, y + h, z + d / 2, b); }
  // 角を落とした箱
  bb(x0, y0, z0, x1, y1, z1, b = .01) {
    b = min(b, (x1 - x0) / 2.01, (y1 - y0) / 2.01, (z1 - z0) / 2.01); const c = [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], h = [(x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2], V = {}, e = h.map(v => v - b);
    const vt = (s, a) => { const k = s.join() + a; if (V[k] !== undefined) return V[k]; const p = [0, 1, 2].map(i => c[i] + s[i] * (i === a ? h[i] : e[i])), n = [0, 0, 0]; n[a] = s[a]; return V[k] = this.v(...p, ...n, a === 0 ? p[2] : p[0], a === 1 ? p[2] : p[1]); };
    const T = (i, j, k) => { const P = this.P, X = this.X, A = i * 3, B = j * 3, C = k * 3, u = [P[B] - P[A], P[B + 1] - P[A + 1], P[B + 2] - P[A + 2]], w = [P[C] - P[A], P[C + 1] - P[A + 1], P[C + 2] - P[A + 2]], n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], N = this.N, d = n[0] * (N[A] + N[B] + N[C]) + n[1] * (N[A + 1] + N[B + 1] + N[C + 1]) + n[2] * (N[A + 2] + N[B + 2] + N[C + 2]); d > 0 ? this.tri(i, j, k) : this.tri(i, k, j); void X; }, Q = (p, q, r, s) => { T(p, q, r); T(p, r, s); };
    for (let a = 0; a < 3; a++) { const B = (a + 1) % 3, C = (a + 2) % 3, S = (x, y, z) => { const s = [0, 0, 0]; s[a] = x; s[B] = y; s[C] = z; return s; }; for (const s of [-1, 1]) Q(vt(S(s, -1, -1), a), vt(S(s, 1, -1), a), vt(S(s, 1, 1), a), vt(S(s, -1, 1), a)); if (b > 0) for (const s of [-1, 1]) for (const t of [-1, 1]) Q(vt(S(-1, s, t), B), vt(S(1, s, t), B), vt(S(1, s, t), C), vt(S(-1, s, t), C)); }
    if (b > 0) for (let i = 0; i < 8; i++) { const s = [i & 1 ? 1 : -1, i & 2 ? 1 : -1, i & 4 ? 1 : -1]; T(vt(s, 0), vt(s, 1), vt(s, 2)); } return this;
  }
  // 回して作る形 pr=[[半径,高さ],…]（折れ目がきつい所は角を立てる）
  lat(x, y, z, pr, seg = 16, { sx = 1, sz = 1, ang = .7, us = 1 } = {}) {
    const rows = [], n = pr.length, T = []; for (let i = 0; i < n - 1; i++) { const dx = pr[i + 1][0] - pr[i][0], dy = pr[i + 1][1] - pr[i][1], l = hypot(dx, dy) || 1e-6; T.push([dy / l, -dx / l, l]); } let len = 0;
    for (let i = 0; i < n; i++) { const A = T[i - 1], B = T[i]; if (A) len += A[2]; if (A && B && A[0] * B[0] + A[1] * B[1] < ang) rows.push([pr[i], A, len, 0], [pr[i], B, len, 1]); else rows.push([pr[i], A && B ? [A[0] + B[0], A[1] + B[1]] : A || B, len, 1]); }
    const n0 = this.nv, W = seg + 1; for (const [p, m, l] of rows) { const nl = hypot(...m) || 1; for (let j = 0; j <= seg; j++) { const a = TAU * j / seg, c = sin(a), d = cos(a); this.v(x + c * p[0] * sx, y + p[1], z + d * p[0] * sz, c * m[0] / nl / sx, m[1] / nl, d * m[0] / nl / sz, j / seg * us, l); } }
    for (let r = 0; r < rows.length - 1; r++) { if (!rows[r][3]) continue; for (let j = 0; j < seg; j++) { const a = n0 + r * W + j, b = a + 1, c = a + W, d = c + 1; if (rows[r][0][0] > 1e-5) this.tri(a, b, d); if (rows[r + 1][0][0] > 1e-5) this.tri(a, d, c); } } return this;
  }
  cyl(x, y, z, r, h, seg = 12, r2 = r, cap = 3) { const p = []; if (cap & 1) p.push([0, 0]); p.push([r, 0], [r2, h]); if (cap & 2) p.push([0, h]); return this.lat(x, y, z, p, seg, { ang: .9 }); }
  sph(x, y, z, rx, ry = rx, rz = rx, ws = 12, hs = 8, p0 = 0, p1 = PI) {
    const n0 = this.nv, W = ws + 1; for (let i = 0; i <= hs; i++) { const p = p0 + (p1 - p0) * i / hs, sp = sin(p), cp = cos(p); for (let j = 0; j <= ws; j++) { const a = j / ws * TAU, c = sin(a) * sp, d = cos(a) * sp; this.v(x + c * rx, y + cp * ry, z + d * rz, c / rx, cp / ry, d / rz, j / ws, i / hs); } }
    for (let i = 0; i < hs; i++) for (let j = 0; j < ws; j++) { const a = n0 + i * W + j, b = a + 1, c = a + W, d = c + 1; if (i > 0 || p0 > 0) this.tri(a, d, b); if (i < hs - 1 || p1 < 3.14) this.tri(a, c, d); } return this;
  }
  // 管。r は数か (0〜1)=>太さ
  tub(pts, r, seg = 8, rad = 6, { cap = false, closed = false, straight = false, flat = 1 } = {}) {
    const n = pts.length, R = typeof r === 'function' ? r : () => r, Q = [], G = i => pts[closed ? (i + n) % n : cl(i, 0, n - 1)];
    for (let i = 0; i <= seg; i++) { const t = i / seg * (closed ? n : n - 1), k = min(floor(t), closed ? n - 1 : n - 2), f = t - k, a = G(k - 1), b = G(k), c = G(k + 1), d = G(k + 2); Q.push(straight ? [0, 1, 2].map(j => b[j] + (c[j] - b[j]) * f) : [0, 1, 2].map(j => .5 * (2 * b[j] + (c[j] - a[j]) * f + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * f * f + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * f * f * f))); }
    let nx = 0, ny = 0, nz = 0, len = 0; const n0 = this.nv, W = rad + 1;
    for (let i = 0; i <= seg; i++) {
      const a = closed ? Q[(i - 1 + seg) % seg] : Q[max(0, i - 1)], b = closed ? Q[(i + 1) % seg] : Q[min(seg, i + 1)], p = Q[i]; let tx = b[0] - a[0], ty = b[1] - a[1], tz = b[2] - a[2]; const tl = hypot(tx, ty, tz) || 1; tx /= tl; ty /= tl; tz /= tl; if (i) len += hypot(p[0] - Q[i - 1][0], p[1] - Q[i - 1][1], p[2] - Q[i - 1][2]);
      if (!i) { if (abs(ty) < .9) { nx = 0; ny = 1; nz = 0; } else { nx = 1; ny = 0; nz = 0; } } const dt = nx * tx + ny * ty + nz * tz; nx -= dt * tx; ny -= dt * ty; nz -= dt * tz; const nl = hypot(nx, ny, nz) || 1; nx /= nl; ny /= nl; nz /= nl; const bx = ty * nz - tz * ny, by = tz * nx - tx * nz, bz = tx * ny - ty * nx, rr = R(i / seg);
      for (let j = 0; j <= rad; j++) { const an = j / rad * TAU, c = cos(an) * flat, s = sin(an), ox = nx * c + bx * s, oy = ny * c + by * s, oz = nz * c + bz * s; this.v(p[0] + ox * rr, p[1] + oy * rr, p[2] + oz * rr, nx * cos(an) / flat + bx * s, ny * cos(an) / flat + by * s, nz * cos(an) / flat + bz * s, j / rad, len); }
    }
    for (let i = 0; i < seg; i++) for (let j = 0; j < rad; j++) { const a = n0 + i * W + j, b = a + 1, c = a + W, d = c + 1; this.tri(a, b, d); this.tri(a, d, c); }
    if (cap) for (const e of [0, seg]) { const q = Q[e], o = Q[e ? seg - 1 : 1], c = this.v(...q, q[0] - o[0], q[1] - o[1], q[2] - o[2]); for (let j = 0; j < rad; j++) e ? this.tri(c, n0 + e * W + j, n0 + e * W + j + 1) : this.tri(c, n0 + e * W + j + 1, n0 + e * W + j); } return this;
  }
  rod(a, b, r, rad = 6, r2 = r, cap = false) { return this.tub([a, b], r === r2 ? r : k => r + (r2 - r) * k, 1, rad, { straight: true, cap }); }
  // 輪を重ねてつなぐ。rows=[[中心x,y,z, 横の半径ベクトル, 縦の半径ベクトル, 角ばり?],…]。cap 1=はじめ 2=終わり。f(角度0〜1,段0〜1)=半径の倍率
  loft(rows, seg = 12, { p = 2.3, cap = 3, f = null } = {}) {
    const n0 = this.nv, i0 = this.ni, W = seg + 1, L = rows.length - 1; let len = 0; rows.forEach((r, j) => { const e = 2 / (r[9] || p); if (j) { const q = rows[j - 1]; len += hypot(r[0] - q[0], r[1] - q[1], r[2] - q[2]); } for (let i = 0; i <= seg; i++) { const t = TAU * i / seg, sn = sin(t), cs = cos(t), k = f ? f(i === seg ? 0 : i / seg, j / L) : 1, a = sign(sn) * abs(sn) ** e * k, b = sign(cs) * abs(cs) ** e * k; this.v(r[0] + r[3] * a + r[6] * b, r[1] + r[4] * a + r[7] * b, r[2] + r[5] * a + r[8] * b, 0, 1, 0, i / seg, len); } });
    const A = rows[0], B = rows[L], M = rows[rows.length >> 1], cx = M[4] * M[8] - M[5] * M[7], cy = M[5] * M[6] - M[3] * M[8], cz = M[3] * M[7] - M[4] * M[6], fl = cx * (B[0] - A[0]) + cy * (B[1] - A[1]) + cz * (B[2] - A[2]) > 0, t3 = (a, b, c) => fl ? this.tri(a, c, b) : this.tri(a, b, c);
    for (let j = 0; j < L; j++) for (let i = 0; i < seg; i++) { const a = n0 + j * W + i; t3(a, a + 1, a + W + 1); t3(a, a + W + 1, a + W); } const n1 = n0 + L * W; if (cap & 1) { const c = this.v(A[0], A[1], A[2]); for (let i = 0; i < seg; i++) t3(c, n0 + i + 1, n0 + i); } if (cap & 2) { const c = this.v(B[0], B[1], B[2]); for (let i = 0; i < seg; i++) t3(c, n1 + i, n1 + i + 1); } return this.fix(n0, i0);
  }
  // 立てた輪の重なり（y, 横, 奥, x, z）
  tower(rows, seg = 12, o = {}) { return this.loft(rows.map(([y, a, b, x = 0, z = 0, p]) => [x, y, z, a, 0, 0, 0, 0, b, p]), seg, o); }
  // 角の丸い箱。中心x・底y・中心z
  pad(x, y, z, w, h, d, r = .03, k = 2) {
    r = min(r, w / 2.01, h / 2.01, d / 2.01); const hx = w / 2 - r, hy = h / 2 - r, hz = d / 2 - r, cy = y + h / 2, n0 = this.nv, H = PI / 2, W = 4 * (k + 1), rows = 2 * (k + 1);
    for (let i = 0; i < rows; i++) { const lo = i > k, th = lo ? H + (i - k - 1) / k * H : i / k * H, st = sin(th), ct = cos(th); for (let q = 0; q < 4; q++) for (let j = 0; j <= k; j++) { const ph = q * H + j / k * H, nx = sin(ph) * st, nz = cos(ph) * st, sx = q < 2 ? 1 : -1, sz = q === 0 || q === 3 ? 1 : -1; this.v(x + sx * hx + nx * r, cy + (lo ? -hy : hy) + ct * r, z + sz * hz + nz * r, nx, ct, nz, sx, sz); } }
    for (let i = 0; i < rows - 1; i++) for (let j = 0; j < W; j++) { const a = n0 + i * W + j, b = n0 + i * W + (j + 1) % W, c = a + W, e = b + W; this.tri(a, e, b); this.tri(a, c, e); } const c = q => n0 + q * (k + 1), e = q => n0 + (rows - 1) * W + q * (k + 1); this.tri(c(0), c(1), c(2)); this.tri(c(0), c(2), c(3)); this.tri(e(0), e(2), e(1)); this.tri(e(0), e(3), e(2)); return this;
  }
  quad(a, b, c, d, u0 = 0, v0 = 0, u1 = 1, v1 = 1) { const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], w = [d[0] - a[0], d[1] - a[1], d[2] - a[2]], n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], i = this.nv; this.v(...a, ...n, u0, v0); this.v(...b, ...n, u1, v0); this.v(...c, ...n, u1, v1); this.v(...d, ...n, u0, v1); this.tri(i, i + 1, i + 2); this.tri(i, i + 2, i + 3); return this; }
  get tris() { return this.ni / 3; }
}
