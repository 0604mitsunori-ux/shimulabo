// 塾の街：看板の形。えんぴつと灯りの看板（ななめのえんぴつの先から、細いコードで丸い電球がさがる）・街じゅうの小さなえんぴつの印・地図のピン・AIの玉・大きなスマホ
// どれも原点が真ん中で、手前（+z）を向く。g.rd=255 の所には、その塾の色がのる
import { Geo, K, PI, TAU, clamp, lerp, ICO } from './town3d-geo.js';
const NV = 0x16244a, WD = 0xe9c896, LD = 0x1a2036, SV = 0xc9d3e4;
// 六角のえんぴつ。y0＝消しゴムの下、y1＝芯の先。芯は上
function pencil(g, r, y0, y1, lo, body = 1.0) {
  const n = 6, L = y1 - y0, a = y0 + L * .10, b = y0 + L * .17, c = y0 + L * .72, d = y0 + L * .915, r2 = r * .30;
  g.rd = 0; g.m(0xf2b8c6, K.enam, .9); g.cyl(0, y0 + r * .35, 0, r * .92, a - y0 - r * .35, n + 2, r * .92, 0); g.cyl(0, y0, 0, r * .55, r * .35, n + 2, r * .92, 2);
  g.m(SV, K.metal); g.cyl(0, a, 0, r * 1.02, b - a, n + 2, r * 1.02, 0); if (!lo) for (const q of [.28, .66]) g.cyl(0, lerp(a, b, q), 0, r * 1.09, (b - a) * .16, n + 2, r * 1.09, 0);
  // 軸：面ごとに少し明るさを変えて、六角に見せる
  for (let i = 0; i < n; i++) { const p = (i - .5) / n * TAU, q = (i + .5) / n * TAU, X = [Math.sin(p) * r, Math.cos(p) * r], Y = [Math.sin(q) * r, Math.cos(q) * r], f = [1, .80, .62, .55, .62, .88][i]; g.rd = 255; g.m(0xffffff, K.enam, body); g.sh(f); g.quad([X[0], b, X[1]], [Y[0], b, Y[1]], [Y[0], c, Y[1]], [X[0], c, X[1]]); g.rd = 0; g.m(WD, K.enam, .8); g.sh(.72 + .28 * f); g.quad([X[0], c, X[1]], [Y[0], c, Y[1]], [Y[0] * .30, d, Y[1] * .30], [X[0] * .30, d, X[1] * .30]); }
  g.m(LD, K.enam, .2); g.cyl(0, d, 0, r2, y1 - d, n, 0, 0);
}
// 丸い裸電球。(x,y)＝ガラスの真ん中、t＝コードの上のはし。me＝あなたの塾の、大きな金色の灯り
function bulb(g, x, y, z, r, t, me, lo) {
  g.rd = 0; g.m(0x0c1226, K.enam, .15); g.rod([x - .012, t, z], [x, y + r * 1.62, z], .013, 4); g.m(me ? 0xd9a441 : SV, K.metal); g.cyl(x, y + r * .98, z, r * .40, r * .66, lo ? 6 : 10, r * .34, 1); if (!lo) for (const q of [1.12, 1.30, 1.48]) g.push(x, y + r * q, z, 0, PI / 2), g.tor(0, 0, 0, r * .40, r * .045, 10, 4), g.pop();
  const n0 = lo ? 10 : 18; g.m(me ? 0xffc65c : 0xcfdcf6, K.bulb, me ? 1.55 : .62); g.lat(x, y, z, [[.001, -1], [.30, -.955], [.58, -.81], [.81, -.585], [.95, -.31], [1, 0], [.95, .31], [.82, .57], [.62, .79], [.44, .95], [.38, 1.06]].map(([a, b]) => [a * r, b * r]), n0);
  // フィラメント：手前に出して、いちばん明るく
  if (!lo) { g.m(me ? 0xfff2cf : 0xffffff, K.lamp, me ? 3.4 : 1.5); const P = []; for (let i = 0; i <= 8; i++) P.push([x + (i / 8 - .5) * r * .72, y + (i & 1 ? -.16 : .16) * r, z + r * .985]); g.line(P, r * .045, 3); }
}
// 看板。lo＝軽い形、me＝あなたの塾（と、あなたの塾から生まれた塾）の、金色の灯り
export function kan(lo, me) {
  const g = new Geo(2600), N = lo ? 22 : 40, R = .735, z = -.05, zb = -.15, at = (r, i, d) => { const a = -i / N * TAU; return [Math.sin(a) * r, Math.cos(a) * r, d]; }; g.id = 2;
  for (let i = 0; i < N; i++) {
    const j = i + 1; g.rd = 0; g.m(me ? 0x1b2c5e : NV, K.enam, .55); g.tri3([0, 0, z], at(R, i, z), at(R, j, z)); g.m(0x0b1226, K.enam, .1); g.tri3([0, 0, zb], at(R, j, zb), at(R, i, zb));
    g.rd = 255; g.m(0xffffff, K.enam, 1.1); g.quad(at(R, i, z), at(R + .03, i, z + .045), at(R + .03, j, z + .045), at(R, j, z)); g.quad(at(R + .03, i, z + .045), at(R + .085, i, z + .035), at(R + .085, j, z + .035), at(R + .03, j, z + .045)); g.quad(at(R + .085, i, z + .035), at(R + .085, i, zb), at(R + .085, j, zb), at(R + .085, j, z + .035));
  }
  // 板の星（小さな点）：夜の空のように
  if (!lo) { g.rd = 0; g.m(0xbfd0f2, K.lamp, .8); for (const [x, y, r] of [[-.42, .38, .020], [-.22, .56, .014], [.50, .30, .014], [-.56, .08, .012], [.10, .62, .012], [-.36, .16, .010]]) for (let i = 0; i < 4; i++) { const p = i / 4 * TAU, q = (i + 1) / 4 * TAU; g.tri3([x, y, z + .012], [x + Math.cos(p) * r, y + Math.sin(p) * r, z + .010], [x + Math.cos(q) * r, y + Math.sin(q) * r, z + .010]); } }
  g.push(-.115, -.030, .085, 0, 0, -.62); pencil(g, .118, -.62, .60, lo, 1.1); g.pop(); bulb(g, .262, me ? -.235 : -.215, .115, me ? .225 : .175, .455, me, lo); return g.build();
}
// 街じゅうの、そのほかの塾：屋根の上に立つ、小さなえんぴつの印
export function mini() { const g = new Geo(420); g.id = 2; g.rd = 0; g.m(0x3a486e, K.enam, .3); g.cyl(0, -1.92, 0, .42, .16, 8, .36, 1); g.push(0, 0, 0, .3); pencil(g, .34, -1.78, 1.02, 1, .95); g.pop(); return g.build(); }
// ピンの窓の、平たいえんぴつ
const flat = (g, z, s, c) => { g.push(0, 0, z, 0, 0, -.62, s); g.m(c, K.enam, .8); g.quad([-.17, -.52, 0], [.17, -.52, 0], [.17, .42, 0], [-.17, .42, 0]); g.tri3([-.17, .50, 0], [.17, .50, 0], [0, .95, 0]); g.quad([-.17, -.82, 0], [.17, -.82, 0], [.17, -.60, 0], [-.17, -.60, 0]); g.pop(); };
// 地図のピン（丸い窓に、えんぴつ）・AIの玉・玉をまわる輪
export function pin() { const g = new Geo(1500); g.id = 2; g.rd = 255; g.m(0xffffff, K.enam, 1.1); g.lat(0, 0, 0, [[.001, 0], [.075, .14], [.19, .40], [.31, .66], [.365, .86], [.335, 1.03], [.235, 1.16], [.11, 1.225], [.001, 1.24]], 20); g.rd = 0; g.m(0xfffaf0, K.enam, 1); g.sph(0, .86, .235, .255, .255, .17, 16, 8); g.rd = 255; g.push(0, .845, 0); flat(g, .415, .19, 0xffffff); g.pop(); return g.build(); }
export function orb() { const g = new Geo(1200), B = ICO[2], n0 = g.nv; g.id = 2; g.rd = 0; for (const p of B.p) { const k = clamp(.5 + p[1] * .42 + p[0] * .28); g.m((lerp(0x46, 0xb9, k) | 0) << 16 | (lerp(0x74, 0xa6, k) | 0) << 8 | (lerp(0xf0, 0xff, k) | 0), K.enam, 1.3); g.v(p[0], p[1], p[2], p[0], p[1], p[2], 0, 0); } for (const t of B.t) g.tri(n0 + t[0], n0 + t[1], n0 + t[2]); return g.build(); }
export function halo() { const g = new Geo(900); g.id = 2; g.rd = 255; g.m(0xffffff, K.enam, 1.6); g.push(0, 0, 0, 0, PI / 2); g.tor(0, 0, 0, 1, .020, 48, 6); g.pop(); return g.build(); }
// 「塾をくらべる」の一覧が出る、大きなスマホ（高さ1）
export function phone() {
  const g = new Geo(900), W = .272, H = .5, R = .052, P = (w, h, r) => { const o = []; for (const [x, y, a] of [[w - r, h - r, 0], [-w + r, h - r, 1], [-w + r, -h + r, 2], [w - r, -h + r, 3]]) for (let i = 0; i <= 5; i++) { const t = (a + i / 5) * PI / 2; o.push([x + Math.cos(t) * r, -(y + Math.sin(t) * r)]); } return o; };
  g.id = 2; g.rd = 0; g.push(0, 0, 0, 0, PI / 2); g.m(0xaebbd6, K.metal); g.ext(P(W, H, R), -.030, .006); g.m(0x0a1022, K.enam, .1); g.poly(P(W - .008, H - .008, R - .006), .008); g.pop(); const a = W - .016, b = H - .016; g.m(0xffffff, K.phone, 1); g.quad([-a, -b, .0095], [a, -b, .0095], [a, b, .0095], [-a, b, .0095], 0, 1, 1, 0); g.m(0x0a1022, K.enam, .1); g.quad([-.055, H - .040, .0105], [.055, H - .040, .0105], [.055, H - .024, .0105], [-.055, H - .024, .0105]); return g.build();
}
