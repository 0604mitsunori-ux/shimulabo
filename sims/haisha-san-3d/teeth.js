// 歯医者さん3D：歯の形・歯ぐき・断面（単位は 1 = 1cm。x=歯ならびの向き、y=上、z=ほおの側）
import { THREE, NOISE, clamp, lerp, smooth, rng } from '../../assets/cine/core.js';
const { abs, sqrt, exp, max, min, sin, cos, PI, pow } = Math, D2 = THREE.DoubleSide;
export const smax = (a, b, k) => { const h = max(k - abs(a - b), 0) / k; return max(a, b) + h * h * k * .25; }, smin = (a, b, k) => -smax(-a, -b, k);
const h1 = n => { const s = sin(n * 127.1) * 43758.5453; return s - Math.floor(s); };
export const nz = (x, y, z = 0) => { const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z), f = x - i, g = y - j, h = z - k, u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g), w = h * h * (3 - 2 * h), H = (a, b, c) => h1((i + a) + (j + b) * 57.3 + (k + c) * 113.7), L = (c) => lerp(lerp(H(0, 0, c), H(1, 0, c), u), lerp(H(0, 1, c), H(1, 1, c), u), v); return lerp(L(0), L(1), w) * 2 - 1; };
// なめらかな曲線の表（すばやく引く）
const lut = pts => { const n = 160, lo = -.6, hi = 1.2, A = new Float32Array(n + 1), P = pts, m = P.map((p, i) => i === 0 || i === P.length - 1 ? 0 : (P[i + 1][1] - P[i - 1][1]) / (P[i + 1][0] - P[i - 1][0])); for (let i = 0; i <= n; i++) { const t = lo + (hi - lo) * i / n; let k = 0; while (k < P.length - 2 && t > P[k + 1][0]) k++; const a = P[k], b = P[k + 1], d = b[0] - a[0], u = clamp((t - a[0]) / d), u2 = u * u, u3 = u2 * u; A[i] = (2 * u3 - 3 * u2 + 1) * a[1] + (u3 - 2 * u2 + u) * d * m[k] + (-2 * u3 + 3 * u2) * b[1] + (u3 - u2) * d * m[k + 1]; } return t => { const q = clamp((t - lo) / (hi - lo)) * n, i = min(n - 1, q | 0), f = q - i; return A[i] + (A[i + 1] - A[i]) * f; }; };
const MOL = { a: lut([[-.55, .74], [0, .80], [.3, .93], [.62, 1], [.85, .965], [1.05, .90]]), b: lut([[-.55, .84], [0, .90], [.22, 1], [.5, .95], [.78, .80], [1.05, .64]]), c: lut([[-.55, .84], [0, .88], [.35, .97], [.6, .97], [.82, .86], [1.05, .72]]) };
const PRE = { a: lut([[-.55, .62], [0, .70], [.3, .86], [.66, 1], [.85, .94], [1.05, .80]]), b: lut([[-.55, .84], [0, .90], [.25, 1], [.55, .90], [.8, .68], [1.05, .42]]), c: lut([[-.55, .84], [0, .88], [.35, .98], [.6, .93], [.82, .76], [1.05, .50]]) };
const INC = { a: lut([[-.55, .58], [0, .66], [.3, .80], [.7, .97], [.9, 1], [1.05, .97]]), b: lut([[-.55, .90], [0, 1], [.16, 1.04], [.45, .84], [.75, .54], [1.05, .25]]), c: lut([[-.55, .90], [0, 1], [.13, 1.05], [.4, .66], [.7, .32], [1.05, .13]]) };
const CAN = { a: lut([[-.55, .62], [0, .72], [.3, .86], [.62, 1], [.8, .92], [1.05, .62]]), b: lut([[-.55, .92], [0, 1], [.16, 1.05], [.45, .92], [.75, .62], [1.05, .30]]), c: lut([[-.55, .92], [0, 1], [.15, 1.06], [.42, .74], [.72, .42], [1.05, .20]]) };
// w,d=横・奥の半分の幅 h=見える部分の高さ cu=山[x,z,高さ,かたむき] rt=根[x,曲がり,横の半径,奥の半径,長さ]
export const SPEC = {
  I1: { P: INC, w: .262, d: .295, h: .86, n: 2.3, e: .055, rt: [[0, .02, .155, .27, 1.18]] }, I2: { P: INC, w: .292, d: .305, h: .89, n: 2.3, e: .055, rt: [[0, .03, .165, .28, 1.26]] },
  C: { P: CAN, w: .342, d: .375, h: 1.0, n: 2.3, e: .07, tip: .30, rt: [[0, .05, .21, .34, 1.45]] },
  P1: { P: PRE, w: .350, d: .375, h: .82, n: 2.3, e: .10, cu: [[0, .10, .83, .80], [-.03, -.20, .56, .55]], rt: [[0, .05, .20, .33, 1.30]] },
  P2: { P: PRE, w: .360, d: .405, h: .78, n: 2.4, e: .11, cu: [[-.01, .165, .79, .82], [-.11, -.17, .70, .75], [.13, -.16, .66, .75]], rt: [[0, .06, .21, .34, 1.30]] },
  M1: { P: MOL, w: .56, d: .525, h: .76, n: 2.7, e: .15, cu: [[-.27, .225, .77, .74], [.06, .245, .76, .76], [.335, .14, .69, .72], [-.25, -.225, .79, .76], [.20, -.235, .77, .74]], bg: [[-.105, 1], [.215, .7]], lg: -.03, rt: [[-.255, -.09, .185, .40, 1.32], [.245, .10, .175, .36, 1.26]] },
  M2: { P: MOL, w: .525, d: .505, h: .71, n: 2.7, e: .14, cu: [[-.235, .22, .73, .76], [.225, .215, .71, .76], [-.225, -.22, .74, .76], [.215, -.22, .72, .76]], bg: [[0, 1]], lg: 0, rt: [[-.215, -.02, .175, .38, 1.22], [.20, .10, .165, .34, 1.16]] },
  uI1: { P: INC, w: .425, d: .350, h: 1.02, n: 2.4, e: .06, rt: [[0, .02, .24, .27, 1.2]] }, uI2: { P: INC, w: .335, d: .315, h: .92, n: 2.3, e: .055, rt: [[0, .03, .19, .26, 1.2]] },
  uC: { P: CAN, w: .385, d: .400, h: 1.02, n: 2.3, e: .07, tip: .30, rt: [[0, .05, .23, .34, 1.6]] },
  uP1: { P: PRE, w: .355, d: .445, h: .82, n: 2.4, e: .10, cu: [[0, .22, .83, .80], [-.04, -.21, .74, .78]], rt: [[0, .05, .20, .36, 1.3]] }, uP2: { P: PRE, w: .345, d: .445, h: .78, n: 2.4, e: .10, cu: [[0, .21, .78, .80], [-.03, -.21, .74, .78]], rt: [[0, .05, .20, .36, 1.3]] },
  uM1: { P: MOL, w: .525, d: .555, h: .74, n: 2.8, e: .15, cu: [[-.22, .27, .75, .74], [.22, .26, .73, .76], [-.17, -.22, .78, .70], [.26, -.29, .68, .78]], bg: [[0, 1]], lg: .10, rt: [[0, 0, .3, .4, 1.2]] }, uM2: { P: MOL, w: .495, d: .545, h: .69, n: 2.8, e: .14, cu: [[-.20, .26, .71, .76], [.20, .24, .69, .76], [-.14, -.22, .73, .72], [.24, -.27, .62, .80]], bg: [[0, 1]], lg: .10, rt: [[0, 0, .3, .4, 1.1]] },
};
for (const k in SPEC) { const S = SPEC[k]; S.id = k; S.mol = !!S.cu && S.cu.length > 3; }
// かむ面の高さ
export function top(S, x, z, k = .028) {
  if (!S.cu) return S.tip ? S.h - S.tip * (sqrt(x * x / (S.w * S.w) + .018) - .134) * .92 : S.h - .022 * x * x / (S.w * S.w) - .010 * (x / S.w) - .006 * cos(x / S.w * 7);
  const q = S.mol ? 1 : .8; const X = x + .014 * sin(z * 21 + 1.3) * q + .006 * sin(z * 47), Z = z + .014 * sin(x * 18 + 2.1) * q + .006 * sin(x * 43 + 1); let H = -9; const ro = .085;
  for (let i = 0; i < S.cu.length; i++) { const c = S.cu[i], dx = X - c[0], dz = Z - c[1], L = sqrt(c[0] * c[0] + c[1] * c[1]) + 1e-6, ux = -c[0] / L, uz = -c[1] / L, al = dx * ux + dz * uz, pe = dx * uz - dz * ux, aa = al > 0 ? al * .86 : al * 1.12, pp = pe * (1.06 + .25 * smooth(0, .22, al)), hc = c[2] - c[3] * (sqrt(aa * aa + pp * pp + ro * ro) - ro); H = i ? smax(H, hc, k) : hc; }
  if (S.mol) { const mr = .535 * S.h / .76 + .03 - 1.0 * abs(abs(x) - S.w * .80) - .32 * z * z * 4; H = smax(H, mr, .05); H -= .040 * exp(-(x * x + z * z) / .018) + .018 * exp(-((abs(x) - .30) ** 2 + z * z) / .006); } else { const mr = S.h * .62 - 1.1 * abs(abs(x) - S.w * .66) - 1.4 * z * z; H = smax(H, mr, .05); }
  return H;
}
// 横の広がり（マイナス＝内がわ）。off で内へずらす
export function side(S, x, z, y, off = 0) { const t = y / S.h, P = S.P; let a = S.w * P.a(t) - off, b = S.d * (z > 0 ? P.b(t) : P.c(t)) - off; if (S.bg && t > .2) { const u = smooth(.25, .85, t); if (z > 0) for (const g of S.bg) b *= 1 - .085 * g[1] * u * exp(-(((x - g[0]) / .055) ** 2)); else b *= 1 - .06 * u * exp(-(((x - S.lg) / .06) ** 2)); } const r = sqrt(x * x + z * z); if (r < 1e-5) return -min(a, b); const g = pow(pow(abs(x) / a, S.n) + pow(abs(z) / b, S.n), 1 / S.n); return r - r / g; }
const BOT = S => S.mol ? .40 : .22;
export const crownF = (S, x, y, z) => smax(smax(y - top(S, x, z), side(S, x, z, y), S.cu ? .085 : .028), -y - BOT(S), .10);
// 象牙質（エナメル質の内がわ）
export const denF = (S, x, y, z) => { const t = clamp(y / S.h), e = S.e * smooth(-.02, .55, t), H = top(S, x * 1.05, z * 1.05, .12) - S.e * (S.cu ? 1.12 : 1.5); return smax(smax(y - H, side(S, x, z, y, e + .002), .12), -y - BOT(S), .10); };
const rootAt = (R, y) => { const L = R[4], u = clamp(-y / L), k = pow(max(0, 1 - pow(u, 2.3)), .55); return [R[0] + R[1] * u * u * 1.6, R[2] * k, R[3] * k]; };
export const rootF = (S, x, y, z) => { let d = 9; for (const R of S.rt) { if (y < -R[4]) { d = min(d, Math.hypot(x - R[0] - R[1] * 1.6, y + R[4], z * .6)); continue; } if (y > .1) { d = min(d, .2 + y); continue; } const [c, a, b] = rootAt(R, y), X = x - c, r = sqrt(X * X + z * z), g = sqrt((X / a) ** 2 + (z / b) ** 2); d = min(d, r < 1e-5 ? -min(a, b) : r - r / g); } return d; };
export const outF = (S, x, y, z) => smin(crownF(S, x, y, z), rootF(S, x, y, z), S.mol ? .05 : .02);
// 歯髄（神経と血管の部屋）
const cap = (x, y, z, a, b, r0, r1, sz = 1) => { const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], t = clamp(((x - a[0]) * dx + (y - a[1]) * dy + (z - a[2]) * dz) / (dx * dx + dy * dy + dz * dz)); return Math.hypot(x - a[0] - dx * t, y - a[1] - dy * t, (z - a[2] - dz * t) * sz) - lerp(r0, r1, t); };
export function pulpF(S, x, y, z) {
  let d; if (S.mol) { const q = Math.hypot(x / .27, (y + .03) / .125, z / .20); d = (q - 1) * .125; for (const c of S.cu) d = smin(d, cap(x, y, z, [c[0] * .62, 0, c[1] * .55], [c[0] * .82, c[2] * .40, c[1] * .72], .06, .012), .07); for (const R of S.rt) { const L = R[4]; let y0 = -.05; for (let i = 0; i < 4; i++) { const u0 = .06 + i * .235, u1 = u0 + .235, f = u => [R[0] * .86 + R[1] * u * u * 1.6, -u * L, 0]; d = smin(d, cap(x, y, z, f(u0), f(u1), lerp(.056, .016, i / 4), lerp(.056, .016, (i + 1) / 4), .5), i ? .012 : .05); } } }
  else { const R = S.rt[0], L = R[4]; d = cap(x, y, z, [0, S.h * (S.cu ? .42 : .55), 0], [0, -.05, 0], .012, S.cu ? .085 : .06, .7); for (let i = 0; i < 4; i++) { const u0 = .03 + i * .24, u1 = u0 + .24, f = u => [R[1] * u * u * 1.6, -u * L, 0]; d = smin(d, cap(x, y, z, f(u0), f(u1), lerp(.075, .015, i / 4), lerp(.075, .015, (i + 1) / 4), .5), .03); } }
  return d;
}
// ── 歯の形（中心から外へ線をのばして表面をさがす）
export function crownGeo(S, nu, nv, dense = 0) {
  const P = [], A = [], I = [], cy = S.h * (S.cu ? .36 : .42), ring = [0]; for (let j = 1; j <= nv; j++) { const s = j / nv; ring.push(PI * (dense ? s < .62 ? .36 * s / .62 : .36 + .64 * (s - .62) / .38 : S.cu ? (.85 * s + .15 * s * s) : s * (.75 + .25 * s))); }
  const ext = (dx, dy, dz) => { let a = 0, b = 1.25; for (let k = 0; k < 13; k++) { const m = (a + b) / 2; crownF(S, dx * m, cy + dy * m, dz * m) < 0 ? a = m : b = m; } return (a + b) / 2; };
  const put = (dx, dy, dz) => { const r = ext(dx, dy, dz), x = dx * r, y = cy + dy * r, z = dz * r; P.push(x, y, z); let g = 0; if (S.cu && dy > .1) { const e = .055, h = top(S, x, z); g = clamp((top(S, x + e, z) + top(S, x - e, z) + top(S, x, z + e) + top(S, x, z - e) - 4 * h) / .075); } A.push(clamp(y / S.h, -1, 1.1), g, S.cu ? smooth(.80, 1.0, y / S.h) * .5 : smooth(.60, 1, y / S.h)); };
  put(0, 1, 0); for (let j = 1; j < nv; j++) { const f = ring[j], sf = sin(f), cf = cos(f); for (let i = 0; i < nu; i++) { const a = i / nu * PI * 2; put(sf * cos(a), cf, sf * sin(a)); } } put(0, -1, 0);
  for (let i = 0; i < nu; i++) I.push(0, 1 + (i + 1) % nu, 1 + i); for (let j = 0; j < nv - 2; j++) for (let i = 0; i < nu; i++) { const a = 1 + j * nu + i, b = 1 + j * nu + (i + 1) % nu; I.push(a, b, a + nu, b, b + nu, a + nu); } const e = P.length / 3 - 1, q = 1 + (nv - 2) * nu; for (let i = 0; i < nu; i++) I.push(q + i, q + (i + 1) % nu, e);
  return fin(P, A, I);
}
export function rootGeo(S, nu = 28, nv = 26) { const P = [], A = [], I = []; for (const R of S.rt) { const o = P.length / 3; for (let j = 0; j <= nv; j++) { const y = -.02 - (R[4] - .021) * pow(j / nv, .8), [c, a, b] = rootAt(R, y); for (let i = 0; i < nu; i++) { const t = i / nu * PI * 2; P.push(c + a * cos(t), y, b * sin(t)); A.push(-j / nv - .01, 0, 0); } } for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = o + j * nu + i, b = o + j * nu + (i + 1) % nu; I.push(a, b, a + nu, b, b + nu, a + nu); } } return fin(P, A, I); }
const fin = (P, A, I) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aT', new THREE.Float32BufferAttribute(A, 3)); g.setIndex(I); g.computeVertexNormals(); return g; };
// 何本もの歯を1つの形に（[形, 行列, 鏡, 色のちがい]）
export function joinTeeth(L) { const P = [], N = [], A = [], T = [], I = [], v = new THREE.Vector3(), nm = new THREE.Matrix3(); for (const [g, m, mx, tint] of L) { const o = P.length / 3, p = g.attributes.position, n = g.attributes.normal, a = g.attributes.aT, ix = g.index.array; nm.getNormalMatrix(m); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); v.x *= mx; v.applyMatrix4(m); P.push(v.x, v.y, v.z); v.fromBufferAttribute(n, i); v.x *= mx; v.applyMatrix3(nm).normalize(); N.push(v.x, v.y, v.z); A.push(a.getX(i), a.getY(i), a.getZ(i)); T.push(tint); } for (let i = 0; i < ix.length; i += 3) mx > 0 ? I.push(o + ix[i], o + ix[i + 1], o + ix[i + 2]) : I.push(o + ix[i], o + ix[i + 2], o + ix[i + 1]); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('aT', new THREE.Float32BufferAttribute(A, 3)); g.setAttribute('aI', new THREE.Float32BufferAttribute(T, 1)); g.setIndex(I); return g; }

