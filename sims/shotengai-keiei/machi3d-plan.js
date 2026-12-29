// まちの3D：街の設計図（道・区画・大きな店の場所・さいふの道順）。1目もり＝およそ5m（建物は、模型らしく少し大きめ）
import { rng, clamp, lerp } from './hito3d-geo.js';
const { abs, min, max, hypot, floor, ceil, round, cos, sin, PI } = Math;
export const BX = { x0: -33, x1: 33, z0: -25, z1: 24 }, LW = 1.12, PZ = .8, ST = .72, DP = 2.1, AX = PZ + 10 * LW;
// 店の場所 0〜39（側*20+x。側0＝北・側1＝南。x は駅側から）
export const lotX = i => (i % 20) < 10 ? -PZ - (9.5 - i % 20) * LW : PZ + (i % 20 - 9.5) * LW, lotZ = i => i < 20 ? -(ST + DP / 2) : ST + DP / 2;
export const RIV = { x0: -32.3, x1: -28.3 }, RAIL = { x0: -23.35, x1: -20.65, a: -22.55, b: -21.45 };
// 道 [たて1／横0, 場所, はし, はし, はば]
export const ROADS = [[1, -26, -25, 24, 1], [1, -13.6, -25, 24, 1.7], [1, -6.8, -18.4, -4.1, .9], [1, -6.8, 4.1, 17.7, .9], [1, 0, -25, -3.2, 1.1], [1, 0, 3.2, 24, 1.1], [1, 6.8, -18.4, -4.1, .9], [1, 6.8, 4.1, 17.7, .9], [1, 13.6, -25, 24, 1.7], [1, 19.6, -25, 24, 2.6],
  [0, -18.4, -33, 33, 1.7], [0, -11.4, -33, 33, 1], [0, -4.1, -14, 18.4, .8], [0, 4.1, -14, 33, .8], [0, 11.2, -33, 33, 1], [0, 17.7, -33, 33, 1.7]];
const CX = { B: [-25.45, -23.5], C: [-20.45, -14.5], D: [-12.7, -7.3], E: [-6.3, -.6], F: [.6, 6.3], G: [7.3, 12.7], H: [14.5, 18.25], K: [20.95, 33], DE: [-12.7, -.6], FG: [.6, 12.7] }, RZ = { 1: [-25, -19.3], 2: [-17.5, -11.95], 3: [-10.85, -4.55], 4: [4.55, 10.65], 5: [11.75, 16.8], 6: [18.6, 24], A: [-3.65, 3.65] };
const bl = (c, r, z = RZ[r]) => ({ n: c + r, x0: CX[c][0], x1: CX[c][1], z0: z[0], z1: z[1] });
export const BLK = [...['B', 'C', 'H', 'K'].flatMap(c => [1, 2, 3, 4, 5, 6].map(r => bl(c, r))), ...['D', 'E', 'F', 'G'].flatMap(c => [2, 3, 4, 5].map(r => bl(c, r))), bl('DE', 1), bl('FG', 1), bl('DE', 6), bl('FG', 6), bl('B', 'A'), bl('C', 'A'), bl('H', 'A')].filter(b => b.n !== 'K3').concat({ n: 'K3', x0: 20.95, x1: 33, z0: -10.85, z1: 3.6 });
export const B = Object.fromEntries(BLK.map(b => [b.n, b]));
// きまった建物（学校・病院・寺・公園・市役所・駅・配送センター）
export const MARK = loc => ({ eki: 'CA', gakko: 'C5', byoin: 'G2', koen: 'E5', haiso: 'K6', shiyaku: loc === 'mon' ? 'D2' : 'HA', tera: loc === 'mon' ? 'HA' : 'D2' });
// 大きな店の場所。c=広さの組 door=道に出る所
const sub = (b, x0, x1, z0 = B[b].z0, z1 = B[b].z1) => ({ x0, x1, z0, z1 });
const S = (c, r, dx, dz, f = 0) => ({ c, ...r, door: [dx, dz], f }); // f=1 店の正面が左（バイパス側）
export const SITE = [
  S('M', B.K3, 19.6, 0), S('M', B.K5, 27, 17.7), S('M', B.FG1, 6.6, -18.4), S('M', B.DE1, -6.6, -18.4), S('M', B.FG6, 6.6, 17.7), S('M', B.DE6, -6.6, 17.7), S('M', B.K2, 27, -11.4),
  S('S', B.E2, -3.4, -11.4), S('S', B.F4, 3.4, 11.2), S('S', sub('K4', 20.95, 26.8), 23.8, 11.2), S('S', sub('K2', 20.95, 26.8), 23.8, -11.4), S('S', B.C2, -17.4, -11.4), S('S', B.C4, -17.4, 11.2), S('S', B.G5, 10, 17.7), S('S', B.D5, -10, 17.7), S('S', sub('K1', 20.95, 26.8), 23.8, -18.4), S('S', B.F3, 3.4, -4.1),
  S('D', sub('H4', 14.5, 18.25), 16.4, 11.2), S('D', sub('H2', 14.5, 18.25), 16.4, -11.4), S('D', sub('H5', 14.5, 18.25), 16.4, 17.7), S('D', sub('H3', 14.5, 18.25, -10.85, -5.4), 16.4, -4.1), S('D', sub('K1', 20.95, 24.9), 22.9, -18.4), S('D', sub('K4', 27.2, 31.2), 29.2, 11.2), S('D', sub('C6', -18.6, -14.5), -16.5, 17.7 + .01), S('D', sub('C1', -18.6, -14.5), -16.5, -18.4), S('D', sub('H1', 14.5, 18.25), 16.4, -18.4), S('D', sub('D4', -12.7, -8.8), -10.7, 11.2), S('D', sub('K1', 28.6, 32.8), 30.7, -18.4), S('D', sub('H6', 14.5, 18.25), 16.4, 17.7),
  S('C', sub('D3', -12.7, -10, -7.4, -4.55), -13.6, -6), S('C', sub('G4', 10, 12.7, 7.8, 10.65), 13.6, 9.2), S('C', sub('F3', .6, 3.3, -7.4, -4.55), 0, -6), S('C', sub('E4', -3.3, -.6, 7.8, 10.65), 0, 9.2), S('C', sub('C3', -17.2, -14.5, -7.4, -4.55), -13.6, -6), S('C', sub('G3', 10, 12.7, -10.85 + 3.4, -4.55), 13.6, -6), S('C', sub('D6', -12.7, -10, 21.1, 24), -13.6, 22.5), S('C', sub('F5', .6, 3.3, 13.9, 16.8), 0, 15.3), S('C', sub('D1', -12.7, -10, -22.2, -19.3), -13.6, -20.7), S('C', sub('G6', 10, 12.7, 18.6, 21.5), 13.6, 20),
  S('T', sub('K1', 21.4, 32.6), 27, -18.4), S('T', B.DE6, -6.6, 17.7), S('T', B.K4, 27, 11.2), S('T', B.DE1, -6.6, -18.4), S('T', B.C6, -17.4, 17.7), S('T', B.FG6, 6.6, 17.7)].map((s, i) => ({ ...s, i }));
