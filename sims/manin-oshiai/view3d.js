// 満員電車の押し合い：3Dの画面。計算（model.js）の1人ずつを、車内の3Dにうつす
import { Cine, THREE, V3 } from '../../assets/cine/core.js';
import { useMats } from '../../assets/cine/mats.js';
import { Sky } from '../../assets/cine/sky.js';
import { Snd } from '../../assets/cine/sound.js';
import { tour, reduced } from '../../assets/cine/kit.js';
import { fit, cl, H, PI } from './bits.js';
import { Car } from './car.js';
import { World } from './world.js';
import { Folk } from './folk.js';
import { Riders } from './riders.js';
import { Fx } from './fx.js';
import { pix } from './pix.js';
import { g as M } from './model.js';
const qs = new URLSearchParams(location.search), og = qs.get('og'), $ = i => document.getElementById(i), wt = (n = 0) => new Promise(r => setTimeout(r, n)), PH = matchMedia('(max-width:640px)').matches || /[?&]lo\b/.test(location.search);
export const S = { auto: false, vw: 'up' }, hooks = {}, set = {}, go = {}; export let c, snd;
let car, world, folk, R, fx, key = '', cut = true, tt = 0, drag = null, pend = null, sv = null, jt = 0, noLab = 0, bk = '', ogv = null; const K = M.K, C3 = new THREE.Color(), cc = {};
const X = x => x - K.L / 2, Z = y => K.W / 2 - y;
// 色（計算の色わけ）→ 3Dの色
const col = (f, k = 1, b = 0) => { const t = Math.round((M.heatT(f) * k + b) * 40); return cc[t] ||= (() => { const c = M.heatRGB(t / 40); C3.setRGB(c[0] / 255, c[1] / 255, c[2] / 255, THREE.SRGBColorSpace); return [C3.r, C3.g, C3.b]; })(); };
// 見る所
const you = () => R.W.get(M.cr.you), VW = {
  up: () => { const p = c.cw / c.ch < 1.15; return { tgt: [0, .40, p ? .30 : .42], th: -.17, ph: p ? .98 : .86, fov: 26, dist: fit(c, p ? 5.3 : 6.6, 4.9, 26) + 1.2 }; },
  top: () => { const p = c.cw / c.ch < 1.15; return { tgt: [0, .9, p ? .22 : .34], th: 0, ph: 1.5, fov: 24, dist: fit(c, p ? 4.7 : 5.6, 4.5, 24) + .8 }; },
  near: () => { const w = you(), z = w ? w.Z : 0; return { tgt: [w ? w.X : 0, 1.02, z], th: z < -.6 ? .5 : -.42, ph: .66, fov: 32, dist: fit(c, 2.3, 2.35, 32) }; },
  eye: () => ({ th: 0, ph: -.10, fov: c.cw / c.ch < 1.15 ? 74 : 62 }), bar: () => { const p = c.cw / c.ch < 1.15; return { tgt: [p ? .52 : .34, 1.30, p ? 0 : .1], th: -.33, ph: .86, fov: 26, dist: fit(c, p ? 4.1 : 4.7, p ? 3.9 : 3.75, 26) + 1.1 }; }, home: () => ({ tgt: [-.1, 1.02, .4], th: -.20, ph: .06, fov: 34, dist: fit(c, 5.2, 3.0, 34) + 1.2 }) };