// ── 歯ならび
export function archLine() { const a = 2.62, dp = 4.75, N = 1600, X = [], Z = [], S = [0]; for (let i = 0; i <= N; i++) { const u = i / N * 2 - 1, t = u * 1.5; const x = a * sin(t) / sin(1.5), z = -dp * pow(abs(sin(t * .5) / sin(.75)), 2.05); X.push(x); Z.push(z); if (i) S.push(S[i - 1] + Math.hypot(x - X[i - 1], z - Z[i - 1])); } const T = S[N]; const at = s => { const q = clamp((s + T / 2) / T) * T; let lo = 0, hi = N; while (hi - lo > 1) { const m = (lo + hi) >> 1; S[m] <= q ? lo = m : hi = m; } const f = (q - S[lo]) / (S[hi] - S[lo]), i0 = max(0, lo - 12), i1 = min(N, hi + 12), dx = X[i1] - X[i0], dz = Z[i1] - Z[i0], l = Math.hypot(dx, dz); return { x: lerp(X[lo], X[hi], f), z: lerp(Z[lo], Z[hi], f), tx: dx / l, tz: dz / l }; }; return { at, len: T }; }
const ORD = ['I1', 'I2', 'C', 'P1', 'P2', 'M1', 'M2'];
export function archPlace(line, u = '') { const L = [], R = rng(11); for (const sd of [-1, 1]) { let s = 0; for (const id of ORD) { const S = SPEC[u + id]; s += S.w * (u ? .955 : .985); const q = line.at(sd * s); const j = S.cu ? .4 : 1; L.push({ S, id, sd, s: sd * s, x: q.x, z: q.z, y: { I1: .02, I2: .0, C: .03, P1: -.01, P2: 0, M1: 0, M2: .02 }[id] + (R() - .5) * .02, tx: q.tx, tz: q.tz, rot: (R() - .5) * .10 * j, lean: (R() - .5) * .05 * j + (S.cu ? 0 : -.06), mx: sd, tint: R() }); s += S.w * (u ? .955 : .985); } } return L; }
export const placeM = p => { const m = new THREE.Matrix4().makeBasis(new THREE.Vector3(p.tx, 0, p.tz), new THREE.Vector3(0, 1, 0), new THREE.Vector3(-p.tz, 0, p.tx)); m.multiply(new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(p.lean || 0, p.rot || 0, 0))); m.setPosition(p.x, p.y || 0, p.z); return m; };
// 歯ぐきの形：歯のえり＋土手
export function gumF(pl, lo, X, Y, Z, ridge) {
  let d = 9; for (const p of pl) { const dx = X - p.x, dz = Z - p.z, c = cos(p.rot || 0), s = sin(p.rot || 0); let lx = dx * p.tx + dz * p.tz, lz = -dx * p.tz + dz * p.tx; const qx = lx * c - lz * s, qz = lx * s + lz * c; lx = qx * p.mx; lz = qz; const S = p.S, y = Y - (p.y || 0), r = sqrt(lx * lx + lz * lz) + 1e-6, cc = abs(lx) / r, m = S.cu ? .015 + .20 * cc * cc * cc * cc : -.005 + .33 * cc * cc * cc * cc, g = .040 + .13 * smooth(.02, -.55, y - m) + .02 * smooth(.0, -.1, y - m), yy = clamp(y, -.35, .10), k = smax(smax(side(S, lx, lz, yy) - g, y - m, .055), lo - y, .5); d = min(d, d) === 9 ? k : smin(d, k, .09); }
  return smin(d, ridge, .28);
}
const near = (pl, s) => pl.filter(p => abs(p.s - s) < p.S.w + .42);
export function gumGeo({ pl, at, s0, s1, ns, nf, half = 0, R = [.60, .82, -.98], ends = true }) {
  const P = [], A = [], I = [], full = !half, nc = full ? nf : nf + 1, ay = -.62;
  for (let i = 0; i <= ns; i++) { const s = lerp(s0, s1, i / ns), q = at(s), nx = -q.tz, nzz = q.tx, N = near(pl, s), e = ends ? pow(max(0, 1 - pow(clamp(1 - min(s - s0, s1 - s) / .62), 2.4)), .5) : 1, W = R[0] * (1 - .16 * smooth(1.8, 0, abs(s)) * (ends ? 1 : 0)) * max(e, .02), Hh = R[1] * max(e, .02), yc = lerp(ay, R[2], e);
    for (let j = 0; j < nc; j++) { const f = half ? PI * j / nf : j / nf * PI * 2, sf = half ? -sin(f) : sin(f), cf = cos(f); const F = r => { const n = sf * r, y = ay + cf * r, rd = (sqrt((n / W) ** 2 + ((y - yc) / Hh) ** 2) - 1) * min(W, Hh); return gumF(N, R[3] ?? -1.15, q.x + nx * n, y, q.z + nzz * n, rd); }; let a = 0, b = half ? 2.4 : 1.7; for (let k = 0; k < 13; k++) { const m = (a + b) / 2; F(m) < 0 ? a = m : b = m; } const r = (a + b) / 2, n = sf * r, y = ay + cf * r, X = q.x + nx * n, Z = q.z + nzz * n; let dt = 9; for (const p of N) { const dx = X - p.x, dz = Z - p.z; const lx = (dx * p.tx + dz * p.tz) * p.mx, lz = -dx * p.tz + dz * p.tx; dt = min(dt, side(p.S, lx, lz, .02)); } P.push(X, y, Z); A.push(dt, y, s); } }
  for (let i = 0; i < ns; i++) for (let j = 0; j < (full ? nc : nf); j++) { const a = i * nc + j, b = i * nc + (j + 1) % nc; full ? I.push(a, b, a + nc, b, b + nc, a + nc) : I.push(a, a + nc, b, b, a + nc, b + nc); }
  return fin(P, A, I);
}
