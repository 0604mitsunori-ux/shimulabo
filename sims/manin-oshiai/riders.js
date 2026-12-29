// 満員電車 3D：計算の中の1人ずつを、本物の体つきの人にうつす（立つ人・すわる人・乗ってくる人・おりる人）
import { THREE, V3, damp } from '../../assets/cine/core.js';
import { Folk, look, stand, seated, walk, up, A0, PI, TAU } from './folk.js';
const H = Math.hypot, cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), wa = a => Math.atan2(Math.sin(a), Math.cos(a)), hs = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
export const mx = (a, b, k) => typeof a === 'number' ? a + (b - a) * k : Array.isArray(a) ? a.map((q, i) => mx(q, b[i] ?? q, k)) : a && typeof a === 'object' ? Object.fromEntries(Object.keys(a).map(n => [n, b[n] == null ? a[n] : mx(a[n], b[n], k)])) : a;
export class Riders {
  constructor(c, M, folk) { this.c = c; this.M = M; this.f = folk; this.W = new Map(); this.gh = []; this.bq = []; this.bk = null; this.K = M.K; this.straps = []; this.lin = new THREE.Color(); this.lk = 0; }
  X(x) { return this.K.L / 2 * -1 + x; } Z(y) { return this.K.W / 2 - y; }
  init() {
    // すわっている人
    this.S = []; for (const s of [1, -1]) for (let i = 0; i < 7; i++) { const n = 400 + i * 13 + (s > 0 ? 0 : 97), q = hs(n), w = this.f.make(look(n, { glass: hs(n + 5) < .25 })), kind = q < .42 ? 'phone' : q < .56 ? 'book' : q < .78 ? 'nap' : 'lap'; w.gear = kind === 'phone' || kind === 'book' ? kind : null; const P = seated(kind); P.neck = P.neck.slice(); P.neck[1] = (hs(n + 2) - .5) * .3; const ss = .92 + hs(n + 1) * .10, y0 = .527 - .535 * ss * .945; P.fl = { ...P.fl, t: [.105, .085 - y0 / (ss * .945), .40] }; P.fr = { ...P.fr, t: [-.105, .085 - y0 / (ss * .945), .41] }; this.f.pose(w, P); this.S.push({ w, x: .89 + .23 + i * .46, z: s * (1.4 - .205), ry: s > 0 ? PI : 0, s: ss, y0, k: hs(n + 3) }); }
    this.you = this.f.make(look(3, { v: 0, hd: 0, st: 2, jean: 0, skin: 0xf0c49c, hair: 0x33211a, top: 0x1c86b4, pants: 0x2c3850, shoe: 0xf0eee8, acc: 0xf2c53a, glass: false, mask: false, cap: false, pose: 'down' })); this.you.you = 1; this.yc = this.f.make(look(77)); this.f.pose(this.yc, stand('down', .5));
  }
  want(p) { const L = p.look, q = hs(L), m = .5 + .30 * p.z, v = q < m ? (hs(L + 1) < .6 ? 0 : 1) : (hs(L + 1) < .6 ? 2 : 3); return look(L, { v }); }
  // その人の前が、どれだけあいているか
  front(p, ry) { const fx = Math.sin(ry), fz = Math.cos(ry); let d = 9; for (const o of this.M.cr.P) { if (o === p) continue; let dx = this.M.wrapd(o.x - p.x), dz = -(o.y - p.y); const a = dx * fx + dz * fz, b = Math.abs(dx * fz - dz * fx); if (a > 0 && b < .30) d = Math.min(d, a); } const z = this.Z(p.y), x = this.X(p.x); if (Math.abs(fz) > .5) d = Math.min(d, 1.4 - z * Math.sign(fz) + .12); else if (Math.abs(x) < .9) d = Math.min(d, .9 - x * Math.sign(fx) + .12); return d; }
  yaw(p) { const M = this.M, u = M.wrapd(p.x - this.K.L / 2), z = this.Z(p.y), sn = Math.sin(p.th); if (Math.abs(u) > this.K.VH && Math.abs(Math.cos(p.th)) > .7 && Math.abs(z) > .35 && (p.you || p.hold)) return Math.cos(p.th) * z > 0 ? p.th : p.th + PI; if (p.you) return Math.abs(sn) > .6 ? (sn * u < 0 ? p.th : p.th + PI) : z > .01 ? p.th + PI : p.th; return (p.look >> 4 & 1) ? p.th : p.th + PI; }
  mk(p) { let w; if (p.you) { w = this.you; } else if (p.drive && p.y < .2 && this.M.cr.board && this.bq[this.M.cr.board.k - 1]) { const i = this.M.cr.board.k - 1, q = this.bq[i]; w = q.w; this.bq[i] = null; w.fx = q.x; w.fz = q.z; w.ft = 1; w.r0 = PI; } else w = this.f.make(this.want(p)); w.p = p; w.hk = p.hold ? 1 : 0; w.wp = 0; w.ph = hs(p.look + 4); w.new = 1; w.kind = null; this.W.set(p, w); return w; }
  sync(dt, t) {
    const M = this.M, cr = M.cr, K = this.K, f = this.f; if (cr !== this.cr) { for (const [, w] of this.W) if (!w.you) f.drop(w); for (const g of this.gh) f.drop(g.w); this.gh = []; this.W.clear(); this.cr = cr; } this.straps = [];
    // 乗ってくる人の列
    const b = cr.board, dr = cr.door !== 'closed'; if (dr && b !== this.bk) { this.clearQ(); this.bk = b; this.bn = (this.bn || 0) + 1; for (let i = 0; i < b.n; i++) { const s = 7000 + this.bn * 31 + i * 7, w = f.make(look(s, { pose: 'down' })); f.pose(w, stand('down', w.L.r)); this.bq.push({ w, x: (i % 3 - 1) * .42, z: 2.62 + (i / 3 | 0) * .62 + (i % 3 === 1 ? 0 : .08), s: .93 + w.L.r2 * .08 }); } } if (!dr && this.bk && this.bq.length) { this.clearQ(); this.bk = null; }
    // いなくなった人（おりる人）は、ドアから出て歩いていく
    const set = new Set(cr.P); for (const [p, w] of this.W) if (!set.has(p)) { this.W.delete(p); if (dr && !w.you && this.gh.length < 12) this.gh.push({ w, x: w.X, z: w.Z, ry: w.ry, t: 0, s: w.s, side: w.X >= 0 ? 1 : -1, ph: 0 }); else if (!w.you) f.drop(w); }
    const lx = M.lx, ly = M.ly; let n = 0; for (const p of cr.P) {
      const w = this.W.get(p) || this.mk(p), h = p.h, s1 = h / 1.75, s = w.s = [s1 * cl((2 * (p.a - K.CLOTH) / h) / .26156, .94, 1.06), s1, s1 * cl((2 * (p.b - K.CLOTH) / h) / .128, .92, 1.08)]; let x = this.X(p.dx), z = this.Z(p.dy), ry = this.yaw(p); if (w.ft > 0) { w.ft = Math.max(0, w.ft - dt * 2.6); const k = w.ft * w.ft * (3 - 2 * w.ft); x += (w.fx - x) * k; z += (w.fz - z) * k; ry += wa(w.r0 - ry) * Math.min(1, w.ft + (p.y < .1 ? 1 : 0)); }
      if (w.new) w.ry = ry; else w.ry += wa(ry - w.ry) * (1 - Math.exp(-7 * dt)); if (Math.abs(p.w) > .01 && !p.drive) w.ry += 0; const sp = w.new || dt <= 0 ? 0 : H(x - w.X, z - w.Z) / dt; w.X = x; w.Z = z; const hd = h / 1.65, sw = Math.sin(t * .9 + w.ph * 40) * .006; w.ln = [(lx + p.vx * .05) * hd + sw, -(ly + p.vy * .05) * hd + sw * .6, cl(M.wrapd(p.fx - p.x), -.12, .12), cl(-(p.fy - p.y), -.12, .12)];
      this.pose(w, p, dt, t, sp, n++); w.new = 0; const F = p.Fs, q = F < 6 ? 0 : M.heatT(F); if (q) { const c = M.heatRGB(q); this.lin.setRGB(c[0] / 255, c[1] / 255, c[2] / 255, THREE.SRGBColorSpace); w.H[0] = this.lin.r; w.H[1] = this.lin.g; w.H[2] = this.lin.b; } w.H[3] = damp(w.H[3], q ? Math.max(0, Math.min(.94, (q - .11) * 1.75)) : 0, 9, dt || .016); if (w.ring && w.hk > .5) this.straps.push(w.ring);
    }
    for (const g of this.gh) { g.t += dt; const T = g.z < 1.35 ? [g.side * .34, 1.6] : g.z < 2.2 ? [g.side * .95, 2.5] : [g.side * 7, 3.0 + hs(g.w.row) * .8], d = H(T[0] - g.x, T[1] - g.z) || 1, v = g.z < 1.4 ? 2.6 : 1.7, l = Math.min(d, v * dt); g.x += (T[0] - g.x) / d * l; g.z += (T[1] - g.z) / d * l; g.ry += wa(Math.atan2(T[0] - g.x, T[1] - g.z) - g.ry) * (1 - Math.exp(-10 * dt)); g.ph += l / 1.35; f.pose(g.w, walk(g.ph)); g.w.H[3] = damp(g.w.H[3], 0, 5, dt); } this.gh = this.gh.filter(g => { if (g.t < 4.5 && (dr || g.t < 3)) return true; f.drop(g.w); return false; });
  }
  clearQ() { for (const q of this.bq) if (q) this.f.drop(q.w); this.bq = []; }
  // 姿勢：つり革・棒をつかむ人は、うでを その場所へのばす
  pose(w, p, dt, t, sp, n) {
    const f = this.f, wk = p.drive && (sp > .25 || p.y < .1) ? 1 : 0; w.wp = damp(w.wp, wk, 8, dt || .016); if (wk) w.wd = (w.wd || 0) + Math.min(sp, 3) * dt / 1.3; w.hk = damp(w.hk, p.hold ? 1 : 0, 7, dt || .016);
    if (!w.kind || (p.hold ? 1 : 0) !== w.hd) { w.hd = p.hold ? 1 : 0; let k = w.L.pose; const fr = this.front(p, w.ry); if (p.hold) k = 'down'; else if ((k === 'phone' || k === 'book' || k === 'sack') && fr < .42) k = fr < .32 ? 'down' : 'clasp'; else if ((k === 'clasp' || k === 'fold') && fr < .29) k = 'down'; if (p.you) k = 'down'; w.kind = k; w.gear = p.you ? null : ['phone', 'book', 'sack'].includes(k) ? k : !p.hold && k === 'down' && w.L.r3 < .16 ? 'tote' : null; w.dirty = 1; }
    const wide = p.you && this.M.cr.wide && !p.hold ? .20 : .105; if (wide !== w.wide) { w.wide = wide; w.dirty = 1; } const live = w.wp > .02 || w.hk > .01 || w.dirty; if (!live && (n + (this.c.t * 60 | 0)) % 24) return; if (w.hk > .01 && !w.you && !w.dirty && (n + this.lk) % 2) return; w.dirty = 0;
    let P = stand(w.kind, w.L.r, wide); P.neck[1] = Math.sin(t * .31 + w.ph * 50) * .22; P.head[1] = Math.sin(t * .47 + w.ph * 31) * .10; if (w.kind === 'down') P.neck[0] += .04 + w.L.r3 * .10; if (p.Fs > 60) { const k = cl((p.Fs - 60) / 240); P.neck[0] -= .10 * k; P.chest[0] -= .03 * k; }
    if (w.wp > .02) P = mx(P, walk(w.wd || 0), w.wp);
    if (w.hk > .01 && (p.strap || w.st)) { if (p.strap) w.st = p.strap; const G = this.grip(w, p); const a = G.L ? 'hl' : 'hr'; const sd = G.L ? 1 : -1, wz = Math.abs(w.Z) > .72 ? Math.sign(w.Z) : 0, pl = wz ? [Math.sin(w.ry) * wz * 1.1 + sd * .12, -.5, -Math.cos(w.ry) * wz * 1.1] : [sd * .7, -.35, -.55]; P[a] = { t: P[a].t.map((v, i) => v + (G.t[i] - v) * w.hk), pole: pl, q: w.hk > .5 ? G.q : undefined }; if (!P[a].q) delete P[a].q; }
    f.pose(w, P);
  }
  // つかむ所：世界の点 → 体から見た手首の場所
  grip(w, p) {
    const [sx, sz] = [w.X + this.M.wrapd(w.st[0] - p.dx), this.Z(w.st[1])], C = Math.cos(w.ry), S = Math.sin(w.ry), s = w.s, rel = (sx - w.X) * C - (sz - w.Z) * S, L = rel >= 0, side = L ? 1 : -1; let T, q; const str = (p.hold || w.lh) === 1; if (p.hold) w.lh = p.hold;
    const shx = w.X + C * side * .178 * s[0] + w.ln[0] * .8, shz = w.Z - S * side * .178 * s[0] + w.ln[1] * .8;
    if (str) { let dx = shx - sx, dz = shz - sz; const d = H(dx, dz) || 1e-4, o = Math.min(.21, Math.max(0, d - .13)); dx *= o / d; dz *= o / d; const l = .34, hy = 1.925 - Math.sqrt(l * l - o * o) + .02; w.ring = { x: sx, z: sz, hx: sx + dx, hy, hz: sz + dz, yaw: w.ry }; T = [sx + dx, hy - .052 - .046, sz + dz]; q = up(side, [0, 1, .12], [0, -.12, 1]); w.ring.w = w; }
    else { const y = (1.12 + w.L.r3 * .22) * s[1] / .94, d = H(sx - shx, sz - shz) || 1; T = [sx - (sx - shx) / d * .085, y, sz - (sz - shz) / d * .085]; q = undefined; w.ring = null; }
    const yy = T[1] / s[1], k = cl(yy / 1.65, 0, 1.15), a = Math.pow(1 - Math.min(k, 1), 1.5), b = Math.pow(k, 1.5), dx = T[0] - w.X - w.ln[2] * a - w.ln[0] * b, dz = T[2] - w.Z - w.ln[3] * a - w.ln[1] * b; return { L, q, t: [(dx * C - dz * S) / s[0], yy, (dx * S + dz * C) / s[2]] };
  }
  // 画面に置く：m=左右のくり返しをどこまで出すか lod=細かさ hide=あなたの頭を消す
  draw(m, lod, eye, drag) {
    this.lk++; const f = this.f, L = this.K.L; for (const [p, w] of this.W) { let y = 0, X = w.X, Z = w.Z; if (p.you && drag) { X = this.X(drag.x); Z = this.Z(drag.y); y = .16; } f.put(w, X, y, Z, w.ry, w.s, p.you && drag ? [0, 0, 0, 0] : w.ln, p.you ? 0 : lod, w.H, p.you && eye); for (const k of [-1, 1]) if (k < 0 ? X > L / 2 - m : X < -L / 2 + m) f.put(p.you ? this.yc : w, w.X + k * L, 0, w.Z, w.ry, w.s, w.ln, 1, w.H); }
    for (const q of this.S) for (const k of [-2, -1, 0, 1]) { const x = q.x + k * L; if (Math.abs(x) > Math.min(7.2, L / 2 + m + .3)) continue; f.put(q.w, x, q.y0, q.z, q.ry, [q.s * .96, q.s * .945, q.s * .96], [this.M.lx * .25 + Math.sin(this.c.t * .7 + q.k * 30) * .008, 0, 0, 0], k ? 1 : lod); }
    for (const q of this.bq) if (q) f.put(q.w, q.x + this.px, -.03, q.z, PI, [q.s * .96, q.s * .945, q.s * .96], [0, 0, 0, 0], lod); for (const g of this.gh) f.put(g.w, g.x, g.z > 1.5 ? -.03 : 0, g.z, g.ry, g.s, [0, 0, 0, 0], lod);
  }
}
