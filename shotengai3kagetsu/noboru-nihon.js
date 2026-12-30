// のぼる（noboru.js）の部品：日本。陸の絵（点の集まりから作った下絵）と、商店街の灯り（1つ＝1か所。市区町村ごとの本当の数を、その街のまわりに散らす＝場所はめやす）
import { THREE, clamp } from '/sims/shotengai-keiei/hito3d-geo.js';
import { LAND, LAND_OKI, ISLE, ISLE_OKI, YAMA } from './noboru-riku.js';
import { HN, RE, RAD, LEN, h1, scat, toori, cityR } from './noboru-num.js';
import { quadGeo } from './noboru-machi.js';
const { sin, cos, sqrt, PI, max, min, floor, atan2, hypot } = Math;
export const LB = [120, 152, 22.5, 47.5], OKI = [4.7, 14.0];   // 絵のはんい[経度0,経度1,緯度0,緯度1]、沖縄県を枠へ寄せる動き[緯度,経度]
export const WAKU = [28.35, 137.55, 32.05, 143.10];   // 枠[緯度0,経度0,緯度1,経度1]
const pos = s => s.split(' ').map(q => q.split(',').map(Number)), unit = (la, lo) => [cos(la * RAD) * cos(lo * RAD), cos(la * RAD) * sin(lo * RAD), sin(la * RAD)];
// 手もとの座標（原点＝その街）→ 地球の座標。列＝ x, 上, z
export const waku3 = (la, lo) => { const U = unit(la, lo), E = [-sin(lo * RAD), cos(lo * RAD), 0], N = [-sin(la * RAD) * cos(lo * RAD), -sin(la * RAD) * sin(lo * RAD), cos(la * RAD)], c = cos(HN), s = sin(HN); return { U, E, N, X: E.map((v, i) => v * c + N[i] * s), Z: E.map((v, i) => v * s - N[i] * c) }; };

