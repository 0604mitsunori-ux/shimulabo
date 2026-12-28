// 温泉街：場所ごとの地形・川や海・道・宿の置き場・木・灯り・人の通り道を決める（計算だけで、絵は作らない）。1＝およそ4メートル
// 水ぎわからの遠さ D(x,z)（陸が＋、水が−）を1つ決めれば、石垣・道・灯り・人の道は、同じ遠さの線（iso）をたどって作れる
import { rng, hash, clamp, lerp, smooth, vnoise, fbm, PI, TAU } from './toi3d-core.js';

export const BX = { x0: -46, x1: 46, z0: -78, z1: 36 };
// 宿の種類ごとの大きさ（はば・奥ゆき・高さ）と、置ける場所の大きさ（1 小 2 中 3 大）
export const KD = { me: [7.6, 4.8, 4.8, 2], big: [9.0, 3.6, 9.6, 3], chain: [8.0, 4.2, 5.8, 3], biz: [4.4, 3.6, 8.6, 3], old: [7.0, 4.4, 5.4, 2], min: [4.2, 3.4, 3.0, 1], lux: [7.6, 5.2, 2.2, 1], gai: [6.6, 4.2, 3.8, 2], ruin: [8.4, 3.4, 8.2, 3], guest: [4.4, 3.8, 3.3, 1] };
const rot = (x, z, a) => [x * Math.cos(a) + z * Math.sin(a), z * Math.cos(a) - x * Math.sin(a)], smax = (a, b, k) => { const h = clamp(.5 + .5 * (a - b) / k); return lerp(b, a, h) + k * h * (1 - h); }, smin = (a, b, k) => -smax(-a, -b, k);

