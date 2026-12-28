// 温泉街：人（浴衣）・湯けむり・飛ぶもの・合図の光・名札・空の番付板
import { THREE, PI, TAU, clamp, lerp, smooth, rng, V3, mix3 } from './toi3d-core.js';
import { Geo } from './toi3d-geo.js';
import { Kit } from './town3d-kit.js';
import { K } from './town3d-gl.js';
import { inst } from './town3d-set.js';
import { paintLab, labUV, LW, LH, BW, BH } from './town3d-tex.js';
import { uvR } from './toi3d-set.js';
const BIG = new THREE.Sphere(V3(), 999);

// ---- 人。たけ＝1 の形（体の部分の番号：0 はだ 1 かみ 2 浴衣 3 帯 4,5 足 6 灯りの棒 7 手さげの灯り 8 かさ 9 羽織 10 結いがみ）
export function manGeo(L) {
  const g = new Geo(900), m = k => g.m(0xffffff, k), n = L ? 5 : 6; m(2); g.lat(0, 0, 0, [[.128, .05], [.118, .30], [.108, .52], [.122, .66], [.092, .785]], n, 1.16, .80); m(3); g.lat(0, 0, 0, [[.117, .485], [.119, .575]], n, 1.17, .83);
  for (const s of [-1, 1]) { m(2); g.log([s * .110, .755, 0], [s * .165, .46, .045], .048, 4, { r2: .066 }); m(s < 0 ? 4 : 5); g.bx(s * .052, 0, .02, .062, .055, .15, 0, { skip: 'db' }); }
  m(0); g.sph(0, .885, .008, .066, .080, .070, L ? 5 : 7, 4); m(1); { const N = L ? 5 : 7; g.push(0, .885, -.010, 0, -.24); g.lat(0, 0, 0, [[.072, -.012], [.076, .026], [.050, .074], [.001, .092]], N, 1, 1.05); g.pop(); } m(10); g.sph(0, .955, -.058, .034, .030, .034, 5, 3);
  m(9); g.lat(0, 0, 0, [[.150, .40], [.138, .60], [.108, .790]], n, 1.18, .90); for (const s of [-1, 1]) g.log([s * .120, .765, 0], [s * .175, .49, .045], .058, 4, { r2: .078 });
  m(7); g.lat(.175, .30, .20, [[.032, 0], [.052, .07], [.032, .14]], 5); m(8); g.lat(-.12, .97, .06, [[.30, 0], [.16, .085], [.004, .125]], L ? 6 : 9); m(6); g.log([.165, .47, .06], [.175, .45, .20], .008, 3); g.log([-.13, .50, .06], [-.12, 1.08, .06], .008, 3);
  return g.build();
}
export function people(P, k, sit, L) {
  const R = rng(P.seed * 5 + 9), Q = [], n = L ? 70 : 205, len = P.paths.map(p => { let l = 0; for (let i = 1; i < p.length; i++) l += Math.hypot(p[i][0] - p[i - 1][0], p[i][2] - p[i - 1][2]); return l; }), w = len.map((l, i) => l * (P.pw?.[i] || 1)), W = w.reduce((a, b) => a + b, 0);
  for (let i = 0; i < n; i++) { let r = R() * W, p = 0; while (p < w.length - 1 && r > w[p]) r -= w[p++]; const s = (.30 + .26 * R()) * (R() < .1 ? .01 : 1), o = (R() - .5) * .42, f = R(), th = (i + .5) / n, tw = R() < .45, a = R(); for (let j = 0; j < (tw ? 2 : 1); j++) Q.push([[p, f + j * .006 / Math.max(1, len[p] / 40), s, o + (j ? .30 : 0)], [(a + j * .377) % 1, .555 + .07 * R() - (j ? .02 : 0), th, 0], [0, 0, 0, -99]]); }
  (sit || []).forEach(([x, y, z, ry], i) => Q.push([[0, 0, 0, 0], [R(), .56 + .04 * R(), .06 + i * .075, 1], [x, y, z, ry]])); Q.sort((a, b) => a[1][2] - b[1][2]);
  const q = inst({ iA: Q.flatMap(v => v[0]), iB: Q.flatMap(v => v[1]), iC: Q.flatMap(v => v[2]) }); for (const nm of ['position', 'aN', 'aM']) q.setAttribute(nm, k.getAttribute(nm).clone()); q.setIndex(k.index.clone()); q.boundingSphere = BIG; q.th = Q.map(v => v[1][2]); return q;
}
// ---- 湯けむり。ST＝Kit.st の並び [x,y,z,粒,大きさ,のぼる速さ,濃さ,散らばり,寿命,番号]
export function steamGeo(P, ST, L) {
  const R = rng(P.seed + 77), A = [], E = [], F = []; let s = 0; const q = L ? .4 : 1; for (const [x, y, z, n0, sz, up, op, sp, lf, id] of ST) { const n = Math.max(2, Math.round(n0 * q)); for (let i = 0; i < n; i++) { A.push(x, y, z, 0); E.push(++s * .6180, (i + R()) / n, lf * (.8 + .4 * R()), sz * (.75 + .5 * R())); F.push(up * (.8 + .4 * R()), op * (.7 + .6 * R()) / Math.sqrt(q), sp, id < 16 ? id : 99); } }
  // 川霧・谷のもや
  const l = P.L, m = L ? 20 : 54; for (let i = 0; i < m; i++) { let x, z, y = P.wy + .30; if (l.flow) { z = 16 - i / m * 70; x = l.xr(z) + (R() - .5) * 4; y += l.wz ? l.wz(z) : 0; } else { z = (l.sea ? 1 : 2) - R() * 38; x = (R() - .5) * 26; } const far = smooth(-8, -46, z); A.push(x, y + far * 1.6, z, 1); E.push(++s * .6180, R(), 16 + 10 * R(), 4.5 + 6 * far + 2.5 * R()); F.push(.03, .13 + .10 * far, 2.5 + 5 * far, 99); }
  if (l.taki) for (let i = 0; i < 26; i++) { const z = l.taki.z + 1.4; A.push(l.xr(z), P.wy + .2, z, 0); E.push(++s * .618, R(), 3.4 + R(), 1.5 + R()); F.push(.35, .26, 1.4, 99); }
  return inst({ iA: A, iE: E, iF: F });
}
export const flyGeo = n => { const R = rng(11), A = []; for (let i = 0; i < n; i++) A.push(R(), (i + .5) / n, R(), R()); return inst({ iE: A }); };
export const hanaGeo = n => { const R = rng(12), A = []; for (let i = 0; i < n; i++) A.push(i % 3, R(), R(), R()); return inst({ iE: A }); };

