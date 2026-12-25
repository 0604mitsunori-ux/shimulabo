// 全員で増え鬼：3Dの進行（日本・世界・街のひろば）。計算と画面の数字は ui.js
import { Cine, THREE, V3, clamp, lerp, smooth, damp, reduced } from '../../assets/cine/core.js';
import { useMats } from '../../assets/cine/mats.js';
import { Snd } from '../../assets/cine/sound.js';
import { breathe } from './calc.js';
import { JpMap, at, SX, SZ, U0, V0 } from './jpmap.js';
window.__err = []; addEventListener('error', e => __err.push(e.message)); addEventListener('unhandledrejection', e => __err.push(String(e.reason && e.reason.stack || e.reason)));
const $ = s => document.querySelector(s), Q = new URLSearchParams(location.search), OG = Q.get('og') === '1', RM = reduced(), t00 = performance.now(), ZF = window.ZF, D2R = Math.PI / 180; if (OG) document.body.classList.add('og');
const c = window.c = new Cine($('#view3d'), { fov: 34, look: 'night', near: .5, far: 900, ao: 0, exposure: 1.25, bloom: .5, threshold: 1, shadow: 2048, minDist: 5, maxDist: 130, minPh: .32, maxPh: 1.45, squeeze: .8, grain: .018 });
const BG = new THREE.Color().setRGB(.020, .036, .072), BW = new THREE.Color().setRGB(.004, .007, .016); c.scene.background = BG; useMats(c);
const snd = new Snd($('#zfSnd')); snd.bed('wind', { f: 260, q: .5, v: .05, lfo: .11 });
const S = window.__s = { m: '', sc: {}, cam: 1, L: { jp: [], wd: [], tw: [] } }, tall = () => c.w / c.h < .95, mode = () => ZF.mode;
const OPT = { jp: { ao: 0, exposure: 1.25, bloom: .5, threshold: 1, minDist: 5, maxDist: 130, minPh: .32, maxPh: 1.45, near: .5, far: 900 }, wd: { ao: 0, exposure: 1.2, bloom: .5, threshold: 1, minDist: 13.5, maxDist: 62, minPh: -1.3, maxPh: 1.3, near: .5, far: 700 }, tw: { ao: .8, aoR: .7, aoFar: 60, exposure: 1, bloom: .42, threshold: 1.15, minDist: 4, maxDist: 44, minPh: .06, maxPh: 1.3, near: .1, far: 900 } };
// 見せる前に、シェーダーと絵の読みこみをすませておく
const warm = async () => { try { await Promise.race([c.r.compileAsync(c.scene, c.cam), new Promise(r => setTimeout(r, 6000))]); c.draw(.016); } catch (e) { } };
const lab = (m, t, p, o) => { const L = c.label(t, p, o); S.L[m].push(L); return L; };
// ───── 日本 ─────
const BIG = { 1: '北海道', 4: '宮城', 13: '東京', 15: '新潟', 23: '愛知', 27: '大阪', 34: '広島', 40: '福岡', 46: '鹿児島', 47: '沖縄' };
const ov = () => tall() ? { tgt: [-3, 0, 4], dist: 84, th: -.62, ph: .80 } : { tgt: [-4, 0, 3], dist: 80, th: .70, ph: .82 };
const wv = () => ({ tgt: [0, 0, 0], dist: tall() ? 38 : 36 });
const mixV = (a, b, k) => ({ tgt: a.tgt.map((v, i) => lerp(v, b.tgt[i], k)), dist: Math.exp(lerp(Math.log(a.dist), Math.log(b.dist), k)), th: lerp(a.th, b.th, k), ph: lerp(a.ph, b.ph, k) });
const bump = (p, q) => q < .13 ? 0 : smooth(q - .085, q - .02, p) * (1 - smooth(q + .03, q + .11, p));
async function buildJp() {
  const [near, dots] = await Promise.all([ZF.pic('near.webp'), ZF.pic('dots.webp')]), J = await ZF.F.jp; await breathe(); const M = new JpMap(c, J); M.himg = near.data; await M.build(near, dots); const s = S.sc.jp = { M, J, G: M.G };
  s.me = lab('jp', 'あなた', [0, 0, 0], { cls: 'me', line: true }); s.st = lab('jp', 'はじめの鬼', [0, 0, 0], { cls: 'hot', line: true }); s.nm = Object.entries(BIG).map(([k, t]) => { const p = J.P[k - 1], [x, z] = at(J, ...p.city); return [+k, lab('jp', t, [x, .9, z], { cls: 'bare' })]; });
  s.step = dt => { M.step(dt, S.T); M.U.fin.value = smooth(.86, 1, ZF.p); }; s.use = (R, same) => { if (!same) M.use(R); const f = J.P[R.o.from - 1], a = M.put(M.r1st, ...f.city), b = M.put(M.rMe, ...R.me.pos); s.a = a.toArray(); s.b = b.toArray(); s.st.p.copy(a).y += .5; s.me.p.copy(b).y += .5; s.st.set('はじめの鬼（' + f.name + '）'); s.same = R.o.from === R.o.me; s.pm = ZF.pOf(R.me.t); for (const [k, L] of s.nm) { const q = L.p; L.show(Math.min(Math.hypot(q.x - a.x, q.z - a.z), Math.hypot(q.x - b.x, q.z - b.z)) > 1.6); } };
  s.v0 = () => { const o = ov(); return { tgt: s.a, dist: tall() ? 24 : 20, th: o.th - .22, ph: .60 }; };
  s.cam = (p, t) => { const o = ov(); o.th += Math.sin(t * .05) * .05; let v = mixV(s.v0(), o, smooth(.015, .40, p)); const w = bump(p, s.pm) * (s.same ? 0 : 1); if (w > 0) v = mixV(v, { tgt: s.b, dist: tall() ? 34 : 28, th: o.th + .16, ph: .62 }, w); ZF.slow = 1 - .5 * w; return v; };
  s.idle = () => ov(); s.pick = r => { const o = r.ray.origin, d = r.ray.direction; if (d.y > -.02) return 0; const k = (.35 - o.y) / d.y, u = (o.x + d.x * k) / SX + U0, v = (o.z + d.z * k) / SZ + V0; if (u < 0 || u > 1 || v < 0 || v > 1) return 0; const [lo, la] = J.ll(u * J.W, v * J.H), i = J.near(lo, la), n = i < 0 ? 0 : J.code[i], X = i % J.W, Y = i / J.W | 0; return n && Math.hypot(X - u * J.W, Y - v * J.H) < 4 ? n : 0; };
}
// ───── 世界 ─────
async function buildWd() {
  const { WorldMap, on, RAD } = await import('./world.js'), [img, dots, J] = await Promise.all([(async () => { const i = new Image(); i.src = ZF.base + 'earth.webp'; await i.decode(); return i; })(), ZF.pic('wdots.webp'), ZF.F.wd]); await breathe(); const M = await new WorldMap(c, J).build(img, dots), s = S.sc.wd = { M, J, G: M.G };
  s.me = lab('wd', 'あなた', [0, 0, 0], { cls: 'me', line: true }); s.st = lab('wd', 'はじめの鬼', [0, 0, 0], { cls: 'hot', line: true }); const vis = p => { const n = p.clone().normalize(), v = c.cam.position.clone().sub(p).normalize(); return n.dot(v) > .12; };
  s.step = dt => { M.step(dt, S.T); M.U.fin.value = smooth(.86, 1, ZF.p); s.me.show(vis(s.me.p)); s.st.show(vis(s.st.p)); }; s.use = (R, same) => { if (!same) M.use(R); M.ar.visible = !!ZF.WAYS[R.o.way].rail; const f = J.P[R.o.from - 1]; s.f = f.city; s.q = R.me.pos; s.st.p.copy(M.put(M.r1st, ...f.city)).multiplyScalar(1.01); s.me.p.copy(M.put(M.rMe, ...R.me.pos)).multiplyScalar(1.01); s.st.set('はじめの鬼（' + f.name + '）'); s.me.set('あなた（' + R.me.place.replace(/の(町|山のおく)$/, '') + '）'); s.same = R.o.from === R.o.me; s.pm = ZF.pOf(R.me.t); let d = R.me.pos[0] - f.city[0]; d = (d + 540) % 360 - 180; s.dl = Math.abs(d) < 25 ? d + 360 * 0 : d; };
  const la = v => clamp(v * .75, -34, 46) * D2R; s.cam = (p, t) => { const o = wv(), pm = Math.max(.25, s.pm), k = smooth(.12, pm, p), aft = Math.max(0, p - pm) * 230, lon = s.f[0] - 14 + s.dl * k + 14 * k + (s.dl < 0 ? -aft : aft), w = bump(p, s.pm) * (s.same ? 0 : 1); ZF.slow = 1 - .5 * w; return { tgt: [0, 0, 0], th: lon * D2R, ph: lerp(lerp(la(s.f[1]), la(s.q[1]), k), .22, smooth(pm, pm + .3, p)), dist: lerp(lerp(27, o.dist, smooth(.03, .3, p)), 25, w) }; };
  s.idle = () => ({ ...wv(), th: (s.f[0] - 14) * D2R, ph: la(s.f[1]) }); s.pick = r => { const h = r.ray.intersectSphere(new THREE.Sphere(V3(), RAD), V3()); if (!h) return 0; h.normalize(); const lo = Math.atan2(h.x, h.z) / D2R, l = Math.asin(h.y) / D2R, i = J.near(lo, l), n = i < 0 ? 0 : J.code[i]; return n && J.P[n - 1]?.land ? n : 0; };
}
// ───── 街のひろば ─────
async function buildTw() {
  const { Town } = await import('./town.js'); const n0 = new Set(c.scene.children); c.scene.background = null; const T = new Town(c), G = T.G, ex = c.scene.children.filter(o => !n0.has(o) && o !== G && !o.isLight), s = S.sc.tw = { T, G: { set visible(v) { G.visible = v; ex.forEach(o => o.visible = v); } } }; s.me = lab('tw', 'あなた', [0, 0, 0], { cls: 'me', obj: T.me0 }); s.meT = null; s.fol = 0;
  T.onTag = (me, n) => { if (me) { s.meT = T.t; ZF.msg('あなたも鬼に！ いっしょに追いかけよう'); s.me.set('あなた（鬼）'); } const k = performance.now(); if (k - (s.k || 0) > 70) { s.k = k; snd.note(330 * Math.pow(2, [0, 2, 4, 7, 9][n % 5] / 12 + Math.min(2, n / 60 | 0)), { type: 'triangle', dur: .3, v: .09 }); } }; T.onDone = t => { ZF.msg(`${T.n}人ぜんぶが鬼になりました`, 4); [523, 659, 784, 1046].forEach((f, i) => snd.note(f, { type: 'triangle', dur: .9, v: .12, delay: i * .11 })); s.end = 1; ZF.p = 1; ZF.setPlay(false); };
  s.reset = () => { T.reset(21 + (s.rn = (s.rn || 0) + 1) * 7 - 7); s.meT = null; s.end = 0; s.me.set('あなた'); ZF.p = 0; s.hudT = -1; };
  s.step = dt => { const go = ZF.play || s.end; T.sm = damp(T.sm || 0, go ? 1 : 0, 6, dt); if (go) { T.step(dt); if (!s.end) ZF.p = .5; } else T.draw(); const k = T.t; if (Math.abs(k - (s.hudT ?? -1)) > .24 || (s.end && s.hudT !== 1e9)) { s.hudT = s.end ? 1e9 : k; ZF.town(T.count(), Math.min(k, T.done || 1e9), T.n, T.hist, s.meT, T.done); } };
  s.idle = () => tall() ? { tgt: [0, 1.2, 1.5], dist: 33, th: .3, ph: .62 } : { tgt: [0, 1.4, 1], dist: 31, th: .28, ph: .40 }; s.cam = (p, t) => { const P = T.P; if (s.fol && !s.end) { const a = P[1]; s.fx = damp(s.fx ?? a.x, a.x, 4, .016); s.fz = damp(s.fz ?? a.z, a.z, 4, .016); return { tgt: [s.fx, 1.1, s.fz], dist: tall() ? 12 : 9.5, th: .45 + Math.sin(t * .1) * .25, ph: .30 }; } const o = s.idle(); if (s.end) return { ...o, tgt: [0, 1, 0], th: o.th + (T.t - T.done) * .05, ph: tall() ? .74 : .56, dist: tall() ? 34 : 29 }; o.th += Math.sin(t * .07) * .16; return o; };
  s.follow = v => { s.fol = v; c.user = 0; S.cam = 1; $('#twF').setAttribute('aria-pressed', String(!!v)); };
}
const BUILD = { jp: buildJp, wd: buildWd, tw: buildTw }, TXT = { jp: '', wd: '夜の地球を用意しています…', tw: '街のひろばを用意しています…' };
let sw = 0; async function show(m) {
  const id = ++sw; if (S.m === m) return; c.calm(6); if (S.m) await Promise.race([c.fadeTo(1, RM ? .01 : .35), new Promise(r => setTimeout(r, 900))]); if (id !== sw) return; if (!S.sc[m]) { const w = $('#zfWait'); w.textContent = TXT[m]; w.hidden = !TXT[m]; await new Promise(r => setTimeout(r, 40)); for (const k in S.sc) S.sc[k].G.visible = false; S.B ||= {}; await (S.B[m] ||= BUILD[m]()); if (id !== sw) return; }
  for (const k in S.sc) S.sc[k].G.visible = k === m; for (const k in S.L) for (const L of S.L[k]) L.show(k === m); const o = OPT[m]; Object.assign(c.o, o); c.cam.near = o.near; c.cam.far = o.far; c.cam.updateProjectionMatrix(); c.floor = m === 'tw' ? .4 : null; c.scene.background = m === 'jp' ? BG : m === 'wd' ? BW : null; S.m = m; S.cam = 1; c.user = 0; const s = S.sc[m]; if (m === 'tw') { s.reset(); c.view(s.idle(), { snap: true }); } else { const R = ZF.R[m]; if (R) { s.use(R); S.T = ZF.T; c.view(ZF.p > 0 ? s.cam(ZF.p, c.t) : s.idle(), { snap: true }); s.has = R; } } if (!s.warm) { s.warm = 1; await warm(); $('#zfWait').hidden = true; if (id !== sw) return; } c.calm(4); c.fadeTo(0, RM ? .01 : .6);
}
ZF.on.mode = m => show(m);
ZF.on.result = (R, m, same) => { const s = S.sc[m]; if (!s || S.m !== m) return; s.use(R, same); s.has = R; if (!same) { S.cam = 1; c.user = 0; S.t0 = 0; } else snd.tap(); };
ZF.on.play = v => { const s = S.sc[S.m]; if (S.m === 'tw' && s) { if (v && (s.end || ZF.p >= 1)) s.reset(); if (v && s.T.t < .1) ZF.msg('赤いぼうしが鬼。タッチされたら、鬼がふえます'); } if (v) { c.user = 0; S.cam = 1; snd.whoosh(.12); S.nk = 0; } }; ZF.on.seek = () => { }; ZF.on.end = () => snd.bell(880, .1);
c.tap((r, e) => { const s = S.sc[S.m]; if (!s) return; if (S.m === 'tw') { s.follow(s.fol ? 0 : 1); return; } const n = s.pick(r); if (n && n !== ZF.O[S.m].me) { ZF.change('me', n); ZF.msg('あなたの場所を「' + s.J.P[n - 1].name + '」にしました'); } });
document.querySelectorAll('[data-cam]').forEach(b => b.onclick = () => { const s = S.sc[S.m]; if (!s || S.m === 'tw') return; c.user = 0; S.cam = 0; const k = b.dataset.cam, o = s.idle(); if (S.m === 'jp') c.view(k === 'all' ? ov() : { tgt: s[k === 'me' ? 'b' : 'a'], dist: tall() ? 24 : 18, th: o.th + .1, ph: .56 }, { k: 2 }); else { const q = k === 'me' ? s.q : s.f; c.view(k === 'all' ? wv() : { tgt: [0, 0, 0], th: q[0] * D2R, ph: clamp(q[1] * .8, -50, 55) * D2R, dist: 21 }, { k: 2 }); } });
$('#twF') && ($('#twF').onclick = () => { const s = S.sc.tw; s && s.follow(s.fol ? 0 : 1); }); $('#twR') && ($('#twR').onclick = () => { const s = S.sc.tw; if (!s) return; ZF.play && ZF.setPlay(false); s.reset(); s.end = 0; ZF.setPlay(true); });
c.on((dt, t) => {
  const m = S.m, s = S.sc[m]; if (!s) return; if (m === 'tw') s.step(dt); else { S.T = ZF.R[m] ? ZF.p > 0 ? ZF.T : 0 : -1; if (s.has) { s.step(dt); const R = ZF.R[m], cg = S.T >= R.me.t; if (cg !== s.cg) { s.cg = cg; s.me.d.classList.toggle('red', cg); if (cg && ZF.play) snd.good(); } if (ZF.play) { const n = Math.floor(Math.log2(R.caught(S.T))); if (n > (S.nk || 0) && t - (S.nt || 0) > .09) { S.nk = n; S.nt = t; snd.note(196 * Math.pow(2, (Math.floor(n / 5) * 12 + [0, 2, 4, 7, 9][n % 5]) / 24 + .1), { type: 'triangle', dur: .35, v: .07 }); } } } }
  if (c.user) S.cam = 0; if (S.cam && (m === 'tw' || s.has) && !OG) { const mv = m === 'tw' ? s.cam(0, t) : ZF.p > 0 ? s.cam(ZF.p, t) : s.idle(); if (m === 'wd' && ZF.p <= 0) { S.t0 = (S.t0 || 0) + dt; mv.th += Math.sin(S.t0 * .12) * .12; } c.view(mv, { k: ZF.play ? 1.7 : 1.5 }); }
});
(async () => {
  await ZF.boot0; if (mode() === 'jp') { await ZF.F.jp; await (S.B = { jp: buildJp() }).jp; S.m = 'jp'; Object.assign(c.o, OPT.jp); c.view(ov(), { snap: true }); S.sc.jp.st.show(false); S.sc.jp.me.show(false); await warm(); c.start(); S.tFirst = performance.now() - t00; await ZF.boot; const R = ZF.R.jp; if (R && S.m === 'jp') { S.sc.jp.use(R); S.sc.jp.has = R; S.sc.jp.warm = 1; S.sc.jp.st.show(true); S.sc.jp.me.show(true); } } else { c.view({ tgt: [0, 0, 0], dist: 40, th: 0, ph: .2 }, { snap: true }); await ZF.boot; await show(mode()); c.start(); S.tFirst = performance.now() - t00; }
  S.tReady = performance.now() - t00; S.ready = 1; if (OG) { c.scene.traverse(() => { }); const s = S.sc[S.m]; const v = Q.get('v') ? JSON.parse(Q.get('v')) : S.m === 'tw' ? s.idle() : s.cam(ZF.p || .9, 0); c.view(v, { snap: true }); }
  window.__t = () => ({ m: S.m, T: S.T, p: ZF.p, first: S.tFirst, ready: S.tReady, ms: c.ms, tris: c.tris, calls: c.calls, q: c.q });
})();
