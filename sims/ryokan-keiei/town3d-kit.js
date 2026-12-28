// 温泉街：宿や家を組み立てる道具（屋根・窓・のれん・ちょうちん・手すり）。正面＝＋z、下の真ん中が原点。灯り（lt）と湯けむり（st）の場所もいっしょに記録する
import { PI, TAU, rng, clamp, lerp, hash } from './toi3d-core.js';
import { vec } from './toi3d-geo.js';
import { K, FL } from './town3d-gl.js';
import { SG, sgUV } from './town3d-tex.js';
const { nz, cr, sb } = vec;

export class Kit {
  constructor(g, id = 255, sd = 1, L = 0) { this.g = g; this.id = id; g.id = id; this.R = rng(sd * 7919 + 13); this.lt = []; this.st = []; this.cd = []; this.L = L; this.lk = 1; }
  J(n) { return (this.R() - .5) * n; }
  // 灯り：r＝届く広さ a＝強さ c＝色（0 ちょうちん 1 窓 2 白 3 赤） fl＝種類（0 いつも 1 窓の灯り 2 にぎわいの時）
  lamp(x, y, z, r, a, c = 0, fl = 0) { const p = this.g.at(x, y, z); this.lt.push([...p, r, a * this.lk, c, this.id, fl]); return this; }
  // 湯けむり：n＝粒の数 s＝大きさ up＝のぼる速さ op＝濃さ sp＝散らばり
  steam(x, y, z, n = 8, s = 1.4, up = .5, op = .3, sp = .3, lf = 6) { this.st.push([...this.g.at(x, y, z), n, s, up, op, sp, lf, this.id]); return this; }
  b(x, y, z, w, h, d, c, k = K.wood, o = {}) { const g = this.g; g.m(c, k, o.e || 0); g.bx(x, y, z, w, h, d, o.bv || 0, { g: o.g, skip: o.skip ?? 'd' }); return this; }
  // 木を植える（木の絵の番号 k）
  tr(x, y, z, h, k) { const p = this.g.at(x, y, z); (this.tre ||= []).push({ x: p[0], y: p[1], z: p[2], h, k, r: this.R(), own: 1 }); return this; }
  flag(f = 0) { this.g.w = f; return this; }
  // 面の板（正面向き）
  q(x, y, z, w, h, c, k, e = 0, uv = [0, 0, w, h]) { const g = this.g; g.m(c, k, e); g.quad([x - w / 2, y, z], [x + w / 2, y, z], [x + w / 2, y + h, z], [x - w / 2, y + h, z], ...uv); return this; }
  // 窓の列。ty＝0 障子 1 ガラス 2 店さき 3 大広間。n＝ますの数
  win(x, y, z, w, h, n, ry = 0, ty = 0, e = 1, c = 0x6b4a32) { const g = this.g; g.push(x, y, z, ry); g.m(c, ty === 4 ? K.ghost : K.win, e); g.rd = (ty === 4 ? 1 : ty) * 64 + (this.R() * 62 | 0); g.quad([-w / 2, 0, 0], [w / 2, 0, 0], [w / 2, h, 0], [-w / 2, h, 0], 0, 0, n, 1); g.rd = 0; g.pop(); return this; }
  // 手すり。z は外側の位置
  rail(x, y, z, w, h = .30, c = 0x5a3b26, st = .42) { const n = Math.max(2, Math.round(w / st)); this.b(x, y + h - .035, z, w, .05, .055, c, K.wood, { skip: 'db' }); this.b(x, y + h * .45, z, w, .028, .03, c, K.wood, { skip: 'dbt' }); if (!this.L) for (let i = 0; i <= n; i++) this.b(x - w / 2 + w * i / n, y, z, .035, h, .035, c, K.wood, { skip: 'dbt' }); return this; }
  // 木の宿の1階ぶんの正面：腰板・窓・柱・横木・（手すりと、せり出した縁）
  fac(x, y, z, w, h, n, ry = 0, o = {}) {
    const g = this.g, wc = o.wc || 0x5e4029, wy = o.wy ?? h * .14, wh = o.wh ?? h * .64, m = Math.max(1, Math.round(n / 2)); g.push(x, y, z, ry); this.win(0, wy, .012, w - .06, wh, n, 0, o.ty || 0, o.e ?? 1, wc); if (wy > .03) this.b(0, 0, .02, w, wy, .05, wc, K.wood, { skip: 'dbt', g: 'x' }); this.q(0, wy + wh, .015, w, h - wy - wh, o.up || 0xe6dfd0, o.uk ?? K.plas);
    for (let i = 0; i <= m; i++) this.b(-w / 2 + w * i / m, 0, .035, .085, h, .085, wc, K.wood, { skip: 'dbt', g: 'y' }); this.b(0, wy + wh - .01, .045, w, .065, .075, wc, K.wood, { skip: 'db', g: 'x' }); if (o.rail) { const d = o.rail; this.b(0, -.05, d / 2, w + .16, .07, d, wc, K.wood, { skip: '', g: 'x' }); this.rail(0, .02, d - .04, w + .14, .30, wc); for (let i = 0; i <= m; i++) this.b(-w / 2 + w * i / m, .02, d - .05, .055, h - .02, .055, wc, K.wood, { skip: 'dt', g: 'y' }); } g.pop(); if (o.lt !== 0) { g.push(x, y, z, ry); this.lamp(0, h * .45, 1.1, w * .55 + 1.6, (o.lt || .42), 1, 1); g.pop(); } return this;
  }
  // ちょうちん。big＝字入り
  lan(x, y, z, r = .10, h = .26, o = {}) { const g = this.g; g.m(o.c ?? 0xffc888, K.paper, o.e ?? 1.7); const n = o.n || (this.L ? 5 : 8), b = r * .62; g.lat(x, y, z, [[b, 0], [r, h * .22], [r * 1.02, h * .5], [r, h * .78], [b, h]], n); if (o.cap !== 0) { g.m(0x1d120c, K.plain); g.cyl(x, y + h, z, b * 1.05, h * .10, n, b * 1.05, 1); g.cyl(x, y - h * .08, z, b * 1.05, h * .08, n, b * 1.05, 0); } if (o.t) { this.g.m(0xffc888, K.sign, .75); const u = sgUV(o.t); g.quad4([x - r * .72, y + h * .14, z + r * 1.05], [x + r * .72, y + h * .14, z + r * 1.05], [x + r * .72, y + h * .86, z + r * 1.05], [x - r * .72, y + h * .86, z + r * 1.05], u, [0, 0, 1]); } if (o.a !== 0) this.lamp(x, y + h * .4, z + .25, o.r || 2.6, o.a ?? .8, 0, o.fl || 0); return this; }
  // 石どうろう
  toro(x, y, z, s = 1, a = .7) { const g = this.g, C = 0x97938a, L = (p, c, k, e) => { g.m(c, k, e || 0); g.lat(x, y, z, p.map(([r, h]) => [r * s, h * s]), 6); }; L([[.22, 0], [.22, .07], [.095, .11], [.080, .44], [.185, .53], [.185, .60]], C, K.rock); L([[.120, .60], [.120, .81]], 0xffc27a, K.paper, 1.7); L([[.30, .80], [.25, .87], [.085, .99], [.045, 1.03], [.072, 1.09], [.004, 1.18]], C, K.rock); if (a) this.lamp(x, y + .7 * s, z + .35 * s, 2.6 * s + .5, a, 0); return this; }
  // 野点の大きな傘（1色に、ふちの輪だけ）
  kasa(x, y, z, r = .95, c = 0xa83a28) { const g = this.g, n = this.L ? 8 : 16, L = (p, q) => { g.m(q, K.paper, .06); g.lat(x, y, z, p, n); }; g.m(0x3a241a, K.wood); g.cyl(x, y - 1.15, z, .026, 1.52, 6, .020, 0); L([[r, 0], [r * .93, .035]], c); L([[r * .93, .035], [r * .84, .075]], 0xe9dcc0); L([[r * .84, .075], [r * .45, .225], [.03, .345]], c); g.m(0x2a1a12, K.lacq); g.cyl(x, y + .33, z, .05, .07, 6, .03, 1); return this; }
  // のれん（開いている時だけ）
  noren(x, y, z, w, h, c, t, n = 3) { const g = this.g, f = g.w; g.w = f || FL.open; for (let i = 0; i < n; i++) { const a = x - w / 2 + w * i / n + .012, b = x - w / 2 + w * (i + 1) / n - .012, u = sgUV(t || 'blank'), ua = lerp(u[0][0], u[1][0], (a - x + w / 2) / w), ub = lerp(u[0][0], u[1][0], (b - x + w / 2) / w), v0 = u[0][1], v1 = u[2][1]; g.m(c, K.cloth); const i0 = g.nv; g.rd = 255; g.v(a, y - h, z, 0, 0, 1, ua, v0); g.v(b, y - h, z, 0, 0, 1, ub, v0); g.rd = 0; g.v(b, y, z, 0, 0, 1, ub, v1); g.v(a, y, z, 0, 0, 1, ua, v1); g.tri(i0, i0 + 1, i0 + 2); g.tri(i0, i0 + 2, i0 + 3); } g.w = f; this.b(x, y - .015, z, w + .14, .03, .03, 0x3a2417, K.wood, { skip: 'b' }); return this; }
  // 字の札。t＝絵の名。v＝1 でたて長
  sign(x, y, z, w, h, t, c = 0x3a2417, e = .5, o = {}) { const g = this.g; if (o.fr !== 0) this.b(x, y, z - .035, w + .06, h + .06, .05, o.fc ?? 0x3a2417, o.fk ?? K.wood, { skip: 'b' }); g.m(c, K.sign, e); g.quad4([x - w / 2, y + .03, z - .006], [x + w / 2, y + .03, z - .006], [x + w / 2, y + h + .03, z - .006], [x - w / 2, y + h + .03, z - .006], sgUV(t), [0, 0, 1]); return this; }
  // 両面のたて看板（道に突き出す）
  blade(x, y, z, w, h, t, c, e = .8, fc = 0x2a1a12) { const g = this.g; this.b(x, y - .03, z, .07, h + .06, w + .06, fc, K.wood, { skip: '' }); for (const s of [-1, 1]) { g.push(x + s * .04, y, z, s * PI / 2); g.m(c, K.sign, e); g.quad4([-w / 2, 0, 0], [w / 2, 0, 0], [w / 2, h, 0], [-w / 2, h, 0], sgUV(t), [0, 0, 1]); g.pop(); } return this; }

