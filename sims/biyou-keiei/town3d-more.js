// 美容室の街：そのほかの美容室の小さな灯・くらべるコンビニの印・予約サイトの大きなスマホ・独立した人の店をつなぐ金とプラムの糸
import { TAU, PI, rng, clamp, lerp, smooth } from './town3d-geo.js';
import { HX, HZ } from './town3d-plan.js';
import { PhoneUI } from './town3d-tex.js';
import { HD } from './town3d-ground.js';
import { Yarn } from './town3d-yarn.js';
import { DESK, SHB } from './town3d-desk.js';
const fr = v => v - Math.floor(v), GOLD = [1, .70, .30], PLUM = [.80, .20, .62], APR = [1, .58, .30], hex = c => '#' + c.toString(16).padStart(6, '0');

export class More {
  // 使っている字（書体の読みこみ用）
  text() { const L = this.L || []; return '予約サイトこの街の美容室件クーポンのせていないので、出てこない0123456789' + L.map(c => this.v.cs[c.slot]?.name || '').join(''); }
  constructor(v) { this.v = v; this.P = []; this.C = []; this.ph = new PhoneUI(); v.U.uPhone.value = this.ph.t; this.y = new Yarn(); this.T = new Map(); this.wc = 0; this.ct = 0; this.keep = null; this.reg = { all: 1, cx: 0, cz: .7, hz: 15.3, w: 21 }; }
  // 街ができた時：灯を置く場所を、まんべんなく散るように決めておく（同じ街なら、いつも同じ場所・同じ順番）
  build() {
    const v = this.v, H = v.B.H, r = rng(v.st.seed * 77 + 5), q = []; for (const s of v.pl.sites) { if (s.use === 'field') continue; const n = Math.max(1, Math.round(s.w / 1.9)), c = Math.cos(s.ry), k = Math.sin(s.ry); for (let i = 0; i < n; i++) { const lx = ((i + .5) / n - .5) * s.w, lz = -s.d * .14, x = s.x + c * lx + k * lz, z = s.z - k * lx + c * lz; if (Math.abs(x) > HX - .7 || Math.abs(z) > HZ - .7) continue; const y = H.max(x, z, .42); if (y > .3 && y < 5.5) q.push({ x, z, y, lot: s.id, a: 0, u: r(), d: 0, conv: s.use === 'conv' }); } }
    // いちばん遠い所から順に
    const S = v.CL.L.map(c => [c.p[0], c.p[2]]), far = p => { let m = 99; for (const [x, z] of S) m = Math.min(m, Math.hypot((p.x - x), (p.z - z) * 1.15)); return m; }; const L = q.filter(p => !p.conv); for (const p of L) p.m = far(p); this.P = []; while (L.length && this.P.length < 150) { let b = 0, m = -1; for (let i = 0; i < L.length; i++) { const s = Math.min(L[i].m, 3.2) + L[i].u * .9; if (s > m) { m = s; b = i; } } const p = L.splice(b, 1)[0]; this.P.push(p); for (const o of L) o.m = Math.min(o.m, Math.hypot(p.x - o.x, (p.z - o.z) * 1.15)); }
    // コンビニ：ほんとうに建っている店が先。足りない分は、ほかの建物の1階
    const K = q.filter(p => p.conv), seen = new Set(); this.C = K.filter(p => !seen.has(p.lot) && seen.add(p.lot)); const R = this.P.slice().reverse(); for (const g of [4.4, 3.2, 2.2]) for (const p of R) { if (this.C.length >= 26) break; if (this.C.every(o => o.w !== p && Math.hypot(o.x - p.x, o.z - p.z) > g)) this.C.push({ ...p, a: 0, w: p }); }
    this.n0 = -1; this.sync(1);
  }
  // いくつ灯すか。店が開いてふさがった敷地は飛ばす
  sync(jump) {
    const v = this.v, n = v.st.others | 0, H = v.hide, open = v.cs.filter(c => c && c.st === 'open').length, nc = v.st.conv ? Math.max(1, Math.round((n + open) / 5)) : 0; const use = new Set(); let m = 0; for (const p of this.C) { p.on = m < nc && !H.has(p.lot) ? 1 : 0; m += p.on; if (p.on && p.w) use.add(p.w); } let k = 0; for (const p of this.P) { const ok = !H.has(p.lot) && k < n && !use.has(p); p.on = ok ? 1 : 0; if (ok) k++; } let i = 0; for (const p of this.P) if (p.on && p.a < .5) p.d = jump ? 0 : (i++ % 40) * .035; i = 0; for (const p of this.C) if (p.on && p.a < .5) p.d = jump ? 0 : i++ * .06; this.nc = nc; this.no = k; if (jump) for (const p of [...this.P, ...this.C]) p.a = p.on;
  }
  // 出来事：独立
  event(id, k) { if (k !== 'indep') return; const v = this.v, c = v.byId.get(id); v.fx.E = v.fx.E.filter(e => !(e.id === id && e.k === 'open')); if (!c || c.me) return; c.bw = 0; if (v.calm) { c.bw = 1; c.dkT = 0; v.life.sw = v.life.go = null; this.keep = id; } else { v.lotD[c.lot * 4 + 2] = 1; v.lotT.needsUpdate = true; } v.lmQ = 1; this.rl = c.dkT; }
  pre(t, dt) {
    const v = this.v, st = v.st, J = v.jump, key = [st.others, st.conv ? 1 : 0, st.rivals.map(c => c.st[0]).join(''), v.hide.size].join('|'); if (key !== this.key) { this.key = key; this.sync(J); } const step = (a, b, s) => J ? b : clamp(a + clamp(b - a, -(dt || 0) * s, (dt || 0) * s)); for (const L of [this.P, this.C]) for (const p of L) { if (p.d > 0) { p.d -= dt || 0; if (!J) continue; } p.a = step(p.a, p.on, 2.6); } this.wc = step(this.wc, st.conv ? 1 : 0, 1.6); this.ct = st.conv ? J ? 99 : this.ct + (dt || 0) : 0; const W = v.fx.vw, D = v.lotD; let ch = 0; for (const c of v.CL.L) { c.fam = W.family * (c.me || c.kind === 'ex' ? 0 : 1); const o = c.lot * 4 + 1, y = 1 - c.fam * .8; if (Math.abs(D[o] - y) > .002) { D[o] = y; ch = 1; } } if (ch) v.lotT.needsUpdate = true; if (this.rl && t >= this.rl) { this.rl = 0; v.lmQ = 1; }
    { const u = smooth(0, 1, this.wc); this.dk = []; if ((v.far || 0) > .12) for (const [k, x, z, w, s, dx, dz] of DESK) { if (u > .985 && dx) continue; const e = u * u, q = [k, x + dx * e, z + dz * e, w + (dx ? Math.sign(dx) * e * .8 : 0), s]; this.dk.push(q); v.fx.obs.push([k, q[1], -HD + .012 * s, q[2], q[3], PI / 2, s, 0xffffff, 1]); } }
    // 予約サイトのスマホ：上から、強い順
    if (W.yoyaku > .01) { const Y = v.fx.yl || new Map(), L = v.CL.L.filter(c => v.cs[c.slot]?.st === 'open'), on = L.filter(c => Y.has(c.id)).sort((a, b) => Y.get(a.id) - Y.get(b.id)); this.ph.draw(on.map(c => ({ id: c.id, name: v.cs[c.slot].name, yoy: v.cs[c.slot].yoy, me: c.me, c: hex(c.me ? 0x8a3f80 : c.col) })), L.filter(c => !on.includes(c)).map(c => c.id), on.length + (st.others | 0), v.cs[0] && { id: 'me', name: v.cs[0].name }, this.reg.all ? 0 : 1); this.L = on; const s = this.size(), g = smooth(0, 1, W.yoyaku), [x, y0, z] = this.at(), y = y0 + s * .5 * .96 - (1 - g) * s * .55; v.fx.obs.push(['phone', x, y, z, v.yaw || -.38, this.pit = .26, s * lerp(.6, 1, g), 0xffffff, 1.5]); this.pc = [x, y, z, s * lerp(.6, 1, g)]; }
  }
  // スマホの大きさと足もと。広い画面＝台の右のおく、机の上に立つ（左上には鏡の札がのる）。せまい画面＝見えている所のうしろ
  size() { return this.reg.all ? 27 : 21; }
  at() { const r = this.reg; return r.all ? [HX + 9, -HD, -HZ] : [clamp(r.cx + 3.5, -17, 17), 5.0, Math.max(r.cz - r.hz - 1.5, -HZ - 2)]; }
  // スマホの画面の、その店の行の場所（世界の座標）
  row(id, u = .5) { const [x, y, z, s] = this.pc, yr = (this.ph.y[id] ?? .05) - .5, a = this.v.yaw || -.38, p = this.pit, ly = yr * .97 * s, lx = (u - .5) * .52 * s, Y = ly * Math.cos(p) + .02 * s * Math.sin(p), Z = .02 * s * Math.cos(p) - ly * Math.sin(p); return [x + lx * Math.cos(a) + Z * Math.sin(a), y + Y, z - lx * Math.sin(a) + Z * Math.cos(a)]; }
  yoyR(y) { return y > .02 ? .7 + 5.6 * y : 0; }

