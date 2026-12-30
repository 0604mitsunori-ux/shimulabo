// 福引の形と絵：八角の抽選器・台・取っ手・受け皿・机・ちょうちん・鐘・福引券・紙吹雪のかご／字と印と紙の印刷（canvas）
import { THREE, Geo, rng } from '/sims/shotengai-keiei/hito3d-geo.js';
import { D } from './fukubiki-tama.js';
import { PSI } from './fukubiki-shiki.js';
const { sin, cos, tan, PI, max, min, hypot, atan2, abs } = Math, T8 = tan(PI / 8), C8 = cos(PI / 8);
const { A, ZH, HY, SP, TX, T0, T1, TW, F0, F1, H0, H1, SX, SW, SH, SZ, TWX, TZ0 } = D;
// 材質の番号（fukubiki-gl.js の t）
const KI = 1, FELT = 2, KANE = 3, NUNO = 4, MAKU = 5, KAMI = 6, FUDA = 7, CHO = 8, NURI = 0;
const WD = 0xc98a45, WL = 0xe2b273, WK = 0x9c5c2b, BR = 0xe9bd62, RED = 0xc9301f, BLK = 0x241a16;
// 角を落とした板：P＝左回りのへこみのない形、z0〜z1 に押し出す
function bslab(G, P, z0, z1, b, back = false) {
  const n = P.length, s = 1 / G.q.s, E = P.map((p, i) => { const q = P[(i + 1) % n], dx = q[0] - p[0], dy = q[1] - p[1], l = hypot(dx, dy) || 1; return [dy / l, -dx / l]; }), Q = P.map((p, i) => { const a = E[(i + n - 1) % n], c = E[i], k = b / max(.25, 1 + a[0] * c[0] + a[1] * c[1]); return [p[0] - (a[0] + c[0]) * k, p[1] - (a[1] + c[1]) * k]; });
  const f = (R, z, nz) => { const a = G.nv; for (const [x, y] of R) G.v(x, y, z, 0, 0, nz, x * s, -y * s); for (let i = 1; i < n - 1; i++) nz > 0 ? G.tri(a, a + i, a + i + 1) : G.tri(a, a + i + 1, a + i); }; f(Q, z1, 1); if (back) f(P, z0, -1);
  for (let i = 0; i < n; i++) { const j = (i + 1) % n, e = E[i], L = hypot(P[j][0] - P[i][0], P[j][1] - P[i][1]) * s, q = (a, za, c, zc, nx, ny, nz, va, vc) => { const o = G.nv; G.v(a[i][0], a[i][1], za, nx, ny, nz, 0, va * s); G.v(a[j][0], a[j][1], za, nx, ny, nz, L, va * s); G.v(c[j][0], c[j][1], zc, nx, ny, nz, L, vc * s); G.v(c[i][0], c[i][1], zc, nx, ny, nz, 0, vc * s); G.tri(o, o + 1, o + 2); G.tri(o, o + 2, o + 3); }; q(P, z0, P, z1 - b, e[0], e[1], 0, z0, z1 - b); q(P, z1 - b, Q, z1, e[0] * .7, e[1] * .7, .7, z1 - b, z1); }
}
// a から b への角材（はば w・厚み d）
function bar(G, a, b, w, d, bv = .01) { const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], l = hypot(dx, dy, dz); G.push(a[0], a[1], a[2], 0, 0, atan2(dy, dx)); G.push(0, 0, 0, -atan2(dz, hypot(dx, dy)), 0, 0); G.bb(0, -w / 2, -d / 2, l, w / 2, d / 2, bv); G.pop(); G.pop(); }
const neji = (G, x, y, z, r = .016) => { G.push(x, y, z, 0, PI / 2); G.lat(0, 0, 0, [[r, 0], [r * .92, r * .35], [r * .5, r * .6], [0, r * .66]], 8, { ang: -2 }); G.pop(); };
const O = { w: 0 };
// 影を落とす物（1つの形）
export function* mono(G) {
  const W = (c, id, o = {}) => G.m(KI, c, { s: 1.7, r: .17, id, k: 0, ...o }), B = (k, o = {}) => G.m(KANE, BR, { r: .24, me: 1, k, id: 3, ...o });
  // ---- 箱（部品1）。まん中＝(0,HY,0)。口は上
  G.push(0, HY, 0); const th = .085, Ao = A + th, zf = .425, zb = -.42; for (let k = 0; k < 8; k++) {
    G.push(0, 0, 0, 0, 0, k * PI / 4); const wi = A * T8, wo = Ao * T8;
    W(k & 1 ? WD : 0xc3803b, 11 + k, { k: 1, w: .30 }); const n0 = G.nv; G.slab([[-wi, A], [wi, A], [wo, Ao], [-wo, Ao]], zb, zf - .08, false);
    for (let i = n0; i < G.nv; i++) { const y = G.P[i * 3 + 1]; if (G.N[i * 4 + 1] * cos(k * PI / 4) - G.N[i * 4] * sin(k * PI / 4) > 60) G.G[i * 4 + 2] = 0; else if (G.P[i * 3 + 2] < 0) G.G[i * 4 + 2] = 150; }
    // 手前のわく（8つの板を、角で合わせてある）
    const ai = .955, xi = ai * T8, xo = (Ao + .012) * T8; W(k & 1 ? 0xd59650 : 0xcf8e48, 31 + k * 3, { k: 1 }); bslab(G, [[-xi, ai], [xi, ai], [xo, Ao + .012], [-xo, Ao + .012]], .30, zf, .010);
    // 内がわの細い真ちゅう
    B(1, { r: .2 }); const a2 = ai - .020; bslab(G, [[-a2 * T8, a2], [a2 * T8, a2], [(ai + .006) * T8, ai + .006], [-(ai + .006) * T8, ai + .006]], .33, zf + .010, .005);
    // うしろ板：寄木（三角の板8まい）
    W(k & 1 ? 0xf0cf98 : 0xd9a662, 60 + k * 5, { k: 1, r: .34, s: 1.2, w: .10 }); const z = -ZH, a0 = G.nv, s = 1 / 1.2; for (const [x, y, w] of [[0, 0, .05], [A * T8, A, .45], [-A * T8, A, .45]]) G.v(x, y, z, 0, 0, 1, x * s, -y * s, w); G.tri(a0, a0 + 1, a0 + 2); G.pop();
    // 角の金具：手前の板と、まわりの帯
    G.push(0, 0, 0, 0, 0, k * PI / 4 + PI / 8); const R1 = (Ao + .012) / C8, yy = x => R1 - abs(x) * T8; B(1); bslab(G, [[-.115, .985 / C8 - .01], [0, .965 / C8 - .01], [.115, .985 / C8 - .01], [.135, yy(.135) - .004], [0, R1 - .004], [-.135, yy(.135) - .004]], zf - .004, zf + .013, .004); for (const x of [-.082, .082]) neji(G, x, 1.108, zf + .012, .017);
    for (const sd of [-1, 1]) { G.push(0, 0, 0, 0, 0, sd * -PI / 8); const o = Ao + .013, x0 = sd * o * T8, x1 = sd * (o * T8 - .15), p = [min(x0, x1), max(x0, x1)]; B(1); for (const [za, zz] of [[zf - .12, zf + .004], [zb, zb + .10]]) { const a = G.nv; G.v(p[0], o + .004, zz, 0, 1, 0, 0, 0); G.v(p[1], o + .004, zz, 0, 1, 0, 0, 0); G.v(p[1], o + .004, za, 0, 1, 0, 0, 0); G.v(p[0], o + .004, za, 0, 1, 0, 0, 0); G.tri(a, a + 1, a + 2); G.tri(a, a + 2, a + 3); } G.pop(); } G.pop();
  }
  yield;
  // 軸と、うしろ板の飾り金具
  G.push(0, 0, -ZH, 0, PI / 2); B(1, { w: .1 }); G.lat(0, 0, 0, [[.20, 0], [.20, .012], [.165, .022], [.10, .026], [.074, .05], [.07, ZH * 2 + .02]], 28); G.pop();
  G.push(0, 0, ZH + .012, 0, PI / 2); B(1); G.lat(0, 0, 0, [[.165, 0], [.165, .016], [.150, .026], [.105, .032], [.092, .060], [.066, .072], [.062, .10]], 32); G.pop(); for (let i = 0; i < 6; i++) neji(G, cos(i * PI / 3) * .134, sin(i * PI / 3) * .134, ZH + .036, .013);
  // 取っ手：真ちゅうの腕と、朱の漆の木のにぎり
  G.push(0, 0, 0, 0, 0, PSI); B(1, { r: .2 }); const P = [], L = .68; for (let i = 0; i <= 8; i++) { const a = PI / 2 + i * PI / 8; P.push([cos(a) * .092, sin(a) * .092]); } for (let i = 0; i <= 8; i++) { const a = -PI / 2 + i * PI / 8; P.push([L + cos(a) * .056, sin(a) * .056]); } bslab(G, P, .635, .69, .012, true);
  G.push(0, 0, .60, 0, PI / 2); G.lat(0, 0, 0, [[.062, 0], [.062, .09], [.058, .094]], 20); G.lat(0, .088, 0, [[.066, 0], [.066, .026], [.040, .05], [0, .056]], 6, { ang: .95 }); G.pop();
  G.push(L, 0, .685, 0, PI / 2); G.lat(0, 0, 0, [[.050, 0], [.050, .028], [.040, .034], [.040, .046]], 20); G.m(NURI, 0xb9200f, { r: .10, k: 1, id: 7 }); G.lat(0, .046, 0, [[.040, 0], [.052, .012], [.046, .034], [.050, .070], [.066, .140], [.074, .205], [.071, .262], [.058, .305], [.046, .322]], 28, { ang: -2 }); B(1, { r: .16 }); G.lat(0, .366, 0, [[.047, 0], [.049, .010], [.036, .022], [0, .028]], 22, { ang: .3 }); G.pop(); G.pop(); yield;
  // 口：真ちゅうの管（4つのねじ）
  B(1, { r: .19 }); const y0 = Ao; G.lat(0, y0, 0, [[.225, 0], [.225, .014], [.205, .024], [.182, .030], [.170, .046], [.166, SP - y0 - .034], [.180, SP - y0 - .022], [.184, SP - y0 - .010], [.176, SP - y0], [.152, SP - y0], [.146, SP - y0 - .02], [.143, 0]], 36, { ang: .55 }); for (let i = 0; i < 4; i++) { const a = PI / 4 + i * PI / 2; G.lat(cos(a) * .198, y0 + .022, sin(a) * .198, [[.017, 0], [.015, .008], [0, .013]], 8, { ang: -2 }); } G.m(NURI, 0x0c0706, { r: .9, k: 1 }); G.cyl(0, y0 + .004, 0, .143, .002, 20); G.pop(); yield;
  // ---- 台（部品5）：前は真ちゅうの管、うしろは木
  B(5, { r: .20 }); for (const s of [-1, 1]) { G.rod([s * SX, SH - .01, .60], [s * .030, HY - .02, .548], .029, 14); G.lat(s * SX, SH - .002, .60, [[.078, 0], [.078, .012], [.058, .022], [.040, .050], [.030, .075]], 20); }
  G.push(0, HY, .50, 0, PI / 2); G.lat(0, 0, 0, [[.070, 0], [.118, 0], [.126, .012], [.126, .072], [.118, .086], [.068, .086]], 30, { ang: .5 }); G.pop(); for (let i = 0; i < 4; i++) neji(G, cos(i * PI / 2 + .78) * .097, HY + sin(i * PI / 2 + .78) * .097, .584, .013);
  for (const s of [-1, 1]) { W(WK, 80 + s, { k: 5 }); bar(G, [s * (SX - .02), SH - .02, -.60], [s * .055, HY + .06, -.60], .115, .085); } W(WK, 90, { k: 5 }); G.bb(-.66, .74, -.635, .66, .83, -.565, .01); W(0xa9672f, 93, { k: 5 }); G.bb(-.075, HY - .16, -.67, .075, 3.72, -.555, .012); B(5); G.push(0, HY, -.555, 0, PI / 2); G.can(0, 0, 0, .13, .05, 24, .01); G.pop();
  // そり（左右の足）。先に真ちゅう
  for (const s of [-1, 1]) { W(0x8a4c22, 100 + s * 3, {}); G.pad(s * SX, 0, 0, SW, SH, SZ * 2, .022, 2); B(0); for (const z of [-1, 1]) G.pad(s * SX, -.004, z * (SZ - .055), SW + .014, SH + .012, .125, .022, 2); }
  // 札「福引」（部品8）と、ちょうちんの腕
  W(0xa9672f, 110, { k: 5 }); G.bb(-1.245, 3.445, -.535, 1.245, 3.510, -.470, .012); B(5); for (const s of [-1, 1]) { G.can(s * 1.245, 3.435, -.5025, .050, .085, 16, .012); G.tub([[s * 1.17, 3.45, -.5025], [s * 1.17, 3.405, -.5025], [s * 1.182, 3.388, -.5025], [s * 1.17, 3.372, -.5025]], .007, 8, 6); }
  { const w = .75, h = .281, c = .070, y = 3.555, F = [[-w + c, -h], [w - c, -h], [w, -h + c], [w, h - c], [w - c, h], [-w + c, h], [-w, h - c], [-w, -h + c]]; W(0xe3b57a, 120, { k: 8, r: .28 }); G.push(0, y, -.42); bslab(G, F, -.045, .035, .014, true); G.m(FUDA, 0xe3b57a, { s: 1, r: .28, id: 1, k: 8 }); const i0 = G.nv, X = w - c * .9, Y = h - .014; for (const [x, yy, a, b] of [[-X, -Y, 0, 0], [X, -Y, 1, 0], [X, Y, 1, 1], [-X, Y, 0, 1]]) G.v(x, yy, .0352, 0, 0, 1, a * .5, .75 + b * .25); G.tri(i0, i0 + 1, i0 + 2); G.tri(i0, i0 + 2, i0 + 3); B(8); for (const [x, yy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) neji(G, x * (w - .070), yy * (h - .062), .035, .022); G.pop(); } yield;
  // ---- ちょうちん（部品3・4）。つり元が原点
  for (const k of [3, 4]) {
    G.m(NURI, BLK, { r: .5, k }); G.rod([0, 0, 0], [0, -.125, 0], .006, 5); G.lat(0, -.175, 0, [[.0, 0], [.092, 0], [.092, .048], [.080, .056], [0, .056]], 20); G.lat(0, -.625, 0, [[0, 0], [.082, 0], [.082, .050], [0, .050]], 20); const pr = []; for (let i = 0; i <= 22; i++) { const v = i / 22, a = v * 2 - 1; pr.push([.086 + .118 * Math.sqrt(max(0, 1 - Math.abs(a) ** 2.5)) + .004 * cos(v * PI * 22), -.578 + v * .408]); } G.m(CHO, k === 3 ? 0xe03a1e : 0xe03a1e, { r: .7, e: .62, id: k === 3 ? 1 : 1, k }); G.lat(0, 0, 0, pr, 36, { ang: -2, uv: [0, 1, 1, 0] });
    G.m(NURI, 0xe9b63c, { r: .6, k }); G.rod([0, -.625, 0], [0, -.70, 0], .010, 6); for (let i = 0; i < 7; i++) { const a = i / 7 * 6.28; G.rod([cos(a) * .008, -.70, sin(a) * .008], [cos(a) * .026, -.80, sin(a) * .026], .006, 4); }
  } yield;
  // ---- 受け皿（部品7）：木のふち、中は赤いフェルト
  const tk = (F0 - F1) / (T1 - T0), hu = z => H1 + (H0 - H1) * (T1 - z) / (T1 - T0), fl = z => F1 + (T1 - z) * tk; G.m(FELT, 0xc41c18, { r: .95, k: 7 }); const qd = (P, n, w) => { const a = G.nv; P.forEach((p, i) => G.v(p[0], p[1], p[2], n[0], n[1], n[2], p[0], p[2], w ? w[i] : 0)); G.tri(a, a + 1, a + 2); G.tri(a, a + 2, a + 3); };
  qd([[-TX, fl(T1), T1], [TX, fl(T1), T1], [TX, fl(T0), T0], [-TX, fl(T0), T0]], [0, 1, tk], [.1, .1, .35, .35]);
  const e = .006; for (const s of [-1, 1]) qd([[s * (TX - e), fl(T1), T1], [s * (TX - e), hu(T1) - .035, T1], [s * (TX - e), hu(T0) - .035, T0], [s * (TX - e), fl(T0), T0]], [-s, .15, 0], [.45, 0, 0, .45]); qd([[-TX, fl(T0), T0 + e], [TX, fl(T0), T0 + e], [TX, H0 - .035, T0 + e], [-TX, H0 - .035, T0 + e]], [0, .1, 1], [.5, .5, .1, .1]); qd([[-TX, fl(T1), T1 - e], [-TX, H1 - .035, T1 - e], [TX, H1 - .035, T1 - e], [TX, fl(T1), T1 - e]], [0, .1, -1], [.4, 0, 0, .4]);
  // ふち：上が丸い木。横は、手前へ低くなる
  const rim = (a, b, ha, hb, id) => { W(0xcb8a45, id, { k: 7 }); const dx = b[0] - a[0], dz = b[1] - a[1], l = hypot(dx, dz), ux = dx / l, uz = dz / l, nx = -uz, nz = ux, S = [[-.5, 0, -1, 0], [-.5, .62, -1, 0], [-.46, .82, -.86, .5], [-.30, .96, -.45, .9], [0, 1.0, 0, 1], [.30, .96, .45, .9], [.46, .82, .86, .5], [.5, .62, 1, 0], [.5, 0, 1, 0]], o = G.nv, sl = (hb - ha) / l; for (let e = 0; e < 2; e++) { const p = e ? b : a, h = e ? hb : ha; S.forEach(([x, y, n, m], i) => { const yy = y < .5 ? 0 : h - (1 - y) * TW; G.v(p[0] + nx * x * TW, yy, p[1] + nz * x * TW, nx * n - ux * sl * m, m, nz * n - uz * sl * m, e * l / 1.7, (y < .5 ? 0 : .22 + i * .03) / 1.7); }); } for (let i = 0; i < S.length - 1; i++) { const c = o + i, d = c + S.length; G.tri(c, c + 1, d + 1); G.tri(c, d + 1, d); } for (let e = 0; e < 2; e++) { const q = G.nv, p = e ? b : a, h = e ? hb : ha, sg = e ? 1 : -1; S.forEach(([x, y]) => G.v(p[0] + nx * x * TW, y < .5 ? 0 : h - (1 - y) * TW, p[1] + nz * x * TW, ux * sg, 0, uz * sg, x * TW, y * .2)); for (let i = 1; i < S.length - 1; i++) G.tri(q, q + i, q + i + 1); } };
  const hw = TW / 2; rim([-TX - hw, T0 - TW], [-TX - hw, T1 + TW], hu(T0 - TW), hu(T1 + TW), 130); rim([TX + hw, T0 - TW], [TX + hw, T1 + TW], hu(T0 - TW), hu(T1 + TW), 137); rim([-TX, T0 - hw], [TX, T0 - hw], H0, H0, 144); rim([-TX, T1 + hw], [TX, T1 + hw], H1, H1, 151);
  B(7); for (const s of [-1, 1]) { G.pad(s * (TX + hw), 0, T1 + hw, TW + .022, H1 + .010, TW + .022, .016, 2); G.pad(s * (TX + hw), 0, T0 - hw, TW + .022, hu(T0 - hw) + .010, TW + .022, .016, 2); } yield;
  // ---- 鐘（部品6）。立つ所が原点
  B(6, { r: .17 }); G.lat(0, 0, 0, [[.150, .012], [.186, 0], [.192, .012], [.180, .040], [.150, .085], [.128, .150], [.112, .215], [.088, .250], [.048, .264], [.030, .268], [.030, .290]], 34, { ang: .4 }); G.m(NURI, 0x3a1a10, { r: .16, k: 6 }); G.lat(0, .288, 0, [[.030, 0], [.040, .014], [.032, .034], [.036, .090], [.050, .170], [.054, .225], [.040, .268], [0, .285]], 22, { ang: -2 }); B(6); G.lat(0, .285, 0, [[.041, 0], [.043, .010], [.040, .020]], 20);
  // ---- 紙吹雪のかご（竹のざる）
  G.push(-1.72, 0, .22, .3); W(0xdcb878, 160, { r: .5, s: .5 }); G.lat(0, .004, 0, [[0, 0], [.20, 0], [.27, .035], [.325, .115], [.345, .180], [.352, .186], [.352, .206], [.330, .206], [.315, .150], [.24, .06], [0, .05]], 34, { ang: .3 }); W(0xc08a48, 163, { r: .45 }); G.tub(Array.from({ length: 16 }, (_, i) => [cos(i / 8 * PI) * .342, .200, sin(i / 8 * PI) * .342]), .016, 48, 8, { closed: true });
  { const r = rng(11), C = [0xd8432b, 0x2f9fc4, 0xf2b632, 0xf4efe2, 0x3f9f63, 0xe690a0]; for (let i = 0; i < 190; i++) { const a = r() * 6.28, d = Math.sqrt(r()) * .30, y = .11 + (.30 - d) * .42 + r() * .03, t = r() * 6.28, s = .026 + r() * .012; G.m(KAMI, C[i % 6], { r: .8, s: 1 }); G.push(cos(a) * d, y, sin(a) * d, t, (r() - .5) * 1.3, (r() - .5) * 1.3); const o = G.nv; for (const [x, z] of [[-s, s * 1.3], [s, s * 1.3], [s, -s * 1.3], [-s, -s * 1.3]]) G.v(x, 0, z, 0, 1, 0, x, z); G.tri(o, o + 1, o + 2); G.tri(o, o + 2, o + 3); G.pop(); } } G.pop(); yield;
  // ---- 福引券：少しずれた束と、ひらいた3まい
  { const tk2 = (x, y, z, ry, c, t = .012) => { const w = .46, h = .22; G.push(x, y, z, ry); G.m(KAMI, c, { r: .75, s: 1 }); G.bb(-w / 2, 0, -h / 2, w / 2, t, h / 2, 0); G.m(KAMI, c, { r: .7, id: 1 }); const o = G.nv; for (const [a, b] of [[0, 0], [1, 0], [1, 1], [0, 1]]) G.v((a - .5) * w * .98, t + .0008, (.5 - b) * h * .98, 0, 1, 0, .25 + a * .25, .625 + b * .125); G.tri(o, o + 1, o + 2); G.tri(o, o + 2, o + 3); G.pop(); }; for (let i = 0; i < 9; i++) tk2(1.62 + sin(i * 2.1) * .008, i * .012, .92 + cos(i * 1.7) * .006, -.22 + sin(i * 3.3) * .03, i & 1 ? 0xf6e9c8 : 0xf8efd8); tk2(1.42, .002, 1.12, .35, 0xf6c6bb, .004); tk2(1.60, .006, 1.17, .08, 0xf6e9c8, .004); tk2(1.80, .010, 1.15, -.2, 0xbfe0e8, .004); }
}
// 影を落とさない物：机の布と、紅白の幕
export function* tsukue(G) {
  G.m(NUNO, 0xffffff, { r: .7 }); const X = 9, q = (P, n, ks) => { const a = G.nv; P.forEach((p, i) => { G.q.k = ks[i]; G.v(p[0], p[1], p[2], n[0], n[1], n[2], p[0], p[2]); }); G.tri(a, a + 1, a + 2); G.tri(a, a + 2, a + 3); };
  q([[-X, 0, -.05], [X, 0, -.05], [X, 0, TZ0], [-X, 0, TZ0]], [0, 1, 0], [2, 2, 0, 0]); q([[-X, -.05, 0], [X, -.05, 0], [X, 0, -.05], [-X, 0, -.05]], [0, .7, .7], [2, 2, 2, 2]);
  // 幕：ひだ。手前のへり（部品2）といっしょに動く
  G.m(MAKU, 0xffffff, { r: .85, k: 2 }); const nx = 600, ny = 6, h = 2.5, f = (x, v) => { const a = v * v * .4 + v * .6; return .012 + a * (.060 * sin(x * 13.6 + 1.2 * sin(x * 2.7)) + .032 * sin(x * 6.8 + 2 + .8 * sin(x * 1.9))) + a * .05; }, n0 = G.nv; for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { const x = -9 + 18 * i / nx, v = j / ny, z = f(x, v), dx = (f(x + .004, v) - f(x - .004, v)) / .008, dy = (f(x, v + .01) - f(x, v - .01)) / .02 / h; G.v(x, -.045 - v * h, z, -dx, dy * -1, 1, x, v); } for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = n0 + j * (nx + 1) + i; G.tri(a, a + nx + 1, a + nx + 2); G.tri(a, a + nx + 2, a + 1); } yield;
  // 幕の上の、金のふち
  G.m(KANE, 0xd8a23a, { r: .5, me: .55, k: 2 }); G.rod([-9, -.05, .022], [9, -.05, .022], .020, 6);
}
// アクリル板（八角）
export function ita() { const g = new THREE.BufferGeometry(), R = .957 / C8, P = [0, HY, ZH + .020]; for (let i = 0; i < 8; i++) { const a = PI / 8 + i * PI / 4; P.push(cos(a) * R, HY + sin(a) * R, ZH + .020); } const I = []; for (let i = 0; i < 8; i++) I.push(0, 1 + i, 1 + (i + 1) % 8); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); g.setIndex(I); return g; }
// 丸い玉（ひとつの形を、数だけ描く）
export function tama(ws, hs, half = false) {
  const P = [], N = [], I = [], h0 = half ? hs >> 1 : 0; for (let i = h0; i <= hs; i++) for (let j = 0; j <= ws; j++) { const a = i / hs * PI, b = j / ws * PI * 2, x = sin(a) * sin(b), y = half && i === h0 ? 0 : cos(a), z = sin(a) * cos(b); P.push(x, y, z); N.push(x, y, z); } const W = ws + 1; for (let i = 0; i < hs - h0; i++) for (let j = 0; j < ws; j++) { const a = i * W + j; if (i || half) I.push(a, a + W + 1, a + 1); I.push(a, a + W, a + W + 1); }
  if (half) { const c = P.length / 3; for (let j = 0; j <= ws; j++) for (const r of [.97, 0]) { const b = j / ws * PI * 2; P.push(sin(b) * r, r ? .0 : 0, cos(b) * r); N.push(0, 1, 0); } for (let j = 0; j < ws; j++) I.push(c + j * 2, c + j * 2 + 2, c + j * 2 + 1); for (let j = 0; j < ws; j++) { const a = j, b = c + j * 2; I.push(a, a + 1, b + 2, a, b + 2, b); } }
  return { P: new Float32Array(P), N: new Float32Array(N), I };
}
// 矢じるし（角度・半径・色分け）
export function ya() { const P = [], I = [], a0 = .86, a1 = .16, n = 40, add = (o, w, hd, c) => { const b = P.length / 3; for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n; P.push(a, 1.47 - w, c, a, 1.47 + w, c); if (i) { const k = b + i * 2; I.push(k - 2, k - 1, k + 1, k - 2, k + 1, k); } } const k = P.length / 3; P.push(a1 + .004, 1.47 - hd, c, a1 + .004, 1.47 + hd, c, a1 - hd * 1.16, 1.47, c); I.push(k, k + 1, k + 2); }; add(0, .050, .150, 0); add(0, .030, .116, 1); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); g.setIndex(I); return g; }
// ---- 絵（canvas）
export const cv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const KF = '800 {}px "Kaisei Tokumin","Yu Mincho",serif', GF = '900 {}px "Zen Kaku Gothic New","Yu Gothic",sans-serif', fo = (g, f, s) => { g.font = f.replace('{}', s); };
export const JI = '福引大売り出し券祭玉ひとつが、店一軒。';
// 列の名前（o.ji を入れた時だけ、紙に刷る）
export const NA = { tabe: ['食べる店', '38.7%'], kai: ['服・家電など', '16.9%'], moyo: ['食べ物・日用品', '16.2%'], serv: ['髪・洗たくなど', '14.4%'], iryo: ['病院・歯科など', '7.8%'], hoka: ['そのほか', '6.1%'], kara: ['空き店舗・平均', '4.5軒'] };
// 字の型（白＝字）。1024×1024：左上=福引 右上=福(ちょうちん) その右=券… 左下=大売り出し
export function ji() {
  const [c, g] = cv(1024, 1024); g.fillStyle = '#000'; g.fillRect(0, 0, 1024, 1024); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle';
  const t = (s, x, y, f, z, sx = 1) => { g.save(); g.translate(x, y); g.scale(sx, 1); fo(g, f, z); const m = g.measureText(s), dy = (m.actualBoundingBoxAscent - m.actualBoundingBoxDescent) / 2; g.fillText(s, 0, dy); g.restore(); };
  t('福', 150, 128, KF, 218, 1.02); t('引', 366, 128, KF, 218, 1.02); g.strokeStyle = '#fff'; g.lineWidth = 5; const e = 14; g.strokeRect(e, e, 512 - e * 2, 256 - e * 2); g.lineWidth = 2; g.strokeRect(e + 9, e + 9, 512 - e * 2 - 18, 256 - e * 2 - 18); g.fillStyle = '#fff'; t('福', 640, 128, KF, 214); t('祭', 896, 128, KF, 214);
  g.save(); g.filter = 'blur(3.4px)'; [...'大売り出し'].forEach((s, i) => t(s, 128, 256 + 96 + i * 144, KF, i < 2 ? 152 : 138)); g.restore();
  // 福引券
  g.save(); g.translate(256, 256); g.lineWidth = 5; g.strokeRect(9, 9, 238, 110); g.lineWidth = 2; g.strokeRect(17, 17, 222, 94); t('福引券', 128, 64, KF, 60); g.restore(); return c;
}
// 玉の印：どんぶり・服・さかな・はさみ・十字・星・シャッター（白＝印）。1つ128
export function shirushi() {
  const S = 128, [c, g] = cv(S * 8, S); g.fillStyle = '#000'; g.fillRect(0, 0, S * 8, S); g.fillStyle = g.strokeStyle = '#fff'; g.lineCap = g.lineJoin = 'round'; const L = (w, ...p) => { g.lineWidth = w; g.beginPath(); p.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.stroke(); }; for (let i = 0; i < 7; i++) { g.save(); g.translate(S * i + 64, 64); g.lineWidth = 6.5; g.beginPath(); g.arc(0, 0, 57, 0, 7); g.stroke(); const f = [
    () => { g.beginPath(); g.moveTo(-34, -4); g.lineTo(34, -4); g.bezierCurveTo(33, 20, 20, 30, 14, 32); g.lineTo(14, 38); g.lineTo(-14, 38); g.lineTo(-14, 32); g.bezierCurveTo(-20, 30, -33, 20, -34, -4); g.fill(); L(6, [-6, -12], [24, -40]); L(6, [8, -12], [36, -34]); },
    () => { g.beginPath(); for (const [x, y] of [[-13, -34], [-38, -20], [-29, 0], [-20, -5], [-20, 36], [20, 36], [20, -5], [29, 0], [38, -20], [13, -34]]) g.lineTo(x, y); g.closePath(); g.fill(); g.globalCompositeOperation = 'destination-out'; g.fillStyle = '#000'; g.globalCompositeOperation = 'source-over'; g.beginPath(); g.ellipse(0, -35, 11, 9, 0, 0, 7); g.fill(); g.fillStyle = '#fff'; },
    () => { g.beginPath(); g.moveTo(-40, 2); g.quadraticCurveTo(-14, -28, 16, 0); g.lineTo(38, -20); g.lineTo(34, 2); g.lineTo(38, 24); g.lineTo(16, 5); g.quadraticCurveTo(-14, 32, -40, 2); g.fill(); g.fillStyle = '#000'; g.beginPath(); g.arc(-22, -3, 5, 0, 7); g.fill(); g.fillStyle = '#fff'; },
    () => { L(7.5, [-14, 12], [22, -36]); L(7.5, [14, 12], [-22, -36]); g.lineWidth = 7.5; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(s * 19, 25, 11, 13, s * -.4, 0, 7); g.stroke(); } },
    () => { g.fillRect(-12, -36, 24, 72); g.fillRect(-36, -12, 72, 24); },
    () => { g.beginPath(); for (let k = 0; k < 10; k++) { const r = k & 1 ? 18 : 41, a = -PI / 2 + k * PI / 5; g.lineTo(cos(a) * r, sin(a) * r + 3); } g.closePath(); g.fill(); },
    () => { g.lineWidth = 6; g.strokeRect(-30, -30, 60, 60); for (let k = 0; k < 4; k++) g.fillRect(-26, -20 + k * 12, 52, 5.5); }]; f[i](); g.restore(); } return c;
}
const hx = c => '#' + c.toString(16).padStart(6, '0'), mz = (c, k) => { const a = [c >> 16 & 255, c >> 8 & 255, c & 255], b = [247, 239, 220]; return `rgb(${a.map((v, i) => Math.round(v * k + b[i] * (1 - k))).join()})`; };
// 紙の印刷：玉の数だけ丸をならべた台紙。昭和の刷り物のように、色の版が少しずれている
export function daishi(S, mw = 1500, o = {}) {
  const w = S.kw, l = S.kz[1] - S.kz[0], k = mw / w, [c, g] = cv(mw, Math.round(l * k)), X = x => (x + w / 2) * k, Z = z => (z - S.kz[0]) * k, H = c.height; g.fillStyle = '#f7efdc'; g.fillRect(0, 0, mw, H);
  // すみの網点（黄）
  const hd = k * .040; for (let y = 0; y * hd < H; y++) for (let x = 0; x * hd < mw; x++) { const px = (x + (y & 1) * .5) * hd, py = y * hd, e = min(px, mw - px, py, H - py) / k, r = max(0, .30 - e) / .30; if (r <= 0) continue; g.fillStyle = '#f2b632'; g.beginPath(); g.arc(px, py, hd * .56 * Math.sqrt(r), 0, 7); g.fill(); }
  const N = [...S.types, { k: 'kara', n: S.S.length - S.N, c: 0x8b8a86 }], R = D.R * k, of = k * .008; S.heads.forEach((h, i) => { const q = S.S.slice(h.id, h.id + N[i].n), xs = q.map(p => p[0]), zs = q.map(p => p[1]), m = .155, a = X(min(...xs) - m), b = X(max(...xs) + m), d = Z(min(...zs) - m), e = Z(max(...zs) + m); g.fillStyle = mz(N[i].c === 0xf4efe2 ? 0x9bb7bd : N[i].c, i === 6 ? .16 : .24); g.beginPath(); g.roundRect(a + of, d + of, b - a, e - d, k * .07); g.fill(); });
  S.S.forEach(([x, z, i], j) => { const t = N[i], col = t.c === 0xf4efe2 ? 0x7d9aa3 : t.c, hf = j === S.S.length - 1; g.save(); g.translate(X(x), Z(z)); g.fillStyle = '#fbf6e8'; g.beginPath(); g.arc(0, 0, R * .98, hf ? 0 : 0, hf ? PI : 7); g.fill(); g.strokeStyle = hx(col); g.lineWidth = k * .011; if (i === 6) g.setLineDash([k * .030, k * .022]); g.beginPath(); g.arc(-of * .5, -of * .4, R * .98, 0, hf ? PI : 7); if (hf) g.closePath(); g.stroke(); g.restore(); });
  // 題（右上のあいた所）と、列の名前
  const tx = (s, x, y, f, z, c, al = 'left') => { fo(g, f, z); g.textAlign = al; g.textBaseline = 'alphabetic'; g.fillStyle = c; g.fillText(s, x, y); }, ink = '#1f2328';
  if (!S.port && o.dai !== '') { const L = [].concat(o.dai || ['玉ひとつが、', '店一軒。']), h1 = S.heads[4], x = X(h1.x1 + .22), W = X(w / 2 - .26) - x; L.forEach((s, i) => { let z = k * .245; fo(g, KF, z); z *= min(1, W / g.measureText(s).width); const y = Z(h1.z + .02 + i * .31); tx(s, x + of * 1.4, y + of * 1.2, KF, z, '#f2b632'); tx(s, x, y, KF, z, '#d8432b'); }); }
  if (o.ji && o.ji !== 'ake') S.heads.forEach((h, i) => { const t = S.types[i], q = NA[t ? t.k : 'kara'] || [t?.k, ''], a = t?.t || q[0], b = t?.p || q[1]; if (S.port) { const x = X(h.x), y = Z(h.z) - k * .105; const q = i === 4 || i === 5 ? .88 : 1; tx(a, x, y, GF, k * .148 * q, ink); fo(g, GF, k * .148 * q); tx(b, x + g.measureText(a).width + k * .06, y, KF, k * .185 * q, '#c23420'); } else { const x = X(h.x), y = Z(h.z), W = k * (h.w - .66); fo(g, GF, k * .128); const m = min(1, W / g.measureText(a).width); tx(b, x, y + k * .070, KF, k * .180, '#c23420', 'right'); tx(a, x - k * .66, y + k * .048, GF, k * .128 * m, ink, 'right'); } });
  g.strokeStyle = '#d8432b'; g.lineWidth = k * .018; let e = k * .055; g.strokeRect(e, e, mw - e * 2, H - e * 2); g.lineWidth = k * .006; e = k * .088; g.strokeRect(e, e, mw - e * 2, H - e * 2); for (const [x, y] of [[0, 0], [1, 0], [0, 1], [1, 1]]) { const px = x ? mw - k * .072 : k * .072, py = y ? H - k * .072 : k * .072; g.fillStyle = '#2f9fc4'; for (let i = 0; i < 5; i++) { const a = i / 5 * 6.283 - 1.571; g.beginPath(); g.arc(px + cos(a) * k * .030, py + sin(a) * k * .030, k * .024, 0, 7); g.fill(); } g.fillStyle = '#f2b632'; g.beginPath(); g.arc(px, py, k * .017, 0, 7); g.fill(); } return c;
}
export { Geo, THREE };
