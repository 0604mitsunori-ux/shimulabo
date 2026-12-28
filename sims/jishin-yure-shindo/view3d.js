// 地震のゆれ：3Dの画面。①部屋 ②街 を、見ている所へ移しながら使いまわす。ゆれの計算は model.js（元のページ）が、自分の時計で進める
import { Cine, THREE, V3, clamp, damp, reduced } from '../../assets/cine/core.js';
import { Snd } from '../../assets/cine/sound.js';
import { tour } from '../../assets/cine/kit.js';
import { stages } from '../../assets/cine/stages.js';
import { Room, TZ, SZ, CZ } from './room.js';
import { City } from './city.js';
import { g as M } from './model.js';
const qs = new URLSearchParams(location.search), og = qs.get('og'), $ = i => document.getElementById(i), nx = () => new Promise(r => setTimeout(r));
export const S = { auto: false, cam: 'all', mode: 'main' }, hooks = {}, set = {}; export let c, snd, stg, room, city;
let st, scS, hud = '', ff = 1, sh = -1; const mob = () => c.cw < 560, MODES = {};
export async function boot() {
  const P = k => hooks.load?.(k), el = $('view3d'); st = M.st; c = new Cine(el, { fov: 40, look: { lift: [.004, .006, .012], gain: [1.03, 1, .97], sat: 1.10, con: .12, vig: .28 }, near: .05, far: 400, exposure: 1.04, bloom: .42, threshold: 1.1, ao: .95, aoR: .35, aoFar: 30, shadow: 2048, wide: 1.4, squeeze: .55, minDist: .6, maxDist: 30, minPh: -.05, maxPh: 1.2, grain: .010 }); scS = c.scene; c.pre ||= []; P(.05); await nx();
  room = new Room(c, M); await room.build(k => P(.05 + k * .9)); c._sl = c.sunL; c._sd = c.sunDir.clone();
  room.onHit = k => { if (k === 'dish') { snd.hit({ f: 5200, to: 2600, dur: .35, v: .35, q: 1.2, wet: .3 }); snd.hit({ f: 3300, to: 1800, dur: .22, v: .3, q: 2, delay: .06 }); } else if (k === 'book') snd.hit({ f: 260, to: 90, dur: .16, v: .5, q: .8 }); else { snd.hit({ f: 150, to: 46, dur: .5, v: .9, q: .7, wet: .3 }); snd.hit({ f: 900, to: 300, dur: .25, v: .3, q: .6 }); } };
  snd = new Snd($('kSnd')); snd.bed('rum', { f: 62, q: .9, v: 0, lfo: 3.1, type: 'lowpass' }); snd.bed('rat', { f: 1700, q: 1.6, v: 0, lfo: 11 }); snd.bed('crk', { f: 420, q: 2.4, v: 0, lfo: 5.3 }); snd.bed('city', { f: 300, q: .4, v: 0, lfo: .2 });
  const cv = c.canvas; cv.tabIndex = 0; cv.setAttribute('aria-label', '3Dの部屋。スペースでゆらす・止める、左右の矢印で震度をえらぶ'); cv.addEventListener('keydown', e => { const k = e.key, d = k === 'ArrowRight' || k === 'ArrowUp' ? 1 : k === 'ArrowLeft' || k === 'ArrowDown' ? -1 : 0; if (d) { e.preventDefault(); halt(); if (S.mode === 'bld') M.setBT(Math.round(st.bT * Math.pow(1.12, d) * 100) / 100 + (st.bT < 1 ? .01 * d : 0)); else { const n = clamp(st.si + d, 0, 9); if (n !== st.si) { st.si = n; M.reset(); } } } else if (k === ' ' || k === 'Enter') { e.preventDefault(); halt(); if (S.mode === 'bld') $('jyBPlay').click(); else $('jyPlay').click(); } });
  c.on(tick); window.V = { S, c, M, room, get city() { return city; }, set, go, halt, auto: start, setMode, hooks, MODES, view, get stg() { return stg; } };
  if (og) { ogScene(); c.start(); return; } let ready = false; const slots = [...document.querySelectorAll('.cx-slot')]; stg = stages(c, el, slots.map(e => ({ slot: e, mode: e.dataset.m })), setMode, { busy: () => !ready }); stg.onMove = () => { if (S.auto && stg.L[stg.cur].mode !== 'main') halt(); hooks.mark?.(); }; setMode('main'); P(.98); await nx(); c.start(); P(1);
  await new Promise(r => setTimeout(r, 400)); city = new City(c, M); await city.build(); while (S.auto || st.run) await new Promise(r => setTimeout(r, 400)); MODES.bld = city; stg.poster(1); ready = true; S.ready = 1; stg.ask();
}
const VW = { all: () => mob() ? { tgt: [-.05, 1.02, 0], dist: 6.5, th: .0, ph: .13, fov: 40 } : { tgt: [0, .98, 0], dist: 6.55, th: .05, ph: .12, fov: 38 }, cab: () => M.B.cab.top ? { tgt: [1.55, .52, CZ + .05], dist: mob() ? 3.5 : 3.0, th: -.52, ph: .24, fov: 44 } : { tgt: [2.05, .98, CZ], dist: mob() ? 2.7 : 2.5, th: -.86, ph: .10, fov: 44 }, shelf: () => ({ tgt: [-2.05, .84, SZ], dist: mob() ? 2.9 : 2.7, th: .86, ph: .12, fov: 44 }), under: () => ({ tgt: [-1.02, .50, TZ - (mob() ? .30 : .52)], dist: mob() ? 1.42 : 1.40, th: mob() ? 1.24 : 1.02, ph: -.04, fov: mob() ? 56 : 60 }) };
export const view = (snap, k = 2.2) => { if (S.mode !== 'main') return; c.view(VW[S.cam](), { snap, k }); c.user = 0; };
set.cam = v => { S.cam = v; view(false); };
export function setMode(m) { const X = MODES[m]; S.mode = M.see = m; c.scene = X ? X.scene : scS; c.sunL = X ? X.sun : c._sl; c.sunDir.copy(X ? X.dir : c._sd); city?.L && city.show(!!X); $('view3d').dataset.mode = m; hooks.mode?.(m); hud = ''; if (X && room?.mk) for (const k of room.mk) { k.l.show(false); k.d.visible = false; } if (X) X.enter(mob()); else view(true); }
let ctp = false; function tick(dt, t) {
  for (let i = 1; i < ff; i++) { if (S.mode === 'bld' && st.bPlay) M.bStep(dt); else if (st.run) M.advance(dt); } const X = MODES[S.mode]; if (X) X.tick(dt, t); else room.tick(dt, t, S);
  if (S.mode === 'main' && S.cam === 'cab' && M.B.cab.top !== ctp) { ctp = M.B.cab.top; view(false, 1.7); } const g = c.c1_; if (S.mode === 'main') { const lim = { all: 1.0, cab: 1.5, shelf: 1.5, under: .9 }[S.cam], c0 = { all: 0, cab: -.7, shelf: .7, under: 1.02 }[S.cam]; g.th = clamp(g.th, c0 - lim, c0 + lim); if (S.cam === 'under') g.ph = clamp(g.ph, -.12, .16); else g.ph = clamp(g.ph, .0, 1.0); } else { g.th = clamp(g.th, -1.1, 1.1); g.ph = clamp(g.ph, .02, .8); }
  const on = S.mode === 'main' && st.run ? 1 : 0, a = on * clamp(room.ga * 1.6), q = S.mode === 'bld' && st.bPlay ? 1 : 0; snd.vol('rum', on * (.12 + .75 * clamp(M.GA / 6)) * M.env(st.t) + q * .12); snd.vol('rat', on * (.03 + .30 * clamp(M.GA / 5)) * M.env(st.t) * (.4 + a)); snd.vol('crk', on * .22 * clamp(M.GA / 4) * M.env(st.t) * (.3 + a)); snd.vol('city', q * .05); hud_();
}
const hd = N => document.querySelectorAll('#kHud small').forEach((e, i) => e.textContent = N[i]);
let kkE, kkS = null; function kk_() { const v = S.mode === 'main' && st.run && !st.calm && room.kk < .999 ? `画面のゆれはばは、本当の約${Math.round(room.kk * 100)}%` : ''; if (v === kkS) return; kkS = v; if (!kkE) { kkE = document.createElement('div'); kkE.className = 'jy-kk'; $('view3d').append(kkE); } kkE.textContent = v; kkE.hidden = !v; }
function hud_() { kk_(); const m = S.mode, X = MODES[m], b = document.querySelector('#kHud b'); if (X) { if (hud !== m) { hud = m; hd(X.hud); b.className = ''; b.style.cssText = ''; sh = -1; } hooks.hud?.(...X.vals()); } else { if (hud !== m) { hud = m; hd(['震度', '落ちた食器・本', 'たおれた家具']); } const r = M.res(); if (sh !== st.si) { sh = st.si; const s = M.SH[st.si]; b.className = 'sh'; b.style.background = s.col; b.style.color = s.ink; } hooks.hud?.(r.shindo, `${r.fallen}／${r.dishes + r.books}`, `${r.toppled}／${r.furniture}`); } }
// ── 通し再生：元の計算で、震度と固定をかえて見くらべる
let sv = null; const main = v => { if (S.mode !== 'main') setMode('main'); S.cam = v; view(false, 1.7); }, go_ = (si, T, fix) => { st.fix = fix; $('jyFix').checked = fix; st.si = si; st.T = T; M.setT(T); M.start(); };
const TR = tour(S, hooks, [
  { s: 3.6, a: '⚠ これから、画面がゆれます', b: '気分が悪くなったら「■ とめる」をおしてください', f: () => { S.auto = true; ff = 1; setMode('main'); S.cam = 'all'; view(true); st.si = 3; st.fix = false; $('jyFix').checked = false; M.setT(1); } },
  { s: 7.0, a: '震度3', b: 'つり下げた照明がゆれます。家具は、たおれません', f: () => { go_(3, 1, false); } },
  { s: 8.5, a: '震度5弱', b: 'たなの食器や本が、落ちることがあります', f: () => { main('cab'); go_(5, 1, false); } },
  { s: 8.0, a: '震度6強', b: '固定していない家具のほとんどが動き、たおれるものが多くなります', f: () => { main('all'); go_(8, 1, false); } },
  { s: 7.0, a: 'まず低く、頭を守り、動かない', b: 'じょうぶな机の下で、ゆれがおさまるまで待ちます', f: () => { main('under'); } },
  { s: 6.0, a: '光っている所が、危なかった所', b: '番号のくわしい説明は、画面の下に出ます', f: () => { while (!st.done) M.advance(.5); main('all'); } },
  { s: 10.5, a: '同じ震度6強でも、家具を固定すると…', b: '金具・ストッパー・とびらの留め具で、たおれる物がへります', f: () => { main('all'); go_(8, 1, true); } },
  { s: 7.5, a: 'ガタガタ速いゆれ（0.3秒）', b: '低い建物の周期に近いので、低い建物がよくゆれます', f: () => { M.stop(); setMode('bld'); st.bSi = 4; st.bPlay = true; M.setBT(.3); ff = 2; } },
  { s: 10.0, a: 'ゆっくり大きいゆれ（6秒）', b: '高いビルが大きくゆれます。これを長周期地震動といいます', f: () => { M.setBT(6); ff = 4; } }
], () => fin());
const fin = () => { ff = 1; if (sv) { const s = sv; sv = null; st.si = s.si; st.fix = s.fix; $('jyFix').checked = s.fix; M.setT(s.T); st.bSi = s.bSi; st.bPlay = s.bPlay; M.setBT(s.bT); S.cam = s.cam; } M.touch(); setMode(stg ? stg.L[stg.cur].mode : 'main'); hooks.tourEnd?.(); };
export const start = () => { if (!MODES.bld) { hooks.say?.('街をじゅんびしています', 'もう少し待ってから、おしてください', 2.5); S.auto = false; return; } if (stg && stg.L[stg.cur].mode !== 'main') stg.move(0); sv = { si: st.si, fix: st.fix, T: st.T, bT: st.bT, bSi: st.bSi, bPlay: st.bPlay, cam: S.cam }; $('jyWarn').hidden = true; if (st.run) M.stop(); TR.start(); }; export { start as auto };
export const halt = () => { if (TR.stop()) { fin(); hooks.mark?.(); return true; } }; export const go = {};
function ogScene() { S.cam = 'all'; st.si = 8; M.setT(1); setMode('main'); $('jyWarn').hidden = true; M.start(); M.advance(8.6); st.run = false; c.view({ tgt: [-.1, 1.02, 0], dist: 5.9, th: .10, ph: .13, fov: 36 }, { snap: true }); }
void V3; void THREE; void damp; void reduced;
