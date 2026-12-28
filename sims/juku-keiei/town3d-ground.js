// 塾の街：地面の絵（道・歩道・横断歩道・広場・校庭・駐車場）。1つの描き手で3枚を同時に描く
//  A＝ふつうの色 M＝印（赤＝車道 緑＝草 青＝花びらや落ち葉がたまる所） Q＝「地図」の見た目（夜の地図）
import { HX, HZ, RAIL, WID, SID } from './town3d-plan.js';
import { THREE, rng, lerp, clamp, TAU, PI, hash, all } from './town3d-geo.js';
export const FONT = '"BIZ UDPGothic","Hiragino Kaku Gothic ProN","Yu Gothic","YuGothic","Meiryo","Noto Sans JP",sans-serif', FONT2 = '"Klee One","UD Digi Kyokasho NP-B","UD デジタル 教科書体 NP-B","Yu Kyokasho","Hiragino Maru Gothic ProN","BIZ UDPGothic","Yu Gothic",sans-serif';
const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c.getContext('2d', { willReadFrequently: true }); };
const ROAD = '#ff0000', VEG = '#00ff00', NONE = '#000000';

export class Paint {
  constructor(res = 2560) {
    this.res = res; this.gh = Math.round(res * HZ / HX); const s = this.s = res / (HX * 2); 
    this.A = mk(res, this.gh); this.M = mk(1024, Math.round(1024 * HZ / HX)); this.Q = mk(1536, Math.round(1536 * HZ / HX)); this.G = [this.A, this.M, this.Q]; const k = [s, 1024 / 48, 1536 / 48]; this.G.forEach((g, i) => { g.setTransform(k[i], 0, 0, k[i], HX * k[i], HZ * k[i]); g.lineJoin = 'round'; g.lineCap = 'butt'; g.save(); g.beginPath(); g.rect(-HX, -HZ, HX * 2, HZ * 2); g.clip(); }); this.r = rng(5);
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
  foot(x, z, w, d, ry, c = '#2a3a68') { const g = this.Q; g.save(); g.translate(x, z); g.rotate(-ry); g.fillStyle = c; g.fillRect(-w / 2, -d / 2, w, d); g.strokeStyle = '#3d5088'; g.lineWidth = .05; g.strokeRect(-w / 2, -d / 2, w, d); g.restore(); }
  // 駐車ます
  parking(x, z, n, w = .56, d = 1.05, c = 'rgba(240,240,236,.85)') { const g = this.A; g.fillStyle = c; for (let i = 0; i <= n; i++) g.fillRect(x + (i - n / 2) * w - .018, z - d / 2, .036, d); return this; }
}

// 街ぜんたいの地面
// 少しずつ描く（paintBase・paintLots は一気に）。絵の書きこみは、画面へ返した時にまとめて行われるので、こまめに返す
export const paintBase = (P, pl) => all(paintBaseG(P, pl)), paintLots = (P, pl) => all(paintLotsG(P, pl));
export function* paintBaseG(P, pl) {
  const { U, V, tv, th, urban: ub } = pl, W = (u, v) => pl.W(u, v), r = rng(31), rr = (a, b) => a + r() * (b - a);
  const qd = (u0, v0, u1, v1, n = 6) => { const o = []; for (let i = 0; i <= n; i++) o.push(W(lerp(u0, u1, i / n), v0)); for (let i = 1; i <= n; i++) o.push(W(u1, lerp(v0, v1, i / n))); for (let i = 1; i <= n; i++) o.push(W(lerp(u1, u0, i / n), v1)); for (let i = 1; i < n; i++) o.push(W(u0, lerp(v1, v0, i / n))); return o; }; pl.qd = qd;
  P.rect(0, 0, 50, 40, '#a9a493', '#003300', '#121c38'); { const g = P.A; for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(${r() < .5 ? '255,250,235' : '70,60,45'},${rr(.02, .06)})`; g.beginPath(); g.ellipse(rr(-24, 24), rr(-19, 19), rr(.2, 1.6), rr(.2, 1.2), r() * 3, 0, TAU); g.fill(); } }
  yield 1;
  // 敷地ごとの地の色
  for (const s of pl.sites) { const p = qd(s.u0, s.v0, s.u1, s.v1, 4), c = s.use === 'office' || s.use === 'shops' ? ['#b9b4aa', '#c2beb6', '#aeaaa2'][r() * 3 | 0] : s.use === 'road' || s.use === 'conv' ? '#6d6e72' : s.use === 'field' ? '#8a7a55' : ['#b7ae98', '#a9a48f', '#b3a98f'][r() * 3 | 0]; P.poly(p, c, s.use === 'house' ? '#004400' : NONE, '#182547'); }
  yield 1;
  // 川ぞい：草の土手と遊歩道
  { const L = [], R = [], n = 40; for (let i = 0; i <= n; i++) { const v = lerp(-HZ - .5, HZ + .5, i / n); L.push([v, 0]); } const strip = (a, b, ...cs) => { const o = []; for (const [v] of L) o.push(W(a, v)); for (const [v] of [...L].reverse()) o.push(W(b, v)); P.poly(o, ...cs); }; strip(U[7] + .3, U[8] - .3, '#7f9152', VEG, '#17393f'); strip(U[7] + .52, U[7] + .92, '#c9b99a', NONE, '#2a3a66'); strip(U[8] - .92, U[8] - .52, '#c9b99a', NONE, '#2a3a66'); pl.riv = [9.22, 11.88]; strip(9.0, 12.1, '#8d8a80', NONE, '#1c4a7c'); }
  yield 1;
  // 線路：じゃり
  { const o = [], q = []; for (let i = 0; i <= 40; i++) { const u = lerp(-HX, HX, i / 40); o.push(W(u, RAIL - 1.3)); q.push(W(u, RAIL + 1.3)); } P.poly([...o, ...q.reverse()], ub > .55 ? '#9d9a93' : '#7d7163', NONE, '#1b2647'); for (const d of [-.55, .55]) { const p = []; for (let i = 0; i <= 60; i++) p.push(W(lerp(-HX, HX, i / 60), RAIL + d)); P.line(p, .14, [null, null, '#53628e']); P.line(p, .08, [null, null, '#31426f'], [.5, .5]); } }
  yield 1;
  // 街のふち：外の地面の色へ
  { const g = P.A; for (const [x0, z0, x1, z1] of [[-HX, 0, -HX + 3.2, 0], [HX, 0, HX - 3.2, 0], [0, -HZ, 0, -HZ + 3], [0, HZ, 0, HZ - 3]]) { const q = g.createLinearGradient(x0, z0, x1, z1); q.addColorStop(0, 'rgba(78,85,96,1)'); q.addColorStop(.22, 'rgba(78,85,96,.88)'); q.addColorStop(.6, 'rgba(78,85,96,.34)'); q.addColorStop(1, 'rgba(78,85,96,0)'); g.fillStyle = q; g.fillRect(-HX - 1, -HZ - 1, HX * 2 + 2, HZ * 2 + 2); } }
  yield 1;
  // 歩道 → 車道
  const S = pl.ed; for (const e of S) if (SID[e.ty]) P.line(pl.pts(e, 0, 1, 6), e.w + SID[e.ty] * 2, ['#bdb8ae', NONE, '#31426f'], null, 'round'); for (const e of S) if (SID[e.ty]) P.line(pl.pts(e, 0, 1, 6), e.w + .10, ['#8f8c86', NONE, null], null, 'round');
  for (const e of S) { if (e.ty === 4) P.line(pl.pts(e, 0, 1, 6), e.w, ['#cbb294', NONE, '#5b5478'], null, 'round'); else P.line(pl.pts(e, 0, 1, 6), e.w, [['#77777a', '#77777a', '#6c6d72', '#606268'][e.ty], ROAD, null], null, 'round'); }
  for (const e of S) if (e.ty !== 4) P.line(pl.pts(e, 0, 1, 6), e.w * (e.ty === 3 ? 1.05 : 1.05) + .10, [null, null, e.ty === 3 ? '#4a4230' : '#0f1830'], null, 'round'); for (const e of S) if (e.ty !== 4) P.line(pl.pts(e, 0, 1, 6), e.w, [null, null, e.ty === 3 ? '#937c46' : e.ty === 2 ? '#465a94' : '#31426f'], null, 'round');
  for (const n of pl.nd) { if (n.e.length < 2) continue; const w = Math.max(...n.e.map(i => S[i].ty === 4 ? 0 : S[i].w)); if (!w) continue; const [x, z] = W(n.u, n.v); P.circle(x, z, w * .60, w > 2 ? '#606268' : w > 1.2 ? '#6c6d72' : '#77777a', ROAD, w > 2 ? '#937c46' : w > 1.2 ? '#465a94' : '#31426f'); }
  yield 1;
  // 舗装のつぎはぎ
  { const g = P.A; for (const e of S) if (e.ty < 4) for (let i = 0; i < 3; i++) if (r() < .6) { const t = r(), [x, z] = pl.on(e, t), q = pl.on(e, Math.min(1, t + .02)), a = Math.atan2(q[1] - z, q[0] - x); g.save(); g.translate(x, z); g.rotate(a); g.fillStyle = `rgba(${r() < .5 ? '40,42,48' : '170,168,162'},${rr(.08, .2)})`; g.fillRect(0, (r() - .5) * e.w * .6, rr(.3, 1.6), rr(.12, .4)); g.restore(); } }
  yield 1;
  // アーケードの石だたみ
  for (const e of S) if (e.ty === 4) { const n = Math.round(e.len / .5); for (let i = 0; i < n; i++) { const a = pl.on(e, i / n), b = pl.on(e, (i + .5) / n), x = a[0], z = a[1], q = Math.atan2(b[1] - z, b[0] - x); P.at(x, z, -q, p => { p.rect(.12, 0, .25, e.w * .96, i & 1 ? '#d8c4a6' : '#b98f6c'); p.rect(.12, 0, .25, .34, i & 1 ? '#a8593f' : '#c8785a'); }); } }
  yield 1;
  // 道の線
  const wh = 'rgba(244,243,236,.86)', cut = (e, a, b) => { const o = []; for (let i = 0; i <= 6; i++) o.push(pl.on(e, lerp(a, b, i / 6))); return o; }, off = (p, d) => p.map((q, i) => { const a = p[Math.max(0, i - 1)], b = p[Math.min(p.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [q[0] - (b[1] - a[1]) / l * d, q[1] + (b[0] - a[0]) / l * d]; });
  const wide = (n, e) => Math.max(0, ...n.e.filter(i => i !== e.id && S[i].hz !== e.hz && S[i].ty !== 4).map(i => S[i].w / 2 + SID[S[i].ty] * .5));
  let ne = 0; for (const e of S) {
    if (++ne % 16 === 0) yield 1; if (e.ty === 4) continue; const A = pl.nd[e.a], B = pl.nd[e.b], ma = A.out ? 0 : (wide(A, e) + .62) / e.len, mb = B.out ? 0 : (wide(B, e) + .62) / e.len, p = cut(e, ma, 1 - mb);
    if (e.ty === 1) for (const s of [-1, 1]) P.line(off(p, s * (e.w / 2 - .15)), .035, [wh]);
    if (e.ty === 2) { P.line(p, .045, [wh], [.3, .3]); for (const s of [-1, 1]) P.line(off(p, s * (e.w / 2 - .09)), .035, [wh]); }
    if (e.ty === 3) { P.line(p, .34, ['#74805a', VEG, '#17393f']); for (const s of [-1, 1]) { P.line(off(p, s * .26), .04, ['rgba(240,196,70,.9)']); P.line(off(p, s * .80), .045, [wh], [.42, .42]); P.line(off(p, s * (e.w / 2 - .09)), .035, [wh]); P.line(off(p, s * (e.w / 2 - .22)), .16, ['rgba(70,120,190,.34)']); } }
    // 横断歩道と止まれ
    for (const [n, t, sg] of [[A, 0, 1], [B, 1, -1]]) {
      if (n.out || n.e.length < 3) continue; const mx = Math.max(...n.e.map(i => S[i].ty === 4 ? 0 : S[i].ty)), d0 = wide(n, e) + .14; if (mx < 2) continue; const c = pl.on(e, t + sg * (d0 + .2) / e.len), f = pl.on(e, t + sg * (d0 + .4) / e.len), a = Math.atan2(f[1] - c[1], f[0] - c[0]);
      P.at(c[0], c[1], -a, q => { const m = Math.round((e.w - .1) / .19); for (let i = 0; i < m; i++) q.rect(0, (i + .5 - m / 2) * .19, .42, .10, wh); if (e.ty > 1 || mx >= 2) q.rect(.42, e.w / 4 + (e.ty === 3 ? .05 : 0), .07, e.w / 2 - .14, wh); if (e.ty === 1) q.text('止まれ', .80, .22, .26, 'rgba(244,243,236,.8)', { rot: -PI / 2, sx: .8 }); });
    }
  }
  yield 1;
  // 駅前の広場
  { const p = qd(-5.1, RAIL + 1.5, 3.3, V[2] - .7, 6); P.poly(p, '#c9c2b4', NONE, '#2c3a66'); const [x, z] = W(-.9, RAIL + 2.55), a = pl.ry(-.9, RAIL + 2.55, 0, 1); pl.sq = [x, z, a]; P.at(x, z, a, q => { for (let i = 0; i < 16; i++) q.rect(-3.8 + i * .52, 0, .05, 2.4, 'rgba(120,108,92,.35)'); for (let i = 0; i < 6; i++) q.rect(0, -1.1 + i * .45, 8.2, .05, 'rgba(120,108,92,.35)'); q.ell(0, .15, 2.35, 1.12, '#66676c', ROAD, '#31426f'); q.ell(0, .15, 2.25, 1.02, 'rgba(255,255,255,.0)'); q.rect(0, 1.1, 1.6, 1.4, '#66676c', ROAD, '#31426f'); q.ell(0, .10, 1.32, .54, '#c5beb2'); q.ell(0, .10, 1.22, .46, '#6f8a48', VEG, '#17393f'); q.text('タクシー', 1.72, .2, .22, wh, { rot: PI / 2 }); q.text('バス', -1.78, .2, .22, wh, { rot: PI / 2 }); }); }
  // 地図の絵の駅名など
  { const g = P.Q, [x, z] = W(-.9, RAIL); g.save(); g.translate(x, z); g.rotate(-pl.ry(-.9, RAIL, 0, 1)); g.fillStyle = '#6f84bd'; g.beginPath(); g.roundRect(-2.6, -.5, 5.2, 1.0, .2); g.fill(); g.scale(.02, .02); g.font = `800 38px ${FONT}`; g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('駅', 0, 2); g.restore(); }
}

export const gtex = (c, { srgb = true, an = 8 } = {}) => { const t = new THREE.CanvasTexture(c); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = an; t.flipY = false; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; return t; };

// 敷地ごとの地面（駐車場の線・校庭・公園の芝と小道など）。建物の使いみちが決まってから描く
export function* paintLotsG(P, pl) {
  const wh = 'rgba(244,243,236,.85)'; let ns = 0; for (const s of pl.sites) {
    if (++ns % 10 === 0) yield 1; const w = s.w - .08, d = s.d - .06, r = rng(s.id * 91 + 5), rr = (a, b) => a + r() * (b - a); P.at(s.x, s.z, s.ry, p => {
      if (s.use === 'road' || s.use === 'conv') { p.rect(0, 0, w, d, '#6b6c70', '#550000', '#1c2a50'); p.dots(0, 0, w, d, 40, ['#4c4d52', '#8a8b8f'], .25, .05, .22); p.parking(0, -d / 2 + .62, Math.floor(w / .56), .56, 1.0, wh); p.parking(0, d / 2 - .50, Math.floor(w / .56), .56, .8, wh); }
      else if (s.use === 'house') { for (let i = 0; i < 5; i++) p.ell(rr(-w / 2 + .3, w / 2 - .3), rr(.2, d / 2 - .15), rr(.25, .6), rr(.12, .28), ['#8b9a62', '#a89c80', '#c7bfae', '#7f8f58'][r() * 4 | 0], r() < .6 ? VEG : NONE); p.dots(0, .1, w, d, 26, ['#6f7f4a', '#d8d0bc', '#8a7f68'], .45, .02, .07); const n = Math.max(1, Math.round(w / 1.62)); for (let i = 0; i < n; i++) p.rect(-w / 2 + (i + .5) * w / n + rr(-.4, .4), d / 2 - .35, rr(.28, .6), .70, ['#bfbab0', '#a7a39b', '#cbb79c'][r() * 3 | 0], NONE); }
      else if (s.use === 'apt') { p.rect(0, 0, w, d, '#b0aca3', NONE); p.parking(-w * .2, d / 2 - .4, 4, .5, .7, wh); p.dots(0, 0, w, d, 20, ['#8d8a82', '#c9c5bb'], .3, .05, .2); }
      else if (s.use === 'office' || s.use === 'shops') { for (let i = 0; i < w / .3; i++) p.rect(-w / 2 + i * .3, 0, .025, d, 'rgba(90,84,76,.25)'); p.rect(0, d / 2 - .16, w, .02, 'rgba(90,84,76,.35)'); }
      else if (s.use === 'field') { p.rect(0, 0, w, d, '#7d6c48', '#003300'); p.rect(0, d / 2 - .04, w, .12, '#93a060', VEG); p.rect(0, -d / 2 + .04, w, .12, '#93a060', VEG); }
    });
  }
  for (const z of pl.special) {
    yield 1; const q = pl.cell(z.c0, z.c1, z.k0, z.k1), uc = (q.u0 + q.u1) / 2, vc = (q.v0 + q.v1) / 2, [x, y] = pl.W(uc, vc), w = q.u1 - q.u0, d = q.v1 - q.v0, r = rng(9), rr = (a, b) => a + r() * (b - a); P.at(x, y, pl.ry(uc, vc, 0, 1), p => {
      const tr = (cx, cz, a, b, n = 4) => { for (let i = 0; i < n; i++) { const k = i * .12, g = p.A; g.strokeStyle = 'rgba(250,248,240,.85)'; g.lineWidth = .028; g.beginPath(); g.roundRect(cx - a + k, cz - b + k, (a - k) * 2, (b - k) * 2, b - k); g.stroke(); } }, yard = () => { p.rect(0, 0, w, d, '#cdb489', NONE, '#26335e'); p.dots(0, 0, w, d, 220, ['#bfa477', '#dcc69c', '#b2976a'], .30, .05, .35); };
      if (z.nm === 'chu') { yard(); const gx = pl.mir * pl.gx.chu; tr(-gx * .75, -d * .16, w * .27, d * .22); p.rect(-gx * .75, -d * .16, .02, d * .36, wh); p.rect(gx, -d * .10, .62, d * .80, '#b9b2a4', NONE, '#2a3a66'); p.rect(0, d / 2 - 1.86, w, .34, '#b9b2a4', NONE, '#2a3a66'); p.rect(0, d / 2 - .24, w, .48, '#7f9152', VEG, '#17393f'); p.rect(-w / 2 + .16, 0, .32, d, '#7f9152', VEG, '#17393f'); }
      else if (z.nm === 'sho') { yard(); const gx = pl.mir * pl.gx.sho; tr(-gx * .3, d * .13, w * .36, d * .17, 3); p.rect(gx, d * .22, .5, d * .56, '#b9b2a4', NONE, '#2a3a66'); p.rect(0, -d / 2 + 1.55, w, .26, '#b9b2a4', NONE, '#2a3a66'); p.rect(0, -d / 2 + .16, w, .32, '#7f9152', VEG, '#17393f'); p.rect(w / 2 - .55, -d * .06, .9, .8, '#d9c79a', NONE); }
      else if (z.nm === 'kou') { yard(); tr(-w * .04, d * .17, w * .36, d * .24, 5); p.rect(-w * .04, d * .17, .02, d * .36, wh); p.rect(0, -d / 2 + 1.95, w, .32, '#b9b2a4', NONE, '#2a3a66'); p.rect(pl.mir * (w / 2 - .5), 0, .5, d, '#b9b2a4', NONE, '#2a3a66'); p.rect(0, d / 2 - .16, w, .32, '#7f9152', VEG, '#17393f'); }
      else if (z.nm === 'dai') { p.rect(0, 0, w, d, '#86a055', VEG, '#17393f'); p.dots(0, 0, w, d, 260, ['#6f8f42', '#9db56a', '#5f7f3a'], .30, .05, .30); const c = ['#c9bfa9', NONE, '#2a3a66']; p.rect(0, -d * .10, w * .92, .46, ...c); p.rect(0, d * .20, .60, d * .60, ...c); p.line([[-w * .42, -d * .08], [0, d * .24], [w * .42, -d * .08]], .26, c); p.line([[-w * .42, d * .44], [0, d * .20], [w * .42, d * .44]], .26, c); p.rect(-pl.mir * (w / 4), d * .24, w / 2, .36, ...c); p.circle(0, d * .20, .86, ...c); p.circle(0, d * .20, .52, '#6f8f42', VEG, '#17393f'); }
      else if (z.nm === 'park') { p.rect(0, 0, w, d, '#86a055', VEG, '#17393f'); p.dots(0, 0, w, d, 260, ['#6f8f42', '#9db56a', '#5f7f3a'], .30, .05, .30); const g3 = (f, wd) => { const o = []; for (let i = 0; i <= 26; i++) o.push(f(i / 26)); p.line(o, wd + .06, ['#a39a80', NONE]); p.line(o, wd, ['#d6c8a4', NONE, '#2a3a66'], null, 'round'); }; g3(t => [lerp(-w * .5, w * .5, t), d * .10 + Math.sin(t * 5) * .35], .34); g3(t => [Math.sin(t * 6) * .3 + w * .22, lerp(-d * .5, d * .5, t)], .30); g3(t => { const a = t * TAU; return [-w * .10 + Math.cos(a) * 1.55, -d * .20 + Math.sin(a) * 1.36]; }, .24); p.ell(-w * .10, -d * .20, 1.32, 1.13, '#8f9068', NONE); p.rect(w * .08 + .35, d * .22, 1.3, .55, '#d9c79a', NONE); p.rect(-w * .30, d * .30 + .1, 1.2, .7, '#d9c79a', NONE); }
      else if (z.nm === 'danchi') { p.rect(0, 0, w, d, '#8fa361', '#00aa00', '#18383c'); p.dots(0, 0, w, d, 120, ['#7f9552', '#a3b577'], .4, .05, .3); for (let i = 0; i < 2; i++) { const zz = -d / 2 + .75 + i * (d - 1.3) / 1.35; p.rect(0, zz + .62, w, .30, '#c2beb4', NONE, '#2a3a66'); p.rect(0, zz, w * .8, 1.0, '#b5b1a7', NONE); } p.rect(w * .36, 0, .5, d, '#77777a', '#aa0000', '#31426f'); p.ell(-w / 2 + .6, d / 2 - .5, .6, .4, '#d9c79a', NONE); }
      else if (z.nm === 'shrine') { p.rect(0, 0, w, d, '#6f7f48', VEG, '#17393f'); p.dots(0, 0, w, d, 160, ['#5d6f3a', '#8a7f52', '#7f9152'], .4, .05, .3); p.rect(0, d * .25, .62, d * .5, '#b4afa4', NONE, '#2a3a66'); }
    });
  }
}