// 陸の絵：r 陸 g 灯りのにじみ b 山の高さ（1枚目）、r 陸の広いぼかし g 灯りの広いぼかし（2枚目）
export function* riku(C, S = 2048) {
  const c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d', { alpha: false, willReadFrequently: true }), kx = S / (LB[1] - LB[0]), ky = S / (LB[3] - LB[2]), X = lo => (lo - LB[0]) * kx, Y = la => (LB[3] - la) * ky, km = 1 / 111.2 * ky, poly = (s, d = [0, 0]) => { g.beginPath(); pos(s).forEach(([a, o], i) => g[i ? 'lineTo' : 'moveTo'](X(o + d[1]), Y(a + d[0]))); g.closePath(); g.fill(); g.stroke(); }, el = (la, lo, r) => { g.beginPath(); g.ellipse(X(lo), Y(la), r / 111.2 / cos(la * RAD) * kx, r * km, 0, 0, 7); g.fill(); };
  g.fillStyle = '#000'; g.fillRect(0, 0, S, S); g.fillStyle = g.strokeStyle = '#f00'; g.lineJoin = 'round'; g.lineWidth = 3 * km; for (const s of LAND) poly(s); for (const s of LAND_OKI) poly(s, OKI); for (const [a, o, r] of ISLE) el(a, o, max(3.4, r)); for (const [a, o, r] of ISLE_OKI) el(a + OKI[0], o + OKI[1], max(3.4, r)); yield; for (const q of C) if (q.on) el(q.la, q.lo, q.oki ? 3 : clamp(sqrt(q.ha * .01 / PI) * .62, 2.6, 9)); yield;
  let my = 0; g.globalCompositeOperation = 'lighter'; g.lineCap = 'round'; for (const [s, h, w] of YAMA) { const P = pos(s); for (let k = 0; k < 6; k++) { g.strokeStyle = `rgb(0,0,${floor(min(37, h) / 37 * 34)})`; g.lineWidth = w * km * (2.7 - k * .46); g.beginPath(); P.forEach(([a, o], i) => g[i ? 'lineTo' : 'moveTo'](X(o), Y(a))); if (P.length < 2) g.lineTo(X(P[0][1]) + .1, Y(P[0][0])); g.stroke(); } if (++my % 8 === 0) yield; } yield;
  let n = 0; for (const q of C) { if (!q.n) continue; const r = (9 + 2.1 * sqrt(q.n)) * km * 1.5, a = min(255, 26 + 17 * sqrt(q.n)), G = g.createRadialGradient(X(q.lo), Y(q.la), 0, X(q.lo), Y(q.la), r); G.addColorStop(0, `rgb(0,${floor(a)},0)`); G.addColorStop(.35, `rgb(0,${floor(a * .36)},0)`); G.addColorStop(1, 'rgb(0,0,0)'); g.fillStyle = G; g.fillRect(X(q.lo) - r, Y(q.la) - r, r * 2, r * 2); if (++n % 90 === 0) yield; }
  const N = 256, d = document.createElement('canvas'); d.width = d.height = N; const f = d.getContext('2d', { alpha: false, willReadFrequently: true }); f.imageSmoothingQuality = 'high'; f.drawImage(c, 0, 0, N, N); const I = f.getImageData(0, 0, N, N), A = [0, 1].map(k => Float32Array.from({ length: N * N }, (_, i) => I.data[i * 4 + k])); yield;
  const blur = (a, s) => { const R = Math.ceil(s * 2.4), w = Array.from({ length: R + 1 }, (_, i) => Math.exp(-i * i / (2 * s * s))), W = w.reduce((p, q, i) => p + q * (i ? 2 : 1), 0), b = new Float32Array(N * N); for (const [dx, dy, P, Q] of [[1, 0, a, b], [0, 1, b, a]]) for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { let v = P[y * N + x] * w[0]; for (let i = 1; i <= R; i++) v += w[i] * (P[clamp(y + dy * i, 0, N - 1) * N + clamp(x + dx * i, 0, N - 1)] + P[clamp(y - dy * i, 0, N - 1) * N + clamp(x - dx * i, 0, N - 1)]); Q[y * N + x] = v / W; } return a; }; blur(A[0], 3.4); yield; blur(A[1], 2.1); yield;
  const o = new Uint8Array(N * N * 4); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const i = (y * N + x), j = ((N - 1 - y) * N + x) * 4; o[j] = A[0][i]; o[j + 1] = min(255, A[1][i] * 1.5); o[j + 3] = 255; } const w = new THREE.DataTexture(o, N, N, THREE.RGBAFormat); w.minFilter = w.magFilter = THREE.LinearFilter; w.needsUpdate = true;
  return [c, w];   // [陸の絵（canvas・上が北）, ぼかした絵]
}