export async function boot() {
  const P = k => hooks.load?.(k), el = $('view3d'); c = new Cine(el, { fov: 28, near: .06, far: 900, exposure: .96, bloom: .26, threshold: 1.25, ao: .85, aoR: .32, aoFar: 30, shadow: 2048, wide: .01, minDist: 1.6, maxDist: 22, minPh: -.02, maxPh: 1.52, grain: .010, look: { lift: [.005, .006, .010], gain: [1.02, 1.0, .985], sat: 1.06, con: .10, vig: .22 } }); useMats(c); P(.04); await wt();
  new Sky(c, { sun: { el: 52, az: -32 }, turb: 2.2, clouds: .45, cirrus: .5, seed: 8, fog: .0032, fogH: .004, ground: 0x8a8f86, area: 7, center: [0, .6, 0], power: .86, envK: 1.05, drift: .0004 }); P(.10); await wt(); let n = 0; const nx = () => (P(Math.min(.95, .12 + .034 * ++n)), wt());
  c.sun([-.44, .80, .46], '#fff0da', 4.6, 7.2, [0, .5, 0]); car = new Car(c); await car.build(nx); folk = new Folk(c, { rows: 200, max: 120, res: PH ? .033 : .028, lores: PH ? .048 : .040 }); await folk.build(nx, { n: { b: 120, h: 110, g: 90 } }); world = new World(c); await world.build(folk, nx); R = new Riders(c, M, folk); R.px = 0; R.init(); fx = new Fx(c, M); P(.96); await wt(); try { M.pix = pix(c); } catch (e) { console.warn(e); }
  snd = new Snd($('kSnd')); snd.bed('rail', { f: 150, q: .6, v: 0, lfo: 3.2, type: 'lowpass' }); snd.bed('air', { f: 900, q: .4, v: 0, lfo: .4, type: 'bandpass' }); snd.bed('cloth', { f: 2400, q: .7, v: 0, lfo: 2.1, type: 'bandpass' }); M.snd3 = 1; M.onSnd = v => snd.toggle(v);
  for (const b of document.querySelectorAll('[data-ev],[data-spot],[data-mean],[data-drive],[data-wide],#moShuf')) b.addEventListener('click', () => M.off());
  M.onCmp = s => { const mx = Math.max(60, ...s.map(o => o.max)); pend = null; bars(s, mx); }; M.off = () => { if (!S.auto) bars(null); };
  c.on(tick); c.onResize = () => { if (!key.endsWith(c.cw + 'x' + c.ch)) cut = true; }; mouse(); window.V = { S, c, M, set, go, halt, auto: start, hooks, car, world, folk, R, fx, cut: () => { cut = true; key = ''; }, bars }; if (og) ogScene(); $('view3d').dataset.vw = S.vw;
  // さきに全部の見え方を1回ずつ描いておく（はじめて切りかえた時に止まらないように）
  if (!og) { const f = M.frame; M.frame = () => { }; for (const v of ['home', 'eye', 'up']) { S.vw = v; key = ''; cut = true; tick(.001, 0); if (v === 'home') world.P.visible = true; c.draw(0); await wt(); } M.frame = f; key = ''; cut = true; } c.start(); P(1);
}
set.vw = v => { S.vw = v; key = ''; $('view3d').dataset.vw = v; };
const NM = { door: 'ドアの前', cornF: '前のすみ', cornR: '後ろのすみ', opp: '反対のドア', mid: 'まん中', strap: 'つり革' };
function bars(s, mx) { if (!s) { if (fx.P) { fx.bars(null); key = ''; } return; } key = ''; if (S.vw === 'eye' || S.vw === 'home') { set.vw('up'); hooks.mark?.(); } const mn = Math.min(...s.map(o => o.max)), gm = M.mode === 'game'; fx.bars(s.map(o => { const q = M.SPOTS[o.spot]; return { x: X(q.x), z: Z(q.y), v: o.max / mx, c: col(o.max, .75, .2), html: `<b>${M.kgs(o.max)}kg分</b>${gm ? 'ABCDE'[o.spot] + '　' : ''}${NM[q.id]}`, k: o.max === mn ? 'ok' : o.max === mx ? 'ng' : '' }; })); s.forEach((o, i) => fx.pl[i].L.kind(o.max === mn ? 'ok' : o.max === Math.max(...s.map(q => q.max)) ? 'ng' : '')); }
function camera(dt) {
  const eye = S.vw === 'eye', nm = fx.P || (S.vw === 'up' && M.mode === 'game' && M.G.ph === 'pick') ? 'bar' : S.vw, k = nm + c.cw + 'x' + c.ch; if (ogv) { c.free = null; if (cut) c.view(ogv, { snap: true }); cut = false; return; }
  if (key !== k) { const was = key.split(/\d/)[0], v = VW[nm](); key = k; c.o.minPh = eye ? -.9 : S.vw === 'home' ? -.01 : .12; c.o.maxPh = eye ? .7 : S.vw === 'home' ? .5 : 1.52; c.free = eye ? eyeCam : null; c.view(v, { snap: cut || eye || was === 'eye' || was === 'home' || S.vw === 'home', k: 3 }); if (eye) { c.fov = v.fov; c._fit(); } cut = false; }
  else if (nm === 'near' && !drag) { const w = you(); if (w) { const g = c.c1_.tgt; g.x += (w.X - g.x) * Math.min(1, dt * 5); g.z += (w.Z - g.z) * Math.min(1, dt * 5); } }
}
const ev = V3(), ed = V3();
function eyeCam(cam, dt) { const w = you(); if (!w) return; const h = M.cr.you.h * .935, g = c.c1_, a = w.ry - g.th, p = g.ph - .02; w.ey = w.ey == null || cut ? a : a; ev.set(w.X + w.ln[0] * .9 + Math.sin(w.ry) * .07, h, w.Z + w.ln[1] * .9 + Math.cos(w.ry) * .07); cam.position.copy(ev); ed.set(Math.sin(a) * Math.cos(p), Math.sin(p), Math.cos(a) * Math.cos(p)); cam.lookAt(ev.add(ed)); cam.rotateZ(-(w.ln[0] * Math.cos(w.ry) - w.ln[1] * Math.sin(w.ry)) * .55); void dt; }
let rings = [];
function tick(dt, t) {
  M.frame(dt); const cr = M.cr, run = M.running; if (run) tt += dt; const d = run ? dt : 0, eye = S.vw === 'eye', home = S.vw === 'home', full = eye || home, o3 = !full;
  world.tick(d, M.px0, M.plat); R.px = world.px; R.sync(d, tt); car.doors(cr.gap); camera(dt); const cp = c.cam.position; car.noF = S.vw === 'near'; car.show(full, cp.z, cp.y);
  // つり革：つかんでいる人のものは、手の方へかたむく
  rings.length = 0; const hs = new Set(), m = full ? 2.5 : 1.35, L = K.L; for (const r of R.straps) for (const k of [-1, 0, 1]) { if (k && !(k < 0 ? r.w.X > L / 2 - m : r.w.X < -L / 2 + m)) continue; rings.push(k ? { ...r, x: r.x + k * L, hx: r.hx + k * L } : r); hs.add(Math.round((r.x + k * L) / L * K.NSTRAP * 2) + (r.z > 0 ? 'a' : 'b')); }
  const sx = M.lx * .8, sz = -M.ly * .8; for (let i = -K.NSTRAP; i < K.NSTRAP * 2; i++) { const x = X((i + .5) * L / K.NSTRAP); if (Math.abs(x) > 7.3) continue; for (const z of [.6, -.6]) if (!hs.has(Math.round(x / L * K.NSTRAP * 2) + (z > 0 ? 'a' : 'b'))) { const w = Math.sin(tt * 2.1 + i * 1.7) * .006; rings.push({ x, z, hx: x + sx + w, hy: 1.600 + (sx * sx + sz * sz) * 1.2, hz: z + sz + w * .6, yaw: 0 }); } } car.straps(rings);
  folk.begin(); R.draw(m, o3 && S.vw !== 'near' ? 1 : 0, eye, drag); world.people(); folk.end();
  // 力の帯・かべに当たる所
  fx.begin(); if (!full && !noLab) { const B = 2.5 + m, pa = Math.hypot(cr.ax, cr.ay), y0 = .70; for (const k in M.leg) { const q = M.leg[k]; if (q.f < 9) continue; const a = q.a, b = q.b, x1 = X(a.dx), z1 = Z(a.dy), x2 = b ? x1 + M.wrapd(b.dx - a.dx) : x1 + M.wrapd(q.x - a.x), z2 = Z(b ? b.dy : q.y), w = cl(.008 + q.f * .000125, .011, .046), C = col(q.f, .72, .28), dir = pa > .18 ? Math.sign((x2 - x1) * -cr.ax + (z2 - z1) * cr.ay) || 1 : b ? 0 : 1, ya = a.h * y0, yb = b ? b.h * y0 : ya; for (const s of [-L, 0, L]) if (Math.min(x1, x2) + s < B && Math.max(x1, x2) + s > -B) { fx.line(x1 + s, ya, z1, x2 + s, yb, z2, w, C, dir); if (!b && q.f > 30) fx.star(x2 + s, yb, z2, cl(q.f * .0009, .07, .20), col(q.f)); } } } fx.end(c.t);
  fx.ax = c.cw / c.ch < 1.15 ? -1.75 : -2.35; fx.push(-cr.ax, cr.ay, Math.hypot(cr.ax, cr.ay), !full && !noLab, dt); marks(cr, full); fx.tick(dt);
  const F = cr.you.Fs; hooks.hud?.(M.f0(F), M.kgs(F), M.mode === 'game' && M.G.o ? M.G.o.rate : M.S.rate);
  const v = M.vv * (run ? 1 : 0); snd.vol('rail', .34 * v); snd.vol('air', .05 * v); snd.vol('cloth', run ? .05 * cl(F / 260) : 0); if (snd.on && v > .3 && (jt += dt * v) > 1.35) { jt = 0; for (const e of [0, .13]) snd.hit({ f: 210, q: 1.1, dur: .10, v: .22 * v, delay: e, type: 'lowpass' }); }
}
// 札と輪：あなた・えらべる場所・くらべる柱
function marks(cr, full) {
  const w = you(); if (!w) return; const F = cr.you.Fs, G = M.G, pick = M.mode === 'game' && G.ph === 'pick', x = drag ? X(drag.x) : w.X, z = drag ? Z(drag.y) : w.Z, y = drag ? .16 : 0, on = !noLab && S.vw !== 'eye'; fx.yr.visible = fx.y2.visible = on && !full && !fx.P; const s = 1 + .04 * Math.sin(c.t * 3.2); fx.yr.position.set(x, .012 + y * .1, z); fx.y2.position.set(x, .014, z); fx.yr.scale.setScalar(s); fx.y2.scale.setScalar(s); fx.yl.p.set(x + (drag ? 0 : w.ln[0]), y + cr.you.h + .13, z + (drag ? 0 : w.ln[1])); fx.yl.show(on && !pick && !fx.P); if (F < 6 || drag) fx.yl.set('あなた').kind('0'); else fx.yl.set(M.kgs(F) + 'kg分').kind(M.heatT(F) < .34 ? '1' : M.heatT(F) < .66 ? '2' : '3');
  const sp = pick ? M.LV[G.lv].sp : null; fx.sp.forEach((q, i) => { const v = !!sp && sp.includes(i); q.r.visible = q.q.visible = v; q.L.show(v); if (!v) return; const e = M.SPOTS[i], a = cr.you.spot === i; q.r.position.set(X(e.x), .02, Z(e.y)); q.q.position.set(X(e.x), 1.02, Z(e.y)); q.q.scale.y = 2.04; q.r.material.color.set(a ? 0xffc400 : 0xffffff); q.q.material.uniforms.c.value.set(a ? 0xffc400 : 0x9fe8ff); q.L.p.set(X(e.x) * 1.22, 2.02, Z(e.y)); q.L.set(a ? `<b>${'ABCDE'[i]}</b> <i>あなた</i>` : `<b>${'ABCDE'[i]}</b>`).kind(a ? 'on' : 'off'); });
  // ゲームの答え合わせ：場所ごとの力の柱
  const nk = M.mode === 'game' ? (G.ph === 'result' || G.ph === 'end') && G.res ? 'g' + G.k + G.lv : '' : 'lab'; if (nk !== bk) { if (!nk) bars(null); if (nk[0] === 'g') { const a = G.res.all; bars(a, Math.max(60, ...a.map(o => o.max))); } else if (bk[0] === 'g') bars(null); bk = nk; }
}
// 指でうごかす：あなたをつまむと動く。ほかの所をなぞると、見る向きが変わる
function mouse() {
  const cv = c.canvas, pl = new THREE.Plane(V3(0, 1, 0), 0), q = V3(), scr = (x, y, z) => { q.set(x, y, z).project(c.cam); return [(q.x + 1) / 2 * c.cw, (1 - q.y) / 2 * c.ch]; }, pos = e => { const b = cv.getBoundingClientRect(); return [e.clientX - b.left, e.clientY - b.top]; }, seg = (p, a, b) => { const dx = b[0] - a[0], dy = b[1] - a[1], k = cl(((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy || 1)); return H(p[0] - a[0] - dx * k, p[1] - a[1] - dy * k); }, bd = (e, x, z, h) => seg(pos(e), scr(x, .1, z), scr(x, h, z)), at = (e, y) => { pl.constant = -y; const p = c.ray(e).ray.intersectPlane(pl, q); return p ? [p.x + K.L / 2, K.W / 2 - p.z] : null; };
  const okv = () => fx.P || S.vw === 'up' || S.vw === 'top' || S.vw === 'near', hit = e => { const w = you(); return !S.auto && okv() && M.canMove() && w && bd(e, w.X, w.Z, M.cr.you.h) < 27; }; let tp = null, id = null; cv.style.outline = 'none'; cv.tabIndex = 0; cv.setAttribute('aria-label', '3Dの車内。矢印キーで「あなた」を動かす、1〜5で見る所をえらぶ');
  cv.addEventListener('touchstart', e => { if (e.touches.length === 1 && hit(e.touches[0]) && e.cancelable) e.preventDefault(); }, { passive: false }); cv.addEventListener('touchmove', e => { if (drag && e.cancelable) e.preventDefault(); }, { passive: false });
  cv.addEventListener('pointerdown', e => { tp = [e.clientX, e.clientY, performance.now()]; if (e.button || id != null || !hit(e)) return; M.touch(); bars(null); id = e.pointerId; c.noDrag = 1; const p = at(e, 1.0), y = M.cr.you; drag = { x: y.dx, y: y.dy, ox: p ? y.dx - p[0] : 0, oy: p ? y.dy - p[1] : 0, go: 0 }; try { cv.setPointerCapture(id); } catch (_) { } });
  addEventListener('pointermove', e => { if (e.pointerId !== id) { if (e.target === cv && !tp) cv.style.cursor = hit(e) ? 'pointer' : ''; return; } const p = at(e, 1.0); if (p) { [drag.x, drag.y] = M.legal(p[0] + drag.ox, p[1] + drag.oy); drag.go = 1; } });
  const up = e => { const t = tp; tp = null; if (id != null && e.pointerId === id) { id = null; c.noDrag = 0; const d = drag; drag = null; if (d.go && e.type === 'pointerup') { if (!M.running) $('moPause').click(); M.put(d.x, d.y); } return; } if (!t || e.target !== cv || e.type !== 'pointerup' || H(e.clientX - t[0], e.clientY - t[1]) > 9 || performance.now() - t[2] > 600 || S.auto) return;
    if (M.mode === 'game') { let b = -1, m = 34; if (M.G.ph === 'pick') M.LV[M.G.lv].sp.forEach(i => { const s = M.SPOTS[i], a = pos(e), o = scr(X(s.x), 2.16, Z(s.y)), d = Math.min(bd(e, X(s.x), Z(s.y), 2.0) + 6, H(a[0] - o[0], a[1] - o[1])); if (d < m) { m = d; b = i; } }); if (b >= 0) M.gamePick(b); } else if (okv()) { const p = at(e, S.vw === 'top' ? 1.4 : .95); if (p && p[0] > -.2 && p[0] < K.L + .2) { bars(null); M.tapAt(cl(p[0], 0, K.L), p[1]); } } }; addEventListener('pointerup', up); addEventListener('pointercancel', up);
  cv.addEventListener('keydown', e => { const i = '12345'.indexOf(e.key), b = document.querySelectorAll('#kAct [data-g=vw] button')[i]; if (i >= 0 && b) { b.click(); return; } const d = { ArrowRight: [1, 0], ArrowLeft: [-1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] }[e.key]; if (!d) return; e.preventDefault(); if (S.auto || !M.canMove()) return; M.touch(); bars(null); const y = M.cr.you, [a, b2] = M.legal(y.x + d[0] * .3, y.y + d[1] * .3); M.put(a, b2); });
}
// ── 通し再生：数字は、このページの計算から作る（いまの設定は、とっておいて元にもどす）
const T = window.__t, calc = (o, seq) => T.run({ rate: 180, z: 0, mean: 0, spread: 1, drive: 1, seed: 7, wide: false, spot: 1, ...o }, seq), kt = v => M.kgs(v) + 'kg分', SNM = i => NM[M.SPOTS[i].id], memo = {}, mm = (k, f) => memo[k] ??= f();
const br = () => mm('br', () => calc({}, ['brake'])), six = () => mm('six', () => M.six({}, ['door', 'go', 'curveL', 'brake']).sort((a, b) => a.max - b.max)), r1 = () => mm('r1', () => calc({ rate: 100 }, ['brake'])), r2 = () => mm('r2', () => calc({ rate: 200 }, ['brake'])), bd = () => mm('bd', () => calc({ spot: 0 }, ['board'])), st = () => mm('st', () => calc({ spot: 5 }, ['brake']));
const to = v => { set.vw(v); cut = true; }, sc = (o, v, e) => { bars(null); M.scene(o); to(v); if (e) setTimeout(() => S.auto && M.ev(e), 900); };
const TR = tour(S, hooks, [
  { s: 5.6, get a() { return `乗車率180%。この絵で、立つ人は${mm('n', () => new M.Crowd({ rate: 180, z: 0, mean: 0, spread: 1, drive: 1, seed: 7, wide: false, spot: 1 }).P.length)}人`; }, b: '体の大きさは、1人ずつちがいます', f: () => sc({}, 'up') },
  { s: 7.4, a: 'ブレーキ。みんなが、前へおされる', b: '1人ぶんの力が、前の人へ、前の人へと足し算になります', f: () => sc({}, 'up', ['brake']) },
  { s: 7.0, get a() { return `前のすみの「あなた」に、最大${kt(br().max)}`; }, b: '服の色が赤いほど、強くおされています', f: () => sc({}, 'near', ['brake']) },
  { s: 7.2, get a() { return `反対に、つり革につかまると${kt(st().max)}`; }, b: '自分でささえる人がいると、そこで力が止まります', f: () => sc({ spot: 5 }, 'near', ['brake']) },
  { s: 8.0, a: '乗ってくるときは、ドアの前がきつい', get b() { return `4人乗ってきたとき、最大${kt(bd().max)}（この並び方の計算）`; }, f: () => sc({ spot: 0 }, 'home', ['board']) },
  { s: 6.6, a: 'カーブでは、まがる向きと反対へ', b: '左へまがると、右のドアの側へおされます', f: () => sc({ spot: 4 }, 'top', ['curveL']) },
  { s: 6.6, get a() { return `乗車率100%なら、同じブレーキで${kt(r1().max)}`; }, get b() { return `200%では${kt(r2().max)}。混むほど、力の列が長くなります`; }, f: () => sc({ rate: 100 }, 'up', ['brake']) },
  { s: 6.4, a: 'あなたの目の高さで見る、200%', b: '国の資料では「体が触れ合い、相当な圧迫感」', f: () => sc({ rate: 200, spot: 1 }, 'eye', ['brake']) },
  { s: 8.6, get a() { return `いちばん楽なのは「${SNM(six()[0].spot)}」`; }, get b() { const s = six(); return `ドア→発車→カーブ→ブレーキの最大：${kt(s[0].max)}と、${SNM(s[5].spot)}の${kt(s[5].max)}`; }, f: () => { sc({ spot: 4 }, 'up'); const s = six(); bars(s, Math.max(60, s[5].max)); } }
], () => fin());
const fin = () => { bars(null); if (sv) { M.back(sv.m); S.vw = sv.v; sv = null; } bk = M.mode === 'game' ? '' : 'lab'; to(S.vw); };
export function start() { if (S.auto) return; if (M.mode === 'game' && M.G.ph === 'run') { hooks.say?.('走行中です', '結果が出てから、もう一度おしてください', 3); return; } sv = { m: M.save(), v: S.vw }; hooks.say?.('計算しています…'); TR.start(); hooks.mark?.(); } export { start as auto };
export const halt = () => { if (TR.stop()) { fin(); hooks.mark?.(); return true; } };
function ogScene() { M.scene({ rate: 200, spot: 0 }); M.ev(['brake']); for (let i = 0; i < 118; i++) { M.frame(1 / 60); R.sync(1 / 60, i / 60); } const f = M.frame; M.frame = () => f(0); ogv = { tgt: [.12, .92, .35], th: -.26, ph: .56, fov: 28, dist: 7.6 }; cut = true; }
void PI; void reduced;
