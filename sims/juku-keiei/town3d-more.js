// 塾の街：そのほかの塾の小さな灯り・くらべるコンビニの印・「塾をくらべる」の大きなスマホ・独立した先生の店へ、灯りがうつっていく列
import { TAU, PI, rng, clamp, lerp, smooth } from './town3d-geo.js';
import { HX, HZ } from './town3d-plan.js';
import { PhoneUI } from './town3d-tex.js';
const fr = v => v - Math.floor(v), WARM = [1, .60, .20], SOFT = [1, .70, .36], MEC = 0xffb73a, hex = c => '#' + c.toString(16).padStart(6, '0');

export class More {
  // 使っている字（書体の読みこみ用）
  text() { const L = this.L || []; return '塾をくらべる件入会無料体験のせていないので、出てこない0123456789' + L.map(c => this.v.cs[c.slot]?.name || '').join(''); }
  constructor(v) { this.v = v; this.P = []; this.C = []; this.ph = new PhoneUI(); v.U.uPhone.value = this.ph.t; this.wc = 0; this.ct = 0; this.keep = null; this.reg = { all: 1, cx: 0, cz: .7, hz: 15.3, w: 21 }; }
  // 街ができた時：印を置く場所を、まんべんなく散るように決めておく（同じ街なら、いつも同じ場所・同じ順番）
  build() {
    const v = this.v, H = v.B.H, r = rng(v.st.seed * 77 + 5), q = []; for (const s of v.pl.sites) { if (s.use === 'field') continue; const n = Math.max(1, Math.round(s.w / 1.9)), c = Math.cos(s.ry), k = Math.sin(s.ry); for (let i = 0; i < n; i++) { const lx = ((i + .5) / n - .5) * s.w, lz = -s.d * .14, x = s.x + c * lx + k * lz, z = s.z - k * lx + c * lz; if (Math.abs(x) > HX - .7 || Math.abs(z) > HZ - .7) continue; const y = H.max(x, z, .42); if (y > .3 && y < 5.5) q.push({ x, z, y, lot: s.id, a: 0, u: r(), d: 0, conv: s.use === 'conv' }); } }
    // いちばん遠い所から順に
    const S = v.CL.L.map(c => [c.p[0], c.p[2]]), far = p => { let m = 99; for (const [x, z] of S) m = Math.min(m, Math.hypot(p.x - x, (p.z - z) * 1.15)); return m; }, L = q.filter(p => !p.conv); for (const p of L) p.m = far(p); this.P = []; while (L.length && this.P.length < 150) { let b = 0, m = -1; for (let i = 0; i < L.length; i++) { const s = Math.min(L[i].m, 3.2) + L[i].u * .9; if (s > m) { m = s; b = i; } } const p = L.splice(b, 1)[0]; this.P.push(p); for (const o of L) o.m = Math.min(o.m, Math.hypot(p.x - o.x, (p.z - o.z) * 1.15)); }
    // コンビニ：ほんとうに建っている店が先。足りない分は、ほかの建物の1階
    const K = q.filter(p => p.conv), seen = new Set(); this.C = K.filter(p => !seen.has(p.lot) && seen.add(p.lot)); const R = this.P.slice().reverse(); for (const g of [4.4, 3.2, 2.2]) for (const p of R) { if (this.C.length >= 26) break; if (this.C.every(o => o.w !== p && Math.hypot(o.x - p.x, o.z - p.z) > g)) this.C.push({ ...p, a: 0, w: p }); }
    this.sync(1);
  }
  // いくつ灯すか。塾が開いてふさがった敷地は飛ばす
  sync(jump) {
    const v = this.v, n = v.st.others | 0, H = v.hide, open = v.cs.filter(c => c && c.st === 'open').length, nc = v.st.conv ? Math.max(1, Math.round((n + open) / 5)) : 0, use = new Set(); let m = 0; for (const p of this.C) { p.on = m < nc && !H.has(p.lot) ? 1 : 0; m += p.on; if (p.on && p.w) use.add(p.w); } let k = 0; for (const p of this.P) { const ok = !H.has(p.lot) && k < n && !use.has(p); p.on = ok ? 1 : 0; if (ok) k++; } let i = 0; for (const p of this.P) if (p.on && p.a < .5) p.d = jump ? 0 : (i++ % 40) * .035; i = 0; for (const p of this.C) if (p.on && p.a < .5) p.d = jump ? 0 : i++ * .06; this.nc = nc; this.no = k; if (jump) for (const p of [...this.P, ...this.C]) p.a = p.on;
  }
  // 出来事：独立。着くまで、新しい塾は暗いまま
  event(id, k) { if (k !== 'indep') return; const v = this.v, c = v.byId.get(id); v.fx.E = v.fx.E.filter(e => !(e.id === id && e.k === 'open')); if (!c || c.me) return; c.bw = 0; if (v.calm) { c.bw = 1; c.dkT = 0; v.life.sw = v.life.go = null; this.keep = id; } else { v.lotD[c.lot * 4 + 2] = 1; v.lotT.needsUpdate = true; } v.lmQ = 1; this.rl = c.dkT; }
  pre(t, dt) {
    const v = this.v, st = v.st, J = v.jump, key = [st.others, st.conv ? 1 : 0, st.rivals.map(c => c.st[0]).join(''), v.hide.size].join('|'); if (key !== this.key) { this.key = key; this.sync(J); } const step = (a, b, s) => J ? b : clamp(a + clamp(b - a, -(dt || 0) * s, (dt || 0) * s)); for (const L of [this.P, this.C]) for (const p of L) { if (p.d > 0) { p.d -= dt || 0; if (!J) continue; } p.a = step(p.a, p.on, 2.6); } this.wc = step(this.wc, st.conv ? 1 : 0, 1.6); this.ct = st.conv ? J ? 99 : this.ct + (dt || 0) : 0;
    // 窓の灯りの見方では、ほかの塾の窓を落とす
    const W = v.fx.vw, D = v.lotD, q = Math.max(W.kids, W.hoshi); let ch = 0; for (const c of v.CL.L) { const o = c.lot * 4 + 1, y = 1 + (c.me ? .8 * W.hoshi : -.80 * q); if (Math.abs(D[o] - y) > .002) { D[o] = y; ch = 1; } } if (ch) v.lotT.needsUpdate = true; if (this.rl && t >= this.rl) { this.rl = 0; v.lmQ = 1; }
    // 「塾をくらべる」のスマホ：上から、強い順
    if (W.portal > .01) { const Y = v.fx.yl || new Map(), L = v.CL.L.filter(c => v.cs[c.slot]?.st === 'open'), on = L.filter(c => Y.has(c.id)).sort((a, b) => Y.get(a.id) - Y.get(b.id)); this.ph.draw(on.map(c => ({ id: c.id, name: v.cs[c.slot].name, por: v.cs[c.slot].por, me: c.me, c: hex(c.me ? MEC : c.col) })), L.filter(c => !on.includes(c)).map(c => c.id), on.length + (st.others | 0), v.cs[0] && { id: 'me', name: v.cs[0].name }, this.reg.all ? 0 : 1); this.L = on; const s = this.size(), g = smooth(0, 1, W.portal), [x, y0, z] = this.at(), y = y0 + s * .5 * .96 - (1 - g) * s * .55; v.fx.obs.push(['phone', x, y, z, v.yaw || -.38, this.pit = .26, s * lerp(.6, 1, g), 0xffffff, 1.5]); this.pc = [x, y, z, s * lerp(.6, 1, g)]; }
  }
  // スマホの大きさと足もと。広い画面＝街の右おく、家なみの向こうに立つ。せまい画面＝見えている所のうしろ
  size() { return this.reg.all ? 25 : 21; }
  at() { const r = this.reg; return r.all ? [HX + 6, 3.2, -HZ - 2] : [clamp(r.cx + 3.5, -17, 17), 6.9, Math.max(r.cz - r.hz - 1.5, -HZ - 2)]; }
  // スマホの画面の、その塾の行の場所（世界の座標）
  row(id, u = .5) { const [x, y, z, s] = this.pc, yr = (this.ph.y[id] ?? .05) - .5, a = this.v.yaw || -.38, p = this.pit, ly = yr * .97 * s, lx = (u - .5) * .52 * s, Y = ly * Math.cos(p) + .02 * s * Math.sin(p), Z = .02 * s * Math.cos(p) - ly * Math.sin(p); return [x + lx * Math.cos(a) + Z * Math.sin(a), y + Y, z - lx * Math.sin(a) + Z * Math.cos(a)]; }
  // 「塾をくらべる」の強さ → 看板をどれだけ持ち上げるか（下に、入会の札がつみ上がる）
  porR(y) { return y > .02 ? .7 + 5.6 * y : 0; }

