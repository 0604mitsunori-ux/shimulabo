// マルプーと暮らす：3Dの形を作る部品（画面なしでも動く＝光の計算にも同じものを使う）
// 単位はメートル、yが上。色はsRGBの#rrggbb。mt は表面の種類（MAT）
export const MAT = { paint: 0, plank: 1, wood: 2, asphalt: 3, grass: 4, concrete: 5, tile: 6, cloth: 7, metal: 8, snow: 9, brick: 10, dirt: 11, gym: 12, books: 13, decal: 14, glow: 15, leaf: 16, glassy: 17, stone: 18, water: 19, sand: 20, pile: 21, weave: 22, lace: 23 };
export const rng = s => () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const hex = c => typeof c === 'number' ? [c >> 16 & 255, c >> 8 & 255, c & 255] : c.length === 4 ? [1, 2, 3].map(i => parseInt(c[i] + c[i], 16)) : [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16)];
export const shade = (c, k) => { const h = hex(c); return (Math.min(255, h[0] * k | 0) << 16) | (Math.min(255, h[1] * k | 0) << 8) | Math.min(255, h[2] * k | 0); };
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = a => { const l = Math.hypot(...a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };

export class Geo {
  constructor() { this.p = []; this.n = []; this.c = []; this.m = []; this.e = []; this.u = []; this.i = []; this.px = []; this.st = [[1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0]]; this.decals = []; this.foliage = []; this.lights = []; this.grow = 1; this.gp = []; this.gk = 0; }
  // 組：教室の荒れぐあい・机の上の山など、あとから出したり消したりするかたまり
  grp(k, f) { const o = this.gk; this.gk = k; f(this); this.gk = o; return this; }
  // ---- 置き場所（入れ子にできる）
  at(x, y, z, ry = 0, f, s = 1, rx = 0, rz = 0) {
    const a = this.st[this.st.length - 1], cy = Math.cos(ry), sy = Math.sin(ry), cx = Math.cos(rx), sx = Math.sin(rx), cz = Math.cos(rz), sz = Math.sin(rz);
    const R = [cy * cz + sy * sx * sz, -cy * sz + sy * sx * cz, sy * cx, cx * sz, cx * cz, -sx, -sy * cz + cy * sx * sz, sy * sz + cy * sx * cz, cy * cx].map(v => v * s);
    const m = []; for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) m.push(a[i * 3] * R[j] + a[i * 3 + 1] * R[3 + j] + a[i * 3 + 2] * R[6 + j]);
    const t = [x, y, z]; for (let i = 0; i < 3; i++) m.push(a[i * 3] * t[0] + a[i * 3 + 1] * t[1] + a[i * 3 + 2] * t[2] + a[9 + i]);
    this.st.push(m); f(this); this.st.pop(); return this;
  }
  P(p) { const a = this.st[this.st.length - 1]; return [a[0] * p[0] + a[1] * p[1] + a[2] * p[2] + a[9], a[3] * p[0] + a[4] * p[1] + a[5] * p[2] + a[10], a[6] * p[0] + a[7] * p[1] + a[8] * p[2] + a[11]]; }
  N(p) { const a = this.st[this.st.length - 1]; return norm([a[0] * p[0] + a[1] * p[1] + a[2] * p[2], a[3] * p[0] + a[4] * p[1] + a[5] * p[2], a[6] * p[0] + a[7] * p[1] + a[8] * p[2]]); }
  v(p, n, c, mt, e, u = 0, w = 0) { const q = this.P(p), o = this.N(n), h = hex(c); this.p.push(q[0], q[1], q[2]); this.n.push(o[0], o[1], o[2]); this.c.push(h[0], h[1], h[2]); this.m.push(mt); this.e.push(e); this.u.push(u, w); this.gp.push(this.gk); return this.p.length / 3 - 1; }
  // 四角い面（o=かど、a・b=辺。表は a×b の向き）。seg=光を細かく計算する間かく
  quad(o, a, b, c, mt = 0, { seg = 9, e = 0, uv = null, ju = null, jv = null } = {}) {
    const la = Math.hypot(...a), lb = Math.hypot(...b), n = norm(cross(a, b)); seg /= this.grow;
    const S = (l, j) => { if (j) return j; const k = Math.max(1, Math.min(160, Math.ceil(l / seg))); return Array.from({ length: k + 1 }, (_, i) => i / k); };
    const U = S(la, ju), V = S(lb, jv), base = this.p.length / 3; this._b = base; this._i = this.i.length;
    for (const y of V) for (const x of U) { const r = uv || [0, 0, la, lb]; this.v([0, 1, 2].map(i => o[i] + a[i] * x + b[i] * y), n, c, mt, e, r[0] + (r[2] - r[0]) * x, r[1] + (r[3] - r[1]) * y); }
    const w = U.length; for (let y = 0; y < V.length - 1; y++) for (let x = 0; x < w - 1; x++) { const k = base + y * w + x; if ((x + y) & 1) this.i.push(k, k + 1, k + w + 1, k, k + w + 1, k + w); else this.i.push(k, k + 1, k + w, k + 1, k + w + 1, k + w); }
    return this;
  }
  // 直方体（中心・大きさ）。skip に面の字（xXyYzZ、大文字が＋側）を入れると作らない
  box(x, y, z, sx, sy, sz, c, mt = 0, { seg = 9, e = 0, skip = '' } = {}) {
    const X = sx / 2, Y = sy / 2, Z = sz / 2, o = { seg, e };
    if (!skip.includes('Z')) this.quad([x - X, y - Y, z + Z], [sx, 0, 0], [0, sy, 0], c, mt, o);
    if (!skip.includes('z')) this.quad([x + X, y - Y, z - Z], [-sx, 0, 0], [0, sy, 0], c, mt, o);
    if (!skip.includes('X')) this.quad([x + X, y - Y, z + Z], [0, 0, -sz], [0, sy, 0], c, mt, o);
    if (!skip.includes('x')) this.quad([x - X, y - Y, z - Z], [0, 0, sz], [0, sy, 0], c, mt, o);
    if (!skip.includes('Y')) this.quad([x - X, y + Y, z + Z], [sx, 0, 0], [0, 0, -sz], c, mt, o);
    if (!skip.includes('y')) this.quad([x - X, y - Y, z - Z], [sx, 0, 0], [0, 0, sz], c, mt, o);
    return this;
  }
  // 穴のあいた壁。o=左下、a=横向きの単位、w・h=大きさ、holes=[x,y,w,h]
  wall(o, a, w, h, holes, c, mt = 0, { seg = .3, th = .2, frame = null } = {}) {
    const n = norm(cross(a, [0, 1, 0])), xs = new Set([0, w]), ys = new Set([0, h]);
    for (const r of holes) { xs.add(r[0]); xs.add(r[0] + r[2]); ys.add(r[1]); ys.add(r[1] + r[3]); }
    const X = [...xs].sort((p, q) => p - q), Y = [...ys].sort((p, q) => p - q), at = (x, y, d = 0) => [o[0] + a[0] * x - n[0] * d, o[1] + y, o[2] + a[2] * x - n[2] * d];
    for (let i = 0; i < X.length - 1; i++) for (let j = 0; j < Y.length - 1; j++) {
      const cx = (X[i] + X[i + 1]) / 2, cy = (Y[j] + Y[j + 1]) / 2; if (holes.some(r => cx > r[0] && cx < r[0] + r[2] && cy > r[1] && cy < r[1] + r[3])) continue;
      const W = X[i + 1] - X[i], H = Y[j + 1] - Y[j]; this.quad(at(X[i], Y[j]), [a[0] * W, 0, a[2] * W], [0, H, 0], c, mt, { seg });
      if (this.backwall) this.quad(at(X[i + 1], Y[j], th), [-a[0] * W, 0, -a[2] * W], [0, H, 0], c, mt, { seg: 2 });
    }
    for (const [x, y, W, H] of holes) { // 穴の内がわ
      const T = [-n[0] * th, 0, -n[2] * th], A = [a[0] * W, 0, a[2] * W], q = { seg: .4 };
      this.quad(at(x, y, 0), A, T, shade(c, .98), mt, q); this.quad(at(x, y + H, th), A, [-T[0], 0, -T[2]], shade(c, .98), mt, q);
      this.quad(at(x, y, th), [-T[0], 0, -T[2]], [0, H, 0], c, mt, q).flip(); this.quad(at(x + W, y, 0), T, [0, H, 0], c, mt, q).flip();
      if (frame) { const f = frame, t = f.t || .05, d = th * .6; const bar = (bx, by, bw, bh) => { const q0 = at(bx + bw / 2, by + bh / 2, d); this.at(q0[0], q0[1], q0[2], Math.atan2(-a[2], a[0]), g => g.box(0, 0, 0, bw, bh, t, f.c || '#dfe3e6', MAT.metal)); };
        bar(x, y, W, t); bar(x, y + H - t, W, t); bar(x, y, t, H); bar(x + W - t, y, t, H); for (let k = 1; k < (f.nx || 1); k++) bar(x + W * k / f.nx - t / 2, y, t, H); for (const k of f.ys || []) bar(x, y + H * k, W, t * .8); }
    }
    return this;
  }
  flip() { for (let j = this._i; j < this.i.length; j += 3) { const t = this.i[j]; this.i[j] = this.i[j + 1]; this.i[j + 1] = t; } for (let j = this._b * 3; j < this.n.length; j++) this.n[j] *= -1; return this; }
  // 円柱・円すい台（a→b の2点を結ぶ）
  cyl(a, b, r0, r1, c, mt = 0, { n = 10, cap = 1, seg = 9, e = 0 } = {}) {
    const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], L = Math.hypot(...d), w = norm(d), t = Math.abs(w[1]) > .9 ? [1, 0, 0] : [0, 1, 0], x = norm(cross(t, w)), y = cross(w, x), k = Math.max(1, Math.ceil(L / seg)), base = this.p.length / 3;
    for (let j = 0; j <= k; j++) for (let i = 0; i <= n; i++) { const q = i / n * Math.PI * 2, C = Math.cos(q), S = Math.sin(q), f = j / k, r = r0 + (r1 - r0) * f, N = [0, 1, 2].map(z => x[z] * C + y[z] * S + w[z] * (r0 - r1) / (L || 1)); this.v([0, 1, 2].map(z => a[z] + d[z] * f + (x[z] * C + y[z] * S) * r), norm(N), c, mt, e, i / n * r0 * 6.28, f * L); }
    for (let j = 0; j < k; j++) for (let i = 0; i < n; i++) { const q = base + j * (n + 1) + i; this.i.push(q, q + 1, q + n + 1, q + 1, q + n + 2, q + n + 1); }
    if (cap) for (const [o, r, s] of [[b, r1, 1], [a, r0, -1]]) { if (r < .002) continue; const N = w.map(v => v * s), m = this.v(o, N, c, mt, e), f = this.p.length / 3; for (let i = 0; i <= n; i++) { const q = i / n * Math.PI * 2 * s; this.v([0, 1, 2].map(z => o[z] + (x[z] * Math.cos(q) + y[z] * Math.sin(q)) * r), N, c, mt, e, r * Math.cos(q), r * Math.sin(q)); } for (let i = 0; i < n; i++) this.i.push(m, f + i, f + i + 1); }
    return this;
  }
  tube(pts, r, c, mt = 0, o = {}) { for (let i = 0; i < pts.length - 1; i++) this.cyl(pts[i], pts[i + 1], r, r, c, mt, { n: 6, cap: 0, ...o }); return this; }
  // 回転体 prof=[[半径,高さ]...]
  lathe(x, y, z, prof, c, mt = 0, { n = 16, e = 0 } = {}) {
    const base = this.p.length / 3, k = prof.length;
    for (let j = 0; j < k; j++) { const a = prof[Math.max(0, j - 1)], b = prof[Math.min(k - 1, j + 1)], d = norm([b[1] - a[1], a[0] - b[0], 0]); for (let i = 0; i <= n; i++) { const q = i / n * Math.PI * 2, C = Math.cos(q), S = Math.sin(q); this.v([x + C * prof[j][0], y + prof[j][1], z + S * prof[j][0]], [d[0] * C, d[1], d[0] * S], c, mt, e, i / n, prof[j][1]); } }
    for (let j = 0; j < k - 1; j++) for (let i = 0; i < n; i++) { const q = base + j * (n + 1) + i; this.i.push(q, q + n + 1, q + 1, q + 1, q + n + 1, q + n + 2); } return this;
  }
  ball(x, y, z, r, c, mt = 0, { n = 12, e = 0, sy = 1 } = {}) { const m = Math.max(5, n >> 1); return this.lathe(x, y, z, Array.from({ length: m + 1 }, (_, i) => { const t = -Math.PI / 2 + Math.PI * i / m; return [Math.max(.0005, Math.cos(t) * r), Math.sin(t) * r * sy]; }), c, mt, { n, e }); }
  // でこぼこの面 f(u,v)→[x,y,z]
  sheet(nu, nv, f, c, mt = 0, { e = 0, two = 0 } = {}) {
    const base = this.p.length / 3, h = 1e-3; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const u = i / nu, v = j / nv, p = f(u, v), a = f(u + h, v), b = f(u, v + h), n = norm(cross([a[0] - p[0], a[1] - p[1], a[2] - p[2]], [b[0] - p[0], b[1] - p[1], b[2] - p[2]])); this.v(p, n, typeof c === 'function' ? c(u, v, p) : c, mt, e, u, v); }
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const q = base + j * (nu + 1) + i; this.i.push(q, q + 1, q + nu + 2, q, q + nu + 2, q + nu + 1); if (two) this.i.push(q, q + nu + 2, q + 1, q, q + nu + 1, q + nu + 2); } return this;
  }
  // 角のまるい箱。bulge で面をふくらませる（クッション・ソファ）
  rbox(x, y, z, sx, sy, sz, c, mt = 0, { r = .04, k = 3, bulge = 0, seg = .16, e = 0, f = null } = {}) {
    const H = [sx / 2, sy / 2, sz / 2]; r = Math.min(r, H[0] * .999, H[1] * .999, H[2] * .999);
    const T = h => { const a = []; for (let i = 0; i <= k; i++) a.push(-h + r * (1 - Math.tan((1 - i / k) * Math.PI / 4))); const m = Math.max(1, Math.ceil((2 * h - 2 * r) / seg)), o = [...a]; for (let i = 1; i < m; i++) o.push(-h + r + (2 * h - 2 * r) * i / m); if (h - r > 1e-3) for (let i = k; i >= 0; i--) o.push(-a[i]); else for (let i = k - 1; i >= 0; i--) o.push(-a[i]); return o; };
    for (let a = 0; a < 3; a++) for (const s of [-1, 1]) {
      const b = (a + 1) % 3, d = (a + 2) % 3, U = T(H[b]), V = T(H[d]), base = this.p.length / 3; for (const v of V) for (const u of U) { const p = [0, 0, 0]; p[a] = s * H[a]; p[b] = u; p[d] = v; const q = p.map((w, i) => Math.max(-(H[i] - r), Math.min(H[i] - r, w))), n = norm(p.map((w, i) => w - q[i])), B = bulge * (1 - (u / H[b]) ** 2) * (1 - (v / H[d]) ** 2); let o = q.map((w, i) => w + n[i] * (r + B)); if (f) o = f(o); this.v([x + o[0], y + o[1], z + o[2]], n, c, mt, e, u, v); }
      const w = U.length; for (let j = 0; j < V.length - 1; j++) for (let i = 0; i < w - 1; i++) { const q = base + j * w + i; if (s > 0) this.i.push(q, q + 1, q + w + 1, q, q + w + 1, q + w); else this.i.push(q, q + w + 1, q + 1, q, q + w, q + w + 1); } }
    return this;
  }
  // 絵や文字をはる面（中身は decals.js が描く）。ratio は面の縦横から決まる
  decal(name, o, a, b, avg = '#dddddd', res = 220, e = 0) { const la = Math.hypot(...a), lb = Math.hypot(...b), k = this.decals.length; this.decals.push({ name, w: Math.round(la * res), h: Math.round(lb * res) }); return this.quad(o, a, b, avg, MAT.decal, { seg: .5, e, uv: [k * 2, 0, k * 2 + 1, 1] }); }
  // 光の計算だけに使う見えないかたまり（木の葉のかげ）
  proxy(x, y, z, r, c, sy = 1) { const k = this.p.length / 3, i0 = this.i.length; this.ball(x, y, z, r, c, MAT.leaf, { n: 8, sy }); this.px.push([k, this.p.length / 3, i0, this.i.length]); return this; }
}