  // ---- 屋根。w×d＝のきの先までの大きさ、y＝のきの高さ、h＝むねまでの高さ
  // t＝切妻の深さ：0 寄棟 / .3〜.6 入母屋 / 1 切妻。c＝色 k＝材 sori＝四すみのそり
  roof(x, y, z, w, d, h, o = {}) {
    const g = this.g, L = this.L, c = o.c ?? 0x59626c, k = o.k ?? K.tile, t = o.t ?? .5, sori = o.sori ?? .16, ry = o.ry || 0, th = o.th ?? .09, q = .34, wc = o.wc ?? 0x4a3120, W = w / 2, D = d / 2, kiri = t >= .999, s1 = kiri ? 1 : t <= .001 ? 1 : 1 - t * .92, inx = kiri ? 0 : D * s1, W2 = Math.max(W - inx, .05), D2 = D * (1 - s1), hy = s => h * (s * (1 - q) + q * s * s), up = (u, s) => kiri ? 0 : sori * Math.pow(Math.abs(u), 5) * Math.pow(1 - Math.min(1, s / Math.max(s1, .01)), 2); g.push(x, y, z, ry); g.m(c, k); const nu = L ? 4 : kiri ? 2 : 8, n1 = L ? 2 : 4, sl = s => Math.hypot(s * D, hy(s)); const S = []; for (let i = 0; i <= n1; i++) S.push(s1 * i / n1); if (s1 < .999) for (let i = 1; i <= (L ? 1 : 2); i++) S.push(lerp(s1, 1, i / (L ? 1 : 2)));
    const hw = s => kiri ? W : lerp(W, W2, Math.min(1, s / s1)), P = (u, s, f) => [hw(s) * u, hy(s) + up(u, s), f * D * (1 - s)];
    // 前と後ろ
    for (const f of [1, -1]) { const n0 = g.nv, N = nu + 1; for (const s of S) for (let i = 0; i <= nu; i++) { const u = (i / nu * 2 - 1), a = P(u, s, f), e = .02, du = sb(P(Math.min(1, u + e), s, f), P(Math.max(-1, u - e), s, f)), ds = sb(P(u, Math.min(1, s + e), f), P(u, Math.max(0, s - e), f)); let n = cr(du, ds); if (n[1] < 0) n = n.map(v => -v); g.v(...a, ...n, a[0], sl(1) - sl(s), 255); } for (let j = 0; j < S.length - 1; j++) for (let i = 0; i < nu; i++) { const a = n0 + j * N + i; if (f > 0) { g.tri(a, a + 1, a + N + 1); g.tri(a, a + N + 1, a + N); } else { g.tri(a, a + N + 1, a + 1); g.tri(a, a + N, a + N + 1); } } }
    // 両わき（寄棟・入母屋）
    if (!kiri) { const Q = (u, s, f) => [f * lerp(W, W2, s / s1), hy(s) + up(u, s), lerp(D, D2, s / s1) * u]; for (const f of [1, -1]) { const n0 = g.nv, N = nu + 1; for (let j = 0; j <= n1; j++) for (let i = 0; i <= nu; i++) { const s = s1 * j / n1, u = i / nu * 2 - 1, e = .02, a = Q(u, s, f), du = sb(Q(Math.min(1, u + e), s, f), Q(Math.max(-1, u - e), s, f)), ds = sb(Q(u, Math.min(s1, s + e), f), Q(u, Math.max(0, s - e), f)); let n = cr(du, ds); if (n[1] < 0) n = n.map(v => -v); g.v(...a, ...n, a[2] + 3.3, sl(s1) - sl(s)); } for (let j = 0; j < n1; j++) for (let i = 0; i < nu; i++) { const a = n0 + j * N + i; if (f < 0) { g.tri(a, a + 1, a + N + 1); g.tri(a, a + N + 1, a + N); } else { g.tri(a, a + N + 1, a + 1); g.tri(a, a + N, a + N + 1); } } } }
    // のき先の厚みと、雪のふち
    const ed = (A, n) => { for (let i = 0; i < A.length - 1; i++) { const [p, r] = [A[i], A[i + 1]]; g.m(wc, K.wood); g.quad4([p[0], p[1] - th, p[2]], [r[0], r[1] - th, r[2]], r, p, [[0, 0], [.1, 0], [.1, 1], [0, 1]], n); g.m(0xffffff, K.skirt); const a = g.nv; g.rd = 0; g.v(p[0], p[1] - .012, p[2], ...n, 0, 0); g.v(r[0], r[1] - .012, r[2], ...n, 1, 0); g.rd = 255; g.v(r[0], r[1] - .004, r[2], ...n, 1, 1); g.v(p[0], p[1] - .004, p[2], ...n, 0, 1); g.rd = 0; g.tri(a, a + 1, a + 2); g.tri(a, a + 2, a + 3); } }, row = f => Array.from({ length: nu + 1 }, (_, i) => P((i / nu * 2 - 1) * f, 0, f)); ed(row(1), [0, 0, 1]); ed(row(-1), [0, 0, -1]); if (!kiri) for (const f of [1, -1]) ed(Array.from({ length: nu + 1 }, (_, i) => { const u = -(i / nu * 2 - 1) * f; return [f * W, up(u, 0), D * u]; }), [f, 0, 0]);
    // のき裏
    if (o.sof !== 0) { g.m(wc, K.wood).sh(.8); g.ao = 150; const u = -th; g.quad4([-W, u, -D], [W, u, -D], [W, u, D], [-W, u, D], [[0, 0], [w * .3, 0], [w * .3, d], [0, d]], [0, -1, 0]); g.ao = 255; }
    // 切妻の三角の壁と、はふ
    if (t > .001) { const xe = kiri ? W - (o.gi ?? .28) : W2 - .10, y0 = kiri ? -.02 : hy(s1) - .03, zz = kiri ? D : D2; for (const f of [1, -1]) { g.m(o.gc ?? 0xe4dccb, o.gk ?? K.plas); const a = [f * xe, y0, f * zz], b = [f * xe, y0, -f * zz], e = [f * xe, h - .03, 0]; g.tri3(a, b, e, [0, 0, zz * 2, 0, zz, h]); if (!L) { this.b(f * (xe + .02), y0 + (h - y0) * .30, 0, .04, .06, zz * 1.25, wc, K.wood, { skip: 'db' }); this.b(f * (xe + .02), y0, 0, .04, (h - y0) * .86, .07, wc, K.wood, { skip: 'dbt' }); } const X = f * (kiri ? W : W2), zs = kiri ? [0, .5, 1] : [s1, (s1 + 1) / 2, 1]; for (const m of [1, -1]) for (let i = 0; i < zs.length - 1; i++) { const p = [X, hy(zs[i]) - .13, m * D * (1 - zs[i])], r = [X, hy(zs[i + 1]) - .13, m * D * (1 - zs[i + 1])]; g.m(o.hc ?? wc, K.wood); const n = [f, 0, 0], a = [p, r, [r[0], r[1] + .15, r[2]], [p[0], p[1] + .15, p[2]]]; if (f * m > 0) g.quad4(a[0], a[1], a[2], a[3], [[0, 0], [0, 1], [.15, 1], [.15, 0]], n); else g.quad4(a[1], a[0], a[3], a[2], [[0, 0], [0, 1], [.15, 1], [.15, 0]], n); } } }
    // むねと、すみのむね
    const rc = o.rc ?? c, xr = kiri ? W : W2, bar = (a, b, r) => { const m = g.nv; g.m(rc, k === K.tile ? K.lacq : k).sh(.86); g.log(a, b, r, L ? 4 : 5); }; { const r = o.rr ?? .085; g.m(rc, K.lacq).sh(.80); g.bx(0, h - .02, 0, xr * 2 + .06, r * 1.7, r * 1.7, .02, { g: 'x', skip: 'd' }); g.m(0xffffff, K.skirt); if (!L) for (const f of [1, -1]) { g.m(rc, K.lacq).sh(.75); g.bx(f * (xr + .02), h - .05, 0, .09, r * 2.9, r * 2.3, .02, { skip: 'd' }); } } if (!kiri && !L) for (const a of [1, -1]) for (const f of [1, -1]) { let p = null; for (let i = 0; i <= 3; i++) { const s = s1 * i / 3, r = P(a, s, f); r[1] += .03; if (p) bar(p, r, .045); p = r; } } g.pop(); return this;
  }
  // 1階と2階のあいだの、ひさしの屋根（正面だけ、または、ぐるり）
  hisashi(x, y, z, w, d, h, o = {}) { const g = this.g, c = o.c ?? 0x59626c, k = o.k ?? K.tile, wc = 0x4a3120; g.push(x, y, z, o.ry || 0); g.m(c, k); const n = nz([0, d, h]), l = Math.hypot(d, h); g.quad4([-w / 2, 0, d], [w / 2, 0, d], [w / 2, h, 0], [-w / 2, h, 0], [[0, l], [w, l], [w, 0], [0, 0]], n); g.m(wc, K.wood); g.quad4([-w / 2, -.07, d], [w / 2, -.07, d], [w / 2, 0, d], [-w / 2, 0, d], [[0, 0], [.07, 0], [.07, w], [0, w]], [0, 0, 1]); g.m(0xffffff, K.skirt); { const a = g.nv; g.v(-w / 2, -.01, d, 0, 0, 1, 0, 0); g.v(w / 2, -.01, d, 0, 0, 1, 1, 0); g.rd = 255; g.v(w / 2, 0, d, 0, 0, 1, 1, 1); g.v(-w / 2, 0, d, 0, 0, 1, 0, 1); g.rd = 0; g.tri(a, a + 1, a + 2); g.tri(a, a + 2, a + 3); } g.m(wc, K.wood).sh(.7); g.ao = 140; g.quad4([-w / 2, -.07, 0], [w / 2, -.07, 0], [w / 2, -.07, d], [-w / 2, -.07, d], [[0, 0], [1, 0], [1, 1], [0, 1]], [0, -1, 0]); g.ao = 255; for (const f of [1, -1]) { g.m(wc, K.wood); const a = [f * w / 2, -.07, d], b = [f * w / 2, -.07, 0], e = [f * w / 2, h, 0]; f > 0 ? g.tri3(a, b, e) : g.tri3(b, a, e); } g.pop(); return this; }
  // 平らな屋根と、ふちの立ち上がり
  flat(x, y, z, w, d, c = 0x8a857c, p = .22) { this.b(x, y, z, w, .06, d, c, K.conc, { skip: 'd' }); for (const s of [-1, 1]) { this.b(x, y, z + s * (d / 2 - .05), w, p, .10, c, K.conc, { skip: 'd' }); this.b(x + s * (w / 2 - .05), y, z, .10, p, d - .2, c, K.conc, { skip: 'd' }); } return this; }
  // 基礎の石：坂でも浮かないように、下へのばす
  base(w, d, c = 0x8d8880, k = K.pave, y = .12) { this.b(0, -2.6, 0, w, 2.6 + y, d, c, k, { skip: 'd' }); return this; }
  // 石段（正面の入口へ）
  steps(x, z, w, n = 3, h = .12) { for (let i = 0; i < n; i++) this.b(x, -.6, z + i * .16, w, .6 + h - i * h / n, .16, 0xa39c90, K.rock, { skip: 'db' }); return this; }
  // つた・草の札（葉の絵）
  card(x, y, z, s, gr, n, o = {}) { const g = this.g, p = g.at(x, y, z), m = g.X, r = v => [m[0] * v[0] + m[3] * v[1] + m[6] * v[2], m[1] * v[0] + m[4] * v[1] + m[7] * v[2], m[2] * v[0] + m[5] * v[1] + m[8] * v[2]]; this.cd.push({ p, s, r: o.r ?? this.R() * TAU, g: gr, k: o.k ?? this.R(), up: o.up ?? .5, n: nz(r(n)), t: nz(r(o.t || n)), q: o.q ?? 1, id: this.id }); return this; }
}
