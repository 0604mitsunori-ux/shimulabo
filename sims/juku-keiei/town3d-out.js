// 塾の街：街の外の続き（まっすぐのびる道・線路・川・家なみ・木・ビル）と、ずっと遠くの街の灯り。敷地の番号は 0（出し入れしない）
import { THREE, Geo, K, LF, rng, clamp, lerp, TAU } from './town3d-geo.js';
import { HX, HZ, WTY } from './town3d-plan.js';
import { walls } from './town3d-hoshi.js';
export const OX = 46, OZ = 42;                       // 家を建てる所まで（この外は、遠くの灯りだけ）
const F = .60, WALL = [0xd9d3c6, 0xc9c5bb, 0xe3e0d8, 0xb8b2a6, 0xc4cad0, 0xb39f86, 0xd2c2a8], ROOF = [0x39424f, 0x47403a, 0x51453d, 0x36444c, 0x57403a, 0x424e5a], CS = .2, GW = Math.ceil(OX * 2 / CS), GH = Math.ceil(OZ * 2 / CS);

export function outside(pl, B, lite) {
  const g = new Geo(60000), near = [], keep = { g: B.g, walls: B.walls, r: B.r, lamps: B.lamps.length, glow: B.glow.length, doors: B.doors.length }, r = rng(pl.seed * 97 + 5), rr = (a, b) => a + r() * (b - a), pk = a => a[r() * a.length | 0], ub = pl.urban, el = B.el, D = pl.brd, wl = [], hs = [], lamps = [], occ = new Uint8Array(GW * GH);
  // ふさがっている所の地図
  const cell = (x0, z0, x1, z1, f) => { const a = Math.floor((x0 + OX) / CS), b = Math.floor((x1 + OX) / CS), c = Math.floor((z0 + OZ) / CS), d = Math.floor((z1 + OZ) / CS); for (let j = c; j <= d; j++) for (let i = a; i <= b; i++) if (f(i, j) === false) return false; return true; }, mark = (x0, z0, x1, z1) => cell(x0, z0, x1, z1, (i, j) => { if (i >= 0 && j >= 0 && i < GW && j < GH) occ[j * GW + i] = 1; }), free = (x0, z0, x1, z1) => cell(x0, z0, x1, z1, (i, j) => i >= 0 && j >= 0 && i < GW && j < GH && !occ[j * GW + i]);
  mark(-HX - .15, -HZ - .15, HX + .15, HZ + .15);
  // 川（桜の土手まで）と線路
  const rv = [[Math.min(D.rv[0], D.rv[1]), Math.max(D.rv[0], D.rv[1]), -1], [Math.min(D.rv[2], D.rv[3]), Math.max(D.rv[2], D.rv[3]), 1]]; for (const [a, b, s] of rv) mark(a - 1.0, s < 0 ? -OZ : HZ, b + 1.0, s < 0 ? -HZ : OZ - .1);
  D.rail.forEach((z, i) => {
    const s = i ? 1 : -1, x0 = s * HX, L = OX + 6 - HX, cx = x0 + s * L / 2; mark(Math.min(x0, x0 + s * L), z - 1.6, Math.max(x0, x0 + s * L), z + 1.6); g.rd = 90;
    if (el) { g.m(0xb9b5ac, K.conc); g.box(cx, el - .22, z, L, .22, 2.25, { nc: L, nd: 2, nf: .3, skip: '' }); for (const q of [-1, 1]) g.box(cx, el, z + q * 1.10, L, .20, .06, { nc: L }); g.m(0xa39f95, K.conc); for (let x = 1.5; x < L; x += 3) g.box(x0 + s * x, 0, z, .34, el - .22, 1.5, { skip: 'dt' }); } else { g.m(0x5c564e, K.conc); g.box(cx, 0, z, L, .03, 2.5, { nc: L, nd: 2 }); }
    for (const t of [-.55, .55]) for (const q of [-.19, .19]) { g.m(0x8e8a86); g.box(cx, el + .03, z + t + q, L, .035, .035); } for (let x = 1; x < L; x += 3) { g.m(0x6c757c); for (const q of [-1, 1]) g.rod([x0 + s * x, el ? el - .1 : 0, z + q * 1.16], [x0 + s * x, el + 1.32, z + q * 1.16], .026, 3); g.rod([x0 + s * x, el + 1.26, z - 1.16], [x0 + s * x, el + 1.26, z + 1.16], .018, 3); }
  });
  // 道：街からまっすぐ続く道と、横切る道。明かりの丸は K.road の面が自分で描く（3.4 ごと・左右かわりばんこ）
  const RD = [], road = (hz, p, a, b, w, y) => { const q = w / 2; if (a > b) [a, b] = [b, a]; g.m(0xffffff, K.road, q); if (hz) g.quad([a, y, p + q], [b, y, p + q], [b, y, p - q], [a, y, p - q], a, -1, b, 1); else g.quad([p + q, y, b], [p + q, y, a], [p - q, y, a], [p - q, y, b], b, -1, a, 1); RD.push({ hz, p, a, b, w }); if (hz) mark(a, p - q, b, p + q); else mark(p - q, a, p + q, b); };
  for (const [k, s] of [['l', -1], ['r', 1]]) for (const o of D[k]) road(true, o.p, s * (HX - .9), s * OX, o.w, .010); for (const [k, s] of [['t', -1], ['b', 1]]) for (const o of D[k]) road(false, o.p, s * (HZ - .9), s * OZ, o.w, .014);
  for (const s of [-1, 1]) { [[6.6, .98], [13.4, 1.5], [20.2, .98]].forEach(([d, w]) => road(false, s * (HX + d), -OZ, OZ, w, .018)); [[6.2, .98], [12.6, 1.5], [19.2, .98]].forEach(([d, w]) => road(true, s * (HZ + d), -OX, OX, w, .022)); }
  for (const q of RD) for (let i = Math.ceil(q.a / 3.4 - .5); (i + .5) * 3.4 < q.b; i++) { const u = (i + .5) * 3.4, sd = ((i % 2) + 2) % 2 < 1 ? 1 : -1, t = q.p - sd * (q.w / 2 + .05), x = q.hz ? u : t, z = q.hz ? t : u; if (Math.abs(x) < HX && Math.abs(z) < HZ) continue; lamps.push([x, z]); if (Math.abs(x) < HX + 8 && Math.abs(z) < HZ + 8) { g.m(0x3d474f); g.rod([x, 0, z], [x, 1.18, z], .022, 3); g.m(0xffe2b4, K.lamp, 2); g.box(x, 1.17, z, .10, .07, .10, { skip: '' }); } }
  // 川の橋（横切る道の下）
  for (const q of RD) if (q.hz && Math.abs(q.p) > HZ) for (const [a, b, s] of rv) if (s * q.p > 0) { g.m(0x9b978e, K.conc); g.box((a + b) / 2, -.17, q.p, b - a + .6, .165, q.w + .1, { nc: 4, nd: 1, nf: .3, skip: 't' }); }
  // 家：壁4まいと、切り妻か平らな屋根
  const house = (x, z, ry, w, d, big) => {
    g.rd = r() * 255 | 0; g.push(x, 0, z, ry); const c = pk(WALL); let h = F * 2;
    if (big) { const n = big, k = n > 4 ? pk([K.office, K.apt, K.ribbon]) : K.apt; h = n * .60; g.m(c, k); g.box(0, 0, 0, w, h, d, { nc: Math.round(w / (k === K.apt ? .74 : .5)), nd: Math.round(d / .5), nf: n, skip: 'dt' }); if (k === K.apt) walls(wl, g, 0, 0, 0, w, h, d, Math.round(w / .74), Math.round(d / .5), n); g.m(0x7c7d7c, K.conc); g.quad([-w / 2, h, d / 2], [w / 2, h, d / 2], [w / 2, h, -d / 2], [-w / 2, h, -d / 2], 0, 0, w, d); g.m(0x9a9a96); g.box(w * .2, h, 0, .5, .34, .4); if (n > 7) { g.m(0xff3020, K.lamp, 1.6); g.box(-w * .3, h, 0, .07, .10, .07, { skip: '' }); hs.push([...g.at(-w * .3, h + .1, 0)]); } }
    else {
      g.m(c, K.house); g.box(0, 0, 0, w, h, d, { nc: 2, nd: 2, nf: 2, skip: 'dt' }); walls(wl, g, 0, 0, 0, w, h, d, 2, 2, 2); const rc = pk(ROOF);
      if (r() < .74) { const tn = r() < .5, W = tn ? d : w, E = tn ? w : d, t = rr(.30, .44), o = .10, y = h - t * o / (E / 2); g.push(0, 0, 0, tn ? Math.PI / 2 : 0); g.m(rc, K.kawara); g.quad([-W / 2 - o, y, E / 2 + o], [W / 2 + o, y, E / 2 + o], [W / 2 + o, h + t, 0], [-W / 2 - o, h + t, 0], 0, 0, W, E * .6); g.quad([W / 2 + o, y, -E / 2 - o], [-W / 2 - o, y, -E / 2 - o], [-W / 2 - o, h + t, 0], [W / 2 + o, h + t, 0], 0, 0, W, E * .6); g.m(c); g.tri3([-W / 2, h, -E / 2], [-W / 2, h, E / 2], [-W / 2, h + t, 0]); g.tri3([W / 2, h, E / 2], [W / 2, h, -E / 2], [W / 2, h + t, 0]); g.pop(); }
      else { g.m(0x868f9c); g.box(0, h, 0, w + .02, .07, d + .02); }
    }
    g.pop(); const s = Math.abs(Math.sin(ry)) > .5; B.big.push([x, z, s ? d : w, s ? w : d, h + .2]); };
  const put = (x, z, ry, w, d, big, m = .10) => { const s = Math.abs(Math.sin(ry)) > .5, a = (s ? d : w) / 2 + m, b = (s ? w : d) / 2 + m; if (!free(x - a, z - b, x + a, z + b)) return 0; mark(x - a, z - b, x + a, z + b); house(x, z, ry, w, d, big); return 1; };
  // 手前の家：街の中の家と同じ作り（庭・へい・車・木）。くわしいのは、カメラに近い所だけ
  const fine = (x, z, ry) => { const s = Math.abs(Math.sin(ry)) > .5, a = (s ? 1.95 : 1.55) / 2, b = (s ? 1.55 : 1.95) / 2; if (!free(x - a, z - b, x + a, z + b)) return 0; mark(x - a, z - b, x + a, z + b); const n = { i0: g.ni, w0: wl.length }; g.push(x, 0, z, ry); B.house(0, 1.5, 1.92); g.pop(); n.i1 = g.ni; n.w1 = wl.length; near.push(n); B.big.push([x, z, 1.35, 1.35, 1.35]); return 1; };
  if (!lite) { B.g = g; B.walls = wl; B.r = rng(pl.seed * 51 + 3); for (const q of RD) for (const s of [-1, 1]) for (let u = q.a + .5; u < q.b - 1.6;) { const v = q.p + s * (q.w / 2 + .20 + .975), x = q.hz ? u + .775 : v, z = q.hz ? v : u + .775; if (z > HZ && z < HZ + 9.5 && Math.abs(x) < HX + 4 && r() < .88 && fine(x, z, q.hz ? (s > 0 ? Math.PI : 0) : s > 0 ? -Math.PI / 2 : Math.PI / 2)) u += 1.62; else u += .30; } B.g = keep.g; B.walls = keep.walls; B.r = keep.r; B.lamps.length = keep.lamps; B.glow.length = keep.glow; B.doors.length = keep.doors; }
  // 高い建物：都会ほど多い。遠くにかたまりで立つと、街の形が出る
  if (ub > .4) { const n = Math.round(lerp(6, 30, (ub - .4) / .6)), C = [[-HX - 12, -HZ - 8], [HX + 9, -HZ - 12], [-6, -HZ - 15], [HX + 13, -4]]; for (let i = 0, k = 0; i < 260 && k < n; i++) { const c = C[i % 4], x = c[0] + rr(-9, 9), z = c[1] + rr(-6, 6); k += put(x, z, r() < .5 ? 0 : Math.PI / 2, rr(1.7, 2.7), rr(1.4, 1.9), Math.round(rr(4, lerp(6, 13, ub))), .3); } }
  // 田んぼ：いなかほど多い
  if (ub < .55) { const n = Math.round(lerp(90, 0, ub / .55)); for (let i = 0; i < n; i++) { const w = rr(3, 5.6), d = rr(2.6, 4.6), x = rr(-OX + 3, OX - 3), z = rr(-OZ + 3, OZ - 3); if (!free(x - w / 2, z - d / 2, x + w / 2, z + d / 2)) continue; mark(x - w / 2, z - d / 2, x + w / 2, z + d / 2); g.rd = r() * 255 | 0; g.m(0x7a7048, K.field); g.quad([x - w / 2 + .1, .008, z + d / 2 - .1], [x + w / 2 - .1, .008, z + d / 2 - .1], [x + w / 2 - .1, .008, z - d / 2 + .1], [x - w / 2 + .1, .008, z - d / 2 + .1], 0, 0, w, d); } }
  const dn = (lite ? .55 : 1) * lerp(.55, 1, clamp(ub * 1.6)); for (const q of RD) for (const s of [-1, 1]) for (let u = q.a + rr(.6, 1.2); u < q.b - .6;) { const w = rr(1.12, 1.48), d = rr(.98, 1.24), v = q.p + s * (q.w / 2 + .42 + d / 2 + r() * .16), x = q.hz ? u + w / 2 : v, z = q.hz ? v : u + w / 2; if (r() < dn) { const big = r() < .035 + ub * .05 ? 3 + (r() * 2 | 0) : 0; put(x, z, q.hz ? (s > 0 ? Math.PI : 0) : s > 0 ? -Math.PI / 2 : Math.PI / 2, big ? w + .9 : w, big ? 1.3 : d, big); } u += w + rr(.28, .85); }
  // 道から1本おくの家（すきまをうめる）
  for (let i = 0; i < (lite ? 300 : 1500); i++) { const x = rr(-OX + 1, OX - 1), z = rr(-OZ + 1, OZ - 1); if (r() < dn) put(x, z, pk([0, 0, Math.PI, Math.PI / 2]), rr(1.12, 1.42), rr(.98, 1.2), 0, .16); }
  // 木：川ぞいの桜と、家のあいだ
  const tree = (x, z, s, ty) => { g.rd = r() * 255 | 0; g.m(0x5a463a); g.rod([x, 0, z], [x, .5 * s, z], .04 * s, 3); g.m(0xffffff); const q = !lite && z > HZ - 4 && z < HZ + 12 ? 1 : 0; g.blob(x, .84 * s, z, .42 * s, .36 * s, ty, r() * 9, q); if (q) for (let i = 0; i < 2; i++) { g.m(0xffffff); g.blob(x + rr(-.24, .24) * s, (.68 + r() * .2) * s, z + rr(-.24, .24) * s, .29 * s, .23 * s, ty, r() * 9, 1); } };
  for (const [a, b, s] of rv) for (let i = 0; i < 9; i++) for (const x of [a - .55, b + .55]) { const z = s * lerp(HZ + 1.2, OZ - 1, (i + .5) / 9) + rr(-.4, .4); if (RD.some(q => q.hz && Math.abs(q.p - z) < .9)) continue; tree(x + rr(-.1, .1), z, rr(1.0, 1.3), LF.sakura); }
  for (let i = 0, n = 0; i < 900 && n < (lite ? 40 : 170); i++) { const x = rr(-OX + .6, OX - .6), z = rr(-OZ + .6, OZ - .6); if (!free(x - .35, z - .35, x + .35, z + .35)) continue; mark(x - .3, z - .3, x + .3, z + .3); tree(x, z, rr(.8, 1.35), pk([LF.zelkova, LF.green, LF.green, LF.conifer])); n++; }
  for (let i = 0; i < g.nv; i++) if (g.P[i * 3 + 1] < .03 && g.N[i * 4 + 1] < 60 && g.M[i * 4] !== K.road) g.C[i * 4 + 3] = 130; return { g, wl, near, lamps, red: hs };
}