// ---- 道具 -------------------------------------------------------
const W = MAT.wood, M = MAT.metal, T = MAT.cloth;
export const kit = {
  // 風でふくらんだカーテン（x向き、上がy1）
  curtain(g, o, a, w, h, { c = '#f4efe2', fold = 7, blow = 0, r = 0 } = {}) { g.sheet(Math.round(fold * 6), 14, (u, v) => { const k = 1 - v, b = blow * Math.sin(Math.min(1, k * 1.25) * Math.PI * .62) * (0.6 + .4 * Math.sin(u * 5 + r)); const d = Math.sin(u * fold * Math.PI * 2 + r) * .045 * (1 - .3 * k) + b; return [o[0] + a[0] * w * u - a[2] * d, o[1] + h * v, o[2] + a[2] * w * u + a[0] * d]; }, c, T, { two: 1 }); },
  clock(g, x, y, z, ry = 0) { g.at(x, y, z, ry, g => { g.cyl([0, 0, 0], [0, 0, .045], .17, .17, '#e8eaec', M, { n: 28 }); g.decal('clock', [-.15, -.15, .047], [.3, 0, 0], [0, .3, 0], '#ffffff', 400); }); },
  tubeLight(g, x, y, z, len = 1.2, on = 0, ry = 0) { g.at(x, y, z, ry, g => { g.box(0, .03, 0, len, .06, .22, '#eef0f0', 0); for (const s of [-1, 1]) g.cyl([-len / 2 + .04, -.02, s * .06], [len / 2 - .04, -.02, s * .06], .016, .016, '#ffffff', on ? MAT.glow : 0, { n: 8, e: on }); }); },
  pot(g, x, y, z, s, r, fl = ['#ff7d9c', '#ffd35a', '#ffffff', '#c58cff']) {
    g.at(x, y, z, r() * 6, g => { g.lathe(0, 0, 0, [[.001, 0], [.05, 0], [.075, .12], [.082, .12], [.082, .14], [.066, .14], [.06, .125], [.001, .125]], '#c0693f', 0, { n: 14 });
      const n = 9; for (let i = 0; i < n; i++) { const a = r() * 6.28, l = .10 + r() * .16, q = [Math.cos(a) * l * .55, .13 + l, Math.sin(a) * l * .55]; g.tube([[0, .12, 0], [q[0] * .5, .13 + l * .6, q[2] * .5], q], .003, '#4d8a45', MAT.leaf, { n: 4 }); const c = fl[r() * fl.length | 0]; g.ball(q[0], q[1], q[2], .008, '#ffd75a', 0, { n: 6 }); for (let k = 0; k < 6; k++) { const b = k / 6 * 6.28; g.ball(q[0] + Math.cos(b) * .02, q[1], q[2] + Math.sin(b) * .02, .012, c, MAT.leaf, { n: 5, sy: .45 }); } }
      for (let i = 0; i < 12; i++) { const a = r() * 6.28, l = .06 + r() * .06, x1 = Math.cos(a), z1 = Math.sin(a), y0 = .13 + r() * .08; g.sheet(2, 3, (u, v) => [x1 * l * v - z1 * (u - .5) * .05 * Math.sin(v * 3.1), y0 + v * (1 - v * .7) * .09, z1 * l * v + x1 * (u - .5) * .05 * Math.sin(v * 3.1)], '#5b9a4c', MAT.leaf, { two: 1 }); } }, s); },
  // 本だな（本は表面の模様で描く）
  shelf(g, x, z, ry, w = 1.8, h = 2.1, d = .3, rows = 6, c = '#a8743f', two = 0) {
    g.at(x, 0, z, ry, g => { for (const s of [-1, 1]) g.box(s * (w / 2 - .015), h / 2, 0, .03, h, d, c, W, { seg: .5 }); const st = (h - .12) / rows;
      for (let k = 0; k <= rows; k++) g.box(0, .08 + st * k, 0, w - .06, .025, d, c, W, { seg: .5 }); if (!two) g.box(0, h / 2, -d / 2 + .01, w, h, .02, shade(c, .8), W, { seg: .6 });
      for (let k = 0; k < rows; k++) for (const s of two ? [1, -1] : [1]) g.quad([-s * (w / 2 - .035), .094 + st * k, s * (d / 2 - .045)], [s * (w - .07), 0, 0], [0, st - .05, 0], '#b9a890', MAT.books, { seg: .45, uv: [k * 7.3 + x * 3.1 + s, 0, k * 7.3 + x * 3.1 + s + w - .07, st - .05] }); });
  },
  // 木。幹は形、葉は foliage（板のあつまり）として描く
  tree(g, x, z, { h = 6.5, crown = 2.6, kind = 'sakura', seed = 1, bark = '#5b4336', lean = 0, y0 = 0 } = {}) {
    const r = rng(seed * 7919 + 13), blobs = [];
    g.at(x, y0, z, r() * 6.28, g => {
      const grow = (p, d, L, R, lv) => { const e = [p[0] + d[0] * L, p[1] + d[1] * L, p[2] + d[2] * L], mid = [(p[0] + e[0]) / 2 + (r() - .5) * L * .16, (p[1] + e[1]) / 2, (p[2] + e[2]) / 2 + (r() - .5) * L * .16]; g.cyl(p, mid, R, R * .84, bark, MAT.dirt, { n: lv ? 6 : 10, cap: 0, seg: .7 }); g.cyl(mid, e, R * .84, R * .66, bark, MAT.dirt, { n: lv ? 6 : 10, cap: 0, seg: .7 });
        if (lv >= (kind === 'bare' ? 3 : 2)) { if (kind !== 'bare') blobs.push([e, crown * (.40 + r() * .16)]); return; } const n = lv ? 2 + (r() * 2 | 0) : 4 + (r() * 2 | 0), a0 = r() * 6.28; for (let i = 0; i < n; i++) { const a = a0 + i / n * 6.28 + r() * .5, t = lv ? .55 + r() * .35 : .62 + r() * .28; const D = norm([d[0] * .5 + Math.cos(a) * t, d[1] * .5 + .52 + r() * .22, d[2] * .5 + Math.sin(a) * t]); grow(e, D, L * (lv ? .74 : .78) * (.85 + r() * .3), R * .6, lv + 1); } };
      grow([0, 0, 0], norm([lean, 1, lean * .3]), h * .30, h * .030, 0);
      for (const [p, R] of blobs) { const q = g.P(p); g.foliage.push({ kind, x: q[0], y: q[1] + R * .12, z: q[2], r: R, sy: .72, seed: r() * 1e5 | 0 }); g.proxy(p[0], p[1] + R * .12, p[2], R * .62, kind === 'sakura' ? '#f7c9d6' : '#4f8a3a', .72); }
    });
  },
  bush(g, x, z, w, d, h, kind = 'green', seed = 3, y0 = 0) { const r = rng(seed), n = Math.max(2, Math.round(w * d * 5)); for (let i = 0; i < n; i++) { const R = h * (.42 + r() * .2), p = [x + (r() - .5) * (w - R), y0 + h * .48, z + (r() - .5) * Math.max(0, d - R)], q = g.P(p); g.foliage.push({ kind, x: q[0], y: q[1], z: q[2], r: R, sy: .9, seed: r() * 1e5 | 0 }); g.proxy(p[0], p[1], p[2], R * .72, '#4f8a3a', .9); } },
  // 金あみのフェンス（細い線は面の模様で抜くので、ここでは柱だけ）
  fence(g, a, b, h, { c = '#aeb8bd', step = 2.2, mesh = .07, top = 1 } = {}) {
    const d = [b[0] - a[0], 0, b[2] - a[2]], L = Math.hypot(...d), n = Math.round(L / step), u = d.map(v => v / L); for (let i = 0; i <= n; i++) { const p = [a[0] + u[0] * L * i / n, a[1], a[2] + u[2] * L * i / n]; g.cyl(p, [p[0], p[1] + h, p[2]], .028, .028, c, M, { n: 8, seg: .8 }); }
    for (const y of top ? [.06, h * .5, h - .03] : [h * .5, h - .03]) g.cyl([a[0], a[1] + y, a[2]], [b[0], b[1] + y, b[2]], .02, .02, c, M, { n: 6, cap: 0, seg: 1 }); (g.nets ||= []).push({ a: g.P(a), b: g.P(b), h, mesh, c });
  },
};