  // 小さな看板（life が呼ぶ）
  minis(add, cy, far, t) {
    const v = this.v, W = v.fx.vw, s0 = lerp(.26, .42, far) * (1 + .30 * this.wc) * (1 - .30 * W.ai - .25 * W.seo - .45 * W.family - .2 * W.yoyaku), dk = Math.max(W.ai, W.seo * .8, W.family * .7, W.yoyaku * .5); for (let i = 0; i < this.P.length; i++) { const p = this.P[i]; if (p.a < .02) continue; const a = p.a < 1 ? 1 - (1 - p.a) ** 3 + Math.sin(p.a * PI) * .35 : 1, s = s0 * a; add('mini', p.x, p.y + s * 1.72, p.z, cy * .92 + (v.calm ? 0 : .22 * Math.sin(t * .6 + i * 1.7)), lerp(.10, .42, far), s, dk > .5 ? 0x7d6468 : 0xf6b487, dk > .5 ? .7 : 1); }
  }
  // 糸（縄）：A から B へ、山なりに。g＝どこまでのびたか
  yarn(A, B, h, g, a, w, tp = 0) { const L = Math.hypot(B[0] - A[0], B[1] - A[1], B[2] - A[2]), P = u => [lerp(A[0], B[0], u), lerp(A[1], B[1], u) + h * 4 * u * (1 - u), lerp(A[2], B[2], u)]; this.y.strip(P, L * 1.08, g, a, w, 0, this.v.cam, clamp(Math.round(L * 2.2), 14, this.v.lite ? 26 : 56), tp); return P; }
  // 細い1本：美容師の手もとから、お客さんへ（少したるむ）
  hair(A, B, a, w) { const L = Math.hypot(B[0] - A[0], B[1] - A[1], B[2] - A[2]), P = u => [lerp(A[0], B[0], u), lerp(A[1], B[1], u) - Math.min(.30, L * .10) * 4 * u * (1 - u), lerp(A[2], B[2], u)]; this.y.strip(P, L, 1, a, w, 1, this.v.cam, 10); }

