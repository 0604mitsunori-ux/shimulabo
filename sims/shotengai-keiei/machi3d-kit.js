// まちの3D：建物を作る道具（窓つきのかべ・かわら屋根・平らな屋根・車・木の場所）。模様は hito3d-tex.js、印 K はシェーダーと同じ番号
import { Geo, T, rng, clamp, lerp } from './hito3d-geo.js';
const { abs, min, max, hypot, floor, round, cos, sin, PI } = Math;
export const K = { FLAT: 0, WIN: 1, MAN: 2, OFF: 3, SHOP: 4, ROOF: 5, GRD: 6, ROAD: 7, LAMP: 8, SIGN: 9, VAULT: 10, WATER: 11, LEAF: 12, GLS: 13, SCH: 14, FRAME: 15, TABLE: 16, LINE: 17, RAIL: 18, BULB: 19, FLOOR: 20, NEON: 21, BARK: 22, CAR: 23, BLINK: 24 };
export const Y0 = .06, RY = [0, PI / 2, PI, -PI / 2];
// 看板の絵の場所（1024の絵の中の四角）
export const AT = { riv: i => [(i % 2) * 512, (i >> 1) * 64, 512, 64], moji: i => [i % 12 * 84 + 4, 390, 80, 80], plate: [0, 480, 1024, 96], byoin: [0, 584, 256, 72], yaku: [260, 584, 256, 72], eki: [520, 584, 160, 72], haiso: [684, 584, 340, 72], yu: [0, 660, 72, 100], tokei: [80, 660, 96, 96], pat: [184, 660, 96, 96], hako: [288, 660, 96, 96], jinja: [392, 660, 160, 60] };
export const uvOf = r => [r[0] / 1024, r[1] / 1024, (r[0] + r[2]) / 1024, (r[1] + r[3]) / 1024];
export class Kit extends Geo {
  constructor(cap = 90000) { super(cap); this.pid = 0; this.tree = []; this.lit = []; this.R = rng(9); this.m('flat', 0xffffff); }
  m(t, c, o) { super.m(t, c, o); this.q.id = this.pid & 255; this.q.sn = ((this.pid >> 8) + .2) / 255; return this; }
  id(n) { this.pid = n; return this; }
  // 四角1枚（左下・右下・右上・左上）
  q4(a, b, c, d, n, uv = [0, 0, 1, 1]) { const i = this.v(...a, ...n, uv[0], uv[1]); this.v(...b, ...n, uv[2], uv[1]); this.v(...c, ...n, uv[2], uv[3]); this.v(...d, ...n, uv[0], uv[3]); this.tri(i, i + 1, i + 2); this.tri(i, i + 2, i + 3); return this; }
  // 地面に平らな板
  flat(x0, z0, x1, z1, y) { const s = 1 / this.q.s; return this.q4([x0, y, z1], [x1, y, z1], [x1, y, z0], [x0, y, z0], [0, 1, 0], [x0 * s, z1 * s, x1 * s, z0 * s]); }
  // 窓つきのかべ4枚。uv は「窓の何こ目」。skip 1左 2右 4奥 8手前
  wall(x, y, z, w, h, d, { cw = .44, ch = .46, skip = 0, nx = max(1, round(w / cw)), nz = max(1, round(d / cw)), ny = max(1, round(h / ch)) } = {}) {
    const o = floor(this.R() * 50), v0 = floor(this.R() * 20) * 8, X0 = x - w / 2, X1 = x + w / 2, Z0 = z - d / 2, Z1 = z + d / 2, Y = y + h, a = v0, b = v0 + ny;
    if (!(skip & 8)) this.q4([X0, y, Z1], [X1, y, Z1], [X1, Y, Z1], [X0, Y, Z1], [0, 0, 1], [o, a, o + nx, b]); if (!(skip & 4)) this.q4([X1, y, Z0], [X0, y, Z0], [X0, Y, Z0], [X1, Y, Z0], [0, 0, -1], [o + 60, a, o + 60 + nx, b]);
    if (!(skip & 2)) this.q4([X1, y, Z1], [X1, y, Z0], [X1, Y, Z0], [X1, Y, Z1], [1, 0, 0], [o + 120, a, o + 120 + nz, b]); if (!(skip & 1)) this.q4([X0, y, Z0], [X0, y, Z1], [X0, Y, Z1], [X0, Y, Z0], [-1, 0, 0], [o + 180, a, o + 180 + nz, b]); return this;
  }
  // 切妻の屋根（むねは x の向き。ax=1 なら z の向き）。y＝のき。gw＝妻のかべの色
  gab(x, y, z, w, d, h, { ov = .09, ax = 0, t = .05, gw = null, rid = true } = {}) {
    this.push(x, y, z, ax ? PI / 2 : 0); if (ax) [w, d] = [d, w]; const W = w / 2 + ov, D = d / 2, e = h / D, Z = D + ov, ye = -ov * e, l = hypot(D, h), n = D / l, m = h / l, s = 1 / this.q.s, L = hypot(Z, h - ye) * s, u = this.R() * 3;
    this.q4([-W, ye, Z], [W, ye, Z], [W, h, 0], [-W, h, 0], [0, n, m], [u, L, u + 2 * W * s, 0]); this.q4([W, ye, -Z], [-W, ye, -Z], [-W, h, 0], [W, h, 0], [0, n, -m], [u, L, u + 2 * W * s, 0]);
    const c = [this.cr, this.cg, this.cb]; this.cr *= .72; this.cg *= .72; this.cb *= .72; this.q4([-W, ye - t, Z], [W, ye - t, Z], [W, ye, Z], [-W, ye, Z], [0, 0, 1]); this.q4([W, ye - t, -Z], [-W, ye - t, -Z], [-W, ye, -Z], [W, ye, -Z], [0, 0, -1]);
    for (const k of [1, -1]) for (const j of [1, -1]) { const A = [k * W, ye - t, j * Z], Bq = [k * W, h - t, 0], C = [k * W, h, 0], E = [k * W, ye, j * Z]; k * j > 0 ? this.q4(A, Bq, C, E, [k, 0, 0]) : this.q4(Bq, A, E, C, [k, 0, 0]); }
    [this.cr, this.cg, this.cb] = c; if (rid) this.bb(-W, h - .02, -.04, W, h + .035, .04, 0, 4); if (gw !== null) { this.m('kabe', gw, { s: 1.6, r: .9 }); for (const k of [1, -1]) { const X = k * w / 2, a = this.v(X, 0, D, k, 0, 0, 0, 0), b = this.v(X, 0, -D, k, 0, 0, 1, 0), c2 = this.v(X, h, 0, k, 0, 0, .5, 1); k > 0 ? this.tri(a, b, c2) : this.tri(b, a, c2); } } return this.pop();
  }
  // 寄棟（四方へ下がる屋根）
  hip(x, y, z, w, d, h, { ov = .1, t = .05 } = {}) {
    this.push(x, y, z, w < d ? PI / 2 : 0); if (w < d) [w, d] = [d, w]; const W = w / 2 + ov, D = d / 2 + ov, r = max(0, W - D), l = hypot(D, h), n = D / l, m = h / l, s = 1 / this.q.s, L = l * s;
    this.q4([-W, 0, D], [W, 0, D], [r, h, 0], [-r, h, 0], [0, n, m], [0, L, 2 * W * s, 0]); this.q4([W, 0, -D], [-W, 0, -D], [-r, h, 0], [r, h, 0], [0, n, -m], [0, L, 2 * W * s, 0]); for (const k of [1, -1]) { const a = this.v(k * W, 0, D, k * m, n, 0, 0, L), b = this.v(k * W, 0, -D, k * m, n, 0, 2 * D * s, L), c = this.v(k * r, h, 0, k * m, n, 0, D * s, 0); k > 0 ? this.tri(a, b, c) : this.tri(b, a, c); }
    this.cr *= .72; this.cg *= .72; this.cb *= .72; this.bb(-W, -t, -D, W, -.001, D, 0, 8 | 4); this.cr /= .72; this.cg /= .72; this.cb /= .72; if (r > .1) this.bb(-r, h - .02, -.035, r, h + .035, .035, 0, 4); return this.pop();
  }
  // 平らな屋根（ふちの立ち上がり）
  par(x, y, z, w, d, c = 0xb9b4a8, c2 = null, h = .09, t = .05) { this.m('road', c, { s: 2, r: .95 }); this.flat(x - w / 2 + t, z - d / 2 + t, x + w / 2 - t, z + d / 2 - t, y); this.m('kabe', c2 ?? c, { s: 1.6, r: .9 }); const X = w / 2, Z = d / 2; this.bb(x - X, y - .02, z + Z - t, x + X, y + h, z + Z, 0, 4).bb(x - X, y - .02, z - Z, x + X, y + h, z - Z + t, 0, 4).bb(x - X, y - .02, z - Z + t, x - X + t, y + h, z + Z - t, 0, 4 | 16 | 32).bb(x + X - t, y - .02, z - Z + t, x + X, y + h, z + Z - t, 0, 4 | 16 | 32); return this; }
  // 看板（表だけ／両面）
  sign(x, y, z, w, h, r, ry = 0, both = 0, e = 1) { this.push(x, y, z, ry); this.m('flat', 0xffffff, { k: K.SIGN, e, r: .5 }); const u = uvOf(r); for (const s of both ? [0, PI] : [0]) { this.push(0, 0, 0, s); this.q4([-w / 2, -h / 2, .012], [w / 2, -h / 2, .012], [w / 2, h / 2, .012], [-w / 2, h / 2, .012], [0, 0, 1], [u[0], u[3], u[2], u[1]]); this.pop(); } return this.pop(); }
  // とまっている小さな車。長さは z の向き
  car(x, y, z, ry, c, van = 0) { this.push(x, y, z, ry, 0, 0, .92); this.m('flat', c, { r: .3, k: K.CAR }); if (van) this.bb(-.17, .07, -.36, .17, .40, .36, .03, 4); else { this.bb(-.165, .07, -.36, .165, .20, .36, .03, 4); this.m('flat', 0x20262e, { r: .15, k: K.CAR }); this.bb(-.135, .19, -.23, .135, .31, .15, .035, 4); this.m('flat', c, { r: .3, k: K.CAR }); this.bb(-.12, .305, -.18, .12, .32, .10, 0, 4); } this.m('flat', 0x15171a, { r: .8 }); for (const s of [-1, 1]) this.bb(-.175, 0, s * .22 - .07, .175, .13, s * .22 + .07, .03, 8 | 4); return this.pop(); }
  // 木を植える [x, y, z, 大きさ, 種（0 ふつう 1 さくら 2 とがった木 3 松）]
  tr(x, z, s = 1, k = 0, y = Y0) { const p = this.at(x, y, z); this.tree.push([p[0], p[1], p[2], s, k, this.R(), this.pid]); return this; }
  // 明かり [x, z, 広がり, r,g,b, 強さ, 番号, いつもつく?]
  li(x, z, r, c, i, y = 0) { const p = this.at(x, y, z); this.lit.push([p[0], p[2], r, c, i, this.pid]); return this; }
  // 街灯
  lamp(x, z, h = 1.3, c = 0xfff0cf, r = 2.2, i = 1) { this.m('flat', 0x4a5258, { r: .6, me: .3 }); this.rod([x, Y0, z], [x, h, z], .018, 4); this.m('flat', c, { k: K.LAMP, e: 3 }); this.sph(x, h + .03, z, .055, .05, .055, 6, 4); return this.li(x, z, r, c, i); }
}
