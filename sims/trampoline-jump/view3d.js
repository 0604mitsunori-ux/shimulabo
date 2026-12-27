// トランポリン 3D：元の計算（model.js の S・G）を、人・ベッド・景色にうつす
import { THREE, Cine, V3, clamp, lerp, damp, ease, smooth } from '../../assets/cine/core.js';
import { Snd } from '../../assets/cine/sound.js';
import { tour, qs } from '../../assets/cine/kit.js';
import { g as M } from './model.js';
import { place, world } from './place.js';
import { Tramp } from './tramp.js';
import { Kid } from './kid.js';
const PI = Math.PI; export const S = { auto: false, cam: 'auto' }, hooks = {}, set = {}; export let c, snd; const P = M.S, G = M.G, K = M.K, og = qs.get('og'); let W, T, kid, stars, best, bestL, lab = [], here, slow = 1, slowT = 1, zk = 1, last = 0, camK = '', phO = '', massK = 1, camY = 2, auN = -1, seq = [], shd, tm = V3();
export async function boot() {
  const L = p => hooks.load?.(p), nx = () => new Promise(r => setTimeout(r, 0)); c = new Cine(document.getElementById('view3d'), { fov: 36, look: 'day', bloom: .4, threshold: 1.25, near: .12, far: 2200, ao: .8, aoR: .5, aoFar: 40, dof: 0, minDist: 1.6, maxDist: 400, minPh: -.25, maxPh: 1.45, wide: 1.3, squeeze: .45, shadow: 2048 }); L(.08); await nx(); W = await place(c, async () => { await nx(); }); L(.6); T = new Tramp(c, M.SRC); L(.7); await nx(); kid = new Kid(c); L(.92); await nx();
  // 星つぶ・さいこうの高さの輪・目もり
  { const s = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = -PI / 2 + i * PI / 5, r = i % 2 ? .45 : 1; s[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); } stars = new THREE.InstancedMesh(new THREE.ExtrudeGeometry(s, { depth: .3, bevelEnabled: true, bevelSize: .08, bevelThickness: .08, bevelSegments: 1 }).translate(0, 0, -.15), new THREE.MeshStandardMaterial({ roughness: .3, metalness: .3, emissive: 0xffffff, emissiveIntensity: .12 }), 160); stars.setColorAt(0, new THREE.Color(1, 1, 1)); stars.frustumCulled = false; stars.count = 0; c.scene.add(stars); }
  best = new THREE.Mesh(new THREE.TorusGeometry(1.25, .022, 10, 90).rotateX(PI / 2), new THREE.MeshBasicMaterial({ color: 0xff8a1e, transparent: true, opacity: .9, toneMapped: false })); best.visible = false; c.scene.add(best); bestL = c.label('', V3(), { cls: 'tj-best' }); for (let i = 0; i < 14; i++) lab.push(c.label('', V3(), { cls: 'tj-m' })); here = c.label('▼', V3(), { cls: 'tj-here' }); lab.sc = [c.label('木 5 m（設定）', V3(-5.6, 5.5, -2.2), { cls: 'tj-s' }), c.label('3階だてのビル 10 m', V3(2.6, 10.6, -9), { cls: 'tj-s' })];
  { const cv = document.createElement('canvas'); cv.width = cv.height = 128; const x = cv.getContext('2d'), g = x.createRadialGradient(64, 64, 4, 64, 64, 62); g.addColorStop(0, 'rgba(0,0,0,.75)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); shd = new THREE.Mesh(new THREE.PlaneGeometry(1.2, .9).rotateX(-PI / 2), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(cv), transparent: true, depthWrite: false, opacity: .4 })); shd.renderOrder = 2; c.scene.add(shd); }
  snd = new Snd(document.getElementById('kSnd')); snd.bed('wind', { f: 700, q: .5, v: 0, lfo: .6 }); snd.bed('bird', { f: 3600, q: 9, v: .004, lfo: 3 }); M.pop = (t, col) => { hooks.pop?.(t, col); if (/ぴったり/.test(t)) snd.good(); else if (/はやい|おそい/.test(t)) snd.hit({ f: 300, to: 160, dur: .16, v: .25, q: 1 }); else if (/しりもち/.test(t)) snd.bad?.(); };
  // 絵をさわる＝ふみこむ
  { let d = null; c.canvas.addEventListener('pointerdown', e => { if (S.auto) return; if (M.mode() === 'game' && G.on) { e.preventDefault(); M.onPush(); } else d = [e.clientX, e.clientY, performance.now()]; }); addEventListener('pointerup', e => { if (!d) return; const q = d; d = null; if (Math.hypot(e.clientX - q[0], e.clientY - q[1]) < 9 && performance.now() - q[2] < 500 && M.mode() === 'game' && !S.auto) M.onPush(); }); }
  if (og) { M.resetGame(); G.on = G.live = true; M.startAir(1.75); P.t = P.Ta * .5; P.trick = { i: 0, t0: P.t - .22, dur: .45 }; }
  cam(0, true); c.on(tick); window.V = { S, c, M, P, G, W, T, kid, hooks, set, halt, auto: start, world: i => world(c, W, i), slow: v => slowT = v }; c.start(); L(1);
}
set.cam = v => { S.cam = v; camK = ''; zk = 1; last = 0; };
const FACE = 1.12;
// ───── カメラ：いつもはベッドと人がどちらも入るように。高くとんだら、人について上がる ─────
function cam(dt, snap) {
  const p = M.pos(), H = T.H, y = H + p.y, vh = Math.tan(c.cam.fov * PI / 360) * 2, asp = c.cam.aspect, hb = 1.3 * massK, low = innerWidth <= 700 ? .165 : 0, peak = P.ph === 'osc' ? 0 : Math.max(P.h, P.hout || 0), top = M.view.top, k = S.cam; let tgt, dist, v0 = {}, ck = 4; if (og) { c.view({ tgt: [.15, H + 1.22, 0], dist: 6.1, th: .46, ph: .03, fov: 36 }, { snap: true }); return; }
  if (k === 'pov') { if (camK !== k) { camK = k; } c.free = (C) => { const y2 = Math.max(H + .2, H + M.pos().y + 1.25 * massK); const fx = Math.sin(FACE), fz = Math.cos(FACE); C.position.set(fx * .20, y2 + .02, fz * .20); C.up.set(fx, 0, fz); C.lookAt(fx * .62, H - 1.2, fz * .62); C.up.set(0, 1, 0); }; return; } c.free = null;
  if (k === 'near') { ck = 9; dist = Math.max(3.3 * massK, 2.6 / (vh * Math.min(asp, 1))) * .95; tgt = [0, y + hb * .5 + p.v / ck * .9 - low * dist * vh * .7, 0]; v0 = { th: .62, ph: .10 }; }
  else if (k === 'bed') { dist = Math.max(4.4, 4.2 / (vh * asp)); tgt = [0, H + .20 - low * dist * vh * .6, 0]; v0 = { th: .52, ph: .30 }; }
  else if (k === 'all') { const V = (top + .9) / (1 - low); ck = 3; tgt = [0, V / 2 - .35 - low * V, 0]; dist = Math.max(V * 1.02 / vh, 5.2 / (vh * asp)); v0 = { th: .34, ph: .05 }; }
  else { const wmin = 4.9 / asp, V = clamp(Math.min(top + .9, 9.2), Math.max(4.4, wmin), Math.max(9.2, wmin)); const c0 = V / 2 - .40 - low * V; let cy = c0; if (top + .9 > V * (1 - low)) { ck = 7; cy = clamp(y + hb * .5 - V * (.10 + low * .5) + p.v / ck * .9, c0, 1e4); } camY = cy; tgt = [0, cy, 0]; dist = V * 1.02 / vh; v0 = { th: .40, ph: P.world ? .05 : .13 }; }
  const g = c.c1_; if (last && !snap) zk = clamp(zk * g.dist / last, .35, 3); const D = dist * zk, v = { tgt, dist: D }, kk = k + (P.world ? 1 : 0); if (camK !== kk || snap) { Object.assign(v, v0); camK = kk; } c.view(v, snap ? { snap: true } : { k: ck }); last = c.c1_.dist; void peak;
}
const hits = []; void hits;
function tick(dt, t) {
  const auto = S.auto; if (auto && P.ph === 'air' && G.on && P.tap === null && !P.lock && P.Ta - P.t <= dt * slow + .012) P.tap = 0; if (auto && seq.length && P.ph === 'air' && P.t > .04 && P.t < .5 * P.Ta && !P.trick && !P.did && P.Ta > K.TD[seq[0]] + .15 && P.t > P.Ta / 2 - K.TD[seq[0]] / 2) { M.doTrick(seq.shift()); P.did = true; } if (P.ph !== 'air') P.did = false;
  slow = damp(slow, slowT, 8, dt); if (!og) M.frame(dt * slow); const p = M.pos(), d = Math.max(0, -p.y), air = P.ph === 'air', H = T.H; if (P.world !== W.i) { world(c, W, P.world); kid.space(P.world > 0); }
  const mk = Math.cbrt(P.m / 30); massK = damp(massK, mk, 6, dt); kid.size(massK);
  // ベッド：しずむ形と、はなれたあとのふるえ
  const wob = air ? -.07 * Math.exp(-P.sinceOff * 7) * Math.sin(P.sinceOff * 34) * Math.min(1, P.h) : 0; T.set(d > 0 ? d : wob, air ? Math.exp(-P.sinceOff * 5) * Math.sin(P.sinceOff * 26) * Math.min(1.4, .3 + P.h * .25) : 0); T.U.hot.value = damp(T.U.hot.value, slowT < .9 ? 1 : 0, 4, dt);
  if (P.ph !== phO) { if (P.ph === 'con') { const k = clamp(.35 + P.h * .09); snd.hit({ f: 190, to: 70, dur: .30, v: .5 * k, q: 1.6 }); snd.hit({ f: 900, to: 320, dur: .16, v: .12 * k, q: 3 }); if (P.h > 2.5) c.shake(clamp(P.h * .035, 0, .5)); } else if (P.ph === 'air' && phO) { snd.hit({ f: 130, to: 420, dur: .26, v: .32, q: 2.2 }); snd.whoosh?.(clamp(P.h * .03, .05, .3)); } phO = P.ph; }
  snd.vol('wind', air ? clamp(Math.abs(p.v) * .012, 0, .22) * (P.world === 2 ? 0 : 1) : 0);
  // 人
  const D = Math.max(M.refDepth(), .05), st = { ph: P.ph, y: H + p.y, up: air ? clamp(p.v / Math.max(P.v0, .1), -1, 1) : 0, q: clamp(d / D), hard: clamp(.45 + P.h * .14), push: !air && P.co && P.t > P.ci.T + P.tp, fail: P.fail, low: P.h < .9, trick: null }; if (P.trick) { const q = clamp((P.t - P.trick.t0) / P.trick.dur); st.trick = { i: P.trick.i, u: smooth(0, 1, q), b: P.trick.i === 0 ? Math.pow(Math.sin(q * PI), .7) : smooth(0, .22, q) * smooth(1, .80, q) }; } kid.face = FACE; kid.set(st, dt * Math.max(slow, .3));
  shd.position.set(0, H - .0 + (d > 0 ? -d + .02 : .012), 0); shd.visible = air; shd.material.opacity = .5 * Math.exp(-Math.max(0, p.y) * .5);
  // 合図の輪（あと 0.7 秒から小さくなる）
  const rem = P.Ta - P.t, cue = M.mode() === 'game' && air && P.apex && !G.over && rem < K.CUE; T.r0.visible = T.r1.visible = T.r2.visible = cue; if (cue) { const k = rem / K.CUE, r = .46 + k * 1.55; T.r1.scale.set(r, 1, r); const hot = rem * 1000 <= K.W[1]; T.r2.material.opacity = hot ? .75 : .18; T.r1.material.color.set(hot ? 0xfff08a : 0xffc21a); } hooks.cue?.(cue ? rem / K.CUE : -1, cue && rem * 1000 <= K.W[1], !!(P.tap !== null || P.lock));
  // 目もり
  cam(dt); const px = c.ch / (2 * c.c0.dist * Math.tan(c.cam.fov * PI / 360)), steps = [.5, 1, 2, 5, 10, 20, 50, 100]; let sp = steps.find(s => s * px >= 46) || 100; const top = Math.max(M.view.top * 1.5, 14), pr = clamp(1.9 / px, .05, 3); W.pole.scale.set(pr, top + sp * 2, pr); W.pU.st.value = sp; const cy = c.c0.tgt.y, i0 = Math.max(0, Math.ceil((cy - c.c0.dist * .55 - H) / sp)); lab.forEach((L, i) => { const h = (i0 + i) * sp, y = H + h; L.show(S.cam !== 'pov' && S.cam !== 'bed' && !og && y < cy + c.c0.dist * .62 && y < top + sp); if (L.on) { L.p.set(W.pole.position.x - pr - .1, y, W.pole.position.z); L.set((sp < 1 ? h.toFixed(1) : h) + ' m'); } });
  kid.F.head.visible = S.cam !== 'pov'; const topY = c.c0.tgt.y + c.c0.dist * Math.tan(c.cam.fov * PI / 360) * .74; lab.sc.forEach(L => L.show(L.p.y < topY && P.world === 0 && !og && S.cam !== 'pov' && S.cam !== 'bed' && S.cam !== 'near')); const bh = M.mode() === 'game' ? G.best : 0; best.visible = bh > .05 && !og && S.cam !== 'pov'; bestL.show(best.visible); if (best.visible) { best.position.y = H + bh; bestL.p.set(1.35, H + bh, .3); bestL.set(`さいこう ${bh.toFixed(2)} m`); } here.show(px * 1.3 * massK < 34 && S.cam !== 'pov'); if (here.on) here.p.set(0, H + p.y + 1.7 * massK, 0);
  // 星つぶ
  { const A = M.parts, m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), s = V3(), co = new THREE.Color(); stars.count = Math.min(160, A.length); for (let i = 0; i < stars.count; i++) { const o = A[i], z = ((o.x * 7919 % 1 + 1) % 1 - .5) * 1.6, z2 = (o.zz ??= z), k = 1 - o.t / o.life; e.set(o.t * 5 + i, o.t * 4 + i * 2, i); q.setFromEuler(e); s.setScalar(.055 * clamp(k * 2) * (o.star ? 1.2 : .6)); m.compose(tm.set(o.x, o.y, z2 * (1 + o.t)), q, s); stars.setMatrixAt(i, m); stars.setColorAt(i, co.set(o.col)); } stars.instanceMatrix.needsUpdate = true; if (stars.instanceColor) stars.instanceColor.needsUpdate = true; } hooks.data?.();
}
// ───── 通しで見る ─────
const cs = v => { S.cam = v; camK = ''; zk = 1; last = 0; }, lb = (w, o = {}) => { M.lab({ m: 30, k: 5000, x: .5, w, ...o }); };
const TR = tour(S, hooks, [
  { s: 6.2, a: '① 足がつくしゅんかんに ふみこむ', b: '黄色い輪が、白い輪に重なった時が「ぴったり」', f: () => { M.setMode('game'); M.setRun(true); G.on = true; slowT = 1; seq = []; cs('auto'); } },
  { s: 6.0, a: '② つづけると、どんどん高くなる', b: 'ふみこむ力が、ばねのエネルギーに足される', f: () => { } },
  { s: 5.0, a: '③ スローで見ると…', b: 'ばねがのびて、ベッドが深くしずむ', f: () => { cs('bed'); slowT = .28; } },
  { s: 4.6, a: '④ かいきゃく', b: '足を左右にひらく。30点', f: () => { slowT = .8; cs('near'); seq = [0]; } },
  { s: 4.8, a: '⑤ ひねり', b: '体をほそくすると、速く回る。50点', f: () => { seq = [1]; } },
  { s: 5.0, a: '⑥ ちゅうがえり', b: '体をまるめると、もっと速く回る。80点', f: () => { seq = [2]; } },
  { s: 4.4, a: '⑦ とんでいる人の目では…', b: 'ベッドが、小さく見える', f: () => { slowT = 1; cs('pov'); } },
  { s: 7.6, a: '⑧ 月でとぶと…', b: '重力が地球の約6分の1。同じばねで、12 m まで上がる', f: () => { lb(2); cs('auto'); } },
  { s: 6.0, a: '⑨ 火星では…', b: '重力は地球の約0.38倍。5 m くらい', f: () => { lb(1); } },
], () => { slowT = 1; seq = []; M.setMode('game'); cs('auto'); });
export const start = () => TR.start(); export { start as auto }; export const halt = () => { if (TR.stop()) { slowT = 1; seq = []; cs('auto'); M.setMode('game'); hooks.mark?.(); } }; export const go = {}; void ease; void lerp; void auN; void camY;