export class Nihon {
  // cities・map（行の順が同じ）から、街の表を作る
  constructor(cities, map) {
    const K = cities.cols, ix = k => K.indexOf(k), a = ix('toori'), b = ix('area_ha'), c = ix('name'), pf = ix('pref'), pp = ix('pop25'), by = {}; this.by = by; this.C = cities.rows.map((r, i) => { const m = map[i] || [0, 0], code = String(r[0]), oki = code.length === 5 && code.startsWith('47'), q = { i, code, name: r[c], la: m[1] / 1000 + (oki ? OKI[0] : 0), lo: m[0] / 1000 + (oki ? OKI[1] : 0), n: max(0, r[a] | 0), ha: +r[b] || 900, pop: +r[pp] || 0, oki, on: m[0] > 0 && (m[1] > 28 || oki && m[0] < 129500) }; by[code] = by[+r[0]] = q; if (by[r[c]] === undefined) by[r[c]] = q; return q; });
    this.on = this.C.filter(q => q.on); this.tot = this.on.reduce((s, q) => s + q.n, 0); const N = this.tot, P = this.P = new Float64Array(N * 3), D = this.D = new Float32Array(N * 4); let k = 0;
    for (const q of this.on) { const w = waku3(q.la, q.lo); q.U = w.U; q.s = k; const R = clamp(sqrt(q.ha * 1e4 / PI) * .86, 2300, q.oki ? 7000 : 13500) * min(1, .45 + .55 * sqrt(q.n / 16)); scat(+q.code, q.n, R, (j, e, n) => { const v = k * 3; for (let i = 0; i < 3; i++) P[v + i] = (w.U[i] - 0) * RE + w.E[i] * e + w.N[i] * n; D[k * 4] = h1(k, 2) * 3.1; D[k * 4 + 1] = -LEN; D[k * 4 + 2] = h1(k, 5); D[k * 4 + 3] = h1(k * 1.37, 9); k++; }); }
    const g = this.g = quadGeo(), at = (nm, n) => { const t = new THREE.InstancedBufferAttribute(new Float32Array(N * n), n); t.setUsage(THREE.DynamicDrawUsage); g.setAttribute(nm, t); return t; }; this.aP = at('iP', 3); this.aQ = at('iQ', 3); this.aD = at('iD', 4); g.instanceCount = N;
  }
  // 街の灯りの広さ [にぎやかな広さm, はずれm, こさ]：まわり16kmの人口から（めやす）
  hiro(q) { let s = 0; for (const c of this.on) { const a = (c.la - q.la) * 111.2, b = (c.lo - q.lo) * 111.2 * cos(q.la * RAD), d = sqrt(a * a + b * b); if (d < 16) s += c.pop * (1 - d / 32); } const R = clamp(sqrt(s / 14500) * 1000, 850, 40000); return [R * .42, R * 1.28, 1]; }
  find(k) { return k && typeof k === 'object' ? this.by[k.code ?? k.name] : this.by[k]; }
  // 街を選ぶ：灯りの場所を、その街からの差で作り直す
  anchor(q) {
    const w = this.w = waku3(q.la, q.lo), O = w.U.map(v => v * RE), P = this.P, a = this.aP.array, b = this.aQ.array, d = this.aD.array, N = this.tot; this.q = q; d.set(this.D); b.fill(0); const { X, U, Z } = w; for (let k = 0; k < N; k++) { const v = k * 3, x = P[v] - O[0], y = P[v + 1] - O[1], z = P[v + 2] - O[2]; a[v] = x * X[0] + y * X[1] + z * X[2]; a[v + 1] = x * U[0] + y * U[1] + z * U[2]; a[v + 2] = x * Z[0] + y * Z[1] + z * Z[2]; }
    this.R = cityR(q.ha, max(q.n, 1)); this.T = toori(+q.code, q.n, this.R); this.T.forEach(([x, z, ro, L], j) => { const k = q.s + j, v = k * 3; b[v] = a[v] - x; b[v + 1] = a[v + 1] - 3; b[v + 2] = a[v + 2] - z; a[v] = x; a[v + 1] = 3; a[v + 2] = z; d[k * 4] = ro; d[k * 4 + 1] = L; }); this.aP.needsUpdate = this.aQ.needsUpdate = this.aD.needsUpdate = true; this.E = [...X, ...U, ...Z]; return this;
  }
  // 緯度・経度 → 手もとの座標
  loc(la, lo, h = 0) { const u = unit(la, lo), w = this.w, d = u.map((v, i) => v * (RE + h) - w.U[i] * RE), k = A => d[0] * A[0] + d[1] * A[1] + d[2] * A[2]; return [k(w.X), k(w.U), k(w.Z)]; }
  // その場所の「北・上・東」を、手もとの向きで
  dirs(la, lo) { const v = waku3(la, lo), w = this.w, k = d => [w.X, w.U, w.Z].map(A => d[0] * A[0] + d[1] * A[1] + d[2] * A[2]); return { n: k(v.N), u: k(v.U), e: k(v.E) }; }
}
