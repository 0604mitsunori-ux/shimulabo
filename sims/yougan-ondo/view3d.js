// 溶岩は何度？：3Dの画面。①火山 ②溶岩の湖 を、見ている所へ移しながら使いまわす
import { Cine, THREE, V3, clamp, damp } from '../../assets/cine/core.js';
import { Snd } from '../../assets/cine/sound.js';
import { tour } from '../../assets/cine/kit.js';
import { stages } from '../../assets/cine/stages.js';
import { Volc } from './volc.js';
import { Lake } from './lake.js';
import { g as M } from './model.js';
const qs = new URLSearchParams(location.search), og = qs.get('og'), $ = i => document.getElementById(i), nx = () => new Promise(r => setTimeout(r));
export const S = { auto: false, cam: 'cut', mode: 'main' }, hooks = {}, set = {}; export let c, snd, stg, vol, lake;
let st, scS, sky, hud = '', ff = 1, up = 0; const mob = () => c.cw < 560, MODES = {};
export async function boot() {
  const P = k => hooks.load?.(k), el = $('view3d'); st = M.st; c = new Cine(el, { fov: 36, look: { lift: [.006, .005, .012], gain: [1.03, 1, .98], sat: 1.10, con: .13, vig: .26 }, near: .1, far: 3000, exposure: 1.02, bloom: .55, threshold: 1.15, ao: .7, aoR: .5, aoFar: 60, shadow: 2048, wide: 1.3, squeeze: .60, minDist: 4, maxDist: 60, minPh: .015, maxPh: 1.30, grain: .012 }); scS = c.scene; P(.05); await nx();
  vol = new Volc(c, M); await vol.build(k => P(.05 + k * .8)); sky = c.sky; c._sl = c.sunL; c.floor = (x, z) => S.mode === 'main' ? vol.at(x, z).y + .5 : .3;
  const more = async () => { const env = (s, col, k) => { const b = c.scene; c._env = null; c.scene = s; c.env(col, k); c._env = null; c.scene = b; }; lake = new Lake(c, M); await lake.build(env); lake.onHit = k => { snd.hit(k === 'boil' ? { f: 2600, to: 900, dur: 1.6, v: .5, q: .5, wet: .4 } : { f: 420, to: 120, dur: .5, v: .4, q: .7 }); }; MODES.drop = lake; };
  snd = new Snd($('kSnd')); snd.bed('wind', { f: 340, q: .5, v: .04, lfo: .12 }); snd.bed('roar', { f: 130, q: .8, v: 0, lfo: 3, type: 'lowpass' }); snd.bed('jet', { f: 900, q: .5, v: 0, lfo: 6 }); snd.bed('fire', { f: 1900, q: .6, v: 0, lfo: 9 }); snd.bed('bub', { f: 190, q: 2.2, v: 0, lfo: 2.4 });
  const cv = c.canvas; cv.tabIndex = 0; cv.setAttribute('aria-label', '3Dの火山。スペースでふき出させる・止める、左右の矢印で溶岩の温度'); cv.addEventListener('keydown', e => { const k = e.key, d = k === 'ArrowRight' || k === 'ArrowUp' ? 1 : k === 'ArrowLeft' || k === 'ArrowDown' ? -1 : 0; if (d) { e.preventDefault(); halt(); if (S.mode === 'drop') M.setT3(M.d3.T + d * 10); else M.setTemp(st.temp + d * 10); } else if (k === ' ' || k === 'Enter') { e.preventDefault(); halt(); if (S.mode === 'drop') again(); else st.run ? M.pause() : M.erupt(); } });
  cv.addEventListener('pointermove', e => { if (e.pointerType === 'mouse' && !c.held && S.mode === 'main' && !S.auto) vol.probe(vol.hit(c.ray(e))); }); cv.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') vol.probe(null); }); c.tap(r => { if (S.auto) return; if (S.mode === 'main') vol.probe(vol.hit(r)); else again(); });
  c.on(tick); window.V = { S, c, M, vol, set, go, halt, auto: start, setMode, hooks, MODES, view, get stg() { return stg; } };
  if (og) { ogScene(); c.start(); return; } let ready = false; const slots = [...document.querySelectorAll('.cx-slot')]; stg = stages(c, el, slots.map(e => ({ slot: e, mode: e.dataset.m })), setMode, { busy: () => !ready }); stg.onMove = () => { if (S.auto && stg.L[stg.cur].mode !== 'main') halt(); hooks.mark?.(); }; setMode('main'); P(.98); await nx(); c.start(); P(1);
  await new Promise(r => setTimeout(r, 400)); await more(); while (S.auto) await new Promise(r => setTimeout(r, 400)); M.d3.t = 9; stg.poster(1); ready = true; S.ready = 1; stg.ask();
}
export const again = () => { M.d3.n++; M.d3.t = 0; };
const VW = { cut: () => { const h = vol.top || 6; return mob() ? { tgt: [0, h * .25 - 1.7, 0], dist: 25 + Math.max(0, h - 6) * 1.4, th: .10, ph: .10 } : { tgt: [0, h * .30 - .55, 0], dist: 25.5 + Math.max(0, h - 6) * 1.5, th: .16, ph: .11 }; }, all: () => ({ tgt: [0, 1.6, 0], dist: mob() ? 34 : 29, th: .62, ph: .30 }), top: () => ({ tgt: [0, (vol.top || 6) - .5, 0], dist: mob() ? 12 : 10.5, th: .5, ph: .62 }), foot: () => ({ tgt: [3.6, (vol.top || 6) * .36, 1.4], dist: mob() ? 13 : 11.5, th: 1.02, ph: .13 }) };
export const view = (snap, k = 1.9) => { if (S.mode !== 'main') return; vol.cut(S.cam === 'cut', snap); vol.probe(null); c.view({ ...VW[S.cam](), fov: 36 }, { snap, k }); up = c.user = 0; };
set.cam = v => { S.cam = v; view(false); };
export function setMode(m) { S.mode = m; const X = MODES[m]; c.scene = X ? X.scene : scS; c.sunL = X ? X.sun : c._sl; vol.vis(!X && !og); if (X) vol.probe(null); $('view3d').dataset.mode = m; hooks.mode?.(m); hud = ''; if (X) X.enter(mob()); else view(true); }
function tick(dt, t) {
  for (let i = 0; i < ff; i++) M.frame(dt); const X = MODES[S.mode]; if (X) X.tick(dt, t); else vol.tick(dt, t, S);
  if (S.mode === 'main') { const g = c.c1_; if (S.cam === 'cut') { g.th = clamp(g.th, -1.05, 1.05); g.ph = Math.min(g.ph, 1.15); if (!c.user && !c.held) { const v = VW.cut(); g.tgt.y = damp(g.tgt.y, v.tgt[1], 1.2, dt); g.dist = damp(g.dist, v.dist, 1.2, dt); } } }
  const on = S.mode === 'main' ? 1 : 0, e = vol.er.value, D = 1 - on; snd.vol('wind', on * .05); snd.vol('roar', on * (.05 + .55 * e) + D * .10); snd.vol('jet', on * .16 * e * M.K.FOUNT[st.type]); snd.vol('fire', on * .05 * vol.L[1].intensity / 17 + D * (.02 + .12 * (lake?.bn.value || 0))); snd.vol('bub', D * .20); hud_();
}
function hud_() { const m = S.mode, X = MODES[m]; if (X) { const v = X.vals(), k = m + X.hud[1]; if (hud !== k) { hud = k; hd(X.hud); } hooks.hud?.(...v); } else { if (hud !== m) { hud = m; hd(['いちばん熱い所', '広がったはば', 'つもった厚さ']); } const q = $('yoStats').querySelectorAll('b'), a = q[0]?.textContent || '—'; hooks.hud?.(a.replace('（', ' ').replace('）', ''), (q[1]?.textContent || '').replace('画面の', ''), (q[2]?.textContent || '').replace('画面のはばの', '')); } hooks.data?.(); }
const hd = N => document.querySelectorAll('#kHud small').forEach((e, i) => e.textContent = N[i]);
// ── 通し再生：元の計算を早送りしながら見せる
let sv = null; const main = v => { if (S.mode !== 'main') setMode('main'); S.cam = v; view(false, 1.3); };
const TR = tour(S, hooks, [
  { s: 5.0, a: '火山を、まん中で切ってみました', b: '地下にある、とけた岩が「マグマ」です', f: () => { ff = 1; setMode('main'); S.auto = true; S.cam = 'cut'; M.setSlope('steep'); M.setType('basalt'); view(true); } },
  { s: 6.4, a: '1,170℃の溶岩が、ふき出す！', b: '地表に出てきたものを「溶岩」とよびます。黄色く光るほど熱い', f: () => { main('cut'); M.erupt(); } },
  { s: 6.4, a: '火口は、いちばん熱くて明るい', b: '1,000℃より上は黄色。火花も冷えると赤くなります', f: () => { main('top'); } },
  { s: 7.0, a: '流れながら冷えて、赤から黒へ', b: '800℃より下は赤。さわった木は、燃えてしまいます', f: () => { main('foot'); ff = 2; } },
  { s: 6.4, a: 'さらさらの溶岩は、遠くまで広がる', b: 'うすく広がって、平たい山になりやすい（たて状火山）', f: () => { main('cut'); ff = 4; } },
  { s: 8.0, a: 'ねばねばの溶岩は、もり上がる', b: '流紋岩質（800℃）。火口の近くにつもって、ドームになりやすい', f: () => { M.setType('rhyolite'); main('cut'); M.erupt(); ff = 4; } },
  { s: 6.4, a: '金は1,064℃でとける', b: '1,170℃の溶岩にのせると、とけて広がります', f: () => { ff = 1; M.setType('basalt'); setMode('drop'); M.setT3(1170); M.pick('gold'); M.d3.t = 0; } },
  { s: 6.0, a: '鉄は1,538℃。溶岩では、とけない', b: '赤く熱くなるけれど、形はそのまま', f: () => { if (S.mode !== 'drop') setMode('drop'); M.pick('iron'); M.d3.t = 0; } }
], () => fin());
const fin = () => { ff = 1; if (sv) { const s = sv; sv = null; M.setSlope(s.slope); M.setType(s.type); M.setTemp(s.temp); M.setT3(s.T3); M.pick(s.item); S.cam = s.cam; } setMode(stg ? stg.L[stg.cur].mode : 'main'); hooks.tourEnd?.(); };
export const start = () => { if (!MODES.drop) return; if (stg && stg.L[stg.cur].mode !== 'main') stg.move(0); sv = { slope: st.slope, type: st.type, temp: st.temp, T3: M.d3.T, item: M.d3.item, cam: S.cam }; if (st.run) M.pause(); TR.start(); }; export { start as auto };
export const halt = () => { if (TR.stop()) { fin(); hooks.mark?.(); return true; } }; export const go = {};
function ogScene() { S.cam = 'cut'; setMode('main'); M.setType('basalt'); M.erupt(); for (let i = 0; i < 9 * 240; i++) M.step(M.K.DT); c.view({ tgt: [-2.2, .9, 0], dist: 21, th: .22, ph: .11, fov: 36 }, { snap: true }); }
void V3; void THREE; void sky; void up;