  // 小さなえんぴつの印（life が呼ぶ）
  minis(add, cy, far, t) {
    const v = this.v, W = v.fx.vw, off = Math.max(v.X.hs, v.X.kd), s0 = lerp(.24, .36, far) * (1 + .30 * this.wc) * (1 - .30 * W.ai - .25 * W.seo - .2 * W.portal) * (1 - .97 * off), dk = Math.max(W.ai, W.seo * .8, W.portal * .5); if (s0 < .02) return; for (let i = 0; i < this.P.length; i++) { const p = this.P[i]; if (p.a < .02) continue; const a = p.a < 1 ? 1 - (1 - p.a) ** 3 + Math.sin(p.a * PI) * .35 : 1, s = s0 * a; add('mini', p.x, p.y + s * 1.92, p.z, cy * .92 + (v.calm ? 0 : .22 * Math.sin(t * .6 + i * 1.7)), lerp(.10, .42, far), s, dk > .5 ? 0x5f6c92 : 0xf0b45c, dk > .5 ? .7 : 1); }
  }

  tick(t, dt, ex, Wh) {
    const v = this.v, fx = v.fx, W = fx.vw, nt = v.night, bp = fx.bp, lite = v.lite, far = v.far || 0, z = lerp(.7, 1, far), off = Math.max(v.X.hs, v.X.kd);
    // 街じゅうの塾の灯り
    { const g = lerp(.12, .46, Math.max(nt, v.X.dim * .7)) * (1 - W.map * .8) * (1 - .97 * off), k = lerp(.9, 1.5, Math.max(nt, v.glow)); if (g > .01) for (let i = 0; i < this.P.length; i++) { const p = this.P[i]; if (p.a < .05) continue; const y = p.y + lerp(.24, .36, far) * 1.92, b = p.a < 1 ? 1 + 2.2 * Math.sin(p.a * PI) : 1 + .12 * Math.sin(t * 1.7 + i * 2.4); fx.s('glow', p.x, y, p.z, k * b * z, k * b * z, SOFT, g * b * p.a, 1); } }
    // コンビニの印（くらべる時だけ）
    if (this.wc > .01 && off < .9) for (let i = 0; i < this.C.length; i++) { const p = this.C[i]; if (p.a < .02) continue; const a = (p.a < 1 ? 1 - (1 - p.a) ** 3 + Math.sin(p.a * PI) * .4 : 1) * (1 - off), s = lerp(.75, 1.30, far) * a, y = p.y + s * .62 + .05 * Math.sin(t * 1.8 + i); fx.s('conv', p.x, y, p.z, s, s, Wh, a, 0, 0); fx.s('glow', p.x, y, p.z, 2.6, 2.6, [.30, .68, 1], .55 * Math.max(nt, v.X.dim) * a, 1); }
    // 「塾をくらべる」：スマホの行から、塾の看板へ、入会の札が飛んでくる。札の山の高さ＝のせ方の強さ
    if (W.portal > .02 && this.L) { const k = W.portal; for (const c of v.CL.L) { const q = v.cs[c.slot]; if (q?.st !== 'open') continue; const yv = c._por ?? 0, R = this.porR(yv) * k, T = c.kan, y0 = c.top + .06; if (R < .1) continue; const n = Math.max(1, Math.round(R / .30)); for (let i = 0; i < n; i++) { const w = 1.12 * z * (1 + .05 * Math.sin(i * 2.7)); fx.s('tick', T[0] + .05 * Math.sin(i * 1.9 + c.slot), y0 + (i + .5) * (R / n), T[2] + .02, w, w, c.me ? [1.10 * ex, .98 * ex, .72 * ex] : Wh, k, 0, 0, .10 * Math.sin(i * 2.3 + c.slot)); } if (c.me || this.L[0] === c) { const m = c.me ? WARM : [.62, .84, 1]; fx.put(fx.a, c.p[0], .055, c.p[2], 0, 4.6, 4.6, 2, .8, m[0] * bp, m[1] * bp, m[2] * bp, .55 * k, fx.uv('soft')); } }
      const m = lite ? 3 : 7; this.L.slice(0, 9).forEach((c, r) => { const a = this.row(c.id, .5), T = c.kan, b = [T[0], (c.sy ?? T[1]) + (c.ts || 1) * .4, T[2]], h = 2.4 + r * .15, n = Math.max(1, Math.round(m * (1 - r * .09))); for (let i = 0; i < n; i++) { const u = fr(i / n + t * (.24 - r * .008) + r * .13), x = lerp(a[0], b[0], u), y = lerp(a[1], b[1], u) + h * 4 * u * (1 - u), zz = lerp(a[2], b[2], u), f = smooth(0, .10, u) * smooth(1, .9, u) * k, s = .74 * z * (r < 3 ? 1.1 : .9); fx.s('tick', x, y, zz, s, s, Wh, f, 0, 0, .3 * Math.sin(t * 2 + i * 2 + r)); fx.s('glow', x, y, zz, s * 1.5, s * 1.5, c.me ? WARM : [.50, .70, 1], .35 * f, 1); } }); }
    // 独立（見せ場）
    if (!v.calm) for (const e of fx.E) if (e.k === 'indep' && t - e.t < 7.4) { const c = v.byId.get(e.id); if (c && !c.me) this.indep(e, c, t - e.t, t, ex, Wh); }
  }
  // 灯り1つ：丸い電球と、まわりのにじみ・足もとの明かり
  light(x, y, z, s, k, g = 1, f = 0) { const fx = this.v.fx, bp = fx.bp, a = this.v.yaw ?? -.38; if (f) { x += Math.sin(a) * f; z += Math.cos(a) * f; y += f * .55; } fx.s('glow', x, y, z, s * 5, s * 5, WARM.map(w => w * bp), .70 * k * g, 1); fx.s('soft', x, y, z, s * 1.15, s * 1.15, [2.0 * bp, 1.5 * bp, .72 * bp], k, .6); fx.put(fx.a, x, .046, z, 0, s * 7, s * 7, 2, .8, bp, bp * .60, bp * .22, .42 * k * g, fx.uv('soft')); }
  // 独立：教室を出た先生が、灯りを1つ持って歩く。うしろに、灯りを持った生徒がついて行く。着くと、灯りが看板へのぼって、同じ色の灯りがともる
  indep(e, c, k, t, ex, Wh) {
    const v = this.v, fx = v.fx, bp = fx.bp, w = v.life.walk, me = v.byId.get('me'), T1 = (c.dkT || e.t) - e.t, q = k - T1, z = lerp(.7, 1, v.far || 0), K = fx.R, fd = smooth(7.2, 6.2, k); if (!me) return;
    // はじめ：あなたの塾の看板がゆれて、光の輪
    if (k < .5) me.pop = Math.max(me.pop || 0, Math.sin(k / .5 * PI)); for (let i = 0; i < 2; i++) { const u = clamp((k - i * .18) / 1.1); if (u > 0 && u < 1) fx.put(fx.a, me.p[0], .07, me.p[2], 0, 1 + u * 8, 1 + u * 8, 2, .7, bp, bp * .66, bp * .24, (1 - u) * .9, fx.uv('ring')); }
    // 歩いているあいだ：先生の灯りと、生徒1人ずつの小さな灯り。通ったあとに、金の光がのこる
    const up = smooth(0, .42, q); if (w) { const y = w[1] * .66; if (up < 1) this.light(w[0], y, w[2] + .02, .30 * z, smooth(-.15, .1, k) * (1 - up), 1.3, .26); for (const [x, y2, h] of v.life.tail || []) if (h > .15) this.light(x, h * .60, y2 + .02, .17 * z, clamp(h * 1.4) * smooth(1.95, 1.7, w[3]), .9, .22); if (q < .02) (this.tl ||= []).push([w[0], w[2], t]); }
    if (this.tl) { this.tl = this.tl.filter(p => t - p[2] < 2.6).slice(-140); for (let i = 0; i < this.tl.length; i += 2) { const [a, b, s] = this.tl[i], u = (t - s) / 2.6; fx.put(fx.a, a, .045, b, 0, .66 * z, .66 * z, 2, .6, bp, bp * .64, bp * .24, (1 - u) * .50, fx.uv('soft')); } if (!this.tl.length) this.tl = null; }
    if (q < 0) return;
    // 着いた：灯りが看板へのぼり、同じ色の灯りがともる
    const T = c.kan, B = [T[0], (c.sy ?? T[1]) - (c.ts || 1) * .02, T[2]], s = 1 - (1 - clamp(q / .42)) ** 3; if (q < .5) this.light(lerp(c.dr[0], B[0], s), lerp(.6, B[1], s) + Math.sin(s * PI) * .6, lerp(c.dr[2], B[2], s) + .15, lerp(.30, .55, s) * z, smooth(.5, .40, q), 1.4);
    const b = clamp((q - .30) / .5); c.bw = b <= 0 ? 0 : 1 + Math.sin(b * PI) * .55; if (q < .12) c.fl = 1; if (q > .30 && q < .42) c.pop = 1.3; const X = c.p[0], Z = c.p[2], fl = smooth(.2, .36, q) * smooth(1.8, .5, q); fx.s('glow', B[0], B[1], B[2], 10 * z, 10 * z, [bp, bp * .70, bp * .30], .8 * fl, 1); fx.s('rays', ...B, 7.4 * z, 7.4 * z, [bp, bp * .66, bp * .26], .34 * smooth(.25, .6, q) * fd, 1, 0, t * .25); fx.put(fx.a, X, .06, Z, 0, 6.5, 6.5, 2, .8, bp, bp * .62, bp * .24, .85 * smooth(.2, .5, q) * fd, fx.uv('soft'));
    for (let i = 0; i < 3; i++) { const r = clamp((q - .3 - i * .20) / 1.4); if (r > 0 && r < 1) fx.put(fx.a, X, .07, Z, 0, 1 + r * 12, 1 + r * 12, 2, .7, bp, bp * .68, bp * (i & 1 ? .50 : .24), (1 - r) ** 1.6 * .62, fx.uv('ring')); }
    for (let i = 0; i < (v.lite ? 26 : 64); i++) { const r = K[i + 60], a = q - .35 - r[0] * .22; if (a < 0 || a > 3.0) continue; const an = r[1] * TAU, d = a * (.9 + r[2] * 1.7), C = [[1, .74, .82], [1, .80, .34], [1, .95, .84], [.98, .62, .72], [.55, .74, 1], [1, .86, .52]][i % 6], y = B[1] + .2 + a * (2.4 + r[3] * 1.8) - 1.75 * a * a; if (y < .05) continue; fx.s(i % 3 ? 'petal' : 'square', B[0] + Math.cos(an) * d, y, B[2] + Math.sin(an) * d * .8, .26 * z * (.3 + .7 * Math.abs(Math.cos(a * 5 + i))), .24 * z, C.map(q => q * ex * 1.05), smooth(3.0, 2.2, a), 0, 0, a * 4 + i); }
    for (let i = 0; i < 9; i++) { const r = K[i + 150], a = fr(q * .7 + r[0]); fx.s('spark', B[0] + (r[1] - .5) * 3 * z, B[1] + (r[2] - .5) * 2.6 * z, B[2] + .5, .8 * Math.sin(a * PI) * z, .8 * Math.sin(a * PI) * z, [bp * 1.1, bp * .95, bp * .7], fd * smooth(.2, .5, q), 1, 0, r[3]); } void Wh;
  }
}