// ---- 場所ごとの形
const LOC = {
  // 谷川の両岸に宿
  kawa(q, sd) {
    const a = q() * 6, b = q() * 6, c = q() * 6, bd = q() < .5 ? -1 : 1, xr = z => 1.5 * Math.sin(z * .072 + a) + .7 * Math.sin(z * .17 + b) + bd * smooth(-26, -74, z) * 9 - (1.5 * Math.sin(a) + .7 * Math.sin(b)) * .6, hw = z => 2.45 + .35 * Math.sin(z * .19 + c) - .9 * smooth(-36, -74, z);
    const D = (x, z) => Math.abs(x - xr(z)) - hw(z), H = (x, z) => { const d = D(x, z), n = fbm(x * .06 + sd, z * .06), far = smooth(-46, -78, z); return .30 * Math.max(0, d - 9) + .42 * Math.max(0, d - 19) * (.7 + n) + (n - .5) * 2.2 * smooth(9, 18, d) + far * smooth(1, 9, d) * (7 + 9 * n) + .05 * Math.max(0, d - 2.5) * smooth(12, 30, z); };
    const S = (s, z, cap, d = 3) => ({ s, z, cap, d, riv: 1 }), at = (s, d, z) => [xr(z) + s * (hw(z) + d), z];
    return { D, H, wy: -1.15, bed: -1.9, wall: 1, xr, hw, at, flow: 1,
      iso: [[1, 32, 1], [-1, 32, 1]].map(([s, z]) => ({ x: at(s, 0, z)[0], z, dx: 0, dz: -1, len: 108 })),
      slots: [S(1, 1.2, 2), S(-1, 2.2, 2), S(1, -9.4, 3), S(-1, -8.6, 3), S(1, 12.2, 1, 8.6), S(-1, 13.0, 1, 8.2), S(1, -20, 3), S(-1, -19.4, 3), S(-1, -5, 2, 15.5), S(1, -13.5, 2, 16), S(1, -31.5, 3), S(-1, -31, 3), S(-1, -21, 2, 16.5), S(1, -27, 2, 17), S(-1, -43, 3), S(1, -44, 3)],
      bridges: [[6.6, 1], [-14.4, 0], [-36.5, 0]].map(([z, m]) => ({ z, m })), props: [['soto', -1, 8.0, 3.0], ['ashi', 1, 11.0, 2.7], ['yagura', -1, -3.4, 1.3], ['shop', 1, -4.6, 3.0], ['shateki', -1, -13.9, 3.0], ['shop', -1, 18.6, 3], ['bus', 1, 16.3, 3.0], ['shop', 1, -14.9, 3], ['yagura', 1, -25.6, 1.2], ['noda', 1, 7.3, 2.8], ['niwa', 1, 20.8, 3.2], ['niwa', -1, 14.6, 3.6], ['mushi', -1, 22.6, 3.2]],
      shrine: { a: at(-1, 12, -13), b: at(-1, 24, -26) }, tree: [.62, 1, 0], cam: { n: [1.0, 10.6, 32, .262, .03, 40], w: [1.2, 9.4, 30, .232, .04, 33] } };
  },
  // 山の中：谷の小川、坂の途中に宿がぽつんぽつん
  yama(q, sd) {
    const a = q() * 6, b = q() * 6, xr = z => -2.6 + 2.4 * Math.sin(z * .058 + a) + .7 * Math.sin(z * .16 + b) - 2.4 * Math.sin(a) * .5, hw = z => .95 + .2 * Math.sin(z * .3), D = (x, z) => Math.abs(x - xr(z)) - hw(z), step = (y, h, s) => { const k = Math.floor(y / h), f = y / h - k; return (k + smooth(.5 - s, .5 + s, f)) * h; };
    const H = (x, z) => { const d = D(x, z), n = fbm(x * .055 + sd, z * .055), y = Math.max(0, d - 1.6) * (.20 + .10 * n) + Math.max(0, d - 15) * .40 + Math.max(0, -z + 4) * .085 * smooth(0, 9, d) + (n - .5) * 2.6 * smooth(2, 10, d); return -1.5 * smooth(3.4, .4, d) + step(Math.max(0, y), 1.5, .34) + smooth(-48, -78, z) * smooth(0, 10, d) * (10 + 11 * n) - .5 * Math.max(0, d - 14) * smooth(8, 26, z) * .4; };
    const at = (s, d, z) => [xr(z) + s * (hw(z) + d), z];
    return { D, H, wy: -2.9, bed: -3.4, wall: 0, xr, hw, at, flow: 1, natural: 1,
      iso: [1, -1].map(s => ({ x: at(s, 0, 32)[0], z: 32, dx: 0, dz: -1, len: 108 })),
      slots: [[6.8, 1.6, 2, -.42], [-9.6, 4.2, 2, .5], [10.6, -9.5, 3, -.5], [-11.0, -7.4, 3, .55], [13.8, 8.6, 1, -.6], [-13.8, 13.2, 1, .5], [6.2, -18.5, 3, -.3], [-9.2, -19, 3, .4], [16.8, -20.5, 2, -.55], [-19.5, -13.5, 2, .6], [12.0, -31.5, 3, -.4], [-13.4, -31, 3, .4], [-21, -27, 2, .5], [22.5, -33, 2, -.5], [2.6, -41, 3, -.1], [-8, -46, 3, .2]].map(([x, z, cap, ry]) => ({ x, z, cap, ry })),
      bridges: [[-2.2, 2]].map(([z, m]) => ({ z, m })), props: [['yagura', 3.4, -5.2, -.4], ['ashi', 1.9, 8.8, -.5], ['shop', -5.4, 10.2, .5], ['bus', 3.4, 13.4, -.4], ['soto', -5.6, -1.6, .6], ['yagura', -4.6, -13.4, .4], ['noda', 5.2, 6.6, -.35], ['niwa', 6.2, 17.6, -.3], ['mushi', -5.2, 15.2, .35]].map(([k, x, z, ry]) => [k, x, z, ry, 'xy']),
      shrine: { a: [-14.5, -1], b: [-24, -9] }, tree: [.70, 1.25, 1], others: .62, taki: { z: -24, h: 4.4 }, wz: z => 4.4 * smooth(-23.1, -24.9, z), cam: { n: [-.4, 12.0, 31, .270, .03, 41], w: [.2, 10.6, 30, .235, .04, 34] } };
  },
  // 入り江と坂：手前と両わきが陸、奥は沖まで海
  umi(q, sd) {
    const a = q() * 6, b = q() * 6, zf = x => 2.4 + 1.3 * Math.sin(x * .13 + a) - 1.3 * Math.sin(a) + 1.2 * smooth(6, 0, Math.abs(x)), xl = z => 13.4 + 1.6 * Math.sin(z * .13 + b) - 3.6 * smooth(-18, -44, z), xr = z => 12.6 + 1.5 * Math.sin(z * .15 + a) - 5.0 * smooth(-12, -32, z);
    const D = (x, z) => smax(smax(z - zf(x), smin(-x - xl(z), z + 47, 6), 5), smin(x - xr(z), z + 36, 6), 5), H = (x, z) => { const d = D(x, z), n = fbm(x * .06 + sd, z * .06), w = smooth(8, 21, Math.abs(x)); return (.36 * Math.max(0, d - 3.4) * w + .30 * Math.max(0, d - 13) * w + (n - .5) * 1.8 * smooth(4, 12, d) * w) * (1 - .55 * smooth(9, 30, z)); };
    return { D, H, wy: -.85, bed: -2.4, wall: 1, sea: 1,
      iso: [{ x: -40, z: -46.4, dx: 1, dz: .05, len: 170 }],
      slots: [[8.4, 9.4, 2, -.24], [-4.6, 9.8, 2, .10], [17.0, -1.0, 3, -.62], [-17.8, -1.4, 3, .62], [18.6, 11.6, 1, -.4], [-15.4, 12.0, 1, .35], [17.8, -11.6, 3, -.7], [-18.4, -12.2, 3, .7], [22.8, -7.4, 2, -.7], [-23.6, -7.2, 2, .75], [15.6, -21.6, 3, -.7], [-17.6, -22.8, 3, .7], [-23, -18.4, 2, .7], [21, -17, 2, -.7], [-15.4, -33.4, 3, .6], [-20.6, -30, 3, .7]].map(([x, z, cap, ry]) => ({ x, z, cap, ry })),
      bridges: [], props: [['port', 1.2, 0, 0], ['yagura', -10.6, 6.0, .3], ['ashi', 5.8, 17.4, -.12], ['yagura', -4.6, 17.0, .2], ['shop', -10.6, 12.6, .3], ['bus', 9.8, 15.4, -.25], ['soto', 13.6, 4.4, -.6], ['shateki', -11.6, 3.0, .7], ['light', 7.6, -33.6, 0], ['yagura', 14.0, -6.4, -.6], ['noda', -2.6, 20.0, .22], ['niwa', 9.4, 20.0, -.2], ['niwa', -9.2, 19.4, .2], ['mushi', -8.6, 15.9, .22]].map(([k, x, z, ry]) => [k, x, z, ry, 'xy']),
      shrine: { a: [-20.5, 1.5], b: [-29, -4] }, tree: [.45, .8, 2], cam: { n: [1.8, 12.4, 35, .285, .02, 40], w: [1.6, 11.0, 34, .250, .02, 33] } };
  },
  // 湖のまわり。奥に山、むこう岸から左の山へロープウェー
  mizu(q, sd) {
    const a = q() * 6, b = q() * 6, D = (x, z) => { const X = (x + 1) / 21, Z = (z + 19) / 19.5, t = Math.atan2(X, Z); return (Math.hypot(X, Z) - 1 - .07 * Math.sin(t * 3 + a) - .035 * Math.sin(t * 7 + b)) * 19; }, H = (x, z) => { const d = D(x, z), n = fbm(x * .055 + sd, z * .055), w = smooth(9, 24, Math.abs(x + 1)), far = smooth(-30, -60, z), bk = 1 - .70 * smooth(-32, -48, z) * smooth(33, 16, Math.abs(x + 2)); return (.24 * Math.max(0, d - 4) * w + .34 * Math.max(0, d - 11) * w) * bk + (n - .5) * 2 * smooth(4, 12, d) * w + far * smooth(0, 16, d) * (6 + 17 * n) * bk - .10 * Math.max(0, d - 10) * smooth(8, 30, z) * w; };
    let rz = -30; while (D(-8, rz) < 3.6 && rz > -52) rz -= .1;
    return { D, H, wy: -.55, bed: -2.2, wall: 0, natural: .5, lake: 1, rope: { a: [-8, rz], b: [-26, rz - 13] },
      iso: [{ x: -1, z: 2.0, dx: -1, dz: 0, len: 132, loop: 1 }],
      slots: [[7.6, 8.2, 2, -.24], [-6.4, 8.8, 2, .2], [19.4, 0, 3, -.62], [-21.2, -1.0, 3, .62], [17.2, 13.6, 1, -.35], [-16.6, 13.4, 1, .35], [23.6, -10.6, 3, -.85], [-25.2, -11.4, 3, .85], [26.4, .6, 2, -.7], [-28.4, -4.2, 2, .75], [24.0, -21.6, 3, -.8], [-25.4, -22.4, 3, .8], [-29.6, -16, 2, .8], [29.8, -15.4, 2, -.8], [-20.6, -33.2, 3, .55], [18.6, -34, 3, -.5]].map(([x, z, cap, ry]) => ({ x, z, cap, ry })),
      others: .78, bridges: [], props: [['pier', -.4, 1.2, 0], ['rope', -8, rz, .16], ['shop', 13.6, 5.4, -.5], ['yagura', -12.6, 4.0, .4], ['ashi', 5.4, 17.2, -.12], ['yagura', -5.0, 16.8, .2], ['shop', -13.0, 8.6, .4], ['bus', 10.4, 14.8, -.25], ['soto', 14.0, 9.6, -.5], ['shateki', -17.6, 5.6, .6], ['noda', -2.8, 20.0, .22], ['niwa', 9.0, 20.0, -.2], ['niwa', -9.6, 19.4, .2], ['mushi', -9.0, 15.9, .22]].map(([k, x, z, ry]) => [k, x, z, ry, 'xy']),
      shrine: { a: [-25, 6], b: [-34, 0] }, tree: [.35, 1, 3], cam: { n: [.6, 12.6, 35, .285, -.01, 40], w: [.6, 11.2, 34, .250, -.01, 33] } };
  },
  // 城下町：堀割と石垣、まっすぐな通り、白壁の蔵。奥に石垣の上の小さなやぐら
  machi(q, sd) {
    const a = q() * 6, xr = z => -1.4 + .5 * Math.sin(z * .06 + a), hw = z => 1.65 * smooth(-43.4, -40.6, z), D = (x, z) => Math.abs(x - xr(z)) - hw(z), H = (x, z) => { const n = fbm(x * .06 + sd, z * .06), e = Math.hypot((x - 9) / 17, (z + 55) / 12), far = smooth(-60, -78, z), sideL = smooth(24, 44, Math.abs(x)); return 5.4 * smooth(1.15, .72, e) + far * (4 + 9 * n) + sideL * (2 + 7 * n) * smooth(30, 0, z); };
    const at = (s, d, z) => [xr(z) + s * (hw(z) + d), z], S = (s, z, cap, d = 3) => ({ s, z, cap, d, riv: 1, ry: -s * .34 });
    return { D, H, wy: -1.05, bed: -1.7, wall: 1, xr, hw, at, flow: 1, slow: 1, grid: 1,
      iso: [1, -1].map(s => ({ x: at(s, 0, 32)[0], z: 32, dx: 0, dz: -1, len: 74.5 })),
      slots: [S(1, 2, 2), S(-1, 3, 2), S(1, -10.4, 3), S(-1, -9.4, 3), S(1, 12.8, 1, 8.8), S(-1, 13.4, 1, 8.6), S(1, -21.6, 3), S(-1, -20.8, 3), S(1, -4, 2, 14.5), S(-1, -3, 2, 14.5), S(1, -33, 3), S(-1, -32.4, 3), S(1, -16, 2, 14.5), S(-1, -15, 2, 14.5), S(-1, -44, 3), S(1, -28, 2, 14.5)],
      bridges: [[7.4, 1], [-15.6, 0], [-27, 0], [-38.4, 0]].map(([z, m]) => ({ z, m })), props: [['soto', -1, 8.6, 3], ['ashi', 1, 11.4, 2.8], ['yagura', -1, -2.4, 1.5], ['shop', 1, -4.4, 3], ['shateki', -1, -14.8, 3], ['bus', 1, 16.6, 3.0], ['shop', -1, 19.2, 3], ['yagura', 1, -27.2, 1.4], ['noda', 1, 7.6, 2.9], ['niwa', 1, 21.0, 3.2], ['mushi', -1, 14.9, 3.4], ['yagurat', 9, -53, 0, 'xy']],
      shrine: null, tree: [.30, .55, 4], cam: { n: [1.0, 10.8, 32, .265, .03, 40], w: [1.2, 9.6, 30, .235, .04, 33] } };
  },
};