// 川の続き：水面と護岸（ground の形に足す）。奥は、遠くまで
export function riverOut(g, pl) {
  const D = pl.brd, M = 8; for (const [x0, x1, s] of [[D.rv[0], D.rv[1], -1], [D.rv[2], D.rv[3], 1]]) {
    const a = Math.min(x0, x1), b = Math.max(x0, x1), Z = s < 0 ? [-HZ, -OZ, -150] : [HZ, OZ, 60]; for (let i = 0; i < 2; i++) {
      const z0 = Math.max(Z[i], Z[i + 1]), z1 = Math.min(Z[i], Z[i + 1]), n0 = g.nv; g.m(0xffffff, 32); for (const z of [z0, z1]) for (let k = 0; k <= M; k++) { const t = k / M; g.v(lerp(a, b, t), WTY, z, 0, 1, 0, Math.min(t, 1 - t), z / 38); } for (let k = 0; k < M; k++) { const p = n0 + k, q = p + M + 1; g.tri(p, p + 1, q + 1); g.tri(p, q + 1, q); }
      g.m(0xaaa79e, 33); const y0 = WTY - .1, l = (z0 - z1) * .5; g.quad([a, y0, z0], [a, y0, z1], [a, 0, z1], [a, 0, z0], 0, 0, l, .5); g.quad([b, y0, z1], [b, y0, z0], [b, 0, z0], [b, 0, z1], 0, 0, l, .5); }
  }
}