// ---- 合図の光（毎コマ、ならべ直す）。形：0 丸い光 1 光の柱 2 輪 3 きらめき 4 湯の玉 5 四角 6 丸
export class Sprites {
  constructor(n = 640) { this.n = n; const g = this.g = inst({ iP: new Float32Array(n * 4), iS: new Float32Array(n * 4), iC: new Float32Array(n * 4) }); this.a = ['iP', 'iS', 'iC'].map(k => { const a = g.getAttribute(k); a.setUsage(THREE.DynamicDrawUsage); return a; }); this.c = 0; }
  begin() { this.c = 0; } // 向き：0 画面に向く 1 立つ柱 2 地面
  add(x, y, z, w, h, sh, col, a, or = 0, rot = 0) { if (this.c >= this.n || a <= .003) return; const i = this.c++ * 4, [p, s, c] = this.a; p.array[i] = x; p.array[i + 1] = y; p.array[i + 2] = z; p.array[i + 3] = rot; s.array[i] = w; s.array[i + 1] = h; s.array[i + 2] = or; s.array[i + 3] = sh; c.array[i] = col[0]; c.array[i + 1] = col[1]; c.array[i + 2] = col[2]; c.array[i + 3] = a; }
  // 2つの点のあいだに、細い光のすじ（点をならべる）
  beam(a, b, w, col, al, n = 14, t = 0) { for (let i = 0; i < n; i++) { const u = (i + (t % 1)) / n; this.add(lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u), w, w, 0, col, al * Math.sin(u * PI)); } }
  end() { this.g.instanceCount = this.c; for (const a of this.a) a.needsUpdate = true; }
}
// ---- 名札（画面の上に、そのまま重ねる）。位置は px
export class Labels {
  constructor(n = 24) { this.n = n; this.g = inst({ iP: new Float32Array(n * 4), iU: new Float32Array(n * 4), iC: new Float32Array(n * 4) }); this.a = ['iP', 'iU', 'iC'].map(k => { const a = this.g.getAttribute(k); a.setUsage(THREE.DynamicDrawUsage); return a; }); this.k = new Map(); this.w = new Map(); this.c = 0; }
  paint(cv, i, o) { const key = JSON.stringify(o); if (this.k.get(i) === key) return false; this.k.set(i, key); this.w.set(i, paintLab(cv, i, o)); return true; }
  begin() { this.c = 0; }
  // 札 i を、(x,y)＝下の真ん中に、幅 w で
  add(i, x, y, w, a, br = 1) { if (this.c >= this.n || a < .01) return; const k = this.c++ * 4, [p, u, c] = this.a, h = w * LH / LW; p.array.set([x - w / 2, y - h, w, h], k); u.array.set(labUV(i), k); c.array.set([a, br, 0, 0], k); }
  // 札と宿をつなぐ細い線
  line(x, y0, y1, a) { if (this.c >= this.n || a < .01) return; const k = this.c++ * 4, [p, u, c] = this.a; p.array.set([x - 1.5, Math.min(y0, y1), 3, Math.abs(y1 - y0)], k); u.array.set([0, 0, 0, 0], k); c.array.set([a, 1, 1, 0], k); }
  end() { this.g.instanceCount = this.c; for (const a of this.a) a.needsUpdate = true; }
}
// ---- 空の番付板：高さ1の大きさで作り、画面のあいた所に合わせてのばす。横＝BW/BH
export function board(L) {
  const g = new Geo(6000), k = new Kit(g, 255, 5, L), A = BW / BH, W = A, H = 1, C = 0x7a4f2e; k.b(0, -.5, -.045, W + .03, H + .02, .05, 0xd9b988, K.hino, { skip: '' }); g.m(0xe8cfa0, K.tag, .42); g.quad4([-W / 2, -.5, -.014], [W / 2, -.5, -.014], [W / 2, .5, -.014], [-W / 2, .5, -.014], [[0, 1], [1, 1], [1, 0], [0, 0]], [0, 0, 1]); for (const s of [-1, 1]) { k.b(s * (W / 2 + .035), -.74, 0, .075, 1.36, .085, C, K.wood, { skip: '', g: 'y', bv: .008 }); k.b(0, s * .52 - .028, .005, W + .22, .056, .08, C, K.wood, { skip: '', g: 'x', bv: .008 }); }
  k.roof(0, .60, 0, W + .46, .42, .16, { t: 1, c: 0x4f5860, gi: .10, rr: .022, th: .028, wc: 0x5a3a24 }); for (const s of [-1, 1]) { g.m(0xffb070, K.paper, 1.7); const x = s * (W / 2 + .155); g.lat(x, .16, .06, [[.036, 0], [.060, .05], [.064, .13], [.060, .21], [.036, .26]], 10); g.m(0x1d120c, K.plain); g.cyl(x, .42, .06, .038, .02, 10); g.cyl(x, .145, .06, .038, .018, 10); g.log([x, .44, .06], [x, .55, .03], .005, 3); k.b(x - s * .06, .54, .03, .16, .022, .022, C, K.wood, { skip: '' }); } return g.build();
}
// ゴンドラ（ロープウェー）
export function gondola() { const g = new Geo(1200), k = new Kit(g, 255, 3, 0); k.b(0, -.62, 0, .52, .20, .36, 0xb8432e, K.lacq, { bv: .04, skip: '' }); k.b(0, -.42, 0, .50, .24, .34, 0x1d2428, K.glass, { bv: .03, skip: '' }); k.b(0, -.40, 0, .505, .20, .30, 0xffd9a0, K.neon, { e: .9, skip: 'td' }); k.b(0, -.18, 0, .53, .07, .37, 0xf0e8d6, K.lacq, { bv: .02, skip: '' }); for (const x of [-.25, .25]) for (const z of [-.17, .17]) k.b(x, -.44, z, .03, .28, .03, 0xf0e8d6, K.lacq, { skip: 'dt' }); g.m(0x5a5f62, K.metal); g.log([0, -.12, 0], [0, .06, 0], .022, 5); g.bx(0, .02, 0, .24, .05, .05, .01); return g.build(); }
