// 美容室の街：看板の形。はさみとくし・糸の結び目・街じゅうの小さな印・地図のピン・AIの玉・大きなスマホ
// どれも原点が真ん中で、手前（+z）を向く。aN.w（g.or）に左右の刃の印を入れておくと、シェーダーがチョキチョキ動かす
import { Geo, K, PI, TAU, clamp, lerp, ICO } from './town3d-geo.js';
const SV = 0xe9eef3, GD = 0xd0a258, DK = 0x24182a;

// はさみの片方。s=+1 は刃が右・輪が左。w＝太らせる量（うしろの影絵に使う）
function half(g, s, z, lo) {
  const n = lo ? 3 : 5, E = t => [-.016 * (1 - t), .118 * (1 - t) ** .62 * (.86 + .5 * t * (1 - t)), lerp(-.05, .672, t)], h = t => .052 * (1 - t * .72), q = (a, b, c, d) => s > 0 ? g.quad(a, b, c, d) : g.quad(b, a, d, c);
  g.or = s; g.m(SV, K.metal); for (let i = 0; i < n; i++) { const a = E(i / n), b = E((i + 1) / n), r0 = lerp(a[0], a[1], .46), r1 = lerp(b[0], b[1], .46), z0 = z + h(i / n), z1 = z + h((i + 1) / n); q([s * a[0], a[2], z], [s * r0, a[2], z0], [s * r1, b[2], z1], [s * b[0], b[2], z]); q([s * r0, a[2], z0], [s * a[1], a[2], z], [s * b[1], b[2], z], [s * r1, b[2], z1]); q([s * a[1], a[2], z], [s * a[1], a[2], z - .03], [s * b[1], b[2], z - .03], [s * b[1], b[2], z]); }
  // 柄と指の輪
  const P = [[.02, -.02], [-.045, -.13], [-.125, -.255], [-.178, -.335]].map(([x, y]) => [s * x, y, z + .012]); g.m(GD, K.metal); for (let i = 0; i < 3; i++) g.rod(P[i], P[i + 1], [.050, .044, .038][i], lo ? 4 : 6, [.044, .038, .036][i]); g.tor(-s * .238, -.462, z + .012, .138, .038, lo ? 10 : 16, lo ? 4 : 6); if (s > 0 && !lo) g.rod([-.238 - .10, -.575, z + .012], [-.238 - .185, -.655, z + .012], .026, 5, .018);
  g.or = 0;
}
// うしろの影絵（こい色のふち）：小さくても、形がはっきり見えるように
function under(g, s, z, c = DK, w = .034) {
  g.or = s; g.m(c, K.enam, .18); const q = (a, b, d, e) => s > 0 ? g.quad(a, b, d, e) : g.quad(b, a, e, d), X = [[-.030, .150, -.09], [-.024, .158, .16], [-.018, .110, .48], [-.012, .03, .735]].map(([a, b, y]) => [s * a, s * (b + w * .2), y]); for (let i = 0; i < 3; i++) q([X[i][0], X[i][2], z], [X[i][1], X[i][2], z], [X[i + 1][1], X[i + 1][2], z], [X[i + 1][0], X[i + 1][2], z]);
  const A = [[.05, .02], [-.05, -.14], [-.14, -.27], [-.20, -.36]]; for (let i = 0; i < 3; i++) { const [x0, y0] = A[i], [x1, y1] = A[i + 1], l = Math.hypot(x1 - x0, y1 - y0), nx = -(y1 - y0) / l * (.048 + w), ny = (x1 - x0) / l * (.048 + w); q([s * (x0 + nx), y0 + ny, z], [s * (x0 - nx), y0 - ny, z], [s * (x1 - nx), y1 - ny, z], [s * (x1 + nx), y1 + ny, z]); } g.ann(-s * .238, -.462, z, .138 - .038 - w * .8, .138 + .038 + w, 14); g.or = 0;
}
function comb(g, z, lo) {
  const L = .60, n = lo ? 11 : 19, th = .030; g.m(0xfff4e4, K.enam, .8); const P = []; for (let i = 0; i <= 6; i++) { const a = PI / 2 + i / 6 * PI; P.push([-L + .05 + Math.cos(a) * .052, .052 + Math.sin(a) * .052]); } for (let i = 0; i <= 6; i++) { const a = -PI / 2 + i / 6 * PI; P.push([L - .05 + Math.cos(a) * .052, .052 + Math.sin(a) * .052]); }
  const c = [0, .052]; for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length]; g.tri3([c[0], c[1], z + th], [a[0], a[1], z + th], [b[0], b[1], z + th]); g.quad([a[0], a[1], z - .005], [b[0], b[1], z - .005], [b[0], b[1], z + th], [a[0], a[1], z + th]); }
  for (let i = 0; i < n; i++) { const k = i / (n - 1), x = lerp(-L + .045, L - .045, k), l = i === 0 || i === n - 1 ? .20 : .185, w = i === 0 || i === n - 1 ? .040 : lo ? .042 : .030; g.box(x, -l, z + th / 2 - .002, w, l + .01, th * .8, { skip: 'bt' }); }
  // こい色のふち
  g.m(DK, K.enam, .18); g.quad([-L - .03, -.215, z - .008], [L + .03, -.215, z - .008], [L + .03, .135, z - .008], [-L - .03, .135, z - .008]);
}
// 丸い板：鏡台のように、ふちに小さな電球がならぶ
function plate(g, lo, R = .735, z = -.05) {
  const N = lo ? 22 : 36, zb = z - .10, at = (r, a, d) => [Math.sin(a) * r, Math.cos(a) * r, d]; for (let i = 0; i < N; i++) {
    const a = -i / N * TAU, b = -(i + 1) / N * TAU; g.rd = 255; g.m(0xffffff, K.lamp, .62); g.tri3([0, 0, z], at(R, a, z), at(R, b, z)); g.m(0xc8c8c8, K.lamp, .4); g.tri3([0, 0, zb], at(R, b, zb), at(R, a, zb));
    g.rd = 200; g.m(0xfff6ec, K.enam, 1.0); g.quad(at(R, a, z), at(R + .03, a, z + .045), at(R + .03, b, z + .045), at(R, b, z)); g.quad(at(R + .03, a, z + .045), at(R + .105, a, z + .03), at(R + .105, b, z + .03), at(R + .03, b, z + .045)); g.quad(at(R + .105, a, z + .03), at(R + .105, a, zb), at(R + .105, b, zb), at(R + .105, b, z + .03));
  }
  const M = lo ? 10 : 18; g.rd = 0; for (let i = 0; i < M; i++) { const a = (i + .5) / M * TAU, x = Math.sin(a) * (R + .066), y = Math.cos(a) * (R + .066), r = .034; g.m(0xfff0d2, K.lamp, 3.2); for (let j = 0; j < 5; j++) { const p = j / 5 * TAU, q = (j + 1) / 5 * TAU; g.tri3([x, y, z + .085], [x + Math.cos(p) * r, y + Math.sin(p) * r, z + .040], [x + Math.cos(q) * r, y + Math.sin(q) * r, z + .040]); } }
}
export function kan(lo) {
  const g = new Geo(3200); g.id = 2; g.rd = 0; plate(g, lo); g.push(0, .02, 0, 0, 0, .80 + PI); comb(g, -.040, lo); g.pop(); g.push(0, .02, 0, 0, 0, .70, 1.02); under(g, 1, .010); under(g, -1, .008); half(g, -1, .040, lo); half(g, 1, .066, lo); g.m(GD, K.metal); g.push(0, 0, .118, 0, PI / 2); g.cyl(0, -.02, 0, .040, .028, lo ? 6 : 10); g.pop(); g.pop(); return g.build();
}
// 街じゅうの、そのほかの美容室：屋根の上の小さな印（あんず色の灯）
const flat = (g, z, s, c, k, e, op = .20, fat = 1) => { for (const q of [1, -1]) { g.push(0, 0, z, 0, 0, -q * op, s); g.m(c, k, e); const X = [[-.03, .16, -.10], [-.02, .14, .30], [0, .035, .72]].map(([a, b, y]) => [a - .02 * (fat - 1), b * fat, y]); for (let i = 0; i < 2; i++) { const a = [q * X[i][0], X[i][2], 0], b = [q * X[i][1], X[i][2], 0], d = [q * X[i + 1][1], X[i + 1][2], 0], f = [q * X[i + 1][0], X[i + 1][2], 0]; q > 0 ? g.quad(a, b, d, f) : g.quad(b, a, f, d); } { const a = [q * -.02, 0, 0], b = [q * .09 * fat, .02, 0], d = [q * -.13, -.36, 0], f = [q * -.24, -.33, 0]; q > 0 ? g.quad(f, d, b, a) : g.quad(d, f, a, b); } g.ann(-q * .25, -.48, 0, .10, .205 * lerp(1, fat, .4), 10); g.pop(); } };
export function mini(lo) {
  const g = new Geo(420); g.id = 2; g.rd = 0; g.m(0x6b5568, K.enam, .3); g.rod([0, -1.9, -.05], [0, -.9, -.05], .07, 4); const N = lo ? 10 : 18, at = (r, i, z) => [Math.sin(-i / N * TAU) * r, Math.cos(-i / N * TAU) * r, z];
  for (let i = 0; i < N; i++) { g.rd = 255; g.m(0xffffff, K.lamp, 1.15); g.tri3([0, 0, .02], at(.84, i, .02), at(.84, i + 1, .02)); g.rd = 0; g.m(0xfffaf3, K.lamp, 1.5); g.quad(at(.84, i, .02), at(.98, i, .05), at(.98, i + 1, .05), at(.84, i + 1, .02)); g.m(0x5b2a55, K.enam, .3); g.quad(at(.98, i, .05), at(1.05, i, .0), at(1.05, i + 1, .0), at(.98, i + 1, .05)); g.quad(at(1.05, i, 0), at(1.05, i, -.10), at(1.05, i + 1, -.10), at(1.05, i + 1, 0)); g.tri3([0, 0, -.10], at(1.05, i + 1, -.10), at(1.05, i, -.10)); }
  g.push(0, -.06, 0); flat(g, .055, .98, 0x3a1838, K.enam, .2, .30, 1.25); g.pop(); return g.build();
}
// 独立した人の店：はさみに結んだ、あなたの店の色の糸（金の糸も1本）
export function bow(lo) {
  const g = new Geo(1400), T = lo ? 4 : 6; g.id = 2; const col = i => { g.rd = i === 1 ? 0 : 255; g.m(i === 1 ? GD : 0xffffff, i === 1 ? K.metal : K.enam, 1); }; g.push(0, .02, .125, 0, 0, .70);
  for (let i = 0; i < 4; i++) { col(i); g.push(0, -.075 + i * .046, 0, 0, PI / 2 + .10 * (i & 1 ? 1 : -1)); g.tor(0, 0, 0, .118, .027, lo ? 8 : 12, T, 1.05); g.pop(); } g.pop();
  // 蝶むすび
  for (const s of [-1, 1]) for (let j = 0; j < 2; j++) { col(j); g.push(s * (.175 - j * .02), .06 + j * .045, .24 + j * .015, 0, 0, s * (.42 + j * .30)); g.tor(0, 0, 0, .125 - j * .015, .030 - j * .006, lo ? 9 : 14, T, 1.35); g.pop(); const P = []; for (let k = 0; k <= 7; k++) { const u = k / 7; P.push([s * (.02 + u * (.20 + j * .16) + Math.sin(u * 6 + j * 2) * .035), .02 - u * (.86 - j * .16), .23 + j * .02 - u * .02]); } g.line(P, .030 - j * .008, T); }
  col(0); g.sph(0, .035, .25, .062, .052, .05, 7, 5); return g.build();
}
// 地図のピン（丸い窓に、はさみ）・AIの玉・玉をまわる輪
export function pin() { const g = new Geo(1500); g.id = 2; g.rd = 255; g.m(0xffffff, K.enam, 1.1); g.lat(0, 0, 0, [[.001, 0], [.075, .14], [.19, .40], [.31, .66], [.365, .86], [.335, 1.03], [.235, 1.16], [.11, 1.225], [.001, 1.24]], 20); g.rd = 0; g.m(0xfffaf4, K.enam, 1); g.sph(0, .86, .235, .255, .255, .17, 16, 8); g.rd = 255; g.push(0, .845, 0); flat(g, .415, .31, 0xffffff, K.enam, .7, .28, 1.2); g.pop(); return g.build(); }
export function orb() { const g = new Geo(1200), B = ICO[2], n0 = g.nv; g.id = 2; g.rd = 0; for (const p of B.p) { const k = clamp(.5 + p[1] * .42 + p[0] * .28); g.m((lerp(0x5a, 0xe0, k) | 0) << 16 | (lerp(0x7c, 0x62, k) | 0) << 8 | (lerp(0xf2, 0xd8, k) | 0), K.enam, 1.3); g.v(p[0], p[1], p[2], p[0], p[1], p[2], 0, 0); } for (const t of B.t) g.tri(n0 + t[0], n0 + t[1], n0 + t[2]); return g.build(); }
export function halo() { const g = new Geo(900); g.id = 2; g.rd = 255; g.m(0xffffff, K.enam, 1.6); g.push(0, 0, 0, 0, PI / 2); g.tor(0, 0, 0, 1, .020, 48, 6); g.pop(); return g.build(); }
// 予約サイトの一覧が出る、大きなスマホ（高さ1）
export function phone() {
  const g = new Geo(900), W = .272, H = .5, R = .052, P = (w, h, r) => { const o = []; for (const [x, y, a] of [[w - r, h - r, 0], [-w + r, h - r, 1], [-w + r, -h + r, 2], [w - r, -h + r, 3]]) for (let i = 0; i <= 5; i++) { const t = (a + i / 5) * PI / 2; o.push([x + Math.cos(t) * r, -(y + Math.sin(t) * r)]); } return o; };
  g.id = 2; g.rd = 0; g.push(0, 0, 0, 0, PI / 2); g.m(0xd9b06a, K.metal); g.ext(P(W, H, R), -.030, .006); g.m(0x120c14, K.enam, .1); g.poly(P(W - .008, H - .008, R - .006), .008); g.pop(); const a = W - .016, b = H - .016; g.m(0xffffff, K.phone, 1); g.quad([-a, -b, .0095], [a, -b, .0095], [a, b, .0095], [-a, b, .0095], 0, 1, 1, 0); g.m(0x120c14, K.enam, .1); g.quad([-.055, H - .040, .0105], [.055, H - .040, .0105], [.055, H - .024, .0105], [-.055, H - .024, .0105]); return g.build();
}
