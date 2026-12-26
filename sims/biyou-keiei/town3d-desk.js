// 美容室の街：街の模型を置いた机の上の、美容師の道具。大きなはさみ・くし・毛束の見本帳
// どれも、手前（+z）を向いた平らな形で作り、机に寝かせて置く。はさみの刃には左右の印（g.or）があり、ときどきチョキンと動く
import { Geo, K, PI, TAU, rng, lerp, clamp } from './town3d-geo.js';
import { HX, HZ } from './town3d-plan.js';
import { HD } from './town3d-ground.js';
const SV = 0xeef2f7, GD = 0xd0a258, PL = 0x4a1c44, HAIR = [0x3a2826, 0x934c30, 0x8c5560, 0x70757a, 0xa98c68, 0x6f6e4c, 0x4a2648];
// 置き方：[形, 右, 手前, 向き, 大きさ, くらべる時にどける向き(右,手前)]
export const DESK = [['dsci', 4.8, HZ + 6.0, 1.36, 12, 36, 16], ['dcom', HX + 4.4, -5.5, PI / 2 + .07, 7.2, 0, 0], ['dfan', 23.5, -HZ - 4.6, 1.06, 9.6, 0, 0]];
// 道すじにそった管（たいらにつぶせる）
function tube(g, P, R, n, sz = .86) { const n0 = g.nv, W = n + 1; for (let i = 0; i < P.length; i++) { const a = P[Math.max(0, i - 1)], b = P[Math.min(P.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, sx = -(b[1] - a[1]) / l, sy = (b[0] - a[0]) / l; for (let j = 0; j <= n; j++) { const t = j / n * TAU, c = Math.cos(t), s = Math.sin(t); g.v(P[i][0] + sx * c * R[i], P[i][1] + sy * c * R[i], P[i][2] + s * R[i] * sz, sx * c, sy * c, s / sz, j / n, i / P.length); } } for (let i = 0; i < P.length - 1; i++) for (let j = 0; j < n; j++) { const a = n0 + i * W + j; g.tri(a, a + W + 1, a + W); g.tri(a, a + 1, a + W + 1); } }
const bez = (a, b, c, d, n) => Array.from({ length: n + 1 }, (_, i) => { const u = i / n, v = 1 - u; return [0, 1, 2].map(k => a[k] * v * v * v + 3 * b[k] * v * v * u + 3 * c[k] * v * u * u + d[k] * u * u * u); });
const E = t => [-.018 * (1 - t), .110 * (1 - t) ** .60 * (.88 + .5 * t * (1 - t)) + .003, lerp(-.06, .72, t)];

export function dsci() {
  const g = new Geo(6000), n = 20; g.id = 2; g.rd = 0;
  for (const s of [-1, 1]) {
    const z = s > 0 ? .076 : .030, Q = (a, b, c, d) => s > 0 ? g.quad(a, b, c, d) : g.quad(b, a, d, c), F = [[0, .003], [.34, .029], [.50, .036], [.80, .031], [1, .012]]; g.or = s; g.m(SV, K.metal);
    for (let i = 0; i < n; i++) { const A = E(i / n), B = E((i + 1) / n), h0 = 1 - .55 * i / n, h1 = 1 - .55 * (i + 1) / n, at = (e, f, h) => [s * lerp(e[0], e[1], f[0]), e[2], z + f[1] * h]; for (let j = 0; j < 4; j++) Q(at(A, F[j], h0), at(A, F[j + 1], h0), at(B, F[j + 1], h1), at(B, F[j], h1)); Q(at(A, F[4], h0), [s * A[1], A[2], z - .012], [s * B[1], B[2], z - .012], at(B, F[4], h1)); Q([s * A[0], A[2], z - .012], at(A, F[0], h0), at(B, F[0], h1), [s * B[0], B[2], z - .012]); }
    // 柄：金。指の輪は机にねる高さまで下がる
    const p = bez([s * .030, -.035, z + .012], [s * -.045, -.13, z + .010], [s * -.070, -.23, .040], [s * -.166, -.345, .036], 12); g.m(GD, K.metal); tube(g, p, p.map((_, i) => lerp(.050, .031, (i / 12) ** .7)), 10); g.tor(-s * .238, -.470, .036, .138, .033, 44, 10, 1.06); g.m(PL, K.enam, .6); g.tor(-s * .238, -.470, .036, .110, .020, 36, 7, 1.06);
    if (s > 0) { const q = bez([-.330, -.570, .036], [-.365, -.610, .036], [-.385, -.650, .034], [-.440, -.690, .030], 6); g.m(GD, K.metal); tube(g, q, q.map((_, i) => lerp(.026, .014, i / 6)), 8); g.sph(-.443, -.692, .030, .017, .017, .015, 8, 6); }
  }
  g.or = 0; g.m(GD, K.metal); g.push(0, 0, .104, 0, PI / 2); g.cyl(0, -.004, 0, .052, .020, 20); g.cyl(0, .014, 0, .040, .010, 20); g.pop(); g.m(0x5a3b1c, K.metal); g.box(0, -.007, .1285, .062, .014, .002, { skip: 'd' }); return g.build();
}
export function dcom() {
  const g = new Geo(4200), z = .050, n = 26, Y = x => .175 - .045 * x * x, c = 0x331a2e; g.id = 2; g.rd = 0; g.m(c, K.enam, .5);
  for (let i = 0; i < n; i++) { const a = lerp(-1, 1, i / n), b = lerp(-1, 1, (i + 1) / n), ya = Y(a), yb = Y(b); g.quad([a, -.01, z], [b, -.01, z], [b, yb - .022, z], [a, ya - .022, z]); g.quad([a, ya - .022, z], [b, yb - .022, z], [b, yb, z - .018], [a, ya, z - .018]); g.quad([a, ya, z - .018], [b, yb, z - .018], [b, yb, 0], [a, ya, 0]); }
  for (const s of [-1, 1]) { const y = Y(1); s > 0 ? g.quad([1, -.30, z * .8], [1, -.30, 0], [1, y, 0], [1, y, z - .018]) : g.quad([-1, -.30, 0], [-1, -.30, z * .8], [-1, y, z - .018], [-1, y, 0]); }
  const T = []; for (let x = -.955; x < -.02; x += .060) T.push([x, .030]); for (let x = .0; x < .965; x += .031) T.push([x, .0165]); T.push([-.985, .030], [.985, .030]); for (const [x, w] of T) { const l = -.30, b = w * .30, a = w * .5; g.quad([x - b, l, z * .55], [x + b, l, z * .55], [x + a, -.01, z], [x - a, -.01, z]); g.quad([x + b, l, z * .55], [x + b * .8, l, 0], [x + a, -.01, 0], [x + a, -.01, z]); g.quad([x - b * .8, l, 0], [x - b, l, z * .55], [x - a, -.01, z], [x - a, -.01, 0]); }
  g.m(GD, K.metal); for (let i = 1; i < n - 1; i++) { const a = lerp(-1, 1, i / n), b = lerp(-1, 1, (i + 1) / n), ya = Y(a) * .56, yb = Y(b) * .56; g.quad([a, ya, z + .002], [b, yb, z + .002], [b, yb + .011, z + .002], [a, ya + .011, z + .002]); } return g.build();
}
// 毛束の見本帳：7色。金の輪でとめて、扇のように広げる
export const FAN = i => (i - 3) * .235;
export function dfan() {
  const g = new Geo(4200), r = rng(9), nx = 9, ny = 16; g.id = 2;
  for (let i = 0; i < 7; i++) {
    g.push(0, 0, .004 + i * .0055, 0, 0, FAN(i)); g.rd = 20 + i * 24; g.m(HAIR[i], K.hair, 1); const L = .93 + r() * .08, En = Array.from({ length: nx + 1 }, (_, j) => L * (1 - .075 * r() - .05 * (j / nx * 2 - 1) ** 2)), n0 = g.nv;
    for (let k = 0; k <= ny; k++) { const v = k / ny, w = .040 + .026 * Math.sin(PI * clamp(v * 1.06) ** .62) - .010 * v * v, h = .040 * (1 - .45 * v), ox = .020 * Math.sin(v * 6.4 + i * 1.7) * v; for (let j = 0; j <= nx; j++) { const x = j / nx * 2 - 1, q = Math.sqrt(Math.max(0, 1 - x * x)); g.v(ox + x * w, lerp(.17, En[j], v), h * q, x / w * .6, -.02, Math.max(q, .12) / h * .6, j / nx * 9 + i * 13.7, v, 255 * (.55 + .45 * q)); } }
    for (let k = 0; k < ny; k++) for (let j = 0; j < nx; j++) { const a = n0 + k * (nx + 1) + j, b = a + nx + 1; g.tri(a, a + 1, b + 1); g.tri(a, b + 1, b); }
    g.rd = 0; g.m(GD, K.metal); g.box(0, .075, .021, .092, .11, .044, { skip: '' }); g.m(0xfff4e4, K.enam, .8); g.box(0, .100, .045, .060, .060, .002, { skip: 'd' }); g.pop();
  }
  g.rd = 0; g.m(GD, K.metal); g.tor(0, .035, .045, .062, .013, 28, 8); return g.build();
}
// 机に落ちる影の形（絵の中の1ます。線の太さを変えて重ね、ふちをぼかす）。t＝どれだけ太らせるか
export function shape(g, k, t) {
  g.lineJoin = g.lineCap = 'round'; const poly = P => { g.beginPath(); P.forEach(([x, y], i) => i ? g.lineTo(x, -y) : g.moveTo(x, -y)); g.closePath(); g.fill(); if (t > 0) { g.lineWidth = t; g.stroke(); } }, line = (P, w) => { g.lineWidth = w + t; g.beginPath(); P.forEach(([x, y], i) => i ? g.lineTo(x, -y) : g.moveTo(x, -y)); g.stroke(); };
  if (k === 'dsci') for (const s of [-1, 1]) { g.save(); g.rotate(s * .19); const P = []; for (let i = 0; i <= 10; i++) { const e = E(i / 10); P.push([s * e[1], e[2]]); } for (let i = 10; i >= 0; i -= 2) { const e = E(i / 10); P.push([s * e[0], e[2]]); } poly(P); line([[s * .03, -.03], [-s * .05, -.17], [-s * .166, -.345]], .07); g.lineWidth = .062 + t; g.beginPath(); g.ellipse(-s * .238, .470, .146, .138, 0, 0, TAU); g.stroke(); if (s > 0) line([[-.33, -.57], [-.44, -.69]], .035); g.restore(); }
  else if (k === 'dcom') { poly([[-1, -.02], [1, -.02], [1, .13], [.5, .165], [0, .175], [-.5, .165], [-1, .13]]); for (let x = -.98; x <= .99; x += .056) line([[x, 0], [x, -.29]], .018); }
  else for (let i = 0; i < 7; i++) { g.save(); g.rotate(-FAN(i)); line([[0, .06], [0, .18]], .09); line([[0, .22], [0, .90]], .105); g.restore(); }
}
// 絵のますの1辺が、形の大きさで何倍か・真ん中の高さ
export const SHB = { dsci: [1.80, .01], dcom: [2.36, -.06], dfan: [2.05, .50] };