// ずっと遠くの街の灯り（動かない・描くのは1回）と、街の外の街灯のにじみ。板の種類 7＝画素で大きさを決める 8＝世界の大きさ
export function farDots(pl, O, uv, lite) {
  const r = rng(pl.seed * 31 + 9), rr = (a, b) => a + r() * (b - a), P = [], S = [], C = [], U = [], ub = pl.urban, put = (x, y, z, w, m, c, a, u) => { P.push(x, y, z, r()); S.push(w, w, m, 1); C.push(...c, a); U.push(...u); }, CO = () => { const q = r(); return q < .60 ? [1, .60, .25] : q < .84 ? [1, .84, .58] : q < .96 ? [.68, .84, 1] : [1, .22, .12]; };
  for (const [x, z] of O.lamps) put(x, 1.2, z, .95, 8, [1, .70, .36], .62, uv('glow')); for (const [x, y, z] of O.red) put(x, y + .05, z, .8, 8, [1, .12, .05], .8, uv('glow'));
  const N = Math.round((lite ? 160 : 620) * lerp(.35, 1.15, ub)), one = (x, z) => { if (Math.abs(x) < OX + .5 && Math.abs(z) < OZ + .5) return; const d = Math.hypot(x, z), t = r(); put(x, t < .82 ? rr(.4, 1.5) : rr(1.5, 7) * ub + .8, z, rr(3.2, 6.2) * (r() < .06 ? 1.6 : 1), 7, CO(), rr(.45, 1) * Math.exp(-d / 420), uv('soft')); };
  for (let i = 0; i < N * .45; i++) { const a = r() * TAU, R = 48 * Math.exp(r() * 2.35); one(Math.sin(a) * R, -Math.cos(a) * R); }
  // 道にそった灯りの列
  for (let i = 0, n = 0; i < 90 && n < N * .55; i++) { const a = r() * TAU, R = 52 * Math.exp(r() * 2.0), x = Math.sin(a) * R, z = -Math.cos(a) * R, b = (r() < .5 ? 0 : TAU / 4) + rr(-.2, .2) + .3, L = rr(24, 80), st = rr(3.4, 6) * (1 + R / 160); for (let k = 0; k < L; k += st) { one(x + Math.cos(b) * k + rr(-.3, .3), z + Math.sin(b) * k + rr(-.3, .3)); n++; } }
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-.5, -.5, 0, .5, -.5, 0, .5, .5, 0, -.5, .5, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); for (const [k, a] of [['iP', P], ['iS', S], ['iC', C], ['iU', U]]) g.setAttribute(k, new THREE.InstancedBufferAttribute(new Float32Array(a), 4)); g.instanceCount = P.length / 4; g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 900); return g;
}
