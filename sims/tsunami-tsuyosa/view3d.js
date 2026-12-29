// 津波の強さ：3Dの画面。①町 ②2つの波の水そう ③にげる道 を、見ている所へ移しながら使いまわす
import { Cine } from '../../assets/cine/core.js';
import { useMats } from '../../assets/cine/mats.js';
import { Sky } from '../../assets/cine/sky.js';
import { Snd } from '../../assets/cine/sound.js';
import { tour } from '../../assets/cine/kit.js';
import { stages } from '../../assets/cine/stages.js';
import { mats } from './bits.js';
import { Town } from './town.js';
import { Coast } from './coast.js';
import { Route } from './route.js';
import { house } from './things.js';
import { g as M } from './model.js';
const qs = new URLSearchParams(location.search), og = qs.get('og'), $ = i => document.getElementById(i), wt = (n = 0) => new Promise(r => setTimeout(r, n));
export const S = { auto: false, mode: 'town', vt: 'all', vs: 'both', vr: 'side' }, hooks = {}, set = {}, go = {}; export let c, snd, stg;
const W = {}, st = M.st; let cut = true, hudM = '', inSet = 0, sv = null, sky; const X = () => W[S.mode], VK = { town: 'vt', sea: 'vs', run: 'vr' };
const DAY = { lift: [.004, .007, .010], gain: [1.0, 1.0, 1.02], sat: 1.06, con: .12, vig: .20 };
const LK = { town: { exposure: .92, bloom: .34, threshold: 1.3, sun: [[-.42, .74, .62], 26, [16, 3, -4]], fog: .0011 }, sea: { exposure: .92, bloom: .30, threshold: 1.35, sun: [[-.42, .80, .55], 11, [0, 1, 0]], fog: .0002 }, run: { exposure: .92, bloom: .34, threshold: 1.3, sun: [[-.46, .72, .52], 36, [16, 0, -8]], fog: .0009 } };
export async function boot() {
  const P = k => hooks.load?.(k), el = $('view3d'); c = new Cine(el, { fov: 26, near: .3, far: 30000, exposure: .92, bloom: .34, threshold: 1.3, ao: .8, aoR: .7, aoFar: 90, shadow: 2048, wide: .01, minDist: 4, maxDist: 220, minPh: -.08, maxPh: 1.5, grain: .012, look: DAY }); useMats(c); P(.04); await wt();
  sky = new Sky(c, { sun: { el: 40, az: -34 }, turb: 2.1, clouds: .52, cirrus: .7, seed: 6, fog: .0016, fogH: .003, ground: 0x7d8a70, area: 26, center: [16, 3, -4], power: .94, envK: 1, drift: .0004 }); P(.12); await wt(); let n = 0; const nx = () => (P(Math.min(.92, .14 + .07 * ++n)), wt()), m = mats();
  const T = W.town = new Town(c, M); await T.build(m, nx); await wt();
  snd = new Snd($('kSnd')); snd.bed('sea', { f: 520, q: .5, v: 0, lfo: 7, type: 'lowpass' }); snd.bed('rush', { f: 260, q: .4, v: 0, lfo: 1.7, type: 'lowpass' }); snd.bed('hiss', { f: 2600, q: .4, v: 0, lfo: 3, type: 'bandpass' });
  const more = async () => { const hold = async () => { await wt(20); while (S.auto && !W.need) await wt(300); }, own = () => { const q = X(); for (const n in W) if (W[n].show) W[n].show(W[n] === q); }; const K = new Coast(c, M); K.G.visible = false; await K.build(m, hold); W.sea = K; own(); const R = new Route(c, M); R.G.visible = false; await R.build(m, hold, house(m, { simple: true })); W.run = R; own(); };
  const cv = c.canvas; cv.tabIndex = 0; cv.setAttribute('aria-label', '3Dの画面。スペースで流す、1〜4で見る所をえらぶ'); cv.addEventListener('keydown', e => { const k = e.key; if (k === ' ') { e.preventDefault(); halt(); $(S.mode === 'run' ? 'tsEscPlay' : S.mode === 'sea' ? 'tsCmpRe' : 'tsPlay').click(); } else { const b = document.querySelectorAll(`#kAct [data-on=${S.mode}] button`)['1234'.indexOf(k)]; if ('1234'.includes(k) && b) b.click(); } });
  c.on(tick); c.onResize = () => { if (!inSet && X()) { X().key = ''; cut = true; } }; M.onReset = () => {};
  window.V = { S, c, M, W, set, go, halt, auto: start, setMode, hooks, cut: () => { cut = true; }, get stg() { return stg; } }; setMode('town');
  if (og) { if (og !== '1') { await more(); setMode(og); } else ogScene(); c.start(); return; } let ready = false; const slots = [...document.querySelectorAll('.cx-slot')]; stg = stages(c, el, slots.map(e => ({ slot: e, mode: e.dataset.m })), setMode, { busy: () => !ready || S.auto }); stg.onMove = () => hooks.mark?.(); P(.98); await wt(); c.start(); P(1);
  (async () => { await wt(500); await more(); S.built = 1; for (let i = 1; i < stg.L.length; i++) { while (S.auto) await wt(400); stg.poster(i); await wt(40); } ready = true; S.ready = 1; stg.ask(); })();
}
const seat = () => { const e = document.querySelector('.cx-slot'), h = document.querySelector('.site-header')?.offsetHeight || 56; scrollTo({ top: e.getBoundingClientRect().top + scrollY - h - 14, behavior: 'smooth' }); };
export function setMode(m) { if (!W[m]) return false; inSet = 1; c.free = null; S.mode = m; c.resize(); const L = LK[m]; for (const n in W) W[n].show(n === m); const s = L.sun, k = c.sunL; c.sun(s[0], '#' + k.color.getHexString(), k.intensity, s[1], s[2]); c.scene.fog.density = L.fog; c.look(DAY); c.o.exposure = L.exposure; c.o.bloom = L.bloom; c.o.threshold = L.threshold; W[m].view = S[VK[m]]; W[m].key = ''; $('view3d').dataset.mode = m; $('view3d').dataset.vw = S[VK[m]]; hudM = ''; cut = true; hooks.mode?.(m); inSet = 0; return true; }
for (const m in VK) set[VK[m]] = v => { S[VK[m]] = v; if (W[m]) { W[m].view = v; W[m].key = ''; } if (S.mode === m) $('view3d').dataset.vw = v; };
const HN = { town: ['浸水の深さ', '流れの速さ', 'いまのようす'], sea: ['時間', 'ふつうの波', '津波の海面'], run: ['地震から', '津波まで', '歩いた道のり'] }; const mmss = s => `${Math.floor(s / 60)}分${String(Math.floor(s % 60)).padStart(2, '0')}秒`, sg = v => (v < -.05 ? '−' : v > .05 ? '＋' : '') + Math.abs(v).toFixed(1) + 'm';
function tick(dt, t) {
  M.frame(dt); const m = S.mode, Y = X(); if (Y) { Y.tick(dt, t, cut); cut = false; }
  if (hudM !== m) { hudM = m; document.querySelectorAll('#kHud small').forEach((e, i) => e.textContent = HN[m][i]); }
  if (m === 'town') hooks.hud?.(st.h > 0 ? M.hTxt(st.h) : '0', st.h > 0 ? `秒速${M.fmt(st.v, 1)}m` : '―', st.h <= 0 ? '津波が来る前' : st.xf > 60 ? `流れこみ続けて${M.fmt(st.steadyT)}秒` : M.tsc() > 1.01 ? `早送り ×${M.fmt(M.tsc(), 1)}` : '実際の速さ');
  else if (m === 'sea') hooks.hud?.(mmss(st.ct), `${M.fmt(Math.floor(st.ct / st.Tw + .75))}回め`, sg(Y.e || 0)); else { const o = M.escNow(), w = Math.max(0, Math.min(o.dist, (Math.min(st.et, o.arrive + (M.escapeCalc(o).ok ? 1e9 : 0)) - o.delay) * 60 * o.walk)); hooks.hud?.(`${M.fmt(Math.min(st.et, 99), 1)}分`, st.et >= o.arrive ? 'とどいた' : `あと${M.fmt(o.arrive - st.et, 1)}分`, `${M.fmt(w)}m`); }
  const f = m === 'town' && st.h > 0 ? Math.min(1, .25 + st.v / 9) : 0; snd.vol('sea', m === 'sea' ? .10 : .05); snd.vol('rush', .42 * f); snd.vol('hiss', .05 * f);
}
// ── 通し再生：数字は、このページの計算から作る（いまの設定は、とっておいて元にもどす）
const to = (m, v) => { S[VK[m]] = v; if (S.mode !== m) setMode(m); else { W[m].view = v; $('view3d').dataset.vw = v; } cut = true; }, C = (h, v = M.vLong(h)) => M.calc(h, Math.max(.2, Math.min(12, Math.round(v * 10) / 10))), kg = h => M.kgTxt(C(h).kgf), E = o => M.escapeCalc({ dist: 900, walk: .76, delay: 5, arrive: 25, ...o }), f1 = v => M.fmt(v, 1), base = { d1: 900, d2: 250, walk: .76, delay: 5, arrive: 25 };
const TR = tour(S, hooks, [
  { s: 6.6, a: `ひざの下、深さ50cmで${kg(.5)}分の力`, b: '横から押し続けるので、立っていられません', f: () => { M.town(.5, .9); to('town', 'man'); } },
  { s: 6.4, a: '深さ50cmで、車も流される', b: '車で逃げていても、安全ではありません', f: () => { M.town(.5, 2.0); to('town', 'home'); } },
  { s: 6.2, a: '1mで、木造の家がこわれはじめる', b: '気象庁の「津波波高と被害程度」のめやす', f: () => { M.town(1, 1.6); to('town', 'home'); } },
  { s: 7.0, a: '2mで、木造の家は全面的にこわれる', b: '鉄筋コンクリートの建物は、持ちこたえるめやす', f: () => { M.town(2, 1.6); to('town', 'all'); } },
  { s: 6.4, a: '5mの津波。助かるのは、高い所', b: '遠くより、高い所へ。津波避難ビルの上か、高台へ', f: () => { M.town(5, 2.2); to('town', 'all'); } },
  { s: 6.0, a: 'ふつうの波は、数秒で引く', b: '同じ高さ1mでも、浜で行ったり来たりするだけ', f: () => { M.sea({ Tw: 8, Tt: 20, cmpX: 1, t: 0 }); to('sea', 'wind'); } },
  { s: 8.4, a: '津波は、何分も流れこみ続ける', b: '海全体が高くなるので、陸のおくまで来ます', f: () => { M.sea({ Tw: 8, Tt: 20, cmpX: 30, t: 95 }); to('sea', 'both'); } },
  { s: 8.8, a: '5分後に出発。ビルまで250m', b: `歩いて${f1(E({ dist: 250 }).walkMin)}分。津波の${f1(E({ dist: 250 }).marginMin)}分前に着けます`, f: () => { M.run({ ...base, dest: 'bldg' }); to('run', 'side'); } },
  { s: 8.8, a: '出発が15分後だと、高台に間に合わない', b: `${f1(-E({ delay: 15 }).marginMin)}分おそい。ゆれたら、すぐ高い所へ`, f: () => { M.run({ ...base, dest: 'hill', delay: 15 }); to('run', 'side'); } }
], () => { M.all = false; fin(); });
const fin = () => { if (sv) { M.back(sv.m); for (const m in VK) { S[VK[m]] = sv.v[VK[m]]; if (W[m]) W[m].view = S[VK[m]]; } sv = null; } setMode(stg ? stg.L[stg.cur].mode : 'town'); };
export async function start() { if (!S.built) { W.need = 1; hooks.say?.('じゅんび中です…', '波の水そうと、にげる道を作っています'); for (let i = 0; i < 60 && !S.built; i++) await wt(250); hooks.say?.(''); if (!S.built) return; } if (S.auto) return; if (stg && stg.cur !== 0) stg.move(0); setTimeout(seat, 30); sv = { m: M.save(), v: { vt: S.vt, vs: S.vs, vr: S.vr } }; M.all = true; TR.start(); hooks.mark?.(); } export { start as auto };
export const halt = () => { if (TR.stop()) { M.all = false; fin(); hooks.mark?.(); return true; } };
function ogScene() { M.town(2, 2.6); M.frame = () => {}; W.town.ogv = { tgt: [12.6, 3.4, 0], dist: 46, th: -.30, ph: .17, fov: 26 }; W.town.noLab = 1; cut = true; }
