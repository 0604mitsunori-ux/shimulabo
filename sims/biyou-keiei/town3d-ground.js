// 美容室の街：地面の絵（道・歩道・横断歩道・広場・校庭・駐車場）。1つの描き手で3枚を同時に描く
//  A＝ふつうの色（下の帯は台の断面＝土の層） M＝印（赤＝車道 緑＝草 青＝花びらや落ち葉がたまる所） Q＝「地図」の見た目
import { HX, HZ, RAIL, WID, SID } from './town3d-plan.js';
import { THREE, rng, lerp, clamp, TAU, PI, hash } from './town3d-geo.js';
export const FONT = '"Zen Kaku Gothic New","Hiragino Kaku Gothic ProN","Yu Gothic","YuGothic","Meiryo","Noto Sans JP",sans-serif', FONT2 = '"Kaisei Decol","Zen Kaku Gothic New","Yu Mincho","Hiragino Mincho ProN",serif';
const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c.getContext('2d', { willReadFrequently: true }); };
const ROAD = '#ff0000', VEG = '#00ff00', NONE = '#000000';

export class Paint {
  constructor(res = 2560) {
    this.res = res; this.gh = Math.round(res * HZ / HX); const s = this.s = res / (HX * 2); this.sh = (res - this.gh) / 4 | 0;
    this.A = mk(res, res); this.M = mk(1024, Math.round(1024 * HZ / HX)); this.Q = mk(1536, Math.round(1536 * HZ / HX)); this.G = [this.A, this.M, this.Q]; const k = [s, 1024 / 48, 1536 / 48]; this.G.forEach((g, i) => { g.setTransform(k[i], 0, 0, k[i], HX * k[i], HZ * k[i]); g.lineJoin = 'round'; g.lineCap = 'butt'; g.save(); g.beginPath(); g.rect(-HX, -HZ, HX * 2, HZ * 2); g.clip(); }); this.r = rng(5);
  }
  _each(cs, f) { for (let i = 0; i < 3; i++) if (cs[i]) f(this.G[i], cs[i]); return this; }
  poly(p, ...cs) { return this._each(cs, (g, c) => { g.fillStyle = c; g.beginPath(); p.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); g.fill(); }); }
  line(p, w, cs, dash = null, cap = 'butt') { return this._each(cs, (g, c) => { g.strokeStyle = c; g.lineWidth = w; g.lineCap = cap; g.setLineDash(dash || []); g.beginPath(); p.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.stroke(); g.setLineDash([]); g.lineCap = 'butt'; }); }
  circle(x, z, r, ...cs) { return this._each(cs, (g, c) => { g.fillStyle = c; g.beginPath(); g.arc(x, z, r, 0, TAU); g.fill(); }); }
  // その場の向きで描く
  at(x, z, ry, f) { for (const g of this.G) { g.save(); g.translate(x, z); g.rotate(-ry); } f(this); for (const g of this.G) g.restore(); return this; }
  rect(x, z, w, d, ...cs) { return this._each(cs, (g, c) => { g.fillStyle = c; g.fillRect(x - w / 2, z - d / 2, w, d); }); }
  frame(x, z, w, d, lw, ...cs) { return this._each(cs, (g, c) => { g.strokeStyle = c; g.lineWidth = lw; g.strokeRect(x - w / 2, z - d / 2, w, d); }); }
  round(x, z, w, d, r, ...cs) { return this._each(cs, (g, c) => { g.fillStyle = c; g.beginPath(); g.roundRect(x - w / 2, z - d / 2, w, d, r); g.fill(); }); }
  ell(x, z, a, b, ...cs) { return this._each(cs, (g, c) => { g.fillStyle = c; g.beginPath(); g.ellipse(x, z, a, b, 0, 0, TAU); g.fill(); }); }
  text(t, x, z, size, c, { w = 900, sx = 1, rot = 0 } = {}) { const g = this.A; g.save(); g.translate(x, z); g.rotate(rot); g.scale(sx * size / 40, size / 40); g.font = `${w} 40px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = c; g.fillText(t, 0, 0); g.restore(); return this; }
  dots(x, z, w, d, n, cols, a = .3, s0 = .03, s1 = .1) { const g = this.A, r = this.r; g.globalAlpha = a; for (let i = 0; i < n; i++) { g.fillStyle = cols[r() * cols.length | 0]; const s = lerp(s0, s1, r()); g.beginPath(); g.arc(x + (r() - .5) * w, z + (r() - .5) * d, s, 0, TAU); g.fill(); } g.globalAlpha = 1; return this; }
  litter(x, z, r) { const g = this.M, q = g.createRadialGradient(x, z, 0, x, z, r); q.addColorStop(0, 'rgba(0,0,255,.9)'); q.addColorStop(.5, 'rgba(0,0,255,.45)'); q.addColorStop(1, 'rgba(0,0,255,0)'); g.globalCompositeOperation = 'lighter'; g.fillStyle = q; g.beginPath(); g.arc(x, z, r, 0, TAU); g.fill(); g.globalCompositeOperation = 'source-over'; return this; }
  foot(x, z, w, d, ry, c = '#e4dfd5') { const g = this.Q; g.save(); g.translate(x, z); g.rotate(-ry); g.fillStyle = c; g.fillRect(-w / 2, -d / 2, w, d); g.strokeStyle = '#cfc8ba'; g.lineWidth = .05; g.strokeRect(-w / 2, -d / 2, w, d); g.restore(); }
  // 駐車ます
  parking(x, z, n, w = .56, d = 1.05, c = 'rgba(240,240,236,.85)') { const g = this.A; g.fillStyle = c; for (let i = 0; i <= n; i++) g.fillRect(x + (i - n / 2) * w - .018, z - d / 2, .036, d); return this; }
}

// 街ぜんたいの地面
export function paintBase(P, pl) {
  const { U, V, tv, th, urban: ub } = pl, W = (u, v) => pl.W(u, v), r = rng(31), rr = (a, b) => a + r() * (b - a);
  const qd = (u0, v0, u1, v1, n = 6) => { const o = []; for (let i = 0; i <= n; i++) o.push(W(lerp(u0, u1, i / n), v0)); for (let i = 1; i <= n; i++) o.push(W(u1, lerp(v0, v1, i / n))); for (let i = 1; i <= n; i++) o.push(W(lerp(u1, u0, i / n), v1)); for (let i = 1; i < n; i++) o.push(W(u0, lerp(v1, v0, i / n))); return o; }; pl.qd = qd;
  P.rect(0, 0, 50, 40, '#a9a493', '#003300', '#f1ede3'); { const g = P.A; for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(${r() < .5 ? '255,250,235' : '70,60,45'},${rr(.02, .06)})`; g.beginPath(); g.ellipse(rr(-24, 24), rr(-19, 19), rr(.2, 1.6), rr(.2, 1.2), r() * 3, 0, TAU); g.fill(); } }
  // 敷地ごとの地の色
  for (const s of pl.sites) { const p = qd(s.u0, s.v0, s.u1, s.v1, 4), c = s.use === 'office' || s.use === 'shops' ? ['#b9b4aa', '#c2beb6', '#aeaaa2'][r() * 3 | 0] : s.use === 'road' || s.use === 'conv' ? '#6d6e72' : s.use === 'field' ? '#8a7a55' : ['#b7ae98', '#a9a48f', '#b3a98f'][r() * 3 | 0]; P.poly(p, c, s.use === 'house' ? '#004400' : NONE, '#f4f1e9'); }
  // 川ぞい：草の土手と遊歩道
  { const L = [], R = [], n = 40; for (let i = 0; i <= n; i++) { const v = lerp(-HZ - .5, HZ + .5, i / n); L.push([v, 0]); } const strip = (a, b, ...cs) => { const o = []; for (const [v] of L) o.push(W(a, v)); for (const [v] of [...L].reverse()) o.push(W(b, v)); P.poly(o, ...cs); }; strip(U[7] + .3, U[8] - .3, '#7f9152', VEG, '#cfe6bd'); strip(U[7] + .52, U[7] + .92, '#c9b99a', NONE, '#fbf8f0'); strip(U[8] - .92, U[8] - .52, '#c9b99a', NONE, '#fbf8f0'); pl.riv = [9.22, 11.88]; strip(9.0, 12.1, '#8d8a80', NONE, '#a8d3ee'); }
  // 線路：じゃり
  { const o = [], q = []; for (let i = 0; i <= 40; i++) { const u = lerp(-HX, HX, i / 40); o.push(W(u, RAIL - 1.3)); q.push(W(u, RAIL + 1.3)); } P.poly([...o, ...q.reverse()], ub > .55 ? '#9d9a93' : '#7d7163', NONE, '#e2ddd2'); for (const d of [-.55, .55]) { const p = []; for (let i = 0; i <= 60; i++) p.push(W(lerp(-HX, HX, i / 60), RAIL + d)); P.line(p, .14, [null, null, '#8d8d92']); P.line(p, .08, [null, null, '#ffffff'], [.5, .5]); } }
  // 歩道 → 車道
  const S = pl.ed; for (const e of S) if (SID[e.ty]) P.line(pl.pts(e, 0, 1, 6), e.w + SID[e.ty] * 2, ['#bdb8ae', NONE, '#ffffff'], null, 'round'); for (const e of S) if (SID[e.ty]) P.line(pl.pts(e, 0, 1, 6), e.w + .10, ['#8f8c86', NONE, null], null, 'round');
  for (const e of S) { if (e.ty === 4) P.line(pl.pts(e, 0, 1, 6), e.w, ['#cbb294', NONE, '#fff6dd'], null, 'round'); else P.line(pl.pts(e, 0, 1, 6), e.w, [['#77777a', '#77777a', '#6c6d72', '#606268'][e.ty], ROAD, null], null, 'round'); }
  for (const e of S) if (e.ty !== 4) P.line(pl.pts(e, 0, 1, 6), e.w * (e.ty === 3 ? 1.05 : 1.05) + .10, [null, null, e.ty === 3 ? '#e3b34f' : '#d9d3c6'], null, 'round'); for (const e of S) if (e.ty !== 4) P.line(pl.pts(e, 0, 1, 6), e.w, [null, null, e.ty === 3 ? '#ffd97a' : e.ty === 2 ? '#fff1c2' : '#ffffff'], null, 'round');
  for (const n of pl.nd) { if (n.e.length < 2) continue; const w = Math.max(...n.e.map(i => S[i].ty === 4 ? 0 : S[i].w)); if (!w) continue; const [x, z] = W(n.u, n.v); P.circle(x, z, w * .60, w > 2 ? '#606268' : w > 1.2 ? '#6c6d72' : '#77777a', ROAD, w > 2 ? '#ffd97a' : w > 1.2 ? '#fff1c2' : '#ffffff'); }
  // 舗装のつぎはぎ
  { const g = P.A; for (const e of S) if (e.ty < 4) for (let i = 0; i < 3; i++) if (r() < .6) { const t = r(), [x, z] = pl.on(e, t), q = pl.on(e, Math.min(1, t + .02)), a = Math.atan2(q[1] - z, q[0] - x); g.save(); g.translate(x, z); g.rotate(a); g.fillStyle = `rgba(${r() < .5 ? '40,42,48' : '170,168,162'},${rr(.08, .2)})`; g.fillRect(0, (r() - .5) * e.w * .6, rr(.3, 1.6), rr(.12, .4)); g.restore(); } }
  // アーケードの石だたみ
  for (const e of S) if (e.ty === 4) { const n = Math.round(e.len / .5); for (let i = 0; i < n; i++) { const a = pl.on(e, i / n), b = pl.on(e, (i + .5) / n), x = a[0], z = a[1], q = Math.atan2(b[1] - z, b[0] - x); P.at(x, z, -q, p => { p.rect(.12, 0, .25, e.w * .96, i & 1 ? '#d8c4a6' : '#b98f6c'); p.rect(.12, 0, .25, .34, i & 1 ? '#a8593f' : '#c8785a'); }); } }
  // 道の線
  const wh = 'rgba(244,243,236,.86)', cut = (e, a, b) => { const o = []; for (let i = 0; i <= 6; i++) o.push(pl.on(e, lerp(a, b, i / 6))); return o; }, off = (p, d) => p.map((q, i) => { const a = p[Math.max(0, i - 1)], b = p[Math.min(p.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [q[0] - (b[1] - a[1]) / l * d, q[1] + (b[0] - a[0]) / l * d]; });
  const wide = (n, e) => Math.max(0, ...n.e.filter(i => i !== e.id && S[i].hz !== e.hz && S[i].ty !== 4).map(i => S[i].w / 2 + SID[S[i].ty] * .5));
  for (const e of S) {
    if (e.ty === 4) continue; const A = pl.nd[e.a], B = pl.nd[e.b], ma = A.out ? 0 : (wide(A, e) + .62) / e.len, mb = B.out ? 0 : (wide(B, e) + .62) / e.len, p = cut(e, ma, 1 - mb);
    if (e.ty === 1) for (const s of [-1, 1]) P.line(off(p, s * (e.w / 2 - .15)), .035, [wh]);
    if (e.ty === 2) { P.line(p, .045, [wh], [.3, .3]); for (const s of [-1, 1]) P.line(off(p, s * (e.w / 2 - .09)), .035, [wh]); }
    if (e.ty === 3) { P.line(p, .34, ['#74805a', VEG, '#cfe6bd']); for (const s of [-1, 1]) { P.line(off(p, s * .26), .04, ['rgba(240,196,70,.9)']); P.line(off(p, s * .80), .045, [wh], [.42, .42]); P.line(off(p, s * (e.w / 2 - .09)), .035, [wh]); P.line(off(p, s * (e.w / 2 - .22)), .16, ['rgba(70,120,190,.34)']); } }
    // 横断歩道と止まれ
    for (const [n, t, sg] of [[A, 0, 1], [B, 1, -1]]) {
      if (n.out || n.e.length < 3) continue; const mx = Math.max(...n.e.map(i => S[i].ty === 4 ? 0 : S[i].ty)), d0 = wide(n, e) + .14; if (mx < 2) continue; const c = pl.on(e, t + sg * (d0 + .2) / e.len), f = pl.on(e, t + sg * (d0 + .4) / e.len), a = Math.atan2(f[1] - c[1], f[0] - c[0]);
      P.at(c[0], c[1], -a, q => { const m = Math.round((e.w - .1) / .19); for (let i = 0; i < m; i++) q.rect(0, (i + .5 - m / 2) * .19, .42, .10, wh); if (e.ty > 1 || mx >= 2) q.rect(.42, e.w / 4 + (e.ty === 3 ? .05 : 0), .07, e.w / 2 - .14, wh); if (e.ty === 1) q.text('止まれ', .80, .22, .26, 'rgba(244,243,236,.8)', { rot: -PI / 2, sx: .8 }); });
    }
  }
  // 駅前の広場
  { const p = qd(-5.1, RAIL + 1.5, 3.3, V[2] - .7, 6); P.poly(p, '#c9c2b4', NONE, '#fbf7ec'); const [x, z] = W(-.9, RAIL + 2.55), a = pl.ry(-.9, RAIL + 2.55, 0, 1); pl.sq = [x, z, a]; P.at(x, z, a, q => { for (let i = 0; i < 16; i++) q.rect(-3.8 + i * .52, 0, .05, 2.4, 'rgba(120,108,92,.35)'); for (let i = 0; i < 6; i++) q.rect(0, -1.1 + i * .45, 8.2, .05, 'rgba(120,108,92,.35)'); q.ell(0, .15, 2.35, 1.12, '#66676c', ROAD, '#ffffff'); q.ell(0, .15, 2.25, 1.02, 'rgba(255,255,255,.0)'); q.rect(0, 1.1, 1.6, 1.4, '#66676c', ROAD, '#ffffff'); q.ell(0, .10, 1.32, .54, '#c5beb2'); q.ell(0, .10, 1.22, .46, '#6f8a48', VEG, '#cfe6bd'); q.text('タクシー', 1.72, .2, .22, wh, { rot: PI / 2 }); q.text('バス', -1.78, .2, .22, wh, { rot: PI / 2 }); }); }
  // 地図の絵の駅名など
  { const g = P.Q, [x, z] = W(-.9, RAIL); g.save(); g.translate(x, z); g.rotate(-pl.ry(-.9, RAIL, 0, 1)); g.fillStyle = '#5a6b86'; g.beginPath(); g.roundRect(-2.6, -.5, 5.2, 1.0, .2); g.fill(); g.scale(.02, .02); g.font = `800 38px ${FONT}`; g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('駅', 0, 2); g.restore(); }
}

// 台の断面：手前・右・奥・左（それぞれ幅48、高さは HD）
export const HD = 2.9;
export function paintSoil(P, ub) {
  const g = P.A, w = P.res, h = P.sh, r = rng(77); g.restore(); g.save(); g.setTransform(1, 0, 0, 1, 0, 0);
  for (let s = 0; s < 4; s++) {
    const y0 = P.gh + s * h; g.save(); g.beginPath(); g.rect(0, y0, w, h); g.clip(); const L = [['#77716a', .06], ['#5b4a3a', .13], ['#7a5a3c', .20], ['#9a7448', .16], ['#b48f60', .14], ['#8d7d68', .14], ['#6f6b66', .20]]; let y = y0 - 2, a = 0; const wob = (x, k) => Math.sin(x * .004 + k * 2.1 + s) * h * .018 + Math.sin(x * .013 + k * 5 + s * 2) * h * .010;
    L.forEach(([c, t], i) => { g.fillStyle = c; g.beginPath(); g.moveTo(0, y0 + h + 4); for (let x = 0; x <= w; x += 12) g.lineTo(x, y0 + a * h + (i ? wob(x, i) : 0)); g.lineTo(w, y0 + h + 4); g.fill(); a += t; });
    for (let i = 0; i < 2600; i++) { const x = r() * w, q = r(), yy = y0 + q * h, d = .8 + r() * r() * h * .035 * (q > .5 ? 1.8 : 1); g.fillStyle = r() < .5 ? `rgba(255,236,204,${.05 + r() * .16})` : `rgba(38,26,16,${.06 + r() * .18})`; g.beginPath(); g.ellipse(x, yy, d * (1 + r()), d, r(), 0, TAU); g.fill(); }
    for (let i = 0; i < 26; i++) { const x = r() * w, yy = y0 + (.66 + r() * .26) * h, d = h * (.03 + r() * .05); g.fillStyle = ['#a59c8d', '#8c8478', '#b9ae9b'][i % 3]; g.beginPath(); g.ellipse(x, yy, d * 1.5, d, r() * .6 - .3, 0, TAU); g.fill(); g.fillStyle = 'rgba(255,250,236,.22)'; g.beginPath(); g.ellipse(x - d * .2, yy - d * .35, d, d * .4, 0, 0, TAU); g.fill(); }
    // 水道管・根・化石
    for (let i = 0; i < 3; i++) { const x = r() * w, l = w * (.10 + r() * .16), yy = y0 + h * (.20 + r() * .12); g.strokeStyle = ['#4f86a8', '#7a8086', '#b0713c'][i]; g.lineWidth = h * .045; g.lineCap = 'round'; g.beginPath(); g.moveTo(x, yy); g.lineTo(x + l, yy); g.stroke(); g.strokeStyle = 'rgba(255,255,255,.35)'; g.lineWidth = h * .010; g.beginPath(); g.moveTo(x, yy - h * .012); g.lineTo(x + l, yy - h * .012); g.stroke(); }
    g.restore();
  } g.restore();
}
export const gtex = (c, { srgb = true, an = 8 } = {}) => { const t = new THREE.CanvasTexture(c); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = an; t.flipY = false; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; return t; };

// 敷地ごとの地面（駐車場の線・校庭・公園の芝と小道など）。建物の使いみちが決まってから描く
export function paintLots(P, pl) {
  const wh = 'rgba(244,243,236,.85)'; for (const s of pl.sites) {
    const w = s.w - .08, d = s.d - .06, r = rng(s.id * 91 + 5), rr = (a, b) => a + r() * (b - a); P.at(s.x, s.z, s.ry, p => {
      if (s.use === 'road' || s.use === 'conv') { p.rect(0, 0, w, d, '#6b6c70', '#550000', '#efece4'); p.dots(0, 0, w, d, 40, ['#4c4d52', '#8a8b8f'], .25, .05, .22); p.parking(0, -d / 2 + .62, Math.floor(w / .56), .56, 1.0, wh); p.parking(0, d / 2 - .50, Math.floor(w / .56), .56, .8, wh); }
      else if (s.use === 'house') { for (let i = 0; i < 5; i++) p.ell(rr(-w / 2 + .3, w / 2 - .3), rr(.2, d / 2 - .15), rr(.25, .6), rr(.12, .28), ['#8b9a62', '#a89c80', '#c7bfae', '#7f8f58'][r() * 4 | 0], r() < .6 ? VEG : NONE); p.dots(0, .1, w, d, 26, ['#6f7f4a', '#d8d0bc', '#8a7f68'], .45, .02, .07); const n = Math.max(1, Math.round(w / 1.62)); for (let i = 0; i < n; i++) p.rect(-w / 2 + (i + .5) * w / n + rr(-.4, .4), d / 2 - .35, rr(.28, .6), .70, ['#bfbab0', '#a7a39b', '#cbb79c'][r() * 3 | 0], NONE); }
      else if (s.use === 'apt') { p.rect(0, 0, w, d, '#b0aca3', NONE); p.parking(-w * .2, d / 2 - .4, 4, .5, .7, wh); p.dots(0, 0, w, d, 20, ['#8d8a82', '#c9c5bb'], .3, .05, .2); }
      else if (s.use === 'office' || s.use === 'shops') { for (let i = 0; i < w / .3; i++) p.rect(-w / 2 + i * .3, 0, .025, d, 'rgba(90,84,76,.25)'); p.rect(0, d / 2 - .16, w, .02, 'rgba(90,84,76,.35)'); }
      else if (s.use === 'field') { p.rect(0, 0, w, d, '#7d6c48', '#003300'); p.rect(0, d / 2 - .04, w, .12, '#93a060', VEG); p.rect(0, -d / 2 + .04, w, .12, '#93a060', VEG); }
    });
  }
  for (const z of pl.special) {
    const q = pl.cell(z.c0, z.c1, z.k0, z.k1), uc = (q.u0 + q.u1) / 2, vc = (q.v0 + q.v1) / 2, [x, y] = pl.W(uc, vc), w = q.u1 - q.u0, d = q.v1 - q.v0, r = rng(9), rr = (a, b) => a + r() * (b - a); P.at(x, y, pl.ry(uc, vc, 0, 1), p => {
      if (z.nm === 'school') { p.rect(0, 0, w, d, '#cdb489', NONE, '#efe6d2'); p.dots(0, .4, w, d - 1, 160, ['#bfa477', '#dcc69c', '#b2976a'], .30, .05, .35); const cx = -w * .12, cz = .45, a = Math.min(2.7, w * .33), b = Math.min(.98, d * .27); for (let i = 0; i < 4; i++) { const k = i * .12; for (const g of [p.A]) { g.strokeStyle = 'rgba(250,248,240,.85)'; g.lineWidth = .026; g.beginPath(); g.roundRect(cx - a + k, cz - b + k, (a - k) * 2, (b - k) * 2, b - k); g.stroke(); } } p.rect(cx, cz, .02, (b - .4) * 2, wh); p.rect(0, -d / 2 + 1.32, w, .12, '#b3ab9a'); }
      else if (z.nm === 'park') { p.rect(0, 0, w, d, '#86a055', VEG, '#cfe6bd'); p.dots(0, 0, w, d, 260, ['#6f8f42', '#9db56a', '#5f7f3a'], .30, .05, .30); const g3 = (f, wd) => { const o = []; for (let i = 0; i <= 26; i++) o.push(f(i / 26)); p.line(o, wd + .06, ['#a39a80', NONE]); p.line(o, wd, ['#d6c8a4', NONE, '#fbf8f0'], null, 'round'); }; g3(t => [lerp(-w * .5, w * .5, t), d * .10 + Math.sin(t * 5) * .35], .34); g3(t => [Math.sin(t * 6) * .3 + w * .22, lerp(-d * .5, d * .5, t)], .30); g3(t => { const a = t * TAU; return [-w * .10 + Math.cos(a) * 1.55, -d * .20 + Math.sin(a) * 1.36]; }, .24); p.ell(-w * .10, -d * .20, 1.32, 1.13, '#8f9068', NONE); p.rect(w * .08 + .35, d * .22, 1.3, .55, '#d9c79a', NONE); p.rect(-w * .30, d * .30 + .1, 1.2, .7, '#d9c79a', NONE); }
      else if (z.nm === 'danchi') { p.rect(0, 0, w, d, '#8fa361', '#00aa00', '#e4efd6'); p.dots(0, 0, w, d, 120, ['#7f9552', '#a3b577'], .4, .05, .3); for (let i = 0; i < 2; i++) { const zz = -d / 2 + .75 + i * (d - 1.3) / 1.35; p.rect(0, zz + .62, w, .30, '#c2beb4', NONE, '#fbf8f0'); p.rect(0, zz, w * .8, 1.0, '#b5b1a7', NONE); } p.rect(w * .36, 0, .5, d, '#77777a', '#aa0000', '#ffffff'); p.ell(-w / 2 + .6, d / 2 - .5, .6, .4, '#d9c79a', NONE); }
      else if (z.nm === 'shrine') { p.rect(0, 0, w, d, '#6f7f48', VEG, '#cfe6bd'); p.dots(0, 0, w, d, 160, ['#5d6f3a', '#8a7f52', '#7f9152'], .4, .05, .3); p.rect(0, d * .25, .62, d * .5, '#b4afa4', NONE, '#fbf8f0'); }
      else if (z.nm === 'mall') { p.rect(0, 0, w, d, '#67686d', '#770000', '#e9e2f2'); p.rect(-.3, d / 2 - .42, w - .6, .62, '#c9bca6', NONE); for (let i = 0; i < w / .4; i++) p.rect(-w / 2 + i * .4, d / 2 - .42, .03, .62, '#a8967e'); for (let i = 0; i < 6; i++) { p.rect(w / 2 - .5, -d / 2 + .5 + i * .6, 1.0, .036, wh); } }
      else if (z.nm === 'works') { p.rect(0, 0, w, d, '#a88f68', NONE, '#efe6d2'); p.dots(0, 0, w, d, 120, ['#8f7650', '#bfa57c', '#7a6444'], .4, .05, .35); p.line([[-w * .3, d / 2], [w * .1, .2], [w * .3, -d * .3]], .22, ['rgba(90,70,46,.5)']); }
    });
  }
}
