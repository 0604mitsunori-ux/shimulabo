// 髪の3D：練習用の首のマネキン（形は計算で作る）と、髪の生え方・流し方。外の素材は使わない
import { THREE } from './hair3d-gl.js';
import { sin, cos, min, max, abs, sqrt, PI, TAU, hypot, floor, exp, pow, atan2, cl, mix, sm, rng } from './hair3d-props.js';
const el = (x, y, z, a, b, c, p, q, r) => { x -= a; y -= b; z -= c; const k = hypot(x / p, y / q, z / r), g = hypot(x / (p * p), y / (q * q), z / (r * r)); return g < 1e-6 ? -min(p, q, r) : k * (k - 1) / g; };
const smin = (a, b, k) => { const h = max(k - abs(a - b), 0) / k; return min(a, b) - h * h * k * .25; }, smax = (a, b, k) => -smin(-a, -b, k);
const cap = (x, y, z, ax, ay, az, bx, by, bz, r, s) => { const dx = bx - ax, dy = by - ay, dz = bz - az, px = x - ax, py = y - ay, pz = z - az, h = cl((px * dx + py * dy + pz * dz) / (dx * dx + dy * dy + dz * dz)); return hypot(px - dx * h, py - dy * h, pz - dz * h) - mix(r, s, h); };
export const BASE_Y = -1.84;
/* 頭の表面までの距離。顔は +z、1 ＝ 10cm。左右は同じ形 */
export function headSDF(x, y, z) {
  x = abs(x); let d = el(x, y, z, 0, .36, -.10, .755, .785, .905); d = smin(d, el(x, y, z, 0, .40, .27, .575, .52, .575), .16);
  let f = el(x, y, z, 0, -.10, .32, .575, .66, .545); f = smin(f, el(x, y, z, 0, -.50, .335, .425, .40, .475), .22); f = smin(f, el(x, y, z, 0, -.755, .665, .165, .150, .185), .20); f = smin(f, el(x, y, z, .33, -.155, .565, .235, .235, .255), .16); d = smin(d, f, .20);
  if (z > .3 && y < .5 && y > -.85) {
    d = smax(d, -el(x, y, z, .270, .085, 1.010, .205, .120, .170), .13); d = smin(d, el(x, y, z, .262, .030, .690, .158, .108, .148), .035);                                             // 目のくぼみと、閉じたまぶた
    let n = cap(x, y, z, 0, .155, .790, 0, -.165, .985, .060, .078); n = smin(n, el(x, y, z, 0, -.185, 1.010, .078, .070, .085), .05); n = smin(n, el(x, y, z, .078, -.218, .935, .058, .052, .072), .045); d = smin(d, n, .085);          // 鼻
    let m = el(x, y, z, .048, -.432, .848, .098, .036, .072); m = smin(m, el(x, y, z, 0, -.440, .858, .06, .030, .068), .02); const lo = el(x, y, z, 0, -.512, .838, .112, .044, .076); d = smin(d, min(m, lo), .030); d = smax(d, -cap(x, y, z, 0, -.4745, .925, .125, -.4700, .868, .010, .006), .020); // 口
  }
  if (x > .55 && y < .4 && y > -.4 && abs(z) < .4) {                                                                                                                                 // 耳
    const c = .978, s = .208, U = z + .045, u = U * c + y * s, v = y * c - U * s, w = x - .735 - max(-u, 0) * .55 - .02, k = hypot(u / .112, v / .188), rim = hypot((k - 1) * .135, w - .012) - .024, disc = el(w, v, u, -.01, 0, 0, .030, .185, .108); let e = smin(rim, disc, .035); e = smin(e, hypot(w - .002, (v + .185) * .8, u - .030) - .042, .05); e = smin(e, hypot((hypot(u / .062, (v - .02) / .115) - 1) * .085, w - .010) - .016, .025); e = smax(e, -el(w, v, u, .035, -.015, .012, .036, .078, .048), .025); d = smin(d, e, .035);
  }
  d = smin(d, cap(x, y, z * .97, 0, -.45, -.19, 0, -2.1, -.25, .455, .475), .20); return max(d, BASE_Y - y);
}
/* 距離の表（髪が頭にめりこまないように使う）と、表面の網目 */
// 少しずつ進む仕事を、最後まで一気に進める
export const all = g => { let q; do q = g.next(); while (!q.done); return q.value; };
export class Head {
  // late＝1 なら、あとで buildG を少しずつ進める
  constructor(late) { if (!late) all(this.buildG()); }
  *buildG() {
    const h = this.h = .037, nx = this.nx = 29, ny = this.ny = 88, nz = this.nz = 66, O = this.O = [0, -1.96, -1.14], D = this.D = new Float32Array(nx * ny * nz); for (let k = 0, o = 0; k < nz; k++, k % 4 || (yield)) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) D[o++] = headSDF(i * h, O[1] + j * h, O[2] + k * h);
    this.geo = yield* this._mesh();
  }
  d(x, y, z) { const h = this.h, { nx, ny, nz, O, D } = this; let u = abs(x) / h, v = (y - O[1]) / h, w = (z - O[2]) / h, e = 0; if (u > nx - 1.001) { e += (u - nx + 1.001) * h; u = nx - 1.001; } if (v < 0) { v = 0; } if (v > ny - 1.001) { e += (v - ny + 1.001) * h; v = ny - 1.001; } if (w < 0) { e -= w * h; w = 0; } if (w > nz - 1.001) { e += (w - nz + 1.001) * h; w = nz - 1.001; } const i = u | 0, j = v | 0, k = w | 0, a = u - i, b = v - j, c = w - k, o = (k * ny + j) * nx + i, p = o + nx, q = o + nx * ny, r = q + nx; const m = (s, t, f) => s + (t - s) * f; return m(m(m(D[o], D[o + 1], a), m(D[p], D[p + 1], a), b), m(m(D[q], D[q + 1], a), m(D[r], D[r + 1], a), b), c) + e; }
  g(x, y, z) { const e = .02, a = this.d(x + e, y, z) - this.d(x - e, y, z), b = this.d(x, y + e, z) - this.d(x, y - e, z), c = this.d(x, y, z + e) - this.d(x, y, z - e), l = hypot(a, b, c) || 1; return [a / l, b / l, c / l]; }
  // 真ん中から外へ進んで、頭の表面にあたる所
  hit(dx, dy, dz, c = [0, .30, -.10]) { let a = .2, b = 1.6; for (let i = 0; i < 18; i++) { const m = (a + b) / 2; this.d(c[0] + dx * m, c[1] + dy * m, c[2] + dz * m) < 0 ? a = m : b = m; } return [c[0] + dx * a, c[1] + dy * a, c[2] + dz * a]; }
  *_mesh() {
    const { nx, ny, nz, O, h, D } = this, NX = nx * 2 - 1, at = (i, j, k) => D[(k * ny + j) * nx + abs(i - nx + 1)], id = new Int32Array(NX * ny * nz).fill(-1), P = [], N = [], C = [], S = [], I = []; const g6 = (x, y, z) => { const e = .004, a = headSDF(x + e, y, z) - headSDF(x - e, y, z), b = headSDF(x, y + e, z) - headSDF(x, y - e, z), c = headSDF(x, y, z + e) - headSDF(x, y, z - e), l = hypot(a, b, c) || 1; return [a / l, b / l, c / l]; };
    for (let k = 0; k < nz - 1; k++, k % 2 || (yield)) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < NX - 1; i++) { let n = 0, sx = 0, sy = 0, sz = 0, neg = 0; const v = [at(i, j, k), at(i + 1, j, k), at(i, j + 1, k), at(i + 1, j + 1, k), at(i, j, k + 1), at(i + 1, j, k + 1), at(i, j + 1, k + 1), at(i + 1, j + 1, k + 1)]; for (const q of v) if (q < 0) neg++; if (!neg || neg === 8) continue; for (const [a, b] of ED) if ((v[a] < 0) !== (v[b] < 0)) { const t = v[a] / (v[a] - v[b]); sx += mix(a & 1, b & 1, t); sy += mix(a >> 1 & 1, b >> 1 & 1, t); sz += mix(a >> 2, b >> 2, t); n++; }
      let x = (i - nx + 1 + sx / n) * h, y = O[1] + (j + sy / n) * h, z = O[2] + (k + sz / n) * h; for (let q = 0; q < 2; q++) { const g = g6(x, y, z), e = headSDF(x, y, z); x -= g[0] * e; y -= g[1] * e; z -= g[2] * e; } const g = g6(x, y, z); id[(k * ny + j) * NX + i] = P.length / 3; P.push(x, y, z); N.push(...g);
      // 作りものの肌・くちびる・まぶた
      const X = abs(x), lip = z > .82 ? sm(.004, -.010, min(el(X, y, z, .048, -.432, .848, .100, .037, .074), el(X, y, z, 0, -.512, .838, .114, .045, .078), el(X, y, z, 0, -.440, .858, .062, .032, .070))) : 0, lid = z > .6 ? sm(.05, -.004, el(X, y, z, .262, .045, .690, .165, .105, .155)) * sm(-.03, .05, y) : 0, ck = exp(-(((X - .37) / .17) ** 2 + ((y + .20) / .14) ** 2)) * (z > .3 ? 1 : 0); let c = [.70, .565, .475]; const mx = (a, b, t) => a.map((v, i) => mix(v, b[i], t)); c = mx(c, [.72, .42, .35], ck * .28); c = mx(c, [.42, .24, .26], lid * .42); c = mx(c, [.47, .135, .125], lip * .82); C.push(...c); S.push(scalp(x, y, z)); }
    const Q = (a, b, c, d, f) => { if (a < 0 || b < 0 || c < 0 || d < 0) return; f ? I.push(a, b, c, a, c, d) : I.push(a, c, b, a, d, c); }, X = (i, j, k) => id[(k * ny + j) * NX + i]; for (let k = 1; k < nz - 1; k++, k % 8 || (yield)) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < NX - 1; i++) { const a = at(i, j, k) < 0; if (a !== at(i + 1, j, k) < 0) Q(X(i, j - 1, k - 1), X(i, j, k - 1), X(i, j, k), X(i, j - 1, k), a); if (a !== at(i, j + 1, k) < 0) Q(X(i - 1, j, k - 1), X(i - 1, j, k), X(i, j, k), X(i, j, k - 1), a); if (a !== at(i, j, k + 1) < 0) Q(X(i - 1, j - 1, k), X(i, j - 1, k), X(i, j, k), X(i - 1, j, k), a); }
    const G = new THREE.BufferGeometry(), A = (k, a, n) => G.setAttribute(k, new THREE.BufferAttribute(new Float32Array(a), n)); A('position', P, 3); A('normal', N, 3); A('color', C, 3); A('aSc', S, 1); G.setIndex(new THREE.BufferAttribute(new Uint32Array(I), 1)); return G;
  }
}
const ED = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]];
/* 髪の生えぎわ：向き（前0〜うしろπ）ごとの高さ */
const HL = [[0, .655], [.35, .665], [.62, .60], [.86, .44], [1.04, .16], [1.16, -.02], [1.30, -.10], [1.42, .02], [1.56, .16], [1.80, .17], [1.98, .04], [2.16, -.20], [2.45, -.44], [2.80, -.53], [3.15, -.55]];
export function hairline(th) { let i = 1; while (i < HL.length - 1 && HL[i][0] < th) i++; const [a, b] = HL[i - 1], [c, d] = HL[i]; return mix(b, d, sm(0, 1, (th - a) / (c - a)) * .5 + cl((th - a) / (c - a)) * .5); }
export function scalp(x, y, z) { const th = atan2(abs(x), z + .10); return sm(-.045, .07, y - hairline(th)); }
/* 生える場所を、かたよりなく選ぶ。順番はまぜてあるので、先頭から何本取っても全体に散る */
export function roots(H, n, seed = 3) { const R = rng(seed), o = [], M = floor(n / .565), G = PI * (3 - sqrt(5)); for (let i = 0; i < M; i++) { const y = 1 - 1.72 * (i + .5) / M, r = sqrt(max(1 - y * y, 0)), a = i * G + (R() - .5) * .3, p = H.hit(cos(a) * r, y + (R() - .5) * .02, sin(a) * r); const e = p[1] - hairline(atan2(abs(p[0]), p[2] + .10)); if (e > .035 * (R() - .35)) o.push([p[0], p[1], p[2], R(), e]); } for (let i = o.length - 1; i > 0; i--) { const j = floor(R() * (i + 1)); [o[i], o[j]] = [o[j], o[i]]; } return o.slice(0, n); }
/* ── 髪型。まず少ない本数の「もとの毛」を、頭にそわせて重力で下ろす ── */
export function comb(H, G, o) {
  const { part = .16, end = -1.3, vol = .16, grav = 1, sweep = 1, prof = null, len = 0, lift = .10, jag = 0, seed = 5, lean = 0, tuck = 0, minR = .78 } = o, R = rng(seed), ds = .055, out = []; const A = [part, 1.12, .62], B = [part * .4, 1.13, -.42];
  const pf = y => { if (y >= prof[0][0]) return prof[0][1]; for (let i = 1; i < prof.length; i++) if (y >= prof[i][0]) return mix(prof[i][1], prof[i - 1][1], sm(prof[i][0], prof[i - 1][0], y)); return prof[prof.length - 1][1]; };
  for (const r of G) {
    const [x, y, z] = r, n = H.g(x, y, z), L = [[x, y, z]]; const t = cl(((x - A[0]) * (B[0] - A[0]) + (z - A[2]) * (B[2] - A[2])) / ((B[0] - A[0]) ** 2 + (B[2] - A[2]) ** 2)), ax = x - mix(A[0], B[0], t), az = z - mix(A[2], B[2], t), al = hypot(ax, az) || 1; const front = sm(-.05, .60, z) * sm(.2, .6, y), hi = cl((y + .5) / 1.6), sd = ax < 0 ? -1 : 1;
    let dx = mix(ax / al, sd, front * .85), dy = mix(-.35 - .5 * (1 - hi), -.05, front), dz = mix(az / al, -.42 * sweep, front); let q = dx * n[0] + dy * n[1] + dz * n[2]; dx -= n[0] * q; dy -= n[1] * q; dz -= n[2] * q; let l = hypot(dx, dy, dz) || 1; const up = lift * (3 + 1.0 * front); dx = dx / l + n[0] * up; dy = dy / l + n[1] * up; dz = dz / l + n[2] * up;
    const rnd = R(), off = .012 + vol * (1 - .35 * front) * pow(cl(hi * .72 + rnd * .34), 1.4), Ye = (typeof end === 'function' ? end(atan2(x, -z), hi, rnd, r) : end) + (R() - .5) * .02 + (jag ? jag * (sin(x * 9 + 1) * .5 + sin(x * 21 + z * 13) * .3 + (R() - .5) * 1.1) : 0), Lm = len ? (typeof len === 'function' ? len(r, hi, rnd) : len) : 9; let px = x, py = y, pz = z, s = 0, leave = 0, r0 = 0;
    for (let i = 0; i < 90; i++) {
      l = hypot(dx, dy, dz) || 1; dx /= l; dy /= l; dz /= l; let X = px + dx * ds, Y = py + dy * ds, Z = pz + dz * ds; const o2 = off * sm(-.12, .62, s) + .012, sd1 = H.d(X, Y, Z); if (sd1 < o2) { const g = H.g(X, Y, Z), k = o2 - sd1; X += g[0] * k; Y += g[1] * k; Z += g[2] * k; leave = s; } else if (sd1 < o2 + .05) leave = s; dx = X - px; dy = Y - py; dz = Z - pz; l = hypot(dx, dy, dz) || 1; dx /= l; dy /= l; dz /= l; s += ds; px = X; py = Y; pz = Z; L.push([X, Y, Z]);
      if (s > Lm || !len && py < Ye) break; const near = sm(.12, .0, sd1 - o2), fr = sm(.10, .60, Z) * sm(-1.1, .3, py); dy -= grav * ds * mix(3.4, 2.3, near) * (1 - .55 * fr * sm(.35, .75, py)); dz -= fr * ds * 3.4 * sweep; dx += fr * ds * 2.4 * sd * sm(.92, .60, abs(X)) + lean * ds;
      if (prof && py < .12) { const h = hypot(X, Z + .1) || 1; r0 ||= max(h, minR) * (.93 + .07 * rnd); const k = (r0 * pf(py) - h) * 5.5 * ds; dx += X / h * k; dz += (Z + .1) / h * k; if (tuck) { const c = tuck * sm(Ye + .42, Ye + .04, py) * ds * 9; dx -= X / h * c; dz -= (Z + .1) / h * c; dy += c * .35; } }
    }
    out.push({ P: L, len: s, leave, hi, off, r });
  } return out;
}
/* 同じ間隔の点にそろえる */
export function resample(L, K) { const S = [0]; for (let i = 1; i < L.length; i++) S.push(S[i - 1] + hypot(L[i][0] - L[i - 1][0], L[i][1] - L[i - 1][1], L[i][2] - L[i - 1][2])); const T = S[S.length - 1] || 1e-6, o = new Float32Array(K * 3); let j = 0; for (let k = 0; k < K; k++) { const s = T * k / (K - 1); while (j < S.length - 2 && S[j + 1] < s) j++; const t = cl((s - S[j]) / ((S[j + 1] - S[j]) || 1)), a = L[j], b = L[min(j + 1, L.length - 1)]; for (let q = 0; q < 3; q++) o[k * 3 + q] = mix(a[q], b[q], t); } return [o, T]; }
/* 近くの「もとの毛」を3本ずつ見つける（分け目をまたがない） */
export function bind(rs, gs, part = .16) { const n = rs.length, g = gs.length, I = new Uint16Array(n * 3), W = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const [x, y, z] = rs[i], sx = x > part * .7, top = y > .45 && z > -.42; let a = 1e9, b = 1e9, c = 1e9, A = 0, B = 0, C = 0; for (let j = 0; j < g; j++) { const q = gs[j], dx = q[0] - x, dy = q[1] - y, dz = q[2] - z; let d = dx * dx + dy * dy + dz * dz; if (d > c) continue; if (top && sx !== q[0] > part * .7) d += 1.5; if (d < a) { c = b; C = B; b = a; B = A; a = d; A = j; } else if (d < b) { c = b; C = B; b = d; B = j; } else if (d < c) { c = d; C = j; } } const e = .0004, w = [1 / (a + e), 1 / (b + e), 1 / (c + e)], s = w[0] + w[1] + w[2]; I.set([A, B, C], i * 3); W.set(w.map(v => v / s), i * 3); } return { I, W }; }
/* もとの毛 → 描く毛。房・うねり・くるくる・ぱさつきを足し、1本ずつ K 個の点にする（x,y,z,ゆれやすさ） */
export function weave(rs, gs, bd, K, o = {}) {
  const { clump = .35, wave = 0, wl = .9, curl = 0, cl: cL = .55, cs = .12, frizz = .010, fly = .04, thick = .05, tip = .5, even = 0, seed = 9, big = 0, from = .04, to = .34 } = o, n = rs.length, D = new Float32Array(n * K * 4), R = rng(seed), H = gs.G ||= gs.map(g => resample(g.P, K)), SUP = big ? (() => { const S = [...gs.keys()].slice(0, big); return gs.map(g => { let b = 0, d = 9; for (const j of S) { const q = gs[j].r, e = hypot(q[0] - g.r[0], q[1] - g.r[1], q[2] - g.r[2]) + ((q[0] > .11) !== (g.r[0] > .11) && g.r[1] > .5 ? 1 : 0); if (e < d) { d = e; b = j; } } return b; }); })() : null, lk = gs.map((g, i) => { const r = rng(i * 7 + 3); return [r() * TAU, r(), r(), r()]; }), info = new Float32Array(n * 4);
  for (let i = 0; i < n; i++) {
    const [x, y, z] = rs[i], a = bd.I[i * 3], b = bd.I[i * 3 + 1], c = bd.I[i * 3 + 2], wa = bd.W[i * 3], wb = bd.W[i * 3 + 1], wc = bd.W[i * 3 + 2], a2 = SUP ? SUP[a] : a, A = H[a][0], B = H[b][0], C = H[c][0], Z0 = H[a2][0], ga = gs[a], [ph, l1, l2, l3] = lk[a2], q1 = R(), q2 = R() * TAU, q3 = R() * TAU, q4 = R(), isF = R() < fly, th = (R() - .35) * thick * 2, La = ga.len, dv = ga.leave, ox = x - Z0[0], oy = y - Z0[1], oz = z - Z0[2], fz = frizz * (isF ? 3.2 : 1) * (.5 + q1), sh = 1 - (even ? 0 : q4 * q4 * .06), f1 = 2.2 + q1 * 2.5, f2 = 5 + q4 * 5;
    for (let k = 0; k < K; k++) {
      const s = k / (K - 1) * sh, kk = s * (K - 1), k0 = min(K - 2, floor(kk)), t = kk - k0, j = k0 * 3, u = s, e = sm(0, .22, u); const G = (T, q) => T[j + q] + (T[j + 3 + q] - T[j + q]) * t; const Ax = G(A, 0), Ay = G(A, 1), Az = G(A, 2); let X = x + (Ax - A[0]) * wa + (G(B, 0) - B[0]) * wb + (G(C, 0) - C[0]) * wc, Y = y + (Ay - A[1]) * wa + (G(B, 1) - B[1]) * wb + (G(C, 1) - C[1]) * wc, Z = z + (Az - A[2]) * wa + (G(B, 2) - B[2]) * wb + (G(C, 2) - C[2]) * wc;
      // もとの毛の向きと、頭から外への向き
      const j2 = min(K - 2, k0 + 1) * 3, j0 = max(0, k0 - 1) * 3; let tx = A[j2 + 3 - 3] - A[j0], ty = A[j2 + 1] - A[j0 + 1], tz = A[j2 + 2] - A[j0 + 2], l = hypot(tx, ty, tz) || 1; tx /= l; ty /= l; tz /= l; let nx = Ax, ny = max(Ay - .25, 0) * .9, nz = Az + .12; const dn = nx * tx + ny * ty + nz * tz; nx -= tx * dn; ny -= ty * dn; nz -= tz * dn; l = hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l; const bx = ty * nz - tz * ny, by = tz * nx - tx * nz, bz = tx * ny - ty * nx; const Ls = s * La;
      const cm = clump * mix(.25, 1, sm(.1, .9, u)), pn = 1 - tip * sm(.25, 1, u); let cx = (SUP ? G(Z0, 0) : Ax) + ox * pn, cy = (SUP ? G(Z0, 1) : Ay) + oy * pn, cz = (SUP ? G(Z0, 2) : Az) + oz * pn; X = mix(X, cx, cm); Y = mix(Y, cy, cm); Z = mix(Z, cz, cm); let dn1 = th * e * pn, db = 0;
      if (wave) { const f = wave * sm(.08, .55, u) * (.7 + .6 * l1); dn1 += f * .7 * sin(Ls / wl * TAU + ph); db += f * sin(Ls / wl * TAU * .97 + ph + 1.1 + l2); }
      if (curl) { const f = curl * (.75 + .5 * l1) * sm(from, to, u) * (1 - .25 * u), g = Ls / (cL * (.85 + .3 * l2)) * TAU * (l3 < .5 ? 1 : -1) + ph + (q1 - .5) * cs * 6; dn1 += f * cos(g); db += f * sin(g); }
      const fa = fz * sm(.02, .8, u) * (isF ? 1.2 : 1); dn1 += fa * (sin(Ls * f1 * 1.35 + q2) + .40 * sin(Ls * f2 * .95 + q3)) + (isF ? fz * u * 1.4 : 0); db += fa * (sin(Ls * f1 * 1.2 + q3) + .40 * sin(Ls * f2 * .88 + q2));
      const o4 = (i * K + k) * 4; D[o4] = X + nx * dn1 + bx * db; D[o4 + 1] = Y + ny * dn1 + by * db; D[o4 + 2] = Z + nz * dn1 + bz * db; D[o4 + 3] = cl((Ls - dv * .9) / 1.25) * (Ls > dv * .9 ? 1 : 0);
    }
    const m = (i * K + floor(K * .72)) * 4; info[i * 4] = atan2(D[m], -(D[m + 2] + .08)); info[i * 4 + 1] = cl(ga.hi * .72 + (th / thick + .7) / 2 * .4); info[i * 4 + 2] = cl(hypot(ox, oy, oz) / .10); info[i * 4 + 3] = La * sh;
  } return { D, info, K, n };
}
/* まわりの髪にどれだけ埋もれているか。こまかい升目に髪の量をためて、外へ向かってたどる */
const OX = 44, OY = 48, OZ = 44, OG = .085, OO = [-1.87, -2.25, -1.87];
export function occl(D, K, n, w) {
  const F = new Float32Array(OX * OY * OZ), at = (x, y, z) => { const i = (x - OO[0]) / OG | 0, j = (y - OO[1]) / OG | 0, k = (z - OO[2]) / OG | 0; return i < 0 || j < 0 || k < 0 || i >= OX || j >= OY || k >= OZ ? -1 : (k * OY + j) * OX + i; }, c = w / (OG * OG * OG);
  for (let i = 0; i < n; i++) for (let k = 0; k < K - 1; k++) { const a = (i * K + k) * 4, q = at(D[a], D[a + 1], D[a + 2]); if (q >= 0) F[q] += hypot(D[a + 4] - D[a], D[a + 5] - D[a + 1], D[a + 6] - D[a + 2]) * c; }
  const S = [.05, .12, .20, .30, .42], W = [.05, .07, .08, .10, .12]; for (let i = 0; i < n; i++) for (let k = 0; k < K; k++) { const a = (i * K + k) * 4, x = D[a], y = D[a + 1], z = D[a + 2]; let nx = x, ny = max(y - .1, -.4) * .55, nz = z + .06; const l = hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l; let t = 0; for (let s = 0; s < 5; s++) { const q = at(x + nx * S[s], y + ny * S[s], z + nz * S[s]); if (q >= 0) t += F[q] * W[s]; } D[a + 3] = floor(cl(D[a + 3]) * 31 + .5) + cl(exp(-t * .85), .02, .96); }
  const fl = (x, y, z) => { const u = (x - OO[0]) / OG - .5, v = (y - OO[1]) / OG - .5, w = (z - OO[2]) / OG - .5, i = floor(u), j = floor(v), k = floor(w); if (i < 0 || j < 0 || k < 0 || i > OX - 2 || j > OY - 2 || k > OZ - 2) return 0; const a = u - i, b = v - j, c = w - k, o = (k * OY + j) * OX + i, m = (p, q, t) => p + (q - p) * t, L = q => m(m(F[q], F[q + 1], a), m(F[q + OX], F[q + OX + 1], a), b); return m(L(o), L(o + OX * OY), c); };
  return (x, y, z, nx, ny, nz) => { let t = 0; for (let s = 0; s < 5; s++) t += fl(x + nx * S[s], y + ny * S[s], z + nz * S[s]) * W[s]; return exp(-t * .8); };   // 頭の表面の暗さにも使う
}
/* 点の表 → GPUへ（1行に毛をいくつもならべる） */
export const TW = 2048; export function strandTex(D, K) { const per = floor(TW / K), n = D.length / 4 / K, h = Math.ceil(n / per), F = new Uint16Array(TW * h * 4), f = THREE.DataUtils.toHalfFloat; for (let i = 0; i < n; i++) { const y = floor(i / per), x = (i % per) * K; for (let k = 0; k < K; k++) { const a = (i * K + k) * 4, b = (y * TW + x + k) * 4; for (let q = 0; q < 4; q++) F[b + q] = f(D[a + q]); } } const t = new THREE.DataTexture(F, TW, h, THREE.RGBAFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; }