const CLS = { mall: 'M', sup: 'S', drug: 'D', road: 'D', conbi: 'C', tonari: 'T' }, hit = (a, b) => a.x0 < b.x1 - .1 && a.x1 > b.x0 + .1 && a.z0 < b.z1 - .1 && a.z1 > b.z0 + .1;
// 相手の店を、角度と遠さに近い場所へ。いちど決めた場所は動かさない
export function assign(rv, keep, loc) {
  const mk = MARK(loc), fix = Object.values(mk).map(n => B[n]), used = [], out = new Map(); for (const r of rv) { const s = keep.get(r.id); if (s && s.c === CLS[r.kind]) { out.set(r.id, s); used.push(s); } }
  const ord = { mall: 0, tonari: 1, sup: 2, drug: 3, road: 4, conbi: 5 }; for (const r of [...rv].sort((a, b) => ord[a.kind] - ord[b.kind])) { if (out.has(r.id)) continue; const x = cos(r.ang) * r.d * 30, z = sin(r.ang) * r.d * 22, k = CLS[r.kind]; let best = null, bd = 1e9; for (const c of k === 'M' ? ['M', 'S'] : k === 'S' ? ['S', 'D'] : k === 'D' ? ['D', 'S', 'C'] : k === 'T' ? ['T', 'S'] : ['C', 'D']) { for (const s of SITE) { if (s.c !== c || used.some(u => hit(u, s)) || fix.some(f => hit(f, s))) continue; const d = hypot((s.x0 + s.x1) / 2 - x, (s.z0 + s.z1) / 2 - z) + (c === 'M' && s.z1 - s.z0 < 9 ? 90 : 0); if (d < bd) { bd = d; best = s; } } if (best) break; } if (best) { used.push(best); out.set(r.id, { ...best, c: k }); } }
  return out;
}
// ---- 道の網と、いちばん近い道
export class Net {
  constructor(pts) { // pts=[[x,z],…] 道につなぐ所（家・店の入口）
    const N = this.N = [], E = this.E = [], on = ROADS.map(() => []), add = (x, z) => { N.push([x, z]); E.push([]); return N.length - 1; };
    for (let i = 0; i < ROADS.length; i++) for (let j = 0; j < ROADS.length; j++) { const a = ROADS[i], b = ROADS[j]; if (!a[0] || b[0]) continue; if (a[1] > b[2] - .1 && a[1] < b[3] + .1 && b[1] > a[2] - .1 && b[1] < a[3] + .1) { const n = add(a[1], b[1]); on[i].push([b[1], n]); on[j].push([a[1], n]); } }
    this.at = pts.map(([x, z]) => { let bi = 0, bd = 1e9, bt = 0; ROADS.forEach((r, i) => { const t = clamp(r[0] ? z : x, r[2], r[3]), d = abs((r[0] ? x : z) - r[1]) + abs((r[0] ? z : x) - t) * 1.5; if (d < bd) { bd = d; bi = i; bt = t; } }); const r = ROADS[bi], n = add(r[0] ? r[1] : bt, r[0] ? bt : r[1]); on[bi].push([bt, n]); return n; });
    on.forEach((L, i) => { L.sort((a, b) => a[0] - b[0]); const f = ROADS[i][4] > 1.5 ? .8 : 1; for (let k = 1; k < L.length; k++) { const d = (L[k][0] - L[k - 1][0]) * f + .001; E[L[k][1]].push([L[k - 1][1], d]); E[L[k - 1][1]].push([L[k][1], d]); } });
  }
  // 行き先 to（いくつでも）までの近道の木
  tree(to) { const n = this.N.length, D = new Float32Array(n).fill(1e9), P = new Int32Array(n).fill(-1), done = new Uint8Array(n); for (const t of to) D[t] = 0; for (; ;) { let b = -1, bd = 1e9; for (let i = 0; i < n; i++) if (!done[i] && D[i] < bd) { bd = D[i]; b = i; } if (b < 0) break; done[b] = 1; for (const [m, d] of this.E[b]) if (bd + d < D[m]) { D[m] = bd + d; P[m] = b; } } return { D, P }; }
  way(T, a) { const o = []; let i = a, k = 0; while (i >= 0 && k++ < 80) { o.push(this.N[i]); i = T.P[i]; } return o; }
}
// 折れ線を、角を丸めて、同じ長さおきの n 点に
export function even(L, n) {
  for (let k = 0; k < 2; k++) { const o = [L[0]]; for (let i = 0; i < L.length - 1; i++) { const a = L[i], b = L[i + 1], l = hypot(b[0] - a[0], b[2] - a[2]) || 1e-6, c = min(.28, .55 / l); o.push([lerp(a[0], b[0], c), lerp(a[1], b[1], c), lerp(a[2], b[2], c)], [lerp(b[0], a[0], c), lerp(b[1], a[1], c), lerp(b[2], a[2], c)]); } o.push(L[L.length - 1]); L = o; }
  const S = [0]; for (let i = 1; i < L.length; i++) S.push(S[i - 1] + hypot(L[i][0] - L[i - 1][0], L[i][1] - L[i - 1][1], L[i][2] - L[i - 1][2])); const T = S[S.length - 1] || 1, o = []; let j = 0; for (let i = 0; i < n; i++) { const s = T * i / (n - 1); while (j < L.length - 2 && S[j + 1] < s) j++; const f = clamp((s - S[j]) / (S[j + 1] - S[j] || 1)); o.push([lerp(L[j][0], L[j + 1][0], f), lerp(L[j][1], L[j + 1][1], f), lerp(L[j][2], L[j + 1][2], f)]); } o.len = T; return o;
}
// 家の場所を、区画に2〜3列でならべる
export function homes(seed, loc) {
  const R = rng(seed * 7 + 3), mk = new Set(Object.values(MARK(loc))), out = []; for (const b of BLK) {
    if (mk.has(b.n) || b.n === 'BA') continue; const W = b.x1 - b.x0, D = b.z1 - b.z0, nx = max(1, round(W / 1.46)), nz = max(1, round(D / 1.78)), dx = W / nx, dz = D / nz;
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const x = b.x0 + (i + .5) * dx, z = b.z0 + (j + .5) * dz, f = nz === 1 ? (R() < .5 ? 0 : 2) : j === 0 ? 2 : j === nz - 1 ? 0 : R() < .6 ? 0 : 2; out.push({ x, z, w: dx, d: dz, f, b: b.n, r: R(), q: R(), e: i === 0 || i === nx - 1, c: hypot(x * .9, z * 1.2) }); }
  } return out;
}