export class Plan {
  constructor(loc = 'kawa', seed = 7) {
    this.loc = loc; this.seed = seed; const R = this.R = rng(seed * 131 + loc.length * 17 + loc.charCodeAt(0)); const L = this.L = LOC[loc](R, seed * 1.37 % 50); this.D = L.D; this.wy = L.wy;
    // 地面の高さ。水の中は底、水ぎわは石垣（すぐ上がる）か、なだらかな岸
    this.H = (x, z) => { const d = L.D(x, z), w = L.natural ? (L.natural < 1 ? 2.2 : 2.6) : .34, u = L.wz ? L.wz(z) : 0; if (d <= 0) return L.natural ? lerp(L.bed, L.wy + .02, smooth(-2.4, 0, d)) + u : L.bed; const h = L.H(x, z); return d < w ? lerp(L.natural ? L.wy + .02 + u : L.bed, h, smooth(0, w, d)) : h; };
    this.oc = new Uint8Array(200 * 240); this.B = BX; this._iso(); this._slots(); this._props(); this._small(); this._roads(); this._main(); this._cut(); this._lamps(); this._trees();
  }
  // ふさがっている所の地図（0.5きざみ）
  _o(x, z) { return (clamp((x - BX.x0) * 2, 0, 199) | 0) + (clamp((z - BX.z0) * 2, 0, 239) | 0) * 200; }
  mark(x, z, r, v = 1) { for (let a = -r; a <= r; a += .5) for (let b = -r; b <= r; b += .5) if (a * a + b * b <= r * r) this.oc[this._o(x + a, z + b)] = v; }
  rect(x, z, w, d, ry, v = 1) { for (let a = -w / 2; a <= w / 2 + .01; a += .45) for (let b = -d / 2; b <= d / 2 + .01; b += .45) { const [p, q] = rot(a, b, ry); this.oc[this._o(x + p, z + q)] = v; } }
  free(x, z, w, d, ry) { for (let a = -w / 2; a <= w / 2 + .01; a += .5) for (let b = -d / 2; b <= d / 2 + .01; b += .5) { const [p, q] = rot(a, b, ry); if (this.oc[this._o(x + p, z + q)]) return false; } return true; }
  grad(x, z) { const e = .08, a = (this.D(x + e, z) - this.D(x - e, z)) / (2 * e), b = (this.D(x, z + e) - this.D(x, z - e)) / (2 * e), l = Math.hypot(a, b) || 1; return [a / l, b / l, l]; }
  // 水ぎわから d の遠さの線をたどる
  iso(d, k = 0, st = .8) { const I = this.L.iso[k]; let x = I.x, z = I.z, px = I.dx, pz = I.dz; const P = []; for (let i = 0, n = I.len / st; i < n; i++) { for (let j = 0; j < 3; j++) { const g = this.grad(x, z), e = (this.D(x, z) - d) / g[2]; x -= g[0] * clamp(e, -1.5, 1.5); z -= g[1] * clamp(e, -1.5, 1.5); } if (x < BX.x0 || x > BX.x1 || z < BX.z0 || z > BX.z1) { if (P.length > 6) break; } else P.push([x, z]); const g = this.grad(x, z); let tx = -g[1], tz = g[0]; if (tx * px + tz * pz < 0) { tx = -tx; tz = -tz; } px = tx; pz = tz; x += tx * st; z += tz * st; if (I.loop && i > 20 && Math.hypot(x - P[0][0], z - P[0][1]) < st * 1.1) { P.push([...P[0]]); break; } } return P; }
  _iso() { this.shore = this.L.iso.map((_, k) => this.iso(0, k)); }
  // 大きな宿の置き場。0番＝自分の宿
  _slots() { const L = this.L; this.slots = L.slots.map((s, i) => { if (!s.riv) return { ...s, i }; const ry = s.ry ?? -s.s * .46; return { ...s, i, ry, x: L.at(s.s, s.d + 4, s.z)[0] }; }); }
  // 種類の大きさに合わせて、置く場所をきっちり決める（道ぞいの宿は、手前の角を道にそろえる）
  place(i, kind) { const s = this.slots[i], [w, d] = KD[kind] || KD.old, L = this.L; let x = s.x, z = s.z; if (s.riv) { const e = w / 2 * Math.cos(s.ry) + d / 2 * Math.abs(Math.sin(s.ry)); x = L.at(s.s, s.d + .25 + e, s.z)[0]; for (let k = 0; k < 8; k++) { let m = 1e9; for (const a of [-1, 0, 1]) for (const b of [-1, 1]) { const [p, q] = rot(a * w / 2, b * d / 2, s.ry); m = Math.min(m, L.D(x + p, z + q)); } if (m >= s.d - .05) break; x += s.s * (s.d - m + .05); } } let y = -9; for (const a of [-.45, 0, .45]) { const [p, q] = rot(a * w, d * .5, s.ry); y = Math.max(y, this.H(x + p, z + q)); } y = Math.max(y, this.H(x, z) - .5, 0) + .10; return { x, y, z, ry: s.ry, w, d }; }
  // まわりの宿 → 置き場。d と ang に近く、大きさの合う所へ
  assign(rivals, old = new Map()) { const S = this.slots, used = new Set([0]), out = new Map(), me = S[0], X = 24; for (const r of rivals) { const k = old.get(r.id); if (k !== undefined && !used.has(k) && k < S.length) { out.set(r.id, k); used.add(k); } } const cs = r => (KD[r.kind] || KD.old)[3]; for (const r of [...rivals].filter(r => !out.has(r.id)).sort((a, b) => cs(b) - cs(a) || String(a.id).localeCompare(String(b.id), 'en', { numeric: true }))) { const c = cs(r), rr = clamp((r.d || 400) / 1500) * 34 + 6, tx = me.x + Math.cos(r.ang || 0) * rr, tz = me.z - 8 + Math.sin(r.ang || 0) * rr; let b = -1, bd = 1e9; S.forEach((s, i) => { if (used.has(i)) return; const e = Math.hypot(s.x - tx, (s.z - tz) * .8) + (s.cap < c ? 60 * (c - s.cap) : (s.cap - c) * 9); if (e < bd) { bd = e; b = i; } }); if (b >= 0) { out.set(r.id, b); used.add(b); } } return out; }
  _props() {
    const L = this.L; this.slots.forEach((s, i) => { const k = i === 0 ? 'me' : s.cap === 3 ? 'big' : s.cap === 2 ? 'old' : 'lux', p = this.place(i, k); this.rect(p.x, p.z, p.w + .7, p.d + 1.0, p.ry); });
    this.props = []; const SZ = { soto: [3.6, 3.0], ashi: [2.8, 1.8], yagura: [1.3, 1.3], shop: [3.4, 2.6], shateki: [3.0, 2.4], bus: [2.6, 1.6], port: [5, 5], light: [2.4, 2.4], pier: [2.4, 6], rope: [3.4, 3.4], yagurat: [5, 4], noda: [2.6, 1.5], niwa: [2.8, 2.1], mushi: [2.2, 1.3] };
    for (const p of L.props) { let k, x, z, ry; if (p[4] === 'xy') [k, x, z, ry] = p; else { const [kk, s, zz, d] = p, q = SZ[kk]; k = kk; z = zz; ry = -s * (kk === 'yagura' ? .4 : .5); x = L.at(s, d + q[0] / 2 * Math.cos(ry) + q[1] / 2 * Math.abs(Math.sin(ry)), z)[0]; } const [w, d] = SZ[k], y = k === 'port' || k === 'pier' ? 0 : Math.max(this.H(x, z), 0) + .04; this.props.push({ k, x, y, z, ry, w, d }); if (k !== 'port' && k !== 'pier' && k !== 'yagurat') this.rect(x, z, w + .5, d + .5, ry); }
    this.bridges = L.bridges.map(({ z, m }) => { const x0 = L.xr(z), h = L.hw(z); if (m === 2) { const a = x0 - h - 4.0, b = x0 + h + 4.0; return { z, m, a: [a, Math.max(this.H(a, z), .4), z], b: [b, Math.max(this.H(b, z), .4), z] }; } return { z, m, a: [x0 - h - .7, .04, z], b: [x0 + h + .7, .04, z] }; }); for (const b of this.bridges) this.rect((b.a[0] + b.b[0]) / 2, b.z, b.b[0] - b.a[0] + 4, 2.4, 0);
    if (L.rope) { const { a, b } = L.rope; for (let i = 3; i <= 40; i++) this.mark(lerp(a[0], b[0], i / 40), lerp(a[1], b[1], i / 40), 1.5); this.mark(b[0], b[1], 2.4); for (let i = 0; i < 5; i++) this.mark(b[0] + i * .7, b[1] + 2 + i * .9, 1.6); }
    if (L.shrine) { const { a, b } = L.shrine, n = 13; for (let i = 0; i <= n; i++) this.mark(lerp(a[0], b[0], i / n), lerp(a[1], b[1], i / n), 1.0); this.mark(b[0], b[1], 2.6); }
  }
  // 自分の宿の前と、まん中の見通し（ここには、小さな宿も高い木も置かない）
  _open(x, z) { const L = this.L; if (L.sea || L.lake) return z > 7 && Math.abs(x) < 13.5; const u = x - L.xr(z), k = L.natural ? 1.5 : 0; return u > 0 ? z > 4 && u < 11.8 + k : z > 9.5 && u > -8.6 - k; }
  // 小さな宿・家・店（80軒まで）。水ぎわから同じ遠さの線にそって並べる
  _small() {
    const L = this.L, R = this.R, C = []; const rows = L.grid ? [] : L.natural === 1 ? [[6.5, 0], [10.5, 1], [15, 1], [19.5, 1]] : L.lake ? [[4.5, 0], [12.4, 1, 1.9], [18.6, 1, 2.6], [25, 1, 3.4]] : [[4.5, 0], [11.4, 1], [15.2, 1], [19.2, 1], [23, 1]];
    for (const [d, up, gap = 0] of rows) this.shore.forEach((_, k) => { const P = this.iso(d, k, .5); let acc = R() * 2; for (let i = 0; i < P.length; i++) { acc += .5; if (acc < 3.3) continue; if (gap && R() < .5) { acc -= gap * R() * 1.6; continue; } const [x, z] = P[i]; if (z > 21 || z < -60 || Math.abs(x) > 40 || this._open(x, z)) continue; const g = this.grad(x, z), f = Math.atan2(-g[0], -g[1]), w = 2.5 + R() * .9, dd = 2.2 + R() * .6; let ry = f; const toCam = Math.atan2(Math.sin(f), Math.cos(f)); ry = clamp(toCam, -.95, .95) * (up ? .75 : .62) + (R() - .5) * (up ? .28 : .10); if (!this.free(x, z, w + .4, dd + .5, ry)) continue; this.rect(x, z, w + .3, dd + .4, ry, 2); C.push({ x, z, ry, w, d: dd, up, r: R() }); acc = 0; } });
    if (L.grid) for (const s of [-1, 1]) for (const [d, dir] of [[4.4, 1], [10.6, -1], [19.0, 1], [23.4, -1]]) for (let z = 20; z > -46; z -= 3.35 + R() * .35) { const x = L.at(s, d, z)[0], w = 2.7 + R() * .4, dd = 2.4 + R() * .5, ry = -s * dir * .30; if (this._open(x, z) || !this.free(x, z, w, dd, ry)) continue; this.rect(x, z, w + .2, dd + .3, ry, 2); C.push({ x, z, ry, w, d: dd, up: d > 9 ? 1 : 0, r: R() }); }
    // まん中に近いものから番号をつける（灯りの数 others は、近い順にともる）
    const me = this.slots[0]; C.sort((a, b) => Math.hypot(a.x - me.x * .3, (a.z - 2) * .55) + a.up * 2 - Math.hypot(b.x - me.x * .3, (b.z - 2) * .55) - b.up * 2); const max = Math.round(80 * (L.others || 1)); this.small = C.slice(0, max); for (const c of C.slice(max)) this.rect(c.x, c.z, c.w, c.d, c.ry, 0);
    for (const c of this.small) { let y = -9; for (const a of [-.5, 0, .5]) { const [p, q] = rot(a * c.w, c.d * .5, c.ry); y = Math.max(y, this.H(c.x + p, c.z + q)); } c.y = Math.max(y, 0) + .06; c.st = c.up ? 1 + (c.r * 2.2 | 0) : 2; }
  }
  _roads() {
    const L = this.L, add = (pts, w, k, o = {}) => { if (pts.length > 3) this.roads.push({ pts, w, k, ...o }); }; this.roads = []; this.paths = []; const y = ([x, z], u = .0) => [x, Math.max(this.H(x, z), .0) + u, z];
    this.shore.forEach((_, k) => { if (L.natural === 1) { const P = this.iso(3.6, k, .8); add(P, 1.5, 0); this.paths.push(this.iso(3.3, k, .7).map(p => y(p, .04)), this.iso(3.9, k, .7).map(p => y(p, .04)).reverse()); } else { add(this.iso(1.55, k, .8), 2.0, 1); this.paths.push(this.iso(1.0, k, .7).map(p => y(p, .04)), this.iso(2.0, k, .7).map(p => y(p, .04)).reverse()); if (!L.grid && !L.sea) add(this.iso(13.4, k, .9), 1.3, 0, { up: 1 }); } });
    if (L.grid) for (const s of [-1, 1]) for (const d of [7.6, 13.0, 21.2]) { const P = []; for (let z = 30; z > -46; z -= .9) P.push(L.at(s, d, z)); add(P, d === 13 ? 1.7 : 1.1, 1); if (d === 13) this.paths.push(P.map(p => y([p[0] + .3, p[1]], .04)), P.map(p => y([p[0] - .3, p[1]], .04)).reverse()); }
    for (const b of this.bridges) { const P = [], n = 26, [x0, y0, z] = b.a, [x1, y1] = b.b, e = 2.2; for (let i = 0; i <= n; i++) { const t = i / n, x = lerp(x0 - e, x1 + e, t), u = clamp((x - x0) / (x1 - x0)); P.push([x, lerp(y0, y1, u) + (b.m === 2 ? -.55 : .42) * 4 * u * (1 - u) + .05, z]); } this.paths.push(P.map(p => [p[0], p[1], p[2] + .28]), P.map(p => [p[0], p[1], p[2] - .28]).reverse()); }
    if (L.lake) add(this.iso(3.0, 0, .8), 1.5, 1), this.paths.length = 0, this.paths.push(this.iso(2.6, 0, .7).map(p => y(p, .04)), this.iso(3.4, 0, .7).map(p => y(p, .04)).reverse());
  }
  _cut() { // 人の道を、見える所だけに切る
    const L = this.L, z0 = L.lake ? -16 : -30, Q = [], W = []; const nb = this.bridges.length * 2, n = this.paths.length; this.paths.forEach((p, i) => { let a = []; const fl = () => { if (a.length > 5) { Q.push(a); W.push(L.sea || L.lake ? (i >= n - 4 ? (i < n - 2 ? 3.4 : 1.7) : 1) : i >= n - nb ? 2.4 : 1); } a = []; }; for (const q of p) { if (q[2] < z0 || q[2] > 27 || Math.abs(q[0]) > 26) fl(); else a.push(q); } fl(); });
    if (!L.sea && !L.lake) for (const p of [...Q].slice(0, Q.length)) { if (Math.abs(p[0][2] - p[p.length - 1][2]) < 12) continue; const a = p.filter(q => q[2] > -9.5 && q[2] < 25); if (a.length > 12) { Q.push(a); W.push(1.5); } } this.paths = Q; this.pw = W;
  }
  _main() { // 入り江・湖だけ：まん中の大通り
    const L = this.L; if (!L.sea && !L.lake) return; const z1 = L.sea ? 5.0 : 4.6, A = [], B = []; for (let z = 33; z > z1; z -= .8) A.push([1.0 + .9 * smooth(8, 24, z), z]); for (let x = -13.2; x < 14.4; x += .8) B.push([x, 13.6 + .3 * Math.sin(x * .3)]); this.roads.push({ pts: A, w: 2.7, k: 1 }, { pts: B, w: 1.9, k: 1 }); const y = (x, z) => [x, Math.max(this.H(x, z), 0) + .04, z]; this.paths.push(A.map(p => y(p[0] + .5, p[1])), A.map(p => y(p[0] - .5, p[1])).reverse(), B.map(p => y(p[0], p[1] + .35)), B.map(p => y(p[0], p[1] - .35)).reverse()); this.mainA = A; this.mainB = B;
  }
  _lamps() { // 道の行灯・橋・石段
    const L = this.L, R = this.R; this.lamps = []; const add = (x, y, z, k, own = -1) => this.lamps.push({ x, y, z, k, own }); this.shore.forEach((_, k) => { const d = L.natural === 1 ? 2.7 : L.lake ? 1.9 : .42, P = this.iso(d, k, .5); let a = 1; for (const [x, z] of P) { a += .5; if (a < 3.4 || z > 24 || z < -62) continue; if (this.bridges.some(b => Math.abs(b.z - z) < 1.3)) continue; a = 0; add(x, Math.max(this.H(x, z), 0), z, 0); } });
    if (this.mainA) { for (let z = 21; z > 5; z -= 3.3) for (const s of [-1, 1]) add(1.0 + .9 * smooth(8, 24, z) + s * 1.62, 0, z, 0); for (const x of [-12.4, -8.8, -5.2, 6.0, 9.6, 13.2]) add(x, 0, 14.85, 0); }
    if (L.grid) for (const s of [-1, 1]) for (let z = 18; z > -44; z -= 5) { const x = L.at(s, 12.0, z)[0]; add(x, 0, z, 0); }
    for (const b of this.bridges) if (b.m !== 2) for (const t of b.m ? [0, .33, .67, 1] : [0, 1]) for (const s of [-1, 1]) add(lerp(b.a[0] + .5, b.b[0] - .5, t), .42 * 4 * t * (1 - t) + .08, b.z + s * (b.m ? .86 : .72), 1);
    if (L.shrine) { const { a, b } = L.shrine; for (let i = 0; i < 7; i++) { const t = i / 6.2, x = lerp(a[0], b[0], t), z = lerp(a[1], b[1], t), dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz); for (const s of [-1, 1]) add(x - dz / l * s * .85, this.H(x, z), z + dx / l * s * .85, 2); } }
  }
  _trees() {
    const L = this.L, R = this.R, T = this.trees = [], [con, den, ty] = L.tree; const put = (x, z, h, k, y) => { const g = y ?? this.H(x, z); T.push({ x, y: g - .08, z, h, k, r: R() }); };
    for (const r of this.roads) for (const [x, z] of r.pts) this.mark(x, z, r.w / 2 + .3, 3);
    const s0 = 1.12 / Math.sqrt(den); for (let z = BX.z1 - 4, k = 1; z > BX.z0; z -= s0 * k) { k = z < -52 ? 1.75 : z < -34 ? 1.28 : 1; const st = s0 * k; for (let x = BX.x0; x < BX.x1; x += st) { const X = x + (R() - .5) * st * .95, Z = z + (R() - .5) * st * .95, d = this.D(X, Z); if (d < (L.natural ? 1.6 : 3)) continue; if (Z > 17 && Math.abs(X) < 15) continue; if (this._open(X, Z) && Math.abs(X - (L.xr ? L.xr(Z) : 0)) < 11.5) continue; const flat = d < (L.grid ? 27 : L.flow && !L.natural && Z < -44 ? 2.2 : 9.5), n = vnoise(X * .16 + 9, Z * .16 + this.seed); if (flat && (L.natural !== 1 || d < 3) && R() > (L.lake ? .10 : .045)) continue; if (L.grid && !flat && this.H(X, Z) < .6 && R() > .3) continue; if (L.sea && Z > 12 && R() > .35) continue; if (R() < .10 + (n < .3 ? .16 : 0)) continue; if (this.oc[this._o(X, Z)]) continue; const c = R() < con + (n - .5) * .9 && !(flat && Z > -20 && L.natural !== 1), h = ((c ? 2.5 : 1.9) + R() * 1.2) * (.55 + .45 * k); put(X, Z, h * (Z > 10 ? .8 : 1), c ? (ty === 2 ? 8 + (R() * 2 | 0) : R() * 4 | 0) : ty === 3 && R() < .5 ? 10 + (R() * 2 | 0) : 4 + (R() * 4 | 0)); } }
    // 水べの並木（桜・もみじ・柳・松）
    this.shore.forEach((_, k) => { if (L.natural === 1) return; let a = R() * 4; const P = this.iso(L.lake ? .9 : .30, k, .5); for (const [x, z] of P) { a += .5; if (a < 5.6 || z > 14 || z < -56 || Math.abs(x) > 40) continue; if (this.lamps.some(l => Math.hypot(l.x - x, l.z - z) < .9) || this.bridges.some(b => Math.abs(b.z - z) < 1.6)) continue; const me = this.slots[0]; if (Math.hypot(x - me.x, z - me.z - 3) < 5) { continue; } a = R() * 2.4; put(x, z, 1.7 + R() * .7, L.sea ? 8 + (R() * 2 | 0) : L.grid && R() < .6 ? 12 + (R() * 2 | 0) : 4 + (R() * 4 | 0), Math.max(this.H(x + .3, z), L.natural ? this.H(x, z) : 0)); } });
  }
}