  tick(t, dt, ex, Wh) { this.y.begin(); this.v.U.uYB.value = this.v.fx.bp * .92; this.draw(t, dt, ex, Wh); this.v.m.Y.visible = this.y.end(); }
  draw(t, dt, ex, Wh) {
    const v = this.v, fx = v.fx, W = fx.vw, nt = v.night, bp = fx.bp, lite = v.lite, far = v.far || 0, z = lerp(.7, 1, far);
    for (const [k, x, y, w, s] of this.dk || []) { const [c, m] = SHB[k], q = v.U.uKey.value, h = -.045 * s / Math.max(q.y, .3), a = Math.sin(w), b = Math.cos(w); for (const [f, al] of [[1, .50], [.25, .42]]) fx.put(fx.a, x - a * m * s + q.x * h * f, -HD + .02, y - b * m * s + q.z * h * f, w, c * s, c * s, 6, 0, .045, .028, .050, al * lerp(1, .75, nt), fx.uv(k)); }
    // 街じゅうの灯
    { const g = lerp(.16, .62, Math.max(nt, v.X.dim * .7)) * (1 - W.map * .8), k = lerp(1.0, 1.9, Math.max(nt, v.glow)); for (let i = 0; i < this.P.length; i++) { const p = this.P[i]; if (p.a < .05) continue; const y = p.y + lerp(.26, .42, far) * 1.72, b = p.a < 1 ? 1 + 2.2 * Math.sin(p.a * PI) : 1 + .16 * Math.sin(t * 1.7 + i * 2.4); fx.s('glow', p.x, y, p.z, k * b * z, k * b * z, APR, g * b * p.a, 1); } }
    // コンビニの印（くらべる時だけ）
    if (this.wc > .01) for (let i = 0; i < this.C.length; i++) { const p = this.C[i]; if (p.a < .02) continue; const a = p.a < 1 ? 1 - (1 - p.a) ** 3 + Math.sin(p.a * PI) * .4 : 1, s = lerp(.75, 1.30, far) * a, y = p.y + s * .62 + .05 * Math.sin(t * 1.8 + i); fx.s('conv', p.x, y, p.z, s, s, Wh, a, 0, 0); fx.s('glow', p.x, y, p.z, 2.6, 2.6, [.30, .68, 1], .55 * Math.max(nt, v.X.dim) * p.a, 1); }
    if (this.wc > .01 && this.reg.all !== undefined && v.fo === 'all') this.rows(t, ex, Wh);
    // 予約サイト：スマホの行から、店の看板へ、予約の札が飛んでくる。札の山の高さ＝のせ方の強さ
    if (W.yoyaku > .02 && this.L) { const k = W.yoyaku; for (const c of v.CL.L) { const q = v.cs[c.slot]; if (q?.st !== 'open') continue; const yv = c._yoy ?? 0, R = this.yoyR(yv) * k, T = c.kan, ts = c.ts || T[3], y0 = c.top + .06; if (R < .1) continue; const n = Math.max(1, Math.round(R / .30)); for (let i = 0; i < n; i++) { const w = 1.12 * z * (1 + .05 * Math.sin(i * 2.7)); fx.s('tick', T[0] + .05 * Math.sin(i * 1.9 + c.slot), y0 + (i + .5) * (R / n), T[2] + .02, w, w, c.me ? [1.12 * ex, .92 * ex, 1.06 * ex] : Wh, k, 0, 0, .10 * Math.sin(i * 2.3 + c.slot)); } if (c.me || this.L[0] === c) { const m = c.me ? [1, .46, .86] : GOLD; fx.put(fx.a, c.p[0], .055, c.p[2], 0, 4.6, 4.6, 2, .8, m[0] * bp, m[1] * bp, m[2] * bp, .55 * k, UVsoft(fx)); } }
      const m = lite ? 3 : 7; this.L.slice(0, 9).forEach((c, r) => { const a = this.row(c.id, .5), T = c.kan, b = [T[0], (c.sy ?? T[1]) + (c.ts || 1) * .4, T[2]], h = 2.4 + r * .15, n = Math.max(1, Math.round(m * (1 - r * .09))); for (let i = 0; i < n; i++) { const u = fr(i / n + t * (.24 - r * .008) + r * .13), x = lerp(a[0], b[0], u), y = lerp(a[1], b[1], u) + h * 4 * u * (1 - u), zz = lerp(a[2], b[2], u), f = smooth(0, .10, u) * smooth(1, .9, u) * k, s = .74 * z * (r < 3 ? 1.1 : .9); fx.s('tick', x, y, zz, s, s, Wh, f, 0, 0, .3 * Math.sin(t * 2 + i * 2 + r)); fx.s('glow', x, y, zz, s * 1.5, s * 1.5, c.me ? [1, .46, .86] : APR, .35 * f, 1); } }); }
    // 弟子の木
    const me = v.byId.get('me'); if (!me) return; const A = [me.kan[0], (me.sy ?? me.kan[1]) + (me.ts || 1) * .15, me.kan[2]]; let any = 0;
    for (const c of v.CL.L) {
      if (c.kind !== 'ex' || c.wip || c.me) continue; const q = v.cs[c.slot]; if (q?.st === 'closed') continue; const ev = fx.E.find(e => e.k === 'indep' && e.id === c.id), k = ev ? t - ev.t : -1; let g = this.T.get(c.id) || 0; const T = c.kan, B = [T[0], (c.sy ?? T[1]) - (c.ts || 1) * .02, T[2]], L = Math.hypot(B[0] - A[0], B[2] - A[2]), h = 1.2 + L * .17;
      if (ev && k < 7.4 && !v.calm) { this.indep(ev, c, k, t, dt, ex, Wh, A, B, h); g = k > c.dkT - ev.t ? 1 : 0; this.T.set(c.id, g); any = 1; continue; }
      const want = this.keep === c.id ? 1 : W.family > .3 ? 1 : 0; g = v.jump ? want : clamp(g + clamp(want - g, -(dt || 0) * 1.2, (dt || 0) * .85)); this.T.set(c.id, g); const al = this.keep === c.id ? 1 : clamp(W.family * 1.4); if (g < .01 || al < .02) continue; any = 1; const P = this.yarn(A, B, h, smooth(0, 1, g), al, 1.05 * z); this.beads(P, g, al, t, c, bp, z); if (g > .97) { fx.s('rays', ...B, 4.6, 4.6, [bp * .9, bp * .62, bp * .30], .38 * al, 1, 0, t * .15); fx.put(fx.a, c.p[0], .06, c.p[2], 0, 4.4, 4.4, 2, .8, GOLD[0] * bp, GOLD[1] * bp, GOLD[2] * bp, .55 * al, UVsoft(fx)); }
    }
    if (any && W.family > .02) { fx.s('rays', ...A, 6.6, 6.6, [bp, bp * .60, bp * .42], .50 * W.family, 1, 0, -t * .10); fx.put(fx.a, me.p[0], .06, me.p[2], 0, 6, 6, 2, .8, bp, bp * .5, bp * .7, .6 * W.family, UVsoft(fx)); }
  }
  // 机の上：コンビニ1軒のうしろに、美容室が5軒ずつならぶ。街の印が、1つずつ飛んできて列になる
  slot(i, r) { const R = this.reg, nc = Math.max(1, this.nc), w = R.all ? 21.5 : R.w - 1.2, sx = Math.min(R.all ? 2.85 : 2.1, w * 2 / nc), sz = this.rz(); return [R.cx + (i % nc - (nc - 1) / 2) * sx + (R.all ? 1.2 : .9), -HD, HZ + 2.6 + (5.6 - r + (r ? 0 : .30)) * sz]; }
  rz() { return this.reg.all ? 1.86 : 1.40; }
  far() { return HZ + 2.6 + 6.6 * this.rz(); }
  rows(t, ex, Wh) {
    const v = this.v, fx = v.fx, k = this.wc, S = v.CL.L.filter(c => v.cs[c.slot]?.st === 'open').map(c => [c.kan[0], c.sy ?? c.kan[1], c.kan[2]]).concat(this.P.filter(p => p.on).map(p => [p.x, p.y + .8, p.z])), C = this.C.filter(p => p.on).map(p => [p.x, p.y + .8, p.z]), nc = Math.max(1, this.nc), z = this.reg.all ? 2.55 : 1.80, one = (cell, i, r, P, d, col) => { const u = clamp((this.ct - d) / .85); if (u <= 0) return; const e = 1 - (1 - u) ** 2.6, E = this.slot(i, r), h = Math.sin(e * PI) * 5.5, x = lerp(P[0], E[0], e), y = lerp(P[1], E[1], e) + h + (u >= 1 ? Math.abs(Math.sin(Math.min(1, (this.ct - d - .85) / .35) * PI)) * .35 : 0), Z = lerp(P[2], E[2], e), s = z * lerp(.75, 1, e); if (e > .9) fx.put(fx.a, E[0], -HD + .02, E[2] + .05, 0, z * .95, z * .42, 6, 0, .05, .03, .06, .42 * k * (e - .9) * 10, fx.uv('blob')); fx.s(cell, x, y, Z, s, s, Wh, k, 0, 4); if (v.X.dim > .05) fx.s('glow', x, y + s * .55, Z, s * 1.7, s * 1.7, col, .34 * k * v.X.dim, 1); };
    C.slice(0, nc).forEach((p, i) => one('conv', i, 0, p, .5 + i * .045, [.30, .68, 1])); for (let r = 5; r >= 1; r--) for (let i = 0; i < nc; i++) { const j = (r - 1) * nc + i, p = S[j]; if (p) one('tsal', i, r, p, 1.1 + j * .022, APR); } const n5 = Math.min(5, Math.ceil(S.length / nc)), a = k * clamp(this.ct / .8), [x0, y0, z0] = this.slot(0, 0), [, , z1] = this.slot(0, (n5 + 1) / 2), q = this.reg.all ? 4.6 : 3.4; fx.s('lbc', x0 - q * .72 - z * .4, y0 + z * .55, z0, q, q, Wh, a, 0, 0); fx.s('lbs', x0 - q * .72 - z * .4, y0 + z * .55, z1, q, q, Wh, a, 0, 0);
  }
  beads(P, g, a, t, c, bp, z) { const fx = this.v.fx, n = this.v.lite ? 2 : 5; for (let i = 0; i < n; i++) { const u = fr(t * .22 + i / n + c.slot * .17); if (u > g) continue; const p = P(u), f = smooth(0, .06, u) * smooth(1, .94, u) * a; fx.s('glow', ...p, 1.9 * z, 1.9 * z, [bp, bp * .72, bp * .34], f, 1); fx.s('soft', ...p, .42 * z, .42 * z, [1.7 * bp, 1.5 * bp, 1.1 * bp], f, .5); } }
  // お客さんは、人につく：美容師の手もとから、ついて行くお客さん1人ずつへ、細い糸
  tie(H, z, a = 1) { for (const [x, y, h] of this.v.life.tail || []) if (h > .2) this.hair(H, [x, h * .70, y], a, .15 * z); }
  // 独立（見せ場）：糸を引いて歩く → 着いたら灯がともり、看板に糸が結ばれる
  indep(e, c, k, t, dt, ex, Wh, A, B, h) {
    const v = this.v, fx = v.fx, bp = fx.bp, w = v.life.walk, me = v.byId.get('me'), T1 = (c.dkT || e.t) - e.t, q = k - T1, z = lerp(.7, 1, v.far || 0), K = fx.R, fd = smooth(7.2, 6.2, k), keep = fx.vw.family > .5 ? 1 : fd;
    // はじめ：自分の店の看板がゆれて、光の輪
    if (k < .5) me.pop = Math.max(me.pop || 0, Math.sin(k / .5 * PI)); for (let i = 0; i < 2; i++) { const u = clamp((k - i * .18) / 1.1); if (u > 0 && u < 1) fx.put(fx.a, me.p[0], .07, me.p[2], 0, 1 + u * 8, 1 + u * 8, 2, .7, bp, bp * .5, bp * .8, (1 - u) * .9, UVring(fx)); }
    // 歩いているあいだ：看板から、手もとまで、糸がのびる
    if (w && q < .02) { const H = [w[0], w[1] * .62, w[2]], l = Math.hypot(H[0] - A[0], H[2] - A[2]); this.yarn(A, H, .6 + l * .20, 1, smooth(0, .3, k), .84 * z, .62); this.tie(H, z); fx.s('glow', H[0], H[1], H[2], 1.4 * z, 1.4 * z, [bp, bp * .7, bp * .35], .8, 1); fx.put(fx.a, w[0], .05, w[2], 0, 2.4 * z, 2.4 * z, 2, .6, bp, bp * .55, bp * .75, .75, UVsoft(fx)); for (const [x, y] of v.life.tail || []) fx.put(fx.a, x, .046, y, 0, 1.25 * z, 1.25 * z, 2, .6, bp * .95, bp * .55, bp * .30, .45, UVsoft(fx)); (this.tl ||= []).push([w[0], w[2], t]); }
    if (this.tl) { this.tl = this.tl.filter(p => t - p[2] < 2.6).slice(-140); for (let i = 0; i < this.tl.length; i += 2) { const [a, b, s] = this.tl[i], u = (t - s) / 2.6; fx.put(fx.a, a, .045, b, 0, .62 * z, .62 * z, 2, .6, bp, bp * .66, bp * .34, (1 - u) * .55, UVsoft(fx)); } if (!this.tl.length) this.tl = null; }
    if (q < 0) return; if (w) this.tie([w[0], w[1] * .62, w[2]], z, smooth(2.0, 1.2, q));
    // 着いた：糸が看板へ上がって結ばれ、店に灯
    const u = clamp(q / .42), s = 1 - (1 - u) ** 3, H = [lerp(c.dr[0], B[0], s), lerp(.7, B[1], s), lerp(c.dr[2], B[2], s)], P = this.yarn(A, H, lerp(.6 + Math.hypot(H[0] - A[0], H[2] - A[2]) * .20, h, s), 1, keep, lerp(.84, 1.05, s) * z, .62 * (1 - s)); this.beads(P, 1, keep, t, c, bp, z); const b = clamp((q - .30) / .5); c.bw = b <= 0 ? 0 : 1 + Math.sin(b * PI) * .55; if (q < .12) c.fl = 1; if (q > .30 && q < .42) c.pop = 1.3; const X = c.p[0], Z = c.p[2], fl = smooth(0, .12, q) * smooth(1.6, .3, q); fx.s('glow', B[0], B[1], B[2], 10 * z, 10 * z, [bp, bp * .74, bp * .46], .8 * fl, 1); fx.s('rays', ...B, 7.0 * z, 7.0 * z, [bp, bp * .66, bp * .34], .30 * smooth(.1, .5, q) * fd, 1, 0, t * .25); fx.put(fx.a, X, .06, Z, 0, 6.5, 6.5, 2, .8, bp, bp * .62, bp * .34, .85 * smooth(0, .3, q) * fd, UVsoft(fx));
    for (let i = 0; i < 3; i++) { const r = clamp((q - .1 - i * .20) / 1.4); if (r > 0 && r < 1) fx.put(fx.a, X, .07, Z, 0, 1 + r * 12, 1 + r * 12, 2, .7, bp, bp * (i & 1 ? .45 : .70), bp * (i & 1 ? .75 : .34), (1 - r) ** 1.6 * .62, UVring(fx)); }
    for (let i = 0; i < (v.lite ? 26 : 70); i++) { const r = K[i + 60], a = q - .25 - r[0] * .22; if (a < 0 || a > 3.0) continue; const an = r[1] * TAU, d = a * (.9 + r[2] * 1.7), C = [[1, .62, .34], [.85, .25, .62], [1, .82, .40], [1, .94, .86], [.92, .42, .50], [.72, .60, .95]][i % 6], y = B[1] + .2 + a * (2.4 + r[3] * 1.8) - 1.75 * a * a; if (y < .05) continue; fx.s(i % 3 ? 'petal' : 'square', B[0] + Math.cos(an) * d, y, B[2] + Math.sin(an) * d * .8, .26 * z * (.3 + .7 * Math.abs(Math.cos(a * 5 + i))), .24 * z, C.map(q => q * ex * 1.05), smooth(3.0, 2.2, a), 0, 0, a * 4 + i); }
    for (let i = 0; i < 9; i++) { const r = K[i + 150], a = fr(q * .7 + r[0]); fx.s('spark', B[0] + (r[1] - .5) * 3 * z, B[1] + (r[2] - .5) * 2.6 * z, B[2] + .5, .8 * Math.sin(a * PI) * z, .8 * Math.sin(a * PI) * z, [bp * 1.1, bp * .95, bp * .7], fd, 1, 0, r[3]); }
  }
}
const UVsoft = fx => fx.uv('soft'), UVring = fx => fx.uv('ring');
