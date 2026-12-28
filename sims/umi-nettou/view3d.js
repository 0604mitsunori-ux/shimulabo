// 海が熱湯だったら：3Dの画面。①海辺 ②5つの水そう ④地球 ⑤深い海 を、見ている所へ移しながら使いまわす
import { Cine, THREE, V3, clamp, lerp, damp, smooth, ease } from '../../assets/cine/core.js';
import { Snd } from '../../assets/cine/sound.js';
import { tour } from '../../assets/cine/kit.js';
import { stages } from '../../assets/cine/stages.js';
import { Reef, ground } from './reef.js';
import { Life } from './life.js';
import { Globe } from './globe.js';
import { Deep } from './deep.js';
import { g as M } from './model.js';
const qs = new URLSearchParams(location.search), og = qs.get('og'), PI = Math.PI, $ = i => document.getElementById(i), nx = () => new Promise(r => setTimeout(r));
export const S = { auto: false, cam: 'half', mode: 'main' }, hooks = {}, set = {}; export let c, snd, stg, sea;
let st, scS, W = {}, tr = null, hud = '', L = {}, last = -1; const mob = () => c.cw < 560, MODES = {};
export async function boot() {
  const P = k => hooks.load?.(k), el = $('view3d'); st = M.st; M.hold = true; c = new Cine(el, { fov: 48, look: { lift: [.004, .008, .012], gain: [1.02, 1, .99], sat: 1.12, con: .12, vig: .22 }, near: .06, far: 5000, exposure: .92, bloom: .42, threshold: 1.25, ao: .6, aoR: .4, aoFar: 26, shadow: 2048, wide: 1.25, squeeze: .62, minDist: 2.6, maxDist: 16, minPh: -.24, maxPh: .62, grain: .012 }); scS = c.scene; P(.04); await nx();
  sea = new Reef(c); await sea.build(k => P(.05 + k * .6)); c.floor = (x, z) => Math.max(ground(x, z) + .28, -1.9); sea.onThunder = () => { snd.hit({ f: 90, to: 38, dur: 2.6, v: .5, type: 'lowpass', wet: .6, delay: .5 }); };
  c._sl = c.sunL; const more = async () => { const env = (s, col, k) => { const b = c.scene; c._env = null; c.scene = s; c.env(col, k); c._env = null; c.scene = b; }; for (const X of [Life, Globe, Deep]) { const m = new X(c, M); await m.build(env); m.show(false); MODES[m.k] = m; await new Promise(r => setTimeout(r, 60)); } };
  snd = new Snd($('kSnd')); snd.bed('wave', { f: 420, q: .5, v: .10, lfo: .16, type: 'lowpass' }); snd.bed('rain', { f: 3200, q: .4, v: 0 }); snd.bed('steam', { f: 5200, q: .5, v: 0 }); snd.bed('boil', { f: 240, q: 1.2, v: 0, lfo: 5 }); snd.bed('deep', { f: 80, q: .8, v: 0, type: 'lowpass' });
  const cv = c.canvas; cv.tabIndex = 0; cv.setAttribute('aria-label', '3Dの海。左右の矢印で水温、スペースで再生・一時停止'); cv.addEventListener('keydown', e => { const k = e.key, d = k === 'ArrowRight' || k === 'ArrowUp' ? 1 : k === 'ArrowLeft' || k === 'ArrowDown' ? -1 : 0; if (d) { e.preventDefault(); halt(); if (S.mode === 'deep') M.setDepth(st.depth + (k === 'ArrowDown' || k === 'ArrowRight' ? 100 : -100)); else { st.play = false; M.setT(st.T + d * 2); } } else if (k === ' ') { e.preventDefault(); halt(); M.play(); } });
  c.on(tick); window.V = { S, c, M, sea, set, go, halt, auto: start, setMode, hooks, L, get stg() { return stg; } };
  if (og) { if (og !== '1') await more(); ogScene(); c.start(); return; } let ready = false; const slots = [...document.querySelectorAll('.cx-slot')]; stg = stages(c, el, slots.map(e => ({ slot: e, mode: e.dataset.m })), setMode, { busy: () => !ready }); stg.onMove = () => { if (S.auto && stg.L[stg.cur].mode !== 'main') halt(); hooks.mark?.(); }; setMode('main'); P(.98); await nx(); M.hold = false; c.start(); P(1);
  await new Promise(r => setTimeout(r, 500)); await more(); for (const i of [1, 2, 3]) { while (S.auto) await new Promise(r => setTimeout(r, 400)); stg.poster(i); await new Promise(r => setTimeout(r, 30)); } ready = true; S.ready = 1; stg.ask();
}
const VW = { half: () => mob() ? { tgt: [.95, .0, 0], dist: 6.9, th: .02, ph: .0009 } : { tgt: [.75, .0, 0], dist: 6.9, th: 0, ph: .0009 }, up: () => ({ tgt: [mob() ? 2.2 : 1.5, .95, -1.6], dist: 8.8, th: mob() ? -.16 : -.10, ph: .10 }), under: () => ({ tgt: [-1.9, -.86, .0], dist: 4.7, th: .02, ph: -.02 }), man: () => ({ tgt: [mob() ? 4.4 : 3.7, .95, -1.2], dist: mob() ? 4.9 : 4.7, th: .30, ph: .05 }) };
export const view = (snap, k = 1.7) => { if (S.mode !== 'main') return; c.view({ ...VW[S.cam](), fov: 48 }, { snap, k }); };
set.cam = v => { S.cam = v; view(false); };
export function setMode(m) { S.mode = m; const X = MODES[m]; c.scene = X ? X.scene : scS; c.sunL = X ? X.sun : c._sl; for (const k in MODES) MODES[k].show?.(k === m); $('view3d').dataset.mode = m; hooks.mode?.(m); hud = ''; last = -1; if (X) X.enter(mob()); else view(true); }
function tick(dt, t) {
  if (!M.hold) M.frame(dt); else if (S.auto) { if (tr) { tr.t += dt; const k = tr.e(clamp(tr.t / tr.d)); if (tr.T) { st.Td = st.T = lerp(tr.T[0], tr.T[1], k); } if (tr.D) st.depth = st.depthD = lerp(tr.D[0], tr.D[1], k); } M.frame(0); }
  const T = st.Td, C = M.scene(T), lv = M.human(T).lv, cut = last < 0 || Math.abs(last - T) > 6; last = T; const P = { t: T, k: C.steam, fog: C.fog, rain: C.rain, boil: C.boil, lv, live: S.mode === 'main' };
  const X = MODES[S.mode]; if (X) X.tick(dt, t, P, cut); else { sea.tick(dt, t, P, cut); }
  const on = S.mode === 'main' ? 1 : 0, D = S.mode === 'deep' ? 1 : 0; snd.vol('wave', on * (.09 + .10 * C.steam)); snd.vol('rain', on * .16 * C.rain); snd.vol('steam', on * .07 * C.steam * C.steam + on * .05 * C.boil); snd.vol('boil', on * .26 * C.boil); snd.vol('deep', D * .2); hud_(T, C);
}
function hud_(T, C) { const m = S.mode, X = MODES[m]; if (hud !== m) { hud = m; const N = X?.hud || ['海の水温', '人の感じ方', '水蒸気は今の']; document.querySelectorAll('#kHud small').forEach((e, i) => e.textContent = N[i]); } if (X) hooks.hud?.(...X.vals(T)); else hooks.hud?.(M.tTxt(T).replace('（今の海）', ''), M.human(T).n, M.f1(M.vap(T)) + '倍'); hooks.data?.(T, C); }
// ── 通し再生
let sv = null; const dr = (T0, T1, d, e = ease.io, D = null) => { tr = { T: T0 == null ? null : [T0, T1], D, d, t: 0, e }; }, main = v => { if (S.mode !== 'main') setMode('main'); S.cam = v; view(false, 1.1); };
const TR = tour(S, hooks, [
  { s: 4.6, a: '今の海は、平均で約21℃', b: 'サンゴも魚も元気。人も気持ちよく泳げます', f: () => { setMode('main'); S.auto = true; S.cam = 'half'; view(true); dr(20.9, 20.9, 4); } },
  { s: 5.6, a: '30℃をこえると、サンゴが白くなる', b: '暑さが続くと、サンゴは色をうしないます（白化）', f: () => { main('under'); dr(20.9, 37, 5); } },
  { s: 5.0, a: '40℃をこえると、魚もすめない', b: '人にとっては、熱いお風呂。長くは入れません', f: () => { main('half'); dr(37, 45, 4.4); } },
  { s: 5.6, a: '60℃。湯気が雲になり、空がくもる', b: '空気がふくめる水蒸気は、今の約8倍', f: () => { main('up'); dr(45, 62, 5); } },
  { s: 5.6, a: '80℃。はげしい雨と、かみなり', b: '人は、海に近づくこともできません', f: () => { main('man'); dr(62, 82, 5); } },
  { s: 6.4, a: '100℃。海がぐつぐつ、にえたつ', b: '水蒸気は今の約40倍。一面、湯気でまっ白です', f: () => { main('half'); dr(82, 100, 4.6); } },
  { s: 6.4, a: '水蒸気が、地球の熱をにがさない', b: '熱がもどされて、もっと暑くなる。このくり返しが強くなります', f: () => { st.Td = st.T = 20.9; setMode('earth'); dr(20.9, 100, 5.4); } },
  { s: 7.6, a: '深い海では、100℃でも沸とうしない', b: '深さ2,450mの海の底では、約371℃の熱水がふき出しています', f: () => { st.Td = st.T = 100; st.depth = st.depthD = 0; setMode('deep'); dr(100, 100, 5.6, ease.io, [0, M.K.VENT_D]); } }
], () => fin());
const fin = () => { tr = null; if (sv) { Object.assign(st, sv.st); S.cam = sv.cam; sv = null; } M.hold = false; setMode(stg ? stg.L[stg.cur].mode : 'main'); M.setT(st.T); hooks.tourEnd?.(); };
export const start = () => { if (stg && stg.L[stg.cur].mode !== 'main') stg.move(0); sv = { st: { ...st, play: false }, cam: S.cam }; M.hold = true; st.play = false; TR.start(); }; export { start as auto };
export const halt = () => { if (TR.stop()) { fin(); hooks.mark?.(); return true; } }; export const go = {};
function ogScene() { M.hold = true; S.cam = 'half'; setMode('main'); c.view({ tgt: [.50, 0, 0], dist: 6.9, th: 0, ph: .0009, fov: 44 }, { snap: true }); }
void damp; void smooth; void V3; void W; void L;
